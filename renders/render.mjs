// Optimizo · renders 3D para el sitio (22-nov-2026). Chrome headless (GPU Metal) cuadro a cuadro → ffmpeg.
// Cada escena (escenas/<nombre>.html) expone window.DURA, window.LISTO y window.render(t) determinista.
// Uso: node renders/render.mjs <escena> [--ancho 1920 --alto 1080] [--fps 30] [--mb 2] [--muestras 0,4,8] [--salida x.mp4]
import { spawn } from "node:child_process";
import { createServer } from "node:http";
import { readFile, mkdir, writeFile } from "node:fs/promises";
import { readdirSync } from "node:fs";
import { join, extname, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const PW = process.env.PW || "/private/tmp/claude-501/-Users-osito/c425932e-c69f-4ddc-8085-ec20d90c9eec/scratchpad/node_modules/playwright-core/index.mjs";
const { chromium } = await import(PW);
const raiz = dirname(fileURLToPath(import.meta.url));
const arg = (n, d) => { const i = process.argv.indexOf(`--${n}`); return i > 0 ? process.argv[i + 1] : d; };
const esc = process.argv[2] ?? "ciudad", W = +arg("ancho", 1920), H = +arg("alto", 1080), FPS = +arg("fps", 30), MB = +arg("mb", 1);
const tipos = { ".html": "text/html", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml" };
const srv = createServer(async (req, res) => {
  const r = join(raiz, decodeURIComponent(new URL(req.url, "http://x").pathname));
  try { const d = await readFile(r); res.writeHead(200, { "content-type": tipos[extname(r)] ?? "application/octet-stream" }); res.end(d); }
  catch { console.log("falta:", r); res.writeHead(404).end(); }
});
await new Promise((r) => srv.listen(0, "127.0.0.1", r));
const cache = join(process.env.HOME, "Library/Caches/ms-playwright");
const SHELL = join(cache, readdirSync(cache).filter((d) => d.startsWith("chromium_headless_shell-")).sort().pop(), "chrome-headless-shell-mac-arm64/chrome-headless-shell");
const b = await chromium.launch({ executablePath: SHELL, args: ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist", "--force-color-profile=srgb"] });
const page = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
page.on("console", (m) => { if (["warning", "error"].includes(m.type())) console.log("página:", m.text()); });
page.on("pageerror", (e) => console.log("ERROR:", e.message));
await page.goto(`http://127.0.0.1:${srv.address().port}/escenas/${esc}.html?w=${W}&h=${H}`);
await page.waitForFunction(() => window.LISTO === true, null, { timeout: 120000 });
const dura = await page.evaluate(() => window.DURA);
const cdp = await page.context().newCDPSession(page);
const cuadro = async (t, fmt = "png") => { await page.evaluate((t) => window.render(t), t); return Buffer.from((await cdp.send("Page.captureScreenshot", { format: fmt, ...(fmt === "jpeg" ? { quality: 90 } : {}) })).data, "base64"); };
const muestras = arg("muestras");
if (muestras) {
  const dir = join(raiz, "revision"); await mkdir(dir, { recursive: true });
  for (const s of muestras.split(",").map(Number)) await writeFile(join(dir, `${esc}-${W}x${H}-${s.toFixed(1)}.jpg`), await cuadro(s, "jpeg"));
  console.log("muestras en", dir);
} else {
  const salida = arg("salida", join(raiz, "salida", `${esc}-${W}x${H}.mp4`)); await mkdir(dirname(salida), { recursive: true });
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(FPS * MB), "-i", "-",
    ...(MB > 1 ? ["-vf", `tmix=frames=${MB},framestep=${MB}`] : []),
    "-c:v", "libx264", "-preset", "slow", "-crf", arg("crf", "21"), "-pix_fmt", "yuv420p", "-r", String(FPS), "-an",
    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", salida], { stdio: ["pipe", "inherit", "inherit"] });
  const n = Math.round(dura * FPS) * MB, t0 = Date.now();
  for (let i = 0; i < n; i++) {
    const img = await cuadro(i / (FPS * MB), "jpeg");
    if (!ff.stdin.write(img)) await new Promise((r) => ff.stdin.once("drain", r));
    if (i % 150 === 0) console.log(`${esc}: ${i}/${n}`);
  }
  ff.stdin.end(); await new Promise((r) => ff.on("close", r));
  console.log("listo", salida, ((Date.now() - t0) / 1000).toFixed(0), "s");
}
await b.close(); srv.close();

// Captura sitios de referencia en 8 alturas de scroll (1440×900, Chrome headless sin ventana).
// Uso: OUT=carpeta node sitio/herramientas/referentes.mjs https://sitio1 https://sitio2 …  → <OUT>/<dominio>-0..7.jpg
// Hoja de contacto: ver 40-aprendizajes/web/web-hub.md (ffmpeg xstack).

const { chromium } = await import(process.env.PW || "/Users/osito/Proyectos/optimizo-ai-workspace/node_modules/playwright-core/index.mjs");
import { readdirSync } from "node:fs"; import { join } from "node:path";
const c = join(process.env.HOME,"Library/Caches/ms-playwright"); const S = join(c, readdirSync(c).filter(d=>d.startsWith("chromium_headless_shell-")).sort().pop(),"chrome-headless-shell-mac-arm64/chrome-headless-shell");
const b = await chromium.launch({ executablePath: S, args:["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"] });
const sites = process.argv.slice(2); const OUT = process.env.OUT || "refs"; (await import("node:fs")).mkdirSync(OUT, { recursive: true });
await Promise.all(sites.map(async (u) => {
  const n = new URL(u).hostname.replace(/^www\./,"").replace(/\./g,"_");
  const ctx = await b.newContext({ viewport:{width:1440,height:900}, userAgent:"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36" });
  const p = await ctx.newPage();
  try {
    await p.goto(u, { waitUntil:"domcontentloaded", timeout: 45000 }); await p.waitForTimeout(4000);
    await p.screenshot({ path:`${OUT}/${n}-0.jpg`, quality:60 });
    const H = await p.evaluate(()=>document.documentElement.scrollHeight);
    for (let i=1;i<=7;i++){ const y = Math.round(H*i/8); await p.evaluate(y=>scrollTo(0,y), y); await p.waitForTimeout(1300); await p.screenshot({ path:`${OUT}/${n}-${i}.jpg`, quality:55 }); }
    console.log("ok", n, H);
  } catch(e){ console.log("fallo", n, e.message.slice(0,80)); }
  await ctx.close();
}));
await b.close();

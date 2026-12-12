import { chromium } from '/Users/osito/Proyectos/medula-mac/.pruebas-tmp/pw/node_modules/playwright-core/index.mjs';
const [html, out, esc] = process.argv.slice(2);
const b = await chromium.launch({ headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
try { const p = await b.newPage({ viewport: { width: 1584, height: 396 }, deviceScaleFactor: Number(esc) });
  await p.goto('file://' + html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  console.log('aura:', await p.evaluate(() => window.LISTO));
  await p.screenshot({ path: out }); } finally { await b.close(); }

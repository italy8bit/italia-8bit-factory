// Rasterizza un SVG in PNG trasparente con Chromium (Playwright). Uso: node tools/svg_png.cjs in.svg out.png larghezza
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [src, out, w] = process.argv.slice(2);
  const svg = fs.readFileSync(src, 'utf8');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 4000, height: 4000 } });
  const data = 'data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64');
  await p.setContent(`<html><body style="margin:0;background:transparent"><img id="i" src="${data}" style="width:${w}px;display:block"></body></html>`);
  await p.waitForSelector('#i');
  await p.evaluate(() => document.getElementById('i').decode());
  const el = await p.$('#i');
  await el.screenshot({ path: out, omitBackground: true });
  await b.close();
})();

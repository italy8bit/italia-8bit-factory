// Driver del mondo 3D: serve la cartella world/ in locale, apre Chromium senza schermo
// (WebGL software SwiftShader) e chiede i fotogrammi uno alla volta.
// Uso: node engine3d/runner.cjs <spec.json> -> scrive su stdout i fotogrammi RGB grezzi (W*H*3 byte ciascuno).
// Il file spec contiene: place, width, height, times (lista dei tempi da renderizzare) + parametri del luogo.
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..', 'world');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png' };

function serve() {
  return new Promise(res => {
    const srv = http.createServer((req, rsp) => {
      const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
      if (!p.startsWith(ROOT) || !fs.existsSync(p)) { rsp.writeHead(404); rsp.end(); return; }
      rsp.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
      fs.createReadStream(p).pipe(rsp);
    });
    srv.listen(0, '127.0.0.1', () => res(srv));
  });
}

(async () => {
  const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const srv = await serve();
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage();
  page.on('console', m => process.stderr.write(`[pagina] ${m.text()}\n`));
  page.on('pageerror', e => process.stderr.write(`[errore pagina] ${e.message}\n`));
  await page.goto(`http://127.0.0.1:${srv.address().port}/index.html`);
  await page.waitForFunction(() => typeof window.setup === 'function');
  await page.evaluate(s => window.setup(s), spec);
  if (spec.mode === 'anchors') {                         // solo posizioni degli ancoraggi (JSON, una riga per tempo)
    for (const t of spec.times) process.stdout.write(JSON.stringify(await page.evaluate(tt => window.anchorsAt(tt), t)) + '\n');
    await browser.close(); srv.close(); return;
  }
  for (const t of spec.times) {
    const b64 = await page.evaluate(tt => window.renderFrame(tt), t);
    const ok = process.stdout.write(Buffer.from(b64, 'base64'));
    if (!ok) await new Promise(r => process.stdout.once('drain', r));
  }
  await browser.close();
  srv.close();
})().catch(e => { process.stderr.write(String(e.stack || e) + '\n'); process.exit(1); });

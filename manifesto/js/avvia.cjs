// Avvia Chromium senza schermo e disegna i lavori. Uso: node avvia.cjs lavoro.json
// lavoro = {file, nome, w, h, fotogrammi:[...], tempi:[...]|null, out:"cartella", opz:{}}  -> out/00000.rgba + out/00000.json
const fs = require('fs'), path = require('path'), http = require('http');
const { chromium } = require('playwright');
const QUI = __dirname, RADICE = path.join(QUI, '..', '..');
const CARTELLE = { js: QUI, scene: path.join(QUI, '..', 'scene'), three: path.join(RADICE, 'world', 'vendor', 'three') };
(async () => {
  const lavori = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const srv = http.createServer((q, r) => {
    const u = new URL(q.url, 'http://x');
    if (q.method === 'POST') { const p = []; q.on('data', c => p.push(c)); q.on('end', () => { const j = lavori[+u.searchParams.get('id')], n = String(u.searchParams.get('i')).padStart(5, '0'); const b = Buffer.concat(p), k = b.readUInt32LE(0); fs.writeFileSync(path.join(j.out, n + '.json'), b.subarray(4, 4 + k)); fs.writeFileSync(path.join(j.out, n + '.tmp'), b.subarray(4 + k)); fs.renameSync(path.join(j.out, n + '.tmp'), path.join(j.out, n + '.rgba')); r.end('ok'); }); return; }
    const [, c, ...resto] = u.pathname.split('/'), base = CARTELLE[c]; if (!base) { r.statusCode = 404; return r.end(); }
    const f = path.join(base, ...resto); if (!f.startsWith(base) || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); }
    r.setHeader('content-type', f.endsWith('.html') ? 'text/html' : f.endsWith('.js') ? 'text/javascript' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream'); fs.createReadStream(f).pipe(r);
  });
  await new Promise(k => srv.listen(0, '127.0.0.1', k)); const porta = srv.address().port;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  let male = 0;
  try {
    const pg = await b.newPage(); pg.setDefaultTimeout(0); pg.on('console', m => console.error('[pagina]', m.text())); pg.on('pageerror', e => console.error('[errore]', e.message));
    await pg.goto(`http://127.0.0.1:${porta}/js/pagina.html`); await pg.waitForFunction('window.pronto', null, { timeout: 30000 });
    for (let id = 0; id < lavori.length; id++) { fs.mkdirSync(lavori[id].out, { recursive: true }); try { const r = await pg.evaluate(j => window.fai(j), { ...lavori[id], id }); console.log(JSON.stringify({ nome: lavori[id].nome, ...r })); } catch (e) { male = 1; console.error(lavori[id].nome + ': ' + String(e.message || e).slice(0, 3500)); } }
  } finally { await b.close(); srv.close(); }
  process.exit(male);
})().catch(e => { console.error(String(e.stack || e).slice(0, 3000)); process.exit(1); });

// Il motore sempre acceso: un Chromium che resta aperto fra un lavoro e l'altro, cosi' gli shader si preparano una volta sola (circa 15 secondi risparmiati a ogni prova).
// Lo avvia manifesto/servizio.py. Uso: node servizio.cjs <cartella> <numero>   -> scrive <cartella>/<numero>.json con porta e pid.
// Se un file in js/ o scene/ cambia, i moduli si ricaricano da soli sotto un indirizzo nuovo (/v<impronta>/...); se cambia disegno.js o pagina.js si ricarica tutta la pagina.
const fs = require('fs'), path = require('path'), http = require('http'), crypto = require('crypto');
const { chromium } = require('playwright');
const QUI = __dirname, RADICE = path.join(QUI, '..', '..'), CARTELLE = { js: QUI, scene: path.join(QUI, '..', 'scene'), three: path.join(RADICE, 'world', 'vendor', 'three') };
const [DIR, NUM] = process.argv.slice(2), FERMO = 3 * 3600e3;
const TIPI = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const elenca = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? elenca(path.join(d, e.name)) : [path.join(d, e.name)]);
const impronta = F => { const h = crypto.createHash('md5'); for (const f of F.sort()) { const s = fs.statSync(f); h.update(f + s.mtimeMs + ':' + s.size); } return h.digest('hex').slice(0, 10); };
let lavori = [], pagina = null, browser = null, porta = 0, cuore = '', versioni = 0, ultima = '', righe = [], coda = Promise.resolve(), sveglia = null;
const riposo = () => { clearTimeout(sveglia); sveglia = setTimeout(() => chiudi(0), FERMO); };
async function chiudi(c) { try { fs.unlinkSync(path.join(DIR, NUM + '.json')); } catch (e) { } try { await browser.close(); } catch (e) { } process.exit(c); }
async function apri() {
  if (!browser || !browser.isConnected()) browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  if (pagina) await pagina.close().catch(() => { }); pagina = await browser.newPage(); pagina.setDefaultTimeout(0);
  pagina.on('console', m => righe.push('[pagina] ' + m.text())); pagina.on('pageerror', e => righe.push('[errore] ' + e.message)); versioni = 0;
  await pagina.goto(`http://127.0.0.1:${porta}/js/pagina.html`); await pagina.waitForFunction('window.pronto', null, { timeout: 60000 });
}
async function lavora(L) {
  riposo(); lavori = L; righe = []; let male = 0; const F = [...elenca(CARTELLE.js), ...elenca(CARTELLE.scene)], c = impronta(F.filter(f => /(disegno|pagina)\.(js|html)$/.test(f))), v = impronta(F.filter(f => /\.(js|json)$/.test(f)));
  if (v !== ultima) { ultima = v; versioni++; } if (!pagina || pagina.isClosed() || c !== cuore || versioni > 60) { cuore = c; await apri(); }
  for (let id = 0; id < L.length; id++) { fs.mkdirSync(L[id].out, { recursive: true }); try { const r = await pagina.evaluate(j => window.fai(j), { ...L[id], id, versione: v }); righe.push(JSON.stringify({ nome: L[id].nome, ...r })); } catch (e) { male = 1; righe.push(L[id].nome + ': ' + String(e.message || e).slice(0, 3500)); if (pagina.isClosed()) await apri(); } }
  riposo(); return { male, righe };
}
const srv = http.createServer((q, r) => {
  const u = new URL(q.url, 'http://x'), corpo = f => { const p = []; q.on('data', c => p.push(c)); q.on('end', () => f(Buffer.concat(p))); };
  if (q.method === 'POST' && u.pathname === '/fotogramma') return corpo(b => { const j = lavori[+u.searchParams.get('id')], n = String(u.searchParams.get('i')).padStart(5, '0'), k = b.readUInt32LE(0); try { fs.writeFileSync(path.join(j.out, n + '.json'), b.subarray(4, 4 + k)); fs.writeFileSync(path.join(j.out, n + '.tmp'), b.subarray(4 + k)); fs.renameSync(path.join(j.out, n + '.tmp'), path.join(j.out, n + '.rgba')); } catch (e) { } r.end('ok'); });
  if (q.method === 'POST' && u.pathname === '/lavori') return corpo(b => { coda = coda.then(() => lavora(JSON.parse(b.toString()))).then(x => r.end(JSON.stringify(x)), e => r.end(JSON.stringify({ male: 1, righe: [...righe, String(e.stack || e).slice(0, 3000)] }))); });
  if (u.pathname === '/spegni') { r.end('ok'); return chiudi(0); } if (u.pathname === '/stato') return r.end(JSON.stringify({ versioni, pid: process.pid }));
  let P = u.pathname.split('/').slice(1), v = ''; if (/^v[0-9a-f]{10}$/.test(P[0])) v = P.shift(); const base = CARTELLE[P[0]], f = base && path.join(base, ...P.slice(1)); if (!base || !f.startsWith(base) || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); }
  r.setHeader('content-type', TIPI[path.extname(f)] || 'application/octet-stream'); r.setHeader('cache-control', 'no-store');
  if (v && f.endsWith('.js')) return r.end(fs.readFileSync(f, 'utf8').replace(/(['"`])\/(js|scene)\//g, `$1/${v}/$2/`)); fs.createReadStream(f).pipe(r);
});
srv.listen(0, '127.0.0.1', async () => {
  porta = srv.address().port; try { const t = path.join(DIR, 'prova' + NUM); const r = await lavora([{ file: 'catalogo', nome: 'uno', w: 64, h: 64, fotogrammi: [0], tempi: [0], out: t, opz: { e: 'moka' } }]); fs.rmSync(t, { recursive: true, force: true }); if (r.male) throw new Error(r.righe.join('\n')); }
  catch (e) { console.error(String(e.stack || e)); return chiudi(1); }
  fs.writeFileSync(path.join(DIR, NUM + '.tmp'), JSON.stringify({ porta, pid: process.pid })); fs.renameSync(path.join(DIR, NUM + '.tmp'), path.join(DIR, NUM + '.json')); riposo();
});
process.on('SIGTERM', () => chiudi(0)); process.on('SIGINT', () => chiudi(0));

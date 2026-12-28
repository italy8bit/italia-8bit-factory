// Lato Chromium: carica una scena, disegna i fotogrammi chiesti e li spedisce a Node come byte grezzi.
import { Disegno } from './disegno.js';
import { Palco } from './palco.js';
import { T } from './forme.js';
// corpo della richiesta: 4 byte (lunghezza del testo) + testo JSON + pixel
const manda = (dati, info, extra) => { const j = new TextEncoder().encode(JSON.stringify(extra)), n = new Uint8Array(4); new DataView(n.buffer).setUint32(0, j.length, true); return fetch('/fotogramma?' + new URLSearchParams(info), { method: 'POST', body: new Blob([n, j, dati]) }); };
/** Pianta della scena vista dall'alto (per le schede di regia): solo cio' che sta sotto i 2,3 metri. */
const pianta = palco => palco.modelli.filter(m => !m.anima).map(m => { const tutti = x => [x, ...x.figli.flatMap(tutti)], pezzi = [], box = [1e9, 1e9, -1e9, -1e9], v = new T.Vector3(); for (const n of tutti(m)) for (const s of n.pezzi) { if (!s.fam || s.parte === 'fascio') continue; let ok = true; for (let q = n.nodi[s.su]; q; q = q.parent) if (!q.visible) ok = false; if (!ok) continue; s.g.computeBoundingBox(); const b = s.g.boundingBox, M = n.nodi[s.su].matrixWorld; let y0 = 1e9, y1 = -1e9; for (const y of [b.min.y, b.max.y]) { v.set((b.min.x + b.max.x) / 2, y, (b.min.z + b.max.z) / 2).applyMatrix4(M); y0 = Math.min(y0, v.y); y1 = Math.max(y1, v.y); } if (y0 > 2.3 || y1 < .06) continue; const p = [[b.min.x, b.min.z], [b.max.x, b.min.z], [b.max.x, b.max.z], [b.min.x, b.max.z]].map(([x, z]) => { v.set(x, (b.min.y + b.max.y) / 2, z).applyMatrix4(M); box[0] = Math.min(box[0], v.x); box[1] = Math.min(box[1], v.z); box[2] = Math.max(box[2], v.x); box[3] = Math.max(box[3], v.z); return [+v.x.toFixed(3), +v.z.toFixed(3)]; }); pezzi.push({ fam: s.fam, p }); } return { nome: m.nome, box, pezzi }; }).filter(o => o.pezzi.length);
const pronti = new Map();                             // un disegnatore per misura: la preparazione costa, si fa una volta
let ultima = null;                                    // l'ultima scena preparata: se il pezzo dopo e' della stessa scena si riparte subito
window.fai = async j => {
  const mod = await import('/scene/' + j.file + '.js'), scena = (mod.scene || { [j.nome]: mod.default })[j.nome]; if (!scena) throw new Error('scena sconosciuta: ' + j.nome);
  const w = j.w || 360, h = j.h || 640, d = pronti.get(w + 'x' + h) || new Disegno(w, h), chiave = JSON.stringify([j.file, j.nome, w, h, j.seme || 1, j.opz || {}, !!j.dati]); pronti.set(w + 'x' + h, d); d.profilo = j.profilo ? {} : null; const tp = performance.now();
  if (!ultima || ultima.chiave !== chiave) { const palco = new Palco(j.seme || 1); palco.w = w; palco.h = h; palco.opz = j.opz || {}; const passo = await scena.prepara(palco, j.opz || {}) || (() => { }); if (!j.dati) d.carica(palco.modelli); ultima = { chiave, palco, passo }; }
  const { palco, passo } = ultima, preparazione = Math.round(performance.now() - tp); let t0 = performance.now(); const dur = scena.durata || 0;
  for (const i of j.fotogrammi) {
    const t = j.tempi ? j.tempi[i] : i / 30; palco.inizio(t, dur); passo(t, palco, t / Math.max(dur, 1e-6)); palco.fine(t); const px = j.dati ? new Uint8Array(w * h * 4) : d.fotogramma(palco.stato);      // j.dati: servono solo camera e persone (la piantina), niente disegno
    const punti = palco.punti.elenco ? { elenco: palco.punti.elenco } : {}; if (!j.dati) for (const [k, v] of Object.entries(palco.punti)) if (k !== 'elenco') punti[k] = d.proietta(v);
    await manda(px, { i, id: j.id }, { punti, camera: palco.stato.camera, luci: palco.stato.luci.map(l => ({ tipo: l.tipo || 'punto', pos: l.pos, col: l.col })), gente: palco.modelli.filter(m => m.anima).map(m => ({ nome: m.nome, vis: m.radice.visible, x: m.radice.position.x, z: m.radice.position.z, ry: m.radice.rotation.y, ...(m.nodi.testa ? { testa: new T.Vector3().setFromMatrixPosition(m.nodi.testa.matrixWorld).toArray().map(v => +v.toFixed(3)) } : {}), ...(m.nodi.occhio1 && m.nodi['occhio-1'] ? { scala: m.scala || 1, occhi: [m.nodi.occhio1, m.nodi['occhio-1']].map(n => new T.Vector3().setFromMatrixPosition(n.matrixWorld)).reduce((a, b) => a.clone().add(b)).multiplyScalar(.5).toArray().map(v => +v.toFixed(3)) } : {}) })), ...(j.mappa && i === j.fotogrammi[0] ? { mappa: pianta(palco) } : {}) });
  }
  return { preparazione, ms: (performance.now() - t0) / j.fotogrammi.length, triangoli: d.triangoli, pezzi: d.M ? d.M.length : 0, chiamate: d.chiamate, profilo: d.profilo && Object.fromEntries(Object.entries(d.profilo).map(([k, v]) => [k, Math.round(v / j.fotogrammi.length)])) };
};
window.pronto = true;

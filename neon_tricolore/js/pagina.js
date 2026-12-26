// Lato Chromium: carica una scena, disegna i fotogrammi chiesti e li spedisce a Node come byte grezzi.
import { Disegno } from './disegno.js';
import { Palco } from './palco.js';
const manda = (dati, info) => fetch('/fotogramma?' + new URLSearchParams(info), { method: 'POST', body: dati });
const pronti = new Map();                             // un disegnatore per misura: la preparazione costa, si fa una volta
window.fai = async j => {
  const mod = await import('/scene/' + j.file + '.js'), scena = (mod.scene || { [j.nome]: mod.default })[j.nome]; if (!scena) throw new Error('scena sconosciuta: ' + j.nome);
  const w = j.w || 360, h = j.h || 640, d = pronti.get(w + 'x' + h) || new Disegno(w, h), palco = new Palco(j.seme || 1); pronti.set(w + 'x' + h, d); palco.w = w; palco.h = h; palco.opz = j.opz || {}; d.profilo = j.profilo ? {} : null;
  const passo = scena.prepara(palco, j.opz || {}) || (() => { }); d.carica(palco.modelli); let t0 = performance.now(); const dur = scena.durata || 0;
  for (const i of j.fotogrammi) {
    const t = j.tempi ? j.tempi[i] : i / 30; palco.inizio(t, dur); passo(t, palco, t / Math.max(dur, 1e-6)); palco.fine(t); const px = d.fotogramma(palco.stato);
    const punti = {}; for (const [k, v] of Object.entries(palco.punti)) punti[k] = d.proietta(v);
    await manda(px, { i, id: j.id, extra: JSON.stringify({ punti, camera: palco.stato.camera, luci: palco.stato.luci.map(l => ({ tipo: l.tipo || 'punto', pos: l.pos, col: l.col })) }) });
  }
  return { ms: (performance.now() - t0) / j.fotogrammi.length, triangoli: d.triangoli, pezzi: d.M.length, chiamate: d.chiamate, profilo: d.profilo && Object.fromEntries(Object.entries(d.profilo).map(([k, v]) => [k, Math.round(v / j.fotogrammi.length)])) };
};
window.pronto = true;

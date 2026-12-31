// Forme di base di Manifesto: ogni funzione restituisce una geometria con normali pronte.
// Convenzione: y in alto, base a y=0 dove ha senso, misure in metri.
import * as T from '/three/three.module.js';
export { T };
const V = (x, y, z) => new T.Vector3(x, y, z);
const S = 32;                                       // lati di default delle forme tonde

/** Normali "auto-smooth": liscia le curve, tiene vivi gli spigoli sopra l'angolo dato (gradi). */
export function liscia(g, gradi = 38) {
  g = g.index ? g.toNonIndexed() : g; const p = g.attributes.position, n = p.count, N = new Float32Array(n * 3), fn = [], cos = Math.cos(gradi * Math.PI / 180);
  const a = V(), b = V(), c = V(), mappa = new Map(), chiave = i => `${Math.round(p.getX(i) * 2e4)},${Math.round(p.getY(i) * 2e4)},${Math.round(p.getZ(i) * 2e4)}`;
  for (let i = 0; i < n; i += 3) { a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1); c.fromBufferAttribute(p, i + 2); const f = b.clone().sub(a).cross(c.clone().sub(a)); fn.push(f); for (let k = 0; k < 3; k++) { const q = chiave(i + k); (mappa.get(q) || mappa.set(q, []).get(q)).push(i / 3); } }
  const u = fn.map(f => f.clone().normalize());
  for (let i = 0; i < n; i++) { const f = i / 3 | 0, s = V(); for (const j of mappa.get(chiave(i))) if (u[f].dot(u[j]) > cos) s.add(fn[j]); s.normalize(); N.set([s.x, s.y, s.z], i * 3); }
  const o = new T.BufferGeometry(); o.setAttribute('position', p.clone()); o.setAttribute('normal', new T.BufferAttribute(N, 3)); return o;
}
export const piatto = g => liscia(g, 1);

export const box = (w, h, d) => new T.BoxGeometry(w, h, d).translate(0, h / 2, 0);
/** Scatola con spigoli arrotondati (base a y=0). */
export function boxR(w, h, d, r = .04, s = 2) {
  r = Math.min(r, w / 2 - 1e-4, h / 2 - 1e-4, d / 2 - 1e-4); const k = 2 * s + 1, g = new T.BoxGeometry(1, 1, 1, k, k, k).toNonIndexed(), p = g.attributes.position, m = g.attributes.normal, v = V(), n = V(), f = V();
  const dim = [w / 2 - r, h / 2 - r, d / 2 - r];
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); f.fromBufferAttribute(m, i); const q = [v.x, v.y, v.z].map(t => Math.round((t + .5) * k)), c = [];
    // le file 0..s e s+1..k disegnano i due quarti di arco, in mezzo c'e' la faccia piana
    const arco = q.map(j => j <= s ? -1 + j / s : (j - s - 1) / s); n.set(arco[0], arco[1], arco[2]);
    for (let a = 0; a < 3; a++) { const va = [f.x, f.y, f.z][a]; if (Math.abs(va) > .5) n.setComponent(a, va); }
    n.normalize(); for (let a = 0; a < 3; a++) c.push((q[a] <= s ? -1 : 1) * dim[a] + n.getComponent(a) * r);
    p.setXYZ(i, c[0], c[1], c[2]); m.setXYZ(i, n.x, n.y, n.z);
  }
  return g.translate(0, h / 2, 0);
}
/** Cilindro o tronco di cono: r0 sotto, r1 sopra. */
export const cil = (r0, r1, h, n = S, aperto = false) => new T.CylinderGeometry(r1, r0, h, n, 1, aperto).translate(0, h / 2, 0);
/** Prisma a n facce piane (moka, torri, pilastri). */
export const prisma = (r0, r1, h, n = 8, giro = Math.PI / n) => piatto(new T.CylinderGeometry(r1, r0, h, n, 1).rotateY(giro).translate(0, h / 2, 0));
export const sfera = (r = 1, n = S) => new T.SphereGeometry(r, n, Math.max(8, Math.round(n * .6)));
export const ell = (x, y, z, n = S) => sfera(1, n).scale(x, y, z);
export const cupola = (r, h = r, n = S) => new T.SphereGeometry(1, n, 12, 0, Math.PI * 2, 0, Math.PI / 2).scale(r, h, r);
export const toro = (R, r, arco = Math.PI * 2, n = S) => new T.TorusGeometry(R, r, 10, Math.max(8, Math.round(n * arco / 6.283)), arco);
/** Capsula tra due punti, anche rastremata (braccia, gambe, tubi dritti). */
export function cap(a, b, r0, r1 = r0, n = 14) {
  a = V(...a); b = V(...b); const L = a.distanceTo(b), pts = [], k = 6;
  for (let i = 0; i <= k; i++) { const t = -Math.PI / 2 + i / k * Math.PI / 2; pts.push([r0 * Math.cos(t), r0 * Math.sin(t)]); }
  for (let i = 0; i <= k; i++) { const t = i / k * Math.PI / 2; pts.push([r1 * Math.cos(t), L + r1 * Math.sin(t)]); }
  const g = tornio(pts, n, 60); g.applyQuaternion(new T.Quaternion().setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize())); return g.translate(a.x, a.y, a.z);
}
/** Solido di rotazione dal profilo [[raggio, y], ...] dal basso verso l'alto. */
export function tornio(pts, n = S, gradi = 38) {
  const P = [], q = pts.map(p => [Math.max(0, p[0]), p[1]]);
  for (let i = 0; i + 1 < q.length; i++) for (let j = 0; j < n; j++) {
    const a = j / n * 2 * Math.PI, b = (j + 1) / n * 2 * Math.PI, [r0, y0] = q[i], [r1, y1] = q[i + 1], A = [r0 * Math.sin(a), y0, r0 * Math.cos(a)], B = [r0 * Math.sin(b), y0, r0 * Math.cos(b)], C = [r1 * Math.sin(b), y1, r1 * Math.cos(b)], D = [r1 * Math.sin(a), y1, r1 * Math.cos(a)];
    if (r0 > 1e-6) P.push(...A, ...B, ...C); if (r1 > 1e-6) P.push(...A, ...C, ...D);
  }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); return liscia(g, Math.max(gradi, 360 / n * 1.2));
}
/** Tubo lungo una curva morbida che passa per i punti. */
export const tubo = (pts, r, n = 28, lati = 10, chiuso = false) => new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p => V(...p)), chiuso), n, r, lati, chiuso);
// --- forme piane: contorni con buchi, poi spessore
export const poli = pts => { const s = new T.Shape(); pts.forEach((p, i) => i ? s.lineTo(p[0], p[1]) : s.moveTo(p[0], p[1])); s.closePath(); return s; };
export const rett = (x, y, w, h) => poli([[x, y], [x + w, y], [x + w, y + h], [x, y + h]]);
/** Apertura ad arco: x centrale, y della soglia, larghezza, altezza totale; punta>0 = arco a sesto acuto. */
export function arco(x, y, w, h, punta = 0, k = 10) {
  const r = w / 2, p = [[x - r, y], [x + r, y]], yc = y + h - r * (1 + punta);
  for (let i = 0; i <= k; i++) { const a = i / k * Math.PI, c = Math.cos(a), s = Math.sin(a); p.push([x + r * c * (1 - .25 * punta * s * Math.abs(c)), yc + r * (1 + punta) * (punta ? Math.pow(s, .8) : s)]); }
  return poli(p);
}
export const disco = (x, y, r, k = 24) => poli(Array.from({ length: k }, (_, i) => [x + r * Math.cos(i / k * 6.2832), y + r * Math.sin(i / k * 6.2832)]));
/** Estrude un contorno (con buchi) centrato in z. smusso = bordo inclinato. */
export function estrudi(forma, sp, buchi = [], smusso = 0) {
  const f = forma.clone(); f.holes = buchi.map(b => new T.Path(b.getPoints())); const e = new T.ExtrudeGeometry(f, { depth: sp - 2 * smusso, bevelEnabled: smusso > 0, bevelThickness: smusso, bevelSize: smusso, bevelSegments: 1, bevelOffset: -smusso, curveSegments: 14 });
  return liscia(e.translate(0, 0, -(sp - 2 * smusso) / 2), 32);
}
/** Piega attorno a un cilindro di raggio R: la x diventa giro, la z spessore. Suddivide prima i triangoli lunghi. */
export function piega(g, R, passo = .18) {
  g = g.index ? g.toNonIndexed() : g; let P = Array.from(g.attributes.position.array), out = []; const coda = []; for (let i = 0; i < P.length; i += 9) coda.push(P.slice(i, i + 9));
  while (coda.length) { const t = coda.pop(), dx = [Math.abs(t[0] - t[3]), Math.abs(t[3] - t[6]), Math.abs(t[6] - t[0])], m = Math.max(...dx); if (m <= passo) { out.push(...t); continue; } const k = dx.indexOf(m), a = t.slice(k * 3, k * 3 + 3), b = t.slice((k * 3 + 3) % 9, (k * 3 + 3) % 9 + 3), c = t.slice((k * 3 + 6) % 9, (k * 3 + 6) % 9 + 3), h = a.map((v, i) => (v + b[i]) / 2); coda.push([...a, ...h, ...c], [...h, ...b, ...c]); }
  for (let i = 0; i < out.length; i += 3) { const a = out[i] / R, r = R + out[i + 2]; out[i] = r * Math.sin(a); out[i + 2] = r * Math.cos(a); }
  const o = new T.BufferGeometry(); o.setAttribute('position', new T.BufferAttribute(new Float32Array(out), 3)); return liscia(o, 32);
}
/** Superficie da funzione (u,v in 0..1) -> [x,y,z]: vele, tende, onde, colline. */
export function telo(f, nu = 16, nv = 16, doppio = 0) {
  const P = [], q = (i, j) => f(i / nu, j / nv); for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = q(i, j), b = q(i + 1, j), c = q(i + 1, j + 1), d = q(i, j + 1); P.push(...a, ...b, ...c, ...a, ...c, ...d); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); return liscia(g, 60);
}
/** Solido da punti e facce (3 o 4 indici, in senso antiorario visti da fuori). */
export function facce(P, F, gradi = 1) { const q = []; for (const f of F) for (let i = 1; i + 1 < f.length; i++) q.push(...P[f[0]], ...P[f[i]], ...P[f[i + 1]]); const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(q), 3)); return liscia(g, gradi); }
export function unisci(gs) {
  let n = 0; gs = gs.map(g => g.index ? g.toNonIndexed() : g); gs.forEach(g => n += g.attributes.position.count); const P = new Float32Array(n * 3), N = new Float32Array(n * 3); let k = 0;
  for (const g of gs) { P.set(g.attributes.position.array, k); N.set(g.attributes.normal.array, k); k += g.attributes.position.array.length; }
  const o = new T.BufferGeometry(); o.setAttribute('position', new T.BufferAttribute(P, 3)); o.setAttribute('normal', new T.BufferAttribute(N, 3)); return o;
}
/** Copie girate attorno all'asse y (petali, raggi, colonne). */
export const giro = (n, f, da = 0) => unisci(Array.from({ length: n }, (_, i) => f(i).clone().rotateY(da + i / n * Math.PI * 2)));
/** Numeri casuali ma sempre uguali (seme fisso). */
export function caso(seme = 1) { let a = seme >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// ---------------------------------------------------------------- modello = albero di nodi + pezzi colorati
export const FAM = { suolo: 0, verde: 1, bianco: 2, rosso: 3, azzurro: 4, blu: 5 };
export const MOTIVI = { nessuno: 0, righeV: 1, righeO: 2, pois: 3, scacchi: 4, tegole: 5, mattoni: 6, doghe: 7, griglia: 8, spicchi: 9, guancia: 10, lastre: 11, assi: 12, pennello: 13, velatura: 14 };
/** Modello: m.p(parte, colore, geometria, opzioni). Le opzioni di posizione si applicano alla geometria.
 *  alfa 0..1 opacita' | viso: non prende l'ombra dei pezzi vicinissimi (capelli, naso) | vetro: si vede il colore vero di cio' che sta dietro | luce: emette | motivo, passo, colore2: disegno | su: nodo */
export class Modello {
  constructor(nome) { this.nome = nome; this.radice = new T.Group(); this.radice.name = nome; this.nodi = { radice: this.radice }; this.pezzi = []; this.radice.modello = this; this.figli = []; }
  nodo(nome, o = {}) { const g = new T.Group(); g.name = nome; g.position.set(o.x || 0, o.y || 0, o.z || 0); g.rotation.set(o.rx || 0, o.ry || 0, o.rz || 0); this.nodi[o.su || 'radice'].add(g); this.nodi[nome] = g; return g; }
  p(parte, fam, geo, o = {}) {
    let g = geo; if (o.s !== undefined) g = g.clone().scale(...(Array.isArray(o.s) ? o.s : [o.s, o.s, o.s])); else g = g.clone();
    if (o.rx) g.rotateX(o.rx); if (o.rz) g.rotateZ(o.rz); if (o.ry) g.rotateY(o.ry); g.translate(o.x || 0, o.y || 0, o.z || 0);
    this.pezzi.push({ parte, fam: typeof fam === 'string' ? FAM[fam] : fam, g, su: o.su || 'radice', alfa: o.alfa, vetro: !!o.vetro, luce: o.luce || 0, motivo: MOTIVI[o.motivo || 'nessuno'], passo: o.passo || .2, fam2: o.colore2 ? FAM[o.colore2] : 0, lucido: o.lucido ?? 1, scuro: !!o.scuro, viso: !!o.viso, ombra: o.ombra ?? true, solo: o.solo, vivo: o.vivo, mat: o.mat || 0, verso: o.verso || 0, ...(o.pelle ? { pelle: true } : {}) }); return this;
  }
  /** Inserisce un altro modello come parte di questo (stesso contorno esterno). */
  metti(m, o = {}) { const g = m.radice; g.position.set(o.x || 0, o.y || 0, o.z || 0); g.rotation.set(o.rx || 0, o.ry || 0, o.rz || 0); g.scale.setScalar(o.s || 1); this.nodi[o.su || 'radice'].add(g); this.figli.push(m); if (o.nome) this.nodi[o.nome] = g; m.dentro = this; return m; }
}

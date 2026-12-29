// Il palco: contiene i modelli, le luci e la camera di una scena. Tutto dipende solo dal tempo t (mai dal fotogramma prima).
import { T, caso } from './forme.js';
export const mix = (a, b, u) => a + (b - a) * u, mix3 = (a, b, u) => a.map((v, i) => mix(v, b[i], u)), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), tra = (t, a, b) => clamp((t - a) / (b - a));
// curve di movimento: u in 0..1
export const curva = {
  lineare: u => u, dolce: u => u * u * (3 - 2 * u), morbida: u => u * u * u * (u * (u * 6 - 15) + 10), entra: u => u * u * u, esce: u => 1 - Math.pow(1 - u, 3), scatto: u => 1 - Math.pow(1 - u, 5),
  molla: u => u <= 0 ? 0 : u >= 1 ? 1 : 1 + Math.pow(2, -9 * u) * Math.sin((u * 9 - .75) * 2.0944) * 1.0, indietro: u => 1 + 2.4 * Math.pow(u - 1, 3) + 1.4 * Math.pow(u - 1, 2), rimbalzo: u => { const n = 7.5625, d = 2.75; return u < 1 / d ? n * u * u : u < 2 / d ? n * (u -= 1.5 / d) * u + .75 : u < 2.5 / d ? n * (u -= 2.25 / d) * u + .9375 : n * (u -= 2.625 / d) * u + .984375; } };
/** Valore che cambia per chiavi [[t, v], [t, v, curva], ...]; v numero o vettore. */
export function chiavi(t, k) { if (t <= k[0][0]) return k[0][1]; for (let i = 0; i + 1 < k.length; i++) if (t < k[i + 1][0]) { const u = (curva[k[i + 1][2] || 'dolce'])(tra(t, k[i][0], k[i + 1][0])), a = k[i][1], b = k[i + 1][1]; return Array.isArray(a) ? mix3(a, b, u) : mix(a, b, u); } return k[k.length - 1][1]; }

export class Palco {
  constructor(seme = 1) { this.modelli = []; this.punti = {}; this.caso = caso(seme); this.stato = {}; this.fissi = { amb: .16, glow: .62, glowR: 13, riflesso: 0, acqua: false }; this.stelleL = null; }
  /** Mette un modello in scena: {x,y,z,ry,s,...proprieta' (glow, bordo)} */
  metti(m, o = {}) { const r = m.radice; r.position.set(o.x || 0, o.y || 0, o.z || 0); r.rotation.set(o.rx || 0, o.ry || 0, o.rz || 0); r.scale.setScalar(o.s || 1); for (const k of ['glow', 'bordo', 'taglio', 'riga']) if (o[k] !== undefined) m[k] = o[k]; this.modelli.push(m); return m; }
  /** Cielo stellato fisso (non trema quando la camera gira). */
  stelle(n = 150, seme = 7, giu = .02) { const r = caso(seme), l = []; while (l.length < n) { const y = giu + (1 - giu) * Math.pow(r(), 1.3), a = r() * 6.2832, q = Math.sqrt(1 - y * y); l.push({ d: [q * Math.cos(a), y, q * Math.sin(a)], t: 1 + (r() * 4 | 0) }); } this.fissi.stelle = l; }
  inizio(t, dur) { this.stato = { ...this.fissi, tempo: t, luci: [], camera: { pos: [0, 2, 8], guarda: [0, 1, 0], fov: 35, rullio: 0 } }; this.punti = {}; this.vivi = t; }
  camera(c) { Object.assign(this.stato.camera, c); }
  luce(...l) { this.stato.luci.push(...l); }
  /** Il rullio si scrive in gradi: qui diventa radianti per il motore. */
  fine(t) { for (const m of this.modelli) { m.radice.updateMatrixWorld(true); m.occhio = this.stato.camera.pos; } this.stato.t = t; this.stato.camera.rullio = (this.stato.camera.rullio || 0) * Math.PI / 180; }
}

// ------------------------------------------------------------------ movimenti di camera
/** Rumore dolce e ripetibile: la mano dell'operatore, appena percettibile. */
export const mano = (t, k = 1, f = 1) => [0, 1, 2].map(i => k * (.6 * Math.sin(t * f * (1.1 + i * .37) + i * 2.1) + .4 * Math.sin(t * f * (2.3 + i * .53) + i * 4.7)));
export const Camera = {
  /** Da un'inquadratura all'altra. a, b = {pos, guarda, fov, rullio} */
  carrello(a, b, u, e = 'morbida') { const k = curva[e](clamp(u)); return { pos: mix3(a.pos, b.pos, k), guarda: mix3(a.guarda, b.guarda, k), fov: mix(a.fov ?? 35, b.fov ?? a.fov ?? 35, k), rullio: mix(a.rullio || 0, b.rullio || 0, k) }; },
  /** Gira attorno a un punto: angoli in gradi (0 = davanti, 90 = da destra). */
  orbita(c, raggio, alt, da, a, u, e = 'lineare', fov = 35) { const k = curva[e](clamp(u)), g = mix(da, a, k) * Math.PI / 180, r = Array.isArray(raggio) ? mix(raggio[0], raggio[1], k) : raggio, h = Array.isArray(alt) ? mix(alt[0], alt[1], k) : alt; return { pos: [c[0] + r * Math.sin(g), h, c[2] + r * Math.cos(g)], guarda: c, fov: Array.isArray(fov) ? mix(fov[0], fov[1], k) : fov }; },
  /** Percorso fluido per piu' punti: non si ferma alle chiavi. chiavi = [{t, pos, guarda, fov, rullio}] */
  percorso(K, t) {
    const n = K.length; if (t <= K[0].t) return { rullio: 0, ...K[0] }; if (t >= K[n - 1].t) return { rullio: 0, ...K[n - 1] }; let i = 0; while (t >= K[i + 1].t) i++;
    const u = (t - K[i].t) / (K[i + 1].t - K[i].t), h = K[i + 1].t - K[i].t, f = (g) => { const v = k => g(K[k]), m = k => (k <= 0 || k >= n - 1) ? 0 : (v(k + 1) - v(k - 1)) / (K[k + 1].t - K[k - 1].t), a = v(i), b = v(i + 1), m0 = m(i) * h, m1 = m(i + 1) * h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * a + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * b + (u3 - u2) * m1; };
    return { pos: [0, 1, 2].map(a => f(k => k.pos[a])), guarda: [0, 1, 2].map(a => f(k => k.guarda[a])), fov: f(k => k.fov ?? 35), rullio: f(k => k.rullio || 0) };
  },
  /** Effetto vertigine: la camera si avvicina e l'obiettivo si allarga, il soggetto resta grande uguale. */
  vertigine(sogg, dir, d0, d1, fov0, u, e = 'morbida') { const d = mix(d0, d1, curva[e](clamp(u))), v = new T.Vector3(...dir).normalize(), k = d0 * Math.tan(fov0 * Math.PI / 360); return { pos: [sogg[0] + v.x * d, sogg[1] + v.y * d, sogg[2] + v.z * d], guarda: sogg, fov: 2 * Math.atan(k / d) * 180 / Math.PI }; },
  /** Punto del mondo che cade in un punto dello schermo (sx, sy da -1 a 1) a distanza d dalla camera: serve per i passaggi "a combaciare". */
  davanti(c, [sx, sy], d, asp = 9 / 16) { const f = new T.Vector3(c.guarda[0] - c.pos[0], c.guarda[1] - c.pos[1], c.guarda[2] - c.pos[2]).normalize(), r = f.clone().cross(new T.Vector3(0, 1, 0)).normalize(), u = r.clone().cross(f), g = (c.rullio || 0) * Math.PI / 180, r2 = r.clone().multiplyScalar(Math.cos(g)).addScaledVector(u, Math.sin(g)), u2 = u.clone().multiplyScalar(Math.cos(g)).addScaledVector(r, -Math.sin(g)), k = Math.tan((c.fov || 35) * Math.PI / 360) * d; const v = new T.Vector3(...c.pos).addScaledVector(f, d).addScaledVector(r2, sx * k * asp).addScaledVector(u2, sy * k); return [v.x, v.y, v.z]; },
  /** Angolo ry per un oggetto in p che guarda la camera (0 = il suo +z verso la camera, il suo +x a destra nell'inquadratura). */
  verso(c, p) { return Math.atan2(c.pos[0] - p[0], c.pos[2] - p[2]); },
  /** Aggiunge un respiro leggero a un'inquadratura. */
  viva(c, t, k = .03) { const a = mano(t, k), b = mano(t + 9, k * .6); return { ...c, pos: c.pos.map((v, i) => v + a[i]), guarda: c.guarda.map((v, i) => v + b[i]) }; },
};

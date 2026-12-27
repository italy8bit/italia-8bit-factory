// Attrezzi comuni ai luoghi: il cielo e il sole delle ore del giorno, la notte, il fuoco che trema, le pareti che spariscono quando la camera ci passa dietro.
import { ORE } from '/scene/giorno.js';
const V = 1, B = 2, R = 3, A = 4;
/** Le ore all'aperto. sole = da dove arriva la luce (x a destra, z verso la camera). Le prime tre sono quelle approvate per la spiaggia. */
export const CIELI = { ...ORE,
  alba: { cielo: [[-1, R, 6], [.0, R, 6], [.06, B, 6], [.20, A, 6], [.46, A, 5], [.85, A, 4]], sole: [-3.4, 1.0, 1.5], col: [2.0, 1.7, 1.6], amb: .44, disco: [[-.16, .07, -1], .07, 'rosso'] },
  tramonto: { cielo: [[-1, R, 5], [.0, R, 5], [.05, R, 6], [.16, B, 6], [.32, A, 6], [.55, A, 4], [.95, A, 3]], sole: [3.4, 1.05, 1.7], col: [2.35, 1.5, 1.2], amb: .38, disco: [[.12, .05, -1], .085, 'rosso'] },
  nuvolo: { cielo: [[-1, B, 5], [.0, B, 5], [.2, B, 5], [.6, B, 4]], sole: [-1.2, 4, 2.4], col: [1.15, 1.15, 1.2], amb: .56, disco: [[0, .5, -1], .001, 'bianco'] },
};
/** Luci del giorno per un luogo all'aperto: { alba, mattina, mezzogiorno, pomeriggio, tramonto, nuvolo }. o: centro e ampiezza delle ombre, verso = -1 se la scena guarda dall'altra parte, piu = altre luci sempre accese. */
export function giorno(o = {}) {
  const c = o.centro || [0, .8, 0], w = o.ampiezza || 7, k = o.verso || 1, L = {};
  for (const [n, q] of Object.entries(CIELI)) L[n] = { giorno: true, amb: q.amb, prima: p => { p.stato.cielo = q.cielo; p.stato.suolo = false; p.stato.stelle = null; p.stato.glow = .5; p.stato.glowR = 7; }, luci: () => [{ tipo: 'sole', pos: q.sole.map((v, i) => i === 1 ? v : v * k), col: q.col, centro: c, ampiezza: w, mappa: 3072 }, { tipo: 'sole', pos: [-.4 * k, 1.2, 3 * k], col: [.42, .42, .44], ombra: false }, ...(o.piu || [])] };
  return L;
}
/** La luna: luce fredda e larga che disegna i bordi. */
export const luna = (o = {}) => ({ tipo: 'sole', pos: o.pos || [-2.2, 2.6, 1.8], col: (o.col || [.34, .46, .78]).map(v => v * (o.forza || 1)), centro: o.centro || [0, .8, 0], ampiezza: o.ampiezza || 8, mappa: 2048 });
/** Fuoco: rosso caldo che trema. */
export const fuoco = (pos, t, o = {}) => ({ tipo: 'punto', pos, col: [4.2, 1.5, .85].map(v => v * (o.forza || 1) * (1 + .10 * Math.sin(t * 11 + (o.fase || 0)) + .06 * Math.sin(t * 23.7 + (o.fase || 0) * 2))), raggio: o.raggio || 4.5, ...(o.ombra === false ? { ombra: false } : {}) });
/** Lampada bianca appena calda. */
export const lume = (pos, forza = 1, raggio = 4, o = {}) => ({ tipo: 'punto', pos, col: [2.6 * forza, 2.5 * forza, 2.4 * forza], raggio, ...o });
/** La luce davanti ai visi: larga, senza ombra, non arriva alle pareti. Sta dalla parte del pubblico. */
export const visi = (pos, forza = 1, raggio = 3.6) => ({ tipo: 'punto', pos, col: [1.5 * forza, 1.5 * forza, 1.56 * forza], raggio, ombra: false });
/** Il disco del sole (o della luna) segue la camera: sembra lontanissimo. */
export const lontano = (m, dir, r, cam, k = 180) => { const l = Math.hypot(...dir); m.radice.position.set(...dir.map((v, i) => cam.pos[i] + v / l * k)); m.radice.scale.setScalar(r * k); };

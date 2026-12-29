// Le prove di Alex in Manifesto: figura girata di quanto si vuole, viso da vicino, prove con gli altri. Le usa manifesto/alex.py.
import * as E from '/js/elementi/tutti.js';
import { giorno } from '/js/luoghi/_base.js';
const STUDIO = (c, r = 1.5) => [{ tipo: 'sole', pos: [-.7, 1.05, .95], col: [1.65, 1.65, 1.75], centro: c, raggio: r, ampiezza: r * 1.25 }, { tipo: 'sole', pos: [.9, .55, .25], col: [.30, .32, .42], ombra: false, suolo: false }, { tipo: 'sole', pos: [.6, .6, -.9], col: [.45, .55, 1.0], ombra: false, suolo: false }];
const G = Math.PI / 180;
/** La luce: lo studio scuro, oppure (z.ora: 'mattina', 'pomeriggio'...) il cielo di giorno, come nei film. */
function luce(p, z, c, r) { p.stato.ricco = z.ricco || 0; if (!z.ora) { p.stato.amb = .17; p.luce(...STUDIO(c, r)); return; } const l = giorno()[z.ora]; l.prima(p); p.stato.amb = l.amb; p.luce(...l.luci()); }
/** z: giro (gradi), gesto, faccia, bocca [apre, larga], t, q (opzioni del gesto), posa (numeri da sommare), tiene */
export function mettiAlex(p, z, x = z.x || 0) {
  const m = p.metti(E.alex({ alto: z.alto }), { x, ry: (z.giro || 0) * G }); if (z.tiene) E.prendi(m, 'D', z.tiene);
  return t => { const k = z.t ?? t, f = E.ATTI_ALEX[z.gesto] || E.ATTI[z.gesto] || E.ANIME[z.gesto || 'fermo'], q = (z.gesto ? f : E.ATTI_ALEX.fermo)(k, m, z.q || {}); if (z.dritto) { q.testa = { rx: 0, ry: 0, rz: 0 }; q.bacino.x = q.bacino.rz = 0; q.occhi = 1; } if (z.faccia) E.facciaAlex(q, z.faccia); if (z.bocca) E.diceAlex(q, z.bocca[0], z.bocca[1]); if (z.seduta) E.seduto(q, z.seduta); for (const [n, v] of Object.entries(z.posa || {})) q[n] = typeof v === 'object' && !Array.isArray(v) ? { ...q[n], ...v } : v; m.posa(q); return m; };
}
const conFaccia = (gesto, faccia) => (t, m, q) => { const p = E.ATTI_ALEX[gesto](t, m, q); E.facciaAlex(p, faccia); return p; };
export const scene = {
  /** Sei secondi di prova: serve a vedere se il disegno regge quando si muove. Pose e facce una dopo l'altra, chiude con "Capisci?" e occhiolino. */
  moto: { durata: 6, prepara(p, z) { const m = p.metti(E.alex(), { x: 0 }); return t => { m.posa(E.fila(t, m, [[0, conFaccia('fianco', 'sicuro')], [1.0, conFaccia('foulard', 'determinato'), { da: 1 }, .35], [2.3, conFaccia('boh', 'ma che fai'), {}, .28], [3.3, conFaccia('conte', 'capisci'), {}, .40], [4.3, 'capisci', { da: 1 }, .35]])); p.camera({ pos: [0, 1.30, 9], guarda: [0, 1.08, 0], fov: 2 * Math.atan((z.altezza || 3.1) / 2 / 9) / G }); luce(p, z, [0, .8, 0]); }; } },
  /** Otto secondi per giudicare il viso: si gira, cambia faccia, la camera si avvicina, chiude con "Capisci?" e occhiolino. */
  mostra: { durata: 8, prepara(p, z) { const m = p.metti(E.alex(), { x: 0 }), S = (a, b, t) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u); }; return t => {
    m.posa(E.fila(t, m, [[0, conFaccia('fianco', 'sicuro')], [1.5, conFaccia('saluta', 'sorriso vero'), {}, .35], [2.9, conFaccia('boh', 'ma che fai'), {}, .28], [4.1, conFaccia('boss', 'risata'), {}, .35], [5.2, conFaccia('fianco', 'scettico'), {}, .40], [6.3, 'capisci', { da: 1 }, .35]]));
    m.radice.rotation.y = G * (48 * (1 - S(0, 1.5, t)) - 26 * S(1.4, 2.9, t) + 50 * S(2.8, 4.1, t) - 40 * S(4.2, 5.4, t) + 16 * S(5.6, 6.6, t)); const k = S(3.2, 5.6, t), a = 3.0 - 1.2 * k, y = 1.02 + .24 * k, d = 6 - 2.6 * k; p.camera({ pos: [-.05 * k, y + .16, d], guarda: [-.05 * k, y, 0], fov: 2 * Math.atan(a / 2 / d) / G }); luce(p, z, [0, .8, 0]); }; } },
  /** Undici secondi sul muso: parla, poi le facce con la bocca aperta e a denti stretti, chiude con "Capisci?". Serve a giudicare come si apre la bocca. */
  parla: { durata: 11, prepara(p, z) { const m = p.metti(E.alex(), { x: 0 }), S = (a, b, t) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u); };
    // bocche finte: [quando, quanto apre, quanto allarga (-1 = O)]. Ritmo dei video di Andrei: apre in 4-5 fotogrammi, tiene, passa da una forma all'altra. Servono solo alla prova, la voce vera usa il labiale
    const BO = [[.30, 0, .2], [.47, .85, .45], [.66, .78, .45], [.82, .28, 0], [.98, .48, -.95], [1.14, .44, -.95], [1.28, 0, -.2], [1.36, 0, 0], [1.52, .55, .8], [1.68, .32, .7], [1.84, .36, -.8], [2.02, 1, .5], [2.26, .88, .45], [2.42, .16, .1], [2.60, .60, -.95], [2.76, .50, -.95], [2.92, .22, .2], [3.08, .62, .6], [3.24, 0, .2], [3.56, 0, 0], [3.72, .42, -.9], [3.90, .90, .4], [4.12, .78, .5], [4.30, .30, .6], [4.48, 0, .2], [99, 0, .2]];
    return t => { const q = E.fila(t, m, [[0, conFaccia('fianco', 'sicuro')], [4.7, conFaccia('boh', 'ma che fai'), {}, .28], [5.8, conFaccia('boss', 'arrabbiato'), {}, .30], [6.8, conFaccia('boss', 'determinato'), {}, .30], [7.7, conFaccia('boss', 'risata'), {}, .32], [9.1, 'capisci', { da: 1 }, .35]]);
      if (t < 4.6) { const i = Math.max(1, BO.findIndex(b => b[0] > t)), [t0, a0, l0] = BO[i - 1], [t1, a1, l1] = BO[i], u = S(t0, t1, t), a = a0 + (a1 - a0) * u; q.bocca = a; q.larga = l0 + (l1 - l0) * u; q.testa.rx -= .055 * a; q.testa.rz += .045 * Math.sin(t * 1.9) * S(.2, .6, t) * (1 - S(4.2, 4.6, t)); q.testa.ry += .07 * Math.sin(t * 1.3 + .6) * S(.2, .6, t) * (1 - S(4.2, 4.6, t)); q.aria = (q.aria || 0) - .75 * S(.15, .5, t); q.ciglia = (q.ciglia || 0) + .25 * S(.15, .5, t) + .45 * a * (q.larga > 0 ? 1 : .5); }
      const ri = S(7.95, 8.15, t) * (1 - S(8.85, 9.1, t)); if (ri > 0) { const h = .5 + .5 * Math.cos((t - 8) * 2 * Math.PI * 4); q.bocca -= .30 * ri * h; q.testa.rx -= .05 * ri * (1 - h); q.bacino.y += .010 * ri * (1 - h); }
      m.posa(q); m.radice.rotation.y = G * (22 - 48 * S(5.6, 7.0, t) + 34 * S(7.5, 8.3, t) - 18 * S(9.0, 9.8, t));
      const a = 1.72, y = 1.27, d = 3.2; p.camera({ pos: [0, y + .10, d], guarda: [0, y, 0], fov: 2 * Math.atan(a / 2 / d) / G }); luce(p, z, [0, .8, 0]); }; } },
  figura: { durata: 1, prepara(p, z) { const f = mettiAlex(p, z), d = z.dist || 9, a = z.altezza || 2.3, y = z.y ?? .98; return t => { f(t); p.camera({ pos: [0, y + (z.su ?? .35), d], guarda: [0, y, 0], fov: 2 * Math.atan(a / 2 / d) / G }); luce(p, z, [0, .8, 0]); }; } },
  viso: { durata: 1, prepara(p, z) { const f = mettiAlex(p, z), d = z.dist || 4.2, a = z.altezza || 1.15, y = z.y ?? 1.42; return t => { f(t); p.camera({ pos: [0, y + (z.su ?? .02), d], guarda: [0, y, 0], fov: 2 * Math.atan(a / 2 / d) / G }); luce(p, z, [0, 1.3, 0], 1); }; } },
};

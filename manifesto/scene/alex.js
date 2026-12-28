// Le prove di Alex in Manifesto: figura girata di quanto si vuole, viso da vicino, prove con gli altri. Le usa manifesto/alex.py.
import * as E from '/js/elementi/tutti.js';
import { giorno } from '/js/luoghi/_base.js';
const STUDIO = (c, r = 1.5) => [{ tipo: 'sole', pos: [-.7, 1.05, .95], col: [1.65, 1.65, 1.75], centro: c, raggio: r, ampiezza: r * 1.25 }, { tipo: 'sole', pos: [.9, .55, .25], col: [.30, .32, .42], ombra: false, suolo: false }, { tipo: 'sole', pos: [.6, .6, -.9], col: [.45, .55, 1.0], ombra: false, suolo: false }];
const G = Math.PI / 180;
/** La luce: lo studio scuro, oppure (z.ora: 'mattina', 'pomeriggio'...) il cielo di giorno, come nei film. */
function luce(p, z, c, r) { if (!z.ora) { p.stato.amb = .17; p.luce(...STUDIO(c, r)); return; } const l = giorno()[z.ora]; l.prima(p); p.stato.amb = l.amb; p.luce(...l.luci()); }
/** z: giro (gradi), gesto, faccia, bocca [apre, larga], t, q (opzioni del gesto), posa (numeri da sommare), tiene */
export function mettiAlex(p, z, x = z.x || 0) {
  const m = p.metti(E.alex({ alto: z.alto }), { x, ry: (z.giro || 0) * G }); if (z.tiene) E.prendi(m, 'D', z.tiene);
  return t => { const k = z.t ?? t, f = E.ATTI_ALEX[z.gesto] || E.ATTI[z.gesto] || E.ANIME[z.gesto || 'fermo'], q = (z.gesto ? f : E.ATTI_ALEX.fermo)(k, m, z.q || {}); if (z.dritto) { q.testa = { rx: 0, ry: 0, rz: 0 }; q.bacino.x = q.bacino.rz = 0; q.occhi = 1; } if (z.faccia) E.facciaAlex(q, z.faccia); if (z.bocca) E.diceAlex(q, z.bocca[0], z.bocca[1]); if (z.seduta) E.seduto(q, z.seduta); for (const [n, v] of Object.entries(z.posa || {})) q[n] = typeof v === 'object' && !Array.isArray(v) ? { ...q[n], ...v } : v; m.posa(q); return m; };
}
export const scene = {
  figura: { durata: 1, prepara(p, z) { const f = mettiAlex(p, z), d = z.dist || 9, a = z.altezza || 2.3, y = z.y ?? .98; return t => { f(t); p.camera({ pos: [0, y + (z.su ?? .35), d], guarda: [0, y, 0], fov: 2 * Math.atan(a / 2 / d) / G }); luce(p, z, [0, .8, 0]); }; } },
  viso: { durata: 1, prepara(p, z) { const f = mettiAlex(p, z), d = z.dist || 4.2, a = z.altezza || 1.15, y = z.y ?? 1.42; return t => { f(t); p.camera({ pos: [0, y + (z.su ?? .02), d], guarda: [0, y, 0], fov: 2 * Math.atan(a / 2 / d) / G }); luce(p, z, [0, 1.3, 0], 1); }; } },
};

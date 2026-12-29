// La compagnia larga [PROPOSTA]: figura intera, viso da vicino e file di persone per i fogli e le schede degli NPC. Le usa manifesto/npc.py.
import * as E from '/js/elementi/tutti.js';
import { mix } from '/js/palco.js';
const STUDIO = (c, r = 1.5, k = 1) => [{ tipo: 'sole', pos: [-.7, 1.05, .95], col: [1.65 * k, 1.65 * k, 1.75 * k], centro: c, raggio: r, ampiezza: r * 1.25 }, { tipo: 'sole', pos: [.9, .55, .25], col: [.30, .32, .42], ombra: false, suolo: false }, { tipo: 'sole', pos: [.6, .6, -.9], col: [.45, .55, 1.0], ombra: false, suolo: false }];
const gradi = g => (g || 0) * Math.PI / 180;
/** z = { chi, vestito, plasma, gesto, q, faccia, t, giro, seduta, tiene:[lato, oggetto, opzioni], opzioni } */
function metti(p, z, x = 0, zz = 0) {
  const m = p.metti(E.attore(z.chi, { vestito: z.vestito, ...(z.opzioni || {}) }), { x, z: zz, ry: gradi(z.giro) }); if (z.trucco) for (const [d, n, ...x] of z.trucco) E[d][n](m, ...x); if (z.plasma) E.plasma(m, z.plasma); if (z.seduta) p.metti(E.sedia({}), { x, z: zz, ry: gradi(z.giro) });
  if (z.tiene) { if (E.PRESE[z.tiene[1]]) E.prendi(m, z.tiene[0], z.tiene[1], z.tiene[2] || {}); else m.tieni(z.tiene[0], E[z.tiene[1]](z.tiene[3] || {}), z.tiene[2] || {}); }
  return t => { const A = m.atti || {}, f = A[z.gesto] || E.ATTI[z.gesto] || E.BAGNI[z.gesto] || E.ANIME[z.gesto || 'fermo'], q = f(z.t ?? t, m, z.q || {}); if (!z.gesto) { q.testa.ry = q.testa.rz = q.bacino.x = q.bacino.rz = 0; q.occhi = 1; } if (z.seduta) E.seduto(q, z.seduta); if (z.faccia) E.faccia(q, z.faccia); if (z.bocca) { q.bocca = z.bocca[0]; q.larga = z.bocca[1]; } m.posa(q); m.muovi && m.muovi(t); return m; };
}
export const scene = {
  figura: { durata: 1, prepara(p, z) { const f = metti(p, z), d = 9, a = z.altezza || 2.0, y = z.y ?? .93; return t => { f(t); p.camera({ pos: [0, y + .55, d], guarda: [0, y, 0], fov: 2 * Math.atan(a / 2 / d) * 180 / Math.PI }); p.stato.amb = .17; p.stato.pelle = z.pelle ?? 2; p.luce(...STUDIO([0, .8, 0])); }; } },
  viso: { durata: 1, prepara(p, z) { const f = metti(p, z), d = 4.2, a = z.altezza || .92; return t => { const m = f(t), y = z.y ?? (m.alto - .30 * m.scala); p.camera({ pos: [0, y + .06, d], guarda: [0, y, 0], fov: 2 * Math.atan(a / 2 / d) * 180 / Math.PI }); p.stato.amb = .17; p.stato.pelle = z.pelle ?? 2; p.luce(...STUDIO([0, 1.3, 0], 1)); }; } },
  fila: { durata: 1, prepara(p, z) { const w = z.passo || .95, n = z.gente.length, F = z.gente.map((g, i) => metti(p, g, (i - (n - 1) / 2) * w, g.z || 0)), d = 14, a = z.altezza || 2.0, y = z.y ?? .93; return t => { F.forEach(f => f(t)); p.camera({ pos: [0, y + .8, d], guarda: [0, y, 0], fov: 2 * Math.atan(a / 2 / d) * 180 / Math.PI }); p.stato.amb = .17; p.stato.pelle = z.pelle ?? 2; p.luce(...STUDIO([0, .8, 0], Math.max(1.5, w * n * .7))); }; } },
};

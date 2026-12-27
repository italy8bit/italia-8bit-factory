// Le schede degli attori: figura intera girata di quanto si vuole, viso da vicino, confronto delle altezze. Le usa manifesto/cast.py.
import * as E from '/js/elementi/tutti.js';
import { giorno, spiaggia, disco } from '/scene/giorno.js';
import { LUCI } from '/scene/luci.js';
const STUDIO = (c, r = 1.5) => [{ tipo: 'sole', pos: [-.7, 1.05, .95], col: [1.65, 1.65, 1.75], centro: c, raggio: r, ampiezza: r * 1.25 }, { tipo: 'sole', pos: [.9, .55, .25], col: [.30, .32, .42], ombra: false, suolo: false }, { tipo: 'sole', pos: [.6, .6, -.9], col: [.45, .55, 1.0], ombra: false, suolo: false }];
const gradi = g => (g || 0) * Math.PI / 180;
/** Una persona pronta: { chi, vestito, gesto, q, faccia, t, giro, seduta }. */
function metti(p, z, x = 0) {
  const m = p.metti(E.attore(z.chi, { vestito: z.vestito, carnagione: z.carnagione }), { x, ry: gradi(z.giro) }); if (z.seduta) p.metti(E.sedia({ c: 'verde' }), { x, ry: gradi(z.giro), z: -.06 }); if (z.tiene === 'mazzo') m.tieni('D', E.mazzo(), { come: 'pugno', s: 1.5, dy: -.03 });
  return t => { const f = E.ATTI[z.gesto] || E.BAGNI[z.gesto] || E.ANIME[z.gesto || 'fermo'], q = f(z.t ?? t, m, z.q || {}); if (!z.gesto) { q.testa.ry = q.testa.rz = q.bacino.x = q.bacino.rz = 0; q.occhi = 1; } if (z.seduta) E.seduto(q, z.seduta); if (z.faccia) E.faccia(q, z.faccia); if (z.bocca) { q.bocca = z.bocca[0]; q.larga = z.bocca[1]; } m.posa(q); return m; };
}
export const scene = {
  figura: { durata: 1, prepara(p, z) { const f = metti(p, z), d = 9, a = z.altezza || 2.0, y = z.y ?? .93; return t => { f(t); p.camera({ pos: [0, y + .55, d], guarda: [0, y, 0], fov: 2 * Math.atan(a / 2 / d) * 180 / Math.PI }); p.stato.amb = .17; p.luce(...STUDIO([0, .8, 0])); }; } },
  viso: { durata: 1, prepara(p, z) { const f = metti(p, z), d = 4.2, a = z.altezza || .92; return t => { const m = f(t), y = (z.y ?? 1.42) * m.scala; p.camera({ pos: [0, y + .06, d], guarda: [0, y, 0], fov: 2 * Math.atan(a / 2 / d) * 180 / Math.PI }); p.stato.amb = .17; p.luce(...STUDIO([0, 1.3, 0], 1)); }; } },
  /** Le ombre sulla pelle: di giorno in spiaggia (z.ora) o in una delle luci della notte (z.luci). z.pelle 0 = come i film, .4 = calde; z.piu = luce in piu' dal lato in ombra. */
  ombre: { durata: 1, prepara(p, z) { const S = z.ora ? spiaggia(p, z.ora) : null, F = z.gente.map(g => metti(p, g, g.x || 0)); F.forEach((f, i) => { p.modelli[p.modelli.length - F.length + i].radice.position.z = z.gente[i].z || 0; }); return t => { F.forEach(f => f(t)); p.camera({ pos: z.pos || [0, 1.42, 3.0], guarda: z.guarda || [0, 1.36, 0], fov: z.fov || 38 }); if (S) { giorno(p, z.ora, [0, .8, 0], 4); disco(p, S.sole, z.ora); if (z.piu) p.stato.amb += z.piu; } else if (z.luci) { p.stato.amb = LUCI[z.luci].amb; p.luce(...LUCI[z.luci].luci(t)); } else { p.stato.amb = .17; p.luce(...STUDIO([0, 1.2, 0])); } p.stato.pelle = z.pelle || 0; }; } },
  fila: { durata: 1, prepara(p, z) { const w = z.passo || .95, F = z.gente.map((g, i) => metti(p, g, (i - (z.gente.length - 1) / 2) * w)), d = 14, a = z.altezza || 2.0, y = z.y ?? .93; return t => { F.forEach(f => f(t)); p.camera({ pos: [0, y + .8, d], guarda: [0, y, 0], fov: 2 * Math.atan(a / 2 / d) * 180 / Math.PI }); p.stato.amb = .17; p.luce(...STUDIO([0, .8, 0], w * F.length * .7)); p.stato.pelle = z.pelle || 0; }; } },
};

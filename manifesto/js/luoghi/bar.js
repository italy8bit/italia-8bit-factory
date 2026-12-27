// Il bar visto da dentro: bancone, bottiglie, macchina del caffe', due tavolini. Il barista guarda il pubblico, i clienti stanno davanti al bancone.
import * as E from '/js/elementi/tutti.js';
import { giorno, visi, luna } from './_base.js';
export function luogo(p, o = {}) {
  const m = p.metti(E.interno({ bottiglie: ['verde', 'bianco', 'azzurro', 'bianco'], ...o })); for (const [x, z, c] of [[-2.45, 1.75, 'rosso'], [2.5, 1.2, 'verde']]) { p.metti(E.tavolino({ colore: c }), { x, z }); for (const s of [-1, 1]) p.metti(E.sedia({ colore: c === 'rosso' ? 'verde' : 'rosso' }), { x, z: z + s * .62, ry: s > 0 ? Math.PI : 0 }); }
  p.metti(E.tazzina({}), { x: .15, y: .95, z: .12, s: .085 }); p.metti(E.cornetto(), { x: .78, y: .97, z: .05, s: .12, ry: .6 }); const S = [-1.5, 0, 1.5].map(x => [x, 2.42, .05]);
  return { nome: 'bar', segni: { cliente: { x: 0, z: .80, gira: 180 }, banco1: { x: -.50, z: .86, gira: 72 }, banco2: { x: .46, z: .86, gira: -72 }, banco3: { x: 1.35, z: .84, gira: -80 }, barista: { x: 0, z: -.72, gira: 0 }, barista2: { x: -1.15, z: -.80, gira: 20 }, porta: { x: 1.95, z: 2.95, gira: 180 }, centro: { x: .1, z: 1.75, gira: 0 }, tavoloA: { x: -2.45, z: 1.13, gira: 0, siedi: .47, tavola: true }, tavoloB: { x: -2.45, z: 2.37, gira: 180, siedi: .47, tavola: true }, tavolo2A: { x: 2.5, z: .58, gira: 0, siedi: .47, tavola: true }, tavolo2B: { x: 2.5, z: 1.82, gira: 180, siedi: .47, tavola: true } },
    prova: ['banco1', 'banco2'], limiti: { x: [-2.95, 2.95], y: [.12, 3.05], z: [-1.55, 4.4], mobili: [[-2.75, 2.75, -.33, .33, 1.05], [-2.9, -.6, -2.0, -1.3, 1.6]] }, punti: { macchina: [-1.5, 1.2, -1.6], bottiglie: [.75, 1.8, -2] },
    /** La vetrina sparisce quando la camera sta fuori, come una quinta di teatro. */
    muovi: (t, cam) => { if (m.vetrina) m.vetrina.radice.visible = cam.pos[2] < 3.2; },
    luci: { sera: { amb: .14, luci: () => [...S.map(q => ({ pos: q, col: [2.9, 2.85, 2.75], raggio: 4.2 })), visi([0, 1.9, 2.9], .8), visi([0, 1.7, -1.5], .5, 3)] },
      mattina: { amb: .30, luci: () => [{ tipo: 'sole', pos: [1.6, 1.35, 3], col: [1.9, 1.75, 1.6], centro: [0, 1, .4], ampiezza: 4 }, ...S.map(q => ({ pos: q, col: [1.2, 1.2, 1.2], raggio: 3.6, ombra: false })), visi([0, 1.7, -1.5], .6, 3)] },
      notte: { amb: .08, luci: () => [{ pos: S[1], col: [4.6, 4.4, 4.1], raggio: 4.4 }, { pos: [2.4, 2.2, 3.0], col: [.4, 1.2, 2.6], raggio: 4.5, ombra: false }, visi([-.3, 1.8, 2.8], .4)] } }, luce: 'sera' };
}

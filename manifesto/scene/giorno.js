// Il giorno in Manifesto: cielo, sole e ombre per tre momenti della stessa spiaggia. Foglio: python3 -m manifesto.fogli giorno
import * as E from '/js/elementi/tutti.js';
import { Modello } from '/js/forme.js';
const V = 1, B = 2, R = 3, A = 4;
/** cielo = [[altezza, famiglia, tono], ...] dall'orizzonte in su; sole = da dove viene la luce; disco = [direzione, grandezza, colore]. */
export const ORE = {
  mattina: { cielo: [[-1, B, 6], [.0, B, 6], [.10, A, 6], [.26, A, 5], [.62, A, 4]], sole: [-3.2, 1.9, 1.6], col: [2.0, 1.95, 1.9], amb: .52, disco: [[-.05, .27, -1], .06, 'bianco'] },
  mezzogiorno: { cielo: [[-1, A, 6], [.0, A, 6], [.07, A, 5], [.24, A, 4], [.60, A, 3]], sole: [.5, 5, 1.1], col: [2.6, 2.6, 2.6], amb: .50, disco: [[-.10, .33, -1], .05, 'bianco'] },
  pomeriggio: { cielo: [[-1, R, 6], [.0, R, 6], [.09, B, 6], [.24, A, 6], [.44, A, 5], [.80, A, 4]], sole: [2.6, 1.7, 3.0], col: [2.3, 1.85, 1.65], amb: .44, disco: [[-.01, .10, -1], .075, 'rosso'] },
};
/** Da chiamare a ogni fotogramma: mette cielo e luce del giorno. centro = dove servono le ombre; verso = -1 quando la camera guarda la spiaggia dal mare (il sole resta davanti ai visi). */
export function giorno(p, ora, centro = [0, 0, 1.5], ampiezza = 6, verso = 1) {
  const o = ORE[ora]; p.stato.cielo = o.cielo; p.stato.suolo = false; p.stato.stelle = null; p.stato.amb = o.amb; p.stato.glow = .5; p.stato.glowR = 7; p.luce({ tipo: 'sole', pos: o.sole.map((v, i) => i === 1 ? v : v * verso), col: o.col, centro, ampiezza, mappa: 3072 }, { tipo: 'sole', pos: [-.4 * verso, 1.2, 3 * verso], col: o.schiara || [.42, .42, .44], ombra: false }); return o;
}
export const disco = (p, d, ora) => { const [v, r] = ORE[ora].disco, c = p.stato.camera.pos, l = Math.hypot(...v), k = 200; d.radice.position.set(...v.map((x, i) => c[i] + x / l * k)); d.radice.scale.setScalar(r * k); };
export function spiaggia(p, ora) {
  p.metti(E.sabbia()); const mare = p.metti(E.mare({ sole: ORE[ora].disco[0][0] })), sole = p.metti(E.sole({ colore: ORE[ora].disco[2] })); sole.bordo = 0; const b = p.metti(E.barca({}), { x: 6.5, z: -26, ry: .5, s: 1.4, y: -.1 }), g = [0, 1].map(i => p.metti(E.gabbiano(), { x: -1.5 + i * 2.6, y: 3.9 + i * .6, z: -4 - i, ry: 1.9, rz: .1, s: 1.1 })); return { mare, sole, b, g };
}
const nonnaSeduta = (t, m) => { const q = E.ANIME.fermo(t, m, {}); E.seduto(q, .42); q.busto.rx = -.12; for (const l of ['S', 'D']) Object.assign(q[l], { p: [.12, .98, .24], gomito: [1, -.3, -.3], dita: [-.8, .1, .5], palmo: [0, -1, .1], forma: E.MANI.rilassata }); return q; };
export const scene = {
  larga: { durata: 4, prepara(p, z) {
    const ora = z.ora, S = spiaggia(p, ora); p.metti(E.ombrellone({ c1: 'rosso' }), { x: 1.05, z: 1.2, rz: -.05 }); p.metti(E.sdraio({ colore: 'verde' }), { x: .78, z: 1.75, ry: -.4 }); p.metti(E.asciugamano({ colore: 'rosso' }), { x: -.62, z: 1.75, ry: .1, y: .02 }); p.metti(E.secchiello({}), { x: -1.0, z: 2.75, ry: .4 });
    const n = p.metti(E.recita(E.gente('nonna'), { ciglia: false }), { x: .78, z: 1.78, ry: -.4 }), a = p.metti(E.attrice({ costume: 'verde' }), { x: -.55, z: 1.45, ry: .16 });
    return t => { p.camera({ pos: [.0, 1.8, 7.4], guarda: [.08, 1.52, 0], fov: 42 }); const o = giorno(p, ora); disco(p, S.sole, ora); S.g.forEach((g, i) => g.batti(t + i * .4)); n.posa(nonnaSeduta(t, n));
      const q = E.ATTI[z.atto || 'gala'](t, a, {}); a.posa(q); }; } },
  primo: { durata: 4, prepara(p, z) {
    const ora = z.ora, S = spiaggia(p, ora), a = p.metti(E.attrice({ costume: 'verde' }), { x: z.x || 0, z: 1.3, ry: z.ry || 0 }), pe = z.pesca ? a.tieni('D', E.pesca({ morsa: true }), { come: 'palmo', s: .082, y: -.10, z: .035, dy: .075, ry: z.gira ?? 0 }) : null; if (z.ombra) p.metti(E.ombrellone({ c1: 'rosso' }), { x: .5, z: .9 }); if (z.cabine) [['rosso', -2.4], ['verde', -.9], ['azzurro', .6], ['rosso', 2.1]].forEach(([c, x]) => p.metti(E.cabina({ colore: c }), { x, z: -.2 }));
    const n = z.nonna ? p.metti(E.recita(E.gente('nonna'), { ciglia: false }), { x: z.nonna[0], z: z.nonna[1], ry: z.nonna[2] }) : null;
    return t => { p.camera({ pos: z.pos || [0, 1.5, 3.35], guarda: z.guarda || [0, 1.36, 1.3], fov: z.fov || 38 }); giorno(p, ora, [0, .8, 1.3], 4); disco(p, S.sole, ora); if (z.cabine) S.mare.radice.visible = false;
      const q = E.ATTI[z.atto](t, a, { w: 0 }); Object.assign(q, z.viso || {}); if (z.pesca) { Object.assign(q.D, { p: [.13, 1.13, .34], gomito: [.9, -.8, -.1], dita: [-.35, .1, .9], palmo: [0, 1, .05], forma: E.MANI.tazza }); q.sguardo = [-.35, -.8]; q.testa.rx = .1; } a.posa(q); if (n) { const u = (E.ATTI[z.attoN] || E.ANIME[z.attoN])(t, n, {}); Object.assign(u, z.visoN || {}); n.posa(u); } }; } },
  /** "I'm free!": la corsa verso l'acqua. */
  corsa: { durata: 4, prepara(p, z) {
    const S = spiaggia(p, z.ora), a = p.metti(E.attrice({ costume: 'verde' }), { x: 0, z: 1.2, ry: -.75 }); p.metti(E.secchiello({}), { x: .75, z: 2.0, ry: .4 }); p.metti(E.ombrellone({ c1: 'verde' }), { x: 2.0, z: .9 });
    return t => { p.camera({ pos: [-.5, .62, 5.4], guarda: [.02, 1.02, 1.2], fov: 38, rullio: -4 }); const o = giorno(p, z.ora); disco(p, S.sole, z.ora); S.g.forEach((g, i) => g.batti(t + i * .4)); const q = E.ANIME.cammina(t, a, { giro: .5, passo: .95, fase: z.fase ?? .02 }); q.busto.rx = .2; Object.assign(q, { bocca: .95, ciglia: 1.4, sorriso: 1, occhi: 1.1 }); const b = E.ATTI.cielo(t, a, {}); q.S = b.S; q.D = b.D; q.testa.ry = .5; q.corpo.y += .06; a.posa(q); }; } },
};

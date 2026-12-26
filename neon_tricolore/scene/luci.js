// Vocabolario delle luci: stessa scena, stessa inquadratura, otto luci diverse. opz = {luce: nome}. Da qui si sceglie la luce quando si scrive una scheda di regia.
import * as E from '/js/elementi/tutti.js';
import { Modello, box, cil, cap, ell, sfera } from '/js/forme.js';
const punto = (pos, col, raggio, o = {}) => ({ pos, col, raggio, ...o }), faro = (pos, guarda, apertura, col, o = {}) => ({ tipo: 'faro', pos, guarda, apertura, sfuma: .4, col, raggio: 9, ...o }), QUI = [.12, 1.2, 0];
/** Ogni luce: la sorgente che si vede in scena (cosa) e le luci vere (luci). muro: false = all'aperto. */
export const LUCI = {
  finestra: { luci: () => [{ tipo: 'finestra', pos: [-.72, .5, 1.1], col: [2.5, 2.5, 2.65], centro: [-.02, 1.42, 0], finestra: .74, ampiezza: 2.6 }], amb: .17 },
  lampadina: { cosa: m => m.p('filo', 'blu', cil(.012, .012, 1.2, 6), { x: .56, y: 2.02, z: .1 }).p('bulbo', 'bianco', sfera(.075, 18), { x: .56, y: 1.92, z: .1, luce: 1, ombra: false }), luci: () => [punto([.56, 1.9, .1], [2.3, 2.3, 2.45], 3.6)], amb: .12 },
  controluce: { muro: false, luci: () => [faro([-.8, 2.7, -2.6], [.05, .8, .1], 30, [8.5, 8.5, 9.1], { raggio: 10 })], amb: .10 },
  taglio: { luci: () => [faro([-3.0, 1.8, .55], [0, 1.25, .05], 15, [6.5, 6.5, 6.9])], amb: .10 },
  candela: { cosa: m => m.p('cera', 'bianco', cil(.028, .03, .16, 14), { x: .56, y: .79, z: .5, luce: .3 }).p('fiamma', 'rosso', ell(.024, .058, .024, 14), { x: .56, y: 1.01, z: .5, luce: 1, ombra: false }), luci: t => [punto([.56, 1.05, .5], [3.6, 1.0, .75].map(v => v * (1 + .08 * Math.sin(t * 9))), 3.0)], amb: .09 },
  neon: { cosa: m => m.p('tubo', 'rosso', cap([-.86, .9, -1.02], [-.86, 2.05, -1.02], .035, .035), { luce: 1, ombra: false }), luci: () => [punto([-1.0, 1.55, -.3], [4.6, .5, .8], 4.5), punto([1.6, 1.9, 1.6], [.35, .45, 1.2], 5, { ombra: false })], amb: .10 },
  azzurra: { luci: () => [faro([2.5, 2.2, .5], QUI, 24, [.9, 3.6, 6.4]), punto([.95, 1.75, -.7], [.5, 2.2, 3.9], 3, { ombra: false })], amb: .12 },
  tricolore: { luci: () => [faro([-2.7, 1.9, 1.0], QUI, 19, [.35, 5.2, 1.9]), faro([2.7, 1.9, 1.0], QUI, 19, [5.6, .4, .75]), faro([.2, 3.5, .7], [.1, .9, -.05], 21, [2.2, 2.2, 2.3]), punto([-.75, 1.6, -.62], [.6, 5.4, 1.9], 2.6, { ombra: false }), punto([1.1, 1.6, -.62], [5.2, .45, .8], 2.6, { ombra: false })], amb: .10 },
};
export const scene = {
  luci: { durata: 2, prepara(p, z) {
    const L = LUCI[z.luce || 'finestra'], s = new Modello('sorgente'); if (L.muro !== false) { const m = p.metti(new Modello('muro')); m.p('muro', 'blu', box(7, 3.6, .16), { z: -1.2, y: 0 }).p('zoccolo', 'blu', box(7, .16, .22), { z: -1.17, y: 0 }); }
    if (L.muro === false) p.stelle(120); if (L.cosa) { L.cosa(s); p.metti(s); }
    const n = p.metti(E.gente(z.chi || 'nonno'), { x: -.16, z: -.12, ry: .16 }); p.metti(E.tavolino({}), { x: .62, z: .34, s: 1 }); p.metti(E.moka(), { x: .78, y: .79, z: .3, s: .13, ry: .7 }); p.metti(E.tazzina({}), { x: .48, y: .79, z: .26, s: .1, ry: -.5 });
    return t => { n.anima(z.anima || 'conte', t); p.camera({ pos: [.5, 1.66, 3.5], guarda: [.17, 1.33, 0], fov: 27.5 }); p.stato.amb = L.amb; p.luce(...L.luci(t)); }; } },
};

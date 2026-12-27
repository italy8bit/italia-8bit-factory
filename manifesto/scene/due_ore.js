// "The Two-Hour Rule": un quadro per ogni battuta, per ascoltare le voci prima di animare. I quadri si descrivono nel copione (regie/two_hours_copione.json, "quadri"); la regia vera viene dopo.
// La posa e' ferma (FERMO): si muovono solo viso e bocca di chi parla.
import * as E from '/js/elementi/tutti.js';
import { giorno, disco, spiaggia } from '/scene/giorno.js';
import { voce } from '/js/voce.js';
const FERMO = .3;
const COSE = {
  ombrellone: (p, o) => p.metti(E.ombrellone({ c1: 'rosso' }), { x: 1.05, z: 1.2, rz: -.05, ...o }), sdraio: p => p.metti(E.sdraio({ colore: 'verde' }), { x: .78, z: 1.75, ry: -.4 }), telo: p => p.metti(E.asciugamano({ colore: 'rosso' }), { x: -.62, z: 1.75, ry: .1, y: .02 }),
  secchio: p => p.metti(E.secchiello({}), { x: -1.0, z: 2.75, ry: .4 }), cabine: p => [['rosso', -4.2], ['verde', -2.5], ['azzurro', -.8], ['rosso', .9], ['verde', 2.6], ['azzurro', 4.3]].forEach(([c, x]) => p.metti(E.cabina({ colore: c }), { x, z: 8.6, ry: Math.PI })),
  ombrelloni: p => [['verde', -3.4, 5.2], ['rosso', 3.2, 5.6]].forEach(([c, x, z]) => p.metti(E.ombrellone({ c1: c }), { x, z })),
};
/** Una persona del quadro: { x, z, ry, atto, q, viso e posa: campi della posa, braccia: gesto da cui prendere solo le braccia, testa: [rx, ry, rz], seduta, pesca, gira, mano: dove tiene la pesca }. */
function metti(p, m, z, V, chi) {
  p.metti(m, { x: z.x || 0, z: z.z || 0, y: z.y || 0, ry: z.ry || 0 }); if (z.pesca) m.tieni('D', E.pesca({ morsa: z.pesca === 'morsa' }), { come: 'palmo', s: .082, y: -.10, z: .035, dy: .075, ry: z.gira ?? 0 });
  return t => { const f = E.ATTI[z.atto] || E.ANIME[z.atto || 'fermo'], q = f(FERMO, m, z.q || {}); if (z.seduta) E.seduto(q, z.seduta); if (z.pesca && z.atto !== 'porge') Object.assign(q.D, { p: z.mano || [.25, 1.24, .30], gomito: [.9, -.8, -.1], dita: [-.35, .1, .9], palmo: [0, 1, .05], forma: E.MANI.tazza });
    if (z.braccia) { const b = (E.ATTI[z.braccia] || E.ANIME[z.braccia])(FERMO, m, {}); q.S = b.S; q.D = b.D; } Object.assign(q, z.posa || {}, z.viso || {}); if (z.testa) { q.testa.rx += z.testa[0]; q.testa.ry += z.testa[1]; q.testa.rz += z.testa[2] || 0; } if (z.busto) q.busto.rx += z.busto; q.occhi = z.viso?.occhi ?? 1; if (V) V.recita(q, chi, t, .8); m.posa(q); };
}
export const scene = {
  quadro: { durata: 4, prepara(p, z) {
    const S = spiaggia(p, z.ora), V = z.voce && voce(z), chi = [z.lei && metti(p, E.attrice({ costume: 'verde' }), z.lei, V, 'lei'), z.nonna && metti(p, E.recita(E.gente('nonna'), { ciglia: false }), z.nonna, V, 'nonna')].filter(Boolean); (z.cose || []).forEach(k => Array.isArray(k) ? COSE[k[0]](p, k[1]) : COSE[k](p));
    return t => { p.camera({ fov: 38, rullio: 0, ...z.cam }); giorno(p, z.ora, z.centro || [0, .6, 1.4], z.largo || 5, z.verso || 1); disco(p, S.sole, z.ora); S.sole.radice.visible = z.verso !== -1; S.g.forEach((g, i) => g.batti(FERMO + i * .4)); chi.forEach(f => f(t)); }; } },
};

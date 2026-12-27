// Il vicolo di Napoli, di notte o di giorno: case ai lati, panni stesi, lanterne, Vesuvio in fondo. Si cammina lungo x; il pubblico guarda dal lato aperto.
import * as E from '/js/elementi/tutti.js';
import { Modello, box } from '/js/forme.js';
import { giorno, visi, luna } from './_base.js';
export function luogo(p, o = {}) {
  p.stelle(120); const V = E.vicolo(p, o), D = V.lanterne, sasso = p.metti(new Modello('selciato')); sasso.p('strada', 'blu', box(60, .02, 4.4), { x: -12, y: -.03, z: 5.7, motivo: 'griglia', passo: .55, lucido: .35, alfa: 1 });
  return { nome: 'vicolo', segni: { centro: { x: -1.2, z: 5.4, gira: -90 }, sinistra: { x: -1.75, z: 5.5, gira: 80 }, destra: { x: -.80, z: 5.5, gira: -80 }, fondo: { x: -9, z: 5.6, gira: 90 }, vicino: { x: 2.6, z: 5.6, gira: -90 }, muroA: { x: -2.4, z: 4.0, gira: 0 }, muroB: { x: -3.4, z: 7.3, gira: 180 }, porta: { x: .3, z: 4.05, gira: 0 } }, prova: ['sinistra', 'destra'], limiti: { x: [-20, 9], y: [.12, 7], z: [3.75, 7.65] }, sponda: 1,
    muovi: t => V.muovi(t),
    luci: { notte: { amb: .15, luci: () => [luna({ pos: [-2.4, 3.4, .6], forza: 1.1, centro: [-2, 1, 5.7], ampiezza: 7 }), ...D.map(q => ({ pos: q, col: [2.8, 2.7, 2.55], raggio: 5 })), { pos: [.6, 2.2, 4.4], col: [3.0, .7, .75], raggio: 3.4, ombra: false }, visi([1.0, 1.9, 6.3], .95, 4.4)] }, ...giorno({ centro: [-2, 1, 5.7], ampiezza: 8 }) }, luce: 'notte' };
}

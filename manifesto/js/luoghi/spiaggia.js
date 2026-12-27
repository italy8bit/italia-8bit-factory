// La spiaggia, solo di giorno: sabbia, mare, cabine a righe, ombrelloni. Il pubblico sta dalla parte della sabbia e guarda il mare; con o.verso "terra" guarda le cabine.
import * as E from '/js/elementi/tutti.js';
import { giorno, CIELI, lontano } from './_base.js';
export function luogo(p, o = {}, z = {}) {
  p.metti(E.sabbia()); const mare = p.metti(E.mare({ sole: -.1 })), sole = p.metti(E.sole({ colore: 'bianco' })); sole.bordo = 0; p.metti(E.barca({}), { x: 6.5, z: -26, ry: .5, s: 1.4, y: -.1 }); const g = [0, 1].map(i => p.metti(E.gabbiano(), { x: -1.5 + i * 2.6, y: 3.9 + i * .6, z: -4 - i, ry: 1.9, rz: .1, s: 1.1 }));
  if (o.vuota !== true) { p.metti(E.ombrellone({ c1: 'rosso' }), { x: 1.35, z: 1.0, rz: -.05 }); p.metti(E.sdraio({ colore: 'verde' }), { x: 1.05, z: 1.6, ry: -.4 }); p.metti(E.asciugamano({ colore: 'rosso' }), { x: -1.2, z: 1.75, ry: .1, y: .02 }); p.metti(E.secchiello({}), { x: -1.75, z: 2.6, ry: .4 }); }
  const ora = [].concat(z.luce || 'mezzogiorno').flat().find(x => CIELI[x]) || 'mezzogiorno', d = CIELI[ora].disco;
  return { nome: 'spiaggia', segni: { centro: { x: 0, z: 1.6, gira: 0 }, sinistra: { x: -.48, z: 1.6, gira: 60 }, destra: { x: .46, z: 1.6, gira: -60 }, riva: { x: -.3, z: .25, gira: 160 }, sdraio: { x: 1.05, z: 1.63, gira: -23, siedi: .42 }, lontano: { x: -3, z: 2.6, gira: 70 } }, prova: ['sinistra', 'destra'], limiti: { y: [.14, 9], z: [.6, 14] }, muovi: (t, cam) => { g.forEach((x, i) => x.batti(t + i * .4)); lontano(sole, d[0], d[1], cam); }, luci: giorno({ centro: [0, .8, 1.5], ampiezza: 6 }), luce: ora };
}

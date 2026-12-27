// Il vuoto: buio, pavimento appena visibile e un faro. Per chi racconta, per le confessioni e per i personaggi storici che si presentano.
import * as E from '/js/elementi/tutti.js';
/** segni = dove si sta: x, z in metri, gira in gradi (0 = verso il pubblico, + = verso la nostra destra), siedi = altezza della sedia. */
export function luogo(p, o = {}) {
  if (o.stelle) p.stelle(130);
  return { nome: 'nero', segni: { centro: { x: 0, z: 0, gira: 0 }, sinistra: { x: -.46, z: 0, gira: 62 }, destra: { x: .46, z: 0, gira: -62 }, dietro: { x: 0, z: -1.1, gira: 0 }, lontano: { x: 0, z: -4, gira: 0 } }, limiti: { y: [.12, 9] },
    luci: { faro: { amb: .10, luci: () => [{ tipo: 'faro', pos: [.7, 3.6, 3.0], guarda: [0, 1.0, 0], apertura: 19, sfuma: 5, col: [25, 25, 26], raggio: 10 }, { tipo: 'punto', pos: [-1.6, 2.2, -1.4], col: [.5, .9, 2.6], raggio: 4, ombra: false }] }, fuoco: { amb: .08, luci: t => [{ tipo: 'punto', pos: [.8, .7, 1.2], col: [3.8, 1.15, .75].map(v => v * (1 + .10 * Math.sin(t * 11) + .05 * Math.sin(t * 23))), raggio: 4.2 }, { tipo: 'punto', pos: [-1.4, 2.4, -1.2], col: [.4, .7, 2.2], raggio: 4, ombra: false }] }, tricolore: { amb: .09, luci: () => [{ tipo: 'faro', pos: [-2.6, 2.6, 1.6], guarda: [0, 1.1, 0], apertura: 20, sfuma: 5, col: [.4, 6.0, 2.2], raggio: 9 }, { tipo: 'faro', pos: [2.6, 2.6, 1.6], guarda: [0, 1.1, 0], apertura: 20, sfuma: 5, col: [6.4, .5, .85], raggio: 9 }, { tipo: 'faro', pos: [.2, 3.8, 2.2], guarda: [0, 1.0, 0], apertura: 17, sfuma: 5, col: [4.2, 4.2, 4.4], raggio: 9 }] } }, luce: 'faro' };
}

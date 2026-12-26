import * as E from '/js/elementi/tutti.js';
import { Camera } from '/js/palco.js';
export const scene = {
  caffe: { durata: 1, prepara(p) { p.metti(E.moka(), { x: -.62, z: -.35, s: 1.12, ry: .5 }); p.metti(E.tazzina(), { x: .55, z: 1, s: .8, ry: -.5 }); p.metti(E.basilico(), { x: .95, z: -1.35 });
    return () => { p.camera({ pos: [0, 5.4, 10.5], guarda: [.12, 1.45, 0], fov: 37 }); p.stato.amb = .15; p.luce({ tipo: 'finestra', pos: [-2.6, 2.7, 1.5], col: [2.5, 2.5, 2.6], raggio: 7, centro: [.1, 0, .75] }, { tipo: 'sole', pos: [3, 2.2, -3], col: [.4, .5, .95], ombra: false }); }; } },
};

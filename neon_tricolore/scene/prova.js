// Banco di prova: scene ferme per controllare motore, set e personaggi.
import * as E from '/js/elementi/tutti.js';
import { Camera } from '/js/palco.js';
const RETRO = { tipo: 'sole', pos: [3, 2.2, -3], col: [.4, .5, .95], ombra: false, suolo: false };
export const scene = {
  caffe: { durata: 1, prepara(p) { p.metti(E.moka(), { x: -.62, z: -.35, s: 1.12, ry: .5 }); p.metti(E.tazzina(), { x: .55, z: 1, s: .8, ry: -.5 }); p.metti(E.basilico(), { x: .95, z: -1.35 });
    return () => { p.camera({ pos: [0, 5.4, 10.5], guarda: [.12, 1.45, 0], fov: 37 }); p.stato.amb = .15; p.luce({ tipo: 'finestra', pos: [-2.6, 2.7, 1.5], col: [2.5, 2.5, 2.6], raggio: 7, centro: [.1, 0, .75] }, RETRO); }; } },
  interno: { durata: 1, prepara(p, z) { p.metti(E.interno()); const b = p.metti(E.gente('barista'), { x: .1, z: -.62 }), c = p.metti(E.gente('signora'), { x: .3, z: .72, ry: Math.PI }); p.metti(E.tazzina(), { x: .05, y: .95, z: .05, s: .085 });
    return t => { b.anima('fermo', t); c.anima('fermo', t); p.camera(z.cam || { pos: [1.2, 1.7, 3.0], guarda: [.1, 1.2, -.4], fov: 40 }); p.stato.amb = .14; p.luce({ pos: [0, 2.3, .05], col: [5, 5, 5.2], raggio: 5 }, { pos: [-1.5, 2.3, .05], col: [3, 3, 3.1], raggio: 4.5 }, { tipo: 'punto', pos: [2, 1.8, -1.2], col: [.5, .7, 1.8], raggio: 4, ombra: false }); }; } },
  macro: { durata: 1, prepara(p, z) { p.metti(E.macchina(), { s: 10 }); p.metti(E.tazzina({ piattino: false }), { x: -2, y: 1.13, z: 1.0, s: .72 }); return t => { p.camera(z.cam || { pos: [-1.2, 2.6, 6.6], guarda: [-1.9, 1.9, 1], fov: 34 }); p.luce({ tipo: 'sole', pos: [-1, 1.4, 1.2], col: [1.6, 1.6, 1.7], centro: [-2, 1, 0], ampiezza: 6 }, { pos: [2, 3, 3], col: [6, .8, 1.2], raggio: 9 }); }; } },
  sella: { durata: 1, prepara(p, z) { const v = p.metti(E.scooter(), { s: .88 }), r = E.gente('ragazza'); p.metti(r, { x: -.16, ry: Math.PI / 2 }); return t => { r.anima('guida', t); const a = (z.giro || 0) * Math.PI / 180; p.camera({ pos: [4.4 * Math.sin(a), 1.5, 4.4 * Math.cos(a)], guarda: [0, .8, 0], fov: 26 }); p.luce({ tipo: 'sole', pos: [-.7, 1.1, .85], col: [1.7, 1.7, 1.8], raggio: 1.8, ampiezza: 2 }, RETRO); }; } },
  gatto: { durata: 1, prepara(p) { p.metti(E.gatto()); return t => { p.camera({ pos: [.7, .6, 1.7], guarda: [0, .24, 0], fov: 22 }); p.luce({ tipo: 'sole', pos: [-.7, 1.1, .85], col: [1.7, 1.7, 1.8], raggio: .8, ampiezza: .6 }, RETRO); }; } },
};

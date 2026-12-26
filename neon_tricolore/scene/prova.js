// Banco di prova: scene ferme per controllare motore, set e personaggi.
import * as E from '/js/elementi/tutti.js';
import { Camera } from '/js/palco.js';
import { T } from '/js/forme.js';
const RETRO = { tipo: 'sole', pos: [3, 2.2, -3], col: [.4, .5, .95], ombra: false, suolo: false };
export const scene = {
  caffe: { durata: 1, prepara(p) { p.metti(E.moka(), { x: -.62, z: -.35, s: 1.12, ry: .5 }); p.metti(E.tazzina(), { x: .55, z: 1, s: .8, ry: -.5 }); p.metti(E.basilico(), { x: .95, z: -1.35 });
    return () => { p.camera({ pos: [0, 5.4, 10.5], guarda: [.12, 1.45, 0], fov: 37 }); p.stato.amb = .15; p.luce({ tipo: 'finestra', pos: [-2.6, 2.7, 1.5], col: [2.5, 2.5, 2.6], raggio: 7, centro: [.1, 0, .75] }, RETRO); }; } },
  interno: { durata: 1, prepara(p, z) { p.metti(E.interno()); const b = p.metti(E.gente('barista'), { x: .1, z: -.62 }), c = p.metti(E.gente('signora'), { x: .3, z: .72, ry: Math.PI }); p.metti(E.tazzina(), { x: .05, y: .95, z: .05, s: .085 });
    return t => { b.anima('fermo', t); c.anima('fermo', t); p.camera(z.cam || { pos: [1.2, 1.7, 3.0], guarda: [.1, 1.2, -.4], fov: 40 }); p.stato.amb = .14; p.luce({ pos: [0, 2.3, .05], col: [5, 5, 5.2], raggio: 5 }, { pos: [-1.5, 2.3, .05], col: [3, 3, 3.1], raggio: 4.5 }, { tipo: 'punto', pos: [2, 1.8, -1.2], col: [.5, .7, 1.8], raggio: 4, ombra: false }); }; } },
  macro: { durata: 1, prepara(p, z) { p.metti(E.macchina(), { s: 10 }); p.metti(E.tazzina({ piattino: false }), { x: -2, y: 1.13, z: 1.0, s: .72 }); return t => { p.camera(z.cam || { pos: [-1.2, 2.6, 6.6], guarda: [-1.9, 1.9, 1], fov: 34 }); p.luce({ tipo: 'sole', pos: [-1, 1.4, 1.2], col: [1.6, 1.6, 1.7], centro: [-2, 1, 0], ampiezza: 6 }, { pos: [2, 3, 3], col: [6, .8, 1.2], raggio: 9 }); }; } },
  sella: { durata: 1, prepara(p, z) { const v = p.metti(E.scooter(), { s: .72 }), r = E.gente('ragazza'); p.metti(r, { x: -.2, ry: Math.PI / 2 }); return t => { r.anima('guida', t); const a = (z.giro || 0) * Math.PI / 180; p.camera({ pos: [4.4 * Math.sin(a), 1.5, 4.4 * Math.cos(a)], guarda: [0, .78, 0], fov: 26 }); p.luce({ tipo: 'sole', pos: [-.7, 1.1, .85], col: [1.7, 1.7, 1.8], raggio: 1.8, ampiezza: 2 }, RETRO); }; } },
  gatto: { durata: 1, prepara(p) { p.metti(E.gatto()); return t => { p.camera({ pos: [.7, .6, 1.7], guarda: [0, .24, 0], fov: 22 }); p.luce({ tipo: 'sole', pos: [-.7, 1.1, .85], col: [1.7, 1.7, 1.8], raggio: .8, ampiezza: .6 }, RETRO); }; } },
};
Object.assign(scene, {
  vicolo: { durata: 4, prepara(p, z) { const v = E.vicolo(p); p.metti(E.interno()); p.stelle(140); const m = p.metti(E.gente('musicista'), { x: -5.2, z: 5.2, ry: 1.2 });
    return t => { v.muovi(t); m.anima('suona', t); p.camera(z.cam || { pos: [-.8, 1.5, 6.1], guarda: [-7, 2.4, 5.4], fov: 52 }); p.stato.amb = .15; p.luce({ pos: v.lanterne[0], col: [7, 7, 7.4], raggio: 9 }, { pos: v.lanterne[1], col: [5, 5, 5.6], raggio: 9 }, { pos: [0, 2.3, 1.2], col: [4, 4, 4.3], raggio: 6 }, { tipo: 'sole', pos: [-.6, .5, .25], col: [.22, .3, .7], ombra: false }); }; } },
});
// Misure di un elenco di elementi (opz.e = [["nome", {opzioni}], ...]): larghezza, altezza, profondita' in metri, scritte nel registro.

scene.misure = { durata: 1, prepara(p, z) { const tutti = x => [x, ...x.figli.flatMap(tutti)]; for (const [e, o] of z.e) { const m = E[e](o || {}); m.radice.updateMatrixWorld(true); const b = new T.Box3(), q = new T.Vector3(); for (const n of tutti(m)) for (const s of n.pezzi) { if (s.parte === 'fascio') continue; const M = n.nodi[s.su].matrixWorld, a = s.g.attributes.position; for (let i = 0; i < a.count; i++) b.expandByPoint(q.fromBufferAttribute(a, i).applyMatrix4(M)); } console.log(e + ' x ' + [b.min.x, b.max.x].map(v => v.toFixed(2)) + '  y ' + [b.min.y, b.max.y].map(v => v.toFixed(2)) + '  z ' + [b.min.z, b.max.z].map(v => v.toFixed(2)) + '  nodi ' + Object.keys(m.nodi).join(',').slice(0, 90) + '  extra ' + Object.keys(m).filter(k => !['nome', 'radice', 'nodi', 'pezzi', 'figli', 'glow', 'bordo'].includes(k)).join(',')); } p.metti(E.tazzina()); return () => { }; } };

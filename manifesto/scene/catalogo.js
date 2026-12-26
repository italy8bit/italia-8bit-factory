// Catalogo: un elemento per fotogramma, su un piano con la sua luce. opz: {e:"nome", o:{opzioni}, r:raggio, y:altezza centro, giro, alt, luce}
import * as E from '/js/elementi/tutti.js';
import { T } from '/js/forme.js';
export const scene = { uno: { durata: 4, prepara(p, z) {
  const m = p.metti(E[z.e](z.o || {})); m.radice.updateMatrixWorld(true); const b = new T.Box3(), q = new T.Vector3(), tutti = x => [x, ...x.figli.flatMap(tutti)]; for (const n of tutti(m)) for (const s of n.pezzi) { if (s.parte === 'fascio') continue; const M = n.nodi[s.su].matrixWorld, a = s.g.attributes.position; for (let i = 0; i < a.count; i++) b.expandByPoint(q.fromBufferAttribute(a, i).applyMatrix4(M)); }
  if (z.appoggia !== false) { m.radice.position.y -= b.min.y - (z.su || 0); b.translate(new T.Vector3(0, -b.min.y + (z.su || 0), 0)); }
  const R = z.r || b.getSize(new T.Vector3()).length() / 2, c = b.getCenter(new T.Vector3()), g = (z.giro ?? 28) * Math.PI / 180, al = (z.alt ?? 20) * Math.PI / 180, fov = z.fov || 24, d = R / Math.sin(fov * Math.PI / 360) * (z.lontano || 1.06) / Math.min(1, p.w / p.h);
  return t => { const a = g + (z.gira ? t / 4 * 2 * Math.PI : 0); m.muovi && m.muovi(t); if (z.anima) m.anima(z.anima, t); p.camera({ pos: [c.x + d * Math.cos(al) * Math.sin(a), c.y + d * Math.sin(al), c.z + d * Math.cos(al) * Math.cos(a)], guarda: [c.x, c.y - R * (z.giu || 0), c.z], fov });
    const s = z.scuro ? .5 : 1, ruota = (x, y, zz) => [x * Math.cos(a) + zz * Math.sin(a), y, -x * Math.sin(a) + zz * Math.cos(a)]; p.stato.amb = .16; p.fissi.glowR = 12;
    p.luce({ tipo: 'sole', pos: ruota(-.75, 1.1, .75), col: [1.75 * s, 1.75 * s, 1.85 * s], centro: [c.x, 0, c.z], raggio: R * 1.35, ampiezza: R * 2.4 }, { tipo: 'sole', pos: ruota(.9, .5, -.8), col: [.5, .6, 1.05], ombra: false, suolo: false }); }; } } };

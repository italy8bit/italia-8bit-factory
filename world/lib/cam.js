// Camera cinematografica: chiavi {t, eye, target, mm}, curve Catmull-Rom, ease in/out,
// focale in mm (pieno formato, verticale: lato lungo 36 mm), leggero movimento "a mano".
import * as THREE from '../vendor/three/three.module.js';
import { smooth } from './pixel.js';

function cr(p0, p1, p2, p3, u) {
  const u2 = u * u, u3 = u2 * u;
  return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3);
}
const ease = x => { x = Math.min(Math.max(x, 0), 1); return x * x * (3 - 2 * x); };

export function fovFromMM(mm) { return 2 * Math.atan(18 / mm) * 180 / Math.PI; }

// opts.linear = tempo LINEARE ESPLICITO: vietato nei video v4 (solo per prove tecniche).
export function applyCamera(camera, keys, t, opts = {}) {
  keys = [...keys].sort((a, b) => a.t - b.t);
  const t0 = keys[0].t, t1 = keys[keys.length - 1].t;
  const g = keys.length === 1 ? t0 : t0 + (t1 - t0) * (opts.linear ? Math.min(Math.max((t - t0) / (t1 - t0), 0), 1) : ease((t - t0) / (t1 - t0)));
  let i = 0;
  while (i < keys.length - 2 && keys[i + 1].t <= g) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const u = b.t > a.t ? (g - a.t) / (b.t - a.t) : 0;
  const K = j => keys[Math.max(0, Math.min(keys.length - 1, j))];
  const v = attr => [0, 1, 2].map(c => cr(K(i - 1)[attr][c], K(i)[attr][c], K(i + 1)[attr][c], K(i + 2)[attr][c], u));
  const eye = v('eye'), tgt = v('target');
  // movimento "a mano" molto contenuto (deterministico)
  const hand = opts.hand ?? 0.03;
  const hx = (smooth(t * 30, 1, 20, 7) - 0.5) * hand, hy = (smooth(t * 30, 2, 24, 9) - 0.5) * hand;
  const mm = Math.exp(Math.log(a.mm || 35) + (Math.log(b.mm || 35) - Math.log(a.mm || 35)) * u);
  camera.position.set(eye[0] + hx, eye[1] + hy, eye[2]);
  camera.lookAt(tgt[0] + hx * 2, tgt[1] + hy * 2, tgt[2]);
  camera.fov = fovFromMM(mm);
  camera.updateProjectionMatrix();
}

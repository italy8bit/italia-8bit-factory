// Camera a orbita per la tecnica switch 2D -> 3D (reference/switch_2d_3d.md).
// Chiavi: {t, target:[x,y,z], dist, pitch (gradi, 90 = zenitale), yaw (gradi), mm}.
// Interpolazione: Hermite monotona (Fritsch-Carlson) per ogni parametro -> passa per le chiavi senza
// sbordare, velocità zero nelle tenute e agli estremi (loop pulito). mm e dist in scala logaritmica.
// Orientamento da yaw/pitch (ordine YXZ): niente singolarità nella vista zenitale, alto schermo = -z.
import { fovFromMM } from './cam.js';

const D2R = Math.PI / 180;

function monotone(ts, ys) {
  const n = ts.length, d = [], m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (ts[i + 1] - ts[i]));
  for (let i = 1; i < n - 1; i++) {
    if (d[i - 1] * d[i] <= 0) m[i] = 0;
    else {
      const w1 = 2 * (ts[i + 1] - ts[i]) + (ts[i] - ts[i - 1]), w2 = (ts[i + 1] - ts[i]) + 2 * (ts[i] - ts[i - 1]);
      m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);
    }
  }
  return t => {
    if (t <= ts[0]) return ys[0];
    if (t >= ts[n - 1]) return ys[n - 1];
    let i = 0;
    while (t > ts[i + 1]) i++;
    const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];
  };
}

export function orbitTrack(keys) {
  const ts = keys.map(k => k.t);
  const f = {
    tx: monotone(ts, keys.map(k => k.target[0])), ty: monotone(ts, keys.map(k => k.target[1])), tz: monotone(ts, keys.map(k => k.target[2])),
    ld: monotone(ts, keys.map(k => Math.log(k.dist))), pitch: monotone(ts, keys.map(k => k.pitch)),
    yaw: monotone(ts, keys.map(k => k.yaw)), lmm: monotone(ts, keys.map(k => Math.log(k.mm))),
  };
  return t => ({
    target: [f.tx(t), f.ty(t), f.tz(t)], dist: Math.exp(f.ld(t)), pitch: f.pitch(t), yaw: f.yaw(t), mm: Math.exp(f.lmm(t)),
  });
}

export function applyOrbit(camera, s) {
  const p = s.pitch * D2R, y = s.yaw * D2R;
  camera.position.set(s.target[0] + s.dist * Math.cos(p) * Math.sin(y), s.target[1] + s.dist * Math.sin(p),
                      s.target[2] + s.dist * Math.cos(p) * Math.cos(y));
  camera.rotation.order = 'YXZ';
  camera.rotation.set(-p, y, 0);
  camera.fov = fovFromMM(s.mm);
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld(true);
}

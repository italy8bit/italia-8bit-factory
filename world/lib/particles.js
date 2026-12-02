// Particelle con three.quarks (world/vendor/quarks, MIT, v0.18.0) rese DETERMINISTICHE per il nostro render:
// - Math.random viene sostituito da un generatore con seme SOLO mentre quarks lavora (stesse particelle a ogni render);
// - il tempo avanza a passi fissi (1/60 s) fino al tempo richiesto; se si torna indietro si ricomincia da zero.
// Uso: const fx = particles(scene, (Q, renderer) => { ...crea i ParticleSystem, renderer.addSystem(ps), scene.add(ps.emitter) });
//      fx.at(tau)   // in update()
import * as Q from '../vendor/quarks/three.quarks.esm.js';

function mulberry32(a) {
  return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export function particles(scene, build, { seed = 8, dt = 1 / 60, warm = 0 } = {}) {
  let br, systems, now, rnd;
  const seeded = (fn) => { const keep = Math.random; Math.random = rnd; try { return fn(); } finally { Math.random = keep; } };
  const reset = () => {
    if (br) { scene.remove(br); systems.forEach(s => { s.emitter.parent && s.emitter.parent.remove(s.emitter); s.dispose && s.dispose(); }); }
    rnd = mulberry32(seed);
    br = new Q.BatchedRenderer();
    systems = seeded(() => build(Q, br) || []);
    scene.add(br);
    now = -warm;
  };
  reset();
  return {
    Q,
    at(t) {
      if (t < now - 1e-6) reset();
      seeded(() => { while (now + dt <= t + 1e-9) { br.update(dt); now += dt; } });
    },
  };
}

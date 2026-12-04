// Stile del video per i luoghi 3D (styles/*.json, passato dal montaggio in spec.style / spec.styleCfg).
// surf(opts): materiale della superficie (v1 toon a 4 gradini, v2 Lambert morbido); soft: quanto calmare le texture.
import * as THREE from '../vendor/three/three.module.js';
import { toon } from './pixel.js';

export function styleOf(spec) {
  const cfg = spec.styleCfg || {};
  const v2 = spec.style === 'v2' || spec.style === 'v3' || spec.look === 'sera';
  return {
    v2,
    soft: cfg.tex_soft ?? (v2 ? 0.45 : 0),
    surf: (opts) => (cfg.material === 'soft' || (v2 && !cfg.material)) ? new THREE.MeshLambertMaterial(opts) : toon(opts),
  };
}

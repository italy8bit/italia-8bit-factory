// Pagina del mondo 3D: rendering deterministico fotogramma per fotogramma.
// Il driver (engine3d/runner.cjs) chiama window.setup(spec) e poi window.renderFrame(t)
// per ogni fotogramma; il tempo t viene SOLO da fuori (niente orologio reale).
import * as THREE from './vendor/three/three.module.js';
import { loadColors, PixelPipeline } from './lib/pixel.js';

let renderer, pipe, place, W, H;

// i colori scritti nel codice sono già quelli della palette: niente conversioni automatiche
THREE.ColorManagement.enabled = false;

window.setup = async (spec) => {
  await loadColors();
  W = spec.width || 360; H = spec.height || 640;
  const canvas = document.getElementById('c');
  canvas.width = W; canvas.height = H;
  renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  renderer.toneMapping = THREE.NoToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.BasicShadowMap;          // ombre nette, a pixel
  pipe = new PixelPipeline(renderer, W, H);
  const mod = await import(`./places/${spec.place}.js`);
  place = await mod.create(spec, { THREE, W, H });
  return { ok: true, W, H };
};

// ancoraggi per la grafica (posizioni sullo schermo), senza disegnare
window.anchorsAt = (t) => { place.update(t); return place.anchors ? place.anchors() : {}; };

window.renderFrame = (t) => {
  place.update(t);
  if (place.post) for (const [k, v] of Object.entries(place.post)) {
    const u = pipe.post.uniforms[k];
    if (u) { if (Array.isArray(v)) u.value.set(...v); else u.value = v; }
  }
  pipe.render(place.scene, place.camera);
  const gl = renderer.getContext();
  const buf = new Uint8Array(W * H * 4);
  gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, buf);
  // RGB, righe dall'alto verso il basso, in base64
  const rgb = new Uint8Array(W * H * 3);
  for (let y = 0; y < H; y++) {
    const src = (H - 1 - y) * W * 4, dst = y * W * 3;
    for (let x = 0; x < W; x++) {
      rgb[dst + x * 3] = buf[src + x * 4]; rgb[dst + x * 3 + 1] = buf[src + x * 4 + 1]; rgb[dst + x * 3 + 2] = buf[src + x * 4 + 2];
    }
  }
  let s = '';
  for (let i = 0; i < rgb.length; i += 32768) s += String.fromCharCode.apply(null, rgb.subarray(i, i + 32768));
  return btoa(s);
};

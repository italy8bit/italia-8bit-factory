// Pagina del mondo 3D: rendering deterministico fotogramma per fotogramma.
// Il driver (engine3d/runner.cjs) chiama window.setup(spec) e poi window.renderFrame(t)
// per ogni fotogramma; il tempo t viene SOLO da fuori (niente orologio reale).
import * as THREE from './vendor/three/three.module.js';
import { loadColors, PixelPipeline } from './lib/pixel.js';
import { lightRig } from './lib/lighting.js';
import { createWolfSDF } from './lib/wolfsdf.js';
import { aim, standWolf } from './lib/landscape.js';

let renderer, pipe, place, W, H, anchorNames = [], rig = null;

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
  if (spec.softShadows) renderer.shadowMap.type = THREE.PCFSoftShadowMap;   // solo prove: ombre morbide
  pipe = new PixelPipeline(renderer, W, H);
  const mod = await import(`./places/${spec.place}.js`);
  place = await mod.create(spec, { THREE, W, H });
  anchorNames = spec.anchors || [];
  // LUPO OSPITE (prove): il lupo 3D messo in QUALSIASI luogo. spec.guestWolf = {pos: [x,y,z], ry?, skin?, outfit?, wave?}
  // ry mancante = girato verso la camera del primo fotogramma. Riceve luce e ombre della scena (noGlow come sempre).
  if (spec.guestWolf) {
    const G = spec.guestWolf;
    const mw = createWolfSDF({ outfit: G.outfit || 'base', skin: G.skin || 'base' });
    mw.root.position.set(...G.pos); place.scene.add(mw.root);
    mw.root.traverse(o => { if (o.isMesh) { o.userData.noGlow = true; o.castShadow = true; o.receiveShadow = true; } });
    place._guest = { mw, G };
  }
  if (spec.extraAnchors) {                                   // punti di aggancio dati dal video (es. piedi di un personaggio 2D)
    place.anchors = place.anchors || {};
    for (const [k, p] of Object.entries(spec.extraAnchors)) place.anchors[k] = new THREE.Vector3(...p);
  }
  // stile v2 su un luogo nato in v1: i materiali toon diventano morbidi (Lambert) con gli stessi colori e texture
  if (spec.styleCfg && spec.styleCfg.material === 'pbr') place.scene.traverse(o => {   // PBR opaco, stessi colori e texture
    const conv = (mm) => mm && (mm.isMeshToonMaterial || mm.isMeshLambertMaterial) ? Object.assign(new THREE.MeshStandardMaterial({
      color: mm.color, map: mm.map, emissive: mm.emissive, emissiveMap: mm.emissiveMap, transparent: mm.transparent,
      opacity: mm.opacity, side: mm.side, alphaTest: mm.alphaTest, vertexColors: mm.vertexColors, roughness: 0.85, metalness: 0.0 }),
      { userData: mm.userData, onBeforeCompile: mm.onBeforeCompile }) : mm;
    if (o.isMesh) o.material = Array.isArray(o.material) ? o.material.map(conv) : conv(o.material);
  });
  if (spec.styleCfg && spec.styleCfg.material === 'soft') place.scene.traverse(o => {
    const conv = (mm) => mm && mm.isMeshToonMaterial ? Object.assign(new THREE.MeshLambertMaterial({ color: mm.color, map: mm.map,
      emissive: mm.emissive, emissiveMap: mm.emissiveMap, transparent: mm.transparent, opacity: mm.opacity, side: mm.side,
      alphaTest: mm.alphaTest, vertexColors: mm.vertexColors }), { userData: mm.userData }) : mm;
    if (o.isMesh) o.material = Array.isArray(o.material) ? o.material.map(conv) : conv(o.material);
  });
  window.__spec = spec;
  // stile v2: la scheda luce del cielo comanda sole, cielo, suolo e luci della città di QUALSIASI luogo
  // (la piazzetta la legge già da sola; per gli altri luoghi la applica qui, dopo ogni update)
  if (spec.light && !place.ownsLight) rig = lightRig(place, spec.light);
  if (spec.skyKey) pipe.post.uniforms.skyKey.value = 1.0;
  window.__dbg = !!spec.dbg;
  if (spec.noPalette) pipe.post.uniforms.noPal.value = 1.0;
  if (spec.ao) pipe.post.uniforms.aoStrength.value = spec.ao;
  if (spec.glowMask) pipe.post.uniforms.glowMask.value = 1.0;   // stile v2: maschera degli oggetti senza glow     // il cielo lo mette il montaggio (libreria assets/sky)
  // colori fissi di un personaggio: ognuno sostituisce il colore più vicino della palette a 64 (solo per questo luogo)
  if (place.paletteAdd) {
    const pal = pipe.post.uniforms.pal.value, used = new Set();
    for (const hex of place.paletteAdd) {
      const c = new THREE.Color(hex);
      let best = -1, bd = 1e9;
      pal.forEach((v, i) => { if (used.has(i)) return; const d = (v.x - c.r) ** 2 + (v.y - c.g) ** 2 + (v.z - c.b) ** 2; if (d < bd) { bd = d; best = i; } });
      pal[best].set(c.r, c.g, c.b); used.add(best);
    }
  }
  return { ok: true, W, H };
};

// t: tempo (secondi) oppure [t, tau] = tempo della camera e tempo di animazione (rallentatore)
window.renderFrame = (tt) => {
  const [t, tau] = Array.isArray(tt) ? tt : [tt, tt];
  place.update(t, tau);
  if (place._guest) {                                  // il lupo ospite: verso la camera iniziale, posa in piedi
    const { mw, G } = place._guest;
    if (G.ry === undefined && place._guest.ry === undefined) {
      const S0 = window.__spec && window.__spec.camShots, c = S0 ? { x: S0[0].eye[0], z: S0[0].eye[2] } : place.camera.position; place._guest.ry = Math.atan2(c.x - G.pos[0], c.z - G.pos[2]) + (G.turn || 0);
    }
    mw.root.rotation.y = G.ry !== undefined ? G.ry : place._guest.ry;
    standWolf(mw, { wave: G.wave || 0 });
  }
  if (window.__spec && window.__spec.camShots) {       // angolazioni scelte dal video: una per secondo (stesso tau = stesso istante)
    const S = window.__spec.camShots; aim(place.camera, S[Math.min(S.length - 1, Math.max(0, Math.floor(t)))]);
  }
  if (rig) rig(t);
  const postAll = Object.assign({}, place.post || {}, (window.__spec && window.__spec.stylePost) || {});
  for (const [k, v] of Object.entries(postAll)) {
    const u = pipe.post.uniforms[k];
    if (u) { if (Array.isArray(v)) u.value.set(...v); else u.value = v; }
  }
  pipe.render(place.scene, place.camera);
  const gl = renderer.getContext();
  const buf = new Uint8Array(W * H * 4);
  gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, buf);
  // RGB, righe dall'alto verso il basso, in base64
  // dopo i pixel: posizione sullo schermo (x, y in pixel) dei punti di aggancio richiesti (float32)
  const rgb = new Uint8Array(W * H * 3 + anchorNames.length * 8);
  if (anchorNames.length) {
    const fa = new Float32Array(anchorNames.length * 2);
    const v = new THREE.Vector3();
    anchorNames.forEach((name, i) => {
      const a = place.anchors && place.anchors[name];
      if (!a) { fa[i * 2] = fa[i * 2 + 1] = -9999; return; }
      if (a.isObject3D) { a.updateMatrixWorld(true); a.getWorldPosition(v); } else v.copy(typeof a === 'function' ? a() : a);
      v.project(place.camera);
      fa[i * 2] = (v.x * 0.5 + 0.5) * W; fa[i * 2 + 1] = (0.5 - v.y * 0.5) * H;
      if (v.z > 1) fa[i * 2] = fa[i * 2 + 1] = -9999;
    });
    rgb.set(new Uint8Array(fa.buffer), W * H * 3);
  }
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

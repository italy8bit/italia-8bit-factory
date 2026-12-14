// Pagina del mondo 3D: rendering deterministico fotogramma per fotogramma.
// Il driver (engine3d/runner.cjs) chiama window.setup(spec) e poi window.renderFrame(t)
// per ogni fotogramma; il tempo t viene SOLO da fuori (niente orologio reale).
import * as THREE from './vendor/three/three.module.js';
import { loadColors, PixelPipeline } from './lib/pixel.js';
import { lightRig } from './lib/lighting.js';
import { aim } from './lib/landscape.js';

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
  // maschera della profondità per i personaggi 2.5D (12/12/2026): si vedono solo gli oggetti segnati
  // userData.davanti (es. il tavolo davanti ad Alex); il resto diventa colore chiave. Il Python usa questa maschera per
  // rimettere quegli oggetti DAVANTI ad Alex (Bibbia 2.12, regola della profondità).
  if (spec.soloDavanti) place.scene.traverse(o => {
    if ((o.isMesh || o.isPoints || o.isSprite) && !(o.userData.davanti && (spec.soloDavanti === true || o.userData.davanti === spec.soloDavanti))) o.visible = false; });
  window.__spec = spec;
  // stile v2: la scheda luce del cielo comanda sole, cielo, suolo e luci della città di QUALSIASI luogo
  // (la piazzetta la legge già da sola; per gli altri luoghi la applica qui, dopo ogni update)
  if (spec.light && !place.ownsLight) rig = lightRig(place, spec.light, spec.sunFwd);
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
  if (window.__spec && window.__spec.camShots) {       // angolazioni scelte dal video: una per secondo (stesso tau = stesso istante)
    const S = window.__spec.camShots; aim(place.camera, S[Math.min(S.length - 1, Math.max(0, Math.floor(t)))]);
  }
  if (window.__spec && window.__spec.camFrames && !place.ownsCamFrames) {   // camera decisa dal video, una per fotogramma
    const S = window.__spec.camFrames; aim(place.camera, S[Math.min(S.length - 1, Math.max(0, Math.round(t * 30)))]);
  }
  if (rig) rig(t);
  const postAll = Object.assign({}, place.post || {}, (window.__spec && window.__spec.stylePost) || {});
  for (const [k, v] of Object.entries(postAll)) {
    const u = pipe.post.uniforms[k];
    if (u) { if (Array.isArray(v)) u.value.set(...v); else u.value = v; }
  }
  if (window.__spec && window.__spec.depthPass) {        // profondità per Alex 2.5D: distanza dalla camera in R,G (16 bit, 0..300 m)
    if (!window.__depthMat) window.__depthMat = new THREE.ShaderMaterial({ side: THREE.DoubleSide,
      vertexShader: 'varying float vz; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); vz = -mv.z; gl_Position = projectionMatrix * mv; }',
      fragmentShader: 'varying float vz; void main(){ float v = floor(clamp(vz / 300.0, 0.0, 1.0) * 65535.0); float hi = floor(v / 256.0); gl_FragColor = vec4(hi / 255.0, (v - hi * 256.0) / 255.0, 0.0, 1.0); }' });
    const sc = place.scene, bg = sc.background, fog = sc.fog, hidden = [];
    sc.traverse(o => { if ((o.isPoints || o.isSprite || o.isLine) && o.visible) { o.visible = false; hidden.push(o); } });
    sc.background = null; sc.fog = null; sc.overrideMaterial = window.__depthMat;
    renderer.setRenderTarget(null); renderer.setClearColor(0xffffff, 1); renderer.clear();
    renderer.render(sc, place.camera);
    sc.overrideMaterial = null; sc.background = bg; sc.fog = fog; hidden.forEach(o => { o.visible = true; });
  }
  else if (window.__spec && window.__spec.raw) renderer.render(place.scene, place.camera);   // colori della texture così come sono
  else pipe.render(place.scene, place.camera);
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

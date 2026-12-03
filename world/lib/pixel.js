// Pipeline pixel art per three.js: texture procedurali a pixel, luce a bande (toon),
// contorni da profondità e normali, filtro finale su palette fissa a 64 colori con dithering Bayer.
import * as THREE from '../vendor/three/three.module.js';

export const BAYER4 = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map(v => (v + 0.5) / 16);
export let RAMPS = {};
export let PALETTE = [];

export async function loadColors() {
  RAMPS = await (await fetch('./ramps.json')).json();
  PALETTE = await (await fetch('./palette.json')).json();
}

function hexRGB(h) { return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)]; }

// Rumore deterministico (hash) e rumore morbido per le texture
export function hash(x, y, s = 0) {
  let h = (Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(s | 0, 1274126177)) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967295;
}
export function smooth(x, y, size, s = 0) {
  const gx = x / size, gy = y / size, ix = Math.floor(gx), iy = Math.floor(gy);
  let fx = gx - ix, fy = gy - iy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  const a = hash(ix, iy, s), b = hash(ix + 1, iy, s), c = hash(ix, iy + 1, s), d = hash(ix + 1, iy + 1, s);
  return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy;
}

// Texture a pixel: fn(x, y) -> [nomeRampa, valore 0..1]; il valore diventa un tono con dithering Bayer.
export function pixelTexture(size, fn, repeat = [1, 1]) {
  const cv = document.createElement('canvas');
  cv.width = size; cv.height = size;
  const ctx = cv.getContext('2d');
  const img = ctx.createImageData(size, size);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const [rname, v] = fn(x, y);
    const r = RAMPS[rname];
    const t = Math.min(Math.max(v, 0), 1) * (r.length - 1);
    const b = Math.floor(t);
    const idx = Math.min(r.length - 1, b + ((t - b) > BAYER4[(y % 4) * 4 + (x % 4)] ? 1 : 0));
    const c = hexRGB(r[idx]);
    const o = (y * size + x) * 4;
    img.data[o] = c[0]; img.data[o + 1] = c[1]; img.data[o + 2] = c[2]; img.data[o + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(cv);
  // vicino: texel nitidi (Nearest); lontano: livello di mipmap "nearest" -> niente formicolio quando ci si muove
  tex.magFilter = THREE.NearestFilter; tex.minFilter = THREE.NearestMipmapNearestFilter; tex.generateMipmaps = true;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeat[0], repeat[1]);
  tex.colorSpace = THREE.NoColorSpace;
  return tex;
}

// Libreria di texture (16x16 o 32x32)
export const TEX = {
  brick: () => pixelTexture(32, (x, y) => {
    const row = Math.floor(y / 4), off = (row % 2) * 4, mortar = (y % 4 === 0) || ((x + off) % 8 === 0);
    if (mortar) return ['pietra', 0.7];
    return ['muro', 0.4 + 0.25 * hash(Math.floor((x + off) / 8), row, 3) + 0.08 * (hash(x, y, 4) > 0.85 ? 1 : 0)];
  }),
  grass: () => pixelTexture(32, (x, y) => ['prato', 0.45 + 0.25 * smooth(x, y, 8, 2) + (hash(x, y, 5) > 0.9 ? 0.2 : 0) - (hash(x, y, 6) > 0.92 ? 0.2 : 0)]),
  travertine: () => pixelTexture(32, (x, y) => {
    const band = Math.sin(y * 0.9 + smooth(x, y, 6, 3) * 3) > 0.8;
    return ['pietra', 0.62 + 0.12 * smooth(x, y, 5, 1) - (band ? 0.15 : 0) - (hash(x, y, 8) > 0.93 ? 0.18 : 0)];
  }),
  plaster: (ramp = 'ocra') => pixelTexture(32, (x, y) => [ramp, 0.55 + 0.12 * (smooth(x, y, 10, 4) - 0.5) + (hash(x, y, 9) > 0.92 ? 0.1 : 0) - (hash(x, y, 10) > 0.94 ? 0.12 : 0)]),
  cobbles: () => pixelTexture(32, (x, y) => {
    const row = Math.floor(y / 6), off = (row % 2) * 3, gap = (y % 6 === 0) || ((x + off) % 6 === 0);
    return gap ? ['pietra', 0.12] : ['pietra', 0.35 + 0.25 * hash(Math.floor((x + off) / 6), row, 7) + ((x + off) % 6 === 5 ? 0.12 : 0)];
  }),
  wood: () => pixelTexture(16, (x, y) => ['legno', 0.45 + 0.12 * Math.sin(x * 1.3 + smooth(x, y, 4, 2) * 4) + (y % 8 === 0 ? -0.25 : 0)]),
  water: () => pixelTexture(32, (x, y) => ['mare', 0.45 + (Math.sin(x * 0.6 + y * 1.3) * Math.sin(y * 0.7) > 0.55 ? 0.25 : 0) - (hash(x, y, 2) > 0.9 ? 0.1 : 0)]),
  snow: () => pixelTexture(32, (x, y) => ['bianco', 0.8 + 0.12 * smooth(x, y, 8, 5) - (hash(x, y, 3) > 0.93 ? 0.15 : 0)]),
  rock: () => pixelTexture(32, (x, y) => ['roccia', 0.5 + 0.2 * (smooth(x, y, 6, 8) - 0.5) - (Math.sin(y * 0.8 + smooth(x, y, 5, 2) * 4) > 0.8 ? 0.2 : 0)]),
  tiles: () => pixelTexture(16, (x, y) => ['muro', 0.45 + (x % 4 === 0 ? -0.2 : 0) + (y % 8 < 2 ? 0.15 : 0) + 0.1 * hash(Math.floor(x / 4), Math.floor(y / 8), 2)]),
};

// Luce a bande: materiale toon con gradiente a 4 gradini (filtro nearest)
let _grad = null;
export function toonGradient() {
  if (_grad) return _grad;
  const data = new Uint8Array([60, 120, 190, 255]);
  _grad = new THREE.DataTexture(data, data.length, 1, THREE.RedFormat);
  _grad.minFilter = _grad.magFilter = THREE.NearestFilter;
  _grad.generateMipmaps = false; _grad.needsUpdate = true;
  return _grad;
}
export function toon(opts = {}) {
  const m = new THREE.MeshToonMaterial({ gradientMap: toonGradient(), ...opts });
  return m;
}

// Cielo a bande con dithering (sfondo): rampa dal colore dell'orizzonte allo zenit
export function skyDome(rampName, opts = {}) {
  const ramp = RAMPS[rampName].map(h => new THREE.Color(h));
  const nRamp = ramp.length;
  while (ramp.length < 8) ramp.push(ramp[ramp.length - 1]);      // l'uniform ha sempre 8 posti
  const uniforms = {
    ramp: { value: ramp.map(c => new THREE.Vector3(c.r, c.g, c.b)) },
    n: { value: nRamp },
    hor: { value: opts.hor ?? 0.98 }, top: { value: opts.top ?? 0.1 },
    sunDir: { value: (opts.sunDir ?? new THREE.Vector3(0, 0.1, -1)).clone().normalize() },
  };
  const mat = new THREE.ShaderMaterial({
    uniforms, side: THREE.BackSide, depthWrite: false,
    vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);} `,
    fragmentShader: `
      uniform vec3 ramp[8]; uniform int n; uniform float hor; uniform float top; uniform vec3 sunDir;
      varying vec3 vDir;
      float bayer(vec2 p){ int x=int(mod(p.x,4.0)), y=int(mod(p.y,4.0)); int i=y*4+x;
        int m[16]=int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(m[i])+0.5)/16.0; }
      void main(){
        float h = clamp(vDir.y, 0.0, 1.0);
        float v = hor - (hor - top) * pow(clamp(h*2.2,0.0,1.0), 0.8);
        float s = max(dot(normalize(vDir), sunDir), 0.0);
        v += 0.25 * pow(s, 12.0);
        float t = clamp(v,0.0,1.0) * float(n-1); float b = floor(t);
        float idx = b + ((t-b) > bayer(gl_FragCoord.xy) ? 1.0 : 0.0);
        idx = min(idx, float(n-1));
        vec3 c = ramp[0];
        for (int k=0;k<8;k++){ if (float(k)==idx) c = ramp[k]; }
        if (s > 0.9993) c = vec3(1.0,0.95,0.75);
        gl_FragColor = vec4(c,1.0);
      }`,
  });
  const geo = new THREE.SphereGeometry(500, 24, 12);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = -1;
  mesh.onBeforeRender = (r, s, cam) => { mesh.position.copy(cam.position); mesh.updateMatrixWorld(); };
  return mesh;
}

// Nuvole a pixel: sagome piatte (sprite) con pancia accesa dal sole, sempre rivolte alla camera
export function cloud(THREE_, w, h, rampName, seed = 1, tone = 0.55) {
  const size = 64;
  const tex = pixelTexture(size, (x, y) => {
    let inside = false, lit = 0;
    for (let k = 0; k < 5; k++) {
      const cx = 10 + k * 11 + hash(k, seed, 3) * 4, cy = 38 - Math.abs(k - 2) * 5 + hash(k, seed, 4) * 4;
      const rx = 9 + hash(k, seed, 5) * 5, ry = 7 + hash(k, seed, 6) * 4;
      const d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2;
      if (d < 1) { inside = true; lit = Math.max(lit, (y - cy) / ry); }
    }
    if (!inside) return [rampName, 0];
    return [rampName, tone + (lit > 0.2 ? 0.3 : lit < -0.4 ? -0.12 : 0)];
  });
  // trasparenza: dove la funzione ha restituito -1 il pixel resta trasparente
  const ctx = tex.image.getContext('2d');
  const img = ctx.getImageData(0, 0, size, size);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    let inside = false;
    for (let k = 0; k < 5; k++) {
      const cx = 10 + k * 11 + hash(k, seed, 3) * 4, cy = 38 - Math.abs(k - 2) * 5 + hash(k, seed, 4) * 4;
      const rx = 9 + hash(k, seed, 5) * 5, ry = 7 + hash(k, seed, 6) * 4;
      if (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1) inside = true;
    }
    if (!inside) img.data[(y * size + x) * 4 + 3] = 0;
  }
  ctx.putImageData(img, 0, 0); tex.needsUpdate = true;
  tex.minFilter = THREE.NearestFilter; tex.generateMipmaps = false;
  const mat = new THREE.SpriteMaterial({ map: tex, alphaTest: 0.5, fog: false, depthWrite: false });
  const s = new THREE.Sprite(mat); s.scale.set(w, h, 1); s.userData.noNormals = true;
  return s;
}

// Post: contorni (profondità + normali) e palette a 64 colori con dithering Bayer
export class PixelPipeline {
  constructor(renderer, W, H) {
    this.renderer = renderer; this.W = W; this.H = H;
    const mk = (depth) => {
      const rt = new THREE.WebGLRenderTarget(W, H, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
      if (depth) { rt.depthTexture = new THREE.DepthTexture(W, H); rt.depthTexture.type = THREE.UnsignedIntType; }
      return rt;
    };
    this.rtColor = mk(true);
    this.rtNormal = mk(false);
    this.normalMat = new THREE.MeshNormalMaterial();
    const pal = PALETTE.map(h => { const c = hexRGB(h); return new THREE.Vector3(c[0] / 255, c[1] / 255, c[2] / 255); });
    this.post = new THREE.ShaderMaterial({
      uniforms: {
        tColor: { value: this.rtColor.texture }, tDepth: { value: this.rtColor.depthTexture }, tNormal: { value: this.rtNormal.texture },
        pal: { value: pal }, res: { value: new THREE.Vector2(W, H) }, near: { value: 0.1 }, far: { value: 1000 },
        ink: { value: new THREE.Vector3(0x2a / 255, 0x10 / 255, 0x18 / 255) }, outline: { value: 1.0 }, dither: { value: 1.0 },
        fogColor: { value: new THREE.Vector3(1, 0.8, 0.5) }, fogNear: { value: 40 }, fogFar: { value: 300 },
        fogSteps: { value: 4 }, fogMax: { value: 0.65 }, sat: { value: 1.0 }, ditherBias: { value: 0.35 }, skyKey: { value: 0.0 },
        glowMask: { value: 0.0 }, noPal: { value: 0.0 }, aoStrength: { value: 0.0 }, rimMode: { value: 0.0 }, rim: { value: new THREE.Vector3(0.72, 0.87, 0.94) },
      },
      vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.0,1.0);} `,
      fragmentShader: `
        uniform sampler2D tColor; uniform sampler2D tDepth; uniform sampler2D tNormal;
        uniform vec3 pal[64]; uniform vec2 res; uniform float near; uniform float far; uniform vec3 ink;
        uniform float outline; uniform float dither; varying vec2 vUv;
        uniform vec3 fogColor; uniform float fogNear; uniform float fogFar; uniform float fogSteps; uniform float fogMax;
        uniform float sat; uniform float ditherBias; uniform float skyKey; uniform float rimMode; uniform float glowMask; uniform vec3 rim; uniform float noPal; uniform float aoStrength;
        float lin(float d){ float z=d*2.0-1.0; return (2.0*near*far)/(far+near-z*(far-near)); }
        float bayer(vec2 p){ int x=int(mod(p.x,4.0)), y=int(mod(p.y,4.0)); int i=y*4+x;
          int m[16]=int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(m[i])+0.5)/16.0; }
        void main(){
          vec2 px = 1.0/res;
          vec3 c = texture2D(tColor, vUv).rgb;
          float d0 = lin(texture2D(tDepth, vUv).r);
          vec3 n0 = texture2D(tNormal, vUv).rgb*2.0-1.0;
          float edge = 0.0, crease = 0.0;
          vec2 offs[4]; offs[0]=vec2(px.x,0.0); offs[1]=vec2(-px.x,0.0); offs[2]=vec2(0.0,px.y); offs[3]=vec2(0.0,-px.y);
          for (int k=0;k<4;k++){
            float d1 = lin(texture2D(tDepth, vUv+offs[k]).r);
            if (d1 - d0 > 0.04*d0 + 0.05) edge = 1.0;                 // io sono davanti: contorno mio
            vec3 n1 = texture2D(tNormal, vUv+offs[k]).rgb*2.0-1.0;
            if (dot(n0,n1) < 0.75 && abs(d1-d0) < 0.04*d0+0.05) crease = 1.0;
          }
          bool skyPx = texture2D(tDepth, vUv).r >= 0.99999;
          // cielo 2D dalla libreria (engine/gfx/sky.py): qui solo un colore chiave, il montaggio lo sostituisce
          if (skyKey > 0.5 && skyPx) { gl_FragColor = vec4(1.0, 0.0, 1.0, 1.0); return; }
          if (skyPx) { edge = 0.0; crease = 0.0; }
          // AO in spazio schermo (solo prove): pixel circondati da superfici più vicine si scuriscono (angoli, pieghe, contatti)
          if (aoStrength > 0.0 && !skyPx) {
            float occ = 0.0;
            for (int k = 0; k < 12; k++) {
              float a = float(k) * 2.39996, rr = (2.0 + float(k) * 1.1);
              vec2 o = vec2(cos(a), sin(a)) * rr * px;
              float dk = lin(texture2D(tDepth, vUv + o).r);
              float dd = d0 - dk;
              occ += clamp(dd / (0.25 + 0.03 * d0), 0.0, 1.0) * (1.0 - clamp(dd / (1.5 + 0.2 * d0), 0.0, 1.0));
            }
            c *= 1.0 - aoStrength * clamp(occ / 12.0 * 2.2, 0.0, 0.75);
          }
          if (outline > 0.5) {
            // rimMode 1 (prova di stile "illustrazione"): niente inchiostro scuro, filo di luce chiaro sul bordo
            if (rimMode > 0.5) { if (edge > 0.5) c = mix(c, rim, 0.55); else if (crease > 0.5) c = c*0.9 + rim*0.06; }
            else if (edge > 0.5) c = c*0.25 + ink*0.7;
            else if (crease > 0.5) c = c*0.72;
          }
          // nebbia a gradini (con dithering tra un gradino e l'altro)
          if (!skyPx) {
            float f = clamp((d0 - fogNear) / (fogFar - fogNear), 0.0, 1.0) * fogSteps;
            float fs = floor(f) + ((fract(f) > bayer(gl_FragCoord.xy)) ? 1.0 : 0.0);
            c = mix(c, fogColor, min(fs / fogSteps, 1.0) * fogMax);
          }
          // saturazione (controllo di look)
          float l = dot(c, vec3(0.3,0.59,0.11)); c = mix(vec3(l), c, sat);
          if (noPal > 0.5) {                                   // solo prove: palette decisa dopo, in Python
            vec3 q = floor(clamp(c, 0.0, 1.0) * 255.0 + 0.5);
            if (glowMask > 0.5) { q.b -= mod(q.b, 2.0); if (texture2D(tNormal, vUv).a < 0.5) q.b += 1.0; }
            gl_FragColor = vec4(q / 255.0, 1.0); return;
          }
          // palette: i due colori più vicini, scelta con dithering Bayer
          float b1=1e9, b2=1e9; vec3 p1=pal[0], p2=pal[0];
          for (int k=0;k<64;k++){
            vec3 dd = (pal[k]-c)*vec3(0.30,0.59,0.11)*3.0 + (pal[k]-c)*0.5;
            float e = dot(dd,dd);
            if (e < b1){ b2=b1; p2=p1; b1=e; p1=pal[k]; } else if (e < b2){ b2=e; p2=pal[k]; }
          }
          float r = sqrt(b1)/(sqrt(b1)+sqrt(b2)+1e-6);
          vec3 outc = (dither > 0.5 && r*2.0 > bayer(gl_FragCoord.xy) + ditherBias) ? p2 : p1;
          // maschera "niente glow" (stile v2): bit più basso del blu = 1 sugli oggetti con userData.noGlow
          // (la normale ha alfa 0), 0 altrove; differenza di 1/255, invisibile
          if (glowMask > 0.5) {
            float bb = floor(outc.b * 255.0 + 0.5); bb -= mod(bb, 2.0);
            if (texture2D(tNormal, vUv).a < 0.5) bb += 1.0;
            outc.b = bb / 255.0;
          }
          gl_FragColor = vec4(outc, 1.0);
        }`,
      depthTest: false, depthWrite: false,
    });
    this.quadScene = new THREE.Scene();
    this.quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.quadScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.post));
  }
  render(scene, camera) {
    const r = this.renderer;
    this.post.uniforms.near.value = camera.near; this.post.uniforms.far.value = camera.far;
    r.setRenderTarget(this.rtColor); r.render(scene, camera);
    const bg = scene.background; scene.background = null;
    const hidden = [];
    scene.traverse(o => { if (o.userData.noNormals && o.visible) { o.visible = false; hidden.push(o); } });
    scene.overrideMaterial = this.normalMat;
    r.setRenderTarget(this.rtNormal); r.setClearColor(0x8080ff, 1); r.clear(); r.render(scene, camera);
    if (this.post.uniforms.glowMask.value > 0.5) {         // secondo giro: solo gli oggetti senza glow, normale con alfa 0
      const ng = [], off = [];
      scene.traverse(o => { if (o.isMesh && o.visible) { if (o.userData.noGlow) ng.push(o); else { o.visible = false; off.push(o); } } });
      if (ng.length) {
        if (!this.normalMatNG) this.normalMatNG = new THREE.MeshNormalMaterial({ opacity: 0, transparent: true, blending: THREE.NoBlending, side: THREE.DoubleSide });   // transparent: altrimenti three forza alfa 1 (OPAQUE)
        scene.overrideMaterial = this.normalMatNG; r.autoClear = false; r.render(scene, camera); r.autoClear = true;
      }
      off.forEach(o => o.visible = true);
      if (window.__dbg) { const b = new Uint8Array(this.W * this.H * 4); r.readRenderTargetPixels(this.rtNormal, 0, 0, this.W, this.H, b); let z = 0; for (let i = 3; i < b.length; i += 4) if (b[i] < 128) z++; console.log('DBG ng', ng.length, 'alpha0', z); }
    }
    scene.overrideMaterial = null; scene.background = bg; hidden.forEach(o => o.visible = true);
    r.setRenderTarget(null); r.render(this.quadScene, this.quadCam);
  }
}

// Texture extra per strade bianche e intonaci colorati
TEX.gravel = () => pixelTexture(32, (x, y) => ['crema', 0.55 + 0.15 * smooth(x, y, 6, 3) + (hash(x, y, 2) > 0.88 ? 0.15 : 0) - (hash(x, y, 4) > 0.9 ? 0.2 : 0)]);

// Facciate di vetro di notte: griglia di finestre, alcune accese (deterministico)
TEX.nightGlass = (seed = 1, lit = 0.35) => pixelTexture(32, (x, y) => {
  const cx = Math.floor(x / 2), cy = Math.floor(y / 3);
  const frame = (x % 2 === 0) || (y % 3 === 0);
  if (frame) return ['notte', 0.18];
  return hash(cx, cy, seed) < lit ? ['oro', 0.7 + 0.3 * hash(cx, cy, seed + 1)] : ['notte', 0.3 + 0.12 * hash(cx, cy, seed + 2)];
});
TEX.asphaltWet = () => pixelTexture(32, (x, y) => { const pud = smooth(x, y, 10, 7) > 0.62; return ['notte', (pud ? 0.34 : 0.2) + 0.06 * smooth(x, y, 5, 3) + (hash(x, y, 4) > 0.95 ? 0.2 : 0)]; });
TEX.bark = () => pixelTexture(16, (x, y) => ['legno', 0.3 + 0.2 * hash(x, Math.floor(y / 3), 2)]);

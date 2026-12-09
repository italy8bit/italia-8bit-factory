// CUCINA ITALIANA + FORNO per il video "How to make real Italian pizza" (30 s).
// Tutto è funzione pura del tempo t (deterministico). I tempi arrivano da videos/pizza30.json (spec.anim).
// Tecnica: reference/switch_2d_3d.md -> un solo mondo 3D; il "2D" è la camera zenitale a focale lunga,
// lo switch è un'orbita della camera (world/lib/orbitcam.js). Cambio ambiente tavolo <-> forno con
// dissolvenza a dither (Bayer 4x4 nei materiali). Cottura con due texture miscelate a dither.
import * as THREE from '../vendor/three/three.module.js';
import { toon, hash, smooth, pixelTexture } from '../lib/pixel.js';
import { orbitTrack, applyOrbit } from '../lib/orbitcam.js';

const BAYER = `
float bayer4(vec2 p){ int x=int(mod(p.x,4.0)), y=int(mod(p.y,4.0)); int i=y*4+x;
  int m[16]=int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(m[i])+0.5)/16.0; }
`;
const clamp01 = x => Math.min(1, Math.max(0, x));
const seg = (t, a, b) => clamp01((t - a) / (b - a));
const sstep = x => x * x * (3 - 2 * x);
const lerp = (a, b, u) => a + (b - a) * u;
const backOut = x => 1 + 2.70158 * Math.pow(x - 1, 3) + 1.70158 * Math.pow(x - 1, 2);
const TAU = Math.PI * 2;

// ---------------------------------------------------------------- texture
function tx(size, fn, mppx = 0.0025) {             // mppx: metri per texel (per le UV planari)
  const t = pixelTexture(size, fn); t.userData = { size, mppx }; return t;
}
function alphaTex(size, fn, mask) {                 // texture con trasparenza (sprite, decalcomanie)
  const t = pixelTexture(size, (x, y) => fn(x, y) || ['farina', 0]);
  const ctx = t.image.getContext('2d'), img = ctx.getImageData(0, 0, size, size);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) if (!mask(x, y)) img.data[(y * size + x) * 4 + 3] = 0;
  ctx.putImageData(img, 0, 0); t.needsUpdate = true;
  t.minFilter = THREE.NearestFilter; t.generateMipmaps = false;
  return t;
}
const T = {
  cloth: () => tx(32, (x, y) => {                   // quadretti rossi e crema (vichy), trama a dither
    const a = (x % 16) < 8, b = (y % 16) < 8, w = hash(x, y, 4) > 0.86 ? 0.06 : 0;
    if (a && b) return ['tessuto', 0.62 - w];
    if (a || b) return ['rosa', 0.66 + w];
    return ['lino', 0.86 - w];
  }),
  planks: () => tx(64, (x, y) => {
    const p = Math.floor(x / 16), seam = x % 16 === 0;
    if (seam) return ['legno', 0.12];
    const grain = Math.sin((y + p * 23) * 0.35 + smooth(x, y, 6, p) * 5);
    return ['legno', 0.48 + 0.08 * hash(p, 1, 2) + (grain > 0.75 ? -0.14 : 0) + (hash(x, y, 3) > 0.95 ? 0.1 : 0)];
  }, 0.004),
  board: () => tx(32, (x, y) => {
    const g = Math.sin(y * 0.55 + smooth(x, y, 8, 3) * 4);
    return ['legno', 0.7 + (g > 0.8 ? -0.12 : 0) + 0.06 * smooth(x, y, 5, 1) - (hash(x, y, 7) > 0.96 ? 0.15 : 0)];
  }),
  doughRaw: () => tx(32, (x, y) => ['impasto', 0.6 + 0.12 * smooth(x, y, 7, 2) + (hash(x, y, 3) > 0.9 ? 0.18 : 0) - (hash(x, y, 5) > 0.95 ? 0.16 : 0)]),
  doughBaked: () => tx(32, (x, y) => {
    const spot = smooth(x, y, 4, 9) > 0.74 || hash(x, y, 6) > 0.97;
    if (spot) return ['crosta', 0.12 + 0.14 * hash(x, y, 2)];
    return ['crosta', 0.6 + 0.16 * smooth(x, y, 6, 4) + (hash(x, y, 8) > 0.9 ? 0.14 : 0)];
  }),
  sauceRaw: () => tx(32, (x, y) => ['salsa', 0.5 + 0.18 * smooth(x, y, 4, 1) + (hash(x, y, 2) > 0.9 ? 0.25 : 0) - (hash(x, y, 4) > 0.93 ? 0.2 : 0)]),
  sauceBaked: () => tx(32, (x, y) => {
    if (hash(x, y, 9) > 0.965) return ['pomodoro', 0.98];                    // lucido
    if (smooth(x, y, 5, 3) > 0.72) return ['pomodoro', 0.62];                // olio arancione
    return ['salsa', 0.34 + 0.16 * smooth(x, y, 4, 1) + (hash(x, y, 2) > 0.92 ? 0.2 : 0)];
  }),
  mozz: () => tx(16, (x, y) => ['mozzarella', 0.72 + 0.16 * smooth(x, y, 5, 2) + (hash(x, y, 1) > 0.9 ? 0.12 : 0)]),
  mozzBaked: () => tx(16, (x, y) => {
    if (smooth(x, y, 4, 7) > 0.7) return ['crosta', 0.72 + 0.12 * hash(x, y, 3)];
    return ['mozzarella', 0.82 + 0.12 * smooth(x, y, 5, 2)];
  }),
  grana: () => tx(16, (x, y) => ['crema', 0.72 + 0.2 * hash(x, y, 2) - (hash(x, y, 4) > 0.85 ? 0.22 : 0)]),
  basil: () => tx(16, (x, y) => {
    const vein = Math.abs(y - 8) < 1 && x > 1 && x < 15, side = ((x + Math.abs(y - 8) * 2) % 6) === 0;
    return ['basilico', vein ? 0.72 : 0.52 + (y < 4 || y > 12 ? -0.14 : 0) + (side ? 0.08 : 0) + 0.05 * hash(x, y, 1)];
  }),
  ceramic: (band = 'maiolica') => tx(16, (x, y) => {
    if (y < 3) return [band, 0.45 + (x % 4 === 0 ? 0.2 : 0)];                // bordo dipinto
    if (y === 4 && x % 3 === 0) return [band, 0.62];
    return ['ceramica', 0.82 + 0.06 * hash(x, y, 2)];
  }),
  terracotta: () => tx(16, (x, y) => ['muro', 0.5 + 0.1 * smooth(x, y, 4, 2) + (hash(x, y, 3) > 0.9 ? 0.1 : 0)]),
  plaster: () => tx(32, (x, y) => ['intonaco', 0.6 + 0.12 * (smooth(x, y, 9, 4) - 0.5) + (hash(x, y, 9) > 0.93 ? 0.08 : 0) - (hash(x, y, 10) > 0.95 ? 0.1 : 0)], 0.012),
  cotto: () => tx(32, (x, y) => {
    const g = x % 16 === 0 || y % 16 === 0;
    return g ? ['pietra', 0.42] : ['muro', 0.46 + 0.12 * hash(Math.floor(x / 16), Math.floor(y / 16), 2) + 0.06 * smooth(x, y, 5, 1)];
  }, 0.012),
  tiles: () => tx(16, (x, y) => {                    // maiolica della credenza / alzatina
    const e = x % 8 === 0 || y % 8 === 0, cx = (x % 8) - 4, cy = (y % 8) - 4;
    if (e) return ['ceramica', 0.7];
    return Math.abs(cx) + Math.abs(cy) < 3 ? ['maiolica', 0.5] : ['ceramica', 0.88];
  }, 0.006),
  ovenFloor: () => tx(64, (x, y) => {
    const g = x % 32 === 0 || y % 32 === 0;
    const soot = smooth(x, y, 9, 5) > 0.8;
    if (g) return ['roccia', 0.2];
    return ['pietra', 0.46 + 0.14 * smooth(x, y, 6, 2) - (soot ? 0.1 : 0) - (hash(x, y, 4) > 0.94 ? 0.15 : 0)];
  }, 0.005),
  ovenDome: () => tx(32, (x, y) => {
    const row = Math.floor(y / 6), off = (row % 2) * 6, m = (y % 6 === 0) || ((x + off) % 12 === 0);
    return m ? ['roccia', 0.12] : ['muro', 0.26 + 0.12 * hash(Math.floor((x + off) / 12), row, 3)];
  }, 0.02),
  steel: () => tx(16, (x, y) => ['acciaio', ((x + y) % 4 === 0) ? 0.2 : 0.62 + 0.08 * hash(x, y, 1)]),
  copper: () => tx(16, (x, y) => ['rame', 0.55 + 0.2 * Math.sin(x * 0.6) * 0.5 + (hash(x, y, 2) > 0.9 ? 0.2 : 0)]),
  sky: () => tx(256, (x, y) => ['azzurro', 0.9 - y / 256 * 0.45 + (hash(x, y, 1) > 0.97 ? 0.08 : 0)]),
  linen: () => tx(16, (x, y) => ['lino', 0.8 + ((x + y) % 2 === 0 ? 0.04 : 0) - (y % 8 === 0 ? 0.15 : 0)]),
  bluePaint: () => tx(16, (x, y) => ['azzurro', 0.5 + 0.08 * smooth(x, y, 6, 3) - (x % 16 === 0 ? 0.2 : 0)]),
  flourMark: () => alphaTex(64, (x, y) => ['farina', 0.7 + 0.25 * hash(x, y, 3)], (x, y) => {
    const r = Math.hypot(x - 31.5, y - 31.5) / 32;
    const d = 0.55 + 0.45 * smooth(x, y, 5, 2);                               // densità della spolverata
    return r < 0.98 && hash(x, y, 7) < (r < 0.86 ? d * 0.55 : 0.85);
  }),
  puff: (s, bright = false) => alphaTex(32, (x, y) => {
    const r = Math.hypot(x - 15.5, y - 15.5) / 16, lit = (x + y) / 64;
    return bright ? ['farina', 0.85 + 0.15 * (1 - lit)] : ['farina', 0.5 + 0.45 * (1 - lit) - r * 0.25 + 0.1 * hash(x, y, s)];
  }, (x, y) => {
    let inside = false;
    for (let k = 0; k < 4; k++) {
      const cx = 10 + 12 * hash(k, s, 1), cy = 10 + 12 * hash(k, s, 2), r = 6 + 4 * hash(k, s, 3);
      if (Math.hypot(x - cx, y - cy) < r) inside = true;
    }
    return inside;
  }),
  flame: (f) => alphaTex(32, (x, y) => {
    const v = 1 - y / 32, c = Math.abs(x - 15.5) / 16;
    return ['brace', clamp01(0.45 + 0.6 * (1 - c * 2) * (1 - v) + 0.15 * hash(x, y + f * 7, 2))];
  }, (x, y) => {
    const v = 1 - y / 32;                                                       // 0 in basso, 1 in alto
    const w = 8 * Math.pow(1 - v, 1.1) * (0.75 + 0.25 * Math.sin(v * 9 + f * 1.7)) + 0.5;
    const cx = 15.5 + 3 * Math.sin(v * 5 + f * 1.3) * v;
    return Math.abs(x - cx) < w * (0.8 + 0.3 * smooth(x, y + f * 9, 4, 3)) && v < 0.92 - 0.1 * hash(x, f, 1);
  }),
};

// --------------------------------------------------------------- materiali con funzioni extra
// opts.vis: {value} -> dissolvenza a dither; opts.cook: {value} + opts.map2 -> cottura a dither;
// opts.spiral: uniform della salsa a spirale (coordinate locali xy della CircleGeometry)
function patch(m, o) {
  m.onBeforeCompile = sh => {
    let pre = BAYER, head = '';
    if (o.vis) { sh.uniforms.uVis = o.vis; pre += 'uniform float uVis;\n'; head += 'if (uVis < 0.999 && uVis <= bayer4(gl_FragCoord.xy)) discard;\n'; }
    if (o.cook) { sh.uniforms.uCook = o.cook; sh.uniforms.map2 = { value: o.map2 }; pre += 'uniform float uCook; uniform sampler2D map2;\n'; }
    if (o.spiral) {
      Object.assign(sh.uniforms, o.spiral);
      pre += 'uniform float uPhi; uniform float uR0; uniform float uB; uniform float uRmax; uniform float uBlob; varying vec3 vLocal;\n';
      sh.vertexShader = 'varying vec3 vLocal;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvLocal = position;');
      head += `{
        float r = length(vLocal.xy); float th = atan(vLocal.y, vLocal.x); if (th < 0.0) th += 6.2831853;
        float rr = r + 0.0035 * sin(th * 7.0 + r * 90.0);
        bool cov = rr < uBlob;
        float kk = floor(((rr - uR0) / uB - th) / 6.2831853 + 0.5);
        if (uPhi > 0.0 && rr < uRmax && (kk < 0.0 || th + 6.2831853 * kk <= uPhi)) cov = true;
        if (!cov) discard; }\n`;
    }
    sh.fragmentShader = pre + sh.fragmentShader.replace('void main() {', 'void main() {\n' + head);
    if (o.cook) sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', `
      vec4 c1 = texture2D(map, vMapUv); vec4 c2 = texture2D(map2, vMapUv);
      vec2 cell = floor(vMapUv * ${(o.cells || 32).toFixed(1)});
      float nn = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
      diffuseColor *= ((uCook * 1.35 - 0.35 * nn) > bayer4(gl_FragCoord.xy)) ? c2 : c1;`);
  };
  m.customProgramCacheKey = () => 'pk' + (o.vis ? 'v' : '') + (o.cook ? 'c' + (o.cells || 32) : '') + (o.spiral ? 's' : '') + (m.isSpriteMaterial ? 'S' : '');
  return m;
}
const M = (map, extra = {}) => toon({ map, ...extra });
const C = (hex, extra = {}) => toon({ color: new THREE.Color(hex), ...extra });

// UV planari dall'alto (x, z) -> texel di dimensione costante sul tavolo
function planarUV(geo, mppx, size) {
  const p = geo.attributes.position, uv = geo.attributes.uv;
  const k = 1 / (mppx * size);
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) * k, -p.getZ(i) * k);
  uv.needsUpdate = true;
  return geo;
}
function boxTex(w, h, d, tex) {                     // box con la texture a densità costante sul lato alto
  const t = tex.clone(); t.needsUpdate = true;
  const k = tex.userData.mppx * tex.userData.size;
  t.repeat.set(w / k, d / k);
  return new THREE.Mesh(new THREE.BoxGeometry(w, h, d), M(t));
}
function lathe(profile, segs, mat) {
  const g = new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(r, y)), segs);
  return new THREE.Mesh(g, mat);
}
function bowlProfile(R, H, wall = 0.005, foot = 0.6) {
  const o = [], n = 7;
  o.push([0.0001, 0], [R * foot, 0]);
  for (let i = 1; i <= n; i++) { const a = i / n; o.push([R * foot + (R - R * foot) * Math.sin(a * Math.PI / 2), H * a]); }
  o.push([R - wall, H]);
  for (let i = n; i >= 1; i--) { const a = i / n; o.push([(R * foot + (R - R * foot) * Math.sin(a * Math.PI / 2)) - wall, H * a + wall * 0.8]); }
  o.push([0.0001, wall * 1.6]);
  return o;
}
function leafGeometry(len = 0.055, wid = 0.03) {
  const s = new THREE.Shape();
  s.moveTo(0, 0);
  s.bezierCurveTo(len * 0.25, wid * 0.62, len * 0.7, wid * 0.55, len, 0);
  s.bezierCurveTo(len * 0.7, -wid * 0.55, len * 0.25, -wid * 0.62, 0, 0);
  const g = new THREE.ShapeGeometry(s, 6);
  g.rotateX(-Math.PI / 2);                            // nel piano xz
  const p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i);
    p.setY(i, (z * z) / wid * 0.9 + 0.004 * Math.sin(x / len * Math.PI));     // foglia leggermente a coppa
    uv.setXY(i, x / len, 0.5 + z / wid);
  }
  g.computeVertexNormals();
  return g;
}
function shadowy(o, cast = true) { o.traverse(m => { if (m.isMesh) { m.castShadow = cast; m.receiveShadow = true; } }); return o; }

// ------------------------------------------------------------------ impasto / pizza (profilo morph)
const NP = 30;
function doughProfile(f, rise) {
  const pts = [];
  for (let i = 0; i < NP; i++) {
    const s = i / (NP - 1);
    const a = s * Math.PI;
    const bx = 0.07 * Math.sin(a), by = 0.07 * (1 + Math.cos(a)) * 0.58;
    const hc = 0.007 + 0.002 * rise, Rf = 0.136, Rr = 0.168 + 0.003 * rise, hr = 0.019 + 0.014 * rise;
    let dx, dy;
    if (s < 0.45) { const u = s / 0.45; dx = Rf * u; dy = hc + 0.0012 * Math.sin(u * 11); }
    else if (s < 0.86) {
      const u = (s - 0.45) / 0.41;
      dx = Rf + (Rr - Rf) * (0.5 - 0.5 * Math.cos(Math.PI * u));
      dy = lerp(hc, 0.002, u) + (hr - lerp(hc, 0.002, u)) * Math.pow(Math.sin(Math.PI * u), 0.8);
    } else { const u = (s - 0.86) / 0.14; dx = Rr * (1 - u) + 0.0001; dy = 0; }
    pts.push([lerp(bx, dx, f) + 0.0001, lerp(by, dy, f)]);
  }
  return pts.reverse();                               // dal basso verso l'alto (convenzione Lathe)
}

// ---------------------------------------------------------------------------------- creazione
export async function create(spec, { W, H }) {
  const A = spec.anim || {};
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.03, 60);
  const track = orbitTrack(spec.camera);
  const visK = { value: 1 }, visO = { value: 0 };
  const kitchen = new THREE.Group(), oven = new THREE.Group(), props = new THREE.Group(), pizza = new THREE.Group();
  scene.add(kitchen, oven, props, pizza);
  scene.background = new THREE.Color('#2a1018');

  // ---- luci: sole dalla finestra (dietro a sinistra, alto) -> ombre in basso a destra nella vista zenitale
  const hemi = new THREE.HemisphereLight(0xffe2b8, 0x7a3a2c, 1.0); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffd8a0, 2.3);
  sun.position.set(-1.5, 2.9, -1.9); sun.target.position.set(0, 0, 0); scene.add(sun, sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -1.3, right: 1.3, top: 1.3, bottom: -1.3, near: 0.5, far: 8 });
  sun.shadow.bias = -0.0006;
  const fireLight = new THREE.PointLight(0xff9a40, 0, 3.2, 1.2); fireLight.position.set(-0.55, 0.28, -0.5); scene.add(fireLight);

  // =============================================================== CUCINA (gruppo "kitchen")
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), M((() => { const t = T.cotto(); t.repeat.set(8 / 0.384, 8 / 0.384); return t; })()));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.9; floor.receiveShadow = true; kitchen.add(floor);
  const plaster = T.plaster();
  const wallM = (w, h) => { const t = plaster.clone(); t.needsUpdate = true; t.repeat.set(w / 0.384, h / 0.384); return M(t); };
  // muro di fondo con finestra (foro x -1.1..-0.35, y 0.25..1.55)
  const WZ = -1.5, Y0 = -0.9, Y1 = 2.3;
  const wallPart = (x0, x1, y0, y1) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, y1 - y0), wallM(x1 - x0, y1 - y0)); m.position.set((x0 + x1) / 2, (y0 + y1) / 2, WZ); m.receiveShadow = true; kitchen.add(m); };
  wallPart(-2, -1.1, Y0, Y1); wallPart(-0.35, 2, Y0, Y1); wallPart(-1.1, -0.35, Y0, 0.25); wallPart(-1.1, -0.35, 1.55, Y1);
  for (const sx of [-1, 1]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(4, Y1 - Y0), wallM(4, Y1 - Y0));
    m.rotation.y = -sx * Math.PI / 2; m.position.set(sx * 2, (Y0 + Y1) / 2, 0.5); kitchen.add(m);
  }
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(4, 4.2), C('#6e3420')); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, Y1, 0.4); kitchen.add(ceil);
  for (const x of [-1.25, -0.65, 0.65, 1.25]) {        // travi (fuori dalla verticale del tavolo)
    const b = boxTex(0.14, 0.16, 4.2, T.planks()); b.position.set(x, Y1 - 0.08, 0.4); b.userData.noShadow = true; kitchen.add(b);
  }
  // finestra: telaio, scuri verdi aperti, davanzale con geranio, fuori cielo e tetti
  const frameM = C('#ead2b6');
  const fr = [[-0.725, 0.25, 0.79, 0.06], [-0.725, 1.55, 0.79, 0.06], [-1.1, 0.9, 0.06, 1.36], [-0.35, 0.9, 0.06, 1.36], [-0.725, 0.9, 0.04, 1.3], [-0.725, 0.95, 0.75, 0.04]];
  for (const [x, y, w, h] of fr) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.08), frameM); m.position.set(x, y, WZ + 0.02); kitchen.add(m); }
  for (const sd of [-1, 1]) {
    const sh = new THREE.Mesh(new THREE.BoxGeometry(0.36, 1.3, 0.03), C('#4a8a48'));
    sh.position.set(sd < 0 ? -1.3 : -0.15, 0.9, WZ + 0.05); sh.rotation.y = sd * 0.25; kitchen.add(sh);
    for (let k = 0; k < 9; k++) { const sl = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.012, 0.035), C('#2e6e3a')); sl.position.set(sd < 0 ? -1.3 : -0.15, 0.36 + k * 0.13, WZ + 0.07); sl.rotation.y = sd * 0.25; kitchen.add(sl); }
  }
  const sill = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.05, 0.2), frameM); sill.position.set(-0.725, 0.22, WZ + 0.08); kitchen.add(sill);
  const pot = lathe(bowlProfile(0.07, 0.11, 0.008, 0.75), 10, M(T.terracotta())); pot.position.set(-0.95, 0.245, WZ + 0.08); kitchen.add(pot);
  for (let k = 0; k < 14; k++) {                      // geranio: foglie e fiori rossi
    const red = k % 3 === 0;
    const b = new THREE.Mesh(new THREE.IcosahedronGeometry(red ? 0.028 : 0.04, 0), C(red ? '#d83424' : '#2e7c30'));
    b.position.set(-0.95 + (hash(k, 1, 2) - 0.5) * 0.2, 0.38 + hash(k, 2, 2) * 0.12, WZ + 0.08 + (hash(k, 3, 2) - 0.5) * 0.08); kitchen.add(b);
  }
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(3.5, 2.6), new THREE.MeshBasicMaterial({ map: (() => { const t = T.sky(); t.repeat.set(1, 1); t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t; })() }));
  sky.position.set(-0.7, 1.2, -3.4); kitchen.add(sky);
  const roofs = [[-1.4, 0.35, 0.9, 0.5], [-0.55, 0.25, 0.8, 0.4], [0.15, 0.45, 0.7, 0.6]];
  for (const [x, y, w, h] of roofs) {
    const body = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color('#e89a62') })); body.position.set(x, y, -3.3); kitchen.add(body);
    const roof = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.1, 0.08), new THREE.MeshBasicMaterial({ color: new THREE.Color('#a3442c') })); roof.position.set(x, y + h / 2, -3.29); kitchen.add(roof);
  }
  const cyp = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.8, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color('#1e3a24') })); cyp.position.set(-0.85, 0.75, -3.25); kitchen.add(cyp);
  // credenza azzurra a destra, con alzatina di maiolica, mensola di piatti, rame appeso, olio, basilico in vaso
  const cred = boxTex(1.2, 0.9, 0.45, T.bluePaint()); cred.position.set(0.95, -0.45, WZ + 0.23); kitchen.add(cred);
  const credTop = boxTex(1.26, 0.04, 0.5, T.planks()); credTop.position.set(0.95, 0.02, WZ + 0.25); kitchen.add(credTop);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.5), M((() => { const t = T.tiles(); t.repeat.set(1.2 / 0.096, 0.5 / 0.096); return t; })())); back.position.set(0.95, 0.29, WZ + 0.005); kitchen.add(back);
  const shelf = boxTex(1.1, 0.03, 0.2, T.planks()); shelf.position.set(0.95, 1.15, WZ + 0.1); kitchen.add(shelf);
  for (let k = 0; k < 6; k++) {
    const pl = lathe([[0.0001, 0], [0.07, 0.003], [0.09, 0.012], [0.085, 0.014], [0.0001, 0.006]], 14, M(T.ceramic(k % 2 ? 'maiolica' : 'teal')));
    pl.rotation.x = Math.PI / 2 - 0.12; pl.position.set(0.55 + k * 0.16, 1.255, WZ + 0.06); kitchen.add(pl);
  }
  for (let k = 0; k < 3; k++) {                       // padelle di rame appese
    const r = 0.11 + k * 0.025;
    const pan = lathe([[0.0001, 0], [r, 0], [r + 0.01, 0.045], [r + 0.004, 0.047], [0.0001, 0.006]], 16, M(T.copper()));
    pan.rotation.x = Math.PI / 2; pan.position.set(0.55 + k * 0.33, 0.82, WZ + 0.06); kitchen.add(pan);
    const hd = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.2, 0.012), C('#3a1010')); hd.position.set(0.55 + k * 0.33, 0.82 + r + 0.1, WZ + 0.06); kitchen.add(hd);
  }
  const rail = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.02, 0.02), C('#6a2014')); rail.position.set(0.95, 1.08, WZ + 0.06); kitchen.add(rail);
  const jug = lathe([[0.0001, 0], [0.06, 0], [0.075, 0.08], [0.05, 0.17], [0.058, 0.2], [0.05, 0.2], [0.0001, 0.05]], 14, M(T.ceramic('maiolica')));
  jug.position.set(0.55, 0.04, WZ + 0.25); kitchen.add(jug);
  const bottle = lathe([[0.0001, 0], [0.035, 0], [0.035, 0.16], [0.012, 0.22], [0.012, 0.27], [0.0001, 0.27]], 10, C('#988a20'));
  bottle.position.set(0.8, 0.04, WZ + 0.22); kitchen.add(bottle);
  const bpot = lathe(bowlProfile(0.065, 0.1, 0.008, 0.75), 10, M(T.terracotta())); bpot.position.set(1.3, 0.04, WZ + 0.25); kitchen.add(bpot);
  for (let k = 0; k < 16; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.035, 0), C(k % 2 ? '#4e9a34' : '#2e7c30')); b.position.set(1.3 + (hash(k, 4, 1) - 0.5) * 0.14, 0.17 + hash(k, 5, 1) * 0.14, WZ + 0.25 + (hash(k, 6, 1) - 0.5) * 0.12); kitchen.add(b); }
  const bowls = [[1.05, 0.04, 0.09, 'teal'], [1.05, 0.085, 0.075, 'maiolica']];
  for (const [x, y, r, b] of bowls) { const bw = lathe(bowlProfile(r, 0.045), 14, M(T.ceramic(b))); bw.position.set(x, y, WZ + 0.27); kitchen.add(bw); }
  // fasci di luce dalla finestra (solo nella vista di stabilimento) + pulviscolo
  const shafts = [];
  for (let k = 0; k < 3; k++) {
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.22 + k * 0.08, 2.4), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fff0b8'), transparent: true, opacity: 0.1, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
    sh.position.set(-0.55 + k * 0.12, 0.65, WZ + 0.9); sh.rotation.set(-0.72, 0.15, 0.5); sh.userData.noNormals = true; sh.userData.noShadow = true; kitchen.add(sh); shafts.push(sh);
  }
  const motes = [];
  for (let k = 0; k < 14; k++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.008, 0.008), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fff8c8') })); m.userData.noNormals = true; m.userData.noShadow = true; kitchen.add(m); motes.push(m); }

  // tavolo da lavoro in legno, tovaglia a quadretti (copre parte del tavolo), tagliere, bicchieri, tovagliolo, sedia
  const top = boxTex(1.3, 0.06, 2.0, T.planks()); top.position.set(0, -0.03, 0); kitchen.add(top);
  for (const [x, z] of [[-0.58, -0.92], [0.58, -0.92], [-0.58, 0.92], [0.58, 0.92]]) { const l = boxTex(0.08, 0.84, 0.08, T.planks()); l.position.set(x, -0.48, z); kitchen.add(l); }
  const clothTex = T.cloth(); clothTex.repeat.set(0.68 / 0.08, 1.2 / 0.08);
  const cloth = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.003, 1.2), M(clothTex)); cloth.position.set(0, 0.0015, 0.02); kitchen.add(cloth);
  const boardTex = T.board();
  const boardG = planarUV(new THREE.CylinderGeometry(0.19, 0.19, 0.02, 40), 0.0025, 32);
  const board = new THREE.Mesh(boardG, M(boardTex)); board.position.set(0, 0.013, 0); kitchen.add(board);
  const flourMark = new THREE.Mesh(new THREE.CircleGeometry(0.178, 40), new THREE.MeshToonMaterial({ map: T.flourMark(), alphaTest: 0.5, gradientMap: board.material.gradientMap }));
  flourMark.rotation.x = -Math.PI / 2; flourMark.position.y = 0.0235; flourMark.userData.noNormals = true; kitchen.add(flourMark);
  const glassM = C('#bcdcc4'), waterM = C('#7cc8e0');
  for (const [x, z] of [[0.43, -0.62], [-0.44, 0.7]]) {
    const g = lathe([[0.0001, 0], [0.03, 0], [0.036, 0.1], [0.032, 0.1], [0.026, 0.006], [0.0001, 0.006]], 16, glassM); g.position.set(x, 0, z); kitchen.add(g);
    const w = new THREE.Mesh(new THREE.CircleGeometry(0.03, 16), waterM); w.rotation.x = -Math.PI / 2; w.position.set(x, 0.07, z); kitchen.add(w);
  }
  const carafe = lathe([[0.0001, 0], [0.05, 0], [0.06, 0.08], [0.03, 0.17], [0.034, 0.21], [0.028, 0.21], [0.0001, 0.02]], 16, glassM); carafe.position.set(0.47, 0, 0.66); kitchen.add(carafe);
  const napkin = boxTex(0.14, 0.008, 0.14, T.linen()); napkin.position.set(-0.43, 0.004, -0.5); napkin.rotation.y = 0.3; kitchen.add(napkin);
  const chair = new THREE.Group();
  const seat = boxTex(0.42, 0.04, 0.42, T.planks()); seat.position.y = -0.45; chair.add(seat);
  for (const [x, z] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) { const l = boxTex(0.04, 0.45, 0.04, T.planks()); l.position.set(x, -0.68, z); chair.add(l); }
  const bk = boxTex(0.42, 0.5, 0.04, T.planks()); bk.position.set(0, -0.2, 0.19); chair.add(bk);
  chair.position.set(-0.85, 0, 0.55); chair.rotation.y = 0.5; kitchen.add(chair);
  shadowy(kitchen);
  for (const m of [floor, ceil, sky]) m.castShadow = false;
  kitchen.traverse(o => { if (o.userData.noShadow) o.castShadow = false; });
  kitchen.traverse(o => { if (o.isMesh && o.position.z <= WZ + 0.3 && o !== floor) o.castShadow = false; });

  // ================================================================= FORNO (gruppo "oven")
  const ovFloorTex = T.ovenFloor();
  const ovFloor = new THREE.Mesh(planarUV(new THREE.CircleGeometry(1.5, 48).rotateX(-Math.PI / 2), 0.005, 64), M(ovFloorTex));
  ovFloor.position.y = 0.022; oven.add(ovFloor);
  const domeTex = T.ovenDome(); domeTex.repeat.set(14, 5);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1.5, 40, 14, 0, TAU, 0, Math.PI / 2), M(domeTex, { side: THREE.BackSide, color: new THREE.Color('#c08870') }));
  dome.scale.set(1, 0.72, 1); dome.position.y = 0.022; oven.add(dome);
  const logs = new THREE.Group();
  for (let k = 0; k < 3; k++) {
    const lg = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.04, 0.34, 7), C('#4e2218'));
    lg.rotation.z = Math.PI / 2; lg.rotation.y = 0.5 + k * 0.5; lg.position.set(0, 0.06 + (k === 2 ? 0.06 : 0), (k - 1) * 0.06); logs.add(lg);
  }
  const embers = [];
  for (let k = 0; k < 18; k++) {
    const e = new THREE.Mesh(new THREE.IcosahedronGeometry(0.018 + 0.012 * hash(k, 1, 9), 0), new THREE.MeshBasicMaterial({ color: new THREE.Color(['#e05418', '#f88a28', '#fcc048'][k % 3]) }));
    e.position.set((hash(k, 2, 9) - 0.5) * 0.35, 0.03, (hash(k, 3, 9) - 0.5) * 0.3); logs.add(e); embers.push(e);
  }
  logs.position.set(-0.62, 0.022, -0.5); oven.add(logs);
  const flameTex = [0, 1, 2, 3].map(f => T.flame(f));
  const flames = [];
  for (let k = 0; k < 6; k++) {
    const sm = new THREE.SpriteMaterial({ map: flameTex[k % 4], alphaTest: 0.5, depthWrite: true });
    const s = new THREE.Sprite(sm); const h = 0.22 + 0.12 * hash(k, 1, 4);
    s.scale.set(h * 0.7, h, 1); s.position.set(-0.62 + (hash(k, 2, 4) - 0.5) * 0.3, 0.06 + h / 2, -0.5 + (hash(k, 3, 4) - 0.5) * 0.22);
    s.userData = { noNormals: true, k, h }; oven.add(s); flames.push(s);
  }
  const sparks = [];
  for (let k = 0; k < 16; k++) { const s = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.008, 0.008), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fde680') })); s.userData.noNormals = true; oven.add(s); sparks.push(s); }
  for (let k = 0; k < 40; k++) {                      // cenere sul pavimento del forno
    const a = new THREE.Mesh(new THREE.BoxGeometry(0.01, 0.003, 0.01), C(k % 2 ? '#5e5664' : '#8a828c'));
    const ang = hash(k, 1, 3) * TAU, r = 0.35 + 0.9 * hash(k, 2, 3);
    a.position.set(Math.cos(ang) * r, 0.024, Math.sin(ang) * r); oven.add(a);
  }
  shadowy(oven); dome.castShadow = false; ovFloor.castShadow = false;
  oven.traverse(o => { if (o.isMesh || o.isSprite) patch(o.material, { vis: visO }); });
  kitchen.traverse(o => { if (o.isMesh && o.material.isMeshToonMaterial) patch(o.material, { vis: visK }); });

  // ============================================================== INGREDIENTI (vista dall'alto)
  const P = {
    dough: [0, -0.40], sauce: [-0.265, -0.11], mozz: [0.265, -0.11], basil: [-0.245, 0.3], grana: [0.25, 0.3],
  };
  const R = { dough: 0.07, sauce: 0.066, mozz: 0.078, basil: 0.07, grana: 0.06 };
  // salsa: ciotola di maiolica, salsa, cucchiaio sporco di salsa
  const sauceG = new THREE.Group();
  sauceG.add(lathe(bowlProfile(0.066, 0.046), 20, M(T.ceramic('maiolica'))));
  const sTop = new THREE.Mesh(planarUV(new THREE.CircleGeometry(0.058, 20).rotateX(-Math.PI / 2), 0.0025, 32), M(T.sauceRaw())); sTop.position.y = 0.036; sauceG.add(sTop);
  const spoonMk = (coat) => {
    const g = new THREE.Group();
    const bowlS = new THREE.Mesh(new THREE.SphereGeometry(0.022, 10, 6, 0, TAU, Math.PI / 2, Math.PI / 2), C(coat ? '#cc3424' : '#a49caa', { side: THREE.DoubleSide }));
    bowlS.scale.set(1.35, 0.5, 1); g.add(bowlS);
    const hd = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.008, 0.014), M(T.steel())); hd.position.set(0.1, 0.018, 0); hd.rotation.z = 0.25; g.add(hd);
    return g;
  };
  const restSpoon = spoonMk(true); restSpoon.position.set(0.012, 0.045, 0.005); restSpoon.rotation.y = -0.5; sauceG.add(restSpoon);
  // mozzarella: piatto e fette
  const mozzG = new THREE.Group();
  mozzG.add(lathe([[0.0001, 0], [0.055, 0], [0.072, 0.008], [0.08, 0.016], [0.074, 0.017], [0.055, 0.006], [0.0001, 0.006]], 22, M(T.ceramic('teal'))));
  const mozzTex = T.mozz();
  for (let k = 0; k < 6; k++) {
    const sl = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.027, 0.011, 14), M(mozzTex));
    const a = k * TAU / 5 + 0.3, r = k === 5 ? 0 : 0.034;
    sl.position.set(Math.cos(a) * r, 0.013 + (k === 5 ? 0.007 : k * 0.0008), Math.sin(a) * r); sl.scale.set(1 + 0.08 * hash(k, 1, 1), 1, 1 - 0.06 * hash(k, 2, 1)); mozzG.add(sl);
  }
  // basilico: mazzetto di foglie e gambi
  const basilTex = T.basil();
  const leafMat = M(basilTex, { side: THREE.DoubleSide });
  const basilG = new THREE.Group();
  for (let k = 0; k < 8; k++) {
    const lf = new THREE.Mesh(leafGeometry(0.05 + 0.012 * hash(k, 1, 6), 0.028 + 0.008 * hash(k, 2, 6)), leafMat);
    lf.rotation.y = -0.4 + k * 0.62 + 0.2 * hash(k, 3, 6); lf.position.set(0, 0.003 + k * 0.0015, 0); lf.rotation.z = 0.12; basilG.add(lf);
  }
  for (let k = 0; k < 3; k++) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.005, 0.005), C('#4e9a34')); st.position.set(-0.03, 0.004, 0.01 + k * 0.006); st.rotation.y = 2.3 + k * 0.2; basilG.add(st); }
  // grana: ciotolina di terracotta smaltata, mucchietto grattugiato, spicchio
  const granaG = new THREE.Group();
  granaG.add(lathe(bowlProfile(0.056, 0.038), 18, M(T.terracotta())));
  const heapG = new THREE.SphereGeometry(0.047, 14, 7, 0, TAU, 0, Math.PI / 2);
  { const p = heapG.attributes.position; for (let i = 0; i < p.count; i++) { const k = 1 + 0.12 * (hash(i, 7, 7) - 0.5); p.setXYZ(i, p.getX(i) * k, p.getY(i) * k, p.getZ(i) * k); } heapG.computeVertexNormals(); }
  const heap = new THREE.Mesh(heapG, M(T.grana())); heap.scale.set(1, 0.55, 1); heap.position.y = 0.026; granaG.add(heap);
  const wedge = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.03, 3, 1, false, 0, 1.0), M(T.grana()));
  wedge.position.set(0.05, 0.015, 0.05); wedge.rotation.y = 2.2; granaG.add(wedge);
  const items = { sauce: sauceG, mozz: mozzG, basil: basilG, grana: granaG };
  for (const [k, g] of Object.entries(items)) { g.position.set(P[k][0], 0.003, P[k][1]); shadowy(g); props.add(g); }

  // ================================================================== PIZZA (resta al centro)
  const cookU = { value: 0 };
  const doughMat = patch(M(T.doughRaw(), { side: THREE.DoubleSide }), { cook: cookU, map2: T.doughBaked() });
  const dough = new THREE.Mesh(new THREE.BufferGeometry(), doughMat); dough.castShadow = dough.receiveShadow = true; pizza.add(dough);
  let doughKey = '';
  const setDough = (f, rise) => {
    const key = f.toFixed(3) + '/' + rise.toFixed(3);
    if (key === doughKey) return; doughKey = key;
    const g = new THREE.LatheGeometry(doughProfile(f, rise).map(([r, y]) => new THREE.Vector2(r, y)), 44);
    planarUV(g, 0.0025, 32);
    dough.geometry.dispose(); dough.geometry = g;
  };
  const spiralU = { uPhi: { value: 0 }, uR0: { value: 0.02 }, uB: { value: (0.138 - 0.02) / (5 * TAU) }, uRmax: { value: 0.138 }, uBlob: { value: 0 } };
  const sauceMat = patch(M(T.sauceRaw()), { cook: cookU, map2: T.sauceBaked(), spiral: spiralU });
  const sauce = new THREE.Mesh(planarUV(new THREE.CircleGeometry(0.145, 64), 0.0025, 32), sauceMat);
  // CircleGeometry è nel piano xy: le UV planari vanno calcolate su x, -y
  { const p = sauce.geometry.attributes.position, uv = sauce.geometry.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / 0.08, p.getY(i) / 0.08); }
  sauce.rotation.x = -Math.PI / 2; sauce.receiveShadow = true; pizza.add(sauce);
  const dollop = new THREE.Mesh(new THREE.SphereGeometry(0.02, 10, 6), C('#cc3424')); pizza.add(dollop);
  const spoon = spoonMk(true); pizza.add(spoon); shadowy(spoon);
  const mozzMat = patch(M(T.mozz(), { emissive: new THREE.Color('#6a5444') }), { cook: cookU, map2: T.mozzBaked(), cells: 16 });
  const mozzPieces = [];
  const MP = [[0.012, -0.006], [0.074, 0.028], [-0.058, 0.062], [0.03, -0.088], [-0.044, -0.052], [0.098, -0.052], [-0.104, -0.006], [0.046, 0.1], [-0.018, 0.112], [0.105, 0.075]];
  for (const [k, [x, z]] of MP.entries()) {
    const g = new THREE.IcosahedronGeometry(0.021, 1);
    const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const s = 1 + 0.25 * (hash(i, k, 5) - 0.5); p.setXYZ(i, p.getX(i) * s, p.getY(i) * s, p.getZ(i) * s); }
    g.computeVertexNormals(); planarUV(g, 0.0025, 16);
    const m = new THREE.Mesh(g, mozzMat); m.userData = { x, z, rot: hash(k, 9, 2) * TAU, sx: 1 + 0.35 * hash(k, 3, 3) };
    m.castShadow = m.receiveShadow = true; pizza.add(m); mozzPieces.push(m);
  }
  // grana che cade dalla grattugia
  const NG = 260;
  const granaInst = new THREE.InstancedMesh(new THREE.BoxGeometry(0.0045, 0.003, 0.0045), C('#ffffff'), NG);
  const gcol = ['#fbf2dc', '#f2e0c0', '#fff8c8', '#e4c8a4'];
  for (let i = 0; i < NG; i++) granaInst.setColorAt(i, new THREE.Color(gcol[i % 4]));
  granaInst.receiveShadow = true; pizza.add(granaInst);
  const grater = new THREE.Group();
  const gb = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.012, 0.06), M(T.steel())); grater.add(gb);
  const gh = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.012, 0.02), C('#4e2218')); gh.position.set(0.09, 0, 0); grater.add(gh);
  shadowy(grater, false); pizza.add(grater);
  // basilico finale
  const leaves = [];
  const LV = [[0.02, -0.03, 0.4], [-0.07, 0.04, 2.2], [0.075, 0.06, 4.1], [-0.02, 0.085, 5.3], [0.06, -0.075, 1.3], [-0.08, -0.07, 3.0]];
  for (const [k, [x, z, ry]] of LV.entries()) {
    const lf = new THREE.Mesh(leafGeometry(0.048 + 0.01 * hash(k, 1, 2), 0.028), leafMat);
    lf.userData = { x, z, ry }; lf.castShadow = true; pizza.add(lf); leaves.push(lf);
  }
  // vapore e sbuffo di farina (sprite con dissolvenza a dither)
  const puffTex = [1, 2, 3, 4].map(s => T.puff(s, true));
  const steamTex = [11, 12, 13].map(s => T.puff(s, true));
  const steam = [], puffs = [];
  for (let k = 0; k < 7; k++) {
    const u = { value: 0 };
    const s = new THREE.Sprite(patch(new THREE.SpriteMaterial({ map: steamTex[k % 3], alphaTest: 0.5, depthWrite: false }), { vis: u }));
    s.userData = { noNormals: true, u, k }; scene.add(s); steam.push(s);
  }
  for (let k = 0; k < 14; k++) {
    const u = { value: 0 };
    const s = new THREE.Sprite(patch(new THREE.SpriteMaterial({ map: puffTex[k % 4], alphaTest: 0.5, depthWrite: false }), { vis: u }));
    s.userData = { noNormals: true, u, k }; scene.add(s); puffs.push(s);
  }

  // ---------------------------------------------------------------- ancoraggi per la grafica
  const anchorPts = {
    center: [0, 0.03, 0], pizza: [0, 0.03, 0], pizzaEdge: [0.168, 0.02, 0],
    dough: [P.dough[0], 0.0, P.dough[1] + R.dough + 0.012], sauce: [P.sauce[0], 0.0, P.sauce[1] + R.sauce + 0.01],
    mozz: [P.mozz[0], 0.0, P.mozz[1] + R.mozz + 0.008], basil: [P.basil[0], 0.0, P.basil[1] + R.basil - 0.01],
    grana: [P.grana[0], 0.0, P.grana[1] + R.grana + 0.01],
  };
  const vtmp = new THREE.Vector3();
  const anchorState = {};

  // ------------------------------------------------------------------------------- animazione
  function drop(t, tl, h0 = 0.75, dur = 0.22) {      // caduta dall'alto con schiacciamento all'atterraggio
    if (t < tl - dur) return null;
    if (t < tl) { const u = (t - (tl - dur)) / dur; return { y: h0 * (1 - u * u), sy: 1.06, sxz: 0.97 }; }
    const s = t - tl;
    const q = s < 0.12 ? Math.sin(Math.PI * s / 0.12) * (1 - s / 0.12) : 0;
    return { y: 0, sy: 1 - 0.25 * q, sxz: 1 + 0.14 * q };
  }

  let lastT = 0;
  function update(t) {
    lastT = t;
    const cam = track(t);
    applyOrbit(camera, cam);
    const [c0, c1] = A.clear || [10.25, 10.95];

    // ---- ambiente: tavolo <-> forno (dissolvenza a dither)
    const toO = A.to_oven || [17, 18.3], toT = A.to_table || [22.25, 22.75];
    const ov = sstep(seg(t, toO[0], toO[1])) * (1 - sstep(seg(t, toT[0], toT[1])));
    visK.value = 1 - ov; visO.value = ov;
    kitchen.visible = visK.value > 0.001; oven.visible = visO.value > 0.001;
    const flick = 0.82 + 0.12 * Math.sin(t * 23.0) * Math.sin(t * 7.3) + 0.06 * Math.sin(t * 41.0);
    sun.intensity = 2.3 * (1 - ov);
    hemi.color.setRGB(lerp(1.0, 1.0, ov), lerp(0.886, 0.62, ov), lerp(0.72, 0.32, ov));
    hemi.groundColor.setRGB(lerp(0.48, 0.42, ov), lerp(0.23, 0.16, ov), lerp(0.17, 0.08, ov));
    hemi.intensity = lerp(1.0, 1.05, ov);
    fireLight.intensity = 2.2 * ov * flick;
    // fasci di luce e pulviscolo: solo nella vista di stabilimento (camera bassa)
    const shaftK = clamp01(1 - (cam.pitch - 21) / 25) * (1 - ov);
    for (const s of shafts) { s.material.opacity = 0.11 * shaftK; s.visible = shaftK > 0.02; }
    for (const [k, m] of motes.entries()) {               // periodico su 30 s (loop)
      const ph = t / 30 * TAU * (1 + (k % 3)) + k;
      m.position.set(-0.7 + 0.5 * hash(k, 1, 8) + 0.06 * Math.sin(ph), 0.3 + 0.9 * hash(k, 2, 8) + 0.05 * Math.cos(ph * 2), -0.9 + 0.6 * hash(k, 3, 8));
      m.visible = shaftK > 0.3 && (Math.sin(ph * 2 + k) > -0.3);
    }
    for (const f of flames) {
      const k = f.userData.k, fr = Math.floor(t * 12 + k * 1.7) % 4;
      f.material.map = flameTex[fr];
      const s = 1 + 0.12 * Math.sin(t * 17 + k);
      f.scale.set(f.userData.h * 0.7 * s, f.userData.h * s, 1);
    }
    for (const [k, e] of embers.entries()) e.material.color.set(['#e05418', '#f88a28', '#fcc048'][(k + Math.floor(t * 6 + k * 0.7)) % 3]);
    for (const [k, s] of sparks.entries()) {
      const life = 1.2, ph = ((t + k * 0.37) % life) / life;
      s.position.set(-0.62 + (hash(k, 1, 2) - 0.5) * 0.3 + 0.05 * Math.sin(ph * 9 + k), 0.1 + ph * 0.7, -0.5 + (hash(k, 2, 2) - 0.5) * 0.2);
      s.visible = ph < 0.8;
    }

    // ---- ingredienti: arrivo dall'alto, poi si sollevano e liberano il tavolo
    const dropAt = A.drop || {};
    for (const [k, g] of Object.entries(items)) {
      const d = drop(t, dropAt[k] ?? 6);
      if (!d || t >= c1) { g.visible = false; anchorState[k] = false; continue; }
      g.visible = true; anchorState[k] = t < c0;
      const u = seg(t, c0, c1), out = u * u;
      const dir = new THREE.Vector2(P[k][0], P[k][1]).normalize();
      g.position.set(P[k][0] + dir.x * 0.45 * out, 0.003 + d.y + 1.6 * out, P[k][1] + dir.y * 0.45 * out);
      g.scale.set(d.sxz, d.sy, d.sxz);
      g.traverse(o => { if (o.isMesh) o.castShadow = u < 0.15; });
    }

    // ---- pizza
    const pizzaOn = t >= (dropAt.dough ?? 5) - 0.22 && t < (A.flour_puff || [27.55])[0] + 0.45;
    pizza.visible = pizzaOn;
    const [fl0, fl1] = A.flatten || [11, 11.9];
    const cook = sstep(seg(t, ...(A.cook || [18.2, 21.6])));
    cookU.value = cook;
    const fRaw = seg(t, fl0, fl1);
    const f = fRaw <= 0 ? 0 : Math.min(1.04, backOut(fRaw));
    setDough(Math.min(f, 1.04), cook);
    // posizione impasto: caduta in alto, poi scivola al centro sul tagliere
    const dd = drop(t, dropAt.dough ?? 5) || { y: 0, sy: 1, sxz: 1 };
    const mv = sstep(seg(t, c0 + 0.1, c1));
    const hop = Math.sin(Math.PI * mv) * 0.06;
    dough.position.set(lerp(P.dough[0], 0, mv), lerp(0.0, 0.023, mv) + dd.y + hop, lerp(P.dough[1], 0, mv));
    dough.scale.set(dd.sxz, dd.sy, dd.sxz);
    dough.rotation.y = -TAU * sstep(fRaw) * 1.0;             // un giro mentre si allarga
    anchorState.dough = t >= (dropAt.dough ?? 5) && t < c0;
    const topY = 0.023 + 0.007 + 0.002 * cook;               // superficie del disco

    // salsa: cucchiaio dall'alto a destra, goccia, spirale
    const [si0, si1] = A.spoon_in || [12, 12.5], [sp0, sp1] = A.spread || [12.5, 13.6], [so0, so1] = A.spoon_out || [13.6, 13.95];
    const phiMax = 5 * TAU;
    const phi = sstep(seg(t, sp0, sp1)) * phiMax;
    spiralU.uPhi.value = t >= sp0 ? Math.max(phi, 1e-4) : 0;
    spiralU.uBlob.value = t >= si1 - 0.05 ? 0.012 + 0.012 * sstep(seg(t, si1 - 0.05, sp0 + 0.15)) : 0;
    sauce.visible = t >= si1 - 0.05;
    sauce.position.y = topY + 0.0012;
    const dl = seg(t, si1 - 0.12, si1);
    dollop.visible = t >= si1 - 0.12 && t < si1;
    dollop.position.set(0, topY + 0.06 * (1 - dl * dl), 0);
    spoon.visible = t >= si0 && t < so1;
    if (spoon.visible) {
      let x, y, z, tilt;
      if (t < si1) { const u = sstep(seg(t, si0, si1)); x = lerp(0.42, 0.02, u); y = topY + lerp(0.32, 0.03, u); z = lerp(-0.45, -0.02, u); tilt = lerp(0, 0.6, u); }
      else if (t < sp1) {
        const r = spiralU.uR0.value + spiralU.uB.value * phi;
        x = r * Math.cos(phi); z = -r * Math.sin(phi); y = topY + 0.012; tilt = 0.1;
      } else { const u = sstep(seg(t, so0, so1)); const r = 0.138; x = lerp(r * Math.cos(phiMax), 0.45, u); z = lerp(-r * Math.sin(phiMax), -0.45, u); y = topY + 0.012 + 0.3 * u; tilt = 0.1; }
      spoon.position.set(x, y, z); spoon.rotation.set(0, -0.7, tilt);
    }

    // mozzarella: pezzi strappati che cadono uno alla volta; in forno si sciolgono
    const [md0, md1] = A.mozz_drop || [15, 15.85];
    for (const [k, m] of mozzPieces.entries()) {
      const tl = md0 + 0.16 + (md1 - md0 - 0.16) * k / (mozzPieces.length - 1);
      const d = drop(t, tl, 0.45, 0.16);
      if (!d) { m.visible = false; continue; }
      m.visible = true;
      const melt = cook;
      m.position.set(m.userData.x * (1 + 0.08 * melt), topY + 0.004 + d.y - 0.004 * melt, m.userData.z * (1 + 0.08 * melt));
      m.rotation.set(0, m.userData.rot, 0);
      const sxz = d.sxz * m.userData.sx * (1 + 0.45 * melt);
      m.scale.set(sxz, d.sy * (0.55 - 0.28 * melt), d.sxz * (1 + 0.45 * melt));
    }

    // grana: la grattugia passa da sinistra a destra, i granelli cadono e restano
    const [g0, g1] = A.grana_fall || [23, 23.9];
    const gx = u => lerp(-0.2, 0.22, u);
    grater.visible = t > g0 - 0.25 && t < g1 + 0.1;
    if (grater.visible) {
      const u = seg(t, g0 - 0.25, g1 + 0.1);
      grater.position.set(lerp(-0.42, 0.42, u), 0.3 + 0.02 * Math.sin(t * 30), -0.11); grater.rotation.set(0.15, 0.1, 0.05 * Math.sin(t * 40));
    }
    const mtx = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), ps = new THREE.Vector3();
    for (let i = 0; i < NG; i++) {
      const ue = hash(i, 1, 11), te = g0 + (g1 - g0 - 0.2) * ue;
      const ang = hash(i, 2, 11) * TAU, rr = 0.143 * Math.sqrt(hash(i, 3, 11));
      const lx = rr * Math.cos(ang), lz = rr * Math.sin(ang), ly = topY + 0.006 + 0.004 * hash(i, 4, 11);
      if (t < te) { sc.set(0, 0, 0); ps.set(0, -1, 0); }
      else {
        const u = clamp01((t - te) / 0.2);
        const sx = gx(ue) + (hash(i, 5, 11) - 0.5) * 0.06, sz = -0.11 + (hash(i, 6, 11) - 0.5) * 0.04;
        ps.set(lerp(sx, lx, u), lerp(0.29, ly, u * u), lerp(sz, lz, u)); sc.set(1, 1, 1);
      }
      q.setFromEuler(new THREE.Euler(0, hash(i, 7, 11) * 3, 0));
      mtx.compose(ps, q, sc); granaInst.setMatrixAt(i, mtx);
    }
    granaInst.instanceMatrix.needsUpdate = true;

    // basilico: le foglie scendono ondeggiando e si posano
    const [b0, b1] = A.basil_fall || [23.85, 24.6];
    for (const [k, lf] of leaves.entries()) {
      const tl = b0 + 0.25 + (b1 - b0 - 0.25) * k / (leaves.length - 1);
      if (t < tl - 0.25) { lf.visible = false; continue; }
      lf.visible = true;
      const u = clamp01((t - (tl - 0.25)) / 0.25), w = 1 - u;
      lf.position.set(lf.userData.x + 0.05 * Math.sin(u * 7 + k) * w, topY + 0.012 + 0.002 * k + 0.55 * w * w, lf.userData.z - 0.22 * w);
      lf.rotation.set(0.9 * Math.sin(u * 9 + k) * w, lf.userData.ry + 1.5 * w, 0.6 * Math.cos(u * 8) * w);
    }

    // vapore (pizza calda) e sbuffo di farina che lascia il cerchio sul tagliere
    const [st0, st1] = A.steam || [23.2, 27.6];
    for (const s of steam) {
      const k = s.userData.k, life = 1.6, ph = ((t - st0 + k * life / steam.length) % life) / life;
      const on = t > st0 && t < st1;
      s.visible = on;
      const ang = hash(k, 1, 4) * TAU, r = 0.03 + 0.08 * hash(k, 2, 4);
      s.position.set(Math.cos(ang) * r + 0.02 * Math.sin(ph * 6 + k), topY + 0.03 + 0.25 * ph, Math.sin(ang) * r - 0.12 * ph);
      const sz = 0.025 + 0.04 * ph; s.scale.set(sz, sz, 1);
      s.userData.u.value = (ph < 0.2 ? ph / 0.2 : 1 - (ph - 0.2) / 0.8) * 0.6;
    }
    const [pf0, pf1] = A.flour_puff || [27.55, 29.2];
    for (const s of puffs) {
      const k = s.userData.k, u = seg(t, pf0 + 0.02 * k, pf1);
      s.visible = t > pf0 + 0.02 * k && t < pf1;
      const ang = hash(k, 1, 6) * TAU + k * 0.5, grow = 1 - Math.pow(1 - clamp01(u * 2.2), 3);
      const r = 0.04 + 0.12 * grow * (0.5 + 0.5 * hash(k, 2, 6));
      s.position.set(Math.cos(ang) * r, 0.04 + 0.05 * grow + 0.02 * k / 14, Math.sin(ang) * r);
      const sz = 0.06 + 0.09 * grow; s.scale.set(sz, sz, 1);
      s.userData.u.value = (u < 0.35 ? 0.8 : 0.8 * (1 - (u - 0.35) / 0.65)) * (0.75 + 0.25 * hash(k, 5, 6));
    }

    // ---- ancoraggi (posizione sullo schermo in pixel nativi)
    anchorState.center = t >= (dropAt.grana ?? 7) - 0.1 && t < c0; anchorState.pizza = pizzaOn; anchorState.pizzaEdge = pizzaOn;
  }

  return {
    scene, camera,
    post: Object.assign({ sat: 1.2, ditherBias: 0.55, fogMax: 0.0, dither: 1.0, edgeLap: 1.0, edgeK: 0.006, edgeC: 0.004 }, spec.post || {}),
    update,
    anchors() {
      const out = {};
      for (const [k, p] of Object.entries(anchorPts)) {
        vtmp.set(...p).project(camera);
        out[k] = [Math.round((vtmp.x + 1) / 2 * W), Math.round((1 - vtmp.y) / 2 * H), anchorState[k] ? 1 : 0];
      }
      const c = track(lastT); out.cam = [c.pitch, c.yaw, c.mm, c.dist];
      return out;
    },
  };
}

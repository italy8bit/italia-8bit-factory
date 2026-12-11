// PASTA (PROVA, 11/12/2026): le 5 paste del video "5 pastas, 5 pairings", i 5 piatti e gli oggetti di scena,
// tutto in codice (niente immagini). Le reference di Giulio (reference/pasta/) servono solo a studiare le forme.
// Le paste sono "monumento" sul piedistallo del modulo How It Works: ingrandite fino a circa 20-25 cm (unità = metri),
// come pandoro e panettone (world/lib/dolci.js, ramo upbeat-cerf), così stanno tutte a misura di schermo.
// Ogni costruttore restituisce un THREE.Group con userData:
//   setClear(x)  0 = solida .. 1 = trasparente (guscio a puntini Bayer fissi sullo schermo, guide azzurre accese)
//   setFade(x, inv)  dissolvenza a puntini tra due paste (inv = true: puntini complementari, per la pasta che entra)
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash, smooth, RAMPS } from './pixel.js';

export const RAMPE = {
  pasta:    ['#6a3c0c', '#94601a', '#bc8426', '#d8a234', '#ecbe46', '#f6d662', '#fceaa0'],   // semola cruda: giallo dorato
  pasta_in: ['#8a5c18', '#b08030', '#cc9e40', '#e2b850', '#f0cc66', '#f8e08a', '#fdf0b8'],   // interno (più chiaro e opaco)
  cotta:    ['#7a5418', '#a47a2c', '#c89c40', '#e0b852', '#eecc68', '#f8e08c', '#fdf0bc'],   // pasta cotta (più chiara)
  pesto:    ['#1a2a0c', '#2a4012', '#3a5618', '#4c6c20', '#62822c', '#7c9a3c', '#9cb458'],
  pomodoro: ['#3c0806', '#681008', '#961c0c', '#c02c12', '#de4a1c', '#f0702e', '#f8a054'],
  ragu:     ['#260a06', '#44140a', '#62200e', '#803014', '#9c4420', '#b45e30', '#c87c48'],
  carbo:    ['#7a5a14', '#a48224', '#c8a43a', '#e2c052', '#f0d46c', '#f8e490', '#fdf2c0'],   // crema d'uovo e pecorino
  formaggio:['#9a8a5a', '#bcae7a', '#d8cc98', '#ece2b4', '#f6eed0', '#fcf8e8'],
  basilico: ['#08200a', '#103612', '#1a4e1a', '#266a24', '#368630', '#4ea040'],
  piatto:   ['#4b4840', '#645f54', '#7e7766', '#98907c', '#b4ac96', '#ccc4ae'],                // crema, tono medio (come i dolci)
  pane:     ['#4a2208', '#74380e', '#9c5418', '#c07428', '#d8963c', '#eab85a'],
  mollica:  ['#b49a5a', '#ccb478', '#e0cc96', '#eedcb0', '#f8ecca'],
  olio:     ['#5a4a06', '#86700c', '#b09a16', '#d2bc24', '#e8d640', '#f6ea74'],
  metallo:  ['#3a3c48', '#585c6c', '#7a7e90', '#9ea2b2', '#c2c6d2', '#e2e6ee'],
  rosso:    ['#3a0608', '#640c10', '#901418', '#b82020', '#d83a2c', '#ee6048'],                // bottiglia generica (senza marchio)
  bianco:   ['#9aa2b0', '#b8c0cc', '#d2d8e2', '#e6eaf0', '#f4f6fa', '#ffffff'],
  pepe:     ['#0a0806', '#1a1410', '#2c241c'],
  guanciale:['#6a2420', '#94403a', '#bc6a5c', '#d89480', '#eebaa6', '#f8dccc'],
};
export const GUIDA = '#b8deef';                  // azzurro delle linee guida (come la moka e i dolci)
const addRamps = () => { for (const [k, v] of Object.entries(RAMPE)) RAMPS[k] = v; };
const TAU = Math.PI * 2;

// ------------------------------------------------------------------ texture a pixel (stesso disegno a ogni fotogramma)
function tex(size, fn, rep = [1, 1]) { const t = pixelTexture(size, fn); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t; }
let TCACHE = null;
export function textures() {
  if (TCACHE) return TCACHE;
  addRamps();
  const grain = (ramp, base, amp, s) => (x, y) => [ramp, base + amp * (smooth(x, y, 6, s) - 0.5) + 0.12 * (hash(x, y, s) - 0.5)];
  TCACHE = {
    pasta: tex(32, grain('pasta', 0.62, 0.3, 1)),
    rigata: tex(32, (x, y) => ['pasta', 0.66 - 0.32 * Math.pow(Math.abs(Math.sin((x / 32) * Math.PI * 4)), 6) + 0.18 * (smooth(x, y, 6, 2) - 0.5) + 0.1 * (hash(x, y, 2) - 0.5)]),
    rigataL: tex(32, (x, y) => ['pasta', 0.66 - 0.34 * Math.pow(Math.abs(Math.sin((y / 32) * Math.PI * 4)), 6) + 0.16 * (smooth(x, y, 6, 2) - 0.5) + 0.1 * (hash(x, y, 2) - 0.5)]),
    interno: tex(32, grain('pasta_in', 0.5, 0.3, 3)),
    cotta: tex(32, grain('cotta', 0.62, 0.3, 4)),
    pesto: tex(32, (x, y) => ['pesto', 0.55 + 0.4 * (smooth(x, y, 4, 5) - 0.5) + 0.25 * (hash(x, y, 5) - 0.5)]),
    pestata: tex(32, (x, y) => smooth(x, y, 2, 13) + 0.25 * (hash(x, y, 13) - 0.5) > 0.62 ? ['pesto', 0.6 + 0.4 * (hash(x, y, 14) - 0.5)] : ['cotta', 0.6 + 0.3 * (smooth(x, y, 6, 4) - 0.5)]),
    pomodoro: tex(32, (x, y) => ['pomodoro', 0.62 + 0.3 * (smooth(x, y, 5, 6) - 0.5) + 0.12 * (hash(x, y, 6) - 0.5)]),
    ragu: tex(32, (x, y) => ['ragu', 0.5 + 0.5 * (smooth(x, y, 3, 7) - 0.5) + 0.35 * (hash(x, y, 7) - 0.5)]),
    carbo: tex(32, grain('carbo', 0.6, 0.3, 8)),
    piatto: tex(32, (x, y) => ['piatto', 0.7 + 0.08 * (smooth(x, y, 8, 9) - 0.5)]),
    pane: tex(32, grain('pane', 0.55, 0.45, 10)),
    mollica: tex(32, (x, y) => ['mollica', 0.6 + 0.3 * (smooth(x, y, 3, 11) - 0.5) - (hash(x, y, 11) > 0.86 ? 0.4 : 0)]),
    basilico: tex(16, (x, y) => ['basilico', 0.6 + 0.3 * (smooth(x, y, 4, 12) - 0.5) + (Math.abs(x - 8) < 1 ? 0.25 : 0)]),
  };
  return TCACHE;
}
const flat = (ramp, k) => { addRamps(); const r = RAMPE[ramp]; return new THREE.Color(r[Math.round(k * (r.length - 1))]); };

// ------------------------------------------------------------------ materiali
// DISSOLVENZA 8-bit (come moka e dolci): uOp = quanto resta (1 pieno, 0 sparito), puntini Bayer 4x4 FISSI sullo schermo.
// uInv = 1: tiene i puntini complementari (così due paste si scambiano pixel per pixel, senza buchi né doppioni).
export function ditherMat(opts) {
  const m = new THREE.MeshLambertMaterial(opts);
  m.userData.op = { value: 1 }; m.userData.inv = { value: 0 };
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uOp = m.userData.op; sh.uniforms.uInv = m.userData.inv;
    sh.fragmentShader = 'uniform float uOp;\nuniform float uInv;\n' + sh.fragmentShader.replace('#include <dithering_fragment>', `#include <dithering_fragment>
      { int bx = int(mod(gl_FragCoord.x, 4.0)), by = int(mod(gl_FragCoord.y, 4.0));
        int bm[16] = int[16](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
        float b = (float(bm[by * 4 + bx]) + 0.5) / 16.0;
        if (uInv > 0.5) { if (b < 1.0 - uOp) discard; } else { if (b > uOp) discard; } }`);
  };
  return m;
}

// ------------------------------------------------------------------ superfici parametriche
// fn(u, v) -> [x, y, z], u e v in 0..1. Restituisce una BufferGeometry con normali e UV.
export function surf(fn, nu, nv, uvScale = [1, 1]) {
  const pos = [], uv = [], idx = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const u = i / nu, v = j / nv; pos.push(...fn(u, v)); uv.push(u * uvScale[0], v * uvScale[1]);
  }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
    const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1;
    idx.push(a, b, d, a, d, c);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
}
// linee guida: curve a u fisso (us) e a v fisso (vs)
function isoLines(fn, us, vs, n = 48) {
  const lines = [];
  for (const u of us) { const p = []; for (let k = 0; k <= n; k++) p.push(new THREE.Vector3(...fn(u, k / n))); lines.push(p); }
  for (const v of vs) { const p = []; for (let k = 0; k <= n; k++) p.push(new THREE.Vector3(...fn(k / n, v))); lines.push(p); }
  return lines;
}

// Una pasta = pezzi (mesh) col guscio dither + guide. "parts": [{geo, map, inner}], "lines": array di punti
function build(parts, lines, extra = []) {
  const g = new THREE.Group(), mats = [];
  for (const p of parts) {
    const m = ditherMat({ map: p.map, side: THREE.DoubleSide, color: p.color || 0xffffff });
    const mesh = new THREE.Mesh(p.geo, m); mesh.castShadow = mesh.receiveShadow = true;
    if (p.pos) mesh.position.set(...p.pos);
    if (p.rot) mesh.rotation.set(...p.rot);
    m.userData.mesh = mesh; g.add(mesh); mats.push({ m, inner: !!p.inner });
  }
  for (const e of extra) g.add(e);
  const guides = new THREE.Group(); guides.visible = false; g.add(guides);
  const lm = new THREE.LineBasicMaterial({ color: new THREE.Color(GUIDA), transparent: true });
  for (const p of lines) guides.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(p), lm));
  let clear = 0, fade = 1, inv = false;
  const apply = () => {
    for (const { m, inner } of mats) {
      // trasparente: il guscio resta al 15% (si vede la forma interna); l'interno resta di più
      const c = inner ? 1 - 0.55 * clear : 1 - 0.85 * clear;
      m.userData.op.value = c * fade; m.userData.inv.value = inv ? 1 : 0;
      if (m.userData.mesh) m.userData.mesh.castShadow = fade >= 0.5;     // la pasta che sparisce non fa più ombra
    }
    guides.visible = clear > 0.35 && fade > 0.5;
    lm.opacity = 1;
  };
  g.userData.setClear = (x) => { clear = x; apply(); };
  g.userData.setFade = (x, i = false) => { fade = x; inv = i; apply(); };
  g.userData.mats = mats;
  apply();
  return g;
}

// ------------------------------------------------------------------ 1. PENNE RIGATE
// tubo con i due tagli obliqui PARALLELI (a 45 gradi), righe in lunghezza; lunga 24 cm "monumento" (vera: circa 5 cm)
export const PENNE = { L: 0.24, R: 0.034, RI: 0.026, K: 0.95 };
export function penne(T, s = 1) {
  T = T || textures();
  const { L, R, RI, K } = PENNE;
  // u = lungo il tubo (0..1), v = attorno (0..1). Il taglio sposta gli estremi di K * y (taglio obliquo)
  const tube = (r, ridge) => (u, v) => {
    const a = v * TAU, rr = r * (1 + ridge * Math.pow(Math.abs(Math.cos(a * 11)), 3));
    const y = rr * Math.cos(a), z = rr * Math.sin(a);
    const x = -L / 2 + u * L + K * y;
    return [x * s, y * s, z * s];
  };
  const out = tube(R, 0.035), inn = tube(RI, 0);
  const rim = (end) => (u, v) => { const a = v * TAU, r = RI + (R - RI) * u, y = r * Math.cos(a), z = r * Math.sin(a); return [(end * L / 2 + K * y) * s, y * s, z * s]; };
  const parts = [
    { geo: surf(out, 24, 66, [3, 5]), map: T.rigataL },
    { geo: surf(inn, 12, 40), map: T.interno, inner: true },
    { geo: surf(rim(-1), 1, 66), map: T.interno },
    { geo: surf(rim(1), 1, 66), map: T.interno },
  ];
  const lines = [...isoLines(out, [0.02, 0.98], [0, 0.25, 0.5, 0.75]), ...isoLines(inn, [0.03, 0.97], [])];
  const g = build(parts, lines);
  g.userData.size = 0.30 * s;
  return g;
}

// ------------------------------------------------------------------ 2. FARFALLE
// sfoglia rettangolare pizzicata al centro, bordi corti a zig-zag, ali che si alzano, pieghe al centro
export const FARF = { W: 0.26, H: 0.19 };
export function farfalle(T, s = 1) {
  T = T || textures();
  const { W, H } = FARF;
  const zig = (v) => { const k = v * 7; const f = k - Math.floor(k); return 0.5 - Math.abs(f - 0.5); };   // 7 denti
  const fn = (u, v) => {
    const uu = u * 2 - 1, vv = v * 2 - 1, au = Math.abs(uu);
    const pinch = 0.34 + 0.66 * Math.pow(au, 0.75);                       // al centro l'altezza si stringe
    let x = uu * W / 2 + Math.sign(uu) * Math.pow(au, 8) * zig(v) * 0.045;
    const y = vv * H / 2 * pinch;
    let z = 0.035 * uu * uu * (1 - 0.4 * vv * vv)                         // le ali si alzano verso chi guarda
          + 0.018 * Math.sin(vv * Math.PI * 2.5) * Math.exp(-uu * uu / 0.03)   // pieghe del nodo
          + 0.012 * Math.exp(-uu * uu / 0.01);                            // nodo più spesso
    return [x * s, y * s, z * s];
  };
  const back = (u, v) => { const p = fn(u, v); return [p[0], p[1], p[2] - 0.006 * s]; };
  const parts = [{ geo: surf(fn, 64, 40), map: T.pasta }, { geo: surf(back, 64, 40), map: T.interno, inner: true }];
  const lines = isoLines(fn, [0.0, 0.25, 0.5, 0.75, 1.0], [0.02, 0.98], 64);
  const g = build(parts, lines);
  g.userData.size = 0.30 * s;
  return g;
}

// ------------------------------------------------------------------ 3. SPAGHETTI (mazzo legato con lo spago)
export const SPAG = { L: 0.34, N: 70, r: 0.0022, R: 0.05, Rm: 0.022 };
export function spaghetti(T, s = 1) {
  T = T || textures();
  const { L, N, r, R, Rm } = SPAG;
  const parts = [], lines = [];
  for (let i = 0; i < N; i++) {
    const a = hash(i, 1, 21) * TAU, rad = Math.sqrt(hash(i, 2, 21)), b = a + (hash(i, 3, 21) - 0.5) * 0.7;
    const top = new THREE.Vector3(Math.cos(a) * R * rad, L / 2 + (hash(i, 4, 21) - 0.5) * 0.012, Math.sin(a) * R * rad);
    const mid = new THREE.Vector3(Math.cos(a) * Rm * rad, 0, Math.sin(a) * Rm * rad);
    const bot = new THREE.Vector3(Math.cos(b) * R * 0.9 * rad, -L / 2, Math.sin(b) * R * 0.9 * rad);
    const curve = new THREE.QuadraticBezierCurve3(top, mid.clone().multiplyScalar(0.6), bot);
    const geo = new THREE.TubeGeometry(curve, 10, r, 4, false); geo.scale(s, s, s);
    parts.push({ geo, map: T.pasta });
    if (i % 9 === 0) lines.push(curve.getPoints(12).map(p => p.multiplyScalar(s)));
  }
  const spago = new THREE.Mesh(new THREE.TorusGeometry(Rm * 0.62 * s + 0.003 * s, 0.003 * s, 4, 32), new THREE.MeshLambertMaterial({ color: flat('formaggio', 0.6) }));
  spago.rotation.x = Math.PI / 2;
  const g = build(parts, lines, [spago]);
  g.userData.spago = spago;
  g.userData.size = 0.34 * s;
  return g;
}

// ------------------------------------------------------------------ 4. CONCHIGLIE RIGATE
// guscio a "barchetta": ellissoide aperto su un lato, labbra arrotolate verso dentro, righe sul dorso
export const CONC = { A: 0.12, B: 0.075, C: 0.08 };
export function conchiglie(T, s = 1) {
  T = T || textures();
  const { A, B, C } = CONC;
  // u = lungo la conchiglia (0..1), v = attorno al dorso (0..1, l'apertura è in alto)
  const fn = (inner) => (u, v) => {
    const th = 0.08 * Math.PI + u * 0.84 * Math.PI, ph = -0.74 * Math.PI + v * 1.48 * Math.PI;   // apertura a fessura larga (circa 45 gradi)
    const curl = 1 - 0.26 * Math.pow(Math.abs(v * 2 - 1), 3) * Math.sin(th);           // le labbra si chiudono verso dentro
    const ridge = inner ? 0 : 0.03 * Math.pow(Math.abs(Math.cos(u * Math.PI * 13)), 4);
    const k = (inner ? 0.93 : 1) * (1 + ridge);
    const st = Math.sin(th);
    const x = A * Math.cos(th) * k * (1 + 0.12 * Math.cos(ph));           // una punta più tonda dell'altra
    const y = -B * st * Math.cos(ph) * curl * k;
    const z = C * st * Math.sin(ph) * curl * k;
    return [x * s, (y + B * 0.75) * s, z * s];
  };
  const parts = [{ geo: surf(fn(false), 56, 48, [1, 1]), map: T.rigata }, { geo: surf(fn(true), 40, 40), map: T.interno, inner: true }];
  const lines = isoLines(fn(false), [0.05, 0.5, 0.95], [0.0, 0.5, 1.0], 48);
  const g = build(parts, lines);
  g.userData.size = 0.26 * s;
  return g;
}

// ------------------------------------------------------------------ 5. FUSILLI
// 3 lame avvolte a elica attorno all'asse (orizzontale), punte che si stringono
export const FUS = { L: 0.27, R: 0.044, RC: 0.012, TURNS: 2.2, TH: 0.7 };
export function fusilli(T, s = 1) {
  T = T || textures();
  const { L, R, RC, TURNS, TH } = FUS;
  const parts = [], lines = [];
  for (let k = 0; k < 3; k++) {
    // u = lungo l'asse; v = giro attorno alla sezione "a lente" della lama (dal nucleo al bordo e ritorno): lama con spessore
    const fn = (u, v) => {
      const x = -L / 2 + u * L, end = Math.min(1, 6 * Math.min(u, 1 - u) + 0.35);       // le punte si stringono
      const sv = v * TAU, w = (1 - Math.cos(sv)) / 2;                                  // 0 nucleo .. 1 bordo
      const r = (RC + (R - RC) * w) * end;
      const a = k * TAU / 3 + u * TURNS * TAU + TH * Math.sin(sv) * (1 - 0.55 * w) + 0.35 * w * w;
      return [x * s, r * Math.cos(a) * s, r * Math.sin(a) * s];
    };
    parts.push({ geo: surf(fn, 160, 16), map: T.pasta });
    lines.push(...isoLines(fn, [], [0.5], 160));
  }
  const g = build(parts, lines);
  g.userData.size = 0.30 * s;
  return g;
}

export const PASTE = { penne, farfalle, spaghetti, conchiglie, fusilli };

// ------------------------------------------------------------------ piatti
export function piatto(T, r = 0.16, fondo = false) {
  T = T || textures();
  const g = new THREE.Group();
  const prof = fondo
    ? [[0, 0], [r * 0.55, 0], [r * 0.62, 0.012], [r * 0.8, 0.05], [r, 0.062], [r * 1.02, 0.066], [r * 0.98, 0.068]]
    : [[0, 0], [r * 0.6, 0], [r * 0.66, 0.006], [r * 0.72, 0.012], [r, 0.022], [r * 1.02, 0.026], [r * 0.98, 0.027]];
  const geo = new THREE.LatheGeometry(prof.map(([a, b]) => new THREE.Vector2(a, b)), 64);
  const m = new THREE.Mesh(geo, ditherMat({ color: flat('piatto', 0.8), side: THREE.DoubleSide })); m.castShadow = m.receiveShadow = true;
  g.add(m); g.userData.mats = [{ m, inner: false }];
  g.userData.base = fondo ? 0.014 : 0.006;
  return g;
}

// pasta "cotta" e condita: stessa forma, materiale diverso (map) e scala piccola, posizioni fisse (hash)
function tinta(obj, map) {
  obj.traverse(o => { if (o.isMesh && o.material.map) { o.material.map = map; o.material.needsUpdate = true; } });
  return obj;
}
function mucchio(make, n, map, { r = 0.1, h = 0.05, s = 0.3, seed = 1, flat = false } = {}) {
  const g = new THREE.Group();
  for (let i = 0; i < n; i++) {
    const p = tinta(make(null, s), map);
    const a = hash(i, 1, seed) * TAU, d = Math.sqrt(hash(i, 2, seed)) * r;
    p.position.set(Math.cos(a) * d, 0.012 + h * (1 - d / r) * (0.5 + 0.5 * hash(i, 3, seed)), Math.sin(a) * d);
    if (flat) { const w = new THREE.Group(); w.add(p); p.rotation.x = -Math.PI / 2 + (hash(i, 4, seed) - 0.5) * 0.9; w.position.copy(p.position); p.position.set(0, 0, 0);
      w.rotation.y = hash(i, 5, seed) * TAU; g.add(w); continue; }
    p.rotation.set((hash(i, 4, seed) - 0.5) * 1.6, hash(i, 5, seed) * TAU, (hash(i, 6, seed) - 0.5) * 1.6);
    g.add(p);
  }
  return g;
}
function briciole(n, ramp, { r = 0.1, y = 0.05, size = 0.006, seed = 3, spread = 0.03 } = {}) {
  const g = new THREE.Group(), geo = new THREE.BoxGeometry(size, size, size);
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: flat(ramp, 0.4 + 0.6 * hash(i, 9, seed)) }));
    const a = hash(i, 1, seed) * TAU, d = Math.sqrt(hash(i, 2, seed)) * r;
    m.position.set(Math.cos(a) * d, y + (hash(i, 3, seed) - 0.3) * spread, Math.sin(a) * d);
    m.rotation.set(hash(i, 4, seed) * 3, hash(i, 5, seed) * 3, 0); g.add(m);
  }
  return g;
}
export function fogliaBasilico(T, l = 0.06) {
  T = T || textures();
  const fn = (u, v) => { const x = (u - 0.5) * l, w = Math.sin(Math.PI * u) * Math.pow(1 - u, 0.3) * l * 0.32, y = (v * 2 - 1) * w; return [x, 0.004 * Math.cos((v * 2 - 1) * 1.5) + 0.006 * Math.sin(Math.PI * u), y]; };
  const m = new THREE.Mesh(surf(fn, 12, 6), new THREE.MeshLambertMaterial({ map: T.basilico, side: THREE.DoubleSide }));
  m.castShadow = true; return m;
}
// sugo: una "pozza" bassa e bitorzoluta
function sugo(map, r, h, seed) {
  const fn = (u, v) => { const a = v * TAU, rr = r * u * (1 + 0.08 * (smooth(Math.cos(a) * 8 + 9, Math.sin(a) * 8 + 9, 2, seed) - 0.5));
    return [rr * Math.cos(a), h * (1 - u * u) + 0.004 * (hash(Math.round(u * 9), Math.round(v * 40), seed) - 0.5), rr * Math.sin(a)]; };
  const m = new THREE.Mesh(surf(fn, 10, 48), new THREE.MeshLambertMaterial({ map })); m.receiveShadow = true; return m;
}

// I 5 PIATTI FINITI. Ogni piatto: group con userData.layers = {pasta, condimento, extra} per l'animazione (show 0..1)
export function piattoFinito(T, which) {
  T = T || textures();
  const g = new THREE.Group(), L = {};
  const add = (k, o) => { L[k] = o; g.add(o); return o; };
  if (which === 'penne') {                   // penne, olio e Parmigiano
    const p = add('piatto', piatto(T, 0.16));
    add('pasta', mucchio(penne, 16, T.cotta, { r: 0.09, h: 0.04, s: 0.26, seed: 31 }));
    const olio = add('condimento', sugo(T.cotta, 0.1, 0.012, 32)); olio.material = new THREE.MeshLambertMaterial({ color: flat('olio', 0.7), transparent: true, opacity: 0.0 }); olio.visible = false;
    add('extra', briciole(60, 'formaggio', { r: 0.07, y: 0.035, size: 0.003, seed: 33, spread: 0.012 }));
  }
  if (which === 'farfalle') {                // farfalle al pesto, foglia di basilico
    add('piatto', piatto(T, 0.15, true));
    add('pasta', mucchio(farfalle, 14, T.pestata, { r: 0.085, h: 0.035, s: 0.32, seed: 41, flat: true }));
    add('condimento', sugo(T.pesto, 0.07, 0.012, 42)).position.y = 0.014;
    const e = add('extra', new THREE.Group());
    const f1 = fogliaBasilico(T, 0.07); f1.position.set(0.04, 0.075, -0.02); f1.rotation.set(-0.2, 0.6, 0.1); e.add(f1);
    const f2 = fogliaBasilico(T, 0.055); f2.position.set(0.065, 0.07, 0.0); f2.rotation.set(0.1, -0.5, 0.2); e.add(f2);
  }
  if (which === 'spaghetti') {               // nido di spaghetti alla carbonara: crema d'uovo, guanciale, pepe, pecorino
    add('piatto', piatto(T, 0.16));
    const nido = add('pasta', new THREE.Group());
    for (let k = 0; k < 14; k++) {
      const pts = [];
      for (let i = 0; i <= 80; i++) { const t = i / 80, a = t * TAU * 2.2 + k * 0.45, rr = 0.025 + 0.06 * Math.sin(Math.PI * (0.15 + 0.85 * t)) * (0.7 + 0.3 * hash(k, 1, 51));
        pts.push(new THREE.Vector3(Math.cos(a) * rr, 0.012 + 0.035 * Math.sin(Math.PI * t) * (0.6 + 0.4 * hash(k, 2, 51)) + 0.004 * k / 14, Math.sin(a) * rr)); }
      const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 160, 0.0035, 4, false), ditherMat({ map: T.carbo }));
      m.castShadow = true; nido.add(m);
    }
    const e = add('extra', new THREE.Group());
    e.add(briciole(16, 'guanciale', { r: 0.06, y: 0.045, size: 0.007, seed: 52, spread: 0.02 }));
    e.add(briciole(60, 'pepe', { r: 0.07, y: 0.055, size: 0.003, seed: 53, spread: 0.02 }));
    e.add(briciole(40, 'formaggio', { r: 0.06, y: 0.05, size: 0.003, seed: 54, spread: 0.02 }));
    add('condimento', new THREE.Group());
  }
  if (which === 'conchiglie') {              // conchiglie col ragù dentro (ogni conchiglia è una ciotolina)
    add('piatto', piatto(T, 0.15, true));
    const pasta = add('pasta', new THREE.Group()), cond = add('condimento', new THREE.Group());
    for (let i = 0; i < 9; i++) {
      const c = tinta(conchiglie(null, 0.32), T.cotta);
      const a = hash(i, 1, 61) * TAU, d = Math.sqrt(hash(i, 2, 61)) * 0.075;
      const holder = new THREE.Group(); holder.position.set(Math.cos(a) * d, 0.016 + 0.02 * (1 - d / 0.075), Math.sin(a) * d);
      holder.rotation.set((hash(i, 4, 61) - 0.5) * 0.5, hash(i, 5, 61) * TAU, (hash(i, 6, 61) - 0.5) * 0.5);
      holder.add(c); pasta.add(holder);
      const fill = new THREE.Mesh(new THREE.SphereGeometry(0.022, 10, 6, 0, TAU, 0, Math.PI / 2), new THREE.MeshLambertMaterial({ map: T.ragu }));
      fill.scale.set(1.5, 0.45, 1.1); fill.position.set(holder.position.x, holder.position.y + 0.012, holder.position.z); fill.rotation.y = holder.rotation.y;
      cond.add(fill);
    }
    const r = sugo(T.ragu, 0.09, 0.012, 62); r.position.y = 0.012; cond.add(r);
    add('extra', new THREE.Group());
  }
  if (which === 'fusilli') {                 // fusilli al pomodoro e basilico
    add('piatto', piatto(T, 0.16));
    add('pasta', mucchio(fusilli, 12, T.pomodoro, { r: 0.085, h: 0.04, s: 0.28, seed: 71 }));
    add('condimento', sugo(T.pomodoro, 0.095, 0.016, 72)).position.y = 0.006;
    const e = add('extra', new THREE.Group());
    for (let i = 0; i < 3; i++) { const f = fogliaBasilico(T, 0.06); f.position.set(-0.01 + 0.03 * i, 0.07 + 0.004 * i, -0.02 + 0.015 * i); f.rotation.set(-0.15, 0.4 + i * 1.7, 0.1); e.add(f); }
  }
  g.userData.layers = L;
  return g;
}

// ------------------------------------------------------------------ oggetti di scena (generici, senza marchi né scritte)
const lathe = (prof, map, seg = 32) => { const m = new THREE.Mesh(new THREE.LatheGeometry(prof.map(([a, b]) => new THREE.Vector2(a, b)), seg), new THREE.MeshLambertMaterial(map)); m.castShadow = true; return m; };
export function oggetto(T, what) {
  T = T || textures();
  const g = new THREE.Group();
  if (what === 'pomodoro') {                 // pomodoro maturo con picciolo verde
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.05, 20, 14), new THREE.MeshLambertMaterial({ map: T.pomodoro }));
    m.scale.set(1, 0.86, 1); m.position.y = 0.043; m.castShadow = true; g.add(m);
    for (let i = 0; i < 5; i++) { const f = fogliaBasilico(T, 0.03); f.position.set(Math.cos(i * 1.26) * 0.012, 0.085, Math.sin(i * 1.26) * 0.012); f.rotation.y = -i * 1.26; g.add(f); }
  }
  if (what === 'bottiglia') {                // bottiglia rossa da spremere, GENERICA: niente etichetta, niente marchio
    g.add(lathe([[0, 0], [0.032, 0], [0.036, 0.01], [0.036, 0.1], [0.03, 0.125], [0.014, 0.14], [0.012, 0.16], [0, 0.17]], { color: flat('rosso', 0.6) }));
    const tappo = lathe([[0, 0.15], [0.013, 0.15], [0.013, 0.168], [0.005, 0.178], [0, 0.18]], { color: flat('bianco', 0.6) }); g.add(tappo);
  }
  if (what === 'brocca') {                   // brocchetta bianca della panna, generica
    g.add(lathe([[0, 0], [0.03, 0], [0.034, 0.01], [0.03, 0.05], [0.026, 0.07], [0.03, 0.085], [0.028, 0.088]], { color: flat('bianco', 0.7), side: THREE.DoubleSide }));
    const manico = new THREE.Mesh(new THREE.TorusGeometry(0.018, 0.004, 4, 16, Math.PI), new THREE.MeshLambertMaterial({ color: flat('bianco', 0.6) }));
    manico.position.set(-0.034, 0.045, 0); manico.rotation.z = Math.PI / 2; g.add(manico);
    const panna = new THREE.Mesh(new THREE.CircleGeometry(0.026, 16), new THREE.MeshLambertMaterial({ color: flat('bianco', 0.95) }));
    panna.rotation.x = -Math.PI / 2; panna.position.y = 0.078; g.add(panna);
  }
  if (what === 'pane') {                     // pezzo di pane (crosta + mollica), generico
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 10, 0, TAU, 0, Math.PI / 2), new THREE.MeshLambertMaterial({ map: T.pane }));
    m.scale.set(1.3, 0.8, 0.8); m.castShadow = true; g.add(m);
    const c = new THREE.Mesh(new THREE.CircleGeometry(0.05, 16, 0, Math.PI), new THREE.MeshLambertMaterial({ map: T.mollica, side: THREE.DoubleSide }));
    c.scale.set(0.8, 0.8, 1); c.position.x = 0.0; c.rotation.y = Math.PI / 2; c.position.x = 0.064; g.add(c);
  }
  if (what === 'forchetta') {                // forchetta: manico + 4 rebbi
    const mm = new THREE.MeshLambertMaterial({ color: flat('metallo', 0.75) });
    const man = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.004, 0.13), mm); man.position.z = 0.08; g.add(man);
    const testa = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.004, 0.03), mm); g.add(testa);
    for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.004, 0.05), mm); r.position.set(-0.0115 + i * 0.0077, 0, -0.038); g.add(r); }
  }
  if (what === 'cucchiaio') {                // cucchiaio del pesto (pieno di pesto)
    const mm = new THREE.MeshLambertMaterial({ color: flat('metallo', 0.75), side: THREE.DoubleSide });
    const c = new THREE.Mesh(new THREE.SphereGeometry(0.022, 12, 6, 0, TAU, Math.PI / 2, Math.PI / 2), mm); c.scale.set(1, 0.4, 1.4); g.add(c);
    const p = new THREE.Mesh(new THREE.SphereGeometry(0.02, 12, 6, 0, TAU, 0, Math.PI / 2), new THREE.MeshLambertMaterial({ map: textures().pesto })); p.scale.set(1, 0.35, 1.3); g.add(p);
    const man = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.004, 0.11), mm); man.position.set(0, 0.012, 0.08); man.rotation.x = -0.25; g.add(man);
  }
  if (what === 'olio') {                     // filo d'olio dorato che scende (cilindro sottile + goccia)
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.0012, 0.0012, 0.12, 6), new THREE.MeshBasicMaterial({ color: flat('olio', 0.8) }));
    m.position.y = 0.06; g.add(m);
  }
  if (what === 'parmigiano') {               // spicchio di formaggio generico (senza crosta marchiata)
    const geo = new THREE.CylinderGeometry(0.06, 0.06, 0.04, 3, 1, false, 0, Math.PI / 3);
    const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: flat('formaggio', 0.7) })); m.position.y = 0.02; m.castShadow = true; g.add(m);
  }
  return g;
}

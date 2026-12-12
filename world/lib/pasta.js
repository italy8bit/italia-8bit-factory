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
  pesto:    ['#2a3a10', '#3e5416', '#56701e', '#6e8a2a', '#88a23a', '#a2b850', '#bccc70'],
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
// LOOK "POP" (PROVA, 12/12/2026, Giulio: "giallo più acceso e chiaro, come la scatola"): semola gialla luminosa,
// niente marroni bruciati nelle ombre (le ombre restano oro). Da chiamare prima di textures().
export function usaPop(griglia = false) {
  Object.assign(RAMPE, {
    pasta:    ['#c88e22', '#dca630', '#ecbc3c', '#f6cf4e', '#fbdd68', '#fee98c', '#fff4c0'],
    pasta_in: ['#d29a2c', '#e2b03e', '#efc452', '#f7d468', '#fbe084', '#feeba6', '#fff6d0'],
    cotta:    ['#c8901e', '#dca82c', '#ecbe3e', '#f6d052', '#fbdc6c', '#fee68e', '#fff2be'],
    carbo:    ['#cc9418', '#e0ac24', '#eec236', '#f8d24c', '#fcde66', '#ffea8c', '#fff4ba'],
    piatto:   ['#7e8496', '#989eb0', '#b2b8c8', '#c8cedc', '#dce0ea', '#eceff5'],
  });
  if (griglia)                                    // 12/12 (2): piatti meno illuminati, circa +10% di contrasto
    RAMPE.piatto = ['#6a7086', '#868ca2', '#a2a8bc', '#bcc2d2', '#d2d6e2', '#e4e7ef'];
  TCACHE = null;
}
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
    cremosa: tex(32, (x, y) => smooth(x, y, 3, 15) + 0.2 * (hash(x, y, 15) - 0.5) > 0.55 ? ['carbo', 0.85 + 0.15 * (hash(x, y, 16) - 0.5)] : ['cotta', 0.72 + 0.25 * (smooth(x, y, 5, 4) - 0.5)]),
    crema: tex(32, (x, y) => ['carbo', 0.78 + 0.18 * (smooth(x, y, 4, 17) - 0.5) + 0.1 * (hash(x, y, 17) - 0.5)]),
    pomodorata: tex(32, (x, y) => smooth(x, y, 3, 18) + 0.25 * (hash(x, y, 18) - 0.5) > 0.32 ? ['pomodoro', 0.66 + 0.3 * (smooth(x, y, 4, 19) - 0.5)] : ['cotta', 0.55]),
    ragutata: tex(32, (x, y) => smooth(x, y, 3, 20) + 0.25 * (hash(x, y, 20) - 0.5) > 0.3 ? (hash(x, y, 21) > 0.7 ? ['ragu', 0.3] : ['pomodoro', 0.55 + 0.3 * (smooth(x, y, 4, 22) - 0.5)]) : ['cotta', 0.6]),
    taglio: tex(16, (x, y) => { const r = Math.hypot(x - 7.5, y - 7.5); return r < 2 ? ['pomodoro', 0.9] : (r < 5 && hash(x, y, 23) > 0.6 ? ['formaggio', 0.8] : ['pomodoro', r > 6.5 ? 0.45 : 0.78]); }),
    rigataL: tex(32, (x, y) => ['pasta', 0.66 - 0.34 * Math.pow(Math.abs(Math.sin((y / 32) * Math.PI * 4)), 6) + 0.16 * (smooth(x, y, 6, 2) - 0.5) + 0.1 * (hash(x, y, 2) - 0.5)]),
    interno: tex(32, grain('pasta_in', 0.5, 0.3, 3)),
    cotta: tex(32, grain('cotta', 0.62, 0.3, 4)),
    pesto: tex(32, (x, y) => ['pesto', 0.55 + 0.4 * (smooth(x, y, 4, 5) - 0.5) + 0.25 * (hash(x, y, 5) - 0.5)]),
    pestata: tex(32, (x, y) => smooth(x, y, 2, 13) + 0.3 * (hash(x, y, 13) - 0.5) > 0.3 ? ['pesto', 0.6 + 0.4 * (hash(x, y, 14) - 0.5)] : ['cotta', 0.6 + 0.3 * (smooth(x, y, 6, 4) - 0.5)]),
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
      if (m.userData.mesh) m.userData.mesh.castShadow = c * fade >= 0.5; // la pasta che sparisce o trasparente non fa ombra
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
// sfoglia pizzicata al centro (nodo stretto), ali corte e tozze, bordi corti a denti morbidi; superficie liscia
// (v2, note di Giulio dell'11/12: più morbide, centro più stretto, ali più corte di 1/3)
export const FARF = { W: 0.19, H: 0.2 };
export function farfalle(T, s = 1) {
  T = T || textures();
  const { W, H } = FARF;
  const teeth = 6;
  const zig = (v) => { const k = v * teeth, f = k - Math.floor(k); return Math.pow(Math.sin(Math.PI * f), 1.5); };   // denti a punta morbida
  const fn = (u, v) => {
    const uu = u * 2 - 1, vv = v * 2 - 1, au = Math.abs(uu);
    const pinch = 0.2 + 0.8 * Math.pow(au, 0.6);                          // pancia stretta
    const x = uu * W / 2 + Math.sign(uu) * Math.pow(au, 10) * zig(v) * 0.03;
    const y = vv * H / 2 * pinch * (1 + 0.06 * au);
    const z = 0.04 * uu * uu * (1 - 0.5 * vv * vv)                        // le ali si alzano e si incurvano
            + 0.022 * Math.sin(vv * Math.PI * 1.5) * Math.exp(-uu * uu / 0.02)   // la piega del nodo
            + 0.016 * Math.exp(-uu * uu / 0.008)                          // nodo spesso
            - 0.012 * vv * vv * au;
    return [x * s, y * s, z * s];
  };
  const back = (u, v) => { const p = fn(u, v); return [p[0], p[1], p[2] - 0.007 * s]; };
  const parts = [{ geo: surf(fn, 96, 56), map: T.pasta }, { geo: surf(back, 72, 40), map: T.interno, inner: true }];
  const lines = isoLines(fn, [0.0, 0.25, 0.5, 0.75, 1.0], [0.02, 0.98], 64);
  const g = build(parts, lines);
  g.userData.size = 0.24 * s;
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
export const FUS = { L: 0.27, R: 0.046, RC: 0.01, TURNS: 2.6, TH: 1.0 };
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
      const a = k * TAU / 3 + u * TURNS * TAU + TH * Math.sin(sv) * Math.pow(1 - w, 0.5) * 0.6 + 0.12 * Math.sin(sv) + 0.45 * w * w;   // lama spessa, bordo tondo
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

// ------------------------------------------------------------------ PIATTI PIENI (v2, reference di Giulio)
// Ogni piatto è una "cupola" di pasta condita: un letto di sugo che riempie i vuoti, tanta pasta piccola (misura
// vera in proporzione al piatto: penne circa 5 cm su un piatto di 26 cm), condimenti sopra.
// Altezza della cupola alla distanza d dal centro:
const cupola = (d, R, Hc) => Hc * Math.pow(Math.max(0, 1 - (d / R) * (d / R)), 0.6) + fondo(d);
// fondo del piatto fondo (r 0,16): piano fino a 8,5 cm, poi la parete sale (niente pasta che buca la parete)
const fondo = (d) => Math.min(1, Math.max(0, (d - 0.085) / 0.043)) * 0.05;
function tinta(obj, map) {
  obj.traverse(o => { if (o.isMesh && o.material.map) { o.material.map = map; o.material.needsUpdate = true; } });
  return obj;
}
// la pasta piccola, sparsa nella cupola (più in alto = più visibile), posizioni fisse (hash)
function mucchio(make, n, map, { R = 0.11, Hc = 0.05, s = 0.2, seed = 1, flat = false, y0 = 0.012 } = {}) {
  const g = new THREE.Group();
  for (let i = 0; i < n; i++) {
    const p = tinta(make(null, s), map);
    const a = hash(i, 1, seed) * TAU, d = Math.sqrt(hash(i, 2, seed)) * R;
    const w = new THREE.Group(); w.add(p);
    w.position.set(Math.cos(a) * d, y0 + cupola(d, R * 1.05, Hc) * (0.55 + 0.45 * hash(i, 3, seed)), Math.sin(a) * d);
    if (flat) p.rotation.x = -Math.PI / 2 + (hash(i, 4, seed) - 0.5) * 1.4;
    else p.rotation.set((hash(i, 4, seed) - 0.5) * 1.4, 0, (hash(i, 6, seed) - 0.5) * 1.2);
    w.rotation.y = hash(i, 5, seed) * TAU;
    g.add(w);
  }
  return g;
}
// pezzetti sopra la cupola (formaggio grattugiato, macinato, pepe, pancetta)
function briciole(n, ramp, { R = 0.1, Hc = 0.05, size = 0.004, seed = 3, y0 = 0.014, lift = 0.004, box = [1, 1, 1] } = {}) {
  const g = new THREE.Group(), geo = new THREE.BoxGeometry(size * box[0], size * box[1], size * box[2]);
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: flat(ramp, 0.35 + 0.65 * hash(i, 9, seed)) }));
    const a = hash(i, 1, seed) * TAU, d = Math.sqrt(hash(i, 2, seed)) * R;
    m.position.set(Math.cos(a) * d, y0 + cupola(d, R * 1.1, Hc) + lift * hash(i, 3, seed), Math.sin(a) * d);
    m.rotation.set(hash(i, 4, seed) * 3, hash(i, 5, seed) * 3, hash(i, 6, seed) * 3); m.castShadow = true; g.add(m);
  }
  return g;
}
// letto di sugo a cupola, bitorzoluto
function sugo(map, R, Hc, seed, y0 = 0.008) {
  const fn = (u, v) => { const a = v * TAU, d = R * u * (1 + 0.06 * (smooth(Math.cos(a) * 6 + 9, Math.sin(a) * 6 + 9, 2, seed) - 0.5));
    return [d * Math.cos(a), y0 + cupola(d, R, Hc) * 0.8 + 0.003 * (hash(Math.round(u * 12), Math.round(v * 48), seed) - 0.5), d * Math.sin(a)]; };
  const m = new THREE.Mesh(surf(fn, 14, 64), ditherMat({ map, side: THREE.DoubleSide })); m.receiveShadow = true; return m;
}
export function fogliaBasilico(T, l = 0.06) {
  T = T || textures();
  const fn = (u, v) => { const x = (u - 0.5) * l, w = Math.sin(Math.PI * u) * Math.pow(1 - u, 0.3) * l * 0.36, y = (v * 2 - 1) * w;
    return [x, 0.004 * Math.cos((v * 2 - 1) * 1.6) + 0.007 * Math.sin(Math.PI * u), y]; };
  const m = new THREE.Mesh(surf(fn, 14, 8), new THREE.MeshLambertMaterial({ map: T.basilico, side: THREE.DoubleSide }));
  m.castShadow = true; return m;
}
// pomodorino tagliato a metà: mezza sfera rossa + faccia del taglio con i semi
function pomodorino(T, r = 0.014) {
  const g = new THREE.Group();
  const b = new THREE.Mesh(new THREE.SphereGeometry(r, 14, 8, 0, TAU, 0, Math.PI / 2), new THREE.MeshLambertMaterial({ map: T.pomodoro }));
  b.castShadow = true; g.add(b);
  const c = new THREE.Mesh(new THREE.CircleGeometry(r, 14), new THREE.MeshLambertMaterial({ map: T.taglio, side: THREE.DoubleSide }));
  c.rotation.x = -Math.PI / 2; g.add(c);
  g.rotation.x = Math.PI;                                                // la faccia del taglio verso l'alto
  return g;
}
// spaghetti aggrovigliati "come capelli": fili che vagano nella cupola (passi lisci, posizioni fisse)
function groviglio(map, n, { R = 0.11, Hc = 0.05, seed = 51, r = 0.0021 } = {}) {
  const g = new THREE.Group();
  for (let k = 0; k < n; k++) {
    const pts = []; let a = hash(k, 1, seed) * TAU, d = Math.sqrt(hash(k, 2, seed)) * R * 0.8, dir = hash(k, 3, seed) * TAU;
    let h = 0.3 + 0.7 * hash(k, 4, seed);
    for (let i = 0; i < 70; i++) {
      dir += (smooth(i * 3, k * 7, 4, seed) - 0.5) * 1.6;                 // curva morbida
      let x = Math.cos(a) * d + Math.cos(dir) * 0.009, z = Math.sin(a) * d + Math.sin(dir) * 0.009;
      d = Math.hypot(x, z); a = Math.atan2(z, x);
      if (d > R) { d = R * 0.96; dir += Math.PI * 0.8; }
      h = Math.min(1, Math.max(0.15, h + (smooth(i * 2, k * 5, 3, seed + 1) - 0.5) * 0.25));
      pts.push(new THREE.Vector3(Math.cos(a) * d, 0.01 + cupola(d, R * 1.05, Hc) * h + 0.002, Math.sin(a) * d));
    }
    const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 140, r, 4, false), ditherMat({ map }));
    m.castShadow = true; g.add(m);
  }
  return g;
}

// I 5 PIATTI FINITI. Ogni piatto: group con userData.layers = {piatto, pasta, condimento, extra} (show 0..1)
export function piattoFinito(T, which) {
  T = T || textures();
  const g = new THREE.Group(), L = {};
  const add = (k, o) => { L[k] = o; g.add(o); return o; };
  const R = 0.105, Hc = 0.055;
  if (which === 'penne') {                   // penne: olio e Parmigiano diventano una crema (come nella reference)
    add('piatto', piatto(T, 0.16, true));
    add('condimento', sugo(T.crema, R * 1.02, Hc * 0.9, 32, 0.014));
    add('pasta', mucchio(penne, 70, T.cremosa, { R, Hc, s: 0.18, seed: 31, y0: 0.016 }));
    add('extra', briciole(160, 'formaggio', { R: R * 0.9, Hc, size: 0.0022, seed: 33, y0: 0.022, lift: 0.006 }));
  }
  if (which === 'farfalle') {                // farfalle coperte di pesto, basilico sopra, qualche pomodorino
    add('piatto', piatto(T, 0.16, true));
    add('condimento', sugo(T.pesto, R * 1.02, Hc * 0.85, 42, 0.014));
    add('pasta', mucchio(farfalle, 64, T.pestata, { R, Hc, s: 0.19, seed: 41, flat: true, y0: 0.016 }));
    const e = add('extra', new THREE.Group());
    [[0.05, 0.03], [-0.06, 0.04], [0.02, -0.07], [-0.03, -0.03], [0.075, -0.035]].forEach(([x, z], i) => {
      const p = pomodorino(T); p.position.set(x, 0.018 + cupola(Math.hypot(x, z), R * 1.05, Hc) + 0.012, z); p.rotation.z = (hash(i, 1, 44) - 0.5) * 0.6; e.add(p); });
    const f1 = fogliaBasilico(T, 0.07); f1.position.set(-0.005, 0.024 + Hc + 0.008, 0.0); f1.rotation.set(-0.15, 0.7, 0.1); e.add(f1);
    const f2 = fogliaBasilico(T, 0.055); f2.position.set(0.02, 0.024 + Hc + 0.006, 0.012); f2.rotation.set(0.1, -0.6, 0.15); e.add(f2);
  }
  if (which === 'spaghetti') {               // spaghetti aggrovigliati e sugosi, pancetta sopra, formaggio grattugiato, pepe
    add('piatto', piatto(T, 0.16, true));
    add('condimento', sugo(T.carbo, R * 0.98, Hc * 0.7, 52, 0.014));
    add('pasta', groviglio(T.carbo, 44, { R, Hc }));
    const e = add('extra', new THREE.Group());
    e.add(briciole(26, 'guanciale', { R: R * 0.85, Hc, size: 0.007, seed: 53, y0: 0.02, box: [1, 0.8, 1.3] }));
    e.add(briciole(90, 'pepe', { R: R * 0.9, Hc, size: 0.0022, seed: 54, y0: 0.022 }));
    e.add(briciole(140, 'formaggio', { R: R * 0.9, Hc, size: 0.0022, seed: 55, y0: 0.022, lift: 0.004 }));
  }
  if (which === 'conchiglie') {              // conchiglie piccole coperte di sugo rosso col macinato
    add('piatto', piatto(T, 0.16, true));
    add('condimento', sugo(T.ragu, R * 1.02, Hc * 0.9, 62, 0.014));
    add('pasta', mucchio(conchiglie, 80, T.ragutata, { R, Hc, s: 0.15, seed: 61, y0: 0.016 }));
    const e = add('extra', new THREE.Group());
    e.add(briciole(220, 'ragu', { R: R * 0.95, Hc, size: 0.0045, seed: 63, y0: 0.02, lift: 0.006 }));
    const f = fogliaBasilico(T, 0.045); f.position.set(0.01, 0.026 + Hc + 0.006, -0.01); f.rotation.y = 0.4; e.add(f);
  }
  if (which === 'fusilli') {                 // fusilli piccoli, tanti, coperti di sugo rosso, basilico sopra
    add('piatto', piatto(T, 0.16, true));
    add('condimento', sugo(T.pomodoro, R * 1.02, Hc * 0.85, 72, 0.014));
    add('pasta', mucchio(fusilli, 80, T.pomodorata, { R, Hc, s: 0.16, seed: 71, y0: 0.016 }));
    const e = add('extra', new THREE.Group());
    [[0.0, 0.0, 0.065], [0.04, -0.03, 0.05], [-0.05, 0.03, 0.05], [0.03, 0.05, 0.045]].forEach(([x, z, l], i) => {
      const f = fogliaBasilico(T, l); f.position.set(x, 0.026 + cupola(Math.hypot(x, z), R * 1.05, Hc) + 0.006, z); f.rotation.set(-0.1, i * 1.7 + 0.3, 0.1); e.add(f); });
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

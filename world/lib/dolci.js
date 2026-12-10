// DOLCI DI NATALE (PROVA, 10/12/2026): pandoro e panettone in 3D procedurale, tutto in codice (niente immagini).
// Video "La guerra di Natale: pandoro vs panettone". Misure in METRI, come nella realtà (dolci da 1 kg):
//   pandoro   alto 24 cm, stella a 8 punte larga 20 cm alla base e 12 cm in cima, cima PIATTA con bordo tondo;
//   panettone 20 cm di diametro, alto 20,5 cm (12 cm di cilindro + cupola che sborda un poco), crosta dorata.
// Ingombro di tutti e due: 20 x 20 cm (indicazione di Giulio, 10/12, con le reference in reference/natale/).
// Ogni dolce si costruisce a PEZZI (fette): pandoro(h0, h1) = la parte tra due altezze (0..1), con i tagli chiusi
// dalla mollica; panettone(phi0, phiLen) = uno spicchio verticale (2*PI = intero), con le facce del taglio.
// Le texture sono a pixel (pixelTexture, rampe di colori proprie qui sotto, dithering Bayer 4x4 come tutto il progetto).
// Modalità "trasparente" (How It Works): il guscio sparisce a puntini Bayer fissi sullo schermo (come la moka),
// dentro si vede la mollica (e nel panettone uvetta e canditi); anelli guida azzurri disegnano la forma.
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash, smooth, RAMPS } from './pixel.js';

// ------------------------------------------------------------------ colori (rampe dal più scuro al più chiaro)
export const RAMPE = {
  pd_crosta:  ['#4e2208', '#7e4210', '#ac6618', '#d08c24', '#e8b23c', '#f6d466', '#fdeaa0'],   // crosta del pandoro: oro bruno
  pd_mollica: ['#9a7a2a', '#c4a038', '#e0c04c', '#f0d662', '#f8e680', '#fdf2aa', '#fffad4'],   // mollica: giallo burro
  pt_crosta:  ['#3a1a0a', '#62300f', '#8c4a18', '#b46a26', '#d08a34', '#e6ac4e', '#f4cc7a'],   // crosta del panettone: dorata
  pt_mollica: ['#a88a3c', '#c8aa50', '#e0c466', '#eed67e', '#f6e49a', '#fbf0bc', '#fff8dc'],   // mollica: giallo chiaro
  uvetta:     ['#140a06', '#2a160c', '#442414', '#603620', '#7e4c30'],                         // uvetta: marrone scuro
  arancia:    ['#6e2a04', '#a8480a', '#d66e12', '#ee9426', '#f8bc52'],                         // arancia candita
  cedro:      ['#0c2008', '#163610', '#22501a', '#326a26', '#4e8638'],                         // cedro candito: verde scuro
  carta:      ['#4a2810', '#6c401c', '#8e5a2a', '#ae783c', '#c89652', '#e0b470'],              // pirottino (carta da forno)
  zucchero:   ['#c8c0c8', '#e0dce2', '#f2eff0', '#fbfaf6', '#ffffff'],
  piatto:     ['#4b4840', '#645f54', '#7e7766', '#98907c', '#b4ac96'],                         // piatto crema (scelta di Giulio), tono medio: non brucia sotto la lampada
  busta:      ['#9ab0c4', '#c0d2de', '#dde8ee', '#f2f7fa', '#ffffff'],
};
export const GUIDA = '#b8deef';                 // azzurro delle linee guida (come la moka "How It Works")
const addRamps = () => { for (const [k, v] of Object.entries(RAMPE)) RAMPS[k] = v; };

// ------------------------------------------------------------------ forme
// PANDORO: raggio del profilo all'altezza h (0 base .. 1 inizio della punta) e stella a 8 punte
export const PD = { H: 0.18, CAP: 0.02, R0: 0.1, R1: 0.06, N: 8 };
const pdR = (h) => PD.R1 + (PD.R0 - PD.R1) * (1 - h) + 0.004 * Math.max(0, 0.15 - h) / 0.15;   // fianchi dritti, base appena svasata
const pdDepth = (h) => 0.26 * (1 - h) + 0.2 * h;                              // valli profonde fino in cima
export const pdStar = (th, h) => 1 - pdDepth(h) * Math.pow((1 - Math.cos(PD.N * th)) / 2, 1.6);   // creste tonde, valli strette
// h esteso: da 0 a 1 il tronco, da 1 a 1 + CAP/H il bordo tondo della cima piatta (quarto di cerchio di raggio CAP)
function pdPoint(th, hh) {
  if (hh <= 1) return [pdR(hh) * pdStar(th, hh), hh * PD.H];
  const a = Math.min(1, (hh - 1) / (PD.CAP / PD.H)) * Math.PI / 2;
  return [((pdR(1) - PD.CAP) + PD.CAP * Math.cos(a)) * pdStar(th, 1), PD.H + PD.CAP * Math.sin(a)];
}
export const PD_TOP = 1 + PD.CAP / PD.H;

// PANETTONE: profilo (raggio, altezza) del cilindro + cupola che sborda un poco sulla carta
export const PT = { R: 0.096, HC: 0.12, HD: 0.085, PAPER: 0.0, OV: 0.004 };
export function ptProfile(n = 28) {
  const pts = [[0.0001, 0], [PT.R - 0.004, 0], [PT.R, 0.006], [PT.R, PT.HC * 0.9], [PT.R + PT.OV * 0.7, PT.HC], [PT.R + PT.OV, PT.HC + 0.012]];
  for (let i = 1; i <= n; i++) {
    const a = (i / n) * Math.PI / 2;                                      // cupola alta e tonda fino in cima
    pts.push([Math.max(0.0001, (PT.R + PT.OV) * Math.pow(Math.cos(a), 0.8)), PT.HC + 0.012 + (PT.HD - 0.012) * Math.sin(a)]);
  }
  return pts;
}
export const PT_TOP = PT.HC + PT.HD;
// bozzi irregolari della cupola (spostano i vertici, stabili: niente rumore casuale nel tempo)
const ptBump = (th, y) => y > PT.HC ? 1 + 0.035 * (smooth(Math.cos(th) * 6 + 9, Math.sin(th) * 6 + 9, 3, 4) - 0.5) * Math.min(1, (y - PT.HC) / 0.02) : 1;

// ------------------------------------------------------------------ texture
function tex(size, fn, rep = [1, 1]) { const t = pixelTexture(size, fn); t.repeat.set(...rep); return t; }
export function textures() {
  addRamps();
  const T = {};
  // crosta del pandoro: u = giro (8 punte), v = altezza. Base più cotta, pori fini, creste più chiare
  T.pdCrosta = tex(64, (x, y) => {
    const u = x / 64, v = 1 - y / 64, valley = Math.pow((1 - Math.cos(PD.N * u * 2 * Math.PI)) / 2, 2);
    let k = 0.62 - 0.22 * Math.max(0, 0.18 - v) / 0.18 - 0.16 * valley + 0.08 * (smooth(x, y, 6, 3) - 0.5);
    if (hash(x, y, 11) > 0.9) k -= 0.12;                                   // pori
    if (hash(x, y, 12) > 0.95) k += 0.1;
    return ['pd_crosta', k];
  });
  // crosta con lo zucchero a velo: bianco sopra (punta e creste), sfuma a puntini verso il basso
  T.pdZucchero = tex(64, (x, y) => {
    const u = x / 64, v = 1 - y / 64, ridge = 1 - Math.pow((1 - Math.cos(PD.N * u * 2 * Math.PI)) / 2, 2);
    const cover = v * 1.2 + 0.25 * ridge - 0.35 + 0.25 * (smooth(x, y, 4, 7) - 0.5);
    if (cover > 0.5 || (cover > 0.2 && hash(x, y, 21) < (cover - 0.2) / 0.3)) return ['zucchero', 0.75 + 0.2 * hash(x, y, 22)];
    const valley = 1 - ridge;
    return ['pd_crosta', 0.62 - 0.16 * valley + 0.08 * (smooth(x, y, 6, 3) - 0.5) - (hash(x, y, 11) > 0.9 ? 0.12 : 0)];
  });
  // mollica del pandoro (vista dall'alto, coordinate -1..1): alveoli finissimi e uniformi, bordo di crosta sottile
  T.pdMollica = tex(64, (x, y) => {
    const px = (x + 0.5) / 32 - 1, py = (y + 0.5) / 32 - 1, th = Math.atan2(py, px), rr = Math.hypot(px, py) / pdStar(th, 0.4);
    if (rr > 0.94) return ['pd_crosta', 0.55];
    let k = 0.62 + 0.06 * (smooth(x, y, 8, 5) - 0.5);
    if (hash(x, y, 31) > 0.86) k -= 0.18;                                  // alveoli piccoli
    else if (hash(x, y, 32) > 0.9) k += 0.1;
    return ['pd_mollica', k];
  });
  // crosta del panettone (u = giro, v = altezza): fianchi dorati, cupola più cotta e screpolata, uvetta tonda in superficie
  T.ptCrosta = tex(64, (x, y) => {
    const v = 1 - y / 64, dome = v > PT.HC / PT_TOP;
    const gx = Math.floor(x / 6), gy = Math.floor(y / 5), cx = gx * 6 + 3, cy = gy * 5 + 2.5;      // uvetta su griglia sfalsata
    if (dome && hash(gx, gy, 44) < 0.3 && ((x - cx) ** 2 / 4.5 + (y - cy) ** 2 / 1.6) < 1)
      return ['uvetta', 0.35 + (x < cx && y < cy ? 0.35 : 0)];
    let k = dome ? 0.5 - 0.25 * (v - 0.6) + 0.14 * (smooth(x, y, 4, 2) - 0.5) : 0.68 + 0.06 * Math.sin(x * 1.3) * (hash(x, y >> 3, 45) - 0.3);
    if (dome && smooth(x, y, 3, 8) > 0.72) k -= 0.18;                       // screpolature
    if (!dome && v < 0.05) k -= 0.15;                                       // base più cotta
    if (hash(x, y, 43) > 0.92) k -= 0.08;
    return ['pt_crosta', k];
  }, [4, 1]);                                                               // 4 giri di texture attorno: uvetta tonda, non stirata
  // pirottino: carta da forno con pieghe verticali (niente scritte, niente marchi)
  T.carta = tex(32, (x, y) => ['carta', 0.5 + (x % 4 === 0 ? -0.22 : x % 4 === 1 ? 0.12 : 0) + 0.06 * (hash(x >> 2, y >> 3, 51) - 0.5) + (y < 2 ? 0.15 : 0)], [8, 1]);
  // taglio del panettone (s = raggio 0..1, h = altezza 0..1; un pixel in altezza vale circa 1,8 in larghezza):
  // mollica giallo chiaro con alveoli tondi, CANDITI GROSSI E TONDI (uvetta marrone, arancia, cedro verde scuro)
  // con la luce in alto a sinistra, crosta dorata sul bordo
  const IN = [];
  for (let gy = 0; gy < 12; gy++) for (let gx = 0; gx < 8; gx++) {
    const r = hash(gx, gy, 61); if (r > 0.62) continue;
    IN.push({ x: gx * 16 + 3 + hash(gx, gy, 62) * 10, y: gy * 11 + 2 + hash(gx, gy, 63) * 7, r: 4.2 + 2.2 * hash(gx, gy, 64),
              k: r < 0.3 ? 'uvetta' : r < 0.48 ? 'arancia' : 'cedro' });
  }
  T.ptMollica = tex(128, (x, y) => {
    const s = (x + 0.5) / 128, h = 1 - (y + 0.5) / 128;
    const yy = h * PT_TOP, edge = ptEdge(yy);
    if (s > edge) return ['pt_crosta', 0.3];
    if (s > edge - 0.035) return ['pt_crosta', yy > PT.HC ? 0.42 : 0.62];
    if (h < 0.02) return ['pt_crosta', 0.6];
    for (const c of IN) {
      const dx = (x - c.x) / c.r, dy = (y - c.y) / (c.r / 1.8), d = dx * dx + dy * dy;
      if (d < 1 && s < edge - 0.07) {
        const lit = -dx - dy > 0.4 ? 0.3 : -dx - dy < -0.9 ? -0.2 : 0;
        return [c.k, (c.k === 'uvetta' ? 0.35 : 0.55) + lit + (d > 0.75 ? -0.2 : 0)];
      }
    }
    let k = 0.64 + 0.06 * (smooth(x, y, 9, 6) - 0.5);
    const ax = x >> 3, ay = Math.floor(y / 5), hx = ax * 8 + 4 + 3 * (hash(ax, ay, 66) - 0.5), hy = ay * 5 + 2.5;
    const hd = ((x - hx) / (1.2 + 1.8 * hash(ax, ay, 67))) ** 2 + ((y - hy) / 1.4) ** 2;
    if (hash(ax, ay, 65) > 0.55 && hd < 1) k -= hd < 0.4 ? 0.3 : 0.16;     // alveoli tondi (più scuri dentro)
    return ['pt_mollica', k];
  });
  T.piatto = tex(16, () => ['piatto', 0.5]);                                   // tinta unita (niente puntini)
  T.busta = tex(16, (x, y) => ['busta', 0.75 + (x === 0 || x === 15 ? -0.3 : 0) + (y < 3 ? -0.15 : 0) + 0.1 * (hash(x, y, 72) - 0.5)]);
  T.zucchero = tex(16, (x, y) => ['zucchero', 0.8 + 0.15 * hash(x, y, 73)]);
  T.uvetta = tex(8, (x, y) => ['uvetta', 0.3 + 0.3 * hash(x, y, 74)]);
  T.arancia = tex(8, (x, y) => ['arancia', 0.5 + 0.3 * hash(x, y, 75)]);
  T.cedro = tex(8, (x, y) => ['cedro', 0.5 + 0.3 * hash(x, y, 76)]);
  return T;
}
// raggio normalizzato (0..1 del raggio massimo) del profilo del panettone all'altezza y (metri)
function ptEdge(y) {
  const P = ptProfile(), Rm = PT.R + PT.OV;
  for (let i = 1; i < P.length; i++) if (y <= P[i][1]) {
    const [r0, y0] = P[i - 1], [r1, y1] = P[i], k = (y - y0) / Math.max(1e-6, y1 - y0);
    return (r0 + (r1 - r0) * k) / Rm;
  }
  return 0;
}

// ------------------------------------------------------------------ materiali
// DISSOLVENZA 8-bit (come la moka): opacità 1 = pieno, 0..1 = puntini Bayer 4x4 FISSI sullo schermo (niente formicolio)
export function ditherMat(opts) {
  const m = new THREE.MeshLambertMaterial(opts);
  m.userData.op = { value: 1 };
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uOp = m.userData.op;
    sh.fragmentShader = 'uniform float uOp;\n' + sh.fragmentShader.replace('#include <dithering_fragment>', `#include <dithering_fragment>
      { int bx = int(mod(gl_FragCoord.x, 4.0)), by = int(mod(gl_FragCoord.y, 4.0));
        int bm[16] = int[16](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
        if ((float(bm[by * 4 + bx]) + 0.5) / 16.0 > uOp) discard; }`);
  };
  return m;
}

// ------------------------------------------------------------------ geometrie
const NS = 96;                                   // spicchi attorno (12 per punta)
// guscio del pandoro tra le altezze h0 e h1 (0..PD_TOP); UV: u = giro, v = altezza
function pdShellGeo(h0, h1, ny = 30) {
  const pos = [], uv = [], idx = [];
  for (let i = 0; i <= ny; i++) {
    const hh = h0 + (h1 - h0) * i / ny;
    for (let j = 0; j <= NS; j++) {
      const th = j / NS * Math.PI * 2, [r, y] = pdPoint(th, hh);
      pos.push(r * Math.cos(th), y, -r * Math.sin(th)); uv.push(j / NS, Math.min(1, hh / PD_TOP));
    }
  }
  for (let i = 0; i < ny; i++) for (let j = 0; j < NS; j++) {
    const a = i * (NS + 1) + j, b = a + NS + 1;
    idx.push(a, a + 1, b, a + 1, b + 1, b);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals(); return g;
}
// taglio orizzontale del pandoro all'altezza hh: stella piena (normale su o giù), UV dalla posizione (-1..1)
function pdCapGeo(hh, up) {
  const pos = [0, pdPoint(0, hh)[1], 0], uv = [0.5, 0.5], idx = [];
  const Rn = pdR(Math.min(hh, 1));
  for (let j = 0; j <= NS; j++) {
    const th = j / NS * Math.PI * 2, [r, y] = pdPoint(th, hh);
    pos.push(r * Math.cos(th), y, -r * Math.sin(th));
    const q = (r / Rn) * pdStar(th, 0.4) / pdStar(th, Math.min(hh, 1));   // stessa stella della texture
    uv.push(0.5 + 0.5 * q * Math.cos(th), 0.5 + 0.5 * q * Math.sin(th));
  }
  for (let j = 1; j <= NS; j++) up ? idx.push(0, j, j + 1) : idx.push(0, j + 1, j);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals(); return g;
}
// panettone: rivoluzione del profilo tra phi0 e phi0 + len (bozzi sulla cupola); UV: u = giro, v = altezza
function ptShellGeo(phi0, len, ns = 72) {
  const P = ptProfile(), pos = [], uv = [], idx = [];
  const n = Math.max(4, Math.round(ns * len / (Math.PI * 2)));
  for (let i = 0; i < P.length; i++) for (let j = 0; j <= n; j++) {
    const th = phi0 + len * j / n, [r, y] = P[i], rb = r * ptBump(th, y);
    pos.push(rb * Math.cos(th), y, -rb * Math.sin(th)); uv.push(th / (Math.PI * 2), y / PT_TOP);
  }
  for (let i = 0; i < P.length - 1; i++) for (let j = 0; j < n; j++) {
    const a = i * (n + 1) + j, b = a + n + 1;
    idx.push(a, a + 1, b, a + 1, b + 1, b);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals(); return g;
}
// faccia piana del taglio del panettone all'angolo th (sezione verticale dal centro al bordo)
function ptCutGeo(th, flip) {
  const P = ptProfile(), Rm = PT.R + PT.OV, pos = [], uv = [], idx = [];
  // striscia: per ogni punto del profilo un vertice sull'asse e uno sul bordo
  for (const [r0, y] of P.slice(1)) {
    const r = r0 * ptBump(th, y);
    pos.push(0, y, 0, r * Math.cos(th), y, -r * Math.sin(th));
    uv.push(0, y / PT_TOP, r / Rm, y / PT_TOP);
  }
  pos.push(0, 0, 0, Rm * 0.99 * Math.cos(th) * (PT.R / Rm), 0, -PT.R * Math.sin(th)); uv.push(0, 0, PT.R / Rm, 0);
  const m = pos.length / 6;
  const order = [m - 1, ...Array.from({ length: m - 1 }, (_, i) => i)];
  for (let i = 0; i < order.length - 1; i++) {
    const a = order[i] * 2, b = order[i + 1] * 2;
    flip ? idx.push(a, a + 1, b, a + 1, b + 1, b) : idx.push(a, b, a + 1, a + 1, b, b + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals(); return g;
}

// ------------------------------------------------------------------ costruttori
// Ogni costruttore restituisce un THREE.Group con userData:
//   setClear(x)  0 = solido .. 1 = trasparente (guscio a puntini, guide azzurre accese)
//   setSugar(x)  solo pandoro: 0..1 zucchero a velo
export function pandoro(T, { h0 = 0, h1 = PD_TOP, clear = true } = {}) {
  const g = new THREE.Group();
  const crust = ditherMat({ map: T.pdCrosta }), sugar = ditherMat({ map: T.pdZucchero }), crumb = ditherMat({ map: T.pdMollica, side: THREE.DoubleSide });
  const shell = new THREE.Mesh(pdShellGeo(h0, h1), crust); shell.castShadow = shell.receiveShadow = true; g.add(shell);
  const shellS = new THREE.Mesh(shell.geometry, sugar); shellS.visible = false; shellS.castShadow = true; g.add(shellS);
  const caps = [];
  if (h0 > 0.001) caps.push(new THREE.Mesh(pdCapGeo(h0, false), crumb));
  else caps.push(new THREE.Mesh(pdCapGeo(0, false), crust));               // fondo
  if (h1 < PD_TOP - 0.001) caps.push(new THREE.Mesh(pdCapGeo(h1, true), crumb));
  caps.forEach(c => { c.castShadow = true; g.add(c); });
  let topC = null, topS = null;                                           // cima piatta: crosta, oppure zucchero
  if (h1 >= PD_TOP - 0.001) {
    topC = new THREE.Mesh(pdCapGeo(PD_TOP, true), crust); topS = new THREE.Mesh(topC.geometry, ditherMat({ map: T.zucchero }));
    topS.visible = false; g.add(topC, topS);
  }
  // dentro (solo per la versione trasparente): un nucleo di mollica un po' più piccolo, a puntini
  const core = new THREE.Mesh(pdShellGeo(Math.max(h0, 0.02), Math.min(h1, PD_TOP - 0.08), 16), ditherMat({ map: T.pdMollica, side: THREE.DoubleSide }));
  core.scale.set(0.88, 1, 0.88); core.visible = false; g.add(core);
  // guide azzurre: 4 anelli a stella e 8 creste
  const guides = new THREE.Group(); guides.visible = false; g.add(guides);
  if (clear) {
    const lm = new THREE.LineBasicMaterial({ color: new THREE.Color(GUIDA) });
    for (const hh of [0.0, 0.35, 0.7, 1.0].filter(h => h >= h0 && h <= h1)) {
      const p = []; for (let j = 0; j < NS; j++) { const th = j / NS * Math.PI * 2, [r, y] = pdPoint(th, hh); p.push(new THREE.Vector3(r * 1.01 * Math.cos(th), y, -r * 1.01 * Math.sin(th))); }
      guides.add(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(p), lm));
    }
    for (let k = 0; k < PD.N; k++) {
      const th = k / PD.N * Math.PI * 2, p = [];
      for (let i = 0; i <= 16; i++) { const hh = h0 + (Math.min(h1, PD_TOP) - h0) * i / 16, [r, y] = pdPoint(th, hh); p.push(new THREE.Vector3(r * 1.01 * Math.cos(th), y, -r * 1.01 * Math.sin(th))); }
      guides.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(p), lm));
    }
  }
  g.userData.setClear = (x) => {
    const op = 1 - 0.85 * x;
    crust.userData.op.value = op; sugar.userData.op.value = op; if (topS) topS.material.userData.op.value = op;
    for (const c of caps) c.material.userData.op.value = c.material === crumb ? 1 : op;
    core.visible = x > 0.05; core.material.userData.op.value = 0.75 * x;
    guides.visible = x > 0.35;
  };
  g.userData.setSugar = (x) => { shell.visible = x < 0.5; shellS.visible = x >= 0.5; if (topC) { topC.visible = x < 0.5; topS.visible = x >= 0.5; } };
  g.userData.setClear(0);
  return g;
}

export function panettone(T, { phi0 = 0, len = Math.PI * 2, clear = true, inclusions = true, carta = false } = {}) {
  const g = new THREE.Group(), full = len > Math.PI * 1.999;
  const crust = ditherMat({ map: T.ptCrosta }), crumb = ditherMat({ map: T.ptMollica, side: THREE.DoubleSide }), paperM = ditherMat({ map: T.carta, side: THREE.DoubleSide });
  const shell = new THREE.Mesh(ptShellGeo(phi0, len), crust); shell.castShadow = shell.receiveShadow = true; g.add(shell);
  // pirottino di carta: fascia appena più larga del cilindro, alta quasi quanto lui
  const paper = new THREE.Mesh(new THREE.CylinderGeometry(PT.R + 0.002, PT.R + 0.002, 0.088, full ? 72 : 24, 1, true, phi0 + Math.PI / 2, len), paperM);
  paper.position.y = 0.044; paper.castShadow = true; if (carta) g.add(paper);
  const cuts = [];
  if (!full) {
    cuts.push(new THREE.Mesh(ptCutGeo(phi0, false), crumb), new THREE.Mesh(ptCutGeo(phi0 + len, true), crumb));
    cuts.forEach(c => { c.castShadow = true; g.add(c); });
  }
  // dentro, per la versione trasparente: nucleo di mollica a puntini + uvetta e canditi sparsi (posizioni fisse)
  const core = new THREE.Mesh(ptShellGeo(phi0, len, 36), ditherMat({ map: T.ptMollica, side: THREE.DoubleSide }));
  core.scale.set(0.86, 0.9, 0.86); core.position.y = 0.006; core.visible = false; g.add(core);
  const bits = new THREE.Group(); bits.visible = false; g.add(bits);
  if (inclusions) {
    const mU = new THREE.MeshLambertMaterial({ map: T.uvetta }), mA = new THREE.MeshLambertMaterial({ map: T.arancia }), mC = new THREE.MeshLambertMaterial({ map: T.cedro });
    const gU = new THREE.IcosahedronGeometry(0.007, 1), gC = new THREE.IcosahedronGeometry(0.0075, 1);   // grossi e tondi
    for (let i = 0; i < 80; i++) {
      const a = phi0 + len * hash(i, 1, 81), r = 0.075 * Math.sqrt(hash(i, 2, 81)), y = 0.012 + (PT_TOP - 0.03) * hash(i, 3, 81);
      if (r / (PT.R + PT.OV) > ptEdge(y) * 0.9) continue;
      const kind = hash(i, 4, 81), m = new THREE.Mesh(kind < 0.55 ? gU : gC, kind < 0.55 ? mU : kind < 0.82 ? mA : mC);
      m.position.set(r * Math.cos(a), y, -r * Math.sin(a)); m.rotation.set(hash(i, 5, 81) * 3, hash(i, 6, 81) * 3, 0);
      if (kind < 0.55) m.scale.set(1, 0.8, 1.15);
      bits.add(m);
    }
  }
  const guides = new THREE.Group(); guides.visible = false; g.add(guides);
  if (clear) {
    const lm = new THREE.LineBasicMaterial({ color: new THREE.Color(GUIDA) }), P = ptProfile();
    for (const y of [0.002, PT.HC, PT.HC + PT.HD * 0.6]) {
      const r = ptEdge(y) * (PT.R + PT.OV) * 1.02, p = [];
      for (let j = 0; j <= 48; j++) { const th = phi0 + len * j / 48; p.push(new THREE.Vector3(r * Math.cos(th), y, -r * Math.sin(th))); }
      guides.add(new (full ? THREE.LineLoop : THREE.Line)(new THREE.BufferGeometry().setFromPoints(p), lm));
    }
    for (let k = 0; k < 8; k++) {
      const th = phi0 + len * k / 8; if (!full && k === 0) continue;
      guides.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(P.map(([r, y]) => new THREE.Vector3(r * 1.02 * Math.cos(th), y, -r * 1.02 * Math.sin(th)))), lm));
    }
  }
  g.userData.setClear = (x) => {
    const op = 1 - 0.82 * x;
    crust.userData.op.value = op; paperM.userData.op.value = op;
    core.visible = x > 0.05; core.material.userData.op.value = 0.4 * x;
    bits.visible = x > 0.2; guides.visible = x > 0.35;
  };
  g.userData.setClear(0);
  return g;
}

// piatto piano di ceramica crema (3D vero, tornito): fondo con piede, cavetto piatto, tesa che sale, bordo tondo
export function piatto(T, r = 0.13) {
  const P = [[0, 0.004], [r * 0.38, 0.004], [r * 0.4, 0], [r * 0.46, 0], [r * 0.5, 0.003], [r * 0.6, 0.003], [r * 0.66, 0.006],
             [r * 0.85, 0.013], [r * 0.97, 0.017], [r, 0.0185], [r * 1.005, 0.0205], [r * 0.99, 0.022], [r * 0.95, 0.0205],
             [r * 0.83, 0.017], [r * 0.64, 0.0095], [r * 0.6, 0.0075], [0, 0.0075]].map(([a, b]) => new THREE.Vector2(a, b));
  const geo = new THREE.LatheGeometry(P, 64);
  const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: T.piatto, side: THREE.DoubleSide }));
  m.castShadow = m.receiveShadow = true;
  const g = new THREE.Group(); g.add(m); return g;
}

// cubetti di canditi (arancia e cedro) in un mucchietto, posizioni fisse
export function canditi(T, n = 14, spread = 0.03) {
  const g = new THREE.Group(), mA = new THREE.MeshLambertMaterial({ map: T.arancia }), mC = new THREE.MeshLambertMaterial({ map: T.cedro });
  const geo = new THREE.IcosahedronGeometry(0.0065, 1);
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(geo, hash(i, 1, 91) < 0.6 ? mA : mC), a = hash(i, 2, 91) * 6.28, r = spread * Math.sqrt(hash(i, 3, 91));
    m.position.set(r * Math.cos(a), 0.0055 + (r < spread * 0.4 ? 0.009 : 0), r * Math.sin(a)); m.rotation.set(hash(i, 4, 91), hash(i, 5, 91) * 3, 0);
    m.castShadow = true; g.add(m);
  }
  return g;
}

// bustina dello zucchero a velo (bianca, senza scritte)
export function bustina(T) {
  const g = new THREE.Group(), m = new THREE.MeshLambertMaterial({ map: T.busta });
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.075, 0.012), m); b.castShadow = true; g.add(b);
  const top = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.006, 0.004), new THREE.MeshLambertMaterial({ map: T.busta, color: new THREE.Color('#c8d4dc') }));
  top.position.y = 0.04; g.add(top);
  return g;
}

// zucchero a velo che cade: N granelli con posizioni fisse (hash) e caduta periodica in `period` secondi.
// Ogni granello è un quadratino sempre rivolto alla camera, di 1 pixel nativo: niente jitter (cade a passi interi).
export function zuccheroCade(T, { n = 260, r = 0.12, top = 0.45, bottom = 0.0, period = 2 } = {}) {
  const g = new THREE.Group();
  const geo = new THREE.BufferGeometry(), pos = new Float32Array(n * 3);
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: new THREE.Color('#fbfaf6'), size: 2, sizeAttenuation: false }));
  g.add(pts);
  g.userData.update = (tt, amount = 1) => {
    const k = Math.round(n * amount);
    for (let i = 0; i < n; i++) {
      const a = hash(i, 1, 95) * 6.28, rr = r * Math.sqrt(hash(i, 2, 95)), u = ((tt / period + hash(i, 3, 95)) % 1);
      const y = i < k ? top - (top - bottom) * u : -10;
      pos[i * 3] = rr * Math.cos(a) + 0.01 * Math.sin(u * 6 + i); pos[i * 3 + 1] = y; pos[i * 3 + 2] = rr * Math.sin(a);
    }
    geo.attributes.position.needsUpdate = true;
  };
  g.userData.update(0, 0);
  return g;
}

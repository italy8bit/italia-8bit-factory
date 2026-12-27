// INTERNI ITALIANI (prove di luce e scenari per il lupo, stile v3). spec.room = 'cucina' | 'salumeria' | 'barbiere' |
// 'trattoria' | 'salotto'. Stanza vera (pavimento, soffitto, tre pareti con finestre APERTE: il sole entra e fa le
// sue macchie di luce, dalle finestre si vedono il cielo della libreria e le case di fronte), piena di oggetti.
// Le lampade sono luci 'lamp' (spente di giorno, accese la sera, le comanda il cielo); interior: true.
// spec.shots = [{eye, target, mm}] facoltativo. Animazioni periodiche in P secondi (loop).
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from '../lib/pixel.js';
import { matTex } from '../lib/library.js';
import { styleOf } from '../lib/style.js';
import { aim } from '../lib/landscape.js';

const RW = 2.3, Z0 = -4.0, Z1 = 4.6, RH = 3.1;            // mezza larghezza, parete di fondo, parete dietro la camera, altezza
const SHOT = { eye: [0.55, 1.42, 4.35], target: [-0.25, 1.38, -4], mm: 21 };

export async function create(spec, { W, H }) {
  const ST = styleOf(spec), P = spec.loop_period || 8, ROOM = spec.room || 'cucina';
  const surf = (o) => ST.surf(o);
  const C = {};
  const col = (hex) => C[hex] || (C[hex] = surf({ color: new THREE.Color(hex) }));
  const glowM = (hex) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex) });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 600);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xfff2e0, 0x806048, 1.0));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.2);
  sun.position.set(10, 14, -12); sun.target.position.set(0, 0, -1); scene.add(sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 0.5, far: 80 });
  scene.add(sun);

  // ---------------------------------------------------------------- materiali
  const tex = async (n, rep = [1, 1], o = {}) => surf({ map: await matTex(n, rep, { soft: ST.soft }), ...o });
  const calm = ST.v2 ? 0.6 : 1;
  const ptex = (fn, ramp, size = 16, rep = [1, 1]) => { const t = pixelTexture(size, (x, y) => [ramp, 0.5 + calm * (fn(x, y) - 0.5)]); t.repeat.set(...rep); return surf({ map: t }); };
  const wood = ptex((x, y) => 0.5 + 0.12 * Math.sin(y * 0.7 + Math.sin(x * 0.4) * 2) + (x % 8 === 0 ? -0.2 : 0), 'legno');
  const woodD = ptex((x, y) => 0.3 + 0.1 * Math.sin(y * 0.8 + x * 0.2) + (x % 8 === 0 ? -0.12 : 0), 'legno');
  const plank = ptex((x, y) => 0.52 + 0.1 * Math.sin(x * 0.5) + (y % 4 === 0 ? -0.22 : 0) + 0.12 * (hash(x >> 3, y >> 2, 3) - 0.5), 'legno', 16, [3, 3]);
  const checks = (a, b) => surf({ map: (() => { const t = pixelTexture(16, (x, y) => (((x >> 2) + (y >> 2)) % 2) ? [a, 0.55] : ['bianco', 0.9]); t.repeat.set(2, 2); return t; })() });
  const cloth = checks('pomodoro'), clothB = checks('azzurro');
  const floorChk = surf({ map: (() => { const t = pixelTexture(16, (x, y) => (((x >> 3) + (y >> 3)) % 2) ? ['grigi', 0.18] : ['bianco', 0.88]); t.repeat.set(6, 8); return t; })() });
  const stripes = (a) => surf({ map: (() => { const t = pixelTexture(16, (x) => (Math.floor(x / 4) % 2) ? [a, 0.55] : ['bianco', 0.9]); return t; })() });
  const fabric = (ramp, v = 0.5) => ptex((x, y) => v + ((x + y) % 4 === 0 ? -0.08 : 0) + 0.05 * (hash(x, y, 7) - 0.5), ramp);
  const M = {};
  for (const n of ['cotto', 'maiolica', 'parquet', 'intonaco_bianco', 'intonaco_giallo', 'intonaco_rosa', 'intonaco_ocra', 'mattoni', 'pietra_a_vista', 'marmo']) M[n] = await tex(n);
  const plaster = await matTex('intonaco_bianco', [1, 1], { soft: ST.soft });
  const tint = (hex) => surf({ map: plaster, color: new THREE.Color(hex).lerp(new THREE.Color('#ffffff'), 0.1) });
  const W_ = {};
  for (const n of ['finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana']) W_[n] = await matTex(n, [1, 1], { group: 'windows', soft: ST.soft * 0.5 });

  // ---------------------------------------------------------------- aiuti
  const put = (geo, mat, x, y, z, { ry = 0, rx = 0, rz = 0, cast = true, parent = scene } = {}) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
    m.castShadow = cast; m.receiveShadow = true; parent.add(m); return m;
  };
  const box = (w, h, d, mat, x, y, z, o) => put(new THREE.BoxGeometry(w, h, d), mat, x, y + h / 2, z, o);   // y = base
  const cyl = (rt, rb, h, mat, x, y, z, seg = 12, o) => put(new THREE.CylinderGeometry(rt, rb, h, seg), mat, x, y + h / 2, z, o);
  const ball = (r, mat, x, y, z, o) => put(new THREE.SphereGeometry(r, 10, 8), mat, x, y, z, o);
  const rnd = (i, s = 1) => hash(i, s, 17);
  const anim = [];                                             // funzioni (tt) chiamate in update

  // ---------------------------------------------------------------- guscio: pavimento, soffitto, pareti con finestre
  const SET = {
    cucina:    { floor: M.cotto, wall: tint('#f2dcb0'), low: M.maiolica, lowH: 1.35, ceil: tint('#f6ead4'), beams: true },
    salumeria: { floor: M.maiolica, wall: tint('#f4e6c8'), low: woodD, lowH: 0.9, ceil: tint('#f8efdc'), beams: false },
    barbiere:  { floor: floorChk, wall: tint('#bfe0d8'), low: M.maiolica, lowH: 1.1, ceil: tint('#f0f4f0'), beams: false },
    trattoria: { floor: M.cotto, wall: tint('#e8b47c'), low: M.mattoni, lowH: 1.0, ceil: tint('#f2dcb8'), beams: true },
    salotto:   { floor: plank, wall: tint('#d9c39a'), low: woodD, lowH: 0.95, ceil: tint('#efe2c6'), beams: false },
    armadio:   { floor: plank, wall: tint('#a9c4a4'), low: woodD, lowH: 0.8, ceil: tint('#efe6d0'), beams: false },
    bar:       { floor: floorChk, wall: tint('#f0c48c'), low: woodD, lowH: 1.0, ceil: tint('#f4e4c4'), beams: false },
  }[ROOM];
  if (SET.floor.map) SET.floor.map.repeat.set(5, 9);
  box(2 * RW, 0.1, Z1 - Z0, SET.floor, 0, -0.1, (Z0 + Z1) / 2, { cast: false });
  box(2 * RW + 0.4, 0.12, Z1 - Z0 + 0.4, SET.ceil, 0, RH, (Z0 + Z1) / 2);
  if (SET.beams) for (let z = Z0 + 0.6; z < Z1; z += 1.1) box(2 * RW, 0.16, 0.16, woodD, 0, RH - 0.16, z);
  // parete a pezzi attorno ai buchi delle finestre: axis 'z' = parete di fondo (in x), 'x' = parete laterale (in z)
  const wall = (axis, c, from, to, holes, { mat = SET.wall, low = SET.low, lowH = SET.lowH, t = 0.14 } = {}) => {
    const piece = (a0, a1, y0, y1, m) => {
      if (a1 - a0 < 1e-3 || y1 - y0 < 1e-3) return;
      const L = a1 - a0, mid = (a0 + a1) / 2;
      if (axis === 'z') box(L, y1 - y0, t, m, mid, y0, c); else box(t, y1 - y0, L, m, c, y0, mid);
    };
    const cuts = [...holes].sort((a, b) => a.a0 - b.a0);
    let a = from;
    for (const h of cuts) {
      piece(a, h.a0, 0, lowH, low); piece(a, h.a0, lowH, RH, mat);
      piece(h.a0, h.a1, 0, Math.min(h.y0, lowH), low); piece(h.a0, h.a1, Math.min(h.y0, lowH), h.y0, mat);
      piece(h.a0, h.a1, h.y1, RH, mat);
      a = h.a1;
    }
    piece(a, to, 0, lowH, low); piece(a, to, lowH, RH, mat);
    // battiscopa e fascia
    if (axis === 'z') box(to - from, 0.05, t + 0.03, woodD, (from + to) / 2, lowH, c, { cast: false });
    else box(t + 0.03, 0.05, to - from, woodD, c, lowH, (from + to) / 2, { cast: false });
  };
  // telaio di una finestra (o porta a vetri) nel buco: cornice, croce, davanzale, tende o persiane aperte
  const frameM = col(ROOM === 'barbiere' ? '#f4f4ee' : ROOM === 'salotto' ? '#5c3622' : '#2f6b3e');
  const winFrame = (axis, c, a0, a1, y0, y1, { curtain = null, sill = true } = {}) => {
    const w = a1 - a0, mid = (a0 + a1) / 2, ym = (y0 + y1) / 2, f = 0.06;
    const B = (bw, bh, x, y, ext = 0.18) => axis === 'z' ? box(bw, bh, ext, frameM, x, y, c) : box(ext, bh, bw, frameM, c, y, x);
    B(w + 0.1, f, mid, y0 - f / 2); B(w + 0.1, f, mid, y1); B(f, y1 - y0, a0, y0); B(f, y1 - y0, a1, y0);
    B(0.04, y1 - y0, mid, y0, 0.08); B(w, 0.04, mid, y0 + (y1 - y0) * 0.62, 0.08);
    if (sill) { const s = axis === 'z' ? box(w + 0.3, 0.05, 0.34, M.marmo, mid, y0 - 0.06, c + 0.1) : box(0.34, 0.05, w + 0.3, M.marmo, c - Math.sign(c) * 0.1, y0 - 0.06, mid); }
    if (curtain) for (const s of [-1, 1]) {
      const cw = w * 0.32, cx = s < 0 ? a0 + cw / 2 - 0.12 : a1 - cw / 2 + 0.12;
      const g = new THREE.PlaneGeometry(cw, y1 - y0 + 0.5, 6, 1);
      const pa = g.attributes.position; for (let i = 0; i < pa.count; i++) pa.setZ(i, 0.04 * Math.sin(pa.getX(i) / cw * 18));
      g.computeVertexNormals();
      const m = new THREE.MeshLambertMaterial({ color: new THREE.Color(curtain), side: THREE.DoubleSide });
      if (axis === 'z') put(g, m, cx, ym + 0.15, c + 0.12); else put(g, m, c - Math.sign(c) * 0.12, ym + 0.15, cx, { ry: Math.PI / 2 });
      // bastone
      if (axis === 'z') box(w + 0.5, 0.03, 0.03, col('#8a6a3c'), mid, y1 + 0.32, c + 0.14); else box(0.03, 0.03, w + 0.5, col('#8a6a3c'), c - Math.sign(c) * 0.14, y1 + 0.32, mid);
    }
  };
  // fuori dalle finestre: case di fronte (facciate tinte con finestre della libreria), tetti, un albero, panni stesi
  const outside = () => {
    const TINTS = ['#e99a9d', '#f4d13c', '#ecac7e', '#7bbbdc', '#d27c50', '#b0d860', '#f9d180'];
    const facade = (x0, x1, z, h, k) => {
      const m = tint(TINTS[k % TINTS.length]);
      box(x1 - x0, h, 0.4, m, (x0 + x1) / 2, -3, z);
      box(x1 - x0 + 0.4, 0.3, 1.2, col('#ae5835'), (x0 + x1) / 2, h - 3, z + 0.3);
      for (let x = x0 + 0.9; x < x1 - 0.5; x += 1.5) for (let y = -1.2; y < h - 4; y += 2.0) {
        const kind = hash(x, y, k) > 0.5 ? 'finestra_tende_aperte' : 'finestra_tende_chiuse';
        const p = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 1.3), surf({ map: W_[kind] })); p.position.set(x, y, z + 0.21); scene.add(p);
        const gl = new THREE.Mesh(new THREE.PlaneGeometry(0.66, 1.1), glowM('#fceb7d')); gl.position.set(x, y, z + 0.22);
        gl.userData.practical = 'window'; gl.userData.bias = 0.2; gl.userData.dark = '#3a2830'; scene.add(gl);
        for (const s of [-1, 1]) { const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.38, 1.3), surf({ map: W_.persiana })); sh.position.set(x + s * 0.6, y, z + 0.23); scene.add(sh); }
      }
    };
    box(40, 0.1, 14, M.pietra_a_vista, 0, -0.12, Z0 - 7.1, { cast: false });                    // strada fuori
    facade(-9, -3.2, Z0 - 7, 11, 1); facade(-3.2, 2.8, Z0 - 9, 13, 3); facade(2.8, 9, Z0 - 7.5, 10, 0);
    // pareti dei vicoli a lato (si vedono dalle finestre laterali)
    facade(-14, -8, -1, 0, 2); box(0.4, 12, 9, tint('#ecac7e'), -8.5, -3, -3.5); box(0.4, 12, 9, tint('#f9d180'), 8.5, -3, -3.5);
    // panni stesi tra le case
    const line = col('#e0e0d8');
    box(10, 0.015, 0.015, line, 0, 5.8, Z0 - 4);
    for (let i = 0; i < 7; i++) {
      const c = ['#fff6ec', '#d23424', '#7bbbdc', '#f4d13c', '#fff6ec', '#b0d860', '#e99a9d'][i];
      const p = put(new THREE.PlaneGeometry(0.45, 0.6 + 0.2 * rnd(i, 2)), new THREE.MeshLambertMaterial({ color: new THREE.Color(c), side: THREE.DoubleSide }), -3.5 + i * 1.05, 5.45, Z0 - 4);
      anim.push((tt) => { p.rotation.x = 0.12 * Math.sin(2 * Math.PI * (tt / P) * 2 + i); });
    }
    // un albero di limoni in un vaso sul balcone di fronte e vasi di gerani
    for (let i = 0; i < 6; i++) { box(0.5, 0.25, 0.25, col('#ae5835'), -6 + i * 2.4, 2.4, Z0 - 6.6); ball(0.2, col('#367331'), -6 + i * 2.4, 2.8, Z0 - 6.6); ball(0.07, col('#d23424'), -5.9 + i * 2.4, 2.95, Z0 - 6.45); }
  };

  // ---------------------------------------------------------------- piccoli oggetti riusabili
  const bottle = (x, y, z, c = '#2f5a2a', h = 0.3) => { cyl(0.045, 0.045, h * 0.7, col(c), x, y, z, 8); cyl(0.018, 0.045, h * 0.3, col(c), x, y + h * 0.7, z, 8); };
  const jar = (x, y, z, c = '#d23424', h = 0.16) => { cyl(0.06, 0.06, h, col('#e8eef0'), x, y, z, 10); cyl(0.05, 0.05, h * 0.75, col(c), x, y + 0.01, z, 10); cyl(0.065, 0.065, 0.03, col('#c8a040'), x, y + h, z, 10); };
  const plant = (x, y, z, s = 1, flower = null) => {
    cyl(0.12 * s, 0.09 * s, 0.2 * s, col('#ae5835'), x, y, z, 10);
    for (let i = 0; i < 6; i++) { const a = i * 1.05 + rnd(i, x) * 0.5; ball(0.1 * s, col(i % 2 ? '#367331' : '#4c923e'), x + Math.cos(a) * 0.08 * s, y + 0.28 * s + 0.06 * s * (i % 3), z + Math.sin(a) * 0.08 * s); }
    if (flower) for (let i = 0; i < 4; i++) ball(0.035 * s, col(flower), x + Math.cos(i * 1.6) * 0.1 * s, y + 0.38 * s, z + Math.sin(i * 1.6) * 0.1 * s);
  };
  const chair = (x, z, ry = 0, seat = wood) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g);
    const o = { parent: g };
    for (const [a, b] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) box(0.035, 0.45, 0.035, woodD, a, 0, b, o);
    box(0.42, 0.05, 0.42, seat, 0, 0.45, 0, o);
    for (const a of [-0.18, 0.18]) box(0.035, 0.5, 0.035, woodD, a, 0.5, -0.19, o);
    box(0.4, 0.05, 0.03, woodD, 0, 0.8, -0.19, o); box(0.4, 0.04, 0.03, woodD, 0, 0.66, -0.19, o);
    return g;
  };
  const table = (x, z, w, d, top = cloth, h = 0.76) => {
    for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) box(0.05, h, 0.05, woodD, x + a * (w / 2 - 0.06), 0, z + b * (d / 2 - 0.06));
    box(w, 0.04, d, wood, x, h - 0.04, z);
    box(w + 0.08, 0.01, d + 0.08, top, x, h, z);
    for (const s of [-1, 1]) box(w + 0.08, 0.16, 0.01, top, x, h - 0.15, z + s * (d / 2 + 0.04));
    for (const s of [-1, 1]) box(0.01, 0.16, d + 0.08, top, x + s * (w / 2 + 0.04), h - 0.15, z);
    return h + 0.01;
  };
  const frame = (axis, c, a, y, w, h, img) => {                // quadro: cornice + tela a colori (paesaggio a fasce)
    const t = pixelTexture(16, (x, yy) => yy < 6 ? ['cielo', 0.7 - yy * 0.04] : yy < 9 ? [img || 'prato', 0.45 + 0.1 * Math.sin(x * 0.8)] : ['ocra', 0.5 + 0.1 * Math.sin(x + yy)]);
    const m = surf({ map: t });
    if (axis === 'z') { box(w + 0.08, h + 0.08, 0.03, col('#a07a30'), a, y, c + 0.08); put(new THREE.PlaneGeometry(w, h), m, a, y + (h + 0.08) / 2, c + 0.1); }
    else { const s = Math.sign(c); box(0.03, h + 0.08, w + 0.08, col('#a07a30'), c - s * 0.08, y, a); put(new THREE.PlaneGeometry(w, h), m, c - s * 0.1, y + (h + 0.08) / 2, a, { ry: -s * Math.PI / 2 }); }
  };
  const pendant = (x, z, y = RH - 0.9, shade = '#2f6b3e', base = 9) => {
    box(0.01, RH - y - 0.25, 0.01, col('#202020'), x, y + 0.25, z, { cast: false });
    cyl(0.07, 0.26, 0.22, col(shade), x, y + 0.05, z, 14, { cast: false });
    ball(0.06, glowM('#fff1c0'), x, y + 0.03, z, { cast: false });
    const L = new THREE.PointLight(0xffc878, 0, 7, 1.6); L.position.set(x, y - 0.05, z); L.userData = { practical: 'lamp', base }; scene.add(L);
  };
  const clock = (axis, c, a, y) => {
    if (axis === 'z') { cyl(0.2, 0.2, 0.04, col('#f6efe0'), a, y, c + 0.08, 20, { rx: Math.PI / 2 }); cyl(0.22, 0.22, 0.03, col('#5c3622'), a, y, c + 0.06, 20, { rx: Math.PI / 2 }); box(0.012, 0.13, 0.01, col('#202020'), a, y, c + 0.11); box(0.1, 0.012, 0.01, col('#202020'), a, y + 0.0, c + 0.11); }
  };

  // ---------------------------------------------------------------- le cinque stanze
  const holes = { back: [], left: [], right: [] };
  if (ROOM === 'cucina') {
    holes.back = [{ a0: -0.55, a1: 0.55, y0: 1.25, y1: 2.45 }];
    holes.left = [{ a0: -3.4, a1: -2.5, y0: 1.0, y1: 2.4 }];
    holes.right = [{ a0: -3.2, a1: -2.2, y0: 1.0, y1: 2.4 }];
    // banco lungo la parete di fondo: mobili con ante e maniglie, piano, lavello, fornelli con la moka
    const zb = Z0 + 0.38;
    for (let x = -RW + 0.35; x < RW - 0.3; x += 0.6) { box(0.58, 0.82, 0.6, tint('#9ccbb4'), x, 0.08, zb); box(0.1, 0.02, 0.02, col('#c8a040'), x, 0.7, zb + 0.31); }
    box(2 * RW - 0.1, 0.08, 0.66, M.marmo, 0, 0.9, zb);
    box(0.08, 0.06, 0.64, col('#3a3030'), 0, 0.88, zb, { cast: false });
    box(0.7, 0.04, 0.5, col('#b8c0c4'), 0, 0.97, zb);                                      // lavello
    cyl(0.02, 0.02, 0.3, col('#b8c0c4'), 0, 0.98, zb - 0.22, 8); box(0.02, 0.02, 0.16, col('#b8c0c4'), 0, 1.27, zb - 0.15);
    box(0.62, 0.05, 0.56, col('#2a2a2a'), -1.35, 0.98, zb);                                 // fornelli
    for (const [a, b] of [[-0.14, -0.12], [0.14, -0.12], [-0.14, 0.13], [0.14, 0.13]]) cyl(0.08, 0.08, 0.02, col('#505050'), -1.35 + a, 1.03, zb + b, 10);
    // moka sul fuoco (con fiammella blu) e pentola di rame
    cyl(0.06, 0.075, 0.12, col('#b8c0c4'), -1.49, 1.05, zb + 0.13, 8); cyl(0.075, 0.05, 0.1, col('#c8cdd0'), -1.49, 1.17, zb + 0.13, 8); cyl(0.02, 0.02, 0.02, col('#202020'), -1.49, 1.27, zb + 0.13, 6);
    for (let i = 0; i < 6; i++) ball(0.015, glowM('#7bbbdc'), -1.49 + Math.cos(i) * 0.07, 1.05, zb + 0.13 + Math.sin(i) * 0.07, { cast: false });
    cyl(0.13, 0.12, 0.16, col('#c8743a'), -1.21, 1.05, zb - 0.1, 14);
    // piastrelle sopra il banco, mensole con barattoli, piatti, scolapiatti, rame appeso
    box(2 * RW - 0.1, 0.55, 0.02, M.maiolica, 0, 1.0, Z0 + 0.08);
    for (const y of [1.8, 2.25]) {
      box(1.2, 0.04, 0.24, wood, -1.55, y, Z0 + 0.2); box(1.1, 0.04, 0.24, wood, 1.6, y, Z0 + 0.2);
      for (let i = 0; i < 5; i++) jar(-2.0 + i * 0.22, y + 0.04, Z0 + 0.2, ['#d23424', '#f4d13c', '#e8a050', '#4c923e', '#f6efe0'][(i + (y > 2 ? 2 : 0)) % 5]);
      for (let i = 0; i < 4; i++) { cyl(0.11, 0.11, 0.02, col(i % 2 ? '#f6efe0' : '#7bbbdc'), 1.25 + i * 0.24, y + 0.15, Z0 + 0.14, 16, { rx: Math.PI / 2 - 0.2 }); }
    }
    for (let i = 0; i < 4; i++) { const r = 0.08 + i * 0.02; box(0.01, 0.12, 0.01, col('#3a3030'), 0.95 + i * 0.3, 1.55, Z0 + 0.12); cyl(r, r * 0.9, 0.1, col('#c8743a'), 0.95 + i * 0.3, 1.42, Z0 + 0.2, 12); }
    // treccia d'aglio e peperoncini appesi
    for (let i = 0; i < 6; i++) { ball(0.05, col('#f6efe0'), -0.85, 2.1 - i * 0.09, Z0 + 0.15); ball(0.025, col('#d23424'), 0.82, 2.15 - i * 0.07, Z0 + 0.14); }
    // frigorifero anni '50 a destra
    box(0.75, 1.75, 0.7, col('#e8eef0'), RW - 0.45, 0, -2.6); box(0.03, 0.3, 0.05, col('#b8c0c4'), RW - 0.82, 1.1, -2.25);
    box(0.76, 0.05, 0.71, col('#c8cdd0'), RW - 0.45, 1.1, -2.6);
    box(0.4, 0.3, 0.3, col('#c8743a'), RW - 0.45, 1.75, -2.6);                                // cesto sopra il frigo
    // tavolo con tovaglia a quadri, sedie, fruttiera, pane, bottiglia, fiori
    const ty = table(-0.95, -1.2, 1.1, 0.8);
    chair(-0.95, -1.9, 0); chair(-1.85, -1.2, Math.PI / 2); chair(-0.2, -1.25, -Math.PI / 2 - 0.3);
    cyl(0.16, 0.09, 0.08, col('#f6efe0'), -1.05, ty, -1.2, 14);
    for (let i = 0; i < 5; i++) ball(0.055, col(['#f4d13c', '#d23424', '#e8a050', '#4c923e', '#f4d13c'][i]), -1.05 + Math.cos(i * 1.3) * 0.07, ty + 0.11, -1.2 + Math.sin(i * 1.3) * 0.07);
    box(0.3, 0.09, 0.14, col('#d8a060'), -0.65, ty, -1.0, { ry: 0.4 }); bottle(-1.3, ty, -1.35, '#7a1c28', 0.32);
    cyl(0.04, 0.04, 0.09, col('#f6efe0'), -0.75, ty, -1.42, 10); cyl(0.04, 0.04, 0.09, col('#f6efe0'), -1.25, ty, -0.98, 10);
    plant(-0.4, 1.32, Z0 + 0.12, 0.8, '#d23424'); plant(0.4, 1.32, Z0 + 0.12, 0.7);              // basilico e gerani sul davanzale
    winFrame('z', Z0, -0.55, 0.55, 1.25, 2.45, { curtain: '#fff6ec' });
    winFrame('x', -RW, -3.4, -2.5, 1.0, 2.4, { curtain: '#f4d13c' }); winFrame('x', RW, -3.2, -2.2, 1.0, 2.4, {});
    clock('z', Z0, 1.6, 2.65);
    frame('x', -RW, -1.3, 1.5, 0.5, 0.4);
    pendant(-0.95, -1.2, RH - 0.95, '#c8743a');
    // tappeto e canovaccio
    box(0.9, 0.01, 0.6, stripes('pomodoro'), 0.2, 0, -2.6, { cast: false });
    box(0.25, 0.3, 0.01, checks('azzurro'), 0.55, 0.6, Z0 + 0.69);
  }
  if (ROOM === 'salumeria') {
    holes.back = [{ a0: -1.95, a1: -1.05, y0: 0.0, y1: 2.35 }, { a0: 0.3, a1: 1.9, y0: 0.6, y1: 2.35 }];    // porta e vetrina
    holes.right = [{ a0: -3.5, a1: -2.6, y0: 1.2, y1: 2.4 }];
    // scaffali a tutta altezza a sinistra pieni di barattoli, bottiglie, scatole, pasta
    const sx = -RW + 0.22;
    box(0.4, 2.6, 0.04, woodD, sx, 0, -0.5); box(0.4, 2.6, 0.04, woodD, sx, 0, -3.6);
    for (let k = 0; k < 6; k++) {
      const y = 0.15 + k * 0.42;
      box(0.4, 0.035, 3.1, wood, sx, y, -2.05);
      for (let i = 0; i < 13; i++) {
        const z = -3.45 + i * 0.235, r = rnd(i + 13 * k, 3);
        if (k === 0) { box(0.3, 0.3, 0.2, col(['#e8c060', '#d8a060'][i % 2]), sx, y + 0.035, z); continue; }      // casse
        if (r < 0.3) bottle(sx, y + 0.035, z, ['#2f5a2a', '#7a1c28', '#c8a040'][i % 3], 0.34);
        else if (r < 0.6) jar(sx, y + 0.035, z, ['#d23424', '#f4d13c', '#4c923e', '#e8a050'][i % 4], 0.2);
        else box(0.16, 0.26, 0.12, col(['#2f6bb8', '#d23424', '#f4d13c', '#e8eef0'][i % 4]), sx, y + 0.035, z);      // pasta
      }
    }
    // bancone frigo a vetri con formaggi e salumi, bilancia, registratore di cassa
    const cz = -1.15, cx0 = 0.15, cw = 2.6;
    box(cw, 0.85, 0.7, woodD, cx0 + 0.3, 0, cz); box(cw, 0.04, 0.72, M.marmo, cx0 + 0.3, 0.85, cz);
    const glass = new THREE.MeshLambertMaterial({ color: new THREE.Color('#bfe6f0'), transparent: true, opacity: 0.25 });
    box(cw - 0.1, 0.36, 0.02, glass, cx0 + 0.3, 0.89, cz + 0.3, { cast: false });
    for (let i = 0; i < 6; i++) {                                                                 // formaggi e salami nel banco
      const x = cx0 - 0.85 + i * 0.4;
      if (i % 2) cyl(0.14, 0.14, 0.11, col('#f0c060'), x, 0.89, cz - 0.05, 14); else { box(0.3, 0.09, 0.09, col('#a03a38'), x, 0.89, cz - 0.05); ball(0.04, col('#f6efe0'), x + 0.16, 0.93, cz - 0.05); }
    }
    box(0.3, 0.12, 0.26, col('#d23424'), cx0 + 1.3, 0.89, cz - 0.1); cyl(0.1, 0.1, 0.02, col('#c8cdd0'), cx0 + 1.3, 1.01, cz - 0.1, 14);     // bilancia
    box(0.35, 0.25, 0.3, col('#3a3a40'), cx0 - 0.9, 0.89, cz - 0.12); box(0.3, 0.1, 0.06, col('#c8a040'), cx0 - 0.9, 1.14, cz - 0.2);
    // forme di parmigiano impilate, sacchi di farina, ceste di pane e verdura
    for (let i = 0; i < 3; i++) cyl(0.3, 0.3, 0.18, col('#e8b048'), 1.45, i * 0.19, -2.6, 18);
    for (let i = 0; i < 2; i++) { box(0.4, 0.55, 0.3, col('#efe2c6'), -0.9 + i * 0.45, 0, -3.5); box(0.42, 0.04, 0.32, col('#2f6bb8'), -0.9 + i * 0.45, 0.3, -3.5); }
    cyl(0.28, 0.22, 0.25, col('#b07838'), -0.2, 0, -2.9, 12); for (let i = 0; i < 5; i++) box(0.22, 0.08, 0.08, col('#d8a060'), -0.25 + rnd(i, 4) * 0.1, 0.27 + i * 0.03, -2.9 + (i - 2) * 0.06, { ry: i });
    cyl(0.25, 0.2, 0.22, col('#b07838'), 0.45, 0, -3.3, 12); for (let i = 0; i < 6; i++) ball(0.07, col(i % 2 ? '#d23424' : '#f4d13c'), 0.4 + Math.cos(i) * 0.1, 0.27, -3.3 + Math.sin(i) * 0.1);
    // prosciutti e salami appesi alla rastrelliera sotto il soffitto (oscillano appena)
    box(3.2, 0.05, 0.05, woodD, 0.3, RH - 0.55, -2.1);
    for (let i = 0; i < 9; i++) {
      const x = -1.15 + i * 0.36, g = new THREE.Group(); g.position.set(x, RH - 0.55, -2.1); scene.add(g);
      box(0.01, 0.2, 0.01, col('#e0d0b0'), 0, -0.2, 0, { parent: g });
      if (i % 3 === 0) { const m = put(new THREE.SphereGeometry(0.16, 10, 8), col('#b85a40'), 0, -0.48, 0, { parent: g }); m.scale.set(1, 1.7, 0.8); }
      else cyl(0.05, 0.05, 0.42, col(i % 2 ? '#8a3030' : '#a85040'), 0, -0.66, 0, 8, { parent: g });
      anim.push((tt) => { g.rotation.z = 0.03 * Math.sin(2 * Math.PI * tt / P + i * 0.7); });
    }
    // botti di vino e fiaschi
    for (let i = 0; i < 2; i++) { const b = cyl(0.32, 0.32, 0.65, woodD, RW - 0.5, 0.33, -0.2 - i * 0.75, 14, { rx: Math.PI / 2 }); b.position.y = 0.33; }
    for (let i = 0; i < 3; i++) { ball(0.1, col('#7a1c28'), RW - 0.4 - i * 0.2, 0.78, -0.5); cyl(0.02, 0.03, 0.15, col('#7a1c28'), RW - 0.4 - i * 0.2, 0.84, -0.5, 6); }
    winFrame('z', Z0, -1.95, -1.05, 0.0, 2.35, { sill: false }); winFrame('z', Z0, 0.3, 1.9, 0.6, 2.35, { sill: true });
    winFrame('x', RW, -3.5, -2.6, 1.2, 2.4, {});
    // tenda a strisce sopra la vetrina (fuori)
    put(new THREE.PlaneGeometry(1.9, 0.7), stripes('pomodoro'), 1.1, 2.75, Z0 - 0.35, { rx: -0.9 });
    pendant(-0.7, -1.6, RH - 0.75, '#f6efe0', 8); pendant(1.0, -1.6, RH - 0.75, '#f6efe0', 8);
    frame('z', Z0, -0.45, 2.45, 0.45, 0.35, 'prato');
  }
  if (ROOM === 'barbiere') {
    holes.back = [{ a0: 0.7, a1: 1.7, y0: 0.0, y1: 2.4 }];                                   // porta a vetri
    holes.left = [{ a0: -3.6, a1: -1.6, y0: 0.9, y1: 2.45 }];                                // grande vetrina
    // specchiera lungo la parete destra con mensola, bottiglie, pettini; poltrone da barbiere davanti
    const mx = RW - 0.08;
    const mirror = surf({ color: new THREE.Color('#a8d0dc'), emissive: new THREE.Color('#203840') });
    box(0.02, 1.0, 3.2, mirror, mx, 1.15, -1.9); box(0.05, 1.08, 3.3, col('#c8a040'), mx + 0.02, 1.11, -1.9);
    box(0.25, 0.04, 3.2, M.marmo, mx - 0.12, 1.05, -1.9);
    for (let i = 0; i < 12; i++) { const z = -3.35 + i * 0.26; if (i % 3 === 2) jar(mx - 0.12, 1.09, z, '#7bbbdc', 0.12); else bottle(mx - 0.12, 1.09, z, ['#2f6b3e', '#c8a040', '#7a1c28', '#2f6bb8'][i % 4], 0.22); }
    for (const z of [-3.0, -1.5]) {                                                            // due poltrone
      cyl(0.22, 0.28, 0.1, col('#b8c0c4'), mx - 0.85, 0, z, 14); cyl(0.06, 0.06, 0.32, col('#b8c0c4'), mx - 0.85, 0.1, z, 8);
      box(0.55, 0.14, 0.55, col('#b8302c'), mx - 0.85, 0.42, z); box(0.12, 0.6, 0.55, col('#b8302c'), mx - 0.6, 0.5, z);
      for (const s of [-1, 1]) box(0.45, 0.06, 0.08, col('#e8eef0'), mx - 0.85, 0.66, z + s * 0.27);
      box(0.08, 0.15, 0.3, col('#2a2a2a'), mx - 0.55, 1.1, z);                                 // poggiatesta
      box(0.3, 0.05, 0.3, col('#2a2a2a'), mx - 1.2, 0.16, z);                                  // poggiapiedi
    }
    // lavabo a muro, asciugamani piegati, phon, mensola con riviste
    box(0.4, 0.2, 0.35, col('#f6f6f0'), mx - 0.2, 0.85, -0.3); cyl(0.02, 0.02, 0.15, col('#b8c0c4'), mx - 0.1, 1.05, -0.3, 8);
    for (let i = 0; i < 4; i++) box(0.3, 0.06, 0.2, col(i % 2 ? '#f6f6f0' : '#7bbbdc'), -RW + 0.35, 1.5 + i * 0.065, -0.4);
    box(0.4, 0.04, 0.6, wood, -RW + 0.25, 1.45, -0.4);
    // panca d'attesa con giornali e attaccapanni con cappello
    box(0.45, 0.42, 1.5, wood, -RW + 0.3, 0, -0.9); box(0.08, 0.5, 1.5, wood, -RW + 0.12, 0.42, -0.9);
    for (let i = 0; i < 3; i++) box(0.28, 0.02, 0.36, col(['#f6efe0', '#e8d8b8', '#f6efe0'][i]), -RW + 0.32, 0.43 + i * 0.02, -0.6 - i * 0.25, { ry: i * 0.3 });
    cyl(0.025, 0.025, 1.8, woodD, -1.2, 0, -3.55, 8); cyl(0.2, 0.25, 0.04, woodD, -1.2, 0, -3.55, 10);
    for (let i = 0; i < 4; i++) box(0.18, 0.02, 0.02, woodD, -1.2 + Math.cos(i * 1.57) * 0.08, 1.72, -3.55 + Math.sin(i * 1.57) * 0.08, { ry: i * 1.57 });
    cyl(0.16, 0.2, 0.1, col('#3a3a40'), -1.2, 1.78, -3.55, 14); box(0.26, 0.7, 0.05, col('#c8743a'), -1.12, 1.0, -3.5);           // cappello e giacca
    // palo da barbiere a strisce che gira, vicino alla porta (fuori)
    const pole = cyl(0.08, 0.08, 0.8, stripes('pomodoro'), 2.2, 1.2, Z0 - 0.35, 12);
    anim.push((tt) => { pole.rotation.y = 2 * Math.PI * tt / P * 2; });
    // ventilatore al soffitto che gira
    const fan = new THREE.Group(); fan.position.set(0.2, RH - 0.45, -1.6); scene.add(fan);
    box(0.02, 0.35, 0.02, col('#3a3a40'), 0, 0, 0, { parent: fan }); cyl(0.09, 0.09, 0.08, col('#c8a040'), 0, -0.05, 0, 10, { parent: fan });
    for (let i = 0; i < 4; i++) box(0.7, 0.012, 0.13, woodD, Math.cos(i * 1.57) * 0.38, -0.02, Math.sin(i * 1.57) * 0.38, { parent: fan, ry: -i * 1.57 });
    anim.push((tt) => { fan.rotation.y = 2 * Math.PI * tt / P * 3; });
    // piante, poster incorniciati, orologio, carrello con forbici
    plant(-0.8, 0, -3.6, 1.6); plant(0.3, 0, -3.7, 1.2, '#e99a9d');
    frame('z', Z0, -0.4, 1.55, 0.55, 0.75, 'mare'); frame('z', Z0, -1.55, 1.75, 0.4, 0.5);
    clock('z', Z0, -0.4, 2.6);
    box(0.35, 0.7, 0.3, col('#e8eef0'), 0.95, 0, -2.3); for (let i = 0; i < 3; i++) box(0.16, 0.01, 0.03, col('#b8c0c4'), 0.95, 0.71, -2.38 + i * 0.07, { ry: i * 0.4 });
    winFrame('z', Z0, 0.7, 1.7, 0.0, 2.4, { sill: false }); winFrame('x', -RW, -3.6, -1.6, 0.9, 2.45, { curtain: null });
    pendant(-0.4, -2.2, RH - 0.7, '#f6f6f0', 7); pendant(1.3, -1.3, RH - 0.7, '#f6f6f0', 7);
  }
  if (ROOM === 'trattoria') {
    holes.back = [{ a0: -1.6, a1: -0.6, y0: 1.0, y1: 2.4 }, { a0: 0.8, a1: 1.8, y0: 1.0, y1: 2.4 }];
    holes.left = [{ a0: -3.4, a1: -2.5, y0: 1.0, y1: 2.4 }];
    // tavoli apparecchiati: tovaglie a quadri, piatti, bicchieri, fiaschi con candela accesa
    const cand = [];
    const setT = (x, z, top) => {
      const ty = table(x, z, 0.85, 0.85, top);
      chair(x, z - 0.6, 0); chair(x, z + 0.6, Math.PI); chair(x - 0.6, z, Math.PI / 2);
      for (const [a, b] of [[0, -0.25], [0, 0.25], [-0.25, 0]]) { cyl(0.11, 0.11, 0.015, col('#f6efe0'), x + a, ty, z + b, 16); cyl(0.025, 0.02, 0.1, glowM('#e8f0f0'), x + a + 0.15, ty, z + b, 8); }
      ball(0.1, col('#2f6b3e'), x + 0.1, ty + 0.1, z + 0.05); cyl(0.02, 0.03, 0.18, col('#2f6b3e'), x + 0.1, ty + 0.18, z + 0.05, 6);
      cyl(0.08, 0.09, 0.06, col('#c8a040'), x + 0.1, ty + 0.18, z + 0.05, 10);                                                  // paglia del fiasco
      cyl(0.015, 0.015, 0.08, col('#f6efe0'), x + 0.1, ty + 0.36, z + 0.05, 6);
      const fl = ball(0.02, glowM('#ffd27a'), x + 0.1, ty + 0.47, z + 0.05, { cast: false }); cand.push(fl);
      const L = new THREE.PointLight(0xffa860, 0, 2.4, 1.8); L.position.set(x + 0.1, ty + 0.5, z + 0.05); L.userData = { practical: 'lamp', base: 2.5 }; scene.add(L);
    };
    setT(-1.2, -2.6, cloth); setT(0.9, -2.9, cloth); setT(-1.3, -0.9, clothB);
    anim.push((tt) => cand.forEach((f, i) => { f.scale.y = 1 + 0.25 * Math.sin(2 * Math.PI * tt / P * 6 + i * 2); }));
    // parete dei vini: scaffale a rombi pieno di bottiglie, fiaschi appesi, salumi
    const rx = RW - 0.2;
    box(0.36, 2.2, 2.0, woodD, rx, 0, -1.2);
    for (let r = 0; r < 7; r++) for (let c = 0; c < 6; c++) { const b = cyl(0.04, 0.04, 0.3, col(['#2f5a2a', '#7a1c28', '#3a3030'][(r + c) % 3]), rx - 0.1, 0.15 + r * 0.29, -2.0 + c * 0.32, 8, { rz: Math.PI / 2 }); b.position.y = 0.2 + r * 0.29; }
    box(0.05, 2.25, 2.05, col('#3a2418'), rx + 0.2, 0, -1.2, { cast: false });
    for (let i = 0; i < 5; i++) { ball(0.11, col('#2f6b3e'), -0.3 + i * 0.35, RH - 0.55, Z0 + 0.2); cyl(0.12, 0.12, 0.08, col('#c8a040'), -0.3 + i * 0.35, RH - 0.67, Z0 + 0.2, 10); }
    box(2.0, 0.03, 0.03, woodD, 0.4, RH - 0.38, Z0 + 0.2);
    // banco del bar con macchina dell'espresso, vetrina dei dolci, sgabelli
    box(1.3, 1.0, 0.5, woodD, 1.55, 0, -0.5); box(1.35, 0.05, 0.55, M.marmo, 1.55, 1.0, -0.5);
    box(0.45, 0.35, 0.3, col('#c8cdd0'), 1.75, 1.05, -0.55); box(0.4, 0.06, 0.05, col('#d23424'), 1.75, 1.3, -0.39); for (let i = 0; i < 3; i++) cyl(0.03, 0.03, 0.04, col('#f6efe0'), 1.45 + i * 0.1, 1.05, -0.45, 8);
    // quadri, orologio, lavagna del menu (solo segni), piante, lanterna di ferro
    frame('z', Z0, -0.1, 1.5, 0.6, 0.45, 'prato'); frame('x', -RW, -1.5, 1.35, 0.7, 0.5, 'mare');
    box(0.75, 0.95, 0.04, col('#2a3a30'), -0.1, 1.15, Z0 + 0.1); box(0.82, 1.02, 0.03, wood, -0.1, 1.12, Z0 + 0.08);
    for (let i = 0; i < 5; i++) box(0.4 + 0.15 * rnd(i, 9), 0.025, 0.01, col('#e8eef0'), -0.15, 1.85 - i * 0.15, Z0 + 0.13, { cast: false });
    plant(-RW + 0.35, 0, -3.6, 1.7); plant(2.0, 0, -3.65, 1.4, '#d23424');
    winFrame('z', Z0, -1.6, -0.6, 1.0, 2.4, { curtain: '#fff6ec' }); winFrame('z', Z0, 0.8, 1.8, 1.0, 2.4, { curtain: '#fff6ec' });
    winFrame('x', -RW, -3.4, -2.5, 1.0, 2.4, { curtain: '#d23424' });
    pendant(-1.2, -2.6, RH - 0.85, '#c8743a', 7); pendant(0.9, -2.9, RH - 0.85, '#c8743a', 7); pendant(-1.3, -0.9, RH - 0.85, '#c8743a', 7);
  }
  if (ROOM === 'salotto') {
    holes.back = [{ a0: -0.9, a1: 0.5, y0: 0.0, y1: 2.45 }];                                  // porta-finestra sul balcone
    holes.right = [{ a0: -3.3, a1: -2.4, y0: 1.0, y1: 2.4 }];
    // tappeto, divano, poltrona, tavolino col centrino, televisore anni '70 acceso, lampada a stelo
    box(2.6, 0.012, 1.8, ptex((x, y) => 0.5 + ((x % 8 < 1 || y % 8 < 1) ? -0.2 : 0) + ((x + y) % 8 === 4 ? 0.2 : 0), 'bordeaux', 16, [2, 2]), -0.1, 0, -1.6, { cast: false });
    const sofa = fabric('teal', 0.5);
    box(1.9, 0.42, 0.8, sofa, -0.2, 0, -3.15); box(1.9, 0.55, 0.22, sofa, -0.2, 0.42, -3.45);
    for (const s of [-1, 1]) box(0.22, 0.6, 0.8, sofa, -0.2 + s * 1.0, 0, -3.15);
    for (let i = 0; i < 3; i++) box(0.5, 0.12, 0.6, fabric('teal', 0.62), -0.8 + i * 0.6, 0.42, -3.05);
    box(0.35, 0.3, 0.1, fabric('limone', 0.6), -0.85, 0.55, -3.25, { rz: 0.3 }); box(0.32, 0.28, 0.1, fabric('pomodoro', 0.55), 0.45, 0.55, -3.25, { rz: -0.2 });
    // poltrona e gatto che dorme (respira)
    const arm = fabric('bordeaux', 0.5);
    box(0.8, 0.42, 0.75, arm, -1.65, 0, -1.2, { ry: 0.6 }); box(0.75, 0.55, 0.2, arm, -1.9, 0.42, -1.45, { ry: 0.6 });
    const cat = put(new THREE.SphereGeometry(0.18, 10, 8), col('#e8a050'), -1.55, 0.52, -1.1); cat.scale.set(1.4, 0.6, 1);
    ball(0.09, col('#e8a050'), -1.38, 0.55, -1.0);
    anim.push((tt) => { cat.scale.y = 0.6 + 0.04 * Math.sin(2 * Math.PI * tt / P * 3); });
    // tavolino con centrino, tazzine, ciotola di caramelle, telecomando
    box(0.9, 0.04, 0.55, wood, 0, 0.4, -1.8); for (const [a, b] of [[-0.4, -0.23], [0.4, -0.23], [-0.4, 0.23], [0.4, 0.23]]) box(0.04, 0.4, 0.04, woodD, a, 0, -1.8 + b);
    cyl(0.22, 0.22, 0.005, col('#fff6ec'), 0, 0.44, -1.8, 18); cyl(0.1, 0.07, 0.05, col('#7bbbdc'), 0, 0.445, -1.8, 12);
    for (let i = 0; i < 5; i++) ball(0.02, col(['#d23424', '#f4d13c', '#4c923e', '#e99a9d', '#7bbbdc'][i]), Math.cos(i) * 0.04, 0.5, -1.8 + Math.sin(i) * 0.04);
    for (const a of [-0.3, 0.3]) cyl(0.035, 0.03, 0.05, col('#f6efe0'), a, 0.44, -1.75, 10);
    // televisore sul mobile a destra: schermo acceso che cambia colore (luce blu sulla stanza)
    box(0.9, 0.6, 0.5, woodD, RW - 0.4, 0, -1.4, { ry: -Math.PI / 2 });
    box(0.65, 0.5, 0.55, woodD, RW - 0.42, 0.6, -1.4);
    const scr = new THREE.MeshBasicMaterial({ color: new THREE.Color('#7bbbdc') });
    put(new THREE.PlaneGeometry(0.42, 0.34), scr, RW - 0.7, 0.86, -1.4, { ry: -Math.PI / 2, cast: false });
    box(0.02, 0.25, 0.02, col('#202020'), RW - 0.42, 1.1, -1.3, { rz: 0.4 }); box(0.02, 0.25, 0.02, col('#202020'), RW - 0.42, 1.1, -1.5, { rz: -0.4 });
    const tv = new THREE.PointLight(0x7bbbdc, 0, 4, 1.6); tv.position.set(RW - 1.0, 0.9, -1.4); tv.userData = { practical: 'lamp', base: 5 }; scene.add(tv);
    anim.push((tt) => { const k = Math.floor(tt * 2) % 4; scr.color.set(['#7bbbdc', '#b8deef', '#4994c6', '#a0d8c8'][k]); });
    // libreria a sinistra piena di libri, soprammobili, foto
    const bx = -RW + 0.2;
    box(0.36, 2.2, 0.04, woodD, bx, 0, -2.0); box(0.36, 2.2, 0.04, woodD, bx, 0, -3.6);
    for (let k = 0; k < 5; k++) {
      const y = 0.1 + k * 0.44; box(0.36, 0.03, 1.6, wood, bx, y, -2.8);
      let z = -3.55;
      while (z < -2.1) { const w = 0.04 + 0.03 * rnd(z * 10, k), h = 0.24 + 0.12 * rnd(z * 7, k + 1); box(0.22, h, w, col(['#7a1c28', '#2f6bb8', '#2f6b3e', '#c8a040', '#f6efe0', '#d27c50'][Math.floor(rnd(z * 13, k) * 6)]), bx, y + 0.03, z + w / 2); z += w + 0.005; if (rnd(z * 3, k) > 0.93) z += 0.12; }
    }
    // lampada a stelo accesa vicino al divano e abat-jour
    cyl(0.02, 0.02, 1.5, col('#c8a040'), 1.05, 0, -3.3, 8); cyl(0.15, 0.2, 0.05, col('#c8a040'), 1.05, 0, -3.3, 10);
    cyl(0.12, 0.25, 0.3, glowM('#f4d8a0'), 1.05, 1.45, -3.3, 14, { cast: false }); ball(0.06, glowM('#fff1c0'), 1.05, 1.5, -3.3, { cast: false });
    { const L = new THREE.PointLight(0xffc070, 0, 5, 1.8); L.position.set(1.05, 1.38, -3.15); L.userData = { practical: 'lamp', base: 5.5 }; scene.add(L); }
    // quadri, orologio a pendolo, pianta grande, radio
    frame('z', Z0, 1.4, 1.3, 0.7, 0.5, 'mare'); frame('z', Z0, -1.7, 1.4, 0.45, 0.6);
    box(0.4, 1.9, 0.25, woodD, 1.85, 0, -3.65); cyl(0.13, 0.13, 0.03, col('#f6efe0'), 1.85, 1.55, -3.51, 16, { rx: Math.PI / 2 });
    const pend = new THREE.Group(); pend.position.set(1.85, 1.3, -3.5); scene.add(pend);
    box(0.01, 0.45, 0.01, col('#c8a040'), 0, -0.45, 0, { parent: pend }); cyl(0.06, 0.06, 0.01, col('#c8a040'), 0, -0.5, 0.01, 12, { parent: pend, rx: Math.PI / 2 });
    anim.push((tt) => { pend.rotation.z = 0.25 * Math.sin(2 * Math.PI * tt / P * 4); });
    plant(-1.2, 0, -3.6, 2.0);
    pendant(-0.1, -1.7, RH - 0.8, '#f4d8a0', 6);
    box(0.35, 0.2, 0.15, col('#8a5a30'), RW - 0.42, 1.18, -1.15);
    winFrame('z', Z0, -0.9, 0.5, 0.0, 2.45, { curtain: '#f4e0b0', sill: false }); winFrame('x', RW, -3.3, -2.4, 1.0, 2.4, { curtain: '#f4e0b0' });
    // ringhiera del balcone fuori dalla porta-finestra con vasi
    for (let i = 0; i < 9; i++) box(0.02, 0.95, 0.02, col('#202755'), -1.2 + i * 0.25, 0, Z0 - 1.2);
    box(2.2, 0.04, 0.04, col('#202755'), -0.2, 0.95, Z0 - 1.2); box(2.4, 0.08, 1.2, M.cotto, -0.2, -0.08, Z0 - 0.6);
    plant(-0.6, 0, Z0 - 0.9, 1.2, '#d23424'); plant(0.2, 0, Z0 - 0.9, 1.0, '#f4d13c');
  }

  // CAMERA DEL NONNO CON L'ARMADIO DEI SACCHETTI (PROVA 27/12/2026, video "Il vecchio italiano"). Lo stato viene da
  // spec.armadio = [{apri: 0..1, cade: 0..1, trema: 0..1}] (uno per secondo, come spec.shots): ante, valanga, tremore.
  const quando = (t) => spec.camFrames ? Math.round(t * 30) : Math.floor(t);
  let armadio = null;
  if (ROOM === 'armadio') {
    holes.left = [{ a0: -2.6, a1: -1.5, y0: 1.0, y1: 2.4 }];
    const ax = 0.15, az = Z0 + 0.45, aw = 2.1, ah = 2.45, ad = 0.72, zf = az + ad / 2;
    const mob = new THREE.Group(); mob.position.set(ax, 0, 0); scene.add(mob);
    const legnoV = (h) => surf({ color: new THREE.Color(h), emissive: new THREE.Color(h).multiplyScalar(0.18) });
    const o = { parent: mob }, noce = legnoV('#5c3a26'), noceL = legnoV('#94674a');          // tinta unita: i pannelli si leggono
    box(aw, 0.12, ad, noce, 0, 0, az, o); box(aw, 0.08, ad, noce, 0, ah, az, o); box(aw, ah, 0.05, col('#3a2116'), 0, 0, az - ad / 2 + 0.03, o);
    for (const s of [-1, 1]) box(0.07, ah, ad, noce, s * (aw / 2 - 0.035), 0, az, o);
    box(aw + 0.18, 0.1, ad + 0.1, noceL, 0, ah + 0.08, az, o); box(aw * 0.6, 0.16, 0.08, noceL, 0, ah + 0.18, zf, o); ball(0.1, noceL, 0, ah + 0.4, zf, o);
    for (const y of [0.85, 1.6]) box(aw - 0.12, 0.04, ad - 0.12, noceL, 0, y, az, o);
    const ante = [-1, 1].map((s) => { const g = new THREE.Group(); g.position.set(s * (aw / 2 - 0.02), 0.12, zf + 0.02); mob.add(g); const q = { parent: g }, w = aw / 2 - 0.03;
      box(w, ah - 0.14, 0.05, noceL, -s * w / 2, 0, 0, q); for (const [y, h] of [[0.12, 0.85], [1.12, 1.05]]) { box(w - 0.24, h, 0.02, noce, -s * w / 2, y, 0.03, q); box(w - 0.34, h - 0.1, 0.02, noceL, -s * w / 2, y + 0.05, 0.04, q); }
      ball(0.04, col('#e0b040'), -s * (w - 0.08), 1.08, 0.06, q); return [g, s]; });
    // sacchetti della spesa: gonfi, stropicciati, coi due manici annodati a orecchie; tinta unita o a righe, senza scritte
    const COL = ['#fdfaf2', '#fdfaf2', '#f8dc5a', '#8cc4ee', '#fdfaf2', '#ee6a52', '#8fd08a', '#f8b4c4', '#fdfaf2', '#8cc4ee'];
    const plast = COL.map((c) => surf({ color: new THREE.Color(c), emissive: new THREE.Color(c).multiplyScalar(0.2) }));
    const right = ['pomodoro', 'azzurro'].map((r) => stripes(r));
    const geoS = [0, 1, 2].map((q) => { const g = new THREE.SphereGeometry(0.17, 20, 12), p = g.attributes.position;
      for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), v = y / 0.17, su = Math.max(0, v);
        const pieghe = 1 + (0.05 + 0.13 * su) * Math.sin(a * (6 + q) + q) + 0.05 * Math.sin(a * 3 + v * 5 + q * 2);      // pieghe che salgono al nodo
        const r = pieghe * (1 - 0.7 * su ** 1.7) * (v < -0.6 ? 1.12 : 1); p.setXYZ(i, x * r * 1.12, y > 0 ? y * 1.2 : y * 0.78, z * r * 0.95); }
      g.computeVertexNormals(); return g; });
    const orec = new THREE.TorusGeometry(0.062, 0.017, 6, 12); orec.scale(0.72, 1.25, 1);                          // i due manici
    const NS = 96, sacchi = [];
    for (let i = 0; i < NS; i++) {
      const g = new THREE.Group(), m = i % 7 === 3 ? right[(i >> 1) % 2] : plast[Math.floor(hash(i, 5, 3) * COL.length)], s = 0.85 + 0.5 * hash(i, 6, 3); scene.add(g);
      put(geoS[i % 3], m, 0, 0, 0, { parent: g }); for (const q of [-1, 1]) put(orec, m, q * 0.052, 0.255, 0, { parent: g, rz: -q * 0.5 }); g.scale.setScalar(s);
      const lay = Math.floor(i / 32), rip = [0.14, 0.9, 1.65][lay], j = i % 32;                          // partenza: stipati nei tre ripiani
      const a = [ax - 0.86 + (j % 8) * 0.246, rip + 0.16 + 0.27 * (Math.floor(j / 8) % 2), az - 0.12 + 0.34 * Math.floor(j / 16)];
      const ang = (hash(i, 8, 3) - 0.5) * 2.9, r = 0.15 + 1.95 * Math.sqrt(hash(i, 9, 3)), cum = Math.max(0, 1 - r / 2.0);
      const b = [Math.max(-RW + 0.3, Math.min(RW - 0.3, ax + Math.sin(ang) * r)), 0.13 + cum * 1.05 * hash(i, 10, 3), zf + 0.18 + Math.max(0, Math.cos(ang)) * r];
      sacchi.push({ g, a, b, t0: (1 - lay / 2) * 0.18 + 0.32 * hash(i, 11, 3), su: 0.25 + 0.5 * hash(i, 12, 3), r0: [hash(i, 13, 3) * 0.5, hash(i, 14, 3) * 6, hash(i, 15, 3) * 0.5 - 0.25], r1: [hash(i, 16, 3) * 1.2 - 0.6, hash(i, 17, 3) * 6, hash(i, 18, 3) * 1.6 - 0.8], resta: i % 6 === 0 });
    }
    // resto della camera: letto con coperta, comodino con radio e lampada, sedia, quadro, tappeto
    box(1.1, 0.38, 2.0, woodD, -1.7, 0, 0.2); box(1.08, 0.2, 1.95, col('#f6efe0'), -1.7, 0.38, 0.2); box(1.14, 0.1, 1.45, checks('azzurro'), -1.7, 0.52, 0.45); box(0.8, 0.14, 0.4, col('#fffaf0'), -1.7, 0.58, -0.5); box(1.14, 0.95, 0.08, woodD, -1.7, 0, -0.85);
    box(0.5, 0.6, 0.45, wood, -1.85, 0, -1.2); cyl(0.05, 0.08, 0.22, col('#c8a040'), -1.85, 0.6, -1.2); cyl(0.09, 0.17, 0.18, glowM('#f4d8a0'), -1.85, 0.8, -1.2, 12, { cast: false });
    { const L = new THREE.PointLight(0xffc070, 0, 4, 1.8); L.position.set(-1.8, 0.95, -1.1); L.userData = { practical: 'lamp', base: 5 }; scene.add(L); }
    chair(1.95, -3.0, -0.6); box(2.4, 0.012, 1.7, ptex((x, y) => 0.5 + ((x % 8 < 1 || y % 8 < 1) ? -0.2 : 0) + ((x + y) % 8 === 4 ? 0.2 : 0), 'azzurro', 16, [2, 2]), 0.2, 0, -1.6, { cast: false });
    frame('z', Z0, -1.65, 1.45, 0.5, 0.6, 'mare'); plant(1.95, 0, -3.7, 1.5); clock('z', Z0, 1.75, 2.2); pendant(-1.5, -1.7, RH - 0.6, '#f4d8a0', 7);
    winFrame('x', -RW, -2.6, -1.5, 1.0, 2.4, { curtain: '#f4e0b0' });
    const em = (u) => u * u * (3 - 2 * u), lista = spec.armadio || [{ apri: 1, cade: 1 }];
    armadio = (t, tau) => { const st = lista[Math.min(lista.length - 1, Math.max(0, quando(t)))], tr = (st.trema || 0);
      mob.rotation.z = tr * 0.022 * Math.sin(2 * Math.PI * tau * 7); mob.position.y = tr * 0.012 * Math.abs(Math.sin(2 * Math.PI * tau * 7));
      const ap = em(Math.min(1, st.apri || 0)); for (const [g, s] of ante) g.rotation.y = s * 1.95 * ap + s * tr * 0.05 * (0.5 + 0.5 * Math.sin(2 * Math.PI * tau * 5 + s));
      for (const q of sacchi) { const u0 = Math.min(1, Math.max(0, ((st.cade || 0) - q.t0) / 0.5)), u = q.resta ? 0 : u0; q.g.visible = ap > 0.01;
        const y = q.a[1] + (q.b[1] - q.a[1]) * u * u + q.su * 4 * u * (1 - u) * 0.5;
        q.g.position.set(q.a[0] + (q.b[0] - q.a[0]) * u, y, q.a[2] + (q.b[2] - q.a[2]) * Math.min(1, u * 1.15)); q.g.rotation.set(...q.r0.map((v, k) => v + (q.r1[k] - v) * u)); } };
  }

  // BAR DI PAESE (PROVA 27/12/2026, video "Il vecchio italiano"): bancone con macchina del caffè, bottiglie sullo
  // specchio, tavolino davanti. spec.tazze = [n, ...] (uno per secondo, come spec.shots): tazzine vuote sul tavolino.
  let tazze = null;
  if (ROOM === 'bar') {
    holes.left = [{ a0: -2.9, a1: -1.5, y0: 0.9, y1: 2.4 }];
    const viva = (h, e = 0.16) => surf({ color: new THREE.Color(h), emissive: new THREE.Color(h).multiplyScalar(e) });
    const verde = viva('#2f7a5c'), crema = viva('#f6e8cc'), oro = viva('#d8a840'), acc = viva('#c8d0d4'), porc = viva('#fffaf0', 0.25), caffe = col('#4a2a18');
    // bancone: pannelli verdi, zoccolo, piano di marmo, corrimano d'ottone
    box(3.5, 1.02, 0.6, verde, 0.35, 0, -2.85); box(3.6, 0.07, 0.74, M.marmo, 0.35, 1.02, -2.85); box(3.5, 0.12, 0.64, woodD, 0.35, 0, -2.84);
    for (let i = 0; i < 5; i++) { box(0.54, 0.66, 0.03, crema, -1.05 + i * 0.7, 0.22, -2.54); box(0.44, 0.56, 0.03, verde, -1.05 + i * 0.7, 0.27, -2.525); }
    cyl(0.02, 0.02, 3.4, oro, 0.35, -0.75, -2.42, 8, { rz: Math.PI / 2 }).position.y = 0.95;
    // macchina dell'espresso a due gruppi, tazzine sopra, aquila niente: solo una sfera d'ottone
    box(0.95, 0.12, 0.46, acc, 0.95, 1.09, -2.9); box(0.95, 0.3, 0.3, viva('#d23424'), 0.95, 1.3, -2.98); box(1.0, 0.07, 0.42, acc, 0.95, 1.6, -2.94); ball(0.06, oro, 0.95, 1.74, -2.94);
    for (const s of [-0.24, 0.24]) { cyl(0.06, 0.06, 0.08, acc, 0.95 + s, 1.27, -2.76, 10); box(0.04, 0.03, 0.2, woodD, 0.95 + s, 1.28, -2.64); cyl(0.04, 0.03, 0.05, porc, 0.95 + s, 1.21, -2.76, 8); }
    for (let i = 0; i < 6; i++) cyl(0.045, 0.035, 0.06, porc, 0.6 + (i % 3) * 0.12 + (i > 2 ? 0.38 : 0), 1.67, -2.85, 8);
    const vap = [0, 1, 2].map(() => ball(0.05, new THREE.MeshBasicMaterial({ color: new THREE.Color('#fff8ec'), transparent: true, opacity: 0.5 }), 1.45, 1.5, -2.8, { cast: false }));
    anim.push((tt) => vap.forEach((v, i) => { const u = (tt / P * 3 + i / 3) % 1; v.position.set(1.45 + 0.05 * Math.sin(u * 6.28 + i), 1.35 + u * 0.55, -2.8); v.scale.setScalar(0.5 + u * 1.3); v.material.opacity = 0.5 * (1 - u); }));
    // campana dei cornetti e barattolo di caramelle
    cyl(0.24, 0.24, 0.03, acc, -0.75, 1.09, -2.85, 18); for (let i = 0; i < 5; i++) { const c = put(new THREE.TorusGeometry(0.07, 0.035, 6, 10, 3.9), viva('#d8903c'), -0.75 + 0.11 * Math.cos(i * 1.26), 1.15, -2.85 + 0.11 * Math.sin(i * 1.26), { rx: Math.PI / 2 }); c.rotation.z = i; }
    put(new THREE.SphereGeometry(0.24, 16, 8, 0, 6.29, 0, 1.57), new THREE.MeshBasicMaterial({ color: new THREE.Color('#e8f4f4'), transparent: true, opacity: 0.22 }), -0.75, 1.12, -2.85, { cast: false }); ball(0.03, oro, -0.75, 1.38, -2.85);
    // retrobanco: specchio, due mensole di bottiglie senza etichette
    box(2.9, 1.25, 0.04, viva('#a8c8c4', 0.3), 0.4, 1.3, Z0 + 0.1); box(3.1, 0.1, 0.12, woodD, 0.4, 2.55, Z0 + 0.12); for (const s of [-1, 1]) box(0.1, 1.3, 0.12, woodD, 0.4 + s * 1.5, 1.3, Z0 + 0.12);
    for (let r = 0; r < 2; r++) { box(2.9, 0.04, 0.26, wood, 0.4, 1.42 + r * 0.55, Z0 + 0.24);
      for (let i = 0; i < 15; i++) { const h = 0.2 + 0.1 * rnd(i, r + 2), x = -0.92 + i * 0.19, m = viva(['#2f7a3e', '#c8501c', '#e0a030', '#7a1c28', '#f0e0b8', '#3a78b0', '#d23424'][Math.floor(rnd(i, r + 6) * 7)], 0.2);
        cyl(0.05, 0.05, h, m, x, 1.46 + r * 0.55, Z0 + 0.24, 8); cyl(0.018, 0.03, 0.09, m, x, 1.46 + r * 0.55 + h, Z0 + 0.24, 6); cyl(0.022, 0.022, 0.03, oro, x, 1.55 + r * 0.55 + h, Z0 + 0.24, 6); } }
    // tavolino tondo di marmo, sedie, tazzine (quante ne chiede il video)
    const tx = -0.05, tz = -0.75, ty = 0.74;
    cyl(0.62, 0.62, 0.05, M.marmo, tx, ty - 0.05, tz, 26); cyl(0.64, 0.64, 0.03, oro, tx, ty - 0.055, tz, 26); cyl(0.04, 0.05, 0.66, woodD, tx, 0.03, tz, 8); cyl(0.26, 0.3, 0.04, woodD, tx, 0, tz, 14);
    const gt = []; for (let i = 0; i < 14; i++) { const g = new THREE.Group(), q = { parent: g }; scene.add(g); const r = i < 1 ? 0.12 : i < 5 ? 0.29 : 0.5, a = i < 1 ? 1.6 : i < 5 ? i * 1.57 + 0.5 : i * 0.7 + 0.2;
      g.position.set(tx + r * Math.cos(a), ty, tz + r * Math.sin(a) * 0.98); g.rotation.y = i * 2.1;
      cyl(0.085, 0.06, 0.015, porc, 0, 0, 0, 14, q); cyl(0.05, 0.034, 0.075, porc, 0, 0.015, 0, 12, q); cyl(0.041, 0.041, 0.004, viva('#d8c8ac', 0.1), 0, 0.087, 0, 12, q); cyl(0.02, 0.02, 0.004, caffe, 0.005, 0.089, 0.004, 8, q); put(new THREE.TorusGeometry(0.022, 0.007, 5, 8), porc, 0.06, 0.055, 0, q); box(0.09, 0.006, 0.012, acc, 0.02, 0.016, 0.068, q); gt.push(g); }
    const lt = spec.tazze || [3]; tazze = (t) => { const n = lt[Math.min(lt.length - 1, Math.max(0, quando(t)))]; gt.forEach((g, i) => { g.visible = i < n; }); };
    // orologio, quadro, pianta, lampade
    clock('z', Z0, -1.65, 2.2); frame('x', RW, -1.6, 1.5, 0.7, 0.5, 'mare'); plant(-RW + 0.4, 0, -3.5, 1.6); plant(2.0, 0, -0.6, 1.2, '#d23424');
    winFrame('x', -RW, -2.9, -1.5, 0.9, 2.4, { curtain: '#fff0d4' });
    pendant(-0.9, -2.6, RH - 0.55, '#2f7a5c', 7); pendant(1.5, -2.6, RH - 0.55, '#2f7a5c', 7);
  }

  // pareti con i loro buchi
  wall('z', Z0, -RW, RW, holes.back);
  wall('x', -RW, Z0, Z1, holes.left);
  wall('x', RW, Z0, Z1, holes.right);
  wall('z', Z1, -RW, RW, []);
  outside();

  const shots = (spec.shots || [SHOT]).map(s => Object.assign({}, s));
  const T = (t) => ((t % P) + P) % P;
  const CF = spec.camFrames;                                  // facoltativo: una camera per fotogramma (video animato)
  function update(t, tau) {
    aim(camera, CF ? CF[Math.min(CF.length - 1, Math.max(0, Math.round(t * 30)))] : shots[Math.min(shots.length - 1, Math.max(0, Math.floor(t)))]);
    const tt = T(tau);
    for (const f of anim) f(tt);
    if (armadio) armadio(t, tau);
    if (tazze) tazze(t);
  }
  return { scene, camera, anchors: {}, interior: true, update,
    post: { fogColor: [0.9, 0.85, 0.78], fogNear: 60, fogFar: 300, fogSteps: 4, fogMax: 0.2, sat: 1.05, ditherBias: 0.5 } };
}

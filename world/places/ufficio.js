// UFFICIO di provincia (PROVA, 25/12/2026, video "Come funziona un'azienda italiana"). Interno unico per tutto il video:
// scrivania di Alex al centro, orologio grande sulla parete di fondo, ritratto del fondatore, scrivania del collega,
// timbratrice, schedari, boccione dell'acqua; dalla finestra si vedono il cortile e l'auto del titolare.
// spec: ora [h, m] | carte 0..1 (pile di fogli sulla scrivania) | pianta 0..1 (da germoglio ad albero: gli anni passano)
//       ritratto = dataURL (disegnato in Python con gli NPC, è un dipinto) | auto = {x, z, ry} nel cortile | direzione: true
//       (scrivania del capo al posto di quella di Alex) | cam {eye, target, mm}. Animazioni periodiche in P secondi.
//       fr = valori per fotogramma (indice = t * 30), tutti facoltativi: ora (minuti), auto [x, z, ry, beccheggio], neon 0..1,
//       sirena 0..1, card 0..1 (cartellino nella timbratrice), verde 0/1 (lucina), colpo 0..1 (la timbratrice sobbalza)
// Nessuna scritta e nessun marchio. Coordinate in metri, camera verso -z.
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from '../lib/pixel.js';
import { matTex } from '../lib/library.js';
import { styleOf } from '../lib/style.js';
import { aim } from '../lib/landscape.js';
import { suv, utilitaria } from '../lib/auto_kit.js';

const RW = 3.1, Z0 = -4.4, Z1 = 5.2, RH = 3.0;
const SHOT = { eye: [0.0, 1.7, 4.4], target: [0, 1.35, -2], mm: 21 };

export async function create(spec, { W, H }) {
  const ST = styleOf(spec), P = spec.loop_period || 8, DIR = !!spec.direzione;
  const FR = spec.fr || {}, fx = (k, t, d) => { const a = FR[k]; return a ? a[Math.min(a.length - 1, Math.max(0, Math.round(t * 30)))] : d; };
  const live = [], VERO = !spec.depthPass;                      // live: animazioni per fotogramma; VERO: niente raggi/vapore nella profondità
  const surf = (o) => ST.surf(o), C = {};
  const col = (hex) => C[hex] || (C[hex] = surf({ color: new THREE.Color(hex) }));
  const glowM = (hex) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex) });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 600);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xfff2e0, 0x806048, 1.0));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.2);
  sun.position.set(-10, 14, -12); sun.target.position.set(0, 0, -1); scene.add(sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 0.5, far: 80 });
  scene.add(sun);
  // la stanza è chiusa: un po' di luce diffusa dal davanti (neon), così i volti e le scrivanie si leggono
  const fill = new THREE.PointLight(0xfff4e0, 3.2, 14, 1.2); fill.position.set(0, 1.7, 4.4); scene.add(fill);

  const plaster = await matTex('intonaco_bianco', [1, 1], { soft: ST.soft });
  const tint = (hex) => surf({ map: plaster, color: new THREE.Color(hex) });
  const ptex = (fn, ramp, size = 16, rep = [1, 1]) => { const t = pixelTexture(size, (x, y) => [ramp, fn(x, y)]); t.repeat.set(...rep); return surf({ map: t }); };
  const floorM = ptex((x, y) => 0.62 + (x % 16 === 0 || y % 16 === 0 ? -0.22 : 0) + 0.1 * (hash(x, y, 5) - 0.5), 'pietra', 32, [6, 9]);
  const legno = ptex((x, y) => 0.55 + 0.1 * Math.sin(y * 0.7 + Math.sin(x * 0.4) * 2), 'legno');
  const legnoS = ptex((x, y) => 0.3 + 0.1 * Math.sin(y * 0.8 + x * 0.2), 'legno');
  const muro = tint(DIR ? '#dcc49a' : '#f4ead0'), basso = tint(DIR ? '#8a4a2c' : '#5f9c8c');

  let davanti = false;                                          // oggetti segnati "davanti": coprono Alex (Bibbia 2.12)
  const put = (geo, mat, x, y, z, { ry = 0, rx = 0, rz = 0, cast = true, parent = scene } = {}) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
    m.castShadow = cast; m.receiveShadow = true; if (davanti) m.userData.davanti = true; parent.add(m); return m;
  };
  const box = (w, h, d, mat, x, y, z, o) => put(new THREE.BoxGeometry(w, h, d), mat, x, y + h / 2, z, o);
  const cyl = (rt, rb, h, mat, x, y, z, seg = 14, o) => put(new THREE.CylinderGeometry(rt, rb, h, seg), mat, x, y + h / 2, z, o);
  const ball = (r, mat, x, y, z, o) => put(new THREE.SphereGeometry(r, 10, 8), mat, x, y, z, o);
  const anim = [];

  // ------------------------------------------------------------ guscio: finestra a sinistra (fondo), porta a destra
  const F = { a0: -2.75, a1: -0.95, y0: 1.0, y1: 2.4 }, D = { a0: 1.85, a1: 2.8, y0: 0, y1: 2.2 };
  box(2 * RW, 0.1, Z1 - Z0, floorM, 0, -0.1, (Z0 + Z1) / 2, { cast: false });
  const soffT = ptex((x, y) => (x % 16 === 0 || y % 16 === 0 ? 0.3 : hash(x, y, 9) > 0.96 ? 0.46 : 0.6), 'pietra', 32, [5, 8]).map;
  const soff = new THREE.MeshBasicMaterial({ map: soffT, color: new THREE.Color(DIR ? '#c8a888' : '#c8c4b8') }), soffC = soff.color.clone();
  put(new THREE.PlaneGeometry(2 * RW + 0.4, Z1 - Z0 + 0.4), soff, 0, RH, (Z0 + Z1) / 2, { rx: Math.PI / 2, cast: false });
  live.push((t) => soff.color.copy(soffC).multiplyScalar(0.35 + 0.65 * fx('neon', t, 1)));
  const wz = (a0, a1, y0, y1) => {                               // pezzo della parete di fondo, zoccolo verde sotto 1 m
    if (y0 < 1 && y1 > 0) box(a1 - a0, Math.min(1, y1) - y0, 0.14, basso, (a0 + a1) / 2, y0, Z0);
    if (y1 > 1) box(a1 - a0, y1 - Math.max(1, y0), 0.14, muro, (a0 + a1) / 2, Math.max(1, y0), Z0);
  };
  wz(-RW, F.a0, 0, RH); wz(F.a0, F.a1, 0, F.y0); wz(F.a0, F.a1, F.y1, RH); wz(F.a1, D.a0, 0, RH); wz(D.a0, D.a1, D.y1, RH); wz(D.a1, RW, 0, RH);
  for (const s of [-1, 1]) { box(0.14, 1, Z1 - Z0, basso, s * RW, 0, (Z0 + Z1) / 2); box(0.14, RH - 1, Z1 - Z0, muro, s * RW, 1, (Z0 + Z1) / 2); }
  box(2 * RW, RH, 0.14, muro, 0, 0, Z1);
  box(F.a0 + RW, 0.05, 0.18, legnoS, (F.a0 - RW) / 2, 1, Z0, { cast: false }); box(D.a0 - F.a1, 0.05, 0.18, legnoS, (D.a0 + F.a1) / 2, 1, Z0, { cast: false });
  for (const s of [-1, 1]) box(0.18, 0.05, Z1 - Z0, legnoS, s * RW, 1, (Z0 + Z1) / 2, { cast: false });
  // finestra: telaio, davanzale, veneziana mezza alzata
  const tel = col('#f4efe2'), fw = F.a1 - F.a0, fm = (F.a0 + F.a1) / 2;
  for (const y of [F.y0 - 0.03, F.y1 - 0.03]) box(fw + 0.1, 0.07, 0.2, tel, fm, y, Z0);
  for (const x of [F.a0, fm, F.a1]) box(0.06, F.y1 - F.y0, 0.18, tel, x, F.y0, Z0);
  box(fw + 0.3, 0.05, 0.36, legno, fm, F.y0 - 0.08, Z0 + 0.12);
  for (let i = 0; i < 6; i++) box(fw - 0.06, 0.018, 0.07, tel, fm, F.y1 - 0.06 - i * 0.07, Z0 + 0.1, { rx: 0.5 });
  // porta dell'ufficio del capo: legno scuro lucido, targa dorata, maniglia
  box(D.a1 - D.a0, D.y1, 0.08, legnoS, (D.a0 + D.a1) / 2, 0, Z0);
  for (const y of [0.25, 1.2]) box(0.62, 0.75, 0.03, col('#5a2c18'), (D.a0 + D.a1) / 2, y, Z0 + 0.05);
  for (const x of [D.a0, D.a1]) box(0.09, D.y1 + 0.05, 0.2, col('#4a2414'), x, 0, Z0);
  box(D.a1 - D.a0 + 0.18, 0.1, 0.2, col('#4a2414'), (D.a0 + D.a1) / 2, D.y1, Z0);
  box(0.3, 0.09, 0.02, col('#e8b83c'), (D.a0 + D.a1) / 2, 1.98, Z0 + 0.08); ball(0.045, col('#e8b83c'), D.a0 + 0.14, 1.05, Z0 + 0.1);

  // ------------------------------------------------------------ fuori: cortile, capannone, colline, auto del titolare
  box(60, 0.1, 50, col('#c4b496'), 0, -0.14, Z0 - 25, { cast: false });
  box(14, 4.4, 5, tint('#e8c890'), -11, -0.1, Z0 - 21); box(14.4, 0.4, 5.4, col('#b4583a'), -11, 4.2, Z0 - 21);
  for (let i = 0; i < 5; i++) box(1.5, 1.0, 0.1, col('#5a86a8'), -16.4 + i * 2.7, 2.5, Z0 - 18.45);
  for (let i = 0; i < 9; i++) { const b = ball(7 + 3 * hash(i, 1, 2), col(['#5c8c3c', '#6fa048', '#4c7c38'][i % 3]), -34 + i * 8, -2.5, Z0 - 46 - 6 * hash(i, 2, 2)); b.scale.set(1.5, 0.8, 1); }
  for (let i = 0; i < 5; i++) { const x = -4.5 + i * 2.4; cyl(0.1, 0.13, 1.4, legnoS, x, 0, Z0 - 17); const b = ball(1.0, col('#3f7a34'), x, 2.2, Z0 - 17); b.scale.set(1, 0.85, 1); }
  if (spec.auto) {
    const { g } = suvOf(suv(col, glowM)); g.position.set(spec.auto.x, 0, spec.auto.z); g.rotation.order = 'YXZ'; g.rotation.y = spec.auto.ry || 0; scene.add(g);
    live.push((t) => { const a = fx('auto', t, null); if (a) { g.position.set(a[0], 0, a[1]); g.rotation.y = a[2]; g.rotation.x = a[3] || 0; } });
    g.traverse(o => { if (o.isMesh) o.castShadow = false; });
    const L = new THREE.PointLight(0xffd890, 0, 16, 1.0); L.position.set(spec.auto.x + 1, 5, spec.auto.z + 3.5); L.userData = { practical: 'lamp', base: 26 }; scene.add(L);   // lampione del cortile
  }
  if (spec.panda) { const { g } = suvOf(utilitaria(col, glowM, '#f0d890')); g.position.set(-5.2, 0, Z0 - 8); g.rotation.y = 0.5; scene.add(g); }

  // ------------------------------------------------------------ orologio grande (l'altro protagonista)
  const [hh, mm] = spec.ora || [17, 0];
  if (!DIR) {
    const ox = 0.45, oy = 2.38, oz = Z0 + 0.1;
    cyl(0.37, 0.37, 0.06, col('#7a2418'), ox, oy - 0.03, oz, 28, { rx: Math.PI / 2 });
    cyl(0.32, 0.32, 0.03, glowM('#efe2c4'), ox, oy - 0.015, oz + 0.035, 28, { rx: Math.PI / 2, cast: false });
    for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; box(i % 3 ? 0.022 : 0.042, i % 3 ? 0.045 : 0.075, 0.01, glowM('#2a1a18'), ox + Math.sin(a) * 0.265, oy + Math.cos(a) * 0.265 - (i % 3 ? 0.02 : 0.035), oz + 0.055, { rz: -a, cast: false }); }
    const lancetta = (len, w, ang, c, dz) => { const g = new THREE.Group(); g.position.set(ox, oy, oz + 0.06 + dz); g.rotation.z = -ang; scene.add(g); box(w, len, 0.008, glowM(c), 0, -0.03, 0, { parent: g, cast: false }); return g; };
    const lo = lancetta(0.19, 0.05, ((hh % 12) + mm / 60) * Math.PI / 6, '#2a1a18', 0);
    const lm = lancetta(0.28, 0.036, mm * Math.PI / 30, '#2a1a18', 0.008);
    const sec = lancetta(0.28, 0.01, 0, '#d23424', 0.016);
    anim.push((tt) => { sec.rotation.z = -Math.floor(tt * 2) / 2 * Math.PI / 30 * (60 / P); });   // un giro ogni loop, a scatti di un battito
    live.push((t) => { const m = fx('ora', t, null); if (m !== null) { lo.rotation.z = -(m / 720) * 2 * Math.PI; lm.rotation.z = -(m / 60) * 2 * Math.PI; } });
    ball(0.026, col('#d23424'), ox, oy, oz + 0.085);
  }
  // ritratto del fondatore (dipinto in Python): cornice d'oro
  const quadro = async (url, x, y, w, h) => {
    box(w + 0.16, h + 0.16, 0.05, col('#c8902c'), x, y - 0.08, Z0 + 0.09); box(w + 0.06, h + 0.06, 0.02, col('#6a3c14'), x, y - 0.03, Z0 + 0.12);
    if (!url) return;
    const img = new Image(); img.src = url; await img.decode();
    const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height; cv.getContext('2d').drawImage(img, 0, 0);
    const t = new THREE.CanvasTexture(cv); t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; t.colorSpace = THREE.NoColorSpace;
    put(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t }), x, y + h / 2, Z0 + 0.135, { cast: false });
  };
  if (DIR) await quadro(spec.ritratto, 0.35, 1.45, 0.85, 1.05); else await quadro(spec.ritratto, 1.32, 1.5, 0.5, 0.62);

  // ------------------------------------------------------------ mobili
  const sedia = (x, z, ry = 0, c = '#34507c') => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g); const o = { parent: g };
    for (let i = 0; i < 5; i++) box(0.05, 0.05, 0.3, col('#2a2a30'), Math.sin(i * 1.257) * 0.14, 0.03, Math.cos(i * 1.257) * 0.14, { parent: g, ry: i * 1.257 });
    cyl(0.03, 0.03, 0.38, col('#50505a'), 0, 0.06, 0, 8, o); box(0.48, 0.09, 0.46, col(c), 0, 0.44, 0, o);
    box(0.05, 0.3, 0.04, col('#2a2a30'), 0, 0.5, -0.24, o); box(0.46, 0.5, 0.08, col(c), 0, 0.66, -0.25, o);
  };
  const fogli = (x, y, z, n, s = 1) => { for (let i = 0; i < n; i++) box(0.23 * s, 0.022, 0.31 * s, col(i % 5 === 4 ? '#e8c860' : i % 7 === 3 ? '#e09070' : '#fbf6e8'), x + 0.025 * (hash(i, x * 9, 3) - 0.5), y + i * 0.023, z + 0.025 * (hash(i, z * 9, 4) - 0.5), { ry: 0.25 * (hash(i, 5, x * 7) - 0.5) }); };
  const monitor = (x, y, z, ry) => {                             // tubo catodico beige visto da dietro o di lato
    const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; scene.add(g); const o = { parent: g };
    box(0.26, 0.04, 0.24, col('#cfc3a4'), 0, 0, 0, o); box(0.44, 0.37, 0.1, col('#e4d9bc'), 0, 0.05, 0.12, o); box(0.34, 0.29, 0.24, col('#d6caaa'), 0, 0.08, -0.04, o);
    const s = put(new THREE.PlaneGeometry(0.35, 0.27), glowM('#7fc4d8'), 0, 0.235, 0.172, { parent: g, cast: false });
    for (let i = 0; i < 4; i++) put(new THREE.PlaneGeometry(0.2 - 0.03 * i, 0.02), glowM('#e8f8f8'), -0.05, 0.31 - i * 0.05, 0.174, { parent: g, cast: false });
    for (let i = 0; i < 4; i++) box(0.2, 0.012, 0.01, col('#8a7e64'), 0, 0.17 + i * 0.04, -0.165, o);
    return s;
  };
  const scrivania = (x, z, w = 1.7, d = 0.75, top = legno, h = 0.76) => {
    box(w, 0.05, d, top, x, h - 0.05, z); box(w - 0.12, 0.5, 0.03, col(DIR ? '#5a2c18' : '#8fb0a4'), x, 0.2, z + d / 2 - 0.08);
    for (const s of [-1, 1]) box(0.05, h - 0.05, d - 0.08, col(DIR ? '#4a2414' : '#6a6a70'), x + s * (w / 2 - 0.05), 0, z);
    return h;
  };
  const telefono = (x, y, z, c = '#b8302c') => { box(0.2, 0.06, 0.18, col(c), x, y, z); box(0.24, 0.045, 0.06, col(c), x, y + 0.07, z - 0.04); for (const s of [-1, 1]) ball(0.036, col(c), x + s * 0.1, y + 0.085, z - 0.04); };

  if (!DIR) {
    // scrivania di Alex (0, 0): lui sta dietro, a z = -0.75, e guarda la camera
    davanti = true;
    const y = scrivania(0, 0);
    monitor(-0.56, y, -0.02, Math.PI - 0.5);
    const n = Math.round(4 + 22 * (spec.carte ?? 0.25));
    fogli(0.62, y, 0.05, n); if ((spec.carte ?? 0.25) > 0.5) fogli(0.34, y, 0.16, Math.round(n * 0.45));
    cyl(0.045, 0.04, 0.1, col('#e8432c'), 0.16, y, 0.2); box(0.16, 0.03, 0.05, col('#2a2a30'), -0.14, y, 0.24);
    if (FR.pila) {                                            // pila di pratiche che piomba sulla scrivania: fr.pila = altezza da terra della caduta (0 = appoggiata)
      const pf = new THREE.Group(); scene.add(pf);
      for (let i = 0; i < 17; i++) box(0.25, 0.024, 0.33, col(i % 5 === 4 ? '#e8c860' : i % 7 === 3 ? '#e09070' : '#fbf6e8'), 0.03 * (hash(i, 2, 3) - 0.5), i * 0.025, 0.03 * (hash(i, 4, 4) - 0.5), { ry: 0.3 * (hash(i, 5, 7) - 0.5), parent: pf });
      live.push((t) => { const v = fx('pila', t, 9); pf.visible = v < 5; pf.position.set(0.31, y + v, 0.12); });
    }
    davanti = false;
    sedia(0, -1.05, 0);
    // pianta degli anni: da germoglio ad albero
    const p = spec.pianta ?? 0.25, px = -1.25, pz = -0.35, a = 0.25 + 1.5 * p;
    cyl(0.17, 0.12, 0.28, col('#c0603a'), px, 0, pz); cyl(0.15, 0.15, 0.02, col('#4a2c18'), px, 0.27, pz);
    const pg = new THREE.Group(); pg.position.set(px, 0.28, pz); scene.add(pg); live.push((t) => pg.scale.setScalar(fx('crescita', t, 1)));   // la pianta spunta (gli anni volano)
    cyl(0.018 + 0.03 * p, 0.03 + 0.035 * p, a, legnoS, 0, 0, 0, 8, { parent: pg });
    for (let i = 0; i < 4 + Math.round(16 * p); i++) { const t = i * 2.4, r = (0.08 + 0.36 * p) * (0.4 + 0.6 * hash(i, 3, 3)); const b = ball(0.07 + 0.15 * p, col(['#3f7a34', '#5c9c40', '#2f6430'][i % 3]), Math.cos(t) * r, 0.02 + a + (0.55 * p + 0.06) * (hash(i, 7, 1) - 0.25), Math.sin(t) * r, { parent: pg }); b.scale.y = 0.7; }
    // scrivania del collega (ordinatissima) e una terza, dietro
    let yy = scrivania(-1.75, -2.35, 1.4, 0.65); monitor(-2.15, yy, -2.35, Math.PI - 0.35); fogli(-1.3, yy, -2.3, 6); cyl(0.04, 0.035, 0.09, col('#3a68a8'), -1.65, yy, -2.2); sedia(-1.75, -3.2, 0, '#8a3a2c');
    yy = scrivania(1.55, -2.5, 1.3, 0.65); monitor(1.9, yy, -2.5, Math.PI + 0.35); fogli(1.25, yy, -2.45, 9); telefono(1.55, yy, -2.35, '#3c4458'); sedia(1.55, -3.35, 0);
    // schedari con raccoglitori colorati
    for (let i = 0; i < 2; i++) { const x = -0.35 + i * 0.52; box(0.48, 1.25, 0.5, col('#8c98a0'), x, 0, Z0 + 0.34); for (let k = 0; k < 3; k++) { box(0.42, 0.34, 0.02, col('#a4b0b8'), x, 0.08 + k * 0.4, Z0 + 0.6); box(0.14, 0.03, 0.03, col('#50585e'), x, 0.28 + k * 0.4, Z0 + 0.62); } }
    for (let i = 0; i < 9; i++) box(0.075, 0.32, 0.26, col(['#c4402c', '#2f6bb8', '#e8b83c', '#3a8a4a'][i % 4]), -0.5 + i * 0.09, 1.25, Z0 + 0.32);
    { const L = new THREE.PointLight(0x8fd8ff, 0, 5, 1.2); L.position.set(-0.35, 1.25, -0.45); scene.add(L); live.push((t) => { L.intensity = 6 * fx('schermo', t, 0); }); }   // luce del monitor di notte
    // timbratrice a destra: scatola, fessura, cartellini, lucina
    const tx = RW - 0.14, tz = -1.3;
    { const g = new THREE.Group(); g.position.set(tx, 0, tz); scene.add(g); const o = { parent: g }, X = { parent: g, rz: Math.PI / 2, cast: false };
      box(0.16, 0.52, 0.38, col('#56616c'), 0, 1.15, 0, o); box(0.17, 0.05, 0.4, col('#3c4650'), 0, 1.65, 0, o); box(0.02, 0.2, 0.32, col('#76838e'), -0.085, 1.42, 0, o);
      put(new THREE.CylinderGeometry(0.095, 0.095, 0.02, 20), col('#c8902c'), -0.1, 1.53, 0, X); put(new THREE.CylinderGeometry(0.08, 0.08, 0.02, 20), glowM('#fff6e0'), -0.106, 1.53, 0, X);
      for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; box(0.006, 0.014, 0.008, col('#2a1a18'), -0.118, 1.523 + 0.064 * Math.cos(a), 0.064 * Math.sin(a), o); }
      const lan = (len, w, m) => { const q = new THREE.Group(); q.position.set(-0.121, 1.53, 0); q.rotation.x = m; g.add(q); box(0.005, len, w, col('#2a1a18'), 0, 0, 0, { parent: q, cast: false }); return q; };
      const l1 = lan(0.045, 0.012, 0), l2 = lan(0.064, 0.008, 0), ora = (m) => { l1.rotation.x = (m / 720) * 2 * Math.PI; l2.rotation.x = (m / 60) * 2 * Math.PI; }; ora(hh * 60 + mm);
      box(0.1, 0.03, 0.26, col('#76838e'), -0.13, 1.14, 0, o); box(0.022, 0.17, 0.26, col('#8f9ba6'), -0.18, 1.14, 0, o); box(0.075, 0.012, 0.22, col('#14161c'), -0.13, 1.2, 0, o);   // bocca: il cartellino scende dietro il labbro
      for (const s of [-1, 1]) box(0.1, 0.17, 0.02, col('#76838e'), -0.13, 1.14, s * 0.12, o); for (const s of [-1, 1]) for (const y of [1.18, 1.62]) ball(0.009, col('#d4dade'), -0.09, y, s * 0.165, o);
      const luce = new THREE.MeshBasicMaterial({ color: new THREE.Color('#e8432c') }), rosso = new THREE.Color('#e8432c'), verde = new THREE.Color('#58e070');
      ball(0.018, luce, -0.1, 1.37, 0.12, { parent: g, cast: false }); box(0.012, 0.03, 0.07, col('#e8b83c'), -0.1, 1.36, -0.1, o);
      const card = new THREE.Group(); g.add(card); const q = { parent: card, cast: false };
      box(0.008, 0.26, 0.15, col('#fbf0cc'), 0, 0, 0, q); box(0.01, 0.035, 0.15, col('#c4402c'), 0, 0.2, 0, q); for (let i = 0; i < 5; i++) box(0.01, 0.008, 0.12, col('#a89c80'), 0, 0.03 + i * 0.03, 0, q);
      live.push((t) => { const m = fx('ora', t, null); if (m !== null) ora(m); const c = fx('card', t, null); card.visible = c !== null; if (c !== null) card.position.set(-0.135, 1.42 - 0.26 * c, 0);
        luce.color.copy(fx('verde', t, 0) ? verde : rosso); g.position.y = -0.012 * fx('colpo', t, 0); }); }
    box(0.06, 0.6, 0.5, legnoS, tx + 0.03, 1.1, tz - 0.62); for (let r = 0; r < 4; r++) for (let q = 0; q < 3; q++) box(0.02, 0.1, 0.1, col('#f8ecc8'), tx - 0.02, 1.15 + r * 0.13, tz - 0.78 + q * 0.16);
    // dettagli: post-it sul monitor, portapenne, spillatrice, termosifone, bacheca, estintore, attaccapanni, felce, ventilatore, sirena
    { davanti = true; for (let i = 0; i < 3; i++) box(0.07, 0.07, 0.008, col(['#f8e060', '#f49ab0', '#8ad8a0'][i]), -0.68 + i * 0.1, y + 0.33 - 0.05 * (i % 2), -0.2 + 0.055 * i + 0.27, { ry: -0.5, rz: 0.12 * (i - 1), cast: false });
      cyl(0.045, 0.04, 0.11, col('#34507c'), -0.2, y, 0.02); for (let i = 0; i < 4; i++) cyl(0.007, 0.007, 0.17, col(['#e8b83c', '#c4402c', '#3a8a4a', '#2a2a30'][i]), -0.22 + i * 0.014, y + 0.02, 0.02, 5, { rz: 0.16 * (i - 1.5) });
      box(0.05, 0.035, 0.15, col('#c4402c'), 0.36, y, 0.02, { ry: 0.6 }); davanti = false; }
    for (let i = 0; i < 11; i++) box(0.09, 0.62, 0.09, col('#e8dcc4'), -2.4 + i * 0.115, 0.14, Z0 + 0.16);
    box(0.05, 0.9, 1.3, legno, -RW + 0.1, 1.35, -2.2); box(0.03, 0.78, 1.18, col('#c89058'), -RW + 0.13, 1.41, -2.2); for (let i = 0; i < 9; i++) box(0.012, 0.2, 0.16, col(['#fbf6e8', '#f8e060', '#8ac4e8', '#f4a890'][i % 4]), -RW + 0.15, 1.48 + 0.27 * (i % 3), -2.62 + 0.38 * Math.floor(i / 3) + 0.05 * (i % 2), { rx: 0.14 * (hash(i, 2, 8) - 0.5) });
    cyl(0.075, 0.075, 0.42, col('#d23424'), RW - 0.2, 0.75, -3.5); cyl(0.03, 0.05, 0.1, col('#2a2a30'), RW - 0.2, 1.17, -3.5);
    cyl(0.025, 0.025, 1.75, legnoS, 1.5, 0, Z0 + 0.35); cyl(0.17, 0.2, 0.04, legnoS, 1.5, 0, Z0 + 0.35); for (const s of [-1, 1]) box(0.2, 0.03, 0.03, legnoS, 1.5 + s * 0.09, 1.62, Z0 + 0.35, { rz: s * 0.5 }); box(0.26, 0.62, 0.14, col('#8a5a34'), 1.66, 0.98, Z0 + 0.38); box(0.07, 0.75, 0.06, col('#c4402c'), 1.36, 0.88, Z0 + 0.42);
    cyl(0.1, 0.07, 0.13, col('#e8dcc4'), 0.36, 1.25, Z0 + 0.32); for (let i = 0; i < 9; i++) { const a = i * 0.7; box(0.035, 0.012, 0.24, col(i % 2 ? '#4c8c3c' : '#6fa848'), 0.36 + Math.sin(a) * 0.1, 1.4 + 0.02 * (i % 3), Z0 + 0.34 + Math.cos(a) * 0.08, { ry: a, rx: 0.5 }); }
    { const g = new THREE.Group(); g.position.set(0, RH - 0.32, -1.5); scene.add(g); cyl(0.02, 0.02, 0.3, col('#50505a'), 0, 0.02, 0, 8, { parent: g }); cyl(0.1, 0.08, 0.1, col('#c8902c'), 0, -0.06, 0, 14, { parent: g });
      const pale = new THREE.Group(); g.add(pale); for (let i = 0; i < 4; i++) { const q = new THREE.Group(); q.rotation.y = i * Math.PI / 2; pale.add(q); box(0.16, 0.015, 0.62, legnoS, 0, 0, 0.42, { parent: q, rz: 0.14, cast: false }); }
      anim.push((tt) => { pale.rotation.y = tt / P * 2 * Math.PI * 4; }); }
    { const sx = -0.72, sy = 2.62, vetro = new THREE.MeshBasicMaterial({ color: new THREE.Color('#7a1c18') }), sp = new THREE.Color('#7a1c18'), ac = new THREE.Color('#ff5a3c');   // sirena sopra la finestra
      box(0.2, 0.05, 0.14, col('#3c4650'), sx, sy - 0.05, Z0 + 0.14); cyl(0.07, 0.085, 0.13, vetro, sx, sy, Z0 + 0.14, 14, { cast: false }); ball(0.07, vetro, sx, sy + 0.13, Z0 + 0.14, { cast: false });
      const L = new THREE.PointLight(0xff3018, 0, 16, 1.0); L.position.set(sx + 0.2, 2.4, -3.0); scene.add(L); const L2 = new THREE.PointLight(0xff3018, 0, 12, 1.0); L2.position.set(0, 2.4, 1.5); scene.add(L2);
      live.push((t) => { const v = fx('sirena', t, 0); L.intensity = 9 * v; L2.intensity = 5 * v; vetro.color.copy(sp).lerp(ac, v); }); }
    if (VERO) for (let i = 0; i < 6; i++) {                     // vapore del caffè: ricciolo che sale e svanisce
      const m = new THREE.MeshBasicMaterial({ color: 0xfffaf0, transparent: true, opacity: 0, depthWrite: false }), b = put(new THREE.PlaneGeometry(0.035, 0.035), m, 0.16, y, 0.2, { cast: false });
      anim.push((tt) => { const u = (tt / 2 + i / 6) % 1; b.position.set(0.16 + 0.025 * Math.sin(u * 7 + i), y + 0.12 + 0.28 * u, 0.2); b.scale.setScalar(0.7 + 1.3 * u); m.opacity = 0.5 * Math.sin(Math.PI * u); }); }
    // boccione dell'acqua e cestino
    box(0.32, 0.95, 0.32, col('#eef0ee'), 2.6, 0, -0.35); cyl(0.13, 0.14, 0.36, col('#6fb4dc'), 2.6, 0.97, -0.35); ball(0.05, col('#3a78b8'), 2.44, 0.75, -0.35);
    cyl(0.15, 0.11, 0.3, col('#3c4458'), 1.1, 0, 0.1); for (let i = 0; i < 4; i++) ball(0.06, col('#fbf6e8'), 1.1 + 0.07 * Math.cos(i * 1.6), 0.31, 0.1 + 0.07 * Math.sin(i * 1.6));
    // calendario (senza scritte): griglia con un giorno cerchiato
    box(0.46, 0.56, 0.02, col('#fbf6e8'), -0.42, 1.95, Z0 + 0.09); box(0.46, 0.16, 0.025, col('#4a90b8'), -0.42, 2.35, Z0 + 0.09); for (let r = 0; r < 4; r++) for (let q = 0; q < 6; q++) box(0.04, 0.045, 0.01, col(q === 5 ? '#d23424' : '#a8a090'), -0.6 + q * 0.072, 2.02 + r * 0.08, Z0 + 0.105);
  } else {
    // direzione: scrivania enorme, poltrona di pelle, trofei, modellino di barca, mappamondo
    davanti = true;
    const y = scrivania(0, -1.35, 2.3, 0.9, legnoS, 0.8);
    telefono(-0.8, y, -1.3); box(0.5, 0.012, 0.36, col('#2f6b3e'), 0, y, -1.2); cyl(0.03, 0.03, 0.12, col('#e8b83c'), 0.45, y, -1.15);
    // modellino dello yacht
    { const g = new THREE.Group(); g.position.set(0.72, y, -1.3); g.rotation.y = -0.15; g.scale.setScalar(1.25); scene.add(g); live.push((t) => { g.rotation.z = fx('barca', t, 0); g.position.y = y + 0.035 * Math.abs(fx('barca', t, 0)) * 4; }); const o = { parent: g }; box(0.5, 0.03, 0.14, legno, 0, 0, 0, o); const w = col('#fbf6e8'), scafo = new THREE.Shape(); scafo.moveTo(-0.25, 0.14); scafo.lineTo(-0.23, 0.04); scafo.lineTo(0.17, 0.04); scafo.lineTo(0.32, 0.16); scafo.lineTo(-0.25, 0.14);
      put(new THREE.ExtrudeGeometry(scafo, { depth: 0.12, bevelEnabled: false }), col('#2f6bb8'), 0, 0, -0.06, o); box(0.5, 0.015, 0.13, w, 0.0, 0.14, 0, o);
      box(0.28, 0.06, 0.1, w, -0.05, 0.155, 0, o); box(0.24, 0.025, 0.104, col('#1c2c48'), -0.04, 0.175, 0, o); box(0.17, 0.05, 0.08, w, -0.08, 0.215, 0, o); box(0.14, 0.02, 0.084, col('#1c2c48'), -0.07, 0.235, 0, o);
      box(0.012, 0.13, 0.012, w, -0.12, 0.26, 0, o); box(0.05, 0.035, 0.006, col('#d23424'), -0.15, 0.35, 0, o); }
    davanti = false;
    box(0.72, 0.85, 0.16, col('#7a2418'), 0, 0.55, -2.75); box(0.66, 0.14, 0.5, col('#8a2c1c'), 0, 0.42, -2.45); for (const s of [-1, 1]) box(0.1, 0.25, 0.5, col('#7a2418'), s * 0.36, 0.5, -2.45);
    box(1.0, 1.9, 0.4, legnoS, -2.5, 0, -1.9, { ry: Math.PI / 2 }); for (let k = 0; k < 4; k++) { box(0.02, 0.03, 0.9, legno, -2.28, 0.35 + k * 0.42, -1.9); for (let i = 0; i < 7; i++) box(0.05, 0.28, 0.09, col(['#7a1c28', '#2f6b3e', '#c8a040', '#34507c'][(i + k) % 4]), -2.27, 0.4 + k * 0.42, -2.25 + i * 0.12); }
    for (let i = 0; i < 3; i++) { const x = 1.5 + 0.0 * i, z = -3.9 + i * 0.4; box(0.12, 0.08, 0.12, col('#4a2414'), 2.75, 1.05, z); cyl(0.07, 0.03, 0.16, col('#e8b83c'), 2.75, 1.13, z); ball(0.05, col('#f8d860'), 2.75, 1.32, z); }
    box(0.4, 1.05, 1.5, legnoS, 2.8, 0, -3.5);
    // parete dietro la camera (si vede nei controcampi su Alex): porta, libreria, quadri di mare, pianta
    { const zz = Z1 - 0.1; box(0.95, 2.2, 0.08, legnoS, -1.35, 0, zz); for (const y of [0.25, 1.2]) box(0.62, 0.75, 0.03, col('#5a2c18'), -1.35, y, zz - 0.05); ball(0.045, col('#e8b83c'), -1.0, 1.05, zz - 0.1); for (const s of [-1, 1]) box(0.09, 2.25, 0.16, col('#4a2414'), -1.35 + s * 0.52, 0, zz); box(1.13, 0.1, 0.16, col('#4a2414'), -1.35, 2.2, zz);
      box(1.5, 2.1, 0.35, legnoS, 1.7, 0, zz - 0.1); for (let k = 0; k < 4; k++) { box(1.4, 0.03, 0.04, legno, 1.7, 0.4 + k * 0.45, zz - 0.29); for (let i = 0; i < 12; i++) box(0.085, 0.26 + 0.07 * hash(i, k, 2), 0.05, col(['#7a1c28', '#2f6b3e', '#c8a040', '#34507c', '#d8c8a0'][Math.floor(hash(i, k, 6) * 5)]), 1.1 + i * 0.108, 0.43 + k * 0.45, zz - 0.3); }
      for (const [x, y, w, h] of [[0.1, 1.5, 0.9, 0.6]]) { box(w + 0.12, h + 0.12, 0.05, col('#c8902c'), x, y - 0.06, zz); box(w, h, 0.02, col('#7cc0e0'), x, y, zz - 0.04); box(w, h * 0.45, 0.02, col('#2f6bb8'), x, y, zz - 0.05); box(0.3, 0.05, 0.02, col('#fbf6e8'), x, y + 0.24, zz - 0.065); box(0.02, 0.2, 0.02, col('#fbf6e8'), x, y + 0.28, zz - 0.065); }
      cyl(0.17, 0.12, 0.3, col('#c0603a'), -0.35, 0, zz - 0.3); for (let i = 0; i < 9; i++) { const b = ball(0.16, col(['#3f7a34', '#5c9c40', '#2f6430'][i % 3]), -0.35 + 0.17 * Math.cos(i * 2.4), 0.5 + i * 0.07, zz - 0.3 + 0.12 * Math.sin(i * 2.4)); b.scale.y = 0.7; } }
    box(3.2, 0.012, 2.2, col('#9a2c20'), 0, 0, 0.1, { cast: false }); box(2.9, 0.014, 1.9, col('#c8502c'), 0, 0, 0.1, { cast: false }); box(2.5, 0.016, 1.5, col('#7a2018'), 0, 0, 0.1, { cast: false });
  }
  // neon al soffitto
  for (const z of [-2.6, 0.4]) for (const x of [-1.3, 1.3]) {
    box(0.22, 0.05, 1.3, col('#e8e4d4'), x, RH - 0.06, z, { cast: false }); const nm = glowM('#fffbe8'), nk = hash(Math.round(x * 10), Math.round(z * 10), 3); box(0.1, 0.03, 1.2, nm, x, RH - 0.1, z, { cast: false });
    live.push((t) => { const v = fx('neon', t, 1); nm.color.set('#fffbe8').multiplyScalar(v > 0.999 ? 1 : 0.3 + 0.7 * (v > nk * 0.8 ? v : 0)); });
    const L = new THREE.PointLight(0xfff0c8, 0, 7, 1.6); L.position.set(x, RH - 0.3, z); L.userData = { practical: 'lamp', base: 5 }; scene.add(L); live.push((t) => { L.userData.base = 5 * fx('neon', t, 1); });
  }

  // raggi di sole dalla finestra e pulviscolo (solo di giorno: spec.raggi 0..1)
  if (VERO && spec.raggi) {
    for (let i = 0; i < 4; i++) {
      const x = F.a0 + 0.25 + i * 0.44, g = new THREE.BufferGeometry(), v = [x, F.y1 - 0.45, Z0 + 0.12, x + 0.3, F.y1 - 0.45, Z0 + 0.12, x + 1.5, 0.02, -1.0, x + 0.95, 0.02, -1.0];
      g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
      const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: new THREE.Color(spec.raggiCol || '#ffe8a8'), transparent: true, opacity: 0.16 * spec.raggi, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); scene.add(m);
    }
    for (let i = 0; i < 26; i++) { const m = put(new THREE.PlaneGeometry(0.014, 0.014), glowM('#fff0c0'), 0, 0, 0, { cast: false }), a = hash(i, 1, 4), b = hash(i, 2, 4), c = hash(i, 3, 4);
      anim.push((tt) => { const w = 2 * Math.PI * tt / P; m.position.set(-2.3 + 2.2 * a + 0.12 * Math.sin(w + i), 0.5 + 1.5 * b + 0.1 * Math.sin(w * 2 + i * 2), -3.9 + 2.6 * c); }); }
  }

  const cam = spec.cam || SHOT, T = (t) => ((t % P) + P) % P;
  function update(t, tau) {
    aim(camera, spec.camShots ? spec.camShots[Math.min(spec.camShots.length - 1, Math.max(0, Math.floor(t)))] : cam);
    for (const f of anim) f(T(tau));
    for (const f of live) f(t);
    fill.intensity = 3.2 * (0.25 + 0.75 * fx('neon', t, 1));
  }
  return { scene, camera, anchors: {}, interior: true, update,
    post: { fogColor: [0.9, 0.85, 0.78], fogNear: 60, fogFar: 300, fogSteps: 4, fogMax: 0.2, sat: 1.05, ditherBias: 0.5 } };
}

function suvOf(r) { return r.isObject3D ? { g: r } : r.g ? r : { g: r.group || r.auto }; }

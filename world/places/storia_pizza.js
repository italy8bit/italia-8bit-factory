// THE HISTORY OF PIZZA: un UNICO mondo 3D (stile v3) per il video "The history of pizza".
// Come Santa Lucia: tutti i luoghi del racconto stanno in un solo file, ognuno a grandezza vera, ognuno nella sua
// "zona" del mondo (lontane tra loro: la nebbia nasconde le altre). La camera salta da un luogo all'altro (stacchi).
//   PIZZERIA (origine 0,0,0): pizzeria napoletana di oggi, di sera. Forno a cupola col mosaico rosso e l'arco della
//         bocca giallo, fuoco a sinistra, legna sotto; banco di marmo infarinato con le pizze in fila e le ciotole;
//         piastrelle blu a mezza parete, pavimento a cementine, panca gialla, lampade a globo, palma.
//         Scene: hook, UNESCO, loop.
// (prossimi: GAETA 997, NAPOLI del '700 e del 1889, il BASSO del dopoguerra, il RISTORANTE del 1962 in Ontario, il plastico)
// Niente scritte nel mondo: barattoli, sacchi e lattine senza etichette, nessun marchio.
// spec.shots = [{eye, target, mm}] (uno per secondo). spec.inside = true: luce di casa per il rig.
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from '../lib/pixel.js';
import { matTex } from '../lib/library.js';
import { styleOf } from '../lib/style.js';
import { Batch, placed, worldUV, aim } from '../lib/landscape.js';

export const PIZZERIA = [0, 0];

export async function create(spec, { W: SW, H: SH }) {
  const ST = styleOf(spec), P = spec.loop_period || 8;
  const surf = (o) => ST.surf(o);
  const col = (hex, o = {}) => surf({ color: new THREE.Color(hex), ...o });
  const glow = (hex, o = {}) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex), ...o });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, SW / SH, 0.05, 3000);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xfff0dc, 0x6a4a3a, 0.8));
  const sun = new THREE.DirectionalLight(0xfff0d8, 1.6);
  const shots = (spec.shots || [{ eye: [0.5, 1.5, 2.4], target: [0.3, 1.15, -3], mm: 18 }]).map(s => Object.assign({}, s));
  {
    const t = shots[0].target, e = shots[0].eye, R = 12;
    sun.target.position.set((t[0] + e[0]) / 2, 0, (t[2] + e[2]) / 2); sun.position.set(sun.target.position.x - 12, 22, sun.target.position.z + 14);
    sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0006;
    Object.assign(sun.shadow.camera, { left: -R, right: R, top: R, bottom: -R, near: 1, far: 80 });
  }
  scene.add(sun, sun.target);

  // ---------------------------------------------------------------- materiali
  const tex = async (n, s = ST.soft, o = {}) => surf({ map: await matTex(n, [1, 1], { soft: s }), ...o });
  const Mt = {};
  for (const n of ['cotto', 'marmo', 'mattoni', 'travertino', 'parquet', 'pietra_a_vista']) Mt[n] = await tex(n);
  const plaster = await matTex('intonaco_bianco', [1, 1], { soft: ST.soft });
  const tint = (h, k = 0.1) => surf({ map: plaster, color: new THREE.Color(h).lerp(new THREE.Color('#ffffff'), k) });
  const ptex = (size, fn) => surf({ map: pixelTexture(size, fn) });
  // mosaico rosso del forno: tesserine 2x2 con fuga scura, tre toni di rosso a caso
  const mosaic = (ramp, base, seed) => ptex(32, (x, y) => {
    if (x % 3 === 2 || y % 3 === 2) return [ramp, base - 0.32];
    const h = hash(Math.floor(x / 3), Math.floor(y / 3), seed);
    return [ramp, base + (h > 0.8 ? 0.2 : h < 0.25 ? -0.14 : 0)];
  });
  const M = {
    mosRed: mosaic('pomodoro', 0.5, 3), mosYel: mosaic('oro', 0.62, 4),
    // piastrelle blu a mezza parete: quadrotti 8x8 con fuga chiara, lucidi (riflesso in alto a sinistra)
    tiles: ptex(32, (x, y) => (x % 8 === 0 || y % 8 === 0) ? ['bianco', 0.85]
      : ['maiolica', 0.42 + 0.12 * (hash(x >> 3, y >> 3, 7) - 0.5) + ((x % 8 < 3 && y % 8 < 3) ? 0.18 : 0)]),
    // cementine: cerchi a quarti blu su fondo azzurro chiaro (come la reference)
    cement: ptex(32, (x, y) => {
      const u = (x % 16) - 8, v = (y % 16) - 8, r = Math.hypot(u + 0.5, v + 0.5);
      if (x % 16 === 0 || y % 16 === 0) return ['bianco', 0.7];
      if (r < 5.2) return ['maiolica', 0.35];
      return ['azzurro', 0.62 + 0.1 * (hash(x >> 2, y >> 2, 9) - 0.5)];
    }),
    farina: ptex(16, (x, y) => ['farina', 0.55 + 0.35 * (hash(x, y, 12) - 0.5)]),
  };
  const wood = col('#8e4a28'), woodD = col('#4e2218'), woodL = col('#c98446'), iron = col('#1e1a24'), white = col('#fff6ec');
  const yellow = col('#f4c63c'), ochre = col('#e4b45a'), cream = tint('#fbf2dc', 0.15), steel = col('#a49caa');
  const B = new Batch();
  const put = (geo, mat, x = 0, y = 0, z = 0, shadow = true, parent = scene) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = shadow; parent.add(m); return m; };
  const putW = (geo, mat, x, y, z, tile = 1.2) => { geo.translate(x, y, z); const m = new THREE.Mesh(worldUV(geo, tile), mat); m.castShadow = m.receiveShadow = true; scene.add(m); return m; };
  const lampLight = (x, y, z, base = 16, dist = 9) => { const L = new THREE.PointLight(0xffc870, 0, dist, 1.4); L.position.set(x, y, z); L.userData = { practical: 'lamp', base }; scene.add(L); return L; };
  const flick = [];                                                                // fiamme che tremano (periodiche)

  // ---------------------------------------------------------------- oggetti di scena
  // PIZZA tonda (margherita): cornicione, pomodoro, mozzarella a chiazze, basilico. r in metri (0.15 = 30 cm)
  const mozz = col('#f8f2e2'), salsa = col('#cc3424'), bas = col('#2e7c30'), crust = col('#e0a048'), burnt = col('#7a3418');
  function pizza(x, y, z, { r = 0.16, cooked = true, ry = 0, parent = scene, seed = 1 } = {}) {
    const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g);
    const add = (geo, m, px, py, pz, sh = false) => put(geo, m, px, py, pz, sh, g);
    add(new THREE.CylinderGeometry(r, r * 0.97, 0.012, 20), cooked ? crust : col('#f2dcb6'), 0, 0.006, 0, true);
    const rim = add(new THREE.TorusGeometry(r * 0.92, r * 0.11, 5, 20), cooked ? crust : col('#faecd2'), 0, 0.016, 0);
    rim.rotation.x = Math.PI / 2; rim.scale.set(1, 1, 0.8);
    if (cooked) for (let k = 0; k < 7; k++) { const a = k * 0.9 + seed; add(new THREE.SphereGeometry(r * 0.07, 5, 3), burnt, r * 0.93 * Math.cos(a), 0.026, r * 0.93 * Math.sin(a)).scale.set(1, 0.5, 1); }
    add(new THREE.CylinderGeometry(r * 0.8, r * 0.8, 0.006, 18), salsa, 0, 0.015, 0);
    for (let k = 0; k < 5; k++) { const a = k * 1.3 + seed, d = r * (k ? 0.45 : 0); add(new THREE.CylinderGeometry(r * 0.17, r * 0.2, 0.008, 8), mozz, d * Math.cos(a), 0.02, d * Math.sin(a)); }
    for (let k = 0; k < 3; k++) { const a = k * 2.1 + seed + 0.6, l = add(new THREE.SphereGeometry(r * 0.09, 5, 3), bas, r * 0.3 * Math.cos(a), 0.026, r * 0.3 * Math.sin(a)); l.scale.set(1.6, 0.3, 0.8); l.rotation.y = a; }
    return g;
  }
  // ciotola con dentro un colore (pomodoro, mozzarella, basilico)
  const bowl = (x, y, z, inner, r = 0.11) => {
    put(new THREE.CylinderGeometry(r, r * 0.7, r * 0.7, 12), steel, x, y + r * 0.35, z);
    put(new THREE.CylinderGeometry(r * 0.92, r * 0.92, 0.01, 12), inner, x, y + r * 0.66, z, false);
  };

  // =================================================================================================================
  // PIZZERIA (origine): sala 10 x 8 m, alta 3,6 m; la camera guarda verso -z (fondo con il forno)
  // =================================================================================================================
  const RW = 10, RD = 8, RH = 3.6, ZB = -4, TH = 1.45;                              // TH: altezza delle piastrelle
  putW(new THREE.BoxGeometry(RW, 0.1, RD + 2), M.cement, 0, -0.05, 0, 0.75);          // pavimento a cementine
  putW(new THREE.BoxGeometry(RW, 0.1, RD + 2), tint('#fbf2dc', 0.2), 0, RH + 0.05, 0);   // soffitto
  for (let i = 0; i < 6; i++) put(new THREE.BoxGeometry(RW, 0.2, 0.18), woodD, 0, RH - 0.1, ZB + 0.8 + i * 1.5);   // travi
  // pareti: piastrelle blu fino a 1,45 m, sopra intonaco crema; fondo, sinistra, destra
  const wall = (w, x, z, ry) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g);
    put(worldUV(new THREE.BoxGeometry(w, TH, 0.1), 0.5).translate(0, TH / 2, 0), M.tiles, 0, 0, 0, true, g);
    put(worldUV(new THREE.BoxGeometry(w, RH - TH, 0.1)).translate(0, TH + (RH - TH) / 2, 0), cream, 0, 0, 0, true, g);
    put(new THREE.BoxGeometry(w, 0.06, 0.06), white, 0, TH + 0.03, 0.06, false, g);               // listello bianco
    return g;
  };
  wall(RW, 0, ZB, 0);
  wall(RD + 2, -RW / 2, 0, Math.PI / 2);
  const wR = wall(RD + 2, RW / 2, 0, -Math.PI / 2);

  // ---- il FORNO a cupola (centro-sinistra del fondo)
  const OX = -0.2, OZ = -2.7, OB = 1.05, OR = 1.3;                                  // centro, altezza della base, raggio cupola
  {
    putW(new THREE.BoxGeometry(2.9, OB, 2.6), M.mosRed, OX, OB / 2, OZ, 0.4);        // basamento rivestito di mosaico
    put(new THREE.BoxGeometry(2.95, 0.08, 2.65), Mt.marmo, OX, OB + 0.04, OZ);        // piano di marmo
    // nicchia della legna (arco scuro nel basamento) con i ciocchi impilati
    put(new THREE.BoxGeometry(1.5, 0.75, 0.05), col('#2e1414'), OX, 0.4, OZ + 1.31, false);
    for (let r = 0; r < 4; r++) for (let k = 0; k < 6 - (r % 2); k++) {
      const lg = put(new THREE.CylinderGeometry(0.065, 0.07, 0.5, 6), k % 3 ? wood : woodL, OX - 0.6 + 0.24 * k + (r % 2) * 0.12, 0.08 + r * 0.15, OZ + 1.25, false);
      lg.rotation.x = Math.PI / 2;
    }
    // cupola: mezza sfera schiacciata, mosaico rosso
    const dome = put(new THREE.SphereGeometry(OR, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), M.mosRed, OX, OB + 0.08, OZ);
    dome.scale.set(1, 0.78, 1); dome.geometry = worldUV(dome.geometry, 0.4);
    // la cupola ha un taglio davanti (la bocca): si vede DENTRO il forno (volta scura, piano di cotto, fuoco, pizza)
    const MZ = OZ + OR * 0.92, MW = 0.62, MH = 0.46, Y0 = OB + 0.08, AY = Y0 + MH - MW / 2, CD = 0.5;
    dome.geometry = worldUV(new THREE.SphereGeometry(OR, 24, 12, Math.PI / 2 + 0.36, Math.PI * 2 - 0.72, 0, Math.PI / 2), 0.4);
    { const cap = put(worldUV(new THREE.SphereGeometry(OR, 6, 6, Math.PI / 2 - 0.36, 0.72, 0, 0.82), 0.4), M.mosRed, OX, Y0, OZ); cap.scale.set(1, 0.78, 1); }
    const inner = put(new THREE.SphereGeometry(OR - 0.12, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), col('#6a2014', { side: THREE.BackSide }), OX, Y0, OZ, false);
    inner.scale.set(1, 0.74, 1);
    { const fl0 = put(new THREE.CircleGeometry(OR - 0.1, 20), Mt.cotto, OX, Y0 + 0.005, OZ, false); fl0.rotation.x = -Math.PI / 2; fl0.receiveShadow = true; }
    // collare: due spalle e una mezza volta aperta (mosaico rosso fuori, mattoni scuri dentro), arco giallo davanti
    for (const s of [-1, 1]) putW(new THREE.BoxGeometry(0.25, MH - MW / 2, CD), M.mosRed, OX + s * (MW / 2 + 0.125), Y0 + (MH - MW / 2) / 2, MZ - 0.05, 0.4);
    { const v = put(worldUV(new THREE.CylinderGeometry(MW / 2 + 0.25, MW / 2 + 0.25, CD, 16, 1, true, -Math.PI / 2, Math.PI), 0.4), M.mosRed, OX, AY, MZ - 0.05); v.rotation.x = Math.PI / 2;
      const vi = put(new THREE.CylinderGeometry(MW / 2, MW / 2, CD, 16, 1, true, -Math.PI / 2, Math.PI), col('#4a1a1c', { side: THREE.BackSide }), OX, AY, MZ - 0.05, false); vi.rotation.x = Math.PI / 2;
      for (const s of [-1, 1]) put(new THREE.BoxGeometry(0.02, MH - MW / 2, CD), col('#4a1a1c'), OX + s * MW / 2, Y0 + (MH - MW / 2) / 2, MZ - 0.05, false);
      const ring = new THREE.RingGeometry(MW / 2, MW / 2 + 0.25, 16, 1, 0, Math.PI); put(ring, M.mosRed, OX, AY, MZ + 0.2, false); }
    put(new THREE.TorusGeometry(MW / 2 + 0.07, 0.08, 6, 16, Math.PI), M.mosYel, OX, AY, MZ + 0.21);
    for (const s of [-1, 1]) put(new THREE.BoxGeometry(0.16, MH - MW / 2, 0.1), M.mosYel, OX + s * (MW / 2 + 0.07), Y0 + (MH - MW / 2) / 2, MZ + 0.21);
    put(new THREE.BoxGeometry(MW, 0.02, CD), Mt.cotto, OX, Y0 + 0.01, MZ - 0.05, false);
    // il fuoco in fondo a sinistra (fiamme a goccia), le braci, la pizza che cuoce a destra
    const fire = new THREE.Group(); fire.position.set(OX - 0.42, Y0, OZ - 0.35); scene.add(fire);
    for (const [dx, dz, h, c] of [[0, 0, 0.34, '#f88a28'], [0.12, 0.08, 0.26, '#fcc048'], [-0.1, 0.06, 0.22, '#e05418'], [0.04, 0.14, 0.14, '#fff0a0'], [0.2, -0.04, 0.18, '#f88a28']]) {
      const f = put(new THREE.SphereGeometry(0.07, 8, 6), glow(c), dx, h * 0.45, dz, false, fire); f.scale.set(1, h / 0.11, 1);
      put(new THREE.ConeGeometry(0.05, h * 0.5, 6), glow(c), dx, h * 0.9, dz, false, fire);
    }
    for (let k = 0; k < 6; k++) { const lg = put(new THREE.CylinderGeometry(0.04, 0.04, 0.4, 5), k % 2 ? col('#2e1414') : glow('#b42a14'), OX - 0.5 + 0.07 * k, Y0 + 0.04, OZ - 0.3 + 0.05 * (k % 3), false); lg.rotation.z = Math.PI / 2; lg.rotation.y = 0.5 + 0.2 * k; }
    pizza(OX + 0.22, Y0 + 0.01, OZ + 0.25, { r: 0.15, seed: 4 });
    const fl = new THREE.PointLight(0xff8a3a, 4.0, 3.5, 1.5); fl.position.set(OX - 0.2, Y0 + 0.35, OZ - 0.05); scene.add(fl);
    const fo = new THREE.PointLight(0xff9a4a, 1.0, 6, 1.6); fo.position.set(OX, Y0 + 0.9, MZ + 1.2); scene.add(fo);
    flick.push({ g: fire, L: fl, base: 4.0 }, { g: new THREE.Group(), L: fo, base: 1.0 });
    // mensola di marmo davanti alla bocca
    put(new THREE.BoxGeometry(1.3, 0.07, 0.42), Mt.marmo, OX, OB + 0.04, MZ + 0.42);
    // canna fumaria nera a gomito, fino al soffitto
    put(new THREE.CylinderGeometry(0.13, 0.13, 0.5, 10), iron, OX, OB + 0.08 + MH + 0.55, MZ - 0.05);
    put(new THREE.CylinderGeometry(0.13, 0.13, RH - (OB + MH + 0.8), 10), iron, OX, (RH + OB + MH + 0.8) / 2, MZ - 0.05);
    put(new THREE.CylinderGeometry(0.17, 0.17, 0.06, 10), iron, OX, OB + 0.08 + MH + 0.3, MZ - 0.05);
    // pale appese al muro accanto al forno, la legna impilata a sinistra
    for (const [dx, len] of [[-2.85, 2.0], [-3.15, 1.8]]) {
      put(new THREE.CylinderGeometry(0.02, 0.02, len, 6), woodL, dx, 0.2 + len / 2, ZB + 0.12);
      put(new THREE.CylinderGeometry(0.16, 0.16, 0.012, 12), steel, dx, 0.2 + len + 0.14, ZB + 0.12).rotation.x = Math.PI / 2;
    }
    for (let r = 0; r < 6; r++) for (let k = 0; k < 3; k++) {
      const lg = put(new THREE.CylinderGeometry(0.07, 0.075, 0.45, 6), (r + k) % 3 ? wood : woodL, -3.9 + 0.17 * k + (r % 2) * 0.08, 0.07 + r * 0.14, ZB + 0.45, false);
      lg.rotation.x = Math.PI / 2;
    }
  }

  // ---- il BANCO del pizzaiolo (a destra del forno): marmo infarinato, pizze in fila, ciotole
  const BX0 = 1.75, BX1 = 4.4, BZ = -1.7, BH = 0.95, BDp = 0.85;
  {
    const cx = (BX0 + BX1) / 2, w = BX1 - BX0;
    putW(new THREE.BoxGeometry(w, BH - 0.06, BDp), M.tiles, cx, (BH - 0.06) / 2, BZ, 0.6);
    putW(new THREE.BoxGeometry(w + 0.08, 0.06, BDp + 0.08), Mt.marmo, cx, BH - 0.03, BZ);
    put(new THREE.BoxGeometry(w - 0.3, 0.004, BDp - 0.2), M.farina, cx, BH + 0.002, BZ, false).receiveShadow = true;   // farina sparsa
    // tre pizze crude in fila (in preparazione) e un panetto
    pizza(2.15, BH, BZ + 0.08, { r: 0.15, cooked: false, seed: 1 });
    pizza(2.6, BH, BZ + 0.08, { r: 0.15, cooked: false, seed: 2 });
    put(new THREE.SphereGeometry(0.11, 10, 6), col('#f2dcb6'), 3.0, BH + 0.03, BZ + 0.1).scale.set(1, 0.45, 1);
    // ciotole degli ingredienti in fila sul retro del banco
    const ing = [col('#cc3424'), col('#f8f2e2'), col('#2e7c30'), col('#cc3424'), col('#f4dc3c')];
    ing.forEach((m, k) => bowl(2.3 + 0.3 * k, BH, BZ - 0.24, m, 0.1));
    // la pizza cotta appena sfornata su un piatto
    put(new THREE.CylinderGeometry(0.19, 0.17, 0.015, 16), white, 3.75, BH + 0.008, BZ + 0.12);
    pizza(3.75, BH + 0.016, BZ + 0.12, { r: 0.155, seed: 3 });
    // l'oliera e la pala appoggiata
    put(new THREE.CylinderGeometry(0.04, 0.05, 0.16, 8), col('#988a20'), 4.15, BH + 0.08, BZ - 0.2);
    put(new THREE.ConeGeometry(0.015, 0.08, 5), steel, 4.15, BH + 0.2, BZ - 0.2);
    // sacco di farina accanto al banco (senza scritte)
    put(new THREE.CapsuleGeometry(0.24, 0.35, 3, 8), col('#ece4d2'), 4.68, 0.42, BZ - 0.1).scale.set(1, 1, 0.75);
    // mensole sul muro di fondo: barattoli di pomodoro senza etichetta, bottiglie d'olio, piatti
    for (const yy of [1.85, 2.35]) put(new THREE.BoxGeometry(1.5, 0.05, 0.3), woodL, 2.45, yy, ZB + 0.2);
    for (let k = 0; k < 4; k++) put(new THREE.CylinderGeometry(0.07, 0.07, 0.18, 10), k % 2 ? col('#cc3424') : steel, 1.95 + 0.33 * k, 1.97, ZB + 0.2);
    for (let k = 0; k < 4; k++) put(new THREE.CylinderGeometry(0.04, 0.05, 0.3, 8), col(k % 3 ? '#6e6418' : '#3e6e64'), 2.0 + 0.3 * k, 2.53, ZB + 0.2);
  }

  // ---- la sala: panca gialla lungo la parete sinistra, tavoli e sedie ocra, lampade a globo, palma
  {
    const bx = -RW / 2 + 0.35;
    putW(new THREE.BoxGeometry(0.5, 0.45, 5.2), yellow, bx, 0.225, 1.3);
    put(new THREE.BoxGeometry(0.15, 0.55, 5.2), yellow, bx - 0.2, 0.72, 1.3);
    for (const [tz, n] of [[-0.4, 2], [1.4, 2], [3.2, 2]]) {
      const tx = bx + 0.95;
      put(new THREE.BoxGeometry(0.75, 0.04, 0.75), woodL, tx, 0.75, tz);
      put(new THREE.CylinderGeometry(0.03, 0.03, 0.73, 6), iron, tx, 0.37, tz);
      put(new THREE.CylinderGeometry(0.25, 0.25, 0.02, 10), iron, tx, 0.01, tz);
      put(new THREE.CylinderGeometry(0.13, 0.12, 0.012, 12), white, tx, 0.776, tz - 0.12);           // piatti e bicchieri
      put(new THREE.CylinderGeometry(0.03, 0.025, 0.09, 8), glow('#d8eef4', { transparent: true, opacity: 0.6 }), tx + 0.2, 0.81, tz + 0.18, false);
      for (let c = 0; c < n - 1; c++) {                                              // sedia ocra di fronte alla panca
        const cx = tx + 0.6;
        put(new THREE.BoxGeometry(0.42, 0.05, 0.42), ochre, cx, 0.46, tz);
        put(new THREE.BoxGeometry(0.05, 0.4, 0.42), ochre, cx + 0.2, 0.75, tz);
        for (const [a, b] of [[-1, -1], [-1, 1], [1, -1], [1, 1]]) put(new THREE.CylinderGeometry(0.012, 0.012, 0.46, 4), steel, cx + a * 0.18, 0.23, tz + b * 0.18);
      }
    }
    // lampade a globo appese (luci della sala)
    for (const [lx, lz] of [[-3.6, -0.4], [-3.6, 2.4], [3.2, 1.2]]) {
      put(new THREE.CylinderGeometry(0.006, 0.006, 1.1, 3), iron, lx, RH - 0.55, lz, false);
      const gb = put(new THREE.SphereGeometry(0.17, 12, 8), glow('#fff4d8'), lx, RH - 1.2, lz, false);
      gb.userData.practical = 'window'; gb.userData.dark = '#d8cec8'; gb.userData.bias = 1;
      lampLight(lx, RH - 1.35, lz, 22, 9);
    }
    // QUADRO nell'angolo (al posto della pianta, Giulio 14/12): il golfo col Vesuvio, cornice di legno, niente scritte
    {
      const qx = 4.0, qy = 2.2, qw = 1.2, qh = 0.9;
      const view = pixelTexture(32, (x, y) => {
        const v = 31 - y, m1 = 15 - Math.abs(x - 12) * 0.9, m2 = 16 - Math.abs(x - 20) * 0.85;   // il Vesuvio a due gobbe
        if (v < 6) return ['mare', 0.45 + ((x + y) % 5 === 0 ? 0.25 : 0)];
        if (v < 8) return ['ocra', 0.55 + 0.3 * hash(x, y, 81)];                                 // la città sulla riva
        if (v < Math.max(m1, m2)) return ['roccia', 0.3 + 0.12 * (v / 16)];
        if (Math.hypot(x - 26, y - 6) < 3) return ['limone', 0.75];                             // il sole
        return ['azzurro', 0.45 + v / 60];
      });
      view.repeat.set(1, 1);
      put(new THREE.PlaneGeometry(qw, qh), surf({ map: view }), qx, qy, ZB + 0.08, false);
      for (const [dx, dy, w, h] of [[0, qh / 2 + 0.04, qw + 0.16, 0.08], [0, -qh / 2 - 0.04, qw + 0.16, 0.08], [qw / 2 + 0.04, 0, 0.08, qh], [-qw / 2 - 0.04, 0, 0.08, qh]])
        put(new THREE.BoxGeometry(w, h, 0.05), woodL, qx + dx, qy + dy, ZB + 0.09);
    }
    // finestra sulla strada nella parete destra (fuori è sera: si accende col cielo)
    const win = put(new THREE.PlaneGeometry(1.6, 1.5), glow('#2c4a86'), RW / 2 - 0.07, 1.9, 1.6, false); win.rotation.y = -Math.PI / 2;
    for (const [dy, dz, w, h] of [[0.75, 0, 0.08, 1.7], [-0.75, 0, 0.08, 1.7], [0, 0.8, 1.6, 0.08], [0, -0.8, 1.6, 0.08], [0, 0, 1.5, 0.05]]) {
      const fr = put(new THREE.BoxGeometry(0.06, h === 1.7 ? 0.08 : h, h === 1.7 ? 1.7 : w), woodD, RW / 2 - 0.09, 1.9 + dy, 1.6 + dz, false);
      if (h !== 1.7) fr.scale.set(1, 1, 1);
    }
  }

  B.build(scene);

  function update(t, tau) {
    aim(camera, shots[Math.min(shots.length - 1, Math.max(0, Math.floor(t)))]);
    const w = 2 * Math.PI / P;
    const fk = 1 + 0.14 * Math.sin(w * 6 * tau) + 0.07 * Math.sin(w * 11 * tau + 1);           // le fiamme tremano
    for (const f of flick) { f.g.scale.set(1, fk, 1); f.L.intensity = f.base * fk; }
  }
  const anchors = { forno: new THREE.Vector3(-0.2, 1.3, -1.5), banco: new THREE.Vector3(2.5, 0.95, -1.7) };
  return {
    scene, camera, anchors, interior: () => !!spec.inside,
    post: { fogColor: [0.72, 0.6, 0.5], fogNear: 30, fogFar: 160, fogSteps: 4, fogMax: 0.3, sat: 1.1, ditherBias: 0.55 },
    update,
  };
}

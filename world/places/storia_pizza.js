// THE HISTORY OF PIZZA: un UNICO mondo 3D (stile v3) per il video "The history of pizza".
// Come Santa Lucia: tutti i luoghi del racconto stanno in un solo file, ognuno a grandezza vera, ognuno nella sua
// "zona" del mondo (lontane tra loro: la nebbia nasconde le altre). La camera salta da un luogo all'altro (stacchi).
//   PIZZERIA (origine 0,0,0): pizzeria napoletana di oggi, di sera. Forno a cupola col mosaico rosso e l'arco della
//         bocca giallo, fuoco a sinistra, legna sotto; banco di marmo infarinato con le pizze in fila e le ciotole;
//         piastrelle blu a mezza parete, pavimento a cementine, panca gialla, lampade a globo, palma.
//         Scene: hook, UNESCO, loop.
//   GAETA (x = 400): anno 997, all'alba. Terrazza di pietra sul promontorio, la casa del vescovo con il portone ad
//         arco, il tavolo con le DODICI pizze dell'affitto (pizze bianche: il pomodoro non c'era ancora). Sotto: il
//         porticciolo con le barche a vela latina, il borgo medievale, la chiesa col campanile, la rocca sul promontorio.
//   VICOLO (x = -400): Napoli nel Settecento, di giorno. Vicolo lungo e stretto dei Quartieri (basoli, palazzi alti
//         ocra e arancio, persiane verdi, balconi di ferro, panni stesi, portoni ad arco di piperno); il banco della
//         pizza di strada con la stufa di rame, le ceste di pomodori; in fondo il mare e il Vesuvio.
//   PLEBISCITO (z = +400): Napoli 1889, al tramonto. Largo di Palazzo (oggi piazza del Plebiscito): la basilica di San
//         Francesco di Paola (1816-1846: pronao a sei colonne col frontone, rotonda con la cupola, due cupolette), il
//         colonnato a emiciclo dorico, le due statue equestri su piedistalli di marmo, il pavimento di basoli a
//         ventaglio, i lampioni a gas, i palazzi dietro; alle spalle il Palazzo Reale rosso.
//   BASSO (z = -400): Napoli, dopoguerra (1946-50), di giorno. Un vicolo dei Quartieri e un "basso" (casa di una
//         stanza al piano terra, aperta sulla strada): dentro letto, credenza coi piatti, lampadina; fuori la nonna
//         frigge le pizze fritte "a ogge a otto" (mangi oggi, paghi tra otto giorni): fornacella, padella d'olio,
//         pizze a mezzaluna sulla carta, sedia impagliata, cesta di panetti sotto il panno.
//   ONTARIO (x = -400, z = +400): 1962, al tramonto. Diner "spaziale" sulla strada: banco rosso, sgabelli cromati,
//         scacchi, divanetti; sul tavolo la prima pizza all'ananas e la lattina aperta senza marca. Fuori: insegna con lo
//         Sputnik e la freccia al neon (forme), macchina anni '50, pompa di benzina, scudo stile Route 66.
//   PLASTICO (x = +400, z = +400): l'Atlantico in miniatura su un tavolo, di notte: Italia con 29 luci, Islanda,
//         Canada (bandierine), rotta del pomodoro con la nave (spec.plastico_rotta), luci che si spengono (spec.luci29).
// Niente scritte nel mondo: barattoli, sacchi e lattine senza etichette, nessun marchio.
// spec.shots = [{eye, target, mm}] (uno per secondo). spec.inside = true: luce di casa per il rig.
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from '../lib/pixel.js';
import { matTex, waterTex } from '../lib/library.js';
import { styleOf } from '../lib/style.js';
import { Batch, placed, worldUV, aim, birds, windowAt } from '../lib/landscape.js';
import { TX, statua as statuaA, colonnaIonica, colonnaDorica, lampioneGas, palazzo as palazzoA } from '../lib/architettura.js';

export const PIZZERIA = [0, 0];
export const GAETA = [400, 0];
export const VICOLO = [-400, 0];
export const PLEBISCITO = [0, 400];
export const BASSO = [0, -400];
export const ONTARIO = [-400, 400];
export const PLASTICO = [400, 400];

export async function create(spec, { W: SW, H: SH }) {
  // lightTweak: ritocchi della scheda luce del cielo (come il video Columbus: alba più alta e più calda)
  if (spec.light && spec.lightTweak && !spec.light.timeline) Object.assign(spec.light, spec.lightTweak);
  const ST = styleOf(spec), P = spec.loop_period || 8;
  const surf = (o) => ST.surf(o);
  const col = (hex, o = {}) => surf({ color: new THREE.Color(hex), ...o });
  const glow = (hex, o = {}) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex), ...o });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, SW / SH, 0.05, 4000);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xfff0dc, 0x6a4a3a, 0.8));
  const sun = new THREE.DirectionalLight(0xfff0d8, 1.6);
  const shots = (spec.shots || [{ eye: [0.5, 1.5, 2.4], target: [0.3, 1.15, -3], mm: 18 }]).map(s => Object.assign({}, s));
  {
    const t = shots[0].target, e = shots[0].eye, OUT = !spec.inside, R = OUT ? 45 : 12;
    sun.target.position.set((t[0] + e[0]) / 2, 0, (t[2] + e[2]) / 2); sun.position.set(sun.target.position.x - 12 * (OUT ? 3 : 1), 22 * (OUT ? 3 : 1), sun.target.position.z + 14 * (OUT ? 3 : 1));
    sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0006;
    Object.assign(sun.shadow.camera, { left: -R, right: R, top: R, bottom: -R, near: 1, far: OUT ? 200 : 80 });
  }
  scene.add(sun, sun.target);

  // ---------------------------------------------------------------- materiali
  const tex = async (n, s = ST.soft, o = {}) => surf({ map: await matTex(n, [1, 1], { soft: s }), ...o });
  const Mt = {};
  for (const n of ['cotto', 'marmo', 'mattoni', 'travertino', 'parquet', 'pietra_a_vista', 'lastricato']) Mt[n] = await tex(n);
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
  function pizza(x, y, z, { r = 0.16, cooked = true, ry = 0, parent = scene, seed = 1, plain = false } = {}) {
    const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g);
    const add = (geo, m, px, py, pz, sh = false) => put(geo, m, px, py, pz, sh, g);
    add(new THREE.CylinderGeometry(r, r * 0.97, 0.012, 20), cooked ? crust : col('#f2dcb6'), 0, 0.006, 0, true);
    const rim = add(new THREE.TorusGeometry(r * 0.92, r * 0.11, 5, 20), cooked ? crust : col('#faecd2'), 0, 0.016, 0);
    rim.rotation.x = Math.PI / 2; rim.scale.set(1, 1, 0.8);
    if (cooked) for (let k = 0; k < 7; k++) { const a = k * 0.9 + seed; add(new THREE.SphereGeometry(r * 0.07, 5, 3), burnt, r * 0.93 * Math.cos(a), 0.026, r * 0.93 * Math.sin(a)).scale.set(1, 0.5, 1); }
    if (plain) { g.children[0].material = g.children[1].material = col('#f0c26c'); for (let k = 0; k < 3; k++) { const a = k * 2.3 + seed, d = r * 0.6 * hash(k, seed, 77); add(new THREE.SphereGeometry(r * 0.08, 4, 3), burnt, d * Math.cos(a), 0.014, d * Math.sin(a)).scale.set(1, 0.3, 1); } return g; }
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

  // =================================================================================================================
  // GAETA, anno 997, all'alba
  // =================================================================================================================
  const GX = GAETA[0], GZ = GAETA[1], SEA = -9;
  const gulls = [];
  {
    const mare = await waterTex('mare', [1, 1], 1.25);
    const sea = put(new THREE.PlaneGeometry(2400, 2400), surf({ map: mare.tex }), GX, SEA, GZ - 600, false); sea.rotation.x = -Math.PI / 2;
    sea.geometry.attributes.uv.array.forEach((v, i, a) => { a[i] = v * 1200; });
    scene.userData.mare = mare;
    const stone = Mt.pietra_a_vista, rockM = ptex(16, (x, y) => ['grigi', 0.62 + 0.3 * (hash(x >> 1, y >> 1, 1) - 0.5) + ((x + 2 * y) % 9 === 0 ? -0.22 : 0)]);   // calcare grigio chiaro
    const macchia = ptex(16, (x, y) => ['prato', 0.55 + 0.3 * (hash(x >> 1, y >> 1, 6) - 0.5)]), verde = col('#4e9a34'), verdeS = col('#2e7c30'), giallo = col('#d0c050');
    const roof = ptex(16, (x, y) => ['muro', (y % 4 === 0) ? 0.45 : 0.72 + 0.12 * (hash(x >> 2, y >> 2, 33) - 0.5)]);
    const hole = col('#2e1414'), terra = col('#ae5835');
    // la TERRAZZA di pietra sul promontorio (si sta qui), il parapetto verso il mare
    putW(new THREE.BoxGeometry(18, 0.2, 14), tint('#f6e8d2', 0.3), GX, -0.1, GZ + 2, 0.8);
    putW(new THREE.BoxGeometry(18, 9, 14), stone, GX, -4.7, GZ + 2);
    putW(new THREE.BoxGeometry(18, 0.6, 0.45), Mt.travertino, GX, 0.3, GZ - 4.8);
    for (let i = 0; i < 9; i++) put(new THREE.BoxGeometry(0.5, 0.1, 0.55), Mt.travertino, GX - 8 + 2 * i, 0.65, GZ - 4.8);
    // la scogliera sotto la terrazza, con la macchia
    for (let i = 0; i < 14; i++) B.add(placed(new THREE.DodecahedronGeometry(2 + 1.6 * hash(i, 1, 90), 0), GX - 9 + 1.5 * i, SEA + 0.5, GZ - 6 - 1.5 * hash(i, 2, 90), { ry: i }), rockM);
    for (let i = 0; i < 10; i++) B.add(placed(new THREE.IcosahedronGeometry(0.7 + 0.4 * hash(i, 3, 90), 0), GX - 8 + 1.8 * i, -2.0 - 4 * hash(i, 4, 90), GZ - 5.6, { s: [1.4, 0.8, 1] }), macchia);
    // la CASA DEL VESCOVO a sinistra: muro di pietra, portone ad arco di legno, una finestrella
    putW(new THREE.BoxGeometry(4, 7, 12), stone, GX - 9.5, 3.5, GZ + 2);
    put(new THREE.BoxGeometry(0.1, 2.4, 1.5), woodD, GX - 7.48, 1.2, GZ + 1.5, false);
    { const a = put(new THREE.CircleGeometry(0.75, 12, -Math.PI / 2, Math.PI), woodD, GX - 7.48, 2.4, GZ + 1.5, false); a.rotation.y = Math.PI / 2; }
    { const r = put(new THREE.TorusGeometry(0.85, 0.12, 4, 12, Math.PI), Mt.travertino, GX - 7.45, 2.4, GZ + 1.5); r.rotation.y = Math.PI / 2; }
    for (const s2 of [-1, 1]) put(new THREE.BoxGeometry(0.16, 2.4, 0.24), Mt.travertino, GX - 7.45, 1.2, GZ + 1.5 + s2 * 0.85);
    put(new THREE.BoxGeometry(0.1, 0.8, 0.5), hole, GX - 7.48, 4.6, GZ + 3.6, false);
    put(new THREE.BoxGeometry(4.6, 0.3, 12.6), roof, GX - 9.5, 7.15, GZ + 2);
    // il TAVOLO con le DODICI pizze bianche (l'affitto pagato al vescovo), su una tovaglia di lino
    const TX = GX + 2.3, TZ = GZ + 1.0;
    put(new THREE.BoxGeometry(2.2, 0.08, 1.0), wood, TX, 0.8, TZ);
    for (const [a, b] of [[-1, -1], [-1, 1], [1, -1], [1, 1]]) put(new THREE.BoxGeometry(0.08, 0.8, 0.08), woodD, TX + a * 1.0, 0.4, TZ + b * 0.42);
    put(new THREE.BoxGeometry(2.0, 0.01, 0.9), col('#f4ece0'), TX, 0.845, TZ, false).receiveShadow = true;
    for (let k = 0; k < 12; k++) pizza(TX - 0.72 + 0.48 * (k % 4), 0.85, TZ - 0.29 + 0.29 * Math.floor(k / 4), { r: 0.13, plain: true, seed: k + 5 });
    put(new THREE.CylinderGeometry(0.25, 0.2, 0.25, 10), col('#c98446'), TX + 1.4, 0.13, TZ + 0.6);       // cesta vuota per terra
    for (const [ax, az, h] of [[-3.5, -3.9, 0.9], [-2.9, -4.1, 0.75], [4.8, -4.0, 0.85]]) {                 // anfore di coccio
      put(new THREE.SphereGeometry(0.28, 10, 8), terra, GX + ax, h * 0.45, GZ + az).scale.set(1, h / 0.5, 1);
      put(new THREE.CylinderGeometry(0.08, 0.1, 0.18, 8), terra, GX + ax, h * 0.95, GZ + az);
    }
    for (let k = 0; k < 7; k++) B.add(placed(new THREE.IcosahedronGeometry(0.35, 0), GX - 6.6 + 0.4 * k, 0.25, GZ - 4.2, { s: [1, 0.8, 1] }), k % 2 ? col('#4e9a34') : col('#6e8c30'));   // ciuffi lungo il parapetto
    // il BORGO medievale sulla riva a destra: case strette di pietra e intonaco, tetti di coppi, finestrelle
    putW(new THREE.BoxGeometry(64, 1.0, 30), stone, GX + 20, SEA + 0.5, GZ - 18);                         // la riva sotto la terrazza
    putW(new THREE.BoxGeometry(4, 0.6, 22), stone, GX + 14, SEA + 0.6, GZ - 43);                          // il molo
    const TG = ['#f4c89a', '#f4bcae', '#fde6a8', '#f4d07c', '#f6e8d2', '#ecac7e', '#fff6ec'];
    for (let i = 0; i < 30; i++) {
      const row = i % 3, x = GX - 6 + 4.3 * Math.floor(i / 3) + 1.5 * row, z = GZ - 13 - 6.5 * row - 2 * hash(i, 5, 91);
      if (Math.abs(x - GX - 20) < 5 && row > 0) continue;                                            // posto per la chiesa
      const w = 3.6, d = 5, h = 3.5 + 4 * hash(i, 6, 91) + row * 1.5, y0 = SEA + 1;
      putW(new THREE.BoxGeometry(w, h, d), i % 4 === 1 ? stone : tint(TG[i % 7], 0.12), x, y0 + h / 2, z);
      const rf = put(new THREE.CylinderGeometry(0.01, d * 0.72, 1.3, 4, 1), roof, x, y0 + h + 0.65, z); rf.rotation.y = Math.PI / 4; rf.scale.set(w / d, 1, 1);
      for (let f = 0; f < Math.floor(h / 2.6); f++) for (const c of [-0.8, 0.8]) if (hash(i, f * 3 + c * 5, 92) > 0.35) put(new THREE.BoxGeometry(0.5, 0.75, 0.05), hole, x + c, y0 + 1.6 + f * 2.6, z + d / 2 + 0.02, false);
    }
    // la CHIESA col campanile
    {
      const cx = GX + 22, cz = GZ - 24, y0 = SEA + 1;
      putW(new THREE.BoxGeometry(8, 9, 14), Mt.travertino, cx, y0 + 4.5, cz);
      const rf = put(new THREE.CylinderGeometry(0.01, 6.2, 2.6, 4, 1), roof, cx, y0 + 10.3, cz); rf.rotation.y = Math.PI / 4; rf.scale.set(0.6, 1, 1.05);
      putW(new THREE.BoxGeometry(3.4, 24, 3.4), Mt.travertino, cx - 6.5, y0 + 12, cz + 4);
      for (const yy of [9, 15, 21]) put(new THREE.BoxGeometry(3.6, 0.3, 3.6), white, cx - 6.5, y0 + yy, cz + 4, false);
      for (const yy of [17.5, 23]) put(new THREE.BoxGeometry(1.0, 2.2, 0.1), hole, cx - 6.5, y0 + yy - 4.5 + (yy > 20 ? 2 : 0), cz + 5.72, false);
      put(new THREE.ConeGeometry(2.6, 4.5, 8), roof, cx - 6.5, y0 + 26.3, cz + 4);
    }
    // la ROCCA sul promontorio a sinistra: rupe con la macchia, mura e torri tonde di pietra
    {
      const rx = GX - 30, rz = GZ - 75;
      B.add(placed(new THREE.IcosahedronGeometry(22, 1), rx, SEA + 2, rz, { s: [1.5, 0.75, 1.1] }), rockM);
      B.add(placed(new THREE.IcosahedronGeometry(14, 1), rx + 14, SEA + 4, rz + 10, { s: [1.2, 0.7, 1] }), macchia);
      putW(new THREE.BoxGeometry(22, 7, 14), Mt.travertino, rx + 2, SEA + 19, rz);
      for (const [dx, dz] of [[-11, -7], [-11, 7], [13, -7], [13, 7]]) putW(new THREE.CylinderGeometry(2.6, 3.0, 11, 12), Mt.travertino, rx + dx, SEA + 19, rz + dz);
      putW(new THREE.BoxGeometry(6, 9, 6), Mt.travertino, rx - 2, SEA + 26, rz - 2);
      for (let k = 0; k < 10; k++) put(new THREE.BoxGeometry(0.9, 0.9, 0.9), Mt.travertino, rx - 9 + 2.2 * k, SEA + 23, rz + 7);
    }
    // tanta vegetazione (Giulio 15/12): macchia sui fianchi della rupe, pini a ombrello, ginestre gialle
    const pino = (x, y, z, h) => { put(new THREE.CylinderGeometry(0.18, 0.28, h, 5), woodD, x, y + h / 2, z);
      B.add(placed(new THREE.IcosahedronGeometry(h * 0.45, 0), x, y + h, z, { s: [1.5, 0.45, 1.3] }), verdeS); B.add(placed(new THREE.IcosahedronGeometry(h * 0.3, 0), x + 0.6, y + h + 0.5, z, { s: [1.4, 0.4, 1.2] }), verde); };
    {
      const rx = GX - 30, rz = GZ - 75;
      for (let i = 0; i < 70; i++) {
        const a = hash(i, 1, 95) * Math.PI * 2, r = 12 + 20 * hash(i, 2, 95), x = rx + r * Math.cos(a) * 1.4, z = rz + r * Math.sin(a);
        const y = SEA + 2 + Math.max(0, 15 * (1 - r / 33));
        B.add(placed(new THREE.IcosahedronGeometry(1.4 + 1.6 * hash(i, 3, 95), 0), x, y, z, { s: [1.4, 0.7, 1.2], ry: i }), i % 5 === 0 ? giallo : i % 2 ? verde : verdeS);
      }
      for (let i = 0; i < 9; i++) pino(rx - 18 + 5 * i, SEA + 6 + 4 * hash(i, 4, 95), rz + 14 + 4 * hash(i, 5, 95), 6 + 3 * hash(i, 6, 95));
      // pini e cespugli tra le case e sotto la terrazza
      for (let i = 0; i < 4; i++) pino(GX + 8 + 9 * i, SEA + 1, GZ - 33 - 2 * hash(i, 7, 95), 4 + 2 * hash(i, 8, 95));   // pini lungo la riva, lontani
      for (let i = 0; i < 16; i++) B.add(placed(new THREE.IcosahedronGeometry(0.8 + 0.6 * hash(i, 9, 95), 0), GX - 9 + 1.2 * i, -3 - 4 * hash(i, 10, 95), GZ - 5.4, { s: [1.3, 0.8, 1] }), i % 4 === 0 ? giallo : verde);
    }
    // le BARCHE a vela latina nel porticciolo
    for (let i = 0; i < 5; i++) {
      const b = new THREE.Group(); b.position.set(GX - 4 + 6 * i, SEA, GZ - 38 - 6 * hash(i, 1, 93)); b.rotation.y = 0.4 + 0.7 * hash(i, 2, 93); scene.add(b);
      const hull = new THREE.CylinderGeometry(0.9, 0.5, 4.6, 8, 1, false, 0, Math.PI); hull.rotateZ(Math.PI / 2); hull.rotateX(Math.PI / 2); hull.scale(1, 0.7, 1);
      put(hull, i % 2 ? wood : col('#6e3420'), 0, 0.5, 0, true, b).rotation.z = Math.PI;
      put(new THREE.CylinderGeometry(0.05, 0.07, 4.2, 5), woodD, 0, 2.6, 0.2, true, b);
      const sail = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 0.8, 1.8), new THREE.Vector3(0, 4.9, -1.2), new THREE.Vector3(0, 0.9, -1.6)]);
      sail.computeVertexNormals();
      put(sail, col(i % 3 ? '#f6e8d2' : '#ead2b6', { side: THREE.DoubleSide }), 0.05, 0.4, 0, true, b);
      b.userData.ph = i; gulls.push(b);
    }
    // le montagne lontane oltre il golfo, nella foschia dell'alba
    for (let i = 0; i < 9; i++) B.add(placed(new THREE.IcosahedronGeometry(70 + 40 * hash(i, 1, 94), 1), GX - 500 + 140 * i, SEA - 20, GZ - 620 - 60 * hash(i, 2, 94), { s: [2.2, 0.55, 1] }), col('#8a5a9a'));
    scene.userData.gulls = birds(scene, white, 6, { cx: GX + 4, cy: 2, cz: GZ - 25, r: 9, P, seed: 5, size: 0.45 });
  }

  // =================================================================================================================
  // NAPOLI, il VICOLO del Settecento, di giorno
  // =================================================================================================================
  {
    const VX = VICOLO[0], VZ = VICOLO[1], SW2 = 2.6;                                // metà larghezza della strada
    const W_ = {};
    for (const n of ['finestra_vetro', 'finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana', 'persiana_chiusa']) W_[n] = await matTex(n, [1, 1], { group: 'windows', soft: ST.soft * 0.5 });
    const basoli = ptex(32, (x, y) => {                                              // basoli di pietra lavica, posati di sbieco
      const u = (x + y) % 16, v = (x - y + 64) % 16;
      if (u === 0 || v === 0) return ['grigi', 0.5];
      return ['grigi', 0.72 + 0.1 * (hash((x + y) >> 4, (x - y + 64) >> 4, 41) - 0.5) + (hash(x, y, 42) > 0.93 ? 0.12 : 0)];
    });
    const piperno = ptex(16, (x, y) => ['grigi', 0.3 + 0.15 * (hash(x >> 1, y >> 1, 43) - 0.5)]);
    const TV = ['#e4b45a', '#ecac7e', '#f4d07c', '#d97a48', '#f6e8d2', '#e99a9d', '#d4b498', '#f2b984'];
    putW(new THREE.BoxGeometry(2 * SW2, 0.1, 96), basoli, VX, -0.05, VZ - 38, 0.9);
    const ironM = col('#202755'), cloth = ['#f6e8d2', '#c62a24', '#7bbbdc', '#fff6ec', '#f4d07c', '#e99a9d'].map(h => col(h, { side: THREE.DoubleSide }));
    // i palazzi, due file (facciate verso la strada)
    for (const sd of [-1, 1]) {
      let z = VZ + 8;
      for (let i = 0; z > VZ - 82; i++) {
        const len = 7 + 3 * hash(i, sd + 3, 44), h = 13 + 7 * hash(i, sd + 5, 44), d = 9, x = VX + sd * (SW2 + d / 2), zc = z - len / 2;
        putW(new THREE.BoxGeometry(d, h, len - 0.05), tint(TV[(i * 3 + (sd > 0 ? 1 : 0)) % 8], 0.08), x, h / 2, zc);
        putW(new THREE.BoxGeometry(0.12, 1.1, len), piperno, VX + sd * (SW2 - 0.05), 0.55, zc);            // zoccolo di piperno
        put(new THREE.BoxGeometry(0.4, 0.3, len), white, VX + sd * (SW2 - 0.15), h - 0.15, zc, false);   // cornicione
        const fx = VX + sd * (SW2 - 0.03), ry = -sd * Math.PI / 2;
        // piano terra: portone ad arco di piperno (scuro) e bassi
        { const g = put(new THREE.PlaneGeometry(1.6, 2.4), col('#2e1414'), fx + sd * -0.01, 1.2, zc, false); g.rotation.y = ry;
          const a = put(new THREE.TorusGeometry(0.95, 0.16, 4, 12, Math.PI), piperno, fx - sd * 0.05, 2.4, zc); a.rotation.y = ry;
          const ac = put(new THREE.CircleGeometry(0.8, 12, 0, Math.PI), col('#2e1414'), fx - sd * 0.01, 2.4, zc, false); ac.rotation.y = ry; }
        // piani: finestre con le persiane verdi, balconi di ferro, panni stesi
        const floors = Math.floor((h - 3.5) / 3.2), cols = Math.max(1, Math.round(len / 2.6));
        for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) {
          const wz = z - (c + 0.5) * len / cols, wy = 4.6 + f * 3.2;
          windowAt(scene, surf, W_, fx - sd * 0.01, wy, wz, ry, i * 31 + f * 7 + c + (sd > 0 ? 500 : 0), { w: 0.95, h: 1.7, glowBias: 0.1 });
          if (hash(i * 9 + c, f, 45 + sd) > 0.45) {
            put(new THREE.BoxGeometry(0.75, 0.1, 1.4), piperno, fx - sd * 0.37, wy - 0.85, wz);
            put(new THREE.BoxGeometry(0.05, 0.05, 1.4), ironM, fx - sd * 0.72, wy + 0.02, wz, false);               // corrimano
            for (let b = 0; b < 8; b++) put(new THREE.BoxGeometry(0.025, 0.85, 0.025), ironM, fx - sd * 0.72, wy - 0.4, wz - 0.66 + b * 0.19, false);   // sbarre
            for (const e of [-0.68, 0.68]) put(new THREE.BoxGeometry(0.7, 0.05, 0.05), ironM, fx - sd * 0.37, wy + 0.02, wz + e, false);
            if (hash(i + c, f, 46) > 0.55) for (let k = 0; k < 2; k++) B.add(placed(new THREE.IcosahedronGeometry(0.18, 0), fx - sd * 0.55, wy - 0.6, wz - 0.35 + 0.7 * k), k ? col('#4e9a34') : col('#c62a24'));   // vasi di fiori
          }
        }
        z -= len;
      }
    }
    // panni stesi attraverso il vicolo (fili da un balcone all'altro)
    for (let k = 0; k < 7; k++) {
      const zz = VZ - 4 - 9.5 * k, yy = 7.2 + 3.2 * (k % 3);
      put(new THREE.CylinderGeometry(0.01, 0.01, 2 * SW2, 3), iron, VX, yy, zz, false).rotation.z = Math.PI / 2;
      for (let j = 0; j < 5; j++) { const pn = put(new THREE.PlaneGeometry(0.55 + 0.25 * hash(j, k, 47), 0.8 + 0.3 * hash(k, j, 47)), cloth[(j + k) % 6], VX - SW2 + 0.6 + j * 0.95, yy - 0.45, zz, false); pn.userData.cloth = 1; }
    }
    // il banco della PIZZA DI STRADA (Settecento): tavolaccio, pizze piegate, la stufa di rame; le ceste di pomodori
    {
      const bx = VX + 1.55, bz = VZ - 3.0;
      put(new THREE.BoxGeometry(0.9, 0.08, 1.8), wood, bx, 0.85, bz);
      for (const [a, b] of [[-1, -1], [-1, 1], [1, -1], [1, 1]]) put(new THREE.BoxGeometry(0.07, 0.85, 0.07), woodD, bx + a * 0.38, 0.42, bz + b * 0.82);
      put(new THREE.BoxGeometry(0.85, 0.01, 1.7), col('#f4ece0'), bx, 0.895, bz, false);
      for (let k = 0; k < 3; k++) pizza(bx - 0.05, 0.9 + 0.035 * k, bz - 0.45, { r: 0.17, seed: 20 + k });               // pila di pizze
      for (let k = 0; k < 3; k++) { const pf = put(new THREE.CylinderGeometry(0.15, 0.15, 0.05, 12, 1, false, 0, Math.PI), crust, bx - 0.1, 0.93, bz + 0.1 + 0.3 * k); pf.rotation.z = Math.PI / 2; pf.rotation.y = Math.PI / 2; }   // a portafoglio
      put(new THREE.CylinderGeometry(0.15, 0.14, 0.24, 12), col('#c05828'), bx + 0.1, 1.02, bz + 0.62);          // la stufa di rame
      put(new THREE.ConeGeometry(0.17, 0.13, 12), col('#dc7c3a'), bx + 0.1, 1.2, bz + 0.62);
      put(new THREE.SphereGeometry(0.03, 6, 4), col('#f0a458'), bx + 0.1, 1.28, bz + 0.62);
      // ceste di pomodori (arrivati dalle Americhe) dall'altra parte
      for (let c = 0; c < 3; c++) {
        const cx = VX - 1.9, cz = VZ - 1.5 - 1.0 * c;
        put(new THREE.CylinderGeometry(0.33, 0.27, 0.32, 10), col('#c98446'), cx, 0.16, cz);
        for (let k = 0; k < 9; k++) put(new THREE.SphereGeometry(0.075, 6, 4), col(k % 4 ? '#d83424' : '#f05a34'), cx + 0.18 * Math.cos(k * 2.4) * Math.sqrt(k / 9), 0.34 + 0.03 * (k % 2), cz + 0.18 * Math.sin(k * 2.4) * Math.sqrt(k / 9), false);
      }
      put(new THREE.BoxGeometry(0.5, 0.4, 0.4), woodL, VX - 1.95, 0.2, VZ - 4.6);
    }
    // in fondo: il vicolo scende verso il mare, il golfo e il VESUVIO a due gobbe
    putW(new THREE.BoxGeometry(2 * SW2 + 1, 0.8, 0.4), piperno, VX, 0.4, VZ - 82);
    { const seaV = put(new THREE.PlaneGeometry(6000, 3000), col('#2a74a0'), VX, -40, VZ - 1600, false); seaV.rotation.x = -Math.PI / 2; }
    // (Vesuvio tolto dal vicolo: in fondo alla strada non si leggeva; arriva nella scena del 1889)


    B.add(placed(new THREE.BoxGeometry(2600, 40, 300), VX, -40, VZ - 1500), col('#f4d07c'));                                    // la città sulla riva
  }

  // =================================================================================================================
  // NAPOLI 1889, LARGO DI PALAZZO (piazza del Plebiscito), al tramonto
  // =================================================================================================================
  {
    const PX = PLEBISCITO[0], PZ = PLEBISCITO[1];
    const W_ = {};
    for (const n of ['finestra_vetro', 'finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana', 'persiana_chiusa']) W_[n] = await matTex(n, [1, 1], { group: 'windows', soft: ST.soft * 0.5 });
    // ---- materiali: pietra vera (travertino, intonaci della libreria) e texture in pixel per i dettagli
    const trav = await matTex('travertino', [1, 1], { soft: ST.soft });
    const stone = (h) => surf({ map: trav, color: new THREE.Color(h) });
    const marmo = stone('#fbf6ee'), marmoS = stone('#e2dad0'), pietraG = stone('#d4ccc4');
    const into = {};
    for (const n of ['intonaco_giallo', 'intonaco_ocra', 'intonaco_rosa', 'intonaco_bianco']) into[n] = await matTex(n, [1, 1], { soft: ST.soft });
    const intonaco = (n, h = '#ffffff') => surf({ map: into[n], color: new THREE.Color(h) });
    const colM = surf({ map: TX.scanalature(6) }), colMd = surf({ map: TX.scanalature(5) }), piombo = surf({ map: TX.piombo(5) });
    const bugG = surf({ map: TX.bugnato('pietra', 0.62) }), bugR = surf({ map: TX.bugnato('intonaco', 0.42) });
    const fregio = surf({ map: TX.fregioDorico() }), balaustra = surf({ map: TX.balaustra() }), ventaglio = surf({ map: TX.ventaglio() });
    const bronzo = col('#4a5446'), buio = col('#2a2226'), portaM = col('#4a2a1e'), lead = col('#8a8c9e');
    const K = { B, surf, scene, W_, worldUV, placed, windowAt, M: { marmo, marmoS, buio, ferro: iron, scanalata: colM, scanalataD: colMd } };
    putW(new THREE.BoxGeometry(240, 0.1, 200), ventaglio, PX, -0.05, PZ - 30, 6);
    // fascia di lastre chiare davanti alla basilica e al colonnato (come nella foto)
    putW(new THREE.BoxGeometry(120, 0.11, 7), Mt.lastricato, PX, -0.04, PZ - 44, 1.6);

    const statua = (x, y, z, sc = 1) => statuaA(K, x, y, z, sc);
    // ================= la basilica di San Francesco di Paola =================
    const BZ = PZ - 52;                                                              // fronte del pronao
    for (let k = 0; k < 4; k++) putW(new THREE.BoxGeometry(38 - k * 1.4, 0.3, 9.6 - k * 0.8), k % 2 ? marmo : marmoS, PX, 0.15 + k * 0.3, BZ + 2.6 - k * 0.4, 2);   // scalinata
    const CH = 11.5, CY = 1.2;
    const ionica = (cx, cz) => colonnaIonica(K, cx, CY, cz, CH, 0.75);
    for (let i = 0; i < 6; i++) ionica(PX - 12.5 + i * 5, BZ);
    for (const sx of [-1, 1]) { ionica(PX + sx * 12.5, BZ - 4); ionica(PX + sx * 7.5, BZ - 4); }
    // trabeazione: architrave a tre fasce, fregio, cornice con i dentelli
    const TY = CY + CH;
    for (let k = 0; k < 3; k++) putW(new THREE.BoxGeometry(30.6 + k * 0.25, 0.42, 8 + k * 0.15), k % 2 ? marmoS : marmo, PX, TY + 0.21 + k * 0.42, BZ - 3, 2);
    putW(new THREE.BoxGeometry(30.4, 1.4, 7.9), marmo, PX, TY + 1.97, BZ - 3, 2);                       // fregio (liscio: niente scritte)
    for (let i = 0; i < 64; i++) B.add(placed(new THREE.BoxGeometry(0.24, 0.3, 0.3), PX - 15.6 + i * 0.5, TY + 2.82, BZ + 1.05), marmo);   // dentelli
    putW(new THREE.BoxGeometry(32.2, 0.5, 8.9), marmo, PX, TY + 3.22, BZ - 3, 2);                         // gocciolatoio
    // frontone: timpano incassato e due cornici inclinate che sporgono
    const FY = TY + 3.47, FH = 5.4, FW = 16.1;
    { const tim = new THREE.Shape(); tim.moveTo(-FW, 0); tim.lineTo(FW, 0); tim.lineTo(0, FH); tim.lineTo(-FW, 0);
      put(new THREE.ExtrudeGeometry(tim, { depth: 8.2, bevelEnabled: false }), marmoS, PX, FY, BZ - 7.3);
      const sl = Math.atan2(FH, FW), L = Math.hypot(FH, FW);
      for (const sd of [-1, 1]) {
        const g = new THREE.BoxGeometry(L + 0.6, 0.6, 9.0); g.rotateZ(sd * -sl);
        B.add(placed(g, PX + sd * FW / 2, FY + FH / 2 + 0.25, BZ - 3), marmo);
        const g2 = new THREE.BoxGeometry(L + 0.2, 0.25, 0.5); g2.rotateZ(sd * -sl);
        B.add(placed(g2, PX + sd * FW / 2, FY + FH / 2 - 0.25, BZ + 1.2), marmoS);                       // seconda modanatura
      }
      // figura appena accennata nel timpano: uno scudo ovale con due festoni (niente lettere)
      B.add(placed(new THREE.CylinderGeometry(1.0, 1.0, 0.3, 16), PX, FY + 1.9, BZ + 0.95, { rx: Math.PI / 2, s: [1, 1, 1.25] }), marmo);
      for (const sd of [-1, 1]) B.add(placed(new THREE.TorusGeometry(1.4, 0.16, 5, 10, Math.PI), PX + sd * 2.6, FY + 1.6, BZ + 0.95, { rx: Math.PI }), marmo);
    }
    statua(PX, FY + FH + 0.4, BZ - 1, 1.3); statua(PX - FW + 0.4, FY + 0.3, BZ - 1, 1.1); statua(PX + FW - 0.4, FY + 0.3, BZ - 1, 1.1);   // acroteri
    // fondo del portico: parete di travertino, portone di bronzo incorniciato, due nicchie con le statue
    putW(new THREE.BoxGeometry(29, CH, 0.6), pietraG, PX, CY + CH / 2, BZ - 6.6, 2.5);
    putW(new THREE.BoxGeometry(5.4, 8.4, 0.3), marmo, PX, CY + 4.2, BZ - 6.2, 2);
    put(new THREE.PlaneGeometry(4.2, 7.4), portaM, PX, CY + 3.7, BZ - 6.04, false);
    for (let r = 0; r < 4; r++) for (const sd of [-1, 1]) put(new THREE.PlaneGeometry(1.6, 1.4), col('#6a3e28'), PX + sd * 1.0, CY + 1.2 + r * 1.75, BZ - 6.02, false);  // formelle
    for (const sd of [-1, 1]) {
      put(new THREE.PlaneGeometry(2.2, 5.2), buio, PX + sd * 8, CY + 4.2, BZ - 6.28, false);
      const a = put(new THREE.CircleGeometry(1.1, 12, 0, Math.PI), buio, PX + sd * 8, CY + 6.8, BZ - 6.28, false);
      statua(PX + sd * 8, CY + 1.6, BZ - 6.0, 1.1);
    }
    // rotonda: tamburo con lesene, cornicione, attico con finestre, cupola di piombo a gradoni, lanterna
    const RZ = BZ - 24, RR = 19;
    putW(new THREE.CylinderGeometry(RR, RR, 22, 48), pietraG, PX, 11, RZ, 3);
    for (let i = 0; i < 32; i++) { const a = i / 32 * Math.PI * 2; B.add(placed(new THREE.BoxGeometry(1.0, 20, 0.5), PX + Math.sin(a) * (RR + 0.2), 11, RZ + Math.cos(a) * (RR + 0.2), { ry: a }), marmoS); }
    B.add(placed(new THREE.CylinderGeometry(RR + 0.9, RR + 0.9, 1.2, 48), PX, 21.6, RZ), marmo);
    B.add(placed(new THREE.CylinderGeometry(RR + 0.5, RR + 0.5, 0.5, 48), PX, 22.4, RZ), marmoS);
    putW(new THREE.CylinderGeometry(RR - 0.3, RR - 0.3, 3.2, 48), pietraG, PX, 24.2, RZ, 3);
    for (let i = 0; i < 16; i++) { const a = (i + 0.5) / 16 * Math.PI * 2; const w = put(new THREE.PlaneGeometry(1.4, 1.6), buio, PX + Math.sin(a) * (RR - 0.25), 24.2, RZ + Math.cos(a) * (RR - 0.25), false); w.rotation.y = a; }
    for (let k = 0; k < 3; k++) B.add(placed(new THREE.CylinderGeometry(RR - 1.2 - k * 1.1, RR - 0.6 - k * 1.1, 0.7, 48), PX, 26.1 + k * 0.7, RZ), marmoS);   // gradoni
    B.add(placed(new THREE.SphereGeometry(RR - 2.5, 48, 16, 0, Math.PI * 2, 0, Math.PI / 2), PX, 27.5, RZ, { s: [1, 0.8, 1] }), piombo);
    const LY = 27.5 + (RR - 2.5) * 0.8;
    B.add(placed(new THREE.CylinderGeometry(3.2, 3.2, 0.5, 16), LY > 0 ? PX : PX, LY - 0.1, RZ), marmo);
    for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; B.add(placed(new THREE.CylinderGeometry(0.22, 0.22, 3.2, 6), PX + Math.sin(a) * 2.6, LY + 1.7, RZ + Math.cos(a) * 2.6), marmo); }
    B.add(placed(new THREE.CylinderGeometry(2.1, 2.1, 3.2, 12), PX, LY + 1.7, RZ), buio);
    B.add(placed(new THREE.CylinderGeometry(3.1, 3.1, 0.5, 16), PX, LY + 3.5, RZ), marmo);
    B.add(placed(new THREE.SphereGeometry(2.8, 16, 6, 0, Math.PI * 2, 0, Math.PI / 2), PX, LY + 3.7, RZ, { s: [1, 0.8, 1] }), piombo);
    B.add(placed(new THREE.SphereGeometry(0.4, 8, 6), PX, LY + 6.1, RZ), marmo);
    B.add(placed(new THREE.BoxGeometry(0.3, 3.0, 0.3), PX, LY + 7.6, RZ), iron); B.add(placed(new THREE.BoxGeometry(1.5, 0.3, 0.3), PX, LY + 8.2, RZ), iron);
    for (const sx of [-1, 1]) {                                                     // le due cupolette ai lati, con lanterna
      const dx = PX + sx * 26, dz = BZ - 8;
      putW(new THREE.CylinderGeometry(6.5, 6.5, 15, 32), pietraG, dx, 7.5, dz, 3);
      for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; B.add(placed(new THREE.BoxGeometry(0.6, 13.5, 0.3), dx + Math.sin(a) * 6.6, 7, dz + Math.cos(a) * 6.6, { ry: a }), marmoS); }
      B.add(placed(new THREE.CylinderGeometry(7.1, 7.1, 0.9, 32), dx, 14.8, dz), marmo);
      B.add(placed(new THREE.SphereGeometry(6.2, 32, 10, 0, Math.PI * 2, 0, Math.PI / 2), dx, 15.3, dz, { s: [1, 0.85, 1] }), piombo);
      B.add(placed(new THREE.CylinderGeometry(0.9, 1.0, 1.8, 8), dx, 21.4, dz), marmo);
      B.add(placed(new THREE.SphereGeometry(0.9, 8, 5, 0, Math.PI * 2, 0, Math.PI / 2), dx, 22.3, dz), lead);
      // corpo basso che lega cupoletta e pronao, con una finestra a lunetta
      putW(new THREE.BoxGeometry(8, 12, 10), pietraG, PX + sx * 17.5, 6, BZ - 7, 2.5);
      put(new THREE.BoxGeometry(8.4, 0.8, 10.4), marmo, PX + sx * 17.5, 12.2, BZ - 7);
    }
    // ================= il colonnato a emiciclo (dorico, doppia fila) e i due bracci dritti =================
    const CC = [PX, PZ - 14], CR = 40, CHd = 8.5;
    const colonna = (x, z) => colonnaDorica(K, x, z, CHd, 0.55);
    const tratto = (x0, z0, x1, z1, wD) => {                                        // trabeazione, attico, fondo, tetto tra due punti
      const len = Math.hypot(x1 - x0, z1 - z0) + 0.05, ry = Math.atan2(x1 - x0, z1 - z0), mx = (x0 + x1) / 2, mz = (z0 + z1) / 2;
      const nx = (z1 - z0) / len, nz = -(x1 - x0) / len;
      const at = (d) => [mx + nx * d, mz + nz * d];
      let q = at(wD / 2);
      B.add(placed(new THREE.BoxGeometry(wD + 1.4, 0.9, len), q[0], CHd + 0.55, q[1], { ry }), marmoS);                 // architrave
      q = at(-0.68); { const g = new THREE.BoxGeometry(0.12, 1.0, len); B.add(placed(worldUV(g, 1.2), q[0], CHd + 1.5, q[1], { ry }), fregio); }   // fregio dorico (fronte)
      q = at(wD / 2); B.add(placed(new THREE.BoxGeometry(wD + 1.3, 1.0, len), q[0], CHd + 1.5, q[1], { ry }), marmo);
      q = at(wD / 2 - 0.15); B.add(placed(new THREE.BoxGeometry(wD + 2.0, 0.35, len), q[0], CHd + 2.15, q[1], { ry }), marmo);  // cornice
      q = at(-0.55); { const g = new THREE.BoxGeometry(0.15, 1.2, len); B.add(placed(worldUV(g, 1.0), q[0], CHd + 2.95, q[1], { ry }), balaustra); }  // balaustra
      q = at(wD / 2 + 0.3); B.add(placed(new THREE.BoxGeometry(wD + 0.6, 1.2, len), q[0], CHd + 2.95, q[1], { ry }), marmoS);
      q = at(wD + 2.6); { const g = new THREE.BoxGeometry(0.5, CHd, len); B.add(placed(worldUV(g, 2.5), q[0], CHd / 2, q[1], { ry }), pietraG); }  // fondo del portico
      q = at(wD + 2.3); B.add(placed(new THREE.BoxGeometry(0.1, 4.2, Math.min(2.2, len * 0.5)), q[0], 2.1, q[1], { ry }), buio);      // porta nel fondo
      q = at(wD / 2 + 1.2); B.add(placed(new THREE.BoxGeometry(wD + 3.0, 0.12, len), q[0], 0.06, q[1], { ry }), Mt.lastricato);
      q = at(wD / 2 + 1.2); B.add(placed(new THREE.BoxGeometry(wD + 3.0, 0.3, len), q[0], CHd + 0.08, q[1], { ry }), pietraG);   // soffitto
    };
    let prev = null;
    for (let a = Math.PI + 0.02; a <= 2 * Math.PI - 0.02; a += 3.4 / CR) {
      if (Math.abs(a - 1.5 * Math.PI) < 0.42) { prev = null; continue; }                // qui c'è il pronao
      const x = CC[0] + CR * Math.cos(a), z = CC[1] + CR * Math.sin(a);
      colonna(x, z); colonna(CC[0] + (CR + 3.4) * Math.cos(a), CC[1] + (CR + 3.4) * Math.sin(a));
      if (prev) tratto(prev.x, prev.z, x, z, 3.4);
      prev = { x, z };
    }
    for (const sx of [-1, 1]) {                                                     // bracci dritti verso il palazzo reale
      const x = CC[0] + sx * CR, xo = x + sx * 3.4;
      for (let z = CC[1] + 3.4; z < CC[1] + 30; z += 3.4) { colonna(x, z); colonna(xo, z); }
      for (let z = CC[1]; z < CC[1] + 30; z += 3.4) sx < 0 ? tratto(x, z + 3.4, x, z, 3.4) : tratto(x, z, x, z + 3.4, 3.4);
    }
    // ================= le due statue equestri =================
    for (const sx of [-1, 1]) {
      const qx = PX + sx * 19, qz = PZ - 24;
      putW(new THREE.BoxGeometry(3.4, 0.5, 6.6), marmoS, qx, 0.25, qz, 1.5);
      putW(new THREE.BoxGeometry(2.6, 3.8, 5.6), marmo, qx, 2.4, qz, 1.5);
      for (const [w, y] of [[3.0, 4.45], [3.2, 0.62]]) putW(new THREE.BoxGeometry(w, 0.3, w * 2.05), marmoS, qx, y, qz, 1.5);   // cornici del piedistallo
      for (const sd of [-1, 1]) put(new THREE.PlaneGeometry(3.6, 2.2), marmoS, qx + sd * 1.31, 2.4, qz, false).rotation.y = sd * Math.PI / 2;   // specchiature
      const g = new THREE.Group(); g.position.set(qx, 4.6, qz); scene.add(g);
      const pz = (geo, x, y, z, o = {}) => { const m = new THREE.Mesh(placed(geo, x, y, z, o), bronzo); m.castShadow = true; g.add(m); };
      pz(new THREE.SphereGeometry(0.75, 12, 8), 0, 2.0, 0, { s: [0.85, 0.95, 2.0] });
      pz(new THREE.CylinderGeometry(0.3, 0.42, 1.1, 8), 0, 2.75, 1.2, { rx: 0.6 });
      pz(new THREE.BoxGeometry(0.4, 0.45, 0.9), 0, 3.2, 1.65, { rx: 0.9 });
      for (const [lx, lz] of [[-0.35, 1.0], [0.35, 1.0], [-0.35, -1.0], [0.35, -1.0]]) pz(new THREE.CylinderGeometry(0.16, 0.12, 1.5, 6), lx, 0.75, lz);
      pz(new THREE.CylinderGeometry(0.08, 0.22, 1.2, 6), 0, 1.7, -1.55, { rx: -0.4 });
      pz(new THREE.CylinderGeometry(0.3, 0.38, 1.3, 8), 0, 3.25, -0.1);
      pz(new THREE.SphereGeometry(0.26, 8, 6), 0, 4.1, -0.05);
    }
    // ================= lampioni a gas a tre bracci (accesi al tramonto) =================
    const lampGlow = glow('#ffd88a');
    for (const [lx, lz] of [[-12, -6], [12, -6], [-26, 6], [26, 6], [-8, 14], [8, 14]]) lampioneGas(K, PX + lx, PZ + lz, { glow: lampGlow, iron, lampLight });
    // ================= la carrozza della regina, PARCHEGGIATA (senza cavalli: le stanghe a terra) =================
    // battuta del parcheggiatore abusivo. Berlina chiusa laccata blu notte con filetti d'oro, ruote a raggi rosse.
    {
      const cx = PX + 16, cz = PZ + 4, g = new THREE.Group(); g.position.set(cx, 0, cz); g.rotation.y = -0.5; scene.add(g);
      const lacca = col('#1c2448'), oro = col('#e0b040'), rossoR = col('#a8281e'), vetro = col('#3a4a6a'), cuoio = col('#3a2018');
      const add = (geo, m, x, y, z, o = {}) => { const me = new THREE.Mesh(placed(geo, x, y, z, o), m); me.castShadow = me.receiveShadow = true; g.add(me); return me; };
      add(new THREE.BoxGeometry(1.5, 0.9, 2.0), lacca, 0, 1.25, 0);                                   // cassa bassa
      add(new THREE.CylinderGeometry(0.75, 0.75, 1.5, 16, 1, false, Math.PI, Math.PI), lacca, 0, 0.82, 0, { rz: Math.PI / 2 });   // fondo curvo
      add(new THREE.BoxGeometry(1.4, 1.0, 1.7), lacca, 0, 2.2, 0);                                    // abitacolo
      add(new THREE.BoxGeometry(1.6, 0.14, 1.9), lacca, 0, 2.77, 0);                                  // tetto
      add(new THREE.BoxGeometry(1.2, 0.1, 1.5), oro, 0, 2.88, 0);                                     // bordo dorato del tetto
      for (const [x, z] of [[-0.6, -0.75], [0.6, -0.75], [-0.6, 0.75], [0.6, 0.75]]) add(new THREE.SphereGeometry(0.08, 8, 6), oro, x, 3.0, z);   // pomoli
      for (const sd of [-1, 1]) {
        add(new THREE.PlaneGeometry(0.9, 0.6), vetro, sd * 0.71, 2.3, 0.35, { ry: sd * Math.PI / 2 });          // finestrino
        add(new THREE.PlaneGeometry(0.5, 0.6), vetro, sd * 0.71, 2.3, -0.45, { ry: sd * Math.PI / 2 });
        add(new THREE.BoxGeometry(0.03, 0.05, 1.7), oro, sd * 0.72, 1.72, 0);                                    // filetti d'oro
        add(new THREE.BoxGeometry(0.03, 0.05, 1.9), oro, sd * 0.76, 0.85, 0);
        add(new THREE.BoxGeometry(0.03, 0.9, 0.05), oro, sd * 0.72, 2.2, -0.05);                                  // stipite della porta
        add(new THREE.CylinderGeometry(0.05, 0.05, 0.25, 6), oro, sd * 0.78, 1.6, -0.05, { rz: Math.PI / 2 });  // maniglia
        add(new THREE.BoxGeometry(0.4, 0.06, 0.25), cuoio, sd * 0.85, 0.55, -0.05);                               // predellino
        // ruote a raggi: dietro grandi, davanti piccole
        for (const [wz, R] of [[-0.75, 0.72], [0.95, 0.5]]) {
          const wx = sd * 0.95;
          add(new THREE.TorusGeometry(R, 0.05, 6, 24), iron, wx, R, wz, { ry: Math.PI / 2 });
          add(new THREE.TorusGeometry(R - 0.06, 0.04, 6, 24), rossoR, wx, R, wz, { ry: Math.PI / 2 });
          add(new THREE.CylinderGeometry(0.1, 0.1, 0.22, 10), oro, wx, R, wz, { rz: Math.PI / 2 });
          for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; add(new THREE.BoxGeometry(0.03, R - 0.08, 0.03), rossoR, wx, R + Math.cos(a) * (R - 0.08) / 2, wz + Math.sin(a) * (R - 0.08) / 2, { rx: a }); }
        }
        add(new THREE.CylinderGeometry(0.035, 0.035, 2.4, 6), wood, sd * 0.4, 0.45, 2.3, { rx: Math.PI / 2 - 0.32 });   // stanghe appoggiate a terra
        add(new THREE.BoxGeometry(0.16, 0.26, 0.16), oro, sd * 0.62, 2.1, 1.0);                                 // lanterne
        add(new THREE.BoxGeometry(0.11, 0.18, 0.11), glow('#ffe0a0'), sd * 0.62, 2.1, 1.0);
      }
      add(new THREE.CylinderGeometry(0.06, 0.06, 1.9, 6), iron, 0, 0.75, -0.75, { rz: Math.PI / 2 });           // assi
      add(new THREE.CylinderGeometry(0.06, 0.06, 1.9, 6), iron, 0, 0.5, 0.95, { rz: Math.PI / 2 });
      add(new THREE.BoxGeometry(1.2, 0.5, 0.6), lacca, 0, 1.9, 1.25);                                  // cassetta del cocchiere
      add(new THREE.BoxGeometry(1.2, 0.12, 0.6), cuoio, 0, 2.2, 1.25);
      add(new THREE.BoxGeometry(0.9, 0.06, 0.35), cuoio, 0, 1.2, 1.55);                                // pedana
      add(new THREE.CylinderGeometry(0.22, 0.22, 0.04, 16), oro, 0, 2.2, 1.06 - 0.02, { rx: Math.PI / 2 });   // stemma tondo (senza lettere)
    }
    // ================= la pizza "tricolore": tavolino con tovaglia e la margherita su un vassoio d'argento =================
    {
      const tx = PX + 12.6, tz = PZ + 8.2;
      put(new THREE.CylinderGeometry(0.42, 0.42, 0.04, 20), white, tx, 0.78, tz);
      put(new THREE.CylinderGeometry(0.44, 0.48, 0.3, 20, 1, true), col('#fff6ec', { side: THREE.DoubleSide }), tx, 0.64, tz, false);   // tovaglia che scende
      put(new THREE.CylinderGeometry(0.05, 0.07, 0.75, 8), woodD, tx, 0.38, tz);
      put(new THREE.CylinderGeometry(0.28, 0.28, 0.03, 6), woodD, tx, 0.015, tz);
      put(new THREE.CylinderGeometry(0.27, 0.25, 0.02, 24), steel, tx, 0.81, tz);
      pizza(tx, 0.82, tz, { r: 0.21, seed: 18 });
    }
    // ================= i palazzi dietro il colonnato =================
    const TP = [['intonaco_giallo', '#fff4e0'], ['intonaco_rosa', '#e88a70'], ['intonaco_ocra', '#ffe0b0'], ['intonaco_bianco', '#f6e6cc'], ['intonaco_ocra', '#f0a070'], ['intonaco_giallo', '#ffffff']];
    const palazzo = (x, z, ry, w, h, i) => palazzoA(K, x, z, ry, w, h, { muro: intonaco(TP[i % TP.length][0], TP[i % TP.length][1]), bug: i % 2 ? bugR : bugG, seed: i });
    for (let i = 0; i < 9; i++) {
      const a = Math.PI + 0.25 + i * (Math.PI - 0.5) / 8, rr = CR + 22 + 6 * hash(i, 2, 61);
      if (Math.abs(a - 1.5 * Math.PI) < 0.5) continue;
      const x = CC[0] + rr * Math.cos(a), z = CC[1] + rr * Math.sin(a), h = 18 + 8 * hash(i, 3, 61);
      palazzo(x, z, Math.atan2(CC[0] - x, CC[1] - z), 18, h, i);
    }
    for (const sx of [-1, 1]) palazzo(PX + sx * 62, PZ + 10, -sx * Math.PI / 2, 26, 22, sx > 0 ? 1 : 2);      // ai lati dei bracci
    // ================= alle spalle: il Palazzo Reale =================
    {
      const RZp = PZ + 48;
      const rosso = intonaco('intonaco_rosa', '#d06a50');
      putW(new THREE.BoxGeometry(150, 22, 12), rosso, PX, 11, RZp + 6, 3).castShadow = false;           // niente ombra: la piazza resta nel sole
      putW(new THREE.BoxGeometry(150, 6, 0.4), bugG, PX, 3, RZp - 0.1, 2.4).castShadow = false;
      for (const y of [6.2, 13.2]) put(new THREE.BoxGeometry(150, 0.4, 0.8), marmo, PX, y, RZp - 0.3, false);
      put(new THREE.BoxGeometry(151, 1.2, 1.4), marmo, PX, 22.2, RZp - 0.4, false);
      for (let i = -12; i <= 12; i++) {
        const x = PX + i * 5.6;
        put(new THREE.BoxGeometry(0.9, 15.5, 0.4), marmoS, x - 2.8, 14.0, RZp - 0.25, false);                     // lesene
        const a = put(new THREE.PlaneGeometry(3.4, 4.6), buio, x, 2.3, RZp - 0.32, false); a.rotation.y = Math.PI;   // arcate
        const ac = put(new THREE.CircleGeometry(1.7, 12, 0, Math.PI), buio, x, 4.6, RZp - 0.32, false); ac.rotation.y = Math.PI;
        for (const wy of [9.6, 16.6]) {
          put(new THREE.BoxGeometry(1.8, 2.8, 0.2), marmo, x, wy, RZp - 0.15, false);
          windowAt(scene, surf, W_, x, wy, RZp - 0.27, Math.PI, i * 13 + wy + 1300, { w: 1.3, h: 2.3, glowBias: 0.35, shutters: false });
        }
      }
    }
  }
  // =================================================================================================================
  // NAPOLI, IL BASSO DEL DOPOGUERRA, di giorno ("a ogge a otto")
  // =================================================================================================================
  {
    const QX = BASSO[0], QZ = BASSO[1], SW = 2.3;                                  // metà larghezza del vicolo
    const W_ = {};
    for (const n of ['finestra_vetro', 'finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana', 'persiana_chiusa']) W_[n] = await matTex(n, [1, 1], { group: 'windows', soft: ST.soft * 0.5 });
    const into = {};
    for (const n of ['intonaco_giallo', 'intonaco_ocra', 'intonaco_rosa', 'intonaco_bianco', 'tufo']) into[n] = await matTex(n, [1, 1], { soft: ST.soft });
    const intonaco = (n, h = '#ffffff') => surf({ map: into[n], color: new THREE.Color(h) });
    const pip = ptex(16, (x, y) => ['grigi', 0.36 + 0.12 * (hash(x >> 1, y >> 1, 81) - 0.5)]);          // piperno
    const marmoV = tint('#f4ece0', 0.2), buio = col('#2a2226');
    const K = { B, surf, scene, W_, worldUV, placed, windowAt, M: { marmo: marmoV, marmoS: tint('#d8d0c6', 0.1), buio, ferro: iron } };
        // i palazzi del vicolo (dal kit: intonaco, bugnato, cornici, persiane, balconcini), tinte popolari
    const TB = [['intonaco_rosa', '#f0a080'], ['intonaco_giallo', '#fff0d0'], ['intonaco_ocra', '#ffd8a0'], ['tufo', '#f0d8b0'], ['intonaco_bianco', '#f8e4c8'], ['intonaco_ocra', '#f4b078']];
    const bugT = surf({ map: TX.bugnato('pietra', 0.55) });
    putW(new THREE.BoxGeometry(60, 0.1, 110), surf({ map: TX.basoliSbieco() }), QX, -0.07, QZ - 25, 2.0);   // basoli grandi: meno rumore    // terra sotto tutto
    const dz0 = QZ - 0.2, dz1 = QZ - 2.6, DH = 3.0;                         // vano della porta del basso (z da dz1 a dz0)
    let slot = null;                                                         // il palazzo del basso prende il posto di uno della fila
    for (const sd of [-1, 1]) {
      let z = QZ + 16;
      for (let i = 0; z > QZ - 60; i++) {
        let w = 8 + 4 * hash(i, sd + 7, 82);
        const h = 14 + 6 * hash(i, sd + 9, 82);
        const isB = sd < 0 && !slot && z > dz0 && z - w < dz0 + 1.5;          // il palazzo che contiene la porta del basso
        if (isB) w = Math.max(w, z - (dz1 - 2.0)), z = Math.max(z, dz0 + 1.5);
        const zc = z - w / 2;
        if (isB) slot = { top: z, bot: z - w, h };
        else palazzoA(K, QX + sd * (SW + 5), zc, -sd * Math.PI / 2, w - 0.05, h, { muro: intonaco(...TB[(i * 2 + (sd > 0 ? 1 : 0)) % TB.length]), bug: bugT, seed: 200 + i * 3 + sd });
        z -= w;
      }
    }
    // ---- IL BASSO (a sinistra, il primo palazzo): facciata con il vano della porta, stanza vera dietro
    const FX = QX - SW, BZc = slot.top, BW = slot.top - slot.bot, BH = slot.h, RD = 4.2;   // FX = filo della facciata; la stanza è un vano dentro il palazzo
    {
      const muro = intonaco('intonaco_giallo', '#fff4dc');                 // chiaro: il basso è il protagonista e si legge anche in ombra
      putW(new THREE.BoxGeometry(10, BH - DH, BW), muro, FX - 5, DH + (BH - DH) / 2, BZc - BW / 2, 3);
      putW(new THREE.BoxGeometry(10, DH, BZc - dz0), muro, FX - 5, DH / 2, (BZc + dz0) / 2, 3);
      putW(new THREE.BoxGeometry(10, DH, dz1 - (BZc - BW)), muro, FX - 5, DH / 2, (dz1 + BZc - BW) / 2, 3);
      putW(new THREE.BoxGeometry(0.3, 1.0, BZc - dz0 - 0.35), pip, FX - 0.1, 0.5, (BZc + dz0 + 0.35) / 2, 1.2);     // zoccolo di piperno (non davanti alla porta)
      putW(new THREE.BoxGeometry(0.3, 1.0, dz1 - 0.35 - (BZc - BW)), pip, FX - 0.1, 0.5, (dz1 - 0.35 + BZc - BW) / 2, 1.2);
      // cornice di piperno del vano, con l'arco ribassato
      putW(new THREE.BoxGeometry(0.4, DH, 0.35), pip, FX + 0.05, DH / 2, dz0 + 0.17, 1.2);
      putW(new THREE.BoxGeometry(0.4, DH, 0.35), pip, FX + 0.05, DH / 2, dz1 - 0.17, 1.2);
      putW(new THREE.BoxGeometry(0.4, 0.4, dz0 - dz1 + 0.7), pip, FX + 0.05, DH + 0.2, (dz0 + dz1) / 2, 1.2);
      // finestre e balconcino del primo piano sopra il basso
      for (let c = 0, nc = Math.max(2, Math.round(BW / 2.8)); c < nc; c++) for (let f = 0; 5.4 + f * 3.4 < BH - 2; f++) { const wz = BZc - (c + 0.5) * BW / nc; windowAt(scene, surf, W_, FX + 0.02, 5.4 + f * 3.4, wz, Math.PI / 2, 300 + f * 7 + Math.round(wz * 3), { w: 0.95, h: 1.7, glowBias: 0.1 }); }
      put(new THREE.BoxGeometry(10.4, 0.5, BW + 0.4), marmoV, FX - 5, BH + 0.1, BZc - BW / 2);
      // LA STANZA: pavimento di maioliche, pareti a calce con lo zoccolo dipinto, soffitto a travi
      const RX = FX - RD / 2, RZ = (dz0 + dz1) / 2, RW = 4.6;
      const maioliche = ptex(16, (x, y) => (((x >> 3) + (y >> 3)) % 2) ? ['bianco', 0.85] : ['maiolica', 0.62]);   // scacchi bianco-azzurri, calmi
      putW(new THREE.BoxGeometry(RD, 0.06, RW), maioliche, RX, 0.03, RZ, 0.7);
      putW(new THREE.BoxGeometry(0.2, DH + 0.4, RW), tint('#f6ecdc', 0.2), FX - RD, DH / 2, RZ, 2);
      for (const e of [-1, 1]) putW(new THREE.BoxGeometry(RD, DH + 0.4, 0.2), tint('#f6ecdc', 0.2), RX, DH / 2, RZ + e * RW / 2, 2);
      for (const e of [-1, 1]) put(new THREE.BoxGeometry(RD, 1.0, 0.05), col('#7bbbdc'), RX, 0.5, RZ + e * (RW / 2 - 0.12), false);   // zoccolo azzurro
      put(new THREE.BoxGeometry(0.05, 1.0, RW), col('#7bbbdc'), FX - RD + 0.12, 0.5, RZ, false);
      for (let i = 0; i < 3; i++) put(new THREE.BoxGeometry(RD, 0.16, 0.16), wood, RX, DH - 0.1, RZ - 1.5 + i * 1.5, false);
      put(new THREE.BoxGeometry(RD, 0.06, RW), tint('#f6ecdc', 0.2), RX, DH + 0.02, RZ, false);   // soffitto a calce
      // (letto tolto: non si leggeva) credenza con i piatti
      const cz = RZ + 1.5;
      put(new THREE.BoxGeometry(0.5, 0.9, 1.4), wood, FX - RD + 0.35, 0.45, cz);
      put(new THREE.BoxGeometry(0.25, 1.0, 1.4), woodL, FX - RD + 0.22, 1.5, cz);
      for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) {
        const pl = put(new THREE.CylinderGeometry(0.13, 0.13, 0.02, 14), r ? col('#f4f0e8') : col('#e8f0f8'), FX - RD + 0.38, 1.25 + r * 0.45, cz - 0.5 + i * 0.33, false); pl.rotation.z = Math.PI / 2 - 0.2;
        put(new THREE.CylinderGeometry(0.07, 0.07, 0.022, 10), col('#3a6ab0'), FX - RD + 0.39, 1.25 + r * 0.45, cz - 0.5 + i * 0.33, false).rotation.z = Math.PI / 2 - 0.2;
      }
      // tavolino con la tovaglia a quadretti, una sedia; lampadina appesa al filo
      const quadri = ptex(16, (x, y) => [((x >> 2) + (y >> 2)) % 2 ? 'bianco' : 'pomodoro', ((x >> 2) + (y >> 2)) % 2 ? 0.9 : 0.5]);
      put(new THREE.BoxGeometry(0.9, 0.05, 0.9), quadri, RX + 0.3, 0.76, RZ + 0.2);
      put(new THREE.BoxGeometry(0.06, 0.74, 0.06), woodD, RX + 0.3, 0.37, RZ + 0.2);
      put(new THREE.CylinderGeometry(0.006, 0.006, 0.8, 4), iron, RX + 0.3, DH - 0.4, RZ, false);
      put(new THREE.SphereGeometry(0.07, 8, 6), glow('#fff0b0'), RX + 0.3, DH - 0.85, RZ, false);
      lampLight(RX + 0.3, DH - 0.9, RZ, 6, 5);
      // porta a due ante di legno spalancate (vetri in alto) e la tenda bianca mezza tirata
      for (const [ez, ry] of [[dz0, Math.PI / 2 - 0.05], [dz1, Math.PI / 2 + 0.05]]) {               // ante aperte verso l'interno
        const g = new THREE.Group(); g.position.set(FX - 0.3, 0, ez); g.rotation.y = ry; scene.add(g);
        const a = new THREE.Mesh(new THREE.BoxGeometry(0.06, DH - 0.1, 1.15), col('#3a6a4a')); a.position.set(0, (DH - 0.1) / 2, -0.58); a.castShadow = true; g.add(a);
      }
      // (tenda tolta: macchia bianca troppo forte)
      // ---- FUORI: la postazione della nonna. Tavolino, fornacella col carbone, padella d'olio, pizze fritte
      const px0 = FX + 0.9, pz0 = dz0 + 0.9;
      put(new THREE.BoxGeometry(0.9, 0.05, 0.7), woodL, px0, 0.78, pz0);
      for (const [a, b] of [[-0.4, -0.3], [0.4, -0.3], [-0.4, 0.3], [0.4, 0.3]]) put(new THREE.BoxGeometry(0.05, 0.76, 0.05), woodD, px0 + a, 0.38, pz0 + b);
      // carta paglia sul tavolo con le pizze fritte a mezzaluna, gonfie e dorate
      put(new THREE.BoxGeometry(0.6, 0.01, 0.5), col('#c89a62'), px0, 0.81, pz0, false);
      const fritta = (x, y, z, ry, s = 1) => {
        const g = new THREE.Mesh(new THREE.SphereGeometry(0.16 * s, 14, 8, 0, Math.PI), col('#f0b050')); g.scale.set(1, 0.42, 0.65);
        g.position.set(x, y, z); g.rotation.y = ry; g.castShadow = true; scene.add(g);
        const r = new THREE.Mesh(new THREE.TorusGeometry(0.16 * s, 0.02 * s, 4, 14, Math.PI), col('#c87a30')); r.scale.set(1, 0.65, 1);
        r.rotation.set(Math.PI / 2, 0, 0); const rg = new THREE.Group(); rg.add(r); rg.position.set(x, y, z); rg.rotation.y = ry; scene.add(rg);
        for (let i = 0; i < 2; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.02 * s, 5, 4), col('#ffe0a0')); b.position.set(x + (hash(i, 3, ry * 9) - 0.5) * 0.18 * s, y + 0.045 * s, z + (hash(i, 4, ry * 9) - 0.3) * 0.08 * s); scene.add(b); }
      };
      fritta(px0 - 0.12, 0.82, pz0 - 0.08, 0.3); fritta(px0 + 0.14, 0.82, pz0 + 0.1, 2.9); fritta(px0 - 0.02, 0.86, pz0 + 0.02, 1.4, 0.95);
      // fornacella di ghisa col carbone acceso e la padella grande con l'olio (una pizza dentro che frigge)
      const fx0 = px0 + 0.05, fz0 = pz0 + 1.0;
      put(new THREE.CylinderGeometry(0.2, 0.16, 0.36, 12), iron, fx0, 0.44, fz0);
      for (let i = 0; i < 3; i++) { const a = i / 3 * Math.PI * 2; put(new THREE.BoxGeometry(0.04, 0.25, 0.04), iron, fx0 + Math.sin(a) * 0.14, 0.13, fz0 + Math.cos(a) * 0.14); }
      put(new THREE.CylinderGeometry(0.18, 0.18, 0.04, 12), glow('#ff7a28'), fx0, 0.63, fz0, false);
      const brace = new THREE.PointLight(0xff8a3a, 0, 3, 1.6); brace.position.set(fx0, 0.85, fz0); brace.userData = { practical: 'lamp', base: 3 }; scene.add(brace);
      flick.push({ g: new THREE.Group(), L: brace, base: 3 });
      put(new THREE.CylinderGeometry(0.3, 0.24, 0.1, 20, 1, true), col('#3a3438', { side: THREE.DoubleSide }), fx0, 0.72, fz0);
      put(new THREE.CylinderGeometry(0.24, 0.24, 0.01, 20), col('#3a3438'), fx0, 0.67, fz0);
      put(new THREE.CylinderGeometry(0.28, 0.28, 0.01, 20), col('#4a2e14'), fx0, 0.745, fz0, false);                     // olio scuro: la pizza dorata si stacca
      put(new THREE.BoxGeometry(0.4, 0.03, 0.04), iron, fx0 + 0.48, 0.76, fz0, false);                                    // manico
      fritta(fx0 + 0.02, 0.75, fz0, 0.8, 0.9);
      // vasi di gerani sul gradino e un'immaginetta votiva senza volto (solo cornice e lumino)
      for (const [vz, c] of [[dz1 - 0.6, '#c62a24']]) {
        put(new THREE.CylinderGeometry(0.13, 0.1, 0.22, 10), col('#c05828'), FX + 0.2, 0.11, vz);
        B.add(placed(new THREE.IcosahedronGeometry(0.16, 0), FX + 0.2, 0.32, vz), col('#4e9a34'));
        for (let i = 0; i < 3; i++) B.add(placed(new THREE.SphereGeometry(0.05, 5, 4), FX + 0.2 + (hash(i, 1, vz) - 0.5) * 0.2, 0.42, vz + (hash(i, 2, vz) - 0.5) * 0.2), col(c));
      }
    }
    // panni stesi, bandierine tra i palazzi
    const clothB = ['#f6e8d2', '#c62a24', '#7bbbdc', '#fff6ec', '#f4d07c', '#e99a9d'].map(h => col(h, { side: THREE.DoubleSide }));
    for (let r = 0; r < 3; r++) {
      const z = QZ - 4 - r * 11, y = 6.2 + 2.6 * (r % 3);
      put(new THREE.CylinderGeometry(0.01, 0.01, 2 * SW, 4), iron, QX, y, z, false).rotation.z = Math.PI / 2;
      for (let i = 0; i < 6; i++) { const w = 0.35 + 0.3 * hash(i, r, 86), h = 0.5 + 0.4 * hash(i, r, 87);
        put(new THREE.PlaneGeometry(w, h), clothB[(i + r) % 6], QX - SW + 0.4 + i * (2 * SW - 0.8) / 5, y - h / 2, z + 0.01 * i, false); }
    }
  }

  // =================================================================================================================
  // ONTARIO 1962: il diner "spaziale" sulla strada, al tramonto. Dentro: banco rosso con gli sgabelli cromati,
  // pavimento a scacchi, divanetti rossi lungo le vetrate, lampade a cono; sul tavolo la PRIMA pizza all'ananas e la
  // lattina aperta (senza marca). Fuori: insegna su palo con lo Sputnik e la freccia al neon (forme, niente lettere),
  // macchina anni '50, pompa di benzina, scudo da strada stile Route 66 (i numeri solo con spec.route66_numeri).
  // Poche cose grandi e leggibili (regola di Giulio: se confonde, si toglie).
  // =================================================================================================================
  {
    const OX = ONTARIO[0], OZ = ONTARIO[1], H = 3.6;
    const red = col('#d42a2a'), redD = col('#9a1c22'), teal = col('#2ab0a8'), chrome = col('#c8c4d0');
    const asfalto = ptex(16, (x, y) => ['grigi', 0.36 + 0.08 * (hash(x, y, 91) - 0.5)]);
    putW(new THREE.BoxGeometry(500, 0.1, 500), ptex(16, (x, y) => ['prato', 0.5 + 0.1 * (hash(x >> 1, y >> 1, 92) - 0.5)]), OX, -0.09, OZ, 3);
    putW(new THREE.BoxGeometry(40, 0.1, 18), asfalto, OX, -0.06, OZ + 10, 2);                        // piazzale
    putW(new THREE.BoxGeometry(500, 0.1, 8), ptex(16, (x, y) => ['grigi', 0.24 + 0.05 * (hash(x, y, 93) - 0.5)]), OX, -0.05, OZ + 23, 2);   // la strada
    for (let i = -30; i <= 30; i++) put(new THREE.BoxGeometry(2.2, 0.01, 0.16), col('#f4c63c'), OX + i * 5, 0.0, OZ + 23, false);
    // ---- l'edificio: 18 x 9 m, facciata verso +z a OZ+2, tetto sporgente col bordo rosso
    const X0 = OX - 9, X1 = OX + 9, ZB = OZ - 7, ZF = OZ + 2;
    const scacchi = ptex(16, (x, y) => (((x >> 3) + (y >> 3)) % 2) ? ['bianco', 0.92] : ['grigi', 0.1]);
    putW(new THREE.BoxGeometry(18, 0.06, 9), scacchi, OX, 0.03, (ZB + ZF) / 2, 0.8);
    const crema = tint('#fff2dc', 0.15);
    putW(new THREE.BoxGeometry(18, H, 0.2), crema, OX, H / 2, ZB, 2);
    for (const x of [X0, X1]) putW(new THREE.BoxGeometry(0.2, H, 9), crema, x, H / 2, (ZB + ZF) / 2, 2);
    put(new THREE.BoxGeometry(18, 0.3, 0.05), red, OX, 1.6, ZB + 0.12, false);                        // fascia rossa e turchese
    put(new THREE.BoxGeometry(18, 0.12, 0.05), teal, OX, 1.85, ZB + 0.12, false);
    put(new THREE.BoxGeometry(19.6, 0.3, 10.6), white, OX, H + 0.15, (ZB + ZF) / 2 + 0.5);              // tetto
    put(new THREE.BoxGeometry(19.6, 0.55, 0.12), red, OX, H + 0.1, ZF + 0.86);                         // bordo rosso del tetto
    put(new THREE.BoxGeometry(19.6, 0.08, 0.14), chrome, OX, H - 0.2, ZF + 0.87, false);
    put(new THREE.BoxGeometry(18, 0.04, 9), glow('#f4e4cc'), OX, H - 0.02, (ZB + ZF) / 2, false);       // soffitto chiaro (luce diffusa)
    for (let i = 0; i < 3; i++) put(new THREE.BoxGeometry(14, 0.06, 0.35), glow('#fffaf0'), OX, H - 0.06, ZB + 1.5 + i * 2.6, false);   // tubi al neon bianchi
    { const L = new THREE.PointLight(0xfff0dc, 0, 16, 1.2); L.position.set(OX, H - 0.5, OZ - 2.5); L.userData = { practical: 'lamp', base: 14 }; scene.add(L); }
    // facciata: zoccolo d'acciaio con le righe rosse, vetrate (senza vetro: si vede dentro), fascia alta bianca
    for (const [a, b] of [[X0, OX - 0.8], [OX + 0.8, X1]]) {
      const w = b - a, c = (a + b) / 2;
      put(new THREE.BoxGeometry(w, 0.9, 0.15), chrome, c, 0.45, ZF);
      for (const y of [0.25, 0.55]) put(new THREE.BoxGeometry(w, 0.07, 0.17), red, c, y, ZF, false);
      for (let x = a; x <= b + 0.01; x += w / Math.round(w / 1.6)) put(new THREE.BoxGeometry(0.08, 1.75, 0.1), chrome, x, 1.78, ZF, false);
    }
    put(new THREE.BoxGeometry(18, H - 2.65, 0.15), white, OX, (H + 2.65) / 2, ZF);
    put(new THREE.BoxGeometry(18, 0.1, 0.17), red, OX, 2.7, ZF, false);
    for (const x of [OX - 0.8, OX + 0.8]) put(new THREE.BoxGeometry(0.12, 2.65, 0.18), chrome, x, 1.33, ZF);   // telaio della porta
    // pensilina "a boomerang" sopra la porta, turchese, su due paletti
    { const p = put(new THREE.BoxGeometry(3.6, 0.12, 3.0), teal, OX, H + 0.45, ZF + 1.5); p.rotation.x = -0.22; p.rotation.z = 0.08;
      for (const x of [OX - 1.5, OX + 1.5]) put(new THREE.CylinderGeometry(0.05, 0.05, H + 0.3, 6), chrome, x, (H + 0.3) / 2, ZF + 2.8); }
    // ---- dentro: il banco rosso lungo con gli sgabelli
    const CZ = ZB + 2.0;
    put(new THREE.BoxGeometry(11, 1.0, 0.7), red, OX - 0.5, 0.5, CZ);
    for (const y of [0.15, 0.88]) put(new THREE.BoxGeometry(11.04, 0.07, 0.72), chrome, OX - 0.5, y, CZ, false);
    put(new THREE.BoxGeometry(11.2, 0.05, 0.9), col('#f4f0e8'), OX - 0.5, 1.03, CZ);
    for (let x = OX - 5.5; x <= OX + 4.6; x += 0.92) {
      put(new THREE.CylinderGeometry(0.035, 0.035, 0.7, 6), chrome, x, 0.35, CZ + 0.75);
      put(new THREE.CylinderGeometry(0.16, 0.18, 0.03, 10), chrome, x, 0.02, CZ + 0.75, false);
      put(new THREE.CylinderGeometry(0.21, 0.2, 0.1, 12), red, x, 0.74, CZ + 0.75);
      put(new THREE.CylinderGeometry(0.215, 0.215, 0.03, 12), chrome, x, 0.69, CZ + 0.75, false);
    }
    // dietro il banco: mobile d'acciaio, caffettiera, torte sotto la campana, tazze sulla mensola, orologio a stella
    put(new THREE.BoxGeometry(11, 0.95, 0.5), chrome, OX - 0.5, 0.47, ZB + 0.4);
    put(new THREE.CylinderGeometry(0.2, 0.22, 0.6, 12), steel, OX - 4, 1.25, ZB + 0.4);
    for (const x of [OX - 1.5, OX + 1.5]) { put(new THREE.CylinderGeometry(0.22, 0.22, 0.06, 14), col('#e0a048'), x, 1.0, CZ, false);
      put(new THREE.SphereGeometry(0.26, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), col('#cfe8f0', { transparent: true, opacity: 0.45 }), x, 1.05, CZ, false); }
    put(new THREE.BoxGeometry(6, 0.05, 0.3), chrome, OX + 1, 2.2, ZB + 0.25, false);
    for (let i = 0; i < 8; i++) put(new THREE.CylinderGeometry(0.06, 0.05, 0.12, 8), white, OX - 1.6 + i * 0.75, 2.29, ZB + 0.25, false);
    put(new THREE.CylinderGeometry(0.35, 0.35, 0.05, 16), white, OX - 4, 2.6, ZB + 0.13, false).rotation.x = Math.PI / 2;
    for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, s = put(new THREE.BoxGeometry(0.04, 0.22, 0.03), redD, OX - 4 + Math.sin(a) * 0.5, 2.6 + Math.cos(a) * 0.5, ZB + 0.13, false); s.rotation.z = -a; }
    // lampade a cono rosse sopra il banco
    for (let x = OX - 4.5; x <= OX + 3.6; x += 2.7) {
      put(new THREE.CylinderGeometry(0.006, 0.006, 0.8, 4), iron, x, H - 0.4, CZ + 0.2, false);
      put(new THREE.ConeGeometry(0.24, 0.3, 14, 1, true), col('#e8302a', { side: THREE.DoubleSide }), x, H - 0.9, CZ + 0.2, false);
      put(new THREE.SphereGeometry(0.08, 8, 6), glow('#fff0c0'), x, H - 1.02, CZ + 0.2, false);
      lampLight(x, H - 1.1, CZ + 0.4, 7, 6);
    }
    // jukebox contro la parete destra: arco di luci colorate
    { const jx = X1 - 0.45, jz = CZ + 2.2;
      put(new THREE.BoxGeometry(0.6, 1.2, 0.9), woodD, jx, 0.6, jz);
      const arc = new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.07, 6, 16, Math.PI), glow('#ff9a3a')); arc.position.set(jx - 0.31, 1.2, jz); arc.rotation.y = Math.PI / 2; scene.add(arc);
      const arc2 = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.05, 6, 16, Math.PI), glow('#e04ab0')); arc2.position.set(jx - 0.31, 1.2, jz); arc2.rotation.y = Math.PI / 2; scene.add(arc2);
      put(new THREE.BoxGeometry(0.05, 0.4, 0.6), glow('#ffe8a0'), jx - 0.31, 0.9, jz, false); }
    // divanetti rossi e bianchi lungo le vetrate, tavoli bianchi col bordo cromato
    const TZ = ZF - 1.0;
    for (const x of [-7.3, -4.8, -2.3, 2.3, 4.8, 7.3].map(v => OX + v)) {
      put(new THREE.BoxGeometry(0.7, 0.05, 1.1), white, x, 0.75, TZ);
      put(new THREE.BoxGeometry(0.72, 0.03, 1.12), chrome, x, 0.72, TZ, false);
      put(new THREE.CylinderGeometry(0.05, 0.05, 0.72, 6), chrome, x, 0.36, TZ);
      for (const e of [-1, 1]) {
        put(new THREE.BoxGeometry(0.5, 0.45, 1.2), red, x + e * 0.68, 0.23, TZ);
        put(new THREE.BoxGeometry(0.16, 0.75, 1.2), red, x + e * 0.98, 0.8, TZ);
        put(new THREE.BoxGeometry(0.2, 0.07, 1.22), white, x + e * 0.98, 1.2, TZ, false);
      }
      put(new THREE.CylinderGeometry(0.006, 0.006, 1.2, 4), iron, x, H - 0.6, TZ, false);
      put(new THREE.SphereGeometry(0.12, 10, 8), glow('#fff4d8'), x, H - 1.25, TZ, false);
    }
    lampLight(OX - 4.8, 2.2, TZ, 6, 7); lampLight(OX + 4.8, 2.2, TZ, 6, 7);
    // IL TAVOLO DELLA STORIA (OX+2.3): pizza all'ananas e prosciutto sul piatto, la lattina aperta senza marca
    { const hx = OX + 2.3;
      put(new THREE.CylinderGeometry(0.22, 0.2, 0.015, 18), white, hx, 0.785, TZ - 0.15, false);
      pizza(hx, 0.795, TZ - 0.15, { r: 0.18, seed: 4 });
      for (let i = 0; i < 9; i++) { const a = i * 2.4, d = 0.04 + 0.1 * hash(i, 1, 95);
        put(new THREE.BoxGeometry(0.04, 0.02, 0.03), col('#ffd23a'), hx + d * Math.cos(a), 0.825, TZ - 0.15 + d * Math.sin(a), false).rotation.y = a;
        put(new THREE.BoxGeometry(0.035, 0.012, 0.035), col('#f08a8a'), hx + (d * 0.7 + 0.03) * Math.cos(a + 1.2), 0.822, TZ - 0.15 + (d * 0.7 + 0.03) * Math.sin(a + 1.2), false); }
      const cz0 = TZ + 0.3;
      put(new THREE.CylinderGeometry(0.06, 0.06, 0.12, 14), chrome, hx + 0.12, 0.84, cz0);
      put(new THREE.CylinderGeometry(0.061, 0.061, 0.07, 14), col('#ffd23a'), hx + 0.12, 0.84, cz0, false);   // fascia gialla, senza scritte
      put(new THREE.CylinderGeometry(0.052, 0.052, 0.005, 14), col('#f6c830'), hx + 0.12, 0.895, cz0, false);   // gli anelli d'ananas dentro
      const lid = put(new THREE.CylinderGeometry(0.058, 0.058, 0.004, 14), chrome, hx + 0.16, 0.93, cz0 + 0.04, false); lid.rotation.x = 1.1; }
    // ---- fuori: insegna su palo con lo Sputnik e la freccia al neon (solo forme)
    const neon = [];
    { const sx = OX + 6.5, sz = ZF + 7;
      put(new THREE.CylinderGeometry(0.16, 0.2, 9.5, 8), chrome, sx, 4.75, sz);
      put(new THREE.BoxGeometry(4.2, 1.8, 0.3), teal, sx, 6.2, sz);                                 // pannello turchese
      for (const [w, h, y, x] of [[4.4, 0.1, 7.15, 0], [4.4, 0.1, 5.25, 0], [0.1, 1.9, 6.2, -2.2], [0.1, 1.9, 6.2, 2.2]]) put(new THREE.BoxGeometry(w, h, 0.32), glow('#ff4a5a'), sx + x, y, sz, false);
      // stella a otto punte al neon sul pannello
      for (let i = 0; i < 4; i++) { const s = put(new THREE.BoxGeometry(1.4, 0.1, 0.34), glow('#fff2a0'), sx, 6.2, sz, false); s.rotation.z = i * Math.PI / 4; }
      // lo Sputnik in cima: sfera con le antenne e le palline luminose
      put(new THREE.SphereGeometry(0.75, 16, 12), chrome, sx, 10.1, sz);
      for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2, e = (i % 2 ? 0.5 : -0.4);
        const d = new THREE.Vector3(Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e));
        const r = put(new THREE.CylinderGeometry(0.03, 0.03, 1.6, 4), chrome, sx + d.x * 1.2, 10.1 + d.y * 1.2, sz + d.z * 1.2, false);
        r.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d);
        put(new THREE.SphereGeometry(0.13, 8, 6), glow('#ffe060'), sx + d.x * 2.0, 10.1 + d.y * 2.0, sz + d.z * 2.0, false); }
      // freccia al neon sotto il pannello, punta verso la porta, con le lampadine che si rincorrono
      const ag = new THREE.Group(); ag.position.set(sx - 0.3, 4.2, sz + 0.1); ag.rotation.z = -0.35; scene.add(ag);
      const am = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.5, 0.2), red); ag.add(am);
      const tip = new THREE.Mesh(new THREE.ConeGeometry(0.55, 0.9, 3), red); tip.rotation.z = Math.PI / 2; tip.position.x = -2.2; ag.add(tip);
      for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.08, 6, 4), glow('#ffe080')); b.position.set(1.6 - i * 0.4, 0, 0.13); ag.add(b); neon.push(b); }
      const nl = new THREE.PointLight(0x40e0d0, 0, 14, 1.4); nl.position.set(sx, 6.2, sz + 1.5); nl.userData = { practical: 'lamp', base: 10 }; scene.add(nl);
      const nl2 = new THREE.PointLight(0xff5060, 0, 10, 1.4); nl2.position.set(sx - 0.5, 4.2, sz + 1.2); nl2.userData = { practical: 'lamp', base: 6 }; scene.add(nl2); }
    // macchina anni '50 turchese chiaro, pinne posteriori, ruote a fascia bianca, parcheggiata davanti alla porta
    { const g = new THREE.Group(); g.position.set(OX + 1.2, 0, ZF + 6.0); g.rotation.y = 0.25; scene.add(g);
      const cp = (geo, m, x, y, z, sh = true) => put(geo, m, x, y, z, sh, g);
      const body = col('#6ad0c8');
      cp(new THREE.BoxGeometry(4.9, 0.6, 1.9), body, 0, 0.62, 0);
      cp(new THREE.BoxGeometry(4.92, 0.06, 1.92), white, 0, 0.75, 0, false);                 // la "lancia" bianca sul fianco
      cp(new THREE.BoxGeometry(2.3, 0.55, 1.7), col('#3a5a7a'), -0.25, 1.19, 0);               // abitacolo (vetri)
      cp(new THREE.BoxGeometry(2.4, 0.07, 1.76), white, -0.25, 1.48, 0);                       // tetto bianco
      for (const x of [-1.35, 0.85]) cp(new THREE.BoxGeometry(0.1, 0.55, 1.72), white, x, 1.19, 0, false);
      for (const z of [-0.85, 0.85]) { const f = cp(new THREE.BoxGeometry(1.1, 0.28, 0.08), body, -2.0, 1.02, z); f.rotation.z = -0.25;
        cp(new THREE.SphereGeometry(0.07, 6, 4), glow('#ff3a3a'), -2.47, 0.9, z, false);
        cp(new THREE.SphereGeometry(0.11, 8, 6), glow('#fff4c8'), 2.46, 0.72, z * 0.85, false); }
      for (const x of [-2.5, 2.5]) cp(new THREE.BoxGeometry(0.14, 0.16, 2.0), chrome, x, 0.42, 0, false);
      for (const [x, z] of [[-1.5, -0.88], [-1.5, 0.88], [1.55, -0.88], [1.55, 0.88]]) {
        cp(new THREE.CylinderGeometry(0.36, 0.36, 0.24, 14), iron, x, 0.36, z).rotation.x = Math.PI / 2;
        cp(new THREE.CylinderGeometry(0.22, 0.22, 0.26, 14), white, x, 0.36, z, false).rotation.x = Math.PI / 2;
        cp(new THREE.CylinderGeometry(0.1, 0.1, 0.28, 10), chrome, x, 0.36, z, false).rotation.x = Math.PI / 2; } }
    // pompa di benzina rossa col globo bianco, sull'isola di cemento
    { const gx = OX - 6.5, gz = ZF + 6.5;
      put(new THREE.BoxGeometry(1.6, 0.15, 0.9), tint('#e8e0d4'), gx, 0.07, gz);
      put(new THREE.BoxGeometry(0.62, 1.6, 0.45), red, gx, 0.95, gz);
      put(new THREE.BoxGeometry(0.4, 0.5, 0.02), white, gx, 1.25, gz + 0.235, false);
      put(new THREE.SphereGeometry(0.24, 12, 8), glow('#fff6e0'), gx, 1.95, gz, false);
      put(new THREE.TorusGeometry(0.2, 0.025, 4, 10, Math.PI), iron, gx + 0.33, 0.9, gz, false).rotation.y = Math.PI / 2; }
    // scudo da strada (stile Route 66) sul suo palo, a bordo strada
    { const sx = OX - 3.2, sz = OZ + 19.2, sy = 2.3;
      const shp = new THREE.Shape(); shp.moveTo(-0.6, 0.45); shp.quadraticCurveTo(-0.3, 0.75, 0, 0.5); shp.quadraticCurveTo(0.3, 0.75, 0.6, 0.45);
      shp.lineTo(0.6, 0.1); shp.quadraticCurveTo(0.55, -0.4, 0, -0.68); shp.quadraticCurveTo(-0.55, -0.4, -0.6, 0.1); shp.closePath();
      const sh1 = put(new THREE.ExtrudeGeometry(shp, { depth: 0.04, bevelEnabled: false }), white, sx, sy, sz, true); sh1.rotation.y = 0.2;
      const sh2 = put(new THREE.ExtrudeGeometry(shp, { depth: 0.03, bevelEnabled: false }), iron, sx, sy, sz, false); sh2.scale.set(1.12, 1.1, 1); sh2.position.z -= 0.02; sh2.rotation.y = 0.2;
      put(new THREE.CylinderGeometry(0.05, 0.05, sy, 6), chrome, sx, sy / 2, sz - 0.05);
      if (spec.route66_numeri) {                                                                        // "66" a blocchetti (scritta: serve l'ok)
        const six = ['111', '100', '111', '101', '111'], px = 0.085;
        const dg = new THREE.Group(); dg.position.set(sx, sy, sz + 0.045); dg.rotation.y = 0.2; scene.add(dg);
        for (const ox of [-0.18, 0.18]) six.forEach((row, j) => [...row].forEach((c, i) => { if (c === '1') { const m = new THREE.Mesh(new THREE.BoxGeometry(px, px, 0.02), iron); m.position.set(ox + (i - 1) * px, -0.1 + (2 - j) * px, 0); dg.add(m); } }));
      } }
    // pali del telefono lungo la strada e qualche acero tondo dietro (niente cipressi)
    for (let i = -6; i <= 6; i++) { const x = OX + i * 14 + 7, z = OZ + 18.6;
      put(new THREE.CylinderGeometry(0.12, 0.15, 8, 6), woodD, x, 4, z);
      put(new THREE.BoxGeometry(0.08, 0.12, 1.8), woodD, x, 7.4, z);
      if (i < 6) for (const e of [-0.8, 0.8]) put(new THREE.CylinderGeometry(0.008, 0.008, 14, 3), iron, x + 7, 7.5, z + e, false).rotation.z = Math.PI / 2; }
    for (let i = 0; i < 9; i++) { const x = OX - 26 + i * 6.5 + 2 * hash(i, 1, 96), z = OZ - 14 - 4 * hash(i, 2, 96), r = 2.2 + 1.2 * hash(i, 3, 96);
      put(new THREE.CylinderGeometry(0.2, 0.28, 3, 6), woodD, x, 1.5, z);
      B.add(placed(new THREE.IcosahedronGeometry(r, 1), x, 3 + r * 0.8, z), col(i % 3 ? '#4e9a34' : '#6aae3a')); }
    // ---- dettagli per riempire i vuoti (Giulio: niente scene vuote, ma leggibili)
    // piazzale: strisce bianche dei posti auto e una seconda macchina rossa e crema
    for (let i = -6; i <= 6; i++) if (Math.abs(i) > 1) put(new THREE.BoxGeometry(0.1, 0.01, 4.2), col('#f4f0e8'), OX + i * 2.8, -0.0, ZF + 6.2, false);
    { const g = new THREE.Group(); g.position.set(OX - 8.6, 0, ZF + 10.5); g.rotation.y = 0.15; scene.add(g);
      const cp = (geo, m, x, y, z, sh = true) => put(geo, m, x, y, z, sh, g);
      cp(new THREE.BoxGeometry(4.6, 0.6, 1.85), red, 0, 0.6, 0);
      cp(new THREE.BoxGeometry(4.62, 0.3, 1.87), col('#f4ead0'), 0, 0.45, 0, false);
      cp(new THREE.BoxGeometry(2.1, 0.5, 1.65), col('#3a5a7a'), 0.2, 1.15, 0);
      cp(new THREE.BoxGeometry(2.2, 0.07, 1.7), col('#f4ead0'), 0.2, 1.42, 0);
      for (const x of [-2.35, 2.35]) cp(new THREE.BoxGeometry(0.12, 0.15, 1.95), chrome, x, 0.38, 0, false);
      for (const [x, z] of [[-1.4, -0.86], [-1.4, 0.86], [1.45, -0.86], [1.45, 0.86]]) {
        cp(new THREE.CylinderGeometry(0.34, 0.34, 0.22, 14), iron, x, 0.34, z).rotation.x = Math.PI / 2;
        cp(new THREE.CylinderGeometry(0.2, 0.2, 0.24, 14), white, x, 0.34, z, false).rotation.x = Math.PI / 2; } }
    // fioriere rosse sotto le vetrate, con cespugli tondi e fiori gialli
    for (const x of [-7.5, -5, -2.5, 2.5, 5, 7.5].map(v => OX + v)) {
      put(new THREE.BoxGeometry(1.6, 0.4, 0.5), red, x, 0.2, ZF + 0.45);
      B.add(placed(new THREE.IcosahedronGeometry(0.32, 1), x - 0.4, 0.55, ZF + 0.45), col('#4e9a34'));
      B.add(placed(new THREE.IcosahedronGeometry(0.32, 1), x + 0.4, 0.55, ZF + 0.45), col('#5aa83a'));
      for (let k = 0; k < 4; k++) put(new THREE.SphereGeometry(0.06, 6, 4), col(k % 2 ? '#ffd23a' : '#ff8a3a'), x - 0.5 + k * 0.33, 0.78, ZF + 0.62, false); }
    // muro di fondo: dischi in vinile appesi e una riga al neon a zig-zag rosa e turchese
    for (let i = 0; i < 6; i++) { const x = OX + 4.2 + (i % 3) * 1.1, y = 2.55 + Math.floor(i / 3) * 0.55;
      put(new THREE.CylinderGeometry(0.24, 0.24, 0.02, 16), col('#1a1620'), x, y, ZB + 0.12, false).rotation.x = Math.PI / 2;
      put(new THREE.CylinderGeometry(0.08, 0.08, 0.025, 10), col(['#e8302a', '#ffd23a', '#2ab0a8'][i % 3]), x, y, ZB + 0.12, false).rotation.x = Math.PI / 2; }
    for (const [yy, c] of [[3.15, '#ff5ab0'], [3.32, '#40e0d0']]) for (let i = 0; i < 24; i++) {
      const s = put(new THREE.BoxGeometry(0.8, 0.05, 0.04), glow(c), X0 + 0.4 + i * 0.72, yy, ZB + 0.14, false); s.rotation.z = (i % 2 ? 0.25 : -0.25); }
    for (const x of [X0, X1]) for (let i = 0; i < 12; i++) {
      const s = put(new THREE.BoxGeometry(0.04, 0.05, 0.8), glow('#ff5ab0'), x + (x < OX ? 0.14 : -0.14), 3.15, ZB + 0.4 + i * 0.72, false); s.rotation.x = (i % 2 ? 0.25 : -0.25); }
    // sul tavolo della storia: frappè alla fragola con la cannuccia, ketchup e senape, porta-tovaglioli cromato
    { const hx = OX + 2.3;
      put(new THREE.CylinderGeometry(0.06, 0.035, 0.2, 12), col('#cfe8f0', { transparent: true, opacity: 0.5 }), hx - 0.2, 0.875, TZ + 0.25, false);
      put(new THREE.CylinderGeometry(0.055, 0.035, 0.17, 12), col('#ff9ab8'), hx - 0.2, 0.865, TZ + 0.25, false);
      put(new THREE.SphereGeometry(0.06, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), white, hx - 0.2, 0.97, TZ + 0.25, false);
      put(new THREE.SphereGeometry(0.02, 6, 4), col('#d42a2a'), hx - 0.2, 1.03, TZ + 0.25, false);
      const st = put(new THREE.CylinderGeometry(0.006, 0.006, 0.22, 4), col('#ff4a5a'), hx - 0.17, 1.05, TZ + 0.25, false); st.rotation.z = -0.3;
      for (const [dx, c] of [[0.05, '#e8302a'], [0.12, '#ffd23a']]) { put(new THREE.CylinderGeometry(0.025, 0.03, 0.16, 8), col(c), hx + dx - 0.3, 0.86, TZ + 0.42, false);
        put(new THREE.ConeGeometry(0.02, 0.04, 6), col(c), hx + dx - 0.3, 0.96, TZ + 0.42, false); }
      put(new THREE.BoxGeometry(0.12, 0.1, 0.07), chrome, hx - 0.05, 0.82, TZ + 0.45, false);
      put(new THREE.BoxGeometry(0.1, 0.03, 0.06), white, hx - 0.05, 0.88, TZ + 0.45, false); }
    scene.userData.neon = neon;
  }

  // =================================================================================================================
  // IL PLASTICO: l'Atlantico in miniatura su un grande tavolo di legno, di notte (1 m = 1 grado di longitudine,
  // Mercatore). A destra l'Italia (verde acceso) con le 29 luci, a sinistra il Nordamerica col confine del Canada,
  // in mezzo l'Islanda. Bandierine di Canada e Islanda su spillone (disegnate, niente scritte). Il resto del mondo
  // è color sabbia, per non distrarre. Opzioni: spec.plastico_rotta (rotta a puntini dall'America a Napoli e la nave
  // col pomodoro), spec.luci29 = {t0, dt} (le luci si spengono una a una da t0, ogni dt secondi).
  // =================================================================================================================
  {
    const PX = PLASTICO[0], PZ = PLASTICO[1], LON0 = -35, K = 1;
    const merc = (lat) => Math.log(Math.tan(Math.PI / 4 + lat * Math.PI / 360)) * 180 / Math.PI, MY0 = merc(48.5);
    const MX = (lon, lat) => [PX + (lon - LON0) * K, PZ - (merc(lat) - MY0) * K];
    const X0p = MX(-100, 0)[0], X1p = MX(30, 0)[0], Z0p = MX(0, 70)[1], Z1p = MX(0, 25)[1];
    const Wp = X1p - X0p, Dp = Z1p - Z0p, CXp = (X0p + X1p) / 2, CZp = (Z0p + Z1p) / 2;
    // mare animato (le onde scorrono col periodo del video)
    const mareP = await waterTex('mare', [1, 1], 1.25);
    { const g = new THREE.PlaneGeometry(Wp, Dp); g.rotateX(-Math.PI / 2); g.translate(CXp, 0, CZp);
      const m = new THREE.Mesh(worldUV(g, 3), surf({ map: mareP.tex, color: new THREE.Color('#9ab8ff') })); m.receiveShadow = true; scene.add(m); }
    scene.userData.mareP = mareP;
    // luci calde sopra il tavolo, come in un museo: il plastico si legge anche di notte
    for (const [lo, la] of [[-80, 50], [-50, 55], [-20, 55], [10, 45]]) { const [x, z] = MX(lo, la);
      const L = new THREE.PointLight(0xffe0b0, 0, 70, 1.0); L.position.set(x, 22, z + 8); L.userData = { practical: 'lamp', base: 30 }; scene.add(L); }
    // il tavolo: cornice di legno rialzata, fianchi, pavimento di legno scuro tutto attorno
    for (const [w, d, x, z] of [[Wp + 3, 1.5, CXp, Z0p - 0.75], [Wp + 3, 1.5, CXp, Z1p + 0.75], [1.5, Dp, X0p - 0.75, CZp], [1.5, Dp, X1p + 0.75, CZp]]) {
      putW(new THREE.BoxGeometry(w, 0.6, d), Mt.parquet, x, 0.1, z, 1.5);
      put(new THREE.BoxGeometry(w, 0.08, d), col('#e0a048'), x, 0.42, z, false);                   // filo dorato sulla cornice
    }
    putW(new THREE.BoxGeometry(Wp + 3, 9, Dp + 3), woodD, CXp, -4.7, CZp, 2);                 // il tavolo affonda nel mare di notte (quello di Gaeta, a -9)
    // terre: forme vere semplificate (lon, lat), rialzate di 35 cm
    const terra = ptex(16, (x, y) => ['prato', 0.5 + 0.12 * (hash(x >> 1, y >> 1, 61) - 0.5)]);
    const terraIt = ptex(16, (x, y) => ['prato', 0.66 + 0.1 * (hash(x >> 1, y >> 1, 62) - 0.5)]);
    const sabbia = ptex(16, (x, y) => ['ocra', 0.62 + 0.1 * (hash(x >> 1, y >> 1, 63) - 0.5)]);
    const ghiaccio = ptex(16, (x, y) => ['bianco', 0.8 + 0.1 * (hash(x >> 1, y >> 1, 64) - 0.5)]);
    const land = (pts, mat, holes = [], h = 0.35) => {
      const sh = new THREE.Shape(pts.map(([lo, la]) => { const [x, z] = MX(lo, la); return new THREE.Vector2(x - PX, -(z - PZ)); }));
      for (const hp of holes) sh.holes.push(new THREE.Path(hp.map(([lo, la]) => { const [x, z] = MX(lo, la); return new THREE.Vector2(x - PX, -(z - PZ)); })));
      const g = new THREE.ExtrudeGeometry(sh, { depth: h, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.08, bevelSegments: 1 });
      g.rotateX(-Math.PI / 2); g.translate(PX, 0, PZ);
      const m = new THREE.Mesh(worldUV(g, 2), mat); m.castShadow = m.receiveShadow = true; scene.add(m); return m;
    };
    const ITA = [[7.53, 43.78], [8.45, 44.25], [8.93, 44.41], [9.85, 44.05], [10.3, 43.55], [10.55, 42.93], [11.2, 42.42], [12.25, 41.75],
      [13.0, 41.25], [13.95, 40.95], [14.33, 40.62], [15.0, 40.4], [15.65, 40.0], [16.05, 39.1], [15.85, 38.62], [15.65, 38.0], [16.15, 38.05],
      [16.6, 38.8], [17.15, 38.95], [16.55, 39.75], [16.95, 40.45], [18.0, 40.1], [18.37, 39.8], [18.52, 40.15], [17.45, 40.85], [16.2, 41.4],
      [15.95, 41.95], [14.75, 42.1], [13.85, 42.9], [13.5, 43.62], [12.6, 44.1], [12.3, 44.5], [12.3, 45.25], [13.1, 45.7], [13.75, 45.65],
      [13.5, 46.4], [12.2, 47.05], [10.45, 46.9], [9.3, 46.5], [8.15, 46.25], [7.0, 45.85], [6.8, 45.4], [6.65, 44.9], [7.5, 44.1]];
    const SIC = [[12.42, 37.8], [12.75, 38.18], [13.55, 38.05], [15.55, 38.28], [15.1, 37.55], [15.3, 37.08], [15.1, 36.68], [14.35, 36.95], [12.6, 37.6]];
    const SAR = [[8.4, 41.15], [9.2, 41.25], [9.75, 40.4], [9.6, 39.25], [8.85, 38.9], [8.4, 39.5], [8.15, 40.65]];
    land(ITA, terraIt); land(SIC, terraIt); land(SAR, terraIt);
    // l'Europa attorno all'Italia (sabbia): penisola iberica, Francia, Europa centrale, Balcani
    land([[-5.6, 36.0], [-2, 36.7], [0, 38.7], [0.5, 40.5], [3.2, 42], [3, 43.3], [4.5, 43.4], [6.5, 43.1], [7.53, 43.78], [6.65, 44.9],
      [6.8, 45.4], [7.0, 45.85], [8.15, 46.25], [9.3, 46.5], [10.45, 46.9], [12.2, 47.05], [13.5, 46.4], [13.75, 45.65], [14.5, 45.2],
      [15.5, 44], [17.5, 43], [19.5, 41.8], [19.4, 40.3], [21, 38], [22.5, 36.5], [24, 38], [23, 40], [26, 40.8], [26, 41.5], [29, 41.2],
      [28, 43], [29.7, 45.2], [30, 46], [30, 55], [21, 55], [19.5, 54.4], [14, 54], [11, 54], [9.5, 55], [8.5, 57], [8, 55], [8.6, 53.9],
      [5, 53.4], [4, 51.5], [1.6, 50.9], [-1.5, 49.6], [-1.6, 48.6], [-4.7, 48.5], [-2, 47.2], [-1.2, 46], [-1.5, 43.4], [-8, 43.7],
      [-9.3, 43], [-8.9, 38.5], [-9, 37], [-7.4, 37.2]], sabbia);
    land([[5, 58], [5, 62], [10, 64], [14, 67], [17, 69.6], [23, 69.9], [30, 69.9], [30, 60], [23, 60], [21, 60.5], [17.5, 61], [19, 63.5],
      [22, 65.5], [25, 65.5], [21, 63], [18.5, 60], [19, 59], [16.5, 56.2], [14, 55.5], [12.6, 56.4], [11, 58.8], [8, 58]], sabbia);
    land([[-5.7, 50], [1.5, 51.2], [1.7, 52.7], [0, 53.5], [-1.6, 55.6], [-2, 57.7], [-3, 58.6], [-5, 58.6], [-6, 56.5], [-4.8, 55], [-3, 54],
      [-3, 53.3], [-4.5, 52], [-5, 51.7]], sabbia);
    land([[-10, 51.6], [-6, 52.2], [-6, 54], [-8.2, 55.2], [-10, 54.2]], sabbia);
    land([[-17, 25.1], [-15, 28], [-13, 27.7], [-9.8, 29.5], [-9.5, 32.5], [-6.8, 34], [-5.9, 35.8], [-2, 35.1], [3, 36.8], [10, 37.3],
      [11, 35], [10, 33.5], [15, 32], [20, 30.5], [24, 32], [30, 31.3], [30, 25.1]], sabbia);
    land([[-55, 69.9], [-52, 68], [-52, 64], [-48, 61], [-44, 59.8], [-42, 61], [-40, 65], [-35, 66], [-25, 69.9]], ghiaccio);
    land([[-24, 65.5], [-22, 66.4], [-16, 66.5], [-13.6, 65.5], [-14.5, 64.4], [-18, 63.4], [-22.5, 63.8]], terra);       // Islanda
    // Nordamerica (verde): Canada e costa est degli Stati Uniti, con la baia di Hudson e i Grandi Laghi
    land([[-100, 25.1], [-97.5, 25.1], [-97.5, 27.8], [-94, 29.6], [-90, 29.2], [-88, 30.3], [-84, 30], [-82.7, 27.5], [-81.2, 25.2],
      [-80, 25.3], [-80.5, 28], [-81, 30.5], [-80.5, 32], [-76, 35], [-75.5, 38.5], [-74, 40.5], [-70, 41.5], [-70, 43.8], [-66, 44.5],
      [-64, 45.3], [-61, 45.5], [-60, 47], [-64, 48.5], [-66.5, 49.2], [-60, 50.3], [-56, 51.6], [-58, 54], [-61.5, 56], [-64.5, 60],
      [-70, 59], [-77, 60.5], [-78, 62.5], [-74, 62.5], [-68, 63], [-64, 66], [-62, 67], [-66, 69.9], [-100, 69.9]], terra,
      [[[-94, 61], [-86, 64], [-82, 62.8], [-78, 60.5], [-78, 58], [-79, 54], [-82, 55], [-88, 55.5], [-92, 57]],
       [[-92, 46.7], [-89, 48.5], [-85, 48], [-84.5, 46.5]], [[-88, 42], [-87.5, 45.9], [-85, 45.8], [-86.5, 42]],
       [[-84, 43.2], [-84.5, 46], [-81.5, 46], [-80, 44.8], [-82.5, 43]], [[-83.5, 41.6], [-83, 42.2], [-80, 43], [-79, 42.6]],
       [[-80, 43.2], [-79, 43.8], [-76.5, 44.2], [-76, 43.3]]]);
    land([[-59, 47.6], [-57.5, 50.5], [-55.5, 51.6], [-53, 49.5], [-52.7, 46.7]], terra);
    // il confine del Canada: puntini bianchi luminosi
    { const BR = [[-100, 49], [-95, 49], [-89.5, 48], [-84.5, 46.5], [-82.4, 45], [-82.5, 43], [-79, 43], [-76.5, 44.2], [-74.8, 45], [-71.5, 45],
        [-69.2, 47.4], [-67.8, 47], [-67.2, 45.2]];
      for (let i = 0; i < BR.length - 1; i++) { const [ax, az] = MX(...BR[i]), [bx, bz] = MX(...BR[i + 1]), n = Math.max(1, Math.round(Math.hypot(bx - ax, bz - az) / 0.7));
        for (let k = 0; k < n; k++) put(new THREE.BoxGeometry(0.3, 0.05, 0.3), glow('#fff4e0'), ax + (bx - ax) * k / n, 0.44, az + (bz - az) * k / n, false); } }
    // Alpi innevate: qualche cono basso sopra l'Italia del nord
    for (let i = 0; i < 7; i++) { const [x, z] = MX(7.3 + i * 0.95, 46.15 + 0.3 * Math.sin(i * 1.7)), r = 0.5 + 0.25 * hash(i, 1, 66);
      B.add(placed(new THREE.IcosahedronGeometry(r, 0), x, 0.4, z, { s: [1.3, 0.55, 1], ry: i }), col(i % 2 ? '#f4f0e8' : '#e4e0ec')); }
    // il Vesuvio vicino a Napoli (piccolo cono marrone col pennacchio)
    { const [x, z] = MX(14.43, 40.82); put(new THREE.ConeGeometry(0.4, 0.55, 7), col('#7a5040'), x, 0.7, z); }
    // bandierine su spillone: Canada (Ontario) e Islanda. Bandiere disegnate a pixel (forme, niente scritte)
    const FOGLIA = ['................', '.......##.......', '......####......', '..#...####...#..', '..##..####..##..', '...##########...',
      '#..##########..#', '##.##########.##', '.##############.', '..############..', '...##########...', '....########....',
      '...##########...', '.......##.......', '.......##.......', '................'];                  // foglia d'acero a pixel
    const flagTex = (kind) => kind === 'ca'
      ? ptex(32, (x, y) => { if (x < 8 || x >= 24) return ['pomodoro', 0.5];
          const r = FOGLIA[Math.floor(y / 2)] || '', c = r[x - 8];
          return c === '#' ? ['pomodoro', 0.5] : ['bianco', 0.95]; })
      : ptex(32, (x, y) => { const cx = Math.abs(x - 11.5), cy = Math.abs(y - 15.5);
          if (cx < 2 || cy < 2) return ['pomodoro', 0.45]; if (cx < 4 || cy < 4) return ['bianco', 0.92]; return ['maiolica', 0.35]; });
    const flags = [];
    if (spec.bandiere !== false) for (const [kind, lo, la] of [['ca', -79.4, 43.7], ['is', -19, 64.9]]) {
      const [x, z] = MX(lo, la);
      put(new THREE.CylinderGeometry(0.05, 0.05, 2.6, 6), col('#e8e0d4'), x, 1.6, z);
      put(new THREE.SphereGeometry(0.12, 8, 6), col('#e0a048'), x, 2.95, z);
      const fg = new THREE.Group(); fg.position.set(x + 0.05, 2.45, z); scene.add(fg);
      const f = put(new THREE.PlaneGeometry(1.4, kind === 'ca' ? 0.7 : 1.0, 8, 1), flagTex(kind), 0.7, 0, 0, true, fg);
      f.material = new THREE.MeshBasicMaterial({ map: f.material.map, color: new THREE.Color('#e8e0e0'), side: THREE.DoubleSide });   // si legge anche di notte
      f.userData.base = f.geometry.attributes.position.array.slice();
      flags.push(f); }
    scene.userData.flagsP = flags;
    // le 29 luci: le città d'Italia (lon, lat), lucine calde che si spengono una a una
    const CITTA = [[9.19, 45.46], [12.5, 41.9], [7.69, 45.07], [14.27, 40.85], [11.34, 44.49], [11.25, 43.77], [8.93, 44.41], [10.99, 45.44],
      [11.88, 45.41], [12.33, 45.44], [16.87, 41.12], [13.36, 38.12], [15.09, 37.5], [10.21, 45.54], [9.67, 45.7], [10.33, 44.8], [10.93, 44.65],
      [13.78, 45.65], [12.39, 43.11], [14.21, 42.46], [13.52, 43.62], [9.11, 39.22], [15.65, 38.11], [18.17, 40.35], [17.24, 40.47],
      [14.77, 40.68], [12.57, 44.06], [11.12, 46.07], [13.23, 46.06]];
    const luci = CITTA.map(([lo, la], i) => { const [x, z] = MX(lo, la);
      const on = put(new THREE.SphereGeometry(0.11, 8, 6), glow('#ffd060'), x, 0.55, z, false);
      const off = put(new THREE.SphereGeometry(0.08, 8, 6), col('#3a2a24'), x, 0.5, z, false); off.visible = false; return { on, off }; });
    const itL = new THREE.PointLight(0xffc060, 0, 14, 1.2); { const [x, z] = MX(12.5, 42.5); itL.position.set(x, 3, z); } itL.userData = { practical: 'lamp', base: 12 }; scene.add(itL);
    scene.userData.luci29 = { luci, itL };
    // la rotta del pomodoro (dall'America a Napoli) e la nave: solo con spec.plastico_rotta
    if (spec.plastico_rotta) {
      const R = [[-80, 26.5], [-65, 31], [-45, 35], [-25, 37], [-9.5, 36.2], [-5.6, 35.95], [0, 37.5], [8, 38.6], [12, 39.8], [14.2, 40.7]];
      for (let i = 0; i < R.length - 1; i++) { const [ax, az] = MX(...R[i]), [bx, bz] = MX(...R[i + 1]), n = Math.max(1, Math.round(Math.hypot(bx - ax, bz - az) / 1.2));
        for (let k = 0; k < n; k++) put(new THREE.BoxGeometry(0.32, 0.04, 0.1), glow('#ff5a3a'), ax + (bx - ax) * k / n, 0.06, az + (bz - az) * k / n, false).rotation.y = -Math.atan2(bz - az, bx - ax); }
      const [sx, sz] = MX(-30, 36.6), sg = new THREE.Group(); sg.position.set(sx, 0, sz); sg.rotation.y = -0.1; scene.add(sg);
      const sp = (geo, m, x, y, z, s = true) => put(geo, m, x, y, z, s, sg);
      sp(new THREE.BoxGeometry(2.4, 0.5, 0.8), wood, 0, 0.25, 0); sp(new THREE.BoxGeometry(0.7, 0.4, 0.82), wood, -0.9, 0.65, 0);
      sp(new THREE.BoxGeometry(2.42, 0.08, 0.82), col('#e0a048'), 0, 0.46, 0, false);
      for (const [x, h] of [[-0.6, 1.6], [0.2, 2.0], [0.9, 1.4]]) { sp(new THREE.CylinderGeometry(0.04, 0.04, h, 5), woodD, x, 0.5 + h / 2, 0);
        sp(new THREE.BoxGeometry(0.06, h * 0.45, h * 0.42), white, x + 0.06, 0.6 + h * 0.55, 0); }
      for (let k = 0; k < 6; k++) sp(new THREE.SphereGeometry(0.09, 8, 6), col('#e23a26'), 0.3 + 0.18 * (k % 3), 0.58, -0.15 + 0.25 * (k >> 1) * 0.6, false);   // i pomodori sul ponte
      scene.userData.naveP = sg; }
  }

  B.build(scene);

  function update(t, tau) {
    aim(camera, shots[Math.min(shots.length - 1, Math.max(0, Math.floor(t)))]);
    const w = 2 * Math.PI / P;
    const fk = 1 + 0.14 * Math.sin(w * 6 * tau) + 0.07 * Math.sin(w * 11 * tau + 1);           // le fiamme tremano
    for (const f of flick) { f.g.scale.set(1, fk, 1); f.L.intensity = f.base * fk; }
    scene.userData.mare.set(tau); scene.userData.gulls(tau);
    if (scene.userData.mareP) scene.userData.mareP.set(tau);
    for (const f of scene.userData.flagsP || []) { const a = f.geometry.attributes.position, b0 = f.userData.base;
      for (let i = 0; i < a.count; i++) { const x = b0[i * 3] + 0.7; a.array[i * 3 + 2] = 0.08 * x * Math.sin(w * 4 * tau - x * 3); } a.needsUpdate = true; }
    if (scene.userData.luci29 && spec.luci29) { const { luci, itL } = scene.userData.luci29, { t0, dt } = spec.luci29;
      const n = Math.max(0, Math.min(luci.length, Math.floor((t - t0) / dt) + 1));
      luci.forEach((l, i) => { l.on.visible = i >= n; l.off.visible = i < n; }); itL.userData.base = 12 * (1 - n / luci.length); }
    (scene.userData.neon || []).forEach((b, i) => b.visible = (Math.floor(tau * 4) + i) % 3 !== 0);   // lampadine che si rincorrono (periodo 0,75 s)
    for (const b of gulls) { b.position.y = SEA + 0.08 * Math.sin(w * 2 * tau + b.userData.ph); b.rotation.z = 0.04 * Math.sin(w * 2 * tau + b.userData.ph * 2); }
  }
  const anchors = { forno: new THREE.Vector3(-0.2, 1.3, -1.5), banco: new THREE.Vector3(2.5, 0.95, -1.7) };
  return {
    scene, camera, anchors, interior: () => !!spec.inside,
    post: spec.inside ? { fogColor: [0.72, 0.6, 0.5], fogNear: 30, fogFar: 160, fogSteps: 4, fogMax: 0.3, sat: 1.1, ditherBias: 0.55 }
      : { fogColor: [0.93, 0.8, 0.78], fogNear: 60, fogFar: 700, fogSteps: 4, fogMax: 0.55, sat: 1.1, ditherBias: 0.55 },
    update,
  };
}

// ARCHITETTURA: ricette riusabili per costruire luoghi ricchi e leggibili (nate col video "The history of pizza",
// dicembre 2026; il metodo è scritto in docs/COSTRUIRE_LUOGHI.md).
//
// Tutto in codice, niente immagini AI. Due famiglie:
//   1) TEXTURE in pixel (pixelTexture + rampe di world/ramps.json): danno profondità ai materiali piatti.
//   2) PEZZI di architettura (palazzo, colonna ionica, statua, lampione a gas): si chiamano con un contesto
//      K = { B, surf, scene, W_, worldUV, placed, windowAt, M } dove M sono i materiali già fatti.
// Regola: un pezzo = una funzione con le misure in METRI vere; i dettagli piccoli vanno nel Batch (B.add).
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from './pixel.js';

// ------------------------------------------------------------------------------------------------- texture
// Ogni ricetta restituisce una THREE.Texture; il materiale si fa con surf({ map }).
export const TX = {
  // colonne scanalate: la scanalatura in ombra, lo spigolo chiaro. n = ripetizioni attorno alla colonna
  scanalature: (n = 6, ramp = 'bianco') => pixelTexture(16, (x, y) => [ramp, x % 4 === 0 ? 0.48 : x % 4 === 1 ? 0.95 : 0.8 + 0.04 * (hash(x, y >> 2, 71) - 0.5)], [n, 1]),
  // cupola di piombo: spicchi (costoloni chiari, lato in ombra). Sulla SphereGeometry: u gira attorno
  piombo: (n = 5) => pixelTexture(32, (x) => ['acciaio', x % 8 === 0 ? 0.7 : x % 8 === 7 ? 0.4 : 0.55], [n, 1]),
  // bugnato: blocchi di pietra sfalsati con le fughe incise (piano terra dei palazzi nobili)
  bugnato: (ramp = 'pietra', v0 = 0.62) => pixelTexture(32, (x, y) => (y % 8 === 0 || ((x + (Math.floor(y / 8) % 2) * 8) % 16 === 0))
    ? [ramp, v0 - 0.25] : [ramp, v0 + 0.08 * (hash(x >> 2, y >> 2, 73) - 0.5) + (y % 8 === 1 ? 0.07 : 0)]),
  // fregio dorico: triglifi (tre righe scure) e metope lisce
  fregioDorico: () => pixelTexture(16, (x, y) => (x < 6 && x % 2 === 1) ? ['pietra', 0.55] : ['pietra', y < 2 ? 0.72 : 0.84]),
  // balaustra: colonnine chiare su fondo d'ombra (va su un box sottile davanti a un box pieno)
  balaustra: () => pixelTexture(16, (x, y) => (y < 3 || y > 13) ? ['pietra', 0.85]
    : ((x % 4 === 1 || x % 4 === 2) ? ['pietra', 0.8 - (y > 6 && y < 10 ? 0.12 : 0)] : ['pietra', 0.25])),
  // basoli a ventaglio ("coda di pavone", Napoli): archi di cubetti, celle di 32 px sfalsate. Su worldUV con tile ~6 m
  ventaglio: () => pixelTexture(64, (x, y) => {
    const off = (Math.floor(y / 32) % 2) * 16, u = ((x + off) % 32) - 16 + 0.5, v = (y % 32) - 32 + 0.5;
    const r = Math.hypot(u, v), ring = Math.floor(r / 4), a = Math.atan2(u, -v);
    const f = (a + Math.PI) * (ring + 1) * 0.9, seg = Math.floor(f);
    if ((r % 4) < 1 || (f % 1) < 0.14) return ['grigi', 0.5];
    return ['grigi', 0.78 + 0.08 * (hash(ring, seg + Math.floor(x / 32) * 7, Math.floor(y / 32) + 51) - 0.5)];
  }),
  // basoli di pietra lavica posati di sbieco (vicoli). Chiari (0.72): sotto il cielo azzurro il grigio vira al viola
  basoliSbieco: () => pixelTexture(32, (x, y) => {
    const u = (x + y) % 16, v = (x - y + 64) % 16;
    if (u === 0 || v === 0) return ['grigi', 0.5];
    return ['grigi', 0.72 + 0.1 * (hash((x + y) >> 4, (x - y + 64) >> 4, 41) - 0.5) + (hash(x, y, 42) > 0.93 ? 0.12 : 0)];
  }),
  // mosaico a tesserine 2x2 con fuga scura (forni, bordi decorati)
  mosaico: (ramp, base, seed = 3) => pixelTexture(32, (x, y) => {
    if (x % 3 === 2 || y % 3 === 2) return [ramp, base - 0.32];
    const h = hash(Math.floor(x / 3), Math.floor(y / 3), seed);
    return [ramp, base + (h > 0.8 ? 0.2 : h < 0.25 ? -0.14 : 0)];
  }),
};

// ------------------------------------------------------------------------------------------------- pezzi
// Statua stilizzata (piedistallo, tunica, testa, un braccio): niente volti. y = piano d'appoggio.
export function statua(K, x, y, z, s = 1, mat = K.M.marmo) {
  const { B, placed } = K;
  B.add(placed(new THREE.BoxGeometry(0.9 * s, 0.5 * s, 0.9 * s), x, y + 0.25 * s, z), mat);
  B.add(placed(new THREE.CylinderGeometry(0.28 * s, 0.42 * s, 1.7 * s, 8), x, y + 1.35 * s, z), mat);
  B.add(placed(new THREE.SphereGeometry(0.2 * s, 8, 6), x, y + 2.4 * s, z), mat);
  B.add(placed(new THREE.CylinderGeometry(0.07 * s, 0.07 * s, 0.8 * s, 5), x + 0.3 * s, y + 1.9 * s, z + 0.1 * s, { rz: -0.6 }), mat);
}

// Colonna ionica scanalata con base a toro, capitello a volute e abaco. y0 = piano, h = altezza totale.
export function colonnaIonica(K, x, y0, z, h, r = 0.75) {
  const { B, placed, M } = K;
  B.add(placed(new THREE.CylinderGeometry(r * 0.93, r * 1.07, h - 0.9, 24), x, y0 + 0.5 + (h - 0.9) / 2, z), M.scanalata);
  B.add(placed(new THREE.TorusGeometry(r * 1.09, 0.13, 6, 20), x, y0 + 0.42, z, { rx: Math.PI / 2 }), M.marmo);
  B.add(placed(new THREE.BoxGeometry(r * 2.5, 0.3, r * 2.5), x, y0 + 0.15, z), M.marmoS);
  B.add(placed(new THREE.CylinderGeometry(r * 1.07, r * 0.96, 0.25, 20), x, y0 + h - 0.32, z), M.marmo);
  for (const sd of [-1, 1]) B.add(placed(new THREE.CylinderGeometry(r * 0.4, r * 0.4, r * 2.3, 12), x + sd * r * 1.1, y0 + h - 0.3, z, { rx: Math.PI / 2 }), M.marmo);
  B.add(placed(new THREE.BoxGeometry(r * 2.8, 0.22, r * 2.5), x, y0 + h - 0.05, z), M.marmo);
}

// Colonna dorica scanalata (colonnati): fusto, base, echino, abaco.
export function colonnaDorica(K, x, z, h, r = 0.55) {
  const { B, placed, M } = K;
  B.add(placed(new THREE.CylinderGeometry(r * 0.9, r * 1.08, h - 0.6, 16), x, (h - 0.6) / 2 + 0.25, z), M.scanalataD || M.scanalata);
  B.add(placed(new THREE.BoxGeometry(r * 2.4, 0.25, r * 2.4), x, 0.12, z), M.marmoS);
  B.add(placed(new THREE.CylinderGeometry(r * 1.3, r, 0.3, 16), x, h - 0.25, z), M.marmo);
  B.add(placed(new THREE.BoxGeometry(r * 2.5, 0.25, r * 2.5), x, h - 0.02, z), M.marmo);
}

// Lampione a gas a tre bracci (Ottocento), acceso: lanterne che brillano + luce "lamp" del rig.
export function lampioneGas(K, x, z, { glow, iron, lampLight }) {
  const { B, placed, scene } = K;
  B.add(placed(new THREE.CylinderGeometry(0.5, 0.6, 0.6, 8), x, 0.3, z), iron);
  B.add(placed(new THREE.CylinderGeometry(0.12, 0.22, 4.4, 8), x, 2.6, z), iron);
  B.add(placed(new THREE.SphereGeometry(0.18, 8, 6), x, 1.2, z), iron);
  for (const a of [0, 2.1, 4.2]) {
    const ax = x + Math.sin(a) * 0.7, az = z + Math.cos(a) * 0.7;
    B.add(placed(new THREE.BoxGeometry(0.06, 0.06, 0.8), x + Math.sin(a) * 0.35, 4.6, z + Math.cos(a) * 0.35, { ry: a }), iron);
    const l = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.14, 0.5, 6), glow); l.position.set(ax, 4.55, az); scene.add(l);
    B.add(placed(new THREE.ConeGeometry(0.3, 0.3, 6), ax, 4.95, az), iron);
  }
  lampLight(x, 4.5, z, 12, 12);
}

// Palazzo nobile (Sette-Ottocento): intonaco con texture, piano terra a bugnato con botteghe, marcapiani,
// finestre con cornice e timpanetto, balconcini di ferro al piano nobile, cornicione. Facciata verso +z locale;
// ry ruota il palazzo (per guardare un punto: ry = atan2(cx - x, cz - z)). w, h in metri; seed cambia finestre.
export function palazzo(K, x, z, ry, w, h, { muro, bug, seed = 0, depth = 10 }) {
  const { scene, surf, W_, worldUV, windowAt, M } = K;
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g);
  const add = (geo, mat, px, py, pz, uv = 0) => { geo.translate(px, py, pz); const m = new THREE.Mesh(uv ? worldUV(geo, uv) : geo, mat); m.castShadow = m.receiveShadow = true; g.add(m); return m; };
  const F = depth / 2;
  add(new THREE.BoxGeometry(w, h, depth), muro, 0, h / 2, 0, 3);
  add(new THREE.BoxGeometry(w + 0.1, 5, 0.3), bug, 0, 2.5, F + 0.05, 2.4);
  for (let f = 0; f * 3.6 + 8.6 < h; f++) add(new THREE.BoxGeometry(w + 0.3, 0.3, 0.5), M.marmo, 0, 5.2 + f * 3.6, F + 0.15);
  add(new THREE.BoxGeometry(w + 0.8, 0.9, 1.2), M.marmo, 0, h - 0.2, F + 0.2);
  const cols = Math.max(3, Math.round(w / 3.4));
  for (let c = 0; c < cols; c++) {
    const off = -w / 2 + (c + 0.5) * w / cols;
    add(new THREE.BoxGeometry(1.6, 3.4, 0.2), M.buio, off, 1.7, F + 0.25);
    for (let f = 0; f * 3.6 + 8.6 < h; f++) {
      const wy = 7.0 + f * 3.6;
      add(new THREE.BoxGeometry(1.5, 2.3, 0.18), M.marmo, off, wy, F + 0.06);
      add(new THREE.BoxGeometry(1.8, 0.22, 0.4), M.marmo, off, wy + 1.3, F + 0.12);
      const wg = new THREE.Group(); wg.position.set(off, wy, F + 0.17); g.add(wg);
      windowAt(wg, surf, W_, 0, 0, 0, 0, seed * 41 + f * 5 + c + 900, { w: 1.1, h: 1.9, glowBias: 0.3 });
      if (f === 0 && c % 2 === 0) {
        add(new THREE.BoxGeometry(1.9, 0.15, 0.8), M.marmo, off, wy - 1.05, F + 0.5);
        for (let b = 0; b < 7; b++) add(new THREE.BoxGeometry(0.04, 0.8, 0.04), M.ferro, off - 0.8 + b * 0.27, wy - 0.6, F + 0.85);
      }
    }
  }
  return g;
}

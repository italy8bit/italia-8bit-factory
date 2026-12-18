// AUTO LOW POLY (18/12/2026, video "La freccia"): utilitaria inventata, nessun marchio, nessuna scritta (targa bianca
// liscia). Il muso guarda -z, ruote a terra (y = 0). Restituisce { g, frecce: {sx: [...], dx: [...]}, ruote }: le frecce
// sono mesh MeshBasicMaterial da accendere in update (colore '#ffb030' acceso, '#7a3c10' spento).
import * as THREE from '../vendor/three/three.module.js';

export function utilitaria(col, glow, colore, { L = 3.5, Wd = 1.6, tetto = null } = {}) {
  const g = new THREE.Group();
  const put = (geo, mat, x, y, z, { rx = 0, ry = 0, rz = 0, cast = true } = {}) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
    m.castShadow = cast; m.receiveShadow = true; g.add(m); return m;
  };
  const box = (w, h, d, mat, x, y, z, o) => put(new THREE.BoxGeometry(w, h, d), mat, x, y + h / 2, z, o);
  const corpo = col(colore), scuro = col('#24272d'), vetro = col('#2c3e50'), grigio = col('#9aa0a6');
  const hl = L / 2, hw = Wd / 2;
  // scocca: parte bassa con il cofano un po' più basso davanti, abitacolo arretrato
  box(Wd, 0.55, L, corpo, 0, 0.3, 0);
  box(Wd - 0.02, 0.12, L * 0.34, corpo, 0, 0.85, -hl + L * 0.17);               // cofano
  box(Wd - 0.04, 0.14, L * 0.6, corpo, 0, 0.85, L * 0.12);                      // cintura sotto i vetri
  box(Wd - 0.16, 0.5, L * 0.52, vetro, 0, 0.99, L * 0.1);                       // vetri (blocco scuro)
  box(Wd - 0.12, 0.07, L * 0.5, tetto ? col(tetto) : corpo, 0, 1.49, L * 0.12);   // tetto (più scuro se dato: dall'alto non sbiadisce)
  for (const sx of [-1, 1]) for (const z of [-L * 0.16, L * 0.36]) box(0.07, 0.5, 0.09, corpo, sx * (hw - 0.09), 0.99, z);
  box(0.07, 0.5, 0.06, corpo, -hw + 0.09, 0.99, L * 0.1); box(0.07, 0.5, 0.06, corpo, hw - 0.09, 0.99, L * 0.1);   // montanti B
  // paraurti, griglia senza stemma, fari, fanali, targhe lisce
  box(Wd + 0.04, 0.16, 0.12, scuro, 0, 0.22, -hl - 0.02); box(Wd + 0.04, 0.16, 0.12, scuro, 0, 0.22, hl + 0.02);
  box(0.7, 0.14, 0.03, scuro, 0, 0.55, -hl - 0.01);
  for (const sx of [-1, 1]) {
    put(new THREE.CircleGeometry(0.11, 14), glow('#f6efd8'), sx * (hw - 0.27), 0.62, -hl - 0.02, { ry: Math.PI, cast: false });
    box(0.26, 0.14, 0.03, glow('#a8261e'), sx * (hw - 0.2), 0.58, hl + 0.005, { cast: false });
  }
  targa(col, g, 0, 0.38, hl + 0.09, { w: 0.44, h: 0.11 }); targa(col, g, 0, 0.38, -hl - 0.09, { w: 0.44, h: 0.11, dietro: false });
  // frecce: davanti, dietro e ripetitore sul parafango
  const frecce = { sx: [], dx: [] };
  for (const [nome, sx] of [['sx', -1], ['dx', 1]]) {
    for (const z of [-hl - 0.015, hl + 0.015]) frecce[nome].push(box(0.12, 0.08, 0.03, glow('#7a3c10'), sx * (hw - 0.07), 0.58, z, { cast: false }));
    frecce[nome].push(box(0.03, 0.05, 0.1, glow('#7a3c10'), sx * (hw + 0.005), 0.72, -hl + 0.55, { cast: false }));
  }
  // ruote con coppa grigia
  const ruote = [];
  for (const sx of [-1, 1]) for (const z of [-hl + 0.62, hl - 0.62]) {
    ruote.push(put(new THREE.CylinderGeometry(0.3, 0.3, 0.22, 14), col('#141414'), sx * (hw - 0.08), 0.3, z, { rz: Math.PI / 2 }));
    put(new THREE.CylinderGeometry(0.15, 0.15, 0.23, 10), grigio, sx * (hw - 0.08), 0.3, z, { rz: Math.PI / 2 });
  }
  return { g, frecce, ruote };
}

// targa italiana (Giulio, 18/12): bianca con le bande blu ai lati come la targa 8BITITALY, centro liscio (nessuna scritta)
export function targa(col, parent, x, y, z, { w = 0.52, h = 0.12, dietro = true } = {}) {
  const add = (ww, hh, mat, xx, dz) => { const m = new THREE.Mesh(new THREE.BoxGeometry(ww, hh, 0.02), mat); m.position.set(xx, y, z + (dietro ? dz : -dz)); parent.add(m); };
  add(w + 0.02, h + 0.02, col('#14161c'), x, 0);
  add(w, h, col('#f4f6f8'), x, 0.006);
  for (const sx of [-1, 1]) add(w * 0.11, h, col('#1c4ab0'), x + sx * (w / 2 - w * 0.055), 0.008);
}

// SUV NERO GROSSO (18/12/2026, scena 4; reference/suv/: solo l'idea, nessun design copiato, nessun marchio):
// SUV coupé largo e basso sulle ruote, tetto che scende verso dietro, montante posteriore grosso, fanale a barra rossa
// per tutta la larghezza, scarichi doppi, cerchi enormi a 10 razze, minigonne, griglia gigante a barre (nostra).
// Sagoma = profilo laterale estruso con gli spigoli arrotondati. Le frecce ci sono ma restano SEMPRE spente.
export function suv(col, glow, { L = 5.1, Wd = 2.15 } = {}) {
  const g = new THREE.Group();
  const put = (geo, mat, x, y, z, { rx = 0, ry = 0, rz = 0, cast = true } = {}) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
    m.castShadow = cast; m.receiveShadow = true; g.add(m); return m;
  };
  const box = (w, h, d, mat, x, y, z, o) => put(new THREE.BoxGeometry(w, h, d), mat, x, y + h / 2, z, o);
  const nero = col('#2e323b'), vetro = col('#0a0e14'), crom = col('#d4dade'), plastica = col('#0d0e11');
  const hl = L / 2, hw = Wd / 2, R = 0.64;
  // profilo (u = lungo l'auto, + = muso; y = altezza) estruso sulla larghezza: ruotato di 90 gradi, u -> -z
  const profilo = (pts, larg, mat, bevel = 0.07, x0 = null) => {
    const sh = new THREE.Shape(); sh.moveTo(pts[0][0], pts[0][1]); for (const p of pts.slice(1)) sh.lineTo(p[0], p[1]);
    const geo = new THREE.ExtrudeGeometry(sh, { depth: larg - 2 * bevel, bevelEnabled: bevel > 0, bevelThickness: bevel,
      bevelSize: bevel, bevelSegments: 2, curveSegments: 4 });
    return put(geo, mat, x0 ?? -(larg / 2 - bevel), 0, 0, { ry: Math.PI / 2 });
  };
  const ch = 0.07;
  profilo([[-hl + ch, 0.42], [hl - ch, 0.42], [hl - ch, 0.98], [hl - 0.2, 1.14], [1.05, 1.27], [-hl + 0.12, 1.22],
    [-hl + ch, 1.0]], Wd, nero, ch);                                                     // scocca
  profilo([[1.02, 1.22], [0.05, 1.93], [-0.95, 1.99], [-2.2, 1.58], [-hl + 0.16, 1.24]], Wd - 0.22, vetro, 0.04);   // vetri
  profilo([[0.05, 1.93], [-0.95, 1.99], [-2.2, 1.58], [-2.28, 1.5], [-2.12, 1.5], [-0.95, 1.9], [0.12, 1.85]],
    Wd - 0.14, nero, 0.04);                                                               // tetto che scende
  for (const sx of [-1, 1]) {                                                            // montanti: B sottile, C grosso
    const xc = sx * (hw - 0.13) - 0.03;
    profilo([[-1.45, 1.24], [-1.45, 1.8], [-2.2, 1.58], [-hl + 0.16, 1.24]], 0.06, nero, 0, xc);
    profilo([[-0.42, 1.24], [-0.42, 1.94], [-0.52, 1.93], [-0.52, 1.24]], 0.06, nero, 0, xc);
    box(0.05, 0.05, 2.9, crom, sx * (hw + 0.005), 1.21, -0.25);                         // filo cromato sotto i vetri
    box(0.14, 0.12, L * 0.5, plastica, sx * (hw + 0.03), 0.38, 0.05);                   // minigonna
    box(0.04, 0.03, L * 0.5, crom, sx * (hw + 0.1), 0.46, 0.05);
    for (const z of [-hl + 0.95, hl - 0.95]) box(0.1, 0.28, 1.5, plastica, sx * (hw + 0.02), 0.98, z);   // passaruota
    box(0.24, 0.15, 0.14, nero, sx * (hw + 0.1), 1.3, -0.95);                           // specchietti
  }
  // muso: griglia gigante a barre (niente stemma), prese laterali, fari sottili a striscia
  box(1.5, 0.5, 0.06, plastica, 0, 0.5, -hl - 0.02);
  for (let k = 0; k < 5; k++) box(1.42, 0.035, 0.07, crom, 0, 0.56 + k * 0.095, -hl - 0.035);
  for (const sx of [-1, 1]) {
    box(0.3, 0.32, 0.06, plastica, sx * (hw - 0.22), 0.5, -hl - 0.02);                    // prese d'aria
    box(0.46, 0.07, 0.04, glow('#f4f8ff'), sx * (hw - 0.34), 1.02, -hl + 0.02, { cast: false });
  }
  // coda: barra rossa per tutta la larghezza, paraurti con scarichi doppi ai lati
  box(Wd - 0.12, 0.08, 0.04, glow('#9a1a1e'), 0, 1.02, hl + 0.005, { cast: false });
  box(Wd + 0.04, 0.24, 0.14, plastica, 0, 0.36, hl + 0.02); box(Wd + 0.04, 0.24, 0.14, plastica, 0, 0.36, -hl - 0.02);
  for (const sx of [-1, 1]) for (const d of [-0.1, 0.1])
    put(new THREE.CylinderGeometry(0.05, 0.05, 0.1, 10), crom, sx * (hw - 0.4) + d, 0.4, hl + 0.1, { rx: Math.PI / 2 });
  targa(col, g, 0, 0.72, hl + 0.01); targa(col, g, 0, 0.44, -hl - 0.05, { dietro: false });
  const frecce = { sx: [], dx: [] };
  for (const [nome, sx] of [['sx', -1], ['dx', 1]]) {
    frecce[nome].push(box(0.16, 0.05, 0.03, glow('#5a2c0c'), sx * (hw - 0.2), 0.94, -hl + 0.02, { cast: false }));
    frecce[nome].push(box(0.2, 0.05, 0.03, glow('#5a2c0c'), sx * (hw - 0.18), 0.92, hl + 0.01, { cast: false }));
    frecce[nome].push(box(0.03, 0.04, 0.16, glow('#5a2c0c'), sx * (hw + 0.22), 1.32, -0.95, { cast: false }));   // specchietti
  }
  // cerchi enormi a 10 razze, grigio scuro lucido con bordo cromato
  const ruote = [];
  for (const sx of [-1, 1]) for (const z of [-hl + 0.95, hl - 0.95]) {
    const w = new THREE.Group(); w.position.set(sx * (hw - 0.12), R, z); g.add(w); ruote.push(w);
    const add = (geo, mat, rz = Math.PI / 2) => { const m = new THREE.Mesh(geo, mat); m.rotation.z = rz; m.castShadow = true; w.add(m); return m; };
    add(new THREE.CylinderGeometry(R, R, 0.36, 22), col('#101010'));
    add(new THREE.CylinderGeometry(R * 0.8, R * 0.8, 0.37, 22), crom);
    add(new THREE.CylinderGeometry(R * 0.74, R * 0.74, 0.375, 22), col('#1a1c20'));
    for (let k = 0; k < 10; k++) {
      const a = k / 10 * Math.PI * 2;
      const r = new THREE.Mesh(new THREE.BoxGeometry(0.385, R * 0.66, 0.05), col('#8a9096'));
      r.position.set(0, Math.sin(a) * R * 0.37, Math.cos(a) * R * 0.37); r.rotation.set(Math.PI / 2 - a, 0, 0); r.castShadow = true; w.add(r);
    }
    add(new THREE.CylinderGeometry(0.11, 0.11, 0.39, 10), crom);
  }
  return { g, frecce, ruote };
}

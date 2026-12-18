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
  box(0.42, 0.11, 0.02, col('#f4f1e8'), 0, 0.33, hl + 0.09); box(0.42, 0.11, 0.02, col('#f4f1e8'), 0, 0.33, -hl - 0.09);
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

// SUV NERO ESAGERATO (18/12/2026, scena 4): alto e largo, cerchi enormi cromati, vetri oscurati, griglia gigante a
// barre orizzontali (nostra, senza stemma), fari sottili, cromature, barre sul tetto, pedana. Le frecce ci sono ma
// restano spente (la battuta: "indicatori di direzione non pervenuti"). Targhe con bande blu, centro bianco liscio.
export function suv(col, glow, { L = 5.0, Wd = 2.05 } = {}) {
  const g = new THREE.Group();
  const put = (geo, mat, x, y, z, { rx = 0, ry = 0, rz = 0, cast = true } = {}) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
    m.castShadow = cast; m.receiveShadow = true; g.add(m); return m;
  };
  const box = (w, h, d, mat, x, y, z, o) => put(new THREE.BoxGeometry(w, h, d), mat, x, y + h / 2, z, o);
  const nero = col('#23262e'), vetro = col('#10151c'), crom = col('#d4dade'), plastica = col('#0d0e11');
  const hl = L / 2, hw = Wd / 2, R = 0.6;
  box(Wd, 0.95, L, nero, 0, 0.42, 0);                                                // scocca alta
  box(Wd - 0.04, 0.12, L * 0.3, nero, 0, 1.37, -hl + L * 0.15);                      // cofano lungo e piatto
  box(Wd - 0.16, 0.62, L * 0.62, vetro, 0, 1.37, L * 0.12);                          // vetri oscurati
  box(Wd - 0.1, 0.09, L * 0.6, nero, 0, 1.99, L * 0.13);                             // tetto
  for (const sx of [-1, 1]) {
    box(0.06, 0.06, L * 0.5, crom, sx * (hw - 0.22), 2.08, L * 0.13);               // barre sul tetto
    for (const z of [-L * 0.17, L * 0.07, L * 0.42]) box(0.08, 0.62, 0.1, nero, sx * (hw - 0.1), 1.37, z);
    box(0.04, 0.04, L * 0.62, crom, sx * (hw - 0.06), 1.36, L * 0.12);              // cornice cromata dei vetri
    box(0.16, 0.06, L * 0.46, plastica, sx * (hw + 0.06), 0.42, 0);                  // pedana
    box(0.08, 0.3, 1.3, plastica, sx * (hw + 0.02), 0.62, -hl + 0.85);               // passaruota esagerati
    box(0.08, 0.3, 1.3, plastica, sx * (hw + 0.02), 0.62, hl - 0.85);
  }
  // muso: griglia gigante a barre orizzontali cromate (niente stemma), fari sottili a striscia
  box(Wd - 0.5, 0.62, 0.05, plastica, 0, 0.62, -hl - 0.02);
  for (let k = 0; k < 6; k++) box(Wd - 0.56, 0.035, 0.06, crom, 0, 0.67 + k * 0.1, -hl - 0.03);
  box(Wd - 0.44, 0.05, 0.07, crom, 0, 1.26, -hl - 0.03);
  for (const sx of [-1, 1]) {
    box(0.42, 0.06, 0.04, glow('#f4f8ff'), sx * (hw - 0.3), 1.18, -hl - 0.01, { cast: false });   // fari a striscia
    box(0.5, 0.08, 0.04, glow('#8a1418'), sx * (hw - 0.28), 1.12, hl + 0.01, { cast: false });    // fanali
  }
  box(Wd + 0.06, 0.2, 0.14, plastica, 0, 0.36, -hl - 0.03); box(Wd + 0.06, 0.2, 0.14, plastica, 0, 0.36, hl + 0.03);
  box(Wd - 0.3, 0.04, 0.05, crom, 0, 0.5, hl + 0.06);                                // cromatura dietro
  // targhe: bande blu ai lati, centro bianco liscio (nessuna scritta)
  for (const z of [-hl - 0.11, hl + 0.11]) {
    box(0.52, 0.12, 0.02, col('#f4f1e8'), 0, 0.4, z);
    for (const sx of [-1, 1]) box(0.05, 0.12, 0.025, col('#1f4fa8'), sx * 0.235, 0.4, z);
  }
  const frecce = { sx: [], dx: [] };
  for (const [nome, sx] of [['sx', -1], ['dx', 1]]) {
    for (const z of [-hl - 0.02, hl + 0.02]) frecce[nome].push(box(0.14, 0.07, 0.03, glow('#5a2c0c'), sx * (hw - 0.12), z < 0 ? 1.08 : 1.02, z, { cast: false }));
    frecce[nome].push(box(0.03, 0.04, 0.14, glow('#5a2c0c'), sx * (hw + 0.01), 1.3, -L * 0.15, { cast: false }));   // sugli specchietti
    box(0.22, 0.14, 0.12, nero, sx * (hw + 0.08), 1.38, -L * 0.15);                     // specchietti
  }
  // cerchi enormi cromati a 5 razze
  const ruote = [];
  for (const sx of [-1, 1]) for (const z of [-hl + 0.85, hl - 0.85]) {
    const w = new THREE.Group(); w.position.set(sx * (hw - 0.1), R, z); g.add(w); ruote.push(w);
    const add = (geo, mat, x, y, zz, rz = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, zz); m.rotation.z = rz; m.castShadow = true; w.add(m); return m; };
    add(new THREE.CylinderGeometry(R, R, 0.34, 20), col('#101010'), 0, 0, 0, Math.PI / 2);
    add(new THREE.CylinderGeometry(R * 0.78, R * 0.78, 0.35, 20), crom, 0, 0, 0, Math.PI / 2);
    add(new THREE.CylinderGeometry(R * 0.62, R * 0.62, 0.355, 20), col('#2a2d33'), 0, 0, 0, Math.PI / 2);
    for (let k = 0; k < 5; k++) {
      const a = k / 5 * Math.PI * 2, r = add(new THREE.BoxGeometry(0.36, R * 0.6, 0.09), crom, 0, Math.sin(a) * R * 0.3, Math.cos(a) * R * 0.3);
      r.rotation.set(Math.PI / 2 - a, 0, 0);                                            // razza lungo il raggio
    }
    add(new THREE.CylinderGeometry(0.1, 0.1, 0.37, 10), crom, 0, 0, 0, Math.PI / 2);
  }
  return { g, frecce, ruote };
}

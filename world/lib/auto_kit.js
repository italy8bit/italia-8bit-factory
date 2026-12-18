// AUTO LOW POLY (18/12/2026, video "La freccia"): utilitaria inventata, nessun marchio, nessuna scritta (targa bianca
// liscia). Il muso guarda -z, ruote a terra (y = 0). Restituisce { g, frecce: {sx: [...], dx: [...]}, ruote }: le frecce
// sono mesh MeshBasicMaterial da accendere in update (colore '#ffb030' acceso, '#7a3c10' spento).
import * as THREE from '../vendor/three/three.module.js';

export function utilitaria(col, glow, colore, { L = 3.5, Wd = 1.6 } = {}) {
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
  box(Wd - 0.12, 0.07, L * 0.5, corpo, 0, 1.49, L * 0.12);                      // tetto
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

// LO YACHT DEL TITOLARE (PROVA, 26/12/2026, scena di prova per "Come funziona un'azienda italiana"). Il mare è quello di
// oceano.js con poche onde (spec.calm). La prua guarda la camera (+z): sul ponte davanti c'è il lettino del capo, dietro di lui
// una parete di legno col quadro del fondatore (da vicino sembra il suo ufficio); a prua una corda tira... no: è tirata da
// un gommoncino, dove rema Alex (2.5D, disegnato in Python). Costa con le case colorate all'orizzonte.
// spec.fr per fotogramma: barca [y, rollio, z] | gommone [x, y, z, beccheggio, rollio]. Nessuna scritta e nessun marchio. Metri.
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from '../lib/pixel.js';
import { styleOf } from '../lib/style.js';
import { create as mare } from './oceano.js';

export const PONTE = 1.7;

export async function create(spec, ctx) {
  const M = await mare(Object.assign(spec, { ships: [], calm: spec.calm ?? 0.3, schiuma: false }), ctx), { scene } = M;
  const ST = styleOf(spec), FR = spec.fr || {}, fx = (k, t, d) => { const a = FR[k]; return a ? a[Math.min(a.length - 1, Math.max(0, Math.round(t * 30)))] : d; };
  const C = {}, surf = (o) => ST.surf(o), col = (hex, o = {}) => C[hex + JSON.stringify(o)] || (C[hex + JSON.stringify(o)] = surf({ color: new THREE.Color(hex), ...o }));
  const ptex = (fn, ramp, size, rep) => { const t = pixelTexture(size, (x, y) => [ramp, fn(x, y)]); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return surf({ map: t }); };
  const teak = ptex((x, y) => (x % 8 === 0 ? 0.24 : 0.62 + 0.08 * (hash(x >> 3, y >> 3, 4) - 0.5)), 'legno', 32, [0.55, 0.55]);
  const legnoS = ptex((x, y) => 0.32 + 0.1 * Math.sin(y * 0.8 + x * 0.2), 'legno', 16, [1, 1]);
  const B = new THREE.Group(); scene.add(B);
  const put = (geo, mat, x, y, z, { rx = 0, ry = 0, rz = 0, p = B, cast = true } = {}) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); m.castShadow = cast; m.receiveShadow = true; p.add(m); return m; };
  const box = (w, h, d, mat, x, y, z, o) => put(new THREE.BoxGeometry(w, h, d), mat, x, y + h / 2, z, o);
  const cyl = (a, b, h, mat, x, y, z, s = 12, o) => put(new THREE.CylinderGeometry(a, b, h, s), mat, x, y + h / 2, z, o);
  const ball = (r, mat, x, y, z, o) => put(new THREE.SphereGeometry(r, 10, 8), mat, x, y, z, o);
  const W = col('#fbf6e8'), NAVY = col('#1c2c48'), ORO = col('#e8b83c'), CROMO = col('#cfd8dc');

  // ------------------------------------------------------------ scafo: fasce tra quote diverse, la prua si allarga salendo
  const L0 = -8.5, L1 = 8.2, BEAM = 2.35, NS = 26;
  const semi = (z) => (z < 1.5 ? BEAM - 0.02 * Math.max(0, -6 - z) * 6 : BEAM * Math.pow(Math.max(0, 1 - Math.pow((z - 1.5) / (L1 - 1.5), 2)), 0.62));
  const bordo = (y) => { const u = (y + 0.7) / (PONTE + 0.7), sc = 0.52 + 0.48 * Math.pow(u, 0.7), rk = (1 - u) * 1.9, o = [];
    for (let i = 0; i <= NS; i++) { const z = L0 + (L1 - L0) * (1 - Math.pow(1 - i / NS, 1.6)); o.push([semi(z) * sc, y, z - rk * Math.max(0, (z + 2) / (L1 + 2))]); } return o; };
  const fascia = (y0, y1, mat) => { const a = bordo(y0), b = bordo(y1), v = [];
    for (let i = 0; i < NS; i++) for (const s of [1, -1]) { const P = [[...a[i]], [...a[i + 1]], [...b[i + 1]], [...b[i]]].map(p => [p[0] * s, p[1], p[2]]); const T = s > 0 ? [0, 2, 1, 0, 3, 2] : [0, 1, 2, 0, 2, 3]; for (const k of T) v.push(...P[k]); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(v.length / 3 * 2), 2)); g.computeVertexNormals(); return put(g, mat, 0, 0, 0); };
  const DS = { side: THREE.DoubleSide };
  const SCAFO = { ...DS, emissive: new THREE.Color('#8a929c'), emissiveIntensity: 0.62 };          // bianco anche in ombra
  fascia(-0.7, 0.28, col('#a03426', DS)); fascia(0.28, 1.2, col('#fbf6e8', SCAFO)); fascia(1.2, 1.36, col('#1c2c48', DS)); fascia(1.36, PONTE + 0.16, col('#fbf6e8', SCAFO));
  const pianta = (sc) => { const s = new THREE.Shape(), b = bordo(PONTE); b.forEach(([x, , z], i) => s[i ? 'lineTo' : 'moveTo'](x * sc, z * (z > 0 ? sc : 1))); [...b].reverse().forEach(([x, , z]) => s.lineTo(-x * sc, z * (z > 0 ? sc : 1))); return s; };
  { const g = new THREE.ShapeGeometry(pianta(0.985)); put(g, teak, 0, PONTE, 0, { rx: Math.PI / 2, cast: false }).material.side = THREE.DoubleSide; }
  { const b = bordo(PONTE + 0.16); for (let i = 0; i < NS; i++) for (const s of [1, -1]) { const p = b[i], q = b[i + 1], d = Math.hypot(q[0] - p[0], q[2] - p[2]); box(0.13, 0.07, d + 0.04, legnoS, s * (p[0] + q[0]) / 2, PONTE + 0.14, (p[2] + q[2]) / 2, { ry: s * Math.atan2(q[0] - p[0], q[2] - p[2]) }); } }   // corrimano di legno
  for (const s of [1, -1]) { for (let i = 0; i < 9; i++) { const z = -7.6 + i * 1.35; cyl(0.022, 0.022, 0.6, CROMO, s * (semi(z) - 0.06), PONTE + 0.18, z, 6); } for (const h of [0.45, 0.78]) box(0.035, 0.035, 10.8, CROMO, s * (BEAM - 0.07), PONTE + h, -2.2); }
  for (const s of [1, -1]) for (let i = 0; i < 4; i++) { const m = put(new THREE.CylinderGeometry(0.17, 0.17, 0.06, 14), NAVY, s * 2.13, 0.86, -5.6 + i * 1.8, { rz: Math.PI / 2 }); m.scale.set(1, 1, 1.6); }   // oblò
  for (const s of [-1, 1]) { cyl(0.07, 0.09, 0.22, CROMO, s * 0.16, PONTE, 7.0, 10); cyl(0.11, 0.11, 0.05, CROMO, s * 0.16, PONTE + 0.2, 7.0, 10); }                                                       // bitta a prua

  // ------------------------------------------------------------ cabina: parete di legno verso prua (sembra l'ufficio del capo)
  const cz = 1.3, cw = 3.3, ch = 2.8;
  box(cw, ch, 6.0, W, 0, PONTE, cz - 3.05); box(cw - 0.12, ch - 0.08, 0.1, legnoS, 0, PONTE, cz);
  for (let i = 0; i < 6; i++) box(0.03, ch - 0.1, 0.04, col('#5a2c18'), -1.5 + i * 0.6, PONTE, cz + 0.06, { cast: false });
  box(cw - 0.1, 0.06, 0.06, col('#c8902c'), 0, PONTE + 0.78, cz + 0.07, { cast: false });
  for (const s of [1, -1]) box(0.04, 0.75, 4.6, NAVY, s * (cw / 2 + 0.01), PONTE + 1.15, cz - 3.0);
  box(cw + 0.7, 0.14, 7.2, W, 0, PONTE + ch, cz - 2.7); box(cw + 0.74, 0.05, 7.24, ORO, 0, PONTE + ch + 0.04, cz - 2.7);
  box(2.6, 0.7, 2.6, W, 0, PONTE + ch + 0.14, cz - 2.6); box(2.5, 0.55, 0.06, col('#5fb0d0'), 0, PONTE + ch + 0.75, cz - 1.25, { rx: -0.45 });
  for (const s of [1, -1]) box(0.16, 1.7, 0.4, W, s * 1.35, PONTE + ch + 0.14, cz - 4.4, { rx: 0.18 }); box(3.0, 0.16, 0.55, W, 0, PONTE + ch + 1.75, cz - 4.55);
  ball(0.3, W, 0.7, PONTE + ch + 2.1, cz - 4.5); cyl(0.02, 0.03, 1.9, CROMO, -0.8, PONTE + ch + 1.9, cz - 4.5, 6);
  const radar = new THREE.Group(); radar.position.set(0, PONTE + ch + 2.1, cz - 4.5); B.add(radar); box(1.0, 0.12, 0.12, CROMO, 0, 0, 0, { p: radar });
  const band = []; for (let i = 0; i < 9; i++) band.push(box(0.11, 0.62, 0.02, col(i < 3 ? '#3a8a4a' : i < 6 ? '#fbf6e8' : '#c4402c'), -0.8 + 0.09 + i * 0.105, PONTE + ch + 3.1, cz - 4.5, { cast: false }));   // bandiera all'antenna
  const quadro = async (url, x, y, w, h) => {
    box(w + 0.16, h + 0.16, 0.05, col('#c8902c'), x, y - 0.08, cz + 0.09); box(w + 0.06, h + 0.06, 0.02, col('#6a3c14'), x, y - 0.03, cz + 0.12); if (!url) return;
    const img = new Image(); img.src = url; await img.decode(); const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height; cv.getContext('2d').drawImage(img, 0, 0);
    const t = new THREE.CanvasTexture(cv); t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; t.colorSpace = THREE.NoColorSpace; put(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t }), x, y + h / 2, cz + 0.135, { cast: false }); };
  await quadro(spec.ritratto, 0.92, PONTE + 1.05, 0.8, 0.98);

  // ------------------------------------------------------------ lettino, tavolino con l'aperitivo, ombrellone, asciugamano
  const py = PONTE, lz = 3.0, pelle = col('#4e1a14'), pelle2 = col('#5c2018');
  box(1.0, 0.95, 0.16, pelle, 0, py + 0.36, lz - 0.42, { rx: -0.12 }); box(0.92, 0.12, 2.3, pelle2, 0, py + 0.3, lz + 0.8); for (const s of [-1, 1]) for (const z of [-0.2, 1.8]) box(0.07, 0.3, 0.07, legnoS, s * 0.4, py, lz + z);
  for (const s of [-1, 1]) box(0.1, 0.16, 0.7, pelle, s * 0.5, py + 0.42, lz + 0.02); box(0.8, 0.02, 1.1, col('#fbf6e8'), 0, py + 0.425, lz + 1.35); for (let i = 0; i < 3; i++) box(0.8, 0.024, 0.12, col('#2f6bb8'), 0, py + 0.425, lz + 1.0 + i * 0.34);
  const tx = -0.98, tz = lz + 0.25; cyl(0.03, 0.05, 0.62, CROMO, tx, py, tz, 8); cyl(0.36, 0.36, 0.05, W, tx, py + 0.62, tz, 18);
  { const vetro = col('#f08a28', { emissive: new THREE.Color('#e06a18'), emissiveIntensity: 0.35 }); cyl(0.1, 0.07, 0.24, vetro, tx + 0.08, py + 0.67, tz + 0.05, 14); cyl(0.105, 0.1, 0.05, col('#dff0f4'), tx + 0.08, py + 0.9, tz + 0.05, 14); cyl(0.012, 0.012, 0.4, col('#d23424'), tx + 0.12, py + 0.78, tz + 0.05, 6, { rz: -0.3 }); put(new THREE.CylinderGeometry(0.075, 0.075, 0.02, 14), col('#f8c040'), tx - 0.02, py + 0.94, tz + 0.08, { rx: Math.PI / 2 });
    cyl(0.1, 0.07, 0.07, col('#3a68a8'), tx - 0.18, py + 0.67, tz + 0.1, 12); for (let i = 0; i < 5; i++) ball(0.035, col('#7a9a3c'), tx - 0.18 + 0.05 * Math.cos(i * 1.3), py + 0.75, tz + 0.1 + 0.05 * Math.sin(i * 1.3)); }
  const ox = 1.72, oz = lz - 0.2; cyl(0.04, 0.04, 3.25, W, ox, py, oz, 8); { const g = new THREE.Group(); g.position.set(ox - 0.1, py + 3.1, oz + 0.1); g.rotation.z = 0.12; B.add(g); for (let i = 0; i < 10; i++) { const q = new THREE.Mesh(new THREE.ConeGeometry(1.55, 0.62, 1, 1, false, i * Math.PI / 5, Math.PI / 5), col(i % 2 ? '#fbf6e8' : '#d23424', DS)); q.castShadow = true; g.add(q); } }
  put(new THREE.TorusGeometry(0.3, 0.085, 8, 18), col('#e8562c'), -1.25, py + 0.42, cz + 0.16); for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + 0.78; box(0.14, 0.2, 0.19, W, -1.25 + 0.3 * Math.cos(a), py + 0.32 + 0.3 * Math.sin(a), cz + 0.16, { rz: a + Math.PI / 2 }); }   // salvagente

  // ------------------------------------------------------------ gommoncino e corda
  const G = new THREE.Group(); scene.add(G); { const o = { p: G }, ar = col('#f0782c'), t = put(new THREE.TorusGeometry(0.72, 0.23, 10, 24), ar, 0, 0.16, 0, { p: G, rx: Math.PI / 2 }); t.scale.set(1, 1.3, 1);
    const f = put(new THREE.CircleGeometry(0.7, 20), col('#5a3a28'), 0, 0.06, 0, { p: G, rx: -Math.PI / 2 }); f.scale.set(1, 1.3, 1); for (const a of [0.5, 1.2, 1.94, 2.64, 3.7, 4.71, 5.7]) { const x = 0.72 * Math.cos(a), z = 0.936 * Math.sin(a); box(0.16, 0.49, 0.49, W, x, -0.085, z, { p: G, ry: -Math.atan2(z, x) - Math.PI / 2 }).scale.set(1, 1, 1); }
    box(0.62, 0.34, 0.02, col('#e8d8b0'), 0.1, 0.1, 1.2, { p: G }).visible = false; put(new THREE.TorusGeometry(0.06, 0.02, 6, 10), CROMO, 0, 0.3, -1.12, o); }
  const NC = 12, corda = []; for (let i = 0; i < NC; i++) corda.push(put(new THREE.CylinderGeometry(0.03, 0.03, 1, 6), col('#e8d49a'), 0, 0, 0, { p: scene })); const up = new THREE.Vector3(0, 1, 0);
  function tira(t) {
    const g = fx('gommone', t, [0, 0, 13.6, 0, 0]), b = fx('barca', t, [0, 0]), ten = fx('tesa', t, 0.5);
    G.position.set(g[0], g[1], g[2]); G.rotation.set(g[3], 0, g[4]); B.position.set(0, b[0], b[2] || 0); B.rotation.z = b[1];
    const A = new THREE.Vector3(g[0], g[1] + 0.3, g[2] - 1.15), Z = new THREE.Vector3(0, b[0] + PONTE + 0.16, 8.22 + (b[2] || 0)), at = (u) => A.clone().lerp(Z, u).add(new THREE.Vector3(0, -(0.85 - 0.75 * ten) * 4 * u * (1 - u) * 0.8, 0));
    corda.forEach((m, i) => { const p = at(i / NC), q = at((i + 1) / NC), d = q.clone().sub(p), l = d.length(); m.position.copy(p).addScaledVector(d, 0.5); m.scale.set(1, l * 1.03, 1); m.quaternion.setFromUnitVectors(up, d.divideScalar(l)); });
  }

  // ------------------------------------------------------------ costa: colline e paese colorato all'orizzonte
  const ZC = -92, lont = (hex) => col(hex, { emissive: new THREE.Color(hex), emissiveIntensity: 0.3 });
  for (let i = 0; i < 13; i++) { const m = ball(13 + 9 * hash(i, 1, 6), lont(['#3f7a34', '#5c9c40', '#4c8a36'][i % 3]), -78 + i * 13, -4, ZC - 20 - 8 * hash(i, 2, 6), { p: scene, cast: false }); m.scale.set(1.3, 0.95, 0.6); }
  for (let i = 0; i < 66; i++) {                                // tre file di casette a terrazza, tetti rossi e persiane
    const r = i % 3, x = -40 + Math.floor(i / 3) * 3.7 + 1.5 * hash(i, 3, 6) + r * 1.1, h = 2.3 + 1.7 * hash(i, 4, 6), y = -0.4 + r * (1.9 + 0.9 * hash(i, 9, 6)), z = ZC - r * 3; if (r === 2 && hash(i, 8, 2) > 0.6) continue;
    box(2.3, h, 2.4, lont(['#f0b050', '#e88a5a', '#f4dcae', '#d86a4a', '#f0b8a0'][Math.floor(hash(i, 5, 6) * 5)]), x, y, z, { p: scene, cast: false }); const t = put(new THREE.ConeGeometry(1.95, 0.95, 4), lont('#b4482c'), x, y + h + 0.45, z, { p: scene, ry: Math.PI / 4, cast: false }); t.scale.z = 0.95;
    for (let k = 0; k < 2; k++) for (let q = 0; q < 2; q++) if (h > 2.8 || q === 0) box(0.42, 0.62, 0.1, lont('#3a6a5a'), x - 0.52 + k * 1.04, y + h - 0.95 - q * 1.1, z + 1.22, { p: scene, cast: false }); }
  box(1.7, 8.5, 1.7, lont('#f4dcae'), 11, 0, ZC - 1, { p: scene, cast: false }); put(new THREE.ConeGeometry(1.45, 2.6, 4), lont('#b4482c'), 11, 9.8, ZC - 1, { p: scene, ry: Math.PI / 4, cast: false });   // campanile
  for (let i = 0; i < 5; i++) { const x = [-27, -15, 17, 26, 34][i], z = -58 - 9 * hash(i, 1, 9); box(1.1, 0.5, 3.0, W, x, 0, z, { p: scene, cast: false }); const v = new THREE.Shape(); v.moveTo(0, 0); v.lineTo(2.4, 0.3); v.lineTo(0, 6); v.lineTo(0, 0); put(new THREE.ShapeGeometry(v), col(i % 2 ? '#f49a7a' : '#fbf6e8', DS), x, 0.9, z, { p: scene, cast: false }); }   // vele

  const agg = M.update, P = spec.loop_period || 8;
  return { ...M, update(t, tau) { agg(t, tau); tira(t); radar.rotation.y = tau / P * 2 * Math.PI * 3; band.forEach((m, i) => { m.position.z = cz - 4.5 + 0.05 * i / 9 * Math.sin(2 * Math.PI * (tau / P * 8 - i * 0.11)); }); } };
}

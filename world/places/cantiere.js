// CANTIERE DI PAESE (PROVA 27/12/2026, video "Il vecchio italiano"): marciapiede, rete arancione, buca con i tubi,
// escavatore, betoniera, mattoni, transenne a strisce e case dietro. Nessuna scritta, nessun marchio.
// Il Nonno sta sul marciapiede (z > 0) e guarda oltre la rete (z = 0) verso la buca (z < 0).
// Movimenti periodici in P secondi: braccio dell'escavatore, betoniera, lampeggianti. Camera: camShots dal video.
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from '../lib/pixel.js';
import { matTex } from '../lib/library.js';
import { styleOf } from '../lib/style.js';
import { aim } from '../lib/landscape.js';

export async function create(spec, { W, H }) {
  const ST = styleOf(spec), P = spec.loop_period || 6;
  const surf = (o) => ST.surf(o), C = {};
  // il sole del cielo sta dietro la scena: un po' di luce propria tiene vivi i colori delle facciate e della rete
  const viva = (h, e) => ({ color: new THREE.Color(h), emissive: new THREE.Color(h).multiplyScalar(e) });
  const col = (h) => C[h] || (C[h] = surf(viva(h, 0.24)));
  const glow = (h) => new THREE.MeshBasicMaterial({ color: new THREE.Color(h) });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(45, W / H, 0.05, 600);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xdff0ff, 0xa08060, 1.0));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.3);
  sun.position.set(-12, 18, 9); sun.target.position.set(0, 0, -2); scene.add(sun, sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 0.5, far: 70 });

  const tex = async (n, rep) => surf({ map: await matTex(n, rep, { soft: ST.soft }) });
  const win = {};
  for (const n of ['finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana']) win[n] = surf({ map: await matTex(n, [1, 1], { group: 'windows', soft: ST.soft * 0.5 }) });
  const plaster = await matTex('intonaco_bianco', [2, 2], { soft: ST.soft });
  const tint = (h) => surf({ map: plaster, ...viva(h, 0.34) });
  const noise = (ramp, v, a, rep) => { const t = pixelTexture(32, (x, y) => [ramp, v + a * (hash(x, y, 5) - 0.5) + a * 0.6 * (hash(x >> 2, y >> 2, 8) - 0.5)]); t.repeat.set(...rep); return surf({ map: t, color: new THREE.Color('#a8988c') }); };
  const terra = noise('legno', 0.62, 0.22, [6, 6]), terraS = noise('legno', 0.42, 0.2, [3, 3]);
  const marcia = await tex('lastricato', [10, 1.6]), strada = await tex('sampietrini', [14, 5]), matt = await tex('mattoni', [1, 1]);
  const strisce = (() => { const t = pixelTexture(16, (x, y) => (((x + y) >> 3) % 2) ? ['pomodoro', 0.6] : ['bianco', 0.95]); return surf({ map: t }); })();

  const put = (g, m, x, y, z, { rx = 0, ry = 0, rz = 0, cast = true, parent = scene } = {}) => {
    const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = cast; o.receiveShadow = true; parent.add(o); return o; };
  const box = (w, h, d, m, x, y, z, o) => put(new THREE.BoxGeometry(w, h, d), m, x, y + h / 2, z, o);       // y = base
  const cyl = (a, b, h, m, x, y, z, o, s = 14) => put(new THREE.CylinderGeometry(a, b, h, s), m, x, y, z, o);
  const grp = (x, y, z, parent = scene) => { const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g; };

  // ---------------- terreno: strada e marciapiede (z > 0), sterrato (z < 0) con la buca
  box(40, 0.2, 12, strada, 0, -0.32, 8.2, { cast: false });
  box(40, 0.2, 2.6, marcia, 0, -0.2, 1.1, { cast: false }); box(40, 0.24, 0.18, col('#c9c2b4'), 0, -0.24, 2.45);
  const bx = 2.6, z0 = -2.2, z1 = -5.4, dep = 1.7;                                    // buca: |x| < bx, z tra z1 e z0
  box(40, 0.2, 2.0, terra, 0, -0.2, -1.2, { cast: false }); box(40, 0.2, 16, terra, 0, -0.2, z1 - 8, { cast: false });
  for (const s of [-1, 1]) box(18, 0.2, z0 - z1, terra, s * (bx + 9), -0.2, (z0 + z1) / 2, { cast: false });
  box(2 * bx, 0.1, z0 - z1, terraS, 0, -dep, (z0 + z1) / 2);
  box(2 * bx, dep, 0.1, terraS, 0, -dep, z1); for (const s of [-1, 1]) box(0.1, dep, z0 - z1, terraS, s * bx, -dep, (z0 + z1) / 2);
  for (let i = 0; i < 3; i++) cyl(0.17, 0.17, 2 * bx, col(['#d2743a', '#5b86c0', '#d2743a'][i]), 0, -1.35 + (i === 1 ? 0.28 : 0), -4.5 + i * 0.32, { rz: Math.PI / 2 });
  // mucchi di terra e sassi
  const mucchio = (x, z, r, h, k) => { const g = new THREE.ConeGeometry(r, h, 11, 3), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) if (p.getY(i) < h / 2 - 0.01) { const n = 0.8 + 0.4 * hash(i % 11, Math.round(p.getY(i) * 9), k); p.setX(i, p.getX(i) * n); p.setZ(i, p.getZ(i) * n); }
    g.computeVertexNormals(); put(g, terra, x, h / 2 - 0.05, z); };
  mucchio(-3.9, -3.9, 1.3, 1.5, 1); mucchio(-4.9, -3.0, 0.9, 0.9, 2); mucchio(4.8, -7.8, 1.6, 1.7, 3);
  for (let i = 0; i < 26; i++) { const x = -6 + 12 * hash(i, 1, 4), z = -0.6 - 1.4 * hash(i, 2, 4), r = 0.04 + 0.07 * hash(i, 3, 4); put(new THREE.DodecahedronGeometry(r), col(i % 3 ? '#a89a86' : '#8a7460'), x, r * 0.5, z); }

  // ---------------- rete arancione: maglia vera (listelli), pali e transenne a strisce
  const rete = surf(viva('#ff8a2c', 0.45)), palo = col('#8b95a2');
  const RX = 7, RH = 0.88;
  for (let y = 0.14; y <= RH; y += 0.13) box(2 * RX, 0.026, 0.012, rete, 0, y, 0);
  for (let x = -RX; x <= RX; x += 0.15) box(0.02, RH - 0.1, 0.01, rete, x, 0.12, 0);
  box(2 * RX, 0.06, 0.016, rete, 0, RH + 0.03, 0);
  for (let x = -6.5; x <= 6.6; x += 2.0) { cyl(0.028, 0.028, 1.06, palo, x, 0.53, -0.04); cyl(0.045, 0.045, 0.05, col('#e8432c'), x, 1.08, -0.04); }
  const lampi = [];
  const transenna = (x, z, ry) => { const g = grp(x, 0, z); g.rotation.y = ry; const o = { parent: g };
    for (const s of [-1, 1]) { box(0.05, 1.0, 0.05, palo, s * 0.62, 0, 0, o); box(0.06, 0.05, 0.5, palo, s * 0.62, 0, 0, o); }
    box(1.5, 0.2, 0.04, strisce, 0, 0.75, 0.04, o); box(1.5, 0.2, 0.04, strisce, 0, 0.38, 0.04, o);
    const l = put(new THREE.SphereGeometry(0.09, 10, 8), glow('#ffb43c'), 0.62, 1.1, 0, o); lampi.push(l); };
  transenna(-2.9, -0.9, 0.25); transenna(3.4, -1.2, -0.2);
  const cono = (x, z) => { box(0.34, 0.04, 0.34, col('#d8521c'), x, 0, z); cyl(0.03, 0.13, 0.48, col('#f47a20'), x, 0.28, z); cyl(0.072, 0.09, 0.1, col('#fbf6ec'), x, 0.31, z); };
  cono(-1.6, -1.5); cono(1.9, -1.7); cono(2.6, 0.5);

  // ---------------- escavatore giallo: cingoli, torretta, cabina di vetro, braccio che scava (periodico)
  const G = col('#f4b41c'), Gs = col('#d4901a'), N = col('#3a3a44'), V = col('#8fc6dc');
  const ex = grp(1.75, 0, -7.1); ex.rotation.y = 0.1; const e = { parent: ex };
  for (const s of [-1, 1]) { box(0.5, 0.5, 2.5, N, s * 0.85, 0.05, 0, e); for (const z of [-1.2, 1.2]) cyl(0.3, 0.3, 0.52, N, s * 0.85, 0.31, z, { ...e, rz: Math.PI / 2 }); for (let i = -1; i <= 1; i++) cyl(0.17, 0.17, 0.56, col('#6a6a76'), s * 0.85, 0.3, i * 0.6, { ...e, rz: Math.PI / 2 }); }
  cyl(0.6, 0.6, 0.18, N, 0, 0.65, 0, e);
  const tor = grp(0, 0.74, 0, ex), t = { parent: tor };
  box(2.0, 0.62, 2.3, G, 0, 0, -0.35, t); box(1.95, 0.95, 0.95, Gs, 0, 0, -1.25, t); box(2.04, 0.1, 2.34, N, 0, 0, -0.35, t);
  box(0.9, 1.35, 1.15, G, 0.5, 0.62, 0.15, t); box(0.74, 0.8, 0.04, V, 0.5, 0.98, 0.73, t); box(0.92, 0.76, 0.85, V, 0.5, 1.02, 0.15, t); box(1.0, 0.1, 1.28, Gs, 0.5, 1.97, 0.15, t);
  cyl(0.05, 0.05, 0.5, N, -0.6, 1.2, -1.2, t); const gir = put(new THREE.SphereGeometry(0.1, 10, 8), glow('#ffb43c'), 0.5, 2.14, 0.0, t); lampi.push(gir);
  const b1 = grp(-0.4, 0.55, 0.75, tor); box(0.32, 2.7, 0.42, G, 0, 0, 0, { parent: b1 }); cyl(0.07, 0.07, 1.5, col('#c4ccd4'), 0, 0.95, 0.36, { parent: b1, rx: 0.12 });
  const b2 = grp(0, 2.6, 0, b1); box(0.26, 2.0, 0.32, G, 0, 0, 0, { parent: b2 }); cyl(0.2, 0.2, 0.36, N, 0, 0, 0, { parent: b2, rz: Math.PI / 2 });
  const b3 = grp(0, 1.95, 0, b2); box(0.72, 0.6, 0.12, N, 0, 0, -0.22, { parent: b3 }); box(0.72, 0.12, 0.55, N, 0, 0.52, 0.02, { parent: b3 });
  for (const s of [-1, 1]) box(0.06, 0.6, 0.5, N, s * 0.34, 0, 0, { parent: b3 }); for (let i = -1; i <= 1; i++) box(0.1, 0.1, 0.2, col('#c4ccd4'), i * 0.24, 0.54, 0.36, { parent: b3 });

  // ---------------- betoniera, bancale di mattoni, sacchi di cemento, carriola, casotto
  const be = grp(-2.5, 0, -6.6); for (const s of [-1, 1]) box(0.07, 1.0, 0.07, N, s * 0.5, 0, 0, { parent: be }); box(1.1, 0.07, 0.9, N, 0, 0.1, 0, { parent: be });
  const tilt = grp(0, 1.05, 0, be); tilt.rotation.x = 0.9; const tam = grp(0, 0, 0, tilt);
  cyl(0.5, 0.42, 0.45, col('#e8602c'), 0, -0.1, 0, { parent: tam }); cyl(0.27, 0.5, 0.45, col('#e8602c'), 0, 0.35, 0, { parent: tam }); cyl(0.22, 0.22, 0.02, col('#3a2a22'), 0, 0.585, 0, { parent: tam }); for (let i = 0; i < 3; i++) box(0.06, 0.4, 0.06, col('#a83c18'), 0.48 * Math.cos(i * 2.09), -0.3, 0.48 * Math.sin(i * 2.09), { parent: tam });
  box(1.2, 0.12, 0.8, col('#b98a52'), -3.6, 0, -1.9); for (let r = 0; r < 4; r++) for (let i = 0; i < 4; i++) box(0.27, 0.15, 0.7, matt, -4.03 + i * 0.285, 0.12 + r * 0.16, -1.9);
  for (let i = 0; i < 5; i++) box(0.62, 0.17, 0.4, col(i % 2 ? '#d8d2c4' : '#c4bcac'), 3.9 + (i % 2) * 0.08, i * 0.17, -2.4, { ry: 0.1 * i });
  box(2.4, 2.2, 1.6, col('#7fb0c8'), -5.4, 0.1, -9.3); box(2.6, 0.12, 1.8, col('#e8ecec'), -5.4, 2.3, -9.3); box(0.7, 1.6, 0.05, col('#4e7c96'), -5.0, 0.15, -8.48); box(0.6, 0.5, 0.05, col('#fceb9d'), -6.0, 1.1, -8.48);

  // ---------------- case del paese: dietro il cantiere e dall'altra parte della strada (controcampo)
  const casa = (x, z, w, h, c, ry, k) => { const g = grp(x, 0, z); g.rotation.y = ry; const o = { parent: g };
    box(w, h, 4, tint(c), 0, -0.2, -2, o); box(w + 0.4, 0.24, 4.6, col('#ae5835'), 0, h - 0.2, -1.9, o); box(w + 0.05, 0.8, 0.1, col('#b8a88e'), 0, -0.2, 0.02, o);
    const n = Math.max(2, Math.round(w / 1.9));
    for (let i = 0; i < n; i++) for (let y = 1.7; y < h - 1.4; y += 2.3) { const xx = (i - (n - 1) / 2) * (w / n), kind = hash(i, Math.round(y), k) > 0.5 ? 'finestra_tende_aperte' : 'finestra_tende_chiuse';
      put(new THREE.PlaneGeometry(0.85, 1.35), win[kind], xx, y + 0.6, 0.03, { ...o, cast: false }); for (const s of [-1, 1]) put(new THREE.PlaneGeometry(0.4, 1.35), win.persiana, xx + s * 0.64, y + 0.6, 0.04, { ...o, cast: false });
      if (hash(i, Math.round(y), k + 4) > 0.45) { box(0.95, 0.18, 0.24, col('#ae5835'), xx, y - 0.25, 0.14, o); for (let f = -2; f <= 2; f++) put(new THREE.SphereGeometry(0.1, 7, 5), col(f % 2 ? '#d23424' : '#4c923e'), xx + f * 0.19, y, 0.16, o); } } };
  casa(-6.6, -12.5, 5.2, 8.4, '#f0c04c', 0.12, 1); casa(-1.3, -13.3, 5.4, 10.6, '#e99a80', 0, 2); casa(4.1, -13.0, 5.2, 8.9, '#f6e2b4', 0, 3); casa(9.4, -12.2, 5.4, 10.2, '#d88850', -0.15, 4);
  casa(-6.4, 12.5, 5.6, 9.2, '#e8a86c', Math.PI, 5); casa(-0.7, 13.0, 5.6, 10.4, '#f0c860', Math.PI, 6); casa(5.0, 12.6, 5.6, 8.8, '#e8a090', Math.PI, 7);
  for (const s of [-1, 1]) { box(0.4, 9, 26, tint(s < 0 ? '#ecac7e' : '#f2d088'), s * 12, -0.2, 0); }

  const shots = spec.camShots || [{ eye: [0, 1.7, 5.2], target: [0, 1.3, -3], mm: 24 }];
  const CF = spec.camFrames;                                  // una camera per fotogramma (video animato)
  function update(t, tau) {
    aim(camera, CF ? CF[Math.min(CF.length - 1, Math.max(0, Math.round(t * 30)))] : shots[Math.min(shots.length - 1, Math.max(0, Math.floor(t)))]);
    const a = 2 * Math.PI * (((tau % P) + P) % P) / P, s = Math.sin(a), c = Math.cos(a);
    tor.rotation.y = 0.10 * s; b1.rotation.x = 0.62 + 0.10 * c; b2.rotation.x = 1.75 + 0.22 * s; b3.rotation.x = 0.35 + 0.35 * c;
    tam.rotation.y = 2 * a; lampi.forEach((l, i) => l.material.color.set(Math.floor((tau * 2 + i) % 2) ? '#ffe08a' : '#c85a14'));
  }
  return { scene, camera, anchors: {}, update,
    post: { fogColor: [0.86, 0.9, 0.92], fogNear: 40, fogFar: 200, fogSteps: 4, fogMax: 0.2, sat: 1.05, ditherBias: 0.5 } };
}

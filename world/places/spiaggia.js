// LA SPIAGGIA ITALIANA (PROVA, 12/12/2026, video "Who is Alex Donghi?"): lido visto dall'alto.
// Sabbia dorata a grana fine, battigia bagnata più scura, schiuma che va e viene (periodica in P), mare a fasce
// (turchese vicino, blu mediterraneo al largo). File di ombrelloni a spicchi (rosso, azzurro, arancio con il bianco),
// teli a righe, qualche borsa, secchiello, pallone e una ciambella: niente marchi e niente scritte.
// Il telo di Alex (righe blu e bianche) sta nell'origine, lungo z: la testa verso il mare (-z).
// Camera: spec.cam = {eye, target, mm} fissa, oppure spec.camFrames = [{eye, target, mm}, ...] una per fotogramma
// (decisa dal video; il Python ricalcola la stessa proiezione per mettere Alex e gli NPC nel mondo in metri).
// Unità in metri, y in alto, il mare verso -z.
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash, smooth } from '../lib/pixel.js';
import { waterTex } from '../lib/library.js';
import { styleOf } from '../lib/style.js';
import { Batch, placed, worldUV, aim } from '../lib/landscape.js';

export const CAM = { eye: [0, 26, 9], target: [0, 0, -1.5], mm: 30 };
export const SHORE = -9.0;                   // z della battigia (dove l'acqua tocca la sabbia, a metà dell'onda)

export async function create(spec, { W, H }) {
  const ST = styleOf(spec), P = spec.loop_period || 6;
  const surf = (o) => ST.surf(o);
  const col = (hex) => surf({ color: new THREE.Color(hex) });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 2000);
  scene.add(camera);
  const LT = spec.light || null;
  scene.add(LT ? new THREE.HemisphereLight(new THREE.Color(LT.hemi_sky), new THREE.Color(LT.hemi_ground), LT.hemi_i)
    : new THREE.HemisphereLight(0xdff2ff, 0x8a6a50, 1.2));
  const sun = LT ? new THREE.DirectionalLight(new THREE.Color(LT.sun), LT.sun_i) : new THREE.DirectionalLight(0xfff0d8, 2.3);
  // luce da alto-sinistra (come Alex): il sole sta a sinistra e un po' verso il mare
  if (LT) { const e = LT.elev * Math.PI / 180; sun.position.set(-20 * Math.cos(e), 3 + 40 * Math.sin(e), -10 * Math.cos(e)); }
  else sun.position.set(-14, 30, -8);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0006;
  Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 90 });
  scene.add(sun, sun.target);

  const put = (geo, mat, x = 0, y = 0, z = 0, cast = true) => {
    geo.translate(x, y, z);
    const m = new THREE.Mesh(geo, mat); m.castShadow = cast; m.receiveShadow = true; scene.add(m); return m;
  };

  // ---------------------------------------------------------------- sabbia, battigia, mare
  const sand = pixelTexture(32, (x, y) => ['ocra', 0.66 + 0.08 * (smooth(x, y, 8, 3) - 0.5) + (hash(x, y, 11) > 0.9 ? 0.07 : 0)
    - (hash(x, y, 12) > 0.93 ? 0.1 : 0)], [1, 1]);
  const wet = pixelTexture(32, (x, y) => ['ocra', 0.5 + 0.06 * (smooth(x, y, 6, 5) - 0.5) - (hash(x, y, 13) > 0.92 ? 0.08 : 0)], [1, 1]);
  put(worldUV(new THREE.BoxGeometry(120, 0.2, 60)), surf({ map: sand }), 0, -0.1, SHORE + 30.6);
  put(worldUV(new THREE.BoxGeometry(120, 0.2, 2.4)), surf({ map: wet }), 0, -0.098, SHORE + 0.4);
  const mare = await waterTex('mare', [1, 1], 1.5);
  // acqua bassa turchese (si vede la sabbia sotto), poi il blu mediterraneo; le increspature scorrono col ciclo P
  const shallow = pixelTexture(32, (x, y) => ['azzurro', 0.86 - 0.12 * (smooth(x, y, 8, 21) - 0.5)
    + (Math.sin(x * 0.4 + Math.sin(y * 0.5) * 1.5) * Math.sin(y * 0.8) > 0.72 ? 0.12 : 0)]);
  const seaNear = new THREE.MeshBasicMaterial({ map: shallow, color: new THREE.Color('#d8fff4') });
  const seaFar = new THREE.MeshBasicMaterial({ map: mare.tex, color: new THREE.Color('#d0f4ff') });    // blu mediterraneo
  for (const [m, z0, z1] of [[seaNear, SHORE - 6, SHORE + 0.6], [seaFar, SHORE - 400, SHORE - 6]]) {
    const g = new THREE.PlaneGeometry(400, z1 - z0); g.rotateX(-Math.PI / 2);
    const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 400 / 3, uv.getY(i) * (z1 - z0) / 3);
    put(g, m, 0, -0.05, (z0 + z1) / 2, false);
  }
  // schiuma: due strisce ondulate che salgono e scendono sulla battigia (ciclo P, sfasate di mezzo giro)
  const foamMat = new THREE.MeshBasicMaterial({ color: new THREE.Color('#fff6ec') });
  const foam = [];
  for (let i = 0; i < 2; i++) {
    const n = 160, pos = [];
    for (let j = 0; j < n; j++) {
      const x0 = -60 + 120 * j / n, x1 = -60 + 120 * (j + 1) / n;
      const w0 = 0.22 + 0.18 * hash(j, i, 3), w1 = 0.22 + 0.18 * hash(j + 1, i, 3);
      const z0 = 0.35 * Math.sin(x0 * 0.7 + i * 2), z1 = 0.35 * Math.sin(x1 * 0.7 + i * 2);
      pos.push(x0, 0, z0, x1, 0, z1, x1, 0, z1 + w1, x0, 0, z0, x1, 0, z1 + w1, x0, 0, z0 + w0);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
    const m = new THREE.Mesh(g, foamMat); m.material.side = THREE.DoubleSide; scene.add(m); foam.push(m);
  }

  // ---------------------------------------------------------------- ombrelloni, teli, oggetti
  const stripes = (ramp, v = 0.62, n = 16) => {
    const t = pixelTexture(16, (x) => (x >> 1) % 2 ? [ramp, v] : ['bianco', 0.95]);
    t.repeat.set(n / 8, 1); return surf({ map: t, side: THREE.DoubleSide });
  };
  const towelTex = (ramp, v, w = 2) => surf({ map: pixelTexture(16, (x) => (Math.floor(x / w) % 2) ? [ramp, v] : ['bianco', 0.95]) });
  const UMB = [stripes('pomodoro', 0.5), stripes('azzurro', 0.55), stripes('oro', 0.5), stripes('pomodoro', 0.5)];
  const pole = col('#f2e8dc'), pole2 = col('#8a6a50');
  const TOW = [towelTex('azzurro', 0.45), towelTex('pomodoro', 0.5), towelTex('teal', 0.55, 3), towelTex('limone', 0.6),
    towelTex('rosa', 0.55, 3), towelTex('mare', 0.6)];
  const alexTowel = towelTex('azzurro', 0.32, 3);                     // righe blu larghe: il telo di Alex
  const B = new Batch();
  function towel(x, z, mat, ry = 0, w = 0.95, l = 1.9) {
    const g = new THREE.BoxGeometry(w, 0.02, l);
    const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w * 2.2, uv.getY(i));
    g.rotateY(ry); put(g, mat, x, 0.012, z, false);
  }
  function umbrella(x, z, mat, tilt = 0) {
    B.add(placed(new THREE.CylinderGeometry(0.035, 0.035, 2.3, 5), x, 1.15, z), pole);
    const c = new THREE.ConeGeometry(1.05, 0.36, 16, 1, true); c.rotateX(tilt); put(c, mat, x, 2.38, z);
    B.add(placed(new THREE.SphereGeometry(0.07, 6, 4), x, 2.62, z), pole);
  }
  // griglia del lido: file parallele alla riva (x ogni 3,6 m), file in profondità (z ogni 3,4 m)
  const lidoZ = [SHORE + 4.2, SHORE + 7.6, SHORE + 11.0, SHORE + 14.4, SHORE + 17.8, SHORE + 21.2, SHORE + 24.6];
  let k = 0;
  for (const [r, z] of lidoZ.entries()) for (let c = -6; c <= 6; c++) {
    const x = c * 3.6 + (r % 2) * 1.8;
    if (Math.abs(x) < 3.0 && Math.abs(z) < 3.2) continue;            // il posto di Alex resta libero
    const h = hash(c + 20, r, 7);
    umbrella(x, z, UMB[Math.floor(h * UMB.length)], (hash(c, r, 9) - 0.5) * 0.12);
    for (const s of [-1, 1]) if (hash(c, r * 3 + s, 5) > 0.3) {
      const tx = x + s * (0.75 + 0.25 * hash(c, r, s + 4)), tz = z + 0.9 + 0.3 * hash(r, c, 2);
      towel(tx, tz, TOW[(k++ + Math.floor(hash(c, r, s) * 6)) % TOW.length], (hash(c, r, s + 8) - 0.5) * 0.25);
    }
    const g = hash(c, r, 21);                                         // qualche oggetto sparso, senza marchi
    if (g > 0.82) B.add(placed(new THREE.BoxGeometry(0.42, 0.26, 0.24), x + 0.4, 0.13, z - 0.6, { ry: g * 3 }), col(g > 0.9 ? '#d83424' : '#2a74a0'));
    else if (g > 0.7) B.add(placed(new THREE.SphereGeometry(0.17, 8, 6), x - 0.9, 0.17, z - 0.4), col(['#f4c63c', '#48a0c8', '#f05a34'][Math.floor(g * 100) % 3]));
    else if (g > 0.62) { const t = new THREE.TorusGeometry(0.32, 0.12, 6, 12); t.rotateX(Math.PI / 2); B.add(placed(t, x + 0.2, 0.12, z - 0.7), col('#f05a34')); }
    else if (g > 0.55) B.add(placed(new THREE.CylinderGeometry(0.11, 0.08, 0.2, 8), x - 0.5, 0.1, z - 0.8), col('#fde680'));
  }
  // il posto di Alex: telo nell'origine (testa verso il mare), ombrellone dietro la testa, borsa frigo a destra
  towel(0, 0, alexTowel, 0, 1.05, 2.1);
  umbrella(-1.5, -1.7, UMB[0], 0.05);
  B.add(placed(new THREE.BoxGeometry(0.42, 0.32, 0.3), 1.05, 0.16, 0.55, { ry: 0.2 }), col('#48a0c8'));
  B.add(placed(new THREE.BoxGeometry(0.44, 0.06, 0.32), 1.05, 0.34, 0.55, { ry: 0.2 }), col('#fff6ec'));
  B.build(scene);

  // ---------------------------------------------------------------- camera e animazioni (periodo P)
  const C = spec.cam || CAM;
  function update(t, tau) {
    if (spec.camFrames) { const S = spec.camFrames; aim(camera, S[Math.min(S.length - 1, Math.max(0, Math.round(t * 30)))]); }
    else aim(camera, C);
    const tt = ((tau % P) + P) % P;
    mare.set(tau); shallow.offset.set(tt / P, 0);
    foam.forEach((m, i) => {                                           // l'onda sale e si ritira
      const u = Math.sin(2 * Math.PI * (tt / P + i * 0.5));
      m.position.set(0, 0.012 + i * 0.002, SHORE - 0.2 + 0.55 * u);
    });
  }
  const anchors = { alex: new THREE.Vector3(0, 0.03, 0) };
  return { scene, camera, anchors, ownsLight: !!LT,
    post: { fogColor: [0.72, 0.87, 0.94], fogNear: 60, fogFar: 600, fogSteps: 4, fogMax: 0.4, sat: 1.1, ditherBias: 0.55 }, update };
}

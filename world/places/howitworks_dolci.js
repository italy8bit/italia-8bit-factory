// MODULO "HOW IT WORKS" DEI DOLCI (PROVA, 10/12/2026) e studio di pandoro e panettone.
// Fondale scuro blu notte (V3), piedistallo che può ruotare, luce chiave dall'alto a sinistra, controluce azzurro.
// Nessuna scritta nella scena: titoli ed etichette sono il livello grafico.
// spec.items = [{what: 'pandoro'|'panettone'|'piatto'|'bustina', x, z, rot (gradi), clear 0..1, sugar 0..1,
//               open 0..1 (fetta o spicchio fuori), scale}]
// spec.cam = {eye, target, mm}; spec.pedestal = true|false; spec.sugarFall = 0..1 (zucchero che cade); spec.bg = colore
import * as THREE from '../vendor/three/three.module.js';
import { aim } from '../lib/landscape.js';
import { hash } from '../lib/pixel.js';
import * as D from '../lib/dolci.js';

export async function create(spec, { W, H }) {
  const T = D.textures();
  const K = spec.k || 1;                     // scala del mondo: k = 6 -> dolci "monumento" accanto ad Alex (2,5D in metri)
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(spec.bg || '#141c38');
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.01, 50);
  scene.add(camera);
  // fondo: cilindro grande blu notte (il cielo "chiave" non deve vedersi in questo modulo)
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(4 * Math.max(K, 1.5), 4 * Math.max(K, 1.5), 8 * Math.max(K, 1.5), 48, 1, true), new THREE.MeshBasicMaterial({ color: new THREE.Color(spec.bg || '#141c38'), side: THREE.BackSide }));
  wall.position.y = 2 * Math.max(K, 1.5); scene.add(wall);
  scene.add(new THREE.HemisphereLight(0xdce6ff, 0x30304a, 1.1));
  const key = new THREE.DirectionalLight(0xfff0d8, 2.4); key.position.set(-1.2 * K, 2.2 * K, 1.4 * K);
  key.castShadow = true; key.shadow.mapSize.set(1024, 1024);
  Object.assign(key.shadow.camera, { left: -0.6 * K, right: 0.6 * K, top: 0.6 * K, bottom: -0.6 * K, near: 0.1, far: 6 * K });
  scene.add(key);
  const back = new THREE.DirectionalLight(0x9fd8ff, 1.3); back.position.set(1.0, 0.8, -1.5); scene.add(back);

  // fondale: pavimento scuro che sfuma nel fondo (piano grande) + grana fissa a puntini
  const floor = new THREE.Mesh(new THREE.CircleGeometry(3 * Math.max(K, 1.5), 48), new THREE.MeshLambertMaterial({ color: new THREE.Color(spec.bg || '#141c38').multiplyScalar(1.25) }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const dots = new THREE.Group(); dots.scale.setScalar(K); scene.add(dots);
  for (let i = 0; i < 60; i++) {                                         // "stelline" fisse nel fondo: profondità senza scritte
    const s = new THREE.Mesh(new THREE.PlaneGeometry(0.012, 0.012), new THREE.MeshBasicMaterial({ color: new THREE.Color(i % 3 ? '#2c3a6a' : '#3e5288') }));
    s.position.set((hash(i, 1, 5) - 0.5) * 4, 0.3 + hash(i, 2, 5) * 2.2, -2.2); s.scale.setScalar(1); dots.add(s);
  }
  const groups = [], handles = [];
  const items = spec.items || [{ what: 'pandoro' }];
  for (const it of items) {
    const g = new THREE.Group(); g.position.set((it.x || 0) * K, 0, (it.z || 0) * K); g.scale.setScalar(K); scene.add(g);
    let y0 = 0;
    if (spec.pedestal !== false && (it.what === 'pandoro' || it.what === 'panettone')) {
      const ped = new THREE.Group(); g.add(ped);
      const pm = new THREE.MeshLambertMaterial({ color: new THREE.Color('#26305a') }), pt = new THREE.MeshLambertMaterial({ color: new THREE.Color('#3a4a86') });
      const a = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.17, 0.05, 48), pm); a.position.y = 0.025; a.receiveShadow = true; ped.add(a);
      const b = new THREE.Mesh(new THREE.CylinderGeometry(0.165, 0.165, 0.006, 48), pt); b.position.y = 0.053; b.receiveShadow = true; ped.add(b);
      const ring = new THREE.Mesh(new THREE.TorusGeometry(0.168, 0.003, 4, 64), new THREE.MeshBasicMaterial({ color: new THREE.Color(D.GUIDA) }));
      ring.rotation.x = Math.PI / 2; ring.position.y = 0.056; ped.add(ring);
      y0 = 0.056;
    }
    const s = new THREE.Group(); s.position.y = y0; s.rotation.y = (it.rot || 0) * Math.PI / 180; s.scale.setScalar(it.scale || 1); g.add(s);
    const open = it.open || 0;
    const h = { g, s, clear: [], sugar: [], open: () => {} };           // maniglie per l'animazione (spec.itemFrames)
    handles.push(h);
    if (it.what === 'pandoro') {
      const hs = 0.42, dt = 0.12;                                       // fetta orizzontale a metà altezza
      if (open > 0 || it.anim) {
        const lo = D.pandoro(T, { h0: 0, h1: hs }), mid = D.pandoro(T, { h0: hs, h1: hs + dt, clear: false }), hi = D.pandoro(T, { h0: hs + dt, h1: D.PD_TOP });
        for (const p of [lo, hi]) { p.userData.setClear(it.clear || 0); s.add(p); h.clear.push(p); }
        h.open = (o) => { mid.position.x = 0.15 * o; mid.position.y = 0.02 * Math.sin(Math.PI * o); };
        h.open(open); s.add(mid);
        if (lo.userData.setSugar) h.sugar.push(lo, hi), lo.userData.setSugar(it.sugar || 0), hi.userData.setSugar(it.sugar || 0);
      } else {
        const p = D.pandoro(T); p.userData.setClear(it.clear || 0); p.userData.setSugar(it.sugar || 0); s.add(p); h.clear.push(p); h.sugar.push(p);
      }
    }
    if (it.what === 'panettone') {
      const len = Math.PI / 4, mid0 = 0;                                 // spicchio di 45 gradi a destra: un taglio guarda la camera
      if (open > 0 || it.anim) {
        const body = D.panettone(T, { phi0: mid0 + len, len: Math.PI * 2 - len }), w = D.panettone(T, { phi0: mid0, len, clear: false, inclusions: false });
        body.userData.setClear(it.clear || 0); s.add(body); h.clear.push(body);
        h.open = (o) => w.position.set(0.06 * o, 0.015 * Math.sin(Math.PI * o), 0.11 * o);
        h.open(open); s.add(w);
      } else {
        const p = D.panettone(T); p.userData.setClear(it.clear || 0); s.add(p); h.clear.push(p);
      }
    }
    if (it.what === 'spicchio') {                                        // spicchio da solo, un taglio verso la camera
      const w = D.panettone(T, { phi0: 0, len: Math.PI / 4, clear: false, inclusions: false }); w.position.x = -0.05; s.add(w);
    }
    if (it.what === 'piatto') {
      s.add(D.piatto(T, 0.14));
      const len = Math.PI * 2 / 9, w = D.panettone(T, { phi0: 0, len, clear: false, inclusions: false });
      const lay = new THREE.Group(); lay.add(w); w.rotation.x = Math.PI / 2;          // sdraiata su una faccia del taglio
      lay.position.set(-0.075, 0.012, -0.035); lay.rotation.y = 0.35; s.add(lay);
      const c = D.canditi(T, 16, 0.016); c.position.set(0.085, 0.01, 0.05); s.add(c);
    }
    if (it.what === 'bustina') { const b = D.bustina(T); b.position.y = 0.04; b.rotation.z = it.tilt || 0; s.add(b); }
    groups.push(s);
  }
  // campioni delle texture (per il foglio studio): quadrati senza luce, colori veri, in fila davanti alla camera
  (spec.swatches || []).forEach((n, i) => {
    const q = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.2), new THREE.MeshBasicMaterial({ map: T[n] }));
    q.position.set((i - (spec.swatches.length - 1) / 2) * 0.24, 1.2, 0); scene.add(q);
  });
  const fall = D.zuccheroCade(T, { r: 0.1, top: 0.45, bottom: 0.06, period: 2 }); fall.scale.setScalar(K); scene.add(fall);

  const cam = spec.cam || { eye: [0, 0.32, 0.9], target: [0, 0.12, 0], mm: 50 };
  const anchors = {};
  function update(t, tau) {
    aim(camera, cam);
    fall.userData.update(tau, spec.sugarFall || 0);
    // ANIMAZIONE dal video: spec.itemFrames[fotogramma][i] = {rot, clear, open, sugar, show, x}, fotogramma = floor(t)
    if (spec.itemFrames && spec.itemFrames.length) {
      const F = spec.itemFrames[Math.min(spec.itemFrames.length - 1, Math.max(0, Math.floor(t)))] || [];
      handles.forEach((h, i) => {
        const p = F[i]; if (!p) return;
        if (p.rot !== undefined) h.s.rotation.y = p.rot * Math.PI / 180;
        if (p.clear !== undefined) h.clear.forEach(o => o.userData.setClear(p.clear));
        if (p.sugar !== undefined) h.sugar.forEach(o => o.userData.setSugar && o.userData.setSugar(p.sugar));
        if (p.open !== undefined) h.open(p.open);
        if (p.show !== undefined) h.g.visible = !!p.show;
        if (p.x !== undefined) h.g.position.x = p.x * K;
      });
      if (spec.sugarFallFrames) fall.userData.update(tau, spec.sugarFallFrames[Math.min(spec.sugarFallFrames.length - 1, Math.max(0, Math.floor(t)))]);
    }
  }
  return { scene, camera, anchors, update, ownsLight: true, post: { fogMax: 0.0 } };
}

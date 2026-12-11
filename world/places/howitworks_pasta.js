// MODULO "HOW IT WORKS" DELLA PASTA (PROVA, 11/12/2026), video "5 pastas, 5 pairings".
// Stesso mondo blu del modulo dei dolci (world/places/howitworks_dolci.js, video pandoro vs panettone, ramo upbeat-cerf):
// fondale blu notte, pavimento che sfuma, stelline fisse, piedistallo con anello azzurro, luce chiave alto-sinistra,
// controluce azzurro. Nessuna scritta nella scena: titoli ed etichette sono il livello grafico.
// spec.items = [{what: 'penne'|'farfalle'|'spaghetti'|'conchiglie'|'fusilli'|'piatto:<pasta>'|'pomodoro'|'bottiglia'|
//                'brocca'|'pane'|'forchetta'|'cucchiaio'|'parmigiano', x, y, z, rot (gradi, asse verticale),
//                tilt [rx, rz] (gradi), clear 0..1, fade 0..1, inv, scale, show, layers {pasta, condimento, extra}}]
// spec.cam = {eye, target, mm}; spec.pedestal = true|false; spec.bg = colore
// Animazione: spec.itemFrames[fotogramma][i] = stessi campi (fotogramma = floor(t)), spec.camFrames[fotogramma] = cam
import * as THREE from '../vendor/three/three.module.js';
import { aim } from '../lib/landscape.js';
import { hash } from '../lib/pixel.js';
import * as P from '../lib/pasta.js';

export const CENTRO = 0.17;                   // altezza del centro della pasta che gira (sopra il piedistallo)
const ALZA = { penne: 0, farfalle: 0, spaghetti: 0, conchiglie: -0.03, fusilli: 0 };

export async function create(spec, { W, H }) {
  const T = P.textures();
  const bg = spec.bg || '#141c38';
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bg);
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.01, 50);
  scene.add(camera);
  // fondale (uguale ai dolci): cilindro blu notte, pavimento, stelline
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(6, 6, 12, 48, 1, true), new THREE.MeshBasicMaterial({ color: new THREE.Color(bg), side: THREE.BackSide }));
  wall.position.y = 3; scene.add(wall);
  scene.add(new THREE.HemisphereLight(0xdce6ff, 0x30304a, 1.1));
  const key = new THREE.DirectionalLight(0xfff0d8, 2.4); key.position.set(-1.2, 2.2, 1.4);
  key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0015; key.shadow.normalBias = 0.004;
  Object.assign(key.shadow.camera, { left: -0.6, right: 0.6, top: 0.6, bottom: -0.6, near: 0.1, far: 6 });
  scene.add(key);
  const back = new THREE.DirectionalLight(0x9fd8ff, 1.3); back.position.set(1.0, 0.8, -1.5); scene.add(back);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(4.5, 48), new THREE.MeshLambertMaterial({ color: new THREE.Color(bg).multiplyScalar(1.25) }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  for (let i = 0; i < 60; i++) {
    const s = new THREE.Mesh(new THREE.PlaneGeometry(0.012, 0.012), new THREE.MeshBasicMaterial({ color: new THREE.Color(i % 3 ? '#2c3a6a' : '#3e5288') }));
    s.position.set((hash(i, 1, 5) - 0.5) * 4, 0.3 + hash(i, 2, 5) * 2.2, -2.2); scene.add(s);
  }
  // piedistallo (uguale ai dolci, un po' più largo per i piatti)
  const ped = new THREE.Group(); scene.add(ped); ped.visible = spec.pedestal !== false;
  {
    const pm = new THREE.MeshLambertMaterial({ color: new THREE.Color('#26305a') }), pt = new THREE.MeshLambertMaterial({ color: new THREE.Color('#3a4a86') });
    const a = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.2, 0.05, 48), pm); a.position.y = 0.025; a.receiveShadow = true; ped.add(a);
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.195, 0.195, 0.006, 48), pt); b.position.y = 0.053; b.receiveShadow = true; ped.add(b);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.198, 0.003, 4, 64), new THREE.MeshBasicMaterial({ color: new THREE.Color(P.GUIDA) }));
    ring.rotation.x = Math.PI / 2; ring.position.y = 0.056; ped.add(ring);
  }
  const TOP = 0.056;
  const handles = [];
  for (const it of spec.items || [{ what: 'penne' }]) {
    const g = new THREE.Group(); scene.add(g);
    const s = new THREE.Group(); g.add(s);
    let obj, kind = 'pasta';
    if (P.PASTE[it.what]) { obj = P.PASTE[it.what](T, it.scale || 1); obj.position.y = CENTRO + (ALZA[it.what] || 0); }
    else if (it.what.startsWith('piatto:')) { obj = P.piattoFinito(T, it.what.slice(7)); obj.position.y = TOP + 0.002; obj.scale.setScalar(it.scale || 1); kind = 'piatto'; }
    else { obj = P.oggetto(T, it.what); obj.scale.setScalar(it.scale || 1); kind = 'oggetto'; }
    s.add(obj);
    const h = { g, s, obj, kind };
    h.set = (p) => {
      if (p.x !== undefined || p.y !== undefined || p.z !== undefined) g.position.set(p.x ?? g.position.x, p.y ?? g.position.y, p.z ?? g.position.z);
      if (p.rot !== undefined) s.rotation.y = p.rot * Math.PI / 180;
      if (p.tilt) { obj.rotation.x = p.tilt[0] * Math.PI / 180; obj.rotation.z = p.tilt[1] * Math.PI / 180; }
      if (p.clear !== undefined) setAll(obj, 'clear', p.clear);
      if (p.fade !== undefined) setAll(obj, 'fade', p.fade, p.inv);
      if (p.show !== undefined) g.visible = !!p.show;
      if (p.dark !== undefined) {                                  // sagoma scura (0 = colori veri)
        const fatti = new Set();                                   // materiali condivisi: una volta sola, colore originale sul materiale
        obj.traverse(o => { if (o.isMesh && o.material.color && !fatti.has(o.material)) {
          fatti.add(o.material);
          if (!o.material.userData.c0) o.material.userData.c0 = o.material.color.clone();
          o.material.color.copy(o.material.userData.c0).lerp(new THREE.Color('#0c1228'), p.dark); } });
      }
      if (p.layers && obj.userData.layers) for (const [k, v] of Object.entries(p.layers)) {
        const L = obj.userData.layers[k]; if (!L) continue;
        L.visible = v > 0.001; setAll(L, 'fade', Math.min(1, v));
      }
    };
    h.set(Object.assign({ x: 0, y: 0, z: 0 }, it));
    handles.push(h);
  }
  // clear e fade valgono per ogni pezzo che li sa fare (paste, piatti, sughi a puntini)
  function setAll(root, what, v, inv) {
    root.traverse(o => {
      if (what === 'clear' && o.userData.setClear) o.userData.setClear(v);
      if (what === 'fade' && o.userData.setFade) o.userData.setFade(v, !!inv);
      if (what === 'fade' && o.isMesh && o.material.userData && o.material.userData.op && !o.parent.userData.setFade) {
        o.material.userData.op.value = v; o.material.userData.inv.value = inv ? 1 : 0;
      }
    });
  }
  let cam = spec.cam || { eye: [0, 0.34, 1.12], target: [0, CENTRO - 0.035, 0], mm: 50 };
  function update(t) {
    const f = Math.floor(t);
    if (spec.camFrames && spec.camFrames.length) cam = spec.camFrames[Math.min(spec.camFrames.length - 1, Math.max(0, f))] || cam;
    aim(camera, cam);
    if (spec.itemFrames && spec.itemFrames.length) {
      const F = spec.itemFrames[Math.min(spec.itemFrames.length - 1, Math.max(0, f))] || [];
      handles.forEach((h, i) => { if (F[i]) h.set(F[i]); });
    }
  }
  return { scene, camera, anchors: {}, update, ownsLight: true, post: { fogMax: 0.0 } };
}

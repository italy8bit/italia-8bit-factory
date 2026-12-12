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
  const griglia = spec.look === 'griglia';   // PROVA 12/12 (2): cielo notturno della libreria + pavimento a griglia azzurra
  const pop = spec.look === 'pop' || griglia;
  if (pop) P.usaPop(griglia);
  const T = P.textures();
  const bg = spec.bg || (pop ? '#3a7ef0' : '#141c38');
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bg);
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.01, griglia ? 400 : 50);
  scene.add(camera);
  let uT = null;
  if (pop) {
    // LOOK POP (PROVA 12/12): fondale azzurro acceso con sfumatura (chiaro all'orizzonte), raggi di luce che girano
    // piano, bolle di luce (bokeh) che salgono, una grana larga a nuvole. Tutto periodico su 20 s (loop di 60 s).
    uT = { value: 0 };
    const sm = new THREE.ShaderMaterial({
      side: THREE.BackSide, uniforms: { uT },
      vertexShader: 'varying vec3 vP; void main(){ vP = (modelMatrix * vec4(position, 1.0)).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `varying vec3 vP; uniform float uT;
        float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
        float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
          return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
        void main(){
          float az = atan(vP.z, vP.x), y = vP.y;
          vec3 hor = vec3(0.46, 0.80, 1.00), mid = vec3(0.20, 0.54, 0.98), top = vec3(0.10, 0.30, 0.84);
          vec3 c = mix(hor, mid, smoothstep(-0.1, 1.0, y));
          c = mix(c, top, smoothstep(1.0, 3.2, y));
          float ph = 6.2831853 * uT / 20.0;
          float ray = pow(0.5 + 0.5 * sin(az * 9.0 + ph * 3.0), 8.0) * smoothstep(0.0, 0.8, y) * (1.0 - smoothstep(1.8, 3.5, y));
          c += vec3(0.22, 0.20, 0.10) * ray;
          float cl = n(vec2(az * 4.0 + ph, y * 2.0)) * n(vec2(az * 9.0 - ph * 2.0, y * 4.0 + 3.0));
          c += vec3(0.08, 0.09, 0.12) * (cl - 0.25);
          vec2 q = vec2(az * 3.0 * 2.0, (y - uT / 10.0) * 2.0);
          vec2 cell = floor(q), fq = fract(q) - 0.5;
          float r = h(cell + 7.0);
          if (r > 0.4) { vec2 o = vec2(h(cell) - 0.5, h(cell + 3.0) - 0.5) * 0.5;
            float d = length(fq - o), rad = 0.08 + 0.14 * h(cell + 5.0);
            c += vec3(0.34, 0.38, 0.30) * (1.0 - smoothstep(rad * 0.6, rad, d)) * smoothstep(0.0, 0.5, y); }
          gl_FragColor = vec4(c, 1.0);
        }` });
    if (!griglia) {                            // con la griglia niente parete: dietro c'è il cielo notturno della libreria
      const wall = new THREE.Mesh(new THREE.CylinderGeometry(3, 3, 12, 96, 1, true), sm);
      wall.position.y = 3; scene.add(wall);
    }
    scene.add(new THREE.HemisphereLight(0xf2f6ff, griglia ? 0x4a64b8 : 0x6a86d8, griglia ? 1.3 : 1.7));   // griglia: piatti +10% di contrasto
  } else {
    const wall = new THREE.Mesh(new THREE.CylinderGeometry(6, 6, 12, 48, 1, true), new THREE.MeshBasicMaterial({ color: new THREE.Color(bg), side: THREE.BackSide }));
    wall.position.y = 3; scene.add(wall);
    scene.add(new THREE.HemisphereLight(0xdce6ff, 0x30304a, 1.1));
  }
  const key = new THREE.DirectionalLight(0xfff0d8, pop ? 2.0 : 2.4); key.position.set(-1.2, 2.2, 1.4);
  key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0015; key.shadow.normalBias = 0.004;
  Object.assign(key.shadow.camera, { left: -0.6, right: 0.6, top: 0.6, bottom: -0.6, near: 0.1, far: 6 });
  scene.add(key);
  const back = new THREE.DirectionalLight(0x9fd8ff, 1.3); back.position.set(1.0, 0.8, -1.5); scene.add(back);
  if (pop) { const fill = new THREE.DirectionalLight(0xfff6e0, griglia ? 0.55 : 0.8); fill.position.set(0.6, 1.0, 2.0); scene.add(fill); }
  const floor = new THREE.Mesh(new THREE.CircleGeometry(griglia ? 200 : pop ? 2.9 : 4.5, griglia ? 128 : 64), new THREE.MeshLambertMaterial({ color: new THREE.Color(griglia ? '#0e1c44' : pop ? '#3f78e0' : bg).multiplyScalar(pop ? 1.0 : 1.25) }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  if (griglia) {
    // PAVIMENTO A GRIGLIA (reference reference/pasta/pavimento_griglia.jpg, toni azzurri): linee azzurre luminose ogni
    // 20 cm, quadrati blu notte "di vetro" (trasparenza parziale: sotto si vedono stelline fisse e un riflesso azzurro
    // che sfuma con la distanza). Linee lontane sfumate per non fare moiré (pixel stabili). Riceve le ombre.
    floor.material.onBeforeCompile = (sh) => {
      sh.vertexShader = 'varying vec3 vGW;\n' + sh.vertexShader.replace('#include <begin_vertex>',
        '#include <begin_vertex>\n vGW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      sh.fragmentShader = 'varying vec3 vGW;\nfloat gh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }\n' +
        sh.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        { vec2 q = vGW.xz / 0.2; vec2 fw = fwidth(q);
          vec2 g = abs(fract(q - 0.5) - 0.5) / max(fw, 1e-4);
          float line = 1.0 - min(min(g.x, g.y) / 1.2, 1.0);
          float far = 1.0 - smoothstep(0.12, 0.3, max(fw.x, fw.y));
          float d = length(vGW.xz);
          vec2 sc = floor(vGW.xz / 0.05);
          float star = step(0.97, gh(sc)) * step(length(fract(vGW.xz / 0.05) - 0.5), 0.1) * (1.0 - smoothstep(0.1, 0.3, max(fw.x, fw.y) * 4.0));
          vec3 glass = mix(vec3(0.06, 0.15, 0.36), vec3(0.04, 0.09, 0.22), smoothstep(0.2, 2.5, d));
          glass = mix(glass, vec3(0.07, 0.10, 0.22), smoothstep(2.5, 14.0, d));   // lontano sfuma nel blu del fondo del cielo
          diffuseColor.rgb = glass + vec3(0.35, 0.55, 0.8) * star * 0.6;
          totalEmissiveRadiance += vec3(0.30, 0.78, 1.0) * line * far * (1.0 - 0.6 * smoothstep(1.0, 6.0, d))
                                 + vec3(0.03, 0.08, 0.16) * far * (1.0 - smoothstep(0.0, 1.5, d))
                                 + vec3(0.06, 0.09, 0.18) * smoothstep(2.5, 20.0, d); }   // lontano: luce propria, si unisce al cielo`);
    };
  }
  if (pop) {                                   // pozza di luce sotto il piedistallo (più tenue sulla griglia)
    const cv = document.createElement('canvas'); cv.width = cv.height = 128;
    const g = cv.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    const ka = griglia ? 0.55 : 1.0;
    gr.addColorStop(0, `rgba(210,240,255,${0.32 * ka})`); gr.addColorStop(0.5, `rgba(160,215,255,${0.12 * ka})`); gr.addColorStop(1, 'rgba(160,215,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    const tx = new THREE.CanvasTexture(cv);
    const pool = new THREE.Mesh(new THREE.CircleGeometry(1.1, 64), new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    pool.rotation.x = -Math.PI / 2; pool.position.y = 0.001; scene.add(pool);
  } else for (let i = 0; i < 60; i++) {
    const s = new THREE.Mesh(new THREE.PlaneGeometry(0.012, 0.012), new THREE.MeshBasicMaterial({ color: new THREE.Color(i % 3 ? '#2c3a6a' : '#3e5288') }));
    s.position.set((hash(i, 1, 5) - 0.5) * 4, 0.3 + hash(i, 2, 5) * 2.2, -2.2); scene.add(s);
  }
  // piedistallo (uguale ai dolci, un po' più largo per i piatti)
  const ped = new THREE.Group(); scene.add(ped); ped.visible = spec.pedestal !== false;
  {
    const pm = new THREE.MeshLambertMaterial({ color: new THREE.Color(pop ? '#3c6cd8' : '#26305a') }), pt = new THREE.MeshLambertMaterial({ color: new THREE.Color(pop ? '#6a9cf4' : '#3a4a86') });
    const a = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.2, 0.05, 48), pm); a.position.y = 0.025; a.receiveShadow = true; ped.add(a);
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.195, 0.195, 0.006, 48), pt); b.position.y = 0.053; b.receiveShadow = true; ped.add(b);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.198, 0.003, 4, 64), new THREE.MeshBasicMaterial({ color: new THREE.Color(pop ? '#fff4cc' : P.GUIDA) }));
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
  function update(t, tau) {
    if (uT) uT.value = tau === undefined ? t : tau;
    const f = Math.floor(t);
    if (spec.camFrames && spec.camFrames.length) cam = spec.camFrames[Math.min(spec.camFrames.length - 1, Math.max(0, f))] || cam;
    aim(camera, cam);
    if (spec.itemFrames && spec.itemFrames.length) {
      const F = spec.itemFrames[Math.min(spec.itemFrames.length - 1, Math.max(0, f))] || [];
      handles.forEach((h, i) => { if (F[i]) h.set(F[i]); });
    }
  }
  // griglia: niente AO in spazio schermo (sul pavimento lontano, radente, faceva una fascia scura sotto l'orizzonte)
  return { scene, camera, anchors: {}, update, ownsLight: true, post: griglia ? { fogMax: 0.0, aoStrength: 0.0 } : { fogMax: 0.0 } };
}

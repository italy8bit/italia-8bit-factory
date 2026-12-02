// HOW IT WORKS (stile v2): la moka 3D low poly al centro, su fondo blueprint (colore chiave, lo mette il montaggio).
// Regola delle scene "come funziona": 1) soggetto solido al centro; 2) si scompone e diventa traslucido (si vedono
// tutti i pezzi); 3) si richiude e mostra il funzionamento (liquidi che si muovono); 4) torna solido e alla posizione
// di partenza (primo e ultimo fotogramma uguali). Tempi in spec.timeline (secondi), unità = cm.
import * as THREE from '../vendor/three/three.module.js';

const sm = (a, b, t) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };

export async function create(spec, { W, H }) {
  // tempi (s): entrata solida, DISSOLVENZA a traslucido (1 s), apertura a strati sfalsati, PAUSA ferma (hold),
  // ricomposizione, funzionamento, DISSOLVENZA di ritorno a solido, ritorno alla posizione di partenza
  const T = Object.assign({ xray: [0.8, 1.8, 6.4, 7.4], apart: [1.6, 2.4, 3.9, 4.5], stagger: 0.15, flame: [4.5, 4.8, 6.8, 7.2],
    tube: [4.7, 5.2], wet: [5.1, 5.4], col: [5.3, 5.8], pool: [5.7, 6.6], drain: [4.7, 6.6], spin: [0.5, 2.4, 3.9, 7.8] }, spec.timeline || {});
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, W / H, 1, 400);
  camera.position.set(0, 17, 72); camera.lookAt(0, 9.6, 0); scene.add(camera);
  // luce da studio: chiave calda in alto a sinistra, riempimento freddo, controluce azzurro (filo di luce)
  scene.add(new THREE.HemisphereLight(0xe8f0ff, 0x5a6080, 1.35));
  const key = new THREE.DirectionalLight(0xfff2e0, 2.2); key.position.set(-20, 30, 25); scene.add(key);
  const back = new THREE.DirectionalLight(0x9fd8ff, 1.2); back.position.set(15, 10, -25); scene.add(back);

  const lam = (hex, o = {}) => new THREE.MeshLambertMaterial({ color: new THREE.Color(hex), ...o });
  const shells = [], edges = [];
  // guscio: si può rendere traslucido (opacità) e mostra i suoi spigoli in azzurro quando è "a raggi X"
  const shell = (geo, hex, parent) => {
    const m = new THREE.Mesh(geo, ditherMat(hex));                    // dissolvenza a puntini Bayer fissi sullo schermo
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 20), new THREE.LineBasicMaterial({ color: new THREE.Color('#b8deef'), transparent: true, opacity: 0 }));
    m.add(e); parent.add(m); shells.push(m); edges.push(e); return m;
  };
  // DISSOLVENZA 8-bit: il guscio scarta i pixel con la matrice Bayer 4x4 fissa sullo schermo (come tutto il dithering
  // del progetto): opacità 1 = pieno, 0,18 = traslucido a puntini. Nessun formicolio quando la moka ruota.
  function ditherMat(hex) {
    const m = lam(hex);
    m.userData.op = { value: 1 };
    m.onBeforeCompile = (sh) => {
      sh.uniforms.uOp = m.userData.op;
      sh.fragmentShader = 'uniform float uOp;\n' + sh.fragmentShader.replace('#include <dithering_fragment>', `#include <dithering_fragment>
        { int bx = int(mod(gl_FragCoord.x, 4.0)), by = int(mod(gl_FragCoord.y, 4.0));
          int bm[16] = int[16](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
          if ((float(bm[by * 4 + bx]) + 0.5) / 16.0 > uOp) discard; }`);
    };
    return m;
  }
  const solid = (geo, hex, parent) => { const m = new THREE.Mesh(geo, lam(hex)); parent.add(m); return m; };
  const frustum = (r0, r1, h, seg = 8) => { const g = new THREE.CylinderGeometry(r1, r0, h, seg); g.rotateY(Math.PI / 8); return g; };
  const at = (g, y) => { g.translate(0, y, 0); return g; };

  const STEEL = '#aba1ac', STEEL_D = '#817788', BAKE = '#3e171e';
  const moka = new THREE.Group(); scene.add(moka);
  // fornello (fisso, non ruota)
  const stove = new THREE.Group(); scene.add(stove);
  solid(at(new THREE.CylinderGeometry(7.5, 7.8, 0.6, 24), -0.9), '#202755', stove);
  solid(at(new THREE.CylinderGeometry(2.4, 2.6, 0.7, 16), -0.3), '#564a68', stove);
  for (let i = 0; i < 4; i++) { const b = solid(at(new THREE.BoxGeometry(0.4, 0.5, 6), -0.15), '#202755', stove); b.rotation.y = i * Math.PI / 2 + Math.PI / 4; b.position.set(Math.sin(b.rotation.y) * 3.6, 0, Math.cos(b.rotation.y) * 3.6); }
  const flames = [];
  for (let i = 0; i < 12; i++) {
    const f = new THREE.Mesh(new THREE.ConeGeometry(0.28, 1.2, 4), new THREE.MeshBasicMaterial({ color: new THREE.Color(i % 2 ? '#4994c6' : '#7bbbdc') }));
    const a = i / 12 * Math.PI * 2; f.position.set(Math.cos(a) * 2.6, 0.2, Math.sin(a) * 2.6); f.rotation.z = -Math.cos(a) * 0.5; f.rotation.x = Math.sin(a) * 0.5;
    stove.add(f); flames.push(f);
  }
  // caldaia: tronco ottagonale + collo filettato + valvola
  const boiler = new THREE.Group(); moka.add(boiler);
  shell(at(frustum(4.6, 3.85, 5.6), 2.8 + 0.2), STEEL, boiler);
  shell(at(new THREE.CylinderGeometry(3.5, 3.5, 1.2, 24), 6.4), STEEL_D, boiler);
  const valve = solid(new THREE.CylinderGeometry(0.45, 0.45, 0.6, 8), '#dca024', boiler); valve.rotation.z = Math.PI / 2; valve.position.set(4.35, 3.6, 0);
  // acqua nella caldaia (sale e scende) e bolle / vapore
  const water = solid(frustum(4.35, 4.35 - 0.7, 1), '#419c95', boiler); water.material.transparent = true; water.material.opacity = 0.9;
  const bubbles = [];
  for (let i = 0; i < 14; i++) { const b = solid(new THREE.IcosahedronGeometry(0.22, 0), '#b8deef', boiler); bubbles.push(b); }
  const steam = [];
  for (let i = 0; i < 10; i++) { const s = solid(new THREE.IcosahedronGeometry(0.16, 0), '#fff6ec', boiler); steam.push(s); }
  // imbuto-filtro: cestello, cono, tubo, caffè macinato, acqua nel tubo
  const funnel = new THREE.Group(); moka.add(funnel);
  shell(at(new THREE.CylinderGeometry(3.1, 2.6, 1.8, 24, 1, true), 5.9), STEEL, funnel);
  shell(at(new THREE.CylinderGeometry(3.3, 3.3, 0.15, 24), 6.85), STEEL, funnel);
  shell(at(new THREE.CylinderGeometry(0.42, 0.42, 4.7, 10), 2.65), STEEL, funnel);
  const grounds = solid(at(new THREE.CylinderGeometry(3.0, 2.55, 1.7, 24), 5.9), '#76504c', funnel);
  const tubeW = solid(new THREE.CylinderGeometry(0.33, 0.33, 1, 8), '#76c1ae', funnel);
  // parte alta: gonna, corpo ottagonale, fondo, camino, piastrina e guarnizione, coperchio, manico, beccuccio
  const upper = new THREE.Group(); moka.add(upper);
  shell(at(new THREE.CylinderGeometry(3.7, 3.7, 1.6, 24), 6.4), STEEL_D, upper);
  shell(at(frustum(3.85, 4.6, 6.4), 10.4), STEEL, upper);
  solid(at(new THREE.CylinderGeometry(3.0, 3.0, 0.12, 24), 6.98), '#d1c9cb', upper);                 // piastrina filtro
  solid(at(new THREE.TorusGeometry(3.3, 0.18, 6, 24).rotateX(Math.PI / 2), 6.98), '#833d26', upper);  // guarnizione
  shell(at(new THREE.CylinderGeometry(3.6, 3.6, 0.25, 24), 7.45), STEEL_D, upper);                     // fondo della camera
  shell(at(new THREE.CylinderGeometry(0.5, 0.5, 4.8, 10), 9.9), STEEL, upper);                         // camino
  const pool = solid(frustum(3.75, 4.0, 1), '#4b2c0f', upper);
  const colW = solid(new THREE.CylinderGeometry(0.38, 0.38, 1, 8), '#76504c', upper);
  const drops = [];
  for (let i = 0; i < 10; i++) drops.push(solid(new THREE.IcosahedronGeometry(0.2, 0), '#a17363', upper));
  const lid = new THREE.Group(); upper.add(lid);
  shell(at(frustum(4.6, 3.8, 1.0), 14.1), STEEL, lid);
  solid(at(new THREE.CylinderGeometry(0.8, 0.9, 0.6, 10), 14.9), BAKE, lid);
  solid(at(new THREE.SphereGeometry(0.75, 10, 6), 15.4), BAKE, lid);
  const handle = solid(new THREE.BoxGeometry(1.0, 6.0, 1.3), BAKE, upper); handle.position.set(-5.9, 10.0, 0); handle.rotation.z = -0.22;
  solid(new THREE.BoxGeometry(1.6, 0.6, 1.0), STEEL_D, upper).position.set(-4.9, 12.6, 0);
  const spout = shell(new THREE.ConeGeometry(0.9, 2.0, 4), STEEL, upper); spout.rotation.z = -Math.PI / 2 - 0.5; spout.position.set(5.0, 13.2, 0);

  const anchors = {
    moka: new THREE.Object3D(), boiler: new THREE.Object3D(), filter: new THREE.Object3D(), upper: new THREE.Object3D(),
    water: new THREE.Object3D(), steam: new THREE.Object3D(), coffee: new THREE.Object3D(), valve: new THREE.Object3D(),
  };
  anchors.moka.position.set(0, 16, 0); moka.add(anchors.moka);
  anchors.boiler.position.set(3.9, 2.0, 1.5); boiler.add(anchors.boiler);
  anchors.filter.position.set(2.9, 6.2, 0.8); funnel.add(anchors.filter);
  anchors.upper.position.set(4.2, 11.5, 1.2); upper.add(anchors.upper);
  anchors.water.position.set(-2.5, 1.5, 2.0); boiler.add(anchors.water);
  anchors.steam.position.set(2.0, 4.6, 1.0); boiler.add(anchors.steam);
  anchors.coffee.position.set(1.5, 9.0, 1.5); upper.add(anchors.coffee);
  anchors.valve.position.set(4.6, 3.6, 0); boiler.add(anchors.valve);

  function update(t, tau) {
    const tt = tau;
    const xr = sm(T.xray[0], T.xray[1], tt) - sm(T.xray[2], T.xray[3], tt);                 // 0 solido -> 1 raggi X
    const ap = sm(T.apart[0], T.apart[1], tt) - sm(T.apart[2], T.apart[3], tt);             // scomposizione
    const S = T.stagger, apL = (k) => sm(T.apart[0] + k * S, T.apart[1] + k * S, tt) - sm(T.apart[2] + (2 - k) * S, T.apart[3] + (2 - k) * S, tt);
    const fl = sm(T.flame[0], T.flame[1], tt) - sm(T.flame[2], T.flame[3], tt);
    moka.rotation.y = 0.35 + 0.8 * (sm(T.spin[0], T.spin[1], tt) - sm(T.spin[2], T.spin[3], tt));
    // strati: prima il filtro, poi la parte alta, poi il coperchio (e al contrario quando si richiude)
    funnel.position.y = 1.9 * apL(0); upper.position.y = 3.9 * apL(1); lid.position.y = 1.2 * apL(2);
    for (const m of shells) m.material.userData.op.value = 1 - 0.82 * xr;
    for (const e of edges) e.material.opacity = 0.9 * sm(0.35, 1, xr);
    // liquidi
    const lvl = 4.2 - 2.6 * sm(T.drain[0], T.drain[1], tt);
    water.scale.y = lvl; water.position.y = 0.25 + lvl / 2;
    const tf = sm(T.tube[0], T.tube[1], tt) * (1 - sm(T.flame[2], T.flame[3] + 0.4, tt) * 0);
    const tb = 0.3, tTop = 5.0, base = Math.min(Math.max(lvl + 0.25, tb), tTop), top = base + (tTop - base) * tf;
    tubeW.scale.y = Math.max(0.001, top - tb); tubeW.position.y = tb + (top - tb) / 2;
    grounds.material.color.set(sm(T.wet[0], T.wet[1], tt) > 0.5 ? '#3e171e' : '#76504c');
    const c = sm(T.col[0], T.col[1], tt), cTop = 7.4 + (12.2 - 7.4) * c;
    colW.visible = c > 0.01; colW.scale.y = Math.max(0.001, cTop - 7.4); colW.position.y = 7.4 + (cTop - 7.4) / 2;
    const pl = 2.8 * sm(T.pool[0], T.pool[1], tt);
    pool.visible = pl > 0.05; pool.scale.y = Math.max(0.001, pl); pool.position.y = 7.6 + pl / 2;
    const fountain = tt > T.pool[0] && tt < T.pool[1] + 0.2;
    drops.forEach((d, i) => {
      const u = ((tt * 2.2 + i / drops.length) % 1), a = i * 2.39;
      d.visible = fountain; d.position.set(Math.cos(a) * 2.2 * u, 12.3 + 1.6 * Math.sin(Math.PI * Math.min(1, u * 1.1)) - 3 * u * u, Math.sin(a) * 2.2 * u);
    });
    bubbles.forEach((b, i) => {
      const u = ((tt * 0.9 + i / bubbles.length) % 1), a = i * 2.39, r = 0.8 + 2.6 * ((i * 0.37) % 1);
      b.visible = fl > 0.5 && u * lvl < lvl - 0.2; b.position.set(Math.cos(a) * r, 0.5 + u * lvl, Math.sin(a) * r);
    });
    steam.forEach((s, i) => {
      const u = ((tt * 0.7 + i / steam.length) % 1), a = i * 1.7;
      s.visible = fl > 0.5 && xr > 0.5; s.position.set(Math.cos(a) * 2.4, lvl + 0.6 + u * (5.4 - lvl), Math.sin(a) * 2.4);
    });
    flames.forEach((f, i) => { f.visible = fl > 0.02; f.scale.setScalar(0.2 + 0.8 * fl * (0.85 + 0.15 * Math.sin(tt * 25 + i))); });
  }
  return { scene, camera, anchors, ownsLight: true, post: { fogMax: 0.0, outline: 1.0 }, update };
}

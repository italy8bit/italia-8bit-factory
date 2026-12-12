// PIAZZETTA DI PROVA della libreria: tutto low poly 3D, rivestito con i materiali di assets/ (engine/library.py).
// Fontana ottagonale (travertino, bordo di marmo, acqua "fontana" animata), palazzi in intonaco ocra/rosa/giallo/bianco,
// mattoni, pietra a vista, zoccoli di travertino, selciato di sampietrini, lastricato attorno alla fontana,
// dehors in cotto con tavolini in maiolica, portone in parquet, parapetto in tufo sul mare ("mare" animato).
// Cielo e nuvole NON sono qui: li mette il montaggio dalla libreria (world3d.sky, colore chiave).
// Camera: arco avanti e indietro attorno alla fontana, loop esatto di P secondi.
import * as THREE from '../vendor/three/three.module.js';
import { toon, pixelTexture } from '../lib/pixel.js';
import { color } from '../lib/kit.js';
import { matTex, waterTex } from '../lib/library.js';
import { particles } from '../lib/particles.js';

const TILE = 1.2;                                   // metri coperti da un quadrotto 32x32 (circa 1 texel = 1 pixel a 10 m)

// UV "a scatola" in metri: ogni faccia prende le due coordinate del mondo perpendicolari alla sua normale,
// così la grana ha la stessa densità su tutte le superfici e i pezzi vicini si raccordano.
function worldUV(geo) {
  geo = geo.index ? geo.toNonIndexed() : geo;
  geo.computeVertexNormals();
  const p = geo.attributes.position, n = geo.attributes.normal, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
    let u, v;
    if (ay >= ax && ay >= az) { u = p.getX(i); v = p.getZ(i); }
    else if (ax >= az) { u = p.getZ(i); v = p.getY(i); }
    else { u = p.getX(i); v = p.getY(i); }
    uv[i * 2] = u / TILE; uv[i * 2 + 1] = v / TILE;
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return geo;
}

export async function create(spec, { W, H }) {
  const P = spec.loop_period || 5;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(58, W / H, 0.1, 800);
  scene.add(camera);
  // look "sera" (prova di stile illustrazione): luce morbida (Lambert, niente gradini toon), luna fredda, lampioni caldi
  const SERA = spec.look === 'sera' || spec.style === 'v2' || spec.style === 'v3';
  const surf = (opts) => SERA ? new THREE.MeshLambertMaterial(opts) : toon(opts);
  // scheda luce del cielo (styles/lights.json, passata dal montaggio): comanda sole/luna, cielo, suolo e luci della città
  const LT = spec.light || null;
  scene.add(LT ? new THREE.HemisphereLight(new THREE.Color(LT.hemi_sky), new THREE.Color(LT.hemi_ground), LT.hemi_i)
    : SERA ? new THREE.HemisphereLight(0x5a72b8, 0x241828, 1.1) : new THREE.HemisphereLight(0xdff2ff, 0x8a6a50, 1.2));
  const sun = LT ? new THREE.DirectionalLight(new THREE.Color(LT.sun), LT.sun_i)
    : SERA ? new THREE.DirectionalLight(0xa8c4ff, 1.6) : new THREE.DirectionalLight(0xfff0d8, 2.3);
  if (LT) {                                           // stesso lato del disco nel cielo, sempre un po' dietro la scena
    const e = LT.elev * Math.PI / 180;
    sun.position.set(LT.side * 26 * Math.cos(e), 3 + 40 * Math.sin(e), (LT.front ?? -1) * 22 * Math.cos(e));
  } else sun.position.set(-14, 22, 10); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0006;
  Object.assign(sun.shadow.camera, { left: -26, right: 26, top: 26, bottom: -26, near: 1, far: 80 });
  scene.add(sun, sun.target);

  const M = {};
  for (const n of ['sampietrini', 'lastricato', 'travertino', 'marmo', 'intonaco_ocra', 'intonaco_rosa', 'intonaco_giallo',
    'intonaco_bianco', 'mattoni', 'pietra_a_vista', 'tufo', 'cotto', 'maiolica', 'parquet']) M[n] = surf({ map: await matTex(n, [1, 1], { soft: SERA ? 0.45 : 0 }) });
  const fontana = await waterTex('fontana'), mare = await waterTex('mare', [1, 1], 1.25);
  M.fontana = SERA ? new THREE.MeshBasicMaterial({ map: fontana.tex, color: new THREE.Color('#9fd8e8') }) : toon({ map: fontana.tex });
  M.mare = toon({ map: mare.tex });
  const W_ = {};
  if (SERA) for (const n of ['finestra_vetro', 'finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana', 'persiana_chiusa'])
    W_[n] = await matTex(n, [1, 1], { group: 'windows' });

  const put = (geo, mat, x = 0, y = 0, z = 0, ry = 0) => {
    if (ry) geo.rotateY(ry);
    geo.translate(x, y, z);
    const m = new THREE.Mesh(worldUV(geo), mat); m.castShadow = m.receiveShadow = true; scene.add(m); return m;
  };
  const box = (w, h, d, mat, x, y, z, ry = 0) => put(new THREE.BoxGeometry(w, h, d), mat, x, y + h / 2, z, ry);
  const oct = (r, h, mat, x, y, z, seg = 8) => put(new THREE.CylinderGeometry(r, r, h, seg), mat, x, y + h / 2, z);

  // ---------------- suolo: selciato, lastricato attorno alla fontana, mare oltre il parapetto
  put(new THREE.BoxGeometry(60, 0.2, 60), M.sampietrini, 0, -0.1, 0);
  oct(4.6, 0.18, M.lastricato, 0, 0, 0);
  const sea = put(new THREE.BoxGeometry(300, 0.1, 300), M.mare, -160, -2.2, 0);
  sea.receiveShadow = false;
  // ---------------- fontana ottagonale
  oct(2.7, 0.75, M.travertino, 0, 0.18, 0);
  oct(2.85, 0.14, M.marmo, 0, 0.93, 0);
  put(new THREE.CylinderGeometry(2.45, 2.45, 0.02, 8), M.fontana, 0, 1.08, 0);
  oct(0.35, 1.9, M.marmo, 0, 0.9, 0);
  oct(0.95, 0.22, M.marmo, 0, 2.6, 0, 12);
  put(new THREE.CylinderGeometry(0.8, 0.8, 0.02, 12), M.fontana, 0, 2.83, 0);
  oct(0.22, 0.5, M.marmo, 0, 2.82, 0, 8);
  // ---------------- palazzi attorno (facciate verso la fontana)
  const winDark = color('#3e171e'), shutter = color('#367331'), iron = color('#202755'), roof = color('#ae5835'),
    flowers = color('#d23424'), leaves = color('#367331');
  function building(w, h, d, wall, x, z, ry, { floors = 3, cols = 3, base = 'travertino', balcony = true } = {}) {
    const g = new THREE.Group();
    const fx = Math.sin(ry), fz = Math.cos(ry);                        // la facciata guarda verso +z ruotato di ry
    box(w, h, d, M[wall], x, 0, z, ry);
    box(w + 0.1, 1.1, d + 0.1, M[base], x, 0, z, ry);                 // zoccolo
    box(w + 0.4, 0.3, d + 0.4, roof, x, h, z, ry);                    // cornicione
    const prism = new THREE.CylinderGeometry(0.01, (d + 0.4) * 0.62, 1.6, 4, 1); prism.rotateY(Math.PI / 4); prism.scale(w / d * 0.9, 1, 1);
    put(prism, roof, x, h + 0.3 + 0.8, z, ry);
    const ux = Math.cos(ry), uz = -Math.sin(ry);
    for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) {
      const s = (c - (cols - 1) / 2) * (w / cols), y = 2.2 + f * (h - 2.6) / floors;
      const px = x + ux * s + fx * (d / 2 + 0.05), pz = z + uz * s + fz * (d / 2 + 0.05);
      if (SERA) {                                    // finestre vere dalla libreria: alcune accese (luce calda), persiane in legno
        const h = Math.abs(Math.sin(px * 12.9898 + pz * 78.233 + y * 3.7) * 43758.5453) % 1;
        const kind = h < 0.25 ? 'persiana_chiusa' : h < 0.55 ? 'finestra_tende_chiuse' : h < 0.8 ? 'finestra_tende_aperte' : 'finestra_vetro';
        const h2 = Math.abs(Math.sin(px * 3.17 + pz * 9.41 + y * 1.3) * 24634.6345) % 1;
        const lit = kind !== 'persiana_chiusa' && (LT ? h2 < LT.windows : (h > 0.3 && h < 0.75));
        const wm = lit ? new THREE.MeshBasicMaterial({ map: W_[kind], color: new THREE.Color('#fceb7d') }) : surf({ map: W_[kind] });
        const pl = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.4), wm);
        pl.position.set(px, y + 0.7, pz); pl.rotation.y = ry; scene.add(pl);
        if (kind !== 'persiana_chiusa') for (const sd of [-1, 1]) {
          const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.45, 1.4), surf({ map: W_.persiana }));
          sh.position.set(px + ux * sd * 0.7 + fx * 0.02, y + 0.7, pz + uz * sd * 0.7 + fz * 0.02); sh.rotation.y = ry; scene.add(sh);
        }
      } else {
      box(0.9, 1.4, 0.1, winDark, px, y, pz, ry);
      box(0.35, 1.5, 0.12, shutter, px - ux * 0.65, y - 0.05, pz - uz * 0.65, ry);
      box(0.35, 1.5, 0.12, shutter, px + ux * 0.65, y - 0.05, pz + uz * 0.65, ry);
      }
      if (balcony && f === 1) {
        box(1.6, 0.12, 0.7, M.marmo, px + fx * 0.3, y - 0.12, pz + fz * 0.3, ry);
        box(1.6, 0.6, 0.06, iron, px + fx * 0.62, y, pz + fz * 0.62, ry);
        box(1.4, 0.25, 0.25, leaves, px + fx * 0.45, y + 0.6, pz + fz * 0.45, ry);
        for (let k = -2; k <= 2; k++) box(0.15, 0.15, 0.15, flowers, px + ux * k * 0.3 + fx * 0.5, y + 0.85, pz + uz * k * 0.3 + fz * 0.5, ry);
      }
    }
    return g;
  }
  building(10, 9, 6, 'intonaco_ocra', 0, -13, 0, { floors: 3, cols: 4 });
  building(7, 11, 6, 'intonaco_rosa', -9, -11.5, 0.35, { floors: 4, cols: 2 });
  building(8, 8, 6, 'intonaco_giallo', 9.5, -11.5, -0.35, { floors: 3, cols: 3 });
  building(6, 7, 8, 'mattoni', 13, -2, -Math.PI / 2, { floors: 2, cols: 2, base: 'pietra_a_vista', balcony: false });
  building(7, 9, 7, 'intonaco_bianco', 15, 10, -Math.PI / 2 - 0.3, { floors: 3, cols: 2 });
  building(5, 6, 6, 'pietra_a_vista', -12, -4, Math.PI / 2, { floors: 2, cols: 1, base: 'tufo', balcony: false });
  // portone in legno (parquet) nel palazzo ocra e gradini di marmo
  box(1.8, 2.6, 0.12, M.parquet, 0, 0, -9.93);
  box(3, 0.18, 0.8, M.marmo, 0, 0, -9.5); box(3, 0.18, 0.5, M.marmo, 0, 0.18, -9.7);
  // parapetto di tufo verso il mare (lato sinistro)
  for (let z = -1; z <= 14; z += 3) box(0.6, 1.0, 3, M.tufo, -10.5, 0, z);
  // ---------------- dehors del bar: pedana di cotto, tavolini con piano in maiolica, sedie
  box(6.5, 0.15, 4.5, M.cotto, 7.5, 0, 3);
  if (spec.tavolo) tavoloBar(spec.tavolo);              // video "Who is Alex Donghi?": il tavolo apparecchiato
  for (const [tx, tz] of (spec.tavolo ? [] : [[6, 2.2], [9, 3.8]])) {
    put(new THREE.CylinderGeometry(0.07, 0.07, 0.72, 6), iron, tx, 0.15 + 0.36, tz);
    put(new THREE.CylinderGeometry(0.42, 0.42, 0.06, 8), M.maiolica, tx, 0.9, tz);
    put(new THREE.CylinderGeometry(0.3, 0.3, 0.04, 8), iron, tx, 0.17, tz);
    for (const s of [-1, 1]) {
      box(0.45, 0.06, 0.45, M.parquet, tx + s * 0.75, 0.6, tz);
      box(0.05, 0.45, 0.45, M.parquet, tx + s * 0.97, 0.66, tz);
      for (const [ax, az] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) box(0.05, 0.45, 0.05, iron, tx + s * 0.75 + ax, 0.15, tz + az);
    }
  }
  // ---------------- TAVOLO DEL BAR (PROVA 12/12/2026, solo se spec.tavolo = {x, z}): tavolo rettangolare con la
  // tovaglia a quadri bianchi e rossi che scende fino alle gambe di chi è seduto, una bottiglia di rosso senza etichetta,
  // 4 calici (2 pieni, 1 a metà, 1 vuoto), 4 sedie. Tavolo, tovaglia e bicchieri sono userData.davanti = 'tavolo'
  // (passano davanti ad Alex seduto); le sedie ai lati userData.davanti = 'sedie' (davanti agli NPC che fluttuano).
  function tavoloBar({ x: tx, z: tz }) {
    const tag = (m, t) => { m.userData.davanti = t; return m; };
    const quadri = pixelTexture(16, (x, y) => ((x >> 2) + (y >> 2)) % 2 ? ['pomodoro', 0.5] : ['bianco', 0.95]);
    const cloth = surf({ map: quadri });
    const wood = M.parquet, glassM = surf({ color: new THREE.Color('#d8eef4') }), wine = surf({ color: new THREE.Color('#7c141c') });
    const bott = surf({ color: new THREE.Color('#1e4a2c') });
    const y0 = 0.15, top = y0 + 0.76;
    // tovaglia: piano + 4 bordi che scendono di 0,42 m (la texture a quadri in metri: 1 quadro = 0,15 m)
    const L = 1.5, D = 0.85, drop = 0.6;
    const pc = (geo) => { const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 2.5, uv.getY(i) * 2.5); return geo; };
    const cl = (w, h, d, x, y, z) => { const g = worldUV(new THREE.BoxGeometry(w, h, d)); pc(g); g.translate(x, y, z);
      const m = new THREE.Mesh(g, cloth); m.castShadow = m.receiveShadow = true; scene.add(m); return tag(m, 'tavolo'); };
    cl(L + 0.06, 0.03, D + 0.06, tx, top, tz);
    cl(L + 0.06, drop, 0.02, tx, top - drop / 2, tz + D / 2 + 0.03); cl(L + 0.06, drop, 0.02, tx, top - drop / 2, tz - D / 2 - 0.03);
    cl(0.02, drop, D + 0.06, tx - L / 2 - 0.03, top - drop / 2, tz); cl(0.02, drop, D + 0.06, tx + L / 2 + 0.03, top - drop / 2, tz);
    for (const [ax, az] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) tag(box(0.06, top - y0 - 0.02, 0.06, wood, tx + ax * (L / 2 - 0.08), y0, tz + az * (D / 2 - 0.08)), 'tavolo');
    // bottiglia (senza etichetta) e 4 calici: pieni, a metà, vuoto
    tag(put(new THREE.CylinderGeometry(0.045, 0.045, 0.24, 10), bott, tx + 0.52, top + 0.135, tz - 0.2), 'tavolo');
    tag(put(new THREE.CylinderGeometry(0.014, 0.04, 0.12, 10), bott, tx + 0.52, top + 0.315, tz - 0.2), 'tavolo');
    [[-0.6, 0.18, 1], [-0.25, 0.25, 0.5], [0.2, 0.22, 1], [0.62, 0.2, 0]].forEach(([gx, gz, full]) => {
      const X = tx + gx, Z = tz + gz;
      tag(put(new THREE.CylinderGeometry(0.035, 0.035, 0.01, 8), glassM, X, top + 0.02, Z), 'tavolo');
      tag(put(new THREE.CylinderGeometry(0.006, 0.006, 0.08, 5), glassM, X, top + 0.06, Z), 'tavolo');
      tag(put(new THREE.CylinderGeometry(0.045, 0.025, 0.09, 10, 1, true), glassM, X, top + 0.145, Z), 'tavolo');
      if (full > 0) tag(put(new THREE.CylinderGeometry(0.038 - 0.008 * (1 - full), 0.026, 0.065 * full, 10), wine, X, top + 0.105 + 0.0325 * full, Z), 'tavolo');
    });
    // sedie: dietro (Alex), ai lati (NPC); schienale verso l'esterno
    const sedia = (x, z, ry, t) => {
      const g = new THREE.Group(); g.position.set(x, y0, z); g.rotation.y = ry; scene.add(g);
      const add = (w, h, d, m, px, py, pz) => { const mm = new THREE.Mesh(worldUV(new THREE.BoxGeometry(w, h, d)), m);
        mm.position.set(px, py, pz); mm.castShadow = mm.receiveShadow = true; if (t) mm.userData.davanti = t; g.add(mm); };
      add(0.45, 0.05, 0.45, wood, 0, 0.47, 0); add(0.45, 0.5, 0.05, wood, 0, 0.75, -0.2);
      for (const [ax, az] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) add(0.04, 0.46, 0.04, iron, ax * 0.18, 0.23, az * 0.18);
    };
    sedia(tx, tz - 0.75, 0, null);
    sedia(tx - 1.1, tz - 0.3, Math.PI / 2, 'sedie'); sedia(tx + 1.1, tz - 0.3, -Math.PI / 2, 'sedie');
    sedia(tx - 0.55, tz - 0.9, 0.3, null);
    // due ombrelloni da bar color crema dietro il tavolo
    for (const [ux, uz] of [[-2.2, -1.6], [2.4, -1.8]]) {
      put(new THREE.CylinderGeometry(0.04, 0.04, 2.4, 6), iron, tx + ux, y0 + 1.2, tz + uz);
      put(new THREE.ConeGeometry(1.5, 0.5, 8, 1, true), surf({ color: new THREE.Color('#f4ead2'), side: THREE.DoubleSide }), tx + ux, y0 + 2.5, tz + uz);
    }
  }
  // ---------------- lampioni in ghisa (low poly)
  const glass = (LT && !LT.lamps) ? surf({ color: new THREE.Color('#d1c9cb') }) : new THREE.MeshBasicMaterial({ color: new THREE.Color('#fceb7d') });
  for (const [lx, lz] of [[-5.5, -5], [5, -6], [-4, -8]]) {
    put(new THREE.CylinderGeometry(0.28, 0.34, 0.5, 8), iron, lx, 0.25, lz);
    put(new THREE.CylinderGeometry(0.09, 0.12, 3.6, 6), iron, lx, 2.3, lz);
    put(new THREE.CylinderGeometry(0.22, 0.32, 0.55, 6), glass, lx, 4.35, lz);
    put(new THREE.CylinderGeometry(0.02, 0.38, 0.35, 6), iron, lx, 4.8, lz);
    const li = LT ? LT.lamps : (SERA ? 30 : 0);
    if (li > 0) { const L = new THREE.PointLight(0xffc870, li, 12, 1.6); L.position.set(lx, 4.2, lz); scene.add(L); }
  }
  let pfx = null;
  if (SERA) {
    const fi = LT ? LT.fountain : 18;
    if (fi > 0) { const fl = new THREE.PointLight(0x7fe0f0, fi, 9, 1.6); fl.position.set(0, 1.9, 2.2); scene.add(fl); }   // l'acqua illumina il bordo
    const px1 = (() => { const c = document.createElement('canvas'); c.width = c.height = 2; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 2, 2); const t = new THREE.CanvasTexture(c); t.magFilter = t.minFilter = THREE.NearestFilter; return t; })();
    pfx = particles(scene, (Q, br) => {
      const V4 = (h, a = 1) => { const c = new THREE.Color(h); return new Q.Vector4(c.r, c.g, c.b, a); };
      const mk = (o, pos) => { const ps = new Q.ParticleSystem({ material: new THREE.MeshBasicMaterial({ map: px1, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }), renderMode: Q.RenderMode.BillBoard, duration: 1, looping: true, ...o }); ps.emitter.position.set(...pos); ps.emitter.rotation.set(-Math.PI / 2, 0, 0); br.addSystem(ps); scene.add(ps.emitter); return ps; };
      return [
        mk({ startLife: new Q.IntervalValue(0.7, 0.9), startSpeed: new Q.IntervalValue(3.2, 3.8), startSize: new Q.IntervalValue(0.03, 0.05),
          startColor: new Q.RandomColor(V4('#7bbbdc'), V4('#fff6ec')), emissionOverTime: new Q.ConstantValue(110),
          shape: new Q.ConeEmitter({ radius: 0.05, angle: 0.18 }), behaviors: [new Q.ApplyForce(new THREE.Vector3(0, -1, 0), new Q.ConstantValue(9.8))] }, [0, 3.3, 0]),
        mk({ startLife: new Q.IntervalValue(1.5, 2.5), startSpeed: new Q.IntervalValue(0.15, 0.4), startSize: new Q.ConstantValue(0.04),
          startColor: new Q.RandomColor(V4('#b8deef'), V4('#fff6ec')), emissionOverTime: new Q.ConstantValue(40),
          shape: new Q.ConeEmitter({ radius: 2.3, angle: 0.6 }) }, [0, 1.15, 0]),
      ];
    }, { warm: 2 });
  }

  const T = (t) => ((t % P) + P) % P;
  function update(t, tau) {
    const tt = T(tau);
    fontana.set(tt); mare.set(tt); if (pfx) pfx.at(tau);
    const k = Math.sin(2 * Math.PI * tt / P);
    const th = SERA ? 0.2 + 0.35 * k : 0.25 + 0.65 * k;
    const R = SERA ? 12.5 - 2.5 * Math.cos(2 * Math.PI * tt / P) : 14.5 - 1.6 * Math.cos(2 * Math.PI * tt / P);
    camera.position.set(-R * Math.sin(th), 4.2 + 0.6 * Math.cos(2 * Math.PI * tt / P), R * Math.cos(th));
    camera.lookAt(-3 * Math.max(0, -k), 3.4, -1);
  }
  const anchors = { fountain: new THREE.Vector3(0, 3.2, 0), marmo: new THREE.Vector3(2.0, 1.05, 1.9),
    travertino: new THREE.Vector3(-2.3, 0.55, 1.4), sampietrini: new THREE.Vector3(3.5, 0, 6), lampione: new THREE.Vector3(-5.5, 4.4, -5),
    finestra: new THREE.Vector3(-1.25, 5.3, -9.9) };
  return {
    scene, camera, anchors, ownsLight: !!LT,
    post: SERA ? { fogColor: [0.07, 0.1, 0.19], fogNear: 12, fogFar: 70, fogSteps: 6, fogMax: 0.55, sat: 1.0, ditherBias: 0.25, dither: 1.0,
      rimMode: 1, rim: [0.72, 0.87, 0.94] }
      : { fogColor: [0.72, 0.87, 0.94], fogNear: 30, fogFar: 260, fogSteps: 4, fogMax: 0.5, sat: 1.1, ditherBias: 0.55, dither: 1.0 },
    update,
  };
}

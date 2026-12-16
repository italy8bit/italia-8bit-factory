// IL MONDO COME LO IMMAGINAVA COLOMBO (PROVA, 14/12/2026, video "Columbus", scena 2).
// Europa e Africa vere (Natural Earth 1:50m, dominio pubblico); niente Americhe; la costa est dell'Asia (98-150 E)
// spostata di -200 gradi, dall'altra parte dell'Atlantico (assets/geo/mondo/mondo_1492.json, tools/prova_columbus.py).
// Unità: 1 = 1 grado di latitudine; x verso est (longitudine x cos 35), z verso sud, y in alto.
// Mare a pixel che si muove piano (periodo P), terra che sale appena dal mare con un bordo di sabbia, linee di rotta
// "da portolano" che escono da due rose dei venti (niente scritte), la rotta di Colombo tratteggiata (spec.route 0..1),
// tre navi piccole, segnaposto su Genova e Palos (le etichette le mette la grafica, spec.anchors).
import * as THREE from '../vendor/three/three.module.js';
import { hash, pixelTexture } from '../lib/pixel.js';
import { styleOf } from '../lib/style.js';
import { aim } from '../lib/landscape.js';
import { ship } from '../lib/nave.js';

const LAT0 = 35, KX = Math.cos(LAT0 * Math.PI / 180);
export const xy = (lon, lat) => [lon * KX, -(lat - LAT0)];
// rotta: Palos -> Canarie (La Gomera) -> verso ovest, all'"Asia" (dove poi c'è Guanahani)
const ROUTE = [[-6.9, 37.2], [-9.5, 33.5], [-14.0, 29.5], [-17.2, 28.1], [-30, 27.4], [-45, 26.4], [-60, 25.4], [-74.5, 24.1]];
export const CAM = { eye: [-28, 70, 30], target: [-28, 0, 4], mm: 30 };

export async function create(spec, { W, H }) {
  const ST = styleOf(spec), P = spec.loop_period || 8;
  const surf = (o) => ST.surf(o);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 5000);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xdff2ff, 0x8a6a50, 1.2));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.0); sun.position.set(-40, 80, -30); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -80, right: 80, top: 80, bottom: -80, near: 1, far: 300 });
  scene.add(sun, sun.target);

  // mare: blu profondo a pixel, con piccole increspature che scorrono (periodiche)
  // mare piatto e senza luce (MeshBasic): un solo blu esatto + onde "da carta antica" in un secondo blu. Così la
  // palette del video prende proprio questi due colori e il mare non si riempie di quadretti di dithering.
  const seaCv = document.createElement('canvas'); seaCv.width = seaCv.height = 32;
  const sctx = seaCv.getContext('2d'); sctx.fillStyle = '#1d5a8c'; sctx.fillRect(0, 0, 32, 32);
  sctx.fillStyle = '#3a7eb0';
  for (const [ox, oy] of [[3, 8], [19, 24]]) for (const [dx, dy] of [[0, 1], [1, 0], [2, 0], [3, 1], [4, 1], [5, 0], [6, 0], [7, 1]])
    sctx.fillRect(ox + dx, oy + dy, 1, 1);                                                    // archetti d'onda
  const seaTex = new THREE.CanvasTexture(seaCv);
  seaTex.magFilter = THREE.NearestFilter; seaTex.minFilter = THREE.NearestMipmapNearestFilter;
  seaTex.wrapS = seaTex.wrapT = THREE.RepeatWrapping; seaTex.colorSpace = THREE.NoColorSpace;
  seaTex.repeat.set(36, 24);
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(400, 260), new THREE.MeshBasicMaterial({ map: seaTex }));
  sea.rotation.x = -Math.PI / 2; sea.position.set(-30, 0, 0); sea.receiveShadow = true; scene.add(sea);

  // terra
  const data = await (await fetch('/assets/geo/mondo/mondo_1492.json')).json();
  // colori della terra da una texture che copre tutta la mappa (lon -112..52, lat -14..74): verde con macchie più
  // scure, deserto (Sahara e Arabia) ocra, nord più secco. Un colore per pixel della texture: niente strisce.
  const X0 = -112 * KX, X1 = 52 * KX, Z0 = -(74 - LAT0), Z1 = -(-14 - LAT0), TW = 512, TH = 280;
  const cv = document.createElement('canvas'); cv.width = TW; cv.height = TH;
  const cx2 = cv.getContext('2d'), im = cx2.createImageData(TW, TH);
  const pal = { g: [78, 116, 64], g2: [72, 110, 60], d: [190, 160, 110], d2: [182, 152, 104], n: [112, 122, 88] };
  for (let j = 0; j < TH; j++) for (let i = 0; i < TW; i++) {
    const x = X0 + (X1 - X0) * (i + 0.5) / TW, z = Z0 + (Z1 - Z0) * (j + 0.5) / TH, lat = LAT0 - z, lon = x / KX;
    const n = hash(i, j, 6) * 0.8 + hash(i >> 3, j >> 3, 5) * 0.2;
    // bordi del deserto mossi (onde di lunghezza diversa), con una fascia di transizione a puntini (Sahel, Atlante)
    const top = 31 + 2.2 * Math.sin(lon * 0.21 + 1.3) + 1.4 * Math.sin(lon * 0.57) + 0.8 * Math.sin(lon * 1.3 + 2);
    const bot = 15 + 1.8 * Math.sin(lon * 0.18 + 0.4) + 1.2 * Math.sin(lon * 0.63 + 3);
    const inD = lon > -18 && lon < 60 ? Math.min(top - lat, lat - bot) : -9;
    const b4 = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5][(j % 4) * 4 + (i % 4)] / 16;
    const desert = inD > 1.2 || (inD > -1.2 && (inD + 1.2) / 2.4 > b4);
    const c = desert ? (n > 0.6 ? pal.d2 : pal.d) : lat > 56 ? pal.n : (n > 0.6 ? pal.g2 : pal.g);
    const o = ((TH - 1 - j) * TW + i) * 4; im.data[o] = c[0]; im.data[o + 1] = c[1]; im.data[o + 2] = c[2]; im.data[o + 3] = 255;
  }
  cx2.putImageData(im, 0, 0);
  const landTex = new THREE.CanvasTexture(cv);
  landTex.magFilter = THREE.NearestFilter; landTex.minFilter = THREE.NearestFilter; landTex.generateMipmaps = false;
  landTex.colorSpace = THREE.NoColorSpace;
  landTex.repeat.set(1 / (X1 - X0), 1 / (Z1 - Z0)); landTex.offset.set(-X0 / (X1 - X0), -Z0 / (Z1 - Z0));
  const landMat = surf({ map: landTex }), sideMat = surf({ color: new THREE.Color('#8a6a40') }), sandMat = surf({ color: new THREE.Color('#e8d09a') });
  for (const p of data.poligoni) {
    const pts = p.r.map(([lo, la]) => new THREE.Vector2(...xy(lo, la)));
    if (pts.length < 3) continue;
    const shape = new THREE.Shape(pts);
    // bordo di sabbia: la stessa forma appena sopra il mare (si vede solo sulla costa, dove la terra rientra)
    const sg = new THREE.ShapeGeometry(shape); sg.rotateX(Math.PI / 2);
    const sm = new THREE.Mesh(sg, sandMat); sm.position.y = 0.06; sm.receiveShadow = true; scene.add(sm);
    const g = new THREE.ExtrudeGeometry(shape, { depth: 0.45, bevelEnabled: false });
    g.rotateX(Math.PI / 2);                                   // la forma sta nel piano xz, lo spessore scende sotto y
    const m = new THREE.Mesh(g, [landMat, sideMat]); m.position.y = 0.5; m.castShadow = true; m.receiveShadow = true; scene.add(m);
  }

  // linee di rotta da portolano: 16 raggi da due rose dei venti in mezzo al mare (sottili ma non da 1 pixel)
  const lineMat = new THREE.MeshBasicMaterial({ color: new THREE.Color('#5a86b8') });
  for (const [lo, la] of [[-25, 40], [-55, 18]]) {
    const [cx, cz] = xy(lo, la);
    for (let k = 0; k < 16; k++) {
      const a = k / 16 * Math.PI * 2, L = 70;
      const g = new THREE.PlaneGeometry(L, k % 2 ? 0.1 : 0.16); g.rotateX(-Math.PI / 2); g.translate(L / 2, 0, 0); g.rotateY(a);
      const m = new THREE.Mesh(g, lineMat); m.position.set(cx, 0.03, cz); m.userData.portolano = true; scene.add(m);
    }
    const rose = new THREE.Mesh(new THREE.CircleGeometry(1.4, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color('#f4e6c8') }));
    rose.rotation.x = -Math.PI / 2; rose.position.set(cx, 0.05, cz); rose.userData.portolano = true; scene.add(rose);
    for (let k = 0; k < 4; k++) {                               // stella a 4 punte (rossa e blu), senza lettere
      const st = new THREE.Shape([new THREE.Vector2(0, 3.2), new THREE.Vector2(0.55, 0), new THREE.Vector2(0, -0.6), new THREE.Vector2(-0.55, 0)]);
      const sg = new THREE.ShapeGeometry(st); sg.rotateZ(k * Math.PI / 2); sg.rotateX(-Math.PI / 2);
      const sm = new THREE.Mesh(sg, new THREE.MeshBasicMaterial({ color: new THREE.Color(k % 2 ? '#2a4a8a' : '#c4261f') }));
      sm.position.set(cx, 0.07, cz); sm.userData.portolano = true; scene.add(sm);
    }
  }

  // versione NASA (Giulio, 14/12): al posto della carta disegnata, la Terra vera vista dal satellite (NASA Blue Marble,
  // pubblico dominio, assets/geo/nasa/NOTE.md), ritagliata su lon -45..45, lat 10..70, nella stessa proiezione xy().
  let spagnaMat = null, spagnaMesh = null;
  if (spec.nasa) {
    scene.children.forEach(o => { if (o.isMesh) o.visible = false; });
    const tex = await new THREE.TextureLoader().loadAsync('/assets/geo/nasa/europa_atlantico_8bit.png');
    tex.colorSpace = THREE.NoColorSpace; tex.magFilter = THREE.LinearFilter;
    const [x0, z0] = xy(-100, 70), [x1, z1] = xy(45, -10);          // v2 (15/12): fino ai Caraibi e al Brasile
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), new THREE.MeshBasicMaterial({ map: tex }));
    pl.rotation.x = -Math.PI / 2; pl.position.set((x0 + x1) / 2, 0, (z0 + z1) / 2); scene.add(pl);
    // la Spagna che si accende (Natural Earth, assets/geo/nasa/spagna.png): opacità da spec.spagna o spagnaFrames
    const stex = await new THREE.TextureLoader().loadAsync('/assets/geo/nasa/spagna.png');
    stex.colorSpace = THREE.NoColorSpace;
    spagnaMat = new THREE.MeshBasicMaterial({ map: stex, transparent: true, opacity: 0, depthWrite: false });
    const sp = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), spagnaMat);
    sp.rotation.x = -Math.PI / 2; sp.position.set((x0 + x1) / 2, 0.04, (z0 + z1) / 2); scene.add(sp);
    const fondo = new THREE.Mesh(new THREE.PlaneGeometry(600, 400), new THREE.MeshBasicMaterial({ color: new THREE.Color('#0b3a78') }));
    fondo.rotation.x = -Math.PI / 2; fondo.position.y = -0.05; scene.add(fondo);
    if (spec.pergamena) {                                   // Spagna che si accende, sobria (Giulio, 17/12)
      const rt = await new THREE.TextureLoader().loadAsync('/assets/geo/nasa/tesoro_spagna.png');
      rt.colorSpace = THREE.NoColorSpace; spagnaMat.map = rt; spagnaMesh = sp;
      const [a0, b0] = xy(-14, 52), [a1, b1] = xy(20, 30);  // stessa area della toppa "med"
      sp.geometry = new THREE.PlaneGeometry(a1 - a0, b1 - b0); sp.position.set((a0 + a1) / 2, 0.04, (b0 + b1) / 2);
      sp.renderOrder = 2;
    }
  }
  // STILE "CARTA DEL TESORO" (PROVA 3, 17/12, tools/mappa_1492_pergamena.py): niente rilievi, niente 3D. Una sola
  // carta piatta (terra e mare color carta, coste a inchiostro, disegni), croci rosse al posto degli spilli, rotta a
  // inchiostro, navi disegnate. Vale sia per la Terra vera (spec.nasa) sia per il mondo immaginato da Colombo.
  const TES = !!spec.pergamena;
  if (TES) {
    const nome = spec.nasa ? 'vera' : '1492';
    const [lo0, lo1, la0, la1] = spec.nasa ? [-100, 45, -10, 70] : [-112, 52, -14, 74];
    scene.children.forEach(o => { if (o.isMesh && o !== spagnaMesh) o.visible = false; });
    const tex = await new THREE.TextureLoader().loadAsync(`/assets/geo/nasa/tesoro_${nome}.png`);
    tex.colorSpace = THREE.NoColorSpace; tex.magFilter = THREE.LinearFilter;
    const [x0, z0] = xy(lo0, la1), [x1, z1] = xy(lo1, la0);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), new THREE.MeshBasicMaterial({ map: tex }));
    m.rotation.x = -Math.PI / 2; m.position.set((x0 + x1) / 2, 0, (z0 + z1) / 2); scene.add(m);
    const fondo = new THREE.Mesh(new THREE.PlaneGeometry(800, 500), new THREE.MeshBasicMaterial({ color: new THREE.Color('#bd9a68') }));
    fondo.rotation.x = -Math.PI / 2; fondo.position.y = -0.05; scene.add(fondo);
    // toppe più definite dove la camera va vicino (Genova e Spagna, Bahamas): l'inchiostro resta fine come
    // nell'Asia; il bordo della toppa sfuma sulla mappa intera (tools/mappa_1492_pergamena.py, TOPPE)
    if (spec.nasa) for (const [n, l0, l1, a0, a1] of [['med', -14, 20, 30, 52], ['caraibi', -90, -58, 8, 32]]) {
      const tt = await new THREE.TextureLoader().loadAsync(`/assets/geo/nasa/tesoro_vera_${n}.png`);
      tt.colorSpace = THREE.NoColorSpace; tt.magFilter = THREE.LinearFilter;
      const [p0, q0] = xy(l0, a1), [p1, q1] = xy(l1, a0);
      const tp = new THREE.Mesh(new THREE.PlaneGeometry(p1 - p0, q1 - q0),
        new THREE.MeshBasicMaterial({ map: tt, transparent: true, depthWrite: false }));
      tp.rotation.x = -Math.PI / 2; tp.position.set((p0 + p1) / 2, 0.01, (q0 + q1) / 2); tp.renderOrder = 1; scene.add(tp);
    }
  }
  // disegni a pixel su canvas (croce rossa, nave a inchiostro): righe di caratteri -> colori
  function pixelArt(rows, pal) {
    const cv = document.createElement('canvas'); cv.width = rows[0].length; cv.height = rows.length;
    const c = cv.getContext('2d');
    rows.forEach((r, j) => [...r].forEach((ch, i) => { if (pal[ch]) { c.fillStyle = pal[ch]; c.fillRect(i, j, 1, 1); } }));
    const t = new THREE.CanvasTexture(cv); t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter;
    t.generateMipmaps = false; t.colorSpace = THREE.NoColorSpace; return t;
  }
  const CROCE = pixelArt([
    '....kkkkkkk....', '....krrrrrk....', 'kk...krrrk...kk', 'krk..krrrk..krk', 'krrkkkrrrkkkrrk', 'krrrrrrrrrrrrrk',
    'krrrrrrrrrrrrrk', 'krrrrrrrrrrrrrk', 'krrkkkrrrkkkrrk', 'krk..krrrk..krk', 'kk...krrrk...kk', '....krrrrrk....',
    '....kkkkkkk....'], { k: '#46281a', r: '#c4261f' });
  const NAVE = pixelArt([
    '...........r............', '...........k............', '.....k.....k.....k......', '...kkkkk.kkkkkkk.kkkk...', '...kpppk.kpppppk.kppk...', '..kppppk.kpppppk.kpppk..', '..kpprpk.kpprppk.kpppk..', '..kprrrk.kprrrpk.kpppk..', '..kpprpk.kpprppk.kpppk..', '..kppppk.kpppppk.kpppk..', '...kkkkk.kkkkkkk.kkkk...', '.....k.....k.....k......', 'k....k.....k.....k.....k', 'kkkkkkkkkkkkkkkkkkkkkkkk', '.kmmmmmmmmmmmmmmmmmmmmk.', '..kmmmmmmmmmmmmmmmmmmk..', '...kkkkkkkkkkkkkkkkkk...', '.ww...ww....ww....ww....'], { k: '#46281a', p: '#ecdcba', m: '#8a5a32', r: '#c4261f', w: '#7c5434' });
  function croce(S) {                                       // croce rossa piatta sulla carta (Giulio: come la reference)
    const g = new THREE.Group();
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(S, S), new THREE.MeshBasicMaterial({ map: CROCE, alphaTest: 0.5 }));
    pl.rotation.x = -Math.PI / 2; pl.position.y = 0.04; g.add(pl); return g;
  }
  function naveDisegnata(S) {                               // nave a inchiostro che sta dritta (sprite)
    const g = new THREE.Group();
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: NAVE, alphaTest: 0.5 }));
    sp.center.set(0.5, 0.1); sp.scale.set(S, S * 0.75, 1); g.add(sp);
    return { group: g, update() {} };
  }
  // rotta tratteggiata (si disegna fino a spec.route, 0..1; o routeFrames per fotogramma)
  const dashMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(TES ? '#46281a' : '#f4aa3c') });
  const path = new THREE.CatmullRomCurve3(ROUTE.map(([lo, la]) => { const [x, z] = xy(lo, la); return new THREE.Vector3(x, TES ? 0.03 : 0.12, z); }));
  const dashes = [], ND = TES ? 150 : 90;    // a inchiostro: trattini fitti e sottili, piatti
  for (let k = 0; k < ND; k++) {
    const p0 = path.getPointAt(k / ND), p1 = path.getPointAt((k + 0.55) / ND);
    const d = p1.clone().sub(p0), g = TES ? new THREE.BoxGeometry(d.length(), 0.01, 0.15) : new THREE.BoxGeometry(d.length(), 0.08, 0.28);
    const m = new THREE.Mesh(g, dashMat); m.position.copy(p0).add(p1).multiplyScalar(0.5); m.rotation.y = -Math.atan2(d.z, d.x);
    scene.add(m); dashes.push(m);
  }
  // dopo Colombo (scena 5, v2): tante rotte dall'Europa alle Americhe, tratteggiate, che si disegnano con
  // spec.colonie (0..1) o colonieFrames; ognuna con una nave piccola sulla punta. Niente violenza mostrata.
  const COLONIE = [
    [[-6.3, 36.5], [-20, 30], [-45, 22], [-66, 18.4]], [[-6.3, 36.5], [-25, 25], [-55, 18], [-76, 20.5]],
    [[-6.3, 36.5], [-30, 22], [-70, 18], [-90, 20.5]], [[-9.2, 38.7], [-25, 15], [-38, 2], [-38.5, -8]],
    [[-9.2, 38.7], [-20, 20], [-40, 8], [-52, 4.5]], [[-1.5, 50.5], [-30, 47], [-55, 45], [-70, 42.5]],
    [[-4.5, 48.4], [-30, 50], [-52, 48], [-71, 46.8]], [[4.3, 52], [-30, 45], [-60, 42], [-74, 40.6]],
    [[-6.3, 36.5], [-35, 30], [-62, 25], [-80, 26]]];
  const colonie = COLONIE.map((pts, j) => {
    const cv = new THREE.CatmullRomCurve3(pts.map(([lo, la]) => { const [x, z] = xy(lo, la); return new THREE.Vector3(x, TES ? 0.025 : 0.1, z); }));
    const ds = [], n = TES ? 60 : 40;
    for (let k = 0; k < n; k++) {
      const p0 = cv.getPointAt(k / n), p1 = cv.getPointAt((k + 0.5) / n), d = p1.clone().sub(p0);
      const m = new THREE.Mesh(TES ? new THREE.BoxGeometry(d.length(), 0.01, 0.15) : new THREE.BoxGeometry(d.length(), 0.06, 0.2), new THREE.MeshBasicMaterial({ color: new THREE.Color(TES ? '#7c5434' : '#fff2d8') }));
      m.position.copy(p0).add(p1).multiplyScalar(0.5); m.rotation.y = -Math.atan2(d.z, d.x); m.visible = false; scene.add(m); ds.push(m);
    }
    const s = TES ? naveDisegnata(1.6) : ship(surf, { tipo: j % 3 ? 'caravella' : 'nao', seed: 10 + j }); if (!TES) s.group.scale.setScalar(0.05); s.group.visible = false; scene.add(s.group);
    return { cv, ds, s, ritardo: (j % 4) * 0.07 };
  });
  // conquista (scena 5, v2): spilli rossi che spuntano uno dopo l'altro sulle coste delle Americhe (spec.conquista 0..1
  // o conquistaFrames). Solo segni sulla mappa, niente violenza mostrata.
  const CONQ = [[-66, 18.4], [-70, 19], [-76, 20.5], [-82, 22.8], [-87, 21], [-96, 19.2], [-90, 15], [-83, 10], [-75, 10.5],
    [-67, 10.5], [-61, 10.6], [-52, 4.9], [-48, -1.4], [-38.5, -3.7], [-35, -8], [-80, 26], [-77, 35], [-74, 40.6], [-71, 42.4],
    [-66, 45], [-71, 46.8], [-60, 46], [-83, 9]];
  const conq = CONQ.map(([lo, la], j) => {
    const [x, z] = xy(lo, la), g = TES ? croce(0.9) : new THREE.Group();
    if (!TES) {
      const pin = new THREE.Mesh(new THREE.ConeGeometry(0.35, 1.6, 8), surf({ color: new THREE.Color('#c4261f') }));
      pin.rotation.x = Math.PI; pin.position.y = 1.6; g.add(pin);
      const top = new THREE.Mesh(new THREE.SphereGeometry(0.5, 10, 8), surf({ color: new THREE.Color('#c4261f') })); top.position.y = 2.5; g.add(top);
    }
    g.position.set(x, 0, z); g.scale.setScalar(1.1); g.visible = false; scene.add(g);
    return { g, at: (j * 0.61803) % 1 };
  });
  // segnaposto (spilli rossi) su Genova, Palos e l'arrivo
  const pinMat = surf({ color: new THREE.Color('#c4261f') }), pinTop = surf({ color: new THREE.Color('#fff6ec') });
  const anchors = {}, pins = {};
  for (const [name, lo, la] of [['genova', 8.93, 44.41], ['palos', -6.9, 37.2], ['arrivo', -74.5, 24.1]]) {
    const [x, z] = xy(lo, la);
    if (TES) {                                             // croce rossa piatta al posto dello spillo
      anchors[name] = new THREE.Vector3(x, 3.2, z);
      const g = croce(1.6); g.position.set(x, 0, z); scene.add(g); pins[name] = g;
      if (spec.nasa) g.scale.setScalar(0.45);
      continue;
    }
    const pin = new THREE.Mesh(new THREE.ConeGeometry(0.35, 1.6, 8), pinMat); pin.rotation.x = Math.PI; pin.position.set(x, 1.6, z); pin.castShadow = true; scene.add(pin);
    const top = new THREE.Mesh(new THREE.SphereGeometry(0.5, 10, 8), pinMat); top.position.set(x, 2.5, z); top.castShadow = true; scene.add(top);
    const hl = new THREE.Mesh(new THREE.SphereGeometry(0.16, 6, 4), pinTop); hl.position.set(x - 0.18, 2.72, z - 0.18); scene.add(hl);
    anchors[name] = new THREE.Vector3(x, 3.2, z);
    const g = new THREE.Group(); g.position.set(x, 0, z); [pin, top, hl].forEach(m => { m.position.x -= x; m.position.z -= z; g.add(m); });
    scene.add(g); pins[name] = g;
    if (spec.nasa) g.scale.setScalar(0.45);                // sulla Terra vera gli spilli sono più piccoli
  }
  // tre navi piccole (scala da plastico) vicino a Palos
  const fleet = [['nao', 0, 0], ['caravella', -1.6, 1.2], ['caravella', -1.8, -1.3]].map(([tipo, dx, dz], i) => {
    const s = TES ? naveDisegnata(1.3) : ship(surf, { tipo, seed: i + 1 }); if (!TES) s.group.scale.setScalar(0.07);
    scene.add(s.group); return { s, dx, dz, i };
  });

  const C = spec.cam || CAM;
  function update(t, tau) {
    if (spec.camFrames) { const F = spec.camFrames; aim(camera, F[Math.min(F.length - 1, Math.max(0, Math.round(t * 30)))]); }
    else aim(camera, C);
    seaTex.offset.set(((tau % P) + P) % P / P, 0);
    const r = spec.routeFrames ? spec.routeFrames[Math.min(spec.routeFrames.length - 1, Math.max(0, Math.round(t * 30)))] : (spec.route ?? 1);
    dashes.forEach((m, k) => { m.visible = k / ND < r; });
    if (spec.pinFrames) for (const [name, g] of Object.entries(pins)) {   // lo spillo spunta con un piccolo rimbalzo
      const f0 = spec.pinFrames[name], u = f0 == null ? -1 : (t * 30 - f0) / 8, b = spec.nasa ? 0.45 : 1;
      g.visible = u >= 0;
      g.scale.setScalar(b * (u >= 1 ? 1 : 1.25 * Math.sin(Math.min(1, Math.max(0, u)) * Math.PI * 0.62) / Math.sin(Math.PI * 0.62)));
    }
    const fr = (a, d) => a ? a[Math.min(a.length - 1, Math.max(0, Math.round(t * 30)))] : d;
    if (spagnaMat) spagnaMat.opacity = fr(spec.spagnaFrames, spec.spagna ?? 0);
    const cr = fr(spec.colonieFrames, spec.colonie ?? 0);
    const kq = fr(spec.conquistaFrames, spec.conquista ?? 0);
    for (const { g, at } of conq) { const u = (kq - at * 0.85) / 0.15; g.visible = u > 0;
      g.scale.setScalar(1.1 * (u >= 1 ? 1 : 1.25 * Math.sin(Math.min(1, Math.max(0, u)) * Math.PI * 0.62) / Math.sin(Math.PI * 0.62))); }
    for (const { cv, ds, s, ritardo } of colonie) {
      const u = Math.min(1, Math.max(0, (cr - ritardo) / (1 - 0.21)));
      ds.forEach((m, k) => { m.visible = u > 0 && k / ds.length < u; });
      s.group.visible = u > 0;
      if (u > 0) {
        const a = cv.getPointAt(Math.min(0.999, u)), b = cv.getPointAt(Math.min(1, u + 0.01));
        s.group.position.set(a.x, 0.02, a.z); s.group.rotation.y = -Math.atan2(b.z - a.z, b.x - a.x); s.update(tau, P, ritardo);
      }
    }
    const fp = spec.fleetAt ?? Math.max(0.02, r * 0.97);              // le navi stanno sulla punta della rotta
    const p = path.getPointAt(Math.min(0.999, fp)), q = path.getPointAt(Math.min(1, fp + 0.01)), dir = Math.atan2(q.z - p.z, q.x - p.x);
    for (const { s, dx, dz, i } of fleet) {
      s.group.position.set(p.x + dx * Math.cos(dir) - dz * Math.sin(dir), 0.02, p.z + dx * Math.sin(dir) + dz * Math.cos(dir));
      s.group.rotation.y = -dir; s.update(tau, P, i / 3);
    }
  }
  return { scene, camera, anchors,
    post: { fogColor: [0.72, 0.87, 0.94], fogNear: 400, fogFar: 2000, fogSteps: 4, fogMax: 0.2, sat: 1.1, ditherBias: 0.55 }, update };
}

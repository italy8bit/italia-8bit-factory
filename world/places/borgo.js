// BORGO DEL NORD di notte, con la neve (video Santa Lucia: inizio e fine, loop).
// Strada innevata lungo x (z = 0 = linea dei personaggi), case a due piani con tetti a capanna coperti di neve,
// finestre accese con le persiane, lampioni caldi, festone di lucine, abete decorato, luna e stelle.
// I personaggi NON sono nel mondo: sono sprite chibi disegnati sopra dal Python nei punti dati da anchors().
// Parametri: spec.camera = chiavi di orbitcam; spec.lucia = [{t, x, a}] (a = quota in metri: arriva dall'alto);
//            spec.babbo = x di Babbo Natale (o null).
import { skyDome, TEX, toon, hash, pixelTexture, smooth } from '../lib/pixel.js';
import { mat, color, shadowy } from '../lib/kit.js';
import { orbitTrack, applyOrbit } from '../lib/orbitcam.js';

const FACADE = -3.0;                 // fronte delle case
export const KID_WIN = { x: 3.6, y0: 0.9, y1: 2.7, w: 1.7 };   // finestra del bambino (piano terra)
export const LUCIA_DOOR = { x: -1.2, w: 1.5, h: 2.7 };          // porta da cui esce Lucia (stanza accesa)

export async function create(spec, { THREE, W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.5, 1500);
  const sky = skyDome('notte', { sunDir: new THREE.Vector3(0.5, 0.3, -1), hor: 0.62, top: 0.06 });
  sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(0x9aaae8, 0x3a4476, 1.7));
  const moonL = new THREE.DirectionalLight(0xc8d4f4, 1.3);
  moonL.position.set(-50, 70, 60); moonL.castShadow = true;
  moonL.shadow.mapSize.set(2048, 2048);
  Object.assign(moonL.shadow.camera, { left: -40, right: 40, top: 30, bottom: -30, near: 1, far: 300 });
  scene.add(moonL);

  const box = (w, h, d, m, x, y, z, parent = scene) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); parent.add(o); return o; };
  const basic = c => new THREE.MeshBasicMaterial({ color: new THREE.Color(c) });
  const lit = basic('#f9d180'), litD = basic('#eaa65a'), glow = basic('#fceb7d');
  const darkWin = color('#202755');
  const snowMat = toon({ map: TEX.snow() });
  snowMat.map.repeat.set(1, 1);

  // ---- neve per terra: strada battuta (più grigia) e neve fresca
  const snowT = TEX.snow(); snowT.repeat.set(70, 30);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(280, 120), toon({ map: snowT }));
  ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0, 40); ground.receiveShadow = true; scene.add(ground);
  const path = pixelTexture(32, (x, y) => ['grigi', 0.62 + 0.1 * smooth(x, y, 6, 2) + (hash(x, y, 4) > 0.9 ? 0.12 : 0)
                                                    - ((x % 11 === 3 || x % 13 === 7) && y % 3 ? 0.08 : 0)]);
  path.repeat.set(60, 1.2);
  const street = new THREE.Mesh(new THREE.PlaneGeometry(280, 3.2), toon({ map: path }));
  street.rotation.x = -Math.PI / 2; street.position.set(0, 0.01, 1.3); street.receiveShadow = true; scene.add(street);
  for (let i = -20; i <= 20; i++) {                    // mucchietti di neve spalata lungo le case
    const r = 0.5 + hash(i, 1, 3) * 0.6;
    const m = new THREE.Mesh(new THREE.SphereGeometry(r, 7, 4, 0, Math.PI * 2, 0, Math.PI / 2), snowMat);
    m.scale.set(1.8, 0.7, 1); m.position.set(i * 3.1 + hash(i, 2, 3), 0, FACADE + 0.7); scene.add(m);
  }

  // ---- case a due piani, tetto a capanna innevato
  const walls = ['#e8b878', '#d0584c', '#f0c8a0', '#c182a4', '#e99a9d', '#ca8c43', '#f4e1cd'];
  const prism = (w, d, h) => {
    const s = new THREE.Shape(); s.moveTo(-d / 2, 0); s.lineTo(d / 2, 0); s.lineTo(0, h); s.lineTo(-d / 2, 0);
    const g = new THREE.ExtrudeGeometry(s, { depth: w, bevelEnabled: false });
    g.translate(0, 0, -w / 2); g.rotateY(Math.PI / 2); return g;
  };
  const houses = [];
  const house = (x, w, h, i, opts = {}) => {
    houses.push({ x, w, h });
    const g = new THREE.Group(); g.position.set(x, 0, FACADE - 4); scene.add(g);
    const wall = color(walls[i % walls.length]);
    box(w, h, 8, wall, 0, h / 2, 0, g);
    box(w + 0.1, 0.5, 8.1, color('#8a7c70'), 0, 0.25, 0, g);                   // zoccolo in pietra
    const roof = new THREE.Mesh(prism(w + 0.8, 9.2, 2.4), mat('tiles', [2, 2]));
    roof.position.y = h; g.add(roof);
    const snow = new THREE.Mesh(prism(w + 1.0, 9.6, 2.65), snowMat);
    snow.position.y = h + 0.18; g.add(snow);
    box(w + 1.0, 0.35, 0.5, snowMat, 0, h + 0.1, 4.75, g);                     // bordo di neve sulla grondaia
    if (hash(i, 4, 1) > 0.35) {                                                // comignolo con la neve
      box(0.8, 2.2, 0.8, toon({ map: TEX.brick() }), w * 0.25, h + 2.0, -1.5, g);
      box(1.0, 0.3, 1.0, snowMat, w * 0.25, h + 3.2, -1.5, g);
    }
    const cols = Math.max(2, Math.round(w / 2.6));
    for (let fl = 0; fl < 2; fl++) for (let k = 0; k < cols; k++) {
      const wx = -w / 2 + (k + 0.5) * w / cols, wy = fl === 0 ? 1.8 : 4.6;
      if (fl === 0 && opts.skip && opts.skip(x + wx)) continue;
      if (fl === 0 && k === opts.door) {                                       // porta con la corona
        box(1.3, 2.4, 0.2, color('#6e201c'), wx, 1.2, 4.05, g);
        const wr = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.12, 5, 10), color('#25552b')); wr.position.set(wx, 1.75, 4.2); g.add(wr);
        box(0.18, 0.18, 0.1, basic('#d23424'), wx, 1.45, 4.28, g);
        box(1.7, 0.2, 0.7, snowMat, wx, 2.55, 4.3, g);
        continue;
      }
      const on = hash(i * 5 + k, fl, 6) > 0.45;
      box(1.0, 1.4, 0.12, on ? (hash(k, fl, i) > 0.5 ? lit : litD) : darkWin, wx, wy, 4.02, g);
      for (const s of [-1, 1]) box(0.5, 1.45, 0.12, color('#367331'), wx + s * 0.8, wy, 4.05, g);   // persiane verdi
      box(1.3, 0.14, 0.4, snowMat, wx, wy - 0.78, 4.15, g);                    // neve sul davanzale
    }
    return g;
  };
  const kidLeft = KID_WIN.x - KID_WIN.w / 2 - 0.4, kidRight = KID_WIN.x + KID_WIN.w / 2 + 0.4;
  house(4.2, 8.0, 6.6, 0, { door: 2, skip: wx => wx > kidLeft && wx < kidRight });     // casa del bambino
  let xl = 0.2, xr = 8.2;
  for (let i = 1; i <= 7; i++) { const w = 6.5 + hash(i, 1, 2) * 3; const hh = 5.6 + hash(i, 2, 2) * 3.2; house(xl - w / 2, w, hh, i, { door: i % 3 === 0 ? 0 : -1, skip: wx => Math.abs(wx - LUCIA_DOOR.x) < 1.9 }); xl -= w; }
  for (let i = 8; i <= 14; i++) { const w = 6.5 + hash(i, 1, 2) * 3; const hh = 5.6 + hash(i, 2, 2) * 3.2; house(xr + w / 2, w, hh, i, { door: i % 3 === 1 ? 1 : -1 }); xr += w; }

  // ---- finestra del bambino: stanza accesa (il bambino è uno sprite) + cornice di legno + neve sul davanzale
  const kw = KID_WIN;
  box(kw.w, kw.y1 - kw.y0, 0.1, basic('#f9d180'), kw.x, (kw.y0 + kw.y1) / 2, FACADE + 0.02);
  box(kw.w * 0.6, 0.5, 0.1, basic('#eaa65a'), kw.x - 0.3, kw.y1 - 0.4, FACADE + 0.03);      // tenda
  for (const s of [-1, 1]) box(0.18, kw.y1 - kw.y0 + 0.2, 0.25, color('#4b2c0f'), kw.x + s * (kw.w / 2 + 0.06), (kw.y0 + kw.y1) / 2, FACADE + 0.08);
  box(kw.w + 0.4, 0.18, 0.25, color('#4b2c0f'), kw.x, kw.y1 + 0.06, FACADE + 0.08);
  box(kw.w + 0.5, 0.16, 0.55, color('#4b2c0f'), kw.x, kw.y0 - 0.06, FACADE + 0.25);
  box(kw.w + 0.5, 0.14, 0.5, snowMat, kw.x, kw.y0 + 0.07, FACADE + 0.25);
  for (const s of [-1, 1]) box(0.6, kw.y1 - kw.y0 + 0.1, 0.12, color('#367331'), kw.x + s * (kw.w / 2 + 0.45), (kw.y0 + kw.y1) / 2, FACADE + 0.06);
  // ---- porta di Lucia: stanza accesa dentro, anta che si apre verso la strada (spec.porta = [t0, t1])
  const ld = LUCIA_DOOR;
  box(ld.w, ld.h, 0.1, basic('#f9d180'), ld.x, ld.h / 2, FACADE + 0.02);                   // stanza accesa
  box(ld.w * 0.5, 0.6, 0.1, basic('#eaa65a'), ld.x + 0.35, ld.h - 0.5, FACADE + 0.03);      // quadro/tenda in fondo
  for (const s of [-1, 1]) box(0.2, ld.h + 0.2, 0.3, color('#4b2c0f'), ld.x + s * (ld.w / 2 + 0.08), ld.h / 2, FACADE + 0.1);
  box(ld.w + 0.5, 0.25, 0.3, color('#4b2c0f'), ld.x, ld.h + 0.12, FACADE + 0.1);
  box(ld.w + 0.7, 0.2, 0.8, snowMat, ld.x, ld.h + 0.35, FACADE + 0.4);                    // neve sulla pensilina
  box(ld.w + 0.4, 0.18, 0.7, color('#8a7c70'), ld.x, 0.09, FACADE + 0.35);                // gradino
  const hinge = new THREE.Group(); hinge.position.set(ld.x - ld.w / 2, 0, FACADE + 0.12); scene.add(hinge);
  const leaf = box(ld.w, ld.h, 0.14, color('#6e201c'), ld.w / 2, ld.h / 2, 0, hinge);
  const wr = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.11, 5, 10), color('#25552b')); wr.position.set(ld.w / 2, 1.8, 0.1); hinge.add(wr);
  box(0.16, 0.16, 0.1, basic('#d23424'), ld.w / 2, 1.5, 0.16, hinge);
  const doorLight = new THREE.PointLight(0xffc070, 0, 8, 1.4); doorLight.position.set(ld.x, 1.6, FACADE + 1.3); scene.add(doorLight);
  const pk = spec.porta || [1e9, 1e9 + 1];

  // ---- 12/12: chicche (meno vuoto): pupazzo di neve, slitta, lampione acceso
  const snowman = new THREE.Group(); snowman.position.set(6.7, 0, 0.4); scene.add(snowman);
  for (const [r, y] of [[0.75, 0.65], [0.55, 1.7], [0.38, 2.45]]) {
    const b = new THREE.Mesh(new THREE.DodecahedronGeometry(r, 1), snowMat); b.position.y = y; snowman.add(b);
  }
  const coal = color('#120a0e');
  for (const [x, y] of [[-0.13, 2.55], [0.13, 2.55], [0, 1.85], [0, 1.6]]) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.09, 0.06), coal); c.position.set(x, y, y > 2 ? 0.36 : 0.53); snowman.add(c); }
  const nose = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.35, 5), color('#f08a2c')); nose.rotation.x = Math.PI / 2; nose.position.set(0, 2.47, 0.5); snowman.add(nose);
  const scarf = new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.09, 4, 10), color('#d23424')); scarf.rotation.x = Math.PI / 2; scarf.position.y = 2.12; snowman.add(scarf);
  const hatB = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.06, 10), coal); hatB.position.y = 2.78; snowman.add(hatB);
  const hatT = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.45, 10), coal); hatT.position.y = 3.0; snowman.add(hatT);
  for (const s of [-1, 1]) { const a = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.06, 0.06), color('#4b2c0f')); a.position.set(s * 0.85, 1.85, 0); a.rotation.z = s * 0.5; snowman.add(a); }
  const sled = new THREE.Group(); sled.position.set(-7.4, 0, -1.6); sled.rotation.y = 0.3; scene.add(sled);
  for (const s of [-1, 1]) box(2.0, 0.1, 0.1, color('#86141a'), 0, 0.12, s * 0.4, sled);
  for (let k = 0; k < 4; k++) box(0.35, 0.08, 1.0, color('#ae5835'), -0.7 + k * 0.45, 0.42, 0, sled);
  for (const x of [-0.6, 0.6]) for (const s of [-1, 1]) box(0.08, 0.3, 0.08, color('#4b2c0f'), x, 0.27, s * 0.4, sled);
  box(0.12, 4.2, 0.12, color('#2a1c20'), 5.1, 2.1, FACADE + 1.6);
  box(0.55, 0.65, 0.55, basic('#fceb7d'), 5.1, 4.45, FACADE + 1.6);
  box(0.75, 0.12, 0.75, color('#2a1c20'), 5.1, 4.82, FACADE + 1.6);
  const lampL = new THREE.PointLight(0xffd090, 2.2, 7, 1.4); lampL.position.set(5.1, 4.0, FACADE + 2.2); scene.add(lampL);

  const winLight = new THREE.PointLight(0xffc070, 3, 9, 1.4); winLight.position.set(kw.x, 1.8, FACADE + 1.2); scene.add(winLight);

  // ---- festone di lucine colorate lungo le case
  const bulbs = ['#f4d13c', '#d23424', '#4994c6', '#7cba44', '#fceb7d'].map(basic);
  const lights = [];
  for (let i = 0; i < 90; i++) {
    const x = -22 + i * 0.5, sag = 0.5 * Math.pow(Math.sin(((x + 22) / 9) * Math.PI), 2);
    const b = box(0.16, 0.2, 0.1, bulbs[i % 5], x, 3.4 - sag, FACADE + 0.15);
    b.userData.noNormals = true; b.userData.k = i; lights.push(b);
  }

  // ---- abete decorato (a sinistra, davanti alle case)
  const fir = new THREE.Group(); fir.position.set(-9.5, 0, -1.2); scene.add(fir);
  const needle = color('#25552b');
  for (let k = 0; k < 4; k++) {
    const r = 1.7 - k * 0.35, hh = 1.6;
    const c = new THREE.Mesh(new THREE.ConeGeometry(r, hh, 8), needle); c.position.y = 0.9 + k * 0.95; fir.add(c);
    const s = new THREE.Mesh(new THREE.ConeGeometry(r * 0.7, hh * 0.35, 8), snowMat); s.position.y = 0.9 + k * 0.95 + hh * 0.33; fir.add(s);
  }
  box(0.4, 0.6, 0.4, color('#4b2c0f'), 0, 0.3, 0, fir);
  const star = box(0.5, 0.5, 0.15, glow, 0, 4.9, 0, fir); star.rotation.z = Math.PI / 4;
  const firBalls = [];
  for (let i = 0; i < 16; i++) {
    const a = i * 2.4, y = 0.8 + (i / 16) * 3.4, r = 1.5 * (1 - (y - 0.4) / 4.6) + 0.1;
    const b = box(0.2, 0.2, 0.2, bulbs[i % 5], Math.cos(a) * r, y, Math.sin(a) * r, fir); b.userData.noNormals = true; b.userData.k = i; firBalls.push(b);
  }

  // ---- lampioni
  for (const x of [-15, 12, 30, -33]) {
    box(0.22, 4.0, 0.22, color('#1a1420'), x, 2.0, 2.6);
    box(0.7, 0.85, 0.7, glow, x, 4.3, 2.6);
    box(0.95, 0.25, 0.95, snowMat, x, 4.85, 2.6);
    const l = new THREE.PointLight(0xffb060, 4, 11, 1.3); l.position.set(x, 4.0, 2.9); scene.add(l);
  }

  // ---- montagne lontane innevate (dietro i tetti) e luna
  for (let i = 0; i < 9; i++) {
    const h = 22 + hash(i, 1, 8) * 22, r = 45 + hash(i, 2, 8) * 30;
    const m = new THREE.Mesh(new THREE.ConeGeometry(r, h, 6), color(i % 2 ? '#564a68' : '#4d2d34'));
    m.position.set(-240 + i * 60, h / 2 - 2, -330 - hash(i, 3, 8) * 60); scene.add(m);
    const c = new THREE.Mesh(new THREE.ConeGeometry(r * 0.32, h * 0.32, 6), color('#d1c9cb')); c.position.set(m.position.x, h - 2 - h * 0.16, m.position.z); scene.add(c);
  }
  const moon = new THREE.Mesh(new THREE.CircleGeometry(7, 14), basic('#fff6ec'));
  moon.position.set(45, 70, -420); moon.lookAt(0, 10, 60); moon.userData.noNormals = true; scene.add(moon);
  const starPos = [];
  for (let i = 0; i < 260; i++) {
    const a = (hash(i, 1, 77) - 0.5) * 2.4, e = 0.07 + hash(i, 2, 77) * 0.9;
    starPos.push(Math.sin(a) * 900 * Math.cos(e), 900 * Math.sin(e), -Math.cos(a) * 900 * Math.cos(e));
  }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(starPos, 3));
  const stars = new THREE.Points(sg, new THREE.PointsMaterial({ color: new THREE.Color('#fff6ec'), size: 1, sizeAttenuation: false }));
  stars.userData.noNormals = true; scene.add(stars);

  // ---- ombre dei personaggi
  const shMat = new THREE.MeshBasicMaterial({ color: new THREE.Color('#564a68') });
  const mkShadow = () => { const s = new THREE.Mesh(new THREE.CircleGeometry(0.5, 16), shMat); s.rotation.x = -Math.PI / 2; s.userData.noNormals = true; scene.add(s); return s; };
  const lShadow = mkShadow(), bShadow = mkShadow();

  shadowy(scene);
  ground.castShadow = false; street.castShadow = false;
  for (const o of [...lights, ...firBalls, star, moon]) o.castShadow = false;

  const track = orbitTrack(spec.camera || [{ t: 0, target: [0, 5.5, 0], dist: 75, pitch: 3, yaw: 0, mm: 90 }]);
  const lk = spec.lucia || [{ t: 0, x: 0, a: 0 }];
  const interp = (t, key) => {
    if (t <= lk[0].t) return lk[0][key] ?? 0;
    for (let i = 0; i < lk.length - 1; i++) if (t <= lk[i + 1].t) {
      const u = (t - lk[i].t) / (lk[i + 1].t - lk[i].t); return (lk[i][key] ?? 0) + ((lk[i + 1][key] ?? 0) - (lk[i][key] ?? 0)) * u;
    }
    return lk[lk.length - 1][key] ?? 0;
  };
  const bx = spec.babbo ?? null;
  // 12/12 (3): spec.babboTetto = Babbo sul colmo del tetto della casa che sta sopra bx, con la renna accanto
  const roofY = x => { const hs = houses.find(o => Math.abs(x - o.x) <= o.w / 2); return hs ? hs.h + 2.62 : 0; };
  const onRoof = !!spec.babboTetto && bx !== null;
  const rx = bx !== null ? bx - (spec.rennaDx ?? 1.9) : 0;
  const vtmp = new THREE.Vector3();
  let lx = 0, la = 0, lz = 0;
  return {
    scene, camera,
    post: Object.assign({ fogColor: [0.16, 0.2, 0.42], fogNear: 70, fogFar: 420, fogSteps: 4, fogMax: 0.5,
                          sat: 1.2, ditherBias: 0.55, dither: 1.0 }, spec.post || {}),
    update(t) {
      lx = interp(t, 'x'); la = interp(t, 'a'); lz = interp(t, 'z');
      const op = Math.min(1, Math.max(0, (t - pk[0]) / (pk[1] - pk[0])));
      hinge.rotation.y = -1.75 * (1 - Math.pow(1 - op, 3)); doorLight.intensity = 3.5 * op;
      const k = Math.max(0.15, 1 - la / 6);
      lShadow.position.set(lx, 0.03, lz); lShadow.scale.set(1.5 * k, 0.75 * k, 1);
      lShadow.visible = la < 9 && lz > FACADE + 0.6;
      bShadow.visible = bx !== null && !onRoof;
      if (bx !== null) { bShadow.position.set(bx, 0.03, 0); bShadow.scale.set(1.6, 0.8, 1); }
      applyOrbit(camera, track(t));
      const step = Math.floor(t * 4);                                     // lucine: cambiano 4 volte al secondo
      for (const b of lights) b.visible = hash(b.userData.k, step, 2) > 0.25;
      for (const b of firBalls) b.visible = hash(b.userData.k, step, 5) > 0.2;
    },
    anchors() {
      const out = {};
      const kw = KID_WIN, zf = FACADE + 0.02;
      const ld = LUCIA_DOOR;
      const pts = { piedi: [lx, la, lz], terra: [lx, 0, lz],
                    door_tl: [ld.x - ld.w / 2, ld.h, FACADE], door_br: [ld.x + ld.w / 2, 0, FACADE], babbo: onRoof ? [bx, roofY(bx), FACADE - 4] : [bx ?? 0, 0, 0],
                    renna: [rx, onRoof ? roofY(rx) : 0, FACADE - 4],
                    win_bl: [kw.x - kw.w / 2, kw.y0, zf], win_br: [kw.x + kw.w / 2, kw.y0, zf],
                    win_tl: [kw.x - kw.w / 2, kw.y1, zf], win_tr: [kw.x + kw.w / 2, kw.y1, zf],
                    davanzale: [kw.x, kw.y0, zf] };
      for (const [k, p] of Object.entries(pts)) {
        vtmp.set(...p).project(camera);
        out[k] = [(vtmp.x + 1) / 2 * W, (1 - vtmp.y) / 2 * H, 1];
      }
      return out;
    },
  };
}

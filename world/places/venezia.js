// VENEZIA al tramonto: stazione Santa Lucia, fondamenta, Canal Grande, ponte, palazzi, gondola.
// Pensato per lo scorrimento laterale (video Santa Lucia): il personaggio cammina lungo x sulla fondamenta (z = 0);
// la camera "2D" sta sul canale (vista di lato, focale lunga), lo switch 3D la fa girare (reference/switch_2d_3d.md).
// Il personaggio NON è nel mondo: è uno sprite chibi disegnato sopra dal Python, nel punto dato da anchors().
// Parametri: spec.camera = chiavi di orbitcam; spec.lucia = [{t, x}] posizione del personaggio.
import { skyDome, cloud, TEX, toon, hash, smooth, pixelTexture } from '../lib/pixel.js';
import { mat, color, shadowy } from '../lib/kit.js';
import { orbitTrack, applyOrbit } from '../lib/orbitcam.js';

const QUAY = 1.0;                // quota della fondamenta (l'acqua è a 0)
export const POLES = { x0: -30, step: 1.5, n: 26, z: 4.6, top: 3.0 };   // pali in primo piano (Lucia ci cammina sopra)

export async function create(spec, { THREE, W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.5, 1500);
  const sunDir = new THREE.Vector3(-0.85, 0.08, -0.5).normalize();
  const sky = skyDome('cielo', { sunDir, hor: 0.98, top: 0.08 });
  sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(0xe8d8f0, 0x6a5a88, 1.15));
  const sun = new THREE.DirectionalLight(0xffc090, 1.5);
  sun.position.set(-90, 55, 130); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -90, right: 90, top: 60, bottom: -60, near: 1, far: 400 });
  scene.add(sun);

  const box = (w, h, d, m, x, y, z) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); scene.add(o); return o; };
  const lit = new THREE.MeshBasicMaterial({ color: new THREE.Color('#f8c860') });
  const litL = new THREE.MeshBasicMaterial({ color: new THREE.Color('#fde680') });
  const dark = color('#2a1830');

  // ---- acqua (Canal Grande) e fondamenta in masegni
  const water = TEX.water(); water.repeat.set(60, 30);
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(400, 200), toon({ map: water, color: new THREE.Color('#e0d8ff') }));
  sea.rotation.x = -Math.PI / 2; sea.position.set(0, 0, 90); sea.receiveShadow = true; scene.add(sea);
  const masegni = pixelTexture(32, (x, y) => {
    const row = Math.floor(y / 8), off = (row % 2) * 8, gap = (y % 8 === 0) || ((x + off) % 16 === 0);
    return gap ? ['grigi', 0.18] : ['grigi', 0.5 + 0.18 * hash(Math.floor((x + off) / 16), row, 3) + 0.06 * smooth(x, y, 6, 1)];
  });
  masegni.repeat.set(80, 6);
  const stone = color('#d8c8b0');
  box(320, QUAY - 0.1, 9, color('#a89a90'), 0, (QUAY - 0.1) / 2, -1.5);     // fondamenta (z da -6 a 3)
  const top = new THREE.Mesh(new THREE.PlaneGeometry(320, 9), toon({ map: masegni }));
  top.rotation.x = -Math.PI / 2; top.position.set(0, QUAY, -1.5); scene.add(top);
  box(320, 0.35, 0.5, stone, 0, QUAY + 0.05, 2.9);                         // bordo in pietra d'Istria

  // ---- stazione: gradinata larga e facciata lunga e bassa a fasce orizzontali
  const plaster = color('#f4e8d4');
  for (let k = 0; k < 5; k++) box(62 - k * 0.6, 0.3, 1.0, plaster, 0, QUAY + 0.15 + k * 0.3, -6.5 - k * 1.0);
  const base = QUAY + 1.5, z0 = -11.5;
  box(64, 13, 18, plaster, 0, base + 6.5, z0 - 9);                          // corpo centrale
  if (spec.portico) portico(THREE, scene, box, base, z0);                  // prova: porticato gotico al posto delle vetrate
  else {                                                                   // grande vetrata del piano terra: vetro azzurro a pixel
    const glass = pixelTexture(32, (x, y) => {
      if (x === 0 || x === 31 || y === 0 || y === 31 || y === 11 || x === 16) return ['acciaio', 0.12];   // montanti scuri
      if ((x === 5 || x === 6) && y > 2 && y < 24 && y !== 11) return ['bianco', 1.0];                     // riflessi bianchi
      if ((x === 21 && y > 13 && y < 22) || (x === 24 && y > 2 && y < 7)) return ['bianco', 1.0];
      if (y >= 26) return ['azzurro', 0.42];                                                                // fascia scura in basso
      if (y < 11) return ['alba', 0.7 + 0.12 * (1 - y / 11)];                                                // il tramonto riflesso in alto
      return ['azzurro', 0.66 + 0.16 * (1 - (y - 11) / 15)];
    });
    const glassM = new THREE.MeshBasicMaterial({ map: glass });
    for (let i = 0; i < 14; i++) {
      const x = -29.25 + i * 4.5;
      box(3.6, 6.2, 0.3, glassM, x, base + 3.4, z0 + 0.05);
      box(3.6, 0.4, 0.35, color('#3a3440'), x, base + 6.3, z0 + 0.1);
    }
  }
  for (const y of [7.2, 9.6, 12.0]) box(66, 0.45, 3.2, plaster, 0, base + y, z0 + 1.2);    // pensiline a sbalzo
  for (let i = 0; i < 20; i++) box(2.0, 1.4, 0.3, dark, -28.5 + i * 3.0, base + 10.8, z0 + 0.05);  // finestre alte
  box(66, 0.8, 19, color('#b8a890'), 0, base + 13.2, z0 - 9);              // tetto piatto
  box(30, 0.5, 5.5, plaster, 0, base + 6.9, z0 + 2.6);                    // pensilina dell'ingresso
  for (const x of [-14, -7, 0, 7, 14]) box(0.4, 6.6, 0.4, color('#8a7c70'), x, base + 3.4, z0 + 5.0);
  for (const sx of [-1, 1]) {                                              // ali più basse
    box(16, 8, 14, plaster, sx * 40, base + 4, z0 - 7);
    for (let i = 0; i < 3; i++) box(2.6, 4, 0.3, lit, sx * (34 + i * 5), base + 3, z0 + 0.05);
  }

  // ---- palazzi veneziani ai lati (archi, comignoli a imbuto)
  const pal = [['#e8a860', 'ocra'], ['#d86a54', 'muro'], ['#f0c8a0', 'crema'], ['#c85a5a', 'rosa'], ['#e8b878', 'ocra']];
  const palazzo = (x, w, h, i) => {
    const [c] = pal[i % pal.length];
    const g = new THREE.Group(); g.position.set(x, QUAY, -9); scene.add(g);
    const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, 10), toon({ map: TEX.plaster(), color: new THREE.Color(c) }));
    body.position.y = h / 2; g.add(body);
    const cols = Math.max(2, Math.floor(w / 3));
    for (let r = 0; r < Math.floor(h / 3.4); r++) for (let k = 0; k < cols; k++) {
      const wx = -w / 2 + (k + 0.5) * w / cols, wy = 2.2 + r * 3.4;
      const shape = new THREE.Shape();
      shape.moveTo(-0.55, 0); shape.lineTo(0.55, 0); shape.lineTo(0.55, 1.4); shape.absarc(0, 1.4, 0.55, 0, Math.PI, false); shape.lineTo(-0.55, 0);
      const win = new THREE.Mesh(new THREE.ShapeGeometry(shape), hash(k, r, i) > 0.7 ? lit : dark);
      win.position.set(wx, wy, 5.02); g.add(win);
    }
    const roof = new THREE.Mesh(new THREE.BoxGeometry(w + 0.6, 0.5, 10.6), mat('tiles', [w / 2, 2]));
    roof.position.y = h + 0.25; g.add(roof);
    for (let k = 0; k < 2; k++) {                                         // comignolo veneziano
      const ch = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 1.6, 6), color('#b8584a'));
      ch.position.set(-w / 4 + k * w / 2, h + 1.2, -2); g.add(ch);
      const fun = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.25, 1.0, 6), color('#c8685a'));
      fun.position.set(-w / 4 + k * w / 2, h + 2.4, -2); g.add(fun);
    }
    return g;
  };
  let xl = -50, xr = 50;
  for (let i = 0; i < 6; i++) { const w = 9 + hash(i, 1, 2) * 6; palazzo(xl - w / 2, w, 10 + hash(i, 2, 2) * 6, i); xl -= w + 0.3; }
  for (let i = 0; i < 6; i++) { const w = 9 + hash(i, 3, 2) * 6; palazzo(xr + w / 2, w, 10 + hash(i, 4, 2) * 6, i + 2); xr += w + 0.3; }

  // ---- campanile lontano e cupola verde
  box(6, 48, 6, toon({ map: TEX.brick() }), 70, 24, -90);
  const cusp = new THREE.Mesh(new THREE.ConeGeometry(4.4, 10, 4), color('#4a8a6a')); cusp.position.set(70, 53, -90); cusp.rotation.y = Math.PI / 4; scene.add(cusp);
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(9, 9, 8, 16), plaster); drum.position.set(-70, 22, -70); scene.add(drum);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(9, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), color('#5a9a7a'));
  dome.position.set(-70, 26, -70); scene.add(dome);

  // ---- ponte in pietra (ad arco) sul canale, a destra
  const arch = new THREE.Shape();
  arch.moveTo(-1, 0); arch.lineTo(-1, 1.2); arch.absarc(20, -10, 23.5, Math.PI - 0.47, 0.47, true); arch.lineTo(41, 0);
  arch.lineTo(39.5, 0); arch.absarc(20, -10, 22, 0.47, Math.PI - 0.47, false); arch.lineTo(0.5, 0);
  const bridge = new THREE.Mesh(new THREE.ExtrudeGeometry(arch, { depth: 7, bevelEnabled: false, curveSegments: 12 }), plaster);
  bridge.rotation.y = -Math.PI / 2; bridge.position.set(48, 0, 3); scene.add(bridge);

  // ---- riflessi delle vetrate nell'acqua (strisce piatte, a pixel)
  const refl = [new THREE.MeshBasicMaterial({ color: new THREE.Color('#e8a050') }),
                new THREE.MeshBasicMaterial({ color: new THREE.Color('#fde680') })];
  const ripples = [];
  for (let i = 0; i < 16; i++) for (let k = 0; k < 7; k++) {
    if (hash(i, k, 9) < 0.3) continue;
    const len = (0.6 + 1.6 * hash(i, k, 4)) * (1 - k * 0.08);
    const r = new THREE.Mesh(new THREE.PlaneGeometry(len, 0.3), refl[hash(i, k, 5) > 0.75 ? 1 : 0]);
    const x = -33.75 + i * 4.5 + (hash(i, k, 6) - 0.5) * 2.4;
    r.rotation.x = -Math.PI / 2; r.position.set(x, 0.02, 4.2 + k * 1.3 + hash(i, k, 7) * 0.5);
    r.userData.noNormals = true; r.userData.x0 = x; r.userData.id = [i, k]; scene.add(r); ripples.push(r);
  }

  // ---- lampioni lungo la fondamenta
  for (let i = -6; i <= 6; i++) {
    const x = i * 11 + 5.5;
    box(0.22, 4.2, 0.22, color('#24182a'), x, QUAY + 2.1, 2.3);
    box(0.7, 0.9, 0.7, litL, x, QUAY + 4.5, 2.3);
    box(0.9, 0.2, 0.9, color('#24182a'), x, QUAY + 5.05, 2.3);
  }

  // ---- gondola e paline
  const gon = new THREE.Group(); gon.position.set(-7, 0.15, 3.75); scene.add(gon);
  const hull = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 10, 8, 1), color('#1a1420'));
  hull.rotation.z = Math.PI / 2; hull.scale.set(1, 1, 0.6); gon.add(hull);
  for (const s of [-1, 1]) {
    const tip = new THREE.Mesh(new THREE.ConeGeometry(0.7, 2.6, 8), color('#1a1420'));
    tip.rotation.z = -s * (Math.PI / 2 - 0.5); tip.position.set(s * 5.9, 0.75, 0); gon.add(tip);
  }
  const ferro = new THREE.Mesh(new THREE.BoxGeometry(0.15, 1.4, 0.5), color('#e8e0d0')); ferro.position.set(6.9, 1.7, 0); gon.add(ferro);
  const seat = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.4, 0.9), color('#a02030')); seat.position.set(0, 0.6, 0); gon.add(seat);
  const gb = (w, h, d, c, x, y, z) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), color(c)); o.position.set(x, y, z); gon.add(o); return o; };
  gb(0.5, 1.0, 0.4, '#1a1420', -3.8, 1.2, 0);                                // gondoliere: gambe
  for (let k = 0; k < 4; k++) gb(0.62, 0.2, 0.5, k % 2 ? '#c42a2a' : '#f4f0e8', -3.8, 1.8 + k * 0.2, 0);  // maglia a righe
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.28, 8, 6), color('#e8a878')); head.position.set(-3.8, 2.85, 0); gon.add(head);
  const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.06, 12), color('#e8d090')); brim.position.set(-3.8, 3.05, 0); gon.add(brim);
  const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.22, 12), color('#e8d090')); crown.position.set(-3.8, 3.18, 0); gon.add(crown);
  gb(0.62, 0.05, 0.32, '#c42a2a', -3.8, 3.12, 0);                             // nastro del cappello
  const oar = gb(0.1, 4.2, 0.1, '#c89a5a', -3.2, 1.6, 0.6); oar.rotation.z = -0.5; oar.rotation.x = 0.3;
  // fila di pali in primo piano: Lucia ci cammina sopra, da un palo all'altro (POLES: x0, passo, z, quota della cima)
  for (let k = 0; k < POLES.n; k++) {
    const x = POLES.x0 + k * POLES.step, top = POLES.top;
    box(0.42, top + 0.6, 0.42, color(k % 2 ? '#a17363' : '#c78577'), x, (top - 0.6) / 2, POLES.z);
    box(0.46, 0.35, 0.46, color('#336ba3'), x, top - 0.45, POLES.z);
    box(0.46, 0.12, 0.46, color('#fff6ec'), x, top - 0.2, POLES.z);
    box(0.5, 0.08, 0.5, color('#76504c'), x, top + 0.02, POLES.z);
  }

  // ---- ombra del personaggio (sprite disegnato sopra dal Python)
  const shadowMat = new THREE.MeshBasicMaterial({ color: new THREE.Color('#5a4858') });
  const shadow = new THREE.Mesh(new THREE.CircleGeometry(0.5, 16), shadowMat);
  shadow.rotation.x = -Math.PI / 2; shadow.scale.set(1.5, 0.75, 1); scene.add(shadow);
  shadow.userData.noNormals = true;

  shadowy(scene);
  sea.castShadow = false;
  for (let k = 0; k < 6; k++) {
    const c = cloud(THREE, 70 + k * 12, 18, 'cielo', k + 11, 0.55 + 0.05 * k);
    c.position.set(-200 + k * 80, 70 + (k % 3) * 18, -260); scene.add(c);
  }

  const track = orbitTrack(spec.camera || [{ t: 0, target: [0, 5.5, 0], dist: 40, pitch: 3, yaw: 0, mm: 90 }]);
  const lk = spec.lucia || [{ t: 0, x: 0 }];
  const luciaX = t => {
    if (t <= lk[0].t) return lk[0].x;
    for (let i = 0; i < lk.length - 1; i++) if (t <= lk[i + 1].t) {
      const u = (t - lk[i].t) / (lk[i + 1].t - lk[i].t); return lk[i].x + (lk[i + 1].x - lk[i].x) * u;
    }
    return lk[lk.length - 1].x;
  };
  const lval = (t, key, def) => {
    if (lk[0][key] === undefined) return def;
    if (t <= lk[0].t) return lk[0][key];
    for (let i = 0; i < lk.length - 1; i++) if (t <= lk[i + 1].t) {
      const u = (t - lk[i].t) / (lk[i + 1].t - lk[i].t); return lk[i][key] + (lk[i + 1][key] - lk[i][key]) * u;
    }
    return lk[lk.length - 1][key];
  };
  const vtmp = new THREE.Vector3();
  let lx = 0, ly = QUAY, lz = 0;
  return {
    scene, camera,
    post: Object.assign({ fogColor: [0.85, 0.5, 0.5], fogNear: 60, fogFar: 400, fogSteps: 4, fogMax: 0.45,
                          sat: 1.2, ditherBias: 0.55, dither: 1.0 }, spec.post || {}),
    update(t) {
      lx = luciaX(t); ly = lval(t, 'y', QUAY); lz = lval(t, 'z', 0);
      shadow.position.set(lx, QUAY + 0.02, lz); shadow.visible = lz < 3;
      applyOrbit(camera, track(t));
      sea.material.map.offset.x = t * 0.02;
      gon.position.set(-7 + 2.6 * t, 0.15 + 0.06 * Math.sin(t * 2.4), 3.75);
      gon.rotation.z = 0.015 * Math.sin(t * 2.4 + 1);
      const step = Math.floor(t * 5);                                       // riflessi: tremolano 5 volte al secondo
      for (const r of ripples) {
        const [i, k] = r.userData.id;
        r.visible = hash(i * 7 + step, k, 3) > 0.25;
        r.position.x = r.userData.x0 + Math.round((hash(i, k + step, 8) - 0.5) * 2) * 0.3;
      }
    },
    anchors() {
      const out = {};
      const gp = gon.position;                    // 12/12: l'asinello in gondola (tormentone)
      for (const [k, p] of Object.entries({ piedi: [lx, ly, lz], testa: [lx, ly + 1.45, lz],
                                            gondola: [gp.x + 0.6, gp.y + 0.6, gp.z], gondola_bordo: [gp.x + 0.6, gp.y + 1.0, gp.z] })) {
        vtmp.set(...p).project(camera);
        out[k] = [(vtmp.x + 1) / 2 * W, (1 - vtmp.y) / 2 * H, 1];
      }
      return out;
    },
  };
}

// PORTICATO GOTICO (prova): loggia ad archi acuti su colonne bianche, fascia di quadrilobi, balaustra,
// muro interno in ombra con porte e lanterne. Ispirato alle logge veneziane, geometrie semplificate low poly.
function portico(THREE, scene, box, base, z0) {
  const stone = color('#f4e1cd'), stoneD = color('#d0af90');
  const L = 63, x0 = -31.5, H6 = 6.6, depth = 1.7;
  const zi = z0, zs = z0 + depth;                // zi = muro interno (facciata della stazione), zs = fronte della loggia
  // muro interno (in ombra) con porte ad arco scure e qualche lanterna accesa
  box(L, H6, 0.4, color('#4d2d34'), 0, base + H6 / 2, zi + 0.22);
  box(L, 0.2, depth, toon({ map: TEX.travertine() }), 0, base + 0.02, zi + depth / 2);     // pavimento della loggia
  box(L, 0.4, depth + 0.4, color('#3e171e'), 0, base + H6 - 0.2, zi + depth / 2);                    // soffitto
  const lamp = new THREE.MeshBasicMaterial({ color: new THREE.Color('#fceb7d') });
  for (let i = 0; i < 14; i++) {
    const x = -29.25 + i * 4.5;
    const door = new THREE.Shape();
    door.moveTo(-0.8, 0); door.lineTo(0.8, 0); door.lineTo(0.8, 2.6); door.absarc(0, 2.6, 0.8, 0, Math.PI, false); door.lineTo(-0.8, 0);
    const d = new THREE.Mesh(new THREE.ShapeGeometry(door), i % 3 === 1 ? new THREE.MeshBasicMaterial({ color: new THREE.Color('#eaa65a') }) : color('#120a0e'));
    d.position.set(x, base + 0.1, zi + 0.43); scene.add(d);
    if (i % 2 === 0) box(0.35, 0.5, 0.35, lamp, x + 2.25, base + 4.2, zi + 0.6);
  }
  // facciata della loggia: lastra di pietra bianca con 28 archi acuti (due per campata)
  const front = new THREE.Shape();
  front.moveTo(x0, 0); front.lineTo(x0 + L, 0); front.lineTo(x0 + L, H6); front.lineTo(x0, H6); front.lineTo(x0, 0);
  const a = 0.82, hs = 3.3, apex = hs + Math.sqrt(3) * a;
  const centers = [];
  for (let i = 0; i < 28; i++) centers.push(-30.375 + i * 2.25);
  for (const cx of centers) {
    const h = new THREE.Path();
    h.moveTo(cx - a, 0.05); h.lineTo(cx - a, hs);
    for (let k = 1; k <= 6; k++) { const an = Math.PI - (Math.PI / 3) * k / 6; h.lineTo(cx + a + 2 * a * Math.cos(an), hs + 2 * a * Math.sin(an)); }
    for (let k = 1; k <= 6; k++) { const an = Math.PI / 3 - (Math.PI / 3) * k / 6; h.lineTo(cx - a + 2 * a * Math.cos(an), hs + 2 * a * Math.sin(an)); }
    h.lineTo(cx + a, 0.05); h.lineTo(cx - a, 0.05);
    front.holes.push(h);
  }
  // fascia di quadrilobi sopra le colonne (tra un arco e l'altro)
  const qy = apex + (H6 - apex) / 2 + 0.05, qr = 0.26;
  for (let i = 0; i <= 28; i++) {
    const cx = -31.5 + i * 2.25;
    if (i === 0 || i === 28) continue;
    const q = new THREE.Path();
    for (let k = 0; k <= 32; k++) {
      const an = k / 32 * Math.PI * 2, r = qr * (1 + 0.45 * Math.abs(Math.cos(2 * an)));
      q[k ? 'lineTo' : 'moveTo'](cx + r * Math.cos(an), qy + r * Math.sin(an));
    }
    front.holes.push(q);
  }
  const slab = new THREE.Mesh(new THREE.ExtrudeGeometry(front, { depth: 0.5, bevelEnabled: false, curveSegments: 6 }), stone);
  slab.position.set(0, base, zs - 0.5); scene.add(slab);
  box(L + 0.4, 0.3, 0.8, stoneD, 0, base + H6 + 0.15, zs - 0.25);                     // cornice
  // colonne tonde con capitello davanti ai pilastri, e balaustra tra le colonne
  const colM = color('#fff6ec');
  for (let i = 1; i < 28; i++) {
    const cx = -31.5 + i * 2.25;
    const c = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.22, hs - 0.3, 8), colM);
    c.position.set(cx, base + (hs - 0.3) / 2, zs + 0.12); scene.add(c);
    box(0.62, 0.35, 0.4, stoneD, cx, base + hs - 0.12, zs + 0.1);                     // capitello
  }
  for (const cx of centers) {
    box(1.5, 0.12, 0.3, stone, cx, base + 1.05, zs - 0.1);                             // corrimano
    for (let k = 0; k < 5; k++) box(0.1, 0.9, 0.1, stone, cx - 0.6 + k * 0.3, base + 0.55, zs - 0.1);
  }
}

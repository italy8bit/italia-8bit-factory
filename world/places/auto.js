// L'AUTO DI ALEX (PROVA, 17/12/2026, video "La freccia, questa sconosciuta"): abitacolo di un'utilitaria italiana
// inventata (nessun marchio), proporzioni da cartone: dentro ci stanno un lupo di 2 m (orecchie comprese) e Spicchio.
// Guida a sinistra (Italia): Alex al posto di guida (x < 0), Spicchio sul sedile accanto (x > 0). Il muso dell'auto
// guarda -z. Parabrezza e finestrini sono APERTI (niente vetro): fuori si vede la via e il cielo della libreria.
// Volante con la leva delle frecce a sinistra del piantone; spia verde sul cruscotto e frecce esterne che lampeggiano
// (spec.freccia = 'sx' | 'dx' | null, un lampo per battito a 120 BPM: acceso nella prima metà del battito).
// Camera: spec.cam = {eye, target, mm} fissa, oppure spec.camFrames (una per fotogramma, la mette main.js).
// Punti di aggancio: alex (piedi di Alex, nel vano piedi), spicchio (piedi di Spicchio, sul sedile).
// Oggetti davanti ai personaggi: userData.davanti = true (cruscotto, volante, leva, porte).
// Unità in metri, y in alto; pavimento dell'abitacolo a y = 0, strada a y = -0.35.
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash, smooth } from '../lib/pixel.js';
import { styleOf } from '../lib/style.js';
import { aim } from '../lib/landscape.js';

export const CAM = { eye: [-0.05, 1.5, -2.15], target: [-0.02, 1.32, 0.4], mm: 22 };
export const ALEX = [-0.5, 0.22, 0.12];       // piedi di Alex (in piedi nel vano: le gambe le copre il cruscotto)
export const SPICCHIO = [0.52, 0.62, 0.18];   // piedi di Spicchio, in piedi sul sedile
const XW = 1.08, ROOF = 2.32, ROAD = -0.35;

export async function create(spec, { W, H }) {
  const ST = styleOf(spec), P = spec.loop_period || 8;
  const surf = (o) => ST.surf(o);
  const C = {};
  const col = (hex) => C[hex] || (C[hex] = surf({ color: new THREE.Color(hex) }));
  const glow = (hex) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex) });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.03, 900);
  scene.add(camera);
  const LT = spec.light || null;
  scene.add(LT ? new THREE.HemisphereLight(new THREE.Color(LT.hemi_sky), new THREE.Color(LT.hemi_ground), LT.hemi_i)
    : new THREE.HemisphereLight(0xdff2ff, 0x8a6a50, 1.2));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.2);
  sun.position.set(-12, 22, -16); sun.target.position.set(0, 0, 0);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0005;
  Object.assign(sun.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20, near: 1, far: 80 });
  scene.add(sun, sun.target);

  // ---------------------------------------------------------------- aiuti
  const put = (geo, mat, x, y, z, { rx = 0, ry = 0, rz = 0, cast = true, davanti = false, parent = scene } = {}) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
    m.castShadow = cast; m.receiveShadow = true; if (davanti) m.userData.davanti = true; parent.add(m); return m;
  };
  const box = (w, h, d, mat, x, y, z, o) => put(new THREE.BoxGeometry(w, h, d), mat, x, y + h / 2, z, o);   // y = base
  const cyl = (rt, rb, h, mat, x, y, z, seg = 14, o) => put(new THREE.CylinderGeometry(rt, rb, h, seg), mat, x, y, z, o);
  const rnd = (i, s = 1) => hash(i, s, 23);
  const anim = [];

  // ---------------------------------------------------------------- materiali (pixel texture, niente scritte)
  const calm = 0.6;
  const ptex = (fn, size = 16, rep = [1, 1]) => { const t = pixelTexture(size, fn); t.repeat.set(...rep); return surf({ map: t }); };
  // stoffa scozzese anni '80 (reference/auto_interni/01) in VERDE SCURO (Giulio, 18/12: Alex blu si stacca meglio),
  // righe sottili in verdi un po' più chiari, vicini al fondo: dietro ai personaggi non devono disturbare
  const BASE = ['basilico', 0.18, 0.26];
  const scozzese = (x, y) => {
    const r = y % 16, c = x % 16;
    if (r === 3) return ['prato', 0.4];
    if (r === 11) return ['basilico', 0.4];
    if (c === 5 || c === 13) return [BASE[0], BASE[2]];
    return [BASE[0], BASE[1] + 0.03 * (hash(x, y, 7) - 0.5)];
  };
  const stoffa = ptex(scozzese, 16, [1.5, 1.5]);
  const fianco = col('#6b6e73');                                     // fianchi e poggiatesta grigi
  // pannelli porta nel verde di contrasto delle righe (niente rosso)
  const stoffaR = ptex((x, y) => ['basilico', 0.42 + 0.04 * (hash(x, y, 9) - 0.5) - ((x % 6 === 0) ? 0.06 : 0)], 16, [2, 2]);
  const plast = col('#2f4a36');                                     // plastica del cruscotto verde (luminosità della vecchia grigia)
  const plastS = col('#20352a');
  const carr = col('#86c091');                                        // carrozzeria verde pastello (luminosità del vecchio azzurro)
  const carrS = col('#5a9a68');
  const crom = col('#d8dde0');
  const tappeto = ptex((x, y) => ['grigi', 0.14 + 0.03 * (hash(x, y, 5) - 0.5)], 16, [4, 4]);

  // ---------------------------------------------------------------- abitacolo
  const car = new THREE.Group(); scene.add(car);
  const o = (extra = {}) => Object.assign({ parent: car }, extra);
  box(2 * XW, 0.12, 3.0, tappeto, 0, -0.12, 0.25, o({ cast: false }));                 // pavimento
  box(2 * XW + 0.1, 0.1, 2.25, glow('#aecaa2'), 0, ROOF, 0.68, o());                    // cielo dell'auto (verde chiaro, luminosità del vecchio crema)
  box(2 * XW + 0.16, 0.06, 2.3, carr, 0, ROOF + 0.1, 0.68, o());                       // tetto fuori
  // porte (fino alla cintura) con pannello, maniglia e tasca: davanti ai personaggi solo nella parte bassa
  for (const s of [-1, 1]) {
    box(0.1, 1.05, 2.8, carr, s * XW, 0, 0.25, o());
    box(0.04, 0.62, 2.2, stoffaR, s * (XW - 0.07), 0.3, 0.2, o());                     // pannello verde
    box(0.05, 0.05, 0.45, plast, s * (XW - 0.08), 0.95, 0.05, o());                     // bracciolo
    box(0.03, 0.03, 0.1, crom, s * (XW - 0.1), 0.86, -0.3, o());                        // maniglia
    box(0.12, 0.05, 2.8, carrS, s * XW, 1.03, 0.25, o());                               // cintura (bordo del finestrino)
    // montanti: B (dietro i sedili) e C (dietro il divano), A obliqui ai lati del parabrezza
    box(0.1, ROOF - 1.05, 0.12, carr, s * XW, 1.05, 0.82, o());
    box(0.1, ROOF - 1.05, 0.25, carr, s * XW, 1.05, 1.62, o());
    put(new THREE.BoxGeometry(0.11, 1.5, 0.12), carr, s * (XW - 0.02), 1.7, -0.86, o({ rx: -0.62 }));
  }
  // lunotto: cornice dietro (si vede la via dietro l'auto)
  box(2 * XW, 0.85, 0.1, carr, 0, 0, 1.75, o());
  box(2 * XW, 0.14, 0.1, carr, 0, ROOF - 0.14, 1.75, o());
  // ---------------------------------------------------------------- sedili
  const sedile = (x, z, mat) => {
    box(0.66, 0.2, 0.6, mat, x, 0.36, z + 0.05, o());                                  // cuscino in stoffa
    for (const s of [-1, 1]) box(0.1, 0.26, 0.64, fianco, x + s * 0.38, 0.32, z + 0.05, o());   // fianchi grigi
    box(0.86, 0.34, 0.7, plastS, x, 0, z + 0.05, o());                                  // base
    // schienale (Giulio, 18/12): un parallelepipedo dritto, smussato in cima, alto fin dietro la testa; sta DIETRO al
    // personaggio (che ci si appoggia) e non passa mai davanti: niente userData.davanti
    const w = 0.74, h = SCH_TOP - 0.56, r = 0.14, sh = new THREE.Shape();
    sh.moveTo(-w / 2, 0); sh.lineTo(w / 2, 0); sh.lineTo(w / 2, h - r); sh.quadraticCurveTo(w / 2, h, w / 2 - r, h);
    sh.lineTo(-w / 2 + r, h); sh.quadraticCurveTo(-w / 2, h, -w / 2, h - r); sh.lineTo(-w / 2, 0);
    const g = new THREE.ExtrudeGeometry(sh, { depth: 0.18, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 2, curveSegments: 6 });
    put(g, matSch, x, 0.56, z + 0.36, o());
  };
  const SCH_TOP = 2.0;
  const texSch = pixelTexture(16, scozzese); texSch.repeat.set(1.5, 1.5); const matSch = surf({ map: texSch });   // UV in metri
  sedile(ALEX[0], 0.0, stoffa);
  sedile(SPICCHIO[0], 0.0, stoffa);
  box(1.9, 0.3, 0.55, stoffa, 0, 0.32, 1.3, o());                                        // divano dietro
  box(1.9, 0.75, 0.16, stoffa, 0, 0.6, 1.62, o());
  // tunnel e cambio fra i sedili
  box(0.3, 0.26, 1.3, plast, 0, 0, -0.1, o());
  cyl(0.015, 0.015, 0.32, crom, 0, 0.42, -0.35, 8, o());
  put(new THREE.SphereGeometry(0.045, 10, 8), col('#202020'), 0, 0.6, -0.35, o());
  box(0.12, 0.02, 0.22, plastS, 0.0, 0.26, 0.15, o());                                    // freno a mano

  // ---------------------------------------------------------------- cruscotto (davanti ai personaggi)
  const D = o({ davanti: true });
  box(2 * XW, 0.36, 0.45, plast, 0, 0.36, -0.98, D);                                      // corpo (basso: si vedono le zampe sul volante)
  box(2 * XW, 0.07, 0.6, plastS, 0, 0.72, -0.98, D);                                      // piano sopra
  box(2 * XW, 0.36, 0.25, plastS, 0, 0.0, -1.05, D);                                      // sotto
  // cruscotto "piatto" da utilitaria anni '80: tasca in stoffa a tutta larghezza e barra imbottita chiara sotto
  box(1.0, 0.17, 0.06, stoffa, 0.5, 0.5, -0.73, D);                                       // tasca (amaca), lato Spicchio
  box(1.0, 0.05, 0.1, col('#e9e2d2'), 0.5, 0.44, -0.72, D);                               // barra imbottita
  // cassetto, bocchette, radio (tasti e manopole, niente scritte)
  for (const x of [-0.85, -0.12, 0.12, 0.85]) {
    box(0.14, 0.09, 0.03, col('#0f1d14'), x, 0.6, -0.74, D);
    for (let k = 0; k < 3; k++) box(0.12, 0.01, 0.035, plast, x, 0.615 + k * 0.025, -0.74, D);
  }
  box(0.26, 0.16, 0.05, col('#13241a'), -0.06, 0.52, -0.7, D);                          // consolle al centro
  box(0.1, 0.035, 0.055, glow('#e85a2a'), -0.1, 0.6, -0.695, D);                          // spia arancio della consolle
  for (const x of [-0.12, 0.0]) cyl(0.022, 0.022, 0.04, crom, x, 0.55, -0.67, 10, Object.assign({}, D, { rx: Math.PI / 2 }));
  // copertura del colore del cruscotto davanti alla parte bassa del volante (Giulio, 18/12): nasconde il vano piedi e
  // le gambe di Alex, come il cruscotto per Spicchio. Bombata in cima (mezzo cilindro sdraiato).
  box(0.92, 0.41, 0.22, plast, ALEX[0], 0.36, -0.47, D);
  put(new THREE.CylinderGeometry(0.11, 0.11, 0.92, 20, 1, false, 0, Math.PI), plast, ALEX[0], 0.77, -0.47,
    Object.assign({}, D, { rz: Math.PI / 2 }));
  // quadro strumenti SOPRA il cruscotto, dietro al volante (lo vede chi guida, sopra la copertura), con la palpebra
  const QY = 0.9, QZ = -0.785;
  box(0.52, 0.22, 0.14, plast, ALEX[0], 0.79, QZ - 0.075, D);
  box(0.58, 0.04, 0.24, plastS, ALEX[0], 1.01, QZ - 0.05, D);
  for (const dx of [-0.13, 0.13]) {
    put(new THREE.CircleGeometry(0.085, 18), col('#101418'), ALEX[0] + dx, QY, QZ, D);
    put(new THREE.CircleGeometry(0.07, 18), col('#e9e2d2'), ALEX[0] + dx, QY, QZ + 0.003, D);
    put(new THREE.BoxGeometry(0.008, 0.055, 0.004), col('#d23424'), ALEX[0] + dx, QY + 0.02, QZ + 0.006, Object.assign({}, D, { rz: dx > 0 ? -0.9 : 0.6 }));
  }
  // spie delle frecce (due frecce verdi tra i due strumenti)
  const spiaOff = new THREE.Color('#1e3a26'), spiaOn = new THREE.Color('#7cff6a');
  const spie = {};
  for (const [nome, s] of [['sx', -1], ['dx', 1]]) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([s * 0.05, 0, 0, 0, 0.034, 0, 0, -0.034, 0], 3));
    g.computeVertexNormals();
    const m = put(g, new THREE.MeshBasicMaterial({ color: spiaOff.clone(), side: THREE.DoubleSide }),
      ALEX[0] + s * 0.012, QY, QZ + 0.004, D);
    m.castShadow = false; spie[nome] = m;
  }
  // ---------------------------------------------------------------- volante, piantone, leva delle frecce
  const WH = { x: ALEX[0] + 0.03, y: 0.85, z: -0.27, tilt: 0.3 };  // centro del volante: le zampe in alto sul cerchio ("10 e 10")
  const vol = new THREE.Group(); vol.position.set(WH.x, WH.y, WH.z); vol.rotation.x = WH.tilt; car.add(vol);
  const V = { parent: vol, davanti: true };
  const cuoio = col('#13241a'), cuoioS = col('#1c3324');                                 // volante verde scurissimo come la leva (Giulio, 18/12)
  put(new THREE.TorusGeometry(0.2, 0.026, 8, 32), cuoio, 0, 0, 0, V);
  box(0.15, 0.1, 0.05, cuoio, 0, -0.06, 0.012, V);                                        // centro rettangolare, senza stemma
  box(0.11, 0.06, 0.052, cuoioS, 0, -0.04, 0.014, V);
  for (const a of [0.45, Math.PI - 0.45, -0.75, Math.PI + 0.75]) {                        // 4 razze, larghe e piatte
    const r = put(new THREE.BoxGeometry(0.13, 0.035, 0.016), cuoio, Math.cos(a) * 0.13, Math.sin(a) * 0.13 - 0.01, 0, V);
    r.rotation.z = a;
  }
  // piantone dal cruscotto al volante
  const pz = WH.z - 0.25;
  put(new THREE.CylinderGeometry(0.055, 0.07, 0.42, 12), plastS, WH.x, WH.y - 0.1, pz, Object.assign({}, D, { rx: Math.PI / 2 + WH.tilt }));
  // leva delle frecce (all'altezza del mozzo: resta sopra la copertura): a SINISTRA del piantone (lato guidatore -x), sale/scende col movimento (spec.levaFrames)
  const leva = new THREE.Group(); leva.position.set(WH.x - 0.05, WH.y + 0.05, WH.z - 0.09); car.add(leva);
  leva.scale.setScalar(1.3);                                                              // leva da cartone: più lunga e grossa (zampe grandi)
  // leva verde scurissima con anelli zigrinati e cappuccio (reference 03), senza simboli
  const LV = { parent: leva, rz: Math.PI / 2, davanti: true };
  put(new THREE.CylinderGeometry(0.014, 0.019, 0.2, 10), col('#13241a'), -0.1, 0, 0, LV);
  for (let k = 0; k < 4; k++) put(new THREE.CylinderGeometry(0.021, 0.021, 0.008, 10), col(k % 2 ? '#2a4232' : '#0d1a12'), -0.205 - k * 0.009, 0, 0, LV);
  put(new THREE.CylinderGeometry(0.02, 0.022, 0.05, 10), col('#182c20'), -0.265, 0, 0, LV);
  put(new THREE.SphereGeometry(0.02, 10, 8), col('#182c20'), -0.29, 0, 0, { parent: leva, davanti: true });
  // specchietto interno (dorso verso la camera)
  box(0.34, 0.11, 0.05, plastS, 0, 2.04, -0.62, o());
  box(0.03, 0.2, 0.03, plastS, 0, 2.15, -0.6, o());

  // ---------------------------------------------------------------- frecce esterne (si vedono di lato e da dietro)
  const frecceEst = { sx: [], dx: [] };
  for (const [nome, s] of [['sx', -1], ['dx', 1]]) {
    for (const z of [-1.3, 1.82]) {
      const m = put(new THREE.BoxGeometry(0.16, 0.08, 0.04), glow('#7a3c10'), s * (XW - 0.08), 0.85, z, o({ cast: false }));
      frecceEst[nome].push(m);
    }
  }

  // ---------------------------------------------------------------- la via fuori: asfalto, marciapiedi, case, alberi
  const asf = pixelTexture(32, (x, y) => ['grigi', 0.36 + 0.06 * (smooth(x, y, 8, 3) - 0.5) + (hash(x, y, 4) > 0.93 ? 0.05 : 0)]);
  asf.repeat.set(12, 60);
  box(14, 0.1, 140, surf({ map: asf }), 0, ROAD - 0.1, 10, { cast: false });
  for (let z = -60; z < 80; z += 6) box(0.18, 0.012, 3, col('#f2efe6'), 2.2, ROAD, z, { cast: false });      // linea tratteggiata
  for (const s of [-1, 1]) box(4, 0.2, 140, col('#bfb6a6'), s * 9, ROAD - 0.08, 10, { cast: false });          // marciapiedi
  const tinte = ['#e8b47c', '#f2dcb0', '#d98a6a', '#f4e6c8', '#e3c07a', '#c96f4f', '#f0d2b0', '#bfe0d8'];
  const finestra = (x, y, z, s) => {
    box(0.05, 1.2, 0.8, col('#2a2630'), x, y, z);
    for (const d of [-0.62, 0.62]) box(0.06, 1.2, 0.42, col('#3e7a4a'), x + s * 0.04, y, z + d);   // persiane verdi aperte
    box(0.18, 0.06, 1.0, col('#e9e2d2'), x + s * 0.08, y - 0.05, z);
  };
  let zc = -70, i = 0;
  while (zc < 90) {
    const w = 6 + 4 * rnd(i, 2);
    for (const s of [-1, 1]) {
      const h = 7 + 6 * rnd(i, s + 5), x = s * 14;
      box(6, h, w - 0.2, col(tinte[Math.floor(rnd(i, s + 9) * tinte.length)]), x, ROAD, zc + w / 2);
      box(6.4, 0.3, w, col('#b5532f'), x, ROAD + h, zc + w / 2);                                // gronda in cotto
      for (let fy = 1.6; fy < h - 1.2; fy += 2.6) for (let fz = zc + 1.2; fz < zc + w - 1; fz += 2.0) finestra(x - s * 3.02, ROAD + fy, fz, -s);
    }
    zc += w; i++;
  }
  // alberi tondi (niente cipressi a cono) e lampioni lungo il marciapiede
  for (let k = 0; k < 14; k++) {
    const z = -55 + k * 10 + 3 * rnd(k, 7);
    for (const s of [-1, 1]) {
      if (rnd(k, s + 12) < 0.35) continue;
      const x = s * 8.6;
      cyl(0.12, 0.16, 2.2, col('#6a4a2e'), x, ROAD + 1.1, z, 8);
      put(new THREE.IcosahedronGeometry(1.3, 1), col(['#4c923e', '#3f7f36', '#5aa246'][k % 3]), x, ROAD + 3.0, z);
      put(new THREE.IcosahedronGeometry(0.9, 1), col('#5aa246'), x + 0.5, ROAD + 3.6, z - 0.3);
    }
  }
  // auto parcheggiate lungo il marciapiede (blocchi semplici, colori pastello)
  for (let k = 0; k < 10; k++) {
    const z = -50 + k * 13 + 4 * rnd(k, 31), s = k % 2 ? 1 : -1, x = s * 5.6;
    const c = col(['#d23424', '#f4d13c', '#f6efe0', '#4c923e', '#2f6bb8'][k % 5]);
    box(1.7, 0.7, 3.8, c, x, ROAD + 0.25, z); box(1.5, 0.55, 2.0, c, x, ROAD + 0.95, z + 0.2);
    box(1.52, 0.4, 1.9, col('#2a3a4a'), x, ROAD + 1.0, z + 0.2);
    for (const dz of [-1.2, 1.2]) for (const dx of [-0.8, 0.8]) cyl(0.3, 0.3, 0.2, col('#151515'), x + dx, ROAD + 0.3, z + dz, 12, { rz: Math.PI / 2 });
  }

  // ---------------------------------------------------------------- tempo: frecce, leva, leggero dondolio dell'auto
  const cams = spec.cam ? [spec.cam] : [CAM];
  const T = (t) => ((t % P) + P) % P;
  function update(t, tau) {
    if (!spec.camFrames) aim(camera, cams[0]);
    const f = Math.round(t * 30);
    const lato = spec.frecciaFrames ? spec.frecciaFrames[Math.min(spec.frecciaFrames.length - 1, f)] : (spec.freccia || null);
    const acceso = lato && (Math.floor(tau * 2) % 2 === 0);                // un lampo per battito (120 BPM)
    for (const n of ['sx', 'dx']) {
      const on = acceso && lato === n;
      spie[n].material.color.copy(on ? spiaOn : spiaOff);
      for (const m of frecceEst[n]) m.material.color.set(on ? '#ffb030' : '#7a3c10');
    }
    // la punta della leva scende per la sinistra e sale per la destra; spec.levaFrames = angolo per fotogramma (0..1 =
    // da ferma a tutta corsa giù, valori negativi = su) per la zampa che la spinge
    const corsa = spec.levaFrames ? spec.levaFrames[Math.min(spec.levaFrames.length - 1, f)]
      : (lato === 'sx' ? 1 : lato === 'dx' ? -1 : 0);
    leva.rotation.z = 0.22 * corsa;
    for (const fn of anim) fn(T(tau));
  }
  return { scene, camera, anchors: { alex: new THREE.Vector3(...ALEX), spicchio: new THREE.Vector3(...SPICCHIO) }, update,
    post: { fogColor: [0.86, 0.9, 0.95], fogNear: 40, fogFar: 200, fogSteps: 4, fogMax: 0.3, sat: 1.05, ditherBias: 0.5 } };
}

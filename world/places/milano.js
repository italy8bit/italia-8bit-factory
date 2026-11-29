// MILANO di notte: skyline di Porta Nuova (torre con la guglia, Bosco Verticale, torre ritorta,
// torre curva, Pirellone), tram giallo d'epoca, strada bagnata con i riflessi delle luci.
// Test di riconoscibilità: 1) guglia illuminata sulla torre più alta, 2) due torri con terrazze verdi,
// 3) tram giallo con fascia crema sulla strada bagnata.
import { skyDome, cloud, TEX, toon, hash } from '../lib/pixel.js';
import { mat, color, shadowy } from '../lib/kit.js';
import { applyCamera } from '../lib/cam.js';
import { walker } from '../lib/people.js';

export async function create(spec, { THREE, W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.5, 2000);
  const sky = skyDome('notte', { sunDir: new THREE.Vector3(0, -0.3, -1), hor: 0.62, top: 0.04 });
  sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(0x6a7fb4, 0x1e0810, 0.55));
  const moonLight = new THREE.DirectionalLight(0x8aa0e0, 0.5); moonLight.position.set(60, 120, 40); scene.add(moonLight);
  const emis = (hex) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex) });
  const glass = (seed, lit = 0.35, rep = [2, 8]) => {
    const t = TEX.nightGlass(seed, lit); t.repeat.set(rep[0], rep[1]);
    return new THREE.MeshBasicMaterial({ map: t });
  };
  const reflections = [];                       // strisce di luce sulla strada bagnata
  const addRefl = (x, z, w, len, hex) => reflections.push([x, z, w, len, hex]);

  // --- skyline (lontano) ---
  const sk = new THREE.Group(); scene.add(sk);
  // torre con la guglia: tre lame curve di altezza crescente + guglia luminosa
  const ucX = 10, ucZ = -420;
  for (const [k, h] of [[0, 150], [1, 110], [2, 75]]) {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(22 - k * 3, 24 - k * 3, h, 10, 1, false, k * 2.0, 3.4), glass(11 + k, 0.4, [6, 18]));
    b.position.set(ucX + k * 6, h / 2, ucZ + k * 4); sk.add(b);
  }
  const spire = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 3.2, 80, 6), emis('#cac4cc')); spire.position.set(ucX, 190, ucZ); sk.add(spire);
  const tip = new THREE.Mesh(new THREE.SphereGeometry(2.2, 6, 4), emis('#ff5a4a')); tip.position.set(ucX, 231, ucZ); sk.add(tip);
  // Bosco Verticale: due torri con terrazze sfalsate e alberi
  for (const [x, z, h] of [[-60, -360, 110], [-92, -385, 80]]) {
    const core = new THREE.Mesh(new THREE.BoxGeometry(22, h, 22), glass(21 + x, 0.3, [3, 12])); core.position.set(x, h / 2, z); sk.add(core);
    for (let f = 4; f < h; f += 3.4) {
      const sd = (Math.floor(f / 3.4) % 2) ? 1 : -1;
      const slab = new THREE.Mesh(new THREE.BoxGeometry(26, 0.6, 26), color('#7e7684')); slab.position.set(x + sd * 1.2, f, z); sk.add(slab);
      for (let k = 0; k < 5; k++) {
        const tr = new THREE.Mesh(new THREE.IcosahedronGeometry(1.8 + hash(f, k, 3), 0), color(hash(f, k, 4) > 0.3 ? '#2e5424' : '#6e8c30'));
        const a = k / 5 * Math.PI * 2 + f;
        tr.position.set(x + Math.cos(a) * 13, f + 1.4, z + Math.sin(a) * 13); sk.add(tr);
      }
    }
  }
  // torre ritorta: piani ruotati progressivamente
  for (let f = 0; f < 46; f++) {
    const s = new THREE.Mesh(new THREE.BoxGeometry(24, 3.6, 18), glass(31, 0.35, [3, 1]));
    s.position.set(95, f * 3.7 + 1.8, -470); s.rotation.y = f * 0.025; sk.add(s);
  }
  // torre curva: piani che si spostano sempre di più
  for (let f = 0; f < 44; f++) {
    const s = new THREE.Mesh(new THREE.BoxGeometry(26, 3.6, 16), glass(41, 0.3, [3, 1]));
    s.position.set(140 - (f / 44) ** 2 * 10, f * 3.7 + 1.8, -520); sk.add(s);
  }
  // torre dritta e snella + Pirellone (lama sottile)
  const iso = new THREE.Mesh(new THREE.BoxGeometry(18, 200, 18), glass(51, 0.3, [3, 24])); iso.position.set(55, 100, -560); sk.add(iso);
  const pir = new THREE.Mesh(new THREE.CylinderGeometry(30, 30, 127, 6), glass(61, 0.45, [8, 16])); pir.scale.set(1, 1, 0.22);
  pir.position.set(-150, 63, -500); sk.add(pir);
  // palazzi bassi in primo piano della città
  for (let i = 0; i < 26; i++) {
    const h = 14 + hash(i, 1, 9) * 26, x = -260 + i * 22, z = -230 - hash(i, 2, 9) * 60;
    const b = new THREE.Mesh(new THREE.BoxGeometry(20, h, 18), glass(70 + i, 0.4, [3, 4]));
    b.position.set(x, h / 2, z); scene.add(b);
  }
  const starPos = [];
  for (let i = 0; i < 220; i++) {
    const a = hash(i, 1, 77) * Math.PI - Math.PI / 2, e = 0.25 + hash(i, 2, 77) * 1.1;
    starPos.push(Math.sin(a) * 900 * Math.cos(e), 900 * Math.sin(e), -Math.cos(a) * 900 * Math.cos(e));
  }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(starPos, 3));
  const stars = new THREE.Points(sg, new THREE.PointsMaterial({ color: new THREE.Color('#fff6ec'), size: 2, sizeAttenuation: false }));
  stars.userData.noNormals = true; scene.add(stars);
  // luna e qualche nuvola sottile illuminata
  const moon = new THREE.Mesh(new THREE.CircleGeometry(9, 12), emis('#f4f0ee')); moon.position.set(-120, 260, -700); moon.lookAt(0, 0, 0); scene.add(moon);
  for (let k = 0; k < 4; k++) {
    const c = cloud(THREE, 120, 20, 'notte', k + 9, 0.35); c.position.set(-200 + k * 120, 190 + k * 20, -650); scene.add(c);
  }

  // --- strada (vicino): asfalto bagnato, binari, marciapiedi, lampioni, alberi ---
  const asph = TEX.asphaltWet(); asph.repeat.set(30, 120);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(40, 400), new THREE.MeshBasicMaterial({ map: asph })); road.rotation.x = -Math.PI / 2; road.position.z = -120; scene.add(road);
  for (const x of [-1.5, 1.5, 3.5, 6.5]) {
    const rail = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.04, 400), emis('#5a5260')); rail.position.set(x - 1, 0.03, -120); scene.add(rail);
  }
  for (const sd of [-1, 1]) {
    const walk = new THREE.Mesh(new THREE.BoxGeometry(8, 0.3, 400), color('#5a5260')); walk.position.set(sd * 24, 0.15, -120); scene.add(walk);
    for (let i = 0; i < 9; i++) {
      const z = 20 - i * 25;
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.16, 7, 6), color('#3a3440')); pole.position.set(sd * 12, 3.5, z); scene.add(pole);
      const arm = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.15, 0.15), color('#3a3440')); arm.position.set(sd * 11, 7, z); scene.add(arm);
      const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.35, 0.6), emis('#fde680')); lamp.position.set(sd * 10, 6.8, z); scene.add(lamp);
      const pl = new THREE.PointLight(0xffc060, 1.5, 22, 1.5); pl.position.set(sd * 10, 6, z); scene.add(pl);
      addRefl(sd * 10, z, 1.0, 16, '#f4c63c');
      if (i % 2 === 0) {
        const tr = new THREE.Mesh(new THREE.IcosahedronGeometry(2.4, 1), color('#2e5424')); tr.position.set(sd * 22, 6.5, z - 12); tr.scale.y = 1.25; scene.add(tr);
        const tk = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.25, 4, 5), color('#3a1e1c')); tk.position.set(sd * 22, 2, z - 12); scene.add(tk);
      }
    }
  }
  // palazzi d'epoca ai lati della strada con finestre accese
  for (const sd of [-1, 1]) for (let i = 0; i < 8; i++) {
    const h = 18 + hash(i, sd, 5) * 8, z = 10 - i * 28;
    const b = new THREE.Mesh(new THREE.BoxGeometry(14, h, 26), glass(90 + i + sd * 10, 0.5, [4, 6]));
    b.position.set(sd * 36, h / 2, z); scene.add(b);
    for (let k = 0; k < 5; k++) if (hash(i, k, sd + 7) > 0.4) addRefl(sd * 21 - sd * k * 0.4, z - 10 + k * 5, 0.5, 14, hash(i, k, 3) > 0.5 ? '#b07414' : '#7a4a0c');
    const cor = new THREE.Mesh(new THREE.BoxGeometry(15, 0.8, 27), color('#a89ca8')); cor.position.set(sd * 36, h, z); scene.add(cor);
  }
  // tram giallo d'epoca
  const tram = new THREE.Group(); scene.add(tram);
  const body = new THREE.Mesh(new THREE.BoxGeometry(2.6, 2.8, 13), toon({ color: new THREE.Color('#f4c63c'), emissive: new THREE.Color('#7a4a0c') })); body.position.y = 1.9; tram.add(body);
  const band = new THREE.Mesh(new THREE.BoxGeometry(2.64, 0.5, 13.04), toon({ color: new THREE.Color('#fbf2dc'), emissive: new THREE.Color('#7a5a4a') })); band.position.y = 1.0; tram.add(band);
  const roof = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.4, 12.4), color('#5a5260')); roof.position.y = 3.5; tram.add(roof);
  for (let k = 0; k < 7; k++) for (const sd of [-1, 1]) {
    const w = new THREE.Mesh(new THREE.BoxGeometry(0.06, 1.0, 1.3), emis('#fde680')); w.position.set(sd * 1.32, 2.4, -5.2 + k * 1.75); tram.add(w);
  }
  const front = new THREE.Mesh(new THREE.BoxGeometry(1.8, 1.0, 0.06), emis('#fde680')); front.position.set(0, 2.4, 6.53); tram.add(front);
  for (const sd of [-1, 1]) { const hl = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.3, 0.1), emis('#ffffff')); hl.position.set(sd * 0.8, 0.9, 6.55); tram.add(hl); }
  const panto = new THREE.Mesh(new THREE.BoxGeometry(0.08, 2.2, 0.08), color('#3a3440')); panto.position.set(0, 4.7, 0); panto.rotation.x = 0.5; tram.add(panto);
  const wire = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.04, 400), color('#2a2030')); wire.position.set(1.5, 5.8, -120); scene.add(wire);
  tram.position.set(1.5, 0, -20);

  // riflessi: strisce verticali sul bagnato sotto ogni luce (e sotto le finestre del tram)
  const reflGroup = new THREE.Group(); scene.add(reflGroup);
  for (const [x, z, w, len, hex] of reflections) {
    for (let k = 0; k < 6; k++) {
      const seg = new THREE.Mesh(new THREE.PlaneGeometry(w * (1 - k * 0.1), len / 6 * 0.6), emis(hex));
      seg.rotation.x = -Math.PI / 2; seg.position.set(x, 0.05, z + 2 + k * (len / 6)); reflGroup.add(seg);
    }
  }
  const tramRefl = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 10), emis('#dca024')); tramRefl.rotation.x = -Math.PI / 2; scene.add(tramRefl);
  const people = [];
  for (let i = 0; i < 8; i++) { const w = walker(i + 30, 1); scene.add(w); people.push(w); }

  const keys = spec.camera || [
    { t: 0, eye: [-6, 1.4, 16], target: [1, 2.5, -4], mm: 30 },
    { t: 3, eye: [-5, 2.0, 12], target: [8, 70, -300], mm: 26 },
  ];
  return {
    scene, camera,
    post: { fogColor: [0.12, 0.16, 0.36], fogNear: 120, fogFar: 700, fogSteps: 4, fogMax: 0.45, sat: 1.2, ditherBias: 0.55, dither: 1.0 },
    update(t) {
      tram.position.z = -14 + t * 3.0;
      tramRefl.position.set(1.5, 0.04, tram.position.z + 8);
      for (const [i, w] of people.entries()) {
        const sd = i % 2 ? 1 : -1;
        w.position.set(sd * (22 + (i % 3)), 0.3, -10 - i * 9 + t * 1.2 * (i % 3 ? 1 : -1));
        w.rotation.y = (i % 3) ? 0 : Math.PI; w.userData.animate(t * 1.6 + i * 0.3);
      }
      applyCamera(camera, keys, t);
    },
  };
}

// SIRACUSA di giorno, anno 304 (video Santa Lucia): piazzetta con case di pietra chiara a tetto piatto,
// una casetta bassa al centro (Lucia salta fuori da dietro e si siede sul tetto), dietro le rovine di un tempio
// dorico, palme e agavi, un muretto (l'asinello sbircia da dietro). Cielo azzurro, sole forte.
// spec.foro = true: niente case, il tempio INTERO piu' vicino (piazza del processo, pezzo 3); spec.wall sposta il muretto.
// I personaggi sono sprite disegnati dal Python: spec.lucia = [{t, x, a, z}], spec.punti = {nome: [x, y, z]}.
import { skyDome, cloud, cloudBand, TEX, toon, hash, pixelTexture } from '../lib/pixel.js';
import { mat, color, shadowy } from '../lib/kit.js';
import { orbitTrack, applyOrbit } from '../lib/orbitcam.js';
import { walker } from '../lib/people.js';

const FACADE = -3.0;
export const LOW = { x: 0.5, w: 5.2, h: 3.4, d: 5.0 };          // casetta bassa (tetto piatto, z da -3 a -8)
export const WALL = { x: 5.3, h: 1.25, z: -1.2, w: 2.6 };       // muretto dell'asinello

export async function create(spec, { THREE, W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.5, 1500);
  const sunDir = new THREE.Vector3(-0.5, 0.6, 0.6).normalize();
  const sky = skyDome('azzurro', { sunDir, hor: 0.95, top: 0.5 });
  sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(0xdcefff, 0xc8a888, 1.75));     // ombre piu' chiare (11/12: troppo scure)
  const sun = new THREE.DirectionalLight(0xfff0d0, 1.35);
  sun.position.set(-50, 70, 60); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 35, bottom: -35, near: 1, far: 300 });
  scene.add(sun);

  const box = (w, h, d, m, x, y, z, parent = scene) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); parent.add(o); return o; };
  const stone = ['#f4e1cd', '#f9d180', '#ecac7e', '#b4d4ea', '#eaa65a', '#fff6ec', '#f4bcae'];
  const dark = color('#2a1c20');

  // ---- piazza lastricata
  const cob = pixelTexture(32, (x, y) => {                                         // lastricato chiaro a lastre
    const row = Math.floor(y / 8), off = (row % 2) * 8, gap = (y % 8 === 0) || ((x + off) % 16 === 0);
    return gap ? ['crema', 0.25] : ['crema', 0.6 + 0.12 * hash(Math.floor((x + off) / 16), row, 5) + (hash(x, y, 6) > 0.92 ? -0.1 : 0)];
  });
  cob.repeat.set(60, 20);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(240, 80), toon({ map: cob }));
  ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0, 10); ground.receiveShadow = true; scene.add(ground);
  const field = new THREE.Mesh(new THREE.PlaneGeometry(400, 300), color('#a0a83c'));
  field.rotation.x = -Math.PI / 2; field.position.set(0, -0.02, -170); scene.add(field);

  // ---- COLORE (11/12): tende a strisce, drappi, buganvillee, panni stesi, bancarella di frutta, anfore
  const stripes = (a, b) => pixelTexture(16, (x, y) => (Math.floor(x / 4) % 2 ? a : b));
  const awnings = [toon({ map: stripes(['salsa', 0.55], ['bianco', 0.95]) }), toon({ map: stripes(['maiolica', 0.5], ['bianco', 0.95]) }),
                   toon({ map: stripes(['oro', 0.55], ['bianco', 0.95]) }), toon({ map: stripes(['teal', 0.6], ['crema', 0.9]) })];
  const drapes = ['#d23424', '#336ba3', '#f4c63c', '#26797d', '#c2489a'].map(c => color(c));
  const bougM = [color('#c2489a'), color('#e46ab4'), color('#4c923e')];
  const bougainvillea = (parent, x, y, z, n, seed) => {
    for (let k = 0; k < n; k++) {
      const b = new THREE.Mesh(new THREE.DodecahedronGeometry(0.35 + hash(k, seed, 2) * 0.25, 0), bougM[k % 3]);
      b.position.set(x + (hash(k, seed, 3) - 0.5) * 1.6, y - k * 0.32, z); parent.add(b);
    }
  };

  // ---- case di pietra a due piani, tetto piatto con parapetto, balconi di ferro, persiane
  const house = (x, w, h, i) => {
    const g = new THREE.Group(); g.position.set(x, 0, FACADE - 4); scene.add(g);
    box(w, h, 8, color(stone[i % stone.length]), 0, h / 2, 0, g);
    box(w + 0.3, 0.4, 8.3, color('#d0af90'), 0, h + 0.2, 0, g);                    // cornicione
    box(w, 0.6, 0.3, color(stone[(i + 2) % stone.length]), 0, h + 0.7, 3.85, g);    // parapetto
    const cols = Math.max(2, Math.round(w / 2.6));
    for (let k = 0; k < cols; k++) {
      const wx = -w / 2 + (k + 0.5) * w / cols;
      if (k === Math.floor(cols / 2) && i % 2 === 0) {                              // portone
        box(1.3, 2.4, 0.15, color('#6e201c'), wx, 1.2, 4.02, g);
        box(1.6, 0.25, 0.3, color('#d0af90'), wx, 2.5, 4.08, g);
      } else {
        box(0.9, 1.4, 0.12, dark, wx, 1.6, 4.02, g);
        for (const s of [-1, 1]) box(0.45, 1.45, 0.12, color(i % 3 ? '#26797d' : '#336ba3'), wx + s * 0.68, 1.6, 4.05, g);
      }
      box(0.9, 1.5, 0.12, dark, wx, 4.4, 4.02, g);                                  // finestra del primo piano
      for (const s of [-1, 1]) box(0.45, 1.55, 0.12, color(i % 3 ? '#26797d' : '#336ba3'), wx + s * 0.68, 4.4, 4.05, g);
      if (hash(i, k, 3) > 0.4) {                                                    // balconcino di ferro
        box(1.6, 0.12, 0.7, color('#d0af90'), wx, 3.55, 4.35, g);
        box(1.6, 0.6, 0.06, color('#2a1c20'), wx, 3.9, 4.68, g);
        if (hash(i, k, 5) > 0.5) box(0.4, 0.4, 0.4, color('#d23424'), wx + 0.5, 3.85, 4.35, g);   // vaso di gerani
        if (hash(i, k, 8) > 0.45) box(1.1, 1.0, 0.05, drapes[(i + k) % drapes.length], wx, 3.2, 4.74, g);   // drappo colorato
      }
      if (!(k === Math.floor(cols / 2) && i % 2 === 0) && hash(i, k, 9) > 0.35) {                 // tenda a strisce
        const aw = box(1.9, 0.08, 1.1, awnings[(i + k) % awnings.length], wx, 2.62, 4.5, g); aw.rotation.x = 0.38;
      }
    }
    if (i % 3 === 1) bougainvillea(g, w / 2 - 0.7, h - 0.2, 4.25, 9, i);                       // buganvillea sull'angolo
    if (i % 4 === 2) {                                                                             // panni stesi
      box(w * 0.8, 0.03, 0.03, color('#2a1c20'), 0, 5.9, 4.9, g);
      for (let q = 0; q < 5; q++) box(0.5, 0.6 + hash(q, i, 4) * 0.3, 0.04, drapes[(q + i) % drapes.length], -w * 0.35 + q * w * 0.17, 5.55, 4.9, g);
    }
    return g;
  };
  const lowL = LOW.x - LOW.w / 2, lowR = LOW.x + LOW.w / 2;
  const foro = !!spec.foro;
  let xl = lowL, xr = lowR;
  if (!foro) for (let i = 0; i < 7; i++) { const w = 6 + hash(i, 1, 4) * 3; house(xl - w / 2, w, 6.2 + hash(i, 2, 4) * 1.6, i); xl -= w; }
  if (!foro) for (let i = 7; i < 14; i++) { const w = 6 + hash(i, 1, 4) * 3; house(xr + w / 2, w, 6.2 + hash(i, 2, 4) * 1.6, i); xr += w; }

  // ---- casetta bassa al centro (tetto piatto senza parapetto: Lucia si siede sul bordo)
  const L = LOW;
  if (!foro) {
  box(L.w, L.h, L.d, color('#feebb9'), L.x, L.h / 2, FACADE - L.d / 2);
  box(L.w + 0.3, 0.22, L.d + 0.3, color('#d0af90'), L.x, L.h + 0.11, FACADE - L.d / 2);
  box(1.2, 2.2, 0.15, color('#7d580e'), L.x - 1.2, 1.1, FACADE + 0.02);
  box(0.9, 1.0, 0.12, dark, L.x + 1.3, 1.9, FACADE + 0.02);
  for (const s of [-1, 1]) box(0.45, 1.05, 0.12, color('#26797d'), L.x + 1.3 + s * 0.68, 1.9, FACADE + 0.05);
  box(0.5, 0.5, 0.5, color('#d23424'), L.x + 2.0, L.h + 0.47, FACADE - 0.6);                  // vaso sul tetto
  const aw = box(1.7, 0.08, 0.9, awnings[1], L.x + 1.3, 2.62, FACADE + 0.4); aw.rotation.x = 0.4;   // tenda blu
  bougainvillea(scene, L.x - L.w / 2 + 0.4, L.h + 0.1, FACADE + 0.15, 8, 77);                      // buganvillea
  }
  if (!foro) {                                                                                   // vasi di fiori lungo le case
    const petals = [color('#d23424'), color('#e46ab4'), color('#f4dc3c'), color('#fff6ec')];
    for (let k = 0; k < 14; k++) {
      const x = -15 + k * 2.3 + hash(k, 1, 13) * 0.8;
      if (Math.abs(x - L.x) < L.w / 2 + 0.3 || Math.abs(x - WALL.x) < 1.6) continue;
      const v = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.2, 0.45, 7), color('#cc7c56')); v.position.set(x, 0.22, FACADE + 0.35); scene.add(v);
      const leaves = new THREE.Mesh(new THREE.DodecahedronGeometry(0.33, 0), color('#4c923e')); leaves.position.set(x, 0.6, FACADE + 0.35); scene.add(leaves);
      for (let q = 0; q < 3; q++) { const f = new THREE.Mesh(new THREE.DodecahedronGeometry(0.12, 0), petals[(k + q) % 4]); f.position.set(x + (q - 1) * 0.18, 0.78 + (q % 2) * 0.1, FACADE + 0.55); scene.add(f); }
    }
  }

  // ---- rovine del tempio dorico (dietro la casetta, si vedono sopra il tetto)
  const tz = foro ? -13 : -24, trav = color('#f1d3b5');
  // 12/12: tempio DIPINTO (come i templi antichi): colonne scanalate, greca sull'architrave, fregio blu e rosso,
  // frontone azzurro con statua d'oro e acroteri, vasi dipinti a figure
  const flute = pixelTexture(16, (x, y) => ['crema', (x % 4 === 0) ? 0.5 : (x % 4 === 1 ? 0.68 : 0.86)]);
  flute.repeat.set(4, 1);
  const colM = toon({ map: flute });
  const KEY = ['XXXXXXX.', '......X.', '.XXXX.X.', '.X..X.X.', '.X.XX.X.', '.X....X.', '.XXXXXX.', '........'];
  const meander = pixelTexture(16, (x, y) => KEY[y % 8][x % 8] === 'X' ? ['oro', 0.7] : ['maiolica', 0.35]);
  meander.repeat.set(12, 1);
  box(26, 1.2, 9, trav, 1, 0.6, tz);
  box(24, 0.6, 7.6, trav, 1, 1.5, tz);
  const hs = foro ? [7.5, 7.5, 7.5, 7.5, 7.5, 7.5, 7.5] : [7.5, 7.5, 5.2, 7.5, 3.0, 7.5, 6.0];
  for (let i = 0; i < 7; i++) {
    const x = -9.5 + i * 3.5, h = hs[i];
    const c = new THREE.Mesh(new THREE.CylinderGeometry(1.05, 1.25, h, 12), colM); c.position.set(x, 1.8 + h / 2, tz + 2.5); scene.add(c);
    if (h > 7) box(2.3, 0.5, 2.3, trav, x, 1.8 + h + 0.25, tz + 2.5);
  }
  if (foro) {                                                                                 // tempio intero: architrave, fregio, frontone
    const top = 1.8 + 7.5 + 0.5;
    box(23.5, 1.1, 2.6, trav, 1, top + 0.55, tz + 2.5);
    box(23.5, 0.9, 2.4, color('#ecac7e'), 1, top + 1.55, tz + 2.5);
    for (let i = 0; i < 12; i++) box(0.9, 0.7, 0.1, color('#1e4888'), -9.6 + i * 1.92, top + 1.55, tz + 3.72);   // triglifi blu
    for (let i = 0; i < 11; i++) box(0.9, 0.62, 0.08, color(i % 2 ? '#b01e1e' : '#d83424'), -8.64 + i * 1.92, top + 1.55, tz + 3.7);  // metope rosse
    const band = new THREE.Mesh(new THREE.BoxGeometry(23.5, 0.42, 0.06), toon({ map: meander }));
    band.position.set(1, top + 0.55, tz + 3.82); scene.add(band);                                // greca sull'architrave
    box(24.5, 0.35, 3.0, color('#d0af90'), 1, top + 2.15, tz + 2.5);
    const pg = new THREE.BufferGeometry();
    const yb = top + 2.33, yt = yb + 3.2, zf = tz + 3.9, zb = tz - 3.5;
    pg.setAttribute('position', new THREE.Float32BufferAttribute([
      -11.25, yb, zf, 13.25, yb, zf, 1, yt, zf,   -11.25, yb, zb, 1, yt, zb, 13.25, yb, zb,
      -11.25, yb, zf, 1, yt, zf, 1, yt, zb,   -11.25, yb, zf, 1, yt, zb, -11.25, yb, zb,
      13.25, yb, zf, 13.25, yb, zb, 1, yt, zb,   13.25, yb, zf, 1, yt, zb, 1, yt, zf], 3));
    pg.computeVertexNormals();
    scene.add(new THREE.Mesh(pg, trav));
    const tg = new THREE.BufferGeometry();                                                     // timpano azzurro
    tg.setAttribute('position', new THREE.Float32BufferAttribute([-9.9, yb + 0.3, zf + 0.04, 11.9, yb + 0.3, zf + 0.04, 1, yt - 0.55, zf + 0.04], 3));
    tg.computeVertexNormals(); scene.add(new THREE.Mesh(tg, color('#4a88c4')));
    const gold = color('#f4c63c');
    const stat = new THREE.Group(); stat.position.set(1, yb + 0.3, zf + 0.2); scene.add(stat);  // statua d'oro nel frontone
    const sb = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.55, 1.5, 6), gold); sb.position.y = 0.75; stat.add(sb);
    const sh = new THREE.Mesh(new THREE.DodecahedronGeometry(0.3, 0), gold); sh.position.y = 1.75; stat.add(sh);
    for (const s of [-1, 1]) { const fig = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.5, 0.2), gold); fig.position.set(s * 3.5, 0.3, 0); fig.rotation.z = s * 0.25; stat.add(fig); }
    for (const [x, y] of [[-11.1, yb + 0.35], [13.1, yb + 0.35], [1, yt + 0.3]]) {               // acroteri (palmette d'oro)
      const a = new THREE.Mesh(new THREE.ConeGeometry(0.45, 1.0, 5), gold); a.position.set(x, y + 0.3, zf - 0.2); scene.add(a);
    }
    for (const [x, z] of [[-12.6, tz + 6.4], [14.6, tz + 6.4]]) {                               // grandi vasi dipinti ai lati
      const v = new THREE.Group(); v.position.set(x, 0, z); scene.add(v);
      const body = new THREE.Mesh(new THREE.SphereGeometry(0.85, 9, 7), color('#1e4888')); body.scale.y = 1.25; body.position.y = 1.35; v.add(body);
      const stripe = new THREE.Mesh(new THREE.CylinderGeometry(0.87, 0.87, 0.35, 9), color('#f05a34')); stripe.position.y = 1.45; v.add(stripe);
      const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.38, 0.6, 9), color('#1e4888')); neck.position.y = 2.6; v.add(neck);
      const lip = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 0.15, 9), color('#f4c63c')); lip.position.y = 2.95; v.add(lip);
      const foot = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.55, 0.4, 9), color('#1e4888')); foot.position.y = 0.2; v.add(foot);
      for (const s of [-1, 1]) { const hd = new THREE.Mesh(new THREE.TorusGeometry(0.35, 0.08, 4, 8, Math.PI), color('#1e4888')); hd.position.set(s * 0.75, 2.45, 0); hd.rotation.z = s * Math.PI / 2; v.add(hd); }
    }
    box(9, 6, 8, color('#7d580e'), 1, 5.6, tz - 1.5);                                         // cella in ombra dietro le colonne
    for (let i = 0; i < 3; i++) { const h = 0.9 - i * 0.3; box(26 + (i + 1) * 1.5, h, 1.0, trav, 1, h / 2, tz + 5.0 + i * 1.0); }   // gradini
  } else box(10.5, 1.1, 2.4, trav, -6, 1.8 + 7.5 + 1.05, tz + 2.5);                           // pezzo di architrave
  if (!foro) for (let i = 0; i < 5; i++) box(1.4, 0.7, 1.4, trav, -11 + i * 6 + hash(i, 1, 7) * 2, 0.35, tz + 6.5 + hash(i, 2, 7) * 2);  // rocchi a terra

  // ---- palme e agavi
  const palm = (x, z, h) => {                       // palma folta: tronco curvo ad anelli, 14 fronde che ricadono, datteri
    const g = new THREE.Group(); g.position.set(x, 0, z); scene.add(g);
    const n = 9, bend = 0.9;
    let top = new THREE.Vector3();
    for (let k = 0; k < n; k++) {
      const u = k / n, r = 0.36 - u * 0.12;
      const seg = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.9, r, h / n + 0.05, 7), color(k % 2 ? '#8e4a28' : '#ad6434'));
      seg.position.set(bend * u * u, h * (k + 0.5) / n, 0); seg.rotation.z = -2 * bend * u / h * 2.2; g.add(seg);
      top.set(bend, h, 0);
    }
    const crown = new THREE.Mesh(new THREE.DodecahedronGeometry(0.45, 0), color('#2a5424')); crown.position.copy(top); g.add(crown);
    const greens = [color('#4e9a34'), color('#2e7c30'), color('#7cba44')];
    for (let k = 0; k < 14; k++) {
      const fr = new THREE.Group(); fr.position.copy(top); fr.rotation.y = k * 2 * Math.PI / 14 + (k % 2) * 0.2; g.add(fr);
      const lift = k % 2 ? 0.55 : 0.25, len = 2.6 + (k % 3) * 0.4;
      let px = 0, py = 0, ang = lift;
      for (let q = 0; q < 4; q++) {                  // 4 tratti sempre piu' inclinati verso il basso, sempre piu' stretti
        const L = len / 4, w = 0.85 - q * 0.17;
        const leaf = new THREE.Mesh(new THREE.BoxGeometry(L + 0.05, 0.06, w), greens[(k + q) % 3]);
        leaf.position.set(px + Math.cos(ang) * L / 2, py + Math.sin(ang) * L / 2, 0); leaf.rotation.z = ang; fr.add(leaf);
        px += Math.cos(ang) * L; py += Math.sin(ang) * L; ang -= 0.42;
      }
    }
    for (let k = 0; k < 5; k++) {                                                       // grappolo di datteri
      const d = new THREE.Mesh(new THREE.DodecahedronGeometry(0.13, 0), color('#d97a48'));
      d.position.set(top.x + Math.cos(k) * 0.35, top.y - 0.45 - (k % 2) * 0.15, Math.sin(k) * 0.35); g.add(d);
    }
  };
  if (!foro) palm(-6.5, -1.6, 7.5); palm(10.5, -1.8, 8.5); palm(-15, -1.5, 7);
  const cypress = (x, z, h) => {                    // cipresso: fuso verde scuro a due toni
    const c = new THREE.Mesh(new THREE.ConeGeometry(h * 0.16, h, 7), color('#25552b')); c.position.set(x, h / 2 + 0.4, z); scene.add(c);
    const c2 = new THREE.Mesh(new THREE.ConeGeometry(h * 0.12, h * 0.55, 7), color('#367331')); c2.position.set(x - h * 0.03, h * 0.62, z + h * 0.05); scene.add(c2);
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.15, 0.6, 5), color('#4b2c0f')); tr.position.set(x, 0.3, z); scene.add(tr);
  };
  // 12/12: chicche nel foro (meno vuoto): cipressi dietro il tempio, statua su piedistallo, rocchi, anfore
  if (foro) {
    for (const [x, z, h] of [[-17, -24, 9], [-14.5, -26, 11], [19, -24, 10], [21.5, -27, 8], [-22, -30, 8]]) cypress(x, z, h);
    palm(17, -8, 7.5);
    box(1.3, 1.4, 1.3, color('#feebb9'), 11.5, 0.7, -5.5);                                   // piedistallo
    const st = new THREE.Group(); st.position.set(11.5, 1.4, -5.5); scene.add(st);            // statua (toga)
    const tg = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.45, 1.6, 7), color('#f4e1cd')); tg.position.y = 0.8; st.add(tg);
    const hd = new THREE.Mesh(new THREE.DodecahedronGeometry(0.28, 0), color('#f4e1cd')); hd.position.y = 1.85; st.add(hd);
    const ar = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.18, 0.2), color('#f4e1cd')); ar.position.set(0.35, 1.35, 0.1); ar.rotation.z = 0.5; st.add(ar);
    for (const [x, z, r] of [[-15, -4.5, 0], [-13.4, -5.2, 0.6]]) {                           // rocchi di colonna caduti
      const d = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 1.1, 10), color('#feebb9')); d.position.set(x, 0.55, z); d.rotation.z = r ? 1.57 : 0; d.rotation.y = r; scene.add(d);
    }
    for (const [x, z] of [[13.2, -4.2], [13.9, -4.9]]) {                                       // anfore
      const a = new THREE.Mesh(new THREE.SphereGeometry(0.4, 7, 5), color('#c2562c')); a.scale.y = 1.4; a.position.set(x, 0.55, z); scene.add(a);
      const n = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.16, 0.35, 6), color('#c2562c')); n.position.set(x, 1.2, z); scene.add(n);
    }
  }

  for (const [x, z] of (foro ? [[-11, -2.1]] : [[-4.2, -2.3], [3.6, -2.2], [-11, -2.1]])) {
    const ag = new THREE.Group(); ag.position.set(x, 0, z); scene.add(ag);
    for (let k = 0; k < 6; k++) { const l = box(0.18, 1.2, 0.4, color('#76c1ae'), 0, 0.5, 0, ag); l.rotation.z = (k - 2.5) * 0.3; l.rotation.y = k; }
  }

  // ---- muretto (l'asinello sbircia da dietro) e gradini
  const Wl = Object.assign({}, WALL, spec.wall || {});
  box(Wl.w, Wl.h, 0.5, color('#d0af90'), Wl.x, Wl.h / 2, Wl.z);
  box(Wl.w + 0.2, 0.15, 0.6, color('#f1d3b5'), Wl.x, Wl.h + 0.07, Wl.z);

  const walkers = [];
  if (!foro) {
    const st = new THREE.Group(); st.position.set(-8.2, 0, -1.6); scene.add(st);              // bancarella di frutta
    box(2.6, 0.9, 1.1, color('#8e4a28'), 0, 0.45, 0, st);
    for (const sx of [-1.2, 1.2]) box(0.1, 2.3, 0.1, color('#4e2218'), sx, 1.15, -0.5, st);
    const can = box(2.9, 0.08, 1.5, awnings[0], 0, 2.35, -0.1, st); can.rotation.x = 0.25;
    const fruit = [color('#f05a34'), color('#f4dc3c'), color('#4c923e'), color('#d23424')];
    for (let q = 0; q < 4; q++) {
      box(0.55, 0.18, 0.7, color('#c98446'), -0.9 + q * 0.6, 0.98, 0.05, st);
      for (let r = 0; r < 4; r++) { const f = new THREE.Mesh(new THREE.DodecahedronGeometry(0.11, 0), fruit[q]); f.position.set(-1.05 + q * 0.6 + (r % 2) * 0.22, 1.12, -0.1 + Math.floor(r / 2) * 0.25); st.add(f); }
    }
    for (const [x, z, h] of [[-5.6, -2.2, 0.9], [-5.1, -2.4, 0.7], [8.4, -2.3, 0.95], [-12.4, -2.2, 0.8]]) {   // anfore
      const a = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.32, h, 8), color('#cc7c56')); a.position.set(x, h / 2, z); scene.add(a);
      const n = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.18, 0.18, 8), color('#a85a3e')); n.position.set(x, h + 0.09, z); scene.add(n);
    }
    for (let k = 0; k < 4; k++) {                                                                   // passanti sullo sfondo
      const w = walker(40 + k, 0.85); w.position.set(-14 + k * 8, 0, -2.4); w.rotation.y = k % 2 ? Math.PI / 2 : -Math.PI / 2;
      scene.add(w); walkers.push([w, k % 2 ? 1 : -1, -14 + k * 8]);
    }
  }

  // ---- ombre dei personaggi
  const shMat = new THREE.MeshBasicMaterial({ color: new THREE.Color('#ca8c43') });
  const mkShadow = () => { const s = new THREE.Mesh(new THREE.CircleGeometry(0.5, 16), shMat); s.rotation.x = -Math.PI / 2; s.userData.noNormals = true; scene.add(s); return s; };
  const lShadow = mkShadow();

  shadowy(scene);
  ground.castShadow = false; field.castShadow = false;
  for (let k = 0; k < 5; k++) {
    const c = cloud(THREE, 60 + k * 10, 14, 'bianco', k + 21, 0.75);
    c.position.set(-180 + k * 90, 60 + (k % 2) * 16, -280); scene.add(c);
  }
  const clouds = cloudBand(THREE, scene, { seed: 41 });

  const track = orbitTrack(spec.camera || [{ t: 0, target: [0, 4.6, 0], dist: 75, pitch: 3, yaw: 0, mm: 120 }]);
  const lk = spec.lucia || [{ t: 0, x: 0, a: 0, z: 0 }];
  const interp = (t, key) => {
    if (t <= lk[0].t) return lk[0][key] ?? 0;
    for (let i = 0; i < lk.length - 1; i++) if (t <= lk[i + 1].t) {
      const u = (t - lk[i].t) / (lk[i + 1].t - lk[i].t); return (lk[i][key] ?? 0) + ((lk[i + 1][key] ?? 0) - (lk[i][key] ?? 0)) * u;
    }
    return lk[lk.length - 1][key] ?? 0;
  };
  const punti = spec.punti || {};
  const vtmp = new THREE.Vector3();
  let lx = 0, la = 0, lz = 0;
  return {
    scene, camera,
    post: Object.assign({ fogColor: [0.75, 0.86, 0.95], fogNear: 90, fogFar: 500, fogSteps: 4, fogMax: 0.4,
                          sat: 1.2, ditherBias: 0.55, dither: 1.0 }, spec.post || {}),
    update(t) {
      clouds(t);
      for (const [w, dir, x0] of walkers) {                     // camminano avanti e indietro (periodo 30 s: niente scatti)
        const ph = ((t / 30 + (x0 + 14) / 32) % 1), u = ph < 0.5 ? ph * 2 : 2 - ph * 2;
        w.position.x = -15 + 30 * u; w.rotation.y = (ph < 0.5 ? 1 : -1) * Math.PI / 2;
        w.userData.animate(t * 1.6 + x0);
      }
      lx = interp(t, 'x'); la = interp(t, 'a'); lz = interp(t, 'z');
      const onRoof = la > 0.5 && lz > FACADE - L.d && lz < FACADE + 0.1 && Math.abs(lx - L.x) < L.w / 2;
      const ground0 = onRoof ? L.h + 0.23 : 0.02;
      lShadow.position.set(lx, ground0, lz);
      const k = Math.max(0.2, 1 - Math.max(0, la - (onRoof ? L.h : 0)) / 5);
      lShadow.scale.set(1.4 * k, 0.7 * k, 1);
      lShadow.visible = lz > FACADE - 0.2 || onRoof;
      applyOrbit(camera, track(t));
    },
    anchors() {
      const out = {};
      const pts = Object.assign({ piedi: [lx, la, lz], terra: [lx, 0, lz],
                                  tetto_dietro: [lx, L.h + 0.22, FACADE - L.d], tetto: [lx, L.h + 0.22, FACADE],
                                  muretto: [Wl.x, Wl.h + 0.14, Wl.z],
                                  muretto_sx: [Wl.x - Wl.w / 2, Wl.h, Wl.z], muretto_dx: [Wl.x + Wl.w / 2, Wl.h, Wl.z] }, punti);
      for (const [k, p] of Object.entries(pts)) {
        vtmp.set(...p).project(camera);
        out[k] = [(vtmp.x + 1) / 2 * W, (1 - vtmp.y) / 2 * H, 1];
      }
      return out;
    },
  };
}

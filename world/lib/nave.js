// NAVI DEL 1492 (PROVA, 13/12/2026, video "Columbus"): nave grande (Santa Maria) e caravella (Pinta, Niña), in codice.
// Low poly a facce piatte: scafo "a guscio" costruito per sezioni, castelli a prua e a poppa, alberi, pennoni, vele
// gonfie (piani curvi), poche sartie spesse (quelle sottili a 360x640 tremolano). Niente croci, scritte o stemmi.
// Uso: const n = ship(surf, {tipo: 'nao'|'caravella'}); scene.add(n.group); n.update(tau, P, fase)
// Unità in metri; la prua guarda verso +x; la linea di galleggiamento è y = 0.
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from './pixel.js';

const TAU = Math.PI * 2;

// guscio: stazioni lungo x, ogni stazione è una "U" dal parapetto sinistro alla chiglia al parapetto destro
function hull(L, B, D, { sheerBow = 1.1, sheerStern = 1.6, nx = 22, nu = 9 } = {}) {
  const pos = [], uv = [];
  const ring = [];
  for (let i = 0; i <= nx; i++) {
    const s = i / nx * 2 - 1;                                    // -1 poppa, +1 prua
    const half = s < 0 ? B / 2 * (1 - Math.pow(-s, 3.2) * 0.42)  // poppa larga e quasi piatta
      : B / 2 * Math.max(0.02, 1 - Math.pow(s, 1.7));            // prua che si stringe
    const top = (s < 0 ? sheerStern * s * s : sheerBow * s * s) + 0.9;   // insellatura: alto alle estremità
    const keel = -D * (1 - 0.35 * Math.pow(Math.abs(s), 2.5));
    const x = s * L / 2 + (s > 0 ? Math.pow(s, 3) * 0.6 : 0);    // prua slanciata in avanti
    const r = [];
    for (let j = 0; j <= nu; j++) {
      const a = j / nu * Math.PI;                                // 0 = parapetto sx, PI = parapetto dx
      const c = Math.cos(a), sn = Math.sin(a);
      const y = top + (keel - top) * Math.pow(sn, 0.8);
      const z = -c * half * (0.55 + 0.45 * Math.pow(1 - sn, 0.3)) * (1 + 0.12 * sn);   // pancia "a botte"
      r.push([x, y, z]);
    }
    ring.push(r);
  }
  for (let i = 0; i < nx; i++) for (let j = 0; j < nu; j++) {
    const a = ring[i][j], b = ring[i + 1][j], c = ring[i + 1][j + 1], d = ring[i][j + 1];
    pos.push(...a, ...b, ...c, ...a, ...c, ...d);
    const u0 = i / nx, u1 = (i + 1) / nx, v0 = a[1], v1 = d[1];
    uv.push(u0 * L, a[1], u1 * L, b[1], u1 * L, c[1], u0 * L, a[1], u1 * L, c[1], u0 * L, d[1]);
  }
  // specchio di poppa (chiude la prima stazione)
  const r0 = ring[0], cx = r0.reduce((s, p) => s + p[1], 0) / r0.length;
  for (let j = 0; j < nu; j++) {
    pos.push(r0[0][0], cx, 0, ...r0[j + 1], ...r0[j]);
    uv.push(0, cx, 0, r0[j + 1][1], 0, r0[j][1]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return { geo: g, ring };
}

// vela quadra gonfia: griglia curva (pancia verso prua), un po' più stretta in alto
function squareSail(w, h, belly) {
  const g = new THREE.PlaneGeometry(w, h, 6, 6), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i);
    const u = x / (w / 2), v = y / (h / 2);
    p.setX(i, x * (1 - 0.08 * (v + 1) / 2));
    p.setZ(i, belly * (1 - u * u) * (1 - 0.5 * v * v));
  }
  g.rotateY(Math.PI / 2);                                         // la pancia guarda +x (prua)
  g.computeVertexNormals();
  return g;
}

// vela latina (triangolo) appesa a un'antenna inclinata
function lateenSail(len, drop, belly) {
  const pos = [], n = 5;
  const uv = [];
  const P = (u, v) => {                                           // u lungo l'antenna, v verso il basso
    const x = -len / 2 + u * len, y = (u - 0.5) * len * 0.55 - v * drop * (1 - u);
    return [x, y, belly * Math.sin(Math.PI * u) * Math.sin(Math.PI * Math.min(1, v)) * (1 - u * 0.5)];
  };
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const a = P(i / n, j / n), b = P((i + 1) / n, j / n), c = P((i + 1) / n, (j + 1) / n), d = P(i / n, (j + 1) / n);
    pos.push(...a, ...b, ...c, ...a, ...c, ...d);
    const U = [[i / n, j / n], [(i + 1) / n, j / n], [(i + 1) / n, (j + 1) / n], [i / n, (j + 1) / n]];
    for (const k of [0, 1, 2, 0, 2, 3]) uv.push(0.15 + 0.7 * U[k][0], 1 - U[k][1]);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
}

function stick(a, b, r, mat) {                                    // cilindro da a a b
  const A = new THREE.Vector3(...a), Bv = new THREE.Vector3(...b), len = A.distanceTo(Bv);
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 5), mat);
  m.position.copy(A).add(Bv).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), Bv.clone().sub(A).normalize());
  m.castShadow = true; m.receiveShadow = true;
  return m;
}

export function ship(surf, { tipo = 'nao', seed = 1 } = {}) {
  const nao = tipo === 'nao';
  const L = nao ? 19 : 15, B = nao ? 6.4 : 4.8, D = nao ? 2.3 : 1.8;
  const group = new THREE.Group(), body = new THREE.Group(); group.add(body);
  const add = (m, cast = true) => { m.castShadow = cast; m.receiveShadow = true; body.add(m); return m; };

  const planks = pixelTexture(16, (x, y) => ['legno', (y % 4 === 3 ? 0.2 : 0.42) + 0.08 * (hash(Math.floor(x / 6), y >> 2, seed) - 0.5)]);
  planks.repeat.set(1 / 2.2, 1 / 1.2);
  const hullMat = surf({ map: planks, side: THREE.DoubleSide });
  const deckTex = pixelTexture(16, (x, y) => ['legno', (x % 4 === 3 ? 0.42 : 0.6) + 0.06 * (hash(x >> 2, Math.floor(y / 7), seed + 3) - 0.5)]);
  const deckMat = surf({ map: deckTex });
  const dark = surf({ color: new THREE.Color('#3a2214') });
  const wood = surf({ color: new THREE.Color('#7a4a26') });
  const band = surf({ color: new THREE.Color('#b0402a') });         // fascia di colore sotto il parapetto
  // vela di lino a teli; con croce = croce rossa "patente" (bracci che si allargano), simbolo storico delle vele del 1492
  const cloth = (x, y) => ['lino', (x % 8 === 7 ? 0.74 : 0.86) - (y % 8 === 7 ? 0.05 : 0)];
  const sailTex = pixelTexture(32, cloth);
  const crossTex = pixelTexture(32, (x, y) => {
    const dx = Math.abs(x - 15.5), dy = Math.abs(y - 15.5);
    const arm = (a, b) => a < 9.5 && b < 1.6 + a * 0.32;           // braccio lungo a, largo che cresce verso il bordo
    return (arm(dx, dy) || arm(dy, dx)) ? ['pomodoro', 0.42] : cloth(x, y);
  });
  const sailMat = surf({ map: sailTex, color: new THREE.Color('#fff4e0'), side: THREE.DoubleSide });
  const crossMat = surf({ map: crossTex, color: new THREE.Color('#fff4e0'), side: THREE.DoubleSide });

  const H = hull(L, B, D, nao ? {} : { sheerStern: 1.1, sheerBow: 0.8 });
  add(new THREE.Mesh(H.geo, hullMat));
  // ponte: un piano all'altezza del parapetto meno un po'
  const deckY = 0.55;
  const dk = new THREE.Mesh(new THREE.BoxGeometry(L * 0.86, 0.12, B * 0.82), deckMat);
  dk.position.set(-0.2, deckY, 0); add(dk, false);
  // fascia rossa lungo il parapetto (sottile, segue l'insellatura)
  for (const side of [-1, 1]) {
    const pts = H.ring.map(r => new THREE.Vector3(r[side < 0 ? 0 : r.length - 1][0], r[0][1] - 0.18, r[side < 0 ? 0 : r.length - 1][2] * 1.01));
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1], len = a.distanceTo(b);
      const m = new THREE.Mesh(new THREE.BoxGeometry(len, 0.16, 0.06), band);
      m.position.copy(a).add(b).multiplyScalar(0.5);
      m.rotation.set(0, -Math.atan2(b.z - a.z, b.x - a.x), Math.atan2(b.y - a.y, Math.hypot(b.x - a.x, b.z - a.z)));
      add(m, false);
    }
  }
  // castello di poppa (alto) e di prua (solo la nao)
  const castle = (x, w, h, d, y0) => {
    const c = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), hullMat); c.position.set(x, y0 + h / 2, 0); add(c);
    const top = new THREE.Mesh(new THREE.BoxGeometry(w + 0.1, 0.1, d + 0.1), deckMat); top.position.set(x, y0 + h + 0.05, 0); add(top, false);
    for (const s of [-1, 1]) {                                   // parapetto del castello
      const r = new THREE.Mesh(new THREE.BoxGeometry(w, 0.4, 0.1), dark); r.position.set(x, y0 + h + 0.25, s * d / 2); add(r);
    }
    const r = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.4, d), dark); r.position.set(x - w / 2, y0 + h + 0.25, 0); add(r);
  };
  castle(-L / 2 + (nao ? 2.4 : 1.8), nao ? 4.6 : 3.4, nao ? 1.9 : 1.3, B * 0.8, deckY);
  if (nao) castle(L / 2 - 2.4, 3.0, 1.3, B * 0.55, deckY + 0.6);
  // bompresso
  body.add(stick([L / 2 - 1, deckY + 1.2, 0], [L / 2 + 4.2, deckY + 3.0, 0], 0.12, wood));

  // alberi e vele
  const masts = nao
    ? [{ x: 0.6, h: 15, sails: [[7.2, 5.4, 4.6], [4.6, 2.8, 11.2]] },           // maestro: vela grande + gabbia
       { x: L / 2 - 3.6, h: 10, sails: [[4.4, 3.6, 4.2]] },                    // trinchetto
       { x: -L / 2 + 3.2, h: 9, lateen: [7, 4.2] }]                             // mezzana latina
    : [{ x: 1.4, h: 12, sails: [[6.0, 5.0, 4.0]] },
       { x: L / 2 - 3.2, h: 8.5, sails: [[3.6, 3.0, 3.6]] },
       { x: -L / 2 + 2.6, h: 7.5, lateen: [5.5, 3.4] }];
  const sails = [];
  for (const m of masts) {
    body.add(stick([m.x, deckY, 0], [m.x, deckY + m.h, 0], nao ? 0.22 : 0.18, wood));
    if (m === masts[0]) {                                          // coffa (cesto) in cima al maestro
      const cf = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.6, 0.7, 7), dark);
      cf.position.set(m.x, deckY + m.h * (nao ? 0.66 : 0.8), 0); add(cf);
    }
    for (const [w, h, y] of m.sails || []) {
      const yard = stick([m.x + 0.3, deckY + y + h / 2 + 0.1, -w / 2 - 0.5], [m.x + 0.3, deckY + y + h / 2 + 0.1, w / 2 + 0.5], 0.11, wood);
      body.add(yard);
      const s = new THREE.Mesh(squareSail(w, h, 1.0), w > 4 ? crossMat : sailMat);   // croce sulle vele grandi
      s.position.set(m.x + 0.4, deckY + y, 0); add(s, true); sails.push(s);
      // due scotte spesse dagli angoli bassi al bordo
      for (const z of [-1, 1]) body.add(stick([m.x + 0.6, deckY + y - h / 2, z * w * 0.46], [m.x - 1.5, deckY + 0.6, z * B * 0.42], 0.04, dark));
    }
    if (m.lateen) {                                               // antenna lungo lo scafo, pancia di lato
      const [len, drop] = m.lateen;
      const ant = new THREE.Group(); ant.position.set(m.x, deckY + m.h * 0.62, 0);
      ant.add(stick([-len / 2, -len * 0.27, 0], [len / 2, len * 0.27, 0], 0.09, wood));
      const s = new THREE.Mesh(lateenSail(len, drop, 0.7), crossMat); s.castShadow = true; s.receiveShadow = true; ant.add(s);
      body.add(ant); sails.push(s);
    }
    // sartie: 2 per lato, spesse, dalla testa d'albero al bordo
    for (const z of [-1, 1]) for (const dx of [-0.9, 0.9])
      body.add(stick([m.x, deckY + m.h * 0.88, 0], [m.x + dx, deckY + 0.5, z * B * 0.47], 0.035, dark));
  }
  // straglio dal maestro al bompresso
  body.add(stick([masts[0].x, deckY + masts[0].h * 0.95, 0], [L / 2 + 3.6, deckY + 2.7, 0], 0.04, dark));
  // barili e casse sul ponte
  const bar = surf({ color: new THREE.Color('#8a5426') });
  for (let i = 0; i < 5; i++) {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.8, 7), bar);
    b.position.set(-1.5 + i * 0.75 + hash(i, seed, 1) * 0.3, deckY + 0.46, (hash(i, seed, 2) > 0.5 ? 1 : -1) * B * 0.28); add(b);
  }
  const cr = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.7, 0.9), wood); cr.position.set(3.2, deckY + 0.41, -B * 0.25); add(cr);

  // dondolio periodico (P): rollio, beccheggio e su e giù; le vele "respirano" un poco
  function update(tau, P, phase = 0) {
    const a = TAU * (tau / P + phase);
    body.rotation.x = 0.035 * Math.sin(a);
    body.rotation.z = 0.02 * Math.sin(2 * a + 0.7);
    body.position.y = 0.18 * Math.sin(2 * a + 1.3);
    sails.forEach((s, i) => s.scale.set(1 + 0.06 * Math.sin(2 * a + i), 1, 1));
  }
  return { group, update, length: L, beam: B, deckY };
}

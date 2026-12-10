// ADDOBBI DI NATALE (PROVA, 10/12/2026) per la cucina del video pandoro vs panettone. Tutto in codice.
// Spunti: reference/natale/ (albero con luci gialle, palline rosse e oro, nastro dorato, stella; pacchi con fiocchi
// rossi; ghirlanda con lucine; stella di carta a 8 punte; corona con fiocco; candele). Niente scritte né marchi.
// LUCI VERE: le lucine sono piccole sfere accese (prendono il glow della finitura V3) e alcune PointLight calde
// illuminano davvero la stanza (userData.practical = 'lamp': le comanda la scheda luce del cielo, accese la sera).
// Le lucine "respirano" in modo periodico (periodo P del loop): primo e ultimo fotogramma uguali.
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash, RAMPS } from './pixel.js';

RAMPS.abete = ['#0a1a10', '#10281a', '#163822', '#1e4a2a', '#2a5e34', '#3c7440'];
const lam = (hex, o = {}) => new THREE.MeshLambertMaterial({ color: new THREE.Color(hex), ...o });
const glow = (hex) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex) });
const LUCE = '#ffd86a';                                     // giallo caldo delle lucine

function mesh(geo, mat, parent, x = 0, y = 0, z = 0, cast = true) {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; parent.add(m); return m;
}

// lampada vera: PointLight calda segnata come 'lamp' (forza = base * lampioni della scheda luce)
function lampada(parent, x, y, z, base = 3, dist = 3.5, hex = 0xffc860) {
  const L = new THREE.PointLight(hex, 0, dist, 1.8); L.position.set(x, y, z); L.userData = { practical: 'lamp', base }; parent.add(L); return L;
}

// ALBERO DI NATALE: abete a 7 palchi di rami con le punte frastagliate (non un cono liscio), puntale a stella,
// palline rosse, oro e argento, nastro dorato a spirale, 140 lucine gialle, 3 luci vere dentro.
export function albero(P = 8, h = 2.05) {
  const g = new THREE.Group(), anim = [];
  const needles = pixelTexture(16, (x, y) => ['abete', 0.45 + 0.3 * hash(x, y, 3) - (y % 3 === 0 ? 0.15 : 0)]);
  needles.repeat.set(4, 2);
  const green = lam('#ffffff', { map: needles });
  mesh(new THREE.CylinderGeometry(0.05, 0.07, 0.35, 8), lam('#5a3420'), g, 0, 0.175, 0);
  const N = 7, R0 = 0.68, base = 0.22, top = h - 0.12;
  const radiusAt = (y) => R0 * Math.max(0, (top - y) / (top - base));
  for (let i = 0; i < N; i++) {
    const y0 = base + (top - base) * i / N * 0.92, r = radiusAt(y0) * 1.02, hh = (top - base) / N * 1.7;
    const geo = new THREE.ConeGeometry(r, hh, 18, 2, true);
    const pos = geo.attributes.position;                                  // punte dei rami: bordo a zig-zag, irregolare
    for (let k = 0; k < pos.count; k++) {
      const yy = pos.getY(k);
      if (yy < -hh / 2 + 1e-4) {
        const a = Math.atan2(pos.getZ(k), pos.getX(k)), j = Math.round((a + Math.PI) / (2 * Math.PI) * 18);
        const f = (j % 2 ? 1.08 : 0.86) + 0.08 * (hash(j, i, 7) - 0.5);
        pos.setX(k, pos.getX(k) * f); pos.setZ(k, pos.getZ(k) * f); pos.setY(k, yy - (j % 2 ? 0.05 : 0));
      }
    }
    geo.computeVertexNormals();
    const c = mesh(geo, green, g, 0, y0 + hh / 2, 0); c.material.side = THREE.DoubleSide;
    c.rotation.y = i * 0.7;
  }
  // puntale: stella dorata a 5 punte che brilla
  const sh = new THREE.Shape();
  for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 0.045 : 0.11; i ? sh.lineTo(r * Math.cos(a), r * Math.sin(a)) : sh.moveTo(r * Math.cos(a), r * Math.sin(a)); }
  const star = mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.025, bevelEnabled: false }), glow('#ffe07a'), g, 0, h + 0.02, -0.012, false);
  // palline (rosse, oro, argento) e lucine sulla superficie, in posizioni fisse
  const pal = ['#b8141c', '#d8a030', '#b8141c', '#e8e4dc', '#9a0e16'];
  for (let i = 0; i < 46; i++) {
    const y = base + 0.1 + (top - base - 0.25) * hash(i, 1, 11), a = hash(i, 2, 11) * Math.PI * 2, r = radiusAt(y) * 0.86 + 0.02;
    const col = pal[i % pal.length];
    mesh(new THREE.SphereGeometry(0.032 + 0.012 * hash(i, 3, 11), 10, 8), lam(col, col === '#d8a030' || col === '#e8e4dc' ? { emissive: new THREE.Color('#3a2a10') } : {}), g,
      r * Math.cos(a), y, r * Math.sin(a));
  }
  // nastro dorato a spirale
  const pts = [];
  for (let i = 0; i <= 160; i++) { const u = i / 160, y = base + 0.1 + (top - base - 0.2) * u, a = u * Math.PI * 2 * 3.2; const r = radiusAt(y) * 0.9 + 0.03; pts.push(new THREE.Vector3(r * Math.cos(a), y, r * Math.sin(a))); }
  mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 220, 0.012, 4), lam('#e8b840', { emissive: new THREE.Color('#2a1c04') }), g);
  // lucine: 140 sfere accese che "respirano" a gruppi (periodo P), così la luce si muove ma il loop resta perfetto
  const bulbs = [];
  for (let i = 0; i < 140; i++) {
    const u = (i + 0.5) / 140, y = base + 0.05 + (top - base - 0.1) * u, a = u * Math.PI * 2 * 9 + hash(i, 4, 11) * 0.6, r = radiusAt(y) * 0.92 + 0.025;
    const m = mesh(new THREE.SphereGeometry(0.011, 6, 4), glow(LUCE), g, r * Math.cos(a), y, r * Math.sin(a), false);
    m.userData.noGlow = false; bulbs.push([m, i % 3]);
  }
  const Ls = [lampada(g, 0.0, 0.7, 0.25, 2.2), lampada(g, 0.15, 1.25, 0.2, 1.6), lampada(g, -0.1, 1.7, 0.15, 1.0)];
  Ls.forEach(L => { L.userData.base0 = L.userData.base; });
  const on = new THREE.Color(LUCE), dim = new THREE.Color('#b08030');
  anim.push((tt) => {
    for (const [m, grp] of bulbs) {
      const k = 0.5 + 0.5 * Math.cos(2 * Math.PI * (tt / P * 4 + grp / 3));      // 4 respiri per loop, 3 gruppi sfasati
      m.material.color.copy(dim).lerp(on, k > 0.35 ? 1 : 0.35);
    }
    // luce vera che pulsa: il rig della scheda luce rilegge userData.base a ogni fotogramma (dopo l'update),
    // quindi basta cambiare la base; ogni lampada segue il suo gruppo di lucine (4 respiri per loop, loop perfetto)
    Ls.forEach((L, j) => { L.userData.base = L.userData.base0 * (0.55 + 0.45 * (0.5 + 0.5 * Math.cos(2 * Math.PI * (tt / P * 4 + j / 3)))); });
  });
  g.userData.anim = anim;
  return g;
}

// PACCO REGALO: carta (kraft, rossa, bianca a quadretti) con nastro rosso incrociato e fiocco
export function pacco(w, h, d, carta = '#c8a070', nastro = '#b8141c') {
  const g = new THREE.Group();
  const paper = carta === 'quadretti'
    ? lam('#ffffff', { map: pixelTexture(16, (x, y) => (((x >> 2) + (y >> 2)) % 2) ? ['bianco', 0.75] : ['grigi', 0.55]) })
    : lam(carta);
  mesh(new THREE.BoxGeometry(w, h, d), paper, g, 0, h / 2, 0);
  const rib = lam(nastro);
  mesh(new THREE.BoxGeometry(w + 0.004, h + 0.004, 0.025), rib, g, 0, h / 2, 0);
  mesh(new THREE.BoxGeometry(0.025, h + 0.004, d + 0.004), rib, g, 0, h / 2, 0);
  for (const s of [-1, 1]) { const b = mesh(new THREE.TorusGeometry(0.028, 0.01, 6, 10), rib, g, s * 0.025, h + 0.02, 0); b.rotation.y = Math.PI / 2; b.rotation.z = s * 0.5; }
  return g;
}

// GHIRLANDA: festone di abete che pende tra due punti, con lucine gialle e fiocchi rossi
export function ghirlanda(a, b, sag = 0.18, n = 26, P = 8) {
  const g = new THREE.Group(), anim = [];
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), pts = [];
  for (let i = 0; i <= 40; i++) { const u = i / 40, p = A.clone().lerp(B, u); p.y -= sag * 4 * u * (1 - u); pts.push(p); }
  const curve = new THREE.CatmullRomCurve3(pts);
  const needles = pixelTexture(16, (x, y) => ['abete', 0.4 + 0.35 * hash(x, y, 5)]);
  needles.repeat.set(12, 1);
  mesh(new THREE.TubeGeometry(curve, 80, 0.05, 6), lam('#ffffff', { map: needles }), g);
  const bulbs = [];
  for (let i = 0; i < n; i++) { const p = curve.getPoint((i + 0.5) / n); bulbs.push(mesh(new THREE.SphereGeometry(0.012, 6, 4), glow(LUCE), g, p.x, p.y - 0.02, p.z + 0.04, false)); }
  for (const u of [0, 0.5, 1]) {
    const p = curve.getPoint(u), rib = lam('#a01018');
    for (const s of [-1, 1]) { const t = mesh(new THREE.TorusGeometry(0.045, 0.016, 6, 10), rib, g, p.x + s * 0.045, p.y, p.z + 0.05); t.rotation.z = s * 0.6; }
    for (const s of [-1, 1]) { const t = mesh(new THREE.BoxGeometry(0.03, 0.22, 0.01), rib, g, p.x + s * 0.03, p.y - 0.12, p.z + 0.05); t.rotation.z = s * 0.18; }
  }
  const on = new THREE.Color(LUCE), dim = new THREE.Color('#b08030');
  anim.push((tt) => bulbs.forEach((m, i) => m.material.color.copy(dim).lerp(on, (0.5 + 0.5 * Math.cos(2 * Math.PI * (tt / P * 4 + (i % 2) / 2))) > 0.35 ? 1 : 0.35)));
  g.userData.anim = anim;
  return g;
}

// STELLA DI CARTA A 8 PUNTE accesa (come nella reference del corridoio), appesa a un filo
export function stellaCarta(r = 0.22) {
  const g = new THREE.Group();
  const sh = new THREE.Shape();
  for (let i = 0; i < 16; i++) { const a = Math.PI / 2 + i * Math.PI / 8, rr = i % 2 ? r * 0.38 : r; i ? sh.lineTo(rr * Math.cos(a), rr * Math.sin(a)) : sh.moveTo(rr * Math.cos(a), rr * Math.sin(a)); }
  const st = mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.06, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.01, bevelSegments: 1 }), glow('#ffe6a8'), g, 0, 0, -0.03, false);
  mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.5, 4), lam('#3a3030'), g, 0, r + 0.25, 0, false);
  lampada(g, 0, 0, 0.15, 1.4, 2.5, 0xffd080);
  return g;
}

// CORONA d'abete con bacche rosse e fiocco rosso
export function corona(r = 0.17) {
  const g = new THREE.Group();
  const needles = pixelTexture(16, (x, y) => ['abete', 0.4 + 0.35 * hash(x, y, 9)]); needles.repeat.set(8, 1);
  mesh(new THREE.TorusGeometry(r, 0.05, 8, 28), lam('#ffffff', { map: needles }), g);
  for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2 + 0.2; mesh(new THREE.SphereGeometry(0.014, 6, 4), lam('#c01820'), g, (r + 0.02 * Math.sin(i * 3)) * Math.cos(a), (r + 0.02 * Math.sin(i * 3)) * Math.sin(a), 0.045); }
  const rib = lam('#a01018');
  for (const s of [-1, 1]) { const t = mesh(new THREE.TorusGeometry(0.05, 0.018, 6, 10), rib, g, s * 0.05, -r, 0.05); t.rotation.z = s * 0.5; }
  for (const s of [-1, 1]) { const t = mesh(new THREE.BoxGeometry(0.035, 0.2, 0.01), rib, g, s * 0.035, -r - 0.12, 0.05); t.rotation.z = s * 0.2; }
  return g;
}

// CANDELA accesa (fiammella + piccola luce vera)
export function candela(h = 0.14, r = 0.03) {
  const g = new THREE.Group();
  mesh(new THREE.CylinderGeometry(r, r, h, 12), lam('#f4ead6'), g, 0, h / 2, 0);
  mesh(new THREE.ConeGeometry(0.011, 0.04, 6), glow('#ffd060'), g, 0, h + 0.025, 0, false);
  lampada(g, 0, h + 0.06, 0, 0.5, 1.4, 0xffb850);
  return g;
}

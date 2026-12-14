// SCHEDA LUCE applicata a QUALSIASI luogo (stile v2, styles/lights.json passata in spec.light dal montaggio).
// - il sole del luogo (la prima DirectionalLight) prende colore, forza e direzione dalla scheda: lato e altezza
//   rispetto alla camera iniziale (stesso lato del disco nel cielo), front = verso la camera (+1) o controluce (-1);
// - le HemisphereLight prendono cielo/suolo/forza della scheda;
// - le "luci della città" segnate dai luoghi con userData.practical si accendono o spengono:
//     'lamp'     PointLight: forza = base * lampioni/30          (base = userData.base, predefinito 30)
//     'fountain' PointLight: forza = base * fontana/18
//     'window'   Mesh: accesa (colore originale) se l'estrazione per posizione < quota finestre, altrimenti spenta
// I luoghi segnano solo DOVE stanno le luci; QUANTO si accendono lo decide il cielo.
import * as THREE from '../vendor/three/three.module.js';

// L = scheda, oppure {timeline: [[t, scheda], ...]}: le schede si mescolano nel tempo (passaggi graduali tra orari)
const lerpL = (A, B, k) => {
  const o = {};
  for (const key of Object.keys(A)) {
    const a = A[key], b = B[key] ?? a;
    if (typeof a === 'number') o[key] = a + (b - a) * k;
    else if (typeof a === 'string' && a.startsWith('#')) o[key] = '#' + new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString();
    else if (Array.isArray(a)) o[key] = a.map((v, i) => v + (b[i] - v) * k);
    else o[key] = k < 0.5 ? a : b;
  }
  return o;
};
export function scheduleAt(L, t) {
  if (!L.timeline) return L;
  const tl = L.timeline;
  if (t <= tl[0][0]) return tl[0][1];
  for (let i = 0; i < tl.length - 1; i++) {
    const [t0, a] = tl[i], [t1, b] = tl[i + 1];
    if (t < t1) { let k = (t - t0) / (t1 - t0); k = k * k * (3 - 2 * k); return lerpL(a, b, k); }
  }
  return tl[tl.length - 1][1];
}

export function lightRig(place, L0, fwd = null) {
  let L = scheduleAt(L0, 0);
  const sun = []; const hemi = []; const prac = [];
  place.scene.traverse(o => {
    if (o.isDirectionalLight) sun.push(o);
    else if (o.isHemisphereLight) hemi.push(o);
    if (o.userData && o.userData.practical) prac.push(o);
  });
  let dir = null;
  const fill = new THREE.DirectionalLight(0xffffff, 0); fill.castShadow = false;
  place.scene.add(fill); place.scene.add(fill.target);
  const h01 = (v) => Math.abs(Math.sin(v.x * 12.9898 + v.y * 78.233 + v.z * 37.719) * 43758.5453) % 1;
  const winCol = new THREE.Color('#2a1018');
  prac.forEach(o => { if (o.userData.practical === 'window' && o.material) o.userData._lit = o.material.color.clone(); });
  let f0 = null;
  return (t = 0) => {
    L = scheduleAt(L0, t);
    // INTERNI: la luce entra dalla finestra (mai controluce pieno), è più morbida e meno satura; il cielo che entra
    // dalle finestre e il rimbalzo sulle pareti chiare schiariscono le ombre (luce indiretta)
    const inside = typeof place.interior === 'function' ? place.interior() : !!place.interior;
    if (inside && L.sun_i < 1.5) {                  // notte in casa: luna debole, fa tutto la lampada (calda)
      L = Object.assign({}, L, { hemi_i: L.hemi_i * 0.75, fill: 0.45, fill_col: '#ffd2a0', sun_i: L.sun_i * 0.6 });
    } else if (inside) {
      const warm = new THREE.Color(L.sun).lerp(new THREE.Color('#fff4e6'), 0.45);
      L = Object.assign({}, L, { front: Math.max(L.front ?? 0, 0.45), elev: Math.min(Math.max(L.elev, 18), 40),
        sun: '#' + warm.getHexString(), sun_i: L.sun_i * 0.85, hemi_i: L.hemi_i * 1.25 + 0.35,
        fill: L.fill * 1.6 + 0.2, fill_col: '#' + new THREE.Color(L.fill_col).lerp(new THREE.Color('#ffffff'), 0.4).getHexString() });
    }
    dir = null;
    if (!f0) { f0 = new THREE.Vector3(); if (fwd) f0.set(fwd[0], 0, fwd[1]); else place.camera.getWorldDirection(f0); f0.y = 0; f0.normalize(); }   // asse fissato al 1° fotogramma (o spec.sunFwd)
    if (!dir) {
      const f = f0.clone();
      const right = new THREE.Vector3().crossVectors(f, new THREE.Vector3(0, 1, 0)).normalize();
      const e = L.elev * Math.PI / 180;
      dir = right.multiplyScalar(L.side * Math.cos(e)).add(new THREE.Vector3(0, Math.sin(e), 0))
        .add(f.clone().multiplyScalar(-(L.front ?? -1) * Math.cos(e))).normalize();   // front +1 = luce dal lato camera
    }
    {                                               // riempimento: dal lato della camera, un po' dall'alto, senza ombre
      const cam = place.camera, f = new THREE.Vector3(); cam.getWorldDirection(f);
      fill.position.copy(cam.position).addScaledVector(f, -2).add(new THREE.Vector3(0, 3, 0));
      fill.target.position.copy(cam.position).addScaledVector(f, 6);
      fill.color.set(L.fill_col || L.sun); fill.intensity = L.fill || 0;
    }
    if (sun[0]) {
      const s = sun[0], tgt = s.target.position, d = s.position.distanceTo(tgt) || 20;
      s.position.copy(tgt).addScaledVector(dir, d); s.color.set(L.sun); s.intensity = L.sun_i;
      s.shadow.normalBias = 0.03; s.shadow.bias = -0.0005;                // niente "acne" d'ombra sul lupo
      s.shadow.radius = 1 + 5 * (L.shadow_soft ?? 0.5); s.shadow.blurSamples = 12;
      for (const o of sun.slice(1)) o.intensity = 0;
    }
    for (const h of hemi) { h.color.set(L.hemi_sky); h.groundColor.set(L.hemi_ground); h.intensity = L.hemi_i; }
    for (const o of prac) {
      const k = o.userData.practical, base = o.userData.base ?? (k === 'fountain' ? 18 : 30);
      if (k === 'lamp' && o.isLight) o.intensity = base * (L.lamps / 30);
      else if (k === 'fountain' && o.isLight) o.intensity = base * (L.fountain / 18);
      else if (k === 'window' && o.material) {
        const p = o.getWorldPosition(new THREE.Vector3());
        o.material.color.copy(h01(p) < L.windows + (L.windows > 0.2 ? (o.userData.bias || 0) : 0) ? o.userData._lit : (o.userData.dark ? new THREE.Color(o.userData.dark) : winCol));
      }
    }
  };
}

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

export function lightRig(place, L) {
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
  return () => {
    if (!dir) {                                     // direzione fissata una volta, sulla camera del primo fotogramma
      const cam = place.camera, f = new THREE.Vector3(); cam.getWorldDirection(f); f.y = 0; f.normalize();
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

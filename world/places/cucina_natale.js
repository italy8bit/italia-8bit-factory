// CUCINA DI NATALE (PROVA, 10/12/2026): la cucina approvata di interni.js NON viene modificata. Questo file la crea
// così com'è e cambia solo l'apparecchiatura della tavola per il video pandoro vs panettone:
// - toglie dalla tavola fruttiera, pane, bottiglia e bicchieri, e la sedia dietro (lì sta Alex) [PROPOSTA]
// - mette sulla tavola il pandoro (a sinistra) e il panettone (a destra), interi; oppure il piatto con la fetta.
// spec.table = 'dolci' | 'piatto' | 'vuota'; spec.hideFg = true nasconde tavola e dolci (serve a calcolare cosa sta
// DAVANTI ad Alex: regola della profondità, Bibbia 2.12). spec.shots come in interni.js.
import * as THREE from '../vendor/three/three.module.js';
import { create as cucina } from './interni.js';
import * as D from '../lib/dolci.js';

export const TAVOLA = { x: -0.95, z: -1.2, w: 1.1, d: 0.8, y: 0.77 };

export async function create(spec, ctx) {
  const P = await cucina(Object.assign({}, spec, { room: 'cucina' }), ctx);
  const { x, z, w, d, y } = TAVOLA;
  const fg = [], hide = [];
  const v = new THREE.Vector3();
  P.scene.updateMatrixWorld(true);
  P.scene.traverse(o => {
    if (!o.isMesh) return;
    o.getWorldPosition(v);
    const inTable = Math.abs(v.x - x) < w / 2 + 0.06 && Math.abs(v.z - z) < d / 2 + 0.06;
    if (inTable && v.y > y + 0.012 && v.y < 1.3) hide.push(o);                        // oggetti sulla tavola
    else if (inTable && v.y <= y + 0.012) fg.push(o);                                 // tavola, tovaglia, gambe
    else if (Math.hypot(v.x + 0.2, v.z + 1.25) < 0.35 && v.y < 1.1) hide.push(o);   // sedia a destra (copriva Alex)
    else if (Math.abs(v.x - x) < 0.3 && v.z < z - d / 2 - 0.2 && v.z > z - d / 2 - 0.75 && v.y < 1.1) hide.push(o);   // sedia dietro
  });
  hide.forEach(o => { o.visible = false; });
  const T = D.textures();
  const top = new THREE.Group(); top.position.set(x, y, z); P.scene.add(top);
  const mode = spec.table || 'dolci';
  if (mode === 'dolci') {
    const pd = D.pandoro(T, { clear: false }); pd.position.set(-0.28, 0, 0.05); pd.rotation.y = 0.2; top.add(pd);
    const pt = D.panettone(T, { clear: false, inclusions: false }); pt.position.set(0.28, 0, 0.05); top.add(pt);
  }
  if (mode === 'piatto') {
    const g = new THREE.Group(); g.add(D.piatto(T, 0.14));
    const len = Math.PI * 2 / 9, wd = D.panettone(T, { phi0: 0, len, clear: false, inclusions: false });
    const lay = new THREE.Group(); lay.add(wd); wd.rotation.x = Math.PI / 2; lay.position.set(-0.075, 0.012, -0.035); lay.rotation.y = 0.35; g.add(lay);
    const c = D.canditi(T, 16, 0.016); c.position.set(0.085, 0.01, 0.05); g.add(c);
    g.position.set(0, 0, 0.12); top.add(g);
  }
  top.traverse(o => { if (o.isMesh) { o.castShadow = true; fg.push(o); } });
  if (spec.hideFg) fg.forEach(o => { o.visible = false; });
  return P;
}

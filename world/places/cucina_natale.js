// CUCINA DI NATALE (PROVA, 10/12/2026): la cucina approvata di interni.js NON viene modificata. Questo file la crea
// così com'è e cambia solo l'allestimento per il video pandoro vs panettone (indicazioni di Giulio del 10/12):
// - dalla tavola toglie fruttiera, pane, bottiglia, bicchieri e la vecchia tovaglia; toglie due sedie (dietro e a destra);
// - TOVAGLIA nuova appoggiata sul tavolo che scende sulle gambe fino a 1/3 della loro altezza, quadretti 2x più piccoli;
// - sulla tavola pandoro (sx) e panettone (dx), ingombro 20 x 20 cm; oppure il piatto 3D con la fetta e i canditi;
// - ADDOBBI (reference/natale/): albero con lucine gialle e luci vere, pacchi, ghirlanda, stella di carta, corona, candele.
// spec.table = 'dolci' | 'piatto' | 'vuota'; spec.hideFg = true nasconde tavola, tovaglia e dolci (serve a calcolare cosa
// sta DAVANTI ad Alex: regola della profondità, Bibbia 2.12). spec.addobbi = false li toglie. spec.shots come in interni.js.
import * as THREE from '../vendor/three/three.module.js';
import { create as cucina } from './interni.js';
import { pixelTexture } from '../lib/pixel.js';
import * as D from '../lib/dolci.js';
import * as N from '../lib/natale.js';

export const TAVOLA = { x: -0.95, z: -1.2, w: 1.1, d: 0.8, y: 0.77, legs: 0.76 };

export async function create(spec, ctx) {
  const P = await cucina(Object.assign({}, spec, { room: 'cucina' }), ctx);
  const PER = spec.loop_period || 8;
  const { x, z, w, d, y } = TAVOLA;
  const fg = [], hide = [];
  const v = new THREE.Vector3();
  P.scene.updateMatrixWorld(true);
  P.scene.traverse(o => {
    if (!o.isMesh) return;
    o.getWorldPosition(v);
    const inTable = Math.abs(v.x - x) < w / 2 + 0.06 && Math.abs(v.z - z) < d / 2 + 0.06;
    const pr = o.geometry && o.geometry.parameters;
    const oldCloth = inTable && pr && (pr.height === 0.01 || pr.height === 0.16);
    if (oldCloth) hide.push(o);                                                       // vecchia tovaglia
    else if (inTable && v.y > y + 0.012 && v.y < 1.3) hide.push(o);                   // oggetti sulla tavola
    else if (inTable && v.y <= y + 0.012) fg.push(o);                                 // tavola e gambe
    else if (Math.hypot(v.x + 0.2, v.z + 1.25) < 0.35 && v.y < 1.1) hide.push(o);     // sedia a destra (copriva Alex)
    else if (Math.abs(v.x - x) < 0.3 && v.z < z - d / 2 - 0.2 && v.z > z - d / 2 - 0.75 && v.y < 1.1) hide.push(o);   // sedia dietro
  });
  hide.forEach(o => { o.visible = false; });

  // TOVAGLIA: piano + 4 lembi che scendono di 1/3 delle gambe; quadretti rosso-bianco 2x più piccoli di prima
  const drop = TAVOLA.legs / 3, ov = 0.05;
  const chk = (rx, ry) => { const t = pixelTexture(16, (a, b) => (((a >> 2) + (b >> 2)) % 2) ? ['pomodoro', 0.5] : ['bianco', 0.78]); t.repeat.set(rx, ry); return t; };
  const cloth = new THREE.Group(); cloth.position.set(x, 0, z); P.scene.add(cloth);
  const cw = w + 2 * ov, cd = d + 2 * ov, sq = (w + 0.08) / 2 / 4 / 2;               // lato di un quadretto (metà di prima)
  const put = (geo, tex, px, py, pz) => { const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: tex })); m.position.set(px, py, pz); m.castShadow = m.receiveShadow = true; cloth.add(m); fg.push(m); return m; };
  put(new THREE.BoxGeometry(cw, 0.008, cd), chk(cw / (4 * sq), cd / (4 * sq)), 0, y + 0.004, 0);
  for (const s of [-1, 1]) {
    put(new THREE.BoxGeometry(cw, drop, 0.006), chk(cw / (4 * sq), drop / (4 * sq)), 0, y - drop / 2 + 0.008, s * cd / 2);
    put(new THREE.BoxGeometry(0.006, drop, cd), chk(cd / (4 * sq), drop / (4 * sq)), s * cw / 2, y - drop / 2 + 0.008, 0);
  }

  const T = D.textures();
  const top = new THREE.Group(); top.position.set(x, y + 0.008, z); P.scene.add(top);
  const mode = spec.table || 'dolci';
  if (mode === 'dolci') {
    const pd = D.pandoro(T, { clear: false }); pd.position.set(-0.26, 0, 0.06); pd.rotation.y = 0.2; top.add(pd);
    const pt = D.panettone(T, { clear: false, inclusions: false }); pt.position.set(0.26, 0, 0.06); top.add(pt);
  }
  if (mode === 'piatto') {
    const g = new THREE.Group(); g.add(D.piatto(T, 0.13));
    const len = Math.PI * 2 / 10, wd = D.panettone(T, { phi0: 0, len, clear: false, inclusions: false });
    const lay = new THREE.Group(); lay.add(wd); wd.rotation.x = Math.PI / 2; lay.position.set(-0.07, 0.0095, -0.04); lay.rotation.y = 0.35; g.add(lay);
    const c = D.canditi(T, 9, 0.022); c.position.set(0.075, 0.014, 0.05); g.add(c);
    g.position.set(0, 0, 0.12); top.add(g);
  }
  top.traverse(o => { if (o.isMesh) { o.castShadow = true; fg.push(o); } });
  if (spec.hideFg) fg.forEach(o => { o.visible = false; });

  // ADDOBBI (senza esagerare: albero, pacchi, ghirlanda, una stella, una corona, due candele)
  const anims = [];
  if (spec.addobbi !== false) {
    const tree = N.albero(PER); tree.position.set(0.4, 0, -2.5); P.scene.add(tree); anims.push(...tree.userData.anim);
    const doni = [[0.05, -2.0, 0.26, 0.2, 0.22, '#c8a070', 0.3], [0.42, -1.95, 0.22, 0.16, 0.2, '#b8141c', -0.2], [0.75, -2.15, 0.3, 0.24, 0.24, 'quadretti', 0.5],
                  [0.25, -2.25, 0.2, 0.3, 0.2, '#e8e0d0', 0.1], [0.9, -2.55, 0.24, 0.18, 0.22, '#c8a070', -0.4]];
    for (const [px, pz, a, h, b, carta, r] of doni) { const p = N.pacco(a, h, b, carta, carta === '#b8141c' ? '#e8c050' : '#b8141c'); p.position.set(px, 0, pz); p.rotation.y = r; P.scene.add(p); }
    const Z0 = -4.0;
    for (const [a, b] of [[[-2.2, 2.78, Z0 + 0.12], [0, 2.78, Z0 + 0.12]], [[0, 2.78, Z0 + 0.12], [2.2, 2.78, Z0 + 0.12]]]) {
      const gh = N.ghirlanda(a, b, 0.2, 18, PER); P.scene.add(gh); anims.push(...gh.userData.anim);
    }
    const st = N.stellaCarta(0.2); st.position.set(-1.75, 2.42, -3.45); P.scene.add(st);
    const co = N.corona(0.16); co.position.set(1.0, 2.3, Z0 + 0.1); P.scene.add(co);
    for (const [cx, h] of [[-0.62, 0.16], [-0.5, 0.12]]) { const c = N.candela(h); c.position.set(cx, 0.98, Z0 + 0.42); P.scene.add(c); }
  }
  const up = P.update;
  P.update = (t, tau) => { up(t, tau); const tt = ((tau % PER) + PER) % PER; anims.forEach(f => f(tt)); };
  return P;
}

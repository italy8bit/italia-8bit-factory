// "In piazza": un solo piano sequenza di 24 secondi con otto movimenti di camera, uno dentro l'altro. La regia sta in regie/piazza.json.
// Il giro si chiude da solo: l'impasto lanciato in aria copre la luna, ricade sul dito del pizzaiolo e si riparte.
import * as E from '/js/elementi/tutti.js';
import { T } from '/js/forme.js';
import { Camera, chiavi, tra, curva, mix, mix3, clamp } from '/js/palco.js';
const V = new T.Vector3(), dove = (m, n) => { m.radice.updateMatrixWorld(true); m.nodi[n].getWorldPosition(V); return [V.x, V.y, V.z]; }, passa = (t, a, b, e = 'dolce') => curva[e](tra(t, a, b)), G = Math.PI / 180;
const D = 24, PZ = [-6.4, 3.2], TV = [4.4, 8.8], SP = [12.5, 4.6], TU = [18.2, 4.6], ALTO = [-6.64, 4.4, 3.67];      // pizzaiolo, tavola, sottoportico, turista, punto piu' alto dell'impasto
/** Lo scooter gira attorno alla fontana (0 gradi = sud, 90 = est) e frena davanti al vigile. */
const giroS = t => t < 5.5 ? 50 - 55 * (5.5 - t) : 50 + 20 * (1 - Math.pow(1 - clamp((t - 5.5) / .727), 2)), scoo = (t, avanti = 0) => { const a = giroS(t) * G; return [4.6 * Math.sin(a) + avanti * Math.cos(a), 0, 4.6 * Math.cos(a) - avanti * Math.sin(a)]; };
const W0 = 1.9 * Math.tan(37 * G), dv = t => mix(1.9, 7.6, passa(t, 15.95, 18.7, 'dolce'));                          // vertigine: distanza x larghezza = sempre uguale
const orb = (t, a, r, y, fov) => ({ t, pos: [PZ[0] + r * Math.sin(a * G), y, PZ[1] + r * Math.cos(a * G)], guarda: [PZ[0], 1.52, PZ[1]], fov });
const sopra = (t, h, a, e, fov) => ({ t, pos: [TV[0] - e * Math.sin(a * G), h, TV[1] - e * Math.cos(a * G)], guarda: [TV[0], .8, TV[1]], fov });
const K = [
  { t: 0, pos: [-4.9, 1.75, 5.3], guarda: ALTO, fov: 36 }, { t: .5, pos: [-4.7, 1.64, 5.26], guarda: [-6.6, 3.55, 3.62], fov: 37 }, { ...orb(1, 48, 2.6, 1.5, 38.5), guarda: [-6.5, 1.7, 3.4] }, orb(1.7, 84, 2.6, 1.42, 40.5), orb(2.3, 118, 2.62, 1.42, 43),       // 1 orbita
  { ...orb(2.75, 157, 2.5, 1.42, 49), guarda: [-5.6, 1.35, 2.0] }, { t: 3.2, pos: [-5.62, 1.36, 1.15], guarda: [-4.4, 1.1, 1.2], fov: 55 }, { t: 3.6, pos: [-5.5, 1.28, 2.55], guarda: [-3.7, 1.05, 2.7], fov: 55 }, { t: 4.0, pos: [-4.75, 1.18, 5.1], guarda: [-2.4, 1, 3.9], fov: 54 }, { t: 4.4, pos: [-2.2, 1.08, 7.45], guarda: [-.8, 1, 4.5], fov: 52 }, { t: 4.8, pos: [1.15, 1.05, 7.85], guarda: [.9, 1, 4.5], fov: 51 }, { t: 5.2, pos: [3.05, 1.2, 7.1], guarda: [2.5, 1, 3.8], fov: 50 }, { t: 5.6, pos: [4.25, 1.5, 6.0], guarda: [3.8, 1.1, 2.6], fov: 47 },   // 2 insegue
  { t: 6.05, pos: [4.75, 1.72, 5.45], guarda: [4.68, 1.24, -1.9], fov: 49 }, { t: 6.55, pos: [4.78, 1.7, 5.1], guarda: [4.72, 1.26, -1.9], fov: 48 }, { t: 7.0, pos: [4.75, 1.56, 4.6], guarda: [4.78, 1.38, 7.0], fov: 43 }, { t: 7.85, pos: [4.74, 1.52, 4.5], guarda: [4.78, 1.36, 7.0], fov: 43 },   // 3 schiaffo
  { t: 8.7, pos: [4.3, 4.3, 3.5], guarda: [4.6, 1.3, 7.6], fov: 47 }, { t: 9.6, pos: [3.9, 8.8, 3.8], guarda: [4.4, .9, 8.4], fov: 50 }, sopra(10.5, 10.2, 8, 1.5, 47),                                        // 4 gru
  sopra(11.3, 7.9, 46, .8, 45), sopra(12.1, 6.1, 88, .55, 45), sopra(12.85, 4.8, 121, .5, 46),                                                                                                       // 5 dall'alto
  { t: 13.25, pos: [4.95, 3.7, 8.0], guarda: [9.4, 1.4, 5.7], fov: 50 }, { t: 13.65, pos: [6.5, 2.6, 6.4], guarda: [12, 1.75, 4.7], fov: 56 }, { t: 14.15, pos: [9.0, 1.86, 5.0], guarda: [14.5, 1.7, 4.6], fov: 60 }, { t: 14.9, pos: [13.0, 1.66, 4.6], guarda: [18.2, 1.45, 4.6], fov: 66 }, { t: 15.6, pos: [16.15, 1.5, 4.6], guarda: [18.2, 1.32, 4.6], fov: 73 },   // 6 attraversa
];
const VOLO = [{ t: 18.8, pos: [10.6, 1.5, 4.6], guarda: [18.2, 1.32, 4.6], fov: 21.6 }, { t: 19.3, pos: [14.9, 1.9, 5.15], guarda: [18.2, 1.42, 4.6], fov: 42 }, { t: 19.8, pos: [18.5, 3.1, 8.3], guarda: [18.2, 1.6, 4.6], fov: 53 }, { t: 20.3, pos: [23.4, 5.4, 8.6], guarda: [17.0, 2.4, 4.4], fov: 54 }, { t: 20.95, pos: [26.0, 9.8, 5.0], guarda: [8, 3.4, -.5], fov: 53 }, { t: 21.65, pos: [19.6, 14.0, 1.2], guarda: [1.5, 4.0, -7.5], fov: 54 }, { t: 22.3, pos: [9.6, 12.4, 1.0], guarda: [-4.0, 2.4, -1.5], fov: 55 }, { t: 22.9, pos: [1.2, 7.4, 3.6], guarda: [-6.2, 1.7, 2.9], fov: 50 }, { t: 23.4, pos: [-3.4, 3.0, 5.6], guarda: [-6.6, 2.35, 3.55], fov: 43 }, { t: D, pos: K[0].pos, guarda: ALTO, fov: 36 }, { t: D + .5, pos: K[1].pos, guarda: K[1].guarda, fov: 37 }];
const PRIMA = VOLO.slice(-4, -2).map(k => ({ ...k, t: k.t - D }));
/** La camera in ogni istante. */
export function occhio(t) {
  if (t >= 18.8) return Camera.percorso(VOLO, t);
  if (t > 15.6) { const d = dv(t), a = passa(t, 15.6, 15.95), q = { pos: [TU[0] - d, 1.5, TU[1]], guarda: [TU[0], 1.32, TU[1]], fov: 2 * Math.atan(W0 / d) / G }; return a < 1 ? Camera.carrello(Camera.percorso([...PRIMA, ...K], t), q, a, 'lineare') : q; }
  const c = { rullio: 0, ...Camera.percorso([...PRIMA, ...K], t) }, w = passa(t, 2.4, 2.85) - passa(t, 5.5, 6.05);
  if (w > 0) { const s = scoo(t, .3); c.guarda = mix3(c.guarda, [s[0], mix(1.02, 1.2, passa(t, 3.2, 4.2)), s[2]], w); }                                // l'occhio resta agganciato allo scooter
  if (t > 6.55 && t < 7.05) { const u = curva.dolce(tra(t, 6.55, 6.95)), b = u + .03 * Math.sin(tra(t, 6.85, 7.05) * Math.PI), y = mix(-.5, 179.3, b) * G; c.guarda = [c.pos[0] + 3 * Math.sin(y), mix(1.5, 1.4, u), c.pos[2] - 3 * Math.cos(y)]; }      // colpo di frusta: mezzo giro in 12 fotogrammi
  return c;
}
export const scene = {
  piazza: { durata: D, prepara(p) {
    const casa = (x, z, ry, o) => p.metti(E.casa({ w: 5.4, d: 4.4, fianchi: true, fiori: false, ...o }), { x, z, ry }), O = Math.PI / 2;
    // --- la piazza: chiesa a nord, case attorno, sottoportico a est che porta sul mare
    const ch = p.metti(E.chiesa(), { x: 1.6, z: -16.5 }); casa(-7.6, -15.4, 0, { muro: 'verde', infissi: 'bianco', piani: 2, seme: 4, porta: 1 }); casa(8.4, -15.4, 0, { muro: 'rosso', infissi: 'bianco', coperto: 'bianco', tipo: 'piatto', piani: 3, seme: 6 });
    casa(-13.2, -8.4, O, { muro: 'rosso', infissi: 'verde', piani: 3, seme: 9, tipo: 'piatto', coperto: 'bianco', balconi: [[1, 0]] }); casa(-13.2, -2.4, O, { muro: 'bianco', infissi: 'verde', piani: 2, seme: 3, balconi: [[1, 1]], fiori: true }); casa(-13.2, 3.8, O, { muro: 'verde', infissi: 'rosso', piani: 3, seme: 12, tipo: 'padiglione' }); casa(-13.2, 10, O, { muro: 'bianco', infissi: 'rosso', piani: 2, seme: 21 });
    casa(13.0, -8.6, -O, { muro: 'verde', infissi: 'bianco', piani: 3, seme: 15, tipo: 'piatto', coperto: 'rosso' }); casa(13.0, -2.4, -O, { muro: 'rosso', infissi: 'bianco', piani: 2, seme: 17 }); casa(13.0, 11.0, -O, { muro: 'verde', infissi: 'bianco', piani: 2, seme: 27 });
    casa(-7.6, 15.6, Math.PI, { muro: 'rosso', infissi: 'verde', piani: 3, seme: 31, tipo: 'piatto', coperto: 'bianco' }); casa(-1.6, 15.6, Math.PI, { muro: 'bianco', infissi: 'verde', piani: 2, seme: 33, balconi: [[1, 0]], fiori: true }); casa(4.4, 15.6, Math.PI, { muro: 'verde', infissi: 'rosso', piani: 3, seme: 35, balconi: [[1, 1]] });
    const so = p.metti(E.sottoportico(), { x: SP[0], z: SP[1], ry: O }), fo = p.metti(E.fontana(), {}), fr = p.metti(E.forno(), { x: -8.9, z: 1.7, ry: O + .12 }), tv = p.metti(E.tavolata({ fase: .4 }), { x: TV[0], z: TV[1] });
    const lu = [[[-11, 6.6, -6.5], [10.8, 6.8, -6.5]], [[-11, 6.4, .6], [10.8, 6.6, .4]], [[-11, 6.8, 10.6], [10.8, 6.4, 10.2]]].map(([da, a], i) => p.metti(E.luminarie({ da, a, passo: 1.15, r: .14, fase: i }))), LA = [[-1.6, 9.4], [8.6, -4.4], [-8.4, -5.6]].map(([x, z]) => p.metti(E.lampione(), { x, z }));
    // --- fuori, il mare
    p.metti(E.parapetto({ l: 15 }), { x: 19.3, z: 4.6, ry: O }); const ma = p.metti(E.onda({ w: 90, d: 110, n: 46, a: .13, giro: 4 }), { x: 65.2, z: 4.6, y: .1 }); p.metti(E.vesuvio({ lava: false }), { x: 170, z: 1.5, y: -1.2, s: 3.3 }); const ba = p.metti(E.barca(), { x: 34, z: 13, ry: .5, s: 1.3 }); p.stelle(190); const lo = V.set(...ALTO).sub(new T.Vector3(...K[0].pos)), lk = 170 / lo.length(); p.metti(E.luna(), { x: K[0].pos[0] + lo.x * lk, y: K[0].pos[1] + lo.y * lk, z: K[0].pos[2] + lo.z * lk, s: .315 * lk });
    // --- le persone
    const pz = p.metti(E.gente('pizzaiolo'), { x: PZ[0], z: PZ[1], ry: .8 }), im = p.metti(E.impasto({ r: .27 }), {}), sc = p.metti(E.scooter({ colore: 'rosso' }), { s: .72 }), ra = p.metti(E.gente('scooterista'), {}), vi = p.metti(E.gente('vigile'), { x: 5.65, z: -.65, ry: -.22 }), no = p.metti(E.gente('nonna'), { x: 4.75, z: 6.95, ry: Math.PI + .08 }), tu = p.metti(E.gente('turista'), { x: TU[0], z: TU[1], ry: -O }), mu = p.metti(E.gente('musicista'), { x: -1.3, z: -3.7, ry: .25 });
    const am = ['contadino', 'cliente', 'nonno', 'impiegato'].map((n, i) => { const a = (45 + 90 * i) * G, m = n === 'impiegato' ? E.gente('viaggiatore') : E.gente(n); p.metti(m, { x: TV[0] + 1.12 * Math.sin(a), z: TV[1] + 1.12 * Math.cos(a), ry: a + Math.PI }); E.conCalice(m, 'D', { pieno: .7 }); return m; });
    return t => {
      const g = t > D / 2 ? t - D : t;                                                    // tempo del pizzaiolo: continuo quando il giro ricomincia
      for (const m of [fo, fr]) m.muovi(t); lu.forEach(m => m.muovi(t)); ch.campana && ch.campana.suona(t > 18.8 ? t : 0);
      { const P = E.ANIME.gira(g, pz), giu = .3 * (passa(g, -1.4, -1.12) - passa(g, -1.12, -.97, 'esce')) + .16 * (passa(g, .96, 1.06) - passa(g, 1.06, 1.35)), aria = g > -1 && g < 1; P.D.p[1] -= giu; if (aria) { P.testa.rx = -.5 + .15 * Math.abs(g); P.ciglia = 1; P.bocca = .7; } pz.posa(P); pz.nodi.oggDp.visible = !aria;
        const c = dove(pz, 'oggDp'), k = 1 - g * g; im.radice.visible = aria; im.radice.position.set(mix(c[0], ALTO[0], k), mix(1.93, ALTO[1], k), mix(c[2], ALTO[2], k)); const a = curva.dolce(clamp(k * 1.25)); im.radice.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), new T.Vector3(1.74 * a, mix(1, -2.65, a) + (a > 0 && a < 1 ? .02 : 0), 1.63 * a).normalize()); if (im.nodi.disco) im.nodi.disco.rotation.y = g * 9; }
      { const a = giroS(t) * G, [x, , z] = scoo(t), v = 1 - clamp((t - 5.5) / .727); sc.radice.position.set(x, 0, z); sc.radice.rotation.set(0, a, -.05 * Math.sin(tra(t, 5.55, 6.5) * Math.PI)); sc.gira(4.6 * a / .72); ra.vento(.15 + .85 * v); const P = E.ANIME.guida(t, ra);
        if (t > 5.5) { const w = passa(t, 5.9, 6.3), f = Math.sin(tra(t, 5.55, 6.5) * Math.PI); P.testa.rx = mix(-.26, .02, w) - .1 * f; P.testa.ry = -.18 * w; P.busto.rx = mix(.3, .08, w) + .16 * f; P.ciglia = w; P.pS = E.fondi(P.pS, { p: [.27, .08, .16], rx: 0, fuori: .5 }, w); } ra.posa(P); ra.radice.position.set(x - .2 * Math.cos(a), 0, z + .2 * Math.sin(a)); ra.radice.rotation.y = a + O; }
      { const a = E.ANIME.dirige(t, vi), b = E.ANIME.stop(t, vi); vi.posa(E.fondi(a, b, passa(t, 5.35, 5.8))); }
      if (t < 6.4) no.anima('fianchi', t); else no.posa(E.fondi(E.ANIME.fianchi(t, no), E.ANIME.chevuoi(t, no, { due: true }), passa(t, 6.45, 6.85))); tu.anima('abbraccio', t); mu.anima('suona', t);
      am.forEach((m, i) => { const P = E.ANIME.brinda(t, m), u = passa(t, 11.4, 12.0, 'indietro') - passa(t, 12.7, 13.3), w = Math.sin(t * Math.PI + i); P.D.p = mix3([.24, 1.22 + .02 * w, .36], [.1, 1.42, .66], u); P.D.dita = [-.6, .25, .7]; P.testa.rx = mix(.05, -.2, u); P.testa.ry = 0; P.busto.rx = .14 * u; m.posa(P); });
      ba.radice.position.y = .1 + .08 * Math.sin(t * 1.6); ba.radice.rotation.z = .05 * Math.sin(t * 1.6 + 1);
      p.camera(occhio(t));
      // --- luci: poche per volta, quelle della zona dove sta la camera
      const f = t < 3.7 || t > 22, tavola = t > 6.4 && t < 14, mare = t > 13.4 && t < 21.6, L = [{ tipo: 'sole', pos: [-.6, .9, -.35], col: [.42, .5, 1.0], centro: [0, 0, 0], ampiezza: 20, raggio: 60, mappa: 2048 }, { pos: [0, 2.2, 0], col: [.5, 1.7, 3.0], raggio: 6.5, ombra: false }]; p.stato.amb = .15;
      if (f) L.push({ pos: [-7.5, 1.45, 1.85], col: [9, 1.5, 1.3].map(x => x * (1 + .12 * Math.sin(t * 6 * Math.PI) * Math.cos(t * 2 * Math.PI))), raggio: 5.5 }, { tipo: 'faro', pos: [-3.2, 5.6, 6.6], guarda: [-6.4, 1.2, 3.2], apertura: 22, sfuma: .5, col: [22, 22, 23], raggio: 12 });
      if (t > 2 && t < 9.2) { const a = giroS(t) * G, s = scoo(t), q = passa(t, 5.6, 6.2); L.push({ tipo: 'faro', pos: [s[0] + .4 * Math.cos(a), .92, s[2] - .4 * Math.sin(a)], verso: [Math.cos(a), -.16, -Math.sin(a)], apertura: 24, sfuma: .7, col: [10, 10, 10.5], raggio: 9 }, { tipo: 'faro', pos: [mix(-3.4, 1.2, passa(t, 2.6, 5)), 8.4, mix(6.6, 6.2, q)], guarda: mix3(s, [5.2, 0, 0], q), apertura: 25, sfuma: .6, col: [35, 35, 37], raggio: 15 }, { pos: [LA[0].radice.position.x, 2.75, LA[0].radice.position.z], col: [4, 4, 4.4], raggio: 7 }); }
      if (tavola) L.push({ tipo: 'faro', pos: [3.0, 5.4, 6.0], guarda: [4.5, .9, 8.3], apertura: 30, sfuma: .5, col: [19, 19, 20], raggio: 11 }, { pos: [TV[0], 2.4, TV[1]], col: [4.4, 4.4, 4.7], raggio: 5 });
      if (mare) L.push({ pos: [12.5, 2.78, 4.6], col: [4.5, 4.5, 4.8], raggio: 6 }, { tipo: 'faro', pos: [14.4, 3.7, 6.6], guarda: [18.2, 1.2, 4.6], apertura: 26, sfuma: .5, col: [26, 26, 28], raggio: 11 }, { pos: [21, 2.4, 2.4], col: [.5, 1.6, 3.4], raggio: 6, ombra: false });
      if (t > 19.4) L.push({ tipo: 'faro', pos: [5, 5, -4], guarda: [1.6, 6, -14], apertura: 38, sfuma: .7, col: [17, 17, 18.5], raggio: 24, ombra: false }, { pos: [8.6, 2.75, -4.4], col: [4, 4, 4.4], raggio: 8, ombra: false }, { pos: [-8.4, 2.75, -5.6], col: [4, 4, 4.4], raggio: 8, ombra: false });
      p.luce(...L);
    }; } },
};

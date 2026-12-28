// Il vortice del tempo: un tunnel di quadranti d'orologio che girano all'indietro, con le epoche che ci vengono incontro. Serve per passare da oggi a una storia di ieri.
// Nella regia: "luogo": "tempo", "set": { "dura": 1.1, "cose": [["libro", quando, angolo, larghezza, {opzioni}], ...] }. Si va in avanti nel tunnel, cioe' indietro nel tempo.
import * as E from '/js/elementi/tutti.js';
import { Modello, toro, box, boxR, unisci, sfera, telo, caso } from '/js/forme.js';
import { clamp, mix } from '/js/palco.js';
const R = 2.3, PASSO = 1.5, N = 16, FONDO = N * PASSO;
/** Quanta strada si e' fatta al secondo t: parte gia' in corsa e accelera. */
const strada = (t, d) => 9 * t + 9 * t * t / d;
export function luogo(p, o = {}) {
  const D = o.dura || 1.1, C = ['verde', 'bianco', 'rosso'], anelli = [], r = caso(5);
  for (let i = 0; i < N; i++) {
    const c = C[i % 3], m = p.metti(new Modello('anello'), { glow: .8 });      // un quadrante: ghiera, dodici tacche, le quattro grandi piu' lunghe
    m.p('ghiera', c, toro(R, .085, 6.2832, 44), { alfa: .95, luce: .35 }).p('tacche', c === 'bianco' ? 'azzurro' : 'bianco', unisci(Array.from({ length: 12 }, (_, k) => boxR(k % 3 ? .07 : .13, k % 3 ? .26 : .5, .06, .015).translate(0, R - (k % 3 ? .36 : .62), 0).rotateZ(k * Math.PI / 6))), { alfa: .95, luce: .3 }); anelli.push(m);
  }
  // le spirali: nastri avvolti attorno al tunnel; girando sembrano scorrere verso di noi
  const vortice = p.metti(new Modello('vortice'), { glow: .3 }), GI = 5.2, L0 = FONDO + 4, nastro = (a0, w, q) => telo((u, v) => { const a = a0 + v * GI + (u - .5) * w; return [q * Math.cos(a), q * Math.sin(a), 1 - v * L0]; }, 6, 90);
  for (let i = 0; i < 6; i++) vortice.p('nastro' + i % 2, i % 2 ? 'azzurro' : 'blu', nastro(i * Math.PI / 3, .52, R * 1.28), { alfa: 1, lucido: 0, scuro: i % 2 === 1, ombra: false });
  const polvere = p.metti(new Modello('polvere')), P = Array.from({ length: 46 }, () => ({ a: r() * 6.2832, q: .55 + r() * 1.5, z: r() * FONDO, l: .5 + r() * .9 })); P.forEach((s, i) => { polvere.nodo('s' + i); polvere.p('scia', ['bianco', 'azzurro', 'rosso', 'verde'][i % 4], box(.022, .022, s.l), { su: 's' + i, luce: 1, ombra: false }); });
  const fine = p.metti(new Modello('fine'), { z: -FONDO - 2 }); fine.p('luce', 'bianco', sfera(1.25, 26), { luce: 1, ombra: false });
  const cose = (o.cose || []).map(([e, quando, ang, largo = 1, q = {}], i) => { const g = p.metti(new Modello('volo' + i)); const m = E[e](q.o || {}); g.metti(m, { s: q.s || 1, x: q.x || 0, y: q.y || 0, z: q.z || 0, nome: 'cosa' }); return { g, m, quando, a: ang * Math.PI / 180, largo, gira: q.gira || [1.2, 2.2, .6], da: q.da || [0, 0, 0], seme: i }; });
  return { nome: 'tempo', segni: { centro: { x: 0, z: 0, gira: 0 } }, limiti: {}, punti: { fondo: [0, 0, -FONDO] },
    muovi: t => {
      const s = strada(t, D), giro = 2.4 * t + 1.6 * t * t;
      anelli.forEach((m, i) => { const z = ((i * PASSO - s) % FONDO + FONDO) % FONDO, v = Math.floor((s - i * PASSO) / FONDO + 1); m.radice.position.set(.34 * Math.sin(z * .24 + t * 2.2) * z / 9, .30 * Math.cos(z * .21 + t * 1.7) * z / 9, -z); m.radice.rotation.z = giro * (i % 2 ? 1.25 : .8) + z * .11 + v; m.radice.visible = z > .25; });
      vortice.radice.rotation.z = giro * .5 + s * GI / L0;
      P.forEach((q, i) => { const z = ((q.z - s * 1.35) % FONDO + FONDO) % FONDO, a = q.a + giro * .5 + z * .10, n = polvere.nodi['s' + i]; n.position.set(q.q * Math.cos(a), q.q * Math.sin(a), -z); n.visible = z > .8; });
      fine.radice.position.set(.34 * Math.sin(FONDO * .24 + t * 2.2) * 2.6, .30 * Math.cos(FONDO * .21 + t * 1.7) * 2.6, -FONDO - 1); fine.radice.scale.setScalar(mix(.7, 1.5, clamp(t / D)));
      for (const c of cose) { const s0 = strada(Math.max(0, c.quando), D), z = 2.1 + (s0 - s) * .62, a = c.a + giro * .35 - strada(c.quando, D) * .02, l = c.largo; c.g.radice.visible = z > .35 && z < 15; c.g.radice.position.set(l * Math.cos(a), l * Math.sin(a), -z); c.g.radice.rotation.set(c.da[0] + c.gira[0] * (t - c.quando), c.da[1] + c.gira[1] * (t - c.quando), c.da[2] + c.gira[2] * (t - c.quando)); if (c.m.muovi) c.m.muovi(t); }
    },
    luci: { viaggio: { amb: .30, prima: p => { p.stato.suolo = false; }, luci: t => [{ tipo: 'punto', pos: [0, .3, .6], col: [3.4, 3.2, 3.0], raggio: 7, ombra: false }, { tipo: 'punto', pos: [-1.2, 1.0, -3], col: [1.2, 1.8, 3.8], raggio: 9, ombra: false }, { tipo: 'punto', pos: [.8, -.8, -7], col: [3.8, 1.5, 1.0], raggio: 9, ombra: false }, { tipo: 'punto', pos: [0, 0, -FONDO + 5], col: [6, 5.8, 5.2], raggio: 14, ombra: false }] } }, luce: 'viaggio' };
}

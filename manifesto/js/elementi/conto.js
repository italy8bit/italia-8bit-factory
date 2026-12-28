// Il conto della cena: una pergamena che non finisce mai. Cade dalla mano, tocca terra e continua a srotolarsi verso di noi.
import { Modello, telo, cap, cil, unisci } from '/js/forme.js';
import { clamp, curva } from '/js/palco.js';
const R90 = Math.PI / 2;
/** o.da = quando comincia a srotolarsi (secondi della scena), o.dura, o.lungo = metri di carta, o.w = larghezza, o.corto = quanta carta si vede prima. Origine: il rotolo in mano. m.alto = quanto e' lontano il pavimento (lo mette la regia).
 *  Le righe sono segni, non parole: niente testo dentro le scene. */
export function conto(o = {}) {
  const m = new Modello('conto'), W = o.w || .27, L = o.lungo || 4.2, corto = o.corto ?? .30, da = o.da ?? 0, dura = o.dura || 1.5, r = .10, P = .078, n = Math.floor((L - .16) / P); m.alto = o.alto || 1.2;
  const U = t => { const u = clamp((t - da) / dura); return corto + (L - corto) * (u < 1 ? 1 - Math.pow(1 - u, 2.2) : 1); };
  /** Il punto a s metri dal rotolo, staccato di e dalla carta: scende, fa la curva, corre sul pavimento. */
  const via = (s, e = 0) => { const H = m.alto - .012, a = H - r, q = r * Math.PI / 2; if (s < a) return [-s, e + .006 * Math.sin(s * 9)]; if (s < a + q) { const g = (s - a) / r; return [-a - r * Math.sin(g) + e * Math.sin(g), r - r * Math.cos(g) + e * Math.cos(g)]; } return [-H + e, r + s - a - q]; };
  const foglio = t => { const f = U(t); return telo((u, v) => { const [y, z] = via(v * f); return [(u - .5) * W, y, z]; }, 2, 60); };
  const righe = (lista) => t => { const f = U(t); return unisci(lista.map(([s, x0, x1, h]) => { const k = s + h < f - .02 ? 1 : .001; return telo((u, v) => { const [y, z] = via(Math.min(s, f) + v * h * k, .006 * k); return [x0 * k + (x1 - x0) * u * k, y, z]; }, 1, 1); })); };
  const voci = [], prezzi = [], seme = [.62, .9, .48, .78, .55, .96, .7]; for (let i = 0; i < n; i++) { const s = .10 + i * P; voci.push([s, -W * .40, -W * .40 + W * .46 * seme[i % 7], .024]); prezzi.push([s, W * .24, W * .24 + W * .15 * (.6 + .4 * seme[(i * 3) % 7]), .024]); }
  const rotolo = t => { const f = U(t), k = 1 - (f - corto) / (L - corto), R = .022 + .050 * k, [y, z] = via(f); return unisci([cil(R, R, W + .02, 18).translate(0, -(W + .02) / 2, 0)]).rotateZ(R90).translate(0, y + (f > m.alto - .1 ? R : 0), z + (f > m.alto - .1 ? 0 : R)); };
  m.p('carta', 'bianco', foglio(0), { vivo: foglio, alfa: 1, lucido: .1 }).p('voci', 'blu', righe(voci)(0), { vivo: righe(voci), alfa: 1, ombra: false }).p('prezzi', 'rosso', righe(prezzi)(0), { vivo: righe(prezzi), alfa: 1, ombra: false }).p('rotolo', 'bianco', rotolo(0), { vivo: rotolo, alfa: 1, scuro: true }).p('bastone', 'rosso', cap([-W / 2 - .04, 0, 0], [W / 2 + .04, 0, 0], .02));
  return m;
}

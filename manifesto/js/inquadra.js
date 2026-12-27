// Le inquadrature col nome: si dice chi si vede e quanto da vicino, qui diventano camera vera. Stessi nomi in verticale (9:16) e in orizzontale (16:9).
// Un soggetto e' { occhi: [x, y, z], ry: dove guarda (radianti), corpo: dove punta il busto, noi: true se guarda in camera, capo: grandezza della testa (1 = adulto), alto: metri }. Lo prepara la regia (scene/regista.js).
import { Camera, curva, mix, mix3, clamp } from './palco.js';

/** h, w = quanto si vede almeno, in metri, attorno al soggetto; occhi = a che altezza dello schermo stanno (0 in alto, 1 in basso); fov = obiettivo; scena = di lato si conta dal pubblico e non dal viso. */
export const PIANI = {
  dettaglio: { h: .24, w: .19, occhi: .46, fov: 26 },
  primissimo: { h: .60, w: .52, occhi: .36, fov: 30 },
  primo: { h: .84, w: .68, occhi: .355, fov: 36 },
  mezza: { h: 1.16, w: .97, occhi: .305, fov: 39 },
  figura: { h: 2.10, w: 1.32, occhi: .27, fov: 42 },
  totale: { h: 2.60, w: 2.00, occhi: .36, fov: 45, scena: true },
  lungo: { h: 4.20, w: 3.50, occhi: .44, fov: 47, scena: true },
  lunghissimo: { h: 8.50, w: 7.00, occhi: .52, fov: 50, scena: true },
};
/** Da che altezza guarda la camera, in gradi: sotto zero = dal basso. */
export const QUOTE = { terra: -26, basso: -13, occhi: 2, alto: 19, altissimo: 40, piombo: 78 };
/** Obiettivi: il grandangolo allarga la stanza, il tele la schiaccia. */
export const LENTI = { grandangolo: 66, normale: null, tele: 20 };
const G = Math.PI / 180, giro = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a <= -Math.PI) a += 2 * Math.PI; return a; };
const assi = (az, el) => ({ via: [Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)], su: [-Math.sin(az) * Math.sin(el), Math.cos(el), -Math.cos(az) * Math.sin(el)], de: [Math.cos(az), 0, -Math.sin(az)] });
const piu = (a, b, k) => a.map((v, i) => v + b[i] * k), per = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], meno = (a, b) => a.map((v, i) => v - b[i]), lungo = a => Math.hypot(...a);

/** Quanto deve stare lontana la camera senza uscire dal set e senza finire dentro ai mobili: L = { x: [da, a], y: [da, a], z: [da, a], mobili: [[x0, x1, z0, z1, alto], ...] }. */
function dentro(mira, via, d, L) { let k = d; if (L) for (const [i, c] of ['x', 'y', 'z'].entries()) if (L[c]) { const v = via[i], p = mira[i]; if (Math.abs(v) < 1e-6) continue; const lim = ((v > 0 ? L[c][1] : L[c][0]) - p) / v; if (lim > 0) k = Math.min(k, lim); } for (const [x0, x1, z0, z1, h] of (L && L.mobili) || []) { let a = 0, b = k; for (const [i, u, w] of [[0, x0, x1], [1, -9, h], [2, z0, z1]]) { const v = via[i]; if (Math.abs(v) < 1e-6) { if (mira[i] < u || mira[i] > w) b = -1; continue; } const p = (u - mira[i]) / v, q = (w - mira[i]) / v; a = Math.max(a, Math.min(p, q)); b = Math.min(b, Math.max(p, q)); } if (b > a && b >= k - .05 && a > .5) k = Math.min(k, a - .12); } if (via[1] < 0) k = Math.min(k, Math.max(.25, (.09 - mira[1]) / via[1])); return Math.max(.3, k); }

/** Da che parte della linea fra due persone sta la camera (azimut, radianti): quella del pubblico (z in avanti) o, se si guardano lungo z, quella dove c'e' piu' posto. Tutti i piani di un dialogo la usano: cosi' nessuno sembra girarsi dall'altra parte a ogni stacco. mano = -1 passa di la'. */
export function sponda(a, b, L, mano = 1) {
  const v = [b[0] - a[0], b[2] - a[2]], n = Math.hypot(...v) || 1, m = [(a[0] + b[0]) / 2, (a[2] + b[2]) / 2], spazio = q => { let k = 30; for (const [i, c] of [[0, 'x'], [1, 'z']]) if (L && L[c] && Math.abs(q[i]) > .05) k = Math.min(k, ((q[i] > 0 ? L[c][1] : L[c][0]) - m[i]) / q[i]); return k; }; let r = [-v[1] / n, v[0] / n], o = [-r[0], -r[1]];
  if (Math.abs(r[1]) > .3 ? r[1] < 0 : spazio(r) < spazio(o) - .3 || (Math.abs(spazio(r) - spazio(o)) <= .3 && r[0] < 0)) r = o; return Math.atan2(r[0] * mano, r[1] * mano);
}
/** In gruppo il primo della lista e' quello di cui si vuole vedere il viso: la camera sta dalla parte verso cui guarda. */
const faccia = (S, base) => { const v = Math.sin(giro((S[0].noi ? S[0].corpo : S[0].ry || 0) - base)); return Math.abs(v) < .15 ? 1 : Math.sign(v); };

/**
 * Una camera ferma. S = lista dei soggetti da tenere nell'inquadratura. o: piano, lato (gradi: 0 di fronte, 40 tre quarti, 90 profilo; va sempre verso il pubblico, col segno meno va dall'altra parte),
 * giro (gradi in piu' trovati da soli quando manca lo spazio: la regia li decide una volta per piano, cosi' la camera non salta), quota (nome di QUOTE o gradi), stringi (1 = come il nome del piano, .8 = piu' vicino), vuoto (aria davanti allo sguardo, 0..1), sx e sy (sposta il soggetto nello schermo, in frazioni), lente (nome di LENTI o gradi), rullio, limiti (dove puo' stare la camera), asp.
 */
export function ferma(S, o = {}) {
  const P = PIANI[o.piano || 'mezza']; if (!P) throw new Error(`piano sconosciuto: ${o.piano}. Ci sono: ${Object.keys(PIANI).join(', ')}`); const asp = o.asp || 9 / 16, uno = S.length === 1, s0 = S[0], capo = S.reduce((a, s) => a + (s.capo || 1), 0) / S.length;
  const q = typeof o.quota === 'string' ? QUOTE[o.quota] : o.quota ?? QUOTE.occhi; if (q === undefined) throw new Error(`quota sconosciuta: ${o.quota}. Ci sono: ${Object.keys(QUOTE).join(', ')}`); const el = clamp(q, -80, 88) * G;
  // di lato: per i piani stretti si conta dal viso, per quelli larghi e per i gruppi dal pubblico (z in avanti)
  const due = S.length === 2 && !P.scena, base = due ? sponda(S[0].occhi, S[1].occhi, o.limiti, o.mano) : P.scena || !uno || o.scena ? 0 : (s0.noi ? giro(s0.corpo) * .45 : s0.ry) || 0, verso = Math.sign(giro((o.sponda ?? 0) - base)) || o.mano || 1, lato = (o.lato ?? (uno ? (P.scena ? 0 : 18) : asp < 1 ? ({ primissimo: 58, primo: 54, mezza: 44, figura: 14 }[o.piano || 'mezza'] ?? 0) : 8)) * G * (uno ? 1 : faccia(S, base)), az = base + (due ? lato : P.scena || !uno || o.scena ? lato * (o.mano || 1) : lato * verso);
  const lente = o.lente === undefined ? null : typeof o.lente === 'string' ? LENTI[o.lente] : o.lente, gr = mix(capo, 1, clamp((P.h - .9) / 1.6)), k = (o.stringi || 1) * gr;
  const conta = az => { const A = assi(az, el); let H = Math.max(P.h, P.w / asp) * k, mira, fov = lente || P.fov;
  if (uno) {
    const W = H * asp, gx = Math.sin(s0.ry || 0) * A.de[0] + Math.cos(s0.ry || 0) * A.de[2], libero = Math.max(0, W / 2 - .27 * capo - .02), sp = P.h < 2.5 && !s0.noi ? clamp(gx * (o.vuoto ?? .12) * W, -libero, libero) : 0;
    mira = piu(piu(s0.occhi, A.su, -(.5 - P.occhi - (o.sy || 0)) * H), A.de, sp - (o.sx || 0) * W);
  } else {      // gruppo: ogni persona porta la sua scatola (testa, mani, fin dove arriva il piano) e la camera arretra finche' ci stanno tutte
    const giu = Math.max(P.h, P.w / (9 / 16)) * (1 - P.occhi) * .86, larga = P.w * .5 * .92, C = [0, 1, 2].map(i => S.reduce((a, s) => a + s.occhi[i], 0) / S.length); mira = C; const T = fov => Math.tan(fov * G / 2);
    let d = 3; for (let n = 0; n < 12; n++) { const pos = piu(mira, A.via, d); let x0 = 9, x1 = -9, y0 = 9, y1 = -9; for (const s of S) { const c = s.capo || 1, v = meno(s.occhi, pos), z = Math.max(.2, -per(v, A.via)), x = per(v, A.de) / z, y = per(v, A.su) / z; x0 = Math.min(x0, x - larga * c / z); x1 = Math.max(x1, x + larga * c / z); y0 = Math.min(y0, y - Math.min(giu, s.occhi[1] + .1) / z); y1 = Math.max(y1, y + .36 * c / z); }
      const t = T(fov) * .985, f = Math.max((x1 - x0) / 2 / (t * asp), (y1 - y0) / 2 / t); mira = piu(piu(mira, A.de, (x0 + x1) / 2 * d), A.su, (y0 + y1) / 2 * d); d *= f; }
    const min = Math.max(P.h, P.w / asp) / 2 / T(fov); if (d < min) { d = min; mira = [mira[0], C[1] - (.5 - P.occhi) * 2 * d * T(fov), mira[2]]; }      // un campo lungo resta lungo anche se le persone ci starebbero in meno
    d *= o.stringi || 1; H = 2 * d * T(fov); mira = piu(piu(mira, A.su, (o.sy || 0) * H), A.de, -(o.sx || 0) * H * asp);
  }
  const d0 = H / 2 / Math.tan(fov * G / 2), d = dentro(mira, A.via, d0, o.limiti); if (d < d0) fov = Math.min(96, 2 * Math.atan(H / 2 / d) / G); return { pos: piu(mira, A.via, d), guarda: mira, fov, rullio: o.rullio || 0, alto: H, az, el, posto: d / d0 }; };
  const r0 = conta(az + (o.giro || 0) * G); let r = { ...r0, giro: o.giro || 0 }; if (o.giro === undefined && r.posto < .55 && o.gira !== false) { let v = r.posto; for (const g of [15, 30, 45, 60, 75, 90, 105]) for (const s of [1, -1]) { const q = conta(az + s * g * G), x = Math.min(q.posto, .8) - g * .0035; if (x > v + .02) { v = x; r = { ...q, giro: s * g }; } } } return r;
}

/** Di quinta: si vede il viso di A da dietro la spalla di B, che resta un bordo scuro su un lato. o.mano = -1 passa dall'altra parte della linea fra i due, o.bordo = quanto schermo prende la spalla (.25), o.arretra = metri dietro B. */
export function quinta(A, B, o = {}) {
  const P = PIANI[o.piano || 'mezza'], asp = o.asp || 9 / 16, v = meno(A.occhi, B.occhi), dl = Math.hypot(v[0], v[2]) || 1, a = [v[0] / dl, 0, v[2] / dl], c = B.capo || 1, k = (o.stringi || 1); const az = sponda(A.occhi, B.occhi, o.limiti, o.mano), r = [Math.sin(az), 0, Math.cos(az)];      // r = la sponda del pubblico
  const W = Math.max(.92 * (A.capo || 1), P.w * .95, P.h * asp) * k, H = W / asp, dietro = o.arretra ?? .95, x = .62, D0 = dietro + dl, sep = (x - (o.bordo ?? .25)) * W / D0, s = sep * dietro + .27 * c, lato = s * D0 / dl;      // la spalla arriva fino a "bordo", il viso sta a x: da qui quanto spostarsi di lato
  const pos = piu(piu(B.occhi, a, -dietro), r, lato), q = typeof o.quota === 'string' ? QUOTE[o.quota] : o.quota; pos[1] = mix(A.occhi[1], B.occhi[1], .6) + (o.su ?? .08) + (q ? Math.tan(q * G) * D0 * .6 : 0); const D = lungo(meno(A.occhi, pos)), f = meno(A.occhi, pos).map(v => v / D), n = Math.hypot(f[0], f[2]), de = [-f[2] / n, 0, f[0] / n], parte = Math.sign(per(meno(B.occhi, pos), de)) || 1;      // da che parte dello schermo sta la spalla
  const mira = piu(piu(A.occhi, [0, 1, 0], -(.5 - Math.min(.33, P.occhi)) * H), de, parte * (x - .5) * W); return { pos, guarda: mira, fov: 2 * Math.atan(H / 2 / D) / G, rullio: o.rullio || 0, alto: H };
}

/** Con gli occhi di B: si guarda A (o un punto). La regia nasconde B. Se sono vicini la camera arretra sulla stessa linea: un obiettivo troppo largo deforma i visi. */
export function soggettiva(A, B, o = {}) {
  const P = PIANI[o.piano || 'mezza'], asp = o.asp || 9 / 16, v = meno(A.occhi, B.occhi), D0 = lungo(v), f = v.map(x => x / D0), H = Math.max(P.h, P.w / asp) * (o.stringi || 1), D = Math.max(D0 - .1, H / 2 / Math.tan(25 * G)), pos = piu(A.occhi, f, -D); pos[1] = Math.max(.12, pos[1]);
  return { pos, guarda: piu(A.occhi, [0, 1, 0], -(.5 - P.occhi) * H), fov: 2 * Math.atan(H / 2 / D) / G, rullio: o.rullio || 0, alto: H };
}

/** I movimenti: prendono l'inquadratura e il punto in cui si e' (u da 0 a 1 nel piano, t secondi dall'inizio, dur durata). calcola(o) rifa' la camera con altre opzioni. */
export const MOSSE = {
  ferma: q => q.calcola({}),
  /** Si avvicina piano: cresce l'attenzione. */
  avanti: q => q.calcola({ stringi: mix(1, 1 - (q.o.quanto ?? .16), q.e('dolce')) }),
  /** Si allontana: resta solo. */
  indietro: q => q.calcola({ stringi: mix(1, 1 + (q.o.quanto ?? .25), q.e('dolce')) }),
  /** Gira attorno al soggetto. */
  orbita: q => q.calcola({ lato: (q.o.lato ?? 0) + mix(-.5, .5, q.e('lineare')) * (q.o.gradi ?? 34) }),
  /** Scende dall'alto fino agli occhi (o risale con gradi negativi). */
  gru: q => q.calcola({ quota: mix((q.quota ?? 2) + (q.o.gradi ?? 34), q.quota ?? 2, q.e('morbida')), stringi: mix(1.5, 1, q.e('morbida')) }),
  /** Zoom di colpo sul viso, poi fermo: la battuta. */
  schianto: q => q.calcola({ stringi: mix(q.o.quanto ?? 2.3, 1, curva.scatto(clamp(q.t / (q.o.tempo ?? .3)))) }),
  /** Il soggetto resta uguale, il mondo dietro si allarga. */
  vertigine: q => { const c = q.calcola({}), f0 = q.o.da_lente ?? 24, f1 = q.o.a_lente ?? 74, f = mix(f0, f1, q.e('morbida')), via = meno(c.pos, c.guarda), d = lungo(via), n = c.alto / 2 / Math.tan(f * G / 2), k = Math.min(n, q.massimo(c)); return { ...c, pos: piu(c.guarda, via, k / d), fov: 2 * Math.atan(c.alto / 2 / k) / G }; },
  /** Frustata: arriva da un lato in un lampo. */
  frusta: q => { const c = q.calcola({}), u = 1 - curva.scatto(clamp(q.t / (q.o.tempo ?? .26))), A = assi(c.az ?? 0, 0); const s = u * c.alto * 1.6 * (q.o.verso ?? 1); return { ...c, guarda: piu(c.guarda, A.de, s), rullio: c.rullio + 6 * u * (q.o.verso ?? 1) }; },
  /** Sale lungo il personaggio, dalle scarpe agli occhi. */
  sale: q => { const c = q.calcola({}), u = 1 - q.e('morbida'), s = -(q.o.quanto ?? 1.0) * u; return { ...c, pos: [c.pos[0], Math.max(.12, c.pos[1] + s), c.pos[2]], guarda: [c.guarda[0], c.guarda[1] + s, c.guarda[2]] }; },
  /** Camera a mano: il respiro lo mette riprendi(). */
  mano: q => q.calcola({}),
  scende: q => { const c = q.calcola({}), s = (q.o.quanto ?? 1.0) * (1 - q.e('morbida')); return { ...c, pos: [c.pos[0], c.pos[1] + s, c.pos[2]], guarda: [c.guarda[0], c.guarda[1] + s, c.guarda[2]] }; },
};
/** La camera di un piano nel momento t. pi = il piano { da, a, piano, mossa, ... }, camera(o) = come si calcola con quelle opzioni, limiti = dove puo' stare. */
export function riprendi(pi, t, camera, limiti) {
  const dur = Math.max(.1, (pi.a ?? pi.da + 2) - pi.da), x = clamp((t - pi.da) / dur), m = MOSSE[pi.mossa || 'ferma']; if (!m) throw new Error(`mossa sconosciuta: ${pi.mossa}. Ci sono: ${Object.keys(MOSSE).join(', ')}`); const quota = typeof pi.quota === 'string' ? QUOTE[pi.quota] : pi.quota;
  const c = m({ o: pi, quota, t: t - pi.da, dur, e: n => curva[pi.curva || n](x), calcola: o => camera({ ...pi, ...o }), massimo: c => { const via = meno(c.pos, c.guarda), d = lungo(via); return dentro(c.guarda, via.map(v => v / d), 40, limiti); } }); return Camera.viva(c, t, pi.trema ?? (pi.mossa === 'mano' ? .035 : .006));
}

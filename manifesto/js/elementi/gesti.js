// Gesti e facce in piu' [PROPOSTA]. Il dizionario delle mani italiane, i gesti dei mestieri, le emozioni. Si aggiungono ad ATTI e FACCE: nella regia si chiamano per nome come gli altri.
// Una posa: S e D = mani (p = [fuori, alto, avanti] in metri, dita = dove puntano, palmo = dove guarda il palmo, gomito = da che parte sta), busto testa bacino = angoli. Misure per una persona alta 1; ci pensa lo scheletro ad adattarle.
import { mix, clamp, tra, curva } from '../palco.js';
import { MANI, ANIME, fondi } from './persone.js';
import { ATTI } from './recita.js';
import { FACCE } from './facce.js';
const sin = (t, giro = 2, f = 0) => Math.sin((t / giro + f) * 2 * Math.PI), vivo = (t, m) => ANIME.fermo(t, m, {}), due = ['S', 'D'], colpo = (t, giro = 1) => { const u = ((t / giro) % 1 + 1) % 1; return u < .55 ? curva.morbida(u / .55) : u < .68 ? 1 - curva.scatto((u - .55) / .13) : 0; };
const b = (p, l, x) => { Object.assign(p[l], x); return p; }, GIU = { p: [.27, .87, .03], gomito: [.6, -.2, -1], dita: [.05, -1, .12], palmo: [-1, 0, .15], forma: MANI.rilassata };
/** Forme della mano in piu'. */
export const MANI3 = {
  elle: [[.03, .03, .02], [1.45, 1.6, 0], [1.5, 1.6, 0], [1.45, 1.6, 0], [-.1, 1.1, 0]], cornetta: [[1.45, 1.6, 0], [1.5, 1.6, 0], [1.5, 1.6, 0], [.05, .05, -.35], [-.1, 1.15, 0]],
  penna: [[.75, .85, -.05], [.95, .9, 0], [1.2, 1.2, 0], [1.3, 1.3, 0], [.8, -.15, .3]], artiglio: [[.35, 1.1, .18], [.35, 1.15, .05], [.4, 1.1, -.08], [.45, 1.0, -.24], [.5, .7, .6]], cinque: [[0, 0, .34], [0, 0, .10], [0, 0, -.13], [0, 0, -.38], [.05, 1.15, 0]],
};
export const GESTI = {
  // ---------------------------------------------------------------- il dizionario delle mani
  /** "Ma dai, ti prego": mani giunte che vanno su e giu'. */
  tiprego(t, m) { const p = vivo(t, m), w = sin(t, .5); for (const l of due) b(p, l, { p: [.052, 1.10 + .030 * w, .32 + .01 * w], gomito: [1, -.7, -.15], dita: [-.06, .85, .5 - .14 * w], palmo: [-1, 0, 0], forma: MANI.tesa }); p.spalle = .3; p.busto.rx = .05; p.testa.rx = -.04; p.testa.rz = .08; p.ciglia = .8; p.aggrotta = -.75; p.sorriso = -.35; return p; },
  /** "Ho fame": la mano di taglio batte sul fianco. */
  fame(t, m) { const p = vivo(t, m), w = Math.max(0, sin(t, .5)); b(p, 'D', { p: [.235 + .10 * w, 1.01, .15], gomito: [1, -.2, -.35], dita: [-.92, -.12, .32], palmo: [0, -1, .05], forma: MANI.tesa }); p.testa.rz = .08; p.busto.rz = -.03; p.ciglia = .6; p.aggrotta = -.4; p.sorriso = .1; return p; },
  /** "Occhio, quello e' furbo": l'indice tira giu' la palpebra. */
  occhio(t, m) { const p = vivo(t, m), w = .5 + .5 * sin(t, 1); b(p, 'D', { p: [.150, 1.372 - .010 * w, .250], gomito: [1, -.8, -.05], dita: [-.40, 1, -.18], palmo: [-.1, 0, -1], forma: MANI.punta }); p.testa.rz = -.09; p.testa.rx = .03; p.chiudeD = .15; p.cD = -.5; p.cS = 1.0; p.sorriso = .5; p.storta = .7; return p; },
  /** "Silenzio": dito sulle labbra. */
  silenzio(t, m) { const p = vivo(t, m); b(p, 'D', { p: [.072, 1.268 + .004 * sin(t, 2), .268], gomito: [1, -.75, .05], dita: [-.34, 1, -.10], palmo: [-1, 0, -.35], forma: MANI.punta }); p.testa.rx = .04; p.busto.rx = .05; p.spalle = .5; p.ciglia = .9; p.occhi = 1.12; p.sorriso = 0; p.larga = -1; p.bocca = 0; return p; },
  /** "Perfetto": le dita a cerchio tirano una riga nell'aria. */
  perfetto(t, m) { const p = vivo(t, m), u = curva.morbida(clamp(.5 + .8 * sin(t, 1.6))); b(p, 'D', { p: [mix(-.02, .47, u), 1.27, .37 - .06 * u], gomito: [.9, -1, -.1], dita: [mix(-.35, .25, u), .55, .8], palmo: [.0, -.5, 1], forma: MANI.ok }); p.busto.ry = -.10 * u; p.testa.rz = .06; p.occhi = Math.min(p.occhi, .6); p.ciglia = .7; p.sorriso = .8; return p; },
  /** "Non c'e' niente": pollice e indice aperti, il polso gira. */
  niente(t, m) { const p = vivo(t, m), w = sin(t, .5); b(p, 'D', { p: [.36, 1.30, .28], gomito: [.9, -1, -.1], dita: [.12 + .06 * w, 1, .15], palmo: [.95 * w, .0, .75], forma: MANI3.elle }); p.testa.rz = .10; p.testa.ry = -.06 * w; p.ciglia = .8; p.aggrotta = -.3; p.sorriso = -.6; return p; },
  /** "Costa un sacco": il pollice striscia sulle dita. */
  soldi(t, m) { const p = vivo(t, m), w = sin(t, .25); b(p, 'D', { p: [.31, 1.36, .30], gomito: [.9, -1, -.1], dita: [-.12, .92, .30], palmo: [-.45, .15, -.75], forma: [[.72 + .10 * w, .5, -.24], [.80 - .10 * w, .46, -.06], [1.3, 1.4, 0], [1.35, 1.4, 0], [.70, -.18 + .10 * w, .25]] }); p.testa.rz = -.08; p.ciglia = .5; p.cS = .7; p.sorriso = .35; p.storta = .6; return p; },
  /** "Filiamocela": una mano batte di taglio sul polso dell'altra. */
  andiamo(t, m) { const p = vivo(t, m), w = Math.max(0, sin(t, .5)); b(p, 'S', { p: [.05, 1.07 + .035 * w, .34], gomito: [1, -.5, -.2], dita: [-.7, .10 + .28 * w, .7], palmo: [0, -1, .2], forma: MANI.tesa }).S; b(p, 'D', { p: [.045, 1.20 - .055 * w, .30], gomito: [1, -.1, -.1], dita: [-.62, -.22, .76], palmo: [-.5, -1, 0], forma: MANI.tesa }); p.testa.ry = -.25; p.testa.rx = -.03; p.ciglia = .8; p.sorriso = .3; return p; },
  /** "Vieni a nanna": guancia sulle mani giunte. */
  nanna(t, m) { const p = vivo(t, m), r = .5 + .5 * sin(t, 3); b(p, 'S', { p: [-.10, 1.300, .19], gomito: [1, -.6, 0], dita: [-.55, .85, 0], palmo: [0, .5, -.8], forma: MANI.tesa }); b(p, 'D', { p: [.10, 1.260, .20], gomito: [1, -.7, 0], dita: [.10, 1, .02], palmo: [-.2, .3, -.9], forma: MANI.tesa }); p.testa.rz = -.34; p.testa.rx = .04; p.busto.rz = -.03 - .01 * r; p.occhi = .1; p.ciglia = .3; p.sorriso = .7; return p; },
  /** "Ti chiamo io": pollice e mignolo fanno la cornetta. */
  chiamami(t, m) { const p = vivo(t, m), w = sin(t, .5); b(p, 'D', { p: [.268 + .008 * w, 1.445, .085], gomito: [1, -.9, 0], dita: [-.32, -.30, .92], palmo: [-1, .05, -.3], forma: MANI3.cornetta }); p.testa.rz = -.12; p.testa.ry = .08; p.ciglia = .8; p.sorriso = .7; return p; },
  /** "Se la intendono": gli indici affiancati battono fra loro. */
  intesa(t, m) { const p = vivo(t, m), w = Math.max(0, sin(t, .5)); for (const l of due) b(p, l, { p: [.055 + .055 * w, 1.13, .34], gomito: [1, -.5, -.2], dita: [-.02, .12, 1], palmo: [0, -1, .1], forma: MANI.punta }); p.testa.rz = .10; p.testa.ry = .10; p.ciglia = .3; p.cD = 1.0; p.sorriso = .8; p.storta = .5; return p; },
  /** "E' matto": l'indice gira sulla tempia. */
  matto(t, m) { const p = vivo(t, m), a = t * 2 * Math.PI * 1.5; b(p, 'D', { p: [.350 + .014 * Math.cos(a), 1.515 + .014 * Math.sin(a), .10], gomito: [1, -.8, 0], dita: [-.82, .46, -.05], palmo: [.2, -.3, .9], forma: MANI.punta }); p.testa.rz = .10; p.sguardo = [.7, 0]; p.ciglia = .5; p.cS = .8; p.sorriso = .4; p.storta = -.5; return p; },
  /** "Giuro!": gli indici in croce sulla bocca. */
  giuro(t, m) { const p = vivo(t, m), w = Math.max(0, sin(t, 1)); b(p, 'S', { p: [.135, 1.298, .285], gomito: [1, -.7, 0], dita: [-.72, .80, -.06], palmo: [-.2, 0, -1], forma: MANI.punta }); b(p, 'D', { p: [.135, 1.298, .300], gomito: [1, -.7, 0], dita: [-.72, .80, -.06], palmo: [-.2, 0, -1], forma: MANI.punta }); p.testa.rx = .03 + .05 * w; p.ciglia = 1; p.aggrotta = -.5; p.larga = -.9; p.sorriso = .1; return p; },
  /** "Se l'e' portato via": le dita si chiudono a ventaglio, dal mignolo. */
  sgraffigna(t, m) { const p = vivo(t, m), u = ((t / 1.4) % 1 + 1) % 1, k = i => curva.morbida(clamp((u - .10 - .10 * (3 - i)) / .28)) * (1 - curva.dolce(tra(u, .85, 1))), f = [0, 1, 2, 3].map(i => [mix(.03, 1.2, k(i)), mix(.03, 1.35, k(i)), [.3, .1, -.12, -.35][i]]); b(p, 'D', { p: [.36, 1.06, .34], gomito: [.8, -.8, -.5], dita: [.35, -.05, .95], palmo: [-.75, -.55, .1], forma: [...f, [mix(.1, .9, k(0)), .7, .2]] }); p.testa.ry = -.15; p.testa.rz = .06; p.sguardo = [-.6, 0]; p.cD = .9; p.sorriso = .5; p.storta = .5; return p; },
  /** "Le prendi!": la mano di taglio trema accanto al viso. */
  leprendi(t, m) { const p = vivo(t, m), w = sin(t, .25); b(p, 'D', { p: [.40 + .02 * w, 1.36, .20], gomito: [.9, -1, -.1], dita: [.02 + .22 * w, 1, .12], palmo: [-1, 0, .1], forma: MANI.tesa }); p.testa.rx = .06; p.busto.rx = .05; p.aggrotta = .9; p.ciglia = -.1; p.sorriso = -.4; return p; },
  /** "Hai paura, eh?": la pigna che si apre e si chiude. */
  paura(t, m) { const p = vivo(t, m), u = .5 + .5 * sin(t, .5); b(p, 'D', { p: [.25, 1.11, .37], gomito: [.8, -1, -.2], dita: [-.08, 1, .25], palmo: [-.3, .2, -1], forma: fondi(MANI.pigna, [[.35, .35, .1], [.35, .35, .03], [.35, .35, -.05], [.4, .4, -.15], [.35, .5, .1]], u) }); p.testa.rz = .10; p.busto.rx = .06; p.cS = 1; p.sorriso = .6; p.storta = -.6; return p; },
  /** "Non me ne importa niente": le unghie strisciano sotto il mento e via. */
  menefrego(t, m) { const p = vivo(t, m), u = ((t / 1.2) % 1 + 1) % 1, a = curva.dolce(tra(u, .15, .5)) * (1 - curva.dolce(tra(u, .75, 1))); b(p, 'D', { p: [mix(.075, .20, a), mix(1.240, 1.265, a), mix(.235, .44, a)], gomito: [1, -.7, -.1], dita: [mix(-.25, .05, a), mix(.95, .5, a), mix(-.05, .85, a)], palmo: [-.05, .1, -1], forma: MANI.tesa }); p.testa.rx = -.13; p.occhi = Math.min(p.occhi, .55); p.ciglia = .3; p.sorriso = -.35; return p; },
  /** "Cosi' cosi'": la mano dondola. */
  cosicosi(t, m) { const p = vivo(t, m), w = sin(t, 1); b(p, 'D', { p: [.28, 1.14, .36], gomito: [.8, -1, -.3], dita: [-.12, .02, 1], palmo: [.7 * w, -1, 0], forma: MANI3.cinque }); p.testa.rz = .08 * w; p.ciglia = .3; p.cD = .5; p.sorriso = -.2; p.storta = .5; return p; },
  /** "Torno dopo": l'indice disegna un giro in avanti. */
  dopo(t, m) { const p = vivo(t, m), a = t * 2 * Math.PI; b(p, 'D', { p: [.32, 1.30 + .055 * Math.sin(a), .33 + .055 * Math.cos(a)], gomito: [.9, -1, -.1], dita: [-.2, .45, .9], palmo: [-1, 0, 0], forma: MANI.punta }); p.testa.rz = .07; p.ciglia = .6; p.sorriso = .4; return p; },
  /** "Vieni qui": la mano chiama a se'. */
  vieni(t, m) { const p = vivo(t, m), u = .5 + .5 * sin(t, .5); b(p, 'D', { p: [.26, 1.16 + .03 * u, .40 - .04 * u], gomito: [.8, -1, -.2], dita: [-.12, mix(.15, .95, u), mix(1, .1, u)], palmo: [-.1, mix(1, .1, u), mix(0, -1, u)], forma: fondi(MANI.tesa, MANI.presa, u * .7) }); p.testa.rz = .09; p.busto.rx = .05; p.ciglia = .7; p.sorriso = .8; return p; },
  /** Batti il cinque. */
  cinque(t, m) { const p = vivo(t, m), u = colpo(t, 1.6); b(p, 'D', { p: [.36, 1.46 + .02 * u, .22 + .14 * (1 - u)], gomito: [.9, -1, -.1], dita: [.02, 1, .10], palmo: [0, 0, 1], forma: MANI3.cinque }); p.ciglia = 1; p.sorriso = 1; p.bocca = .4; return p; },
  /** Stretta di mano (va messo di fronte a un'altra persona, a 0,9 m). */
  stretta(t, m) { const p = vivo(t, m), w = sin(t, .4); b(p, 'D', { p: [.02, 1.02 + .02 * w, .46], gomito: [.7, -1, -.4], dita: [-.25, .05, 1], palmo: [-1, 0, -.2], forma: [[.35, .4, .02], [.38, .42, 0], [.42, .45, 0], [.45, .5, -.02], [.2, .75, .2]] }); p.busto.rx = .07; p.busto.ry = .10; p.ciglia = .5; p.sorriso = .85; return p; },
  /** "Ferma tutto, ho un'idea". */
  idea(t, m) { const p = vivo(t, m), w = sin(t, 1); b(p, 'D', { p: [.34, 1.52 + .012 * w, .20], gomito: [1, -.9, 0], dita: [.04, 1, .02], palmo: [0, 0, 1], forma: MANI.punta }); p.testa.rx = -.09; p.occhi = 1.3; p.ciglia = 1.6; p.sorriso = .9; p.bocca = .45; p.larga = -.4; return p; },
  /** Applauso ironico, lento. */
  applausolento(t, m) { const p = vivo(t, m), u = 1 - colpo(t, 1); for (const [l, y] of [['S', 0], ['D', .02]]) b(p, l, { p: [.045 + .13 * (1 - u), 1.16 + y, .32], gomito: [1, -.7, -.2], dita: [-.15, .6, .7], palmo: [-1, .1, .1], forma: MANI.tesa }); p.testa.rz = .10; p.occhi = Math.min(p.occhi, .5); p.cD = .8; p.sorriso = .2; p.storta = .6; return p; },
  // ---------------------------------------------------------------- pose e modi di fare
  /** Braccia conserte. */
  conserte(t, m) { const p = vivo(t, m); b(p, 'S', { p: [-.045, 1.105, .235], gomito: [1, -.62, .05], dita: [-1, .16, -.18], palmo: [0, -.1, -1], forma: MANI.tesa }); b(p, 'D', { p: [-.02, 1.165, .265], gomito: [1, -.55, .05], dita: [-1, -.05, -.22], palmo: [.05, .1, -1], forma: MANI.presa }); p.busto.rx = -.02; p.spalle = .15; return p; },
  /** Pensa: mano al mento, l'altro braccio regge il gomito. */
  pensa(t, m) { const p = vivo(t, m), w = Math.max(0, sin(t, 1)); b(p, 'D', { p: [.095, 1.243, .245], gomito: [.7, -1, .25], dita: [-.40, .95, -.18 + .05 * w], palmo: [-.2, 0, -1], forma: [[.12, .35, .02], [1.2, 1.3, 0], [1.3, 1.4, 0], [1.3, 1.4, 0], [.15, .75, 0]] }); b(p, 'S', { p: [-.055, 1.035, .235], gomito: [1, -.5, -.1], dita: [-1, .05, .1], palmo: [0, .5, -1], forma: MANI.presa }); p.testa.rx = .03; p.testa.rz = -.07; p.sguardo = [-.6, .7]; p.ciglia = .3; p.cS = .6; p.sorriso = 0; p.storta = -.4; return p; },
  /** Porge l'orecchio: "eh? non ho capito". */
  orecchio(t, m) { const p = vivo(t, m); b(p, 'D', { p: [.250, 1.400, .055], gomito: [1, -.7, -.1], dita: [-.02, 1, .10], palmo: [-.35, 0, 1], forma: [[.25, .3, .05], [.25, .3, .01], [.28, .32, -.03], [.3, .35, -.1], [.3, .4, .1]] }); p.testa.ry = .34; p.testa.rz = -.14; p.busto.rx = .11; p.busto.rz = -.05; p.occhi = .8; p.ciglia = .7; p.cD = .5; p.sorriso = -.1; p.sguardo = [-.6, .1]; return p; },
  /** Consola: una mano sulla spalla di chi sta accanto, a destra. */
  conforta(t, m) { const p = vivo(t, m), w = Math.max(0, sin(t, .8)); b(p, 'D', { p: [.50, 1.255 + .022 * w, .23], gomito: [.3, -1, -.3], dita: [.86, -.10, .42], palmo: [-.1, -1, 0], forma: MANI.rilassata }); p.testa.ry = -.38; p.testa.rz = -.10; p.busto.ry = -.14; p.busto.rx = .06; p.ciglia = .5; p.aggrotta = -.7; p.sorriso = .35; return p; },
  /** Presenta qualcosa di lato, col palmo in su. */
  presenta(t, m) { const p = vivo(t, m), w = sin(t, 2); b(p, 'D', { p: [.56 + .01 * w, 1.20 + .012 * w, .22], gomito: [.2, -1, -.3], dita: [.90, .22, .36], palmo: [-.12, 1, .18], forma: MANI.aperta }); b(p, 'S', { p: [.215, 1.0, .06], gomito: [1, 0, -.35], dita: [-.5, -.55, .55], palmo: [-.75, .1, -.3], forma: MANI.tesa }); p.busto.ry = -.12; p.testa.ry = -.10; p.testa.rz = .06; p.ciglia = .8; p.sorriso = 1; return p; },
  /** Spiega: le mani affettano l'argomento, una alla volta. */
  spiega(t, m) { const p = vivo(t, m), a = sin(t, 1), B = [Math.max(0, a), Math.max(0, -a)]; due.forEach((l, i) => b(p, l, { p: [.17 + .03 * i, 1.14 + .10 * B[i], .34 + .02 * B[i]], gomito: [.8, -1, -.25], dita: [-.10, .18 + .5 * B[i], 1], palmo: [-1, .1, 0], forma: MANI.tesa })); p.busto.ry = .07 * a; p.testa.rx = .03; p.ciglia = .5 + .3 * Math.abs(a); p.sorriso = .2; return p; },
  /** Inchino: scende e risale una volta ogni q.giro secondi (3). */
  inchino(t, m, q = {}) { const g = q.giro || 3, u = ((t / g) % 1 + 1) % 1, k = q.u ?? curva.dolce(tra(u, .08, .34)) * (1 - curva.dolce(tra(u, .56, .86))), p = vivo(t, m); b(p, 'D', { p: [mix(.25, -.02, k), mix(.95, 1.02, k), mix(.1, .25, k)], gomito: [1, -.4, -.3], dita: [-1, .05, .1], palmo: [0, 0, -1], forma: MANI.tesa }); b(p, 'S', { p: [mix(.3, .52, k), mix(.92, 1.10, k), mix(.05, -.10, k)], gomito: [.5, -.6, -1], dita: [.8, mix(-.4, .3, k), -.2], palmo: [0, .8, .4], forma: MANI.aperta }); p.busto.rx = .78 * k; p.testa.rx = .22 * k; p.bacino.z = -.10 * k; p.pS = { p: [.10, .08, .12 * k], rx: 0 }; p.sorriso = .8; p.occhi = Math.min(p.occhi, mix(1, .3, k)); return p; },
  /** Sospira forte. */
  sospira(t, m) { const p = vivo(t, m), u = .5 - .5 * Math.cos(clamp((t % 3) / 2.2) * 2 * Math.PI); p.spalle = 1.1 * u - .1; p.busto.rx = -.07 * u + .05 * (1 - u); p.testa.rx = -.14 * u + .10 * (1 - u); p.occhi = Math.min(p.occhi, .5); p.ciglia = .5; p.aggrotta = -.7; p.sorriso = -.3; p.bocca = .25 * (1 - u); p.larga = -.8; return p; },
  /** Ride di pancia. */
  rideforte(t, m) { const p = vivo(t, m), w = Math.abs(sin(t, .4)); b(p, 'D', { p: [.03, 1.03, .27], gomito: [1, -.5, -.2], dita: [-.9, .05, .2], palmo: [0, 0, -1], forma: MANI.aperta }); b(p, 'S', { p: [.10, 1.0, .28], gomito: [1, -.4, -.2], dita: [-.8, .25, .2], palmo: [0, 0, -1], forma: MANI.aperta }); p.spalle = .3 + .5 * w; p.busto.rx = -.10 + .05 * w; p.testa.rx = -.20 + .05 * w; p.bacino.y = -.012 * w; p.occhi = .15; p.ciglia = 1; p.sorriso = 1; p.bocca = .7 + .25 * w; p.larga = .3; return p; },
  /** Piange, i pugni sugli occhi. */
  piange(t, m) { const p = vivo(t, m), w = sin(t, .35); for (const l of due) b(p, l, { p: [.120, 1.500 + .006 * w, .262], gomito: [1, -.7, .05], dita: [-.55, .8, -.1], palmo: [-.2, -.2, -1], forma: MANI.pugno }); p.spalle = .6 + .25 * Math.abs(w); p.testa.rx = .14; p.busto.rx = .07; p.occhi = .1; p.aggrotta = -1; p.ciglia = .4; p.sorriso = -1; p.bocca = .35; p.larga = .4; return p; },
  /** Sbadiglia, mano davanti. */
  sbadiglia(t, m) { const p = vivo(t, m), u = Math.sin(clamp((t % 4) / 2.6) * Math.PI); b(p, 'S', fondi({ ...GIU }, { p: [.115, 1.275, .290], gomito: [1, -.7, 0], dita: [-.45, .9, -.1], palmo: [-.1, 0, -1], forma: MANI.tesa }, clamp(u * 1.6))); p.spalle = .5 * u; p.testa.rx = -.16 * u; p.occhi = mix(p.occhi * .7, .12, clamp(u * 1.4)); p.ciglia = u; p.bocca = 1.05 * u; p.larga = -.7; return p; },
  /** Si gratta la testa. */
  gratta(t, m) { const p = vivo(t, m), w = sin(t, .25); b(p, 'D', { p: [.262, 1.700 + .012 * w, .06], gomito: [1, -.5, 0], dita: [-.72, .62 + .1 * w, -.28], palmo: [-.6, -.7, -.3], forma: MANI3.artiglio }); p.testa.rz = .13; p.testa.rx = .04; p.sguardo = [.5, .6]; p.ciglia = .4; p.cS = .5; p.sorriso = -.2; p.storta = .5; return p; },
  /** Bussa. */
  bussa(t, m) { const p = vivo(t, m), u = t % 1.6, w = u < .75 ? Math.pow(Math.max(0, Math.sin(u / .25 * Math.PI)), 2) : 0; b(p, 'D', { p: [.20, 1.33, .34 + .07 * w], gomito: [.9, -1, -.1], dita: [-.1, .75, .45], palmo: [-.05, .3, 1], forma: MANI.pugno }); p.busto.rx = .04; p.testa.ry = -.12; p.ciglia = .4; return p; },
  /** Mani dietro la schiena: guarda i cantieri. */
  umarell(t, m) { const p = vivo(t, m), w = sin(t, 4); for (const [l, y] of [['S', 0], ['D', .05]]) b(p, l, { p: [.03, .90 + y, -.22], gomito: [1, -.1, -.4], dita: [-.9, -.25, 0], palmo: [0, .1, -1], forma: MANI.rilassata }); p.busto.rx = .13; p.testa.rx = -.10; p.testa.ry = .16 * w; p.ciglia = .3; p.aggrotta = .35; p.sorriso = -.1; p.storta = .3; return p; },
  /** Si pavoneggia: aggiusta il colletto. */
  colletto(t, m) { const p = vivo(t, m), w = sin(t, .8); for (const l of due) b(p, l, { p: [.13, 1.215 + .012 * w, .20], gomito: [1, -.5, -.1], dita: [-.40, .75, -.20], palmo: [-.3, -.2, -1], forma: MANI.pigna }); p.testa.rx = -.10; p.testa.rz = .05 * w; p.occhi = Math.min(p.occhi, .62); p.ciglia = .4; p.sorriso = .7; p.storta = .5; return p; },
  /** Saluto con il cappello (o la mano alla fronte). */
  rispetti(t, m) { const p = vivo(t, m), u = curva.dolce(clamp(.5 + .8 * sin(t, 2.4))); b(p, 'D', { p: [.24, mix(1.60, 1.70, u), mix(.18, .22, u)], gomito: [1, -.6, 0], dita: [-.80, .50, .05], palmo: [0, -.8, .4], forma: MANI.tesa }); p.testa.rx = .12 * (1 - u); p.sorriso = .7; p.ciglia = .5; return p; },
  // ---------------------------------------------------------------- mestieri
  /** Timbra: alza e picchia sul bancone. q.h = altezza del piano (.95). */
  timbra(t, m, q = {}) { const p = vivo(t, m), h = q.h ?? .95, u = colpo(t, q.giro || 1); b(p, 'D', { p: [.13, h + .09 + .30 * u, .38 - .05 * u], gomito: [.9, -.6, -.3], dita: [-.15, -.9, .25], palmo: [-.9, -.1, -.3], forma: MANI.pugno }); b(p, 'S', { p: [.12, h + .06, .36], gomito: [.9, -.4, -.3], dita: [-.35, -.05, 1], palmo: [0, -1, 0], forma: MANI.tesa }); p.busto.rx = .10 - .05 * u; p.testa.rx = .16; p.occhi = Math.min(p.occhi, .55); return p; },
  /** Canta: una mano sul petto, l'altra si apre. */
  canta(t, m) { const p = vivo(t, m), w = sin(t, 4), v = .5 + .5 * sin(t, 1); b(p, 'S', { p: [.02, 1.14, .235], gomito: [1, -.6, -.1], dita: [-.88, .35, .02], palmo: [0, 0, -1], forma: MANI.aperta }); b(p, 'D', { p: [.52 + .03 * w, 1.32 + .06 * w, .24], gomito: [.3, -1, -.3], dita: [.72, .55, .38], palmo: [-.1, .8, .5], forma: MANI.aperta }); p.busto.rx = -.06; p.busto.rz = .04 * w; p.testa.rx = -.16; p.testa.rz = .06 * w; p.occhi = .18; p.ciglia = 1; p.aggrotta = -.7; p.bocca = .55 + .4 * v; p.larga = -.35; p.sorriso = .2; return p; },
  /** Tiene il microfono davanti alla bocca. q.parla = la bocca si muove da sola. */
  microfono(t, m, q = {}) { const p = vivo(t, m), w = sin(t, 2); b(p, 'D', { p: [.100, 1.235, .315], gomito: [1, -.8, -.05], dita: [-.70, .35, -.30], palmo: [-.35, .20, -1], forma: MANI.pugno }); b(p, 'S', { p: [.44, 1.12 + .05 * w, .28], gomito: [.6, -1, -.3], dita: [.45, .5, .7], palmo: [-.2, .9, .3], forma: MANI.aperta }); p.testa.rz = .05 * w; p.ciglia = .7; p.sorriso = .8; if (q.parla) p.bocca = clamp(.4 + .4 * Math.sin(t * 17)); return p; },
  /** Scatta una foto: macchina davanti all'occhio. */
  scatta(t, m) { const p = vivo(t, m); for (const l of due) b(p, l, { p: [.115, 1.480, .330], gomito: [1, -.9, 0], dita: [-.45, .80, .12], palmo: [-.75, 0, -.55], forma: [[.55, .75, .05], [.7, .9, 0], [.75, .9, 0], [.8, .9, 0], [.6, .2, .4]] }); p.busto.rx = .07; p.testa.rx = .02; p.chiudeS = 1; p.ciglia = .3; p.sorriso = .4; p.spalle = .3; return p; },
  /** Il selfie: braccio lungo, faccia in posa. */
  selfie(t, m) { const p = vivo(t, m), w = sin(t, 2); b(p, 'D', { p: [.40, 1.52 + .01 * w, .40], gomito: [.6, -1, -.1], dita: [-.10, .9, .1], palmo: [-.35, -.1, -1], forma: MANI.presa }); b(p, 'S', { p: [.31, 1.40, .26], gomito: [1, -.9, -.1], dita: [.10, 1, .12], palmo: [0, 0, 1], forma: MANI.due }); p.testa.rz = -.14; p.testa.ry = -.16; p.testa.rx = -.05; p.busto.rz = -.05; p.ciglia = .9; p.sorriso = 1; p.larga = -.4; return p; },
  /** Magia: le dita ballano verso qualcosa. */
  magia(t, m) { const p = vivo(t, m), w = sin(t, 1.2), f = k => [0, 1, 2, 3].map(i => { const v = .35 + .30 * sin(t, .7, i * .17 + k); return [v, v, [.28, .08, -.10, -.30][i]]; }).concat([[.25, .8, .1]]); b(p, 'S', { p: [.24, 1.26 + .04 * w, .40], gomito: [.9, -.8, -.2], dita: [-.10, .35, 1], palmo: [-.1, -1, .4], forma: f(0) }); b(p, 'D', { p: [.24, 1.26 - .04 * w, .40], gomito: [.9, -.8, -.2], dita: [-.10, .35, 1], palmo: [-.1, -1, .4], forma: f(.4) }); p.busto.rx = .07; p.testa.rx = .05; p.occhi = 1.15; p.ciglia = -.1; p.cS = 1; p.sorriso = .6; p.storta = .5; return p; },
  /** Assaggia dal cucchiaio: porta alla bocca, chiude gli occhi. */
  assaggia(t, m) { const p = vivo(t, m), u = ((t / 3) % 1 + 1) % 1, k = curva.dolce(tra(u, .05, .28)) * (1 - curva.dolce(tra(u, .72, .95))); b(p, 'D', { p: [mix(.22, .105, k), mix(1.06, 1.318, k), mix(.36, .275, k)], gomito: [1, -.7, -.1], dita: [-.75, mix(.05, .35, k), mix(.4, -.1, k)], palmo: [-.2, .3, -1], forma: MANI.pigna }); b(p, 'S', { p: [.09, mix(1.0, 1.13, k), .33], gomito: [.9, -.8, -.2], dita: [-.5, .1, .8], palmo: [0, 1, 0], forma: MANI.aperta }); const g = k > .85 ? 1 : 0; p.occhi = g ? .12 : p.occhi; p.ciglia = .4 + .5 * k; p.sorriso = .3 + .6 * g; p.testa.rx = .04; p.bocca = k > .55 && k < .95 ? .35 : 0; return p; },
  /** Mescola nella pentola. q.h = altezza del bordo (1.02). */
  mescola(t, m, q = {}) { const p = vivo(t, m), a = t * 2 * Math.PI / (q.giro || 1.6), h = q.h ?? 1.02; b(p, 'D', { p: [.09 + .05 * Math.cos(a), h + .13, .38 + .045 * Math.sin(a)], gomito: [1, -.5, -.2], dita: [-.35, -.8, .35], palmo: [-.6, 0, -.8], forma: MANI.pugno }); b(p, 'S', { p: [.24, h + .02, .30], gomito: [.9, -.6, -.4], dita: [-.2, -.1, 1], palmo: [-.6, -.8, 0], forma: MANI.presa }); p.testa.rx = .20; p.busto.rx = .07; p.busto.rz = .02 * Math.sin(a); p.sorriso = .4; return p; },
  /** Affetta sul tagliere. q.h = altezza del piano (.95). */
  affetta(t, m, q = {}) { const p = vivo(t, m), h = q.h ?? .95, w = Math.abs(sin(t, .5)); b(p, 'D', { p: [.10, h + .10 + .055 * w, .37 - .02 * w], gomito: [1, -.4, -.3], dita: [-.30, -.35, .9], palmo: [-1, 0, -.1], forma: MANI.pugno }); b(p, 'S', { p: [.10, h + .07, .37], gomito: [1, -.3, -.2], dita: [-.55, -.55, .6], palmo: [0, -.7, -.4], forma: MANI3.artiglio }); p.testa.rx = .24; p.busto.rx = .09; return p; },
  /** Versa da una bottiglia. */
  versa(t, m) { const p = vivo(t, m), w = sin(t, 3); b(p, 'D', { p: [.22, 1.24 + .01 * w, .36], gomito: [1, -.4, -.1], dita: [-.80, -.15, .40], palmo: [-.2, .4, -1], forma: MANI.presa }); b(p, 'S', { p: [.05, 1.04, .38], gomito: [1, -.6, -.2], dita: [-.7, .25, .5], palmo: [-.3, .4, -.8], forma: MANI.tazza }); p.testa.rx = .15; p.testa.rz = -.05; p.sorriso = .5; return p; },
  /** Spazza (la scopa va tenuta in D). */
  spazza(t, m) { const p = vivo(t, m), w = sin(t, 1); b(p, 'D', { p: [.06 + .07 * w, 1.16, .30], gomito: [1, -.3, -.2], dita: [-.85, -.10, .35], palmo: [0, -.3, -1], forma: MANI.pugno }); b(p, 'S', { p: [.10 + .05 * w, .93, .34], gomito: [1, -.4, -.3], dita: [-.85, .05, .35], palmo: [0, .2, -1], forma: MANI.pugno }); p.busto.rx = .14; p.busto.ry = .13 * w; p.testa.rx = .15; p.bacino.x = .025 * w; return p; },
  /** Scrive, in piedi a un banco o seduto. q.h = altezza del piano. */
  scrive(t, m, q = {}) { const p = vivo(t, m), h = q.h ?? .95, w = sin(t, .33), v = ((t / 2.4) % 1); b(p, 'D', { p: [.16 - .10 * v + .004 * w, h + .085 + .006 * w, .36], gomito: [.9, -.5, -.35], dita: [-.35, -.5, .8], palmo: [-.7, -.7, 0], forma: MANI3.penna }); b(p, 'S', { p: [.17, h + .06, .33], gomito: [.9, -.4, -.3], dita: [-.65, -.1, .8], palmo: [0, -1, 0], forma: MANI.rilassata }); p.testa.rx = .27; p.busto.rx = .10; p.testa.rz = .05; return p; },
  /** Legge tenendo il libro (o il giornale) con due mani. */
  legge(t, m, q = {}) { const p = vivo(t, m), w = sin(t, 5); for (const l of due) b(p, l, { p: [q.largo ?? .15, (q.y ?? 1.13) + .004 * sin(t, 3), .33], gomito: [.9, -1, -.1], dita: [-.35, .55, .55], palmo: [-.55, .45, -.7], forma: MANI.presa }); p.testa.rx = .20; p.testa.ry = .05 * w; p.sguardo = [.3 * w, -.55]; p.occhi = Math.min(p.occhi, .78); return p; },
  /** Scrive alla tastiera. q.h = altezza del piano (.76), da seduto. */
  tastiera(t, m, q = {}) { const p = vivo(t, m), h = q.h ?? .95, f = k => [0, 1, 2, 3].map(i => { const v = .42 + .22 * Math.max(0, Math.sin(t * 17 + i * 2.1 + k)); return [v, .55, [.1, .03, -.04, -.12][i]]; }).concat([[.35, .5, .2]]); for (const [l, k] of [['S', 0], ['D', 3]]) b(p, l, { p: [.12, h + .085, .35], gomito: [.9, -.6, -.4], dita: [-.14, -.12, 1], palmo: [0, -1, -.1], forma: f(k) }); p.testa.rx = .13; p.busto.rx = .05; p.occhi = Math.min(p.occhi, .85); return p; },
  /** Al volante, seduto. q.y e q.z = centro del volante. */
  volante(t, m, q = {}) { const p = vivo(t, m), w = .10 * sin(t, 2.2) * (q.w ?? 1), y = q.y ?? 1.06, z = q.z ?? .42, r = q.r ?? .17; due.forEach((l, i) => { const s = i ? -1 : 1, a = w + (i ? Math.PI - .15 : .15); b(p, l, { mondo: [r * Math.cos(a), y + r * Math.sin(a) * .85, z + r * Math.sin(a) * .35 - .04], gomito: [.9, -.8, -.3], dita: [-.25, .35, .9], palmo: [-.7, -.1, .6], forma: MANI.pugno }); }); p.busto.rx = .04; p.testa.ry = .06 * sin(t, 3.4); return p; },
  /** Taglia i capelli a chi gli sta seduto davanti. */
  taglia(t, m) { const p = vivo(t, m), w = Math.abs(sin(t, .35)), v = sin(t, 3); b(p, 'D', { p: [.10 + .05 * v, 1.24, .36], gomito: [1, -.4, -.1], dita: [-.65, .10, .6], palmo: [-.2, .2, -1], forma: [[.2 + .4 * w, .4, .12], [.5, .5, 0], [.9, .9, 0], [1.1, 1.1, 0], [.4, .2 + .3 * w, .2]] }); b(p, 'S', { p: [.08, 1.27, .34], gomito: [1, -.4, -.1], dita: [-.4, .15, .8], palmo: [-.3, -.9, 0], forma: MANI.pigna }); p.testa.rx = .15; p.testa.rz = .06 * v; p.busto.rx = .08; p.cS = .5; return p; },
  /** Martella. q.h = altezza del colpo. */
  martella(t, m, q = {}) { const p = vivo(t, m), h = q.h ?? .95, u = colpo(t, q.giro || .8); b(p, 'D', { p: [.18, h + .12 + .38 * u, .36 - .10 * u], gomito: [1, -.5, -.3], dita: [-.10, .15 + .75 * u, 1 - .6 * u], palmo: [-1, 0, 0], forma: MANI.pugno }); b(p, 'S', { p: [.12, h + .07, .36], gomito: [1, -.3, -.2], dita: [-.5, -.2, .8], palmo: [0, -.9, -.3], forma: MANI.presa }); p.busto.rx = .13 - .06 * u; p.testa.rx = .18; p.aggrotta = .3; return p; },
  /** Dipinge su una tela davanti. */
  dipinge(t, m) { const p = vivo(t, m), a = sin(t, 1.7), c = sin(t, 2.9); b(p, 'D', { p: [.20 + .10 * a, 1.30 + .08 * c, .42], gomito: [.9, -.8, -.2], dita: [-.2, .35, .9], palmo: [-.8, -.3, -.2], forma: MANI3.penna }); b(p, 'S', { p: [.24, 1.08, .28], gomito: [.8, -1, -.3], dita: [-.1, .15, 1], palmo: [0, 1, 0], forma: MANI.aperta }); p.testa.rz = .10 * sin(t, 4); p.occhi = Math.min(p.occhi, .75); p.cS = .6; p.sorriso = .3; return p; },
  /** Benedice o giura: mano alzata, solenne. */
  solenne(t, m) { const p = vivo(t, m); b(p, 'D', { p: [.34, 1.47, .20], gomito: [1, -1, 0], dita: [0, 1, .02], palmo: [0, 0, 1], forma: MANI.tesa }); b(p, 'S', { p: [-.01, 1.13, .24], gomito: [1, -.6, -.1], dita: [-.95, .25, 0], palmo: [0, 0, -1], forma: MANI.tesa }); p.testa.rx = -.05; p.ciglia = .4; p.sorriso = 0; return p; },
  /** Porta un vassoio alto, cammina o sta fermo. */
  brandisce(t, m) { const p = vivo(t, m), w = sin(t, .5); b(p, 'D', { p: [.34, 1.52 + .02 * w, .10], gomito: [1, -.8, 0], dita: [.05, .4, .9], palmo: [-1, 0, 0], forma: MANI.pugno }); b(p, 'S', { p: [.215, 1.0, .06], gomito: [1, 0, -.35], dita: [-.5, -.55, .55], palmo: [-.75, .1, -.3], forma: MANI.tesa }); p.busto.rx = -.04; p.aggrotta = .5; p.sorriso = .6; p.bocca = .5; return p; },
  /** Culla un neonato. */
  culla(t, m) { const p = vivo(t, m), w = sin(t, 2); b(p, 'S', { p: [-.02, 1.06, .27], gomito: [1, -.7, -.1], dita: [-1, .15, .25], palmo: [0, .7, -.7], forma: MANI.presa }); b(p, 'D', { p: [.02, 1.02, .29], gomito: [1, -.7, -.1], dita: [-1, .1, .25], palmo: [0, .8, -.6], forma: MANI.presa }); p.busto.rz = .05 * w; p.bacino.x = .03 * w; p.testa.rx = .20; p.testa.rz = -.10; p.occhi = Math.min(p.occhi, .6); p.ciglia = .6; p.aggrotta = -.4; p.sorriso = .9; return p; },
  /** Balla il lento con le braccia su (o la danza di paese). */
  saltella(t, m) { const p = vivo(t, m), u = Math.abs(sin(t, 1)), a = sin(t, 2); p.corpo.y = .07 * u; for (const [l, s] of [['S', 1], ['D', -1]]) { b(p, l, { p: [.215, 1.0, .06], gomito: [1, 0, -.35], dita: [-.5, -.55, .55], palmo: [-.75, .1, -.3], forma: MANI.pugno }); p['p' + l] = { p: [.10, .08 + .10 * Math.max(0, s * a), .10 * Math.max(0, s * a)], rx: -.2 * Math.max(0, s * a) }; } p.busto.ry = .16 * a; p.testa.ry = -.12 * a; p.ciglia = .9; p.sorriso = 1; p.bocca = .4; return p; },
};
for (const [n, f] of Object.entries(GESTI)) if (!ATTI[n]) ATTI[n] = f;
/** Facce in piu'. chiudeS e chiudeD (0..1) chiudono un occhio solo: l'occhiolino. */
export const FACCE2 = {
  furba: { sorriso: .75, storta: .8, cS: .9, cD: -.35, occhi: .74, sguardo: [.55, 0], testa: [.03, .05, -.09] },
  occhiolino: { sorriso: .9, storta: .7, chiudeD: 1, cD: -.7, cS: .7, testa: [.02, 0, -.12] },
  imbarazzata: { sorriso: .35, larga: .8, bocca: .12, ciglia: .7, aggrotta: -.7, sguardo: [-.8, .2], testa: [.05, .08, .06], spalle: .6 },
  disgustata: { sorriso: -.8, storta: .7, larga: .6, bocca: .18, aggrotta: .55, ciglia: -.1, occhi: .5, testa: [-.05, -.10, .10] },
  estasiata: { occhi: .14, ciglia: 1.1, aggrotta: -.5, sorriso: 1, testa: [-.16, 0, .08] },
  malinconica: { occhi: .62, ciglia: .35, aggrotta: -.7, sorriso: -.2, sguardo: [.6, .25], testa: [.02, .10, .08] },
  concentrata: { occhi: .66, aggrotta: .55, ciglia: -.2, sorriso: -.05, storta: .4, sguardo: [0, -.4], testa: [.10, 0, 0] },
  brilla: { occhi: .5, cS: .8, cD: -.1, sorriso: .85, storta: -.8, larga: .3, bocca: .15, testa: [-.04, 0, .16] },
  delusa: { occhi: .55, ciglia: -.1, aggrotta: -.6, sorriso: -.75, sguardo: [0, -.35], testa: [.09, 0, -.05], spalle: -.15 },
  commossa: { occhi: 1.12, ciglia: .8, aggrotta: -1.1, sorriso: .35, bocca: .1, testa: [-.03, 0, .09] },
  sospettosa: { occhi: .45, cS: .6, cD: -.5, aggrotta: .35, sorriso: -.3, storta: .5, sguardo: [-.75, 0], testa: [.04, .12, 0] },
  golosa: { occhi: 1.18, ciglia: 1, sorriso: 1, bocca: .3, larga: .2, sguardo: [0, -.45], testa: [.05, 0, .05] },
  beata: { occhi: .12, ciglia: .4, sorriso: .75, testa: [-.05, 0, .06] },
  perplessa: { occhi: 1, cS: 1.1, cD: -.2, sorriso: -.35, storta: -.5, larga: -.2, testa: [0, -.06, .12] },
  sfinita: { occhi: .3, ciglia: -.2, aggrotta: -.8, sorriso: -.5, bocca: .3, larga: -.3, testa: [.14, 0, .14], spalle: -.2 },
  trionfante: { occhi: .8, ciglia: .6, sorriso: 1, bocca: .55, larga: .6, testa: [-.15, 0, 0] },
  presuntuosa: { occhi: .5, cS: .9, cD: .5, sorriso: .3, storta: .7, testa: [-.17, .05, .05] },
  sconvolta: { occhi: 1.35, ciglia: 1.4, aggrotta: -1.1, bocca: 1, larga: -.3, sorriso: -.8, testa: [-.06, 0, 0], spalle: .7 },
};
for (const [n, f] of Object.entries(FACCE2)) if (!FACCE[n]) FACCE[n] = f;

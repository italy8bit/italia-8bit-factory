// [PROPOSTA] "Come funziona un'azienda italiana" rifatta in Manifesto (chiesta da Andrei, 31/12/2026): il titolare con le cose sue (ritratto, grafico della crisi, cappello da capitano) e il canottino di chi rema.
import { Modello, boxR, box, unisci, cil, telo, tubo, estrudi, poli, rett, disco, ell, cap, toro, FAM } from '../forme.js';
import { VOLTI } from './cast.js';
import { volto } from './compagnia.js';
import { COPRICAPI } from './acconciature.js';
const G = 6.28318, R90 = Math.PI / 2, sen = Math.sin, cos = Math.cos;

/** Il titolare: pelato, due ciuffi grigi ai lati, baffoni, occhiali, giacca blu e cravatta rossa, come nel video vecchio. */
VOLTI.titolare = volto({ seme: 143, capelli: ['ciuffiLati', 'bianco'], barba: ['tricheco', 'bianco'], lenti: ['pince', 'bianco'], forma: { testa: 'tonda', naso: 'patata', corpo: 'pancione', sopracciglia: 1.35 }, vestito: 'giacca' }, 'titolare');
{ const V = VOLTI.titolare, plasma = V.dopo; V.dopo = (m, o) => { plasma(m, o); for (const q of m.pezzi) if (q.parte === 'arcoC') Object.assign(q, { fam: FAM.bianco, scuro: false }); }; }      // sopracciglia bianche come nel ritratto: nere, sotto la visiera, sembravano una frangetta

/** Il ritratto del titolare, appeso dietro al titolare. */
export function ritrattoCapo(o = {}) {
  const m = new Modello('ritrattoCapo'), w = .74, h = .94, z = .035; m.p('cornice', 'bianco', estrudi(rett(-w / 2 - .09, -.09, w + .18, h + .18), .07, [rett(-w / 2, 0, w, h)], .018), { lucido: .8 }).p('tela', 'verde', box(w, h, .02), { luce: .06 });
  const f = (n, c, g, k = 0, x = {}) => m.p(n, c, g, { z: z + k * .008, luce: .05, ...x });
  f('giaccaR', 'blu', estrudi(poli([[-.36, .01], [.36, .01], [.33, .20], [.14, .30], [-.14, .30], [-.33, .20]]), .012)); f('camiciaR', 'bianco', estrudi(poli([[-.10, .30], [.10, .30], [0, .04]]), .010), 1); f('cravattaR', 'rosso', estrudi(poli([[-.030, .27], [.030, .27], [.040, .10], [0, .05], [-.040, .10]]), .010), 2);
  f('testaR', 'bianco', estrudi(disco(0, .54, .205, 30), .012).scale(1, 1, 1), 2, { pelle: true }); f('ciuffiR', 'bianco', unisci([-1, 1].map(s => ell(.055, .085, .012, 14).translate(s * .205, .50, 0))), 3); f('nasoR', 'rosso', ell(.040, .038, .012, 14), 4, { y: .50 }); f('baffiR', 'bianco', unisci([-1, 1].map(s => ell(.082, .034, .012, 14).rotateZ(-s * .28).translate(s * .062, .432, 0))), 5);
  f('occhialiR', 'blu', unisci([-1, 1].map(s => toro(.052, .009, G, 18).translate(s * .078, .575, 0)).concat([box(.05, .012, .01).translate(0, .572, 0)])), 5); f('occhiR', 'blu', unisci([-1, 1].map(s => ell(.014, .018, .01, 10).translate(s * .078, .572, 0))), 5); f('cigliaR', 'bianco', unisci([-1, 1].map(s => box(.09, .020, .01).rotateZ(s * .12).translate(s * .078, .635, 0))), 5); return m;
}
/** Il grafico della crisi: una freccia rossa che va giu'. Senza scritte. */
export function graficoCrisi(o = {}) {
  const m = new Modello('graficoCrisi'), w = .92, h = .70, P = [[-.36, .56], [-.18, .44], [-.06, .50], [.12, .27], [.20, .33], [.32, .13]]; m.p('cornice', 'blu', boxR(w + .08, h + .08, .035, .012), { y: -.04 }).p('foglio', 'bianco', box(w, h, .02), { z: .018, luce: .10, motivo: 'griglia', passo: .115, colore2: 'azzurro' });
  m.p('barre', 'azzurro', unisci([.40, .33, .36, .20, .12].map((q, i) => box(.09, q, .012).translate(-.32 + i * .155, .04, .034)))); const T = []; for (let i = 0; i + 1 < P.length; i++) T.push(cap([...P[i], .048], [...P[i + 1], .048], .020, .020, 8)); T.push(estrudi(poli([[.395, .02], [.375, .185], [.255, .095]]), .02).translate(0, 0, .040)); m.p('freccia', 'rosso', unisci(T), { luce: .15 }); return m;
}
/** Il cappello da capitano da solo: si posa su una testa con "addosso": [attore, "testa"]. */
export function berrettoCapitano(o = {}) { const m = new Modello('berrettoCapitano'); m.nodo('testa'); COPRICAPI.capitano(m, 'bianco', 'blu', 1.05); return m; }
/** Il canottino gonfiabile di chi rema: prua verso z, acqua a y = 0. m.scalmi = dove poggiano i remi. */
export function canottino(o = {}) {
  const m = new Modello('canottino'), L = 1.12, W = .66, giro = (k, y, a = 0) => Array.from({ length: 22 }, (_, i) => { const q = i / 22 * G, c = cos(q), s = sen(q); return [k * W * s * (1 - .12 * Math.max(0, c) ** 2), y + .13 * Math.max(0, c) ** 3 + a, k * L * c]; });
  m.nodo('barca'); m.p('tubo', o.colore || 'rosso', tubo(giro(1, .15), .175, 88, 14, true), { su: 'barca', lucido: .9 }).p('cima', 'bianco', tubo(giro(1.06, .23), .020, 88, 6, true), { su: 'barca' }).p('fondo', 'blu', telo((u, v) => { const q = u * G; return [W * v * sen(q), .07, L * v * cos(q)]; }, 40, 3, 1), { su: 'barca', scuro: true, lucido: .1 });
  m.p('panca', 'bianco', boxR(1.14, .06, .24, .02), { su: 'barca', y: .20, z: -.30 }).p('scalmi', 'blu', unisci([-1, 1].flatMap(s => [cil(.045, .035, .10, 12).translate(s * .70, .30, .10), toro(.055, .016, G, 16).rotateX(R90).translate(s * .70, .42, .10)])), { su: 'barca' }).p('valvola', 'bianco', unisci([-1, 1].map(s => ell(.035, .02, .035, 10).translate(s * .40, .43, .86))), { su: 'barca' }); m.scalmi = [[-.70, .42, .10], [.70, .42, .10]];
  m.muovi = t => { const b = m.nodi.barca; b.position.y = .018 * sen(t * Math.PI); b.rotation.x = .020 * sen(t * Math.PI + .8); b.rotation.z = .014 * sen(t * Math.PI * .5); return m; }; m.muovi(0); return m;
}
/** Un remo: impugnatura nell'origine, pala verso z. Con "mano" e "mira" nella regia parte dalla mano e passa dallo scalmo. */
export function remoA(o = {}) { const m = new Modello('remoA'), l = o.l || 1.75; m.p('manico', 'bianco', unisci([cap([0, 0, -.13], [0, 0, l], .021, .021, 10)])).p('presa', 'blu', cap([0, 0, -.15], [0, 0, .10], .029, .029, 10)).p('pala', o.colore || 'rosso', unisci([boxR(.19, .46, .022, .008).rotateX(R90).translate(0, 0, l - .05)])); return m; }
/** La cima di traino fra due punti del mondo: si tende e si allenta coi colpi di remo. */
export function cimaTraino(o = {}) { const m = new Modello('cimaTraino'), A = o.a || [0, 0, 0], B = o.b || [0, 1, -2], f = t => { const k = .16 + .10 * sen(t * Math.PI + (o.fase || 0)); return unisci([tubo(Array.from({ length: 9 }, (_, i) => { const u = i / 8; return [A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u - k * 4 * u * (1 - u), A[2] + (B[2] - A[2]) * u]; }), .026, 30, 7)]); }; m.p('cimaT', 'bianco', f(0), { vivo: f, lucido: .1 }); return m; }

// Il soffitto di Michelangelo, versione ufficio [PROPOSTA]: due braccia che si cercano fra le nuvole e in mezzo il modulo timbrato. Composizione nostra: niente copie di opere vere.
import { T, Modello, box, boxR, cap, ell, cil, toro, unisci } from '../forme.js';
const P2 = Math.PI / 2, LD = [.074, .083, .079, .063];
/** Mano e avambraccio distesi lungo +x. dita = [piega1, piega2] per indice, medio, anulare, mignolo; pollice = [apre, piega]; polso = di quanto cade. */
function braccio(dita, pollice, polso = 0, lungo = .23) {
  const V = (...a) => new T.Matrix4().multiplyMatrices(...a), tr = (x, y, z) => new T.Matrix4().makeTranslation(x, y, z), rx = a => new T.Matrix4().makeRotationX(a), rz = a => new T.Matrix4().makeRotationZ(a), pelle = [], B = rx(-polso);
  const P = (M, g) => pelle.push(g.applyMatrix4(V(B, M))); P(tr(0, 0, 0), cap([0, .03, 0], [0, -.03, 0], .031, .033, 14)); P(tr(0, 0, 0), boxR(.088, .1, .036, .017).translate(0, -.1, 0));
  LD.forEach((L, i) => { const r = i === 3 ? .0125 : .0142, A = V(tr(.0335 - i * .0225, i === 3 ? -.088 : -.095, 0), rx(dita[i][0])); P(A, cap([0, .01, 0], [0, -L * .54, 0], r, r * .97, 10)); P(V(V(A, tr(0, -L * .54, 0)), rx(dita[i][1])), cap([0, 0, 0], [0, -L * .46 + r, 0], r * .97, r * .84, 10)); });
  const Q = V(V(tr(.036, -.034, .006), rz(pollice[0])), rx(pollice[1])); P(Q, cap([0, .004, 0], [0, -.05, 0], .0185, .0165, 10)); P(V(Q, tr(0, -.05, 0)), cap([0, 0, 0], [0, -.036, 0], .0165, .013, 10)); pelle.push(cap([0, .02, 0], [0, lungo * .62, 0], .030, .040, 14));
  return unisci(pelle).rotateY(P2 * .62).rotateZ(P2);
}
/** m sta nel piano (x a destra, y in alto, z verso chi guarda); per il soffitto si gira con rx: 90. */
export function affresco(o = {}) {
  const m = new Modello('affresco'), W = o.w || 2.7, H = o.h || 2.5, A1 = { alfa: 1, ombra: false }; m.separato = true;
  m.p('cieloA', 'azzurro', box(W, H, .02).translate(0, -H / 2, -.02), { ...A1, luce: .12 }).p('corniceA', 'rosso', unisci([[-1, 0], [1, 0]].map(([s]) => box(.10, H + .10, .07).translate(s * W / 2, -H / 2 - .05, 0)).concat([-1, 1].map(s => box(W + .10, .10, .07).translate(0, s * H / 2 - .05, 0)))), A1).p('filettoA', 'bianco', unisci([-1, 1].flatMap(s => [box(.035, H - .1, .05).translate(s * (W / 2 - .09), -H / 2 + .05, 0), box(W - .16, .035, .05).translate(0, s * (H / 2 - .09) - .017, 0)])), A1);
  const nube = (x, y, k, l = 1) => [ell(.34 * k * l, .15 * k, .05), ell(.20 * k, .17 * k, .07).translate(-.10 * k, .09 * k, .01), ell(.17 * k, .14 * k, .07).translate(.14 * k, .07 * k, .01), ell(.13 * k, .10 * k, .05).translate(-.28 * k * l, .02 * k, 0)].map(g => g.translate(x, y, .01));
  m.p('nubiA', 'bianco', unisci([...nube(-.80, .84, .8), ...nube(.86, -.86, .9), ...nube(.05, -1.02, .7)]), { ...A1, luce: .15 });
  m.p('nubiB', 'bianco', unisci([...nube(-.84, -.72, 1.35), ...nube(.84, .70, 1.35)]).translate(0, 0, .40), { ...A1, luce: .15 });
  const s = o.s || 3.7, G = (g, s2 = 1) => g.scale(s, s * s2, s), sin = braccio([[.10, .28], [.42, .55], [.62, .62], [.70, .60]], [.35, .25], .45), des = braccio([[-.02, .06], [.62, .85], [.85, .95], [.95, .95]], [.55, .5], -.05);
  m.nodo('sinA', { x: -.58, y: -.40, z: .16, rz: .34 }); m.p('pelleSA', 'bianco', G(sin), { ...A1, su: 'sinA', pelle: true }).p('manicaSA', 'rosso', G(unisci([cap([-.12, 0, 0], [-.17, -.01, 0], .056, .064, 16), toro(.054, .012, 6.2832, 18).rotateY(P2).translate(-.105, 0, 0)])), { ...A1, su: 'sinA' });
  m.nodo('desA', { x: .60, y: .38, z: .18, rz: Math.PI + .34 }); m.p('pelleDA', 'bianco', G(des, -1), { ...A1, su: 'desA', pelle: true }).p('manicaDA', 'bianco', G(cap([-.13, 0, 0], [-.17, 0, 0], .050, .060, 16)), { ...A1, su: 'desA' }).p('mezzaManica', 'blu', G(unisci([cap([-.10, 0, 0], [-.13, 0, 0], .049, .053, 16), toro(.050, .008, 6.2832, 18).rotateY(P2).translate(-.09, 0, 0)])), { ...A1, su: 'desA' });
  m.nodo('modulo', { x: .02, y: .02, z: .10, rz: -.14 }); m.p('foglioA', 'bianco', boxR(.44, .58, .016, .02).translate(0, -.29, 0), { ...A1, su: 'modulo', luce: .2 }).p('righeA', 'blu', unisci([.20, .13, .06, -.01].map((y, i) => box(i === 3 ? .18 : .32, .022, .01).translate(i === 3 ? -.07 : 0, y, .014))), { ...A1, su: 'modulo' }).p('timbroA', 'verde', unisci([toro(.085, .014, 6.2832, 24).translate(.07, -.15, .014), cap([.03, -.15, .016], [.06, -.185, .016], .012, .012, 6), cap([.06, -.185, .016], [.115, -.11, .016], .012, .012, 6)]), { ...A1, su: 'modulo', luce: .3 });
  return m;
}

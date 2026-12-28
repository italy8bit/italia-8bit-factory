// La scala di servizio del Louvre: pietra, una lampadina, la porta chiusa sul cortile. [PROPOSTA]
// set: { "apre": [da, a] } = i secondi in cui la porta si apre: entra il giorno.
import * as E from '/js/elementi/tutti.js';
import { Modello, box, boxR, unisci, cil, cap, sfera, estrudi, rett, arco } from '/js/forme.js';
import { tra, curva } from '/js/palco.js';
import { visi, lume } from './_base.js';
export function luogo(p, o = {}, z = {}) {
  const m = p.metti(new Modello('scala')), Z = -1.7, L = 1.75, H = 3.3, u = t => o.apre ? curva.dolce(tra(t, o.apre[0], o.apre[1])) : o.aperta || 0;
  m.p('pavimento', 'blu', box(2 * L, .02, 7), { y: -.012, z: 1.7, motivo: 'griglia', passo: .55, colore2: 'azzurro', alfa: 1, lucido: .3 }).p('parete', 'azzurro', estrudi(rett(-L, 0, 2 * L, H), .14, [rett(-.16, 0, 1.12, 2.25)]), { z: Z - .07, motivo: 'mattoni', passo: .34, alfa: 1, lucido: .1, scuro: true }).p('fianchi', 'azzurro', unisci([-1, 1].map(s => box(.14, H, 7).translate(s * L, 0, 1.7))), { motivo: 'mattoni', passo: .34, alfa: 1, lucido: .1, scuro: true }).p('soffitto', 'blu', box(2 * L, .1, 7), { y: H, z: 1.7, scuro: true, ombra: false });
  // i gradini che scendono dal museo, a sinistra
  m.p('gradini', 'bianco', unisci(Array.from({ length: 7 }, (_, i) => box(.92, .19 * (i + 1), .30).translate(-1.24, 0, .75 - i * .30))), { alfa: 1 }).p('ringhiera', 'rosso', unisci([cap([-.76, 1.02, .95], [-.76, 2.30, -1.05], .024), ...[0, 2, 4, 6].map(i => cap([-.76, .19 * (i + 1), .75 - i * .30], [-.76, .19 * (i + 1) + .96, .75 - i * .30], .012))]), { lucido: .9 });
  const f = p.metti(new Modello('cortile')); f.p('luceFuori', 'azzurro', box(3, 3.4, .02), { x: .4, z: Z - 1.9, luce: .95, ombra: false }).p('muroF', 'bianco', box(3, 1.15, .05), { x: .4, z: Z - 1.6, luce: .45, motivo: 'mattoni', passo: .3 }); const po = p.metti(E.porta({ w: 1.12, h: 2.25, colore: 'verde', telaio: 'bianco', lato: -1 }), { x: .40, z: Z + .05 });
  const la = p.metti(new Modello('lampadina')); la.p('filoL', 'blu', cap([0, 0, 0], [0, -.55, 0], .008)).p('piattoL', 'verde', cil(.05, .17, .09, 20).translate(0, -.62, 0)).p('bulboL', 'bianco', sfera(.05, 12).translate(0, -.64, 0), { luce: 1, ombra: false }); la.radice.position.set(.25, H, .15); p.metti(E.cassa({ w: .5, h: .42, d: .42 }), { x: 1.42, z: -1.15, ry: .2 });
  return { nome: 'scala', segni: { porta: { x: .28, z: -1.12, gira: 180 }, portaS: { x: -.20, z: -.85, gira: 160 }, quadro: { x: 1.12, z: -.72, y: -.47, gira: -14 }, idraulico: { x: .98, z: -.35, gira: -150 }, entra: { x: 1.2, z: 2.6, gira: 180 }, fuori: { x: .40, z: -2.8, gira: 180 }, centro: { x: .2, z: .3, gira: 0 }, sinistra: { x: -.25, z: .2, gira: 55 }, destra: { x: .68, z: .2, gira: -55 } }, limiti: { x: [-1.55, 1.55], y: [.12, 3.1], z: [-1.35, 5.0], mobili: [[-1.75, -.70, -1.3, .95, 1.5]] }, punti: { serratura: [-.05, 1.05, -1.6], fuori: [.4, 1.5, -3] },
    muovi: t => { po.apri(-u(t));      // verso il cortile: aperta in dentro coprirebbe la Gioconda
      la.radice.rotation.z = .05 * Math.sin(t * Math.PI); },
    luci: { sera: { amb: .13, luci: t => [lume([.25, 2.55, .15], 1.5, 5), visi([.5, 1.7, 2.4], .75, 4.4), ...(u(t) > 0 ? [{ tipo: 'sole', pos: [.4, 1.5, -2.6], col: [3.4 * u(t), 3.35 * u(t), 3.2 * u(t)], centro: [.4, .8, -.4], ampiezza: 3.4 }] : [])] } }, luce: 'sera' };
}

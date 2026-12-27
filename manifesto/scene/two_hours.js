// "The Two-Hour Rule": un minuto in spiaggia, di giorno. Fiamma ha mangiato una pesca e la Nonna le vieta il bagno per due ore. Le schede di regia stanno in regie/two_hours.json, le parole in two_hours_copione.json.
// Il mondo: il mare sta verso -z, la riva a z = 0, le cabine in fondo alla spiaggia. L'azzurro e' solo del mare, del cielo e degli occhiali della Nonna.
import * as E from '/js/elementi/tutti.js';
import { Camera, chiavi, tra, curva, mix, mix3, clamp } from '/js/palco.js';
import { voce } from '/js/voce.js';
import { ORE, disco } from '/scene/giorno.js';
const G = Math.PI * 2, passa = (t, a, b, e = 'dolce') => curva[e](tra(t, a, b)), sposta = (m, p, ry) => { m.radice.position.set(...p); if (ry !== undefined) m.radice.rotation.y = ry; };
const stelline = (n, k = 5) => { let a = 7 + k; const r = () => (a = (a * 16807) % 2147483647) / 2147483647; return Array.from({ length: n }, () => ({ d: [(r() - .5) * .9, .03 + r() * .75, -1], t: 3 + (r() * 3 | 0) })); };
const LAMPO = (t, t0, v = 9) => t < t0 ? 0 : Math.exp(-(t - t0) * v), SCOSSA = (c, t, t0, k = .05) => { const a = k * LAMPO(t, t0, 8); return a < .001 ? c : { ...c, pos: [c.pos[0] + a * Math.sin(t * 83), c.pos[1] + a * Math.sin(t * 97 + 1), c.pos[2]], guarda: [c.guarda[0] + a * Math.sin(t * 89 + 2), c.guarda[1] + a * Math.sin(t * 71), c.guarda[2]] }; };
const lei = () => E.attrice({ costume: 'verde' }), nonna = () => E.recita(E.gente('nonna'), { ciglia: false });
/** Lo stabilimento: sabbia, mare, cabine rosse e verdi con un varco in mezzo, passerella, ombrelloni, pini, barca e gabbiani. */
function lido(p, o = {}) {
  p.metti(E.sabbia({ d: 20 })); const S = { mare: p.metti(E.mare({ sole: o.brilla ?? -.05 })), sole: p.metti(E.sole({ colore: o.disco || 'bianco' })), barca: p.metti(E.barca({}), { x: 6.5, z: -26, ry: .5, s: 1.4, y: -.1 }) }; S.sole.bordo = 0; S.sole.radice.visible = false; S.g = [0, 1].map(i => p.metti(E.gabbiano(), { x: -1.5 + i * 2.6, y: 3.9 + i * .6, z: -4 - i, ry: 1.9, rz: .1, s: 1.1 }));
  if (o.cabine !== false) S.cabine = [-4.83, -3.05, -1.27, 1.27, 3.05, 4.83].map((x, i) => p.metti(E.cabina({ colore: ['rosso', 'verde', 'rosso', 'verde', 'rosso', 'verde'][i] }), { x, z: 9.6, ry: o.retro ? 0 : Math.PI }));
  if (o.pini !== false) [[-5.2, 14.5, 1.1], [-1.9, 15.5, 1.25], [1.6, 14.8, 1.05], [5.0, 15.6, 1.2]].forEach(([x, z, s]) => p.metti(E.pino(), { x, z, s }));
  if (o.passerella !== false) p.metti(E.passerella({ l: 5.2 }), { z: 8.7 }); (o.ombrelloni || [['verde', -3.1, 4.4], ['rosso', -5.9, 4.7], ['verde', 4.3, 4.8]]).forEach(([c, x, z]) => p.metti(E.ombrellone({ c1: c }), { x, z })); return S;
}
/** Mostra il disco del sole nel cielo, dove lo vuole il foglio del giorno. */
const conSole = (p, S, ora) => { S.sole.radice.visible = true; disco(p, S.sole, ora); };
/** Cielo e luce del giorno. ora = nome in ORE o un oggetto fatto allo stesso modo. Il sole resta fermo nel mondo (o.sole); la luce morbida viene sempre da dietro la camera C. */
function luce(p, ora, C, o = {}) {
  const O = typeof ora === 'string' ? ORE[ora] : ora, dx = C.pos[0] - C.guarda[0], dz = C.pos[2] - C.guarda[2], l = Math.hypot(dx, dz) || 1; p.stato.cielo = o.cielo || O.cielo; p.stato.suolo = false; p.stato.amb = o.amb ?? O.amb; p.stato.glow = .5; p.stato.glowR = 7;
  p.luce({ tipo: 'sole', pos: o.sole || O.sole, col: o.col || O.col, centro: o.centro || C.guarda, ampiezza: o.ampiezza || 5, mappa: 3072 }, { tipo: 'sole', pos: [dx / l * 3, 1.2, dz / l * 3], col: o.schiara || [.42, .42, .44], ombra: false });
}

/** Il tempo che corre: in due secondi il sole cade in mare, passa la notte con le stelle e la luna, e a t = 0 torna la stessa luce della mattina. Tutto scende verso il mare, come su una spiaggia che guarda a ovest. */
const ALBA = [-3.2, 2.1, -1.3], FINE = 4.2, F2 = FINE - .30, NASTRO = [[-1, 3, 6], [.0, 3, 6], [.09, 2, 6], [.24, 4, 6], [.44, 4, 5], [.80, 4, 3], [1.0, 4, 1], [1.2, 0, 2], [1.5, 0, 1], [2.35, 0, 1], [2.7, 0, 3], [3.0, 4, 2], [3.25, 3, 5], [3.5, 3, 6], [F2 - .1, 2, 6], [F2, 2, 6], [F2 + .10, 4, 6], [F2 + .26, 4, 5], [F2 + .62, 4, 4], [F2 + 2, 4, 4]], ROSSO = { 1: [0, 3, 5], 2: [.26, 3, 6], 3: [.44, 2, 6], 4: [.62, 4, 5], 5: [.88, 4, 3] };
function cielo(p) {
  const luna = p.metti(E.luna()), rosso = p.metti(E.sole({ colore: 'rosso' })), r = (() => { let a = 11; return () => (a = (a * 16807) % 2147483647) / 2147483647; })(), L = Array.from({ length: 520 }, () => { const x = (r() - .5) * .62, a = .25 + r() * 1.9; return { x, a, t: 3 + (r() * 3 | 0) }; }); luna.bordo = rosso.bordo = 0; luna.radice.visible = rosso.radice.visible = false;
  return Object.assign((t, S, C) => {
    const s = FINE * passa(t, -2, 0, 'morbida'), ro = passa(s, .02, .30), giu = Math.max(0, s - .30), B = NASTRO.map(([h, f, k], i) => { const R = ROSSO[i]; return R ? [mix(h, R[0], ro) - giu, ro > .5 ? R[1] : f, ro > .5 ? R[2] : k] : [h - giu, f, k]; }), i0 = Math.max(0, B.findIndex(b => b[0] > -.12) - 1), i1 = B.findIndex(b => b[0] > .5), V = B.slice(i0, i1 < 0 ? B.length : i1 + 1); V[0] = [-1, V[0][1], V[0][2]]; const notte = passa(s, .80, 1.35) * (1 - passa(s, 2.85, 3.5)), giorno = 1 - notte;
    const cade = (m, el, rr) => { const c = C.pos, k = 200, v = [-.05, Math.sin(el), -Math.cos(el)], l = Math.hypot(...v); m.radice.visible = el > -.12 && el < .8; m.radice.position.set(...v.map((x, i) => c[i] + x / l * k)); m.radice.scale.setScalar(rr * k); };
    const mattina = s > 2.4; if (mattina) cade(S.sole, .2636 + (FINE - s) * .42, .06); else { S.sole.radice.visible = false; cade(rosso, .10 - s * .42, .075); } if (mattina) rosso.radice.visible = false; cade(luna, .92 - s * .42, .06); S.g.forEach(g => { g.radice.visible = giorno > .5; }); const alb = passa(s, 3.0, FINE), dir = mattina ? [ALBA[0], mix(.35, ALBA[1], alb), ALBA[2]] : [.9, Math.max(.16, .75 - s * .8), -3];
    luce(p, 'mattina', C, { cielo: V, sole: notte > .5 ? [-.5, 1.6, -2.4] : dir, col: (notte > .5 ? [.42, .52, .95] : mattina ? ORE.mattina.col : ORE.pomeriggio.col).map(x => x * (notte > .5 ? notte : giorno)), amb: mix(ORE.mattina.amb, .13, notte), schiara: [.42, .42, .44].map(x => x * mix(1, .22, notte)), centro: [0, .8, 8], ampiezza: 6 });
    p.stato.stelle = notte > .4 ? L.map(q => { const a = q.a - s * .42, y = Math.sin(a), z = -Math.cos(a), l = Math.hypot(q.x, y, z); return { d: [q.x / l, y / l, z / l], t: q.t }; }).filter(q => q.d[1] > .015 && q.d[2] < 0) : null;
  }, { via() { luna.radice.visible = rosso.radice.visible = false; } });
}

export const scene = {
  // 1 e 12: la corsa. t < 0 = la fine del video (il cielo corre fino a domattina), t >= 0 = l'inizio. E' la stessa ripresa, per questo il giro non si vede.
  corsa: { durata: 6, prepara(p, z) {
    const V = voce(z), S = lido(p, { retro: true }), a = p.metti(lei()), n = p.metti(nonna()); p.metti(E.ombrellone({ c1: 'rosso' }), { x: 1.35, z: 3.0, rz: -.05 }); p.metti(E.sdraio({ colore: 'verde' }), { x: 1.0, z: 3.6, ry: Math.PI - .1 });
    const corre = cielo(p), STOP = 3.5, L0 = [0, 0, 8.0], L1 = [-.45, 0, .60], dove = t => { const u = chiavi(t, [[.95, 0], [1.35, .10, 'entra'], [3.0, .93, 'lineare'], [3.32, 1, 'esce']]); return mix3(L0, L1, u); };
    return t => {
      const tg = Math.min(t, STOP); p.stato.tempo = (t < 0 ? 3 * t : tg) + 1.5; S.mare.radice.position.z = .28; S.g.forEach((g, i) => g.batti(tg + i * .4)); const P = dove(t);
      // lei: ci guarda da sopra la spalla, corre, si blocca con un piede per aria, confessa
      const giu = passa(t, 4.45, 5.0), q = E.fila(t, a, [[-9, 'fermo', {}, 0], [.2, 'fermo', { viso: { sorriso: 1, ciglia: 1 } }, .3], [.95, E.BAGNI.corre, { fase: -.4 }, .3], [STOP - .12, E.BAGNI.bloccata, { u: giu }, .14]]), gira = passa(t, .16, .46) * (1 - passa(t, .9, 1.12));
      q.bacino.ry += .5 * gira; q.busto.ry += .75 * gira; q.testa.ry += 1.05 * gira; if (t > STOP) { q.sorriso = mix(-.35, -.15, giu); q.storta = .5 * giu; q.sguardo = [.9 * passa(t, 4.5, 4.7) * (1 - passa(t, 5.35, 5.5)), 0]; q.testa.rz += .12 * giu; } { const pz = V.parola('03', 'peach') || 5.5, k = passa(t, pz - .26, pz - .02, 'esce'); if (k > 0) q.D = E.fondi(q.D, { p: [.17, 1.38, .32], gomito: [.9, -.9, 0], dita: [-.3, .9, .3], palmo: [-.9, -.2, .3], forma: E.PIZZICO }, k); } V.recita(q, 'lei', t, .8); a.posa(q); sposta(a, P, Math.PI);
      if (t < 0) { const w = E.BAGNI.riposa(t, a, {}); E.seduto(w, .10); w.testa.rx = .12; w.testa.rz = .05 * Math.sin(t * 5); a.posa(E.fondi(w, q, passa(t, -.62, -.12))); }
      const su = t > 2.7, nq = E.fila(t, n, [[-9, E.BAGNI.riposa, { dorme: true, viso: {} }, 0], [2.45, E.BAGNI.riposa, {}, .2], [2.7, 'chiama', {}, .25], [4.3, 'fianchi', {}, .3]]); V.recita(nq, 'nonna', t, 1.2, 1.1); if (!su) E.seduto(nq, .42); nq.testa.rz += .24 * passa(t, -1.0, -.75) * (1 - passa(t, 2.4, 2.55)); n.posa(nq); sposta(n, su ? [1.0, 0, 2.9] : [1.0, 0, 3.62], Math.PI + (su ? .25 : -.1));
      // camera: dietro di lei fra le cabine, la insegue, la supera girandole attorno, si ferma sull'acqua davanti a lei; poi le va addosso
      const g = chiavi(t, [[1.45, 0], [2.0, .35, 'entra'], [2.9, 2.55, 'lineare'], [3.4, Math.PI, 'esce']]), R = chiavi(t, [[0, 7.0], [.95, 6.5], [1.7, 3.3], [2.4, 3.3], [3.4, 4.5]]), h = chiavi(t, [[0, 2.15], [.95, 2.1], [1.7, 1.45], [2.4, 1.1], [3.4, 1.35]]), sy = chiavi(t, [[0, 2.05], [.95, 1.95], [1.7, 1.35], [2.6, 1.2], [3.4, 1.42]]), fov = chiavi(t, [[0, 40], [.95, 40], [1.8, 52], [2.6, 50], [3.4, 42]]), av = chiavi(t, [[0, 3], [.95, 3], [1.8, .6], [2.6, 0]]);
      const A = { pos: [P[0] - R * Math.sin(g), h, P[2] + R * Math.cos(g)], guarda: [P[0] + .22 * passa(t, 2.6, 3.4), sy, P[2] - av], fov }, B = { pos: [-1.0, 1.42, -1.75], guarda: [-.24, 1.2, .6], fov: 38 }, C = t > 4.3 ? Camera.carrello(A, B, tra(t, 4.3, 4.95), 'morbida') : A; p.camera(SCOSSA(C, t, STOP, .06)); conSole(p, S, 'mattina'); if (t < 0) corre(t, S, C); else { corre.via(); p.stato.stelle = null; luce(p, 'mattina', C, { sole: ALBA, centro: [P[0], .8, P[2]], ampiezza: 6 }); }
    }; } },

  // 2: la regola. L'ombrellone si apre di scatto e la mette in ombra; lei ci spiega la legge. Sulle "due ore" cadono i pali: una cella.
  regola: { durata: 6, prepara(p, z) {
    const V = voce(z), S = lido(p, { cabine: false, pini: false, passerella: false, ombrelloni: [['verde', -3.3, -.1 + 1.2], ['verde', 3.1, 1.4]] }), a = p.metti(lei(), { z: 1.7 }), om = p.metti(E.ombrelloneVivo({ c1: 'rosso' }), { x: -.50, z: 2.15 }), pa = p.metti(E.pali({ x: [-.51, -.17, .17, .51] }), { z: 2.25 }); p.metti(E.asciugamano({ colore: 'rosso' }), { z: 1.75, y: .02 }); p.metti(E.secchiello({ colore: 'verde' }), { x: .72, z: 2.1, ry: -.5 });
    const c0 = V.da('04'), eat = V.parola('04', 'eat'), dont = V.parola('04', "don't"), due = V.parola('05', 'two'), CLAC = .25, TAC = i => due + i * .25;
    return t => {
      p.stato.tempo = t + 2; S.g.forEach((g, i) => g.batti(t + i * .4)); conSole(p, S, 'mattina'); om.apri(curva.molla(tra(t, CLAC, CLAC + .42)) * .97 + .0); [0, 1, 2, 3].forEach(i => pa.cala(i, passa(t, TAC(i) - .10, TAC(i), 'entra')));
      const q = E.fila(t, a, [[-9, E.BAGNI.riposa, {}, 0], [CLAC - .02, 'scandalo', { viso: { bocca: .3, occhi: 1.35, ciglia: 1.5 } }, .07], [c0 - .14, 'confida', {}, .2], [eat - .3, E.BAGNI.mangia, {}, .24], [dont - .16, 'nono', {}, .22], [due - .5, E.BAGNI.riposa, { viso: { sorriso: -.3, ciglia: -.2, occhi: .6 } }, .3], [TAC(3) + .06, E.BAGNI.sbarre, { x: .17, y: .80, z: .55 }, .24]]);
      E.seduto(q, .10); V.recita(q, 'lei', t, t > due - .3 ? .4 : 1); { const w = passa(t, CLAC - .02, CLAC + .06) * (1 - passa(t, c0 - .16, c0 - .04)); q.bocca = Math.max(q.bocca || 0, .8 * w); q.larga = mix(q.larga || 0, -.7, w); q.spalle = (q.spalle || 0) + .05 * w; } a.posa(q);
      const FR = t < .22 ? 1 - passa(t, 0, .22, 'esce') : 0, A = { pos: [.30, .95, 5.0], guarda: [.02 + 5 * FR, .87, 1.7], fov: 40 }, B = { pos: [.10, 1.12, 3.8], guarda: [-.03, .87, 1.7], fov: 38 }, D = { pos: [0, .95, 5.6], guarda: [0, .86, 1.7], fov: 38 };
      let C = t < 3.9 ? Camera.carrello(A, B, tra(t, .9, 3.2), 'dolce') : Camera.carrello(B, D, tra(t, 3.9, 4.4), 'scatto'); if (t > 4.4) C = { ...C, pos: [0, .95, mix(5.6, 5.25, tra(t, 4.4, 6))] }; for (let i = 0; i < 4; i++) C = SCOSSA(C, t, TAC(i), .018); p.camera(SCOSSA(C, t, CLAC + .1, .02)); luce(p, 'mattina', C, { sole: [-1.3, 2.9, 1.0], centro: [0, .7, 1.7], ampiezza: 4 });
    }; } },

  // 3: "Is it science? No. It's Nonna.": la domanda innocente, il no secco, poi la Nonna come una santa, con l'ombrellone per aureola.
  nonna: { durata: 4, prepara(p, z) {
    const V = voce(z), S = lido(p, { cabine: false, pini: false, passerella: false, ombrelloni: [] }), a = p.metti(lei(), { z: 2.0 }), n = p.metti(nonna(), { z: .9, s: 1 }), au = p.metti(E.ombrelloneVivo({ c1: 'rosso' }), {}); 
    const sc = V.parola('06', 'science'), no = V.parola('06', 'no'), ed = V.parola('06', "it's"), na = V.parola('06', 'nonna');
    return t => {
      p.stato.tempo = t + 1; S.g.forEach((g, i) => g.batti(t + i * .4)); conSole(p, S, 'mattina'); const u = passa(t, ed - .1, na, 'esce');
      const q = E.fila(t, a, [[-9, 'boh', {}, 0], [no - .14, 'fermo', { viso: { sorriso: -.2, occhi: .55, ciglia: -.35, sguardo: [0, 0] } }, .14], [ed - .1, 'racconta', { viso: { sorriso: .1, sguardo: [0, .9] } }, .3]]); V.recita(q, 'lei', t, t > no - .2 && t < ed ? .2 : 1); if (t > no - .2 && t < ed) q.bocca *= .4; if (t > ed) { q.testa.rx = -.10; } a.posa(q);
      const nq = E.ANIME.fianchi(t, n); nq.sorriso = .05; nq.ciglia = .2; nq.aggrotta = .8; nq.testa.rz = 0; nq.testa.ry = 0; nq.testa.rx = .16; nq.occhi = .85; n.posa(nq); n.radice.visible = t > ed - .15; n.radice.scale.setScalar(2.3); sposta(n, [0, mix(-4, 0, u), .2]); au.apri(curva.molla(tra(t, na - .06, na + .42)) * .97); au.radice.visible = t > na - .08; au.radice.position.set(0, 3.17, -3.1); au.radice.rotation.set(Math.PI / 2, tra(t, na, 9) * .5, 0);
      const A = { pos: [.24, 1.40, 5.0], guarda: [0, 1.12, 2.0], fov: 38 }, A1 = { ...A, pos: [.18, 1.40, 4.7] }, B = { pos: [0, 1.46, 3.55], guarda: [0, 1.32, 2.0], fov: 36 }, D = { pos: [0, .62, 5.6], guarda: [0, 1.75, 1.2], fov: 48 }; let C = t < no - .1 ? Camera.carrello(A, A1, tra(t, 0, no - .1), 'lineare') : t < ed - .1 ? Camera.carrello(A1, B, tra(t, no - .1, no + .06), 'scatto') : Camera.carrello(B, D, tra(t, ed - .1, na + .05), 'morbida'); if (t > na + .05) C = { ...C, pos: [0, .62, mix(5.6, 5.4, tra(t, na, 4))] };
      p.camera(SCOSSA(C, t, na, .03)); luce(p, 'mattina', C, { sole: [-1.6, 2.4, 1.8], centro: [0, 1.4, 1.4], ampiezza: 5 });
    }; } },

  // 4: la prima ora. Dall'alto l'ombrellone e' una meridiana e lei salta dietro all'ombra come una lancetta; poi il mare, troppo vicino; poi il mare che ride.
  ora1: { durata: 6.5, prepara(p, z) {
    const U = [0, 4.3], V = voce(z), S = lido(p, { ombrelloni: [] }), a = p.metti(lei()), n = p.metti(nonna(), { x: 1.75, z: 6.1, ry: Math.PI - .35 }), om = p.metti(E.ombrellone({ c1: 'rosso' }), { x: U[0], z: U[1] }), me = p.metti(E.meridiana({ x: U[0], z: U[1], r: 3.3 })), tl = p.metti(E.asciugamano({ colore: 'verde' })), fa = p.metti(E.facciaMare()); p.metti(E.sdraio({ colore: 'verde' }), { x: 1.75, z: 6.08, ry: Math.PI - .35 }); a.radice.rotation.order = 'YXZ';
    const CUT1 = 2.5, CUT2 = V.parola('08', 'think') - .3, RAG = 1.95, li = V.parola('08', 'right'), la = V.parola('08', 'there'), rid = V.parola('08', 'laughing');
    // la lancetta: uno scatto di 30 gradi a ogni battito, da ore 8 a mezzogiorno (verso il mare)
    const scatti = (t, rit = 0, dur = .16) => { const b = t * 2, k = Math.min(4, Math.floor(b + 1e-6)), u = curva.molla(clamp((b - k) / 2 / dur - rit)); return (k <= 0 ? 0 : k - 1 + u) * 30 - 120; };
    return t => {
      const alto = t < CUT1, ride = t >= CUT2, F = t < 2.5 ? scatti(t) : 0, f = F * Math.PI / 180, L = t < 2.5 ? scatti(t, .35, .2) : 0, l = L * Math.PI / 180, b = (t * 2) % 1, salto = alto && t < 2.35 && t >= .5 ? Math.sin(Math.PI * clamp((b - .10) / .5)) : 0; S.g.forEach((g, i) => { g.batti(t + i * .4); });
      const sw = passa(t, li - .1, la + .1); p.stato.tempo = alto ? t : 1 + .5 * (t - CUT1); S.mare.radice.position.z = alto ? .1 : ride ? 0 : mix(.2, 1.35, sw); me.radice.visible = !ride; n.posa(E.seduto(E.BAGNI.riposa(t, n, { dorme: true }), .42)); om.radice.visible = !ride; fa.radice.visible = ride;
      const c = [U[0] + RAG * Math.sin(l), U[1] - RAG * Math.cos(l)];
      if (alto) { a.posa(E.BAGNI.distesa(t, a, { stella: .75 })); a.radice.rotation.set(-Math.PI / 2, -l, 0); sposta(a, [c[0] - .86 * Math.sin(l), .17 + .55 * salto, c[1] + .86 * Math.cos(l)]); tl.radice.position.set(c[0], .02 + .45 * salto, c[1]); tl.radice.rotation.set(0, -l, 0); }
      else { const q = E.fila(t, a, [[-9, 'sussurra', { lato: 'S' }, 0], [li - .12, 'dietro', { lato: 'D', viso: { ciglia: .6, sorriso: -.5, occhi: 1.1 } }, .26], [CUT2, 'sussurra', { lato: 'S' }, 0]]); E.seduto(q, .10); V.recita(q, 'lei', t, 1); if (ride) { q.testa.rx -= .30; q.sguardo = [0, .5]; } a.posa(q); a.radice.rotation.set(0, 0, 0); sposta(a, [0, 0, 2.35]); tl.radice.position.set(0, .02, 2.4); tl.radice.rotation.set(0, 0, 0); }
      const h = tra(t, rid - .25, rid + .1); fa.ride(curva.molla(tra(t, CUT2 + .05, CUT2 + .55)), h * (.62 + .38 * Math.sin((t - rid) * 4 * Math.PI))); fa.radice.position.set(0, .1, -4.9); fa.radice.scale.set(1.55, 1, 2.4);
      const C = alto ? { pos: [0, 16, 4.92], guarda: [0, 0, 4.9], fov: 44.7 } : ride ? { pos: [0, 3.0, 6.0], guarda: [0, 1.0, 2.36], fov: 48 } : Camera.vertigine([0, .80, 2.35], [.10, .16, 1], 1.75, 3.4, 52, tra(t, li - .1, la + .2), 'morbida'); p.camera(C); if (!alto && !ride) conSole(p, S, 'mattina'); else S.sole.radice.visible = false;
      luce(p, 'mattina', C, { sole: [-Math.sin(f) * RAG, 2.25, Math.cos(f) * RAG], centro: [0, 0, alto ? 4.3 : 2.35], ampiezza: alto ? 6.5 : 4 });
    }; } },

  // 5: "Maybe just my feet?": un piede scivola verso la schiuma. La Nonna dorme, ma il dito no.
  piedi: { durata: 4.5, prepara(p, z) {
    const V = voce(z), S = lido(p, {}), a = p.metti(lei(), { z: 1.15, ry: Math.PI }), n = p.metti(nonna(), { x: .95, z: 3.3, ry: Math.PI + .12 }); p.metti(E.ombrellone({ c1: 'rosso' }), { x: 1.35, z: 3.2 }); p.metti(E.sdraio({ colore: 'verde' }), { x: .95, z: 3.28, ry: Math.PI + .12 }); p.metti(E.asciugamano({ colore: 'rosso' }), { z: 1.95, y: .02 });
    const m0 = V.da('09'), just = V.parola('09', 'just'), fe = V.parola('09', 'feet'), n0 = V.da('10'), sw = V.parola('10', 'swimming'), SC = V.parola('10', 'are') - .10;
    return t => {
      p.stato.tempo = 1 + .35 * t; const via = passa(t, n0 - .02, n0 + .5, 'esce'); S.mare.radice.position.set(0, .055 * (1 - via), .56 - 1.9 * via); S.g.forEach((g, i) => g.batti(t + i * .4));
      const u = passa(t, m0 + .1, fe + .1, 'morbida'), q = E.BAGNI.riposa(t, a, {}); E.seduto(q, .10); q.busto.rx = -.30; q.testa.rx = .10; for (const [l, s] of [['S', 1], ['D', -1]]) Object.assign(q[l], { mondo: [s * .36, .12, -.36], gomito: [.5, 0, -1], dita: [.4, -.3, -.9], palmo: [0, -1, 0], forma: E.MANI.tesa });
      const ti = t > fe ? .05 * Math.sin((t - fe) * 14) * (1 - tra(t, n0, n0 + .1)) : 0; q.pD = { p: [.13, mix(.09, .12, u) + ti * .3, mix(.36, .80, u) - .5 * via], rx: mix(0, -.55, u) + ti * 3 }; q.sorriso = .8; q.storta = .8; q.cD = .9; q.occhi = .75; q.sguardo = [.0, 0]; if (t < just) { q.testa.ry = -.18; q.sguardo = [-.8 * passa(t, 0, .3) * (1 - passa(t, m0 - .1, m0 + .1)), 0]; } V.recita(q, 'lei', t, .9); if (t > n0) { q.occhi = 1.35; q.ciglia = 1.6; q.storta = 0; q.sorriso = -.4; } a.posa(q);
      const nq = E.BAGNI.riposa(t, n, { dorme: true, dito: passa(t, n0 - .06, n0 + .1, 'indietro') }); E.seduto(nq, .42); V.recita(nq, 'nonna', t, .8, 1.1); nq.occhi = .12; n.posa(nq);
      const A = { pos: [-.28, 1.0, -1.35], guarda: [.10, .86, 1.15], fov: 42 }, B = { pos: [-.30, .80, -2.05], guarda: [.10, .82, 1.15], fov: 44 }, D = { pos: [.70, 1.02, 1.45], guarda: [1.05, .96, 3.3], fov: 42 }; let C = t < SC ? Camera.carrello(A, B, tra(t, m0 + .2, fe - .1), 'morbida') : Camera.carrello(B, D, tra(t, SC, SC + .28), 'scatto'); if (t > SC + .28) C = { ...C, pos: [.70, 1.02, mix(1.45, 1.6, tra(t, SC + .28, 4.5))] }; p.camera(C);
      luce(p, 'mattina', C, { sole: [-2.4, 2.6, -1.8], centro: [.3, .6, 1.8], ampiezza: 4.5 });
    }; } },

  // 6: la seconda ora. Sole a picco: lei e' crollata su un fianco e la camera si corica con lei. Poi un'ombra le passa sopra.
  ora2: { durata: 4.5, prepara(p, z) {
    const V = voce(z), S = lido(p, { cabine: false, pini: false, passerella: false, ombrelloni: [['verde', 2.6, -.2 + 1.6]] }), a = p.metti(lei()), n = p.metti(nonna(), { x: -1.2, z: 5.2, ry: 2.6 }); n.radice.visible = true; a.radice.rotation.order = 'ZXY';
    const OMB = 3.6;
    return t => {
      p.stato.tempo = 2 + t * .5; S.g.forEach((g, i) => g.batti(t * .7 + i * .4)); conSole(p, S, 'mezzogiorno');
      // il modello e' coricato sul fianco sinistro: la testa verso destra (+x), il viso verso di noi
      const q = E.BAGNI.crollata(t, a, { lato: 'S' }); V.recita(q, 'lei', t, .5); const su = passa(t, OMB, OMB + .3); q.occhi = mix(.42, 1.25, su); q.ciglia = mix(q.ciglia, 1.4, su); q.sguardo = [.25 * su, .35 * su]; q.busto.ry -= .30 * su; q.testa.ry -= .55 * su; q.testa.rx -= .10 * su; a.posa(q); a.radice.rotation.set(0, -.62 * su, -Math.PI / 2); a.radice.position.set(-.95, .20, 1.7);
      { const w = E.ANIME.fianchi(t, n); w.testa.rz = .42; n.posa(w); } sposta(n, [.32, 0, chiavi(t, [[OMB - .25, 6.9], [4.05, 4.45, 'lineare'], [4.5, 4.08, 'esce']])], Math.PI + .35);
      const R = chiavi(t, [[0, -90], [2.4, -87, 'lineare'], [3.3, -84, 'lineare'], [3.85, 0, 'morbida']]), A = { pos: [.44, .27, mix(3.6, 3.3, tra(t, 0, 3.3))], guarda: [.44, .20, 1.7], fov: 34 }, B = { pos: [.22, 3.25, 3.7], guarda: [.20, .1, 2.12], fov: 46 }, C = Camera.carrello(A, B, tra(t, 3.3, 3.85), 'morbida'); p.camera({ ...C, rullio: R });
      luce(p, 'mezzogiorno', C, { sole: [-.15, 1.75, 2.6], centro: [.2, .3, 2.4], ampiezza: 4.5 });
    }; } },

  // 7: la storia di Carla. Si spegne il giorno, la Nonna si accende la torcia sotto il mento. A Milano piove, e Carla ha ancora il salvagente.
  carla: { durata: 8, prepara(p, z) {
    const V = voce(z), S = lido(p, { cabine: false, pini: false, passerella: false, ombrelloni: [] }), a = p.metti(lei(), { x: .40, z: 2.0, ry: -.62 }), n = p.metti(nonna(), { x: -.42, z: 2.05, y: -.42, ry: .55 }); n.tieni('D', E.torcia(), { come: 'pugno', s: 1.15, dy: .02 }); n.nodo('lenti', { su: 'testa', y: .23, z: .186 }); n.p('lenti', 'bianco', E.lenti(), { su: 'lenti', luce: 1, alfa: 1, lucido: 0, ombra: false });
    const M = 200, ca = p.metti(E.carla(), { x: M, z: 0 }), gu = [[0, -17, 1], [-9.5, -24, .85], [9.8, -25, .9]].map(([x, z, s]) => p.metti(E.guglie(), { x: M + x, z, s })), pi = p.metti(E.pioggia(), { x: M, z: .9 }); const STELLE = stelline(170);
    const c0 = V.da('12'), CLIC = c0 - .12, e0 = V.da('13'), s0 = V.da('14'), mi = V.parola('14', 'milan'), INS = mi - .06, OUT = INS + 1.62, GIORNO = 7.72;
    return t => {
      const milano = t >= INS && t < OUT, notte = t >= CLIC && t < GIORNO; p.stato.stelle = notte && !milano ? STELLE : null; p.stato.tempo = milano ? t : 1 + t * .5; ca.radice.visible = pi.radice.visible = milano; gu.forEach(m => { m.radice.visible = milano; }); [S.mare, S.barca, a, n].forEach(m => { m.radice.visible = !milano; }); S.g.forEach(g => { g.radice.visible = !notte && !milano; });
      if (milano) {
        const u = t - INS, q = E.ANIME.fermo(t, ca, {}); q.spalle = -.4 + .5 * Math.max(0, Math.sin((u - .5) * 4)); q.testa.rx = .16; q.testa.rz = .07; q.occhi = .62; q.ciglia = .1; q.aggrotta = -1; q.sorriso = -.8; q.busto.rx = .05; ca.posa(q); ca.piccione.becca(Math.max(0, Math.sin((u - .5) * 4)));
        const C = { pos: [M, 1.12, mix(4.9, 4.45, tra(u, 0, 1.6))], guarda: [M, 1.10, 0], fov: 40 }; p.camera(C); p.stato.cielo = [[-1, 2, 4], [0, 2, 4], [.18, 2, 3], [.5, 2, 2], [.9, 2, 1]]; p.stato.suolo = true; p.stato.riflesso = .5; p.stato.amb = .34 + 1.1 * LAMPO(t, INS, 9); p.stato.glow = .5; p.stato.glowR = 9; p.luce({ tipo: 'sole', pos: [-1.2, 2.2, 2.6], col: [1.0, 1.05, 1.15], centro: [M, 1, 0], ampiezza: 6, mappa: 2048 }); return;
      }
      const torcia = notte ? 1 : 0, terr = passa(t, OUT - .02, OUT + .1);
      const q = E.fila(t, a, [[-9, E.BAGNI.riposa, { viso: { occhi: .9 } }, 0], [CLIC + .1, 'racconta', { viso: { sorriso: -.2, ciglia: 1.1, occhi: 1.2 } }, .3], [OUT, 'scandalo', { w: 1 }, .1]]); E.seduto(q, .10); V.recita(q, 'lei', t, 1); if (t > OUT) { q.bocca = 1.0; q.larga = -.6; } a.posa(q); const cuA = t >= e0 - .22 && t < e0 + .55 || t >= OUT; sposta(a, [.40, 0, 2.0], cuA ? (t >= OUT ? 0 : -.30) : -.62);
      const nq = E.fila(t, n, [[-9, 'fermo', {}, 0], [CLIC - .12, 'mostra', { w: 0, x: .07, y: 1.17, z: .27, viso: { sorriso: .15, ciglia: .5, aggrotta: .5, testa: { rx: .06, ry: 0, rz: -.05 } } }, .16]]); nq.D.dita = [-.95, .05, .2]; nq.D.palmo = [0, 0, -1]; nq.busto.rx += .12; V.recita(nq, 'nonna', t, .7); n.posa(nq); const cuN = t >= e0 + .55 && t < INS; sposta(n, [-.42, -.42, 2.05], cuN ? .12 : .55); const vetro = cuN ? passa(t, 3.6, 4.6) : 0; n.nodi.lenti.visible = vetro > .02; n.nodi.lenti.scale.set(1, Math.max(.05, vetro), 1);
      const DUE = { pos: [-.02, .98, mix(4.75, 4.45, tra(t, 0, e0 - .2))], guarda: [-.01, .80, 2.0], fov: 40 }, CA = { pos: [.10, 1.02, 3.72], guarda: [.36, .90, 2.0], fov: 36 }, CN = { pos: [-.16, .80, mix(3.85, 3.15, tra(t, e0 + .55, INS))], guarda: [-.42, .84, 2.05], fov: 36 }, CF = { pos: [.40, 1.0, mix(4.0, 3.55, tra(t, OUT, 8))], guarda: [.40, .88, 2.0], fov: 38 }, C = t >= OUT ? CF : cuN ? CN : cuA ? CA : DUE; p.camera(SCOSSA(C, t, OUT, .03));
      if (!notte) { luce(p, 'mezzogiorno', C, { sole: [-.9, 3.0, 2.2], centro: [0, .6, 2.0], ampiezza: 4 }); return; }
      p.stato.suolo = false; p.stato.amb = .07; p.stato.glow = .6; p.stato.glowR = 11; const T0 = [-.42 + (cuN ? .10 : .22), .62, 2.36], k = 1 + 1.2 * LAMPO(t, CLIC, 8) + .10 * Math.sin(t * 23) * Math.sin(t * 7);
      p.luce({ tipo: 'faro', pos: T0, guarda: [-.40, 1.5, 2.12], apertura: 40, sfuma: 14, col: [6 * k, 6 * k, 5.8 * k], raggio: 3 }, { pos: [.02, .95, 2.75], col: [2.3 * k, 2.3 * k, 2.4 * k], raggio: 2.4, ombra: false }, { tipo: 'sole', pos: [1.6, 1.1, -2.4], col: [.45, .55, 1.0], ombra: false }); if (t >= OUT) p.luce({ tipo: 'faro', pos: [.4, .35, 3.1], guarda: [.4, 1.1, 2.0], apertura: 30, sfuma: 10, col: [6, 6, 6.2], raggio: 4 });
    }; } },

  // 8: il conto alla rovescia. La meridiana e' quasi all'ultima tacca; lei e' ai blocchi. A ogni numero la camera e la luce fanno uno scatto.
  conto: { durata: 5, prepara(p, z) {
    const U = [0, 4.3], V = voce(z), S = lido(p, { ombrelloni: [], passerella: true }), a = p.metti(lei(), { z: 1.05, ry: Math.PI }), n = p.metti(nonna(), { x: 1.75, z: 6.1, ry: Math.PI - .35 }), RAG = 1.95; p.metti(E.ombrellone({ c1: 'rosso' }), { x: U[0], z: U[1] }); p.metti(E.meridiana({ x: U[0], z: U[1], r: 3.3 })); p.metti(E.sdraio({ colore: 'verde' }), { x: 2.3, z: 6.4, ry: Math.PI - .35 });
    const N = [V.da('15'), V.parola('15', 'two'), V.parola('15', 'one')], CIELI = ['mezzogiorno', 'mezzogiorno', { ...ORE.pomeriggio, cielo: [[-1, 2, 6], [0, 2, 6], [.12, 4, 6], [.3, 4, 5], [.7, 4, 4]] }, 'pomeriggio'];
    return t => {
      const k = N.filter(x => t >= x - .06).length, alto = k === 0, b = t * 4, i = Math.floor(b + 1e-6), F = (52 + 5 * (i + curva.scatto(clamp((b - i) * 2.2)))) * Math.PI / 180; p.stato.tempo = 1 + t * .5; S.g.forEach((g, j) => g.batti(t + j * .4)); S.mare.radice.position.z = .1;
      const u = passa(t, N[2] + .25, N[2] + .6), q = E.BAGNI.blocchi(t, a, { u, trema: .4 + .5 * k }); V.recita(q, 'lei', t, .5); q.bacino.rx = 0; if (k === 3) { q.occhi = mix(1.15, .8, u); q.aggrotta = .8; q.ciglia = .2; } a.posa(q);
      const nq = E.ATTI.orologio(t, n); n.posa(nq); sposta(n, alto ? [1.75, 0, 6.1] : [.85, 0, 3.6], alto ? Math.PI - .35 : Math.PI + .25);
      const TOP = { pos: [0, mix(16, 11.5, passa(t, 0, 2, 'morbida')), mix(4.92, 3.4, passa(t, 0, 2, 'morbida'))], guarda: [0, 0, mix(4.9, 3.38, passa(t, 0, 2, 'morbida'))], fov: 44.7, rullio: mix(0, -5, passa(t, 0, 2, 'morbida')) }, Q = [TOP, { pos: [-.75, .62, -1.75], guarda: [.10, .60, 1.2], fov: 46 }, { pos: [-.38, .72, -.75], guarda: [.05, .70, .85], fov: 42 }, { pos: [0, .81 + .12 * u, -.72], guarda: [0, .85 + .12 * u, .7], fov: 19 }], C0 = Q[k], C = k ? { ...C0, pos: C0.pos.map((v, j) => v + (C0.guarda[j] - v) * .05 * tra(t, N[k - 1], N[k - 1] + 1)) } : C0; p.camera(k ? SCOSSA(C, t, N[k - 1] - .06, .02) : C);
      const O = CIELI[k]; luce(p, O, C, { sole: alto ? [-Math.sin(F) * RAG, 2.25, Math.cos(F) * RAG] : [-1.6, mix(2.6, 1.3, k / 3), -2.0], centro: alto ? [0, 0, 4.0] : [0, .6, 1.2], ampiezza: alto ? 6.5 : 4 });
    }; } },

  // 9: "I'm FREE!": il salto davanti al sole, la corsa di lato, poi il piede che scende al rallentatore verso l'acqua.
  libera: { durata: 4.5, prepara(p, z) {
    const V = voce(z), S = lido(p, { disco: 'rosso', ombrelloni: [['verde', -1.75, 5.9], ['verde', 3.0, 6.2], ['rosso', 2.7, 2.9], ['verde', 5.6, 3.4]] }), a = p.metti(lei()), sd = p.metti(E.sdraio({ colore: 'rosso' }), { x: -1.55, z: 3.9, ry: Math.PI + .3 }), se = p.metti(E.secchiello({ colore: 'verde' }), { x: -1.3, z: 2.7, ry: .4 }), rf = p.metti(E.riflessi({ da: -1.85, a: -.20, w: 1.9, x: .06 }), { y: .085, z: .60 });
    const fr = V.parola('16', 'free'), LATO = 1.75, FRONTE = 3.0, FERMA = 4.3;
    return t => { rf.radice.visible = t >= FRONTE;
      S.g.forEach((g, i) => { g.batti(t + i * .4); g.radice.visible = t < FRONTE; }); let C, L = { sole: [2.2, 1.5, -2.4], ampiezza: 5 };
      if (t < LATO) {      // il salto: sale con lo slancio, resta sospesa sulla parola, ricade
        const s0 = fr - .34, h = .80 * (1 - Math.pow(clamp((t - s0 - .52) / .52, -1, 1), 2)) * (t > s0 ? 1 : 0), u = passa(t, s0, s0 + .3, 'esce'), q = E.ANIME.esulta(0, a); q.corpo.y = 0; const w = t * 1.3; q.S.p = [mix(.3, .52, u), mix(1.0, 1.70, u), .10]; q.D.p = [mix(.3, .56, u), mix(1.0, 1.62, u), .06]; q.S.forma = q.D.forma = E.MANI.aperta; q.S.dita = [.5, 1, 0]; q.D.dita = [.6, 1, 0]; q.pS = { p: [mix(.12, .44, u), mix(.08, .30, u), mix(0, .10, u)], rx: .7 * u, ry: .5 * u, fuori: .7 }; q.pD = { p: [mix(.12, .40, u), mix(.08, .42, u), mix(0, -.16, u)], rx: 1.0 * u, ry: .6 * u, fuori: .7 }; q.bacino.y = mix(-.16, 0, u); q.busto.rx = -.12 * u; q.busto.rz = .08 * Math.sin(w); q.testa.rx = -.12 * u; V.recita(q, 'lei', t, 1, 1.2); q.occhi = 1.15; q.ciglia = 1.5; q.sorriso = 1; a.posa(q); sposta(a, [0, h, 1.5], .28 * Math.sin(w));
        C = { pos: [0, .35, 7.0], guarda: [0, 2.03, 1.5], fov: 44 }; p.stato.tempo = t; S.mare.radice.position.set(0, 0, 0); const v = [0 - C.pos[0], 1.56 - C.pos[1], 1.5 - C.pos[2]], l = Math.hypot(...v); S.sole.radice.visible = true; S.sole.radice.position.set(...v.map((x, i) => C.pos[i] + x / l * 200)); S.sole.radice.scale.setScalar(200 * .15); L.centro = [0, 1.2, 1.5];
      } else if (t < FRONTE) {      // la corsa di lato, con le cose della spiaggia che sfrecciano davanti
        const u = t - LATO, zz = 6.9 - 3.4 * u, q = E.BAGNI.corre(t, a, { su: 1 }); for (const l of ['S', 'D']) { q[l].p[0] = .34; q[l].p[2] = -.20 + q[l].p[2] * .5; q[l].gomito = [.8, -.6, -.5]; } q.testa.ry += .55; q.busto.ry *= .5; a.posa(q); sposta(a, [0, 0, zz], Math.PI); C = { pos: [-3.3, 1.05, zz - .15], guarda: [0, 1.12, zz - .30], fov: 44, rullio: 2 }; p.stato.tempo = t; S.mare.radice.position.set(0, 0, 0); S.sole.radice.visible = false; L.centro = [0, .8, zz]; L.sole = [-2.4, 1.5, -1.4];
      } else {      // al rallentatore: un piede scende verso l'acqua
        const u = tra(t, FRONTE, FERMA), e = curva.esce(u), q = E.BAGNI.corre(0, a, { fase: mix(.70, .86, e), su: 1 }); q.pD = { p: [.10, mix(.52, .15, e), mix(.10, .50, e)], rx: mix(.2, -.55, e) }; q.pS = { p: [.10, .10, mix(-.05, -.16, e)], rx: mix(.1, .35, e) }; q.busto.rx = -.05; q.testa.rx = .16; q.bocca = .95; q.occhi = 1.1; a.posa(q); sposta(a, [-.05, .0, mix(1.35, .72, e)], Math.PI);
        C = { pos: [.10, .26, mix(-1.90, -1.68, u)], guarda: [-.03, .70, .6], fov: 60, rullio: -3 }; p.stato.tempo = 1 + .12 * u; S.mare.radice.position.set(0, .055, .60); S.sole.radice.visible = false; L.centro = [0, .8, .7]; L.sole = [-1.6, 1.5, -2.2]; L.ampiezza = 3;
      }
      p.camera(C); luce(p, 'pomeriggio', C, L);
    }; } },

  // 10 e 11: la pesca. La mano della Nonna, il sorriso piu' dolce del mondo, il morso; poi lei capisce, e le sbarre tornano giu'.
  pesca: { durata: 9, prepara(p, z) {
    const V = voce(z), S = lido(p, {}), a = p.metti(lei()), n = p.metti(nonna()), pn = n.tieni('D', E.pesca({}), { come: 'palmo', s: .088, y: -.10, z: .035, dy: .078 }), pa = a.tieni('D', E.pesca({}), { come: 'palmo', s: .088, y: -.10, z: .035, dy: .078, id: 'a' }), pm = a.tieni('D', E.pesca({ morsa: true }), { come: 'palmo', s: .088, y: -.10, z: .035, dy: .078, id: 'b', ry: -.5 }), sb = p.metti(E.pali({ x: [-.40, -.13, .14, .41] }), { x: -.25, z: .08 });
    const D = z.da || 0, F = s => s - D, P0 = V.da('17'), g0 = V.da('18'), gr = V.parola('18', 'grazie'), MORSO = F(53.0), oh = V.da('19') < 0 ? F(54.58) : V.da('19'), no = F(55.0), due = F(57.0), TAC = i => due + i * .25, NON = P0 + .62, CUF = g0 - .22, VERT = F(54.5), NON2 = F(55.75), LARGA = F(56.75), X = -.25, Z = .60;
    return t => {
      p.stato.tempo = 1 + .3 * t; S.mare.radice.position.z = .28; S.g.forEach((g, i) => g.batti(t + i * .4)); const presa = g0 + .02, morso = t >= MORSO + .06; pn.radice.visible = t < presa; pa.radice.visible = t >= presa && !morso; pm.radice.visible = morso;
      // lei: bloccata a un passo dall'acqua, si scioglie, morde, mastica beata, capisce
      let q = E.fila(t, a, [[-9, E.BAGNI.bloccata, { trema: .6, alte: 1 }, 0], [NON, E.BAGNI.bloccata, { u: 1, alte: 1 }, .4], [presa - .1, E.BAGNI.morde, { u: 0, viso: { ciglia: 1.1, aggrotta: -.6, sorriso: 1, occhi: 1.15 } }, .24], [MORSO - .16, E.BAGNI.morde, { u: 1, viso: { occhi: .5 } }, .14], [MORSO + .16, E.BAGNI.morde, { u: .12, viso: { occhi: .12, sorriso: 1, ciglia: .9 } }, .26], [VERT, E.BAGNI.morde, { u: .12, viso: { sorriso: 0, occhi: 1, ciglia: .2 } }, .1]]);
      if (t < NON) { q.sguardo = [.35, -.25]; q.sorriso = -.1; } if (t > MORSO - .14 && t < MORSO + .1) { q.bocca = .75; } if (t > MORSO + .2 && t < VERT) { q.bocca = .10 + .10 * Math.max(0, Math.sin((t - MORSO) * 4 * Math.PI)); q.larga = -.3; q.testa.rz += .06 * Math.sin((t - MORSO) * 2 * Math.PI); q.S = E.ATTI.sollievo(t, a).S; } if (t < MORSO - .3 && t > presa) q.testa.rz += .12;
      if (t >= VERT) { const k = passa(t, no - .1, no + .3); q.ciglia = mix(.2, 1.5, k); q.occhi = mix(1, 1.35, k); q.aggrotta = -.8 * k; q.sorriso = -.6; q.sguardo = t < no - .05 ? [-.55, -.8] : [0, 0]; { const w = passa(t, VERT, VERT + .1) * (1 - passa(t, no - .14, no, 'esce')); q.testa.rx += .20 * w; q.testa.ry -= .34 * w; } if (t > NON2) q.sguardo = [.95 * passa(t, NON2 + .35, NON2 + .5) * (1 - passa(t, LARGA, LARGA + .1)), 0]; } V.recita(q, 'lei', t, t > VERT ? .3 : 1); a.posa(q); sposta(a, [X, 0, Z], Math.PI);
      // la Nonna: spunta da sinistra con la pesca in mano; dopo il morso si alza un sopracciglio, poi scivola via; alla fine e' davanti a tutti, con due dita
      const en = passa(t, 0, .26, 'esce'), fuori = passa(t, CUF, CUF + .01), nq = E.fila(t, n, [[-9, 'porge', { x: .02, y: 1.26, z: .47 }, 0], [presa, 'racconta', {}, .3], [MORSO + .3, 'conte', {}, .4], [LARGA - .02, 'numero', { n: 2, muto: true }, .01]]); if (t >= LARGA - .02) [nq.S, nq.D] = [nq.D, nq.S]; nq.sorriso = 1; nq.occhi = t < MORSO + .2 ? .12 : t < LARGA ? .8 : .12; nq.ciglia = t > MORSO + .3 && t < LARGA ? .1 : 1; if (t > MORSO + .3 && t < LARGA) nq.cD = 1.3; nq.testa.rz += t < presa ? -.14 : t > LARGA ? -.10 : 0; nq.testa.rx = .02; V.recita(nq, 'nonna', t, .7); n.posa(nq);
      const PN = t < presa ? [mix(1.6, .50, en), 0, .86] : t < LARGA - .02 ? [mix(.25, 1.5, passa(t, NON2, NON2 + .45, 'entra')), 0, 1.75] : [.30, 0, -.12]; sposta(n, PN, t < presa ? Math.PI + .62 : t < LARGA - .02 ? Math.PI + .15 : Math.PI - .18);
      [0, 1, 2, 3].forEach(i => sb.cala(i, passa(t, TAC(i) - .10, TAC(i), 'entra')));
      const Q0 = { pos: [-.05, 1.36, mix(-2.75, -2.55, tra(t, 0, NON))], guarda: [.06, 1.14, .7], fov: 40 }, Q1 = { pos: [.10, 1.36, -.72], guarda: [.44, 1.17, .86], fov: 44 }, Q2 = { pos: [-.12, 1.42, mix(-1.75, -1.45, tra(t, CUF, VERT))], guarda: [-.19, 1.16, .6], fov: 38 }, Q4 = { pos: [.02, 1.30, mix(-2.95, -2.80, tra(t, LARGA, F(58)))], guarda: [.02, 1.10, .6], fov: 40 };
      let C = t < NON ? Q0 : t < CUF ? Camera.carrello(Q0, Q1, tra(t, NON, NON + .4), 'scatto') : t < VERT ? Q2 : t < LARGA ? Camera.vertigine([X + .06, 1.27, Z], [.06, .10, -1], 2.05, 1.0, 38, tra(t, VERT, no + .5), 'morbida') : Q4; for (let i = 0; i < 4; i++) C = SCOSSA(C, t, TAC(i), .018); p.camera(C); luce(p, 'pomeriggio', C, { sole: [1.7, 1.7, -2.4], centro: [0, .9, .8], ampiezza: 3.5 });
    }; } },
};

// Lo studio fotografico delle copertine (manifesto/copertina.py): niente mondo, solo chi posa e le sue luci. Lo sfondo e la scritta li mette la copertina.
// "set": { "dietro": "rosso" | "azzurro" | "verde" | "bianco" } = il colore della luce che stacca le spalle.
const CONTRO = { rosso: [5.2, 1.0, .8], azzurro: [.7, 2.2, 5.6], verde: [.7, 4.6, 1.9], bianco: [3.6, 3.5, 3.4] };
export function luogo(p, o = {}) {
  const prima = q => { q.stato.suolo = false; q.stato.stelle = null; q.stato.glow = 0; q.stato.glowR = 1; }, c = CONTRO[o.dietro || 'bianco'], d = CONTRO[o.dietro2 || o.dietro || 'bianco'];
  const contro = [{ tipo: 'punto', pos: [-1.5, 2.1, -1.3], col: c, raggio: 4.5, ombra: false }, { tipo: 'punto', pos: [1.5, 2.1, -1.3], col: d, raggio: 4.5, ombra: false }];
  return { nome: 'copertina', segni: { centro: { x: 0, z: 0, gira: 0 }, sinistra: { x: -.5, z: 0, gira: 72 }, destra: { x: .5, z: 0, gira: -72 }, dietroS: { x: -.75, z: -.9, gira: 25 }, dietroD: { x: .75, z: -.9, gira: -25 }, quadroD: { x: .43, z: .1, y: .40, gira: -16 } }, limiti: {},
    luci: {
      sinistra: { amb: .26, prima, luci: () => [{ tipo: 'sole', pos: [-2.0, 2.1, 2.3], col: [2.1, 2.05, 2.0], centro: [0, 1.1, 0], ampiezza: 1.7, mappa: 2048 }, ...contro] },
      destra: { amb: .26, prima, luci: () => [{ tipo: 'sole', pos: [2.0, 2.1, 2.3], col: [2.1, 2.05, 2.0], centro: [0, 1.1, 0], ampiezza: 1.7, mappa: 2048 }, ...contro] },
      basso: { amb: .22, prima, luci: () => [{ tipo: 'sole', pos: [-.9, -.7, 2.4], col: [2.0, 1.75, 1.6], centro: [0, 1.1, 0], ampiezza: 1.7, mappa: 2048 }, ...contro] },
    }, luce: 'sinistra' };
}

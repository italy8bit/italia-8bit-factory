// La Gioconda da vicino, per il foglio 24: { chi, tinte, cornice, gesto, faccia, bocca, giro, y, altezza, parete, luce }.
import * as E from '/js/elementi/tutti.js';
import { Modello, box } from '/js/forme.js';
/** Luce da pittore: una finestra in alto a sinistra di chi guarda, un poco di rimbalzo dall'altra parte. */
const STUDIO = [{ tipo: 'sole', pos: [-.92, .85, .95], col: [1.20, 1.18, 1.13], centro: [0, 1.4, 0], raggio: 2, ampiezza: 1.4, mappa: 2048 }, { tipo: 'sole', pos: [.9, .25, .8], col: [.13, .13, .14], ombra: false, suolo: false }];
export const scene = { quadro: { durata: 1, prepara(p, z) {
  const m = p.metti(E.attore(z.chi || 'monnalisa', { tinte: z.tinte, cornice: z.cornice, alto: 1 }), { ry: (z.giro || 0) * Math.PI / 180 }); if (z.parete) p.metti(new Modello('parete')).p('parete', z.parete, box(6, 4, .1), { z: -.34, alfa: 1, lucido: .1, y: -.5 });
  return t => { const n = z.t ?? t, q = (m.atti[z.gesto || 'fermo'])(n, m, z.q || {}); if (!z.gesto) { q.occhi = Math.max(q.occhi, .80); q.busto.rx = 0; q.testa.ry = -.07; q.testa.rz = 0; } if (z.faccia) E.faccia(q, z.faccia); if (z.sguardo) q.sguardo = z.sguardo; if (z.bocca) { q.bocca = z.bocca[0]; q.larga = z.bocca[1]; } m.posa(q);
    const d = 5, a = z.altezza || 1.02, y = z.y ?? 1.395, x = z.x || 0; p.camera({ pos: [x, y, d], guarda: [x, y, 0], fov: 2 * Math.atan(a / 2 / d) * 180 / Math.PI }); p.stato.amb = z.amb ?? .07; p.stato.pelle = 2; p.stato.glow = 0; p.luce(...STUDIO.map((l, i) => z.forza ? { ...l, col: l.col.map(c => c * z.forza) } : l)); };
} } };

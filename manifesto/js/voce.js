// La voce dentro la scena: quando comincia ogni battuta e ogni parola, quanto e' aperta la bocca di chi parla.
// I dati li prepara voce.py (regie/<film>_voce.json); film.py li passa alla scena in opz.voce, con opz.da = secondo del film in cui la scena ha t = 0.
import { clamp } from './palco.js';
export function voce(z = {}) {
  const v = z.voce || {}, da = z.da || 0, B = v.battute || {}, F = v.fps || 30, bat = n => B[n] || { da, a: da, parole: [] };
  const valore = (l, x) => { if (!l || !l.v.length) return 0; const i = x * F - l.i, k = Math.floor(i), u = i - k, q = j => l.v[j] ?? 0; return (q(k) * (1 - u) + q(k + 1) * u) / 100; };
  const q = {
    /** Inizio e fine di una battuta, nel tempo della scena. */
    da: n => bat(n).da - da, a: n => bat(n).a - da,
    /** Inizio di una parola: numero (0, 1, 2...) o prime lettere. */
    parola: (n, i) => { const w = bat(n).parole, k = typeof i === 'number' ? w[i] : w.find(x => x.p.toLowerCase().replace(/[^a-z']/g, '').startsWith(i.toLowerCase())); return (k ? k.da : bat(n).da) - da; },
    fineParola: (n, i) => { const w = bat(n).parole, k = typeof i === 'number' ? w[i] : w.find(x => x.p.toLowerCase().replace(/[^a-z']/g, '').startsWith(i.toLowerCase())); return (k ? k.a : bat(n).a) - da; },
    /** [aperta 0..1, larga -1..1] della bocca di "chi" adesso. */
    bocca: (chi, t) => { const b = (v.bocca || {})[chi]; return b ? [clamp(valore({ i: b.i, v: b.a }, t + da)), clamp(valore({ i: b.i, v: b.l }, t + da), -1, 1)] : [0, 0]; },
    /** Scrive la bocca nella posa. forza = quanto esagera. */
    parla: (p, chi, t, forza = 1) => { const [a, l] = q.bocca(chi, t); if (a > .03) { p.bocca = clamp(a * forza, 0, 1.1); p.larga = l; } else if (!p.tieniBocca) p.bocca = 0; return p; },
    /** Quanta voce c'e' adesso, liscia (0..1): muove testa e busto con le parole. */
    forza: (chi, t) => { const b = (v.bocca || {})[chi]; return b ? clamp(valore({ i: b.i, v: b.e }, t + da)) : 0; },
    /** Tutto insieme: bocca, testa che accompagna, sopracciglia che salgono sugli accenti. k = quanto e' animata. */
    recita: (p, chi, t, k = 1, forza = 1) => { q.parla(p, chi, t, forza); const e = q.forza(chi, t), e0 = q.forza(chi, t - .12); p.testa.rx = (p.testa.rx || 0) + k * (.10 * e - .05 * e0); p.testa.rz = (p.testa.rz || 0) + k * .05 * Math.sin((t + da) * 5.1) * e; p.testa.ry = (p.testa.ry || 0) + k * .05 * Math.sin((t + da) * 3.3 + 1) * e; p.busto.rx = (p.busto.rx || 0) + k * .03 * e; p.spalle = (p.spalle || 0) + k * .22 * e; p.ciglia = (p.ciglia || 0) + k * .45 * Math.max(0, e - e0 * .5); return p; },
  };
  return q;
}

// Il traffico e i mezzi che arrivano, si fermano e ripartono. x positivo = destra; verso -1 = verso sinistra.
const morbido = u => u * u * (3 - 2 * u);
/** Una corsia che scorre per sempre: mezzi = modelli con m.gira(metri), z = dove, verso, v = metri al secondo, giro = lunghezza della corsia (ognuno riparte da capo quando esce), coda: true = fermi in colonna, un passo ogni tanto. */
export function corsia(S, p, mezzi, o = {}) {
  const L = o.giro || 60, v = o.v ?? 6, k = o.verso || 1, n = mezzi.length, y = o.y || 0; mezzi.forEach((m, i) => { m.separato = true; p.metti(m, { x: 0, y, z: o.z || 0, ry: k > 0 ? 0 : Math.PI }); });
  S.vive.push({ muovi: t => mezzi.forEach((m, i) => { let s; if (o.coda) { const q = t / (o.coda === true ? 5 : o.coda) - i * .12, f = Math.floor(q); s = (f + morbido(Math.min(1, Math.max(0, (q - f) / .3)))) * .9 + i * (o.passo || 5); m.radice.position.x = k * (s - (n - 1) * (o.passo || 5) / 2 - (o.da || 0)); } else { s = t * v + i * L / n + (o.fase || 0); m.radice.position.x = k * (((s % L) + L) % L - L / 2); } if (m.gira) m.gira(s); if (m.muovi) m.muovi(t); }) }); return mezzi;
}
/** Un mezzo che arriva, si ferma e riparte: soste = [[secondo in cui si ferma, secondo in cui riparte], ...]. Prima e dopo e' fuori vista. x = dove si ferma. */
export function fermata(S, p, m, soste, o = {}) {
  const k = o.verso || -1, X = o.x || 0, L = o.lontano || 26, T = o.tempo || 3.2; m.separato = true; p.metti(m, { x: 60, y: o.y || 0, z: o.z || 0, ry: k > 0 ? 0 : Math.PI });
  S.vive.push({ muovi: t => { let s = null; for (const [a, b = 1e9] of soste || []) { if (t >= a - T && t <= b + T) s = t < a ? -L * Math.pow(1 - (t - a + T) / T, 2) : t <= b ? 0 : L * Math.pow((t - b) / T, 2); } m.radice.visible = s !== null; if (s === null) return; m.radice.position.x = X + k * s; if (m.gira) m.gira(s); if (m.porte) { const [a, b] = soste.find(([q, w = 1e9]) => t >= q - T && t <= w + T); m.porte(Math.max(0, Math.min(1, (t - a - .3) / .5, (b - .2 - t) / .5)), o.lato || 0); } if (m.muovi) m.muovi(t); } }); return m;
}

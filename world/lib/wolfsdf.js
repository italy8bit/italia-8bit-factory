// LUPO MASCOTTE come superficie UNICA: testa, busto, braccia, gambe, coda e ciuffi sono forme a distanza (SDF)
// fuse con unioni morbide (smin), poi trasformate in una sola mesh con "surface nets". Niente pezzi staccati:
// le giunture sono raccordi continui. Proporzioni dalla scheda reference/lupo/lupo_master_tpose.png
// (1 unità = 1 m, altezza totale circa 1,5 m, circa 3 teste). Il lupo guarda +z, piedi a y = 0, T-pose.
// Occhi, naso, sopracciglia, sorriso, interno orecchie e bandana sono dettagli appoggiati sulla superficie.
import * as THREE from '../vendor/three/three.module.js';
import { hash, toon } from './pixel.js';

// colori fissi + i loro toni d'ombra della luce a gradini (così le ombre restano calde, mai lilla)
export const WOLF_COLORS = ['#865236', '#B38459', '#F6D7A3', '#271D19', '#E08A1C', '#c62a24', '#1c1512', '#ffffff',
  '#6a3e28', '#4e2c1c', '#8e6a44', '#d8b484', '#c09a6c', '#a07a52', '#9a1e1a', '#fff6ec'];

// ---------------------------------------------------------------- primitive SDF (iq)
function len3(x, y, z) { return Math.sqrt(x * x + y * y + z * z); }
function sdEllipsoid(px, py, pz, c, r) {
  const x = px - c[0], y = py - c[1], z = pz - c[2];
  const k0 = len3(x / r[0], y / r[1], z / r[2]), k1 = len3(x / (r[0] * r[0]), y / (r[1] * r[1]), z / (r[2] * r[2]));
  return k1 < 1e-9 ? -Math.min(...r) : k0 * (k0 - 1) / k1;
}
function sdRoundCone(px, py, pz, a, b, r1, r2) {
  const bax = b[0] - a[0], bay = b[1] - a[1], baz = b[2] - a[2];
  const l2 = bax * bax + bay * bay + baz * baz, rr = r1 - r2, a2 = l2 - rr * rr, il2 = 1 / l2;
  const pax = px - a[0], pay = py - a[1], paz = pz - a[2];
  const y = pax * bax + pay * bay + paz * baz, z = y - l2;
  const xx = pax * l2 - bax * y, xy = pay * l2 - bay * y, xz = paz * l2 - baz * y;
  const x2 = xx * xx + xy * xy + xz * xz, y2 = y * y * l2, z2 = z * z * l2;
  const k = Math.sign(rr) * rr * rr * x2;
  if (Math.sign(z) * a2 * z2 > k) return Math.sqrt(x2 + z2) * il2 - r2;
  if (Math.sign(y) * a2 * y2 < k) return Math.sqrt(x2 + y2) * il2 - r1;
  return (Math.sqrt(x2 * a2 * il2) + y * rr) * il2 - r1;
}
function smin(a, b, k) { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; }

// ---------------------------------------------------------------- il lupo (T-pose)
// Ogni parte: {tag, k (morbidezza dell'unione), f(x,y,z) -> distanza}. Le parti con k grande si fondono di più.
export function wolfParts(P = {}) {
  const parts = [];
  const E = (tag, c, r, k) => parts.push({ tag, k, f: (x, y, z) => sdEllipsoid(x, y, z, c, r) });
  const R = (tag, a, b, r1, r2, k) => parts.push({ tag, k, f: (x, y, z) => sdRoundCone(x, y, z, a, b, r1, r2) });
  const HY = 1.08;                                                    // centro della testa (scheda: testa circa 40% dell'altezza)
  // busto a pera: petto stretto, fianchi e pancia larghi; collo corto sotto la testa
  E('body', [0, 0.64, -0.01], [0.17, 0.2, 0.14], 0.0);
  E('belly', [0, 0.44, 0.0], [0.2, 0.17, 0.16], 0.12);
  E('body', [0, 0.82, -0.01], [0.12, 0.08, 0.1], 0.1);
  // testa grande e larga, guance piene, muso corto
  E('head', [0, HY, -0.01], [0.26, 0.225, 0.22], 0.1);
  E('cheek', [-0.14, HY - 0.07, 0.05], [0.13, 0.1, 0.12], 0.07);
  E('cheek', [0.14, HY - 0.07, 0.05], [0.13, 0.1, 0.12], 0.07);
  E('snout', [0, HY - 0.055, 0.17], [0.085, 0.065, 0.1], 0.06);
  // pelo spettinato: tanti ciuffi CORTI attorno alla sagoma (sopra marroni, guance in basso crema)
  const tufts = [];
  const ring = (n, a0, a1, rx, ry, len, r, tag, z = -0.02, cy = HY) => {
    for (let i = 0; i < n; i++) {
      const a = a0 + (a1 - a0) * (i + 0.5) / n, j = 0.75 + 0.5 * hash(i, n, 17);
      const bx = Math.cos(a) * rx, by = cy + Math.sin(a) * ry;
      tufts.push([tag, [bx, by, z], [bx + Math.cos(a + 0.25) * len * j, by + Math.sin(a + 0.25) * len * j, z + 0.01], r]);
    }
  };
  ring(8, 0.45, 2.7, 0.19, 0.18, 0.13, 0.05, 'hair');             // corona sopra la testa
  ring(4, -0.6, 0.3, 0.24, 0.15, 0.14, 0.05, 'hair');             // lati della testa
  ring(4, 2.85, 3.75, 0.24, 0.15, 0.14, 0.05, 'hair');
  ring(3, -0.95, -0.45, 0.22, 0.12, 0.11, 0.045, 'ctuft', 0.03);  // guance basse crema (di lato: non toccano le spalle)
  ring(3, 3.6, 4.1, 0.22, 0.12, 0.11, 0.045, 'ctuft', 0.03);
  ring(6, 0.3, 2.85, 0.17, 0.15, 0.13, 0.055, 'hair', -0.15);     // pelo dietro la testa
  for (const [y, zl, xs] of [[HY + 0.12, 0.16, 0], [HY + 0.02, 0.18, 0.06], [HY - 0.08, 0.16, 0.05], [HY + 0.05, 0.15, -0.1], [HY - 0.05, 0.14, 0.12]]) {
    for (const sd of [-1, 1]) {                                    // ciuffi che escono all'indietro (sagoma di profilo)
      if (xs === 0 && sd > 0) continue;
      tufts.push(['hair', [sd * xs, y, -0.15], [sd * xs * 1.3, y + 0.03, -0.15 - zl], 0.055]);
    }
  }
  for (const [tag, a, b, r] of tufts) R(tag, a, b, r, 0.008, 0.016);
  // orecchie grandi a punta, appiattite, ben fuori dal pelo
  for (const sd of [-1, 1]) {
    const a = [sd * 0.16, HY + 0.14, -0.04], b = [sd * 0.25, HY + 0.42, -0.05];
    parts.push({ tag: 'ear', k: 0.035, f: (x, y, z) => sdRoundCone(x, y, (z + 0.045) * 1.25 - 0.045, a, b, 0.105, 0.012) / 1.2 });
  }
  // braccia in T-pose: più sottili verso il polso, zampa con indice teso e pollice
  for (const sd of [-1, 1]) {
    R('arm', [sd * 0.13, 0.78, -0.01], [sd * 0.36, 0.785, 0.0], 0.065, 0.05, 0.09);
    R('arm', [sd * 0.36, 0.785, 0.0], [sd * 0.55, 0.785, 0.01], 0.05, 0.045, 0.03);
    // zampa aperta: palmo piatto (rivolto in avanti), quattro dita unite e pollice in su
    E('paw', [sd * 0.6, 0.785, 0.012], [0.06, 0.058, 0.036], 0.035);
    for (const dy of [-0.039, -0.013, 0.013, 0.039]) R('paw', [sd * 0.63, 0.785 + dy * 0.9, 0.012], [sd * (0.69 - Math.abs(dy) * 0.5), 0.785 + dy, 0.012], 0.019, 0.016, 0.01);
    R('paw', [sd * 0.585, 0.82, 0.02], [sd * 0.605, 0.865, 0.03], 0.02, 0.016, 0.015);
  }
  // gambe corte e grosse, piedi grandi crema un po' divaricati
  for (const sd of [-1, 1]) {
    R('leg', [sd * 0.1, 0.34, 0.0], [sd * 0.15, 0.12, 0.01], 0.105, 0.09, 0.1);
    E('foot', [sd * 0.17, 0.05, 0.05], [0.12, 0.06, 0.13], 0.06);
  }
  // coda folta a fiamma: esce dal bacino, scende di lato e risale; punta crema
  // coda folta a ricciolo: esce dal fianco, scende, si gonfia, risale e la punta crema curva verso il corpo
  const T = [[-0.06, 0.3, -0.13], [-0.2, 0.19, -0.18], [-0.36, 0.19, -0.19], [-0.47, 0.32, -0.18], [-0.47, 0.49, -0.16], [-0.39, 0.6, -0.15], [-0.31, 0.63, -0.14]];
  const TR = [0.05, 0.08, 0.105, 0.105, 0.08, 0.04, 0.006];
  for (let i = 0; i < T.length - 1; i++) R(i < 3 ? 'tail' : 'tailtip', T[i], T[i + 1], TR[i], TR[i + 1], 0.05);
  // ciuffi sul bordo esterno della coda (sagoma seghettata come nella scheda)
  for (const [a, b, tag] of [[[-0.3, 0.12, -0.19], [-0.34, 0.06, -0.19], 'tail'], [[-0.44, 0.2, -0.19], [-0.52, 0.17, -0.19], 'tail'],
    [[-0.53, 0.36, -0.18], [-0.6, 0.38, -0.18], 'tailtip'], [[-0.52, 0.5, -0.16], [-0.57, 0.57, -0.16], 'tailtip']]) R(tag, a, b, 0.035, 0.006, 0.015);
  return parts;
}

export function wolfSDF(parts) {
  return (x, y, z) => {
    let d = 1e9, tag = null, best = 1e9;
    for (const p of parts) {
      const v = p.f(x, y, z);
      if (v < best) { best = v; tag = p.tag; }
      d = d === 1e9 ? v : (p.k > 0 ? smin(d, v, p.k) : Math.min(d, v));
    }
    return [d, tag];
  };
}

// ---------------------------------------------------------------- surface nets: SDF -> mesh unica
export function surfaceNets(sdf, bmin, bmax, h) {
  const nx = Math.ceil((bmax[0] - bmin[0]) / h) + 1, ny = Math.ceil((bmax[1] - bmin[1]) / h) + 1, nz = Math.ceil((bmax[2] - bmin[2]) / h) + 1;
  const F = new Float32Array(nx * ny * nz);
  const I = (i, j, k) => i + nx * (j + ny * k);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++)
    F[I(i, j, k)] = sdf(bmin[0] + i * h, bmin[1] + j * h, bmin[2] + k * h)[0];
  const cellV = new Int32Array(nx * ny * nz).fill(-1);
  const verts = [];
  const corners = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]];
  const edges = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const v = corners.map(([a, b, c]) => F[I(i + a, j + b, k + c)]);
    let neg = 0; for (const x of v) if (x < 0) neg++;
    if (neg === 0 || neg === 8) continue;
    let sx = 0, sy = 0, sz = 0, n = 0;
    for (const [e0, e1] of edges) {
      const a = v[e0], b = v[e1];
      if ((a < 0) === (b < 0)) continue;
      const t = a / (a - b), c0 = corners[e0], c1 = corners[e1];
      sx += c0[0] + (c1[0] - c0[0]) * t; sy += c0[1] + (c1[1] - c0[1]) * t; sz += c0[2] + (c1[2] - c0[2]) * t; n++;
    }
    cellV[I(i, j, k)] = verts.length / 3;
    verts.push(bmin[0] + (i + sx / n) * h, bmin[1] + (j + sy / n) * h, bmin[2] + (k + sz / n) * h);
  }
  const tris = [];
  const quad = (a, b, c, d, flip) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; if (flip) tris.push(a, c, b, a, d, c); else tris.push(a, b, c, a, c, d); };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const s = F[I(i, j, k)] < 0;
    if (i < nx - 1 && s !== (F[I(i + 1, j, k)] < 0))
      quad(cellV[I(i, j - 1, k - 1)], cellV[I(i, j, k - 1)], cellV[I(i, j, k)], cellV[I(i, j - 1, k)], !s);
    if (j < ny - 1 && s !== (F[I(i, j + 1, k)] < 0))
      quad(cellV[I(i - 1, j, k - 1)], cellV[I(i - 1, j, k)], cellV[I(i, j, k)], cellV[I(i, j, k - 1)], !s);
    if (k < nz - 1 && s !== (F[I(i, j, k + 1)] < 0))
      quad(cellV[I(i - 1, j - 1, k)], cellV[I(i, j - 1, k)], cellV[I(i, j, k)], cellV[I(i - 1, j, k)], !s);
  }
  return { verts, tris };
}

// ---------------------------------------------------------------- colore per faccia (pelo, crema, zampe)
const COL = { fur: '#865236', light: '#B38459', cream: '#F6D7A3' };
// pelli: 'base' = lupo marrone ufficiale; 'blu' = PROVA dei colori del Lupo base v2 (characters/, pelo blu, occhi verdi)
export const SKINS = {
  base: { fur: '#865236', light: '#B38459', cream: '#F6D7A3', iris: '#b8640c', ring: '#E08A1C', earIn: '#F6D7A3' },
  blu:  { fur: '#3e57a2', light: '#f9ecd6', cream: '#eedabb', iris: '#2c7a44', ring: '#84d67c', earIn: '#eedabb' },
};
let SK = SKINS.base;
function faceColor(tag, x, y, z, outfit = 'base') {
  const HY = 1.08;
  const COL = SK;
  let c = COL.fur;
  if (tag === 'ctuft' || tag === 'snout' || tag === 'foot') c = COL.cream;
  if (tag === 'tail' || tag === 'tailtip') {                    // punta crema con bordo a denti di sega
    const saw = ((((x * 22 + z * 9) % 1) + 1) % 1) - 0.5;
    if (y + 0.07 * saw > 0.44) c = COL.cream; else c = COL.fur;
  }
  if ((tag === 'cheek' || tag === 'head') && z > 0.03 && y < HY - 0.035 + 0.04 * (Math.abs(x) / 0.25) ** 2 && Math.abs(x) < 0.25) c = COL.cream;
  if ((tag === 'belly' || tag === 'body') && z > 0.05 && Math.abs(x) < 0.1 + 0.04 * Math.sin(Math.min(1, Math.max(0, (y - 0.28) / 0.55)) * Math.PI) && y > 0.28 && y < 0.86) c = COL.cream;
  if (tag === 'paw') c = COL.light;
  if (outfit === 'gangster' && (tag === 'belly' || tag === 'body') && y > 0.3 && y < 0.88) {
    // gilet antracite chiuso, camicia bianca nello scollo a V, bottoni (sobrio: niente giacca)
    const v = Math.abs(x) < 0.075 * Math.max(0, (y - 0.62) / 0.26) && z > 0.0;
    c = v ? '#fff6ec' : '#2e2a30';
    if (!v && z > 0.12 && Math.abs(x) < 0.012 && (Math.round(y * 30) % 3 === 0)) c = '#aba1ac';
    if (y < 0.36) c = '#3a3440';                                 // pantaloni (fascia bassa)
  }
  return new THREE.Color(c);
}

// ---------------------------------------------------------------- scheletro (ossa snodabili)
// p = giuntura (coordinate del modello in T-pose), end = fine del segmento, r = raggio (per i pesi), parent.
// Il lupo destro è a -x (guarda verso +z).
export const BONES = {
  hips:    { p: [0, 0.42, 0],          end: [0, 0.6, 0],        r: 0.19, parent: null },
  spine:   { p: [0, 0.6, 0],           end: [0, 0.76, 0],       r: 0.17, parent: 'hips' },
  chest:   { p: [0, 0.76, 0],          end: [0, 0.9, 0],        r: 0.13, parent: 'spine' },
  head:    { p: [0, 0.9, 0],           end: [0, 1.3, 0],        r: 0.24, parent: 'chest' },
  earR:    { p: [-0.16, 1.2, -0.04],    end: [-0.25, 1.5, -0.05], r: 0.06, parent: 'head' },
  earL:    { p: [0.16, 1.2, -0.04],     end: [0.25, 1.5, -0.05], r: 0.06, parent: 'head' },
  armR_up: { p: [-0.13, 0.785, 0],     end: [-0.36, 0.785, 0],  r: 0.065, parent: 'chest' },
  armR_lo: { p: [-0.36, 0.785, 0],     end: [-0.55, 0.785, 0.01], r: 0.05, parent: 'armR_up' },
  handR:   { p: [-0.55, 0.785, 0.01],  end: [-0.72, 0.79, 0.035], r: 0.05, parent: 'armR_lo' },
  armL_up: { p: [0.13, 0.785, 0],      end: [0.36, 0.785, 0],   r: 0.065, parent: 'chest' },
  armL_lo: { p: [0.36, 0.785, 0],      end: [0.55, 0.785, 0.01], r: 0.05, parent: 'armL_up' },
  handL:   { p: [0.55, 0.785, 0.01],   end: [0.72, 0.79, 0.035], r: 0.05, parent: 'armL_lo' },
  legR_up: { p: [-0.1, 0.36, 0],       end: [-0.13, 0.22, 0.005], r: 0.105, parent: 'hips' },
  legR_lo: { p: [-0.13, 0.22, 0.005],  end: [-0.15, 0.1, 0.01], r: 0.095, parent: 'legR_up' },
  footR:   { p: [-0.15, 0.1, 0.01],    end: [-0.17, 0.04, 0.14], r: 0.1, parent: 'legR_lo' },
  legL_up: { p: [0.1, 0.36, 0],        end: [0.13, 0.22, 0.005], r: 0.105, parent: 'hips' },
  legL_lo: { p: [0.13, 0.22, 0.005],   end: [0.15, 0.1, 0.01],  r: 0.095, parent: 'legL_up' },
  footL:   { p: [0.15, 0.1, 0.01],     end: [0.17, 0.04, 0.14], r: 0.1, parent: 'legL_lo' },
  tail1:   { p: [-0.06, 0.3, -0.13],   end: [-0.2, 0.19, -0.18], r: 0.06, parent: 'hips' },
  tail2:   { p: [-0.2, 0.19, -0.18],   end: [-0.36, 0.19, -0.19], r: 0.09, parent: 'tail1' },
  tail3:   { p: [-0.36, 0.19, -0.19],  end: [-0.47, 0.32, -0.18], r: 0.105, parent: 'tail2' },
  tail4:   { p: [-0.47, 0.32, -0.18],  end: [-0.31, 0.63, -0.14], r: 0.09, parent: 'tail3' },
};
const HEADTAGS = new Set(['head', 'cheek', 'snout', 'hair', 'ctuft', 'ear']);
function candidates(tag, x) {
  const S = x < 0 ? 'R' : 'L';
  if (HEADTAGS.has(tag)) return ['head', 'chest'];
  if (tag === 'arm') return [`arm${S}_up`, `arm${S}_lo`, 'chest'];
  if (tag === 'paw') return [`arm${S}_lo`, `hand${S}`];
  if (tag === 'leg' || tag === 'foot') return [`leg${S}_up`, `leg${S}_lo`, `foot${S}`, 'hips'];
  if (tag === 'tail' || tag === 'tailtip') return ['tail1', 'tail2', 'tail3', 'tail4', 'hips'];
  return ['hips', 'spine', 'chest', 'armR_up', 'armL_up', 'legR_up', 'legL_up', 'tail1'];
}
function segDist(p, a, b) {
  const ab = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], ap = [p[0] - a[0], p[1] - a[1], p[2] - a[2]];
  const t = Math.min(1, Math.max(0, (ap[0] * ab[0] + ap[1] * ab[1] + ap[2] * ab[2]) / (ab[0] ** 2 + ab[1] ** 2 + ab[2] ** 2)));
  return Math.hypot(ap[0] - ab[0] * t, ap[1] - ab[1] * t, ap[2] - ab[2] * t);
}
// pesi morbidi: vicino alla giuntura due ossa si dividono il vertice -> la pelle si piega senza aprirsi
function skinWeights(tag, p) {
  let list;
  if (tag === 'ear') {                                     // orecchie: rigide sul loro osso, raccordo alla base
    const k = Math.min(1, Math.max(0, (p[1] - 1.2) / 0.07)), e = p[0] < 0 ? 'earR' : 'earL';
    list = [[e, k], ['head', 1 - k]];
  } else if (HEADTAGS.has(tag)) {                          // la testa è rigida; solo il collo si piega col petto
    const k = Math.min(1, Math.max(0, (p[1] - 0.84) / 0.09));
    list = [['head', k], ['chest', 1 - k]];
  } else {
    list = candidates(tag, p[0]).map(n => {
      const B = BONES[n], d = Math.max(segDist(p, B.p, B.end) - B.r, 0) + 0.012;
      return [n, 1 / d ** 4];
    });
  }
  list.sort((a, b) => b[1] - a[1]); list = list.slice(0, 4);
  const sum = list.reduce((s, x) => s + x[1], 0) || 1;
  return list.map(([n, w]) => [n, w / sum]);
}

// ---------------------------------------------------------------- occhi in 2D, fedeli alla scheda
// Coordinate dell'occhio: u verso l'esterno del viso, v in alto (metri). Sclera = ovale alto tagliato in alto da una
// linea che scende verso il naso; iride ambra e pupilla grande spostate verso il naso; luce in alto a sinistra.
function ellipsePts(cx, cy, rx, ry, n = 28) { const o = []; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; o.push([cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]); } return o; }
function clipPoly(subject, clip) {                          // Sutherland-Hodgman (clip convesso, antiorario)
  let out = subject;
  for (let i = 0; i < clip.length; i++) {
    const A = clip[i], B = clip[(i + 1) % clip.length], inp = out; out = [];
    const inside = P => (B[0] - A[0]) * (P[1] - A[1]) - (B[1] - A[1]) * (P[0] - A[0]) >= 0;
    const X = (P, Q) => { const a1 = B[1] - A[1], b1 = A[0] - B[0], c1 = a1 * A[0] + b1 * A[1]; const a2 = Q[1] - P[1], b2 = P[0] - Q[0], c2 = a2 * P[0] + b2 * P[1]; const d = a1 * b2 - a2 * b1; return [(b2 * c1 - b1 * c2) / d, (a1 * c2 - a2 * c1) / d]; };
    for (let j = 0; j < inp.length; j++) {
      const P = inp[j], Q = inp[(j + 1) % inp.length];
      if (inside(Q)) { if (!inside(P)) out.push(X(P, Q)); out.push(Q); } else if (inside(P)) out.push(X(P, Q));
    }
    if (!out.length) break;
  }
  return out;
}
function eyeShapes() {
  const RX = 0.043, RY = 0.052;
  const lidIn = [-0.06, 0.02], lidOut = [0.06, 0.056];           // linea della palpebra: bassa verso il naso
  const cut = pts => clipPoly(pts, [[lidOut[0], lidOut[1]], [lidIn[0], lidIn[1]], [-0.2, -0.3], [0.2, -0.3]]);
  const sclera = cut(ellipsePts(0, 0, RX, RY));
  const outline = cut(ellipsePts(0, 0, RX + 0.007, RY + 0.007)).map(([x, y]) => [x, y]);
  const iris = clipPoly(ellipsePts(-0.012, -0.006, 0.027, 0.037), sclera);
  const ring = clipPoly(ellipsePts(-0.012, -0.006, 0.023, 0.033), sclera);
  const pupil = clipPoly(ellipsePts(-0.015, 0.0, 0.017, 0.029), sclera);
  // palpebra superiore spessa: striscia sopra la linea di taglio, più alta verso il naso
  const lid = [[lidIn[0] * 0.75, lidIn[1] + 0.003], [lidOut[0] * 0.72, lidOut[1] - 0.006 + 0.003], [lidOut[0] * 0.72, lidOut[1] + 0.006], [lidIn[0] * 0.75, lidIn[1] + 0.02]];
  // sopracciglio: arco spesso, grosso vicino al naso, sottile e alzato all'esterno
  const brow = [];
  const bv = t => 0.04 + 0.036 * Math.sin(t * 2.5) - 0.016 * (1 - t);   // parte bassa vicino al naso, sale all'esterno
  for (let i = 0; i <= 10; i++) { const t = i / 10; brow.push([-0.055 + t * 0.115, bv(t) + 0.034 * (1 - t * 0.8)]); }
  for (let i = 10; i >= 0; i--) { const t = i / 10; brow.push([-0.055 + t * 0.115, bv(t) - 0.002]); }
  return { sclera, outline, iris, ring, pupil, lid, brow, hl: [[-0.03, 0.012], [-0.018, 0.012], [-0.018, 0.024], [-0.03, 0.024]] };
}

export function createWolfSDF(opts = {}) {
  SK = SKINS[opts.skin || 'base'] || SKINS.base;
  const h = opts.cell || 0.016;
  const parts = wolfParts();
  const sdf = wolfSDF(parts);
  const { verts, tris } = surfaceNets(sdf, [-0.82, -0.04, -0.42], [0.82, 1.62, 0.4], h);
  const names = Object.keys(BONES), idx = Object.fromEntries(names.map((n, i) => [n, i]));
  const pos = [], col = [], sIdx = [], sW = [];
  const g = (x, y, z) => { const e = 0.002; return [sdf(x + e, y, z)[0] - sdf(x - e, y, z)[0], sdf(x, y + e, z)[0] - sdf(x, y - e, z)[0], sdf(x, y, z + e)[0] - sdf(x, y, z - e)[0]]; };
  const wCache = new Map();
  const weightsAt = (v) => {                                 // stessi pesi per vertici coincidenti -> niente crepe
    const key = v.map(x => x.toFixed(5)).join(',');
    if (!wCache.has(key)) wCache.set(key, skinWeights(sdf(v[0], v[1], v[2])[1], v));
    return wCache.get(key);
  };
  for (let t = 0; t < tris.length; t += 3) {
    const A = tris[t] * 3, Bi = tris[t + 1] * 3, Ci = tris[t + 2] * 3;
    let a = verts.slice(A, A + 3), b = verts.slice(Bi, Bi + 3), c = verts.slice(Ci, Ci + 3);
    const cx = (a[0] + b[0] + c[0]) / 3, cy = (a[1] + b[1] + c[1]) / 3, cz = (a[2] + b[2] + c[2]) / 3;
    const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    const gr = g(cx, cy, cz);
    if (n[0] * gr[0] + n[1] * gr[1] + n[2] * gr[2] < 0) [b, c] = [c, b];
    const fc = faceColor(sdf(cx, cy, cz)[1], cx, cy, cz, opts.outfit || 'base');
    for (const vv of [a, b, c]) {
      pos.push(...vv); col.push(fc.r, fc.g, fc.b);
      const w = weightsAt(vv);
      for (let q = 0; q < 4; q++) { sIdx.push(w[q] ? idx[w[q][0]] : 0); sW.push(w[q] ? w[q][1] : 0); }
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(sIdx, 4));
  geo.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sW, 4));
  geo.computeVertexNormals();
  // ossa
  const bones = {};
  for (const n of names) { const b = new THREE.Bone(); b.name = n; bones[n] = b; }
  for (const n of names) {
    const B = BONES[n], b = bones[n];
    if (B.parent) { const P = BONES[B.parent].p; b.position.set(B.p[0] - P[0], B.p[1] - P[1], B.p[2] - P[2]); bones[B.parent].add(b); }
    else b.position.set(...B.p);
  }
  const body = new THREE.SkinnedMesh(geo, toon({ vertexColors: true }));
  body.castShadow = body.receiveShadow = true;
  body.add(bones.hips); body.updateMatrixWorld(true);
  body.bind(new THREE.Skeleton(names.map(n => bones[n])));
  body.frustumCulled = false;
  const root = new THREE.Group(); root.add(body);
  // i dettagli rigidi seguono un osso: si costruiscono in coordinate del modello e poi si agganciano
  const attach = (m, bone) => { const P = BONES[bone].p; m.position.x -= P[0]; m.position.y -= P[1]; m.position.z -= P[2]; bones[bone].add(m); return m; };

  const surf = (x, y, z0 = 0.6) => {
    let z = z0;
    for (let i = 0; i < 80; i++) { const d = sdf(x, y, z)[0]; if (d < 0.0005) break; z -= Math.max(d, 0.002); }
    const gr = g(x, y, z), L = Math.hypot(...gr) || 1;
    return { p: new THREE.Vector3(x, y, z), n: new THREE.Vector3(gr[0] / L, gr[1] / L, gr[2] / L) };
  };
  const mb = (hex) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex) });
  const shapeMesh = (pts, hex, z, mirror) => {
    const sh = new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(mirror * x, y)));
    const m = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshBasicMaterial({ color: new THREE.Color(hex), side: THREE.DoubleSide }));
    m.position.z = z; return m;
  };
  const HY = 1.08;
  // occhi: piani 2D poggiati sul viso, rivolti quasi in avanti (stesso sguardo per i due occhi, niente strabismo)
  const E = eyeShapes();
  const eyesR = [];
  for (const sd of [-1, 1]) {
    const eg = new THREE.Group();
    const s = surf(sd * 0.078, HY + 0.035);
    const n = s.n.clone().multiplyScalar(0.35).add(new THREE.Vector3(0, 0, 0.65)).normalize();
    eg.position.copy(s.p).addScaledVector(n, 0.008);
    eg.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), n);
    const m = sd;                                              // u verso l'esterno: x = sd * u
    eg.add(shapeMesh(E.outline, '#271D19', 0.0, m));
    eg.add(shapeMesh(E.sclera, '#fff6ec', 0.002, m));
    eg.add(shapeMesh(E.iris, SK.iris, 0.004, m));
    eg.add(shapeMesh(E.ring, SK.ring, 0.005, m));
    eg.add(shapeMesh(E.pupil, '#120a0e', 0.006, m));
    eg.add(shapeMesh(E.hl.map(([x, y]) => [sd * x, y]), '#ffffff', 0.008, sd));   // luce: in alto a sinistra in entrambi
    // palpebra mobile: pelo che scende dall'alto (scala in y da 0 a 1) con il bordo scuro sotto
    const top = Math.max(...E.outline.map(q => q[1]));
    const lidPivot = new THREE.Group(); lidPivot.position.y = top; eg.add(lidPivot);
    lidPivot.add(shapeMesh(E.outline.map(([x, y]) => [x, y - top]), SK.fur, 0.0095, m));
    const lidEdge = shapeMesh([[-0.05, -0.004], [0.05, -0.004], [0.05, 0.004], [-0.05, 0.004]], '#271D19', 0.0098, 1);
    eg.add(lidEdge);
    lidPivot.scale.y = 0.001; lidPivot.visible = false; lidEdge.visible = false;
    const browG = new THREE.Group(); browG.position.set(m * -0.05, 0.04, 0); eg.add(browG);
    const bm = shapeMesh(E.brow.map(([x, y]) => [x + 0.05, y - 0.05]), '#1c1512', 0.012, m); browG.add(bm);
    eyesR.push({ lidPivot, lidEdge, top, browG, sd, bottom: Math.min(...E.outline.map(q => q[1])) });
    root.add(eg); attach(eg, 'head');
  }
  // naso nero lucido, sorriso, interno orecchie
  const nose = new THREE.Mesh(new THREE.IcosahedronGeometry(0.036, 1), toon({ color: new THREE.Color('#1c1512') })); nose.scale.set(1.35, 0.85, 0.9);
  { const s = surf(0, HY - 0.035); nose.position.copy(s.p).addScaledVector(s.n, 0.01); root.add(nose); attach(nose, 'head'); }
  { const s = surf(-0.012, HY - 0.02); const hl = new THREE.Mesh(new THREE.PlaneGeometry(0.03, 0.008), mb('#ffffff')); hl.position.copy(s.p).addScaledVector(s.n, 0.04); root.add(hl); attach(hl, 'head'); }
  const tube = (pts, r) => new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, r, 4), mb('#271D19'));
  const sm = [];
  for (let i = 0; i <= 12; i++) { const x = -0.11 + i * 0.22 / 12; const s = surf(x, HY - 0.11 + 0.035 * (Math.abs(x) / 0.11) ** 2); sm.push(s.p.clone().addScaledVector(s.n, 0.004)); }
  const smileM = attach(tube(sm, 0.0065), 'head');
  const mid = []; for (let i = 0; i <= 4; i++) { const s = surf(0, HY - 0.06 - i * 0.012); mid.push(s.p.clone().addScaledVector(s.n, 0.004)); }
  const midM = attach(tube(mid, 0.005), 'head');
  for (const sd of [-1, 1]) {
    const tri = new THREE.Shape([new THREE.Vector2(-0.055, 0), new THREE.Vector2(0.055, 0), new THREE.Vector2(sd * 0.035, 0.22)]);
    const m = new THREE.Mesh(new THREE.ShapeGeometry(tri), toon({ color: new THREE.Color(SK.earIn) }));
    const s = surf(sd * 0.2, HY + 0.24, 0.3);
    m.position.set(sd * 0.185, HY + 0.17, s.p.z + 0.006); m.rotation.z = -sd * 0.3; attach(m, sd < 0 ? 'earR' : 'earL');
  }
  // BOCCHE (tavola di lip sync): ogni forma è un gruppo 2D appoggiato sul muso: contorno scuro, interno, denti,
  // lingua. Il bordo alto segue la curva del sorriso. Con la bocca aperta il sorriso chiuso sparisce (un solo movimento).
  const mouthG = new THREE.Group();
  { const s = surf(0, HY - 0.098); const n = s.n.clone().multiplyScalar(0.4).add(new THREE.Vector3(0, 0, 0.6)).normalize();
    mouthG.position.copy(s.p).addScaledVector(n, 0.009); mouthG.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), n); }
  root.add(mouthG); attach(mouthG, 'head');
  const MOUTHS = MOUTH_SHAPES;
  const mouthSets = {};
  for (const [name, P] of Object.entries(MOUTHS)) { const gq = buildMouth(P, shapeMesh); gq.visible = false; mouthG.add(gq); mouthSets[name] = gq; }
  // dita dei piedi
  for (const sd of [-1, 1]) for (const dx of [-0.04, 0, 0.04]) {
    const s = surf(sd * 0.16 + dx, 0.04, 0.4);
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.05, 0.01), mb('#271D19')); m.position.copy(s.p).addScaledVector(s.n, 0.004);
    attach(m, sd < 0 ? 'footR' : 'footL');
  }
  // bandana (segue il petto)
  if (opts.outfit === 'gangster') {
    // fedora scura con fascia rossa, un po' inclinata, tra le orecchie; cravatta sottile nera
    const hat = new THREE.Group(); hat.position.set(0.02, HY + 0.2, -0.01); hat.rotation.set(-0.12, 0, -0.12);
    const black = toon({ color: new THREE.Color('#1c1512') });
    const INK = new THREE.MeshBasicMaterial({ color: new THREE.Color('#271D19'), side: THREE.BackSide });
    const part = (geo, m, y) => { const o = new THREE.Mesh(geo, m); o.position.y = y; hat.add(o);
      const h = new THREE.Mesh(geo, INK); h.position.y = y; h.scale.setScalar(1.06); h.userData.noNormals = true; hat.add(h); return o; };
    part(new THREE.CylinderGeometry(0.29, 0.29, 0.02, 16), black, 0);
    part(new THREE.CylinderGeometry(0.135, 0.16, 0.15, 10), black, 0.08);
    part(new THREE.CylinderGeometry(0.163, 0.163, 0.035, 10), toon({ color: new THREE.Color('#9a1e1a') }), 0.025);
    const dent = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.02, 0.18), new THREE.MeshBasicMaterial({ color: new THREE.Color('#3a3440') })); dent.position.y = 0.155; hat.add(dent);
    attach(hat, 'head');
    const s0 = surf(0, 0.8, 0.4);
    const tie = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.24, 0.012), black);
    tie.position.set(0, 0.7, s0.p.z + 0.018); tie.rotation.x = -0.12; attach(tie, 'chest');
    const knot = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.035, 0.02), black); knot.position.set(0, 0.825, s0.p.z + 0.02); attach(knot, 'chest');
  }
  if (opts.bandana !== false && opts.outfit !== 'gangster') {
    const red = toon({ color: new THREE.Color('#c62a24') });
    const INK = new THREE.MeshBasicMaterial({ color: new THREE.Color('#271D19'), side: THREE.BackSide });
    const OL = 0.0065;                                              // circa 1 pixel del contorno del lupo
    const hull = (m, bone) => {                                     // guscio scuro un filo più grande, visto solo dal retro
      const gq = m.geometry.clone(); gq.computeBoundingBox();
      const b = gq.boundingBox, c = b.getCenter(new THREE.Vector3()), sz = b.getSize(new THREE.Vector3());
      gq.translate(-c.x, -c.y, -c.z);
      gq.scale((sz.x + 2 * OL / m.scale.x) / Math.max(sz.x, 1e-4), (sz.y + 2 * OL / m.scale.y) / Math.max(sz.y, 1e-4), (sz.z + 2 * OL / m.scale.z) / Math.max(sz.z, 1e-4));
      gq.translate(c.x, c.y, c.z);
      const h = new THREE.Mesh(gq, INK); h.position.copy(m.position); h.rotation.copy(m.rotation); h.scale.copy(m.scale);
      h.castShadow = false; h.userData.noNormals = true; attach(h, bone); return h;
    };
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.035, 5, 14), red); ring.rotation.x = Math.PI / 2 - 0.15; ring.position.set(0, 0.85, -0.01); ring.scale.set(1, 0.85, 1);
    { const h = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.035 + OL, 5, 14), INK); h.rotation.copy(ring.rotation); h.position.copy(ring.position); h.scale.copy(ring.scale); h.userData.noNormals = true; attach(h, 'chest'); }
    attach(ring, 'chest');
    const s = surf(0, 0.82, 0.4);
    const kz = s.p.z + 0.03;
    const flat = (pts, x, y, z, rz, d = 0.012) => {                 // pezzo di stoffa piatto con un po' di spessore
      const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(([a, b]) => new THREE.Vector2(a, b))), { depth: d, bevelEnabled: false });
      const m = new THREE.Mesh(g, red); m.position.set(x, y, z); m.rotation.z = rz; hull(m, 'chest'); attach(m, 'chest'); return m;
    };
    const knot = new THREE.Mesh(new THREE.IcosahedronGeometry(0.04, 1), red); knot.scale.set(1.15, 0.95, 0.6);
    knot.position.set(0, 0.82, kz + 0.006); hull(knot, 'chest'); attach(knot, 'chest');
    for (const sd of [-1, 1]) {
      // ala corta verso l'esterno, un po' in su (come un fiocco)
      flat([[0, 0.025], [sd * 0.1, 0.05], [sd * 0.115, 0.0], [sd * 0.09, -0.035], [0, -0.025]], sd * 0.02, 0.825, kz - 0.012, 0);
      // lembo lungo che scende a punta, aperto a V
      flat([[-0.032, 0], [0.032, 0], [0.024, -0.12], [0, -0.175], [-0.024, -0.12]], sd * 0.03, 0.81, kz - 0.006, sd * 0.42);
    }
    // triangolo dietro: stoffa che si appoggia sulla nuca e sulla schiena (segue la superficie, punta in basso)
    const back = (x, y) => {
      let z = -0.6;
      for (let i = 0; i < 90; i++) { const d = sdf(x, y, z)[0]; if (d < 0.0005) break; z += Math.max(d, 0.002); }
      const gr = g(x, y, z), L = Math.hypot(...gr) || 1;
      return [x + gr[0] / L * 0.012, y + gr[1] / L * 0.012, z + gr[2] / L * 0.012];
    };
    const N = 10, bp = [], bi = [];
    for (let j = 0; j <= N; j++) {
      const t = j / N, y = 0.875 - 0.17 * t, hw = 0.155 * (1 - t) + 0.004;
      for (let i = 0; i <= N; i++) bp.push(...back(-hw + 2 * hw * i / N, y));
    }
    { // bordo scuro del triangolo dietro: stessa stoffa un filo più grande, appena sotto
      const op = [];
      for (let j = 0; j <= N; j++) {
        const t = j / N, y = 0.875 + OL - (0.17 + 2.4 * OL) * t, hw = (0.155 + OL) * (1 - t) + 0.004 + OL * 0.6;
        for (let i = 0; i <= N; i++) { const q = back(-hw + 2 * hw * i / N, y); op.push(q[0], q[1], q[2] + 0.004 * Math.sign(q[2] - 0) * 0 - 0.0); }
      }
      const og = new THREE.BufferGeometry(); og.setAttribute('position', new THREE.Float32BufferAttribute(op, 3));
      const oi = []; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const a = j * (N + 1) + i, b = a + 1, c = a + N + 1, d = c + 1; oi.push(a, c, b, b, c, d); }
      og.setIndex(oi);
      const om = new THREE.Mesh(og, new THREE.MeshBasicMaterial({ color: new THREE.Color('#271D19'), side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2 }));
      om.userData.noNormals = true; attach(om, 'chest');
    }
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const a = j * (N + 1) + i, b = a + 1, c = a + N + 1, d = c + 1;
      bi.push(a, c, b, b, c, d);
    }
    const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute(bp, 3)); bg.setIndex(bi);
    const bgn = bg.toNonIndexed(); bgn.computeVertexNormals();
    const bk = new THREE.Mesh(bgn, new THREE.MeshToonMaterial({ color: new THREE.Color('#c62a24'), side: THREE.DoubleSide }));
    attach(bk, 'chest');
  }
  root.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  // posa: {osso: [rx, ry, rz]} in radianti (gli altri tornano a zero)
  const pose = (P = {}) => { for (const n of names) { const r = P[n] || [0, 0, 0]; bones[n].rotation.set(r[0], r[1], r[2]); } };
  // espressione: jaw 0..1 (bocca aperta), width, round (O/U), brows [destro, sinistro] (-1 aggrottato .. 1 alzato),
  // lids [destro, sinistro] (0 aperto .. 1 chiuso), ears 0..1 (dritte)
  // mouth: nome della forma (MOUTH_SHAPES); se manca si sceglie da jaw/width/round (compatibile col lip sync dal volume)
  const face = ({ jaw = 0, width = 1, round = 0, brows = [0, 0], lids = [0, 0], ears = 0, mouth = null, open = null } = {}) => {
    let name = mouth;
    if (!name) name = jaw < 0.06 ? 'SMILE' : round > 0.5 ? (jaw > 0.5 ? 'O' : 'UW') : width > 1.15 ? 'CDG' : jaw > 0.6 ? 'AEI' : 'CDG';
    const k = open === null ? (mouth ? 1 : Math.min(1, 0.45 + jaw)) : open;
    const closed = name === 'SMILE' || name === 'BMP';
    for (const [n, gq] of Object.entries(mouthSets)) { gq.visible = !closed && n === name; gq.scale.y = Math.max(0.2, k); }
    smileM.visible = closed; midM.visible = closed;
    smileM.scale.set(name === 'BMP' ? 0.72 : 1, 1, 1); midM.visible = closed && name !== 'BMP';
    for (const e of eyesR) {
      const i = e.sd < 0 ? 0 : 1, cl = Math.min(1, Math.max(0, lids[i]));
      e.lidPivot.visible = cl > 0.02; e.lidPivot.scale.y = Math.max(0.001, cl);
      e.lidEdge.visible = cl > 0.02; e.lidEdge.position.y = e.top - (e.top - e.bottom) * cl;
      const b = brows[i];
      e.browG.position.y = 0.04 + 0.022 * b - 0.012 * cl; e.browG.rotation.z = e.sd * 0.18 * b;
    }
    bones.earR.rotation.z = -0.25 * ears; bones.earL.rotation.z = 0.25 * ears;
  };
  // IK a due ossa per un braccio: la mano (polso) va al punto 'target' (mondo); pole = verso del gomito
  const vS = new THREE.Vector3(), qP = new THREE.Quaternion();
  const reach = (side, target, pole) => {
    const S = side < 0 ? 'R' : 'L', up = bones[`arm${S}_up`], lo = bones[`arm${S}_lo`];
    root.updateMatrixWorld(true);
    const sc = root.getWorldScale(new THREE.Vector3()).x;
    const L1 = 0.23 * sc, L2 = 0.19 * sc;
    const Sh = up.getWorldPosition(vS).clone();
    const d0 = target.clone().sub(Sh); let d = d0.length();
    if (d > L1 + L2 - 0.002) { d0.multiplyScalar((L1 + L2 - 0.002) / d); d = L1 + L2 - 0.002; }
    d = Math.max(d, Math.abs(L1 - L2) + 0.01);
    const dir = d0.clone().normalize();
    const A = Math.acos(Math.min(1, Math.max(-1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))));
    const pp = pole.clone().sub(dir.clone().multiplyScalar(pole.dot(dir))); if (pp.lengthSq() < 1e-6) pp.set(0, -1, 0); pp.normalize();
    const u = dir.clone().multiplyScalar(Math.cos(A)).add(pp.multiplyScalar(Math.sin(A))).normalize();
    const E = Sh.clone().addScaledVector(u, L1);
    const f = Sh.clone().add(d0).sub(E).normalize();
    const rest = new THREE.Vector3(side, 0, 0);
    // asse "su" del braccio: tiene il palmo rivolto in avanti
    const Qu = new THREE.Quaternion().setFromUnitVectors(rest, u);
    up.parent.getWorldQuaternion(qP);
    up.quaternion.copy(qP.clone().invert().multiply(Qu));
    const Qf = new THREE.Quaternion().setFromUnitVectors(rest, f);
    lo.quaternion.copy(Qu.clone().invert().multiply(Qf));
  };
  return { root, sdf, surf, bones, pose, face, reach, triangles: pos.length / 9 };
}

// ---------------------------------------------------------------- forme della bocca (dalla tavola di lip sync)
// w = mezza larghezza, h = apertura, round = 0 rettangolo morbido .. 1 ovale, top = quanto salgono gli angoli del
// labbro superiore (sorriso), teethT/teethB = denti sopra/sotto, tongue = lingua (0..1), tongueUp = lingua in alto (L),
// tongueOut = lingua tra i denti (TH). Unità in metri sul muso del lupo.
export const MOUTH_SHAPES = {
  AEI:  { w: 0.075, h: 0.05,  round: 0.2, top: 0.012, teethT: 0.011, teethB: 0,     tongue: 0.6 },
  O:    { w: 0.04,  h: 0.055, round: 1,   top: 0.0,   teethT: 0.007, teethB: 0,     tongue: 0.5 },
  CDG:  { w: 0.075, h: 0.024, round: 0.1, top: 0.012, teethT: 0.009, teethB: 0.008, tongue: 0 },
  TH:   { w: 0.07,  h: 0.018, round: 0.2, top: 0.01,  teethT: 0.006, teethB: 0,     tongue: 0, tongueOut: true },
  L:    { w: 0.07,  h: 0.04,  round: 0.3, top: 0.01,  teethT: 0.009, teethB: 0,     tongue: 0, tongueUp: true },
  FV:   { w: 0.065, h: 0.014, round: 0.0, top: 0.008, teethT: 0.011, teethB: 0,     tongue: 0 },
  QW:   { w: 0.075, h: 0.045, round: 0.5, top: 0.006, teethT: 0.01,  teethB: 0.007, tongue: 0.6 },
  UW:   { w: 0.032, h: 0.04,  round: 1,   top: 0.0,   teethT: 0.006, teethB: 0,     tongue: 0.5 },
  CH:   { w: 0.07,  h: 0.028, round: 0.1, top: 0.01,  teethT: 0.014, teethB: 0.014, tongue: 0 },
  S:    { w: 0.06,  h: 0.018, round: 0.0, top: 0.008, teethT: 0.009, teethB: 0.009, tongue: 0 },
  R:    { w: 0.07,  h: 0.03,  round: 0.4, top: 0.012, teethT: 0.009, teethB: 0,     tongue: 0.5 },
  SHOUT:{ w: 0.085, h: 0.075, round: 0.45,top: 0.016, teethT: 0.012, teethB: 0.009, tongue: 0.7 },
};

function buildMouth(P, shapeMesh) {
  const g = new THREE.Group();
  const N = 24, up = [], lo = [];
  const topY = x => P.top * (x / P.w) ** 2 - 0.004;                         // labbro superiore (curva del sorriso)
  const ex = 2 + 6 * (1 - P.round);                                         // ovale -> rettangolo morbido
  const botY = x => topY(x) - P.h * Math.pow(Math.max(0, 1 - Math.abs(x / P.w) ** ex), 1 / ex) - 0.002;
  for (let i = 0; i <= N; i++) { const x = -P.w + 2 * P.w * i / N; up.push([x, topY(x)]); lo.push([x, botY(x)]); }
  const poly = [...lo, ...up.reverse()];
  const OL = 0.007;
  const grow = poly.map(([x, y]) => { const cy = topY(0) - P.h / 2; const k = 1 + OL / P.w; return [x * k, cy + (y - cy) * (1 + OL / (P.h / 2 + 0.003))]; });
  g.add(shapeMesh(grow, '#271D19', 0.0, 1));
  g.add(shapeMesh(poly, '#5c1f2e', 0.001, 1));
  const band = (h0, h1, fromTop) => {                                       // striscia di denti che segue il bordo
    const a = [], b = [];
    for (let i = 0; i <= N; i++) {
      const x = -P.w * 0.92 + 1.84 * P.w * i / N, yt = topY(x), yb = botY(x), d = yt - yb;
      if (fromTop) { a.push([x, yt - 0.0005]); b.push([x, yt - Math.min(h0, d * 0.6)]); }
      else { a.push([x, yb + Math.min(h0, d * 0.6)]); b.push([x, yb + 0.0005]); }
    }
    return [...a, ...b.reverse()];
  };
  if (P.tongue > 0) {
    const tw = P.w * 0.55 * Math.min(1, 0.6 + P.tongue * 0.5), th = P.h * 0.32 * P.tongue + 0.006;
    const cy = botY(0) + th * 0.6;
    const pts = ellipsePts(0, cy, tw, th, 18).filter(([x, y]) => y < topY(x) - P.teethT - 0.001 && y > botY(x) + 0.0008);
    if (pts.length > 4) g.add(shapeMesh(pts, '#e9707a', 0.002, 1));
  }
  if (P.tongueUp) g.add(shapeMesh(ellipsePts(0, topY(0) - P.teethT - 0.008, P.w * 0.35, 0.009, 14), '#e9707a', 0.0025, 1));
  if (P.teethT > 0) g.add(shapeMesh(band(P.teethT, 0, true), '#fff6ec', 0.003, 1));
  if (P.teethB > 0) g.add(shapeMesh(band(P.teethB, 0, false), '#fff6ec', 0.003, 1));
  if (P.tongueOut) g.add(shapeMesh(ellipsePts(0, topY(0) - P.teethT - 0.006, P.w * 0.45, 0.01, 14), '#e9707a', 0.004, 1));
  return g;
}

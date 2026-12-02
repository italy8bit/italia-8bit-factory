// MOKA IN SEZIONE (abilità Anatomy): la moka montata sul fornello tagliata a metà da un piano verticale rivolto a chi
// guarda. Si vedono le pareti interne della metà dietro, le pareti tagliate (sezione), l'acqua nella caldaia, il tubo
// dell'imbuto, il caffè nel filtro, il camino e il caffè che sale. Tre momenti: stage 0, 1, 2.
// Uso: node tools/anatomy/moka/cutaway.mjs -> output/moka_sezione_{0,1,2}.html
// Colori SOLO da world/palette.json.
import { writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
const HERE = dirname(fileURLToPath(import.meta.url));
const SK = join(HERE, "../../../.claude/skills/anatomy");
const k = await import(join(SK, "kit/iso-kit.mjs"));
const G = await import(join(SK, "kit/lathe.mjs"));
const OUT = join(HERE, "../../../output");
mkdirSync(OUT, { recursive: true });

const W = 270, H = 480, AZ = 40;
const ST = 22;                                   // piano della griglia del fornello
const UP = ST + 56;                              // base del raccoglitore (gonna filettata)
const ANIM = process.argv.includes('--anim');            // animazione: spazio sopra per le parti sollevate e il getto d'acqua
const P = k.fitProjection([[-62, -62, 0], [62, 62, 0], [-62, 62, 0], [62, -62, 0], [0, 0, UP + 80 + 30 + (ANIM ? 55 : 0)], [-75, 0, UP + 70], [75, 0, UP + 70]], W, H, { pad: 14, azimuth: AZ, elevation: 30 });
const at = (p) => k.iso(p, P);
const V = G.viewOf(P);
const [tvx, tvy] = k.towardViewer(P);
const VIEW = Math.atan2(tvy, tvx);
const E = [-Math.sin(VIEW), Math.cos(VIEW)];     // direzione orizzontale del piano di taglio
const onPlane = (t, z) => [t * E[0], t * E[1], z];
const C8 = Math.cos(Math.PI / 8);
const LH = [-Math.sin((AZ * Math.PI) / 180), Math.cos((AZ * Math.PI) / 180), 1.2];

const COL = {
  ink: "#120a0e", bg: "#202755",
  steel: ["#564a68", "#817788", "#aba1ac", "#d1c9cb", "#fff6ec"],
  inside: ["#4d2d34", "#564a68", "#564a68", "#817788"],
  cut: "#d1c9cb", cutHi: "#fff6ec",
  water: ["#1a556a", "#26797d", "#419c95", "#76c1ae"],
  coffee: ["#3e171e", "#4b2c0f", "#76504c", "#a17363"],
  grounds: ["#4b2c0f", "#76504c"],
  brass: ["#ac7220", "#dca024", "#f4d13c"],
  rubber: ["#6e201c", "#833d26"],
  bake: ["#120a0e", "#3e171e", "#4d2d34"],
  flame: ["#336ba3", "#4994c6", "#7bbbdc", "#b8deef"],
};
const path = (pts, fill, { stroke = COL.ink, sw = 0.9, extra = "" } = {}) =>
  `<path d="${k.pathOf(pts.map((p) => at(p)), true)}" style="fill:${fill};stroke:${stroke};stroke-width:${sw}px;stroke-linejoin:round" ${extra}/>`;
const line = (pts, stroke, sw = 0.9) => `<path d="${k.pathOf(pts.map((p) => at(p)))}" style="fill:none;stroke:${stroke};stroke-width:${sw}px;stroke-linecap:round"/>`;
const dot = (p, r, fill) => { const [x, y] = at(p); return `<circle cx="${x.toFixed(2)}" cy="${y.toFixed(2)}" r="${r}" style="fill:${fill}"/>`; };

// --- geometria: anelli a n lati con una faccia esattamente sul piano di taglio
const ringPts = (n, R, z) => Array.from({ length: n }, (_, i) => { const a = VIEW + Math.PI / n + (2 * Math.PI * i) / n; return [R * Math.cos(a), R * Math.sin(a), z]; });
const behind = (p) => p[0] * tvx + p[1] * tvy;   // <= 0: metà dietro (quella che resta)
function clipBack(poly) {                         // Sutherland-Hodgman contro il piano di taglio
  const out = [];
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const da = behind(a), db = behind(b);
    if (da <= 1e-9) out.push(a);
    if ((da < -1e-9 && db > 1e-9) || (da > 1e-9 && db < -1e-9)) { const t = da / (da - db); out.push(a.map((v, j) => v + (b[j] - v) * t)); }
  }
  return out;
}
const shade = (n, ramp) => { const l = G.dot3(G.unit3(n), G.unit3(LH)); return ramp[Math.max(0, Math.min(ramp.length - 1, Math.floor(((l + 1) / 2) * ramp.length)))]; };
// corpo a livelli: tiers [[z, R]] (R = raggio ai vertici), parete th. Restituisce pezzi da disegnare.
function body(n, tiers, th, z0 = 0) {
  const ap = (R) => R * Math.cos(Math.PI / n);
  const outer = tiers.map(([z, R]) => ringPts(n, R, z + z0));
  const inner = tiers.map(([z, R]) => ringPts(n, R - th / Math.cos(Math.PI / n), z + z0));
  const faces = (rings, sign, ramp) => {
    const list = [];
    for (let t = 0; t < rings.length - 1; t++) for (let i = 0; i < n; i++) {
      const j = (i + 1) % n, q = [rings[t][i], rings[t][j], rings[t + 1][j], rings[t + 1][i]];
      const nr = G.mul3(G.cross3(G.sub3(q[1], q[0]), G.sub3(q[3], q[0])), sign);
      if (G.dot3(nr, V) <= 1e-9) continue;
      const c = clipBack(q); if (c.length < 3) continue;
      const cen = c.reduce((s, p) => G.add3(s, p), [0, 0, 0]).map((v) => v / c.length);
      list.push({ d: G.dot3(cen, V), svg: path(c, shade(nr, ramp), { sw: 0.5, stroke: ramp[0] }) });
    }
    return list.sort((a, b) => a.d - b.d).map((f) => f.svg).join("");
  };
  const top = (() => {                             // corona in cima (metà dietro)
    const t = tiers.length - 1, o = outer[t], i2 = inner[t];
    return Array.from({ length: n }, (_, i) => { const j = (i + 1) % n; const c = clipBack([o[i], o[j], i2[j], i2[i]]); return c.length > 2 ? path(c, COL.steel[3], { sw: 0.5, stroke: COL.steel[1] }) : ""; }).join("");
  })();
  const sectionOf = (s) => {
    const pts = tiers.map(([z, R]) => onPlane(s * ap(R), z + z0));
    const inn = tiers.map(([z, R]) => onPlane(s * (ap(R) - th), z + z0)).reverse();
    return path([...pts, ...inn], COL.cut);
  };
  return {
    insideBack: faces(inner, -1, COL.inside),       // pareti interne della metà dietro (si vedono da dentro)
    outsideBack: faces(outer, 1, COL.steel),        // facce esterne della metà dietro che guardano verso di noi (coperchio)
    top, section: sectionOf(-1) + sectionOf(1),
    innerAp: (z) => { for (let t = 0; t < tiers.length - 1; t++) { const [za, Ra] = tiers[t], [zb, Rb] = tiers[t + 1]; if (z - z0 <= zb) return ap(Ra + ((Rb - Ra) * (z - z0 - za)) / (zb - za || 1)) - th; } return ap(tiers[tiers.length - 1][1]) - th; },
    innerR: (z) => { for (let t = 0; t < tiers.length - 1; t++) { const [za, Ra] = tiers[t], [zb, Rb] = tiers[t + 1]; if (z - z0 <= zb) return Ra + ((Rb - Ra) * (z - z0 - za)) / (zb - za || 1) - th / Math.cos(Math.PI / n); } return 0; },
  };
}
// liquido dentro un corpo: superficie (metà dietro) + sezione sul piano, da zA a zB
function liquid(bodies, zA, zB, ramp, n = 8) {
  const b = bodies.find((x) => true);
  const R = b.innerR(zB), surf = clipBack(ringPts(n, R, zB));
  const zs = []; for (let z = zA; z < zB; z += 2) zs.push(z); zs.push(zB);
  const left = zs.map((z) => onPlane(-b.innerAp(z), z)), right = zs.map((z) => onPlane(b.innerAp(z), z)).reverse();
  return path(surf, ramp[3], { sw: 0.6, stroke: ramp[2] }) + path([...left, ...right], ramp[1], { sw: 0.6, stroke: ramp[0] });
}
const rect = (t0, t1, z0, z1, fill, o) => path([onPlane(t0, z0), onPlane(t1, z0), onPlane(t1, z1), onPlane(t0, z1)], fill, o);

// ---------------- fornello (intero: non è tagliato)
function stove(st) {
  const S = (p, o) => k.solidSvg(p, o);
  const o = [];
  o.push(S(k.cylinder(0, 0, 58, 0, 5, P, 72, 1.2), { tone: "hi", className: "mk-enamel" }));
  o.push(S(k.cylinder(0, 0, 24, 5, 6, P, 48, 0.8), { tone: "hi", className: "mk-iron" }));
  o.push(S(k.cylinder(0, 0, 15, 11, 3, P, 40, 0.6), { tone: "hi", className: "mk-iron" }));
  const fl = [];
  for (let i = 0; i < 32; i++) {
    const a = (i / 32) * Math.PI * 2;
    if (Math.cos(a - VIEW) < -0.3) continue;
    if (st.flame < 0.05) break;
    const h = 9 + (7 + 5 * st.flame) * st.flame + 2.5 * Math.sin(i * 1.7 + (st.t || 0) * 23);
    fl.push(line([[24.5 * Math.cos(a), 24.5 * Math.sin(a), 9], [30 * Math.cos(a), 30 * Math.sin(a), h]], COL.flame[2 + (i % 2)], 1.6));
  }
  o.push(fl.join(""));
  const arms = [0, 1, 2, 3].map((i) => VIEW + Math.PI / 4 + (i * Math.PI) / 2).sort((a, b) => Math.cos(a - VIEW) - Math.cos(b - VIEW));
  for (const a of arms) {
    const ux = Math.cos(a), uy = Math.sin(a);
    const pts = [[30, -1.6], [54, -1.6], [54, 1.6], [30, 1.6]].map(([r, w]) => [r * ux - w * uy, r * uy + w * ux]);
    o.push(S(k.extrude(pts, 5, ST - 5, P), { tone: "hi", className: "mk-iron" }));
  }
  return o.join("");
}

// i tre momenti fissi di prima, come stati
const STAGES = [
  { boiler: 34, flame: 0.2, bubbles: 0, tubeFill: 0, wet: 0, col: 0, pool: 0, fountain: false },
  { boiler: 20, flame: 0.7, bubbles: 1, tubeFill: 1, wet: 1, col: 0.55, pool: 0, fountain: false },
  { boiler: 9, flame: 1, bubbles: 1, tubeFill: 1, wet: 1, col: 1, pool: 22, fountain: true },
];
// animazione di 5 s: riempimento, imbuto, chiusura, fiamma, l'acqua sale, il caffè esce
const sm = (a, b, t) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
export function stateAt(t) {
  return {
    t,
    pour: t > 0.05 && t < 1.2 ? 1 : 0,
    boiler: 34 * sm(0.15, 1.2, t) - 18 * sm(2.6, 3.6, t) - 7 * sm(4.0, 5.0, t),
    liftF: 35 * (1 - sm(1.3, 1.8, t)),
    liftU: 55 * (1 - sm(1.8, 2.3, t)),
    flame: sm(2.2, 2.6, t), bubbles: sm(2.5, 2.9, t),
    tubeFill: sm(2.7, 3.3, t), wet: sm(3.1, 3.5, t), col: sm(3.4, 4.1, t),
    fountain: t > 4.05, pool: 22 * sm(4.1, 5.0, t),
  };
}
// punti da etichettare (coordinate della figura)
export function anchorsAt(st) {
  const fz = ST + 48.5 + (st.liftF || 0), UPc = UP + (st.liftU || 0);
  return { water: at(onPlane(-14, ST + Math.max(3, st.boiler) * 0.5)), filter: at(onPlane(14, fz + 10)), steam: at(onPlane(18, ST + Math.max(3, st.boiler) + 10)),
           chimney: at(onPlane(0, UPc + 50)), flame: at([0, -24, 16]), valve: at(onPlane(42, ST + 34)) };
}

function figure(st) {
  if (typeof st === 'number') st = STAGES[st];
  const o = [stove(st)];
  const UPc = UP + (st.liftU || 0);
  // ======== CALDAIA (z mondo da ST)
  const boilerOct = body(8, [[0, 44], [3, 46], [52, 39.5], [56, 38.5]], 2.4, ST);
  const neck = body(48, [[56, 35], [68, 35]], 1.8, ST);
  o.push(boilerOct.insideBack, neck.insideBack, neck.top);
  const floor = ST + 2.4;
  const hW = ST + Math.max(0.01, st.boiler);       // livello dell'acqua nella caldaia
  if (st.boiler > 0.3) o.push(liquid([boilerOct], floor, hW, COL.water));
  if (st.pour > 0) {                                // getto d'acqua versato dall'alto, con schizzi sul pelo dell'acqua
    const top = ST + 76;                            // dal beccuccio di una brocca appoggiata sul bordo del collo
    o.push(path([onPlane(-52, top + 2), onPlane(-36, top - 1), onPlane(-31, top + 1), onPlane(-36, top + 5), onPlane(-52, top + 9)], COL.cut));
    o.push(rect(-33.5, -30.5, Math.max(floor, hW), top, COL.water[2], { sw: 0.5, stroke: COL.water[0] }));
    for (let z = hW + 6; z < top; z += 9) o.push(line([onPlane(-32.5, z), onPlane(-32.5, z + 4)], COL.water[3], 0.8));
    for (let i = 0; i < 6; i++) o.push(dot(onPlane(-32 + (i - 2.5) * 3, Math.max(floor, hW) + 1.5 + (i % 2) * 2), 0.8, COL.water[3]));
  }
  // vapore che spinge: bollicine nell'acqua e puntini nello spazio sopra (stadi 1-2)
  if (st.bubbles > 0) {
    for (let i = 0; i < Math.round(14 * st.bubbles); i++) { const t = -30 + ((i * 37) % 60), z = floor + 2 + ((i * 13) % Math.max(3, hW - floor - 3)); o.push(dot(onPlane(t, z), 0.8, COL.water[3])); }
    for (let i = 0; i < 18; i++) { const t = -30 + ((i * 23) % 60), z = hW + 3 + ((i * 7) % (ST + 64 - hW - 4)); o.push(dot(onPlane(t, z), 0.7, COL.steel[3])); }
  }
  // ======== IMBUTO: tubo (da 1 mm sopra il fondo) e cestello col caffè
  const fz = ST + 48.5 + (st.liftF || 0);          // fondo del cestello
  const tubeTop = fz - 3, tubeBot = floor + 1.2 + (st.liftF || 0);
  rectBack: {
    o.push(rect(-3.4, 3.4, tubeBot, tubeTop, COL.inside[0], { sw: 0.4 }));            // dentro il tubo (dietro)
    const base = Math.min(Math.max(hW, tubeBot), tubeTop), tubeW = base + (tubeTop - base) * (st.tubeFill || 0);   // acqua nel tubo
    if (tubeW > tubeBot + 0.3) o.push(rect(-3.4, 3.4, tubeBot, tubeW, COL.water[st.tubeFill > 0 ? 2 : 1], { sw: 0.4, stroke: COL.water[0] }));
    if (st.tubeFill > 0.3) for (let z = tubeBot + 6; z < tubeTop - 3; z += 7) o.push(line([onPlane(-1.6, z - 1.6), onPlane(0, z), onPlane(1.6, z - 1.6)], COL.water[3], 0.9));
    o.push(rect(-4.4, -3.4, tubeBot, tubeTop, COL.cut, { sw: 0.6 }), rect(3.4, 4.4, tubeBot, tubeTop, COL.cut, { sw: 0.6 }));
  }
  const prof = [[-4, 5], [0, 21], [3, 27.5], [7, 30], [18, 31]];                       // profilo esterno del cestello
  const lerpP = (s) => { for (let i = 0; i < prof.length - 1; i++) if (s <= prof[i + 1][0]) { const [a, ra] = prof[i], [b, rb] = prof[i + 1]; return ra + ((rb - ra) * (s - a)) / (b - a); } return 31; };
  const ss = []; for (let s = -4; s <= 18; s += 1) ss.push(s);
  // caffè nel cestello: superficie dietro + sezione
  const cTop = fz + 18;
  const wet = (st.wet || 0) > 0.5;
  o.push(path(clipBack(ringPts(48, 30, cTop)), wet ? COL.coffee[1] : COL.grounds[1], { sw: 0.6, stroke: COL.coffee[0] }));
  o.push(path([...ss.map((s) => onPlane(-(lerpP(s) - 1), fz + s)), ...ss.slice().reverse().map((s) => onPlane(lerpP(s) - 1, fz + s))], wet ? COL.coffee[0] : COL.grounds[0], { sw: 0.5 }));
  for (let i = 0; i < 40; i++) { const s = -2 + ((i * 7) % 19), t = -26 + ((i * 29) % 52); if (Math.abs(t) < lerpP(s) - 3) o.push(dot(onPlane(t, fz + s), 0.55, wet ? COL.coffee[2] : COL.coffee[3])); }
  if (wet) for (let i = 0; i < 6; i++) o.push(line([onPlane(-15 + i * 6, fz + 3), onPlane(-15 + i * 6, fz + 14)], COL.water[2], 0.5));
  for (const sg of [-1, 1]) o.push(path([...ss.map((s) => onPlane(sg * lerpP(s), fz + s)), ...ss.slice().reverse().map((s) => onPlane(sg * (lerpP(s) - 1), fz + s))], COL.cut, { sw: 0.6 }));
  o.push(rect(-36, -30.5, fz + 18, fz + 19.5, COL.cut, { sw: 0.6 }), rect(30.5, 36, fz + 18, fz + 19.5, COL.cut, { sw: 0.6 }));
  // pareti tagliate della caldaia e valvola di sicurezza (sul lato +E)
  o.push(boilerOct.section, neck.section, rect(-boilerOct.innerAp(ST + 1), boilerOct.innerAp(ST + 1), ST, floor, COL.cut));
  const vA = ST + 34, va = boilerOct.innerAp(vA) + 2.4;
  o.push(rect(va, va + 2.5, vA - 6, vA + 6, COL.brass[1]), rect(va + 2.5, va + 6, vA - 4.5, vA + 4.5, COL.brass[2]), rect(va + 6, va + 8, vA - 2, vA + 2, COL.brass[1]));
  o.push(rect(va - 2.4, va + 8, vA - 0.8, vA + 0.8, COL.brass[0], { sw: 0.4 }));
  // ======== GUARNIZIONE E PIASTRINA FILTRO (z ST+68)
  const gz = ST + 68 + (st.liftU || 0);
  o.push(rect(-36, -29, gz, gz + 3.4, COL.rubber[0]), rect(29, 36, gz, gz + 3.4, COL.rubber[0]));
  o.push(rect(-29, 29, gz + 2.4, gz + 3.2, COL.cut, { sw: 0.5 }));
  for (let t = -26; t <= 26; t += 3.2) o.push(line([onPlane(t, gz + 2.4), onPlane(t, gz + 3.2)], COL.steel[0], 0.6));
  // ======== RACCOGLITORE (base UP)
  const skirt = body(48, [[0, 37], [16, 37]], 2, UPc);
  const oct = body(8, [[16, 38], [18, 40.5], [76, 45], [80, 46]], 2.4, UPc);
  o.push(oct.insideBack, oct.top);
  const fl = UPc + 18;                              // fondo del raccoglitore
  const hC = fl + 2 + (st.pool || 0);              // caffè raccolto
  if ((st.pool || 0) > 0.5) o.push(liquid([oct], fl + 2, hC, COL.coffee));
  // camino con il caffè che sale
  const chTop = UPc + 62;
  o.push(rect(-3.6, 3.6, fl, chTop, COL.inside[0], { sw: 0.4 }));
  const colTop = gz + 4 + (chTop - gz - 4) * (st.col || 0);
  if ((st.col || 0) > 0) {
    o.push(rect(-3.6, 3.6, gz + 3.2, colTop, COL.coffee[2], { sw: 0.4, stroke: COL.coffee[0] }));
    o.push(rect(-29, 29, gz + 3.2, fl, COL.coffee[1], { sw: 0.4, stroke: COL.coffee[0] }));
    for (let z = gz + 8; z < colTop - 3; z += 7) o.push(line([onPlane(-1.6, z - 1.6), onPlane(0, z), onPlane(1.6, z - 1.6)], COL.coffee[3], 0.9));
  }
  if (st.fountain) {                                // fontana: il caffè esce dal camino e ricade
    for (const sg of [-1, 1]) for (let i = 0; i < 6; i++) {
      const u = i / 5, t = sg * (3 + 12 * u), z = chTop + 5 * Math.sin(Math.PI * Math.min(1, u * 0.9 + 0.1)) - 18 * u * u;
      o.push(dot(onPlane(t, z), 1.1 - u * 0.3, COL.coffee[2 + (i % 2)]));
    }
    o.push(dot(onPlane(0, chTop + 3), 1.3, COL.coffee[3]));
  }
  o.push(rect(-4.8, -3.6, fl, chTop, COL.cut, { sw: 0.6 }), rect(3.6, 4.8, fl, chTop, COL.cut, { sw: 0.6 }));
  o.push(rect(-oct.innerAp(fl), -4.8, fl, fl + 2, COL.cut), rect(4.8, oct.innerAp(fl), fl, fl + 2, COL.cut));
  o.push(skirt.section, oct.section);
  // beccuccio (sezione, lato -E) e manico (lato +E, intero)
  o.push(path([onPlane(-42, UPc + 73), onPlane(-56, UPc + 80), onPlane(-42, UPc + 80)], COL.cut));
  const ex = E[0], ey = E[1];
  const strap = [[44, -4], [54, -4], [54, 4], [44, 4]].map(([r, w]) => [r * ex - w * ey, r * ey + w * ex]);
  o.push(k.solidSvg(k.extrude(strap, UPc + 64, 8, P), { tone: "hi", className: "mk-steel" }));
  const a = [54 * ex, 54 * ey, UPc + 74], b = [66 * ex, 66 * ey, UPc + 14], ax = G.unit3(G.sub3(b, a));
  const F = G.frameOf(a, ax, G.unit3(G.cross3([0, 0, 1], ax)), G.cross3(ax, G.unit3(G.cross3([0, 0, 1], ax))));
  o.push(k.solidSvg(G.prismOf(F, G.stadium(5.5, 5.5, 4.5, 20), -2, G.len3(G.sub3(b, a)), P), { tone: "hi", className: "mk-bakelite" }));
  // ======== COPERCHIO (metà dietro + sezione) e pomello intero
  const lz = UPc + 80;
  const lid = body(8, [[0, 46], [2, 46], [9, 39], [10, 38]], 1.6, lz);
  o.push(lid.outsideBack, lid.section);
  o.push(k.solidSvg(k.cylinder(0, 0, 8, lz + 10, 5, P, 32, 0.5), { tone: "hi", className: "mk-bakelite" }));
  o.push(k.solidSvg(G.sphereOf([0, 0, lz + 17], 7.2, P), { tone: "hi", className: "mk-bakelite" }));
  return k.figureSvg({ width: W, height: H, label: "A moka cut in half on a gas stove.", body: o });
}

const css = `
body{margin:0;background:${COL.bg}}
.iso{--anatomy-paper:${COL.bg};--anatomy-halo-opacity:0;--anatomy-weight:.9px;--anatomy-hi:${COL.ink};--anatomy-lit:${COL.ink}}
.mk-steel{--anatomy-paper:#817788;--anatomy-shade-0:#564a68;--anatomy-shade-1:#817788;--anatomy-shade-2:#817788;--anatomy-shade-3:#aba1ac;--anatomy-top:#d1c9cb;--anatomy-mid:#564a68;--anatomy-lo:#564a68;--anatomy-faint:#817788}
.mk-iron{--anatomy-paper:#202755;--anatomy-shade-0:#120a0e;--anatomy-shade-1:#202755;--anatomy-shade-2:#564a68;--anatomy-shade-3:#817788;--anatomy-top:#aba1ac;--anatomy-mid:#120a0e;--anatomy-lo:#120a0e;--anatomy-faint:#202755}
.mk-enamel{--anatomy-paper:#4d2d34;--anatomy-shade-0:#120a0e;--anatomy-shade-1:#4d2d34;--anatomy-shade-2:#564a68;--anatomy-shade-3:#564a68;--anatomy-top:#4d2d34;--anatomy-mid:#120a0e;--anatomy-lo:#120a0e;--anatomy-faint:#564a68}
.mk-bakelite{--anatomy-paper:#120a0e;--anatomy-shade-0:#120a0e;--anatomy-shade-1:#120a0e;--anatomy-shade-2:#3e171e;--anatomy-shade-3:#4d2d34;--anatomy-top:#564a68;--anatomy-mid:#3e171e;--anatomy-lo:#3e171e;--anatomy-faint:#3e171e}
`;
const page = (svg, scale = 3) => `<!doctype html><html><head><meta charset="utf-8"><style>${k.ISO_CSS}${css}</style></head><body class="iso"><div class="iso-stage" style="width:${W * scale}px">${svg}</div></body></html>`;
if (ANIM) {
  // fotogrammi dell'animazione (30 fps, 5 s): PNG + punti da etichettare, con il Chromium di Playwright
  const { createRequire } = await import('node:module');
  const { chromium } = createRequire(import.meta.url)('playwright');
  const dir = join(OUT, 'tmp', 'moka_anim'); mkdirSync(dir, { recursive: true });
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: W * 3, height: H * 3 } });
  const meta = [];
  for (let f = 0; f < 150; f++) {
    const st = stateAt(f / 30);
    await pg.setContent(page(figure(st)));
    await (await pg.$('.iso-stage svg')).screenshot({ path: join(dir, `f${String(f).padStart(3, '0')}.png`) });
    meta.push({ t: f / 30, anchors: anchorsAt(st), state: st });
  }
  await b.close();
  writeFileSync(join(dir, 'meta.json'), JSON.stringify({ W, H, frames: meta }));
  console.log('wrote', dir);
} else {
for (const stage of [0, 1, 2]) {
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>${k.ISO_CSS}${css}</style></head><body class="iso"><div class="iso-stage" style="width:${W * 3}px">${figure(stage)}</div></body></html>`;
  writeFileSync(join(OUT, `moka_sezione_${stage}.html`), html);
}
console.log("wrote output/moka_sezione_{0,1,2}.html");
}

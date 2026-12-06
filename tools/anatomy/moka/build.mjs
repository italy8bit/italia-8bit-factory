// MOKA ESPLOSA (abilità Anatomy, .claude/skills/anatomy): figura isometrica dettagliata della moka sul fornello,
// che si smonta nei suoi pezzi: caldaia con valvola, imbuto-filtro con il caffè, guarnizione e piastrina,
// raccoglitore con camino, beccuccio e manico, coperchio. Colori dalla tavolozza 8BIT ITALY (world/ramps.json).
// Uso: node tools/anatomy/moka/build.mjs [--apart] -> output/moka_anatomy.html
import { writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
const HERE = dirname(fileURLToPath(import.meta.url));
const SK = join(HERE, "../../../.claude/skills/anatomy");
const k = await import(join(SK, "kit/iso-kit.mjs"));
const G = await import(join(SK, "kit/lathe.mjs"));
const { kitScript } = await import(join(SK, "scripts/inline-kit.mjs"));
const OUT = join(HERE, "../../../output");
mkdirSync(OUT, { recursive: true });

const W = 360, H = 640;
const AZ = 40;
// quote (mm): moka da 3 tazze sul fornello
const STOVE_TOP = 22;
const ASM = { boiler: STOVE_TOP, funnel: STOVE_TOP + 68 - 19.5, gasket: STOVE_TOP + 68, upper: STOVE_TOP + 56, lid: STOVE_TOP + 56 + 80 };
const LIFT = { boiler: 0, funnel: 86, gasket: 128, upper: 180, lid: 220 };
const APART = process.argv.includes("--apart");

const P = k.fitProjection(
  [[-60, -60, 0], [60, 60, 0], [-60, 60, 0], [60, -60, 0], [0, 0, ASM.lid + LIFT.lid + 26], [70, 0, ASM.lid + LIFT.lid], [-70, 0, ASM.upper + LIFT.upper + 60]],
  W, H, { pad: 22, azimuth: AZ, elevation: 30 });
const at = (p) => k.iso(p, P);
const S = (paths, o = {}) => k.solidSvg(paths, o);
const L = (d, o) => k.lineSvg(d, o);
const D = (pts, o) => k.dotsSvg(pts, o);
const V = G.viewOf(P);
const [tvx, tvy] = k.towardViewer(P);
const VIEW = Math.atan2(tvy, tvx);                       // angolo del piano verso chi guarda
const SPOUT = VIEW - Math.PI / 2 - 0.25, HANDLE = SPOUT + Math.PI;

// --- solido ottagonale a più livelli (tronco di piramide): tiers [[z, R], ...], 8 facce, una faccia verso chi guarda
function octa(tiers, P, { rot = VIEW + Math.PI / 8, n = 8 } = {}) {
  const ring = (z, R) => Array.from({ length: n }, (_, i) => { const a = rot + (i / n) * Math.PI * 2; return [R * Math.cos(a), R * Math.sin(a), z]; });
  const rings = tiers.map(([z, R]) => ring(z, R));
  const scr = rings.map((r) => r.map((p) => at(p)));
  const buckets = [[], [], [], []], crease = [];
  const lightH = [-Math.sin((AZ * Math.PI) / 180), Math.cos((AZ * Math.PI) / 180)];
  const vis = rings.slice(0, -1).map((r, t) => r.map((a, i) => {
    const b = r[(i + 1) % n], c = rings[t + 1][(i + 1) % n];
    const nrm = G.cross3(G.sub3(b, a), G.sub3(c, a));
    return { nrm, f: G.dot3(nrm, V) > 1e-9 };
  }));
  rings.slice(0, -1).forEach((r, t) => {
    for (let i = 0; i < n; i++) {
      const { nrm, f } = vis[t][i]; if (!f) continue;
      const j = (i + 1) % n;
      const h = Math.hypot(nrm[0], nrm[1]) || 1;
      const lit = ((nrm[0] / h) * lightH[0] + (nrm[1] / h) * lightH[1] + 1) / 2;
      const sh = Math.min(3, Math.max(0, Math.floor(lit * 4)));
      buckets[sh].push(k.pathOf([scr[t][i], scr[t][j], scr[t + 1][j], scr[t + 1][i]], true));
      crease.push(k.pathOf([scr[t][i], scr[t + 1][i]]), k.pathOf([scr[t][j], scr[t + 1][j]]));
      if (t > 0) crease.push(k.pathOf([scr[t][i], scr[t][j]]));
    }
  });
  const top = scr[scr.length - 1];
  const all = scr.flat();
  return {
    fill: k.pathOf(G.hullOf(all), true), outline: k.pathOf(G.hullOf(all), true),
    crease: crease.join(""), top: k.pathOf(top, true), shades: buckets.map((b) => b.join("")),
    ring: (t) => rings[t], topPts: top,
  };
}
const shift = (pts, dz) => pts.map(([x, y, z]) => [x, y, z + dz]);
const Fz = (z) => G.frameOf([0, 0, z], [0, 0, 1], [1, 0, 0], [0, 1, 0]);
const polar = (a, r, z) => [r * Math.cos(a), r * Math.sin(a), z];

// ---------------- fornello (sotto, non si muove)
function stove() {
  const o = [`<path class="iso-halo" d="${k.haloOf({ x: -62, y: -62, w: 124, d: 124, r: 60 }, 0, 4, P)}"/>`];
  o.push(S(k.cylinder(0, 0, 58, 0, 5, P, 72, 1.2), { tone: "hi", className: "mk-enamel" }));
  o.push(S(k.cylinder(0, 0, 50, 5, 0.01, P, 72), { tone: "lo", flat: true, className: "mk-iron" }));
  o.push(L(k.ring(0, 0, 52, 5, P, 72), { tone: "lo" }));
  o.push(S(k.cylinder(0, 0, 24, 5, 6, P, 48, 0.8), { tone: "hi", className: "mk-iron" }));
  o.push(L(k.knurl(0, 0, 24, 6.5, 10, 40, P, 0.6), { tone: "lo" }));
  o.push(S(k.cylinder(0, 0, 15, 11, 3, P, 40, 0.6), { tone: "hi", className: "mk-iron" }));
  // fiamma: lingue blu tutto attorno alla corona (davanti si vedono)
  const fl = [];
  for (let i = 0; i < 28; i++) {
    const a = (i / 28) * Math.PI * 2, c = Math.cos(a - VIEW);
    if (c < -0.2) continue;
    const b = polar(a, 24.5, 9), t = polar(a, 31, 19 + 2.5 * Math.sin(i * 1.7));
    fl.push(k.pathOf([at(b), at(t)]));
  }
  o.push(L(fl.join(""), { tone: "blue", className: "mk-flame" }));
  // griglia a 4 bracci (sostiene la moka a z = STOVE_TOP)
  const arms = [0, 1, 2, 3].map((i) => VIEW + Math.PI / 4 + (i * Math.PI) / 2).sort((a, b) => Math.cos(a - VIEW) - Math.cos(b - VIEW));
  for (const a of arms) {
    const ux = Math.cos(a), uy = Math.sin(a);
    const ringPts = [[30, -1.6], [54, -1.6], [54, 1.6], [30, 1.6]].map(([r, w]) => [r * ux - w * uy, r * uy + w * ux]);
    o.push(S(k.extrude(ringPts, 5, STOVE_TOP - 5, P), { tone: "hi", className: "mk-iron" }));
  }
  o.push(D([0, 1, 2, 3, 4, 5].map((i) => at(polar(VIEW + 0.4 + i * 1.05, 55, 5))), { size: 0.55, tone: "mid" }));
  return o.join("");
}

// ---------------- caldaia (local z 0 = base)
function boiler() {
  const o = [];
  const body = octa([[0, 44], [3, 46], [52, 39], [56, 37]], P);
  o.push(S(body, { tone: "hi", crease: "lo", className: "mk-steel" }));
  // collo filettato e acqua dentro (si vede da sopra quando è smontata)
  o.push(S(k.cylinder(0, 0, 35, 56, 12, P, 64, 0.6), { tone: "hi", className: "mk-steel" }));
  o.push(L([58.5, 61, 63.5, 66].map((z) => k.sideArc(0, 0, 35, z, P, 48)).join(""), { tone: "lo" }));
  o.push(S(k.cylinder(0, 0, 32, 67.6, 0.4, P, 64), { tone: "hi", flat: true, className: "mk-water" }));
  o.push(L(k.ring(0, 0, 32, 68, P, 64), { tone: "lo" }));
  // valvola di sicurezza in ottone su una faccia
  const va = VIEW - Math.PI / 4 + Math.PI / 8 - Math.PI / 8;
  const vn = [Math.cos(va), Math.sin(va), 0];
  const R = 39 + (46 - 39) * (1 - 34 / 52) * 0.92;
  const F = G.frameAlong(polar(va, R * Math.cos(Math.PI / 8), 34), vn);
  o.push(S(G.disc(0, 2, 6.2, F, P), { tone: "hi", className: "mk-brass" }));
  o.push(S(G.prismOf(F, Array.from({ length: 6 }, (_, i) => [4.6 * Math.cos(i * Math.PI / 3), 4.6 * Math.sin(i * Math.PI / 3)]), 2, 5.5, P), { tone: "hi", className: "mk-brass" }));
  o.push(S(G.disc(5.5, 7.5, 2.2, F, P), { tone: "hi", className: "mk-brass", lit: true }));
  // linea della massima acqua (incisa all'interno: la valvola è appena sopra)
  return o.join("");
}

// ---------------- imbuto-filtro (local z 0 = fondo del cestello)
function funnel() {
  const o = [];
  const F = Fz(0);
  o.push(S(G.disc(-48, -3, 4.2, F, P), { tone: "hi", className: "mk-steel" }));
  o.push(S(G.solidOf([[-4, 5], [0, 22, 1], [3, 28.5, 1], [7, 30.5], [18, 31.5]], F, P, { fill: "surface" }), { tone: "hi", className: "mk-steel" }));
  o.push(S(G.disc(18, 19.5, 36, F, P), { tone: "hi", className: "mk-steel" }));
  o.push(L(G.arcOf(F, -40, 4.2, P) + G.arcOf(F, -30, 4.2, P), { tone: "lo" }));
  // caffè macinato nel cestello, livellato (mai pressato)
  o.push(S(k.cylinder(0, 0, 30, 19.5, 0.3, P, 64), { tone: "hi", flat: true, className: "mk-coffee" }));
  const g = [];
  for (let x = -27; x <= 27; x += 3.4) for (let y = -27; y <= 27; y += 3.4) {
    const jx = x + 1.3 * Math.sin(y * 3.1), jy = y + 1.3 * Math.cos(x * 2.3);
    if (jx * jx + jy * jy < 27 * 27) g.push(at([jx, jy, 19.8]));
  }
  o.push(D(g, { size: 0.5, tone: "mid", className: "mk-grain" }));
  o.push(L(k.ring(0, 0, 33.5, 19.5, P, 64), { tone: "lo" }));
  return o.join("");
}

// ---------------- guarnizione e piastrina filtro (local z 0)
function gasket() {
  const o = [];
  o.push(S(k.cylinder(0, 0, 36, 0, 3.4, P, 64, 0.5), { tone: "hi", className: "mk-rubber" }));
  o.push(S(k.cylinder(0, 0, 29, 3.4, 0.8, P, 64, 0.4), { tone: "hi", className: "mk-steel" }));
  const h = [];
  for (let x = -24; x <= 24; x += 3.2) for (let y = -24; y <= 24; y += 3.2) if (x * x + y * y < 24 * 24) h.push(at([x, y, 4.2]));
  o.push(D(h, { size: 0.45, tone: "hi", className: "mk-holes" }));
  o.push(L(k.ring(0, 0, 26, 4.2, P, 64), { tone: "lo" }));
  return o.join("");
}

// ---------------- raccoglitore (local z 0 = bordo della gonna filettata)
function upper(open) {
  const o = [];
  // manico: dietro o davanti a seconda del lato (qui a destra-dietro: si disegna prima del corpo se è dietro)
  const handle = () => {
    const ux = Math.cos(HANDLE), uy = Math.sin(HANDLE);
    const out = [];
    const strap = [[40, -4], [54, -4], [54, 4], [40, 4]].map(([r, w]) => [r * ux - w * uy, r * uy + w * ux]);
    out.push(S(k.extrude(strap, 64, 8, P), { tone: "hi", className: "mk-steel" }));
    out.push(D([at(polar(HANDLE, 50, 72))], { size: 0.5, tone: "hi" }));
    const a = [54 * ux, 54 * uy, 74], b = [66 * ux, 66 * uy, 14];
    const ax = G.unit3(G.sub3(b, a));
    const F = G.frameOf(a, ax, G.unit3(G.cross3([0, 0, 1], ax)), G.cross3(ax, G.unit3(G.cross3([0, 0, 1], ax))));
    out.push(S(G.prismOf(F, G.stadium(5.5, 5.5, 4.5, 20), -2, G.len3(G.sub3(b, a)), P), { tone: "hi", className: "mk-bakelite" }));
    const r = [];
    for (let s = 10; s < G.len3(G.sub3(b, a)) - 6; s += 7) r.push(k.pathOf([at(G.add3(G.pointOf(F, s, 0, 0), G.mul3(F.u, 5.4))), at(G.add3(G.pointOf(F, s, 0, 0), G.add3(G.mul3(F.u, 5.4), G.mul3(F.v, 4.4))))]));
    out.push(L(r.join(""), { tone: "lo" }));
    return out.join("");
  };
  const behind = Math.cos(HANDLE - VIEW) < 0;
  if (behind) o.push(handle());
  o.push(S(k.cylinder(0, 0, 37, 0, 13, P, 64, 0.5), { tone: "hi", className: "mk-steel" }));
  o.push(L([3, 5.5, 8, 10.5].map((z) => k.sideArc(0, 0, 37, z, P, 48)).join(""), { tone: "lo" }));
  const body = octa([[13, 37], [15, 39], [76, 45], [80, 46]], P);
  o.push(S(body, { tone: "hi", crease: "lo", className: "mk-steel" }));
  if (open) {
    // bocca aperta: dentro scuro, il camino centrale da cui sale il caffè
    const id = `mk-open-${Math.random().toString(36).slice(2, 7)}`;
    const inner = octa([[79, 42.5], [80, 43]], P);
    o.push(`<path class="mk-inside" d="${inner.top}"/>`);
    o.push(`<clipPath id="${id}"><path d="${inner.top}"/></clipPath><g clip-path="url(#${id})">`);
    o.push(S(k.cylinder(0, 0, 5.2, 20, 42, P, 28), { tone: "hi", className: "mk-steel" }));
    o.push(S(k.cylinder(0, 0, 3.4, 61.8, 0.2, P, 20), { tone: "hi", flat: true, className: "mk-coffee" }));
    o.push(`</g>`);
  }
  // beccuccio a V sul bordo
  const sx = Math.cos(SPOUT), sy = Math.sin(SPOUT);
  const lip = [[42, -9], [57, 0], [42, 9]].map(([r, w]) => [r * sx - w * sy, r * sy + w * sx]);
  o.push(S(k.extrude(lip, 73, 7, P), { tone: "hi", className: "mk-steel" }));
  if (!behind) o.push(handle());
  return o.join("");
}

// ---------------- coperchio (local z 0)
function lid() {
  const o = [];
  o.push(S(octa([[0, 46], [2, 46], [9, 39], [10, 38]], P), { tone: "hi", crease: "lo", className: "mk-steel" }));
  o.push(S(k.cylinder(0, 0, 8, 10, 5, P, 32, 0.5), { tone: "hi", className: "mk-bakelite" }));
  o.push(S(G.sphereOf([0, 0, 17], 7.2, P), { tone: "hi", className: "mk-bakelite" }));
  const hx = Math.cos(HANDLE), hy = Math.sin(HANDLE);
  o.push(S(k.cylinder(46 * hx, 46 * hy, 3, -1, 4, P, 16), { tone: "hi", className: "mk-steel" }));
  return o.join("");
}

const part = (name, html) => `<g data-part="${name}" transform="${k.translateAlong(P, [0, 0, ASM[name] + (APART ? LIFT[name] : 0)])}">${html}</g>`;
const svg = k.figureSvg({
  width: W, height: H,
  label: "A three-cup moka on a gas stove, taken apart: boiler with safety valve, funnel filter with ground coffee, gasket and filter plate, upper chamber with central chimney, spout and handle, and the lid.",
  body: [
    stove(),
    part("boiler", boiler()),
    `<g data-part="funnel" data-inside>${part("funnel", funnel()).slice(0)}</g>`,
    `<g data-part="gasket" data-inside>${part("gasket", gasket())}</g>`,
    part("upper", `<g data-open>${upper(true)}</g><g data-closed>${upper(false)}</g>`),
    part("lid", lid()),
  ],
});

const PAL = {                                            // solo colori di world/palette.json (64 colori fissi)
  steel: ["#564a68", "#817788", "#817788", "#aba1ac", "#d1c9cb", "#fff6ec"],
  iron: ["#120a0e", "#202755", "#564a68", "#817788", "#aba1ac", "#d1c9cb"],
  enamel: ["#120a0e", "#4d2d34", "#564a68", "#564a68", "#4d2d34", "#817788"],
  brass: ["#7d580e", "#ac7220", "#ac7220", "#dca024", "#f4d13c", "#fceb7d"],
  rubber: ["#3e171e", "#6e201c", "#6e201c", "#833d26", "#ae5835", "#833d26"],
  bakelite: ["#120a0e", "#120a0e", "#3e171e", "#4d2d34", "#564a68", "#4d2d34"],
  coffee: ["#120a0e", "#3e171e", "#4b2c0f", "#4b2c0f", "#76504c", "#4b2c0f"],
  water: ["#123953", "#1a556a", "#26797d", "#336ba3", "#4994c6", "#336ba3"],
};
const css = Object.entries(PAL).map(([n, c]) => `.mk-${n}{--anatomy-paper:${c[1]};--anatomy-face:${c[2]};--anatomy-shade-0:${c[0]};--anatomy-shade-1:${c[1]};--anatomy-shade-2:${c[2]};--anatomy-shade-3:${c[3]};--anatomy-top:${c[4]};--anatomy-lit-top:${c[5]};--anatomy-lit-shade:${c[3]};--anatomy-hi:#120a0e;--anatomy-lit:#120a0e;--anatomy-mid:${c[0]};--anatomy-lo:${c[0]};--anatomy-faint:${c[1]}}`).join("\n") + `
.iso{--anatomy-page:#202755;--anatomy-card:#202755;--anatomy-paper:#202755;--anatomy-halo:#120a0e;--anatomy-halo-opacity:0;--anatomy-hi:#120a0e;--anatomy-lo:#3a3440;--anatomy-blue:#48a0c8;--anatomy-dot:#eceaee;--anatomy-weight:1.1px}
.mk-flame{stroke:#7bbbdc;stroke-width:2.2px}
.mk-grain circle{fill:#a17363;opacity:.9}
.mk-holes circle{fill:#564a68;opacity:.9}
.mk-inside{fill:#120a0e;stroke:#271d19;stroke-width:1.1px}
[data-inside]{transition:opacity .25s}`;

const live = `
const P = ${JSON.stringify(P)}, ASM = ${JSON.stringify(ASM)}, LIFT = ${JSON.stringify(LIFT)};
const stage = document.querySelector(".iso-stage"), svg = stage.querySelector("svg");
const names = ["boiler", "funnel", "gasket", "upper", "lid"];
const groups = Object.fromEntries(names.map((n) => [n, svg.querySelector('g[data-part="' + n + '"]' + (n === "funnel" || n === "gasket" ? ' > g' : ''))]));
const inside = [...svg.querySelectorAll("[data-inside]")];
const openG = svg.querySelector("[data-open]"), closedG = svg.querySelector("[data-closed]");
const readout = document.querySelector("[data-readout]");
const still = matchMedia("(prefers-reduced-motion: reduce)");
const st = Object.fromEntries(names.map((n) => [n, { x: ${APART ? 1 : 0}, v: 0 }]));
let goal = ${APART ? 1 : 0}, last = 0, frame = 0, touring = !still.matches, clock = 0, idle = 0;
function draw() {
  for (const n of names) groups[n].setAttribute("transform", translateAlong(P, [0, 0, ASM[n] + LIFT[n] * st[n].x]));
  const a = st.funnel.x;
  inside.forEach((g) => (g.style.opacity = a > 0.35 ? "1" : "0"));
  const open = st.lid.x - st.upper.x > 0.05 || st.lid.x > 0.3;
  openG.style.display = open ? "" : "none"; closedG.style.display = open ? "none" : "";
  const t = goal ? "apart · 5 parts · boiler, funnel, gasket, chamber, lid" : "assembled · 3 cups · about 1.5 bar on the flame";
  if (readout.textContent !== t) readout.textContent = t;
}
function tick(now) {
  const dt = last ? Math.min((now - last) / 1000, 1 / 30) : 1 / 60; last = now;
  if (touring) { clock += dt; goal = Math.floor(clock / 3.2) % 2 ? 0 : 1; }
  let busy = false;
  names.forEach((n, i) => {
    const s = st[n], want = goal, delay = (goal ? i : names.length - 1 - i) * 0.07;
    s.d = (s.d ?? 0) + dt; if (s.g !== want) { s.g = want; s.d = 0; }
    if (s.d < delay && !still.matches) { busy = true; return; }
    if (still.matches) { s.x = want; s.v = 0; return; }
    for (let j = 0; j < 4; j++) { s.v += ((want - s.x) * 140 - s.v * 19) * dt / 4; s.x += s.v * dt / 4; }
    if (Math.abs(want - s.x) > 0.001 || Math.abs(s.v) > 0.001) busy = true; else { s.x = want; s.v = 0; }
  });
  draw();
  frame = touring || busy ? requestAnimationFrame(tick) : 0;
}
const run = () => { if (!frame) { last = 0; frame = requestAnimationFrame(tick); } };
const steer = (g) => { touring = false; goal = g; clearTimeout(idle); idle = setTimeout(() => { touring = !still.matches; clock = 0; run(); }, 4000); run(); };
stage.addEventListener("pointerenter", () => steer(1));
stage.addEventListener("pointerleave", () => steer(0));
stage.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); steer(goal ? 0 : 1); } });
if (new URLSearchParams(location.search).has("still")) touring = false;
draw(); if (touring) run();
`;

const body = k.plateHtml({
  fig: "Fig 1", title: "Moka, 3 cups",
  hint: "Hover to take it apart",
  readout: APART ? "apart · 5 parts" : "assembled · 3 cups",
  keys: [{ mark: "lit", label: "Safety valve: opens if the steam pressure gets too high" }, { mark: "raised", label: "Funnel filter: ground coffee, levelled, never pressed" }],
  caption: "Water in the boiler heats up; the steam above it pushes the water up through the funnel and the coffee, through the filter plate, and out of the chimney into the upper chamber.",
  body: `<div class="iso-stage" tabindex="0" role="button" aria-label="Moka: press Enter to take it apart">${svg}</div>`,
});
const name = APART ? "moka_anatomy_apart.html" : "moka_anatomy.html";
writeFileSync(join(OUT, name), k.pageHtml({ title: "Moka", theme: "dark", body: `<style>${css}</style>` + body, script: kitScript() + live, width: 420 }));
console.log("wrote output/" + name);

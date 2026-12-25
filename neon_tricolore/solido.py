"""Neon Tricolore "solido" (PROVA): stessa palette, niente pixel art. Solidi, materiali, luci e ombre vere.
Uso: python3 -m neon_tricolore.solido [materia|elementi] [--bozza]"""
import hashlib, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from .font import riga
from .motore import QUI
OUT = os.path.join(QUI, "png"); BOZZA = "--bozza" in sys.argv
# materiale di ogni parte (numero parte -> tipo, vedi solido.glsl)
MAT = {"moka": {21: 1, 22: 1, 23: 1, 30: 21, 31: 3}, "tazzina": {21: 2, 22: 2, 30: 3}, "gelato": {21: 9, 22: 9, 10: 8, 23: 8, 30: 8},
       "pizza": {30: 17, 20: 16, 21: 18, 22: 18, 23: 18, 10: 7, 11: 7}, "calice": {27: 11, 30: 13}, "basilico": {30: 4, 31: 4, 32: 20, **{k: 7 for k in range(10, 17)}},
       "pino": {30: 20, 10: 19, 11: 19, 12: 19}, "lampione": {10: 14, 11: 14}, "colosseo": {20: 5, 30: 4}, "pisa": {20: 6, 21: 6, 22: 6, 10: 19, 30: 10},
       "barca": {30: 3, 21: 2, 20: 2, 22: 10, 10: 10}, "scooter": {20: 15, 10: 14, 21: 15, 22: 1, **{k: 3 for k in range(30, 35)}}}
CALICE = """void calice(vec3 p){ if(far(p,vec3(0,1.1,0),1.4))return;
  gThin=true; add(max(ell(p-vec3(0,1.6,0),vec3(.62,.75,.62)),p.y-2.1)>0.&&p.y>2.099?length(vec2(length(p.xz)-.462,p.y-2.1)):ell(p-vec3(0,1.6,0),vec3(.62,.75,.62)),27.); gThin=false;
  float g=cyl(p-vec3(0,.5,0),.045,.40); g=min(g,cone(p-vec3(0,.02,0),.50,.05,.11)-.006); float h=clamp(.5+.5*(g-sph(p-vec3(0,.84,0),.07))/.12,0.,1.);
  g=min(mix(g,sph(p-vec3(0,.84,0),.07),h)-.06*h*(1.-h),tor(p-vec3(0,2.1,0),.462,.008)); add(g,26.);
  add(max(ell(p-vec3(0,1.6,0),vec3(.595,.725,.595)),p.y-1.62),30.); }
"""
BASILICO = """void foglia(vec3 p,float a,float y,float r,float s,float su,float id){   // foglia vera: a coppa, con nervature in rilievo
  vec3 q=ry(p-vec3(0,y,0),a); q.x-=r; float lon=length(q)-.60*s; if(lon>.06){lon*=gS;if(lon<best){best=lon;bid=0.;}return;} q=rz(q,-su)/s; q.y+=.55*q.x*q.x-.22*abs(q.z)-.35*q.z*q.z;
  float w=.27*sqrt(max(.02,1.-pow(abs(q.x*2.1+.12),2.2))); float v=smoothstep(.022,.0,abs(q.z))+.6*smoothstep(.16,.0,abs(sin(26.*(q.x-abs(q.z)*.8))))*smoothstep(.02,.06,abs(q.z));
  float d=max(length(vec2(max(abs(q.z)-w+.02,0.),max(abs(q.x+.02)-.45,0.)))-.02,abs(q.y+.010*v)-.016+.03*abs(q.z));
  add((d*.62-.004)*s,id); }
void basilico(vec3 p){ if(far(p,vec3(0,1.1,0),1.6))return;
  float pt=max(cone(p,.42,.6,.80),-cone(p-vec3(0,.5,0),.50,.54,.6)); add(pt,30.);
  add(max(cyl(p-vec3(0,.78,0),.68,.11),-cyl(p-vec3(0,.9,0),.55,.3))-.01,31.);
  add(cyl(p-vec3(0,.74,0),.56,.03),32.);
  add(min(cap(p,vec3(0,.7,0),vec3(.02,1.75,0),.035),min(cap(p,vec3(.1,.7,.1),vec3(.25,1.3,.15),.03),cap(p,vec3(-.1,.7,0),vec3(-.28,1.35,.05),.03))),16.);
  for(int i=0;i<6;i++){float a=float(i)*1.047;foglia(p,a+.3,1.02,.50,1.12,-.10,10.+mod(float(i),3.));}
  for(int i=0;i<5;i++){float a=float(i)*1.2566;foglia(p,a+.75,1.36,.40,1.0,.28,13.+mod(float(i),3.));}
  for(int i=0;i<4;i++){float a=float(i)*1.5708;foglia(p,a+.2,1.66,.26,.78,.62,10.+mod(float(i),2.));} }
"""
MAT["calice"][26] = 12

def forme():
    s = open(os.path.join(QUI, "scena.glsl")).read(); s = s[s.index("float sph("):s.index("@MAP@")].replace("#define O(n,q,s,f) gS=s;gO=n;f((q)/s);", "#define O(n,q,s,f) {gS=s;gO=n;f((q)/s);}")
    a, b = s.index("void calice"), s.index("void pino"); s = s[:a] + CALICE + BASILICO + s[b:]
    # Colosseo: il lato rotto e' un taglio pulito (nella versione pixel era un gradino, qui farebbe schegge)
    for x, y in (("float H=1.62-step(-.35,a)*step(a,1.75)*.54;", "float H=1.62; float tg=max(max(-dot(q.xz,vec2(.343,.939)),-dot(q.xz,vec2(.984,.178))),1.08-q.y);"),
                 ("sh=max(sh,-hole);", "sh=max(max(sh,-hole),-tg);"), ("abs(r-1.5)-.05),q.y-H);", "abs(r-1.5)-.05),max(q.y-H,-tg));")):
        assert x in s, x; s = s.replace(x, y)
    return s

def cella(w, h, ogg, ro=(0, 5.2, 10.5), ta=(0, .98, 0), fov=17.6, chiave=(-2.3, 2.9, 2.1), retro=(2.6, 1.9, -2.6), kc=(1.9, 1.9, 1.95), bc=(.75, .9, 1.3), px=1., pl=None, pool=2.0, emi=7., spp=44, rnd=.010, extra="", mat=None):
    """ogg: lista di (nome, x, z, scala, rotazione)."""
    if BOZZA: spp = 16
    v = lambda t: ",".join(f"{x:.4f}" for x in t); m = ""; k = ""
    for n, (e, x, z, s, r) in enumerate(ogg):
        m += f"if(onlyId<0.||floor(onlyId/100.)=={n}.)O({n}.,ry(p-vec3({x:.3f},0.,{z:.3f}),{r:.3f}),{s:.3f},{e}) "
        k += "".join(f"if(i=={n * 100 + i})return {t};" for i, t in MAT[e].items())
    k += "".join(f"if(i=={i})return {t};" for i, t in (mat or {}).items())
    pl, pc = pl or ((0, 0, 0, 0), (0, 0, 0)); P = 4
    s = open(os.path.join(QUI, "solido.glsl")).read()
    for a, b in (("FORME", forme() + "void scene(vec3 p){" + m + extra + "}"), ("MATERIALI", k), ("CHIAVE", v(chiave)), ("RETRO", v(retro)), ("KC", v(kc)), ("BC", v(bc)), ("PL", v(pl)), ("PC", v(pc)),
                 ("POOL", f"{pool:.3f}"), ("RND", f"{rnd:.4f}"), ("EMI", f"{emi:.2f}"), ("RO", v(ro)), ("TA", v(ta)), ("FOV", f"{fov:.3f}"), ("T0", f"{max(.02, np.linalg.norm(ro) - 12):.3f}"), ("SPP", str(P)), ("PX", f"{px:.3f}")): s = s.replace(f"@{a}@", b)
    return dict(w=w, h=h, fs=s, passate=max(1, spp // P))

def disegna(celle):
    cache = os.path.join(tempfile.gettempdir(), "neon_solido"); os.makedirs(cache, exist_ok=True)
    def una(c):
        o = f"{cache}/{hashlib.md5(json.dumps(c).encode()).hexdigest()}.bin"
        if not os.path.exists(o):
            c = {**c, "out": o}; j = o + ".json"; json.dump(c, open(j, "w")); subprocess.run(["node", os.path.join(QUI, "render_solido.cjs"), j], check=True); os.remove(j)
        G = np.fromfile(o, "<f4").reshape(3, c["h"], c["w"], 4)[:, ::-1]; n = G[0][..., 3:4]
        return G[0][..., :3] / n, G[1] / n, G[2] / n
    with ThreadPoolExecutor(2) as p: return list(p.map(una, celle))

def pulisci(c, g1, g2, giri=3):
    """Toglie la grana dei campioni senza toccare spigoli e texture (guide: normale, colore, distanza)."""
    vic = np.sort(np.stack([np.roll(c.max(-1), (dy, dx), (0, 1)) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]), 0)[-3]
    c = c * np.minimum(1, (vic * 1.25 + .01) / np.maximum(c.max(-1), 1e-5))[..., None]   # puntini bianchi isolati
    v = np.log1p(c * 4)
    for k in range(giri):
        p = 2 ** k; som = v.copy(); pes = np.ones(v.shape[:2])
        for dy in (-p, 0, p):
            for dx in (-p, 0, p):
                if not (dy or dx): continue
                r = lambda a: np.roll(a, (dy, dx), (0, 1))
                d = ((r(g1[..., :3]) - g1[..., :3]) ** 2).sum(-1) * 60 + ((r(g2[..., :3]) - g2[..., :3]) ** 2).sum(-1) * 200 + np.abs(r(g2[..., 3]) - g2[..., 3]) * 6 + np.abs(r(g1[..., 3]) - g1[..., 3]) * 3 + ((r(v) - v) ** 2).sum(-1) * 14 * 2 ** k
                w = np.exp(-d) * (.6 if dy and dx else 1); som += r(v) * w[..., None]; pes += w
        v = som / pes[..., None]
    return np.expm1(v) / 4

def sfuma(a, s):
    n = int(s * 3); k = np.exp(-.5 * (np.arange(-n, n + 1) / s) ** 2); k /= k.sum()
    for ax in (0, 1): a = np.apply_along_axis(lambda q: np.convolve(np.pad(q, n, mode="constant"), k, "valid"), ax, a)
    return a
TINTE = {1: (.02, .34, .13), 2: (.16, .22, .52), 3: (.50, .02, .06)}

def sviluppa(G, glow=1., R=22):
    c, g1, g2 = G; c = pulisci(c, g1, g2); f = np.round(g1[..., 3]) % 100 // 10; em = np.round(g1[..., 3]) % 10 > 7
    ob = np.clip(g1[..., 3], 0, 1)
    for k in (1, 2, 3):   # glow esterno morbido, del colore dell'elemento
        m = (f == k) * ob
        if m.any(): c = c + (sfuma(m, R) * .30 + sfuma(m, R * .3) * .18)[..., None] * np.array(TINTE[k]) * glow * .7 * (1 - ob)[..., None]
    lum = np.maximum(c - 1.1, 0)   # alone delle zone molto luminose
    for s, q in ((5, .10), (24, .16)): c = c + np.stack([sfuma(lum[..., i], s) for i in range(3)], -1) * q
    return c

def stampa(c):
    x = np.maximum(c, 0) * 1.05; y = np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1) if False else 1 - np.exp(-x * 1.25)
    return np.where(y < .0031308, y * 12.92, 1.055 * y ** (1 / 2.4) - .055)

PIENO = {1: (58, 224, 138), 2: (244, 247, 255), 3: (255, 62, 82)}; ALONE = {1: (14, 120, 76), 2: (70, 96, 190), 3: (150, 22, 58)}
def testo(I, t, x, y, h, col=2, chiave=1, ancora="s", glow=0):
    """Font Tricolore a bordi lisci: disegnato 4 volte piu' grande e ridotto."""
    m, su = riga(t, h * 4); H, W = m.shape; H, W = H // 4 * 4 + 4, W // 4 * 4 + 4; q = np.zeros((H, W), int); q[:m.shape[0], :m.shape[1]] = m; pad = glow * 4 + 2
    x = int(x - (W // 8 if ancora == "c" else W // 4 if ancora == "d" else 0)); y = int(y - su / 4)
    for g, k in ((1, col), (2, chiave)):
        a = (q == g).reshape(H // 4, 4, W // 4, 4).mean((1, 3))
        if not a.any(): continue
        a = np.pad(a, pad); y0, x0 = y - pad, x - pad; y1, x1 = min(I.shape[0], y0 + a.shape[0]), min(I.shape[1], x0 + a.shape[1]); a = a[max(0, -y0):y1 - y0, max(0, -x0):x1 - x0]; z = I[max(0, y0):y1, max(0, x0):x1]
        if glow: z += (np.clip(sfuma(a, glow) * .9, 0, 1) * (1 - a))[..., None] * np.array(ALONE[k]) / 255
        z += a[..., None] * (np.array(PIENO[k]) / 255 - z)

def foglio(titolo, sotto, w=1920, h=1440):
    I = np.zeros((h, w, 3)); I[:] = stampa(np.array([.0024, .0044, .0235])); testo(I, titolo, 48, 42, 54, 2, 3, glow=9); testo(I, sotto, w - 48, 58, 26, 2, 1, "d"); return I
def salva(I, nome):
    r = np.random.default_rng(1); Image.fromarray((np.clip(I + (r.random(I.shape) - .5) / 255, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/{nome}"); print(nome)

def incolla(I, c, x, y, sfumo=26):
    """Mette una cella sul foglio sfumandone i bordi nel fondo."""
    h, w = c.shape[:2]; r = lambda n: np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / sfumo, 0, 1); a = (r(h)[:, None] * r(w)[None])[..., None]; a = a * a * (3 - 2 * a)
    I[y:y + h, x:x + w] = I[y:y + h, x:x + w] * (1 - a) + stampa(c) * a

def elementi():
    E = [("moka", "MOKA", .5, 1), ("tazzina", "ESPRESSO", -.5, 1.15), ("gelato", "GELATO", 0, .92), ("pizza", "PIZZA", .3, 1), ("calice", "VINO", 0, 1), ("basilico", "BASILICO", 0, 1),
         ("pino", "PINO", 0, .92), ("lampione", "LAMPIONE", 0, .74), ("colosseo", "COLOSSEO", .3, .92), ("pisa", "PISA", 0, .72), ("barca", "BARCA", .35, .92), ("scooter", "SCOOTER", -.45, 1.1)]
    cs = []
    for e, _, r, s in E:
        kw = {}
        if e == "lampione": kw = dict(pl=((0, 1.84, 0, 5.), (4.5, 4.5, 4.7)), kc=(.8, .8, .9), emi=5.)
        if e == "colosseo": kw = dict(pl=((0, .95, 0, 2.4), (2.2, .10, .16)), rnd=.004)
        if e == "pisa": kw = dict(rnd=.004)
        cs.append(cella(456, 380, [(e, 0, 0, s, r)], **kw))
    I = foglio("ELEMENTI", "SENZA PIXEL: *SOLIDI E MATERIA*")
    for i, G in enumerate(disegna(cs)):
        x, y = 48 + i % 4 * 456, 128 + i // 4 * 432; incolla(I, sviluppa(G), x, y); testo(I, E[i][1], x + 228, y + 388, 26, (2, 1, 3)[i % 3], ancora="c")
    salva(I, "07_solido_elementi.png")

def materia():
    M = [("ALLUMINIO", 1, 20), ("PORCELLANA", 2, 20), ("TRAVERTINO", 5, 20), ("MARMO", 6, 20), ("VETRO", 12, 10), ("FOGLIA", 7, 10), ("LACCA", 3, 30), ("TERRACOTTA", 4, 30)]
    cs = [cella(1920, 960, [("moka", -1.55, -.1, 1, .5), ("calice", -.12, .55, .98, 0), ("basilico", 1.5, -.45, 1, 0), ("tazzina", .95, 1.35, .62, -.5)], ta=(0, .93, 0), fov=19.2, pool=3.7, px=.8, chiave=(-2.4, 2.7, 1.2), spp=44)]
    ext = "".join(f"gO={n}.;add(sph(p-vec3({(n - 3.5) * 2.1:.3f},.8,0),.8),{i}.);" for n, (_, k, i) in enumerate(M))   # otto sfere in fila, camera lontana
    cs += [cella(1824, 260, [], extra=ext, mat={n * 100 + i: k for n, (_, k, i) in enumerate(M)}, ro=(0, 20.8, 42), ta=(0, .74, 0), fov=2.93, pool=1.9, px=.03, spp=96)]
    I = foglio("MATERIA", "NEON *TRICOLORE* SENZA PIXEL"); G = disegna(cs); T = I.copy()
    incolla(I, sviluppa(G[0], R=34), 0, 60, 90); a = np.clip((np.arange(1440) - 100) / 60, 0, 1)[:, None, None]; I[:] = np.where(np.arange(1440)[:, None, None] < 160, np.maximum(I * a, T), I)
    incolla(I, sviluppa(G[1], R=14), 48, 1070)
    for i, m in enumerate(M): testo(I, m[0], 960 + (i - 3.5) * 227.5, 1340, 22, m[2] // 10, ancora="c")
    testo(I, "OTTO MATERIALI, *TRE COLORI*", 960, 1020, 26, 2, 1, "c")
    salva(I, "06_solido_materia.png")

if __name__ == "__main__":
    F = dict(materia=materia, elementi=elementi)
    for n in [a for a in sys.argv[1:] if a in F] or F: F[n]()

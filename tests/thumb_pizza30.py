"""Thumbnail pizza30 in stile 'impact' (verde, titolo con contorno, pizza scontornata).
python3 -m tests.thumb_pizza30 output/pizza30_thumbnail.png"""
import copy, json, sys
import numpy as np
from PIL import Image, ImageDraw
from engine.web3d import frames, video_spec
from engine.gfx import draw as D
from engine.gfx.overlay3d import _bayer

DG, MG, LG, CR = (62, 110, 8), (150, 192, 50), (205, 230, 130), (247, 247, 208)
OUT = (26, 52, 4)
RED_T, RED_B = (232, 68, 44), (160, 30, 24)
W, H = 360, 640
rng = np.random.default_rng(8)

def dil(m, r):
    p = np.pad(m, r); o = np.zeros_like(p)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            o |= np.roll(np.roll(p, dy, 0), dx, 1)
    return o[r:-r, r:-r]

# ---- pizza scontornata (differenza tra scena con e senza pizza)
v = json.load(open("videos/pizza30.json"))
key = lambda t: {"t": t, "target": [0, 0.03, 0], "dist": 1.03, "pitch": 58, "yaw": 0, "mm": 45}
def spec(hide):
    s = copy.deepcopy(video_spec(v)); s["camera"] = [key(0), key(30)]
    if hide: s["anim"]["flour_puff"] = [10.0, 11.0]
    return s
a = next(iter(frames(spec(False), [26.0]))).copy()
b = next(iter(frames(spec(True), [26.0])))
m = np.abs(a.astype(int) - b.astype(int)).sum(-1) > 0
Image.fromarray((m*255).astype('uint8')).save('/tmp/claude-0/s/932147603795/scratchpad/diff.png')
m = dil(m, 2)
# riempi i buchi
im = Image.fromarray((m * 255).astype("uint8")).convert("RGB"); ImageDraw.floodfill(im, (0, 0), (255, 0, 0))
m = ~((np.array(im)[..., 0] == 255) & (np.array(im)[..., 1] == 0))
# erosione per tornare alle dimensioni vere
m = ~dil(~m, 2)
# toglie ombra e sprite: tiene la parte più grande
ys, xs = np.nonzero(m)
Image.fromarray((m*255).astype('uint8')).save('/tmp/claude-0/s/932147603795/scratchpad/m.png')
print("pizza bbox", xs.min(), xs.max(), ys.min(), ys.max())

m = dil(~dil(~m, 5), 5)          # apertura: toglie le strisce sottili dell'ombra
SH = -50
a = np.roll(a, SH, 0); m = np.roll(m, SH, 0)
# ---- sfondo verde
yy, xx = np.mgrid[0:H, 0:W]
bay = _bayer(H, W)
bg = np.zeros((H, W, 3), np.uint8)
t = np.clip((yy / H) * 0.6 + (xx / W) * 0.5, 0, 1)
bg[:] = np.where((bay < t)[..., None], np.array(CR), np.array(LG))
d = np.hypot(xx - 55, yy - 150) / 190
blob = d + (bay - 0.5) * 0.35 < 1
bg[blob] = DG
# strisce verticali in basso
x = 0
while x < W:
    w = int(rng.integers(8, 20)); col = MG if rng.random() < 0.5 else CR
    top = int(rng.integers(300, 380))
    bg[top:, x:x + w][(bay[top:, x:x + w] < 0.9)] = col
    x += w
bg[blob & (yy > 300)] = np.where((bay < 0.5)[..., None], np.array(DG), np.array(MG))[blob & (yy > 300)]

# ---- pizza adesivo
fr = bg.copy()
ol = dil(m, 3)
fr[ol] = CR
ol2 = dil(m, 4) & ~ol
fr[ol2] = OUT
fr[m] = a[m]

# ---- titoli
def grad_text(fr, x, y, s, c1, c2, sc, extrude=4):
    for e in range(extrude, 0, -1):
        D.text(fr, x + e, y + e, s, OUT, "serif", sc, outline=OUT, shadow=False, align="center")
    lay = fr.copy()
    D.text(lay, x, y, s, (1, 2, 3), "serif", sc, outline=OUT, shadow=False, align="center")
    mk = np.all(lay == (1, 2, 3), axis=-1)
    ys = np.nonzero(mk.any(1))[0]; y0, y1 = ys.min(), ys.max()
    tt = (yy - y0) / max(1, y1 - y0)
    tt = np.clip(tt * 1.3 - 0.15, 0, 1)
    col = np.where((bay < tt)[..., None], np.array(c2), np.array(c1))
    lay[mk] = col[mk]
    fr[:] = lay

grad_text(fr, W // 2, 98, "HOW TO MAKE", CR, (238, 232, 140), 2)
grad_text(fr, W // 2, 404, "REAL", CR, (238, 232, 140), 2, 0) if False else None
grad_text(fr, W // 2, 420, "REAL ITALIAN", RED_T, RED_B, 2, 3)
grad_text(fr, W // 2, 462, "PIZZA", CR, (238, 232, 140), 5, 5)
D.text(fr, 8, H - 20, "@8bititaly", CR, "sans", 1)
out = Image.fromarray(fr).resize((1080, 1920), Image.NEAREST)
out.save(sys.argv[1]); print(out.size)

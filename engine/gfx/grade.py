"""GRADE di palette per momenti speciali (stile v2). Salvato su richiesta del titolare:
"azzurro_pop" = sfondo in UNA rampa blu (ombre blu notte, luci quasi bianche), lupo nei suoi colori caldi con
contorno blu notte. SOLO per le scene in cui il lupo dice qualcosa di importante e pop (se ne riparlerà).
Uso: grade(frame, wolf_mask, "azzurro_pop")   (maschera del lupo: `wolfMask` + `noglow_mask`)."""
import numpy as np

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
LUMW = np.array([0.299, 0.587, 0.114], np.float32)
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)

GRADES = {
    "azzurro_pop": {"ramp": ["#0e1a33", "#1a2f5a", "#254987", "#336ba3", "#4994c6", "#7bbbdc", "#b8deef", "#eaf6fb"],
                    "lo": 0.05, "hi": 0.98, "gamma": 0.9, "wolf_sat": 1.15, "outline": "#0e1a33"},
}


def ramp_map(img, ramp, lo=0.0, hi=1.0, gamma=1.0):
    cols = np.array([hx(c) for c in ramp])
    l = np.clip(((img.astype(np.float32) @ LUMW) / 255 - lo) / (hi - lo), 0, 1) ** gamma
    H, W = l.shape
    y, x = np.mgrid[0:H, 0:W]
    v = l * (len(cols) - 1); i0 = np.floor(v).astype(int)
    return cols[np.clip(i0 + ((v - i0) > BAYER[y % 4, x % 4]), 0, len(cols) - 1)].astype(np.uint8)


def grade(frame, wolf, name="azzurro_pop"):
    g = GRADES[name]
    out = ramp_map(frame, g["ramp"], g["lo"], g["hi"], g["gamma"])
    f = frame.astype(np.float32); l = (f @ LUMW)[..., None]
    wf = np.clip(l + (f - l) * g["wolf_sat"], 0, 255).astype(np.uint8)
    out[wolf] = wf[wolf]
    p = np.pad(wolf, 1)
    ring = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~wolf
    out[ring] = hx(g["outline"]).astype(np.uint8)
    return out


def golden(img):
    """Grade dello stile v3: ombre verso il blu, luci verso l'oro, ombre sollevate, vignettatura leggera."""
    f = img.astype(np.float32) / 255
    l = f @ LUMW
    sh = np.clip(1 - l / 0.5, 0, 1)[..., None]; hi = np.clip((l - 0.45) / 0.55, 0, 1)[..., None]
    f = f + sh * np.array([-0.04, -0.01, 0.06]) * 1.2 + hi * np.array([0.08, 0.035, -0.06]) + 0.03 * sh
    H, W = l.shape; y, x = np.mgrid[0:H, 0:W]
    v = 1 - 0.28 * np.clip(np.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2)) - 0.55, 0, 1) ** 1.5
    return (np.clip(f * v[..., None], 0, 1) * 255).astype(np.uint8)


def dquant(img, pal):
    """Due colori più vicini della palette + soglia Bayer, dithering solo tra colori vicini (pixel art pulita)."""
    p = np.array([hx(c) for c in pal])
    f = img.astype(np.float32)
    d = ((f[:, :, None, :] - p[None, None]) ** 2).sum(-1)
    o = np.argsort(d, -1); i1, i2 = o[..., 0], o[..., 1]
    d1 = np.sqrt(np.take_along_axis(d, i1[..., None], -1)[..., 0]); d2 = np.sqrt(np.take_along_axis(d, i2[..., None], -1)[..., 0])
    r = d1 / (d1 + d2 + 1e-6)
    H, W = r.shape; y, x = np.mgrid[0:H, 0:W]
    close = np.sqrt(((p[i1] - p[i2]) ** 2).sum(-1)) < 110
    return p[np.where(close & (r * 2 > BAYER[y % 4, x % 4] + 0.35), i2, i1)].astype(np.uint8)

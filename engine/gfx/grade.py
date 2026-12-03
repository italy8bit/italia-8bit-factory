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


def _hue(f):
    """Tinta 0..360 (numpy, vettoriale)."""
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    mx = f.max(-1); mn = f.min(-1); c = mx - mn + 1e-6
    h = np.where(mx == r, ((g - b) / c) % 6, np.where(mx == g, (b - r) / c + 2, (r - g) / c + 4)) * 60
    return h, (mx - mn) / (mx + 1e-6)


def estate(img, amount=1.0, keep=None):
    """PROVA "estate mediterranea" (3/12, richiesta del titolare): circa +35% di vita senza ridisegnare nulla.
    Esposizione un po' più alta, vibranza (satura di più i colori spenti: marroni e grigi -> terracotta, albicocca),
    contrasto a S, luci verso l'oro, ombre verso blu-verde e viola, acqua verso il turchese, verdi verso lo smeraldo.
    `keep` = maschera dei pixel da non toccare (il lupo: mai ricolorato)."""
    if amount <= 0:
        return img
    a = float(amount)
    f = img.astype(np.float32) / 255
    f0 = f.copy()
    h, s = _hue(f)
    f = f * (1 + 0.10 * a)                                              # esposizione
    l = f @ LUMW
    # vibranza: i colori spenti guadagnano di più (i marroni e i grigi caldi diventano terracotta e albicocca)
    # grigi freddi e violacei (lastricato, muri in ombra chiara) -> beige caldo, come la pietra al sole
    cold = np.clip(1.4 - np.abs(h - 265) / 50, 0, 1) * np.clip(1.6 - s / 0.25, 0, 1) * np.clip((l - 0.2) / 0.25, 0, 1)
    l = f @ LUMW
    f = f + (cold * a)[..., None] * ((l[..., None] * np.array([1.12, 0.98, 0.82])) - f)   # stessa luce, tinta pietra calda
    k = 1 + a * (0.75 * (1 - s) + 0.3) * (1 - 0.6 * cold)
    warm = ((h < 50) | (h > 330)) & (s > 0.08)
    k = np.where(warm, k * (1 + 0.15 * a), k)
    f = l[..., None] + (f - l[..., None]) * k[..., None]
    # acqua e azzurri -> turchese brillante (tinte 190-235), verdi -> smeraldo (80-160)
    blu = np.clip(1 - np.abs(h - 212) / 30, 0, 1) * (s > 0.12)
    f[..., 1] += a * 0.10 * blu * f[..., 2]
    f[..., 0] -= a * 0.06 * blu * f[..., 0]
    ver = np.clip(1 - np.abs(h - 120) / 45, 0, 1) * (s > 0.1)
    f[..., 1] += a * 0.05 * ver; f[..., 0] -= a * 0.04 * ver
    # contrasto a S sulla luminosità, poi luci oro e ombre blu-verde/viola
    l = np.clip(f @ LUMW, 0, 1)
    l2 = l + a * 0.18 * (l - 0.5) * (1 - np.abs(2 * l - 1))
    f = f + (l2 - l)[..., None]
    sh = np.clip(1 - l2 / 0.42, 0, 1)[..., None]; hi = np.clip((l2 - 0.55) / 0.45, 0, 1)[..., None]
    f = f + a * (hi * np.array([0.06, 0.035, -0.05]) + sh * np.array([0.015, 0.0, 0.05]) * 0.8
                 + sh * (1 - sh) * np.array([-0.03, 0.02, 0.03]))
    f = np.clip(f, 0, 1)
    if keep is not None:
        f[keep] = f0[keep]
    return (f * 255 + 0.5).astype(np.uint8)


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

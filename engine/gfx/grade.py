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

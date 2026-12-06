"""GLOW a pixel (dal video di riferimento del titolare, prova per lo stile v2).

Come è fatto il glow del riferimento:
1. le parti luminose (fonti di luce, oggetti "magici") hanno un NUCLEO chiaro;
2. attorno un ALONE che non è una sfocatura liscia ma bande a puntini: pieno vicino alla fonte, poi a scacchiera
   (50%), poi a puntini radi (25%) - dithering ordinato fisso sullo schermo, come tutto il progetto;
3. il colore dell'alone cambia con la distanza: vicino è il colore della luce schiarito, al bordo diventa più saturo
   e "caldo" (giallo -> arancio -> rosa/magenta; azzurro -> blu/viola per le luci fredde);
4. un filo di luce sul bordo degli oggetti vicini (già nello stile v2 col `rimMode`).

`glow(frame, strength)` lo applica a un fotogramma finito: cerca i pixel luminosi, allarga la luce con sfocature di
più raggi, divide l'intensità in 3 bande con soglie Bayer e mescola il colore. Nessun colore nuovo fuori misura:
ogni colore finale viene riportato al più vicino della tavolozza del progetto (+ i colori del glow).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
ROOT = Path(__file__).resolve().parents[2]
# colori aggiunti per gli aloni (caldi e freddi), come nel riferimento
EXTRA = ["#fff3c4", "#ffd27a", "#ff9a3c", "#ff5f6d", "#e0479e", "#bfe9ff", "#7fd0ff", "#4f7dff", "#8a5cff"]


@lru_cache(maxsize=1)
def _palette():
    pal = json.loads((ROOT / "world/palette.json").read_text()) + EXTRA
    return np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in pal], np.float32)


def _blur(a, r):
    """Sfocatura a scatola separabile (veloce, solo numpy)."""
    if r < 1:
        return a
    k = 2 * r + 1
    for ax in (0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(a.ndim)], mode="edge"), axis=ax)
        a = (np.take(c, range(k, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - k), axis=ax)) / k
    return a


def _tint(rgb, t):
    """Sposta il colore verso il bordo dell'alone: caldi -> arancio/magenta, freddi -> blu/viola."""
    warm = rgb[..., 0] >= rgb[..., 2]
    edge_w = np.array([255, 110, 60], np.float32)     # arancio; il bordo esterno va verso il rosa (sotto)
    edge_c = np.array([110, 90, 255], np.float32)
    edge = np.where(warm[..., None], edge_w, edge_c)
    pink = np.where(warm[..., None], np.array([230, 70, 160], np.float32), np.array([140, 80, 255], np.float32))
    e2 = edge * (1 - np.clip((t - 0.7) / 0.3, 0, 1))[..., None] + pink * np.clip((t - 0.7) / 0.3, 0, 1)[..., None]
    return rgb * (1 - t[..., None]) + e2 * t[..., None]


def glow(frame: np.ndarray, strength: float = 1.0, threshold: float = 0.78, radius: int = 6,
         mask: np.ndarray | None = None, exclude: np.ndarray | None = None) -> np.ndarray:
    """frame (H, W, 3) uint8 -> con alone a pixel. `mask` facoltativa: True dove ci sono fonti di luce."""
    if strength <= 0:
        return frame
    f = frame.astype(np.float32)
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32) / 255
    sat = (f.max(-1) - f.min(-1)) / 255
    src = np.clip((lum - threshold) / (1 - threshold), 0, 1) * (0.55 + 0.45 * sat)    # le luci colorate contano di più
    # solo LUCI vere: calde (giallo/arancio: finestre, lampade, lucine) o fredde (azzurro: acqua, neon).
    # Le superfici bianche illuminate (tovaglia, marmo, intonaco chiaro) NON emettono luce.
    tint = np.abs(f[..., 0] - f[..., 2]) / 255
    src = src * np.clip((tint - 0.09) / 0.1, 0, 1)
    if exclude is not None:                                   # oggetti segnati 'niente glow' (es. la tovaglia)
        src = src * ~exclude
    if mask is not None:
        src = np.maximum(src * 0.3, mask.astype(np.float32))
    if src.max() <= 0.01:
        return frame
    col = _blur(f * src[..., None], radius) / np.maximum(_blur(src, radius)[..., None], 1e-4)   # colore medio della luce
    g = 0.5 * _blur(src, max(1, radius // 2)) + 0.5 * _blur(src, radius) + 0.45 * _blur(src, radius * 2)
    g = np.clip(g * 3.6 * strength, 0, 1)
    H, W = g.shape
    y, x = np.mgrid[0:H, 0:W]
    th = BAYER[y % 4, x % 4]
    # 3 bande: nucleo pieno, scacchiera, puntini radi (stesse soglie Bayer fisse sullo schermo)
    band = np.where(g > 0.55, 1.0, np.where(g > 0.26, (th < 0.5) * 0.8, np.where(g > 0.09, (th < 0.25) * 0.7, 0.0)))
    dist = 1 - np.clip(g / 0.55, 0, 1)                                                # 0 vicino, 1 al bordo dell'alone
    warmc = np.clip(col * np.array([1.12, 0.98, 0.7], np.float32) + np.array([30, 20, 0], np.float32), 0, 255)   # luce calda, non bianca
    gcol = _tint(warmc, np.clip(0.25 + dist ** 0.8 * 0.85, 0, 1))
    out = f + (gcol - f) * (band * (0.45 + 0.35 * (1 - dist)))[..., None] * (src < 0.5)[..., None]
    out = np.maximum(out, f)                                                         # la luce schiarisce, non scurisce
    # riporta alla tavolozza (solo i pixel toccati dal glow)
    touched = band > 0
    pal = _palette()
    p = out[touched]
    d = ((p[:, None, :] - pal[None]) ** 2).sum(-1)
    res = frame.copy()
    res[touched] = pal[d.argmin(-1)].astype(np.uint8)
    return res

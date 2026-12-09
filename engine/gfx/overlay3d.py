"""Livello grafico piatto per i video 3D (360x640 nativi): titolo d'impatto, etichette degli ingredienti
ancorate agli oggetti (seguono la camera anche durante lo switch 2D->3D), sottotitoli, scintille a croce, firma.
Entrate a macchina da scrivere, uscite con dissolvenza a dither (Bayer 4x4): reference/switch_2d_3d.md."""
from __future__ import annotations

import math

import numpy as np

from . import draw as D
from . import font as F

BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16


def _bayer(h, w):
    return np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]


def _composite(frame, layer, vis):
    """Copia sul fotogramma i pixel cambiati nel livello, con dissolvenza a dither (vis 0..1)."""
    if vis <= 0:
        return
    m = np.any(layer != frame, axis=-1)
    if vis < 1:
        m &= _bayer(*frame.shape[:2]) < vis
    frame[m] = layer[m]


def _ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


RED_SH = D.RED_D


class Overlay3D:
    def __init__(self, video: dict, anchors: list, fps: int):
        self.g = video.get("graphics", {})
        self.anchors = anchors
        self.fps = fps

    def _anchor(self, i, name):
        a = self.anchors[min(i, len(self.anchors) - 1)].get(name)
        return a

    # ------------------------------------------------------------------ titolo d'impatto
    def title(self, fr, t):
        T = self.g.get("title")
        if not T or not (T["t0"] <= t < T["t1"]):
            return
        H, W = fr.shape[:2]
        lay = fr.copy()
        y = T.get("y", 110)
        dl = T.get("delays", [0.0, 0.15, 0.35])
        specs = [(T["lines"][0], 2, D.CREAM, dl[0]), (T["lines"][1], 2, D.CREAM, dl[1]), (T["lines"][2], 5, D.GOLD_L, dl[2])]
        shake = 0
        tp = t - T["t0"] - T.get("delays", [0, 0, 0.35])[2]      # scossa quando PIZZA esplode
        if 0 <= tp < 0.25:
            shake = int(round(4 * math.sin(tp * 70) * (1 - tp / 0.25)))
        for text, sc, col, dt in specs:
            u = (t - T["t0"] - dt) / 0.22
            if u <= 0:
                y += 14 * sc + 6
                continue
            # righe piccole: scivolano dai lati (alternate); PIZZA: esplode sul posto con lampo bianco e scossa
            side = -1 if text == T["lines"][0] else 1
            dx = int(round((1 - D.ease_out_back(u)) * side * W)) if (u < 1 and sc != 5) else 0
            yy = y + (shake if sc == 5 else 0)
            cx = W // 2 + dx
            if sc == 5:
                flash = u < 0.3
                D.text(lay, cx + 3, yy + 4, text, RED_SH, "serif", sc, outline=D.INK, shadow=False, align="center")
                D.text(lay, cx, yy, text, D.WHITE if flash else col, "serif", sc, outline=D.INK, shadow=False, align="center")
                if not flash:                              # riflesso: riga chiara in alto sulle lettere grandi
                    m = np.any(lay[yy + 4:yy + 9] == np.array(col), axis=-1)
                    lay[yy + 4:yy + 9][m] = np.array(D.WHITE)
            else:
                D.text(lay, cx + 2, yy + 2, text, RED_SH, "serif", sc, outline=None, shadow=False, align="center")
                D.text(lay, cx, yy, text, col, "serif", sc, outline=D.INK, shadow=False, align="center")
            y += 14 * sc + 6
        out = 1 - (t - (T["t1"] - 0.35)) / 0.35 if t > T["t1"] - 0.35 else 1.0
        if out < 1:                                    # si sfalda: dither che sale
            sh = int((1 - out) * 10)
            lay2 = fr.copy()
            lay2[:H - sh] = np.where(np.any(lay[sh:] != fr[sh:], axis=-1)[..., None], lay[sh:], fr[:H - sh])
            lay = lay2
        _composite(fr, lay, out)

    # ------------------------------------------------------------------ passi (1 INGREDIENTS...)
    def steps(self, fr, t):
        H, W = fr.shape[:2]
        for S in self.g.get("steps", []):
            if not (S["t0"] <= t < S["t1"]):
                continue
            lay = fr.copy()
            u = (t - S["t0"]) / 0.2
            y = S.get("y", 70) + int(round((1 - D.ease_out_back(min(u, 1.0))) * -24)) if u < 1 else S.get("y", 70)
            if S.get("kind") == "intro":          # In / 3 / steps: stesso stile e animazione del titolo (righe dai lati, 3 esplode)
                shake = 0
                tp = t - S["t0"] - 0.3
                if 0 <= tp < 0.25:
                    shake = int(round(3 * math.sin(tp * 70) * (1 - tp / 0.25)))
                yy0 = S.get("y", 370)
                for text, sc, col, dt, side in (("IN", 2, D.CREAM, 0.0, -1), (S["num"], 4, D.GOLD_L, 0.3, 0), ("STEPS", 2, D.CREAM, 0.15, 1)):
                    uu = (t - S["t0"] - dt) / 0.22
                    if uu > 0:
                        dx = int(round((1 - D.ease_out_back(uu)) * side * W)) if (uu < 1 and sc != 4) else 0
                        cy = yy0 + (shake if sc == 4 else 0)
                        cx = W // 2 + dx
                        if sc == 4:
                            D.text(lay, cx + 3, cy + 3, text, RED_SH, "serif", sc, outline=D.INK, shadow=False, align="center")
                            D.text(lay, cx, cy, text, D.WHITE if uu < 0.3 else col, "serif", sc, outline=D.INK, shadow=False, align="center")
                        else:
                            D.text(lay, cx + 2, cy + 2, text, RED_SH, "serif", sc, outline=None, shadow=False, align="center")
                            D.text(lay, cx, cy, text, col, "serif", sc, outline=D.INK, shadow=False, align="center")
                    yy0 += 14 * sc + 6
                fold = (t - (S["t1"] - 0.35)) / 0.35
                if fold > 0:                       # esce sfaldandosi, come il titolo
                    sh = int(fold * 10)
                    lay2 = fr.copy()
                    lay2[:H - sh] = np.where(np.any(lay[sh:] != fr[sh:], axis=-1)[..., None], lay[sh:], fr[:H - sh])
                    lay = lay2
            else:                                  # "1 INGREDIENTS": una riga sola, stessa dimensione e linea di base
                num, txt = S["num"], S["text"]
                wn = F.measure(num, "sans", 2)
                x = (W - (wn + 8 + F.measure(txt, "sans", 2))) // 2
                for a, col, xx in ((num, D.GOLD_L, x), (txt, D.CREAM, x + wn + 8)):
                    D.text(lay, xx + 1, y + 1, a, RED_SH, "sans", 2, outline=None, shadow=False)
                    D.text(lay, xx, y, a, col, "sans", 2, outline=D.INK, shadow=False)
            out = min(1.0, (S["t1"] - t) / 0.25)
            _composite(fr, lay, out)

    # ------------------------------------------------------------------ etichette
    def labels(self, fr, t, i):
        H, W = fr.shape[:2]
        for L in self.g.get("labels", []):
            if not (L["t0"] <= t < L["t1"]):
                continue
            a = self._anchor(i, L["anchor"])
            if not a:
                continue
            x, y = a[0], a[1]
            words = L["text"].split()
            lines = [L["text"]] if F.measure(L["text"], "sans", 2) <= 124 else [" ".join(words[:1]), " ".join(words[1:])]
            n_chars = sum(len(s) for s in lines)
            shown = int((t - L["t0"]) * 60) + 1
            bw = max(F.measure(s, "sans", 2) for s in lines) + 10
            bh = len(lines) * 20 + 4
            bx = int(min(max(x - bw // 2, 4), W - 4 - bw))
            by = int(min(y + 6, H - 130 - bh))
            lay = fr.copy()
            pop = t - L["t0"] < 0.07
            D.rect(lay, bx - 1, by - 1, bx + bw + 1, by + bh + 1, D.INK)
            D.rect(lay, bx, by, bx + bw, by + bh, D.WHITE if pop else D.PLUM_D)
            D.rect(lay, bx + 1, by + 1, bx + bw - 1, by + 2, D.PLUM)
            # puntatore verso l'oggetto
            for k in range(4):
                D.rect(lay, int(x) - k, by - 1 - (3 - k) - 1, int(x) + k + 1, by - (3 - k) - 1, D.INK)
            D.rect(lay, int(x), by - 5, int(x) + 1, by - 1, D.GOLD)
            k = 0
            for j, s in enumerate(lines):
                vis = s[:max(0, shown - k)]
                k += len(s)
                if vis:
                    lw = F.measure(s, "sans", 2)
                    D.text(lay, bx + (bw - lw) // 2, by + 4 + j * 20, vis, D.GOLD_L if j == 0 else D.CREAM, "sans", 2,
                           outline=None, shadow=False)
            _ = n_chars
            out = min(1.0, (L["t1"] - t) / 0.2)
            _composite(fr, lay, out)

    # ------------------------------------------------------------------ sottotitoli
    def subtitles(self, fr, t):
        H, W = fr.shape[:2]
        for S in self.g.get("subtitles", []):
            if not (S["t0"] <= t < S["t1"]):
                continue
            words = D.tokens(S["text"])
            lines = D.wrap_tokens(words, W - 40, "sans", 2)
            total = sum(len("".join(x for x, _ in w)) for ln in lines for w in ln)
            shown = int((t - S["t0"]) * 70) + 1
            lh = 20
            bw = max(D.line_width(l, "sans", 2) for l in lines) + 16
            bh = len(lines) * lh + 6
            y0 = 540 - bh // 2
            x0 = (W - bw) // 2
            lay = fr.copy()
            D.rect(lay, x0 - 1, y0 - 1, x0 + bw + 1, y0 + bh + 1, D.INK)
            D.rect(lay, x0, y0, x0 + bw, y0 + bh, D.PLUM_D)
            D.rect(lay, x0 + 1, y0 + 1, x0 + bw - 1, y0 + 2, D.PLUM)
            D.rect(lay, x0 + 1, y0 + bh - 2, x0 + bw - 1, y0 + bh - 1, D.BROWN_D)
            k = 0
            for j, ln in enumerate(lines):
                vis, used = [], 0
                for w in ln:
                    wl = len("".join(x for x, _ in w))
                    if k + used >= shown:
                        break
                    keep = max(0, shown - k - used)
                    if keep >= wl:
                        vis.append(w)
                    else:                               # parola a metà: macchina da scrivere
                        cut, acc = [], 0
                        for seg, key in w:
                            if acc >= keep:
                                break
                            cut.append((seg[:keep - acc], key))
                            acc += len(seg)
                        vis.append(cut)
                    used += wl
                k += sum(len("".join(x for x, _ in w)) for w in ln)
                lw = D.line_width(ln, "sans", 2)
                if vis:
                    D.rich_line(lay, W // 2 - lw // 2, y0 + 5 + j * lh, vis, D.CREAM, D.GOLD, "sans", 2, shadow=False)
            _ = total
            out = min(1.0, (S["t1"] - t) / 0.2)
            _composite(fr, lay, out)

    # ------------------------------------------------------------------ scintille a croce
    def sparkles(self, fr, t, i):
        for n, S in enumerate(self.g.get("sparkles", [])):
            if not (S["t0"] <= t < S["t1"]):
                continue
            a = self._anchor(i, S["anchor"])
            if not a:
                continue
            rng = np.random.default_rng(100 + n)
            m = 9
            ang = rng.uniform(0, 2 * math.pi, m)
            rad = rng.uniform(0.55, 1.0, m) * S.get("spread", 80)
            born = rng.uniform(0, 0.6, m) * (S["t1"] - S["t0"])
            for k in range(m):
                age = t - S["t0"] - born[k]
                if not 0 <= age < 0.32:
                    continue
                size = [1, 2, 3, 2, 1][min(4, int(age / 0.065))]
                cx = int(a[0] + math.cos(ang[k]) * rad[k])
                cy = int(a[1] + math.sin(ang[k]) * rad[k] * 0.8)
                col = D.WHITE if k % 3 else D.GOLD_L
                for d in range(-size, size + 1):
                    D.rect(fr, cx + d, cy, cx + d + 1, cy + 1, col)
                    D.rect(fr, cx, cy + d, cx + 1, cy + d + 1, col)

    def signature(self, fr):
        H = fr.shape[0]
        D.text(fr, 8, H - 20, self.g.get("signature", "@8bititaly"), D.CREAM, "sans", 1)

    def draw(self, fr, t, i):
        self.labels(fr, t, i)
        self.sparkles(fr, t, i)
        self.title(fr, t)
        self.steps(fr, t)
        self.subtitles(fr, t)
        self.signature(fr)

"""GRAFICA DELLO STILE v2 ("illustrazione"), disegnata sopra la scena a 360x640.

Per ogni scena del JSON del video:
  "caption": "PIAZZA ITALIANA: LA FONTANA"     didascalia in alto a sinistra che si scrive lettera per lettera
  "zoom": [[battuta, valore], ...]             riquadro ZOOM xN con barra di scala in alto a destra (facoltativo)
  "events": [{"type": "label", "text": "MARMO", "at": "<punto 3D>", "offset": [dx, dy], "beat": 2}, ...]
                                               etichetta sottolineata con linea guida verso il punto 3D
  "subtitle": come nello stile v1 (testo, beat, dur): riquadro in basso, sopra la firma
Firma @8bititaly in basso a sinistra. Zone sicure: niente sopra y 96 (15%) tranne la didascalia a y 76+,
niente di importante sotto y 512 (20%) tranne sottotitoli e firma come nello stile v1.
"""
from __future__ import annotations

import re

import numpy as np

from engine.gfx import font
from engine.style import load

S = load("v2")["colors"]
NAVY, LINE, TXT, ACC, DARK = (tuple(S[k]) for k in ("navy", "line", "text", "accent", "dark"))


def text(img, s, x, y, col=TXT, shadow=True, keyword=None):
    """Testo SANS; le parole tra *asterischi* in colore accento."""
    parts = re.split(r"(\*[^*]+\*)", s)
    for p in parts:
        if not p:
            continue
        c = ACC if p.startswith("*") else col
        p = p.strip("*")
        mk = np.asarray(font.render_mask(p, "sans", 1)[0], bool)
        h, w = mk.shape
        for (ox, oy, cc) in (((1, 1, DARK),) if shadow else ()) + ((0, 0, c),):
            sub = img[y + oy:y + oy + h, x + ox:x + ox + w]
            sub[mk[:sub.shape[0], :sub.shape[1]]] = cc
        x += w + font.measure(" ", "sans")
    return x


def measure(s):
    s = s.replace("*", "")
    return font.measure(s, "sans")


def box(img, x0, y0, x1, y1, border=LINE):
    H, W = img.shape[:2]
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    img[y0:y1, x0:x1] = (np.asarray(img[y0:y1, x0:x1], float) * 0.25 + np.array(NAVY) * 0.75).astype(np.uint8)
    img[y0, x0:x1] = border; img[y1 - 1, x0:x1] = border; img[y0:y1, x0] = border; img[y0:y1, x1 - 1] = border


def line(img, a, b, col=LINE):
    H, W = img.shape[:2]
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n):
        x = int(round(a[0] + (b[0] - a[0]) * i / max(1, n - 1))); y = int(round(a[1] + (b[1] - a[1]) * i / max(1, n - 1)))
        if 0 <= x < W and 0 <= y < H:
            img[y, x] = col


def _keys(keys, b):
    if not keys:
        return None
    if b <= keys[0][0]:
        return keys[0][1]
    for (b0, v0), (b1, v1) in zip(keys, keys[1:]):
        if b < b1:
            k = (b - b0) / (b1 - b0); k = k * k * (3 - 2 * k)
            return v0 + (v1 - v0) * k
    return keys[-1][1]


class OverlayV2:
    def __init__(self, spec: dict, timeline, fps: int):
        self.spec, self.timeline, self.fps = spec, timeline, fps
        self.beat = 60.0 / float(spec.get("bpm", 120))
        self.handle = spec.get("handle", "@8bititaly")

    def _scene(self, t):
        for t0, d, seg, sc in self.timeline:
            if t0 <= t < t0 + d:
                return t0, sc
        return self.timeline[-1][0], self.timeline[-1][3]

    def draw(self, img, t: float, anchors: dict):
        H, W = img.shape[:2]
        t0, sc = self._scene(t)
        tl = t - t0
        b = tl / self.beat
        cap = sc.get("caption")
        if cap:
            n = int(len(cap) * min(1, tl / max(0.6, len(cap) * 0.045)))
            w = min(W - 20, max(140, measure(cap) + 22))
            box(img, 10, 76, 10 + w, 92)
            img[80:88, 14:17] = LINE
            text(img, cap[:n] + ("_" if int(t * 4) % 2 and n < len(cap) else ""), 20, 80)
        zk = sc.get("zoom")
        if zk:
            z = _keys(zk, b)
            box(img, W - 98, 98, W - 10, 126, border=(60, 90, 120))
            text(img, f"ZOOM x{z:.1f}", W - 90, 101, shadow=False)
            L = int(30 * z)
            img[116, W - 86:W - 86 + L] = TXT; img[114:118, W - 86] = TXT; img[114:118, W - 86 + L] = TXT
            text(img, "1 m", W - 86 + L + 4, 112, shadow=False)
        for ev in sc.get("events", []):
            if ev.get("type") != "label":
                continue
            st = ev.get("beat", 0) * self.beat
            end = st + ev.get("dur", 1e9) * self.beat
            if not (st <= tl < end):
                continue
            a = anchors.get(ev["at"]) if isinstance(ev.get("at"), str) else ev.get("at")
            if a is None or a[0] < -999:
                continue
            k = min(1.0, (tl - st) / 0.4)
            ax, ay = a
            dx, dy = ev.get("offset", [-20, -40])
            s = ev["text"][:max(1, int(len(ev["text"]) * min(1, (tl - st) / 0.6)))]
            w = measure(ev["text"])
            lx = int(np.clip(ax + dx, 6, W - w - 6)); ly = int(np.clip(ay + dy, 100, int(H * 0.78)))
            text(img, s, lx, ly)
            img[ly + 9, lx:lx + int(measure(s) * k)] = LINE
            tx, ty = (lx + w // 2, ly + 10) if ay > ly else (lx + w // 2, ly - 1)
            line(img, (tx, ty), (tx + (ax - tx) * k, ty + (ay - ty) * k))
            if k >= 1:
                img[int(ay) - 1:int(ay) + 2, int(ax) - 1:int(ax) + 2] = TXT
        subs = sc.get("subtitle") or []
        subs = subs if isinstance(subs, list) else [subs]
        for su in subs:
            st = su.get("beat", 0) * self.beat
            if st <= tl < st + su.get("dur", 4) * self.beat:
                w = measure(su["text"])
                y0 = int(H * 0.86)
                box(img, (W - w) // 2 - 8, y0 - 4, (W + w) // 2 + 8, y0 + 13)
                text(img, su["text"], (W - w) // 2, y0)
        text(img, self.handle, 12, H - 18, TXT)
        return img

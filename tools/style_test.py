"""PROVA DI STILE "illustrazione" (dal video di riferimento caricato dal titolare), sulla piazzetta 3D.
Non cambia il prompt master né i video: risoluzione 360x640 (x3 = 1080x1920), luce morbida, filo di luce al posto
del contorno scuro, notte blu con luci calde, particelle, e grafica in stile riferimento (riquadro didascalia con testo
che si scrive, riquadro ZOOM con scala, etichette sottolineate con linea guida verso il punto 3D).
Uso: python3 -m tools.style_test -> output/stile_piazza_sera.mp4 (+ _contact.png)"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

from engine.gfx import font, sky as SKY
from engine.web3d import frames

W, H, FPS, DUR = 360, 640, 30, 5.0
NAVY, LINE, TXT, ACC, DARK = (16, 26, 46), (110, 200, 224), (236, 244, 248), (244, 170, 60), (8, 14, 26)
KEY = np.array([255, 0, 255], np.uint8)


def text(img, s, x, y, col=TXT, shadow=True):
    mk = np.asarray(font.render_mask(s, "sans", 1)[0], bool)
    h, w = mk.shape
    if shadow:
        sub = img[y + 1:y + 1 + h, x + 1:x + 1 + w]
        sub[mk[:sub.shape[0], :sub.shape[1]]] = DARK
    sub = img[y:y + h, x:x + w]
    sub[mk[:sub.shape[0], :sub.shape[1]]] = col
    return w


def box(img, x0, y0, x1, y1, border=LINE):
    img[y0:y1, x0:x1] = (np.asarray(img[y0:y1, x0:x1], float) * 0.25 + np.array(NAVY) * 0.75).astype(np.uint8)
    img[y0, x0:x1] = border; img[y1 - 1, x0:x1] = border; img[y0:y1, x0] = border; img[y0:y1, x1 - 1] = border


def line(img, a, b, col=LINE):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n):
        x = int(round(a[0] + (b[0] - a[0]) * i / max(1, n - 1))); y = int(round(a[1] + (b[1] - a[1]) * i / max(1, n - 1)))
        if 0 <= x < W and 0 <= y < H:
            img[y, x] = col


def label(img, name, anchor, at, t, t0):
    if t < t0 or anchor is None or anchor[0] < -999:
        return
    k = min(1.0, (t - t0) / 0.4)
    ax, ay = anchor
    dx, dy = at                                          # scostamento dell'etichetta dal punto (linea guida corta)
    lx = int(np.clip(ax + dx, 6, W - 70)); ly = int(np.clip(ay + dy, 100, 380))
    s = name[:max(1, int(len(name) * min(1, (t - t0) / 0.6)))]
    w = text(img, s, lx, ly)
    img[ly + 9, lx:lx + int(w * k)] = LINE
    tx, ty = (lx + w // 2, ly + 10) if ay > ly else (lx + w // 2, ly - 1)
    line(img, (tx, ty), (tx + (ax - tx) * k, ty + (ay - ty) * k))
    if k >= 1:
        img[int(ay) - 1:int(ay) + 2, int(ax) - 1:int(ax) + 2] = TXT


def hud(img, t, anc):
    # didascalia in alto a sinistra con testo che si scrive (sotto la zona sicura dei social)
    cap = "PIAZZA ITALIANA: LA FONTANA DI SERA"
    box(img, 10, 76, 250, 92)
    img[80:88, 14:17] = LINE                                  # gocciolina
    n = int(len(cap) * min(1, t / 1.6))
    text(img, cap[:n] + ("_" if int(t * 4) % 2 and n < len(cap) else ""), 20, 80, TXT)
    # riquadro ZOOM con scala in alto a destra
    zoom = 1.0 + 0.4 * (1 - np.cos(2 * np.pi * t / DUR)) / 2
    box(img, 262, 98, 350, 126, border=(60, 90, 120))
    text(img, f"ZOOM x{zoom:.1f}", 270, 101, TXT, shadow=False)
    img[116, 274:274 + int(30 * zoom)] = TXT; img[114:118, 274] = TXT; img[114:118, 274 + int(30 * zoom)] = TXT
    text(img, "1 m", 310, 112, TXT, shadow=False)
    text(img, "SERA 21:30", 270, 128 - 1, ACC, shadow=False) if False else None
    label(img, "FONTANA", anc.get("fountain"), (-20, -46), t, 0.6)
    label(img, "MARMO", anc.get("marmo"), (26, -34), t, 1.2)
    label(img, "TRAVERTINO", anc.get("travertino"), (-80, -30), t, 1.8)
    label(img, "SAMPIETRINI", anc.get("sampietrini"), (10, -26), t, 2.4)
    label(img, "LAMPIONE", anc.get("lampione"), (-30, -40), t, 3.0)


def main():
    spec = {"place": "piazzetta", "look": "sera", "width": W, "height": H, "loop_period": DUR, "skyKey": 1,
            "anchors": ["fountain", "marmo", "travertino", "sampietrini", "lampione", "finestra"]}
    n = int(FPS * DUR)
    times = [(i / FPS, i / FPS) for i in range(n)]
    clouds = SKY.Clouds("notte", 3, period=DUR, count=(3, 2, 1), w=W, h=H)
    out = Path("output/stile_piazza_sera.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-vf", "scale=1080:1920:flags=neighbor",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-c:a", "aac", "-movflags", "+faststart", str(out)],
                          stdin=subprocess.PIPE)
    keys, first, last = [], None, None
    for i, (img, anc) in enumerate(frames(spec, times, with_anchors=True)):
        t = i / FPS
        m = (img == KEY).all(-1)
        if m.any():
            bg = clouds.draw(SKY.sky("notte", t, DUR, W, H), t)
            img = img.copy(); img[m] = bg[m]
        scene = img.copy()
        first = scene if first is None else first; last = scene
        hud(img, t, anc)
        ff.stdin.write(img.tobytes())
        if i % 15 == 0:
            keys.append(img)
    ff.stdin.close(); ff.wait()
    sheet = np.concatenate([np.concatenate(keys[r * 5:(r + 1) * 5], 1) for r in range(len(keys) // 5)], 0)
    Image.fromarray(sheet).save("output/stile_piazza_sera_contact.png")
    Image.fromarray(keys[3]).resize((1080, 1920), Image.NEAREST).save("output/stile_piazza_sera_frame.png")
    print("scritto", out, "loop (scena): pixel diversi primo/ultimo =", int((first != last).any(-1).sum()))


if __name__ == "__main__":
    main()

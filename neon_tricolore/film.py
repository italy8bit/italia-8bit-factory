"""Montatore di Neon Tricolore: legge la regia (regie/<nome>.json: scene, camera, luce, testi, tempi) e fa il video.
Uso: python3 -m neon_tricolore.film caffe_sospeso [--bozza] [--scene 1,4] [--muto] [--esci file.mp4]
I fotogrammi 3D restano in una cartella temporanea: cambiare testi o musica non li ridisegna."""
from __future__ import annotations
import argparse, hashlib, json, os, re, subprocess, sys, tempfile, time
import numpy as np
from PIL import Image
from .video import disegna, QUI
from .testi import disegna as scrivi_testi
from .motore import bayer
W, H = 360, 640
CACHE = os.environ.get("NEON_CACHE") or os.path.join(tempfile.gettempdir(), "neon_tricolore_film")


def carica(nome): return json.load(open(os.path.join(QUI, "regie", nome + ".json"), encoding="utf8"))


def _legge(*p): return open(os.path.join(QUI, *p), encoding="utf8").read()


def impronta(f, s):
    """Cambia solo se cambia qualcosa che questa scena usa: il motore, gli elementi che chiama (E.nome) o il suo pezzo di file."""
    testa, _x, corpo = _legge("scene", f["scene_js"] + ".js").partition("export const scene = {"); mio = testa + {b.split(":")[0].strip(): b for b in re.split(r"(?m)^  (?=\w+: \{ durata)", corpo)}.get(s["nome"], corpo)
    el = {x: _legge("js", "elementi", x) for x in sorted(os.listdir(os.path.join(QUI, "js", "elementi"))) if x.endswith(".js") and x != "tutti.js"}; nomi = set(re.findall(r"\bE\.(\w+)", mio))
    usati = [x for x, t in el.items() if nomi & set(re.findall(r"(?m)^export (?:function|const) (\w+)", t))]
    for x in usati: usati += [q for q in re.findall(r"from '\./(\w+\.js)'", el[x]) if q not in usati]      # anche i file da cui questi prendono pezzi
    return hashlib.md5("".join([mio] + [_legge("js", x) for x in ("disegno.js", "forme.js", "palco.js")] + [el[x] for x in sorted(set(usati))]).encode()).hexdigest()[:10]


def fotogrammi(f, quali=None, passo=1, w=W, h=H, processi=4):
    """Disegna le scene (o le rilegge). Torna {n: array (fotogrammi, h, w, 3)}."""
    os.makedirs(CACHE, exist_ok=True); out, fare = {}, []
    for s in f["scene"]:
        if quali and s["n"] not in quali: continue
        n0, n1 = round(s["da"] * f["fps"]), round(s["a"] * f["fps"]); T = [s.get("t0", 0) + (i - n0) / f["fps"] for i in range(n0, n1, passo)]; p = os.path.join(CACHE, f"{f['scene_js']}_{impronta(f, s)}_{s['n']}_{w}_{passo}.npy")
        if os.path.exists(p): out[s["n"]] = np.load(p)
        else: fare.append((s, T, p))
    if fare:
        t = time.time(); R = disegna([dict(file=f["scene_js"], nome=s["nome"], w=w, h=h, tempi=T) for s, T, _p in fare], processi=processi)
        for (s, _T, p), (F, _x) in zip(fare, R): out[s["n"]] = F[..., :3].copy(); np.save(p, out[s["n"]])
        print(f"disegnati {sum(len(T) for _s, T, _p in fare)} fotogrammi in {time.time() - t:.0f} s")
    return out


def stabilizza(fr, giro):
    """Toglie i pixel che lampeggiano per un solo fotogramma (A, B, A) dentro la stessa scena."""
    n = len(fr); out = fr.copy()
    for i in range(n):
        if not giro and i in (0, n - 1): continue
        a, b, c = fr[i - 1], fr[i], fr[(i + 1) % n]; m = (a == c).all(-1) & (a != b).any(-1); out[i][m] = a[m]
    return out


def velo(img, voci, t):
    """Ombra a puntini dietro al testo: si legge anche sopra una scena piena. Entra ed esce insieme alle parole."""
    h, w = img.shape[:2]; K = np.zeros(h)
    for v in voci:
        if not v.get("velo") or not (v["da"] - .1 <= t < v["a"] + .2): continue
        u = min(1, (t - v["da"] + .1) / .25, (v["a"] + .2 - t) / .2); y = np.arange(h); d = np.maximum(np.maximum(v["y"] - 6 - y, y - (v["y"] + v["h"] + 8)), 0); K = np.maximum(K, v["velo"] * u * np.clip(1 - d / 46, 0, 1) ** 1.2)
    if K.max() <= 0: return
    b = bayer(h, w); q = K[:, None] > b * .98 + .01; img[q] = np.round(img[q] * .30 + np.array([10, 17, 48]) * .55).astype(np.uint8)


def monta(f, F, passo=1, testi=True):
    """Testi e firma sopra le scene. Torna la lista dei fotogrammi nativi in ordine."""
    out = []
    for s in f["scene"]:
        if s["n"] not in F: continue
        fr = F[s["n"]]; fr = stabilizza(fr, False) if passo == 1 else fr.copy()
        for i in range(len(fr)):
            t = i * passo / f["fps"]; img = fr[i]
            if testi and img.shape[1] == W: velo(img, s.get("testi", []), t); scrivi_testi(img, s.get("testi", []), t, f["fps"]); firma(img)
            out.append(img)
    return out


def firma(img):
    from .font import scrivi
    scrivi(img, "@8BITITALY", 12, 616, 10, 2, 2, glow=0, contorno=1)


def esporta(fr, path, fps, audio=None, crf=21):      # 21: circa 50 MB per 30 s; i puntini del dithering pesano molto
    h, w = fr[0].shape[:2]; k = 1080 // w; cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-"] + (["-i", audio] if audio else [])
    cmd += ["-vf", f"scale={w * k}:{h * k}:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
    cmd += (["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest"] if audio else []) + ["-movflags", "+faststart", path]; os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for x in fr: p.stdin.write(x.tobytes())
    p.stdin.close(); assert p.wait() == 0; return path


def contatto(fr, path, ogni, col=10):
    s = fr[::ogni]; s += [np.zeros_like(s[0])] * (-len(s) % col); Image.fromarray(np.vstack([np.hstack(s[i:i + col]) for i in range(0, len(s), col)])).save(path, optimize=True); return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("film"); ap.add_argument("--bozza", action="store_true"); ap.add_argument("--scene"); ap.add_argument("--muto", action="store_true"); ap.add_argument("--esci"); ap.add_argument("--processi", type=int, default=4); ap.add_argument("--crf", type=int, default=21); a = ap.parse_args()
    f = carica(a.film); quali = [int(x) for x in a.scene.split(",")] if a.scene else None; passo = 3 if a.bozza else 1; w, h = (W // 2, H // 2) if a.bozza else (W, H)
    fr = monta(f, fotogrammi(f, quali, passo, w, h, a.processi), passo); fuori = a.esci or os.path.join(QUI, "clip", a.film + ("_bozza" if a.bozza else "") + ".mp4"); wav = None
    if not a.muto and not quali:
        from .suono import colonna
        wav = colonna(f, os.path.join(CACHE, a.film + ".wav"))
    print(esporta(fr, fuori, f["fps"] // passo, wav, a.crf), len(fr), "fotogrammi"); print(contatto(fr, fuori[:-4] + "_contatto.png", max(1, f["fps"] // passo // 2)))

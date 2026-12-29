"""Guardare un film senza rifarlo: disegna solo i secondi che servono, con scritte e firma, e li mette su un foglio.
  python3 -m manifesto.guarda two_hours 1.2,3.4,5          questi secondi (scritti come nel film)
  python3 -m manifesto.guarda two_hours --scena 4          la scena 4 fitta, un quadro ogni 5 fotogrammi (--passo 3 = piu' fitta)
  python3 -m manifesto.guarda two_hours --scatti [--scena 4]   cerca i salti e i tratti fermi
  python3 -m manifesto.guarda two_hours --giro             l'ultimo fotogramma si attacca al primo?
Il foglio esce in output/guarda/ (non va nei commit). --col quante colonne, --rid quanto rimpicciolire, --esci dove salvarlo."""
from __future__ import annotations
import argparse, os
import numpy as np
from PIL import Image, ImageDraw
from . import film, formato, sottotitoli
from .testi import disegna as scrivi_testi
from .video import disegna, QUI
FUORI = os.path.join(QUI, "..", "output", "guarda")


def scena_di(f, T):
    return next((s for s in f["scene"] if s["da"] <= T < s["a"]), f["scene"][-1])


def finisci(f, s, T, img, pronte):
    """Un fotogramma disegnato diventa come nel film: aria calda, ombre dietro alle parole, testi, sottotitoli, firma."""
    t = T - s["da"]; img = np.array(img[..., :3])
    if s.get("caldo"): img = film.caldo(img, t, s["caldo"])
    film.velo(img, s.get("testi", []), t); film.velo(img, sottotitoli.veli(pronte, T), T); scrivi_testi(img, s.get("testi", []), t, f["fps"]); sottotitoli.disegna(img, pronte, T, f["fps"]); film.firma(img); return img


def quadri(voci, processi=4, finiti=True):
    """voci = [(nome del film, secondo del film), ...] -> i fotogrammi finiti, nello stesso ordine. Le scene uguali si preparano una volta sola."""
    libri = {n: film.carica(n) for n, _T in voci}; pronte = {n: sottotitoli.prepara(f) for n, f in libri.items()}; G = {}
    for i, (n, T) in enumerate(voci): G.setdefault((n, scena_di(libri[n], T)["n"]), []).append(i)
    k = max(1, processi // len(G)); lavori, ordine = [], []
    for (n, q), I in G.items():
        f = libri[n]; s = next(x for x in f["scene"] if x["n"] == q)
        for a in range(k):
            J = I[a::k]
            if J: lavori.append(dict(file=f["scene_js"], nome=s["nome"], **formato.misura(f), tempi=[s.get("t0", 0) + voci[i][1] - s["da"] for i in J], opz=film.opzioni(f, s))); ordine.append((n, s, J))
    fuori = [None] * len(voci)
    for (n, s, J), (F, _x) in zip(ordine, disegna(lavori, processi=processi)):
        for i, im in zip(J, F): fuori[i] = finisci(libri[n], s, voci[i][1], im, pronte[n]) if finiti else np.array(im[..., :3])
    return fuori


def foglio(immagini, etichette, path, col=6, rid=1):
    """Griglia di fotogrammi con il numero in un angolo."""
    def uno(im, e):
        p = Image.fromarray(im); p = p.resize((p.width // rid, p.height // rid), Image.BOX) if rid > 1 else p
        D = ImageDraw.Draw(p); D.rectangle((0, 0, 7 * len(e) + 3, 10), fill=(0, 0, 0)); D.text((2, 0), e, fill=(255, 255, 120)); return np.asarray(p)
    im = [uno(a, b) for a, b in zip(immagini, etichette)]; im += [np.zeros_like(im[0])] * (-len(im) % col); os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    Image.fromarray(np.vstack([np.hstack([np.pad(x, ((1, 1), (1, 1), (0, 0))) for x in im[i:i + col]]) for i in range(0, len(im), col)])).save(path); return path


def scatti(f, s, F=None):
    """Fotogrammi che cambiano molto piu' dei vicini (stacchi, o errori) e tratti quasi fermi piu' lunghi di 0,4 s. Torna (scatti, fermi) in secondi del film."""
    F = film.fotogrammi(f, [s["n"]])[s["n"]] if F is None else F; k = f["fps"]; d = np.array([(F[i] != F[i - 1]).any(-1).mean() for i in range(1, len(F))]); o, fermi, q = [], [], 0
    for i, v in enumerate(d):
        m = float(np.median(np.r_[d[max(0, i - 3):i], d[i + 1:i + 4]])) if len(d) > 1 else 0
        if v > .05 and v > 2.2 * m: o.append((round(s["da"] + (i + 1) / k, 2), round(v * 100), round(m * 100)))
    for i in range(len(d) + 1):
        if i < len(d) and d[i] < .012: q += 1
        else:
            if q >= .4 * k: fermi.append((round(s["da"] + (i - q) / k, 2), round(s["da"] + i / k, 2)))
            q = 0
    return o, fermi


def giro(f):
    """Quanto cambia tra l'ultimo fotogramma del film e il primo, accanto a quanto cambia nei passi vicini (in % di pixel)."""
    a, b = f["scene"][-1], f["scene"][0]; k = f["fps"]; T = [a["a"] - 3 / k, a["a"] - 2 / k, a["a"] - 1 / k, b["da"], b["da"] + 1 / k]
    J = lambda s, tt: dict(file=f["scene_js"], nome=s["nome"], **formato.misura(f), tempi=[s.get("t0", 0) + t - s["da"] for t in tt], opz=film.opzioni(f, s))
    R = np.concatenate([F[..., :3] for F, _x in disegna([J(a, T[:3]), J(b, T[3:])], processi=2)]); return [round(float((R[i] != R[i + 1]).any(-1).mean() * 100), 2) for i in range(4)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("film"); ap.add_argument("secondi", nargs="?"); ap.add_argument("--scena"); ap.add_argument("--passo", type=int, default=5); ap.add_argument("--da", type=float); ap.add_argument("--a", type=float); ap.add_argument("--col", type=int); ap.add_argument("--rid", type=int)
    ap.add_argument("--scatti", action="store_true"); ap.add_argument("--giro", action="store_true"); ap.add_argument("--esci"); ap.add_argument("--processi", type=int, default=4); a = ap.parse_args(); f = film.carica(a.film); N = [int(x) for x in a.scena.split(",")] if a.scena else [s["n"] for s in f["scene"]]
    if a.giro: d = giro(f); print(f"pixel che cambiano: {d[0]}% {d[1]}% | giro {d[2]}% | {d[3]}%  ->", "il giro si chiude" if d[2] <= 1.5 * max(d[0], d[1], d[3]) + .5 else "SI VEDE LO STACCO")
    elif a.scatti:
        for s in f["scene"]:
            if s["n"] in N: o, q = scatti(f, s); print(f"scena {s['n']} {s['nome']}: salti", ", ".join(f"{t:.2f} ({v}% contro {m}%)" for t, v, m in o) or "nessuno", "| quasi fermo", ", ".join(f"{x:.2f}-{y:.2f}" for x, y in q) or "mai")
    elif a.secondi: T = [float(x) for x in a.secondi.split(",")]; print(foglio(quadri([(a.film, t) for t in T], a.processi), [f"{scena_di(f, t)['n']}  {t:.2f}" for t in T], a.esci or f"{FUORI}/{a.film}.png", a.col or min(6, len(T)), a.rid or 1))
    else:
        for n in N:
            s = next(x for x in f["scene"] if x["n"] == n); fr = film.monta(f, film.fotogrammi(f, [n], processi=a.processi)); k = f["fps"]; i0, i1 = round(((a.da or s["da"]) - s["da"]) * k), round(((a.a or s["a"]) - s["da"]) * k); I = range(i0, min(i1, len(fr)), a.passo)
            print(foglio([fr[i] for i in I], [f"{s['da'] + i / k:.2f}" for i in I], a.esci or f"{FUORI}/{a.film}_{n}.png", a.col or 10, a.rid or 2))

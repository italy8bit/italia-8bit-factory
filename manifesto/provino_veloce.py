"""Provino delle voci in un minuto: tutto il film con la voce al suo posto, i sottotitoli e due soli quadri per battuta, presi dalla regia (bocca aperta e bocca chiusa). Niente musica: si ascolta chi parla.
Uso: python3 -m manifesto.provino_veloce nobodys_home [--processi 1] [--animati 7.5] [--esci file.mp4]      (servono regie/<film>.json, anche provvisoria, e regie/<film>_voce.json)
--animati 7.5 = i primi 7,5 secondi sono disegnati in movimento, come nel film (per giudicare l'hook); il resto resta a quadri fermi.
In alto il numero della battuta, cosi' chi ascolta puo' dire "rifai la 8"."""
from __future__ import annotations
import argparse, os
import numpy as np
from . import film, sottotitoli, suono
from .font import scrivi
from .guarda import QUI, quadri


def scelti(f):
    """Per ogni battuta i due secondi da disegnare: dove la bocca di chi parla e' piu' aperta e dove e' piu' chiusa."""
    V = f["_voce"]; k = V["fps"]; out = {}
    for n, b in V["battute"].items():
        i0, i1 = int(b["da"] * k) + 2, max(int(b["a"] * k), int(b["da"] * k) + 5); a = np.array(V["bocca"][b["chi"]]["a"][i0:i1]); out[n] = ((i0 + int(a.argmax())) / k, (i0 + int(a.argmin())) / k)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("film"); ap.add_argument("--processi", type=int, default=1); ap.add_argument("--animati", type=float, default=0); ap.add_argument("--esci"); a = ap.parse_args()
    f = film.carica(a.film); V = f["_voce"]; B = V["battute"]; S = scelti(f); N = list(B); I = quadri([(a.film, t) for n in N for t in S[n]], a.processi, finiti=False); Q = {n: I[2 * i:2 * i + 2] for i, n in enumerate(N)}
    pronte = sottotitoli.prepara(f); k = f["fps"]; vivi = quadri([(a.film, i / k) for i in range(round(a.animati * k))], a.processi, finiti=False) if a.animati else []

    def fila():
        for i in range(round(f["durata"] * k)):
            t = i / k; n = next((n for n in reversed(N) if B[n]["da"] - .12 <= t), N[0]); b = B[n]; parla = b["da"] <= t < b["a"]; im = vivi[i].copy() if i < len(vivi) else Q[n][0 if parla and V["bocca"][b["chi"]]["a"][min(i, len(V["bocca"][b["chi"]]["a"]) - 1)] > 34 else 1].copy()
            film.velo(im, sottotitoli.veli(pronte, t), t); sottotitoli.disegna(im, pronte, t, k); film.firma(im); scrivi(im, f"{n}  {b['chi'].upper()}", 180, 40, 13, 3 if parla else 2, 3, "c", glow=0); yield im
    asc, stanza, _t = suono.recitata(f, a.film); wav = suono.finisci(asc + stanza, os.path.join(film.CACHE, a.film + "_voci.wav")); print(film.esporta(fila(), a.esci or os.path.join(QUI, "..", "output", a.film + "_voci.mp4"), k, wav, 24, 720, "fast"))

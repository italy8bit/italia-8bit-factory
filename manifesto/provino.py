"""Provino delle voci: tutto il film con la voce al suo posto, i sottotitoli e un quadro provvisorio per ogni battuta. Si ascolta prima di dirigere: niente musica, inquadrature e gesti provvisori.
Uso: python3 -m manifesto.provino two_hours [--processi 4] [--esci file.mp4]
I quadri stanno nel copione (regie/<film>_copione.json): "quadri": [{"da": "01" | ["06", "no"] | 57.5, "nota": "cosa succede quando nessuno parla", ...opzioni della scena "quadro" di scene/<scene_js>.js}].
Ognuno comincia un attimo prima della sua battuta, o della sua parola, e dura fino al prossimo. In alto il numero della battuta, cosi' chi ascolta puo' dire "rifai la 8"."""
from __future__ import annotations
import argparse, json, os
import numpy as np
from . import suono
from .film import CACHE, contatto, esporta, monta, opzioni
from .font import scrivi
from .video import QUI, disegna
PRIMA = .05      # il quadro nuovo arriva un attimo prima della voce, quando il sottotitolo di prima si e' gia' spento


def leggi(film):
    """Dal copione e dalla voce alla regia provvisoria: una scena per quadro."""
    C, V = (json.load(open(os.path.join(QUI, "regie", f"{film}_{c}.json"), encoding="utf8")) for c in ("copione", "voce")); B, D = V["battute"], C["durata"]

    def quando(da):
        if isinstance(da, (int, float)): return da
        n, w = da if isinstance(da, list) else (da, None); return (next(p["da"] for p in B[n]["parole"] if p["p"].lower().startswith(w)) if w else B[n]["parole"][0]["da"]) - PRIMA
    T = [0.] + [round(quando(q["da"]) * V["fps"]) / V["fps"] for q in C["quadri"][1:]] + [D]; assert all(b > a for a, b in zip(T, T[1:])), T
    S = [dict(n=i + 1, nome="quadro", da=T[i], a=T[i + 1], testi=[], nota=q.get("nota"), opz={k: v for k, v in q.items() if k not in ("da", "nota")}) for i, q in enumerate(C["quadri"])]
    return C, dict(scene_js=C["scene_js"], durata=D, fps=V["fps"], testi=C.get("testi"), _voce=V, scene=S)


def etichetta(img, f, t):
    """Numero della battuta e chi la dice, in piccolo e fuori dalla zona dei sottotitoli. Quando nessuno parla, la nota del quadro."""
    s = next(s for s in f["scene"] if s["da"] <= t < s["a"]); chi = [f"{int(n)}  {dict(lei='FIAMMA').get(b['chi'], b['chi'].upper())}" for n, b in f["_voce"]["battute"].items() if b["da"] - PRIMA <= t < b["a"] + .4]
    if s["nota"] or chi: scrivi(img, (s["nota"] or chi[-1]).upper(), 180, 58, 13, 2 if s["nota"] else 3, 3, "c", glow=0)


def quadri(f, processi=4, passo=2):
    """Un'immagine ferma per quadro; dove qualcuno parla se ne disegnano 15 al secondo, perche' si muovono viso e bocca. Torna le scene una per volta, a 30 fotogrammi al secondo."""
    J, I = [], []
    for s in f["scene"]:
        i0, i1 = round(s["da"] * f["fps"]), round(s["a"] * f["fps"]); parla = [any(b["e"][i] or b["a"][i] for b in f["_voce"]["bocca"].values()) for i in range(i0, i1)]
        quale = [i // passo * passo if p else -1 for i, p in enumerate(parla)]; T = sorted(set(quale) | {-1}); I.append([T.index(q) for q in quale]); J.append(dict(file=f["scene_js"], nome=s["nome"], tempi=[q / f["fps"] if q >= 0 else -999. for q in T], opz=opzioni(f, s)))
    print(sum(len(j["tempi"]) for j in J), "disegni", flush=True)
    for s, i, (F, _x) in zip(f["scene"], I, disegna(J, processi=processi, grezzi=True)): yield s, F[i][..., :3]


def voce(f, C, film):
    """Solo la voce, col suo posto nello spazio, e un filo di mare 32 dB sotto: le pause si sentono per quello che sono."""
    asc, stanza, tratti = suono.recitata(f, film, C.get("presa")); x = asc + stanza; t = np.arange(len(x)) / suono.SR; parla = np.zeros(len(x), bool)
    for a, b in tratti: parla |= (t >= a) & (t < b)
    liv = lambda y: 10 * np.log10((suono.filtra(y, 180, 9000, 1) ** 2).mean() * 2 + 1e-12); m = suono.onde(f["durata"]); return x + m * 10 ** ((liv(asc[parla]) - 32 - liv(m)) / 20)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("film"); ap.add_argument("--processi", type=int, default=4); ap.add_argument("--esci"); a = ap.parse_args()
    C, f = leggi(a.film); fuori = a.esci or os.path.join(QUI, "clip", a.film + "_voci.mp4"); wav = suono.finisci(voce(f, C, a.film), os.path.join(CACHE, a.film + "_voci.wav")); fr = []
    for s, F in quadri(f, a.processi):
        z = monta(f, {s["n"]: F}); [etichetta(im, f, s["da"] + i / f["fps"]) for i, im in enumerate(z)]; fr += z
    print(esporta(fr, fuori, f["fps"], wav, 24, 720, "fast"), len(fr), "fotogrammi"); print(contatto(fr, fuori[:-4] + "_contatto.png", 30, 15))

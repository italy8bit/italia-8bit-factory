"""Voce provvisoria: per vedere la regia di un copione nuovo prima di registrare, tenendo le battute gia' approvate di un altro film.
Uso: python3 -m manifesto.provvisoria <film>
Le battute con "riusa": "09" prendono voce, parole e bocca vere dal film scritto in "prova" (es. bill_of_rome/09_2); le altre hanno tempi stimati e, al posto della voce, i bip dei vecchi videogiochi (uno per sillaba, un tono per personaggio).
"ritmo": 0.9 nel copione allunga i tempi stimati: le voci vere sono piu' lente dei bip di circa il 12%.
Scrive voci/<film>/NN.wav, voci/<film>/prove/NN.flac (solo quelle vere) e regie/<film>_voce.json, con "provvisorie": [battute da registrare].
Quando le voci sono pronte si lancia voce_studio.py prepara <film>: riscrive tutto con quelle vere, stessi nomi, e la regia le segue da sola."""
from __future__ import annotations
import json, os, re, shutil, sys, wave
import numpy as np
from .regista import QUI, pul, stima
SR, FPS = 48000, 30; NOTE = dict(nonno=150, nipote=460, cesare=250, bruto=190, senatore=110, lisa=330, vincenzo=215, idraulico=250, pittore=135, guardia=115, agente=180, antiquario=155, giudice=95)


def nota(C, chi):
    """Il tono dei bip: quello della scheda del personaggio (compagnia.json), se c'e'."""
    if chi in NOTE: return NOTE[chi]
    S = json.load(open(os.path.join(QUI, "js", "compagnia.json"), encoding="utf8")); nomi = [chi] + [p.get("attore") or n for s in C.get("scene", []) for n, p in s.get("chi", {}).items() if (p.get("voce") or n) == chi]
    return next((S[n]["voce"]["altezza"] for n in nomi if "altezza" in S.get(n, {}).get("voce", {})), 200)


def scrivi(p, y):
    with wave.open(p, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())


def bip(P, da, fine, nota):
    """Un'onda quadra morbida per sillaba."""
    y = np.zeros(int((fine - da) * SR)); k = 0
    for w in P:
        n = max(1, len(re.findall(r"[aeiouy]+", pul(w["p"])))); passo = (w["a"] - w["da"]) / n
        for i in range(n):
            t = np.arange(int(min(.075, passo * .7) * SR)) / SR; f = nota * (1 + .10 * ((k * 5) % 7 - 3) / 3); o = sum(np.sin(2 * np.pi * f * h * t) / h for h in (1, 3, 5)); o *= np.minimum(1, t / .004) * np.minimum(1, (t[-1] - t) / .02); a = int((w["da"] - da + i * passo) * SR); m = min(len(o), len(y) - a); y[a:a + m] += .11 * o[:m]; k += 1
    return y


def morbida(x):
    """La forza della voce sale e scende in un quinto di secondo, come nelle registrazioni: se scatta da zero a cento la testa trema."""
    f = np.hanning(9)[1:-1]; return [int(v) for v in np.round(np.convolve(x, f / f.sum(), "same"))]


def fai(film):
    C = json.load(open(os.path.join(QUI, "regie", film + "_copione.json"), encoding="utf8")); dove = os.path.join(QUI, "voci", film); os.makedirs(dove + "/prove", exist_ok=True); n = int(C["durata"] * FPS); B, M, prima, finte = {}, {}, 0., []
    for b in C["battute"]:
        chi = b["chi"]; m = M.setdefault(chi, {k: [0] * n for k in "ale"}); testo = b["testo"].replace("*", "")
        if b.get("riusa"):
            da_film = b["prova"].split("/")[0]; V = json.load(open(os.path.join(QUI, "regie", da_film + "_voce.json"), encoding="utf8")); v = V["battute"][b["riusa"]]; da = prima + b["dopo"] - (v["parole"][0]["da"] - v["da"]); sposta = da - v["da"]; P = [dict(p=w["p"], da=round(w["da"] + sposta, 3), a=round(w["a"] + sposta, 3)) for w in v["parole"]]; fine = v["a"] + sposta
            shutil.copy(os.path.join(QUI, "voci", da_film, b["riusa"] + ".wav"), f"{dove}/{b['n']}.wav"); shutil.copy(os.path.join(QUI, "voci", da_film, "prove", b["riusa"] + ".flac"), f"{dove}/prove/{b['n']}.flac"); q = V["bocca"][v["chi"]]
            for i in range(max(0, int(da * FPS) - 1), min(n, int(fine * FPS) + 3)):
                x = i / FPS - sposta; j = int(round(x * FPS))
                if v["da"] <= x <= v["a"] + .06 and j < len(q["a"]):
                    for k in "ale": m[k][i] = q[k][j]
        else:
            s = stima(dict(durata=C["durata"], battute=[dict(ritmo=C.get("ritmo", 1)) | b | dict(da=prima + b["dopo"])])); v = s["battute"][b["n"]]; P, da, fine = v["parole"], v["da"], v["a"] + .06; finte.append(b["n"]); scrivi(f"{dove}/{b['n']}.wav", bip(P, da, fine, nota(C, chi)))
            for k in "ale": m[k] = [y or x for x, y in zip(m[k], s["bocca"][chi][k] if k == "a" else morbida(s["bocca"][chi][k]))]
        B[b["n"]] = dict(da=round(da, 3), a=round(fine, 3), chi=chi, testo=testo, testo_segnato=b["testo"], parole=P, scritta=b.get("scritta")); prima = P[-1]["a"]; print(f"{b['n']} {chi:9s} {P[0]['da']:6.2f} -> {prima:6.2f}  {'bip ' if b['n'] in finte else 'vera'}  {testo}")
    json.dump(dict(fps=FPS, battute=B, bocca=M, provvisorie=finte), open(os.path.join(QUI, "regie", film + "_voce.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":")); print("da registrare:", ", ".join(finte))


if __name__ == "__main__": fai(sys.argv[1])

"""Voci di "The history of pizza" (90 s, Giulio 14/12: "90 s, testo intero") con Kokoro (gratuito, locale).

Alex = `am_michael` (come "Who is Alex Donghi?"), Spicchio = `af_nicole` (approvata il 14/12).
Le battute si mettono una dopo l'altra; i momenti senza voce (la nave, il fischio, l'IMPACT) hanno durata fissa,
le pause fra le battute si allargano o stringono tutte insieme finché l'ultima battuta finisce a FINE.
Il montaggio (tools/proof_storia_pizza.py) legge i tempi veri da pezzi.json: ogni stacco è legato a una battuta.

  /home/user/voci/.venv/bin/python tools/voce_storia_pizza.py
    -> audio/voice/storia_pizza/{voce,alex,spicchio}.wav + pezzi.json
"""
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
MOD = Path("/home/user/voci")
SR = 24000
DUR = 96.0
FINE = 94.95                     # l'ultima parola ("Capisci?") finisce qui; poi occhiolino e dolly out (loop)
INIZIO = 0.55                    # la camera atterra, Spicchio parla
VEL = {"A": 1.1, "S": 1.0}       # Alex un filo svelto (ritmo da short), Spicchio a 1,0 come nel campione approvato

# (id, chi, testo, lingua, pausa prima in s). chi "-" = momento senza voce (solo durata).
# I numeri sono scritti in lettere: Kokoro li legge meglio e più veloce.
PEZZI = [                        # testo v3 (Giulio 15/12): 5 storie raccontate per intero, niente mappa, "Booooh"
    ("hook", "S", "So... Italians love pineapple on pizza too, right?", "en", 0.0),
    ("shock", "-", "", "", 0.7),                       # punch-in, baffi su, pausa comica
    ("sit", "A", "Sit down. Here's the real story.", "en", 0.0),
    ("y997", "A", "Year nine ninety-seven. Gaeta, a town near Naples.", "en", 1.2),    # whip-pan + discesa su Gaeta
    ("word", "A", "The oldest written 'pizza' we know of? It's in a rent contract.", "en", 0.6),
    ("rent", "A", "Part of the rent? Twelve pizzas, at Christmas and at Easter.", "en", 0.6),
    ("worth", "S", "I was worth a rent?!", "en", 0.45),
    ("tip", "A", "First delivery in history. No tip.", "en", 0.35),
    ("naples", "A", "Centuries later, in Naples, pizza is cheap street food for the poor.", "en", 1.2),
    ("tomato", "A", "And the tomato? It arrived from the Americas.", "en", 0.6),
    ("foreign", "S", "Wait... tomato is a foreigner?", "en", 0.45),
    ("moving", "A", "...Moving on.", "en", 0.4),
    ("y1889", "A", "Naples, eighteen eighty-nine. Queen Margherita visits the city.", "en", 1.2),
    ("esposito", "A", "Pizza maker Raffaele Esposito bakes her a pizza like the Italian flag:", "en", 0.6),
    ("colori", "A", "red tomato, white mozzarella, green basil.", "en", 0.4),
    ("marg", "A", "The queen loves it. So they call it... Margherita.", "en", 0.6),
    ("proof", "A", "The proof? A thank-you letter from the royal palace.", "en", 0.6),
    ("fake", "A", "But historians say that letter is probably fake.", "en", 0.5),
    ("earlier", "A", "And that pizza existed decades earlier.", "en", 0.4),
    ("who", "S", "So who wrote the letter?", "en", 0.45),
    ("bo", "A", "Booooh.", "it", 0.35),
    ("andpine", "S", "And pineapple pizza?", "en", 1.0),
    ("hawaii", "A", "Not from Hawaii. Not from Italy. It's...", "en", 0.5),
    ("canadian", "A", "CANADIAN.", "en", 0.4),                       # IMPACT
    ("impact", "-", "", "", 0.6),
    ("y1962", "A", "Canada, nineteen sixty-two. A Greek-born cook puts canned pineapple on a pizza.", "en", 0.3),
    ("brand", "A", "Why 'Hawaiian'? That was the brand name on the can.", "en", 0.5),
    ("unesco", "A", "In twenty seventeen, UNESCO made the art of the Neapolitan pizza maker world heritage.", "en", 1.2),
    ("hands", "A", "Not the pizza. The hands that make it.", "en", 0.6),
    ("pine", "S", "So... pineapple?", "en", 0.7),
    ("onpizza", "A", "Pineapple on pizza?", "en", 0.4),
    ("follia", "A", "Follia.", "it", 0.3),
    ("cta", "A", "And you? Pineapple on pizza... yes or no? Tell me in the comments.", "en", 0.5),
    ("capisci", "A", "Capisci?", "it", 0.4),
]


def pulisci(s, soglia=0.01):
    a = np.abs(s)
    idx = np.nonzero(a > soglia * max(1e-6, a.max()))[0]
    if not len(idx):
        return s
    return s[max(0, idx[0] - int(0.01 * SR)):idx[-1] + int(0.03 * SR)]


def sintesi():
    from kokoro_onnx import Kokoro
    K = Kokoro(str(MOD / "kokoro-v1.0.onnx"), str(MOD / "voices-v1.0.bin"))
    out = {}
    for pid, chi, testo, lang, _ in PEZZI:
        if chi == "-":
            continue
        voce = "am_michael" if chi == "A" else "af_nicole"
        if pid == "bo":                                # "Booooh" lungo e strascicato (Giulio 14/12)
            s, _ = K.create(testo, voice=voce, speed=0.55, lang="it")
        elif lang == "it":
            s, _ = K.create(testo, voice=voce, speed=VEL[chi] * 0.95, lang="it")
        else:
            s, _ = K.create(testo, voice=voce, speed=VEL[chi], lang="en-us")
        s = pulisci(np.asarray(s, np.float32))
        if pid == "capisci":
            s *= 0.8                                   # "Capisci?" più basso, complice
        out[pid] = s
    return out


BLOCCA_FINO_A = None             # 15/12 sera: testo finale rivisto, si reimpagina tutto


def impagina(suoni):
    """Mette i pezzi in fila e allarga le pause finché l'ultimo finisce a FINE. I pezzi fino a BLOCCA_FINO_A tengono
    i tempi di pezzi.json; si stringono o allargano solo le pause dopo."""
    vecchio = ROOT / "audio" / "voice" / "storia_pizza" / "pezzi.json"
    if BLOCCA_FINO_A and vecchio.exists():
        V = {p["id"]: p for p in json.loads(vecchio.read_text())["pezzi"]}
        ids = [p[0] for p in PEZZI]
        n = ids.index(BLOCCA_FINO_A) + 1
        info = [dict(V[i]) for i in ids[:n]]
        resto = PEZZI[n:]
        dur = {p[0]: (len(suoni[p[0]]) / SR if p[1] != "-" else 0.0) for p in resto}
        hold = sum(p[4] for p in resto if p[1] == "-")
        el = sum(p[4] for p in resto if p[1] != "-")
        t = info[-1]["fine"]
        k = (FINE - t - sum(dur.values()) - hold) / el
        if k < 0.75:
            print(f"ATTENZIONE: pause strette (x{k:.2f})")
        for pid, chi, testo, lang, g in resto:
            t += g if chi == "-" else g * k
            info.append({"id": pid, "chi": chi, "testo": testo, "inizio": round(t, 3), "fine": round(t + dur[pid], 3)})
            t += dur[pid]
        return info, k
    dur = {p[0]: (len(suoni[p[0]]) / SR if p[1] != "-" else 0.0) for p in PEZZI}
    base_d = {p[0]: (p[4] if p[1] != "-" else 0.0) for p in PEZZI}
    hold = {p[0]: (p[4] if p[1] == "-" else 0.0) for p in PEZZI}
    parlato = sum(dur.values())
    elastico = sum(base_d.values())             # i momenti senza voce hanno durata fissa
    k = (FINE - INIZIO - parlato - sum(hold.values())) / elastico
    if k < 0.75:
        print(f"ATTENZIONE: pause strette (x{k:.2f})")
    t, info = INIZIO, []
    for pid, chi, testo, lang, g in PEZZI:
        t += g if chi == "-" else g * k
        info.append({"id": pid, "chi": chi, "testo": testo, "inizio": round(t, 3), "fine": round(t + dur[pid], 3)})
        t += dur[pid]
    return info, k


def fx(src, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af",
                    "highpass=f=80,equalizer=f=160:t=q:w=1:g=2,equalizer=f=2800:t=q:w=1.2:g=3,"
                    "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-2:LRA=7",
                    "-ar", "48000", str(dst)], check=True)


def main():
    suoni = sintesi()
    info, k = impagina(suoni)
    d = ROOT / "audio" / "voice" / "storia_pizza"
    d.mkdir(parents=True, exist_ok=True)
    tracce = {"A": np.zeros(int(DUR * SR), np.float32), "S": np.zeros(int(DUR * SR), np.float32)}
    for x in info:
        if x["chi"] == "-":
            continue
        s = suoni[x["id"]]
        i = int(x["inizio"] * SR)
        tracce[x["chi"]][i:i + len(s)] += s
    # le due voci con lo stesso livello di picco, poi la stessa catena
    for chi, nome in (("A", "alex"), ("S", "spicchio")):
        s = tracce[chi]
        s = s / max(1e-6, np.abs(s).max()) * 0.8
        raw = d / f"_{nome}_raw.wav"
        sf.write(raw, s, SR)
        fx(raw, d / f"{nome}.wav")
        raw.unlink()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(d / "alex.wav"), "-i", str(d / "spicchio.wav"),
                    "-filter_complex", "amix=inputs=2:normalize=0", "-ar", "48000", str(d / "voce.wav")], check=True)
    (d / "pezzi.json").write_text(json.dumps({"pause_x": round(k, 3), "pezzi": info}, indent=1, ensure_ascii=False))
    for x in info:
        print(f"{x['inizio']:6.2f}-{x['fine']:6.2f} {x['chi']} {x['testo'] or '[' + x['id'] + ']'}")
    print("pause x", round(k, 2))


if __name__ == "__main__":
    main()

"""Voce del copione di Leonardo (PROVA): misura i tempi veri e fa ascoltare il testo. Scene 2-7 (l'intro è fissa, 7 s).
  /home/user/voci/.venv/bin/python -m serie.artisti.copione_leonardo  -> audio/voice/artisti/leonardo_copione.wav + .json
Le parole italiane sono tra graffe, in fonemi italiani: {scritto|fonemi}.
"""
import json
import re

import numpy as np
import soundfile as sf

from serie.artisti.voce import ARTISTI, MOD, OUT, SR, VOCE

# (scena, inizio, fine, [battute])
SCENE = [
    (2, 7, 16, ["Leonardo was born in 1452, near {Vinci|vˈintʃi}, Tuscany.", "His parents weren't married.",
                "And {da Vinci|da vˈintʃi}? It just means... from {Vinci|vˈintʃi}."]),
    (3, 16, 24, ["As a teenager, he joined {Verrocchio's|verˈɔkːjoz} workshop in Florence.", "He never married. No known children.",
                 "His great love? Curiosity."]),
    (4, 24, 33, ["Then he wrote to the ruler of Milan, asking for a job.", "Bridges! Cannons! War machines!",
                 "And near the end... oh, I can also paint."]),
    (5, 33, 41, ["He worked for years on a giant horse.", "The bronze became cannons.", "The clay model? Target practice, for the French."]),
    (6, 41, 47, ["How do you spot a Leonardo? {Sfumato|sfumˈato}.", "Soft shadows, no hard lines. Like smoke."]),
    (7, 47, 56, ["His masterpiece? The Mona Lisa. He never delivered it.", "He took it to France. Now it's in the Louvre.",
                 "Italians are totally over it."]),
    (8, 56, 63, ["He died in France in 1519, at 67.", "A few paintings. Thousands of pages of ideas."]),
    (9, 63, 70, ["Follow 8-bit Italy for the next legendary Italian artist.", "Trust me... we've got a lot of history to cover!",
                 "{Capisci?|kapˈiʃʃi?}"]),
]
PAUSA = 0.28


def scritto(s):
    return re.sub(r"\{([^|]*)\|[^}]*\}", r"\1", s)


def fonemi(K, s):
    out = ""
    for k, q in enumerate(re.split(r"\{[^|]*\|([^}]*)\}", s)):
        if k % 2:
            out += " " + q
        elif q.strip():
            if re.fullmatch(r"[\s.,!?]+", q):
                out += q.strip()
            else:
                testa = re.match(r"\s*([.,!?]*)", q).group(1)
                out += testa + " " + K.tokenizer.phonemize(q.strip().lstrip(".,!?").strip(), "en-us")
    return re.sub(r"\s+", " ", out).strip()


def main(chi="leonardo", SCENE=SCENE):
    from kokoro_onnx import Kokoro
    K = Kokoro(str(MOD / "kokoro-v1.0.onnx"), str(MOD / "voices-v1.0.bin"))
    dur = SCENE[-1][2]
    tr, info = np.zeros(dur * SR, np.float32), []
    for n, a, b, righe in SCENE:
        v = 1.05
        while True:
            pezzi = []
            for r in righe:
                s, _ = K.create(fonemi(K, r), voice=VOCE, speed=v, lang="en-us", is_phonemes=True)
                i = np.nonzero(np.abs(s) > .003 * np.abs(s).max())[0]
                pezzi.append(s[max(0, i[0] - 500):i[-1] + 700])
            tot = sum(len(p) for p in pezzi) / SR + PAUSA * (len(pezzi) - 1)
            if tot <= b - a - .5 or v >= 1.35:
                break
            v += .05
        t = a + .25
        for r, p in zip(righe, pezzi):
            i = int(t * SR)
            tr[i:i + len(p)] += p[:len(tr) - i]
            info.append({"scena": n, "testo": scritto(r), "inizio": round(t, 2), "fine": round(t + len(p) / SR, 2)})
            t += len(p) / SR + PAUSA
        print(f"scena {n}: {a}-{b}s parlato {tot:.1f}/{b - a} vel {v:.2f}", "SFORA" if tot > b - a - .3 else "")
    intro, sr = sf.read(OUT / f"intro_{chi}.wav")
    q = intro if intro.ndim == 1 else intro.mean(1)
    q = np.interp(np.arange(int(7 * SR)) / SR, np.arange(len(q)) / sr, q).astype(np.float32)
    rms = lambda x: np.sqrt((x[np.abs(x) > .01] ** 2).mean())
    tr[:7 * SR] = q * rms(tr) / rms(q)
    sf.write(OUT / f"{chi}_copione.wav", tr / np.abs(tr).max() * .85, SR)
    (OUT / f"{chi}_copione.json").write_text(json.dumps({"voce": VOCE, "durata": dur, "pezzi": info}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

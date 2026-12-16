"""CERCHIO PARLANTE (approvato da Giulio il 16/12/2026, Bibbia 5.4.1): livello grafico per ogni scena parlata in cui
chi parla non si vede (mappe, navi lontane...). Cerchio bianco col bordo a pixel (blu Alex, rosso Spicchio); dentro,
il personaggio a mezzo busto che parla (bocca a tempo con la voce, piccolo respiro); accanto un fumetto con la frase.
Solo nelle zone safe (in basso o in alto, ancorato a sinistra o destra), mai sopra Alex: `scegli()` + `cerchio()`.

    python3 -m engine.gfx.cerchio_parlante        -> output/columbus/07_prova_cerchio.png (forme a confronto)
                                            output/columbus/07_prova_cerchio.mp4 (4 s, Alex che parla nel cerchio)
"""
from __future__ import annotations

import os
import sys
import textwrap

import numpy as np
from PIL import Image, ImageDraw

from characters import alex_anim as AA
from characters import alex_costumi as AC
from characters import lupo_luce as LU
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.gfx import font
from engine.gfx import hud_v2 as HV

W, H = 360, 640
PAL = B.palette("notte", eyes="verde")
OUT = "output/columbus"

# colori: bianco caldo dentro, blu di Alex fuori (scuro + riga chiara interna = bordo "a due toni" da gioco 8 bit)
BIANCO = (250, 247, 240)
BLU_SCURO = (22, 34, 86)
BLU = (52, 104, 214)
AZZURRO = (150, 196, 255)
INCHIOSTRO = (22, 26, 44)
OMBRA = (8, 12, 30)
ROSSO_SCURO = (104, 18, 22)                                  # Spicchio: bordo rosso pomodoro a due toni
ROSSO = (214, 52, 40)
BORDI = {"alex": (BLU_SCURO, BLU), "spicchio": (ROSSO_SCURO, ROSSO)}
POS = (70, 430, 52)                                          # variante A approvata (Giulio, 16/12)


def anello(fr, cx, cy, r, stile="doppio", bordo=(BLU_SCURO, BLU)):
    """Cerchio a pixel: ombra, bordo blu scuro, riga blu, interno bianco. Restituisce la maschera dell'interno."""
    yy, xx = np.ogrid[:H, :W]
    d2 = (xx - cx) ** 2 + (yy - cy) ** 2
    d2o = (xx - cx - 2) ** 2 + (yy - cy - 3) ** 2
    fr[d2o <= (r + 3) ** 2] = (fr[d2o <= (r + 3) ** 2] * 0.45 + np.array(OMBRA) * 0.55).astype(np.uint8)   # ombra
    if stile == "doppio":
        fr[d2 <= (r + 3) ** 2] = bordo[0]
        fr[d2 <= (r + 1) ** 2] = bordo[1]
        fr[d2 <= (r - 1) ** 2] = BIANCO
    else:                                                   # bordo singolo, più semplice
        fr[d2 <= (r + 3) ** 2] = BLU
        fr[d2 <= r ** 2] = BIANCO
    return d2 <= (r - 1) ** 2


def alex_dentro(fr, cx, cy, r, i, talk=0, expr="sicuro", vista="davanti"):
    """Alex a mezzo busto nel cerchio: testa al centro, spalle che escono dal basso (tagliate dal cerchio)."""
    dentro = anello(fr, cx, cy, r, ANELLO)
    k = (2 * r) / 132.0
    g = int(cy + 0.9 * r + 66 * k)                       # piedi sotto il cerchio: si vede da metà busto in su
    resp = 1 if (i // 15) % 2 else 0                       # respiro: su in un battito, giù in un battito
    F = B.Fig(W, H, PAL)
    F.rgb[:] = fr
    F.alpha[:] = False
    AC.draw(F, cx, g - resp, k, vista, expr=expr, posa=AA.posa(vista, i, k), opzioni={"talk": talk} if talk else None)
    al = LU.grade(F.rgb, F.alpha, "giorno")
    fr[dentro] = al[dentro]
    return fr


def fumetto(fr, testo, cx, cy, r, lato="destra", y=None, bordo=BLU_SCURO, x=None):
    """Fumetto bianco con bordo blu, coda a gradini verso il cerchio, testo SANS scuro (parole chiave in arancio)."""
    righe = textwrap.wrap(testo.replace("*", "\x01"), 22)
    righe = [s.replace("\x01", "*") for s in righe]
    for n, s in enumerate(righe):                           # parola chiave spezzata a capo: chiudi e riapri
        if s.count("*") % 2:
            righe[n] = s + "*"
            if n + 1 < len(righe):
                righe[n + 1] = "*" + righe[n + 1]
    lw = max(HV.measure(s) for s in righe)
    bw, bh = lw + 14, 12 * len(righe) + 9
    if lato == "destra":
        x0 = min(W - bw - 6, cx + r + 10)
    else:
        x0 = max(6, cx - r - 10 - bw)
    if x is not None:
        x0 = x
    y0 = (cy - r - 4) if y is None else y
    # coda: tre gradini dal fumetto verso il cerchio
    tx = x0 if lato == "destra" else x0 + bw
    sg = -1 if lato == "destra" else 1
    for q in range(4):
        yy = y0 + bh - 6 + q * 2
        xa = tx + sg * (q * 3)
        fr[yy:yy + 3, min(xa, xa - sg * 8):max(xa, xa - sg * 8)] = bordo
    for q in range(3):
        yy = y0 + bh - 5 + q * 2
        xa = tx + sg * (q * 3)
        fr[yy:yy + 2, min(xa, xa - sg * 6) + 1:max(xa, xa - sg * 6) - 1] = BIANCO
    fr[y0 + 3:y0 + bh + 3, x0 + 2:x0 + bw + 2] = (fr[y0 + 3:y0 + bh + 3, x0 + 2:x0 + bw + 2] * 0.45 + np.array(OMBRA) * 0.55).astype(np.uint8)
    fr[y0:y0 + bh, x0:x0 + bw] = bordo
    fr[y0 + 2:y0 + bh - 2, x0 + 2:x0 + bw - 2] = BIANCO
    fr[y0, x0], fr[y0, x0 + bw - 1], fr[y0 + bh - 1, x0], fr[y0 + bh - 1, x0 + bw - 1] = [fr[y0 + 5, x0 - 1]] * 4 if x0 else [bordo] * 4
    for n, s in enumerate(righe):
        HV.text(fr, s, x0 + 7, y0 + 5 + 12 * n, col=INCHIOSTRO, shadow=False)
    return fr


ANELLO = "doppio"


def spicchio_dentro(fr, cx, cy, r, i, talk=None, expr="furba"):
    """Spicchio nel cerchio (bordo rosso): cornicione in alto, faccia al centro, punta tagliata dal cerchio."""
    from characters import npc_base as NB
    from characters import spicchio as SP
    dentro = anello(fr, cx, cy, r, "doppio", BORDI["spicchio"])
    k = (2 * r) / 40.0
    resp = 1 if (i // 15) % 2 else 0
    top = cy - r + 8 - resp
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    SP.draw(F, cx, int(top + SP.H_TOT * k), k, expr=expr, pose="riposo", vista="davanti", ombra=False, talk=talk)
    fr[dentro] = F.rgb[dentro]
    return fr


# posti del cerchio (Giulio, 16/12): dentro il riquadro x 50..310, y 70..470 nativi, staccati dai bordi (i social a
# volte tagliano i lati e la parte alta); in basso o in alto, a sinistra o a destra. Mai sopra Alex: scegli().
R_SAFE = 48
POSTI = {("basso", "sinistra"): (102, 412), ("basso", "destra"): (W - 102, 412),
         ("alto", "sinistra"): (102, 122), ("alto", "destra"): (W - 102, 122)}
ORDINE = [("basso", "sinistra"), ("basso", "destra"), ("alto", "sinistra"), ("alto", "destra")]


def righe_fumetto(testo):
    righe = textwrap.wrap(testo.replace("*", "\x01"), 22)
    return [s.replace("\x01", "*") for s in righe]


def ingombro(posto, testo):
    """Maschera (H, W) di cerchio + fumetto nel posto dato: serve a scegliere un posto che non copre i personaggi."""
    cx, cy = POSTI[posto]
    r = R_SAFE + 3
    yy, xx = np.ogrid[:H, :W]
    m = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    if testo:
        x0, y0, bw, bh = box_fumetto(testo, cx, cy, R_SAFE, posto)
        m = m.copy()
        m[max(0, y0 - 2):y0 + bh + 5, max(0, x0 - 10):x0 + bw + 10] = True
    return m


def box_fumetto(testo, cx, cy, r, posto):
    righe = righe_fumetto(testo)
    bw, bh = max(HV.measure(s) for s in righe) + 14, 12 * len(righe) + 9
    if posto[1] == "sinistra":
        x0 = min(W - bw - 6, cx + r + 10)
    else:
        x0 = max(6, cx - r - 10 - bw)
    y0 = cy - r + 6
    return x0, y0, bw, bh


def scegli(testo, sagoma):
    """Primo posto (basso sx, basso dx, alto sx, alto dx) che non tocca la sagoma dei personaggi; se tutti la toccano,
    quello che la tocca meno. sagoma: maschera (H, W) di Alex/Spicchio/NPC durante tutta la battuta."""
    best = None
    for posto in ORDINE:
        n = int(np.count_nonzero(ingombro(posto, testo) & sagoma)) if sagoma is not None else 0
        if n == 0:
            return posto
        if best is None or n < best[0]:
            best = (n, posto)
    return best[1]


def cerchio(fr, chi, i, testo, talk=0, expr=None, pop=0, posto=("basso", "sinistra")):
    """Cerchio del personaggio che parla e non si vede (Alex blu, Spicchio rosso) + fumetto con la frase,
    sempre in una zona safe (posto). pop: fotogrammi dall'entrata (0, 1 = un poco più grande: piccolo rimbalzo)."""
    cx, cy = POSTI[posto]
    r = R_SAFE + (3 if pop == 0 else 1 if pop == 1 else 0)
    if chi == "spicchio":
        spicchio_dentro(fr, cx, cy, r, i, talk=talk or None, expr=expr or "furba")
    else:
        alex_dentro(fr, cx, cy, r, i, talk=talk, expr=expr or "sicuro")
    if testo:
        x0, y0, _, _ = box_fumetto(testo, cx, cy, R_SAFE, posto)
        fumetto(fr, testo, cx, cy, R_SAFE, "destra" if posto[1] == "sinistra" else "sinistra", y=y0,
                bordo=BORDI[chi][0], x=x0)
    return fr


def varianti():
    bg = np.asarray(Image.open("/tmp/claude-0/s/922544198023/scratchpad/cerchio/bg_17.png").convert("RGB"))
    bg2 = np.asarray(Image.open("/tmp/claude-0/s/922544198023/scratchpad/cerchio/bg_33.png").convert("RGB"))
    frase = "But he needed a *sponsor* for his big idea."
    tiles = []
    global ANELLO
    for nome, base, (cx, cy, r), lato, an, expr in (
            ("A  BASSO A SINISTRA, r 52", bg, (70, 430, 52), "destra", "doppio", "sicuro"),
            ("B  GRANDE, r 66", bg, (86, 410, 66), "destra", "doppio", "capisci"),
            ("C  BORDO SINGOLO", bg2, (70, 430, 52), "destra", "singolo", "sorriso vero"),
            ("D  IN ALTO A DESTRA", bg2, (288, 230, 52), "sinistra", "doppio", "sicuro")):
        ANELLO = an
        fr = base.copy()
        alex_dentro(fr, cx, cy, r, 7, talk=2, expr=expr)
        fumetto(fr, frase, cx, cy, r, lato)
        sub = "But he needed a *sponsor* for his big idea."
        HV.text(fr, sub, (W - HV.measure(sub)) // 2, 550)
        HV.text(fr, "@8bititaly", 12, 622)
        tiles.append((nome, Image.fromarray(fr)))
    ANELLO = "doppio"
    sh = Image.new("RGB", (len(tiles) * 368 - 8, 662), (20, 16, 24))
    d = ImageDraw.Draw(sh)
    for n, (lab, im) in enumerate(tiles):
        sh.paste(im, (n * 368, 22))
        d.text((n * 368 + 4, 5), lab, fill=(240, 230, 210))
    sh = sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST)
    sh.save(os.path.join(OUT, "07_prova_cerchio.png"))
    print(os.path.join(OUT, "07_prova_cerchio.png"))


def clip():
    """4 s su una mappa: Alex parla nel cerchio con la voce vera (battuta "sponsor" + "Nope. Spain!")."""
    import json
    import subprocess
    import wave
    from engine.video import VideoWriter
    bg = np.asarray(Image.open("/tmp/claude-0/s/922544198023/scratchpad/cerchio/bg_17.png").convert("RGB"))
    vox = json.load(open("audio/voice/columbus_v2/pezzi.json"))["pezzi"]
    t0, t1 = vox[7]["inizio"] - 0.3, vox[7]["fine"] + 0.6
    with wave.open("audio/voice/columbus_v2/voce.wav") as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, ch).mean(1) / 32768
    hop = sr // 30
    n = int((t1 - t0) * 30)
    env = np.array([np.sqrt(np.mean(x[int((t0 + j / 30) * sr):int((t0 + j / 30) * sr) + hop] ** 2)) for j in range(n)])
    ref = np.percentile(env[env > 1e-4], 90)
    lv = np.where(env < 0.12 * ref, 0, np.where(env < 0.5 * ref, 1, 2))
    lv[1::2] = lv[0::2][:len(lv[1::2])]
    au = "/tmp/claude-0/s/922544198023/scratchpad/cerchio/a.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(t1 - t0), "-i", "audio/voice/columbus_v2/voce.wav",
                    "-ar", "48000", "-ac", "2", au], check=True)
    out = os.path.join(OUT, "07_prova_cerchio.mp4")
    wr = VideoWriter(out, 30, au, t1 - t0, size=(W, H), scale=3)
    frase = vox[7]["testo"]
    for j in range(n):
        fr = bg.copy()
        alex_dentro(fr, 70, 430, 52, j, talk=int(lv[j]), expr="sicuro")
        u = j / 30
        if u >= 0.25:
            fumetto(fr, frase, 70, 430, 52, "destra")
        HV.text(fr, frase, (W - HV.measure(frase)) // 2, 550)
        HV.text(fr, "@8bititaly", 12, 622)
        wr.write(fr)
    wr.close()
    print(out)


if __name__ == "__main__":
    varianti()
    if "--no-clip" not in sys.argv:
        clip()

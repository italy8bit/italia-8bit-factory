"""VIDEO "Made in Italy, one brand per region" (30 s, verticale, inglese, senza Alex): mappa 3D + loghi + voce + musica.

Stesso ritmo e stessa grafica dello storyboard approvato l'11/12/2026 (tools/storyboard_made_in_italy.py,
videos/made_in_italy_storyboard.md), ma la mappa è quella 3D (world/places/italia_mappa.js: rilievo vero, inclinazione
10 gradi). Ogni fotogramma: 2 passaggi three.js a 720x1280 (colori + numero della regione) -> 360x640 nativi ->
palette fissa di 56 colori con dithering fisso sullo schermo -> oro delle regioni, confini crema, tricolore ->
loghi ancorati alla mappa (livello separato, fuori palette, posizione proiettata dalla camera 3D) -> HUD -> 3x.

Uso:
  python3 -m tools.video_made_in_italy proof [da a]   -> output/made_in_italy/proof.mp4 (default 0-6 s) + contatto
  python3 -m tools.video_made_in_italy audio          -> solo la traccia audio (output/made_in_italy/audio.wav)
  python3 -m tools.video_made_in_italy full           -> output/made_in_italy/made_in_italy.mp4 (solo dopo l'ok al proof)
Voce: VOCE qui sotto (cartella audio/voice/made_in_italy_<voce>, da tools/voce_made_in_italy.py).
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys

import numpy as np

from engine import web3d
from engine.audio import song_made_in_italy as SONG
from engine.audio import synth as S
from tools import italia_mappa_sheet as M
from tools import loghi_sheet as L
from tools import storyboard_made_in_italy as SB

ROOT = M.ROOT
OUT = os.path.join(ROOT, "output", "made_in_italy")
NW, NH = 360, 640
RW, RH = 720, 1280                # render 3D a 2x, poi media 2x2
FPS, DUR = 30, 30.0
NF = int(FPS * DUR)
HS = 0.009                        # come in italia_mappa.js: unità per metro
VOCE = os.environ.get("VOCE", "af_heart")

# ---------------------------------------------------------------- tempi (fotogrammi)
DURATA = {k: 30 for k in range(1, 21)}
DURATA.update({2: 60, 8: 60, 19: 60})
INIZIO = {}
_f = 60
for _k in range(1, 21):
    INIZIO[_k] = _f
    _f += DURATA[_k]
FINE_REGIONI = _f                 # 750 = 25,0 s
PAYOFF, OPEN, RACCORDO, CHIUSO = 750, 795, 855, 890
MOSSA = {k: 10 for k in range(1, 20)}
MOSSA.update({6: 8, 19: 16})      # whip-pan verso la Liguria; pan lungo sul Tirreno verso la Sardegna


def liscio(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def centro(v):
    """(x0, y0, ppn) dello storyboard -> (cx, cy, ppn): punto della mappa a x 180, y 300 nativi."""
    x0, y0, p = v
    return (x0 + NW / 2 * p, y0 + SB.CENTRO_Y * p, p)


def tra(a, b, u):
    u = liscio(u)
    z = math.exp(math.log(a[2]) * (1 - u) + math.log(b[2]) * u)
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z)


class Regia:
    def __init__(self, W):
        self.W = W
        self.P = centro(W.vista_piena())
        self.R = {k: centro(W.vista_regione(k)) for k in range(1, 21)}

    def vista_ferma(self, k, g):
        v = self.R[k]
        if k == 8:                                    # Ferrari: piccolo push-in sul logo nel secondo secondo
            z = 1 + 0.1 * liscio((g - 25) / 25)
            v = (v[0], v[1], v[2] / z)
        return v

    def camera(self, f):
        if f < 30:
            return self.P
        if f < 60:
            return tra(self.P, self.R[1], (f - 30) / 30)
        if f < FINE_REGIONI:
            k = max(k for k in INIZIO if INIZIO[k] <= f)
            g = f - INIZIO[k]
            d, m = DURATA[k], MOSSA.get(k, 0)
            if k < 20 and g >= d - m:
                return tra(self.vista_ferma(k, d - m), self.R[k + 1], (g - (d - m) + 1) / m)
            return self.vista_ferma(k, g)
        if f < PAYOFF + 30:
            return tra(self.R[20], self.P, (f - PAYOFF) / 30)
        return self.P

    def stato(self, f):
        """Cosa c'è sulla mappa al fotogramma f."""
        s = dict(accese=(), corrente=None, fase=1.0, loghi=[], tricolore=0.0, confini=True, spegni=0.0,
                 contatore=None)
        if f < 60:
            s["tricolore"] = 1.0 if f < 30 else 1 - liscio((f - 30) / 20)
            s["confini"] = f >= 40
            return s
        if f < FINE_REGIONI:
            k = max(k for k in INIZIO if INIZIO[k] <= f)
            g = f - INIZIO[k]
            s["accese"], s["corrente"], s["fase"] = range(1, k), k, SB.fase_regione(g)
            s["loghi"] = [(j, 1.0) for j in range(1, k)]
            if g >= 8:
                s["loghi"].append((k, SB.pop_scala(g)))
                s["contatore"] = k
            else:
                s["contatore"] = k - 1 if k > 1 else None
            return s
        s["accese"] = range(1, 21)
        s["loghi"] = [(j, 1.0) for j in range(1, 21)]
        if f >= RACCORDO:                             # loghi e oro si spengono a dithering, torna il tricolore
            u = 1.0 if f >= CHIUSO else liscio((f - RACCORDO) / (CHIUSO - RACCORDO))
            s["spegni"], s["tricolore"] = u, u
            s["loghi"] = [(j, 1.0) for j in range(1, 21) if (j * 7 % 20) / 20 >= u]
            s["confini"] = u < 0.5
        return s


# ---------------------------------------------------------------- voce e testi
def battute():
    d = os.path.join(ROOT, "audio", "voice", f"made_in_italy_{VOCE}")
    meta = {m["id"]: m for m in json.load(open(os.path.join(d, "lines.json")))}
    t = {"intro": 0.12, "intro2": 1.05, "out1": 25.3, "out2": 26.6}
    for k in range(1, 21):
        t[f"b{k:02d}"] = (INIZIO[k] + 9) / FPS
    out = []
    for lid, m in meta.items():
        out.append(dict(id=lid, t=t[lid], dur=m["dur"], text=m["text"], wav=os.path.join(d, f"{lid}.wav")))
    return sorted(out, key=lambda b: b["t"])


def chiave(testo):
    """Prima parola (la marca) in arancio: '*Ferrero*. Yes, the Nutella guys.'"""
    if testo.startswith(("Made in", "One brand", "How many", "Comment")):
        return {"Made in Italy.": "*Made in Italy.*", "One brand per region.": "One brand per *region*.",
                "How many did you know?": "How many did you *know*?",
                "Comment your score out of twenty.": "Comment your *score* out of 20."}[testo]
    marca, _, resto = testo.partition(".")
    return f"*{marca}*." + resto


def sottotitolo(f):
    t = f / FPS
    if f >= CHIUSO - 20 or f < 30:
        return "*Made in Italy.*"
    if f < 60:
        return "One brand per *region*."
    if f < FINE_REGIONI:
        k = max(k for k in INIZIO if INIZIO[k] <= f)
        if f - INIZIO[k] < 8:
            return None
        return chiave(next(b["text"] for b in battute_cache() if b["id"] == f"b{k:02d}"))
    if t < 26.5:
        return "How many did you *know*?" if t >= 25.3 else None
    if f < RACCORDO:
        return "Comment your *score* out of 20."
    return None


_BC = None


def battute_cache():
    global _BC
    if _BC is None:
        _BC = battute()
    return _BC


def titoli(f):
    if f < 30 or f >= CHIUSO - 20:
        return [(102, "MADE IN", "cream", 1), (126, "ITALY", "gold", 2)], False
    if f < 45:
        return [(102, "MADE IN", "cream", 1)], False
    if PAYOFF + 15 <= f < OPEN:
        return [(102, "HOW MANY DID YOU KNOW?", "gold", 1)], True
    if OPEN <= f < RACCORDO:
        return [(102, "COMMENT YOUR SCORE /20", "gold", 1)], True
    return [], False


# ---------------------------------------------------------------- mappa 3D
def spec3d(W, cams, passo):
    extra, nomi = {}, []
    for k, an in W.ancore.items():
        yy, xx = int(min(W.E.shape[0] - 1, an["my"])), int(min(W.E.shape[1] - 1, an["mx"]))
        h = max(0.0, float(W.E[yy, xx])) * HS
        extra[f"c{k}"] = [an["mx"], h, an["my"]]
        extra[f"e{k}"] = [an["mx"] + an["mw"] / 2, h, an["my"]]
        nomi += [f"c{k}", f"e{k}"]
    return dict(place="italia_mappa", width=RW, height=RH, raw=True, fps=FPS, cams=[list(c) for c in cams],
                hscale=HS, tilt=10, extraAnchors=extra, anchors=nomi, **{"pass": passo})


def mappe(W, cams, fotogrammi):
    """Per ogni fotogramma richiesto: (rgb nativo float, R nativo, ancore {k: (x, y, larghezza)})."""
    col = web3d.frames(spec3d(W, cams, "colore"), [i / FPS for i in fotogrammi], with_anchors=True)
    reg = web3d.frames(dict(spec3d(W, cams, "regioni"), anchors=[], extraAnchors={}), [i / FPS for i in fotogrammi])
    for (c, an), r in zip(col, reg):
        rgb = c.astype(np.float32).reshape(NH, 2, NW, 2, 3).mean((1, 3))
        R = np.rint(r[1::2, 1::2, 0] / 12.0).astype(np.int32)
        R[R > 20] = 0
        pos = {}
        for k in W.ancore:
            cx, cy = an[f"c{k}"]
            ex, _ = an[f"e{k}"]
            if cx > -9000:
                pos[k] = (cx / 2, cy / 2, 2 * (ex - cx) / 2)
        yield rgb, R, pos


def palette(W, R3):
    cache = os.path.join(OUT, "_cache", "palette_3d.npy")
    if os.path.exists(cache):
        return np.load(cache)
    viste = [R3.P, R3.R[2], R3.R[8], R3.R[19]]
    camp = [m[0] for m in mappe(W, viste, [0, 1, 2, 3])]
    from PIL import Image
    img = Image.fromarray(np.clip(np.concatenate(camp, 0), 0, 255).astype(np.uint8))
    pal = np.array(img.quantize(56, method=Image.Quantize.MEDIANCUT).getpalette()[:56 * 3], np.float32).reshape(-1, 3)
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    np.save(cache, pal)
    return pal


# ---------------------------------------------------------------- un fotogramma
_SOGLIA = SB.bayer_soglia(NH, NW)
_DITH = np.tile(M.BAYER4, (NH // 4 + 1, NW // 4 + 1))[:NH, :NW][..., None] * 14


def quantizza(rgb, P):
    idx = np.empty((NH, NW), np.int64)
    x = rgb + _DITH
    for y in range(0, NH, 160):
        idx[y:y + 160] = ((x[y:y + 160, :, None, :] - P[None, None]) ** 2).sum(-1).argmin(-1)
    return P[idx]


def componi(W, P, rgb, R, pos, s):
    img = quantizza(rgb, P)
    Sg = _SOGLIA
    Lm = rgb.mean(-1) / 255
    oro_all = np.array(SB.ORO, np.float32)[np.where(Lm > 0.62, 0, np.where(Lm > 0.42, 1, 2))]
    accese = set(s["accese"]) | ({s["corrente"]} if s["corrente"] else set())
    for k in accese:
        m = R == k
        if not m.any():
            continue
        if k == s["corrente"] and s["fase"] < 1:
            if s["fase"] < 0.5:
                al = 0.25 + 0.5 * s["fase"]
                img[m] = img[m] * (1 - al) + np.array(SB.ORO[1], np.float32) * al
                continue
            dentro = m & (Sg < (s["fase"] - 0.5) * 2)
        else:
            dentro = m
        if s["spegni"] > 0:
            dentro = dentro & (Sg >= s["spegni"])
        sel = dentro & ~(SB.interno_bordo(m) & (Sg < 0.5))
        img[sel] = oro_all[sel]
    img = np.clip(img, 0, 255).astype(np.uint8)
    if s["tricolore"] > 0:
        ita = R > 0
        if ita.any():
            # bande fisse sulla sagoma dell'Italia della vista intera (il tricolore c'è solo lì)
            xs = np.nonzero(ita.any(0))[0]
            xa, xb = xs.min(), xs.max()
            band = np.clip(((np.arange(NW) - xa) / max(1, xb - xa) * 3).astype(int), 0, 2)
            col = np.array((SB.VERDE, SB.BIANCO, SB.ROSSO), np.float32)[band][None].repeat(NH, 0)
            sel = ita & (Sg < s["tricolore"])
            img[sel] = (img[sel] * 0.45 + col[sel] * 0.55).astype(np.uint8)
    if s["confini"]:
        img[M.bordi(R)] = M.CREMA
    for k, scala in s["loghi"]:
        if k not in pos:
            continue
        sx, sy, w0 = pos[k]
        a = W.loghi[k]
        r = a.shape[1] / a.shape[0]
        sw = w0 * scala
        if scala > 1:
            sw = min(sw, NW - 24, (505 - 100) * r)
        if sw < 6:
            continue
        rgbL, mL = L.nativo(a, (int(round(sw)), int(round(sw / r)) + 1))
        h, w = mL.shape
        x, y = int(round(sx - w / 2)), int(round(sy - h / 2))
        if scala > 1:
            x = int(np.clip(x, 12, NW - 12 - w))
            y = int(np.clip(y, 100, 505 - h))
        if x + w <= 0 or y + h <= 0 or x >= NW or y >= NH:
            continue
        xa, ya = max(0, -x), max(0, -y)
        xb, yb = min(w, NW - x), min(h, NH - y)
        sub_rgb, sub_m = rgbL[ya:yb, xa:xb], mL[ya:yb, xa:xb]
        fx, fy = x + xa, y + ya
        if not sub_m.any():
            continue
        if sub_m.shape[0] > 2 and sub_m.shape[1] > 2 and 1 <= fx and fx + sub_m.shape[1] < NW and 1 <= fy \
                and fy + sub_m.shape[0] < NH:
            sotto = img[fy:fy + sub_m.shape[0], fx:fx + sub_m.shape[1]][sub_m].mean(0)
            L.posa(img, fx, fy, sub_rgb, sub_m, tuple(int(c) for c in sotto))
        else:
            sub = img[fy:fy + sub_m.shape[0], fx:fx + sub_m.shape[1]]
            sub[sub_m] = sub_rgb[sub_m]
    return img


def fotogrammi(W, R3, P, da, a):
    cams = [R3.camera(f) for f in range(NF)]
    fr = list(range(da, a))
    for f, (rgb, R, pos) in zip(fr, mappe(W, cams, fr)):
        s = R3.stato(f)
        img = componi(W, P, rgb, R, pos, s)
        tit, targa = titoli(f)
        SB.hud(img, sottotitolo(f), s["contatore"], tit, targa)
        yield f, img


# ---------------------------------------------------------------- audio
# livelli rispetto alla voce (dB di RMS): la voce comanda, la musica le sta sotto, gli effetti sotto la musica
LIV = {"musica": -9.0, "musica_sotto": -17.0, "effetti": -14.0, "effetti_sotto_voce": -6.0}


def audio(path, da=0.0, a=DUR):
    b = battute_cache()
    voce = np.zeros((int(DUR * S.SR), 2))
    spans = []
    for x in b:
        v = S.load_wav(x["wav"], x["dur"] + 0.1)
        i = int(x["t"] * S.SR)
        m = min(len(v), len(voce) - i)
        voce[i:i + m] += v[:m]
        spans.append((x["t"], x["t"] + x["dur"]))
    cues = [(1.0, "swish")]
    for k in range(1, 21):
        cues.append(((INIZIO[k] + 8) / FPS, "blip", k))
    cues += [((INIZIO[6] + DURATA[6] - MOSSA[6]) / FPS, "whoosh"), ((INIZIO[8] + 8) / FPS, "rombo"),
             (23.0, "bicchieri")]
    mus = SONG.musica(DUR)
    fx = SONG.effetti(cues, DUR)
    # GERARCHIA (regola di Giulio, 11/12/2026): VOCE > MUSICA > EFFETTI, misurata sulle tracce separate.
    sr = S.SR
    parla = np.zeros(len(voce), bool)
    for t0, t1 in spans:
        parla[int(t0 * sr):int(t1 * sr)] = True
    attivo_fx = np.abs(fx).max(1) > 1e-3

    def rms(x, m):
        return float(np.sqrt(np.mean(x[m] ** 2)) + 1e-12)

    # voce: via i bassi sotto 300 Hz (il telefono non li riproduce; la banda della cassa resta alla musica: 120 BPM)
    X = np.fft.rfft(voce, axis=0)
    fq = np.fft.rfftfreq(voce.shape[0], 1 / sr)
    voce = np.fft.irfft(X * (1 / np.sqrt(1 + (300 / np.maximum(fq, 1)) ** 16))[:, None], n=voce.shape[0], axis=0)
    rv = rms(voce, parla)
    g = S.duck_env(DUR, spans, 1.0, 0.08)[:, None]          # 1 = nessun ducking: lo rifaccio sotto con i dB veri
    sotto = S.duck_env(DUR, spans, 10 ** ((LIV["musica_sotto"] - LIV["musica"]) / 20), 0.08)[:, None]
    mus = mus * (10 ** (LIV["musica"] / 20) * rv / rms(mus, ~parla))
    # sotto la voce scende tutta la parte della musica sopra 150 Hz; cassa e basso (sotto 150 Hz, dove la voce
    # filtrata non c'è) restano fermi: il battito a 120 BPM si sente sempre e non copre le parole
    M_ = np.fft.rfft(mus, axis=0)
    fqm = np.fft.rfftfreq(mus.shape[0], 1 / sr)
    lp = (1 / np.sqrt(1 + (fqm / 150) ** 8))[:, None]
    basso = np.fft.irfft(M_ * lp, n=mus.shape[0], axis=0)
    mus = (mus - basso) * sotto + basso
    fxd = S.duck_env(DUR, spans, 10 ** (LIV["effetti_sotto_voce"] / 20), 0.05)[:, None]
    fx = fx * (10 ** (LIV["effetti"] / 20) * rv / rms(fx, attivo_fx)) * fxd
    del g
    from engine.qa import loudness
    tmp = path.replace(".wav", "_stem.wav")
    for nome, x in (("voce", voce), ("musica", mus), ("effetti", fx)):   # loudness percepita mentre parla la voce
        S.write_wav(tmp, x * parla[:, None] * 0.5)
        print(f"  {nome:8s} mentre parla la voce: {loudness(tmp)['lufs']} LUFS")
    os.unlink(tmp)
    for nome, x in (("voce", voce), ("musica", mus), ("effetti", fx)):
        print(f"  {nome:8s} sotto la voce {20 * np.log10(rms(x, parla) / rv):6.1f} dB   "
              f"senza voce {20 * np.log10(rms(x, ~parla) / rv):6.1f} dB")
    gain, tetto = 1.0, -3.0
    for _ in range(8):
        out = (mus + fx + voce) * gain
        out = S.band_limit(limita(out, 10 ** (tetto / 20)), 11000)
        nf = int(0.02 * S.SR)
        ramp = np.linspace(0, 1, nf)[:, None]
        out[:nf] *= ramp
        out[-nf:] *= ramp[::-1]
        S.write_wav(path, out)
        lu = misura(path)
        ok_l, ok_p = abs(lu["lufs"] + 14) < 0.4, lu["true_peak_dbtp"] <= -1.8
        if ok_l and ok_p:
            break
        if not ok_p:
            tetto -= lu["true_peak_dbtp"] + 1.8 + 0.2
        gain *= 10 ** ((-14 - lu["lufs"]) / 20)
    print("audio:", lu)
    if da > 0 or a < DUR:
        S.write_wav(path, out[int(da * S.SR):int(a * S.SR)])
    return path


def limita(x, tetto, att=0.003):
    """Limitatore a guadagno morbido (niente spigoli: dopo l'AAC il picco non rimbalza sopra il tetto).
    Guadagno = minimo su +-att s, poi media su att s: sempre sotto quello che serve, senza scatti."""
    from numpy.lib.stride_tricks import sliding_window_view as sw
    n = int(att * S.SR)
    need = np.minimum(1.0, tetto / np.maximum(np.abs(x).max(1), 1e-9))
    m = sw(np.pad(need, (n, n), constant_values=1.0), 2 * n + 1).min(1)
    k = np.ones(n) / n
    g = np.convolve(np.pad(m, (n // 2, n - 1 - n // 2), mode="edge"), k, mode="valid")
    return x * g[:, None]


def misura(wav):
    from engine.qa import loudness
    m4a = wav.replace(".wav", "_prova.m4a")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", m4a],
                   check=True)
    lu = loudness(m4a)
    os.unlink(m4a)
    return lu


# ---------------------------------------------------------------- render
def render(path, da, a):
    import time
    from engine.contact import contact_sheet
    from engine.stabilize import Deflicker
    from engine.video import VideoWriter
    t0 = time.time()
    W = SB.Mondo()
    R3 = Regia(W)
    P = palette(W, R3)
    wav = audio(path.replace(".mp4", ".wav"), da / FPS, a / FPS)
    out = VideoWriter(path, FPS, wav, (a - da) / FPS, size=(NW, NH), scale=3)
    st = Deflicker()
    chiavi = []
    fermi = set()

    def scrivi(fr):
        out.write(fr)

    for f, img in fotogrammi(W, R3, P, da, a):
        o = st.push(img, None, True)
        if o is not None:
            scrivi(o)
        if (f - da) % 15 == 0:
            chiavi.append((f / FPS, img))
        if (f - da) % 30 == 0:
            print(f"  {f / FPS:5.1f} s  ({time.time() - t0:.0f} s)", flush=True)
    last = st.flush()
    if last is not None:
        scrivi(last)
    out.close()
    contact_sheet(chiavi, path.replace(".mp4", "_contact.png"), cols=6, title="made in italy 3D")
    print(f"{path}: {time.time() - t0:.0f} s")
    return path


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "proof"
    os.makedirs(OUT, exist_ok=True)
    if modo == "audio":
        audio(os.path.join(OUT, "audio.wav"))
    elif modo == "proof":
        da = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
        a = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
        render(os.path.join(OUT, "proof.mp4"), int(da * FPS), int(a * FPS))
    elif modo == "full":
        render(os.path.join(OUT, "made_in_italy.mp4"), 0, NF)
    elif modo == "still":
        from PIL import Image
        W = SB.Mondo()
        R3 = Regia(W)
        P = palette(W, R3)
        fr = [int(x) for x in sys.argv[2].split(",")]
        imgs = []
        for f in fr:
            imgs += [img for _, img in fotogrammi(W, R3, P, f, f + 1)]
        Image.fromarray(np.concatenate(imgs, 1)).save(os.path.join(OUT, "still_3d.png"))


if __name__ == "__main__":
    main()

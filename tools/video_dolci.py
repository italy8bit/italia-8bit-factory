"""PROOF RENDER di "La guerra di Natale: pandoro vs panettone" (60 s, verticale, italiano). Stato: PROVA.

Segue lo storyboard approvato da Giulio (tools/storyboard_dolci.py, v2 + correzioni del 10/12/2026): stesse
inquadrature, ora animate. Motore vero: cucina di Natale (world/places/cucina_natale.js), modulo isolato
(world/places/howitworks_dolci.js, animato con spec.itemFrames), finitura V3 con palette FISSA di 56 colori per tutto
il video, Alex 2.5D (piedi in metri, profondità, respiro/ciglia/coda, bocca a tempo con la voce), grafica V3
(sottotitoli, didascalia, titoli ARCADE, etichette, firma), musica chiptune di Natale (tools/musica_natale.py),
voce clonata dal campione (tools/voce_dolci.py), loop perfetto (ultimo fotogramma = fotogramma 0).

Fasi (i passi pesanti si salvano in output/tmp/vd/ e si riusano):
  1. mondo 3D di ogni inquadratura (+ maschera di cosa sta davanti ad Alex)
  2. palette fissa del video
  3. finitura, Alex, grafica, transizioni -> MP4 + foglio di contatto (un fotogramma ogni 0,5 s) + QA
Uso: python3 -m tools.video_dolci [--solo3d] [--rifai] -> output/pandoro_panettone_proof.mp4
"""
from __future__ import annotations

import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

from characters import alex as A
from characters import alex_anim as AA
from characters.base import lupo_base_v2 as B
from engine.audio import synth as S
from engine.gfx import arcade_font as AF
from engine.gfx import hud_v2 as HV
from engine.web3d import frames
from engine.world_video import finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools import storyboard_dolci as SB

FPS, DUR = 30, 60.0
N = int(DUR * FPS)
W, H = 360, 640
PER = 10                                      # periodo delle animazioni d'ambiente (60 / 10 = loop perfetto)
TMP = Path("output/tmp/vd")
OUT = Path("output/pandoro_panettone_proof.mp4")
VOCE = Path("audio/voice/pandoro_panettone")
KM = SB.KM


# ------------------------------------------------------------------ camere
def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def lerp_cam(a, b, u):
    u = ease(u)
    return {"eye": [x + (y - x) * u for x, y in zip(a["eye"], b["eye"])],
            "target": [x + (y - x) * u for x, y in zip(a["target"], b["target"])],
            "mm": a.get("mm", 30) + (b.get("mm", 30) - a.get("mm", 30)) * u}


def orbit(c, deg):
    """Ruota l'occhio della camera attorno all'asse verticale del bersaglio."""
    ex, ey, ez = c["eye"]
    tx, _, tz = c["target"]
    a = math.radians(deg)
    dx, dz = ex - tx, ez - tz
    return {"eye": [tx + dx * math.cos(a) - dz * math.sin(a), ey, tz + dx * math.sin(a) + dz * math.cos(a)],
            "target": list(c["target"]), "mm": c.get("mm", 30)}


def shift(c, dx=0.0, dy=0.0, dz=0.0):
    return {"eye": [c["eye"][0] + dx, c["eye"][1] + dy, c["eye"][2] + dz], "target": list(c["target"]), "mm": c.get("mm", 30)}


def toward(c, k):
    """Avvicina l'occhio al bersaglio (k = 0.2: 20% più vicino)."""
    e, t = np.array(c["eye"]), np.array(c["target"])
    return {"eye": list(e + (t - e) * k), "target": list(c["target"]), "mm": c.get("mm", 30)}


# ------------------------------------------------------------------ inquadrature (tempi in secondi assoluti)
C1, C1b, C2, C2b, C14, C14b, C15 = SB.C1, SB.C1b, SB.C2, SB.C2b, SB.C14, SB.C14b, SB.C15
M4, M5, M6, M7, M9, M11, M12 = SB.M4, SB.M5, SB.M6, SB.M7, SB.M9, SB.M11, SB.M12
M3 = toward(M5, -0.25)                        # partenza del dolly del modulo (più lontano)
GRAF = SB.mod([0, 1.4, 7.0], [0, 1.2, 0], 30)
ROT = 24.0                                    # gradi al secondo del piedistallo


def rot_at(t):
    return (ROT * t) % 360


def pd(**k):
    return dict({"what": "pandoro", "anim": True}, **k)


def pt(**k):
    return dict({"what": "panettone", "anim": True}, **k)


def seg(u, a, b):
    """0..1 tra a e b (secondi locali)."""
    return min(1.0, max(0.0, (u - a) / (b - a)))


SHOTS = [
    # cucina: push-in lento (fotogramma 0 = C1, come l'ultimo)
    dict(id="s01", t0=0.0, t1=5.0, place="cucina", cam=lambda u: lerp_cam(C1, C1b, u / 5.0), table="dolci",
         alex=dict(piedi=SB.ALEX_TAVOLA, vista="davanti", gesti=[(0, "riposo", "sicuro", False), (2.7, "indica", "capisci", False),
                                                                   (3.5, "indica", "capisci", True), (4.3, "riposo", "capisci", False)]),
         caption=(2.5, "CUCINA ITALIANA: 24 DICEMBRE")),
    dict(id="s02", t0=5.0, t1=7.0, place="cucina", cam=lambda u: lerp_cam(shift(C2, dx=-0.25), shift(C2, dx=0.15), u / 2.0),
         table="dolci", alex=dict(piedi=SB.ALEX_TAVOLA, vista="34", specchio=True,
                                  gesti=[(0, "zampa sul fianco", "odio amo", True), (1.2, "riposo", "odio amo", True)])),
    dict(id="s03", t0=7.0, t1=9.0, place="cucina", cam=lambda u: lerp_cam(toward(C2b, -0.6), C2b, u / 2.0), table="dolci",
         alex=None),
    # modulo isolato: il pandoro
    dict(id="s04", t0=9.0, t1=11.5, place="mod", cam=lambda u: lerp_cam(M3, M5, u / 2.5),
         items=lambda t, u: [pd(rot=rot_at(t))], dissolve=0.5),
    dict(id="s05", t0=11.5, t1=15.0, place="mod", cam=lambda u: orbit(M4, -20 + 40 * ease(u / 3.5)),
         items=lambda t, u: [pd(rot=rot_at(t))],
         alex=dict(piedi=(1.75, 0, 0.9), vista="34", specchio=True,
                   gesti=[(0, "indica avanti", "sicuro", True), (2.0, "riposo", "sicuro", True)]),
         title=("PANDORO", "VERONA")),
    dict(id="s06", t0=15.0, t1=17.5, place="mod", cam=lambda u: M5,
         items=lambda t, u: [pd(rot=rot_at(15.0), clear=ease(seg(u, 0, 0.8)))],
         alex=dict(piedi=(1.55, 0, 1.0), vista="34", specchio=True, gesti=[(0, "zampa sul fianco", "sicuro", True)]),
         title=("PANDORO", None),
         labels=[(0.6, "BURRO: ALMENO 20%", (0.2, 0.75, 0.3), (-130, -60)), (1.1, "TUORLO: ALMENO 4%", (-0.25, 0.45, 0.3), (-110, -10)),
                 (1.6, "VANIGLIA", (0.0, 1.25, 0.1), (-110, -30)), (2.1, "NIENTE UVETTA, NIENTE CANDITI", (-0.1, 0.2, 0.4), (-90, 60))]),
    dict(id="s07", t0=17.5, t1=20.5, place="mod", cam=lambda u: lerp_cam(M6, toward(M6, 0.12), u / 3.0),
         items=lambda t, u: [pd(clear=1, open=ease(seg(u, 0.1, 1.1)), x=-0.06)],
         alex=dict(piedi=(2.2, 0, 0.6), vista="34", specchio=True, gesti=[(0, "riposo", "sorpreso", True), (1.2, "tiene", "sorpreso", True)]),
         labels=[(1.3, "MOLLICA DORATA, TUTTA UGUALE", (0.55, 0.62, 0.0), (-120, -90))]),
    dict(id="s08", t0=20.5, t1=23.0, place="mod", cam=lambda u: lerp_cam(M7, toward(M7, 0.1), u / 2.5),
         items=lambda t, u: [pd(sugar=1, rot=rot_at(t))], sugarFall=1,
         alex=dict(piedi=(1.5, 0, 0.9), vista="34", specchio=True,
                   gesti=[(i * 0.5, "pugni" if i % 2 == 0 else "riposo", "capisci", True) for i in range(5)]),
         title=("PANDORO", None)),
    dict(id="s09", t0=23.0, t1=25.5, place="mod", cam=lambda u: M5,
         items=lambda t, u: [pd(rot=rot_at(23.0) + 720 * seg(u, 0, 1.0) ** 2, show=u < 1.0),
                             pt(rot=-720 * (1 - seg(u, 1.0, 2.5)) ** 2, show=u >= 1.0)],
         title=lambda u: ("PANDORO", None) if u < 1.0 else ("PANETTONE", None)),
    # modulo isolato: il panettone
    dict(id="s10", t0=25.5, t1=29.0, place="mod", cam=lambda u: orbit(M9, 15 - 35 * ease(u / 3.5)),
         items=lambda t, u: [pt(rot=-rot_at(t - 25.5))],
         alex=dict(piedi=(-1.7, 0, 1.0), vista="34", specchio=False,
                   gesti=[(0, "ta-da", "sorriso vero", False), (2.0, "riposo", "sorriso vero", False)]),
         title=("PANETTONE", "MILANO")),
    dict(id="s11", t0=29.0, t1=31.5, place="mod", cam=lambda u: M5,
         items=lambda t, u: [pt(rot=-rot_at(3.5), clear=ease(seg(u, 0, 0.8)))],
         alex=dict(piedi=(-1.45, 0, 1.0), vista="34", specchio=False, gesti=[(0, "zampa sul fianco", "sicuro", False)]),
         title=("PANETTONE", None),
         labels=[(0.6, "BURRO: ALMENO 16%", (0.3, 0.8, 0.3), (10, -80)), (1.1, "TUORLO: ALMENO 4%", (0.4, 0.4, 0.3), (20, -20)),
                 (1.6, "UVETTA + CANDITI: ALMENO 20%", (0.0, 0.6, 0.45), (-20, 70))]),
    dict(id="s12", t0=31.5, t1=34.5, place="mod", cam=lambda u: lerp_cam(M11, toward(M11, 0.1), u / 3.0),
         items=lambda t, u: [pt(open=ease(seg(u, 0.1, 1.1)), x=-0.03)],
         alex=dict(piedi=(-1.05, 0, 1.3), vista="34", specchio=False, gesti=[(0, "riposo", "ma che fai", False), (1.5, "indica avanti", "ma che fai", False)]),
         labels=[(1.3, "UVETTA", (0.5, 0.55, 0.68), (30, -80)), (1.8, "CANDITI", (0.3, 0.35, 0.68), (40, 60))]),
    dict(id="s13", t0=34.5, t1=38.0, place="mod", cam=lambda u: lerp_cam(toward(M12, -0.15), toward(M12, -0.45), u / 3.5),
         items=lambda t, u: [pd(rot=rot_at(t)), pt(rot=-rot_at(t))], item_x=(-0.32, 0.32), behind=True,
         alex=dict(piedi=(0.0, 0, -1.6), vista="davanti", gesti=[(0, "riposo", "determinato", False), (1.5, "mani sui fianchi", "sicuro", False)])),
    # payoff: il grafico del burro
    dict(id="s14", t0=38.0, t1=42.5, place="graf", grow=lambda u: ease(seg(u, 0.2, 1.6)),
         alex=dict(vista="34", specchio=True, gesti=[(0, "indica avanti", "sicuro", True), (2.5, "riposo", "sicuro", True)])),
    dict(id="s15", t0=42.5, t1=45.0, place="graf", grow=lambda u: 1.0, push=True,
         alex=dict(vista="34", specchio=True, gesti=[(0, "zampa sul fianco", "capisci", True)])),
    # di nuovo in cucina: il piatto, poi Alex
    dict(id="s16", t0=45.0, t1=48.5, place="cucina", cam=lambda u: lerp_cam(C14, toward(C14, 0.1), u / 3.5), table="piatto",
         alex=None, dissolve=0.5),
    dict(id="s17", t0=48.5, t1=52.0, place="cucina", cam=lambda u: lerp_cam(C14b, toward(C14b, 0.08), u / 3.5), table="piatto",
         alex=dict(piedi=SB.ALEX_TAVOLA, vista="34", specchio=True,
                   gesti=[(0, "indica avanti", "capisci", True), (1.4, "riposo", "sorriso vero", True), (2.4, "mano sul fianco", "sorriso vero", True)])),
    dict(id="s18", t0=52.0, t1=58.0, place="cucina", cam=lambda u: lerp_cam(C15, toward(C15, 0.12), u / 6.0), table="dolci",
         alex=dict(piedi=SB.ALEX_TAVOLA, vista="davanti",
                   gesti=[(0, "mani sui fianchi", "sorriso vero", False), (2.0, "riposo", "sorriso vero", False),
                          (3.8, "riposo", "occhiolino", False), (4.8, "saluto", "sorriso vero", False), (5.9, "riposo", "sorriso vero", False)])),
    dict(id="s19", t0=58.0, t1=60.0, place="cucina", cam=lambda u: lerp_cam(toward(C15, 0.12), C1, u / 2.0), table="dolci",
         alex=dict(piedi=SB.ALEX_TAVOLA, vista="davanti", gesti=[(0, "riposo", "sicuro", False)]),
         cta=(58.0, 59.5, "Pandoro o panettone? Scrivilo nei *commenti*.")),
]
# "mano sul fianco" esiste solo di fronte: di 3/4 si usa "zampa sul fianco"
for s in SHOTS:
    if s.get("alex") and s["alex"].get("vista") == "34":
        s["alex"]["gesti"] = [(a, "zampa sul fianco" if b == "mano sul fianco" else b, c, d) for a, b, c, d in s["alex"]["gesti"]]


def frames_of(s):
    return range(int(round(s["t0"] * FPS)), int(round(s["t1"] * FPS)))


# ------------------------------------------------------------------ fase 1: mondo 3D
def vspec(s, hide=False):
    if s["place"] == "cucina":
        w3d = {"table": s["table"], "loop_period": PER}
        if hide:
            w3d["hideFg"] = True
        return SB.vspec("cucina_natale", w3d)
    if s["place"] == "graf":
        return SB.vspec("howitworks_dolci", {"cam": GRAF, "items": [], "k": KM, "loop_period": PER})
    its = s["items"](s["t0"], 0.0)
    items = []
    for i, it in enumerate(its):
        it = dict(it)
        if s.get("item_x"):
            it["x"] = s["item_x"][i]
        items.append(it)
    w3d = {"cam": M5, "items": [] if hide else items, "k": KM, "loop_period": PER}
    if s.get("sugarFall"):
        w3d["sugarFall"] = s["sugarFall"]
    return SB.vspec("howitworks_dolci", w3d)


def _shot(sid):
    return next(x for x in SHOTS if x["id"] == sid)


def render_shot(s):
    """Fotogrammi grezzi (960x540 -> salvati) e maschera di primo piano dell'inquadratura."""
    s = _shot(s) if isinstance(s, str) else s
    TMP.mkdir(parents=True, exist_ok=True)
    raw_p, fg_p = TMP / f"{s['id']}_raw.npy", TMP / f"{s['id']}_fg.npy"
    if raw_p.exists() and (fg_p.exists() or not need_fg(s)):
        return s["id"], 0.0
    t_start = time.time()
    idx = list(frames_of(s))
    cams, its = [], []
    for i in idx:
        t = i / FPS
        u = t - s["t0"]
        if s["place"] == "graf":
            cams.append(GRAF)
            continue
        cams.append(s["cam"](u))
        if s["place"] == "mod":
            fr = []
            for j, it in enumerate(s["items"](t, u)):
                p = {k: v for k, v in it.items() if k in ("rot", "clear", "open", "sugar", "show", "x")}
                if s.get("item_x"):
                    p["x"] = s["item_x"][j]
                for k in ("rot", "clear", "open", "sugar", "x"):
                    if k in p:
                        p[k] = float(p[k])
                if "show" in p:
                    p["show"] = bool(p["show"])
                fr.append(p)
            its.append(fr)

    def go(hide):
        v = vspec(s, hide)
        ws = world_spec(v)
        ws["camShots"] = cams
        if its:
            ws["itemFrames"] = its if not hide else []
        times = [(float(k), i / FPS) for k, i in enumerate(idx)]
        return np.stack(list(frames(ws, times)))
    raw = go(False)
    np.save(raw_p, raw)
    if need_fg(s):
        raw2 = go(True)
        d = np.abs(raw.astype(np.int16) - raw2.astype(np.int16)).sum(-1) > 24
        fg = np.stack([np.asarray(Image.fromarray(x.astype(np.uint8) * 255).resize((W, H), Image.NEAREST)) > 127 for x in d])
        np.save(fg_p, fg)
    return s["id"], time.time() - t_start


def _shift_or(m, r, op):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            sh = np.roll(np.roll(m, dy, 0), dx, 1)
            out = (out | sh) if op == "or" else (out & sh)
    return out


def chiudi(m, r=4):
    """Chiusura morfologica della maschera di primo piano: riempie i buchi dove la tovaglia ha lo stesso colore di
    ciò che c'è dietro (lì la differenza non si vede e Alex "bucava" la tovaglia con segni bianchi e blu)."""
    return _shift_or(_shift_or(m, r, "or"), r, "and") | m


def need_fg(s):
    return (s["place"] == "cucina" and s.get("alex")) or s.get("behind")


# ------------------------------------------------------------------ fase 2: palette fissa
def palette():
    p = TMP / "palette.json"
    if p.exists():
        return json.loads(p.read_text())
    imgs = []
    for s in SHOTS:
        raw = np.load(TMP / f"{s['id']}_raw.npy", mmap_mode="r")
        v = vspec(s)
        bd = sky_backdrop(v)
        for k, i in enumerate(frames_of(s)):
            if i % 15 == 0:
                r = np.array(raw[k])
                imgs.append(style_glow(put_sky(r, bd, i / FPS), dict(v, _palette_probe=True), noglow_mask(r, v)))
    pal = median56(np.concatenate(imgs, axis=0))
    p.write_text(json.dumps(pal))
    return pal


# ------------------------------------------------------------------ voce, bocca, sottotitoli
VOCE_RMS = 0.12                               # livello di ogni battuta prima del mix (la voce clonata esce bassa e irregolare)
MIXV = {"music": 0.8, "fx": 0.45, "voice": 2.6, "duck": 0.08, "style": "classic", "duck_merge": 0.6, "duck_fade": 0.12,
        "kick": 0}                            # duck 0.25: melodia, accordi e sonagli scendono di 12 dB sotto la voce
RITMO = 0.85                                   # basso e cassa più presenti (il ritmo si sente anche sotto la voce)
TEMPO = 1.15                                  # la voce clonata parla lenta: +15% di velocità (stessa altezza)
                                              # + passa-alto 150 Hz: i bassi della voce coprivano la cassa del 120 BPM


def carica_voce(path):
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-af", f"atempo={TEMPO},highpass=f=180:poles=2,highpass=f=180:poles=2", "-f", "f32le", "-ac", "2",
                          "-ar", str(S.SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def battute():
    B_ = json.loads((VOCE / "script.json").read_text())
    out, prev_end = [], 0.0
    for b in B_:
        if not (VOCE / f"{b['id']}.wav").exists():
            continue
        a = carica_voce(VOCE / f"{b['id']}.wav")
        nz = np.nonzero(np.abs(a).max(1) > 0.01)[0]
        a = a[nz[0]:nz[-1] + 1] if len(nz) else a[:1]
        att = np.abs(a).max(1) > 0.02                              # stesso volume per tutte le battute (parte parlata)
        a = a * (VOCE_RMS / (np.sqrt((a[att] ** 2).mean()) + 1e-9))
        t0 = max(float(b["t"]), prev_end + 0.12)
        out.append(dict(b, t0=t0, t1=t0 + len(a) / S.SR, audio=a))
        prev_end = t0 + len(a) / S.SR
    return out


def voce_traccia(bs):
    v = np.zeros((int(DUR * S.SR), 2))
    for b in bs:
        i0 = int(b["t0"] * S.SR)
        n = min(len(b["audio"]), len(v) - i0)
        v[i0:i0 + n] += b["audio"][:n]
    return v


def bocca(v):
    mono = np.abs(v).mean(1)
    n = S.SR // FPS
    r = np.array([np.sqrt((mono[i * n:(i + 1) * n] ** 2).mean()) for i in range(N)])
    r = r / (np.percentile(r[r > 0], 95) + 1e-9) if (r > 0).any() else r
    lv = np.where(r < 0.12, 0, np.where(r < 0.5, 1, 2))
    lv[1::2] = lv[0::2][:len(lv[1::2])]                          # pose "a due"
    return lv


def sottotitolo(bs, t):
    for b in bs:
        if b["t0"] - 0.05 <= t < b["t1"] + 0.35:
            parts = b["sub"].split("|")
            w = np.array([len(p.replace("*", "")) for p in parts], float)
            edges = b["t0"] + np.cumsum(w / w.sum()) * (b["t1"] - b["t0"])
            for p, e in zip(parts, edges):
                if t < e:
                    return p
            return parts[-1]
    return None


# ------------------------------------------------------------------ fase 3: composizione
BAYER = np.array([0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]).reshape(4, 4) / 16.0
DITH = np.tile(BAYER, (H // 4, W // 4))


def gesto(alex, u):
    g = alex["gesti"][0]
    for x in alex["gesti"]:
        if u >= x[0]:
            g = x
    return g


def espressione(nome, f):
    e = dict(A.EXPR_ALEX.get(nome) or B.EXPR[nome])
    if nome != "occhiolino":
        lid = AA.palpebra(f)
        if lid >= 1.0:
            e["eyes"] = "closed"
        elif lid > 0:
            e["lid"] = max(e.get("lid", 0.0), lid)
    return e


def grafico(fr, grow, f, talk, alex, u, push):
    fr = fr.copy()
    base_y, top = 440, 190
    for nome, v, cx, colr in (("pandoro", 20, 120, (244, 198, 60)), ("panettone", 16, 240, (168, 98, 42))):
        h = max(2, int((v / 20) * (base_y - top - 40) * grow))
        x0, x1 = cx - 36, cx + 36
        y0 = base_y - h
        ramp = np.array([[c * s for c in colr] for s in (0.55, 0.8, 1.0, 1.15)]).clip(0, 255).astype(np.uint8)
        fr[y0:base_y, x0:x1] = ramp[2]
        fr[y0:base_y, x0:x0 + 8] = ramp[3]
        fr[y0:base_y, x1 - 10:x1] = ramp[1]
        yy, xx = np.mgrid[y0:base_y, x0:x1]
        bay = (BAYER * 16).astype(int)
        band = (xx >= x1 - 14) & (xx < x1 - 10) & (bay[yy % 4, xx % 4] < 8)
        fr[y0:base_y, x0:x1][band] = ramp[1]
        fr[y0:y0 + 2, x0:x1] = (39, 29, 25); fr[y0:base_y, x0:x0 + 2] = (39, 29, 25); fr[y0:base_y, x1 - 2:x1] = (39, 29, 25)
        ic, im = SB.ICONE[nome]
        iy, ix = y0 - ic.shape[0] - 6, cx - ic.shape[1] // 2
        fr[iy:iy + ic.shape[0], ix:ix + ic.shape[1]][im] = ic[im]
        AF.draw(fr, cx, base_y + 8, f"{int(round(v * grow))}%", "gold" if nome == "pandoro" else "cream", 1, "center")
        if push and nome == "pandoro" and (f // 15) % 2 == 0:          # la barra più alta "pulsa" sul battito
            fr[y0 - 3:y0 - 1, x0:x1] = (244, 170, 60)
    fr[base_y:base_y + 2, 60:300] = (110, 200, 224)
    _, braccia, expr, sp = gesto(alex, u)
    fr, _ = SB.alex(fr, GRAF, (1.1, 0, 1.4), alex["vista"], sp, espressione(expr, f), braccia, talk, "notte", f=f)
    return fr


def compose_shot(args):
    s, pal = args
    s = _shot(s) if isinstance(s, str) else s
    raw = np.load(TMP / f"{s['id']}_raw.npy", mmap_mode="r")
    fg = np.load(TMP / f"{s['id']}_fg.npy", mmap_mode="r") if need_fg(s) else None
    v = dict(vspec(s), _palette_v3=pal)
    bd = sky_backdrop(v)
    bs = battute()
    mouth = bocca(voce_traccia(bs))
    out = []
    for k, i in enumerate(frames_of(s)):
        t, u = i / FPS, i / FPS - s["t0"]
        fr = finish_frame(np.array(raw[k]), v, bd, t)
        al = s.get("alex")
        talk = int(mouth[i]) if al else 0
        if s["place"] == "graf":
            fr = grafico(fr, s["grow"](u), i, talk, al, u, s.get("push"))
        elif al:
            _, braccia, expr, sp = gesto(al, u)
            pure = fr.copy()
            fr, _ = SB.alex(fr, s["cam"](u), al["piedi"], al["vista"], sp, espressione(expr, i),
                            braccia, talk, "giorno" if s["place"] == "cucina" else "notte",
                            None if fg is None else chiudi(np.array(fg[k])), f=i, fgsrc=pure)
        out.append(fr)
    return s["id"], np.stack(out)


def overlay(img, s, t, u, bs):
    if s.get("caption") and t >= s["caption"][0]:
        sc = {"caption": s["caption"][1], "events": []}
        HV.OverlayV2({"bpm": 120}, [(s["caption"][0], 99, None, sc)], FPS).draw(img, t, {})
    ti = s.get("title")
    if callable(ti):
        ti = ti(u)
    if ti:
        AF.draw(img, W // 2, 104, ti[0], "gold", 1, "center")
        if ti[1]:
            AF.draw(img, W // 2, 126, ti[1], "cream", 1, "center")
    cam = s["cam"](u) if s.get("cam") else None
    for lt, text, p3, off in s.get("labels", []):
        if u < lt:
            continue
        ax, ay, _ = SB.proietta(cam, p3)
        ax, ay = int(ax), int(ay)
        k = min(1.0, (u - lt) / 0.3)
        s_ = text[:max(1, int(len(text) * min(1, (u - lt) / 0.4)))]
        w = HV.measure(text)
        lx = int(np.clip(ax + off[0], 6, W - w - 6)); ly = int(np.clip(ay + off[1], 110, int(H * 0.78)))
        HV.text(img, s_, lx, ly)
        img[ly + 9, lx:lx + int(HV.measure(s_) * k)] = HV.LINE
        tx, ty = (lx + w // 2, ly + 10) if ay > ly else (lx + w // 2, ly - 1)
        HV.line(img, (tx, ty), (int(tx + (ax - tx) * k), int(ty + (ay - ty) * k)))
        if k >= 1:
            img[ay - 1:ay + 2, ax - 1:ax + 2] = HV.TXT
    if s["place"] == "graf":
        HV.text(img, "UVETTA + CANDITI:  *0%*  contro  *20%*", 76, 482)
        AF.draw(img, W // 2, 104, "BURRO", "gold", 1, "center")
    sub = sottotitolo(bs, t)
    if sub is None and s.get("cta") and s["cta"][0] <= t < s["cta"][1]:
        sub = s["cta"][2]
    if sub:
        w = HV.measure(sub)
        y0 = int(H * 0.86)
        HV.box(img, (W - w) // 2 - 8, y0 - 4, (W + w) // 2 + 8, y0 + 13)
        HV.text(img, sub, (W - w) // 2, y0)
    HV.text(img, "@8bititaly", 12, H - 18)
    return img


# ------------------------------------------------------------------ audio
SFX = ([(i * 0.5, "tick") for i in range(10)] + [(6.9, "whoosh"), (8.9, "whoosh"), (9.2, "sparkle"), (11.5, "ping"),
       (15.6, "label"), (16.1, "label"), (16.6, "label"), (17.1, "label"), (17.6, "swish"), (18.8, "label")]
       + [(20.5 + i * 0.5, "click") for i in range(5)] + [(23.0, "whoosh"), (24.0, "whoosh"), (25.5, "sparkle"),
       (29.6, "label"), (30.1, "label"), (30.6, "label"), (31.6, "swish"), (32.8, "sparkle"), (33.3, "label")]
       + [(34.5 + i * 0.125, "tick") for i in range(14)] + [(39.6, "title"), (45.0, "whoosh"), (48.9, "badum"),
       (56.0, "ping"), (56.9, "sparkle")])


def audio(bs, path):
    from tools.musica_natale import musica
    # la musica di questo video (Natale) al posto di quella base. Sotto la voce si abbassano solo melodia, accordi e
    # sonagli; basso e cassa restano uguali (il 120 BPM si sente sempre e la voce resta chiara)
    S.music = lambda d, seed=8: musica(d, "melodia")
    S.MIX.update(MIXV)
    voice = voce_traccia(bs) + musica(DUR, "ritmo") * (RITMO * MIXV["music"] / MIXV["voice"])
    duck = [(b["t0"], b["t1"]) for b in bs]
    data, p = S.mix_safe(DUR, SFX, path, rms_db=-16.8, voice=voice, duck=duck)
    return p


# ------------------------------------------------------------------ main
def main():
    t_all = time.time()
    rifai = "--rifai" in sys.argv
    if rifai:
        for f in TMP.glob("*"):
            f.unlink()
    with ProcessPoolExecutor(3) as ex:
        for sid, dt in ex.map(render_shot, [s["id"] for s in SHOTS]):
            print(f"  3D {sid}: {dt:.0f} s", flush=True)
    if "--solo3d" in sys.argv:
        return
    pal = palette()
    for what in ("pandoro", "panettone"):
        SB.ICONE[what] = SB.icona(what)
    bs = battute()
    wav = TMP / "audio.wav"
    p = audio(bs, wav)
    print(f"  audio: picco dopo AAC {p:.1f} dBFS", flush=True)
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    vw = VideoWriter(OUT, fps=FPS, audio=wav, duration=DUR, size=(W, H), scale=3)
    keys, last = [], None
    with ProcessPoolExecutor(3, initializer=_init_icons) as ex:
        for s, (sid, frs) in zip(SHOTS, ex.map(compose_shot, [(s["id"], pal) for s in SHOTS])):
            first = True
            for k, i in enumerate(frames_of(s)):
                t, u = i / FPS, i / FPS - s["t0"]
                fr = frs[k]
                if s.get("dissolve") and last is not None and u < s["dissolve"]:
                    m = DITH < ease(u / s["dissolve"])
                    fr = np.where(m[..., None], fr, last)
                img = overlay(fr.copy(), s, t, u, bs)
                vw.write(img)
                if i % 15 == 0 or i == N - 1:
                    keys.append((t, img))
                if i == 0:
                    Image.fromarray(img).save(TMP / "frame0.png")
                if i == N - 1:
                    Image.fromarray(img).save(TMP / "frame_last.png")
                first = False
            last = frs[-1]
            print(f"  montato {sid}", flush=True)
    vw.close()
    contact_sheet(keys, OUT.with_name(OUT.stem + "_contact.png"), cols=10,
                  title="La guerra di Natale - PROOF (PROVA) - un fotogramma ogni 0,5 s")
    a, b = (np.asarray(Image.open(TMP / x)).astype(float) for x in ("frame0.png", "frame_last.png"))
    print(f"  loop: differenza media primo/ultimo fotogramma {np.abs(a - b).mean():.2f} (limite 3)")
    print(f"scritto {OUT} in {time.time() - t_all:.0f} s")


def solo_audio():
    """Rifà solo l'audio e lo rimette nell'MP4 (il video resta com'è)."""
    import subprocess
    wav = TMP / "audio.wav"
    print(f"  audio: picco dopo AAC {audio(battute(), wav):.1f} dBFS")
    tmp = OUT.with_name(OUT.stem + "_tmp.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(tmp)], check=True)
    tmp.replace(OUT)


def _init_icons():
    for what in ("pandoro", "panettone"):
        SB.ICONE[what] = SB.icona(what)


if __name__ == "__main__":
    solo_audio() if "--audio" in sys.argv else main()

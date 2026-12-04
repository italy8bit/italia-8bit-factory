"""Costruisce videos/coffee_talk.json (How Italians make coffee, versione PARLATA) dai tempi reali delle battute.

1) audio/voice/coffee_talk/script.json -> tools/voice_kokoro.py -> lines.json (durate vere, velocità e volume per battuta)
2) qui: impaginazione di TUTTE le battute con pause di reazione dopo le battute forti, sezioni del percorso v6, poi
   regia (timemap sulla regia di base del caffè), recitazione del lupo, camera, bagliore, sottotitoli, grafica, suoni,
   musica a sezioni. Tutti i tempi sono calcolati dalle battute: cambiando voce o pause il video si riallinea da solo.
Uso: python3 tools/build_coffee_talk.py
"""
import json
import math
import re
from pathlib import Path

VOICE_DIR = Path("audio/voice/coffee_talk")
SECTION_START = {"L04": "LEAD", "L08": "BODY 1", "L16": "OPEN LOOP 1", "L19": "BODY 2", "L26": "OPEN LOOP 2", "L28": "BODY 3"}
# pause DOPO ogni battuta (secondi): lunghe dopo le battute forti (tempi comici), corte nelle frasi spezzate
GAP = {"L01": 0.35, "L02": 0.6, "L03": 1.2, "L04": 3.0, "L05": 0.0, "L06": 0.4, "L07": 1.0, "L08": 0.6, "L09": 0.35,
       "L10": 0.35, "L11": 0.9, "L12": 1.3, "L13": 0.7, "L14": 0.6, "L15": 1.1, "L16": 0.35, "L17": 0.5, "L18": 1.1,
       "L19": 0.6, "L20": 1.0, "L21": 0.5, "L22": 1.5, "L23": 0.6, "L24": 0.5, "L25": 1.4, "L26": 0.5, "L27": 1.1,
       "L28": 0.6, "L29": 1.3, "L30": 0.4, "L31": 0.3, "L32": 0.9, "L33": 0.3, "L34": 0.7, "L35": 0.8, "L36": 0.6,
       "L37": 0.0, "L38": 0.8, "L39": 0.6, "L40": 1.2, "L41": 0.0}

meta = json.loads((VOICE_DIR / "lines.json").read_text())
# l'inizio è solo il titolo: le battute "STOP... Nobody has to get hurt" non ci sono più
meta = [x for x in meta if x["id"] not in ("L01", "L02", "L03")]
t, lay = 1.0, []                                     # L00: il titolo detto con enfasi mentre appare
WH0 = WH1 = CS = None
for x in meta:
    lid = x["id"]
    if lid == "L04":
        t = max(t, 4.5)
    if lid in SECTION_START:
        t = math.ceil((t + 0.1) / 0.5) * 0.5
    if lid == "L06":                                     # dopo il whip-pan verso la cucina
        t = WH1 + 0.35
    if lid == "L38":                                     # dopo l'uscita sul balcone e il sorso
        t = CS + 1.75
    lay.append({"id": lid, "t0": round(t, 3), "t1": round(t + x["dur"], 3), "text": x["text"], "beeps": x["beeps"], "gain": x.get("gain", 1.0)})
    t += x["dur"] + GAP.get(lid, 0.45)
    if lid == "L05":
        WH0 = round(t + 0.45, 3); WH1 = round(WH0 + 0.4, 3)
    if lid == "L37":
        CS = math.ceil((t + 0.9) / 0.5) * 0.5
TOTAL = math.ceil((lay[-1]["t1"] + 1.3) * 2) / 2
(VOICE_DIR / "layout.json").write_text(json.dumps(lay, indent=1, ensure_ascii=False))
T = {x["id"]: x["t0"] for x in lay}
E = {x["id"]: x["t1"] for x in lay}
for x in lay:
    print(f'{x["id"]} {x["t0"]:6.2f}-{x["t1"]:6.2f}  {x["text"][:50]}')
print("whip", WH0, WH1, "CTA", CS, "totale", TOTAL)

# ------------------------------------------------------------------ sottotitoli (una parola chiave colorata per battuta)
KEY = {"L01": "STOP!", "L02": "capsule", "L03": "hurt", "L04": "drink", "L05": "religion", "L06": "moka", "L07": "nonna's",
       "L08": "family", "L09": "work", "L10": "drama", "L11": "credit", "L12": "Franco", "L13": "valve", "L14": "crime",
       "L15": "hotline", "L16": "mistake", "L17": "cry", "L18": "Stay", "L19": "mountain", "L20": "Alps", "L21": "nonna",
       "L22": "now", "L23": "don't", "L24": "breathe", "L25": "referee", "L26": "ninety", "L27": "flame", "L28": "Low",
       "L29": "parking", "L30": "government", "L31": "Slow", "L32": "eventually", "L33": "singing", "L34": "opera",
       "L35": "bucket", "L36": "eleven", "L37": "peccato", "L38": "perfetto", "L39": "comments", "L40": "France", "L41": "Follow"}


def sub_text(x):
    s = x["text"].replace("{beep}*Cazzo!*{/beep}", "C@#%o!")
    s = re.sub(r"\*|\(pausa( lunga)?\)", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    k = KEY.get(x["id"])
    if k and k in s:
        s = s.replace(k, f"*{k}*", 1)
    return s


# ------------------------------------------------------------------ sezioni del percorso v6
bounds = [("HOOK", 0.0), ("LEAD", T["L04"]), ("BODY 1", T["L08"]), ("OPEN LOOP 1", T["L16"]), ("BODY 2", T["L19"]),
          ("OPEN LOOP 2", T["L26"]), ("BODY 3", T["L28"]), ("CTA", CS)]
bounds = [(n, round(b * 30) / 30) for n, b in bounds]

EV = [
    {"t": 0.9, "type": "title", "dur": 4.6, "text": "HOW|ITALIANS|DRINK|*COFFEE*", "y": 70, "sound": "title"},
    {"t": 0.6, "type": "rings", "dur": 2.5, "at": "cup"},
    {"t": E["L04"] + 1.3, "type": "sfx", "sound": "sip"},
    {"t": E["L04"] + 2.4, "type": "sfx", "sound": "clink"},
    {"t": WH0, "type": "sfx", "sound": "whoosh"},
    {"t": T["L06"], "type": "sfx", "sound": "choir"},
    {"t": T["L06"] + 0.5, "type": "banner", "dur": 3.0, "text": "THE *MOKA*"},
    {"t": T["L08"], "type": "badge", "dur": T["L16"] - T["L08"], "number": "1"},
    {"t": T["L09"] + 0.3, "type": "callout", "dur": 9.0, "text": "BOILER", "at": "boiler", "box": [10, 236], "tab": "blue", "sound": "label"},
    {"t": T["L10"] + 0.3, "type": "callout", "dur": 7.0, "text": "FILTER", "at": "filter", "box": [10, 150], "tab": "gold", "sound": "label"},
    {"t": T["L11"] + 0.3, "type": "callout", "dur": 5.0, "text": "TOP", "at": "top", "box": [184, 118], "tab": "coral", "sound": "label"},
    {"t": E["L12"] + 0.05, "type": "sfx", "sound": "badum"},
    {"t": T["L13"] + 1.0, "type": "sfx", "sound": "water"},
    {"t": E["L15"] + 0.05, "type": "sfx", "sound": "badum"},
    {"t": T["L17"], "type": "sfx", "sound": "sadviolin"},
    {"t": T["L19"], "type": "badge", "dur": T["L26"] - T["L19"], "number": "2"},
    {"t": T["L19"] + 0.7, "type": "sfx", "sound": "spoon"}, {"t": T["L19"] + 1.7, "type": "sfx", "sound": "spoon"},
    {"t": T["L20"] + 0.7, "type": "sfx", "sound": "spoon"},
    {"t": T["L23"], "type": "sfx", "sound": "scratch"},
    {"t": T["L23"] + 0.1, "type": "pop", "text": "NO!", "at": "filter", "color": "coral", "offset": [-40, -40], "sound": "pop"},
    {"t": T["L23"] + 0.4, "type": "callout", "dur": 4.5, "text": "NO PRESSING!", "at": "filter", "box": [128, 330], "tab": "red"},
    {"t": E["L25"] + 0.05, "type": "sfx", "sound": "badum"},
    {"t": E["L27"] + 0.05, "type": "sfx", "sound": "dundun"},
    {"t": T["L28"], "type": "badge", "dur": CS - T["L28"], "number": "3"},
    {"t": T["L28"] + 0.3, "type": "sfx", "sound": "flame"},
    {"t": E["L29"] + 0.1, "type": "sfx", "sound": "horn"},
    {"t": T["L30"] + 0.3, "type": "hud", "dur": 0.6, "label": "SLOWING..."},
    # scena "funzionamento" su blueprint (5 s): banner e passaggi numerati
    {"t": T["L30"] + 0.2, "type": "banner", "dur": 4.4, "text": "HOW IT *WORKS*", "key": "blue"},
    {"t": T["L30"] + 0.6, "type": "callout", "dur": 3.8, "text": "1 HEAT", "at": "flame", "box": [12, 330], "tab": "coral", "sound": "label"},
    {"t": T["L30"] + 1.4, "type": "callout", "dur": 3.0, "text": "2 STEAM PUSHES", "at": "boiler", "box": [160, 290], "tab": "blue", "sound": "label"},
    {"t": T["L30"] + 2.2, "type": "callout", "dur": 2.2, "text": "3 UP THROUGH COFFEE", "at": "filter", "box": [8, 200], "tab": "gold", "sound": "label"},
    {"t": T["L30"] + 3.1, "type": "callout", "dur": 1.3, "text": "4 COFFEE RISES!", "at": "top", "box": [150, 104], "tab": "teal", "sound": "label"},
    {"t": T["L33"], "type": "pop", "text": "BLUB BLUB!", "at": "moka", "color": "coral", "offset": [45, -55], "sound": "gurgle"},
    {"t": T["L33"], "type": "rings", "dur": 2.5, "at": "moka"},
    {"t": T["L34"] + 0.8, "type": "sfx", "sound": "click"},
    {"t": T["L35"] + 0.2, "type": "sfx", "sound": "pour"},
    {"t": T["L36"] + 0.2, "type": "callout", "dur": 2.8, "text": "SUGAR?", "at": "sugar", "box": [12, 330], "tab": "teal"},
    {"t": T["L36"] + 0.6, "type": "sfx", "sound": "spoon"}, {"t": T["L36"] + 1.4, "type": "sfx", "sound": "clink"},
    {"t": E["L37"] + 0.05, "type": "sfx", "sound": "badum"},
    {"t": CS + 0.4, "type": "sfx", "sound": "swish"},
    {"t": CS + 1.2, "type": "sfx", "sound": "sip"},
    {"t": T["L39"] + 1.2, "type": "pop", "text": "COMMENT!", "at": "cup", "color": "gold", "offset": [0, -70], "sound": "pop"},
    {"t": E["L40"] + 0.05, "type": "sfx", "sound": "badum"},
    {"t": TOTAL - 0.9, "type": "sfx", "sound": "clink"},
]
scenes = []
for i, (name, b0) in enumerate(bounds):
    b1 = bounds[i + 1][1] if i + 1 < len(bounds) else TOTAL
    subs = [{"text": sub_text(x), "beat": round((x["t0"] - b0) * 2, 3), "dur": round((x["t1"] - x["t0"] + 0.45) * 2, 3)}
            for x in lay if b0 <= x["t0"] < b1 and x["id"] != "L00"]     # il titolo è già scritto a schermo
    evs = []
    for e in EV:
        if b0 <= e["t"] < b1:
            e2 = {k: v for k, v in e.items() if k != "t"}
            e2["beat"] = round((e["t"] - b0) * 2, 3)
            if "dur" in e2:
                e2["dur"] = round(e2["dur"] * 2, 3)
            evs.append(e2)
    scenes.append({"name": name, "duration": round(b1 - b0, 4), "subtitle": subs, "events": evs})

# ------------------------------------------------------------------ regia di base rimappata (tempo video -> tempo regia del caffè)
C8 = T["L08"]
timemap = [
    [0, 0], [1.9, 1.9], [WH0 - 0.2, 1.95], [WH1, 2.2], [WH1 + 0.6, 2.4], [C8 - 0.3, 2.95], [C8, 4.4], [C8 + 2.0, 6.0],
    [T["L13"] - 0.1, 6.3], [T["L13"], 7.5], [T["L13"] + 2.4, 9.9], [T["L19"] - 0.1, 9.95], [T["L19"], 10.0],
    [T["L20"] + 1.0, 12.95], [T["L21"] + 2.6, 13.6], [T["L23"], 13.62], [T["L23"] + 2.0, 14.8], [T["L25"], 14.85],
    [T["L25"] + 1.8, 15.0], [E["L25"] + 0.6, 15.8], [T["L28"] - 0.1, 15.85], [T["L28"], 16.0], [T["L28"] + 0.4, 16.35],
    [T["L28"] + 1.0, 16.7], [T["L33"] - 0.1, 22.0], [T["L33"] + 1.2, 22.9], [T["L34"] + 0.5, 23.05], [T["L34"] + 1.1, 23.5],
    [T["L35"] - 0.3, 23.9], [T["L35"] + 1.3, 25.1], [T["L36"] + 0.1, 25.4], [T["L36"] + 2.9, 26.35], [CS, 26.38],
    [CS + 0.9, 28.1], [CS + 1.6, 28.75], [CS + 2.1, 28.97], [E["L40"] + 0.3, 29.0], [T["L41"] + 1.4, 29.45],
    [E["L41"] + 0.3, 29.55], [E["L41"] + 0.8, 29.95], [TOTAL, 30.0],
]
for a, b in zip(timemap, timemap[1:]):
    assert b[0] > a[0], (a, b)

# ------------------------------------------------------------------ recitazione del lupo (coordinate del modello)
FACE_CAM = -0.2
A = []
def act(t0, t1, **k): A.append({"t0": round(t0, 3), "t1": round(t1, 3), **k})
# HOOK sul balcone
# il sorso tra "coffee is not a drink" e "it's a religion": prende la tazzina, beve a occhi chiusi, la riappoggia
act(E["L04"] + 0.15, E["L04"] + 2.45, sip=1, ramp=0.5)
act(E["L04"] + 0.9, E["L04"] + 1.8, face={"lids": [1, 1], "brows": [0.6, 0.6]}, head=[-0.12, 0, 0.05])
act(T["L04"], T["L04"] + 1.8, head=[0.05, 0.25, 0.1])
act(T["L05"] - 0.1, T["L05"] + 1.4, hand={"side": 1, "at": [0.32, 0.92, 0.36]}, face={"brows": [0.6, 0.6]})
act(T["L05"] + 2.0, E["L05"] + 0.3, hand={"side": -1, "at": [-0.12, 1.25, 0.3]}, head=[-0.2, 0, 0])
# LEAD in cucina: la moka come una reliquia
act(T["L06"], E["L06"] + 0.3, mokaLift=0.22, ramp=0.35, face={"brows": [1, 1]}, turn=FACE_CAM)
act(T["L07"], E["L07"] + 0.3, turn=FACE_CAM, face={"brows": [1, -0.3]}, head=[0, 0.15, 0.12])
# BODY 1
act(T["L09"], E["L09"] + 0.2, hand={"side": 1, "at": [-0.42, 0.98, -0.32], "rub": True}, ramp=0.3)
act(T["L12"] + 0.5, E["L12"] + 0.4, turn=FACE_CAM, hand={"side": -1, "at": [-0.32, 1.02, 0.32], "wave": True}, face={"brows": [0.8, 0.8]})
act(T["L14"], E["L14"] + 0.2, turn=FACE_CAM, lean=0.12, hand={"side": -1, "at": [-0.1, 0.98, 0.34]}, face={"brows": [-0.5, 0.6]}, head=[0.05, 0, -0.15])
act(T["L15"], E["L15"] + 0.5, turn=FACE_CAM, head=[0.12, 0, 0], face={"brows": [0.9, 0.9]})
# OPEN LOOP 1: si avvicina, la lacrima, "I see you"
act(T["L16"], E["L18"] + 0.3, turn=FACE_CAM, lean=0.15)
act(T["L17"], E["L17"] + 0.2, hand={"side": -1, "at": [-0.1, 1.1, 0.33], "rub": True}, face={"lids": [0.6, 0.6], "brows": [0.8, 0.8]})
act(T["L18"] + 1.0, T["L18"] + 1.6, hand={"side": -1, "at": [-0.08, 1.1, 0.38]}, face={"lids": [0.3, 0.3]})
act(T["L18"] + 1.7, E["L18"] + 0.4, hand={"side": -1, "at": [-0.24, 0.98, 0.55]}, face={"brows": [-0.6, -0.6], "lids": [0.35, 0.35]})
# BODY 2
act(T["L20"], E["L20"] + 0.3, turn=FACE_CAM, hand={"side": -1, "at": [-0.28, 0.98, 0.4]}, face={"brows": [0.7, 0.7]})
act(T["L22"], T["L23"] - 0.05, hand={"side": -1, "world": [0.24, 1.42, -2.1], "tremble": True}, face={"brows": [-1, -1], "lids": [0.25, 0.25]}, ramp=0.3)
act(T["L24"], E["L24"] + 0.3, turn=FACE_CAM, hand={"side": 1, "at": [0.07, 0.66, 0.27]}, face={"brows": [0.9, 0.9]})
act(E["L25"] - 1.0, E["L25"] + 0.3, turn=FACE_CAM, face={"lids": [0, 1]})
# OPEN LOOP 2
act(T["L26"], E["L26"], turn=FACE_CAM, hand={"side": -1, "at": [-0.24, 0.98, 0.36], "count": True}, face={"brows": [0.5, 0.5]})
act(T["L27"], T["L27"] + 1.0, turn=FACE_CAM, lean=0.1, hand={"side": -1, "at": [-0.26, 0.9, 0.55]}, face={"brows": [1, -0.3]})
act(T["L27"] + 1.0, E["L27"] + 0.6, turn=FACE_CAM, hand={"side": -1, "at": [0.1, 0.62, 0.3]}, face={"brows": [-0.8, -0.8]})
act(T["L27"] + 1.0, E["L27"] + 0.6, hand={"side": 1, "at": [-0.1, 0.67, 0.33]})
# BODY 3
act(T["L28"] + 0.5, T["L28"] + 1.2, face={"brows": [1, 1]}, head=[0.1, 0, 0])
act(T["L31"], E["L31"] + 0.3, face={"lids": [0.55, 0.55]}, head=[-0.15, 0, 0.1])
act(T["L35"] + 0.2, E["L35"] + 0.2, face={"brows": [0.8, -0.2]})
act(T["L37"] + 1.3, T["L37"] + 2.8, turn=FACE_CAM, hand={"side": -1, "at": [-0.02, 0.98, 0.38]}, face={"lids": [0.2, 0.2], "brows": [1, 1], "ears": 1})
act(T["L37"] + 2.8, E["L37"] + 0.3, turn=FACE_CAM, head=[0, 0.35, 0], face={"brows": [0.4, 0.4]})
# CTA sul balcone
act(T["L38"], T["L38"] + 1.6, face={"lids": [1, 1]})
act(T["L39"] + 0.8, E["L39"] + 0.3, hand={"side": -1, "at": [-0.2, 0.55, 0.48]}, face={"brows": [0.7, 0.7]})
act(T["L40"] + 1.2, E["L40"] + 0.3, face={"brows": [1, -0.4]}, head=[0, 0.15, 0.12])

# ------------------------------------------------------------------ bagliore blu sugli oggetti di cui si parla
B0 = T["L30"] - 0.1                                  # scena "funzionamento" su blueprint: 5 s
GLOW = [{"t0": B0, "t1": B0 + 5.0, "obj": "moka"}, {"t0": T["L06"], "t1": E["L07"], "obj": "moka"}, {"t0": T["L08"], "t1": E["L08"] + 0.5, "obj": "moka"},
        {"t0": T["L19"], "t1": E["L19"], "obj": "jar"}, {"t0": T["L22"], "t1": E["L23"], "obj": "moka"},
        {"t0": T["L28"], "t1": E["L28"] + 0.6, "obj": "knob"}, {"t0": T["L33"], "t1": E["L34"], "obj": "moka"},
        {"t0": T["L35"], "t1": E["L35"], "obj": "cup"}, {"t0": T["L36"], "t1": E["L36"], "obj": "sugar"}]

# ------------------------------------------------------------------ camera
K = lambda t, e, g, mm, **k: {"t": round(t, 3), "eye": e, "target": g, "mm": mm, **k}
WOLF_K = [0.72, 1.12, -1.78]
cam = [
    K(0.0, [3.2, 1.24, 0.45], [3.26, 0.99, -1.7], 36), K(1.0, [3.2, 1.22, 0.25], [3.26, 0.98, -1.7], 38),
    K(T["L04"], [3.17, 1.2, 0.08], [3.26, 1.02, -1.7], 44), K(WH0, [3.2, 1.18, -0.05], [3.26, 0.98, -1.7], 44),
    K(WH1, [0.5, 1.45, 0.9], [0.45, 1.12, -2.1], 30, ease="inOutWhip"),
    K(WH1 + 1.0, [0.48, 1.42, 0.6], [0.5, 1.2, -2.0], 32), K(C8 - 0.3, [0.48, 1.4, 0.55], [0.55, 1.25, -1.95], 36),
    K(C8 - 0.034, [0.48, 1.4, 0.55], [0.55, 1.25, -1.95], 36),
    K(C8, [0.02, 1.22, -0.1], [0.17, 1.2, -2.18], 80, ease="lin"), K(C8 + 2.0, [0.1, 1.27, -0.12], [0.17, 1.27, -2.18], 80),
    K(T["L12"], [0.16, 1.28, -0.14], [0.18, 1.25, -2.18], 80),
    K(T["L12"] + 0.9, [0.35, 1.32, 0.2], [0.5, 1.15, -1.9], 42), K(E["L12"] + 0.5, [0.33, 1.32, 0.18], [0.5, 1.15, -1.9], 42),
    K(T["L13"] + 0.6, [0.12, 1.28, -0.14], [0.18, 1.24, -2.18], 80), K(T["L13"] + 2.4, [0.3, 1.3, -0.15], [0.19, 1.27, -2.18], 82),
    K(T["L14"] + 0.5, [0.42, 1.22, -0.3], WOLF_K, 42), K(E["L15"], [0.43, 1.22, -0.35], WOLF_K, 44),
    K(E["L18"], [0.45, 1.2, -0.45], WOLF_K, 50),
    K(T["L19"] + 0.6, [0.25, 1.3, -0.15], [0.17, 1.16, -2.18], 80), K(T["L19"] + 1.4, [0.1, 1.42, -0.25], [0.05, 1.52, -2.45], 80),
    K(T["L20"] + 0.8, [0.12, 1.48, -0.25], [0.18, 1.14, -2.18], 80), K(T["L21"] + 2.4, [0.14, 1.5, -0.2], [0.18, 1.12, -2.18], 86),
    K(T["L22"] + 0.3, [0.25, 1.45, -0.2], [0.3, 1.25, -2.1], 55), K(T["L23"] - 0.1, [0.25, 1.46, -0.25], [0.3, 1.27, -2.1], 62),
    K(T["L23"] + 0.5, [0.35, 1.4, -0.05], [0.42, 1.22, -2.0], 50, ease="out"), K(E["L25"], [0.37, 1.4, -0.05], [0.44, 1.2, -2.0], 48),
    K(T["L26"] + 0.6, [0.42, 1.22, -0.3], WOLF_K, 40), K(E["L27"], [0.45, 1.2, -0.45], WOLF_K, 48),
    K(T["L28"] + 0.7, [0.15, 1.15, 0.0], [0.42, 1.02, -2.05], 31),
    K(B0 - 0.1, [0.18, 1.2, -1.2], [0.18, 1.14, -2.18], 44), K(B0 + 5.0, [0.18, 1.2, -1.21], [0.18, 1.14, -2.18], 44),
    K(T["L33"] - 0.2, [0.18, 1.12, -0.15], [0.4, 1.02, -2.08], 33),
    K(T["L33"] + 0.15, [0.2, 1.1, -0.75], [0.25, 1.05, -2.1], 50, ease="out"),
    K(T["L35"] + 0.3, [0.45, 1.35, 0.3], [0.48, 1.05, -2.05], 30), K(T["L37"], [0.6, 1.35, 0.35], [0.65, 1.0, -2.0], 30),
    K(T["L37"] + 1.2, [0.55, 1.25, -0.25], WOLF_K, 38), K(E["L37"] + 0.3, [0.55, 1.25, -0.3], WOLF_K, 40),
    K(CS + 1.0, [3.1, 1.25, 0.35], [3.2, 0.98, -1.7], 34), K(T["L39"], [3.15, 1.23, 0.3], [3.22, 1.0, -1.7], 38),
    K(T["L40"] + 1.0, [3.12, 1.22, 0.2], [3.2, 1.02, -1.7], 42), K(TOTAL - 2.0, [3.18, 1.25, 0.4], [3.24, 0.99, -1.7], 37),
    K(TOTAL, [3.2, 1.24, 0.45], [3.26, 0.99, -1.7], 36),
]
for a, b in zip(cam, cam[1:]):
    assert b["t"] > a["t"], (a["t"], b["t"])

# ------------------------------------------------------------------ musica a sezioni (sezione per tappa, pause sui momenti forti)
plan = [(0.0, "A"), (bounds[2][1], "B"), (bounds[3][1], "D"), (bounds[4][1], "C"), (bounds[5][1], "D"), (bounds[6][1], "A"), (CS, "C")]
s0 = T["L30"] + 0.3
spec = {
    "name": "how_italians_make_coffee_talk", "title": "How Italians make coffee (talking)", "lang": "en", "subtitles": "en",
    "handle": "@8bititaly", "bpm": 120, "contact_every": 2.0,
    "caption": "How Italians make coffee at home ☕ Moka or espresso machine? Wrong answers only 👇 #coffee #moka #italy #8bititaly",
    "mix": {"style": "italian", "plan": plan, "music": 0.42, "fx": 0.38, "voice": 2.0, "duck": 0.62, "duck_fade": 0.5, "duck_merge": 2.0, "kick": 0.32},
    "world3d": {
        "place": "coffee", "width": 270, "height": 480, "loop_period": 8, "beat_kick": 1.0, "beat_roll": 0.8,
        "voice_layout": str(VOICE_DIR / "layout.json"),
        "timemap": timemap, "acting": A, "camera": cam, "glow": GLOW,
        "isolate": [{"t0": B0, "t1": B0 + 5.0, "style": "blueprint", "fade": 0.5}],
        "brew": [s0 + 0.1, s0 + 3.7],
        "speed": [{"t": 0, "speed": 1}, {"t": s0, "speed": 0.015625}, {"t": s0 + 2.0, "speed": 0.03125},
                  {"t": s0 + 2.5, "speed": 0.0625}, {"t": s0 + 3.0, "speed": 0.125}, {"t": s0 + 3.5, "speed": 0.25},
                  {"t": s0 + 4.0, "speed": 0.5}, {"t": s0 + 4.5, "speed": 1}],
        "punch": [0.62, WH1, C8, T["L06"], T["L23"], E["L27"] + 0.05, T["L33"], T["L37"] + 1.4, CS + 1.75],
        "whips": [[WH0, WH1]],
        "music_stops": [[E["L22"], T["L23"], 0.0], [T["L37"] + 1.3, T["L37"] + 2.8, 0.05], [E["L25"], E["L25"] + 1.0, 0.15]],
        "anchors": ["cup", "moka", "boiler", "filter", "top", "jar", "flame", "wolfHead", "sugar"],
    },
    "scenes": scenes,
}
Path("videos/coffee_talk.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
print("scritto videos/coffee_talk.json:", TOTAL, "s,", len(lay), "battute,", len(A), "azioni")

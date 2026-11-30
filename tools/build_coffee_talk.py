"""Costruisce videos/coffee_talk.json (How Italians make coffee, versione PARLATA, 90 s) dai tempi reali delle battute.

1) audio/voice/coffee_talk/lines.json: battute generate con tools/voice_kokoro.py (durate vere)
2) qui: impaginazione delle battute (sezioni del percorso v6 agganciate a mezza battuta), poi regia (timemap sulla
   regia di base del caffè), recitazione del lupo, camera, sottotitoli, grafica e suoni, tutti legati alle battute.
Uso: python3 tools/build_coffee_talk.py
"""
import json
import math
import re
from pathlib import Path

VOICE_DIR = Path("audio/voice/coffee_talk")
CUT = {"L03", "L07", "L15", "L17", "L20", "L24", "L31", "L35"}          # battute tolte per stare nei 90 s
SECTION_START = {"L04": "LEAD", "L08": "BODY 1", "L16": "OPEN LOOP 1", "L19": "BODY 2", "L26": "OPEN LOOP 2", "L28": "BODY 3"}
GAP = {"L01": 0.2, "L02": 0.35, "L05": 0.4, "L11": 0.5, "L12": 0.4, "L14": 0.4, "L18": 0.3, "L22": 1.0, "L23": 0.3,
       "L25": 0.2, "L27": 0.4, "L28": 0.4, "L29": 0.4, "L32": 0.4, "L33": 0.1, "L34": 0.3, "L37": 0.4, "L38": 0.25, "L39": 0.12, "L40": 0.12}
FIXED = {"L38": 77.5}                                                    # dopo il sorso sul balcone
TOTAL = 90.0

meta = [x for x in json.loads((VOICE_DIR / "lines.json").read_text()) if x["id"] not in CUT]
t, lay = 0.6, []
for x in meta:
    if x["id"] in SECTION_START:
        t = math.ceil((t + 0.1) / 0.5) * 0.5
    t = FIXED.get(x["id"], t)
    lay.append({"id": x["id"], "t0": round(t, 3), "t1": round(t + x["dur"], 3), "text": x["text"], "beeps": x["beeps"]})
    t += x["dur"] + GAP.get(x["id"], 0.15)
(VOICE_DIR / "layout.json").write_text(json.dumps(lay, indent=1, ensure_ascii=False))
T = {x["id"]: x["t0"] for x in lay}
E = {x["id"]: x["t1"] for x in lay}
assert E["L41"] < 89.35, E["L41"]
for x in lay:
    print(f'{x["id"]} {x["t0"]:6.2f}-{x["t1"]:6.2f}  {x["text"][:50]}')

# ------------------------------------------------------------------ sottotitoli (una parola chiave colorata per battuta)
KEY = {"L01": "STOP!", "L02": "capsule", "L04": "drink", "L05": "religion", "L06": "moka", "L08": "family", "L09": "work",
       "L10": "drama", "L11": "credit", "L12": "Franco", "L13": "valve", "L14": "crime", "L16": "mistake", "L18": "Stay",
       "L19": "mountain", "L21": "nonna", "L22": "now", "L23": "don't", "L25": "referee", "L26": "ninety", "L27": "flame",
       "L28": "Low", "L29": "parking", "L30": "government", "L32": "eventually", "L33": "singing", "L34": "opera",
       "L36": "eleven", "L37": "peccato", "L38": "perfetto", "L39": "comments", "L40": "France", "L41": "Follow"}


def sub_text(x):
    s = x["text"].replace("{beep}*Cazzo!*{/beep}", "C@#%o!")
    s = re.sub(r"\*|\(pausa( lunga)?\)", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    k = KEY.get(x["id"])
    if k and k in s:
        s = s.replace(k, f"*{k}*", 1)
    return s


# ------------------------------------------------------------------ sezioni (= "scene" del JSON: solo tratti di tempo)
bounds = [("HOOK", 0.0), ("LEAD", T["L04"]), ("BODY 1", T["L08"]), ("OPEN LOOP 1", T["L16"]), ("BODY 2", T["L19"]),
          ("OPEN LOOP 2", T["L26"]), ("BODY 3", T["L28"]), ("CTA", 75.9)]
bounds = [(n, round(b * 30) / 30) for n, b in bounds]

# eventi grafici e sonori in tempo ASSOLUTO (si convertono in battute relative alla sezione)
EV = [
    {"t": 0.9, "type": "title", "dur": 4.4, "text": "HOW|ITALIANS|MAKE|*COFFEE*", "y": 76, "sound": "title"},
    {"t": 0.6, "type": "rings", "dur": 2.5, "at": "cup"},
    {"t": 3.2, "type": "sfx", "sound": "scratch"},
    {"t": 9.4, "type": "sfx", "sound": "whoosh"},
    {"t": T["L06"], "type": "sfx", "sound": "choir"},
    {"t": T["L06"] + 0.5, "type": "banner", "dur": 3.0, "text": "THE *MOKA*"},
    {"t": T["L08"], "type": "badge", "dur": 22, "number": "1"},
    {"t": T["L09"] + 0.3, "type": "callout", "dur": 9.0, "text": "BOILER", "at": "boiler", "box": [10, 236], "tab": "blue", "sound": "label"},
    {"t": T["L10"] + 0.3, "type": "callout", "dur": 7.0, "text": "FILTER", "at": "filter", "box": [10, 150], "tab": "gold", "sound": "label"},
    {"t": T["L11"] + 0.3, "type": "callout", "dur": 5.0, "text": "TOP", "at": "top", "box": [184, 118], "tab": "coral", "sound": "label"},
    {"t": E["L12"] - 0.2, "type": "sfx", "sound": "badum"},
    {"t": T["L13"] + 0.8, "type": "sfx", "sound": "water"},
    {"t": T["L16"], "type": "sfx", "sound": "sadviolin"},
    {"t": T["L19"], "type": "badge", "dur": 28, "number": "2"},
    {"t": T["L19"] + 0.6, "type": "sfx", "sound": "spoon"}, {"t": T["L19"] + 1.5, "type": "sfx", "sound": "spoon"},
    {"t": T["L19"] + 2.3, "type": "sfx", "sound": "spoon"},
    {"t": T["L23"], "type": "sfx", "sound": "scratch"},
    {"t": T["L23"] + 0.1, "type": "pop", "text": "NO!", "at": "filter", "color": "coral", "offset": [-40, -40], "sound": "pop"},
    {"t": T["L23"] + 0.4, "type": "callout", "dur": 4.0, "text": "NO PRESSING!", "at": "filter", "box": [128, 330], "tab": "red"},
    {"t": E["L25"] - 0.1, "type": "sfx", "sound": "badum"},
    {"t": E["L27"] + 0.05, "type": "sfx", "sound": "dundun"},
    {"t": T["L28"], "type": "badge", "dur": 28, "number": "3"},
    {"t": T["L28"] + 0.3, "type": "sfx", "sound": "flame"},
    {"t": E["L29"] - 0.6, "type": "sfx", "sound": "horn"},
    {"t": T["L30"] + 0.3, "type": "hud", "dur": 0.6, "label": "SLOWING..."},
    {"t": T["L30"] + 0.6, "type": "dashed", "dur": 4.0, "at": "top", "r": [30, 22]},
    {"t": T["L33"], "type": "pop", "text": "BLUB BLUB!", "at": "moka", "color": "coral", "offset": [0, -48], "sound": "gurgle"},
    {"t": T["L33"], "type": "rings", "dur": 2.5, "at": "moka"},
    {"t": T["L34"] + 0.7, "type": "sfx", "sound": "click"},
    {"t": T["L34"] + 1.9, "type": "sfx", "sound": "pour"},
    {"t": T["L36"] + 0.2, "type": "callout", "dur": 2.6, "text": "SUGAR?", "at": "sugar", "box": [150, 300], "tab": "teal"},
    {"t": T["L36"] + 0.6, "type": "sfx", "sound": "spoon"}, {"t": T["L36"] + 1.4, "type": "sfx", "sound": "clink"},
    {"t": E["L37"] - 0.1, "type": "sfx", "sound": "badum"},
    {"t": 76.6, "type": "sfx", "sound": "swish"},
    {"t": 77.0, "type": "sfx", "sound": "sip"},
    {"t": T["L39"] + 1.2, "type": "pop", "text": "COMMENT!", "at": "cup", "color": "gold", "offset": [0, -70], "sound": "pop"},
    {"t": E["L40"] - 0.1, "type": "sfx", "sound": "badum"},
    {"t": 89.3, "type": "sfx", "sound": "clink"},
]
scenes = []
for i, (name, b0) in enumerate(bounds):
    b1 = bounds[i + 1][1] if i + 1 < len(bounds) else TOTAL
    subs = [{"text": sub_text(x), "beat": round((x["t0"] - b0) * 2, 3), "dur": round((x["t1"] - x["t0"] + 0.35) * 2, 3)}
            for x in lay if b0 <= x["t0"] < b1]
    evs = []
    for e in EV:
        if b0 <= e["t"] < b1:
            e2 = {k: v for k, v in e.items() if k != "t"}
            e2["beat"] = round((e["t"] - b0) * 2, 3)
            if "dur" in e2:
                e2["dur"] = round(e2["dur"] * 2, 3)
            evs.append(e2)
    scenes.append({"name": name, "duration": round(b1 - b0, 4), "subtitle": subs, "events": evs})

# ------------------------------------------------------------------ regia di base rimappata (T video -> t regia del caffè)
timemap = [
    [0, 0], [1.9, 1.9], [3.9, 1.9], [4.2, 2.15], [9.6, 2.19], [9.8, 2.2], [10.6, 2.4], [12.2, 2.45], [12.45, 3.0],
    [12.5, 4.4], [14.5, 6.0], [T["L13"] - 0.1, 6.3], [T["L13"], 7.5], [T["L13"] + 2.4, 9.9], [T["L19"] - 0.1, 9.95],
    [T["L19"], 10.0], [T["L19"] + 2.7, 12.95], [T["L21"] + 2.4, 13.6], [T["L23"], 13.62], [T["L23"] + 2.0, 14.8],
    [T["L25"], 14.85], [T["L25"] + 1.8, 15.0], [E["L25"], 15.8], [T["L28"] - 0.1, 15.85], [T["L28"], 16.0],
    [T["L28"] + 0.4, 16.35], [T["L28"] + 1.0, 16.7], [T["L33"] - 0.1, 22.0], [T["L33"] + 1.5, 22.9],
    [T["L34"] + 0.4, 23.05], [T["L34"] + 1.0, 23.5], [T["L34"] + 1.9, 24.0], [T["L36"] + 0.1, 25.4],
    [T["L36"] + 2.9, 26.35], [75.9, 26.38], [76.8, 28.1], [77.5, 28.75], [78.0, 28.97], [87.6, 29.0], [88.4, 29.45],
    [89.35, 29.55], [89.8, 29.95], [90.0, 30.0],
]
for a, b in zip(timemap, timemap[1:]):
    assert b[0] > a[0], (a, b)

# ------------------------------------------------------------------ recitazione del lupo (coordinate del modello)
FACE_CAM = -0.2                                     # in cucina: rivolto verso la camera
A = []
def act(t0, t1, **k): A.append({"t0": round(t0, 3), "t1": round(t1, 3), **k})
# HOOK sul balcone
act(T["L02"], T["L02"] + 2.2, hand={"side": -1, "at": [-0.26, 0.92, 0.42]}, face={"brows": [1, 0.2]})        # "Slowly" da poliziotto
act(T["L04"], T["L04"] + 1.8, head=[0.05, 0.25, 0.1])
act(T["L05"] - 0.1, T["L05"] + 1.4, hand={"side": 1, "at": [0.32, 0.92, 0.36]}, face={"brows": [0.6, 0.6]})     # "religion"
act(T["L05"] + 2.0, T["L05"] + 3.4, hand={"side": -1, "at": [-0.12, 1.25, 0.3]}, head=[-0.2, 0, 0])              # indica il cielo: "church"
# LEAD in cucina: la moka come una reliquia
act(T["L06"], T["L06"] + 1.4, mokaLift=0.22, ramp=0.35, face={"brows": [1, 1]}, turn=FACE_CAM)
# BODY 1
act(T["L09"], T["L09"] + 1.5, hand={"side": 1, "at": [-0.42, 0.98, -0.32], "rub": True}, ramp=0.3)            # tocca la caldaia
act(T["L12"] + 0.5, E["L12"] + 0.2, turn=FACE_CAM, hand={"side": -1, "at": [-0.32, 1.02, 0.32], "wave": True}, face={"brows": [0.8, 0.8]})
act(T["L14"], E["L14"], turn=FACE_CAM, lean=0.12, hand={"side": -1, "at": [-0.1, 0.98, 0.34]}, face={"brows": [-0.5, 0.6]}, head=[0.05, 0, -0.15])
# OPEN LOOP 1: si avvicina alla camera, lacrima, "I see you"
act(T["L16"], E["L18"] + 0.3, turn=FACE_CAM, lean=0.15)
act(T["L16"] + 0.6, T["L16"] + 1.6, hand={"side": -1, "at": [-0.1, 1.1, 0.33], "rub": True}, face={"lids": [0.6, 0.6], "brows": [0.8, 0.8]})
act(T["L18"] + 0.9, T["L18"] + 1.5, hand={"side": -1, "at": [-0.08, 1.1, 0.38]}, face={"lids": [0.3, 0.3]})
act(T["L18"] + 1.6, E["L18"] + 0.2, hand={"side": -1, "at": [-0.24, 0.98, 0.55]}, face={"brows": [-0.6, -0.6], "lids": [0.35, 0.35]})
# BODY 2: zampa-martello in tensione, poi "NO"
act(T["L22"], T["L23"] - 0.05, hand={"side": -1, "world": [0.24, 1.42, -2.1], "tremble": True}, face={"brows": [-1, -1], "lids": [0.25, 0.25]}, ramp=0.3)
act(T["L25"] + 0.2, T["L25"] + 2.2, turn=FACE_CAM, hand={"side": 1, "at": [0.07, 0.66, 0.27]}, face={"brows": [0.9, 0.9]})   # mano sul cuore
act(E["L25"] - 0.9, E["L25"] - 0.2, face={"lids": [0, 1]})                                                            # occhiolino: "referee"
# OPEN LOOP 2: conta, indica, braccia conserte
act(T["L26"], E["L26"], turn=FACE_CAM, hand={"side": -1, "at": [-0.24, 0.98, 0.36], "count": True}, face={"brows": [0.5, 0.5]})
act(T["L27"], T["L27"] + 1.0, turn=FACE_CAM, lean=0.1, hand={"side": -1, "at": [-0.26, 0.9, 0.55]}, face={"brows": [1, -0.3]})
act(T["L27"] + 1.0, E["L27"] + 0.4, turn=FACE_CAM, hand={"side": -1, "at": [0.1, 0.62, 0.3]}, face={"brows": [-0.8, -0.8]})
act(T["L27"] + 1.0, E["L27"] + 0.4, hand={"side": 1, "at": [-0.1, 0.67, 0.33]})
# BODY 3: "LOW!", governo (sbadiglio), "she is singing"
act(T["L28"] + 0.5, T["L28"] + 1.2, face={"brows": [1, 1]}, head=[0.1, 0, 0])
act(T["L30"] + 1.2, E["L30"] + 1.5, face={"lids": [0.5, 0.5]}, head=[-0.15, 0, 0.1])
act(T["L37"] + 1.3, T["L37"] + 2.6, turn=FACE_CAM, hand={"side": -1, "at": [-0.02, 0.98, 0.38]}, face={"lids": [0.2, 0.2], "brows": [1, 1]}, ears=1)
act(T["L37"] + 2.6, E["L37"], turn=FACE_CAM, head=[0, 0.35, 0], face={"brows": [0.4, 0.4]})
# CTA sul balcone
act(77.6, 79.4, face={"lids": [1, 1]})
act(T["L39"] + 0.8, E["L39"] + 0.3, hand={"side": -1, "at": [-0.2, 0.55, 0.48]}, face={"brows": [0.7, 0.7]})       # i commenti, giù
act(T["L40"] + 1.2, E["L40"], face={"brows": [1, -0.4]}, head=[0, 0.15, 0.12])
for a in A:                                          # le orecchie nella recitazione si scrivono dentro face
    if "ears" in a:
        a.setdefault("face", {})["ears"] = a.pop("ears")

# ------------------------------------------------------------------ camera (tempo assoluto)
K = lambda t, e, g, mm, **k: {"t": round(t, 3), "eye": e, "target": g, "mm": mm, **k}
WOLF_K = [0.72, 1.12, -1.78]
cam = [
    K(0.0, [3.2, 1.24, 0.45], [3.26, 0.99, -1.7], 36), K(1.0, [3.2, 1.22, 0.25], [3.26, 0.98, -1.7], 38),
    K(5.0, [3.18, 1.2, 0.1], [3.26, 1.0, -1.7], 42), K(9.4, [3.2, 1.18, -0.05], [3.26, 0.98, -1.7], 44),
    K(9.8, [0.5, 1.45, 0.9], [0.45, 1.12, -2.1], 30, ease="inOutWhip"),
    K(10.8, [0.48, 1.42, 0.6], [0.5, 1.2, -2.0], 32), K(12.2, [0.48, 1.4, 0.55], [0.55, 1.25, -1.95], 36),
    K(12.466, [0.48, 1.4, 0.55], [0.55, 1.25, -1.95], 36),
    K(12.5, [0.02, 1.22, -0.1], [0.17, 1.2, -2.18], 80, ease="lin"), K(14.6, [0.1, 1.27, -0.12], [0.17, 1.27, -2.18], 80),
    K(T["L12"], [0.16, 1.28, -0.14], [0.18, 1.25, -2.18], 80),
    K(T["L12"] + 0.8, [0.35, 1.32, 0.2], [0.5, 1.15, -1.9], 42), K(E["L12"], [0.33, 1.32, 0.18], [0.5, 1.15, -1.9], 42),
    K(T["L13"] + 0.6, [0.12, 1.28, -0.14], [0.18, 1.24, -2.18], 80), K(T["L13"] + 2.4, [0.3, 1.3, -0.15], [0.19, 1.27, -2.18], 82),
    K(T["L14"] + 0.4, [0.42, 1.22, -0.3], WOLF_K, 42), K(E["L14"], [0.43, 1.22, -0.35], WOLF_K, 44),
    K(E["L18"], [0.45, 1.2, -0.45], WOLF_K, 50),
    K(T["L19"] + 0.5, [0.25, 1.3, -0.15], [0.17, 1.16, -2.18], 80), K(T["L19"] + 1.2, [0.1, 1.42, -0.25], [0.05, 1.52, -2.45], 80),
    K(T["L19"] + 2.4, [0.12, 1.48, -0.25], [0.18, 1.14, -2.18], 80), K(T["L21"] + 2.0, [0.14, 1.5, -0.2], [0.18, 1.12, -2.18], 86),
    K(T["L22"] + 0.3, [0.25, 1.45, -0.2], [0.3, 1.25, -2.1], 55), K(T["L23"] - 0.1, [0.25, 1.46, -0.25], [0.3, 1.27, -2.1], 62),
    K(T["L23"] + 0.4, [0.35, 1.4, -0.05], [0.42, 1.22, -2.0], 50, ease="out"), K(E["L25"], [0.37, 1.4, -0.05], [0.44, 1.2, -2.0], 48),
    K(T["L26"] + 0.6, [0.42, 1.22, -0.3], WOLF_K, 40), K(E["L27"], [0.45, 1.2, -0.45], WOLF_K, 48),
    K(T["L28"] + 0.6, [0.15, 1.15, 0.0], [0.42, 1.02, -2.05], 31), K(T["L33"] - 0.2, [0.18, 1.12, -0.15], [0.4, 1.02, -2.08], 33),
    K(T["L33"] + 0.1, [0.2, 1.1, -0.75], [0.25, 1.05, -2.1], 50, ease="out"),
    K(T["L34"] + 1.8, [0.45, 1.35, 0.3], [0.48, 1.05, -2.05], 30), K(T["L37"], [0.6, 1.35, 0.35], [0.65, 1.0, -2.0], 30),
    K(T["L37"] + 1.2, [0.55, 1.25, -0.25], WOLF_K, 38), K(E["L37"], [0.55, 1.25, -0.3], WOLF_K, 40),
    K(77.0, [3.1, 1.25, 0.35], [3.2, 0.98, -1.7], 34), K(80.0, [3.15, 1.23, 0.3], [3.22, 1.0, -1.7], 38),
    K(84.0, [3.12, 1.22, 0.2], [3.2, 1.02, -1.7], 42), K(88.0, [3.18, 1.25, 0.4], [3.24, 0.99, -1.7], 37),
    K(90.0, [3.2, 1.24, 0.45], [3.26, 0.99, -1.7], 36),
]
for a, b in zip(cam, cam[1:]):
    assert b["t"] > a["t"], (a["t"], b["t"])

s0 = T["L30"] + 0.3
spec = {
    "name": "how_italians_make_coffee_talk", "title": "How Italians make coffee (talking)", "lang": "en", "subtitles": "en",
    "handle": "@8bititaly", "bpm": 120, "contact_every": 1.5,
    "caption": "How Italians make coffee at home ☕ Moka or espresso machine? Wrong answers only 👇 #coffee #moka #italy #8bititaly",
    "world3d": {
        "place": "coffee", "width": 270, "height": 480, "loop_period": 8,
        "voice_layout": str(VOICE_DIR / "layout.json"),
        "timemap": timemap, "acting": A, "camera": cam,
        "brew": [s0 + 0.1, s0 + 4.4],
        "speed": [{"t": 0, "speed": 1}, {"t": s0, "speed": 0.015625}, {"t": s0 + 2.0, "speed": 0.03125},
                  {"t": s0 + 2.5, "speed": 0.0625}, {"t": s0 + 3.0, "speed": 0.125}, {"t": s0 + 3.5, "speed": 0.25},
                  {"t": s0 + 4.0, "speed": 0.5}, {"t": s0 + 4.5, "speed": 1}],
        "punch": [0.62, 9.8, 12.5, T["L06"], T["L23"], E["L27"] + 0.05, T["L33"], T["L37"] + 1.4, 77.6],
        "whips": [[9.4, 9.8]],
        "music_stops": [[T["L01"] - 0.05, T["L01"] + 0.6, 0.05], [E["L22"], T["L23"], 0.0], [T["L37"] + 1.3, T["L37"] + 2.6, 0.05]],
        "anchors": ["cup", "moka", "boiler", "filter", "top", "jar", "flame", "wolfHead", "sugar"],
    },
    "scenes": scenes,
}
Path("videos/coffee_talk.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
print("scritto videos/coffee_talk.json:", round(sum(s["duration"] for s in scenes), 3), "s,", len(lay), "battute,", len(A), "azioni")

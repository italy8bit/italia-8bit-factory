"""Test v4 del direttore di camera (Compito 4)."""
import json
from pathlib import Path

import numpy as np

from engine.motion.beat import BeatClock
from engine.motion.director import Director, directional_blur

ROOT = Path(__file__).resolve().parents[2]
START = {"eye": [0, 2, 10], "target": [0, 1, 0], "mm": 30}


def spec(moves, **kw):
    return dict({"start": START, "moves": moves, "duration": 8}, **kw)


def path(d, t0=0, t1=8):
    return [d.state(i / 30) for i in range(int(t0 * 30), int(t1 * 30))]


def test_camera_continua_senza_salti_e_mai_ferma():
    d = Director(spec([
        {"type": "crane", "at_beat": 0, "beats": 4, "to": {"eye": [1, 4, 8], "target": [0, 1, 0]}},
        {"type": "orbit", "at_beat": 4, "beats": 4, "pivot": [0, 1, 0], "to": {"eye": [6, 2, 6]}},
        {"type": "push_in", "at_beat": 8, "beats": 4, "ease": "outQuart", "to": {"eye": [3, 1.8, 3], "mm": 45}}]))
    ps = path(d)
    steps = [np.linalg.norm(b.eye - a.eye) for a, b in zip(ps, ps[1:])]
    # un salto = un passo molto più lungo dei vicini (la velocità cambia sempre in modo graduale)
    for i in range(1, len(steps) - 1):
        assert steps[i] < 2.5 * max(steps[i - 1], steps[i + 1]) + 1e-3, f"salto di camera al fotogramma {i}"
    assert min(steps) > 1e-5, "camera ferma (la deriva deve tenerla in moto)"


def test_ease_in_out_agli_estremi_della_mossa():
    d = Director(spec([{"type": "dolly", "at_beat": 0, "beats": 4, "to": {"eye": [0, 2, 4]}}],
                      drift={"eye": 0, "target": 0, "roll": 0}, punch_beats=[]))
    v = lambda t: np.linalg.norm(d.state(t + 1 / 30).eye - d.state(t).eye)
    assert v(0) < 0.1 * v(1.0) and v(2 - 1 / 30) < 0.1 * v(1.0)


def test_colpo_di_camera_sul_battito_forte():
    c = BeatClock()
    d = Director(spec([], punch_beats=[4]), c)
    fr = np.arange(50, 80)
    p = [d.punch(f / 30) for f in fr]
    assert abs(fr[int(np.argmax(p))] - 60) <= 1 and abs(max(p) - 1.5) < 0.05
    assert d.punch(c.beat_time(4) + 13 / 30) < 0.15 * 1.5    # rientra in 10-12 fotogrammi


def test_regole_validate():
    ok = Director(spec([{"type": "dolly", "at_beat": 0, "beats": 4, "to": {"eye": [0, 2, 8]}},
                        {"type": "whip", "at_beat": 4, "dur": 0.4, "angle": 60}]))
    assert ok.validate(8) == []
    bad = Director(spec([{"type": "dolly", "at_beat": 0, "beats": 4, "ease": "linear", "to": {"eye": [0, 2, 8]}},
                         {"type": "cut", "at_beat": 5, "dur": 0, "to": {"eye": [5, 2, 5]}},
                         {"type": "cut", "at_beat": 8, "dur": 0, "to": {"eye": [5, 2, 4]}},
                         {"type": "whip", "at_beat": 12, "dur": 0.8}]))
    msg = " ".join(bad.validate(8))
    assert "lineare" in msg and "battuta" in msg and "massimo 1 ogni 5 s" in msg and "whip-pan" in msg


def test_whip_sfoca_solo_nella_direzione_del_moto():
    d = Director(spec([{"type": "whip", "at_beat": 4, "dur": 0.4, "angle": 70}]))
    vx, vy = d.whip_blur(2.2, 270, 480)
    assert abs(vx) > 5 and abs(vy) < 0.2 * abs(vx)
    assert d.whip_blur(1.0, 270, 480) == (0.0, 0.0)
    img = np.zeros((20, 40, 3), np.uint8)
    img[:, 20] = 255
    out = directional_blur(img, 8, 0)
    assert out[:, 16:25].any() and (out[:, 20] < 255).all()         # si allarga solo in orizzontale
    assert (out.sum(axis=(1, 2)) == out[0].sum()).all()


def test_tuffo_attraversa_l_oggetto():
    d = Director(spec([{"type": "dive", "at_beat": 0, "beats": 4, "through": [0, 1.5, 0], "split": 0.5,
                        "to": {"eye": [0, 1.5, -10], "target": [0, 1, -20]}}], drift={"eye": 0, "target": 0, "roll": 0}))
    dist = [np.linalg.norm(d.base(i / 30).eye - np.array([0, 1.5, 0])) for i in range(61)]
    assert min(dist) < 0.05 and d.base(2.0).eye[2] < -9.9


def test_passaggio_assoluto_relativo_senza_salti():
    subj = lambda t: np.array([0, 0, -10 + 2 * t])
    d = Director(spec([{"type": "crane", "at_beat": 0, "beats": 4, "to": {"eye": [0, 2, 2]}},
                       {"type": "orbit", "at_beat": 4, "beats": 4, "rel": True, "pivot": [0, 1, 0],
                        "to": {"eye": [4, 2, 3]}}], drift={"eye": 0, "target": 0, "roll": 0}),
                 subject=subj)
    assert np.linalg.norm(d.base(2.0 - 1e-6).eye - d.base(2.0).eye) < 1e-3


def test_video_di_prova_v4_conforme():
    spec_v = json.loads((ROOT / "videos" / "v4_prova_trastevere.json").read_text())
    cam = dict(spec_v["scenes"][0]["params"]["camera3d"], duration=5)
    assert Director(cam).validate(5) == []

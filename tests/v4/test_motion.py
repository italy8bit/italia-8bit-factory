"""Test v4 della libreria del movimento (Compito 3)."""
import json
import math
from pathlib import Path

import numpy as np
import pytest

from engine.motion import easing as E
from engine.motion.beat import BeatClock
from engine.motion.events import scene_hits
from engine.motion.hit import Hit, Variation, breath, envelope, limit_density

ROOT = Path(__file__).resolve().parents[2]
XS = np.linspace(0, 1, 201)


@pytest.mark.parametrize("name", sorted(E.EASES))
def test_curve_estremi_e_non_lineari(name):
    f = E.EASES[name]
    assert abs(f(0.0)) < 1e-9 and abs(f(1.0) - 1) < 1e-9
    ys = np.array([f(x) for x in XS])
    assert np.abs(ys - XS).max() > 0.02, f"{name} è praticamente lineare"


@pytest.mark.parametrize("name", ["smootherstep", "inOutCubic", "inOutSine"])
def test_ease_in_out_partono_e_arrivano_piano(name):
    f = E.EASES[name]
    h = 1e-3
    assert f(h) / h < 0.05 and (1 - f(1 - h)) / h < 0.05


def test_lineare_vietata():
    with pytest.raises(ValueError):
        E.ease("linear", 0.5)
    assert "linear" not in E.EASES


@pytest.mark.parametrize("ov", [0.08, 0.10, 0.12])
def test_out_back_overshoot(ov):
    peak = max(E.out_back(x, ov) for x in XS)
    assert abs(peak - 1 - ov) < 0.004


@pytest.mark.parametrize("zeta", [0.5, 0.6, 0.7])
def test_molla_smorzata(zeta):
    ys = [E.spring_release(x, zeta) for x in XS]
    assert abs(ys[0] - 1) < 1e-9 and abs(ys[-1]) < 1e-9
    assert -0.2 < min(ys) < 0, "deve fare un piccolo rimbalzo sotto lo zero"


def test_nessuna_mossa_lineare_nei_video():
    """Nessun JSON di video o inquadratura usa una transizione lineare."""
    for p in list((ROOT / "videos").glob("*.json")) + list((ROOT / "shots").glob("*.json")):
        txt = p.read_text(encoding="utf-8")
        assert '"linear"' not in txt.replace(" ", ""), f"{p.name}: ease lineare"


def test_beatclock():
    c = BeatClock()
    assert c.beat_frames == 15 and c.bar_frames == 60
    assert c.beat_index(0.49) == 0 and c.beat_index(0.5) == 1
    assert c.bar_index(2.0) == 1 and c.beat_in_bar(2.0) == 1 and c.beat_in_bar(2.5) == 2
    assert c.next_beat(0.51) == 1.0 and c.next_beat(0.51, 2) == 0.75
    assert c.eighth_time(3) == 0.75 and abs(c.phase(0.75) - 0.5) < 1e-9
    assert c.on_beat(30) and not c.on_beat(37)


@pytest.mark.parametrize("beat", [1, 4, 7, 13])
def test_massimo_del_colpetto_sul_battito(beat):
    c = BeatClock()
    tb = c.beat_time(beat)
    h = Hit(tb, level="snare", var=Variation.of("scooter"))
    frames = np.arange(c.frame_of(tb) - 8, c.frame_of(tb) + 16)
    vals = [h.value(f / 30) for f in frames]
    fpeak = frames[int(np.argmax(vals))]
    assert abs(fpeak - c.frame_of(tb)) <= 1
    # anticipo: prima del massimo c'è un contro-movimento negativo
    assert min(vals[:8]) < 0
    # secondario in ritardo di 2-4 fotogrammi
    sec = [h.secondary(f / 30) for f in frames]
    assert 2 <= frames[int(np.argmax(sec))] - fpeak <= 5


def test_squash_volume_costante():
    h = Hit(1.0, 0.06)
    for t in np.linspace(0.8, 1.5, 30):
        sx, sy = h.squash(t)
        assert abs(sx * sx * sy - 1) < 1e-9


def test_variazione_ripetibile_e_diversa():
    a1, a2, b = Variation.of("flag", 8), Variation.of("flag", 8), Variation.of("pigeon", 8)
    assert a1 == a2 and a1 != b
    for v in (a1, b):
        assert 0.85 <= v.amp <= 1.15 and 0 <= v.phase_f <= 3 and 0.9 <= v.dur <= 1.1 and 2 <= v.breath_period <= 4
    c = BeatClock()
    targets = {"scooter": {"levels": ["kick"]}, "flag": {"levels": ["hat"]}}
    h1 = scene_hits(4, c, targets, [], "scooter")
    h2 = scene_hits(4, c, targets, [], "scooter")
    assert [x.value(1.0) for x in h1["flag"]] == [x.value(1.0) for x in h2["flag"]]


def test_respiro_sine():
    v = Variation.of("lamp")
    ys = [breath(t, v) for t in np.linspace(0, 8, 400)]
    assert max(ys) > 0.009 and min(ys) < -0.009


def test_limite_di_densita():
    c = BeatClock()
    hits = [Hit(c.beat_time(0), level="kick", target=f"obj{i}") for i in range(8)]
    hits.append(Hit(c.beat_time(0), level="bar", target="scooter"))
    keep = limit_density(hits, max_per_bar=4, subject="scooter")
    assert len({h.target for h in keep}) == 4 and "scooter" in {h.target for h in keep}
    sc = [h for h in keep if h.target == "scooter"][0]
    bg = [h for h in keep if h.target != "scooter"][0]
    assert bg.amp == pytest.approx(Hit(0, level="kick").amp * 0.5) and sc.amp == Hit(0, level="bar").amp


def test_envelope_a_riposo():
    assert envelope(-6) == 0 and envelope(20) == 0 and abs(envelope(0) - 1) < 1e-9

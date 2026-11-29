"""Curve di easing v4. Regola: nessuna transizione lineare nel motore.

Tutte le funzioni prendono x in [0, 1] (valori fuori vengono limitati) e danno 0 in 0 e 1 in 1,
tranne la molla di rilascio (`spring_release`) che va da 1 a 0 con un piccolo rimbalzo.
Default per i percorsi: smootherstep (derivata prima e seconda nulle agli estremi).
"""
from __future__ import annotations

import math


def _c(x: float) -> float:
    return 0.0 if x <= 0 else 1.0 if x >= 1 else float(x)


def smootherstep(x: float) -> float:
    x = _c(x)
    return x * x * x * (x * (x * 6 - 15) + 10)


def in_out_cubic(x: float) -> float:
    x = _c(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def in_out_sine(x: float) -> float:
    x = _c(x)
    return -(math.cos(math.pi * x) - 1) / 2


def out_quart(x: float) -> float:
    """Per gli arrivi: parte veloce e si posa morbida."""
    return 1 - (1 - _c(x)) ** 4


def in_cubic(x: float) -> float:
    """Per le uscite (ease-in): parte piano e accelera fuori."""
    return _c(x) ** 3


def out_cubic(x: float) -> float:
    return 1 - (1 - _c(x)) ** 3


def _back_c1(overshoot: float) -> float:
    """Costante della curva ease-out-back che produce il superamento richiesto (0.10 = 10 %)."""
    lo, hi = 0.0, 6.0
    for _ in range(50):
        mid = (lo + hi) / 2
        c3 = mid + 1
        # massimo di 1 + c3 (x-1)^3 + c1 (x-1)^2: in x-1 = -2 c1 / (3 c3)
        u = -2 * mid / (3 * c3)
        peak = 1 + c3 * u ** 3 + mid * u * u
        lo, hi = (mid, hi) if peak - 1 < overshoot else (lo, mid)
    return (lo + hi) / 2


_BACK_CACHE: dict[float, float] = {}


def out_back(x: float, overshoot: float = 0.10) -> float:
    """Entrata con superamento (overshoot 8-12 % di default 10 %), poi si posa su 1."""
    overshoot = min(max(overshoot, 0.0), 0.5)
    c1 = _BACK_CACHE.get(overshoot)
    if c1 is None:
        c1 = _BACK_CACHE[overshoot] = _back_c1(overshoot)
    u = _c(x) - 1
    return 1 + (c1 + 1) * u ** 3 + c1 * u * u


def spring_release(x: float, zeta: float = 0.6, cycles: float = 0.75) -> float:
    """Molla smorzata che rilascia da 1 a 0 (rapporto di smorzamento 0,5-0,7).

    Passa sotto lo zero una volta (rimbalzo di circa e^(-pi*zeta/sqrt(1-zeta^2)), ~9 % con zeta 0,6)
    e arriva esattamente a 0 in x = 1 grazie a una finestra smootherstep sull'ultimo 30 %."""
    x = _c(x)
    zeta = min(max(zeta, 0.3), 0.95)
    wd = 2 * math.pi * cycles                       # pulsazione smorzata sull'intervallo [0, 1]
    w = wd / math.sqrt(1 - zeta * zeta)
    k = zeta / math.sqrt(1 - zeta * zeta)
    d = math.exp(-zeta * w * x) * (math.cos(wd * x) + k * math.sin(wd * x))
    return d * (1 - smootherstep((x - 0.7) / 0.3))


def linear_explicit(x: float) -> float:
    """LINEARE, ESPLICITO: da usare SOLO dove serve una proporzione esatta (es. scorrimento del tempo,
    avanzamento di una barra di caricamento), MAI per percorsi o movimenti visibili."""
    return _c(x)


# curve ammesse per percorsi e transizioni (la lineare NON è qui di proposito)
EASES = {
    "smootherstep": smootherstep,
    "inOutCubic": in_out_cubic,
    "inOutSine": in_out_sine,
    "outQuart": out_quart,
    "outBack": out_back,
    "inCubic": in_cubic,
    "outCubic": out_cubic,
}
DEFAULT = "smootherstep"


def ease(name: str | None, x: float) -> float:
    if name in (None, "", "default"):
        name = DEFAULT
    if name == "linear":
        raise ValueError("Transizione lineare vietata (v4): usa una curva con ease in/out")
    return EASES[name](x)


def lerp(a, b, k):
    """Interpolazione tra a e b con un fattore k GIÀ passato per una curva di easing."""
    return a + (b - a) * k

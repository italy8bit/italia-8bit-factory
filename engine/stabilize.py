"""Stabilizzatore anti-fremito (ritardo di 1 fotogramma).

Se un pixel fa A -> B -> A in tre fotogrammi consecutivi, il B isolato è un
"fremito" di campionamento (uno spigolo che sfiora il centro del pixel per un
solo fotogramma): lo si sostituisce con A. Interviene solo se i tre fotogrammi
appartengono alla stessa scena e la camera non sta facendo una mossa veloce.
"""
from __future__ import annotations

import numpy as np


class Deflicker:
    def __init__(self):
        self.buf: list[tuple[np.ndarray, object, bool]] = []
        self.fixed = 0

    def push(self, frame: np.ndarray, group: object = None, allow=True):
        """Aggiunge un fotogramma; restituisce il fotogramma precedente stabilizzato (o None).
        allow: bool oppure maschera (H, W) dei pixel dove si può intervenire."""
        self.buf.append((frame, group, allow))
        if len(self.buf) < 2:
            return None
        if len(self.buf) == 3:
            (a, ga, _), (b, gb, ok), (c, gc, _) = self.buf
            if np.any(ok) and ga is gb is gc:
                m = np.all(a == c, axis=-1) & np.any(a != b, axis=-1) & ok
                if m.any():
                    b = b.copy()
                    b[m] = a[m]
                    self.fixed += int(m.sum())
                    self.buf[1] = (b, gb, ok)
            self.buf.pop(0)
            return self.buf[0][0]
        return self.buf[0][0]

    def flush(self):
        return self.buf[-1][0] if self.buf else None

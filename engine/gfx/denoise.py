"""DENOISE leggero per la pixel art (stile v2): toglie i pixel "rumore" isolati senza sfocare.
Un pixel viene sostituito solo se almeno 3 dei 4 vicini hanno lo STESSO colore e la differenza di luminosità è
piccola (< `soft`): così spariscono la grana e il dithering sparso sulle superfici, mentre restano i dettagli voluti
(luce negli occhi, bordi, contorni) che sono molto più contrastati. Due passate."""
import numpy as np

LUMW = np.array([0.299, 0.587, 0.114], np.float32)


def denoise(img: np.ndarray, soft: float = 34.0, passes: int = 2, keep: np.ndarray | None = None) -> np.ndarray:
    out = img.copy()
    for _ in range(passes):
        p = np.pad(out, ((1, 1), (1, 1), (0, 0)), mode="edge")
        nb = [p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]
        key = [((n[..., 0].astype(np.int32) << 16) | (n[..., 1].astype(np.int32) << 8) | n[..., 2]) for n in nb]
        best, cnt = key[0], np.zeros(out.shape[:2], np.int8)
        for k in key:
            c = sum((k == q).astype(np.int8) for q in key)
            upd = c > cnt
            best = np.where(upd, k, best); cnt = np.where(upd, c, cnt)
        rep = np.stack([(best >> 16) & 255, (best >> 8) & 255, best & 255], -1).astype(np.uint8)
        dl = np.abs(out.astype(np.float32) @ LUMW - rep.astype(np.float32) @ LUMW)
        m = (cnt >= 3) & (dl < soft) & (rep != out).any(-1)
        if keep is not None:
            m &= ~keep
        out[m] = rep[m]
    return out

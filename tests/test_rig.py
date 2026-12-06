"""Test dello scheletro 2D del Lupo base v2.
1) il disegno del lupo base è ancora identico all'immagine approvata (pixel per pixel);
2) i giunti di riposo coincidono con i punti che il disegno usa (spalla, gomito, polso, testa, coda);
3) cinematica diretta: posa vuota = riposo, le ossa non si allungano, i figli seguono il genitore;
4) limiti speculari tra sinistra e destra, posa uguale in tutte le viste.
Uso: python3 -m tests.test_rig"""
import math

import numpy as np
from PIL import Image

from characters import rig
from characters.base import lupo_base_v2 as B


def check(cond, msg):
    print(("OK   " if cond else "ERRORE ") + msg)
    return bool(cond)


def main():
    ok = True
    # 1) immagine approvata
    ref = np.array(Image.open("reference/lupo_base/lupo_base_v2_3viste.png").convert("RGB"))[::4, ::4]
    F = B.Fig(480, 250, B.palette("notte", eyes="verde"))
    B.body_front(F, 96, 238, 1.2)
    B.body_side(F, 250, 238, 1.2)
    B.body_front(F, 390, 238, 1.2, back=True)
    diff = int((ref != F.rgb).any(axis=2).sum())
    ok &= check(diff == 0, f"lupo base identico all'immagine approvata ({diff} pixel diversi)")
    # 2) giunti = punti del disegno
    J = rig.rest_joints("front")
    for s, sd in ((1, "l"), (-1, "r")):
        S, E, W, _ = B.arm_chain(0, 0, 1, s, 0, 0)
        ok &= check(np.allclose(J[f"shoulder_{sd}"], S) and np.allclose(J[f"elbow_{sd}"], E)
                    and np.allclose(J[f"wrist_{sd}"], W), f"braccio {sd}: spalla, gomito, polso come nel disegno")
    ok &= check(J["head"] == (0.0, float(B.HEAD_Y)), "centro della testa come nel disegno")
    ok &= check(np.allclose(J["tail0"], B.TPOSE["tail"][0]) and np.allclose(J["tail4"], B.TPOSE["tail"][-1]),
                "coda: inizio e punta come nel disegno")
    # 3) cinematica diretta
    for v in ("front", "side", "back"):
        r0, r1 = rig.rest_joints(v), rig.solve(v)
        ok &= check(all(np.allclose(r0[n], r1[n]) for n in r0), f"{v}: posa vuota = riposo ({len(rig.bones(v))} ossa)")
    pose = {"arm_l": -60, "forearm_l": -90, "spine": 10, "neck": -15, "thigh_r": 20, "tail2": 30}
    P = rig.solve("front", pose)
    lens_ok = all(abs(math.dist(P[b.a], P[b.b]) - math.dist(J[b.a], J[b.b])) < 1e-6 for b in rig.bones("front"))
    ok &= check(lens_ok, "con una posa le ossa non cambiano lunghezza")
    moved = not np.allclose(P["wrist_l"], J["wrist_l"]) and not np.allclose(P["eartip_l"], J["eartip_l"])
    ok &= check(moved, "i figli seguono il genitore (polso col braccio, orecchio con schiena e collo)")
    # 4) simmetria e viste
    L = {b.name: b.lim for b in rig.bones("front")}
    sym = all(L[n] == (-L[n[:-1] + "r"][1], -L[n[:-1] + "r"][0]) for n in L if n.endswith("_l"))
    ok &= check(sym, "limiti speculari tra sinistra e destra")
    Pb = rig.solve("back", pose)
    ok &= check(all(np.allclose((-P[n][0], P[n][1]), Pb[n]) for n in P), "vista da dietro = davanti specchiato con la stessa posa")
    c = rig.clamp("front", {"forearm_l": -300, "forearm_r": 300, "x": 5})
    ok &= check(c["forearm_l"] == -150 and c["forearm_r"] == 150 and c["x"] == 5, "clamp rispetta i limiti")
    # 5) fase 2: il lupo disegnato dalla posa vuota = lupo base
    from characters import lupo_pose
    F1 = B.Fig(200, 250, B.palette("notte", eyes="verde")); B.body_front(F1, 100, 238, 1.2)
    F2 = B.Fig(200, 250, B.palette("notte", eyes="verde")); lupo_pose.draw_front(F2, 100, 238, 1.2, {})
    ok &= check((F1.rgb == F2.rgb).all(), "fase 2: posa vuota = lupo base (0 pixel diversi)")
    print("\nTUTTO OK" if ok else "\nCI SONO ERRORI")
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)

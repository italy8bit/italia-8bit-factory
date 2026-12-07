"""Test dell'animazione di Alex (fase 1, fermo ma vivo): python3 -m tests.test_alex_anim"""
import numpy as np

from characters import alex_anim as AA

N = AA.LOOP * AA.FPB


def main():
    ok = True
    for view, x in AA.VISTE:
        fr = lambda f: AA.frame(view, f, x, AA.G0, AA.K0, AA.PW, AA.PH)
        d = int((fr(0) != fr(N)).any(axis=2).sum())
        tw = all(np.array_equal(fr(f), fr(f + 1)) for f in range(0, N, 10))
        # spostamenti sempre a pixel interi di schermo
        intero = all(abs(v * AA.K0 - round(v * AA.K0)) < 1e-9
                     for f in range(0, N, 2) for (dx, dy, _) in AA.posa(view, f, AA.K0).values() for v in (dx, dy))
        r = d == 0 and tw and intero
        ok &= r
        print("OK  " if r else "NO  ", f"{view}: loop chiuso ({d} px diversi), pose tenute 2 fotogrammi, pixel interi")
    print("TUTTO OK" if ok else "ERRORI")
    assert ok


if __name__ == "__main__":
    main()

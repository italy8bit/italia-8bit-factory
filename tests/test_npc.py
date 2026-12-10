"""Test degli NPC: viste diverse, 4 bocche diverse, palpebre come Alex, fluttuazione in loop a pixel interi."""
import numpy as np

from characters import npc


def main():
    for n in npc.ORDINE:
        fr, bk = npc.figura(n, "davanti"), npc.figura(n, "dietro")
        assert (fr != bk).any(axis=2).sum() > 300, n
        bocche = [npc.volto_crop(n, talk=t) for t in range(4)]
        for i in range(4):
            for j in range(i + 1, 4):
                assert (bocche[i] != bocche[j]).any(), (n, i, j)
        chiusi = npc.volto_crop(n, lid=1.0)
        assert (chiusi != bocche[0]).any(), n
        N = npc.LOOP_FLUTTUA * npc.FPB
        h = [npc.fluttua(f, n) for f in range(N + 1)]
        assert h[0] == h[N], n                                   # loop perfetto
        assert all(float(v).is_integer() for v in h), n          # pixel interi
        assert all(h[f] == h[f + 1] for f in range(0, N, 2)), n  # pose a due
        assert max(h) == 3 and min(h) == 0, n
        L = npc.LOOP_CIGLIA * npc.FPB
        lids = [npc.palpebra(f, n) for f in range(L)]
        assert 1.0 in lids and lids.count(0.0) > L * 0.8, n
        print(f"  {n:6s} ok  fluttua {sorted(set(h))}  battiti {lids.count(1.0) // 4}  "
              f"pixel diversi davanti/dietro {(fr != bk).any(axis=2).sum()}")
    print("  OK")


if __name__ == "__main__":
    main()

"""ALEX DONGHI: costume di Colombo (APPROVATO da Giulio il 14/12/2026, senza mantello; video "Columbus").

Il disegno approvato di Alex (`characters/alex.py`) NON cambia: testa, muso, occhi, orecchie, proporzioni, foulard e
coda restano quelli. Il costume si dipinge a strati tra i pezzi di Alex, nell'ordine giusto per ogni vista:
- mantello: dietro al corpo (davanti, 3/4, profilo) oppure sopra la schiena (dietro, 3/4 da dietro), coda sempre fuori;
- tunica con cintura e fibbia: sopra il busto, sotto le braccia e sotto il foulard (il foulard rosso resta visibile);
- berretto morbido: in cima alla testa, TRA le orecchie (le orecchie restano fuori, Bibbia 2.13).
Le forme si ricavano dalle sagome vere di Alex (busto e testa disegnati da soli in un foglio di appoggio), quindi
seguono pose e viste senza misure a mano. Stessa pittura: luce da alto-sinistra, toni a gradini, contorno scuro.

Foglio: python3 -m characters.alex_costumi -> output/columbus/02_costume_colombo.png
"""
from __future__ import annotations

import numpy as np

from characters import alex as A
from characters.base import lupo_base_v2 as B

# colori (proposta): mantello marrone scuro con fodera crema, tunica verde bosco, cintura di cuoio, fibbia d'oro,
# berretto nero-prugna. Niente rosso: il rosso resta del foulard.
RAMPE = {
    "mantello": B._r("#1e120c", "#3a2214", "#5a361e", "#7a4e2c", "#9a6a3e"),
    "fodera": B._r("#8a7a5e", "#b8a684", "#dccaa4"),
    "tunica": B._r("#0e2418", "#1c3e28", "#2c5a3a", "#40784e", "#5e9868"),
    "cuoio": B._r("#24140a", "#4a2a14", "#6e4222"),
    "oro": B._r("#6e4a10", "#a8761c", "#d9a62e", "#f0c850"),
    "berretto": B._r("#0c0a10", "#1c1822", "#302a38", "#4a4254"),
}
BODY = {"davanti": "pelle del corpo", "dietro": "pelle del corpo", "34": "pelle del busto", "34dietro": "pelle del busto",
        "profilo": "busto"}
FRONTALI = ("davanti", "34", "profilo")          # viste in cui il mantello sta dietro al corpo


def _ramps(F):
    for n, r in RAMPE.items():
        F.P.setdefault(n, r)


def _mask(F, x, g, k, view, nomi, **kw):
    """Sagoma di alcuni pezzi di Alex (disegnati da soli in un foglio di appoggio della stessa misura)."""
    S = B.Fig(F.w, F.h, F.P)
    S.alpha[:] = 0
    A.draw(S, x, g, k, view, solo=set(nomi), **kw)
    return S.alpha > 0


def _bbox(m):
    ys, xs = np.nonzero(m)
    return xs.min(), xs.max(), ys.min(), ys.max()


def mantello(F, x, g, k, view, busto, specchio=False):
    """Mantello che scende dalle spalle fin sotto le ginocchia, un po' svasato, con l'orlo mosso."""
    x0, x1, y0, y1 = _bbox(busto)
    top = y0 + 0.12 * (y1 - y0)
    hem = g - (20 if view in ("davanti", "34") else 14) * k
    s = -1 if specchio else 1
    if view in ("davanti", "dietro"):
        w0, w1, cx = (x1 - x0) * 0.5 + 3 * k, (x1 - x0) * 0.5 + 20 * k, (x0 + x1) / 2
        pts = [(cx - w0, top), (cx + w0, top), (cx + w1, hem), (cx + w1 * 0.5, hem + 3 * k), (cx, hem),
               (cx - w1 * 0.5, hem + 3 * k), (cx - w1, hem)]
    elif view in ("34", "34dietro"):
        cx = (x0 + x1) / 2 + s * (-3 if view == "34" else 3) * k
        w0, w1 = (x1 - x0) * 0.5 + 2 * k, (x1 - x0) * 0.5 + 16 * k
        pts = [(cx - w0, top), (cx + w0, top), (cx + w1 * 0.9, hem), (cx + w1 * 0.3, hem + 3 * k), (cx - w1 * 0.4, hem),
               (cx - w1, hem + 2 * k)]
    else:                                         # profilo: scende lungo la schiena (verso -x se guarda a destra)
        back = x0 if not specchio else x1
        pts = [(back + s * 10 * k, top), (back - s * 2 * k, top + 4 * k), (back - s * 12 * k, hem), (back - s * 4 * k, hem + 3 * k),
               (back + s * 8 * k, hem), (back + s * 14 * k, top + 20 * k)]
    m = B.poly(F, pts)
    u = (F.X - min(p[0] for p in pts)) / max(1.0, (max(p[0] for p in pts) - min(p[0] for p in pts)))
    pieghe = 0.5 + 0.18 * np.sin(u * np.pi * 7)                       # pieghe verticali morbide
    v = np.clip(pieghe + 0.25 * (1 - u) - 0.15 * (F.Y - top) / max(1.0, hem - top), 0, 1)
    B.layer(F, m, [(None, "mantello")], blur=2 * k, fur=False, v=v)
    return m


def tunica(F, x, g, k, view, busto):
    """Tunica sopra il busto (dalle spalle ai fianchi) con cintura di cuoio e fibbia d'oro."""
    x0, x1, y0, _ = _bbox(busto)
    top, hem, yb = y0 + 6 * k, g - 27 * k, g - 39 * k            # dalle spalle a metà coscia; cintura sui fianchi
    m = busto & (F.Y > top) & (F.Y < hem)
    cx = (x0 + x1) / 2
    v = np.clip(0.75 - 0.6 * (F.X - x0) / max(1, x1 - x0) - 0.2 * (F.Y - top) / max(1, hem - top), 0, 1)   # luce da alto-sx
    B.layer(F, m, [(None, "tunica")], blur=2.5 * k, fur=False, v=v)
    belt = m & (np.abs(F.Y - yb) < 2.6 * k)
    B.layer(F, belt, [(None, "cuoio")], blur=1 * k, fur=False, ink=False, v=np.full(F.X.shape, 0.6, np.float32))
    if view not in ("dietro", "34dietro"):
        bx = cx + {"34": 4, "profilo": 8}.get(view, 0) * k
        buckle = B.oval(F, bx, yb, 3.2 * k, 2.8 * k) & ~B.oval(F, bx, yb, 1.5 * k, 1.2 * k)
        B.layer(F, buckle & m, [(None, "oro")], blur=1 * k, fur=False, v=np.full(F.X.shape, 0.7, np.float32))
        if view == "davanti":                                         # abbottonatura: tre bottoncini d'oro
            for i in range(3):
                by = top + (0.3 + 0.2 * i) * (yb - top)
                F.rgb[B.oval(F, cx, by, 1.1 * k, 1.1 * k) & m] = F.P["oro"][2]


def berretto(F, x, g, k, view, testa):
    """Berretto morbido in cima alla testa, tra le orecchie: calotta tonda con il bordo arrotolato."""
    x0, x1, y0, y1 = _bbox(testa)
    hh, cx = y1 - y0, (x0 + x1) / 2
    if view == "profilo":
        cx = x0 + 0.42 * (x1 - x0)
    elif view == "34":
        cx = x0 + 0.47 * (x1 - x0)
    elif view == "34dietro":
        cx = x0 + 0.53 * (x1 - x0)
    w = 0.4 * (x1 - x0) if view != "profilo" else 0.34 * (x1 - x0)
    # berretto morbido che si appoggia sul cranio: la calotta scende un poco su un lato (verso il sole, a sinistra)
    rimy = y0 + 0.27 * hh
    cap = (B.oval(F, cx - 0.06 * w, y0 + 0.16 * hh, w * 1.02, 0.2 * hh, ang=-6) & (F.Y < rimy)) | \
          (testa & (F.Y < rimy) & (np.abs(F.X - cx) < w))
    v = np.clip(0.8 - 0.7 * (F.X - (cx - w)) / (2 * w) - 0.3 * (F.Y - y0) / (0.27 * hh), 0, 1)
    B.layer(F, cap, [(None, "berretto")], blur=2 * k, fur=False, v=v)
    rim = B.tube(F, [(cx - w * 1.0, rimy), (cx + w * 1.0, rimy)], [2.0 * k, 2.0 * k])[0]
    B.layer(F, rim, [(None, "berretto")], blur=1 * k, fur=False, v=np.full(F.X.shape, 0.5, np.float32))


def draw(F, x, g, k, view, specchio=False, mantello_on=False, **kw):
    """Alex vestito da Colombo: stesso alex.draw, con tunica e berretto nell'ordine giusto.
    Il mantello è stato tolto da Giulio (14/12/2026): resta solo come opzione (mantello_on=True)."""
    _ramps(F)
    nomi = [n for n, _, _ in A.STRATI[view]]
    body = BODY[view]
    busto = _mask(F, x, g, k, view, [body], specchio=specchio, **kw)
    testa = _mask(F, x, g, k, view, ["pelle della testa"], specchio=specchio, **kw)
    i_body = nomi.index(body)
    if view in FRONTALI:          # coda -> mantello -> corpo -> tunica -> il resto (braccia, testa, foulard)
        prima = [n for n in nomi[:i_body] if n == "coda"]
        dopo_m = [n for n in nomi[:i_body + 1] if n not in prima]
        if view == "profilo":     # nel profilo la gamba vicina copre il fondo della tunica: la tunica va dopo
            dopo_m += ["gamba vicina"]
        A.draw(F, x, g, k, view, solo=set(prima), specchio=specchio, **kw)
        if mantello_on:
            mantello(F, x, g, k, view, busto, specchio)
        A.draw(F, x, g, k, view, solo=set(dopo_m), specchio=specchio, **kw)
        tunica(F, x, g, k, view, busto)
        c = A.draw(F, x, g, k, view, solo=set(nomi) - set(prima) - set(dopo_m), specchio=specchio, **kw)
    else:                         # da dietro: corpo e braccia -> tunica -> mantello sopra -> coda, testa, foulard
        i_coda = nomi.index("coda")
        primi = [n for n in nomi[:i_coda]]
        A.draw(F, x, g, k, view, solo=set(primi), specchio=specchio, **kw)
        tunica(F, x, g, k, view, busto)
        if mantello_on:
            mantello(F, x, g, k, view, busto, specchio)
        c = A.draw(F, x, g, k, view, solo=set(nomi) - set(primi), specchio=specchio, **kw)
    with c.under("testa"):
        berretto(F, x, g, k, view, testa)
    return c


def foglio(out="output/columbus/02_costume_colombo.png"):
    """Foglio: Alex senza costume e con il costume nelle 5 viste, più due pose (indica la rotta, capisci)."""
    from pathlib import Path

    from PIL import Image, ImageDraw
    PAL = B.palette("notte", eyes="verde")
    W, H = 1440, 440
    F = B.Fig(W, H, PAL)
    F.rgb[:] = (226, 214, 190)
    F.alpha[:] = 0
    k = 1.5
    casi = [("davanti", None, "sicuro"), ("davanti", "c", "sicuro"), ("34", "c", "sorriso vero"), ("profilo", "c", "sicuro"),
            ("34dietro", "c", "sicuro"), ("dietro", "c", "sicuro"), ("davanti", "c", "capisci")]
    for i, (v, cost, ex) in enumerate(casi):
        xx = 110 + i * 200
        if cost:
            draw(F, xx, 420, k, v, expr=ex)
        else:
            A.draw(F, xx, 420, k, v, expr=ex)
    img = Image.fromarray(F.rgb).resize((W * 2, H * 2), Image.NEAREST)
    d = ImageDraw.Draw(img)
    for i, t in enumerate(["SENZA", "DAVANTI", "3/4", "PROFILO", "3/4 DIETRO", "DIETRO", "CAPISCI"]):
        d.text((40 + i * 400, 10), t, fill=(40, 30, 30))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print("  scritto", out)


if __name__ == "__main__":
    foglio()

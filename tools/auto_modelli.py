"""MODELLI DELLE 10 AUTO (PROVA, 17/12/2026, video "Top 10 auto 2026", Bibbia v1.7).

Ogni auto = un "corpo" a sezioni (misure vere in metri, arrotondate) + i dettagli che la distinguono, ricavati dalle
foto di Giulio (`reference/top10_auto/`). Niente loghi né scritte di modello: si tengono le forme (griglia, fari,
plastiche, tetto nero, binari, cerchi, targa).

Il corpo nasce da pochi numeri:
  L lunghezza, W mezza larghezza, H altezza del tetto, zb fondo, naso/cofano (altezza del muso e del cofano al
  parabrezza), xa/xb (base e cima del parabrezza), xc (fine del tetto), coda (altezza della coda), cint_f/cint_r
  (linea di cintura davanti/dietro: sale verso la coda nelle auto "sportive").
"""
from __future__ import annotations

import math


def squircle(x0, z0, x1, z1, r, n=4):
    """Rettangolo con angoli arrotondati (lista di punti)."""
    if x0 > x1:
        x0, x1 = x1, x0
    if z0 > z1:
        z0, z1 = z1, z0
    r = max(0.0, min(r, (x1 - x0) / 2, (z1 - z0) / 2))
    pts = []
    for cx, cz, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def corpo(L, W, H, naso, cofano, xa, xb, xc, coda, zb=0.22, cint_f=None, cint_r=None, tumble=0.80, muso=0.10):
    """Sezioni (x, zb, zl, zc, zt, wb, wl, wc, wt) di una carrozzeria."""
    cint_f = cofano - 0.02 if cint_f is None else cint_f
    cint_r = cint_f + 0.02 if cint_r is None else cint_r
    cint = lambda x: cint_f + (cint_r - cint_f) * max(0.0, x - xa) / max(1e-6, L - xa)
    wt = W * tumble
    S = [
        (0.00, zb + 0.05, zb + 0.14, naso - 0.04, naso, W - 0.08, W - 0.05, W - 0.06, W - 0.14),
        (muso, zb, zb + 0.12, naso + (cofano - naso) * 0.3 - 0.03, naso + (cofano - naso) * 0.3, W - 0.01, W, W - 0.01, W - 0.08),
        (xa, zb, zb + 0.12, cofano - 0.03, cofano, W - 0.01, W, W - 0.02, W * 0.90),
        (xb, zb, zb + 0.12, cint(xb), H, W - 0.01, W, W - 0.02, wt),
        (xc, zb, zb + 0.12, cint(xc), H - 0.01, W - 0.01, W, W - 0.02, wt),
        (L - 0.13, zb + 0.02, zb + 0.14, cint(L - 0.13), coda + (H - coda) * 0.25, W - 0.03, W - 0.02, W - 0.04, wt - 0.03),
        (L, zb + 0.08, zb + 0.18, min(cint_r, coda - 0.06) - 0.02, coda, W - 0.10, W - 0.07, W - 0.09, wt - 0.08),
    ]
    return S


def auto(nome, L, W, H, naso, cofano, xa, xb, xc, coda, ruote, r, **kw):
    """Scheda di un'auto. kw: zb, cint_f, cint_r, tumble, tetto ('tinta'/'nero'), montanti ('tinta'/'nero'),
    binari (None/'nero'/'argento'), specchio ('tinta'/'nero'), cerchio (stile), raggi, targa_y, lunotto."""
    corpo_kw = {k: kw.pop(k) for k in ("zb", "cint_f", "cint_r", "tumble", "muso") if k in kw}
    S = corpo(L, W, H, naso, cofano, xa, xb, xc, coda, **corpo_kw)
    marca, modello = nome.split(" ", 1)
    a = dict(nome=nome, marca=marca, modello=modello, L=L, W=W, H=H, sezioni=S, parabrezza=(xa, xb), lunotto=(xc, L), ruote=[(x, r) for x in ruote],
             carreggiata=W - 0.10, xa=xa, xb=xb, xc=xc, cofano=cofano, naso=naso, coda=coda,
             tetto="tinta", montanti="tinta", binari=None, specchio="tinta", cerchio="lega", raggi=5,
             targa_y=0.0, targa_z=None)
    a.update(kw)
    return a


# ----------------------------------------------------------------------------------------------- dettagli comuni
def finestrini(d, a, xB, xC0, xC1, terzo=None, montante_b="plastica", alto=0.05, basso=0.035):
    """Finestrini laterali: anteriore (dal montante A al B), posteriore (dal B alla linea del montante C, da xC0 in
    basso a xC1 in alto) ed eventuale terzo finestrino (poligono)."""
    xa, xb, H, cof = a["xa"], a["xb"], a["H"], a["cofano"]

    def x_a(z):   # bordo anteriore: parallelo al parabrezza, 0,14 m più indietro
        return xa + (xb - xa) * (z - cof) / max(1e-6, H - cof) + 0.14

    zc = lambda x: d.prof(x)[2]
    zt = lambda x: d.prof(x)[3]
    z0 = zc(xb) + basso
    p = [(x_a(z0), z0)]
    x = x_a(H - alto)
    p.append((x, zt(x) - alto))
    p += [(xB - 0.05, zt(xB - 0.05) - alto), (xB - 0.05, zc(xB - 0.05) + basso)]
    d.lato("vetro", p)
    q = [(xB + 0.05, zc(xB + 0.05) + basso), (xB + 0.05, zt(xB + 0.05) - alto)]
    n = 8
    for i in range(1, n + 1):
        xx = xB + 0.05 + (xC1 - xB - 0.05) * i / n
        q.append((xx, zt(xx) - alto))
    q.append((xC0, zc(xC0) + basso))
    d.lato("vetro", q)
    d.lato(montante_b, [(xB - 0.05, zc(xB) + basso - 0.01), (xB - 0.05, zt(xB) - alto + 0.01),
                        (xB + 0.05, zt(xB) - alto + 0.01), (xB + 0.05, zc(xB) + basso - 0.01)])
    if terzo:
        d.lato("vetro", terzo)


def porte(d, a, xB, xC, maniglie=True, z_man=None):
    zb = a["sezioni"][2][1] + 0.16
    xf = a["xa"] + 0.18
    d.linea([(xf, zb + 0.02), (xf, d.prof(xf)[2])])
    d.linea([(xB, zb), (xB, d.prof(xB)[2])])
    d.linea([(xC, zb + 0.04), (xC, d.prof(xC)[2])])
    if maniglie:
        zm = z_man if z_man is not None else d.prof(xB)[2] - 0.10
        d.lato("plastica", squircle(xB - 0.34, zm, xB - 0.20, zm + 0.03, 0.01))
        d.lato("plastica", squircle(xC - 0.30, zm + 0.01, xC - 0.16, zm + 0.04, 0.01))


def fascia_bassa(d, a, z=0.42, mat="plastica", archi=0.10, squadrati=False):
    """Plastica nera sotto le porte e sui passaruota (crossover)."""
    L = a["L"]
    d.lato(mat, [(0.04, 0.18), (L - 0.03, 0.18), (L - 0.03, z), (0.04, z)])
    for x0, r in a["ruote"]:
        if squadrati:
            d.arco_quadro(mat, x0, r + 0.04, r + 0.04 + archi, r)
        else:
            d.arco(mat, x0, r + 0.04, r + 0.04 + archi, r)


def passaruota(d, a, spess=0.03):
    for x0, r in a["ruote"]:
        d.arco("nero", x0, r + 0.02, r + 0.02 + spess, r)


# ----------------------------------------------------------------------------------------------- 1 FIAT PANDA
PANDA = auto("FIAT PANDA", L=3.65, W=0.82, H=1.55, naso=0.86, cofano=0.99, xa=0.78, xb=1.50, xc=3.32, coda=1.44,
             ruote=(0.68, 2.98), r=0.30, cint_f=0.96, cint_r=0.99, tumble=0.76,
             binari="nero", cerchio="lega", raggi=5)


def _panda(d):
    a = PANDA
    sq = squircle
    d.lato("plastica", [(0.05, 0.20), (3.62, 0.20), (3.62, 0.44), (0.05, 0.44)])
    for x0, r in a["ruote"]:
        d.arco("plastica", x0, r + 0.05, r + 0.11, r)
    d.lato("plastica", sq(1.05, 0.58, 3.20, 0.66, 0.04))                       # modanatura sulle porte
    finestrini(d, a, 2.17, 2.88, 2.88, terzo=sq(3.00, 1.06, 3.40, 1.44, 0.07))  # terzo finestrino "squircle"
    porte(d, a, 2.17, 2.92)
    for s in (1, -1):
        d.fronte("faro", sq(s * 0.36, 0.69, s * 0.73, 0.85, 0.06))            # fari "squircle" agli angoli
        d.fronte("cromo", sq(s * 0.42, 0.72, s * 0.52, 0.81, 0.03))
        d.fronte("fendi", sq(s * 0.52, 0.42, s * 0.62, 0.48, 0.02))
    d.fronte("plastica", sq(-0.30, 0.72, 0.30, 0.80, 0.03))                   # griglia stretta tra i fari
    d.fronte("cromo", [(-0.27, 0.755), (0.27, 0.755), (0.27, 0.77), (-0.27, 0.77)])
    d.fronte("plastica", [(-0.74, 0.26), (0.74, 0.26), (0.74, 0.52), (0.46, 0.52), (0.40, 0.58),
                          (-0.40, 0.58), (-0.46, 0.52), (-0.74, 0.52)])        # paraurti basso nero
    d.fronte("nero", sq(-0.38, 0.30, 0.38, 0.40, 0.03))
    d.targa(0.0, 0.47)


# ----------------------------------------------------------------------------------------------- 2 JEEP AVENGER
AVENGER = auto("JEEP AVENGER", L=4.08, W=0.89, H=1.55, naso=0.98, cofano=1.06, xa=0.92, xb=1.68, xc=3.78, coda=1.48,
               ruote=(0.80, 3.36), r=0.35, zb=0.26, cint_f=1.04, cint_r=1.06, tumble=0.80, muso=0.08,
               tetto="nero", montanti="nero", specchio="nero", cerchio="scuro", raggi=5)


def _avenger(d):
    a = AVENGER
    sq = squircle
    fascia_bassa(d, a, z=0.50, archi=0.12, squadrati=True)                    # plastiche spesse, archi squadrati
    finestrini(d, a, 2.42, 3.40, 3.52, terzo=[(3.52, d.prof(3.5)[2] + 0.04), (3.70, d.prof(3.7)[2] + 0.04),
                                              (3.66, 1.42), (3.56, 1.42)])
    porte(d, a, 2.42, 3.38)
    # muso: fascia scura in alto con le feritoie verticali (6, non 7: niente marchio), fari sottili ai lati
    d.fronte("plastica", [(-0.80, 0.82), (0.80, 0.82), (0.82, 0.95), (-0.82, 0.95)])
    for i in range(6):
        y = -0.35 + i * 0.14
        d.fronte("nero", sq(y - 0.04, 0.84, y + 0.04, 0.93, 0.015))
    for s in (1, -1):
        d.fronte("faro", [(s * 0.50, 0.90), (s * 0.80, 0.90), (s * 0.80, 0.93), (s * 0.50, 0.93)])   # LED sottile
        d.fronte("faro", sq(s * 0.58, 0.84, s * 0.76, 0.88, 0.01))
        d.fronte("fendi", sq(s * 0.60, 0.48, s * 0.72, 0.53, 0.02))
    d.fronte("plastica", [(-0.70, 0.72), (0.70, 0.72), (0.70, 0.76), (-0.70, 0.76)])    # presa sottile
    d.fronte("plastica", [(-0.85, 0.30), (0.85, 0.30), (0.85, 0.58), (-0.85, 0.58)])    # paraurti basso nero
    d.fronte("nero", sq(-0.50, 0.40, 0.50, 0.55, 0.03))
    d.fronte("cromo", [(-0.55, 0.31), (0.55, 0.31), (0.50, 0.37), (-0.50, 0.37)])        # paracolpi argento
    d.targa(0.0, 0.64)


# ----------------------------------------------------------------------------------------------- 3 DACIA SANDERO
SANDERO = auto("DACIA SANDERO", L=4.09, W=0.88, H=1.50, naso=0.80, cofano=0.98, xa=1.02, xb=1.86, xc=3.20, coda=1.26,
               ruote=(0.84, 3.44), r=0.33, cint_f=0.96, cint_r=1.04, tumble=0.78,
               specchio="tinta", cerchio="scuro", raggi=5)


def _sandero(d):
    a = SANDERO
    sq = squircle
    passaruota(d, a)
    d.lato("plastica", [(0.90, 0.22), (3.10, 0.22), (3.10, 0.27), (0.90, 0.27)])
    finestrini(d, a, 2.58, 3.30, 3.30, terzo=[(3.38, d.prof(3.38)[2] + 0.04), (3.72, d.prof(3.72)[2] + 0.04),
                                              (3.50, 1.40), (3.42, 1.42)])
    porte(d, a, 2.58, 3.36)
    # griglia larga nera con il motivo a puntini, fari sottili a "Y" che entrano nella griglia
    d.fronte("plastica", [(-0.52, 0.66), (0.52, 0.66), (0.48, 0.77), (-0.48, 0.77)])
    for i in range(-3, 4):
        if i == 0:
            continue
        y = i * 0.12
        d.fronte("cromo", sq(y - 0.025, 0.70, y + 0.025, 0.74, 0.005))
    for s in (1, -1):
        d.fronte("faro", [(s * 0.50, 0.70), (s * 0.84, 0.73), (s * 0.84, 0.77), (s * 0.52, 0.75)])
        d.fronte("cromo", [(s * 0.46, 0.72), (s * 0.70, 0.735), (s * 0.70, 0.745), (s * 0.46, 0.73)])  # "Y" luminosa
        d.fronte("plastica", [(s * 0.58, 0.32), (s * 0.84, 0.32), (s * 0.84, 0.48), (s * 0.66, 0.48)])
        d.fronte("fendi", sq(s * 0.70, 0.38, s * 0.78, 0.43, 0.02))
    d.fronte("plastica", [(-0.58, 0.28), (0.58, 0.28), (0.50, 0.46), (-0.50, 0.46)])    # presa trapezio
    for i in range(5):
        d.fronte("nero", [(-0.50, 0.31 + i * 0.03), (0.50, 0.31 + i * 0.03), (0.50, 0.32 + i * 0.03),
                          (-0.50, 0.32 + i * 0.03)])
    d.targa(0.0, 0.55)


# ----------------------------------------------------------------------------------------------- 4 FIAT GRANDE PANDA
GRANDE_PANDA = auto("FIAT GRANDE PANDA", L=3.99, W=0.88, H=1.57, naso=0.92, cofano=1.02, xa=0.86, xb=1.62, xc=3.70,
                    coda=1.50, ruote=(0.76, 3.30), r=0.34, zb=0.24, cint_f=1.00, cint_r=1.02, tumble=0.80, muso=0.07,
                    binari="nero", specchio="nero", cerchio="coperchio", targa_y=-0.30)


def _grande_panda(d):
    a = GRANDE_PANDA
    sq = squircle
    fascia_bassa(d, a, z=0.46, archi=0.13, squadrati=True)
    finestrini(d, a, 2.36, 3.52, 3.58, terzo=sq(3.62, 1.08, 3.86, 1.46, 0.03))
    porte(d, a, 2.36, 3.50)
    # fascia nera in alto con i fari "a pixel": file di quadratini luminosi su tutta la larghezza
    d.fronte("plastica", [(-0.84, 0.76), (0.84, 0.76), (0.84, 0.90), (-0.84, 0.90)])
    for i in range(16):
        y = -0.78 + i * 0.104
        for j, z in enumerate((0.79, 0.845)):
            lato = abs(y) > 0.42
            d.fronte("faro" if lato else "cromo", sq(y, z, y + 0.07, z + 0.035, 0.0))
    d.fronte("plastica", [(-0.80, 0.68), (0.80, 0.68), (0.80, 0.71), (-0.80, 0.71)])    # feritoia sottile
    d.fronte("plastica", [(-0.86, 0.26), (0.86, 0.26), (0.86, 0.50), (-0.86, 0.50)])    # paraurti nero
    for i in range(8):                                                                    # griglia a quadretti
        for j in range(2):
            y = -0.70 + i * 0.18
            d.fronte("nero", sq(y, 0.36 + j * 0.06, y + 0.12, 0.40 + j * 0.06, 0.0))
    d.fronte("cromo", [(-0.60, 0.27), (0.60, 0.27), (0.56, 0.32), (-0.56, 0.32)])
    d.targa(a["targa_y"], 0.58)


# ----------------------------------------------------------------------------------------------- 5 CITROEN C3
C3 = auto("CITROËN C3", L=4.01, W=0.88, H=1.57, naso=0.94, cofano=1.03, xa=0.90, xb=1.66, xc=3.66, coda=1.48,
          ruote=(0.78, 3.32), r=0.34, zb=0.25, cint_f=1.00, cint_r=1.03, tumble=0.80, muso=0.08,
          tetto="nero", specchio="nero", cerchio="scuro", raggi=6)


def _c3(d):
    a = C3
    sq = squircle
    fascia_bassa(d, a, z=0.44, archi=0.10)
    finestrini(d, a, 2.40, 3.42, 3.50, terzo=[(3.52, d.prof(3.52)[2] + 0.04), (3.76, d.prof(3.76)[2] + 0.04),
                                              (3.62, 1.44), (3.54, 1.44)])
    porte(d, a, 2.40, 3.44)
    # griglia a lamelle orizzontali tra i fari, fari sottili con le tre barrette verticali all'angolo
    d.fronte("plastica", [(-0.52, 0.80), (0.52, 0.80), (0.50, 0.88), (-0.50, 0.88)])
    for i in range(3):
        z = 0.815 + i * 0.022
        d.fronte("cromo", [(-0.48, z), (0.48, z), (0.48, z + 0.008), (-0.48, z + 0.008)])
    for s in (1, -1):
        d.fronte("faro", [(s * 0.54, 0.82), (s * 0.84, 0.84), (s * 0.84, 0.89), (s * 0.54, 0.88)])
        for k in range(3):
            y = s * (0.56 + k * 0.05)
            d.fronte("faro", sq(y - 0.012, 0.66, y + 0.012, 0.80, 0.0))                     # tre barrette
        d.fronte("plastica", sq(s * 0.60, 0.42, s * 0.84, 0.56, 0.03))
    d.fronte("plastica", [(-0.70, 0.70), (0.70, 0.70), (0.70, 0.73), (-0.70, 0.73)])
    d.fronte("plastica", [(-0.80, 0.27), (0.80, 0.27), (0.80, 0.42), (-0.80, 0.42)])
    d.fronte("nero", sq(-0.44, 0.30, 0.44, 0.40, 0.02))
    d.targa(0.0, 0.55)


# ----------------------------------------------------------------------------------------------- 6 TOYOTA YARIS CROSS
YARIS_CROSS = auto("TOYOTA YARIS CROSS", L=4.18, W=0.885, H=1.59, naso=0.92, cofano=1.05, xa=0.94, xb=1.74, xc=3.10,
                   coda=1.30, ruote=(0.82, 3.38), r=0.35, zb=0.26, cint_f=1.00, cint_r=1.10, tumble=0.78,
                   tetto="nero", montanti="nero", binari="argento", specchio="nero", cerchio="scuro", raggi=10)


def _yaris_cross(d):
    a = YARIS_CROSS
    sq = squircle
    fascia_bassa(d, a, z=0.48, archi=0.12)
    finestrini(d, a, 2.50, 3.28, 3.44, terzo=[(3.40, d.prof(3.40)[2] + 0.03), (3.78, d.prof(3.78)[2] + 0.03),
                                              (3.52, 1.42)])
    porte(d, a, 2.50, 3.30)
    # griglia trapezio a nido d'ape (larga, in tinta col telaio), fari sottili e appuntiti
    d.fronte("plastica", [(-0.58, 0.58), (0.58, 0.58), (0.66, 0.80), (-0.66, 0.80)])
    for i in range(4):
        for j in range(8 - (i % 2)):
            y = -0.56 + j * 0.15 + (0.075 if i % 2 else 0)
            z = 0.61 + i * 0.048
            d.fronte("carro", [(y, z + 0.018), (y + 0.035, z), (y + 0.09, z), (y + 0.125, z + 0.018),
                               (y + 0.09, z + 0.036), (y + 0.035, z + 0.036)])
    for s in (1, -1):
        d.fronte("faro", [(s * 0.58, 0.84), (s * 0.86, 0.86), (s * 0.86, 0.90), (s * 0.66, 0.88)])
        d.fronte("cromo", [(s * 0.60, 0.835), (s * 0.84, 0.855), (s * 0.84, 0.865), (s * 0.60, 0.845)])
    d.fronte("plastica", [(-0.86, 0.28), (0.86, 0.28), (0.86, 0.54), (0.56, 0.56), (-0.56, 0.56), (-0.86, 0.54)])
    d.fronte("cromo", [(-0.62, 0.29), (0.62, 0.29), (0.58, 0.33), (-0.58, 0.33)])
    d.targa(0.0, 0.46)


# ----------------------------------------------------------------------------------------------- 7 RENAULT CLIO
CLIO = auto("RENAULT CLIO", L=4.12, W=0.885, H=1.44, naso=0.74, cofano=0.94, xa=1.08, xb=2.02, xc=2.70, coda=1.12,
            ruote=(0.84, 3.44), r=0.35, zb=0.20, cint_f=0.92, cint_r=1.04, tumble=0.74, muso=0.14,
            montanti="nero", specchio="nero", cerchio="scuro", raggi=10)


def _clio(d):
    a = CLIO
    sq = squircle
    passaruota(d, a, 0.04)
    d.lato("plastica", [(0.90, 0.20), (3.10, 0.20), (3.10, 0.27), (0.90, 0.27)])
    finestrini(d, a, 2.62, 3.36, 2.96, montante_b="plastica")                # niente terzo vetro: coupé
    porte(d, a, 2.62, 3.40, maniglie=False)                                   # maniglie dietro nascoste
    d.lato("plastica", squircle(2.26, 0.82, 2.40, 0.85, 0.01))
    # griglia a rombi che si allarga in basso, fari a fessura in alto, luce a "gancio" negli angoli bassi
    d.fronte("plastica", [(-0.40, 0.66), (0.40, 0.66), (0.56, 0.34), (-0.56, 0.34)])
    for i in range(5):
        for j in range(9):
            y = -0.50 + j * 0.125 + (0.06 if i % 2 else 0)
            z = 0.37 + i * 0.06
            if abs(y) < 0.40 + (0.66 - z) * 0.5:
                d.fronte("nero", [(y, z), (y + 0.035, z + 0.025), (y, z + 0.05), (y - 0.035, z + 0.025)])
    for s in (1, -1):
        d.fronte("faro", [(s * 0.46, 0.66), (s * 0.84, 0.70), (s * 0.86, 0.73), (s * 0.50, 0.70)])   # fessura
        d.fronte("plastica", [(s * 0.60, 0.30), (s * 0.86, 0.30), (s * 0.86, 0.56), (s * 0.66, 0.52)])
        d.fronte("faro", [(s * 0.66, 0.50), (s * 0.80, 0.42), (s * 0.68, 0.34), (s * 0.71, 0.34),
                          (s * 0.83, 0.42), (s * 0.69, 0.52)])                                       # "gancio"
    d.targa(0.0, 0.33)


# ----------------------------------------------------------------------------------------------- 8 TOYOTA AYGO X
AYGO_X = auto("TOYOTA AYGO X", L=3.70, W=0.87, H=1.52, naso=0.84, cofano=0.98, xa=0.82, xb=1.60, xc=2.98, coda=1.34,
              ruote=(0.70, 3.08), r=0.34, zb=0.25, cint_f=0.98, cint_r=1.06, tumble=0.78,
              tetto="nero", montanti="nero", specchio="nero", cerchio="scuro", raggi=5)


def _aygo_x(d):
    a = AYGO_X
    sq = squircle
    fascia_bassa(d, a, z=0.44, archi=0.10)
    finestrini(d, a, 2.24, 2.92, 3.10)
    porte(d, a, 2.24, 2.98)
    d.lato("plastica", [(3.18, d.prof(3.18)[2] - 0.02), (3.69, d.prof(3.69)[2] - 0.06), (3.69, 1.45),
                        (3.18, 1.52)])                                          # nero che scende sulla coda
    # fari sottili uniti da una fascia nera, grande presa nera in basso
    d.fronte("plastica", [(-0.80, 0.70), (0.80, 0.70), (0.80, 0.78), (-0.80, 0.78)])
    for s in (1, -1):
        d.fronte("faro", [(s * 0.46, 0.72), (s * 0.82, 0.74), (s * 0.82, 0.79), (s * 0.48, 0.77)])
        d.fronte("plastica", sq(s * 0.62, 0.36, s * 0.82, 0.50, 0.03))
    d.fronte("plastica", [(-0.52, 0.30), (0.52, 0.30), (0.62, 0.62), (-0.62, 0.62)])
    for i in range(5):
        d.fronte("nero", [(-0.52, 0.34 + i * 0.055), (0.52, 0.34 + i * 0.055), (0.53, 0.355 + i * 0.055),
                          (-0.53, 0.355 + i * 0.055)])
    d.targa(0.0, 0.45)


# ----------------------------------------------------------------------------------------------- 9 MG ZS
MG_ZS = auto("MG ZS", L=4.32, W=0.905, H=1.62, naso=0.90, cofano=1.06, xa=1.00, xb=1.86, xc=3.70, coda=1.44,
             ruote=(0.88, 3.46), r=0.35, zb=0.24, cint_f=1.02, cint_r=1.10, tumble=0.78,
             binari="argento", specchio="tinta", cerchio="lega", raggi=10)


def _mg_zs(d):
    a = MG_ZS
    sq = squircle
    fascia_bassa(d, a, z=0.40, archi=0.07)
    d.lato("cromo", [(0.98, 0.43), (3.30, 0.43), (3.30, 0.45), (0.98, 0.45)])          # filo cromato
    finestrini(d, a, 2.62, 3.52, 3.62, terzo=[(3.60, d.prof(3.60)[2] + 0.04), (3.98, d.prof(3.98)[2] + 0.04),
                                              (3.80, 1.50), (3.68, 1.50)])
    porte(d, a, 2.62, 3.54)
    # griglia grande a esagono con cornice cromata e trama a nido d'ape, fari affilati verso il fianco
    pts = [(-0.30, 0.86), (0.30, 0.86), (0.44, 0.76), (0.40, 0.56), (-0.40, 0.56), (-0.44, 0.76)]
    d.fronte("cromo", pts)
    d.fronte("plastica", [(x * 0.88, 0.56 + (z - 0.56) * 0.88 + 0.02) for x, z in pts])
    for i in range(5):
        for j in range(6):
            y = -0.32 + j * 0.12 + (0.06 if i % 2 else 0)
            z = 0.60 + i * 0.045
            if abs(y) < 0.36:
                d.fronte("nero", sq(y - 0.03, z, y + 0.03, z + 0.025, 0.0))
    for s in (1, -1):
        d.fronte("faro", [(s * 0.46, 0.80), (s * 0.88, 0.84), (s * 0.88, 0.90), (s * 0.50, 0.86)])
        d.fronte("plastica", sq(s * 0.62, 0.36, s * 0.86, 0.48, 0.03))
        d.fronte("fendi", sq(s * 0.68, 0.40, s * 0.80, 0.44, 0.01))
    d.fronte("plastica", [(-0.88, 0.26), (0.88, 0.26), (0.88, 0.36), (-0.88, 0.36)])
    d.fronte("cromo", [(-0.60, 0.27), (0.60, 0.27), (0.56, 0.31), (-0.56, 0.31)])
    d.targa(0.0, 0.49)


# ----------------------------------------------------------------------------------------------- 10 TOYOTA YARIS
YARIS = auto("TOYOTA YARIS", L=3.94, W=0.87, H=1.50, naso=0.76, cofano=0.94, xa=1.00, xb=1.86, xc=2.78, coda=1.16,
             ruote=(0.78, 3.34), r=0.33, zb=0.20, cint_f=0.92, cint_r=1.06, tumble=0.76, muso=0.13,
             tetto="nero", montanti="nero", specchio="nero", cerchio="scuro", raggi=5)


def _yaris(d):
    a = YARIS
    sq = squircle
    passaruota(d, a)
    d.lato("plastica", [(0.86, 0.20), (3.00, 0.20), (3.00, 0.26), (0.86, 0.26)])
    finestrini(d, a, 2.48, 3.12, 2.98)
    porte(d, a, 2.48, 3.16)
    # muso a punta: griglia superiore sottile a V, grande griglia trapezio in basso, fari affilati a boomerang
    d.fronte("plastica", [(-0.26, 0.66), (0.26, 0.66), (0.10, 0.60), (-0.10, 0.60)])
    d.fronte("plastica", [(-0.50, 0.58), (0.50, 0.58), (0.62, 0.30), (-0.62, 0.30)])
    for i in range(5):
        z = 0.33 + i * 0.05
        d.fronte("nero", [(-0.58, z), (0.58, z), (0.57, z + 0.02), (-0.57, z + 0.02)])
    for s in (1, -1):
        d.fronte("faro", [(s * 0.36, 0.66), (s * 0.84, 0.69), (s * 0.86, 0.73), (s * 0.44, 0.70)])
        d.fronte("cromo", [(s * 0.40, 0.655), (s * 0.80, 0.68), (s * 0.80, 0.69), (s * 0.40, 0.665)])
        d.fronte("plastica", [(s * 0.66, 0.30), (s * 0.84, 0.32), (s * 0.84, 0.50), (s * 0.70, 0.46)])
        d.fronte("fendi", sq(s * 0.72, 0.36, s * 0.80, 0.40, 0.01))
    d.targa(0.0, 0.44)


# classifica: (posizione, chiave, scheda, dettagli)
CLASSIFICA = [
    (1, "panda", PANDA, _panda), (2, "avenger", AVENGER, _avenger), (3, "sandero", SANDERO, _sandero),
    (4, "grande_panda", GRANDE_PANDA, _grande_panda), (5, "c3", C3, _c3), (6, "yaris_cross", YARIS_CROSS, _yaris_cross),
    (7, "clio", CLIO, _clio), (8, "aygo_x", AYGO_X, _aygo_x), (9, "mg_zs", MG_ZS, _mg_zs), (10, "yaris", YARIS, _yaris),
]
AUTO = {k: (a, f) for _, k, a, f in CLASSIFICA}

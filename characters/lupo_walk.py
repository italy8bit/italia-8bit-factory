"""FASE 4: CAMMINATA di profilo del Lupo base v2 (sul posto, loop di 1 s = 30 fotogrammi, 2 passi).
Gambe: il piede segue un percorso (appoggio: scivola indietro a terra; volo: torna avanti alzandosi) e il
ginocchio si trova con la cinematica inversa a 2 ossa. L'anca sale e scende da sola (molleggio naturale),
arrotondata a pixel interi per busto, testa e braccia. Braccia opposte alle gambe, coda che dondola.
Cenno della testa a ogni passo. Il terreno a trattini scorre alla stessa velocità del piede a terra (niente "pattinaggio").
Uso: python3 -m characters.lupo_walk -> output/lupo_base/05_camminata.mp4 (4 giri) + 05_camminata_contact.png"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image

from characters.base import lupo_base_v2 as B
from characters.lupo_pose import rotated

N = 30
W, H = 180, 320
X, G, K = 92, 296, 1.3
A, LIFT = 14.0, 9.0            # mezzo passo e alzata del piede (unità del disegno)
L1, L2 = 14.3, 11.1            # coscia, stinco (dal disegno di profilo)
P = B.palette("notte", eyes="verde")
INK = (22, 14, 12)


def foot_path(ph):
    """Caviglia rispetto all'anca (unità del disegno) per la fase ph in [0, 1)."""
    ph %= 1.0
    if ph < 0.5:                                   # appoggio: indietro a terra
        return A - 4 * A * ph, 0.0
    s = (ph - 0.5) * 2                             # volo: avanti con alzata
    e = s * s * (3 - 2 * s)
    return -A + 2 * A * e, LIFT * math.sin(math.pi * s)


def ik(hip, ank, l1, l2):
    hx, hy = hip
    dx, dy = ank[0] - hx, ank[1] - hy
    d = min(math.hypot(dx, dy), (l1 + l2) * 0.999)
    base = math.atan2(dy, dx)
    a = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    k1 = (hx + l1 * math.cos(base - a), hy + l1 * math.sin(base - a))   # ginocchio in avanti (verso destra)
    k2 = (hx + l1 * math.cos(base + a), hy + l1 * math.sin(base + a))
    knee = k1 if k1[0] > k2[0] else k2
    ux, uy = ank[0] - knee[0], ank[1] - knee[1]
    n = math.hypot(ux, uy) or 1
    return knee, (knee[0] + ux / n * l2, knee[1] + uy / n * l2)


def leg(F, hip, ph, near, amp=1.0):
    fx, lift = foot_path(ph)
    fx, lift = fx * amp, lift * amp
    ank = (hip[0] + fx * K, G - 9 * K - lift * K)
    knee, ank = ik(hip, ank, L1 * K, L2 * K)
    r = (12, 10, 9) if near else (10.5, 9, 8.5)
    m = B.tube(F, [hip, knee, ank], [r[0] * K, r[1] * K, r[2] * K])[0]
    off, rx, ry = (8, 14, 6.6) if near else (7, 13, 6.4)
    # piede: in volo la punta scende un po' (rotazione attorno alla caviglia)
    tilt = 14 * (lift / LIFT) if lift > 0 else 0
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    fcx, fcy = ank[0] + off * K * c - 3.4 * K * s, ank[1] + off * K * s + 3.4 * K * c
    foot = B.oval(F, fcx, fcy, rx * K, ry * K, ang=tilt) & (F.Y < G)
    B.layer(F, m | foot, [(None, "fur")], blur=6 * K, bias=0 if near else -0.4,
            joins=[(hip[0], hip[1], 9 * K)] if near else ())
    if near:
        for d in (13, 17, 20.5):
            dd = d - 8
            px, py = ank[0] + (8 + dd) * K * c - 1 * K * s, ank[1] + (8 + dd) * K * s + 4 * K * c
            B.line(F, [(px, py), (px - 3.2 * K * s, py + 3.2 * K * c)], max(1, 0.9 * K))
    return ank


def arm(F, S, ang, near):
    """Braccio che pende dalla spalla S, ruotato di ang gradi (positivo = in avanti)."""
    a1 = math.radians(90 - ang)
    E = (S[0] + math.cos(a1) * B.UA * 0.85 * K, S[1] + math.sin(a1) * B.UA * 0.85 * K)
    a2 = a1 - math.radians(18)                     # gomito appena piegato in avanti
    Wr = (E[0] + math.cos(a2) * B.FA * 0.8 * K, E[1] + math.sin(a2) * B.FA * 0.8 * K)
    m = B.tube(F, [S, E, Wr], [7.5 * K, 6.5 * K, 5.6 * K])[0]
    m |= B.oval(F, Wr[0] + math.cos(a2) * 4 * K, Wr[1] + math.sin(a2) * 4 * K, 6.6 * K, 7.2 * K, ang=math.degrees(a2))
    B.layer(F, m, [(None, "fur")], blur=5 * K, bias=0.04 if near else -0.16, joins=[(S[0], S[1], 7 * K)] if near else ())


def frame(i, amp=1.0, breath=0, expr="sicuro", F=None, ground=True):
    """amp = ampiezza del passo (1 = camminata, 0 = fermo in piedi); breath = px di respiro (busto in su)."""
    t = (i % N) / N
    F = F or B.Fig(W, H, P)
    # terreno: trattini che scorrono con il piede a terra
    v = 4 * A * K                                   # spostamento per loop
    per = v / 2
    for j in range(11 if ground else 0):
        x0 = (j * per - v * t) % (per * 11) - per
        F.rgb[G + 3:G + 5, int(round(x0)):max(0, int(round(x0 + per * 0.5)))] = (196, 178, 146)
    if ground:
        F.rgb[G, :] = (190, 174, 144)
    # anca: altezza dal piede in appoggio (molleggio), arrotondata a pixel interi
    ph_n, ph_f = t, t + 0.5
    h = math.sqrt(25.0 ** 2 - (A * amp) ** 2)                # anca bassa: gamba tesa solo a passo aperto
    yo = int(round(25 * K - h * K)) - int(round(amp * (1 - math.cos(4 * math.pi * t)))) - breath   # + molleggio 0..2 px
    hip = (X - 1 * K, G - 34 * K + yo)
    swing = 28 * amp * math.sin(2 * math.pi * t)          # braccio vicino opposto alla gamba vicina
    # coda (dondola con il passo)
    tp = [(X - 10 * K, G - 38 * K + yo), (X - 42 * K, G - 26 * K + yo), (X - 56 * K, G - 58 * K + yo), (X - 32 * K, G - 80 * K + yo)]
    ta = math.radians((2 + 3 * amp) * math.sin(4 * math.pi * t + 1.0))
    cx, cy = tp[0]
    tp = [(cx + (px - cx) * math.cos(ta) - (py - cy) * math.sin(ta), cy + (px - cx) * math.sin(ta) + (py - cy) * math.cos(ta))
          for px, py in tp]
    B.tail(F, tp, K)
    S = (X + 2 * K, G - 73 * K + yo)
    arm(F, (S[0] - 3 * K, S[1]), swing, near=False)
    leg(F, (hip[0] + 4 * K, hip[1] + breath), ph_f, near=False, amp=amp)
    # busto + pancia (senza gamba vicina)
    m = B.oval(F, X, G - 62 * K + yo, 15 * K, 20 * K) | B.oval(F, X + 4 * K, G - 46 * K + yo, 17.5 * K, 16.5 * K)
    m |= B.oval(F, X + 1 * K, G - 75 * K + yo, 13 * K, 9 * K) | B.oval(F, X, G - 34 * K + yo, 13 * K, 7 * K)
    m = B._blur(B._blur(m.astype(np.float32), 3 * K), 3 * K) > 0.44
    cream = B.oval(F, X + 15.5 * K, G - 48 * K + yo, 9.5 * K, 20 * K) & m
    B.layer(F, m, [(None, "fur"), (cream, "cream")], blur=8 * K)
    leg(F, (hip[0], hip[1] + breath), ph_n, near=True, amp=amp)
    # cenno della testa: si abbassa appena dopo l'appoggio del piede (in ritardo sul molleggio), ruotata sul collo
    nod = 4 * amp * math.cos(4 * math.pi * (t - 0.06))
    with rotated(F, X + 1 * K, G + (B.NECK_Y + 2) * K + yo, nod):
        B.head_side(F, X + 1 * K, G + B.HEAD_Y * K + yo, K * B.HS, B.EXPR[expr] if isinstance(expr, str) else expr)
    yb = G + (B.NECK_Y + 2) * K + yo
    band = B.poly(F, [(X - 12 * K, yb - 5 * K), (X + 13 * K, yb - 3 * K), (X + 16 * K, yb + 1 * K),
                      (X + 15 * K, yb + 6 * K), (X + 18 * K, yb + 17 * K), (X + 10 * K, yb + 7 * K), (X - 12 * K, yb + 1 * K)])
    B.layer(F, band, [(None, "red")], blur=4 * K, fur=False)
    B.bandana_knot(F, X - 13 * K, yb - 1 * K, K * 0.85)
    arm(F, S, -swing, near=True)
    return F.rgb


def main():
    from engine.video import VideoWriter
    frames = [frame(i) for i in range(N)]
    assert np.array_equal(frame(N), frames[0]), "il loop non si chiude"
    vw = VideoWriter("output/lupo_base/05_camminata.mp4", size=(W, H), scale=6)
    for _ in range(4):
        for f in frames:
            vw.write(f)
    vw.close()
    sel = range(0, N, 4)
    sheet = np.concatenate([frames[j][80:, 0:170] for j in sel], axis=1)
    Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST) \
        .save("output/lupo_base/05_camminata_contact.png")
    print("  output/lupo_base/05_camminata.mp4 + 05_camminata_contact.png")


if __name__ == "__main__":
    main()

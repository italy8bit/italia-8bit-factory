"""Santa Lucia, PEZZO 1: MAPPA DEL NORD + borgo del Nord di notte (8 s, testo v6 "borgo"), con VOCE narrante.

Testo v6: "Al Nord, i regali non li porta Babbo Natale: li porta Santa Lucia. E guai a spiarla: ti butta la cenere
negli occhi!"
  0,00-3,40  MAPPA DEL NORD vista dall'alto (idea del proprietario): si avvicina dall'Italia intera al Nord, Lucia
             saltella di citta' in citta' (Lodi, Bergamo, ... Venezia, Udine) e ogni citta' si accende con una
             stellina dorata; Babbo Natale in basso, perplesso ("?").
  3,40-3,80  la mappa si scioglie a dither nel borgo: da qui la vecchia regia del borgo, spostata di OFF = 2,4 s.
Vecchia regia (tempi del borgo, + OFF nel pezzo):

python3 -m tools.santa_lucia_borgo  ->  output/santa_lucia/pezzo1_borgo.mp4 (+ _contact.png, _frame.png)

Regia:
  0,00-1,60  vista "2D" (focale lunga, lieve avvicinamento): neve, Babbo Natale (piu' piccolo di Lucia)
             a braccia incrociate e perplesso (?). Il bambino spia dalla finestra. Cartello 1 + voce.
  1,60-1,95  si apre la porta di una stanza accesa: Lucia e' li', come una persona alla porta, e saluta (Babbo "!").
  2,25-2,95  esce e cammina in strada verso di noi. Cartello 2 + voce.
  3,20-3,55  SWITCH 3D (0,35 s): orbita verso destra (yaw 0 -> 25, pitch 3 -> 13, mm 128 -> 36).
  3,55-6,00  tenuta eroe: Lucia furba lancia la cenere verso la finestra, il bambino si addormenta, "z".
Voce: Piper (gratuito, locale), voce femminile italiana "paola" (engine/audio/voice.py).
"""
from __future__ import annotations

import math

from characters import chibi as C
from engine.gfx import components as G
from engine.gfx import draw as D
from engine.px import hx
from tools import santa_lucia_common as S
from tools import santa_lucia_mappa as M
from tools import santa_lucia_testo as T

DUR = 6.0
T_OPEN0, T_OPEN1, T_SEEN, T_STEP, T_OUT = 1.6, 1.95, 1.75, 2.25, 2.95
T_LAND = T_OUT                     # da qui: cartello 2
T_SW0, T_SW1 = 3.2, 3.55
T_THROW, T_HIT = 3.8, 4.25
DOOR_X, LX, BX, FACADE = -1.2, -0.6, -3.9, -3.0
NPC_K = 1.5                        # comparse piu' piccole di Lucia (lei 2x)
CAM_2D = dict(dist=75, pitch=3, yaw=0)
CARD1 = "In tante città del Nord i regali *non* li porta Babbo Natale..."
CARD2 = "...li porta *lei*. E se la spii, ti butta la *cenere negli occhi*."
VOICE = [(0.3, T.battuta("borgo")[1], None, T.STILE)]
CARDS = [c.strip() for c in T.battuta("borgo")[2].split("|")]
DUR8, OFF = 8.0, 2.4                 # pezzo nuovo: 8 s, borgo spostato di 2,4 s (prima la mappa)
T_MAP0, T_MAP1 = 3.4, 3.8           # la mappa si scioglie nel borgo
HOPS = ["Bergamo", "Verona", "Trento"]          # 12/12 (3): solo tre citta', poi le REGIONI
HOP0, HOP_DT = 0.55, 0.7
HOP_REG = ["Lombardia", "Veneto", "Trentino"]    # regione accesa quando Lucia arriva nella citta'
T_REST = HOP0 + 2 * HOP_DT + 0.35               # poi si accendono anche Friuli ed Emilia-Romagna
REG_LABELS = [("LOMBARDIA", "Lombardia", 9.75, 45.45), ("VENETO", "Veneto", 12.05, 45.5),
              ("TRENTINO", "Trentino", 11.45, 46.72), ("FRIULI", "Friuli", 13.0, 46.25),
              ("EMILIA-ROMAGNA", "Emilia", 11.0, 44.55)]
T_HOOK = 1.9                        # la domanda d'aggancio resta fino a qui


def lucia_pos(t):
    """Lucia esce dalla stanza: prima dentro la porta, poi cammina in strada verso di noi."""
    u = S.ramp(t, T_STEP, T_OUT)
    return DOOR_X + (LX - DOOR_X) * u, FACADE - 0.5 + (0.0 - (FACADE - 0.5)) * u


SPEC = {
    "place": "borgo", "width": S.W, "height": S.H, "babbo": BX, "babboTetto": True, "porta": [T_OPEN0, T_OPEN1],
    "camera": [
        dict(t=0.0, target=[0, 4.6, 0], mm=120, **CAM_2D),
        dict(t=T_OUT, target=[0, 4.4, 0], mm=128, **CAM_2D),
        dict(t=T_SW0, target=[0, 4.4, 0], mm=128, **CAM_2D),
        dict(t=T_SW1, target=[0.5, 1.8, 0], dist=30, pitch=13, yaw=25, mm=36),
        dict(t=DUR, target=[0.5, 1.8, 0], dist=29, pitch=11, yaw=19, mm=36),
    ],
    "lucia": [{"t": i / 60, "x": lucia_pos(i / 60)[0], "a": 0.0, "z": lucia_pos(i / 60)[1]}
              for i in range(int(DUR * 60) + 1)],
}


def shifted(spec, off):
    """Lo stesso SPEC con tutti i tempi spostati di off secondi (camera, Lucia, porta)."""
    out = dict(spec)
    out["camera"] = [dict(k, t=k["t"] + off) for k in spec["camera"]]
    out["lucia"] = [dict(k, t=k["t"] + off) for k in spec["lucia"]]
    out["porta"] = [a + off for a in spec["porta"]]
    return out


def map_view(t):
    """Dall'Italia intera (scala 44) al Nord (scala 82), con zoom morbido."""
    u = S.ease_out(S.ramp(t, 0.0, 0.9))
    a, b = (12.4, 42.6, 44.0), (11.1, 45.7, 82.0)
    return tuple(a[k] + (b[k] - a[k]) * u for k in range(3))


def lit_regions(t):
    """Regioni accese (indice, quantita'): ognuna quando Lucia ci arriva, le ultime due tutte insieme."""
    out = []
    for j, name in enumerate(HOP_REG):
        t0 = HOP0 + (j - 1) * HOP_DT + HOP_DT / 1.4 if j else 0.15
        if t >= t0:
            out.append((M.SAT.region_index(name), 0.42 * S.ramp(t, t0, t0 + 0.15)))
    for name in ("Friuli", "Emilia"):
        if t >= T_REST:
            out.append((M.SAT.region_index(name), 0.42 * S.ramp(t, T_REST, T_REST + 0.2)))
    return out


def nord_map(t, i):
    """Mappa del Nord dal satellite: Lucia saltella Bergamo -> Verona -> Trento, le regioni si accendono d'oro."""
    view = map_view(t)
    fr = M.base_map(view, t, lit=lit_regions(t))
    if t >= 0.7:                                          # nomi delle regioni
        for txt, name, lon, lat in REG_LABELS:
            x, y = M.proj(view, lon, lat)
            on = any(k == M.SAT.region_index(name) for k, _ in lit_regions(t))
            D.text(fr, int(x), int(y), txt, D.WHITE if on else D.CREAM, font="sans", scale=1, align="center")
    k = int((t - HOP0) // HOP_DT) if t >= HOP0 else -1
    for j, n in enumerate(HOPS):
        on = j <= k + (1 if t >= HOP0 + (k + 1) * HOP_DT - 0.01 else 0) or j == 0
        x, y = M.city(fr, view, n, t, on=on)
        if on:
            S._star(fr, int(x), int(y) - 7, 3 if (i // 4 + j) % 2 else 2, D.GOLD)
        if t >= 0.7:
            M.label(fr, view, n, dx=6, dy=2, color=D.GOLD if on else None)
    if t >= T_REST:                                       # stelline sulle altre citta' (senza nomi)
        for lon, lat in ((13.24, 46.06), (10.21, 45.54), (10.02, 45.13), (9.69, 45.05), (10.33, 44.8)):
            x, y = M.proj(view, lon, lat)
            if S.ramp(t, T_REST, T_REST + 0.3) > 0.5:
                S._star(fr, int(x), int(y), 2 if (i // 5) % 2 else 1, D.GOLD)
    # Lucia salta ad arco da una citta' alla successiva
    kk = max(0, min(len(HOPS) - 1, k))
    u = 0.0 if t < HOP0 else min(1.0, ((t - HOP0) % HOP_DT) / HOP_DT * 1.4)
    a = M.proj(view, *M.CITTA[HOPS[kk]])
    b = M.proj(view, *M.CITTA[HOPS[min(kk + 1, len(HOPS) - 1)]]) if t >= HOP0 and k < len(HOPS) - 1 else a
    if k < 0:
        a = b = M.proj(view, *M.CITTA[HOPS[0]])
    if k >= len(HOPS) - 1:
        u = 1.0
    x = a[0] + (b[0] - a[0]) * u
    y = a[1] + (b[1] - a[1]) * u - 30 * math.sin(math.pi * u)
    pose = dict(braccia=("su", "su") if u < 1 and t >= HOP0 else ("fianco", "lancio"), faccia="felice")
    S.put_sprite(fr, C.compose(C.SANTA_LUCIA, pose), x, y - 3, k=1, still=True)
    S.sparkles(fr, t, x, y - 14, rate=6, spread=20)
    # Babbo Natale in basso (al Centro), braccia incrociate e "?"
    if t >= 1.2:
        bx, by = M.proj(view, 12.0, 43.75)
        S.put_sprite(fr, C.compose(C.BABBO_NATALE, dict(braccia="incrociate", faccia="perplessa")), bx, by, k=1.5)
        p = S.ramp(t, 1.2, 1.35)
        S.glyph(fr, "?", int(bx) + 10, int(by - 72 + 2 * math.sin(t * 6) - (1 - p) * 8), D.GOLD, scale=2)
    return fr


def lucia(t, i):
    if t < T_STEP:          # sulla porta: saluta
        return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "lancio"), faccia="calma"))
    if t < T_OUT:           # cammina verso di noi (passo: su e giu' di 1 pixel)
        return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "fianco"), faccia="calma"))
    if t < T_THROW - 0.15:
        return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "fianco"), faccia="calma"), blink=3.3 <= t < 3.37)
    return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "lancio"), faccia="furba"))


def babbo(t):
    if t < T_LAND:
        return C.compose(C.BABBO_NATALE, dict(braccia="incrociate", faccia="perplessa"), blink=1.3 <= t < 1.37)
    return C.compose(C.BABBO_NATALE, dict(braccia=("fianco", "fianco"), faccia="sorpresa"))


def kid(t):
    asleep = t >= T_HIT + 0.08
    return C.compose(C.BAMBINO, dict(braccia=("fianco", "fianco"), faccia="calma"), blink=asleep or 0.9 <= t < 0.97)


def ash(fr, t, hand, target):
    """La cenere: una nuvoletta di granelli che vola dalla mano alla finestra ad arco."""
    u = S.ramp(t, T_THROW, T_HIT)
    if not 0 < u < 1:
        return
    (x0, y0), (x1, y1) = hand, target
    cols = [hx("#aba1ac"), hx("#817788"), hx("#d1c9cb"), hx("#564a68")]
    for k in range(18):
        v = max(0.0, u - k * 0.025)
        if v <= 0:
            continue
        x = x0 + (x1 - x0) * v + 3 * math.sin(k * 2.1)
        y = y0 + (y1 - y0) * v - 40 * math.sin(math.pi * v) + 3 * math.cos(k * 1.7)
        s = 3 if k < 6 else 2
        D.rect(fr, int(x), int(y), int(x) + s, int(y) + s, cols[k % 4])


def overlay(fr, t, i, an):
    # bambino alla finestra (dentro il rettangolo della finestra), piu' piccolo di Lucia
    xs = [an[k][0] for k in ("win_bl", "win_br", "win_tl", "win_tr")]
    ys = [an[k][1] for k in ("win_bl", "win_br", "win_tl", "win_tr")]
    clip = (int(min(xs)) + 1, int(min(ys)) + 1, int(max(xs)), int(max(ys)))
    sx, sy = an["davanzale"][:2]
    droop = 0 if t < T_HIT + 0.15 else min(3, int((t - T_HIT - 0.15) * 15))
    S.put_sprite(fr, kid(t), sx, sy + 23, clip=clip, dy=droop, k=NPC_K)
    # Babbo Natale (piu' piccolo di Lucia)
    bx, by = an["babbo"][:2]
    rx, ry = an["renna"][:2]                              # 12/12 (3): la renna sul tetto, accanto a Babbo
    S.put_sprite(fr, C.compose_quad(C.RENNA, 0), rx, ry, k=NPC_K)
    S.put_sprite(fr, babbo(t), bx, by, k=NPC_K)
    if 0.5 <= t < T_SEEN:
        p = S.ramp(t, 0.5, 0.62)
        S.glyph(fr, "?", int(bx) + 10, int(by - 58 + 2 * math.sin(t * 6) - (1 - p) * 8), D.GOLD, scale=2 if p >= 1 else 3)
    if T_SEEN <= t < T_SEEN + 0.7:
        G.effect_word(fr, "!", int(bx) + 10, int(by) - 56, S.ramp(t, T_SEEN, T_SEEN + 0.7))
    # Lucia: esce dalla stanza accesa (ritagliata nella porta finche' e' dentro), stelline per tutta la scena
    if t >= T_SEEN:
        fx, fy = an["piedi"][:2]
        dclip = None
        if t < T_STEP + 0.25:
            (x0d, y0d), (x1d, y1d) = an["door_tl"][:2], an["door_br"][:2]
            dclip = (int(min(x0d, x1d)), int(min(y0d, y1d)), int(max(x0d, x1d)) + 1, H_ALL)
        bob = -1 if (T_STEP <= t < T_OUT and (i // 5) % 2) else 0
        x0, y0 = S.put_sprite(fr, lucia(t, i), fx, fy, clip=dclip, dy=bob)
        S.sparkles(fr, t, fx, fy - 40, rate=9 if t >= T_SW1 else 5)
        hx_, hy_ = C.HAND["lancio"]
        ash(fr, t, (x0 + hx_ * S.K, y0 + hy_ * S.K), (sx, (min(ys) + max(ys)) / 2))
    S.puff(fr, t, T_HIT, sx, (min(ys) + max(ys)) / 2, n=16, spread=26, dur=0.5, seed=9,
           cols=("#aba1ac", "#817788", "#d1c9cb"), up=0)
    for k in range(3):                                   # "z" del sonno
        tz = T_HIT + 0.35 + k * 0.3
        if t >= tz:
            u = ((t - tz) % 0.9) / 0.9
            S.glyph(fr, "z", int(max(xs) + 4 + 8 * u + k * 3), int(min(ys) - 4 - 26 * u), D.WHITE, scale=1 + (k == 1))
    S.snow(fr, t)


def hook(fr, t):
    """GANCIO (12/12): domanda grande nei primi 2 s, gia' visibile al fotogramma 0 (anche l'ultimo del video)."""
    if t >= T_HOOK:
        return
    u = S.ramp(t, T_HOOK - 0.25, T_HOOK)
    tmp = fr.copy()
    for k, (line, col) in enumerate((("CHI PORTA", D.WHITE), ("I REGALI", D.WHITE), ("AL NORD", D.GOLD),
                                     ("ITALIA?", D.GOLD))):
        wob = int(round(1.5 * math.sin(t * 9 + k * 1.3)))
        D.text(tmp, S.W // 2, (172 + k * 30 if k < 2 else 452 + (k - 2) * 30) + wob, line, col, font="sans", scale=4, align="center")
    m = S.BAY >= u                                        # se ne va a dither
    fr[m] = tmp[m]


def overlay8(fr, t, i, an):
    """Pezzo nuovo da 8 s: borgo (tempo spostato) + mappa del Nord sopra, che si scioglie a dither."""
    if t >= T_MAP0:
        overlay(fr, t - OFF, i, an)
    if t < T_MAP1:
        m = S.BAY >= S.ramp(t, T_MAP0, T_MAP1)
        fr[m] = nord_map(t, i)[m]
    G.hud(fr, "SANTA LUCIA", D.GOLD, S.progress("borgo", t), "2026")
    S.banner(fr, "NORD ITALIA|*NOTTE DEL 12 DICEMBRE*", 40, S.ramp(t, 0.0, 0.35))
    S.card(fr, CARDS[0], S.ramp(t, T_HOOK, T_HOOK + 0.2) * (1 - S.ramp(t, 5.2, 5.35)))
    S.card(fr, CARDS[1], S.ramp(t, 5.37, 5.55))
    G.signature(fr)
    hook(fr, t)


H_ALL = S.H


def main(out="output/santa_lucia/pezzo1_borgo.mp4"):
    hops = [(HOP0 + j * HOP_DT + HOP_DT / 1.4, "pop") for j in range(len(HOPS) - 1)] + [(T_REST, "ping")]
    cues = [(0.0, "whoosh"), (1.2, "tick")] + hops + [(T_MAP0, "swish")] + [
        (c + OFF, n) for c, n in [(T_OPEN0, "swish"), (T_SEEN, "ping"), (T_SW0 - 0.02, "whoosh"), (T_SW1, "burst"),
                                  (T_THROW, "swish"), (T_HIT, "pop"), (T_HIT + 0.35, "tick"), (T_HIT + 0.65, "tick")]]
    S.render(out, shifted(SPEC, OFF), DUR8, overlay8, cues, nostab=[(0, T_MAP1 + 0.1), (T_SW0 + OFF - 0.05, T_SW1 + OFF + 0.1)],
             frame_at=1.8, voice=VOICE, title="Santa Lucia - pezzo 1: mappa del Nord e borgo", contact_every=12)


if __name__ == "__main__":
    main()

"""Santa Lucia 60 s, PEZZO 3: la leggenda (buoi e fuoco) e gli occhi sul piatto (11 s: da 18,5 a 29,5).

python3 -m tools.santa_lucia_leggende  ->  output/santa_lucia/pezzo3_leggende.mp4 (+ _contact.png, _frame.png)

Luogo: siracusa.js con spec.foro (piazza davanti al tempio intero). Regia:
  0,00-0,35  la camera scivola dentro da destra (stacco dal pezzo 2).
  0,40       Lucia compare in uno sbuffo di fumo (ingresso nuovo), braccia incrociate, occhi chiusi.
  0,60-2,55  due soldatini e due buoi tirano una corda legata a lei: sforzo, gocce, polvere. Lei non si muove.
  2,55       la corda si spezza: tutti a gambe all'aria (soldati sdraiati, buoi a pancia in su, "?").
  2,85-3,20  switch 3D, tenuta eroe. 3,3-5,2 cerchio di fiamme a pixel: lei sorride, niente.
  5,20       le fiamme diventano stelline. 5,45-5,80 ritorno al 2D.
  6,00-11,0  alza il piattino: nella nuvoletta due occhioni guardano i soldati, poi noi, e fanno l'occhiolino.
L'asinello sbircia da dietro il muretto (tormentone).
"""
from __future__ import annotations

import math

import numpy as np

from characters import chibi as C
from engine.gfx import components as G
from engine.gfx import draw as D
from tools import santa_lucia_common as S
from tools import santa_lucia_testo as T

DUR = 10.7                           # 12/12: 10,7 s, cosi' il video dura 60,0 s esatti (loop della musica)
T_IN, T_POP, T_PULL, T_SNAP = 0.35, 0.40, 0.60, 3.90    # 12/12: tempi allineati alla frase nuova
T_SW0, T_SW1, T_BACK0, T_BACK1 = 4.10, 4.45, 6.60, 6.95
T_FIRE0, T_SMILE, T_FIRE1 = 4.70, 5.50, 6.30
T_PLATE, T_BUB0, T_WINK, T_BUB1 = 7.00, 7.30, 9.50, 10.40
NPC_K = 1.5
T_CLOSE0, T_CLOSE1 = 8.6, 8.85                                     # cambio d'inquadratura (attenzione)
LX, LZ = 3.2, 1.5
PUNTI = {"sold1": [1.4, 0, 1.6], "sold2": [-0.1, 0, 1.7], "bue1": [-2.2, 0, 1.4], "bue2": [-4.5, 0, 1.6],
         "asino": [6.0, 0, -0.7], "cit1": [5.0, 0.9, -7.6], "cit2": [6.3, 0.9, -7.8], "cit3": [-6.2, 0.9, -7.6],
         "cit4": [-4.9, 0.9, -7.8]}                                   # cittadini sui gradini del tempio
WALL = {"x": 6.0, "z": 0.0, "w": 2.4}
VOICE = [(0.45, T.battuta("leggende")[1], None, T.STILE), (6.75, T.battuta("occhi")[1], None, T.STILE)]
CARDS = [c.strip() for c in T.battuta("leggende")[2].split("|")] + [c.strip() for c in T.battuta("occhi")[2].split("|")]
ROPE, ROPE_D = D.hx("#ca8c43"), D.hx("#7d580e")
SKY_BLUE = D.hx("#8ad0f0")

SPEC = {
    "place": "siracusa", "foro": True, "wall": WALL, "width": S.W, "height": S.H, "punti": PUNTI,
    "camera": [
        dict(t=0.0, target=[11.0, 4.6, 0], dist=75, pitch=3, yaw=0, mm=120),
        dict(t=T_IN, target=[0.3, 4.6, 0], dist=75, pitch=3, yaw=0, mm=120),
        dict(t=T_SW0, target=[0.2, 4.6, 0], dist=75, pitch=3, yaw=0, mm=124),
        dict(t=T_SW1, target=[LX - 0.5, 1.6, LZ], dist=23, pitch=12, yaw=25, mm=36),
        dict(t=T_BACK0, target=[LX - 0.5, 1.6, LZ], dist=22, pitch=10, yaw=17, mm=36),
        dict(t=T_BACK1, target=[0.8, 4.6, 0], dist=75, pitch=3, yaw=0, mm=120),
        dict(t=T_CLOSE0, target=[1.2, 4.5, 0], dist=75, pitch=3, yaw=0, mm=126),
        dict(t=T_CLOSE1, target=[LX + 0.4, 3.0, LZ], dist=75, pitch=3, yaw=0, mm=185),   # 12/12: stacco sul piattino
        dict(t=DUR, target=[LX + 0.5, 3.0, LZ], dist=75, pitch=3, yaw=0, mm=195),
    ],
    "lucia": [dict(t=0, x=LX, a=0, z=LZ)],
}


def mirror(spr):
    return spr[0][:, ::-1], spr[1][:, ::-1]


def put_ground(fr, spr, fx, fy, k=NPC_K):
    """Come put_sprite, ma appoggia a terra il pixel piu' basso (per gli sprite girati: soldati e buoi caduti)."""
    rows = np.nonzero(spr[1].any(1))[0]
    return S.put_sprite(fr, spr, fx, fy, dy=int(round((S.FEET_ROW - rows[-1]) * k)), k=k)


def lucia(t, i):
    if t >= T_PLATE:
        face = "furba" if t < T_WINK else "felice"
        return C.compose(C.SANTA_LUCIA, dict(C.POSE_LUCIA["arrivo"], faccia=face), blink=8.0 <= t < 8.07)
    face = "felice" if T_SMILE <= t < T_PLATE else "occhi_chiusi"
    arms = ("su", "su") if T_FIRE1 <= t < T_FIRE1 + 0.5 else "incrociate"
    return C.compose(C.SANTA_LUCIA, dict(braccia=arms, faccia=face))


def flame(fr, x, by, h, seed, t):
    """Fiammella a pixel (contorno scuro, rosso, arancio, giallo) che guizza."""
    for r in range(h):
        f = r / h
        w = int(round(5.5 * (1 - f) ** 0.7 + 1.2 * math.sin(t * 17 + seed * 3 + r * 0.6) * f))
        if w <= 0:
            continue
        cx = int(round(x + math.sin(t * 11 + seed + r * 0.25) * f * 2.5))
        y = int(by - r)
        D.rect(fr, cx - w - 1, y, cx + w + 2, y + 1, D.INK)
        D.rect(fr, cx - w, y, cx + w + 1, y + 1, D.RED)
        if w > 2:
            D.rect(fr, cx - w + 2, y, cx + w - 1, y + 1, D.CORAL)
        if w > 3 and f < 0.55:
            D.rect(fr, cx - w + 4, y, cx + w - 3, y + 1, D.GOLD_L)


def fire_ring(fr, t, lx, ly, front):
    """Cerchio di fiamme attorno ai piedi: front=False quelle dietro (prima di Lucia), True quelle davanti."""
    grow = S.ease_out(S.ramp(t, T_FIRE0, T_FIRE0 + 0.35)) * (1 - S.ease_out(S.ramp(t, T_FIRE1, T_FIRE1 + 0.25)))
    if grow <= 0:
        return
    for k in range(10):
        a = k * 2 * math.pi / 10 + 0.3
        if (math.sin(a) > 0) != front:
            continue
        x, y = lx + math.cos(a) * 44, ly + math.sin(a) * 9
        h = int((16 + 7 * math.sin(t * 9 + k * 1.7)) * grow)
        if h > 2:
            flame(fr, x, y, h, k, t)


def disc(fr, cx, cy, r, color):
    m = D.disc_mask(r)
    D.blit(fr, m, int(cx) - m.shape[1] // 2, int(cy) - m.shape[0] // 2, color)


def eye_bubble(fr, t, hx, hy):
    """Nuvoletta con il piattino ingrandito: due occhioni che guardano i soldati, poi noi, poi occhiolino."""
    u = S.ramp(t, T_BUB0, T_BUB0 + 0.25) * (1 - S.ramp(t, T_BUB1, T_BUB1 + 0.2))
    if u <= 0:
        return
    bx, by = int(min(max(hx + 60, 70), S.W - 62)), int(max(hy - 112, 150))
    for k, rr in enumerate((3, 4, 6)):                                 # puntini dalla mano alla nuvoletta
        q = (k + 1) / 4
        disc(fr, hx + (bx - hx) * q, hy + (by - hy) * q, rr + 1, D.INK)
        disc(fr, hx + (bx - hx) * q, hy + (by - hy) * q, rr, D.CREAM)
    r = int(round(46 * D.ease_out_back(min(1.0, u))))
    if r < 4:
        return
    disc(fr, bx, by, r + 2, D.INK)
    disc(fr, bx, by, r, D.CREAM)
    if u < 0.8:
        return
    disc(fr, bx, by + 4, 36, D.INK)                                    # piattino
    disc(fr, bx, by + 4, 35, D.hx("#d1c9cb"))
    disc(fr, bx, by + 4, 29, D.WHITE)
    look = (-5, 1) if t < 7.6 else ((5, -1) if t < 8.4 else (0, 2))   # soldati, cielo, NOI
    for s in (-1, 1):
        ex, ey = bx + s * 14, by + 2
        closed = (8.0 <= t < 8.08) or (t >= T_WINK and s == 1 and t < T_WINK + 0.5)
        disc(fr, ex, ey, 12, D.INK)
        if closed:
            disc(fr, ex, ey, 11, D.hx("#f9c2a0"))
            D.rect(fr, ex - 8, ey, ex + 9, ey + 2, D.INK)
            continue
        disc(fr, ex, ey, 11, D.WHITE)
        disc(fr, ex + look[0], ey + look[1], 7, D.hx("#336ba3"))
        disc(fr, ex + look[0], ey + look[1], 4, D.INK)
        D.rect(fr, ex + look[0] - 3, ey + look[1] - 4, ex + look[0] - 1, ey + look[1] - 2, D.WHITE)
    if t >= T_WINK:
        G.effect_word(fr, "!", bx + 40, by - 40, S.ramp(t, T_WINK, T_WINK + 0.8), color=D.GOLD)


def rope(fr, pts, t):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        sag = 3 * math.sin(t * 23) if t < T_SNAP else 0
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + 2 + sag
        for a, b in (((x0, y0), (mx, my)), ((mx, my), (x1, y1))):
            for dy, col in ((-1, D.INK), (2, D.INK), (0, ROPE), (1, ROPE_D)):
                D.line(fr, a[0], a[1] + dy, b[0], b[1] + dy, col)


def citizens(fr, t, an):
    """Cittadini romani in toga sullo sfondo (12/12): guardano, si stupiscono, poi applaudono."""
    for k, (name, ch) in enumerate((("cit1", C.CITTADINO), ("cit2", C.CITTADINA), ("cit3", C.CITTADINO), ("cit4", C.CITTADINA))):
        if T_SNAP <= t < T_FIRE1:
            pose = dict(braccia=("su", "su"), faccia="sorpresa")
        elif t >= T_FIRE1:
            pose = dict(braccia=("su", "su") if (int(t * 4) + k) % 2 else ("fianco", "fianco"), faccia="felice")
        else:
            pose = dict(braccia="incrociate", faccia="calma")
        spr = C.compose(ch, pose)
        S.put_sprite(fr, mirror(spr) if name in ("cit3", "cit4") else spr, *an[name][:2], k=NPC_K)


def overlay(fr, t, i, an):
    citizens(fr, t, an)
    lx, ly = an["piedi"][:2]
    pulling = T_PULL <= t < T_SNAP
    down = t >= T_SNAP
    jig = (1 if (i // 3) % 2 else -1) if pulling else 0
    # asinello dietro il muretto
    ax, ay = an["asino"][:2]
    wy = int(min(an["muretto_sx"][1], an["muretto_dx"][1]))
    S.put_sprite(fr, mirror(C.compose_quad(C.ASINELLO, 0, blanket=False)), ax, ay, clip=(0, 0, S.W, wy),
                 dy=0 if (t % 2.2) < 1.5 else 7, k=NPC_K)
    # buoi (guardano a sinistra, tirano) e soldatini
    hooks = []
    for k, name in enumerate(("bue2", "bue1")):
        bx, by = an[name][:2]
        if down:
            fall = S.ease_out(S.ramp(t, T_SNAP, T_SNAP + 0.3))
            put_ground(fr, (C.compose_quad(C.BUE, 0)[0][::-1], C.compose_quad(C.BUE, 0)[1][::-1]), bx - 14 * fall, by)
        else:
            step = (i // 5 + k) % 2 if pulling else 0
            x0, _ = S.put_sprite(fr, mirror(C.compose_quad(C.BUE, step)), bx + jig, by, k=NPC_K)
            hooks.append((x0 + 40 * NPC_K, by - 22))
    sold = []
    for k, name in enumerate(("sold2", "sold1")):
        sx, sy = an[name][:2]
        if down:
            fall = S.ease_out(S.ramp(t, T_SNAP + 0.05 * k, T_SNAP + 0.3 + 0.05 * k))
            spr = C.compose(C.SOLDATO, dict(braccia=("su", "su"), faccia="sorpresa"))
            put_ground(fr, (np.rot90(spr[0]), np.rot90(spr[1])), sx - 16 * fall, sy)
            if t >= T_SNAP + 0.35 and t < T_PLATE:
                S.glyph(fr, "?", int(sx - 16), int(sy - 34 - 3 * math.sin(t * 6 + k)), D.GOLD)
        else:
            face = "arrabbiata" if pulling else "calma"
            x0, y0 = S.put_sprite(fr, C.compose(C.SOLDATO, dict(braccia=("fianco", "lancio"), faccia=face)),
                                  sx + jig, sy, k=NPC_K)
            hx_, hy_ = C.HAND["lancio"]
            sold.append((x0 + hx_ * NPC_K, y0 + hy_ * NPC_K + 2))
            if pulling and (i // 4 + k) % 3 == 0:                                  # gocce di sudore
                D.rect(fr, x0 + 18, y0 + 6 - (i % 4) * 2, x0 + 20, y0 + 9 - (i % 4) * 2, SKY_BLUE)
    if pulling:
        for k, name in enumerate(("bue2", "bue1")):
            if (i // 7 + k) % 2 == 0:
                S.puff(fr, t, t - (i % 7) / S.FPS, an[name][0] - 20, an[name][1] - 2, n=5, seed=k + i // 7,
                       spread=10, dur=0.3, up=0.2)
    # corda (prima della rottura): Lucia -> soldati -> buoi
    waist = (lx - 4, ly - 26)
    if T_POP <= t < T_SNAP:
        rope(fr, [waist] + sold[::-1] + hooks[::-1], t)
    if T_SNAP <= t < T_SNAP + 0.4:
        S.puff(fr, t, T_SNAP, (waist[0] + an["sold1"][0]) / 2, waist[1], n=12, seed=9, spread=22, dur=0.4)
    # Lucia (con fuoco attorno) e stelline
    if t >= T_POP:
        fire_ring(fr, t, lx, ly, front=False)
        x0, y0 = S.put_sprite(fr, lucia(t, i), lx, ly)
        fire_ring(fr, t, lx, ly, front=True)
        S.sparkles(fr, t, lx, ly - 40, rate=10 if T_SW1 <= t < T_BACK0 else 5)
        if T_FIRE1 <= t < T_FIRE1 + 0.6:
            S.rays(fr, lx, ly - 46, S.ramp(t, T_FIRE1, T_FIRE1 + 0.6))
        if t >= T_BUB0:
            hx_, hy_ = C.HAND["su"]
            eye_bubble(fr, t, x0 + hx_ * S.K, y0 + hy_ * S.K)
    if T_POP - 0.05 <= t < T_POP + 0.45:
        S.puff(fr, t, T_POP - 0.05, lx, ly - 30, n=18, seed=3, spread=34, dur=0.45)
    # grafica
    G.hud(fr, "SANTA LUCIA", D.GOLD, S.progress("leggende", t), " 304")
    G.banner(fr, "SIRACUSA|*LA LEGGENDA*", 40, S.ramp(t, 0.3, 0.6))
    S.card(fr, CARDS[0], S.ramp(t, 0.5, 0.7) * (1 - S.ramp(t, 2.3, 2.45)))        # 12/12: 3 cartelli per la leggenda
    S.card(fr, CARDS[1], S.ramp(t, 2.45, 2.6) * (1 - S.ramp(t, 4.7, 4.85)))
    S.card(fr, CARDS[2], S.ramp(t, 4.85, 5.0) * (1 - S.ramp(t, 6.55, 6.7)))
    S.card(fr, CARDS[3], S.ramp(t, 6.7, 6.85) * (1 - S.ramp(t, 8.6, 8.75)))
    S.card(fr, CARDS[4], S.ramp(t, 8.75, 8.9))
    G.signature(fr)


def main(out="output/santa_lucia/pezzo3_leggende.mp4"):
    cues = [(0.0, "whoosh"), (T_POP, "pop"), (T_PULL, "tick"), (1.2, "tick"), (1.8, "tick"), (2.4, "tick"), (3.0, "tick"), (3.5, "tick"),
            (T_SNAP, "boom"), (T_SNAP + 0.3, "pop"), (T_SW0 - 0.02, "whoosh"), (T_SW1, "burst"),
            (T_FIRE0, "riser"), (T_FIRE1, "ping"), (T_FIRE1 + 0.05, "burst"), (T_BACK0, "whoosh"),
            (T_PLATE, "pop"), (T_BUB0, "swish"), (T_WINK, "ping"), (T_CLOSE0, "swish")]
    S.render(out, SPEC, DUR, overlay, cues,
             nostab=[(0, T_IN + 0.1), (T_SW0 - 0.05, T_SW1 + 0.1), (T_BACK0 - 0.05, T_BACK1 + 0.1), (T_CLOSE0 - 0.05, T_CLOSE1 + 0.1)],
             frame_at=4.4, title="Santa Lucia - pezzo 3: la leggenda e gli occhi", voice=VOICE)


if __name__ == "__main__":
    main()

"""La cucina italiana condivisa da tutte le scene del video pizza.

Livelli (profondità z):
  60  far     cielo al tramonto e borgo con cupola, visti dalla finestra
  14  wall    muro in terracotta, finestra ad arco, maiolica, pannello limoni, rami
  10  counter piano di lavoro in pietra e mobile (gli oggetti li aggiunge la scena)
   5  front   foglie di basilico in primo piano
Coordinate: pixel nativi a camera ferma (270x480). Zone libere: y<72 e y>384.
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.px import Shape

# geometria condivisa
WIN_CX, WIN_TOP, WIN_SPRING, WIN_SILL, WIN_R = 135.0, 74.0, 118.0, 196.0, 44.0
COUNTER_Y, COUNTER_FRONT, CABINET_Y = 262.0, 372.0, 380.0
FLOOR_Y = 600.0
WORLD_X0, WORLD_X1 = -420.0, 820.0


def _window_open(r, grow: float = 0.0) -> np.ndarray:
    R = WIN_R + grow
    du = r.U - WIN_CX
    rect_part = (np.abs(du) <= R) & (r.V >= WIN_SPRING) & (r.V < WIN_SILL + grow * 0.2)
    arch = (du * du + (r.V - WIN_SPRING) ** 2 <= R * R) & (r.V < WIN_SPRING)
    return rect_part | arch


def full_shape(c: px.Canvas, x0, y0, x1, y1) -> Shape:
    r = c.region(x0, y0, x1, y1)
    return Shape(r, (r.U >= x0) & (r.U < x1) & (r.V >= y0) & (r.V < y1))


# ---------------------------------------------------------------------------
# FAR: tramonto e borgo
# ---------------------------------------------------------------------------

def draw_far(c: px.Canvas) -> None:
    sky = full_shape(c, -40, -20, 310, 260)
    r = sky.reg
    v = 1.0 - np.clip((r.V - 60) / 125.0, 0, 1)            # 0 all'orizzonte, 1 in alto
    val = 0.98 - 0.85 * v ** 0.9
    # alone del sole
    d = np.sqrt((r.U - 158) ** 2 + ((r.V - 170) * 1.3) ** 2)
    val = val + 0.18 * np.clip(1 - d / 60, 0, 1)
    px.paint(c, sky, "cielo", val, outline=False)

    # nuvole basse, lunghe e sottili
    for (cx, cy, rx, ry, tv) in ((95, 100, 34, 3.2, 0.42), (175, 92, 28, 2.6, 0.48),
                                  (130, 122, 40, 3.0, 0.62), (60, 132, 22, 2.2, 0.66),
                                  (200, 138, 26, 2.4, 0.72)):
        cl = px.ellipse(c, cx, cy, rx, ry)
        px.paint(c, cl, "cielo", tv + 0.12 * (cl.ny < -0.2), outline=False)

    # sole
    sun = px.ellipse(c, 158, 168, 13, 13)
    px.paint(c, sun, "oro", 0.75 + 0.25 * px.dome_light(sun, 0.6), outline=False)

    # mare lontano con riflesso
    sea = full_shape(c, -40, 172, 310, 200)
    rs = sea.reg
    sval = 0.35 + 0.25 * (px.block_noise(rs.U, rs.V, 3, 7) > 0.7)
    refl = (np.abs(rs.U - 158) < 10 - (rs.V - 172) * 0.2) & (px.block_noise(rs.U, rs.V * 2, 2, 3) > 0.35)
    px.paint(c, sea, "mare", sval, outline=False)
    px.paint(c, Shape(rs, sea.mask & refl), "oro", 0.85, outline=False)

    # collina del borgo (controluce: toni bordeaux)
    far_hills = px.polygon(c, [(-40, 180), (-40, 172), (30, 168), (60, 171), (95, 166), (120, 170),
                               (210, 168), (250, 172), (310, 170), (310, 180)])
    px.paint(c, far_hills, "cielo", 0.42, outline=False)
    hill = px.polygon(c, [(66, 200), (72, 182), (86, 168), (104, 160), (124, 157), (146, 158),
                          (164, 163), (180, 172), (196, 184), (204, 200)])
    hv = 0.5 + 0.2 * px.block_noise(hill.reg.U, hill.reg.V, 2, 11) - 0.004 * (hill.reg.V - 160)
    px.paint(c, hill, "bordeaux", hv, outline=False)

    # case del borgo
    houses = [(88, 163, 8, 7), (96, 160, 7, 9), (104, 158, 9, 8), (133, 156, 8, 9),
              (142, 157, 8, 8), (152, 159, 8, 7), (161, 162, 9, 6), (171, 167, 8, 6), (112, 158, 6, 6)]
    for (hx0, top, w, h) in houses:
        body = px.rect(c, hx0, top, hx0 + w, top + h + 4)
        px.paint(c, body, "intonaco", 0.32 + 0.25 * (body.nx < 0), outline=False)
        roof = px.rect(c, hx0 - 1, top - 2, hx0 + w + 1, top)
        px.paint(c, roof, "muro", 0.15, outline=False)
        # finestrella illuminata
        px.dots(c, [(hx0 + w * 0.5, top + 3)], "oro", 0.9)

    # cupola con tamburo e lanterna
    drum = px.rect(c, 114, 146, 130, 158)
    px.paint(c, drum, "intonaco", 0.25 + 0.35 * np.clip(-drum.nx, 0, 1), outline=True)
    dome = px.ellipse(c, 122, 146, 10, 11)
    dome = dome & px.rect(c, 110, 132, 134, 146)
    px.paint(c, dome, "muro", 0.2 + 0.55 * px.dome_light(dome, 0.1), outline=True)
    lant = px.rect(c, 120, 131, 124, 137)
    px.paint(c, lant, "intonaco", 0.4, outline=True)
    px.dots(c, [(122, 129)], "oro", 0.7)

    # campanile
    tower = px.rect(c, 146, 134, 152, 158)
    px.paint(c, tower, "intonaco", 0.22 + 0.3 * (tower.nx < -0.3), outline=True)
    spire = px.polygon(c, [(145, 134), (149, 125), (153, 134)])
    px.paint(c, spire, "muro", 0.2, outline=True)
    px.dots(c, [(149, 139)], "oro", 0.8)

    # cipressi
    for (x, base, hgt) in ((95, 166, 20), (101, 165, 14), (167, 168, 18), (179, 174, 13), (82, 172, 11)):
        cyp = px.leaf(c, x, base, hgt, 5.5, -math.pi / 2)
        px.paint(c, cyp, "cipresso", 0.35 + 0.4 * np.clip(-cyp.ny, 0, 1), outline=False)


# ---------------------------------------------------------------------------
# WALL: muro in terracotta, finestra, maiolica, limoni, rami
# ---------------------------------------------------------------------------

def draw_wall(c: px.Canvas) -> None:
    wall = full_shape(c, WORLD_X0, -160, WORLD_X1, COUNTER_Y + 2)
    r = wall.reg
    opening = _window_open(r)
    # intonaco: luce da alto-sinistra + chiazze + grana + bagliore del tramonto attorno alla finestra
    light = 0.52 - 0.0011 * np.clip(r.U - 40, -120, 200) - 0.0007 * (r.V - 120) \
        + 0.05 * np.clip((r.U - 330) / 120, 0, 1)
    patches = 0.12 * (px.smooth_noise(r.U, r.V, 22, 5) - 0.5)
    grain = 0.07 * (px.block_noise(r.U, r.V, 2, 9) - 0.5)
    dw = np.sqrt((r.U - WIN_CX) ** 2 + ((r.V - 140) * 0.8) ** 2)
    glow = 0.22 * np.clip(1 - dw / 95, 0, 1) ** 1.5
    px.paint(c, Shape(r, wall.mask & ~opening), "muro", light + patches + grain + glow, outline=False)

    # intonaco scrostato con mattoni a vista (in alto a sinistra)
    patch = px.ellipse(c, 6, 66, 22, 12)
    pr = patch.reg
    pn = px.smooth_noise(pr.U, pr.V, 6, 21)
    pm = patch.mask & ((pr.U - 6) ** 2 / 484 + (pr.V - 66) ** 2 / 144 + 0.35 * pn < 1.0)
    row = np.floor((pr.V - 54) / 5)
    bx = (pr.U + (row % 2) * 6) % 12
    mortar = ((pr.V - 54) % 5 < 1) | (bx < 1)
    bricks = Shape(pr, pm)
    px.paint(c, bricks, "intonaco", np.where(mortar, 0.85, 0.3 + 0.2 * px.block_noise(np.floor(pr.U / 12), row, 1, 4)),
             outline=True)

    _draw_window_frame(c)
    _draw_backsplash(c)
    _draw_lemon_panel(c)
    _draw_copper(c)
    _draw_shelf(c)


def _draw_window_frame(c: px.Canvas) -> None:
    # cornice in pietra chiara attorno all'arco
    r = c.region(WIN_CX - WIN_R - 10, WIN_TOP - 10, WIN_CX + WIN_R + 10, WIN_SILL + 2)
    outer = _window_open(r, 7)
    inner = _window_open(r)
    frame = Shape(r, outer & ~inner)
    du, dv = (r.U - WIN_CX) / (WIN_R + 7), (r.V - WIN_SPRING) / (WIN_R + 7)
    val = 0.55 - 0.3 * np.clip(du * 0.7 + np.minimum(dv, 0) * 0.7, -1, 1)
    # conci dell'arco: linee radiali
    ang = np.arctan2(r.V - WIN_SPRING, r.U - WIN_CX)
    joints = (r.V < WIN_SPRING) & (np.abs(((ang + math.pi) * 9 / math.pi) % 1 - 0.5) > 0.44)
    joints |= (r.V >= WIN_SPRING) & (((r.V - WIN_SPRING) % 13) < 1)
    px.paint(c, frame, "pietra", np.where(joints, 0.2, val), outline=True)
    # chiave di volta
    key = px.polygon(c, [(WIN_CX - 5, WIN_TOP - 9), (WIN_CX + 5, WIN_TOP - 9), (WIN_CX + 3, WIN_TOP + 3),
                         (WIN_CX - 3, WIN_TOP + 3)])
    px.paint(c, key, "pietra", 0.7, outline=True)

    # infisso in legno: montante, traverso e battuta interna
    for sh in (px.rect(c, WIN_CX - 1.5, WIN_TOP, WIN_CX + 1.5, WIN_SILL),
               px.rect(c, WIN_CX - WIN_R, WIN_SPRING, WIN_CX + WIN_R, WIN_SPRING + 3)):
        sh = Shape(sh.reg, sh.mask & _window_open(sh.reg), sh.nx, sh.ny)
        px.paint(c, sh, "legno", px.edge_light(sh, 0.5, 0.4), outline=True)
    rim = Shape(r, _window_open(r) & ~_window_open(r, -2.5))
    px.paint(c, rim, "legno", 0.35, outline=False)
    # riflessi diagonali sul vetro (pochi pixel chiari)
    gl = c.region(WIN_CX - WIN_R, WIN_TOP, WIN_CX + WIN_R, WIN_SILL)
    diag = (np.abs(gl.U + gl.V * 0.9 - 222) < 0.8) | (np.abs(gl.U + gl.V * 0.9 - 229) < 0.6)
    diag &= (gl.V > 92) & (gl.V < 112) & _window_open(gl, -3)
    px.paint(c, Shape(gl, diag), "cielo", 0.97, outline=False)

    # davanzale
    sill = px.rect(c, WIN_CX - WIN_R - 12, WIN_SILL, WIN_CX + WIN_R + 12, WIN_SILL + 7)
    px.paint(c, sill, "pietra", np.where(sill.reg.V < WIN_SILL + 2, 0.85, 0.45), outline=True)
    # vasetto di rosmarino sul davanzale
    pot = px.rect(c, WIN_CX + 22, WIN_SILL - 9, WIN_CX + 32, WIN_SILL)
    px.paint(c, pot, "muro", px.cyl_light(pot) * 0.8, outline=True)
    for k in range(5):
        lf = px.leaf(c, WIN_CX + 27 + (k - 2) * 1.5, WIN_SILL - 9, 9 + k % 2 * 3, 3, -math.pi / 2 + (k - 2) * 0.3)
        px.paint(c, lf, "basilico", 0.3 + 0.1 * k, outline=False)


def _draw_backsplash(c: px.Canvas) -> None:
    y0, y1 = 206.0, COUNTER_Y + 2
    bs = full_shape(c, WORLD_X0, y0, WORLD_X1, y1)
    r = bs.reg
    T = 12.0
    tu, tv = (r.U - 3) % T, (r.V - y0) % T
    iu, iv = np.floor((r.U - 3) / T), np.floor((r.V - y0) / T)
    grout = (tu < 1) | (tv < 1)
    # motivo: rombo centrale + quarti di cerchio agli angoli (formano fiori tra le piastrelle)
    cu, cv = tu - T / 2 - 0.5, tv - T / 2 - 0.5
    diamond = np.abs(cu) + np.abs(cv) < 3.2
    dot = np.abs(cu) + np.abs(cv) < 1.2
    corner = np.minimum.reduce([(tu - 0.5) ** 2 + (tv - 0.5) ** 2, (tu - T) ** 2 + (tv - 0.5) ** 2,
                                (tu - 0.5) ** 2 + (tv - T) ** 2, (tu - T) ** 2 + (tv - T) ** 2]) < 12
    shade = 0.72 - 0.0009 * (r.U - 40) + 0.08 * (px.block_noise(iu, iv, 1, 6) - 0.5)
    px.paint(c, bs, "ceramica", np.where(grout, 0.35, shade + 0.12 * (tv < 2.5) * (tu < 6)), outline=False)
    blue = Shape(r, bs.mask & ~grout & (diamond | corner) & ~dot)
    px.paint(c, blue, "maiolica", 0.35 + 0.25 * (cv < 0), outline=False)
    gold = Shape(r, bs.mask & ~grout & dot)
    px.paint(c, gold, "oro", 0.6, outline=False)
    # fascia decorativa superiore
    band = px.rect(c, WORLD_X0, y0 - 5, WORLD_X1, y0)
    br = band.reg
    wave = np.abs(((br.U % 8) - 4)) * 0.5 + (br.V - (y0 - 5)) > 2.7
    px.paint(c, band, "oro", np.where(wave, 0.45, 0.75), outline=True)
    # ombra del piano sotto le piastrelle
    sh = px.rect(c, WORLD_X0, COUNTER_Y - 3, WORLD_X1, COUNTER_Y + 2)
    px.paint(c, sh, "maiolica", 0.08, outline=False)


def _draw_lemon_panel(c: px.Canvas) -> None:
    x0, y0, S = 198.0, 112.0, 30.0
    panel = px.rect(c, x0 - 3, y0 - 3, x0 + 2 * S + 3, y0 + 2 * S + 3)
    px.paint(c, panel, "maiolica", 0.3, outline=True)
    tiles = px.rect(c, x0, y0, x0 + 2 * S, y0 + 2 * S)
    r = tiles.reg
    tu, tv = (r.U - x0) % S, (r.V - y0) % S
    grout = (tu < 1) | (tv < 1)
    border = (tu < 3) | (tv < 3) | (tu > S - 3) | (tv > S - 3)
    base = 0.82 - 0.003 * (r.U - x0) - 0.002 * (r.V - y0)
    px.paint(c, tiles, "ceramica", np.where(grout, 0.4, base), outline=False)
    px.paint(c, Shape(r, tiles.mask & border & ~grout), "maiolica", 0.55 + 0.2 * (tu < 3), outline=False)
    # ramo con foglie e tre limoni che attraversano le quattro piastrelle
    br = px.line(c, x0 + 6, y0 + 54, x0 + 54, y0 + 8, 2)
    px.paint(c, br, "legno", 0.3, outline=False)
    for (u, v, a, ln) in ((x0 + 14, y0 + 44, -2.4, 13), (x0 + 22, y0 + 38, -0.6, 12), (x0 + 34, y0 + 26, -2.6, 12),
                          (x0 + 42, y0 + 20, 0.1, 11), (x0 + 50, y0 + 12, -1.9, 10), (x0 + 28, y0 + 32, 0.9, 11)):
        lf = px.leaf(c, u, v, ln, 6, a, 0.08)
        px.paint(c, lf, "basilico", 0.35 + 0.35 * np.clip(-lf.ny, 0, 1) * (1 - lf.nx * 0.5), outline=True)
    for (u, v, rx, ry) in ((x0 + 18, y0 + 24, 9, 7), (x0 + 40, y0 + 42, 10, 7.5), (x0 + 26, y0 + 50, 7, 5.5)):
        lem = px.ellipse(c, u, v, rx, ry)
        px.paint(c, lem, "limone", 0.15 + 0.85 * px.dome_light(lem, 0.15), outline=True)
        px.dots(c, [(u - rx * 0.4, v - ry * 0.45)], "limone", 1.0)
    # righe delle fughe sopra il disegno
    px.paint(c, Shape(r, tiles.mask & grout), "ceramica", 0.4, outline=False)


def _draw_copper(c: px.Canvas) -> None:
    # barra di ferro con ganci
    rail = px.rect(c, -60, 96, 84, 99)
    px.paint(c, rail, "bordeaux", np.where(rail.reg.V < 97, 0.6, 0.15), outline=False)
    for x in (-50, 82):
        br = px.rect(c, x - 2, 93, x + 2, 102)
        px.paint(c, br, "bordeaux", 0.3, outline=True)
    # padella grande
    _pan(c, 30, 160, 25, 99)
    # pentolino
    _pan(c, 70, 146, 13, 99)
    # mestolo di rame
    handle = px.line(c, -12, 100, -12, 160, 3)
    px.paint(c, handle, "rame", 0.55, outline=True)
    bowl = px.ellipse(c, -12, 168, 9, 9)
    bowl = bowl & px.rect(c, -22, 162, -2, 178)
    px.paint(c, bowl, "rame", px.dome_light(bowl, 0.15), outline=True)
    hook = px.rect(c, -14, 96, -10, 103)
    px.paint(c, hook, "bordeaux", 0.4, outline=False)


def _draw_shelf(c: px.Canvas) -> None:
    """Mensola a destra (visibile con le panoramiche): piatti di maiolica, vasetti, pasta."""
    y = 182.0
    for bx in (350, 500):
        br = px.polygon(c, [(bx, y + 4), (bx + 6, y + 4), (bx + 6, y + 22), (bx + 2, y + 22)])
        px.paint(c, br, "legno", 0.3, outline=True)
    plates = [(374, 26, 0), (420, 22, 1), (548, 24, 2)]
    for (u, rr, k) in plates:
        pl = px.ellipse(c, u, y - rr + 2, rr, rr)
        d = np.sqrt(pl.nx ** 2 + pl.ny ** 2)
        ang = np.arctan2(pl.ny, pl.nx)
        petals = (np.abs(np.sin(ang * 4 + k)) > 0.6) & (d > 0.35) & (d < 0.7)
        rim = (d > 0.82) & (d < 0.92)
        px.paint(c, pl, "ceramica", 0.6 + 0.3 * np.clip(-(pl.nx + pl.ny) * 0.5, -1, 1), outline=True)
        px.paint(c, pl.where(petals | rim), "maiolica", 0.45 + 0.2 * (pl.ny < 0), outline=False)
        px.paint(c, pl.where(d < 0.2), "limone" if k != 1 else "pomodoro", 0.6, outline=False)
    # barattolo di pasta e bottiglietta
    jar = px.rrect(c, 452, y - 40, 476, y, 4)
    r = jar.reg
    pasta = (r.V > y - 30) & ((np.floor(r.U / 2) + np.floor(r.V / 3)) % 3 != 0)
    px.paint(c, jar, "vetro", 0.6, outline=True)
    px.paint(c, jar.where(pasta & ~px.outline_mask(jar.mask)), "oro", 0.55 + 0.25 * (r.U < 460), outline=False)
    px.paint(c, px.rect(c, 450, y - 46, 478, y - 40), "legno", 0.45, outline=True)
    vase = px.ellipse(c, 492, y - 14, 10, 14)
    px.paint(c, vase, "teal", 0.3 + 0.6 * px.dome_light(vase), outline=True)
    for k in range(3):
        lf = px.leaf(c, 492 + (k - 1) * 3, y - 26, 16, 4, -math.pi / 2 + (k - 1) * 0.4)
        px.paint(c, lf, "olio", 0.4 + 0.15 * k, outline=False)
    board = px.rect(c, 340, y, 600, y + 6)
    px.paint(c, board, "legno", np.where(board.reg.V < y + 2, 0.75, 0.4), outline=True)


def _pan(c: px.Canvas, cx, cy, rad, rail_y) -> None:
    hl = px.rrect(c, cx - 3, rail_y + 2, cx + 3, cy - rad + 3, 2)
    px.paint(c, hl, "rame", px.edge_light(hl, 0.45, 0.6), outline=True)
    hole = px.ellipse(c, cx, rail_y + 6, 1.4, 2)
    px.paint(c, hole, "muro", 0.25, outline=False)
    hook = px.rect(c, cx - 1, rail_y - 2, cx + 1, rail_y + 5)
    px.paint(c, hook, "bordeaux", 0.3, outline=False)
    body = px.ellipse(c, cx, cy, rad, rad)
    d = np.sqrt(body.nx ** 2 + body.ny ** 2)
    rim = d > 0.86
    val = np.where(rim, 0.25 + 0.6 * np.clip(-(body.nx + body.ny) * 0.7, 0, 1),
                   0.35 + 0.3 * np.clip((body.nx + body.ny) * 0.6 + 0.2, 0, 1))
    # riflesso a falce in alto a sinistra e martellatura
    spec = (d > 0.55) & (d < 0.75) & (body.nx + body.ny < -0.85)
    val = np.where(spec, 0.97, val + 0.08 * (px.block_noise(body.reg.U, body.reg.V, 2, int(cx)) - 0.5))
    px.paint(c, body, "rame", val, outline=True)
    px.sparkle(c, cx - rad * 0.45, cy - rad * 0.5, 2, "oro", 0.3)


# ---------------------------------------------------------------------------
# COUNTER: piano in pietra e mobile in legno
# ---------------------------------------------------------------------------

OVEN = (60.0, 390.0, 240.0, 590.0)          # forno sotto il piano: x0, y0, x1, y1
OVEN_WIN = (78.0, 432.0, 222.0, 560.0)       # vetro della porta


def draw_counter(c: px.Canvas, oven: str = "closed") -> None:
    """oven: 'closed' (porta chiusa), 'xray' (vetro e guscio trasparenti), 'open' (porta aperta), 'none'."""
    if oven in ("xray", "open"):
        x0, y0, x1, y1 = OVEN_WIN if oven == "xray" else (OVEN[0] + 10, OVEN[1] + 22, OVEN[2] - 10, OVEN[3] - 8)
        c.clip = lambda U, V: ~((U >= x0) & (U < x1) & (V >= y0) & (V < y1))
    _draw_counter_base(c)
    c.clip = None
    if oven != "none":
        oven_front(c, oven)


def oven_front(c: px.Canvas, mode: str = "closed") -> None:
    x0, y0, x1, y1 = OVEN
    wx0, wy0, wx1, wy1 = OVEN_WIN
    if mode == "xray":
        # guscio "a raggi X": acciaio a scacchi (metà pixel) + contorni chiari
        shell = px.rect(c, x0, y0, x1, y1)
        r = shell.reg
        h, w = r.U.shape
        yy = np.arange(r.ys.start, r.ys.start + h) % 2
        xx = np.arange(r.xs.start, r.xs.start + w) % 2
        checker = (yy[:, None] + xx[None, :]) % 2 == 0
        win = (r.U >= wx0) & (r.U < wx1) & (r.V >= wy0) & (r.V < wy1)
        px.paint(c, shell.where(~win), "acciaio", 0.55 + 0.25 * np.clip(-shell.nx, 0, 1), outline=True)
        px.paint(c, shell.where(win & checker & (((r.U + r.V) % 9) < 1)), "frigo", 0.9, outline=False)
        edge = px.outline_mask(px.rect(c, wx0, wy0, wx1, wy1, r).mask)
        px.paint(c, Shape(r, edge), "frigo", 1.0, outline=False)
    elif mode == "open":
        cav = px.rect(c, x0 + 10, y0 + 22, x1 - 10, y1 - 8)
        oven_cavity(c, cav, glow=0.8)
        frame = px.rect(c, x0, y0, x1, y1)
        inner = (frame.reg.U >= x0 + 10) & (frame.reg.U < x1 - 10) & (frame.reg.V >= y0 + 22) & (frame.reg.V < y1 - 8)
        px.paint(c, frame.where(~inner), "acciaio", 0.5 + 0.3 * np.clip(-frame.nx, 0, 1), outline=True)
        # porta abbassata in avanti (trapezio sotto il forno)
        door = px.polygon(c, [(x0 + 4, y1 - 2), (x1 - 4, y1 - 2), (x1 + 18, y1 + 22), (x0 - 18, y1 + 22)])
        px.paint(c, door, "acciaio", 0.35 + 0.5 * (door.reg.V < y1 + 4), outline=True)
        glass = px.polygon(c, [(wx0, y1 + 3), (wx1, y1 + 3), (wx1 + 12, y1 + 18), (wx0 - 12, y1 + 18)])
        px.paint(c, glass, "brace", 0.25 + 0.15 * (glass.reg.V < y1 + 8), outline=True)
    else:
        body = px.rect(c, x0, y0, x1, y1)
        px.paint(c, body, "acciaio", 0.45 + 0.35 * np.clip(-body.nx * 0.7 - body.ny * 0.3, -1, 1), outline=True)
        glass = px.rect(c, wx0, wy0, wx1, wy1)
        r = glass.reg
        refl = (np.abs((r.U - wx0) - (r.V - wy0) * 0.8 - 20) < 3) | (np.abs((r.U - wx0) - (r.V - wy0) * 0.8 - 30) < 1.5)
        px.paint(c, glass, "bordeaux", np.where(refl, 0.7, 0.12 + 0.15 * (r.V > wy1 - 20)), outline=True)
    # pannello comandi, manopole, spia
    if mode != "open":
        panel = px.rect(c, x0 + 4, y0 + 4, x1 - 4, y0 + 20)
        px.paint(c, panel, "acciaio", 0.25 if mode != "xray" else 0.35, outline=True)
        for k, kx in enumerate((x0 + 24, x0 + 46, x1 - 46, x1 - 24)):
            kn = px.ellipse(c, kx, y0 + 12, 5.5, 5.5)
            px.paint(c, kn, "acciaio", 0.2 + 0.75 * px.dome_light(kn), outline=True)
            px.paint(c, px.line(c, kx, y0 + 12, kx + (3 if k % 2 else -2), y0 + 8, 1), "bordeaux", 0.1, outline=False)
        lcd = px.rect(c, (x0 + x1) / 2 - 16, y0 + 7, (x0 + x1) / 2 + 16, y0 + 17)
        px.paint(c, lcd, "bordeaux", 0.05, outline=True)
        px.dots(c, [((x0 + x1) / 2 - 10 + k * 4, y0 + 12) for k in range(6)], "brace", 0.8)
        # maniglia
        hnd = px.rrect(c, x0 + 22, y0 + 26, x1 - 22, y0 + 31, 2)
        px.paint(c, hnd, "acciaio", np.where(hnd.reg.V < y0 + 28, 0.95, 0.5), outline=True)


def oven_cavity(c: px.Canvas, opening: Shape, glow: float = 1.0, t: float = 0.0) -> None:
    """Interno del forno in prospettiva: pareti incandescenti, resistenze, griglia."""
    r = opening.reg
    x0, x1 = OVEN_WIN[0] - 6, OVEN_WIN[2] + 6
    y0, y1 = OVEN_WIN[1] - 6, OVEN_WIN[3] + 8
    bx0, bx1, by0, by1 = x0 + 26, x1 - 26, y0 + 18, y1 - 18
    pulse = 0.5 + 0.5 * math.sin(t * 5.0)
    heat = glow * (0.75 + 0.25 * pulse)
    # pareti: fondo più luminoso al centro
    d = np.sqrt(((r.U - (x0 + x1) / 2) / 90) ** 2 + ((r.V - (y0 + y1) / 2) / 70) ** 2)
    base = 0.12 + 0.45 * heat * np.clip(1 - d, 0, 1)
    side = (r.U < bx0) | (r.U > bx1) | (r.V < by0) | (r.V > by1)
    px.paint(c, opening, "brace", np.where(side, base * 0.8, base + 0.08), outline=False)
    for (a, b) in (((x0, y0), (bx0, by0)), ((x1, y0), (bx1, by0)), ((x0, y1), (bx0, by1)), ((x1, y1), (bx1, by1))):
        ln = px.line(c, a[0], a[1], b[0], b[1], 1)
        px.paint(c, Shape(ln.reg, ln.mask), "bordeaux", 0.1, outline=False)
    bw = px.rect(c, bx0, by0, bx1, by1)
    px.paint(c, Shape(bw.reg, px.outline_mask(bw.mask)), "bordeaux", 0.15, outline=False)
    # resistenze a zig-zag (in alto e in basso)
    for yy, amp in ((y0 + 9, 4), (y1 - 9, 4)):
        pts = [(x0 + 14 + k * 13, yy + (amp if k % 2 else -amp)) for k in range(12)]
        for (a, b) in zip(pts, pts[1:]):
            if b[0] > x1 - 10:
                break
            ln = px.line(c, a[0], a[1], b[0], b[1], 2.2)
            px.paint(c, ln, "brace", 0.55 + 0.45 * heat, outline=False)
    # griglia
    for k in range(9):
        u = bx0 - 18 + k * ((bx1 - bx0 + 36) / 8)
        ln = px.line(c, u, (y0 + y1) / 2 + 22, u + (u - (x0 + x1) / 2) * -0.15, (y0 + y1) / 2 + 8, 1)
        px.paint(c, ln, "acciaio", 0.55, outline=False)
    front = px.line(c, x0 + 10, (y0 + y1) / 2 + 22, x1 - 10, (y0 + y1) / 2 + 22, 1.5)
    px.paint(c, front, "acciaio", 0.75, outline=False)


def _draw_counter_base(c: px.Canvas) -> None:
    top = full_shape(c, WORLD_X0, COUNTER_Y, WORLD_X1, COUNTER_FRONT)
    r = top.reg
    depth = (r.V - COUNTER_Y) / (COUNTER_FRONT - COUNTER_Y)
    val = 0.5 + 0.22 * depth - 0.0006 * (r.U - 40)
    # venature del marmo
    vein = np.abs(np.sin(r.U * 0.07 + r.V * 0.11 + 4 * px.smooth_noise(r.U, r.V, 30, 3))) < 0.05
    val = np.where(vein, val - 0.22, val + 0.06 * (px.block_noise(r.U, r.V, 2, 13) - 0.5))
    # riflesso caldo della finestra sul piano
    refl = np.clip(1 - np.abs(r.U - WIN_CX) / 50, 0, 1) * np.clip(1 - depth * 2.2, 0, 1)
    px.paint(c, top, "pietra", val + 0.15 * refl, outline=False)
    edge = px.rect(c, WORLD_X0, COUNTER_FRONT, WORLD_X1, CABINET_Y)
    px.paint(c, edge, "pietra", np.where(edge.reg.V < COUNTER_FRONT + 2, 0.92, 0.42), outline=False)
    shadow = px.rect(c, WORLD_X0, CABINET_Y, WORLD_X1, CABINET_Y + 4)
    px.paint(c, shadow, "legno", 0.02, outline=False)
    # mobile: ante in legno con riquadri
    cab = full_shape(c, WORLD_X0, CABINET_Y + 4, WORLD_X1, FLOOR_Y)
    rc = cab.reg
    door_w = 66.0
    du = (rc.U + 30) % door_w
    gap = du < 2
    panel = (du > 9) & (du < door_w - 7) & (rc.V > CABINET_Y + 16) & (rc.V < FLOOR_Y - 24)
    bevel_l = panel & (du < 11)
    bevel_t = panel & (rc.V < CABINET_Y + 18)
    grain = 0.06 * np.sin(rc.U * 0.9 + 3 * px.smooth_noise(rc.U, rc.V, 14, 8)) + \
        0.05 * (px.block_noise(rc.U, rc.V * 0.25, 1, 2) - 0.5)
    val = np.where(gap, 0.02, np.where(panel, 0.42, 0.55)) + grain
    val = np.where(bevel_l | bevel_t, 0.18, val)
    val = val - 0.25 * np.clip((rc.V - CABINET_Y) / 160, 0, 1)
    px.paint(c, cab, "legno", val, outline=False)
    plinth = px.rect(c, WORLD_X0, FLOOR_Y - 12, WORLD_X1, FLOOR_Y)
    px.paint(c, plinth, "legno", 0.08, outline=False)
    draw_floor(c)
    for kx in np.arange(-30 + door_w - 6, WORLD_X1, door_w):
        knob = px.ellipse(c, kx - 3, CABINET_Y + 30, 2.2, 2.2)
        px.paint(c, knob, "oro", px.dome_light(knob), outline=True)


def draw_floor(c: px.Canvas) -> None:
    """Pavimento in cotto a mattonelle esagonali allungate (prospettiva semplice)."""
    fl = full_shape(c, WORLD_X0, FLOOR_Y, WORLD_X1, 1100)
    r = fl.reg
    depth = (r.V - FLOOR_Y)
    row = np.floor(depth / (10 + depth * 0.04))
    tu = (r.U - 135) / (1 + depth * 0.004)
    col = np.floor((tu + (row % 2) * 12) / 24)
    edge_v = ((depth / (10 + depth * 0.04)) % 1) < 0.12
    edge_u = (((tu + (row % 2) * 12) / 24) % 1) < 0.06
    tone = 0.45 + 0.15 * (px.block_noise(col, row, 1, 31) - 0.5) - 0.0008 * depth
    px.paint(c, fl, "muro", np.where(edge_v | edge_u, 0.12, tone), outline=False)


# ---------------------------------------------------------------------------
# Oggetti del piano (riusabili)
# ---------------------------------------------------------------------------

def shadow(c: px.Canvas, cx, cy, rx, ry, strength=0.25) -> None:
    sh = px.ellipse(c, cx, cy, rx, ry)
    px.paint(c, sh, "pietra", strength, outline=False)


def board(c: px.Canvas, cx, cy, rx, ry) -> None:
    shadow(c, cx + 6, cy + 9, rx + 4, ry + 4, 0.2)
    hx0 = cx + rx - 8
    handle_shadow = px.rrect(c, hx0 + 4, cy - 4, hx0 + 46, cy + 12, 6)
    px.paint(c, handle_shadow, "pietra", 0.22, outline=False)
    handle = px.rrect(c, hx0, cy - 8, hx0 + 40, cy + 6, 6)
    px.paint(c, handle, "legno", px.edge_light(handle, 0.55, 0.4), outline=True)
    hole = px.ellipse(c, hx0 + 31, cy - 1, 3, 2.2)
    px.paint(c, hole, "pietra", 0.3, outline=True)
    side = px.ellipse(c, cx, cy + 5, rx, ry)
    px.paint(c, side, "legno", 0.18 + 0.2 * np.clip(-side.nx, 0, 1), outline=True)
    top = px.ellipse(c, cx, cy, rx, ry)
    r = top.reg
    rings = np.sin(np.sqrt(((r.U - cx) * 0.9) ** 2 + ((r.V - cy) * 2.1) ** 2) * 0.55 +
                   2.5 * px.smooth_noise(r.U, r.V, 16, 17))
    val = 0.55 + 0.08 * rings - 0.18 * top.nx * 0.5 - 0.12 * top.ny + \
        0.05 * (px.block_noise(r.U, r.V, 2, 5) - 0.5)
    px.paint(c, top, "legno", val, outline=True)


def pizza(c: px.Canvas, cx, cy, rx, ry, seed=1) -> None:
    rng = np.random.default_rng(seed)
    under = px.ellipse(c, cx, cy + 2.5, rx, ry)
    px.paint(c, under, "crosta", 0.18, outline=True)
    crust = px.ellipse(c, cx, cy, rx, ry)
    r = crust.reg
    rad = np.sqrt(crust.nx ** 2 + crust.ny ** 2)
    k = 0.84
    w = np.clip((rad - k) / (1 - k), 0, 1)                     # 0 bordo interno, 1 bordo esterno
    dirx, diry = crust.nx / np.maximum(rad, 1e-3), crust.ny / np.maximum(rad, 1e-3)
    facing = -(dirx * 0.6 + diry * 0.8)                         # >0: lato verso la luce
    puff = np.clip(np.cos((w - 0.45) * math.pi), 0, 1) ** 1.5
    val = 0.38 + 0.38 * puff + 0.22 * (w - 0.5) * 2 * facing + 0.1 * (px.smooth_noise(r.U, r.V, 6, seed) - 0.5)
    char = (px.block_noise(r.U, r.V, 2, seed + 40) > 0.9) & (w > 0.25) & (w < 0.95)
    val = np.where(char, 0.06, val)
    px.paint(c, crust, "crosta", val, outline=True)

    # salsa con bordo irregolare
    sr = c.region(cx - rx, cy - ry, cx + rx, cy + ry)
    sn = px.smooth_noise(sr.U, sr.V, 5, seed + 3)
    snx, sny = (sr.U - cx) / rx, (sr.V - cy) / ry
    srad = np.sqrt(snx ** 2 + sny ** 2)
    sauce = Shape(sr, srad < k - 0.02 + 0.05 * (sn - 0.5))
    sval = 0.42 + 0.3 * (px.smooth_noise(sr.U, sr.V, 4, seed + 9) - 0.5) - 0.15 * (snx * 0.5 + sny * 0.7)
    specks = px.block_noise(sr.U, sr.V, 1, seed + 2) > 0.93
    sval = np.where(specks, 0.1, sval)
    px.paint(c, sauce, "salsa", sval, outline="sel")
    # olio sulla salsa
    oil = Shape(sr, sauce.mask & (px.block_noise(sr.U, sr.V, 1, seed + 5) > 0.975))
    px.paint(c, oil, "olio", 0.85, outline=False)

    # mozzarella sciolta a chiazze
    blobs = [(-0.42, -0.25), (0.05, -0.42), (0.45, -0.2), (-0.15, 0.05), (0.3, 0.22),
             (-0.5, 0.25), (0.62, 0.08), (0.0, 0.48), (-0.25, -0.5)]
    for i, (bu, bv) in enumerate(blobs):
        bcx, bcy = cx + bu * rx * 0.78, cy + bv * ry * 0.78
        brx = rx * (0.13 + 0.04 * rng.random())
        bry = brx * ry / rx * 1.05
        reg = c.region(bcx - brx * 1.4, bcy - bry * 1.4, bcx + brx * 1.4, bcy + bry * 1.4)
        nx, ny = (reg.U - bcx) / brx, (reg.V - bcy) / bry
        nn = px.smooth_noise(reg.U, reg.V, 3, seed + 20 + i)
        m = nx * nx + ny * ny < 0.75 + 0.6 * nn
        b = Shape(reg, m, np.clip(nx, -1, 1), np.clip(ny, -1, 1))
        val = 0.3 + 0.7 * px.dome_light(b, 0.15)
        golden = (px.block_noise(reg.U, reg.V, 1, seed + 60 + i) > 0.9) & (ny > -0.2)
        px.paint(c, b, "mozzarella", np.where(golden, 0.1, val), outline="sel")
        px.paint(c, Shape(reg, m & golden), "crosta", 0.8, outline=False)

    # foglie di basilico
    for (bu, bv, a, ln) in ((-0.2, -0.18, -0.6, 15), (0.18, -0.05, 2.5, 14), (0.42, -0.35, 0.4, 12),
                            (-0.45, 0.12, 2.2, 13), (0.15, 0.32, -0.3, 13)):
        lf = px.leaf(c, cx + bu * rx, cy + bv * ry, ln, 8, a, 0.05)
        vein = np.abs(lf.ny) < 0.14
        val = 0.4 + 0.35 * np.clip(-lf.ny * math.copysign(1, math.cos(a)), 0, 1) + 0.15 * (lf.nx < 0.4)
        px.paint(c, lf, "basilico", np.where(vein, 0.2, val), outline=True)
        px.dots(c, [(cx + bu * rx + math.cos(a) * ln * 0.35 - 1, cy + bv * ry + math.sin(a) * ln * 0.35 - 1.5)],
                "basilico", 1.0)


def oil_bottle(c: px.Canvas, cx, base) -> None:
    shadow(c, cx + 5, base + 1, 13, 4)
    body = px.rrect(c, cx - 10, base - 66, cx + 10, base, 4)
    shoulder = px.ellipse(c, cx, base - 66, 10, 9)
    neck = px.rect(c, cx - 4, base - 92, cx + 4, base - 68)
    glass = body | shoulder
    gr = glass.reg
    nx = np.clip((gr.U - cx) / 10, -1, 1)
    level = gr.V > base - 52
    val = np.where(level, 0.45 + 0.35 * np.clip(-nx, 0, 1) + 0.15 * (nx > 0.55),
                   0.55 + 0.3 * np.clip(-nx, 0, 1))
    px.paint(c, Shape(gr, glass.mask & level), "olio", val, outline=False)
    px.paint(c, Shape(gr, glass.mask & ~level), "vetro", val, outline=False)
    ol = px.outline_mask(glass.mask)
    px.paint(c, Shape(gr, ol), "olio", 0.05, outline=False)
    px.paint(c, neck, "vetro", px.cyl_light(neck), outline=True)
    cap = px.rect(c, cx - 5, base - 100, cx + 5, base - 92)
    px.paint(c, cap, "rame", px.cyl_light(cap), outline=True)
    spout = px.rect(c, cx - 1, base - 106, cx + 2, base - 100)
    px.paint(c, spout, "pietra", 0.6, outline=True)
    # etichetta senza testo: carta crema con rametto d'ulivo
    lab = px.rect(c, cx - 9, base - 40, cx + 9, base - 18)
    px.paint(c, lab, "crema", 0.55 + 0.35 * np.clip(-lab.nx, 0, 1), outline=True)
    stem = px.line(c, cx - 5, base - 23, cx + 5, base - 35, 1)
    px.paint(c, stem, "basilico", 0.2, outline=False)
    for k in range(3):
        lf = px.leaf(c, cx - 3 + k * 3, base - 26 - k * 3.5, 5, 2.4, -0.4 - (k % 2) * 1.6)
        px.paint(c, lf, "basilico", 0.45, outline=False)
    px.dots(c, [(cx + 2, base - 30)], "bordeaux", 0.3)
    # riflesso verticale sul vetro
    hl = px.rect(c, cx - 7, base - 64, cx - 5, base - 44)
    px.paint(c, hl, "olio", 1.0, outline=False)


def mozzarella_bowl(c: px.Canvas, cx, cy) -> None:
    shadow(c, cx + 5, cy + 15, 26, 5)
    body = px.ellipse(c, cx, cy + 2, 24, 14) & px.rect(c, cx - 25, cy, cx + 25, cy + 17)
    px.paint(c, body, "maiolica", 0.25 + 0.6 * np.clip(-body.nx * 0.6 + 0.3, 0, 1), outline=True)
    band = Shape(body.reg, body.mask & (np.abs(body.reg.V - cy - 7) < 1.2))
    px.paint(c, band, "oro", 0.6, outline=False)
    rim = px.ellipse(c, cx, cy, 24, 6.5)
    px.paint(c, rim, "ceramica", 0.75, outline=True)
    inner = px.ellipse(c, cx, cy + 0.5, 21, 5)
    px.paint(c, inner, "ceramica", 0.35, outline=False)
    for (u, v, rr) in ((-9, -2, 8), (6, -3, 8.5), (-1, 1, 7.5)):
        b = px.ellipse(c, cx + u, cy + v - 2, rr, rr * 0.85)
        b = b & px.rect(c, cx - 30, cy - 20, cx + 30, cy + 3)
        px.paint(c, b, "mozzarella", 0.2 + 0.8 * px.dome_light(b, 0.1), outline="sel")


def tomato(c: px.Canvas, cx, cy, rr, seed=0) -> None:
    shadow(c, cx + 3, cy + rr * 0.8, rr, rr * 0.35)
    t = px.ellipse(c, cx, cy, rr, rr * 0.88)
    lobes = 0.12 * np.cos(np.arctan2(t.ny, t.nx) * 5 + seed)
    px.paint(c, t, "pomodoro", 0.12 + 0.8 * px.dome_light(t, 0.1) + lobes * 0.3, outline=True)
    px.dots(c, [(cx - rr * 0.4, cy - rr * 0.45)], "pomodoro", 1.0)
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5 + seed
        lf = px.leaf(c, cx + 0.5, cy - rr * 0.78, rr * 0.55, 2.4, a)
        px.paint(c, lf, "basilico", 0.35, outline=False)
    stem = px.rect(c, cx - 0.5, cy - rr * 0.78 - 3, cx + 1.5, cy - rr * 0.78)
    px.paint(c, stem, "basilico", 0.2, outline=False)


def basil_vase(c: px.Canvas, cx, base) -> None:
    shadow(c, cx + 6, base + 1, 18, 4)
    body = px.ellipse(c, cx, base - 17, 16, 18) & px.rect(c, cx - 17, base - 32, cx + 17, base)
    r = body.reg
    stripe = (np.abs(((r.V - base) % 9) - 4.5) < 1.0)
    val = 0.2 + 0.65 * px.dome_light(body, 0.1)
    px.paint(c, body, "maiolica", val, outline=True)
    px.paint(c, Shape(r, body.mask & stripe & (np.abs(body.nx) < 0.85)), "ceramica", 0.55 + 0.4 * np.clip(-body.nx, 0, 1),
             outline=False)
    neck = px.ellipse(c, cx, base - 32, 12, 3.5)
    px.paint(c, neck, "maiolica", 0.15, outline=True)
    soil = px.ellipse(c, cx, base - 32.5, 10, 2.5)
    px.paint(c, soil, "legno", 0.08, outline=False)
    rng = np.random.default_rng(7)
    leaves = []
    for k in range(26):
        a = -math.pi / 2 + rng.normal(0, 0.75)
        dist = rng.uniform(4, 44)
        lx = cx + math.cos(a) * dist * 0.75
        ly = base - 34 + math.sin(a) * dist
        leaves.append((ly, lx, a + rng.normal(0, 0.6), rng.uniform(10, 15)))
    for k, (ly, lx, a, ln) in enumerate(sorted(leaves, reverse=True)):
        if k % 3 == 0:
            st = px.line(c, cx + (lx - cx) * 0.2, base - 33, lx, ly, 1)
            px.paint(c, st, "basilico", 0.25, outline=False)
        lf = px.leaf(c, lx, ly, ln, ln * 0.62, a, 0.06)
        vein = np.abs(lf.ny) < 0.12
        val = 0.3 + 0.45 * np.clip(1 - lf.nx, 0, 1) * (0.6 + 0.4 * np.clip(-lf.ny, 0, 1)) + 0.15 * (ly < base - 60)
        px.paint(c, lf, "basilico", np.where(vein, 0.18, val), outline=True)


def towel(c: px.Canvas, x0, x1, y_top) -> None:
    """Canovaccio a quadri rossi e bianchi appoggiato sul piano e che pende dal bordo."""
    on_top = px.polygon(c, [(x0 + 4, y_top), (x1 - 2, y_top + 3), (x1 + 3, COUNTER_FRONT + 1),
                            (x0 - 2, COUNTER_FRONT + 1)])
    hang_pts = [(x0 - 2, COUNTER_FRONT), (x1 + 3, COUNTER_FRONT)]
    for i in range(9):
        u = x1 + 3 - (x1 + 5 - x0) * i / 8
        hang_pts.append((u + 3 * math.sin(i * 1.7), COUNTER_FRONT + 50 + 5 * math.sin(i * 1.9) + i * 1.2))
    hang = px.polygon(c, hang_pts)
    for sh, persp in ((on_top, 0.55), (hang, 1.0)):
        r = sh.reg
        fold = np.sin((r.U - x0) * 0.32 + 0.6)
        cu = np.floor((r.U - x0 + 1.5 * fold) / 7)
        cv = np.floor((r.V - y_top) / (7 * persp))
        check = (cu + cv) % 2 == 0
        red = (cu % 2 == 0) | (cv % 2 == 0)
        light = 0.6 + 0.28 * fold - (0.18 if persp == 1.0 else 0.0)
        px.paint(c, Shape(r, sh.mask & red & check), "tessuto", light, outline=False)
        px.paint(c, Shape(r, sh.mask & red & ~check), "tessuto", light - 0.25, outline=False)
        px.paint(c, Shape(r, sh.mask & ~red), "crema", light + 0.2, outline=False)
        ol = px.outline_mask(sh.mask)
        px.paint(c, Shape(r, ol), "tessuto", 0.0, outline=False)


def flour_dust(c: px.Canvas, cx, cy, rx, ry, n=60, seed=3) -> None:
    rng = np.random.default_rng(seed)
    a = rng.uniform(0, 2 * math.pi, n)
    d = rng.uniform(0, 1, n) ** 0.7
    pts = np.stack([cx + np.cos(a) * d * rx, cy + np.sin(a) * d * ry], 1)
    px.dots(c, pts, "farina", rng.uniform(0.5, 1.0, n))


# ---------------------------------------------------------------------------
# FRONT: basilico in primo piano
# ---------------------------------------------------------------------------

def draw_front_basil(c: px.Canvas) -> None:
    sprigs = [(-16, 470, [(-1.0, 52), (-0.55, 60), (-0.15, 48), (0.25, 40)]),
              (292, 410, [(-2.2, 46), (-2.7, 52), (-1.8, 38)])]
    for (bx, by, leaves) in sprigs:
        for a, ln in leaves:
            tipx, tipy = bx + math.cos(a) * ln * 0.25, by + math.sin(a) * ln * 0.25
            st = px.line(c, bx, by, tipx, tipy, 2.5)
            px.paint(c, st, "basilico", 0.3, outline=True)
            lf = px.leaf(c, tipx, tipy, ln, ln * 0.55, a, 0.07)
            vein = np.abs(lf.ny) < 0.08
            side_vein = (np.abs(((lf.nx * 6) % 1) - 0.5) < 0.08) & (np.abs(lf.ny) < 0.7)
            val = 0.25 + 0.5 * np.clip(1 - lf.nx * 0.8, 0, 1) * (0.55 + 0.45 * np.clip(-lf.ny, 0, 1))
            val = np.where(vein | side_vein, val - 0.2, val)
            px.paint(c, lf, "basilico", val, outline=True)

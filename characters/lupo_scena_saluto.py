"""SCENA COMPLETA di prova al porto: il lupo entra camminando, rallenta, si ferma, si GIRA verso di noi
(giro continuo di lupo_turn), SALUTA, PARLA (bocca a tempo, senza audio) e resta vivo (respiro, ciglia).
Luce di scena di lupo_luce. 12 s, 360x640 x3 = 1080x1920, lupo incollato a pixel interi.
Uso: python3 -m characters.lupo_scena_saluto [giorno|tramonto] -> output/lupo_base/10_saluto_porto_<ora>.mp4"""
from __future__ import annotations

import math
import sys

import numpy as np
from PIL import Image

from characters import lupo_luce as LU
from characters import lupo_walk as L
from characters.base import lupo_base_v2 as B
from characters.lupo_pose import POSES, arms_from, rotated
from characters.lupo_turn import body_turn
from engine.video import VideoWriter

GY, X0, K = 505, -60, 1.0
WALK, SLOW, HOLD, TURN, RAISE, WAVE, TALK, REST = 120, 30, 12, 10, 8, 52, 78, 50
T_SLOW = WALK
T_HOLD = T_SLOW + SLOW
T_TURN = T_HOLD + HOLD
T_RAISE = T_TURN + TURN
T_WAVE = T_RAISE + RAISE
T_TALK = T_WAVE + WAVE
T_REST = T_TALK + TALK
N = T_REST + REST
# bocca che parla: 0 chiusa, 1 "o", 2 aperta; cambia ogni 3 fotogrammi
TALK_SEQ = [1, 2, 1, 0, 2, 2, 1, 0, 0, 1, 2, 1, 2, 0, 1, 2, 2, 1, 0, 0, 2, 1, 2, 1, 0, 0]
MOUTH = ("smirk", "o", "laugh")
# posa a metà dell'alzata: gomito basso, avambraccio già su
ARC = {"arm_l": 75, "forearm_l": -10, "arm_r": -35, "forearm_r": 105, "head": -4}


def ease(s):
    s = min(1.0, max(0.0, s))
    return s * s * (3 - 2 * s)


def amp_at(i):
    if i < T_SLOW:
        return 1.0
    return 1 - ease((i - T_SLOW) / SLOW) if i < T_HOLD else 0.0


def front(F, x, g, k, pose, expr, dy=0):
    """Lupo davanti con posa e respiro (dy px: la parte alta sale, i piedi restano a terra)."""
    p = dict(pose)
    arms = arms_from(p)
    raised = tuple(s for s, a in zip((-1, 1), arms) if B.arm_chain(x, g, k, s, a[0], a[1])[2][1] < g + (B.SH[1] - 6) * k)
    B.body_front(F, x, g, k, dict(B.TPOSE, arms=arms, arms_front=(-1, 1)), skip_head=True)   # coda + corpo
    g2 = g - dy
    for s, a in zip((-1, 1), arms):
        if s not in raised:
            B.draw_arm(F, x, g2, k, s, a)
    e = B.EXPR[expr] if isinstance(expr, str) else expr
    with rotated(F, x, g2 + (B.NECK_Y + 2) * k, p.get("neck", 0) + p.get("head", 0)):
        B.head(F, x, g2 + B.HEAD_Y * k, k * B.HS, e)
    B.bandana_front(F, x, g2 + (B.NECK_Y + 2) * k, k)
    for s, a in zip((-1, 1), arms):
        if s in raised:
            B.draw_arm(F, x, g2, k, s, a)


def mix(p, q, t):
    keys = set(p) | set(q)
    return {kk: p.get(kk, 0) + (q.get(kk, 0) - p.get(kk, 0)) * t for kk in keys}


def wolf_frame(i, F, xw):
    """Disegna il fotogramma i del lupo sulla sua tela (piedi a L.G, centro a L.X)."""
    x, g = L.X, L.G
    blink = (i - T_TURN) % 75 in (60, 61, 62) and i >= T_RAISE
    if i < T_TURN:                                              # camminata, frenata, attesa di profilo
        j = min(i, T_HOLD)
        k_ = i - T_HOLD
        breath = int(round(1 - math.cos(2 * math.pi * k_ / 60))) // 2 if k_ >= 0 else 0
        L.frame(j, amp=amp_at(i), breath=breath, expr="sicuro", F=F, ground=False)
        return
    if i < T_RAISE:                                             # giro: 90 -> 0 gradi
        th = 90 * (1 - ease((i - T_TURN + 1) / TURN))
        u = (i - T_TURN + 1) / TURN                           # passetto: prima il piede vicino, poi il lontano
        ln = 3.5 * math.sin(math.pi * min(1, u * 2)) if u < 0.5 else 0.0
        lf = 3.5 * math.sin(math.pi * (u * 2 - 1)) if u >= 0.5 else 0.0
        body_turn(F, x, g, K, round(th / 5) * 5, lift_near=ln, lift_far=lf)
        return
    down, wave = POSES["braccia giu"], dict(POSES["saluto"])
    e = dict(B.EXPR["sicuro"], mouth="smile")
    if blink:
        e["eyes"] = "closed"
    if i < T_TALK:                                              # alza la zampa e saluta
        if i < T_WAVE:
            u = ease((i - T_RAISE + 1) / RAISE)               # zampa ad arco, vicina al corpo (non dritta in fuori)
            pose = mix(down, ARC, u * 2) if u < 0.5 else mix(ARC, wave, u * 2 - 1)
        else:
            pose = dict(wave, forearm_r=wave["forearm_r"] + 22 * math.sin(2 * math.pi * (i - T_WAVE) / 14))
        front(F, x, g, K, pose, e)
        return
    k_ = i - T_TALK
    pose = mix(wave, down, ease((k_ + 1) / 6)) if k_ < 6 else down
    if i < T_REST:                                              # parla
        e["mouth"] = MOUTH[TALK_SEQ[(k_ // 3) % len(TALK_SEQ)]]
        pose = dict(pose, head=3 * math.sin(2 * math.pi * k_ / 40))
    breath = int(round(1 - math.cos(2 * math.pi * k_ / 60))) // 2
    front(F, x, g, K, pose, e, dy=breath)


def main(ora="giorno"):
    bg = np.array(Image.open(f"reference/sfondi/porto_v3_estate_{ora}.png").convert("RGB"))[1::3, 1::3].copy()
    L.K = K
    pal = B.palette(LU.LUCI[ora]["palette"], eyes="verde")
    xs, x = [], float(X0)
    for i in range(N):
        xs.append(x)
        x += 4 * L.A * K / L.N * (amp_at(i) if i < T_HOLD else 0.0)
    vw = VideoWriter(f"output/lupo_base/10_saluto_porto_{ora}.mp4", size=(360, 640), scale=3)
    keep = []
    for i in range(N):
        F = B.Fig(L.W, L.H, pal)
        wolf_frame(i, F, xs[i])
        rgb = LU.grade(F.rgb, F.alpha, ora)
        out = bg.copy()
        cx = xs[i] + 2
        x0s, x1s = max(0, int(cx - 30)), min(360, int(cx + 30))
        if x1s > x0s:
            yy, xx = np.mgrid[GY - 6:GY + 6, x0s:x1s]
            sh = ((xx + 0.5 - cx) / 26) ** 2 + ((yy + 0.5 - GY) / 4.5) ** 2 < 1
            reg = out[GY - 6:GY + 6, x0s:x1s]
            reg[sh] = (reg[sh] * np.array([0.55, 0.6, 0.75])).astype(np.uint8)
        ys, xs_ = np.nonzero(F.alpha)
        tx, ty = xs_ + int(round(xs[i] - L.X)), ys + GY - L.G
        ok = (tx >= 0) & (tx < 360) & (ty >= 0) & (ty < 640)
        out[ty[ok], tx[ok]] = rgb[ys[ok], xs_[ok]]
        vw.write(out)
        if i in (60, T_HOLD + 5, T_TURN + 3, T_TURN + 6, T_RAISE + 2, T_WAVE + 10, T_TALK + 20, N - 1):
            keep.append(out)
    vw.close()
    sheet = np.concatenate([f[300:540, 90:300] for f in keep], axis=1)
    Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST) \
        .save(f"output/lupo_base/10_saluto_porto_{ora}_contact.png")
    print(f"  output/lupo_base/10_saluto_porto_{ora}.mp4 ({N} fotogrammi)")


if __name__ == "__main__":
    main(*sys.argv[1:])

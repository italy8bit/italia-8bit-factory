"""Storyboard di "Il vecchio italiano" (60 s, IN REVISIONE 27/12/2026): riquadri veri alla griglia nativa 360x640 (V3).

    python3 -m tools.storyboard_vecchio            -> riquadri + output/vecchio_italiano/storyboard_1.png, _2.png
    python3 -m tools.storyboard_vecchio salotto    -> solo i riquadri di un luogo (salotto | bar | armadio | cantiere)
    python3 -m tools.storyboard_vecchio foglio     -> solo i fogli
Alex narra fuori campo nel cerchio parlante (Bibbia 5.4.1); si vede in scena solo nel finale.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image

from characters import alex_cappello as CA
from characters.base import lupo_base_v2 as B
from characters import lupo_luce as LU
from characters import alex_anim as AA
from engine.gfx import arcade_font as AF
from engine.gfx import cerchio_parlante as CP
from engine.gfx import hud_v2 as HV
from tools import vecchio_fermi as T
from tools.storyboard_who_is_alex import ALTEZZA_M, PAL, PX_K1, firma, proietta, sottotitolo

OUT = os.path.join(T.OUT, "storyboard")


class _AlexNelCerchio:
    """Nel cerchio Alex com'è: senza il costume di Colombo e senza la punta della coda, che da sola sembra una macchia."""

    @staticmethod
    def draw(F, x, g, k, vista, **kw):
        return CA.A.draw(F, x, g, k, vista, solo={n for n, *_ in CA.A.STRATI[vista] if n != "coda"}, **kw)


CP.AC = _AlexNelCerchio
W, H = 360, 640

# id: (inizio, fine, titolo, camera, voce, nota)
R = {
    "1a": (0, 4, "HOOK", "Lento avanti sul Nonno", "ALEX (sottovoce): Il vecchio italiano. Non sa niente... ma te lo spiega.", "Escavatore e betoniera girano. Contrabbasso in punta di piedi"),
    "2a": (4, 7, "PASSATO", "Larga, da documentario", "ALEX: Vive nel presente. Contro la sua volontà.", "Il Nonno fissa il vuoto, il gatto respira"),
    "2b": (7, 9.6, "PASSATO", "Stacco: primo piano", "NONNO: Una volta sì che si stava bene!", "Il Nonno si illumina"),
    "2c": (9.6, 12, "PASSATO", "Resta sul primo piano", "ALEX: Avevano il bagno in cortile.", "Silenzio, due battiti di ciglia"),
    "3a": (12, 14.8, "GIOVANI", "Divano, i due di fronte", "NONNO: Alla tua età io lavoravo!", "Il bimbo non alza gli occhi dal telefono"),
    "3b": (14.8, 17.6, "GIOVANI", "Stretta sul Nonno", "ALEX: Infatti è in pensione da trent'anni.", "Il Nonno guarda in camera"),
    "3c": (17.6, 19.6, "TRE ORE AL BAR", "Fissa: le ore passano", "(solo musica)", "Tazzine: 2, 5, 9, 14, una pila a ogni battuta"),
    "3d": (19.6, 22, "TRE ORE AL BAR", "Fissa", "NONNO: Sono distrutto.", "14 tazzine vuote"),
    "4a": (22, 24.4, "INTERNET", "Il telefono in primo piano", "NONNO: Di Internet non mi fido!", "Il telefono galleggia, lui lo studia"),
    "4b": (24.4, 28.6, "INTERNET", "Indietro: la stanza si riempie", "ALEX: Poi legge che domani spengono il sole... e avvisa trentasette gruppi.", "37 bustine vere, contate. Un pop ciascuna"),
    "4c": (28.6, 30.2, "INTERNET", "Primo piano", "NONNO: Pronto? Pronto?!", "Ha all'orecchio il telecomando"),
    "4d": (30.2, 32, "INTERNET", "Primo piano", "ALEX: Quello è il telecomando.", "Il Nonno si ferma a bocca aperta"),
    "5a": (32, 33.6, "ESPERTO", "Al tavolino, in due", "UOMO: Ho la febbre.", ""),
    "5b": (33.6, 36.4, "ESPERTO", "Stretta sul Nonno, solenne", "NONNO: Non sono un medico, ma... latte e miele.", "Fisarmonica solenne"),
    "5c": (36.4, 38.2, "ESPERTO", "Al tavolino, in due", "UOMO: E la macchina non parte.", ""),
    "5d": (38.2, 40, "ESPERTO", "Stretta, identica a prima", "NONNO: Latte e miele.", "Stessa inquadratura: è la battuta"),
    "6a": (40, 41.4, "RISPARMIO", "Fissa sull'armadio che trema", "(rullo di tamburo)", "Didascalia su livello separato"),
    "6b": (41.4, 43, "RISPARMIO", "La camera trema con la caduta", "(la banda esplode)", "96 sacchetti, le ante si spalancano"),
    "6c": (43, 44.6, "RISPARMIO", "Fissa", "NONNO: Non si sa mai!", "Il Nonno spunta dal mucchio"),
    "6d": (44.6, 48, "RISPARMIO", "Lento avanti sul Nonno", "ALEX: Ha il caricabatterie del '98. Il telefono, no.", ""),
    "7a": (48, 51.4, "FINALE", "Dalla buca, sopra la rete", "ALEX: Per fortuna io sono diverso. Io sono moderno.", "Prima volta che Alex si vede in scena"),
    "7b": (51.4, 53.2, "FINALE", "Uguale", "ALEX: Sempre con quel telefono!", "Il bimbo passa dietro col telefono"),
    "7c": (53.2, 54.6, "IMPACT MODE", "Primo piano di Alex", "ALEX: Ai miei tempi!", "Musica al massimo, poi stop"),
    "7d": (54.6, 56, "SILENZIO", "Uguale a 7a", "(niente, solo il toc del cappello)", "Il cappello gli cade in testa"),
    "7e": (56, 57.2, "FINALE", "Uguale", "NONNO: Benvenuto.", "Il Nonno scivola accanto ad Alex"),
    "7f": (57.2, 58.8, "FINALE", "Lento avanti su Alex", "ALEX (piano): ...Capisci?", "Occhiolino, torna il fischiettio"),
    "7g": (58.8, 60, "LOOP", "Torna alla camera iniziale", "(fischiettio)", "Ultimo fotogramma = primo fotogramma"),
}

CAM = {
    "sal_larga": {"eye": [-0.1, 1.45, 2.0], "target": [-0.15, 1.12, -3], "mm": 27},
    "sal_stretta": {"eye": [-0.15, 1.55, -0.1], "target": [-0.15, 1.5, -3], "mm": 27},
    "sal_due": {"eye": [-0.15, 1.5, 1.0], "target": [-0.15, 1.15, -3], "mm": 25},
    "bar_largo": {"eye": [-0.05, 1.65, 2.1], "target": [-0.05, 1.14, -2.2], "mm": 26},
    "bar_nonno": {"eye": [-0.42, 1.55, 0.9], "target": [-0.45, 1.24, -2.2], "mm": 30},
    "arm_vicino": {"eye": [0.15, 1.6, 2.5], "target": [0.13, 1.28, -4], "mm": 31},
    "can_impact": {"eye": [0.0, 1.95, -3.7], "target": [-0.25, 1.55, 0.6], "mm": 38},
}


# ---------------------------------------------------------------- oggetti piccoli, livello del personaggio (pixel nativi)
def rett(fr, x0, y0, x1, y1, c):
    x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
    fr[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = c


def telefono(fr, cx, cy, s=1.0, retro=True):
    """Telefono che galleggia (gli NPC non hanno braccia): retro scuro con la fotocamera, o schermo acceso."""
    w, h = 13 * s, 24 * s
    rett(fr, cx - w - 1, cy - h - 1, cx + w + 1, cy + h + 1, (14, 16, 26))
    rett(fr, cx - w, cy - h, cx + w, cy + h, (52, 60, 84) if retro else (190, 232, 246))
    rett(fr, cx - w, cy - h, cx - w + 2 * s, cy + h, (96, 108, 140) if retro else (240, 252, 255))
    if retro:
        rett(fr, cx - w + 4 * s, cy - h + 3 * s, cx - w + 13 * s, cy - h + 12 * s, (24, 28, 42))
        rett(fr, cx - w + 6 * s, cy - h + 5 * s, cx - w + 9 * s, cy - h + 8 * s, (150, 196, 255))
    return fr


def telecomando(fr, cx, cy, s=1.0):
    w, h = 8 * s, 30 * s
    rett(fr, cx - w - 1, cy - h - 1, cx + w + 1, cy + h + 1, (12, 12, 18))
    rett(fr, cx - w, cy - h, cx + w, cy + h, (58, 58, 70))
    rett(fr, cx - w, cy - h, cx - w + 2 * s, cy + h, (104, 104, 122))
    rett(fr, cx + w - 6 * s, cy - h + 3 * s, cx + w - 2 * s, cy - h + 7 * s, (232, 67, 44))
    for r in range(5):
        for c in range(3):
            rett(fr, cx - w + (3 + 4 * c) * s, cy - h + (13 + 7 * r) * s, cx - w + (6 + 4 * c) * s, cy - h + (17 + 7 * r) * s, (236, 230, 214))
    return fr


def bustina(fr, cx, cy, s):
    w, h = int(11 * s), int(8 * s)
    x0, y0 = int(cx - w), int(cy - h)
    rett(fr, x0 - 1, y0 - 1, x0 + 2 * w + 1, y0 + 2 * h + 1, (60, 40, 40))
    rett(fr, x0, y0, x0 + 2 * w, y0 + 2 * h, (250, 244, 226))
    for i in range(2 * w):                                   # lembo a V e ombra sotto
        y = y0 + int((1 - abs(i - w) / w) * h * 1.15)
        rett(fr, x0 + i, y, x0 + i + 1, y + max(1, int(s)), (176, 140, 110))
    rett(fr, x0, y0 + 2 * h - max(1, int(s)), x0 + 2 * w, y0 + 2 * h, (214, 198, 170))
    r = max(2, int(2.6 * s))
    rett(fr, x0 + 2 * w - r, y0 - r, x0 + 2 * w + r, y0 + r, (232, 67, 44))        # pallino "nuovo messaggio"
    return fr


def voce_fuori(fr, testo, sagoma, expr="sicuro", talk=1):
    posto = CP.scegli(testo, sagoma)
    if (CP.ingombro(posto, testo) & sagoma).any():
        print("ATTENZIONE: il cerchio tocca un personaggio:", testo)
    return CP.cerchio(fr, "alex", 3, testo, talk=talk, expr=expr, pop=9, posto=posto)


def salva(idd, fr):
    firma(fr)
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(np.kron(fr, np.ones((3, 3, 1), np.uint8))).save(os.path.join(OUT, idd + ".png"))
    print(idd, flush=True)


def con(fr, chi, p, cam, dep, sag=None, **kw):
    """NPC nella scena + sua sagoma (serve al cerchio per non coprirlo)."""
    out = T.npc(fr, chi, p, cam, dep, **kw)
    m = np.any(out != fr, axis=-1)
    return out, (m if sag is None else sag | m)


# ---------------------------------------------------------------- luoghi
def salotto():
    c = [CAM["sal_larga"], CAM["sal_stretta"], CAM["sal_due"]]
    f, d = T.mondo("interni", c, {"room": "salotto"}, "shots")
    P0 = (-0.15, 0.42, -2.85)
    fr, s = con(f[0], "nonno", P0, c[0], d[0])
    salva("2a", voce_fuori(fr, "Vive nel presente. Contro la sua *volontà*.", s))
    fr, s = con(f[1], "nonno", P0, c[1], d[1], talk=3)
    sottotitolo(fr, "Una volta sì che si stava *bene*!")
    salva("2b", fr)
    fr, s = con(f[1], "nonno", P0, c[1], d[1], lid=0.5)
    salva("2c", voce_fuori(fr, "Avevano il *bagno* in cortile.", s, "capisci"))
    # giovani: nonno a sinistra, bimbo a destra col telefono
    Pn, Pb = (-0.62, 0.42, -2.8), (0.36, 0.42, -2.75)
    fr, s = con(f[2], "nonno", Pn, c[2], d[2], talk=3)
    fr, s = con(fr, "bimbo", Pb, c[2], d[2], s, lid=0.5)
    x, y, px = proietta(c[2], (Pb[0], Pb[1] + 0.33, Pb[2] + 0.3))
    telefono(fr, x, y, 0.62)
    sottotitolo(fr, "Alla tua età io *lavoravo*!")
    salva("3a", fr)
    fr, s = con(f[1], "nonno", P0, c[1], d[1])
    salva("3b", voce_fuori(fr, "Infatti è in pensione da *trent'anni*.", s, "sorriso vero"))
    # internet
    fr, s = con(f[1], "nonno", P0, c[1], d[1], talk=2, lid=0.5)
    telefono(fr, 262, 440, 1.8)
    sottotitolo(fr, "Di *Internet* non mi fido!")
    salva("4a", fr)
    fr, s = con(f[0], "nonno", P0, c[0], d[0], talk=1)
    x, y, _ = proietta(c[0], (P0[0], P0[1] + 0.42, P0[2] + 0.4))
    rng = np.random.default_rng(12)
    testo = "Poi legge che domani spengono il *sole*... e avvisa *trentasette* gruppi."
    posto = CP.scegli(testo, s)
    vieta = CP.ingombro(posto, testo) | s
    messe = []
    for _ in range(20000):                                   # 37 bustine, distanti tra loro, mai sul viso o sul cerchio
        if len(messe) == 37:
            break
        bx, by = rng.uniform(16, W - 16), rng.uniform(70, 590)
        sc = 0.75 + 1.0 * min(1.0, np.hypot(bx - x, by - y) / 330)
        x0, x1, y0, y1 = int(bx - 13 * sc), int(bx + 13 * sc), int(by - 11 * sc), int(by + 10 * sc)
        if x0 < 2 or x1 > W - 2 or vieta[max(0, y0):y1, x0:x1].any():
            continue
        if any(abs(bx - a) < 12 * (sc + q) and abs(by - b) < 9.5 * (sc + q) for a, b, q in messe):
            continue
        messe.append((bx, by, sc))
    print("bustine:", len(messe))
    for b in sorted(messe, key=lambda q: q[2]):
        bustina(fr, *b)
    telefono(fr, x, y, 0.8)
    salva("4b", CP.cerchio(fr, "alex", 3, testo, talk=2, expr="sicuro", pop=9, posto=posto))
    x, y, px = proietta(c[1], (P0[0] + 0.33, P0[1] + 1.0, P0[2]))
    fr, s = con(f[1], "nonno", P0, c[1], d[1], talk=3)
    telecomando(fr, x, y, 1.7)
    sottotitolo(fr, "Pronto? *Pronto*?!")
    salva("4c", fr)
    fr, s = con(f[1], "nonno", P0, c[1], d[1], talk=1)
    telecomando(fr, x, y, 1.7)
    s[int(y - 55):int(y + 55), int(x - 16):int(x + 16)] = True
    salva("4d", voce_fuori(fr, "Quello è il *telecomando*.", s, "capisci"))


def bar():
    c = [CAM["bar_largo"], CAM["bar_largo"], CAM["bar_largo"], CAM["bar_nonno"]]
    f, d = T.mondo("interni", c, {"room": "bar", "tazze": [5, 14, 2, 2]}, "shots")
    P0, Pn, Pu = (-0.05, 0.12, -1.55), (-0.5, 0.12, -1.55), (0.42, 0.12, -1.7)
    fr, s = con(f[0], "nonno", P0, c[0], d[0])
    salva("3c", fr)
    fr, s = con(f[1], "nonno", P0, c[1], d[1], talk=2, lid=0.5)
    sottotitolo(fr, "Sono *distrutto*.")
    salva("3d", fr)
    for idd, t, tk in (("5a", "Ho la *febbre*.", 2), ("5c", "E la *macchina* non parte.", 3)):
        fr, s = con(f[2], "nonno", Pn, c[2], d[2])
        fr, s = con(fr, "uomo", Pu, c[2], d[2], s, talk=tk, lid=0.5 if idd == "5a" else 0)
        sottotitolo(fr, t)
        salva(idd, fr)
    for idd, t in (("5b", "Non sono un medico, ma... *latte e miele*."), ("5d", "*Latte e miele*.")):
        fr, s = con(f[3], "nonno", Pn, c[3], d[3], talk=2)
        sottotitolo(fr, t)
        salva(idd, fr)


def armadio():
    stati = [{"apri": 0.0, "cade": 0.0, "trema": 1.0}, {"apri": 1.0, "cade": 0.42}, {"apri": 1.0, "cade": 1.0}, {"apri": 1.0, "cade": 1.0}]
    c = [T.CAM["trema"], T.CAM["valanga"], T.CAM["valanga"], CAM["arm_vicino"]]
    f, d = T.mondo("interni", c, {"room": "armadio", "armadio": stati}, "shots")
    fr = f[0].copy()
    for r, y in (("ARMADIO:", 100), ("NON APRIRE", 126)):
        AF.draw(fr, W // 2, y, r, "cream", 1, "center")
    salva("6a", fr)
    salva("6b", f[1].copy())
    P0 = (0.15, 0.32, -1.75)
    fr, s = con(f[2], "nonno", P0, c[2], d[2], talk=3)
    sottotitolo(fr, "Non si sa *mai*!")
    salva("6c", fr)
    fr, s = con(f[3], "nonno", P0, c[3], d[3])
    salva("6d", voce_fuori(fr, "Ha il *caricabatterie* del '98. Il telefono, no.", s, "capisci"))


def cantiere():
    from tools.proof_who_is_alex import outline, parola_impact, verde
    k, z = T.CAM["hook"], T.CAM["finale"]
    c = [k, z, CAM["can_impact"]]
    f, d = T.mondo("cantiere", c)
    fr, s = con(f[0], "nonno", (0.05, 0, 0.62), k, d[0], vista="dietro")
    salva("7g", fr.copy())
    salva("1a", voce_fuori(fr, "Il vecchio italiano. Non sa niente... ma te lo *spiega*.", s))
    PA = (-0.5, 0, 0.6)
    fr = T.alex(f[1], PA, z, d[1], cappello=False, expr="sicuro", vista="34", talk=1)
    sottotitolo(fr, "Per fortuna io sono diverso. Io sono *moderno*.")
    salva("7a", fr)
    Pb = (0.62, 0.12, 1.35)
    fr, _ = con(f[1], "bimbo", Pb, z, d[1], lid=0.5)
    x, y, _ = proietta(z, (Pb[0], Pb[1] + 0.42, Pb[2] - 0.3))
    telefono(fr, x, y, 0.5)
    fr = T.alex(fr, PA, z, d[1], cappello=False, expr="ma che fai", talk=2)
    sottotitolo(fr, "Sempre con quel *telefono*!")
    salva("7b", fr)
    # impact: Alex davanti a tutto, coi suoi colori
    sx, sy, px = proietta(c[2], (-0.25, 0, 0.6))
    kk = ALTEZZA_M * px / PX_K1
    F = B.Fig(W, H, PAL)
    base = verde(f[2])
    F.rgb[:] = base
    F.alpha[:] = False
    CA.A.draw(F, int(sx), int(sy) + 70, kk, "davanti", posa=AA.posa("davanti", 0, kk), expr="ma che fai", opzioni={"talk": 2})
    al, m = LU.grade(F.rgb, F.alpha, "giorno"), np.asarray(F.alpha, bool)
    parola_impact(base, [("AI MIEI", "crema")], 3, 130)
    parola_impact(base, [("TEMPI!", "rosso")], 4, 184)
    base[m] = al[m]
    salva("7c", outline(base, m, None))
    fr = T.alex(f[1], PA, z, d[1], expr="sorpreso", cade=17, storto=12)
    salva("7d", fr)
    fr, _ = con(f[1], "nonno", (0.62, 0.2, 0.7), z, d[1], talk=2)
    salva_ = T.alex(fr, PA, z, d[1], expr="sorpreso")
    sottotitolo(salva_, "*Benvenuto*.")
    salva("7e", salva_)
    fr, _ = con(f[1], "nonno", (0.62, 0.2, 0.7), z, d[1])
    fr = T.alex(fr, PA, z, d[1], expr="occhiolino", talk=1)
    sottotitolo(fr, "...*Capisci*?")
    salva("7f", fr)


# ---------------------------------------------------------------- fogli
def righe(s, maxw, n):
    out = [""]
    for p in s.split():
        q = (out[-1] + " " + p).strip()
        if HV.measure(q) > maxw and out[-1]:
            out.append(p)
        else:
            out[-1] = q
    return out[:n]


def fogli():
    assert abs(sum(b - a for a, b, *_ in R.values()) - 60) < 1e-6
    ids = list(R)
    for n, (parte, tit) in enumerate(((ids[:15], "1 DI 2"), (ids[15:], "2 DI 2")), 1):
        cols, cw, ch = 5, W + 16, H + 82
        rr = -(-len(parte) // cols)
        S = np.full((rr * ch + 60, cols * cw + 16, 3), (16, 26, 46), np.uint8)
        AF.draw(S, 16, 14, "IL VECCHIO ITALIANO - STORYBOARD " + tit, "cream", 1)
        for i, idd in enumerate(parte):
            a, b, t, cam, voce, nota = R[idd]
            x, y = 16 + (i % cols) * cw, 50 + (i // cols) * ch
            im = np.asarray(Image.open(os.path.join(OUT, idd + ".png")).convert("RGB"))[1::3, 1::3]
            S[y:y + H, x:x + W] = im
            yy = y + H + 6
            for tx, col, nr in ((f"{idd}  {a:g}-{b:g} s  {t}", (244, 170, 60), 1), (cam, (160, 180, 200), 1),
                                (voce, (236, 244, 248), 2), (nota, (160, 180, 200), 1)):
                for r in righe(tx.replace(".", ".") if tx else "", W - 6, nr):
                    HV.text(S, r, x, yy, col, shadow=False)
                    yy += 14
        p = os.path.join(T.OUT, f"storyboard_{n}.png")
        Image.fromarray(S).resize((S.shape[1] * 2, S.shape[0] * 2), Image.NEAREST).save(p)
        print(p, S.shape)


if __name__ == "__main__":
    q = sys.argv[1:] or ["salotto", "bar", "armadio", "cantiere", "foglio"]
    for n in q:
        {"salotto": salotto, "bar": bar, "armadio": armadio, "cantiere": cantiere, "foglio": fogli}[n]()

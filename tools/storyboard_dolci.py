"""STORYBOARD del video "La guerra di Natale: pandoro vs panettone" (60 s, verticale, italiano). Stato: IN REVISIONE.

Un riquadro per momento chiave (22), fatti col motore vero: cucina approvata (interni.js) con la tavola di Natale
(world/places/cucina_natale.js), modulo How It Works (world/places/howitworks_dolci.js), finitura V3, Alex 2.5D
(characters/alex.py: piedi in metri, prospettiva, ombra, profondità), NPC, grafica V3 (didascalia, titoli ARCADE,
etichette, sottotitoli, firma). Sotto ogni riquadro: tempo, scena, camera, azione, voce, suono.
Lo storyboard generico (tools/storyboard.py) non sa mettere Alex, NPC e due ambienti nello stesso video: per questo
c'è questo file dedicato.

Uso: python3 -m tools.storyboard_dolci -> output/pandoro_panettone_storyboard_v3.png
"""
from __future__ import annotations

import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from characters import alex as A
from characters import alex_anim as AA
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters import npc as N
from characters import npc_base as NB
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.gfx import hud_v2 as HV
from engine.web3d import frames
from engine.world_video import finish_frame, sky_backdrop, world_spec

W, H = 360, 640
PAL = B.palette("notte", eyes="verde")
ALTEZZA_M, PX_K1 = 2.0, 160
NPC_M = 1.45 / 68.5
KM = 6                                          # modulo: dolci "monumento" 6 volte più grandi (Alex resta 2 m)
OUT = Path("output")


# ------------------------------------------------------------------ mondo 3D
def vspec(place, w3d, sky="notte"):
    return {"name": "pandoro_panettone", "style": "v3", "sky": sky, "bpm": 120, "palette": "frame",
            "world3d": dict({"place": place, "loop_period": 8}, **w3d), "scenes": [{"name": "a", "duration": 60}]}


def render3d(place, w3d, t=0.5, fg_hide=None):
    """Fotogramma finito 360x640 (+ maschera di cosa sta davanti ad Alex: differenza con la versione senza primo piano)."""
    v = vspec(place, w3d)
    ws = world_spec(v)
    raw = next(frames(ws, [(t, t)]))
    fr = finish_frame(raw, v, sky_backdrop(v), t)
    fg = None
    if fg_hide is not None:
        raw2 = next(frames(world_spec(vspec(place, dict(w3d, **fg_hide))), [(t, t)]))
        d = np.abs(raw.astype(int) - raw2.astype(int)).sum(-1) > 24
        fg = np.asarray(Image.fromarray(d.astype(np.uint8) * 255).resize((W, H), Image.NEAREST)) > 127
    return fr, fg


def proietta(cam, p):
    e = np.array(cam["eye"], float)
    fw = np.array(cam["target"], float) - e
    fw /= np.linalg.norm(fw)
    rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt)
    up = np.cross(rt, fw)
    foc = (H / 2) / math.tan(math.atan(12 / cam.get("mm", 35)))
    d = np.asarray(p, float) - e
    zc = d @ fw
    return W / 2 + foc * (d @ rt) / zc, H / 2 - foc * (d @ up) / zc, foc / zc


# ------------------------------------------------------------------ personaggi
def ombra(fr, x, y, rx, ry, a=0.6):
    yy, xx = np.ogrid[:H, :W]
    m = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 <= 1
    fr[m] = (fr[m].astype(np.float32) * a).astype(np.uint8)


def alex(fr, cam, piedi, vista="davanti", specchio=False, expr="sicuro", braccia=None, talk=0, luce="giorno", fg=None, f=0, fgsrc=None):
    sx, sy, pxm = proietta(cam, piedi)
    k = ALTEZZA_M * pxm / PX_K1
    x, g = int(round(sx)), int(round(sy))
    base = fr.copy()
    ombra(fr, x, g + 1, 30 * k, 4.5 * k)
    F = B.Fig(W, H, PAL)
    F.rgb[:] = fr
    op = {"talk": talk}
    if braccia:
        if vista == "davanti":
            a, b = M.POSES[braccia]
            op.update({"braccio sinistro": a, "braccio destro": b})
        else:
            a, b = M.POSES_34[braccia]
            op.update({"braccio vicino": a, "braccio lontano": b})
    e = (A.EXPR_ALEX.get(expr) or B.EXPR[expr]) if isinstance(expr, str) else expr
    A.draw(F, x, g, k, vista, posa=AA.posa(vista, f, k), expr=e, opzioni=op, specchio=specchio)
    out = LU.grade(F.rgb, F.alpha, luce)
    if fg is not None:                                         # profondità: ciò che è più vicino passa davanti
        out[fg] = (base if fgsrc is None else fgsrc)[fg]
    return out, (x, g, k)


def npc(fr, cam, nome, piedi, f=0):
    sx, sy, pxm = proietta(cam, piedi)
    k = NPC_M * pxm
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    N.draw(F, nome, int(round(sx)), int(round(sy)), k, "davanti", 0.0, 0, round(N.fluttua(f, nome) * k / 2.0) / k)
    return F.rgb.copy()


# ------------------------------------------------------------------ grafica V3
def grafica(fr, sub=None, cap=None, title=None, small=None, labels=(), firma=True):
    img = fr.copy()
    if cap:
        sc = {"caption": cap, "events": []}
        HV.OverlayV2({"bpm": 120}, [(0, 99, None, sc)], 30).draw(img, 9.0, {})
    if title:
        AF.draw(img, W // 2, 104, title, "gold", 1, "center")
    if small:
        AF.draw(img, W // 2, 126, small, "cream", 1, "center")
    for text, (ax, ay), (lx, ly) in labels:
        lx = int(np.clip(lx, 6, W - HV.measure(text) - 6)); ly = int(np.clip(ly, 110, int(H * 0.78)))
        HV.text(img, text, lx, ly)
        img[ly + 9, lx:lx + HV.measure(text)] = HV.LINE
        w = HV.measure(text)
        tx, ty = (lx + w // 2, ly + 10) if ay > ly else (lx + w // 2, ly - 1)
        HV.line(img, (tx, ty), (ax, ay))
        img[int(ay) - 1:int(ay) + 2, int(ax) - 1:int(ax) + 2] = HV.TXT
    if sub:
        w = HV.measure(sub)
        y0 = int(H * 0.86)
        HV.box(img, (W - w) // 2 - 8, y0 - 4, (W + w) // 2 + 8, y0 + 13)
        HV.text(img, sub, (W - w) // 2, y0)
    elif sub is None:                                          # riquadro vuoto (inizio e fine del loop)
        pass
    if firma:
        HV.text(img, "@8bititaly", 12, H - 18)
    return img


# ------------------------------------------------------------------ inquadrature
C1 = {"eye": [-0.88, 1.25, 1.3], "target": [-0.95, 1.0, -1.6], "mm": 24}       # cucina: fotogramma 0 e 59,97
C1b = {"eye": [-0.9, 1.2, 0.7], "target": [-0.95, 1.0, -1.6], "mm": 24}       # push-in
C2 = {"eye": [1.2, 1.4, 1.6], "target": [-1.1, 1.05, -2.3], "mm": 22}        # 3/4 da destra
C2b = {"eye": [-1.0, 1.05, -0.35], "target": [-1.23, 0.88, -1.15], "mm": 24}     # push-in sul pandoro
C14 = {"eye": [-0.95, 1.06, -0.5], "target": [-0.95, 0.8, -1.08], "mm": 32}    # dall'alto sul piatto (non sotto la lampada)
C14b = {"eye": [-0.5, 1.35, 1.2], "target": [-0.95, 1.1, -1.8], "mm": 22}       # tilt su Alex
C15 = {"eye": [-0.9, 1.35, 0.9], "target": [-0.95, 1.15, -1.6], "mm": 24}         # più stretta
ALEX_TAVOLA = (-0.95, 0.0, -2.0)
HIDE = {"hideFg": True}


def mod(eye, target, mm=30):
    return {"eye": [c * 1.0 for c in eye], "target": target, "mm": mm}


M4 = mod([2.2, 3.2, 6.6], [0.1, 0.85, 0])            # orbit 3/4 dall'alto (pandoro)
M5 = mod([0.9, 2.6, 6.8], [0.1, 0.8, 0])             # camera ferma per la pausa
M6 = mod([3.6, 1.6, 4.8], [0.9, 0.7, 0], 30)         # close-up laterale sulla fetta
M7 = mod([0.4, 4.6, 4.4], [0.1, 0.7, 0], 30)         # tilt dall'alto: zucchero
M9 = mod([-2.6, 1.3, 6.4], [-0.1, 0.9, 0])           # orbit opposto, più basso, cupola in controluce
M11 = mod([0.2, 1.9, 5.8], [-0.15, 0.65, 0.3], 30)     # macro sullo spicchio
M12 = mod([0.0, 2.8, 10.5], [0.0, 0.9, 0], 30)        # pull-back: due piedistalli


def P(t, scena, desc, voce, suono, build):
    return dict(t=t, scena=scena, desc=desc, voce=voce, suono=suono, build=build)


def b_cucina(cam, table="dolci", vista="davanti", specchio=False, expr="sicuro", braccia=None, talk=0, alex_on=True,
             piedi=ALEX_TAVOLA, npcs=(), **g):
    def f():
        fr, fg = render3d("cucina_natale", {"shots": [cam], "table": table}, fg_hide=HIDE)
        pure = fr.copy()                                       # per la profondità: tavola e dolci davanti a NPC e Alex
        for nome, p in npcs:
            fr = npc(fr, cam, nome, p)
        if not alex_on and fg is not None:
            fr[fg] = pure[fg]
        if alex_on:
            fr, _ = alex(fr, cam, piedi, vista, specchio, expr, braccia, talk, "giorno", fg, fgsrc=pure)
        return grafica(fr, **g)
    return f


def b_mod(cam, items, alex_at=None, vista="34", specchio=False, expr="sicuro", braccia=None, talk=0, labels3d=(),
          extra=None, behind=False, **g):
    def f():
        w3d = {"cam": cam, "items": items, "k": KM, **(extra or {})}
        fr, fg = render3d("howitworks_dolci", w3d, fg_hide={"items": []} if behind else None)
        if alex_at:
            fr, _ = alex(fr, cam, alex_at, vista, specchio, expr, braccia, talk, "notte", fg)
        labs = []
        for text, p3, off in labels3d:
            ax, ay, _ = proietta(cam, p3)
            labs.append((text, (int(ax), int(ay)), (int(ax + off[0]), int(ay + off[1]))))
        return grafica(fr, labels=labs, **g)
    return f


def icona(what):
    """Il dolce piccolo (icona del grafico), dal modulo con fondo blu notte."""
    cam = {"eye": [0, 0.9, 4.2], "target": [0, 0.11, 0], "mm": 40}
    fr, m = render3d("howitworks_dolci", {"cam": cam, "items": [{"what": what}], "pedestal": False}, fg_hide={"items": []})
    ys, xs = np.nonzero(m)
    return fr[ys.min():ys.max() + 1, xs.min():xs.max() + 1], m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def b_grafico(push=False, expr="sicuro", braccia="indica avanti", talk=1, sub=None):
    def f():
        cam = mod([0, 1.4, 7.0], [0, 1.2, 0], 30)
        fr, _ = render3d("howitworks_dolci", {"cam": cam, "items": [], "k": KM})
        fr = fr.copy()
        base_y, top = 440, 190
        bars = [("pandoro", 20, 120, (244, 198, 60)),
                ("panettone", 16, 240, (168, 98, 42))]
        for nome, v, cx, colr in bars:
            h = int((v / 20) * (base_y - top - 40))
            if push and nome == "panettone":
                pass
            x0, x1 = cx - 36, cx + 36
            y0 = base_y - h
            ramp = np.array([[c * s for c in colr] for s in (0.55, 0.8, 1.0, 1.15)]).clip(0, 255).astype(np.uint8)
            fr[y0:base_y, x0:x1] = ramp[2]
            fr[y0:base_y, x0:x0 + 8] = ramp[3]                            # luce da sinistra
            fr[y0:base_y, x1 - 10:x1] = ramp[1]
            yy, xx = np.mgrid[y0:base_y, x0:x1]                           # dithering Bayer tra le bande
            bay = np.array([0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]).reshape(4, 4)
            band = (xx >= x1 - 14) & (xx < x1 - 10) & (bay[yy % 4, xx % 4] < 8)
            fr[y0:base_y, x0:x1][band] = ramp[1]
            fr[y0:y0 + 2, x0:x1] = (39, 29, 25); fr[y0:base_y, x0:x0 + 2] = (39, 29, 25); fr[y0:base_y, x1 - 2:x1] = (39, 29, 25)
            ic, im = ICONE[nome]
            iy, ix = y0 - ic.shape[0] - 6, cx - ic.shape[1] // 2
            fr[iy:iy + ic.shape[0], ix:ix + ic.shape[1]][im] = ic[im]
            AF.draw(fr, cx, base_y + 8, f"{v}%", "gold" if nome == "pandoro" else "cream", 1, "center")
        fr[base_y:base_y + 2, 60:300] = (110, 200, 224)
        fr, _ = alex(fr, cam, (1.1, 0, 1.4), "34", True, expr, braccia, talk, "notte")
        img = grafica(fr, title="BURRO", sub=sub)
        HV.text(img, "UVETTA + CANDITI:  *0%*  contro  *20%*", 76, 482)
        return img
    return f


ICONE = {}

PANNELLI = [
    P(0.0, "1 HOOK", "FOTOGRAMMA 0 (= ultimo): cucina la sera, luce calda della lampada. Pandoro a sx, panettone a dx. "
      "Alex frontale dietro la tavola. Sottotitolo vuoto (parte dal fotogramma 3).", "-", "musica già in corso (2 battute), tic-tac",
      b_cucina(C1, sub="", cap=None)),
    P(2.5, "1 HOOK", "Lento push-in (tensione). Alex indica il pandoro, poi il panettone, pausa, guarda in camera. "
      "Didascalia che si scrive lettera per lettera.", "Pandoro o panettone? Rispondi bene... che a Natale ci si gioca la famiglia.",
      "tic-tac dell'orologio",
      b_cucina(C1b, braccia="indica", talk=1, expr="capisci", sub="Pandoro o panettone? Rispondi bene...",
               cap="CUCINA ITALIANA: 24 DICEMBRE")),
    P(5.0, "2 TENSIONE", "3/4 da destra, lento pan da sx a dx: Alex da solo (niente NPC, scelta di Giulio), si sistema il "
      "foulard. Dietro l'albero acceso e i pacchi.", "Nel quartiere risolvo tutto io. Questa guerra no.",
      "due bip chiptune opposti, uno per lato",
      b_cucina(C2, vista="34", specchio=True, expr="odio amo", talk=1,
               sub="Nel quartiere risolvo tutto io. Questa guerra *no*.")),
    P(7.0, "2 -> 3", "Push-in sul pandoro della tavola: diventa il modulo (match cut sulla forma).",
      "Allora... guardiamoli dentro.", "whoosh in arrivo",
      b_cucina(C2b, alex_on=False, sub="Allora... guardiamoli *dentro*.")),
    P(9.0, "3 INGRESSO MODULO", "La cucina si dissolve nel fondale blu notte (scena isolata, nessuna scritta): piedistallo rotante, "
      "luce dall'alto-sx. Il pandoro si ritrova sul piedistallo (dolly avanti). Alex fuori scena.", "(nessuna voce)", "whoosh + arpeggio",
      b_mod(M5, [{"what": "pandoro", "rot": 10}], sub="")),
    P(11.5, "4 PANDORO SOLIDO", "Orbit lento 3/4 dall'alto, il pandoro gira 360 gradi. Alex entra in primo piano a dx e indica.",
      "Il pandoro. Verona, stella a otto punte.", "carillon",
      b_mod(M4, [{"what": "pandoro", "rot": 25}], alex_at=(1.75, 0, 0.9), vista="34", specchio=True, braccia="indica avanti", talk=2,
            title="PANDORO", small="VERONA", sub="Il *pandoro*. Verona, stella a otto punte.")),
    P(15.0, "5 TRASPARENTE + ETICHETTE", "Dissolvenza solido -> trasparente (13-14,5), poi PAUSA FERMA 1,5 s (14,5-16): "
      "camera ferma, etichette apparse una per battito. Alex fermo ma vivo, zampa sul fianco.",
      "Per legge: almeno il venti per cento di burro.", "pop a ogni etichetta, sul battito",
      b_mod(M5, [{"what": "pandoro", "clear": 1, "rot": 10}], alex_at=(1.55, 0, 1.0), braccia="zampa sul fianco", specchio=True,
            title="PANDORO", sub="Per legge: almeno il *venti per cento* di burro.",
            labels3d=(("BURRO: ALMENO 20%", (0.2, 0.75, 0.3), (-130, -60)), ("TUORLO: ALMENO 4%", (-0.25, 0.45, 0.3), (-110, -10)),
                      ("VANIGLIA", (0.0, 1.25, 0.1), (-110, -30)), ("NIENTE UVETTA, NIENTE CANDITI", (-0.1, 0.2, 0.4), (-90, 60))))),
    P(17.5, "6 FUNZIONAMENTO", "Close-up laterale: dal pandoro trasparente esce di lato la fetta a stella: interno giallo "
      "uniforme, alveoli fini. Alex si sporge a guardare.", "Dentro? Niente sorprese. Solo oro.", "suono di taglio, fetta che scivola",
      b_mod(M6, [{"what": "pandoro", "clear": 1, "open": 1, "x": -0.06}], alex_at=(2.2, 0, 0.6), vista="34", specchio=True,
            expr="sorpreso", sub="Dentro? Niente sorprese. Solo *oro*.",
            labels3d=(("MOLLICA DORATA, TUTTA UGUALE", (0.55, 0.62, 0.0), (-120, -90)),))),
    P(20.5, "7 ZUCCHERO A VELO", "Tilt dall'alto: il pandoro di nuovo solido, lo zucchero a velo cade come neve (granelli di "
      "1 px, posizioni fisse). Alex mima lo shaker, sornione.", "Lo zucchero a velo? Lo shakeri nella busta. Sport nazionale.",
      "shaker ritmico sul battito",
      b_mod(M7, [{"what": "pandoro", "sugar": 1}], alex_at=(1.5, 0, 0.9), vista="34", specchio=True, braccia="pugni", expr="capisci",
            talk=1, extra={"sugarFall": 1}, title="PANDORO", sub="Lo shakeri nella busta. *Sport nazionale*.")),
    P(23.0, "8 CAMBIO DOLCE", "Camera fissa, il piedistallo accelera: rotazione veloce + dissolvenza pandoro -> panettone. "
      "Titolo PANDORO che si dissolve in PANETTONE. Alex esce a dx.", "(nessuna voce)", "whoosh rotante",
      b_mod(M5, [{"what": "panettone", "clear": 0.5, "rot": 40}], title="PANETTONE", sub="E adesso... l'altro.")),
    P(25.5, "9 PANETTONE SOLIDO", "Orbit nel verso opposto, più basso, cupola in controluce. Alex entra a sx: braccia aperte, ta-da.",
      "Il panettone. Milano, cupola alta.", "carillon variato",
      b_mod(M9, [{"what": "panettone", "rot": -20}], alex_at=(-1.7, 0, 1.0), vista="34", specchio=False, braccia="ta-da", talk=2,
            expr="sorriso vero", title="PANETTONE", small="MILANO", sub="Il *panettone*. Milano, cupola alta.")),
    P(29.0, "10 TRASPARENTE + ETICHETTE", "Dissolvenza 27-28,5, PAUSA FERMA 28,5-30. Dentro si vedono uvetta (scuri) e "
      "canditi (arancio e verdi). Alex fermo ma vivo.", "Per legge, almeno il venti per cento tra uvetta e canditi.",
      "pop sulle etichette",
      b_mod(M5, [{"what": "panettone", "clear": 1}], alex_at=(-1.45, 0, 1.0), vista="34", braccia="zampa sul fianco",
            title="PANETTONE", sub="Almeno il *venti per cento* tra uvetta e canditi.",
            labels3d=(("BURRO: ALMENO 16%", (0.3, 0.8, 0.3), (10, -80)), ("TUORLO: ALMENO 4%", (0.4, 0.4, 0.3), (20, -20)),
                      ("UVETTA + CANDITI: ALMENO 20%", (0.0, 0.6, 0.45), (-20, 70))))),
    P(31.5, "11 FUNZIONAMENTO", "Macro: uno spicchio verticale esce dal panettone: uvetta a grappoli e cubetti di arancia e cedro. "
      "Alex sorpreso (\"ma che fai\").", "E se mancano... va scritto sul nome. Come una confessione.", "taglio + bling sui canditi",
      b_mod(M11, [{"what": "panettone", "open": 1, "x": -0.03}], alex_at=(-1.05, 0, 1.3), vista="34", expr="ma che fai", talk=1,
            sub="Va scritto sul nome. Come una *confessione*.",
            labels3d=(("UVETTA", (0.5, 0.55, 0.68), (30, -80)), ("CANDITI", (0.3, 0.35, 0.68), (40, 60))))),
    P(34.5, "12 VERSO IL CONFRONTO", "Pull-back: il piedistallo si sdoppia, i due dolci affiancati. Alex al centro, dietro, "
      "si sistema il foulard.", "(respiro, pausa)", "rullo di tamburo chiptune",
      b_mod(M12, [{"what": "pandoro", "x": -0.32}, {"what": "panettone", "x": 0.32}], alex_at=(0.0, 0, -1.6), vista="davanti",
            behind=True, sub="E ora il confronto.")),
    P(38.0, "13 PAYOFF", "Infografica V3 sul fondale: i dolci diventano icone, le barre del burro salgono sul battito. "
      "Alex accanto alle barre indica la più alta.", "Quindi il pandoro, quello semplice... ha più burro. Venti contro sedici.",
      "fanfara breve al picco della barra",
      b_grafico(sub="Il pandoro, quello *semplice*... ha più burro.")),
    P(42.5, "13 PAYOFF", "Push-in sulla barra del pandoro; Alex pausa e guarda in camera prima della battuta.",
      "Il panettone? Ha più carattere.", "-",
      b_grafico(push=True, expr="capisci", braccia="zampa sul fianco", talk=1, sub="Il panettone? Ha più *carattere*.")),
    P(45.0, "14 BATTUTA", "Le barre si sciolgono in tovaglia: ritorno in cucina. Inquadratura dall'alto in 3/4 sul piatto 3D (luce come la scena dopo): fetta di panettone, "
      "canditi spinti sul bordo in un mucchietto.", "E tu che sposti i canditi sul bordo del piatto...", "-",
      b_cucina(C14, table="piatto", alex_on=False, sub="E tu che sposti i canditi sul bordo...")),
    P(48.5, "14 BATTUTA", "Tilt su Alex: 3/4, sopracciglio alzato, indica la camera.", "...ti vedo.", "effetto \"scoperto!\"",
      b_cucina(C14b, table="piatto", vista="34", specchio=True, expr="capisci", braccia="indica avanti", talk=1,
               sub="...*ti vedo*.")),
    P(52.0, "15 OPEN LOOP", "Come la scena 1 ma più stretta, push-in lento. Alex: sorriso vero.",
      "Io? Tutti e due. Una fetta per tradizione... e una per la pace in famiglia. La colomba? Ne parliamo a Pasqua.",
      "musica che scende",
      b_cucina(C15, expr="sorriso vero", braccia="mani sui fianchi", talk=2, sub="La colomba? Ne parliamo a *Pasqua*.")),
    P(54.6, "15 CHIUSURA", "Pausa, voce bassa, occhiolino.", "Capisci?", "campanellino sull'occhiolino",
      b_cucina(C15, expr="occhiolino", sub="Capisci?")),
    P(55.6, "15 BUON NATALE", "Alex saluta con la zampa, sorriso vero (richiesta di Giulio: chiude con Buon Natale).",
      "Buon Natale!", "ultimo campanellino, la musica scende",
      b_cucina(C15, expr="sorriso vero", braccia="saluto", talk=2, sub="Buon *Natale*!")),
    P(58.0, "16 RITORNO AL LOOP", "Pull-back fino all'inquadratura esatta del fotogramma 0; Alex torna in posa frontale; "
      "stessa luce.", "(nessuna voce)", "la musica arriva al punto da cui riparte",
      b_cucina(C1, sub="Pandoro o panettone? Scrivilo nei *commenti*.")),
    P(59.97, "16 ULTIMO FOTOGRAMMA", "Fotogramma 1799 = fotogramma 0 (sottotitolo sparito a 59,5): il video ricomincia "
      "senza stacco. QA: differenza media <= 3.", "-", "accordo da cui parte la battuta 1",
      b_cucina(C1, sub="")),
]


def fonts():
    try:
        return (ImageFont.truetype("DejaVuSans-Bold.ttf", 34), ImageFont.truetype("DejaVuSans-Bold.ttf", 19),
                ImageFont.truetype("DejaVuSans.ttf", 16), ImageFont.truetype("DejaVuSans-Oblique.ttf", 16))
    except OSError:
        f = ImageFont.load_default()
        return f, f, f, f


def wrap(d, s, font, w):
    out, line = [], ""
    for wd in s.split():
        if d.textlength((line + " " + wd).strip(), font=font) > w:
            out.append(line); line = wd
        else:
            line = (line + " " + wd).strip()
    return out + [line] if line else out


def main(out=OUT / "pandoro_panettone_storyboard_v3.png"):
    for what in ("pandoro", "panettone"):
        ICONE[what] = icona(what)
    with ThreadPoolExecutor(4) as ex:
        imgs = list(ex.map(lambda p: p["build"](), PANNELLI))
    fb, fm, fs, fi = fonts()
    cols, g, TH = 6, 14, 250
    rows = (len(PANNELLI) + cols - 1) // cols
    sheet = Image.new("RGB", (g + cols * (W + g), 120 + rows * (H + TH + g)), (14, 18, 28))
    d = ImageDraw.Draw(sheet)
    d.text((g, 14), "STORYBOARD - La guerra di Natale: pandoro vs panettone  (60 s, 9:16, italiano, stile V3)",
           font=fb, fill=(244, 170, 60))
    d.text((g, 62), "IN REVISIONE (v2, note di Giulio del 10/12). 23 momenti chiave su 16 scene (somma 60,0 s). Fotogrammi veri del motore: cucina approvata "
                    "+ addobbi di Natale + modulo isolato nuovo (PROVA), solo Alex (niente NPC, scelta di Giulio), Alex 2.5D, grafica V3.", font=fs, fill=(236, 244, 248))
    d.text((g, 86), "Pose e gesti di Alex indicativi (nel video sono animati sui battiti). Voce: campione di prova. "
                    "Musica: chiptune natalizia.", font=fs, fill=(200, 210, 220))
    for i, (p, im) in enumerate(zip(PANNELLI, imgs)):
        r, c = divmod(i, cols)
        x0, y0 = g + c * (W + g), 120 + r * (H + TH + g)
        sheet.paste(Image.fromarray(im), (x0, y0))
        m, s = divmod(p["t"], 60)
        d.text((x0, y0 + H + 6), f"{i + 1:02d}  {int(m)}:{s:05.2f}  SCENA {p['scena']}", font=fm, fill=(110, 200, 224))
        yy = y0 + H + 32
        for ln in wrap(d, p["desc"], fs, W)[:6]:
            d.text((x0, yy), ln, font=fs, fill=(220, 226, 232)); yy += 19
        for ln in wrap(d, "VOCE: " + p["voce"], fi, W)[:3]:
            d.text((x0, yy), ln, font=fi, fill=(244, 170, 60)); yy += 19
        for ln in wrap(d, "SUONO: " + p["suono"], fs, W)[:2]:
            d.text((x0, yy), ln, font=fs, fill=(150, 170, 190)); yy += 19
    sheet.save(out)
    # controllo del loop sul primo e sull'ultimo riquadro (stessa inquadratura, stessa posa)
    diff = np.abs(imgs[0].astype(int) - imgs[-1].astype(int)).mean()
    print("scritto", out, f"- differenza media fotogramma 0 / ultimo: {diff:.2f}")
    return out


def prova(idx, out="output/tmp/sb_prova.png"):
    """Solo alcuni riquadri, affiancati (per le prove): python3 -m tools.storyboard_dolci 0,4,14"""
    for what in ("pandoro", "panettone"):
        ICONE[what] = icona(what)
    with ThreadPoolExecutor(4) as ex:
        imgs = list(ex.map(lambda i: PANNELLI[i]["build"](), idx))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.concatenate(imgs, 1)).save(out)
    print("scritto", out)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        prova([int(x) for x in sys.argv[1].split(",")])
    else:
        main()

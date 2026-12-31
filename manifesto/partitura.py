"""La colonna sonora senza scrivere codice. Se un film non ha il suo <film>_musica.py, si legge la voce "suono" della regia:
  "suono": {"tono": "A", "tema": "casa",
    "musica":   [{"umore": "furbo", "da": 0, "a": "04>", "esce": "taglio"}, {"umore": "tenerezza", "da": "05", "volume": -2}],
    "colpi":    [["04>+0.1", "sbadabum"]],                 punteggiatura musicale (effetti.COLPI)
    "effetti":  [["02:door", "porta_apre", -3], ["03", "passo", 0, {"suolo": "legno"}]],      quando, che cosa, dB in piu' o in meno, opzioni ("pan" sposta a sinistra -1 o a destra 1)
    "ambiente": [["mare", 0, 12, -3]],                       se manca, ogni luogo mette il suo da solo; false = niente
    "passi": true,                                          i passi di chi cammina ("va" nelle scene) si sentono da soli
    "zitto": [["06>", "07"]], "forte": [["04>", 9.5]],       musica spenta (il silenzio prima di una battuta) o piu' presente
    "voci": {"03": "telefono"}}                             telefono | lontano | eco | vicino; la stanza la mette il luogo
I tempi sono secondi del film o agganci alla voce ("04>", "02:door+0.1"). La musica parte sempre sul battito (0,5 s). Gerarchia fissa: voce, poi musica, poi effetti: il banco la garantisce e la stampa.
"entra": subito | sfuma | piano. "esce": coda | taglio | sfuma | sospesa | giro (continua nel pezzo dopo, o ricomincia col film)."""
from __future__ import annotations
import numpy as np
from . import effetti as F, suono as S, umori as U
from .regista import risolvi, secondo
SR = S.SR
STANZA = dict(senato=.30, teatro=.24, foro=.10, salotto=.10, cucina=.12, bar=.12, bottega=.14, ufficio=.12, soggiorno=.10, treno=.10, auto=.08, nero=.05, louvre=.20, scala=.24, tribunale=.20, mansarda=.08) | F.rumori.STANZA      # quanto rimbomba la voce in ogni luogo


class Pista:
    """Un nastro lungo quanto il film. Col loop le code rientrano all'inizio."""
    def __init__(s, d, giro): s.n, s.giro = int(round(d * SR)), giro; s.b = np.zeros((s.n, 2))
    def metti(s, x, t, g=1., pan=0.):
        if x.ndim == 1: a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.414
        i = int(round(t * SR))
        if i < 0: x, i = x[-i:], 0
        while len(x) and i < s.n: m = min(len(x), s.n - i); s.b[i:i + m] += x[:m] * g; x, i = (x[m:] if s.giro else x[:0]), 0


def forte(x):
    """Il volume percepito di un suono corto: i 50 ms piu' forti."""
    y = S.filtra(x if x.ndim == 1 else x.mean(1), 180, 9000, 1); w = int(.05 * SR); return 10 * np.log10(np.convolve(y ** 2, np.ones(w) / w, "same").max() * 2 + 1e-12)


def scena_a(f, t): return next((s for s in f["scene"] if s["da"] <= t < s["a"]), f["scene"][-1])


def banco(f, film):
    D, V, z, giro = f["durata"], f.get("_voce") or {}, f.get("suono") or {}, bool(f.get("loop")); T = lambda x, no=None: no if x is None else secondo(x, V, 0.); P = {k: Pista(D, giro) for k in ("letto", "tema", "colpi", "effetti", "ambiente")}
    luoghi = {s["n"]: (risolvi(f, s) if f["scene_js"] == "regista" else {}) for s in f["scene"]}
    # voce
    if V and not V.get("finta"):
        presa = {}
        for n, b in V["battute"].items():
            come = (z.get("voci") or {}).get(n, ""); st = STANZA.get(luoghi[scena_a(f, b["da"])["n"]].get("luogo"), .03); presa[n] = (st + .25 * (come == "lontano"), .35 * (come == "eco"), come in ("telefono", "lontano"), 0., -5. * (come == "lontano"), float(come == "vicino"))
        asc, stz, tratti = S.recitata(f, V.get("film", film), presa); voce = asc + stz; a = S.dentro(D, tratti, .001, .001) > .5; lv = S.rms(asc, a)
    else: voce = np.zeros((int(round(D * SR)), 2)); tratti = [(b["da"], b["a"]) for b in V.get("battute", {}).values()]; a = S.dentro(D, tratti, .001, .001) > .5 if tratti else np.ones(len(voce), bool); lv = -18.
    # musica
    M = z.get("musica", [dict(umore="racconto")]) or []
    for i, m in enumerate(M):
        lib = m.get("libero"); q = lambda x: x if lib else round(x * 2) / 2; da = q(T(m.get("da"), 0. if i == 0 else T(M[i - 1].get("a"), 0.))); fine = q(T(m.get("a"), D if i == len(M) - 1 else T(M[i + 1].get("da"), D))); fine = min(fine, D)
        if fine - da < .5: raise ValueError(f"musica {i + 1} ({m['umore']}): dura meno di mezzo secondo")
        l, c = U.suona(m["umore"], fine - da, m.get("tema", z.get("tema", "casa")), m.get("tono", z.get("tono", "A")), 10 ** (m.get("volume", 0) / 20), 11 * i, m.get("entra", "subito"), m.get("esce", ("giro" if giro and fine >= D else "coda") if i == len(M) - 1 else "coda" if M[i + 1].get("da") is None or T(M[i + 1]["da"]) > fine + 1 else "giro"))
        if not giro and fine >= D: k = int((D - da) * SR); l, c = l[:k], c[:k]
        P["letto"].metti(l, da, .8); P["tema"].metti(c, da)
    # colpi ed effetti, tutti portati allo stesso volume e poi corretti a mano
    for dove, elenco, libro, base in (("colpi", z.get("colpi", []), F.COLPI | F.EFFETTI, -14.), ("effetti", z.get("effetti", []), F.EFFETTI | F.COLPI, -14.)):
        for r in elenco:
            t, nome, db, o = r[0], r[1], r[2] if len(r) > 2 else 0., dict(r[3]) if len(r) > 3 else {}; pan = o.pop("pan", 0.)
            if nome not in libro: raise ValueError(f'suono "{nome}": non esiste. Ci sono: {", ".join(sorted(libro))}')
            x = libro[nome][0](**o); P[dove].metti(x, T(t), 10 ** ((base - forte(x) + db) / 20) * libro[nome][1], pan)
    # passi e ambienti, dai luoghi
    for s in f["scene"]:
        q = luoghi[s["n"]]; lu = q.get("luogo"); t0 = s["da"] - s.get("t0", 0)
        if lu and z.get("passi", True):
            for v in (q.get("va") or {}).values():
                for w in v:
                    if len(w) > 3 and w[3].get("taglio"): continue      # spostato di nascosto sullo stacco: non cammina nessuno
                    p0, p1 = w[0], w[1] or w[0] + 1.2; r = (p1 - p0) / max(1, round((p1 - p0) / .46))
                    for k in range(max(1, round((p1 - p0) / .46))):
                        t = t0 + p0 + r * (k + .6)
                        if s["da"] <= t < s["a"]: x = F.passo(F.SUOLO.get(lu, "pietra"), k); P["effetti"].metti(x, t, 10 ** ((-19 - forte(x)) / 20))
        if lu and "ambiente" not in z:
            L = q.get("luce"); L = L[0][1] if isinstance(L, list) else L
            for n in F.ambiente_di(lu, L): _amb(P["ambiente"], n, s["da"], s["a"], 0., D, giro)
    for n, da, a_, *db in (z.get("ambiente") or []): _amb(P["ambiente"], n, T(da), T(a_), db[0] if db else 0., D, giro)
    # il banco
    parla = S.dentro(D, tratti, .09, .22); su = S.dentro(D, [(T(x), T(y)) for x, y in z.get("forte", [])], .05, .15) if z.get("forte") else 0 * parla; zitto = S.dentro(D, [(T(x), T(y)) for x, y in z.get("zitto", [])], .15, .03) if z.get("zitto") else 0 * parla
    G = lambda db, sotto: (10 ** ((lv + db + 3 * su - sotto * parla * (1 - .5 * su)) / 20))[:, None]; b = {k: p.b for k, p in P.items()}; aria = S.filtra(np.random.default_rng(9).normal(0, 1, voce.shape), 120, 1400, 1); aria *= 10 ** ((lv - 52 - S.rms(aria)) / 20)
    # letto e tema arrivano a -20 dB: +20 li porta a zero, poi 9 dB sotto la voce (17 quando si parla; il tema scende di piu' e risponde nelle pause)
    return dict(voce=voce, musica=(b["letto"] * G(11.5, 8.) + b["tema"] * G(11.5, 15.)) * (1 - zitto)[:, None] + b["colpi"] * G(9., 7.), effetti=b["effetti"] * G(6., 9.) + b["ambiente"] * G(-2., 4.) + aria), a, lv


def _amb(p, nome, da, a, db, D, giro):
    """L'ambiente dura quanto il luogo e s'incrocia per 0,3 s col successivo."""
    if nome not in F.AMBIENTI: raise ValueError(f'ambiente "{nome}": non esiste. Ci sono: {", ".join(F.AMBIENTI)}')
    f, g, _ = F.AMBIENTI[nome]; x = f(a - da + .3); x = x if x.ndim == 2 else np.stack([x, x], 1); n = int(.3 * SR); r = np.sin(np.linspace(0, np.pi / 2, n))[:, None]; x[:n] *= r; x[-n:] *= r[::-1]; p.metti(x * 10 ** ((-20 - S.rms(x) + db) / 20) * g ** .5, max(0., da - .15) if da > 0 else (D - .15 if giro else 0.))


def suona(f, film):
    P, a, lv = banco(f, film); q = {k: S.rms(v, a) for k, v in P.items()}; print("mentre si parla: " + ", ".join(f"{k} {v - lv:+.1f} dB" for k, v in q.items() if k != "voce" or v > -90)); return sum(P.values())

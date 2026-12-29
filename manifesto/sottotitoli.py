"""Sottotitoli recitati: ogni parola entra quando la voce la dice, in Sun, poi resta in Ivory. Chi urla scrive grande, chi sussurra piccolo, chi e' serio non si muove.
I tempi delle parole vengono da regie/<film>_voce.json (li prepara voce.py), la forma da regie/<film>_copione.json, campo "scritta":
  modo    normale | grida | sussurra | piatto | titolo | sparse
  pagine  [["RIGA UNO", "RIGA DUE"], ["PAGINA DOPO"]]: le parole seguono l'ordine in cui sono dette; *parola* resta Sun anche dopo
  h, y    altezza delle lettere (o una per riga) e punto in alto del blocco; se y manca il blocco sta in basso, dentro la zona sicura
  sparse  [[x, y, h], ...]: un posto per ogni parola (per i ciao ciao ciao)
  resta   secondi che la scritta resta dopo l'ultima parola
"stacco": .15 nella regia (i film nuovi ce l'hanno da soli): la scritta vecchia e' gia' sparita quando entra la nuova; con .115, il valore dei film chiusi, si potevano toccare per un fotogramma.
Di giorno: "testi": "manifesto_giorno" nella regia (ombra Navy al posto dell'alone acceso e nessuna fascia scura dietro)."""
from __future__ import annotations
import numpy as np
from . import colori, formato
from .testi import _strato, larghezza, DIM
from .font import misure
# zona sicura e margini di ogni formato: formato.py
MODI = {"normale": dict(h=30, glow=11, salto=(1.3, 1.16, 1.06, .97)), "grida": dict(h=40, glow=14, salto=(1.55, 1.3, 1.12, .95), trema=2), "sussurra": dict(h=22, glow=7, salto=(.8, .92)),
        "piatto": dict(h=28, glow=9, salto=()), "titolo": dict(h=44, glow=13, salto=(1.5, 1.26, 1.1, .95)), "sparse": dict(h=30, glow=11, salto=(1.6, 1.3, 1.1, .94))}


def _spazio(h): return max(2, misure(h)[1] // 2) + max(2, misure(h)[0])


def impagina(b):
    """Dalla battuta (testo, tempi, scritta) alla lista delle parole con posto e tempi: [{p, x, y, h, da, a, via, chiave}]. y = alto delle lettere."""
    s = b["scritta"]; modo = MODI[s.get("modo", "normale")]; F = formato.FORMATI[b.get("formato", "verticale")]; W = b["parole"]; out, k = [], 0; pagine = s.get("pagine") or [[b["testo"]]]
    if s.get("modo") == "sparse":
        for w, (x, y, h) in zip(W, s["sparse"]): out.append(dict(p=w["p"].strip(".…").upper(), x=x, y=y, h=h, da=w["da"], a=w["a"], via=b["a"] + s.get("resta", .3), chiave=False))
        return out
    for i, pag in enumerate(pagine):
        H = s.get("h", round(modo["h"] * F["lettere"])); H = H[i] if isinstance(H, list) and isinstance(H[0], list) else H; H = H if isinstance(H, list) else [H] * len(pag); righe = []      # una misura per tutti, una per riga, o una per riga di ogni pagina
        for r, h in zip(pag, H):
            ps = r.split(" ")
            while sum(larghezza(p.replace("*", ""), h) for p in ps) + _spazio(h) * (len(ps) - 1) > F["w"] - 2 * F["margine"] and h > 12: h -= 1
            righe.append((ps, h))
        alto = sum(h for _, h in righe) + 12 * (len(righe) - 1); y = s["y"] if "y" in s else F["basso"] - 8 - alto; n0 = k; pezzi = []
        for ps, h in righe:
            lar = [larghezza(p.replace("*", ""), h) for p in ps]; x = F["w"] // 2 - (sum(lar) + _spazio(h) * (len(ps) - 1)) // 2
            for p, l in zip(ps, lar):
                w = W[min(k, len(W) - 1)]; pezzi.append(dict(p=p.replace("*", ""), x=x + l // 2, y=y, h=h, da=w["da"], a=w["a"], chiave="*" in p)); x += l + _spazio(h); k += 1
            y += h + 12
        via = W[k]["da"] - b.get("stacco", .115) if k < len(W) else b["a"] + s.get("resta", .3)
        for q, dopo in zip(pezzi, pezzi[1:] + [None]): q["via"] = via; q["a"] = min(q["a"], dopo["da"] - .05) if dopo else q["a"]      # una parola accesa per volta
        for q in pezzi: q["largo"] = larghezza(q["p"], q["h"]) + (.6 * _spazio(q["h"]) if len([z for z in pezzi if z["y"] == q["y"]]) > 1 else 40)      # quanto puo' allargarsi quando entra, senza toccare le vicine
        out += pezzi
    return out


def da_sola(b, h=None, righe=2):
    """La scritta quando nel copione non c'e': pagine di una o due righe, tagliate dove si respira. Le parole tra *asterischi* nel testo restano in Sun; "!" in fondo = piu' grande."""
    T = [w for w in b.get("testo_segnato", b["testo"]).upper().split()]; grida = b["testo"].rstrip().endswith("!") and len(T) <= 5; F = formato.FORMATI[b.get("formato", "verticale")]; h = h or round((40 if grida else 30) * F["lettere"]); pag, ora = [], []; largo = F["w"] - 2 * F["margine"]
    entra = lambda ps: sum(larghezza(p.replace("*", ""), h) for p in ps) + _spazio(h) * (len(ps) - 1) <= largo
    def chiudi():
        if ora: pag.append([" ".join(r) for r in ora]); ora.clear()
    for i, w in enumerate(T):
        if not ora: ora.append([w])
        elif entra(ora[-1] + [w]): ora[-1].append(w)
        elif len(ora) < righe: ora.append([w])
        else: chiudi(); ora.append([w])
        n = sum(len(r) for r in ora)
        if w.strip("*").endswith((".", "!", "?", ":", ";")) or (w.strip("*").endswith(",") and n >= 3 and len(T) - i > 3): chiudi()
    chiudi()
    for p in pag:      # mai una parola piccola da sola in fondo alla riga
        if len(p) == 2 and " " in p[0] and len(p[1]) < 5 and entra((p[0].split()[-1] + " " + p[1]).split()): a = p[0].split(); p[0], p[1] = " ".join(a[:-1]), a[-1] + " " + p[1]
    return dict(modo="grida" if grida else "normale", pagine=pag, h=h)


def prepara(f):
    """Impagina tutte le battute una volta sola; se due si toccano, la prima lascia il posto alla seconda."""
    v = f.get("_voce");
    if not v: return []
    sole = f.get("scene_js") == "regista"      # nei film fatti col regista chi non ha la scritta la riceve da sola; "scritta": false = niente
    fo = f.get("formato", "verticale"); B = sorted((dict(b, n=n, formato=fo, stacco=f.get("stacco", .115), tavolozza=f.get("testi"), scritta=b.get("scritta") or da_sola(dict(b, formato=fo))) for n, b in v["battute"].items() if b.get("scritta") or (sole and b.get("scritta") is not False)), key=lambda b: b["da"]); P = [impagina(b) for b in B]
    for i in range(len(B) - 1):
        for q in P[i]: q["via"] = min(q["via"], P[i + 1][0]["da"] - B[i].get("stacco", .115))      # finisce di spegnersi prima che entri la parola nuova
    for b, ps in zip(B, P):      # "scritte_via" nella regia: {battuta: secondo} = la scritta esce prima di un cambio scena
        for q in ps: q["via"] = min(q["via"], f.get("scritte_via", {}).get(b["n"], 1e9))
    return [(b, ps) for b, ps in zip(B, P)]


def _tremolio(i, f): return ((i * 7 + f // 2 * 13) % 5 - 2, (i * 11 + f // 2 * 5) % 5 - 2)


def disegna(img, pronte, t, fps=30):
    """Disegna i sottotitoli al secondo t del film."""
    H, W = img.shape[:2]
    for b, ps in pronte:
        if not (ps[0]["da"] - .1 <= t < max(q["via"] for q in ps) + .1): continue
        s = b["scritta"]; modo = MODI[s.get("modo", "normale")]; gruppi = {}
        for i, q in enumerate(ps):
            f = round((t - q["da"] + .05) * fps)                      # la parola si vede un attimo prima di sentirla
            fine = round((t - q["via"]) * fps)
            if f < 0 or fine >= 2: continue
            viva = t < max(q["a"], q["da"] + .16); col = 3 if viva or q["chiave"] else 2; h, dx, dy, st, g = q["h"], 0, 0, 1, modo["glow"]; S = modo["salto"]
            if f < len(S): h = max(8, round(q["h"] * S[f])); st = 2 if f == 0 and len(S) > 2 else 1; g += 4 - f
            if viva and modo.get("trema"): dx, dy = (v * modo["trema"] // 2 for v in _tremolio(i, f))
            if s.get("modo") == "piatto" and viva: g += 2
            if fine >= 0: st, g = 3, 2
            lim = min(W - 8, q.get("largo", W))
            while larghezza(q["p"], h) > lim: h -= 1
            tg = 1
            if s.get("allunga") and q["p"].startswith(tuple(s["allunga"])) and viva: n = len(q["p"]); tg = min(1, max(1 / n, (t - q["da"] + .05) / max(.1, (q["a"] - q["da"]) * .8)))
            x = min(max(q["x"] + dx, larghezza(q["p"], h) // 2 + 4), W - larghezza(q["p"], h) // 2 - 4)
            gruppi.setdefault(q["y"] if s.get("modo") != "sparse" else (i, q["y"]), []).append((q["p"], h, col, 3, x, q["y"] + q["h"] + (h - q["h"]) // 2 + dy, st, max(0, g), tg))
        for y, L in gruppi.items():
            y = y[1] if isinstance(y, tuple) else y; hm = max(l[1] for l in L); y0 = max(0, y - DIM - hm // 2 - 6); h0 = min(H - y0, hm * 2 + 2 * DIM + 12); rgb, a = _strato(tuple(L), W, h0, y0, b.get("tavolozza") or colori.ORA.nome); z = img[y0:y0 + h0]; z[:] = np.round(rgb * a[..., None] + z * (1 - a[..., None])).astype(np.uint8)
    return img


def veli(pronte, t, forza=.62):
    """Le fasce scure dietro alle parole, nel formato di film.velo."""
    out = []
    for b, ps in pronte:
        k = b["scritta"].get("velo", 0 if b.get("tavolozza") else forza)
        if not k or b["scritta"].get("modo") == "sparse": continue
        for via in sorted({q["via"] for q in ps}):
            g = [q for q in ps if q["via"] == via]; y0, y1 = min(q["y"] for q in g), max(q["y"] + q["h"] for q in g); out.append(dict(da=min(q["da"] for q in g), a=via, y=y0, h=y1 - y0, velo=k))
    return out

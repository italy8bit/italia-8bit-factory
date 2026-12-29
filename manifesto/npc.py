"""Le schede della compagnia: i 72 personaggi di js/compagnia.json, ognuno nella sua casa, con viso, facce, gesti, carattere e voce.
Uso: python3 -m manifesto.npc                        l'elenco: numero, nome, casa, voce
     python3 -m manifesto.npc scheda carmela gino    una scheda verticale per personaggio -> output/guarda/npc_<nome>.png
     python3 -m manifesto.npc indice                 tutti i visi in un foglio solo -> manifesto/png/25_compagnia.png
     python3 -m manifesto.npc album                  tutte le schede in un file da sfogliare -> manifesto/COMPAGNIA.pdf
     python3 -m manifesto.npc guida                  COMPAGNIA.md: la tabella e come si aggiunge un personaggio
     python3 -m manifesto.npc controlla              campi mancanti, gesti, vestiti, luoghi e voci che non esistono
Un personaggio nuovo e' una voce nuova in compagnia.json: scheda, indice, album e guida escono da soli."""
from __future__ import annotations
import json, os, re, sys, zlib
import numpy as np
from PIL import Image
from . import colori
from .base import salva
from .fogli import nota, posa
from .font import riga, scrivi
from .guarda import FUORI
from .video import disegna, QUI
INDICE = os.path.join(QUI, "png", "25_compagnia.png"); BLU = colori.ORA.scala[0]; W, H = 720, 960
EPOCHE = {"oggi": ("OGGI", 4), "storia": ("PERSONAGGI VERI", 3), "maschere": ("MASCHERE", 1), "feste": ("LE FESTE", 3)}
#: il gesto e la cosa che vuole in mano: serve qui per i ritratti, e nei film per ricordarsi di "tiene"
CON_COSA = dict(spazza=[["D", "scopa"]], violino=[["S", "violinoM"], ["D", "archetto"]], scatta=[["D", "fotocameraM"]], telefono=[["D", "telefono"]], microfono=[["D", "microfono"]], legge=[["D", "libroAperto"]], annota=[["S", "taccuino"], ["D", "penna"]], scrive=[["D", "penna"]], dipinge=[["D", "pennello"], ["S", "tavolozza"]],
                brinda=[["D", "calice"]], beve=[["D", "tazzina"]], fischia=[["D", "fischietto"]], annuncia=[["D", "megafonoM"]], binocolo=[["D", "binocolo"]], mescola=[["D", "mestolo"]], assapora=[["D", "gelatoMano"]], affetta=[["D", "coltello"]], martella=[["D", "martello"]], sventaglia=[["D", "ventaglio"]], brandisce=[["D", "spadaM"]],
                versa=[["D", "bottiglia"]], selfie=[["D", "telefono"]], taglia=[["D", "forbici"]], ferma=[["D", "paletta"]], appoggia=[["D", "bastonePasseggio"]], suona=[["D", "chitarraM"]], assaggia=[["D", "mestolo"]])
NOMI_GESTI = dict(chevuoi="CHE VUOI", nono="NO, NO", cosicosi="COSÌ COSÌ", tiprego="TI PREGO", leprendi="LE PRENDI", boh="BOH", ok="OK", alzaMano="ALZA LA MANO", umarell="L'UMARELL", menefrego="ME NE FREGO", dietro="LÀ DIETRO", conserte="CONSERTE", occhio="OCCHIO!", soldi="I SOLDI", fame="HO FAME", idea="UN'IDEA", gala="GRAN GALA", deejay="DEE JAY",
                  febbre="LA DISCO", dopo="DOPO", niente="NIENTE", andiamo="ANDIAMO", sgraffigna="SGRAFFIGNA", prega="PREGA", stretta="LA STRETTA", guida="AL VOLANTE", numero="IL DITO ALZATO", esaspera="ESASPERATO", conte="IL CONTE", regge="TIENE", intesa="D'INTESA", matto="SEI MATTO", giuro="GIURO", orologio="L'OROLOGIO", paura="PAURA", sventaglia="VENTAGLIO")


def compagnia(): return json.load(open(os.path.join(QUI, "js", "compagnia.json"), encoding="utf8"))


def cose(c, g):
    """Che cosa tiene in mano il personaggio c mentre fa il gesto g: il suo oggetto se e' il suo gesto, altrimenti quello giusto per il gesto."""
    if g == c["gesto"] and c.get("tiene"): return c["tiene"]
    if g == "scrive" and c["epoca"] in ("storia", "maschere"): return [["D", "piuma"]]
    if g == "legge" and c["epoca"] != "oggi": return [["D", "pergamenaM"]]
    return CON_COSA.get(g)


def largo(t, h): return riga(t, h)[0].shape[1]


def righe(t, h, w):
    """Va a capo: le righe del testo t, alte h, che stanno in w pixel. Le *parole* restano accese anche se il gruppo va a capo."""
    out, r, acceso = [], "", False
    for p in t.split():
        if r and largo((r + " " + p).replace("*", ""), h) > w: out.append(r); r = p
        else: r = (r + " " + p) if r else p
    out.append(r); fatte = []
    for r in out:      # un gruppo *lungo cosi'* che va a capo si chiude e si riapre
        r = ("*" if acceso else "") + r; acceso = r.count("*") % 2 == 1; fatte.append(r + ("*" if acceso else ""))
    return fatte


def blocco(I, t, x, y, w, h=11, passo=None, c=2, k=3, massimo=99):
    """Scrive un testo che va a capo; torna la y sotto l'ultima riga."""
    for r in righe(t.upper().replace("…", "..."), h, w)[:massimo]: nota(I, r, x, y, c, k, h=h); y += passo or h + 5
    return y


def voce_a_parole(v):
    a = v["altezza"]; return "PROFONDA" if a < 100 else "BASSA" if a < 135 else "MEDIA" if a < 175 else "CHIARA" if a < 230 else "ACUTA" if a < 300 else "DA BAMBINO"


FACCE = ["ride", "arrabbiata", "sorpresa", "triste", "furba", "occhiolino"]
def lavori(n, c):
    """Tutti i disegni di una scheda, nell'ordine in cui si incollano."""
    casa = c["casa"]; q = dict(dove=casa["dove"], faccia=c["faccia"], guarda="noi") | ({"tiene": c["tiene"]} if c.get("tiene") else {}); G = [c["gesto"]] + c["gesti"]
    v = lambda f, lato=165, **o: dict(file="compagnia", nome="viso", w=lato, h=lato, tempi=[.3], opz=dict(chi=n, faccia=f, altezza=.98) | o)
    f = lambda w, **o: dict(file="compagnia", nome="figura", w=w, h=186, tempi=[.55], opz=dict(chi=n, altezza="auto") | {k: x for k, x in o.items() if x is not None})
    return ([dict(file="regista", nome="scena", w=330, h=420, tempi=[casa.get("istante", 1.6)], opz=dict(luogo=casa["luogo"], luce=casa["luce"], set=casa.get("set", {}), vita=True, pelle=2, calmo=True, durata=4, chi={n: q}, azioni={n: [[.2, c["gesto"]]]}, inquadra=[dict(da=0, a=4, piano=casa.get("piano", "figura"), chi=n) | casa.get("camera", {})])),
             v("neutra", giro=-32), v(c["faccia"])] + [v(x, 108, altezza=.94) for x in FACCE] + [f(94, giro=g) for g in (-90, 180)] + [f(123, gesto=g, tiene=cose(c, g), faccia=c["faccia"] if i == 0 else None) for i, g in enumerate(G)])


def scheda(n, c, numero, R):
    """La scheda di un personaggio: immagine nativa 720x960 (3:4, come lo schermo dell'iPad in verticale)."""
    I = np.zeros((H, W, 3), np.uint8); I[:] = BLU[1]; R = iter(R); nome, col = EPOCHE[c["epoca"]]; I[0:6] = colori.ORA.scala[col][3]
    alto = next((h for h in (44, 38, 32, 28, 24) if largo(c["nome"].upper(), h) < 330), 22); x = 16 + scrivi(I, c["nome"].upper(), 16, 20 + (44 - alto) // 2, alto, 2, 3, glow=12); q = " - ".join(x for x in ((f"{c['eta']} ANNI" if "eta" in c else c.get("anni", "")).upper(), c["da"].upper()) if x)
    nota(I, c["titolo"].upper(), x + 18, 24, 2, h=13 if x + 18 + largo(c["titolo"].upper(), 13) < W - 70 else 11); nota(I, f"*{q}*", x + 18, 46, 2, 3, h=12 if x + 18 + largo(q, 12) < W - 110 else 10); nota(I, f"{numero:02d}", W - 16, 20, 3, a="d", h=26); nota(I, nome, W - 16, 52, 2, a="d", h=9)
    # la casa, il viso, chi e'
    posa(I, next(R), 16, 80); X, L = 362, W - 362 - 16; posa(I, next(R), X, 80); posa(I, next(R), X + 174, 80); y = 256
    for t, k in (("CHI È", "carattere"), ("IL SUO VIZIO", "vizio")): nota(I, t, X, y, 3, h=12); y = blocco(I, c[k], X, y + 17, L, 11, 15) + 7
    nota(I, "DICE", X, y, 3, h=12); y = blocco(I, f'"{c["frase"]}"', X, y + 17, L, 14, 18); y = blocco(I, c["inglese"], X, y + 1, L, 10, 13, c=4) + 7; v = c["voce"]
    casa = c["casa"]; dove = " ".join(x for x in (casa["luogo"].upper(), *(str(q).upper() for q in casa.get("set", {}).values() if isinstance(q, str))))
    for t, q in (("VOCE", f"{voce_a_parole(v)}, {v['altezza']} HZ"), ("CASA", f"{dove}, {casa['luce'].upper()}")):
        if y < 490: nota(I, t, X, y, 3, h=12); nota(I, q, X + 52, y, 2, h=11); y += 18
    # le facce, i lati, i gesti
    y = 508; nota(I, "LE FACCE", 16, y, 3, h=12)
    for i, f in enumerate(FACCE): a = 16 + i * 116; posa(I, next(R), a, y + 16); nota(I, f.upper(), a + 54, y + 128, 2, a="c", h=9)
    y = 652; nota(I, "DI LATO, DIETRO", 16, y, 3, h=12); nota(I, "I SUOI GESTI", 212, y, 3, h=12)
    for i in range(2): posa(I, next(R), 16 + i * 94, y + 16)
    for i, z in enumerate([c["gesto"]] + c["gesti"]): a = 212 + i * 123; posa(I, next(R), a, y + 16); nota(I, NOMI_GESTI.get(z, z.upper()), a + 61, y + 206, 2, a="c", h=9)
    # sempre, mai, con chi
    y = 876; blocco(I, "*MAI* " + c["mai"], 16, blocco(I, "*SEMPRE* " + c["sempre"], 16, y, 332, 11, 15) + 4, 332, 11, 15)
    if c.get("con"): blocco(I, "*CON GLI ALTRI* " + c["con"], X, y, L, 11, 15)
    if c.get("vero"): blocco(I, "*LA STORIA VERA* " + c["vero"], X, y, L, 11, 15)
    return I


def tavolozza(I):
    """L'immagine con i colori contati (sono meno di 256): stessi pixel, file quattro volte piu' leggero."""
    c, k = np.unique(I.reshape(-1, 3), axis=0, return_inverse=True)
    if len(c) > 256: return Image.fromarray(I).quantize(256, dither=0)
    P = Image.fromarray(k.reshape(I.shape[:2]).astype(np.uint8), "P"); P.putpalette(c.astype(np.uint8).tobytes()); return P


def salva2(I, p): os.makedirs(os.path.dirname(p), exist_ok=True); P = tavolozza(I); P.resize((P.width * 2, P.height * 2), 0).save(p, optimize=True); return p


def schede(chi=None):
    """Disegna le schede di questi personaggi (tutti, se non si dice chi) e torna {nome: immagine nativa}."""
    C = compagnia(); N = {n: i + 1 for i, n in enumerate(C)}; chi = chi or list(C); J = [lavori(n, C[n]) for n in chi]; R = [F[0][..., :3] for F, _x in disegna([x for j in J for x in j], processi=3)]; out, k = {}, 0
    for n, j in zip(chi, J): out[n] = scheda(n, C[n], N[n], R[k:k + len(j)]); k += len(j)
    return out


COL, LATO, PASSO_Y = 8, 84, 101
def indice():
    """I 72 visi in una pagina, coi numeri: si sceglie un personaggio a colpo d'occhio."""
    C = compagnia(); R = [F[0][..., :3] for F, _x in disegna([dict(file="compagnia", nome="viso", w=LATO, h=LATO, tempi=[.3], opz=dict(chi=n, faccia=c["faccia"], altezza=.94, giro=-14 if i % 2 else 14)) for i, (n, c) in enumerate(C.items())], processi=3)]
    I = np.zeros((H, W, 3), np.uint8); I[:] = BLU[1]; x = 12 + scrivi(I, "LA COMPAGNIA", 12, 10, 24, 2, 3, glow=8); nota(I, f"{len(C)} PERSONAGGI CON *VISO, GESTI, CASA E VOCE*", x + 16, 12, 2, 3, h=10); nota(I, "I NUMERI SONO GLI STESSI DELLE SCHEDE E DEI VIDEO", x + 16, 27, 2, h=9)
    for i, ((n, c), r) in enumerate(zip(C.items(), R)):
        a, b = 12 + i % COL * 88, 46 + i // COL * PASSO_Y; posa(I, r, a, b); f = EPOCHE[c["epoca"]][1]; I[b + LATO:b + LATO + 2, a:a + LATO] = colori.ORA.scala[f][3]; e = "DON PINO" if n == "donpino" else n.upper(); nota(I, str(i + 1), a, b + 1, 3, h=9); nota(I, e, a + LATO // 2, b + LATO + 5, 2, a="c", h=8 if largo(e, 8) < 90 else 7)
    return I


def pdf(pagine, path, toccabili=()):
    """Un PDF da sfogliare, senza perdere un pixel. pagine = [(titolo, immagine nativa)]; toccabili = [(x, y, w, h, pagina)] sulla prima pagina: si tocca un viso e si apre la sua scheda."""
    import io
    O = []; nuovo = lambda b=b"": (O.append(b), len(O))[1]; cat, pag, som = nuovo(), nuovo(), nuovo(); P = []; testo = lambda s: "<" + s.encode("utf-16-be", "replace").hex().join(("feff", "")) + ">"
    for tit, I in pagine:
        b = io.BytesIO(); Q = tavolozza(I); Q.resize((Q.width * 2, Q.height * 2), 0).save(b, "PNG", optimize=True, bits=8); b = b.getvalue(); k, dati, pal, testa = 8, b"", b"", b""
        while k < len(b):
            n, che = int.from_bytes(b[k:k + 4], "big"), b[k + 4:k + 8]; c = b[k + 8:k + 8 + n]; k += 12 + n
            if che == b"IDAT": dati += c
            elif che == b"PLTE": pal = c
            elif che == b"IHDR": testa = c
        w, h, bit = int.from_bytes(testa[:4], "big"), int.from_bytes(testa[4:8], "big"), testa[8]
        im = nuovo(f"<</Type/XObject/Subtype/Image/Width {w}/Height {h}/ColorSpace[/Indexed/DeviceRGB {len(pal) // 3 - 1}<{pal.hex()}>]/BitsPerComponent {bit}/Interpolate false/Filter/FlateDecode/DecodeParms<</Predictor 15/Colors 1/BitsPerComponent {bit}/Columns {w}>>/Length {len(dati)}>>stream\n".encode() + dati + b"\nendstream")
        s = f"q {W} 0 0 {H} 0 0 cm /I Do Q".encode(); co = nuovo(f"<</Length {len(s)}>>stream\n".encode() + s + b"\nendstream"); P.append((nuovo(), im, co, tit))
    for i, (o, im, co, _t) in enumerate(P):
        an = "" if i else "/Annots[" + "".join(f"<</Type/Annot/Subtype/Link/Border[0 0 0]/Rect[{x} {H - y - h} {x + w} {H - y}]/Dest[{P[p][0]} 0 R/Fit]>>" for x, y, w, h, p in toccabili) + "]"
        if i and toccabili: an = f"/Annots[<</Type/Annot/Subtype/Link/Border[0 0 0]/Rect[{W - 120} {H - 74} {W} {H}]/Dest[{P[0][0]} 0 R/Fit]>>]"      # il numero in alto a destra riporta all'indice
        O[o - 1] = f"<</Type/Page/Parent {pag} 0 R/MediaBox[0 0 {W} {H}]/Resources<</XObject<</I {im} 0 R>>>>/Contents {co} 0 R{an}>>".encode()
    v = [nuovo() for _p in P]
    for i, (o, _i, _c, tit) in enumerate(P): O[v[i] - 1] = (f"<</Title {testo(tit)}/Parent {som} 0 R/Dest[{o} 0 R/Fit]" + (f"/Prev {v[i - 1]} 0 R" if i else "") + (f"/Next {v[i + 1]} 0 R" if i + 1 < len(P) else "") + ">>").encode()
    O[cat - 1] = f"<</Type/Catalog/Pages {pag} 0 R/Outlines {som} 0 R/PageMode/UseOutlines>>".encode(); O[pag - 1] = f"<</Type/Pages/Count {len(P)}/Kids[{' '.join(f'{o} 0 R' for o, *_x in P)}]>>".encode(); O[som - 1] = f"<</Type/Outlines/Count {len(v)}/First {v[0]} 0 R/Last {v[-1]} 0 R>>".encode()
    out = bytearray(b"%PDF-1.5\n%\xe2\xe3\xcf\xd3\n"); dove = []
    for i, b in enumerate(O): dove.append(len(out)); out += f"{i + 1} 0 obj\n".encode() + b + b"\nendobj\n"
    x = len(out); out += f"xref\n0 {len(O) + 1}\n0000000000 65535 f \n".encode() + b"".join(f"{d:010d} 00000 n \n".encode() for d in dove) + f"trailer<</Size {len(O) + 1}/Root {cat} 0 R>>\nstartxref\n{x}\n%%EOF\n".encode(); open(path, "wb").write(out); return path


def nomi():
    """Tutti i nomi delle raccolte, chiesti al motore."""
    _F, X = disegna([dict(file="compagnia", nome="nomi", tempi=[0], opz={}, dati=True)], processi=1)[0]; return X[0]["punti"]["elenco"]


def controlla():
    """Che ogni scheda sia completa e usi solo nomi che esistono. Torna l'elenco di quello che non va."""
    from .luoghi import scheda as luogo, nomi as luoghi
    C, N, male, L = compagnia(), nomi(), [], {}; gesti = {*N["anime"], *N["atti"], *N["gesti"], *N["bagni"]}; semi = {}
    for n, c in C.items():
        d = lambda x: male.append(f"{n}: {x}")
        for k in ("nome", "titolo", "da", "epoca", "aspetto", "carattere", "vizio", "frase", "inglese", "gesto", "gesti", "faccia", "sempre", "mai", "casa", "voce"):
            if not c.get(k): d(f'manca "{k}"')
        for g in [c.get("gesto")] + c.get("gesti", []):
            if g not in gesti: d(f'il gesto "{g}" non esiste')
        if c.get("faccia") not in N["facce"]: d(f'la faccia "{c.get("faccia")}" non esiste')
        if c["aspetto"].get("vestito") not in N["costumi"] + N["vestiti"]: d(f'il vestito "{c["aspetto"].get("vestito")}" non esiste')
        for _m, o, *_x in c.get("tiene", []):
            if o not in N["prese"]: d(f'non so tenere in mano "{o}"')
        s = c["aspetto"].get("seme"); d(f"ha lo stesso seme di {semi[s]}") if s in semi else semi.__setitem__(s, n); h = c.get("casa") or {}
        if h.get("luogo") not in luoghi(): d(f'il luogo "{h.get("luogo")}" non esiste')
        else:
            if h["luogo"] not in L: L[h["luogo"]] = luogo(h["luogo"])
            if h["dove"] not in L[h["luogo"]]["segni"]: d(f'in "{h["luogo"]}" non c\'e\' il segno "{h["dove"]}"')
            if h["luce"] not in L[h["luogo"]]["luci"]: d(f'in "{h["luogo"]}" non c\'e\' la luce "{h["luce"]}"')
        v = c.get("voce") or {}
        if not os.path.exists(os.path.join(QUI, "voci", v.get("campione", "-"))): d("manca il campione della voce")
        if len(c.get("frase", "").split()) > 14: d("la frase tipica e' troppo lunga")
    return male


def guida():
    C, N = compagnia(), nomi(); E = lambda k: "`" + "` `".join(N[k]) + "`"; O = open(os.path.join(QUI, "COMPAGNIA_testa.md"), encoding="utf8").read() if os.path.exists(os.path.join(QUI, "COMPAGNIA_testa.md")) else TESTA
    for k in set(re.findall(r"\{\{(\w+)\}\}", O)): O = O.replace("{{" + k + "}}", E(k) if k in N else {"quanti": str(len(C))}[k])
    for e, (tit, _c) in EPOCHE.items():
        O += f"\n## {tit.capitalize()}\n\n| N. | Nome nella regia | Chi è | Casa | Gesto e faccia | Voce | Frase |\n|---|---|---|---|---|---|---|\n"
        for i, (n, c) in enumerate(C.items()):
            if c["epoca"] == e: O += f"| {i + 1} | `{n}` | **{c['nome']}**, {c['titolo']} ({c.get('eta', c.get('anni', ''))}{', ' if c.get('eta') or c.get('anni') else ''}{c['da']}) | `{c['casa']['luogo']}` | `{c['gesto']}`, `{c['faccia']}` | {voce_a_parole(c['voce']).lower()}, {c['voce']['altezza']} Hz | {c['frase']} |\n"
    p = os.path.join(QUI, "COMPAGNIA.md"); open(p, "w", encoding="utf8").write(O); return p


TESTA = """# La compagnia [PROPOSTA]

Fatto da `python3 -m manifesto.npc guida`: non si scrive a mano. I dati stanno in `js/compagnia.json`.

{{quanti}} personaggi pronti, ognuno con viso, corpo, vestito, carattere, gesti, casa e voce propria. Da sfogliare: `COMPAGNIA.pdf` (una pagina a testa; nell'indice si tocca un viso e si apre la scheda).
I cinque del cast fisso (Fiamma, la Nonna, il narratore, lo zio, il bimbo) restano quelli di `CAST.md`.

## Usarli in un film

Nel copione (`regie/<film>_copione.json`) basta il nome. La voce la prendono da soli dalla scheda.

```json
{"titolo": "Il caffè", "luogo": "bar", "luce": "mattina", "vita": true, "da": 0, "a": 12,
 "chi": {"li": {"dove": "barista"}, "nando": {"dove": "cliente", "faccia": "scettica"}}}

{"n": "01", "chi": "nando", "testo": "Il solito.", "regia": "tired, dry, already leaving"}
```

- Un altro vestito: `"nando": {"vestito": "toga"}`. Un altro nome in scena: `"cesare2": {"attore": "ottavio"}`.
- Cose in mano: `"tiene": [["D", "calice"]]`. Il gesto giusto per ogni oggetto è in `NOMI.md`.
- Gente di sfondo: `"vita": true` nella scena. Una comparsa a mano: in un luogo, `E.comparsa(12, 'roma')`. Epoche: {{epoche}}.

## Un personaggio nuovo

1. Copia una voce di `js/compagnia.json` e cambia il nome in codice (tutto minuscolo, senza spazi).
2. `aspetto`: un `seme` mai usato, `donna: true` se serve, `capelli`, `barba`, `occhiali`, `cappello`, `forma` (testa, naso, corpo, segni) e `vestito`.
3. `carattere`, `vizio`, `frase`, `inglese`, `sempre`, `mai`, `con`: si ride delle abitudini, mai delle persone. Per i personaggi veri `anni` e `vero`, controllati.
4. `gesto`, tre `gesti`, `faccia`, e `casa` (luogo, segno, luce).
5. La voce: una nota in inglese (età, città, timbro, umore), due o tre prove con lo studio, si tiene la migliore in `voci/compagnia/<nome>.flac`.
6. `python3 -m manifesto.npc controlla` dice che cosa manca.
7. `python3 -m manifesto.npc scheda <nome>` disegna la scheda. Si guarda e si corregge.
8. `python3 -m manifesto.npc album` e `guida` rifanno il PDF e questa pagina.

Quello che si può scegliere:

- **Capelli** (oltre a quelli di `CAST.md`): {{chiome}}
- **Barba e baffi**: {{barbe}}
- **Occhiali**: {{lenti}}
- **Cappelli**: {{copricapi}}
- **Testa**: {{teste}}
- **Naso**: {{nasi}}
- **Corpo**: {{fisici}}
- **Segni sul viso**: {{segni}}
"""

if __name__ == "__main__":
    C = compagnia(); che, chi = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if che == "scheda":
        for n, I in schede(chi).items(): p = salva2(I, os.path.join(FUORI, f"npc_{n}.png")); print(p, os.path.getsize(p) // 1024, "KB")
    elif che == "indice": print(salva2(indice(), INDICE))
    elif che == "album":
        S = schede(); I = indice(); p = pdf([("La compagnia", I)] + [(f"{i + 1}. {C[n]['nome']}, {C[n]['titolo']}", x) for i, (n, x) in enumerate(S.items())], os.path.join(QUI, "COMPAGNIA.pdf"), [(12 + i % COL * 88, 46 + i // COL * PASSO_Y, LATO, PASSO_Y - 3, i + 1) for i in range(len(C))]); print(p, os.path.getsize(p) // 1024, "KB"); print(salva2(I, INDICE))
    elif che == "guida": print(guida())
    elif che == "controlla": M = controlla(); [print("  BLOCCA ", x) for x in M]; print(f"{len(C)} schede:", "tutte a posto" if not M else f"{len(M)} cose da sistemare"); raise SystemExit(bool(M))
    else:
        for i, (n, c) in enumerate(C.items()): print(f"{i + 1:>2} {n:<13} {c['nome']}, {c['titolo']:<28} casa: {c['casa']['luogo']:<13} voce: {c['voce']['altezza']} Hz")

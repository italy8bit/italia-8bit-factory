"""Lo scheletro di un film: le domande aperte (i "fili"), quando si tendono e quando si pagano. Le regole stanno in STORYTELLING.md.
  python3 -m manifesto.storia <film>                controlla il copione: il filo secondo per secondo e che cosa manca
  python3 -m manifesto.storia misure                gli stessi numeri per tutti i film che hanno i fili segnati
  python3 -m manifesto.storia coppie [parole...]    chi mettere insieme: coppie diverse fra loro e poco usate (parole: oggi storia maschere feste, un nome, --quante 8)
  python3 -m manifesto.storia foglio                png/34_storytelling.png
  python3 -m manifesto.storia usati                 quante battute ha avuto ogni attore e in quali film
Nel copione: "fili": {"A": "la domanda"}; in ogni battuta "filo": "apre A" / "tira A" / "paga A (risata)", anche piu' d'uno ("paga A (svolta), apre B");
le cose che si vedono e non si dicono: "eventi": [{"quando": "09>+0.8", "filo": "paga C (gesto)", "che": "si toglie il cappello"}]; "aperti": ["C"] = lasciato aperto apposta.
Per i film gia' chiusi i fili stanno a parte, in storie/<film>.json."""
from __future__ import annotations
import glob, itertools, json, os, re, sys
from .regista import secondo, stima
QUI = os.path.dirname(os.path.abspath(__file__)); REGIE = os.path.join(QUI, "regie")
PAGHE = ("risata", "svolta", "verità", "gesto", "tenero"); MOSSA = re.compile(r"(apre|tira|paga)\s+([A-Z])(?:\s*\(([^)]+)\))?")


def apri(film):
    """Copione, voce (vera se c'e', se no stimata) e fili di un film. film = nome, oppure un copione gia' aperto."""
    if isinstance(film, dict): return film, stima(film)
    p = os.path.join(REGIE, film + "_copione.json"); p = p if os.path.exists(p) else os.path.join(QUI, "modelli", "rubriche", film + ".json")      # anche le puntate d'esempio delle rubriche
    C = json.load(open(p, encoding="utf8")); v, s = os.path.join(REGIE, film + "_voce.json"), os.path.join(QUI, "storie", film + ".json")
    if os.path.exists(s):
        S = json.load(open(s, encoding="utf8")); C |= {k: S[k] for k in ("fili", "eventi", "aperti") if k in S}
        for b in C["battute"]: b["filo"] = S["filo"].get(b["n"], b.get("filo", ""))
    return C, json.load(open(v, encoding="utf8")) if os.path.exists(v) else stima(C)


def mosse(C, V):
    """Ogni apre, tira, paga in ordine di tempo. Si apre all'inizio della battuta e si paga alla fine: la parola che conta e' l'ultima."""
    B, M = V["battute"], []
    for b in C["battute"]:
        for k, (che, filo, tipo) in enumerate(MOSSA.findall(b.get("filo", ""))): M.append(dict(t=B[b["n"]]["a" if che == "paga" or k else "da"], che=che, filo=filo, tipo=tipo, chi=b["chi"], testo=b["testo"].replace("*", ""), n=b["n"]))
    for e in C.get("eventi", []):
        for che, filo, tipo in MOSSA.findall(e["filo"]): M.append(dict(t=secondo(e["quando"], V), che=che, filo=filo, tipo=tipo, chi="", testo=e["che"], n=""))
    return sorted(M, key=lambda m: (round(m["t"], 2), m["che"] != "paga"))


def tratti(M, durata):
    """I fili come pezzi di tempo: (filo, da, a, paga). Un filo puo' riaprirsi. paga = None se resta aperto."""
    su, out = {}, []
    for m in M:
        if m["che"] == "apre": su.setdefault(m["filo"], m["t"])
        elif m["che"] == "paga": out.append((m["filo"], su.pop(m["filo"], m["t"]), m["t"], m))
    return sorted(out + [(f, t, durata, None) for f, t in su.items()], key=lambda x: x[1])


def misura(C, V):
    M, B, D = mosse(C, V), sorted(V["battute"].values(), key=lambda b: b["da"]), C["durata"]; T = tratti(M, D); P = [m for m in M if m["che"] == "paga"]; chiusi = [t for t in T if t[3]]
    fine = max((m["t"] for m in P), default=0); g, scoperto = 0., 0.
    for _f, a, b, _p in T: scoperto = max(scoperto, a - g if a < fine else 0); g = max(g, b)
    lento = .17 * sum(b["a"] - b["da"] for b in B) if V.get("finta") else 0      # la voce vera e' circa il 17% piu' lenta di quella stimata (misurato su cinque film)
    tt = [0.] + [m["t"] for m in M]; par = [len(b["testo"].split()) for b in B]; fila = max(len(list(q)) for _c, q in itertools.groupby(b["chi"] for b in B)); primo = next((t for t in T), None); digiuno = max(b - a for a, b in zip([0.] + [m["t"] for m in P], [m["t"] for m in P] + [D])) if P else D; riga = [k for _k, k in ((k, len(list(q))) for k, q in itertools.groupby(m["tipo"] for m in P))]
    return dict(durata=D, apre=M[0]["t"] if M else 99, paghe=len(P), ogni=round(D / max(1, len(P)), 1), scoperto=round(scoperto, 1), digiuno=round(digiuno, 1), vuoto=round(max((b - a for a, b in zip(tt, tt[1:])), default=D), 1), fine=round(fine / D, 2), coda=round(D - max(fine, B[-1]["a"]) - lento, 1), parole=sum(par), passo=round(sum(par) / D, 1), media=round(sum(par) / len(par), 1), lunga=max(par), fila=fila, uguali=max(riga, default=0),
                aperti=sorted({f for f, _a, _b, p in T if p is None}), tipi=sorted({m["tipo"] for m in P if m["tipo"]}), lungo=max(((b - a, f) for f, a, b, _p in chiusi), default=(0, ""))[1], primo=primo[0] if primo else "", voci=len({b["chi"] for b in B}))


def controlla(C, V, zitto=False):
    """Che cosa non torna, in parole. Sono consigli, non divieti: un buon motivo per uscirne c'e' sempre, ma deve esserci."""
    if not C.get("fili"): return ["nel copione non ci sono i fili: vedi STORYTELLING.md"]
    x, M, G = misura(C, V), mosse(C, V), []; racconto = x["voci"] <= 2 and x["fila"] > 6
    if x["apre"] > 1.5: G.append(f"la prima domanda si apre a {x['apre']:.1f} s: entro 1,5")
    for f in C["fili"]:
        if not any(m["filo"] == f and m["che"] == "apre" for m in M): G.append(f"il filo {f} (\"{C['fili'][f]}\") non si apre mai")
    for f in {m["filo"] for m in M} - set(C["fili"]): G.append(f"il filo {f} non ha una domanda scritta in \"fili\"")
    for f in x["aperti"]:
        if f not in C.get("aperti", []): G.append(f"il filo {f} (\"{C['fili'].get(f, '')}\") non si paga: chi guarda si sente preso in giro. Se e' voluto: \"aperti\": [\"{f}\"]")
    if len(x["aperti"]) > 1: G.append("piu' di un filo lasciato aperto: uno basta")
    if x["scoperto"] > 2: G.append(f"{x['scoperto']} s senza nessuna domanda aperta: li' si scorre via")
    if x["vuoto"] > 7.5: G.append(f"{x['vuoto']} s senza che succeda niente di nuovo (massimo 7)")
    if x["ogni"] > 15.5: G.append(f"una paga ogni {x['ogni']} s: ne serve una ogni 15 al massimo")
    if x["digiuno"] > 25.5: G.append(f"{x['digiuno']} s senza una risata, una svolta o una scoperta (i film approvati non passano i 25)")
    if x["fine"] < .7: G.append(f"l'ultima paga arriva al {x['fine']:.0%} del film: la migliore va in fondo")
    if x["paghe"] > 2 and len(x["tipi"]) < 2: G.append("tutte le paghe sono dello stesso tipo: dalla terza non sorprendono piu'")
    if x["uguali"] > 2: G.append(f"{x['uguali']} paghe uguali di fila: cambiare tipo")
    if x["coda"] > 4: G.append(f"{x['coda']} s dopo l'ultima parola o l'ultima paga: il film e' gia' finito")
    if not C.get("loop", True) and x["coda"] < .8: G.append(f"solo {x['coda']} s per ridere prima della fine")
    if x["media"] > 6: G.append(f"battute lunghe: {x['media']} parole in media (i nostri film migliori: 4-5)")
    for b in C["battute"]:
        n = len(b["testo"].split())
        if n > 11: G.append(f"battuta {b['n']} di {n} parole: \"{b['testo'].replace('*', '')[:40]}...\"")
        if not b.get("filo"): G.append(f"la battuta {b['n']} non apre, non tira e non paga: \"{b['testo'].replace('*', '')[:40]}\". Si puo' togliere?")
    if x["passo"] > 2.3: G.append(f"{x['passo']} parole al secondo: non restano silenzi")
    if x["fila"] > 4 and not racconto: G.append(f"la stessa persona dice {x['fila']} battute di fila")
    if not x["lungo"] == x["primo"] and x["paghe"] > 2 and x["primo"] not in x["aperti"]: G.append(f"la domanda piu' lunga e' {x['lungo']}, non la prima ({x['primo']}): di solito la prima regge tutto il film")
    return G


def linea(C, V):
    """Il film in una riga di caratteri per filo: o apre, - si aspetta, + tira, * paga."""
    D = C["durata"]; w = 90 if D >= 60 else 60; M = mosse(C, V); q = lambda t: min(w - 1, max(0, int(t / D * w)))
    for f, domanda in C["fili"].items():
        r = [" "] * w
        for g, a, b, p in tratti(M, D):
            if g == f: r[q(a):q(b) + 1] = ["-"] * (q(b) + 1 - q(a))
        for m in M:
            if m["filo"] == f and (m["che"] != "tira" or r[q(m["t"])] == "-"): r[q(m["t"])] = dict(apre="o", tira="+", paga="*")[m["che"]]
        print(f"  {f} |{''.join(r)}| {domanda}")


# ------------------------------------------------------------------ gli attori
def compagnia(): return json.load(open(os.path.join(QUI, "js", "compagnia.json"), encoding="utf8"))


def usati():
    """Attore -> {film: battute}. Conta i copioni in regie/ (non le presentazioni) usando il volto, non il nome della parte."""
    U = {}
    for p in sorted(glob.glob(os.path.join(REGIE, "*_copione.json"))):
        n = os.path.basename(p)[:-13]
        if n.startswith("compagnia_"): continue
        C = json.load(open(p, encoding="utf8")); chi = {}
        for s in C.get("scene", []):
            for k, v in s.get("chi", {}).items(): chi[v.get("voce") or k] = v.get("attore") or k
        for b in C["battute"]: a = chi.get(b["chi"], b["chi"]); U.setdefault(a, {}); U[a][n] = U[a].get(n, 0) + 1
    return U


def coppie(parole=(), quante=8):
    """Coppie che funzionano sulla carta: voci lontane, eta' lontane, uomo e donna, luoghi e tempi diversi, e poco viste. L'idea viene prima: questa e' solo una lista di facce a cui non si era pensato."""
    C, U = compagnia(), usati(); nomi = [p for p in parole if p in C]; epoche = [p for p in parole if p in ("oggi", "storia", "maschere", "feste")]; out = []
    for a, b in itertools.combinations(C, 2):
        x, y = C[a], C[b]
        if nomi and not (set(nomi) & {a, b}) or epoche and not {x["epoca"], y["epoca"]} <= set(epoche): continue
        import math
        s, R = 0., []; d = abs(math.log2(x["voce"]["altezza"] / y["voce"]["altezza"])); s += min(d, 1.2) * 3
        if d > .7: R.append("voci lontane")
        if "eta" in x and "eta" in y: e = abs(x["eta"] - y["eta"]); s += min(e, 40) / 20; R += ["eta' lontane"] if e > 25 else []
        if x["aspetto"].get("donna") != y["aspetto"].get("donna"): s += .5
        if x["epoca"] != y["epoca"]: s += 1.2; R.append(f"{x['epoca']} contro {y['epoca']}")
        if x["nome"] in y.get("con", "") or y["nome"] in x.get("con", ""): s += 2; R.append("si conoscono gia': " + (x["con"] if y["nome"] in x.get("con", "") else y["con"]))
        v = sum(sum(U.get(k, {}).values()) for k in (a, b)); s -= min(v, 12) * .25; R += ["mai visti in un film"] if not v else []
        out.append((s, a, b, R))
    out.sort(key=lambda q: -q[0]); visti, L = {}, []
    for s, a, b, R in out:      # nella lista ognuno compare al massimo una volta (chi e' stato chiesto per nome, sempre)
        if all(visti.get(k, 0) < 1 or k in nomi for k in (a, b)): L.append((s, a, b, R)); visti[a] = visti[b] = 1
        if len(L) >= quante: break
    return L


# ------------------------------------------------------------------ il foglio
PARTI = [("PRESA", 0, .05, "LA COSA STRANA"), ("GIOCO", .05, .2, "LA REGOLA"), ("GIRO 1", .2, .38, "SI APRE, SI PAGA"), ("GIRO 2", .38, .56, "PIU' GRANDE"), ("GIRO 3", .56, .7, "DI UN ALTRO TIPO"), ("SVOLTA", .7, .8, "CAMBIA TUTTO"), ("BOTTO", .8, .93, "PAGA LA PRIMA DOMANDA"), ("CODA", .93, 1, "SI RIDE")]


def foglio():
    """png/34_storytelling.png: lo scheletro, i fili di un film approvato e quelli dei tre copioni nuovi, coi fotogrammi delle paghe."""
    import numpy as np
    from PIL import Image
    from . import colori, fogli, guarda, rubrica
    W, w, h, n = 1160, 180, 320, 6; film = ["bill_of_rome_2", "other_barber", "after_eleven", "mah"]; D = [apri(f) for f in film]; alto = [34 + 13 * len(C["fili"]) + h + 26 for C, _V in D]; y = 158
    I = fogli.foglio("STORYTELLING", "OGNI FILM E' UNA CATENA DI *DOMANDE*", W, y + sum(alto)); S = colori.ORA.scala; tinte = [S[k][5] for k in range(1, len(S))][:3]; x0, L = 16, W - 32
    for i, (nome, a, b, che) in enumerate(PARTI):
        xa, xb = x0 + int(a * L), x0 + int(b * L) - 3; I[64:88, xa:xb] = tinte[i % len(tinte)]; larga = xb - xa > 90
        fogli.nota(I, nome, xa if larga or i == 0 else xb, 48, 3, a="s" if larga or i == 0 else "d")
        if larga: fogli.nota(I, che, xa, 94)
    fogli.nota(I, "PRESA: LA COSA STRANA, SUBITO.  CODA: SI RIDE, POI FINE O GIRO.", x0, 114); fogli.nota(I, "BARRA = UNA DOMANDA APERTA.  QUADRATO CHIARO = CHI GUARDA VIENE PAGATO.", x0, 130, 3)
    for f, (C, V), q in zip(film, D, alto):
        M, T = mosse(C, V), tratti(mosse(C, V), C["durata"]); stima_ = V.get("finta"); fogli.nota(I, C["titolo"].upper() + ("  (APPROVATO)" if not stima_ else "  (DA APPROVARE)"), x0, y, 3); fogli.nota(I, f"{C['durata']} SECONDI", W - 16, y, a="d"); y += 16
        for k, F in enumerate(C["fili"]):
            for g, a, b, p in T:
                if g != F: continue
                xa, xb = x0 + int(a / C["durata"] * L), x0 + int(b / C["durata"] * L); I[y + 1:y + 10, xa:xb] = tinte[k % len(tinte)]
                if p: I[y - 1:y + 12, xb - 7:xb + 3] = S[0][7] if len(S[0]) > 7 else 240
            y += 13
        P = sorted({round(m["t"] - .12, 2) for m in M if m["che"] == "paga"}); primo = min(b["a"] for b in V["battute"].values()) - .12; P = [primo] + [p for p in P if p > primo + .5]
        if len(P) > n: P = [P[round(i * (len(P) - 1) / (n - 1))] for i in range(n)]
        R = guarda.quadri([(f, p) for p in P]) if not stima_ else rubrica.fotogrammi(C, P)
        for i, r in enumerate(R): fogli.posa(I, np.asarray(Image.fromarray(np.asarray(r)[..., :3]).resize((w, h), Image.BOX)), x0 + i * (w + 9), y + 8)
        y += q - 16 - 13 * len(C["fili"])
    fogli.salva(I, os.path.join(fogli.OUT, "34_storytelling.png"), 2)


if __name__ == "__main__":
    A = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not A: print(__doc__)
    elif A[0] == "misure":
        for n in [os.path.basename(p)[:-13] for p in sorted(glob.glob(os.path.join(REGIE, "*_copione.json")))] + [os.path.basename(p)[:-5] for p in sorted(glob.glob(os.path.join(QUI, "modelli", "rubriche", "*.json")))]:
            C, V = apri(n)
            if C.get("fili"): x = misura(C, V); print(f"{n:26s} {x['durata']:3.0f} s  prima domanda {x['apre']:.1f}  paghe {x['paghe']} (una ogni {x['ogni']:4.1f})  scoperto {x['scoperto']:.1f}  vuoto {x['vuoto']:.1f}  senza paga {x['digiuno']:.0f}  ultima paga {x['fine']:.0%}  coda {x['coda']:.1f}  parole {x['parole']} ({x['media']} a battuta)  da guardare: {len(controlla(C, V))}")
    elif A[0] == "foglio": foglio()
    elif A[0] == "usati":
        for a, f in sorted(usati().items(), key=lambda q: -sum(q[1].values())): print(f"  {sum(f.values()):3d}  {a:14s} {', '.join(f)}")
        print(f"  mai usati in un film: {len(set(compagnia()) - set(usati()))} su {len(compagnia())}")
    elif A[0] == "coppie":
        C = compagnia(); q = next((int(a.split("=")[-1]) for a in sys.argv if a.startswith("--quante=")), 8)
        for s, a, b, R in coppie(A[1:], q): print(f"  {s:4.1f}  {C[a]['nome']} ({C[a]['titolo']}) + {C[b]['nome']} ({C[b]['titolo']}): {'; '.join(R)}")
    else:
        C, V = apri(A[0]); G = controlla(C, V); print(f"\n{C.get('titolo', A[0])}  ({C['durata']} s, voce {'stimata' if V.get('finta') else 'vera'})\n")
        if C.get("fili"):
            linea(C, V); print()
            for m in mosse(C, V): print("  %5.1f  %-4s %s %-9s %-13s %s" % (m["t"], m["che"], m["filo"], m["tipo"], m["chi"], m["testo"]))
        print(); [print("  GUARDA  " + g) for g in G]; print(f"ESITO: {'il filo tiene' if not G else str(len(G)) + ' cose da guardare'}")

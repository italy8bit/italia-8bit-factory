"""La regia senza scrivere codice: dal copione alle inquadrature, e dai riferimenti alle battute ai secondi.
Uso: python3 -m manifesto.regista <film> [--rifai]     fa il primo montaggio dal copione: regie/<film>_copione.json -> regie/<film>.json. Se la regia c'e' gia' scrive accanto <film>_proposta.json (--rifai la sostituisce)
     python3 -m manifesto.regista <film> --leggi       stampa la regia in parole: un piano per riga, con i secondi veri
Nella regia i tempi si scrivono come numeri (secondi della scena) o agganciati alla voce: "03" = quando comincia la battuta 03, "03>" = quando finisce, "03:peach" = quando dice peach, "03:peach>" = quando ha finito di dirlo,
e si spostano con + e -: "03-0.12". Cosi', se una battuta cambia, i tagli la seguono da soli. I nomi che si possono usare stanno in GUIDA.md."""
from __future__ import annotations
import json, os, re, sys
QUI = os.path.dirname(os.path.abspath(__file__)); TEMPO = re.compile(r"^(\w+?)(?::([\w']+))?(>)?([+-]\d*\.?\d+)?$"); pul = lambda w: re.sub(r"[^a-zàèéìòù']", "", w.lower())


# ------------------------------------------------------------------ tempi
def secondo(x, voce, inizio=0.):
    """Un tempo della regia -> secondi della scena. inizio = secondo del film in cui la scena ha t = 0."""
    if x is None or isinstance(x, (int, float)): return x
    m = TEMPO.match(x); b = (voce or {}).get("battute", {}).get(m[1]) if m else None
    if not b: raise ValueError(f'tempo "{x}": non trovo la battuta')
    if m[2]:
        q = m[2].lower(); w = next((w for w in b["parole"] if pul(w["p"]) == q), None) or next((w for w in b["parole"] if pul(w["p"]).startswith(q)), None)      # prima la parola intera ("to" non e' "took"), poi l'inizio
        if not w: raise ValueError(f'tempo "{x}": la battuta {m[1]} non dice "{m[2]}" ({b["testo"]})')
        b = w
    return round((b["a"] if m[3] else b["da"]) + float(m[4] or 0) - inizio, 3)


def _dentro(x, q, B):
    """Cerca i tempi agganciati alla voce dentro le opzioni di un luogo ("porte": [["03>", 4]]). Le altre parole ("milano", "oggi") restano come sono."""
    if isinstance(x, dict): return {k: _dentro(y, q, B) for k, y in x.items()}
    if isinstance(x, list): return [_dentro(y, q, B) for y in x]
    if isinstance(x, str) and (m := TEMPO.match(x)) and (m[1] in B or m[1].isdigit()): return q(x)
    return x


def risolvi(f, s):
    """Le opzioni della scena con tutti i tempi in secondi. "come": n = la stessa ripresa della scena n (per chiudere il giro: l'ultima scena e' l'inizio della prima, con t0 negativo)."""
    s0 = next(x for x in f["scene"] if x["n"] == s["come"]) if "come" in s else s; z = json.loads(json.dumps(s0.get("opz") or {})); v = f.get("_voce"); da = s0["da"] - s0.get("t0", 0); q = lambda x: secondo(x, v, da)
    for p in z.get("inquadra", []): p.update({k: q(p[k]) for k in ("da", "a") if k in p})
    for p in z.get("inquadra", []):
        for k in p.get("via", []): k["t"] = q(k["t"])      # una camera che passa per piu' punti senza fermarsi
    if "scossa" in z: z["scossa"] = [[q(x[0])] + x[1:] for x in z["scossa"]]
    for c in z.get("chi", {}).values():
        o = c.get("particelle")
        if o: o.update({k: [q(o[k][0]), o[k][1]] for k in ("nasce", "muore") if k in o}); o.update({"gonfia": [[q(x[0]), x[1]] for x in o["gonfia"]]} if "gonfia" in o else {})
    for c in ("azioni", "facce", "guarda"):
        for n, l in (z.get(c) or {}).items(): z[c][n] = [[q(x[0])] + x[1:] for x in l]
    for n, l in (z.get("va") or {}).items(): z["va"][n] = [[q(x[0]), q(x[1])] + x[2:] for x in l]
    for n, l in (z.get("tiene") or {}).items(): z["tiene"][n] = [x[:2] + [q(y) for y in x[2:4]] + x[4:] for x in l]
    for n, l in (z.get("presenti") or {}).items(): z["presenti"][n] = [[q(y) for y in x] for x in l]
    for c in z.get("cose", []):
        c.update({k: q(c[k]) for k in ("da", "a") if k in c})
        if isinstance((c.get("o") or {}).get("da"), str): c["o"]["da"] = q(c["o"]["da"])
        if "va" in c: c["va"] = [[q(x[0])] + x[1:] for x in c["va"]]
    if z.get("set"): z["set"] = _dentro(z["set"], q, (v or {}).get("battute", {}))      # porte, gol, ruote, spari, bus: i tempi del luogo seguono la voce come tutti gli altri
    if isinstance(z.get("luce"), list): z["luce"] = [[q(x[0])] + x[1:] for x in z["luce"]]
    for c in ("solo", "riempi"):
        if c in z: z[c] = [[q(x[0]), q(x[1])] + x[2:] for x in z[c]]
    z["durata"] = round(s0["a"] - s0["da"] + s0.get("t0", 0), 3); return z


# ------------------------------------------------------------------ voce finta: per vedere la regia prima di registrare
def stima(C):
    """Senza registrazioni: quanto durerebbe ogni battuta (circa 2,7 parole al secondo, piu' le pause della punteggiatura) e una bocca che si muove. Serve solo alla prova muta."""
    fps, B, M, prima = 30, {}, {}, 0.
    for b in C["battute"]:
        P = b["testo"].replace("*", "").split(); passo = [.12 + .052 * len(pul(p)) + (.34 if p.endswith((".", "!", "?")) and i < len(P) - 1 else .2 if p.endswith((",", ";", ":")) else 0) for i, p in enumerate(P)]; k = b.get("ritmo", 1); passo = [x / k for x in passo]
        da = secondo(b["da"], dict(battute=B)) if "da" in b else b["batte"][1] - sum(passo[:next(i for i, p in enumerate(P) if pul(p).startswith(b["batte"][0]))]) if "batte" in b else prima + b.get("dopo", .15); t, W = da, []
        for p, d in zip(P, passo): W.append(dict(p=p, da=round(t, 3), a=round(t + min(d, .12 + .052 * len(pul(p))), 3))); t += d
        prima = W[-1]["a"]; B[b["n"]] = dict(da=round(da, 3), a=round(prima, 3), chi=b.get("chi", "lei"), testo=b["testo"].replace("*", ""), testo_segnato=b["testo"], parole=W, scritta=b.get("scritta"))
    n = int(C["durata"] * fps) + 1
    for b in B.values():
        m = M.setdefault(b["chi"], dict(a=[0] * n, l=[0] * n, e=[0] * n))
        for w in b["parole"]:
            sill = max(1, len(re.findall(r"[aeiouy]+", pul(w["p"])))); L = w["a"] - w["da"]
            for i in range(int(w["da"] * fps), min(n, int(w["a"] * fps) + 1)):
                u = (i / fps - w["da"]) / max(L, .05)
                if 0 <= u <= 1: q = abs(__import__("math").sin(3.14159 * u * sill)); m["a"][i], m["l"][i], m["e"][i] = round(75 * q), round(40 * __import__("math").sin(7 * i)), round(35 + 45 * q)
    return dict(fps=fps, battute=B, bocca=M, finta=True)


# ------------------------------------------------------------------ primo montaggio
def _griglia(t, passo=.25, tira=.11): g = round(t / passo) * passo; return g if abs(g - t) <= tira else t


def cartello(c, da=.35, a=2.6):
    """Luogo e data, come al cinema: ["*ROME*", "44 B.C."]. Sta in alto, livello separato dalla scena."""
    if not c: return []
    c = [c] if isinstance(c, str) else c; out = [dict(testo=c[0], da=da, a=a, y=104, h=36, entra="neon", passo=.12, velo=.5)]
    if len(c) > 1: out.append(dict(testo=c[1], da=da + .3, a=a, y=154, h=20, entra="neon", passo=.1, velo=.5, glow=7))
    return out


def primo_montaggio(C, V):
    """Dal copione (scene con luogo e persone, battute) alla regia: campo largo per capire dove siamo, chi parla in viso, chi ascolta nelle pause, sempre piu' vicino verso la battuta forte.
    I tagli sono agganciati alle battute. E' una base onesta, non la regia finale: poi si ritocca piano per piano."""
    B = V["battute"]; righe = {b["n"]: b for b in C["battute"]}; out, lungo_da = [], -99.
    for k, s in enumerate(C["scene"]):
        da, a = s["da"], s["a"]; L = [n for n, b in B.items() if da - .05 <= b["da"] < a - .05]; gente = list(s.get("chi", {})); P, inizio = [], da - s.get("t0", 0); voci = {(v.get("voce") or n): n for n, v in s.get("chi", {}).items()}
        metti = lambda t, **q: P.append(dict(da=t) | q); fuori = all(B[n]["chi"] not in voci for n in L)
        largo = lambda t: "lungo" if s.get("aperto") and t - lungo_da > 12 else "totale"
        if fuori:      # racconto: la voce non e' di nessuno in scena. Un piano per battuta, dal largo al vicino
            giro = [dict(piano=largo(da), chi="tutti", mossa="gru"), dict(piano="mezza", mossa="avanti", lato=28), dict(piano="primo", lato=-32, mossa="orbita", gradi=16), dict(piano="figura", quota="basso", mossa="avanti", lato=20), dict(piano="primissimo", lato=14)]
            for i, n in enumerate(L): q = dict(giro[i % len(giro)]); q.setdefault("chi", gente[i % len(gente)] if gente else "centro"); metti(0 if i == 0 else f"{n}-0.12", **q)
            if not L: metti(0, piano=largo(da), chi="tutti", mossa="gru")
        else:
            primo = B[L[0]]["da"] - da
            if not (k == 0 and primo < .8) or len(gente) > 2: metti(0, piano=largo(da), chi="tutti", **(dict(mossa="avanti", quanto=.1) if primo > .8 else {}))
            for i, n in enumerate(L):
                b, r = B[n], righe[n]; chi = voci.get(b["chi"]); alt = next((voci[B[x]["chi"]] for x in reversed(L[:i]) if voci.get(B[x]["chi"]) not in (None, chi)), None) or next((g for g in gente if g != chi), None); x = i / max(1, len(L) - 1); dura = b["a"] - b["da"]; noi = r.get("verso") == "noi" or s.get("verso", {}).get(n) == "noi"
                if chi is None: metti(f"{n}-0.12", piano="mezza", chi=alt or gente[0], mossa="avanti"); continue      # una voce fuori campo: si guarda chi la sente
                forte = r.get("forte") or (i == len(L) - 1 and dura < 2.2); piano = "primissimo" if forte and x > .4 else "primo" if x > .3 or noi or forte else "mezza"; t = f"{n}-0.12" if P else 0; q = dict(piano=piano, chi=chi, lato=4 if noi else (24, 34, 18)[i % 3])
                if not P or (P[-1].get("chi"), P[-1].get("piano")) != (chi, piano) or P[-1].get("dietro"):
                    if P and P[-1]["da"] == 0 and len(P) == 1 and primo < .8: t = f"{n}+0.55"      # il campo largo si vede almeno un attimo: la voce comincia sopra
                    if alt and not noi and not forte and i % 3 == 1: q = dict(piano="primo", chi=chi, dietro=alt)      # di quinta, da dietro la spalla di chi ascolta
                    if noi or dura > 2.2: q["mossa"] = "avanti"
                    if forte and r.get("tono_forte", True) and x > .6 and not noi: q["mossa"] = "schianto"
                    metti(t, **q)
                if dura > 3.6 and alt and not noi: m = b["parole"][int(len(b["parole"]) * .55)]; w = pul(m["p"]); metti(f"{n}:{w}", piano="primo", chi=alt, lato=26); metti(f"{n}:{w}+1.0", piano="primo", chi=chi, lato=30)
                dopo = B[L[i + 1]]["da"] if i + 1 < len(L) else a
                if dopo - b["a"] > .75 and alt and not noi and i < len(L) - 1 and voci.get(B[L[i + 1]]["chi"]) == chi: metti(f"{n}>+0.1", piano="primo", chi=alt, lato=28)      # nella pausa si guarda chi ha appena sentito
        if any(p.get("piano") == "lungo" for p in P): lungo_da = da
        if s.get("firma"):      # le inquadrature firma di una rubrica, scritte nel copione: stanno in testa alla scena; un ultimo {"da": tempo} da solo dice da dove riprende il montaggio automatico
            F = s["firma"]; T = [x["da"] for x in F if len(x) == 1]; P = [x for x in F if len(x) > 1] + ([x for x in P if secondo(x["da"], V, inizio) >= secondo(T[-1], V, inizio) - .01] if T else [])
        opz = {"pelle": 2, "calmo": True} | {c: s[c] for c in ("luogo", "luce", "chi", "set", "cose", "azioni", "facce", "guarda", "va", "tiene", "verso", "solo", "sponda", "pelle", "presenti", "vita", "calmo") if c in s} | dict(inquadra=P)
        for n in L:
            if righe[n].get("verso"): opz.setdefault("verso", {})[n] = righe[n]["verso"]
            c = voci.get(B[n]["chi"])
            for campo, dove in (("gesto", "azioni"), ("faccia", "facce")):      # scritti accanto alla battuta nel copione
                if c and righe[n].get(campo): x = righe[n][campo]; opz.setdefault(dove, {}).setdefault(c, []).append([f"{n}-0.15"] + (x if isinstance(x, list) else [x]))
        for g in ("azioni", "facce"):
            for l in opz.get(g, {}).values(): l.sort(key=lambda x: secondo(x[0], V, inizio))
        out.append(dict(n=k + 1, nome="scena", da=da, a=a, **({"t0": s["t0"]} if "t0" in s else {}), titolo=s.get("titolo", f"Scena {k + 1}"), succede=s.get("succede", ""), camera=s.get("camera", ""), luce=s.get("luce_nota", ""), suono=s.get("suono", ""), testi=cartello(s.get("cartello")), opz=opz))
    f = dict(titolo=C["titolo"], stato="PROVA", lingua=C.get("lingua", "en"), scene_js="regista", durata=C["durata"], fps=30, bpm=120, loop=C.get("loop", True), stacco=C.get("stacco", .15)) | {c: C[c] for c in ("idea", "fatto", "testi", "musica", "suono") if c in C} | dict(scene=out)
    return f


def in_parole(f):
    """La regia da leggere: secondo, durata, che piano e di chi."""
    for s in f["scene"]:
        z = risolvi(f, s); I = z.get("inquadra", []); print(f"\n{s['n']}. {s.get('titolo', '')}  {s['da']:g}-{s['a']:g} s  luogo: {z.get('luogo', 'nero')}")
        for i, p in enumerate(I):
            b = I[i + 1]["da"] if i + 1 < len(I) else z["durata"]; chi = p.get("chi", "tutti"); print("   %6.2f  %4.1f s  %-11s %s%s%s%s" % (s["da"] + p["da"], b - p["da"], p.get("piano", "libera"), chi if isinstance(chi, str) else "+".join(map(str, chi)), f" da dietro {p['dietro']}" if p.get("dietro") else "", f", {p['mossa']}" if p.get("mossa") else "", f", {p['quota']}" if p.get("quota") else ""))


if __name__ == "__main__":
    from .film import carica
    film = sys.argv[1]; dove = os.path.join(QUI, "regie", film + ".json")
    if "--leggi" in sys.argv: in_parole(carica(film)); sys.exit()
    C = json.load(open(os.path.join(QUI, "regie", film + "_copione.json"), encoding="utf8")); v = os.path.join(QUI, "regie", film + "_voce.json"); V = json.load(open(v, encoding="utf8")) if os.path.exists(v) else stima(C); f = primo_montaggio(C, V)
    if os.path.exists(dove) and "--rifai" not in sys.argv: dove = dove[:-5] + "_proposta.json"
    json.dump(f, open(dove, "w", encoding="utf8"), ensure_ascii=False, indent=1); print(dove, "- voce:", "stimata, da registrare" if V.get("finta") else "vera"); in_parole(f | dict(_voce=V))

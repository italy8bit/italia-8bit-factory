"""Le rubriche fisse: come sono fatte sta in RUBRICHE.md, le puntate d'esempio in modelli/rubriche/.
  python3 -m manifesto.rubrica                              l'elenco
  python3 -m manifesto.rubrica nuova elevator lift_volta    copia la puntata d'esempio in regie/lift_volta_copione.json: si cambiano battute, persone e cartello
  python3 -m manifesto.rubrica leggi elevator               le battute, una sotto l'altra, coi secondi
  python3 -m manifesto.rubrica controlla                    tutti i modelli si montano, stanno nei tempi, usano nomi che esistono (pochi secondi)
  python3 -m manifesto.rubrica foglio                       png/26_rubriche.png: tre fotogrammi per rubrica"""
import glob, json, os, sys
QUI = os.path.dirname(os.path.abspath(__file__)); DOVE = os.path.join(QUI, "modelli", "rubriche")
PILOTI = {"experts": ("The Experts", "esperti_pisa"), "sportello4": ("Sportello 4", "sportello4_michelangelo")}      # hanno gia' una puntata animata e una regia a mano (regie/<film>_regia.py)


def modelli(): return {os.path.basename(p)[:-5]: json.load(open(p, encoding="utf8")) for p in sorted(glob.glob(os.path.join(DOVE, "*.json")))}


def monta(C):
    """Dal copione al film in memoria, con la voce stimata: serve per provare senza scrivere file."""
    from .regista import primo_montaggio, stima
    V = stima(C); return primo_montaggio(C, V) | dict(_voce=V, _nome=C.get("rubrica") or C["film"])


def leggi(C):
    V = monta(C)["_voce"]["battute"]; print(f"\n{C['titolo']}  ({C['durata']} s, {C['lingua']})\n{C['idea']}\n{C['fatto']}")
    for b in C["battute"]: print("  %5.1f  %-13s %s" % (V[b["n"]]["da"], b["chi"], b["testo"]))


def controlla():
    from .regista import risolvi
    from . import effetti as E, umori as U
    male = 0
    for n, C in modelli().items():
        G = []
        try:
            f = monta(C); [risolvi(f, s) for s in f["scene"]]; B = f["_voce"]["battute"]; fine = max(b["a"] for b in B.values())
            if fine > C["durata"] - .5: G.append(f"la voce finisce a {fine:.1f} s su {C['durata']}")
            if fine < C["durata"] - 6: G.append(f"troppo vuoto in fondo: ultima parola a {fine:.1f} s su {C['durata']}")
            for b in B.values():
                if not any(s["da"] - .05 <= b["da"] and b["a"] <= s["a"] + .3 for s in C["scene"]): G.append(f"\"{b['testo'][:24]}\" a {b['da']:.1f} s scavalca un cambio di scena")
            z = C["suono"]; G += ["suono sconosciuto: " + q[1] for c in ("colpi", "effetti") for q in z.get(c, []) if q[1] not in E.EFFETTI and q[1] not in E.COLPI] + ["umore sconosciuto: " + q["umore"] for q in z.get("musica", []) if q["umore"] not in U.UMORI]
        except Exception as e: G.append(f"{type(e).__name__}: {e}")
        male += bool(G); print("  ok      " if not G else "  GUARDA  ", n, "; ".join(G))
    print("tutte a posto" if not male else f"{male} da guardare"); return male


def fotogrammi(C, secondi):
    from PIL import Image
    from . import film as F, sottotitoli
    from .testi import disegna as scrivi
    from .video import disegna
    f = monta(C); P = sottotitoli.prepara(f); L, M = [], []
    for g in secondi: s = next(s for s in f["scene"] if s["da"] <= g < s["a"]); L.append(dict(file="regista", nome="scena", tempi=[g - s["da"]], opz=F.opzioni(f, s))); M.append((s, g))
    out = []
    for (s, g), (X, _e) in zip(M, disegna(L)): im = X[0][..., :3].copy(); t = g - s["da"]; F.velo(im, s["testi"], t); F.velo(im, sottotitoli.veli(P, g), g); scrivi(im, s["testi"], t, 30); sottotitoli.disegna(im, P, g, 30); F.firma(im); out.append(Image.fromarray(im))
    return out


def foglio(solo=None):
    """Tre fotogrammi per rubrica: l'inizio col cartello, meta', la battuta che chiude."""
    from PIL import Image
    from .npc import largo, riga
    import numpy as np
    from .film import carica
    R = []
    for n, C in modelli().items():
        if solo and n not in solo: continue
        B = monta(C)["_voce"]["battute"]; N = list(B); forti = [b["n"] for b in C["battute"] if b.get("forte")]; R.append((C["_nota"].split('"')[1], fotogrammi(C, [1.9, B[N[len(N) // 2]]["a"] - .1, B[(forti or N)[-1]]["a"] - .1])))
    w, h, m = 180, 320, 10; col = 2; S = np.zeros((((len(R) + col - 1) // col) * (h + 44) + m, col * (3 * (w + 4) + 26) + m, 3), np.uint8); S[:] = (16, 27, 53)
    for i, (t, F) in enumerate(R):
        x, y = m + (i % col) * (3 * (w + 4) + 26), m + (i // col) * (h + 44); a, _ = riga(t, 16); a = np.asarray(a); q = S[y:y + a.shape[0], x:x + a.shape[1]]; q[a.astype(bool) if a.ndim == 2 else a.any(-1)] = (242, 233, 216)
        for j, im in enumerate(F): S[y + 28:y + 28 + h, x + j * (w + 4):x + j * (w + 4) + w] = np.asarray(im.resize((w, h), Image.BOX))
    p = os.path.join(QUI, "png", "26_rubriche.png"); I = Image.fromarray(S); I.resize((I.width * 2, I.height * 2), 0).quantize(96).save(p, optimize=True); print(p, I.size)


if __name__ == "__main__":
    a = sys.argv[1:]; K = modelli()
    if not a:
        for n, (t, f) in PILOTI.items(): print(f"  {n:16} {t}  - pilota animato: {f}")
        for n, C in K.items(): print(f"  {n:16} {C['_nota'].split(chr(34))[1]}  - {C['durata']} s, {C['lingua']}, esempio: {C['titolo']}")
    elif a[0] == "nuova":
        p = os.path.join(QUI, "regie", a[2] + "_copione.json")
        if os.path.exists(p): raise SystemExit(f"{p} esiste gia': scegli un altro nome")
        if a[1] in PILOTI:
            v = PILOTI[a[1]][1]; C = json.load(open(os.path.join(QUI, "regie", v + "_copione.json"), encoding="utf8")); C["battute"] = [{k: x for k, x in b.items() if k != "prova"} for b in C["battute"]]; r = os.path.join(QUI, "regie", a[2] + "_regia.py"); t = open(os.path.join(QUI, "regie", v + "_regia.py"), encoding="utf8").read().replace(v, a[2]); open(r, "w", encoding="utf8").write(t); print(r, "- la regia del pilota, da ritoccare dove cita le parole delle battute")
        else: C = {k: v for k, v in K[a[1]].items() if k != "_nota"}
        json.dump(C | dict(film=a[2]), open(p, "w", encoding="utf8"), ensure_ascii=False, indent=1); print(p)
    elif a[0] == "leggi": [leggi(K[n]) for n in a[1:] or K]
    elif a[0] == "controlla": sys.exit(controlla())
    elif a[0] == "foglio": foglio(a[1:] or None)

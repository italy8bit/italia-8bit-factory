"""Tutti i controlli di un film, in ordine, con un esito solo.
Uso: python3 -m manifesto.verifica <film>               la regia, prima di disegnare (pochi secondi): tempi, piani, scritte, nomi, visi coperti
     python3 -m manifesto.verifica <film> --video [file.mp4]     anche il video montato: formato, volume, schiocchi, silenzi, tremolii, loop, peso, prova telefono
BLOCCA = da correggere prima di far vedere; GUARDA = puo' andare, ma va guardato."""
from __future__ import annotations
import json, os, re, subprocess, sys, tempfile
import numpy as np
from . import film as FILM, sottotitoli, suono as S
from .regista import risolvi
from .video import disegna, QUI
ESITI = []


def di(ok, testo, blocca=False): ESITI.append((bool(ok), blocca)); print(("  ok      " if ok else "  BLOCCA  " if blocca else "  GUARDA  ") + testo)


# ------------------------------------------------------------------ la regia
def regia(f, nome):
    print("\nREGIA"); D = f["durata"]; Q = f["scene"]; V = f.get("_voce") or {}; B = V.get("battute", {})
    di(abs(Q[0]["da"]) < 1e-6 and abs(Q[-1]["a"] - D) < 1e-6 and all(abs(a["a"] - b["da"]) < 1e-6 for a, b in zip(Q, Q[1:])), f"le scene coprono esattamente 0-{D:g} s", True)
    di(D in (30, 60, 90, 300, 600, 900) or f.get("stato", "").startswith("PROVA"), f"durata {D:g} s (verticali 30, 60, 90)")
    P = []
    for s in Q:
        if f["scene_js"] != "regista": P.append((s["da"], s["a"], "?", "?", s["n"])); continue
        try: z = risolvi(f, s)
        except ValueError as e: di(False, f"scena {s['n']}: {e}", True); continue
        I = z.get("inquadra") or [dict(da=0)]; t0 = s["da"] - s.get("t0", 0)
        for i, p in enumerate(I): a = I[i + 1]["da"] + t0 if i + 1 < len(I) else s["a"]; P.append((max(s["da"], p["da"] + t0), a, p.get("piano", "libera"), str(p.get("chi")), s["n"]))
        di(all(x["da"] < y["da"] for x, y in zip(I, I[1:])), f"scena {s['n']}: i piani sono in ordine di tempo", True)
    fini = {s["n"]: s["a"] for s in Q}; P = [(b, min(a, fini[p[-1]]), *p) for b, a, *p in P if b < fini[p[-1]]]
    d = [a - b for b, a, *_ in P]; corti = [f"{b:.1f} s" for b, a, *_ in P if a - b < .6]; lunghi = [f"{b:.1f} s ({a - b:.1f})" for b, a, *_ in P if a - b > 6]
    print(f"          {len(P)} piani, durata media {np.mean(d):.1f} s"); di(not corti, "nessun piano sotto 0,6 s" + (": " + ", ".join(corti) if corti else "")); f["scene_js"] == "regista" and di(not lunghi, "nessun piano oltre 6 s" + (": " + ", ".join(lunghi) if lunghi else ""))
    uguali = [f"{y[0]:.1f} s" for x, y in zip(P, P[1:]) if x[2:4] == y[2:4] != ("?", "?") and x[4] == y[4] and x[2] != "libera"]; di(not uguali, "mai due volte di fila lo stesso piano della stessa persona" + (": " + ", ".join(uguali) if uguali else ""))
    if not B: return
    L = sorted(B.values(), key=lambda b: b["da"]); di(not V.get("finta"), "la voce e' registrata" + (" (adesso e' solo stimata)" if V.get("finta") else "")); di(L[0]["da"] < 1.5, f"la prima parola arriva a {L[0]['da']:.1f} s"); di(D - L[-1]["a"] < 3 or not f.get("loop"), f"il finale non resta vuoto ({D - L[-1]['a']:.1f} s dopo l'ultima battuta)"); di(L[-1]["a"] < D + .01, f"l'ultima battuta finisce a {L[-1]['a']:.1f} s su {D:g}", True)
    sopra = [f"{x['testo'][:18]}/{y['testo'][:18]}" for x, y in zip(L, L[1:]) if y["da"] < x["a"] - .12]; di(not sopra, "nessuno parla sopra un altro" + (": " + "; ".join(sopra) if sopra else ""))
    vuoti = [f"{x['a']:.1f}-{y['da']:.1f} s" for x, y in zip(L, L[1:]) if y["da"] - x["a"] > 3.5]; di(not vuoti, "nessun vuoto di voce oltre 3,5 s" + (": " + ", ".join(vuoti) if vuoti else ""))
    # le scritte
    svelte, fuori, senza = [], [], [n for n, b in B.items() if not b.get("scritta") and f["scene_js"] != "regista"]
    for b, ps in sottotitoli.prepara(f):
        for via in sorted({q["via"] for q in ps}):
            g = [q for q in ps if q["via"] == via]; sec = via - min(q["da"] for q in g); car = sum(len(q["p"]) for q in g) + len(g)
            if car / max(sec, .05) > 24: svelte.append(f"{g[0]['da']:.1f} s \"{' '.join(q['p'] for q in g)}\"")
            if min(q["y"] for q in g) < 96 or max(q["y"] + q["h"] for q in g) > 512: fuori.append(f"{g[0]['da']:.1f} s")
    from . import effetti as EF, umori as UM; z = f.get("suono") or {}; M = [q["umore"] for q in z.get("musica") or [] if q["umore"] not in UM.UMORI] + [q[1] for c in ("colpi", "effetti") for q in z.get(c) or [] if q[1] not in EF.EFFETTI and q[1] not in EF.COLPI]
    di(not M, "tutti i suoni della regia esistono" + (": non trovo " + ", ".join(M) if M else ""), True)
    di(not senza, "ogni battuta ha la sua scritta" + (": manca " + ", ".join(senza) if senza else "")); di(not svelte, "le scritte si leggono (meno di 24 lettere al secondo)" + (": " + "; ".join(svelte) if svelte else "")); di(not fuori, "le scritte stanno nella zona sicura" + (": " + ", ".join(fuori) if fuori else ""), True)


def proietta(p, c):
    """Un punto del mondo -> (x, y) sul fotogramma 360x640 e quanti pixel fa un metro li'. c = la camera della scena."""
    pos, g = np.array(c["pos"], float), np.array(c["guarda"], float); a = g - pos; a /= np.linalg.norm(a); d = np.cross(a, [0, 1, 0]); d /= np.linalg.norm(d); s = np.cross(d, a); r = np.radians(c.get("rullio") or 0); v = np.array(p, float) - pos; z = v @ a
    if z < .1: return np.array([-9999., -9999.]), 1.
    k = 320 / np.tan(np.radians(c["fov"] / 2)) / z; x, y = v @ d * k, v @ s * k; return np.array([180 + x * np.cos(r) - y * np.sin(r), 320 - x * np.sin(r) - y * np.cos(r)]), k


def visi(f):
    """Dove stanno le facce, due volte al secondo, in piccolo: la scritta non deve coprire gli occhi e chi parla si deve vedere."""
    if f["scene_js"] != "regista": return
    lavori, dove = [], []
    for s in f["scene"]:
        T = list(np.arange(s["da"] + .2, s["a"], .5)); lavori.append(dict(file="regista", nome=s["nome"], w=72, h=128, tempi=[s.get("t0", 0) + t - s["da"] for t in T], opz=FILM.opzioni(f, s))); dove.append((s, T))
    R = disegna(lavori, processi=4, grezzi=True); W = sottotitoli.prepara(f); coperti, persi, vuoti = [], [], []; B = (f.get("_voce") or {}).get("battute", {})
    for (s, T), (F, X) in zip(dove, R):
        chi = {(v.get("voce") or n): n for n, v in (s.get("opz") or {}).get("chi", {}).items()}
        for t, x, im in zip(T, X, F):
            G = [(g["nome"], *(lambda p, k: (p, k * g.get("scala", 1)))(*proietta(np.array(g.get("occhi") or np.array(g["testa"]) + [0, .30, 0]), x["camera"]))) for g in x["gente"] if g.get("testa") and g.get("vis")]; dentro = [(n, p, k) for n, p, k in G if -10 < p[0] < 370 and 0 < p[1] < 640]      # gli occhi veri; per chi non ce li ha, .30 sopra il collo
            if im[..., :3].std() < 6: vuoti.append(f"{t:.1f}")
            for _b, ps in W:
                g = [q for q in ps if q["da"] <= t < q["via"]]
                if not g: continue
                y0, y1 = min(q["y"] for q in g), max(q["y"] + q["h"] for q in g)
                for n, p, k in dentro:
                    r = .13 * k      # dagli occhi in su e in giu' quanto non si deve coprire: gli occhi, non il mento
                    if k > 60 and y0 < p[1] + r * .5 and y1 > p[1] - r * .7 and min(q["x"] - q.get("largo", 60) / 2 for q in g) < p[0] + r and max(q["x"] + q.get("largo", 60) / 2 for q in g) > p[0] - r: coperti.append(f"{t:.1f} s ({n})")
            for b in B.values():
                if b["da"] + .3 < t < b["a"] - .2 and b["chi"] in chi and len(G) and not any(n == chi[b["chi"]] or n == (s["opz"]["chi"][chi[b["chi"]]] or {}).get("attore") for n, *_p in dentro) and b["a"] - b["da"] > 1.2: persi.append(f"{t:.1f} s")
    di(not coperti, "nessuna scritta copre gli occhi" + (": " + ", ".join(coperti[:8]) if coperti else "")); di(len(persi) < 3, "chi parla si vede" + (": non si vede a " + ", ".join(persi[:8]) if persi else "")); di(not vuoti, "nessun fotogramma vuoto" + (": " + ", ".join(vuoti[:8]) if vuoti else ""), True)


# ------------------------------------------------------------------ il video
def leggi_audio(p): y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], capture_output=True, check=True).stdout, "<f4"); return y.reshape(-1, 2).astype(float)


def audio(f, p):
    print("\nAUDIO"); L, P = S.misura(p); y = leggi_audio(p); m = y.mean(1); db = lambda v: 10 * np.log10(np.mean(v ** 2) + 1e-12); di(abs(L + 14) <= 1, f"volume {L:.1f} LUFS (-14, piu' o meno 1)", True); di(P <= -1.5, f"picco reale {P:.1f} dBTP (al massimo -1,5)", True)
    di(abs(db(y[:, 0]) - db(y[:, 1])) < 1.5, f"destra e sinistra pari ({db(y[:, 0]) - db(y[:, 1]):+.1f} dB)"); di(db(m) - db((y[:, 0] - y[:, 1]) / 2) > 3, "col telefono in mono non sparisce niente")
    d = np.abs(np.diff(m, 2)); k = np.ones(144) / 144; loc = np.convolve(d, k, "same"); c = np.where((d / (loc + 1e-4) > 18) & (d > .05))[0] / 48000; c = c[np.insert(np.diff(c) > .02, 0, True)] if len(c) else c; di(len(c) == 0, "nessuno schiocco (se c'e' un colpo secco voluto va bene)" + (": " + ", ".join(f"{x:.2f} s" for x in c[:8]) if len(c) else ""))
    n = len(m) // 2400; e = 10 * np.log10((m[:n * 2400].reshape(n, 2400) ** 2).mean(1) + 1e-12); z = np.where(e < -75)[0] / 20; di(len(z) <= 2, "nessun buco di silenzio totale" + (": " + ", ".join(f"{x:.1f} s" for x in z[:8]) if len(z) > 2 else ""))
    if f.get("suono") is not None or not os.path.exists(os.path.join(QUI, "regie", (f.get("musica") or f["_nome"]) + "_musica.py")):
        from .partitura import banco
        P_, a, lv = banco(f, f["_nome"])
        if not (f.get("_voce") or {}).get("finta", True): mu, ef = S.rms(P_["musica"], a) - lv, S.rms(P_["effetti"], a) - lv; di(mu < -12, f"mentre si parla la musica sta {mu:.0f} dB sotto la voce", True); di(ef < mu, f"e gli effetti {ef:.0f} dB sotto, piu' giu' della musica")


def video(f, p):
    print("\nVIDEO"); j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p], capture_output=True, text=True, check=True).stdout); v = next(s for s in j["streams"] if s["codec_type"] == "video"); peso = int(j["format"]["size"]) / 1e6; d = float(j["format"]["duration"])
    w, h = v["width"], v["height"]; di(v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" and v["r_frame_rate"] == "30/1", f"H.264 yuv420p a 30 fotogrammi ({w}x{h})", True); di(w * 16 == h * 9 or w * 9 == h * 16, "formato 9:16 o 16:9", True); di(abs(d - f["durata"]) < .06, f"dura {d:.2f} s", True); di(any(s["codec_type"] == "audio" for s in j["streams"]), "ha l'audio", True); di(peso < 250, f"pesa {peso:.0f} MB")
    a, b = (360, 640) if h > w else (640, 360); F = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale={a}:{b}:flags=neighbor,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(-1, b, a); n = len(F)
    G = F[:, ::2, ::2].astype(np.int16); q = np.array([0.] + [((np.abs(G[i] - G[i + 2]) < 10) & (np.abs(G[i + 1] - G[i]) > 36)).mean() for i in range(n - 2)] + [0.]); trem = [i / 30 for i in range(1, n - 1) if q[i] > .02 and q[i] > 3 * np.median(q[max(0, i - 4):i + 5])]
    di(not trem, "nessun fotogramma che lampeggia (uno zoom rapido voluto va bene)" + (": " + ", ".join(f"{x:.2f} s" for x in trem[:8]) if trem else ""))      # solo picchi isolati: nel movimento i puntini si alternano sempre un poco
    moto = np.array([np.abs(F[i + 1, ::3, ::3].astype(np.int16) - F[i, ::3, ::3]).mean() for i in range(n - 1)]); fermo = lungo = 0
    for x in moto: fermo = fermo + 1 if x < .12 else 0; lungo = max(lungo, fermo)
    di(lungo < 30, f"l'immagine non si ferma mai piu' di {lungo / 30:.1f} s"); 
    if f.get("loop"): q = np.abs(F[-1].astype(int) - F[0]).mean(); di(q < 6, f"loop: ultimo e primo fotogramma vicini ({q:.1f}, obiettivo sotto 6)")
    # come lo restituisce un social: piccolo e molto compresso
    t = tempfile.mktemp(suffix=".mp4"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(f["durata"] / 3), "-t", "6", "-i", p, "-vf", f"scale={a * 2}:{b * 2}", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "1500k", "-an", t], check=True); r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(f["durata"] / 3), "-t", "6", "-i", p, "-i", t, "-lavfi", f"[0:v]scale={a * 2}:{b * 2}[x];[x][1:v]ssim", "-f", "null", "-"], capture_output=True, text=True).stderr; os.remove(t); q = float(re.findall(r"All:([\d.]+)", r)[-1]); di(q > .80, f"compresso come sui social resta leggibile (somiglianza {q:.2f}, obiettivo sopra 0,80)")


def doppioni():
    """Due elementi con lo stesso nome in due file: il browser li fa sparire tutti e due senza dirlo."""
    d = os.path.join(QUI, "js", "elementi"); N = {}
    for x in sorted(os.listdir(d)):
        for n in re.findall(r"(?m)^export (?:async )?(?:function|const|let|class) (\w+)", open(os.path.join(d, x), encoding="utf8").read()): N.setdefault(n, []).append(x)
    q = {n: v for n, v in N.items() if len(v) > 1}; di(not q, "nessun elemento con lo stesso nome in due file" + (f": {q}" if q else ""), True)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; nome = a[0]; f = FILM.carica(nome); f["_nome"] = nome; regia(f, nome); doppioni(); visi(f)
    if "--video" in sys.argv:
        c = [a[1]] if len(a) > 1 else [os.path.join(QUI, "clip", nome + x + ".mp4") for x in ("", "_prova")]; p = next((x for x in c if os.path.exists(x)), None)
        if p: print("\nfile: " + p); video(f, p); audio(f, p)
        else: di(False, "il video non c'e' ancora", True)
    m = [b for ok, b in ESITI if not ok]; print(f"\nESITO: " + ("DA CORREGGERE" if any(m) else "PRONTO" + (f", con {len(m)} cose da guardare" if m else "")) + f"  ({sum(o for o, _ in ESITI)} controlli su {len(ESITI)} a posto)"); sys.exit(1 if any(m) else 0)

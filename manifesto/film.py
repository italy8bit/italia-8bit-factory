"""Montatore di Manifesto: legge la regia (regie/<nome>.json: scene, camera, luce, testi, tempi) e fa il video.
Uso: python3 -m manifesto.film caffe_sospeso [--bozza] [--prova] [--scene 1,4] [--muto] [--esci file.mp4]
  --bozza = disegno piccolo e veloce, 10 fotogrammi al secondo; --prova = la prova animata da far vedere (720x1280, file leggero); senza niente = il render completo.
I fotogrammi 3D restano in una cartella temporanea: cambiare testi, musica o colori (colori.py) non li ridisegna."""
from __future__ import annotations
import argparse, hashlib, itertools, json, os, re, subprocess, tempfile, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from . import colori, sottotitoli
from .video import disegna, QUI
from .testi import disegna as scrivi_testi
from .base import bayer
W, H = 360, 640
CACHE = os.environ.get("MANIFESTO_CACHE") or os.path.join(tempfile.gettempdir(), "manifesto_film")


def carica(nome):
    """La regia; se il film ha una voce (regie/<nome>_voce.json, fatta da voce.py) la attacca in f["_voce"]."""
    f = json.load(open(os.path.join(QUI, "regie", nome + ".json"), encoding="utf8")); v = os.path.join(QUI, "regie", nome + "_voce.json")
    if os.path.exists(v): f["_voce"] = json.load(open(v, encoding="utf8"))
    elif os.path.exists(c := os.path.join(QUI, "regie", nome + "_copione.json")): from .regista import stima; f["_voce"] = stima(json.load(open(c, encoding="utf8")))      # niente registrazioni: tempi stimati, per la prova muta
    return f


def opzioni(f, s):
    """Quello che la scena deve sapere: le opzioni scritte nella regia ("opz") e la voce, cioe' le battute vicine e la bocca di chi parla nei suoi secondi."""
    v = f.get("_voce"); z = s.get("opz") or {}
    if f["scene_js"] == "regista": from .regista import risolvi; z = risolvi(f, s)      # la regia senza codice: "03:peach" diventa un numero
    if not v: return z
    k = v["fps"]; i0, i1 = max(0, round(s["da"] * k) - 3), round(s["a"] * k) + 3
    if "come" in s and f["scene_js"] == "regista": s = next(x for x in f["scene"] if x["n"] == s["come"])      # la ripresa che chiude il giro vede le stesse battute della scena che copia: cosi' l'ultimo fotogramma continua nel primo
    return z | dict(da=round(s["da"] - s.get("t0", 0), 4), voce=dict(fps=k, battute={n: {c: b[c] for c in ("da", "a", "chi", "parole")} for n, b in v["battute"].items() if b["a"] > s["da"] - .6 and b["da"] < s["a"] + .6}, bocca={c: dict(i=i0, a=b["a"][i0:i1], l=b["l"][i0:i1], e=b["e"][i0:i1]) for c, b in v["bocca"].items()}))


def _legge(*p): return re.sub(r"(?m)^\s*//.*\n", "", open(os.path.join(QUI, *p), encoding="utf8").read())      # senza le righe di commento


def _luogo(nome, vita):
    """Il file di un luogo e tutti gli aiutanti da cui prende pezzi (_fuori.js, _mettere.js, _folla.js, scene...), uno dentro l'altro; la gente di sfondo solo se la scena la chiede."""
    visti, coda, tutto = set(), [("js", "luoghi", nome + ".js"), ("js", "luoghi", "_base.js")] + ([("js", "vita.js"), ("js", "luoghi", "_vita.js")] if vita else []), ""
    while coda:
        x = coda.pop(0)
        if x in visti: continue
        visti.add(x); t = _legge(*x); tutto += t; coda += [(*x[:-1], y) for y in re.findall(r"from '\./(\w+\.js)'", t)] + [("scene", y) for y in re.findall(r"from '/scene/(\w+\.js)'", t)]
    return tutto


def impronta(f, s):
    """Cambia solo se cambia qualcosa che questa scena usa: il motore, gli elementi che chiama (E.nome) o il suo pezzo di file. I commenti non contano."""
    testa, _x, corpo = _legge("scene", f["scene_js"] + ".js").partition("export const scene = {"); mio = testa + {b.split(":")[0].strip(): b for b in re.split(r"(?m)^  (?=\w+: \{ durata)", corpo)}.get(s["nome"], corpo)
    el = {x: _legge("js", "elementi", x) for x in sorted(os.listdir(os.path.join(QUI, "js", "elementi"))) if x.endswith(".js") and x != "tutti.js"}; nomi = set(re.findall(r"\bE\.(\w+)", mio))
    if f["scene_js"] == "regista":
        q = opzioni(f, s); posto = _luogo(q.get("luogo", "nero"), q.get("vita")); mio += posto + _legge("js", "inquadra.js"); chiesti = set(re.findall(r"\w+", json.dumps({k: v for k, v in q.items() if k != "voce"}))); nomi |= {"attore", "gente", "persona", "recita", "FACCE", "COSTUMI", "prendi"} | set(re.findall(r"\bE\.(\w+)", posto)) | chiesti      # qui i pezzi si chiamano per nome nella regia
        S = json.load(open(os.path.join(QUI, "js", "compagnia.json"), encoding="utf8")); mio += json.dumps({n: [v["aspetto"], v["gesto"], v["faccia"]] for n, v in S.items() if n in chiesti or q.get("vita")}, sort_keys=True)      # l'aspetto dei personaggi in scena: correggere un testo della scheda non ridisegna niente
    usati = [x for x, t in el.items() if nomi & set(re.findall(r"(?m)^export (?:function|const) (\w+)", t))]
    for x in usati: usati += [q for q in re.findall(r"from '\./(\w+\.js)'", el[x]) if q not in usati]      # anche i file da cui questi prendono pezzi
    z = opzioni(f, s); voce = [_legge("js", "voce.js"), json.dumps(z, sort_keys=True)] if z else []
    return hashlib.md5("".join([mio] + [_legge("js", x) for x in ("disegno.js", "forme.js", "palco.js")] + [el[x] for x in sorted(set(usati))] + voce).encode()).hexdigest()[:10]


def mosso(F, i, colonne=False):
    """Scie di velocita' come nei fumetti: ogni riga (o colonna) di 2 pixel viene da un istante diverso dello stesso fotogramma. Nessun colore nuovo, bordi netti."""
    n, h, w = F.shape[:3]; r = np.random.default_rng(1000 + i); lato = w if colonne else h; k = r.integers(0, n, lato // 2 + 1).repeat(2)[:lato]; j = np.arange(lato)
    return F[k, :, j].swapaxes(0, 1) if colonne else F[k, j]


def ricco(f):
    """[PROPOSTA] Film con Alex sfumato ("ricco": 1 nelle opzioni di una scena): la scena si disegna a 540x960, i testi restano sulla griglia 360x640 di tutti gli altri film."""
    return any((s.get("opz") or {}).get("ricco") for s in f["scene"])


def strati(img, scrivi=None):
    """Un fotogramma dei film "ricchi": scena x2 e testi x3 sommati a 1080x1920.
    I testi si disegnano su nero e su bianco: dalla differenza si sa quanto coprono (vale anche per il velo scuro dietro alle parole)."""
    img = img.repeat(2, 0).repeat(2, 1)
    if not scrivi: return img
    n, b = (np.full((H, W, 3), v, np.uint8) for v in (0, 255))
    for z in (n, b): scrivi(z)
    k = (b.astype(int) - n).max(-1); y, x = np.nonzero(k < 255)
    if len(y): a, e, c, d = y.min(), y.max() + 1, x.min(), x.max() + 1; g = lambda v: v[a:e, c:d].repeat(3, 0).repeat(3, 1); q = img[a * 3:e * 3, c * 3:d * 3]; q[:] = np.clip(np.round(q * (g(k)[..., None] / 255.) + g(n)), 0, 255)
    return img


def fotogrammi(f, quali=None, passo=1, w=W, h=H, processi=4, scie=8):
    """Disegna le scene (o le rilegge). Torna {n: array (fotogrammi, h, w, 3)}, letti dal disco quando servono: anche un film di dieci minuti sta in memoria. Con "mosso": [da, a] nella regia quei secondi hanno le scie."""
    os.makedirs(CACHE, exist_ok=True); out, fare = {}, []; can = 4 if ricco(f) else 3
    for s in f["scene"]:
        if quali and s["n"] not in quali: continue
        n0, n1 = round(s["da"] * f["fps"]), round(s["a"] * f["fps"]); T = [s.get("t0", 0) + (i - n0) / f["fps"] for i in range(n0, n1, passo)]; mo = s.get("mosso") if passo == 1 else None; p = os.path.join(CACHE, f"{f['scene_js']}_{impronta(f, s)}_{s['n']}_{w}_{passo}{'_m%g_%g' % tuple(mo[:2]) if mo else ''}.npy")
        if os.path.exists(p): out[s["n"]] = np.load(p, mmap_mode="r"); continue
        P = [scie if mo and mo[0] <= i / f["fps"] < mo[1] else 1 for i in range(len(T))]; fare.append((s, T, p, P, [t + (.9 / f["fps"] * ((k + .5) / q - .5) if q > 1 else 0) for t, q in zip(T, P) for k in range(q)]))
    if fare:
        t = time.time(); gruppi = [[]]
        for x in fare:      # poche scene per volta: i fotogrammi di un film lungo, tutti insieme, non stanno in memoria
            if gruppi[-1] and sum(len(y[4]) for y in gruppi[-1]) + len(x[4]) > 1200: gruppi.append([])
            gruppi[-1].append(x)
        for i, g in enumerate(gruppi):
            R = disegna([dict(file=f["scene_js"], nome=s["nome"], w=w, h=h, tempi=J, opz=opzioni(f, s)) for s, _t, _p, _q, J in g], processi=processi, grezzi=True)
            for s, _t, p, P, _j in g: F = R.pop(0)[0]; q = np.concatenate([[0], np.cumsum(P)]); np.save(p, np.stack([F[a, ..., :can] if b - a == 1 else mosso(F[a:b, ..., :can], i) for i, (a, b) in enumerate(zip(q[:-1], q[1:]))])); out[s["n"]] = np.load(p, mmap_mode="r")
            if len(gruppi) > 1: print(f"  parte {i + 1} di {len(gruppi)}: {time.time() - t:.0f} s", flush=True)
        print(f"disegnati {sum(len(x[4]) for x in fare)} fotogrammi in {time.time() - t:.0f} s", flush=True)
    return out


def _vicino(m, r):
    """Quanti pixel accesi ci sono attorno a ogni pixel (media in un quadrato di lato 2r+1)."""
    h, w = m.shape; s = np.pad(m.astype(np.float32).cumsum(0).cumsum(1), ((1, 0), (1, 0))); y, x = np.arange(h), np.arange(w); y0, y1, x0, x1 = np.maximum(y - r, 0), np.minimum(y + r + 1, h), np.maximum(x - r, 0), np.minimum(x + r + 1, w)
    return (s[y1][:, x1] - s[y0][:, x1] - s[y1][:, x0] + s[y0][:, x0]) / ((y1 - y0)[:, None] * (x1 - x0)[None])


def stabilizza(fr, giro):
    """Toglie i pixel che lampeggiano per un solo fotogramma (A, B, A), ma solo dove l'immagine e' quasi ferma.
    Dove c'e' movimento vero non tocca niente: un contorno sottile passa su un pixel per un fotogramma solo e, filtrandolo, si spezzerebbe."""
    n = len(fr); out = fr.copy()
    for i in range(n):
        if not giro and i in (0, n - 1): continue
        a, b, c = fr[i - 1], fr[i], fr[(i + 1) % n]; u = (a == c).all(-1); m = u & (a != b).any(-1)
        if m.any(): m &= (_vicino(~u, 7) < .06) & (_vicino(~u, 30) < .05)      # quasi fermo sia da vicino sia in un'area larga: chi corre veloce esce dal quadrato piccolo
        out[i][m] = a[m]
    return out


def velo(img, voci, t):
    """Ombra a puntini dietro al testo: si legge anche sopra una scena piena. Entra ed esce insieme alle parole."""
    h, w = img.shape[:2]; K = np.zeros(h)
    for v in voci:
        if not v.get("velo") or not (v["da"] - .1 <= t < v["a"] + .2): continue
        u = min(1, (t - v["da"] + .1) / .25, (v["a"] + .2 - t) / .2); y = np.arange(h); d = np.maximum(np.maximum(v["y"] - 6 - y, y - (v["y"] + v["h"] + 8)), 0); K = np.maximum(K, v["velo"] * u * np.clip(1 - d / 46, 0, 1) ** 1.2)
    if K.max() <= 0: return
    b = bayer(h, w); q = K[:, None] > b * .98 + .01; img[q] = np.round(img[q] * .30 + colori.ORA.velo * .55).astype(np.uint8)


def caldo(img, t, c):
    """L'aria che trema a mezzogiorno: ogni riga scivola di un pixel o due. Nessun colore nuovo. c = [quanti pixel, da, a] in secondi della scena."""
    k = c[0] * max(0, min(1, (t - c[1]) / .3 + 1e-6, (c[2] - t) / .3)); h, w = img.shape[:2]; y = np.arange(h); d = np.round(k * (.65 * np.sin(y * .10 + t * 4.2) + .35 * np.sin(y * .037 - t * 2.3))).astype(int)
    return img[y[:, None], np.clip(np.arange(w) + d[:, None], 0, w - 1)] if k > 0 else img


def varco(prima, dopo, u, c):
    """Si passa da una scena all'altra attraversandola: quella vecchia si avvita attorno a un punto e da li' si apre quella nuova. u da 0 a 1; c = {"centro": [x, y], "colore": famiglia del bordo}. Gli stessi pixel, spostati: nessun ingrandimento."""
    h, w = dopo.shape[:2]; cx, cy = c.get("centro", [w // 2, h // 2]); y, x = np.mgrid[:h, :w]; dx, dy = x - cx, y - cy; r = np.hypot(dx, dy); fuori = float(np.hypot(max(cx, w - cx), max(cy, h - cy))) + 16; R = c.get("parte", 10) + (fuori - c.get("parte", 10)) * u ** 1.5
    k = c.get("giro", 1.5) * (.25 + u) * np.clip(1 - (r - R) / 330, 0, 1) ** 2; ca, sa = np.cos(k), np.sin(k); img = prima[np.clip(np.round(cy + dx * sa + dy * ca).astype(int), 0, h - 1), np.clip(np.round(cx + dx * ca - dy * sa).astype(int), 0, w - 1)].copy()
    S = colori.ORA.scala; T = S[{"verde": 1, "bianco": 2, "rosso": 3, "azzurro": 4}[c.get("colore", "bianco")]]; b = bayer(h, w); g = 1 - (r - R) / 26; img[(g > b) & (r > R)] = T[3]; img[(g - .4 > b * .7) & (r > R)] = T[5]; img[(r > R - 3) & (r <= R)] = S[2][6]; d = r <= R - 3; img[d] = dopo[d]; return img


def monta(f, F, passo=1, testi=True):
    """Testi e firma sopra le scene. Torna la lista dei fotogrammi nativi in ordine."""
    return list(scorre(f, F, passo, testi))      # un film "ricco" pesa 6 MB a fotogramma: per quelli lunghi usare scorre()


def scorre(f, F, passo=1, testi=True):
    """Come monta, ma un fotogramma per volta: in memoria c'e' solo la scena che passa."""
    pronte = sottotitoli.prepara(f); coda = None; due = ricco(f)
    for s in f["scene"]:
        if s["n"] not in F: continue
        fr = colori.ORA.scambia(F[s["n"]])[..., :3]; fr = stabilizza(fr, False) if passo == 1 else fr.copy(); prima, coda = coda, fr[-1].copy(); vc = s.get("varco")
        for i in range(len(fr)):
            t = i * passo / f["fps"]; img = fr[i]
            if vc and prima is not None and t < vc["dura"] - 1e-6: img[:] = varco(prima, img, (t + 1 / f["fps"]) / (vc["dura"] + 1 / f["fps"]), vc)
            if s.get("caldo"): img[:] = caldo(img, t, s["caldo"])
            if due and img.shape[1] == W * 3 // 2: yield strati(img, (lambda z: scrive(f, s, pronte, t, z)) if testi else None); continue
            if testi and img.shape[1] == W: scrive(f, s, pronte, t, img)
            yield img


def scrive(f, s, pronte, t, img):
    """Tutto quello che e' scritto sopra la scena: velo, titoli, sottotitoli, firma. t = secondi dall'inizio della scena."""
    velo(img, s.get("testi", []), t); T = s["da"] + t
    if pronte: velo(img, sottotitoli.veli(pronte, T), T)
    scrivi_testi(img, s.get("testi", []), t, f["fps"]); sottotitoli.disegna(img, pronte, T, f["fps"]); firma(img)


def firma(img):
    from .font import scrivi
    scrivi(img, "@8BITITALY", 12, 616, 10, 2, 2, glow=0, contorno=1)


def esporta(fr, path, fps, audio=None, crf=21, lato=1080, preset="medium"):      # 21: circa 65 MB per 30 s; i puntini del dithering pesano molto
    """fr = una lista di fotogrammi o la fila che esce da scorre()."""
    fr = iter(fr); primo = next(fr); h, w = primo.shape[:2]; k = lato // w; cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-"] + (["-i", audio] if audio else [])
    cmd += ["-vf", f"scale={w * k}:{h * k}:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
    cmd += (["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest"] if audio else []) + ["-movflags", "+faststart", path]; os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for x in itertools.chain([primo], fr): p.stdin.write(x.tobytes())
    p.stdin.close(); assert p.wait() == 0; return path


class Assaggio:
    """Lascia passare i fotogrammi, li conta e ne tiene uno ogni tanto per il foglio di contatto."""
    def __init__(s, fr, ogni): s.fr, s.ogni, s.tenuti, s.n = fr, ogni, [], 0
    def __iter__(s):
        for x in s.fr:
            if s.n % s.ogni == 0: s.tenuti.append(x.copy())
            s.n += 1; yield x


def contatto(fr, path, ogni, col=10):
    s = [x[::3, ::3] if x.shape[1] == W * 3 else x for x in fr[::ogni]]; s += [np.zeros_like(s[0])] * (-len(s) % col); Image.fromarray(np.vstack([np.hstack(s[i:i + col]) for i in range(0, len(s), col)])).save(path, optimize=True); return path


def _colonna(film):
    from .suono import colonna
    return colonna(carica(film), os.path.join(CACHE, film + ".wav"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("film"); ap.add_argument("--bozza", action="store_true"); ap.add_argument("--scene"); ap.add_argument("--muto", action="store_true"); ap.add_argument("--esci"); ap.add_argument("--processi", type=int, default=4); ap.add_argument("--crf", type=int, default=21); ap.add_argument("--prova", action="store_true", help="prova animata: solo un file leggero 720x1280, da guardare prima del render completo"); a = ap.parse_args()
    f = carica(a.film); quali = [int(x) for x in a.scene.split(",")] if a.scene else None; passo = 3 if a.bozza else 1; w, h = (W // 2, H // 2) if a.bozza else (W * 3 // 2, H * 3 // 2) if ricco(f) else (W, H)
    lavori = ProcessPoolExecutor(1); audio = None if a.muto or quali else lavori.submit(_colonna, a.film)      # la musica si suona mentre si monta
    F = fotogrammi(f, quali, passo, w, h, a.processi); fr = Assaggio(scorre(f, F, passo), max(1, f["fps"] // passo // 2)); fuori = a.esci or os.path.join(QUI, "clip", a.film + ("_bozza" if a.bozza else "_prova" if a.prova else "") + ".mp4"); wav = audio.result() if audio else None
    print(esporta(fr, fuori, f["fps"] // passo, wav, *((28, 1080 if ricco(f) else 720, "medium") if a.prova else (a.crf,))), fr.n, "fotogrammi")
    if passo == 1 and not quali and not a.prova: print(esporta(scorre(f, F, passo), fuori[:-4] + "_ipad.mp4", f["fps"], wav, 26, 1080 if ricco(f) else 720, "fast"), "copia leggera")
    print(contatto(fr.tenuti, fuori[:-4] + "_contatto.png", 1))

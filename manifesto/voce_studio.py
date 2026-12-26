"""Studio di registrazione di Manifesto: prepara le battute recitate di un film. Si usa solo quando si registra una voce nuova o si ritocca una battuta;
per fare il film bastano i file gia' pronti (voci/<film>/*.wav e regie/<film>_voce.json).

Voce: VoxCPM2 (licenza Apache-2.0), una voce inventata con le parole, non la copia di una persona vera. Gira sul computer, gratis, circa 5 volte piu' lento del parlato.
Ambiente a parte (non serve al motore): Python 3.12 con torch CPU, voxcpm, transformers, praat-parselmouth, librosa, soundfile, faster-whisper. Pesi da Hugging Face, circa 6 GB, nella cartella VOCI_PESI:
voxcpm2 = openbmb/VoxCPM2 | w2v2 = facebook/wav2vec2-base-960h | wavlm_sv = microsoft/wavlm-base-plus-sv | whisper_small = Systran/faster-whisper-small

  python voce_studio.py registra <film> [--prove 3] [--battute 01,04]    registra: ogni battuta ha la sua nota di regia (regie/<film>_copione.json)
  python voce_studio.py giudica <film> [--battute 01,04]                 misura le prove: quanto sono vive, cosa si capisce, se e' sempre la stessa donna. Poi si sceglie ("prova" nel copione)
  python voce_studio.py ospiti <film>                                    le voci di contorno -> voci/ospiti/
  python voce_studio.py prepara <film>                                   taglia, stringe, allinea parole e bocca -> voci/<film>/NN.wav e regie/<film>_voce.json"""
import sys, os, json, subprocess, tempfile, warnings
import numpy as np, soundfile as sf
warnings.filterwarnings("ignore")
QUI = os.path.dirname(os.path.abspath(__file__)); PESI = os.environ.get("VOCI_PESI", "/home/user/voci/modelli"); PROVE = os.environ.get("VOCI_PROVE", "/home/user/voci/prove"); SR = 48000
apri = lambda n, c: json.load(open(os.path.join(QUI, "regie", f"{n}_{c}.json"), encoding="utf8"))


def registra(film, prove=3, solo=None):
    import torch; from voxcpm import VoxCPM
    C = apri(film, "copione"); torch.set_num_threads(4); m = VoxCPM.from_pretrained(PESI + "/voxcpm2", load_denoiser=False, optimize=False, device="cpu"); rif = os.path.join(QUI, "voci", C["attrice"]["campione"])
    for s in range(1, prove + 1):
        for b in C["battute"]:
            f = os.path.join(PROVE, film, f"{b['n']}_{s}.wav")
            if os.path.exists(f) or (solo and b["n"] not in solo): continue
            torch.manual_seed(s); np.random.seed(s); w = m.generate(text=f"({b['regia']}){b.get('detto', b['testo'])}", cfg_value=b.get("cfg", 2.0), inference_timesteps=10, retry_badcase=False, max_len=160, reference_wav_path=rif)
            os.makedirs(os.path.dirname(f), exist_ok=True); sf.write(f, w, m.tts_model.sample_rate); print(os.path.basename(f), "%.2f s" % (len(w) / SR), flush=True)


def giudica(film, solo=None):
    """Una riga per prova. inton = quanto si muove la voce (semitoni; un lettore piatto sta sotto 3), escur = dalla nota piu' bassa alla piu' alta, stessa = somiglianza con la voce campione (sotto .65 sembra un'altra persona)."""
    import glob, torch, librosa, parselmouth; from faster_whisper import WhisperModel; from transformers import WavLMForXVector, Wav2Vec2FeatureExtractor
    C = apri(film, "copione"); W = WhisperModel(PESI + "/whisper_small", device="cpu", compute_type="int8", cpu_threads=4); fe = Wav2Vec2FeatureExtractor.from_pretrained(PESI + "/wavlm_sv"); X = WavLMForXVector.from_pretrained(PESI + "/wavlm_sv").eval()
    def chi(p):
        y = librosa.effects.trim(librosa.load(p, sr=16000)[0], top_db=35)[0]; y = np.tile(y, int(np.ceil(24000 / len(y)))) if len(y) < 24000 else y
        with torch.no_grad(): e = X(**fe(y, sampling_rate=16000, return_tensors="pt")).embeddings[0]
        return (e / e.norm()).numpy()
    rif = chi(os.path.join(QUI, "voci", C["attrice"]["campione"]))
    for b in C["battute"]:
        if solo and b["n"] not in solo: continue
        print(f"{b['n']}  {b['testo']}   ({b['regia']})")
        for p in sorted(set(glob.glob(os.path.join(PROVE, film, b["n"] + "_*.wav")) + [os.path.join(PROVE, b["prova"] + ".wav")] * ("prova" in b))):
            y, sr = librosa.load(p, sr=24000); f = parselmouth.Sound(y.astype(np.float64), sr).to_pitch_ac(time_step=.01, pitch_floor=110, pitch_ceiling=600, voicing_threshold=.5).selected_array["frequency"]; f = f[f > 0] if (f > 0).sum() > 8 else np.ones(9); st = 12 * np.log2(f / np.median(f)); st = st[np.abs(st) < 16]
            t = " ".join(x.text.strip() for x in W.transcribe(librosa.load(p, sr=16000)[0], language="en", beam_size=5, condition_on_previous_text=False)[0]); print("  %-22s %5.2f s  altezza %3.0f  inton %4.1f  escur %4.1f  stessa %.2f  | %s" % (os.path.relpath(p, PROVE)[:-4], len(y) / sr, np.median(f), st.std(), np.percentile(st, 97) - np.percentile(st, 3), chi(p) @ rif, t), flush=True)


def livello(y, passo=.01):
    """Volume in dB ogni 10 ms."""
    n = int(SR * passo); k = len(y) // n; return 20 * np.log10(np.sqrt((y[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-7)


def rifila(y, soglia=-38, prima=.02, dopo=.09, muta=False):
    """Toglie il silenzio in testa e in coda (soglia sotto il massimo) e gli schiocchi isolati che il modello lascia ai bordi. muta = la battuta finisce con una consonante secca (T, P, D): l'ultimo schiocco e' suo."""
    d = livello(y); i = np.nonzero(d > d.max() + soglia)[0]; g = np.split(i, np.nonzero(np.diff(i) > 5)[0] + 1)      # pezzi di suono separati da almeno 50 ms di silenzio
    while len(g) > 1 and len(g[0]) <= 7: g = g[1:]
    while len(g) > 1 and len(g[-1]) <= 7 and not (muta and len(g) > 1 and g[-1][0] - g[-2][-1] < 16): g = g[:-1]
    a = max(0, int((g[0][0] * .01 - prima) * SR)); b = min(len(y), int((g[-1][-1] * .01 + .01 + dopo) * SR)); y = y[a:b].copy(); n = int(.012 * SR); y[:n] *= np.linspace(0, 1, n); m = int(.05 * SR); y[-m:] *= np.linspace(1, 0, m) ** 1.5; return y


def stringi_pause(y, massimo, soglia=-34):
    """Accorcia le pause dentro la battuta: nessuna resta piu' lunga di "massimo" secondi."""
    d = livello(y); muto = d < d.max() + soglia; out, i, n = [], 0, int(.01 * SR)
    while i < len(muto):
        j = i
        while j < len(muto) and muto[j] == muto[i]: j += 1
        a, b = i * n, (j * n if j < len(muto) else len(y))
        if muto[i] and i > 0 and j < len(muto) and (j - i) * .01 > massimo:
            k = int(massimo * SR); m = k // 2; pezzo = np.concatenate([y[a:a + m], y[b - (k - m):b]]); x = min(200, m // 2); pezzo[m - x:m] *= np.linspace(1, 0, x); pezzo[m:m + x] *= np.linspace(0, 1, x); out.append(pezzo)
        else: out.append(y[a:b])
        i = j
    return np.concatenate(out)


def tempo(y, k, st=0):
    """Piu' veloce (k > 1) senza cambiare voce; st = semitoni in piu' o in meno, col timbro che resta."""
    if abs(k - 1) < .005 and not st: return y
    with tempfile.TemporaryDirectory() as d:
        sf.write(d + "/a.wav", y, SR, subtype="FLOAT"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", d + "/a.wav", "-af", f"rubberband=tempo={k}:pitch={2 ** (st / 12)}:formant=preserved:pitchq=quality:transients=smooth:window=short", "-c:a", "pcm_f32le", d + "/b.wav"], check=True); return sf.read(d + "/b.wav")[0]


SUONI = {"ciao": "chow", "okay": "okay", "nonna": "nonna"}; pul = lambda w: "".join(c for c in w.lower() if c.isalpha() or c == "'")


def parole(y, testo, m=[None]):
    """Allineamento forzato: si sa gia' che cosa dice, si cerca quando dice ogni lettera (wav2vec2 + Viterbi, passo di 20 ms). Torna [[parola, da, a]] e [(lettera, secondo)]."""
    import torch, librosa; from transformers import Wav2Vec2ForCTC
    if m[0] is None: m[0] = Wav2Vec2ForCTC.from_pretrained(PESI + "/w2v2").eval()
    voc = json.load(open(PESI + "/w2v2/vocab.json")); x = librosa.resample(y.astype(np.float32), orig_sr=SR, target_sr=16000); x = (x - x.mean()) / (x.std() + 1e-7)
    with torch.no_grad(): L = torch.log_softmax(m[0](torch.tensor(x)[None]).logits[0], -1).numpy()
    P = testo.split(); lett = []
    for k, p in enumerate(P): lett += [(voc[c], k, c) for c in SUONI.get(pul(p), pul(p)).upper() if c in voc] + ([(voc["|"], -1, "|")] if k < len(P) - 1 else [])
    z = [0] + [v for q in lett for v in (q[0], 0)]; n, N = len(L), len(z); D = np.full((n, N), -1e9); B = np.zeros((n, N), int); D[0, 0], D[0, 1] = L[0, 0], L[0, z[1]]
    for i in range(1, n):
        for j in range(N):
            c = [(D[i - 1, j], j)] + ([(D[i - 1, j - 1], j - 1)] if j else []) + ([(D[i - 1, j - 2], j - 2)] if j > 1 and z[j] and z[j] != z[j - 2] else []); D[i, j], B[i, j] = max(c); D[i, j] += L[i, z[j]]
    j = N - 1 if D[-1, N - 1] >= D[-1, N - 2] else N - 2; via = [j]
    for i in range(n - 1, 0, -1): j = B[i, j]; via.append(j)
    via = np.array(via[::-1]); T = [(np.nonzero(via == 2 * k + 1)[0]) for k in range(len(lett))]; sec = lambda i: i * .02 + .0125; d = livello(y); voce = d > d.max() - 32; out = []
    for k, p in enumerate(P):
        I = [T[q] for q, l in enumerate(lett) if l[1] == k and len(T[q])]; a, b = sec(I[0][0]), sec(I[-1][-1]); i = int(a * 100); lim = int(out[-1][2] * 100) if out else 0
        while i > lim and i > int(a * 100) - 14 and i < len(d) and voce[i - 1] and d[i - 1] > d[i] - 6: i -= 1      # torna indietro fino all'attacco del suono
        out.append([p, max(a - .06 if i * .01 < a - .13 else i * .01, out[-1][2] if out else 0.), b])
    for k in range(len(out)):      # la parola finisce quando cala il volume o comincia la successiva
        lim = out[k + 1][1] if k + 1 < len(out) else len(y) / SR; i = int(out[k][2] * 100)
        while (i + 1) * .01 < lim and i + 1 < len(voce) and voce[i]: i += 1
        out[k][2] = min(lim, max(out[k][2] + .04, i * .01))
    return [[p, round(float(a), 3), round(float(max(b, a + .06)), 3)] for p, a, b in out], [(l[2], round(float(sec(T[q].mean())), 3)) for q, l in enumerate(lett) if len(T[q]) and l[1] >= 0], float(L[np.arange(n), [z[j] for j in via]].mean())


def bocca(y, lettere=()):
    """La bocca ogni 10 ms: a = aperta 0..100 (volume e prima formante), l = larga -100..100 (seconda formante: O tonda, I larga), e = energia liscia 0..100."""
    import parselmouth
    n = int(.01 * SR); k = len(y) // n; S = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(np.pad(y, (960, 960)), 1920)[::n][:k] * np.hanning(1920), axis=1)); fr = np.fft.rfftfreq(1920, 1 / SR); v = 10 * np.log10((S[:, (fr > 250) & (fr < 3200)] ** 2).mean(1) + 1e-9); s = 10 * np.log10((S[:, fr > 4500] ** 2).mean(1) + 1e-9)
    top = np.percentile(v, 97); vol = np.clip((v - (top - 26)) / 24, 0, 1); f = parselmouth.Sound(y.astype(np.float64), SR).to_formant_burg(time_step=.01, max_number_of_formants=5, maximum_formant=5500); t = np.arange(k) * .01 + .005; F1 = np.array([f.get_value_at_time(1, x) for x in t]); F2 = np.array([f.get_value_at_time(2, x) for x in t]); F1 = np.where(np.isfinite(F1), F1, 500); F2 = np.where(np.isfinite(F2), F2, 1700)
    med = lambda x, m=5: np.median(np.lib.stride_tricks.sliding_window_view(np.pad(x, m // 2, mode="edge"), m), axis=1); F1, F2 = med(F1), med(F2); ap = np.clip((F1 - 300) / 550, 0, 1); a = vol ** 1.15 * (.38 + .72 * ap); a[(s > v - 2) & (vol < .8)] *= .45      # le S e le F si dicono a denti chiusi
    l = np.clip((F2 - 1650) / 750, -1, 1) * np.clip(vol * 2, 0, 1); g = np.array([.2, .6, .2]); a = np.convolve(a, g, "same"); l = np.convolve(np.pad(l, 3, mode="edge"), np.ones(7) / 7, "valid"); w = np.hanning(19); e = np.convolve(vol, w / w.sum(), "same"); tt = np.arange(k) * .01 + .005
    for c, q in lettere:      # M, B e P chiudono le labbra; F e V le sfiorano; W e O le arrotondano
        g = np.exp(-((tt - q) / .036) ** 2)
        if c in "MBP": a *= 1 - g
        elif c in "FV": a = np.minimum(a, 1 - .84 * g)
        elif c in "WOU": l = l * (1 - .7 * g) - .55 * g * (vol > .2)
    return a, l, e


def prepara(film):
    """Ogni battuta comincia "dopo" tanti secondi dalla fine di quella prima (da parola a parola), oppure "batte": [parola, secondo del film], cosi' quella parola cade sul tempo della musica."""
    C = apri(film, "copione"); dove = os.path.join(QUI, "voci", film); os.makedirs(dove, exist_ok=True); FPS = 30; B, M = {}, {}; nf = int(C["durata"] * FPS); prima = 0.
    for b in C["battute"]:
        orig, copia = os.path.join(PROVE, b["prova"] + ".wav"), os.path.join(dove, "prove", b["n"] + ".flac"); y, sr = sf.read(orig if os.path.exists(orig) else copia); y = y if y.ndim == 1 else y.mean(1)
        if os.path.exists(orig): os.makedirs(os.path.dirname(copia), exist_ok=True); sf.write(copia, y, sr)      # la prova scelta resta nel progetto: si puo' ritoccare anche senza lo studio di quel giorno
        for a, z in sorted(b.get("togli", []), reverse=True): i, j = int(a * SR), int(z * SR); x = int(.008 * SR); y[i - x:i] *= np.linspace(1, 0, x); y[j:j + x] *= np.linspace(0, 1, x); y = np.concatenate([y[:i], y[j:]])      # secondi della prova da buttare
        mu = pul(b["testo"])[-1] in "tpdkbg"; y = rifila(y, b.get("soglia", -38), muta=mu); y = stringi_pause(y, b.get("pausa", .18)); y = tempo(y, b.get("tempo", 1), b.get("tono", 0)); y = rifila(y, b.get("soglia", -38), muta=mu); d = livello(y); y *= 10 ** ((-20 + b.get("volume", 0) - 10 * np.log10(np.mean(10 ** (d[d > d.max() - 25] / 10)))) / 20); y = np.tanh(y * 1.02) / 1.02
        sf.write(os.path.join(dove, b["n"] + ".wav"), y, SR, subtype="PCM_16"); P = b["testo"].split(); w, lettere, sicuro = parole(y, b["testo"]); a, l, e = bocca(y, lettere); chi = b.get("chi", "lei"); m = M.setdefault(chi, {k: np.zeros(nf) for k in "ale"}); T = len(y) / SR
        da = prima + b.get("dopo", .1) - w[0][1] if "batte" not in b else b["batte"][1] - next(x for q, (_w, x, _z) in zip(P, w) if pul(q).startswith(b["batte"][0])); b["da"] = da; pausa = da + w[0][1] - prima; prima = da + w[-1][2]
        for i in range(nf):
            t = i / FPS - b["da"]
            if 0 <= t < T: q = lambda v: float(np.interp(t * 100 - .5, np.arange(len(v)), v)); m["a"][i], m["l"][i], m["e"][i] = max(m["a"][i], q(a)), q(l), max(m["e"][i], q(e))
        B[b["n"]] = dict(da=round(b["da"], 3), a=round(b["da"] + T - .06, 3), chi=chi, testo=b["testo"], parole=[dict(p=p, da=round(b["da"] + x, 3), a=round(b["da"] + z, 3)) for p, (_w, x, z) in zip(P, w)], scritta=b.get("scritta")); print(b["n"], "pausa %4.2f  %5.2f -> %5.2f (%.2f)  %.1f " % (pausa, b["da"] + w[0][1], prima, w[-1][2] - w[0][1], sicuro), " ".join("%s@%.2f" % (p["p"], p["da"]) for p in B[b["n"]]["parole"]), flush=True)
    out = dict(fps=FPS, battute=B, bocca={c: {k: [int(round(100 * x)) for x in v] for k, v in m.items()} for c, m in M.items()}); json.dump(out, open(os.path.join(QUI, "regie", film + "_voce.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))


def ospiti(film):
    """Le voci di contorno (chi grida solo "Ciao!"): nel copione "ospiti": {nome: [prova, da, a]} -> voci/ospiti/<nome>.wav."""
    os.makedirs(os.path.join(QUI, "voci", "ospiti"), exist_ok=True)
    for n, (p, a, b) in apri(film, "copione").get("ospiti", {}).items(): y, sr = sf.read(os.path.join(PROVE, p + ".wav")); y = rifila(y[int(a * SR):int(b * SR)], -34); d = livello(y); y = np.tanh(y * 10 ** ((-20 - 10 * np.log10(np.mean(10 ** (d[d > d.max() - 25] / 10)))) / 20)); sf.write(os.path.join(QUI, "voci", "ospiti", n + ".wav"), y, SR, subtype="PCM_16"); print(n, "%.2f s" % (len(y) / SR))


if __name__ == "__main__":
    o = dict(zip(sys.argv[3::2], sys.argv[4::2]))
    if sys.argv[1] == "registra": registra(sys.argv[2], int(o.get("--prove", 3)), o.get("--battute", "").split(",") if o.get("--battute") else None)
    elif sys.argv[1] == "giudica": giudica(sys.argv[2], o.get("--battute", "").split(",") if o.get("--battute") else None)
    elif sys.argv[1] == "ospiti": ospiti(sys.argv[2])
    else: prepara(sys.argv[2])

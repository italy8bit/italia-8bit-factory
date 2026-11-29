#!/usr/bin/env python3
"""
analyze_video.py - misure di controllo qualita' per i video di ITALIA 8-BIT VIDEO FACTORY.

Uso:
    python3 tools/analyze_video.py video.mp4 [altro.mp4 ...] [--json report.json]

Misura (valori del video di riferimento "spazzolino" tra parentesi, v. docs):
  - movimento medio per fotogramma (7.9)       -> quanto e' "vivo" il video
  - % fotogrammi fermi (0.0)                   -> la camera/scena non deve mai fermarsi
  - tagli netti (pochi, ~6 in 32 s)            -> il mondo e' continuo, si passa con la camera
  - movimento per fase del battito (120 BPM)   -> i "colpetti" a ritmo
  - audio: RMS dB (-15), picco dB (-2.3), BPM (120), energia per banda, centroide Hz (1735)
Dipendenze: numpy, scipy, opencv-python (cv2), ffmpeg nel PATH.
"""
import sys, json, subprocess, tempfile, os
import numpy as np

def video_metrics(path, beat=0.5, top=0.12, bottom=0.18):
    import cv2
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    prev, diffs = None, []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(cv2.resize(f, (135, 240)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        h = g.shape[0]
        g = g[int(h * top):int(h * (1 - bottom))]          # ignora HUD in alto e sottotitoli in basso
        if prev is not None:
            diffs.append(float(np.abs(g - prev).mean()))
        prev = g
    d = np.array(diffs)
    if len(d) == 0:
        return {"error": "nessun fotogramma"}
    t = np.arange(len(d)) / fps
    thr = max(12.0, float(d.mean()) * 4)
    cut_t = t[d > thr]
    cuts = []                                              # raggruppa i fotogrammi consecutivi di uno stesso taglio
    for x in cut_t:
        if not cuts or x - cuts[-1] > 0.25:
            cuts.append(float(x))
    ph = (t / beat) % 1.0
    edges = np.linspace(0, 1, 9)
    calm = d < 12
    by_phase = []
    for k in range(8):
        sel = (ph >= edges[k]) & (ph < edges[k + 1]) & calm
        by_phase.append(float(d[sel].mean()) if sel.any() else 0.0)
    off = np.mean(by_phase[2:7]) if np.mean(by_phase[2:7]) > 0 else 1e-9
    on = np.mean([by_phase[0], by_phase[1], by_phase[7]])
    return {
        "durata_s": round(len(d) / fps + 1 / fps, 2),
        "fps": round(fps, 2),
        "movimento_medio": round(float(d.mean()), 2),
        "fermi_pct": round(float((d < 0.15).mean() * 100), 1),
        "tagli_netti": [round(c, 2) for c in cuts],
        "n_tagli_netti": len(cuts),
        "movimento_per_fase_battito": [round(x, 2) for x in by_phase],
        "rapporto_on_off_battito": round(float(on / off), 2),
    }

def audio_metrics(path):
    import scipy.io.wavfile as wav, scipy.signal as sg
    tmp = tempfile.mktemp(suffix=".wav")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "22050", tmp],
                       capture_output=True)
    if r.returncode != 0 or not os.path.exists(tmp) or os.path.getsize(tmp) < 100:
        return {"audio": "assente"}
    sr, x = wav.read(tmp); os.remove(tmp)
    x = x.astype(np.float32) / 32768
    peak = float(np.abs(x).max())
    if peak < 1e-4:
        return {"audio": "SILENZIO", "rms_db": None, "picco_db": None}
    rms = float(np.sqrt((x ** 2).mean()))
    f, t, S = sg.stft(x, sr, nperseg=1024, noverlap=768)
    M = np.abs(S); tot = float((M ** 2).sum())
    bands = {"sub_20_60": (20, 60), "basso_60_250": (60, 250), "medio_basso_250_500": (250, 500),
             "melodia_500_1100": (500, 1100), "alti_1100_4000": (1100, 4000), "aria_4000_10000": (4000, 10000)}
    en = {k: round(float(10 * np.log10((M[(f >= a) & (f < b)] ** 2).sum() / tot + 1e-12)), 1) for k, (a, b) in bands.items()}
    cen = float(((f[:, None] * M).sum(0) / (M.sum(0) + 1e-9)).mean())
    lo = M[(f >= 40) & (f < 200)].sum(0)
    flux = np.maximum(np.diff(np.log1p(lo * 50)), 0)
    hop = 256 / sr
    pk, _ = sg.find_peaks(flux, height=flux.max() * 0.35, distance=int(0.15 / hop))
    interval = float(np.median(np.diff(pk * hop))) if len(pk) > 2 else None
    return {
        "rms_db": round(20 * np.log10(rms), 1),
        "picco_db": round(20 * np.log10(peak), 1),
        "centroide_hz": round(cen),
        "energia_bande_db_rel": en,
        "intervallo_colpi_bassi_s": round(interval, 3) if interval else None,
        "bpm_stimato": round(60 / interval) if interval else None,
        "n_colpi_bassi": int(len(pk)),
    }

def verdict(v, a):
    msg = []
    if v.get("movimento_medio", 0) < 5.5: msg.append("TROPPO FERMO: movimento medio < 5.5 (riferimento 7.9)")
    if v.get("fermi_pct", 0) > 1.0: msg.append("fotogrammi fermi > 1%: la camera non deve mai stare ferma")
    if not (1.03 <= v.get("rapporto_on_off_battito", 0) <= 1.8): msg.append("colpetti a ritmo poco leggibili o troppo meccanici (rapporto on/off fuori 1.03-1.8)")
    if a.get("audio") in ("assente", "SILENZIO"): msg.append("AUDIO ASSENTE: ogni video deve avere musica ed effetti")
    else:
        if a.get("rms_db") is not None and not (-17 <= a["rms_db"] <= -13): msg.append("RMS fuori target (-17..-13 dB)")
        if a.get("bpm_stimato") and abs(a["bpm_stimato"] - 120) > 3: msg.append("tempo diverso da 120 BPM")
    return msg or ["OK"]

if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    out_json = None
    if "--json" in sys.argv:
        out_json = sys.argv[sys.argv.index("--json") + 1]
        args = [x for x in args if x != out_json]
    report = {}
    for p in args:
        v, a = video_metrics(p), audio_metrics(p)
        report[os.path.basename(p)] = {"video": v, "audio": a, "esito": verdict(v, a)}
        print("==", os.path.basename(p)); print(json.dumps(report[os.path.basename(p)], indent=1, ensure_ascii=False))
    if out_json:
        json.dump(report, open(out_json, "w"), indent=1, ensure_ascii=False)

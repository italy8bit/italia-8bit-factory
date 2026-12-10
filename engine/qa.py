"""Controllo qualità automatico (sezione 4D del master v4) con solo numpy + ffmpeg.

Misure come tools/analyze_video.py del ramo feat/master-v4: fotogrammi in grigio a 135x240 senza HUD (12% in alto)
e sottotitoli (18% in basso); movimento medio = differenza media tra fotogrammi; fermi = differenza < 0,15;
tagli = picchi sopra max(12, 4x media); rapporto on/off = movimento vicino al battito / lontano dal battito;
audio: RMS, picco, BPM dai colpi bassi (40-200 Hz). Esito: CONSEGNABILE o NON CONSEGNABILE, con il motivo.

Uso: python3 -m engine.qa output/<nome>.mp4 [--no-loop] [--muto] [--prova]
Audio (dal 10/12/2026): loudness integrata -14 LUFS ±1 e picco reale <= -1,5 dBTP, misurati sull'MP4 finale.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

MOV = (5.5, 10.0)
FERMI_MAX = 1.0
ONOFF = (1.03, 1.8)
RMS = (-17.0, -13.0)                 # solo informativo (dal 10/12 la misura ufficiale è LUFS)
LUFS, LUFS_TOL = -14.0, 1.0           # loudness integrata EBU R128 (decisione 10/12/2026)
TRUE_PEAK_MAX = -1.5                  # dBTP, picco reale misurato sull'MP4
BPM, BPM_TOL = 120, 3
LOOP_MAX = 3.0


def gray_frames(path: str, w: int = 135, h: int = 240) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={w}:{h}:flags=area,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def video_metrics(path: str, fps: float = 30.0, beat: float = 0.5) -> dict:
    g = gray_frames(path)
    h = g.shape[1]
    core = g[:, int(h * 0.12):int(h * 0.82)]
    d = np.abs(np.diff(core, axis=0)).mean(axis=(1, 2))
    t = np.arange(len(d)) / fps
    thr = max(12.0, float(d.mean()) * 4)
    cuts = []
    for x in t[d > thr]:
        if not cuts or x - cuts[-1] > 0.25:
            cuts.append(float(x))
    ph = (t / beat) % 1.0
    edges = np.linspace(0, 1, 9)
    calm = d < 12
    by = [float(d[(ph >= edges[k]) & (ph < edges[k + 1]) & calm].mean()) if ((ph >= edges[k]) & (ph < edges[k + 1]) & calm).any() else 0.0
          for k in range(8)]
    off = np.mean(by[2:7]) or 1e-9
    on = np.mean([by[0], by[1], by[7]])
    a, b = g[0, int(h * 0.12):int(h * 0.82)], g[-1, int(h * 0.12):int(h * 0.82)]
    return {"durata_s": round(len(g) / fps, 2), "movimento_medio": round(float(d.mean()), 2),
            "fermi_pct": round(float((d < 0.15).mean() * 100), 1), "tagli_netti": [round(c, 2) for c in cuts],
            "rapporto_on_off_battito": round(float(on / off), 2), "loop_diff": round(float(np.abs(a - b).mean()), 2)}


def audio_metrics(path: str, sr: int = 22050) -> dict:
    # mono = media dei due canali (come astats per canale, regola del progetto). Nota: lo script v4 usava "-ac 1",
    # che con ffmpeg SOMMA i canali (+3 dB circa su musica centrata).
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-af", "pan=mono|c0=0.5*c0+0.5*c1", "-ar", str(sr),
                          "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    if len(x) < sr // 10 or np.abs(x).max() < 1e-4:
        return {"audio": "assente"}
    n, hop = 1024, 256
    win = np.hanning(n)
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * win
    S = np.abs(np.fft.rfft(frames, axis=1)).T
    f = np.fft.rfftfreq(n, 1 / sr)
    lo = S[(f >= 40) & (f < 200)].sum(0)
    flux = np.maximum(np.diff(np.log1p(lo * 50)), 0)
    dist, h = int(0.15 / (hop / sr)), flux.max() * 0.35
    pk = [i for i in range(1, len(flux) - 1) if flux[i] >= h and flux[i] == flux[max(0, i - dist):i + dist + 1].max()]
    iv = float(np.median(np.diff(pk))) * hop / sr if len(pk) > 2 else None
    return {"rms_db": round(20 * np.log10(np.sqrt((x ** 2).mean())), 1), "picco_db": round(20 * np.log10(np.abs(x).max()), 1),
            "bpm_stimato": round(60 / iv) if iv else None, "n_colpi_bassi": len(pk)}


def loudness(path: str) -> dict:
    """Loudness integrata (LUFS) e picco reale (dBTP) con il filtro ebur128 di ffmpeg."""
    import re
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true:framelog=quiet",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    summ = err[err.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", summ)
    tp = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS", summ)
    f = lambda m: (float(m.group(1)) if m and m.group(1) != "-inf" else None)
    return {"lufs": f(i), "true_peak_dbtp": f(tp)}


def report(path: str, need_loop: bool = True, note: str = "", muto: bool = False) -> tuple[bool, str]:
    v, a = video_metrics(path), audio_metrics(path)
    if a.get("audio") != "assente":
        a.update(loudness(path))
    res, tips = [], []
    sp = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt",
                         "-of", "json", path], capture_output=True, text=True).stdout
    st = json.loads(sp or "{}").get("streams", [])
    vs = next((x for x in st if x.get("codec_type") == "video"), {})
    wh = (vs.get("width"), vs.get("height"))
    res.append((wh in ((1080, 1920), (1920, 1080)), f"risoluzione {wh[0]}x{wh[1]} (1080x1920 verticale o 1920x1080 orizzontale)"))
    res.append((vs.get("r_frame_rate") == "30/1", f"fotogrammi al secondo {vs.get('r_frame_rate')} (obiettivo 30/1)"))
    res.append((vs.get("codec_name") == "h264" and vs.get("pix_fmt") == "yuv420p", f"video {vs.get('codec_name')} {vs.get('pix_fmt')} (H.264 yuv420p)"))
    aud = next((x for x in st if x.get("codec_type") == "audio"), None)
    if aud is not None:
        res.append((aud.get("codec_name") == "aac", f"audio {aud.get('codec_name')} (AAC)"))
    # consigli di ritmo dal master v4: NON bloccanti (Bibbia 1.1, sezione QA)
    mv = v["movimento_medio"]
    tips.append((MOV[0] <= mv <= MOV[1], f"movimento medio {mv} (consigliato {MOV[0]}-{MOV[1]})"))
    tips.append((v["fermi_pct"] < FERMI_MAX, f"fotogrammi fermi {v['fermi_pct']}% (consigliato < {FERMI_MAX}%)"))
    mx = int(v["durata_s"] // 5)
    tips.append((len(v["tagli_netti"]) <= mx, f"tagli netti {len(v['tagli_netti'])} in {v['durata_s']} s (consigliato al massimo {mx})"))
    oo = v["rapporto_on_off_battito"]
    tips.append((ONOFF[0] <= oo <= ONOFF[1], f"movimento sul battito {oo} (consigliato {ONOFF[0]}-{ONOFF[1]})"))
    if muto:
        res.append((True, "traccia muta (scelta del video: la musica la aggiunge il titolare nell'app)"))
    elif a.get("audio") == "assente":
        res.append((False, "AUDIO ASSENTE"))
    else:
        lu, tp = a.get("lufs"), a.get("true_peak_dbtp")
        res.append((lu is not None and abs(lu - LUFS) <= LUFS_TOL,
                    f"loudness {lu} LUFS (obiettivo {LUFS:.0f} ±{LUFS_TOL:.0f}; RMS {a['rms_db']:.1f} dB, solo informativo)"))
        res.append((tp is not None and tp <= TRUE_PEAK_MAX, f"picco reale {tp} dBTP (massimo {TRUE_PEAK_MAX})"))
        bpm = a["bpm_stimato"]
        res.append((bpm is not None and abs(bpm - BPM) <= BPM_TOL, f"tempo {bpm} BPM (obiettivo {BPM} ±{BPM_TOL})"))
    res.append((v["loop_diff"] <= LOOP_MAX or not need_loop, f"loop: differenza primo/ultimo fotogramma {v['loop_diff']} (obiettivo <= {LOOP_MAX})"))
    ok = all(r for r, _ in res)
    lines = [f"CONTROLLO QUALITÀ: {Path(path).name}", "", "Controlli bloccanti:"] + [("  OK    " if r else "  NO    ") + s for r, s in res]
    lines += ["", "Consigli (non bloccanti):"] + [("  ok    " if r else "  nota  ") + s for r, s in tips]
    lines += ["", "ESITO: " + ("CONSEGNABILE" if ok else "NON CONSEGNABILE")]
    if not ok:
        lines.append("Motivo: " + "; ".join(s for r, s in res if not r))
    if note:
        lines += ["", note]
    txt = "\n".join(lines) + "\n"
    base = str(path)[:-4]
    Path(base + "_qa.txt").write_text(txt, encoding="utf-8")
    Path(base + "_qa.json").write_text(json.dumps({"video": v, "audio": a, "consegnabile": ok, "consigli": [s for r, s in tips if not r]}, indent=1, default=float), encoding="utf-8")
    return ok, txt


if __name__ == "__main__":
    ok, txt = report(sys.argv[1], need_loop="--no-loop" not in sys.argv, muto="--muto" in sys.argv)
    print(txt)
    sys.exit(0 if ok else 1)

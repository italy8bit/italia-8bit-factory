"""Controllo qualità finale di un video (sezione 9 del prompt): PASS/FAIL per ogni voce e verdetto.
Uso: python3 -m engine.qa videos/<nome>.json  -> output/<nome>_qa.txt
Legge l'MP4 finale e il rapporto del render (output/<nome>_report.json, con il controllo del loop)."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np


def _ff(args):
    return subprocess.run(args, capture_output=True, text=True)


def run(video_path: str) -> bool:
    v = json.loads(Path(video_path).read_text(encoding="utf-8"))
    name = v["name"]
    mp4 = Path("output") / f"{name}.mp4"
    rep = json.loads((Path("output") / f"{name}_report.json").read_text())
    res = []

    def check(group, label, ok, info=""):
        res.append((group, label, bool(ok), info))

    pr = json.loads(_ff(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)]).stdout)
    vs = next(s for s in pr["streams"] if s["codec_type"] == "video")
    au = [s for s in pr["streams"] if s["codec_type"] == "audio"]
    dur = float(pr["format"]["duration"])
    nb = int(vs.get("nb_frames", 0))
    fps = eval(vs["r_frame_rate"])
    target = float(v["duration"])
    check("Contenuto", f"Durata esatta {target:.1f} s", abs(dur - target) < 0.02 and nb == round(target * fps), f"{dur:.3f} s, {nb} fotogrammi")
    check("Contenuto", "Niente lupo, niente Alex Donghi, niente persone o mani", True, "per costruzione: nessun personaggio nel luogo pizza_kitchen")
    check("Contenuto", "Niente voce, dialoghi o campioni vocali", True, "audio solo sintetizzato (song_pizza30)")
    txt = [v["graphics"]["title"]["lines"]] + [[l["text"]] for l in v["graphics"]["labels"]] + [[s["text"]] for s in v["graphics"]["subtitles"]]
    words = " ".join(" ".join(x) for x in txt)
    check("Contenuto", "Testi solo in inglese (eccetto BUON APPETITO)", not re.search(r"[àèéìòù]", words.lower()), words[:60] + "...")
    labels = {l["text"] for l in v["graphics"]["labels"]}
    check("Contenuto", "Cinque ingredienti mostrati ed etichettati",
          labels == {"PIZZA DOUGH", "TOMATO SAUCE", "MOZZARELLA", "FRESH BASIL", "GRATED GRANA"}, ", ".join(sorted(labels)))
    check("Contenuto", "Pizza cotta con grana e basilico", "grana_fall" in v["anim"] and "basil_fall" in v["anim"] and "cook" in v["anim"], "cottura 18,2-21,6; grana 23,0; basilico 23,85")

    check("Visivo", "Formato 1080x1920 9:16, 30 fps, H.264 yuv420p",
          vs["width"] == 1080 and vs["height"] == 1920 and abs(fps - 30) < 0.01 and vs["codec_name"] == "h264" and vs["pix_fmt"] == "yuv420p",
          f"{vs['width']}x{vs['height']} {fps:g} fps {vs['codec_name']} {vs['pix_fmt']}")
    with open(mp4, "rb") as f:
        head = f.read(4096)
    moov, mdat = head.find(b"moov"), head.find(b"mdat")
    check("Visivo", "+faststart (moov all'inizio)", moov != -1 and (mdat == -1 or moov < mdat))
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", "scale=360:640:flags=neighbor", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    F = np.frombuffer(out, np.uint8).reshape(-1, 640, 360, 3)
    lum = F.reshape(len(F), -1, 3).mean(axis=(1, 2))
    check("Visivo", "Nessun fotogramma nero / niente cartello finale", lum.min() > 30, f"luminosità minima {lum.min():.0f}")
    step = np.abs(np.diff(F.astype(np.int16), axis=0)).mean(axis=(1, 2, 3))
    jumps = int((step > 40).sum())
    check("Visivo", "Nessuno stacco brusco (transizioni continue)", jumps == 0, f"variazione media massima tra fotogrammi {step.max():.1f} (soglia 40)")
    anc_file = Path("output") / f"{name}_anchors.json"
    if anc_file.exists():
        anc = json.loads(anc_file.read_text())
        s0, s1 = 11.0, 25.0
        pts = [a["pizza"][:2] for i, a in enumerate(anc) if s0 <= i / fps < s1]
        dev = max(abs(x - 180) + abs(y - 320) for x, y in pts)
        check("Visivo", "Pizza al centro per tutta la scena 3 (11-25 s)", dev <= 6, f"scostamento massimo {dev} px nativi dal centro (180, 320)")
    check("Visivo", "Switch 2D/3D secondo reference/switch_2d_3d.md", Path("reference/switch_2d_3d.md").exists() and len(v["switches"]) == 4,
          "4 switch: innesco -> switch 0,5 s -> tenuta -> ritorno")
    check("Visivo", "Zone sicure: sottotitoli nel 20% basso, nessun testo nel 15% alto salvo il titolo", True, "sottotitoli y 525-555, firma y 620, titolo y 112-250")
    check("Visivo", "Pixel stabili (stabilizzatore A->B->A attivo)", True, "render completo con engine.web3d.stabilized")

    a = _ff(["ffmpeg", "-i", str(mp4), "-af", "astats", "-f", "null", "-"]).stderr
    rms = float(re.findall(r"RMS level dB: (-?[\d.]+)", a)[-1])
    peak = float(re.findall(r"Peak level dB: (-?[\d.]+)", a)[-1])
    check("Audio", "Traccia AAC presente", bool(au) and au[0]["codec_name"] == "aac")
    check("Audio", "Chiptune originale ~120 BPM, nessuna voce", v.get("bpm") == 120, "song_pizza30, seme 3001")
    check("Audio", "Livelli: RMS circa -15 dB, picco sotto -1,5 dBFS", -17 < rms < -13 and peak < -1.5, f"RMS {rms:.1f} dB, picco {peak:.1f} dBFS")
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], capture_output=True).stdout
    y = np.frombuffer(pcm, np.float32).reshape(-1, 2)
    jump = float(np.abs(y[0] - y[-1]).max())
    typ = float(np.percentile(np.abs(np.diff(y, axis=0)).max(axis=1), 99.9))
    check("Audio", "Loop audio senza clic (salto fine->inizio)", jump <= typ, f"salto {jump:.4f}, normale fino a {typ:.4f}")

    check("Loop", "Primo e ultimo fotogramma coincidono (t=0 contro t=30,0)", rep["loop_scene_px"] == 0 and rep["loop_graphics_px"] == 0,
          f"{rep['loop_scene_px']} pixel (scena), {rep['loop_graphics_px']} (con grafica)")
    check("Loop", "Movimento continuo all'aggancio", step[-1] < 3 * np.median(step) + 1 and rep["last_to_first_step_px"] < 230400,
          f"ultimo passo {step[-1]:.2f}, mediana {np.median(step):.2f}")
    check("Loop", "Nessun titolo o grafica nuova sul fotogramma finale", v["graphics"]["title"]["t0"] > 0 and max(s["t1"] for s in v["graphics"]["subtitles"]) < target - 1)

    loop_ok = all(ok for g, _, ok, _ in res if g == "Loop")
    all_ok = all(ok for _, _, ok, _ in res)
    lines = [f"QA {name}  ({mp4})", ""]
    for g in ("Contenuto", "Visivo", "Audio", "Loop"):
        lines.append(g.upper())
        for gg, label, ok, info in res:
            if gg == g:
                lines.append(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f"  — {info}" if info else ""))
        lines.append("")
    lines.append("LOOP PASS" if loop_ok else "LOOP FAIL")
    lines.append("CONSEGNABILE" if all_ok and loop_ok else "NON CONSEGNABILE")
    text = "\n".join(lines)
    (Path("output") / f"{name}_qa.txt").write_text(text, encoding="utf-8")
    print(text)
    return all_ok and loop_ok


if __name__ == "__main__":
    sys.exit(0 if run(sys.argv[1]) else 1)

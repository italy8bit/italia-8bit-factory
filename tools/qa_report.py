#!/usr/bin/env python3
"""qa_report.py - controllo qualita' v4 di un video, con esito in italiano.

Uso:
    python3 tools/qa_report.py output/mio_video.mp4 [altro.mp4 ...] [--baseline docs/v4/baseline_metrics.json]

Per ogni video:
  1. lancia le misure di tools/analyze_video.py (movimento, fermi, tagli, battito, audio);
  2. le confronta con il video di riferimento ("spazzolino") di docs/v4/baseline_metrics.json;
  3. applica i controlli della sezione B8 (+ loop della 4C) e scrive CONSEGNABILE / NON CONSEGNABILE;
  4. crea il foglio di contatto (1 fotogramma ogni 0,5 s) da guardare a occhio.

File prodotti accanto al video: <nome>_qa.txt (esito), <nome>_qa.json (misure), <nome>_qa_contact.png.
Codice di uscita: 0 se tutti i video sono consegnabili, 1 altrimenti.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import analyze_video as av  # noqa: E402

BASELINE = ROOT / "docs" / "v4" / "baseline_metrics.json"

# soglie della sezione B8 (fonte: docs/v4/MASTER_v4_analisi_e_aggiornamento.md)
MOV_MIN, MOV_MAX = 5.5, 10.0
FERMI_MAX = 1.0
TAGLI_OGNI_S = 5.0
ONOFF_MIN, ONOFF_MAX = 1.03, 1.8
RMS_MIN, RMS_MAX = -17.0, -13.0
BPM, BPM_TOL = 120, 3
LOOP_MAX = 3.0          # differenza media (livelli di grigio 0-255) tra primo e ultimo fotogramma


def reference(path: Path = BASELINE) -> dict:
    """Le misure del video di riferimento (la voce che contiene 'Video-10939')."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    for k, v in data.items():
        if "10939" in k:
            return v
    return next(iter(data.values()))


def read_frames(path: str, every: float = 0.5):
    """Fotogrammi RGB campionati ogni `every` secondi, più primo e ultimo fotogramma."""
    import cv2
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(every * fps)))
    picks, first, last, i = [], None, None, 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        rgb = f[:, :, ::-1]
        if first is None:
            first = rgb
        last = rgb
        if i % step == 0:
            picks.append((i / fps, rgb))
        i += 1
    return picks, first, last


def loop_diff(first, last) -> float:
    """Differenza media tra primo e ultimo fotogramma (zona centrale, senza HUD e sottotitoli)."""
    import cv2
    a = cv2.cvtColor(cv2.resize(first, (135, 240)), cv2.COLOR_RGB2GRAY).astype(np.float32)
    b = cv2.cvtColor(cv2.resize(last, (135, 240)), cv2.COLOR_RGB2GRAY).astype(np.float32)
    h = a.shape[0]
    sl = slice(int(h * 0.12), int(h * 0.82))
    return float(np.abs(a[sl] - b[sl]).mean())


def contact(picks, out: Path, title: str, cols: int = 8, w: int = 135) -> Path:
    from PIL import Image, ImageDraw
    h = int(w * 16 / 9)
    rows = (len(picks) + cols - 1) // cols
    pad, top = 4, 22
    sheet = Image.new("RGB", (cols * (w + pad) + pad, top + rows * (h + pad + 12) + pad), (18, 16, 28))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 5), title, fill=(255, 230, 120))
    for k, (t, fr) in enumerate(picks):
        im = Image.fromarray(np.ascontiguousarray(fr)).resize((w, h), Image.NEAREST)
        x = pad + (k % cols) * (w + pad)
        y = top + (k // cols) * (h + pad + 12)
        sheet.paste(im, (x, y))
        d.text((x + 2, y + h + 1), f"{t:5.1f}s", fill=(200, 200, 210))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    return out


def checks(v: dict, a: dict, loop: float | None, need_loop: bool = True) -> list[tuple[bool, str]]:
    """Lista di (superato, frase in italiano) per ogni controllo della sezione B8."""
    res = []
    mv = v.get("movimento_medio", 0.0)
    res.append((MOV_MIN <= mv <= MOV_MAX,
                f"movimento medio {mv} (obiettivo {MOV_MIN}-{MOV_MAX}, riferimento 7,9)"
                + ("" if mv >= MOV_MIN else ": TROPPO FERMO") + ("" if mv <= MOV_MAX else ": TROPPO AGITATO")))
    fe = v.get("fermi_pct", 100.0)
    res.append((fe < FERMI_MAX, f"fotogrammi fermi {fe}% (obiettivo < {FERMI_MAX}%)"))
    dur = v.get("durata_s", 0.0)
    n = v.get("n_tagli_netti", 0)
    mx = int(dur // TAGLI_OGNI_S)
    res.append((n <= mx, f"tagli netti {n} in {dur} s (massimo {mx}, cioè 1 ogni {TAGLI_OGNI_S:.0f} s)"))
    oo = v.get("rapporto_on_off_battito", 0.0)
    res.append((ONOFF_MIN <= oo <= ONOFF_MAX,
                f"rapporto on/off del battito {oo} (obiettivo {ONOFF_MIN}-{ONOFF_MAX}, riferimento 1,05)"))
    if a.get("audio") in ("assente", "SILENZIO"):
        res.append((False, "AUDIO ASSENTE: ogni video deve avere musica ed effetti"))
    else:
        rms = a.get("rms_db")
        res.append((rms is not None and RMS_MIN <= rms <= RMS_MAX,
                    f"audio RMS {rms} dB (obiettivo {RMS_MIN:.0f}..{RMS_MAX:.0f}, riferimento -15,1); "
                    f"picco {a.get('picco_db')} dB (riferimento -2,4)"))
        bpm = a.get("bpm_stimato")
        res.append((bpm is not None and abs(bpm - BPM) <= BPM_TOL, f"tempo {bpm} BPM (obiettivo {BPM} ±{BPM_TOL})"))
    if loop is not None:
        res.append((loop <= LOOP_MAX or not need_loop,
                    f"loop: differenza primo/ultimo fotogramma {loop:.2f} (obiettivo <= {LOOP_MAX})"
                    + ("" if need_loop else " [non richiesto per questa prova]")))
    return res


def compare_table(v: dict, a: dict, ref: dict) -> list[str]:
    rv, ra = ref["video"], ref["audio"]
    rows = [("durata (s)", v.get("durata_s"), rv.get("durata_s")),
            ("movimento medio", v.get("movimento_medio"), rv.get("movimento_medio")),
            ("fotogrammi fermi %", v.get("fermi_pct"), rv.get("fermi_pct")),
            ("tagli netti", v.get("n_tagli_netti"), rv.get("n_tagli_netti")),
            ("rapporto on/off battito", v.get("rapporto_on_off_battito"), rv.get("rapporto_on_off_battito")),
            ("RMS dB", a.get("rms_db"), ra.get("rms_db")),
            ("picco dB", a.get("picco_db"), ra.get("picco_db")),
            ("BPM", a.get("bpm_stimato"), ra.get("bpm_stimato")),
            ("centroide Hz", a.get("centroide_hz"), ra.get("centroide_hz"))]
    for k, rv_ in (ra.get("energia_bande_db_rel") or {}).items():
        rows.append((f"banda {k} dB", (a.get("energia_bande_db_rel") or {}).get(k), rv_))
    out = [f"  {'misura':<32}{'questo video':>14}{'riferimento':>14}"]
    out += [f"  {k:<32}{str(x):>14}{str(y):>14}" for k, x, y in rows]
    return out


def run(path: str | Path, baseline: Path = BASELINE, need_loop: bool = True, quiet: bool = False) -> dict:
    path = str(path)
    stem = Path(path).with_suffix("")
    v, a = av.video_metrics(path), av.audio_metrics(path)
    picks, first, last = read_frames(path, 0.5)
    loop = loop_diff(first, last) if first is not None else None
    res = checks(v, a, loop, need_loop)
    ok = bool(all(p for p, _ in res))
    sheet = contact(picks, Path(f"{stem}_qa_contact.png"),
                    f"{Path(path).name}  -  1 fotogramma ogni 0,5 s  -  {'CONSEGNABILE' if ok else 'NON CONSEGNABILE'}")
    lines = [f"CONTROLLO QUALITA' v4: {Path(path).name}", "",
             f"ESITO: {'CONSEGNABILE' if ok else 'NON CONSEGNABILE'}", ""]
    lines += [f"  [{'OK' if p else 'NO'}] {msg}" for p, msg in res]
    lines += ["", "Confronto con il riferimento (spazzolino, Video-10939):"] + compare_table(v, a, reference(baseline))
    lines += ["", f"Tagli netti ai secondi: {v.get('tagli_netti')}",
              f"Movimento per fase del battito (8 parti): {v.get('movimento_per_fase_battito')}",
              f"Foglio di contatto da guardare a occhio: {sheet}",
              "Ricorda: guarda il foglio di contatto (niente inquadrature vuote, piatte o compenetrazioni)."]
    text = "\n".join(lines)
    Path(f"{stem}_qa.txt").write_text(text + "\n", encoding="utf-8")
    report = {"video": v, "audio": a, "loop_diff": loop, "esito": "CONSEGNABILE" if ok else "NON CONSEGNABILE",
              "controlli": [{"ok": bool(p), "testo": m} for p, m in res]}
    Path(f"{stem}_qa.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    if not quiet:
        print(text)
    return report


def main(argv: list[str]) -> int:
    base, need_loop, files = BASELINE, True, []
    it = iter(argv)
    for x in it:
        if x == "--baseline":
            base = Path(next(it))
        elif x == "--senza-loop":
            need_loop = False
        else:
            files.append(x)
    if not files:
        print(__doc__)
        return 2
    ok = True
    for f in files:
        if not os.path.exists(f):
            print(f"File non trovato: {f}")
            ok = False
            continue
        ok &= run(f, base, need_loop)["esito"] == "CONSEGNABILE"
        print()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

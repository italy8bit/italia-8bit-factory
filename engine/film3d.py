"""Render di un video in formato "3d" (mondo three.js + livello grafico + musica) da videos/<nome>.json.

- prova (proof): 15 fps, nessun stabilizzatore -> output/<nome>_proof.mp4 + foglio di contatto ogni 0,5 s
- completo: 30 fps, stabilizzatore anti-formicolio -> output/<nome>.mp4 (+ _contact, _frame0, _loop)
Effetti di post in Python: bagliore del forno (dither verso il bianco caldo) e tremolio del calore.
Il controllo del loop confronta il fotogramma a t=0 con quello a t=durata (stesso stato: deve dare 0 pixel).
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np
from PIL import Image

from engine.audio import song_pizza30
from engine.contact import contact_sheet
from engine.gfx.overlay3d import Overlay3D, _bayer
from engine.video import VideoWriter, probe
from engine.web3d import anchors as get_anchors, frames, stabilized, video_spec

SONGS = {"pizza30": song_pizza30}
WARM = np.array([255, 240, 184], float)


def _seg(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def post(fr: np.ndarray, t: float, video: dict, anc: dict) -> np.ndarray:
    A = video.get("anim", {})
    H, W = fr.shape[:2]
    # tremolio del calore nel forno: righe spostate di +-1 pixel, fuori dalla pizza
    o0, o1 = A.get("to_oven", [17, 18.3])
    t0, t1 = A.get("to_table", [22.25, 22.75])
    if o1 - 0.3 < t < t0:
        cx, cy = anc.get("pizza", [W // 2, H // 2])[:2]
        ex, _ = anc.get("pizzaEdge", [cx + 80, cy])[:2]
        r = abs(ex - cx) + 8
        pitch = anc.get("cam", [90])[0]
        ry = r * math.sin(math.radians(pitch)) + 8
        out = fr.copy()
        yy = np.arange(H)
        shift = np.round(np.sin(yy * 0.35 + t * 9.0) * np.sin(yy * 0.07 - t * 3.0) * 1.2).astype(int)
        xs = np.arange(W)
        for y in range(H):
            s = shift[y]
            if s == 0:
                continue
            row = np.roll(fr[y], s, axis=0)
            dy = (y - cy) / ry
            keep = ((xs - cx) / r) ** 2 + dy * dy < 1.0
            out[y] = np.where(keep[:, None], fr[y], row)
        fr = out
    # bagliore: sale, copre la dissolvenza forno -> tavolo, scende
    b0, b1, b2 = A.get("bloom", [21.9, 22.5, 23.1])
    if b0 < t < b2:
        k = _seg(t, b0, b1) if t < b1 else 1 - _seg(t, b1, b2)
        k = k * k * (3 - 2 * k) * 0.92
        q = np.floor((k * 4 + _bayer(H, W))) / 4
        fr = (fr + (WARM - fr) * np.clip(q, 0, 1)[..., None]).astype(np.uint8)
    return fr


def render(video_path: str | Path, proof: bool = False, out_dir: Path = Path("output")) -> dict:
    video = json.loads(Path(video_path).read_text(encoding="utf-8"))
    name = video["name"] + ("_proof" if proof else "")
    fps = 15 if proof else int(video.get("fps", 30))
    dur = float(video["duration"])
    n = int(round(dur * fps))
    times = [i / fps for i in range(n)]
    spec = video_spec(video)
    W, H = int(video.get("width", 360)), int(video.get("height", 640))
    started = time.time()
    print(f"Render {name}: {n} fotogrammi a {fps} fps ({W}x{H} x{video.get('scale', 3)})")

    anc = get_anchors(spec, times + [dur])
    print(f"  ancoraggi: {time.time() - started:.1f}s")
    (out_dir / f"{name}_anchors.json").write_text(json.dumps(anc[:n]))
    wav = out_dir / "tmp" / f"{name}.wav"
    song = SONGS[video.get("music", {}).get("song", "pizza30")]
    _, rms, peak, aac = song.render(video, wav)
    print(f"  audio: RMS {rms:.1f} dB, picco {peak:.1f} dBFS (dopo AAC {aac:.1f})")

    overlay = Overlay3D(video, anc, fps)
    out = out_dir / f"{name}.mp4"
    writer = VideoWriter(out, fps=fps, audio=wav, duration=n / fps, size=(W, H), scale=int(video.get("scale", 3)))
    every = max(1, int(round(0.5 * fps)))
    keys = []
    src = frames(spec, times)
    if not proof:
        src = stabilized(src, True)
    first = last = None
    for i, fr in enumerate(src):
        t = i / fps
        fr = post(fr.copy(), t, video, anc[i])
        overlay.draw(fr, t, i)
        writer.write(fr)
        if i == 0:
            first = fr.copy()
            Image.fromarray(np.repeat(np.repeat(fr, 3, 0), 3, 1)).save(out_dir / f"{name}_frame0.png")
        last = fr
        if i % every == 0:
            keys.append((t, fr.copy()))
        if i % 30 == 0:
            print(f"\r  fotogramma {i + 1}/{n}  ({time.time() - started:.0f}s)", end="", flush=True)
    writer.close()
    print(f"\r  {n} fotogrammi in {time.time() - started:.1f}s")
    contact_sheet(keys, out_dir / f"{name}_contact.png", cols=10, title=f"{name}  {dur:.1f}s  (un fotogramma ogni 0,5 s)")

    # loop: il fotogramma a t = durata (che seguirebbe l'ultimo) deve essere identico al fotogramma 0
    f0, fend = list(frames(spec, [0.0, dur]))
    g0, gend = post(f0.copy(), 0.0, video, anc[0]), post(fend.copy(), dur, video, anc[-1])
    overlay.draw(g0, 0.0, 0)
    overlay.draw(gend, dur, len(anc) - 1)
    loop_scene = int(np.any(f0 != fend, axis=-1).sum())
    loop_gfx = int(np.any(g0 != gend, axis=-1).sum())
    step = int(np.any(first != last, axis=-1).sum())
    sheet = np.concatenate([first, last, g0, gend], 1)
    Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST).save(out_dir / f"{name}_loop.png")
    info = probe(out)
    res = {"file": str(out), "frames": n, "fps": fps, "seconds": time.time() - started, "probe": info,
           "loop_scene_px": loop_scene, "loop_graphics_px": loop_gfx, "last_to_first_step_px": step,
           "audio": {"rms": rms, "peak": peak, "aac_peak": aac}}
    print(f"  loop: t=0 vs t={dur:g}: {loop_scene} pixel diversi (scena), {loop_gfx} (con grafica); "
          f"ultimo->primo fotogramma: {step} pixel in movimento")
    print(f"OK {out} {info['width']}x{info['height']} {info['fps']:.0f} fps {info['duration']:.2f}s")
    (out_dir / f"{name}_report.json").write_text(json.dumps(res, indent=1, default=str))
    return res

"""Scrittura MP4 tramite ffmpeg.

I fotogrammi arrivano a risoluzione nativa (270x480, RGB uint8) e vengono
ingranditi 4x con nearest neighbor (np.repeat), quindi i pixel restano
blocchi perfetti 4x4. Export: H.264, yuv420p, 30 fps, AAC, +faststart.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np

NATIVE_W, NATIVE_H = 270, 480
SCALE = 4
OUT_W, OUT_H = NATIVE_W * SCALE, NATIVE_H * SCALE
FPS = 30


def upscale(frame: np.ndarray, k: int = SCALE) -> np.ndarray:
    """Ingrandimento nearest neighbor intero (nessuna interpolazione)."""
    return np.repeat(np.repeat(frame, k, axis=0), k, axis=1)


class VideoWriter:
    """Apre ffmpeg in pipe e riceve fotogrammi nativi uno alla volta."""

    def __init__(self, path: str | Path, fps: int = FPS, audio: str | Path | None = None,
                 duration: float | None = None, crf: int = 14, size: tuple[int, int] = (NATIVE_W, NATIVE_H),
                 scale: int = SCALE):
        self.size = size
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "-",
        ]
        if audio:
            cmd += ["-i", str(audio)]
        else:
            # traccia audio silenziosa: l'MP4 ha sempre una traccia AAC
            cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
        cmd += [
            # ingrandimento 4x nearest neighbor fatto da ffmpeg (pixel nitidi)
            "-vf", f"scale={size[0] * scale}:{size[1] * scale}:flags=neighbor",
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
            "-tune", "animation", "-pix_fmt", "yuv420p", "-r", str(fps),
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart",
        ]
        if not duration:
            cmd += ["-shortest"]            # con la durata data, -shortest a volte tagliava l'ultimo fotogramma
        if duration:
            cmd += ["-t", f"{duration + 0.5 / fps:.3f}"]       # mezzo fotogramma in piu': altrimenti 10,7 s -> 320 fotogrammi invece di 321
        cmd += [str(self.path)]
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        self.count = 0

    def write(self, frame: np.ndarray) -> None:
        assert frame.shape == (self.size[1], self.size[0], 3), frame.shape
        self.proc.stdin.write(np.ascontiguousarray(frame, dtype=np.uint8).tobytes())
        self.count += 1

    def close(self) -> None:
        self.proc.stdin.close()
        if self.proc.wait() != 0:
            raise RuntimeError("ffmpeg ha restituito un errore")


def probe(path: str | Path) -> dict:
    """Riassunto ffprobe: dimensioni, fps, durata, codec, audio."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True, check=True).stdout
    data = json.loads(out)
    info = {"duration": float(data["format"]["duration"]), "audio": False}
    for s in data["streams"]:
        if s["codec_type"] == "video":
            num, den = s["r_frame_rate"].split("/")
            info.update(width=s["width"], height=s["height"], fps=float(num) / float(den),
                        vcodec=s["codec_name"], pix_fmt=s["pix_fmt"],
                        frames=int(s.get("nb_frames", 0)))
        elif s["codec_type"] == "audio":
            info.update(audio=True, acodec=s["codec_name"])
    return info

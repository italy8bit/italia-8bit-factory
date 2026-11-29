"""Controllo ambiente: python, numpy, Pillow, ffmpeg."""
from __future__ import annotations

import shutil
import subprocess
import sys


def check(verbose: bool = True) -> bool:
    ok = True
    lines = [f"python  {sys.version.split()[0]}"]
    try:
        import numpy
        lines.append(f"numpy   {numpy.__version__}")
    except ImportError:
        lines.append("numpy   MANCANTE  (pip install numpy)")
        ok = False
    try:
        import PIL
        lines.append(f"Pillow  {PIL.__version__}")
    except ImportError:
        lines.append("Pillow  MANCANTE  (pip install Pillow)")
        ok = False
    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool):
            v = subprocess.run([tool, "-version"], capture_output=True, text=True).stdout.split("\n")[0]
            lines.append(f"{tool:7s} {v.split()[2]}")
        else:
            lines.append(f"{tool:7s} MANCANTE  (apt-get install ffmpeg)")
            ok = False
    if verbose:
        print("\n".join(lines))
    return ok


if __name__ == "__main__":
    sys.exit(0 if check() else 1)

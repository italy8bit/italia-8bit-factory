"""Video di prova di Alex "ricco" (540x960 -> 1080x1920, senza audio). Uso: python3 -m manifesto.prova_alex [parla|mostra]
Scene in scene/alex.js. Esce in output/alex_3d/<scena>.mp4 (non va nel repository: si rifa' con questo comando, circa 2 minuti)."""
import subprocess
import sys
from pathlib import Path

from .video import disegna

SECONDI = {"parla": 11, "mostra": 8}


def gira(scena="parla"):
    fuori = Path(__file__).resolve().parent.parent / "output" / "alex_3d" / f"{scena}.mp4"; fuori.parent.mkdir(parents=True, exist_ok=True)
    lavoro = dict(file="alex", nome=scena, w=540, h=960, tempi=[i / 30 for i in range(SECONDI[scena] * 30)], opz=dict(ora="mattina", ricco=1))
    F = disegna([lavoro], processi=4)[0][0][..., :3]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "540x960", "-r", "30", "-i", "-",
                    "-vf", "scale=1080:1920:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "16",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(fuori)], input=F.tobytes(), check=True)
    print(fuori); return fuori


if __name__ == "__main__":
    gira(*sys.argv[1:2])

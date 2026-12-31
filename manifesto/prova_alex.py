"""Video di prova di Alex "ricco" (540x960 -> 1080x1920). Uso: python3 -m manifesto.prova_alex [parla|mostra|voce]   (solo "voce" ha l'audio)
Scene in scene/alex.js. Esce in output/alex_3d/<scena>.mp4 (non va nel repository: si rifa' con questo comando, circa 2 minuti)."""
import json
import subprocess
import sys
from pathlib import Path

from .video import disegna

SECONDI = {"parla": 11, "mostra": 8, "voce": 9.5}
QUI = Path(__file__).resolve().parent
# la voce vera della scena "voce": la registrazione e i suoi pezzi [da, a, quando comincia nel video]; la bocca letta da quei pezzi sta in voci/alex_parla.json
VOCE, PEZZI = QUI.parent / "audio" / "voice" / "columbus_v2" / "voce.wav", [(10.05, 16.55, .55), (92.40, 93.27, 7.75)]


def audio(sec):
    """Gli argomenti di ffmpeg per montare i pezzi di voce al loro posto."""
    f = "".join(f"[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b - a - .012:.3f}:d=0.012,adelay={int(q * 1000)}:all=1[v{i}];" for i, (a, b, q) in enumerate(PEZZI))
    f += "".join(f"[v{i}]" for i in range(len(PEZZI))) + f"amix={len(PEZZI)}:normalize=0,aresample=48000:async=1:first_pts=0,apad,atrim=0:{sec},loudnorm=I=-14:TP=-1.5,aresample=48000[a]"
    return ["-i", str(VOCE)], ["-filter_complex", f, "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]


def gira(scena="parla"):
    fuori = Path(__file__).resolve().parent.parent / "output" / "alex_3d" / f"{scena}.mp4"; fuori.parent.mkdir(parents=True, exist_ok=True)
    lavoro = dict(file="alex", nome=scena, w=540, h=960, tempi=[i / 30 for i in range(int(SECONDI[scena] * 30))], opz=dict(ora="mattina", ricco=1) | (dict(voce=json.loads((QUI / "voci" / "alex_parla.json").read_text()), da=0) if scena == "voce" else {}))
    F = disegna([lavoro], processi=4)[0][0][..., :3]
    su, giu = audio(SECONDI[scena]) if scena == "voce" else ([], [])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "540x960", "-r", "30", "-i", "-", *su,
                    "-vf", "scale=1080:1920:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "16",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", *giu, str(fuori)], input=F.tobytes(), check=True)
    print(fuori); return fuori


if __name__ == "__main__":
    gira(*sys.argv[1:2])

"""Santa Lucia: MONTAGGIO del video completo (circa 60 s) dai pezzi gia' renderizzati.

python3 -m tools.santa_lucia_video  ->  output/santa_lucia/santa_lucia_60.mp4 (+ _contact.png)

1. Video: i pezzi in ordine S.PIECES (output/santa_lucia/pezzoN_<nome>.mp4) uniti senza ricodifica (concat).
2. Audio: rifatto da zero per tutto il video, cosi' non ci sono stacchi: la musica originale
   (engine/audio/song_santalucia.py) sotto, gli effetti e la voce di ogni pezzo (letti da <pezzo>_audio.json)
   spostati all'inizio del pezzo, piu' un "whoosh" a ogni taglio (passaggio tra i pezzi).
3. Controlli: ffprobe, picco e volume (astats), foglio di contatto ogni 2 s.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

from engine import contact
from engine.audio import song_santalucia as SONG
from engine.audio import synth
from engine.audio import voice as V
from engine.video import probe
from tools import santa_lucia_common as S

DIR = Path("output/santa_lucia")
FILES = {"borgo": "pezzo1_borgo", "siracusa": "pezzo2_siracusa", "leggende": "pezzo3_leggende", "sole": "pezzo4_sole",
         "palermo": "pezzo5_palermo", "viaggio": "pezzo6_viaggio", "venezia": "pezzo7_venezia", "finale": "pezzo8_finale"}


FX_GAIN = 0.4
VOCE_EXT = Path("audio/voce_esterna/santa_lucia")     # 01_borgo.wav ... 10_finale.wav (vedi docs/santa_lucia/voce_esterna.md)


def split_single(names):
    """Un file unico (tutte.*) con le 10 frasi separate da circa 2 s di silenzio -> 01_borgo.wav ... 10_finale.wav."""
    if not VOCE_EXT.exists() or sorted(VOCE_EXT.glob("01_*")):
        return
    one = sorted(VOCE_EXT.glob("tutte.*"))
    if not one:
        return
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(one[0]), "-ac", "1", "-ar", str(V.SR), "-f", "f32le",
                          "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    hop = V.SR // 50                                    # finestre da 20 ms
    env = np.array([np.abs(x[i:i + hop]).max() for i in range(0, len(x) - hop, hop)])
    loud = env > max(0.02, env.max() * 0.04)
    segs, start, quiet = [], None, 0
    for k, on in enumerate(loud):
        if on:
            start = k if start is None else start
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet >= 50:                             # 1 s di silenzio = fine della frase
                segs.append((start, k - quiet + 1))
                start, quiet = None, 0
    if start is not None:
        segs.append((start, len(loud)))
    assert len(segs) == len(names), f"nel file unico trovo {len(segs)} frasi invece di {len(names)}"
    import wave
    for k, ((a, b), n) in enumerate(zip(segs, names)):
        clip = x[max(0, a * hop - hop):(b + 2) * hop]
        with wave.open(str(VOCE_EXT / f"{k + 1:02d}_{n}.wav"), "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(V.SR)
            w.writeframes((np.clip(clip, -1, 1) * 32767).astype("<i2").tobytes())
    print(f"file unico diviso in {len(segs)} frasi")


def external_voice(total, voice):
    """Voce esterna: per ogni frase dei pezzi cerca il file della sua battuta (<nome>.wav, oppure NN_<nome>.*) e lo
    mette allo stesso tempo, al posto di Piper. Se non c'e' nessun file restituisce None (si usa Piper)."""
    from tools import santa_lucia_testo as T
    by_text = {b[1]: b[0] for b in T.BATTUTE}
    split_single([b[0] for b in T.BATTUTE])

    def find(name):
        if not VOCE_EXT.exists():
            return None
        hit = sorted(VOCE_EXT.glob(f"{name}.*")) + sorted(VOCE_EXT.glob(f"[0-9][0-9]_{name}.*"))
        return hit[0] if hit else None

    names = [by_text.get(v[1]) for v in voice]
    files = [find(n) if n else None for n in names]
    if not any(files):
        return None
    assert all(files), f"voce esterna incompleta: mancano {[n for n, f in zip(names, files) if not f]}"
    # la voce B e' un po' piu' lenta del previsto: le frasi partono al loro tempo, ma mai prima che sia finita la
    # precedente (+0,15 s); tutta la voce accelera insieme (senza cambiare tono) quanto basta per finire entro il video.
    raw = [V.load_external(f) for f in files]
    starts = [v[0] for v in voice]
    for tempo in np.arange(1.0, 1.181, 0.01):
        plan, end = [], 0.0
        for t, c in zip(starts, raw):
            t0 = max(t - 0.1, end + 0.15) if plan else max(0.15, t - 0.1)
            end = t0 + len(c) / V.SR / tempo
            plan.append(t0)
        if end <= total - 0.12:
            break
    print(f"voce esterna: accelerata x{tempo:.2f}, finisce a {end:.2f} s")
    track = np.zeros(int(total * V.SR))
    for t0, t, f in zip(plan, starts, files):
        clip = V.load_external(f, tempo=tempo)
        print(f"  {f.name}: {t0:.2f}-{t0 + len(clip) / V.SR:.2f} s (previsto {t:.2f})")
        i0 = int(t0 * V.SR)
        n = min(len(clip), len(track) - i0)
        track[i0:i0 + n] += clip[:n]
    return track


def main(out=DIR / "santa_lucia_60.mp4"):
    cues, voice, t0 = [], [], 0.0
    for name, dur in S.PIECES:
        side = json.loads((DIR / f"{FILES[name]}_audio.json").read_text())
        assert abs(side["dur"] - dur) < 1e-6, (name, side["dur"], dur)
        cues += [(t0 + c[0], c[1]) for c in side["cues"] if c[0] < dur - 0.05]
        voice += [(t0 + v[0], *v[1:]) for v in side["voice"]]
        if t0 > 0:
            cues.append((t0 - 0.12, "whoosh"))            # passaggio tra i pezzi
        t0 += dur
    total = t0
    print(f"durata {total:.2f} s, {len(cues)} effetti, {len(voice)} frasi")
    # video: concat senza ricodifica
    lst = DIR / "_concat.txt"
    lst.write_text("".join(f"file '{(DIR / (FILES[n] + '.mp4')).resolve()}'\n" for n, _ in S.PIECES))
    silent = DIR / "_video.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-an", "-c:v", "copy", str(silent)], check=True)
    # audio di tutto il video
    wav = DIR / "_audio.wav"
    ext = external_voice(total, voice)
    # gerarchia dei suoni (Giulio, 12/12): 1 voce, 2 musica, 3 effetti (effetti a -8 dB, sotto la musica)
    _, peak = synth.mix_safe(total, cues, wav, voice=V.track(total, voice) if ext is None else ext,
                             song=SONG.track(total), fx_gain=FX_GAIN)
    print(f"picco AAC: {peak:.2f} dBFS")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(silent), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)],
                   check=True)
    for p in (lst, silent, wav):
        p.unlink(missing_ok=True)
    print(probe(str(out)))
    # foglio di contatto: un fotogramma ogni 2 s
    keys = []
    for k in range(int(total // 2) + 1):
        t = min(k * 2.0 + 0.5, total - 0.1)
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(out), "-frames:v", "1",
                              "-vf", "scale=360:640:flags=neighbor", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True, check=True).stdout
        keys.append((t, np.frombuffer(raw, np.uint8).reshape(640, 360, 3)))
    contact.contact_sheet(keys, str(out).replace(".mp4", "_contact.png"), cols=8, title="Santa Lucia - video completo")
    # loop: primo e ultimo fotogramma devono coincidere (il finale si scioglie nella mappa d'inizio)
    def grab(sel):
        return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(out), "-vf", sel + ",scale=360:640:flags=neighbor",
                                             "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                            capture_output=True, check=True).stdout, np.uint8).astype(int)
    a = grab("select=eq(n\\,0)")
    tail = subprocess.run(["ffmpeg", "-loglevel", "error", "-sseof", "-0.3", "-i", str(out), "-vf", "scale=360:640:flags=neighbor",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    b = np.frombuffer(tail[-a.size:], np.uint8).astype(int)            # l'ultimo fotogramma
    print(f"loop: differenza media primo/ultimo fotogramma = {np.abs(a - b).mean():.2f} (0 = identici, <2 = solo compressione)")
    st = subprocess.run(["ffmpeg", "-i", str(out), "-af", "astats", "-f", "null", "-"], capture_output=True, text=True).stderr
    for line in st.splitlines():
        if "Overall" in line or ("RMS level dB" in line or "Peak level dB" in line):
            print(line.split("]")[-1].strip())


def anteprima(name):
    """Anteprima di UN pezzo con la voce vera (esterna), la musica nel suo punto e gli effetti piu' bassi:
    output/santa_lucia/anteprima_<pezzo>.mp4 (per far vedere una modifica senza rifare tutto il video)."""
    side = json.loads((DIR / f"{FILES[name]}_audio.json").read_text())
    dur = side["dur"]
    t0 = S.start(name)
    song = SONG.track(S.TOTAL)[int(t0 * V.SR):int((t0 + dur) * V.SR)]
    voice = [tuple(v) for v in side["voice"]]
    ext = external_voice(dur, voice)
    wav = DIR / "_anteprima.wav"
    synth.mix_safe(dur, [tuple(c) for c in side["cues"]], wav, voice=ext, song=song, fx_gain=FX_GAIN)
    out = DIR / f"anteprima_{name}.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(DIR / (FILES[name] + ".mp4")), "-i", str(wav),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", str(out)], check=True)
    wav.unlink(missing_ok=True)
    print(probe(str(out)))
    return out


def social(src=DIR / "santa_lucia_60.mp4", out=DIR / "SANTA_LUCIA_SOCIAL.mp4"):
    """Versione da caricare su Instagram Reels, YouTube Shorts e TikTok: 1080x1920 (9:16), 30 fps, 60,0 s,
    H.264 High 4.2 yuv420p (BT.709), AAC 48 kHz stereo 256k, +faststart, file piu' leggero (crf 18)."""
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-c:v", "libx264", "-preset", "slow",
                    "-crf", "18", "-maxrate", "25M", "-bufsize", "50M", "-profile:v", "high", "-level", "4.2",
                    "-pix_fmt", "yuv420p", "-r", "30", "-g", "30", "-colorspace", "bt709", "-color_primaries", "bt709",
                    "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                    "-movflags", "+faststart", "-metadata", "title=Santa Lucia in 60 secondi - @8bititaly", str(out)],
                   check=True)
    print(probe(str(out)), f"{out.stat().st_size / 1e6:.1f} MB")
    cover = DIR / "SANTA_LUCIA_COPERTINA.png"           # copertina: fotogramma della tenuta eroe a Venezia
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "3.2", "-i", str(src), "-frames:v", "1", str(cover)],
                   check=True)
    print(cover)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "anteprima":
        anteprima(sys.argv[2])
    else:
        main()
        social()

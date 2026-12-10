"""Video in un mondo 3D continuo (three.js) con grafica, audio e controlli come i video 2D.

Il JSON del video ha un blocco "world3d" (luogo, camera a chiavi, rallentatore, battute della voce,
punti di aggancio per la grafica) e una lista "scenes" usata SOLO per tagliare il tempo in segmenti
con i loro sottotitoli ed eventi grafici (il mondo e la camera non si interrompono mai).

Tempo di animazione (tau): integrale della velocità ("speed", come le scene 2D). Per il loop,
tau viene corretto con dolcezza nella parte finale così all'ultimo fotogramma vale 0 (modulo
"loop_period"): tutte le animazioni d'ambiente sono periodiche e tornano identiche al primo fotogramma.
"""
from __future__ import annotations

import math
import numpy as np
from pathlib import Path

from engine.camera import Camera

FPS = 30


def duration(spec: dict) -> float:
    beat = 60.0 / float(spec.get("bpm", 120))
    return sum(float(s["beats"]) * beat if "beats" in s else float(s["duration"]) for s in spec["scenes"])


def speed_camera(spec: dict) -> Camera:
    w = spec["world3d"]
    return Camera.from_spec({"speed": w.get("speed", [{"t": 0, "speed": 1}])}, FPS)


def _raw_tau(spec: dict, t: float) -> float:
    return speed_camera(spec).tau(t)


def anim_time(spec: dict, t: float) -> float:
    w = spec["world3d"]
    P = float(w.get("loop_period", 0) or 0)
    if not P:
        return _raw_tau(spec, t)
    last = duration(spec) - 1.0 / FPS
    end = _raw_tau(spec, last)
    delta = (-end) % P
    if delta > P / 2:
        delta -= P
    r0 = max(0.0, float(w.get("loop_ramp_start", last - 5.5)))     # mai prima di 0: al primo fotogramma tau = 0
    x = min(max((t - r0) / (last - r0), 0.0), 1.0)
    return _raw_tau(spec, t) + delta * (x * x * (3 - 2 * x))


def world_spec(spec: dict) -> dict:
    """Parametri per la pagina three.js: camera (ultima chiave = primo fotogramma se loop), voce, brew in tau."""
    w = dict(spec["world3d"])
    total = duration(spec)
    if w.get("camera") and isinstance(w["camera"][0], dict):      # chiavi {t, eye, target, mm}; altri luoghi usano liste proprie
        cam = [dict(k) for k in w["camera"]]
        if spec.get("loop", True) and cam[-1]["t"] >= total - 1e-6:
            cam[-1]["t"] = total - 1.0 / FPS
        w["camera"] = cam
    w["loopT"] = total - 1.0 / FPS            # periodo della deriva della camera = durata del loop
    from engine import style as STYLE
    cfg = STYLE.of(spec)
    if cfg["name"] != "v1":                    # stile v2: risoluzione, materiali e post-filtro dello stile
        w["width"], w["height"] = cfg["width"], cfg["height"]
        w["style"], w["styleCfg"], w["stylePost"] = cfg["name"], cfg, cfg["post"]
        if cfg.get("glow"):
            w["glowMask"] = 1
        if cfg.get("soft_shadows"):
            w["softShadows"] = 1
        if cfg.get("ao"):
            w["ao"] = cfg["ao"]
        if cfg.get("render"):                     # v3: render più grande, palette decisa dopo
            w["width"], w["height"] = cfg["render"]
            w["noPalette"] = 1
        skc = spec.get("sky") or w.get("sky") or "auto"       # in v2 c'è sempre un cielo della libreria
        w["skyKey"] = 1
        if skc:
            import json as _j
            from engine.gfx import sky as SKY
            ALL = _j.loads((Path(__file__).resolve().parents[1] / "styles" / "lights.json").read_text())
            if isinstance(skc, dict) and skc.get("timeline"):      # passaggi graduali tra orari
                nm = skc["timeline"][0][1]
                w["light"] = {"timeline": [[float(tt), ALL[n]] for tt, n in skc["timeline"]]}
            else:
                nm = SKY.resolve(skc, spec)["name"]
                w["light"] = ALL[nm]
            L = ALL[nm]
            w["stylePost"] = dict(cfg["post"], fogColor=L["fog"], fogNear=L["fog_near"], fogFar=L["fog_far"],
                                  fogMax=L["fog_max"], rim=L["rim"])
    if spec.get("sky") or w.get("sky"):        # cielo 2D dalla libreria: la pagina lascia il cielo in colore chiave
        from engine.gfx import sky as SKY
        w["skyKey"] = 1
        w["skyName"] = SKY.resolve(spec.get("sky") or w.get("sky"), spec)["name"]   # i luoghi possono adattare la luce
    if "brew" in w:
        w["brew"] = [anim_time(spec, float(x)) for x in w["brew"]]
    return w


KEY = np.array([255, 0, 255], np.uint8)


def sky_backdrop(spec: dict):
    """Cielo + nuvole della libreria per questo video (o None). "sky" nel JSON del video o in world3d."""
    cfg = spec.get("sky") or spec.get("world3d", {}).get("sky")
    if not cfg and spec.get("style") in ("v2", "v3"):
        cfg = "auto"
    if not cfg:
        return None
    from engine.gfx import sky as SKY
    period = spec["world3d"].get("loop_period") if spec.get("loop", True) else None
    ws = world_spec(spec)
    from engine import style as STYLE
    st = STYLE.of(spec)
    w, h = (int(st["width"]), int(st["height"])) if ws.get("style") in ("v2", "v3") else (int(ws["width"]), int(ws["height"]))
    return SKY.Backdrop(cfg, spec, period=float(period) if period else None, w=w, h=h,   # alla risoluzione d'USCITA
                        soft=ws.get("style") in ("v2", "v3"))


def put_sky(fr, backdrop, t):
    """Sostituisce il colore chiave con il cielo della libreria."""
    if backdrop is None:
        return fr
    m = (fr == KEY).all(-1)
    if m.any():
        fr = fr.copy()
        sk = backdrop.frame(t)
        if sk.shape[:2] != fr.shape[:2]:              # v3: il mondo è renderizzato più grande del video
            from PIL import Image
            sk = np.asarray(Image.fromarray(sk).resize((fr.shape[1], fr.shape[0]), Image.BILINEAR))
        fr[m] = sk[m]
    return fr


def finish_frame(raw, spec, backdrop, t):
    """Fotogramma finito della scena: cielo, filtri dello stile (denoise, glow, finitura v3) e di nuovo il cielo
    pulito sopra, così i filtri non lo trasformano in fasce piene (il cielo resta una sfumatura continua)."""
    ng = noglow_mask(raw, spec)
    key = (raw == KEY).all(-1)
    fr = style_glow(put_sky(raw, backdrop, t), spec, ng)
    if backdrop is None or not backdrop.soft or not key.any():
        return fr
    if key.shape != fr.shape[:2]:
        from PIL import Image
        key = np.asarray(Image.fromarray(key.astype(np.uint8) * 255).resize((fr.shape[1], fr.shape[0]), Image.NEAREST)) > 127
    sk = backdrop.frame(t)
    e = estate_amount(spec)
    if e:                                             # cielo blu mediterraneo, sempre a sfumatura continua
        from engine.gfx.grade import estate as summer
        sk = summer(sk, e)
    fr = fr.copy(); fr[key] = sk[key]
    return fr


def noglow_mask(fr, spec):
    """Pixel degli oggetti segnati userData.noGlow (bit basso del blu, solo stile v2): da leggere PRIMA di put_sky."""
    from engine import style as STYLE
    if not STYLE.of(spec).get("glow"):
        return None
    return ((fr[..., 2] & 1) == 1) & ~(fr == KEY).all(-1)


def style_glow(fr, spec, noglow=None):
    """Stile v2: glow a pixel sulle luci vere, con la forza scelta per il cielo del video (styles/v2.json -> glow)."""
    from engine import style as STYLE
    cfg = STYLE.of(spec)
    if cfg.get("post_mode") == "chat":           # v3: grade, glow, palette dall'immagine, uscita 360x640
        from engine.gfx import sky as SKY
        skc = spec.get("sky") or spec.get("world3d", {}).get("sky") or "auto"
        nm = skc["timeline"][0][1] if isinstance(skc, dict) and skc.get("timeline") else SKY.resolve(skc, spec)["name"]
        gw = spec.get("world3d", {}).get("guestWolf") or {}
        keep = WOLF_KEEP_BLU if gw.get("skin") == "blu" else None
        return chat_finish(fr, noglow, amount=cfg.get("grade_by_sky", {}).get(nm, 1.0), estate=estate_amount(spec, nm), keep=keep,
                           palette=spec.get("_palette_v3"), probe=spec.get("_palette_probe", False))
    if cfg.get("denoise"):                       # denoise leggero prima del glow (solo la scena, mai la grafica)
        from engine.gfx.denoise import denoise
        fr = denoise(fr, **cfg["denoise"])
    gl = cfg.get("glow")
    if not gl:
        return fr
    from engine.gfx import sky as SKY
    from engine.gfx.glow import glow
    skc = spec.get("sky") or spec.get("world3d", {}).get("sky") or "auto"
    name = skc["timeline"][0][1] if isinstance(skc, dict) and skc.get("timeline") else SKY.resolve(skc, spec)["name"]
    return glow(fr, exclude=noglow, **gl.get(name, gl["giorno"]))


WOLF_KEEP = ["#865236", "#B38459", "#F6D7A3", "#5a3424", "#c62a24", "#E08A1C"]
WOLF_KEEP_BLU = ["#3e57a2", "#2a3d78", "#5a76c4", "#1a2752", "#eedabb", "#d8bf9e", "#f9ecd6", "#2c7a44", "#48ac5c", "#84d67c",
                 "#c62a24", "#9a1e1a"]   # pelle 'blu' (prova): pelo, crema, occhi verdi, bandana


def estate_amount(spec, sky_name=None):
    """Forza del grade "estate" (base dello stile v3 dal 3/12, dosata per orario in styles/v3.json -> estate_by_sky).
    `"palette": "base"` nel JSON del video lo spegne; `"palette": "estate"` lo forza anche negli stili che non lo hanno."""
    from engine import style as STYLE
    doses = STYLE.of(spec).get("estate_by_sky") or ({"alba": 0.45, "giorno": 1.0, "tramonto": 0.35, "notte": 0.3}
                                                    if spec.get("palette") == "estate" else None)
    if not doses or spec.get("palette") == "base":
        return 0.0
    if sky_name is None:
        from engine.gfx import sky as SKY
        skc = spec.get("sky") or spec.get("world3d", {}).get("sky") or "auto"
        sky_name = skc["timeline"][0][1] if isinstance(skc, dict) and skc.get("timeline") else SKY.resolve(skc, spec)["name"]
    return float(doses.get(sky_name, 1.0))


def chat_finish(fr, noglow=None, out=(360, 640), amount=1.0, estate=0.0, keep=None, palette=None, probe=False):
    """Finitura dello stile v3: grade (ombre blu, luci oro, vignettatura), glow caldo, palette di 56 colori,
    riduzione a 360x640 con dithering Bayer solo tra colori vicini.
    palette = 56 colori fissi del video (video_palette, dal 10/12/2026); None = ricavata da questo fotogramma.
    probe = True: restituisce l'immagine prima della palette (serve a video_palette)."""
    from PIL import Image
    from engine.gfx.glow import glow
    from engine.gfx.grade import golden, dquant
    if estate:
        from engine.gfx.grade import estate as summer
        fr = summer(fr, estate, keep=noglow)
    g = (fr.astype(np.float32) * (1 - amount) + golden(fr).astype(np.float32) * amount).astype(np.uint8)
    g = glow(g, strength=0.5, threshold=0.78, radius=6, exclude=noglow)
    small = np.asarray(Image.fromarray(g).resize(out, Image.LANCZOS)) if g.shape[1] != out[0] else g
    if probe:
        return small
    hexes = (list(palette) if palette else median56(g)) + WOLF_KEEP + (keep or [])
    return dquant(small, hexes)


def median56(img):
    """56 colori con median cut (stile v3)."""
    from PIL import Image
    pal = Image.fromarray(img).quantize(colors=56, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).getpalette()[:168]
    return ["#%02x%02x%02x" % tuple(pal[i:i + 3]) for i in range(0, 168, 3)]


def video_palette(spec, ws, backdrop, n, every=30):
    """Palette v3 FISSA per tutto il video (decisione del 10/12/2026): 56 colori ricavati da un fotogramma ogni
    secondo (più l'ultimo), prima del render. Niente colori che "ballano" tra un fotogramma e l'altro, e il loop
    resta identico perché inizio e fine usano la stessa palette. "palette": "frame" nel JSON = vecchio modo."""
    from engine import style as STYLE
    from engine.web3d import frames
    if STYLE.of(spec).get("post_mode") != "chat" or spec.get("palette") == "frame":
        return None
    idx = sorted(set(range(0, n, every)) | {n - 1})
    probe = dict(spec, _palette_probe=True)
    imgs = []
    for i, raw in zip(idx, frames(ws, [(i / FPS, anim_time(spec, i / FPS)) for i in idx])):
        imgs.append(style_glow(put_sky(raw, backdrop, i / FPS), probe, noglow_mask(raw, spec)))
    return median56(np.concatenate(imgs, axis=0))


# ---------------------------------------------------------------------------------------------
# Render completo: mondo 3D -> stabilizzatore -> grafica -> MP4 con audio
# ---------------------------------------------------------------------------------------------
class Segment:
    """Un tratto di tempo del video (per sottotitoli ed eventi). Il mondo è unico e continuo:
    il segmento sa solo dove sono i punti di aggancio e che velocità ha la camera."""

    def __init__(self, spec: dict, t0: float, dur: float, anchors: dict):
        self.t0, self.dur = t0, dur
        self._anchors = anchors                    # {t_assoluto_in_fotogrammi: {nome: (x, y)}}
        keys = speed_camera(spec).speed_keys
        local = [(k - t0, s) for k, s in keys if t0 - 1e-6 <= k < t0 + dur]
        before = [s for k, s in keys if k < t0 - 1e-6]
        if before or not local or local[0][0] > 0:
            local.insert(0, (-t0, before[-1] if before else keys[0][1]))
        self.camera = Camera.from_spec({"speed": [{"t": k, "speed": s} for k, s in local]}, FPS)

    def anchor(self, name: str, tl: float):
        f = int(round((self.t0 + tl) * FPS))
        a = self._anchors.get(f, {}).get(name)
        return None if a is None or a[0] < -999 else (int(round(a[0])), int(round(a[1])))


def render(spec: dict, out_dir: Path) -> Path:
    import time

    import numpy as np

    from engine.audio import synth
    from engine.contact import contact_sheet
    from engine.gfx.overlay import Overlay
    from engine.scene import hblur
    from engine.stabilize import Deflicker
    from engine.video import VideoWriter
    from engine.web3d import frames
    from render import loop_report, upscale_png

    total = duration(spec)
    n = int(round(total * FPS))
    ws = world_spec(spec)
    anchors: dict = {}
    timeline, t0 = [], 0.0
    for sc in spec["scenes"]:
        d = float(sc["duration"]) if "duration" in sc else float(sc["beats"]) * 60.0 / float(spec.get("bpm", 120))
        timeline.append((t0, d, Segment(spec, t0, d, anchors), sc))
        t0 += d
    overlay = Overlay(spec, timeline, FPS)
    name = spec["name"]
    # audio: musica + effetti dagli eventi + voce segnaposto 8-bit (o un file vero) con ducking
    cues = [(c.t, c.kind) for c in overlay.cues()]
    synth.MIX.update(spec.get("mix", {}))                     # livelli musica/effetti/voce, stile e sezioni della musica
    lines = ws.get("voice", [])
    voice_file = spec.get("voice_file")
    tmp = out_dir / "tmp"
    if spec["world3d"].get("voice_layout"):              # voce vera montata a tempo (es. Kokoro): bocca dal volume
        voice, lines, env = voice_from_layout(spec["world3d"]["voice_layout"], total)
        ws["voice"], ws["mouth_env"] = lines, env
        envs = getattr(voice_from_layout, "envs", {})
        if len(envs) > 1:                                  # dialogo: bocca del lupo e bocca dell'altro personaggio
            ws["mouth_env"] = envs.get("wolf", env)
            ws["mouth_env_b"] = next(v for k, v in envs.items() if k != "wolf")
        voice_file = "kokoro"
    else:
        voice = synth.load_wav(voice_file, total) if voice_file else (synth.chip_voice(lines, total) if lines else None)
    duck = [(ln["t0"] - 0.08, ln["t1"] + 0.12) for ln in lines] + [tuple(x) for x in spec["world3d"].get("music_stops", [])]
    wav_voice = tmp / f"{name}.wav"
    data, aac_peak = synth.mix_safe(total, cues, wav_voice, voice=voice, duck=duck)
    rms, peak = synth.levels(data)
    print(f"  audio: {len(cues)} effetti, voce {'file' if voice_file else '8-bit segnaposto' if lines else 'nessuna'}, RMS {rms:.1f} dB, "
          f"picco {peak:.1f} dBFS (dopo AAC {aac_peak:.1f})")
    wav_novoice = tmp / f"{name}_novoice.wav"
    if lines:
        synth.mix_safe(total, cues, wav_novoice, voice=None, duck=duck)

    out = out_dir / f"{name}.mp4"
    from engine import style as STYLE
    scfg = STYLE.of(spec)
    outW, outH = (360, 640) if scfg.get("render") else (int(ws["width"]), int(ws["height"]))
    writer = VideoWriter(out, FPS, wav_voice, n / FPS, size=(outW, outH), scale=int(scfg["scale"]))
    ascale = outW / int(ws["width"])
    ov2 = None
    if scfg["hud"] == "v2":
        from engine.gfx.hud_v2 import OverlayV2
        ov2 = OverlayV2(spec, timeline, FPS)
    whips = ws.get("whips", [])
    stab = Deflicker()
    backdrop = sky_backdrop(spec)
    if backdrop is not None:
        print(f"  cielo: {backdrop.cfg['name']} (libreria assets/sky), nuvole {'si' if backdrop.clouds else 'no'}")
    every = float(spec.get("contact_every", 1.0))
    key_frames = {int(round(k * FPS)) for k in np.arange(0, total, every)} | {n - 1}
    keys, ends, written = [], {}, 0
    started = time.time()

    def emit(fr):
        nonlocal written
        if fr is None:
            return
        ng = noglow_mask(fr, spec)
        fr = finish_frame(fr, spec, backdrop, written / FPS)
        if written == 0:
            ends["scene_first"] = fr.copy()
        ends["scene_last"] = fr.copy()
        fr = fr.copy()
        if ov2 is not None:
            ov2.draw(fr, written / FPS, {k: (v[0] * ascale, v[1] * ascale) for k, v in anchors.get(written, {}).items()})
        else:
            overlay.draw(fr, written / FPS)
        if written == 0:
            ends["first"] = fr
            if ov2 is not None:
                from PIL import Image as _I
                _I.fromarray(fr).resize((1080, 1920), _I.NEAREST).save(out_dir / f"{name}_frame0.png")
            else:
                upscale_png(fr, out_dir / f"{name}_frame0.png")
        ends["last"] = fr
        writer.write(fr)
        if written in key_frames:
            keys.append((written / FPS, fr))
        written += 1

    pal = video_palette(spec, ws, backdrop, n)
    if pal:
        spec = dict(spec, _palette_v3=pal)
        print(f"  palette v3 fissa per il video: {len(pal)} colori")
    times = [(i / FPS, anim_time(spec, i / FPS)) for i in range(n)]
    for i, (img, anc) in enumerate(frames(ws, times, with_anchors=True)):
        anchors[i] = anc
        t = i / FPS
        fast = any(a - 0.05 <= t <= b + 0.05 for a, b in whips)
        for a, b in whips:                      # scia di movimento solo orizzontale durante il whip-pan
            if a <= t <= b:
                img = hblur(img, int(round(46 * math.sin(math.pi * (t - a) / (b - a)))))
        emit(stab.push(img, None, not fast))
        if i % 30 == 0:
            print(f"\r  fotogramma {i + 1}/{n}", end="", flush=True)
    emit(stab.flush())
    writer.close()
    print(f"\r  {n} fotogrammi in {time.time() - started:.1f}s (stabilizzati {stab.fixed} pixel isolati)")
    # versione senza voce (per aggiungere la voce vera nell'app): stesso video, altro audio
    import subprocess
    if lines:
      subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-i", str(wav_novoice), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
                    str(out_dir / f"{name}_novoice.mp4")], check=True)
    contact_sheet(keys, out_dir / f"{name}_contact.png", cols=6, title=f"{name}  ({total:.1f}s)")
    loop_report(spec, ends, out_dir)
    if lines:
        write_voice_script(spec, out_dir / f"{name}_voice.srt")
    if spec.get("caption"):
        (out_dir / f"{name}_caption.txt").write_text(spec["caption"] + "\n", encoding="utf-8")
    return out


def write_voice_script(spec: dict, path: Path) -> Path:
    """Copione della voce con i tempi esatti (SRT): per registrare o generare la voce del lupo a tempo."""
    def ts(x):
        ms = int(round(x * 1000))
        return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
    out = []
    for i, ln in enumerate(spec["world3d"].get("voice", []), 1):
        out.append(f"{i}\n{ts(ln['t0'])} --> {ts(ln['t1'])}\n{ln['text']}\n")
    path.write_text("\n".join(out), encoding="utf-8")
    return path


def voice_from_layout(layout_path: str, total: float):
    """Battute registrate (WAV) messe ai loro tempi: layout.json [{id, t0, t1, text, beeps}] e lines.json (file per id)
    nella stessa cartella. Restituisce (traccia stereo 48 kHz, battute {t0,t1,text} per il lip sync, apertura della
    bocca per fotogramma 0..1). Le parti in "beeps" sono sostituite da un beep chiptune (la bocca si muove lo stesso)."""
    import json as _json
    import re as _re
    import subprocess as _sp

    import numpy as np

    from engine.audio import synth
    SR = synth.SR
    d = Path(layout_path).parent
    meta = {x["id"]: x for x in _json.loads((d / "lines.json").read_text())}
    files = {k: v["file"] for k, v in meta.items()}
    lay = _json.loads(Path(layout_path).read_text())
    buf = np.zeros((int(total * SR), 2))
    who_buf: dict = {}                                          # una traccia per chi parla (bocche separate)
    beeps, lines = [], []
    for ln in lay:
        raw = _sp.run(["ffmpeg", "-v", "error", "-i", str(d / files[ln["id"]]), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                      capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
        x = x * float(ln.get("gain", 1.0))
        i0 = int(ln["t0"] * SR); n = min(len(x), len(buf) - i0)
        who = ln.get("who", meta[ln["id"]].get("who", "wolf"))
        if n > 0:
            buf[i0:i0 + n] += x[:n]
            who_buf.setdefault(who, np.zeros_like(buf))[i0:i0 + n] += x[:n]
        for a, b in ln.get("beeps", []):
            beeps.append((ln["t0"] + a, ln["t0"] + b))
        txt = _re.sub(r"\{/?beep\}|\*|\(pausa( lunga)?\)|\[[^\]]*\]", "", ln["text"]).strip()
        lines.append({"t0": ln["t0"], "t1": ln["t0"] + n / SR, "text": txt, "who": who})
    speech = np.abs(buf).max(axis=1) > 0.01
    rms = np.sqrt((buf[speech] ** 2).mean()) if speech.any() else 1.0
    buf *= 10 ** (-16 / 20) / rms                              # voce a -16 dB RMS mentre parla
    # bocca: volume per fotogramma (finestra di 2 fotogrammi), normalizzato e con un po' di compressione
    hop = SR // FPS
    nfr = int(total * FPS)
    gain = 10 ** (-16 / 20) / rms

    def mouth(b):
        e = np.array([np.sqrt((b[max(0, i * hop - hop // 2): i * hop + hop + hop // 2] ** 2).mean()) for i in range(nfr)])
        v = np.clip(e / (np.percentile(e[e > 1e-4], 90) + 1e-9), 0, 1) ** 0.7 if (e > 1e-4).any() else e
        v[e < 0.004] = 0
        return v
    env = mouth(buf)
    voice_from_layout.envs = {w: [round(float(v), 3) for v in mouth(b * gain)] for w, b in who_buf.items()}
    for a, b in beeps:                                          # beep chiptune sopra la parolaccia
        i0, i1 = int(a * SR), int(b * SR)
        buf[i0:i1] = 0
        k = i1 - i0
        tone = synth.square(np.full(k, 1000.0), k / SR, 0.5) * synth.env(k, 0.005, k / SR, 1.0, 0.01) * 0.22
        buf[i0:i1, 0] += tone; buf[i0:i1, 1] += tone
    return np.clip(buf, -1, 1), lines, [round(float(v), 3) for v in env]

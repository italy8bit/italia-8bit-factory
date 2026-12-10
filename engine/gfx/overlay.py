"""Livello grafico sopra la scena, guidato dai dati del video.

Ogni scena nel JSON può avere:
  "subtitle": "testo con *parola chiave*"
  "events": [ {"type": ..., "beat": n, "dur": n, ...}, ... ]   (tempi in battute, relativi alla scena)

1 battuta = 15 fotogrammi = 0,5 s a 30 fps (120 BPM). Tipi di evento:
  banner   text ("riga1|riga2", *chiave*), dur
  badge    number, dur
  callout  text, at [u,v] (coordinate del piano medio, segue la camera), box [x,y], tab (colore), dur
  pop      text (POP!, CLICK!, x2...), at [u,v]: parola + onda d'urto + scintille
  rings    at [u,v], dur          anelli concentrici
  shock    at [u,v]               cerchio d'urto
  burst    at [u,v]               scintille/particelle
  dashed   at [u,v], r [rx,ry], dur   ellisse tratteggiata che ruota
  counter  values [...], every (battute per valore), unit, y, dur   contatore LCD grande
  gauge    from, to (0..1), label ("{v}°C" con v da vmin a vmax), vmin, vmax, at [x,y] schermo, dur
  hud      label, counter       sovrascrive l'HUD per la durata (color; clock [[battuta, "HH:MM"], ...])
  sfx      sound                solo suono (nessuna grafica)
  title    text ('riga1|riga2', *chiave*), y, dur   titolo grande pop-up
"at" può anche essere il nome di un punto di aggancio del mondo 3D (la scena espone anchor(nome, t)).
"sound" su qualunque evento sostituisce il suono predefinito del tipo. "subtitle" può essere una lista.
Il motore non contiene nulla di specifico di un singolo video.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import components as C
from . import draw as D

BEAT_FRAMES = 15


@dataclass
class Cue:
    """Evento sonoro/grafico assoluto (per l'audio della Fase 5)."""
    t: float
    kind: str


class Overlay:
    def __init__(self, spec: dict, timeline: list, fps: int = 30):
        self.fps = fps
        self.beat = 60.0 / float(spec.get("bpm", 120))     # secondi per battuta
        self.spec = spec
        self.timeline = timeline           # [(t0, dur, scena, spec_scena)]
        self.total = sum(d for _, d, _, _ in timeline)
        self.handle = spec.get("handle", "@8bititaly")

    # -- utilità -----------------------------------------------------------
    def _scene_at(self, t):
        for entry in self.timeline:
            t0, dur = entry[0], entry[1]
            if t < t0 + dur:
                return entry
        return self.timeline[-1]

    def _to_screen(self, scene, tl, at, z=10.0):
        if isinstance(at, str) and hasattr(scene, "anchor"):
            return scene.anchor(at, tl)
        if scene is not None and hasattr(scene, "project"):      # scene 3D: punto 3D o nome di un aggancio
            return scene.project(tl, at)
        if scene is None or not hasattr(scene, "camera"):
            return int(at[0]), int(at[1])
        v = scene.camera.view(tl, z)
        return (int(round(v.fx + v.s * (at[0] - v.fx - v.ox))),
                int(round(v.fy + v.s * (at[1] - v.fy - v.oy))))

    def _hud_label(self, scene, tl):
        cam = getattr(scene, "camera", None)
        if cam is None:
            return "REAL SPEED", D.WHITE, False
        sp = cam.speed(tl)
        keys = [k for k in cam.speed_keys if k[0] <= tl]
        prev = keys[-2][1] if len(keys) >= 2 else sp
        since = tl - keys[-1][0] if keys else 99
        blink = since < 0.2 and int(since * 15) % 2 == 1
        if sp > prev + 1e-9 and sp < 1 - 1e-9:
            return f"x{int(round(sp / prev))} FASTER!", D.GOLD, blink
        label, col = C.speed_label(sp)
        return label, col, blink

    # -- disegno -----------------------------------------------------------
    def draw(self, frame, t: float) -> None:
        t0, dur, scene, sspec = self._scene_at(t)
        tl = t - t0
        events = sspec.get("events", [])
        self._events = events
        # scena: effetti agganciati agli oggetti, banner, badge, callout
        hud_override = None
        for ev in events:
            start = ev.get("beat", 0) * self.beat
            length = ev.get("dur", (dur - start) / self.beat) * self.beat
            if tl < start or tl >= start + length + 0.6:
                continue
            p = (tl - start) / self.beat                      # battute dall'inizio
            out = max(0.0, (tl - (start + length)) / 0.3)      # uscita in 0,3 s
            self._draw_event(frame, ev, p, out, scene, tl)
            if ev["type"] == "hud" and tl < start + length:
                hud_override = ev
        # HUD sempre sopra
        label, col, blink = self._hud_label(scene, tl)
        counter = "%d:%02d" % divmod(int(t), 60)
        if hud_override:
            label = hud_override.get("label", label)
            counter = hud_override.get("counter", counter)
            if "color" in hud_override:
                col = D.KEY_COLORS.get(hud_override["color"], col)
            if "clock" in hud_override:                     # orologio: chiavi [battuta, "HH:MM"], anche oltre le 24
                counter = self._clock(hud_override, tl)
        if self.spec.get("hud", True):
            C.hud(frame, label, col, (t + 1 / self.fps) / self.total, counter, blink)
        # sottotitolo e firma
        subs = sspec.get("subtitle")
        subs = subs if isinstance(subs, list) else [subs] if subs else []
        for sub in subs:
            if isinstance(sub, str):
                sub = {"text": sub}
            s0 = sub.get("beat", 0) * self.beat
            s1 = s0 + sub.get("dur", 999) * self.beat
            if s0 <= tl < s1:
                C.subtitle(frame, sub["text"], min(1.0, (tl - s0) / 0.5 + 0.34))
        C.signature(frame, self.handle)

    def _clock(self, ev, tl):
        p = tl / self.beat                          # battute dall'inizio della scena
        keys = [(float(b), int(v.split(":")[0]) * 60 + int(v.split(":")[1])) for b, v in ev["clock"]]
        keys = [(b, m if i == 0 or m >= keys[i - 1][1] else m + 1440) for i, (b, m) in enumerate(keys)]
        m = keys[0][1]
        for (b0, m0), (b1, m1) in zip(keys, keys[1:]):
            if p >= b0:
                m = m0 + (m1 - m0) * min(1.0, (p - b0) / max(b1 - b0, 1e-6))
        m = int(m) % 1440
        return "%02d:%02d" % divmod(m, 60)

    def _draw_event(self, frame, ev, p, out, scene, tl):
        kind = ev["type"]
        at = ev.get("at")
        pos = self._to_screen(scene, tl, at, ev.get("z", 10.0)) if at else None
        if kind == "sfx" or (at and pos is None):
            return
        frames_in = p * BEAT_FRAMES
        if kind == "banner":
            has_badge = any(e["type"] == "badge" for e in self._events)
            C.banner(frame, ev["text"], ev.get("y", 32), min(1.0, p / 1.0), out,
                     D.KEY_COLORS.get(ev.get("key", "coral")), shift=14 if has_badge else 0)
        elif kind == "title":
            C.title_card(frame, ev["text"], ev.get("y", 90), p, out, D.KEY_COLORS.get(ev.get("key", "gold")))
        elif kind == "caption":
            D.text(frame, 135, ev.get("y", 120), ev["text"], D.WHITE, "sans", ev.get("scale", 1), align="center")
        elif kind == "badge":
            C.badge(frame, ev.get("x", 24), ev.get("y", 46), str(ev["number"]), min(1.0, p / 0.8) if out <= 0 else 1 - out)
        elif kind == "callout":
            bx, by = ev["box"]
            C.callout(frame, ev["text"], bx, by, pos[0], pos[1], min(1.0, p / 1.0), D.KEY_COLORS.get(ev.get("tab", "gold")), out)
        elif kind == "pop":
            q = frames_in / 24.0
            C.shockwave(frame, pos[0], pos[1], q * 1.3)
            C.burst(frame, pos[0], pos[1], q, seed=int(ev.get("beat", 0) * 7) + 1)
            off = ev.get("offset", [0, -34])
            C.effect_word(frame, ev.get("text", "POP!"), pos[0] + off[0], pos[1] + off[1], q,
                          D.KEY_COLORS.get(ev.get("color", "gold")))
        elif kind == "rings":
            q = (frames_in % 24) / 24.0 if out <= 0 else 1.1
            C.rings(frame, pos[0], pos[1], q)
        elif kind == "shock":
            C.shockwave(frame, pos[0], pos[1], frames_in / 18.0)
        elif kind == "burst":
            C.burst(frame, pos[0], pos[1], frames_in / 24.0, seed=int(ev.get("beat", 0)) + 3)
        elif kind == "dashed":
            rx, ry = ev.get("r", [30, 14])
            if out <= 0:
                C.dashed_ellipse(frame, pos[0], pos[1], rx, ry, tl * 2.0)
        elif kind == "counter":
            vals = ev["values"]
            every = ev.get("every", 1)
            i = min(len(vals) - 1, int(p // every))
            val, _, unit = str(vals[i]).partition(" ")        # "325 ml" -> cifre LCD + unità
            if out <= 0:
                C.lcd_counter(frame, ev.get("x", 135), ev.get("y", 340), val, 1.0, unit or ev.get("unit", ""))
        elif kind == "gauge":
            length = ev.get("dur", 4)
            q = min(1.0, p / max(length - 1, 0.5))
            v = ev.get("from", 0.0) + (ev.get("to", 1.0) - ev.get("from", 0.0)) * D.ease_out(q)
            vmin, vmax = ev.get("vmin", 0), ev.get("vmax", 250)
            label = ev.get("label", "{v}").format(v=int(round(vmin + (vmax - vmin) * v)))
            x, y = ev.get("pos", [210, 120])
            if out <= 0:
                C.speedometer(frame, x, y, v, label, min(1.0, p / 0.6))

    # -- cue per l'audio ---------------------------------------------------------
    def cues(self) -> list[Cue]:
        out = []
        for t0, dur, scene, sspec in self.timeline:
            for ev in sspec.get("events", []):
                start = t0 + ev.get("beat", 0) * self.beat
                out.append(Cue(start, ev.get("sound", ev["type"])))
                if ev["type"] == "counter":                     # un tick a ogni cambio di valore
                    for k in range(1, len(ev["values"])):
                        out.append(Cue(start + k * ev.get("every", 1) * self.beat, "tick"))
            director = getattr(scene, "director", None)          # scene 3D v4: whip e tuffi -> whoosh
            if director is not None:
                for m in director.moves:
                    if m.kind in ("whip", "dive"):
                        out.append(Cue(t0 + m.start, "whoosh"))
            cam = getattr(scene, "camera", None)
            if cam is not None:
                for m in getattr(cam, "moves", []):
                    if m.kind == "whip":
                        out.append(Cue(t0 + m.start, "whoosh"))
                prev = None
                for kt, ks in cam.speed_keys:
                    if prev is not None:
                        out.append(Cue(t0 + kt, "tapestop" if ks < prev else "speedup"))
                    prev = ks
        return sorted(out, key=lambda c: c.t)

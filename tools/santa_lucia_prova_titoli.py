"""Santa Lucia: prova dei titoli in alto (stile blu con neve e lucine) su tutti i pezzi -> output/santa_lucia/prova_titoli.png"""
import importlib
from tools import santa_lucia_common as S
shots = []
for name, t in [("venezia", 0.6), ("venezia", 3.2), ("borgo", 1.0), ("borgo", 7.0), ("siracusa", 6.0), ("leggende", 3.0),
                ("sole", 3.0), ("palermo", 4.0), ("mappa", 2.5), ("finale", 1.5)]:
    mod = importlib.import_module(f"tools.santa_lucia_{name}")
    spec, ov = (mod.shifted(mod.SPEC, mod.OFF), mod.overlay8) if name == "borgo" else (getattr(mod, "SPEC", None), mod.overlay)
    shots += S.still_frames(spec, [t], ov, frames=getattr(mod, "frames", None))
S.stills("output/santa_lucia/prova_titoli.png", shots, cols=5, label="Titoli in alto nello stile dei sottotitoli")

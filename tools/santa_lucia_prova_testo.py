"""Santa Lucia: prove di colore del cartello di testo (solo fotogrammi).

python3 -m tools.santa_lucia_prova_testo  ->  output/santa_lucia/prova_testo.png
"""
from __future__ import annotations

from engine import web3d
from tools import santa_lucia_common as S

STYLES = ["5A_grande", "5B_neve", "5C_lucine", "5D_festa", "5E_grande_festa"]
SCENES = [("borgo", 4.6), ("siracusa", 6.0), ("leggende", 3.0)]


def main(path="output/santa_lucia/prova_testo2.png"):
    import importlib
    base = []
    for name, t in SCENES:
        mod = importlib.import_module(f"tools.santa_lucia_{name}")
        spec, ov = (mod.shifted(mod.SPEC, mod.OFF), mod.overlay8) if name == "borgo" else (mod.SPEC, mod.overlay)
        an = web3d.anchors(spec, [t])[0]
        fr = next(iter(web3d.frames(spec, [t])))
        base.append((name, t, ov, an, fr))
    shots = []
    for style in STYLES:
        S.CARD_STYLE[0] = style
        for name, t, ov, an, fr in base:
            f = fr.copy()
            S.G.W, S.G.H = S.W, S.H
            S.NOW[0] = t
            try:
                ov(f, t, int(round(t * S.FPS)), an)
            finally:
                S.G.W, S.G.H = 270, 480
            shots.append((style, f))
    from PIL import Image, ImageDraw
    n = len(SCENES)
    rows = len(STYLES)
    k = 2                                                  # ingrandito 2x, solo la meta' bassa (dove c'e' il testo)
    ch = (640 - 430) * k
    sheet = Image.new("RGB", (n * 360 * k + (n + 1) * 10, rows * (ch + 46) + 10), (24, 20, 30))
    dr = ImageDraw.Draw(sheet)
    for i, (style, f) in enumerate(shots):
        r, c = divmod(i, n)
        x, y = 10 + c * (360 * k + 10), 10 + r * (ch + 46)
        if c == 0:
            dr.text((x, y + 4), f"{r + 1}. {style.upper()}", fill=(255, 230, 160), font_size=30)
        sheet.paste(Image.fromarray(f[430:]).resize((360 * k, ch), Image.NEAREST), (x, y + 42))
    sheet.save(path)
    print(path)


if __name__ == "__main__":
    main()

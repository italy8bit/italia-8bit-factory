"""FOGLIO CORREZIONI (IN REVISIONE, 10/12/2026): a sinistra il pandoro a 20 cm, a destra la scena del piatto
con il piatto meno bianco. Uso: python3 -m tools.fix_dolci -> output/dolci/02_fix_pandoro_piatto.png"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from tools import storyboard_dolci as SB
from tools import studio_dolci as SD


def main(out=Path("output/dolci/02_fix_pandoro_piatto.png")):
    pd = SD.still([{"what": "pandoro"}], SD.TRE4)
    for w in ("pandoro", "panettone"):
        SB.ICONE[w] = SB.icona(w)
    pt = SB.PANNELLI[16]["build"]()
    big, mid, small = SD.fonts()
    k = 2
    a = Image.fromarray(pd).resize((360 * k, 640 * k), Image.NEAREST)
    b = Image.fromarray(pt).resize((360 * k, 640 * k), Image.NEAREST)
    pad, top = 30, 150
    sheet = Image.new("RGB", (pad * 3 + 720 * 2, top + 1280 + 140), (12, 16, 24))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 20), "CORREZIONI: pandoro e piatto (IN REVISIONE)", font=big, fill=(244, 170, 60))
    d.text((pad, 80), "Note di Giulio sul foglio studio. Motore vero, finitura V3.", font=small, fill=(220, 220, 220))
    sheet.paste(a, (pad, top)); sheet.paste(b, (pad * 2 + 720, top))
    y = top + 1280 + 15
    d.text((pad, y), "PANDORO: alto 20 cm (prima 24)", font=mid, fill=(120, 200, 230))
    d.text((pad, y + 35), "base 20 cm, cima piatta 12 cm, stessa stella a 8 punte", font=small, fill=(220, 220, 220))
    d.text((pad * 2 + 720, y), "PIATTO: verde bosco, non brucia più", font=mid, fill=(120, 200, 230))
    d.text((pad * 2 + 720, y + 35), "ceramica verde di Natale (prima bianca)", font=small, fill=(220, 220, 220))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print("scritto", out)


if __name__ == "__main__":
    main()

"""Lupo su fondo bianco: figura intera (fronte) e primi piani di tutte le bocche della tavola di lip sync.
Uso: python3 -m tests.wolf_mouths -> output/lupo_bocche.png"""
import numpy as np
from PIL import Image, ImageDraw
from engine.web3d import frames
from tests.wolf_sheet import border

NAMES = ["SMILE", "BMP", "AEI", "O", "CDG", "TH", "L", "FV", "QW", "UW", "CH", "S", "R", "SHOUT"]
LABEL = {"SMILE": "chiusa (sorriso)", "BMP": "B M P", "AEI": "A E I", "O": "O", "CDG": "C D G K N S T X Y Z", "TH": "TH",
         "L": "L", "FV": "F V", "QW": "Q W", "UW": "U W", "CH": "CH SH J", "S": "S", "R": "R", "SHOUT": "urlo"}
if __name__ == "__main__":
    full = list(frames({"place": "wolf_tpose", "width": 256, "height": 256}, [0]))[0]
    full = Image.fromarray(border(full)).resize((256 * 4, 256 * 4), Image.NEAREST)
    faces = list(frames({"place": "wolf_tpose", "width": 160, "height": 160}, [10 + i for i in range(len(NAMES))]))
    k, cols, pad, lab = 3, 4, 14, 26
    cw = 160 * k
    rows = (len(faces) + cols - 1) // cols
    grid_w = cols * (cw + pad) + pad
    W = full.width + grid_w + pad
    H = max(full.height + 60, rows * (cw + pad + lab) + 60)
    sheet = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 14), "LUPO: figura intera (bandana con contorno, un solo sopracciglio che si muove)", fill=(39, 29, 25))
    sheet.paste(full, (pad, 50))
    x0 = full.width + pad * 2
    d.text((x0, 14), "BOCCHE (dalla tavola di lip sync): quando parla sparisce il sorriso chiuso", fill=(39, 29, 25))
    for i, (n, f) in enumerate(zip(NAMES, faces)):
        x = x0 + (i % cols) * (cw + pad); y = 50 + (i // cols) * (cw + pad + lab)
        sheet.paste(Image.fromarray(f).resize((cw, cw), Image.NEAREST), (x, y + lab))
        d.text((x + 4, y + 6), f"{i + 1}. {LABEL[n]}", fill=(39, 29, 25))
    sheet.save("output/lupo_bocche.png")
    print(sheet.size)

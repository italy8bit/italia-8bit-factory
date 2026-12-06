"""Scheda del lupo a superficie unica: fronte, profilo, retro su fondo bianco, accanto alla scheda di riferimento.
Uso: python3 -m tests.wolf_sheet -> output/lupo_tpose.png"""
import time
import numpy as np
from PIL import Image, ImageDraw
from engine.web3d import frames

BORDER = 2          # bordo scuro attorno alla figura, in pixel nativi


def border(img: np.ndarray, px: int = BORDER, ink=(39, 29, 25)) -> np.ndarray:
    """Contorno spesso attorno alla sagoma (la figura su fondo bianco), allargato di px pixel (anche in diagonale)."""
    fig = np.any(img < 250, axis=-1)
    grow = fig.copy()
    for _ in range(px):
        g = grow.copy()
        g[1:] |= grow[:-1]; g[:-1] |= grow[1:]; g[:, 1:] |= grow[:, :-1]; g[:, :-1] |= grow[:, 1:]
        grow = g
    out = img.copy(); out[grow & ~fig] = ink
    return out

if __name__ == "__main__":
    W, H = 256, 256
    t0 = time.time()
    views = list(frames({"place": "wolf_tpose", "width": W, "height": H}, [0, 1, 2, 3, 4, 5]))
    views = [border(v) for v in views[:5]] + views[5:]
    print(f"3 viste in {time.time() - t0:.1f}s")
    k = 4
    ours = [Image.fromarray(v).resize((W * k, H * k), Image.NEAREST) for v in views[:3]]
    posed = [Image.fromarray(v).resize((W * k, H * k), Image.NEAREST) for v in views[3:]]
    ref = Image.open("reference/lupo/lupo_master_tpose.png").convert("RGB")
    ref = ref.resize((int(ref.width * H * k / ref.height), H * k), Image.NEAREST)
    pad, top = 16, 44
    Wt = max(sum(o.width for o in ours) + pad * 4, ref.width + pad * 2)
    sheet = Image.new("RGB", (Wt, top * 2 + ours[0].height + ref.height + pad * 3), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 14), "CODICE: lupo a superficie unica (T-pose fronte / profilo / retro)", fill=(39, 29, 25))
    x = pad
    for o in ours:
        sheet.paste(o, (x, top)); x += o.width + pad
    y2 = top + ours[0].height + pad
    d.text((pad, y2 + 14), "REFERENCE: lupo_master_tpose.png", fill=(39, 29, 25))
    sheet.paste(ref, (pad, y2 + top))
    sheet.save("output/lupo_tpose.png")
    ps = Image.new("RGB", (sum(o.width for o in posed) + pad * 4, posed[0].height + top + pad), (255, 255, 255))
    d2 = ImageDraw.Draw(ps); d2.text((pad, 14), "PROVA DELLE GIUNTURE: posa (fronte, tre quarti) e primo piano degli occhi", fill=(39, 29, 25))
    x = pad
    for o in posed:
        ps.paste(o, (x, top)); x += o.width + pad
    ps.save("output/lupo_pose.png")
    Image.fromarray(views[0]).resize((W * 6, H * 6), Image.NEAREST).save("output/lupo_tpose_fronte.png")

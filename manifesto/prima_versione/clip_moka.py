"""Clip di prova del 25/12/2026: la moka gira, una lampada le orbita attorno. 5 s, 30 fps, loop, muta.
Uso: python3 -m manifesto.prima_versione.clip_moka"""
import json, os, subprocess, tempfile
from multiprocessing import Pool
import numpy as np
from PIL import Image
from .motore import QUI, componi
N, W, H = 150, 360, 640
OUT = os.path.join(os.path.dirname(QUI), "clip")
LUCE = "vec3(1.35*sin(TAU*uT-.9),2.35+.35*cos(TAU*uT),1.4*cos(TAU*uT-.9))"

def sorgente():
    s = open(os.path.join(QUI, "scena.glsl")).read()
    s = s.replace("@MAP@", "const float TAU=6.2831853;\nvoid scene(vec3 p){O(0.,ry(p,.5+TAU*uT),1.,moka) gS=1.;gO=1.;add(sph(p-" + LUCE + ",.11),28.);}")
    s = s.replace("@NL@", "2").replace("@LUCI@", f"ls[0]=L({LUCE},vec3(6.,6.,6.3),6.2,0);ls[1]=L(vec3(-1.,2.,3.),vec3(.22,.24,.36),.1,1);")
    for a, b in (("@RO@", "0.,5.2,10.5"), ("@TA@", "0.,1.12,0."), ("@FOV@", "0.52"), ("@AMB@", "0.14"), ("@FIN@", "0.,0."), ("@ACQUA@", "0.0")): s = s.replace(a, b)
    return s

def blocco(a):
    """Disegna pochi fotogrammi alla volta, cosi' i dati grezzi non riempiono il disco."""
    quali, cart = a; src = sorgente()
    with tempfile.TemporaryDirectory() as t:
        js = [dict(w=W, h=H, fs=src, t=i / N, out=f"{t}/{i}.bin") for i in quali]
        json.dump(js, open(f"{t}/l.json", "w")); subprocess.run(["node", os.path.join(QUI, "render.cjs"), f"{t}/l.json"], check=True)
        for i, j in zip(quali, js):
            G = np.fromfile(j["out"], "<f4").reshape(4, H, W, 4)[:, ::-1].astype(float); os.remove(j["out"])
            Image.fromarray(componi(G, glow=14)).save(f"{cart}/{i:04d}.png")

def disegna(idx, cart):
    os.makedirs(cart, exist_ok=True); idx = [i for i in idx if not os.path.exists(f"{cart}/{i:04d}.png")]
    with Pool(4) as p: p.map(blocco, [(idx[k:k + 8], cart) for k in range(0, len(idx), 8)] if len(idx) > 20 else [(idx[k::4], cart) for k in range(4) if idx[k::4]], chunksize=1)

def oscilla(fr):   # pixel che fanno A->B->A in tre fotogrammi, anche a cavallo del loop: (media per fotogramma, massimo)
    n = len(fr); c = [int(((fr[i-1] == fr[(i+1) % n]).all(-1) & (fr[i-1] != fr[i]).any(-1)).sum()) for i in range(n)]
    return round(sum(c) / n), max(c)

def stabilizza(fr):
    n = len(fr); out = []
    for i in range(n):
        a, b, c = fr[i-1], fr[i].copy(), fr[(i+1) % n]; m = (a == c).all(-1) & (a != b).any(-1); b[m] = a[m]; out.append(b)
    return out

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as cart:
        disegna(range(N), cart)
        fr = [np.asarray(Image.open(f"{cart}/{i:04d}.png")) for i in range(N)]
    print("oscillano prima (media, max):", oscilla(fr)); fr = stabilizza(fr); print("dopo:", oscilla(fr))
    d = [np.abs(fr[i].astype(int) - fr[i-1]).mean() for i in range(N)]
    print(f"giunta del loop {d[0]:.2f}, passo normale {np.mean(d[1:]):.2f} (max {max(d[1:]):.2f})")
    os.makedirs(OUT, exist_ok=True); mp4 = f"{OUT}/moka_prova.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=1080:1920:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", mp4], stdin=subprocess.PIPE)
    for f in fr: p.stdin.write(f.tobytes())
    p.stdin.close(); assert p.wait() == 0
    s = [fr[i] for i in range(0, N, 15)]
    Image.fromarray(np.vstack([np.hstack(s[:5]), np.hstack(s[5:])])).save(f"{OUT}/moka_prova_contatto.png"); print(mp4)

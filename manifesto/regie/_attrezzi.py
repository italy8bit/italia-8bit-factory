"""Gli attrezzi per scrivere una regia a mano senza ripetersi (si importano nei file <film>_regia.py; esempi: sportello4_michelangelo_regia.py, esperti_pisa_regia.py).
  F = Film("nome")            legge copione e voce; F.T("03:parola") = secondo del film, arrotondato al fotogramma
  P(0, "primo", "fulvio", lato=12, mossa="avanti")      un piano per nome          L(0, [x, y, z], [x, y, z], 40)      una camera messa a mano
  cartello("*PISA*", "1178", .2, 2.4)                   le due scritte in alto, uguali in tutti i film
  F.salva(scene, suono, **campi)                        scrive regie/<film>.json"""
import json, os, sys
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, "..", ".."))
from manifesto.regista import secondo
P = lambda da, piano, chi, **k: dict(da=da, piano=piano, chi=chi) | k
L = lambda da, pos, guarda, fov, **k: dict(da=da, pos=pos, guarda=guarda, fov=fov) | k


def cartello(a, b, da, fino, y=100, h=32, h2=19):
    return [dict(testo=a, da=da, a=fino, y=y, h=h, entra="neon", passo=.08, velo=.45)] + ([dict(testo=b, da=round(da + .25, 3), a=fino, y=y + h + 13, h=h2, entra="fisso", glow=7, velo=.45)] if b else [])


class Film:
    def __init__(self, nome):
        l = lambda c: json.load(open(os.path.join(QUI, f"{nome}{c}.json"), encoding="utf8")); self.nome = nome; self.C = l("_copione"); self.V = l("_voce"); self.durata = self.C["durata"]
    def T(self, x): return round(secondo(x, self.V) * 30) / 30
    def salva(self, scene, suono, **k):
        C = self.C; f = dict(titolo=C["titolo"], stato=C["stato"], lingua=C["lingua"], scene_js="regista", durata=C["durata"], fps=30, bpm=120, loop=C.get("loop", True), stacco=.15, idea=C["idea"], fatto=C["fatto"], testi=C.get("testi", "manifesto"), suono=suono) | k
        for i, s in enumerate(scene): s |= dict(n=i + 1, nome="scena"); s.setdefault("testi", []); s.setdefault("suono", "")
        json.dump(f | dict(scene=scene), open(os.path.join(QUI, self.nome + ".json"), "w", encoding="utf8"), ensure_ascii=False, indent=1); print(self.nome, f"{C['durata']:g} s", len(scene), "scene,", sum(len(s.get("opz", {}).get("inquadra", [])) for s in scene), "piani")

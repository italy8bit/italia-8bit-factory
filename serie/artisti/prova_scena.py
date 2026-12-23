"""python3 -m serie.artisti.prova_scena scene_leonardo_a.Nascita 0 1.2 ... -> output/artisti/_cache/prova_<Nome>.png"""
import importlib
import sys

from serie.artisti import scena as SC

mod, cl = sys.argv[1].split(".")
sc = getattr(importlib.import_module("serie.artisti." + mod), cl)()
SC.tavola(SC.rendi(sc, [float(x) for x in sys.argv[2:]]), f"{SC.CACHE}/prova_{cl}.png")

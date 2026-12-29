"""I formati di Manifesto [PROPOSTA]: tutte le misure che cambiano fra verticale (9:16) e orizzontale (16:9) stanno qui e da nessun'altra parte.
Un film nuovo scrive "formato": "orizzontale" nella regia (o nel copione); chi non scrive niente resta verticale, identico a prima.
Un film gia' finito si rivede in 16:9 senza copiarlo e senza toccarlo aggiungendo @orizzontale al nome: python3 -m manifesto.film bill_of_rome_2@orizzontale --prova
  w, h      griglia nativa (poi x3: Bibbia 3.4)
  alto      i testi stanno sotto questa y;  basso = i sottotitoli finiscono sopra questa y (Bibbia 5.3)
  margine   aria ai lati dei sottotitoli: in 16:9 e' larga, cosi' la riga resta corta e l'occhio non corre da un bordo all'altro
  lettere   quanto si rimpiccioliscono i sottotitoli rispetto al verticale (la griglia e' alta la meta')
  firma     dove sta @8BITITALY"""
from __future__ import annotations
import copy, math
FORMATI = {
    "verticale": dict(w=360, h=640, alto=96, basso=508, limite=512, margine=26, lettere=1., firma=(12, 616), durate=(30, 60, 90), loop=True),
    "orizzontale": dict(w=640, h=360, alto=54, basso=350, limite=350, margine=108, lettere=.74, firma=(12, 336), durate=(300, 600, 900), loop=False),
}
STRETTA = .74      # le camere scritte a mano per il verticale (pos, guarda, fov): in 16:9 si stringe l'obiettivo di tanto, come fanno da soli i piani col nome


def di(f): return FORMATI[f.get("formato", "verticale")]


def misura(f, meta=False): m = di(f); return dict(w=m["w"] // (2 if meta else 1), h=m["h"] // (2 if meta else 1))


def adatta(f, formato="orizzontale"):
    """Un film verticale visto in orizzontale, per prova: stesse scene, voci e musica. Si spostano i testi, il centro dei passaggi e si stringono le camere scritte a mano. Il file della regia non cambia."""
    f = copy.deepcopy(f); a, b = di(f), FORMATI[formato]; f["formato"] = formato; k = b["h"] / a["h"]
    for s in f["scene"]:
        for t in s.get("testi", []):
            t["h"] = round(t.get("h", 30) * .72); t["y"] = round(b["alto"] + 4 + (t["y"] - 104) * .72) if t["y"] < a["h"] * .4 else round(t["y"] * k)
            if "x" in t: t["x"] = round(b["w"] / 2 + (t["x"] - a["w"] / 2) * k)
        if s.get("varco", {}).get("centro"): x, y = s["varco"]["centro"]; s["varco"]["centro"] = [round(b["w"] / 2 + (x - a["w"] / 2) * k), round(y * k)]
        z = s.get("opz") or {}
        for p in z.get("inquadra", []):
            if "pos" in p and z.get("luogo") != "tempo": p["fov"] = round(2 * math.degrees(math.atan(math.tan(math.radians(p.get("fov", 38) / 2)) * p.get("stretta", STRETTA))), 2)
    for v in (f.get("_voce") or {}).get("battute", {}).values(): v["scritta"] = None if v.get("scritta") and "pagine" in v["scritta"] else v.get("scritta")      # le righe tagliate a mano per il verticale si ritagliano da sole
    return f

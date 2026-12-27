"""Tutti i nomi che si possono usare in un copione, scritti in NOMI.md chiedendoli ai file veri (cosi' l'elenco non invecchia).
Uso: python3 -m manifesto.nomi     dopo aver aggiunto un luogo, un attore, un vestito, un gesto, una musica o un suono"""
from __future__ import annotations
import os, re
from . import catalogo, effetti, umori
from .luoghi import nomi, scheda
from .video import QUI
leggi = lambda *p: open(os.path.join(QUI, "js", *p), encoding="utf8").read()


def chiavi(t, nome):
    i = t.index(f"export const {nome} = {{"); b = t[i:t.index("\n};", i)]; return re.findall(r"(?m)^  (\w+)(?=[:(])", b)


def testo():
    from concurrent.futures import ThreadPoolExecutor
    cast, cost, inq = leggi("elementi", "cast.js"), leggi("elementi", "costumi.js"), leggi("inquadra.js"); O = ["# I nomi di Manifesto", "", "Fatto da `python3 -m manifesto.nomi`: non si scrive a mano. Si usano tali e quali nel copione e nella regia (`GUIDA.md`).", "", "## Luoghi", "| Luogo | Segni (dove stanno le persone) | Luci | Ambiente sonoro |", "|---|---|---|---|"]
    with ThreadPoolExecutor(4) as e: S = list(e.map(scheda, nomi()))
    for n, x in zip(nomi(), S): O.append(f"| `{n}` | {', '.join(x['segni'])} | {', '.join(x['luci'])} | {', '.join(effetti.ambiente_di(n))} |")
    v = chiavi(cast, "VOLTI"); O += ["", "## Attori", "`" + "` `".join(v) + "`", "", "## Vestiti", "Dei personaggi fissi: " + ", ".join(f"`{a}` ({b})" for a, b in re.findall(r"(?m)^  (\w+): \{ di: '(\w+)'", cast)) + ".", "", "Costumi per tutti: " + ", ".join(f"`{a}` ({b})" for a, b in re.findall(r"(?m)^  (\w+): \{ epoca: '([^']+)'", cost)) + "."]
    O += ["", "## Facce", "`" + "` `".join(chiavi(leggi("elementi", "facce.js"), "FACCE")) + "`", "", "## Gesti", "`" + "` `".join(chiavi(leggi("elementi", "persone.js"), "ANIME") + chiavi(leggi("elementi", "recita.js"), "ATTI") + chiavi(leggi("elementi", "bagnanti.js"), "BAGNI")) + "`"]
    al = leggi("elementi", "alex.js"); fa, ge = (re.findall(r"(?m)^  '?(\w[\w ]*?)'?(?=[:(])", al[al.index(f"export const {n} = {{"):].split("\n};")[0]) for n in ("FACCE_ALEX", "ATTI_ALEX"))
    O += ["", "## Alex [PROPOSTA]", "Attore `alex`, regole in `ALEX.md`. Facce sue: `" + "` `".join(fa) + "`. Gesti suoi: `" + "` `".join(ge) + "`. Capisce anche facce e gesti degli altri."]
    O += ["", "## Inquadrature", "Piani: `" + "` `".join(chiavi(inq, "PIANI")) + "`", "", "Mosse: `" + "` `".join(chiavi(inq, "MOSSE")) + "`", "", "Quote: `terra` `basso` `occhi` `alto` `altissimo` `piombo`. Lenti: `grandangolo` `normale` `tele`. Di spalle: `\"dietro\": \"nome\"`."]
    O += ["", "## Musiche", "| Umore | A che serve |", "|---|---|"] + [f"| `{n}` | {u[5]} |" for n, u in umori.UMORI.items()] + ["", "Temi pronti: `" + "` `".join(umori.TEMI) + "`"]
    for t, d in (("Effetti", effetti.EFFETTI), ("Colpi musicali", effetti.COLPI), ("Ambienti", effetti.AMBIENTI)): O += ["", f"## {t}", ", ".join(f"`{n}` ({x[2]})" for n, x in d.items())]
    O += ["", "## Oggetti", "Da vedere con `python3 -m manifesto.catalogo <file>`.", ""] + [f"- **{f}**: {', '.join(n)}" for f, n in catalogo.elenco().items() if n]
    return "\n".join(O) + "\n"


if __name__ == "__main__": p = os.path.join(QUI, "NOMI.md"); open(p, "w", encoding="utf8").write(testo()); print(p)

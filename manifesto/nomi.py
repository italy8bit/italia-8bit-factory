"""Tutti i nomi che si possono usare in un copione, scritti in NOMI.md chiedendoli ai file veri (cosi' l'elenco non invecchia).
Uso: python3 -m manifesto.nomi     dopo aver aggiunto un luogo, un attore, un vestito, un gesto, una musica o un suono"""
from __future__ import annotations
import os, re
from . import catalogo, effetti, umori
from .luoghi import nomi
from .video import QUI, disegna
leggi = lambda *p: open(os.path.join(QUI, "js", *p), encoding="utf8").read()


def chiavi(t, nome):
    i = t.index(f"export const {nome} = {{"); b = t[i:t.index("\n};", i)]; return re.findall(r"(?m)^  (\w+)(?=[:(])", b)


def tutte():
    """Segni e luci di tutti i luoghi, chiesti in un colpo solo."""
    N = nomi(); return {n: x["punti"].get("elenco", x["punti"]) for n, x in zip(N, [X[0] for _F, X in disegna([dict(file="regista", nome="elenco", tempi=[0], opz=dict(luogo=n), dati=True) for n in N], processi=2)])}


def descrizione(luogo):
    """La prima riga del file del luogo: che posto e' e che cosa si puo' scrivere in "set"."""
    r = leggi("luoghi", luogo + ".js").split("\n", 1)[0]; return r[2:].strip() if r.startswith("//") else ""


def compagnia():
    """Le raccolte nuove (approvate da Giulio il 30/12/2026): persone, vestiti, gesti, oggetti, veicoli... (npc.nomi)."""
    from . import npc
    N = npc.nomi(); C = npc.compagnia(); q = lambda k: "`" + "` `".join(N[k]) + "`" if not (isinstance(N[k], dict) and all(isinstance(x, list) and x and isinstance(x[0], str) for x in N[k].values())) else "\n".join(f"- `{a}`: `" + "` `".join(b) + "`" for a, b in N[k].items()); O = ["", "# Le raccolte nuove del 29-30/12/2026", "", f"## La compagnia ({len(C)} abitanti)", "Attore e voce col nome. Schede in `COMPAGNIA.md` e `COMPAGNIA.pdf`.", "", ", ".join(f"`{n}` ({c['titolo']})" for n, c in C.items()), "", "## Comparse", "Sono nella gente di sfondo (`\"vita\"`): `{\"chi\": {\"n\": 434, \"epoca\": \"oggi\", \"chi\": \"donna\"}, ...}`. Stesso numero = stessa persona. Numeri gia' usati fino a 433."]
    for k, d in (("guardaroba", "Guardaroba (vestiti moderni e antichi)"), ("costumi", "Costumi"), ("facce2", "Facce in piu'"), ("atti", "Gesti"), ("gesti", "Gesti in piu'"), ("inMano", "Cose da tenere in mano (`tiene`)"), ("chiome", "Capelli"), ("barbe", "Barbe"), ("lenti", "Occhiali"), ("copricapi", "Cappelli"), ("teste", "Forme della testa"), ("nasi", "Nasi"), ("segni", "Segni del viso"), ("fisici", "Corporature"), ("epoche", "Epoche"), ("cose", "Cose (`E.cosa`)"), ("veicoli", "Tipi di veicolo"), ("lampioni", "Lampioni"), ("arredi", "Arredi di strada"), ("botteghe", "Botteghe"), ("icone", "Icone (al posto delle scritte)"), ("regioni", "Regioni (luogo `via`)"), ("alberi", "Alberi"), ("fiori", "Fiori"), ("cadono", "Cose che cadono (tempo e festa)"), ("merci", "Merci")): O += ["", f"## {d}: {len(N[k])}", q(k)]
    return O


def testo_luoghi():
    S = tutte(); return "\n".join(["# I luoghi di Manifesto", "", "Fatto da `python3 -m manifesto.nomi`: non si scrive a mano. Per vederne uno: `python3 -m manifesto.luoghi <nome> --vita`.", "La descrizione dice anche che cosa si puo' scrivere in `\"set\"`. I segni sono i posti delle persone (`\"dove\"`).", ""] + [f"**`{n}`** · {descrizione(n) or 'approvato il 27/12, foglio 16'}  \nluci: {', '.join(x['luci'])}  \nsegni: {', '.join(x['segni'])}\n" for n, x in S.items()]) + "\n"


def testo():
    cast, cost, inq = leggi("elementi", "cast.js"), leggi("elementi", "costumi.js"), leggi("inquadra.js"); O = ["# I nomi di Manifesto", "", "Fatto da `python3 -m manifesto.nomi`: non si scrive a mano. Si usano tali e quali nel copione e nella regia (`GUIDA.md`).", "", "## Luoghi", "| Luogo | Segni (dove stanno le persone) | Luci | Ambiente sonoro |", "|---|---|---|---|"]
    S = tutte()
    for n, x in S.items(): O.append(f"| `{n}` | {', '.join(x['segni'])} | {', '.join(x['luci'])} | {', '.join(effetti.ambiente_di(n))} |")
    v = chiavi(cast, "VOLTI"); O += ["", "## Attori", "`" + "` `".join(v) + "`", "", "## Vestiti", "Dei personaggi fissi: " + ", ".join(f"`{a}` ({b})" for a, b in re.findall(r"(?m)^  (\w+): \{ di: '(\w+)'", cast)) + ".", "", "Costumi per tutti: " + ", ".join(f"`{a}` ({b})" for a, b in re.findall(r"(?m)^  (\w+): \{ epoca: '([^']+)'", cost)) + "."]
    O += ["", "## Facce", "`" + "` `".join(chiavi(leggi("elementi", "facce.js"), "FACCE")) + "`", "", "## Gesti", "`" + "` `".join(chiavi(leggi("elementi", "persone.js"), "ANIME") + chiavi(leggi("elementi", "recita.js"), "ATTI") + chiavi(leggi("elementi", "bagnanti.js"), "BAGNI")) + "`"]
    al = leggi("elementi", "alex.js"); fa, ge = (re.findall(r"(?m)^  '?(\w[\w ]*?)'?(?=[:(])", al[al.index(f"export const {n} = {{"):].split("\n};")[0]) for n in ("FACCE_ALEX", "ATTI_ALEX"))
    O += ["", "## Alex [PROPOSTA]", "Attore `alex`, regole in `ALEX.md`. Facce sue: `" + "` `".join(fa) + "`. Gesti suoi: `" + "` `".join(ge) + "`. Capisce anche facce e gesti degli altri."]
    O += ["", "## Inquadrature", "Piani: `" + "` `".join(chiavi(inq, "PIANI")) + "`", "", "Mosse: `" + "` `".join(chiavi(inq, "MOSSE")) + "`", "", "Quote: `terra` `basso` `occhi` `alto` `altissimo` `piombo`. Lenti: `grandangolo` `normale` `tele`. Di spalle: `\"dietro\": \"nome\"`."]
    O += ["", "## Musiche", "| Umore | A che serve |", "|---|---|"] + [f"| `{n}` | {u[5]} |" for n, u in umori.UMORI.items()] + ["", "Temi pronti: `" + "` `".join(umori.TEMI) + "`"]
    for t, d in (("Effetti", effetti.EFFETTI), ("Colpi musicali", effetti.COLPI), ("Ambienti", effetti.AMBIENTI)): O += ["", f"## {t}", ", ".join(f"`{n}` ({x[2]})" for n, x in d.items())]
    O += ["", "## Oggetti", "Da vedere con `python3 -m manifesto.catalogo <file>`.", ""] + [f"- **{f}**: {', '.join(n)}" for f, n in catalogo.elenco().items() if n] + compagnia()
    return "\n".join(O) + "\n"


if __name__ == "__main__":
    for n, f in (("NOMI.md", testo), ("LUOGHI.md", testo_luoghi)): p = os.path.join(QUI, n); open(p, "w", encoding="utf8").write(f()); print(p)

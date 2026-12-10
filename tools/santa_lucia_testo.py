"""Santa Lucia 60 s: il testo della VOCE e le PAROLE CHIAVE dei cartelli (una sola fonte per tutti i pezzi).

Ogni battuta: (scena, voce letta, cartello breve con le *parole chiave*). La sceneggiatura completa e' in
docs/santa_lucia/sceneggiatura_60.md.
"""
from __future__ import annotations

BATTUTE = [
    ("borgo", "Al Nord, in tante città, i regali non li porta Babbo Natale: li porta lei. "
              "E se la spii... cenere negli occhi!",
     "Regali? *Non* Babbo Natale... | Se la spii: *cenere negli occhi*!"),
    ("siracusa", "È Santa Lucia, ragazza di Siracusa di millesettecento anni fa. "
                 "Il suo nome? Da lux: luce.",
     "*Santa Lucia* di Siracusa | LUX = *luce*"),
    ("poveri", "Regalò tutto ai poveri. E il fidanzato, offeso, la denunciò.",
     "Tutto ai *poveri* | Il fidanzato la *denuncia*"),
    ("leggende", "Dice la leggenda: mille uomini e mille buoi non la spostarono. "
                 "E il fuoco non la toccava.",
     "*Mille buoi* non la spostano | Il *fuoco* non la tocca"),
    ("occhi", "È la santa della vista: ecco gli occhi sul piatto. "
              "Il suo giorno? Il tredici dicembre.",
     "La santa della *vista* | *13 dicembre*"),
    ("sole", "Da qui il detto: Santa Lucia, il giorno più corto che ci sia!",
     "Il giorno *più corto* | che ci sia"),
    ("cuccia", "E in Sicilia, quel giorno, niente pane: si mangiano cuccìa e arancine!",
     "Niente pane: | *cuccìa* e *arancine*!"),
    ("viaggio", "Ma il bello viene dopo: il suo corpo finisce a Costantinopoli... "
                "e nel milleduecentoquattro lo rubano i Veneziani!",
     "1039: *Costantinopoli* | 1204: lo rubano i *Veneziani*"),
    ("venezia", "Ecco perché la stazione di Venezia si chiama Santa Lucia.",
     "Stazione *Venezia Santa Lucia*"),
    ("dante", "Anche Dante la mette nella Divina Commedia: è lei che corre ad aiutarlo.",
     "*Dante* | Divina Commedia"),
    ("svezia", "In Svezia le ragazze si vestono come lei, con le candele in testa.",
     "*Svezia*: corona di *candele*"),
    ("finale", "Stanotte lasciale carote e fieno per l'asinello... e non spiarla!",
     "*Carote* e *fieno* per l'asinello | e *non spiarla*!"),
]


def voce():
    return [b[1] for b in BATTUTE]


def parole():
    return sum(len(b[1].split()) for b in BATTUTE)

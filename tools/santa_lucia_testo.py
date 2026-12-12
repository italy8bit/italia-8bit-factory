"""Santa Lucia 60 s: il testo della VOCE e le PAROLE CHIAVE dei cartelli (una sola fonte per tutti i pezzi).

Ogni battuta: (scena, voce letta, cartello breve con le *parole chiave*). La sceneggiatura completa e' in
docs/santa_lucia/sceneggiatura_60.md.

STILE = voce consigliata (engine/audio/voice.STYLES).
"""
from __future__ import annotations

STILE = "chiara"            # voce Piper di riserva; la voce vera e' quella esterna (B vivace)

BATTUTE_V3 = [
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


# v4 (11/12): testo piu' vivo, con curiosita' (nave del grano, chiesa sotto la stazione, canzone napoletana)
BATTUTE_V4 = [
    ("borgo", "Babbo Natale? Qui non serve: al Nord i regali li porta lei. "
              "E guai a spiarla: cenere negli occhi!",
     "Babbo Natale? *Non serve* | Se la spii: *cenere negli occhi*!"),
    ("siracusa", "Riavvolgiamo: Siracusa, anno trecentoquattro. Si chiama Lucia, da lux: luce!",
     "Siracusa, anno *304* | LUX = *luce*"),
    ("poveri", "Regala la sua dote ai poveri. Il fidanzato? Furioso: la denuncia!",
     "La dote ai *poveri* | Il fidanzato *la denuncia*"),
    ("leggende", "Mille buoi non riescono a spostarla. E il fuoco? Neanche la sfiora!",
     "*Mille buoi*: non si sposta | Il *fuoco* non la sfiora"),
    ("occhi", "E gli occhi sul piattino? Leggenda: è lei che protegge la vista!",
     "Gli *occhi* sul piatto | Protegge la *vista*"),
    ("sole", "Tredici dicembre: il giorno più corto che ci sia! Col calendario antico, quasi vero.",
     "*13 dicembre* | Il giorno *più corto*"),
    ("cuccia", "In Sicilia niente pane: una nave di grano salvò Palermo dalla fame. Cuccìa e arancine!",
     "Nave del *grano* | *Cuccìa* e *arancine*!"),
    ("viaggio", "Colpo di scena: il suo corpo finisce a Costantinopoli... "
                "e nel milleduecentoquattro lo rubano i Veneziani!",
     "1039: *Costantinopoli* | 1204: *i Veneziani*!"),
    ("venezia", "Per questo la stazione di Venezia si chiama Santa Lucia: lì c'era la sua chiesa!",
     "*Venezia Santa Lucia* | qui c'era la sua *chiesa*"),
    ("dante", "Nella Divina Commedia? È lei che solleva Dante mentre dorme!",
     "*Dante* | la *Divina Commedia*"),
    ("svezia", "In Svezia: ragazze in bianco, corona di candele... e una canzone napoletana!",
     "*Svezia*: corona di *candele* | canzone *napoletana*!"),
    ("finale", "Stanotte carote per l'asinello, e tutti a letto: passa solo se dormi!",
     "*Carote* per l'asinello | e tutti *a letto*!"),
]

# v5 (11/12): frasi complete e con piu' contesto (il proprietario: v4 troppo scarna, non si capiva)
BATTUTE_V5 = [
    ('borgo',
     'Al Nord, a Bergamo, Brescia e Verona, i regali non li porta Babbo Natale: li porta Santa Lucia. Ma guai a spiarla: ti butta la cenere negli occhi!',
     'Regali? Li porta *Santa Lucia* | Se la spii: *cenere negli occhi*!'),
    ('siracusa',
     "Chi era? Una ragazza di Siracusa, vissuta nell'anno trecentoquattro. Il suo nome viene dal latino lux, che vuol dire luce.",
     'Siracusa, anno *304* | LUX = *luce*'),
    ('poveri',
     'Regalò tutta la sua dote ai poveri. Il fidanzato si arrabbiò, e la denunciò ai Romani perché era cristiana.',
     'La dote ai *poveri* | Il fidanzato la *denuncia*'),
    ('leggende',
     'La leggenda dice che mille buoi non riuscirono a spostarla. E nemmeno il fuoco riuscì a bruciarla.',
     '*Mille buoi* non la spostano | Il *fuoco* non la brucia'),
    ('occhi',
     'Nei quadri ha due occhi su un piattino: per questo è la santa protettrice della vista.',
     'Due *occhi* sul piattino | Protettrice della *vista*'),
    ('sole',
     'La sua festa è il tredici dicembre. Il proverbio dice: Santa Lucia, il giorno più corto che ci sia!',
     '*13 dicembre* | Il giorno *più corto*'),
    ('cuccia',
     'In Sicilia, quel giorno, niente pane e niente pasta: si ricorda la nave di grano che salvò Palermo dalla fame. Si mangiano cuccìa e arancine!',
     'Niente *pane* né *pasta* | La *nave del grano* | *Cuccìa* e *arancine*!'),
    ('viaggio',
     'Poi, il colpo di scena: il suo corpo viene portato a Costantinopoli. E nel milleduecentoquattro, i Veneziani lo rubano e lo portano a Venezia!',
     '*Costantinopoli* | 1204: la rubano *i Veneziani*!'),
    ('venezia',
     "Ecco perché la stazione di Venezia si chiama Santa Lucia: è stata costruita dove c'era la sua chiesa.",
     "*Venezia Santa Lucia* | dove c'era la sua *chiesa*"),
    ('dante',
     'Anche Dante parla di lei, nella Divina Commedia: è Lucia che lo aiuta nel suo viaggio.',
     '*Dante* | la *Divina Commedia*'),
    ('svezia',
     'In Svezia, il tredici dicembre, le ragazze si vestono di bianco, con una corona di candele in testa.',
     '*Svezia*: vestite di *bianco* | corona di *candele*'),
    ('finale',
     "Stanotte lascia carote e fieno per l'asinello, e vai a letto: Santa Lucia passa solo se dormi!",
     "*Carote* e *fieno* per l'asinello | e tutti *a letto*!"),
]


# v6 (11/12, DECISO): 60 s, frasi chiare. Tolti Dante, Svezia e Costantinopoli (il proprietario: meglio togliere
# che correre, la voce deve capirsi). 48 s di parlato con la voce `chiara`.
BATTUTE = [
    ('borgo',
     'Al Nord Italia, i regali non li porta Babbo Natale: li porta Santa Lucia. E guai a spiarla: ti butta la cenere negli occhi!',
     'Regali? Li porta *Santa Lucia* | Se la spii: *cenere negli occhi*!'),
    ('siracusa',
     "Chi era? Una ragazza di Siracusa, vissuta nell'anno trecentoquattro. Il suo nome viene da lux: luce.",
     'Siracusa, anno *304* | LUX = *luce*'),
    ('poveri',
     'Regalò la sua dote ai poveri. Il fidanzato, offeso, la denunciò ai Romani.',
     'La dote ai *poveri* | Il fidanzato la *denuncia*'),
    ('leggende',
     'Quando i Romani vollero portarla via, nemmeno mille buoi riuscirono a smuoverla. E il fuoco non la bruciò.',
     'I Romani vogliono *portarla via* | *Mille buoi* non la smuovono | Il *fuoco* non la brucia'),
    ('occhi',
     'Nei quadri ha due occhi su un piattino: è la protettrice della vista.',
     'Due *occhi* sul piattino | Protettrice della *vista*'),
    ('sole',
     'La sua festa è il tredici dicembre: il giorno più corto che ci sia, dice il proverbio!',
     '*13 dicembre* | Il giorno *più corto*'),
    ('cuccia',
     'In Sicilia si mangiano cuccìa e arancine, per ricordare la nave di grano che salvò Palermo dalla fame.',
     '*Cuccìa* e *arancine* | La *nave del grano* | Palermo salva dalla *fame*'),
    ('viaggio',
     'Poi i Veneziani la portano a Venezia: ecco perché la stazione si chiama così!',
     '1204: i *Veneziani* | la portano a *Venezia*!'),
    ('venezia',
     'Sai perché la stazione di Venezia si chiama Santa Lucia? Te lo racconto!',
     'Perché si chiama *Santa Lucia*?'),
    ('finale',                                   # 12/12 sera, testo di Giulio
     "La notte del dodici dicembre, porta regali ai bambini che si sono comportati bene. "
     "Ricordati di lasciare carote e fieno per l'asinello, e vai a letto presto!",
     "Regali ai bambini *buoni* | *Carote* e *fieno* per l'asinello | e tutti *a letto presto*!"),
    ('cta',                                      # chiusura: Lucia guarda in camera
     "E te? Hai fatto il bravo quest'anno?",
     "E te, hai fatto il *bravo* quest'anno?"),
]


def battuta(nome):
    return next(b for b in BATTUTE if b[0] == nome)


def voce():
    return [b[1] for b in BATTUTE]


def parole():
    return sum(len(b[1].split()) for b in BATTUTE)

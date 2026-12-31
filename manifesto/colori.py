"""I colori di Manifesto, tutti in questo file.

Il motore (js/disegno.js) calcola luci, ombre e puntini sempre con le stesse chiavi, cioe' i colori della prima versione. Solo alla fine ogni chiave
diventa il colore della tavolozza in uso: cambiare una tinta non sposta un pixel e non ridisegna niente.

Due tavolozze: "manifesto" (Giulio, 26/12/2026) e "neon" (la prima, 25/12/2026, per confronto). Per provare colori nuovi se ne aggiunge un'altra
accanto, con un nome suo: quella approvata non si tocca.
  python3 -m manifesto.film piazza                         tavolozza "manifesto"
  MANIFESTO_COLORI=neon python3 -m manifesto.film piazza   tavolozza "neon"
"""
from __future__ import annotations
import os, re
import numpy as np

# I sei colori di Giulio. Tutto il resto sono le loro ombre (vanno verso il Navy) e le loro luci (vanno verso l'Ivory).
NAVY, BLUE, GREEN, TOMATO = "101B35", "347FAF", "399565", "D94F45"      # elementi
IVORY, SUN = "F2E9D8", "EAB957"                                         # caption: base e parola in evidenza. L'Ivory fa anche i bianchi degli elementi

MANIFESTO = dict(
    # sette toni dal piu' scuro al piu' chiaro; il quarto e' il colore pieno
    scala=[f"070E21 {NAVY} 15233E 1A2C4A 213859 29466B 345C84",           # 0 suolo e fondo
           f"0E3832 0C5947 1E7D59 {GREEN} 4CA871 76C086 D3E6BF",          # 1 verde
           f"293651 45546F 6C7B92 99A6B8 C0CAD4 E3DFD5 {IVORY}",          # 2 bianco: luce calda, ombra fredda
           f"501F29 842A37 B73D3E {TOMATO} E45E50 ED7E6C F6C4AE",         # 3 rosso
           f"152F4D 1E4A73 296A98 {BLUE} 4797C2 75BAD8 C5E5E7",           # 4 azzurro
           "091123 0F1A32 16243F 1E314F 284164 345C84 6594B7"],           # 5 blu scuro (muri interni, occhi, capelli, scarpe)
    bordo=f"{NAVY} 0C5947 3F4E69 842A37 1E4A73 233959",
    alone="213859 276254 5D6A81 843F44 2F6F9B 213859", alone2="1A2C4A 143B42 2F3C56 472A3B 224A6F 1A2C4A",      # vicino, lontano
    tinte="173143 17494A 256A58 358A62 321F35 5C2333 8F333A C94A42 1B3555 1F4A6F 306F9C 4C9EC7",                # muri e pavimento toccati da luce verde, rossa, azzurra
    velo=NAVY,
    # testi: base (2) sempre Ivory, parola chiave sempre Sun. su, giu = meta' alta e bassa della lettera
    testo={2: dict(su=IVORY, giu="E0D8C9", lampo="FFFAEE", esce="6C7B92", bordo=NAVY, alone="64708F 2A3654", pieno=1.),
           0: dict(su=SUN, giu="DDA746", lampo="FFF0CF", esce="8C6A35", bordo=NAVY, alone="99662E 46301F", pieno=1.)})


# [PROPOSTA] pelle colorata, dal piu' scuro al piu' chiaro: chiara, mediterranea, scura. Le ombre vanno verso il viola-Navy, le luci verso l'Ivory; lontana dal Sun (scritte) e dal Tomato (labbra, capelli).
PELLI = ["2F2740 5C4356 966A70 C99484 E8BDA0 F3D6BC FAEBD8", "2E233A 5B3A4A 8F5A58 BF7F67 DFA681 EEC39D F7DDBC", "231D30 432C3A 68423F 8C5C49 AE7A58 C79870 DDB88F"]

# [PROPOSTA] il manto di Alex in Manifesto: pelo blu, crema, nero (naso, pupille, sopracciglia), dentro della bocca, bordo del pelo e della crema. I toni centrali sono quelli ufficiali del 2.5D (Bibbia 2.4); occhi, foulard e naso usano gia' verde, rosso e blu scuro della tavolozza.
MANTO = ["10142C 1A2244 263160 35447C 495B98 6C7FBE A9B8E6", "3A3140 6A5A62 9A8A86 C4B2A4 E0D0BE F0E6D6 FCF4E6", "070A14 090D1A 0C1122 10172C 171F3A 2A355E 8E9BC4", "14060C 2A0A14 44101C 5C1826 722030 8C2C38 AE4A50", "121A3A 584A54"]

# I colori del quadro della Gioconda, presi dalla foto mandata da Giulio e APPROVATI il 28/12/2026 ("Scelgo A"): colli, veste, pelle, capelli, seta, terra, cielo, monti, labbra, oro, poi i contorni. Li usa solo lei (gioconda.js): il resto del mondo resta nella tavolozza Manifesto.
DIPINTO = ["1D1418 33251F 50402A 6B5B34 867443 A49258 C4B479", "0B0718 161022 231B28 353029 4C4732 6D663C 978E54", "3A2019 6A4526 966C38 BC9450 D8B768 EACD82 F7E6A6", "0E0710 1C0F16 301A1C 4A281F 6B3C24 8E5B32 B98D52", "1A0D1A 351B1E 56301F 7C4A24 A56C2E CB9745 E8C873", "2D1A22 4C2A28 6E3C2E 8C5434 A8703F C49158 DDB882", "4F5B41 68744F 7F8A5E 96A06C ACB47D C1C593 D8D6AE", "1E2A2A 2E3F3B 41554D 566D60 6F8674 8DA08A AEBB9F", "3A1818 5A2820 7C3C28 9C5636 B87348 D09463 E4B888", "24130F 47270F 754713 A87321 D3A03C EFC96A FBEBB0", "33251F 0B0718 6A4526 0E0710 351B1E 4C2A28 68744F 2E3F3B 5A2820 47270F"]
# [PROPOSTA] Alex "ricco" (Andrei, 28/12/2026: "se devi uscire dalle regole del manifesto per rendere meglio l'animazione di alex fai pure"): colori solo suoi, sfumati e senza puntini.
# Il motore non manda un colore ma (materiale, quanta luce, luce calda o fredda) con la trasparenza a 128; qui diventa colore. Una riga per materiale, dal buio alla luce piena.
RICCO = {1: "0E1430 1B2654 2B3C78 3E5499 5570B8 7690D2 A9BFEA", 2: "54465A 9A8B96 CABCBE E6DACF F5ECE0 FCF6EC FFFDF6", 3: "05070E 0B0E1A 131726 1E2436 30384E 55607A 98A4BC", 4: "070A18 0B0F22 11162E 1A213F 27305A 3C487C 6C7BB0",
         5: "3E0F1C 741B28 A92B30 D53F3A EC5D4C F88A70 FFBCA2", 6: "1A060E 2E0A16 4A1220 66192A 7E2434 96323E B04A50", 7: "4A1424 8A2C3E B94A56 DC6A70 EE8A8A F8AFAA FFD6CE", 8: "5A4E62 8E8492 BDB4B4 E0D8CE F4EEE2 FCF8F0 FFFFFF",
         9: "5A668A 8E9CBA BCC6D6 DEE3E8 F3F4F2 FCFBF8 FFFFFF", 10: "04160F 08281B 0D3C28 135237 1B6946 268258 3A9E70", 11: "0A3A26 115838 1B7A4C 2A9C62 42B878 66D094 98E6B6", 12: "1A6A40 2C8E56 46AF6E 66CB88 8CE0A4 B4F0C2 DAFBE0", 13: "02040A 04070F 070B16 0B101E 121829 1D253A 343E58", 14: "C8D2E0 DCE4EE EEF2F6 F8FAFB FFFFFF FFFFFF FFFFFF",
         15: "46384A 80686E B2978F D6BDAE E9D6C6 F4E7DA FCF5EC", 16: "3E2440 6A4460 966A80 BC8C9C D6ACB4 E8CACC F6E4E2", 17: "0C0A18 161228 221A34 322640 44364E 5E4E62 86768A",
         18: "4A2A3A 6E4656 8E6270 AC7E88 C49A9E D8B6B4 ECD6D0"}


def _ricco():
    """Una tabella (materiale, luce 0-255) -> colore, sfumata fra i sette toni."""
    L = np.zeros((32, 256, 3)); x = np.linspace(0, 6, 256)
    for k, r in RICCO.items(): t = _toni(r) ** 1.6; L[k] = np.stack([np.interp(x, np.arange(7), t[:, c]) for c in range(3)], 1) ** (1 / 1.6)
    return L


# Prove di pelle chieste da Giulio il 27/12: stessa scala di sette toni. Solo per il foglio 21, nessun film le usa
PELLI_PROVA = {"mediterranea": PELLI[1], "gialla": "2E2A38 5C4B3B 96793A CFA940 F4D35C F9E48C FCF3C6", "arancione": "2F2036 65333B A3523A D47840 F29A50 F8BB82 FBDFBC", "azzurra": "1B2B4C 2D4F7A 4781A8 6FB0CE 9CD7E6 C2E8EF E6F5F3"}


def _toni(s): return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in s.split()], float)


_TAB = []
def _RICCO():
    if not _TAB: _TAB.append(_ricco())
    return _TAB[0]


def _chiavi():
    """Le chiavi si leggono dal motore, cosi' esistono in un posto solo: scala (6 righe), bordo, alone, alone2, tinte del pavimento, tinte dei muri."""
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "js", "disegno.js"), encoding="utf8").read(); r = re.findall(r"hx\('([0-9A-F ]+)'\)", js)[:11]
    assert [len(x.split()) for x in r] == [7] * 6 + [6, 6, 6, 7, 12] and set(r[9].split()) <= set(r[10].split()), "tavolozza del motore cambiata"
    return r


def _chiavi_pelle():
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "js", "disegno.js"), encoding="utf8").read(); return re.findall(r"hx\('([0-9A-F ]+)'\)", js)[11:30]


class Tavolozza:
    def __init__(s, nome, scala, bordo, alone, alone2, tinte, velo, testo, pelli=None, manto=None):
        s.nome = nome; s.scala = [_toni(x) for x in scala]; s.velo = _toni(velo)[0]
        T = {k: {c: (_toni(v) if isinstance(v, str) else v) for c, v in d.items()} for k, d in testo.items()}; s.testo = {k: T.get(k, T.get(0)) for k in (1, 2, 3, 4)}
        K = _chiavi(); chiavi = np.concatenate([_toni(x) for x in K[:9] + [K[10]]]).astype(int); nuovi = np.concatenate(s.scala + [_toni(x) for x in (bordo, alone, alone2, tinte)]).astype(np.uint8); assert len(chiavi) == len(nuovi)
        s.coppie = {}
        for k, v in zip(chiavi, nuovi):
            c = tuple(int(x) for x in v); assert s.coppie.setdefault(tuple(int(x) for x in k), c) == c, f"la chiave {k} ha due colori: {c} e {s.coppie[tuple(int(x) for x in k)]}"
        K2 = _chiavi_pelle(); P = _toni(" ".join(K2[:3])).astype(int)      # la pelle colorata (proposta): tre carnagioni, ognuna sette toni. Chi non la usa non cambia
        for k, v in zip(P, _toni(" ".join(pelli or PELLI)).astype(np.uint8)): s.coppie[tuple(int(x) for x in k)] = tuple(int(x) for x in v)
        for k, v in zip(_toni(" ".join(K2[3:8])).astype(int), _toni(" ".join(manto or MANTO)).astype(np.uint8)): assert tuple(int(x) for x in k) not in s.coppie; s.coppie[tuple(int(x) for x in k)] = tuple(int(x) for x in v)
        for k, v in zip(_toni(" ".join(K2[8:])).astype(int), _toni(" ".join(DIPINTO)).astype(np.uint8)): assert s.coppie.setdefault(tuple(int(x) for x in k), tuple(int(x) for x in v)) == tuple(int(x) for x in v), "i colori del quadro toccano una chiave che c'e' gia'"
        s.uguale = all(k == v for k, v in s.coppie.items()); s._lut = None

    def scambia(s, img):
        """Fotogrammi del motore (…, 3 o 4 canali) -> stessi pixel, colori di questa tavolozza."""
        if s.uguale and not (img.shape[-1] == 4 and (img[..., 3] == 128).any()): return img
        if s._lut is None:
            s._lut = np.zeros(1 << 24, np.uint8); s._col = np.zeros((len(s.coppie) + 1, 3), np.uint8)
            for i, ((r, g, b), v) in enumerate(s.coppie.items(), 1): s._lut[r << 16 | g << 8 | b] = i; s._col[i] = v
        out = img.copy(); piano = out.reshape(-1, *img.shape[-3:]) if img.ndim > 3 else out[None]
        for f in piano:
            ri = f[..., 3] == 128 if f.shape[-1] == 4 else None      # Alex "ricco": materiale, luce, caldo
            if ri is not None and ri.any():
                m = f[ri]; w = (m[:, 2].astype(float) - 128)[:, None] / 128 * np.array([.55, .08, -.55]); col = np.clip(_RICCO()[m[:, 0], m[:, 1]] * (1 + w), 0, 255); f[ri] = 0; f[ri, :3] = [int(c) for c in next(iter(s.coppie))]
            else: col = None
            i = s._lut[f[..., 0].astype(np.uint32) << 16 | f[..., 1].astype(np.uint32) << 8 | f[..., 2]]
            if not i.all(): raise ValueError(f"colore fuori tavolozza: {f[i == 0][0][:3]}")
            f[..., :3] = s._col[i]
            if col is not None: f[ri, :3] = np.round(col).astype(np.uint8); f[ri, 3] = 255
        return out


def _neon():
    """La prima versione: i colori sono le chiavi stesse. I testi hanno il colore della loro famiglia."""
    K = _chiavi(); t = [x.split() for x in K[:6]]; b, a1, a2 = (K[i].split() for i in (6, 7, 8)); T = {}
    for k in (1, 2, 3, 4): u = 6 if k == 2 else 4; T[k] = dict(su=t[k][u], giu=t[k][u - 1], lampo=t[k][6], esce=t[k][3 if k == 2 else 2], bordo=b[k], alone=f"{a1[k]} {a2[k]}", pieno=.92)
    return dict(scala=K[:6], bordo=K[6], alone=K[7], alone2=K[8], tinte=K[10], velo="0A1130", testo=T)


# di giorno le lettere sono le stesse, ma l'alone e' un'ombra Navy: quello luminoso, sul chiaro, sembra sporco
_GIORNO = dict(MANIFESTO, testo={k: dict(v, alone=f"{NAVY} 213859") for k, v in MANIFESTO["testo"].items()})
TAVOLOZZE = {"manifesto": Tavolozza("manifesto", **MANIFESTO), "manifesto_giorno": Tavolozza("manifesto_giorno", **_GIORNO), "neon": Tavolozza("neon", **_neon())}
ORA = TAVOLOZZE[os.environ.get("MANIFESTO_COLORI", "manifesto")]


def usa(nome):
    """Cambia tavolozza da qui in poi. Torna il nome di quella di prima."""
    global ORA
    prima, ORA = ORA.nome, TAVOLOZZE[nome]; return prima


def rgb(c): return tuple(int(v) for v in np.asarray(c).reshape(3))

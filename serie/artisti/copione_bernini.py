"""Voce del copione di Bernini (episodio 04). Testo di Claude con parti del prompt di ChatGPT portato da Giulio (23/12/2026).
  /home/user/voci/.venv/bin/python -m serie.artisti.copione_bernini  -> audio/voice/artisti/bernini_copione.wav + .json
"""
from serie.artisti.copione_leonardo import main

SCENE = [
    (2, 7, 17, ["{Bernini|beɾnˈini} was born in Naples, in 1598.", "A prodigy at eight... or so he said.", "The Pope called him the next {Michelangelo|mikelˈandʒelo}. No pressure."]),
    (3, 17, 24, ["{Michelangelo's|mikelˈandʒeloz} David stands still.", "{Bernini's|beɾnˈiniz} David... throws.", "And that face? They say it's his own."]),
    (4, 24, 33, ["Apollo chases Daphne.", "He touches her... and she turns into a tree.", "Her fingers become leaves. All of this... in marble."]),
    (5, 33, 41, ["Then he built a bell tower for Saint Peter's.", "Cracks appeared. The new Pope tore it down.", "His rivals loved it."]),
    (6, 41, 49, ["His comeback? The story goes, he left a fountain model where the Pope had to see it.", "The Pope stopped. {Bernini|beɾnˈini} was back."]),
    (7, 49, 56, ["He gave Saint Peter's a giant bronze canopy, and two enormous arms.", "The man couldn't leave Rome alone."]),
    (8, 56, 62, ["He died in Rome in 1680, at 81.", "But his marble? Still moving."]),
    (9, 62, 70, ["Follow 8-bit Italy for the next legendary Italian artist.", "Trust me... this country has some incredible stories.",
                 "{Capisci?|kapˈiʃʃi?}"]),
]

if __name__ == "__main__":
    main("bernini", SCENE)

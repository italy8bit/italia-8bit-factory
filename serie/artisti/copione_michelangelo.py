"""Voce del copione di Michelangelo (episodio 03). Testo approvato da Giulio il 23/12/2026.
  /home/user/voci/.venv/bin/python -m serie.artisti.copione_michelangelo  -> audio/voice/artisti/michelangelo_copione.wav + .json
"""
from serie.artisti.copione_leonardo import main

SCENE = [
    (2, 7, 16, ["{Michelangelo|mikelˈandʒelo} was born in 1475, in {Caprese|kaprˈeːze}, Tuscany.", "He trained as a painter.", "But his real love? Marble."]),
    (3, 16, 23, ["As a teenager, he entered the circle of Lorenzo {de' Medici|de mˈɛːditʃi}.", "Talented. Ambitious. Never satisfied."]),
    (4, 23, 29, ["His {Pietà|pjetˈa}? Cold stone that looks like skin.", "It's the only work he ever signed."]),
    (5, 29, 37, ["Then came David. Over five metres tall.", "Carved from a block other sculptors had abandoned.", "One man's trash..."]),
    (6, 37, 46, ["Then the Pope asked him to paint a ceiling. The Sistine Chapel.", "Small problem: he was a sculptor.", "Four years later... this."]),
    (7, 46, 53, ["The Creation of Adam. Two fingers, almost touching.", "His neck never forgave him. He even wrote a poem about it."]),
    (8, 53, 62, ["He kept carving until his final days.", "He died in Rome in 1564.", "He was 88."]),
    (9, 62, 70, ["Follow 8-bit Italy for the next legendary Italian artist.", "Trust me... this country has some incredible stories.",
                 "{Capisci?|kapˈiʃʃi?}"]),
]

if __name__ == "__main__":
    main("michelangelo", SCENE)

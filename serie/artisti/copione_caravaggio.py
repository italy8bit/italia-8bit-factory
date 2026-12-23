"""Voce del copione di Caravaggio (episodio 02). Testo approvato da Giulio il 23/12/2026.
  /home/user/voci/.venv/bin/python -m serie.artisti.copione_caravaggio  -> audio/voice/artisti/caravaggio_copione.wav + .json
"""
from serie.artisti.copione_leonardo import main

SCENE = [
    (2, 7, 17, ["{Michelangelo Merisi|mikelˈandʒelo merˈiːzi}, better known as {Caravaggio|karavˈadʒːo}, was born in Milan, in 1571.",
                "He trained as a painter. And as a troublemaker."]),
    (3, 17, 23, ["Fights. Insults. Arrests.", "He even threw a plate of artichokes at a waiter. True story."]),
    (4, 23, 29, ["But with a brush in his hand? Another level.", "He painted real people: dirty feet, wrinkles and all."]),
    (5, 29, 38, ["His secret weapon? {Chiaroscuro|kjaroskˈuːro}.", "Strong light. Deep darkness. Like a scene from a movie.",
                 "Suddenly, religious paintings felt real."]),
    (6, 38, 47, ["In Rome, everyone important wanted his paintings.", "Then, in 1606, he killed a man in a fight... and fled the city."]),
    (7, 47, 53, ["His masterpiece? The Calling of Saint Matthew.", "Look at that light. Drama, realism, darkness."]),
    (8, 53, 62, ["He spent his last years on the run, hoping to return to Rome.",
                 "He died in 1610, in {Porto Ercole|pˈɔrto ˈɛrkole}, Tuscany. He was just 38."]),
    (9, 62, 70, ["Follow 8-bit Italy for the next legendary Italian artist.", "Trust me... this country has some incredible stories.",
                 "{Capisci?|kapˈiʃʃi?}"]),
]

if __name__ == "__main__":
    main("caravaggio", SCENE)

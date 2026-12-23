"""Intro della serie artisti: la ruota deve andare bene per tutti gli artisti. python3 -m tests.test_artisti"""
from serie.artisti import ruota as R
from serie.artisti.opere import OPERE

base = R.mazzo("leonardo")
for a in R.ORD:
    m = R.mazzo(a)
    fila = [m(j) for j in range(-12, R.I_SCELTO + 4)]
    assert all(x != y for x, y in zip(fila, fila[1:])), (a, "due riquadri uguali vicini", fila)
    assert m(R.I_SCELTO) == a and a not in [m(j) for j in range(R.I_SCELTO - R.ULTIMI, R.I_SCELTO)]
    assert [m(j) for j in range(-12, R.I_SCELTO - R.ULTIMI)] == [base(j) for j in range(-12, R.I_SCELTO - R.ULTIMI)], (a, "l'inizio deve essere identico")
    assert R.ARTISTI[a]["opera"] in OPERE
    assert R.os.path.exists(f"audio/voice/artisti/intro_{a}.wav"), (a, "manca la voce")
    for k in ("nome", "cognome"):
        assert not R.ARTISTI[a][k] or R.scritta(R.ARTISTI[a][k], 4).shape[1] <= 336, (a, k, "nome troppo largo")
p = [R.posto(i / 300) for i in range(-300, 2101)]
assert all(y >= x - 1e-9 for x, y in zip(p, p[1:])), "la ruota non torna mai indietro"
v = [y - x for x, y in zip(p[300:], p[301:])]
assert all(b <= a + 1e-6 for a, b in zip(v, v[1:])), "la ruota rallenta sempre"
assert abs(R.posto(R.T_SCELTO) - R.I_SCELTO) < 1e-9
print("OK: 10 artisti, ruota sempre in avanti, inizio identico in tutti gli episodi")

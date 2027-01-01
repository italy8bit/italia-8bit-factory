# Nobody's Home: regia dell'hook (scena 1) e quadri provvisori per ogni altra battuta (servono al provino delle voci). Uso: python3 manifesto/regie/nobodys_home_regia.py -> regie/nobodys_home.json
import json, os, sys
R = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, R)
from _attrezzi import P, L, secondo
C = json.load(open(os.path.join(R, "nobodys_home_copione.json"), encoding="utf8")); v = os.path.join(R, "nobodys_home_voce.json")
if os.path.exists(v): V = json.load(open(v, encoding="utf8"))
else: from manifesto.regista import stima; V = stima(C)      # finche' non ci sono le registrazioni
T = lambda x: round(secondo(x, V) * 30) / 30; FINE = C["durata"]
# scena 1: la camera sono gli occhi del ladro; la torcia passa su un quadro, sulla Nonna (che sembra un quadro), sul muro, e torna indietro
h, late, urlo, luce, rob = T("01:home"), T("02"), T("02b"), T("03-0.35"), T("03:robbery"); Q = -.80, 1.36
mira = [[0, *Q], [max(.1, h - .75), *Q], [h - .05, .05, 1.33, "dolce"], [h + .15, .05, 1.33], [h + .55, 1.15, 1.5, "dolce"], [late - .75, 1.2, 1.5], [late - .4, .05, 1.34, "dolce"]]
via = lambda t, p, g, f: dict(t=t, pos=p, guarda=g, fov=f)
hook = dict(luogo="ritratti", pelle=2, calmo=True, luce=[[0, "torcia"], [luce, "lampada", .05]], set=dict(torcia=dict(da=[.24, 1.40, .92], mira=mira, spenta=urlo, mano=[0, urlo], terra=dict(da=urlo, a=luce, pos=[-.05, .12, .05], guarda=[-.25, 1.5, .72]))),
 chi=dict(ladro=dict(dove=[-.25, .72, 178]), nonna=dict(dove="poltrona", opzioni=dict(sbatte=dict(fino=urlo, quando=[late - .28])))), presenti=dict(ladro=[[urlo, 99]]),
 tiene=dict(ladro=[["D", "piedePorco", T("03:is"), 99]]), cose=[dict(e="impronte", o=dict(n=7), x=-.25, y=0, z=.78, da=luce), dict(e="saccoLadro", x=-.95, y=0, z=1.0, da=urlo)],
 azioni=dict(ladro=[[-9, "paura"], [T("03:is"), "regge", {"y": 1.55, "x": .34, "z": .22}], [T("04:Shoes"), "fermo"]], nonna=[[-9, "conserte"]]),
 facce=dict(nonna=[[-9, "neutra"], [late - .3, "scettica"]], ladro=[[-9, "scandalizzata"], [luce, "spaventata"], [T("03:is"), "arrabbiata"], [T("04:Shoes"), "colpevole"]]), guarda=dict(nonna=[[-9, "noi"], [late - .25, "ladro"]], ladro=[[-9, "nonna"]]),
 inquadra=[dict(da=0, via=[via(0, [-.10, 1.60, 1.95], [-.52, 1.38, -1.35], 37), via(max(.1, h - .75), [-.08, 1.60, 1.95], [-.48, 1.38, -1.35], 37), via(h, [0, 1.60, 1.95], [.04, 1.37, -1.35], 37), via(h + .65, [.06, 1.60, 1.92], [.50, 1.40, -1.35], 37), via(late - .35, [.04, 1.56, 1.80], [.05, 1.33, -1.35], 36), via(urlo, [.05, 1.44, 1.05], [.05, 1.30, -1.35], 34)], trema=.006, limiti=False),
  dict(da=urlo, piano="primo", chi="ladro", lato=10, quota="basso", aria=.9, mossa="schianto"), L(luce, [2.35, 1.45, 2.9], [-.12, 1.0, .1], 50, limiti=False), P(T("03:is"), "mezza", "ladro", quota="basso", lato=-16, mossa="avanti"), P(T("04-0.15"), "primo", "nonna", lato=10, mossa="avanti"), L(T("04:Shoes-0.1"), [.55, .95, -.15], [-.20, .10, 1.0], 44, limiti=False)])
# da qui in poi: quadri provvisori, uno per battuta
LD = dict(attore="ladro", vestito="ladroCalzini"); CU = dict(luogo="cucina", pelle=2, calmo=True); PA = dict(attore="ambrogio"); VIG = dict(attore="bruna")
pr = lambda n, chi, lato=12, piano="primo", **k: P(T(n + "-0.15"), piano, chi, lato=lato, **k)
def scena(titolo, da, a, **o): return dict(titolo=titolo, da=T(da) if isinstance(da, str) else da, a=T(a) if isinstance(a, str) else a, opz=o)
S = [scena("Nobody's home", 0, "05-0.2"), 
 scena("In cucina", "05-0.2", "13-1.0", **CU, chi=dict(ladro=LD | dict(dove="tavoloS"), nonna=dict(dove="tavoloD")), facce=dict(ladro=[[-9, "arrabbiata"], [T("07-0.2"), "sorpresa"], [T("12-0.3"), "commossa"]], nonna=[[-9, "scettica"]]), inquadra=[pr("05", "ladro"), pr("06", "nonna", -12), pr("07", "ladro"), pr("08", "nonna", -12), pr("10", "ladro"), pr("11", "nonna", -12), pr("12", "ladro")]),
 scena("La mamma", "13-1.0", "18-1.5", **CU, chi=dict(ladro=LD | dict(dove="tavoloS"), nonna=dict(dove="tavoloD")), facce=dict(ladro=[[-9, "colpevole"], [T("16-0.5"), "spaventata"]], nonna=[[-9, "scettica"], [T("17-0.3"), "contenta"]]), inquadra=[pr("13", "nonna", -12), pr("14", "ladro"), pr("15", "nonna", -12), pr("16", "ladro"), pr("17", "nonna", -12)]),
 *[scena("La telefonata", a, b, **(dict(luogo="auto", pelle=2, calmo=True, chi=dict(bruna=VIG | dict(dove="guida")), inquadra=[dict(piano="primo", chi="bruna", da=T(a))]) if chi == "bruna" else CU | dict(chi=dict(ladro=LD | dict(dove="tavoloS")), facce=dict(ladro=[[-9, "spaventata"]]), inquadra=[dict(piano="primo", chi="ladro", lato=-14, da=T(a))]))) for a, b, chi in [("18-1.5", "19-0.3", "ladro"), ("19-0.3", "20-0.2", "bruna"), ("20-0.2", "21-1.2", "ladro"), ("21-1.2", "22-0.8", "bruna")]],
 scena("Police!", "22-0.8", "24-2.0", **CU, chi=dict(bruna=VIG | dict(dove="sinistra"), nonna=dict(dove="fornello")), facce=dict(bruna=[[-9, "furiosa"]]), inquadra=[pr("22", "bruna", piano="mezza"), pr("23", "nonna", 150)]),
 scena("I padroni di casa", "24-2.0", "29-1.5", luogo="soggiorno", pelle=2, calmo=True, chi=dict(ladro=LD | dict(dove="divanoS"), bruna=VIG | dict(dove="divanoD"), padrone=PA | dict(dove="centro")), facce=dict(padrone=[[-9, "scandalizzata"], [T("25-0.1"), "scettica"]], ladro=[[-9, "colpevole"], [T("27-0.4"), "sorpresa"]], bruna=[[-9, "sorpresa"]]), inquadra=[pr("24", "padrone"), pr("25", "ladro"), pr("26", "padrone"), pr("27", "ladro"), pr("28", "bruna", -12)]),
 scena("All'alba", "29-1.5", "30-2.5", luogo="auto", pelle=2, calmo=True, chi=dict(nonna=dict(dove="guida")), facce=dict(nonna=[[-9, "complice"]]), inquadra=[P(T("29-1.5"), "primo", "nonna")]),
 scena("Un'altra casa", "30-2.5", FINE, luogo="ritratti", pelle=2, calmo=True, luce="torcia", set=dict(casa=2), chi=dict(nonna=dict(dove="poltrona")), azioni=dict(nonna=[[-9, "conserte"]]), inquadra=[L(T("30-2.5"), [.03, 1.55, 1.7], [.05, 1.33, -1.35], 36, limiti=False)])]
S[0]["opz"] = hook; relativa = lambda o, d: o      # i tempi dentro le scene sono secondi della scena: si toglie l'inizio
def sposta(o, d):
    """I tempi scritti sopra sono secondi del film; nelle scene contano dall'inizio della scena."""
    for q in o.get("inquadra", []): q["da"] = round(max(0, q["da"] - d), 3)
    if o.get("inquadra"): o["inquadra"][0]["da"] = 0
    for k in ("facce", "azioni", "guarda"):
        for r in o.get(k, {}).values():
            for x in r: x[0] = x[0] if x[0] < 0 else round(x[0] - d, 3)
for i, s in enumerate(S):
    if i: sposta(s["opz"], s["da"])
    s |= dict(n=i + 1, nome="scena", testi=[])
json.dump(dict(titolo=C["titolo"], stato="PROVA: hook e provino delle voci", lingua="en", scene_js="regista", durata=FINE, fps=30, bpm=120, loop=True, stacco=.15, testi="manifesto", scene=S), open(os.path.join(R, "nobodys_home.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(len(S), "scene:", " ".join(f"{s['da']:.1f}" for s in S), FINE)

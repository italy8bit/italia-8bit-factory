"""Scrive regie/azienda_yacht.json: la regia dello yacht coi numeri in fila. Uso: python3 manifesto/regie/azienda_yacht_regia.py"""
import json, os; Q = os.path.dirname(os.path.abspath(__file__)) + "/"; C = json.load(open(Q + "azienda_yacht_copione.json"))
D = C["durata"]; R = "02:sacrifici+0.10"; T = "06>+0.30"      # R = la camera arretra, T = stacco: Alex rema
A = [.05, -1.53, 9.0]      # il canottino
V = json.load(open(Q + "azienda_yacht_voce.json"))["battute"]; VIA = {n: round(V[n]["a"] - .09, 2) for n in ("01", "03", "04", "05", "06")}      # le scritte escono prima dello stacco, non restano sull'inquadratura dopo
opz = dict(luogo="yacht", pelle=2, calmo=True, ricco=1, animato=1,
 luce=[[0, "ufficio"], [R, "mattina", .7]],
 chi=dict(alex=dict(dove="dipendente", opzioni=dict(ricco=1, seme=.573)), capo=dict(attore="titolare", dove="capo")),
 va=dict(alex=[["03-0.20", None, "dialogoA", dict(taglio=True)], [T, None, "canottino", dict(taglio=True)]], capo=[["03-0.20", None, "dialogoC", dict(taglio=True)], [T, None, "prua", dict(taglio=True)]]),
 guarda=dict(alex=[[-9, "capo"], ["02>+0.35", "mare"], ["02>+1.25", "cappello"], ["03-0.20", "capo"], ["06>-0.15", "noi"], [T, "noi"]], capo=[[-9, "alex"], ["02:dobbiamo", "noi"], ["02>+0.30", "alex"], [T, "noi"]]),
 azioni=dict(alex=[[-9, "fianco"], ["01:ferie-0.25", "tada", {}, .35], ["02-0.10", "fermo", {}, .35], ["03-0.20", "fermo"], ["03:yacht-0.25", "chevuoi", dict(da=1), .3], ["04+0.10", "conte", {}, .4], ["05-0.20", "io", {}, .3], [T, "rema"]],
             capo=[[-9, "conserte"], ["02-0.45", "scandalo", dict(da=1), .25], ["02:dobbiamo-0.2", "tieni", {}, .35], ["02>+0.45", "brinda", {}, .4], ["03-0.20", "tieni"], ["06-0.10", "brinda", {}, .35], [T, "brinda"]]),
 facce=dict(alex=[[-9, "sfacciato"], ["02+0.15", "ma che fai", .2], ["02:dobbiamo", "scettico", .25], ["02>+0.35", "sorpreso", .2], ["03-0.20", "sospettoso"], ["04+0.25", "giudico", .25], ["05-0.10", "preoccupato", .25], ["06+0.25", "beccato", .2], [T, "pausa"], ["07:cambia-0.10", "annoiato", .3], ["07:rema>+0.10", "occhi al cielo", .3]],
            capo=[[-9, "neutra"], ["02-0.12", "scandalizzata", .15], ["02:dobbiamo-0.1", "commossa", .3], ["02>+0.35", "fiera", .3], ["03+0.4", "sorpresa", .2], ["04-0.15", "presuntuosa", .25], ["06-0.10", "furba", .2], [T, "trionfante"]]),
 tiene=dict(capo=[["D", "spritz", "02:dobbiamo-0.1", 99]]),
 cose=[dict(e="berrettoCapitano", addosso=["capo", "testa"], da="02>+0.02", va=[["02>+0.02", [0, 1.7, 0]], ["02>+0.40", [0, 0, 0], "entra"]]),
       dict(e="canottino", x=A[0], y=A[1], z=A[2], gira=14, da=T), dict(e="cimaTraino", o=dict(a=[A[0] - .25, A[1] + .30, A[2] - 1.05], b=[0, .30, 6.35]), da=T),
       dict(e="remoA", mano=["alex", "D"], presa=[0, -.09, .02], mira=[A[0] - .68, A[1] + .44, A[2] + .27], da=T), dict(e="remoA", mano=["alex", "S"], presa=[0, -.09, .02], mira=[A[0] + .70, A[1] + .44, A[2] - .07], da=T)],
 riempi=[[0, "02-0.02", "alex", .35], ["03-0.20", "04-0.12", "alex", .45], ["05-0.12", "06-0.12", "alex", .5], [T, 99, "alex", .35]],
 inquadra=[
  dict(da=0, pos=[-.10, 1.30, 3.45], guarda=[-.10, 1.16, -.4], fov=46, mossa="avanti", quanto=.10),
  dict(da="02-0.02", pos=[.16, 1.60, 1.60], guarda=[.45, 1.40, -.36], fov=36, mossa="avanti", quanto=.06),
  dict(da="02:dobbiamo-0.05", pos=[.30, 1.52, 1.25], guarda=[.42, 1.44, -.36], fov=36, mossa="avanti", quanto=.05),
  dict(da=R, pos=[4.7, 4.35, 12.3], guarda=[.22, .30, 1.0], fov=45, passa=1.75, come="morbida", mossa="avanti", quanto=.05),
  dict(da="03-0.20", pos=[.80, 1.45, 2.75], guarda=[-.55, 1.24, 1.12], fov=47, mossa="avanti", quanto=.06),
  dict(da="04-0.14", pos=[-.55, 1.52, 2.95], guarda=[.70, 1.34, .95], fov=42, mossa="avanti", quanto=.05),
  dict(da="05-0.14", pos=[.74, 1.40, 2.42], guarda=[-.53, 1.31, 1.12], fov=46, mossa="avanti", quanto=.05),
  dict(da="06-0.14", pos=[-.32, 1.50, 2.55], guarda=[.72, 1.42, .95], fov=38, mossa="avanti", quanto=.05),
  dict(da=T, pos=[2.7, .95, 17.2], guarda=[.20, -.78, 6.5], fov=33, mossa="avanti", quanto=.05),
  dict(da="07:cambia-0.15", pos=[1.15, .05, 12.9], guarda=[.10, -.90, 9.0], fov=34, passa=1.1, come="morbida", mossa="avanti", quanto=.05)])
for p in opz["inquadra"]: p["limiti"] = False
f = dict(titolo=C["titolo"], stato=C["stato"], lingua="it", scene_js="regista", durata=D, fps=30, bpm=120, loop=False, stacco=.15, scritte_via=VIA, idea=C["idea"], fatto=C["fatto"], testi=C["testi"],
 suono=dict(tono="A", tema="casa", musica=[dict(umore="furbo", da=0, a="02:sacrifici", esce="taglio"), dict(umore="furbo", da="07-0.4", volume=-2, a=D)],
  colpi=[["02>+0.40", "tada", -3], [T, "colpo", -4]], effetti=[["02>+0.02", "soffio", -6], ["06>+0.45", "gulp", -40]], ambiente=[["ufficio", 0, "02:sacrifici+0.4", 0], ["porto", "02:sacrifici", D, 2]]),
 scene=[dict(n=1, nome="scena", titolo="Lo yacht", da=0, a=D, succede="Sembra un ufficio: Alex chiede le ferie, il titolare parla di crisi. La camera arretra ed e' uno yacht. L'azienda siamo tutti: Alex rema.", camera="due persone davanti alla parete, primo piano del titolare, carrello all'indietro che svela tutto, campo e controcampo, lungo dal mare che si stringe su Alex", luce="ufficio, poi mattina", suono="musica furba che si taglia sui sacrifici, gabbiani e mare", testi=[], opz=opz)])
json.dump(f, open(Q + "azienda_yacht.json", "w"), ensure_ascii=False, indent=1); print("ok")

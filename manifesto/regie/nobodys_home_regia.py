# Nobody's Home: per ora solo la regia dell'hook (PROVA). Uso: python3 manifesto/regie/nobodys_home_regia.py -> regie/nobodys_home.json
import json, os
R=os.path.dirname(os.path.abspath(__file__))+"/"
C=json.load(open(R+"nobodys_home_copione.json"))
mira=[[0,-.80,1.36],[.35,-.80,1.36],[1.0,.05,1.33,"dolce"],[1.15,.05,1.33],[1.55,1.15,1.5,"dolce"],[1.95,1.2,1.5],[2.3,.05,1.34,"dolce"]]
opz=dict(luogo="ritratti",pelle=2,calmo=True,luce=[[0,"torcia"],[5.0,"lampada",.05]],set=dict(torcia=dict(da=[.24,1.40,.92],mira=mira,spenta=3.75,mano=[0,3.75],terra=dict(da=3.75,a=4.75,pos=[-.05,.12,.05],guarda=[-.25,1.5,.72]))),
 chi=dict(ladro=dict(dove=[-.25,.72,178]),nonna=dict(dove="poltrona",opzioni=dict(sbatte=dict(fino=3.4,quando=[2.5])))),
 presenti=dict(ladro=[[3.75,99]]),tiene=dict(ladro=[["D","piedePorco",5.9,99]]),cose=[dict(e="impronte",o=dict(n=7),x=-.25,y=0,z=.78,da=5.0),dict(e="saccoLadro",x=-.95,y=0,z=1.0,da=3.75)],
 azioni=dict(ladro=[[-9,"paura"],[5.9,"regge",{"y":1.55,"x":.34,"z":.22}],[8.3,"fermo"]],nonna=[[-9,"conserte"]]),
 facce=dict(nonna=[[-9,"neutra"],[2.45,"scettica"]],ladro=[[-9,"scandalizzata"],[4.9,"spaventata"],[5.9,"arrabbiata"],[8.4,"colpevole"]]),
 guarda=dict(nonna=[[-9,"noi"],[2.4,"ladro"]],ladro=[[-9,"nonna"]]),
 inquadra=[dict(da=0,via=[dict(t=0,pos=[-.10,1.60,1.95],guarda=[-.52,1.38,-1.35],fov=37),dict(t=.35,pos=[-.08,1.60,1.95],guarda=[-.48,1.38,-1.35],fov=37),dict(t=1.0,pos=[.0,1.60,1.95],guarda=[.04,1.37,-1.35],fov=37),dict(t=1.65,pos=[.06,1.60,1.92],guarda=[.50,1.40,-1.35],fov=37),dict(t=2.3,pos=[.04,1.56,1.80],guarda=[.05,1.33,-1.35],fov=36),dict(t=3.7,pos=[.05,1.44,1.05],guarda=[.05,1.30,-1.35],fov=34)],trema=.006,limiti=False),
  dict(da=3.75,piano="primo",chi="ladro",lato=10,quota="basso",aria=.9,mossa="schianto"),
  dict(da=5.0,pos=[2.35,1.45,2.9],guarda=[-.12,1.0,.1],fov=50,limiti=False),dict(da=5.9,piano="mezza",chi="ladro",quota="basso",lato=-16,mossa="avanti"),dict(da=7.2,piano="primo",chi="nonna",lato=10,mossa="avanti"),dict(da=8.6,pos=[.55,.95,-.15],guarda=[-.20,.10,1.0],fov=44,limiti=False)])
f=dict(titolo=C["titolo"],stato="PROVA hook",lingua="en",scene_js="regista",durata=10,fps=30,bpm=120,loop=True,stacco=.15,testi="manifesto",scene=[dict(n=1,nome="scena",titolo="hook",da=0,a=10,testi=[],opz=opz)])
json.dump(f,open(R+"nobodys_home.json","w"),ensure_ascii=False,indent=1)

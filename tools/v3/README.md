# Sfondo "vicolo del paese" (stile v3)

Questi due file vanno nel ramo dello stile v3 (`claude/4-sheets-lighting-scenarios-cbnsrd`, quello con `assets/` e la
libreria di luci e cieli):
- `vicolo.js` -> `world/places/vicolo.js` (case a schiera con porte, finestre, persiane e vasi della libreria);
- `render_vicolo.py`: `PYTHONPATH=. python3 render_vicolo.py vicolo_giorno.npy giorno 150 '<camera JSON>'`.

La camera usata per la prova NPC + Alex è in `tools/npc_prova_vicolo.py` (`CAM`): deve essere la stessa.

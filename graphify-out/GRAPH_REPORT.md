# Graph Report - italia-8bit-factory  (2026-11-29)

## Corpus Check
- 79 files · ~67,346 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 816 nodes · 2647 edges · 35 communities (28 shown, 7 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 208 edges (avg confidence: 0.87)
- Token cost: 87,114 input · 0 output

## Community Hubs (Navigation)
- Primitive pixel art e cucina
- Audio chiptune e mix
- Mondo 3D three.js
- Persone 3D (corpi)
- Scene pizza (comuni)
- Render e foglio contatto
- Storyboard Italy feels like
- Camera a mosse
- Componenti grafici HUD
- Camera cinematografica 3D
- Pixel stabili e stabilizzatore
- Disegno testo e maschere
- Mesh 3D
- Trastevere 3D e luci
- Controlli e checklist
- Scena 3D scooter
- Scena pizza hook
- Camera3D proiezione
- Luoghi 2D Italia
- Regole progetto e brand
- Overlay grafico e cue
- Ponte Python-three.js
- Runner Chromium
- Font bitmap
- Scrittura video ffmpeg
- Camera a livelli
- Test card
- Palette 64 colori
- Trastevere 2D
- Positano 2D
- Venezia 2D
- Registro scene
- Sottotitoli

## God Nodes (most connected - your core abstractions)
1. `Canvas` - 85 edges
2. `paint()` - 85 edges
3. `Shape` - 58 edges
4. `ellipse()` - 53 edges
5. `rect()` - 46 edges
6. `Mesh` - 39 edges
7. `CLAUDE.md project rules` - 38 edges
8. `dome_light()` - 36 edges
9. `Layer` - 32 edges
10. `line()` - 31 edges

## Surprising Connections (you probably didn't know these)
- `CLAUDE.md project rules` --references--> `paint()`  [EXTRACTED]
  CLAUDE.md → engine/px.py
- `CLAUDE.md project rules` --references--> `probe()`  [EXTRACTED]
  CLAUDE.md → engine/video.py
- `frames()` --indirect_call--> `f()`  [INFERRED]
  engine/web3d.py → scenes/italy/people.py
- `CLAUDE.md project rules` --references--> `stabilized()`  [EXTRACTED]
  CLAUDE.md → engine/web3d.py
- `Reference video structure (9.4 s postcards, loop)` --semantically_similar_to--> `Seamless loop (scene 7 tau_end=0)`  [INFERRED] [semantically similar]
  videos/italy_feels_like_storyboard.md → CLAUDE.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **2D render pipeline (render.py, scene, overlay, audio, video)** — render, engine_scene, engine_gfx_overlay, engine_audio_synth, engine_video [EXTRACTED 1.00]
- **3D world pipeline (index/main.js, runner, web3d)** — world_index, world_main, engine3d_runner, engine_web3d, world_lib_pixel [INFERRED 0.85]
- **Stable pixels mechanism** — claude_pixel_stabili, engine_stabilize, engine_scene, tests_test_jitter [EXTRACTED 1.00]

## Communities (35 total, 7 thin omitted)

### Community 0 - "Primitive pixel art e cucina"
Cohesion: 0.05
Nodes (96): block_noise(), Canvas, _combine(), cyl_light(), _darker(), dome_light(), dots(), edge_light() (+88 more)

### Community 1 - "Audio chiptune e mix"
Cohesion: 0.05
Nodes (48): mix_safe(), aac_peak(), add(), band_limit(), click_track(), env(), levels(), lowpass() (+40 more)

### Community 2 - "Mondo 3D three.js"
Cohesion: 0.09
Nodes (48): 3D places (colosseo, milano, trecime), MONDO 3D LOW POLY (how italy must feel like), prompt_claude_code_mondo_3d_lowpoly.md, 3D native 360x640 upscaled 3x nearest, 3D world phases 1-3 status, world/index.html (8BIT ITALY world page), canvas#c (pixelated), applyCamera() (+40 more)

### Community 3 - "Persone 3D (corpi)"
Cohesion: 0.19
Nodes (14): limb(), rot_x(), rot_y(), add_head(), add_rider(), add_scooter(), add_walker(), Head (+6 more)

### Community 4 - "Scene pizza (comuni)"
Cohesion: 0.14
Nodes (17): build_scene(), flour_air(), smoothstep(), sparkles(), build(), with_state(), draw(), build() (+9 more)

### Community 5 - "Render e foglio contatto"
Cohesion: 0.11
Nodes (10): contact_sheet(), upscale(), build_timeline(), _frange(), load_video(), loop_report(), main(), render() (+2 more)

### Community 6 - "Storyboard Italy feels like"
Cohesion: 0.08
Nodes (24): How Italy must feel like storyboard, 104 BPM beat grid (20 beats, 11.5 s, 22 shots), A1 Scooter in Trastevere, sunset, A2 Scooter at Colosseo, dawn, A3 Napoli Quartieri, sunset, A4 Piazza Navona, blue hour, A5 Navigli aperitivo, sunset, A6 Campo de' Fiori market, dawn (+16 more)

### Community 7 - "Camera a mosse"
Cohesion: 0.13
Nodes (6): Camera, Move, hblur(), LayeredScene, scene(), build()

### Community 8 - "Componenti grafici HUD"
Cohesion: 0.10
Nodes (12): badge(), banner(), burst(), dashed_ellipse(), effect_word(), _ellipse_outline(), lcd_counter(), _px() (+4 more)

### Community 9 - "Camera cinematografica 3D"
Cohesion: 0.14
Nodes (10): _catmull(), ease(), Key, Shot, build(), dome(), Positano, slope_y() (+2 more)

### Community 10 - "Pixel stabili e stabilizzatore"
Cohesion: 0.15
Nodes (6): Depth z (10 = mid plane, parallax), Deflicker, stabilized(), flicker_count(), naive_frames(), run()

### Community 11 - "Disegno testo e maschere"
Cohesion: 0.12
Nodes (12): blit(), _clip(), dilate(), line(), line_width(), rich_line(), ring_mask(), rrect_mask() (+4 more)

### Community 12 - "Mesh 3D"
Cohesion: 0.14
Nodes (14): Mesh, T(), f(), cypress(), flower_box(), _flower_box_local(), gem(), grid_mesh() (+6 more)

### Community 13 - "Trastevere 3D e luci"
Cohesion: 0.20
Nodes (13): Lights, rot_z(), add_flag(), add_pigeons(), build(), build_street(), flower_box(), gem() (+5 more)

### Community 14 - "Controlli e checklist"
Cohesion: 0.18
Nodes (8): check(), probe(), README: ITALIA 8-BIT VIDEO FACTORY, Project phases 1-7 (2D) status, Output files (mp4, _contact.png, _frame0.png), audio_levels(), frames_at(), run()

### Community 15 - "Scena 3D scooter"
Cohesion: 0.16
Nodes (6): Scene3D, build(), haze(), ProtoScooter, sky_backdrop(), Postcard

### Community 16 - "Scena pizza hook"
Cohesion: 0.16
Nodes (9): build(), draw_counter_back(), draw_counter_front(), draw_flour_air(), draw_front(), draw_sparkles(), draw_steam(), layers() (+1 more)

### Community 17 - "Camera3D proiezione"
Cohesion: 0.20
Nodes (7): Camera3D, norm(), _raster(), _blob(), draw_face(), _put(), sun_glitter()

### Community 18 - "Luoghi 2D Italia"
Cohesion: 0.20
Nodes (10): Layer, build(), draw_far(), birds(), rect_shape(), sea(), sky(), build() (+2 more)

### Community 19 - "Regole progetto e brand"
Cohesion: 0.15
Nodes (10): CLAUDE.md project rules, 8BIT ITALY brand (@8bititaly), Export H.264 yuv420p + AAC + faststart, Graphics overlay layer (HUD, banner, firma, sottotitoli), HUD (speed label, segment bar, LCD counter), Pizza Margherita video (7 scenes, 40 s), Native 270x480 upscaled 4x nearest to 1080x1920, 30 fps, Whip-pan scene transitions (-320/+320) (+2 more)

### Community 20 - "Overlay grafico e cue"
Cohesion: 0.20
Nodes (3): Cue, Overlay, Subtitles and events in beats (1 beat = half second)

### Community 22 - "Runner Chromium"
Cohesion: 0.17
Nodes (6): { chromium }, fs, http, path, ROOT, TYPES

### Community 23 - "Font bitmap"
Cohesion: 0.25
Nodes (5): glyphs(), measure(), _parse(), render_mask(), _serifize()

### Community 26 - "Test card"
Cohesion: 0.32
Nodes (3): build(), _hex(), TestCard

### Community 27 - "Palette 64 colori"
Cohesion: 0.33
Nodes (3): Fixed 64-colour palette, build(), export()

### Community 28 - "Trastevere 2D"
Cohesion: 0.43
Nodes (4): build(), draw_laundry(), draw_life(), draw_scooter()

### Community 29 - "Positano 2D"
Cohesion: 0.53
Nodes (4): build(), draw_boat(), draw_far(), draw_sea()

### Community 30 - "Venezia 2D"
Cohesion: 0.53
Nodes (4): build(), draw_canal(), draw_gondola(), draw_mist()

## Ambiguous Edges - Review These
- `colosseo.js` → `A2 Scooter at Colosseo, dawn`  [AMBIGUOUS]
  videos/italy_feels_like_storyboard.md · relation: conceptually_related_to
- `milano.js` → `A5 Navigli aperitivo, sunset`  [AMBIGUOUS]
  videos/italy_feels_like_storyboard.md · relation: conceptually_related_to
- `trecime.js` → `C2 Dolomites enrosadira, sunset`  [AMBIGUOUS]
  videos/italy_feels_like_storyboard.md · relation: conceptually_related_to

## Knowledge Gaps
- **25 isolated node(s):** `8BIT ITALY brand (@8bititaly)`, `Native 270x480 upscaled 4x nearest to 1080x1920, 30 fps`, `Export H.264 yuv420p + AAC + faststart`, `Depth z (10 = mid plane, parallax)`, `Whip-pan scene transitions (-320/+320)` (+20 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 262 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CLAUDE.md project rules` connect `Regole progetto e brand` to `Primitive pixel art e cucina`, `Audio chiptune e mix`, `Mondo 3D three.js`, `Render e foglio contatto`, `Storyboard Italy feels like`, `Componenti grafici HUD`, `Pixel stabili e stabilizzatore`, `Disegno testo e maschere`, `Controlli e checklist`, `Scena pizza hook`, `Overlay grafico e cue`, `Ponte Python-three.js`, `Font bitmap`, `Camera a livelli`?**
  _High betweenness centrality (0.175) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Canvas` (e.g. with `Layer` and `LayeredScene`) actually correct?**
  _`Canvas` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `8BIT ITALY brand (@8bititaly)`, `Native 270x480 upscaled 4x nearest to 1080x1920, 30 fps`, `Export H.264 yuv420p + AAC + faststart` to the rest of the system?**
  _25 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Primitive pixel art e cucina` be split into smaller, more focused modules?**
  _Cohesion score 0.050202005087535535 - nodes in this community are weakly interconnected._
- **Why does `MONDO 3D LOW POLY (how italy must feel like)` connect `Mondo 3D three.js` to `Palette 64 colori`, `Regole progetto e brand`, `Storyboard Italy feels like`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `colosseo.js` and `A2 Scooter at Colosseo, dawn`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `milano.js` and `A5 Navigli aperitivo, sunset`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
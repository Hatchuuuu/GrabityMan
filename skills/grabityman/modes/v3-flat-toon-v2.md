# Mode V3.2 — `flat_toon_v2` Cinematic Sunlit Cartoon Edition (`9:16` & `16:9`)

> Original `flat_toon` ([v3-flat-hybrid.md](v3-flat-hybrid.md)) remains 100% intact. Use `flat_toon_v2` whenever the user asks for `flat_toon v2`, cinematic sunlit cartoon framing, dynamic post-production transitions, popping motion graphics, and layered punchy sound design!

- **Scaffold:** `python scripts/scaffold_project.py --mode flat_toon_v2 --format <9:16|16:9> --out <dir>`
- **Visual Identity (Golden-Hour Sunlit Stylized 3D Cartoon):**
  - Smooth outlined cartoon characters (clean dark contours, satin-matte head with warm key highlight + cool bounce shadow, medium-thickness dark stick arms & legs with rounded hands/shoes, tailored costumes).
  - Richly textured sunlit 3D environments: dappled leafy sunlight shadows across cobblestone/plank floors & stucco walls, wood-grain crates/props, glass windows, lush layered leafy trees, warm sky dome with glowing fluffy clouds, soft warm sun-flare glow & golden bokeh dust motes (`ACESFilmicToneMapping` + soft bloom).
- **1. Slightly Zoomed-Out Medium-Wide Base Framing:**
  - Default composition shows the **ENTIRE character including feet & shoes** centered and clearly recognizable (~45%–58% of frame height), revealing generous sunlit environment and headroom for dynamic camera movement (`fov: 40–44`, zero fisheye, avoid excessive base close-ups or awkward cropping).
- **2. Dynamic Cinematic Camera Movements (Zero Static Shots!):**
  - Vary deliberately per beat: smooth cinematic push-ins/pull-backs, quick emphasis punch-in zooms, directional whip pans, horizontal/vertical sweeps, tracking shots, camera tilts/rolls, parallax depth moves, speed ramps, dramatic reveals, subtle handheld drift (`easeInOutCubic` / `easeOutExpo`).
- **3. Varied Creative Transitions (`cinematic_fx_v2.js` — NEVER repeat back-to-back!):**
  - Rotate across `whip_left`, `whip_right`, `whip_up`, `zoom_blur`, `light_sweep` (golden light-leak sweep), `graphic_wipe` (angled comic wipe), `glitch` (brief RGB split on absurd twists), and `impact_flash` — all synced to audio beats!
- **4. Popping Motion Graphics & VFX (`cinematic_fx_v2.js` — Smooth Spring Overshoot Entrances & Exits!):**
  - `drawSunAtmosphere(t, cfg)` (golden-hour lens flare + floating sunlit bokeh/dust particles),
  - `drawLocationTag(...)` (animated editorial location/date lower-third or top tag),
  - `drawAnimatedMapCard(...)` (vintage animated map with dashed route + pulsing pin),
  - `drawCalloutArrow(...)` (curved hand-drawn arrow + spinning highlight ring + spring-popped pill),
  - `drawComicBurst(...)` (jagged comic impact burst badge),
  - `drawStatCounter(...)` (animated counting infographic card).
  - **Every graphic must serve the story** (zero clutter, zero mode badges/watermarks!).
- **5. Unified Viral Captions (`captions_hud.js`):**
  - `captionStyle: "viral_clean"` — bold white + thick black outline, zero box (**1 word only** on `9:16` Shorts, **1–2 words** on `16:9` Long-Form).
- **6. Punchy 12-Category Layered Sound Design:**
  - Balance all effects cleanly underneath clear narration/dialogue (`-16.8 LUFS` master, sidechain-ducked BGM + subtle environmental ambience bed):
    - **Whooshes/swooshes** (zooms & whip pans), **bass impacts** (dramatic drops), **punch/hits** (graphic pops), **pop/clicks** (text/icon/callout entrances), **risers** (anticipation builds), **cinematic booms** (scene reveals), **swishes** (arrows/wipes), **glitch zaps** (digital/absurd twists), **cartoon boings** (funny character beats), **reverse swells** (transition build-ups), **sparkle chimes** (glowing elements/map pins), and **subtle ambient bed** (outdoor breeze/birdsong or room tone).

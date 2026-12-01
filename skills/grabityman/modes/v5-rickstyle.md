# Mode V5 — `rickstyle` (Blender 4.5 EEVEE Next Realistic-Cartoon PBR + Chibi V2 Glow + 2-Bone IK Stick-Character Explainer)

Use whenever the user asks for **`V5`**, **`rickstyle`**, or viral Blender 3D stick-character explainers (realistic-yet-cartooning PBR rooms with Chibi V2 surrounding glow, bright offices, moody warm-orange vs. royal-blue split-lit close-ups, mortar-bumped sage cinderblock rooms w/ golden diagonal sunbeams & reflective tiles, big snow-white chubby heads, 3D sculpted hair, parallel-sided Tic-Tac pill torsos, and anatomically accurate 2-bone IK curved rubber-hose noodle limbs).

> **Requirement:** Local **Blender 4.5+ LTS** (`verify_env.py --json` reports `blender_ready: true`) + GrabityMan Python audio runtime (`audio_pipeline.py`) + FFmpeg. (Uses real Blender `BLENDER_EEVEE_NEXT` raytracing + native Grease Pencil v3 Line Art — NOT HyperFrames/Three.js.)

---

## 1. Exact Production Blueprint (How Every V5 `rickstyle` Video Is Made)

1. **Write Script (`script.json`) & Generate Audio Master First:**
   - Fast witty American explainer narrator (`Qwen3-TTS` `Ryan` or energetic custom instruct), bouncy quirky BGM, and dense synced foley SFX (whooshes, clicks, pops, thuds, footsteps, chimes).
   - Run `python <grabityman>/scripts/audio_pipeline.py --script script.json --out-dir <proj>/audio` -> outputs `audio/audio_master.wav` (`-16.8 LUFS`) + word-aligned `audio/audio_timeline.json`. Audition opening WAV via `read_file`.
2. **Scaffold V5 Project (`<0.5s`):**
   ```bash
   python <grabityman>/scripts/scaffold_project.py --mode v5 --format <9:16|16:9> --out <proj>
   ```
   Copies `rickstyle_kit.py`, `rickstyle_textures.py`, and `scene_rickstyle.py` ready to customize.
3. **Generate Textures (`textures/`):**
   - Call `generate_rickstyle_pack(proj / "textures")` for all 2× supersampled character faces (`boss_grin`, `shades_chill`, `happy_chill`, `worried_sweat`, `shocked_wide`, `half_lid_smug`, `half_lid_annoyed`, `blink`), cylindrical pill-capsule outfits (`boss_suit`, `employee_blue`, `chill_teal`, `crew_yellow`, `crew_red`, `crew_purple`, `lab_coat`), hair strand maps, and realistic-cartoon architectural textures (`wood_oak.png`, `green_brick.png`, `office_carpet.png`, `floor_tile_gray.png`, `ceiling_grid.png`, `sunbeam_soft.png`).
   - Paint story-specific 2× supersampled props/signs/screens (using `Image.Resampling.LANCZOS`, NEVER raw Unicode glyphs missing from `arialbd.ttf`!) into `textures/`.
4. **Build Multi-Set Blender 4.5 Scene (`scene_rickstyle.py`):**
   - Call `enable_eevee_cinema(scene, samples=28)` + `setup_rickstyle_compositor(scene, glow_threshold=1.18, glow_strength=0.65, glow_size=0.82)` + `setup_rickstyle_lineart(radius=0.0056, boil=True)`.
   - Space each room/set `18m` apart along `+X` (`x = 0, 18, 36, ...`) so sets never bleed into each other.
   - **Dynamic World Ambient Keyframing (`CONSTANT` cuts):** Balanced airy sky (`strength ~ 0.36`) for daylight offices; **dark navy (`strength ~ 0.04`) + enclosed studio box** for moody orange-vs-blue split-lit close-ups; warm daylight (`0.22`) for sunbeam rooms.
   - **6+ Snappy Cuts (~2s/cut on Shorts, zero static 4-second holds):** Use `setup_camera_rig` + `snap_camera_cuts` (`CONSTANT` on cut-boundary end frames).
   - **Real Living Acting (Every Cut!):**
     - Pass clean 3D hand/foot targets `(x, y, z)` into `RickstyleCharacter.kf_pose(...)` so the built-in **2-Bone Analytical IK (`solve_ik_mid`)** keeps limb lengths strictly constant, knees ALWAYS bent forward, and elbows ALWAYS bent backward/downward/outward!
     - Use `walk_to()` & `run_to()` for 100% zero-skating walks & aerial-flight runs (align travel paths so characters walk **3/4 toward camera** whenever possible so faces & forward knees read clearly!).
     - Swap faces live on story beats + natural 3-frame blinks via `char.kf_expr(frame, "worried" | "shocked" | "blink")`.
     - Lock handheld readable screens/remotes upright toward camera with `char.attach_prop(..., track_cam=cam)`!
5. **Mandatory Fast Lookdev + Motion-Strip Gate (~15s) — Inspect BEFORE Full Render!**
   ```bash
   python <grabityman>/scripts/render_rickstyle.py --dir <proj> --action lookdev --frames <cut_midpoints_and_walk_frames>
   ```
   Open `.gm_logs/lookdev_sheet.jpg` (and individual cut PNGs) via `read_file`. Verify: (a) knees bend forward & feet touch the floor during walks/runs, (b) hands physically touch props/armrests/mugs cleanly with zero behind-the-ear reaching or stretched rubber tentacles, (c) V2 glow blooms practical fixtures/windows/beacons WITHOUT washing out snow-white faces!
6. **Full Blender 4.5 Render + Burned-In `viral_clean` Captions + QA Gate (1 Command):**
   ```bash
   python <grabityman>/scripts/render_rickstyle.py --dir <proj> --action render --format <9:16|16:9> --out <proj>/output/final_video.mp4
   ```
   - Auto-generates crisp **`viral_clean`** `.ass` captions (1 word/beat on `9:16` Shorts, 1–2 words on `16:9` Long-Form — bold white Arial Black + thick black outline, zero box).
   - Renders `BLENDER_EEVEE_NEXT` (`28` TAA samples + raytracing + GTAO, ~1.2s/frame on RTX GPU), encodes H.264 CRF 17 + `audio_master.wav`, and runs `qa_gate.py`.
   - Inspect the final decoded 4×4 `qa_sheet` via `read_file` before delivering!

---

## 2. Non-Negotiable 100% Rickstyle Character & 2-Bone Analytical IK Motion Laws
1. **Proportions & Head (`RickstyleCharacter`):** Compact cute big-headed ratio (~1.58m tall): **true round chubby snow-white marshmallow head** (`rx=0.282, ry=0.268, rz=0.270`) nestled directly onto the collar (`head_piv.y = -0.016`, `0.024` charcoal chin outline), sleek parallel-sided Tic-Tac pill-capsule torso (`rx=0.194, cyl_h=0.25`, `0.022` outline), and springy `0.56m` curved noodle legs (`LEG_LEN = 0.64`, `ARM_LEN = 0.49`).
2. **Separated `pelvis` → `torso_piv` Rig Architecture (ZERO Leg Distortion / Detaching!):**
   - `self.pelvis` owns vertical hip bounce (`hips_loc`) AND `l_leg`/`r_leg` — it NEVER tilts or squashes! Legs stay 100% anchored flat to the floor even during a `20°` sprint lean or deep torso squash!
   - `self.torso_piv` (child of `self.pelvis`) owns forward lean, hip sway, `vol_squash`, pill capsule, `l_arm`/`r_arm`, and `head_piv`!
   - When seated (`BossChill`), remember `l_leg`/`r_leg` live in level `pelvis` space (`z_pelvis = z_world - pelvis.z`): floor feet at `z_pelvis ≈ -0.47`, desk-top feet at `z_pelvis ≈ +0.22..+0.24`!
3. **Analytical 2-Bone Curved IK (`solve_ik_mid`) — 100% Appropriate Hands, Arms & Knees:**
   - NEVER hand-guess stretched `(mid, tip)` coordinates that turn arms into creepy long rubber tentacles! Pass clean 3D target tuples `(x, y, z)` to `kf_pose(l_arm=..., r_arm=..., l_leg=..., r_leg=...)` so `solve_ik_mid` automatically clamps anatomical reach (`ARM_LEN=0.49`, `LEG_LEN=0.64`) and bends knees strictly **FORWARD (`-Y`)** and elbows strictly **BACKWARD (`+Y`), DOWNWARD (`-Z`), and OUTWARD (`±X`)**!
   - **NEVER reach awkwardly behind the ear/back** to touch a wall prop behind the character! Walk the character right up beside the wall prop and turn their body into a **clear 3/4 side profile facing the prop** so their front arm reaches FORWARD cleanly to touch the actual 3D dial/button while their head turns over their shoulder (`head_rot.z`) to glance at other characters or the camera!
   - **Real Object Interaction Laws:**
     - **Drinking / Coffee Mug:** Parent mug handle to `tip_piv` via `attach_prop(...)`, keep elbow dropped naturally downward (`r_elbow_bias=(0.55, 0.55, -1.0)`), AND **animate `mug.rotation_euler`** tilting cleanly toward the mouth during the sip beat (NEVER shove a vertical mug straight into the chin!).
     - **Seated Armrest & Handheld Remotes:** Give rolling chairs clean desk clearance (`~0.10m` extra gap so shins never clip desk edges), rest the idle hand **solidly ON TOP of the chair armrest** (NEVER hovering midair beside the stomach!), hold handheld remotes at comfortable bent-elbow chest height (`y ≈ -0.40`, `dist <= 0.44m`), and lift the idle hand cleanly in a bent-elbow arc to tap buttons before returning to the armrest!
4. **Sleek Flush 3D Sculpted Hair & Round-Cap Marker Faces (`rickstyle_textures.py`):**
   - Hair caps (`boss_executive`, `emp_bangs`, `fluffy_tufts`) fit flush onto the head ellipsoid (`inner_ring=0.972`) with soft Gaussian-blurred highlight sheen (NEVER sharp zebra stripes!).
   - ALWAYS draw curved eyes, brows, and smiles using `_smooth_arc` (polyline + circular endcaps — NEVER raw square-chopped `PIL.arc`). Clean snow-white faces (no clown blush dots on `boss_grin`!).
5. **Blender 4.5 Shader & Line Art Pitfalls (MANDATORY!):**
   - **`ShaderNodeMix` (`data_type='RGBA'`):** ALWAYS link exact socket indices **`inputs[0]` (Fac), `inputs[6]` (A), `inputs[7]` (B), `outputs[2]` (Result)**!
   - **ZERO `ShaderNodeAmbientOcclusion` on Inverted-Hull (`Solidify`) Characters:** AO rays hit the 2cm Solidify shell and create grey cow-spots on faces! Use `ao_strength = 0.0` on characters, `0.16–0.22` on realistic-cartoon surroundings only.
   - **Apply Scale BEFORE `Solidify` (`add_bold_hull(..., apply_scale=True)`):** Guarantees thick uniform charcoal outlines (`0.022–0.024`).
   - **`lineart.usage = "OCCLUSION_ONLY"` (NEVER `"EXCLUDE"`) on Characters & Limbs:** Prevents background wall/desk lines from X-raying through characters! Only transparent sunbeams, wall paint stripes, emissive LEDs, and glowing sparkles use `"EXCLUDE"`.
   - **Smooth Alpha in EEVEE Next:** Always set `mat.surface_render_method = "BLENDED"`.
   - **Blender 4.5 `CompositorNodeGlare`:** Set `glare.inputs["Threshold"]`, `glare.inputs["Strength"]`, `glare.inputs["Size"]`.
   - **NEVER import `PIL` inside Blender scene scripts:** Generate all textures via `rickstyle_textures.py` (venv Python) BEFORE launching Blender!
6. **ZERO Character Pass-Through & 100% Voice-Caption-Action Sync (MANDATORY CODE GATES!):**
   - **Anti-Collision Guard:** Give passing characters dedicated `>= 0.90m` lanes (NEVER park idle characters inside a walk/run path!) and ALWAYS call **`validate_no_character_collisions(all_chars, scene)`** before saving/rendering — hard-fails on ANY frame where two characters overlap!
   - **Exact Cue-Sheet Sync:** Load **`cues = load_cue_sheet(PROJ_DIR, fps=30)`** inside `scene_rickstyle.py` and drive character reactions, face swaps, impacts, and cuts from `cues.line_start(...)` / `cues.word_frame(...)` so character actions, voiceover, and zero-overlap `viral_clean` captions stay 100% locked with 0-frame drift!
   - **Zero Wall-Running & Zero Confusing Location Teleports:** Always use **`build_animated_door(..., open_frame=...)`** for exits (NEVER run into solid wood/closed walls!), and ALWAYS bridge location/time jumps with pro transitions (`add_whip_pan_scene_bridge`, `add_swipe_card_wipe`, `add_iris_wipe_transition`, `add_zoom_through_transition`, `add_flash_impact_transition`, or `add_timecard_transition`)!

---

## 3. Mandatory 12 Principles of Animation in V5 `rickstyle`
1. **Squash & Stretch (`vol_squash(sz)`):** True volume-preserving `sx = sy = 1 / sqrt(sz)` on `torso_piv` (`0.91–1.06` range — bouncy without vertical over-stretching!).
2. **Anticipation (`anticipate=True`):** 3–5 frame opposite wind-up crouch/tug before every walk, run, reach, desk kick, door yank, or click!
3. **Staging:** Clear silhouette separation — grip handheld props on their outer side edge (`attach_prop(..., grip_offset=...)`) so eyes & expressions stay 100% readable.
4. **Pose-to-Pose + Breakdowns:** Always insert mid-arc breakdowns (high parabolic knee lift clearing desk edge by `18cm`, curved entrance arcs) so limbs never slice through furniture.
5. **Follow-Through & Overlapping Action (`head_lag=2`):** Offset `head_piv` **`+2` frames behind `torso_piv`** (`kf_pose(..., head_lag=2)`) + 15–18% damped spring overshoots on hinged doors/props!
6. **Slow In & Slow Out (`char.polish_curves()` + `polish_organic_fcurves([...])`):** Call on ALL characters, animated props & camera BEFORE `snap_camera_cuts(...)` for silky `AUTO_CLAMPED` Bezier easing.
7. **Arcs:** Parabolic swing-foot lift arcs (`lift_h * sin(pi * ph)`) & curved elbow arcs on every reach and button tap.
8. **Secondary Action (`char.add_blinks(...)` + living idle):** Continuous subtle breathing, mug swirl, relaxed idle arm sway, chair recoil tilt, loafer toe wiggles, and 3-frame blinks.
9. **Timing (30 fps):** Walk `step_frames=8–10` (4-phase Contact → Down → Passing → Up); Run `step_frames=6` with true aerial flight phase; snappy reactions `4–6f` hit + `4f` settle.
10. **Exaggeration:** Dynamic torso lean (`+0.07` walk, `+0.15` run), worried→shocked over-the-shoulder double-takes, and juicy spring settles.
11. **Solid Weight & Contact:** Exact half-stride floor lock in `walk_to()`/`run_to()` (zero floor skating!), loafers resting solidly on top of desk surfaces, idle hands solidly touching armrests!
12. **Appeal:** Asymmetric posing, cheeky head tilts, expressive round-capped marker faces, and tactile 3D lighting.

---

## 4. Realistic-Yet-Cartooning Surroundings + Chibi V2 Surrounding Glowing Effect
V5 Rickstyle Pro fuses **tactile realistic PBR architectural materials** with **crisp cartooning Grease Pencil outlines** and **lush Chibi V2 surrounding glow**:

1. **EEVEE Next Cinema Engine (`enable_eevee_cinema(scene, samples=28)`):**
   - Enables real `use_raytracing = True`, `use_gtao = True` (`gtao_distance = 0.55`), and `Standard` view transform (`exposure = -0.06`) so semi-gloss floors & oak desks catch real reflections of lights, glowing remotes, and chairs!
2. **Realistic-Cartoon PBR Materials (`make_realistic_cartoon_mat`):**
   - Real `Principled BSDF` + procedural or texture `ShaderNodeBump` + `Roughness` / `Metallic` / `Coat Weight` + cavity AO (`0.16–0.22`):
     - **Oak Desks:** `wood_oak.png`, `use_tex_bump=True, bump_strength=0.14, roughness=0.28, coat=0.35`.
     - **Cinderblock / Brick Walls:** `green_brick.png` on a **1:1 UV-mapped `add_textured_plane(...)`** (`uv_scale=(2.6, 1.4)`, `use_tex_bump=True, bump_strength=0.28, roughness=0.74`) — **NEVER stretch brick textures across scaled cubes!**
     - **Reflective Checkered Floor Tiles:** `floor_tile_gray.png` on `add_textured_plane(...)` (`uv_scale=(4.0, 4.0)`, `roughness=0.20, coat=0.38, specular=0.65`) catching real EEVEE Next raytraced sheen!
     - **Woven Carpet & Plaster Walls:** `roughness=0.88, bump_strength=0.18, noise_scale=52` (carpet); `roughness=0.72, bump_strength=0.07–0.14` (plaster).
     - **Hardware & Chairs:** Brushed chrome (`metallic=0.72–0.82, roughness=0.22–0.28`), fabric seat cushion bump, beveled furniture edges (`bevel=0.012–0.018`), baseboards, keyboards/mice, and warm desk lamps!
   - **Fine Cartooning Edge Ink:** Use `setup_rickstyle_lineart(radius=0.0056, boil=True)` so crisp animated ink edges unite the realistic PBR world with the cartoon cast without crushing textures!
3. **Chibi V2 Surrounding Glowing Effect (`setup_rickstyle_compositor` + Practical Lights + `add_glow_motes`):**
   - **Exact Bloom Threshold Law:** `setup_rickstyle_compositor(scene, glow_threshold=1.18, glow_strength=0.65, glow_size=0.82)` — setting `Threshold = 1.18` sits strictly ABOVE snow-white Rickstyle heads (`~1.05`) and white walls (`~0.94`), so **character faces stay 100% razor-sharp** while EVERY glowing practical accent blooms with lush Chibi V2 cinema halos!
   - **Practical Glowing Accents (Include 2–4 Per Set!):**
     - Glowing LED ceiling panels (`emit=3.4`), warm banker/desk lamps (`emit=3.6` + local warm `POINT` light), glowing computer monitors (`emit=1.55`), glowing crimson warning beacons (`emit=3.6` + local red `POINT` light), glowing frosted windows (`emit=3.6`) + balanced translucent golden sunbeams (`emit=1.16`, placed BEHIND characters so silhouettes pop!), and glowing handheld screens (`emit=1.85` + tiny attached cyan `POINT` light!).
   - **Delicate Bokeh Sparkles (`add_glow_motes`):** Keep radius tiny (`r_min=0.004, r_max=0.009`), translucent (`alpha=0.45–0.52`, `emit=2.5–2.6`), and spawned **strictly around sunbeams, ceiling lights, or room corners — NEVER as big opaque polka dots in front of faces or close-up dials!**

---

## 5. Mandatory Viral Cinematography, Whip Pans, DOF Blur, Drone Sweeps & Filters
Read **[references/rickstyle-cinematography.md](../references/rickstyle-cinematography.md)** before directing ANY V5 scene! Non-negotiable retention rules built directly into `rickstyle_kit.py`:
1. **Cut Rhythm & Zero Static Frames:** Target **`26–30` visual beats/min** on `9:16` Shorts (`1.1s–1.5s` median hold; `3–4` rapid micro-beats in the first `3.5s` hook!) and **`16–22` beats/min** on `16:9` Long-Form. NEVER hold a dead-static tripod shot — always move (`add_drone_sweep`, `add_handheld_drift`, slow push-in/pull-out, or `add_rack_focus`).
2. **Never Repeat Two Same Angles Back-to-Back:** Alternate across the **7-Angle Shot Ladder**: ECU Prop Insert (`0.8–1.5s`) ↔ Top-Down God's-Eye (`8°–14°` Dutch roll) ↔ OTS / Doorway Peek ↔ Low-Angle Villain/Hero ↔ Micro-FPV Action Chase ↔ Sweeping Window/Skyscraper Drone Pull-Back (`add_drone_sweep`) ↔ POV / Screen-Hold.
3. **Reference-Matched Transitions (`rickstyle_kit.py`):**
   - **5–7f Motion-Blurred Whip Pan / Tilt:** `add_whip_pan(scene, cam, tgt, ...)` (spikes `motion_blur_shutter=0.72` ONLY during the whip, `11%` overshoot + 3f settle, resets shutter to `0.0` so dialogue ink stays crisp!).
   - **3D Window & Screen-Inside-Screen Portal Pull-Outs:** Start zoomed 100% edge-to-edge on a monitor/window and pull back via `add_drone_sweep` / `add_crash_zoom`!
   - **Continuous 3D Doorway Push-Through** between connected rooms + **1-Frame Lighting Mood Flip** (`kf_lighting_mood_flip`) on the big plot twist!
4. **Shallow DOF Rack Focus, Impact Shake & Comic FX:** Use `add_rack_focus(cam, f0, f1, pt_a, pt_b, fstop=1.6)` on foreground-prop-vs-character hooks (disable DOF cleanly on wide cuts!), `add_camera_shake(tgt, f_hit)` + `spawn_comic_impact_burst` + `spawn_dust_puff` on slams/impacts, and `kf_camera_roll` for Dutch angles (`±6°–14°`)!
5. **Compositor Filters & 4 Lighting Moods (`setup_rickstyle_compositor` + `kf_filter_mood`):** Keyframe `vignette` (`0.08` bright office → `0.14` sunbeam → `0.26` thriller twist), `glow_strength` (`0.60–0.74`), and `dispersion` (`0.002` normal, `0.015` 4-frame impact pop). Always run `polish_organic_fcurves` BEFORE `snap_camera_cuts` LAST so cuts never bleed roll, lens, or DOF!

# Mode V5 — `rickstyle` (Blender 4.5 EEVEE + Grease Pencil + NURBS Rubber-Hose 3D Stick-Character Explainer)

Use whenever the user asks for **`V5`**, **`rickstyle`**, or viral Blender 3D stick-character explainers (bright comic offices, moody warm-orange vs. royal-blue split-lit close-ups, sage cinderblock rooms w/ golden diagonal sunbeams, big snow-white chubby heads, 3D sculpted hair, parallel-sided Tic-Tac pill torsos, and curved rubber-hose noodle limbs).

> **Requirement:** Local **Blender 4.5+ LTS** (`verify_env.py --json` reports `blender_ready: true`) + GrabityMan Python audio runtime (`audio_pipeline.py`) + FFmpeg. (Uses real Blender `BLENDER_EEVEE_NEXT` + native Grease Pencil v3 Line Art — NOT HyperFrames/Three.js.)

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
   - Call `generate_rickstyle_pack(proj / "textures")` for all 2× supersampled character faces (`boss_grin`, `shades_chill`, `happy_chill`, `worried_sweat`, `shocked_wide`, `half_lid_smug`, `half_lid_annoyed`, `blink`), cylindrical pill-capsule outfits (`boss_suit`, `employee_blue`, `chill_teal`, `crew_yellow`, `crew_red`, `crew_purple`, `lab_coat`), hair strand maps, and base architectural textures.
   - Paint story-specific 2× supersampled props/signs/screens (using `Image.Resampling.LANCZOS`, NEVER raw Unicode glyphs missing from `arialbd.ttf`!) into `textures/`.
4. **Build Multi-Set Blender 4.5 Scene (`scene_rickstyle.py`):**
   - Space each room/set `18m` apart along `+X` (`x = 0, 18, 36, ...`) so sets never bleed into each other.
   - **Dynamic World Ambient Keyframing (`CONSTANT` cuts):** Bright airy sky (`strength ~ 0.44`) for daylight offices; **dark navy (`strength ~ 0.05`) + enclosed studio box** for moody orange-vs-blue split-lit close-ups; warm daylight (`0.30`) for sunbeam rooms.
   - **6+ Snappy Cuts (~2s/cut on Shorts, zero static 4-second holds):** Use `setup_camera_rig` + `snap_camera_cuts` (`CONSTANT` on cut-boundary end frames).
   - **Real Living Acting (Every Cut!):**
     - Animate `RickstyleCharacter.kf_pose(...)` with bouncy walk squash-stretch (`hips_scale`), head tilts, curved rubber-hose `l_arm`/`r_arm`/`l_leg`/`r_leg` arcs (`(mid_xyz, tip_xyz)`), and **mid-arc lift keyframes** whenever feet swing onto desks/chairs (zero clipping!).
     - Swap faces live on story beats + natural 4-frame blinks via `char.kf_expr(frame, "worried" | "shocked" | "blink")`.
     - Lock handheld readable screens/remotes upright toward camera with a `TRACK_TO` (`TRACK_NEGATIVE_Y`, `UP_Z`) constraint on the prop root!
5. **Mandatory Fast Lookdev Gate (~10s) — Inspect BEFORE Full Render!**
   ```bash
   python <grabityman>/scripts/render_rickstyle.py --dir <proj> --action lookdev --frames <cut_midpoints>
   ```
   Open `.gm_logs/lookdev_sheet.jpg` (and individual cut PNGs) via `read_file`. Fix any framing, prop clipping, or expression timing in 10 seconds before full rendering!
6. **Full Blender 4.5 Render + Burned-In `viral_clean` Captions + QA Gate (1 Command):**
   ```bash
   python <grabityman>/scripts/render_rickstyle.py --dir <proj> --action render --format <9:16|16:9> --out <proj>/output/final_video.mp4
   ```
   - Auto-generates crisp **`viral_clean`** `.ass` captions (1 word/beat on `9:16` Shorts, 1–2 words on `16:9` Long-Form — bold white Arial Black + thick black outline, zero box).
   - Renders `BLENDER_EEVEE_NEXT` (`24` TAA samples, ~0.7–0.85s/frame on RTX GPU), encodes H.264 CRF 17 + `audio_master.wav`, and runs `qa_gate.py`.
   - Inspect the final decoded 4×4 `qa_sheet` via `read_file` before delivering!

---

## 2. Non-Negotiable Rickstyle Character & Blender 4.5 Technical Laws
1. **Proportions (`RickstyleCharacter`):** Compact cute big-headed ratio (~1.58m tall): oversized snow-white oblate head (`0.59m × 0.52m`) nestled directly onto collar (`head_piv.y = -0.018` so bold chin outline runs continuously over the collar — zero skinny neck gap!), true parallel-sided Tic-Tac pill-capsule torso (`build_pill_capsule_obj`), and springy `0.56m` curved noodle legs (never tall stiff stilts!).
2. **3D Sculpted Hair (`build_3d_sculpted_hair`):** Fitted directly to the head ellipsoid with tucked inner rim (never floating!), flared 3D silhouette break, painted strand streaks, and bold black hairline edge (`v=0` border).
3. **Curved Rubber-Hose Limbs (`CurvedNoodleLimb`):** ALWAYS 3-point quadratic `NURBS` curves (`order_u = 3`, `use_endpoint_u = True`, `bevel_depth = 0.023–0.025`, `use_fill_caps = True`) — NEVER stiff straight 2-cylinder V-elbows! Use `foot_style="stick"` when walking and `foot_style="loafers"` (brown outlined leather shoes) for feet-up close-ups.
4. **Blender 4.5 Shader & Line Art Pitfalls (MANDATORY!):**
   - **`ShaderNodeMix` (`data_type='RGBA'`):** ALWAYS link exact socket indices **`inputs[0]` (Fac), `inputs[6]` (A), `inputs[7]` (B), `outputs[2]` (Result)** — `inputs["A"]` hits the float socket and corrupts colors!
   - **ZERO `ShaderNodeAmbientOcclusion` on Inverted-Hull (`Solidify`) Characters:** AO rays hit the 2cm Solidify shell and create grey cow-spots on faces! Use `ao_strength = 0.0` on characters, `0.12–0.16` on architecture only.
   - **Apply Scale BEFORE `Solidify` (`add_bold_hull(..., apply_scale=True)`):** Guarantees thick uniform charcoal outlines (`0.022–0.024`) on spheres & capsules.
   - **`lineart.usage = "OCCLUSION_ONLY"` (NEVER `"EXCLUDE"`) on Characters & Limbs:** Prevents background Grease Pencil wall/desk lines from bleeding X-ray style through characters! Only transparent light shafts (`sunbeam_soft.png`) and wall paint stripes use `"EXCLUDE"`.
   - **Smooth Alpha in EEVEE Next:** Always set `mat.surface_render_method = "BLENDED"` for sunbeams & RGBA circular decals.
   - **Blender 4.5 `CompositorNodeGlare`:** Set `glare.inputs["Threshold"]`, `glare.inputs["Strength"]`, `glare.inputs["Size"]` (socket inputs, NOT legacy attributes!).

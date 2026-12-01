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

## 2. Non-Negotiable 100% Rickstyle Character & Blender 4.5 Technical Laws
1. **Proportions & Head (`RickstyleCharacter`):** Compact cute big-headed ratio (~1.58m tall): **true round chubby snow-white marshmallow head** (`rx=0.282, ry=0.268, rz=0.270` — near-circular, NOT squashed flat!) nestled directly onto the collar (`head_piv.y = -0.016` so the bold `0.024` charcoal chin outline runs continuously over the collar — zero skinny neck gap!), sleek parallel-sided Tic-Tac pill-capsule torso (`rx=0.194, cyl_h=0.25`, `0.022` outline), and springy `0.56m` curved noodle legs (never tall stiff stilts!).
2. **Sleek Flush 3D Sculpted Hair (`build_3d_sculpted_hair`):** Fitted flush onto the head ellipsoid with a tucked inner rim (`0.972`, never floating!), bold black bangs hairline edge (`v=0` border), and **soft Gaussian-blurred brushed highlight sheen — NEVER sharp zebra stripes!**
   - `boss_executive`: hugs the round dome smoothly (`1.024`) with crisp dark side-part V-notch + vertical part line extending up to crown.
   - `emp_bangs`: sleek rich dark bangs (`1.030`) with subtle temple lock taper (no puffy beehive!).
   - `fluffy_tufts`: scalloped wavy bangs breaking the silhouette (`1.082`).
3. **100% Round-Cap Marker Faces (`rickstyle_textures.py`):**
   - ALWAYS draw curved eyes, brows, and smiles using `_smooth_arc` (polyline + circular endcaps — **NEVER raw `PIL.arc`**, which leaves flat square-chopped tips!).
   - **Clean snow-white faces:** NO heavy pink clown-blush circles on `boss_grin` or standard faces (use only delicate blurred warm tint on sunbathing/chill presets!).
   - **Signature expressions:** `boss_grin_teeth` (close-set round-capped `^ ^` arches + compact `4×2` clenched teeth box), `worried_sweat` (close-set touching oval eyes + pinpoint pupils + simple cute `⌒` frown + small hairline cyan sweat drop), `half_lid_smug`/`half_lid_annoyed` (flat-top half-circle eyes + thick caterpillar brows), `shades_chill`, `shocked_wide`, and `blink`.
4. **Tactile 3D Soft-Gradient Shading (`make_rickstyle_mat` / `make_multi_face_mat`):**
   - Blend **`62%–76%` real `Principled BSDF -> ShaderToRGB` lighting** (`roughness=0.42–0.56`, `specular=0.28–0.44`) with a soft bright ramp so white heads have a genuine 3D marshmallow sphere gradient and pill torsos show a vertical specular highlight + soft chin cast shadow (never flat washed-out 2D fills!).
   - Keep suit lapel creases & shirt collars **sleek and delicate** (`width=9–12` at 2× resolution), tucked cleanly to `y=0` under the chin.
5. **Sleek Curved NURBS Rubber-Hose Limbs & Asymmetric Posing (`CurvedNoodleLimb`):**
   - ALWAYS 3-point quadratic `NURBS` curves (`order_u = 3`, `use_endpoint_u = True`, `use_fill_caps = True`) with **sleek delicate thickness (`0.018` arms / `0.020` legs, `0.036` mitten hands)** contrasting the bold `0.022–0.024` head/body outlines! NEVER stiff straight 2-cylinder V-elbows!
   - **Asymmetric Posing Rule:** NEVER mirror left and right arms into stiff teapot handles! Pair one tucked/relaxed arm with an active gesturing arm, tilted head (`±6°–10°`), and subtle torso lean + bounce squash-stretch.
   - Use `foot_style="stick"` while standing/walking and `foot_style="loafers"` (**smooth rounded oval brown leather loafers + rounded dark oval soles — zero square corners!**) for feet-up desk shots, always with a mid-arc knee-lift keyframe over the desk edge.
6. **Blender 4.5 Shader & Line Art Pitfalls (MANDATORY!):**
   - **`ShaderNodeMix` (`data_type='RGBA'`):** ALWAYS link exact socket indices **`inputs[0]` (Fac), `inputs[6]` (A), `inputs[7]` (B), `outputs[2]` (Result)** — `inputs["A"]` hits the float socket and corrupts colors!
   - **ZERO `ShaderNodeAmbientOcclusion` on Inverted-Hull (`Solidify`) Characters:** AO rays hit the 2cm Solidify shell and create grey cow-spots on faces! Use `ao_strength = 0.0` on characters, `0.12–0.16` on architecture only.
   - **Apply Scale BEFORE `Solidify` (`add_bold_hull(..., apply_scale=True)`):** Guarantees thick uniform charcoal outlines (`0.022–0.024`) on spheres & capsules.
   - **`lineart.usage = "OCCLUSION_ONLY"` (NEVER `"EXCLUDE"`) on Characters & Limbs:** Prevents background Grease Pencil wall/desk lines from bleeding X-ray style through characters! Only transparent light shafts (`sunbeam_soft.png`) and wall paint stripes use `"EXCLUDE"`.
   - **Smooth Alpha in EEVEE Next:** Always set `mat.surface_render_method = "BLENDED"` for sunbeams & RGBA circular decals.
   - **Blender 4.5 `CompositorNodeGlare`:** Set `glare.inputs["Threshold"]`, `glare.inputs["Strength"]`, `glare.inputs["Size"]` (socket inputs, NOT legacy attributes!).
   - **NEVER import `PIL` inside Blender scene scripts:** Blender's bundled Python has no Pillow — ALWAYS generate all textures via `rickstyle_textures.py` (or a separate venv Python script) BEFORE invoking Blender!

---

## 3. Mandatory 12 Principles of Animation in V5 `rickstyle` (Built Into `rickstyle_kit.py`!)

Every `V5 rickstyle` video MUST apply all 12 Disney/Pixar animation principles using the reusable methods built into `RickstyleCharacter`:

1. **Squash & Stretch (`vol_squash(sz)`):** ALWAYS use true volume-preserving squash & stretch `sx = sy = 1 / sqrt(sz)` on `hips_scale` (and subtle counter-squash on `head_scale`) on walk Down (`0.93`), run Down (`0.89`), jump/stretch (`1.06–1.10`), impacts (`0.90–0.92`), and reaction pops!
2. **Anticipation (`anticipate=True`):** Insert a **3–5 frame wind-up** moving opposite the action (crouch dip + slight backward lean + arm pull-back) before EVERY walk takeoff, run burst, reach/twist, desk foot-kick, door yank, or prop tap!
3. **Staging:** Guarantee clear silhouette separation — held props & tapping hands must NEVER obscure the eyes/face (grip props on their outer side edge via `attach_prop(..., grip_offset=...)` and curve arms under the chin or to open side space!).
4. **Pose-to-Pose + Breakdowns:** Block strong key story poses first, then ALWAYS add explicit **Breakdown frames** (mid-stride passing lift, high parabolic knee-lift clearing desk edges, curved entrance arc for hands) so F-curves never slice straight through furniture.
5. **Follow-Through & Overlapping Action (`head_lag=2`):** Offset `head_piv` rotation/bounce **`+2` frames behind `hips`** on every beat (`kf_pose(..., head_lag=2)`), and let props/hinged doors overshoot **12%–18%** past their target before a damped 4-frame settle!
6. **Slow In & Slow Out (`char.polish_curves()` & `polish_organic_fcurves([...])`):** ALWAYS call `polish_curves()` on every character (and `polish_organic_fcurves` on animated props/camera) BEFORE `snap_camera_cuts(...)` so all organic motion uses smooth `AUTO_CLAMPED` Bezier easing (NEVER robotic `LINEAR`!).
7. **Arcs:** Every walk/run swing foot travels on a **parabolic vertical lift arc** (`lift_h * sin(pi * ph)`), every hand reach enters along a **curved elbow arc**, and every head turn dips slightly mid-turn.
8. **Secondary Action (`char.add_blinks(...)` + living idle):** NO character may ever freeze like a statue while another character acts — keep subtle breathing (`±0.02m` hips Z + `vol_squash(0.97..1.03)`), mug swirls, loafer toe wiggles, and 3-frame natural eye blinks running continuously!
9. **Timing (30 fps Rickstyle Cadence):**
   - **Walk (`char.walk_to(...)`):** `step_frames=8–10` (16–20f full L+R cycle) with 4-phase Contact → Down → Passing → Up!
   - **Run (`char.run_to(...)`):** `step_frames=6` (12f full cycle) with **true aerial flight phase** where both feet clear the ground!
   - **Snappy Reaction / Prop Click:** `4–6f` hit + `3–4f` overshoot + `4–5f` settle!
10. **Exaggeration:** Bold cartoon **Line of Action** torso lean (`+0.09 rad` walk, `+0.22 rad` run, `±0.10–0.20 rad` shocked recoil), live expression double-takes (`annoyed` → `worried` → `shocked`), and snappy spring overshoots.
11. **Solid Weight & Contact (ZERO Skating / ZERO Floating Props!):**
    - **`walk_to()` & `run_to()`** mathematically lock each planted stance foot to the floor while the root drives forward (canceling root displacement in local travel space -> **ZERO foot sliding / ZERO moonwalking**; ALWAYS align movement with 3/4 forward facing!).
    - **`char.attach_prop(prop_root, hand="right"|"left", grip_offset=..., track_cam=cam)`:** Wrap the mitten hand directly onto the prop's handle or lower side edge (e.g., coffee mug handle or remote outer edge) — NEVER float props detached above a hand ball!
12. **Appeal:** Asymmetric posing (never mirrored teapot-handle arms!), cheeky head tilts (`±6°–10°`), expressive round-capped marker faces, and tactile 3D lighting.

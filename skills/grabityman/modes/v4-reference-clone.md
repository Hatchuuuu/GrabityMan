# Mode V4 - Full-Spectrum Reference Clone & Permanent Locked Style Vault (`REA v3.5`)

> **Copies ALL 8 Creator Domains (Editing, Camera Movements, Surroundings Glow, Floor Shine, Surroundings Blur/DOF, Graphics/UI & 3D Particles, Animation & Art Style, Colors/Lighting & 3D LUT, Character Movement & SFX) + Permanent Hard-Locked Self-Memory + Guarded Self-Improvement Without Style Drift!**

## Fast Path: Story/Script Using Already-Locked Style Memory (`style-vault`)
Whenever the user gives a story idea or script WITHOUT uploading a new reference (and did not explicitly request another mode like `V1`/`V2`/`V3`/`V5`):
1. Check `python scripts/video_rea.py style-vault --action status`.
2. If `has_locked_style: true`:
   - Import the saved locked style's 7 drop-in files directly from `style_vault/profiles/<active>/baseline/generated/`:
     - `rea_blender_look_lock.py` (Exposure, `AgX`/`Standard`, ColorBalance, Vignette, Glare, DOF Blur, Key Light, Outlines, `make_rea_anime_cel_mat`, `make_rea_pbr_mat`, `make_rea_glow_screen_mat`, `make_rea_floor_mat`, `spawn_rea_ambient_particles`)
     - `rea_motion_and_camera_dna.py`, `rea_grade.cube`, `rea_captions_style.ass`, `rea_sfx_and_audio_template.json`
   - Load the routed Blender art-direction skill (`locked_dna.art_skill_route`) AND apply `proven_micro_upgrades` from `evolution_log.json`!
   - **Guarded Self-Improvement:** Polish props, glowing screens, acting, particles, and timing naturally on your own WITHOUT ever changing the locked core style, outlines, color mood, or character DNA!
   - **Original-Anchor Anti-Drift Gate (MANDATORY):** Always run:
     ```bash
     python scripts/video_rea.py style-vault --action check-anchor --cand <our_lookdev_or_mp4> --out-dir <proj>/rea_verify --mode style --min-score 85
     ```
     (Tests against the **ORIGINAL FROZEN REFERENCE**, never Episode N-1!). After passing `>= 85/100`, save 1 concise polish win via `style-vault --action log-evolution --parity-dir <proj>/rea_verify --episode <ep> --win "<win>"`!
3. **Hard Lock Rule:** NEVER overwrite or replace a locked style unless the user uploads a new reference AND explicitly confirms saving it (`--replace-confirmed`). Old styles stay archived in `style_vault/profiles/`!

---

## Full 4-Phase REA v3.5 Workflow (When User Uploads a New Reference Video or Image!)

1. **Phase 1 - Full-Spectrum Multi-Shot Dissect + 7 Auto Drop-In Files (`dissect`):**
   ```bash
   python scripts/video_rea.py dissect --input <ref_video_or_image> --out-dir <proj>/rea_dna
   ```
   Measures all **13 Evidence Channels (`E01`-`E13`)**: Container, Shots/Cuts, 8-Color Palette & Lighting, Exact Distance-Transform Outlines, Captions, Audio DNA, Camera-Compensated Character Movement + `ref_motion_heatmap.jpg`, Per-Shot 2D FFT Camera Moves, Editing/Transitions, Multi-Band Relative-Flux SFX Families (mapped to GrabityMan's 27-SFX bank), Animation/Shading + Blender Art-Skill Router, Graphics/UI + **3D Particle/Sparkle Density**, and **Surroundings Glow + Floor Shine/Reflections + DOF Blur + Key-Light Direction**!

2. **Phase 2 - Inspect Visual Proof, Motion Heatmap, 10x10 Grid, Audio & Routed Art Skill:**
   - Open in parallel via `read_file`: `ref_contact_4x4.jpg`, `ref_zoom_crops.jpg`, `ref_proportion_grid.jpg`, `ref_motion_heatmap.jpg`, `ref_palette_swatch.jpg`, and `ref_audio_15s.wav`.
   - Load the routed Blender art-direction skill (`E11 -> recommended_blender_art_skill`) before authoring shaders/lighting/props.

3. **Phase 3 - Lock All 12 Carbon-Copy Hypotheses (`ledger`) & Import Drop-In Code:**
   - Run `python scripts/video_rea.py ledger --dir <proj>/rea_dna --action auto-lock-measured`, then visually lock `H04` (Character Proportions/Face) and `H12` (0-5s Hook & Beat Arc) citing real Evidence IDs. Follow [references/rea-12-pillar-checklist.md](../references/rea-12-pillar-checklist.md).
   - Import `rea_blender_look_lock.py` and `rea_motion_and_camera_dna.py`, match `rea_sfx_and_audio_template.json`, and apply `rea_grade.cube` when matching exact reference grading.

4. **Phase 4 - 100-Point Parity Loop, Hard Gate & Permanent Vault Lock (`compare` + `verify-gate` + `style-vault`):**
   ```bash
   python scripts/video_rea.py compare --ref <ref> --cand <our_lookdev_or_mp4> --out-dir <proj>/rea_verify --mode style
   python scripts/video_rea.py verify-gate --dir <proj>/rea_dna --parity-dir <proj>/rea_verify --min-score 85
   ```
   - Inspect `rea_verify/parity_side_by_side.jpg` via `read_file` and refine (max 3 rounds) until **100% PASS**.
   - **When the user likes the style and wants to lock it forever:**
     ```bash
     python scripts/video_rea.py style-vault --action save --from-dir <proj>/rea_dna --name <style_name>
     ```
     *(Pass `--replace-confirmed` ONLY if replacing an already-locked style after the user explicitly confirms!)*

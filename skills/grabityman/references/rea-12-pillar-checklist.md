# GrabityMan REA v3.5 - 12-Pillar Full-Spectrum Checklist & Locked Style Vault Rules

Every claim MUST cite an Evidence ID (`E01`-`E13` or a `crop` probe `E14+`) from `rea_dna/evidence_ledger.json`. **No Evidence ID = No Guess.**

| ID | Creator Domain / Pillar | Evidence Source | Auto-Emitted File & Exact Parameters to Copy 1:1 |
| :--- | :--- | :--- | :--- |
| **`H01`** | **Engine, Art Skill & Shading Style** | `E04_lineart_and_shading` + `E11_animation_style` | Load routed Blender Art-Direction Skill (`anime-style`, `realistic-style`, `comic-book-style`, `cartoon-style`, `stylized-style`, `noir-style`, `manga-style`). Lock `REA_COLOR_MGMT` (`Standard` vs `AgX`), `make_rea_anime_cel_mat(...)` vs `make_rea_pbr_mat(...)`, or Cycles OptiX for photoreal. |
| **`H02`** | **Line-Art Weight & Ink Color** | `E04_lineart_and_shading` | Exact `ink_color_hex` (`REA_INK_LINEAR_RGBA`) + Euclidean Distance-Transform `est_outline_thickness_px` -> exact `REA_LINEART_RADIUS` & `REA_HULL_THICKNESS` (or hide outlines cleanly when `REA_HAS_OUTLINES=False`). |
| **`H03`** | **8-Color Palette, Lighting, LUT & Glow** | `E03_color_and_lighting` + `ref_palette_swatch.jpg` | Call `apply_rea_look_lock(scene, comp_nodes, gp_lineart, cam, key_light)` for Exposure, `ColorBalance` lift/gamma/gain, Vignette, and Glare + apply `rea_grade.cube` in FFmpeg `-vf lut3d=rea_grade.cube` + build materials from `REA_PALETTE_LINEAR_RGBA`. |
| **`H04`** | **Character Proportions, Face & Rig** | `ref_zoom_crops.jpg` + `ref_proportion_grid.jpg` + `crop` probes | Measure exact head-to-body ratio on the 10x10 grid (`0.0..1.0`), eye shape & Y-height, eyebrow weight, mouth silhouette, torso/limb build, hand fingers, hair silhouette, and outfit folds. |
| **`H05`** | **Character Movement, Easing & Cadence** | `E07_character_movement` + `ref_motion_heatmap.jpg` | Import `rea_motion_and_camera_dna.py`: match `REA_STEP_HOLD_FRAMES` (`1s` fluid 24-30fps vs `2s` snappy 12-15fps vs `3s` limited anime 8-10fps), `REA_POSE_MOVE_FRAMES` (`4-14f`), `REA_EASING_STYLE`, character hold %, and active screen zone on `ref_motion_heatmap.jpg`. *(Auto `na_image` on static images.)* |
| **`H06`** | **Surroundings, Glow, Floor Shine, Blur & Key-Light** | `E13_surroundings_and_depth` + `ref_contact_4x4.jpg` | Match `surroundings_complexity_class`, call `make_rea_glow_screen_mat(...)` (`REA_EMISSIVE_STRENGTH`), call `make_rea_floor_mat(...)` (`REA_FLOOR_REFLECTIVE` / `REA_FLOOR_ROUGHNESS`), lock Camera DOF `REA_USE_SHALLOW_DOF` + `REA_DOF_FSTOP` (`f/1.8`, `f/2.4`, or `f/8.0`), and place Key Light at `REA_KEY_LIGHT_LOC` (`REA_KEY_LIGHT_DIR`). |
| **`H07`** | **Camera Movement & Shot Choreography** | `E08_camera_movement` + `E01_container` | Import `REA_SHOT_CHOREOGRAPHY`: match `WxH` aspect, `camera_pan_active_pct`, `camera_zoom_active_pct` (`PUSH_IN_ZOOM`/`PULL_OUT_ZOOM`), handheld shake bursts, whip-pan beats, and dominant per-shot camera moves. *(Auto `na_image` on static images.)* |
| **`H08`** | **Editing Style, Pacing Arc & Transitions** | `E02_shots_and_motion` + `E09_editing_style` | Match `cuts_per_minute`, `hook_0_3s_cuts`, `hook_0_5s_cuts`, `median_shot_sec`, `editing_pacing_arc` (`ACCELERATING_CLIMAX` / `FAST_HOOK_THEN_EXPLAINER` / `STEADY_RHYTHMIC_CUTS`), and exact `detected_transition_types` (Hard Cut, White Flash, Black Stinger, Whip-Pan Bridge, Anime B&W Impact Frame). *(Auto `na_image` on static images.)* |
| **`H09`** | **Graphics, UI Cards, 3D Particles & Captions** | `E05_layout_and_captions` + `E12_graphics_and_ui` | Use `rea_captions_style.ass` (`MarginV`, fill/accent hex, outline width), match `graphics_density_class`, headline banners, and call `spawn_rea_ambient_particles(...)` when `REA_HAS_PARTICLES=True` (`particle_style_hint`). |
| **`H10`** | **Voice Tone, BGM Mood/BPM & Drop-Outs** | `E06_audio_forensics` + `ref_audio_15s.wav` | Listen to `ref_audio_15s.wav` via `read_file` and read `rea_sfx_and_audio_template.json`: match voice register & energy, loudness dB, `suggested_bgm_mood`, `estimated_bpm`, and exact `silence_dropouts_count` comedic/dramatic drop-outs. *(Auto `na_image` on static images.)* |
| **`H11`** | **SFX Acoustic Families & Density Recipe** | `E10_sfx_style` + `rea_sfx_and_audio_template.json` | Match `sfx_density_per_10s` and relative-flux spectral mix across GrabityMan's 27-SFX bank: Sub-Bass (`thud`, `braam`, `door_slam`), Mid (`whoosh`, `whip_pan`, `swipe`), High-Mid (`pop`, `ui_click`, `buzzer`, `record_scratch`), Air (`ding`, `sparkle`, `shutter`). *(Auto `na_image` on static images.)* |
| **`H12`** | **0-5s Hook & Story Beat Structure** | `ref_contact_4x4.jpg` + `E02` + `E06` | Match exact 0-3s visual opener, tension build, twist beat timing, and ending punchline/loop rhythm, with a 100% original story unless the user explicitly asks for a direct remake. |

---

## Locked Style Vault & Guarded Self-Improvement Rules (`style-vault`)
1. **Hard Style Lock (`active_style.json` -> `locked: true`):** Once saved in `~/.grabityman/style_vault/`, NEVER overwrite, unlock, or switch the active style unless the user uploads a NEW reference AND explicitly confirms saving/switching (`--replace-confirmed`). Old styles stay archived in `style_vault/profiles/`.
2. **Original-Anchor Anti-Drift Law:** ALWAYS run `style-vault --action check-anchor` against the **ORIGINAL FROZEN REFERENCE ANCHOR** (NEVER against Episode N-1!). This stops gradual style drift across 100+ episodes.
3. **Bounded Self-Improvement (`evolution_log.json`):**
   - **NEVER Change:** Core art/shading class, outline presence/thickness (`+/- 2.0px`), character silhouette, color mood/LUT, surroundings glow/blur signature, camera rhythm, editing cadence, caption zone, and SFX family.
   - **Auto-Improve Safely (Only Saved After Passing `check-anchor >= 85/100`):** Sharper custom wall screens, cleaner story props, smoother acting/eye blinks, crisper 3D particles, tighter SFX timing, and fresher room layouts.

---

## Parity Diff Loop Thresholds (`compare` / `check-anchor` / `verify-gate`)
- **`>= 90 / 100`:** Indistinguishable Studio Carbon Copy - ready for full render & eligible for `log-evolution`!
- **`85 - 89 / 100`:** Strong match - inspect `parity_side_by_side.jpg` for micro-tweaks, fix if needed, then render & log win!
- **`< 85 / 100` or `critical_fail=true`:** **HARD STOP!** Fix every gap listed in `parity_report.json -> gaps[]`, re-run fast Lookdev, and re-test until `>= 85/100` AND visual side-by-side passes!

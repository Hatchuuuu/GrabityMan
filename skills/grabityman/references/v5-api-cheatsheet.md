# V5 Rickstyle — 1-Page API Cheatsheet (NEVER Read Full `rickstyle_kit.py`!)

Import from `rickstyle_kit`. All speeds (`compositor_device="GPU"`, `use_persistent_data=True`, `compression=0`, `_rickstyle_mb_toggle`) are enabled automatically!

## 1. Characters, Expressions & Acting (`rickstyle_kit.py`)
- **`RickstyleCharacter(name, loc, outfit_tex, face_expr_map, default_expr="smug", hair_style="emp_bangs", hair_tex=None, rot_z=0.0, foot_style="stick", gold_cuff=False, scale=1.0)`**
- **Built-In Expressions (`face_*.png`):** `face_boss_grin.png`, `face_shades_chill.png`, `face_happy_chill.png`, `face_worried_sweat.png`, `face_shocked_wide.png`, `face_half_lid_smug.png`, `face_half_lid_annoyed.png`, `face_blink.png`.
- **Built-In Outfits (`outfit_*.png`):** `outfit_boss_suit.png`, `outfit_employee_blue.png`, `outfit_chill_teal.png`, `outfit_crew_yellow.png`, `outfit_crew_red.png`, `outfit_crew_purple.png`, `outfit_lab_coat.png`.
- **Hair Styles:** `none`, `emp_bangs`, `boss_executive`, `fluffy_tufts` + `hair_boss_grey.png`, `hair_emp_brown.png`.
- **Character Methods:**
  - `kf_expr(frame, expr_name)` | `add_blinks(f0, f1, interval=68, base_expr=...)`
  - `kf_pose(frame, loc=None, rot_z=None, hips_loc=None, hips_rot=(0,0,0), hips_scale=(1,1,1), head_rot=(0,0,0), head_lag=0, l_arm=None, r_arm=None, l_leg=None, r_leg=None)`
  - `walk_to(f0, f1, p0, p1, step_frames=9, face_yaw=None, anticipate=True, settle=True, hold_l_arm=None, hold_r_arm=None, head_look=(0,0,0))`
  - `run_to(f0, f1, p0, p1, step_frames=6, ...)`
  - `attach_prop(prop_empty_wrapper, hand="right"|"left", grip_offset=(0,-0.02,0), rot=(0,0,0), track_cam=None)` *(ALWAYS wrap decal planes in an Empty before attaching!)*
  - `polish_curves()` | `vol_squash(sz)`

## 2. Materials, Sets, Doorways & Props
- **`make_rickstyle_mat(name, color=None, tex_path=None, shadow_tint=..., emit_strength=0.0, alpha=1.0, use_tex_alpha=False, flat_unlit=False)`**
- **`make_realistic_cartoon_mat(name, color=None, tex_path=None, uv_scale=1.0, roughness=0.65, metallic=0.0, coat=0.0, bump_strength=0.10, noise_scale=30.0, use_tex_bump=False, ao_strength=0.18)`**
- **`add_box(name, loc, size, mat, rot=(0,0,0), parent=None, bevel=0.0, lineart="INCLUDE")`** | **`add_cyl(name, loc, r, depth, mat, rot=(0,0,0), verts=24, parent=None)`** | **`add_sphere(name, loc, r, mat, scale=(1,1,1), segs=20, parent=None)`** | **`add_bold_hull(obj, thickness=0.015, apply_scale=False)`**
- **`add_decal_plane(name, w, h, loc, rot, tex_path, parent=None, use_tex_alpha=False, emit=0.0, flat_unlit=False, lineart="OCCLUSION_ONLY")`** *(upright facing `-Y` = `rot=(math.pi/2, 0, 0)`!)*
- **`add_textured_plane(name, w, h, loc, rot, mat, parent=None, lineart="OCCLUSION_ONLY")`**
- **`add_glow_motes(name, center, bounds, count=16, color=(1,0.9,0.48,1), emit=2.6, alpha=0.48, f_start=1, f_end=360, seed=42)`**
- **`build_animated_door(name, loc, rot_z=0.0, width=1.08, height=2.22, open_frame=None, close_frame=None, swing_dir=1.0, open_angle_deg=108.0)`**
- **`build_rolling_chair(name, loc, rot_z=0.0, short_back=True)`** | **`build_bookshelf(name, loc, rot_z=0.0)`**
- **Built-in Env Textures:** `wood_oak.png`, `green_brick.png`, `office_carpet.png`, `floor_tile_gray.png`, `ceiling_grid.png`, `sunbeam_soft.png`, `clock_face.png`, `corkboard.png`.

## 3. Cinema Rig, Transitions, Sync & Mandatory Guards (Exact Call Order!)
1. **`cues = load_cue_sheet(PROJ_DIR, fps=30)`** -> `cues.total_frames`, `cues.line_start("L1")`, `cues.line_end("L1")`, `cues.word_frame("word", after_frame=0)`.
2. **`enable_eevee_cinema(scene, samples=24, motion_blur=True, shutter=0.0)`** + **`comp = setup_rickstyle_compositor(scene, glow_threshold=1.18, glow_strength=0.65, glow_size=0.82, vignette=0.12, dispersion=0.002)`** + **`cam, tgt = setup_camera_rig(scene, pos, tgt, lens=32)`**.
3. **Camera & FX:** `kf_camera_roll(cam, f, deg)` | `set_camera_dof(cam, pt, fstop=1.6, enabled=True, frame=f)` | `add_rack_focus(cam, f0, f1, pt_a, pt_b, fstop=1.6)` | `add_whip_pan(scene, cam, tgt, f0, f1, pa, ta, pb, tb, lens_a, lens_b, shutter=0.72)` | `add_crash_zoom(...)` | `add_drone_sweep(...)` | `add_camera_shake(tgt, f_hit, duration=8, amp=0.045)` | `add_handheld_drift(cam, f0, f1)` | `spawn_comic_impact_burst(name, loc, f_hit, radius=0.24)` | `spawn_dust_puff(name, loc, f_hit, scale=0.26)` | `kf_lighting_mood_flip(...)` | `kf_filter_mood(comp, f, vignette=..., glow_strength=..., dispersion=...)`.
4. **6 Pro Location/Time Transitions:** `add_whip_pan_scene_bridge(scene, cam, tgt, f_cut, pa, ta, pb, tb, direction="left")` | `add_swipe_card_wipe(cam, f_cut, direction="left", duration=10)` | `add_iris_wipe_transition(cam, f_cut, duration=12)` | `add_zoom_through_transition(scene, cam, tgt, f_cut, pa, ta, pb, tb)` | `add_flash_impact_transition(comp, f_cut, duration=6)` | `add_timecard_transition(cam, f_start, hold_frames=16, tex_path=..., aspect=9/16)`.
5. **MANDATORY FINALIZATION ORDER:**
   ```python
   for ch in all_chars: ch.polish_curves()
   polish_organic_fcurves([cam, cam.data, tgt, bpy.data.objects.get("CamRoll"), bpy.data.objects.get("CamFocus")])
   snap_camera_cuts(cam, tgt, cut_end_frames)
   snap_character_cuts(all_chars, cut_end_frames)
   validate_no_character_collisions(all_chars, scene)
   setup_rickstyle_lineart(radius=0.0056, boil=True)
   enable_auto_room_culling(scene, cam, room_centers=[0.0, 18.0, 36.0])  # 2-3x faster on multi-room sets, 0% quality loss!
   ```

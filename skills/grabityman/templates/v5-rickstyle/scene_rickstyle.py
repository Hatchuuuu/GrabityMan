"""
GrabityMan V5 (Rickstyle Pro) — Starter Blender 4.5 Scene Script (__FORMAT__, __WIDTH__x__HEIGHT__)
Features:
- 2-Bone Analytical IK (`RickstyleCharacter` w/ separated `pelvis` -> `torso_piv`, zero backwards knees, zero stretched limbs!)
- Realistic-Yet-Cartooning PBR Surroundings (`make_realistic_cartoon_mat` + `add_textured_plane` + fine `0.0056` Grease Pencil ink)
- Chibi V2 Surrounding Glowing Effect (`enable_eevee_cinema` raytracing + `setup_rickstyle_compositor(1.18, 0.65, 0.82)` + `add_glow_motes`)
Run via:
  python <grabityman>/scripts/render_rickstyle.py --dir <project> --action lookdev --frames 15,90,180
  python <grabityman>/scripts/render_rickstyle.py --dir <project> --action render --format __FORMAT__
"""
import json
import math
import os
import sys
from pathlib import Path
import bpy

PROJ_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJ_DIR))
from rickstyle_kit import (
    RickstyleCharacter, CurvedNoodleLimb,
    clear_scene, make_rickstyle_mat, make_realistic_cartoon_mat,
    add_box, add_cyl, add_sphere, add_decal_plane, add_textured_plane, add_glow_motes,
    build_rolling_chair, build_bookshelf,
    enable_eevee_cinema, kf_motion_blur, setup_rickstyle_compositor, kf_filter_mood,
    setup_rickstyle_lineart, setup_camera_rig, kf_camera_roll,
    set_camera_dof, add_rack_focus, add_whip_pan, add_crash_zoom, add_drone_sweep,
    add_camera_shake, add_handheld_drift, spawn_comic_impact_burst, spawn_dust_puff,
    kf_lighting_mood_flip, snap_camera_cuts,
    vol_squash, polish_organic_fcurves,
)

TEX = PROJ_DIR / "textures"
FRAMES_DIR = PROJ_DIR / "frames"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)


def load_total_frames(fps=30):
    for cand in (PROJ_DIR / "audio" / "audio_timeline.json", PROJ_DIR / "timeline.json"):
        if cand.exists():
            data = json.loads(cand.read_text(encoding="utf-8-sig"))
            if "total_frames" in data:
                return int(data["total_frames"])
            if "duration" in data:
                return max(30, int(round(float(data["duration"]) * fps)))
    return 180


def main():
    fps = 30
    total_frames = load_total_frames(fps)
    clear_scene()
    scene = bpy.context.scene
    enable_eevee_cinema(scene, samples=24)
    scene.render.resolution_x = __WIDTH__
    scene.render.resolution_y = __HEIGHT__
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(FRAMES_DIR / "frame_")
    # Chibi V2 Surrounding Glow + Soft Vignette + Subtle Dispersion (Threshold=1.18 keeps snow-white faces razor-sharp!)
    comp_nodes = setup_rickstyle_compositor(scene, glow_threshold=1.18, glow_strength=0.65, glow_size=0.82, vignette=0.12, dispersion=0.002)

    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.76, 0.84, 0.98, 1.0)
    bg.inputs["Strength"].default_value = 0.36

    # --- SAMPLE SET A (Realistic-Cartoon PBR + Chibi V2 Glow; add more sets 18m apart along +X!) ---
    carpet_mat = make_realistic_cartoon_mat("floor_mat", tex_path=TEX / "office_carpet.png", uv_scale=4.0, roughness=0.88, bump_strength=0.18, noise_scale=52.0, ao_strength=0.20)
    wall_mat = make_realistic_cartoon_mat("wall_mat", (0.93, 0.95, 0.98, 1.0), roughness=0.72, bump_strength=0.07, noise_scale=28.0, ao_strength=0.16)
    trim_mat = make_realistic_cartoon_mat("trim_mat", (0.76, 0.80, 0.88, 1.0), roughness=0.40, coat=0.20, bump_strength=0.03)
    wood_mat = make_realistic_cartoon_mat("wood_mat", tex_path=TEX / "wood_oak.png", uv_scale=1.5, roughness=0.28, coat=0.35, bump_strength=0.14, use_tex_bump=True)
    ceil_mat = make_realistic_cartoon_mat("ceil_mat", tex_path=TEX / "ceiling_grid.png", uv_scale=3.5, roughness=0.78, bump_strength=0.08, ao_strength=0.10)
    glow_panel = make_rickstyle_mat("fluor_glow", (1.0, 0.98, 0.92, 1.0), emit_strength=3.4, flat_unlit=True)

    add_box("floor", (0, 0, -0.05), (10, 10, 0.1), carpet_mat)
    add_box("wall_back", (0, 3.2, 2.0), (10, 0.15, 4.2), wall_mat)
    add_box("baseboard", (0, 3.11, 0.07), (10, 0.04, 0.14), trim_mat)
    add_box("ceil", (0, 0, 3.55), (10, 10, 0.12), ceil_mat)
    add_box("fluor_panel", (0.2, 1.0, 3.465), (1.30, 0.52, 0.03), glow_panel, lineart="EXCLUDE")
    add_box("sample_desk", (1.25, 2.20, 0.72), (1.20, 0.65, 0.06), wood_mat, bevel=0.012)
    build_bookshelf("shelf_bg", (2.1, 2.7, 0.0))
    # Delicate peripheral Chibi V2 glowing sparkles (kept up near lights, never over character faces!)
    add_glow_motes("room_motes", (0.6, 2.0, 2.45), (1.5, 0.7, 0.45), count=12, emit=2.5, alpha=0.45, f_start=1, f_end=total_frames, seed=11)

    hero = RickstyleCharacter(
        "Hero", (-0.65, 1.55, 0.0), TEX / "outfit_employee_blue.png",
        {
            "smug": TEX / "face_half_lid_smug.png",
            "worried": TEX / "face_worried_sweat.png",
            "blink": TEX / "face_blink.png",
        },
        default_expr="smug",
        hair_style="emp_bangs", hair_tex=TEX / "hair_emp_brown.png", rot_z=1.35,
    )
    hero.kf_expr(1, "smug")
    # 2-Bone Analytical IK zero-skate 3/4 walk (forward knees, natural opposite arm swing, smooth Bezier curves!)
    hero.walk_to(6, min(60, total_frames - 10), (-0.65, 1.55, 0.0), (0.15, 1.38, 0.0),
                 step_frames=9, anticipate=True, settle=True, head_look=(0.0, 0.0, -0.35))
    hero.add_blinks(1, total_frames, interval=66, base_expr="smug")

    bpy.ops.object.light_add(type="AREA", location=(0.0, 0.2, 3.32))
    li = bpy.context.active_object
    li.data.energy = 175
    li.data.size = 4.6
    bpy.ops.object.light_add(type="AREA", location=(3.0, 1.2, 1.95), rotation=(0.0, math.pi / 2, 0.0))
    l_rim = bpy.context.active_object
    l_rim.data.energy = 110
    l_rim.data.size = 1.6
    l_rim.data.color = (1.0, 0.86, 0.62)

    cam, tgt = setup_camera_rig(scene, (0.35, -1.85, 1.48), (0.0, 1.45, 1.06), lens=31)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)
    cam.location = (-0.18, -1.45, 1.42)
    cam.keyframe_insert("location", frame=total_frames)
    tgt.keyframe_insert("location", frame=total_frames)
    hero.polish_curves()
    polish_organic_fcurves([cam, cam.data, tgt, bpy.data.objects.get("CamRoll"), bpy.data.objects.get("CamFocus")])
    snap_camera_cuts(cam, tgt, [])

    # Fine 0.0056 Grease Pencil ink: preserves realistic PBR bump & reflections while keeping crisp cartoon lines!
    setup_rickstyle_lineart(radius=0.0056, boil=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(PROJ_DIR / "scene_rickstyle.blend"))

    if os.environ.get("BUILD_ONLY") == "1":
        print("RICKSTYLE_BUILD_ONLY_OK:", total_frames, flush=True)
        return

    if os.environ.get("PREVIEW_ONLY") == "1":
        raw_frames = os.environ.get("PREVIEW_FRAMES", "")
        if raw_frames.strip():
            preview_frames = [max(1, min(total_frames, int(x.strip()))) for x in raw_frames.split(",") if x.strip()]
        else:
            preview_frames = sorted(set([1, max(1, total_frames // 3), max(1, (2 * total_frames) // 3), total_frames]))
        lookdev_dir = PROJ_DIR / ".gm_logs" / "lookdev"
        lookdev_dir.mkdir(parents=True, exist_ok=True)
        for f in preview_frames:
            scene.frame_set(f)
            scene.render.filepath = str(lookdev_dir / f"lookdev_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
        print("RICKSTYLE_LOOKDEV_FRAMES:", json.dumps(preview_frames), flush=True)
    else:
        bpy.ops.render.render(animation=True)
        print("RICKSTYLE_RENDER_COMPLETE:", total_frames, flush=True)


if __name__ == "__main__":
    main()

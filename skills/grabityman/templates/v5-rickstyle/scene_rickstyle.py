"""
GrabityMan V5 (Rickstyle) — Starter Blender 4.5 Scene Script (__FORMAT__, __WIDTH__x__HEIGHT__)
Customize the sets, props, RickstyleCharacter cast, curved NURBS acting, and camera cuts for your story!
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
    clear_scene, make_rickstyle_mat, add_box, add_cyl, add_sphere, add_decal_plane,
    build_rolling_chair, build_bookshelf,
    setup_rickstyle_compositor, setup_rickstyle_lineart, setup_camera_rig, snap_camera_cuts,
    vol_squash, polish_organic_fcurves,
)

TEX = PROJ_DIR / "textures"
FRAMES_DIR = PROJ_DIR / "frames"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)


def load_total_frames(fps=30):
    for cand in (PROJ_DIR / "audio" / "audio_timeline.json", PROJ_DIR / "timeline.json"):
        if cand.exists():
            data = json.loads(cand.read_text(encoding="utf-8"))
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
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = __WIDTH__
    scene.render.resolution_y = __HEIGHT__
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(FRAMES_DIR / "frame_")
    scene.eevee.taa_render_samples = 24
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.05
    setup_rickstyle_compositor(scene)

    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.90, 0.98, 1.0)
    bg.inputs["Strength"].default_value = 0.44

    # --- SAMPLE SET A (Replace/expand with story-specific sets spaced 18m apart along X!) ---
    carpet_mat = make_rickstyle_mat("floor_mat", tex_path=TEX / "office_carpet.png", uv_scale=4.0, ao_strength=0.14)
    wall_mat = make_rickstyle_mat("wall_mat", (0.95, 0.96, 0.99, 1.0), ao_strength=0.12)
    ceil_mat = make_rickstyle_mat("ceil_mat", tex_path=TEX / "ceiling_grid.png", uv_scale=3.5, ao_strength=0.08)
    add_box("floor", (0, 0, -0.05), (10, 10, 0.1), carpet_mat)
    add_box("wall_back", (0, 3.2, 2.0), (10, 0.15, 4.2), wall_mat)
    add_box("ceil", (0, 0, 3.55), (10, 10, 0.12), ceil_mat)
    build_bookshelf("shelf_bg", (1.9, 2.6, 0.0))

    hero = RickstyleCharacter(
        "Hero", (0.0, 1.2, 0.0), TEX / "outfit_employee_blue.png",
        {
            "smug": TEX / "face_half_lid_smug.png",
            "worried": TEX / "face_worried_sweat.png",
            "blink": TEX / "face_blink.png",
        },
        default_expr="smug",
        hair_style="emp_bangs", hair_tex=TEX / "hair_emp_brown.png", rot_z=0.0,
    )
    hero.kf_expr(1, "smug")
    # 12-Principles zero-skate 3/4 walk + living idle & smooth AUTO_CLAMPED curves!
    hero.walk_to(6, min(60, total_frames - 10), (-0.65, 1.45, 0.0), (0.15, 1.15, 0.0),
                 step_frames=9, anticipate=True, settle=True, head_look=(0.0, 0.0, -0.35))
    hero.add_blinks(1, total_frames, interval=66, base_expr="smug")

    bpy.ops.object.light_add(type="AREA", location=(0.0, 0.2, 3.35))
    li = bpy.context.active_object
    li.data.energy = 195
    li.data.size = 4.6

    cam, tgt = setup_camera_rig(scene, (0.3, -1.8, 1.45), (0.0, 1.2, 1.05), lens=32)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)
    cam.location = (-0.2, -1.4, 1.40)
    cam.keyframe_insert("location", frame=total_frames)
    tgt.keyframe_insert("location", frame=total_frames)
    hero.polish_curves()
    polish_organic_fcurves([cam, tgt])
    snap_camera_cuts(cam, tgt, [])

    setup_rickstyle_lineart(radius=0.0068, boil=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(PROJ_DIR / "scene_rickstyle.blend"))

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

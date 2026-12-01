#!/usr/bin/env python3
"""
GrabityMan Instant 1-Command Project Scaffolder (Turbo Workflow).
Creates a ready-to-render V1, V2, V3, or V4 project folder in <0.5s with:
  - exact mode starter index.html configured for 9:16 or 16:9
  - all required GrabityMan engine modules copied into lib/
  - BOTH three.module.js and three.core.js auto-linked from GRABITYMAN_HOME
"""
import argparse
import os
import shutil
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
TEMPLATES_DIR = SKILL_ROOT / "templates"
ENGINE_DIR = TEMPLATES_DIR / "engine"

MODE_STARTERS = {
    "v1": "v1-comic-3d",
    "v2": "v2-cinema-3d",
    "v3": "v3-flat-hybrid",
    "v4": "v3-flat-hybrid",  # V4 adapts dynamically after reference dissection; starts with hybrid 2D+3D engine ready!
    "v5": "v5-rickstyle",
    "rickstyle": "v5-rickstyle",
}


def resolve_home(explicit: str = None) -> Path:
    if explicit:
        return Path(explicit).expanduser().resolve()
    env_home = os.environ.get("GRABITYMAN_HOME")
    if env_home:
        return Path(env_home).expanduser().resolve()
    default = (Path.home() / ".grabityman").resolve()
    if (default / "node_modules" / "three" / "build" / "three.module.js").exists():
        return default
    return default


def main():
    parser = argparse.ArgumentParser(description="Scaffold a ready-to-render GrabityMan video project in <1 second.")
    parser.add_argument("--mode", required=True, choices=["v1", "v2", "v3", "v4", "v5", "rickstyle"], help="Studio mode (v1/v2/v3/v4/v5/rickstyle)")
    parser.add_argument("--format", default="9:16", choices=["9:16", "16:9"], help="Video format (9:16 Short or 16:9 Long)")
    parser.add_argument("--out", required=True, help="Target project directory to create")
    parser.add_argument("--title", default="GrabityMan Studio Project", help="Composition title")
    parser.add_argument("--home", default=None, help="Path to GrabityMan runtime home (default: ~/.grabityman)")
    args = parser.parse_args()

    out_dir = Path(args.out).expanduser().resolve()
    w, h = (1080, 1920) if args.format == "9:16" else (1920, 1080)

    # V5 Rickstyle (Blender 4.5 EEVEE + Grease Pencil + NURBS Rubber-Hose 3D pipeline)
    if args.mode in ("v5", "rickstyle"):
        for d in (out_dir, out_dir / "audio", out_dir / "textures", out_dir / "frames", out_dir / "output"):
            d.mkdir(parents=True, exist_ok=True)
        v5_dir = TEMPLATES_DIR / "v5-rickstyle"
        for py_name in ("rickstyle_kit.py", "rickstyle_textures.py"):
            shutil.copy2(v5_dir / py_name, out_dir / py_name)
        scene_src = (v5_dir / "scene_rickstyle.py").read_text(encoding="utf-8")
        scene_src = scene_src.replace("__WIDTH__", str(w)).replace("__HEIGHT__", str(h)).replace("__FORMAT__", args.format)
        (out_dir / "scene_rickstyle.py").write_text(scene_src, encoding="utf-8")
        print(f"Scaffolded V5 RICKSTYLE ({args.format}, {w}x{h}) Blender 4.5 project -> {out_dir}")
        print("Modules copied : rickstyle_kit.py, rickstyle_textures.py, scene_rickstyle.py")
        return

    lib_dir = out_dir / "lib"
    for d in (out_dir, lib_dir, out_dir / "audio", out_dir / "output"):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Copy all GrabityMan portable engine modules
    copied_engine = []
    for js_file in ENGINE_DIR.glob("*.js"):
        shutil.copy2(js_file, lib_dir / js_file.name)
        copied_engine.append(js_file.name)

    # 2. Copy BOTH three.module.js AND three.core.js (critical!)
    home = resolve_home(args.home)
    three_build = home / "node_modules" / "three" / "build"
    three_ok = False
    if (three_build / "three.module.js").exists() and (three_build / "three.core.js").exists():
        shutil.copy2(three_build / "three.module.js", lib_dir / "three.module.js")
        shutil.copy2(three_build / "three.core.js", lib_dir / "three.core.js")
        three_ok = True

    # 3. Copy & patch starter index.html for exact 9:16 or 16:9 dimensions
    starter_folder = TEMPLATES_DIR / MODE_STARTERS[args.mode]
    starter_html = starter_folder / "index.html"
    if not starter_html.exists():
        starter_html = TEMPLATES_DIR / ("short-form-9x16" if args.format == "9:16" else "long-form-16x9") / "index.html"

    w, h = (1080, 1920) if args.format == "9:16" else (1920, 1080)
    html = starter_html.read_text(encoding="utf-8")
    html = html.replace("__WIDTH__", str(w)).replace("__HEIGHT__", str(h))
    html = html.replace("__FORMAT__", args.format).replace("__TITLE__", args.title)
    (out_dir / "index.html").write_text(html, encoding="utf-8")

    # Seed placeholder audio/timeline_data.js so starter renders cleanly even before audio_pipeline.py runs
    stub_js = (
        'export const TIMELINE = { duration: 8, lines: [], words: [] };\n'
        'export function sampleTimeline(t) { return { line: null, viseme: "X" }; }\n'
    )
    tl_stub = out_dir / "audio" / "timeline_data.js"
    if not tl_stub.exists():
        tl_stub.write_text(stub_js, encoding="utf-8")

    print(f"Scaffolded {args.mode.upper()} ({args.format}, {w}x{h}) project -> {out_dir}")
    print(f"Engine modules : {', '.join(sorted(copied_engine))}")
    print(f"Three.js bundle: {'OK (three.module.js + three.core.js)' if three_ok else 'PENDING (copy from runtime node_modules/three/build/)'}")


if __name__ == "__main__":
    main()

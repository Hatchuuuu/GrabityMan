#!/usr/bin/env python3
"""
GrabityMan 0.2s Pre-Flight Static Linter (Saves 2-4 wasted Blender retry turns / ~30k tokens!).
Checks a Blender scene script BEFORE launching Blender:
  1. Valid Python syntax (`ast.parse`)
  2. No `cam.keyframe_insert("lens"` typo (must be `cam.data.keyframe_insert("lens"`)
  3. No `PIL` imports inside Blender Python script
  4. All literal `TEX / "filename.png"` textures exist in `<proj>/textures/`
  5. Warns if `validate_no_character_collisions` is missing
"""
import ast
import json
import re
import sys
from pathlib import Path


def run_preflight(proj: Path, scene_py: Path) -> dict:
    errors = []
    warnings = []
    src = scene_py.read_text(encoding="utf-8-sig")

    # 1. Syntax check
    try:
        tree = ast.parse(src, filename=str(scene_py))
    except SyntaxError as e:
        errors.append(f"SyntaxError at line {e.lineno}: {e.msg}")
        return {"ok": False, "errors": errors, "warnings": warnings}

    # 2. Forbidden PIL import inside Blender Python
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "PIL" or alias.name.startswith("PIL."):
                    errors.append(f"Line {node.lineno}: Do NOT import PIL inside Blender scene script (run textures script via venv first!).")
        elif isinstance(node, ast.ImportFrom):
            if node.module and (node.module == "PIL" or node.module.startswith("PIL.")):
                errors.append(f"Line {node.lineno}: Do NOT import PIL inside Blender scene script.")

    # 3. Classic Blender camera lens keyframe typo
    for m in re.finditer(r'\bcam\.keyframe_insert\(\s*["\']lens["\']', src):
        ln = src.count("\n", 0, m.start()) + 1
        errors.append(f'Line {ln}: Typo `cam.keyframe_insert("lens", ...)` -> MUST be `cam.data.keyframe_insert("lens", ...)`!')

    # 4. Verify literal TEX / "file.png" paths exist on disk
    tex_dir = proj / "textures"
    if tex_dir.exists():
        missing = sorted({
            m.group(1)
            for m in re.finditer(r'\bTEX\s*/\s*["\']([^"\']+\.(?:png|jpg|jpeg))["\']', src)
            if not (tex_dir / m.group(1)).exists()
        })
        if missing:
            errors.append(f"Missing textures in {tex_dir}: {', '.join(missing[:10])}")

    # 5. Remind about collision guard if missing
    if "validate_no_character_collisions" not in src:
        warnings.append("Missing `validate_no_character_collisions(...)` call — add before saving .blend to prevent pass-through bugs!")

    # 6. LAW #25 HARD PREFLIGHT BAN: NEVER allow lazy `_fill_beats` robotic dancing loops!
    if re.search(r"\bdef\s+_fill_beats\b|\b_fill_beats\s*\(", src):
        errors.append(
            "LAW #25 VIOLATION: Forbidden `_fill_beats(...)` robotic dancing loop detected! Write genuine, story-motivated hand-crafted acting & smooth Pixar moving holds instead of automated beat-spam!"
        )

    # 7. LAW #25 HARD PREFLIGHT BAN: Detect oscillating small `step_dx` cha-cha micro-hop spam!
    small_hops = [
        float(m.group(1))
        for m in re.finditer(r"step_dx\s*=\s*([+-]?0?\.\d+)", src)
        if 0.04 <= abs(float(m.group(1))) <= 0.22
    ]
    if len(small_hops) >= 5:
        errors.append(
            f"LAW #25 VIOLATION: Found {len(small_hops)} tiny `step_dx` micro-hops (0.04m..0.22m) which make characters cha-cha dance in place! Set `step_dx=0.0` (feet planted) while talking and use `walk_to()` for real walks!"
        )

    return {"ok": len(errors) == 0, "errors": errors, "warnings": warnings}


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(json.dumps({"ok": False, "error": "Usage: preflight_check.py <proj_dir> <scene_py>"}))
        sys.exit(1)
    res = run_preflight(Path(sys.argv[1]), Path(sys.argv[2]))
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["ok"] else 1)

#!/usr/bin/env python3
"""
GrabityMan V5 (Rickstyle) Quiet Blender 4.5 + Viral-Clean ASS Captions + FFmpeg + QA Runner!
Handles:
  1. Auto-detecting local Blender 4.5+ (Windows / macOS / Linux)
  2. Auto-generating textures (rickstyle_textures.py) if missing
  3. Generating viral_clean .ass subtitles from audio/audio_timeline.json (1 word on 9:16, 1-2 words on 16:9)
  4. --action lookdev: fast multi-cut Blender preview + tiled contact sheet (.gm_logs/lookdev_sheet.jpg)
  5. --action render : full Blender 4.5 EEVEE Next PNG render -> FFmpeg H.264 + audio + ASS -> qa_gate.py!
Prints compact 6-10 line JSON (zero raw frame-by-frame CLI token spam!).
"""
import argparse
import json
import math
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent


def find_blender(explicit: str = None) -> str:
    if explicit and Path(explicit).exists():
        return str(Path(explicit).resolve())
    env_b = os.environ.get("BLENDER_BIN")
    if env_b and Path(env_b).exists():
        return str(Path(env_b).resolve())
    w = shutil.which("blender")
    if w:
        return w
    candidates = []
    if platform.system() == "Windows":
        base = Path(r"C:\Program Files\Blender Foundation")
        if base.exists():
            candidates = sorted(base.glob("Blender */blender.exe"), reverse=True)
    elif platform.system() == "Darwin":
        candidates = [Path("/Applications/Blender.app/Contents/MacOS/Blender")]
    else:
        candidates = [Path("/usr/bin/blender"), Path("/snap/bin/blender")]
    for c in candidates:
        if c.exists():
            return str(c)
    return ""


def _fmt_ass_time(sec: float) -> str:
    sec = max(0.0, float(sec))
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def generate_viral_clean_ass(proj: Path, fmt: str) -> Path:
    """Builds bold white + thick black-outlined viral_clean .ass captions (1 word on 9:16, 1-2 words on 16:9)."""
    out_ass = proj / "captions.ass"
    tl_path = None
    for cand in (proj / "audio" / "audio_timeline.json", proj / "timeline.json"):
        if cand.exists():
            tl_path = cand
            break
    w, h = (1080, 1920) if fmt == "9:16" else (1920, 1080)
    font_size = 86 if fmt == "9:16" else 68
    margin_v = 440 if fmt == "9:16" else 92
    outline = 10 if fmt == "9:16" else 8
    max_words = 1 if fmt == "9:16" else 2

    header = (
        "[Script Info]\nScriptType: v4.00+\n"
        f"PlayResX: {w}\nPlayResY: {h}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: ViralClean,Arial Black,{font_size},&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,{outline},3,2,60,60,{margin_v},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    events = []
    if tl_path:
        data = json.loads(tl_path.read_text(encoding="utf-8"))
        words = data.get("words") or []
        if not words and data.get("lines"):
            for ln in data["lines"]:
                if ln.get("words"):
                    words.extend(ln["words"])
                else:
                    toks = str(ln.get("text", "")).split()
                    if toks:
                        st = float(ln.get("start", 0.0))
                        en = float(ln.get("end", st + 1.0))
                        dt = max(0.08, (en - st) / len(toks))
                        for i, tok in enumerate(toks):
                            words.append({"word": tok, "start": st + i * dt, "end": st + (i + 1) * dt})
        i = 0
        while i < len(words):
            chunk = words[i:i + max_words]
            txt = " ".join(str(x.get("word") or x.get("text") or "").strip() for x in chunk).strip()
            if txt:
                st = float(chunk[0].get("start", 0.0))
                en = float(chunk[-1].get("end", st + 0.25))
                if en <= st + 0.04:
                    en = st + 0.18
                safe = txt.replace("{", "").replace("}", "").replace("\\", "")
                events.append(f"Dialogue: 0,{_fmt_ass_time(st)},{_fmt_ass_time(en)},ViralClean,,0,0,0,,{safe}")
            i += max_words

    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return out_ass


def ensure_textures(proj: Path):
    tex_script = proj / "rickstyle_textures.py"
    tex_dir = proj / "textures"
    if tex_script.exists() and not (tex_dir / "face_boss_grin.png").exists():
        subprocess.run(
            [sys.executable, "-c",
             f"import sys; sys.path.insert(0, r'{proj}'); from rickstyle_textures import generate_rickstyle_pack; generate_rickstyle_pack(r'{tex_dir}')"],
            check=True, capture_output=True, text=True,
        )


def tile_lookdev_sheet(lookdev_dir: Path, out_jpg: Path) -> str:
    pngs = sorted(lookdev_dir.glob("lookdev_*.png"))
    if not pngs:
        return ""
    try:
        from PIL import Image
        n = len(pngs)
        cols = min(4, max(2, math.ceil(math.sqrt(n))))
        rows = math.ceil(n / cols)
        sample = Image.open(pngs[0])
        tw = 360
        th = int(tw * (sample.height / sample.width))
        sheet = Image.new("RGB", (cols * tw, rows * th), (18, 20, 26))
        for idx, p in enumerate(pngs):
            im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, ((idx % cols) * tw, (idx // cols) * th))
        sheet.save(out_jpg, quality=90)
        return str(out_jpg)
    except Exception:
        return str(pngs[0])


def main():
    parser = argparse.ArgumentParser(description="GrabityMan V5 (Rickstyle) Quiet Blender 4.5 Runner")
    parser.add_argument("--dir", required=True, help="V5 Rickstyle project directory")
    parser.add_argument("--action", required=True, choices=["lookdev", "render"], help="lookdev preview or full render+QA")
    parser.add_argument("--scene", default="scene_rickstyle.py", help="Blender Python scene script filename")
    parser.add_argument("--frames", default="", help="Comma-separated frame numbers for --action lookdev (e.g. 20,85,150)")
    parser.add_argument("--format", default="9:16", choices=["9:16", "16:9"])
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--out", default=None, help="Output MP4 path (default: <dir>/output/final_video.mp4)")
    parser.add_argument("--blender", default=None, help="Optional explicit path to blender executable")
    args = parser.parse_args()

    proj = Path(args.dir).expanduser().resolve()
    log_dir = proj / ".gm_logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    scene_py = proj / args.scene
    if not scene_py.exists():
        print(json.dumps({"ok": False, "error": f"Scene script not found: {scene_py}"}))
        sys.exit(1)

    blender_bin = find_blender(args.blender)
    if not blender_bin:
        print(json.dumps({"ok": False, "error": "Blender 4.5+ not found. Install Blender 4.5 LTS or pass --blender <path>."}))
        sys.exit(1)

    ensure_textures(proj)
    env = os.environ.copy()

    if args.action == "lookdev":
        lookdev_dir = log_dir / "lookdev"
        if lookdev_dir.exists():
            for old in lookdev_dir.glob("lookdev_*.png"):
                old.unlink()
        env["PREVIEW_ONLY"] = "1"
        if args.frames.strip():
            env["PREVIEW_FRAMES"] = args.frames.strip()
        r = subprocess.run([blender_bin, "--background", "--python", str(scene_py)], cwd=str(proj), env=env, capture_output=True, text=True)
        raw = (r.stdout or "") + "\n" + (r.stderr or "")
        (log_dir / "lookdev_raw.log").write_text(raw, encoding="utf-8")
        sheet = tile_lookdev_sheet(lookdev_dir, log_dir / "lookdev_sheet.jpg") if r.returncode == 0 else ""
        res = {
            "ok": r.returncode == 0 and bool(sheet),
            "blender": blender_bin,
            "lookdev_sheet": sheet,
            "frames": [str(p) for p in sorted(lookdev_dir.glob("lookdev_*.png"))],
        }
        if not res["ok"]:
            res["error"] = "\n".join(raw.strip().splitlines()[-12:])
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["ok"] else 1)

    # Full render + ASS captions + FFmpeg + qa_gate.py
    frames_dir = proj / "frames"
    if frames_dir.exists():
        for old in frames_dir.glob("frame_*.png"):
            old.unlink()
    env["PREVIEW_ONLY"] = "0"
    r = subprocess.run([blender_bin, "--background", "--python", str(scene_py)], cwd=str(proj), env=env, capture_output=True, text=True)
    raw = (r.stdout or "") + "\n" + (r.stderr or "")
    (log_dir / "render_blender_raw.log").write_text(raw, encoding="utf-8")
    pngs = sorted(frames_dir.glob("frame_*.png"))
    if r.returncode != 0 or not pngs:
        print(json.dumps({"ok": False, "stage": "blender", "error": "\n".join(raw.strip().splitlines()[-12:])}, indent=2))
        sys.exit(1)

    out_mp4 = Path(args.out).expanduser().resolve() if args.out else (proj / "output" / "final_video.mp4")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    audio_wav = proj / "audio" / "audio_master.wav"
    ass_path = proj / "captions.ass"
    if not ass_path.exists():
        ass_path = generate_viral_clean_ass(proj, args.format)

    ff_cmd = ["ffmpeg", "-y", "-framerate", str(args.fps), "-i", "frames/frame_%04d.png"]
    if audio_wav.exists():
        ff_cmd += ["-i", str(audio_wav)]
    if ass_path.exists() and "Dialogue:" in ass_path.read_text(encoding="utf-8"):
        ff_cmd += ["-vf", "ass=captions.ass"]
    ff_cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p"]
    if audio_wav.exists():
        ff_cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    ff_cmd += ["-movflags", "+faststart", str(out_mp4)]

    fr = subprocess.run(ff_cmd, cwd=str(proj), capture_output=True, text=True)
    (log_dir / "encode_ffmpeg_raw.log").write_text((fr.stdout or "") + "\n" + (fr.stderr or ""), encoding="utf-8")
    if fr.returncode != 0 or not out_mp4.exists():
        print(json.dumps({"ok": False, "stage": "ffmpeg", "error": "\n".join((fr.stderr or "").strip().splitlines()[-10:])}, indent=2))
        sys.exit(1)

    qa_script = SCRIPT_DIR / "qa_gate.py"
    q = subprocess.run([sys.executable, str(qa_script), "--video", str(out_mp4), "--format", args.format], capture_output=True, text=True)
    try:
        qa_data = json.loads(q.stdout)
    except Exception:
        qa_data = {"passed": q.returncode == 0, "raw": (q.stdout or q.stderr)[-300:]}

    out = {
        "ok": bool(qa_data.get("passed", False)),
        "mp4": str(out_mp4),
        "frames_rendered": len(pngs),
        "size_mb": round(out_mp4.stat().st_size / (1024 * 1024), 2),
        "streams": qa_data.get("streams", {}),
        "loudness": qa_data.get("loudness", {}),
        "qa_sheet": qa_data.get("contact_sheet", ""),
        "issues": qa_data.get("issues", []),
    }
    print(json.dumps(out, indent=2))
    sys.exit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()

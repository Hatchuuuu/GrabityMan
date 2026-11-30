#!/usr/bin/env python3
"""
GrabityMan Quiet Studio Runner (98% Less Context-Window Token Spam!).
Wraps HyperFrames check, snapshot, render + qa_gate into compact 5-8 line JSON output
while saving full logs cleanly to disk in <project>/.gm_logs/.
"""
import argparse
import json
import os
import platform
import subprocess
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent


def find_hyperframes_bin(home: Path) -> Path:
    exe = "hyperframes.cmd" if platform.system() == "Windows" else "hyperframes"
    cand = home / "node_modules" / ".bin" / exe
    if cand.exists():
        return cand
    return Path(exe)


def resolve_home(explicit: str = None) -> Path:
    if explicit:
        return Path(explicit).expanduser().resolve()
    env_h = os.environ.get("GRABITYMAN_HOME")
    if env_h:
        return Path(env_h).expanduser().resolve()
    return (Path.home() / ".grabityman").resolve()


def run_check(proj: Path, hf_bin: Path, log_dir: Path) -> dict:
    r = subprocess.run([str(hf_bin), "check", "--json"], cwd=str(proj), capture_output=True, text=True)
    raw = (r.stdout or "") + "\n" + (r.stderr or "")
    (log_dir / "check_raw.log").write_text(raw, encoding="utf-8")

    # Extract compact JSON block from stdout
    summary = {"ok": r.returncode == 0, "exit_code": r.returncode, "errorCount": 0, "warningCount": 0, "errors": []}
    s = r.stdout or ""
    start = s.find("{")
    end = s.rfind("}")
    if start != -1 and end > start:
        try:
            data = json.loads(s[start:end + 1])
            lint = data.get("lint", {})
            summary["ok"] = bool(data.get("ok", False))
            summary["errorCount"] = int(lint.get("errorCount", 0))
            summary["warningCount"] = int(lint.get("warningCount", 0))
            summary["errors"] = [
                {"code": f.get("code"), "msg": f.get("message")}
                for f in lint.get("findings", [])
                if f.get("severity") == "error"
            ][:6]
        except Exception:
            pass
    return summary


def run_snapshot(proj: Path, hf_bin: Path, at_times: str, log_dir: Path) -> dict:
    r = subprocess.run([str(hf_bin), "snapshot", "--at", at_times], cwd=str(proj), capture_output=True, text=True)
    raw = (r.stdout or "") + "\n" + (r.stderr or "")
    (log_dir / "snapshot_raw.log").write_text(raw, encoding="utf-8")

    sheets = sorted(
        (proj / ".hyperframes" / "artifacts" / "snapshots").rglob("contact-sheet*.jpg"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    ) if (proj / ".hyperframes" / "artifacts" / "snapshots").exists() else []

    out = {
        "ok": r.returncode == 0,
        "contact_sheet": str(sheets[0]) if sheets else "",
    }
    if r.returncode != 0:
        out["error"] = "\n".join((raw.strip().splitlines())[-8:])
    return out


def run_render_and_qa(proj: Path, hf_bin: Path, out_mp4: Path, fmt: str, fps: int, quality: str, log_dir: Path) -> dict:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(
        [str(hf_bin), "render", "--fps", str(fps), "--quality", quality, "-o", str(out_mp4)],
        cwd=str(proj), capture_output=True, text=True,
    )
    raw = (r.stdout or "") + "\n" + (r.stderr or "")
    (log_dir / "render_raw.log").write_text(raw, encoding="utf-8")
    if r.returncode != 0 or not out_mp4.exists():
        return {"ok": False, "stage": "render", "error": "\n".join((raw.strip().splitlines())[-10:])}

    qa_script = SCRIPT_DIR / "qa_gate.py"
    q = subprocess.run(
        [sys.executable, str(qa_script), "--video", str(out_mp4), "--format", fmt],
        capture_output=True, text=True,
    )
    try:
        qa_data = json.loads(q.stdout)
    except Exception:
        qa_data = {"passed": q.returncode == 0, "raw": (q.stdout or q.stderr)[-300:]}
    return {
        "ok": bool(qa_data.get("passed", False)),
        "mp4": str(out_mp4),
        "size_mb": round(out_mp4.stat().st_size / (1024 * 1024), 2),
        "streams": qa_data.get("streams", {}),
        "loudness": qa_data.get("loudness", {}),
        "qa_sheet": qa_data.get("contact_sheet", ""),
        "issues": qa_data.get("issues", []),
    }


def main():
    parser = argparse.ArgumentParser(description="GrabityMan Ultra-Quiet Studio Runner (check, snapshot, render+QA)")
    parser.add_argument("--dir", required=True, help="Project directory containing index.html")
    parser.add_argument("--action", required=True, choices=["check", "snapshot", "check_and_snapshot", "render"], help="Operation to run")
    parser.add_argument("--at", default="0.5,2.0,4.0", help="Comma-separated snapshot timestamps (for snapshot actions)")
    parser.add_argument("--out", default=None, help="Output MP4 path (for render; default: <dir>/output/final_video.mp4)")
    parser.add_argument("--format", default="9:16", choices=["9:16", "16:9"], help="Expected aspect ratio for QA")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--quality", default="looks")
    parser.add_argument("--home", default=None, help="GrabityMan runtime home (default: ~/.grabityman)")
    args = parser.parse_args()

    proj = Path(args.dir).expanduser().resolve()
    log_dir = proj / ".gm_logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    hf_bin = find_hyperframes_bin(resolve_home(args.home))

    result = {}
    if args.action == "check":
        result = run_check(proj, hf_bin, log_dir)
    elif args.action == "snapshot":
        result = run_snapshot(proj, hf_bin, args.at, log_dir)
    elif args.action == "check_and_snapshot":
        chk = run_check(proj, hf_bin, log_dir)
        snap = run_snapshot(proj, hf_bin, args.at, log_dir) if chk["errorCount"] == 0 else {"ok": False, "skipped": True}
        result = {"check": chk, "snapshot": snap, "ok": chk["errorCount"] == 0 and snap.get("ok", False)}
    elif args.action == "render":
        out_mp4 = Path(args.out).expanduser().resolve() if args.out else (proj / "output" / "final_video.mp4")
        result = run_render_and_qa(proj, hf_bin, out_mp4, args.format, args.fps, args.quality, log_dir)

    print(json.dumps(result, indent=2))
    sys.exit(0 if result.get("ok", False) else 1)


if __name__ == "__main__":
    main()

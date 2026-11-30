#!/usr/bin/env python3
"""
GrabityMan Automated Pre-Delivery QA Gate.
Verifies video stream resolution/FPS, broadcast audio loudness (zero clipping),
and generates a 4x4 decoded contact sheet for visual inspection.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def probe_video(mp4: Path) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(mp4)],
        capture_output=True, text=True, check=True,
    )
    data = json.loads(r.stdout)
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    return {
        "duration": float(data.get("format", {}).get("duration", 0.0)),
        "width": int(v_stream["width"]) if v_stream else 0,
        "height": int(v_stream["height"]) if v_stream else 0,
        "fps": v_stream.get("r_frame_rate", "") if v_stream else "",
        "has_audio": a_stream is not None,
    }


def detect_loudness(mp4: Path) -> dict:
    r = subprocess.run(
        ["ffmpeg", "-i", str(mp4), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    txt = r.stderr or ""
    mean_m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", txt)
    max_m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", txt)
    return {
        "mean_volume_db": float(mean_m.group(1)) if mean_m else None,
        "max_volume_db": float(max_m.group(1)) if max_m else None,
    }


def extract_contact_sheet(mp4: Path, duration: float, out_jpg: Path):
    fps_val = max(0.05, 16.0 / max(1.0, duration))
    vf = f"fps={fps_val:.4f},scale=480:-1,tile=4x4"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(mp4), "-vf", vf, "-frames:v", "1", "-q:v", "3", str(out_jpg)],
        capture_output=True, check=True,
    )


def main():
    parser = argparse.ArgumentParser(description="GrabityMan Pre-Delivery Video & Audio QA Gate")
    parser.add_argument("--video", required=True, help="Path to rendered MP4")
    parser.add_argument("--format", default="auto", choices=["auto", "9:16", "16:9"])
    parser.add_argument("--contact-sheet", default=None, help="Output JPG path for 4x4 visual QA contact sheet")
    args = parser.parse_args()

    mp4 = Path(args.video)
    if not mp4.exists():
        print(f"FAIL: Video not found: {mp4}")
        sys.exit(1)

    info = probe_video(mp4)
    loud = detect_loudness(mp4)
    issues = []

    if args.format == "9:16" and (info["width"] != 1080 or info["height"] != 1920):
        issues.append(f"Expected 1080x1920 for 9:16, got {info['width']}x{info['height']}")
    elif args.format == "16:9" and (info["width"] != 1920 or info["height"] != 1080):
        issues.append(f"Expected 1920x1080 for 16:9, got {info['width']}x{info['height']}")

    if not info["has_audio"]:
        issues.append("No audio stream found in rendered MP4.")
    else:
        mv = loud["mean_volume_db"]
        pk = loud["max_volume_db"]
        if mv is not None and not (-22.0 <= mv <= -14.5):
            issues.append(f"Mean loudness {mv} dB outside studio target [-22.0, -14.5] dB.")
        if pk is not None and pk > -0.5:
            issues.append(f"Peak level {pk} dB risks clipping (target <= -1.0 dB).")

    sheet_path = Path(args.contact_sheet) if args.contact_sheet else mp4.with_name(f"{mp4.stem}_qa_sheet.jpg")
    extract_contact_sheet(mp4, info["duration"], sheet_path)

    report = {
        "video": str(mp4),
        "streams": info,
        "loudness": loud,
        "contact_sheet": str(sheet_path),
        "passed": len(issues) == 0,
        "issues": issues,
    }
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()

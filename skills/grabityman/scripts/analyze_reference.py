#!/usr/bin/env python3
"""
GrabityMan V4 Reference Dissector (Image OR Video -> Complete Style DNA Pack).
Extracts in seconds:
  - Video: 4x4 visual contact sheet, 4 full-res key stills, exact resolution/FPS/duration,
    estimated shot-cut pace (seconds per cut), dominant color palette, 15s audio clip + loudness dB
  - Image: exact dimensions, aspect ratio, dominant color palette, clean inspection copy
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import List


IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}


def run_cmd(cmd: List[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def extract_palette_ffmpeg(media_path: Path, is_video: bool = False) -> List[str]:
    """Extract 6 dominant hex colors quickly via FFmpeg palettegen + raw RGB sampling (zero PIL dependency)."""
    tmp_ppm = media_path.parent / "_gm_pal_tmp.ppm"
    try:
        cmd = ["ffmpeg", "-y"]
        if is_video:
            cmd += ["-ss", "1.5"]
        cmd += ["-i", str(media_path), "-vf", "scale=64:64:flags=area", "-frames:v", "1", str(tmp_ppm)]
        r = run_cmd(cmd)
        if r.returncode != 0 or not tmp_ppm.exists():
            return []
        data = tmp_ppm.read_bytes()
        # Parse binary P6 PPM header (magic, width, height, maxval)
        pos = 0
        tokens = []
        while len(tokens) < 4 and pos < len(data):
            while pos < len(data) and data[pos] in b" \t\r\n":
                pos += 1
            if pos < len(data) and data[pos] == ord("#"):
                while pos < len(data) and data[pos] != ord("\n"):
                    pos += 1
                continue
            start = pos
            while pos < len(data) and data[pos] not in b" \t\r\n":
                pos += 1
            tokens.append(data[start:pos])
        rgb = data[pos + 1:]
        # Quantize into 24-step buckets and pick top 6 distinct colors
        buckets = {}
        for i in range(0, len(rgb) - 2, 3):
            r8, g8, b8 = (rgb[i] // 24) * 24, (rgb[i + 1] // 24) * 24, (rgb[i + 2] // 24) * 24
            key = (r8, g8, b8)
            buckets[key] = buckets.get(key, 0) + 1
        ranked = sorted(buckets.items(), key=lambda kv: kv[1], reverse=True)
        picked = []
        for (r8, g8, b8), _ in ranked:
            if all(abs(r8 - pr) + abs(g8 - pg) + abs(b8 - pb) > 75 for pr, pg, pb in picked):
                picked.append((r8, g8, b8))
            if len(picked) >= 6:
                break
        return [f"#{r8:02x}{g8:02x}{b8:02x}" for r8, g8, b8 in picked]
    except Exception:
        return []
    finally:
        if tmp_ppm.exists():
            tmp_ppm.unlink()


def analyze_video(src: Path, out_dir: Path) -> dict:
    probe = run_cmd([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
        "-of", "json", str(src),
    ])
    meta = json.loads(probe.stdout) if probe.returncode == 0 and probe.stdout.strip() else {}
    streams = meta.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})
    dur = float(meta.get("format", {}).get("duration", 0.0) or 0.0)
    width = int(v_stream.get("width", 0) or 0)
    height = int(v_stream.get("height", 0) or 0)
    aspect = "9:16" if height > width else "16:9"

    # 1. Crisp 4x4 visual contact sheet across entire video
    contact_path = out_dir / "ref_contact_4x4.jpg"
    step = max(0.25, dur / 16.0) if dur > 0 else 1.0
    run_cmd([
        "ffmpeg", "-y", "-i", str(src),
        "-vf", f"fps=1/{step:.4f},scale=420:-1,tile=4x4:margin=6:padding=6:color=0x111111",
        "-frames:v", "1", str(contact_path),
    ])

    # 2. Four full-res close-up key stills (for inspecting character line weight, shading, captions & props)
    stills = []
    for idx, frac in enumerate([0.10, 0.34, 0.60, 0.84]):
        ts = round(max(0.1, dur * frac), 2)
        sp = out_dir / f"ref_still_{idx}.jpg"
        r = run_cmd(["ffmpeg", "-y", "-ss", str(ts), "-i", str(src), "-frames:v", "1", str(sp)])
        if r.returncode == 0 and sp.exists():
            stills.append(str(sp))

    # 3. Estimate average shot cut pace (scene-change detector over first 30s)
    cut_probe = run_cmd([
        "ffmpeg", "-i", str(src), "-t", "30",
        "-vf", "select='gt(scene,0.32)',showinfo",
        "-f", "null", "-",
    ])
    cut_times = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", cut_probe.stderr)]
    sample_dur = min(30.0, dur) if dur > 0 else 10.0
    avg_cut_sec = round(sample_dur / max(1, len(cut_times) + 1), 2)

    # 4. Extract 15-second audio sample (so agent can LISTEN via read_file!) + measure loudness
    audio_clip = out_dir / "ref_audio_15s.wav"
    mean_db, max_db = None, None
    if a_stream:
        run_cmd(["ffmpeg", "-y", "-i", str(src), "-t", "15", "-ar", "22050", "-ac", "1", str(audio_clip)])
        vol = run_cmd(["ffmpeg", "-i", str(src), "-af", "volumedetect", "-f", "null", "-"])
        m_mean = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", vol.stderr)
        m_max = re.search(r"max_volume:\s*([-\d.]+)\s*dB", vol.stderr)
        mean_db = float(m_mean.group(1)) if m_mean else None
        max_db = float(m_max.group(1)) if m_max else None

    palette = extract_palette_ffmpeg(src, is_video=True)
    return {
        "kind": "video",
        "source": str(src),
        "format": aspect,
        "width": width,
        "height": height,
        "fps": v_stream.get("r_frame_rate", ""),
        "duration_sec": round(dur, 2),
        "detected_cuts_first_30s": len(cut_times),
        "avg_seconds_per_cut": avg_cut_sec,
        "dominant_palette": palette,
        "audio": {
            "present": bool(a_stream),
            "sample_wav": str(audio_clip) if audio_clip.exists() else "",
            "mean_volume_db": mean_db,
            "max_volume_db": max_db,
        },
        "artifacts": {
            "contact_sheet": str(contact_path) if contact_path.exists() else "",
            "stills": stills,
        },
        "next_step": "Inspect contact_sheet, stills, and audio.sample_wav via read_file to lock the 6-Pillar V4 Style Card.",
    }


def analyze_image(src: Path, out_dir: Path) -> dict:
    probe = run_cmd([
        "ffprobe", "-v", "error",
        "-show_entries", "stream=width,height",
        "-of", "json", str(src),
    ])
    meta = json.loads(probe.stdout) if probe.returncode == 0 and probe.stdout.strip() else {}
    st = (meta.get("streams") or [{}])[0]
    w, h = int(st.get("width", 0) or 0), int(st.get("height", 0) or 0)
    palette = extract_palette_ffmpeg(src, is_video=False)
    return {
        "kind": "image",
        "source": str(src),
        "width": w,
        "height": h,
        "dominant_palette": palette,
        "next_step": "Inspect source image via read_file, extract the 360-degree character spec, and verify with drawTurnaround.",
    }


def main():
    parser = argparse.ArgumentParser(description="GrabityMan V4 Reference Image/Video Dissector")
    parser.add_argument("--input", required=True, help="Path to user reference image or video file")
    parser.add_argument("--out-dir", required=True, help="Output directory for extracted stills, contact sheet & audio clip")
    args = parser.parse_args()

    src = Path(args.input).expanduser().resolve()
    if not src.exists():
        print(json.dumps({"error": f"Input file not found: {src}"}))
        sys.exit(1)

    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    ext = src.suffix.lower()

    if ext in IMAGE_EXTS:
        report = analyze_image(src, out_dir)
    elif ext in VIDEO_EXTS:
        report = analyze_video(src, out_dir)
    else:
        # Fallback probe via ffprobe
        report = analyze_video(src, out_dir)

    report_path = out_dir / "reference_dna.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
GrabityMan TURBO Parallel Studio Audio Master Pipeline (Zero Quality Loss).
Optimizations:
  - Smart incremental line caching (hashes text + speaker + instruct + engine -> skips unchanged TTS/Rhubarb!)
  - Multi-threaded ThreadPoolExecutor for parallel FFmpeg voice polishing & Rhubarb lip-sync (4x-6x faster!)
  - Cached procedural Foley SFX bank (skip regenerating unchanged WAVs)
  - Full WhisperX forced alignment (with clean proportional fallback) + sidechain-ducked BGM + -16.8 LUFS master
"""
import argparse
import concurrent.futures
import gc
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import wave
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from voice_engine import create_voice_engine, get_grabityman_home


def find_rhubarb(home: Path) -> Optional[Path]:
    exe = "rhubarb.exe" if platform.system() == "Windows" else "rhubarb"
    hits = list((home / "tools" / "rhubarb").rglob(exe)) if (home / "tools" / "rhubarb").exists() else []
    if hits:
        return hits[0]
    w = shutil.which("rhubarb")
    return Path(w) if w else None


def ffprobe_duration(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def write_wav_mono(path: Path, samples: np.ndarray, sr: int = 44100):
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(samples, -0.98, 0.98) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def generate_studio_sfx_pack(sfx_dir: Path) -> Dict[str, Path]:
    """Generate (or reuse cached) crisp procedural studio foley SFX (zero network dependency)."""
    sr = 44100
    rng = np.random.default_rng(4242)
    files = {}

    def ensure(name: str, builder):
        p = sfx_dir / f"{name}.wav"
        if not p.exists() or p.stat().st_size < 256:
            write_wav_mono(p, builder(), sr)
        files[name] = p

    ensure("whoosh", lambda: (
        lambda t: np.tanh((rng.normal(0, 1.0, len(t)) * 0.35 + np.sin(2 * np.pi * (140 + 480 * np.sin(np.pi * t / 0.42)) * t) * 0.45) * (np.sin(np.pi * t / 0.42) ** 1.4) * 1.4) * 0.68
    )(np.linspace(0, 0.42, int(sr * 0.42), endpoint=False)))

    ensure("whip_pan", lambda: (
        lambda t: np.tanh((rng.normal(0, 0.4, len(t)) + np.sin(2 * np.pi * (240 + 900 * t / 0.22) * t) * 0.5) * np.sin(np.pi * t / 0.22)) * 0.72
    )(np.linspace(0, 0.22, int(sr * 0.22), endpoint=False)))

    ensure("pop", lambda: (
        lambda t: np.sin(2 * np.pi * np.cumsum((780 * np.exp(-t * 18) + 160) / sr)) * np.exp(-t * 22) * 0.78
    )(np.linspace(0, 0.14, int(sr * 0.14), endpoint=False)))

    ensure("ding", lambda: (
        lambda t: (np.sin(2 * np.pi * 1318.5 * t) + 0.45 * np.sin(2 * np.pi * 2637.0 * t)) * np.exp(-t * 5.2) * 0.65
    )(np.linspace(0, 0.75, int(sr * 0.75), endpoint=False)))

    ensure("footstep", lambda: (
        lambda t: np.tanh((np.sin(2 * np.pi * 115 * t) * 0.75 + rng.normal(0, 0.22, len(t))) * np.exp(-t * 42) * 1.9) * 0.65
    )(np.linspace(0, 0.14, int(sr * 0.14), endpoint=False)))

    ensure("thud", lambda: (
        lambda t: np.tanh(np.sin(2 * np.pi * np.cumsum((145 * np.exp(-t * 14) + 38) / sr)) * np.exp(-t * 10) * 1.8) * 0.80
    )(np.linspace(0, 0.32, int(sr * 0.32), endpoint=False)))

    ensure("braam", lambda: (
        lambda t: np.tanh(sum(np.sin(2 * np.pi * f * t) / (i + 1) for i, f in enumerate([55.0, 110.0, 165.0, 220.0, 277.2])) * 1.6) * np.minimum(1.0, t / 0.06) * np.exp(-np.maximum(0.0, t - 0.18) * 2.1) * 0.72
    )(np.linspace(0, 1.35, int(sr * 1.35), endpoint=False)))

    ensure("sparkle", lambda: (
        lambda t: sum(np.sin(2 * np.pi * f * t) / 4.0 for f in [523.25, 659.25, 783.99, 1046.5]) * np.minimum(1.0, t / 0.05) * np.exp(-t * 3.2) * 0.68
    )(np.linspace(0, 0.90, int(sr * 0.90), endpoint=False)))

    return files


def polish_voice_wav(in_wav: Path, out_wav: Path, is_narrator: bool = False):
    """Apply crisp broadcast presence EQ + loudness normalization via FFmpeg."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    af = (
        "highpass=f=78,equalizer=f=175:t=q:w=1.1:g=2.0,equalizer=f=3200:t=q:w=1.3:g=2.6,"
        "loudnorm=I=-15.2:TP=-1.5:LRA=8"
        if is_narrator
        else "highpass=f=85,equalizer=f=2900:t=q:w=1.2:g=2.0,loudnorm=I=-15.8:TP=-1.5:LRA=9"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(in_wav), "-af", af, "-ar", "44100", "-ac", "1", str(out_wav)],
        capture_output=True, check=True,
    )


def run_rhubarb(rhubarb_exe: Optional[Path], wav_path: Path, dialog_text: str, out_json: Path) -> List[dict]:
    if not rhubarb_exe:
        return [{"start": 0.0, "end": ffprobe_duration(wav_path), "value": "B"}]
    txt_file = out_json.with_suffix(".txt")
    txt_file.write_text(dialog_text, encoding="utf-8")
    try:
        subprocess.run(
            [str(rhubarb_exe), "-f", "json", "-d", str(txt_file), "-o", str(out_json), str(wav_path)],
            capture_output=True, text=True, check=True,
        )
        data = json.loads(out_json.read_text(encoding="utf-8"))
        return data.get("mouthCues", [])
    except Exception:
        return [{"start": 0.0, "end": ffprobe_duration(wav_path), "value": "B"}]
    finally:
        if txt_file.exists():
            txt_file.unlink()


def compute_word_timings(lines_meta: List[dict], voice_track_wav: Path, use_whisperx: bool = True) -> List[dict]:
    """Force-align words via WhisperX when available; fall back cleanly to weighted proportional timing."""
    if use_whisperx:
        try:
            import torch
            import whisperx

            device = "cuda" if torch.cuda.is_available() else "cpu"
            audio = whisperx.load_audio(str(voice_track_wav))
            align_model, metadata = whisperx.load_align_model(language_code="en", device=device)
            segments = [{"text": m["text"], "start": m["start"], "end": m["end"]} for m in lines_meta]
            aligned = whisperx.align(segments, align_model, metadata, audio, device, return_char_alignments=False)
            words = []
            for seg in aligned.get("segments", []):
                for w in seg.get("words", []):
                    if "start" in w and "end" in w:
                        words.append({"word": w["word"], "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3)})
            del align_model
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            if words:
                return words
        except Exception as e:
            print(f"[Notice] WhisperX alignment skipped ({e}); using clean proportional word timings.")

    words = []
    for m in lines_meta:
        toks = [t for t in m["text"].split() if t.strip()]
        if not toks:
            continue
        weights = [max(2, len(t)) for t in toks]
        total_w = float(sum(weights))
        cur = m["start"]
        dur = max(0.15, m["end"] - m["start"])
        for tok, wt in zip(toks, weights):
            span = dur * (wt / total_w)
            words.append({"word": tok, "start": round(cur, 3), "end": round(cur + span, 3)})
            cur += span
    return words


def line_signature(line: dict, engine_choice: str, language: str) -> str:
    payload = json.dumps({
        "text": line["text"],
        "speaker": line.get("speaker", "narrator"),
        "tts_speaker": line.get("tts_speaker", "aiden" if line.get("speaker") == "narrator" else "ryan"),
        "instruct": line.get("instruct", "Lively, clear expressive storyteller"),
        "engine": engine_choice,
        "language": language,
    }, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def build_audio_master(
    script_path: Path,
    out_dir: Path,
    engine_choice: str = "auto",
    bgm_path: Optional[Path] = None,
    use_cache: bool = True,
    skip_rhubarb: bool = False,
):
    home = get_grabityman_home()
    spec = json.loads(script_path.read_text(encoding="utf-8-sig"))
    language = spec.get("language", "English")
    raw_dir = out_dir / "raw_tts"
    proc_dir = out_dir / "processed"
    sfx_dir = out_dir / "sfx"
    for d in (raw_dir, proc_dir, sfx_dir):
        d.mkdir(parents=True, exist_ok=True)

    lines = spec.get("lines", [])
    if not lines:
        raise ValueError("script JSON must contain a non-empty 'lines' array.")

    # 1. Smart incremental cache check — synthesize ONLY new or modified voice lines!
    cache_file = raw_dir / ".line_cache.json"
    cache_map = json.loads(cache_file.read_text(encoding="utf-8")) if (use_cache and cache_file.exists()) else {}
    pending_tts = []
    cached_ids = set()

    for line in lines:
        lid = line["id"]
        sig = line_signature(line, engine_choice, language)
        raw_wav = raw_dir / f"{lid}.wav"
        if use_cache and cache_map.get(lid) == sig and raw_wav.exists() and raw_wav.stat().st_size > 1024:
            cached_ids.add(lid)
        else:
            pending_tts.append((
                line["text"],
                line.get("tts_speaker", "aiden" if line.get("speaker") == "narrator" else "ryan"),
                line.get("instruct", "Lively, clear expressive storyteller"),
                raw_wav,
            ))
            cache_map[lid] = sig

    if pending_tts:
        eng = create_voice_engine(engine_choice, home=home)
        try:
            eng.synthesize_batch(pending_tts, language=language)
        finally:
            eng.unload()
        cache_file.write_text(json.dumps(cache_map, indent=2), encoding="utf-8")
    else:
        print(f"[Turbo Cache] Reused all {len(lines)} cached voice lines (0s TTS time!).")

    # 2. Parallel FFmpeg voice polish + optional Rhubarb lip-sync across CPU cores (4x-6x faster!)
    rhubarb_exe = None if skip_rhubarb else find_rhubarb(home)

    def process_one_line(line: dict) -> dict:
        lid = line["id"]
        raw_wav = raw_dir / f"{lid}.wav"
        pol_wav = proc_dir / f"{lid}.wav"
        vis_json = proc_dir / f"{lid}_visemes.json"
        if lid in cached_ids and pol_wav.exists() and (skip_rhubarb or vis_json.exists()):
            mouth_cues = (
                json.loads(vis_json.read_text(encoding="utf-8")).get("mouthCues", [])
                if vis_json.exists() else []
            )
            dur = ffprobe_duration(pol_wav)
        else:
            polish_voice_wav(raw_wav, pol_wav, is_narrator=(line.get("speaker") == "narrator"))
            dur = ffprobe_duration(pol_wav)
            mouth_cues = [] if skip_rhubarb else run_rhubarb(rhubarb_exe, pol_wav, line["text"], vis_json)
        return {"line": line, "pol_wav": pol_wav, "dur": dur, "mouthCues": mouth_cues}

    workers = max(1, min(8, os.cpu_count() or 4, len(lines)))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        processed_results = list(pool.map(process_one_line, lines))

    # Assemble deterministic sequential timeline from parallel results
    cursor = float(spec.get("lead_in", 0.20))
    timeline_lines = []
    voice_inputs = []
    voice_delays = []

    for res in processed_results:
        line = res["line"]
        dur = res["dur"]
        start_t = round(cursor, 3)
        end_t = round(cursor + dur, 3)
        timeline_lines.append({
            "id": line["id"],
            "speaker": line.get("speaker", "narrator"),
            "text": line["text"],
            "start": start_t,
            "end": end_t,
            "duration": round(dur, 3),
            "mouthCues": res["mouthCues"],
        })
        voice_inputs.append(res["pol_wav"])
        voice_delays.append(int(start_t * 1000))
        cursor += dur + float(line.get("gap_after", 0.22))

    total_dur = round(cursor + float(spec.get("tail_out", 0.50)), 3)

    # Assemble single dry voice track via FFmpeg amix
    voice_track = out_dir / "voice_track.wav"
    cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono:d={total_dur}"]
    for p in voice_inputs:
        cmd.extend(["-i", str(p)])
    filters = []
    mix_labels = ["[0:a]"]
    for idx, delay_ms in enumerate(voice_delays, start=1):
        filters.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms}[v{idx}]")
        mix_labels.append(f"[v{idx}]")
    filters.append(f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0[vout]")
    cmd.extend(["-filter_complex", ";".join(filters), "-map", "[vout]", "-ar", "44100", "-ac", "2", str(voice_track)])
    subprocess.run(cmd, capture_output=True, check=True)

    # 3. Cached Word-level alignment (skips slow WhisperX CUDA reload on SFX/BGM remixes!)
    align_cache_path = out_dir / ".whisperx_cache.json"
    align_sig = hashlib.sha256(
        json.dumps([{"id": m["id"], "text": m["text"], "start": m["start"], "end": m["end"]} for m in timeline_lines], sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]
    words = None
    if use_cache and align_cache_path.exists():
        try:
            ac = json.loads(align_cache_path.read_text(encoding="utf-8"))
            if ac.get("sig") == align_sig and ac.get("words"):
                words = ac["words"]
                print(f"[Turbo Cache] Reused WhisperX word timings ({len(words)} words, 0s align time!).")
        except Exception:
            words = None
    if not words:
        words = compute_word_timings(timeline_lines, voice_track, use_whisperx=True)
        try:
            align_cache_path.write_text(json.dumps({"sig": align_sig, "words": words}), encoding="utf-8")
        except Exception:
            pass

    # 4. Cached Foley SFX pack + timed SFX layer
    sfx_bank = generate_studio_sfx_pack(sfx_dir)
    sfx_cues = spec.get("sfx_cues", [])
    sfx_track = out_dir / "sfx_track.wav"
    cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo:d={total_dur}"]
    s_filters = []
    s_labels = ["[0:a]"]
    s_idx = 1
    for cue in sfx_cues:
        src = Path(cue["file"]) if "file" in cue and Path(cue["file"]).exists() else sfx_bank.get(cue.get("type", "whoosh"))
        if not src or not src.exists():
            continue
        cmd.extend(["-i", str(src)])
        delay_ms = max(0, int(float(cue.get("time", 0.0)) * 1000))
        vol = float(cue.get("volume", 0.45))
        pitch = float(cue.get("pitch", 1.0))
        rate_filter = f"asetrate=44100*{pitch:.3f},aresample=44100," if abs(pitch - 1.0) > 0.01 else ""
        s_filters.append(f"[{s_idx}:a]{rate_filter}volume={vol:.3f},adelay={delay_ms}|{delay_ms}[s{s_idx}]")
        s_labels.append(f"[s{s_idx}]")
        s_idx += 1

    if len(s_labels) > 1:
        s_filters.append(f"{''.join(s_labels)}amix=inputs={len(s_labels)}:duration=first:normalize=0[sout]")
        cmd.extend(["-filter_complex", ";".join(s_filters), "-map", "[sout]", "-ar", "44100", "-ac", "2", str(sfx_track)])
    else:
        cmd.extend(["-ar", "44100", "-ac", "2", str(sfx_track)])
    subprocess.run(cmd, capture_output=True, check=True)

    # 5. Final Broadcast Mix (Voice + SFX + optional Sidechain-Ducked BGM -> -16.8 LUFS punchy social master)
    master_wav = out_dir / "audio_master.wav"
    if bgm_path and bgm_path.exists():
        fc = (
            f"[0:a]asplit=2[v_mix][v_sc];"
            f"[2:a]aloop=loop=-1:size=2e9,atrim=0:{total_dur},volume=0.28,afade=t=in:st=0:d=0.45,afade=t=out:st={max(0,total_dur-0.8):.2f}:d=0.8[bgm];"
            f"[bgm][v_sc]sidechaincompress=threshold=0.025:ratio=6.0:attack=14:release=220[bgm_duck];"
            f"[v_mix][1:a][bgm_duck]amix=inputs=3:duration=first:normalize=0,"
            f"loudnorm=I=-16.8:TP=-1.8:LRA=10,alimiter=limit=0.86:attack=4:release=45:level=false[master]"
        )
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(voice_track), "-i", str(sfx_track), "-i", str(bgm_path),
             "-filter_complex", fc, "-map", "[master]", "-ar", "44100", "-ac", "2", str(master_wav)],
            capture_output=True, check=True,
        )
    else:
        fc = (
            "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,"
            "loudnorm=I=-16.8:TP=-1.8:LRA=10,alimiter=limit=0.86:attack=4:release=45:level=false[master]"
        )
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(voice_track), "-i", str(sfx_track),
             "-filter_complex", fc, "-map", "[master]", "-ar", "44100", "-ac", "2", str(master_wav)],
            capture_output=True, check=True,
        )

    timeline = {
        "duration": total_dur,
        "master_wav": str(master_wav),
        "lines": timeline_lines,
        "words": words,
        "sfx_count": len(sfx_cues),
        "cached_lines": len(cached_ids),
    }
    (out_dir / "audio_timeline.json").write_text(json.dumps(timeline, indent=2), encoding="utf-8")

    # Auto-export ES module timeline_data.js so index.html imports timings in 1 line (zero JSON paste-in tokens!)
    js_payload = json.dumps({
        "duration": total_dur,
        "lines": timeline_lines,
        "words": words,
    }, separators=(",", ":"))
    timeline_js = (
        f"export const TIMELINE = {js_payload};\n"
        "export function sampleTimeline(t, speaker = null) {\n"
        "  for (const ln of TIMELINE.lines) {\n"
        "    if (speaker && ln.speaker !== speaker) continue;\n"
        "    if (t >= ln.start - 0.04 && t <= ln.end + 0.14) {\n"
        "      const rel = t - ln.start;\n"
        "      let viseme = 'X';\n"
        "      for (const c of (ln.mouthCues || [])) {\n"
        "        if (rel >= c.start && rel <= c.end) { viseme = c.value; break; }\n"
        "      }\n"
        "      return { line: ln, viseme };\n"
        "    }\n"
        "  }\n"
        "  return { line: null, viseme: 'X' };\n"
        "}\n"
    )
    (out_dir / "timeline_data.js").write_text(timeline_js, encoding="utf-8")
    total_f30 = max(30, int(round(total_dur * 30.0)))
    print(f"Audio master ready: {master_wav} ({total_dur:.2f}s / {total_f30}f@30fps, {len(timeline_lines)} lines, {len(words)} words, {len(cached_ids)} cached) + timeline_data.js")
    print("CUE_SUMMARY (30fps):")
    for m in timeline_lines:
        sf, ef = int(round(m["start"] * 30.0)), int(round(m["end"] * 30.0))
        print(f"  {m['id']}: f{sf}-f{ef} ({m['start']:.2f}-{m['end']:.2f}s) | {m['text'][:72]}")


def main():
    parser = argparse.ArgumentParser(description="GrabityMan Turbo Parallel Studio Audio Master Builder")
    parser.add_argument("--script", required=True, help="Path to episode script JSON")
    parser.add_argument("--out-dir", required=True, help="Output directory for audio master & timeline")
    parser.add_argument("--engine", default="auto", choices=["auto", "qwen_custom", "kokoro"])
    parser.add_argument("--bgm", default=None, help="Optional royalty-free BGM file to sidechain-duck")
    parser.add_argument("--no-cache", action="store_true", help="Force regenerate all voice lines & lip-sync")
    parser.add_argument("--skip-rhubarb", action="store_true", help="Skip Rhubarb mouth visemes (faster for narrator-only V5!)")
    args = parser.parse_args()

    build_audio_master(
        script_path=Path(args.script),
        out_dir=Path(args.out_dir),
        engine_choice=args.engine,
        bgm_path=Path(args.bgm) if args.bgm else None,
        use_cache=not args.no_cache,
        skip_rhubarb=bool(args.skip_rhubarb),
    )


if __name__ == "__main__":
    main()

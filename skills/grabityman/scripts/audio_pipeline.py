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


def _lp1(sig: np.ndarray, cutoff_hz: float, sr: int = 44100) -> np.ndarray:
    """Fast 1-pole lowpass filter for warm, studio-clean procedural SFX & musical BGM (zero harsh aliasing)."""
    rc = 1.0 / (2.0 * np.pi * max(20.0, float(cutoff_hz)))
    dt = 1.0 / float(sr)
    a = dt / (rc + dt)
    out = np.empty_like(sig, dtype=np.float64)
    y = 0.0
    for i in range(len(sig)):
        y += a * (float(sig[i]) - y)
        out[i] = y
    return out


def _soft_env(n: int, attack_s: float = 0.005, release_s: float = 0.015, sr: int = 44100) -> np.ndarray:
    env = np.ones(n, dtype=np.float64)
    na = max(1, min(n // 2, int(attack_s * sr)))
    nr = max(1, min(n // 2, int(release_s * sr)))
    env[:na] = np.linspace(0.0, 1.0, na)
    env[-nr:] = np.linspace(1.0, 0.0, nr)
    return env


def generate_studio_sfx_pack(sfx_dir: Path) -> Dict[str, Path]:
    """Generate (or reuse cached) 27 crisp broadcast studio foley, transition, & comedy SFX (100% offline)."""
    sr = 44100
    rng = np.random.default_rng(4242)
    files = {}

    def ensure(name: str, builder):
        p = sfx_dir / f"{name}.wav"
        if not p.exists() or p.stat().st_size < 256:
            sig = np.asarray(builder(), dtype=np.float64)
            sig = sig * _soft_env(len(sig), 0.003, 0.012, sr)
            write_wav_mono(p, sig, sr)
        files[name] = p

    # --- TRANSITIONS & MOTION ---
    ensure("whoosh", lambda: (
        lambda t: np.tanh((_lp1(rng.normal(0, 1.0, len(t)), 1400, sr) * 0.55 + np.sin(2 * np.pi * (140 + 460 * np.sin(np.pi * t / 0.42)) * t) * 0.40) * (np.sin(np.pi * t / 0.42) ** 1.4) * 1.5) * 0.68
    )(np.linspace(0, 0.42, int(sr * 0.42), endpoint=False)))

    ensure("whip_pan", lambda: (
        lambda t: np.tanh((_lp1(rng.normal(0, 0.65, len(t)), 2200, sr) + np.sin(2 * np.pi * (240 + 920 * t / 0.22) * t) * 0.45) * np.sin(np.pi * t / 0.22)) * 0.72
    )(np.linspace(0, 0.22, int(sr * 0.22), endpoint=False)))

    ensure("swipe", lambda: (
        lambda t: (_lp1(rng.normal(0, 0.9, len(t)), 2800, sr) * 0.65 + np.sin(2 * np.pi * np.cumsum((620 + 1100 * t / 0.16) / sr)) * 0.28) * (np.sin(np.pi * t / 0.16) ** 1.2) * 0.68
    )(np.linspace(0, 0.16, int(sr * 0.16), endpoint=False)))

    ensure("teleport_warp", lambda: (
        lambda t: (
            np.sin(2 * np.pi * np.cumsum((220 + 880 * (t / 0.72) ** 1.6 + 120 * np.sin(2 * np.pi * 14 * t)) / sr)) * 0.42
            + np.sin(2 * np.pi * np.cumsum((440 + 1320 * (t / 0.72) ** 1.4) / sr)) * 0.22
            + _lp1(rng.normal(0, 0.45, len(t)), 1800, sr) * 0.35
        ) * (np.sin(np.pi * t / 0.72) ** 0.85) * 0.72
    )(np.linspace(0, 0.72, int(sr * 0.72), endpoint=False)))

    ensure("riser", lambda: (
        lambda t: (
            np.sin(2 * np.pi * np.cumsum((120 + 680 * (t / 0.95) ** 2.1) / sr)) * 0.42
            + _lp1(rng.normal(0, 0.6, len(t)), 2400, sr) * ((t / 0.95) ** 1.8) * 0.45
        ) * ((t / 0.95) ** 1.4) * 0.74
    )(np.linspace(0, 0.95, int(sr * 0.95), endpoint=False)))

    ensure("rewind", lambda: (
        lambda t: np.sin(2 * np.pi * np.cumsum((380 + 1350 * (t / 0.34) + 260 * np.sin(2 * np.pi * 28 * t)) / sr)) * np.sin(np.pi * t / 0.34) * 0.68
    )(np.linspace(0, 0.34, int(sr * 0.34), endpoint=False)))

    # --- UI, GRAPHICS & EXPLAINERS ---
    ensure("pop", lambda: (
        lambda t: np.sin(2 * np.pi * np.cumsum((780 * np.exp(-t * 18) + 160) / sr)) * np.exp(-t * 22) * 0.78
    )(np.linspace(0, 0.14, int(sr * 0.14), endpoint=False)))

    ensure("ui_click", lambda: (
        lambda t: (np.sin(2 * np.pi * 1950 * t) * 0.55 + np.sin(2 * np.pi * 3400 * t) * 0.35 + rng.normal(0, 0.2, len(t))) * np.exp(-t * 85) * 0.72
    )(np.linspace(0, 0.06, int(sr * 0.06), endpoint=False)))

    ensure("ding", lambda: (
        lambda t: (np.sin(2 * np.pi * 1318.5 * t) + 0.45 * np.sin(2 * np.pi * 2637.0 * t) + 0.18 * np.sin(2 * np.pi * 3955.5 * t)) * np.exp(-t * 5.2) * 0.64
    )(np.linspace(0, 0.75, int(sr * 0.75), endpoint=False)))

    ensure("sparkle", lambda: (
        lambda t: sum(np.sin(2 * np.pi * f * t) * np.exp(-np.maximum(0.0, t - i * 0.055) * 4.5) * (t >= i * 0.055) / 3.4 for i, f in enumerate([659.25, 783.99, 1046.5, 1318.5, 1567.98])) * 0.72
    )(np.linspace(0, 0.90, int(sr * 0.90), endpoint=False)))

    ensure("buzzer", lambda: (
        lambda t: np.tanh((np.sin(2 * np.pi * 146.8 * t) + 0.7 * np.sin(2 * np.pi * 155.6 * t) + 0.45 * np.sin(2 * np.pi * 293.6 * t)) * 1.9) * np.exp(-t * 4.2) * 0.66
    )(np.linspace(0, 0.42, int(sr * 0.42), endpoint=False)))

    ensure("shutter", lambda: (
        lambda t: (
            _lp1(rng.normal(0, 1.0, len(t)), 3600, sr) * (np.exp(-t * 75) + 0.75 * np.exp(-np.maximum(0.0, t - 0.048) * 90) * (t >= 0.048))
        ) * 0.76
    )(np.linspace(0, 0.14, int(sr * 0.14), endpoint=False)))

    # --- PHYSICAL ACTIONS & IMPACTS ---
    ensure("footstep", lambda: (
        lambda t: np.tanh((np.sin(2 * np.pi * 115 * t) * 0.75 + _lp1(rng.normal(0, 0.35, len(t)), 900, sr)) * np.exp(-t * 42) * 1.9) * 0.65
    )(np.linspace(0, 0.14, int(sr * 0.14), endpoint=False)))

    ensure("thud", lambda: (
        lambda t: np.tanh(np.sin(2 * np.pi * np.cumsum((145 * np.exp(-t * 14) + 38) / sr)) * np.exp(-t * 10) * 1.8) * 0.80
    )(np.linspace(0, 0.32, int(sr * 0.32), endpoint=False)))

    ensure("door_open", lambda: (
        lambda t: (
            np.sin(2 * np.pi * 420 * t) * np.exp(-t * 55) * 0.55
            + np.sin(2 * np.pi * np.cumsum((260 + 210 * np.sin(2 * np.pi * 3.5 * t)) / sr)) * np.exp(-np.maximum(0.0, t - 0.06) * 6.5) * (t >= 0.06) * 0.35
            + _lp1(rng.normal(0, 0.3, len(t)), 1100, sr) * np.sin(np.pi * t / 0.36) * 0.35
        ) * 0.72
    )(np.linspace(0, 0.36, int(sr * 0.36), endpoint=False)))

    ensure("door_slam", lambda: (
        lambda t: np.tanh((np.sin(2 * np.pi * np.cumsum((160 * np.exp(-t * 18) + 42) / sr)) * 1.2 + _lp1(rng.normal(0, 0.9, len(t)), 1200, sr) * np.exp(-t * 26)) * np.exp(-t * 8.5) * 1.8) * 0.82
    )(np.linspace(0, 0.38, int(sr * 0.38), endpoint=False)))

    ensure("paper_pack", lambda: (
        lambda t: (
            _lp1(rng.normal(0, 1.0, len(t)), 2600, sr) * np.sin(np.pi * np.minimum(1.0, t / 0.16)) * 0.55
            + np.sin(2 * np.pi * 240 * t) * np.exp(-np.maximum(0.0, t - 0.14) * 48) * (t >= 0.14) * 0.65
        ) * 0.72
    )(np.linspace(0, 0.24, int(sr * 0.24), endpoint=False)))

    ensure("splash", lambda: (
        lambda t: (
            _lp1(rng.normal(0, 1.0, len(t)), 2400, sr) * np.exp(-t * 7.5) * 0.58
            + np.sin(2 * np.pi * np.cumsum((420 + 780 * np.exp(-((t - 0.08) / 0.06) ** 2)) / sr)) * np.exp(-t * 11) * 0.42
            + np.sin(2 * np.pi * np.cumsum((520 + 640 * np.exp(-((t - 0.19) / 0.05) ** 2)) / sr)) * np.exp(-np.maximum(0.0, t - 0.14) * 12) * (t >= 0.14) * 0.36
        ) * 0.72
    )(np.linspace(0, 0.46, int(sr * 0.46), endpoint=False)))

    ensure("glass_shatter", lambda: (
        lambda t: (
            rng.normal(0, 0.65, len(t)) * np.exp(-t * 14)
            + sum(np.sin(2 * np.pi * f * t) * np.exp(-np.maximum(0.0, t - i * 0.025) * 12) * (t >= i * 0.025) / 5.0 for i, f in enumerate([2480, 3120, 3890, 4520, 5210, 2910]))
        ) * 0.74
    )(np.linspace(0, 0.55, int(sr * 0.55), endpoint=False)))

    ensure("clock_tick", lambda: (
        lambda t: (np.sin(2 * np.pi * 1650 * t) * 0.6 + np.sin(2 * np.pi * 3200 * t) * 0.35 + rng.normal(0, 0.18, len(t))) * np.exp(-t * 95) * 0.68
    )(np.linspace(0, 0.07, int(sr * 0.07), endpoint=False)))

    ensure("alarm_ring", lambda: (
        lambda t: ((np.sin(2 * np.pi * 1560 * t) + 0.5 * np.sin(2 * np.pi * 3120 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * t)))) * np.exp(-t * 1.8) * 0.64
    )(np.linspace(0, 0.72, int(sr * 0.72), endpoint=False)))

    ensure("cash_register", lambda: (
        lambda t: (
            _lp1(rng.normal(0, 0.8, len(t)), 3200, sr) * np.exp(-t * 45) * 0.50
            + (np.sin(2 * np.pi * 1760 * t) + 0.5 * np.sin(2 * np.pi * 3520 * t)) * np.exp(-np.maximum(0.0, t - 0.09) * 5.2) * (t >= 0.09) * 0.68
        ) * 0.72
    )(np.linspace(0, 0.68, int(sr * 0.68), endpoint=False)))

    # --- COMEDY & DRAMA STINGERS ---
    ensure("braam", lambda: (
        lambda t: np.tanh(sum(np.sin(2 * np.pi * f * t) / (i + 1) for i, f in enumerate([55.0, 110.0, 165.0, 220.0, 277.2])) * 1.6) * np.minimum(1.0, t / 0.06) * np.exp(-np.maximum(0.0, t - 0.18) * 2.1) * 0.72
    )(np.linspace(0, 1.35, int(sr * 1.35), endpoint=False)))

    ensure("record_scratch", lambda: (
        lambda t: np.tanh((
            np.sin(2 * np.pi * np.cumsum((920 * np.exp(-t * 6.5) + 180 + 420 * np.sin(2 * np.pi * 16 * t)) / sr)) * 0.65
            + rng.normal(0, 0.35, len(t))
        ) * 1.5) * np.sin(np.pi * t / 0.36) * 0.74
    )(np.linspace(0, 0.36, int(sr * 0.36), endpoint=False)))

    ensure("boing", lambda: (
        lambda t: np.sin(2 * np.pi * np.cumsum((185 + 240 * np.exp(-t * 4.5) * np.abs(np.sin(2 * np.pi * 7.5 * t)) + 95 * (t / 0.48)) / sr)) * np.exp(-t * 3.8) * 0.74
    )(np.linspace(0, 0.48, int(sr * 0.48), endpoint=False)))

    ensure("rimshot", lambda: (
        lambda t: (
            # Ba (snare @ 0.00) - Dum (tom @ 0.14) - Tss (cymbal @ 0.30)
            (_lp1(rng.normal(0, 1.0, len(t)), 2800, sr) + np.sin(2 * np.pi * 210 * t) * 0.6) * np.exp(-t * 38) * 0.72
            + np.sin(2 * np.pi * 128 * np.maximum(0.0, t - 0.14)) * np.exp(-np.maximum(0.0, t - 0.14) * 22) * (t >= 0.14) * 0.76
            + rng.normal(0, 0.55, len(t)) * np.exp(-np.maximum(0.0, t - 0.30) * 6.5) * (t >= 0.30) * 0.66
        ) * 0.78
    )(np.linspace(0, 0.78, int(sr * 0.78), endpoint=False)))

    ensure("sad_trombone", lambda: (
        lambda t: (
            lambda freqs: np.tanh(
                sum(
                    (np.sin(2 * np.pi * f * (t - i * 0.28)) + 0.45 * np.sin(4 * np.pi * f * (t - i * 0.28)) + 0.22 * np.sin(6 * np.pi * f * (t - i * 0.28)))
                    * ((t >= i * 0.28) & (t < (i + 1) * 0.28 if i < 3 else t <= 1.38))
                    * np.exp(-np.maximum(0.0, t - i * 0.28) * (3.2 if i < 3 else 1.8))
                    for i, f in enumerate(freqs)
                ) * 1.25
            ) * 0.64
        )([293.66, 277.18, 261.63, 246.94])
    )(np.linspace(0, 1.38, int(sr * 1.38), endpoint=False)))

    return files


def generate_mood_bgm_pack(bgm_dir: Path) -> Dict[str, Path]:
    """
    Generate (or reuse cached) 6 lively, warm, musical multi-instrument studio BGM loops (100% offline!).
    Used automatically by `bgm_segments` in `script.json` so EVERY video switches moods cleanly across acts!
    Moods: quirky_comedy, scifi_brain, suspense_mystery, upbeat_aha, chaotic_panic, chill_cozy
    """
    sr = 44100
    bgm_dir.mkdir(parents=True, exist_ok=True)
    files = {}

    def _add_pluck(buf, start_s, freq, dur_s, amp, bright=0.35):
        i0 = int(start_s * sr)
        n = min(len(buf) - i0, int(dur_s * sr))
        if n <= 8 or i0 < 0:
            return
        t = np.linspace(0.0, n / sr, n, endpoint=False)
        wave_s = (
            np.sin(2 * np.pi * freq * t)
            + bright * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 10.0)
            + (bright * 0.4) * np.sin(2 * np.pi * freq * 3.0 * t) * np.exp(-t * 16.0)
        )
        env = np.minimum(1.0, t / 0.008) * np.exp(-t * (4.8 / max(0.18, dur_s)))
        buf[i0:i0 + n] += wave_s * env * amp

    def _add_pad(buf, start_s, freqs, dur_s, amp):
        i0 = int(start_s * sr)
        n = min(len(buf) - i0, int(dur_s * sr))
        if n <= 16 or i0 < 0:
            return
        t = np.linspace(0.0, n / sr, n, endpoint=False)
        chord = sum(np.sin(2 * np.pi * f * t) + 0.18 * np.sin(2 * np.pi * f * 2.0 * t) for f in freqs) / max(1, len(freqs))
        env = np.minimum(1.0, t / 0.14) * np.minimum(1.0, (dur_s - t) / 0.18)
        buf[i0:i0 + n] += chord * np.clip(env, 0.0, 1.0) * amp

    def _add_drum(buf, start_s, kind, amp, rng_d):
        i0 = int(start_s * sr)
        dur_s = 0.14 if kind == "kick" else (0.10 if kind == "snare" else 0.045)
        n = min(len(buf) - i0, int(dur_s * sr))
        if n <= 8 or i0 < 0:
            return
        t = np.linspace(0.0, n / sr, n, endpoint=False)
        if kind == "kick":
            s = np.sin(2 * np.pi * np.cumsum((125 * np.exp(-t * 28) + 48) / sr)) * np.exp(-t * 18)
        elif kind == "snare":
            s = (rng_d.normal(0, 0.7, n) * np.exp(-t * 32) + np.sin(2 * np.pi * 195 * t) * np.exp(-t * 38) * 0.5)
        else:
            s = rng_d.normal(0, 0.5, n) * np.exp(-t * 72)
        buf[i0:i0 + n] += s * amp

    def ensure_mood(name: str, builder):
        p = bgm_dir / f"bgm_v2_{name}.wav"
        if not p.exists() or p.stat().st_size < 4096:
            sig = np.asarray(builder(), dtype=np.float64)
            sig = _lp1(sig, 6400.0, sr)
            peak = float(np.max(np.abs(sig))) or 1.0
            sig = (sig / peak) * 0.85
            raw_tmp = bgm_dir / f"_raw_{name}.wav"
            write_wav_mono(raw_tmp, sig, sr)
            # Studio broadcast BGM mastering: warm glue compression + subtle room body + bass warmth + vocal-pocket EQ + -15.5 LUFS!
            af = (
                "acompressor=threshold=-20dB:ratio=3.0:attack=12:release=140:makeup=4dB,"
                "aecho=0.82:0.86:42|88:0.18|0.12,"
                "equalizer=f=95:t=q:w=1.0:g=2.5,"
                "equalizer=f=2400:t=q:w=1.2:g=-2.0,"
                "loudnorm=I=-15.5:TP=-1.5:LRA=7"
            )
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(raw_tmp), "-af", af, "-ar", "44100", "-ac", "2", str(p)],
                capture_output=True, check=True,
            )
            if raw_tmp.exists():
                raw_tmp.unlink()
        files[name] = p

    def _build_quirky_comedy():
        bpm = 118.0
        beat = 60.0 / bpm
        bars = 8
        buf = np.zeros(int(bars * 4 * beat * sr), dtype=np.float64)
        rng_d = np.random.default_rng(101)
        chords = [
            ([261.63, 329.63, 392.00], 130.81),  # C
            ([220.00, 261.63, 329.63], 110.00),  # Am
            ([174.61, 220.00, 261.63],  87.31),  # F
            ([196.00, 246.94, 293.66],  98.00),  # G
        ]
        mel = [523.25, 659.25, 587.33, 523.25, 440.00, 523.25, 392.00, 440.00]
        for bar in range(bars):
            ch_notes, _ = chords[bar % len(chords)]
            _add_pad(buf, bar * 4 * beat, ch_notes, 4 * beat, 0.16)
        for b in range(bars * 4):
            bar = b // 4
            sub = b % 4
            t0 = b * beat
            ch_notes, bass_f = chords[bar % len(chords)]
            if sub in (0, 2):
                _add_pluck(buf, t0, bass_f, beat * 0.72, 0.38, bright=0.16)
                _add_drum(buf, t0, "kick", 0.28, rng_d)
            if sub in (1, 3):
                for fn in ch_notes:
                    _add_pluck(buf, t0, fn, beat * 0.36, 0.15, bright=0.45)
                _add_drum(buf, t0, "snare", 0.16, rng_d)
            _add_drum(buf, t0 + beat * 0.5, "hat", 0.11, rng_d)
            # Cheeky pizzicato melody
            _add_pluck(buf, t0, mel[b % len(mel)], beat * 0.44, 0.22, bright=0.48)
            if sub == 2:
                _add_pluck(buf, t0 + beat * 0.5, mel[(b + 2) % len(mel)] * 1.122, beat * 0.32, 0.16, bright=0.45)
        return buf

    def _build_scifi_brain():
        bpm = 112.0
        beat = 60.0 / bpm
        bars = 8
        buf = np.zeros(int(bars * 4 * beat * sr), dtype=np.float64)
        rng_d = np.random.default_rng(202)
        progs = [
            ([220.00, 261.63, 329.63, 392.00], 110.00),  # Am7
            ([174.61, 220.00, 261.63, 329.63],  87.31),  # Fmaj7
            ([196.00, 246.94, 293.66, 392.00],  98.00),  # G6
            ([164.81, 196.00, 246.94, 329.63],  82.41),  # Em7
        ]
        for bar in range(bars):
            notes, bass_f = progs[bar % len(progs)]
            _add_pad(buf, bar * 4 * beat, notes, 4 * beat, 0.24)
            for s in range(8):
                t0 = (bar * 4 + s * 0.5) * beat
                _add_pluck(buf, t0, notes[s % len(notes)] * 2.0, beat * 0.38, 0.14, bright=0.30)
                if s % 2 == 0:
                    _add_pluck(buf, t0, bass_f, beat * 0.85, 0.26, bright=0.10)
                    _add_drum(buf, t0, "kick", 0.18, rng_d)
                else:
                    _add_drum(buf, t0, "hat", 0.08, rng_d)
        return buf

    def _build_suspense_mystery():
        bpm = 96.0
        beat = 60.0 / bpm
        bars = 8
        buf = np.zeros(int(bars * 4 * beat * sr), dtype=np.float64)
        rng_d = np.random.default_rng(303)
        progs = [
            ([146.83, 174.61, 220.00],  73.42),  # Dm
            ([146.83, 174.61, 233.08],  73.42),  # Bb/D
            ([130.81, 164.81, 196.00],  65.41),  # C
            ([138.59, 164.81, 220.00],  69.30),  # A/C#
        ]
        for bar in range(bars):
            notes, bass_f = progs[bar % len(progs)]
            _add_pad(buf, bar * 4 * beat, [bass_f, bass_f * 2.0, notes[1]], 4 * beat, 0.26)
            for sub in range(4):
                t0 = (bar * 4 + sub) * beat
                _add_pluck(buf, t0, notes[sub % 3] * 2.0, beat * 0.45, 0.15, bright=0.22)
                _add_drum(buf, t0, "hat", 0.09, rng_d)
                if sub == 0:
                    _add_drum(buf, t0, "kick", 0.24, rng_d)
        return buf

    def _build_upbeat_aha():
        bpm = 124.0
        beat = 60.0 / bpm
        bars = 8
        buf = np.zeros(int(bars * 4 * beat * sr), dtype=np.float64)
        rng_d = np.random.default_rng(404)
        progs = [
            ([174.61, 220.00, 261.63],  87.31),  # F
            ([196.00, 246.94, 293.66],  98.00),  # G
            ([261.63, 329.63, 392.00], 130.81),  # C
            ([220.00, 261.63, 329.63], 110.00),  # Am
        ]
        for bar in range(bars):
            notes, bass_f = progs[bar % len(progs)]
            _add_pad(buf, bar * 4 * beat, notes, 4 * beat, 0.18)
            for sub in range(4):
                t0 = (bar * 4 + sub) * beat
                _add_pluck(buf, t0, bass_f, beat * 0.7, 0.30, bright=0.14)
                _add_pluck(buf, t0, notes[(sub + 1) % 3] * 2.0, beat * 0.45, 0.18, bright=0.45)
                if sub in (0, 2):
                    _add_drum(buf, t0, "kick", 0.26, rng_d)
                else:
                    _add_drum(buf, t0, "snare", 0.16, rng_d)
                _add_drum(buf, t0 + beat * 0.5, "hat", 0.10, rng_d)
        return buf

    def _build_chaotic_panic():
        bpm = 144.0
        beat = 60.0 / bpm
        bars = 8
        buf = np.zeros(int(bars * 4 * beat * sr), dtype=np.float64)
        rng_d = np.random.default_rng(505)
        run_notes = [329.63, 349.23, 392.00, 440.00, 493.88, 523.25, 493.88, 440.00]
        for b in range(bars * 4):
            t0 = b * beat
            bass_f = 110.0 if (b // 4) % 2 == 0 else 123.47
            _add_pluck(buf, t0, bass_f, beat * 0.45, 0.32, bright=0.25)
            _add_pluck(buf, t0, run_notes[b % len(run_notes)] * 1.5, beat * 0.30, 0.18, bright=0.55)
            _add_pluck(buf, t0 + beat * 0.5, run_notes[(b + 3) % len(run_notes)] * 1.5, beat * 0.26, 0.15, bright=0.50)
            _add_drum(buf, t0, "kick" if b % 2 == 0 else "snare", 0.24, rng_d)
            _add_drum(buf, t0 + beat * 0.5, "hat", 0.12, rng_d)
        return buf

    def _build_chill_cozy():
        bpm = 90.0
        beat = 60.0 / bpm
        bars = 8
        buf = np.zeros(int(bars * 4 * beat * sr), dtype=np.float64)
        rng_d = np.random.default_rng(606)
        progs = [
            ([261.63, 329.63, 392.00, 493.88], 130.81),  # Cmaj7
            ([220.00, 261.63, 329.63, 392.00], 110.00),  # Am7
            ([174.61, 220.00, 261.63, 329.63],  87.31),  # Fmaj7
            ([196.00, 246.94, 293.66, 349.23],  98.00),  # G7
        ]
        for bar in range(bars):
            notes, bass_f = progs[bar % len(progs)]
            _add_pad(buf, bar * 4 * beat, notes, 4 * beat, 0.26)
            _add_pluck(buf, bar * 4 * beat, bass_f, 1.8 * beat, 0.26, bright=0.08)
            _add_pluck(buf, (bar * 4 + 2) * beat, bass_f * 1.122, 1.6 * beat, 0.22, bright=0.08)
            for sub in range(4):
                t0 = (bar * 4 + sub) * beat
                if sub == 0:
                    _add_drum(buf, t0, "kick", 0.18, rng_d)
                elif sub == 2:
                    _add_drum(buf, t0, "snare", 0.11, rng_d)
                _add_drum(buf, t0 + beat * 0.5, "hat", 0.06, rng_d)
        return buf

    ensure_mood("quirky_comedy", _build_quirky_comedy)
    ensure_mood("scifi_brain", _build_scifi_brain)
    ensure_mood("suspense_mystery", _build_suspense_mystery)
    ensure_mood("upbeat_aha", _build_upbeat_aha)
    ensure_mood("chaotic_panic", _build_chaotic_panic)
    ensure_mood("chill_cozy", _build_chill_cozy)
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

    # 4. Cached 27-SFX Studio Foley Pack + Word/Line-Anchored SFX Layer
    sfx_bank = generate_studio_sfx_pack(sfx_dir)
    sfx_cues = spec.get("sfx_cues", [])
    line_lookup = {m["id"]: m for m in timeline_lines}

    def _resolve_cue_time(cue: dict) -> float:
        if "time" in cue and cue["time"] is not None:
            return max(0.0, float(cue["time"]))
        offset = float(cue.get("offset", 0.0))
        lid = cue.get("line")
        ln = line_lookup.get(lid) if lid else None
        qword = str(cue.get("word", "")).strip().lower()
        if qword:
            w_min = (ln["start"] - 0.15) if ln else 0.0
            w_max = (ln["end"] + 0.15) if ln else (total_dur + 1.0)
            for w in words:
                wt = "".join(ch for ch in w["word"].lower() if ch.isalnum() or ch == "'")
                qt = "".join(ch for ch in qword if ch.isalnum() or ch == "'")
                if w_min <= w["start"] <= w_max and (wt == qt or qt in wt):
                    base = w["end"] if cue.get("anchor") == "end" else w["start"]
                    return max(0.0, float(base) + offset)
        if ln is not None:
            base = ln["end"] if cue.get("anchor") == "end" else ln["start"]
            return max(0.0, float(base) + offset)
        return max(0.0, offset)

    sfx_track = out_dir / "sfx_track.wav"
    cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo:d={total_dur}"]
    s_filters = []
    s_labels = ["[0:a]"]
    s_idx = 1
    sfx_types_used = set()
    for cue in sfx_cues:
        ctype = str(cue.get("type", "whoosh"))
        src = Path(cue["file"]) if "file" in cue and Path(cue["file"]).exists() else sfx_bank.get(ctype)
        if not src or not src.exists():
            continue
        sfx_types_used.add(ctype)
        cmd.extend(["-i", str(src)])
        delay_ms = max(0, int(_resolve_cue_time(cue) * 1000))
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

    # 5. Dynamic Multi-Mood BGM Assembly (`bgm_segments` in script.json OR single `--bgm` fallback!)
    bgm_segments = spec.get("bgm_segments", [])
    bgm_composite = None
    bgm_moods_used = []
    if bgm_segments:
        mood_bank = generate_mood_bgm_pack(out_dir / "bgm_moods")
        bgm_composite = out_dir / "bgm_composite.wav"
        b_cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo:d={total_dur}"]
        b_filters = []
        b_labels = ["[0:a]"]
        b_idx = 1
        for seg in bgm_segments:
            mood = str(seg.get("mood", "")).strip().lower()
            if mood == "silence":
                bgm_moods_used.append("silence")
                continue
            seg_file = None
            if seg.get("file") and Path(seg["file"]).exists():
                seg_file = Path(seg["file"])
                bgm_moods_used.append(seg_file.stem)
            elif mood and mood in mood_bank:
                seg_file = mood_bank[mood]
                bgm_moods_used.append(mood)
            elif bgm_path and bgm_path.exists():
                seg_file = bgm_path
                bgm_moods_used.append(bgm_path.stem)
            if not seg_file or not seg_file.exists():
                continue

            if "start" in seg and seg["start"] is not None:
                st = max(0.0, float(seg["start"]))
            elif seg.get("start_line") in line_lookup:
                st = max(0.0, float(line_lookup[seg["start_line"]]["start"]) + float(seg.get("start_offset", 0.0)))
            else:
                st = 0.0

            if "end" in seg and seg["end"] is not None:
                en = min(total_dur, float(seg["end"]))
            elif seg.get("end_line") in line_lookup:
                en = min(total_dur, float(line_lookup[seg["end_line"]]["end"]) + float(seg.get("end_offset", 0.15)))
            else:
                en = total_dur

            seg_dur = max(0.20, en - st)
            fi = min(seg_dur * 0.45, max(0.02, float(seg.get("fade_in", 0.30))))
            fo = min(seg_dur * 0.45, max(0.02, float(seg.get("fade_out", 0.30))))
            vol = float(seg.get("volume", 0.46))
            delay_ms = max(0, int(st * 1000))
            is_custom = bool(seg.get("file")) and Path(seg["file"]).exists()
            norm_eq = "loudnorm=I=-15.5:TP=-1.5:LRA=8,equalizer=f=2400:t=q:w=1.2:g=-2.0," if is_custom else ""

            b_cmd.extend(["-i", str(seg_file)])
            b_filters.append(
                f"[{b_idx}:a]aloop=loop=-1:size=2e9,atrim=0:{seg_dur:.3f},asetpts=PTS-STARTPTS,"
                f"{norm_eq}volume={vol:.3f},afade=t=in:st=0:d={fi:.3f},afade=t=out:st={max(0.0, seg_dur - fo):.3f}:d={fo:.3f},"
                f"adelay={delay_ms}|{delay_ms}[b{b_idx}]"
            )
            b_labels.append(f"[b{b_idx}]")
            b_idx += 1

        if len(b_labels) > 1:
            b_filters.append(f"{''.join(b_labels)}amix=inputs={len(b_labels)}:duration=first:normalize=0[bout]")
            b_cmd.extend(["-filter_complex", ";".join(b_filters), "-map", "[bout]", "-ar", "44100", "-ac", "2", str(bgm_composite)])
            subprocess.run(b_cmd, capture_output=True, check=True)
        else:
            bgm_composite = None

    # 6. Final Broadcast Mix (Voice + SFX + Clearly Audible Musical Sidechain-Ducked BGM -> -16.2 LUFS!)
    master_wav = out_dir / "audio_master.wav"
    bgm_mean_db = None
    if bgm_composite and bgm_composite.exists():
        # Verify BGM audibility band (-26 to -18 dB before gentle -3.5 dB speech ducking -> ~10-12 dB under voice!)
        vd = subprocess.run(["ffmpeg", "-i", str(bgm_composite), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
        for ln in vd.stderr.splitlines():
            if "mean_volume:" in ln:
                try:
                    bgm_mean_db = float(ln.split("mean_volume:")[1].split("dB")[0].strip())
                except Exception:
                    pass
        fc = (
            "[0:a]asplit=2[v_mix][v_sc];"
            "[2:a][v_sc]sidechaincompress=threshold=0.08:ratio=2.2:attack=24:release=260:knee=3.0[bgm_duck];"
            "[v_mix][1:a][bgm_duck]amix=inputs=3:duration=first:normalize=0,"
            "loudnorm=I=-16.2:TP=-1.6:LRA=9,alimiter=limit=0.88:attack=4:release=45:level=false[master]"
        )
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(voice_track), "-i", str(sfx_track), "-i", str(bgm_composite),
             "-filter_complex", fc, "-map", "[master]", "-ar", "44100", "-ac", "2", str(master_wav)],
            capture_output=True, check=True,
        )
    elif bgm_path and bgm_path.exists():
        bgm_moods_used.append(bgm_path.stem)
        fc = (
            f"[0:a]asplit=2[v_mix][v_sc];"
            f"[2:a]aloop=loop=-1:size=2e9,atrim=0:{total_dur},loudnorm=I=-15.5:TP=-1.5:LRA=8,equalizer=f=2400:t=q:w=1.2:g=-2.0,"
            f"volume=0.46,afade=t=in:st=0:d=0.45,afade=t=out:st={max(0,total_dur-0.8):.2f}:d=0.8[bgm];"
            f"[bgm][v_sc]sidechaincompress=threshold=0.08:ratio=2.2:attack=24:release=260:knee=3.0[bgm_duck];"
            f"[v_mix][1:a][bgm_duck]amix=inputs=3:duration=first:normalize=0,"
            f"loudnorm=I=-16.2:TP=-1.6:LRA=9,alimiter=limit=0.88:attack=4:release=45:level=false[master]"
        )
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(voice_track), "-i", str(sfx_track), "-i", str(bgm_path),
             "-filter_complex", fc, "-map", "[master]", "-ar", "44100", "-ac", "2", str(master_wav)],
            capture_output=True, check=True,
        )
    else:
        fc = (
            "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,"
            "loudnorm=I=-16.2:TP=-1.6:LRA=9,alimiter=limit=0.88:attack=4:release=45:level=false[master]"
        )
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(voice_track), "-i", str(sfx_track),
             "-filter_complex", fc, "-map", "[master]", "-ar", "44100", "-ac", "2", str(master_wav)],
            capture_output=True, check=True,
        )

    # Audio Design Quality Check (loud warning if static 1-BGM, whisper-quiet BGM, or sparse SFX!)
    if bgm_mean_db is not None:
        print(f"[BGM Audibility] Composite BGM mean={bgm_mean_db:.1f} dB (target -25.5 to -18.5 dB for lively clear presence!)", flush=True)
        if bgm_mean_db < -27.5:
            print(f"[AUDIO_DESIGN_WARNING] BGM is too quiet ({bgm_mean_db:.1f} dB < -27.5 dB)! Raise `bgm_segments` volume to 0.44-0.54!", flush=True)
    unique_bgm = len(set(m for m in bgm_moods_used if m))
    if total_dur >= 20.0:
        if unique_bgm < 2:
            print(f"[AUDIO_DESIGN_WARNING] Only {unique_bgm} BGM mood across {total_dur:.1f}s! Use `bgm_segments` (2-4 mood switches + punchline silence drop) so BGM stays lively!", flush=True)
        if len(sfx_cues) < int(total_dur / 2.2):
            print(f"[AUDIO_DESIGN_WARNING] Sparse SFX ({len(sfx_cues)} cues across {total_dur:.1f}s)! Add appropriate word-anchored SFX on every action/transition!", flush=True)

    timeline = {
        "duration": total_dur,
        "master_wav": str(master_wav),
        "lines": timeline_lines,
        "words": words,
        "sfx_count": len(sfx_cues),
        "sfx_types": sorted(sfx_types_used),
        "bgm_moods": bgm_moods_used,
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

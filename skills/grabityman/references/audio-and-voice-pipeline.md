# GrabityMan — Two-Tier Voice, Lip-Sync, Foley SFX & Broadcast Audio Pipeline

> **Zero Network Calls at Render Time:** All speech synthesis, lip-sync extraction, forced word alignment, foley SFX generation, and BGM mixing run **100% locally offline** via `scripts/audio_pipeline.py` and `scripts/voice_engine.py`. Never download BGM over `urllib` mid-pipeline.

---

## 1. Two-Tier Local Voice Stack

| Stage | Full Studio Tier (`~10 GB`, NVIDIA GPU) | Lite Laptop Tier (`~1.5 GB`, CPU / Any OS) |
|---|---|---|
| **Primary Voiceover** | **Qwen3-TTS 1.7B CustomVoice** (`bfloat16` + `sdpa`, expressive per-line acting `instruct`) | **Kokoro ONNX v1.0** (`am_michael`, `am_adam`, `af_bella`, `af_heart`, `bm_george`) |
| **Voice Cloning (Opt.)** | **Qwen3-TTS 1.7B Base** (`models/qwen3-tts-1.7b-base`) | Kokoro speaker presets |
| **Lip Sync** | **Rhubarb Lip Sync v1.13.0** (`A–H`, `X` visemes) | **Rhubarb Lip Sync v1.13.0** (`A–H`, `X` visemes) |
| **Word Captions** | **WhisperX** (`CUDA` forced alignment against exact script) | Character-weighted proportional timing fallback |
| **Audio Mix & Master** | **FFmpeg** (voice EQ, pitch-shifted foley SFX, `sidechaincompress` BGM ducking, `loudnorm`) | **FFmpeg** (identical studio mastering chain!) |

---

## 2. Lively Native-English Narrator Mandate (CRITICAL)

A stiff, robotic, or awkward narrator instantly kills viewer retention. Follow these strict voice casting rules:

- **Full Studio Tier (Qwen3-TTS 1.7B CustomVoice):**
  - For English narration, **ONLY use native-English presets**: **`aiden`** (bright, sunny, charismatic American storyteller — preferred for narrator when hero uses `ryan`) or **`ryan`** (energetic, dynamic male).
  - **STRICTLY BAN** non-English dialect presets (`eric`, `dylan`, `uncle_fu`, `ono_anna`, `sohee`) for English narrators — they create stiff delivery. (`voice_engine.py` automatically guards against this!)
  - Pair every narrator line with an engaging acting `instruct`, e.g.:
    `"Lively, charismatic, energetic American storyteller with warm expressive voice, bright engaging rhythm that immediately hooks viewers, {emotion} tone"`
  - **VRAM Discipline (6 GB GPUs):** ALWAYS call `engine.unload()` + `gc.collect()` + `torch.cuda.empty_cache()` after generating TTS and **before** loading WhisperX!
- **Lite Laptop Tier (Kokoro ONNX):**
  - Use `am_michael` for energetic narration, `am_adam` / `bm_george` for male cast, `af_bella` / `af_heart` for female cast, at `speed: 1.02–1.06` for snappy storytelling rhythm.
- **Broadcast Presence EQ (Applied Automatically by `audio_pipeline.py`):**
  - Narrator chain: `highpass=f=78,equalizer=f=175:t=q:w=1.1:g=2.0,equalizer=f=3200:t=q:w=1.3:g=2.4,loudnorm=I=-15.5:TP=-1.5:LRA=8`
- **Mandatory Voice Audition:** Before mixing the final master, inspect/listen to the opening narrator `.wav` via `read_file` to confirm crispness, energy, and natural phrasing.

---

## 3. Mandatory Rich Action-Synced Foley & Comedy SFX Rules (27-SFX Studio Bank!)

Never leave scenes dry with sparse SFX only at act transitions! Score **appropriate, crisp, professional SFX** on **every visual action, transition, graphic pop, and comedy beat** — lively and clean, never chaotic clutter:

- **Short-Form (`9:16`, 45–63s):** Target **35–60+ synced SFX cues** across `>= 6` distinct SFX types.
- **Long-Form (`16:9`, 8–12 min):** Target **200–350+ synced SFX cues**.
- **27 Built-In Broadcast Studio SFX (`audio_pipeline.py` — 100% Offline):**
  - **Transitions & Motion:** `whoosh`, `whip_pan`, `swipe`, `teleport_warp` (3D portal dives), `riser` (pre-reveal tension build), `rewind` (timecard cutaways)
  - **UI, Explainers & Graphics:** `pop`, `ui_click`, `ding`, `sparkle`, `buzzer` (red-X wrong slams), `shutter`
  - **Physical Actions & Impacts:** `footstep` (alternate pitch `0.92` / `1.07`), `thud`, `door_open`, `door_slam`, `paper_pack` (packing boxes/folders), `splash` (3D chemical/liquid pours), `glass_shatter`, `clock_tick`, `alarm_ring`, `cash_register`
  - **Comedy & Drama Stingers:** `braam`, `record_scratch`, `boing`, `rimshot`, `sad_trombone`
- **Word-Anchored Zero-Drift Sync:** Lock SFX directly to exact WhisperX spoken words inside `script.json` (`{"line": "L5", "word": "doesn't", "offset": -0.02, "type": "buzzer", "volume": 0.56}` or `{"line": "L3", "anchor": "end", "type": "whip_pan"}` or raw `"time": 0.00` for Frame-1 slams!).
- **Pitch & Volume Taste:** Keep SFX balanced cleanly beneath voice (`0.38–0.74`) and vary `pitch` (`0.88–1.18`) on repeated footsteps/pops so they sound organic.

---

## 4. Dynamic Multi-Mood Background Music (`bgm_segments`) & Broadcast Loudness Mastering

- **NEVER use just 1 flat BGM track across the entire video!** Define **`bgm_segments`** in `script.json` (`2–4` mood switches on Shorts, `6–12+` on Long-Form) so the music shifts naturally with every act, room change, or emotional turn:
  - **6 Built-In Musical Multi-Instrument Moods (100% Offline):** `quirky_comedy`, `scifi_brain`, `suspense_mystery`, `upbeat_aha`, `chaotic_panic`, `chill_cozy` — plus custom recorded local tracks (`"file": "path/to/bgm.wav"`)!
  - **Mandatory "Comedy Music Drop-Out" (`record_scratch` + `"mood": "silence"`):** ALWAYS cut the BGM dead for **`0.4s–1.0s`** right on a twist or deadpan ending paired with `record_scratch` so the punchline hits twice as hard!
  - **Example `bgm_segments` in `script.json` (Clearly Audible Broadcast Presence `0.44–0.52`!):**
    ```json
    "bgm_segments": [
      {"start_line": "L1", "end_line": "L3", "mood": "quirky_comedy", "volume": 0.48},
      {"start_line": "L4", "end_line": "L7", "mood": "scifi_brain",   "volume": 0.46, "fade_in": 0.35},
      {"start_line": "L8", "end_line": "L8", "mood": "upbeat_aha",    "volume": 0.48, "fade_in": 0.30},
      {"start_line": "L9", "end_line": "L9", "mood": "silence",       "fade_out": 0.04}
    ]
    ```
- **Broadcast BGM Audibility & Gentle Musical Ducking (`sidechaincompress`):**
  - Every BGM track is mastered to `-15.5 LUFS` with subtle warm ambience + a **`-2.0 dB @ 2.4 kHz` vocal-pocket carve** so the music stays **rich, lively, and clearly audible on phone speakers AND headphones (`[BGM Audibility]` `-25.5 to -18.5 dB`)** while voices stay 100% crisp!
  - Gentle musical sidechain ducking (`threshold=0.08:ratio=2.2:attack=24:release=260:knee=3.0`) dips BGM smoothly by only `~3.5–4.5 dB` under speech — NEVER over-crushing the music into silence!
- **Broadcast Mastering Target:**
  - `loudnorm=I=-16.2:TP=-1.6:LRA=9,alimiter=limit=0.88:attack=4:release=45:level=false`
  - Verified by `scripts/qa_gate.py` (`volumedetect` mean loudness around **`-16.0` to `-20.0 dB`**, true peak **`<= -1.0 dB`**, zero clipping).

---

## 5. Running the Portable Audio Pipeline

```bash
# Windows
"%USERPROFILE%\.grabityman\.venv\Scripts\python.exe" scripts/audio_pipeline.py --script script.json --out-dir ./audio --engine auto --bgm ./assets/bgm.mp3

# macOS / Linux
"$HOME/.grabityman/.venv/bin/python" scripts/audio_pipeline.py --script script.json --out-dir ./audio --engine auto --bgm ./assets/bgm.mp3
```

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

## 3. Mandatory Rich Foley & Movement SFX Rules

Never leave scenes dry with sparse SFX only at act transitions! Score tightly synchronized foley cues on **every camera move and visual action**:

- **Short-Form (`9:16`, 45–60s):** Target **40–60+ synced SFX cues**.
- **Long-Form (`16:9`, 8–12 min):** Target **200–350+ synced SFX cues**.
- **What Gets an SFX Cue:**
  - Every camera drone dive, crash zoom, and whip-pan (`whoosh`, `whip_pan` with pitch variation `0.85–1.30`)
  - Individual walking/running footsteps (`footstep` alternated in pitch `0.92` / `1.06`)
  - Cartoon hops, eyebrow pops, lightbulb ideas, text/UI hits (`pop`, `ding`, `sparkle`)
  - Slams, drops, plot twists, suspense reveals (`thud`, `braam`, risers)
- **Pitch & EQ Variation:** Use `pitch` in `script.json` (`asetrate=44100*P,aresample=44100` in FFmpeg) so repeated footsteps and pops sound organic rather than copy-pasted.

---

## 4. Engaging Multi-Instrument BGM & Broadcast Loudness Mastering

- **Never use flat, monotonous single-frequency sine drones as BGM.** Use local royalty-free / CC0 / CC BY 4.0 multi-instrument music loops matched to each act's mood (upbeat pizzicato comedy, tense thriller percussion, warm orchestral climax), and remember to include proper license credits in the export caption pack when using CC BY tracks.
- **Sidechain Ducking (`sidechaincompress`):** Automatically ducks BGM smoothly beneath dialogue (`threshold=0.03:ratio=5.5:attack=18:release=260`) so voices stay 100% intelligible without harsh volume cuts.
- **Broadcast Mastering Target:**
  - `loudnorm=I=-18.0:TP=-2.2:LRA=11,alimiter=limit=0.80:attack=5:release=50:level=false`
  - Verified by `scripts/qa_gate.py` (`volumedetect` mean loudness around **`-17.0` to `-20.5 dB`**, true peak **`<= -1.0 dB`**, zero clipping).

---

## 5. Running the Portable Audio Pipeline

```bash
# Windows
"%USERPROFILE%\.grabityman\.venv\Scripts\python.exe" scripts/audio_pipeline.py --script script.json --out-dir ./audio --engine auto --bgm ./assets/bgm.mp3

# macOS / Linux
"$HOME/.grabityman/.venv/bin/python" scripts/audio_pipeline.py --script script.json --out-dir ./audio --engine auto --bgm ./assets/bgm.mp3
```

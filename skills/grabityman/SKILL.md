---
name: grabityman
description: >-
  Use automatically whenever the user asks to make, create, animate, script, or
  produce a video, video story, animated story, stickman video, cartoon,
  explainer video, 2D/2.5D/3D animation, Reel, TikTok, YouTube Short, YouTube
  animated episode, or animated video thumbnail — even when they never mention
  GrabityMan or ask to use a skill. Also use when installing or setting up
  GrabityMan from GitHub or matching a reference image/video style.
---

# GrabityMan — 4-Mode Cinematic & Flat-Toon Animation Studio

Produce studio-grade animated videos in **4 Dedicated Studio Modes (`V1`, `V2`, `V3`, `V4`)** — supporting **both Short-Form (`9:16`) and Long-Form (`16:9`)** — with expressive offline voice acting, frame-accurate lip-sync, rich living surroundings, dense foley SFX, high-impact captions, viral painted-3D thumbnails, and **Turbo Parallel Production Speed (Zero Quality Loss)**.

## Token-Lean & Turbo Speed Rules (Maximum Speed · Zero Quality Loss)

1. **Load ONLY 1 Mode Playbook:** Read ONLY the active mode file (`modes/v1-comic-3d.md`, `modes/v2-cinema-3d.md`, `modes/v3-flat-hybrid.md`, or `modes/v4-reference-clone.md`) — never waste tokens loading unrelated modes.
2. **Instant 0.4s Scaffolding:** Always scaffold new projects with `python scripts/scaffold_project.py --mode <v1|v2|v3|v4> --format <9:16|16:9> --out <dir>` instead of copying engine files manually.
3. **Parallel Cached Audio (`audio_pipeline.py`):** Audio polishing + Rhubarb lip-sync run across CPU cores in parallel (4×–6× faster) and automatically cache unchanged voice lines (`.line_cache.json`) so script/visual tweaks take seconds, never minutes.
4. **Fast Visual Iteration:** Run `hyperframes check` once, verify with `hyperframes snapshot --at <6–8_key_cuts>` (~8s), fix any issue, then go straight to Full HD `render --fps 30 --quality looks`. Keep `dofEnabled: false` unless a hero close-up specifically demands Bokeh DOF.
5. **Lean Chat / Rich Creation:** Keep Phases 1–6 chat updates to 1–2 crisp lines, keep Gate 0 warm and reassuring for classmates, and **NEVER compress** creative storytelling, `script.json` dialogue/acting `instruct`, world richness, foley SFX, or `image-generator` thumbnail prompts.

---

## Gate 0: First-Run Setup & Discreet Storage/Safety Onboarding (MANDATORY)

Before creating a video — or when the user pastes the GrabityMan GitHub link to install — run:
```bash
python scripts/verify_env.py --json
```
**If `ready` is `false` (or the user asked to install):**
1. **STOP before downloading anything.**
2. Inform the user clearly and warmly — **do NOT dump internal package/tool names by default** (answer transparently if they explicitly ask):
   - **Lite Laptop Mode (`~1.5 GB`):** Runs fast on **any** Windows, macOS, or Linux laptop (CPU only — zero gaming GPU required).
   - **Full Studio Mode (`~10 GB`):** Best for PCs with an **NVIDIA GPU (6 GB+ VRAM)** for maximum theatrical voice acting, forced word alignment, and full GPU cinema shaders.
   - **100% Safe & Legal:** Official open-source software, zero viruses, zero paid API keys, runs offline.
3. Ask which tier they want (`Lite` or `Full`) and confirm permission, then run:
   - **Windows:** `powershell -ExecutionPolicy Bypass -File scripts/setup.ps1 -Tier <lite|full> -Scope <global|local>`
   - **macOS / Linux:** `bash scripts/setup.sh --tier <lite|full> --scope <global|local>`
4. Re-run `python scripts/verify_env.py` to confirm green status.

**Already Installed — Fast 3-Second Update (Zero Model Re-Download):**
Whenever a user asks to **"Update GrabityMan"** (or update the skill from GitHub), NEVER re-download models or `.venv` — run the fast updater (`<500 KB`, preserves `~/.grabityman` models & runtimes):
- **Windows:** `powershell -ExecutionPolicy Bypass -File scripts/update.ps1 -Scope <global|local>`
- **macOS / Linux:** `bash scripts/update.sh --scope <global|local>`

---

## Gate 1: The 4-Mode Studio Router (Auto-Detects V4 on Reference Upload!)

| Mode | Style Identity | Playbook (Read ONLY the Active One!) |
|---|---|---|
| **`V1` — Comic-Pop 3D** | Bold ink-outlined 3D, vivid punchy comic characters & lively rooms (super fast even on Lite laptops; `9:16` or `16:9`) | [modes/v1-comic-3d.md](modes/v1-comic-3d.md) |
| **`V2` — Cinema 3D / Soft Film** | Peak animated-film quality: PMREM lighting, satin skin, sculpted hair/hoodies, neon glow, rain/volumetrics, story HUD (`9:16` or `16:9`) | [modes/v2-cinema-3d.md](modes/v2-cinema-3d.md) |
| **`V3` — Flat-Toon Hybrid 2.5D** | Flat 2D ink-outlined stick-cartoon characters (`flat_toon`, 360° turnarounds, sitting, pop-in marks) inside sunlit 3D worlds + clean 1–2 word outlined captions (`9:16` or `16:9`) | [modes/v3-flat-hybrid.md](modes/v3-flat-hybrid.md) |
| **`V4` — 100% Reference Clone** | **AUTO-SELECTED** whenever the user sends ANY reference character picture or video! Dissects & matches 100% of character (360°), surroundings, animation, captions, voiceover & story rhythm | [modes/v4-reference-clone.md](modes/v4-reference-clone.md) |

- **Auto-V4 Rule:** If the user uploads a character picture, sheet, or video link, **immediately activate `V4`** and run `python scripts/analyze_reference.py --input <file> --out-dir <dir>/ref_dna`.
- **Smart Kickoff (No Image/Video Uploaded):** If the user gives only a story/topic (e.g., *"make a video story of this"*), propose a tight 4-line creative pitch (original hook + twist, recommended `V1`/`V2`/`V3` mode + `9:16` or `16:9`, and customizable character look) so they can reply **"go"** or swap modes in one sentence.
- **Character Freedom & Original Story Mandate:** Never lock the user to one copied look; always write a **100% original plot** with a 2-second hook and punchy twist.

---

## Shared Studio Playbooks (Load Only When Needed)

| Shared Pillar | Playbook | Built-In Tool / Script |
|---|---|---|
| **Short-Form (`9:16`) & Long-Form (`16:9`) Blueprints** | [references/format-blueprints.md](references/format-blueprints.md) | `scripts/scaffold_project.py` |
| **Voice (Qwen3-TTS / Kokoro), Parallel Rhubarb, WhisperX & Foley** | [references/audio-and-voice-pipeline.md](references/audio-and-voice-pipeline.md) | `scripts/audio_pipeline.py`, `scripts/voice_engine.py` |
| **Character Archetypes & 4 Physical QA Laws** | [references/character-archetypes.md](references/character-archetypes.md) | `templates/engine/character_kit.js`, `face_and_textures.js` |
| **Flat 2D `flat_toon` API, 360° Turnarounds & Hybrid Bridge** | [references/flat-2d-reference-matching.md](references/flat-2d-reference-matching.md) | `templates/engine/stage_2d_25d.js`, `flat_3d_bridge.js` |
| **Rich Worlds, Lighting & Camera Arsenal** | [references/world-and-cinematography.md](references/world-and-cinematography.md) | `templates/engine/stage_core.js` |
| **Impeccable Craft Floor & Multi-Style Painted-3D Thumbnails** | [references/design-craft-and-thumbnails.md](references/design-craft-and-thumbnails.md) | `templates/engine/captions_hud.js` + `image-generator` |

---

## The 6-Phase Turbo Studio Workflow

1. **Phase 1 — Mode Lock & Script (`script.json`):** Lock mode (`V1`/`V2`/`V3`/`V4` — run `analyze_reference.py` first if `V4`), original story beats, theatrical acting `instruct` cues, shot list (`20–28+` cuts Short / `120–220+` cuts Long), and dense foley SFX (`40–60+` Short / `200–350+` Long).
2. **Phase 2 — Turbo Parallel Audio Master:** Run `audio_pipeline.py` (uses `Qwen3-TTS 1.7B CustomVoice` in Full Studio / `Kokoro ONNX` in Lite, parallel FFmpeg + Rhubarb lip-sync, WhisperX alignment, incremental line cache, sidechain-ducked BGM, `-16.8 LUFS` master). Audition the opening line WAV via `read_file`.
3. **Phase 3 — Instant Scaffold & Scene Build:** Run `scaffold_project.py --mode <v1|v2|v3|v4> --format <9:16|16:9> --out <dir>`, register `window.__timelines[id]` + `registerScene`, dress rich surroundings, choreograph multi-angle cameras, and wire active captions (`viral_clean` for `9:16` / `V3` or `box` for `16:9`). In `V3`/`V4` with flat references, inspect a 360° `drawTurnaround` proof first.
4. **Phase 4 — Sequential Lint & Visual Snapshot QA (NEVER CONCURRENT):** Run `hyperframes check --json > check_report.json 2>&1 && hyperframes snapshot --at <cut_midpoints>`, confirm `0` errors, and visually inspect `contact-sheet.jpg` via `read_file` (fix any clipping, occlusion, moonwalk, or caption overlap).
5. **Phase 5 — Full HD Render & Automated QA Gate:** Run `hyperframes render --fps 30 --quality looks -o output/final_video.mp4`, run `python scripts/qa_gate.py --video output/final_video.mp4 --format <9:16|16:9>`, and inspect the decoded 4×4 QA contact sheet via `read_file`.
6. **Phase 6 — Impeccable Polish & Viral Painted-3D Thumbnails:** Enforce the Impeccable craft floor (`impeccable detect` when installed) and generate high-CTR painted-3D movie-poster thumbnails (`9:16` or `16:9`) via `image-generator` (never flat primitive Canvas drawings, never one locked template). Inspect every thumbnail via `read_file` for zero typos and character continuity before delivery.

---

## Non-Negotiable Zero-Defect Checklist

- **Gate 0 Confirmation:** Always ask Lite (`~1.5 GB`) vs Full (`~10 GB`) + safety notice before downloading.
- **Zero Style Bleed / V4 Fidelity:** Never turn a flat 2D reference into chibi or 3D; match reference character, world, captions, voiceover & pacing 100%.
- **Physical Consistency:** Zero moonwalking, head yaw clamped `±37°`, true world-space aiming, realistic sitting/sleeping poses, `>= 0.03` surface separation.
- **Zero Watermarks / Zero Mode Badges:** NEVER draw corner mode labels (`V1`, `V2`, `V3`, `V4`, `"COMIC-POP 3D"`, `"CINEMA 3D"`, `"FLAT-TOON HYBRID"`, `"100% FLAT CLONE"`), `"GrabityMan"` watermarks, or debug pills on any official video (only use story-native HUDs like a clock/countdown when the story itself calls for it).
- **Visual & Audio Proof Always:** Never deliver without inspecting `contact-sheet.jpg`, decoded 4×4 QA sheet, opening voice WAV, and thumbnail PNG via `read_file`.

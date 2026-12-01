---
name: grabityman
description: >-
  Use automatically whenever the user asks to make, create, animate, script, or
  produce any video, video story, stickman/cartoon clip, 2D/2.5D/3D animation,
  Reel, TikTok, Short, YouTube episode, or video thumbnail — even without naming
  GrabityMan. Also use to install, update, or match a reference image/video.
---

# GrabityMan — 5-Mode Turbo Animation Studio (`9:16` & `16:9`)

## Ultra-Lean Token & Turbo Speed Rules (ZERO Quality Loss!)
1. **Read ONLY 2 tiny docs per video (NEVER Read Full Kit/Engine Source!):**
   - **V1–V4:** `modes/<active>.md` + [references/engine-api.md](references/engine-api.md) (NEVER read `templates/engine/*.js`!).
   - **V5:** `modes/v5-rickstyle.md` + [references/v5-api-cheatsheet.md](references/v5-api-cheatsheet.md). **NEVER read the 2,000-line `rickstyle_kit.py`, `rickstyle_textures.py`, or `audio_timeline.json`!**
2. **Import Timelines & Read Compact Cue Summary:** `audio_pipeline.py` (supports batched Qwen3-TTS, `--skip-rhubarb` for narrator-only V5, and cached WhisperX!) auto-prints a compact 10-line `CUE_SUMMARY (30fps)` directly on stdout and outputs `audio/audio_timeline.json` + `audio/timeline_data.js`. In V5 scenes, drive cuts/acting with `load_cue_sheet(PROJ_DIR)` — NEVER read `audio_timeline.json`!
3. **1-Command Parallel Build-Once + Resume + NVENC Runner (`scripts/render_rickstyle.py`):**
   - Auto-runs `preflight_check.py` (`0.2s` static check catching typos/missing textures BEFORE Blender launches!).
   - Builds `.blend` ONCE, skips completed valid PNGs on resume, renders across `--workers 2` parallel GPU workers (with `enable_auto_room_culling(...)` for 2–3× speedup on multi-room sets, GPU compositor, persistent VRAM data, full `samples=24` quality!), encodes via NVIDIA `h264_nvenc -cq 17` (fallback `libx264 -crf 17`), runs `qa_gate.py`, and optionally auto-copies MP4 + cover thumbnail via `--deliver-to <folder>`!
4. **1-Sheet Vision QA Budget (Saves 60%+ Vision Tokens!):** Inspect **ONLY** 1 `.gm_logs/lookdev_sheet.jpg` during lookdev (never read 4 separate full-res PNGs unless a panel needs zoom-in!), plus 1 decoded `qa_sheet` + 1 cover thumbnail on delivery!
5. **5-Turn Production Cap & Lean Chat:** Combine scaffold + script + parallel audio + custom texture generation into Turn 1; write scene + run `lookdev` in Turn 2; polish (only if needed) & launch 1-command `--action render --workers 2 --deliver-to` + thumbnail subagent in parallel in Turn 3; inspect final `qa_sheet` + thumbnail & deliver in Turn 4! **NEVER compress** creative writing, acting, world detail, foley SFX, or thumbnail craft.

---

## Gate 0: Setup & 3-Second Updates (MANDATORY)
- **Update Request ("Update GrabityMan"):** NEVER re-download models — run `powershell -ExecutionPolicy Bypass -File scripts/update.ps1` (Windows) or `bash scripts/update.sh` (Mac/Linux).
- **First-Run Check:** Run `python scripts/verify_env.py --json`. If `ready` is `false` (or install requested), **STOP before downloading** and clearly explain (without dumping noisy internal package names unless asked):
  - **Lite Laptop (`~1.5 GB`):** Fast on any Windows/macOS/Linux laptop (CPU only — no gaming GPU needed).
  - **Full Studio (`~10 GB`):** Best for NVIDIA GPU (6 GB+ VRAM) for maximum expressive voice acting & full GPU shaders.
  - **100% Safe & Legal:** Official open-source software, zero viruses, zero paid API keys, runs completely offline.
  - Ask which tier they want and get confirmation, then run `scripts/setup.ps1 -Tier <lite|full>` (Win) or `scripts/setup.sh --tier <lite|full>` (Mac/Linux), and re-verify.

---

## Gate 1: 5-Mode Router (Auto-Selects `V4` on Upload, `V5` on "rickstyle"!)
| Mode | Style (`9:16` Short & `16:9` Long) | Active Playbook |
|---|---|---|
| **`V1` Comic-Pop 3D** | Bold ink outlines, vivid comic rooms & cast, fastest renders | [modes/v1-comic-3d.md](modes/v1-comic-3d.md) |
| **`V2` Cinema 3D** | Soft animated-film lighting, sculpted hair/hoodies, neon/rain/HUD | [modes/v2-cinema-3d.md](modes/v2-cinema-3d.md) |
| **`V3` Flat-Toon Hybrid** | Flat 2D stick-cartoon cast (`flat_toon`, 360°, sitting, marks) in sunlit 3D worlds + `viral_clean` captions | [modes/v3-flat-hybrid.md](modes/v3-flat-hybrid.md) |
| **`V4` Reference Clone** | **AUTO-SELECTED** when user sends ANY character image/sheet or video clip (`scripts/analyze_reference.py`) | [modes/v4-reference-clone.md](modes/v4-reference-clone.md) |
| **`V5` Rickstyle (Blender 4.5)** | Viral Blender EEVEE Next realistic-cartoon PBR + Chibi V2 glow + 2-Bone IK 12-Principles stick-character explainers (3D sculpted hair, Tic-Tac pill torsos, curved NURBS limbs, moody split lighting & sunbeams) | [modes/v5-rickstyle.md](modes/v5-rickstyle.md) |

- If user gives only a topic (no image/video), pitch a tight 4-line plan (original hook + twist, recommended mode + `9:16`/`16:9`, swappable cast) so they can reply **"go"** or tweak in 1 line.
- Load specialized playbooks ONLY if needed: [format-blueprints.md](references/format-blueprints.md), [audio-and-voice-pipeline.md](references/audio-and-voice-pipeline.md), [character-archetypes.md](references/character-archetypes.md), [flat-2d-reference-matching.md](references/flat-2d-reference-matching.md), [world-and-cinematography.md](references/world-and-cinematography.md), [design-craft-and-thumbnails.md](references/design-craft-and-thumbnails.md).

---

## 6-Phase Turbo Production Workflow
1. **Mode & Script (`script.json`):** Lock mode (`V1–V5`; run `analyze_reference.py` first if `V4`), original plot, expressive acting `instruct` cues, cuts (`20–28+` Short / `120–220+` Long), and dense foley SFX (`40–60+` Short / `200–350+` Long).
2. **Parallel Audio Master:** Run `audio_pipeline.py --script script.json --out-dir audio` (auto-creates `audio_master.wav`, `audio_timeline.json`, and `audio/timeline_data.js` at `-16.8 LUFS`). Audition opening WAV via `read_file`.
3. **Scaffold & Build:** Run `python scripts/scaffold_project.py --mode <v1|v2|v3|v4|v5> --format <9:16|16:9> --out <dir>`.
   - **V1–V4 (Three.js/HyperFrames):** Use `references/engine-api.md`, import `{ TIMELINE, sampleTimeline }` from `./audio/timeline_data.js`, dress rich surroundings, register `window.__timelines[id]` + `registerScene`.
   - **V5 `rickstyle` (Blender 4.5):** Follow [modes/v5-rickstyle.md](modes/v5-rickstyle.md) + [references/rickstyle-cinematography.md](references/rickstyle-cinematography.md).
4. **Quiet Check & Snapshot / Lookdev QA (Sequential):**
   - **V1–V4:** `python scripts/render_video.py --dir <dir> --action check_and_snapshot --at <cut_midpoints>` -> inspect `contact-sheet.jpg`.
   - **V5 `rickstyle`:** `python scripts/render_rickstyle.py --dir <dir> --action lookdev --frames <cut_midpoints>` -> inspect `.gm_logs/lookdev_sheet.jpg`.
5. **Full HD Render & QA Gate (1 Command):**
   - **V1–V4:** `python scripts/render_video.py --dir <dir> --action render --format <9:16|16:9> --out <dir>/output/final_video.mp4`
   - **V5 `rickstyle`:** `python scripts/render_rickstyle.py --dir <dir> --action render --format <9:16|16:9> --out <dir>/output/final_video.mp4`
   Confirm `ok: true` and inspect the decoded 4×4 `qa_sheet` via `read_file`.
6. **Impeccable Polish & Viral Painted-3D Thumbnails:** Run `impeccable detect` if installed; **audit thumbnail wording, natural English grammar & exact punctuation (`?`/`?!` for questions, `!` for exclamations, 2–4 punchy words) BEFORE generating**; create painted-3D movie-poster thumbnail(s) via `image-generator` (never flat Canvas drawings, never 1 locked template) and proofread via `read_file`.

---

## Non-Negotiable Quality Laws
- **Zero Watermarks / Zero Mode Badges:** NEVER draw corner labels (`V1`–`V5`, `"COMIC-POP 3D"`, `"RICKSTYLE"`, `"GrabityMan"`) on official videos (story-native HUDs only).
- **Unified Viral Captions:** Use `captionStyle: "viral_clean"` across ALL modes & formats (bold white + thick black outline, zero box — **1 word only** on `9:16` Shorts, **1–2 words** on `16:9` Long-Form; V4 overrides only if reference differs).
- **Zero Style Bleed / V4 Fidelity:** Never turn a flat 2D reference into chibi or 3D; honor uploaded reference 100%.
- **Physical Consistency & Zero Character Pass-Through:** Zero moonwalking (`faceDirection`), head yaw clamped `±37°`, world-space prop aiming, true sitting/sleeping poses, `>= 0.03` surface separation, **ZERO characters walking through/overlapping each other** (always run `validate_no_character_collisions(...)` in V5!), and **100% voice-to-caption-to-character sync** (`load_cue_sheet(...)` + strict zero-overlap `viral_clean` captions).
- **Visual & Audio Proof Always:** Always inspect `contact-sheet.jpg`, decoded 4×4 `qa_sheet`, opening voice WAV, and thumbnail PNG via `read_file`.

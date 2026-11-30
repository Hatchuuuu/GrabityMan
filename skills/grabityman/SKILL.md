---
name: grabityman
description: >-
  Use automatically whenever the user asks to make, create, animate, script, or
  produce a video, video story, animated story, stickman video, cartoon,
  explainer video, 2D/2.5D/3D animation, Reel, TikTok, YouTube Short, YouTube
  animated episode, or animated video thumbnail — even when they never mention
  GrabityMan or ask to use a skill. Also use when installing or setting up
  GrabityMan from GitHub.
---

# GrabityMan — Cinematic 2D, 2.5D, 3D & Stickman Animation Studio

Produce studio-grade **2D, 2.5D, 3D, and Stickman** animated videos (both **Short-Form 9:16** and **Long-Form 16:9**) with expressive voice acting, frame-accurate lip-sync, rich animated surroundings, dynamic cinematography, dense foley SFX, high-contrast active captions, and viral thumbnails — running 100% locally offline.

## Token-Lean Studio Output (Automatic Quota Saver — Zero Quality Loss)

Keep multi-step builds light on tokens/quota without ever degrading video quality:
- **Lean chat & context:** During Phases 1–6, give crisp 1–2 line status updates (no filler, no pasting whole files/scripts into chat), and read only the `references/` playbook needed for the current phase.
- **Friendly Gate 0:** Keep first-run disk-space (`~1.5 GB` / `~10 GB`) and safety reassurance clear, plain, and welcoming for classmates — never blunt or cryptic.
- **Zero creative compression:** NEVER shorten or strip detail from `script.json` storytelling/dialogue/acting `instruct` cues, rich animated worlds & dense foley SFX, or vivid `image-generator` thumbnail prompts — even if an external token-compression skill is active.

---

## Gate 0: First-Run Setup & Discreet Storage/Safety Onboarding (MANDATORY)

Before creating a video — or immediately when the user pastes the GrabityMan GitHub link to install/set it up — run the environment checker first:

```bash
python scripts/verify_env.py --json
```

**If `ready` is `false` (or the user asked to install/set up GrabityMan):**
1. **STOP before downloading or installing anything.**
2. Inform the user clearly in plain, reassuring language — **do NOT dump a noisy list of internal tools/libraries/models by default** (keep onboarding clean and focused on what matters to them; if the user explicitly asks what open-source packages will be installed, answer honestly and transparently):
   - Explain that GrabityMan needs a **one-time local studio setup** so videos render completely offline on their computer.
   - Present the **two tiers and disk space requirements**:
     - **Lite Laptop Mode (`~1.5 GB` disk space):** Works fast on **any** Windows, macOS, or Linux laptop (CPU only — no gaming GPU required).
     - **Full Studio Mode (`~10 GB` disk space):** Best for PCs with an **NVIDIA GPU (6 GB+ VRAM)** for maximum voice acting expressiveness, forced word alignment, and full GPU cinema shaders.
   - Reassure them plainly: **Everything downloaded is 100% safe, legal, official open-source software — zero viruses, zero cracks, zero paid API keys, runs offline.**
3. Ask which tier they want (`Lite` or `Full`) and confirm permission to install.
4. Once confirmed, run the cross-platform installer (invoked explicitly via its interpreter — defaults to `global` auto-activation across every workspace, or pass `-Scope local` / `--scope local` if the user only wants it active inside one project folder):
   - **Windows:** `powershell -ExecutionPolicy Bypass -File scripts/setup.ps1 -Tier <lite|full> -Scope <global|local>`
   - **macOS / Linux:** `bash scripts/setup.sh --tier <lite|full> --scope <global|local>`
5. Re-run `python scripts/verify_env.py` to confirm green status before starting production.

---

## Gate 1: Creative Brief & Character Freedom (Zero Forced Copying)

When a user requests a video, collect or propose these **4 choices** (plus story/plot if not supplied):
1. **Format:** **Short-Form (`9:16`, `1080×1920`, 30–90s)** OR **Long-Form (`16:9`, `1920×1080`, 3–12 min)**.
2. **Dimension / Visual Style:** **2D Vector/Stickman**, **2.5D Parallax Diorama**, **3D Illustrated Ink-Outlined**, OR **3D Organic Animated-Film**.
3. **Character Look (NEVER lock the user into one preset look!):** Ask or honor whatever they want — **Classic Stickman**, **2D Rim-Lit Hoodie Shadow ("Blackman")**, **2D Hand-Inked Chibi Comic**, **3D Noir Shadow Fedora Detective** (glowing amber slit eyes + lantern jar), **3D Organic Animated-Film** (puffer jacket + scarf / zip hoodie + sculpted bob/swept hair + glowing cyan gadget), **3D Stylized Noodle-Limb**, or **Custom** (robots, animals, mascots, any skin tone/outfit). Read [references/character-archetypes.md](references/character-archetypes.md).
4. **Reference Fidelity & 360° Turnaround Analysis (HIGHEST PRIORITY):** If the user sends a reference image, character sheet, or video/Shorts link, FIRST read [references/flat-2d-reference-matching.md](references/flat-2d-reference-matching.md). Analyze its exact **360° view projection** (front `0°`, 3/4 `45°/315°`, side `90°/270°`, back `135°/180°/225°`), match its exact flatness & line weight (a flat 2D stick/cartoon stays 100% flat — NEVER upgrade it into chibi, 3D, or glossy!), map it to `archetype: "flat_toon"` (plus `extras(ctx, info)` for unique ears/tails/antennae/logos), and inspect a `drawTurnaround` 360° verification sheet side-by-side with the reference before animating scenes. Use natural movement (`walk`, `run`, `sit`, smooth `turn: 0..360`, `think`, `cheer`) and pop-in emotion marks (`sweat`, `exclaim`, `question`, `heart`, `anger`, `sparkle`, `zzz`, `bulb`) while keeping GrabityMan's rich surroundings, props, and foley SFX intact.
5. **Original Story Mandate:** Always craft a **100% original story** with a strong 2-second hook, visual comedy/suspense gags, and a satisfying twist ending. Never copy a reference video's plot.

**Smart Kickoff & Execution Gate:** If the user simply gives a topic or story (e.g., *"make a video story of this"*) without specifying format, dimension, or character look, **do NOT bombard them with a long form** — propose a crisp, ready-to-go 4-line creative pitch (original hook + twist, recommended `9:16` or `16:9` format, recommended `2D`/`2.5D`/`3D` dimension, and a tailored character look they can freely swap to stickman, hoodie shadow, chibi, noir, 3D film, or custom) so they can just say **"go"** or tweak in one line before heavy voice synthesis or renders run.

---

## Quick Reference — Production Matrix & Playbooks

Read ONLY the reference playbooks needed for the active phase:

| Topic | Reference Playbook | Bundled Starter / Tool |
|---|---|---|
| **6 Character Archetypes & Physical QA** | [references/character-archetypes.md](references/character-archetypes.md) | `templates/engine/character_kit.js`, `face_and_textures.js` |
| **Flat 2D Style, 360° Reference Matching & Hybrid 2.5D Cinema** | [references/flat-2d-reference-matching.md](references/flat-2d-reference-matching.md) | `templates/engine/stage_2d_25d.js`, `flat_3d_bridge.js`, `captions_hud.js` |
| **Rich Worlds, Lighting, Bloom/DOF & Camera Arsenal** | [references/world-and-cinematography.md](references/world-and-cinematography.md) | `templates/engine/stage_core.js` |
| **2D / 2.5D / 3D Technical Recipes & HyperFrames Rules** | [references/dimensions-2d-25d-3d.md](references/dimensions-2d-25d-3d.md) | `templates/engine/stage_2d_25d.js`, `templates/*` |
| **Short-Form (9:16) vs Long-Form (16:9) Blueprints** | [references/format-blueprints.md](references/format-blueprints.md) | `templates/short-form-9x16/`, `templates/long-form-16x9/` |
| **Two-Tier Voice (Qwen3-TTS / Kokoro), Rhubarb, WhisperX, Foley & Mix** | [references/audio-and-voice-pipeline.md](references/audio-and-voice-pipeline.md) | `scripts/voice_engine.py`, `scripts/audio_pipeline.py` |
| **Impeccable Design Craft & High-CTR Thumbnails** | [references/design-craft-and-thumbnails.md](references/design-craft-and-thumbnails.md) | `templates/engine/captions_hud.js` |

---

## The 6-Phase Studio Production Workflow

### Phase 1 — Script, Cast & Shot Sheet (`script.json`)
- Read [references/format-blueprints.md](references/format-blueprints.md).
- Lock all narrator/character lines, acting `instruct` directions, **20–28+ cuts** (Short-Form) or **120–220+ cuts** (Long-Form), expressions, and **40–60+ / 200–350+ foley SFX cues** in `script.json`.

### Phase 2 — Offline Voice, Lip-Sync, Word Timing, Foley & Broadcast Audio Mix
- Read [references/audio-and-voice-pipeline.md](references/audio-and-voice-pipeline.md).
- Run `audio_pipeline.py` via the GrabityMan `.venv` Python:
  - Uses **Qwen3-TTS 1.7B CustomVoice** (`aiden` / `ryan` native-English narrators — strictly banning stiff non-English presets for English narration; always `unload()` before WhisperX!) in **Full Studio** mode, OR **Kokoro ONNX** in **Lite Laptop** mode.
  - Extracts **Rhubarb Lip Sync v1.13.0** (`A–H`, `X`) visemes, aligns active-word captions (**WhisperX** CUDA or clean proportional fallback), scores dense pitch-varied foley SFX, sidechain-ducks local royalty-free BGM (`sidechaincompress`), and masters to `-18 LUFS` broadcast loudness (`audio_master.wav` + `audio_timeline.json`).
- **Audition the opening narrator `.wav`** via `read_file` before final mix to verify lively, crisp storytelling quality.

### Phase 3 — Build Scene, Characters & Dynamic Cinematography
- Read [references/character-archetypes.md](references/character-archetypes.md), [references/world-and-cinematography.md](references/world-and-cinematography.md), and [references/dimensions-2d-25d-3d.md](references/dimensions-2d-25d-3d.md).
- Scaffold the composition from the matching starter in `templates/` (`starter-2d-25d`, `short-form-9x16`, or `long-form-16x9`).
- For 3D projects, ALWAYS copy **both** `three.module.js` and `three.core.js` from `~/.grabityman/node_modules/three/build/` into the project's `lib/` folder alongside the needed engine modules (`stage_core.js`, `character_kit.js`, `face_and_textures.js`, `captions_hud.js`).
- Dress every surrounding richly (textured floors/walls, architectural trim, detailed props, animated secondary motion — drifting clouds, lamps, dust motes, flags, smoke) and choreograph varied camera angles (`camDroneSweep`, `camCrashZoom`, `camDollyZoom`, `camWhipPan`, `camDynamicOrbit` or 2.5D parallax moves).

### Phase 4 — Sequential Automated Lint & Visual Snapshot QA (NEVER SKIP)
- **NEVER run `check` and `snapshot` concurrently!** Run them sequentially via `~/.grabityman/node_modules/.bin/hyperframes`:
  ```bash
  hyperframes check --json > check_report.json 2>&1 && hyperframes snapshot --at <cut_midpoints>
  ```
- Confirm `0` errors in `check_report.json` and visually inspect EVERY generated `contact-sheet-*.jpg` via `read_file` against the **Zero-Defect QA Gate** below. Fix any clipping, occlusion, moonwalking, owl-neck, or caption overlap and re-verify before rendering.

### Phase 5 — Full HD Render & Audio/Stream Verification
- Render at `30 fps` (`1080×1920` or `1920×1080`):
  ```bash
  hyperframes render --fps 30 --quality looks -o output/final_video.mp4
  ```
- Run the automated pre-delivery QA verifier and visually inspect the decoded 4×4 contact sheet via `read_file`:
  ```bash
  python scripts/qa_gate.py --video output/final_video.mp4 --format <9:16|16:9>
  ```

### Phase 6 — Impeccable Design Polish, Cinematic Multi-Style Thumbnails & Delivery Pack
- Read [references/design-craft-and-thumbnails.md](references/design-craft-and-thumbnails.md).
- Apply the **Impeccable craft floor** to all captions/HUD overlays (and run `impeccable detect` if installed -> `0 anti-patterns found`).
- **MANDATORY Cinematic Thumbnail Generation:** Generate viral Short-Form (`9:16`, `1080×1920`) or Long-Form (`16:9`, `1280×720`) thumbnails via **`image-generator`** in **painted-3D movie-poster quality** (rich textures, dramatic warm-vs-cool rim lighting, f/1.8 bokeh depth, expressive faces, concise 0–5 word high-contrast title) — NEVER flat primitive Canvas drawings or raw viewport dumps, and NEVER locked into one single template (pick from the 8+ high-CTR archetypes in `design-craft-and-thumbnails.md`). Visually inspect every thumbnail via `read_file` for zero typos and exact character continuity before delivery.

---

## Non-Negotiable Red Flags & Zero-Defect Checklist

| Red Flag / Failure Mode | Mandatory Fix |
|---|---|
| Silent downloads without asking the user | STOP at Gate 0 — state Lite (`~1.5 GB`) vs Full (`~10 GB`) + safety notice and get explicit confirmation first |
| Forcing one fixed character look on the user | Honor the user's requested archetype (stickman, silhouette/"blackman", 2D comic, 3D noodle, 3D organic, custom) |
| Moonwalking or sideways sliding feet | Always align `faceDirection(dx, dz)` / 2D `facing` with actual displacement velocity |
| 180° owl-neck backward head twist | Clamp head yaw to `±0.65 rad` (`±37°`) via `lookHeadAtWorldTarget` or move camera/turn body |
| Aimed prop/beam/eyes missing their target | Always compute world-space aim via `aimPropAtWorldTarget(side, worldPos)` |
| Sleeping character standing upright with open eyes | Always use `poseSleep(t, "lying" | "slumped")` with `blink = 1.0` closed eyelids |
| Bare walls, empty skies, or static lifeless world | Add illustrated textures, props, `buildSkyDome`, animated secondary motion (clouds/glow/dust/smoke) |
| Z-fighting, flickering, or furniture clipping | Keep `>= 0.03` surface separation, `shadow.normalBias = 0.032`, `PCFShadowMap`, verify walk paths |
| Sparse SFX or monotonous sine-wave BGM | Score 40–60+ (short) / 200–350+ (long) pitch-varied foley cues + real multi-instrument sidechain-ducked BGM |
| Delivering without inspecting frames or audio | ALWAYS inspect `contact-sheet-*.jpg`, decoded 4×4 QA sheet, opening voice WAV, and thumbnail PNG via `read_file` |

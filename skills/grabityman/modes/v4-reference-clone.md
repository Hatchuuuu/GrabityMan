# Mode V4 — 100% Reference Clone & Reverse-Engineer Mode (Upload ANY Image or Video)

**Purpose:** Whenever the user sends a **character image, character sheet, screenshot, OR reference video (`MP4` / clip / Shorts link)** and wants their video made in **that exact style**, Mode V4 dissects ALL 6 pillars of the reference and reproduces **100% of its visual, animation, caption, voiceover, and storytelling DNA** — while writing a **100% original story**!

> **NON-NEGOTIABLE FIDELITY LAW:** NEVER overwrite a user's reference with chibi, 3D spheres, glossy shaders, or a different caption/world style. If the reference is a flat stickman in a sunlit 3D room, build THAT. If it's a pure flat 2D whiteboard stickman on cream paper, build THAT. If it's glossy 3D noir, build THAT!

---

## 1. Step 1 — Run the One-Command Reference Dissector (3 Seconds!)
Run GrabityMan's built-in dissector on the user's uploaded file:
```bash
python scripts/analyze_reference.py --input <path_to_image_or_video> --out-dir <project_dir>/ref_dna
```
- If the user sent a **URL/link** and `yt-dlp` is installed, download locally first (`yt-dlp -f "best[height<=1080]" -o ref.mp4 <url>`) and run `analyze_reference.py`. If the URL cannot be downloaded, tell the user in 1 line and ask them to upload the clip or 3–4 screenshots — never guess silently.

## 2. Step 2 — Visually & Audibly Inspect EVERY Extracted Artifact (`read_file`)
Open ALL extracted files via `read_file` in parallel:
- **For Video References:** `ref_contact_4x4.jpg` + `ref_still_0..3.jpg` + **`ref_audio_15s.wav`** (ACTUALLY LISTEN to the narrator's speed, pitch energy, humor/suspense tone, BGM genre, and SFX rhythm!).
- **For Image References:** Inspect the uploaded image directly via `read_file`.

## 3. Step 3 — Lock the 6-Pillar Reference DNA Card (Zero Style Drift!)
Write a tight 6-line Style Lock before scaffolding and obey it in EVERY scene:
1. **Character DNA & 360° Projection:** Exact head shape, head:body ratio, outline thickness & color, flat vs ambient-shaded vs 3D-sculpted, limb style (`stick_thin` vs sleeves vs 3D), eyes/brows/mouth, outfits, plus explicit **360° projection** (`0°` front, `45°/315°` 3/4, `90°/270°` side profile, `135°/180°/225°` back view + custom `extras(ctx, info)` for ears/goggles/hats/props).
2. **Environment & Lighting DNA:** Flat 2D illustrated vs Hybrid 2.5D (2D cast in sunlit 3D room via `flat_3d_bridge.js`) vs Full 3D (`stage_core.js`), exact extracted color palette, floor/wall textures, sunbeams/rain/bloom/DOF, prop density.
3. **Animation & Camera DNA:** Exact cut rhythm from `avg_seconds_per_cut`, camera angles (low-angle, counter POV, push-in, whip-pan), motion style (snappy squash/stretch, sitting poses, pop-in emotion marks).
4. **Captions & HUD DNA:** Exact match — `viral_clean` 1–2 word bold outlined text (zero box) OR dark pill box OR minimal editorial titles, exact screen height & pop animation.
5. **Voiceover & Audio DNA:** Match the heard reference voice energy, speaking speed, comedic/dramatic pauses, `Qwen3-TTS` acting `instruct` prompt, BGM vibe, foley SFX density, and target loudness (`mean_volume_db` from `reference_dna.json`).
6. **Storytelling Structure DNA:** Match the reference's hook timing (e.g., 1.5s visual/verbal hook), reveal pacing, visual gag cadence, and twist ending — applied to a **100% original story**!

## 4. Step 4 — Mandatory Visual Side-by-Side Verification Gate
1. Scaffold with `python scripts/scaffold_project.py --mode v4 --format <detected_format> --out <project_dir>` (switch to `v1`/`v2` starter if the reference is pure 3D).
2. **For 2D / Flat Character References:** Render a 360° `drawTurnaround` sheet (`0° → 315°`) and inspect via `read_file` against the user's reference image BEFORE animating scenes.
3. Run `hyperframes snapshot --at <key_cuts>` and compare `contact-sheet.jpg` side-by-side against `ref_still_0..3.jpg` (confirming character, world lighting, captions, and framing match **100%**) BEFORE running final `hyperframes render`!

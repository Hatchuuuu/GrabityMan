# Mode V3 — Flat-Toon Hybrid 2.5D Cinema (Viral Stick-Cartoon in Sunlit 3D Worlds · Short 9:16 & Long 16:9)

**Visual Signature:** The viral **Paint-Meets-3D Cinema** look: **flat 2D ink-outlined stick-cartoon characters** (sleek thin stick limbs, dot fists, pill-capsule outfits, subtle ambient edge shading, 360° turnarounds, sitting poses, pop-in comic emotion marks) physically living inside **rich, sunlit, textured 3D Three.js rooms & streets** with golden volumetric window sunbeams, oak floorboards, damask walls, real 3D desks/counters/stools, real 3D cast shadows, clean 1–2 word outlined white captions, and punchy theatrical storyteller voiceover!

**Zero Drift Law:** Characters STAY **100% flat 2D ink-outlined stick-cartoons** — NEVER turn them into chibi blobs or heavy 3D spheres. All depth and richness come from the sunlit 3D world, props, sunbeams, 3D camera moves, and expressive 2D acting!

---

## 1. Quick Scaffold (0.4s)
```bash
python scripts/scaffold_project.py --mode v3 --format <9:16|16:9> --out <project_dir>
```

## 2. Locked V3 Visual & Engine Settings
- **3D Sunlit World (`stage_core.js` + `flat_3d_bridge.js`):**
  - `renderStyle: "film"`, `bloomStrength: 0.42`, `dofEnabled: false` (super fast hardware rendering!).
  - Rich procedural wood-plank floorboards, damask/tiled walls, wooden wainscoting, sunlit window showing bright sky/hills, slanted golden volumetric sunbeams (`addSunbeamShafts(scene)`), glowing hanging Edison pendant lamp, gold-framed wall signage/chalkboards, real 3D desks/counters/stools, scattered floor papers/props, and drifting golden dust motes.
- **2D Flat Stick-Cartoon Cast Mounted in 3D (`createFlatCharacterIn3D` + `stage_2d_25d.js`):**
  - Use `archetype: "flat_toon"` with `limbStyle: "stick_thin"`, `torsoShape: "capsule"`, `ambientShade: true`, `groundShadow: false` (3D casts the real shadow!), and `seat: false` when sitting on real 3D stools/benches (place character cleanly in front of stool front rim so legs dangle naturally with zero clipping!).
  - Supports **full 360° smooth turns (`turn: 0..360`)**, `pose: "idle|walk|run|wave|point|shrug|sit|think|cheer"`, auto-blink, Rhubarb lip-sync, 15 one-line `FLAT_PRESETS`, custom 360° `extras(ctx, info)`, and all 8 pop-in emotion marks (`sweat`, `exclaim`, `question`, `heart`, `anger`, `sparkle`, `zzz`, `bulb`).
- **Captions (`captions_hud.js`):** `captionStyle: "viral_clean"` — **zero dark card box**, bold heavy white sans-serif with thick solid black outline + drop shadow, **1–2 punchy words at a time** popping smoothly in lower-center!
- **Voiceover & Mix:** Energetic, witty, fast-paced viral storyteller `Qwen3-TTS 1.7B CustomVoice` (`aiden` / `ryan` with lively pitch lifts & pauses, or `Kokoro` in Lite mode), dense foley SFX, upbeat sidechain-ducked BGM, `-16.8 LUFS` punchy broadcast master.

## 3. Full API & Custom Reference Recipes
For the complete `flat_toon` option reference and 15+ preset table, see [../references/flat-2d-reference-matching.md](../references/flat-2d-reference-matching.md).

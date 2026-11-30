# Mode V1 — Comic-Pop 3D (Fast Render · `9:16` & `16:9`)
- **Scaffold:** `python scripts/scaffold_project.py --mode v1 --format <9:16|16:9> --out <dir>`
- **Stage (`engine-api.md`):** `renderStyle: "illustrated"`, `dofEnabled: false`, `bloomStrength: 0.45`, `buildSkyDome`, bright key + warm rim light. Apply `addInkEdges(mesh, 0x111218)` to room furniture & bold props.
- **Cast:** `GrabityCharacter` (`archetype: "noodle_3d"` | `"silhouette"` | `"stickman"`, `eyeStyle: "comic_chibi"` | `"standard"`) with vivid saturated outfits, blush/sweat/anger props & snappy squash-stretch.
- **World & Pacing:** Richly dressed comic rooms (brick fireplace, striped wallpaper, bright sofa, rugs, floating sparkles), fast cuts (`1.5–2.8s` Short / `2.2–4s` Long), `camCrashZoom` & `camWhipPan`, outer comic speedlines on twists.
- **Captions & Audio:** `captionStyle: "viral_clean"` on BOTH `9:16` (1 word only) & `16:9` (1–2 words) — zero box, bold white + thick black outline; full studio voice (`Qwen3-TTS` / `Kokoro`), Rhubarb lip-sync, dense foley SFX (`40–60+` / `200–350+`), ducked BGM (`-16.8 LUFS`).

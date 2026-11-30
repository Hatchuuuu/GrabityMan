# Mode V2 — Cinema 3D & Soft Film (Peak Craft · `9:16` & `16:9`)
- **Scaffold:** `python scripts/scaffold_project.py --mode v2 --format <9:16|16:9> --out <dir>`
- **Stage (`engine-api.md`):** `renderStyle: "film"`, `envPreset: "studio_warm"` | `"noir_night"`, `bloomStrength: 0.68`, `bloomThreshold: 0.76`, `dofEnabled: false` (enable only on select hero close-ups). Use `addFilmLights(scene)` + practical neon/streetlamp lights (`shadow.normalBias = 0.032`).
- **Cast:** `GrabityCharacter` (`archetype: "organic_3d"` or `"silhouette"` noir detective) with satin skin, layered `hair_swept`/`hair_bob`, `puffer_jacket`/`zip_hoodie`/`trenchcoat`, glowing held props (`buildGlowGadgetProp` / `buildLanternJarProp`).
- **World & Camera:** Textured wet streets/corridors, glowing neon signage, rain streaks/mist/dust motes, smooth `camDroneSweep`, `camDollyZoom`, `camDynamicOrbit`, `camHandheld`. Story-native `setHudBadge` / `setChapter` overlays (full border, `tabular-nums`, zero mode badges!).
- **Captions & Audio:** `viral_clean` (`9:16`) or `box` (`16:9`); full expressive voice (`Qwen3-TTS` / `Kokoro`), Rhubarb lip-sync, dense foley SFX, ducked cinematic BGM (`-16.8 LUFS`).

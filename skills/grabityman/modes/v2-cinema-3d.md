# Mode V2 — Cinema 3D & Soft Animated-Film (Peak Visual Craft · Short 9:16 & Long 16:9)

**Visual Signature:** Full animated-film cinema quality (like *"Platform Zero / 11:17 PM"*): PMREM studio reflections, soft satin/subsurface skin, sculpted layered hair bangs & fabric hoodies/puffer jackets, wet city streets, glowing neon signs (`PRINT`, `SUBWAY`), volumetric streetlights, rain streaks, soft bloom, optional Bokeh DOF, dramatic story HUD badges (`COUNTDOWN ACTIVE • 11:17 PM`), and rich emotional facial acting!

**Quality Floor (NEVER Compromised):** Same rich cinematic surroundings, original-instruction expressive voice acting (`Qwen3-TTS` / `Kokoro`), Rhubarb lip-sync, dense layered foley SFX (`40–60+` short / `200–350+` long), sidechain-ducked cinematic score (`-16.8 LUFS`), and zero-defect physical QA.

---

## 1. Quick Scaffold (0.4s)
```bash
python scripts/scaffold_project.py --mode v2 --format <9:16|16:9> --out <project_dir>
```

## 2. Locked V2 Visual & Engine Settings
- **Stage (`stage_core.js`):** `renderStyle: "film"`, `envPreset: "studio_warm"` or `"noir_night"`, `bloomStrength: 0.68`, `bloomThreshold: 0.76`, `dofEnabled: false` (enable `true` selectively on hero close-up shots where GPU budget allows for fast renders!).
- **Lighting:** `addFilmLights(scene)` + warm practical lights (streetlamps, neon store signs, glowing held gadgets/lanterns via `buildLanternJarProp()` / `buildGlowGadgetProp()`) casting real `PCFShadowMap` shadows (`shadow.normalBias = 0.032`).
- **Characters (`character_kit.js`):** `archetype: "organic_3d"` (satin sculpted skin, layered `hair_bob` / `hair_swept`, `puffer_jacket` + scarf, `zip_hoodie` + backpack straps, or `silhouette` noir fedora detective) — expressive `drawCartoonFace` with bright glossy catchlights, blush, sweat drops, and smooth Rhubarb visemes.
- **Surroundings & Atmosphere:** Multi-layered textured brick/tile architecture, illuminated windows, glowing signage, rain/snow/mist/dust motes, animated secondary motion (flickering neon, drifting clouds, passing background traffic).
- **Camera Arsenal:** Smooth cinematic moves — `camDroneSweep`, `camDollyZoom`, `camDynamicOrbit`, `camCrashZoom`, subtle `camHandheld` micro-breath on tense close-ups.
- **HUD & Captions (`captions_hud.js`):** Crisp Impeccable-compliant `setHudBadge()` / `setChapter()` story overlays (`tabular-nums`, full border — never one-sided accent bars!), plus `viral_clean` (`9:16`) or crisp `box` (`16:9`) captions.

## 3. Physical Consistency Gate (Mandatory)
- Zero moonwalking (`faceDirection`), clamped head yaw (`±37°`), exact world-space prop aiming, true lying/slumped sleeping pose with closed eyelids, and `>= 0.03` surface separation (zero Z-fighting).

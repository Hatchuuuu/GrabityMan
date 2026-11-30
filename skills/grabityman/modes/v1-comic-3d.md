# Mode V1 — Comic-Pop Illustrated 3D (Fast Render · Short 9:16 & Long 16:9)

**Visual Signature:** Bold crisp comic ink outlines (`addInkEdges`), vivid saturated flat-toon colors, expressive noodle-limb / rounded comic characters (like *"My Landlord Is a Ghost?!"*), punchy illustrated rooms (brick fireplaces, striped wallpaper, bright furniture, comic pop props), snappy kinetic cuts, and lightning-fast render speed (smooth even on Lite CPU laptops!).

**Quality Floor (NEVER Compromised):** Full original studio voice acting (`Qwen3-TTS 1.7B CustomVoice` in Full mode / `Kokoro ONNX` in Lite), Rhubarb frame-accurate lip-sync, dense pitch-varied foley SFX (`40–60+` short / `200–350+` long), sidechain-ducked BGM (`-16.8 LUFS`), and 100% physical QA.

---

## 1. Quick Scaffold (0.4s)
```bash
python scripts/scaffold_project.py --mode v1 --format <9:16|16:9> --out <project_dir>
```

## 2. Locked V1 Visual & Engine Settings
- **Stage (`stage_core.js`):** `renderStyle: "illustrated"`, `dofEnabled: false`, `bloomStrength: 0.45`, bright punchy key + warm rim light, crisp comic sky dome (`buildSkyDome`).
- **Ink Outlines:** Apply `addInkEdges(mesh, 0x111218)` to every room block, prop, furniture item, and bold set piece so the world reads like a high-craft Saturday-morning comic cartoon.
- **Characters (`character_kit.js`):** `archetype: "noodle_3d"` or `"silhouette"` or `"stickman"` — bold flat-vivid outfits (`zip_hoodie`, `trenchcoat`, `puffer_jacket`, or comic ghost/mascot silhouettes), large crisp inked expressive eyes (`eyeStyle: "standard"` or `"comic_chibi"`), blush/sweat/anger comic props, exaggerated squash & stretch on reactions!
- **Captions (`captions_hud.js`):** `captionStyle: "viral_clean"` on `9:16` Shorts (bold outlined 1–2 word beats) OR `"box"` on `16:9` Long-Form.
- **Pacing:** Fast punchy cuts (`1.5–2.8s` short / `2.2–4.0s` long), whip-pans (`camWhipPan`), crash zooms (`camCrashZoom`), outer comic speedlines on twists, comic impact pop-ups (`"GET OUT!!"`, `"WAIT WHAT?!"`).

## 3. Surroundings & Physical QA (Mandatory)
- Every room MUST be richly dressed (textured brick/wallpaper, baseboards, framed wall paintings, sofa/desk/fireplace props, animated floating sparkles/dust motes — NEVER empty gray boxes).
- Enforce zero moonwalking (`faceDirection`), clamped head yaw (`±37°`), world-space prop aiming (`aimPropAtWorldTarget`), and real sleeping poses (`poseSleep`).

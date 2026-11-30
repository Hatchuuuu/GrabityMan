# GrabityMan — World Detail, Lighting, Cinematography & Visual QA

> **Core Mandate:** Even if the user chooses a minimalist stickman or shadow/silhouette character, the **world around them** must feel rich, cinematic, alive, and unmistakably premium — never empty bare planes or lifeless static rooms.

---

## 1. Mandatory Environmental Richness (Surroundings, Architecture & Props)

- **Grounds & Surfaces (Never Plain Single-Color Planes):**
  - Use procedural illustrated/textured surfaces and layered geometry: wet cobblestone/asphalt with painted lines & glowing puddles, chamfered curbs, textured hardwood floorboards with baseboards & fringed rugs, glossy patterned tiles, marble concourse floors, or grassy paths with stepping stones.
  - Keep **`>= 0.03` unit separation** between every layered surface (floor vs rug trim vs rug vs contact shadows; snow caps vs peaks; lid vs liner) so zero Z-fighting or moiré flickering can occur.
- **Walls, Interiors & Exteriors (Never Bare Walls or Pitch-Black Void Skies):**
  - Replace flat black skies with rich twilight indigo-violet starry sky gradients (`buildSkyDome`) or warm sunlit/sunset sky domes.
  - Dress interiors with wainscoting, vaulted ceiling beams, windows with mullions & feathered volumetric light shafts (`makeSoftBeamTexture`), framed paintings, tapestries, bookshelves, corkboards, warm practical lamps, plants, and stanchions.
  - Dress exteriors with multi-story facades, 3D windowsills, pipes, glowing neon/shop signs, utility poles & sagging wires, cottages with chimney smoke, and layered distant skylines or mountain silhouettes with atmospheric fog (`FogExp2`).
- **Hero Props, Machines & Vehicles (Zero Boxy Primitive Placeholders):**
  - Model hero objects (vehicles, terminals, printers, chests, thrones, gadgets) with multi-part silhouettes: chamfered/beveled frames, glowing screens/gauges, animated moving parts (rollers, scanner bars, wipers, blinking LEDs), cables, and grounded contact shadows.
- **Animated World & Secondary Motion (Never Static):**
  - Every scene must include continuous subtle life: fluttering flags/banners, drifting clouds, warm flickering torch/lamp glow, curling chimney/steam smoke, water glints, floating light dust motes, running footstep dust puffs, sparkles, or celebration confetti bursts.
  - Avoid harsh high-frequency per-frame jitter (e.g., `sin(t * 28)`), which reads as flickering artifacts on video compression.

---

## 2. Two Signature Studio Visual Looks (3D)

Choose based on the project's tone (or let the user pick):

### Look A — Illustrated 3D Ink-Outlined (`renderStyle: "illustrated"`)
- Ideal for punchy comedy, mysteries, stickman/silhouette storytelling, and stylized explainers.
- Apply **`addInkEdges(worldGroup, { threshold: 26 })`** across buildings, furniture, and hero props (automatically sets `polygonOffset` so ink edges never Z-fight).
- Use matte `MeshStandardMaterial` (`roughness: 0.86–0.94`, `metalness: 0.0`) + painted corner ambient occlusion gradients on wall/floor textures.
- Run dual-scale **Soft Optical Bloom** (`createStage(..., { renderStyle: "illustrated", bloomStrength: 0.72 })`) so colored emissives (neon signs, lamps, screens, magic effects) radiate a dreamy glow while white paper props & subtitles stay crisp.
- Lift dark shadows into jewel-toned twilight indigo/plum (`+16–18%` perceptual vibrance) so dark scenes feel inviting rather than muddy.

### Look B — Organic Animated-Film 3D (`renderStyle: "film"`)
- Ideal for cinematic long-form stories, dramatic mysteries, and Pixar/Blender-Cycles-inspired visuals.
- Attach a procedural studio lightbox **`PMREMGenerator` environment map** (`buildStudioEnvMap`) so eyes, hair, metallic buttons, glass, and wet floors catch lush reflections.
- Separate characters with **three-point warm key + golden-amber back-rim + cool-teal fill lighting** (`addFilmLights`) instead of thick black 3D outer shells.
- Enable **Auto-Focus 20-Tap Golden-Angle Bokeh Depth of Field** (`dofEnabled: true`), automatically synced to each shot's `camera.userData.focusDist` so foreground subjects stay razor-sharp while distant lights melt into creamy cinema bokeh.
- Mark transparent beams, sky domes, and contact shadows with `userData.noDepth = true` so depth extraction stays 100% artifact-free.

---

## 3. Dynamic Cinematography Arsenal (Zero Static Boring Frames)

- **Never shoot an entire video in flat close-ups or stagnant wide shots.** Mix wide establishing, medium two-shots, over-the-shoulder, low-angle hero shots, and snappy reaction close-ups.
- **Cut Cadence:**
  - **Short-Form (9:16):** Fresh camera angle or motion every **1.5–3.0 seconds** (**20–28+ dynamic cuts/moves** per 45–60s episode).
  - **Long-Form (16:9):** Average **2.0–3.5 seconds** per beat (**120–220+ cuts/moves** per 8–10 min episode).
- **Mandatory Motion Toolkit (`templates/engine/stage_core.js`):**
  - `camDroneSweep(cam, posPts, lookPts, k, fov0, fov1, bankMax)` — Multi-point 3D Catmull-Rom aerial spline flights with subtle banking roll and FOV sweep.
  - `camCrashZoom(cam, pos0, pos1, lookAt, k, fov0, fov1)` — Exponential ease-out punch zoom (`54° → 22°`) onto shock reveals/clues or sweeping zoom-outs (`22° → 62°`) to unveil scale/danger.
  - `camDollyZoom(cam, pos0, pos1, lookAt, k, fov0, fov1)` — Hitchcock Vertigo dolly-back + FOV zoom-in on peak psychological twist moments.
  - `camWhipPan(cam, pos, look0, look1, k, fov)` — Snappy FOV-punched whip transition between speakers or clues.
  - `camDynamicOrbit(cam, target, r0, r1, ang0, ang1, h0, h1, k, fov0, fov1)` — Variable-radius hero orbit around emotional and climax moments.
  - `camHandheld(cam, pos, lookAt, t, amp)` — Subtle organic documentary breathing on tense beats.
- **Grounded Contact Shadows:** Every character carries `buildContactShadow()` (`y = 0.018`, `depthWrite: false`) right beneath their feet.

---

## 4. Strict Zero-Defect Visual QA Checklist

Before rendering final MP4s, ALWAYS inspect sequential snapshot contact sheets for:
1. **Zero Z-fighting / flickering:** `>= 0.03` unit separation on stacked planes, `shadow.normalBias = 0.032`, `THREE.PCFShadowMap`.
2. **Zero prop/furniture clipping:** Check every walk path against desks, pedestals, chairs, walls, and pillars so feet/limbs never pass through solid geometry.
3. **Narrow 9:16 portrait safety:** Remember portrait width is tight (`halfWidth = dist * tan(fov/2) * 0.5625`). Keep two-shot characters and readable signs comfortably inside the frame with zero foreground props blocking faces.
4. **Outer-border speedlines only:** Keep comic speedline rays strictly outside the center safe area (`x <= 65` or `x >= 1015`, `y <= 190` or `y >= 1460` on 9:16) so rays never slice across faces.
5. **Physical consistency:** Confirm (a) body facing = movement direction, (b) natural head yaw (`±37°`), (c) aimed props/beams hit targets, and (d) sleeping characters are lying down or visibly slumped with closed eyes.

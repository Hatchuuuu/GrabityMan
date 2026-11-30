# GrabityMan — 2D, 2.5D & 3D Technical Production Guide

GrabityMan powers **4 distinct visual dimensions** using one unified deterministic composition pipeline (**HyperFrames + HTML5 Canvas / SVG / Three.js + GSAP**) — zero heavy external 3D DCC apps (like Blender) required, 100% deterministic frame-by-frame rendering via `hf-seek`.

---

## 1. Choosing the Right Dimension Pipeline

| Dimension | Best For | Starter Template | Core Rendering Tech |
|---|---|---|---|
| **2D Stickman / Comic Vector** | Fast comedic skits, explainer videos, storytime, school presentations, rapid iteration | `templates/starter-2d-25d/` | High-DPI HTML5 Canvas (`Stage2D`) + SVG overlays + GSAP easing + `drawCartoonFace` |
| **2.5D Parallax Diorama** | Stylized storytime, dramatic mystery cutscenes, anime-style camera sweeps with 2D characters | `templates/starter-2d-25d/` or hybrid Three.js billboard planes | Multi-depth parallax layers (`depth = 0.2..1.35`), atmospheric fog/beams, camera crash zooms & tilt, foreground bokeh |
| **3D Illustrated Ink-Outlined** | Stylized 3D stickman/silhouette/cartoon comedy & mystery with rich props and glowing bloom | `templates/short-form-9x16/` | Three.js `createStage({ renderStyle: "illustrated" })` + `addInkEdges` + Soft Bloom + `GrabityCharacter` |
| **3D Organic Animated-Film** | Cinematic YouTube long-form episodes, Pixar/Cycles-style lighting, creamy bokeh DOF | `templates/long-form-16x9/` | Three.js `createStage({ renderStyle: "film", dofEnabled: true })` + PMREM + `MeshPhysicalMaterial` + Fresnel rim lights |

---

## 2. 2D & 2.5D Craft Rules (`Stage2D`)

When building **2D** or **2.5D** animations, apply the exact same cinema bar as 3D:
- **Never draw on a plain white/solid background** unless the user explicitly requested minimalist whiteboard style (and even then, add subtle paper grain, contact shadows, prop depth, and dynamic camera framing!).
- **Multi-Plane 2.5D Parallax:** Split every scene into at least **4 depth planes**:
  1. `depth = 0.0`: Atmospheric sky gradient + moon/sun halo + drifting animated clouds.
  2. `depth = 0.35`: Distant mountains, skyline, or tree line tinted into atmospheric haze.
  3. `depth = 0.72`: Midground buildings, interior walls, windows, warm lights, posters, props.
  4. `depth = 1.00`: Action ground plane + grounded contact shadows + articulated characters + interactive props.
  5. `depth = 1.35` *(optional)*: Soft foreground framing silhouettes (leaves, doorframe edge, lamp edge) for instant cinematic depth!
- **2D Camera Cinematography:** Use `stage.setCamera(x, y, zoom, rot)` to execute establishing pan-ins, exponential crash zooms (`zoom: 1.0 → 1.65`), subtle impact camera shakes, and whip-pan blur cuts synced to whoosh SFX.
- **2D Squash, Stretch & Secondary Motion:** Apply `squash` deformation (`0.86..1.14`) on hops/impacts, animate floating dust motes (`drawDustMotes`), and fire outer-border speedlines (`drawOuterSpeedlines`) on peak comedic/action beats.

---

## 3. Critical Three.js + HyperFrames Deterministic Rules (Prevent Silent Render Bugs!)

1. **Always copy BOTH `three.module.js` AND `three.core.js`** from `~/.grabityman/node_modules/three/build/` into your project's `lib/` directory. Copying only `three.module.js` causes runtime import failure in Three.js `0.187+`.
2. **Deterministic `hf-seek` Binding:** Never drive animations with `requestAnimationFrame` or `Date.now()`. Register a pure time function `renderAtTime(t)` via `registerScene(...)`, which listens to `window.addEventListener("hf-seek", e => renderAtTime(e.detail.time))` and exposes `window.__hf.buildReady`.
3. **Shadow Map Type:** Always use `THREE.PCFShadowMap` with `dl.shadow.normalBias = 0.032` and `dl.shadow.mapSize.set(2048, 2048)` — prevents dark lighting glitches and WebGL `texSubImage2D` warnings.
4. **Overflow Stamping:** Stamp full-bleed layers (`#stage`, renderer canvas, overlays, curtains, speedlines, vignette) with `data-layout-allow-overflow` so `hyperframes check` reports `0` false layout overflow errors.
5. **Local Self-Hosted Fonts & Audio:** Bundle `.ttf`/`.woff2` fonts and `audio_master.wav` locally inside the composition folder — **never** rely on live external CDN fetches during headless video rendering.
6. **Sequential QA Execution (CRITICAL):**
   - **NEVER** run `hyperframes check` and `hyperframes snapshot` concurrently in parallel! Always run sequentially:
     ```bash
     # Windows
     "%USERPROFILE%\.grabityman\node_modules\.bin\hyperframes.cmd" check --json > check_report.json 2>&1 && "%USERPROFILE%\.grabityman\node_modules\.bin\hyperframes.cmd" snapshot --at <cut_midpoints>

     # macOS / Linux
     "$HOME/.grabityman/node_modules/.bin/hyperframes" check --json > check_report.json 2>&1 && "$HOME/.grabityman/node_modules/.bin/hyperframes" snapshot --at <cut_midpoints>
     ```
7. **Full HD Render Command:**
   ```bash
   # Short-Form 9:16 or Long-Form 16:9 @ 30fps
   hyperframes render --fps 30 --quality looks -o output/final_video.mp4
   ```
   *(For long-form 8–12 min videos, render modular 45–90s scene compositions cleanly and stitch them losslessly with FFmpeg `concat` + final audio master muxing!)*

# GrabityMan Engine API Cheat Sheet (~900 tok — NEVER read full `templates/engine/*.js`!)

All modules live in `./lib/` after `scaffold_project.py`. Always register `window.__timelines[compId] = { seek(s){ renderAtTime(s); } }; registerScene(renderAtTime);`.

## 1. `stage_core.js` (3D Stage, Lighting, Cameras, Math)
- `createStage(container, { format:"9:16"|"16:9", renderStyle:"film"|"illustrated", dofEnabled:false, bloomStrength:0.45, bloomThreshold:0.78, bloomRadius:0.55, envPreset:"studio_warm"|"noir_night", bgColor:0x0e1629, fov:42 })` → **`{ scene, camera, renderer }`** *(call `renderer.render(scene, camera)` each frame!)*
- `addFilmLights(scene, opts)` / `addDirLight(scene, hex, intensity, pos, castShadow=true, shadowExtent=14)`
- `addInkEdges(root, colorOrOpts)` · `buildSkyDome(topHex, midHex, botHex)` · `buildContactShadow(rx, rz, opacity)`
- **Cameras (exact arg order!):**
  - `setCam(camera, [x,y,z], [lx,ly,lz], fov=null, roll=0)`
  - `camDolly(camera, pos0, pos1, look0, look1, k, fov=null)`
  - `camDroneSweep(camera, [p0,p1,...], [l0,l1,...], k, fov0=50, fov1=36, bankMax=0.045)`
  - `camCrashZoom(camera, pos0, pos1, lookAt, k, fov0=54, fov1=22)`
  - `camDollyZoom(camera, pos0, pos1, lookAt, k, fov0=30, fov1=56)`
  - `camWhipPan(camera, pos, look0, look1, k, fov=38)`
  - `camDynamicOrbit(camera, target, r0, r1, ang0, ang1, h0, h1, k, fov0=40, fov1=32)`
  - `camHandheld(camera, pos, lookAt, t, amp=0.015, fov=null, rollAmp=0.012)`
- **Utils:** `clamp(x,a,b)`, `lerp(a,b,t)`, `smoothstep(e0,e1,x)`, `easeOutExpo(x)`, `easeInOutCubic(x)`, `easeOutCubic(x)`, `sampleBlink(t, seed=0)`, `sampleSpeechForSpeaker(t, cues, speakerId)`, `registerScene(renderAtTime)`

## 2. `character_kit.js` (3D Characters & Glowing Props)
- `new GrabityCharacter({ archetype:"stickman"|"silhouette"|"noodle_3d"|"organic_3d", outfit:"stick"|"trenchcoat"|"puffer_jacket"|"zip_hoodie"|"hoodie_shadow", headgear:"none"|"fedora"|"flat_cap"|"hair_bob"|"hair_swept", bodyColor:0x..., hairColor:0x..., eyeStyle:"standard"|"cream_big"|"glow_slit"|"comic_chibi", eyeColor:"#fde047" })`
  - Props: `.root`, `.headGroup`
  - Methods: `updateFace({ expr, viseme, blink, lookX, lookY, blush, sweat })`, `poseIdle(t, sway=1, holdR=false)`, `poseWalk(t, freq=6.2, holdR=false)`, `poseSleep(t, "lying"|"slumped")`, `faceDirection(dx, dz)`, `lookHeadAtWorldTarget(vec3, maxYaw=0.65)`, `attachProp("left"|"right", mesh, offset, rot)`, `aimPropAtWorldTarget("left"|"right", worldVec3)`, `setSquash(sqY)`
- Props: `buildLanternJarProp(opts)`, `buildGlowGadgetProp(colorHexOrOpts)`, `addSmoothOutline(mesh, thickness, color)`, `makeRoundedBoxGeo(w, h, d, r, bevel)`

## 3. `face_and_textures.js` (Procedural Textures & Faces)
- `makeTileFloorTexture(colA, colB, repeat=6)` · `makeBrickTileTexture(tileA, tileB, stripeHex, rx=4, ry=2)` · `makeIllustratedWallTexture(top, mid, bot)` · `makeSoftFabricTexture(base, accent)` · `makePaintedHairTexture(base, mid, hi)` · `makeSoftBeamTexture(rgb, peakAlpha, fadeSides)` · `drawCartoonFace(ctx, w, h, opts)`

## 4. `stage_2d_25d.js` (2D / 2.5D & Flat-Toon 360° Engine)
- `const s = new Stage2D(container, { format:"9:16"|"16:9" | width, height })`
- `s.setCamera(x, y, zoom, rot)` · `s.drawLayer(depth, (ctx, w, h) => ...)` · `s.drawSkyBackdrop(t, pal)` · `s.drawDustMotes(t, n, col)` · `s.drawOuterSpeedlines(t, intensity, col)`
- `s.drawCharacter2D({ archetype:"flat_toon"|"hoodie_shadow"|"chibi_comic"|"noir_shadow"|"stickman"|"vector_2d", x, y, scale, facing, t, squash, ... })`
  - **`flat_toon` options:** `turn: 0..360` (or `view: "front"|"three_quarter"|"side"|"back_three_quarter"|"back"|"left_back_three_quarter"|"left_side"|"left_three_quarter"`), `headShape:"round"|"square"|"blob"|"egg"|"bighead"`, `outfit:"none"|"hoodie"|"tshirt"|"suit"|"cloak"`, `limbStyle:"stick_thin"`, `torsoShape:"capsule"`, `ambientShade:true|false`, `hair:"none"|"spiky"|"messy"|"bob"|"long"|"bun"|"cap"`, `headwear:"beanie"|"wizard"|"fedora"|"headphones"|"crown"`, `glasses`, `shades`, `brows`, `blush`, `mustache`, `backpack`, `eyeStyle:"dots"|"round_white"`, `expr:"neutral"|"happy"|"surprised"|"angry"|"sad"|"smug"|"laugh"|"sleep"`, `viseme:"A".."H"|"X"`, `pose:"idle"|"walk"|"run"|"wave"|"point"|"shrug"|"sit"|"think"|"cheer"`, `seat:true|false`, `groundShadow:true|false`, `mark:"sweat"|"exclaim"|"question"|"heart"|"anger"|"sparkle"|"zzz"|"bulb"`, `markT`, `extras(ctx, info)`
- `s.drawTurnaround(opts, { mode:"full8"|"classic5", y, gap, scale, labels:true })` · `s.drawEmotionMark(type, x, y, { t, dur, scale, ink })`
- `FLAT_PRESETS`: `stickman`, `roundHead`, `blob`, `squareHead`, `bigHead`, `coolGuy`, `girl`, `hooded`, `nerd`, `elder`, `wizard`, `detective`, `gamer`, `king`, `beanie`

## 5. `flat_3d_bridge.js` (V3 Hybrid 2D-in-3D Cinema Bridge)
- `const c3d = createFlatCharacterIn3D({ resolution:1024, heightWorld:2.35, castShadow:true })` → `{ root, mesh, contactDisc, stage2d, texture, update(drawFnOrOpts, camera) }`
- `addSunbeamShafts(scene, { count:3, color:0xffe6a8, opacity:0.14, origin:[-2.1,3.1,-1.6], angleZ:-0.46 })`

## 6. `captions_hud.js`, `cinematic_fx_v2.js` & `audio/timeline_data.js`
- `const ui = createOverlayUI(container, { format:"9:16"|"16:9", captionStyle:"viral_clean"|"box", wordsPerBeat, speakers })` *(defaults to `"viral_clean"` on ALL modes & formats — bold white + thick black outline, zero box: **1 word only** on `9:16`, **1–2 words** on `16:9`)*
  - `ui.setSubtitle(line, t, words)` · `ui.setHudBadge(label, value, alpha, urgent)` · `ui.setChapter(act, title, alpha)` · `ui.setFadeBlack(a)` · `ui.setFlash(a, hex)`
- **`cinematic_fx_v2.js` (`flat_toon_v2` post-production & motion graphics):**
  - `const fx = createCinematicFX(rootEl, { format:"9:16"|"16:9", stageEl })`
  - `fx.clear()` · `fx.drawSunAtmosphere(t, { x, y, strength, particles })` · `fx.applyTransitions(t, [{ time, dur, type:"whip_left"|"whip_right"|"whip_up"|"zoom_blur"|"light_sweep"|"graphic_wipe"|"glitch"|"impact_flash" }], shake)`
  - `fx.drawLocationTag(t, s, e, { kicker, title, accent })` · `fx.drawAnimatedMapCard(t, s, e, { title, pinLabel, x, y })` · `fx.drawCalloutArrow(t, s, e, { label, sublabel, boxX, boxY, targetX, targetY, bg })` · `fx.drawComicBurst(t, s, e, { text, x, y, fill })` · `fx.drawStatCounter(t, s, e, { label, fromVal, toVal, suffix, x, y })`
- **Audio sync (zero JSON paste!):** `import { TIMELINE, sampleTimeline } from "./audio/timeline_data.js";` → `const { line, viseme } = sampleTimeline(t);`

# GrabityMan — Flat 2D Style, 360° Reference Analysis & Emotion Marks

The **flat 2D look** is the viral Shorts/Reels stickman & explainer look: white (or flat-colored) head, **one uniform thick black outline**, crisp dot/oval eyes, flat-color outfit, **zero gradients / zero glow / zero shading**, snappy cuts, and natural movement across **full 360° turn-around views** (`0°` Front → `45°` 3/4 → `90°` Side → `135°` Back 3/4 → `180°` Back → `225°` Back L → `270°` Side L → `315°` 3/4 L). It is built directly into `stage_2d_25d.js` as the `flat_toon` archetype.

---

## 1. When to Use It (Auto-Pick)
Use `flat_toon` whenever the user:
- uploads a **2D flat character image, stickman drawing, character sheet, or screenshot**;
- shares a **reference video or Shorts/Reels link** featuring flat 2D/stickman characters;
- asks for *"flat 2D"*, *"stickman"*, *"minimal"*, *"explainer style"*, *"like this reference"*, or *"keep it a flat stick"*.

> **STRICT ANTI-DRIFT LAW:** **NEVER** upgrade or morph a flat 2D / stickman reference into chibi, 3D, glossy, rim-lit, shadowed, or painterly art! It MUST stay **100% flat 2D** like the user's original reference while moving naturally (`walk`, `run`, `sit`, `turn: 0..360`, `wave`, `point`, `shrug`, `think`, `cheer`). Keep GrabityMan's rich surroundings, props, camera choreography, and dense foley SFX completely intact unless the user explicitly asks for minimalist backdrops.

---

## 2. Mandatory 360° Reference Character Analysis Protocol

Whenever a user sends ANY 2D flat character reference image (or video link), execute ALL **4 steps** before animating scenes:

### Step 1 — Inspect the Reference Image / Frames
- **Image reference:** Open it via `read_file` and measure exact visual geometry.
- **Video / Shorts link:** If `yt-dlp` + `ffmpeg` are available, download and extract ~12 frames (`ffmpeg -i ref.mp4 -vf fps=1,scale=540:-1 ref_%02d.jpg`) and inspect them via `read_file`. If the link cannot be fetched, state that in 1 line and ask for 3–4 screenshots — never guess silently.

### Step 2 — Extract a Structured 360° Character Spec (All Angles!)
Deduce how the flat reference projects across all 360° while preserving **exact flatness, proportions, and uniform ink outline (`strokeColor`, `lineWidth`)**:
1. **Core Identity & Proportions:** `headShape` (`round|square|blob|egg|bighead`), head:body ratio, `lineWidth`, `strokeColor`, `headColor`, `bodyColor`, `outfit` (`none` for pure stickman | `hoodie` | `tshirt` | `suit` | `cloak`), `eyeStyle` (`dots|round_white`), brows, mouth style.
2. **Front (`0°`) & 3/4 (`45°` / `315°`):** Exact front features (hoodie drawstrings/pocket, tie/collar, glasses/shades, hair bangs, cap brim, front badges/logos).
3. **Side Profile (`90°` / `270°`):** Clean single-eye flat profile, cap brim extending forward along facing direction, glasses/shades temple arm stretching back toward ear, backpack/cape peeking behind torso, far arm/leg depth-ordered behind torso, knees projecting forward cleanly when `pose: "sit"`.
4. **Back (`180°`) & Back-3/4 (`135°` / `225°`):** Face completely hidden, back-of-head hair coverage or snapback cap cutout, folded hoodie flap on upper back or suit center seam, backpack rendered cleanly ON TOP of the back with straps.
5. **Custom Reference Features (`extras(ctx, info)`):** For any unique feature not built into presets (cat ears, antennae, tail, cape, scarf, badge, weapon, pet/robot antenna), write a flat-inked `extras(ctx, info)` callback using `info` (`{ yaw, deg, c, s, ac, as, sgn, backView, sideView, hy, headW, headH, shY, hipY, ink, LW }`) so the custom feature rotates accurately through all 360°!

### Step 3 — Render & Visually Verify a 360° Model Sheet (`drawTurnaround`)
Before building the full episode, render a quick turnaround verification sheet (`stage.drawTurnaround(charOpts, { mode: "full8", labels: true })`) and inspect it via `read_file` side-by-side against the user's reference image:
- [ ] `0° FRONT` matches the user's uploaded reference silhouette, line weight, face, and colors (zero accidental chibi/3D drift).
- [ ] `45°` / `90°` / `270°` / `315°` side & 3/4 views read cleanly as the exact same flat character walking, sitting, or turning.
- [ ] `135°` / `180°` / `225°` back views hide the face cleanly and project hair, hood, cap, and backpack/accessories accurately.

### Step 4 — Animate Naturally Across All 360°
- Smoothly animate `turn` (`0` → `360`) when a character turns around, enters from the side (`turn: 90` or `270`), talks in `3/4` (`45` / `315`), looks away (`180`), or sits (`pose: "sit"`).
- Always keep movement velocity aligned with facing/turn direction (zero moonwalking!).

---

## 3. Full `flat_toon` API (`stage_2d_25d.js`)

```js
import { Stage2D, FLAT_PRESETS } from "./stage_2d_25d.js";

stage.drawCharacter2D({
  archetype: "flat_toon",
  ...FLAT_PRESETS.roundHead,          // optional 1-line preset base (15 built-in)
  x: 0, y: 240, scale: 1.0, facing: 1, t, squash: 1.0,

  // 360° View / Turn-Around (use named view OR smooth continuous degrees 0..360!)
  view: "front",                      // front|three_quarter|side|back_three_quarter|back|left_back_three_quarter|left_side|left_three_quarter
  turn: 45,                           // overrides `view` — smoothly animatable 0..360°

  // Look & Flat Proportions
  headShape: "round|square|blob|egg|bighead",
  outfit: "none|hoodie|tshirt|suit|cloak", // none = pure flat stickman!
  bodyColor: "#2f6fe0", headColor: "#ffffff", strokeColor: "#111218", lineWidth: 7,
  hair: "none|spiky|messy|bob|long|bun|cap", hairColor: "#15161c", hatColor: "#d33a3a",
  headwear: "beanie|wizard|fedora|headphones|crown",
  glasses: false, shades: false, brows: false, blush: false, mustache: false,
  backpack: false, packColor: "#e63946",

  // Acting, Poses, Lip-Sync & Auto-Blink
  eyeStyle: "dots|round_white",
  expr: "neutral|happy|surprised|angry|sad|smug|laugh|sleep",
  viseme: "A-H|X",                    // Rhubarb lip-sync drives mouth across front, 3/4, and side!
  // omit `blink` for natural auto-blink every ~3.4s, or set blink: 0..1 explicitly
  pose: "idle|walk|run|wave|point|shrug|sit|think|cheer",
  seat: true, seatColor: "#c58b4e",   // when pose === "sit" (set seat: false for custom chair/desk)

  // Pop-in Flat Emotion Marks (easeOutBack bounce + wobble + fade-out, never mirrored!)
  mark: "sweat|exclaim|question|heart|anger|sparkle|zzz|bulb",
  markT: 0.55,                        // seconds since mark popped in (0..markDur)
  markDur: 1.8,                       // total display duration (default 1.8s)

  // Custom 360°-aware reference accessories (ears, antennae, tail, logo, cape, prop)
  extras: (ctx, info) => { /* uses info.c, info.s, info.sgn, info.backView, info.hy, info.ink, info.LW */ },
});
```

### Standalone Helpers
- **360° Model Sheet:** `stage.drawTurnaround(charOpts, { mode: "full8", y: 0, gap: 190, scale: 0.6, labels: true })` (or `mode: "classic5"` for `0°–180°`).
- **Standalone Pop-In Mark Anywhere:** `stage.drawEmotionMark("exclaim", worldX, worldY, { t: markAge, dur: 1.6, scale: 1.0 })`.
- **15 One-Line Presets (`FLAT_PRESETS`):** `stickman`, `roundHead`, `blob`, `squareHead`, `bigHead`, `coolGuy`, `girl`, `hooded`, `nerd`, `elder`, `wizard`, `detective`, `gamer`, `king`, `beanie`.

---

## 4. Reference-Sheet Quick Mapping Table

| Reference Sheet Character | Exact `flat_toon` Recipe |
|---|---|
| Classic stickman | `...FLAT_PRESETS.stickman` (`headShape:"round", outfit:"none"`) |
| Round-head hoodie kid | `...FLAT_PRESETS.roundHead` (`hair:"cap", backpack:true` optional) |
| Minimalist blob | `...FLAT_PRESETS.blob` |
| Square head | `...FLAT_PRESETS.squareHead` |
| Big head / small body | `...FLAT_PRESETS.bigHead` |
| Tall & thin stick | `...FLAT_PRESETS.stickman, squash: 0.9` |
| Cool guy (sunglasses + suit) | `...FLAT_PRESETS.coolGuy` |
| Girl (long hair / bun) | `...FLAT_PRESETS.girl` (or `hair:"bun"`) |
| Detective | `...FLAT_PRESETS.detective` |
| Nerd (glasses) | `...FLAT_PRESETS.nerd` |
| Hooded figure | `...FLAT_PRESETS.hooded` |
| Elder / old man | `...FLAT_PRESETS.elder` |
| Wizard / fantasy | `...FLAT_PRESETS.wizard` |
| Gamer (headphones) | `...FLAT_PRESETS.gamer` |
| King / royal | `...FLAT_PRESETS.king` |
| Alien / robot / cat / custom | Start from nearest preset (`headColor: "#7ed957"` alien, `shades: true` robot visor, etc.) + draw ears/antennae/tail cleanly in `extras(ctx, info)` with identical `ink` & `LW` so they rotate cleanly in 360°! |

---

## 5. Viral Hybrid 2.5D Cinema Mode (Flat Stick-Cartoon Characters inside Real Sunlit 3D Worlds!)

When the user wants viral **Ricks-Clips / Paint-Meets-3D Cinema** quality (flat 2D ink-outlined stick-cartoon characters living inside a rich, warm, textured 3D world with real sunlight shafts, floor shadows, camera moves, punchy storyteller voiceover, and clean 1–2 word outlined captions):

1. **Real 3D Sunlit World (`stage_core.js` + `flat_3d_bridge.js`):**
   - Build the room/street/lab in **Three.js** with rich procedural wood plank floors, damask/tiled walls, wainscoting, hanging glowing pendant lights + soft bloom, real 3D desks/counters/stools/chalkboards/bottles, and slanted volumetric window sunbeams (`addSunbeamShafts(scene)`).
2. **2D Flat Stick-Cartoon Cast Mounted in 3D (`createFlatCharacterIn3D`):**
   - Render the user's flat 2D reference character onto a `1024×1024` alpha-cutout Three.js plane (`flat_3d_bridge.js`) with **`limbStyle: "stick_thin"`, `torsoShape: "capsule"`, `ambientShade: true`** (sleek thin stick arms & legs with ball fists + subtle cool ambient edge shading so the 2D character sits naturally inside 3D lighting while staying **100% 2D flat hand-inked**, casting real 3D shadows on the sunlit floorboards, sitting on real 3D stools, and standing behind real 3D counters!).
3. **Clean Viral Captions (`captions_hud.js` → `captionStyle: "viral_clean"` — default on `9:16`):**
   - **Zero dark card box!** Bold heavy white sans-serif (`Arial Black`, thick solid black outline + drop shadow), **1–2 punchy words at a time** popping smoothly in the lower-center safe zone.
4. **Theatrical Storyteller Voiceover (`Qwen3-TTS 1.7B CustomVoice` when Full Studio is available):**
   - Always use **`--engine qwen_custom`** (or `auto`) in Full Studio mode with lively, expressive storytelling `instruct` cues (`"Energetic, witty, fast-paced viral storyteller with crisp pitch emphasis"`), tight `0.08–0.22s` inter-line pacing, rich layered foley SFX, sidechain-ducked upbeat BGM, and `-16.8 LUFS` punchy broadcast mastering!


# GrabityMan — Modular Character Archetype System & Acting Rules

> **Core Mandate — Zero Forced Character Copying:** GrabityMan **never** locks creators into one predefined character look. Every classmate can choose **any** of the flagship studio styles below — or mix & match outfits, headgear, skin tones, eye styles, and props — while preserving 100% of GrabityMan's living worlds, lighting, cinematography, audio, and physical QA standards.

---

## 1. Ready-to-Render Character Archetype Matrix

| Archetype | Dimension | Visual Look | Engine Preset (`Stage2D` / `GrabityCharacter`) |
|---|---|---|---|
| **1. Classic Stickman** | 2D / 2.5D / 3D | Razor-sharp minimalist line/tube figure, expressive face & optional scarf/hat | `archetype: "stickman"` |
| **2. 2D Rim-Lit Hoodie Shadow ("Blackman" Style)** | 2D / 2.5D / 3D | Jet-black head & fists, warm golden rim-light outline hugging the silhouette, crimson/custom hoodie with bunched back hood, kangaroo pocket, white drawstrings & big warm-cream cartoon eyes | `Stage2D`: `archetype: "hoodie_shadow"`, `rimColor: "#f5cb86"`, `eyeStyle: "cream_big"` |
| **3. 2D Hand-Inked Chibi Storyteller** | 2D / 2.5D | Squishy wide chibi head with warm paper gradient, soft rosy hatched cheek blush, cozy brown flat cap + hair sideburn, coat + vest + tie, dark-brown hand-inked contours & smug asymmetrical half-lidded eyes | `Stage2D`: `archetype: "chibi_comic"`, `eyeStyle: "comic_chibi"` |
| **4. 3D Noir Shadow Detective** | 3D Illustrated / Film | Matte dark silhouette in wide-brim fedora with crimson hatband, double-breasted trenchcoat with **glowing gold buttons & pocket-watch chain**, **bloom-catching glowing amber slit eyes**, holding a **warm glowing lantern jar** (`buildLanternJarProp`) | `GrabityCharacter`: `archetype: "silhouette"`, `outfit: "trenchcoat"`, `headgear: "fedora"`, `eyeStyle: "glow_slit"` |
| **5. 3D Organic Animated-Film Character** | 3D Film (`renderStyle: "film"`) | Soft Pixar/Blender-Cycles satin skin (`MeshPhysicalMaterial`), sculpted silky bob or swept hair (`hair_bob` / `hair_swept`), quilted **puffer jacket + plush golden scarf** OR **orange zip hoodie + zipper/drawstrings/backpack straps**, holding a **glowing cyan gadget** (`buildGlowGadgetProp`) casting real cheek bounce light | `GrabityCharacter`: `archetype: "organic_3d"`, `outfit: "puffer_jacket" | "zip_hoodie"`, `headgear: "hair_bob" | "hair_swept"` |
| **6. 3D Stylized Noodle-Limb / Custom** | Any | Matte stylized cartoon character with **any** skin tone, welded smooth-normal `BackSide` ink outlines (`addSmoothOutline`), or completely custom robots/animals/mascots wired to `drawCartoonFace` + aiming gates | `archetype: "noodle_3d"` or custom group |

---

## 2. Copy-Paste Studio Recipes (`character_kit.js` & `stage_2d_25d.js`)

```javascript
// 1. 3D Noir Shadow Detective + Glowing Lantern Jar (real warm PointLight!)
const detective = new GrabityCharacter({
  archetype: "silhouette",
  outfit: "trenchcoat",
  headgear: "fedora",
  eyeStyle: "glow_slit",
  eyeColor: "#fde047",
});
detective.attachProp("right", buildLanternJarProp({ glowColor: 0xffd166, lightIntensity: 3.6 }), [0, 0.08, 0.08]);

// 2. 3D Organic Animated-Film Hero (Teal Puffer + Purple Bob Hair + Glowing Cyan Gadget!)
const maya = new GrabityCharacter({
  archetype: "organic_3d",
  outfit: "puffer_jacket",
  bodyColor: 0x1b998b,
  accentColor: 0xfacc15,
  headgear: "hair_bob",
  hairColor: "#7e3faf",
});
maya.attachProp("right", buildGlowGadgetProp({ glowColor: 0x38bdf8, lightIntensity: 2.8 }), [0, 0.06, 0.12]);

// 3. 3D Organic Animated-Film Partner (Orange Zip Hoodie + Backpack Straps + Swept Hair!)
const leo = new GrabityCharacter({
  archetype: "organic_3d",
  outfit: "zip_hoodie",
  bodyColor: 0xe3552b,
  headgear: "hair_swept",
  hairColor: "#6b4027",
  backpackStraps: true,
});

// 4. 2D/2.5D Rim-Lit Hoodie Shadow & Hand-Inked Chibi Comic (Stage2D)
stage.drawCharacter2D({ archetype: "hoodie_shadow", bodyColor: "#c9382b", rimColor: "#f5cb86", expr: "happy", pose: "walk", t });
stage.drawCharacter2D({ archetype: "chibi_comic", hatColor: "#734f36", bodyColor: "#4f6d7a", expr: "smug", pose: "idle", t });
```

---

## 3. Expressive Face, Lip-Sync & Hair Craft (`face_and_textures.js`)

- **4 Built-In Eye Styles:** `"standard"`, `"cream_big"` (warm cream wide eyes on shadow heads), `"glow_slit"` (luminous bloom-ready slit eyes), and `"comic_chibi"` (hand-inked smug eyes + rosy hatched blush).
- **12 Expressions + Rhubarb `A–H`/`X` Visemes:** `neutral`, `happy`, `angry`, `confused`, `suspicious`, `shocked`, `terrified`, `embarrassed`, `smug`, `crying`, `evil_grin`, `deadpan`, plus natural blinking (`sampleBlink`), eye glances (`lookX`, `lookY`), and subtle speaking head-nods.
- **Hair Clearance (3D):** Keep skull-hugging hair volumes at `r >= headRadius + 0.016` so hair never clips or Z-fights the skull.

---

## 4. Four Non-Negotiable Physical Consistency Rules (Zero Unnatural Poses)

1. **Body Facing = Movement Direction (Zero Moonwalking):** Always align `faceDirection(dx, dz)` (3D) or `facing` sign (2D) with the actual displacement velocity vector `Math.atan2(dx, dz)`.
2. **No Owl-Neck Head Twists:** Keep head yaw strictly within natural human limits (`±0.65 rad` / `±37°`) via `lookHeadAtWorldTarget(target, 0.65)`. Never walk away from camera while twisting the head 180° backward.
3. **True 3D World-Space Prop & Gaze Aiming:** Aim flashlights, lanterns, wands, cameras, and pointing arms directly at world targets via `aimPropAtWorldTarget(handSide, targetWorldPos)`.
4. **Sleeping & Resting Pose Continuity (Mandatory):** Whenever a character is sleeping, napping, or unconscious, **NEVER** leave them standing upright with open eyes — always call `poseSleep(t, "lying" | "slumped")` with `blink = 1.0` closed eyelids.

---

## 5. Rich Character & Background Acting

- Pair dialogue punchlines and twists with physical punctuation (lean-ins, brow shifts, double-takes, squash-and-stretch `setSquash(0.86..1.14)`, hand gestures).
- Animate background characters reactively and keep held papers/props cleanly framed above caption safe zones.


## 6. Flat 2D lat_toon (Reference-Matched Explainer Style)
Clean flat white-head / uniform-outline / dot-eye characters (stickman, round-head, square-head, blob, hooded, glasses, etc.). Full options + 20 preset recipes: [flat-2d-reference-matching.md](flat-2d-reference-matching.md).

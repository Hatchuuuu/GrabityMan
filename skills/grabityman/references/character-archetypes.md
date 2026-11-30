# GrabityMan — Modular Character Archetype System & Acting Rules

> **Core Mandate — Zero Forced Character Copying:** GrabityMan **never** forces users into a single predefined character look. Always ask or infer the exact character style the user wants (stickman, shadow/silhouette, 2D comic, 3D cartoon, organic film, mascot, or custom) while preserving 100% of GrabityMan's rich surroundings, lighting, cinematography, audio, and physical QA standards.

---

## 1. The 6 Character Archetypes

| Archetype | Best Dimension | Visual Look | Starter Engine Option |
|---|---|---|---|
| **1. Classic Stickman** | 2D / 2.5D / 3D | Pure minimalist line/tube figure (black, white, or neon), clean round head, expressive cartoon eyes & mouth, optional signature hat/scarf/prop | `archetype: "stickman"` |
| **2. Shadow / Silhouette ("Blackman" Style)** | 2D / 2.5D / 3D | Solid jet-black or colored silhouette body with crisp luminous white/colored expressive eyes (`faceTheme: "glow_light"`), punchy comedic poses, bold colored accessory (scarf, crown, glasses, cape) | `archetype: "silhouette"` |
| **3. 2D Vector / Comic Rig** | 2D / 2.5D | Crisp inked vector body, customizable skin tone & layered clothing, bold outlines, squash-and-stretch smears, frame-accurate Rhubarb visemes | `Stage2D` with `archetype: "vector_2d"` |
| **4. 3D Stylized Noodle-Limb** | 3D Illustrated | Matte stylized character (~2.0 units tall) with **any** skin tone/head shape, curved `LatheGeometry` layered outfits (lapels, belts, badges, pockets, pouches), parallel-transport `ArticulatedLimb` tubes (zero knee/elbow twist), welded smooth-normal `BackSide` ink outlines (`addSmoothOutline`) | `archetype: "noodle_3d"` |
| **5. 3D Organic Animated-Film** | 3D Film | Warm Pixar/Blender-Cycles feel using `MeshPhysicalMaterial` (satin skin with subtle sheen, silky sculpted hair with clearcoat, velvety cloth sheen, rounded beveled attire via `makeRoundedBoxGeo`). **Zero harsh black outer shell** — separate from background using warm golden-amber & cool-teal Fresnel rim lighting | `archetype: "organic_3d"` |
| **6. Custom User-Defined Look** | Any | Robots, animals, anime-lite, chibi, floating objects, voxel/pixel, or brand mascots built directly to the user's description using the same animation & QA rigging rules | Custom group wired to `faceDirection`, `lookHeadAtWorldTarget`, `aimPropAtWorldTarget`, `drawCartoonFace` |

---

## 2. Outfit, Detail & Articulation Standards

- **Never use flat single-color boxes for clothing or stiff robotic walks.**
- **Layered 3D/2D Attire:** When a character wears clothes, layer recognizable silhouette details (zippers/pull tabs, drawstrings, rolled cuffs, collars/lapels, sashes/belts/buckles, pouches, hats with beveled visors, glasses, watches, badges).
- **Hair Clearance (3D):** Separate skull-hugging hair volumes with positive radial clearance (`r >= headRadius + 0.014`) so hair never Z-fights the skull or leaves bowl-cut seams.
- **Articulated Motion:**
  - Walks & runs use real stride weight shift, knee/elbow bend, opposite arm swing, heel-toe foot tilt, hip bob, and slight forward lean.
  - Use subtle squash-and-stretch (`setSquash(0.86..1.14)`) on hops, impacts, double-takes, and surprise reactions.
- **Expressive Face & Lip Sync (`drawCartoonFace`):**
  - 12 crisp expressions: `neutral`, `happy`, `angry`, `confused`, `suspicious`, `shocked`, `terrified`, `embarrassed`, `smug`, `crying`, `evil_grin`, `deadpan`.
  - Asymmetrical eyebrows for `smug`, `suspicious`, `confused`, and `angry`.
  - Natural periodic blinking (`sampleBlink`), directional eye glances (`lookX`, `lookY`), subtle speaking head-nods, sweat drops/cheek blush on comic tension beats, and compact Rhubarb `A–H`/`X` visemes.
  - On dark/silhouette characters, automatically use `faceTheme: "glow_light"` so eyes, brows, and mouths pop effortlessly at 100% legibility.

---

## 3. Four Non-Negotiable Physical Consistency Rules (Zero Unnatural Poses)

Every single character in every single frame MUST pass these 4 checks before final render:

1. **Body Facing = Movement Direction (Zero Moonwalking):**
   - Whenever a character walks or runs, their facing angle (`root.rotation.y` in 3D via `faceDirection(dx, dz)`, or horizontal `facing` sign in 2D) **must** align with their actual displacement vector `Math.atan2(dx, dz)`. Never slide a character sideways or backwards relative to where their torso and feet face.
2. **No Owl-Neck Head Twists:**
   - Keep head yaw relative to the torso strictly within natural human limits (`±0.65 rad` / `±37°`) via `lookHeadAtWorldTarget(target, 0.65)`. Never walk a character's body away from camera while twisting their face 180° backward toward camera — turn the whole body or position the camera on the destination side.
3. **True 3D World-Space Prop & Gaze Aiming:**
   - Any aimed prop (flashlight beam, pointing arm, wand, camera, tool, weapon, magnifying glass) or character eye-line **must** be aimed in world space directly at its target (`aimPropAtWorldTarget(handSide, targetWorldPos)`), never left at guessed local Euler angles that miss the target or point off-screen.
4. **Sleeping & Resting Pose Continuity (Mandatory):**
   - Whenever a character is **sleeping, napping, dozing off, or unconscious**, **NEVER** leave them standing upright with open eyes!
   - Place them **horizontally lying on a modeled bed, couch, or floor** (`poseSleep(t, "lying")` with pillow/blanket and gentle breathing rise-and-fall) OR **visibly slumped/hunched sitting/leaning** (`poseSleep(t, "slumped")`, bowed head `headGroup.rotation.x >= 0.45`, drooping arms).
   - Force eyes **100% closed** (`blink = 1.0` downward-curved closed eyelids) and optionally pair with subtle floating `Zzz` cues.

---

## 4. Rich Character & Background Acting

- **Every dialogue accent gets physical punctuation:** pair punchlines and twists with a matching lean-in, brow shift, double-take, flinch, or hand gesture follow-through.
- **Alive Background Cast:** Crowd/background characters react in rhythm (marching, saluting, turning heads toward commotion, gasping).
- **Physical Prop Interaction:** Dropped props bounce realistically, characters peek around actual 3D pillars/doorframes rather than empty air, and held notes/posters stay cleanly framed above the caption safe zone.

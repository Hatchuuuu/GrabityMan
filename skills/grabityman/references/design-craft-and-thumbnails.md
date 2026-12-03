# GrabityMan — Design Craft Floor (Impeccable) & High-CTR Multi-Style Thumbnails

> **NON-NEGOTIABLE QUALITY MANDATE:** Never deliver flat primitive HTML Canvas cartoons or raw unstyled WebGL screenshots as video thumbnails! Every GrabityMan Short-Form (`9:16`) and Long-Form (`16:9`) thumbnail MUST be generated in **ultra-polished, cinematic illustrated-3D / painted movie-poster quality** using Antigravity's **`image-generator`** subagent (grounded in the episode's exact character design), with **100% original art direction matched to the story** — never locked into a single repetitive template.

---

## 1. The Multi-Style High-CTR Thumbnail Arsenal (8 Proven Archetypes — Pick What Hooks Best!)

Choose whichever layout, mood, lighting, and visual contrast creates the strongest **0.5-second curiosity gap** for the video — or invent a fresh hybrid:

| # | Archetype | Visual Hook & Lighting Signature | Best For |
|---|---|---|---|
| **1** | **Rainy Mystery & Clue Reveal** | Warm-amber vs cool-cyan rim light, volumetric rain/mist, oversized shocked foreground close-up, blurred reacting ally midground, dramatic glowing doorway/silhouette in background | Suspense, urban mysteries, paranormal thrillers |
| **2** | **Power-Pose Boss / Royal Smug** | Rich warm-gold key light (throne/desk/spotlight) vs deep royal-blue depth backdrop, confident chin-rest grin, plush velvet/metallic textures, bold curiosity twist | Comedy drama, historical twists, villain/boss stories |
| **3** | **Glowing Portal / Forbidden Door** | Deep obsidian shadows cut by a blazing volumetric shaft of warm gold or cyan light from a cracked door/vault, silhouette or hoodie hero peeking with wide eyes | Short-form hooks, creepy-cool mysteries, cliffhangers |
| **4** | **Calm Foreground vs Chaotic Backdrop** | Smug deadpan foreground character sipping coffee/smiling completely unbothered while explosive cinematic chaos (meteor, fire, flying papers, panicked crowd) erupts behind glass | Storytime comedy, chibi skits, relatable school humor |
| **5** | **Versus / Rival Face-Off** | High-energy diagonal warm-gold vs electric-cyan clash, two opposing characters/stickmen mid-action or locked in intense glare, dynamic motion sparks & rim glow | Action stickman fights, rivalries, plot-twist showdowns |
| **6** | **Macro Impossible Object** | Oversized hyper-detailed glowing/impossible prop filling half the frame with realistic reflections, paired with a tiny or side-peeking stunned character | Tech/science explainers, mind-bending twists |
| **7** | **Before → After / Split-World** | Dramatic glowing diagonal or vertical rift contrasting two opposite worlds (`Ordinary Sunlit` vs `Shadow Dimension`, `Day 1` vs `Day 100`) | Sci-fi, time loops, challenges, transformations |
| **8** | **Clean Editorial Movie Poster** | Curated 2–3 color cinema palette, soft f/1.8 bokeh, dramatic negative space, bold minimal 1–3 word title — zero cluttered stickers | Animated short films, showcase projects, documentaries |

---

## 2. How to Prompt `image-generator` for Viral Painted-3D Thumbnail Quality

Every thumbnail prompt passed to `image-generator` MUST specify ALL **6 Cinematic Craft Pillars** (this is what separates viral 10M-view thumbnails from cheap flat graphics):

1. **Tactile Render Craft:** Explicitly direct *"cinematic illustrated-3D Pixar-meets-comic rendering, realistic sculpted fabric folds, individual stylized hair strands, soft satin skin sheen, crisp inked expressive eyes with bright glossy catchlights, rich textured surfaces (wet asphalt, velvet, brushed gold, weathered paper)"*.
2. **Dramatic Complementary Rim Lighting:** Always pair two opposing cinema light temperatures — e.g., **warm golden-amber key/rim** vs **cool steel-cyan or deep cobalt shadow fill** — so characters pop off the background instantaneously even at tiny mobile size.
3. **True 3-Plane Depth of Field (`f/1.8` Cinema Bokeh):** Separate Foreground (oversized razor-sharp hero / signature prop), Midground (secondary reaction or action slightly softened), and Background (atmospheric mist, glowing practical lights, rain/sparks, silhouette hook).
4. **Exaggerated Instant Emotion:** Huge unmistakable facial reads (shocked wide eyes, smug asymmetrical side-eye, terrified sweat drops, mischievous grin, or piercing glowing amber slit eyes on shadow characters) — readable in **0.3 seconds** on a phone screen.
5. **MANDATORY Pre-Generation Thumbnail Curiosity-Gap, Grammar & Punctuation Audit:**
   - **ANALYZE the wording BEFORE generating!** Never slap vague quotes, clunky sentences, or mismatched punctuation onto a cover!
   - **Instant Click-Curiosity Law (NEVER Vague Inside-Quotes!):** A stranger scrolling their feed MUST understand the intriguing question or conflict in **0.3 seconds** and want to CLICK! **NEVER** use vague standalone dialogue like `"JUST A LITTLE?!"` that leaves viewers confused — use a **crystal-clear curiosity-gap headline** (`"WHY BARBERS ALWAYS CUT TOO MUCH?"`, `"WHY IS MILK AT THE BACK?"`, `"WHY PLANES HAVE THIS HOLE?"`, `"THE \$87 MILK TRAP!"`, `"NEVER DO THIS AT 3 AM!"`).
   - **Natural Native Grammar & Exact Punctuation Match:**
     - **Questions** (`WHY DO...`, `WHY IS...`, `HOW DID...`, `WHAT IF...`) MUST use natural English question order (`"WHY IS MILK AT THE BACK?"`, `"WHY BARBERS ALWAYS CUT TOO MUCH?"` — **NEVER** clunky `"WHY MILK IS AT THE BACK!"`) and end strictly with **`?`** or **`?!`** (NEVER a mismatched `!`!).
     - **Shock / Twist Statements** (`THE MILK TRAP!`, `IT'S ALL FAKE!`, `\$87... ZERO MILK?!`, `CAUGHT LYING!`) end with **`!`**, **`?!`**, or clean **no punctuation**.
   - **2-Layer Visual Contrast Formula (Top Curiosity Hook + In-Scene Ironic Prop):** Pair the big stacked curiosity headline in dedicated top negative space (stark white + electric yellow `#FDE047` with thick dark outline & soft drop shadow) with an **ironic physical punchline prop inside the scene** (`JUST A LITTLE!` card, `$20 + TIP` bill, `5-STAR REVIEW` phone, unreadable doctor scribble pad) rendered razor-sharp (`flat_unlit=True, emit=1.0` so bloom never washes it out, zero clutter/stray arrows, and zero text overlapping faces or eyes!).
   - Specify exact spelling + punctuation in quotes and **always inspect via `read_file` afterwards** — if ANY typo, vague headline, washed-out prop text, awkward grammar, or wrong punctuation appears, fix and regenerate immediately!
6. **Character Continuity:** Describe the exact character archetype from the video (classic stickman, rim-lit crimson hoodie shadow, hand-inked flat-cap chibi, 3D noir fedora detective, 3D organic puffer/hoodie hero, or custom) so viewers recognize the cast instantly.

### Aspect Ratios & Export Specs
- **Short-Form (`9:16` Vertical — TikTok / Reels / YouTube Shorts):** Generate at `9:16` (`1080×1920`), keeping the main headline in the upper third, expressive character faces centered cleanly below the headline, and lower 20% clear of social UI buttons.
- **Long-Form (`16:9` Widescreen — YouTube):** Generate at `16:9`, export verified `1280×720` PNG (resize cleanly with Lanczos if needed), and verify readability shrunk down to mobile feed size.

---

## 3. Impeccable Craft Floor for Video Overlays, Captions & Title Cards

For in-video HTML/CSS overlays (`captions_hud.js`, Act cards, countdown timers, end cards):
- **If the `impeccable` skill/CLI is installed**, run `impeccable detect` and verify **`0 anti-patterns found`**.
- **Enforce directly:**
  - Contrast `>= 4.5:1` for captions/body, `>= 3:1` for large titles.
  - **No** gradient text, **no** nested cards-inside-cards, **no** rainbow number tiles, **no** one-sided accent bars on rounded boxes, **no** unmotivated eyebrows/kickers.
  - Self-host strong display fonts (`Bahnschrift`, `Outfit`, `Montserrat`, `Bebas Neue`, `Anton`) and use `font-variant-numeric: tabular-nums` on every countdown/score HUD.
  - Keep `9:16` captions at `bottom: 320–360px` (rolling 4–6 words) and `16:9` captions at `bottom: 42–56px` cleanly clear of faces.

---

## 4. Mandatory Pre-Delivery Visual QA Gate
Open EVERY generated thumbnail PNG with `read_file` and verify:
- [ ] **Scroll-stopping painted-3D / cinema-poster quality** (NOT flat primitive vector shapes or raw viewport capture)
- [ ] **0.5-second curiosity hook** — emotion + focal prop + short title immediately spark intrigue
- [ ] **Zero spelling errors / garbled AI text / awkward grammar or wrong punctuation** (e.g. questions use natural word order + `?`/`?!`, NEVER `!` on a `"WHY..."` question!)
- [ ] **Zero text overlapping faces or eyes**
- [ ] **Exact character continuity** with the animated video

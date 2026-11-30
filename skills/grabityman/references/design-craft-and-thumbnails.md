# GrabityMan — Design Craft Floor (Impeccable) & Viral Thumbnail Standards

Great animation loses clicks and retention if its captions, title cards, HUD elements, or thumbnails look like generic AI templates. GrabityMan embeds the **Impeccable visual craft floor** directly into every overlay, cover, and thumbnail — and automatically runs the `impeccable` detector/skill when installed on the user's machine.

---

## 1. Impeccable Craft Floor for Overlays, Captions & Title Cards

Whenever building HTML/CSS overlays (`captions_hud.js`, Act title stingers, countdown badges, end cards, or thumbnail layouts):

- **If the `impeccable` skill/CLI is available** (checked via `scripts/verify_env.py`), run `impeccable detect` (or invoke the `impeccable` craft audit) on your thumbnail/overlay HTML and confirm **`0 anti-patterns found`** before exporting!
- **Always enforce these craft floor rules directly (even when `impeccable` is not separately installed):**
  1. **Contrast Discipline:** Body/subtitle text `>= 4.5:1`, large display headlines `>= 3:1` against their backdrop. Never place light text directly over bright sky/character highlights without a dark scrim or heavy crisp ink stroke.
  2. **Zero AI-Slop Surface Habits:**
     - **No gradient text** for headlines or captions — achieve hierarchy through bold weight, size, and crisp solid color contrast (e.g., stark white + electric yellow).
     - **No one-sided accent bars** (`border-left: 5px solid ...`) slapped onto rounded boxes — use a cohesive full border, clean tint, or leading icon.
     - **No unmotivated glassmorphism/blur blobs** floating behind text when a crisp high-contrast dark container reads better.
     - **No decorative kickers/eyebrows** above headlines that don't carry real narrative info.
     - **No hard block shadows (`4px 4px 0`)** unless the video's committed visual world is explicitly comic/neobrutalist.
  3. **Typography & Safe Zones:**
     - Self-host strong bold display fonts locally (`Outfit`, `Montserrat`, `Bebas Neue`, `Anton`, `Bangers` for comics — never fall back to dull unstyled system defaults when an intentional display font fits the genre).
     - Use `font-variant-numeric: tabular-nums` on every countdown timer, clock, or score counter so numbers never jitter sideways frame-to-frame!
     - Keep `9:16` captions positioned safely above platform buttons (`bottom: 320–360px`, max 4–6 words per chunk) and `16:9` captions neatly anchored at `bottom: 42–56px` without colliding with lower character faces.
  4. **Purposeful Motion:** Use exponential ease-out entrances (`easeOutExpo`) and one authored visual focal moment per title card — never scatter bouncing icons everywhere.

---

## 2. Short-Form Vertical Cover Standard (`9:16`, `1080×1920`)

For TikTok, Reels, and YouTube Shorts, generate **two clean cover variants** from a dedicated `1080×1920` cover composition (or high-craft generated artwork):
1. **Series Variant (`Cover_Series.png`):** Optional series pill (`PART 1 • PLOT TWIST` or user's series label).
2. **Clean Viral Variant (`Cover_Clean.png`):** Standalone hook pill (`WAIT FOR THE TWIST` / `CRAZY ENDING`).

**Composition Rules:**
- Set `color: #ffffff;` explicitly on `html, body`.
- Pull the 3D/2D camera back (`z ~ 5.9–6.2` in 3D) so the hero's head and expressive eyes sit cleanly **below** the stacked upper headline with zero text-on-face overlap.
- Use high-contrast two-tone stacked display typography (Line 1 stark white, Line 2 vivid gold/yellow or crimson with crisp dark ink stroke and soft drop shadow).

---

## 3. Long-Form High-CTR YouTube Thumbnail Standard (`16:9`, `1280×720`)

Never ship a flat, unstyled raw viewport screenshot as a YouTube thumbnail! Build a **high-CTR, cinematic illustrated thumbnail** (`1280×720` PNG) grounded in the video's exact character design (using `image-generator` if available or a dedicated hero-lit HyperFrames/Three.js + Impeccable-checked HTML composition):

- **Rule-of-Thirds Depth Layering:**
  - **Left-Center Foreground:** Oversized close-up of the protagonist in their exact video look (stickman, silhouette, 2D vector, or 3D film) with huge, unmistakable emotion (shocked eyes, wide reaction, dramatic warm-amber vs cool-cyan rim light, optional crisp comic shock sparks `!!`).
  - **Midground Supporting Beat:** Secondary character reacting or looming shadow figure with soft depth-of-field separation.
  - **Lower-Center Signature Clue Prop:** The story's hook object (mysterious letter, glowing device, broken trophy, floating red pen) held prominently toward the viewer.
  - **Right Atmospheric Background:** Richly lit environment teasing the setting and mystery with depth and contrast.
- **High-CTR Top-Right Typography:**
  - Concise **2–5 words total** stacked across 2 bold slightly tilted lines in the upper-right negative space: **Line 1 stark white**, **Line 2 electric yellow (`#FDE047`)**, heavy dark outline + soft drop shadow, optionally underlined by a bold crimson brush stroke.
  - Zero overlap with character faces or prop text.
- **Mandatory Visual Inspection:** Always open the exported PNG via `read_file` to verify **zero typos**, razor-sharp contrast, exact character continuity, and instant readability even at tiny mobile thumbnail size!

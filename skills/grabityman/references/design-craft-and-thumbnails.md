# GrabityMan — Design Craft Floor (Impeccable) & Multi-Style Viral Thumbnails

Great animation loses clicks and retention if its captions, title cards, HUD elements, or thumbnails look like generic AI templates — or if every video repeats the same stale thumbnail layout. GrabityMan embeds the **Impeccable visual craft floor** and a **Hook-First, Multi-Style Thumbnail System** so every cover matches its exact story and stops the scroll.

---

## 1. Impeccable Craft Floor for Overlays, Captions & Title Cards

- **If the `impeccable` skill/CLI is available** (checked via `scripts/verify_env.py`), run `impeccable detect` (or invoke the `impeccable` craft audit) on overlay/thumbnail HTML and confirm **`0 anti-patterns found`** before exporting.
- **Always enforce these craft floor rules directly:**
  1. **Contrast Discipline:** Body/subtitle text `>= 4.5:1`, large display headlines `>= 3:1`. Never place text over bright highlights without dark scrim/contrast separation or clean stroke.
  2. **Zero AI-Slop Surface Habits:**
     - **No gradient text** on headlines or captions — build hierarchy via bold scale, weight, and solid contrast.
     - **No nested rounded cards-inside-cards**, rainbow number badges, or one-sided accent bars on rounded boxes.
     - **No generic eyebrow/kicker spam** above headlines unless it carries real narrative info.
     - **No hard block shadows (`4px 4px 0`)** unless the video's committed visual world is explicitly comic/neobrutalist.
  3. **Typography & Safe Zones:**
     - Self-host strong display fonts matched to the video's genre (`Bahnschrift`, `Outfit`, `Montserrat`, `Bebas Neue`, `Anton`, `Bangers`).
     - Use `font-variant-numeric: tabular-nums` on every timer, clock, or counter so digits never jitter sideways.
     - Keep `9:16` captions positioned safely above platform buttons (`bottom: 320–360px`, rolling 4–6 words) and `16:9` captions cleanly anchored at `bottom: 42–56px` clear of lower character faces.

---

## 2. Hook-First, Multi-Style Thumbnail Philosophy (NEVER Lock Into One Template!)

> **Core Rule:** Thumbnails are **NEVER restricted to a single rigid template**. Choose whatever visual layout, mood, composition, and typography creates the strongest **curiosity gap, emotional contrast, and 0.5-second readability** for THAT specific video!

### Pick From 6+ Distinct High-CTR Thumbnail Archetypes (or Invent a Fresh One!)

| Archetype | Visual Hook Mechanism | Best Genres |
|---|---|---|
| **1. Dramatic Split-World / Contrast** | Stark diagonal or vertical contrast (`Normal vs Weird`, `Day 1 vs Day 100`, `Expectation vs Reality`, `Calm vs Chaos`) | Mysteries, sci-fi, experiments, comedy twists |
| **2. Minimalist Mystery & Negative Space** | Giant atmospheric environment + single glowing focal door/object + tiny silhouette character + 1–3 punchy words | Thrillers, suspense, noir detective, horror-lite |
| **3. Comedic Background Chaos** | Calm/smug foreground character sipping coffee or smiling completely oblivious to massive disaster/absurdity unfolding behind them | Storytime, comedy skits, chibi narratives |
| **4. Macro Clue / Impossible Object** | Oversized intriguing object or visual anomaly filling 60% of the frame with a subtle character reaction | Explainers, mysteries, tech/science topics |
| **5. Versus / Face-Off Energy** | Two opposing characters locked in high-contrast rim-lit confrontation with dynamic diagonal framing | Action stickman, rivalries, debate/story battles |
| **6. Editorial Magazine / Poster Cover** | Clean cinema poster typography, curated 2–3 color palette, soft depth-of-field lighting, zero cluttered stickers | Animated short films, class showcases, documentaries |

---

## 3. Universal High-CTR Rules (Apply to ANY Thumbnail Style You Choose)

Regardless of which design style you pick for **Short-Form (`9:16`, `1080×1920`)** or **Long-Form (`16:9`, `1280×720`)**:

1. **Instant 0.5-Second Curiosity Gap:** The viewer should look at the image + 1–5 bold words and immediately ask *"Wait — why is THAT happening?!"*
2. **Squint Test (Mobile Readability):** Shrink the mental frame to 200px wide. There must be **at most 2–3 clear visual focal elements** (never crowded tiny text or cluttered stickers) and bold figure-ground contrast (rim light, shadow separation, or complementary color pop).
3. **Typography Discipline:** Keep headline copy ultra-short (**`0–5 words`** — sometimes pure visual storytelling needs just 2 words or even zero text!), razor-sharp contrast, zero overlap with character eyes/faces, and zero typos.
4. **Character Continuity:** Match the exact character archetype and look used in the video (stickman, rim-lit hoodie shadow, hand-inked chibi, noir fedora, soft 3D film, or custom).
5. **Mandatory Visual QA:** Always inspect every exported thumbnail PNG via `read_file` to confirm zero spelling mistakes, zero face/text overlap, strong contrast, and genuine scroll-stopping pull.

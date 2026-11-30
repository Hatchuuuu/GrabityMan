# GrabityMan — Flat 2D "Explainer-Channel" Style & Reference Matching

The **flat 2D look** is the most common viral Shorts/Reels look: white (or flat-colored) head, **one uniform thick black outline**, tiny dot eyes, flat-color outfit, **zero gradients / zero glow / zero shading**, simple clean backgrounds, snappy cuts. It is built in as the `flat_toon` archetype.

## 1. When to use it (auto-pick)
Use `flat_toon` whenever the user:
- sends a **character sheet / screenshot / reference image** that looks flat, minimal, stick-like, round-head, blob, square-head, hooded, etc.;
- sends a **reference video or Shorts/Reels link** of an animated explainer/story channel;
- says "flat", "simple", "minimal", "explainer", "2D stickman-style", "like this video".

**Do NOT upgrade a flat reference into chibi, 3D, glossy, rim-lit or painterly.** Match the reference's flatness, proportions and line weight exactly. Only ADD richness to the *world* (props, parallax, camera, SFX), never to the character rendering.

## 2. Reference Fidelity Protocol (MANDATORY when a reference is given)
1. **Image reference:** open it with `read_file`. Note: head shape, head:body ratio, outline weight, eye style (dots / ovals / white-eyes), mouth style, outfit, hair, palette, background tone.
2. **Video / link reference:** if `yt-dlp` + `ffmpeg` are available, download it locally and extract ~12 frames (`ffmpeg -i ref.mp4 -vf fps=1,scale=540:-1 ref_%02d.jpg`) and inspect them. If the link cannot be fetched, say so in one line and ask for 3–4 screenshots — never guess silently.
3. **Write a 6-line style lock** (head, body, line, eyes/mouth, palette, background + pacing) and keep it for every scene.
4. Map to `drawCharacter2D({ archetype: "flat_toon", ... })` options below; tune `lineWidth`, `headShape`, `eyeStyle`, colors until a snapshot matches the reference side-by-side. Inspect a contact sheet against the reference before rendering.
5. Match the reference's **pacing/structure** too: hook in first 2s, one idea per cut, 1.5–3s cuts, big captions, simple illustrated props, comedic exaggeration, twist/punchline ending.

## 3. `flat_toon` options
```js
stage.drawCharacter2D({
  archetype: "flat_toon", x, y, scale, facing, t, squash,
  headShape: "round|square|blob|egg|bighead",
  outfit: "none|hoodie|tshirt|suit|cloak",   // none = classic stickman
  bodyColor: "#2f6fe0", headColor: "#ffffff", strokeColor: "#111218", lineWidth: 7,
  hair: "none|spiky|messy|bob|long|bun|cap", hairColor: "#15161c", hatColor: "#d33a3a",
  glasses: true, shades: true, brows: true, blush: true, sweat: true,
  eyeStyle: "dots|round_white",
  expr: "neutral|happy|surprised|angry|sad|smug|laugh",
  viseme: "A-H|X",            // Rhubarb lip-sync drives the mouth
  blink: 0,                   // 0-1
  pose: "idle|walk|run|wave|point|shrug"
});
```

## 3b. One-line presets & extras
Import `FLAT_PRESETS` from `stage_2d_25d.js` and spread: `drawCharacter2D({ archetype: "flat_toon", ...FLAT_PRESETS.nerd, x, y, t })`. Presets: stickman, roundHead, blob, squareHead, bigHead, coolGuy, girl, hooded, nerd, elder, wizard, detective, gamer, king, beanie. Extra options: `headwear: "beanie|wizard|fedora|headphones|crown"`, `mustache: true`. Eyes now auto-blink when `blink` is omitted; walk-cycle arms swing outside the torso.

## 4. Preset recipes (cover the common 20-character sheets)
| Sheet style | Options |
|---|---|
| Classic stickman | `headShape:"round", outfit:"none"` |
| Round-head cartoon | `round`, `hoodie`, `bodyColor:"#2f6fe0"` |
| Minimalist blob | `headShape:"blob", outfit:"none"`, `bodyColor` = `headColor` |
| Square head | `square`, `hoodie`, `bodyColor:"#d33a3a"`, `brows:true` |
| Chibi-ish | `bighead`, `hair:"messy"`, `blush:true` |
| Tall & thin | `round`, `outfit:"none"`, `scale` y-stretched via `squash:0.9` |
| Big head small body | `bighead`, `eyeStyle:"round_white"` |
| Cool guy | `outfit:"suit", shades:true, expr:"smug"` |
| Girl | `hair:"long"`, `tshirt`, `blush:true` |
| Hooded figure | `outfit:"cloak"`, `expr:"smug"` |
| Nerd | `glasses:true`, `suit` or `tshirt`, `hair:"bob"` |
| Old man / elder | `egg`, gray `hairColor`, `brows:true` |
| Robot / alien / animal | Custom: reuse `drawFlatToon` head + swap `headColor` (`#7ed957` alien, `#fff` robot with `shades:true`), add ears/antennae via `drawLayer` props |
| Wizard / fantasy | `cloak` + `hair:"cap"` recolored, add staff prop |

Any unlisted character: start from the nearest preset, then add props/accessories drawn flat with the same `strokeColor` and `lineWidth`.

## 5. Flat world rules (match the reference)
- Backgrounds: flat color fills or minimal illustrated scenes, same line weight as the character, subtle parallax; **no photoreal lighting, no bloom, no DOF** for flat references.
- Motion: squash & stretch (`squash`), quick pop-in/out scale, camera punch-ins, speed lines, emotion marks (sweat drops, exclamation marks, hearts).
- Props: bold single-outline icons (trains, tracks, coins, phones, signs) so the explainer idea reads in under 1 second.
- Captions: huge high-contrast word-by-word; keep out of faces.

# GrabityMan — Short-Form (9:16) vs Long-Form (16:9) Format Blueprints

Every GrabityMan project adapts its pacing, framing, narration density, audio score, and thumbnail format to match whether the user is creating **Short-Form** or **Long-Form** content.

---

## 1. Format Comparison Matrix

| Spec | Short-Form (`9:16`) | Long-Form (`16:9`) |
|---|---|---|
| **Platforms** | TikTok, Reels, YouTube Shorts | YouTube, Class Presentations, Animated Short Films |
| **Resolution & FPS** | `1080×1920`, `30 fps` | `1920×1080`, `30 fps` |
| **Typical Duration** | `30–90 seconds` (sweet spot: `45–60s`) | `3–12 minutes` (sweet spot: `6–10 min`) |
| **Opening Hook** | **0:00–0:02** immediate visual + verbal curiosity hook | **0:00–0:15** explosive cold-open aerial dive + rapid stakes tease + bold Narrator hook question |
| **Retention Pacing** | Escalating visual gag every 8–12s + satisfying twist ending | Micro-hook (new clue, threat, countdown, visual reveal, or twist turn) every **20–30 seconds** |
| **Camera Cuts / Moves** | **20–28+ dynamic cuts** (`1.5–3.0s` avg beat) | **120–220+ purposeful cuts** (`2.0–3.5s` avg beat) |
| **Voice Structure** | Fast punchy Narrator + 1–2 lively characters | Charismatic Storyteller Narrator + expressive multi-character banter (zero 5–10s dead silences!) |
| **Foley & SFX Density** | **40–60+ synced SFX cues** | **200–350+ synced SFX cues** |
| **BGM Strategy** | Upbeat/mood-matched local royalty-free loop sidechain-ducked | Multiple distinct evolving multi-instrument scores per act (mystery, chase, climax, resolution) |
| **Captions & HUD** | Bold white black-outlined `viral_clean` captions (zero box, **1 word only**, `78px`, `bottom: 485px` above mobile UI) | Bold white black-outlined `viral_clean` captions (zero box, **1–2 words**, `62px`, `bottom: 86px`) + optional Act stingers & story-native countdown/clue HUD |
| **Scene Architecture** | Single unified HyperFrames composition | Modular scene chunks (`scene_01.html` .. `scene_N.html`, ~45–75s each) stitched cleanly via FFmpeg |
| **Thumbnail / Cover** | `1080×1920` Vertical Cover (`Episode` + `Clean` variants) | `1280×720` High-CTR Cinematic YouTube Thumbnail |

---

## 2. Story Quality Mandates (Both Formats)

1. **100% Original Stories:** If the user shares reference videos, match their **visual craft, pacing, and comedic/dramatic energy** — NEVER copy or remake their exact plot or setting.
2. **Instant Clarity:** Viewers must immediately understand *who* the hero is, *what* is weird/at stake, and *why* they can't scroll away within the first 2 seconds.
3. **Zero Dead Air:** Never leave 5–10 second silent gaps of plain walking. Pair tight dialogue with visual gags, countdowns, clue highlights, or energetic narration.
4. **Execution Gate:** Always present the creative plan (concept, character archetype, visual dimension, format, beat outline, and estimated render time) and get the user's green light before running heavy voice/video renders (unless they explicitly asked to start immediately).

---

## 3. Standard `script.json` Contract (Input to `scripts/audio_pipeline.py`)

Lock Phase 1 as a clean JSON file so audio, lip-sync, captions, camera cuts, and foley SFX stay 100% synchronized:

```json
{
  "title": "The Homework That Graded Back",
  "format": "9:16",
  "dimension": "3d_illustrated",
  "language": "English",
  "lead_in": 0.30,
  "tail_out": 0.55,
  "characters": [
    {
      "id": "hero",
      "archetype": "silhouette",
      "accentColor": "#fbbf24",
      "eyeColor": "#ffffff"
    }
  ],
  "lines": [
    {
      "id": "01_hook",
      "speaker": "narrator",
      "tts_speaker": "aiden",
      "instruct": "Lively, charismatic, energetic American YouTube storyteller with bright engaging rhythm that immediately hooks viewers",
      "text": "My homework just walked off my desk and gave ME an F!",
      "gap_after": 0.22
    },
    {
      "id": "02_react",
      "speaker": "hero",
      "tts_speaker": "ryan",
      "instruct": "Panicked comedic shock, fast breathless delivery",
      "text": "Wait—why is the red pen floating?!",
      "gap_after": 0.25
    }
  ],
  "sfx_cues": [
    { "time": 0.05, "type": "whoosh", "volume": 0.55, "pitch": 1.10 },
    { "time": 1.20, "type": "pop", "volume": 0.60, "pitch": 1.25 },
    { "time": 3.10, "type": "braam", "volume": 0.50, "pitch": 1.00 }
  ],
  "shots": [
    { "cut": 1, "start": 0.0, "end": 2.4, "camera": "camDroneSweep", "expr": "shocked", "note": "2-second hook dive onto floating paper" },
    { "cut": 2, "start": 2.4, "end": 4.8, "camera": "camCrashZoom", "expr": "terrified", "note": "Crash zoom onto hero reaction" }
  ]
}
```

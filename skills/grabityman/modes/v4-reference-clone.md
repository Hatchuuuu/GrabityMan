# Mode V4 — 100% Reference Clone (Upload ANY Image or Video)
Reproduce **100%** of a user-uploaded character image, character sheet, or reference video across all 6 pillars while writing a **100% original story**. NEVER drift into chibi, 3D, or another mode!

1. **Dissect (3s):** Run `python scripts/analyze_reference.py --input <file> --out-dir <dir>/ref_dna` (for URLs, download via `yt-dlp` if installed; otherwise ask in 1 line for the clip or 3–4 screenshots).
2. **Inspect Visuals & Audio (`read_file` in parallel):** Open `ref_contact_4x4.jpg`, `ref_still_0..3.jpg`, and **`ref_audio_15s.wav`** (or source image) to hear exact narrator energy/speed/BGM and see exact line weight, shading, world, and captions.
3. **Lock 6-Pillar Style Card (obey in every scene):**
   - **Character 360°:** Head shape, proportions, `lineWidth`, flat (`ambientShade: false`) vs hybrid (`true`) vs 3D, limbs, eyes/mouth, explicit `0°/45°/90°/180°/270°` projection + custom `extras(ctx, info)`.
   - **World & Lighting:** Exact palette from `reference_dna.json`, pure flat 2D vs Hybrid 2.5D (`flat_3d_bridge.js`) vs full 3D (`stage_core.js`), sunbeams/rain/props.
   - **Camera & Motion:** Match `avg_seconds_per_cut`, angles, sitting/walking/360° turns, pop-in emotion marks.
   - **Captions:** Default `viral_clean` (bold white + thick black outline, zero box — **1 word only** on `9:16`, **1–2 words** on `16:9`), or match uploaded reference caption style if different.
   - **Voice & Audio:** Match heard narrator pace/tone in `Qwen3-TTS` `instruct`, BGM mood, SFX density, and `mean_volume_db`.
   - **Story Rhythm:** Match hook timing & twist cadence with a 100% original plot.
4. **Verify Side-by-Side:** Scaffold (`scaffold_project.py --mode v4`), verify `drawTurnaround` against the reference image for flat characters, then run `render_video.py --action check_and_snapshot` and compare `contact-sheet.jpg` directly against `ref_still_0..3.jpg` before final render!

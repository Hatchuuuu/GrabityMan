# GrabityMan Changelog

## v3.5 (2026-12-03)
- **Full-Spectrum REA v3.5 (`scripts/video_rea.py`):** Reverse-engineers all 8 creator domains from any reference video or image (Animation/Art Style + Blender skill routing, Character Movement & `1s`/`2s`/`3s` cadence, Camera Moves, Editing/Transitions, Surroundings Glow/Floor Shine/DOF Blur/Key-Light, Graphics/UI/3D Particles, 8-Color Palette + 3D `.cube` LUT, and 4-Band SFX mapped to GrabityMan's 27-SFX bank).
- **Permanent Hard-Locked Style Vault (`style-vault`):** Saves your favorite reference style in `~/.grabityman/style_vault/` with Original-Anchor Anti-Drift verification (`check-anchor >= 85/100`), Guarded Self-Improvement (`log-evolution`), and 1-click `export` / `import` `.zip` style sharing.
- **Zero-Data-Loss Updater (`update.ps1` / `update.sh`):** Non-destructive overlay update with automatic pre-update Style Vault backup, zero model re-download, and preservation of all custom local files.
- **27-SFX & 6-Mood BGM Audio Engine (`audio_pipeline.py`):** Word-anchored SFX sync, multi-mood `bgm_segments`, vocal-pocket EQ, and comedy silence drop-outs.

## v3.0 (2026-11-28)
- Added V5 Rickstyle Blender 4.5 EEVEE Next pipeline, 2-worker parallel GPU rendering, collision guardrails, and 12-pillar REA verification.

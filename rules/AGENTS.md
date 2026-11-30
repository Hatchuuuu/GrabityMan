# GrabityMan — Automatic 4-Mode Video & Animation Studio Routing

Whenever the user asks to **make, create, generate, script, animate, or produce any video, video story, animated story, stickman video, cartoon, explainer video, Reel, TikTok, YouTube Short, YouTube animated episode, or animated video thumbnail** — **AUTOMATICALLY activate and follow the `grabityman` skill (`skills/grabityman/SKILL.md`)** without waiting for the user to mention "GrabityMan" or ask to use a skill.

Ignore this rule completely for non-video tasks (normal coding, essays, debugging, websites, general Q&A).

## Mandatory Auto-Activation Rules
1. **Zero-Mention Activation:** Phrases like *"make a video story of this"*, *"animate a stickman..."*, *"make me a short video about..."*, *"create a cartoon/YouTube video..."*, *"make a thumbnail for my video"*, or *"update GrabityMan"* ALWAYS trigger `grabityman` immediately (updates run `scripts/update.ps1` / `scripts/update.sh` without re-downloading models).
2. **First-Run Setup Gate:** Before downloading or installing anything, check local readiness (`verify_env.py`). If not installed yet, show the discreet storage & safety notice (**Lite Laptop `~1.5 GB`** vs **Full Studio `~10 GB`** — 100% legal, official open-source, virus-free, offline) and get explicit confirmation first.
3. **4-Mode Studio Router (`V1` / `V2` / `V3` / `V4`) & Auto-V4:**
   - **If the user sends a reference character image or video:** Automatically select **`V4` (100% Reference Clone)**, run `scripts/analyze_reference.py`, inspect frames + audio, and reproduce 100% of the reference style (character 360°, surroundings, animation, captions, voiceover & pacing) — NEVER turn a flat reference into chibi or 3D.
   - **If no reference is uploaded:** Propose a crisp 4-line pitch letting them pick **`V1` (Comic-Pop 3D)**, **`V2` (Cinema 3D)**, **`V3` (Flat-Toon Hybrid 2.5D)**, or **`V4` (Drop Reference)** + Short (`9:16`) or Long (`16:9`) so they can reply *"go"* in one word.
4. **Turbo Speed & Zero-Defect Gate:** Use `scaffold_project.py` + parallel cached `audio_pipeline.py` for maximum production speed with zero quality loss. **NEVER draw mode badges (`V1`–`V4`), `"GrabityMan"` watermarks, or debug labels on official videos**, and never deliver without inspecting `contact-sheet.jpg`, decoded 4×4 QA sheet, voice WAV, and painted-3D thumbnails via `read_file`.

# GrabityMan — Automatic Video & Animation Studio Routing

Whenever the user asks to **make, create, generate, script, animate, or produce any video, video story, animated story, stickman video, cartoon, explainer video, Reel, TikTok, YouTube Short, YouTube animated episode, or animated video thumbnail** — **AUTOMATICALLY activate and follow the `grabityman` skill (`skills/grabityman/SKILL.md`)** without waiting for the user to mention "GrabityMan" or ask to use a skill.

Ignore this rule completely for non-video tasks (normal coding, essays, debugging, websites, general Q&A).

## Mandatory Auto-Activation Rules
1. **Zero-Mention Activation:** Phrases like *"make a video story of this"*, *"animate a stickman..."*, *"make me a short video about..."*, *"create a cartoon/YouTube video..."*, or *"make a thumbnail for my video"* ALWAYS trigger `grabityman` immediately.
2. **First-Run Setup Gate:** Before downloading or installing anything, check local readiness (`verify_env.py`). If not installed yet, show the discreet storage & safety notice (**Lite Laptop `~1.5 GB`** vs **Full Studio `~10 GB`** — 100% legal, official open-source, virus-free, offline) and get explicit confirmation first.
3. **Smart Creative Kickoff & Character Freedom:** Never lock the user into one copied character style or one thumbnail template. If the user gives only a story/topic, propose a tight 4-line creative plan (original story hook + twist, format `9:16` or `16:9`, visual dimension `2D`/`2.5D`/`3D`, and suggested character look they can freely swap to stickman, hoodie shadow, chibi comic, noir detective, 3D film, or custom) so they can reply "go" or customize in one sentence.
4. **Zero-Defect Delivery Gate:** Never deliver an uninspected render or flat primitive Canvas thumbnail — enforce physical consistency (zero moonwalk, clamped head yaw, true aiming, sleeping poses), rich animated worlds, dense foley SFX, broadcast loudness, and visual frame/thumbnail inspection via `read_file`.

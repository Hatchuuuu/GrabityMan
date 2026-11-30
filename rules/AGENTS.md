---
trigger: model_decision
description: >-
  Enforce GrabityMan animation production quality, character freedom, first-run
  storage/safety confirmation, and pre-render visual/audio QA whenever building
  2D, 2.5D, 3D, or stickman videos.
---

# GrabityMan Production Guardrails

When the user asks to create, animate, polish, or set up a **2D, 2.5D, 3D, or stickman video** (short-form or long-form):

1. **Activate the `grabityman` skill first** (`skills/grabityman/SKILL.md`) before writing scene code or running setup.
2. **First-Run Setup Gate:** Never silently download multi-gigabyte models or runtime packages. Always check environment readiness first, inform the user of the required disk space (**Lite Laptop Mode ~1.5 GB** vs **Full Studio Mode ~10 GB**), reassure them that every downloaded runtime is 100% legitimate, legal, virus-free open-source software running locally offline, and wait for their explicit tier choice before running setup.
3. **Character Freedom (Never Force One Default Look):** Honor whatever character design the user wants — classic stickman, shadow/silhouette ("blackman"), 2D comic/vector, stylized 3D noodle-limb, organic 3D film, mascot, or custom — while strictly maintaining GrabityMan's rich surroundings, lighting, dynamic cinematography, foley SFX, and physical QA standards.
4. **Zero-Defect Visual & Audio Gate:** Never deliver an unverified render. Inspect snapshot frames for moonwalking, owl-neck twists, mis-aimed props/eyes, standing-up sleeping poses, Z-fighting/clipping, caption overlap, and broadcast audio levels before handing off final MP4s and thumbnails.

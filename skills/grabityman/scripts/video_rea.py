#!/usr/bin/env python3
"""
GrabityMan Video & Image REA v3.5 (1000% Full-Spectrum Reverse-Engineering + Permanent Locked Style Vault + Guarded Self-Improvement)
Built on morluto/rea's 4-pillar architecture (Local Forensic Tools + Stable Evidence IDs +
Evidence-Backed Hypothesis Lock + Automated Parity Diff & Refinement Loop), covering ALL 8 Creator Domains + Permanent Style Memory:
  1. Visual Style & Shading (`E04`, `E11`): Distance-Transform exact outline px, cel-step counter, Pixar/Anime/Photoreal classifier + Blender skill router!
  2. Color & Lighting Science (`E03`): Multi-shot 8-color K-Means palette, LAB/RGB split-tone, vignette, bloom, & FFmpeg 3D `.cube` LUT!
  3. Character Movement (`E07`): Camera-compensated foreground motion map (`ref_motion_heatmap.jpg`), hold-vs-move ratio, snap attack/settle frames, 1s/2s/3s cadence!
  4. Camera Movement (`E08`): Per-shot 2D FFT Phase-Correlation pan/tilt velocity, radial zoom detector, handheld drift, whip-pan & shot choreography!
  5. Editing & Transitions (`E09`): Exact transition classifier (Hard Cut, White/Black Flash, Whip-Pan Bridge, Anime Impact Frame) + 3-act pacing arc!
  6. SFX & Audio Style (`E10` / `E06`): Multi-band spectral SFX classifier (Sub-Bass Thud/Braam, Mid Whoosh, High-Mid Pop/Buzzer, Air Ding/Sparkle) mapped to GrabityMan's 27-SFX bank + BPM, loudness, pitch & silence drop-outs!
  7. Graphics, UI, Captions & 3D Particles (`E05`, `E12`): Temporal caption Y-band/MarginV/color + UI card density + 3D Particle/Sparkle density detector!
  8. Surroundings, Glow, Floor Shine, Blur & Key-Light (`E13`): Background detail, Surroundings Neon/Screen Glow, Floor Reflections/Roughness, DOF Bokeh f-stop, & Key-Light coords!
  9. Permanent Hard-Locked Style Vault & Guarded Self-Improvement (`style-vault`): Locks favorite reference forever in `~/.grabityman/style_vault/` (never overwritten without explicit user confirmation!), verifies every new episode against the ORIGINAL FROZEN ANCHOR (`check-anchor >= 85/100`), and logs safe micro-polish wins (`evolution_log.json`) without ever drifting!
"""
import argparse
from datetime import datetime, timezone
import json
import math
import re
import shutil
import subprocess
import sys
import wave
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter, shift as ndi_shift, sobel

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}
DEFAULT_STYLE_VAULT = Path.home() / ".grabityman" / "style_vault"


def run_cmd(cmd: List[str], timeout: int = 120) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def _rgb_to_hex(rgb) -> str:
    r, g, b = [int(max(0, min(255, round(float(c))))) for c in rgb]
    return f"#{r:02x}{g:02x}{b:02x}"


def _srgb_to_linear_rgb(rgb) -> List[float]:
    out = []
    for c in rgb:
        v = max(0.0, min(1.0, float(c) / 255.0))
        out.append(round(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92, 4))
    return out


def _rgb_to_lab(rgb_arr: np.ndarray) -> np.ndarray:
    rgb = np.clip(rgb_arr.astype(np.float64) / 255.0, 0.0, 1.0)
    lin = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    M = np.array([
        [0.4124564, 0.3575761, 0.1804375],
        [0.2126729, 0.7151522, 0.0721750],
        [0.0193339, 0.1191920, 0.9503041],
    ])
    xyz = lin @ M.T
    xyz[..., 0] /= 0.95047
    xyz[..., 1] /= 1.00000
    xyz[..., 2] /= 1.08883
    f = np.where(xyz > 0.008856, np.cbrt(np.maximum(xyz, 1e-12)), 7.787 * xyz + 16.0 / 116.0)
    return np.stack([116.0 * f[..., 1] - 16.0, 500.0 * (f[..., 0] - f[..., 1]), 200.0 * (f[..., 1] - f[..., 2])], axis=-1)


def _lab_to_rgb(lab: np.ndarray) -> np.ndarray:
    fy = (lab[..., 0] + 16.0) / 116.0
    fx = fy + lab[..., 1] / 500.0
    fz = fy - lab[..., 2] / 200.0
    xyz = np.stack([
        np.where(fx ** 3 > 0.008856, fx ** 3, (fx - 16.0 / 116.0) / 7.787) * 0.95047,
        np.where(fy ** 3 > 0.008856, fy ** 3, (fy - 16.0 / 116.0) / 7.787) * 1.00000,
        np.where(fz ** 3 > 0.008856, fz ** 3, (fz - 16.0 / 116.0) / 7.787) * 1.08883,
    ], axis=-1)
    M_inv = np.array([
        [ 3.2404542, -1.5371385, -0.4985314],
        [-0.9692660,  1.8760108,  0.0415560],
        [ 0.0556434, -0.2040259,  1.0572252],
    ])
    lin = np.clip(xyz @ M_inv.T, 0.0, 1.0)
    srgb = np.where(lin > 0.0031308, 1.055 * (np.maximum(lin, 1e-12) ** (1.0 / 2.4)) - 0.055, 12.92 * lin)
    return np.clip(srgb * 255.0, 0.0, 255.0)


def _compute_ssim(im_a: Image.Image, im_b: Image.Image) -> float:
    sz = (256, 256)
    a = np.array(im_a.convert("L").resize(sz, Image.Resampling.BILINEAR), dtype=np.float64)
    b = np.array(im_b.convert("L").resize(sz, Image.Resampling.BILINEAR), dtype=np.float64)
    mu_a, mu_b = gaussian_filter(a, 1.5), gaussian_filter(b, 1.5)
    sig_a = np.maximum(0.0, gaussian_filter(a * a, 1.5) - mu_a * mu_a)
    sig_b = np.maximum(0.0, gaussian_filter(b * b, 1.5) - mu_b * mu_b)
    sig_ab = gaussian_filter(a * b, 1.5) - mu_a * mu_b
    C1, C2 = (0.01 * 255.0) ** 2, (0.03 * 255.0) ** 2
    return round(float(np.clip(np.mean(((2 * mu_a * mu_b + C1) * (2 * sig_ab + C2)) / ((mu_a ** 2 + mu_b ** 2 + C1) * (sig_a + sig_b + C2) + 1e-12)), 0.0, 1.0)), 4)


def _phase_shift_2d(a: np.ndarray, b: np.ndarray) -> Tuple[float, float]:
    fa = np.fft.rfft2(a - np.mean(a))
    fb = np.fft.rfft2(b - np.mean(b))
    cross = fa * np.conj(fb)
    cross /= (np.abs(cross) + 1e-8)
    corr = np.fft.irfft2(cross, s=a.shape)
    py, px = np.unravel_index(np.argmax(corr), corr.shape)
    H, W = a.shape
    return (float(px - W) if px > W // 2 else float(px)), (float(py - H) if py > H // 2 else float(py))


def _estimate_radial_zoom(a: np.ndarray, b: np.ndarray) -> float:
    """Estimates zoom-in (>0) vs zoom-out (<0) by comparing phase shifts of left/right & top/bottom quadrants."""
    H, W = a.shape
    hm, wm = H // 2, W // 2
    if hm < 24 or wm < 24:
        return 0.0
    dx_l, _ = _phase_shift_2d(a[:, :wm], b[:, :wm])
    dx_r, _ = _phase_shift_2d(a[:, wm:], b[:, wm:])
    _, dy_t = _phase_shift_2d(a[:hm, :], b[:hm, :])
    _, dy_b = _phase_shift_2d(a[hm:, :], b[hm:, :])
    # On zoom-in, left moves left (-dx) and right moves right (+dx) -> (dx_r - dx_l) > 0!
    return round(0.5 * ((dx_r - dx_l) + (dy_b - dy_t)), 2)


# ---------------------------------------------------------------------------
# E03: COLOR & LIGHTING SCIENCE (MULTI-SHOT)
# ---------------------------------------------------------------------------
def _extract_kmeans_palette_multi(images: List[Image.Image], n_colors: int = 8) -> List[dict]:
    samples = [np.array(im.convert("RGB").resize((128, 128), Image.Resampling.BILINEAR), dtype=np.float32).reshape(-1, 3) for im in images[:12]]
    arr = np.concatenate(samples, axis=0)
    try:
        from sklearn.cluster import MiniBatchKMeans
        km = MiniBatchKMeans(n_clusters=n_colors, random_state=42, batch_size=2048, n_init=4)
        labels = km.fit_predict(arr)
        centers, counts = km.cluster_centers_, np.bincount(labels, minlength=n_colors)
    except Exception:
        q = (arr // 24) * 24 + 12
        uniq, counts = np.unique(q.astype(np.int32), axis=0, return_counts=True)
        order = np.argsort(-counts)[:n_colors]
        centers, counts = uniq[order].astype(np.float32), counts[order]

    total = float(np.sum(counts)) + 1e-6
    out = []
    for idx in np.argsort(-counts):
        c = centers[idx]
        pct = round(float(counts[idx]) / total * 100.0, 1)
        lum = float(0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2])
        sat = float((max(c) - min(c)) / (max(c) + 1e-5))
        role = (
            "ink_or_deep_shadow" if lum < 45
            else "white_or_glow_highlight" if (lum > 220 and sat < 0.18)
            else "vivid_accent" if sat >= 0.45
            else "mid_shadow" if lum < 110
            else "midtone_fill"
        )
        out.append({
            "hex": _rgb_to_hex(c), "rgb": [int(round(float(x))) for x in c],
            "linear_rgb": _srgb_to_linear_rgb(c), "pct": pct, "lum": round(lum, 1), "sat": round(sat, 2), "role": role,
        })
    return out


def _analyze_lighting_and_color_multi(images: List[Image.Image]) -> dict:
    lumas, conts, p05s, p95s, sats, p90s, vigs, blooms, top_ls, bot_ls = ([] for _ in range(10))
    sh_rgbs, mid_rgbs, hi_rgbs, lab_means, lab_stds = [], [], [], [], []
    for im in images[:12]:
        rgb = np.array(im.convert("RGB").resize((360, 360), Image.Resampling.BILINEAR), dtype=np.float32)
        lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
        sat = (np.max(rgb, axis=-1) - np.min(rgb, axis=-1)) / (np.max(rgb, axis=-1) + 1e-5)
        lab = _rgb_to_lab(rgb)
        lab_means.append(np.mean(lab.reshape(-1, 3), axis=0))
        lab_stds.append(np.std(lab.reshape(-1, 3), axis=0))
        sh_m, md_m, hi_m = lum < np.percentile(lum, 25), (lum >= np.percentile(lum, 35)) & (lum <= np.percentile(lum, 65)), lum > np.percentile(lum, 80)
        sh_rgbs.append(np.mean(rgb[sh_m], axis=0) if np.any(sh_m) else np.array([40, 40, 40]))
        mid_rgbs.append(np.mean(rgb[md_m], axis=0) if np.any(md_m) else np.array([128, 128, 128]))
        hi_rgbs.append(np.mean(rgb[hi_m], axis=0) if np.any(hi_m) else np.array([220, 220, 220]))
        H, W = lum.shape
        c_lum = float(np.mean(lum[H // 3: 2 * H // 3, W // 3: 2 * W // 3]))
        crn = np.concatenate([lum[:H // 6, :W // 6].ravel(), lum[:H // 6, -W // 6:].ravel(), lum[-H // 6:, :W // 6].ravel(), lum[-H // 6:, -W // 6:].ravel()])
        vigs.append(max(0.0, min(1.0, 1.0 - (float(np.mean(crn)) / (c_lum + 1e-5)))))
        lumas.append(float(np.mean(lum))); conts.append(float(np.std(lum)))
        p05s.append(float(np.percentile(lum, 5))); p95s.append(float(np.percentile(lum, 95)))
        sats.append(float(np.mean(sat))); p90s.append(float(np.percentile(sat, 90)))
        blooms.append(float(np.mean(lum > 235.0) * 100.0))
        top_ls.append(float(np.mean(lum[:H // 5, :]))); bot_ls.append(float(np.mean(lum[-H // 5:, :])))

    sh_rgb, mid_rgb, hi_rgb = np.median(sh_rgbs, axis=0), np.median(mid_rgbs, axis=0), np.median(hi_rgbs, axis=0)
    sh_warm, hi_warm = round(float(sh_rgb[0] - sh_rgb[2]), 1), round(float(hi_rgb[0] - hi_rgb[2]), 1)

    def _norm_tint(vec, strength=0.14):
        rel = (vec / (float(np.mean(vec)) + 1e-5)) - 1.0
        return [round(float(np.clip(1.0 + rel[i] * strength, 0.90, 1.12)), 4) for i in range(3)]

    med_luma, med_vig, med_bloom = float(np.median(lumas)), float(np.median(vigs)), float(np.median(blooms))
    return {
        "shots_sampled": len(lumas),
        "mean_luma": round(med_luma, 1), "contrast_std": round(float(np.median(conts)), 1),
        "p05_black": round(float(np.median(p05s)), 1), "p95_white": round(float(np.median(p95s)), 1),
        "mean_saturation": round(float(np.median(sats)), 3), "p90_saturation": round(float(np.median(p90s)), 3),
        "lab_mean": [round(float(x), 2) for x in np.median(lab_means, axis=0)],
        "lab_std": [round(float(x), 2) for x in np.median(lab_stds, axis=0)],
        "shadow_rgb": [int(round(float(x))) for x in sh_rgb],
        "midtone_rgb": [int(round(float(x))) for x in mid_rgb],
        "highlight_rgb": [int(round(float(x))) for x in hi_rgb],
        "shadow_warmth_r_minus_b": sh_warm, "highlight_warmth_r_minus_b": hi_warm,
        "split_tone_hint": (
            "cool_shadows_warm_highlights" if (sh_warm < -6 and hi_warm > 6)
            else "warm_overall" if (sh_warm > 8 and hi_warm > 8)
            else "cool_overall" if (sh_warm < -8 and hi_warm < -8)
            else "neutral_balanced"
        ),
        "vignette_dropoff": round(med_vig, 3), "bloom_highlight_pct": round(med_bloom, 2),
        "top_20pct_luma": round(float(np.median(top_ls)), 1), "bottom_20pct_luma": round(float(np.median(bot_ls)), 1),
        "blender_look_params": {
            "exposure": round(float(np.clip((med_luma - 118.0) / 85.0, -0.45, 0.45)), 3),
            "cb_lift": _norm_tint(sh_rgb, 0.16), "cb_gamma": _norm_tint(mid_rgb, 0.10), "cb_gain": _norm_tint(hi_rgb, 0.16),
            "vignette_fac": round(max(0.0, min(0.32, med_vig * 0.42)), 3),
            "glare_threshold": round(float(np.clip(1.45 - med_bloom * 0.02, 1.02, 1.45)), 3),
            "glare_strength": round(float(np.clip(0.25 + med_bloom * 0.045, 0.15, 0.95)), 3),
        },
    }


# ---------------------------------------------------------------------------
# E04 & E11: EXACT DISTANCE-TRANSFORM OUTLINES + ANIMATION/SHADING STYLE ROUTER
# ---------------------------------------------------------------------------
def _analyze_lineart_single(im: Image.Image) -> dict:
    W, H = im.size
    scale = min(1.0, 960.0 / max(W, H))
    rw, rh = max(64, int(round(W * scale))), max(64, int(round(H * scale)))
    arr = np.array(im.convert("RGB").resize((rw, rh), Image.Resampling.BILINEAR), dtype=np.float32)
    gray = (0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]) / 255.0
    grad = np.hypot(sobel(gray, axis=1), sobel(gray, axis=0))
    strong_edges = grad > 0.34
    edge_density_pct = float(np.mean(strong_edges) * 100.0)

    dark_mask = gray < 0.20
    edt = distance_transform_edt(dark_mask)
    near_edge = gaussian_filter(strong_edges.astype(np.float32), sigma=2.5) > 0.06
    stroke_mask = dark_mask & near_edge & (edt <= 12.0)

    ridge_vals = []
    if np.sum(stroke_mask) > 40:
        p = np.pad(edt, 1, mode="constant")
        is_ridge = stroke_mask & (edt >= 0.9) & (
            ((edt >= p[:-2, 1:-1]) & (edt >= p[2:, 1:-1])) |
            ((edt >= p[1:-1, :-2]) & (edt >= p[1:-1, 2:]))
        )
        rv = edt[is_ridge]
        rv = rv[(rv >= 0.9) & (rv <= 8.5)]
        if len(rv) > 15:
            ridge_vals = (2.0 * rv / max(scale, 0.1)).tolist()

    est_stroke_px = round(float(np.percentile(ridge_vals, 60)), 1) if ridge_vals else 0.0
    ink_pct = round(float(np.mean(stroke_mask) * 100.0), 2)
    ink_rgb = np.median(arr[stroke_mask], axis=0) if np.sum(stroke_mask) > 40 else np.array([0, 0, 0])

    flat_ratio = float(np.mean(grad < 0.025) * 100.0)
    smooth_grad_ratio = float(np.mean((grad >= 0.025) & (grad < 0.22)) * 100.0)
    micro_tex = float(np.mean(np.abs(gray - gaussian_filter(gray, sigma=1.5))) * 255.0)

    # Cel-shading step quantization detector (counts sharp peaks in 32-bin luminance histogram)
    hist, _ = np.histogram(gray, bins=32, range=(0.0, 1.0))
    hist_n = hist / (np.sum(hist) + 1e-6)
    cel_peaks = sum(1 for i in range(1, 31) if hist_n[i] > 0.055 and hist_n[i] > hist_n[i - 1] and hist_n[i] > hist_n[i + 1])

    # Color saturation / grayscale check (detects Noir or Monochrome Manga!)
    sat = float(np.mean((np.max(arr, axis=-1) - np.min(arr, axis=-1)) / (np.max(arr, axis=-1) + 1e-5)))

    return {
        "has_bold_ink": (ink_pct >= 1.4 and est_stroke_px >= 2.2),
        "ink_rgb": ink_rgb.tolist(), "stroke_px": est_stroke_px, "edge_density_pct": edge_density_pct,
        "ink_pct": ink_pct, "flat_ratio": flat_ratio, "smooth_grad_ratio": smooth_grad_ratio,
        "micro_tex": micro_tex, "cel_peaks": cel_peaks, "sat": sat, "W": W, "H": H,
    }


def _analyze_lineart_and_animation_style(images: List[Image.Image]) -> Tuple[dict, dict]:
    """Returns (E04_lineart_and_shading, E11_animation_style_and_skill_router)."""
    rows = [_analyze_lineart_single(im) for im in images[:10]]
    W, H = rows[0]["W"], rows[0]["H"]
    has_bold = sum(1 for r in rows if r["has_bold_ink"]) >= max(1, len(rows) // 2)
    stroke_px = round(float(np.median([r["stroke_px"] for r in rows])), 1)
    edge_d = round(float(np.median([r["edge_density_pct"] for r in rows])), 2)
    ink_p = round(float(np.median([r["ink_pct"] for r in rows])), 2)
    flat_r = round(float(np.median([r["flat_ratio"] for r in rows])), 1)
    smooth_r = round(float(np.median([r["smooth_grad_ratio"] for r in rows])), 1)
    micro_t = round(float(np.median([r["micro_tex"] for r in rows])), 2)
    cel_p = int(round(float(np.median([r["cel_peaks"] for r in rows]))))
    med_sat = float(np.median([r["sat"] for r in rows]))
    ink_rgb = np.median([r["ink_rgb"] for r in rows], axis=0)
    ink_hex = _rgb_to_hex(ink_rgb) if (has_bold or ink_p > 0.8) else "none_detected"

    # Full-spectrum style & Blender Art-Direction Skill Router!
    if med_sat < 0.09 and has_bold:
        r_cls, shade_mode = "MONOCHROME_MANGA_INK", "HARD_2TONE_CEL"
        skill_route, color_mgmt = "manga-style", "Standard"
        eng = "BLENDER_4_5_EEVEE_TOON (monochrome ColorRamp + screentone + bold LineArt)"
    elif med_sat < 0.12 and not has_bold:
        r_cls, shade_mode = "CINEMA_NOIR_3D", "SOFT_CINEMA_PBR"
        skill_route, color_mgmt = "noir-style", "AgX"
        eng = "BLENDER_4_5_EEVEE_OR_CYCLES (AgX monochrome high-contrast rim lighting)"
    elif has_bold and flat_r >= 58.0 and smooth_r < 32.0:
        r_cls, shade_mode = "2D_FLAT_CARTOON_INK", "FLAT_1TONE"
        skill_route, color_mgmt = "cartoon-style", "Standard"
        eng = "V4_2D_CANVAS_OR_BLENDER_FLAT_SHADED (exact stroke width, zero gradient)"
    elif has_bold and cel_p >= 2 and stroke_px <= 4.2 and micro_t < 6.5:
        r_cls, shade_mode = "ANIME_CEL_SHADED", "HARD_2TONE_CEL"
        skill_route, color_mgmt = "anime-style", "Standard"
        eng = "BLENDER_4_5_EEVEE_ANIME_TOON (ShaderToRGB -> Constant ColorRamp + crisp thin LineArt + rim glow!)"
    elif has_bold and smooth_r >= 26.0:
        r_cls, shade_mode = "3D_OR_ILLUSTRATED_CEL_COMIC", "SMOOTH_CEL_AIRBRUSH"
        skill_route, color_mgmt = "comic-book-style", "Standard"
        eng = "BLENDER_4_5_EEVEE_TOON_PBR (Solidify inverted-hull + LineArt + smooth cel shading)"
    elif (not has_bold) and micro_t >= 7.5 and smooth_r >= 42.0:
        r_cls, shade_mode = "PHOTOREAL_CINEMA_PBR", "PHOTOREAL_PBR"
        skill_route, color_mgmt = "realistic-style", "AgX"
        eng = "BLENDER_4_5_EEVEE_OR_CYCLES_OPTIX (AgX Filmic, PBR roughness/bump maps, shallow DOF f/1.8, film grain, ZERO outlines!)"
    elif not has_bold and smooth_r >= 36.0:
        r_cls, shade_mode = "3D_PIXAR_STYLIZED_PBR", "STYLIZED_3D_PBR"
        skill_route, color_mgmt = "stylized-style", "AgX"
        eng = "BLENDER_4_5_EEVEE_CINEMA (AgX soft Pixar PBR, clearcoat/subsurface, rim lighting, zero ink outlines)"
    else:
        r_cls, shade_mode = "HYBRID_2_5D_STYLIZED", "HYBRID_STYLIZED"
        skill_route, color_mgmt = "stylized-style", "Standard"
        eng = "BLENDER_4_5_EEVEE_OR_V4_HYBRID (verify depth cues visually in ref_zoom_crops.jpg)"

    norm_px = stroke_px * (1080.0 / max(1.0, min(W, H)))
    la_radius = round(max(0.0025, min(0.016, norm_px * 0.00125)), 4)
    hull_thick = round(max(0.010, min(0.036, norm_px * 0.0038)), 4)

    e04 = {
        "render_style_class": r_cls, "recommended_engine": eng,
        "has_bold_ink_outlines": has_bold, "ink_color_hex": ink_hex, "ink_linear_rgb": _srgb_to_linear_rgb(ink_rgb),
        "est_outline_thickness_px": stroke_px, "suggested_blender_lineart_radius": la_radius,
        "suggested_blender_hull_thickness": hull_thick, "edge_density_pct": edge_d,
        "ink_coverage_pct": ink_p, "flat_fill_pct": flat_r, "smooth_shading_pct": smooth_r, "micro_texture_energy": micro_t,
    }
    e11 = {
        "shading_model": shade_mode, "detected_cel_tone_bands": cel_p,
        "blender_color_management": color_mgmt,
        "recommended_blender_art_skill": skill_route,
        "use_toon_colorramp": shade_mode in ("HARD_2TONE_CEL", "FLAT_1TONE"),
        "use_cycles_optix_option": (shade_mode == "PHOTOREAL_PBR"),
    }
    return e04, e11


# ---------------------------------------------------------------------------
# E05 & E12: TEMPORAL CAPTIONS + GRAPHICS / UI OVERLAY DETECTOR
# ---------------------------------------------------------------------------
def _analyze_captions_and_graphics(images: List[Image.Image]) -> Tuple[dict, dict]:
    W, H = images[0].size
    band_scores = np.zeros(20, dtype=np.float64)
    text_colors, accent_colors = [], []
    card_scores, particle_scores = [], []

    for im in images[:10]:
        arr = np.array(im.convert("RGB").resize((540, int(540 * H / max(1, W))), Image.Resampling.BILINEAR), dtype=np.float32)
        ah, aw, _ = arr.shape
        gray = (0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]) / 255.0
        gx, gy = sobel(gray, axis=1), sobel(gray, axis=0)
        edge = np.hypot(gx, gy) > 0.45
        bright = gray > 0.84
        yellow = (arr[..., 0] > 205) & (arr[..., 1] > 165) & (arr[..., 2] < 115)
        green_hi = (arr[..., 1] > 195) & (arr[..., 0] < 140) & (arr[..., 2] < 140)
        t_mask = edge & (gaussian_filter((bright | yellow).astype(np.float32), sigma=2.0) > 0.12)
        for i in range(20):
            y0, y1 = int(i * ah / 20), int((i + 1) * ah / 20)
            band_scores[i] += float(np.mean(t_mask[y0:y1, int(aw * 0.08):int(aw * 0.92)]) * 100.0)

        low_s = slice(int(ah * 0.55), int(ah * 0.88))
        x_s = slice(int(aw * 0.12), int(aw * 0.88))
        e_blur = gaussian_filter(edge.astype(np.float32), sigma=2.0)[low_s, x_s] > 0.15
        low_m = (bright | yellow)[low_s, x_s] & e_blur
        if np.sum(low_m) > 25:
            text_colors.append(np.median(arr[low_s, x_s][low_m], axis=0))
        acc_m = (yellow | green_hi)[low_s, x_s] & e_blur
        if np.sum(acc_m) > 15:
            accent_colors.append(np.median(arr[low_s, x_s][acc_m], axis=0))

        # Rectangular UI/card graphic detector (pure horizontal/vertical straight borders!)
        horiz = (np.abs(gy) > 0.35) & (np.abs(gx) < 0.08)
        vert = (np.abs(gx) > 0.35) & (np.abs(gy) < 0.08)
        card_scores.append(float((np.mean(horiz) + np.mean(vert)) * 100.0))

        # 3D Particle / Sparkle / Star / Dust-Mote detector via Difference-of-Gaussians!
        dog = gray - gaussian_filter(gray, sigma=2.2)
        bg_local = gaussian_filter(gray, sigma=5.0)
        spark_mask = (dog > 0.14) & (gray > 0.62) & (bg_local < 0.48)
        particle_scores.append(float(np.mean(spark_mask) * 100.0))

    band_scores /= max(1, len(images[:10]))
    top_idx = int(np.argmax(band_scores[:6]))
    cap_idx = 10 + int(np.argmax(band_scores[10:18]))
    cap_center_frac = (cap_idx + 0.5) / 20.0
    ass_margin_v = int(round((1.0 - cap_center_frac) * (1920 if H > W else 1080)))
    cap_rgb = np.median(text_colors, axis=0) if text_colors else np.array([255, 255, 255])
    acc_rgb = np.median(accent_colors, axis=0) if accent_colors else np.array([255, 236, 64])
    ass_primary = f"&H00{int(round(cap_rgb[2])):02X}{int(round(cap_rgb[1])):02X}{int(round(cap_rgb[0])):02X}"
    ass_secondary = f"&H00{int(round(acc_rgb[2])):02X}{int(round(acc_rgb[1])):02X}{int(round(acc_rgb[0])):02X}"

    med_card = round(float(np.median(card_scores)), 2)
    gfx_level = (
        "DENSE_MOTION_GRAPHICS_AND_CARDS" if med_card >= 6.5
        else "MODERATE_EXPLAINER_OVERLAYS" if med_card >= 3.2
        else "MINIMAL_CLEAN_CINEMA"
    )
    med_part = round(float(np.median(particle_scores)), 3)
    max_part = round(float(np.max(particle_scores)), 3) if particle_scores else 0.0
    has_parts = (med_part >= 0.16) or (max_part >= 0.55)
    part_hint = (
        "DENSE_SPARKLE_OR_SPACE_PARTICLES" if (med_part >= 0.45 or max_part >= 1.2)
        else "SUBTLE_AMBIENT_DUST_OR_GLOW_MOTES" if has_parts
        else "CLEAN_ZERO_PARTICLES"
    )

    e05 = {
        "aspect_ratio": "9:16" if H > W else ("16:9" if W > H else "1:1"), "width": W, "height": H,
        "top_headline_band_pct": f"{top_idx*5}-{(top_idx+1)*5}%", "top_headline_score": round(float(band_scores[top_idx]), 2),
        "lower_caption_band_pct": f"{cap_idx*5}-{(cap_idx+1)*5}%", "lower_caption_score": round(float(band_scores[cap_idx]), 2),
        "suggested_ass_margin_v": max(70, min(680, ass_margin_v)),
        "detected_caption_color_hex": _rgb_to_hex(cap_rgb),
        "detected_accent_color_hex": _rgb_to_hex(acc_rgb),
        "suggested_ass_primary_color": ass_primary,
        "suggested_ass_secondary_color": ass_secondary,
    }
    e12 = {
        "graphics_density_class": gfx_level,
        "rect_ui_card_edge_pct": med_card,
        "has_top_headline_banner": bool(band_scores[top_idx] >= 2.2),
        "has_lower_captions": bool(band_scores[cap_idx] >= 1.5),
        "particle_sparkle_pct": med_part,
        "particle_sparkle_peak_pct": max_part,
        "has_3d_particles_or_sparkles": bool(has_parts),
        "particle_style_hint": part_hint,
    }
    return e05, e12


# ---------------------------------------------------------------------------
# E13: SURROUNDINGS, GLOW, FLOOR SHINE, DEPTH-OF-FIELD (BOKEH) & KEY-LIGHT REA
# ---------------------------------------------------------------------------
def _analyze_surroundings_and_depth(images: List[Image.Image]) -> dict:
    """Measures background complexity, surroundings glow, floor shine/reflections, DOF bokeh -> Blender f-stop, & Key-Light direction!"""
    bg_edges, bokeh_ratios, lr_tilts, tb_tilts, center_vs_edge_lum = [], [], [], [], []
    glow_pcts, floor_glosses = [], []
    for im in images[:10]:
        rgb = np.array(im.convert("RGB").resize((360, 360), Image.Resampling.BILINEAR), dtype=np.float32)
        lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]) / 255.0
        sat = (np.max(rgb, axis=-1) - np.min(rgb, axis=-1)) / (np.max(rgb, axis=-1) + 1e-5)
        H, W = lum.shape
        # Sharpness energy via Laplacian-like high-pass
        lap = np.abs(lum - gaussian_filter(lum, sigma=1.2))
        c_sharp = float(np.mean(lap[H // 4: 3 * H // 4, W // 4: 3 * W // 4]))
        outer = np.concatenate([
            lap[:H // 5, :].ravel(), lap[-H // 5:, :].ravel(),
            lap[:, :W // 6].ravel(), lap[:, -W // 6:].ravel(),
        ])
        o_sharp = float(np.mean(outer)) + 1e-6
        bokeh_ratios.append(c_sharp / o_sharp)

        grad = np.hypot(sobel(lum, axis=1), sobel(lum, axis=0))
        o_grad = np.concatenate([grad[:H // 5, :].ravel(), grad[:, :W // 6].ravel(), grad[:, -W // 6:].ravel()])
        bg_edges.append(float(np.mean(o_grad > 0.25) * 100.0))

        # Surroundings Neon / Emissive Screen Glow (upper/outer vivid bright zones + intense specular bloom)
        emissive_mask = ((lum > 0.68) & (sat > 0.34)) | (lum > 0.91)
        glow_pcts.append(float(np.mean(emissive_mask[:int(H * 0.72), :]) * 100.0))

        # Floor Shine / Specular Reflections (lower 30% bright highlight spikes over darker floor base)
        fl = lum[int(H * 0.70):, :]
        fl_spread = float(np.percentile(fl, 95) - np.percentile(fl, 50))
        fl_spec = float(np.mean(fl > 0.78) * 100.0)
        floor_glosses.append(fl_spread * 0.7 + min(1.0, fl_spec / 18.0) * 0.3)

        # Key-Light Direction (Right - Left, Top - Bottom, Center - Edge)
        lr_tilts.append(float(np.mean(lum[:, W // 2:]) - np.mean(lum[:, :W // 2])))
        tb_tilts.append(float(np.mean(lum[:H // 2, :]) - np.mean(lum[H // 2:, :])))
        center_vs_edge_lum.append(float(np.mean(lum[H // 3: 2 * H // 3, W // 3: 2 * W // 3]) - np.mean(np.concatenate([lum[:, :W // 5].ravel(), lum[:, -W // 5:].ravel()]))))

    med_bg = round(float(np.median(bg_edges)), 2)
    med_bokeh = round(float(np.median(bokeh_ratios)), 2)
    med_lr = round(float(np.median(lr_tilts)), 3)
    med_tb = round(float(np.median(tb_tilts)), 3)
    med_ce = round(float(np.median(center_vs_edge_lum)), 3)
    med_glow = round(float(np.median(glow_pcts)), 2)
    med_gloss = round(float(np.median(floor_glosses)), 3)

    bg_class = (
        "ULTRA_DETAILED_RICH_WORLD" if med_bg >= 11.0
        else "DETAILED_STYLIZED_ROOM" if med_bg >= 4.5
        else "CLEAN_GRADIENT_OR_MINIMAL_BG"
    )
    glow_class = (
        "HEAVY_NEON_OR_EMISSIVE_GLOW" if med_glow >= 9.0
        else "MODERATE_PRACTICAL_SCREEN_GLOW" if med_glow >= 3.0
        else "SOFT_MATTE_NATURAL"
    )
    sugg_emissive = 2.6 if med_glow >= 9.0 else (1.5 if med_glow >= 3.0 else 0.4)
    has_gloss_floor = med_gloss >= 0.34
    sugg_floor_rough = 0.14 if med_gloss >= 0.44 else (0.28 if has_gloss_floor else 0.62)

    use_shallow_dof = med_bokeh >= 1.55
    sugg_fstop = 1.8 if med_bokeh >= 2.0 else (2.4 if use_shallow_dof else 8.0)

    if med_ce > 0.14:
        key_dir, key_pos = "CENTER_BACKLIT_PORTAL_GLOW", [0.0, 2.8, 2.2]
    elif med_lr < -0.05 and med_tb > 0.03:
        key_dir, key_pos = "TOP_LEFT_KEY_WARM_RIM", [-2.6, -1.4, 3.1]
    elif med_lr > 0.05 and med_tb > 0.03:
        key_dir, key_pos = "TOP_RIGHT_KEY_WARM_RIM", [2.6, -1.4, 3.1]
    elif med_tb > 0.06:
        key_dir, key_pos = "OVERHEAD_STUDIO_KEY", [0.0, -0.4, 3.4]
    else:
        key_dir, key_pos = "BALANCED_FRONT_3POINT", [1.4, -2.2, 2.6]

    return {
        "surroundings_complexity_class": bg_class,
        "bg_edge_detail_pct": med_bg,
        "surroundings_glow_pct": med_glow,
        "surroundings_glow_class": glow_class,
        "suggested_emissive_strength": sugg_emissive,
        "floor_gloss_score": med_gloss,
        "has_reflective_glossy_floor": bool(has_gloss_floor),
        "suggested_floor_roughness": sugg_floor_rough,
        "center_to_outer_sharpness_ratio": med_bokeh,
        "use_shallow_dof_bokeh": use_shallow_dof,
        "suggested_blender_fstop": sugg_fstop,
        "key_light_direction": key_dir,
        "suggested_blender_key_loc": key_pos,
        "lr_light_bias": med_lr,
        "tb_light_bias": med_tb,
    }


# ---------------------------------------------------------------------------
# E02, E07, E08, E09: SHOTS, CHARACTER MOVEMENT, CAMERA MOVEMENT & EDITING REA
# ---------------------------------------------------------------------------
def _analyze_full_video_dynamics(src: Path, dur: float, out_dir: Path) -> Tuple[dict, dict, dict, dict, str]:
    """
    Separates CAMERA motion (2D FFT Phase Correlation + Radial Zoom) from CHARACTER movement
    (camera-compensated residual motion!) and classifies EVERY transition & editing cadence!
    Returns (E02_shots, E07_character_movement, E08_camera_movement, E09_editing_style, heatmap_path).
    """
    cut_probe = run_cmd(["ffmpeg", "-i", str(src), "-vf", "scale=320:-1,select='gt(scene,0.28)',showinfo", "-f", "null", "-"])
    raw_cuts = [round(float(m), 2) for m in re.findall(r"pts_time:([0-9.]+)", cut_probe.stderr)]
    cuts = []
    for t in raw_cuts:
        if t > 0.20 and (not cuts or (t - cuts[-1]) >= 0.25):
            cuts.append(t)

    boundaries = [0.0] + [c for c in cuts if c < dur - 0.15] + [round(dur, 2)]
    shots = [
        {"shot": i + 1, "start_s": round(boundaries[i], 2), "end_s": round(boundaries[i + 1], 2),
         "dur_s": round(boundaries[i + 1] - boundaries[i], 2), "mid_s": round(0.5 * (boundaries[i] + boundaries[i + 1]), 2)}
        for i in range(len(boundaries) - 1)
    ]
    shot_durs = [sh["dur_s"] for sh in shots] or [dur]
    hook_3s = sum(1 for c in cuts if c <= 3.0)
    hook_5s = sum(1 for c in cuts if c <= 5.0)

    # 1. Sample 8 fps across first 18s for per-shot camera moves, transitions, & character heatmap!
    m_dir = out_dir / "_dyn_tmp"
    m_dir.mkdir(parents=True, exist_ok=True)
    samp_dur = min(18.0, max(2.0, dur))
    fps_s = 8.0
    run_cmd(["ffmpeg", "-y", "-i", str(src), "-t", str(samp_dur), "-vf", f"fps={fps_s},scale=180:-1", str(m_dir / "m_%04d.jpg")])
    m_files = sorted(m_dir.glob("m_*.jpg"))

    total_diffs, cam_shifts, zoom_vals, char_residuals = [], [], [], []
    flash_white, flash_black, whip_pans, anime_impacts, shake_bursts = [], [], [], [], []
    shot_cam_moves = {}
    heatmap_acc = None
    prev_g = prev_rgb = None

    for idx, mf in enumerate(m_files):
        arr = np.array(Image.open(mf).convert("RGB"), dtype=np.float32)
        g = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
        ts = round(idx / fps_s, 2)
        if prev_g is not None and g.shape == prev_g.shape:
            tot_d = float(np.mean(np.abs(g - prev_g)))
            total_diffs.append(tot_d)

            # Camera pan + zoom
            dx, dy = _phase_shift_2d(prev_g, g)
            pan_mag = math.hypot(dx, dy)
            z_mag = _estimate_radial_zoom(prev_g, g)
            cam_shifts.append(pan_mag)
            zoom_vals.append(z_mag)

            # Camera-compensated PURE CHARACTER / PROP RESIDUAL MOTION (strictly excluding hard-cut frames!)
            near_cut = any(abs(ts - c) <= 0.16 for c in cuts)
            if (not near_cut) and abs(dx) < 35 and abs(dy) < 35 and tot_d < 22.0:
                comp = ndi_shift(prev_g, shift=(dy, dx), mode="nearest")
                res_map = np.abs(g - comp)
                # Ignore 10% border affected by shift wrap
                bh, bw = max(4, g.shape[0] // 10), max(4, g.shape[1] // 10)
                inner_res = res_map[bh:-bh, bw:-bw]
                c_res = float(np.mean(inner_res))
                char_residuals.append(c_res)
                if heatmap_acc is None:
                    heatmap_acc = np.zeros_like(res_map, dtype=np.float64)
                heatmap_acc += res_map

            # Transition & special editing event detectors
            mean_g, prev_mean = float(np.mean(g)), float(np.mean(prev_g))
            if mean_g > 232.0 and prev_mean < 195.0:
                flash_white.append(ts)
            if mean_g < 14.0 and prev_mean > 45.0:
                flash_black.append(ts)
            if pan_mag > 12.0 and tot_d > 16.0:
                whip_pans.append(ts)
            # Anime impact frame: extreme bimodal B&W contrast jump (>70% pixels pure black or pure white)
            if float(np.mean((g < 22) | (g > 233))) > 0.68 and abs(mean_g - prev_mean) > 45.0:
                anime_impacts.append(ts)
            if 1.5 <= pan_mag <= 8.0 and idx >= 2 and len(cam_shifts) >= 2 and cam_shifts[-2] >= 1.5:
                shake_bursts.append(ts)

            # Assign camera move vote to active shot
            cur_sh = next((sh["shot"] for sh in shots if sh["start_s"] <= ts <= sh["end_s"]), 1)
            bucket = shot_cam_moves.setdefault(cur_sh, {"dx": [], "dy": [], "pan": [], "zoom": [], "res": []})
            bucket["dx"].append(dx); bucket["dy"].append(dy); bucket["pan"].append(pan_mag); bucket["zoom"].append(z_mag)
            if char_residuals:
                bucket["res"].append(char_residuals[-1])
        prev_g, prev_rgb = g, arr
        mf.unlink(missing_ok=True)

    # Save Character Movement Heatmap (`ref_motion_heatmap.jpg`)!
    heatmap_path = ""
    if heatmap_acc is not None and np.max(heatmap_acc) > 1e-4:
        hm = heatmap_acc / (np.percentile(heatmap_acc, 99) + 1e-6)
        hm = np.clip(hm, 0.0, 1.0)
        hm_rgb = np.zeros((*hm.shape, 3), dtype=np.uint8)
        hm_rgb[..., 0] = np.clip(hm * 2.0 * 255, 0, 255).astype(np.uint8)
        hm_rgb[..., 1] = np.clip(np.maximum(0.0, hm * 2.0 - 0.6) * 255, 0, 255).astype(np.uint8)
        hm_rgb[..., 2] = np.clip((1.0 - hm) * 140, 0, 255).astype(np.uint8)
        hm_im = Image.fromarray(hm_rgb, mode="RGB").resize((420, int(420 * hm.shape[0] / max(1, hm.shape[1]))), Image.Resampling.BILINEAR)
        dr = ImageDraw.Draw(hm_im)
        dr.rectangle([0, 0, 420, 26], fill=(0, 0, 0))
        dr.text((8, 6), "CHARACTER & PROP MOTION HEATMAP (Red/Yellow = High Action)", fill=(255, 236, 64))
        hp = out_dir / "ref_motion_heatmap.jpg"
        hm_im.save(hp, quality=92)
        heatmap_path = str(hp)

    # 2. Sample 45 native consecutive frames (~1.5s at 25% mark) for EXACT Character Easing & 1s/2s/3s Cadence!
    cad_start = min(max(0.5, dur * 0.25), max(0.0, dur - 2.0))
    run_cmd(["ffmpeg", "-y", "-ss", str(round(cad_start, 2)), "-i", str(src), "-frames:v", "45", "-vf", "scale=160:-1", str(m_dir / "c_%04d.jpg")])
    c_files = sorted(m_dir.glob("c_*.jpg"))
    c_res_seq, c_dups = [], 0
    prev_c = None
    for cf in c_files:
        cg = np.array(Image.open(cf).convert("L"), dtype=np.float32)
        if prev_c is not None and cg.shape == prev_c.shape:
            dx, dy = _phase_shift_2d(prev_c, cg)
            comp = ndi_shift(prev_c, shift=(dy, dx), mode="nearest") if (abs(dx) < 25 and abs(dy) < 25) else prev_c
            d_c = float(np.mean(np.abs(cg[8:-8, 8:-8] - comp[8:-8, 8:-8])))
            c_res_seq.append(d_c)
            if d_c < 0.70:
                c_dups += 1
        prev_c = cg
        cf.unlink(missing_ok=True)
    try:
        m_dir.rmdir()
    except Exception:
        pass

    dup_pct = round((c_dups / max(1, len(c_res_seq))) * 100.0, 1)
    if dup_pct >= 58.0:
        cadence, step_hold = "animated_on_3s_limited_anime (8-10fps snappy holds)", 3
    elif dup_pct >= 34.0:
        cadence, step_hold = "animated_on_2s_cartoon_or_anime (12-15fps snappy pose-to-pose)", 2
    else:
        cadence, step_hold = "smooth_on_1s_pixar_or_cinema (24-30fps fluid motion)", 1

    # Estimate character snap duration (`move_frames`) from average continuous motion burst length!
    burst_lens = []
    if c_res_seq:
        thr_m = max(1.2, float(np.median(c_res_seq)) * 1.15)
        cur_b = 0
        for v in c_res_seq:
            if v >= thr_m:
                cur_b += 1
            elif cur_b > 0:
                burst_lens.append(cur_b); cur_b = 0
        if cur_b > 0:
            burst_lens.append(cur_b)
    est_move_f = int(round(float(np.median(burst_lens)))) if burst_lens else 8
    est_move_f = max(4, min(14, est_move_f))
    easing_style = (
        "SNAPPY_ANIME_COMIC_POP" if est_move_f <= 5
        else "PIXAR_FLUID_MOVING_HOLD" if est_move_f >= 9
        else "BALANCED_CARTOON_S_CURVE"
    )

    # Classify per-shot camera choreography
    shot_choreo = []
    move_counts = {}
    for sh in shots[:16]:
        b = shot_cam_moves.get(sh["shot"])
        if b and b["pan"]:
            mpan = float(np.median(b["pan"]))
            mzoom = float(np.median(b["zoom"]))
            mdx, mdy = float(np.median(b["dx"])), float(np.median(b["dy"]))
            if mpan > 10.0:
                mv = "WHIP_PAN"
            elif abs(mzoom) >= 1.6:
                mv = "PUSH_IN_ZOOM" if mzoom > 0 else "PULL_OUT_ZOOM"
            elif mpan >= 2.2:
                mv = ("PAN_RIGHT" if mdx < 0 else "PAN_LEFT") if abs(mdx) >= abs(mdy) else ("TILT_DOWN" if mdy < 0 else "TILT_UP")
            elif mpan >= 0.7:
                mv = "HANDHELD_OR_SUBTLE_DRIFT"
            else:
                mv = "STATIC_LOCKED_FRAME"
        else:
            mv = "UNMEASURED_LATE_SHOT"
        if mv != "UNMEASURED_LATE_SHOT":
            move_counts[mv] = move_counts.get(mv, 0) + 1
        shot_choreo.append({**sh, "camera_move": mv})

    # Transition classification
    trans_types = ["HARD_CUT"]
    if flash_white:
        trans_types.append("FLASH_WHITE_IMPACT")
    if flash_black:
        trans_types.append("FLASH_BLACK_STINGER")
    if whip_pans:
        trans_types.append("WHIP_PAN_BRIDGE")
    if anime_impacts:
        trans_types.append("ANIME_BW_IMPACT_FRAME")

    # Pacing arc: compare first half shot lengths vs second half (safe for single-shot continuous videos!)
    mid_i = max(1, len(shot_durs) // 2)
    h1 = float(np.mean(shot_durs[:mid_i]))
    h2 = float(np.mean(shot_durs[mid_i:])) if shot_durs[mid_i:] else h1
    pacing_arc = (
        "ACCELERATING_CLIMAX" if h2 < h1 * 0.82
        else "FAST_HOOK_THEN_EXPLAINER" if h1 < h2 * 0.82
        else "STEADY_RHYTHMIC_CUTS"
    )

    mean_char_res = round(float(np.mean(char_residuals)), 2) if char_residuals else 0.0
    char_hold_pct = round(float(np.mean([v < 1.6 for v in char_residuals]) * 100.0), 1) if char_residuals else 0.0
    cam_pan_pct = round(float(np.mean([s >= 1.2 for s in cam_shifts]) * 100.0), 1) if cam_shifts else 0.0
    zoom_active_pct = round(float(np.mean([abs(z) >= 1.4 for z in zoom_vals]) * 100.0), 1) if zoom_vals else 0.0

    e02 = {
        "total_shots": len(shots), "cuts_count": len(cuts), "hook_0_3s_cuts": hook_3s, "hook_0_5s_cuts": hook_5s,
        "min_shot_sec": round(min(shot_durs), 2), "median_shot_sec": round(float(np.median(shot_durs)), 2),
        "avg_shot_sec": round(float(np.mean(shot_durs)), 2), "max_shot_sec": round(max(shot_durs), 2),
        "mean_motion_energy": round(float(np.mean(total_diffs)), 2) if total_diffs else 0.0,
        "static_hold_pct": round(float(np.mean([d < 2.2 for d in total_diffs]) * 100.0), 1) if total_diffs else 0.0,
        "shots": shots[:24],
    }
    e07 = {
        "character_motion_energy_cam_compensated": mean_char_res,
        "character_hold_pct": char_hold_pct,
        "animation_cadence": cadence,
        "step_hold_frames": step_hold,
        "consecutive_hold_frame_pct": dup_pct,
        "estimated_pose_move_frames": est_move_f,
        "easing_curve_style": easing_style,
        "motion_heatmap_img": heatmap_path,
    }
    e08 = {
        "camera_pan_active_pct": cam_pan_pct,
        "camera_zoom_active_pct": zoom_active_pct,
        "handheld_or_shake_events": len(shake_bursts),
        "whip_pan_timestamps": whip_pans[:12],
        "dominant_camera_moves": move_counts,
        "shot_by_shot_choreography": shot_choreo,
    }
    e09 = {
        "editing_pacing_arc": pacing_arc,
        "detected_transition_types": trans_types,
        "flash_white_timestamps": flash_white[:10],
        "flash_black_timestamps": flash_black[:10],
        "anime_impact_frame_timestamps": anime_impacts[:10],
        "cuts_per_minute": round((len(cuts) / max(1.0, dur)) * 60.0, 1),
    }
    return e02, e07, e08, e09, heatmap_path


# ---------------------------------------------------------------------------
# E06 & E10: MULTI-BAND ACOUSTIC SFX FAMILY CLASSIFIER + AUDIO DNA
# ---------------------------------------------------------------------------
def _analyze_audio_and_sfx_style(src: Path, out_dir: Path, transcribe: bool = False) -> Tuple[dict, dict]:
    wav_full = out_dir / "_ref_audio_full.wav"
    wav_clip = out_dir / "ref_audio_15s.wav"
    r = run_cmd(["ffmpeg", "-y", "-i", str(src), "-vn", "-ar", "22050", "-ac", "1", str(wav_full)])
    if r.returncode != 0 or not wav_full.exists() or wav_full.stat().st_size < 1000:
        return {"present": False}, {"present": False}

    run_cmd(["ffmpeg", "-y", "-i", str(wav_full), "-t", "15", str(wav_clip)])
    vol = run_cmd(["ffmpeg", "-i", str(wav_full), "-af", "volumedetect", "-f", "null", "-"])
    m_mean = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", vol.stderr)
    m_max = re.search(r"max_volume:\s*([-\d.]+)\s*dB", vol.stderr)
    mean_db = float(m_mean.group(1)) if m_mean else None
    max_db = float(m_max.group(1)) if m_max else None

    bpm, spectral_centroid_hz, pitch_median_hz, dur_s = None, None, None, 0.0
    silence_dropouts, sfx_events = [], []
    fam_counts = {"bass_impact_thud_braam": 0, "mid_whoosh_swipe_door": 0, "highmid_pop_click_buzzer": 0, "air_ding_sparkle_shatter": 0}

    try:
        with wave.open(str(wav_full), "rb") as wf:
            sr = wf.getframerate()
            y = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        dur_s = round(len(y) / float(sr), 2)

        hop = max(1, int(sr * 0.05))
        win = hop * 2
        n_frames = max(1, (len(y) - win) // hop)
        frames = y[np.arange(win)[None, :] + (np.arange(n_frames) * hop)[:, None]]
        rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
        rms_db = 20.0 * np.log10(np.maximum(rms, 1e-6))
        med_db = float(np.median(rms_db))

        # Silence / Comedy Drop-Outs (>= 0.25s below med_db - 18 dB)
        silent = rms_db < (med_db - 18.0)
        run_start = None
        for i, is_s in enumerate(silent):
            if is_s and run_start is None:
                run_start = i
            elif (not is_s or i == len(silent) - 1) and run_start is not None:
                end_i = i if not is_s else i + 1
                d_len = (end_i - run_start) * 0.05
                if d_len >= 0.25 and run_start > 1 and end_i < len(silent) - 1:
                    silence_dropouts.append({"start_s": round(run_start * 0.05, 2), "end_s": round(end_i * 0.05, 2), "dur_s": round(d_len, 2)})
                run_start = None

        # Multi-band FFT spectral fingerprinting of EVERY transient SFX onset!
        mag = np.abs(np.fft.rfft(frames * np.hanning(win).astype(np.float32), axis=1))
        freqs = np.fft.rfftfreq(win, d=1.0 / sr)
        spectral_centroid_hz = round(float(np.median(np.sum(mag * freqs[None, :], axis=1) / (np.sum(mag, axis=1) + 1e-6))), 1)

        b_sub = (freqs >= 25) & (freqs < 160)
        b_mid = (freqs >= 160) & (freqs < 750)
        b_hi  = (freqs >= 750) & (freqs < 3500)
        b_air = (freqs >= 3500) & (freqs <= 11000)

        # Multi-band relative transient flux fingerprinting (corrects 1/f pink-noise slope!)
        pos_diff = np.maximum(0.0, np.diff(mag, axis=0))
        flux = np.sum(pos_diff, axis=1)
        if len(flux) > 10:
            bg_sub = float(np.median(np.mean(mag[:, b_sub], axis=1))) + 1e-4
            bg_mid = float(np.median(np.mean(mag[:, b_mid], axis=1))) + 1e-4
            bg_hi  = float(np.median(np.mean(mag[:, b_hi], axis=1))) + 1e-4
            bg_air = float(np.median(np.mean(mag[:, b_air], axis=1))) + 1e-4
            thr = float(np.percentile(flux, 88))
            last_p = -10
            for i in range(1, len(flux) - 1):
                if flux[i] > thr and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1] and (i - last_p) >= 6:
                    d_i = pos_diff[i]
                    e_sub = float(np.mean(d_i[b_sub])) / bg_sub
                    e_mid = float(np.mean(d_i[b_mid])) / bg_mid
                    e_hi  = float(np.mean(d_i[b_hi]))  / bg_hi
                    e_air = float(np.mean(d_i[b_air])) / bg_air
                    dom = max((e_sub, "bass_impact_thud_braam", "thud"),
                              (e_mid, "mid_whoosh_swipe_door", "whoosh"),
                              (e_hi,  "highmid_pop_click_buzzer", "pop"),
                              (e_air, "air_ding_sparkle_shatter", "ding"), key=lambda x: x[0])
                    fam_counts[dom[1]] += 1
                    sfx_events.append({"time_s": round((i + 1) * 0.05, 2), "family": dom[1], "grabityman_sfx": dom[2]})
                    last_p = i
                    if len(sfx_events) >= 50:
                        break
            f_z = flux - np.mean(flux)
            ac = np.correlate(f_z, f_z, mode="full")[len(f_z) - 1:]
            lag_min, lag_max = max(2, int(round((60.0 / 175.0) / 0.05))), min(len(ac) - 1, int(round((60.0 / 75.0) / 0.05)))
            if lag_max > lag_min:
                bpm = round(60.0 / ((lag_min + int(np.argmax(ac[lag_min:lag_max + 1]))) * 0.05), 1)

        # Voice fundamental pitch
        pitches = []
        l_lo, l_hi = int(sr / 340.0), int(sr / 80.0)
        for i in range(0, min(n_frames, int(15.0 / 0.05)), 2):
            if rms_db[i] < med_db - 6.0:
                continue
            seg = frames[i] - np.mean(frames[i])
            c = np.correlate(seg, seg, mode="full")[len(seg) - 1:]
            if c[0] <= 1e-6 or l_hi >= len(c):
                continue
            pk = l_lo + int(np.argmax(c[l_lo:l_hi]))
            if c[pk] / c[0] > 0.35:
                pitches.append(sr / float(pk))
        if len(pitches) >= 5:
            pitch_median_hz = round(float(np.median(pitches)), 1)
    except Exception:
        pass
    finally:
        if wav_full.exists():
            wav_full.unlink()

    transcript_info = None
    if transcribe and wav_clip.exists():
        try:
            import whisperx
            dev = "cuda" if __import__("torch").cuda.is_available() else "cpu"
            model = whisperx.load_model("base", dev, compute_type="float16" if dev == "cuda" else "int8")
            res = model.transcribe(str(wav_clip), batch_size=8)
            full_txt = " ".join(s.get("text", "").strip() for s in res.get("segments", [])).strip()
            transcript_info = {"first_15s_text": full_txt[:400], "est_words_per_sec": round(len(full_txt.split()) / min(15.0, max(1.0, dur_s)), 2)}
        except Exception as exc:
            transcript_info = {"error": str(exc)[:120]}

    tot_sfx = max(1, len(sfx_events))
    fam_pct = {k: round((v / tot_sfx) * 100.0, 1) for k, v in fam_counts.items()}
    sugg_bgm_mood = (
        "chaotic_panic" if (bpm and bpm >= 138)
        else "quirky_comedy" if (spectral_centroid_hz and spectral_centroid_hz >= 1700)
        else "suspense_mystery" if (spectral_centroid_hz and spectral_centroid_hz < 1200)
        else "upbeat_aha"
    )
    e06 = {
        "present": True, "duration_sec": dur_s, "sample_wav": str(wav_clip) if wav_clip.exists() else "",
        "mean_volume_db": mean_db, "max_volume_db": max_db, "estimated_bpm": bpm,
        "spectral_brightness_hz": spectral_centroid_hz, "voice_median_pitch_hz": pitch_median_hz,
        "voice_register_hint": (
            "deep_male" if (pitch_median_hz and pitch_median_hz < 135)
            else "energetic_mid_male" if (pitch_median_hz and pitch_median_hz < 185)
            else "bright_high_or_female" if pitch_median_hz else "unknown"
        ),
        "suggested_bgm_mood": sugg_bgm_mood,
        "silence_dropouts_count": len(silence_dropouts), "silence_dropouts": silence_dropouts[:10],
        "transcript": transcript_info,
    }
    rec_sfx = []
    for k, sfx_list in (
        ("bass_impact_thud_braam", ["thud", "braam", "door_slam"]),
        ("mid_whoosh_swipe_door", ["whoosh", "whip_pan", "swipe"]),
        ("highmid_pop_click_buzzer", ["pop", "ui_click", "buzzer", "record_scratch"]),
        ("air_ding_sparkle_shatter", ["ding", "sparkle", "shutter"]),
    ):
        if fam_pct.get(k, 0) >= 15.0:
            rec_sfx.extend(sfx_list)
    e10 = {
        "present": True,
        "sfx_onset_spikes_count": len(sfx_events),
        "sfx_density_per_10s": round((len(sfx_events) / max(1.0, dur_s)) * 10.0, 1),
        "sfx_family_mix_pct": fam_pct,
        "sfx_events_sample": sfx_events[:20],
        "recommended_grabityman_sfx_palette": rec_sfx,
    }
    return e06, e10


# ---------------------------------------------------------------------------
# VISUAL PROOF ARTIFACTS & 3D LUT GENERATOR
# ---------------------------------------------------------------------------
def _save_palette_swatch(palette: List[dict], out_path: Path, title: str):
    W, H = 980, 190
    im = Image.new("RGB", (W, H), (16, 18, 24))
    dr = ImageDraw.Draw(im)
    dr.text((14, 10), title, fill=(240, 244, 255))
    cw = (W - 28) // max(1, len(palette))
    for i, c in enumerate(palette):
        x0, x1 = 14 + i * cw, 14 + (i + 1) * cw - 8
        dr.rectangle([x0, 38, x1, 126], fill=tuple(c["rgb"]), outline=(255, 255, 255), width=2)
        dr.text((x0 + 2, 132), c["hex"].upper(), fill=(255, 255, 255))
        dr.text((x0 + 2, 150), f"{c['pct']}%", fill=(185, 198, 218))
        dr.text((x0 + 2, 166), c["role"][:12], fill=(130, 220, 255))
    im.save(out_path, quality=94)


def _save_zoom_crops(im: Image.Image, out_path: Path):
    W, H = im.size
    cw, ch = max(120, W // 2), max(120, H // 3)
    crops = [
        ("TOP ZONE (1:1)", (W // 4, 0, min(W, W // 4 + cw), min(H, ch))),
        ("CENTER-LEFT (1:1)", (0, H // 4, min(W, cw), min(H, H // 4 + ch))),
        ("CENTER-RIGHT (1:1)", (max(0, W - cw), H // 4, W, min(H, H // 4 + ch))),
        ("LOWER CAPTION ZONE (1:1)", (W // 4, max(0, int(H * 0.58)), min(W, W // 4 + cw), min(H, int(H * 0.58) + ch))),
    ]
    tw, th = 440, 380
    sheet = Image.new("RGB", (tw * 2, th * 2), (16, 18, 24))
    dr = ImageDraw.Draw(sheet)
    for idx, (lbl, box) in enumerate(crops):
        c_im = im.convert("RGB").crop(box).resize((tw, th), Image.Resampling.LANCZOS)
        ox, oy = (idx % 2) * tw, (idx // 2) * th
        sheet.paste(c_im, (ox, oy))
        dr.rectangle([ox, oy, ox + 225, oy + 26], fill=(0, 0, 0))
        dr.text((ox + 8, oy + 6), lbl, fill=(255, 236, 64))
    sheet.save(out_path, quality=95)


def _save_proportion_grid(im: Image.Image, out_path: Path):
    th = 1080
    tw = max(360, int(round(th * (im.width / max(1, im.height)))))
    g_im = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
    dr = ImageDraw.Draw(g_im)
    for k in range(1, 10):
        x, y = int(round(tw * k / 10.0)), int(round(th * k / 10.0))
        col = (255, 230, 60) if k in (3, 5, 7) else (40, 230, 255)
        w_ln = 2 if k == 5 else 1
        dr.line([(x, 0), (x, th)], fill=col, width=w_ln)
        dr.line([(0, y), (tw, y)], fill=col, width=w_ln)
        dr.rectangle([x + 2, 4, x + 36, 20], fill=(0, 0, 0)); dr.text((x + 5, 6), f"0.{k}", fill=col)
        dr.rectangle([4, y + 2, 38, y + 18], fill=(0, 0, 0)); dr.text((7, y + 4), f"0.{k}", fill=col)
    g_im.save(out_path, quality=94)


def _extract_frame_image(src: Path, ts: float, tmp_jpg: Path) -> Image.Image:
    if src.suffix.lower() in IMAGE_EXTS:
        return Image.open(src).convert("RGB")
    r = run_cmd(["ffmpeg", "-y", "-ss", str(max(0.0, ts)), "-i", str(src), "-frames:v", "1", str(tmp_jpg)])
    if r.returncode != 0 or not tmp_jpg.exists():
        run_cmd(["ffmpeg", "-y", "-i", str(src), "-frames:v", "1", str(tmp_jpg)])
    return Image.open(tmp_jpg).convert("RGB")


def _generate_cube_lut(ref_lab_mean: List[float], ref_lab_std: List[float], out_cube: Path, size: int = 17, strength: float = 0.50):
    base_mean = np.array([52.0, 0.0, 0.0], dtype=np.float64)
    base_std = np.array([24.0, 18.0, 18.0], dtype=np.float64)
    tgt_mean = np.array(ref_lab_mean, dtype=np.float64)
    tgt_std = np.clip(np.array(ref_lab_std, dtype=np.float64), 6.0, 45.0)
    eff_mean = base_mean + (tgt_mean - base_mean) * strength
    eff_scale = np.clip(1.0 + ((tgt_std / base_std) - 1.0) * (strength * 0.65), 0.72, 1.35)
    vals = np.linspace(0.0, 1.0, size)
    grid = np.array([(r, g, b) for b in vals for g in vals for r in vals], dtype=np.float64)
    lab = _rgb_to_lab(grid * 255.0)
    adj_lab = (lab - base_mean) * eff_scale + eff_mean
    prot = np.clip(np.minimum((lab[..., 0] - 5.0) / 14.0, (96.0 - lab[..., 0]) / 12.0), 0.0, 1.0)
    out_rgb = np.clip(_lab_to_rgb(lab * (1.0 - prot[..., None]) + adj_lab * prot[..., None]) / 255.0, 0.0, 1.0)
    lines = ["# GrabityMan REA v3.0 3D Color-Match LUT", 'TITLE "REA_v3_Carbon_Copy"', f"LUT_3D_SIZE {size}", "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"]
    lines.extend(f"{r:.6f} {g:.6f} {b:.6f}" for r, g, b in out_rgb)
    out_cube.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# AUTO-EMIT ALL 7 DROP-IN PRODUCTION FILES
# ---------------------------------------------------------------------------
def _emit_dropin_code(rea_dir: Path, ledger: dict) -> dict:
    gen = rea_dir / "generated"
    gen.mkdir(parents=True, exist_ok=True)
    ev = ledger["evidence"]
    e01 = ev["E01_container"]
    e03 = ev["E03_color_and_lighting"]
    e04 = ev["E04_lineart_and_shading"]
    e05 = ev["E05_layout_and_captions"]
    e11 = ev["E11_animation_style"]
    e12 = ev["E12_graphics_and_ui"]
    e13 = ev["E13_surroundings_and_depth"]
    bp = e03["lighting"]["blender_look_params"]
    pal = e03["palette"]

    # 1. rea_blender_look_lock.py (Look + Color Mgmt + DOF + Key-Light + Cel/PBR + Outlines + 8-Color Palette!)
    pal_dict = {f"c{i+1}_{c['role']}": c["linear_rgb"] + [1.0] for i, c in enumerate(pal)}
    pal_hex = {f"c{i+1}_{c['role']}": c["hex"] for i, c in enumerate(pal)}
    blender_py = gen / "rea_blender_look_lock.py"
    blender_py.write_text(
        '"""Auto-Generated by GrabityMan REA v3.5 - Drop-in Blender 4.5 Carbon-Copy Look, Lighting, Glow, Floor Shine, Particles, DOF & Shading Lock!"""\n'
        "import random\n"
        "import bpy\n\n"
        f"REA_SOURCE = {ledger['source']!r}\n"
        f"REA_STYLE_CLASS = {e04['render_style_class']!r}\n"
        f"REA_SHADING_MODEL = {e11['shading_model']!r}\n"
        f"REA_ART_SKILL = {e11['recommended_blender_art_skill']!r}\n"
        f"REA_COLOR_MGMT = {e11['blender_color_management']!r}\n"
        f"REA_USE_TOON_RAMP = {bool(e11['use_toon_colorramp'])}\n"
        f"REA_PALETTE_HEX = {json.dumps(pal_hex, indent=2)}\n"
        f"REA_PALETTE_LINEAR_RGBA = {json.dumps(pal_dict, indent=2)}\n"
        f"REA_INK_LINEAR_RGBA = {e04['ink_linear_rgb'] + [1.0]!r}\n"
        f"REA_HULL_THICKNESS = {e04['suggested_blender_hull_thickness']}\n"
        f"REA_LINEART_RADIUS = {e04['suggested_blender_lineart_radius']}\n"
        f"REA_HAS_OUTLINES = {bool(e04['has_bold_ink_outlines'])}\n"
        f"REA_KEY_LIGHT_DIR = {e13['key_light_direction']!r}\n"
        f"REA_KEY_LIGHT_LOC = {tuple(e13['suggested_blender_key_loc'])!r}\n"
        f"REA_USE_SHALLOW_DOF = {bool(e13['use_shallow_dof_bokeh'])}\n"
        f"REA_DOF_FSTOP = {e13['suggested_blender_fstop']}\n"
        f"REA_SURROUNDINGS_GLOW_CLASS = {e13.get('surroundings_glow_class', 'SOFT_MATTE_NATURAL')!r}\n"
        f"REA_EMISSIVE_STRENGTH = {e13.get('suggested_emissive_strength', 1.2)}\n"
        f"REA_FLOOR_REFLECTIVE = {bool(e13.get('has_reflective_glossy_floor', False))}\n"
        f"REA_FLOOR_ROUGHNESS = {e13.get('suggested_floor_roughness', 0.45)}\n"
        f"REA_HAS_PARTICLES = {bool(e12.get('has_3d_particles_or_sparkles', False))}\n"
        f"REA_PARTICLE_STYLE = {e12.get('particle_style_hint', 'CLEAN_ZERO_PARTICLES')!r}\n\n"
        "def apply_rea_look_lock(scene, comp_nodes=None, gp_lineart=None, cam=None, key_light=None):\n"
        '    """Applies exact measured Exposure, AgX/Standard view transform, ColorBalance, Vignette, Glare, DOF, Key Light & LineArt."""\n'
        "    try:\n"
        "        scene.view_settings.view_transform = REA_COLOR_MGMT\n"
        "    except Exception:\n"
        "        pass\n"
        f"    scene.view_settings.exposure = {bp['exposure']}\n"
        "    if comp_nodes:\n"
        "        cb = comp_nodes.get('color_balance')\n"
        "        if cb:\n"
        f"            cb.lift = {tuple(bp['cb_lift'])}\n"
        f"            cb.gamma = {tuple(bp['cb_gamma'])}\n"
        f"            cb.gain = {tuple(bp['cb_gain'])}\n"
        "        vm = comp_nodes.get('vignette_mix')\n"
        "        if vm:\n"
        f"            vm.inputs['Fac'].default_value = {bp['vignette_fac']}\n"
        "        gl = comp_nodes.get('glare')\n"
        "        if gl:\n"
        f"            gl.inputs['Threshold'].default_value = {bp['glare_threshold']}\n"
        f"            gl.inputs['Strength'].default_value = {bp['glare_strength']}\n"
        "    if cam is None:\n"
        "        cam = scene.camera\n"
        "    if cam and hasattr(cam.data, 'dof'):\n"
        "        cam.data.dof.use_dof = REA_USE_SHALLOW_DOF\n"
        "        cam.data.dof.aperture_fstop = REA_DOF_FSTOP\n"
        "    if key_light is not None:\n"
        "        key_light.location = REA_KEY_LIGHT_LOC\n"
        "    if gp_lineart is None:\n"
        "        gp_lineart = bpy.data.objects.get('RickstyleLineArt')\n"
        "    if gp_lineart and gp_lineart.modifiers:\n"
        "        gp_lineart.hide_render = (not REA_HAS_OUTLINES)\n"
        "        if REA_HAS_OUTLINES:\n"
        "            gp_lineart.modifiers[0].radius = REA_LINEART_RADIUS\n"
        "    return True\n\n"
        "def make_rea_anime_cel_mat(name, base_rgba, shadow_mult=0.55):\n"
        '    """Ready-to-use 2-tone Anime/Comic Cel-Shader node tree (ShaderToRGB -> Constant ColorRamp)."""\n'
        "    mat = bpy.data.materials.new(name)\n"
        "    mat.use_nodes = True\n"
        "    nt = mat.node_tree; nt.nodes.clear()\n"
        "    bsdf = nt.nodes.new('ShaderNodeBsdfDiffuse')\n"
        "    bsdf.inputs['Color'].default_value = (1, 1, 1, 1)\n"
        "    s2r = nt.nodes.new('ShaderNodeShaderToRGB')\n"
        "    ramp = nt.nodes.new('ShaderNodeValToRGB')\n"
        "    ramp.color_ramp.interpolation = 'CONSTANT'\n"
        "    ramp.color_ramp.elements[0].position = 0.0\n"
        "    ramp.color_ramp.elements[0].color = (base_rgba[0]*shadow_mult, base_rgba[1]*shadow_mult, base_rgba[2]*shadow_mult, 1.0)\n"
        "    ramp.color_ramp.elements[1].position = 0.42\n"
        "    ramp.color_ramp.elements[1].color = tuple(base_rgba)\n"
        "    out = nt.nodes.new('ShaderNodeOutputMaterial')\n"
        "    nt.links.new(bsdf.outputs[0], s2r.inputs[0])\n"
        "    nt.links.new(s2r.outputs[0], ramp.inputs[0])\n"
        "    nt.links.new(ramp.outputs[0], out.inputs[0])\n"
        "    return mat\n\n"
        "def make_rea_pbr_mat(name, base_rgba, roughness=0.45, coat_weight=0.0, metallic=0.0):\n"
        '    """Ready-to-use Photoreal/Pixar PBR Principled BSDF material helper."""\n'
        "    mat = bpy.data.materials.new(name)\n"
        "    mat.use_nodes = True\n"
        "    bsdf = mat.node_tree.nodes.get('Principled BSDF')\n"
        "    if bsdf:\n"
        "        bsdf.inputs['Base Color'].default_value = tuple(base_rgba)\n"
        "        bsdf.inputs['Roughness'].default_value = roughness\n"
        "        bsdf.inputs['Metallic'].default_value = metallic\n"
        "        if 'Coat Weight' in bsdf.inputs:\n"
        "            bsdf.inputs['Coat Weight'].default_value = coat_weight\n"
        "    return mat\n\n"
        "def make_rea_glow_screen_mat(name, base_rgba, strength=None):\n"
        '    """Emissive glowing monitor/neon/portal material calibrated to reference surroundings glow."""\n'
        "    s = REA_EMISSIVE_STRENGTH if strength is None else strength\n"
        "    mat = bpy.data.materials.new(name)\n"
        "    mat.use_nodes = True\n"
        "    bsdf = mat.node_tree.nodes.get('Principled BSDF')\n"
        "    if bsdf:\n"
        "        bsdf.inputs['Base Color'].default_value = tuple(base_rgba)\n"
        "        if 'Emission Color' in bsdf.inputs:\n"
        "            bsdf.inputs['Emission Color'].default_value = tuple(base_rgba)\n"
        "            bsdf.inputs['Emission Strength'].default_value = s\n"
        "    return mat\n\n"
        "def make_rea_floor_mat(name, base_rgba):\n"
        '    """Floor material calibrated to reference glossy specular reflection vs matte roughness."""\n'
        "    coat = 0.65 if REA_FLOOR_REFLECTIVE else 0.0\n"
        "    return make_rea_pbr_mat(name, base_rgba, roughness=REA_FLOOR_ROUGHNESS, coat_weight=coat)\n\n"
        "def spawn_rea_ambient_particles(collection, count=42, bounds=((-3.0, 3.0), (-2.0, 4.0), (0.4, 3.8)), color_rgba=(0.95, 0.98, 1.0, 1.0), seed=42):\n"
        '    """Spawns calibrated 3D floating ambient sparkles / space crystals / dust motes when reference has particles."""\n'
        "    if not REA_HAS_PARTICLES:\n"
        "        return []\n"
        "    rng = random.Random(seed)\n"
        "    mat = make_rea_glow_screen_mat('REA_ParticleGlowMat', color_rgba, strength=max(1.8, REA_EMISSIVE_STRENGTH))\n"
        "    objs = []\n"
        "    for i in range(count):\n"
        "        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(0.012, 0.036),\n"
        "            location=(rng.uniform(*bounds[0]), rng.uniform(*bounds[1]), rng.uniform(*bounds[2])))\n"
        "        ob = bpy.context.active_object\n"
        "        ob.name = f'REA_Particle_{i:02d}'\n"
        "        ob.data.materials.append(mat)\n"
        "        for c in list(ob.users_collection):\n"
        "            c.objects.unlink(ob)\n"
        "        collection.objects.link(ob)\n"
        "        objs.append(ob)\n"
        "    return objs\n",
        encoding="utf-8",
    )

    # 2. rea_motion_and_camera_dna.py (Character Movement + Camera Choreography + Editing Specs!)
    e07 = ev.get("E07_character_movement") or {}
    e08 = ev.get("E08_camera_movement") or {}
    e09 = ev.get("E09_editing_style") or {}
    mot_py = gen / "rea_motion_and_camera_dna.py"
    mot_py.write_text(
        '"""Auto-Generated by GrabityMan REA v3.0 - Character Movement, Camera Choreography & Editing DNA!"""\n'
        f"REA_ANIM_CADENCE = {e07.get('animation_cadence', 'smooth_on_1s')!r}\n"
        f"REA_STEP_HOLD_FRAMES = {e07.get('step_hold_frames', 1)}\n"
        f"REA_POSE_MOVE_FRAMES = {e07.get('estimated_pose_move_frames', 8)}\n"
        f"REA_EASING_STYLE = {e07.get('easing_curve_style', 'PIXAR_FLUID_MOVING_HOLD')!r}\n"
        f"REA_CAMERA_PAN_ACTIVE_PCT = {e08.get('camera_pan_active_pct', 0.0)}\n"
        f"REA_CAMERA_ZOOM_ACTIVE_PCT = {e08.get('camera_zoom_active_pct', 0.0)}\n"
        f"REA_TRANSITION_TYPES = {e09.get('detected_transition_types', ['HARD_CUT'])!r}\n"
        f"REA_PACING_ARC = {e09.get('editing_pacing_arc', 'STEADY_RHYTHMIC_CUTS')!r}\n"
        f"REA_SHOT_CHOREOGRAPHY = {json.dumps(e08.get('shot_by_shot_choreography', []), indent=2)}\n",
        encoding="utf-8",
    )

    # 3. rea_grade.cube (3D LUT for FFmpeg!)
    cube_p = gen / "rea_grade.cube"
    _generate_cube_lut(e03["lighting"]["lab_mean"], e03["lighting"]["lab_std"], cube_p, size=17, strength=0.50)

    # 4. rea_captions_style.ass
    is_vert = e01.get("aspect") == "9:16"
    pw, ph = (1080, 1920) if is_vert else (1920, 1080)
    fsize = 86 if is_vert else 68
    outline_w = max(5, min(14, int(round(e04["est_outline_thickness_px"] * 1.4)))) if e04["has_bold_ink_outlines"] else 8
    ass_p = gen / "rea_captions_style.ass"
    ass_p.write_text(
        "[Script Info]\nScriptType: v4.00+\n"
        f"PlayResX: {pw}\nPlayResY: {ph}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: REAClone,Arial Black,{fsize},{e05['suggested_ass_primary_color']},{e05['suggested_ass_secondary_color']},&H00000000,&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,{outline_w},3,2,60,60,{e05['suggested_ass_margin_v']},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n",
        encoding="utf-8",
    )

    # 5. rea_sfx_and_audio_template.json
    aud_p = gen / "rea_sfx_and_audio_template.json"
    aud_p.write_text(json.dumps({
        "audio_profile": ev.get("E06_audio_forensics", "image_only"),
        "sfx_style": ev.get("E10_sfx_style", "image_only"),
    }, indent=2), encoding="utf-8")

    # 6. rea_full_spec.json
    spec_p = gen / "rea_full_spec.json"
    spec_p.write_text(json.dumps({
        "rea_version": "3.5",
        "art_skill_route": e11["recommended_blender_art_skill"],
        "engine": e04["recommended_engine"],
        "ffmpeg_lut_filter": f"lut3d='{cube_p.as_posix()}'",
        "surroundings": e13,
        "graphics_ui": e12,
        "animation_shading": e11,
    }, indent=2), encoding="utf-8")

    # 7. rea_clone_prompt.txt
    prompt_p = gen / "rea_clone_prompt.txt"
    top_hex_str = ", ".join(f"{c['hex']} ({c['role']})" for c in pal[:6])
    prompt_p.write_text(
        f"FORENSIC REA v3.5 CARBON-COPY STYLE LOCK (Source: {Path(ledger['source']).name})\r\n"
        f"- Aspect Ratio: {e01['aspect']} ({e01['width']}x{e01['height']})\r\n"
        f"- Style Class: {e04['render_style_class']} | Shading: {e11['shading_model']} | Art Skill: {e11['recommended_blender_art_skill']}\r\n"
        f"- Outlines: Bold={e04['has_bold_ink_outlines']} (Ink {e04['ink_color_hex']}, Exact Width ~{e04['est_outline_thickness_px']}px)\r\n"
        f"- Master Palette: {top_hex_str}\r\n"
        f"- Surroundings, Glow & Floor: {e13['surroundings_complexity_class']} | Glow={e13.get('surroundings_glow_class')} | FloorGloss={e13.get('has_reflective_glossy_floor')} (rough={e13.get('suggested_floor_roughness')}) | Shallow DOF={e13['use_shallow_dof_bokeh']} (f/{e13['suggested_blender_fstop']}) | Key Light={e13['key_light_direction']}\r\n"
        f"- Lighting & Grade: Luma {e03['lighting']['mean_luma']}, Contrast {e03['lighting']['contrast_std']}, Split-Tone {e03['lighting']['split_tone_hint']}, Glow {e03['lighting']['bloom_highlight_pct']}%\r\n"
        f"- Graphics, Particles & Text: {e12['graphics_density_class']} | Particles={e12.get('particle_style_hint')} | Top {e05['top_headline_band_pct']} | Captions {e05['lower_caption_band_pct']} ({e05['detected_caption_color_hex']})\r\n",
        encoding="utf-8",
    )

    return {
        "blender_look_lock": str(blender_py),
        "motion_and_camera_dna": str(mot_py),
        "ffmpeg_3d_lut": str(cube_p),
        "ass_caption_style": str(ass_p),
        "sfx_and_audio_template": str(aud_p),
        "full_spec": str(spec_p),
        "clone_prompt": str(prompt_p),
    }


# ---------------------------------------------------------------------------
# CLI COMMANDS: dissect, emit-code, crop, compare, ledger, verify-gate
# ---------------------------------------------------------------------------
def cmd_dissect(args):
    src = Path(args.input).expanduser().resolve()
    if not src.exists():
        print(json.dumps({"ok": False, "error": f"Input not found: {src}"}))
        sys.exit(1)
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    is_img = src.suffix.lower() in IMAGE_EXTS

    evidence, artifacts = {}, {}
    sample_images: List[Image.Image] = []

    if is_img:
        hero_im = Image.open(src).convert("RGB")
        W, H = hero_im.size
        sample_images = [hero_im]
        evidence["E01_container"] = {
            "type": "observation", "kind": "image", "source": str(src),
            "width": W, "height": H, "aspect": "9:16" if H > W else ("16:9" if W > H else "1:1"),
        }
    else:
        probe = run_cmd([
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels",
            "-of", "json", str(src),
        ])
        meta = json.loads(probe.stdout) if probe.returncode == 0 and probe.stdout.strip() else {}
        vs = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), {})
        dur = float(meta.get("format", {}).get("duration", 0.0) or 0.0)
        W, H = int(vs.get("width", 0) or 0), int(vs.get("height", 0) or 0)
        evidence["E01_container"] = {
            "type": "observation", "kind": "video", "source": str(src),
            "width": W, "height": H, "aspect": "9:16" if H > W else "16:9",
            "fps": vs.get("r_frame_rate", ""), "pix_fmt": vs.get("pix_fmt", ""), "duration_sec": round(dur, 2),
        }

        contact = out_dir / "ref_contact_4x4.jpg"
        step = max(0.20, dur / 16.0) if dur > 0 else 1.0
        run_cmd(["ffmpeg", "-y", "-i", str(src), "-vf", f"fps=1/{step:.4f},scale=400:-1,tile=4x4:margin=6:padding=6:color=0x111111", "-frames:v", "1", str(contact)])
        artifacts["contact_sheet"] = str(contact) if contact.exists() else ""

        # E02 Shots + E07 Character Movement + E08 Camera Movement + E09 Editing Style!
        e02, e07, e08, e09, hm_path = _analyze_full_video_dynamics(src, dur, out_dir)
        evidence["E02_shots_and_motion"] = {"type": "observation", **e02}
        evidence["E07_character_movement"] = {"type": "derivation", **e07}
        evidence["E08_camera_movement"] = {"type": "derivation", **e08}
        evidence["E09_editing_style"] = {"type": "derivation", **e09}
        if hm_path:
            artifacts["motion_heatmap"] = hm_path

        shots = e02.get("shots") or []
        if len(shots) >= 4:
            picks = [shots[int(round(i * (len(shots) - 1) / min(7, len(shots) - 1)))]["mid_s"] for i in range(min(8, len(shots)))]
        else:
            picks = [round(max(0.05, dur * f), 2) for f in (0.08, 0.25, 0.45, 0.65, 0.85)]

        stills = []
        for idx, ts in enumerate(picks):
            sp = out_dir / f"ref_still_{idx:02d}.jpg"
            im = _extract_frame_image(src, ts, sp)
            sample_images.append(im)
            if idx < 4 and sp.exists():
                stills.append(str(sp))
        artifacts["stills"] = stills
        hero_im = sample_images[min(1, len(sample_images) - 1)]

        # E06 Audio Forensics + E10 SFX Style!
        e06, e10 = _analyze_audio_and_sfx_style(src, out_dir, transcribe=args.transcribe)
        evidence["E06_audio_forensics"] = {"type": "observation", **e06}
        evidence["E10_sfx_style"] = {"type": "derivation", **e10}

    # Multi-shot aggregated visual forensics (E03, E04, E05, E11, E12, E13!)
    palette = _extract_kmeans_palette_multi(sample_images, n_colors=8)
    lighting = _analyze_lighting_and_color_multi(sample_images)
    e04, e11 = _analyze_lineart_and_animation_style(sample_images)
    e05, e12 = _analyze_captions_and_graphics(sample_images)
    e13 = _analyze_surroundings_and_depth(sample_images)

    evidence["E03_color_and_lighting"] = {"type": "observation", "palette": palette, "lighting": lighting}
    evidence["E04_lineart_and_shading"] = {"type": "derivation", **e04}
    evidence["E05_layout_and_captions"] = {"type": "observation", **e05}
    evidence["E11_animation_style"] = {"type": "derivation", **e11}
    evidence["E12_graphics_and_ui"] = {"type": "derivation", **e12}
    evidence["E13_surroundings_and_depth"] = {"type": "derivation", **e13}

    swatch_p, zoom_p, grid_p = out_dir / "ref_palette_swatch.jpg", out_dir / "ref_zoom_crops.jpg", out_dir / "ref_proportion_grid.jpg"
    _save_palette_swatch(palette, swatch_p, f"MASTER 8-COLOR PALETTE ({src.name}, {len(sample_images)} frame(s))")
    _save_zoom_crops(hero_im, zoom_p)
    _save_proportion_grid(hero_im, grid_p)
    artifacts["palette_swatch"] = str(swatch_p)
    artifacts["zoom_crops_1to1"] = str(zoom_p)
    artifacts["proportion_grid_10x10"] = str(grid_p)

    # 12 Full-Spectrum Hypotheses covering EVERY domain (video-only pillars auto-marked na_image for static images!)
    vid_st = "na_image" if is_img else "open"
    hypotheses = [
        {"id": "H01", "pillar": "Engine, Art Skill & Shading Style", "status": "open", "evidence_ids": [], "spec": ""},
        {"id": "H02", "pillar": "Line-Art Weight & Ink Color", "status": "open", "evidence_ids": [], "spec": ""},
        {"id": "H03", "pillar": "8-Color Palette, Lighting, LUT & Glow", "status": "open", "evidence_ids": [], "spec": ""},
        {"id": "H04", "pillar": "Character Proportions, Face & Rig", "status": "open", "evidence_ids": [], "spec": ""},
        {"id": "H05", "pillar": "Character Movement, Easing & 1s/2s Cadence", "status": vid_st, "evidence_ids": [], "spec": "N/A (static image)" if is_img else ""},
        {"id": "H06", "pillar": "Surroundings, Depth/DOF & Key-Light Direction", "status": "open", "evidence_ids": [], "spec": ""},
        {"id": "H07", "pillar": "Camera Movement & Shot Choreography", "status": vid_st, "evidence_ids": [], "spec": "N/A (static image)" if is_img else ""},
        {"id": "H08", "pillar": "Editing Style, Pacing Arc & Transitions", "status": vid_st, "evidence_ids": [], "spec": "N/A (static image)" if is_img else ""},
        {"id": "H09", "pillar": "Graphics, UI Cards & Captions Style", "status": "open", "evidence_ids": [], "spec": ""},
        {"id": "H10", "pillar": "Voice Tone, BGM Mood/BPM & Silence Drop-Outs", "status": vid_st, "evidence_ids": [], "spec": "N/A (static image)" if is_img else ""},
        {"id": "H11", "pillar": "SFX Acoustic Families & Density Recipe", "status": vid_st, "evidence_ids": [], "spec": "N/A (static image)" if is_img else ""},
        {"id": "H12", "pillar": "0-5s Hook & Story Beat Structure", "status": "open", "evidence_ids": [], "spec": ""},
    ]

    ledger = {"rea_version": "3.5", "source": str(src), "kind": "image" if is_img else "video", "evidence": evidence, "artifacts": artifacts, "hypotheses": hypotheses}
    ledger_path = out_dir / "evidence_ledger.json"
    ledger_path.write_text(json.dumps(ledger, indent=2), encoding="utf-8")
    emitted = _emit_dropin_code(out_dir, ledger)

    compact = {
        "ok": True, "rea_version": "3.5", "ledger": str(ledger_path),
        "E01": evidence["E01_container"],
        "E03_top4_hex": [f"{c['hex']}({c['pct']}%)" for c in palette[:4]],
        "E04_E11_style": {
            "class": e04["render_style_class"], "shading": e11["shading_model"],
            "art_skill_route": e11["recommended_blender_art_skill"], "color_mgmt": e11["blender_color_management"],
            "ink_hex": e04["ink_color_hex"], "stroke_px_exact": e04["est_outline_thickness_px"],
            "blender_lineart_radius": e04["suggested_blender_lineart_radius"], "blender_hull": e04["suggested_blender_hull_thickness"],
        },
        "E12_graphics_particles_captions": {
            "density": e12["graphics_density_class"], "particles": e12["particle_style_hint"],
            "has_particles": e12["has_3d_particles_or_sparkles"], "top_band": e05["top_headline_band_pct"],
            "lower_band": e05["lower_caption_band_pct"], "ass_margin_v": e05["suggested_ass_margin_v"],
        },
        "E13_surroundings_glow_blur": {
            "world": e13["surroundings_complexity_class"], "glow": e13["surroundings_glow_class"],
            "floor_glossy": e13["has_reflective_glossy_floor"], "floor_rough": e13["suggested_floor_roughness"],
            "shallow_dof": e13["use_shallow_dof_bokeh"], "fstop": e13["suggested_blender_fstop"], "key_light": e13["key_light_direction"],
        },
        "E07_char_movement": evidence.get("E07_character_movement", "image_only"),
        "E08_camera_movement": {
            k: evidence["E08_camera_movement"][k]
            for k in ("camera_pan_active_pct", "camera_zoom_active_pct", "handheld_or_shake_events", "dominant_camera_moves")
        } if "E08_camera_movement" in evidence else "image_only",
        "E09_editing_style": evidence.get("E09_editing_style", "image_only"),
        "E10_sfx_style": {
            k: evidence["E10_sfx_style"][k]
            for k in ("sfx_onset_spikes_count", "sfx_density_per_10s", "sfx_family_mix_pct", "recommended_grabityman_sfx_palette")
            if k in evidence["E10_sfx_style"]
        } if "E10_sfx_style" in evidence else "image_only",
        "E06_audio": {
            k: evidence["E06_audio_forensics"][k]
            for k in ("mean_volume_db", "estimated_bpm", "voice_register_hint", "suggested_bgm_mood", "silence_dropouts_count", "sample_wav")
            if k in evidence["E06_audio_forensics"]
        } if "E06_audio_forensics" in evidence else "image_only",
        "generated_code": emitted,
        "inspect_with_read_file": [v for v in (
            artifacts.get("contact_sheet"), artifacts.get("zoom_crops_1to1"),
            artifacts.get("proportion_grid_10x10"), artifacts.get("motion_heatmap"),
            artifacts.get("palette_swatch"), evidence.get("E06_audio_forensics", {}).get("sample_wav"),
        ) if v],
    }
    print(json.dumps(compact, indent=2))


def cmd_emit_code(args):
    rea_dir = Path(args.dir).expanduser().resolve()
    lp = rea_dir / "evidence_ledger.json"
    if not lp.exists():
        print(json.dumps({"ok": False, "error": f"Ledger not found: {lp}"}))
        sys.exit(1)
    print(json.dumps({"ok": True, "generated": _emit_dropin_code(rea_dir, json.loads(lp.read_text(encoding="utf-8")))}, indent=2))


def cmd_crop(args):
    src = Path(args.input).expanduser().resolve()
    out_p = Path(args.out).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_p.parent / "_tmp_frame.jpg"
    im = _extract_frame_image(src, float(args.time), tmp)
    if tmp.exists():
        tmp.unlink()
    W, H = im.size
    x1, y1, x2, y2 = [float(v.strip()) for v in args.box.split(",")]
    box = (int(W * x1), int(H * y1), int(W * x2), int(H * y2))
    cropped = im.crop(box)
    cropped.save(out_p, quality=96)
    new_ev_id = None
    if args.ledger_dir:
        lp = Path(args.ledger_dir).expanduser().resolve() / "evidence_ledger.json"
        if lp.exists():
            data = json.loads(lp.read_text(encoding="utf-8"))
            ev = data.setdefault("evidence", {})
            lbl = re.sub(r"[^a-zA-Z0-9_]+", "_", args.label or "crop_probe").strip("_")
            new_ev_id = f"E{len(ev) + 1:02d}_{lbl}"
            ev[new_ev_id] = {"type": "observation", "crop_file": str(out_p), "time_s": float(args.time), "box_norm": [x1, y1, x2, y2]}
            lp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "evidence_id": new_ev_id, "crop": str(out_p), "size": list(cropped.size), "box_px": list(box)}))


def _edge_overlay_image(ref_im: Image.Image, cand_im: Image.Image, tw: int, th: int) -> Image.Image:
    ra = np.array(ref_im.convert("L").resize((tw, th), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    ca = np.array(cand_im.convert("L").resize((tw, th), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    re_m = np.clip(np.hypot(sobel(ra, axis=1), sobel(ra, axis=0)) * 2.4, 0.0, 1.0)
    ce_m = np.clip(np.hypot(sobel(ca, axis=1), sobel(ca, axis=0)) * 2.4, 0.0, 1.0)
    out = np.zeros((th, tw, 3), dtype=np.uint8)
    out[..., 0] = np.clip(ce_m * 255.0, 0, 255).astype(np.uint8)
    out[..., 1] = np.clip(np.maximum(re_m, ce_m) * 255.0, 0, 255).astype(np.uint8)
    out[..., 2] = np.clip(re_m * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")


def cmd_compare(args):
    """Full-Spectrum Dual-Mode 100-Point Parity Scorer (Visual + Surroundings + Character/Camera/Editing + SFX/Audio!)."""
    ref_p = Path(args.ref).expanduser().resolve()
    cand_p = Path(args.cand).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    mode = args.mode
    ref_is_vid, cand_is_vid = (ref_p.suffix.lower() in VIDEO_EXTS), (cand_p.suffix.lower() in VIDEO_EXTS)

    t_ref, t_cand = out_dir / "_cmp_ref.jpg", out_dir / "_cmp_cand.jpg"
    ref_im = _extract_frame_image(ref_p, float(args.ref_time), t_ref)
    cand_im = _extract_frame_image(cand_p, float(args.cand_time), t_cand)
    for t in (t_ref, t_cand):
        if t.exists():
            t.unlink()

    # For full videos, sample 5 evenly-spaced frames across the video so visual metrics measure
    # the WHOLE video's style instead of 1 lucky/unlucky shot (still keeps ref_im/cand_im for the side-by-side sheet!).
    ref_dur, cand_dur = 0.0, 0.0
    ref_samples, cand_samples = [ref_im], [cand_im]
    if ref_is_vid:
        rp = json.loads(run_cmd(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(ref_p)]).stdout)
        ref_dur = float(rp.get("format", {}).get("duration", 0.0) or 0.0)
        ref_samples = []
        for idx, frac in enumerate((0.14, 0.32, 0.50, 0.68, 0.86)):
            tp = out_dir / f"_cmp_r_{idx}.jpg"
            ref_samples.append(_extract_frame_image(ref_p, max(0.2, ref_dur * frac), tp))
            tp.unlink(missing_ok=True)
    if cand_is_vid:
        cp = json.loads(run_cmd(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(cand_p)]).stdout)
        cand_dur = float(cp.get("format", {}).get("duration", 0.0) or 0.0)
        cand_samples = []
        for idx, frac in enumerate((0.14, 0.32, 0.50, 0.68, 0.86)):
            tp = out_dir / f"_cmp_c_{idx}.jpg"
            cand_samples.append(_extract_frame_image(cand_p, max(0.2, cand_dur * frac), tp))
            tp.unlink(missing_ok=True)

    r_pal, c_pal = _extract_kmeans_palette_multi(ref_samples, 8), _extract_kmeans_palette_multi(cand_samples, 8)
    r_lit, c_lit = _analyze_lighting_and_color_multi(ref_samples), _analyze_lighting_and_color_multi(cand_samples)
    r_lin, r_ani = _analyze_lineart_and_animation_style(ref_samples)
    c_lin, c_ani = _analyze_lineart_and_animation_style(cand_samples)
    r_lay, r_gfx = _analyze_captions_and_graphics(ref_samples)
    c_lay, c_gfx = _analyze_captions_and_graphics(cand_samples)
    r_sur, c_sur = _analyze_surroundings_and_depth(ref_samples), _analyze_surroundings_and_depth(cand_samples)
    ssim_val = _compute_ssim(ref_im, cand_im)

    gaps, critical_fail = [], False

    # 1. Line-Art & Shading Style (0-20)
    dstroke = abs(r_lin["est_outline_thickness_px"] - c_lin["est_outline_thickness_px"])
    style_same = (r_lin["has_bold_ink_outlines"] == c_lin["has_bold_ink_outlines"])
    if not style_same:
        critical_fail = True
        gaps.append(f"CRITICAL OUTLINE MISMATCH: Ref bold_ink={r_lin['has_bold_ink_outlines']} ({r_lin['render_style_class']}) vs Ours bold_ink={c_lin['has_bold_ink_outlines']}!")
    lin_pen = (0.0 if style_same else 9.0) + (dstroke / 4.5) * 5.0 + (abs(r_lin["flat_fill_pct"] - c_lin["flat_fill_pct"]) / 35.0) * 3.0 + (abs(r_lin["smooth_shading_pct"] - c_lin["smooth_shading_pct"]) / 35.0) * 3.0
    lineart_pts = round(max(0.0, min(20.0, 20.0 - lin_pen)), 1)
    if style_same and dstroke > 1.8:
        gaps.append(f"OUTLINE THICKNESS: Ref={r_lin['est_outline_thickness_px']}px (Blender lineart={r_lin['suggested_blender_lineart_radius']}) vs Ours={c_lin['est_outline_thickness_px']}px!")

    # 2. Lighting, Exposure, Contrast & Surroundings/DOF (0-20)
    dluma, dcont, dsat = abs(r_lit["mean_luma"] - c_lit["mean_luma"]), abs(r_lit["contrast_std"] - c_lit["contrast_std"]), abs(r_lit["mean_saturation"] - c_lit["mean_saturation"])
    dbokeh = abs(r_sur["center_to_outer_sharpness_ratio"] - c_sur["center_to_outer_sharpness_ratio"])
    dbg = abs(r_sur["bg_edge_detail_pct"] - c_sur["bg_edge_detail_pct"])
    lit_pen = (dluma / 45.0) * 6.5 + (dcont / 32.0) * 6.0 + (dsat / 0.30) * 4.0 + min(2.0, (dbokeh / 2.0) * 2.0) + min(1.5, (dbg / 16.0) * 1.5)
    lighting_pts = round(max(0.0, min(20.0, 20.0 - lit_pen)), 1)
    if dluma > 18:
        gaps.append(f"EXPOSURE: Ref luma={r_lit['mean_luma']} vs Ours={c_lit['mean_luma']} -> apply rea_blender_look_lock.py + rea_grade.cube!")
    if dcont > 18:
        gaps.append(f"CONTRAST: Ref std={r_lit['contrast_std']} vs Ours={c_lit['contrast_std']}!")
    if r_sur["use_shallow_dof_bokeh"] != c_sur["use_shallow_dof_bokeh"]:
        gaps.append(f"DEPTH/BOKEH: Ref shallow_dof={r_sur['use_shallow_dof_bokeh']} (f/{r_sur['suggested_blender_fstop']}) vs Ours={c_sur['use_shallow_dof_bokeh']}!")

    # 3. Color Palette / Dynamic Range (0-20)
    r_lab, c_lab = _rgb_to_lab(np.array([c["rgb"] for c in r_pal])), _rgb_to_lab(np.array([c["rgb"] for c in c_pal]))
    mean_de = round(0.5 * (
        sum(float(np.min(np.linalg.norm(c_lab - rl, axis=1))) for rl in r_lab) / len(r_lab) +
        sum(float(np.min(np.linalg.norm(r_lab - cl, axis=1))) for cl in c_lab) / len(c_lab)
    ), 2)
    if mode == "exact":
        color_pts = round(max(0.0, min(20.0, 20.0 * (1.0 - max(0.0, mean_de - 6.0) / 36.0))), 1)
        if color_pts < 15.5:
            gaps.append(f"EXACT PALETTE DRIFT (dE={mean_de}): Use REA_PALETTE_LINEAR_RGBA & rea_grade.cube!")
    else:
        dp05, dp95, dp90s = abs(r_lit["p05_black"] - c_lit["p05_black"]), abs(r_lit["p95_white"] - c_lit["p95_white"]), abs(r_lit["p90_saturation"] - c_lit["p90_saturation"])
        color_pts = round(max(0.0, min(20.0, 20.0 - (dp05 / 35.0) * 6.0 - (dp95 / 35.0) * 6.0 - (dp90s / 0.30) * 5.0 - max(0.0, mean_de - 18.0) / 35.0 * 3.0)), 1)

    # 4. Framing, Graphics & Aspect (0-10)
    aspect_ok = (r_lay["aspect_ratio"] == c_lay["aspect_ratio"])
    if not aspect_ok:
        critical_fail = True
        gaps.append(f"CRITICAL ASPECT MISMATCH: Ref={r_lay['aspect_ratio']} vs Ours={c_lay['aspect_ratio']}!")
    dgfx = abs(r_gfx["rect_ui_card_edge_pct"] - c_gfx["rect_ui_card_edge_pct"])
    comp_pts = round(((5.0 if aspect_ok else 0.0) + ssim_val * 5.0) if mode == "exact" else max(0.0, (10.0 if aspect_ok else 0.0) - (dgfx / 12.0) * 3.5), 1)

    # 5 & 6. Full Video Dynamics (Character + Camera + Editing = 0-18) & SFX/Audio Style (0-12)
    dyn_pts, audio_pts = None, None
    if ref_is_vid and cand_is_vid:
        r_e02, r_e07, r_e08, r_e09, _ = _analyze_full_video_dynamics(ref_p, ref_dur, out_dir)
        c_e02, c_e07, c_e08, c_e09, _ = _analyze_full_video_dynamics(cand_p, cand_dur, out_dir)
        dcut = abs(r_e02["avg_shot_sec"] - c_e02["avg_shot_sec"])
        dpan = abs(r_e08["camera_pan_active_pct"] - c_e08["camera_pan_active_pct"])
        dchar = abs(r_e07["character_motion_energy_cam_compensated"] - c_e07["character_motion_energy_cam_compensated"])
        cad_pen = 0.0 if (r_e07["step_hold_frames"] == c_e07["step_hold_frames"]) else 3.0
        dyn_pts = round(max(0.0, min(18.0, 18.0 - (dcut / 1.8) * 6.0 - (dpan / 40.0) * 4.5 - (dchar / 10.0) * 4.5 - cad_pen)), 1)
        if dcut > 0.7:
            gaps.append(f"EDITING CUT PACE: Ref avg={r_e02['avg_shot_sec']}s vs Ours={c_e02['avg_shot_sec']}s!")
        if r_e07["step_hold_frames"] != c_e07["step_hold_frames"]:
            gaps.append(f"ANIMATION CADENCE: Ref is {r_e07['animation_cadence']} vs Ours {c_e07['animation_cadence']}!")
        if dpan > 25:
            gaps.append(f"CAMERA MOVEMENT: Ref pan_active={r_e08['camera_pan_active_pct']}% vs Ours={c_e08['camera_pan_active_pct']}%!")

        r_e06, r_e10 = _analyze_audio_and_sfx_style(ref_p, out_dir)
        c_e06, c_e10 = _analyze_audio_and_sfx_style(cand_p, out_dir)
        if r_e06.get("present") and c_e06.get("present"):
            ddb = abs((r_e06.get("mean_volume_db") or -18.0) - (c_e06.get("mean_volume_db") or -18.0))
            dbpm = abs((r_e06.get("estimated_bpm") or 120.0) - (c_e06.get("estimated_bpm") or 120.0))
            dsfx = abs((r_e10.get("sfx_density_per_10s") or 5.0) - (c_e10.get("sfx_density_per_10s") or 5.0))
            audio_pts = round(max(0.0, min(12.0, 12.0 - (ddb / 6.0) * 4.0 - (dbpm / 45.0) * 4.0 - (dsfx / 6.0) * 4.0)), 1)
            if dsfx > 3.5:
                gaps.append(f"SFX DENSITY: Ref={r_e10['sfx_density_per_10s']} hits/10s vs Ours={c_e10['sfx_density_per_10s']} hits/10s!")
        else:
            audio_pts = 6.0
        total_score = round(lineart_pts + lighting_pts + color_pts + comp_pts + dyn_pts + audio_pts, 1)
    else:
        total_score = round(((lineart_pts + lighting_pts + color_pts + comp_pts) / 70.0) * 100.0, 1)

    passed = (total_score >= 85.0) and (not critical_fail)
    verdict = "PASS - CARBON COPY!" if passed else "REFINE GAPS -> RE-TEST!"

    # 3-Panel Visual Proof Sheet (Ref | Ours | Cyan-vs-Yellow Outline Diff + Stats!)
    th = 720
    rw = max(240, int(round(th * (ref_im.width / max(1, ref_im.height)))))
    cw = max(240, int(round(th * (cand_im.width / max(1, cand_im.height)))))
    ew = min(rw, cw)
    edge_im = _edge_overlay_image(ref_im, cand_im, ew, th)
    sheet = Image.new("RGB", (rw + cw + ew + 48, th + 155), (15, 17, 23))
    dr = ImageDraw.Draw(sheet)
    sheet.paste(ref_im.resize((rw, th), Image.Resampling.LANCZOS), (12, 42))
    sheet.paste(cand_im.resize((cw, th), Image.Resampling.LANCZOS), (rw + 24, 42))
    sheet.paste(edge_im, (rw + cw + 36, 42))
    ref_lbl = (ref_p.name[:30] + "...") if len(ref_p.name) > 33 else ref_p.name
    dr.text((14, 12), f"REFERENCE ({ref_lbl})", fill=(255, 236, 64))
    dr.text((rw + 26, 12), f"OUR RENDER | MODE={mode.upper()} | {total_score}/100 ({verdict})", fill=(80, 255, 140) if passed else (255, 120, 90))
    dr.text((rw + cw + 38, 12), f"EDGE DIFF (Cyan=Ref, Yellow=Ours) | SSIM={ssim_val}", fill=(120, 235, 255))
    for ox, w_bar, pal, lbl in ((12, rw, r_pal, "REF PALETTE:"), (rw + 24, cw, c_pal, "OUR PALETTE:")):
        dr.text((ox, th + 50), lbl, fill=(210, 220, 235))
        bw = max(20, w_bar // max(1, len(pal)))
        for idx, col in enumerate(pal):
            dr.rectangle([ox + idx * bw, th + 70, ox + (idx + 1) * bw - 3, th + 126], fill=tuple(col["rgb"]), outline=(255, 255, 255))
    dr.text((rw + cw + 38, th + 52), f"LineArt/Shade: {lineart_pts}/20 | Stroke: {r_lin['est_outline_thickness_px']}px vs {c_lin['est_outline_thickness_px']}px", fill=(235, 240, 255))
    dr.text((rw + cw + 38, th + 74), f"Light/DOF/BG : {lighting_pts}/20 | Skill: {r_ani['recommended_blender_art_skill']}", fill=(235, 240, 255))
    dr.text((rw + cw + 38, th + 96), f"Color/Range  : {color_pts}/20 (dE={mean_de}) | Comp: {comp_pts}/10", fill=(235, 240, 255))
    dyn_line = f"Dynamics: {dyn_pts}/18 | SFX/Audio: {audio_pts}/12" if dyn_pts is not None else "Image Mode (Visual 70 -> 100 Scaled)"
    dr.text((rw + cw + 38, th + 118), dyn_line, fill=(255, 230, 90))
    diff_jpg = out_dir / "parity_side_by_side.jpg"
    sheet.save(diff_jpg, quality=95)

    report = {
        "ok": passed, "mode": mode, "parity_score_100": total_score, "critical_fail": critical_fail,
        "verdict": verdict, "ssim": ssim_val, "delta_e_color": mean_de,
        "stroke_px": {"ref": r_lin["est_outline_thickness_px"], "ours": c_lin["est_outline_thickness_px"]},
        "art_skill_match": {"ref": r_ani["recommended_blender_art_skill"], "ours": c_ani["recommended_blender_art_skill"]},
        "breakdown": {"lineart_shading_20": lineart_pts, "lighting_dof_bg_20": lighting_pts, "color_range_20": color_pts, "composition_gfx_10": comp_pts, "motion_cam_edit_18": dyn_pts, "sfx_audio_12": audio_pts},
        "gaps": gaps, "side_by_side_sheet": str(diff_jpg),
    }
    (out_dir / "parity_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


def cmd_ledger(args):
    lp = Path(args.dir).expanduser().resolve() / "evidence_ledger.json"
    if not lp.exists():
        print(json.dumps({"ok": False, "error": f"Ledger not found: {lp}. Run `dissect` first."}))
        sys.exit(1)
    data = json.loads(lp.read_text(encoding="utf-8"))
    ev = data.get("evidence", {})
    if args.action == "status":
        summary = [f"{h['id']} [{h['status']:9s}] {h['pillar']} (ev={','.join(h['evidence_ids']) or 'NONE'})" for h in data.get("hypotheses", [])]
        open_cnt = sum(1 for h in data.get("hypotheses", []) if h["status"] == "open")
        print(json.dumps({"ok": True, "open_hypotheses": open_cnt, "evidence_ids": list(ev.keys()), "hypotheses": summary}, indent=2))
        return
    if args.action == "auto-lock-measured":
        mapping = {
            "H01": (["E04_lineart_and_shading", "E11_animation_style"], f"{ev['E04_lineart_and_shading']['recommended_engine']} | skill={ev['E11_animation_style']['recommended_blender_art_skill']} | mgmt={ev['E11_animation_style']['blender_color_management']}"),
            "H02": (["E04_lineart_and_shading"], f"ink={ev['E04_lineart_and_shading']['ink_color_hex']}, stroke={ev['E04_lineart_and_shading']['est_outline_thickness_px']}px, radius={ev['E04_lineart_and_shading']['suggested_blender_lineart_radius']}"),
            "H03": (["E03_color_and_lighting"], f"top4={[c['hex'] for c in ev['E03_color_and_lighting']['palette'][:4]]}, luma={ev['E03_color_and_lighting']['lighting']['mean_luma']}, split={ev['E03_color_and_lighting']['lighting']['split_tone_hint']}"),
            "H06": (["E13_surroundings_and_depth"], f"world={ev['E13_surroundings_and_depth']['surroundings_complexity_class']}, dof={ev['E13_surroundings_and_depth']['use_shallow_dof_bokeh']}(f/{ev['E13_surroundings_and_depth']['suggested_blender_fstop']}), key={ev['E13_surroundings_and_depth']['key_light_direction']}"),
            "H09": (["E05_layout_and_captions", "E12_graphics_and_ui"], f"gfx={ev['E12_graphics_and_ui']['graphics_density_class']}, lower={ev['E05_layout_and_captions']['lower_caption_band_pct']}, marginV={ev['E05_layout_and_captions']['suggested_ass_margin_v']}"),
        }
        if "E07_character_movement" in ev:
            m = ev["E07_character_movement"]
            mapping["H05"] = (["E07_character_movement"], f"cadence={m['animation_cadence']}, move_f={m['estimated_pose_move_frames']}, easing={m['easing_curve_style']}")
        if "E08_camera_movement" in ev:
            c = ev["E08_camera_movement"]
            mapping["H07"] = (["E08_camera_movement"], f"pan={c['camera_pan_active_pct']}%, zoom={c['camera_zoom_active_pct']}%, moves={c['dominant_camera_moves']}")
        if "E09_editing_style" in ev:
            e = ev["E09_editing_style"]
            mapping["H08"] = (["E02_shots_and_motion", "E09_editing_style"], f"arc={e['editing_pacing_arc']}, cpm={e['cuts_per_minute']}, trans={e['detected_transition_types']}")
        if "E06_audio_forensics" in ev:
            if ev["E06_audio_forensics"].get("present"):
                a = ev["E06_audio_forensics"]
                mapping["H10"] = (["E06_audio_forensics"], f"mean={a['mean_volume_db']}dB, bpm={a['estimated_bpm']}, mood={a['suggested_bgm_mood']}, dropouts={a['silence_dropouts_count']}")
            else:
                mapping["H10"] = (["E06_audio_forensics"], "N/A (silent video - no audio stream)")
        if "E10_sfx_style" in ev:
            if ev["E10_sfx_style"].get("present"):
                s = ev["E10_sfx_style"]
                mapping["H11"] = (["E10_sfx_style"], f"density={s['sfx_density_per_10s']}/10s, mix={s['sfx_family_mix_pct']}")
            else:
                mapping["H11"] = (["E10_sfx_style"], "N/A (silent video - no audio stream)")
        locked = []
        for h in data.get("hypotheses", []):
            if h["id"] in mapping:
                h["status"], h["evidence_ids"], h["spec"] = "supported", mapping[h["id"]][0], mapping[h["id"]][1]
                locked.append(h["id"])
        lp.write_text(json.dumps(data, indent=2), encoding="utf-8")
        print(json.dumps({"ok": True, "auto_locked": locked, "remaining_visual_to_lock": [h["id"] for h in data.get("hypotheses", []) if h["status"] == "open"]}, indent=2))
        return
    if args.action == "decide":
        ev_ids = [e.strip() for e in (args.evidence or "").split(",") if e.strip()]
        known = set(ev.keys())
        resolved = []
        for eid in ev_ids:
            matches = [k for k in known if k == eid or k.startswith(eid + "_")]
            if not matches:
                print(json.dumps({"ok": False, "error": f"REA RULE VIOLATION: Evidence ID '{eid}' not found in ledger ({sorted(known)})!"}))
                sys.exit(1)
            resolved.append(matches[0])
        if not resolved:
            print(json.dumps({"ok": False, "error": "REA RULE VIOLATION: Cannot decide hypothesis without citing >= 1 Evidence ID!"}))
            sys.exit(1)
        for h in data.get("hypotheses", []):
            if h["id"].upper() == (args.id or "").upper():
                h["status"] = args.status or "supported"
                h["evidence_ids"] = sorted(set(h.get("evidence_ids", []) + resolved))
                if args.note:
                    h["spec"] = args.note
                lp.write_text(json.dumps(data, indent=2), encoding="utf-8")
                print(json.dumps({"ok": True, "updated": h}, indent=2))
                return
        print(json.dumps({"ok": False, "error": f"Hypothesis ID '{args.id}' not found."}))
        sys.exit(1)


def cmd_verify_gate(args):
    lp = Path(args.dir).expanduser().resolve() / "evidence_ledger.json"
    pp = Path(args.parity_dir).expanduser().resolve() / "parity_report.json"
    errs = []
    if not lp.exists():
        errs.append("Missing evidence_ledger.json (run dissect first!)")
    if not pp.exists():
        errs.append("Missing parity_report.json (run compare first!)")
    if errs:
        print(json.dumps({"ok": False, "errors": errs}, indent=2))
        sys.exit(1)
    led, par = json.loads(lp.read_text(encoding="utf-8")), json.loads(pp.read_text(encoding="utf-8"))
    open_hs = [h["id"] for h in led.get("hypotheses", []) if h["status"] == "open"]
    if open_hs:
        errs.append(f"Open unverified hypotheses remaining: {open_hs}")
    score = float(par.get("parity_score_100", 0.0))
    if par.get("critical_fail"):
        errs.append("Critical style/aspect mismatch detected in parity_report.json!")
    if score < float(args.min_score):
        errs.append(f"Parity score {score}/100 below threshold {args.min_score}/100 - fix gaps: {par.get('gaps', [])}")
    ok = (len(errs) == 0)
    print(json.dumps({"ok": ok, "parity_score_100": score, "open_hypotheses": open_hs, "errors": errs}, indent=2))
    sys.exit(0 if ok else 1)


def _slugify(name: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "_", (name or "").strip().lower()).strip("_")
    return s or "locked_style"


def _vault_root(args) -> Path:
    return Path(args.vault_dir).expanduser().resolve() if getattr(args, "vault_dir", "") else DEFAULT_STYLE_VAULT


def _load_active_vault(vroot: Path) -> Optional[dict]:
    ap = vroot / "active_style.json"
    if not ap.exists():
        return None
    try:
        return json.loads(ap.read_text(encoding="utf-8"))
    except Exception:
        return None


def cmd_style_vault(args):
    """
    Permanent Hard-Locked Style Memory Vault + Original-Anchor Anti-Drift Gate + Guarded Self-Improvement!
    Actions: status | list | save | switch | check-anchor | log-evolution
    """
    vroot = _vault_root(args)
    profiles_dir = vroot / "profiles"
    active_path = vroot / "active_style.json"
    act = args.action

    if act == "status":
        active = _load_active_vault(vroot)
        if not active:
            print(json.dumps({"ok": True, "has_locked_style": False, "vault_dir": str(vroot), "note": "No locked style saved yet. Dissect a reference and save when the user confirms!"}, indent=2))
            return
        pdir = Path(active["profile_dir"])
        man_p, evo_p = pdir / "anchor_manifest.json", pdir / "evolution_log.json"
        man = json.loads(man_p.read_text(encoding="utf-8")) if man_p.exists() else {}
        evo = json.loads(evo_p.read_text(encoding="utf-8")) if evo_p.exists() else {}
        gen_dir = pdir / "baseline" / "generated"
        gen_files = {f.name: str(f) for f in sorted(gen_dir.glob("*")) if f.is_file()} if gen_dir.exists() else {}
        print(json.dumps({
            "ok": True, "has_locked_style": True, "locked": bool(active.get("locked", True)),
            "active_style": active["active_style"], "saved_at": active.get("saved_at"),
            "brand_lane_note": active.get("brand_lane_note"),
            "profile_dir": str(pdir), "baseline_anchor_media": man.get("baseline_anchor_media", ""),
            "locked_dna": man.get("locked_dna", {}),
            "immutable_guardrails": man.get("immutable_guardrails", []),
            "allowed_self_improvements": man.get("allowed_self_improvements", []),
            "episodes_produced": len(evo.get("episodes", [])),
            "proven_micro_upgrades": evo.get("active_micro_upgrades", []),
            "generated_files": gen_files,
        }, indent=2))
        return

    if act == "list":
        active = _load_active_vault(vroot)
        act_name = active["active_style"] if active else ""
        items = []
        if profiles_dir.exists():
            for d in sorted(profiles_dir.iterdir()):
                if not d.is_dir():
                    continue
                mp, ep = d / "anchor_manifest.json", d / "evolution_log.json"
                m = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {}
                e = json.loads(ep.read_text(encoding="utf-8")) if ep.exists() else {}
                scores = [x.get("parity_score_100", 0) for x in e.get("episodes", []) if x.get("accepted")]
                items.append({
                    "name": d.name, "is_active_locked": (d.name == act_name),
                    "art_skill": m.get("locked_dna", {}).get("art_skill_route", ""),
                    "style_class": m.get("locked_dna", {}).get("render_style_class", ""),
                    "episodes_made": len(scores), "best_score": max(scores) if scores else None,
                    "saved_at": m.get("saved_at", ""),
                })
        print(json.dumps({"ok": True, "vault_dir": str(vroot), "active_style": act_name, "saved_styles": items}, indent=2))
        return

    if act == "save":
        existing = _load_active_vault(vroot)
        if existing and existing.get("locked", True) and (not args.replace_confirmed):
            print(json.dumps({
                "ok": False, "locked_protection": True, "active_style": existing["active_style"],
                "error": f"HARD STYLE LOCK ACTIVE ('{existing['active_style']}')! Cannot change or replace locked style unless the user uploads a new reference AND explicitly confirms saving it (--replace-confirmed).",
            }, indent=2))
            sys.exit(1)

        src_dir = Path(args.from_dir).expanduser().resolve() if args.from_dir else None
        lp = (src_dir / "evidence_ledger.json") if src_dir else None
        if not lp or not lp.exists():
            print(json.dumps({"ok": False, "error": f"Missing evidence_ledger.json in --from-dir ({src_dir}). Run `dissect` first!"}))
            sys.exit(1)

        led = json.loads(lp.read_text(encoding="utf-8"))
        ev = led.get("evidence", {})
        slug = _slugify(args.name or Path(led.get("source", "style")).stem)
        pdir = profiles_dir / slug
        bdir = pdir / "baseline"
        if bdir.exists():
            shutil.rmtree(bdir)
        bdir.mkdir(parents=True, exist_ok=True)

        # Copy all proof sheets, ledger, and all 7 generated files permanently into baseline/
        for item in src_dir.iterdir():
            dst = bdir / item.name
            if item.is_dir() and item.name == "generated":
                shutil.copytree(item, dst, dirs_exist_ok=True)
            elif item.is_file() and (item.suffix.lower() in {".json", ".jpg", ".png", ".wav", ".txt", ".cube", ".ass", ".py"}):
                shutil.copy2(item, dst)

        # Self-contained immutable reference media anchor (copied if <= 80 MB so anti-drift check works FOREVER!)
        orig_src = Path(led.get("source", ""))
        anchor_media = ""
        if orig_src.exists() and orig_src.is_file() and orig_src.stat().st_size <= 80 * 1024 * 1024:
            am = bdir / f"ref_anchor_media{orig_src.suffix.lower()}"
            shutil.copy2(orig_src, am)
            anchor_media = str(am)
        elif (bdir / "ref_still_00.jpg").exists():
            anchor_media = str(bdir / "ref_still_00.jpg")
        else:
            anchor_media = str(orig_src)

        e01 = ev.get("E01_container", {})
        e03 = ev.get("E03_color_and_lighting", {})
        e04 = ev.get("E04_lineart_and_shading", {})
        e07 = ev.get("E07_character_movement", {})
        e08 = ev.get("E08_camera_movement", {})
        e09 = ev.get("E09_editing_style", {})
        e10 = ev.get("E10_sfx_style", {})
        e11 = ev.get("E11_animation_style", {})
        e12 = ev.get("E12_graphics_and_ui", {})
        e13 = ev.get("E13_surroundings_and_depth", {})

        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        manifest = {
            "rea_version": "3.5", "style_name": slug, "saved_at": now_iso,
            "original_source": str(orig_src), "baseline_anchor_media": anchor_media,
            "locked_dna": {
                "aspect": e01.get("aspect"), "render_style_class": e04.get("render_style_class"),
                "art_skill_route": e11.get("recommended_blender_art_skill"),
                "shading_model": e11.get("shading_model"), "color_mgmt": e11.get("blender_color_management"),
                "has_bold_ink_outlines": e04.get("has_bold_ink_outlines"),
                "stroke_px_exact": e04.get("est_outline_thickness_px"),
                "ink_color_hex": e04.get("ink_color_hex"),
                "top4_palette_hex": [c["hex"] for c in e03.get("palette", [])[:4]],
                "surroundings_glow": e13.get("surroundings_glow_class"),
                "floor_reflective": e13.get("has_reflective_glossy_floor"),
                "shallow_dof": e13.get("use_shallow_dof_bokeh"), "fstop": e13.get("suggested_blender_fstop"),
                "key_light_direction": e13.get("key_light_direction"),
                "particles": e12.get("particle_style_hint"),
                "anim_cadence": e07.get("animation_cadence", "n/a"),
                "editing_pacing_arc": e09.get("editing_pacing_arc", "n/a"),
                "sfx_palette": e10.get("recommended_grabityman_sfx_palette", []),
            },
            "immutable_guardrails": [
                "NEVER change core render style class, shading model, or Blender art skill route.",
                "NEVER add or drop ink outlines if locked; keep stroke width within +/- 2.0px of baseline.",
                "NEVER drift color mood, exposure, surroundings glow/blur, or character silhouette outside baseline.",
                "ALWAYS verify every new episode against the ORIGINAL FROZEN BASELINE ANCHOR (score >= 85/100), NEVER against Episode N-1!",
            ],
            "allowed_self_improvements": [
                "Sharper custom wall screens, cleaner story props, and fresher lived-in room layouts.",
                "Smoother character acting, eye blinks, expressive eyebrows, and zero-clipping hands.",
                "Crisper 3D particle polish, tighter SFX-to-word timing, and cleaner framing within locked style.",
            ],
        }
        (pdir / "anchor_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        evo_p = pdir / "evolution_log.json"
        if not evo_p.exists():
            evo_p.write_text(json.dumps({"style_name": slug, "episodes": [], "active_micro_upgrades": []}, indent=2), encoding="utf-8")

        vroot.mkdir(parents=True, exist_ok=True)
        active_obj = {
            "active_style": slug, "locked": True, "saved_at": now_iso,
            "profile_dir": str(pdir), "previous_archived_style": existing["active_style"] if existing else None,
            "brand_lane_note": args.brand_note or "Active locked REA style. Explicit mode requests (V1/V2/V3/V5 or local custom modes) stay separate unless the user explicitly asks to apply this locked style.",
        }
        active_path.write_text(json.dumps(active_obj, indent=2), encoding="utf-8")
        print(json.dumps({"ok": True, "locked": True, "active_style": slug, "profile_dir": str(pdir), "baseline_anchor_media": anchor_media, "archived_previous": active_obj["previous_archived_style"]}, indent=2))
        return

    if act == "switch":
        existing = _load_active_vault(vroot)
        if existing and existing.get("locked", True) and (not args.replace_confirmed):
            print(json.dumps({"ok": False, "locked_protection": True, "error": "HARD STYLE LOCK ACTIVE! Pass --replace-confirmed only after user explicitly confirms switching styles."}, indent=2))
            sys.exit(1)
        slug = _slugify(args.name)
        pdir = profiles_dir / slug
        if not (pdir / "anchor_manifest.json").exists():
            print(json.dumps({"ok": False, "error": f"Saved style '{slug}' not found in {profiles_dir}."}))
            sys.exit(1)
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        active_obj = {
            "active_style": slug, "locked": True, "saved_at": now_iso, "profile_dir": str(pdir),
            "previous_archived_style": existing["active_style"] if existing else None,
            "brand_lane_note": existing.get("brand_lane_note", "") if existing else "",
        }
        active_path.write_text(json.dumps(active_obj, indent=2), encoding="utf-8")
        print(json.dumps({"ok": True, "switched_to": slug, "locked": True, "profile_dir": str(pdir)}, indent=2))
        return

    if act == "check-anchor":
        active = _load_active_vault(vroot)
        if not active:
            print(json.dumps({"ok": False, "error": "No locked style found in Style Vault!"}))
            sys.exit(1)
        pdir = Path(active["profile_dir"])
        man = json.loads((pdir / "anchor_manifest.json").read_text(encoding="utf-8"))
        anchor_src = Path(man["baseline_anchor_media"])
        if not anchor_src.exists():
            fallback = pdir / "baseline" / "ref_still_00.jpg"
            anchor_src = fallback if fallback.exists() else anchor_src
        if not anchor_src.exists():
            print(json.dumps({"ok": False, "error": f"Frozen anchor media missing: {anchor_src}"}))
            sys.exit(1)
        out_dir = Path(args.out_dir).expanduser().resolve()
        cmp_ns = argparse.Namespace(ref=str(anchor_src), cand=args.cand, out_dir=str(out_dir), mode=args.mode, ref_time=2.0, cand_time=2.0)
        cmd_compare(cmp_ns)
        rep_p = out_dir / "parity_report.json"
        rep = json.loads(rep_p.read_text(encoding="utf-8"))
        rep["verified_against_original_anchor"] = active["active_style"]
        rep["anchor_media"] = str(anchor_src)
        rep_p.write_text(json.dumps(rep, indent=2), encoding="utf-8")
        ok = (not rep.get("critical_fail")) and (float(rep.get("parity_score_100", 0.0)) >= float(args.min_score))
        sys.exit(0 if ok else 1)

    if act == "log-evolution":
        active = _load_active_vault(vroot)
        if not active:
            print(json.dumps({"ok": False, "error": "No locked style found in Style Vault!"}))
            sys.exit(1)
        pdir = Path(active["profile_dir"])
        evo_p = pdir / "evolution_log.json"
        evo = json.loads(evo_p.read_text(encoding="utf-8")) if evo_p.exists() else {"style_name": active["active_style"], "episodes": [], "active_micro_upgrades": []}
        pp = Path(args.parity_dir).expanduser().resolve() / "parity_report.json"
        if not pp.exists():
            print(json.dumps({"ok": False, "error": f"Missing parity_report.json in {args.parity_dir}. Run `style-vault --action check-anchor` first!"}))
            sys.exit(1)
        par = json.loads(pp.read_text(encoding="utf-8"))
        score = float(par.get("parity_score_100", 0.0))
        anchor_ok = (par.get("verified_against_original_anchor") == active["active_style"])
        accepted = anchor_ok and (not par.get("critical_fail")) and (score >= float(args.min_score))
        rec = {
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "episode": args.episode or f"ep_{len(evo['episodes']) + 1:02d}",
            "parity_score_100": score, "accepted": accepted,
            "verified_against_original_anchor": anchor_ok,
            "win_note": (args.win or "").strip(),
        }
        evo["episodes"].append(rec)
        if accepted and rec["win_note"]:
            wins = [w for w in evo.get("active_micro_upgrades", []) if w != rec["win_note"]]
            wins.append(rec["win_note"])
            evo["active_micro_upgrades"] = wins[-12:]
        evo_p.write_text(json.dumps(evo, indent=2), encoding="utf-8")
        if not accepted:
            print(json.dumps({"ok": False, "rejected_drift": True, "reason": "Must pass check-anchor (>= 85/100, zero critical_fail) against ORIGINAL locked reference before saving any self-improvement!", "record": rec}, indent=2))
            sys.exit(1)
        print(json.dumps({"ok": True, "accepted_evolution": True, "active_micro_upgrades_count": len(evo["active_micro_upgrades"]), "record": rec}, indent=2))
        return

    if act == "export":
        active = _load_active_vault(vroot)
        slug = _slugify(args.name) if args.name else (active["active_style"] if active else "")
        if not slug:
            print(json.dumps({"ok": False, "error": "No style name given and no active locked style found!"}))
            sys.exit(1)
        pdir = profiles_dir / slug
        if not (pdir / "anchor_manifest.json").exists():
            print(json.dumps({"ok": False, "error": f"Saved style '{slug}' not found in {profiles_dir}."}))
            sys.exit(1)
        out_zip = Path(args.zip).expanduser().resolve() if args.zip else (Path.cwd() / f"{slug}_rea_style.zip")
        out_zip.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fp in sorted(pdir.rglob("*")):
                if fp.is_file():
                    zf.write(fp, arcname=f"{slug}/{fp.relative_to(pdir).as_posix()}")
        print(json.dumps({"ok": True, "exported_style": slug, "zip_path": str(out_zip), "size_kb": round(out_zip.stat().st_size / 1024.0, 1)}, indent=2))
        return

    if act == "import":
        zp = Path(args.zip).expanduser().resolve() if args.zip else None
        if not zp or not zp.exists():
            print(json.dumps({"ok": False, "error": f"Style zip not found: {zp}"}))
            sys.exit(1)
        with zipfile.ZipFile(zp, "r") as zf:
            names = [n for n in zf.namelist() if n and not n.endswith("/")]
            if not names:
                print(json.dumps({"ok": False, "error": "Empty style zip."}))
                sys.exit(1)
            root_slug = _slugify(args.name) if args.name else _slugify(names[0].split("/")[0])
            pdir = profiles_dir / root_slug
            pdir.mkdir(parents=True, exist_ok=True)
            for member in names:
                parts = member.split("/", 1)
                rel = parts[1] if len(parts) > 1 else parts[0]
                if ".." in Path(rel).parts:
                    continue
                target = (pdir / rel).resolve()
                if not str(target).startswith(str(pdir.resolve())):
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(member) as src_f, open(target, "wb") as dst_f:
                    shutil.copyfileobj(src_f, dst_f)
        if not (pdir / "anchor_manifest.json").exists():
            print(json.dumps({"ok": False, "error": "Invalid style zip: missing anchor_manifest.json."}))
            sys.exit(1)
        existing = _load_active_vault(vroot)
        activated = False
        if (not existing) or args.replace_confirmed:
            now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            active_obj = {
                "active_style": root_slug, "locked": True, "saved_at": now_iso, "profile_dir": str(pdir),
                "previous_archived_style": existing["active_style"] if existing else None,
                "brand_lane_note": "Imported REA style.",
            }
            vroot.mkdir(parents=True, exist_ok=True)
            active_path.write_text(json.dumps(active_obj, indent=2), encoding="utf-8")
            activated = True
        print(json.dumps({"ok": True, "imported_style": root_slug, "profile_dir": str(pdir), "activated_as_locked": activated}, indent=2))
        return


def main():
    p = argparse.ArgumentParser(description="GrabityMan Video & Image REA v3.5 - 1000% Full-Spectrum Reverse-Engineering & Locked Style Vault")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_d = sub.add_parser("dissect")
    p_d.add_argument("--input", required=True)
    p_d.add_argument("--out-dir", required=True)
    p_d.add_argument("--transcribe", action="store_true")

    p_e = sub.add_parser("emit-code")
    p_e.add_argument("--dir", required=True)

    p_c = sub.add_parser("crop")
    p_c.add_argument("--input", required=True)
    p_c.add_argument("--time", type=float, default=1.0)
    p_c.add_argument("--box", required=True)
    p_c.add_argument("--out", required=True)
    p_c.add_argument("--ledger-dir", default="")
    p_c.add_argument("--label", default="crop_probe")

    p_cmp = sub.add_parser("compare")
    p_cmp.add_argument("--ref", required=True)
    p_cmp.add_argument("--cand", required=True)
    p_cmp.add_argument("--out-dir", required=True)
    p_cmp.add_argument("--mode", choices=["style", "exact"], default="style")
    p_cmp.add_argument("--ref-time", type=float, default=2.0)
    p_cmp.add_argument("--cand-time", type=float, default=2.0)

    p_l = sub.add_parser("ledger")
    p_l.add_argument("--dir", required=True)
    p_l.add_argument("--action", choices=["status", "decide", "auto-lock-measured"], required=True)
    p_l.add_argument("--id", default="")
    p_l.add_argument("--status", choices=["supported", "refuted"], default="supported")
    p_l.add_argument("--evidence", default="")
    p_l.add_argument("--note", default="")

    p_g = sub.add_parser("verify-gate")
    p_g.add_argument("--dir", required=True)
    p_g.add_argument("--parity-dir", required=True)
    p_g.add_argument("--min-score", type=float, default=85.0)

    p_v = sub.add_parser("style-vault")
    p_v.add_argument("--action", choices=["status", "list", "save", "switch", "check-anchor", "log-evolution", "export", "import"], required=True)
    p_v.add_argument("--vault-dir", default="")
    p_v.add_argument("--from-dir", default="")
    p_v.add_argument("--name", default="")
    p_v.add_argument("--zip", default="")
    p_v.add_argument("--replace-confirmed", action="store_true")
    p_v.add_argument("--brand-note", default="")
    p_v.add_argument("--cand", default="")
    p_v.add_argument("--out-dir", default="")
    p_v.add_argument("--mode", choices=["style", "exact"], default="style")
    p_v.add_argument("--parity-dir", default="")
    p_v.add_argument("--episode", default="")
    p_v.add_argument("--win", default="")
    p_v.add_argument("--min-score", type=float, default=85.0)

    args = p.parse_args()
    {
        "dissect": cmd_dissect, "emit-code": cmd_emit_code, "crop": cmd_crop,
        "compare": cmd_compare, "ledger": cmd_ledger, "verify-gate": cmd_verify_gate,
        "style-vault": cmd_style_vault,
    }[args.cmd](args)


if __name__ == "__main__":
    main()

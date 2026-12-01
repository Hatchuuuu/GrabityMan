/**
 * GrabityMan Cinematic Post-Production, Transitions & Motion Graphics Engine (flat_toon_v2)
 * Zero-dependency deterministic Canvas2D + CSS overlay engine for HyperFrames (9:16 & 16:9).
 *
 * Includes:
 * - Spring-overshoot easing (smooth entrances, bounce, clean exits)
 * - 7 Varied Transitions: whipPan, zoomBlur, lightSweep, graphicWipe, glitchPop, impactFlash, irisReveal
 * - Motion Graphics: animated lower-thirds, popping callout pills + curved arrows,
 *   vintage animated location map pins, emphasis rings, comic impact bursts, infographic badges
 * - Atmospheric VFX: warm golden-hour lens flare, floating sunlit dust/bokeh particles,
 *   light leaks, speed lines, controlled motion blur, screen shake, subtle chromatic aberration
 */

export const clamp01 = (v) => Math.max(0, Math.min(1, v));
export const lerp = (a, b, t) => a + (b - a) * clamp01(t);

export function easeOutBack(t, s = 1.70158) {
  const x = clamp01(t);
  const c3 = s + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2);
}

export function easeOutExpo(t) {
  const x = clamp01(t);
  return x >= 1 ? 1 : 1 - Math.pow(2, -10 * x);
}

export function easeInOutCubic(t) {
  const x = clamp01(t);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
}

/** Envelope with smooth spring-overshoot entrance and snappy fade-out exit */
export function springEnvelope(t, start, end, inDur = 0.28, outDur = 0.22) {
  if (!Number.isFinite(t) || t < start || t > end) return { active: false, scale: 0, alpha: 0, p: 0 };
  const age = t - start;
  const rem = end - t;
  const p = clamp01(age / Math.max(0.05, end - start));
  let scale = 1;
  let alpha = 1;
  if (age < inDur) {
    const k = clamp01(age / inDur);
    scale = easeOutBack(k, 1.85);
    alpha = clamp01(k * 2.4);
  } else if (rem < outDur) {
    const k = clamp01(rem / outDur);
    scale = 0.82 + 0.18 * k;
    alpha = k;
  }
  return { active: true, scale, alpha, p, age };
}

function drawRoundedRect(ctx, x, y, w, h, r) {
  const rr = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.lineTo(x + w - rr, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + rr);
  ctx.lineTo(x + w, y + h - rr);
  ctx.quadraticCurveTo(x + w, y + h, x + w - rr, y + h);
  ctx.lineTo(x + rr, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - rr);
  ctx.lineTo(x, y + rr);
  ctx.quadraticCurveTo(x, y, x + rr, y);
  ctx.closePath();
}

export function createCinematicFX(rootEl, opts = {}) {
  const format = opts.format || "9:16";
  const W = opts.width || (format === "9:16" ? 1080 : 1920);
  const H = opts.height || (format === "9:16" ? 1920 : 1080);
  const stageEl = opts.stageEl || rootEl.querySelector("#stage");

  // Full-resolution FX & Motion-Graphics Canvas above 3D stage, below captions (z-index 6)
  const fxCanvas = document.createElement("canvas");
  fxCanvas.width = W;
  fxCanvas.height = H;
  fxCanvas.setAttribute("data-layout-allow-overflow", "");
  fxCanvas.style.cssText =
    "position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:6;";
  rootEl.appendChild(fxCanvas);
  const ctx = fxCanvas.getContext("2d");

  // Pre-seeded deterministic floating golden sunlight particles / bokeh motes
  const motes = [];
  for (let i = 0; i < 34; i++) {
    const seed = (i * 2654435761) >>> 0;
    const rx = ((seed & 0xffff) / 65535);
    const ry = (((seed >>> 16) & 0xffff) / 65535);
    motes.push({
      x0: rx * W,
      y0: ry * H,
      r: 3 + (i % 6) * 2.6,
      vx: 10 + (i % 5) * 6,
      vy: -14 - (i % 4) * 8,
      ph: i * 0.91,
      bright: i % 3 === 0,
    });
  }

  let _stageFilter = "";
  let _stageTransform = "";

  function applyStageTransform(tx = 0, ty = 0, scale = 1, blurPx = 0, sat = 1.06, contrast = 1.03) {
    if (!stageEl) return;
    const tf =
      Math.abs(tx) < 0.05 && Math.abs(ty) < 0.05 && Math.abs(scale - 1) < 0.0005
        ? ""
        : `translate3d(${tx.toFixed(1)}px, ${ty.toFixed(1)}px, 0) scale(${scale.toFixed(4)})`;
    const flt =
      blurPx > 0.15
        ? `blur(${blurPx.toFixed(1)}px) saturate(${sat.toFixed(2)}) contrast(${contrast.toFixed(2)})`
        : `saturate(${sat.toFixed(2)}) contrast(${contrast.toFixed(2)})`;
    if (tf !== _stageTransform) {
      stageEl.style.transform = tf;
      _stageTransform = tf;
    }
    if (flt !== _stageFilter) {
      stageEl.style.filter = flt;
      _stageFilter = flt;
    }
  }

  function clear() {
    ctx.clearRect(0, 0, W, H);
    applyStageTransform(0, 0, 1, 0);
  }

  /** Warm golden-hour sun flare + atmospheric edge bloom */
  function drawSunAtmosphere(tRaw, cfg = {}) {
    const t = Number.isFinite(tRaw) ? tRaw : 0;
    const fx = (cfg.x ?? 0.84) * W;
    const fy = (cfg.y ?? 0.11) * H;
    const strength = Number.isFinite(cfg.strength) ? cfg.strength : 0.42;
    const warmColor = cfg.color || "255, 224, 152";
    const pulse = 0.92 + Math.sin(t * 2.1) * 0.08;

    ctx.save();
    ctx.globalCompositeOperation = "screen";
    // Soft sun glow
    const g = ctx.createRadialGradient(fx, fy, 10, fx, fy, W * 0.68);
    g.addColorStop(0, `rgba(${warmColor}, ${(strength * 0.82 * pulse).toFixed(3)})`);
    g.addColorStop(0.35, `rgba(255, 194, 112, ${(strength * 0.34 * pulse).toFixed(3)})`);
    g.addColorStop(1, "rgba(255, 180, 90, 0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    // Subtle anamorphic lens flare orbs along diagonal axis
    const cx = W * 0.5, cy = H * 0.48;
    for (const [f, rad, al] of [[0.35, 38, 0.16], [0.65, 62, 0.11], [1.18, 28, 0.14], [1.45, 86, 0.08]]) {
      const ox = fx + (cx - fx) * f;
      const oy = fy + (cy - fy) * f;
      const og = ctx.createRadialGradient(ox, oy, 2, ox, oy, rad);
      og.addColorStop(0, `rgba(255, 240, 195, ${(al * strength * 2).toFixed(3)})`);
      og.addColorStop(0.7, `rgba(255, 198, 120, ${(al * strength).toFixed(3)})`);
      og.addColorStop(1, "rgba(255, 180, 100, 0)");
      ctx.fillStyle = og;
      ctx.beginPath();
      ctx.arc(ox, oy, rad, 0, Math.PI * 2);
      ctx.fill();
    }

    // Floating sunlit dust & golden bokeh particles
    const pAlpha = cfg.particles ?? 0.55;
    if (pAlpha > 0.01) {
      for (const m of motes) {
        const px = ((m.x0 + t * m.vx + Math.sin(t * 1.4 + m.ph) * 26) % (W + 40) + (W + 40)) % (W + 40) - 20;
        const py = ((m.y0 + t * m.vy) % (H + 40) + (H + 40)) % (H + 40) - 20;
        const tw = 0.45 + 0.55 * Math.sin(t * 3.2 + m.ph);
        ctx.fillStyle = m.bright
          ? `rgba(255, 246, 200, ${(pAlpha * 0.65 * tw).toFixed(3)})`
          : `rgba(255, 215, 145, ${(pAlpha * 0.42 * tw).toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(px, py, m.r, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    ctx.restore();
  }

  /**
   * Multi-Type Creative Transition Engine!
   * transitions: Array<{ time, dur, type: "whip_left"|"whip_right"|"whip_up"|"zoom_blur"|"light_sweep"|"graphic_wipe"|"glitch"|"impact_flash", color? }>
   */
  function applyTransitions(tRaw, transitions = [], extraShake = 0) {
    const t = Number.isFinite(tRaw) ? tRaw : 0;
    let tx = 0, ty = 0, sc = 1, blur = 0;

    if (extraShake > 0.001) {
      tx += Math.sin(t * 73) * extraShake * 22;
      ty += Math.cos(t * 61) * extraShake * 18;
    }

    for (const tr of transitions) {
      const half = (tr.dur || 0.34) * 0.5;
      const dt = t - tr.time;
      if (Math.abs(dt) > half) continue;
      // peak = 1 at exact cut boundary (dt = 0), 0 at edges
      const norm = 1 - Math.abs(dt) / half;
      const ease = norm * norm * (3 - 2 * norm);
      const side = dt < 0 ? -1 : 1; // before cut vs after cut

      if (tr.type === "whip_left" || tr.type === "whip_right") {
        const dir = tr.type === "whip_left" ? -1 : 1;
        tx += dir * side * -ease * W * 0.14;
        blur = Math.max(blur, ease * 11);
        sc = Math.max(sc, 1 + ease * 0.08);
        // Horizontal motion-blur speed streaks
        ctx.save();
        ctx.globalAlpha = ease * 0.52;
        ctx.fillStyle = tr.color || "#fff7d6";
        for (let i = 0; i < 14; i++) {
          const y = (i / 14) * H + ((i * 73) % 90);
          ctx.fillRect(0, y, W, 6 + (i % 3) * 5);
        }
        ctx.restore();
      } else if (tr.type === "whip_up") {
        ty += side * ease * H * 0.12;
        blur = Math.max(blur, ease * 10);
        sc = Math.max(sc, 1 + ease * 0.07);
      } else if (tr.type === "zoom_blur") {
        sc = Math.max(sc, 1 + ease * (side < 0 ? 0.26 : 0.16));
        blur = Math.max(blur, ease * 10);
        ctx.save();
        ctx.globalCompositeOperation = "screen";
        const g = ctx.createRadialGradient(W / 2, H / 2, W * 0.12, W / 2, H / 2, W * 0.85);
        g.addColorStop(0, "rgba(255,255,255,0)");
        g.addColorStop(1, `rgba(255, 232, 168, ${(ease * 0.45).toFixed(3)})`);
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, W, H);
        ctx.restore();
      } else if (tr.type === "light_sweep") {
        const p = (dt + half) / (half * 2);
        const sweepX = lerp(-W * 0.5, W * 1.5, p);
        ctx.save();
        ctx.globalCompositeOperation = "screen";
        ctx.translate(sweepX, H * 0.5);
        ctx.rotate(-0.28);
        const lg = ctx.createLinearGradient(-W * 0.45, 0, W * 0.45, 0);
        lg.addColorStop(0, "rgba(255,190,85,0)");
        lg.addColorStop(0.45, `rgba(255,235,165,${(ease * 0.92).toFixed(3)})`);
        lg.addColorStop(0.55, `rgba(255,255,240,${(ease * 0.95).toFixed(3)})`);
        lg.addColorStop(1, "rgba(255,165,65,0)");
        ctx.fillStyle = lg;
        ctx.fillRect(-W * 0.45, -H, W * 0.9, H * 2);
        ctx.restore();
      } else if (tr.type === "graphic_wipe") {
        const p = (dt + half) / (half * 2);
        const cx = lerp(-W * 0.65, W * 1.65, easeInOutCubic(p));
        ctx.save();
        ctx.translate(cx, H * 0.5);
        ctx.rotate(-0.18);
        ctx.fillStyle = tr.color || "#f5c542";
        ctx.fillRect(-W * 0.24, -H, W * 0.48, H * 2);
        ctx.fillStyle = "#16171d";
        ctx.fillRect(-W * 0.24, -H, 16, H * 2);
        ctx.fillRect(W * 0.24 - 16, -H, 16, H * 2);
        ctx.restore();
      } else if (tr.type === "glitch") {
        tx += Math.sin(t * 140) * ease * 26;
        ctx.save();
        ctx.globalCompositeOperation = "screen";
        ctx.fillStyle = `rgba(255, 40, 80, ${(ease * 0.35).toFixed(3)})`;
        ctx.fillRect(0, H * 0.22, W, 38);
        ctx.fillRect(0, H * 0.62, W, 24);
        ctx.fillStyle = `rgba(40, 220, 255, ${(ease * 0.35).toFixed(3)})`;
        ctx.fillRect(0, H * 0.24, W, 28);
        ctx.fillRect(0, H * 0.64, W, 20);
        ctx.restore();
      } else if (tr.type === "impact_flash") {
        tx += Math.sin(t * 95) * ease * 18;
        ty += Math.cos(t * 82) * ease * 15;
        sc = Math.max(sc, 1 + ease * 0.06);
        ctx.save();
        ctx.fillStyle = tr.color || `rgba(255, 250, 232, ${(ease * 0.82).toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
        ctx.restore();
      }
    }

    applyStageTransform(tx, ty, sc, blur);
  }

  /** Animated Location / Chapter Lower-Third or Top-Left Editorial Tag (spring overshoot!) */
  function drawLocationTag(t, start, end, { kicker, title, x = 0.06, y = 0.11, accent = "#f5c542" }) {
    const env = springEnvelope(t, start, end, 0.30, 0.24);
    if (!env.active) return;
    const px = x * W;
    const py = y * H;
    const slideX = (1 - Math.min(1.08, env.scale)) * -120;

    ctx.save();
    ctx.globalAlpha = env.alpha;
    ctx.translate(px + slideX, py);

    ctx.font = "900 32px 'StoryCaption','Arial Black',sans-serif";
    const tw = Math.max(ctx.measureText(title).width, 280);
    const boxW = tw + 86;
    const boxH = 104;

    // Shadow & dark glass card with full border (zero one-sided bar anti-pattern!)
    ctx.shadowColor = "rgba(0,0,0,0.48)";
    ctx.shadowBlur = 22;
    ctx.shadowOffsetY = 8;
    drawRoundedRect(ctx, 0, 0, boxW, boxH, 20);
    ctx.fillStyle = "rgba(15, 20, 34, 0.88)";
    ctx.fill();
    ctx.shadowColor = "transparent";
    ctx.lineWidth = 4;
    ctx.strokeStyle = accent;
    ctx.stroke();

    // Pulsing Pin Dot
    const pulse = 1 + Math.sin(t * 7) * 0.22;
    ctx.fillStyle = accent;
    ctx.beginPath();
    ctx.arc(34, boxH / 2, 11 * pulse, 0, Math.PI * 2);
    ctx.fill();

    ctx.textAlign = "left";
    ctx.fillStyle = accent;
    ctx.font = "800 20px 'StoryCaption','Arial Black',sans-serif";
    ctx.fillText(kicker.toUpperCase(), 62, 38);

    ctx.fillStyle = "#ffffff";
    ctx.font = "900 32px 'StoryCaption','Arial Black',sans-serif";
    ctx.fillText(title, 62, 78);
    ctx.restore();
  }

  /** Animated Popping Callout Pill + Curved Animated Arrow Pointer + Target Circle! */
  function drawCalloutArrow(t, start, end, {
    label, sublabel = "",
    boxX = 0.50, boxY = 0.24,
    targetX = 0.50, targetY = 0.54,
    bg = "#ffe042", fg = "#12151f",
    ringRadius = 62,
  }) {
    const env = springEnvelope(t, start, end, 0.28, 0.22);
    if (!env.active) return;

    const bx = boxX * W, by = boxY * H;
    const tx = targetX * W, ty = targetY * H;
    const drawProg = clamp01((env.age - 0.08) / 0.22);

    ctx.save();
    ctx.globalAlpha = env.alpha;

    // 1. Expanding Dashed Highlight Ring around target
    if (ringRadius > 0 && drawProg > 0.2) {
      const rk = easeOutBack(clamp01((drawProg - 0.2) / 0.8));
      ctx.save();
      ctx.translate(tx, ty);
      ctx.rotate(t * 1.4);
      ctx.strokeStyle = bg;
      ctx.lineWidth = 8;
      ctx.setLineDash([18, 12]);
      ctx.beginPath();
      ctx.arc(0, 0, ringRadius * rk, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    // 2. Curved Hand-Drawn Style Animated Arrow from Pill -> Target
    if (drawProg > 0.02) {
      const mx = (bx + tx) * 0.5 + (bx < tx ? -75 : 75);
      const my = (by + ty) * 0.5 - 20;
      const steps = 18;
      const maxI = Math.max(1, Math.floor(steps * drawProg));
      ctx.save();
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      // Black ink outer contour
      for (const [lw, col] of [[16, "#12151f"], [8, bg]]) {
        ctx.strokeStyle = col;
        ctx.lineWidth = lw;
        ctx.beginPath();
        for (let i = 0; i <= maxI; i++) {
          const u = i / steps;
          const px = (1 - u) * (1 - u) * bx + 2 * (1 - u) * u * mx + u * u * tx;
          const py = (1 - u) * (1 - u) * (by + 42) + 2 * (1 - u) * u * my + u * u * (ty - ringRadius - 10);
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.stroke();
      }
      // Arrowhead at tip
      if (drawProg > 0.72) {
        const ax = tx, ay = ty - ringRadius - 8;
        ctx.fillStyle = bg;
        ctx.strokeStyle = "#12151f";
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.moveTo(ax, ay + 14);
        ctx.lineTo(ax - 22, ay - 22);
        ctx.lineTo(ax + 22, ay - 22);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      }
      ctx.restore();
    }

    // 3. Spring-Popped Callout Badge Pill
    ctx.save();
    ctx.translate(bx, by);
    ctx.scale(env.scale, env.scale);
    ctx.font = "900 38px 'StoryCaption','Arial Black',sans-serif";
    const w1 = ctx.measureText(label).width;
    const pw = Math.max(w1 + 64, 240);
    const ph = sublabel ? 104 : 78;
    ctx.shadowColor = "rgba(0,0,0,0.45)";
    ctx.shadowBlur = 18;
    ctx.shadowOffsetY = 8;
    drawRoundedRect(ctx, -pw / 2, -ph / 2, pw, ph, 22);
    ctx.fillStyle = bg;
    ctx.fill();
    ctx.shadowColor = "transparent";
    ctx.lineWidth = 7;
    ctx.strokeStyle = "#12151f";
    ctx.stroke();

    ctx.textAlign = "center";
    ctx.fillStyle = fg;
    ctx.font = "900 38px 'StoryCaption','Arial Black',sans-serif";
    ctx.fillText(label, 0, sublabel ? -4 : 13);
    if (sublabel) {
      ctx.font = "800 24px 'StoryCaption','Arial Black',sans-serif";
      ctx.fillStyle = "#b91c1c";
      ctx.fillText(sublabel, 0, 32);
    }
    ctx.restore();
    ctx.restore();
  }

  /** Animated Comic Impact Burst Badge (spiky starburst + tilted bold kinetic word!) */
  function drawComicBurst(t, start, end, {
    text, x = 0.74, y = 0.28,
    fill = "#ff3b5c", textCol = "#ffffff", rot = -0.10, radius = 128,
  }) {
    const env = springEnvelope(t, start, end, 0.22, 0.18);
    if (!env.active) return;

    ctx.save();
    ctx.globalAlpha = env.alpha;
    ctx.translate(x * W, y * H);
    ctx.rotate(rot + Math.sin(t * 14) * 0.025);
    ctx.scale(env.scale, env.scale);

    // 14-point jagged comic burst
    const pts = 14;
    ctx.beginPath();
    for (let i = 0; i < pts * 2; i++) {
      const a = (i / (pts * 2)) * Math.PI * 2;
      const r = i % 2 === 0 ? radius : radius * 0.70;
      const px = Math.cos(a) * r * 1.25;
      const py = Math.sin(a) * r * 0.76;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.closePath();
    ctx.shadowColor = "rgba(0,0,0,0.48)";
    ctx.shadowBlur = 18;
    ctx.shadowOffsetY = 8;
    ctx.fillStyle = fill;
    ctx.fill();
    ctx.shadowColor = "transparent";
    ctx.lineWidth = 8;
    ctx.strokeStyle = "#12151f";
    ctx.stroke();

    ctx.textAlign = "center";
    ctx.font = "900 44px 'StoryCaption','Arial Black',sans-serif";
    ctx.lineWidth = 10;
    ctx.strokeStyle = "#12151f";
    ctx.strokeText(text, 0, 15);
    ctx.fillStyle = textCol;
    ctx.fillText(text, 0, 15);
    ctx.restore();
  }

  /** Animated Vintage Parchment Map Pop-In with Animated Dashed Route + Pulsing Pin! */
  function drawAnimatedMapCard(t, start, end, {
    title = "EUROPE • 1807",
    pinLabel = "TILSIT HUNT",
    x = 0.72, y = 0.22,
  }) {
    const env = springEnvelope(t, start, end, 0.30, 0.24);
    if (!env.active) return;

    const w = 360, h = 250;
    const routeK = clamp01((env.age - 0.14) / 0.55);

    ctx.save();
    ctx.globalAlpha = env.alpha;
    ctx.translate(x * W, y * H);
    ctx.rotate(-0.04);
    ctx.scale(env.scale, env.scale);

    // Parchment card
    ctx.shadowColor = "rgba(0,0,0,0.45)";
    ctx.shadowBlur = 22;
    ctx.shadowOffsetY = 10;
    drawRoundedRect(ctx, -w / 2, -h / 2, w, h, 22);
    ctx.fillStyle = "#f4e6c6";
    ctx.fill();
    ctx.shadowColor = "transparent";
    ctx.lineWidth = 7;
    ctx.strokeStyle = "#16171d";
    ctx.stroke();

    // Stylized ocean + landmass silhouette
    ctx.save();
    drawRoundedRect(ctx, -w / 2 + 12, -h / 2 + 48, w - 24, h - 60, 12);
    ctx.clip();
    ctx.fillStyle = "#93c5fd";
    ctx.fillRect(-w / 2 + 12, -h / 2 + 48, w - 24, h - 60);
    ctx.fillStyle = "#d9c293";
    ctx.strokeStyle = "#785a32";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(-165, 110); ctx.lineTo(-140, -10); ctx.lineTo(-40, -55);
    ctx.lineTo(110, -68); ctx.lineTo(170, -20); ctx.lineTo(165, 110);
    ctx.closePath();
    ctx.fill(); ctx.stroke();

    // Animated Red Dashed Route Paris -> Tilsit
    ctx.strokeStyle = "#dc2626";
    ctx.lineWidth = 6;
    ctx.setLineDash([12, 8]);
    ctx.beginPath();
    const x0 = -105, y0 = 38, x1 = 76, y1 = -18;
    ctx.moveTo(x0, y0);
    ctx.lineTo(lerp(x0, x1, routeK), lerp(y0, y1, routeK));
    ctx.stroke();
    ctx.setLineDash([]);

    // Origin dot (Paris)
    ctx.fillStyle = "#1d4ed8";
    ctx.beginPath(); ctx.arc(x0, y0, 9, 0, Math.PI * 2); ctx.fill();

    // Pulsing Red Destination Pin
    if (routeK > 0.72) {
      const pk = easeOutBack((routeK - 0.72) / 0.28);
      const pulse = 1 + Math.sin(t * 8) * 0.22;
      ctx.strokeStyle = "rgba(220,38,38,0.65)";
      ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(x1, y1, 22 * pulse, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = "#dc2626";
      ctx.beginPath(); ctx.arc(x1, y1, 13 * pk, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = "#16171d"; ctx.lineWidth = 4; ctx.stroke();
      ctx.fillStyle = "#16171d";
      ctx.font = "900 20px 'StoryCaption','Arial Black',sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(pinLabel, x1 - 4, y1 + 36);
    }
    ctx.restore();

    // Top Map Banner
    ctx.fillStyle = "#16171d";
    ctx.font = "900 24px 'StoryCaption','Arial Black',sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(title, 0, -h / 2 + 34);
    ctx.restore();
  }

  /** Animated Infographic Stat Counter (e.g. "0 -> 3,000 BUNNIES!" or "SPEED: 100% PANIC") */
  function drawStatCounter(t, start, end, {
    label, fromVal = 0, toVal = 3000, suffix = "",
    x = 0.50, y = 0.20, accent = "#fbbf24",
  }) {
    const env = springEnvelope(t, start, end, 0.25, 0.20);
    if (!env.active) return;

    const countK = easeOutExpo(clamp01(env.age / Math.max(0.35, (end - start) * 0.55)));
    const val = Math.round(lerp(fromVal, toVal, countK)).toLocaleString() + suffix;

    ctx.save();
    ctx.globalAlpha = env.alpha;
    ctx.translate(x * W, y * H);
    ctx.scale(env.scale, env.scale);

    const w = 430, h = 118;
    ctx.shadowColor = "rgba(0,0,0,0.48)";
    ctx.shadowBlur = 22;
    ctx.shadowOffsetY = 8;
    drawRoundedRect(ctx, -w / 2, -h / 2, w, h, 24);
    ctx.fillStyle = "rgba(15, 20, 34, 0.90)";
    ctx.fill();
    ctx.shadowColor = "transparent";
    ctx.lineWidth = 6;
    ctx.strokeStyle = accent;
    ctx.stroke();

    ctx.textAlign = "center";
    ctx.fillStyle = "#cbd5e1";
    ctx.font = "800 22px 'StoryCaption','Arial Black',sans-serif";
    ctx.fillText(label.toUpperCase(), 0, -20);

    ctx.fillStyle = accent;
    ctx.font = "900 50px 'StoryCaption','Arial Black',sans-serif";
    ctx.fillText(val, 0, 36);
    ctx.restore();
  }

  return {
    canvas: fxCanvas,
    ctx,
    clear,
    drawSunAtmosphere,
    applyTransitions,
    drawLocationTag,
    drawCalloutArrow,
    drawComicBurst,
    drawAnimatedMapCard,
    drawStatCounter,
  };
}

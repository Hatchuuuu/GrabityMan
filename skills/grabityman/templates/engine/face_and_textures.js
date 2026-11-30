import * as THREE from "./three.module.js";

export function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function makeCanvas(w, h) {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return c;
}

function toTexture(canvas, repeatX = 1, repeatY = 1, isSRGB = true) {
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = repeatX !== 1 ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
  tex.wrapT = repeatY !== 1 ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
  tex.repeat.set(repeatX, repeatY);
  if (isSRGB) tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  return tex;
}

/**
 * GrabityMan Universal Expressive Cartoon Face Renderer (512x512).
 *
 * Supports ALL 4 signature character face styles + 12 expressions + Rhubarb lip sync:
 *   - eyeStyle: "standard"     -> crisp stylized cartoon eyes (works on any skin tone)
 *   - eyeStyle: "cream_big"    -> large warm cream eyes + dark pupils & cream smile (2D/3D Hoodie Shadow style)
 *   - eyeStyle: "glow_slit"    -> luminous glowing amber/cyan narrow eyes with bloom halo (3D Noir Shadow Detective style)
 *   - eyeStyle: "comic_chibi"  -> hand-inked dark-brown linework + rosy hatched cheek blush + smug side-eye (Chibi Storytime style)
 *   - faceTheme: "dark_ink" | "glow_light"
 *   - Expressions: neutral, happy, angry, confused, suspicious, shocked, terrified,
 *                  embarrassed, smug, crying, evil_grin, deadpan
 *   - Rhubarb Lip Sync visemes: A-H, X + sleeping closed eyelids (blink >= 0.9)
 */
export function drawCartoonFace(ctx, w, h, opts = {}) {
  const expr = opts.expr || "neutral";
  const viseme = opts.viseme || "X";
  const blink = opts.blink || 0;
  const lookX = Math.max(-1, Math.min(1, opts.lookX || 0));
  const lookY = Math.max(-1, Math.min(1, opts.lookY || 0));
  const eyeStyle = opts.eyeStyle || "standard";
  const faceTheme =
    opts.faceTheme ||
    (eyeStyle === "cream_big" || eyeStyle === "glow_slit" ? "glow_light" : "dark_ink");

  const ink =
    opts.inkColor ||
    (eyeStyle === "comic_chibi"
      ? "#2b1b16"
      : eyeStyle === "cream_big"
      ? "#fce9b8"
      : eyeStyle === "glow_slit"
      ? "#fde047"
      : faceTheme === "glow_light"
      ? "#f8fafc"
      : "#16171d");

  const pupilCol = faceTheme === "glow_light" ? "#0b0d14" : ink;
  const scleraCol =
    opts.eyeColor ||
    (eyeStyle === "cream_big" ? "#fce9b8" : eyeStyle === "glow_slit" ? "#fde047" : "#ffffff");
  const mouthFill = faceTheme === "glow_light" ? "#1e293b" : "#2b121b";
  const blush = !!opts.blush || expr === "embarrassed" || eyeStyle === "comic_chibi";
  const sweat = !!opts.sweat || expr === "embarrassed" || expr === "terrified" || expr === "shocked";

  ctx.clearRect(0, 0, w, h);

  const cx = w * 0.5;
  const eyeY = h * 0.48;
  const eyeSep = eyeStyle === "glow_slit" ? w * 0.13 : eyeStyle === "cream_big" ? w * 0.165 : w * 0.155;
  const mouthY = h * 0.71;

  // Dedicated Luminous Glowing Slit-Eye Mode (Noir Shadow Detective style)
  if (eyeStyle === "glow_slit") {
    for (const side of [-1, 1]) {
      const ex = cx + side * eyeSep + lookX * 14;
      const ey = eyeY + lookY * 10;
      if (blink > 0.45 && expr !== "shocked" && expr !== "terrified") {
        ctx.save();
        ctx.strokeStyle = scleraCol;
        ctx.lineWidth = 7;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(ex - 26, ey + 2);
        ctx.quadraticCurveTo(ex, ey + 9, ex + 26, ey + 2);
        ctx.stroke();
        ctx.restore();
        continue;
      }
      const rx = expr === "shocked" || expr === "terrified" ? 34 : 30;
      const ry = expr === "shocked" || expr === "terrified" ? 22 : expr === "angry" ? 11 : 13;
      const tilt =
        expr === "angry" || expr === "evil_grin"
          ? side * -0.24
          : expr === "suspicious" || expr === "smug"
          ? side < 0 ? 0.08 : -0.14
          : 0;

      ctx.save();
      ctx.translate(ex, ey);
      ctx.rotate(tilt);
      // Soft outer glow halo
      const halo = ctx.createRadialGradient(0, 0, 6, 0, 0, rx * 2.1);
      halo.addColorStop(0.0, scleraCol);
      halo.addColorStop(0.45, "rgba(253, 224, 71, 0.42)");
      halo.addColorStop(1.0, "rgba(253, 224, 71, 0.0)");
      ctx.fillStyle = halo;
      ctx.beginPath();
      ctx.arc(0, 0, rx * 2.1, 0, Math.PI * 2);
      ctx.fill();

      // Core glowing almond eye
      ctx.fillStyle = scleraCol;
      ctx.beginPath();
      ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
      ctx.fill();

      // Hot white inner highlight
      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      ctx.ellipse(0, 0, rx * 0.56, ry * 0.48, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    // Optional subtle glowing mouth only while speaking (viseme !== "X")
    if (viseme !== "X" && opts.showSlitMouth) {
      ctx.save();
      ctx.strokeStyle = scleraCol;
      ctx.lineWidth = 7;
      ctx.lineCap = "round";
      const mw = viseme === "D" ? 28 : viseme === "B" ? 22 : 16;
      const mh = viseme === "D" ? 14 : viseme === "C" ? 10 : 5;
      ctx.beginPath();
      ctx.ellipse(cx, mouthY, mw, mh, 0, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }
    return;
  }

  // Soft cheek blush (warm hatched storybook blush for comic_chibi!)
  if (blush && eyeStyle !== "cream_big") {
    ctx.save();
    for (const side of [-1, 1]) {
      const bx = cx + side * (eyeSep + 36);
      const by = eyeY + 42;
      const bg = ctx.createRadialGradient(bx, by, 4, bx, by, 44);
      bg.addColorStop(0, eyeStyle === "comic_chibi" ? "rgba(232, 122, 98, 0.56)" : "rgba(242, 118, 128, 0.38)");
      bg.addColorStop(1, "rgba(232, 122, 98, 0.0)");
      ctx.fillStyle = bg;
      ctx.beginPath();
      ctx.ellipse(bx, by, 44, 28, -0.15 * side, 0, Math.PI * 2);
      ctx.fill();

      if (eyeStyle === "comic_chibi") {
        ctx.strokeStyle = "rgba(216, 98, 76, 0.38)";
        ctx.lineWidth = 3.5;
        ctx.lineCap = "round";
        for (let k = -14; k <= 14; k += 10) {
          ctx.beginPath();
          ctx.moveTo(bx + k - 8, by + 10);
          ctx.lineTo(bx + k + 8, by - 10);
          ctx.stroke();
        }
      }
    }
    ctx.restore();
  }

  // Comic sweat drop on temple
  if (sweat) {
    ctx.save();
    const sx = cx + w * 0.255;
    const sy = eyeY - 36;
    ctx.fillStyle = "#8ae0ff";
    ctx.strokeStyle = ink;
    ctx.lineWidth = 4.5;
    ctx.beginPath();
    ctx.moveTo(sx, sy - 20);
    ctx.bezierCurveTo(sx + 15, sy + 2, sx + 13, sy + 20, sx, sy + 20);
    ctx.bezierCurveTo(sx - 13, sy + 20, sx - 15, sy + 2, sx, sy - 20);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  const drawBrow = (x1, y1, cxB, cyB, x2, y2, lw = 9.5) => {
    ctx.save();
    ctx.lineCap = "round";
    ctx.strokeStyle = ink;
    ctx.lineWidth = lw;
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.quadraticCurveTo(cxB, cyB, x2, y2);
    ctx.stroke();
    ctx.restore();
  };

  // Eyes + Eyebrows
  for (const side of [-1, 1]) {
    const ex = cx + side * eyeSep;
    const ey = eyeY;

    if (blink > 0.45 && expr !== "shocked" && expr !== "terrified") {
      ctx.save();
      ctx.strokeStyle = ink;
      ctx.lineWidth = 8.5;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(ex - 20, ey + 2);
      ctx.quadraticCurveTo(ex, ey + 10, ex + 20, ey + 2);
      ctx.stroke();
      ctx.restore();
      if (eyeStyle !== "cream_big") drawBrow(ex - 20, ey - 28, ex, ey - 34, ex + 20, ey - 28, 9);
      continue;
    }

    if (expr === "happy" && eyeStyle !== "cream_big") {
      ctx.save();
      ctx.strokeStyle = ink;
      ctx.lineWidth = 9.5;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.arc(ex, ey + 9, 19, Math.PI * 1.15, Math.PI * 1.85, false);
      ctx.stroke();
      ctx.restore();
      drawBrow(ex - 20, ey - 28, ex, ey - 39, ex + 20, ey - 28, 9);
    } else if (expr === "shocked" || expr === "terrified") {
      const r = expr === "terrified" ? 28 : 26;
      ctx.save();
      ctx.fillStyle = scleraCol;
      ctx.strokeStyle = faceTheme === "glow_light" ? "#0b0d14" : ink;
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.arc(ex, ey, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = pupilCol;
      ctx.beginPath();
      ctx.arc(ex + lookX * 7, ey + lookY * 6, expr === "terrified" ? 6.5 : 8.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();

      const lift = expr === "terrified" ? 12 : 8;
      if (side < 0) drawBrow(ex - 22, ey - 32 - lift, ex, ey - 44 - lift, ex + 18, ey - 36 - lift, 9);
      else drawBrow(ex - 18, ey - 36 - lift, ex, ey - 44 - lift, ex + 22, ey - 32 - lift, 9);
    } else if (expr === "crying") {
      ctx.save();
      ctx.strokeStyle = ink;
      ctx.lineWidth = 8.5;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath();
      if (side < 0) {
        ctx.moveTo(ex - 15, ey - 10); ctx.lineTo(ex + 10, ey); ctx.lineTo(ex - 15, ey + 10);
      } else {
        ctx.moveTo(ex + 15, ey - 10); ctx.lineTo(ex - 10, ey); ctx.lineTo(ex + 15, ey + 10);
      }
      ctx.stroke();
      ctx.fillStyle = "#7ed8ff";
      ctx.strokeStyle = "#3195c9";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.roundRect(ex - 7, ey + 14, 14, 34, 7);
      ctx.fill();
      ctx.stroke();
      ctx.restore();
      drawBrow(ex - 20, ey - 22, ex, ey - 32, ex + 18, ey - 38, 8.5);
    } else if (
      expr === "smug" ||
      expr === "suspicious" ||
      expr === "deadpan" ||
      expr === "angry" ||
      expr === "evil_grin" ||
      (eyeStyle === "comic_chibi" && expr === "neutral")
    ) {
      const lidRatio = expr === "angry" || expr === "evil_grin" ? 0.44 : expr === "deadpan" ? 0.52 : 0.42;
      const eyeR = eyeStyle === "cream_big" ? 36 : eyeStyle === "comic_chibi" ? 30 : 26;
      const topCut = ey - eyeR + eyeR * 2 * lidRatio;

      ctx.save();
      ctx.beginPath();
      ctx.rect(ex - eyeR - 6, topCut, (eyeR + 6) * 2, eyeR * 2.2);
      ctx.clip();
      ctx.fillStyle = scleraCol;
      ctx.strokeStyle = faceTheme === "glow_light" ? "#0b0d14" : ink;
      ctx.lineWidth = 7;
      ctx.beginPath();
      ctx.ellipse(ex, ey, eyeR, eyeR * 0.92, 0, 0, Math.PI * 2);
      ctx.fill();
      if (faceTheme !== "glow_light") ctx.stroke();

      ctx.fillStyle = pupilCol;
      ctx.beginPath();
      ctx.arc(ex + lookX * 7 + (eyeStyle === "comic_chibi" ? 6 : 0), ey + 3 + lookY * 5, 12.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();

      ctx.save();
      ctx.strokeStyle = ink;
      ctx.lineWidth = 9.5;
      ctx.lineCap = "round";
      const tilt = expr === "angry" || expr === "evil_grin" ? side * -5.5 : 0;
      ctx.beginPath();
      ctx.moveTo(ex - eyeR - 4, topCut + tilt);
      ctx.lineTo(ex + eyeR + 4, topCut - tilt);
      ctx.stroke();
      ctx.restore();

      if (expr === "angry" || expr === "evil_grin") {
        if (side < 0) drawBrow(ex - 28, ey - 36, ex - 2, ey - 26, ex + 24, ey - 16, 12.5);
        else drawBrow(ex - 24, ey - 16, ex + 2, ey - 26, ex + 28, ey - 36, 12.5);
      } else if (expr === "smug" || eyeStyle === "comic_chibi") {
        if (side < 0) drawBrow(ex - 30, ey - 30, ex, ey - 32, ex + 28, ey - 30, 12.5);
        else drawBrow(ex - 26, ey - 42, ex, ey - 62, ex + 28, ey - 40, 12.5);
      } else if (expr === "suspicious") {
        if (side < 0) drawBrow(ex - 26, ey - 24, ex, ey - 25, ex + 24, ey - 22, 12);
        else drawBrow(ex - 24, ey - 36, ex, ey - 48, ex + 26, ey - 36, 12);
      } else {
        drawBrow(ex - 25, ey - 32, ex, ey - 34, ex + 25, ey - 32, 11.5);
      }
    } else if (eyeStyle === "cream_big") {
      // Iconic bright warm-cream round cartoon eyes with bold expressive dark pupils!
      ctx.save();
      ctx.fillStyle = scleraCol;
      ctx.beginPath();
      ctx.arc(ex, ey, 38, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#0b0d14";
      ctx.beginPath();
      ctx.arc(ex + 6 + lookX * 8, ey + lookY * 6, 16, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
      if (expr === "confused") {
        if (side < 0) drawBrow(ex - 28, ey - 42, ex, ey - 46, ex + 26, ey - 40, 11);
        else drawBrow(ex - 26, ey - 52, ex, ey - 66, ex + 28, ey - 52, 11);
      }
    } else {
      // Standard expressive dark oval OR bold stylized wide 3D film eyes with catchlight!
      ctx.save();
      if (opts.filmEyes) {
        ctx.fillStyle = "#ffffff";
        ctx.strokeStyle = ink;
        ctx.lineWidth = 7.5;
        ctx.beginPath();
        ctx.ellipse(ex, ey, 23, 29, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = ink;
        ctx.beginPath();
        ctx.arc(ex + lookX * 6, ey + lookY * 5, 11.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(ex + lookX * 6 + 4, ey + lookY * 5 - 4.5, 4, 0, Math.PI * 2);
        ctx.fill();
      } else if (faceTheme === "glow_light") {
        ctx.fillStyle = scleraCol;
        ctx.beginPath();
        ctx.ellipse(ex + lookX * 5, ey + lookY * 4, 21, 26, 0, 0, Math.PI * 2);
        ctx.fill();
        if (opts.silhouettePupils) {
          ctx.fillStyle = "#0b0f1c";
          ctx.beginPath();
          ctx.arc(ex + lookX * 8, ey + lookY * 6, 9, 0, Math.PI * 2);
          ctx.fill();
        }
      } else {
        ctx.fillStyle = ink;
        ctx.beginPath();
        ctx.ellipse(ex + lookX * 5, ey + lookY * 4, 16, 21, 0, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();

      if (expr === "confused") {
        if (side < 0) drawBrow(ex - 26, ey - 36, ex, ey - 39, ex + 24, ey - 34, 11.5);
        else drawBrow(ex - 24, ey - 48, ex, ey - 60, ex + 26, ey - 48, 11.5);
      } else if (expr === "embarrassed") {
        if (side < 0) drawBrow(ex - 25, ey - 34, ex, ey - 41, ex + 23, ey - 46, 11);
        else drawBrow(ex - 23, ey - 46, ex, ey - 41, ex + 25, ey - 34, 11);
      } else {
        drawBrow(ex - 25, ey - 40, ex, ey - 47, ex + 25, ey - 40, 11.5);
      }
    }
  }

  // Mouth + Rhubarb Lip Sync (A-H, X)
  ctx.save();
  ctx.strokeStyle = ink;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";

  const drawMouthOval = (mw, mh, showTeeth = true, showTongue = true) => {
    const path = new Path2D();
    path.ellipse(cx, mouthY + 4, mw, mh, 0, 0, Math.PI * 2);
    ctx.fillStyle = mouthFill;
    ctx.fill(path);
    ctx.save();
    ctx.clip(path);
    if (showTeeth) {
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(cx - mw - 4, mouthY + 4 - mh - 2, mw * 2 + 8, mh * 0.65);
    }
    if (showTongue) {
      ctx.fillStyle = "#e06c7f";
      ctx.beginPath();
      ctx.ellipse(cx, mouthY + 4 + mh * 0.68, mw * 0.62, mh * 0.45, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
    ctx.lineWidth = 7;
    ctx.stroke(path);
  };

  if (viseme === "D") drawMouthOval(32, 23, true, true);
  else if (viseme === "C" || viseme === "G" || viseme === "H") drawMouthOval(29, 18, true, true);
  else if (viseme === "B") drawMouthOval(30, 13, true, false);
  else if (viseme === "E") drawMouthOval(20, 18, false, true);
  else if (viseme === "F") drawMouthOval(15, 11, true, false);
  else if (viseme === "A") {
    ctx.lineWidth = 8;
    ctx.beginPath();
    ctx.moveTo(cx - 22, mouthY + 3);
    ctx.quadraticCurveTo(cx, mouthY + 7, cx + 22, mouthY + 3);
    ctx.stroke();
  } else {
    if (expr === "happy" && eyeStyle === "cream_big") {
      ctx.lineWidth = 10;
      ctx.beginPath();
      ctx.moveTo(cx - 26, mouthY - 2);
      ctx.quadraticCurveTo(cx, mouthY + 20, cx + 26, mouthY - 2);
      ctx.stroke();
    } else if (expr === "happy") {
      const path = new Path2D();
      path.moveTo(cx - 28, mouthY - 2);
      path.quadraticCurveTo(cx, mouthY + 28, cx + 28, mouthY - 2);
      path.closePath();
      ctx.fillStyle = mouthFill;
      ctx.fill(path);
      ctx.save();
      ctx.clip(path);
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(cx - 30, mouthY - 4, 60, 12);
      ctx.restore();
      ctx.lineWidth = 7;
      ctx.stroke(path);
    } else if (expr === "evil_grin") {
      const path = new Path2D();
      path.moveTo(cx - 28, mouthY - 4);
      path.quadraticCurveTo(cx, mouthY + 24, cx + 28, mouthY - 4);
      path.quadraticCurveTo(cx, mouthY + 5, cx - 28, mouthY - 4);
      path.closePath();
      ctx.fillStyle = "#ffffff";
      ctx.fill(path);
      ctx.lineWidth = 6.5;
      ctx.stroke(path);
    } else if (expr === "angry") {
      ctx.fillStyle = "#ffffff";
      ctx.lineWidth = 6.5;
      ctx.beginPath();
      ctx.roundRect(cx - 24, mouthY - 6, 48, 17, 7);
      ctx.fill();
      ctx.stroke();
    } else if (expr === "terrified") {
      ctx.fillStyle = "#ffffff";
      ctx.lineWidth = 6.5;
      ctx.beginPath();
      ctx.roundRect(cx - 22, mouthY - 5, 44, 20, 7);
      ctx.fill();
      ctx.stroke();
    } else if (expr === "shocked") {
      drawMouthOval(12, 15, false, false);
    } else if (expr === "smug" || eyeStyle === "comic_chibi") {
      ctx.lineWidth = 7.5;
      ctx.beginPath();
      ctx.moveTo(cx - 17, mouthY + 4);
      ctx.quadraticCurveTo(cx + 4, mouthY + 9, cx + 20, mouthY - 3);
      ctx.stroke();
    } else if (expr === "confused" || expr === "embarrassed") {
      ctx.lineWidth = 7;
      ctx.beginPath();
      ctx.moveTo(cx - 18, mouthY + 5);
      ctx.quadraticCurveTo(cx - 6, mouthY, cx + 3, mouthY + 6);
      ctx.quadraticCurveTo(cx + 12, mouthY + 10, cx + 19, mouthY + 3);
      ctx.stroke();
    } else if (expr === "crying") {
      drawMouthOval(16, 18, false, true);
    } else if (expr === "suspicious" || expr === "deadpan") {
      ctx.lineWidth = 7;
      ctx.beginPath();
      ctx.moveTo(cx - 16, mouthY + 4);
      ctx.lineTo(cx + 16, mouthY + 4);
      ctx.stroke();
    } else {
      ctx.lineWidth = eyeStyle === "cream_big" ? 9.5 : 7;
      ctx.beginPath();
      ctx.moveTo(cx - 18, mouthY + 2);
      ctx.quadraticCurveTo(cx, mouthY + 13, cx + 18, mouthY + 2);
      ctx.stroke();
    }
  }
  ctx.restore();
}

export function makePaintedHairTexture(baseHex = "#3d271a", midHex = "#543726", hiHex = "#6b4833") {
  const c = makeCanvas(512, 512);
  const ctx = c.getContext("2d");
  const g = ctx.createLinearGradient(0, 0, 512, 512);
  g.addColorStop(0.0, baseHex);
  g.addColorStop(0.4, midHex);
  g.addColorStop(0.65, hiHex);
  g.addColorStop(1.0, baseHex);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 512, 512);
  const rng = mulberry32(414);
  ctx.strokeStyle = "rgba(25, 14, 8, 0.22)";
  ctx.lineWidth = 4;
  for (let i = 0; i < 34; i++) {
    const x = rng() * 512;
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.bezierCurveTo(x + (rng() - 0.5) * 45, 170, x + (rng() - 0.5) * 45, 340, x + (rng() - 0.5) * 25, 512);
    ctx.stroke();
  }
  return toTexture(c);
}

export function makeSoftFabricTexture(baseHex = "#1b998b", accentHex = "#14786e") {
  const c = makeCanvas(256, 256);
  const ctx = c.getContext("2d");
  ctx.fillStyle = baseHex;
  ctx.fillRect(0, 0, 256, 256);
  ctx.strokeStyle = accentHex;
  ctx.globalAlpha = 0.22;
  ctx.lineWidth = 2;
  for (let i = 0; i < 256; i += 8) {
    ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, 256); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, i); ctx.lineTo(256, i); ctx.stroke();
  }
  return toTexture(c, 3, 3);
}

export function makeIllustratedWallTexture(topHex = "#3d4e66", midHex = "#4f6582", botHex = "#2d3b4f") {
  const c = makeCanvas(512, 512);
  const ctx = c.getContext("2d");
  const g = ctx.createLinearGradient(0, 0, 0, 512);
  g.addColorStop(0.0, topHex);
  g.addColorStop(0.55, midHex);
  g.addColorStop(1.0, botHex);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 512, 512);

  ctx.strokeStyle = "rgba(16, 20, 32, 0.18)";
  ctx.lineWidth = 3;
  for (let x = 32; x < 512; x += 64) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 512); ctx.stroke();
  }
  const aoTop = ctx.createLinearGradient(0, 0, 0, 72);
  aoTop.addColorStop(0, "rgba(10, 12, 22, 0.38)");
  aoTop.addColorStop(1, "rgba(10, 12, 22, 0.0)");
  ctx.fillStyle = aoTop;
  ctx.fillRect(0, 0, 512, 72);

  const aoBot = ctx.createLinearGradient(0, 440, 0, 512);
  aoBot.addColorStop(0, "rgba(10, 12, 22, 0.0)");
  aoBot.addColorStop(1, "rgba(10, 12, 22, 0.44)");
  ctx.fillStyle = aoBot;
  ctx.fillRect(0, 440, 512, 72);
  return toTexture(c, 4, 1);
}

export function makeBrickTileTexture(tileA = "#0d6e73", tileB = "#115e63", stripeHex = "#eab308", repeatX = 4, repeatY = 2) {
  const c = makeCanvas(512, 512);
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#08141c";
  ctx.fillRect(0, 0, 512, 512);
  const cols = 4, rows = 8;
  const bw = 512 / cols, bh = 512 / rows;
  for (let r = 0; r < rows; r++) {
    const off = (r % 2) * (bw * 0.5);
    for (let col = -1; col <= cols; col++) {
      ctx.fillStyle = r === 3 ? stripeHex : (r + col) % 2 === 0 ? tileA : tileB;
      ctx.beginPath();
      ctx.roundRect(col * bw + off + 4, r * bh + 4, bw - 8, bh - 8, 8);
      ctx.fill();
    }
  }
  return toTexture(c, repeatX, repeatY);
}

export function makeTileFloorTexture(colorA = "#3c5064", colorB = "#e5dfd0", repeat = 6) {
  const c = makeCanvas(512, 512);
  const ctx = c.getContext("2d");
  const rng = mulberry32(902);
  const tiles = 4;
  const sz = 512 / tiles;
  for (let y = 0; y < tiles; y++) {
    for (let x = 0; x < tiles; x++) {
      const dark = (x + y) % 2 === 0;
      ctx.fillStyle = dark ? colorA : colorB;
      ctx.fillRect(x * sz, y * sz, sz, sz);
      ctx.fillStyle = dark ? "rgba(255,255,255,0.04)" : "rgba(35,40,55,0.05)";
      for (let k = 0; k < 6; k++) {
        ctx.fillRect(x * sz + rng() * sz, y * sz + rng() * sz, 18 + rng() * 24, 6 + rng() * 14);
      }
      ctx.strokeStyle = "rgba(18, 22, 32, 0.28)";
      ctx.lineWidth = 3;
      ctx.strokeRect(x * sz, y * sz, sz, sz);
    }
  }
  return toTexture(c, repeat, repeat);
}

export function makeSoftBeamTexture(rgb = "255, 243, 184", peakAlpha = 0.22, fadeSides = true) {
  const c = makeCanvas(256, 256);
  const ctx = c.getContext("2d");
  const vGrad = ctx.createLinearGradient(0, 0, 0, 256);
  vGrad.addColorStop(0.0, `rgba(${rgb}, ${peakAlpha})`);
  vGrad.addColorStop(0.45, `rgba(${rgb}, ${peakAlpha * 0.55})`);
  vGrad.addColorStop(1.0, `rgba(${rgb}, 0)`);
  ctx.fillStyle = vGrad;
  ctx.fillRect(0, 0, 256, 256);

  if (fadeSides) {
    ctx.globalCompositeOperation = "destination-in";
    const hGrad = ctx.createLinearGradient(0, 0, 256, 0);
    hGrad.addColorStop(0.0, "rgba(255,255,255,0)");
    hGrad.addColorStop(0.28, "rgba(255,255,255,1)");
    hGrad.addColorStop(0.72, "rgba(255,255,255,1)");
    hGrad.addColorStop(1.0, "rgba(255,255,255,0)");
    ctx.fillStyle = hGrad;
    ctx.fillRect(0, 0, 256, 256);
    ctx.globalCompositeOperation = "source-over";
  }
  return toTexture(c);
}

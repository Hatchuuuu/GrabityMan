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
 * Supports ALL character archetypes & skin tones:
 * - faceTheme: "dark_ink" (light/medium/warm skin tones) OR
 *              "glow_light" (luminous white/colored features for shadow/silhouette/"blackman" characters!)
 * - 12 expressions: neutral, happy, angry, confused, suspicious, shocked,
 *   terrified, embarrassed, smug, crying, evil_grin, deadpan
 * - Full Rhubarb Lip Sync visemes: A-H, X
 * - Natural blink + sleeping closed-eye state
 */
export function drawCartoonFace(ctx, w, h, opts = {}) {
  const expr = opts.expr || "neutral";
  const viseme = opts.viseme || "X";
  const blink = opts.blink || 0;
  const lookX = Math.max(-1, Math.min(1, opts.lookX || 0));
  const lookY = Math.max(-1, Math.min(1, opts.lookY || 0));
  const faceTheme = opts.faceTheme || "dark_ink"; // "dark_ink" | "glow_light"
  const ink = opts.inkColor || (faceTheme === "glow_light" ? "#f8fafc" : "#16171d");
  const pupilCol = faceTheme === "glow_light" ? "#0f172a" : ink;
  const scleraCol = opts.eyeColor || "#ffffff";
  const mouthFill = faceTheme === "glow_light" ? "#1e293b" : "#2b121b";
  const blush = !!opts.blush || expr === "embarrassed";
  const sweat = !!opts.sweat || expr === "embarrassed" || expr === "terrified" || expr === "shocked";

  ctx.clearRect(0, 0, w, h);

  const cx = w * 0.5;
  const eyeY = h * 0.43;
  const eyeSep = w * 0.145;
  const mouthY = h * 0.66;

  if (blush) {
    ctx.save();
    ctx.fillStyle = faceTheme === "glow_light" ? "rgba(251, 113, 133, 0.52)" : "rgba(242, 118, 128, 0.36)";
    for (const side of [-1, 1]) {
      ctx.beginPath();
      ctx.ellipse(cx + side * (eyeSep + 28), eyeY + 34, 24, 13, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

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

  for (const side of [-1, 1]) {
    const ex = cx + side * eyeSep;
    const ey = eyeY;

    if (blink > 0.45 && expr !== "shocked" && expr !== "terrified") {
      ctx.save();
      ctx.strokeStyle = ink;
      ctx.lineWidth = 8.5;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(ex - 18, ey + 2);
      ctx.quadraticCurveTo(ex, ey + 9, ex + 18, ey + 2);
      ctx.stroke();
      ctx.restore();
      drawBrow(ex - 20, ey - 28, ex, ey - 34, ex + 20, ey - 28, 9);
      continue;
    }

    if (expr === "happy") {
      ctx.save();
      ctx.strokeStyle = ink;
      ctx.lineWidth = 9.5;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.arc(ex, ey + 9, 18, Math.PI * 1.15, Math.PI * 1.85, false);
      ctx.stroke();
      ctx.restore();
      drawBrow(ex - 20, ey - 28, ex, ey - 39, ex + 20, ey - 28, 9);
    } else if (expr === "shocked" || expr === "terrified") {
      const r = expr === "terrified" ? 25 : 23;
      ctx.save();
      ctx.fillStyle = scleraCol;
      ctx.strokeStyle = ink;
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.arc(ex, ey, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = pupilCol;
      ctx.beginPath();
      ctx.arc(ex + lookX * 7, ey + lookY * 6, expr === "terrified" ? 6.2 : 7.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();

      const lift = expr === "terrified" ? 12 : 8;
      if (side < 0) drawBrow(ex - 22, ey - 30 - lift, ex, ey - 42 - lift, ex + 18, ey - 34 - lift, 9);
      else drawBrow(ex - 18, ey - 34 - lift, ex, ey - 42 - lift, ex + 22, ey - 30 - lift, 9);
    } else if (expr === "crying") {
      ctx.save();
      ctx.strokeStyle = ink;
      ctx.lineWidth = 8.5;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath();
      if (side < 0) {
        ctx.moveTo(ex - 15, ey - 10);
        ctx.lineTo(ex + 10, ey);
        ctx.lineTo(ex - 15, ey + 10);
      } else {
        ctx.moveTo(ex + 15, ey - 10);
        ctx.lineTo(ex - 10, ey);
        ctx.lineTo(ex + 15, ey + 10);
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
    } else if (expr === "smug" || expr === "suspicious" || expr === "deadpan" || expr === "angry" || expr === "evil_grin") {
      const lidRatio = expr === "angry" || expr === "evil_grin" ? 0.44 : expr === "deadpan" ? 0.52 : 0.40;
      const topCut = ey - 17 + 34 * lidRatio;

      ctx.save();
      ctx.beginPath();
      ctx.rect(ex - 24, topCut, 48, 42);
      ctx.clip();
      ctx.fillStyle = scleraCol;
      ctx.strokeStyle = ink;
      ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.ellipse(ex, ey, 19, 20, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = pupilCol;
      ctx.beginPath();
      ctx.arc(ex + lookX * 6.5, ey + 2 + lookY * 5, 9.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();

      ctx.save();
      ctx.strokeStyle = ink;
      ctx.lineWidth = 7.5;
      ctx.lineCap = "round";
      const tilt = expr === "angry" || expr === "evil_grin" ? side * -5.5 : 0;
      ctx.beginPath();
      ctx.moveTo(ex - 21, topCut + tilt);
      ctx.lineTo(ex + 21, topCut - tilt);
      ctx.stroke();
      ctx.restore();

      if (expr === "angry" || expr === "evil_grin") {
        if (side < 0) drawBrow(ex - 25, ey - 31, ex - 2, ey - 22, ex + 20, ey - 13, 11.5);
        else drawBrow(ex - 20, ey - 13, ex + 2, ey - 22, ex + 25, ey - 31, 11.5);
      } else if (expr === "smug") {
        if (side < 0) drawBrow(ex - 23, ey - 24, ex, ey - 27, ex + 21, ey - 23, 10.5);
        else drawBrow(ex - 21, ey - 34, ex, ey - 45, ex + 23, ey - 33, 10.5);
      } else if (expr === "suspicious") {
        if (side < 0) drawBrow(ex - 23, ey - 19, ex, ey - 20, ex + 21, ey - 18, 11);
        else drawBrow(ex - 21, ey - 31, ex, ey - 40, ex + 23, ey - 32, 11);
      } else {
        drawBrow(ex - 21, ey - 26, ex, ey - 28, ex + 21, ey - 26, 10.5);
      }
    } else {
      // Neutral / Confused / Embarrassed
      ctx.save();
      if (faceTheme === "glow_light") {
        // Expressive glowing white oval eyes with subtle dark iris dot for silhouette characters
        ctx.fillStyle = scleraCol;
        ctx.beginPath();
        ctx.ellipse(ex + lookX * 5, ey + lookY * 4, 15.5, 20.0, 0, 0, Math.PI * 2);
        ctx.fill();
        if (opts.silhouettePupils) {
          ctx.fillStyle = "#0b0f1c";
          ctx.beginPath();
          ctx.arc(ex + lookX * 8, ey + lookY * 6, 6.2, 0, Math.PI * 2);
          ctx.fill();
        }
      } else {
        ctx.fillStyle = ink;
        ctx.beginPath();
        ctx.ellipse(ex + lookX * 5, ey + lookY * 4, 12.5, 16.5, 0, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();

      if (expr === "confused") {
        if (side < 0) drawBrow(ex - 23, ey - 26, ex, ey - 29, ex + 21, ey - 24, 10.5);
        else drawBrow(ex - 21, ey - 38, ex, ey - 50, ex + 23, ey - 38, 10.5);
      } else if (expr === "embarrassed") {
        if (side < 0) drawBrow(ex - 22, ey - 24, ex, ey - 31, ex + 20, ey - 36, 10);
        else drawBrow(ex - 20, ey - 36, ex, ey - 31, ex + 22, ey - 24, 10);
      } else {
        drawBrow(ex - 21, ey - 30, ex, ey - 36, ex + 21, ey - 30, 10.5);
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
    if (expr === "happy") {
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
    } else if (expr === "smug") {
      ctx.lineWidth = 7;
      ctx.beginPath();
      ctx.moveTo(cx - 17, mouthY + 4);
      ctx.quadraticCurveTo(cx + 4, mouthY + 11, cx + 19, mouthY - 2);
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
      ctx.lineWidth = 7;
      ctx.beginPath();
      ctx.moveTo(cx - 15, mouthY + 2);
      ctx.quadraticCurveTo(cx, mouthY + 9, cx + 15, mouthY + 2);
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
  ctx.strokeStyle = "rgba(25, 14, 8, 0.24)";
  ctx.lineWidth = 4;
  for (let i = 0; i < 32; i++) {
    const x = rng() * 512;
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.bezierCurveTo(x + (rng() - 0.5) * 45, 170, x + (rng() - 0.5) * 45, 340, x + (rng() - 0.5) * 25, 512);
    ctx.stroke();
  }
  return toTexture(c);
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

  // Subtle inked vertical paneling + top/bottom corner ambient occlusion
  ctx.strokeStyle = "rgba(16, 20, 32, 0.18)";
  ctx.lineWidth = 3;
  for (let x = 32; x < 512; x += 64) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, 512);
    ctx.stroke();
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

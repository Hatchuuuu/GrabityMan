import { drawCartoonFace } from "./face_and_textures.js";

/**
 * GrabityMan 2D Vector & 2.5D Parallax Diorama Animation Engine
 *
 * Supports ALL 5 studio 2D/2.5D character styles out of the box:
 *   - "stickman"      : Classic crisp stick figure with expressive face & accessories
 *   - "hoodie_shadow" : Warm rim-lit jet-black shadow character in crimson/custom hoodie + drawstrings + cream eyes
 *   - "chibi_comic"   : Hand-inked squishy blush-cheek Chibi Storyteller with flat cap, coat, vest & tie
 *   - "noir_shadow"   : 2D Mysterious Shadow Detective with wide-brim fedora, glowing amber slit eyes & gold buttons
 *   - "vector_2d"     : Stylized comic character with custom skin, hair & layered outfit
 */

export class Stage2D {
  constructor(container, opts = {}) {
    const format = opts.format || "9:16";
    this.width = opts.width ?? (format === "9:16" ? 1080 : 1920);
    this.height = opts.height ?? (format === "9:16" ? 1920 : 1080);

    this.canvas = document.createElement("canvas");
    this.canvas.width = this.width;
    this.canvas.height = this.height;
    this.canvas.setAttribute("data-layout-allow-overflow", "");
    this.canvas.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block;z-index:1;";
    container.appendChild(this.canvas);
    this.ctx = this.canvas.getContext("2d");

    this._faceCanvas = document.createElement("canvas");
    this._faceCanvas.width = 512;
    this._faceCanvas.height = 512;
    this._faceCtx = this._faceCanvas.getContext("2d");

    this.camera = { x: 0, y: 0, zoom: 1.0, rot: 0 };
  }

  setCamera(x = 0, y = 0, zoom = 1.0, rot = 0) {
    this.camera.x = x;
    this.camera.y = y;
    this.camera.zoom = Math.max(0.4, zoom);
    this.camera.rot = rot;
  }

  drawLayer(depth, drawFn) {
    const ctx = this.ctx;
    ctx.save();
    ctx.translate(this.width * 0.5, this.height * 0.5);
    const layerZoom = 1 + (this.camera.zoom - 1) * Math.max(0.15, depth);
    ctx.rotate(this.camera.rot * Math.min(1, depth));
    ctx.scale(layerZoom, layerZoom);
    ctx.translate(-this.camera.x * depth, -this.camera.y * depth);
    drawFn(ctx, this.width, this.height);
    ctx.restore();
  }

  drawSkyBackdrop(t, palette = { top: "#0f172a", mid: "#1e293b", bot: "#334155", moon: "#fef08a" }) {
    const ctx = this.ctx;
    const g = ctx.createLinearGradient(0, 0, 0, this.height);
    g.addColorStop(0.0, palette.top);
    g.addColorStop(0.55, palette.mid);
    g.addColorStop(1.0, palette.bot);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, this.width, this.height);

    if (palette.moon) {
      const mx = this.width * 0.78;
      const my = this.height * 0.18;
      const halo = ctx.createRadialGradient(mx, my, 18, mx, my, 240);
      halo.addColorStop(0, palette.moon);
      halo.addColorStop(0.35, "rgba(254, 240, 138, 0.25)");
      halo.addColorStop(1, "rgba(254, 240, 138, 0)");
      ctx.fillStyle = halo;
      ctx.beginPath();
      ctx.arc(mx, my, 240, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.save();
    ctx.fillStyle = "rgba(255, 255, 255, 0.08)";
    for (let i = 0; i < 6; i++) {
      const speed = 18 + (i % 3) * 11;
      const cx = ((i * 340 + t * speed) % (this.width + 420)) - 210;
      const cy = 120 + (i % 4) * 95;
      ctx.beginPath();
      ctx.ellipse(cx, cy, 130, 34, 0, 0, Math.PI * 2);
      ctx.ellipse(cx + 55, cy - 16, 82, 28, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  drawDustMotes(t, count = 28, color = "rgba(255, 238, 186, 0.45)") {
    const ctx = this.ctx;
    ctx.save();
    ctx.fillStyle = color;
    for (let i = 0; i < count; i++) {
      const x = ((i * 197.3 + Math.sin(t * 0.7 + i) * 45) % this.width + this.width) % this.width;
      const y = ((i * 131.7 - t * (16 + (i % 5) * 6)) % this.height + this.height) % this.height;
      const r = 2 + (i % 4) * 1.4;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  drawOuterSpeedlines(t, intensity = 0.75, color = "rgba(255, 255, 255, 0.35)") {
    if (intensity <= 0.01) return;
    const ctx = this.ctx;
    const cx = this.width * 0.5;
    const cy = this.height * 0.5;
    const outerR = Math.hypot(cx, cy) * 1.15;
    const innerSafeR = Math.min(this.width, this.height) * 0.44;
    ctx.save();
    ctx.strokeStyle = color;
    ctx.globalAlpha = intensity;
    for (let i = 0; i < 36; i++) {
      const ang = (i / 36) * Math.PI * 2 + Math.sin(Math.floor(t * 15) + i) * 0.03;
      const startR = innerSafeR + ((i * 47) % 90);
      ctx.lineWidth = 2 + (i % 3) * 2.5;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(ang) * startR, cy + Math.sin(ang) * startR);
      ctx.lineTo(cx + Math.cos(ang) * outerR, cy + Math.sin(ang) * outerR);
      ctx.stroke();
    }
    ctx.restore();
  }

  /**
   * Draw an articulated 2D Character with full studio styling (Hoodie Shadow, Chibi Comic, Noir Shadow, Stickman, or Vector 2D).
   */
  drawCharacter2D(opts = {}) {
    const ctx = this.ctx;
    const x = opts.x ?? 0;
    const y = opts.y ?? 260;
    const scale = opts.scale ?? 1.0;
    const facing = opts.facing ?? 1;
    const archetype = opts.archetype || "stickman";
    const pose = opts.pose || "idle";
    const t = opts.t || 0;
    const squash = opts.squash ?? 1.0;

    const isHoodieShadow = archetype === "hoodie_shadow" || archetype === "silhouette";
    const isChibi = archetype === "chibi_comic";
    const isNoir = archetype === "noir_shadow";
    const isStick = archetype === "stickman";

    const strokeCol = opts.strokeColor || (isChibi ? "#2b1b16" : isHoodieShadow || isNoir ? "#0d0e14" : "#16171d");
    const headFill =
      opts.headColor ||
      (isHoodieShadow || isNoir ? "#0c0d13" : isChibi ? "#faf6f8" : isStick ? "#ffffff" : "#f1c29b");
    const outfitCol =
      opts.bodyColor ||
      (isHoodieShadow ? "#c9382b" : isNoir ? "#1c1f2b" : isChibi ? "#4f6d7a" : "#2563eb");
    const eyeStyle =
      opts.eyeStyle ||
      (isHoodieShadow ? "cream_big" : isNoir ? "glow_slit" : isChibi ? "comic_chibi" : "standard");
    const rimColor = opts.rimColor || (isHoodieShadow ? "#f5cb86" : null);

    ctx.save();
    ctx.translate(x, y);

    // Grounded contact shadow ellipse
    ctx.fillStyle = "rgba(8, 10, 20, 0.36)";
    ctx.beginPath();
    ctx.ellipse(0, 6, 58 * scale, 14 * scale, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.scale(scale * facing * (1 / Math.sqrt(squash)), scale * squash);

    let bob = Math.sin(t * 3.0) * 3;
    let bodyTilt = 0;
    let legL = [-20, 0];
    let legR = [20, 0];
    let armL = [-46, -108];
    let armR = [46, -108];
    const sleeping = pose === "sleep";

    if (pose === "walk" || pose === "run") {
      const freq = pose === "run" ? 11.0 : 6.4;
      const stride = pose === "run" ? 54 : 38;
      const lift = pose === "run" ? 30 : 18;
      const s = Math.sin(t * freq);
      const c = Math.cos(t * freq);
      bob = -Math.abs(c) * (pose === "run" ? 16 : 9);
      bodyTilt = pose === "run" ? 0.16 : 0.06;
      legL = [s * stride, -Math.max(0, c) * lift];
      legR = [-s * stride, -Math.max(0, -c) * lift];
      armL = [-s * stride * 0.85, -105 + Math.abs(s) * 14];
      armR = [s * stride * 0.85, -105 + Math.abs(s) * 14];
    } else if (pose === "wave") {
      armR = [62 + Math.sin(t * 10) * 18, -238 + Math.cos(t * 10) * 8];
      armL = [-42, -102];
    } else if (sleeping) {
      ctx.translate(0, -34);
      ctx.rotate(-Math.PI * 0.48);
      bob = Math.sin(t * 1.6) * 2.5;
    }

    const hipY = -104 + bob;
    const shoulderY = -202 + bob;
    const headY = (isChibi ? -260 : -268) + bob;
    const headRx = isChibi ? 68 : 58;
    const headRy = isChibi ? 58 : 58;

    ctx.save();
    ctx.rotate(bodyTilt);
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    // Optional Warm Rim-Light Offset Silhouette Pass (Iconic 2D Hoodie Shadow Look!)
    if (rimColor) {
      ctx.save();
      ctx.fillStyle = rimColor;
      ctx.beginPath();
      ctx.ellipse(-7, headY, headRx + 2, headRy + 2, 0, 0, Math.PI * 2);
      ctx.fill();
      if (isHoodieShadow) {
        ctx.beginPath();
        ctx.ellipse(-34, shoulderY + 12, 34, 24, -0.3, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.beginPath();
      ctx.roundRect(-38, shoulderY - 4, 68, hipY - shoulderY + 16, 24);
      ctx.fill();
      ctx.restore();
    }

    // Legs
    ctx.strokeStyle = strokeCol;
    ctx.lineWidth = isHoodieShadow || isNoir ? 15 : 11;
    const drawLimb = (x0, y0, x2, y2, bendDir) => {
      const mx = (x0 + x2) * 0.5 + bendDir * 14;
      const my = (y0 + y2) * 0.5;
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.quadraticCurveTo(mx, my, x2, y2);
      ctx.stroke();
    };
    drawLimb(-10, hipY, legL[0], legL[1], 1);
    drawLimb(10, hipY, legR[0], legR[1], 1);

    // Layered Torso by Archetype
    if (isStick) {
      ctx.beginPath();
      ctx.moveTo(0, hipY);
      ctx.lineTo(0, shoulderY);
      ctx.stroke();
    } else if (isHoodieShadow) {
      // Bunched hood behind neck + crimson hoodie + kangaroo pocket + drawstrings!
      ctx.fillStyle = outfitCol;
      ctx.strokeStyle = strokeCol;
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.ellipse(-26, shoulderY + 12, 34, 22, -0.32, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.beginPath();
      ctx.roundRect(-32, shoulderY - 4, 64, hipY - shoulderY + 16, 24);
      ctx.fill();
      ctx.stroke();

      // Kangaroo pocket
      ctx.fillStyle = "rgba(0,0,0,0.22)";
      ctx.beginPath();
      ctx.roundRect(-20, hipY - 32, 40, 28, 8);
      ctx.fill();

      // White hoodie drawstrings
      ctx.strokeStyle = "#f8f0dc";
      ctx.lineWidth = 4.5;
      ctx.beginPath();
      ctx.moveTo(-6, shoulderY + 6); ctx.lineTo(-6, shoulderY + 42);
      ctx.moveTo(10, shoulderY + 6); ctx.lineTo(10, shoulderY + 38);
      ctx.stroke();
    } else if (isChibi) {
      // Cozy vintage coat + golden vest + white collar + tie!
      ctx.fillStyle = outfitCol;
      ctx.strokeStyle = strokeCol;
      ctx.lineWidth = 6.5;
      ctx.beginPath();
      ctx.roundRect(-34, shoulderY - 4, 68, hipY - shoulderY + 18, 22);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = opts.vestColor || "#d8a645";
      ctx.beginPath();
      ctx.moveTo(-16, shoulderY); ctx.lineTo(16, shoulderY); ctx.lineTo(22, hipY + 12); ctx.lineTo(-22, hipY + 12);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#fff9ee";
      ctx.beginPath();
      ctx.moveTo(-15, shoulderY - 2); ctx.lineTo(0, shoulderY + 24); ctx.lineTo(15, shoulderY - 2);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#5c3c2e";
      ctx.beginPath();
      ctx.moveTo(-4, shoulderY + 12); ctx.lineTo(4, shoulderY + 12); ctx.lineTo(6, hipY - 8); ctx.lineTo(0, hipY); ctx.lineTo(-6, hipY - 8);
      ctx.closePath();
      ctx.fill();
    } else if (isNoir) {
      // Long dark noir trenchcoat + glowing golden buttons & pocket chain!
      ctx.fillStyle = outfitCol;
      ctx.beginPath();
      ctx.roundRect(-36, shoulderY - 6, 72, hipY - shoulderY + 46, 20);
      ctx.fill();
      ctx.fillStyle = "#2b2f40";
      ctx.beginPath();
      ctx.roundRect(-30, shoulderY - 12, 60, 18, 9);
      ctx.fill();
      ctx.fillStyle = "#fde047";
      for (const by of [shoulderY + 24, shoulderY + 48, shoulderY + 72]) {
        for (const bx of [-10, 10]) {
          ctx.beginPath(); ctx.arc(bx, by, 3.5, 0, Math.PI * 2); ctx.fill();
        }
      }
      ctx.strokeStyle = "#facc15"; ctx.lineWidth = 2.5;
      ctx.beginPath(); ctx.moveTo(-10, shoulderY + 48); ctx.quadraticCurveTo(4, shoulderY + 66, 22, shoulderY + 64); ctx.stroke();
    } else {
      ctx.fillStyle = outfitCol;
      ctx.strokeStyle = strokeCol;
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.roundRect(-28, shoulderY - 4, 56, hipY - shoulderY + 12, 22);
      ctx.fill();
      ctx.stroke();
    }

    // Arms + Fists
    ctx.strokeStyle = isHoodieShadow ? outfitCol : strokeCol;
    ctx.lineWidth = isHoodieShadow ? 16 : isNoir ? 15 : 11;
    drawLimb(-20, shoulderY + 12, armL[0], armL[1], -0.6);
    drawLimb(20, shoulderY + 12, armR[0], armR[1], 0.6);
    if (isHoodieShadow) {
      ctx.fillStyle = "#0c0d13";
      ctx.beginPath(); ctx.arc(armL[0], armL[1], 11, 0, Math.PI * 2); ctx.arc(armR[0], armR[1], 11, 0, Math.PI * 2); ctx.fill();
    }

    if (opts.accentColor) {
      ctx.fillStyle = opts.accentColor;
      ctx.beginPath();
      ctx.roundRect(-28, shoulderY - 12, 56, 18, 9);
      ctx.fill();
    }

    // Head
    if (isChibi) {
      const hg = ctx.createRadialGradient(-16, headY - 18, 12, 0, headY, headRx);
      hg.addColorStop(0, "#ffffff");
      hg.addColorStop(0.75, "#f5eff3");
      hg.addColorStop(1, "#dcd0de");
      ctx.fillStyle = hg;
    } else {
      ctx.fillStyle = headFill;
    }
    ctx.beginPath();
    ctx.ellipse(0, headY, headRx, headRy, 0, 0, Math.PI * 2);
    ctx.fill();
    if (!isHoodieShadow && !isNoir) {
      ctx.lineWidth = 6.5;
      ctx.strokeStyle = strokeCol;
      ctx.stroke();
    }

    // Headgear for Chibi (flat cap + sideburn) or Noir (wide-brim fedora!)
    if (isChibi) {
      ctx.fillStyle = opts.hairColor || "#5c3927";
      ctx.strokeStyle = strokeCol;
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.moveTo(40, headY - 44); ctx.quadraticCurveTo(68, headY - 26, 62, headY + 6);
      ctx.lineTo(48, headY); ctx.lineTo(48, headY - 20); ctx.closePath();
      ctx.fill(); ctx.stroke();

      ctx.fillStyle = opts.hatColor || "#734f36";
      ctx.beginPath();
      ctx.moveTo(-66, headY - 28);
      ctx.quadraticCurveTo(-30, headY - 76, 30, headY - 66);
      ctx.quadraticCurveTo(62, headY - 58, 64, headY - 36);
      ctx.quadraticCurveTo(8, headY - 48, -66, headY - 28);
      ctx.closePath();
      ctx.fill(); ctx.stroke();
    } else if (isNoir) {
      ctx.fillStyle = "#262436";
      ctx.beginPath(); ctx.ellipse(0, headY - 42, 86, 12, 0, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.roundRect(-44, headY - 92, 88, 52, 18); ctx.fill();
      ctx.fillStyle = "#a62639"; ctx.fillRect(-43, headY - 52, 86, 9);
    }

    // Expressive Face + Rhubarb Lip Sync
    drawCartoonFace(this._faceCtx, 512, 512, {
      expr: sleeping ? "neutral" : opts.expr || "neutral",
      viseme: sleeping ? "X" : opts.viseme || "X",
      blink: sleeping ? 1.0 : opts.blink || 0,
      lookX: opts.lookX || 0,
      lookY: opts.lookY || 0,
      eyeStyle,
      eyeColor: opts.eyeColor,
      sweat: opts.sweat,
      blush: opts.blush,
    });
    ctx.drawImage(this._faceCanvas, -headRx * 0.96, headY - headRy * 0.96, headRx * 1.92, headRy * 1.92);

    ctx.restore();
    ctx.restore();
  }
}

import { drawCartoonFace } from "./face_and_textures.js";

/**
 * GrabityMan 2D Vector & 2.5D Parallax Diorama Animation Engine
 * Supports:
 *   - 2D Classic Stickman (crisp dark/white/neon strokes + expressive face)
 *   - 2D Shadow / Silhouette ("blackman") character (solid black/colored figure + glowing eyes)
 *   - 2D Stylized Comic Vector character (clothed torso, custom skin/hair, squash-and-stretch)
 *   - 2.5D Multi-Plane Parallax Camera (depth planes, zoom-ins, crash zooms, shake, bokeh fg)
 *   - Animated World Secondary Motion (drifting clouds, dust motes, sparks, rain, outer-border speedlines)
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

    // Reusable offscreen face canvas so 2D characters share the exact 12-expression + Rhubarb system!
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

  /**
   * Draw a 2.5D parallax depth layer:
   * depth = 0.0 (fixed sky), 0.3 (distant mountains), 0.7 (mid buildings), 1.0 (action stage), 1.35 (fg silhouette)
   */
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

  /**
   * Draw a rich atmospheric backdrop gradient + drifting animated clouds + dust motes.
   */
  drawSkyBackdrop(t, palette = { top: "#0f172a", mid: "#1e293b", bot: "#334155", moon: "#fef08a" }) {
    const ctx = this.ctx;
    const g = ctx.createLinearGradient(0, 0, 0, this.height);
    g.addColorStop(0.0, palette.top);
    g.addColorStop(0.55, palette.mid);
    g.addColorStop(1.0, palette.bot);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, this.width, this.height);

    // Soft glowing moon/sun halo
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

    // Animated drifting clouds (world is NEVER static!)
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

  /**
   * Draw floating atmospheric light dust motes or celebration particles.
   */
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

  /**
   * Outer-border comic speedlines (NEVER slice across character faces!).
   */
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
   * Draw an articulated 2D Character (Classic Stickman, Silhouette/"Blackman", or Stylized Comic Vector).
   * coords (x, y) represent the character's grounded feet position in stage space.
   */
  drawCharacter2D(opts = {}) {
    const ctx = this.ctx;
    const x = opts.x ?? 0;
    const y = opts.y ?? 260;
    const scale = opts.scale ?? 1.0;
    const facing = opts.facing ?? 1; // +1 right, -1 left
    const archetype = opts.archetype || "stickman"; // "stickman" | "silhouette" | "vector_2d"
    const pose = opts.pose || "idle"; // "idle" | "walk" | "run" | "sleep" | "wave"
    const t = opts.t || 0;
    const squash = opts.squash ?? 1.0;

    const isSilhouette = archetype === "silhouette";
    const isVector = archetype === "vector_2d";
    const strokeCol = opts.strokeColor || (isSilhouette ? "#0b0d14" : "#16171d");
    const headFill = opts.headColor || (isSilhouette ? "#0b0d14" : isVector ? "#f1c29b" : "#ffffff");
    const outfitCol = opts.bodyColor || (isSilhouette ? "#0b0d14" : "#2563eb");
    const faceTheme = opts.faceTheme || (isSilhouette ? "glow_light" : "dark_ink");

    ctx.save();
    ctx.translate(x, y);

    // Grounded contact shadow ellipse
    ctx.fillStyle = "rgba(8, 10, 20, 0.36)";
    ctx.beginPath();
    ctx.ellipse(0, 6, 56 * scale, 14 * scale, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.scale(scale * facing * (1 / Math.sqrt(squash)), scale * squash);

    // Compute limb kinematics
    let bob = Math.sin(t * 3.0) * 3;
    let bodyTilt = 0;
    let legL = [-20, 0];
    let legR = [20, 0];
    let armL = [-46, -108];
    let armR = [46, -108];
    let sleeping = pose === "sleep";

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
      // Horizontal resting pose (NEVER standing upright while asleep!)
      ctx.translate(0, -34);
      ctx.rotate(-Math.PI * 0.48);
      bob = Math.sin(t * 1.6) * 2.5;
    }

    const hipY = -104 + bob;
    const shoulderY = -202 + bob;
    const headY = -268 + bob;

    ctx.save();
    ctx.rotate(bodyTilt);
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.strokeStyle = strokeCol;
    ctx.lineWidth = isSilhouette ? 16 : 11;

    // Legs (with natural knee bend)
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

    // Torso
    if (archetype === "stickman") {
      ctx.beginPath();
      ctx.moveTo(0, hipY);
      ctx.lineTo(0, shoulderY);
      ctx.stroke();
    } else {
      ctx.fillStyle = outfitCol;
      ctx.beginPath();
      ctx.roundRect(-28, shoulderY - 4, 56, hipY - shoulderY + 12, 22);
      ctx.fill();
      if (!isSilhouette) {
        ctx.lineWidth = 6;
        ctx.stroke();
      }
      ctx.lineWidth = isSilhouette ? 16 : 11;
    }

    // Arms
    drawLimb(-18, shoulderY + 12, armL[0], armL[1], -0.6);
    drawLimb(18, shoulderY + 12, armR[0], armR[1], 0.6);

    // Optional signature scarf/accent
    if (opts.accentColor) {
      ctx.fillStyle = opts.accentColor;
      ctx.beginPath();
      ctx.roundRect(-26, shoulderY - 12, 52, 18, 9);
      ctx.fill();
    }

    // Head
    const headR = 56;
    ctx.fillStyle = headFill;
    ctx.beginPath();
    ctx.arc(0, headY, headR, 0, Math.PI * 2);
    ctx.fill();
    if (!isSilhouette) {
      ctx.lineWidth = 7;
      ctx.strokeStyle = strokeCol;
      ctx.stroke();
    }

    // Draw expressive face + Rhubarb lip-sync onto head!
    drawCartoonFace(this._faceCtx, 512, 512, {
      expr: sleeping ? "neutral" : opts.expr || "neutral",
      viseme: sleeping ? "X" : opts.viseme || "X",
      blink: sleeping ? 1.0 : opts.blink || 0,
      lookX: opts.lookX || 0,
      lookY: opts.lookY || 0,
      faceTheme,
      eyeColor: opts.eyeColor || "#ffffff",
      sweat: opts.sweat,
      blush: opts.blush,
    });
    ctx.drawImage(this._faceCanvas, -headR * 0.95, headY - headR * 0.95, headR * 1.9, headR * 1.9);

    ctx.restore();
    ctx.restore();
  }
}

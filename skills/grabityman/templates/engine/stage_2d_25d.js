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
    if (archetype === "flat_toon") return this.drawFlatToon(opts);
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

  /**
   * FLAT TOON — flat-2D stick / explainer-channel character. Stays 100% FLAT (zero gradients, zero chibi, zero 3D) in every angle.
   * VIEW / 360° TURN-AROUND:
   *   view: "front"|"three_quarter"|"side"|"back_three_quarter"|"back"|"left_back_three_quarter"|"left_side"|"left_three_quarter"
   *   OR turn: 0..360 (degrees, smoothly animatable across full 360°!)
   * POSES: idle|walk|run|wave|point|shrug|sit|think|cheer
   * MARKS: mark: "sweat|exclaim|question|heart|anger|sparkle|zzz|bulb", markT: seconds since pop-in
   * LOOK:  headShape round|square|blob|egg|bighead, outfit none(stick)|hoodie|tshirt|suit|cloak,
   *        hair none|spiky|messy|bob|long|bun|cap, headwear beanie|wizard|fedora|headphones|crown,
   *        glasses, shades, brows, blush, sweat, mustache, backpack, packColor, seat, seatColor, lineWidth, colors
   * CUSTOM: extras(ctx, info) draws unique reference features (ears, tail, antennae, cape, logo) in character space;
   *         info = { yaw, deg, c, s, ac, as, sgn, backView, sideView, hy, headW, headH, shY, hipY, ink, LW }
   */
  drawFlatToon(opts = {}) {
    const ctx = this.ctx;
    const x = opts.x ?? 0, y = opts.y ?? 260, scale = opts.scale ?? 1, facing = opts.facing ?? 1;
    const t = opts.t || 0;
    const pose = opts.pose || "idle";
    const expr = opts.expr || "neutral";
    const ink = opts.strokeColor || "#111218";
    const LW = opts.lineWidth || 7;
    const shape = opts.headShape || "round";
    const outfit = opts.outfit || "hoodie";
    const bodyCol = opts.bodyColor || "#2f6fe0";
    const skin = opts.headColor || "#ffffff";
    const hair = opts.hair || "none";
    const hairCol = opts.hairColor || "#15161c";
    const bighead = shape === "bighead";
    const stick = outfit === "none";
    const thinLimbs = stick || opts.limbStyle === "stick_thin";
    const capsuleTorso = opts.torsoShape === "capsule";
    const ambientShade = opts.ambientShade ?? false;
    const headW = shape === "square" ? 62 : bighead ? 74 : 60;
    const headH = shape === "square" ? 58 : bighead ? 70 : shape === "egg" ? 66 : 56;
    const squash = opts.squash ?? 1;

    // ---- Full 360° view / yaw math ----
    const VIEWS = {
      front: 0,
      three_quarter: 45,
      side: 90,
      back_three_quarter: 135,
      back: 180,
      left_back_three_quarter: 225,
      left_side: 270,
      left_three_quarter: 315,
    };
    let deg = opts.turn;
    if (deg === undefined) deg = VIEWS[opts.view || "front"] ?? 0;
    deg = ((deg % 360) + 360) % 360;
    const yaw = (deg * Math.PI) / 180;
    const c = Math.cos(yaw);   // +1 front, 0 side, -1 back
    const s = Math.sin(yaw);   // +1 facing right, -1 facing left
    const ac = Math.abs(c);
    const as = Math.abs(s);
    const sgn = s >= -0.0001 ? 1 : -1;
    const backView = c < -0.22;
    const sideView = ac < 0.42;
    const profileMode = as > 0.55; // 3/4, side, back-3/4 depth ordering
    const tw = 0.58 + 0.42 * ac;   // flat torso thickness factor

    ctx.save();
    ctx.translate(x, y);
    if (opts.groundShadow !== false) {
      ctx.fillStyle = "rgba(10,12,24,0.22)";
      ctx.beginPath();
      ctx.ellipse(0, 4, (50 * (0.78 + 0.22 * ac)) * scale, 10 * scale, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.scale((scale * facing) / Math.sqrt(squash), scale * squash);
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    const sitting = pose === "sit";
    let bob = Math.sin(t * 3) * (sitting ? 0.8 : 2);
    let tilt = 0;

    const hipY = (sitting ? -42 : -78) + bob;
    const shY = hipY - 64;
    const hy = shY - (bighead ? 54 : 42);

    // Shoulder & hip anchors rotate smoothly with yaw
    const shOff = stick ? 4 * ac : 24 * tw;
    const hipOff = 10 * ac;
    const lat = 40 * (0.35 + 0.65 * ac);

    let legL = [-14 * ac, 0];
    let legR = [14 * ac, 0];
    let armL = [-lat, hipY - 12];
    let armR = [lat, hipY - 12];

    if (pose === "walk" || pose === "run") {
      const freq = pose === "run" ? 11 : 6.4;
      const stride = pose === "run" ? 42 : 28;
      const lift = pose === "run" ? 22 : 12;
      const sw = Math.sin(t * freq);
      const cw = Math.cos(t * freq);
      bob = -Math.abs(cw) * (pose === "run" ? 12 : 6);
      tilt = (pose === "run" ? 0.12 : 0.04) * s;
      // Legs step smoothly in depth (front/back) and horizontally (profile)
      const legReach = stride * (0.25 + 0.75 * as);
      legL = [-hipOff + sw * legReach, -Math.max(0, cw) * lift];
      legR = [hipOff - sw * legReach, -Math.max(0, -cw) * lift];
      // Arms swing naturally WITHOUT crossing into an X across the torso
      if (profileMode) {
        const swing = stride * 0.85 * as;
        armL = [-shOff * 0.4 - sw * swing, hipY - 10 + Math.abs(sw) * 8];
        armR = [shOff * 0.4 + sw * swing, hipY - 10 + Math.abs(sw) * 8];
      } else {
        armL = [-lat - sw * 10, hipY - 12 + Math.abs(sw) * 6];
        armR = [lat + sw * 10, hipY - 12 + Math.abs(sw) * 6];
      }
    } else if (pose === "wave") {
      const waveSide = sideView ? sgn : 1;
      const wx = waveSide * (headW * 0.85 + 14) + Math.sin(t * 10) * 12;
      const wy = shY - 40 + Math.cos(t * 10) * 6;
      if (waveSide >= 0) armR = [wx, wy];
      else armL = [wx, wy];
    } else if (pose === "point") {
      const dir = as > 0.3 ? sgn : 1;
      if (dir >= 0) armR = [88 * (0.55 + 0.45 * as), shY + 10];
      else armL = [-88 * (0.55 + 0.45 * as), shY + 10];
    } else if (pose === "shrug") {
      armL = [-56 * (0.5 + 0.5 * ac), shY + 16 + Math.sin(t * 6) * 3];
      armR = [56 * (0.5 + 0.5 * ac), shY + 16 + Math.sin(t * 6) * 3];
    } else if (pose === "cheer") {
      // Wide & high outside the head so both hands visibly celebrate!
      const spreadX = Math.max(headW + 14, 74) * (0.68 + 0.32 * ac);
      armL = [-spreadX, hy - 14 + Math.sin(t * 9) * 8];
      armR = [spreadX, hy - 14 + Math.cos(t * 9) * 8];
    } else if (pose === "think") {
      // One hand rests cleanly on the chin; other hand relaxed at side
      const dir = as > 0.3 ? sgn : 1;
      if (dir >= 0) {
        armR = [dir * (20 + as * 14), hy + headH - 4];
        armL = [-lat, hipY - 8];
      } else {
        armL = [dir * (20 + as * 14), hy + headH - 4];
        armR = [lat, hipY - 8];
      }
    } else if (sitting) {
      // Hands resting naturally on lap / thighs
      const lapX = as > 0.45 ? sgn * (28 * as) : 0;
      armL = [lapX - 24 * (0.35 + 0.65 * ac), hipY + 2];
      armR = [lapX + 24 * (0.35 + 0.65 * ac), hipY + 2];
    }

    // Optional flat stool/bench when sitting (set seat: false to draw custom chair/desk)
    if (sitting && opts.seat !== false) {
      ctx.fillStyle = opts.seatColor || "#c58b4e";
      ctx.strokeStyle = ink;
      ctx.lineWidth = LW * 0.85;
      const seatW = 46 * (0.78 + 0.22 * ac);
      ctx.beginPath();
      ctx.roundRect(-seatW, hipY + 2, seatW * 2, 14, 6);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(-seatW + 12, hipY + 16);
      ctx.lineTo(-seatW + 12, -2);
      ctx.moveTo(seatW - 12, hipY + 16);
      ctx.lineTo(seatW - 12, -2);
      ctx.stroke();
    }

    ctx.rotate(tilt);

    const limb = (x0, y0, x1, y1, w, col, bendX, bendY = 0) => {
      const mx = (x0 + x1) / 2 + (bendX || 0);
      const my = (y0 + y1) / 2 + bendY;
      ctx.strokeStyle = ink;
      ctx.lineWidth = w + LW * 1.6;
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.quadraticCurveTo(mx, my, x1, y1);
      ctx.stroke();
      ctx.strokeStyle = col;
      ctx.lineWidth = w;
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.quadraticCurveTo(mx, my, x1, y1);
      ctx.stroke();
    };
    const stickLimb = (x0, y0, x1, y1, bendX, bendY = 0) => {
      ctx.strokeStyle = ink;
      ctx.lineWidth = LW + 2.5;
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.quadraticCurveTo((x0 + x1) / 2 + (bendX || 0), (y0 + y1) / 2 + bendY, x1, y1);
      ctx.stroke();
    };

    const legCol = stick ? ink : outfit === "suit" ? "#1b1f2e" : "#1d2338";
    const legW = 9;
    const shoe = (fx, fy, sideSign = 1) => {
      if (stick) return;
      if (thinLimbs) {
        // Sleek viral stick-cartoon bent foot tick (exact Ricks Clips look!)
        const toeDir = as > 0.35 ? sgn : sideSign;
        ctx.strokeStyle = ink;
        ctx.lineWidth = LW + 1.5;
        ctx.beginPath();
        ctx.moveTo(fx, fy - 3);
        ctx.lineTo(fx + 14 * toeDir, fy - 2);
        ctx.stroke();
        return;
      }
      ctx.fillStyle = "#f4f4f4";
      ctx.strokeStyle = ink;
      ctx.lineWidth = LW * 0.8;
      const toeDir = as > 0.35 ? sgn : sideSign;
      ctx.beginPath();
      ctx.ellipse(fx + 6 * toeDir, fy - 2, 15, 7.5, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    };

    // ---- Legs (front, 3/4, side, back, and sitting) ----
    const drawSingleLeg = (side, target) => {
      const ux = side * hipOff;
      if (sitting) {
        const forward = sgn * 44 * as;
        const spread = side * 16 * ac;
        const kx = ux + forward + spread * 0.45;
        const ky = hipY + 8 + 6 * ac;
        const fx = kx + sgn * 6 * as + spread * 0.15;
        const fy = -3;
        if (thinLimbs) {
          stickLimb(ux, hipY, kx, ky, 0);
          stickLimb(kx, ky, fx, fy, 0);
          shoe(fx, fy, side);
        } else {
          limb(ux, hipY, kx, ky, legW, legCol, 0);
          limb(kx, ky, fx, fy - 5, legW, legCol, 0);
          shoe(fx, fy, side);
        }
      } else {
        const kneeBend = as > 0.4 ? sgn * 4 : side * 3;
        if (thinLimbs) {
          stickLimb(ux, hipY, target[0], target[1] - 3, kneeBend);
          shoe(target[0], target[1], side);
        } else {
          limb(ux, hipY, target[0], target[1] - 6, legW, legCol, kneeBend);
          shoe(target[0], target[1], side);
        }
      }
    };

    const farSide = sgn >= 0 ? -1 : 1;
    const nearSide = -farSide;
    drawSingleLeg(farSide, farSide < 0 ? legL : legR);
    drawSingleLeg(nearSide, nearSide < 0 ? legL : legR);

    // Helper for arms + mitten/stick hands
    const sleeveCol = stick ? ink : bodyCol;
    const drawArm = (side, a) => {
      const sx = side * shOff;
      const sy = shY + 12;
      const isThinkHand = pose === "think" && ((side > 0 && sgn >= 0) || (side < 0 && sgn < 0));
      const elbowX = isThinkHand ? side * 36 : profileMode ? -sgn * 8 : side * 8;
      const elbowY = isThinkHand ? 24 : pose === "cheer" ? 18 : 6;
      if (thinLimbs) {
        stickLimb(sx, sy, a[0], a[1], elbowX, elbowY);
        // Classic round dark ink ball hand (dot fist) or white hand
        ctx.fillStyle = stick ? skin : (opts.handColor || ink);
        ctx.strokeStyle = ink;
        ctx.lineWidth = LW * 0.75;
        ctx.beginPath();
        ctx.arc(a[0], a[1], 7.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        return;
      }
      limb(sx, sy, a[0], a[1], 10, sleeveCol, elbowX, elbowY);
      ctx.fillStyle = skin;
      ctx.strokeStyle = ink;
      ctx.lineWidth = LW * 0.85;
      ctx.beginPath();
      ctx.arc(a[0], a[1], 9, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    };

    if (profileMode) drawArm(farSide, farSide < 0 ? armL : armR);

    // Backpack BEHIND torso when facing front/3-4/side, ON TOP of torso in back view!
    const drawBackpack = () => {
      if (!opts.backpack || stick) return;
      ctx.fillStyle = opts.packColor || "#d33a3a";
      ctx.strokeStyle = ink;
      ctx.lineWidth = LW * 0.85;
      if (backView) {
        const bw = 46 * (0.7 + 0.3 * ac);
        const bx = -bw / 2 - sgn * as * 10;
        ctx.strokeStyle = ink;
        ctx.lineWidth = LW * 0.9;
        ctx.beginPath();
        ctx.moveTo(bx + 8, shY + 4);
        ctx.lineTo(bx + 8, shY - 3);
        ctx.moveTo(bx + bw - 8, shY + 4);
        ctx.lineTo(bx + bw - 8, shY - 3);
        ctx.stroke();
        ctx.beginPath();
        ctx.roundRect(bx, shY + 4, bw, 52, 12);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = "rgba(0,0,0,0.16)";
        ctx.beginPath();
        ctx.roundRect(bx + 7, shY + 30, bw - 14, 18, 5);
        ctx.fill();
        ctx.stroke();
      } else if (as > 0.25) {
        const px = sgn > 0 ? -30 * tw - 18 : 30 * tw - 4;
        ctx.beginPath();
        ctx.roundRect(px, shY + 4, 22, 50, 10);
        ctx.fill();
        ctx.stroke();
      }
    };
    if (!backView) drawBackpack();

    // ---- Torso ----
    ctx.fillStyle = bodyCol;
    ctx.strokeStyle = ink;
    ctx.lineWidth = LW;
    const hw2 = 30 * tw;
    if (stick) {
      ctx.lineWidth = LW + 2.5;
      ctx.beginPath();
      ctx.moveTo(0, hipY);
      ctx.lineTo(0, shY);
      ctx.stroke();
    } else if (outfit === "cloak") {
      ctx.beginPath();
      ctx.moveTo(-hw2, shY);
      ctx.quadraticCurveTo(-52 * tw, hipY, -50 * tw, hipY + 36);
      ctx.lineTo(50 * tw, hipY + 36);
      ctx.quadraticCurveTo(52 * tw, hipY, hw2, shY);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    } else {
      const torsoRad = capsuleTorso ? hw2 * 0.96 : outfit === "suit" ? 8 : 20;
      ctx.beginPath();
      ctx.roundRect(-hw2, shY - 4, hw2 * 2, hipY - shY + 14, torsoRad);
      ctx.fill();
      if (ambientShade) {
        ctx.save();
        ctx.clip();
        ctx.fillStyle = "rgba(24, 34, 62, 0.14)";
        ctx.beginPath();
        ctx.ellipse(hw2 * 0.45, hipY + 2, hw2 * 0.95, (hipY - shY) * 0.85, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
      ctx.beginPath();
      ctx.roundRect(-hw2, shY - 4, hw2 * 2, hipY - shY + 14, torsoRad);
      ctx.stroke();
    }

    if (outfit === "hoodie") {
      ctx.fillStyle = bodyCol;
      ctx.strokeStyle = ink;
      ctx.lineWidth = LW;
      ctx.beginPath();
      ctx.ellipse(0, shY - 2, hw2, 12, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      if (!backView) {
        const dx = sgn * as * 10;
        ctx.strokeStyle = "#f6f1e6";
        ctx.lineWidth = 3.5;
        ctx.beginPath();
        ctx.moveTo(-7 * ac + dx, shY + 8);
        ctx.lineTo(-7 * ac + dx, shY + 34);
        ctx.moveTo(7 * ac + dx, shY + 8);
        ctx.lineTo(7 * ac + dx, shY + 30);
        ctx.stroke();
        ctx.strokeStyle = ink;
        ctx.lineWidth = LW * 0.7;
        ctx.fillStyle = "rgba(0,0,0,0.14)";
        ctx.beginPath();
        ctx.roundRect(-20 * tw + sgn * as * 6, hipY - 26, 40 * tw, 22, 6);
        ctx.fill();
        ctx.stroke();
      } else {
        const hxOff = -sgn * as * 6;
        ctx.fillStyle = bodyCol;
        ctx.strokeStyle = ink;
        ctx.lineWidth = LW * 0.85;
        ctx.beginPath();
        ctx.roundRect(-22 * tw + hxOff, shY - 2, 44 * tw, 26, 12);
        ctx.fill();
        ctx.stroke();
      }
    } else if (outfit === "suit") {
      if (!backView) {
        const dx = sgn * as * 10;
        ctx.fillStyle = "#ffffff";
        ctx.lineWidth = LW * 0.8;
        ctx.strokeStyle = ink;
        ctx.beginPath();
        ctx.moveTo(-9 * ac + dx, shY - 2);
        ctx.lineTo(dx, shY + 26);
        ctx.lineTo(9 * ac + dx, shY - 2);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = opts.accentColor || "#d33a3a";
        ctx.beginPath();
        ctx.moveTo(-4 * ac + dx, shY + 6);
        ctx.lineTo(4 * ac + dx, shY + 6);
        ctx.lineTo(5 * ac + dx, hipY - 14);
        ctx.lineTo(dx, hipY - 6);
        ctx.lineTo(-5 * ac + dx, hipY - 14);
        ctx.closePath();
        ctx.fill();
      } else {
        ctx.strokeStyle = ink;
        ctx.lineWidth = LW * 0.6;
        ctx.beginPath();
        ctx.moveTo(0, shY + 2);
        ctx.lineTo(0, hipY + 6);
        ctx.stroke();
      }
    }

    if (backView) drawBackpack();

    if (!profileMode) {
      drawArm(-1, armL);
      drawArm(1, armR);
    } else {
      drawArm(nearSide, nearSide < 0 ? armL : armR);
    }

    // ---- Head ----
    const headPath = () => {
      ctx.beginPath();
      if (shape === "square") ctx.roundRect(-headW, hy - headH, headW * 2, headH * 2, 16);
      else if (shape === "blob") {
        ctx.moveTo(-headW, hy + headH);
        ctx.quadraticCurveTo(-headW - 6, hy - headH * 1.5, 0, hy - headH * 1.2);
        ctx.quadraticCurveTo(headW + 6, hy - headH * 1.5, headW, hy + headH);
        ctx.closePath();
      } else {
        ctx.ellipse(0, hy, headW, headH, 0, 0, Math.PI * 2);
      }
    };

    ctx.fillStyle = hairCol;
    ctx.strokeStyle = ink;
    ctx.lineWidth = LW;
    if (hair === "long") {
      ctx.beginPath();
      ctx.roundRect(-headW - 8, hy - headH * 0.7, headW * 2 + 16, headH * 2.1, 26);
      ctx.fill();
      ctx.stroke();
    }
    if (hair === "bun") {
      const bunX = -sgn * as * (headW * 0.55) - (as < 0.25 ? 8 : 0);
      ctx.beginPath();
      ctx.arc(bunX, hy - headH - 12, 20, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
    if (outfit === "cloak") {
      ctx.fillStyle = bodyCol;
      ctx.beginPath();
      ctx.ellipse(0, hy + 4, headW + 12, headH + 12, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }

    ctx.fillStyle = outfit === "cloak" && backView ? bodyCol : skin;
    ctx.strokeStyle = ink;
    ctx.lineWidth = LW;
    headPath();
    ctx.fill();
    if (ambientShade && !(outfit === "cloak" && backView)) {
      // Subtle soft 2.5D ambient crescent shadow on bottom-right edge so 2D head blends into sunlit 3D worlds!
      ctx.save();
      headPath();
      ctx.clip();
      const sg = ctx.createRadialGradient(-headW * 0.25, hy - headH * 0.28, headW * 0.55, 0, hy, headW * 1.15);
      sg.addColorStop(0, "rgba(26, 38, 72, 0.0)");
      sg.addColorStop(0.72, "rgba(26, 38, 72, 0.0)");
      sg.addColorStop(1, "rgba(26, 38, 72, 0.22)");
      ctx.fillStyle = sg;
      ctx.fillRect(-headW - 10, hy - headH - 10, headW * 2 + 20, headH * 2 + 20);
      ctx.restore();
    }
    headPath();
    ctx.stroke();

    ctx.fillStyle = hairCol;
    ctx.strokeStyle = ink;
    ctx.lineWidth = LW;
    if (backView && hair !== "none" && hair !== "cap") {
      if (hair === "long") {
        ctx.beginPath();
        ctx.roundRect(-headW - 6, hy - headH * 0.95, headW * 2 + 12, headH * 2.25, 26);
        ctx.fill();
        ctx.stroke();
      } else {
        ctx.beginPath();
        ctx.ellipse(0, hy - headH * 0.08, headW, headH * 0.92, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    } else if (hair === "spiky" || hair === "messy") {
      ctx.beginPath();
      ctx.moveTo(-headW + 2, hy - 8);
      const n = hair === "spiky" ? 6 : 5;
      for (let i = 0; i <= n; i++) {
        const px = -headW + 4 + (i * (headW * 2 - 8)) / n;
        ctx.lineTo(px, hy - headH - (i % 2 ? 0 : 16) + (hair === "messy" ? Math.sin(i * 2) * 6 : 0));
      }
      ctx.lineTo(headW - 2, hy - 8);
      ctx.quadraticCurveTo(0, hy - headH * 0.55, -headW + 2, hy - 8);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    } else if (hair === "bob" || hair === "long") {
      ctx.beginPath();
      ctx.moveTo(-headW - 2, hy + 6);
      ctx.quadraticCurveTo(-headW, hy - headH - 14, 0, hy - headH - 8);
      ctx.quadraticCurveTo(headW, hy - headH - 14, headW + 2, hy + 6);
      ctx.quadraticCurveTo(headW * 0.4, hy - headH * 0.5, 0, hy - headH * 0.55);
      ctx.quadraticCurveTo(-headW * 0.4, hy - headH * 0.5, -headW - 2, hy + 6);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    } else if (hair === "bun") {
      ctx.beginPath();
      ctx.ellipse(0, hy - headH * 0.62, headW * 0.98, headH * 0.42, 0, Math.PI, Math.PI * 2);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    } else if (hair === "cap") {
      ctx.fillStyle = opts.hatColor || "#d33a3a";
      ctx.beginPath();
      ctx.ellipse(0, hy - headH * 0.3, headW + 2, headH * 0.78, 0, Math.PI, Math.PI * 2);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      if (!backView) {
        const brimX = sgn >= 0 ? 4 : -(headW + 30);
        ctx.beginPath();
        ctx.roundRect(brimX, hy - headH * 0.32, headW + 26, 12, 6);
        ctx.fill();
        ctx.stroke();
      } else {
        ctx.fillStyle = skin;
        ctx.beginPath();
        ctx.arc(0, hy - headH * 0.3, 16, Math.PI, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }

    if (outfit === "cloak" && !backView) {
      ctx.fillStyle = skin;
      ctx.strokeStyle = ink;
      ctx.lineWidth = LW;
      ctx.beginPath();
      ctx.ellipse(sgn * as * 14, hy + 6, Math.max(24, headW - 10 - as * 10), headH - 12, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }

    // ---- Headwear (360°-aware) ----
    const hwr = opts.headwear;
    ctx.strokeStyle = ink;
    ctx.lineWidth = LW;
    ctx.fillStyle = opts.hatColor || "#d33a3a";
    if (hwr === "beanie") {
      ctx.beginPath();
      ctx.ellipse(0, hy - headH * 0.35, headW + 3, headH * 0.7, 0, Math.PI, Math.PI * 2);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.roundRect(-headW - 3, hy - headH * 0.4, headW * 2 + 6, 14, 7);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(0, hy - headH - 10, 9, 0, Math.PI * 2);
      ctx.fillStyle = "#fff";
      ctx.fill();
      ctx.stroke();
    } else if (hwr === "wizard") {
      ctx.fillStyle = opts.hatColor || "#4b3a9e";
      ctx.beginPath();
      ctx.moveTo(-headW - 26, hy - headH * 0.55);
      ctx.quadraticCurveTo(0, hy - headH * 0.8, headW + 26, hy - headH * 0.55);
      ctx.quadraticCurveTo(0, hy - headH * 0.45, -headW - 26, hy - headH * 0.55);
      ctx.fill();
      ctx.stroke();
      const tipX = sgn * 26;
      ctx.beginPath();
      ctx.moveTo(-headW * 0.7, hy - headH * 0.62);
      ctx.quadraticCurveTo(-sgn * 8, hy - headH * 2, tipX, hy - headH * 1.9);
      ctx.quadraticCurveTo(sgn * 10, hy - headH * 1.2, headW * 0.7, hy - headH * 0.62);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    } else if (hwr === "fedora") {
      ctx.fillStyle = opts.hatColor || "#2a2433";
      ctx.beginPath();
      ctx.ellipse(0, hy - headH * 0.6, headW + 24, 11, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.roundRect(-headW * 0.7, hy - headH * 1.35, headW * 1.4, headH * 0.8, 14);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#a62639";
      ctx.fillRect(-headW * 0.7 + 3, hy - headH * 0.85, headW * 1.4 - 6, 9);
    } else if (hwr === "headphones") {
      ctx.lineWidth = LW + 3;
      ctx.beginPath();
      ctx.arc(0, hy, headW + 6, Math.PI * 1.05, Math.PI * 1.95);
      ctx.stroke();
      ctx.fillStyle = opts.hatColor || "#2f6fe0";
      ctx.lineWidth = LW * 0.8;
      if (as > 0.8) {
        ctx.beginPath();
        ctx.roundRect(-10, hy - 16, 20, 32, 9);
        ctx.fill();
        ctx.stroke();
      } else {
        for (const sd of [-1, 1]) {
          ctx.beginPath();
          ctx.roundRect(sd * (headW + 6) - 9, hy - 16, 18, 32, 8);
          ctx.fill();
          ctx.stroke();
        }
      }
    } else if (hwr === "crown") {
      ctx.fillStyle = "#f5c518";
      ctx.beginPath();
      ctx.moveTo(-34, hy - headH * 0.85);
      ctx.lineTo(-34, hy - headH * 1.45);
      ctx.lineTo(-16, hy - headH * 1.15);
      ctx.lineTo(0, hy - headH * 1.5);
      ctx.lineTo(16, hy - headH * 1.15);
      ctx.lineTo(34, hy - headH * 1.45);
      ctx.lineTo(34, hy - headH * 0.85);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    }

    // ---- Face (true front, 3/4, clean side profile, hidden in back view) ----
    if (!backView) {
      const blink = opts.blink ?? ((t % 3.4) > 3.28 ? 1 : 0);
      const eyeY = hy + (bighead ? 4 : 2) + (opts.lookY || 0) * 3;
      const ex = bighead ? 26 : 22;
      const lx = (opts.lookX || 0) * 4;
      const big = expr === "surprised" ? 8.5 : bighead ? 7.5 : 6;
      const fxOff = sgn * Math.min(1, as) * headW * 0.56 * (bighead ? 1.02 : 1);

      if (sideView) {
        const pex = sgn * headW * 0.62;
        ctx.fillStyle = ink;
        ctx.strokeStyle = ink;
        ctx.lineWidth = 5;
        if (opts.shades) {
          ctx.beginPath();
          ctx.roundRect(pex - (sgn > 0 ? 12 : 16), eyeY - 10, 28, 18, 7);
          ctx.fill();
          ctx.lineWidth = 4.5;
          ctx.beginPath();
          ctx.moveTo(pex - sgn * 10, eyeY - 4);
          ctx.lineTo(-sgn * 6, eyeY - 4);
          ctx.stroke();
        } else if (expr === "laugh") {
          ctx.beginPath();
          ctx.moveTo(pex - 7, eyeY + 2);
          ctx.quadraticCurveTo(pex, eyeY - 7, pex + 7, eyeY + 2);
          ctx.stroke();
        } else if (blink > 0.6 || expr === "sleep") {
          ctx.beginPath();
          ctx.moveTo(pex - 7, eyeY);
          ctx.quadraticCurveTo(pex, eyeY + 5, pex + 7, eyeY);
          ctx.stroke();
        } else if (expr === "smug") {
          ctx.beginPath();
          ctx.moveTo(pex - 8, eyeY - 1);
          ctx.lineTo(pex + 8, eyeY - 1);
          ctx.stroke();
          ctx.beginPath();
          ctx.arc(pex + sgn * 1, eyeY + 4, 4.5, 0, Math.PI, false);
          ctx.fill();
        } else if (opts.eyeStyle === "round_white") {
          ctx.fillStyle = "#fff";
          ctx.lineWidth = 4.5;
          ctx.beginPath();
          ctx.ellipse(pex, eyeY, 10, 14, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();
          ctx.fillStyle = ink;
          ctx.beginPath();
          ctx.arc(pex + sgn * 2, eyeY + 1, 5.5, 0, Math.PI * 2);
          ctx.fill();
        } else {
          ctx.beginPath();
          ctx.ellipse(pex, eyeY, big * 0.8, big * 1.25, 0, 0, Math.PI * 2);
          ctx.fill();
        }

        if (opts.glasses) {
          ctx.strokeStyle = ink;
          ctx.lineWidth = 4.5;
          ctx.fillStyle = "rgba(255,255,255,0.38)";
          ctx.beginPath();
          ctx.roundRect(pex - 12, eyeY - 14, 24, 28, 9);
          ctx.fill();
          ctx.stroke();
          ctx.beginPath();
          ctx.moveTo(pex - sgn * 12, eyeY - 3);
          ctx.lineTo(-sgn * 6, eyeY - 3);
          ctx.stroke();
        }

        const by = eyeY - (bighead ? 22 : 19);
        ctx.strokeStyle = ink;
        ctx.lineWidth = 5;
        ctx.beginPath();
        if (expr === "angry") {
          ctx.moveTo(pex - sgn * 10, by - 5);
          ctx.lineTo(pex + sgn * 9, by + 4);
        } else if (expr === "sad") {
          ctx.moveTo(pex - sgn * 9, by + 3);
          ctx.lineTo(pex + sgn * 9, by - 4);
        } else if (expr === "surprised") {
          ctx.moveTo(pex - 8, by - 6);
          ctx.lineTo(pex + 8, by - 6);
        } else if (expr === "smug" || opts.brows) {
          ctx.moveTo(pex - 8, by);
          ctx.lineTo(pex + 8, by);
        }
        ctx.stroke();

        const my = hy + (bighead ? 36 : 30);
        const pmx = sgn * headW * 0.66;
        const v = opts.viseme || "X";
        ctx.strokeStyle = ink;
        ctx.fillStyle = "#7a1f2b";
        ctx.lineWidth = 5;
        if (v === "D" || expr === "laugh" || v === "C" || v === "E" || v === "H" || expr === "surprised") {
          ctx.beginPath();
          ctx.ellipse(pmx, my + 2, 7, v === "D" || expr === "laugh" ? 11 : 8, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();
        } else if (v === "F" || v === "G") {
          ctx.beginPath();
          ctx.ellipse(pmx, my + 1, 5, 4.5, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();
        } else if (expr === "sad") {
          ctx.beginPath();
          ctx.moveTo(pmx - sgn * 10, my + 4);
          ctx.quadraticCurveTo(pmx, my - 3, pmx + sgn * 6, my + 3);
          ctx.stroke();
        } else if (expr === "angry") {
          ctx.beginPath();
          ctx.moveTo(pmx - sgn * 11, my + 2);
          ctx.lineTo(pmx + sgn * 6, my + 2);
          ctx.stroke();
        } else {
          ctx.beginPath();
          ctx.moveTo(pmx - sgn * 11, my);
          ctx.quadraticCurveTo(pmx - sgn * 2, my + (expr === "happy" ? 10 : 5), pmx + sgn * 7, my - 1);
          ctx.stroke();
        }
        if (opts.mustache) {
          ctx.fillStyle = hairCol;
          ctx.lineWidth = LW * 0.7;
          ctx.beginPath();
          ctx.ellipse(pmx, my - 8, 12, 6, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();
        }
      } else {
        const spread = Math.max(0.55, c);
        ctx.save();
        ctx.translate(fxOff * 0.72, 0);
        ctx.scale(spread, 1);
        ctx.fillStyle = ink;
        ctx.strokeStyle = ink;
        ctx.lineWidth = 5;
        if (opts.shades) {
          ctx.beginPath();
          ctx.roundRect(-ex - 16, eyeY - 10, 32, 20, 8);
          ctx.roundRect(ex - 16, eyeY - 10, 32, 20, 8);
          ctx.fill();
          ctx.lineWidth = 4;
          ctx.beginPath();
          ctx.moveTo(-ex + 14, eyeY - 4);
          ctx.lineTo(ex - 14, eyeY - 4);
          ctx.stroke();
        } else if (expr === "laugh") {
          ctx.beginPath();
          for (const sd of [-1, 1]) {
            ctx.moveTo(sd * ex - 9, eyeY + 3);
            ctx.quadraticCurveTo(sd * ex, eyeY - 8, sd * ex + 9, eyeY + 3);
          }
          ctx.stroke();
        } else if (blink > 0.6 || expr === "sleep") {
          ctx.beginPath();
          for (const sd of [-1, 1]) {
            ctx.moveTo(sd * ex - 9, eyeY);
            ctx.quadraticCurveTo(sd * ex, eyeY + 6, sd * ex + 9, eyeY);
          }
          ctx.stroke();
        } else if (expr === "smug") {
          ctx.beginPath();
          for (const sd of [-1, 1]) {
            ctx.moveTo(sd * ex - 9, eyeY - 1);
            ctx.lineTo(sd * ex + 9, eyeY - 1);
          }
          ctx.stroke();
          for (const sd of [-1, 1]) {
            ctx.beginPath();
            ctx.arc(sd * ex + lx, eyeY + 4, 4.5, 0, Math.PI, false);
            ctx.fill();
          }
        } else {
          for (const sd of [-1, 1]) {
            if (opts.eyeStyle === "round_white") {
              ctx.fillStyle = "#fff";
              ctx.lineWidth = 4.5;
              ctx.beginPath();
              ctx.ellipse(sd * ex, eyeY, 13, 15, 0, 0, Math.PI * 2);
              ctx.fill();
              ctx.stroke();
              ctx.fillStyle = ink;
              ctx.beginPath();
              ctx.arc(sd * ex + lx * 1.6, eyeY + 1, 6, 0, Math.PI * 2);
              ctx.fill();
            } else {
              ctx.fillStyle = ink;
              ctx.beginPath();
              ctx.ellipse(sd * ex + lx, eyeY, big * 0.85, big * 1.25, 0, 0, Math.PI * 2);
              ctx.fill();
            }
          }
        }

        if (opts.glasses) {
          ctx.strokeStyle = ink;
          ctx.lineWidth = 4.5;
          ctx.fillStyle = "rgba(255,255,255,0.35)";
          for (const sd of [-1, 1]) {
            ctx.beginPath();
            ctx.roundRect(sd * ex - 17, eyeY - 15, 34, 30, 11);
            ctx.fill();
            ctx.stroke();
          }
          ctx.beginPath();
          ctx.moveTo(-ex + 17, eyeY - 3);
          ctx.lineTo(ex - 17, eyeY - 3);
          ctx.stroke();
        }

        ctx.strokeStyle = ink;
        ctx.lineWidth = 5;
        ctx.beginPath();
        const by = eyeY - (bighead ? 24 : 21);
        if (expr === "angry") {
          ctx.moveTo(-ex - 12, by - 6);
          ctx.lineTo(-ex + 12, by + 4);
          ctx.moveTo(ex + 12, by - 6);
          ctx.lineTo(ex - 12, by + 4);
        } else if (expr === "sad") {
          ctx.moveTo(-ex - 10, by + 3);
          ctx.lineTo(-ex + 10, by - 5);
          ctx.moveTo(ex + 10, by + 3);
          ctx.lineTo(ex - 10, by - 5);
        } else if (expr === "surprised") {
          ctx.moveTo(-ex - 9, by - 6);
          ctx.lineTo(-ex + 9, by - 6);
          ctx.moveTo(ex - 9, by - 6);
          ctx.lineTo(ex + 9, by - 6);
        } else if (expr === "smug") {
          ctx.moveTo(-ex - 9, by + 1);
          ctx.lineTo(-ex + 9, by + 1);
          ctx.moveTo(ex - 9, by - 7);
          ctx.lineTo(ex + 9, by - 3);
        } else if (opts.brows) {
          ctx.moveTo(-ex - 9, by);
          ctx.lineTo(-ex + 9, by);
          ctx.moveTo(ex - 9, by);
          ctx.lineTo(ex + 9, by);
        }
        ctx.stroke();

        if (opts.blush) {
          ctx.fillStyle = "rgba(255,120,120,0.45)";
          for (const sd of [-1, 1]) {
            ctx.beginPath();
            ctx.ellipse(sd * (ex + 18), eyeY + 18, 9, 5, 0, 0, Math.PI * 2);
            ctx.fill();
          }
        }

        const my = hy + (bighead ? 38 : 32);
        const v = opts.viseme || "X";
        ctx.strokeStyle = ink;
        ctx.fillStyle = "#7a1f2b";
        ctx.lineWidth = 5;
        const openMouth = (w, h) => {
          ctx.beginPath();
          ctx.ellipse(0, my + h * 0.3, w, h, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();
        };
        if (v === "D" || expr === "laugh") {
          ctx.beginPath();
          ctx.moveTo(-17, my - 4);
          ctx.quadraticCurveTo(0, my + 26, 17, my - 4);
          ctx.closePath();
          ctx.fill();
          ctx.stroke();
        } else if (v === "C" || v === "E") openMouth(11, 10);
        else if (v === "F" || v === "G") openMouth(6, 5);
        else if (v === "B") {
          ctx.beginPath();
          ctx.moveTo(-10, my);
          ctx.lineTo(10, my + 1);
          ctx.stroke();
        } else if (v === "H") openMouth(9, 8);
        else if (expr === "surprised") openMouth(7, 9);
        else if (expr === "sad") {
          ctx.beginPath();
          ctx.moveTo(-10, my + 5);
          ctx.quadraticCurveTo(0, my - 4, 10, my + 5);
          ctx.stroke();
        } else if (expr === "angry") {
          ctx.beginPath();
          ctx.moveTo(-10, my + 3);
          ctx.lineTo(10, my + 3);
          ctx.stroke();
        } else if (expr === "smug") {
          ctx.beginPath();
          ctx.moveTo(-8, my + 2);
          ctx.quadraticCurveTo(6, my + 7, 14, my - 2);
          ctx.stroke();
        } else {
          ctx.beginPath();
          ctx.moveTo(-10, my);
          ctx.quadraticCurveTo(0, my + (expr === "happy" ? 12 : 5), 10, my);
          ctx.stroke();
        }

        if (opts.mustache) {
          ctx.fillStyle = hairCol;
          ctx.lineWidth = LW * 0.7;
          for (const sd of [-1, 1]) {
            ctx.beginPath();
            ctx.ellipse(sd * 8, my - 8, 11, 6, -sd * 0.25, 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();
          }
        }
        ctx.restore();
      }
    }

    if (opts.extras) {
      opts.extras(ctx, { yaw, deg, c, s, ac, as, sgn, backView, sideView, hy, headW, headH, shY, hipY, ink, LW });
    }
    ctx.restore();

    // Pop-in emotion marks in world space (so symbols like "?" and "Z" never mirror)
    const markType = opts.mark || (opts.sweat ? "sweat" : null);
    if (markType) {
      const mSide = opts.markSide ?? facing;
      this.drawEmotionMark(markType, x + mSide * (headW + 22) * scale, y + (hy - 12) * scale, {
        t: opts.markT ?? 0.55,
        dur: opts.markDur ?? 1.8,
        scale,
        ink,
      });
    }
  }

  /**
   * Pop-in flat ink-outlined emotion marks: sweat|exclaim|question|heart|anger|sparkle|zzz|bulb.
   * Uses easeOutBack pop-in + playful micro-wobble + clean fade-out.
   */
  drawEmotionMark(type, x, y, o = {}) {
    const ctx = this.ctx;
    const t = o.t ?? 0.55, dur = o.dur ?? 1.8, sc = o.scale ?? 1, ink = o.ink || "#111218";
    if (t < 0 || t > dur) return;
    const p = Math.min(1, t / 0.28);
    const k = 1 + 2.70158 * Math.pow(p - 1, 3) + 1.70158 * Math.pow(p - 1, 2);
    const fade = t > dur - 0.25 ? Math.max(0, (dur - t) / 0.25) : 1;
    const wob = Math.sin(t * 16) * 0.06 * (1 - p * 0.55);

    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(wob);
    ctx.scale(sc * k, sc * k);
    ctx.globalAlpha = fade;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.strokeStyle = ink;
    ctx.lineWidth = 5;

    if (type === "exclaim") {
      ctx.fillStyle = "#e5322d";
      ctx.beginPath();
      ctx.roundRect(-8, -54, 16, 42, 7);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(0, 4, 8, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    } else if (type === "question") {
      ctx.fillStyle = "#2f6fe0";
      ctx.font = "900 78px 'Arial Black', Impact, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.lineWidth = 9;
      ctx.strokeText("?", 0, -20);
      ctx.fillText("?", 0, -20);
    } else if (type === "heart") {
      ctx.fillStyle = "#ee3b63";
      ctx.beginPath();
      ctx.moveTo(0, 10);
      ctx.bezierCurveTo(-36, -16, -20, -44, 0, -24);
      ctx.bezierCurveTo(20, -44, 36, -16, 0, 10);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    } else if (type === "anger") {
      const drawVein = (col, lw) => {
        ctx.strokeStyle = col;
        ctx.lineWidth = lw;
        const g = 6, r = 18;
        const quads = [
          [-g, -r - g, -g, -g, -r - g, -g],
          [g, -r - g, g, -g, r + g, -g],
          [-g, r + g, -g, g, -r - g, g],
          [g, r + g, g, g, r + g, g],
        ];
        for (const [x1, y1, cx, cy, x2, y2] of quads) {
          ctx.beginPath();
          ctx.moveTo(x1, y1 - 18);
          ctx.quadraticCurveTo(cx, cy - 18, x2, y2 - 18);
          ctx.stroke();
        }
      };
      drawVein(ink, 12);
      drawVein("#e5322d", 6);
    } else if (type === "sparkle") {
      ctx.fillStyle = "#ffd93b";
      const star = (cx, cy, r) => {
        ctx.beginPath();
        for (let i = 0; i < 8; i++) {
          const rr = i % 2 ? r * 0.28 : r;
          const a = (i * Math.PI) / 4 - Math.PI / 2;
          if (i === 0) ctx.moveTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr);
          else ctx.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr);
        }
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      };
      star(0, -26, 22);
      star(26, -4, 12);
      star(-22, 2, 9);
    } else if (type === "zzz") {
      ctx.fillStyle = "#2f6fe0";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.lineWidth = 6;
      const lift = Math.sin(t * 5) * 4;
      ctx.font = "900 32px 'Arial Black', Impact, sans-serif";
      ctx.strokeText("Z", -16, -2 + lift);
      ctx.fillText("Z", -16, -2 + lift);
      ctx.font = "900 46px 'Arial Black', Impact, sans-serif";
      ctx.strokeText("Z", 12, -32 - lift);
      ctx.fillText("Z", 12, -32 - lift);
    } else if (type === "bulb") {
      ctx.fillStyle = "#ffd93b";
      ctx.beginPath();
      ctx.arc(0, -34, 20, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#cfd3da";
      ctx.beginPath();
      ctx.roundRect(-9, -16, 18, 14, 4);
      ctx.fill();
      ctx.stroke();
      ctx.lineWidth = 4;
      ctx.strokeStyle = "#f59e0b";
      for (let i = -2; i <= 2; i++) {
        const a = i * 0.55 - Math.PI / 2;
        ctx.beginPath();
        ctx.moveTo(Math.cos(a) * 27, -34 + Math.sin(a) * 27);
        ctx.lineTo(Math.cos(a) * 37, -34 + Math.sin(a) * 37);
        ctx.stroke();
      }
    } else {
      ctx.fillStyle = "#7dd3fc";
      ctx.lineWidth = 4;
      const drop = (dx, dy, sz) => {
        ctx.beginPath();
        ctx.moveTo(dx, dy - sz);
        ctx.quadraticCurveTo(dx + sz * 0.9, dy + sz * 0.2, dx, dy + sz * 0.8);
        ctx.quadraticCurveTo(dx - sz * 0.9, dy + sz * 0.2, dx, dy - sz);
        ctx.fill();
        ctx.stroke();
      };
      drop(0, -14 + Math.min(18, t * 12), 14);
      drop(18, -36 + Math.min(12, t * 8), 9);
    }
    ctx.restore();
  }

  /**
   * 360° Model-Sheet Turn-Around Renderer (for Reference-Image Verification!).
   * cfg.mode = "full8" (0°, 45°, 90°, 135°, 180°, 225°, 270°, 315°) or "classic5" (default: 0°–180°).
   */
  drawTurnaround(opts = {}, cfg = {}) {
    const views =
      cfg.views ||
      (cfg.mode === "full8"
        ? [0, 45, 90, 135, 180, 225, 270, 315]
        : [0, 45, 90, 135, 180]);
    const labelMap = {
      0: "0° FRONT",
      45: "45° 3/4 R",
      90: "90° SIDE R",
      135: "135° BACK R",
      180: "180° BACK",
      225: "225° BACK L",
      270: "270° SIDE L",
      315: "315° 3/4 L",
    };
    const gap = cfg.gap ?? (views.length > 5 ? 175 : 220);
    const x0 = cfg.x ?? 0;
    const y = cfg.y ?? 260;
    const start = x0 - ((views.length - 1) * gap) / 2;
    views.forEach((deg, i) => {
      this.drawFlatToon({
        ...opts,
        turn: deg,
        x: start + i * gap,
        y,
        scale: cfg.scale ?? opts.scale ?? 1,
        pose: cfg.pose || opts.pose || "idle",
      });
      if (cfg.labels) {
        const ctx = this.ctx;
        ctx.save();
        ctx.fillStyle = "#111218";
        ctx.font = "700 17px Arial, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText(labelMap[deg] || `${deg}°`, start + i * gap, y + 34);
        ctx.restore();
      }
    });
  }
}

/** One-line presets: drawCharacter2D({ archetype: "flat_toon", ...FLAT_PRESETS.nerd, x, y, t }) */
export const FLAT_PRESETS = {
  stickman:  { headShape: "round", outfit: "none" },
  roundHead: { headShape: "round", outfit: "hoodie", bodyColor: "#2f6fe0" },
  blob:      { headShape: "blob", outfit: "none" },
  squareHead:{ headShape: "square", outfit: "hoodie", bodyColor: "#d33a3a", brows: true },
  bigHead:   { headShape: "bighead", outfit: "hoodie", bodyColor: "#2f9e55", eyeStyle: "round_white" },
  coolGuy:   { headShape: "round", outfit: "suit", bodyColor: "#1c2236", shades: true, expr: "smug" },
  girl:      { headShape: "round", outfit: "tshirt", bodyColor: "#f08aa6", hair: "long", blush: true },
  hooded:    { headShape: "round", outfit: "cloak", bodyColor: "#2a2447", expr: "smug" },
  nerd:      { headShape: "egg", outfit: "tshirt", bodyColor: "#e8e2d0", glasses: true, hair: "bob", brows: true },
  elder:     { headShape: "egg", outfit: "suit", bodyColor: "#6b4f3a", mustache: true, brows: true, hairColor: "#b9b9b9" },
  wizard:    { headShape: "round", outfit: "cloak", bodyColor: "#4b3a9e", headwear: "wizard", hatColor: "#4b3a9e" },
  detective: { headShape: "round", outfit: "suit", bodyColor: "#6b4a2f", headwear: "fedora", expr: "smug" },
  gamer:     { headShape: "round", outfit: "hoodie", bodyColor: "#7c4dff", headwear: "headphones", hatColor: "#222222" },
  king:      { headShape: "round", outfit: "cloak", bodyColor: "#b3202a", headwear: "crown", mustache: true, hairColor: "#3a2a1a" },
  beanie:    { headShape: "round", outfit: "hoodie", bodyColor: "#f2b632", headwear: "beanie", hatColor: "#d33a3a" },
};

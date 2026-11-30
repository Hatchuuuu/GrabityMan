import * as THREE from "./three.module.js";
import { drawCartoonFace, makePaintedHairTexture } from "./face_and_textures.js";
import { buildContactShadow } from "./stage_core.js";

export const INK_COLOR = 0x16171d;

/**
 * Welded smooth vertex-normal BackSide outline (uniform thickness, zero corner gaps).
 */
export function buildSmoothOutlineGeometry(srcGeo, thickness = 0.013) {
  const geo = srcGeo.clone();
  const pos = geo.attributes.position;
  if (!geo.attributes.normal) geo.computeVertexNormals();
  const nAttr = geo.attributes.normal;

  const accum = new Map();
  const keyOf = (i) =>
    `${Math.round(pos.getX(i) * 2000)},${Math.round(pos.getY(i) * 2000)},${Math.round(pos.getZ(i) * 2000)}`;

  for (let i = 0; i < pos.count; i++) {
    const k = keyOf(i);
    let entry = accum.get(k);
    if (!entry) {
      entry = [0, 0, 0];
      accum.set(k, entry);
    }
    entry[0] += nAttr.getX(i);
    entry[1] += nAttr.getY(i);
    entry[2] += nAttr.getZ(i);
  }

  for (let i = 0; i < pos.count; i++) {
    const entry = accum.get(keyOf(i));
    const len = Math.hypot(entry[0], entry[1], entry[2]) || 1;
    pos.setXYZ(
      i,
      pos.getX(i) + (entry[0] / len) * thickness,
      pos.getY(i) + (entry[1] / len) * thickness,
      pos.getZ(i) + (entry[2] / len) * thickness
    );
  }
  pos.needsUpdate = true;
  return geo;
}

export function addSmoothOutline(mesh, thickness = 0.013, color = INK_COLOR) {
  const outline = new THREE.Mesh(
    buildSmoothOutlineGeometry(mesh.geometry, thickness),
    new THREE.MeshBasicMaterial({ color, side: THREE.BackSide })
  );
  outline.userData = { noInk: true };
  mesh.add(outline);
  return outline;
}

export function makeRoundedBoxGeo(w, h, d, radius = 0.018, bevel = 0.009) {
  const r = Math.min(radius, w * 0.42, h * 0.42);
  const hw = w * 0.5;
  const hh = h * 0.5;
  const shape = new THREE.Shape();
  shape.moveTo(-hw + r, -hh);
  shape.lineTo(hw - r, -hh);
  shape.quadraticCurveTo(hw, -hh, hw, -hh + r);
  shape.lineTo(hw, hh - r);
  shape.quadraticCurveTo(hw, hh, hw - r, hh);
  shape.lineTo(-hw + r, hh);
  shape.quadraticCurveTo(-hw, hh, -hw, hh - r);
  shape.lineTo(-hw, -hh + r);
  shape.quadraticCurveTo(-hw, -hh, -hw + r, -hh);

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: Math.max(0.002, d - bevel * 2),
    bevelEnabled: true,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 4,
    curveSegments: 10,
  });
  geo.center();
  return geo;
}

function makeCharacterMat(color, opts = {}) {
  if (opts.organic) {
    return new THREE.MeshPhysicalMaterial({
      color,
      map: opts.map || null,
      roughness: opts.roughness ?? 0.68,
      metalness: opts.metalness ?? 0.0,
      sheen: opts.sheen ?? 0.48,
      sheenRoughness: opts.sheenRoughness ?? 0.62,
      sheenColor: new THREE.Color(opts.sheenColor ?? 0xffdfb8),
      clearcoat: opts.clearcoat ?? 0.06,
      envMapIntensity: opts.envMapIntensity ?? 0.52,
      emissive: opts.emissive ?? 0x000000,
      emissiveIntensity: opts.emissiveIntensity ?? 0.0,
    });
  }
  return new THREE.MeshStandardMaterial({
    color,
    map: opts.map || null,
    roughness: opts.roughness ?? 0.90,
    metalness: opts.metalness ?? 0.0,
    emissive: opts.emissive ?? 0x000000,
    emissiveIntensity: opts.emissiveIntensity ?? 0.0,
    envMapIntensity: opts.envMapIntensity ?? 0.0,
  });
}

/**
 * Parallel-transport (Bishop frame) curved tubular limb (zero knee/elbow twist!).
 * Supports both thin stick limbs (radius 0.022) and tapered organic sleeves.
 */
export class ArticulatedLimb {
  constructor(opts = {}) {
    this.rStart = opts.rStart ?? opts.radius ?? 0.023;
    this.rMid = opts.rMid ?? opts.radius ?? 0.023;
    this.rEnd = opts.rEnd ?? opts.radius ?? 0.023;
    this.segLen = opts.organic ? 18 : 14;
    this.segRad = opts.organic ? 14 : 9;
    this.group = new THREE.Group();

    const vertCount = (this.segLen + 1) * (this.segRad + 1);
    this.positions = new Float32Array(vertCount * 3);
    const indices = [];
    for (let i = 0; i < this.segLen; i++) {
      for (let j = 0; j < this.segRad; j++) {
        const a = i * (this.segRad + 1) + j;
        const b = a + this.segRad + 1;
        const c = a + 1;
        const d = b + 1;
        indices.push(a, b, c, c, b, d);
      }
    }
    this.geo = new THREE.BufferGeometry();
    this.posAttr = new THREE.BufferAttribute(this.positions, 3);
    this.geo.setAttribute("position", this.posAttr);
    this.geo.setIndex(indices);

    this.mat = makeCharacterMat(opts.color ?? INK_COLOR, {
      organic: !!opts.organic,
      roughness: opts.organic ? 0.72 : 0.88,
      emissive: opts.emissive ?? 0x000000,
      emissiveIntensity: opts.emissiveIntensity ?? 0.0,
    });
    this.tube = new THREE.Mesh(this.geo, this.mat);
    this.tube.castShadow = true;
    this.group.add(this.tube);

    this._p = new THREE.Vector3();
    this._t = new THREE.Vector3();
    this._tPrev = new THREE.Vector3();
    this._n = new THREE.Vector3();
    this._b = new THREE.Vector3();
    this._quat = new THREE.Quaternion();
    this._up = new THREE.Vector3(0, 1, 0);
    this._alt = new THREE.Vector3(1, 0, 0);
    this._curve = new THREE.CatmullRomCurve3(
      [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()],
      false,
      "catmullrom",
      0.40
    );

    this.endType = opts.endType || "none";
    if (this.endType === "shoe") {
      this.endCap = new THREE.Group();
      const shoeGeo = new THREE.CapsuleGeometry(opts.organic ? 0.030 : 0.022, 0.068, 6, 12);
      shoeGeo.rotateX(Math.PI * 0.5);
      shoeGeo.scale(1.05, 0.65, 1.0);
      const shoeMesh = new THREE.Mesh(shoeGeo, makeCharacterMat(opts.shoeColor ?? opts.color ?? INK_COLOR, { organic: !!opts.organic, roughness: 0.82 }));
      shoeMesh.position.set(0, -0.008, 0.032);
      shoeMesh.castShadow = true;
      this.endCap.add(shoeMesh);
      this.group.add(this.endCap);
    } else if (this.endType === "hand") {
      this.endCap = new THREE.Group();
      const handGeo = new THREE.SphereGeometry(opts.handRadius || (opts.organic ? 0.044 : 0.036), 12, 10);
      handGeo.scale(0.95, 1.12, 0.78);
      const handMesh = new THREE.Mesh(handGeo, makeCharacterMat(opts.handColor ?? opts.color ?? INK_COLOR, { organic: !!opts.organic, roughness: 0.78 }));
      handMesh.castShadow = true;
      this.endCap.add(handMesh);
      this.group.add(this.endCap);
    }
  }

  setPoints(p0, pJoint, p2, endEuler = null) {
    this._curve.points[0].copy(p0);
    this._curve.points[1].copy(pJoint);
    this._curve.points[2].copy(p2);

    const pos = this.positions;
    let idx = 0;
    for (let i = 0; i <= this.segLen; i++) {
      const s = i / this.segLen;
      const rad =
        s < 0.5
          ? this.rStart + (this.rMid - this.rStart) * (s * 2)
          : this.rMid + (this.rEnd - this.rMid) * ((s - 0.5) * 2);
      this._curve.getPoint(s, this._p);
      this._curve.getTangent(s, this._t);
      if (this._t.lengthSq() < 1e-6) this._t.set(0, -1, 0);
      this._t.normalize();

      if (i === 0) {
        const ref = Math.abs(this._t.x) > 0.9 ? this._up : this._alt;
        this._b.crossVectors(this._t, ref).normalize();
        this._n.crossVectors(this._b, this._t).normalize();
      } else {
        this._quat.setFromUnitVectors(this._tPrev, this._t);
        this._n.applyQuaternion(this._quat).normalize();
        this._b.crossVectors(this._t, this._n).normalize();
      }
      this._tPrev.copy(this._t);

      for (let j = 0; j <= this.segRad; j++) {
        const ang = (j / this.segRad) * Math.PI * 2;
        const ca = Math.cos(ang) * rad;
        const sa = Math.sin(ang) * rad;
        pos[idx++] = this._p.x + this._n.x * ca + this._b.x * sa;
        pos[idx++] = this._p.y + this._n.y * ca + this._b.y * sa;
        pos[idx++] = this._p.z + this._n.z * ca + this._b.z * sa;
      }
    }
    this.posAttr.needsUpdate = true;
    this.geo.computeVertexNormals();

    if (this.endCap) {
      this.endCap.position.copy(p2);
      if (endEuler) this.endCap.rotation.set(endEuler[0], endEuler[1], endEuler[2]);
      else this.endCap.rotation.set(0, 0, 0);
    }
  }
}

/**
 * GrabityMan Modular Character Builder — NEVER locks users to one character look!
 *
 * Supported archetypes:
 *   - "stickman"    : Classic clean stick figure (custom color, line weight, optional hat/scarf)
 *   - "silhouette"  : Sleek solid shadow / "blackman" figure with luminous white/colored eyes & signature accent
 *   - "noodle_3d"   : Stylized clothed cartoon noodle-limb character (any skin tone, hair, outfit, ink outline)
 *   - "organic_3d"  : Warm Pixar/animated-film MeshPhysicalMaterial character (zero black outer shell)
 */
export class GrabityCharacter {
  constructor(opts = {}) {
    this.archetype = opts.archetype || "stickman";
    const isOrganic = this.archetype === "organic_3d";
    const isStick = this.archetype === "stickman";
    const isSilhouette = this.archetype === "silhouette";

    this.faceTheme = opts.faceTheme || (isSilhouette ? "glow_light" : "dark_ink");
    this.eyeColor = opts.eyeColor || "#ffffff";
    this.inkColor = opts.inkColor || (this.faceTheme === "glow_light" ? "#f8fafc" : "#16171d");
    this.silhouettePupils = opts.silhouettePupils ?? false;

    this.root = new THREE.Group();
    this.bodyPivot = new THREE.Group();
    this.bodyPivot.position.set(0, 0.78, 0);
    this.root.add(this.bodyPivot);

    // Grounded contact shadow disc right under feet
    this.contactShadow = buildContactShadow(0.42, 0.34, 0.48);
    this.root.add(this.contactShadow);

    const bodyColor =
      opts.bodyColor ??
      (isSilhouette ? 0x11131b : isStick ? 0x16171d : 0x2f5da8);
    const headColor =
      opts.headColor ??
      (isSilhouette ? 0x11131b : isStick ? 0xf8fafc : 0xe8b896);
    const limbColor =
      opts.limbColor ??
      (isSilhouette ? 0x11131b : isStick ? 0x16171d : isOrganic ? bodyColor : INK_COLOR);
    const handColor = opts.handColor ?? (isOrganic ? headColor : limbColor);
    const shoeColor = opts.shoeColor ?? (isSilhouette ? 0x11131b : 0x1c1f28);
    const useOutline = opts.outline !== undefined ? opts.outline : !isOrganic && !isSilhouette;

    // 1. Torso
    if (isStick) {
      const spineGeo = new THREE.CylinderGeometry(0.028, 0.028, 0.68, 12);
      this.torsoMesh = new THREE.Mesh(spineGeo, makeCharacterMat(bodyColor, { roughness: 0.85 }));
      this.torsoMesh.position.y = 0.34;
      this.torsoMesh.castShadow = true;
      this.bodyPivot.add(this.torsoMesh);
    } else {
      const torsoPts = [
        new THREE.Vector2(0.01, 0.0),
        new THREE.Vector2(isOrganic ? 0.14 : 0.125, 0.03),
        new THREE.Vector2(isOrganic ? 0.185 : 0.165, 0.24),
        new THREE.Vector2(isOrganic ? 0.195 : 0.172, 0.50),
        new THREE.Vector2(isOrganic ? 0.145 : 0.135, 0.64),
        new THREE.Vector2(0.055, 0.69),
        new THREE.Vector2(0.01, 0.70),
      ];
      const torsoGeo = new THREE.LatheGeometry(torsoPts, 28);
      torsoGeo.scale(1.0, 1.0, isOrganic ? 0.84 : 0.76);
      this.torsoMesh = new THREE.Mesh(
        torsoGeo,
        makeCharacterMat(bodyColor, {
          organic: isOrganic,
          roughness: isSilhouette ? 0.94 : isOrganic ? 0.72 : 0.88,
        })
      );
      this.torsoMesh.castShadow = true;
      this.torsoMesh.receiveShadow = true;
      if (useOutline) addSmoothOutline(this.torsoMesh, 0.013, INK_COLOR);
      this.bodyPivot.add(this.torsoMesh);

      // Optional accent scarf / collar / tie / belt for instant visual richness
      if (opts.accentColor) {
        const scarf = new THREE.Mesh(
          new THREE.TorusGeometry(0.115, 0.032, 10, 24),
          makeCharacterMat(opts.accentColor, { organic: isOrganic, roughness: 0.72 })
        );
        scarf.rotation.x = Math.PI * 0.5;
        scarf.position.set(0, 0.665, 0.01);
        scarf.castShadow = true;
        if (useOutline) addSmoothOutline(scarf, 0.008, INK_COLOR);
        this.bodyPivot.add(scarf);
      }
      if (opts.beltColor) {
        const belt = new THREE.Mesh(
          new THREE.CylinderGeometry(0.168, 0.168, 0.055, 24),
          makeCharacterMat(opts.beltColor, { organic: isOrganic, roughness: 0.65 })
        );
        belt.scale.set(1.0, 1.0, isOrganic ? 0.86 : 0.79);
        belt.position.y = 0.19;
        this.bodyPivot.add(belt);
      }
    }

    // 2. Head & Curved Expressive Face Canvas
    this.headGroup = new THREE.Group();
    this.headGroup.position.set(0, 0.925, 0);
    this.bodyPivot.add(this.headGroup);

    const headRadius = opts.headRadius ?? (isStick ? 0.215 : 0.228);
    const headGeo = new THREE.SphereGeometry(headRadius, 36, 26);
    headGeo.scale(1.0, 1.06, 0.94);
    this.headMesh = new THREE.Mesh(
      headGeo,
      makeCharacterMat(headColor, {
        organic: isOrganic,
        roughness: isSilhouette ? 0.94 : isOrganic ? 0.54 : 0.90,
        sheen: isOrganic ? 0.42 : 0.0,
      })
    );
    this.headMesh.castShadow = true;
    this.headMesh.receiveShadow = true;
    if (useOutline || (isStick && opts.outline !== false)) addSmoothOutline(this.headMesh, 0.013, INK_COLOR);
    this.headGroup.add(this.headMesh);

    this.faceCanvas = document.createElement("canvas");
    this.faceCanvas.width = 512;
    this.faceCanvas.height = 512;
    this.faceCtx = this.faceCanvas.getContext("2d");
    this.faceTex = new THREE.CanvasTexture(this.faceCanvas);
    this.faceTex.colorSpace = THREE.SRGBColorSpace;

    const faceGeo = new THREE.SphereGeometry(
      headRadius + 0.004,
      28,
      20,
      Math.PI * 0.27,
      Math.PI * 0.46,
      Math.PI * 0.20,
      Math.PI * 0.60
    );
    faceGeo.scale(1.0, 1.06, 0.94);
    const faceMat = new THREE.MeshBasicMaterial({
      map: this.faceTex,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
    });
    this.facePatch = new THREE.Mesh(faceGeo, faceMat);
    this.facePatch.userData = { noInk: true };
    this.headGroup.add(this.facePatch);

    // Optional Hair / Hat
    if (opts.hairStyle === "swept" || opts.hairColor) {
      const hHex = opts.hairColor || "#2c1e16";
      const hairTex = makePaintedHairTexture(hHex, hHex, "#5c4234");
      const hairMat = makeCharacterMat(0xffffff, {
        map: hairTex,
        organic: isOrganic,
        roughness: isOrganic ? 0.46 : 0.86,
        clearcoat: isOrganic ? 0.20 : 0.0,
      });
      const capGeo = new THREE.SphereGeometry(headRadius + 0.015, 32, 22, 0, Math.PI * 2, 0, Math.PI * 0.48);
      capGeo.scale(1.01, 1.06, 0.97);
      const hairCap = new THREE.Mesh(capGeo, hairMat);
      hairCap.rotation.x = -0.15;
      hairCap.position.y = 0.012;
      hairCap.castShadow = true;
      if (useOutline) addSmoothOutline(hairCap, 0.009, INK_COLOR);
      this.headGroup.add(hairCap);
    }

    // 3. Articulated Limbs
    const limbOpts = isOrganic
      ? { organic: true, rStart: 0.052, rMid: 0.042, rEnd: 0.034, color: limbColor }
      : { organic: false, radius: isSilhouette ? 0.034 : 0.023, color: limbColor };

    this.leftArm = new ArticulatedLimb({ ...limbOpts, endType: "hand", handColor });
    this.rightArm = new ArticulatedLimb({ ...limbOpts, endType: "hand", handColor });
    this.leftLeg = new ArticulatedLimb({ ...limbOpts, endType: "shoe", shoeColor, rStart: isOrganic ? 0.058 : limbOpts.radius, rEnd: isOrganic ? 0.038 : limbOpts.radius });
    this.rightLeg = new ArticulatedLimb({ ...limbOpts, endType: "shoe", shoeColor, rStart: isOrganic ? 0.058 : limbOpts.radius, rEnd: isOrganic ? 0.038 : limbOpts.radius });
    this.bodyPivot.add(this.leftArm.group, this.rightArm.group, this.leftLeg.group, this.rightLeg.group);

    this.heldPropRight = null;
    this.heldPropLeft = null;
    this._lastFaceKey = "";
    this.updateFace({ expr: "neutral", viseme: "X", blink: 0 });
    this.poseIdle(0);
  }

  attachProp(handSide, mesh, offset = [0, 0, 0], rot = [0, 0, 0]) {
    const holder = (handSide === "left" ? this.leftArm : this.rightArm).endCap;
    if (!holder) return;
    mesh.position.set(offset[0], offset[1], offset[2]);
    mesh.rotation.set(rot[0], rot[1], rot[2]);
    holder.add(mesh);
    if (handSide === "left") this.heldPropLeft = mesh;
    else this.heldPropRight = mesh;
  }

  // Physical Consistency Gate 1: Body facing ALWAYS matches velocity vector (zero moonwalking)
  faceDirection(dx, dz) {
    if (dx * dx + dz * dz > 1e-6) this.root.rotation.y = Math.atan2(dx, dz);
  }

  // Physical Consistency Gate 2: Clamped natural head yaw (zero 180-deg owl-neck twists)
  lookHeadAtWorldTarget(target, maxYaw = 0.65) {
    const dx = target.x - this.root.position.x;
    const dz = target.z - this.root.position.z;
    if (dx * dx + dz * dz < 1e-6) return;
    let relYaw = Math.atan2(dx, dz) - this.root.rotation.y;
    while (relYaw > Math.PI) relYaw -= Math.PI * 2;
    while (relYaw < -Math.PI) relYaw += Math.PI * 2;
    this.headGroup.rotation.y = Math.max(-maxYaw, Math.min(maxYaw, relYaw));
  }

  // Physical Consistency Gate 3: True 3D world-space prop aiming
  aimPropAtWorldTarget(handSide, worldTarget) {
    const prop = handSide === "left" ? this.heldPropLeft : this.heldPropRight;
    if (!prop) return;
    this.root.updateMatrixWorld(true);
    prop.lookAt(worldTarget);
  }

  updateFace(opts = {}) {
    const lx = (opts.lookX || 0).toFixed(2);
    const ly = (opts.lookY || 0).toFixed(2);
    const key = `${opts.expr || "neutral"}|${opts.viseme || "X"}|${opts.blink > 0.45 ? 1 : 0}|${lx}|${ly}|${!!opts.sweat}|${!!opts.blush}`;
    if (key === this._lastFaceKey) return;
    this._lastFaceKey = key;
    drawCartoonFace(this.faceCtx, 512, 512, {
      ...opts,
      faceTheme: this.faceTheme,
      eyeColor: this.eyeColor,
      inkColor: this.inkColor,
      silhouettePupils: this.silhouettePupils,
    });
    this.faceTex.needsUpdate = true;
  }

  setSquash(sqY = 1.0) {
    const s = Math.max(0.84, Math.min(1.16, sqY));
    const xz = 1 / Math.sqrt(s);
    this.bodyPivot.scale.set(xz, s, xz);
  }

  setLimbs(p) {
    this.leftArm.setPoints(p.la0, p.laC, p.la2, p.laRot);
    this.rightArm.setPoints(p.ra0, p.raC, p.ra2, p.raRot);
    this.leftLeg.setPoints(p.ll0, p.llC, p.ll2, p.llRot);
    this.rightLeg.setPoints(p.rl0, p.rlC, p.rl2, p.rlRot);
  }

  poseIdle(t, sway = 1.0) {
    const bob = Math.sin(t * 2.8) * 0.012 * sway;
    this.bodyPivot.position.set(0, 0.78 + bob, 0);
    this.bodyPivot.rotation.set(0, 0, 0);
    this.headGroup.rotation.set(Math.sin(t * 2.1) * 0.025 * sway, 0, Math.sin(t * 1.4) * 0.02 * sway);
    this.setLimbs({
      la0: new THREE.Vector3(-0.155, 0.59, 0),
      laC: new THREE.Vector3(-0.245, 0.31, -0.04),
      la2: new THREE.Vector3(-0.22, 0.06, 0.05),
      ra0: new THREE.Vector3(0.155, 0.59, 0),
      raC: new THREE.Vector3(0.245, 0.31, -0.04),
      ra2: new THREE.Vector3(0.22, 0.06, 0.05),
      ll0: new THREE.Vector3(-0.082, 0, 0),
      llC: new THREE.Vector3(-0.095, -0.38, 0.03),
      ll2: new THREE.Vector3(-0.092, -0.762 - bob, 0),
      rl0: new THREE.Vector3(0.082, 0, 0),
      rlC: new THREE.Vector3(0.095, -0.38, 0.03),
      rl2: new THREE.Vector3(0.092, -0.762 - bob, 0),
    });
  }

  poseWalk(t, freq = 6.2, holdingPropRight = false) {
    const phase = t * freq;
    const s = Math.sin(phase);
    const c = Math.cos(phase);
    const strideZ = 0.26;
    const stepUpL = Math.max(0, c) * 0.11;
    const stepUpR = Math.max(0, -c) * 0.11;
    const bob = Math.abs(c) * 0.038;
    const swayX = s * 0.022;

    this.bodyPivot.position.set(swayX, 0.78 + bob, 0);
    this.bodyPivot.rotation.set(0.05, s * 0.04, -s * 0.025);
    this.headGroup.rotation.set(-0.03 + Math.abs(c) * 0.03, -s * 0.03, s * 0.03);

    const lKneeZ = s * strideZ * 0.58 + Math.max(0, c) * 0.16 + 0.04;
    const rKneeZ = -s * strideZ * 0.58 + Math.max(0, -c) * 0.16 + 0.04;
    const ra = holdingPropRight
      ? {
          ra0: new THREE.Vector3(0.155, 0.59, 0),
          raC: new THREE.Vector3(0.25, 0.37, 0.14),
          ra2: new THREE.Vector3(0.20, 0.44, 0.34),
          raRot: [0.04, 0, 0],
        }
      : {
          ra0: new THREE.Vector3(0.155, 0.59, 0),
          raC: new THREE.Vector3(0.24, 0.32, s * 0.10 - 0.04),
          ra2: new THREE.Vector3(0.22, 0.09 + Math.max(0, s) * 0.06, s * 0.22),
        };

    this.setLimbs({
      la0: new THREE.Vector3(-0.155, 0.59, 0),
      laC: new THREE.Vector3(-0.24, 0.32, -s * 0.10 - 0.04),
      la2: new THREE.Vector3(-0.22, 0.09 + Math.max(0, -s) * 0.06, -s * 0.22),
      ...ra,
      ll0: new THREE.Vector3(-0.082, 0, 0),
      llC: new THREE.Vector3(-0.092, -0.37 + stepUpL * 0.45, lKneeZ),
      ll2: new THREE.Vector3(-0.090, -0.762 - bob + stepUpL, s * strideZ),
      llRot: [-s * 0.25 + stepUpL * 1.2, 0, 0],
      rl0: new THREE.Vector3(0.082, 0, 0),
      rlC: new THREE.Vector3(0.092, -0.37 + stepUpR * 0.45, rKneeZ),
      rl2: new THREE.Vector3(0.090, -0.762 - bob + stepUpR, -s * strideZ),
      rlRot: [s * 0.25 + stepUpR * 1.2, 0, 0],
    });
  }

  /**
   * Physical Consistency Gate 4: Mandatory Sleeping / Resting Pose Continuity.
   * NEVER leaves sleeping characters standing upright with eyes open!
   */
  poseSleep(t, style = "lying") {
    const breath = Math.sin(t * 1.6) * 0.018;
    this.updateFace({ expr: "neutral", viseme: "X", blink: 1.0 });
    if (style === "lying") {
      this.bodyPivot.position.set(0, 0.24 + breath, 0);
      this.bodyPivot.rotation.set(-Math.PI * 0.48, 0, 0);
      this.headGroup.rotation.set(0.14, 0.12, 0.08);
      this.setLimbs({
        la0: new THREE.Vector3(-0.155, 0.59, 0),
        laC: new THREE.Vector3(-0.24, 0.34, 0.04),
        la2: new THREE.Vector3(-0.18, 0.12, 0.10),
        ra0: new THREE.Vector3(0.155, 0.59, 0),
        raC: new THREE.Vector3(0.26, 0.42, 0.05),
        ra2: new THREE.Vector3(0.16, 0.20, 0.12),
        ll0: new THREE.Vector3(-0.082, 0, 0),
        llC: new THREE.Vector3(-0.10, -0.36, 0.06),
        ll2: new THREE.Vector3(-0.10, -0.74, 0.02),
        rl0: new THREE.Vector3(0.082, 0, 0),
        rlC: new THREE.Vector3(0.11, -0.34, 0.12),
        rl2: new THREE.Vector3(0.10, -0.72, 0.04),
      });
    } else {
      // Slumped / hunched sitting doze-off
      this.bodyPivot.position.set(0, 0.54 + breath, 0);
      this.bodyPivot.rotation.set(0.28, 0, 0.06);
      this.headGroup.rotation.set(0.52 + breath * 1.4, 0, 0.10);
      this.setLimbs({
        la0: new THREE.Vector3(-0.155, 0.59, 0),
        laC: new THREE.Vector3(-0.24, 0.26, 0.12),
        la2: new THREE.Vector3(-0.18, -0.02, 0.18),
        ra0: new THREE.Vector3(0.155, 0.59, 0),
        raC: new THREE.Vector3(0.24, 0.26, 0.12),
        ra2: new THREE.Vector3(0.18, -0.02, 0.18),
        ll0: new THREE.Vector3(-0.082, 0, 0),
        llC: new THREE.Vector3(-0.11, -0.06, 0.34),
        ll2: new THREE.Vector3(-0.11, -0.52, 0.38),
        rl0: new THREE.Vector3(0.082, 0, 0),
        rlC: new THREE.Vector3(0.11, -0.06, 0.34),
        rl2: new THREE.Vector3(0.11, -0.52, 0.38),
      });
    }
  }
}

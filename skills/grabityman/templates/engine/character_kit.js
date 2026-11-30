import * as THREE from "./three.module.js";
import { drawCartoonFace, makePaintedHairTexture, makeSoftFabricTexture } from "./face_and_textures.js";
import { buildContactShadow } from "./stage_core.js";

export const INK_COLOR = 0x16171d;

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
      sheen: opts.sheen ?? 0.50,
      sheenRoughness: opts.sheenRoughness ?? 0.62,
      sheenColor: new THREE.Color(opts.sheenColor ?? 0xffdfb8),
      clearcoat: opts.clearcoat ?? 0.06,
      clearcoatRoughness: opts.clearcoatRoughness ?? 0.55,
      envMapIntensity: opts.envMapIntensity ?? 0.54,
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
 * Ready-made Glowing Lantern Jar Prop (casts REAL warm amber bounce onto Noir coat & surroundings!).
 */
export function buildLanternJarProp(opts = {}) {
  const glowHex = opts.glowColor ?? 0xffd166;
  const g = new THREE.Group();
  const jar = new THREE.Mesh(
    new THREE.CylinderGeometry(0.088, 0.095, 0.22, 18),
    new THREE.MeshPhysicalMaterial({
      color: 0xfff8dc,
      emissive: glowHex,
      emissiveIntensity: 1.55,
      roughness: 0.18,
      transparent: true,
      opacity: 0.92,
    })
  );
  const lid = new THREE.Mesh(
    new THREE.CylinderGeometry(0.068, 0.072, 0.046, 16),
    makeCharacterMat(0xd99626, { organic: true, metalness: 0.65, roughness: 0.30 })
  );
  lid.position.y = 0.132;
  const core = new THREE.Mesh(
    new THREE.SphereGeometry(0.044, 14, 12),
    new THREE.MeshBasicMaterial({ color: 0xffffff })
  );
  core.position.y = -0.01;
  g.add(jar, lid, core);
  if (opts.withLight !== false) {
    const pt = new THREE.PointLight(glowHex, opts.lightIntensity ?? 3.6, 5.5, 1.8);
    pt.position.set(0, 0, 0.06);
    g.add(pt);
  }
  return g;
}

/**
 * Ready-made Glowing Handheld Gadget / Scanner Prop (casts cool cyan bounce onto 3D character face!).
 */
export function buildGlowGadgetProp(opts = {}) {
  const glowHex = opts.glowColor ?? 0x38bdf8;
  const g = new THREE.Group();
  const body = new THREE.Mesh(
    makeRoundedBoxGeo(0.14, 0.20, 0.032, 0.024, 0.008),
    makeCharacterMat(0x0ea5e9, { organic: true, roughness: 0.36, clearcoat: 0.4 })
  );
  const screen = new THREE.Mesh(
    new THREE.PlaneGeometry(0.105, 0.125),
    new THREE.MeshBasicMaterial({ color: glowHex })
  );
  screen.position.set(0, 0.015, 0.019);
  g.add(body, screen);
  if (opts.withLight !== false) {
    const pt = new THREE.PointLight(glowHex, opts.lightIntensity ?? 2.8, 3.8, 1.8);
    pt.position.set(0, 0.05, 0.14);
    g.add(pt);
  }
  return g;
}

/**
 * Parallel-transport (Bishop frame) curved tubular limb (zero knee/elbow twist!).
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
      const shoeMesh = new THREE.Mesh(
        shoeGeo,
        makeCharacterMat(opts.shoeColor ?? opts.color ?? INK_COLOR, { organic: !!opts.organic, roughness: 0.82 })
      );
      shoeMesh.position.set(0, -0.008, 0.032);
      shoeMesh.castShadow = true;
      this.endCap.add(shoeMesh);
      this.group.add(this.endCap);
    } else if (this.endType === "hand") {
      this.endCap = new THREE.Group();
      const handGeo = new THREE.SphereGeometry(opts.handRadius || (opts.organic ? 0.044 : 0.036), 12, 10);
      handGeo.scale(0.95, 1.12, 0.78);
      const handMesh = new THREE.Mesh(
        handGeo,
        makeCharacterMat(opts.handColor ?? opts.color ?? INK_COLOR, { organic: !!opts.organic, roughness: 0.78 })
      );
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
 * GrabityMan Studio 3D Character Kit — Full support for ALL 4 flagship aesthetics + custom builds!
 *
 * Archetypes:
 *   - "stickman"     : Pure clean 3D stickman (custom color/accessories)
 *   - "silhouette"   : Shadow / "Blackman" or Noir Detective (glowing amber slit eyes OR cream eyes,
 *                      fedora hat, trenchcoat w/ glowing gold buttons & pocket chain, or crimson hoodie!)
 *   - "noodle_3d"    : Stylized cartoon noodle-limb character (any skin tone, welded ink outline)
 *   - "organic_3d"   : Warm animated-film MeshPhysicalMaterial character (puffer jacket + scarf,
 *                      zip hoodie + drawstrings + backpack straps, silky bob/swept hair, satin skin)
 *
 * Outfits: "auto" | "stick" | "trenchcoat" | "puffer_jacket" | "zip_hoodie" | "hoodie_shadow" | "classic_suit"
 * Headgear: "none" | "fedora" | "flat_cap" | "hair_bob" | "hair_swept" | "peaked_cap"
 * EyeStyle: "standard" | "cream_big" | "glow_slit" | "comic_chibi"
 */
export class GrabityCharacter {
  constructor(opts = {}) {
    this.archetype = opts.archetype || "stickman";
    const isOrganic = this.archetype === "organic_3d";
    const isStick = this.archetype === "stickman";
    const isSilhouette = this.archetype === "silhouette";

    this.outfit =
      opts.outfit ||
      (isStick ? "stick" : isSilhouette ? "trenchcoat" : isOrganic ? "puffer_jacket" : "hoodie_shadow");
    this.headgear =
      opts.headgear ||
      (isSilhouette && this.outfit === "trenchcoat"
        ? "fedora"
        : isOrganic
        ? "hair_swept"
        : "none");

    this.eyeStyle = opts.eyeStyle || (isSilhouette ? (this.outfit === "trenchcoat" ? "glow_slit" : "cream_big") : "standard");
    this.faceTheme = opts.faceTheme || (isSilhouette ? "glow_light" : "dark_ink");
    this.eyeColor = opts.eyeColor || (this.eyeStyle === "glow_slit" ? "#fde047" : this.eyeStyle === "cream_big" ? "#fce9b8" : "#ffffff");
    this.inkColor = opts.inkColor || undefined;
    this.filmEyes = opts.filmEyes ?? isOrganic;
    this.silhouettePupils = opts.silhouettePupils ?? false;

    this.root = new THREE.Group();
    this.bodyPivot = new THREE.Group();
    this.bodyPivot.position.set(0, 0.78, 0);
    this.root.add(this.bodyPivot);

    this.contactShadow = buildContactShadow(0.42, 0.34, 0.48);
    this.root.add(this.contactShadow);

    const bodyColor =
      opts.bodyColor ??
      (isSilhouette
        ? this.outfit === "hoodie_shadow" ? 0xc9382b : 0x1a1c26
        : isStick
        ? 0x16171d
        : this.outfit === "puffer_jacket"
        ? 0x1b998b
        : this.outfit === "zip_hoodie"
        ? 0xe3552b
        : 0x2f5da8);
    const headColor =
      opts.headColor ??
      (isSilhouette ? 0x13151d : isStick ? 0xf8fafc : isOrganic ? 0xf7e3d4 : 0xe8b896);
    const limbColor =
      opts.limbColor ??
      (isSilhouette ? (this.outfit === "hoodie_shadow" ? bodyColor : 0x1c1e28) : isStick ? 0x16171d : isOrganic ? bodyColor : INK_COLOR);
    const handColor = opts.handColor ?? (isSilhouette && this.outfit === "trenchcoat" ? 0x8b6844 : isOrganic ? headColor : 0x13151d);
    const shoeColor = opts.shoeColor ?? 0x161822;
    const useOutline = opts.outline !== undefined ? opts.outline : !isOrganic && !(isSilhouette && this.outfit === "trenchcoat");

    // 1. Layered 3D Torso & Outfit Builder
    if (this.outfit === "stick") {
      const spineGeo = new THREE.CylinderGeometry(0.028, 0.028, 0.68, 12);
      this.torsoMesh = new THREE.Mesh(spineGeo, makeCharacterMat(bodyColor, { roughness: 0.85 }));
      this.torsoMesh.position.y = 0.34;
      this.torsoMesh.castShadow = true;
      this.bodyPivot.add(this.torsoMesh);
    } else {
      const isLongCoat = this.outfit === "trenchcoat";
      const torsoPts = isLongCoat
        ? [
            new THREE.Vector2(0.01, -0.32),
            new THREE.Vector2(0.245, -0.30),
            new THREE.Vector2(0.215, 0.05),
            new THREE.Vector2(0.195, 0.46),
            new THREE.Vector2(0.155, 0.64),
            new THREE.Vector2(0.06, 0.69),
            new THREE.Vector2(0.01, 0.70),
          ]
        : [
            new THREE.Vector2(0.01, 0.0),
            new THREE.Vector2(isOrganic ? 0.15 : 0.128, 0.03),
            new THREE.Vector2(isOrganic ? 0.195 : 0.168, 0.24),
            new THREE.Vector2(isOrganic ? 0.205 : 0.175, 0.50),
            new THREE.Vector2(isOrganic ? 0.155 : 0.138, 0.64),
            new THREE.Vector2(0.058, 0.69),
            new THREE.Vector2(0.01, 0.70),
          ];
      const torsoGeo = new THREE.LatheGeometry(torsoPts, 30);
      torsoGeo.scale(1.0, 1.0, isOrganic || isLongCoat ? 0.86 : 0.78);
      const bodyHexStr = "#" + new THREE.Color(bodyColor).getHexString();
      const fabricTex = isOrganic ? makeSoftFabricTexture(bodyHexStr, "#0c1420") : null;
      this.torsoMesh = new THREE.Mesh(
        torsoGeo,
        makeCharacterMat(bodyColor, {
          organic: isOrganic || isLongCoat,
          map: fabricTex,
          roughness: isLongCoat ? 0.86 : isOrganic ? 0.72 : 0.88,
        })
      );
      this.torsoMesh.castShadow = true;
      this.torsoMesh.receiveShadow = true;
      if (useOutline) addSmoothOutline(this.torsoMesh, 0.013, INK_COLOR);
      this.bodyPivot.add(this.torsoMesh);

      this._buildOutfitDetails({ isOrganic, isLongCoat, bodyColor, useOutline, opts });
    }

    // 2. Head & Curved Expressive Face Canvas
    this.headGroup = new THREE.Group();
    this.headGroup.position.set(0, 0.928, 0);
    this.bodyPivot.add(this.headGroup);

    const headRadius = opts.headRadius ?? (isStick ? 0.215 : 0.232);
    const headGeo = new THREE.SphereGeometry(headRadius, 36, 26);
    headGeo.scale(1.0, 1.06, 0.94);
    this.headMesh = new THREE.Mesh(
      headGeo,
      makeCharacterMat(headColor, {
        organic: isOrganic || (isSilhouette && this.outfit === "trenchcoat"),
        roughness: isSilhouette ? 0.88 : isOrganic ? 0.52 : 0.90,
        sheen: isOrganic ? 0.42 : 0.15,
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
      headRadius + 0.0045,
      28,
      20,
      Math.PI * 0.26,
      Math.PI * 0.48,
      Math.PI * 0.28,
      Math.PI * 0.54
    );
    faceGeo.scale(1.0, 1.06, 0.94);
    // Boost color > 1.0 for glowing slit eyes so Dual-Scale Soft Bloom catches them cleanly!
    const faceMat = new THREE.MeshBasicMaterial({
      map: this.faceTex,
      color: this.eyeStyle === "glow_slit" ? new THREE.Color(1.5, 1.45, 1.15) : 0xffffff,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
    });
    this.facePatch = new THREE.Mesh(faceGeo, faceMat);
    this.facePatch.userData = { noInk: true };
    this.headGroup.add(this.facePatch);

    // 3. Modeled 3D Headgear & Silky Sculpted Hair
    this._buildHeadgear({ headRadius, isOrganic, useOutline, opts });

    // 4. Articulated Limbs
    const limbOpts =
      isOrganic || (isSilhouette && this.outfit === "trenchcoat")
        ? { organic: true, rStart: 0.052, rMid: 0.042, rEnd: 0.034, color: limbColor }
        : { organic: false, radius: isSilhouette ? 0.036 : 0.023, color: limbColor };

    this.leftArm = new ArticulatedLimb({ ...limbOpts, endType: "hand", handColor });
    this.rightArm = new ArticulatedLimb({ ...limbOpts, endType: "hand", handColor });
    this.leftLeg = new ArticulatedLimb({
      ...limbOpts,
      color: isOrganic ? opts.pantsColor ?? 0x263145 : limbColor,
      endType: "shoe",
      shoeColor,
      rStart: isOrganic ? 0.058 : limbOpts.radius,
      rEnd: isOrganic ? 0.038 : limbOpts.radius,
    });
    this.rightLeg = new ArticulatedLimb({
      ...limbOpts,
      color: isOrganic ? opts.pantsColor ?? 0x263145 : limbColor,
      endType: "shoe",
      shoeColor,
      rStart: isOrganic ? 0.058 : limbOpts.radius,
      rEnd: isOrganic ? 0.038 : limbOpts.radius,
    });
    this.bodyPivot.add(this.leftArm.group, this.rightArm.group, this.leftLeg.group, this.rightLeg.group);

    this.heldPropRight = null;
    this.heldPropLeft = null;
    this._lastFaceKey = "";
    this.updateFace({ expr: "neutral", viseme: "X", blink: 0 });
    this.poseIdle(0);
  }

  _buildOutfitDetails({ isOrganic, bodyColor, useOutline, opts }) {
    if (this.outfit === "trenchcoat") {
      // Puffy dark collar
      const collar = new THREE.Mesh(
        new THREE.TorusGeometry(0.132, 0.042, 12, 26),
        makeCharacterMat(opts.collarColor ?? 0x272a38, { organic: true, roughness: 0.82 })
      );
      collar.rotation.x = Math.PI * 0.5;
      collar.position.set(0, 0.655, 0.01);
      this.bodyPivot.add(collar);

      // Glowing gold double-breasted buttons + pocket-watch chain (Image 3 signature!)
      const goldGlowMat = new THREE.MeshStandardMaterial({
        color: 0xfde047,
        emissive: 0xfacc15,
        emissiveIntensity: 1.45,
        roughness: 0.25,
        metalness: 0.6,
      });
      for (const y of [0.46, 0.30, 0.14]) {
        for (const x of [-0.068, 0.068]) {
          const btn = new THREE.Mesh(new THREE.SphereGeometry(0.015, 10, 8), goldGlowMat);
          btn.position.set(x, y, 0.172);
          this.bodyPivot.add(btn);
        }
      }
      const chainCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(-0.068, 0.30, 0.174),
        new THREE.Vector3(0.015, 0.21, 0.186),
        new THREE.Vector3(0.115, 0.20, 0.165),
      ]);
      const chain = new THREE.Mesh(new THREE.TubeGeometry(chainCurve, 16, 0.007, 8, false), goldGlowMat);
      this.bodyPivot.add(chain);
    } else if (this.outfit === "puffer_jacket") {
      // Quilted horizontal puffer jacket ribs + plush golden scarf with hanging tail (Image 4!)
      const ribMat = makeCharacterMat(bodyColor, { organic: true, roughness: 0.68 });
      for (const [ry, rad] of [[0.46, 0.194], [0.30, 0.192], [0.14, 0.176]]) {
        const rib = new THREE.Mesh(new THREE.TorusGeometry(rad, 0.022, 10, 28), ribMat);
        rib.rotation.x = Math.PI * 0.5;
        rib.scale.set(1.0, 0.86, 1.0);
        rib.position.y = ry;
        this.bodyPivot.add(rib);
      }
      const scarfMat = makeCharacterMat(opts.accentColor ?? 0xfacc15, { organic: true, roughness: 0.72, sheen: 0.65 });
      const scarf = new THREE.Mesh(new THREE.TorusGeometry(0.132, 0.044, 12, 26), scarfMat);
      scarf.rotation.x = Math.PI * 0.5;
      scarf.position.set(0, 0.655, 0.015);
      scarf.castShadow = true;
      const tail = new THREE.Mesh(makeRoundedBoxGeo(0.072, 0.25, 0.032, 0.016, 0.008), scarfMat);
      tail.position.set(0.065, 0.49, 0.185);
      tail.rotation.z = 0.06;
      this.bodyPivot.add(scarf, tail);
    } else if (this.outfit === "zip_hoodie" || this.outfit === "hoodie_shadow") {
      // Plush hoodie neck collar + bunched back hood
      const hoodCollar = new THREE.Mesh(
        new THREE.TorusGeometry(0.128, 0.042, 12, 24),
        makeCharacterMat(bodyColor, { organic: isOrganic, roughness: 0.76 })
      );
      hoodCollar.rotation.x = Math.PI * 0.5;
      hoodCollar.position.set(0, 0.655, -0.01);
      if (useOutline) addSmoothOutline(hoodCollar, 0.008, INK_COLOR);
      this.bodyPivot.add(hoodCollar);

      // White hoodie drawstrings with metallic aglets
      const cordMat = makeCharacterMat(0xfff7e8, { organic: isOrganic, roughness: 0.7 });
      for (const sx of [-0.042, 0.042]) {
        const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.22, 8), cordMat);
        cord.position.set(sx, 0.51, 0.168);
        this.bodyPivot.add(cord);
      }

      if (this.outfit === "zip_hoodie") {
        // Metallic zipper line + pull tab + brown backpack straps (Image 4 Orange Hoodie!)
        const zipMat = makeCharacterMat(0x9a3412, { organic: true, roughness: 0.55 });
        const zipLine = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.56, 0.016), zipMat);
        zipLine.position.set(0, 0.34, 0.172);
        const pull = new THREE.Mesh(
          makeRoundedBoxGeo(0.026, 0.048, 0.018, 0.006, 0.004),
          makeCharacterMat(0xfbbf24, { organic: true, metalness: 0.8, roughness: 0.25 })
        );
        pull.position.set(0, 0.55, 0.184);
        this.bodyPivot.add(zipLine, pull);

        if (opts.backpackStraps !== false) {
          const strapMat = makeCharacterMat(0x7c4527, { organic: true, roughness: 0.78 });
          for (const sx of [-0.115, 0.115]) {
            const strap = new THREE.Mesh(makeRoundedBoxGeo(0.036, 0.56, 0.024, 0.008, 0.005), strapMat);
            strap.position.set(sx, 0.34, 0.155);
            strap.rotation.z = sx < 0 ? 0.06 : -0.06;
            this.bodyPivot.add(strap);
          }
        }
      }
    } else if (opts.accentColor) {
      const scarf = new THREE.Mesh(
        new THREE.TorusGeometry(0.118, 0.034, 10, 24),
        makeCharacterMat(opts.accentColor, { organic: isOrganic, roughness: 0.72 })
      );
      scarf.rotation.x = Math.PI * 0.5;
      scarf.position.set(0, 0.665, 0.01);
      if (useOutline) addSmoothOutline(scarf, 0.008, INK_COLOR);
      this.bodyPivot.add(scarf);
    }
  }

  _buildHeadgear({ headRadius, isOrganic, useOutline, opts }) {
    if (this.headgear === "fedora") {
      // Wide-brim Noir Detective Fedora with crimson ribbon band (Image 3!)
      const hatG = new THREE.Group();
      hatG.position.set(0, headRadius * 0.74, 0);
      const hatMat = makeCharacterMat(opts.hatColor ?? 0x262436, { organic: true, roughness: 0.84 });
      const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.43, 0.024, 32), hatMat);
      brim.scale.set(1.0, 1.0, 0.94);
      const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.225, 0.21, 28), hatMat);
      crown.position.y = 0.11;
      const ribbon = new THREE.Mesh(
        new THREE.CylinderGeometry(0.224, 0.226, 0.044, 28),
        makeCharacterMat(opts.ribbonColor ?? 0xa62639, { organic: true, roughness: 0.72 })
      );
      ribbon.position.y = 0.034;
      hatG.add(brim, crown, ribbon);
      this.headGroup.add(hatG);
    } else if (this.headgear === "flat_cap") {
      const capG = new THREE.Group();
      capG.position.set(0, headRadius * 0.68, 0.01);
      capG.rotation.x = -0.10;
      const capMat = makeCharacterMat(opts.hatColor ?? 0x734f36, { organic: isOrganic, roughness: 0.85 });
      const dome = new THREE.Mesh(new THREE.SphereGeometry(headRadius * 1.06, 26, 18, 0, Math.PI * 2, 0, Math.PI * 0.45), capMat);
      dome.scale.set(1.05, 0.65, 1.15);
      const visor = new THREE.Mesh(new THREE.CylinderGeometry(0.21, 0.21, 0.022, 22, 1, false, -0.8, 1.6), capMat);
      visor.position.set(0, 0.02, 0.12);
      visor.rotation.x = 0.16;
      if (useOutline) addSmoothOutline(dome, 0.009, INK_COLOR);
      capG.add(dome, visor);
      this.headGroup.add(capG);
    } else if (this.headgear === "hair_bob" || this.headgear === "hair_swept") {
      const baseHex = opts.hairColor || (this.headgear === "hair_bob" ? "#7e3faf" : "#6b4027");
      const hiHex = opts.hairHighlight || (this.headgear === "hair_bob" ? "#a855f7" : "#9c623d");
      const hairTex = makePaintedHairTexture(baseHex, baseHex, hiHex);
      const hairMat = makeCharacterMat(0xffffff, {
        map: hairTex,
        organic: isOrganic,
        roughness: isOrganic ? 0.44 : 0.84,
        clearcoat: isOrganic ? 0.22 : 0.0,
        sheen: isOrganic ? 0.52 : 0.0,
      });
      // Main silky skull-hugging hair dome (tilted slightly back so forehead & eyes stay 100% clear!)
      const capGeo = new THREE.SphereGeometry(headRadius + 0.017, 34, 24, 0, Math.PI * 2, 0, Math.PI * 0.48);
      capGeo.scale(1.02, 1.06, 0.98);
      const cap = new THREE.Mesh(capGeo, hairMat);
      cap.rotation.x = -0.26;
      cap.position.y = 0.022;
      cap.castShadow = true;
      if (useOutline) addSmoothOutline(cap, 0.009, INK_COLOR);
      this.headGroup.add(cap);

      // Soft front bangs perched cleanly above eyebrows
      const bangGeo = new THREE.SphereGeometry(0.112, 22, 16);
      bangGeo.scale(1.45, 0.42, 0.82);
      const bL = new THREE.Mesh(bangGeo, hairMat);
      bL.position.set(-0.072, 0.190, 0.118);
      bL.rotation.set(0.28, 0.22, 0.22);
      const bR = new THREE.Mesh(bangGeo, hairMat);
      bR.scale.set(0.84, 0.84, 0.84);
      bR.position.set(0.088, 0.192, 0.104);
      bR.rotation.set(0.24, -0.26, -0.26);
      this.headGroup.add(bL, bR);

      if (this.headgear === "hair_bob") {
        // Chin-length soft sculpted side locks + back bob (exact Image 4 purple hair!)
        for (const sx of [-1, 1]) {
          const lock = new THREE.Mesh(new THREE.CapsuleGeometry(0.056, 0.20, 8, 14), hairMat);
          lock.position.set(sx * 0.215, -0.02, -0.02);
          lock.rotation.z = sx * -0.08;
          lock.castShadow = true;
          this.headGroup.add(lock);
        }
        const backBob = new THREE.Mesh(new THREE.SphereGeometry(headRadius + 0.014, 24, 18), hairMat);
        backBob.scale.set(0.98, 0.88, 0.65);
        backBob.position.set(0, -0.05, -0.10);
        this.headGroup.add(backBob);
      }
    }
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

  faceDirection(dx, dz) {
    if (dx * dx + dz * dz > 1e-6) this.root.rotation.y = Math.atan2(dx, dz);
  }

  lookHeadAtWorldTarget(target, maxYaw = 0.65) {
    const dx = target.x - this.root.position.x;
    const dz = target.z - this.root.position.z;
    if (dx * dx + dz * dz < 1e-6) return;
    let relYaw = Math.atan2(dx, dz) - this.root.rotation.y;
    while (relYaw > Math.PI) relYaw -= Math.PI * 2;
    while (relYaw < -Math.PI) relYaw += Math.PI * 2;
    this.headGroup.rotation.y = Math.max(-maxYaw, Math.min(maxYaw, relYaw));
  }

  aimPropAtWorldTarget(handSide, worldTarget) {
    const prop = handSide === "left" ? this.heldPropLeft : this.heldPropRight;
    if (!prop) return;
    this.root.updateMatrixWorld(true);
    prop.lookAt(worldTarget);
  }

  updateFace(opts = {}) {
    const lx = (opts.lookX || 0).toFixed(2);
    const ly = (opts.lookY || 0).toFixed(2);
    const key = `${opts.expr || "neutral"}|${opts.viseme || "X"}|${opts.blink > 0.45 ? 1 : 0}|${lx}|${ly}|${!!opts.sweat}|${!!opts.blush}|${this.eyeStyle}`;
    if (key === this._lastFaceKey) return;
    this._lastFaceKey = key;
    drawCartoonFace(this.faceCtx, 512, 512, {
      ...opts,
      eyeStyle: this.eyeStyle,
      faceTheme: this.faceTheme,
      eyeColor: this.eyeColor,
      inkColor: this.inkColor,
      filmEyes: this.filmEyes,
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

  poseIdle(t, sway = 1.0, holdingPropRight = false) {
    const bob = Math.sin(t * 2.8) * 0.012 * sway;
    this.bodyPivot.position.set(0, 0.78 + bob, 0);
    this.bodyPivot.rotation.set(0, 0, 0);
    this.headGroup.rotation.set(Math.sin(t * 2.1) * 0.025 * sway, 0, Math.sin(t * 1.4) * 0.02 * sway);
    const ra = holdingPropRight
      ? { ra0: new THREE.Vector3(0.16, 0.58, 0), raC: new THREE.Vector3(0.28, 0.38, 0.14), ra2: new THREE.Vector3(0.24, 0.44, 0.30) }
      : { ra0: new THREE.Vector3(0.16, 0.58, 0), raC: new THREE.Vector3(0.25, 0.31, -0.04), ra2: new THREE.Vector3(0.22, 0.06, 0.05) };
    this.setLimbs({
      la0: new THREE.Vector3(-0.16, 0.58, 0),
      laC: new THREE.Vector3(-0.25, 0.31, -0.04),
      la2: new THREE.Vector3(-0.22, 0.06, 0.05),
      ...ra,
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
      ? { ra0: new THREE.Vector3(0.16, 0.58, 0), raC: new THREE.Vector3(0.26, 0.37, 0.14), ra2: new THREE.Vector3(0.22, 0.44, 0.34), raRot: [0.04, 0, 0] }
      : { ra0: new THREE.Vector3(0.16, 0.58, 0), raC: new THREE.Vector3(0.24, 0.32, s * 0.10 - 0.04), ra2: new THREE.Vector3(0.22, 0.09 + Math.max(0, s) * 0.06, s * 0.22) };

    this.setLimbs({
      la0: new THREE.Vector3(-0.16, 0.58, 0),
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

  poseSleep(t, style = "lying") {
    const breath = Math.sin(t * 1.6) * 0.018;
    this.updateFace({ expr: "neutral", viseme: "X", blink: 1.0 });
    if (style === "lying") {
      this.bodyPivot.position.set(0, 0.24 + breath, 0);
      this.bodyPivot.rotation.set(-Math.PI * 0.48, 0, 0);
      this.headGroup.rotation.set(0.14, 0.12, 0.08);
      this.setLimbs({
        la0: new THREE.Vector3(-0.16, 0.58, 0), laC: new THREE.Vector3(-0.24, 0.34, 0.04), la2: new THREE.Vector3(-0.18, 0.12, 0.10),
        ra0: new THREE.Vector3(0.16, 0.58, 0), raC: new THREE.Vector3(0.26, 0.42, 0.05), ra2: new THREE.Vector3(0.16, 0.20, 0.12),
        ll0: new THREE.Vector3(-0.082, 0, 0), llC: new THREE.Vector3(-0.10, -0.36, 0.06), ll2: new THREE.Vector3(-0.10, -0.74, 0.02),
        rl0: new THREE.Vector3(0.082, 0, 0), rlC: new THREE.Vector3(0.11, -0.34, 0.12), rl2: new THREE.Vector3(0.10, -0.72, 0.04),
      });
    } else {
      this.bodyPivot.position.set(0, 0.54 + breath, 0);
      this.bodyPivot.rotation.set(0.28, 0, 0.06);
      this.headGroup.rotation.set(0.52 + breath * 1.4, 0, 0.10);
      this.setLimbs({
        la0: new THREE.Vector3(-0.16, 0.58, 0), laC: new THREE.Vector3(-0.24, 0.26, 0.12), la2: new THREE.Vector3(-0.18, -0.02, 0.18),
        ra0: new THREE.Vector3(0.16, 0.58, 0), raC: new THREE.Vector3(0.24, 0.26, 0.12), ra2: new THREE.Vector3(0.18, -0.02, 0.18),
        ll0: new THREE.Vector3(-0.082, 0, 0), llC: new THREE.Vector3(-0.11, -0.06, 0.34), ll2: new THREE.Vector3(-0.11, -0.52, 0.38),
        rl0: new THREE.Vector3(0.082, 0, 0), rlC: new THREE.Vector3(0.11, -0.06, 0.34), rl2: new THREE.Vector3(0.11, -0.52, 0.38),
      });
    }
  }
}

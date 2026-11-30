/**
 * GrabityMan Hybrid 2.5D Cinema Bridge (Flat 2D Stick-Cartoon Characters inside Real 3D Worlds!)
 * Renders any Stage2D `flat_toon` (or custom reference-matched 2D character) onto a crisp high-res
 * transparent Three.js plane so the character:
 *   - stays 100% 2D flat ink-outlined stick-cartoon (zero chibi / zero 3D blob drift)
 *   - physically stands behind 3D desks/counters, sits on 3D stools/benches, and casts real 3D shadows
 *   - responds smoothly to real 3D cinema cameras (dolly zoom, low-angle tilt, orbit, sunbeams, bloom)
 */
import * as THREE from "./three.module.js";
import { Stage2D } from "./stage_2d_25d.js";

/**
 * Create a live 2D-in-3D character rig mounted inside a Three.js scene.
 * @param {object} opts
 * @param {number} [opts.resolution=1024]  Internal crisp 2D canvas resolution
 * @param {number} [opts.heightWorld=2.15] Character height in 3D world meters
 * @param {boolean} [opts.castShadow=true] Cast real 3D shadow onto sunlit 3D floors
 */
let _sharedContactTex = null;
function getSharedContactShadowTexture() {
  if (_sharedContactTex) return _sharedContactTex;
  const shadowCanvas = document.createElement("canvas");
  shadowCanvas.width = 128;
  shadowCanvas.height = 128;
  const sctx = shadowCanvas.getContext("2d");
  const sg = sctx.createRadialGradient(64, 64, 6, 64, 64, 60);
  sg.addColorStop(0, "rgba(12, 10, 18, 0.42)");
  sg.addColorStop(0.6, "rgba(12, 10, 18, 0.16)");
  sg.addColorStop(1, "rgba(12, 10, 18, 0.0)");
  sctx.fillStyle = sg;
  sctx.fillRect(0, 0, 128, 128);
  _sharedContactTex = new THREE.CanvasTexture(shadowCanvas);
  return _sharedContactTex;
}

export function createFlatCharacterIn3D(opts = {}) {
  const res = opts.resolution || 1024;
  const heightWorld = opts.heightWorld || 2.15;

  // Offscreen Stage2D host for crisp transparent character rendering
  const host = document.createElement("div");
  const stage2d = new Stage2D(host, { width: res, height: res });
  const canvas = stage2d.canvas;

  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.magFilter = THREE.LinearFilter;
  texture.anisotropy = 8;

  const geo = new THREE.PlaneGeometry(heightWorld, heightWorld);
  // Shift plane up so mesh origin (y = 0) sits right at the character's feet on the 3D floor!
  geo.translate(0, heightWorld * 0.5, 0);

  const mat = new THREE.MeshBasicMaterial({
    map: texture,
    transparent: true,
    alphaTest: 0.06,
    side: THREE.DoubleSide,
    depthWrite: true,
  });

  // Custom depth material so the transparent PNG silhouette casts an accurate 3D floor shadow!
  const depthMat = new THREE.MeshDepthMaterial({
    depthPacking: THREE.RGBADepthPacking,
    map: texture,
    alphaTest: 0.45,
  });

  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = opts.castShadow ?? true;
  mesh.receiveShadow = false;
  mesh.customDepthMaterial = depthMat;

  const root = new THREE.Group();
  root.add(mesh);

  // Shared grounded contact shadow disc right under the feet (zero duplicate GPU textures!)
  const contactTex = getSharedContactShadowTexture();
  const contactDisc = new THREE.Mesh(
    new THREE.PlaneGeometry(heightWorld * 0.62, heightWorld * 0.34),
    new THREE.MeshBasicMaterial({ map: contactTex, transparent: true, depthWrite: false })
  );
  contactDisc.rotation.x = -Math.PI / 2;
  contactDisc.position.y = 0.015;
  root.add(contactDisc);

  /**
   * Redraw the 2D character frame onto the 3D card.
   * Pass a custom `drawFn(stage2d)` OR plain `flat_toon` options object.
   */
  function update(drawOrOpts, camera = null) {
    const ctx = stage2d.ctx;
    ctx.clearRect(0, 0, res, res);
    stage2d.setCamera(0, 0, 1.0, 0);

    stage2d.drawLayer(1.0, () => {
      if (typeof drawOrOpts === "function") {
        drawOrOpts(stage2d, res);
      } else {
        stage2d.drawCharacter2D({
          archetype: "flat_toon",
          x: 0,
          y: res * 0.46,
          scale: (res / 520) * (drawOrOpts.charScale ?? 1.0),
          groundShadow: false, // 3D scene handles floor shadow!
          ...drawOrOpts,
        });
      }
    });

    texture.needsUpdate = true;

    // Optional Y-axis billboard facing so 2D card stays crisp toward the 3D camera
    if (camera) {
      const dx = camera.position.x - root.position.x;
      const dz = camera.position.z - root.position.z;
      mesh.rotation.y = Math.atan2(dx, dz);
    }
  }

  return { root, mesh, contactDisc, stage2d, texture, update };
}

/**
 * Add volumetric warm sunlit window rays (slanted soft additive shafts) into a 3D Three.js room.
 */
export function addSunbeamShafts(scene, opts = {}) {
  const count = opts.count ?? 3;
  const color = opts.color ?? 0xffe6a8;
  const opacity = opts.opacity ?? 0.14;
  const origin = opts.origin || [-3.2, 3.6, -1.6];
  const group = new THREE.Group();

  const beamCanvas = document.createElement("canvas");
  beamCanvas.width = 128;
  beamCanvas.height = 256;
  const bctx = beamCanvas.getContext("2d");
  const g = bctx.createLinearGradient(0, 0, 0, 256);
  g.addColorStop(0, "rgba(255,244,205,0.85)");
  g.addColorStop(0.55, "rgba(255,235,175,0.32)");
  g.addColorStop(1, "rgba(255,230,160,0.0)");
  bctx.fillStyle = g;
  bctx.fillRect(0, 0, 128, 256);
  const beamTex = new THREE.CanvasTexture(beamCanvas);

  for (let i = 0; i < count; i++) {
    const plane = new THREE.Mesh(
      new THREE.PlaneGeometry(1.5 + i * 0.35, 6.2),
      new THREE.MeshBasicMaterial({
        map: beamTex,
        color,
        transparent: true,
        opacity,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
        side: THREE.DoubleSide,
      })
    );
    plane.position.set(origin[0] + i * 1.15, origin[1] - 1.35, origin[2] + i * 0.45);
    plane.rotation.z = opts.angleZ ?? -0.52;
    plane.rotation.y = opts.angleY ?? 0.18;
    group.add(plane);
  }
  scene.add(group);
  return group;
}

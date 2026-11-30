import * as THREE from "./three.module.js";

export function clamp(x, a, b) {
  return Math.max(a, Math.min(b, x));
}

export function lerp(a, b, t) {
  return a + (b - a) * t;
}

export function smoothstep(edge0, edge1, x) {
  const t = clamp((x - edge0) / Math.max(1e-6, edge1 - edge0), 0, 1);
  return t * t * (3 - 2 * t);
}

export function easeOutExpo(x) {
  const t = clamp(x, 0, 1);
  return t >= 1 ? 1 : 1 - Math.pow(2, -10 * t);
}

export function easeInOutCubic(x) {
  const t = clamp(x, 0, 1);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

export function easeOutCubic(x) {
  const t = clamp(x, 0, 1);
  return 1 - Math.pow(1 - t, 3);
}

/**
 * Procedural Studio PMREM Environment Map for soft animated-film reflections.
 */
export function buildStudioEnvMap(renderer, preset = "studio_warm") {
  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();

  const envScene = new THREE.Scene();
  const palettes = {
    studio_warm: { bg: 0x161b2e, key: 0xffd28a, keyInt: 4.2, rim: 0xff9b44, rimInt: 3.4, cool: 0x5cc8ff, coolInt: 2.2, floor: 0x2a1f24 },
    midnight_neon: { bg: 0x101830, key: 0xffc978, keyInt: 3.4, rim: 0x4fd2ff, rimInt: 3.2, cool: 0x7b96ff, coolInt: 2.4, floor: 0x151e34 },
    golden_day: { bg: 0x2a3b5c, key: 0xfff3d1, keyInt: 4.8, rim: 0xffbe6b, rimInt: 2.8, cool: 0x7cc8ff, coolInt: 2.6, floor: 0x3a3228 },
    cozy_interior: { bg: 0x201824, key: 0xffe0ad, keyInt: 4.0, rim: 0xffb36c, rimInt: 2.8, cool: 0x8db8ff, coolInt: 1.8, floor: 0x2e211c },
    studio_neutral: { bg: 0x1e2538, key: 0xfff0d4, keyInt: 4.4, rim: 0xffba73, rimInt: 3.0, cool: 0x7cd4ff, coolInt: 2.4, floor: 0x262834 },
  };
  const pal = palettes[preset] || palettes.studio_warm;
  envScene.background = new THREE.Color(pal.bg);

  const addPanel = (w, h, color, mult, pos, look) => {
    const col = new THREE.Color(color).multiplyScalar(mult);
    const mesh = new THREE.Mesh(
      new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide })
    );
    mesh.position.set(...pos);
    mesh.lookAt(...look);
    envScene.add(mesh);
  };

  addPanel(14, 10, pal.key, pal.keyInt, [2, 10, 4], [0, 0, 0]);
  addPanel(12, 9, pal.rim, pal.rimInt, [-7, 5, -9], [0, 1, 0]);
  addPanel(12, 9, pal.cool, pal.coolInt, [9, 4, -5], [0, 1, 0]);
  addPanel(6, 3.5, 0xfff6e5, 2.2, [0, 3.2, 10], [0, 1, 0]);
  addPanel(24, 24, pal.floor, 1.0, [0, -6, 0], [0, 0, 0]);

  const rt = pmrem.fromScene(envScene, 0.045);
  pmrem.dispose();
  return rt.texture;
}

/**
 * GrabityMan Unified 3D Cinema Stage (Supports 9:16 Short-Form & 16:9 Long-Form).
 * Includes MSAA Half-Float HDR render target, optional Auto-Focus Bokeh DOF,
 * Dual-Scale Separable Soft Optical Bloom, Filmic Color Grading, and Studio PMREM.
 */
export function createStage(container, opts = {}) {
  const format = opts.format || "16:9";
  const width = opts.width ?? (format === "9:16" ? 1080 : 1920);
  const height = opts.height ?? (format === "9:16" ? 1920 : 1080);
  const renderStyle = opts.renderStyle || "film"; // "film" | "illustrated"
  const bgColor = opts.bgColor ?? 0x11172a;
  const fogColor = opts.fogColor ?? bgColor;
  const fogDensity = opts.fogDensity ?? 0.014;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bgColor);
  if (fogDensity > 0) {
    scene.fog = new THREE.FogExp2(fogColor, fogDensity);
  }

  const camera = new THREE.PerspectiveCamera(opts.fov ?? (format === "9:16" ? 44 : 40), width / height, 0.1, 240);
  camera.position.set(0, 1.65, 5.4);
  camera.userData.focusDist = opts.focusDist ?? 5.4;

  const renderer = new THREE.WebGLRenderer({
    antialias: true,
    powerPreference: "high-performance",
    preserveDrawingBuffer: opts.preserveDrawingBuffer ?? true,
  });
  renderer.setSize(width, height, false);
  renderer.setPixelRatio(1);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NoToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.domElement.setAttribute("data-layout-allow-overflow", "");
  renderer.domElement.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block;z-index:1;";
  container.appendChild(renderer.domElement);

  if (renderStyle === "film" && opts.envPreset !== null) {
    scene.environment = buildStudioEnvMap(renderer, opts.envPreset || "studio_warm");
    scene.environmentIntensity = opts.envIntensity ?? 0.82;
  }

  const usePost = opts.postProcess !== false;
  if (usePost) {
    const isWebGL2 = renderer.capabilities.isWebGL2;
    const rtType = isWebGL2 ? THREE.HalfFloatType : THREE.UnsignedByteType;
    const maxDepthDist = opts.maxDepthDist ?? 55.0;

    const rtScene = new THREE.WebGLRenderTarget(width, height, {
      type: rtType,
      samples: isWebGL2 ? 4 : 0,
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
      depthBuffer: true,
    });

    const dw = Math.max(256, Math.floor(width / 2));
    const dh = Math.max(144, Math.floor(height / 2));
    const rtDepth = new THREE.WebGLRenderTarget(dw, dh, {
      type: THREE.UnsignedByteType,
      samples: 0,
      minFilter: THREE.NearestFilter,
      magFilter: THREE.NearestFilter,
      depthBuffer: true,
    });

    const rtDOF = new THREE.WebGLRenderTarget(width, height, {
      type: rtType,
      samples: 0,
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
      depthBuffer: false,
    });

    const bw1 = Math.max(128, Math.floor(width / 4));
    const bh1 = Math.max(72, Math.floor(height / 4));
    const bw2 = Math.max(64, Math.floor(width / 8));
    const bh2 = Math.max(36, Math.floor(height / 8));
    const mkRt = (w, h) =>
      new THREE.WebGLRenderTarget(w, h, {
        type: rtType,
        minFilter: THREE.LinearFilter,
        magFilter: THREE.LinearFilter,
        depthBuffer: false,
      });
    const rtB1A = mkRt(bw1, bh1);
    const rtB1B = mkRt(bw1, bh1);
    const rtB2A = mkRt(bw2, bh2);
    const rtB2B = mkRt(bw2, bh2);

    const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const quadGeo = new THREE.PlaneGeometry(2, 2);
    const quadVS = `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = vec4(position.xy, 0.0, 1.0);
      }
    `;

    const linearDepthMat = new THREE.ShaderMaterial({
      uniforms: { uMaxDist: { value: maxDepthDist } },
      vertexShader: `
        varying float vViewDist;
        void main() {
          vec4 mvPos = modelViewMatrix * vec4(position, 1.0);
          vViewDist = -mvPos.z;
          gl_Position = projectionMatrix * mvPos;
        }
      `,
      fragmentShader: `
        uniform float uMaxDist;
        varying float vViewDist;
        void main() {
          float d = clamp(vViewDist / uMaxDist, 0.0, 0.9999);
          float hi = floor(d * 255.0) / 255.0;
          float lo = fract(d * 255.0);
          gl_FragColor = vec4(hi, lo, 0.0, 1.0);
        }
      `,
      side: THREE.FrontSide,
    });

    const dofEnabledDefault = opts.dofEnabled !== undefined ? opts.dofEnabled : renderStyle === "film";
    const dofMat = new THREE.ShaderMaterial({
      uniforms: {
        tScene: { value: rtScene.texture },
        tDepth: { value: rtDepth.texture },
        uTexel: { value: new THREE.Vector2(1 / width, 1 / height) },
        uMaxDist: { value: maxDepthDist },
        uFocusDist: { value: camera.userData.focusDist },
        uFocusBand: { value: opts.focusBand ?? 0.95 },
        uFocusRange: { value: opts.focusRange ?? 3.8 },
        uMaxBlur: { value: opts.maxBlur ?? 7.2 },
        uDofEnabled: { value: dofEnabledDefault ? 1.0 : 0.0 },
      },
      vertexShader: quadVS,
      fragmentShader: `
        uniform sampler2D tScene;
        uniform sampler2D tDepth;
        uniform vec2 uTexel;
        uniform float uMaxDist;
        uniform float uFocusDist;
        uniform float uFocusBand;
        uniform float uFocusRange;
        uniform float uMaxBlur;
        uniform float uDofEnabled;
        varying vec2 vUv;

        float readDist(vec2 uv) {
          vec4 d = texture2D(tDepth, clamp(uv, vec2(0.001), vec2(0.999)));
          float v = (d.r * 255.0 + d.g) / 255.0;
          return (v < 0.0005) ? uMaxDist : (v * uMaxDist);
        }

        float computeCoC(float dist) {
          float delta = dist - uFocusDist;
          float ad = abs(delta);
          float coc = smoothstep(uFocusBand, uFocusBand + uFocusRange, ad);
          if (delta < 0.0) coc *= 0.55;
          return clamp(coc, 0.0, 1.0);
        }

        void main() {
          vec3 centerCol = max(texture2D(tScene, vUv).rgb, vec3(0.0));
          if (uDofEnabled < 0.5 || uMaxBlur <= 0.05) {
            gl_FragColor = vec4(centerCol, 1.0);
            return;
          }
          float cDist = readDist(vUv);
          float cCoc = computeCoC(cDist);
          float dofBlend = smoothstep(0.02, 0.08, cCoc);
          float radius = cCoc * uMaxBlur * dofBlend;

          vec3 acc = centerCol;
          float wSum = 1.0;
          const float GOLDEN_ANGLE = 2.39996323;
          for (int i = 1; i <= 20; i++) {
            float fi = float(i);
            float r = sqrt(fi / 20.0) * radius;
            float ang = fi * GOLDEN_ANGLE;
            vec2 off = vec2(cos(ang), sin(ang)) * r * uTexel;
            vec2 suv = clamp(vUv + off, vec2(0.001), vec2(0.999));

            float sDist = readDist(suv);
            float sCoc = computeCoC(sDist);
            float bgAllow = (sDist >= cDist - 0.35) ? 1.0 : smoothstep(0.05, 0.45, sCoc);
            vec3 sCol = max(texture2D(tScene, suv).rgb, vec3(0.0));

            float luma = dot(sCol, vec3(0.2126, 0.7152, 0.0722));
            float bokehWeight = bgAllow * (1.0 + smoothstep(0.85, 2.4, luma) * 1.45 * cCoc);
            acc += sCol * bokehWeight;
            wSum += bokehWeight;
          }
          vec3 blurred = acc / max(wSum, 0.001);
          gl_FragColor = vec4(mix(centerCol, blurred, dofBlend), 1.0);
        }
      `,
      depthTest: false,
      depthWrite: false,
    });

    const brightMat = new THREE.ShaderMaterial({
      uniforms: {
        tScene: { value: rtDOF.texture },
        uThreshold: { value: opts.bloomThreshold ?? 0.84 },
        uKnee: { value: 0.52 },
      },
      vertexShader: quadVS,
      fragmentShader: `
        uniform sampler2D tScene;
        uniform float uThreshold;
        uniform float uKnee;
        varying vec2 vUv;
        void main() {
          vec3 c = max(texture2D(tScene, vUv).rgb, vec3(0.0));
          float cmax = max(c.r, max(c.g, c.b));
          float cmin = min(c.r, min(c.g, c.b));
          float sat = (cmax - cmin) / max(cmax, 0.001);
          float energy = cmax + sat * 0.30;
          float w = smoothstep(uThreshold, uThreshold + uKnee, energy);
          vec3 bloomCol = c * w * (0.76 + sat * 0.48);
          bloomCol = bloomCol / (vec3(1.0) + bloomCol * 0.32);
          gl_FragColor = vec4(bloomCol, 1.0);
        }
      `,
      depthTest: false,
      depthWrite: false,
    });

    const blurMat = new THREE.ShaderMaterial({
      uniforms: {
        tInput: { value: null },
        uStep: { value: new THREE.Vector2(1 / bw1, 0) },
      },
      vertexShader: quadVS,
      fragmentShader: `
        uniform sampler2D tInput;
        uniform vec2 uStep;
        varying vec2 vUv;
        void main() {
          vec3 sum = texture2D(tInput, vUv).rgb * 0.227027;
          sum += texture2D(tInput, vUv + uStep * 1.384615).rgb * 0.316216;
          sum += texture2D(tInput, vUv - uStep * 1.384615).rgb * 0.316216;
          sum += texture2D(tInput, vUv + uStep * 3.230769).rgb * 0.070270;
          sum += texture2D(tInput, vUv - uStep * 3.230769).rgb * 0.070270;
          gl_FragColor = vec4(sum, 1.0);
        }
      `,
      depthTest: false,
      depthWrite: false,
    });

    const compMat = new THREE.ShaderMaterial({
      uniforms: {
        tScene: { value: rtDOF.texture },
        tBloomTight: { value: rtB1A.texture },
        tBloomWide: { value: rtB2A.texture },
        uBloomStrength: { value: opts.bloomStrength ?? 0.78 },
        uExposure: { value: opts.exposure ?? 1.08 },
        uVibrance: { value: opts.vibrance ?? 0.18 },
        uVignette: { value: opts.vignette ?? 0.18 },
        uWarmth: { value: opts.warmth ?? 0.05 },
      },
      vertexShader: quadVS,
      fragmentShader: `
        uniform sampler2D tScene;
        uniform sampler2D tBloomTight;
        uniform sampler2D tBloomWide;
        uniform float uBloomStrength;
        uniform float uExposure;
        uniform float uVibrance;
        uniform float uVignette;
        uniform float uWarmth;
        varying vec2 vUv;

        vec3 acesFilm(vec3 x) {
          const float a = 2.51, b = 0.03, c = 2.43, d = 0.59, e = 0.14;
          return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
        }

        vec3 linearToSrgb(vec3 c) {
          vec3 lo = c * 12.92;
          vec3 hi = 1.055 * pow(max(c, vec3(0.0)), vec3(1.0 / 2.4)) - 0.055;
          return mix(lo, hi, step(vec3(0.0031308), c));
        }

        void main() {
          vec3 base = max(texture2D(tScene, vUv).rgb, vec3(0.0));
          vec3 b1 = max(texture2D(tBloomTight, vUv).rgb, vec3(0.0));
          vec3 b2 = max(texture2D(tBloomWide, vUv).rgb, vec3(0.0));

          vec3 col = base + (b1 * 0.40 + b2 * 0.30) * uBloomStrength;
          float lumPre = dot(col, vec3(0.2126, 0.7152, 0.0722));
          vec3 warmLift = vec3(1.0 + uWarmth, 1.0 + uWarmth * 0.35, 1.0 - uWarmth * 0.45);
          col = col * mix(vec3(1.0), warmLift, smoothstep(0.18, 0.85, lumPre));
          col = col * uExposure + vec3(0.008, 0.007, 0.014) * (1.0 - smoothstep(0.0, 0.28, lumPre));
          col = acesFilm(col);

          float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
          float mx = max(col.r, max(col.g, col.b));
          float mn = min(col.r, min(col.g, col.b));
          float sat = mx - mn;
          col = mix(vec3(luma), col, 1.0 + uVibrance * (1.0 - sat * 0.65));
          col = clamp(col, 0.0, 1.0);

          vec2 d = (vUv - 0.5) * vec2(1.36, 1.02);
          float vig = 1.0 - smoothstep(0.56, 1.34, length(d)) * uVignette;
          col *= vig;
          gl_FragColor = vec4(linearToSrgb(col), 1.0);
        }
      `,
      depthTest: false,
      depthWrite: false,
    });

    const postMesh = new THREE.Mesh(quadGeo, dofMat);
    const postScene = new THREE.Scene();
    postScene.add(postMesh);
    const rawRender = renderer.render.bind(renderer);

    renderer.setPostParams = (p = {}) => {
      if (p.bloomStrength !== undefined) compMat.uniforms.uBloomStrength.value = p.bloomStrength;
      if (p.bloomThreshold !== undefined) brightMat.uniforms.uThreshold.value = p.bloomThreshold;
      if (p.exposure !== undefined) compMat.uniforms.uExposure.value = p.exposure;
      if (p.vibrance !== undefined) compMat.uniforms.uVibrance.value = p.vibrance;
      if (p.vignette !== undefined) compMat.uniforms.uVignette.value = p.vignette;
      if (p.warmth !== undefined) compMat.uniforms.uWarmth.value = p.warmth;
    };

    renderer.setDOF = (p = {}) => {
      if (p.enabled !== undefined) dofMat.uniforms.uDofEnabled.value = p.enabled ? 1.0 : 0.0;
      if (p.focusDist !== undefined) {
        camera.userData.focusDist = p.focusDist;
        dofMat.uniforms.uFocusDist.value = p.focusDist;
      }
      if (p.focusBand !== undefined) dofMat.uniforms.uFocusBand.value = p.focusBand;
      if (p.focusRange !== undefined) dofMat.uniforms.uFocusRange.value = p.focusRange;
      if (p.maxBlur !== undefined) dofMat.uniforms.uMaxBlur.value = p.maxBlur;
    };

    renderer.render = (targetScene, targetCamera) => {
      const prevAutoClear = renderer.autoClear;
      renderer.autoClear = true;

      if (targetCamera && targetCamera.userData && typeof targetCamera.userData.focusDist === "number") {
        dofMat.uniforms.uFocusDist.value = targetCamera.userData.focusDist;
      }

      if (dofMat.uniforms.uDofEnabled.value > 0.5) {
        const hidden = [];
        targetScene.traverse((obj) => {
          if (obj.visible && obj.userData && obj.userData.noDepth) {
            obj.visible = false;
            hidden.push(obj);
          }
        });
        const prevBg = targetScene.background;
        const prevFog = targetScene.fog;
        const prevOverride = targetScene.overrideMaterial;
        targetScene.background = new THREE.Color(0x000000);
        targetScene.fog = null;
        targetScene.overrideMaterial = linearDepthMat;

        renderer.setRenderTarget(rtDepth);
        rawRender(targetScene, targetCamera);

        targetScene.overrideMaterial = prevOverride;
        targetScene.background = prevBg;
        targetScene.fog = prevFog;
        for (const obj of hidden) obj.visible = true;
      }

      renderer.setRenderTarget(rtScene);
      rawRender(targetScene, targetCamera);

      postMesh.material = dofMat;
      renderer.setRenderTarget(rtDOF);
      rawRender(postScene, postCam);

      postMesh.material = brightMat;
      renderer.setRenderTarget(rtB1A);
      rawRender(postScene, postCam);

      postMesh.material = blurMat;
      blurMat.uniforms.tInput.value = rtB1A.texture;
      blurMat.uniforms.uStep.value.set(1.4 / bw1, 0);
      renderer.setRenderTarget(rtB1B);
      rawRender(postScene, postCam);

      blurMat.uniforms.tInput.value = rtB1B.texture;
      blurMat.uniforms.uStep.value.set(0, 1.4 / bh1);
      renderer.setRenderTarget(rtB1A);
      rawRender(postScene, postCam);

      blurMat.uniforms.tInput.value = rtB1A.texture;
      blurMat.uniforms.uStep.value.set(1.85 / bw2, 0);
      renderer.setRenderTarget(rtB2B);
      rawRender(postScene, postCam);

      blurMat.uniforms.tInput.value = rtB2B.texture;
      blurMat.uniforms.uStep.value.set(0, 1.85 / bh2);
      renderer.setRenderTarget(rtB2A);
      rawRender(postScene, postCam);

      postMesh.material = compMat;
      renderer.setRenderTarget(null);
      rawRender(postScene, postCam);
      renderer.autoClear = prevAutoClear;
    };
  }

  return { scene, camera, renderer };
}

/**
 * Illustrated 3D Ink-Edge Outliner for buildings, furniture & props (zero Z-fighting).
 */
const _inkMatCache = new Map();
export function addInkEdges(root, opts = {}) {
  const color = opts.color ?? 0x111521;
  const opacity = opts.opacity ?? 0.68;
  const threshold = opts.threshold ?? 26;
  const key = `${color}_${opacity.toFixed(2)}`;
  let lineMat = _inkMatCache.get(key);
  if (!lineMat) {
    lineMat = new THREE.LineBasicMaterial({
      color,
      transparent: opacity < 0.99,
      opacity,
      depthWrite: false,
    });
    _inkMatCache.set(key, lineMat);
  }

  const meshes = [];
  root.traverse((obj) => {
    if (!obj.isMesh || obj.isInstancedMesh) return;
    if (obj.userData && (obj.userData.noInk || obj.userData.isInkEdge)) return;
    const gType = obj.geometry?.type || "";
    if (gType === "PlaneGeometry" || gType === "CircleGeometry" || gType === "RingGeometry") return;
    const m = Array.isArray(obj.material) ? obj.material[0] : obj.material;
    if (!m) return;
    if (m.transparent && (m.opacity ?? 1) < 0.85) return;
    if ((m.emissiveIntensity ?? 0) >= 0.85) return;
    meshes.push(obj);
  });

  for (const mesh of meshes) {
    const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    for (const m of mats) {
      if (m && !m.polygonOffset) {
        m.polygonOffset = true;
        m.polygonOffsetFactor = 1;
        m.polygonOffsetUnits = 1;
      }
    }
    const edgesGeo = new THREE.EdgesGeometry(mesh.geometry, threshold);
    const lines = new THREE.LineSegments(edgesGeo, lineMat);
    lines.userData = { noInk: true, isInkEdge: true };
    lines.renderOrder = 2;
    mesh.add(lines);
  }
}

export function addDirLight(scene, hex, intensity, pos, castShadow = true, shadowExtent = 14) {
  const dl = new THREE.DirectionalLight(hex, intensity);
  dl.position.set(...pos);
  if (castShadow) {
    dl.castShadow = true;
    dl.shadow.mapSize.set(2048, 2048);
    dl.shadow.normalBias = 0.032;
    dl.shadow.bias = -0.0004;
    dl.shadow.camera.near = 0.5;
    dl.shadow.camera.far = 65;
    dl.shadow.camera.left = -shadowExtent;
    dl.shadow.camera.right = shadowExtent;
    dl.shadow.camera.top = shadowExtent;
    dl.shadow.camera.bottom = -shadowExtent;
  }
  scene.add(dl);
  return dl;
}

export function addFilmLights(scene, opts = {}) {
  const hemi = new THREE.HemisphereLight(opts.skyHex ?? 0x7aa4d6, opts.groundHex ?? 0x3b2620, opts.hemiInt ?? 0.65);
  scene.add(hemi);
  const key = addDirLight(scene, opts.keyHex ?? 0xffdfad, opts.keyInt ?? 1.85, opts.keyPos ?? [4.5, 7.5, 5.5], true, opts.shadowExtent ?? 12);
  const rim = new THREE.DirectionalLight(opts.rimHex ?? 0xffaa4c, opts.rimInt ?? 1.65);
  rim.position.set(...(opts.rimPos ?? [-3.5, 4.2, -5.8]));
  scene.add(rim);
  const coolFill = new THREE.DirectionalLight(opts.coolHex ?? 0x5dbdff, opts.coolInt ?? 0.68);
  coolFill.position.set(...(opts.coolPos ?? [6.0, 2.8, -4.0]));
  scene.add(coolFill);
  return { hemi, key, rim, coolFill };
}

let _contactShadowTex = null;
export function buildContactShadow(rx = 0.44, rz = 0.36, opacity = 0.48) {
  if (!_contactShadowTex) {
    const c = document.createElement("canvas");
    c.width = 128;
    c.height = 128;
    const ctx = c.getContext("2d");
    const g = ctx.createRadialGradient(64, 64, 8, 64, 64, 60);
    g.addColorStop(0.0, "rgba(10, 8, 18, 0.85)");
    g.addColorStop(0.55, "rgba(12, 10, 22, 0.40)");
    g.addColorStop(1.0, "rgba(12, 10, 22, 0.0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 128, 128);
    _contactShadowTex = new THREE.CanvasTexture(c);
    _contactShadowTex.colorSpace = THREE.SRGBColorSpace;
  }
  const mesh = new THREE.Mesh(
    new THREE.PlaneGeometry(rx * 2, rz * 2),
    new THREE.MeshBasicMaterial({ map: _contactShadowTex, transparent: true, opacity, depthWrite: false })
  );
  mesh.rotation.x = -Math.PI * 0.5;
  mesh.position.y = 0.018;
  mesh.userData = { noDepth: true, noInk: true };
  return mesh;
}

export function buildSkyDome(topHex = 0x0b122b, midHex = 0x1a2854, botHex = 0x33305e) {
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uTop: { value: new THREE.Color(topHex) },
      uMid: { value: new THREE.Color(midHex) },
      uBot: { value: new THREE.Color(botHex) },
      uStars: { value: 1.0 },
    },
    vertexShader: `
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform vec3 uTop;
      uniform vec3 uMid;
      uniform vec3 uBot;
      uniform float uStars;
      varying vec3 vDir;
      float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123); }
      void main() {
        float h = clamp(vDir.y, 0.0, 1.0);
        vec3 col = mix(uBot, uMid, smoothstep(0.0, 0.30, h));
        col = mix(col, uTop, smoothstep(0.28, 0.85, h));
        if (uStars > 0.05 && h > 0.14) {
          vec2 cell = floor(vDir.xz / max(vDir.y + 0.15, 0.25) * 44.0);
          float r = hash(cell);
          if (r > 0.985) {
            float tw = smoothstep(0.985, 0.999, r) * smoothstep(0.14, 0.45, h) * uStars;
            col += vec3(0.95, 0.96, 1.18) * tw * 1.15;
          }
        }
        gl_FragColor = vec4(col, 1.0);
      }
    `,
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
  });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(125, 24, 16), mat);
  dome.userData = {
    noDepth: true,
    noInk: true,
    setColors(top, mid, bot, stars = 1.0) {
      mat.uniforms.uTop.value.setHex(top);
      mat.uniforms.uMid.value.setHex(mid);
      mat.uniforms.uBot.value.setHex(bot);
      mat.uniforms.uStars.value = stars;
    },
  };
  return dome;
}

export function registerScene(renderAtTime, renderer, scene, camera) {
  const buildReadyPromise = (async () => {
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
    if (renderer && scene && camera) renderer.compile(scene, camera);
    renderAtTime(0);
  })();
  window.__hf = window.__hf || {};
  window.__hf.buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady["grabityman"] = buildReadyPromise;
  window.addEventListener("hf-seek", (e) => {
    renderAtTime(e.detail.time);
  });
}

// ============================================================================
// Dynamic Cinema Camera Arsenal (auto-updates focusDist for Bokeh DOF)
// ============================================================================
export function setCam(camera, pos, lookAt, fov = null, roll = 0, focusOverride = null) {
  camera.position.set(pos[0], pos[1], pos[2]);
  if (fov !== null && Math.abs(camera.fov - fov) > 1e-4) {
    camera.fov = fov;
    camera.updateProjectionMatrix();
  }
  camera.up.set(Math.sin(roll), Math.cos(roll), 0);
  camera.lookAt(lookAt[0], lookAt[1], lookAt[2]);
  const dx = pos[0] - lookAt[0];
  const dy = pos[1] - lookAt[1];
  const dz = pos[2] - lookAt[2];
  camera.userData.focusDist = focusOverride !== null ? focusOverride : Math.hypot(dx, dy, dz);
}

function evalCatmull3(pts, k) {
  const n = pts.length;
  if (n === 1) return pts[0];
  if (n === 2) return [lerp(pts[0][0], pts[1][0], k), lerp(pts[0][1], pts[1][1], k), lerp(pts[0][2], pts[1][2], k)];
  const u = clamp(k, 0, 1) * (n - 1);
  const i = Math.min(n - 2, Math.floor(u));
  const t = u - i;
  const p0 = pts[Math.max(0, i - 1)];
  const p1 = pts[i];
  const p2 = pts[i + 1];
  const p3 = pts[Math.min(n - 1, i + 2)];
  const t2 = t * t;
  const t3 = t2 * t;
  const out = [0, 0, 0];
  for (let c = 0; c < 3; c++) {
    out[c] = 0.5 * (
      2 * p1[c] +
      (-p0[c] + p2[c]) * t +
      (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 +
      (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3
    );
  }
  return out;
}

export function camDolly(camera, pos0, pos1, look0, look1, k, fov = null) {
  const e = smoothstep(0, 1, k);
  const f = Array.isArray(fov) ? lerp(fov[0], fov[1], e) : fov;
  setCam(
    camera,
    [lerp(pos0[0], pos1[0], e), lerp(pos0[1], pos1[1], e), lerp(pos0[2], pos1[2], e)],
    [lerp(look0[0], look1[0], e), lerp(look0[1], look1[1], e), lerp(look0[2], look1[2], e)],
    f
  );
}

export function camDroneSweep(camera, posPts, lookPts, k, fov0 = 50, fov1 = 36, bankMax = 0.045) {
  const e = easeInOutCubic(k);
  const pos = evalCatmull3(posPts, e);
  const look = evalCatmull3(lookPts, e);
  const roll = Math.sin(e * Math.PI) * bankMax;
  setCam(camera, pos, look, lerp(fov0, fov1, e), roll);
}

export function camCrashZoom(camera, pos0, pos1, lookAt, k, fov0 = 54, fov1 = 22) {
  const e = easeOutExpo(k);
  const look = Array.isArray(lookAt[0]) ? evalCatmull3(lookAt, e) : lookAt;
  setCam(
    camera,
    [lerp(pos0[0], pos1[0], e), lerp(pos0[1], pos1[1], e), lerp(pos0[2], pos1[2], e)],
    look,
    lerp(fov0, fov1, e)
  );
}

export function camDollyZoom(camera, pos0, pos1, lookAt, k, fov0 = 30, fov1 = 56) {
  const e = easeOutCubic(k);
  setCam(
    camera,
    [lerp(pos0[0], pos1[0], e), lerp(pos0[1], pos1[1], e), lerp(pos0[2], pos1[2], e)],
    lookAt,
    lerp(fov0, fov1, e)
  );
}

export function camWhipPan(camera, pos, look0, look1, k, fov = 38) {
  const e = easeInOutCubic(k);
  const midPunch = Math.sin(clamp(k, 0, 1) * Math.PI) * 6.0;
  setCam(
    camera,
    pos,
    [lerp(look0[0], look1[0], e), lerp(look0[1], look1[1], e), lerp(look0[2], look1[2], e)],
    fov + midPunch,
    Math.sin(clamp(k, 0, 1) * Math.PI) * 0.03
  );
}

export function camDynamicOrbit(camera, target, r0, r1, ang0, ang1, h0, h1, k, fov0 = 40, fov1 = 32) {
  const e = easeInOutCubic(k);
  const a = lerp(ang0, ang1, e);
  const r = lerp(r0, r1, e);
  const h = lerp(h0, h1, e);
  setCam(camera, [target[0] + Math.sin(a) * r, h, target[2] + Math.cos(a) * r], target, lerp(fov0, fov1, e));
}

export function camHandheld(camera, pos, lookAt, t, amp = 0.015, fov = null, rollAmp = 0.012) {
  const dx = Math.sin(t * 2.9) * amp + Math.cos(t * 6.4) * amp * 0.38;
  const dy = Math.cos(t * 3.5) * amp * 0.85;
  const roll = Math.sin(t * 2.1) * rollAmp;
  setCam(camera, [pos[0] + dx, pos[1] + dy, pos[2]], [lookAt[0] + dx * 0.4, lookAt[1] + dy * 0.4, lookAt[2]], fov, roll);
}

export function sampleBlink(t, seedOffset = 0.0) {
  const period = 3.5 + (seedOffset % 1.1);
  const m = ((t + seedOffset) % period) / period;
  return m > 0.94 ? 1.0 : 0.0;
}

export function sampleSpeechForSpeaker(tScene, cues, speakerId) {
  if (!Array.isArray(cues)) return { viseme: "X", line: null };
  for (const c of cues) {
    if (c.speaker !== speakerId) continue;
    if (tScene >= c.start && tScene <= c.end) {
      const localT = tScene - c.start;
      const ms = c.mouthCues || [];
      let vis = "X";
      for (let i = ms.length - 1; i >= 0; i--) {
        if (localT >= ms[i].start) {
          vis = ms[i].value || "X";
          break;
        }
      }
      return { viseme: vis, line: c };
    }
  }
  return { viseme: "X", line: null };
}

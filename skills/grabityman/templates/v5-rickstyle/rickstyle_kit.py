"""
GrabityMan V5 (Rickstyle) — 100% Reference-Matched Blender 4.5 Character, Shader, Prop & Compositor Kit
Forensic 100% parity upgrades from videoplayback_(1/2/3).mp4:
- True round-chubby snow-white marshmallow head (rx=0.282, ry=0.268, rz=0.270) w/ REAL 3D spherical light roll-off & chin shadow!
- Tactile 3D Principled BSDF shading (vertical specular pill highlight + soft cool rim wrap + head-on-torso cast shadow!)
- Sleek flush 3D sculpted hair caps (boss_executive hugs dome smoothly w/ V-part; emp_bangs sleek dark bangs; fluffy_tufts wavy crown)
- Sleeker delicate curved NURBS rubber-hose limbs (0.018 arms / 0.020 legs, 0.036 mitten hands) contrasting bold 0.022-0.024 body ink!
- Smooth rounded oval brown leather loafers (zero square sole corners!)
"""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector


def vol_squash(sz: float):
    """Principle #1 (Squash & Stretch): True volume-preserving scale (sx = sy = 1 / sqrt(sz))."""
    sz = max(0.65, min(1.45, float(sz)))
    sxy = 1.0 / math.sqrt(sz)
    return (sxy, sxy, sz)


def polish_organic_fcurves(objs, keep_constant_data_paths=("default_value",)):
    """Principle #6 (Slow In & Slow Out): Smooth AUTO_CLAMPED Bezier easing on all organic motion (never linear!)."""
    for obj in objs:
        if not obj or not obj.animation_data or not obj.animation_data.action:
            continue
        for fc in obj.animation_data.action.fcurves:
            if any(p in fc.data_path for p in keep_constant_data_paths):
                continue
            for kp in fc.keyframe_points:
                if kp.interpolation != "CONSTANT":
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mix_rgba(nt, blend_type, fac, col_a, col_b):
    """Blender 4.5-verified ShaderNodeMix (RGBA) using exact socket indices (0=Fac, 6=A, 7=B, 2=Result)."""
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = blend_type
    mx.inputs[0].default_value = fac
    nt.links.new(col_a, mx.inputs[6])
    nt.links.new(col_b, mx.inputs[7])
    return mx.outputs[2]


def get_ink_outline_mat(name="RICKSTYLE_INK_HULL", color=(0.012, 0.014, 0.018, 1.0)):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = True
    return m


def add_bold_hull(obj, thickness=0.022, apply_scale=True):
    """Applies scale (if requested) and adds thick velvety Rickstyle inverted-hull outline + OCCLUSION_ONLY."""
    if apply_scale:
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if len(obj.data.materials) < 2:
        obj.data.materials.append(get_ink_outline_mat())
    sol = obj.modifiers.new("RickInkHull", "SOLIDIFY")
    sol.thickness = thickness
    sol.offset = 1.0
    sol.use_flip_normals = True
    sol.material_offset = 1
    obj.lineart.usage = "OCCLUSION_ONLY"


def make_rickstyle_mat(
    name, color=(0.9, 0.9, 0.9, 1.0), tex_path=None, uv_scale=1.0,
    shadow_tint=(0.66, 0.70, 0.82, 1.0), ao_strength=0.0,
    roughness=0.46, specular=0.38, light_mix=0.72,
    emit_strength=0.0, alpha=1.0, use_tex_alpha=False,
    flat_unlit=False, pure_lit=False,
):
    """
    Rickstyle Tactile Soft-3D + Comic-NPR Shader (Blender 4.5):
    - High real-light blend (light_mix=0.72+) keeps genuine 3D cylindrical specular highlights,
      soft spherical light roll-off, and real head-on-chest chin cast shadows (exact v3_char_b & v1_close2!)
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    if use_tex_alpha or alpha < 0.99:
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "BLENDED"

    if tex_path and Path(tex_path).exists():
        img = bpy.data.images.load(str(tex_path), check_existing=True)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        if uv_scale != 1.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
            nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
            nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        albedo_out = tex.outputs["Color"]
        alpha_out = tex.outputs["Alpha"] if use_tex_alpha else None
    else:
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = color
        albedo_out = rgb.outputs[0]
        alpha_out = None

    if flat_unlit:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = max(1.0, emit_strength)
        nt.links.new(albedo_out, em.inputs["Color"])
        if alpha_out or alpha < 0.99:
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mx = nt.nodes.new("ShaderNodeMixShader")
            if alpha_out:
                nt.links.new(alpha_out, mx.inputs["Fac"])
            else:
                mx.inputs["Fac"].default_value = alpha
            nt.links.new(tr.outputs[0], mx.inputs[1])
            nt.links.new(em.outputs[0], mx.inputs[2])
            nt.links.new(mx.outputs[0], out.inputs["Surface"])
        else:
            nt.links.new(em.outputs[0], out.inputs["Surface"])
        return mat

    if ao_strength > 0.01:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = 0.45
        ao_ramp = nt.nodes.new("ShaderNodeValToRGB")
        ao_ramp.color_ramp.elements[0].position = 0.12
        ao_ramp.color_ramp.elements[0].color = (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength * 0.75, 1.0)
        ao_ramp.color_ramp.elements[1].position = 0.85
        ao_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(ao.outputs["AO"], ao_ramp.inputs["Fac"])
        albedo_final = mix_rgba(nt, "MULTIPLY", 1.0, albedo_out, ao_ramp.outputs["Color"])
    else:
        albedo_final = albedo_out

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    nt.links.new(bsdf.outputs["BSDF"], s2r.inputs["Shader"])

    if pure_lit:
        shaded = mix_rgba(nt, "MULTIPLY", 1.0, albedo_final, s2r.outputs["Color"])
    else:
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "EASE"
        ramp.color_ramp.elements[0].position = 0.06
        ramp.color_ramp.elements[0].color = shadow_tint
        e_mid = ramp.color_ramp.elements.new(0.44)
        e_mid.color = (0.98, 0.98, 1.0, 1.0)
        ramp.color_ramp.elements[-1].position = 0.88
        ramp.color_ramp.elements[-1].color = (1.10, 1.10, 1.08, 1.0)
        nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
        light_term = mix_rgba(nt, "MIX", light_mix, ramp.outputs["Color"], s2r.outputs["Color"])
        shaded = mix_rgba(nt, "MULTIPLY", 1.0, albedo_final, light_term)

    em_out = nt.nodes.new("ShaderNodeEmission")
    em_out.inputs["Strength"].default_value = 1.0 + emit_strength
    nt.links.new(shaded, em_out.inputs["Color"])

    if alpha_out or alpha < 0.99:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        if alpha_out:
            nt.links.new(alpha_out, mx.inputs["Fac"])
        else:
            mx.inputs["Fac"].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em_out.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em_out.outputs[0], out.inputs["Surface"])
    return mat


def make_multi_face_mat(name, expr_map, default_expr, shadow_tint=(0.74, 0.77, 0.86, 1.0)):
    """
    Live Multi-Expression Snow-White Tactile 3D Head Material!
    Preserves radiant pure-white lit face + soft cool-lavender 3D marshmallow sphere gradient on lower/shadow side!
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    base_img = bpy.data.images.load(str(expr_map[default_expr]), check_existing=True)
    base_tex = nt.nodes.new("ShaderNodeTexImage")
    base_tex.image = base_img
    cur_col = base_tex.outputs["Color"]

    switch_nodes = {}
    for ename, epath in expr_map.items():
        if ename == default_expr:
            continue
        img = bpy.data.images.load(str(epath), check_existing=True)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MIX"
        mx.inputs[0].default_value = 0.0
        nt.links.new(cur_col, mx.inputs[6])
        nt.links.new(tex.outputs["Color"], mx.inputs[7])
        cur_col = mx.outputs[2]
        switch_nodes[ename] = mx

    # Real soft 3D marshmallow ball shading (v3_char_b / v1_close2 tactile gradient!)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.56
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    nt.links.new(bsdf.outputs["BSDF"], s2r.inputs["Shader"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.elements[0].position = 0.08
    ramp.color_ramp.elements[0].color = shadow_tint
    e_mid = ramp.color_ramp.elements.new(0.46)
    e_mid.color = (0.98, 0.98, 1.0, 1.0)
    ramp.color_ramp.elements[-1].position = 0.86
    ramp.color_ramp.elements[-1].color = (1.08, 1.08, 1.06, 1.0)
    nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])

    # 62% real colored EEVEE 3D gradient + 38% bright soft ramp -> juicy tactile 3D white ball!
    light_term = mix_rgba(nt, "MIX", 0.62, ramp.outputs["Color"], s2r.outputs["Color"])
    shaded = mix_rgba(nt, "MULTIPLY", 1.0, cur_col, light_term)

    em_out = nt.nodes.new("ShaderNodeEmission")
    em_out.inputs["Strength"].default_value = 1.04
    nt.links.new(shaded, em_out.inputs["Color"])
    nt.links.new(em_out.outputs[0], out.inputs["Surface"])
    return mat, switch_nodes


# ============================================================
# PRIMITIVE & ENVIRONMENT PROP BUILDERS
# ============================================================
def add_box(name, loc, scale, mat, rot=(0, 0, 0), parent=None, bevel=0.0, lineart="INCLUDE"):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    if bevel > 0:
        bv = obj.modifiers.new("Bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 2
    if lineart != "INCLUDE":
        obj.lineart.usage = lineart
    if parent:
        obj.parent = parent
    return obj


def add_cyl(name, loc, radius, depth, mat, rot=(0, 0, 0), parent=None, verts=24, lineart="INCLUDE"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    if lineart != "INCLUDE":
        obj.lineart.usage = lineart
    if parent:
        obj.parent = parent
    return obj


def add_sphere(name, loc, radius, mat, scale=(1, 1, 1), rot=(0, 0, 0), parent=None, segs=32, lineart="INCLUDE"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=20, radius=radius, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if lineart != "INCLUDE":
        obj.lineart.usage = lineart
    if parent:
        obj.parent = parent
    return obj


def add_decal_plane(
    name, w, h, loc, rot, tex_path, parent=None, use_tex_alpha=False,
    emit=0.0, flat_unlit=False, pure_lit=False, lineart="OCCLUSION_ONLY"
):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=rot)
    pl = bpy.context.active_object
    pl.name = name
    pl.scale = (w, h, 1.0)
    mat = make_rickstyle_mat(
        name + "_mat", tex_path=tex_path, emit_strength=emit,
        use_tex_alpha=use_tex_alpha, flat_unlit=flat_unlit, pure_lit=pure_lit,
        ao_strength=0.0, roughness=0.85, specular=0.05, light_mix=0.55,
    )
    pl.data.materials.append(mat)
    pl.lineart.usage = lineart
    pl.visible_shadow = False
    if parent:
        pl.parent = parent
    return pl


def build_rolling_chair(name, loc, rot_z=0.0, short_back=True):
    g = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(g)
    g.location = loc
    g.rotation_euler = (0, 0, rot_z)
    dark = make_rickstyle_mat(name + "_dark", (0.20, 0.23, 0.30, 1.0), ao_strength=0.14, light_mix=0.55)
    cush = make_rickstyle_mat(name + "_cush", (0.40, 0.47, 0.62, 1.0), ao_strength=0.14, light_mix=0.55)
    add_cyl(name + "_stem", (0, 0, 0.22), 0.04, 0.38, dark, parent=g)
    for k in range(5):
        a = k * (math.pi * 2 / 5)
        add_box(f"{name}_lg{k}", (math.cos(a) * 0.22, math.sin(a) * 0.22, 0.06), (0.40, 0.04, 0.04), dark, rot=(0, 0, a), parent=g)
        add_cyl(f"{name}_wh{k}", (math.cos(a) * 0.38, math.sin(a) * 0.38, 0.03), 0.036, 0.04, dark, rot=(math.pi / 2, 0, a), parent=g)
    add_box(name + "_seat", (0, 0, 0.46), (0.58, 0.54, 0.09), cush, parent=g, bevel=0.02)
    if short_back:
        add_box(name + "_back", (0, 0.28, 0.72), (0.54, 0.08, 0.44), cush, rot=(-0.28, 0, 0), parent=g, bevel=0.02)
    else:
        add_box(name + "_back", (0, 0.26, 0.80), (0.54, 0.08, 0.62), cush, rot=(-0.10, 0, 0), parent=g, bevel=0.02)
    for sx in (-0.30, 0.30):
        add_box(f"{name}_armV{sx}", (sx, 0.04, 0.58), (0.04, 0.05, 0.20), dark, parent=g)
        add_box(f"{name}_armH{sx}", (sx, -0.02, 0.68), (0.06, 0.32, 0.04), dark, parent=g)
    return g


def build_bookshelf(name, loc, rot_z=0.0):
    g = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(g)
    g.location = loc
    g.rotation_euler = (0, 0, rot_z)
    metal = make_rickstyle_mat(name + "_metal", (0.46, 0.52, 0.66, 1.0), ao_strength=0.14, light_mix=0.55)
    for sx in (-0.58, 0.58):
        for sy in (-0.20, 0.20):
            add_box(f"{name}_p{sx}{sy}", (sx, sy, 0.85), (0.05, 0.05, 1.70), metal, parent=g)
    cols = [(0.92, 0.24, 0.30, 1), (0.98, 0.72, 0.14, 1), (0.18, 0.74, 0.46, 1), (0.24, 0.52, 0.96, 1), (0.74, 0.28, 0.90, 1)]
    bmats = [make_rickstyle_mat(f"{name}_b{i}", c, ao_strength=0.14, light_mix=0.55) for i, c in enumerate(cols)]
    for sh_i, z in enumerate((0.20, 0.74, 1.28, 1.68)):
        add_box(f"{name}_s{sh_i}", (0, 0, z), (1.20, 0.44, 0.05), metal, parent=g)
        if sh_i < 2:
            for bi in range(8):
                bh = 0.34 + (bi % 3) * 0.04
                tilt = 0.14 if bi == 7 else 0.0
                add_box(f"{name}_bk_{sh_i}_{bi}", (-0.46 + bi * 0.13, 0, z + 0.03 + bh / 2), (0.10, 0.32, bh), bmats[(bi + sh_i * 2) % len(bmats)], rot=(0, tilt, 0), parent=g)
    return g


# ============================================================
# TRUE 100% RICKSTYLE CHARACTER GEOMETRY & RIG
# ============================================================
def build_pill_capsule_obj(name, rx=0.195, ry=0.168, cyl_h=0.25, z_bottom=0.0, mat=None, parent=None):
    """Sleek true Tic-Tac pill-capsule torso mesh (parallel vertical sides + smooth caps + pinch-free front UVs)."""
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    segs = 36
    cap_rings = 8
    r_cap = rx * 0.92
    total_h = cyl_h + 2.0 * r_cap

    profile = []
    for i in range(1, cap_rings + 1):
        a = -math.pi * 0.5 + (i / cap_rings) * (math.pi * 0.5)
        profile.append((r_cap + math.sin(a) * r_cap, math.cos(a)))
    for i in range(1, 5):
        profile.append((r_cap + (i / 4.0) * cyl_h, 1.0))
    for i in range(1, cap_rings):
        a = (i / cap_rings) * (math.pi * 0.5)
        profile.append((r_cap + cyl_h + math.sin(a) * r_cap, math.cos(a)))

    v_bot = bm.verts.new((0.0, 0.0, z_bottom))
    v_top = bm.verts.new((0.0, 0.0, z_bottom + total_h))

    rings = []
    for pz, rs in profile:
        ring = []
        for s in range(segs):
            th = (s / segs) * math.tau
            x = -math.sin(th) * rx * rs
            y = math.cos(th) * ry * rs
            ring.append(bm.verts.new((x, y, z_bottom + pz)))
        rings.append(ring)

    r0 = rings[0]
    for s in range(segs):
        bm.faces.new((v_bot, r0[(s + 1) % segs], r0[s]))
    for ri in range(len(rings) - 1):
        ra, rb = rings[ri], rings[ri + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((ra[s], ra[sn], rb[sn], rb[s]))
    rt = rings[-1]
    for s in range(segs):
        bm.faces.new((rt[s], rt[(s + 1) % segs], v_top))

    bm.normal_update()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        us = []
        for lp in f.loops:
            co = lp.vert.co
            ang = math.atan2(-co.x, co.y)
            if ang < 0:
                ang += math.tau
            u = ang / math.tau
            v = max(0.0, min(1.0, (co.z - z_bottom) / total_h))
            us.append((lp, u, v))
        u_vals = [x[1] for x in us]
        if max(u_vals) - min(u_vals) > 0.5:
            us = [(lp, u + 1.0 if u < 0.5 else u, v) for lp, u, v in us]
        for lp, u, v in us:
            lp[uv_layer].uv = (u, v)

    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for p in obj.data.polygons:
        p.use_smooth = True
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj, total_h


def build_3d_sculpted_hair(name, style, head_rx, head_ry, head_rz, hair_mat, parent):
    """
    Sleek 100% Reference-Accurate 3D Sculpted Hair Cap:
    - 'boss_executive': hugs round head dome smoothly (1.024 -> ONE continuous round silhouette like v1_close2!) w/ crisp side-part V-notch!
    - 'emp_bangs': hugs crown sleekly (1.028) w/ gentle side-lock flare (1.052) matching v1_char_b & v1_close1 (zero puffy beehive!)
    - 'fluffy_tufts': scalloped wavy crown puffs breaking round silhouette (exact v3_char_b yellow guy!)
    """
    if style == "none":
        return None
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    segs = 48
    rings = 14

    def hairline_profile(th):
        front_w = math.cos(th)
        side_w = abs(math.sin(th))
        if style == "boss_executive":
            # Sleek flush executive dome (exact v1_close2 & v1_char_c!)
            phi = 0.54 * math.pi - 0.21 * math.pi * max(0.0, front_w)
            part_dip = -0.105 * math.exp(-((th + 0.36) / 0.14) ** 2)
            swoop = 0.042 * math.sin((th + 0.36) * 2.1) * max(0.0, front_w)
            phi += part_dip + swoop
            return phi, 1.022 + 0.008 * side_w
        elif style == "emp_bangs":
            # Sleek dark rounded bangs hugging head cleanly w/ subtle temple lock taper (exact v1_char_b & v1_close1!)
            phi = 0.56 * math.pi - 0.19 * math.pi * max(0.0, front_w)
            phi += 0.014 * math.sin(th * 5.0 + 0.4) * max(0.0, front_w)
            return phi, 1.030 + 0.026 * (side_w ** 1.4) + 0.012 * max(0.0, front_w)
        else:  # fluffy_tufts (v3_char_b!)
            phi = 0.55 * math.pi - 0.18 * math.pi * max(0.0, front_w)
            phi += 0.052 * math.cos(th * 7.0) * max(0.0, front_w)
            return phi, 1.078 + 0.036 * abs(math.sin(th * 3.5))

    crown_h = 1.082 if style == "fluffy_tufts" else (1.032 if style == "emp_bangs" else 1.024)
    v_crown = bm.verts.new((0.0, 0.0, head_rz * crown_h))

    outer_rings = []
    for ri in range(1, rings + 1):
        frac = ri / rings
        ring = []
        for s in range(segs):
            th = -math.pi + (s / segs) * math.tau
            phi_max, bulge_edge = hairline_profile(th)
            phi = frac * phi_max
            puff = crown_h * (1.0 - frac) + bulge_edge * frac
            if style == "fluffy_tufts" and 0.2 < frac < 0.9:
                puff += 0.022 * math.sin(th * 6.0) * math.sin(frac * math.pi)
            x = math.sin(phi) * math.sin(th) * head_rx * puff
            y = -math.sin(phi) * math.cos(th) * head_ry * puff
            z = math.cos(phi) * head_rz * puff
            ring.append(bm.verts.new((x, y, z)))
        outer_rings.append(ring)

    inner_ring = []
    for s in range(segs):
        th = -math.pi + (s / segs) * math.tau
        phi_max, _ = hairline_profile(th)
        phi = max(0.15, phi_max - 0.035)
        x = math.sin(phi) * math.sin(th) * head_rx * 0.972
        y = -math.sin(phi) * math.cos(th) * head_ry * 0.972
        z = math.cos(phi) * head_rz * 0.972
        inner_ring.append(bm.verts.new((x, y, z)))

    r0 = outer_rings[0]
    for s in range(segs):
        bm.faces.new((v_crown, r0[s], r0[(s + 1) % segs]))
    for ri in range(len(outer_rings) - 1):
        ra, rb = outer_rings[ri], outer_rings[ri + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((ra[s], rb[s], rb[sn], ra[sn]))
    re = outer_rings[-1]
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((re[s], inner_ring[s], inner_ring[sn], re[sn]))

    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    vert_v = {v_crown: 1.0}
    for ri, ring in enumerate(outer_rings, start=1):
        v_val = max(0.0, 1.0 - (ri / rings))
        for vtx in ring:
            vert_v[vtx] = v_val
    for vtx in inner_ring:
        vert_v[vtx] = 0.0
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            co = lp.vert.co
            u = (math.atan2(co.x, -co.y) / math.tau) + 0.5
            lp[uv_layer].uv = (u, vert_v.get(lp.vert, 0.5))

    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.materials.append(hair_mat)
    obj.parent = parent
    add_bold_hull(obj, thickness=0.020, apply_scale=False)
    return obj


class CurvedNoodleLimb:
    """
    Sleek 100% Rickstyle 3-Point Quadratic NURBS Curved Rubber-Hose Limb:
    - Delicate ink-pen curved tube (0.018 arms / 0.020 legs) contrasting bold body outlines!
    - Smooth rounded oval brown leather loafers (zero square sole corners!) or sleek teardrop stick feet!
    """
    def __init__(self, name, parent, ink_mat, radius=0.018, is_leg=False, foot_style="stick", cuff_mat=None):
        self.is_leg = is_leg
        c = bpy.data.curves.new(name + "_curve", "CURVE")
        c.dimensions = "3D"
        c.bevel_depth = radius
        c.bevel_resolution = 6
        c.resolution_u = 16
        c.use_fill_caps = True
        sp = c.splines.new("NURBS")
        sp.points.add(2)
        sp.use_endpoint_u = True
        sp.order_u = 3
        self.spline = sp

        self.curve_obj = bpy.data.objects.new(name, c)
        bpy.context.collection.objects.link(self.curve_obj)
        self.curve_obj.parent = parent
        self.curve_obj.data.materials.append(ink_mat)
        self.curve_obj.lineart.usage = "OCCLUSION_ONLY"

        self.tip_piv = bpy.data.objects.new(name + "_tip", None)
        bpy.context.collection.objects.link(self.tip_piv)
        self.tip_piv.parent = parent

        if is_leg:
            if foot_style == "loafers":
                # Smooth rounded oval brown leather loafers + rounded dark sole (EXACT v1_close1 — zero square edges!)
                shoe_mat = make_rickstyle_mat(name + "_loaferMat", (0.44, 0.25, 0.12, 1.0), shadow_tint=(0.54, 0.42, 0.34, 1.0))
                sole_mat = make_rickstyle_mat(name + "_soleMat", (0.18, 0.10, 0.06, 1.0), shadow_tint=(0.42, 0.34, 0.28, 1.0))
                bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1.0, location=(0, -0.056, -0.010))
                shoe = bpy.context.active_object
                shoe.name = name + "_loafer"
                shoe.scale = (0.064, 0.114, 0.052)
                shoe.data.materials.append(shoe_mat)
                bpy.ops.object.shade_smooth()
                shoe.parent = self.tip_piv
                add_bold_hull(shoe, thickness=0.014, apply_scale=True)

                bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=10, radius=1.0, location=(0, -0.056, -0.044))
                sole = bpy.context.active_object
                sole.name = name + "_sole"
                sole.scale = (0.066, 0.116, 0.018)
                sole.data.materials.append(sole_mat)
                bpy.ops.object.shade_smooth()
                sole.parent = self.tip_piv
                sole.lineart.usage = "OCCLUSION_ONLY"
            else:
                bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=1.0, location=(0, -0.048, -0.006))
                foot = bpy.context.active_object
                foot.name = name + "_foot"
                foot.scale = (0.030, 0.068, 0.022)
                foot.data.materials.append(ink_mat)
                bpy.ops.object.shade_smooth()
                foot.parent = self.tip_piv
                foot.lineart.usage = "OCCLUSION_ONLY"
        else:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.036, location=(0, 0, 0))
            hand = bpy.context.active_object
            hand.name = name + "_hand"
            hand.data.materials.append(ink_mat)
            bpy.ops.object.shade_smooth()
            hand.parent = self.tip_piv
            hand.lineart.usage = "OCCLUSION_ONLY"
            if cuff_mat is not None:
                bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.028, depth=0.022, location=(0, 0.034, 0.008), rotation=(math.pi / 2, 0, 0))
                cuff = bpy.context.active_object
                cuff.name = name + "_cuff"
                cuff.data.materials.append(cuff_mat)
                cuff.parent = self.tip_piv
                cuff.lineart.usage = "OCCLUSION_ONLY"

    def kf(self, frame, base, mid, tip, tip_rot=(0, 0, 0)):
        for i, p in enumerate((base, mid, tip)):
            self.spline.points[i].co = (p[0], p[1], p[2], 1.0)
            self.spline.points[i].keyframe_insert("co", frame=frame)
        self.tip_piv.location = tip
        self.tip_piv.keyframe_insert("location", frame=frame)
        self.tip_piv.rotation_euler = tip_rot
        self.tip_piv.keyframe_insert("rotation_euler", frame=frame)


class RickstyleCharacter:
    """
    100% Reference-Matched Rickstyle Character Rig (GrabityMan V5 Standard):
    - Round chubby snow-white marshmallow head (rx=0.282, rz=0.270) w/ soft 3D lighting gradient & chin shadow
    - Sleek parallel-sided Tic-Tac pill-capsule torso w/ tactile 3D vertical sheen + bold 0.022 charcoal ink
    - Flush sleek 3D sculpted hair caps (zero zebra stripes, crisp black hairline contour)
    - Sleek delicate curved NURBS rubber-hose limbs (0.018 arms / 0.020 legs) + live multi-expression face swaps!
    """
    def __init__(
        self, name, loc, outfit_tex, face_expr_map, default_expr,
        hair_style="emp_bangs", hair_tex=None, rot_z=0.0,
        foot_style="stick", gold_cuff=False, scale=1.0,
    ):
        self.name = name
        self.default_expr = default_expr

        self.root = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(self.root)
        self.root.location = loc
        self.root.rotation_euler = (0, 0, rot_z)
        self.root.scale = (scale, scale, scale)

        self.hips = bpy.data.objects.new(name + "_hips", None)
        bpy.context.collection.objects.link(self.hips)
        self.hips.parent = self.root
        self.hips.location = (0, 0, 0.56)

        ink_limb = make_rickstyle_mat(name + "_inkLimb", (0.020, 0.022, 0.028, 1.0), flat_unlit=True)
        cuff_mat = make_rickstyle_mat(name + "_goldCuff", (0.98, 0.78, 0.14, 1.0), emit_strength=0.15) if gold_cuff else None

        # 1. SLEEK TRUE TIC-TAC PILL-CAPSULE TORSO w/ tactile 3D sheen + real chin cast shadow!
        torso_mat = make_rickstyle_mat(
            name + "_torsoMat", tex_path=outfit_tex,
            shadow_tint=(0.50, 0.55, 0.72, 1.0), roughness=0.42, specular=0.44, light_mix=0.76
        )
        self.torso, self.torso_h = build_pill_capsule_obj(
            name + "_torso", rx=0.194, ry=0.166, cyl_h=0.25, z_bottom=0.0, mat=torso_mat, parent=self.hips
        )
        add_bold_hull(self.torso, thickness=0.022, apply_scale=False)

        # 2. TRUE ROUND CHUBBY MARSHMALLOW HEAD nestled seamlessly onto collar!
        self.head_piv = bpy.data.objects.new(name + "_headPiv", None)
        bpy.context.collection.objects.link(self.head_piv)
        self.head_piv.parent = self.hips
        self.head_piv.location = (0, -0.016, self.torso_h + 0.228)

        head_rx, head_ry, head_rz = 0.282, 0.268, 0.270  # Near-circular cute marshmallow proportions (exact v1_close2 & v3_char_b!)
        self.head_mat, self.expr_switches = make_multi_face_mat(name + "_headMat", face_expr_map, default_expr)

        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1.0, location=(0, 0, 0), rotation=(0, 0, -math.pi / 2))
        self.head = bpy.context.active_object
        self.head.name = name + "_head"
        self.head.scale = (head_ry, head_rx, head_rz)
        self.head.data.materials.append(self.head_mat)
        bpy.ops.object.shade_smooth()
        self.head.parent = self.head_piv
        add_bold_hull(self.head, thickness=0.024, apply_scale=True)

        # 3. SLEEK FLUSH 3D SCULPTED HAIR CAP!
        self.hair = None
        if hair_style != "none" and hair_tex:
            hair_mat = make_rickstyle_mat(
                name + "_hairMat", tex_path=hair_tex,
                shadow_tint=(0.58, 0.62, 0.74, 1.0), roughness=0.48, specular=0.32, light_mix=0.62
            )
            self.hair = build_3d_sculpted_hair(
                name + "_hair", hair_style, head_rx, head_ry, head_rz, hair_mat, parent=self.head_piv
            )

        # 4. SLEEK DELICATE CURVED NURBS RUBBER-HOSE ARMS & LEGS!
        self.l_sh_base = (-0.184, 0.0, self.torso_h - 0.14)
        self.r_sh_base = ( 0.184, 0.0, self.torso_h - 0.14)
        self.l_hip_base = (-0.088, 0.0, 0.05)
        self.r_hip_base = ( 0.088, 0.0, 0.05)

        self.l_arm = CurvedNoodleLimb(name + "_lArm", self.hips, ink_limb, radius=0.018, is_leg=False, cuff_mat=cuff_mat)
        self.r_arm = CurvedNoodleLimb(name + "_rArm", self.hips, ink_limb, radius=0.018, is_leg=False, cuff_mat=cuff_mat)
        self.l_leg = CurvedNoodleLimb(name + "_lLeg", self.hips, ink_limb, radius=0.020, is_leg=True, foot_style=foot_style)
        self.r_leg = CurvedNoodleLimb(name + "_rLeg", self.hips, ink_limb, radius=0.020, is_leg=True, foot_style=foot_style)
        self.kf_pose(0)

    def kf_expr(self, frame, expr_name):
        for ename, mx in self.expr_switches.items():
            mx.inputs[0].default_value = 1.0 if ename == expr_name else 0.0
            mx.inputs[0].keyframe_insert("default_value", frame=frame)
        if self.head_mat.node_tree.animation_data and self.head_mat.node_tree.animation_data.action:
            for fc in self.head_mat.node_tree.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"

    def kf_pose(
        self, frame,
        loc=None, rot_z=None, hips_loc=None, hips_rot=(0, 0, 0), hips_scale=(1, 1, 1),
        head_rot=(0, 0, 0), head_scale=None, head_lag=0,
        l_arm=None, r_arm=None, l_leg=None, r_leg=None,
        l_foot_rot=(0, 0, 0), r_foot_rot=(0, 0, 0),
    ):
        """
        Keyframe character pose with optional head_lag (Principle #5: Follow-Through & Overlapping Action!).
        When head_lag > 0 (typically 2-3 frames), head_piv rotation & scale land +head_lag frames after hips!
        """
        if loc is not None:
            self.root.location = loc
            self.root.keyframe_insert("location", frame=frame)
        if rot_z is not None:
            self.root.rotation_euler = (0, 0, rot_z)
            self.root.keyframe_insert("rotation_euler", frame=frame)
        if hips_loc is not None:
            self.hips.location = hips_loc
            self.hips.keyframe_insert("location", frame=frame)
        self.hips.rotation_euler = hips_rot
        self.hips.keyframe_insert("rotation_euler", frame=frame)
        self.hips.scale = hips_scale
        self.hips.keyframe_insert("scale", frame=frame)

        hf = frame + int(head_lag)
        self.head_piv.rotation_euler = head_rot
        self.head_piv.keyframe_insert("rotation_euler", frame=hf)
        if head_scale is not None:
            self.head_piv.scale = head_scale
            self.head_piv.keyframe_insert("scale", frame=hf)

        la = l_arm if l_arm is not None else ((-0.32, -0.04, 0.28), (-0.25, -0.10, 0.08))
        ra = r_arm if r_arm is not None else (( 0.32, -0.04, 0.28), ( 0.25, -0.10, 0.08))
        ll = l_leg if l_leg is not None else ((-0.10, -0.04, -0.26), (-0.10, -0.02, -0.54))
        rl = r_leg if r_leg is not None else (( 0.10, -0.04, -0.26), ( 0.10, -0.02, -0.54))

        self.l_arm.kf(frame, self.l_sh_base, la[0], la[1])
        self.r_arm.kf(frame, self.r_sh_base, ra[0], ra[1])
        self.l_leg.kf(frame, self.l_hip_base, ll[0], ll[1], l_foot_rot)
        self.r_leg.kf(frame, self.r_hip_base, rl[0], rl[1], r_foot_rot)

    def attach_prop(self, prop_root, hand="right", grip_offset=(0.0, -0.02, 0.0), rot=(0.0, 0.0, 0.0), track_cam=None):
        """
        Principle #11 (Solid Contact / Natural Holding):
        Parents a handheld prop directly to the character's curved mitten hand with palm-side grip overlap
        so the prop NEVER floats above the hand! Optional track_cam keeps readable screens facing the viewer.
        """
        piv = self.r_arm.tip_piv if hand == "right" else self.l_arm.tip_piv
        prop_root.parent = piv
        prop_root.location = grip_offset
        prop_root.rotation_euler = rot
        if track_cam is not None:
            rtrk = prop_root.constraints.new("TRACK_TO")
            rtrk.target = track_cam
            rtrk.track_axis = "TRACK_NEGATIVE_Y"
            rtrk.up_axis = "UP_Z"
        return prop_root

    def _locomote(
        self, f_start, f_end, p_start, p_end,
        is_run=False, step_frames=9, face_yaw=None, hips_z=0.56,
        anticipate=True, settle=True, hold_l_arm=None, hold_r_arm=None,
        head_look=(0.0, 0.0, 0.0),
    ):
        """
        12-Principles Locomotion Engine (Walk & Run):
        - Principle #1: Volume-preserving Squash (Down) & Stretch (Up / Flight)
        - Principle #2: 4-frame Anticipation dip & wind-up before first step
        - Principle #4/#11: True 4-phase Contact -> Down -> Passing -> Up(Flight) with WORLD-LOCKED planted feet (ZERO skating!)
        - Principle #5: +2-frame Head Overlap lag behind hip bounce
        - Principle #7: Parabolic swing-foot lift Arcs & opposite curved rubber-hose arm swings
        - Principle #10: Bold forward Line-of-Action torso lean (+0.09 walk / +0.24 run) + arrival overshoot & settle!
        """
        va = Vector(p_start)
        vb = Vector(p_end)
        delta = vb - va
        dist = delta.length
        dur = max(4, int(f_end - f_start))
        # Local -Y is forward -> world facing dir (sin(rz), -cos(rz)) -> rz = atan2(dx, -dy)
        travel_yaw = math.atan2(delta.x, -delta.y) if dist > 1e-4 else float(self.root.rotation_euler.z)
        rz = travel_yaw if face_yaw is None else face_yaw
        # Compute local travel direction inside character's rotated frame so planted foot cancels root motion EXACTLY!
        cos_r, sin_r = math.cos(-rz), math.sin(-rz)
        loc_dx = delta.x * cos_r - delta.y * sin_r
        loc_dy = delta.x * sin_r + delta.y * cos_r
        loc_dir = Vector((loc_dx, loc_dy, 0.0))
        if loc_dir.length > 1e-4:
            loc_dir.normalize()
        else:
            loc_dir = Vector((0.0, -1.0, 0.0))

        n_steps = max(2, int(round(dur / max(4, step_frames))))
        stride_len = dist / n_steps
        step_span = min(0.28 if is_run else 0.22, stride_len * 0.52)
        lift_h = 0.21 if is_run else 0.13
        lean_x = 0.22 if is_run else 0.09
        arm_amp = 0.28 if is_run else 0.18
        sway_amp = 0.075 if is_run else 0.055

        # Principle #2 (Anticipation): 3-4 frame wind-up crouch leaning slightly opposite travel before step 0!
        if anticipate and f_start >= 5:
            f_ant = f_start - 4
            self.kf_pose(
                f_ant, loc=tuple(va), rot_z=rz,
                hips_loc=(0.0, 0.0, hips_z - 0.055),
                hips_rot=(-0.08 if is_run else -0.04, 0.0, 0.0),
                hips_scale=vol_squash(0.90),
                head_rot=(0.08 + head_look[0], head_look[1], head_look[2]), head_lag=1,
                l_arm=hold_l_arm or ((-0.34, 0.10, 0.26), (-0.26, 0.18, 0.16)),
                r_arm=hold_r_arm or (( 0.34, 0.10, 0.26), ( 0.26, 0.18, 0.16)),
                l_leg=((-0.11, -0.08, -0.24), (-0.10, -0.02, -(hips_z - 0.055) + 0.024)),
                r_leg=(( 0.11, -0.08, -0.24), ( 0.10, -0.02, -(hips_z - 0.055) + 0.024)),
            )

        # 4-Phase Step Generator (Contact=0.0, Down=0.25, Passing=0.50, Up/Flight=0.75)
        phase_defs = (
            # (phase_t, hz_off, sz, torso_pitch_off, arm_phase, is_flight)
            (0.00,  0.00, 1.00,  0.00,  1.00, False),  # Contact
            (0.25, -0.055 if is_run else -0.042, 0.89 if is_run else 0.93,  0.05,  0.45, False),  # Down (Squash!)
            (0.50,  0.015, 1.01, -0.02, -0.15, False),  # Passing
            (0.75,  0.115 if is_run else 0.042, 1.10 if is_run else 1.06, -0.04, -0.95, is_run),  # Up / Aerial Flight (Stretch!)
        )

        for k in range(n_steps):
            stance_left = (k % 2 == 0)
            s_sign = -1.0 if stance_left else 1.0
            for ph, hz_off, sz, p_off, a_ph, flight in phase_defs:
                u_global = (k + ph) / n_steps
                fr = int(round(f_start + u_global * dur))
                world_pos = va.lerp(vb, u_global)
                hz = hips_z + hz_off
                floor_local_z = -hz + 0.025

                # Stance foot plants solidly on floor (cancels root advance -> ZERO floor skating!)
                # During Run aerial flight (ph=0.75), even push-off foot lifts cleanly +0.07m into air!
                stance_along = (0.5 - ph) * (2.0 * step_span)
                stance_z = (floor_local_z + 0.08) if flight else floor_local_z
                stance_tip = Vector((s_sign * 0.095, 0.0, stance_z)) + loc_dir * stance_along
                # Curved rubber-hose knee pushes slightly forward on Down squash
                knee_bend = 0.09 if ph == 0.25 else 0.04
                stance_mid = (Vector((s_sign * 0.095, 0.0, 0.05)) + stance_tip) * 0.5 + loc_dir * knee_bend

                # Swing foot travels forward on a TRUE PARABOLIC ARC (Principle #7!)
                swing_along = (-0.5 + ph) * (2.0 * step_span)
                swing_z = floor_local_z + lift_h * math.sin(math.pi * ph)
                swing_tip = Vector((-s_sign * 0.095, 0.0, swing_z)) + loc_dir * swing_along
                swing_mid = (Vector((-s_sign * 0.095, 0.0, 0.05)) + swing_tip) * 0.5 + loc_dir * (0.14 if is_run else 0.10)

                l_leg_pose = (tuple(stance_mid), tuple(stance_tip)) if stance_left else (tuple(swing_mid), tuple(swing_tip))
                r_leg_pose = (tuple(swing_mid), tuple(swing_tip)) if stance_left else (tuple(stance_mid), tuple(stance_tip))
                l_frot = (0.28 * math.sin(math.pi * ph) if not stance_left else (-0.22 if ph > 0.6 else 0.0), 0.0, 0.0)
                r_frot = (0.28 * math.sin(math.pi * ph) if stance_left else (-0.22 if ph > 0.6 else 0.0), 0.0, 0.0)

                # Opposite curved rubber-hose arm swing (unless holding a prop!)
                arm_dir_sign = -s_sign * a_ph
                la_z_lift = 0.12 * max(0.0, arm_dir_sign) + (0.08 if is_run else 0.0)
                ra_z_lift = 0.12 * max(0.0, -arm_dir_sign) + (0.08 if is_run else 0.0)
                l_arm_pose = hold_l_arm or (
                    tuple(Vector((-0.34, 0.0, 0.28 + la_z_lift * 0.4)) + loc_dir * (arm_amp * 0.55 * arm_dir_sign)),
                    tuple(Vector((-0.26, 0.0, 0.12 + la_z_lift)) + loc_dir * (arm_amp * arm_dir_sign)),
                )
                r_arm_pose = hold_r_arm or (
                    tuple(Vector(( 0.34, 0.0, 0.28 + ra_z_lift * 0.4)) + loc_dir * (-arm_amp * 0.55 * arm_dir_sign)),
                    tuple(Vector(( 0.26, 0.0, 0.12 + ra_z_lift)) + loc_dir * (-arm_amp * arm_dir_sign)),
                )

                # Principle #5 (Head Overlap lag +2 frames!) + Counter-roll hip sway!
                hip_roll = s_sign * sway_amp * math.sin(math.pi * ph)
                hip_yaw = s_sign * (0.12 if is_run else 0.07) * math.cos(math.pi * ph)
                self.kf_pose(
                    fr, loc=tuple(world_pos), rot_z=rz,
                    hips_loc=(0.0, 0.0, hz),
                    hips_rot=(lean_x + p_off, hip_roll, hip_yaw),
                    hips_scale=vol_squash(sz),
                    head_rot=(-0.55 * (lean_x + p_off) + head_look[0], -hip_roll * 1.3 + head_look[1], -hip_yaw * 0.6 + head_look[2]),
                    head_scale=vol_squash(1.0 + (1.0 - sz) * 0.35),
                    head_lag=2,
                    l_arm=l_arm_pose, r_arm=r_arm_pose,
                    l_leg=l_leg_pose, r_leg=r_leg_pose,
                    l_foot_rot=l_frot, r_foot_rot=r_frot,
                )

        # Principle #5/#10 (Arrival Overshoot & Settle!): plants feet, leans slightly past stop, then settles cleanly!
        floor_z = -hips_z + 0.025
        if settle:
            self.kf_pose(
                f_end, loc=tuple(vb), rot_z=rz,
                hips_loc=(0.0, 0.0, hips_z - 0.035),
                hips_rot=(lean_x * 1.25, 0.0, 0.0),
                hips_scale=vol_squash(0.92),
                head_rot=(-0.08 + head_look[0], head_look[1], head_look[2]), head_scale=(1, 1, 1), head_lag=2,
                l_arm=hold_l_arm or ((-0.34, -0.10, 0.28), (-0.25, -0.18, 0.14)),
                r_arm=hold_r_arm or (( 0.34, -0.10, 0.28), ( 0.25, -0.18, 0.14)),
                l_leg=((-0.11, -0.05, -0.25), (-0.10, -0.04, floor_z + 0.035)),
                r_leg=(( 0.11, -0.05, -0.25), ( 0.10,  0.04, floor_z + 0.035)),
            )
            self.kf_pose(
                f_end + 5, loc=tuple(vb), rot_z=rz,
                hips_loc=(0.0, 0.0, hips_z),
                hips_rot=(0.0, 0.0, 0.0),
                hips_scale=(1, 1, 1),
                head_rot=head_look, head_scale=(1, 1, 1), head_lag=2,
                l_arm=hold_l_arm or ((-0.32, -0.04, 0.28), (-0.24, -0.10, 0.08)),
                r_arm=hold_r_arm or (( 0.32, -0.04, 0.28), ( 0.24, -0.10, 0.08)),
                l_leg=((-0.10, -0.04, -0.26), (-0.10, -0.02, floor_z)),
                r_leg=(( 0.10, -0.04, -0.26), ( 0.10, -0.02, floor_z)),
            )

    def walk_to(self, f_start, f_end, p_start, p_end, step_frames=9, **kwargs):
        """12-Principles zero-skating 4-phase Walk Cycle (Contact -> Down -> Passing -> Up + Head Overlap!)."""
        return self._locomote(f_start, f_end, p_start, p_end, is_run=False, step_frames=step_frames, **kwargs)

    def run_to(self, f_start, f_end, p_start, p_end, step_frames=6, **kwargs):
        """12-Principles energetic cartoon Run Cycle with true aerial flight phase, high arcs & skid settle!"""
        return self._locomote(f_start, f_end, p_start, p_end, is_run=True, step_frames=step_frames, **kwargs)

    def add_blinks(self, f_start, f_end, interval=68, base_expr=None, blink_expr="blink"):
        """Principle #8 (Secondary Action): Automatic 3-frame natural eye blinks on non-speaking/idle spans!"""
        if blink_expr not in self.expr_switches:
            return
        restore = base_expr or self.default_expr
        f = int(f_start) + interval // 2
        while f + 4 < f_end:
            self.kf_expr(f, blink_expr)
            self.kf_expr(f + 3, restore)
            f += interval

    def polish_curves(self):
        """Principle #6 (Slow In / Slow Out): Applies smooth AUTO_CLAMPED Bezier handles across entire rig!"""
        objs = [
            self.root, self.hips, self.head_piv,
            self.l_arm.curve_obj, self.l_arm.curve_obj.data, self.l_arm.tip_piv,
            self.r_arm.curve_obj, self.r_arm.curve_obj.data, self.r_arm.tip_piv,
            self.l_leg.curve_obj, self.l_leg.curve_obj.data, self.l_leg.tip_piv,
            self.r_leg.curve_obj, self.r_leg.curve_obj.data, self.r_leg.tip_piv,
        ]
        polish_organic_fcurves(objs)


def setup_rickstyle_compositor(scene):
    scene.use_nodes = True
    nt = scene.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    glare = nt.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    glare.inputs["Threshold"].default_value = 0.94
    glare.inputs["Strength"].default_value = 0.34
    glare.inputs["Size"].default_value = 0.72

    cb = nt.nodes.new("CompositorNodeColorBalance")
    cb.correction_method = "LIFT_GAMMA_GAIN"
    cb.lift = (0.988, 0.994, 1.014)
    cb.gamma = (1.01, 1.005, 1.00)
    cb.gain = (1.028, 1.020, 1.002)

    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    nt.links.new(glare.outputs["Image"], cb.inputs["Image"])
    nt.links.new(cb.outputs["Image"], comp.inputs["Image"])


def setup_rickstyle_lineart(radius=0.0068, boil=True):
    bpy.ops.object.grease_pencil_add(type="LINEART_SCENE")
    gp = bpy.context.active_object
    gp.name = "RickstyleLineArt"
    la = gp.modifiers[0]
    la.source_type = "SCENE"
    la.use_crease = True
    la.crease_threshold = math.radians(118.0)
    la.use_material = True
    la.use_edge_mark = True
    la.radius = radius
    if boil:
        noise = gp.modifiers.new("HandDrawnBoil", "GREASE_PENCIL_NOISE")
        noise.factor = 0.011
        noise.factor_thickness = 0.22
        noise.noise_scale = 2.4
        noise.use_random = True
        noise.step = 2
    return gp


def setup_camera_rig(scene, start_pos=(0.6, -2.5, 1.7), start_target=(0.0, 1.2, 1.1), lens=30):
    bpy.ops.object.camera_add(location=start_pos)
    cam = bpy.context.active_object
    scene.camera = cam
    cam.data.lens = lens
    tgt = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(tgt)
    tgt.location = start_target
    trk = cam.constraints.new("TRACK_TO")
    trk.target = tgt
    trk.track_axis = "TRACK_NEGATIVE_Z"
    trk.up_axis = "UP_Y"
    return cam, tgt


def snap_camera_cuts(cam, tgt, cut_end_frames):
    cut_set = set(int(f) for f in cut_end_frames)
    for obj_kf in (cam, tgt):
        if obj_kf.animation_data and obj_kf.animation_data.action:
            for fc in obj_kf.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    if int(round(kp.co.x)) in cut_set:
                        kp.interpolation = "CONSTANT"

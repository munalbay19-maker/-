"""Shared Blender (bpy) building blocks: materials, primitives, astronaut, terrain, render setup."""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler, noise

FPS = 24
FONT_PATH = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SUITS = ["#E8483A", "#F4C543", "#2FA7A0", "#3C6FD8", "#F07F2E", "#7E57C2", "#5DAE4B", "#F2EFE8", "#D94F8A"]


def hexc(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (a,)


def ease(x):
    x = max(0., min(1., x)); return x * x * (3 - 2 * x)


def ramp(t, a, b):
    return ease((t - a) / (b - a)) if b > a else float(t >= b)


def lerp(a, b, k):
    return a + (b - a) * k


def pop(t, a, d=.45):
    """0 -> overshoot -> 1"""
    x = (t - a) / d
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    s = 1.9; x -= 1
    return x * x * ((s + 1) * x + s) + 1


def reset(w=720, h=1280, samples=20, exposure=.35):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bpy.ops.preferences.addon_enable(module="cycles")
    except Exception:
        pass
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.device = "CPU"; c.samples = samples
    c.use_adaptive_sampling = True; c.adaptive_threshold = .05
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2
    c.transmission_bounces = 4; c.transparent_max_bounces = 8
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 3
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.resolution_percentage = 100
    s.render.fps = FPS
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 96
    s.view_settings.view_transform = "AgX"
    try: s.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    s.view_settings.exposure = exposure
    MATS.clear()
    return s


# ---------------------------------------------------------------- materials
MATS = {}


def mat(color, rough=.55, metal=0., emit=0., alpha=1., trans=0., sss=0., bump=0., bscale=40., coat=0., key=None):
    k = key or (color, rough, metal, emit, alpha, trans, sss, bump, bscale, coat)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new("m"); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    col = hexc(color)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = emit
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Transmission Weight"].default_value = trans
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (.3, .2, .1)
    if coat: b.inputs["Coat Weight"].default_value = coat
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bscale
        n.inputs["Detail"].default_value = 5
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    MATS[k] = m
    return m


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def mat_noise(c1, c2, scale=3., rough=.95, bump=.35, bscale=14., c3=None, detail=6.):
    k = ("noise", c1, c2, c3, scale, rough, bump, bscale)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new("n"); m.use_nodes = True
    nt = m.node_tree; b = bsdf(m); L = nt.links
    co = nt.nodes.new("ShaderNodeNewGeometry")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position, e[1].position = .34, .66
    e[0].color, e[1].color = hexc(c1), hexc(c2)
    if c3:
        x = e.new(.5); x.color = hexc(c3)
    L.new(co.outputs["Position"], n.inputs["Vector"]); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if bump:
        n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = bscale; n2.inputs["Detail"].default_value = 8
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        L.new(co.outputs["Position"], n2.inputs["Vector"]); L.new(n2.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    MATS[k] = m
    return m


def mat_attr(rough=.6):
    """Base colour from the mesh colour attribute 'Col'."""
    if "attr" in MATS: return MATS["attr"]
    m = bpy.data.materials.new("attr"); m.use_nodes = True
    a = m.node_tree.nodes.new("ShaderNodeAttribute"); a.attribute_name = "Col"
    b = bsdf(m); m.node_tree.links.new(a.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    MATS["attr"] = m
    return m


# ---------------------------------------------------------------- objects
def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent is not None: o.parent = parent
    return o


def empty(loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new("e", None); o.location = loc; o.rotation_euler = rot
    return link(o, parent)


def from_bm(bm, m=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), parent=None, smooth=True):
    me = bpy.data.meshes.new("me"); bm.to_mesh(me); bm.free()
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if m: me.materials.append(m)
    o = bpy.data.objects.new("o", me)
    o.location, o.rotation_euler = loc, rot
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return link(o, parent)


def sphere(r=1., m=None, loc=(0, 0, 0), scale=(1, 1, 1), parent=None, seg=28, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r)
    return from_bm(bm, m, loc, rot, scale, parent)


def box(size, m=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, bev=.04, seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    b = min(bev, min(size) * .49)
    if b > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, profile=.5, affect="EDGES")
    o = from_bm(bm, m, loc, rot, parent=parent, smooth=True)
    sharp(o); return o


def sharp(o, ang=40):
    """Smooth-by-angle: mark hard edges sharp."""
    bm = bmesh.new(); bm.from_mesh(o.data); a = math.radians(ang)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > a: e.smooth = False
    bm.to_mesh(o.data); bm.free()


def cyl(r, h, m=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, r2=None, seg=36, bev=0., caps=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if bev:
        ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .8]
        bmesh.ops.bevel(bm, geom=ed, offset=bev, segments=3, profile=.5, affect="EDGES")
    o = from_bm(bm, m, loc, rot, parent=parent); sharp(o); return o


def lathe(profile, m=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=48, scale=(1, 1, 1), ang=50):
    """Surface of revolution from [(r,z),...] around Z."""
    bm = bmesh.new(); rings = []
    for r, z in profile:
        rings.append([bm.verts.new((max(r, 1e-4) * math.cos(2 * math.pi * i / seg), max(r, 1e-4) * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(bm, m, loc, rot, scale, parent); sharp(o, ang); return o


def capsule(p, q, r, m=None, parent=None, r2=None, seg=16):
    """Rounded limb from p to q, origin at p."""
    p, q = Vector(p), Vector(q); d = q - p; L = d.length; r2 = r if r2 is None else r2
    prof = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(-math.pi / 2, 0, 6)]
    prof += [(r2 * math.cos(a), L + r2 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)]
    o = lathe(prof, m, seg=seg, parent=parent, ang=80)
    o.location = p; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o


def torus(R, r, m=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=40, rs=12, arc=2 * math.pi, scale=(1, 1, 1)):
    bm = bmesh.new(); full = abs(arc - 2 * math.pi) < 1e-6; n = seg if full else seg + 1; rings = []
    for i in range(n):
        a = arc * i / seg
        rings.append([bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
                      for b in [2 * math.pi * j / rs for j in range(rs)]])
    for i in range(seg):
        a, b = rings[i], rings[(i + 1) % n]
        for j in range(rs): bm.faces.new((a[j], b[j], b[(j + 1) % rs], a[(j + 1) % rs]))
    if not full:
        bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1])
    return from_bm(bm, m, loc, rot, scale, parent)


def tube(pts, r, m=None, parent=None, res=6, cyclic=False):
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.resolution_u = res
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1); sp.use_cyclic_u = cyclic
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    if m: cu.materials.append(m)
    return link(bpy.data.objects.new("t", cu), parent)


def text(s, size, m, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), parent=None, depth=.0, align="CENTER"):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"
    cu.font = bpy.data.fonts.load(FONT_PATH, check_existing=True); cu.extrude = depth
    cu.materials.append(m)
    o = bpy.data.objects.new("txt", cu); o.location, o.rotation_euler = loc, rot
    return link(o, parent)


def copy(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=1., parent=None):
    """Linked duplicate (single object)."""
    n = bpy.data.objects.new("i", o.data); n.location, n.rotation_euler = loc, rot
    n.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return link(n, parent)


def subtree(o):
    out = [o]
    for c in o.children: out += subtree(c)
    return out


def show(o, on):
    for x in subtree(o): x.hide_render = not on


def join(root, keep_mats=True):
    """Bake an object tree into one mesh object at the origin."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for o in subtree(root):
        if o.type not in {"MESH", "CURVE", "FONT"}: continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); base = len(bm.faces)
        mm = [s.material for s in o.material_slots]
        me.transform(o.matrix_world); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for f in bm.faces[base:]:
            mt = mm[f.material_index] if mm else None
            if mt not in mats: mats.append(mt)
            f.material_index = mats.index(mt)
        ev.to_mesh_clear()
    me = bpy.data.meshes.new("joined"); bm.to_mesh(me); bm.free()
    for x in mats: me.materials.append(x)
    for o in subtree(root)[::-1]: bpy.data.objects.remove(o)
    return link(bpy.data.objects.new("joined", me))


# ---------------------------------------------------------------- environment
def world_gradient(horizon, zenith, strength=1., mid=None, power=1.0):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements; e[0].position = .0; e[1].position = .75
    e[0].color, e[1].color = hexc(horizon), hexc(zenith)
    if mid: x = e.new(.22); x.color = hexc(mid)
    nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs["Z"], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength
    return w


def sun(energy=4., rot=(50, 0, 35), color="#FFE9CF", angle=1.5):
    l = bpy.data.lights.new("sun", "SUN"); l.energy = energy; l.color = hexc(color)[:3]; l.angle = math.radians(angle)
    o = bpy.data.objects.new("sun", l); o.rotation_euler = [math.radians(a) for a in rot]
    return link(o)


def area(loc, target, energy=200, size=2., color="#FFFFFF"):
    l = bpy.data.lights.new("a", "AREA"); l.energy = energy; l.size = size; l.color = hexc(color)[:3]
    o = bpy.data.objects.new("a", l); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return link(o)


def point(loc, energy=100, r=.2, color="#FFFFFF", parent=None):
    l = bpy.data.lights.new("p", "POINT"); l.energy = energy; l.shadow_soft_size = r; l.color = hexc(color)[:3]
    o = bpy.data.objects.new("p", l); o.location = loc
    return link(o, parent)


def camera(lens=32, fstop=None):
    c = bpy.data.cameras.new("c"); c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.lens = lens; c.clip_end = 3000
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop
    o = bpy.data.objects.new("c", c); link(o); bpy.context.scene.camera = o
    return o


def aim(cam, loc, target, roll=0., focus=None):
    loc, target = Vector(loc), Vector(target)
    cam.location = loc
    q = (target - loc).to_track_quat("-Z", "Y")
    cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = q @ Euler((0, 0, roll)).to_quaternion()
    if cam.data.dof.use_dof: cam.data.dof.focus_distance = (Vector(focus) - loc).length if focus is not None else (target - loc).length


def fbm(x, y, s, oct=5, seed=0.):
    return noise.fractal(Vector((x * s + seed, y * s - seed, seed)), 1.0, 2.0, oct)


def terrain(size=120, n=220, amp=.5, m=None, flat=6., hills=0., seed=3., center=(0, 0), hill_start=30.):
    """Height field, flat near the origin and rising into hills with distance."""
    bm = bmesh.new(); vs = []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = 2 * i / n - 1, 2 * j / n - 1
            x = math.copysign(abs(u) ** 1.8, u) * size; y = math.copysign(abs(v) ** 1.8, v) * size
            d = math.hypot(x, y); k = ease((d - flat) / 14)
            z = fbm(x, y, .12, seed=seed) * amp * (.12 + .88 * k)
            if hills: z += max(0, fbm(x, y, .02, 4, seed + 9) + .25) * hills * ease((d - hill_start) / 60)
            vs.append(bm.verts.new((x + center[0], y + center[1], z)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            bm.faces.new((vs[a], vs[a + 1], vs[a + n + 2], vs[a + n + 1]))
    return from_bm(bm, m)


def rock(r, m, loc, seed=0, squash=.7, parent=None):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts:
        n = noise.fractal(v.co * 1.1 + Vector((seed * 7.3,) * 3), 1, 2, 4)
        v.co *= 1 + .38 * n
    rr = random.Random(seed)
    return from_bm(bm, m, loc, (0, 0, rr.random() * 6.28), (r * rr.uniform(.8, 1.3), r, r * squash), parent)


def mars_ground():
    return mat_noise("#96583A", "#D29C74", scale=.5, c3="#B87850", bump=.9, bscale=7., detail=12.)


def haze(m, color, near, far, amount=.85):
    """Cheap aerial perspective: fade a material to the sky colour with camera distance."""
    nt = m.node_tree; L = nt.links
    if any(n.type == "CAMERA" for n in nt.nodes): return m
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    cd = nt.nodes.new("ShaderNodeCameraData"); mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = near; mr.inputs["From Max"].default_value = far
    mr.inputs["To Max"].default_value = amount
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = hexc(color); em.inputs[1].default_value = .8
    m.cycles.emission_sampling = "NONE"  # otherwise every hazed triangle becomes a light
    mx = nt.nodes.new("ShaderNodeMixShader")
    L.new(cd.outputs["View Distance"], mr.inputs["Value"]); L.new(mr.outputs["Result"], mx.inputs[0])
    L.new(bsdf(m).outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m


# ---------------------------------------------------------------- astronaut
class Astronaut:
    """Chunky toy spaceman, 1.8 units tall, facing -Y. Joints are empties you can rotate."""

    def __init__(s, color="#E8483A", loc=(0, 0, 0), yaw=0., scale=1., visor="#E9A53A", pack=True):
        body = mat("#F1ECE2", .6, bump=.08, bscale=60); acc = mat(color, .5); dark = mat("#3A3D45", .6)
        vis = mat(visor, .06, metal=.9, coat=1.)
        s.root = empty(loc, rot=(0, 0, yaw)); s.root.scale = (scale,) * 3
        s.hips = empty((0, 0, .72), s.root)
        s.torso = empty((0, 0, 0), s.hips)
        sphere(.27, body, (0, 0, .02), (1.02, .86, .72), s.hips)
        lathe([(0, -.05), (.24, -.05), (.3, .05), (.335, .25), (.31, .45), (.22, .56), (0, .58)], acc, parent=s.torso, scale=(1, .84, 1))
        torus(.3, .035, dark, (0, 0, .06), parent=s.torso, scale=(1, .84, 1))
        box((.26, .08, .17), body, (0, -.27, .3), parent=s.torso, bev=.03)
        for i, c in enumerate(["#E8483A", "#5DAE4B", "#3C6FD8"]):
            sphere(.022, mat(c, .3, emit=.4), (-.07 + .07 * i, -.315, .33), parent=s.torso, seg=12)
        box((.16, .02, .035), dark, (0, -.31, .26), parent=s.torso, bev=.008)
        if pack:
            box((.46, .24, .56), body, (0, .34, .3), parent=s.torso, bev=.08)
            box((.3, .06, .12), acc, (0, .47, .36), parent=s.torso, bev=.02)
        s.head = empty((0, 0, .58), s.torso)
        torus(.2, .045, dark, (0, 0, .02), parent=s.head)
        sphere(.34, body, (0, 0, .3), (1, .98, .96), s.head, seg=72)
        sphere(.3, vis, (0, -.085, .31), (.98, .95, .8), s.head, seg=72)
        torus(.262, .03, acc, (0, -.17, .31), (math.pi / 2, 0, 0), s.head, scale=(1, .82, 1))
        for x in (-1, 1):
            cyl(.075, .07, acc, (.33 * x, .02, .3), (0, math.pi / 2, 0), s.head, bev=.015)
        s.arm, s.fore, s.leg, s.shin = {}, {}, {}, {}
        for k, x in (("L", 1), ("R", -1)):
            a = s.arm[k] = empty((.32 * x, 0, .44), s.torso)
            sphere(.125, acc, parent=a, seg=20)
            capsule((0, 0, 0), (.02 * x, 0, -.27), .1, body, a)
            f = s.fore[k] = empty((.02 * x, 0, -.28), a)
            capsule((0, 0, 0), (0, 0, -.22), .09, body, f)
            torus(.088, .022, acc, (0, 0, -.2), parent=f, seg=24, rs=8)
            sphere(.105, dark, (0, 0, -.31), (.9, .9, 1.1), f, seg=20)
            capsule((.0, -.06, -.27), (0, -.13, -.32), .035, dark, f, seg=10)
            l = s.leg[k] = empty((.15 * x, 0, -.06), s.hips)
            capsule((0, 0, 0), (0, 0, -.28), .135, body, l, r2=.12)
            h = s.shin[k] = empty((0, 0, -.29), l)
            capsule((0, 0, 0), (0, 0, -.2), .12, body, h, r2=.125)
            torus(.125, .025, acc, (0, 0, -.12), parent=h, seg=24, rs=8)
            box((.23, .36, .15), dark, (0, -.05, -.3), parent=h, bev=.06)

    def pose(s, **k):
        """pose(armL=(x,y,z), foreR=..., head=..., torso=...) in degrees."""
        for n, v in k.items():
            t = {"arm": s.arm, "for": s.fore, "leg": s.leg, "shi": s.shin}.get(n[:3])
            o = t[n[-1]] if t and n[-1] in "LR" else getattr(s, n)
            o.rotation_euler = [math.radians(a) for a in v]
        return s


def crowd_mesh(positions, rnd, colors=SUITS):
    """Many low-poly cheering spacemen merged into one vertex-coloured mesh."""
    V, F, C = [], [], []

    def add(verts, faces, col):
        b = len(V); V.extend(verts); F.extend([[i + b for i in f] for f in faces]); C.extend([hexc(col)] * len(faces))

    def ball(c, r, sx=1., sz=1., seg=7, rg=4):
        vs = [(c[0], c[1], c[2] - r * sz)]
        for j in range(1, rg):
            a = -math.pi / 2 + math.pi * j / rg
            vs += [(c[0] + r * sx * math.cos(a) * math.cos(2 * math.pi * i / seg), c[1] + r * math.cos(a) * math.sin(2 * math.pi * i / seg), c[2] + r * sz * math.sin(a)) for i in range(seg)]
        vs.append((c[0], c[1], c[2] + r * sz)); fs = []
        for i in range(seg): fs.append([0, 1 + (i + 1) % seg, 1 + i])
        for j in range(rg - 2):
            for i in range(seg):
                a = 1 + j * seg + i; b = 1 + j * seg + (i + 1) % seg; fs.append([a, b, b + seg, a + seg])
        t = len(vs) - 1; o = 1 + (rg - 2) * seg
        for i in range(seg): fs.append([o + i, o + (i + 1) % seg, t])
        return vs, fs

    def limb(p, q, r, seg=5):
        p, q = Vector(p), Vector(q); M = (q - p).to_track_quat("Z", "Y").to_matrix(); vs = []
        for c, k in ((p, 1.), (q, .85)):
            vs += [tuple(c + M @ Vector((r * k * math.cos(2 * math.pi * i / seg), r * k * math.sin(2 * math.pi * i / seg), 0))) for i in range(seg)]
        return vs, [[i, (i + 1) % seg, (i + 1) % seg + seg, i + seg] for i in range(seg)] + [list(range(seg, 2 * seg))]

    for (x, y, z, s) in positions:
        col = rnd.choice(colors); yaw = rnd.uniform(-.7, .7); cy, sy = math.cos(yaw) * s, math.sin(yaw) * s
        parts = [(ball((0, 0, 1.0), .3, 1, 1.15), col), (ball((0, 0, 1.6), .3), "#F1ECE2"), (ball((0, -.13, 1.61), .22), "#D8912E"),
                 (limb((-.14, 0, .8), (-.15, 0, 0), .13), "#E4DED2"), (limb((.14, 0, .8), (.15, 0, 0), .13), "#E4DED2")]
        for sg in (-1, 1):
            up = rnd.random() < .75; a = rnd.uniform(.5, 1.1)
            q = (sg * (.3 + .35 * a * .6), rnd.uniform(-.2, .1), 1.25 + .72) if up else (sg * .5, -.1, .75)
            parts.append((limb((sg * .28, 0, 1.2), q, .09), col))
        for (vs, fs), c in parts:
            add([(x + v[0] * cy - v[1] * sy, y + v[0] * sy + v[1] * cy, z + v[2] * s) for v in vs], fs, c)
    me = bpy.data.meshes.new("crowd"); me.from_pydata(V, [], F); me.polygons.foreach_set("use_smooth", [True] * len(F))
    at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    ln = np.array([len(f) for f in F]); at.data.foreach_set("color", np.repeat(np.array(C, dtype=np.float32), ln, axis=0).ravel())
    me.materials.append(mat_attr())
    return link(bpy.data.objects.new("crowd", me))


def scatter(n, m, seed, xr, yr, rr=(.04, .16), avoid=1.6, zf=None):
    """Pebbles and rocks to break up the ground, instanced from a few shapes."""
    r = random.Random(seed); base = [rock(1, m, (0, 0, -500), k + seed) for k in range(5)]
    for _ in range(n):
        x, y = r.uniform(*xr), r.uniform(*yr)
        if math.hypot(x, y) < avoid: continue
        k = r.uniform(*rr) * (2.2 if r.random() < .08 else 1); z = zf(x, y) if zf else 0
        copy(r.choice(base), (x, y, z + k * .1), (0, 0, r.uniform(0, 6.28)), (k, k * r.uniform(.7, 1.2), k * r.uniform(.5, .9)))

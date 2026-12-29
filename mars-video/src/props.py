"""Props shared by several shots: yurt, ornament, x-ray skeleton, molecules, cricket, soft puffs, thin glass."""
from lib import *

WHITE, BLUE, GOLD, RED = "#F5F1E8", "#1F5FA8", "#F4C543", "#D93A2B"


def horn_curve(n=16):
    """Half of the 'қошқар мүйіз' (ram's horn) motif in the unit square, as (u, v)."""
    p = [(0, -.5), (.02, -.1)]
    for i in range(n):
        a = math.pi * (1.0 - i / (n - 1) * 1.55); r = .24 * (1 - .55 * i / (n - 1))
        p.append((.27 + r * math.cos(a), .2 + r * math.sin(a)))
    return p


def ornament(rfun, zc, size, count, r, m, parent, off=.01, ratio=1.):
    """Repeat the horn motif round a surface of revolution with radius rfun(z)."""
    for i in range(count):
        a0 = 2 * math.pi * i / count
        for sg in (-1, 1):
            pts = []
            for u, v in horn_curve():
                z = zc + v * size; R = rfun(z) + off; a = a0 + sg * u * size * ratio / max(R, .05)
                pts.append((R * math.cos(a), R * math.sin(a), z))
            tube(pts, r, m, parent, res=3)


def puff_mat(color="#FFFFFF", dens=.3, emit=.6):
    k = ("puff", color, dens, emit)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new("puff"); m.use_nodes = True; nt = m.node_tree; L = nt.links
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5
    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "SUBTRACT"; ma.inputs[0].default_value = 1
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = dens
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = hexc(color); em.inputs[1].default_value = emit; mx = nt.nodes.new("ShaderNodeMixShader")
    L.new(lw.outputs["Facing"], ma.inputs[1]); L.new(ma.outputs[0], pw.inputs[0]); L.new(pw.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"; MATS[k] = m
    return m


def glass_mat(tint="#EAF6FF", strength=.25):
    """Thin shell glass: transparent with facing-dependent reflection. Far cheaper than refraction."""
    k = ("glass", tint, strength)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new("glass"); m.use_nodes = True; nt = m.node_tree; L = nt.links
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = hexc(tint)
    gl = nt.nodes.new("ShaderNodeBsdfAnisotropic"); gl.inputs["Roughness"].default_value = .06
    mx = nt.nodes.new("ShaderNodeMixShader")
    sc = nt.nodes.new("ShaderNodeMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = .4
    L.new(lw.outputs["Fresnel"], sc.inputs[0]); L.new(sc.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    MATS[k] = m
    return m


def xray_mat():
    if "xray" in MATS: return MATS["xray"]
    m = bpy.data.materials.new("xray"); m.use_nodes = True; nt = m.node_tree; L = nt.links
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .3
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.26, .36, .62, 1)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = hexc("#2B7BFF"); em.inputs[1].default_value = 1.6
    mx = nt.nodes.new("ShaderNodeMixShader")
    L.new(lw.outputs["Facing"], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"; MATS["xray"] = m
    return m


class XrayAstronaut(Astronaut):
    """Astronaut whose suit can flip to an x-ray shell with a skeleton inside."""

    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.suit = [o for o in subtree(s.root) if o.type == "MESH"]; s.orig = [o.data.materials[0] for o in s.suit]
        for o, m in zip(s.suit, s.orig): o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m
        b = mat("#EAF4FF", .5, emit=5.); b.cycles.emission_sampling = "NONE"; dk = mat("#04070F", .9); s.bones = []
        B = s.bones.append
        def bone(p, q, r, par):
            B(capsule(p, q, r, b, par, seg=10)); B(sphere(r * 1.75, b, p, parent=par, seg=12)); B(sphere(r * 1.75, b, q, parent=par, seg=12))
        B(sphere(.2, b, (0, -.03, .36), (.95, 1, .98), s.head, seg=24)); B(box((.22, .2, .12), b, (0, -.08, .18), parent=s.head, bev=.04))
        for x in (-1, 1): B(sphere(.062, dk, (.078 * x, -.185, .345), (1, .7, 1.1), s.head, seg=14))
        B(sphere(.03, dk, (0, -.215, .26), (.8, .7, 1.3), s.head, seg=10))
        for i in range(5): B(box((.028, .03, .05), dk if i % 2 else b, (-.06 + .03 * i, -.185, .175), parent=s.head, bev=.006))
        for i in range(8): B(cyl(.04, .055, b, (0, .06, .0 + i * .075), parent=s.torso, seg=14, bev=.012))
        for i in range(5):
            w = .15 + .035 * math.sin((i + 1) / 6 * math.pi) * 1.6
            B(torus(w, .017, b, (0, 0, .2 + i * .07), (.2, 0, 0), s.torso, seg=26, rs=8, scale=(1, .72, 1)))
        B(capsule((0, -.14, .2), (0, -.13, .47), .022, b, s.torso, seg=10)); B(capsule((-.28, 0, .47), (.28, 0, .47), .022, b, s.torso, seg=10))
        B(torus(.13, .04, b, (0, .02, -.02), (.5, 0, 0), s.hips, seg=24, rs=8, scale=(1.15, .8, 1)))
        for kk, x in (("L", 1), ("R", -1)):
            bone((0, 0, 0), (.02 * x, 0, -.25), .026, s.arm[kk]); bone((0, 0, 0), (0, 0, -.22), .022, s.fore[kk])
            for j in range(4): B(capsule((-.045 + .03 * j, 0, -.27), (-.06 + .04 * j, -.01, -.37), .011, b, s.fore[kk], seg=8))
            bone((0, 0, 0), (0, 0, -.26), .033, s.leg[kk]); bone((0, 0, 0), (0, 0, -.22), .028, s.shin[kk])
            B(box((.1, .26, .05), b, (0, -.06, -.31), parent=s.shin[kk], bev=.02))
        s.state = None; s.xray(False)

    def xray(s, on):
        if on == s.state: return
        s.state = on; x = xray_mat()
        for o, m in zip(s.suit, s.orig): o.material_slots[0].material = x if on else m
        for o in s.bones: o.hide_render = not on


def yurt(loc=(0, 0, 0), s=1., yaw=0., glow=True, detail=True):
    """Киіз үй: felt walls, ornament band, wooden door, shanyraq crown."""
    r = empty(loc, rot=(0, 0, yaw)); r.scale = (s,) * 3
    felt = mat("#EFE6D3", .95, bump=.25, bscale=25); red = mat("#B5302A", .85); gold = mat("#E2A93B", .6); wood = mat("#7A4324", .7)
    lathe([(1.5, 0), (1.56, .5), (1.52, 1.15), (1.3, 1.45), (.85, 1.85), (.42, 2.08), (.36, 2.1)], felt, parent=r, seg=64, ang=60)
    lathe([(1.575, .98), (1.55, 1.18)], red, parent=r, seg=64); lathe([(1.545, .02), (1.575, .2)], red, parent=r, seg=64)
    if detail: ornament(lambda z: 1.56 - max(0, z - .5) * .06, .62, .5, 14, .02, red, r, off=.02)
    for i in range(14):
        a = 2 * math.pi * i / 14
        tube([(1.45 * math.cos(a), 1.45 * math.sin(a), 1.3), (.9 * math.cos(a), .9 * math.sin(a), 1.86), (.42 * math.cos(a), .42 * math.sin(a), 2.12)], .018, gold, r, res=4)
    torus(.38, .045, wood, (0, 0, 2.12), parent=r)
    for i in range(4):
        a = math.pi * i / 4; c, q = math.cos(a) * .37, math.sin(a) * .37
        tube([(-c, -q, 2.13), (0, 0, 2.27), (c, q, 2.13)], .02, wood, r, res=6)
    d = empty((0, -1.5, 0), r)
    box((.8, .16, 1.15), wood, (0, 0, .57), parent=d, bev=.03)
    dm = mat("#FF9A3C", .5, emit=1.3) if glow else mat("#5A2F1A", .7)
    box((.58, .1, .96), dm, (0, -.05, .52), parent=d, bev=.02)
    for x in (-1, 1): box((.07, .05, 1.05), gold, (.34 * x, -.1, .56), parent=d, bev=.01)
    return r


def molecule(kind, scale=1.):
    """'CO2', 'O2' or 'CO' as a joined ball model."""
    c, o = mat("#30343D", .25, coat=.6), mat("#E23B2E", .25, coat=.6); r = empty()
    if kind == "CO2": sphere(.2, c, parent=r); sphere(.17, o, (.29, 0, 0), parent=r); sphere(.17, o, (-.29, 0, 0), parent=r)
    elif kind == "O2": sphere(.18, o, (.13, 0, 0), parent=r); sphere(.18, o, (-.13, 0, 0), parent=r)
    else: sphere(.19, c, (-.12, 0, 0), parent=r); sphere(.17, o, (.15, 0, 0), parent=r)
    j = join(r); j.scale = (scale,) * 3
    return j


def tree(loc, s=1., seed=0, parent=None):
    rr = random.Random(seed); r = empty(loc, parent); r.scale = (s,) * 3
    capsule((0, 0, 0), (0, 0, 1.0), .09, mat("#6B4428", .9), r, r2=.06)
    for i in range(6):
        a = i * 1.05; g = mat(rr.choice(["#3E8B3C", "#55A443", "#2F7436"]), .8, bump=.6, bscale=9)
        sphere(rr.uniform(.34, .48), g, (.32 * math.cos(a) * (i > 0), .32 * math.sin(a) * (i > 0), 1.25 + rr.uniform(-.12, .35)), parent=r, seg=16)
    return r


class Cricket:
    def __init__(s, loc, yaw, scale=1., tilt=0.):
        b = mat("#8A4E1F", .32, coat=.6); d = mat("#5B3012", .35, coat=.6); k = mat("#0D0906", .1)
        s.root = empty(loc, rot=(tilt, 0, yaw)); s.root.scale = (scale,) * 3; r = s.root
        sphere(.2, b, (0, .25, .2), (.85, 1.9, .8), r); sphere(.2, d, (0, -.13, .24), (.95, .85, .92), r)
        for i in range(4): torus(.155 - .012 * i, .014, d, (0, .12 + .13 * i, .2), (math.pi / 2, 0, 0), r, seg=24, rs=6, scale=(1.02, .95, 1))
        s.head = empty((0, -.3, .27), r); sphere(.15, b, (0, -.04, 0), (1, .9, 1.05), s.head)
        for x in (-1, 1):
            sphere(.058, k, (.105 * x, -.1, .05), parent=s.head, seg=16); sphere(.016, mat("#FFFFFF", .3, emit=2.), (.125 * x, -.148, .075), parent=s.head, seg=8)
        s.ant = []
        for x in (-1, 1):
            a = empty((.05 * x, -.12, .1), s.head); tube([(0, 0, 0), (.1 * x, -.18, .28), (.26 * x, -.5, .34)], .009, d, a); s.ant.append(a)
        for x in (-1, 1):
            for y0, y1 in ((-.18, -.32), (.02, .02)):
                capsule((.13 * x, y0, .18), (.32 * x, y1, .22), .025, d, r, seg=8); capsule((.32 * x, y1, .22), (.4 * x, y1 - .04, .0), .017, d, r, seg=8)
            capsule((.13 * x, .15, .2), (.33 * x, .42, .52), .065, b, r, r2=.035, seg=12); capsule((.33 * x, .42, .52), (.36 * x, .72, .02), .024, d, r, seg=8)

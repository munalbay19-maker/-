"""Nine shots. Each builder returns update(t, d): t seconds into the shot, d its length."""
from lib import *

SCENES = {}


def scene(n):
    def deco(f): SCENES[n] = f; return f
    return deco


@scene("crowd")
def crowd():
    world_gradient("#E3B58C", "#8E6148", .75, mid="#C99470"); sun(4.2, (52, 0, 38))
    rnd = random.Random(5); g = mars_ground()

    def h(x, y):  # gentle amphitheatre behind the plaza
        return 15 * ease((y - 14) / 75) + .25 * fbm(x, y, .12)
    bm = bmesh.new(); N = 130; vs = []
    for j in range(N + 1):
        for i in range(N + 1):
            x = -70 + 140 * i / N; y = -14 + 124 * j / N; vs.append(bm.verts.new((x, y, h(x, y))))
    for j in range(N):
        for i in range(N):
            a = j * (N + 1) + i; bm.faces.new((vs[a], vs[a + 1], vs[a + N + 2], vs[a + N + 1]))
    from_bm(bm, g)
    L = 10; pos = [[] for _ in range(L)]; k = 0
    y = 7.5
    while y < 100:
        step = 1.02 + y * .006; w = min(66, 5 + y * .62); x = -w
        while x < w:
            px, py = x + rnd.uniform(-.3, .3), y + rnd.uniform(-.3, .3)
            if not (abs(px) < 1.7 - py * .02 and py < 26): pos[k % L].append((px, py, h(px, py) - .02, rnd.uniform(.88, 1.1))); k += rnd.randint(1, 3)
            x += step
        y += step * .95
    layers = [crowd_mesh(p, rnd) for p in pos]
    haze(mat_attr(), "#D9A67E", 22, 125, .62); haze(g, "#D9A67E", 22, 125, .62)
    heroes = []
    for i, (x, y, c) in enumerate([(-1.5, 1.2, "#3C6FD8"), (1.55, .5, "#F4C543"), (-2.5, 4.0, "#F07F2E"), (2.5, 3.6, "#2FA7A0"), (-1.7, 6.3, "#D94F8A"), (1.75, 6.4, "#E8483A"), (3.5, 6.1, "#7E57C2"), (-3.6, 6.7, "#5DAE4B")]):
        a = Astronaut(c, (x, y, h(x, y)), yaw=math.pi + rnd.uniform(-.5, .5)); heroes.append(a)
    lead = Astronaut("#E8483A", (.05, 2.6, 0), yaw=math.pi + .1)
    # flag in the leader's hand
    fl = empty((0, 0, -.32), lead.fore["R"]); cyl(.022, 2.3, mat("#D9D4C8", .4, .6), (0, 0, -.75), parent=fl)
    bm = bmesh.new(); gv = [[bm.verts.new((i / 14 * 1.15, 0, -1.9 + j * .7)) for j in range(2)] for i in range(15)]
    for a, b in zip(gv, gv[1:]): bm.faces.new((a[0], b[0], b[1], a[1]))
    flag = from_bm(bm, mat("#F4C543", .7), parent=fl); fv = [v.co.copy() for v in flag.data.vertices]
    scatter(260, g, 3, (-6, 6), (-3, 9), (.025, .1), .0, h); cam = camera(24, 5.6)

    def up(t, d):
        for i, l in enumerate(layers): l.location.z = .22 * abs(math.sin(t * 6.5 + i * 1.7)); l.location.x = .05 * math.sin(t * 5 + i)
        for i, a in enumerate(heroes):
            s = math.sin(t * 8 + i * 1.3)
            a.root.location.z = max(0, s) * .16
            a.pose(armL=(0, -150 + 14 * s, 0), armR=(0, 150 + 14 * s, 0), foreL=(0, -14, 0), foreR=(0, 14, 0), legL=(8 * s, 0, 0), legR=(-8 * s, 0, 0))
        w = math.sin(t * 9)
        lead.root.location.y = 2.6 + t * .75
        lead.pose(armR=(0, 168, 0), armL=(30 * w, 0, 0), legL=(26 * w, 0, 0), legR=(-26 * w, 0, 0), shinL=(max(0, -w) * 35, 0, 0), shinR=(max(0, w) * 35, 0, 0))
        for v, o in zip(flag.data.vertices, fv): v.co.y = .1 * o.x * math.sin(o.x * 6 - t * 12)
        flag.data.update()
        k = ramp(t, 0, d)
        aim(cam, (.25 * math.sin(k * 2), lerp(-2.6, -4.4, k), lerp(1.25, 4.6, k)), (0, lerp(6, 14, k), lerp(1.9, 2.6, k)), focus=(0, 4, 1))
    return up


from props import *

# Beats inside each shot, in seconds. Re-timed from the recorded narration by timeline.py (cues.json).
CUES = {"tea": dict(pour=2.2, boil=3.4, freeze=5.2), "xray": dict(flash=1.1), "oxygen": dict(on=.6),
        "food": dict(lift=.9), "pipe": dict(burst=.5, call=2.2)}
import json, os
_c = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cues.json")
if os.path.exists(_c):
    for _k, _v in json.load(open(_c)).items(): CUES.setdefault(_k, {}).update(_v)


def hills_bg(color="#D9A67E", seed=3., hills=16, amp=.5, near=25, far=130, flat=6., center=(0, 0)):
    g = haze(mars_ground(), color, near, far, .8)
    return terrain(150, 190, amp, g, flat=flat, hills=hills, seed=seed, center=center)


@scene("tea")
def tea():
    q = CUES["tea"]
    world_gradient("#E0B089", "#8A5E47", .8, mid="#C48E6A"); sun(4., (48, 0, 40)); area((-6, -5, 5), (0, 0, 1), 260, 4, "#BFD8FF")
    t0 = hills_bg(hills=26); t0.location = (0, 0, -9); t0.scale = (3, 3, 3)
    # low round table (дастарқан)
    lathe([(0, -.3), (4.2, -.3), (4.35, -.2), (4.35, -.08), (4.25, 0), (0, 0)], mat("#B5302A", .55, coat=.3), seg=96)
    lathe([(3.72, .006), (4.05, .006)], mat(GOLD, .5), seg=96)
    porc = mat(WHITE, .18, coat=1.); blue = mat(BLUE, .3, coat=.6)
    def R(z): return .52 + .72 * (max(0, z - .12) / 1.05) ** .62
    zs = np.linspace(.12, 1.17, 16)
    prof = [(0, .04), (.42, .04), (.46, 0), (.52, 0), (.52, .12)] + [(R(z), z) for z in zs[1:]]
    prof += [(R(1.17) - .05, 1.19)] + [(R(z) - .07, z) for z in zs[::-1][1:]] + [(0, .16)]
    cup = empty(); lathe(prof, porc, parent=cup, seg=96)
    torus(R(1.17) - .02, .028, mat("#D9A63A", .25, .9), (0, 0, 1.18), parent=cup, seg=72); torus(R(.3) + .005, .014, blue, (0, 0, .3), parent=cup, seg=72)
    ornament(R, .74, .62, 9, .02, blue, cup, off=.012)
    tm = mat("#B4581A", .1, coat=1., key="tea"); tb = bsdf(tm)
    surf = lathe([(0, 0), (.5, .0), (.96, 0), (1., -.02)], tm, seg=64)
    rnd = random.Random(2)
    bub = [(sphere(1, tm, seg=16), rnd.uniform(0, 6.28), rnd.uniform(0, .85) ** .6, rnd.uniform(.035, .1), rnd.random()) for _ in range(75)]
    st = puff_mat("#FFFFFF", .34, .9)
    steam = [(sphere(1, st, seg=20), rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.random(), rnd.uniform(.35, .7)) for _ in range(18)]
    ice = mat("#BFE6F7", .12, coat=1., sss=.3, key="ice"); spikes = []
    for i in range(30):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .95); L = rnd.uniform(.35, 1.0) * (1.25 - r * .6)
        s = cyl(.17, L, ice, seg=6, r2=.02); s.data.transform(Matrix.Translation((0, 0, L / 2)))
        s.location = (r * math.cos(a), r * math.sin(a), 1.0); s.rotation_euler = Euler((0, r * rnd.uniform(.3, .95), 0)).to_matrix().to_4x4().to_euler(); s.rotation_euler = (0, r * .8, a)
        spikes.append((s, rnd.uniform(0, .3)))
    drips = []
    for i in range(16):
        a = 2 * math.pi * i / 16 + rnd.uniform(-.1, .1); L = rnd.uniform(.25, .6)
        s = cyl(.07, L, ice, (1.24 * math.cos(a), 1.24 * math.sin(a), 1.2), (math.pi, 0, 0), seg=8, r2=.004); s.data.transform(Matrix.Translation((0, 0, L / 2))); drips.append((s, rnd.uniform(0, .25)))
    # teapot
    pot = empty((0, 0, 0)); en = mat("#2FA7A0", .2, coat=1.)
    lathe([(0, 0), (.75, 0), (1.05, .35), (1.1, .75), (.9, 1.2), (.55, 1.42), (.5, 1.46), (0, 1.62)], en, parent=pot, seg=64, ang=70)
    sphere(.13, mat(GOLD, .3, .6), (0, 0, 1.7), parent=pot); torus(.53, .035, mat(GOLD, .3, .6), (0, 0, 1.45), parent=pot)
    tube([(-.95, 0, .45), (-1.45, 0, .75), (-1.6, 0, 1.25), (-1.95, 0, 1.5)], .15, en, pot, res=12)
    torus(.5, .085, en, (1.05, 0, .8), (math.pi / 2, 0, 0), pot, scale=(1, 1.15, 1))
    ornament(lambda z: 1.1 - abs(z - .65) * .28, .68, .62, 8, .024, mat(WHITE, .3), pot, off=.02)
    stream = cyl(1, 1, tm, seg=16)
    # plate of бауырсақ
    lathe([(0, .03), (.6, .03), (.95, .16), (.98, .2), (.9, .18), (.6, .07), (0, .07)], porc, (1.75, -1.5, 0), seg=64); dough = mat_noise("#C9782C", "#E9A94F", scale=2.4, bump=.12, bscale=9., rough=.4)
    for i in range(13): r, a = (.55, i * .785) if i < 8 else ((.27, i * 1.26) if i < 12 else (0, 0)); sphere(.26, dough, (1.75 + r * math.cos(a), -1.5 + r * math.sin(a), .24 if i < 8 else (.5 if i < 12 else .72)), (1.05, .95, .82), seg=24, rot=(rnd.random(), rnd.random(), rnd.random()))
    # thermometer
    th = empty((-1.5, 2.3, 0), rot=(0, 0, .1)); box((1.0, .16, 3.9), mat(WHITE, .5), (0, .1, 2.0), parent=th, bev=.12)
    cyl(.1, 2.6, mat("#C9D3DC", .2), (0, -.02, 2.2), parent=th, bev=.05); sphere(.24, mat("#2C6BE0", .2, coat=1), (0, -.04, .75), parent=th)
    flu = cyl(.075, 1, mat("#2C6BE0", .2, coat=1), parent=th); flu.data.transform(Matrix.Translation((0, 0, .5))); flu.location = (0, -.09, .8)
    for i in range(9): box((.18, .03, .035), mat("#3A3D45", .6), (.27, 0, 1.15 + i * .28), parent=th, bev=.005)
    sign = empty((0, -.1, 4.35), th); box((1.75, .14, .72), mat("#1D4FA0", .4), parent=sign, bev=.1); text("−60°C", .52, mat("#FFFFFF", .5, emit=1.), (0, -.09, 0), parent=sign, depth=.01)
    guest = Astronaut("#F07F2E", (1.95, 5.4, -2.0), yaw=-.25, scale=2.6)
    cam = camera(42, 1.1)

    def up(t, d):
        p0, bo, fr = q["pour"], q["boil"], q["freeze"]; lvl = lerp(.35, 1.0, ramp(t, p0, bo + .2)); z = lvl
        ky = ramp(t, p0 - .9, p0 - .15) * (1 - ramp(t, bo + .25, bo + .9)); tilt = ramp(t, p0 - .35, p0) * (1 - ramp(t, bo + .1, bo + .4))
        pot.location = (lerp(5.5, 2.15, ky), 0, lerp(4.2, 2.35, ky)); pot.rotation_euler = (0, -.62 * tilt, 0)
        bpy.context.view_layer.update(); tip = pot.matrix_world @ Vector((-1.97, 0, 1.5))
        on = p0 < t < bo + .22; stream.hide_render = not on
        if on: stream.scale = (.075, .075, max(.1, tip.z - z)); stream.location = (tip.x + .02, tip.y, (tip.z + z) / 2 - .04)
        k = ramp(t, fr, fr + .35); c = [lerp(a, b, k) for a, b in zip(hexc("#B4581A"), hexc("#BFE6F7"))]; tb.inputs["Base Color"].default_value = c
        surf.scale = (R(z) - .08, R(z) - .08, 1); surf.location.z = z; surf.hide_render = t < p0 + .05
        boil = ramp(t, bo - .5, bo) * (1 - ramp(t, fr, fr + .2))
        for o, a, r, s, ph in bub:
            u = (t * 2.3 + ph) % 1; w = math.sin(math.pi * u) * boil; o.hide_render = w < .03
            rr = r * (R(z) - .2); o.location = (rr * math.cos(a + ph), rr * math.sin(a + ph), z - .01 + .1 * u * boil); o.scale = (s * w * 1.25,) * 3
        for o, x, y, ph, s in steam:
            u = (t * .75 + ph) % 1; w = boil * math.sin(math.pi * u); o.hide_render = w < .03
            o.location = (x * (.7 + u) + .2 * math.sin(t * 2 + ph * 9), y, z + .2 + 2.6 * u); o.scale = (s * (.45 + u) * w ** .4,) * 3
        for s, dl in spikes: v = pop(t, fr + dl, .3); s.hide_render = v <= 0; s.scale = (max(v, .001),) * 3
        for s, dl in drips: v = pop(t, fr + .15 + dl, .4); s.hide_render = v <= 0; s.scale = (max(v, .001),) * 3
        sh = max(0, 1 - (t - fr) / .4) * (t > fr); cup.location.x = .03 * sh * math.sin(t * 70)
        flu.scale = (1, 1, lerp(2.5, .35, ramp(t, .3, q.get("sign", 1.2) + .1))); v = pop(t, q.get("sign", 1.2), .4); sign.scale = (max(v, .001),) * 3; sign.hide_render = v <= 0
        a = ramp(t, fr, fr + .3); c = ramp(t, .2, .8) * (1 - a); j = c * math.sin(t * 62)  # hugging himself and shivering until the tea freezes
        guest.pose(armL=(lerp(0, -38, c), lerp(-150, 4, c) + 2 * j, 0), armR=(lerp(0, -38, c), lerp(150, -4, c) + 2 * j, 0), foreL=(-62 * c, 62 * c, 0), foreR=(-62 * c, -62 * c, 0), head=(12 * c + 1.5 * j, 0, 8 * math.sin(t * 2.4) + 3 * j)) if t > .8 or a else guest.pose(armL=(-38 * c, -30 + 34 * c, 0), armR=(-38 * c, 30 - 34 * c, 0), foreL=(-62 * c, 62 * c, 0), foreR=(-62 * c, -62 * c, 0), head=(12 * c, 0, 8 * math.sin(t * 2.4)))
        guest.root.location.x = 1.95 + .018 * j
        k = ramp(t, 0, d); aim(cam, (lerp(-.9, .5, k), lerp(-10.2, -8.6, k), lerp(3.3, 2.9, k)), (lerp(-.1, .08, k), 0, lerp(1.75, 1.5, k)), focus=(0, -.6, 1))
    return up


@scene("xray")
def xray():
    q = CUES["xray"]
    world_gradient("#B07A5C", "#4A2E2A", .55, mid="#8A5A48"); sun(2.4, (55, 0, 30)); hills_bg("#A87658", seed=8., hills=20)
    rnd = random.Random(4); g = mars_ground()
    for i in range(16):
        a, r = rnd.uniform(.4, 2.7), rnd.uniform(6, 20); rock(rnd.uniform(.3, 1.1), g, (r * math.cos(a), r * math.sin(a), .1), i)
    scatter(240, g, 5, (-6, 6), (-4, 9)); yurt((-3.6, 9.5, 0), 1.5, .25, detail=False); yurt((4.6, 13, 0), 1.6, -.2, detail=False)
    A = [XrayAstronaut("#E8483A", (0, 0, 0)), XrayAstronaut("#2FA7A0", (-1.35, 1.9, 0), yaw=.12), XrayAstronaut("#F4C543", (1.4, 2.1, 0), yaw=-.12)]
    ray = mat("#CFE4FF", .5, emit=7.); ray.cycles.emission_sampling = "NONE"; dv = Vector((-.42, -.05, -1)).normalized(); rays = []
    for i in range(26):
        o = capsule((0, 0, 0), dv * rnd.uniform(.7, 1.8), .011, ray, seg=8); rays.append((o, rnd.uniform(-1.6, 4), rnd.uniform(-1.5, 5), rnd.random()))
    fl = area((0, -3, 5), (0, 1, 1), 0, 3, "#7FB2FF"); cam = camera(34, 4)

    def up(t, d):
        fx = q["flash"]; x = t > fx + .22 or fx < t < fx + .09
        for i, a in enumerate(A):
            a.xray(x); w = math.sin(t * 7.2 + i * .35); w2 = math.sin(t * 14.4 + i * .7)
            a.hips.location = (.09 * w, 0, .70 + .035 * w2)
            a.pose(torso=(4, 9 * w, 5 * w), head=(0, -8 * w, 14 * w), legL=(-14 - 9 * w, 5, 0), shinL=(24 + 12 * w, 0, 0), legR=(-14 + 9 * w, -5, 0), shinR=(24 - 12 * w, 0, 0),
                   armL=(-8, -78 + 24 * w, 0), foreL=(-16, -46 + 34 * w2, 0), armR=(-8, 78 + 24 * w, 0), foreR=(-16, 46 + 34 * w2, 0))
        for o, rx, ry, ph in rays:
            u = (t * 1.9 + ph) % 1; o.location = (rx - dv.x * -3 + dv.x * 9 * u + 1.2, ry, 6.5 + dv.z * 7.5 * u)
        fl.data.energy = 900 * max(0, 1 - abs(t - fx - .05) / .12) + (90 if x else 0)
        k = ramp(t, 0, d); aim(cam, (lerp(-.9, .7, k), lerp(-6.2, -4.7, k), lerp(1.0, 1.35, k)), (0, .6, lerp(1.3, 1.2, k)), focus=(0, 0, 1.2))
    return up


@scene("cave")
def cave():
    world_gradient("#E0B089", "#8A5E47", .7, mid="#C48E6A"); sun(3.6, (50, 0, 30)); rnd = random.Random(7)
    W, TZ, RX, RZ, FZ = 60, -7.2, 5.2, 3.9, -9.6
    # terrain block cut open at the front, tunnel carved with a boolean
    soil = mars_ground()
    bas = mat_noise("#4A2E26", "#7A4B38", scale=.6, c3="#5E3A2D", bump=.9, bscale=2.2)
    bm = bmesh.new(); nx, ny = 120, 60; top = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -W / 2 + W * i / nx; y = j / ny * 60; top.append(bm.verts.new((x, y, .35 * fbm(x, y, .15, seed=2) * (1 if j else .6) + max(0, y - 14) * .1 * (1 + fbm(x, y, .05)))))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; bm.faces.new((top[a], top[a + 1], top[a + nx + 2], top[a + nx + 1]))
    from_bm(bm, soil)
    # front wall with an elliptical opening: strips between the ellipse and the outer frame
    def ell(a, k=1.): n = 1 + .05 * math.sin(3 * a + 1) + .03 * math.sin(7 * a); return RX * n * k * math.cos(a), max(FZ, TZ + RZ * n * k * math.sin(a))
    strata = bpy.data.materials.new("strata"); strata.use_nodes = True; nt = strata.node_tree; L = nt.links; b = bsdf(strata)
    ge = nt.nodes.new("ShaderNodeNewGeometry"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .35
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 1.6; mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -17; mr.inputs["From Max"].default_value = 1.5; r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; e = r.color_ramp.elements
    e[0].color = hexc("#4A3028"); e[1].color = hexc("#C07A4C"); e[1].position = .97
    for p, c in ((.12, "#6B4334"), (.2, "#54372D"), (.3, "#7C4E3B"), (.36, "#8E5C45"), (.5, "#6F4635"), (.6, "#96634A"), (.72, "#B27C5B"), (.79, "#8F5B42"), (.845, "#C08A66"), (.905, "#A46C4C")): x = e.new(p); x.color = hexc(c)
    L.new(ge.outputs["Position"], sx.inputs[0]); L.new(ge.outputs["Position"], no.inputs["Vector"]); L.new(no.outputs[0], ad.inputs[0]); L.new(sx.outputs["Z"], ad.inputs[2])
    L.new(ad.outputs[0], mr.inputs["Value"]); L.new(mr.outputs["Result"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .95
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 2.5; n2.inputs["Detail"].default_value = 8; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .8
    L.new(ge.outputs["Position"], n2.inputs["Vector"]); L.new(n2.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    bm = bmesh.new(); N = 240; K = 14; rings = []
    for k in range(K + 1):
        ring = []
        for i in range(N):
            a = 2 * math.pi * i / N; ex, ez = ell(a); c, s = math.cos(a), math.sin(a)
            m = min((W / 2) / max(abs(c), 1e-6), ((0 - TZ) if s > 0 else 14) / max(abs(s), 1e-6)); ox, oz = c * m, TZ + s * m
            u = (k / K) ** 1.6; x, z = lerp(ex, ox, u), lerp(ez, oz, u); y = -.25 * fbm(x, z, .5, seed=4) * min(1, u * 4) * (u < 1)
            if k == K and s > 0 and abs(oz) < .01: z = .35 * fbm(x, 0, .15, seed=2) * .6
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for A, B in zip(rings, rings[1:]):
        for i in range(N): bm.faces.new((A[i], A[(i + 1) % N], B[(i + 1) % N], B[i]))
    from_bm(bm, strata)
    bm = bmesh.new(); rings = []
    for k in range(40):
        y = k * 1.1; ring = []
        for i in range(100):
            a = 2 * math.pi * i / 100; j = 1 + (.07 * fbm(math.cos(a) * 3 + 9, y * .5 + math.sin(a) * 3, .8) if k else 0); x, z = ell(a, j); ring.append(bm.verts.new((x + 1.2 * math.sin(y * .05) * (k > 0), y, z)))
        rings.append(ring)
    for A, B in zip(rings, rings[1:]):
        for i in range(100): bm.faces.new((A[i], B[i], B[(i + 1) % 100], A[(i + 1) % 100]))
    bm.faces.new(rings[-1]); from_bm(bm, bas)
    # street
    box((9.4, 44, .3), mat_noise("#6E5A50", "#8D7466", 1.2, bump=.3), (0, 22, FZ - .11), bev=.0); box((2.6, 44, .06), mat("#B79C84", .8), (0, 22, FZ + .05), bev=.0)
    pal = ["#E07B4C", "#F0C36A", "#5BA7A0", "#D9604F", "#EFE6D3", "#6C8CC4"]; win = mat("#FFD48A", .5, emit=2.6); win.cycles.emission_sampling = "NONE"
    for side in (-1, 1):
        y = 1.4
        while y < 36:
            w, dp, h = rnd.uniform(1.4, 1.7), rnd.uniform(2.0, 2.8), rnd.uniform(1.7, 3.0); x = side * 3.15; c = mat(rnd.choice(pal), .75)
            if rnd.random() < .3 and y > 3: yurt((x, y + dp / 2, FZ), .78, side * -math.pi / 2 * -1, detail=False)
            else:
                box((w, dp, h), c, (x, y + dp / 2, FZ + h / 2), bev=.06); box((w + .16, dp + .16, .12), mat("#F5F1E8", .7), (x, y + dp / 2, FZ + h), bev=.04)
                for fl in range(int(h // .85)):
                    for j in range(2):
                        box((.05, .42, .46), win, (x - side * (w / 2 + .01), y + dp * (.28 + .44 * j), FZ + .55 + fl * .85), bev=.01)
                    if y < 2: [box((.4, .05, .46), win, (x + (j - .5) * .7, y - .01, FZ + .55 + fl * .85), bev=.01) for j in range(2)]
            if rnd.random() < .8: tree((side * 1.72, y + dp + .15, FZ), rnd.uniform(.62, .85), int(y * 10))
            y += dp + rnd.uniform(.5, .8)
    bulb = mat("#FFDFA6", .5, emit=9.); bulb.cycles.emission_sampling = "NONE"
    for k in range(7):
        y0 = 1.2 + k * 4; tube([(-3.4, y0, FZ + 3.3), (0, y0 + .6, FZ + 2.7), (3.4, y0 + 1.2, FZ + 3.3)], .014, mat("#2A2422", .8))
        for j in range(9): u = j / 8; sphere(.07, bulb, (-3.4 + 6.8 * u, y0 + 1.2 * u, FZ + 3.24 - .57 * 4 * u * (1 - u)), seg=10)
    for y in (2.5, 9, 17, 26): point((0, y, FZ + 4.6), 420, .7, "#FFD9A0")
    pos = [[(rnd.uniform(-1.1, 1.1), rnd.uniform(1, 26), FZ + .05, .42) for _ in range(9)] for _ in range(4)]; ppl = [crowd_mesh(p, rnd) for p in pos]
    # surface: airlock, dish, astronaut, rays that stop at the ground
    metal = mat("#D8DCE2", .3, .7); sphere(1.1, mat("#EDEFF2", .4), (-2.2, 2.2, 0)); torus(1.12, .09, mat("#E8483A", .5), (-2.2, 2.2, .1))
    box((.9, .3, 1.0), mat("#3A3D45", .5), (-2.2, 1.12, .42), bev=.1); box((.5, .3, .7), mat("#FF9A3C", .5, emit=1.2), (-2.2, 1.04, .4), bev=.08); scatter(140, soil, 9, (-7, 7), (.3, 9), (.04, .15), .1, lambda x, y: .35 * fbm(x, y, .15, seed=2))
    cyl(.05, 1.4, metal, (2.9, 3, .7)); lathe([(0, 0), (.4, .06), (.75, .25), (.95, .5)], metal, (2.9, 3, 1.4), (.6, .5, 0))
    man = Astronaut("#3C6FD8", (.6, 1.2, .1), yaw=.2, scale=.8)
    ray = mat("#CFE4FF", .5, emit=6.); ray.cycles.emission_sampling = "NONE"; dv = Vector((-.3, 0, -1)).normalized()
    rays = [(capsule((0, 0, 0), -dv * rnd.uniform(.7, 1.6), .02, ray, seg=8), sphere(.16, puff_mat("#BFD8FF", .9, 3.), seg=12), rnd.uniform(-5, 5), rnd.uniform(.3, 4), rnd.random()) for _ in range(20)]
    cam = camera(30)

    def up(t, d):
        for o, s, x, y, ph in rays:
            u = (t * 1.5 + ph) % 1; hit = u > .8; o.hide_render = hit; s.hide_render = not hit
            o.location = Vector((x, y, .1)) - dv * 9 * (1 - u / .8); s.location = (x, y, .12); s.scale = (1 + 7 * (u - .8),) * 3
        for i, p in enumerate(ppl): p.location = (0, (-1) ** i * t * .35, .05 * abs(math.sin(t * 8 + i)))
        s = math.sin(t * 6); man.pose(armR=(0, 150 + 18 * s, 0), armL=(0, -20, 0), head=(-10, 0, 0))
        k = ramp(t, .15, d * .82); aim(cam, (lerp(1.6, 0, k), lerp(-15.5, -8.6, k), lerp(-1.2, -6.9, k)), (0, 6, lerp(-2.6, -7.5, k)))
    return up


@scene("oxygen")
def oxygen():
    q = CUES["oxygen"]
    world_gradient("#E3B58C", "#8E6148", .8, mid="#C99470"); sun(4., (50, 0, -38)); hills_bg(seed=12., hills=22); rnd = random.Random(3)
    gold = mat("#F0CC78", .24, .9); dk = mat("#33363E", .5, .3); st = mat("#D8DCE2", .28, .85)
    box((2.3, 1.7, 1.9), gold, (0, 0, 1.25), bev=.14); box((2.5, 1.9, .3), dk, (0, 0, .2), bev=.08)
    for x in (-.9, .9):
        for y in (-.65, .65): cyl(.13, .4, dk, (x, y, .05))
    torus(.5, .07, st, (-.42, -.87, 1.35), (math.pi / 2, 0, 0)); core = mat("#FF6A14", .5, emit=1., key="core"); cyl(.47, .06, core, (-.42, -.86, 1.35), (math.pi / 2, 0, 0))
    coil = [torus(.12 + .1 * i, .025, mat("#FFC36B", .5, emit=2.4), (-.42, -.9, 1.35), (math.pi / 2, 0, 0)) for i in range(4)]
    box((.8, .06, .5), dk, (.62, -.86, 1.62), bev=.05); text("O₂", .34, mat("#8CF0B0", .5, emit=3.), (.62, -.9, 1.6))
    lights = [sphere(.055, mat(c, .4, emit=2.), (.4 + .22 * i, -.88, 1.1), seg=14) for i, c in enumerate(("#5DE07A", "#F4C543", "#5DE07A"))]
    # intake funnel, fan, outlet to the greenhouse
    lathe([(.3, 0), (.32, .3), (.72, .85), (.76, .86), (.36, .28), (.34, 0)], st, (-.55, 0, 2.15)); fan = empty((-.55, 0, 2.62))
    for i in range(5): box((.4, .13, .02), dk, (.2 * math.cos(i * 1.2566), .2 * math.sin(i * 1.2566), 0), (.5, 0, i * 1.2566), fan, bev=.005)
    tube([(1.1, 0, 1.5), (1.45, 0, 1.55), (1.6, .1, 1.1), (1.75, .2, .35), (2.1, .4, .25)], .13, st, res=12)
    dome = sphere(1.55, glass_mat(), (3.0, 1.3, .1), seg=48); dome.visible_shadow = False; scatter(260, mars_ground(), 6, (-5, 6), (-5, 8), (.03, .12), 2.4); torus(1.55, .07, st, (3.0, 1.3, .12), seg=64); cyl(1.5, .12, mat("#4A3426", .95), (3., 1.3, .08), seg=48)
    tree((3.0, 1.5, .1), .85, 4)
    for i in range(16):  # tulips
        a, r = rnd.uniform(0, 6.28), rnd.uniform(.5, 1.25); x, y = 3 + r * math.cos(a), 1.3 + r * math.sin(a); h = rnd.uniform(.25, .42)
        capsule((x, y, .1), (x, y, .1 + h), .014, mat("#4E9A3E", .8), seg=6)
        lathe([(0, 0), (.06, .02), (.085, .09), (.05, .17)], mat(rnd.choice(["#E8483A", "#F4C543", "#D94F8A"]), .5), (x, y, .1 + h), seg=12)
    man = Astronaut("#2FA7A0", (-1.75, .1, 0), yaw=.35, scale=1.)
    co2 = molecule("CO2"); o2 = molecule("O2"); co = molecule("CO")
    IN = [(copy(co2), rnd.uniform(0, 6.28), rnd.random(), rnd.uniform(1.2, 2.3)) for _ in range(16)]; OUT = [(copy(o2), rnd.uniform(0, 6.28), rnd.random(), rnd.uniform(.35, 1.0)) for _ in range(13)]
    EX = [(copy(co), rnd.random()) for _ in range(4)]
    for o in (co2, o2, co): o.hide_render = True
    lab = [text("CO₂", .62, mat("#FFFFFF", .5, emit=1.2), (-.55, -1.2, 4.75), depth=.02), text("O₂", .62, mat("#9CFFB8", .5, emit=1.4), (2.95, -.2, 2.35), depth=.02)]
    cyl(.1, .9, dk, (.75, .55, 2.5)); torus(.11, .025, st, (.75, .55, 2.95)); cam = camera(33, 5)

    def up(t, d):
        on = ramp(t, q["on"] - .3, q["on"] + .3); fan.rotation_euler.z = t * 14
        bsdf(core).inputs["Emission Strength"].default_value = .15 + on * (1.0 + .3 * math.sin(t * 9))
        for o, a, ph, r in IN:
            u = (t * .55 + ph) % 1; e = u ** 1.4; rr = r * (1 - e) + .08; an = a + u * 5
            o.location = (-.55 + rr * math.cos(an), rr * math.sin(an) * .8, lerp(5.4, 2.7, e)); o.scale = (min(1, u * 6) * lerp(1.05, .45, e),) * 3; o.rotation_euler = (t * 2 + a, t * 1.4, a)
        for o, a, ph, r in OUT:
            u = (t * .5 + ph) % 1; o.location = (lerp(2.2, 3 + r * math.cos(a), min(1, u * 2.2)), lerp(.5, .7 + .5 * r * math.sin(a), min(1, u * 2.2)), .35 + u * 1.15); w = on * math.sin(math.pi * u); o.hide_render = w < .03
            o.scale = (.85 * w + .001,) * 3; o.rotation_euler = (t * 1.6 + a, t, a)
        for o, ph in EX:
            u = (t * .6 + ph) % 1; o.location = (.75 + .5 * u, .55 + .3 * u, 3.0 + 1.6 * u); w = on * math.sin(math.pi * u); o.scale = (.55 * w + .001,) * 3; o.rotation_euler = (t, t * 2, 0)
        lab[0].location.z = 4.75 + .06 * math.sin(t * 3); v = pop(t, q['on'] + .5, .4); lab[1].scale = (max(v, .001),) * 3; lab[1].hide_render = v <= 0
        s = math.sin(t * 5); man.pose(armL=(-62, -18, 0), foreL=(-30 + 8 * s, 0, 0), armR=(0, 24, 0), head=(-6, 0, 20))
        k = ramp(t, 0, d); aim(cam, (lerp(-1.4, 2.3, k), lerp(-10.2, -9.6, k), lerp(2.4, 2.1, k)), (lerp(-.3, 1.3, k), .3, lerp(2.35, 1.75, k)), focus=(lerp(-.3, 2.2, k), -.3, 1.4))
    return up


@scene("water")
def water():
    world_gradient("#E3B58C", "#8E6148", .8, mid="#C99470"); sun(4., (50, 0, 35)); rnd = random.Random(11)
    g = mars_ground(); bg = hills_bg(seed=20., hills=22); bg.location = (0, 12, -.35); tr = bmesh.new(); tr.from_mesh(bg.data); bmesh.ops.delete(tr, geom=[v for v in tr.verts if v.co.y < .5], context="VERTS"); tr.to_mesh(bg.data); tr.free()
    # cut-away: soil on top, buried ice below
    soil = mat_noise("#96583A", "#D29C74", scale=.6, c3="#B87850", bump=.9, bscale=6.); ic = mat_noise("#9FD3EC", "#EAF7FD", scale=.5, c3="#C4E6F5", bump=.5, bscale=2.2, rough=.18)
    bm = bmesh.new(); nx = 90; rows = []
    def zt(x): return .08 * fbm(x, 0, .5, seed=5)
    def zi(x): return -1.25 + .28 * fbm(x, 3, .35, seed=6)
    for x in np.linspace(-9, 9, nx):
        rows.append([bm.verts.new((x, y, z)) for y, z in ((14, zt(x)), (0, zt(x)), (-.02, lerp(zt(x), zi(x), .5)), (0, zi(x)))])
    for a, b in zip(rows, rows[1:]):
        for i in range(3): bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
    o = from_bm(bm, soil); sharp(o, 35)
    bm = bmesh.new(); rows = []
    for x in np.linspace(-9, 9, nx): rows.append([bm.verts.new((x, .02 - .12 * fbm(x, z, .7, seed=3) * (z != 0), zi(x) + z)) for z in np.linspace(.03, -7, 34)])
    for a, b in zip(rows, rows[1:]):
        for i in range(33): bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
    from_bm(bm, ic); scatter(120, soil, 8, (-6, 6), (.3, 6), (.05, .16), .2)
    # drill
    st = mat("#D8DCE2", .28, .85); dk = mat("#33363E", .5, .3); red = mat("#E8483A", .4, coat=.5); dx = -1.35
    for x in (-1, 1): tube([(dx + .95 * x, .5, 0), (dx + .5 * x, .3, 2.2), (dx + .2 * x, .1, 4.2)], .07, red, res=4)
    box((.7, .5, .55), mat(GOLD, .35, coat=.5), (dx, .05, 4.3), bev=.1); hole = cyl(.36, 3.4, mat("#1E1A1C", .9), (dx, .06, -1.7)); hole.scale = (1, .25, 1)
    aug = empty((dx, -.12, 0)); cyl(.07, 6.2, st, (0, 0, 1.0), parent=aug); bm = bmesh.new(); pr = None
    for i in range(260):
        a = i * .28; z = -1.7 + i * .0125; rr = .32 * min(1, i / 14); v = (bm.verts.new((.05 * math.cos(a), .05 * math.sin(a), z)), bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        if pr: bm.faces.new((pr[0], pr[1], v[1], v[0]))
        pr = v
    sol = from_bm(bm, st, parent=aug); md = sol.modifiers.new("s", "SOLIDIFY"); md.thickness = .03; cyl(.02, .5, dk, (0, 0, -1.95), parent=aug, r2=.2)
    # heated tank
    tx, R = 1.35, .98; box((2.3, 1.7, .35), dk, (tx, .95, .17), bev=.08); cl = cyl(R, 3.0, glass_mat("#F4FBFF"), (tx, .95, 1.85), seg=64, caps=False); cl.visible_shadow = False
    torus(R, .07, st, (tx, .95, .38), seg=64); torus(R, .07, st, (tx, .95, 3.35), seg=64)
    coil = mat("#FF6A14", .5, emit=2.2, key="coil")
    for i in range(3): torus(.3 + .22 * i, .04, coil, (tx, .95, .5), seg=40)
    wm = mat("#3FA9E0", .06, alpha=.62, coat=1., key="water"); wat = cyl(R - .04, 1, wm, seg=64); wat.data.transform(Matrix.Translation((0, 0, .5))); wat.location = (tx, .95, .42)
    text("H₂O", .5, mat("#FFFFFF", .5, emit=1.), (tx, -.12, 1.15), depth=.02)
    im = mat("#D6F0FB", .15, coat=1., sss=.2); chunks = []
    for i in range(16):
        o = rock(.24, im, (0, 0, 0), i + 40, .9); chunks.append((o, i * .24, rnd.uniform(-.5, .5), rnd.uniform(-.4, .4)))
    bub = [(sphere(.05, mat("#E8F8FF", .1, coat=1.), seg=12), rnd.uniform(0, 6.28), rnd.uniform(.1, .8), rnd.random()) for _ in range(22)]
    man = Astronaut("#D94F8A", (-3.0, 1.6, 0), yaw=.5, scale=1.05); cam = camera(33)

    def up(t, d):
        aug.rotation_euler.z = -t * 11; aug.location.z = -.55 - .5 * ramp(t, 0, d) + .03 * math.sin(t * 40); lv = lerp(.5, 2.3, ramp(t, .3, d)); wat.scale = (1, 1, lv + .02 * math.sin(t * 7))
        for o, st0, jx, jy in chunks:
            u = ((t + 1.4 - st0) / 1.25); o.hide_render = u < 0 or u > 2.2
            if o.hide_render: continue
            if u < 1: x = lerp(dx, tx + jx, u); z = lerp(-.1, .42 + lv, u) + 4.6 * u * (1 - u) * 1.45; y = lerp(-.1, .95 + jy, u); k = min(1, u * 5)
            else: w = (u - 1) / 1.2; x, y = tx + jx, .95 + jy; z = .42 + lv - .05 + .05 * math.sin(t * 8 + jx * 9); k = 1 - w
            o.location = (x, y, z); s = .24 * max(k, .001); o.scale = (s, s, s * .9); o.rotation_euler = (t * 5 * (u < 1) + jx, t * 4 * (u < 1), jy)
        for o, a, r, ph in bub:
            u = (t * 1.2 + ph) % 1; o.location = (tx + r * math.cos(a), .95 + r * math.sin(a), .55 + u * (lv - .2)); o.scale = (.5 + u,) * 3
        s = math.sin(t * 10); man.pose(armR=(0, 150 + 12 * s, 0), armL=(0, -150 + 12 * s, 0)); man.root.location.z = max(0, s) * .1
        k = ramp(t, 0, d); aim(cam, (lerp(-.7, .55, k), lerp(-10.6, -9.2, k), lerp(1.0, 1.7, k)), (lerp(-.25, .15, k), 0, lerp(.75, 1.2, k)))
    return up


@scene("food")
def food():
    q = CUES["food"]
    world_gradient("#F3D9B8", "#C9A98A", .75); sun(3., (42, 0, 35), angle=4); area((5, -4, 5), (0, 0, 0), 180, 3, "#CFE0FF"); rnd = random.Random(21)
    # teal terrazzo table
    tb = mat("#1F8F8A", .25, coat=.6); box((16, 11, .3), tb, (0, 0, -.15), bev=.05); fl = [mat(c, .4) for c in ("#F5F1E8", "#8FD0C8", "#0F5F5C")]
    chip = [cyl(.05, .006, m, (0, 0, -9), seg=6) for m in fl]
    for _ in range(520): copy(rnd.choice(chip), (rnd.uniform(-5, 5), rnd.uniform(-5, 4), .002), (0, 0, rnd.uniform(0, 6)), (rnd.uniform(.4, 1.6), rnd.uniform(.4, 1.2), 1))
    # wooden dish (табақ)
    wd = mat_noise("#8A5630", "#B57A48", scale=2.2, bump=.15, bscale=8., rough=.45); lathe([(0, .05), (1.4, .05), (1.6, 0), (1.9, .05), (2.55, .42), (2.62, .5), (2.55, .54), (2.4, .5), (1.8, .2), (0, .16)], wd, seg=96)
    # noodle sheets
    nm = mat("#F6E2B4", .3, coat=.5, sss=.25)
    def sheet(sd):
        r = random.Random(sd); bm = bmesh.new(); n = 12; v = [[bm.verts.new(((i / n - .5) * .95, (j / n - .5) * .95, .09 * math.sin(i / n * 5 + sd) + .08 * math.cos(j / n * 6 + sd * 2) + .05 * fbm(i / n * 4, j / n * 4, 1, 3, sd))) for i in range(n + 1)] for j in range(n + 1)]
        for j in range(n):
            for i in range(n): bm.faces.new((v[j][i], v[j][i + 1], v[j + 1][i + 1], v[j + 1][i]))
        o = from_bm(bm, nm, (0, 0, -50)); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .035; return o
    sh = [sheet(i) for i in range(6)]
    def pile(r): return .3 + .5 * max(0, 1 - (r / 1.95) ** 2)
    def put(b, r, a, dz=0., tilt=.0):
        o = copy(b, (r * math.cos(a), r * math.sin(a), pile(r) + dz), (tilt * rnd.uniform(-1, 1), tilt * rnd.uniform(-1, 1), rnd.uniform(0, 6.28)))
        for m in b.modifiers: k = o.modifiers.new("s", m.type); k.thickness = m.thickness
        return o
    for i in range(9): put(sh[i % 6], rnd.uniform(.9, 1.5), i * .7, -.16, .1)
    for i in range(15): put(sh[i % 6], rnd.uniform(1.45, 1.85), i * 6.28 / 15, -.02, .3)
    for i in range(12): put(sh[i % 6], rnd.uniform(.7, 1.2), i * 6.28 / 12, .0, .2)
    for i in range(4): put(sh[i % 6], .35, i * 1.57, .02, .15)
    on = mat("#F3E6F0", .2, coat=.8, sss=.3); ring = [torus(r, .035, on, (0, 0, -50), seg=36, rs=8, scale=(1, 1, 1.6)) for r in (.2, .28, .36)]
    for i in range(20): r = rnd.uniform(.5, 1.75); put(rnd.choice(ring), r, rnd.uniform(0, 6.28), .13, .35)
    lf = mat("#4C9A3A", .5); leaf = sphere(.12, lf, (0, 0, -50), seg=10); leaf.data.transform(Matrix.Diagonal((1, .5, .1, 1)))
    for i in range(60): r = rnd.uniform(.1, 1.9); put(leaf, r, rnd.uniform(0, 6.28), .17, .6)
    C = []
    for x, y, yw, s in [(0, -.55, .15, .95), (-.85, -.35, .7, .82), (.88, -.4, -.6, .85), (-.35, .3, -.4, .85), (.5, .35, .5, .85), (-1.2, .55, 1.3, .72), (1.25, .5, -1.2, .75), (0, 1.0, .1, .8), (-.45, -1.25, .35, .72), (.6, -1.2, -.35, .72)]:
        C.append(Cricket((x, y, pile(math.hypot(x, y)) + .13), yw, s, tilt=-.12))
    # side bowl of broth, cloche, diner in a bright canteen
    pc = mat(WHITE, .18, coat=1.); lathe([(0, .04), (.4, .04), (.45, 0), (.5, .1), (.85, .5), (.95, .85), (.9, .87), (.8, .5), (.4, .14), (0, .12)], pc, (2.55, -2.0, 0), seg=64)
    cyl(.85, .01, mat("#D9A24A", .08, coat=1.), (2.55, -2., .68), seg=48); ornament(lambda z: .55 + z * .45, .46, .45, 9, .014, mat(BLUE, .3), empty((2.55, -2., 0)), off=.03)
    cs = mat("#E6E9EE", .12, 1.); clo = empty(); a = np.linspace(0, math.pi / 2, 18); lathe([(2.3 * math.cos(x), 1.95 * math.sin(x)) for x in a], cs, parent=clo, seg=96)
    torus(2.3, .05, cs, (0, 0, .02), parent=clo, seg=80); sphere(.17, mat(GOLD, .2, .8), (0, 0, 2.1), parent=clo); cyl(.05, .2, cs, (0, 0, 1.98), parent=clo)
    box((26, .3, 14), mat("#EAD9BE", .8), (0, 9, 4)); box((26, .2, 3.2), mat("#2E8F8A", .4), (0, 8.8, .4))
    for i in range(5): sphere(.5, mat("#FFE2AE", .5, emit=5.), (-6 + i * 3, 7.2, 6.1), seg=20); cyl(.03, 3, mat("#33363E", .5), (-6 + i * 3, 7.2, 8))
    for i in range(3): box((1.7, .15, 1.3), mat(["#E07B4C", "#F0C36A", "#5BA7A0"][i], .6), (-4.2 + i * 4.2, 8.5, 3.8), bev=.05)
    man = Astronaut("#E8483A", (.15, 5.2, -2.4), yaw=0, scale=2.7); fk = empty((0, -.05, -.33), man.fore["R"]); cyl(.02, .5, cs, (0, 0, .1), parent=fk)
    for i in range(3): cyl(.012, .16, cs, (-.05 + .05 * i, 0, -.22), parent=fk)
    box((.13, .03, .04), cs, (0, 0, -.14), parent=fk, bev=.01); cam = camera(36, 1.6)

    def up(t, d):
        k = ramp(t, q["lift"], q["lift"] + .55); clo.location = (.4 * k, .3 * k, .42 + 6.5 * k ** 1.5); clo.rotation_euler = (0, .5 * k, 0); show(clo, k < 1)
        for i, c in enumerate(C):
            for j, a in enumerate(c.ant): a.rotation_euler = (.22 * math.sin(t * 9 + i * 2 + j), .16 * math.sin(t * 11 + i + j * 2), 0)
            c.head.rotation_euler = (.1 * math.sin(t * 5 + i), 0, .25 * math.sin(t * 3 + i * 1.9))
        jt = q.get("jump", d - .75); u = max(0, (t - jt) / .6); c = C[0]; z0 = pile(.55) + .13
        c.root.location = (.35 * u, -.55 - 3.6 * u, z0 + 4.4 * u - 4.2 * u * u); c.root.rotation_euler = (-.12 - .6 * min(1, u * 3), 0, .15)
        s = math.sin(t * 6); man.pose(armL=(-50, -35, 0), foreL=(-60, 0, 0), armR=(-62 + 5 * s, 25, 0), foreR=(-75, 0, 0), head=(12, 8 * s, 0))
        k = ramp(t, 0, d); a = lerp(-.32, .28, k); r = lerp(8.6, 7.0, k); aim(cam, (r * math.sin(a), -r * math.cos(a), lerp(3.7, 3.1, k)), (0, 0, lerp(.95, .7, k)), focus=(0, -.7, .7))
    return up


@scene("pipe")
def pipe():
    q = CUES["pipe"]
    w = world_gradient("#6A7482", "#3E4652", .35); rnd = random.Random(31)
    wall = mat("#C9CED6", .45); rib = mat("#8C94A1", .4, .4); fl = mat_noise("#5A616D", "#717987", scale=2, bump=.1, bscale=30, rough=.35)
    box((14, 16, .3), fl, (0, 3, -.15), bev=0); box((14, .4, 13), wall, (0, 4.2, 6.2), bev=0)
    for i in range(-3, 4):
        box((.22, .3, 13), rib, (i * 1.75, 4.0, 6.2), bev=.05)
        for z in (1.1, 4.6, 8.2, 10.8): box((1.35, .12, 2.2 if z > 2 else 1.5), mat("#DDE1E7", .4), (i * 1.75 + .875, 3.97, z), bev=.08)
    for z in (6.4,): box((10, .3, .25), mat("#FFF3DC", .5, emit=3.), (0, 3.6, z + .4), bev=.05)
    area((0, -2, 7.5), (0, 2, 1), 420, 4, "#FFF1DD"); area((-5, -3, 3), (0, 2, 2), 160, 3, "#BFD8FF")
    pb = mat("#2468B8", .3, .3, coat=.6); fg = mat("#1A4C8A", .35, .4); pz, py = 4.35, 2.9; bx = -.95
    for x0, x1 in ((-8, bx - .42), (bx + .42, 8)):
        cyl(.3, x1 - x0, pb, ((x0 + x1) / 2, py, pz), (0, math.pi / 2, 0), seg=40)
        for f in np.arange(x0 + .6, x1, 1.9): cyl(.42, .16, fg, (f, py, pz), (0, math.pi / 2, 0), bev=.03)
    mid = cyl(.3, .86, pb, (bx, py, pz), (0, math.pi / 2, 0), seg=40)
    torn = empty()
    for sg in (-1, 1):  # torn ends
        for i in range(9):
            a = i * .698; L = rnd.uniform(.18, .42); s = box((L, .17, .03), mat("#D98A5A", .35, .7), bev=.005, parent=torn); s.location = (bx + sg * (.44 - L * .4), py + .31 * math.cos(a), pz + .31 * math.sin(a)); s.rotation_euler = (a + math.pi / 2, sg * .35, 0)
    wm = mat("#8FD0F2", .05, alpha=.75, coat=1.); drops = [(sphere(1, wm, seg=10), rnd.uniform(0, 6.28), rnd.uniform(.2, 1), rnd.random(), rnd.uniform(.03, .1)) for _ in range(230)]
    mist = [(sphere(1, puff_mat("#F4FAFF", .26, 1.25), seg=16), rnd.uniform(-1, 1), rnd.random()) for _ in range(14)]
    pud = cyl(1, .02, mat("#6FB6DE", .03, coat=1.), (bx, 1.2, .012), seg=48)
    bea = empty((2.3, 3.7, 6.0)); cyl(.3, .14, mat("#33363E", .5), (0, 0, -.1), parent=bea); rl = mat("#FF2A1A", .3, emit=6., key="beacon"); sphere(.26, rl, (0, 0, .05), parent=bea); bl = point((2.3, 3.1, 5.8), 0, .3, "#FF2A1A")
    fix = Astronaut("#F07F2E", (bx - .15, 1.55, 0), yaw=math.pi - .15, scale=1.75); wr = empty((0, 0, -.3), fix.fore["R"]); box((.07, .05, .62), mat("#D8DCE2", .25, .9), (0, 0, -.2), parent=wr, bev=.015); torus(.1, .035, mat("#D8DCE2", .25, .9), (0, 0, -.55), (math.pi / 2, 0, 0), wr, arc=4.6)
    # call console
    con = empty((1.5, .2, .25), rot=(0, 0, -.16)); box((.5, .4, 1.8), rib, (0, .15, .62), parent=con, bev=.08); box((1.0, .8, .12), rib, (0, .15, -.2), parent=con, bev=.05); box((1.95, .16, 2.35), mat("#2B2F38", .4), (0, 0, 2.55), parent=con, bev=.1); box((1.75, .04, 2.12), mat("#0B1626", .8), (0, -.075, 2.55), parent=con, bev=.02)
    em = mat_noise("#2C6BC4", "#3E9A55", scale=2.4, c3="#2C6BC4", bump=0, rough=.6); eb = bsdf(em); rp = next(n for n in em.node_tree.nodes if n.type == "VALTORGB"); em.node_tree.links.new(rp.outputs[0], eb.inputs["Emission Color"]); eb.inputs["Emission Strength"].default_value = .7
    earth = sphere(.42, em, (0, -.22, 3.02), parent=con, seg=40); W = mat("#FFFFFF", .5, emit=1.4); Y = mat(GOLD, .5, emit=1.6)
    text("ЖЕР", .26, W, (0, -.1, 2.42), parent=con); tm = text("40:00", .5, Y, (0, -.1, 2.03), parent=con); text("жауап күтілуде", .19, W, (0, -.1, 1.66), parent=con)
    wait = Astronaut("#7E57C2", (-.12, -.7, 0), yaw=math.pi - .75, scale=1.12); cam = camera(30)

    def up(t, d):
        bu, ca = q["burst"], q["call"]; on = t > bu; mid.hide_render = on; show(torn, on); g = min(1, (t - bu) * 3) if on else 0
        for o, a, sp, ph, r in drops:
            u = ((t - bu) * 1.15 + ph); o.hide_render = not on or u < ph + .02 or u % 1 < .02
            if o.hide_render: continue
            u = u % 1; T = u * 1.25; vx, vy, vz = 2.1 * math.cos(a) * sp, -1.1 - 2.4 * sp * abs(math.sin(a)), 2.6 * math.sin(a * 2.3 + 1) * sp + 1.2
            z = pz + vz * T - 4.9 * T * T; o.hide_render = z < .02; o.location = (bx + vx * T, py - .1 + vy * T, z); o.scale = (r, r, r * 1.5)
        for o, x, ph in mist:
            u = ((t - bu) * .9 + ph) % 1; o.hide_render = not on; o.location = (bx + x * (.3 + u), py - .3 - 1.4 * u, pz - .1 - 1.2 * u * u); o.scale = (.25 + .7 * u,) * 3
        pud.scale = (.01 + 2.2 * ramp(t, bu + .3, d),) * 2 + (1,)
        b = .5 + .5 * math.sin(t * 9); bl.data.energy = on * 900 * b; bsdf(rl).inputs["Emission Strength"].default_value = (.4 + 9 * b) if on else .3
        s = math.sin(t * 13); j = 1 if on else 0
        fix.pose(armL=(lerp(-20, -150, j * g) + 6 * s * j, -14, 0), armR=(lerp(-20, -148, j * g) - 14 * s * j, 14, 0), head=(-22 * j, 0, 7 * s * j), torso=(0, 5 * s * j, 0)); fix.root.location.z = .05 * abs(s) * j
        tm.data.body = "40:00" if t < ca else f"39:{max(0, 59 - int((t - ca) * 1.0)):02d}"; earth.rotation_euler.z = t * .8
        f = math.sin(t * 9); wait.pose(armR=(-95 if t > ca - .3 else -20, 6, 0), foreR=(-20 + 6 * f, 0, 0), armL=(18, -52, 0), foreL=(-20, 72, 0), legL=(-10 - 7 * f, 0, 0), head=(-10, 8 * math.sin(t * 2), 0))
        k = ramp(t, max(.3, ca - 1.0), ca + .5); m = t / d
        aim(cam, (lerp(-.5, .35, k) + .02 * s * j * (1 - k), lerp(-8.6, -6.5, k) + .5 * m, lerp(2.5, 2.2, k)), (lerp(-.2, .75, k), 1.0, lerp(3.0, 2.2, k)))
    return up


@scene("sunset")
def sunset():
    # Mars dusk: butterscotch sky, blue glow round a small sun
    wd = bpy.data.worlds.new("w"); bpy.context.scene.world = wd; wd.use_nodes = True; nt = wd.node_tree; L = nt.links; bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    sd = Vector((.1, 1, .13)).normalized(); tc = nt.nodes.new("ShaderNodeTexCoord"); dt = nt.nodes.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; dt.inputs[1].default_value = sd
    ac = nt.nodes.new("ShaderNodeMath"); ac.operation = "ARCCOSINE"; r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "EASE"; e = r.color_ramp.elements
    e[0].color = hexc("#E9F6FF"); e[0].position = .0; e[1].color = hexc("#2A2430"); e[1].position = 1.
    for p, c in ((.035, "#E9F6FF"), (.05, "#A9DCFF"), (.13, "#5FB0E8"), (.3, "#4A7FAE"), (.5, "#6E6A74"), (.72, "#5B4744")): x = e.new(p); x.color = hexc(c)
    L.new(tc.outputs["Generated"], dt.inputs[0]); L.new(dt.outputs["Value"], ac.inputs[0]); L.new(ac.outputs[0], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.
    s = sun(1.6, (0, 0, 0), "#BFE3FF", 2); s.rotation_euler = (-sd).to_track_quat("-Z", "Y").to_euler(); area((-4, -7, 5), (0, 0, 1), 520, 4, "#FFC890")
    g = haze(mat_noise("#7A4632", "#B07A58", scale=.5, c3="#935C42", bump=.9, bscale=7., detail=12.), "#5E86A6", 30, 120, .75); terrain(150, 190, .5, g, flat=8, hills=13, seed=33.); scatter(320, g, 12, (-7, 7), (-4, 14), (.03, .14), 1.9)
    yurt((-2.9, 6.2, 0), 1.25, .42); yurt((3.6, 9.5, 0), 1.35, -.35); yurt((-6.2, 14, 0), 1.4, .3, detail=False)
    for x, y, e0 in ((-2.35, 4.3, 90), (3.0, 7.4, 90)): point((x, y - .3, .8), e0 * .5, .3, "#FFA24D")
    ds = mat("#F2FAFF", .5, emit=30.); ds.cycles.emission_sampling = "NONE"; disc = sphere(15, ds, sd * 900, seg=32); disc.visible_diffuse = disc.visible_glossy = False
    # felt rug, low table, two friends with tea
    rug = box((3.5, 2.5, .05), mat("#B5302A", .9), (0, .15, .06), bev=.02); box((3.15, 2.15, .02), mat(GOLD, .9), (0, .15, .085), bev=0); box((2.95, 1.95, .02), mat("#8E2420", .9), (0, .15, .093), bev=0)
    cyl(.62, .07, mat("#A3683B", .4, coat=.4), (0, -.15, .42), bev=.02); cyl(.2, .34, mat("#7A4324", .6), (0, -.15, .23))
    cp = [(0, .02), (.06, 0), (.07, .02), (.13, .1), (.14, .12), (.12, .1), (0, .05)]; pc = mat(WHITE, .2, coat=1.); lathe(cp, pc, (.3, -.3, .46), seg=32); lathe(cp, pc, (-.33, -.35, .46), seg=32)
    en = mat("#2FA7A0", .2, coat=1.); lathe([(0, 0), (.13, 0), (.19, .1), (.15, .22), (.09, .26), (0, .3)], en, (0, .1, .46), seg=40); sphere(.03, mat(GOLD, .3), (0, .1, .77), seg=12); tube([(.15, .1, .53), (.25, .1, .6), (.3, .1, .72)], .025, en)
    A = Astronaut("#E8483A", (-.82, .25, -.42), yaw=2.45, scale=1.); B = Astronaut("#F4C543", (.82, .25, -.42), yaw=-2.45, scale=1.)
    for a in (A, B): a.pose(legL=(-86, 24, 0), legR=(-86, -24, 0), shinL=(62, 0, 0), shinR=(62, 0, 0))
    cu = empty((0, -.1, -.38), A.fore["R"]); lathe(cp, pc, parent=cu, rot=(1.9, 0, 0), seg=32)
    st = mat("#E8F2FF", .5, emit=14.); st.cycles.emission_sampling = "NONE"; rnd = random.Random(8); stars = []
    for i in range(70):
        a, el = rnd.uniform(-.75, .75), rnd.uniform(.42, 1.15); v = Vector((math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el))) * 900; o = sphere(rnd.uniform(.5, 1.2), st, v, seg=8); stars.append((o, rnd.uniform(0, 6)))
    ea = sphere(3.0, mat("#9FD0FF", .5, emit=20.), (150, 800, 330), seg=16); cam = camera(30)

    def up(t, d):
        w = math.sin(t * 2.2); A.pose(armR=(-58 - 10 * max(0, w), 10, 0), foreR=(-48, 0, 0), armL=(-28, -18, 0), foreL=(-30, 0, 0), head=(-10, 0, 18 + 6 * w)); B.pose(armL=(-30, -16, 0), foreL=(-32, 0, 0), armR=(-30, 16, 0), foreR=(-32, 0, 0), head=(-10 + 6 * w, 0, -18))
        ea.scale = (1 + .25 * math.sin(t * 5),) * 3
        for o, p in stars: o.scale = (1 + .4 * math.sin(t * 4 + p),) * 3
        k = ramp(t, 0, d); aim(cam, (lerp(.5, -.3, k), lerp(-4.6, -7.4, k), lerp(1.25, 1.9, k)), (0, 2, lerp(1.35, 2.15, k)))
    return up

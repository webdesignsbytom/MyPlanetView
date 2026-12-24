# Ashur (Qal'at Sherqat) in the high-quality look (hq.py, parts.py), laid out in metres: the first capital
# of Assyria on its low plateau over the Tigris in Iraq. At the back, the worn mud-brick mound of the great
# ziggurat of the god Ashur: steep eroded faces showing their courses, scored by gullies, a fan of washed-
# down earth round its foot, the stumps of its brick core on top. The city wall with its towers along the
# edge of the plateau above the river; in the landward wall at the front, the rebuilt Tabira gate's two
# towers with stepped battlements and its arched passage, the road out through it. The low walls of
# excavated houses and temples. The Tigris below its short bank, with a gravel shore and tamarisk scrub.
# Kept low: no cliff or hills beyond the real plateau edge, drawn lower than it is (about 4 m, not 30).
# Run: blender -b --factory-startup -P ashur.py -- ashur-1024.png 1024 ashur.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(200200)
PL = Plan(0.0270, origin=(0.0, 0.0))
S = PL.S


def masonry(name, shades, mortar, w, h, joint=0.05, rough=0.95, grime='#9a8d7e'):
    """Coursed brick or stone: uneven courses about h metres high of units about w metres long, each one of
    `shades`, the joints `mortar` and pressed in, the face weathered in patches."""
    mat = material(name, shades[0], rough)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links

    def op(kind, *ins):
        m = n.new('ShaderNodeMath')
        m.operation = kind
        for i, v in enumerate(ins):
            if isinstance(v, float):
                m.inputs[i].default_value = v
            else:
                l.new(v, m.inputs[i])
        return m.outputs[0]

    def voronoi(dims, socket, src, feature='F1'):
        v = n.new('ShaderNodeTexVoronoi')
        v.voronoi_dimensions, v.feature = dims, feature
        v.inputs['Scale'].default_value = 1.0
        l.new(src, v.inputs[socket])
        return v

    def red(v):
        c = n.new('ShaderNodeSeparateColor')
        l.new(v.outputs['Color'], c.inputs['Color'])
        return c.outputs['Red']

    def blend(a, b, f):
        return op('ADD', a, op('MULTIPLY', op('SUBTRACT', b, a), f))

    coord = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    zh = op('DIVIDE', sep.outputs['Z'], h * S)
    along = op('DIVIDE', op('ADD', sep.outputs['X'], sep.outputs['Y']), 3.0 * S)
    course = op('ADD', op('ADD', zh, op('MULTIPLY', op('SINE', op('MULTIPLY', zh, 2.3)), 0.18)),
                op('MULTIPLY', op('SINE', op('ADD', along, op('MULTIPLY', zh, 0.7))), 0.12))
    run = op('ADD', op('DIVIDE', op('ADD', sep.outputs['X'], sep.outputs['Y']), w * S), op('MULTIPLY', op('FLOOR', course), 13.1))
    units, unit_ends = voronoi('1D', 'W', run), voronoi('1D', 'W', run, 'DISTANCE_TO_EDGE')
    vec = n.new('ShaderNodeCombineXYZ')
    l.new(op('DIVIDE', sep.outputs['X'], w * S), vec.inputs['X'])
    l.new(op('DIVIDE', sep.outputs['Y'], w * S), vec.inputs['Y'])
    flags, flag_edges = voronoi('2D', 'Vector', vec.outputs['Vector']), voronoi('2D', 'Vector', vec.outputs['Vector'], 'DISTANCE_TO_EDGE')
    up = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], up.inputs['Vector'])
    flat = n.new('ShaderNodeMapRange')               # 0 on a wall, 1 on a top
    flat.inputs['From Min'].default_value, flat.inputs['From Max'].default_value = 0.6, 0.8
    l.new(op('ABSOLUTE', up.outputs['Z']), flat.inputs['Value'])
    flat = flat.outputs['Result']
    shade = n.new('ShaderNodeValToRGB')
    shade.color_ramp.interpolation = 'CONSTANT'
    els = shade.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(shades[0])
    els[1].position, els[1].color = 1.0 / len(shades), lin(shades[1])
    for i, c in enumerate(shades[2:], 2):
        els.new(i / len(shades)).color = lin(c)
    l.new(blend(red(units), red(flags), flat), shade.inputs['Fac'])
    gap = blend(op('MINIMUM', op('MULTIPLY', unit_ends.outputs['Distance'], w), op('MULTIPLY', op('PINGPONG', course, 0.5), h)),
                op('MULTIPLY', flag_edges.outputs['Distance'], w), flat)
    face = n.new('ShaderNodeMapRange')               # 0 in a joint, 1 on a unit's face
    face.inputs['From Min'].default_value = joint * 0.3
    face.inputs['From Max'].default_value = joint
    l.new(gap, face.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = lin(mortar)
    l.new(shade.outputs['Color'], mix.inputs['B'])
    l.new(face.outputs['Result'], mix.inputs['Factor'])
    stain = n.new('ShaderNodeTexNoise')
    stain.inputs['Scale'].default_value = 1.0 / (2.5 * S)
    stain.inputs['Detail'].default_value = 6.0
    l.new(coord.outputs['Object'], stain.inputs['Vector'])
    dim = n.new('ShaderNodeValToRGB')
    dim.color_ramp.elements[0].position, dim.color_ramp.elements[0].color = 0.38, lin(grime)
    dim.color_ramp.elements[1].position, dim.color_ramp.elements[1].color = 0.62, (1, 1, 1, 1)
    l.new(stain.outputs['Fac'], dim.inputs['Fac'])
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    l.new(mix.outputs['Result'], mul.inputs['A'])
    l.new(dim.outputs['Color'], mul.inputs['B'])
    l.new(mul.outputs['Result'], n['Principled BSDF'].inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.7
    bump.inputs['Distance'].default_value = 0.003
    l.new(face.outputs['Result'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def mottled(name, colours, patch, rough=0.95, bump=0.5):
    """Ground in soft patches of several colours, patch metres across."""
    mat = material(name, colours[0], rough, bump=bump, bump_scale=700)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.0 / (patch * S)
    noise.inputs['Detail'].default_value = 6.0
    noise.inputs['Roughness'].default_value = 0.62
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.36, lin(colours[0])
    els[1].position, els[1].color = 0.64, lin(colours[-1])
    for i, c in enumerate(colours[1:-1], 1):
        els.new(0.36 + 0.28 * i / (len(colours) - 1)).color = lin(c)
    l.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['asGround'] = mottled('asGround', ['#cdbf9c', '#c4b38e', '#d3c6a5', '#bfb08c', '#c9b993'], 3.0)
M['asSteppe'] = material('asSteppe', '#aaa474', 0.95, vary='#b3ab7c', vary_scale=60, bump=0.5, bump_scale=500)
M['asGravel'] = material('asGravel', '#bdb196', 0.95, vary='#ada186', vary_scale=90, bump=0.7, bump_scale=900)
M['asDig'] = material('asDig', '#b39672', 0.95, vary='#a98c69', vary_scale=40, bump=0.4, bump_scale=300)
M['asPath'] = material('asPath', '#d8caa8', 0.95, vary='#cfc09d', vary_scale=50, bump=0.3, bump_scale=300)
M['asStrata'] = layered('asStrata', ['#a68461', '#b8966f', '#9a7958', '#b18e6b', '#a07f5d', '#bd9c76'], scale=2 * math.pi / (20 * 0.9 * S), distortion=0.8,
                        rough=0.95, bump=0.6, bump_scale=500)
M['asMound'] = material('asMound', '#b39572', 0.95, vary='#a98a67', vary_scale=40, bump=0.6, bump_scale=500)
M['asBank'] = layered('asBank', ['#a99a80', '#988a72', '#b3a588', '#8f8169'], scale=2 * math.pi / (20 * 0.7 * S), distortion=1.5, rough=0.95, bump=0.7,
                      bump_scale=600)
M['asShore'] = material('asShore', '#bcae90', 0.95, vary='#ad9f82', vary_scale=80, bump=0.6, bump_scale=800)
M['asBed'] = material('asBed', '#7d7a62', 0.95)
M['asBrick'] = masonry('asBrick', ['#b08d66', '#a3825e', '#ba976f', '#9c7b58', '#b59572'], '#c0a27c', 0.7, 0.34, grime='#c9bba8')
M['asMud'] = masonry('asMud', ['#a88762', '#9d7d5b', '#b0906a', '#97785a'], '#b39570', 0.9, 0.45, joint=0.04, grime='#c9bba8')
M['asDark'] = material('asDark', '#3b3128', 0.9)
M['asWater'] = material('asWater', '#5a8682', 0.06, vary='#668f89', vary_scale=4, coat=0.7)
M['asScrub'] = material('asScrub', '#76804c', 0.9, vary='#828a55', vary_scale=14)
M['asTamarisk'] = material('asTamarisk', '#6a7a4c', 0.9, vary='#768556', vary_scale=12)
M['asTuft'] = material('asTuft', '#a39c6a', 0.95, vary='#97905f', vary_scale=20)

# ------------------------------------------------------------------ the plan
ZP = 3.5                                          # the plateau, above the river
ZX, ZY, ZH = 0.0, 14.0, 17.0                      # the ziggurat mound's middle and height
YF, GX = -44.0, -6.0                              # the landward wall at the front and the Tabira gate in it
PATHS = [((GX, -62.0), (GX, -32.0)), ((GX, -32.0), (-3.0, -12.0)), ((GX, -36.0), (-22.0, -30.0))]
PH = [rng.uniform(0.0, 6.28) for _ in range(6)]


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def XB(Y):
    """The plateau's edge above the river."""
    return 31.0 + 2.5 * math.sin(Y / 13.0 + 0.5)


def near(X, Y, pts, half):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(X - ax - dx * t, Y - ay - dy * t) < half:
            return True
    return False


def on_path(X, Y, half=1.3):
    return any(near(X, Y, seg, half + 0.25 * math.sin(X * 0.6 + Y * 0.4)) for seg in PATHS)


def mound(X, Y):
    """The ziggurat's worn mound: an uneven rounded top, steep faces cut by winding gullies, a fan of
    washed-down earth at its foot."""
    dx, dy = X - ZX, Y - ZY
    th = math.atan2(dy, dx)
    d = (abs(dx) ** 4 + abs(dy) ** 4) ** 0.25 * (1.0 + 0.06 * math.sin(5.0 * th + 1.3) + 0.045 * math.sin(9.0 * th + 0.4) + 0.03 * math.sin(23.0 * th + 2.1))
    if d < 9.0:
        return ZH - 0.9 * (d / 9.0) ** 2 + 0.35 * math.sin(dx / 2.3) * math.cos(dy / 2.9)
    gully = max(0.0, math.sin(13.0 * th + 3.0 * math.sin(4.0 * th) + 0.35 * d)) ** 6
    if d < 16.5:
        k = (16.5 - d) / 7.5
        return 3.0 + (ZH - 3.9) * k ** 0.6 - 2.4 * gully * 4.0 * k * (1.0 - k)
    if d < 25.0:
        k = (25.0 - d) / 8.5
        return 3.0 * k ** 1.5 * (1.0 - 0.25 * gully)
    return 0.0


def H(X, Y):
    xb = XB(Y)
    if X > xb:                                    # the bank, the shore, the river bed
        u = X - xb
        if u < 5.0:
            return ZP - (ZP - 0.6) * (u / 5.0) ** 0.8
        if u < 8.0:
            return 0.6 - 0.4 * (u - 5.0) / 3.0
        return max(-1.0, 0.2 - 0.8 * (u - 8.0))
    return ZP + 0.12 * math.sin(X / 7.0 + PH[0]) * math.cos(Y / 6.0 + PH[1]) + mound(X, Y)


def patchy(X, Y, k):
    return (math.sin(X / 3.4 + PH[k]) * math.cos(Y / 3.0 + PH[k + 1]) + 0.55 * math.sin((X - Y) / 2.2 + PH[k + 2]) +
            0.3 * math.sin(X / 0.9 + Y / 1.3) * math.cos(Y / 0.8 - X / 1.7))


DIGS = [(-46.0, -38.0, -18.0, 6.0), (2.0, -38.0, 24.0, -16.0)]           # the excavated quarters


PALACE = (-42.0, 10.0, -20.0, 32.0)               # the Old Palace's excavated walls, beside the ziggurat


def in_dig(X, Y, m=0.0):
    return any(x0 - m < X < x1 + m and y0 - m < Y < y1 + m for x0, y0, x1, y1 in DIGS + [PALACE]) and PL.r(X, Y) < PL.reach - 2.0 + m


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    xb = XB(Y)
    if X > xb + 8.5:
        return 7
    if X > xb + 4.6:
        return 6
    if X > xb + 0.3:
        return 5
    if mound(X, Y) > 0.8:
        return 4 if nz < 0.8 else 8
    if on_path(X, Y):
        return 3
    if in_dig(X, Y):
        return 2
    if PL.r(X, Y) > PL.reach - 1.2:
        return 0
    if patchy(X, Y, 0) > 0.8:
        return 1
    if patchy(X, Y, 2) > 0.9:
        return 9
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['asGround'], M['asSteppe'], M['asDig'], M['asPath'], M['asStrata'], M['asBank'], M['asShore'],
                                                         M['asBed'], M['asMound'], M['asGravel']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def wall(x0, y0, x1, y1, t, h, z, role='mud', seg=2.0, jag=(0.55, 1.0)):
    """A wall from (x0, y0) to (x1, y1) on ground at z, its top worn into pieces of different heights."""
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, round(L / seg))
    a = math.atan2(y1 - y0, x1 - x0)
    for j in range(n):
        u = (j + 0.5) / n
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        if PL.r(x, y) < PL.reach - 2.5:
            K.turned_box(role, x, y, L / n, t, z - 0.5, z + h * rng.uniform(*jag), a)


def stepped_merlons(x0, y0, x1, y1, z, role='brick', w=1.0, d=0.8, h=1.1, step=1.9):
    """Assyrian stepped battlements along a parapet from (x0, y0) to (x1, y1)."""
    L = math.hypot(x1 - x0, y1 - y0)
    a = math.atan2(y1 - y0, x1 - x0)
    n = max(1, int(L / step))
    for k in range(n):
        u = (k + 0.5) / n
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        K.turned_box(role, x, y, w, d, z - 0.1, z + h * 0.6, a)
        K.turned_box(role, x, y, w * 0.5, d, z + h * 0.6, z + h, a)


# ------------------------------------------------------------------ the city wall along the plateau's edge, its towers
ys = [-38.0 + 2.0 * k for k in range(44)]
for k, (ya, yb) in enumerate(zip(ys, ys[1:])):
    xa, xb = XB(ya) - 3.2, XB(yb) - 3.2
    if PL.r(xb, yb) > PL.reach - 3.0:
        continue
    wall(xa, ya, xb, yb, 3.6, 5.0, ZP, jag=(0.75, 1.0), seg=2.1)
    if k % 6 == 2:                                # a tower standing out over the river
        xm, ym = (xa + xb) / 2 + 1.6, (ya + yb) / 2
        K.box('mud', xm - 3.2, ym - 2.6, xm + 2.2, ym + 2.6, ZP - 1.5, ZP + 5.8)
        K.box('mud', xm - 3.2 + rng.uniform(0.0, 1.5), ym - 2.6, xm + 2.2 - rng.uniform(0.0, 1.5), ym + 2.6 - rng.uniform(1.0, 2.5), ZP + 5.8, ZP + 6.9)

# the landward wall at the front, the dry moat before it, and the Tabira gate in it
TW, TD, TH, PW = 8.0, 9.0, 11.0, 4.6              # the gate towers' width, depth and height; the passage's width
for x0, x1 in ((-40.0, GX - PW / 2 - TW + 0.5), (GX + PW / 2 + TW - 0.5, XB(YF) - 3.0)):
    wall(x0, YF, x1, YF, 4.0, 5.2, ZP, jag=(0.6, 1.0), seg=2.2)
for s in (-1, 1):
    cx = GX + s * (PW / 2 + TW / 2)
    tx0, tx1, ty0, ty1 = cx - TW / 2, cx + TW / 2, YF - 3.2, YF - 3.2 + TD
    K.box('brick', tx0, ty0, tx1, ty1, ZP - 1.0, ZP + TH)
    K.box('brick', tx0 - 0.35, ty0 - 0.35, tx1 + 0.35, ty1 + 0.35, ZP - 1.0, ZP + 0.9)                 # the plinth
    for (ax, ay), (bx, by) in (((tx0, ty0), (tx1, ty0)), ((tx1, ty0), (tx1, ty1)), ((tx1, ty1), (tx0, ty1)), ((tx0, ty1), (tx0, ty0))):
        stepped_merlons(ax, ay, bx, by, ZP + TH)
    for bx in (tx0 + 1.2, tx1 - 1.2):             # the towers' shallow buttresses
        K.box('brick', bx - 0.5, ty0 - 0.4, bx + 0.5, ty0, ZP - 0.5, ZP + TH - 0.6)
    K.opening('dark', cx, ty0, ZP + 7.0, 0.8, 1.4, 0.0, -1.0, shape='rect', depth=0.3)          # a slit window
K.box('brick', GX - PW / 2 - 0.1, YF - 2.4, GX + PW / 2 + 0.1, YF + 4.8, ZP - 1.0, ZP + 8.2)        # the block over the passage
stepped_merlons(GX - PW / 2, YF - 2.4, GX + PW / 2, YF - 2.4, ZP + 8.2)
K.opening('dark', GX, YF - 2.4, ZP - 0.2, 3.4, 5.4, 0.0, -1.0, shape='round', depth=0.4)

# ------------------------------------------------------------------ the brick core's stumps on the mound, the excavated houses and temples
ZT = ZP + ZH
for x0, y0, x1, y1, h in ((-5.0, 9.0, 4.0, 17.0, 2.6), (-2.5, 11.0, 2.5, 15.5, 4.4), (4.0, 12.0, 7.0, 17.5, 1.6)):
    K.box('mud', x0, y0, x1, y1, ZT - 1.2, ZT - 0.6 + h)
for x0, y0, x1, y1 in DIGS:
    for k in range(int((x1 - x0) / 7.0)):
        for j in range(int((y1 - y0) / 6.0)):
            bx, by = x0 + 7.0 * k + rng.uniform(0.0, 1.0), y0 + 6.0 * j + rng.uniform(0.0, 1.0)
            w, d = rng.uniform(4.5, 6.2), rng.uniform(3.8, 5.2)
            if PL.r(bx + w / 2, by + d / 2) > PL.reach - 6.0 or mound(bx + w / 2, by + d / 2) > 0.3:
                continue
            z = H(bx, by)
            for ax, ay, cx, cy in ((bx, by, bx + w, by), (bx, by, bx, by + d), (bx + w, by, bx + w, by + d), (bx, by + d, bx + w * 0.6, by + d)):
                wall(ax, ay, cx, cy, 0.9, 1.4, z, jag=(0.35, 1.0), seg=1.6)

PX0, PY0, PX1, PY1 = PALACE                      # the Old Palace: rooms round a courtyard
CX0, CY0, CX1, CY1 = PX0 + 6.5, PY0 + 6.5, PX1 - 6.5, PY1 - 6.5
for x0, y0, x1, y1 in ((PX0, PY0, PX1, PY0), (PX1, PY0, PX1, PY1), (PX1, PY1, PX0, PY1), (PX0, PY1, PX0, PY0)):
    wall(x0, y0, x1, y1, 1.6, 2.4, ZP, jag=(0.45, 1.0))
for x0, y0, x1, y1 in ((CX0, CY0, CX1, CY0), (CX1, CY0, CX1, CY1), (CX1, CY1, CX0, CY1), (CX0, CY1, CX0, CY0)):
    wall(x0, y0, x1, y1, 1.2, 1.9, ZP, jag=(0.4, 1.0))
for k in range(1, 5):                             # the cross walls between the rooms
    x, y = PX0 + (PX1 - PX0) * k / 5, PY0 + (PY1 - PY0) * k / 5
    for a, b in ((PY0, CY0), (CY1, PY1)):
        wall(x, a, x, b, 0.9, 1.6, ZP, jag=(0.35, 1.0))
    for a, b in ((PX0, CX0), (CX1, PX1)):
        wall(a, y, b, y, 0.9, 1.6, ZP, jag=(0.35, 1.0))

# ------------------------------------------------------------------ the Tigris, scrub, visitors
river = [(XB(y) + 8.0, y) for y in range(-62, 64, 4)] + [(80.0, 62.0), (80.0, -62.0)]
K.clipped('water', river, -1.2, 0.0)
for y in range(-50, 52, 3):                       # tamarisk scrub along the shore
    x = XB(y) + rng.uniform(5.0, 7.5)
    if PL.r(x, y) < PL.reach - 2.0 and rng.random() < 0.7:
        for _ in range(rng.randint(2, 4)):
            bx, by = x + rng.uniform(-0.9, 0.9), y + rng.uniform(-1.2, 1.2)
            r = rng.uniform(0.6, 1.1)
            K.blob('tamarisk', bx, by, H(bx, by) + r * 0.5, r, 0.75)


def open_ground(x, y, m):
    if PL.r(x, y) > PL.reach - 1.5 - m or x > XB(y) - 6.0 - m or on_path(x, y, 1.6 + m) or in_dig(x, y, 1.0 + m) or mound(x, y) > 0.2:
        return False
    return not (abs(y - YF) < 3.5 + m or (abs(x - GX) < PW / 2 + TW + 1.5 + m and YF - 5.0 - m < y < YF + 7.0 + m))


for _ in range(200):                              # scrub clumps on the plateau
    x, y = rng.uniform(-55.0, 40.0), rng.uniform(-55.0, 55.0)
    if open_ground(x, y, 0.8):
        for _ in range(rng.randint(2, 4)):
            bx, by = x + rng.uniform(-0.7, 0.7), y + rng.uniform(-0.7, 0.7)
            r = rng.uniform(0.4, 0.8)
            K.blob('scrub', bx, by, H(bx, by) + r * 0.4, r, 0.6)
for _ in range(220):                              # tufts of steppe grass
    x, y = rng.uniform(-55.0, 40.0), rng.uniform(-55.0, 55.0)
    if open_ground(x, y, 0.0):
        K.blob('tuft', x, y, H(x, y) + 0.05, rng.uniform(0.25, 0.4), 0.45)

spots = [(GX + 0.8, YF - 5.0), (GX - 0.8, YF + 9.0), (-4.0, -20.0), (-1.0, 11.0), (2.5, 16.5), (10.0, -24.0), (-30.0, -14.0), (17.0, 2.0)]
K.people([(x, y, H(x, y)) for x, y in spots], PL.people_scale(1.0), seed=200200)

K.build({'mud': M['asMud'], 'brick': M['asBrick'], 'dark': M['asDark'], 'water': M['asWater'], 'tamarisk': M['asTamarisk'], 'scrub': M['asScrub'],
         'tuft': M['asTuft']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the gate turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('ashur')

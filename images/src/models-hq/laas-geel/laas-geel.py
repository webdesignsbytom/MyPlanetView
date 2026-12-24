# Laas Geel in the high-quality look (hq.py, parts.py), laid out in metres and drawn close, after the
# toon: the low granite outcrop in Somaliland's dry plain, a smooth whaleback of pinkish granite with
# great rounded boulders piled on it, streaked dark by the weather. In front the main rock shelter: a
# broad flat slab of granite lying as an overhang over a smooth wall, propped at its corners on two
# upright boulders, and on the wall the painted cattle, ochre and cream with dark brown outlines, the
# white bibs at their necks banded brown, their long lyre horns raised, with little herders among
# them; a smaller shelter to the left with two more cows. A gravel viewing path comes in from the front
# right to the shelter's floor, with a signboard and visitors. Flat-topped acacias stand about the
# outcrop, smaller boulders lie in the plain with dry grass, tufts, shrubs and stones, and three goats
# graze in front.
# The ground is one piece with the base, cut straight at its edge.
# Run: blender -b --factory-startup -P laas-geel.py -- laas-geel-1024.png 1024 laas-geel.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.08, origin=(0.0, 1.0))
S = PL.S
rng = random.Random(4433)


def varnished(mat, dark, across, down):
    """Weather streaks: dark stains running down the rock, a noise drawn out upright (`across` and `down`
    its scales in the tile's units) multiplied over the rock's own colour."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    src = bsdf.inputs['Base Color'].links[0].from_socket
    coord = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (across, across, down)
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Detail'].default_value = 3.0
    l.new(mp.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.5, (1, 1, 1, 1)
    els[1].position, els[1].color = 0.7, lin(dark)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(src, mix.inputs['A'])
    l.new(ramp.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


M['lgSoil'] = material('lgSoil', '#cfae84', 0.95, vary='#c29f74', vary_scale=18, bump=0.4, bump_scale=300)
M['lgGrass'] = material('lgGrass', '#bda46a', 0.95, vary='#a99358', vary_scale=40, bump=0.7, bump_scale=420)
M['lgPath'] = material('lgPath', '#e6d8ba', 0.95, vary='#d9caa9', vary_scale=60, bump=0.3, bump_scale=600)
M['lgDome'] = varnished(material('lgDome', '#a9886f', 0.85, vary='#97796a', vary_scale=10, bump=0.5, bump_scale=120), '#b0a8a1', 3.0, 0.6)
M['lgGranite'] = varnished(material('lgGranite', '#b8937b', 0.85, vary='#a5826c', vary_scale=12, bump=0.8, bump_scale=70), '#b0a8a0', 4.0, 0.5)
M['lgWall'] = material('lgWall', '#8c7464', 0.9, vary='#7f6858', vary_scale=20, bump=0.3, bump_scale=160, emission=('#8c7464', 0.12))
M['lgOchre'] = material('lgOchre', '#c8913a', 0.9, emission=('#c8913a', 0.25))
M['lgCream'] = material('lgCream', '#eee0bd', 0.9, emission=('#eee0bd', 0.25))
M['lgWhite'] = material('lgWhite', '#f7f3ea', 0.9, emission=('#f7f3ea', 0.25))
M['lgBrown'] = material('lgBrown', '#47311f', 0.9)
M['lgAcacia'] = material('lgAcacia', '#7d8f45', 0.85, vary='#6a7c3a', vary_scale=14, bump=0.35, bump_scale=90)
M['lgShrub'] = material('lgShrub', '#8a9150', 0.9, vary='#7a8246', vary_scale=12, bump=0.5, bump_scale=120)
M['lgTuft'] = material('lgTuft', '#c9b062', 0.9, vary='#b89f55', vary_scale=12, bump=0.5, bump_scale=150)
M['lgGoat'] = material('lgGoat', '#efe9dc', 0.8)
M['lgGoatDark'] = material('lgGoatDark', '#4d3b2f', 0.8)
M['lgSign'] = material('lgSign', '#6b4a30', 0.8, vary='#5e412a', vary_scale=30, bump=0.3, bump_scale=200)
M['lgBoard'] = material('lgBoard', '#efe6cf', 0.7)

DOME = (-0.5, 6.0, 14.0, 8.5, 1.6)              # the granite whaleback: middle, half sizes and height
SX, SY = -0.5, -1.0                             # the main shelter: the middle of its wall and the y of its face
LX, LY = -10.6, 0.5                             # the little shelter to the left
PATH = ((15.0, -13.5), (10.0, -9.5), (5.0, -6.5), (0.5, -4.0))
HEAP = ((-8.0, 4.0, 3.2, 2.8, 2.4), (6.5, 2.2, 3.0, 2.6, 2.3), (-1.5, 5.5, 4.2, 3.2, 2.2), (-5.0, 8.5, 3.4, 2.8, 2.3),     # boulders on
        (3.5, 7.8, 3.2, 2.7, 2.3), (-11.0, 7.2, 2.4, 2.2, 1.8), (9.8, 6.2, 2.3, 2.0, 1.8), (0.0, 11.0, 2.8, 2.4, 2.0),       # the ground:
        (-8.5, 11.5, 2.2, 2.0, 1.6), (7.0, 11.0, 2.0, 1.8, 1.5),                                                           # x, y, half
        (-5.5, -9.5, 2.0, 1.7, 1.3), (9.5, -4.5, 2.4, 2.0, 1.6), (12.2, -5.6, 1.5, 1.3, 1.1),                             # sizes
        (-13.0, -6.0, 1.5, 1.3, 1.1), (3.8, -13.2, 1.3, 1.1, 0.9), (-2.0, -14.2, 0.9, 0.8, 0.6))
PILED = ((2, 0.3, 0.3, 3.0, 2.5, 1.6), (0, 0.4, 0.2, 2.0, 1.8, 1.5), (4, 0.3, 0.2, 2.0, 1.8, 1.5), (1, 0.2, 0.3, 1.6, 1.4, 1.2))
ACACIAS = ((-9.0, -11.0), (7.0, -11.0), (13.5, 2.0), (11.5, 8.0), (-13.5, 5.0))
SIGN = (4.8, -5.2)
SPOTS_XY = ((-7.4, -5.4), (6.4, -5.0), (3.4, -8.6), (9.6, -9.6), (-2.8, -11.6))
GOATS = ((-3.6, -7.0, 0.3, 'lgGoat'), (-1.4, -8.6, -0.5, 'lgGoatDark'), (1.6, -7.4, 2.8, 'lgGoat'))


def dome(X, Y):
    rho = (abs((X - DOME[0]) / DOME[2]) ** 2.5 + abs((Y - DOME[1]) / DOME[3]) ** 2.5) ** 0.4
    return DOME[4] * (1.0 - sst(0.3, 1.0, rho))


def ground(X, Y):
    return 0.12 * math.sin(X / 4.3) * math.cos(Y / 3.7) + 0.08 * math.sin(X / 2.2 + Y / 2.9) + dome(X, Y)


def path_dist(X, Y):
    best = 99.0
    for k in range(len(PATH) - 1):
        (xa, ya), (xb, yb) = PATH[k], PATH[k + 1]
        dx, dy = xb - xa, yb - ya
        t = min(1.0, max(0.0, ((X - xa) * dx + (Y - ya) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - xa - t * dx, Y - ya - t * dy))
    return best


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if path_dist(X, Y) < 1.0 or (abs(X - SX) < 5.4 and SY - 2.8 < Y < SY):
        return 2
    if dome(X, Y) > 0.3:
        return 3
    if math.sin(X / 2.6 + 0.7) * math.cos(Y / 2.1) + 0.5 * math.sin(X / 1.1 - Y / 1.4) > 0.3:
        return 1
    return 0


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['lgSoil'], M['lgGrass'], M['lgPath'], M['lgDome']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def boulder(name, x, y, z, sx, sy, sz, k, mat, blend=0.8, yaw=0.0, tilt=0.0):
    """A granite boulder: a block weathered round, its faces swelling, turned and tilted. Gives back the
    height of its top."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=8, use_grid_fill=True)
    turn = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(tilt, 3, 'X')
    top = z
    for v in bm.verts:
        q = v.co.lerp(v.co.normalized(), blend)
        f = (1.0 + 0.1 * math.sin(2.1 * q.x + k) * math.cos(1.7 * q.y + 2 * k) + 0.06 * math.sin(3.7 * q.z + q.x + k)
             + 0.03 * math.sin(7.3 * q.x + 5.1 * q.y + k))
        o = turn @ Vector((sx * q.x * f, sy * q.y * f, sz * q.z * f))
        v.co = PL.p(x + o.x, y + o.y, z + o.z)
        top = max(top, z + o.z)
    finish(name, bm, mat, smooth_all=True)
    return top


def shelter_wall(name, cx, fy, w, h, d, z0, k):
    """A shelter's back wall: a smooth face of rock to the front at y = fy, w wide, from z0 up h, its
    outline worn round, the rock running back d to a boulder behind."""
    front, back = [], []
    bm = bmesh.new()
    for j in range(32):
        t = 2 * math.pi * j / 32
        c, sn = math.cos(t), math.sin(t)
        n = 1.0 + 0.03 * math.sin(3 * t + k) + 0.02 * math.sin(7 * t + 2 * k)
        u = 0.5 * w * n * math.copysign(abs(c) ** 0.45, c)
        z = z0 + 0.5 * h - 0.3 + 0.5 * (h + 0.6) * n * math.copysign(abs(sn) ** 0.45, sn)
        front.append(bm.verts.new(PL.p(cx + u, fy, z)))
        back.append(bm.verts.new(PL.p(cx + 0.85 * u, fy + d, z)))
    add_prism(bm, front, back)
    finish(name, bm, M['lgWall'])
    boulder(name + 'Back', cx, fy + d, z0 + 0.4 * h, 0.5 * w, 0.4 * d, 0.6 * h, k + 5, M['lgGranite'])


def paint(role, fy, outline, d):
    """A patch of paint on a shelter's wall (its face at y = fy): outline (x, z), standing out d."""
    K.relief(role, 0.0, fy, 0.0, -1.0, -0.02, d, outline)


def ellipse(cx, cz, a, b, tilt=0.0):
    pts = []
    for j in range(18):
        t = 2 * math.pi * j / 18
        u, v = a * math.cos(t), b * math.sin(t)
        pts.append((cx + u * math.cos(tilt) - v * math.sin(tilt), cz + u * math.sin(tilt) + v * math.cos(tilt)))
    return pts


def stroke(role, fy, pts, w, d=0.014):
    """A painted line: a polyline of (x, z) points, w wide."""
    left, right = [], []
    for i, (u, z) in enumerate(pts):
        if i == 0:
            du, dz = pts[1][0] - u, pts[1][1] - z
        elif i == len(pts) - 1:
            du, dz = u - pts[i - 1][0], z - pts[i - 1][1]
        else:
            du, dz = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(du, dz)
        nu, nz = -dz / L * 0.5 * w, du / L * 0.5 * w
        left.append((u + nu, z + nz))
        right.append((u - nu, z - nz))
    paint(role, fy, left + list(reversed(right)), d)


def cow(fy, x, z, s, fill, e):
    """A painted cow, e = 1 facing right or -1 left: its body filled and outlined dark, banded across, the
    white bib under its neck banded brown, a small head and long lyre horns, thin legs."""
    paint('brown', fy, ellipse(x, z + 0.58 * s, 0.62 * s, 0.3 * s, 0.06 * e), 0.012)
    paint(fill, fy, ellipse(x, z + 0.58 * s, 0.54 * s, 0.23 * s, 0.06 * e), 0.022)
    for b in (-0.2, 0.12):
        stroke('brown', fy, [(x + (b - 0.04) * s * e, z + 0.4 * s), (x + (b + 0.04) * s * e, z + 0.78 * s)], 0.05 * s, 0.03)
    paint('white', fy, [(x + 0.38 * s * e, z + 0.68 * s), (x + 0.7 * s * e, z + 0.9 * s), (x + 0.8 * s * e, z + 0.62 * s), (x + 0.62 * s * e, z + 0.28 * s),
                        (x + 0.42 * s * e, z + 0.4 * s)], 0.03)
    for b in (0.48, 0.6, 0.72):
        stroke('brown', fy, [(x + 0.5 * s * e, z + b * s), (x + 0.75 * s * e, z + (b + 0.08) * s)], 0.035 * s, 0.038)
    stroke('brown', fy, [(x + 0.64 * s * e, z + 0.84 * s), (x + 0.84 * s * e, z + 0.98 * s)], 0.12 * s)
    paint('brown', fy, ellipse(x + 0.92 * s * e, z + 1.0 * s, 0.16 * s, 0.095 * s, -0.5 * e), 0.016)
    stroke('brown', fy, [(x + 0.86 * s * e, z + 1.08 * s), (x + 0.68 * s * e, z + 1.3 * s), (x + 0.7 * s * e, z + 1.52 * s), (x + 0.8 * s * e, z + 1.62 * s)], 0.065 * s)
    stroke('brown', fy, [(x + 0.98 * s * e, z + 1.08 * s), (x + 1.16 * s * e, z + 1.3 * s), (x + 1.14 * s * e, z + 1.52 * s), (x + 1.04 * s * e, z + 1.62 * s)], 0.065 * s)
    for lx in (-0.4, -0.24, 0.22, 0.36):
        stroke('brown', fy, [(x + lx * s * e, z + 0.36 * s), (x + (lx + 0.03) * s * e, z)], 0.05 * s)
    stroke('brown', fy, [(x - 0.6 * s * e, z + 0.66 * s), (x - 0.72 * s * e, z + 0.42 * s)], 0.035 * s)


def herder(fy, x, z, s):
    """A little painted figure, arms raised."""
    paint('brown', fy, ellipse(x, z + 0.92 * s, 0.09 * s, 0.09 * s), 0.016)
    stroke('brown', fy, [(x, z + 0.82 * s), (x, z + 0.42 * s)], 0.09 * s)
    stroke('brown', fy, [(x - 0.26 * s, z + 1.0 * s), (x - 0.14 * s, z + 0.72 * s), (x + 0.14 * s, z + 0.72 * s), (x + 0.26 * s, z + 1.0 * s)], 0.06 * s)
    stroke('brown', fy, [(x - 0.18 * s, z), (x, z + 0.44 * s), (x + 0.18 * s, z)], 0.06 * s)


# ------------------------------------------------------------------ the main shelter: wall, overhang, props, paintings
FL = ground(SX, SY)
shelter_wall('shelterWall', SX, SY, 10.0, 4.6, 3.5, FL, 2)
boulder('overhang', SX, SY + 1.1, FL + 5.15, 6.6, 2.9, 0.75, 3, M['lgGranite'], blend=0.5, yaw=0.03)
for k, (x, y) in enumerate(((SX - 5.9, SY - 1.2), (SX + 5.5, SY - 1.1))):
    boulder(f'prop{k}', x, y, ground(x, y) + 1.35, 1.5, 1.3, 3.1, 7 + k, M['lgGranite'], blend=0.85, yaw=0.3 * k)
FW = SY - 0.005
for x, e, fill in ((-3.7, 1, 'ochre'), (-0.6, -1, 'cream'), (2.3, 1, 'ochre')):
    cow(FW, x, FL + 1.95, 1.05, fill, e)
for x, e, fill in ((-2.3, -1, 'cream'), (0.9, 1, 'ochre')):
    cow(FW, x, FL + 0.3, 1.05, fill, e)
for x, z in ((-4.3, 0.45), (2.65, 0.4), (3.2, 0.35)):
    herder(FW, x, FL + z, 0.85)

# ------------------------------------------------------------------ the little shelter to the left
LF = ground(LX, LY)
shelter_wall('leftWall', LX, LY, 4.0, 2.8, 2.6, LF, 6)
boulder('leftOverhang', LX, LY + 0.8, LF + 3.15, 2.9, 1.8, 0.6, 12, M['lgGranite'], blend=0.5, yaw=-0.05)
boulder('leftProp', LX - 2.8, LY - 0.8, ground(LX - 2.8, LY - 0.8) + 0.9, 1.0, 0.9, 1.9, 13, M['lgGranite'], blend=0.85)
for x, e, fill in ((-11.45, 1, 'ochre'), (-9.35, -1, 'cream')):
    cow(LY - 0.005, x, LF + 0.6, 0.95, fill, e)

# ------------------------------------------------------------------ the boulders piled on the outcrop and lying in the plain
TOPS = []
for k, (x, y, sx, sy, sz) in enumerate(HEAP):
    TOPS.append(boulder(f'boulder{k}', x, y, ground(x, y) + 0.45 * sz, sx, sy, sz, k + 21, M['lgGranite'], yaw=rng.uniform(-0.6, 0.6), tilt=rng.uniform(-0.1, 0.1)))
for k, (j, dx, dy, sx, sy, sz) in enumerate(PILED):
    boulder(f'piled{k}', HEAP[j][0] + dx, HEAP[j][1] + dy, TOPS[j] + 0.55 * sz, sx, sy, sz, k + 41, M['lgGranite'], yaw=rng.uniform(-1.0, 1.0), tilt=rng.uniform(-0.15, 0.15))

# ------------------------------------------------------------------ acacias, the signboard, the goats, the plain's scrub and stones, visitors
CROWNS = []
for k, (x, y) in enumerate(ACACIAS):
    z = ground(x, y)
    h = rng.uniform(3.8, 4.4)
    bar(f'acacia{k}', M['trunk'], PL.p(x, y, z - 0.2), PL.p(x + 0.3, y - 0.2, z + 0.7 * h), 0.3 * S)
    for j in range(3):
        a = 2 * math.pi * j / 3 + rng.uniform(-0.4, 0.4)
        bar(f'acacia{k}b{j}', M['trunk'], PL.p(x + 0.3, y - 0.2, z + 0.7 * h), PL.p(x + 0.3 + 1.5 * math.cos(a), y - 0.2 + 1.5 * math.sin(a), z + h), 0.18 * S)
    for j in range(10):
        a = 2 * math.pi * j / 10 + rng.uniform(-0.3, 0.3)
        d = rng.uniform(0.5, 1.8)
        CROWNS.append((PL.p(x + 0.3 + d * math.cos(a), y - 0.2 + d * math.sin(a), z + h + rng.uniform(-0.1, 0.25)), rng.uniform(1.0, 1.3) * S, 0.38))
blob_cloud('acacias', M['lgAcacia'], CROWNS, subdivisions=2)

z = ground(*SIGN)
for dx in (-0.5, 0.5):
    bar(f'signPost{dx}', M['lgSign'], PL.p(SIGN[0] + dx, SIGN[1], z - 0.2), PL.p(SIGN[0] + dx, SIGN[1], z + 1.0), 0.1 * S)
K.box('sign', SIGN[0] - 0.7, SIGN[1] - 0.06, SIGN[0] + 0.7, SIGN[1] + 0.06, z + 0.75, z + 1.55)
K.box('board', SIGN[0] - 0.6, SIGN[1] - 0.08, SIGN[0] + 0.6, SIGN[1] - 0.06, z + 0.85, z + 1.45)

GS = 1.4                                                                           # goats drawn a little large, as the visitors are
for k, (x, y, a, key) in enumerate(GOATS):
    z = ground(x, y)
    c, s = math.cos(a), math.sin(a)
    parts = []
    for u, v, h, r, squat in ((-0.2, 0.0, 0.62, 0.3, 0.8), (0.16, 0.0, 0.64, 0.3, 0.8), (0.4, 0.0, 0.8, 0.13, 1.0), (0.52, 0.0, 0.9, 0.15, 0.8)):
        parts.append((PL.p(x + GS * (u * c - v * s), y + GS * (u * s + v * c), z + GS * h), GS * r * S, squat))
    blob_cloud(f'goat{k}', M[key], parts, subdivisions=2)
    for u, v in ((-0.3, -0.12), (-0.3, 0.12), (0.26, -0.12), (0.26, 0.12)):
        bar(f'goat{k}leg{u}{v}', M[key], PL.p(x + GS * (u * c - v * s), y + GS * (u * s + v * c), z + GS * 0.5), PL.p(x + GS * (u * c - v * s), y + GS * (u * s + v * c), z), GS * 0.07 * S)
    for v in (-0.05, 0.05):
        bar(f'goat{k}horn{v}', M['lgGoatDark'], PL.p(x + GS * (0.5 * c - v * s), y + GS * (0.5 * s + v * c), z + GS * 1.0),
            PL.p(x + GS * (0.38 * c - 1.6 * v * s), y + GS * (0.38 * s + 1.6 * v * c), z + GS * 1.16), GS * 0.035 * S)


def open_ground(X, Y, m):
    """Whether (X, Y) is open plain, m metres clear of the rocks, the path, the trees, the goats, the
    visitors and the edge."""
    clear = PL.r(X, Y) < PL.reach - 1.0 and path_dist(X, Y) > 1.0 + m and dome(X, Y) < 0.6 and not (abs(X - SX) < 7.5 + m and SY - 3.0 - m < Y < SY + 4.0)
    clear = clear and not (abs(X - LX) < 3.6 + m and LY - 1.8 - m < Y < LY + 3.0)
    for bd in HEAP:
        clear = clear and math.hypot((X - bd[0]) / (bd[2] + m), (Y - bd[1]) / (bd[3] + m)) > 1.0
    for ax, ay in ACACIAS:
        clear = clear and math.hypot(X - ax, Y - ay) > 0.6 + m
    for gd in GOATS:
        clear = clear and math.hypot(X - gd[0], Y - gd[1]) > 1.0 + m
    for px, py in SPOTS_XY:
        clear = clear and math.hypot(X - px, Y - py) > 0.6 + m
    return clear and math.hypot(X - SIGN[0], Y - SIGN[1]) > 0.9 + m


def scatter(n, m):
    """n spots on open plain, m metres clear."""
    spots = []
    while len(spots) < n:
        X, Y = rng.uniform(-18.0, 18.0), rng.uniform(-17.0, 19.0)
        if open_ground(X, Y, m):
            spots.append((X, Y))
    return spots


for X, Y in scatter(100, 0.2):                                                         # tufts of dry grass
    r = rng.uniform(0.2, 0.35)
    K.blob('tuft', X, Y, ground(X, Y) + 0.5 * r, r, 1.3)
    K.blob('tuft', X + 0.4 * r, Y - 0.3 * r, ground(X, Y) + 0.35 * r, 0.7 * r, 1.2)
for X, Y in scatter(36, 0.5):                                                         # low thorn shrubs
    r = rng.uniform(0.45, 0.8)
    K.blob('shrub', X, Y, ground(X, Y) + 0.45 * r, r, 0.7)
    K.blob('shrub', X - 0.6 * r, Y + 0.3 * r, ground(X, Y) + 0.3 * r, 0.7 * r, 0.7)
for k, (X, Y) in enumerate(scatter(45, 0.1)):                                        # granite stones
    r = rng.uniform(0.2, 0.5)
    boulder(f'stone{k}', X, Y, ground(X, Y) + 0.2 * r, r, 0.85 * r, 0.6 * r, k + 60, M['lgGranite'], yaw=rng.uniform(0.0, 3.0))
K.people([(x, y, ground(x, y)) for x, y in SPOTS_XY], PL.people_scale(), seed=4433)
K.build({'brown': M['lgBrown'], 'ochre': M['lgOchre'], 'cream': M['lgCream'], 'white': M['lgWhite'], 'sign': M['lgSign'], 'board': M['lgBoard'],
         'tuft': M['lgTuft'], 'shrub': M['lgShrub']})

# turned a little so the shelter's wall looks to the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('laas-geel')

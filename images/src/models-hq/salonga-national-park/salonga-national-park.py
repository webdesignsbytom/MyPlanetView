# Salonga National Park, DR Congo, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and
# kept low, as a museum model of the heart of the Congo Basin's rainforest: a broad blackwater river, dark as tea,
# winding across the tile between sandbars, its banks walled with dense forest, taller trees standing out of the
# canopy behind, raffia palms leaning over the water; on a sandy clearing of the near bank a troop of bonobos, some
# sitting and grooming, one standing upright, one knuckle-walking, a mother with her infant on her back, watched
# by two researchers; across the river a pair of forest elephants drinking at a sandbar; rangers poling a dugout
# pirogue downstream.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P salonga-national-park.py -- salonga-national-park-1024.png 1024 salonga-national-park.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import Quaternion

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.06)
S = PL.S
rng = random.Random(1970)                           # the year the park was founded
LEVEL = -0.025                                      # the river's surface, tile units above G
ZW = LEVEL / S                                      # the same in metres
RIVER = [(1.7, 0.6), (0.8, 0.3), (0.0, 0.06), (-0.8, 0.1), (-1.7, -0.22)]      # tile units, upstream first
BANK = (0.0, -0.64, 0.42)                           # the bonobos' clearing on the near bank: middle and radius


def line_y(pts, x):
    """The y of a line through points (any order in x) at x, held level past its ends."""
    pts = sorted(pts)
    if x <= pts[0][0]:
        return pts[0][1]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        if x <= bx:
            return ay + (by - ay) * (x - ax) / (bx - ax)
    return pts[-1][1]


# ------------------------------------------------------------------ materials
BON = material('slBonobo', '#242120', 0.75, vary='#2d2928', vary_scale=300, bump=0.4, bump_scale=900)
ELE = material('slElephant', '#6f6863', 0.8, vary='#655e59', vary_scale=200, bump=0.4, bump_scale=900)
IVORY = material('slIvory', '#e3d8bf', 0.5)
HULL = cavity(material('slPirogue', '#8a6446', 0.8, vary='#7d5a3e', vary_scale=80, bump=0.3, bump_scale=500), 0.02, 0.5)
POLE = material('slPole', '#8a7050', 0.8)
FROND = material('slRaffia', '#5a7d34', 0.8, vary='#648a3a', vary_scale=60)
PALM = material('slRaffiaTrunk', '#5f4f3d', 0.9, vary='#6a5843', vary_scale=200, bump=0.8, bump_scale=900)

# ------------------------------------------------------------------ the ground: the forest floor, the blackwater river
land = Land(grass=('#4f6f33', '#58793a'), earth='#6b5a42')
riv = meander_river(land, RIVER, width=0.36, level=LEVEL, wiggle=0.35, seed=9, bar='sand', reeds=70, riffles=0, colour='#463a2a')
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    """The ground's height in metres under (x, y) metres, the lowest under a footprint of radius r metres."""
    return land.ground(x * S, y * S, r * S) / S


def in_river(tx, ty, side):
    """A point in the river by the sample nearest (tx, ty), tile units: side -1 towards the near bank, 1 the far, 0
    mid-stream; with the river's heading downstream there."""
    k = min(range(len(riv.P)), key=lambda j: math.hypot(riv.P[j][0] - tx, riv.P[j][1] - ty))
    m = 0.45 * min(riv.hwIn[k], riv.hwOut[k])
    a_, b_ = riv.at(k, m), riv.at(k, -m)
    near, far = (a_, b_) if a_[1] < b_[1] else (b_, a_)
    p = (near, riv.at(k, 0.0), far)[side + 1]
    return p[0], p[1], math.atan2(riv.F[k][5], riv.F[k][4])


def shore(tx, side, r, extra):
    """The tile point on the river's near (side -1) or far (side 1) bank across from the sample nearest x = tx,
    where a footprint of radius r first stands dry, then `extra` further from the water."""
    k = min(range(len(riv.P)), key=lambda j: abs(riv.P[j][0] - tx))
    sgn = side if riv.at(k, 0.1)[1] > riv.P[k][1] else -side
    for i in range(80):
        x, y = riv.at(k, sgn * 0.01 * i)
        if land.ground(x, y, r) > LEVEL + 0.01:
            return riv.at(k, sgn * (0.01 * i + extra))
    return riv.at(k, sgn * 0.8)


# ------------------------------------------------------------------ the sculpted shapes: metaball bodies, tapered limbs
BODIES = {}
SHAPES = {}


def part(mat):
    return SHAPES.setdefault(mat, bmesh.new())


def ball(mat, x, y, z, r, size=(1.0, 1.0, 1.0), yaw=0.0, pitch=0.0):
    BODIES.setdefault(mat, []).append((PL.p(x, y, z), r * S, size, Quaternion((0.0, 0.0, 1.0), yaw) @ Quaternion((0.0, 1.0, 0.0), pitch)))


def local(x0, y0, a, u, v):
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def limb(bm, p0, p1, r0, r1, segs=8):
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


def bonobo(x0, y0, a, s, pose):
    """A bonobo, s of its size, slighter than a chimpanzee: sitting with its arms down before it, standing upright
    on its long legs, or knuckle-walking with its back level."""
    z0 = gz(x0, y0, 0.3 * s)

    def b(u, v, w, r, size=(1.0, 1.0, 1.0)):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(BON, x, y, z0 + w * s, r * s, size, a)

    def arm(p, q, r0, r1):
        limb(part(BON), local(x0, y0, a, p[0] * s, p[1] * s) + (z0 + p[2] * s,), local(x0, y0, a, q[0] * s, q[1] * s) + (z0 + q[2] * s,), r0 * s, r1 * s)
    if pose == 'sit':
        b(0.0, 0.0, 0.3, 0.25, (1.0, 1.0, 1.1))
        b(0.03, 0.0, 0.58, 0.22)
        b(0.08, 0.0, 0.86, 0.14, (1.0, 0.9, 1.1))
        for v in (-1.0, 1.0):
            arm((0.05, 0.2 * v, 0.68), (0.3, 0.19 * v, 0.12), 0.08, 0.06)
            b(0.24, 0.14 * v, 0.12, 0.12, (1.6, 1.0, 0.8))
    elif pose == 'stand':
        b(0.0, 0.0, 0.62, 0.21)
        b(0.02, 0.0, 0.92, 0.23)
        b(0.05, 0.0, 1.22, 0.14, (1.0, 0.9, 1.1))
        for v in (-1.0, 1.0):
            arm((0.0, 0.11 * v, 0.6), (0.02, 0.13 * v, 0.05), 0.09, 0.06)
            arm((0.02, 0.25 * v, 1.02), (0.06, 0.29 * v, 0.42), 0.07, 0.055)
    else:
        b(-0.3, 0.0, 0.58, 0.21)
        b(0.0, 0.0, 0.66, 0.24, (1.4, 1.0, 0.9))
        b(0.27, 0.0, 0.7, 0.23)
        b(0.5, 0.0, 0.76, 0.14, (1.0, 0.9, 1.1))
        for v in (-1.0, 1.0):
            arm((0.3, 0.19 * v, 0.66), (0.38, 0.21 * v, 0.05), 0.08, 0.06)
            arm((-0.3, 0.14 * v, 0.48), (-0.2, 0.15 * v, 0.05), 0.08, 0.06)


def elephant(x0, y0, a, s):
    """A forest elephant drinking, s of its size: smaller than the savanna's, its ears rounder, its tusks straight
    and pointing down, its trunk curled down to the water."""
    z0 = gz(x0, y0, 1.0 * s)

    def b(u, v, w, r, size=(1.0, 1.0, 1.0), yaw=0.0):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(ELE, x, y, z0 + w * s, r * s, size, a + yaw)
    b(0.05, 0.0, 1.85, 0.92, (1.35, 0.95, 1.05))
    b(-0.8, 0.0, 1.75, 0.8)
    b(0.75, 0.0, 1.95, 0.82)
    b(1.5, 0.0, 1.75, 0.58, (0.95, 0.85, 1.05))
    for v in (-1.0, 1.0):
        b(1.15, 0.58 * v, 1.85, 0.55, (0.2, 1.0, 1.0), 0.4 * v)
        for u in (0.75, -0.8):
            for k, w in enumerate((1.35, 0.98, 0.65, 0.32)):
                b(u, 0.42 * v, w, 0.32 - 0.012 * k)
        root = local(x0, y0, a, 1.85 * s, 0.2 * v * s) + (z0 + 1.3 * s,)
        tip = local(x0, y0, a, 2.15 * s, 0.22 * v * s) + (z0 + 0.6 * s,)
        limb(part(IVORY), root, tip, 0.07 * s, 0.03 * s)
    for k in range(11):
        t = k / 10.0
        b(1.95 + 0.4 * t, 0.0, 1.6 - 1.9 * t, 0.2 - 0.09 * t)
    b(-1.65, 0.0, 1.2, 0.07, (1.0, 1.0, 3.2))


FRONDS = bmesh.new()


def frond(base_, a, p0, ln):
    """One long feathery frond: a strip arching up and over, its leaflets drooping either side of the midrib."""
    up = Vector((0.0, 0.0, 1.0))
    hor = Vector((math.cos(a), math.sin(a), 0.0))
    across = hor.cross(up).normalized()
    c, pts = base_.copy(), []
    for i in range(8):
        t = i / 7
        pts.append((c.copy(), 0.55 * math.sin(math.pi * min(1.0, 0.12 + 0.95 * t)) ** 0.6 * S))
        pitch = p0 - (p0 + 0.6) * t
        c += (hor * math.cos(pitch) + up * math.sin(pitch)) * ln / 7 * S
    rows_ = [[FRONDS.verts.new(q - across * w - up * 0.3 * w), FRONDS.verts.new(q), FRONDS.verts.new(q + across * w - up * 0.3 * w)] for q, w in pts]
    for ra, rb in zip(rows_, rows_[1:]):
        FRONDS.faces.new((ra[0], ra[1], rb[1], rb[0]))
        FRONDS.faces.new((ra[1], ra[2], rb[2], rb[1]))


def raffia(x0, y0, lean):
    """A raffia palm leaning out over the water: a short stout trunk, its huge fronds rising and arching over."""
    z0 = gz(x0, y0)
    h = rng.uniform(2.6, 3.6)
    tx, ty = x0 + 0.5 * math.cos(lean), y0 + 0.5 * math.sin(lean)
    limb(part(PALM), (x0, y0, z0 - 0.2), (tx, ty, z0 + h), 0.32, 0.26)
    top = PL.p(tx, ty, z0 + h)
    a0 = rng.uniform(0.0, 2 * math.pi)
    for k in range(13):
        frond(top, a0 + 2.4 * k, rng.uniform(0.75, 1.15), rng.uniform(5.0, 6.5))


def pirogue(X, Y, a):
    """A dugout pirogue hollowed from one log, long and narrow, both ends rising to a point; returns its paddlers' spots."""
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v, z):
        return PL.p(X + 1.8 * (u * ca - v * sa), Y + 1.8 * (u * sa + v * ca), ZW + 1.8 * z)

    def spot(u, z):
        return X + 1.8 * u * ca, Y + 1.8 * u * sa, ZW + 1.8 * z
    rings = []
    for i in range(21):
        t = 2.0 * i / 20 - 1.0
        w = 0.42 * (1.0 - abs(t) ** 2.2) + 0.02                        # the beam narrowing to a point at each end
        zg = 0.42 + 0.38 * abs(t) ** 3                                  # the gunwale sweeping up at bow and stern
        keel = 0.62 - 0.25 * abs(t) ** 2
        outer = [(-w * math.cos(math.pi * k / 6), zg - keel * math.sin(math.pi * k / 6) ** 0.8) for k in range(7)]
        inner = [(-0.78 * w * math.cos(math.pi * k / 6), zg - (keel - 0.2) * math.sin(math.pi * k / 6) ** 0.8) for k in range(6, -1, -1)]
        rings.append([at(3.0 * t, v, z) for v, z in outer + inner])
    loft('slPirogue', HULL, rings, cap=True, smooth=False)
    tube('slPaddle', POLE, [at(-2.3, 0.5, 1.6), at(-2.85, 0.75, -0.5)], 0.035 * S)
    return [spot(-2.25, 0.25), spot(-0.4, -0.35), spot(1.2, -0.35)]           # the paddler standing at the stern, two sitting


# ------------------------------------------------------------------ the layout, tile units: kept clear before the wood and the grass
bx0, by0, br = BANK
TROOP = [((bx0 - 0.2, by0 + 0.08), 1.2, 'sit'), ((bx0 - 0.05, by0 + 0.14), 4.0, 'sit'), ((bx0 + 0.17, by0 + 0.03), 2.2, 'sit'),
         ((bx0 + 0.03, by0 - 0.1), 1.6, 'stand'), ((bx0 + 0.32, by0 - 0.13), 3.4, 'walk'), ((bx0 - 0.3, by0 - 0.08), 0.4, 'walk'),
         ((bx0 + 0.28, by0 + 0.17), 4.6, 'sit')]
for (x, y), *_ in TROOP:
    land.occupy(x, y, 0.09)
WATCHERS = [(bx0 - 0.42, by0 - 0.28), (bx0 - 0.31, by0 - 0.34)]
for x, y in WATCHERS:
    land.occupy(x, y, 0.04)
ELES = [shore(-0.66, 1, 0.1, 0.06), shore(-0.4, 1, 0.1, 0.1)]
for x, y in ELES:
    land.occupy(x, y, 0.14)
PALMS = []
for tx, side in ((-1.05, -1), (0.75, -1), (0.3, 1), (-1.0, 1)):
    x, y = shore(tx, side, 0.04, 0.05)
    PALMS.append((x, y, -side * math.pi / 2))
    land.occupy(x, y, 0.1)


# ------------------------------------------------------------------ the rainforest: taller trees out of the canopy behind, the walls of forest along the banks, a little grass
def forest(x, y):
    """Above 0 in the forest: the whole tile out to the rim but the bonobos' clearing, which runs down to the water;
    the river and its sand bars keep the trees off themselves, so the forest stands right up to the banks."""
    return min(1.0 - math.hypot(x, y) / (PL.reach * S), (math.hypot(x - bx0, y - min(by0, max(by0 - 0.2, y))) - br) / 0.15)


def fringe(x, y):
    """The lower trees along both banks, so the canopy steps down to the water and the river shows over it."""
    return min(forest(x, y), (0.32 - abs(y - line_y(RIVER, x))) / 0.1)


wood(land, forest, kind='broadleaf', size=0.14, density=0.3, cap=18, gaps=0.6, seed=11, colours=('#4f7d38', '#5a873f', '#46723a'))
wood(land, fringe, kind='broadleaf', size=0.07, density=1.4, cap=160, gaps=0.05, edge=0.1, seed=14, colours=('#3d6a31', '#47733a', '#365f2d'))
wood(land, forest, kind='broadleaf', size=0.1, density=1.6, cap=380, gaps=0.06, edge=0.15, seed=12, colours=('#2b5329', '#35612f', '#3f6b34'))
grass_drifts(land, (bx0, by0, br), size=0.04, cap=110, seed=15, density=0.8, colours=('#5d7f36', '#6c8c3e', '#4f7330'))

# ------------------------------------------------------------------ the bonobos, the elephants, the palms, the pirogue, the people
for (x, y), a, pose in TROOP:
    bonobo(x / S, y / S, a, 2.2, pose)
mx, my = TROOP[5][0]                                                    # the infant riding on its mother's back
ball(BON, mx / S - 0.4 * math.cos(0.4), my / S - 0.4 * math.sin(0.4), gz(mx / S, my / S) + 2.0, 0.33, (1.2, 0.9, 0.8), 0.4)
for (x, y), a in zip(ELES, (-1.4, -1.75)):
    elephant(x / S, y / S, a, 0.85)
for x, y, lean in PALMS:
    raffia(x / S, y / S, lean)
finish('slRaffiaFronds', FRONDS, FROND, smooth_sides=True)
kx, ky, ka = in_river(0.4, 0.2, 0)
SPOTS = pirogue(kx / S, ky / S, ka)
SPOTS += [(x / S, y / S, gz(x / S, y / S)) for x, y in WATCHERS]
K.people(SPOTS, PL.people_scale(1.5), seed=1970)

for mat_, els in BODIES.items():
    mb = bpy.data.metaballs.new(f'{mat_.name}Body')
    mb.resolution = mb.render_resolution = 0.0012
    for c, r, size, q in els:
        el = mb.elements.new(type='ELLIPSOID')
        el.co = c
        el.radius = 1.6 * r
        el.size_x, el.size_y, el.size_z = size
        el.rotation = q
    mb.materials.append(mat_)
    bpy.context.collection.objects.link(bpy.data.objects.new(f'{mat_.name}Body', mb))
for mat_, bm_ in SHAPES.items():
    finish(f'{mat_.name}Shape', bm_, mat_, smooth_all=True)

R_TURN = Matrix.Rotation(math.radians(-12.0), 4, 'Z')   # the bonobos' bank to the camera, the river across behind them
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('salonga-national-park')

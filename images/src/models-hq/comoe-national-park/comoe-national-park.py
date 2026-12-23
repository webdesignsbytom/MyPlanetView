# Comoé National Park, Côte d'Ivoire, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres
# and kept low, as a museum model of West Africa's great Sudanian savanna on the Comoé River: the broad river
# meandering across the tile in wide bends between narrow sand banks, a dark ribbon of gallery forest along both its banks; the
# golden savanna opening out either side, grouped stands of shea and other savanna trees across it; two bare granite
# inselbergs rising from the grass at the back; hippos in the river, a herd of Buffon's kob grazing on the near
# savanna, a pair of elephants walking down towards the water, two rangers watching from the grass.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P comoe-national-park.py -- comoe-national-park-1024.png 1024 comoe-national-park.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import Quaternion

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.05)
S = PL.S
rng = random.Random(1968)                           # the year the park was made
LEVEL = -0.025                                      # the river's surface, tile units above G
RIVER = [(1.7, 0.35), (0.9, -0.05), (0.3, 0.3), (-0.35, -0.12), (-0.95, 0.25), (-1.7, 0.0)]   # tile units, upstream first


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
ELE = material('coElephant', '#857f78', 0.8, vary='#79736c', vary_scale=200, bump=0.4, bump_scale=900)
IVORY = material('coIvory', '#e6dcc4', 0.5)
HIPPO = material('coHippo', '#6e6160', 0.6, vary='#7d6a66', vary_scale=200, coat=0.3)
KOB = material('coKob', '#9a7550', 0.8, vary='#8e6c49', vary_scale=200)
BELLY = material('coBelly', '#ece4d2', 0.8)
HORN = material('coHorn', '#3a3129', 0.6)

# ------------------------------------------------------------------ the ground: the savanna, the inselbergs, the river
land = Land(grass=('#a99d56', '#b3a65e'), earth='#8b877e')
mountain(land, (-0.68, 0.78), 0.3, 0.22, seed=3, snowline=5.0, ribs=3, rock=('#7a7368', '#857d71'), scree='#7a7368')
mountain(land, (0.72, 0.84), 0.24, 0.17, seed=8, snowline=5.0, ribs=3, rock=('#7a7368', '#857d71'), scree='#7a7368')
riv = meander_river(land, RIVER, width=0.18, level=LEVEL, wiggle=0.6, seed=5, bar='sand', reeds=160, riffles=1, colour='#5e7a68', reed_h=0.07)
land.mats[riv.i_bank] = material('coBank', '#8b877e', 0.95, vary='#7f7b72', vary_scale=60.0, bump=0.4, bump_scale=260.0)   # the cut banks in the granite's grey
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    """The ground's height in metres under (x, y) metres, the lowest under a footprint of radius r metres."""
    return land.ground(x * S, y * S, r * S) / S


def in_river(tx, ty):
    """The river's middle by the sample nearest (tx, ty), tile units, with its heading downstream there."""
    k = min(range(len(riv.P)), key=lambda j: math.hypot(riv.P[j][0] - tx, riv.P[j][1] - ty))
    p = riv.at(k, 0.0)
    return p[0], p[1], math.atan2(riv.F[k][5], riv.F[k][4])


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


def elephant(x0, y0, a, s, drink=0.0):
    """An African elephant, s of its size: the shoulder high and the back dipping behind it, the great fan ears, the
    tusks curving forward, the trunk down to the water when it drinks."""
    z0 = gz(x0, y0, 1.2 * s)

    def b(u, v, w, r, size=(1.0, 1.0, 1.0), yaw=0.0):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(ELE, x, y, z0 + w * s, r * s, size, a + yaw)
    b(0.05, 0.0, 2.0, 1.0, (1.35, 0.95, 1.05))
    b(-0.85, 0.0, 1.9, 0.85)
    b(0.8, 0.0, 2.2, 0.9)
    b(1.6, 0.0, 2.3 - 0.45 * drink, 0.62, (0.95, 0.85, 1.05))
    for v in (-1.0, 1.0):
        b(1.2, 0.66 * v, 2.3 - 0.3 * drink, 0.72, (0.2, 1.0, 1.3), 0.4 * v)
        for u in (0.8, -0.85):
            for k, w in enumerate((1.45, 1.05, 0.7, 0.35)):
                b(u, 0.45 * v, w, 0.35 - 0.012 * k)
        root = local(x0, y0, a, 1.95 * s, 0.24 * v * s) + (z0 + (1.75 - 0.45 * drink) * s,)
        tip = local(x0, y0, a, 2.65 * s, 0.34 * v * s) + (z0 + (1.45 - 0.3 * drink) * s,)
        limb(part(IVORY), root, tip, 0.1 * s, 0.035 * s)
    for k in range(11):
        t = k / 10.0
        b(2.05 + 0.25 * math.sin(math.pi * t) + 0.35 * drink * t, 0.0, (2.1 - 1.8 * t) * (1.0 - drink) + drink * (2.0 - 2.4 * t), 0.22 - 0.1 * t)
    b(-1.75, 0.0, 1.3, 0.07, (1.0, 1.0, 3.2))



def hippo(x0, y0, a, s):
    """A hippo lying in the river: only the broad back, the top of the head, its eyes and small ears above the water."""
    zw = LEVEL / S

    def b(u, v, w, r, size=(1.0, 1.0, 1.0)):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(HIPPO, x, y, zw + w * s, r * s, size, a)
    b(0.0, 0.0, -0.1, 0.8, (1.6, 1.05, 0.6))
    b(1.25, 0.0, 0.0, 0.48, (1.3, 0.95, 0.55))
    for v in (-1.0, 1.0):
        b(1.05, 0.2 * v, 0.32, 0.12)
        b(0.95, 0.28 * v, 0.45, 0.07, (0.7, 0.7, 1.2))


def kob(x0, y0, a, s, graze):
    """A Uganda kob, s of its size: the stocky russet body with its white belly, the neck up or down to graze, the
    buck's lyre-shaped horns, thin legs."""
    z0 = gz(x0, y0)

    def b(mat, u, w, r, size=(1.0, 1.0, 1.0), pitch=0.0):
        x, y = local(x0, y0, a, u * s, 0.0)
        ball(mat, x, y, z0 + w * s, r * s, size, a, pitch)
    b(KOB, 0.0, 0.85, 0.32, (1.6, 0.85, 0.95))
    b(BELLY, 0.0, 0.72, 0.25, (1.4, 0.8, 0.6))
    b(KOB, 0.55, 1.02 - 0.35 * graze, 0.14, (1.0, 1.0, 1.9), 0.5 + 0.8 * graze)
    b(KOB, 0.74 + 0.1 * graze, 1.35 - 0.95 * graze, 0.13, (1.6, 0.8, 0.85), 0.2 + 0.9 * graze)
    for u in (0.35, -0.35):
        for v in (-0.12, 0.12):
            hip = local(x0, y0, a, u * s, v * s) + (z0 + 0.74 * s,)
            foot = local(x0, y0, a, (u + 0.03) * s, v * s) + (z0,)
            limb(part(KOB), hip, foot, 0.065 * s, 0.035 * s)




# ------------------------------------------------------------------ the layout, tile units: kept clear before the wood and the grass
KOBS = [(-0.45 + 0.32 * math.cos(2.4 * k) * (0.4 + 0.6 * (k % 3) / 2) + rng.uniform(-0.03, 0.03), -0.66 + 0.17 * math.sin(2.4 * k) + rng.uniform(-0.03, 0.03)) for k in range(9)]
ELES = [(0.32, -0.5), (0.64, -0.62)]
RANGERS = [(0.9, -0.9), (0.98, -0.85)]
for (tx, ty), tr in [(e, 0.22) for e in ELES] + [(k, 0.08) for k in KOBS] + [(p, 0.03) for p in RANGERS]:
    land.occupy(tx, ty, tr)


# ------------------------------------------------------------------ the gallery forest along both banks, the savanna's stands of trees, the tall grass
def gallery(x, y):
    """Above 0 in the gallery forest: a broad band along the far bank; the river keeps its own bank clear."""
    d = y - line_y(RIVER, x)
    return min(1.0 - math.hypot(x, y) / (PL.reach * S), (0.45 - d) / 0.08, (d - 0.08) / 0.06)


def fringe(x, y):
    """The near bank's low, sparse fringe, set back from the water so the river shows over it."""
    d = line_y(RIVER, x) - y
    return min(1.0 - math.hypot(x, y) / (PL.reach * S), (0.34 - d) / 0.06, (d - 0.2) / 0.05)


def savanna(x, y):
    return -max(gallery(x, y), fringe(x, y)) - 0.1


wood(land, gallery, kind='broadleaf', size=0.11, density=0.3, cap=12, gaps=0.6, edge=0.1, seed=11, colours=('#4a7a37', '#55843d', '#43703a'))
wood(land, gallery, kind='broadleaf', size=0.075, density=1.6, cap=300, gaps=0.06, edge=0.1, seed=12, colours=('#2e5929', '#39642f', '#335e2c'))
wood(land, gallery, kind='broadleaf', size=0.065, density=1.4, cap=160, gaps=0.06, edge=0.1, seed=16, colours=('#355f2d', '#406a33', '#2e5929'))   # filling the thin stands
wood(land, fringe, kind='broadleaf', size=0.05, density=0.6, cap=30, gaps=0.3, edge=0.1, seed=17, colours=('#3d6a31', '#47733a', '#365f2d'))
for k, area in enumerate(((-1.05, -0.55, 0.17), (1.0, -0.5, 0.15), (-0.25, 0.7, 0.14), (1.12, 0.48, 0.13), (-1.18, 0.42, 0.13), (0.1, -1.05, 0.12),
                          (-0.75, -1.0, 0.12), (0.45, 0.78, 0.12))):
    wood(land, area, kind='broadleaf', size=0.06, density=1.0, cap=9, gaps=0.2, edge=0.1, seed=20 + k, colours=('#5d7a37', '#66833c', '#557033'))   # shea and savanna trees in stands
grass_drifts(land, savanna, size=0.07, cap=2000, seed=15, density=2.2, colours=('#c2a95d', '#b09a52', '#9c9b4f'))
grass_drifts(land, lambda x, y: min(savanna(x, y), (math.hypot(x, y) - 1.15) / 0.05), size=0.035, cap=1500, seed=19, density=25.0,
             colours=('#c2a95d', '#b09a52', '#9c9b4f'))                # short tufts out to the rim

# ------------------------------------------------------------------ the animals, the rangers
for k, (x, y) in enumerate(ELES):
    elephant(x / S, y / S, math.radians(75.0 + 20.0 * k), 1.5 - 0.2 * k)
for k, (x, y) in enumerate(KOBS):
    kob(x / S, y / S, rng.uniform(-0.4, 0.4) + math.pi * (k % 2), 1.65, min(1, k % 3))
for tx, ty in ((-0.1, 0.12), (0.05, 0.2), (0.6, 0.1), (0.72, 0.02)):
    hx, hy, ha = in_river(tx, ty)
    hippo(hx / S, hy / S, ha + rng.uniform(-0.6, 0.6), 1.0)
SPOTS = [(x / S, y / S, gz(x / S, y / S)) for x, y in RANGERS]
K.people(SPOTS, PL.people_scale(1.5), seed=1968)

for mat_, els in BODIES.items():
    mb = bpy.data.metaballs.new(f'{mat_.name}Body')
    mb.resolution = mb.render_resolution = 0.0014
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

R_TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')   # the river across the tile, the kob and the elephants on the near savanna
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('comoe-national-park')

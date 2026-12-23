# Kahuzi-Biega National Park, DR Congo, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres
# and kept low, as a museum model of a gorilla visit, the heights much foreshortened: behind, the two old volcanoes,
# Mount Kahuzi and Mount Biega, their tops bare heath and rock over flanks of montane forest; clumps of mountain
# bamboo on their lower slopes; the forest standing thick round a clearing, a stream winding out of it to the front
# of the base; in the clearing a family of Grauer's gorillas, the silverback sitting with his silver saddle, the
# females and the young round him, one knuckle-walking past, an infant riding on its mother's back; at the
# clearing's edge the trackers and a small party of visitors watching, tussock grass in drifts.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P kahuzi-biega-national-park.py -- kahuzi-biega-national-park-1024.png 1024 kahuzi-biega-national-park.blend [samples]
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
CLEARING = (0.0, -0.32, 0.5)                        # tile units: its middle and its radius
STREAM = [(0.75, 0.15), (0.55, -0.2), (0.62, -0.62), (0.4, -1.0), (0.3, -1.6)]   # tile units, upstream first

# ------------------------------------------------------------------ materials
GOR = material('kbGorilla', '#2c2a29', 0.75, vary='#353231', vary_scale=300, bump=0.4, bump_scale=900)
SILVER = material('kbSilver', '#8f8c88', 0.75, vary='#9a9792', vary_scale=300, bump=0.4, bump_scale=900)
CULM = material('kbCulm', '#7d8a45', 0.6, vary='#86924b', vary_scale=200)
BAMBOO = material('kbBamboo', '#8ea54b', 0.85, vary='#97ad52', vary_scale=40, bump=0.35, bump_scale=120)


# ------------------------------------------------------------------ the ground: the volcanoes, the forest floor, the stream
land = Land(grass=('#5d7f3a', '#66883f'), earth='#6b5a42')
mountain(land, (0.25, 0.68), 0.56, 0.85, seed=6, snowline=5.0, ribs=6, rock=('#5f6550', '#6c7058'), scree='#7a7560')
mountain(land, (-0.78, 0.5), 0.36, 0.55, seed=8, snowline=5.0, ribs=5, rock=('#626752', '#6e725b'), scree='#7a7560')
meander_river(land, STREAM, width=0.05, depth=0.02, seed=4, bar='pebble', reeds=40, riffles=2, colour='#5d7d6a')
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    """The ground's height in metres under (x, y) metres, the lowest under a footprint of radius r metres."""
    return land.ground(x * S, y * S, r * S) / S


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


def gorilla(x0, y0, a, s, walking=False, silverback=False):
    """A Grauer's gorilla, s of its size: sitting upright, its long arms down to the ground before it, or
    knuckle-walking with its back sloping down from its great shoulders; the head domed, crested on a silverback,
    whose back carries the silver saddle."""
    z0 = gz(x0, y0, 0.5 * s)

    def b(mat, u, v, w, r, size=(1.0, 1.0, 1.0)):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(mat, x, y, z0 + w * s, r * s, size, a)

    def arm(p, q, r0, r1, n=5):
        for k in range(n):
            t = k / (n - 1)
            b(GOR, p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t, r0 + (r1 - r0) * t)
    if walking:
        b(GOR, -0.45, 0.0, 0.72, 0.4)
        b(GOR, 0.0, 0.0, 0.88, 0.46, (1.4, 1.0, 0.9))
        b(GOR, 0.42, 0.0, 1.0, 0.46, (1.0, 1.25, 0.95))
        b(GOR, 0.8, 0.0, 1.05, 0.22, (1.0, 0.9, 1.15))
        for v in (-1.0, 1.0):
            arm((0.45, 0.36 * v, 0.95), (0.58, 0.38 * v, 0.08), 0.17, 0.12)
            arm((-0.45, 0.24 * v, 0.6), (-0.32, 0.26 * v, 0.06), 0.16, 0.1, 4)
        if silverback:
            b(SILVER, -0.2, 0.0, 1.0, 0.36, (1.3, 0.85, 0.45))
            b(GOR, 0.72, 0.0, 1.22, 0.12)
    else:
        b(GOR, 0.0, 0.0, 0.5, 0.45, (1.0, 1.0, 1.15))
        b(GOR, 0.04, 0.0, 0.92, 0.42)
        b(GOR, 0.06, 0.0, 1.14, 0.36, (0.9, 1.5, 0.8))
        b(GOR, 0.16, 0.0, 1.44, 0.22, (1.0, 0.9, 1.15))
        for v in (-1.0, 1.0):
            arm((0.1, 0.44 * v, 1.08), (0.45, 0.42 * v, 0.1), 0.16, 0.12)
            b(GOR, 0.35, 0.26 * v, 0.2, 0.24, (1.4, 1.0, 0.8))
        if silverback:
            b(SILVER, -0.17, 0.0, 0.85, 0.32, (0.55, 1.1, 1.0))
            b(GOR, 0.1, 0.0, 1.63, 0.12)


def bamboo(x0, y0):
    """A clump of mountain bamboo: slender culms leaning out a little, plumed with soft drooping leaves high up."""
    z0 = gz(x0, y0, 0.8)
    plumes = []
    for _ in range(rng.randint(10, 14)):
        a, d = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.0, 0.6)
        bx, by = x0 + d * math.cos(a), y0 + d * math.sin(a)
        h = rng.uniform(3.6, 4.8)
        tx, ty = bx + 0.09 * h * math.cos(a), by + 0.09 * h * math.sin(a)
        limb(part(CULM), (bx, by, z0 - 0.2), (tx, ty, z0 + h), 0.06, 0.03, 6)
        plumes.append((PL.p(0.5 * (bx + tx), 0.5 * (by + ty), z0 + 0.72 * h), rng.uniform(0.55, 0.75) * S, 1.6))
        plumes.append((PL.p(tx, ty, z0 + 0.92 * h), rng.uniform(0.45, 0.6) * S, 1.4))
    return plumes


# ------------------------------------------------------------------ the layout, tile units: kept clear before the wood and the grass
cx, cy, cr = CLEARING
FAMILY = [((0.0, -0.2), 4.4, 2.0, False, True), ((-0.26, -0.3), 5.2, 1.6, False, False), ((0.24, -0.34), 3.9, 1.6, False, False),
          ((-0.08, -0.48), 0.4, 1.6, True, False), ((0.16, -0.08), 4.4, 1.0, False, False), ((-0.24, -0.1), 5.6, 1.0, True, False)]   # drawn larger than life, as the people are
for (gx, gy), *_ in FAMILY:
    land.occupy(gx, gy, 0.12)
WATCH = [(-0.36 + 0.11 * k + rng.uniform(-0.02, 0.02), -0.78 + 0.03 * math.sin(2.0 * k)) for k in range(7)]
for wx, wy in WATCH:
    land.occupy(wx, wy, 0.04)
CLUMPS = [(-0.35, 0.3), (0.75, 0.32), (0.15, 0.18), (-0.55, 0.05), (0.98, 0.0), (-1.0, 0.0)]
PLUMES = []
for bx, by in CLUMPS:
    if land.clear(bx, by, 0.06):
        PLUMES += bamboo(bx / S, by / S)
        land.occupy(bx, by, 0.07)
blob_cloud('kbBambooLeaves', BAMBOO, PLUMES, subdivisions=2)


# ------------------------------------------------------------------ the montane forest round the clearing and up the volcanoes' flanks, the grass
def forest(x, y):
    """Above 0 in the forest: outside the clearing, behind a line that runs across its middle and rises at the
    sides, so the forest wraps round it and the meadow in front lies open."""
    return min(1.0 - math.hypot(x, y) / (PL.reach * S), (math.hypot(x - cx, (y - cy) * 0.9) - cr) / 0.25, (y + 0.55 - 0.55 * abs(x)) / 0.25)


wood(land, forest, kind='broadleaf', size=0.1, cap=240, seed=12, density=1.2, gaps=0.15, colours=('#2f5a2a', '#3a6530', '#476f34'))
wood(land, (-0.95, -0.75, 0.26), kind='broadleaf', size=0.08, cap=10, seed=13, colours=('#3a6530', '#476f34', '#2f5a2a'))
grass_drifts(land, None, size=0.05, cap=260, seed=15, density=0.9, colours=('#7a9244', '#88994a', '#6d8a3e'))

# ------------------------------------------------------------------ the gorillas, the trackers and visitors watching
for (gx, gy), a, s, walking, silverback in FAMILY:
    gorilla(gx / S, gy / S, a, s, walking, silverback)
mx, my = FAMILY[3][0]                                                   # an infant riding on its mother's back
ball(GOR, mx / S - 0.16, my / S, gz(mx / S, my / S) + 2.0, 0.35, (1.2, 0.9, 0.8), FAMILY[3][1])
ball(GOR, mx / S + 0.24 * math.cos(FAMILY[3][1]), my / S + 0.24 * math.sin(FAMILY[3][1]), gz(mx / S, my / S) + 2.25, 0.19)
SPOTS = [(wx / S, wy / S, gz(wx / S, wy / S)) for wx, wy in WATCH]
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

R_TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')   # the clearing to the camera, the volcanoes behind
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('kahuzi-biega-national-park')

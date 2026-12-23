# Mount Nimba Nature Reserve, Côte d'Ivoire and Guinea, in the high-quality look (hq.py, parts.py, scenery.py),
# laid out in metres and kept low, as a museum model of the Nimba range: its long grassy ridge rising across the
# tile to the summit of Mont Richard-Molard, dark iron-rich rock breaking out on its tops, the montane grassland
# golden-green along the crest and the upper slopes, rough with tussocks, deep ravines cut down its face and
# filled with dark forest running up them in fingers, the forest closing in again at the foot; a
# stream winding along the foot; in a clearing at the forest's edge a band of western chimpanzees, sitting and
# walking, a mother carrying her young, watched by two researchers.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P mount-nimba-nature-reserve.py -- mount-nimba-nature-reserve-1024.png 1024 mount-nimba-nature-reserve.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import Quaternion

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.02)
S = PL.S
rng = random.Random(1944)                           # the year the reserve was made
LEVEL = -0.025                                      # the stream's surface, tile units above G
STREAM = [(1.7, -0.4), (0.9, -0.62), (0.35, -0.6), (0.05, -0.95), (-0.1, -1.7)]   # tile units, upstream first
GLADE = (-0.4, -0.75, 0.26)                        # the chimpanzees' clearing: middle and radius, tile units
LINE = 0.2                                          # the forest's upper edge, tile units above G


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def crest(x):
    """The ridge's crest line, y at x, tile units."""
    return 0.48 + 0.08 * math.sin(1.6 * x + 0.5)


def gully(x, y):
    """1 down the middle of a ravine on the ridge's face, 0 between them."""
    dy = y - crest(x)
    xs = x + 0.06 * math.sin(5.0 * dy)
    return max(0.0, math.cos(9.0 * xs + 0.7)) ** 3 * smooth((-0.04 - dy) / 0.12) * smooth((dy + 0.95) / 0.2)


def ridge(x, y):
    """The ground before anything stands on it, tile units: the long ridge with its summit and a lesser top, gentle
    to the front and steeper behind, the ravines cut into its face, all falling to the turf top inside the rim."""
    h = 0.62 * (1.0 - smooth((abs(x) - 0.45) / 0.8 if x > 0.0 else (-x - 0.3) / 0.75)) + 0.1 * math.exp(-((x + 0.25) / 0.2) ** 2) + 0.05 * math.exp(-((x - 0.55) / 0.16) ** 2)
    dy = y - crest(x)
    w = 0.75 if dy < 0.0 else 0.4
    z = h * math.exp(-1.6 * (dy / w) ** 2) - 0.06 * gully(x, y) * smooth(h * 8.0)
    rough = (0.5 * math.sin(6.1 * x + 2.3 * y + 1.0) * math.sin(5.7 * y - 2.1 * x) + 0.35 * math.sin(11.0 * x - 7.0 * y + 0.4) * math.sin(9.0 * y + 4.0 * x)
             + 0.2 * math.sin(21.0 * x + 3.0 * y + 2.0) * math.sin(19.0 * y - 6.0 * x))           # knolls, spurs and hummocks over the grass
    z += 0.04 * rough * smooth(z / 0.15) + 0.005 * math.sin(3.3 * x + 1.0) * math.sin(2.9 * y)
    return z * (1.0 - smooth((math.hypot(x, y) - 1.15) / 0.2))


# ------------------------------------------------------------------ materials
CHIMP = material('nmChimp', '#2b2421', 0.75, vary='#342b27', vary_scale=300, bump=0.4, bump_scale=900)
FACE = material('nmFace', '#8a7462', 0.7)

# ------------------------------------------------------------------ the ground: the montane grassland on the ridge, its crags, the stream at its foot
land = Land(base=ridge, grass=('#8f9a4c', '#99a453'), earth='#6e5a3e')
for (ox, oy), orad, oh, oseed in (((-0.25, 0.49), 0.18, 0.08, 21), ((0.15, 0.53), 0.12, 0.05, 22), ((0.55, 0.56), 0.15, 0.06, 23)):
    mountain(land, (ox, oy), orad, oh, seed=oseed, snowline=5.0, ribs=5, rock=('#5d5750', '#67615a'), scree='#5d5750')   # the crags on the tops
riv = meander_river(land, STREAM, width=0.09, level=LEVEL, wiggle=0.6, seed=8, bar='pebble', reeds=50, riffles=1, colour='#4f7d70')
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


def ball(mat, x, y, z, r, size=(1.0, 1.0, 1.0), yaw=0.0):
    BODIES.setdefault(mat, []).append((PL.p(x, y, z), r * S, size, Quaternion((0.0, 0.0, 1.0), yaw)))


def local(x0, y0, a, u, v):
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def limb(bm, p0, p1, r0, r1, segs=8):
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


def chimp(x0, y0, a, s, walking):
    """A western chimpanzee, s of its size: sitting hunched with its long arms resting before it, its pale face
    forward, or knuckle-walking with its shoulders above its hips."""
    z0 = gz(x0, y0, 0.3 * s)

    def b(u, v, w, r, size=(1.0, 1.0, 1.0), mat=CHIMP):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(mat, x, y, z0 + w * s, r * s, size, a)

    def arm(p, q, r0, r1):
        limb(part(CHIMP), local(x0, y0, a, p[0] * s, p[1] * s) + (z0 + p[2] * s,), local(x0, y0, a, q[0] * s, q[1] * s) + (z0 + q[2] * s,), r0 * s, r1 * s)
    if walking:
        b(-0.3, 0.0, 0.55, 0.23)
        b(0.0, 0.0, 0.66, 0.26, (1.4, 1.0, 0.95))
        b(0.28, 0.0, 0.74, 0.25)
        b(0.52, 0.0, 0.8, 0.15, (1.0, 0.95, 1.05))
        b(0.63, 0.0, 0.77, 0.08, (0.6, 1.2, 1.0), FACE)
        for v in (-1.0, 1.0):
            arm((0.3, 0.2 * v, 0.7), (0.4, 0.22 * v, 0.05), 0.09, 0.065)
            arm((-0.3, 0.15 * v, 0.45), (-0.22, 0.16 * v, 0.05), 0.085, 0.065)
    else:
        b(0.0, 0.0, 0.3, 0.28, (1.0, 1.0, 1.1))
        b(0.04, 0.0, 0.6, 0.25)
        b(0.12, 0.0, 0.88, 0.15, (1.0, 0.95, 1.05))
        b(0.24, 0.0, 0.86, 0.08, (0.6, 1.2, 1.0), FACE)
        for v in (-1.0, 1.0):
            arm((0.06, 0.23 * v, 0.72), (0.34, 0.2 * v, 0.1), 0.09, 0.065)
            b(0.26, 0.15 * v, 0.12, 0.13, (1.6, 1.0, 0.8))


# ------------------------------------------------------------------ the layout, tile units: kept clear before the wood and the grass
gx, gy, gr = GLADE
BAND = [((gx - 0.12, gy + 0.07), -0.4, 2.7, False), ((gx + 0.07, gy + 0.12), 3.6, 2.5, False), ((gx + 0.12, gy - 0.06), 2.6, 1.6, False),
        ((gx - 0.07, gy - 0.1), 0.3, 2.6, True), ((gx + 0.19, gy + 0.02), 3.0, 2.4, True), ((gx - 0.19, gy - 0.02), 0.9, 1.5, False)]
for (x, y), *_ in BAND:
    land.occupy(x, y, 0.06)
WATCH = [(gx + 0.02, gy - 0.2), (gx + 0.1, gy - 0.18)]
for x, y in WATCH:
    land.occupy(x, y, 0.03)


# ------------------------------------------------------------------ the forest up the ravines and round the foot, the grassland above, its tussocks
def forest(margin):
    """A mask, above 0 in the forest: on the lower slopes and the foot, and in fingers up the ravines into the
    grassland; kept `margin` clear of the chimpanzees' glade so no crown hangs over it; out to the rim."""
    def mask(x, y):
        up = max((LINE - ridge(x, y)) / 0.04, (gully(x, y) - 0.15) / 0.2)
        return min(1.0 - math.hypot(x, y) / (PL.reach * S), up, (math.hypot(x - gx, y - gy) - gr - margin) / 0.12)
    return mask


def grassland(x, y):
    return min((ridge(x, y) - LINE) / 0.04, (0.15 - gully(x, y)) / 0.2)


wood(land, forest(0.22), kind='broadleaf', size=0.12, density=0.3, cap=16, gaps=0.6, edge=0.12, seed=11, colours=('#4a7a37', '#55843d', '#43703a'))
wood(land, forest(0.12), kind='broadleaf', size=0.08, density=1.6, cap=420, gaps=0.06, edge=0.12, seed=12, colours=('#2a5228', '#33602e', '#3d6a33'))
wood(land, forest(0.1), kind='broadleaf', size=0.07, density=1.4, cap=220, gaps=0.06, edge=0.12, seed=16, colours=('#2e5929', '#39642f', '#2a5228'))   # filling the thin stands
grass_drifts(land, grassland, size=0.05, cap=1800, seed=15, density=2.0, colours=('#b2a65a', '#a1984f', '#bfb36a'))
grass_drifts(land, (gx, gy, gr), size=0.03, cap=60, seed=17, density=0.7, colours=('#6d8a3e', '#7a9244', '#5f7f36'))

# ------------------------------------------------------------------ the chimpanzees and their watchers
for (x, y), a, s, walking in BAND:
    chimp(x / S, y / S, a, s, walking)
mx, my = BAND[3][0]                                                     # a young one riding on its mother's back
ball(CHIMP, mx / S - 0.32, my / S, gz(mx / S, my / S) + 2.5, 0.38, (1.2, 0.9, 0.8), BAND[3][1])
SPOTS = [(x / S, y / S, gz(x / S, y / S)) for x, y in WATCH]
K.people(SPOTS, PL.people_scale(1.5), seed=1944)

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

R_TURN = Matrix.Rotation(math.radians(-6.0), 4, 'Z')    # the ridge across the back, its ravines and the glade to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('mount-nimba-nature-reserve')

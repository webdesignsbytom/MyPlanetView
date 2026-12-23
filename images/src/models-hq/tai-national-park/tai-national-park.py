# Taï National Park, Côte d'Ivoire, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and
# kept low, as a museum model of the last great block of West Africa's Upper Guinean rainforest: Mont Niénokoué,
# the granite inselberg, a low broad dome rising out of the forest at the back, its bare grey top above the trees;
# the forest dense all round to the rim, giant trees standing out of its canopy; in a small grassy clearing at the
# front, a band of chimpanzees at their nut-cracking place, two researchers watching from its edge.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P tai-national-park.py -- tai-national-park-1024.png 1024 tai-national-park.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import Quaternion

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.03)
S = PL.S
rng = random.Random(1972)                           # the year the park was made
GLADE = (-0.62, -0.38, 0.16)                        # the chimpanzees' nut-cracking place: middle and radius, tile units
BERG = (0.22, 0.52, 0.7, 0.5)                       # Mont Niénokoué: middle, foot radius and height, tile units


# ------------------------------------------------------------------ materials
CHIMP = material('taChimp', '#2b2421', 0.75, vary='#342b27', vary_scale=300, bump=0.4, bump_scale=900)
FACE = material('taFace', '#8a7462', 0.7)

# ------------------------------------------------------------------ the ground: the forest floor, the inselberg
land = Land(grass=('#4d6d31', '#567638'), earth='#6b5a42')
mountain(land, BERG[:2], BERG[2], BERG[3], seed=7, snowline=5.0, ribs=2, rock=('#8b877e', '#96918a'), scree='#8b877e')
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
    """A western chimpanzee, s of its size: sitting hunched over its anvil with its long arms before it, its pale
    face forward, or knuckle-walking with its shoulders above its hips."""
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
        b(0.06, 0.0, 0.6, 0.25)
        b(0.16, 0.0, 0.84, 0.15, (1.0, 0.95, 1.05))
        b(0.28, 0.0, 0.8, 0.08, (0.6, 1.2, 1.0), FACE)
        for v in (-1.0, 1.0):
            arm((0.1, 0.23 * v, 0.72), (0.42, 0.12 * v, 0.2), 0.09, 0.065)
            b(0.26, 0.15 * v, 0.12, 0.13, (1.6, 1.0, 0.8))


# ------------------------------------------------------------------ the layout, tile units: kept clear before the wood and the grass
gx, gy, gr = GLADE
BAND = [((gx - 0.1, gy + 0.05), -0.5, 4.5, False), ((gx + 0.06, gy + 0.08), 3.7, 4.35, False), ((gx + 0.1, gy - 0.06), 2.5, 2.85, False),
        ((gx - 0.06, gy - 0.08), 0.4, 4.5, True), ((gx - 0.16, gy - 0.02), 0.9, 2.7, False)]
for (x, y), *_ in BAND:
    land.occupy(x, y, 0.09)
WATCH = [(gx + 0.1, gy - 0.13), (gx + 0.16, gy - 0.08)]
for x, y in WATCH:
    land.occupy(x, y, 0.03)


# ------------------------------------------------------------------ the rainforest: giant trees out of the canopy, the canopy to the rim, the glade's grass
def glade(x, y):
    """How far (x, y) is out of the glade: round behind its middle, drawn out towards the camera so the trees in
    front of it hide none of the chimpanzees."""
    dy = y - gy
    return math.hypot(x - gx, dy * (0.55 if dy < 0.0 else 1.0)) - gr


def forest(margin, berg):
    """A mask, above 0 in the forest: the whole tile out to the rim but the glade, kept `margin` clear of it so no
    crown hangs over it, and `berg` clear of the inselberg's middle; the inselberg's bare top keeps the trees off
    itself."""
    return lambda x, y: min(1.0 - math.hypot(x, y) / (PL.reach * S), (glade(x, y) - margin) / 0.12,
                            (math.hypot(x - BERG[0], y - BERG[1]) - berg) / 0.1)


wood(land, forest(0.22, 0.6), kind='broadleaf', size=0.12, density=0.3, cap=16, gaps=0.6, edge=0.12, seed=11, colours=('#4a7a37', '#55843d', '#43703a'))
wood(land, forest(0.12, 0.3), kind='broadleaf', size=0.09, density=1.6, cap=420, gaps=0.06, edge=0.05, seed=12, colours=('#2a5228', '#33602e', '#3d6a33'))
wood(land, forest(0.1, 0.3), kind='broadleaf', size=0.08, density=1.4, cap=240, gaps=0.06, edge=0.05, seed=16, colours=('#2e5929', '#39642f', '#2a5228'))   # filling the thin stands
rim = forest(0.1, 0.0)
wood(land, lambda x, y: min(rim(x, y), (math.hypot(x, y) - 1.0) / 0.05), kind='broadleaf', size=0.05, density=1.6, cap=260, gaps=0.04, edge=0.03,
     seed=18, colours=('#33602e', '#3d6a33', '#2e5929'))                 # lower crowns out to the rim, so no lawn shows in front of the trunks
grass_drifts(land, lambda x, y: (0.12 - glade(x, y)) / 0.05, size=0.045, cap=400, seed=15, density=2.0,
             colours=('#6d8a3e', '#7a9244', '#5f7f36'))

# ------------------------------------------------------------------ the chimpanzees, the people
for (x, y), a, s, walking in BAND:
    chimp(x / S, y / S, a, s, walking)
(mx, my), ma, ms, _ = BAND[3]                                           # a young one riding on its mother's back
ball(CHIMP, mx / S - 0.12 * ms, my / S, gz(mx / S, my / S) + 0.97 * ms, 0.145 * ms, (1.2, 0.9, 0.8), ma)
SPOTS = [(x / S, y / S, gz(x / S, y / S)) for x, y in WATCH]
K.people(SPOTS, PL.people_scale(1.5), seed=1972)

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

R_TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')   # the inselberg behind, the glade to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('tai-national-park')

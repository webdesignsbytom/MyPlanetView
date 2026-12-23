# Taï National Park, Côte d'Ivoire, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and
# kept low, as a museum model of the last great block of West Africa's Upper Guinean rainforest: Mont Niénokoué,
# the granite inselberg, rising out of the forest at the back, its bare grey dome above the trees; the forest dense
# all round to the rim, giant trees standing out of its canopy; a dark forest river winding across the front
# between sand bars, a pair of pygmy hippos at its edge, one on the bank and one in the water; in a small clearing
# a band of chimpanzees at their nut-cracking place, two researchers watching from its edge.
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
LEVEL = -0.025                                      # the river's surface, tile units above G
RIVER = [(1.7, -0.32), (0.9, -0.62), (0.3, -0.52), (-0.1, -0.88), (-0.3, -1.7)]   # tile units, upstream first
GLADE = (-0.62, -0.38, 0.25)                        # the chimpanzees' nut-cracking place: middle and radius, tile units
BERG = (0.25, 0.6, 0.55, 0.85)                      # Mont Niénokoué: middle, foot radius and height, tile units


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------ materials
CHIMP = material('taChimp', '#2b2421', 0.75, vary='#342b27', vary_scale=300, bump=0.4, bump_scale=900)
FACE = material('taFace', '#8a7462', 0.7)
HIPPO = material('taPygmyHippo', '#4b4548', 0.45, vary='#554e51', vary_scale=200, coat=0.3)

# ------------------------------------------------------------------ the ground: the forest floor, the inselberg, the river
land = Land(grass=('#4d6d31', '#567638'), earth='#6b5a42')
mountain(land, BERG[:2], BERG[2], BERG[3], seed=7, snowline=5.0, ribs=3, rock=('#8b877e', '#96918a'), scree='#8b877e')
riv = meander_river(land, RIVER, width=0.14, level=LEVEL, wiggle=0.35, seed=5, bar='sand', reeds=60, riffles=0, colour='#5a4a32')
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    """The ground's height in metres under (x, y) metres, the lowest under a footprint of radius r metres."""
    return land.ground(x * S, y * S, r * S) / S


def edge(tx, side, r, extra):
    """The tile point at the river's water edge (side 0) or on its bank (side 1, `extra` back from the water) on
    the near side, across from the sample nearest x = tx, and the river's heading there."""
    k = min(range(len(riv.P)), key=lambda j: abs(riv.P[j][0] - tx))
    sgn = -1.0 if riv.at(k, 0.1)[1] > riv.P[k][1] else 1.0
    for i in range(80):
        x, y = riv.at(k, sgn * 0.01 * i)
        if land.ground(x, y, r) > LEVEL + 0.004:
            x, y = riv.at(k, sgn * (0.01 * i + side * extra - (1 - side) * 0.02))
            return x, y, math.atan2(riv.F[k][5], riv.F[k][4])
    x, y = riv.at(k, sgn * 0.8)
    return x, y, 0.0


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


def pygmy_hippo(x0, y0, a, s, z0):
    """A pygmy hippo, s of its size: the glossy slate barrel of a body on short thick legs, the head small and
    rounded, carried low; standing on the bank, or with its legs in the water."""
    def b(u, v, w, r, size=(1.0, 1.0, 1.0)):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(HIPPO, x, y, z0 + w * s, r * s, size, a)
    b(0.0, 0.0, 0.62, 0.42, (1.5, 1.0, 0.95))
    b(-0.45, 0.0, 0.6, 0.36)
    b(0.62, 0.0, 0.62, 0.26, (1.1, 0.95, 1.0))
    b(0.9, 0.0, 0.5, 0.17, (1.3, 1.0, 0.85))
    for v in (-1.0, 1.0):
        b(0.72, 0.13 * v, 0.84, 0.05)
        for u in (0.4, -0.45):
            limb(part(HIPPO), local(x0, y0, a, u * s, 0.22 * v * s) + (z0 + 0.5 * s,), local(x0, y0, a, u * s, 0.22 * v * s) + (z0,), 0.11 * s, 0.1 * s)


# ------------------------------------------------------------------ the layout, tile units: kept clear before the wood and the grass
gx, gy, gr = GLADE
BAND = [((gx - 0.12, gy + 0.06), -0.5, 3.0, False), ((gx + 0.08, gy + 0.1), 3.7, 2.9, False), ((gx + 0.13, gy - 0.07), 2.5, 1.9, False),
        ((gx - 0.08, gy - 0.1), 0.4, 3.0, True), ((gx - 0.2, gy - 0.02), 0.9, 1.8, False)]
for (x, y), *_ in BAND:
    land.occupy(x, y, 0.07)
WATCH = [(gx + 0.12, gy - 0.18), (gx + 0.2, gy - 0.14)]
for x, y in WATCH:
    land.occupy(x, y, 0.03)
HIPPOS = [edge(0.3, 1, 0.06, 0.05), edge(0.12, 0, 0.06, 0.0)]
for x, y, _ in HIPPOS:
    land.occupy(x, y, 0.09)


# ------------------------------------------------------------------ the rainforest: giant trees out of the canopy, the canopy to the rim and the banks, the glade's grass
def forest(margin, berg):
    """A mask, above 0 in the forest: the whole tile out to the rim but the glade, kept `margin` clear of it so no
    crown hangs over it, and `berg` clear of the inselberg's middle; the river, its bars and the inselberg's bare
    dome keep the trees off themselves."""
    return lambda x, y: min(1.0 - math.hypot(x, y) / (PL.reach * S), (math.hypot(x - gx, y - gy) - gr - margin) / 0.12,
                            (math.hypot(x - BERG[0], y - BERG[1]) - berg) / 0.1)


wood(land, forest(0.22, 0.5), kind='broadleaf', size=0.12, density=0.3, cap=16, gaps=0.6, edge=0.12, seed=11, colours=('#4a7a37', '#55843d', '#43703a'))
wood(land, forest(0.12, 0.0), kind='broadleaf', size=0.09, density=1.6, cap=400, gaps=0.06, edge=0.12, seed=12, colours=('#2a5228', '#33602e', '#3d6a33'))
wood(land, forest(0.1, 0.0), kind='broadleaf', size=0.08, density=1.4, cap=220, gaps=0.06, edge=0.12, seed=16, colours=('#2e5929', '#39642f', '#2a5228'))   # filling the thin stands
grass_drifts(land, (gx, gy, gr), size=0.03, cap=70, seed=15, density=0.7, colours=('#6d8a3e', '#7a9244', '#5f7f36'))

# ------------------------------------------------------------------ the chimpanzees, the pygmy hippos, the people
for (x, y), a, s, walking in BAND:
    chimp(x / S, y / S, a, s, walking)
mx, my = BAND[3][0]                                                     # a young one riding on its mother's back
ball(CHIMP, mx / S - 0.36, my / S, gz(mx / S, my / S) + 2.9, 0.43, (1.2, 0.9, 0.8), BAND[3][1])
(hx, hy, ha), (wx, wy, wa) = HIPPOS
pygmy_hippo(hx / S, hy / S, ha + 2.6, 1.8, gz(hx / S, hy / S, 0.6))
pygmy_hippo(wx / S, wy / S, wa, 1.8, LEVEL / S - 0.4)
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

R_TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')   # the inselberg behind, the glade and the river to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('tai-national-park')

# Garamba National Park, DR Congo, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and
# kept low, as a museum model of the park's savanna: the Garamba river winding across the tall golden grassland,
# papyrus in drifts along its banks and a strip of gallery forest along its far side, a granite inselberg rising
# behind on the left, flat-topped acacias scattered over the plain. Hippos lie in the river with only their backs
# and heads showing; a family of African elephants drinks at the near bank, the calf between the cows; three
# Kordofan giraffes browse round an acacia on the right; a herd of Uganda kob grazes on the left; a rangers' Land
# Cruiser waits on the dirt track across the front, its rangers beside it.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P garamba-national-park.py -- garamba-national-park-1024.png 1024 garamba-national-park.blend [samples]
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
rng = random.Random(1938)                           # the year the park was founded
LEVEL = -0.025                                      # the river's surface, tile units above G
RIM = PLINTH_R - 0.05                               # the track shows inside this; the grass outside it
RIVER = [(1.7, 0.3), (0.7, 0.12), (-0.1, -0.08), (-0.9, 0.02), (-1.7, -0.22)]       # tile units, upstream first
TRACK_LINE = [(-1.5, -0.66), (-0.9, -0.86), (-0.2, -0.95), (0.5, -0.9), (1.05, -0.72), (1.45, -0.5)]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def to_line(pts, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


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
ELE = material('gaElephant', '#857f78', 0.8, vary='#79736c', vary_scale=200, bump=0.4, bump_scale=900)
IVORY = material('gaIvory', '#e6dcc4', 0.5)
GIR = material('gaGiraffe', '#c4914f', 0.8, vary='#9c6a38', vary_scale=700, bump=0.2, bump_scale=900)
GIRLEG = material('gaGiraffeLeg', '#d9b98a', 0.8)
HIPPO = material('gaHippo', '#6e6160', 0.6, vary='#7d6a66', vary_scale=200, coat=0.3)
KOB = material('gaKob', '#b5733a', 0.8, vary='#a86934', vary_scale=200)
BELLY = material('gaBelly', '#ece4d2', 0.8)
HORN = material('gaHorn', '#3a3129', 0.6)
BARK = material('gaBark', '#5c4a3a', 0.9, vary='#524233', vary_scale=200, bump=0.6, bump_scale=900)
ACACIA = material('gaAcacia', '#5d7a37', 0.85, vary='#66833c', vary_scale=40, bump=0.35, bump_scale=120)
CRUISER = material('gaCruiser', '#d8d2c0', 0.45, vary='#cfc9b6', vary_scale=300, coat=0.3)
GLASS = material('gaGlass', '#2d3d4c', 0.1)
TYRE = material('gaTyre', '#1f1f21', 0.85)
RACK = material('gaRack', '#3a3a3a', 0.5, metallic=0.5)


class Track:
    """The rangers' dirt track across the near grassland: worn a hair into the ground, bare red earth, kept clear of
    trees and grass, and the grass again at the rim."""
    order = 0

    def __init__(self, land_, pts, half):
        self.pts, self.half = pts, half
        self.i = land_.mat(material('gaTrack', '#a7774f', 0.95, vary='#98694a', vary_scale=40.0, bump=0.3, bump_scale=300.0))

    def shape(self, x, y, z):
        return z - 0.003 * smooth((self.half - to_line(self.pts, x, y)) / (0.5 * self.half))

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM or to_line(self.pts, x, y) > self.half + 0.006 * math.sin(40.0 * x + 3.0 * y):
            return None
        return self.i

    def clear(self, x, y, r):
        return to_line(self.pts, x, y) > self.half + r

    def dress(self):
        """Nothing to lay: the track is its paint and its hollow."""


# ------------------------------------------------------------------ the ground: the savanna, the inselberg, the track, the river
land = Land(grass=('#97994b', '#a2a253'), earth='#8a6e4c')
mountain(land, (-0.66, 0.6), 0.4, 0.3, seed=3, snowline=5.0, ribs=5, rock=('#8f877b', '#9e9688'), scree='#a69d8d')
land.add(Track(land, TRACK_LINE, 0.04))
riv = meander_river(land, RIVER, width=0.13, level=LEVEL, wiggle=0.6, seed=5, bar='sand', reeds=240, riffles=1, colour='#6a7d58', reed_h=0.075)
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    """The ground's height in metres under (x, y) metres, the lowest under a footprint of radius r metres."""
    return land.ground(x * S, y * S, r * S) / S


def dry(tx, ty, r):
    """A tile point moved towards the front until a footprint of radius r (tile units) stands on dry ground."""
    for k in range(30):
        if land.ground(tx, ty - 0.02 * k, r) > LEVEL + 0.012:
            return tx, ty - 0.02 * k
    return tx, ty - 0.6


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


def giraffe(x0, y0, a, s, browse=0.0):
    """A Kordofan giraffe, s of its size: the short sloping body high on long pale legs, the long neck up to an
    acacia's crown (or down a little to browse lower), the small head with its ossicones."""
    z0 = gz(x0, y0, 0.5 * s)

    def b(u, w, r, size=(1.0, 1.0, 1.0), pitch=0.0):
        x, y = local(x0, y0, a, u * s, 0.0)
        ball(GIR, x, y, z0 + w * s, r * s, size, a, pitch)
    b(0.0, 2.55, 0.5, (1.6, 0.85, 0.9), -0.15)
    b(0.55, 2.75, 0.45)
    b(-0.5, 2.4, 0.4)
    top_u, top_w = 1.25 + 0.4 * browse, 4.9 - 0.7 * browse
    for k in range(10):
        t = k / 9.0
        b(0.65 + (top_u - 0.65) * t, 2.9 + (top_w - 2.9) * t, 0.3 - 0.14 * t)
    b(top_u + 0.3, top_w + 0.05, 0.19, (1.7, 0.8, 0.8), 0.35)
    for v in (-0.07, 0.07):
        limb(part(HORN), local(x0, y0, a, top_u * s, v * s) + (z0 + (top_w + 0.15) * s,), local(x0, y0, a, (top_u - 0.05) * s, v * s) + (z0 + (top_w + 0.45) * s,), 0.04 * s, 0.03 * s)
    for u in (0.5, -0.45):
        for v in (-0.2, 0.2):
            hip = local(x0, y0, a, u * s, v * s) + (z0 + 2.4 * s,)
            foot = local(x0, y0, a, (u + 0.05) * s, v * s) + (z0,)
            limb(part(GIRLEG), hip, foot, 0.11 * s, 0.06 * s)
    limb(part(GIRLEG), local(x0, y0, a, -0.85 * s, 0.0) + (z0 + 2.4 * s,), local(x0, y0, a, -1.0 * s, 0.0) + (z0 + 1.5 * s,), 0.04 * s, 0.03 * s)


def hippo(x0, y0, a, s):
    """A hippo lying in the river: only the broad back, the top of the head, its eyes and small ears above the water."""
    zw = LEVEL / S

    def b(u, v, w, r, size=(1.0, 1.0, 1.0)):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(HIPPO, x, y, zw + w * s, r * s, size, a)
    b(0.0, 0.0, -0.25, 0.8, (1.6, 1.05, 0.6))
    b(1.25, 0.0, -0.15, 0.48, (1.3, 0.95, 0.55))
    for v in (-1.0, 1.0):
        b(1.05, 0.2 * v, 0.2, 0.12)
        b(0.95, 0.28 * v, 0.32, 0.07, (0.7, 0.7, 1.2))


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


def acacia(x0, y0, h, r):
    """A flat-topped acacia: a short trunk forking into spreading limbs under a broad, flat crown of a few lobes."""
    z0 = gz(x0, y0)
    fork = (x0, y0, z0 + 0.45 * h)
    limb(part(BARK), (x0, y0, z0 - 0.2), fork, 0.06 * h, 0.045 * h)
    lobes = []
    for k in range(5):
        a = 2.4 * k + rng.uniform(0.0, 0.5)
        d = r * (0.25 + 0.4 * (k > 0))
        lx, ly = x0 + d * math.cos(a), y0 + d * math.sin(a)
        limb(part(BARK), fork, (lx, ly, z0 + h - 0.25 * r), 0.035 * h, 0.02 * h)
        lobes.append((PL.p(lx, ly, z0 + h + rng.uniform(-0.1, 0.1) * r), r * rng.uniform(0.55, 0.7) * S, 0.38))
    blob_cloud(f'gaAcacia{int(x0 * 10)}_{int(y0 * 10)}', ACACIA, lobes, subdivisions=2)


# ------------------------------------------------------------------ the layout, tile units: kept clear before the wood and the grass
ELES = [dry(0.02, -0.12, 0.12), dry(0.3, -0.16, 0.12), dry(0.16, -0.22, 0.08)]
TREE = (0.95, -0.42)
GIRAFFES = [(0.86, -0.48, 0.59, 0.0), (1.06, -0.33, 3.83, 0.4), (0.98, -0.56, 1.78, 0.0)]   # round the acacia, facing into its crown
KOBS = [(-0.62 + 0.22 * math.cos(2.4 * k) + rng.uniform(-0.04, 0.04), -0.5 + 0.12 * math.sin(2.4 * k) + rng.uniform(-0.03, 0.03)) for k in range(7)]
CRUISER_AT = (-0.05, -0.93)
ACACIAS = [(-1.1, -0.35, 5.0, 2.6), (0.45, -0.62, 4.6, 2.3), (1.25, 0.65, 5.2, 2.6), (-0.25, 0.75, 4.8, 2.4)]
for (tx, ty), tr in [(e, 0.16) for e in ELES] + [(TREE, 0.18), (CRUISER_AT, 0.16)] + [((g[0], g[1]), 0.1) for g in GIRAFFES] + [(k, 0.06) for k in KOBS]:
    land.occupy(tx, ty, tr)
for tx, ty, h, r in ACACIAS:
    land.occupy(tx, ty, r * S)

# ------------------------------------------------------------------ the gallery forest along the far bank, a few clumps on the plain, the tall grass


def far_bank(x, y):
    return min(1.0 - math.hypot(x, y) / (PL.reach * S), (y - line_y(RIVER, x) - 0.2) / 0.3)


wood(land, far_bank, kind='broadleaf', size=0.08, cap=90, seed=12, density=0.9, gaps=0.35)
wood(land, (1.15, -0.05, 0.2), kind='broadleaf', size=0.07, cap=8, seed=13)
wood(land, (-1.2, 0.3, 0.18), kind='broadleaf', size=0.07, cap=7, seed=14)
grass_drifts(land, None, size=0.05, cap=700, seed=15, density=1.8, colours=('#c2a95d', '#b09a52', '#9c9b4f'))

# ------------------------------------------------------------------ the animals, the acacias
for x, y in ELES[:2]:
    elephant(x / S, y / S, math.radians(80.0), 1.1, drink=1.0)
elephant(ELES[2][0] / S, ELES[2][1] / S, math.radians(95.0), 0.6)
for tx, ty, h, r in ACACIAS + [(TREE[0], TREE[1], 5.4, 2.8)]:
    acacia(tx / S, ty / S, h, r)
for x, y, a, br in GIRAFFES:
    giraffe(x / S, y / S, a, 1.0, br)
for k, (x, y) in enumerate(KOBS):
    kob(x / S, y / S, rng.uniform(-0.4, 0.4) + math.pi * (k % 2), 1.0, min(1, k % 3))
for tx, ty in ((-0.55, 0.0), (-0.7, 0.05), (-0.4, -0.05)):
    hx, hy, ha = in_river(tx, ty)
    hippo(hx / S, hy / S, ha + rng.uniform(-0.6, 0.6), 1.0)


# ------------------------------------------------------------------ the rangers' Land Cruiser on the track, the rangers by it
def cruiser(X, Y, a):
    """A white Land Cruiser pickup: the cab, the open back with its rails, the roof rack, four wheels."""
    z = gz(X, Y, 2.0)
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v):
        return X + u * ca - v * sa, Y + u * sa + v * ca
    K.turned_box('cruiser', X, Y, 4.6, 1.85, z + 0.55, z + 1.3, a)
    K.turned_box('cruiser', *at(0.75, 0.0), 1.9, 1.75, z + 1.3, z + 2.05, a)
    K.turned_box('glass', *at(0.75, 0.0), 1.95, 1.8, z + 1.45, z + 1.9, a)
    K.turned_box('rack', *at(0.75, 0.0), 1.8, 1.65, z + 2.05, z + 2.15, a)
    for v in (-0.88, 0.88):
        K.turned_box('rack', *at(-1.2, v), 2.0, 0.06, z + 1.3, z + 1.75, a)
    bm = bmesh.new()
    for u in (-1.45, 1.45):
        for v in (-0.92, 0.92):
            m = Matrix.Translation(PL.p(*at(u, v), z + 0.42)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.42 * S, radius2=0.42 * S, depth=0.3 * S, matrix=m)
    finish('gaWheels', bm, TYRE)
    return z


CX, CY = CRUISER_AT[0] / S, CRUISER_AT[1] / S
CA = math.atan2(TRACK_LINE[3][1] - TRACK_LINE[2][1], TRACK_LINE[3][0] - TRACK_LINE[2][0])
zc = cruiser(CX, CY, CA)
SPOTS = [local(CX, CY, CA, -1.2, 0.35) + (zc + 0.75,), local(CX, CY, CA, 1.0, 1.5) + (zc,), local(CX, CY, CA, -0.2, 1.6) + (zc,),
         local(CX, CY, CA, -2.9, -0.4) + (zc,)]
K.people(SPOTS, PL.people_scale(1.5), seed=1938)

K.build({'cruiser': CRUISER, 'glass': GLASS, 'rack': RACK})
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

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the near bank and its elephants to the camera, the inselberg behind on the left
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('garamba-national-park')

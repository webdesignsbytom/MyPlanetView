# Okapi Wildlife Reserve, DR Congo, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and
# kept low, as a museum model of the reserve's heart at Epulu in the Ituri forest: across the back the Epulu River
# running brown-green over granite boulders and rapids, the forest standing dense beyond it; on the near bank the
# station's okapi enclosure, a ring fence of poles and rails with three okapis inside, their dark chocolate coats
# and the white stripes on their haunches and legs, the keepers at the gate and visitors watching; the station's
# two round huts with mud walls and tiered thatch beside the red earth road in; to the left a Mbuti forest camp of
# dome huts thatched with big leaves round a cooking fire, the hunters back with their nets; the Ituri forest
# closing round both clearings.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P okapi-wildlife-reserve.py -- okapi-wildlife-reserve-1024.png 1024 okapi-wildlife-reserve.blend [samples]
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
rng = random.Random(1992)                           # the year the reserve was founded
LEVEL = -0.025                                      # the river's surface, tile units above G
RIM = PLINTH_R - 0.05                               # the road shows inside this; the grass outside it
RIVER = [(1.7, 0.5), (0.9, 0.4), (0.1, 0.5), (-0.7, 0.36), (-1.7, 0.48)]          # tile units, upstream first
ROAD = [(1.45, -0.36), (1.1, -0.46), (0.78, -0.5)]                                # the red earth road to the station
PEN = (0.3, -0.3, 0.36)                             # the okapi enclosure: middle and radius, tile units
CAMP = (-0.66, -0.28, 0.34)                         # the Mbuti camp's clearing: middle and radius, tile units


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
OKAPI = material('okOkapi', '#3a2a22', 0.7, vary='#43302a', vary_scale=300, bump=0.3, bump_scale=900)
STRIPE = material('okStripe', '#ebe5d8', 0.75)
FACE = material('okFace', '#d6ccb8', 0.75)
POLE = material('okPole', '#7d6247', 0.9, vary='#6f573f', vary_scale=80, bump=0.4, bump_scale=600)
MUD = cavity(material('okMudWall', '#b4875a', 0.95, vary='#a87b50', vary_scale=60, bump=0.4, bump_scale=300), 0.02, 0.6)
THATCH = material('okThatch', '#a2844f', 0.95, vary='#8f7243', vary_scale=90, bump=0.9, bump_scale=700)
DOOR = material('okDoor', '#3b2d22', 0.85)
LEAFHUT = material('okLeafHut', '#5d6e38', 0.85, vary='#4d5e2f', vary_scale=120, bump=1.0, bump_scale=300)
GRANITE = scenery_rock('okGranite', '#8d8a82', '#7c7972', scale=0.06)
LOG = material('okLog', '#4f3c2c', 0.9)
ASH = material('okAsh', '#8a857c', 0.95)


class Road:
    """The station's red earth road in from the rim: worn a hair into the ground, kept clear of trees and grass,
    the grass again at the rim, and a bare earth yard at the enclosure's gate."""
    order = 0

    def __init__(self, land_):
        self.i = land_.mat(material('okRoad', '#a1694a', 0.95, vary='#946046', vary_scale=40.0, bump=0.3, bump_scale=300.0))

    def d(self, x, y):
        return min(to_line(ROAD, x, y) - 0.05, math.hypot(x - 0.7, y + 0.5) - 0.1)

    def shape(self, x, y, z):
        return z - 0.003 * smooth(-self.d(x, y) / 0.025)

    def pick(self, z, nzv, x, y):
        wob = 0.006 * math.sin(37.0 * x + 5.0 * y) + 0.004 * math.sin(23.0 * y - 11.0 * x)
        if math.hypot(x, y) > RIM or self.d(x, y) > wob:
            return None
        return self.i

    def clear(self, x, y, r):
        return self.d(x, y) > r

    def dress(self):
        """Nothing to lay: the road is its paint and its hollow."""


# ------------------------------------------------------------------ the ground: the forest floor, the road, the Epulu over its boulders
land = Land(grass=('#4d6d31', '#567638'), earth='#6b5a42')
land.add(Road(land))
riv = meander_river(land, RIVER, width=0.22, level=LEVEL, wiggle=0.45, seed=4, bar='sand', reeds=60, riffles=3, colour='#566b56')
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    """The ground's height in metres under (x, y) metres, the lowest under a footprint of radius r metres."""
    return land.ground(x * S, y * S, r * S) / S


# ------------------------------------------------------------------ the sculpted shapes: metaball bodies, tapered limbs, lofted huts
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


def okapi(x0, y0, a, s, graze):
    """An okapi, s of its size: the deep sloping body in dark chocolate, the long neck up or down to browse, the
    pale face and the big ears, the haunches and the upper legs barred white, the lower legs white with dark
    rings at the fetlocks."""
    z0 = gz(x0, y0, 0.5 * s)

    def b(mat, u, w, r, size=(1.0, 1.0, 1.0), pitch=0.0, v=0.0):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(mat, x, y, z0 + w * s, r * s, size, a, pitch)
    b(OKAPI, 0.1, 1.3, 0.42, (1.75, 0.82, 0.95), 0.12)
    b(OKAPI, -0.55, 1.2, 0.38)
    for k in range(3):                                                  # the barred haunch: white stripes over the rump
        b(STRIPE, -0.78, 1.32 - 0.17 * k, 0.24 - 0.02 * k, (0.35, 1.0, 0.45))
    head_u, head_w = 1.05 + 0.15 * graze, 2.05 - 1.25 * graze
    for k in range(7):
        t = k / 6.0
        b(OKAPI, 0.62 + (head_u - 0.25 - 0.62) * t, 1.55 + (head_w - 1.55) * t, 0.22 - 0.07 * t)
    b(FACE, head_u, head_w - 0.05, 0.17, (1.7, 0.85, 0.9), 0.6 + 0.6 * graze)
    for v in (-1.0, 1.0):
        b(OKAPI, head_u - 0.22, head_w + 0.12, 0.11, (0.5, 1.0, 1.6), 0.0, 0.17 * v)
    for u in (0.48, -0.6):
        for v in (-0.17, 0.17):
            top = 1.15
            for k, mat in enumerate((OKAPI, STRIPE, OKAPI, STRIPE, STRIPE, OKAPI, STRIPE)):
                w0, w1 = top * (1.0 - k / 7.0), top * (1.0 - (k + 1) / 7.0)
                r0, r1 = 0.12 - 0.06 * k / 7.0, 0.12 - 0.06 * (k + 1) / 7.0
                if u < 0 or k > 2:
                    limb(part(mat), local(x0, y0, a, u * s, v * s) + (z0 + w0 * s,), local(x0, y0, a, u * s, v * s) + (z0 + w1 * s,), r0 * s, r1 * s)
                else:
                    limb(part(OKAPI), local(x0, y0, a, u * s, v * s) + (z0 + w0 * s,), local(x0, y0, a, u * s, v * s) + (z0 + w1 * s,), r0 * s, r1 * s)
    limb(part(OKAPI), local(x0, y0, a, -0.95 * s, 0.0) + (z0 + 1.35 * s,), local(x0, y0, a, -1.05 * s, 0.0) + (z0 + 0.75 * s,), 0.05 * s, 0.03 * s)


def ring_pts(cx, cy, z, r, n, jit, seed):
    """n points round a circle of radius r metres at height z metres, their radius jittered by jit of itself."""
    rr = random.Random(seed)
    return [PL.p(cx + r * (1.0 + jit * rr.uniform(-1.0, 1.0)) * math.cos(2 * math.pi * k / n), cy + r * (1.0 + jit * rr.uniform(-1.0, 1.0)) * math.sin(2 * math.pi * k / n), z) for k in range(n)]


def slab(mat, x, y, z, w, d, h, a):
    """A box w by d by h metres standing on z metres, turned to a."""
    m = Matrix.Translation(PL.p(x, y, z + 0.5 * h)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((w * S, d * S, h * S, 1.0))
    bmesh.ops.create_cube(part(mat), size=1.0, matrix=m)


def rondavel(x0, y0, r, facing, seed):
    """A round hut: mud walls under a thatch roof laid in three tiers, each lipped over the one below, the eaves
    jutting out, a knot of thatch on top, the dark doorway towards `facing`."""
    z0 = gz(x0, y0, r)
    loft(f'okWall{seed}', MUD, [ring_pts(x0, y0, z0 - 0.3, r, 28, 0.0, seed), ring_pts(x0, y0, z0 + 2.3, r, 28, 0.0, seed)], cap=False, smooth=True)
    rings = []
    for k, (rad, h) in enumerate(((r + 0.75, 2.05), (r + 0.75, 2.3), (0.8 * r + 0.45, 3.1), (0.8 * r + 0.45, 3.3), (0.5 * r + 0.25, 4.1), (0.5 * r + 0.25, 4.3), (0.12, 5.0))):
        rings.append(ring_pts(x0, y0, z0 + h, rad, 28, 0.035, seed * 10 + k))
    loft(f'okRoof{seed}', THATCH, rings, cap=True, smooth=True)
    ball(THATCH, x0, y0, z0 + 5.05, 0.32, (1.0, 1.0, 1.3))
    dx, dy = math.cos(facing), math.sin(facing)
    slab(DOOR, x0 + dx * r, y0 + dy * r, z0, 0.3, 1.0, 1.75, facing)


def mongulu(x0, y0, r, facing, seed):
    """A Mbuti dome hut: a frame of saplings shingled with big mongongo leaves, lumpy and low, a dark doorway."""
    z0 = gz(x0, y0, r)
    rings = []
    for k in range(8):
        ph = 0.5 * math.pi * k / 7
        rings.append(ring_pts(x0, y0, z0 - 0.2 + 1.7 * math.sin(ph), max(0.08, r * math.cos(ph)), 22, 0.07, seed * 10 + k))
    loft(f'okHut{seed}', LEAFHUT, rings, cap=True, smooth=True)
    dx, dy = math.cos(facing), math.sin(facing)
    slab(DOOR, x0 + dx * (r - 0.05), y0 + dy * (r - 0.05), z0, 0.35, 0.8, 0.95, facing)


def boulder(x, y, z, r, seed):
    """A rounded granite boulder, half sunk."""
    rr = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    sx, sy, sz = rr.uniform(0.9, 1.3), rr.uniform(0.8, 1.1), rr.uniform(0.55, 0.75)
    yaw = rr.uniform(0.0, math.pi)
    for v in bm.verts:
        f = 1.0 + 0.08 * rr.uniform(-1.0, 1.0)
        u, w, h = v.co.x * sx * f, v.co.y * sy * f, v.co.z * sz * f
        v.co = PL.p(x + r * (u * math.cos(yaw) - w * math.sin(yaw)), y + r * (u * math.sin(yaw) + w * math.cos(yaw)), z + r * h)
    finish(f'okBoulder{seed}', bm, GRANITE, smooth_all=True)


# ------------------------------------------------------------------ the layout, tile units: kept clear before the wood and the grass
px, py, pr = PEN
qx, qy, qr = CAMP
land.occupy(px, py, pr + 0.04)
OKAPIS = [((px - 0.12, py + 0.1), 0.3, 0.0), ((px + 0.12, py - 0.02), 2.6, 1.0), ((px - 0.04, py - 0.16), -0.4, 0.4)]
HUTS = [((0.92, -0.2), 0.08), ((1.02, -0.62), 0.075)]
for (x, y), r in HUTS:
    land.occupy(x, y, r + 0.06)
DOMES = [(qx - 0.16, qy + 0.1), (qx + 0.04, qy + 0.18), (qx + 0.2, qy + 0.04), (qx - 0.2, qy - 0.12)]
for x, y in DOMES:
    land.occupy(x, y, 0.09)
FIRE = (qx + 0.02, qy - 0.06)
land.occupy(FIRE[0], FIRE[1], 0.05)
GATE = (px + pr * math.cos(-0.9), py + pr * math.sin(-0.9))
WATCH = [(px - 0.08, py - pr - 0.08), (px + 0.04, py - pr - 0.1), (px + 0.14, py - pr - 0.07), (GATE[0] + 0.06, GATE[1] - 0.02), (GATE[0] + 0.1, GATE[1] + 0.03)]
CAMPERS = [(FIRE[0] + 0.06 * math.cos(t), FIRE[1] + 0.06 * math.sin(t)) for t in (0.3, 2.0, 3.6, 5.0)] + [(qx + 0.26, qy - 0.22), (qx + 0.32, qy - 0.18)]
for x, y in WATCH + CAMPERS:
    land.occupy(x, y, 0.03)


# ------------------------------------------------------------------ the Ituri forest: beyond the river, and round both clearings with an open view in to each
def far(x, y):
    return min(1.0 - math.hypot(x, y) / (PL.reach * S), (y - line_y(RIVER, x) - 0.2) / 0.22)


def open_to(cx, cy, r, x, y):
    """The distance outside a clearing of radius r and the open lane from it straight to the front edge."""
    return math.hypot(x - cx, max(0.0, y - cy)) - r


def near(x, y):
    return min(1.0 - math.hypot(x, y) / (PL.reach * S), (line_y(RIVER, x) - 0.22 - y) / 0.22,
               (open_to(px + 0.25, py, pr + 0.42, x, y)) / 0.18, (open_to(qx, qy, qr, x, y)) / 0.18)


wood(land, far, kind='broadleaf', size=0.13, density=0.3, cap=14, gaps=0.6, seed=11, colours=('#4a7a37', '#55843d', '#43703a'))
wood(land, far, kind='broadleaf', size=0.1, density=1.5, cap=240, gaps=0.08, edge=0.15, seed=12, colours=('#2a5228', '#33602e', '#3d6a33'))
wood(land, near, kind='broadleaf', size=0.095, density=1.6, cap=170, gaps=0.08, edge=0.2, seed=13, colours=('#2e5929', '#39642f', '#2a5228'))
grass_drifts(land, None, size=0.035, cap=180, seed=15, density=0.8, colours=('#5d7f36', '#6c8c3e', '#4f7330'))

# ------------------------------------------------------------------ the enclosure and its okapis, the station, the camp, the boulders, the people
n_posts = 64
gate_a = -0.9
rails = ([], [])
for k in range(n_posts + 1):
    t = 2 * math.pi * k / n_posts
    if abs(math.atan2(math.sin(t - gate_a), math.cos(t - gate_a))) < 0.09:
        continue
    x, y = (px + pr * math.cos(t)) / S, (py + pr * math.sin(t)) / S
    z = gz(x, y)
    if k < n_posts:
        limb(part(POLE), (x, y, z - 0.2), (x, y, z + 1.9 + 0.12 * rng.uniform(-1.0, 1.0)), 0.09, 0.07, 6)
    rails[0].append(PL.p(x, y, z + 0.8))
    rails[1].append(PL.p(x, y, z + 1.6))
for k_, rail in enumerate(rails):
    tube(f'okRail{k_}', POLE, rail, 0.05 * S)
for (x, y), a, graze in OKAPIS:
    okapi(x / S, y / S, a, 1.5, graze)
for ((x, y), r), facing in zip(HUTS, (math.pi + 0.3, math.pi - 0.5)):
    rondavel(x / S, y / S, r / S - 0.75, facing, len(SHAPES) + int(10 * x))
for k, (x, y) in enumerate(DOMES):
    mongulu(x / S, y / S, 1.5, math.atan2(FIRE[1] - y, FIRE[0] - x), 50 + k)
fx, fy = FIRE[0] / S, FIRE[1] / S
fz = gz(fx, fy)
ball(ASH, fx, fy, fz - 0.15, 0.55, (1.0, 1.0, 0.35))
for k in range(4):
    t = 0.8 * k + 0.3
    limb(part(LOG), (fx + 0.7 * math.cos(t), fy + 0.7 * math.sin(t), fz + 0.05), (fx - 0.2 * math.cos(t), fy - 0.2 * math.sin(t), fz + 0.3), 0.09, 0.07, 6)
for k in range(12):
    i = int(len(riv.P) * (0.08 + 0.84 * k / 11))
    m = rng.uniform(-0.75, 0.75) * min(riv.hwIn[i], riv.hwOut[i])
    bx, by = riv.at(i, m)
    boulder(bx / S, by / S, LEVEL / S - 0.3, rng.uniform(0.6, 1.1), 100 + k)
SPOTS = [(x / S, y / S, gz(x / S, y / S)) for x, y in WATCH + CAMPERS]
K.people(SPOTS, PL.people_scale(1.5), seed=1992)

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

R_TURN = Matrix.Rotation(math.radians(-15.0), 4, 'Z')   # the enclosure and the camp to the camera, the river behind
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('okapi-wildlife-reserve')

# Sangha Trinational (Dzanga-Ndoki), Central African Republic, in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres and kept low, as a museum model of Dzanga Bai, the great clearing in the
# rainforest where forest elephants gather for its salty mud: the bai's open floor of grey-brown mud, darker and
# wet in the pits the elephants dig for minerals, sedge growing in tufts across it, a muddy stream winding through;
# a herd of forest elephants out on it, digging, drinking and walking, a calf at its mother's side; the forest
# standing dense all round to the rim, tall trees out of its canopy; at the bai's near edge the wooden viewing
# platform on stilts under its thatch, visitors and their guide on the deck, the footpath through the forest to it.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P sangha-trinational-dzanga-ndoki.py -- sangha-trinational-dzanga-ndoki-1024.png 1024 sangha-trinational-dzanga-ndoki.blend [samples]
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
rng = random.Random(1990)                           # the year the Dzanga-Sangha reserve was made
LEVEL = -0.025                                      # the stream's surface, tile units above G
RIM = PLINTH_R - 0.05                               # the bai and the path show inside this; the grass outside it
BAI = (0.05, 0.0, 0.98, 0.7)                        # the clearing: middle, half-width and half-depth, tile units
STREAM = [(1.7, 0.42), (0.75, 0.2), (0.05, 0.26), (-0.6, 0.1), (-1.7, 0.3)]      # tile units, upstream first
DECK = (-0.42, -0.8)                                # the viewing platform at the bai's near left edge, tile units
PATH = [(-0.42, -0.9), (-0.5, -1.15), (-0.46, -1.45)]                          # the footpath in to it
PITS = [(-0.5, -0.12, 0.09), (0.28, -0.2, 0.1), (0.62, 0.05, 0.08), (-0.2, 0.0, 0.07), (0.05, -0.32, 0.08), (-0.72, 0.18, 0.07), (0.45, 0.38, 0.08)]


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


def bai_edge(x, y):
    """Below 0 inside the bai, above outside, about in tile units: an ellipse with a wavering edge."""
    bx, by, rx, ry = BAI
    a = math.atan2((y - by) / ry, (x - bx) / rx)
    wob = 0.06 * math.sin(3.0 * a + 1.0) + 0.04 * math.sin(5.0 * a + 2.3) + 0.02 * math.sin(9.0 * a + 0.4)
    return (math.hypot((x - bx) / rx, (y - by) / ry) - 1.0 - wob) * min(rx, ry)


def pit(x, y):
    """1 at the bottom of a mineral pit, falling to 0 at its rim."""
    return max(smooth(1.0 - math.hypot(x - px, y - py) / pr) for px, py, pr in PITS)


# ------------------------------------------------------------------ materials
ELE = material('sgElephant', '#6c6560', 0.8, vary='#625b56', vary_scale=200, bump=0.4, bump_scale=900)
MUDCOAT = material('sgMudCoat', '#8b7c62', 0.9, vary='#7f7059', vary_scale=200)
IVORY = material('sgIvory', '#e3d8bf', 0.5)
TIMBER = cavity(material('sgTimber', '#7a5f45', 0.85, vary='#6d543d', vary_scale=80, bump=0.4, bump_scale=500), 0.02, 0.5)
THATCH = material('sgThatch', '#9d8452', 0.95, vary='#8a7247', vary_scale=90, bump=0.9, bump_scale=700)


class Bai:
    """The bai's floor: grey-brown mud worn a little below the forest floor, dark and wet down in the pits, its
    edge wavering; kept clear of trees; the grass again at the rim."""
    order = 0

    def __init__(self, land_):
        self.dry = land_.mat(material('sgMud', '#968770', 0.95, vary='#8b7c65', vary_scale=40.0, bump=0.4, bump_scale=300.0))
        self.wet = land_.mat(material('sgWetMud', '#6b6150', 0.6, vary='#615848', vary_scale=40.0, bump=0.3, bump_scale=300.0))

    def shape(self, x, y, z):
        return z - 0.006 * smooth(-bai_edge(x, y) / 0.08) - 0.006 * pit(x, y)

    def pick(self, z, nzv, x, y):
        e = bai_edge(x, y)
        if math.hypot(x, y) > RIM or e > 0.0:
            return None
        n = math.sin(7.0 * x + 2.0) * math.sin(6.0 * y - 1.0) + 0.5 * math.sin(13.0 * x - 9.0 * y + 0.7)
        if pit(x, y) > 0.25 or n > 0.95:
            return self.wet
        return self.dry

    def clear(self, x, y, r):
        return bai_edge(x, y) > r

    def dress(self):
        """Nothing to lay: the bai is its mud and its hollows."""


class Path:
    """The footpath in through the forest to the platform: bare earth, kept clear of trees."""
    order = 0

    def __init__(self, land_):
        self.i = land_.mat(material('sgPath', '#7f6a4e', 0.95, vary='#735f46', vary_scale=40.0, bump=0.3, bump_scale=300.0))

    def shape(self, x, y, z):
        return z - 0.002 * smooth((0.03 - to_line(PATH, x, y)) / 0.015)

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM or to_line(PATH, x, y) > 0.025 + 0.004 * math.sin(41.0 * y):
            return None
        return self.i

    def clear(self, x, y, r):
        return to_line(PATH, x, y) > 0.03 + r

    def dress(self):
        """Nothing to lay: the path is its paint and its hollow."""


# ------------------------------------------------------------------ the ground: the forest floor, the bai, the path, the stream
land = Land(grass=('#4d6d31', '#567638'), earth='#6b5a42')
land.add(Bai(land))
land.add(Path(land))
riv = meander_river(land, STREAM, width=0.1, level=LEVEL, wiggle=0.6, seed=6, bar='sand', reeds=40, riffles=0, colour='#6d6a52')
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    """The ground's height in metres under (x, y) metres, the lowest under a footprint of radius r metres."""
    return land.ground(x * S, y * S, r * S) / S


def dry(tx, ty, r):
    """A tile point moved away from the stream, a step at a time, until a footprint of radius r stands dry."""
    k = min(range(len(riv.P)), key=lambda j: math.hypot(riv.P[j][0] - tx, riv.P[j][1] - ty))
    ux, uy = tx - riv.P[k][0], ty - riv.P[k][1]
    d = max(math.hypot(ux, uy), 1e-6)
    for i in range(40):
        x, y = tx + ux / d * 0.01 * i, ty + uy / d * 0.01 * i
        if land.ground(x, y, r) > LEVEL + 0.01:
            return x, y
    return tx + ux / d * 0.4, ty + uy / d * 0.4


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


def elephant(x0, y0, a, s, mud, trunk):
    """A forest elephant, s of its size: smaller than the savanna's, its back straighter, its ears rounder, its
    tusks straight and pointing down (none on a calf), plastered with the bai's mud up to `mud` of its height,
    the trunk down to the mud (trunk 1) or hanging (0)."""
    z0 = gz(x0, y0, 1.0 * s)
    skin = MUDCOAT if mud > 0.5 else ELE

    def b(u, v, w, r, size=(1.0, 1.0, 1.0), yaw=0.0, mat=ELE):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(mat, x, y, z0 + w * s, r * s, size, a + yaw)
    b(0.05, 0.0, 1.85, 0.92, (1.35, 0.95, 1.05))
    b(-0.8, 0.0, 1.75, 0.8)
    b(0.75, 0.0, 1.95, 0.82)
    b(1.5, 0.0, 1.75, 0.58, (0.95, 0.85, 1.05))
    for v in (-1.0, 1.0):
        b(1.15, 0.58 * v, 1.85, 0.55, (0.2, 1.0, 1.0), 0.4 * v)
        for u in (0.75, -0.8):
            for k, w in enumerate((1.35, 0.98, 0.65, 0.32)):
                b(u, 0.42 * v, w, 0.32 - 0.012 * k, mat=skin if k > 1 else ELE)
        if s > 0.7:
            root = local(x0, y0, a, 1.85 * s, 0.2 * v * s) + (z0 + 1.3 * s,)
            tip = local(x0, y0, a, 2.15 * s, 0.22 * v * s) + (z0 + 0.6 * s,)
            limb(part(IVORY), root, tip, 0.07 * s, 0.03 * s)
    for k in range(11):
        t = k / 10.0
        b(1.95 + (0.45 * trunk + 0.1) * t, 0.0, 1.6 - (1.55 + 0.35 * trunk) * t, 0.2 - 0.09 * t)
    b(-1.65, 0.0, 1.2, 0.07, (1.0, 1.0, 3.2))


# ------------------------------------------------------------------ the layout, tile units: kept clear before the wood and the grass
HERD = [((-0.58, 0.32), -0.3, 1.0, 0.2, 1.0), ((-0.3, 0.36), 0.2, 0.95, 0.8, 1.0), ((-0.05, 0.42), 3.3, 1.0, 0.2, 0.0),
        ((0.3, 0.33), 3.0, 0.9, 0.8, 1.0), ((0.6, 0.24), 3.6, 1.0, 0.2, 1.0), ((0.62, -0.12), 2.2, 0.95, 0.8, 0.0),
        ((0.33, -0.26), 1.4, 1.0, 0.8, 1.0), ((-0.5, -0.2), 0.6, 1.0, 0.2, 1.0), ((-0.36, -0.26), 0.5, 0.55, 0.8, 0.0),
        ((0.02, -0.12), -1.2, 0.95, 0.2, 1.0), ((-0.18, 0.05), 2.6, 0.9, 0.8, 1.0)]
HERD = [(dry(x, y, 0.1), a, s, mud, trunk) for (x, y), a, s, mud, trunk in HERD]
for (x, y), *_ in HERD:
    land.occupy(x, y, 0.13)
dx_, dy_ = DECK
land.occupy(dx_, dy_, 0.2)


def forest(x, y):
    """Above 0 in the forest: the whole tile out to the rim but the bai; the stream and the path keep the trees off
    themselves."""
    return min(1.0 - math.hypot(x, y) / (PL.reach * S), (bai_edge(x, y) - 0.02) / 0.1)


def canopy(x, y):
    """The tall forest: set back from the bai's near edge, so only the low fringe stands between it and the eye."""
    return min(forest(x, y), (bai_edge(x, y) - 0.02 - 0.16 * smooth((BAI[1] - y) / 0.4)) / 0.1)


def fringe(x, y):
    """The lower trees round the bai's edge, so the canopy steps down to the clearing."""
    return min(forest(x, y), (0.24 - bai_edge(x, y)) / 0.08)


def sedge(x, y):
    return -bai_edge(x, y) - 0.06


wood(land, canopy, kind='broadleaf', size=0.14, density=0.3, cap=18, gaps=0.6, seed=11, colours=('#4a7a37', '#55843d', '#43703a'))
wood(land, fringe, kind='broadleaf', size=0.07, density=1.4, cap=140, gaps=0.05, edge=0.1, seed=14, colours=('#3d6a31', '#47733a', '#365f2d'))
wood(land, canopy, kind='broadleaf', size=0.1, density=1.6, cap=320, gaps=0.06, edge=0.15, seed=12, colours=('#2a5228', '#33602e', '#3d6a33'))
wood(land, canopy, kind='broadleaf', size=0.09, density=1.4, cap=200, gaps=0.06, edge=0.15, seed=16, colours=('#2e5929', '#39642f', '#2a5228'))   # filling the thin stands
grass_drifts(land, sedge, size=0.035, cap=160, seed=15, density=0.6, colours=('#6d8a3e', '#7a9244', '#5f7f36'))

# ------------------------------------------------------------------ the herd, the platform, the people
for (x, y), a, s, mud, trunk in HERD:
    elephant(x / S, y / S, a, s, mud, trunk)

mx, my = dx_ / S, dy_ / S                                               # the platform: a deck on stilts, railed, under a hipped thatch
mz = gz(mx, my, 3.0)
W, D, H = 3.2, 2.0, 4.5                                                 # half its width and depth, the deck's height, metres
for u in (-W, 0.0, W):
    for v in (-D, D):
        limb(part(TIMBER), (mx + u, my + v, mz - 0.3), (mx + u, my + v, mz + H + 3.1), 0.16, 0.13, 6)
K.box('deck', mx - W - 0.2, my - D - 0.2, mx + W + 0.2, my + D + 0.2, mz + H - 0.3, mz + H)
for u0, v0, u1, v1 in ((-W, D, W, D), (-W, -D, -W, D), (W, -D, W, D), (-W, -D, -1.0, -D), (1.0, -D, W, -D)):   # open at the ladder
    K.box('deck', mx + min(u0, u1) - 0.06, my + min(v0, v1) - 0.06, mx + max(u0, u1) + 0.06, my + max(v0, v1) + 0.06, mz + H + 0.95, mz + H + 1.08)
K.hip('thatch', mx - W, my - D, mx + W, my + D, mz + H + 3.0, 2.0, over=0.7)
for k in range(9):                                                      # the ladder up from the path
    t = k / 8.0
    limb(part(TIMBER), (mx - 0.6, my - D - 2.6 + 2.6 * t, mz + H * t), (mx + 0.6, my - D - 2.6 + 2.6 * t, mz + H * t), 0.05, 0.05, 6)
for u in (-0.6, 0.6):
    limb(part(TIMBER), (mx + u, my - D - 2.8, mz - 0.1), (mx + u, my - D, mz + H + 0.2), 0.08, 0.08, 6)
K.build({'deck': TIMBER, 'thatch': THATCH}, 'sgPlatform')
SPOTS = [(mx + u, my + v, mz + H) for u, v in ((-2.2, 1.2), (-0.9, 1.4), (0.5, 1.2), (1.8, 1.3), (2.4, -0.4))]
K.people(SPOTS, PL.people_scale(1.5), seed=1990)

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

R_TURN = Matrix.Rotation(math.radians(-8.0), 4, 'Z')   # the bai across the tile, the platform at its near edge
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('sangha-trinational-dzanga-ndoki')

# Hvalsey Church, Greenland, in the high-quality look (hq.py, parts.py), laid out in metres: the best-kept
# Norse ruin in Greenland, at Kujataa by the fjord near Qaqortoq, where the last written record of the
# Norse settlers, a wedding in 1408, was made. The roofless church of about 1300, its walls of big
# granite blocks laid in clay standing to their full height, both gables pointed against the sky, the
# east gable's window, the small windows down its sides, the doorways in its west gable and south wall;
# round it the low stone dyke of the churchyard and the tumbled footings of the farm's hall, the grassy
# slope rising behind towards the fell, boulders in the grass, the fjord's water at the shore in front,
# and people. The ground is one piece with the base (ground_tile): the fjord runs out over the edge.
# Run: blender -b --factory-startup -P hvalsey.py -- hvalsey-1024.png 1024 hvalsey.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1408)
PL = Plan(0.074, origin=(0.0, 2.0))
S = PL.S
M['hvGrass'] = material('hvGrass', '#8fae5c', 0.92, vary='#7c9b4f', vary_scale=5, bump=0.35, bump_scale=400)
M['hvHay'] = material('hvHay', '#a9b46a', 0.92, vary='#97a35d', vary_scale=7, bump=0.3, bump_scale=400)
M['hvShore'] = material('hvShore', '#9a9384', 0.9, vary='#867f71', vary_scale=40, bump=0.5, bump_scale=300)
M['hvFell'] = material('hvFell', '#857c70', 0.9, vary='#6f675d', vary_scale=9, bump=0.6, bump_scale=60)
M['hvSea'] = material('hvSea', '#45707c', 0.08, vary='#517f8a', vary_scale=6, bump=0.04, bump_scale=30, coat=0.5)
M['hvStone'] = cavity(masonry('hvStone', '#99938a', '#6c6358', scale=20.0, rough=0.9, vary='#8a8379'), 0.02, 0.4)
M['hvLintel'] = cavity(material('hvLintel', '#aaa499', 0.85, vary='#9b958a', vary_scale=12, bump=0.3, bump_scale=120), 0.015, 0.45)
M['hvRuin'] = cavity(masonry('hvRuin', '#8e8b7c', '#6a6b55', scale=24.0, rough=0.92, vary='#7f8270'), 0.02, 0.4)
M['hvBoards'] = material('hvBoards', '#8c7a63', 0.85, vary='#7a6954', vary_scale=40, bump=0.2, bump_scale=200)
M['hvPost'] = material('hvPost', '#5e4a38', 0.85, vary='#4f3e2f', vary_scale=20)
M['hvHull'] = material('hvHull', '#b8463a', 0.6, vary='#a63e33', vary_scale=20)
M['hvCabin'] = material('hvCabin', '#e8e4da', 0.6, vary='#dcd7cb', vary_scale=20)
M['hvScrub'] = material('hvScrub', '#5f7a3c', 0.9, vary='#536c34', vary_scale=14, bump=0.4, bump_scale=90)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def shore_y(x):
    return -9.5 + 1.0 * math.sin(x * 0.3 + 0.6)


def g(x, y):
    """Metres above the fjord: the shore, the level ground round the church, the slope rising behind."""
    ys = shore_y(x)
    if y < ys:
        return 0.0
    land = 0.25 + 0.85 * smooth((y - ys) / 3.0)
    back = 4.5 * smooth((y - 9.0) / 12.0) + 0.4 * math.sin(x * 0.45) * math.cos(y * 0.35) * smooth((y - 7.0) / 6.0)
    return land + back


def H(x, y):
    return g(x / S + PL.ox, y / S + PL.oy) * S


NAMES = ['hvGrass', 'hvShore', 'hvSea', 'hvFell', 'hvHay']


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z < 0.02 * S and my < shore_y(mx) + 0.2:
        return 2
    if z < 0.6 * S:
        return 1
    if nz < 0.5:
        return 3
    return 0


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the church: its walls, gables, doorways and windows
X0, X1, Y0, Y1, T = -8.0, 8.0, -3.0, 5.0, 1.4      # its outer walls, their thickness
ZB = 1.0                                            # the ground it stands on
ZW, ZG = ZB + 5.0, ZB + 9.6                          # the walls' top, the gables' peak
YM = (Y0 + Y1) / 2


def wall(axis, a0, a1, b0, b1, z0, z1, holes=()):
    """A wall along `axis` from a0 to a1 (b0..b1 across it), with holes (lo, hi, zlo, zhi) along it."""
    cuts = sorted({a0, a1} | {v for h in holes for v in h[:2]})
    for lo, hi in zip(cuts, cuts[1:]):
        mid = (lo + hi) / 2
        hole = next((h for h in holes if h[0] <= mid <= h[1]), None)
        spans = [(z0, z1)] if hole is None else [(z0, hole[2]), (hole[3], z1)]
        for za, zb in spans:
            if zb - za > 0.05:
                if axis == 'x':
                    K.box('stone', lo, b0, hi, b1, za, zb)
                else:
                    K.box('stone', b0, lo, b1, hi, za, zb)
    for lo, hi, zlo, zhi in holes:                      # each opening's lintel, a long slab over it
        if zhi < z1 - 0.3:
            if axis == 'x':
                K.box('lintel', lo - 0.35, b0 - 0.05, hi + 0.35, b1 + 0.05, zhi, zhi + 0.45)
            else:
                K.box('lintel', b0 - 0.05, lo - 0.35, b1 + 0.05, hi + 0.35, zhi, zhi + 0.45)


SIDE_WINDOWS = [(-5.4, -4.6, ZB + 2.9, ZB + 3.9), (-0.4, 0.4, ZB + 2.9, ZB + 3.9), (4.6, 5.4, ZB + 2.9, ZB + 3.9)]
wall('x', X0, X1, Y0, Y0 + T, ZB - 1.0, ZW, SIDE_WINDOWS + [(1.6, 3.0, ZB - 0.05, ZB + 2.5)])           # the south wall and its doorway
wall('x', X0, X1, Y1 - T, Y1, ZB - 1.0, ZW, SIDE_WINDOWS)                                              # the north wall
wall('y', Y0 + T, Y1 - T, X0, X0 + T, ZB - 1.0, ZW, [(YM - 0.75, YM + 0.75, ZB - 0.05, ZB + 2.7)])     # the west gable's doorway
wall('y', Y0 + T, Y1 - T, X1 - T, X1, ZB - 1.0, ZW, [(YM - 0.55, YM + 0.55, ZB + 2.5, ZB + 4.6)])      # the east gable's window
for xa, xb in ((X0, X0 + T), (X1 - T, X1)):                                                            # the gables, ragged at their tops
    K.prism_x('stone', xa, xb, [(Y0, ZW - 0.05), (Y1, ZW - 0.05), (YM + 0.6, ZG - 0.4), (YM, ZG), (YM - 0.6, ZG - 0.4)])
K.prism_x('lintel', X1 - T - 0.05, X1 + 0.05, [(YM - 0.55, ZW + 0.7), (YM + 0.55, ZW + 0.7), (YM, ZW + 1.9)])  # the gable's little window, its head
K.relief('shade', X1 + 0.02, YM, 1.0, 0.0, -0.4, 0.03, [(-0.4, ZW + 0.9), (0.4, ZW + 0.9), (0.0, ZW + 1.7)])
for k in range(22):                                                                                    # loose blocks along the walls' tops
    side = rng.choice((Y0 + T / 2, Y1 - T / 2))
    x = rng.uniform(X0 + 1.0, X1 - 1.0)
    K.turned_box('stone', x, side, rng.uniform(0.6, 1.1), T * 0.8, ZW - 0.05, ZW + rng.uniform(0.15, 0.45), rng.uniform(-0.15, 0.15))
K.box('lintel', X0 + T, Y0 + T, X1 - T, Y1 - T, ZB - 0.2, ZB + 0.05)                                    # the nave's floor of flags

# ------------------------------------------------------------------ the churchyard's dyke and the farm's hall, tumbled to their footings
def dyke(points, closed, h=0.75, gap=None):
    segs = list(zip(points, points[1:])) + ([(points[-1], points[0])] if closed else [])
    for (ax, ay), (bx, by) in segs:
        n = max(1, int(math.hypot(bx - ax, by - ay) / 1.6))
        for k in range(n):
            t = (k + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if gap and math.hypot(x - gap[0], y - gap[1]) < 1.6:
                continue
            z = g(x, y)
            K.turned_box('ruin', x, y, 1.9, 1.1, z - 0.6, z + h * rng.uniform(0.7, 1.1), math.atan2(by - ay, bx - ax) + rng.uniform(-0.06, 0.06))


dyke([(-12.0, -6.5), (12.0, -6.5), (12.5, 9.5), (-12.0, 10.0)], True, gap=(2.3, -6.5))
for cx, cy, w, d, a in ((-9.0, 14.0, 7.0, 4.0, 0.1),):
    ca, sa = math.cos(a), math.sin(a)
    corners = [(cx + ca * u - sa * v, cy + sa * u + ca * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    dyke(corners, True, h=1.0)

# ------------------------------------------------------------------ the landing stage where the visitors' boat comes in
JX = 6.0
K.box('boards', JX - 1.0, shore_y(JX) - 6.0, JX + 1.0, shore_y(JX) + 1.5, 0.35, 0.6)
for k in range(5):
    y = shore_y(JX) + 1.0 - 1.6 * k
    for sx in (-1, 1):
        K.box('post', JX + sx * 0.9 - 0.15, y - 0.15, JX + sx * 0.9 + 0.15, y + 0.15, -0.8, 0.9)


def boat(name, x, y, a, L=7.5, B=1.3):
    """A small open motor boat: a hull pointed at the bow, its gunwale, a little wheelhouse."""
    c, s_ = math.cos(a), math.sin(a)

    def w(u, v, z):
        return PL.p(x + c * u - s_ * v, y + s_ * u + c * v, z).to_tuple()
    rings = []
    for k in range(9):
        u = -L / 2 + L * k / 8
        t = (u + L / 2) / L
        b = B * max(0.08, min(1.0, 1.2 * math.sqrt(max(0.0, 1.0 - ((t - 0.42) / 0.62) ** 2))))
        rise = 0.35 * t ** 3
        rings.append([w(u, -b, 0.75 + rise), w(u, -0.55 * b, -0.35 + rise * 0.6), w(u, 0.55 * b, -0.35 + rise * 0.6), w(u, b, 0.75 + rise)])
    loft(name + 'Hull', M['hvHull'], rings, smooth=False)
    K.turned_box('boards', x - c * 0.6, y - s_ * 0.6, 3.6, 1.6, 0.4, 0.55, a)
    K.turned_box('cabin', x - c * 1.3, y - s_ * 1.3, 1.6, 1.4, 0.5, 2.1, a)
    K.turned_box('boards', x - c * 1.3, y - s_ * 1.3, 1.9, 1.7, 2.1, 2.3, a)


boat('boat', JX - 3.0, shore_y(JX) - 3.6, math.pi / 2 + 0.08)

# ------------------------------------------------------------------ low scrub of willow and birch on the slope
SCRUB = []
for k in range(26):
    x, y = rng.uniform(-18.0, 18.0), rng.uniform(-4.0, 18.0)
    if PL.r(x, y) > PL.reach - 2.0 or (-13.5 < x < 14.0 and -8.0 < y < 11.5) or (-13.0 < x < -5.0 and 11.0 < y < 17.0):
        continue
    z = g(x, y)
    for j in range(4):
        SCRUB.append((PL.p(x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8), z + 0.25).to_tuple(), rng.uniform(0.45, 0.75) * S, 0.6))
blob_cloud('scrub', M['hvScrub'], SCRUB, subdivisions=3)

K.people([(x, y, g(x, y)) for x, y in ((3.5, -5.0), (4.6, -5.4), (-4.0, -4.6), (-10.0, 2.0))], PL.people_scale(), seed=1408)

K.build({'stone': M['hvStone'], 'lintel': M['hvLintel'], 'ruin': M['hvRuin'], 'shade': M['shadow'], 'boards': M['hvBoards'], 'post': M['hvPost'], 'hull': M['hvHull'], 'cabin': M['hvCabin']})

R = Matrix.Rotation(math.radians(28.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('hvalsey')

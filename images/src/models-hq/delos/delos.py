# Delos, Greece, in the high-quality look (hq.py, parts.py), laid out in metres (the lions drawn a little over
# life size, the Sacred Lake, the houses and Mount Kynthos drawn far nearer than they lie): the sacred island
# of Apollo. The Terrace of the Lions: five lean Naxian marble lions sitting up on their haunches on their
# moulded plinths, their front legs straight, their heads raised and jaws open, maned, their tails curled
# round on the plinth; the terrace's kerb and the Sacred Way of marble slabs before it. Below them the
# Sacred Lake, dried to reeds behind its low rubble wall, a palm at its edge. Behind, a row of column stumps
# and the houses of the Lake quarter: gneiss rubble walls broken off at uneven heights, marble doorways with
# their jambs and lintel, a peristyle court with its Doric columns (two standing whole) round a mosaic floor
# and a cistern's mouth. Mount Kynthos rising at the back, granite boulders and maquis on its flanks, its
# path; the golden dry grass, the rocky shore and the Aegean across the south-west; people.
# The ground is one piece with the base (ground_tile): the sea runs out over the edge.
# Run: blender -b --factory-startup -P delos.py -- delos-1024.png 1024 delos.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(173148)
PL = Plan(0.11, origin=(-0.2, 0.5))
S = PL.S

M['dlLion'] = material('dlLion', '#ddd6c6', 0.55, vary='#c9c1ae', vary_scale=9, bump=0.3, bump_scale=140)
M['dlMarble'] = cavity(material('dlMarble', '#e6e0d3', 0.5, vary='#d6cfc0', vary_scale=12, bump=0.15, bump_scale=160), 0.02, 0.5)
M['dlBase'] = cavity(material('dlBase', '#c3b9a7', 0.8, vary='#b2a794', vary_scale=10, bump=0.25, bump_scale=160), 0.02, 0.5)
M['dlRubble'] = cavity(rubble('dlRubble', '#9a8e7d', '#4f473f', 0.55, 0.18, S, vary='#b3a690', joint=0.1), 0.03, 0.45)
M['dlMosaic'] = mosaic('dlMosaic', ((0.4, '#ece3cc'), (0.2, '#c38f4b'), (0.15, '#4f6a76'), (0.1, '#8c4f36'), (0.15, '#2f2b28')), scale=300.0, mortar='#ddd2bb')
M['dlShade'] = material('dlShade', '#2f2a26', 0.9)
M['dlRock'] = cavity(material('dlRock', '#958c80', 0.85, vary='#ada498', vary_scale=20, bump=0.45, bump_scale=110), 0.02, 0.5)
M['dlMaquis'] = material('dlMaquis', '#6f7a45', 0.9, vary='#7f8a50', vary_scale=14, bump=0.4, bump_scale=110)
M['dlReed'] = material('dlReed', '#9b9a58', 0.9, vary='#868a4a', vary_scale=20, bump=0.5, bump_scale=200)
M['dlTrunk'] = cavity(banded(material('dlTrunk', '#8a7860', 0.85, vary='#776650', vary_scale=30), 'Z', 0.314 / (0.3 * S), strength=0.6), 0.02, 0.6)
M['dlFrond'] = material('dlFrond', '#4c8a3a', 0.75, vary='#5b9a44', vary_scale=20, bump=0.2, bump_scale=200)
M['dlFrondLight'] = material('dlFrondLight', '#76a04a', 0.78, vary='#85ad52', vary_scale=20, bump=0.2, bump_scale=200)
M['dlCrown'] = material('dlCrown', '#7c7450', 0.7)
# the ground
M['dlGrass'] = material('dlGrass', '#c9b073', 0.95, vary='#b89e62', vary_scale=14, bump=0.4, bump_scale=300)
M['dlEarth'] = material('dlEarth', '#a88b63', 0.95, vary='#987c57', vary_scale=20, bump=0.4, bump_scale=300)
M['dlWay'] = ashlar('dlWay', '#e0d9ca', '#aaa293', '#d2cabb', 1.4, 1.0, S)
M['dlFloor'] = material('dlFloor', '#bea781', 0.95, vary='#ad966f', vary_scale=40, bump=0.3, bump_scale=300)
M['dlGranite'] = material('dlGranite', '#8f877b', 0.9, vary='#a59c8e', vary_scale=18, bump=0.5, bump_scale=160)
M['dlFoam'] = material('dlFoam', '#f4f7f6', 0.4, vary='#d6ebee', vary_scale=40, bump=0.2, bump_scale=200)
M['dlShallow'] = material('dlShallow', '#36a6bb', 0.2, vary='#46b4c2', vary_scale=5, coat=0.25, bump=0.04, bump_scale=40)
M['dlSea'] = material('dlSea', '#1f66a6', 0.2, vary='#2771b0', vary_scale=4, coat=0.25, bump=0.05, bump_scale=40)

SEA = -0.5                                 # kept above the turf's foot at this scale
TZ = 0.7                                   # the terrace's top
LX = (-9.0, -4.8, -0.6, 3.6, 7.8)          # the lions
LY = 1.8
LS = 1.6                                   # how much larger than life they are drawn
LAKE = (0.5, -7.0, 5.5, 2.6)               # the Sacred Lake: its middle and half-axes
WAY = -2.6                                 # the Sacred Way
HX, HY, HR = 12.5, 13.5, 8.5               # Mount Kynthos' summit and the reach of its slopes


def shore_d(x, y):
    """How far inland from the shore, which cuts across the south-west, in metres (under 0 the sea)."""
    return (11.5 * x + 8.0 * y + 140.0) / 14.0 + 0.4 * math.sin(y * 0.9 - x * 0.6) + 0.2 * math.sin(x * 2.1 + y * 1.4)


def lake_t(x, y):
    cx, cy, a, b = LAKE
    return math.hypot((x - cx) / a, (y - cy) / b)


HOUSES = [(-7.6, 5.8, -1.6, 10.4), (-0.8, 6.0, 5.4, 10.4)]


def in_house(x, y):
    return any(x0 < x < x1 and y0 < y < y1 for x0, y0, x1, y1 in HOUSES)


def gh(x, y):
    d = shore_d(x, y)
    if d < 0.0:
        return SEA
    z = SEA + (0.15 - SEA) * sst(0.0, 2.2, d)
    z += 0.1 * math.sin(x * 0.4 + 1.0) * math.sin(y * 0.33)
    z += 4.5 * (1.0 - sst(2.0, HR, math.hypot(x - HX, y - HY))) * (1.0 + 0.1 * math.sin(x * 1.1) * math.sin(y * 0.9))
    t = lake_t(x, y)
    z -= 0.6 * (1.0 - sst(0.85, 1.0, t))
    return z


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


GRASS, EARTH, WAY_, FLOOR, GRANITE, REED, FOAM, SHALLOW, DEEP = range(9)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    d = -shore_d(X, Y)
    if d > -0.04:
        if d < 0.45 + 0.15 * math.sin(Y * 2.3):
            return FOAM
        return SHALLOW if d < 2.2 + 0.5 * math.sin(Y / 2.0) else DEEP
    if d > -1.3:
        return GRANITE
    if lake_t(X, Y) < 0.95:
        return REED
    if abs(Y - WAY) < 1.5 and -9.5 < X < 16.0:
        return WAY_
    if in_house(X, Y):
        return FLOOR
    if nz < 0.72:
        return GRANITE
    return EARTH if math.sin(X * 0.55 + 1.0) + math.sin(Y * 0.47 - X * 0.2) + 0.4 * math.sin(X * 1.6 + Y * 1.2) > 1.2 else GRASS


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S,
                   [M['dlGrass'], M['dlEarth'], M['dlWay'], M['dlFloor'], M['dlGranite'], M['dlReed'], M['dlFoam'], M['dlShallow'], M['dlSea']],
                   pick, rings=340, segs=1000, side=lambda z, x, y: DEEP if shore_d(*plan_of(x, y)) < 0.0 else EARTH)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
LIONS = bmesh.new()
FRONDS = [bmesh.new(), bmesh.new()]


# ------------------------------------------------------------------ the lions
def ell(cx, cy, z0, fx, fy, u, v, w, a, b, c, tilt=0.0):
    """An ellipsoid in a lion's frame: u forward, v to the side, w up; a, b, c its half-lengths that way;
    `tilt` lifting its front."""
    lx, ly = fy, -fx
    m = Matrix.Translation(PL.p(cx + fx * u + lx * v, cy + fy * u + ly * v, z0 + w)) @ Matrix.Rotation(math.atan2(-fx, fy), 4, 'Z') @ \
        Matrix.Rotation(tilt, 4, 'X') @ Matrix.Diagonal((b * S, a * S, c * S, 1.0))
    bmesh.ops.create_icosphere(LIONS, subdivisions=3, radius=1.0, matrix=m)


def limb(p0, p1, r0, r1):
    """A tapering limb from p0 to p1 (points in the tile's units)."""
    d = p1 - p0
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(LIONS, cap_ends=True, segments=12, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((p0 + p1) / 2) @ rot)


def lion(k, cx, cy, z0, heading, lift):
    """A seated lion on its plinth: haunch, folded hind legs and paws, the lean body rising to the chest,
    the straight front legs, the mane and its locks, the raised head with its muzzle and open jaws, the
    ears, and the tail curled round."""
    fx, fy = math.sin(heading), -math.cos(heading)
    lx, ly = fy, -fx
    P = lambda u, v, w: PL.p(cx + (fx * u + lx * v) * LS, cy + (fy * u + ly * v) * LS, z0 + w * LS)
    E = lambda u, v, w, a, b, c, t=0.0: ell(cx, cy, z0, fx, fy, u * LS, v * LS, w * LS, a * LS, b * LS, c * LS, t)
    ped = [(cx + fx * u * LS + lx * v * LS, cy + fy * u * LS + ly * v * LS) for u, v in ((-1.4, 0.62), (0.85, 0.62), (0.85, -0.62), (-1.4, -0.62))]
    K.solid('base', ped, TZ - 0.1, z0)
    K.band('marble', ped, z0 - 0.2, z0, 0.08)
    K.band('marble', ped, TZ - 0.1, TZ + 0.2, 0.1)
    E(-0.6, 0.0, 0.42, 0.62, 0.4, 0.42)                                   # the haunch
    for s in (-1, 1):
        E(-0.35, s * 0.3, 0.32, 0.5, 0.17, 0.3, -0.2)                     # the folded hind legs and their paws
        E(0.08, s * 0.33, 0.07, 0.22, 0.1, 0.08)
        limb(P(0.3, s * 0.19, 1.15), P(0.42, s * 0.2, 0.08), 0.13 * LS, 0.09 * LS)   # the front legs and paws
        E(0.52, s * 0.2, 0.06, 0.18, 0.1, 0.07)
        E(0.36 + lift * 0.1, s * 0.17, 2.26 + lift * 0.1, 0.07, 0.06, 0.09)  # the ears
    E(-0.2, 0.0, 0.92, 0.78, 0.33, 0.34, 0.95)                             # the body
    E(0.22, 0.0, 1.28, 0.36, 0.36, 0.46, 0.3)                              # the chest
    E(0.3, 0.0, 1.68, 0.38, 0.38, 0.46, 0.4)                               # the mane
    for j in range(12):
        a = 2 * math.pi * j / 12
        E(0.28 - 0.06 * math.sin(a), 0.38 * math.cos(a), 1.74 + 0.4 * math.sin(a), 0.13, 0.13, 0.13)
    E(0.52 + lift * 0.1, 0.0, 2.02 + lift * 0.08, 0.36, 0.27, 0.27, 0.35 + lift)   # the head, its muzzle and jaw
    E(0.82 + lift * 0.1, 0.0, 1.97 + lift * 0.12, 0.2, 0.15, 0.14, 0.2 + lift)
    E(0.76 + lift * 0.1, 0.0, 1.83 + lift * 0.1, 0.18, 0.12, 0.07, -0.3)
    K.blob('shade', cx + fx * (0.9 + lift * 0.1) * LS, cy + fy * (0.9 + lift * 0.1) * LS, z0 + (1.9 + lift * 0.11) * LS, 0.07 * LS)
    tube(f'lionTail{k}', M['dlLion'], [P(-1.1, 0.0, 0.25), P(-1.22, 0.35, 0.1), P(-0.85, 0.62, 0.07), P(-0.3, 0.68, 0.07)], 0.06 * LS * S)


K.box('base', -11.0, -0.6, 10.6, 4.4, -1.0, TZ)                           # the terrace and its kerb
K.box('marble', -11.1, -0.75, 10.7, -0.45, -1.0, TZ + 0.12)
K.box('pave', -10.95, -0.45, 10.55, 4.35, TZ - 0.1, TZ + 0.03)
for k, x in enumerate(LX):
    lion(k, x, LY, TZ + 0.9, rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12))
finish('lions', LIONS, M['dlLion'], smooth_all=True)


# ------------------------------------------------------------------ the houses of the Lake quarter, the column stumps
def ruin(ax, ay, bx, by, thick, low, high, gaps=()):
    """A rubble wall from a to b, its top broken to a ragged line between low and high; open at each gap
    (from, to metres along it)."""
    length = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / length, (by - ay) / length
    n = max(2, round(length / 0.7))
    phase = rng.uniform(0.0, 6.0)
    tops = [(length * k / n, low + (high - low) * (0.5 + 0.35 * math.sin(phase + k * 0.6) + 0.15 * math.sin(phase * 2.0 + k * 1.4))) for k in range(n + 1)]

    def top_at(u):
        k = min(n - 1, int(u / length * n))
        (u0, h0), (u1, h1) = tops[k], tops[k + 1]
        return h0 + (h1 - h0) * (u - u0) / (u1 - u0)

    cuts = [0.0] + [g for gap in gaps for g in gap] + [length]
    for u0, u1 in zip(cuts[::2], cuts[1::2]):
        top = [(u0, top_at(u0))]
        for u, h in tops:
            if u0 < u < u1:
                top += [(max(u0, u - 0.2), top[-1][1]), (u, h)]
        top.append((u1, top_at(u1)))
        K.relief('rubble', ax, ay, dy, -dx, -thick / 2, thick / 2, [(u0, -0.3), (u1, -0.3)] + top[::-1])


def doorway(x, y, nx, ny, w=1.3, h=2.6, lintel=True):
    """A marble doorway: its threshold, two jambs and (still in place) the lintel."""
    K.side_prism('marble', x, y, nx, ny, w + 0.8, [(-0.4, -0.2), (0.4, -0.2), (0.4, 0.12), (-0.4, 0.12)])
    for s in (-1, 1):
        u = s * (w / 2 + 0.17)
        K.side_prism('marble', x - ny * u, y + nx * u, nx, ny, 0.34, [(-0.32, 0.1), (0.32, 0.1), (0.32, h), (-0.32, h)])
    if lintel:
        K.side_prism('marble', x, y, nx, ny, w + 1.0, [(-0.36, h), (0.36, h), (0.36, h + 0.45), (-0.36, h + 0.45)])


def doric(x, y, h, r=0.3, whole=True):
    """A Doric column of the peristyle: its fluted shaft (the lower part left plain, as at Delos), and when
    whole its echinus and abacus."""
    bmesh.ops.create_cone(K.bm('marble'), cap_ends=True, segments=16, radius1=r * S, radius2=r * 0.92 * S, depth=h * 0.35 * S, matrix=Matrix.Translation(PL.p(x, y, h * 0.175 - 0.1)))
    segs = 48
    rings = []
    for i in range(9):
        t = i / 8
        z = h * 0.35 - 0.1 + h * 0.65 * t
        rr = r * (0.92 - 0.1 * t)
        rings.append([tuple(PL.p(x + (rr - 0.03 * (0.5 + 0.5 * math.cos(12 * 2 * math.pi * k / segs))) * math.cos(2 * math.pi * k / segs),
                                 y + (rr - 0.03 * (0.5 + 0.5 * math.cos(12 * 2 * math.pi * k / segs))) * math.sin(2 * math.pi * k / segs), z)) for k in range(segs)])
    loft(f'doric{int(x * 10)}{int(y * 10)}', M['dlMarble'], rings)
    if whole:
        lathe(f'doricCap{int(x * 10)}{int(y * 10)}', M['dlMarble'], [(r * 0.82 * S, 0.0), (r * 1.25 * S, 0.22 * S), (0.0, 0.22 * S)], PL.p(x, y, h - 0.1), segs=20)
        K.box('marble', x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35, h + 0.1, h + 0.3)


x0, y0, x1, y1 = HOUSES[0]                                                # the House with the peristyle
ruin(x0, y0, x1, y0, 0.6, 1.0, 2.2, gaps=((2.35, 3.65),))
ruin(x1, y0, x1, y1, 0.6, 0.8, 1.9, gaps=((1.6, 2.6),))
ruin(x1, y1, x0, y1, 0.6, 1.2, 2.4)
ruin(x0, y1, x0, y0, 0.6, 0.9, 2.0)
ruin(x0 + 0.3, 6.9, x1 - 0.3, 6.9, 0.5, 0.6, 1.4, gaps=((2.4, 3.4),))
doorway(x0 + 3.0, y0, 0.0, -1.0)
PER = [(-6.2, 8.0), (-4.6, 8.0), (-3.0, 8.0), (-6.2, 9.6), (-4.6, 9.6), (-3.0, 9.6)]
for k, (x, y) in enumerate(PER):
    whole = k in (0, 2)
    doric(x, y, 3.8 if whole else rng.uniform(0.6, 1.5), whole=whole)
K.box('mosaic', -5.7, 8.45, -3.5, 9.15, -0.2, 0.06)
K.band('marble', [(-5.7, 8.45), (-3.5, 8.45), (-3.5, 9.15), (-5.7, 9.15)], -0.2, 0.08, 0.18)
K.box('marble', -7.1, 8.5, -6.6, 9.1, -0.2, 0.45)                         # the cistern's mouth
K.box('shade', -6.98, 8.65, -6.72, 8.95, 0.2, 0.47)
x0, y0, x1, y1 = HOUSES[1]                                                # the house beside it, its rooms and doorways
ruin(x0, y0, x1, y0, 0.6, 1.1, 2.6, gaps=((2.4, 3.8),))
ruin(x1, y0, x1, y1, 0.6, 0.9, 2.1)
ruin(x1, y1, x0, y1, 0.6, 1.0, 2.3)
ruin(x0, y1, x0, y0, 0.6, 0.9, 2.2, gaps=((1.4, 2.4),))
ruin(x0 + 0.3, 8.3, x1 - 0.3, 8.3, 0.5, 0.7, 1.8, gaps=((0.4, 1.6), (3.8, 4.8)))
ruin(3.9, y0 + 0.3, 3.9, 8.3, 0.5, 0.7, 1.6)
doorway(x0 + 3.1, y0, 0.0, -1.0, w=1.2, h=2.9)
doorway(x0 + 1.3, 8.3, 0.0, -1.0, w=1.0, h=2.3, lintel=False)
for x in [-9.0 + 2.4 * k for k in range(9)]:                               # column stumps along the terrace's back
    h = rng.uniform(0.5, 1.6)
    K.box('marble', x - 0.42, 4.6, x + 0.42, 5.44, -0.2, 0.25)
    bmesh.ops.create_cone(K.bm('marble'), cap_ends=True, segments=16, radius1=0.3 * S, radius2=0.28 * S, depth=h * S, matrix=Matrix.Translation(PL.p(x, 5.02, 0.25 + h / 2)))

# ------------------------------------------------------------------ the lake's wall, the palm
cx, cy, a, b = LAKE
for k in range(40):
    t0, t1 = 2 * math.pi * k / 40, 2 * math.pi * (k + 1) / 40
    p0 = (cx + (a + 0.35) * math.cos(t0), cy + (b + 0.35) * math.sin(t0))
    p1 = (cx + (a + 0.35) * math.cos(t1), cy + (b + 0.35) * math.sin(t1))
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    K.turned_box('rubble', (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, L + 0.06, 0.55, -0.4, 0.75 + 0.012 * (k % 4), math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
for k in range(34):                                                       # tufts of reeds on its dry bed
    t, r = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random()) * 0.85
    x, y = cx + a * r * math.cos(t), cy + b * r * math.sin(t)
    for j in range(4):
        K.blob('reed', x + rng.uniform(-0.25, 0.25), y + rng.uniform(-0.25, 0.25), gh(x, y) + 0.35, 0.1, 4.0)


def leaf(bm, x, y, z, a, length, lift, droop, width, serrate=0.0, rows=10):
    """A frond: a strip folded down its middle, rising from the top and arching over and down."""
    ca, sa = math.cos(a), math.sin(a)
    rows_v = []
    for i in range(rows + 1):
        t = i / rows
        r = length * t
        zc = z + lift * math.sin(math.pi * t * 0.8) - droop * t * t
        w = (width * math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7 + 0.05) * (1.0 - serrate * (i % 2))
        rows_v.append([bm.verts.new(PL.p(x + ca * r - sa * s * w, y + sa * r + ca * s * w, zc + (0.14 if s == 0 else -0.06))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows_v, rows_v[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


def palm(x, y, z, h, lean, a_lean, seed):
    """A date palm: its trunk curving as it leans, ringed with old leaf bases, the crown and its fronds."""
    lr = random.Random(seed)
    ca, sa = math.cos(a_lean), math.sin(a_lean)
    rings_ = []
    for i in range(15):
        t = i / 14
        px, py = x + lean * t ** 1.7 * ca, y + lean * t ** 1.7 * sa
        r = 0.34 - 0.06 * t + 0.14 * (1 - t) ** 8
        rings_.append([tuple(PL.p(px + r * math.cos(2 * math.pi * k / 12), py + r * math.sin(2 * math.pi * k / 12), z - 0.2 + (h + 0.2) * t)) for k in range(12)])
    loft(f'palmTrunk{seed}', M['dlTrunk'], rings_)
    tx, ty = x + lean * ca, y + lean * sa
    lathe(f'palmCrown{seed}', M['dlCrown'], [(0.34 * S, 0.0), (0.48 * S, 0.5 * S), (0.34 * S, 1.0 * S), (0.0, 1.2 * S)], PL.p(tx, ty, z + h - 0.6), segs=12, smooth=True)
    for f in range(16):
        leaf(FRONDS[f % 2], tx, ty, z + h + 0.3, 2 * math.pi * f / 16 + seed, lr.uniform(2.4, 2.8), lr.uniform(0.8, 1.1), lr.uniform(1.6, 2.1), 0.5, serrate=0.35)
    for f in range(5):
        leaf(FRONDS[0], tx, ty, z + h + 0.5, 2 * math.pi * (f + 0.5) / 5 + seed, 1.8, 1.4, 0.4, 0.4, serrate=0.35)


palm(7.0, 7.0, gh(7.0, 7.0), 6.0, 0.6, 0.6, 31)                                # behind the lions, clear of them
finish('fronds', FRONDS[0], M['dlFrond'], smooth_all=True)
finish('frondsLight', FRONDS[1], M['dlFrondLight'], smooth_all=True)

# ------------------------------------------------------------------ Kynthos: boulders and maquis; boulders on the shore; people
SOFT = {'maquis': [], 'rock': []}                                           # drawn smoother than the kit's blobs
for k in range(150):
    x, y = rng.uniform(-3.0, 16.0), rng.uniform(4.5, 17.0)
    if PL.r(x, y) < PL.reach - 1.6 and gh(x, y) > 0.6 and not in_house(x, y):
        if k % 3 == 0:
            SOFT['rock'].append((x, y, gh(x, y) - 0.1, rng.uniform(0.5, 1.1), 0.7))
        else:
            SOFT['maquis'].append((x, y, gh(x, y) + 0.1, rng.uniform(0.45, 0.8), 0.6))
for k in range(40):                                                       # boulders along the shore
    t, off = rng.uniform(-6.0, 20.0), rng.uniform(-0.4, 1.4)
    x, y = -12.0 + 0.571 * t + 0.821 * off, -1.0 - 0.821 * t + 0.571 * off
    if PL.r(x, y) < PL.reach - 1.2 and not (-11.5 < x < 11.0 and -1.0 < y < 5.6):
        SOFT['rock'].append((x, y, gh(x, y) - 0.1, rng.uniform(0.35, 0.8), 0.6))
for k in range(130):
    x, y = rng.uniform(-14.0, 16.0), rng.uniform(-17.0, 5.0)
    if PL.r(x, y) < PL.reach - 1.5 and lake_t(x, y) > 1.15 and abs(y - WAY) > 2.0 and not (-11.5 < x < 11.0 and -1.0 < y < 5.6) and shore_d(x, y) > 1.4:
        SOFT['maquis'].append((x, y, gh(x, y) + 0.05, rng.uniform(0.3, 0.55), 0.6))
for role, mat in (('maquis', M['dlMaquis']), ('rock', M['dlRock'])):
    blob_cloud(f'{role}Soft', mat, [(PL.p(x, y, z), r * S, q) for x, y, z, r, q in SOFT[role]], subdivisions=2)
SPOTS = [(-6.9, WAY - 0.4), (-2.7, WAY + 0.3), (1.5, WAY - 0.4), (5.7, WAY + 0.3), (9.5, WAY - 0.2), (-2.3, 7.4), (4.6, 7.2), (8.0, 5.5, gh(8.0, 5.5)),
         (-6.4, -6.2)]
K.people(SPOTS, PL.people_scale(1.15), seed=1731)
K.build({'base': M['dlBase'], 'pave': M['dlWay'], 'marble': M['dlMarble'], 'rubble': M['dlRubble'], 'mosaic': M['dlMosaic'], 'shade': M['dlShade'],
         'reed': M['dlReed']})

# turned so the lions face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('delos')

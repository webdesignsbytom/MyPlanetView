# Cheomseongdae in the high-quality look (hq.py, parts.py), laid out in metres. Silla's bottle-shaped
# granite observatory in Gyeongju, drawn big: its twenty-seven courses of dressed granite blocks, each
# block its own stone of its own length and shade with dark joints between them, the courses swelling at
# the foot and narrowing as they rise; the square window half-way up facing south; the ends of the
# inner cross beams showing at two levels; the two-tiered square frame of long stones on its top with
# its ends crossing and the half-covering slab; the two-stepped square base. Round it the gravel apron
# with its kerb and low rope fence on stone posts, the stone path to it across the gently rolling lawn,
# beds of canola and cosmos, clipped shrubs, two small trees, and visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P cheomseongdae.py -- cheomseongdae-1024.png 1024 cheomseongdae.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.19, origin=(0.0, 0.3))
S = PL.S
M['cgStone'] = cavity(material('cgStone', '#cdc4b1', 0.85, vary='#bdb39f', vary_scale=8, bump=0.45, bump_scale=200), 0.03, 0.5)
M['cgLight'] = cavity(material('cgLight', '#dbd4c4', 0.85, vary='#cfc8b7', vary_scale=8, bump=0.45, bump_scale=200), 0.03, 0.5)
M['cgWarm'] = cavity(material('cgWarm', '#c9b79a', 0.85, vary='#bba98c', vary_scale=8, bump=0.45, bump_scale=200), 0.03, 0.5)
M['cgGrey'] = cavity(material('cgGrey', '#b9b2a3', 0.88, vary='#aaa394', vary_scale=8, bump=0.5, bump_scale=200), 0.03, 0.5)
M['cgJoint'] = material('cgJoint', '#4a443c', 0.9)
M['cgBase'] = cavity(ashlar('cgBase', '#d0c8b6', '#e9e4da', '#c6bea9', 1.8, 0.55, S), 0.03, 0.5)
M['cgRope'] = material('cgRope', '#5a4632', 0.8)
M['cgCanola'] = material('cgCanola', '#f2cf2a', 0.8, vary='#e8c018', vary_scale=30, bump=0.4, bump_scale=300)
M['cgCosmos'] = material('cgCosmos', '#e59ac8', 0.8, vary='#f4f0f2', vary_scale=40, bump=0.4, bump_scale=300)
M['cgShrub'] = material('cgShrub', '#4f8a3c', 0.85, vary='#5d9748', vary_scale=14, bump=0.3, bump_scale=120)
Z0 = 0.05
BZ = 0.6                                   # the foot of the body, on the base
NC, HC = 27, 0.305                         # its courses and their height
ZT = BZ + NC * HC                          # its top
AP = 4.4                                   # the gravel apron's half width
WIN = (12, 15, -math.pi / 2, 0.48)         # the window: its first course, the course above it, its facing, its half width


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def radius(c):
    """The body's radius at course c: swelling at the foot, narrowing to the neck."""
    return 1.43 + 1.04 * (1.0 - c / (NC - 1)) ** 1.8


def height(x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    roll = 0.18 * math.sin(mx * 0.7 + 0.4) * math.sin(my * 0.55 + 1.1)
    return (Z0 + roll * smooth((max(abs(mx), abs(my)) - AP - 0.6) / 1.5)) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if abs(mx) < AP and abs(my) < AP:
        return 1
    if abs(mx) < 0.95 and my < -AP:
        return 2
    return 0


land = ground_tile(height, [M['lawn'], M['gravel'], M['paving']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
rnd = random.Random(647)

# ------------------------------------------------------------------ the two-stepped base
K.box('base', -2.95, -2.95, 2.95, 2.95, -0.3, 0.25)
K.box('base', -2.65, -2.65, 2.65, 2.65, 0.25, BZ)

# ------------------------------------------------------------------ the body, stone by stone
core = [(0.0, BZ - 0.05)] + [(radius(c) - 0.07, BZ + c * HC) for c in range(NC)] + [(radius(NC - 1) - 0.07, ZT - 0.15), (0.0, ZT - 0.15)]
lathe('core', M['cgJoint'], [(a * S, b * S) for a, b in core], PL.p(0, 0, 0), segs=64)


def stone(c, a0, a1, r):
    """One block of course c from angle a0 to a1, its face a little pillowed."""
    g = 0.018 / r
    a0, a1 = a0 + g, a1 - g
    am = (a0 + a1) / 2
    r += rnd.uniform(-0.025, 0.025)
    ri = r - 0.42
    outline = [(r * math.cos(a0), r * math.sin(a0)), ((r + 0.02) * math.cos(am), (r + 0.02) * math.sin(am)), (r * math.cos(a1), r * math.sin(a1)),
               (ri * math.cos(a1), ri * math.sin(a1)), (ri * math.cos(a0), ri * math.sin(a0))]
    role = rnd.choices(('stone', 'light', 'warm', 'grey'), (0.45, 0.25, 0.15, 0.15))[0]
    K.solid(role, outline, BZ + c * HC + 0.012, BZ + (c + 1) * HC - 0.012)


for c in range(NC):
    r = radius(c) + rnd.uniform(-0.01, 0.01)
    if WIN[0] <= c < WIN[1]:
        start = WIN[2] + WIN[3] / r
        end = WIN[2] + 2 * math.pi - WIN[3] / r
    else:
        start = rnd.uniform(0, 2 * math.pi)
        end = start + 2 * math.pi
    a = start
    while a < end - 1e-6:
        b = min(end, a + rnd.uniform(0.4, 0.95) / r)
        if end - b < 0.3 / r:
            b = end
        stone(c, a, b, r)
        a = b
# the ends of the inner cross beams, at two levels
for c in (19, 25):
    r = radius(c)
    for d in (-0.42 * r, 0.42 * r):
        e = math.sqrt(r * r - d * d)
        for s in (-1, 1):
            K.box('stone', s * (e - 0.3), d - 0.16, s * (e + 0.14), d + 0.16, BZ + c * HC + 0.02, BZ + (c + 1) * HC - 0.02)
            K.box('stone', d - 0.16, s * (e - 0.3), d + 0.16, s * (e + 0.14), BZ + c * HC + 0.02, BZ + (c + 1) * HC - 0.02)
# the two-tiered frame of long stones on the top, and the slab half covering it
for k in range(2):
    z0 = ZT + 0.31 * k
    for v in (-1.35, 1.35):
        K.box('light', -1.72, v - 0.16, 1.72, v + 0.16, z0, z0 + 0.3)
        K.box('light', v - 0.16, -1.72, v + 0.16, 1.72, z0 - 0.015, z0 + 0.285)
K.box('stone', 0.15, -1.19, 1.19, 1.19, ZT, ZT + 0.2)

# ------------------------------------------------------------------ the apron, its kerb and rope fence
for x0, y0, x1, y1 in ((-AP, AP, AP, AP + 0.2), (-AP - 0.2, -AP - 0.2, -AP, AP + 0.2), (AP, -AP - 0.2, AP + 0.2, AP + 0.2),
                       (-AP, -AP - 0.2, -0.95, -AP), (0.95, -AP - 0.2, AP, -AP)):
    K.box('base', x0, y0, x1, y1, -0.2, 0.2)
F = 3.75
posts = []
for k in range(24):
    t = k / 24 * 4
    side, f = int(t), (t - int(t)) * 2 * F - F
    posts.append(((f, -F), (F, f), (-f, F), (-F, -f))[side])


def gate(p):
    """The post left out where the path comes in."""
    return p[1] < -F + 0.01 and abs(p[0]) < 0.1


for k, (x, y) in enumerate(posts):
    xn, yn = posts[(k + 1) % len(posts)]
    if gate((x, y)) or gate((xn, yn)):
        continue
    K.box('stone', x - 0.12, y - 0.12, x + 0.12, y + 0.12, -0.1, 0.75)
    tube(f'rope{k}', M['cgRope'], [PL.p(x, y, 0.62).to_tuple(), PL.p((x + xn) / 2, (y + yn) / 2, 0.5).to_tuple(), PL.p(xn, yn, 0.62).to_tuple()],
         0.03 * S)

# ------------------------------------------------------------------ the lawn: flower beds, shrubs, trees, visitors
for role, cx, cy in (('canola', -6.15, 0.3), ('cosmos', 6.15, 0.3)):
    for k in range(140):
        a, d = rnd.uniform(0, 2 * math.pi), 1.5 * math.sqrt(rnd.random())
        x, y = cx + d * math.cos(a) * 0.6, cy + d * math.sin(a) * 1.2
        K.blob(role, x, y, Z0 + rnd.uniform(0.3, 0.55), rnd.uniform(0.14, 0.22), 1.0)
    for k in range(40):
        a, d = rnd.uniform(0, 2 * math.pi), 1.6 * math.sqrt(rnd.random())
        K.blob('shrub', cx + d * math.cos(a) * 0.6, cy + d * math.sin(a) * 1.2, Z0 + 0.15, 0.22, 0.8)
for k, (x, y) in enumerate(((-2.2, -5.4), (2.2, -5.4), (-5.6, -2.6), (5.6, -2.6))):
    lathe(f'shrub{k}', M['cgShrub'], [(a * S, b * S) for a, b in ((0.0, 0.0), (0.5, 0.0), (0.62, 0.25), (0.55, 0.55), (0.32, 0.78), (0.0, 0.85))],
          PL.p(x, y, Z0 - 0.05), segs=24, smooth=True)
for k, (x, y) in enumerate(((-5.3, 3.9), (5.4, 3.6))):
    tree(f'tree{k}', *PL.xy(x, y), h=4.2 * S, r=1.0 * S, mat=('leaf', 'leafDark')[k], z=PL.p(0, 0, Z0).z)
K.people([(-1.6, -5.2, Z0), (0.6, -4.9, Z0), (-4.6, -2.6, Z0), (4.0, -3.3, Z0)], PL.people_scale(1.15), seed=647)
K.build({'base': M['cgBase'], 'stone': M['cgStone'], 'light': M['cgLight'], 'warm': M['cgWarm'], 'grey': M['cgGrey'],
         'canola': M['cgCanola'], 'cosmos': M['cgCosmos'],
         'shrub': M['cgShrub']})

# turned a little so the south face with its window looks towards the camera
R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('cheomseongdae')

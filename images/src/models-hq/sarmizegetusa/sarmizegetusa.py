# Sarmizegetusa Regia in the high-quality look (hq.py, parts.py), laid out in metres: the sacred zone of
# the Dacian capital on its man-made terraces in the beech forest. On the lower terrace the Great
# Circular Sanctuary, its kerb of a hundred and four andesite blocks round the ring of short posts in
# their thirty groups of six parted by andesite slabs, and the horseshoe of posts inside; the Small
# Circular Sanctuary with its ring of andesite slabs and posts; the Andesite Sun, its disc of ten sectors
# round the centre stone and the rays about it; the limestone sanctuary's rows of drums; the paved Sacred
# Way. Up the limestone stair, behind the terrace's wall of dressed blocks (murus dacicus), the Great
# Andesite Sanctuary's four rows of column drums. Meadow grass, gravel paths, beech trees round the
# edge, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P sarmizegetusa.py -- sarmizegetusa-1024.png 1024 sarmizegetusa.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(106)
PL = Plan(0.042, origin=(0.0, -2.0))
S = PL.S
C1, R1 = (-8.0, -8.0), 14.7                            # the Great Circular Sanctuary
C2, R2 = (17.0, 0.0), 6.3                              # the Small Circular Sanctuary
C3, R3 = (16.0, -15.0), 3.55                           # the Andesite Sun
YW, UP = 11.0, 2.5                                     # the upper terrace's wall and its height
WX = 27.0                                              # the wall's half length

M['saAndesite'] = cavity(material('saAndesite', '#6d6b68', 0.8, vary='#5f5d5a', vary_scale=9, bump=0.35, bump_scale=140), 0.02, 0.45)
M['saLime'] = cavity(material('saLime', '#ddd4bf', 0.8, vary='#d1c7ae', vary_scale=12, bump=0.25, bump_scale=140), 0.02, 0.5)
M['saWall'] = cavity(ashlar('saWall', '#d8ceb6', '#a99f88', '#cdc2a7', 1.2, 0.6, S), 0.03, 0.45)
M['saPost'] = cavity(material('saPost', '#d3ccbb', 0.85, vary='#c7bfad', vary_scale=14, bump=0.15, bump_scale=160), 0.02, 0.5)
M['saGrass'] = material('saGrass', '#6f9c4c', 0.9, vary='#7ea957', vary_scale=12, bump=0.3, bump_scale=200)
M['saMeadow'] = material('saMeadow', '#8aae5a', 0.9, vary='#7ea24f', vary_scale=10, bump=0.3, bump_scale=200)
M['saRoad'] = ashlar('saRoad', '#d2c9b3', '#a79e89', '#c6bca4', 1.3, 0.9, S)
M['saGravel'] = material('saGravel', '#cbc3b0', 0.95, vary='#bdb4a0', vary_scale=60, bump=0.35, bump_scale=320)
M['saBeech'] = material('saBeech', '#4f7a35', 0.8, vary='#5f8a40', vary_scale=30, bump=0.4, bump_scale=200)


# ------------------------------------------------------------------ the ground: the two terraces, the Sacred Way, gravel round the sanctuaries
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def clamp(t):
    return min(1.0, max(0.0, t))


def height_m(X, Y):
    """The lower terrace, and the upper one behind its wall, fading out at the wall's ends."""
    return UP * clamp((Y - YW + 0.6) / 0.6) * clamp((WX + 1.5 - abs(X)) / 4.0)


def seg_dist(X, Y, a, b):
    (ax, ay), (bx, by) = a, b
    t = max(0.0, min(1.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
    return math.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay))


ROAD = [((-42.0, -27.0), (-6.0, -26.0)), ((-6.0, -26.0), (9.0, -21.0))]
PATHS = [((9.0, -21.0), (24.0, -8.0)), ((7.5, -10.0), (0.0, 6.5)), ((-26.0, -11.0), (-26.5, -26.0)), ((4.0, 2.0), (9.5, 0.5))]


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if any(seg_dist(X, Y, a, b) < 2.6 for a, b in ROAD):
        return 2
    d1, d2, d3 = math.hypot(X - C1[0], Y - C1[1]), math.hypot(X - C2[0], Y - C2[1]), math.hypot(X - C3[0], Y - C3[1])
    if R1 - 0.3 < d1 < R1 + 1.4 or R2 - 0.3 < d2 < R2 + 1.2 or d3 < R3 + 2.6 or any(seg_dist(X, Y, a, b) < 1.0 for a, b in PATHS):
        return 3
    if -17.5 < X < 17.0 and 13.5 < Y < 23.5 or 19.0 < X < 27.5 and -27.5 < Y < -20.5:
        return 3
    return 1 if math.sin(X * 0.23) + math.sin(Y * 0.19 + X * 0.07) > 1.1 or nz < 0.9 else 0


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S, [M['saGrass'], M['saMeadow'], M['saRoad'], M['saGravel']], pick, rings=320, segs=960,
                   side=lambda z, x, y: 3 if pick(z, 1.0, x, y) == 2 else pick(z, 1.0, x, y))       # the paving's edge shows the gravel bed under it, not a wall
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ring(c, r, n, length, thick, z1, role, phase=0.0):
    """n blocks set edgewise round a circle."""
    for k in range(n):
        a = phase + 2 * math.pi * k / n
        K.turned_box(role, c[0] + r * math.cos(a), c[1] + r * math.sin(a), length, thick, -0.2, z1, a + math.pi / 2)


def post(x, y, h, z=0.0, w=0.3):
    K.box('post', x - w / 2, y - w / 2, x + w / 2, y + w / 2, z - 0.2, z + h)


def drum(x, y, r, h, role, z=0.0):
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, segments=18, radius1=r * S, radius2=r * 0.96 * S, depth=(h + 0.2) * S, matrix=Matrix.Translation(PL.p(x, y, z + h / 2 - 0.1)))


# ------------------------------------------------------------------ the Great Circular Sanctuary: the kerb, the ring of posts in groups, the horseshoe
ring(C1, R1, 104, 2 * math.pi * R1 / 104 - 0.1, 0.4, 0.55, 'andesite')
for g in range(30):
    a0 = 2 * math.pi * g / 30
    K.turned_box('andesite', C1[0] + (R1 - 1.5) * math.cos(a0), C1[1] + (R1 - 1.5) * math.sin(a0), 0.95, 0.38, -0.2, 0.8, a0 + math.pi / 2)
    for k in range(6):
        a = a0 + 2 * math.pi / 30 * (k + 1.2) / 7.2
        post(C1[0] + (R1 - 1.5) * math.cos(a), C1[1] + (R1 - 1.5) * math.sin(a), 0.55)
HD = math.radians(-40.0)                                                   # the horseshoe opens this way
hx, hy = math.cos(HD), math.sin(HD)
for k in range(22):
    a = HD + math.pi / 2 + math.pi * k / 21
    post(C1[0] - hx * 1.5 + 5.2 * math.cos(a), C1[1] - hy * 1.5 + 5.2 * math.sin(a), 0.8, w=0.36)
for side in (-1, 1):
    for k in range(1, 7):
        u = -1.5 + 0.75 * k
        post(C1[0] + hx * u - hy * 5.2 * side, C1[1] + hy * u + hx * 5.2 * side, 0.8, w=0.36)

# ------------------------------------------------------------------ the Small Circular Sanctuary
ring(C2, R2, 13, 2 * math.pi * R2 / 13 - 0.9, 0.45, 0.65, 'andesite')
for k in range(39):
    a = 2 * math.pi * (k + 0.5) / 39
    post(C2[0] + (R2 - 0.9) * math.cos(a), C2[1] + (R2 - 0.9) * math.sin(a), 0.5)

# ------------------------------------------------------------------ the Andesite Sun: the centre stone, the ten sectors, the rays
lathe('sunCentre', M['saAndesite'], [(0.85 * S, -0.2 * S), (0.85 * S, 0.38 * S), (0.0, 0.38 * S)], PL.p(C3[0], C3[1], 0.0), segs=24)
for k in range(10):
    a0, a1 = 2 * math.pi * k / 10 + 0.025, 2 * math.pi * (k + 1) / 10 - 0.025
    arc = [a0 + (a1 - a0) * j / 6 for j in range(7)]
    K.solid('andesite', [(C3[0] + 0.95 * math.cos(a), C3[1] + 0.95 * math.sin(a)) for a in arc] + [(C3[0] + R3 * math.cos(a), C3[1] + R3 * math.sin(a)) for a in reversed(arc)],
            -0.2, 0.3)
    a = 2 * math.pi * k / 10
    c, s_ = math.cos(a), math.sin(a)
    K.solid('andesite', [(C3[0] + (R3 + 0.25) * c - s_ * 0.45, C3[1] + (R3 + 0.25) * s_ + c * 0.45), (C3[0] + (R3 + 1.9) * c, C3[1] + (R3 + 1.9) * s_),
                         (C3[0] + (R3 + 0.25) * c + s_ * 0.45, C3[1] + (R3 + 0.25) * s_ - c * 0.45)], -0.2, 0.22)

# ------------------------------------------------------------------ the limestone sanctuaries' rows of drums, the andesite plates on the smaller one's
for i in range(5):
    for j in range(4):
        drum(-27.5 + 1.7 * i, 1.0 + 2.0 * j, 0.6, 0.45, 'lime')
for i in range(4):
    for j in range(3):
        drum(20.5 + 1.9 * i, -26.0 + 1.9 * j, 0.62, 0.4, 'lime')
        drum(20.5 + 1.9 * i, -26.0 + 1.9 * j, 0.42, 0.1, 'andesite', z=0.4)

# ------------------------------------------------------------------ the upper terrace: its wall of dressed blocks, the stair, the Great Andesite Sanctuary
for x0, x1, c0, c1 in ((-WX, -2.3, -WX - 0.1, -2.4), (2.3, WX, 2.4, WX + 0.1)):
    K.box('wall', x0, YW - 0.8, x1, YW + 0.6, -0.3, UP + 0.25)
    K.box('lime', c0, YW - 0.9, c1, YW + 0.7, UP + 0.25, UP + 0.45)        # its coping
prof = [(YW + 1.2, -0.3), (YW + 1.2, UP + 0.04), (YW - 0.8, UP + 0.04)]
for j in range(8):                                                         # the stair, its treads stepping down to the lower terrace
    prof += [(YW - 0.8 - 0.55 * j, UP - UP / 9 * (j + 1)), (YW - 0.8 - 0.55 * (j + 1), UP - UP / 9 * (j + 1))]
prof += [(YW - 0.8 - 0.55 * 8, -0.3)]
K.prism_x('lime', -2.3, 2.3, prof)
for x in (-2.5, 2.5):                                                      # its cheek walls
    K.prism_x('wall', x - 0.3, x + 0.3, [(YW + 0.6, -0.3), (YW + 0.6, UP + 0.55), (YW - 0.8, UP + 0.55), (YW - 0.8 - 0.55 * 8, 0.35), (YW - 0.8 - 0.55 * 8, -0.3)])
for i in range(13):
    for j in range(4):
        drum(-16.0 + 2.6 * i, 15.0 + 2.3 * j, 0.68, 0.38, 'andesite', z=UP)

# ------------------------------------------------------------------ beech trees round the edge; visitors
for k, (x, y) in enumerate(((-24.0, 18.0), (-12.0, 25.0), (2.0, 27.0), (14.0, 24.0), (24.0, 15.0), (28.0, 2.0))):
    if PL.r(x, y) < PL.reach - 5.5:
        c = PL.p(x, y, height_m(x, y))
        tree(f'beech{k}', c.x, c.y, h=13.0 * S, r=4.2 * S, mat='saBeech', z=c.z)
spots = [(rng.uniform(-30.0, 4.0), rng.uniform(-27.0, -25.0)) for _ in range(5)] + [(C1[0] + 15.6 * math.cos(a), C1[1] + 15.6 * math.sin(a)) for a in (-1.2, -0.4, 0.5, 2.6)]
spots += [(C3[0] + 4.8, C3[1] + 1.2), (C3[0] - 3.0, C3[1] - 4.5), (C2[0] - 7.2, C2[1] + 1.0), (-26.0, -18.0)]
spots += [(rng.uniform(-15.0, 14.0), rng.uniform(13.8, 23.0), UP) for _ in range(5)] + [(0.0, YW - 2.5, 1.4)]
K.people(spots, PL.people_scale(), seed=107)
K.build({'andesite': M['saAndesite'], 'lime': M['saLime'], 'wall': M['saWall'], 'post': M['saPost']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('sarmizegetusa')

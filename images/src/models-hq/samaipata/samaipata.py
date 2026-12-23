# El Fuerte de Samaipata in the high-quality look (hq.py, parts.py), laid out in metres and drawn close,
# after the toon: the great carved rock on its gentle green hilltop in the foothills of the Bolivian
# Andes, a long ridge of pinkish sandstone shaped by the Chané and the Inca. Down its spine run the twin
# parallel channels, zigzags cut beside them; east of them the round Coro, a dish ringed with seats, a
# smaller round basin, square tanks, and steps cut down the rock's east end. Along its south side a
# terrace with a row of seats cut into the rock above it, and below, the temple wall with its row of
# trapezoidal Inca niches. Before it on the plaza the ruined fieldstone walls of the Inca kallanka, the
# great hall with its row of doorways, and two smaller house foundations. A gravel path runs round the
# rock, with visitors and a signboard; trees, shrubs and stones on the hill.
# The ground is one piece with the base, cut straight at its edge.
# Run: blender -b --factory-startup -P samaipata.py -- samaipata-1024.png 1024 samaipata.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.0485, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(876451)

M['saGrass'] = material('saGrass', '#8fae5e', 0.9, vary='#7f9f52', vary_scale=14, bump=0.4, bump_scale=300)
M['saPath'] = material('saPath', '#e2d4b4', 0.95, vary='#d5c6a5', vary_scale=60, bump=0.3, bump_scale=600)
M['saTop'] = material('saTop', '#c9997a', 0.9, vary='#ba8b6d', vary_scale=9, bump=0.6, bump_scale=110)
M['saLichen'] = material('saLichen', '#b4a08e', 0.9, vary='#a59684', vary_scale=30, bump=0.6, bump_scale=140)
M['saSide'] = material('saSide', '#b98b6d', 0.9, vary='#a97f63', vary_scale=14, bump=0.8, bump_scale=90)
M['saCut'] = material('saCut', '#9d7f69', 0.9, vary='#917562', vary_scale=20, bump=0.4, bump_scale=160)
M['saFace'] = material('saFace', '#c2937a', 0.9, vary='#b3876e', vary_scale=12, bump=0.6, bump_scale=120)
M['saNiche'] = material('saNiche', '#7c6455', 0.95)
M['saInca'] = masonry('saInca', '#b8a68a', '#d2c6b0', scale=51.0, rough=0.9, vary='#a8967a')
M['saLeaf'] = material('saLeaf', '#4f7a3c', 0.85, vary='#5e8a46', vary_scale=12, bump=0.4, bump_scale=90)
M['saShrub'] = material('saShrub', '#5f8442', 0.9, vary='#6d9250', vary_scale=12, bump=0.5, bump_scale=120)
M['saTuft'] = material('saTuft', '#a3b86a', 0.9, vary='#94a95e', vary_scale=12, bump=0.5, bump_scale=150)
M['saSign'] = material('saSign', '#6b4a30', 0.8, vary='#5e412a', vary_scale=30, bump=0.3, bump_scale=200)
M['saBoard'] = material('saBoard', '#efe6cf', 0.7)

RX, RY, A, B = 0.8, 1.65, 24.75, 9.9           # the rock: its middle, half its length (along x) and half its width
Z_T = 3.8                                       # the south terrace's floor above the hill, and the top of the niche wall
YF = RY - B - 0.15                              # the face of the niche wall
NICHES = [RX - 12.7 + 3.63 * k for k in range(8)]
SEATS = (2.0, 3.6, 5.3, 6.9, 8.6, 10.2)         # seats cut into the rock above the terrace (along the rock)
CORO = (7.4, 2.6)                               # the round Coro with its ring of seats (on the rock)
BASIN = (-2.5, -2.3, 2.0)
TANKS = ((14.0, 17.3, -0.8, 2.5, 0.8), (18.2, 20.1, 3.3, 5.3, 0.6))
LOOP = (A + 2.0, B + 3.3, 6.6)                  # the path round the rock: half sizes, and the radius at its corners
KALLANKA = (-19.8, -20.3, -0.8, -13.9)          # the great hall's outer walls: x0, y0, x1, y1
HOUSES = ((6.6, -19.8, 13.2, -15.3), (15.7, -18.1, 21.5, -13.7))
TREES = ((-23.1, 10.7), (-14.9, 18.2), (-3.3, 22.3), (9.9, 20.6), (20.6, 14.0))
SIGN = (14.3, -13.0)
SPOTS_XY = ((19.5, -11.2), (-18.8, -10.2), (6.9, -22.5), (-5.0, -23.9), (23.4, -13.2))


def hill(X, Y):
    r = math.hypot(X, Y)
    return 2.5 * (1.0 - sst(16.5, 30.7, r)) + 0.15 * math.sin(X / 6.1) * math.cos(Y / 6.8)


def loop_dist(X, Y):
    """How far (X, Y) lies from the path round the rock (a rounded oblong)."""
    qx, qy = abs(X - RX) - (LOOP[0] - LOOP[2]), abs(Y - RY) - (LOOP[1] - LOOP[2])
    return abs(math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - LOOP[2])


def access_dist(X, Y):
    """How far (X, Y) lies from the path coming up the hill from the front."""
    t = min(1.0, max(0.0, (Y + 31.5) / 19.6))
    return math.hypot(X - 7.4 + 0.8 * t, Y + 31.5 - 19.6 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if loop_dist(X, Y) < 1.0 or access_dist(X, Y) < 1.0:
        return 1
    return 0


land = ground_tile(lambda x, y: hill(*plan_of(x, y)) * S, [M['saGrass'], M['saPath']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the carved rock: a fine grid of its height, everything cut into it


def top(u, v):
    """The rock's natural top above the hill: low at its west end, rising east, dropping again at the
    east end; a little crowned across."""
    return 1.5 + 5.6 * sst(-23.1, -5.0, u) - 3.0 * sst(17.3, 25.6, u) - 0.8 * (v / B) ** 2 + 0.2 * math.sin(u / 3.8) * math.cos(v / 2.8)


def tri(x):
    return 4.0 * abs(x - math.floor(x + 0.5)) - 1.0


def carved(u, v):
    """The rock's top with everything cut into it."""
    t = top(u, v)
    h = t
    step = -B + 4.3 + 0.33 * math.sin(u / 2.8) + 0.165 * math.sin(u + 1.0)          # the rock face above the terrace, worn uneven
    if abs(u) < 15.35 and v < step:                                                  # the terrace before the seats
        h = min(h, Z_T)
    for sx in SEATS:
        if abs(u - sx) < 0.58 and step <= v < step + 1.0:
            h = min(h, Z_T + 0.9)
    if -23.1 < u < -4.1:                                                             # the twin channels and their zigzags
        for c in (-0.74, 0.74):
            d = abs(v - c)
            h -= 0.46 * (1.0 - sst(0.21, 0.33, d))
        for side in (-1.0, 1.0):
            d = abs(v - side * (2.06 + 0.41 * tri(u / 1.49)))
            h -= 0.23 * (1.0 - sst(0.115, 0.2, d))
    r = math.hypot(u - CORO[0], v - CORO[1])                                       # the Coro: a dish inside a ring of bench, a ring cut in it
    if r < 4.6:
        h = min(h, t - 0.36 + 0.36 * sst(4.45, 4.6, r))
    if r < 3.8:
        h = min(h, t - 0.8 + 0.44 * sst(3.63, 3.8, r))
        h -= 0.25 * (1.0 - sst(0.1, 0.165, abs(r - 1.4)))
    r = math.hypot(u - BASIN[0], v - BASIN[1])
    if r < BASIN[2]:
        h = min(h, t - 0.5)
    h -= 0.165 * (1.0 - sst(0.08, 0.13, abs(r - BASIN[2] - 0.33)))
    for u0, u1, v0, v1, dep in TANKS:
        if u0 < u < u1 and v0 < v < v1:
            h = min(h, t - dep)
    if u > 17.3:                                                                     # steps cut down the east end
        h = 0.74 * math.floor(h / 0.74)
    return h


def edge(u, v):
    return abs(u / A) ** 3 + abs(v / B) ** 8


STEP = 0.1
NU, NV = round(2 * (A + 2.6) / STEP), round(2 * (B + 1.6) / STEP)
bm = bmesh.new()
grid = []
for i in range(NV + 1):
    v = -B - 1.6 + i * STEP
    row = []
    for j in range(NU + 1):
        u = -A - 2.6 + j * STEP
        f = edge(u, v)
        vert = None
        if f < 1.35:
            e = 1.0 - sst(0.92, 1.08, f)
            X, Y = RX + u, RY + v
            vert = bm.verts.new(PL.p(X, Y, hill(X, Y) + e * carved(u, v) - 0.1 * (1.0 - e)))
        row.append(vert)
    grid.append(row)
for i in range(NV):
    for j in range(NU):
        quad = (grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j])
        if None not in quad:
            fc = bm.faces.new(quad)
            fc.normal_update()
            u, v = -A - 2.6 + (j + 0.5) * STEP, -B - 1.6 + (i + 0.5) * STEP
            fc.material_index = 3
            if abs(fc.normal.z) < 0.55:
                fc.material_index = 1
            elif top(u, v) - carved(u, v) > 0.06:
                fc.material_index = 2
            elif math.sin(u / 2.1 + 0.4) * math.cos(v / 1.5) + 0.6 * math.sin(u / 1.0 - v / 1.15) > 0.8:
                fc.material_index = 0
multi('carvedRock', bm, [M['saLichen'], M['saSide'], M['saCut'], M['saTop']], smooth=False)

# ------------------------------------------------------------------ the temple wall below the terrace, its niches
gz = hill(RX, YF)
zb, nh = gz + 0.5, 2.4                                                               # the niches' sill and height
edges = [RX - 15.5]
for x in NICHES:
    edges += [x - 0.83, x + 0.83]
edges.append(RX + 15.5)
for k in range(len(NICHES) + 1):                                                    # the piers between the niches, slanting in
    xa, xb = edges[2 * k], edges[2 * k + 1]
    ta, tb = xa - 0.21, xb + 0.21
    if k == 0:
        ta = xa
    if k == len(NICHES):
        tb = xb
    K.prism_y('face', YF, YF + 0.83, [(xa, zb), (xb, zb), (tb, zb + nh), (ta, zb + nh)])
K.prism_y('face', YF, YF + 0.83, [(RX - 15.5, gz - 1.0), (RX + 15.5, gz - 1.0), (RX + 15.5, zb), (RX - 15.5, zb)])                     # the sill
K.prism_y('face', YF, YF + 0.83, [(RX - 15.5, zb + nh), (RX + 15.5, zb + nh), (RX + 15.5, gz + Z_T + 0.03), (RX - 15.5, gz + Z_T + 0.03)])  # the lintel
for x in NICHES:
    K.prism_y('niche', YF + 0.69, YF + 0.83, [(x - 0.83, zb), (x + 0.83, zb), (x + 0.62, zb + nh), (x - 0.62, zb + nh)])

# ------------------------------------------------------------------ the kallanka and the houses: ruined fieldstone walls


def ruin_wall(x0, y0, x1, y1, t, h0, h1, k, gaps=()):
    """A ruined fieldstone wall along x or y from (x0, y0) to (x1, y1), t thick, its broken top between h0
    and h1 above the ground; gaps are doorways 1.6 m wide (their middles, measured along the wall)."""
    L = abs(x1 - x0) + abs(y1 - y0)
    n = round(L / 1.0)
    for j in range(n):
        mid = (j + 0.5) * L / n
        door = False
        for g in gaps:
            door = door or abs(mid - g) < 0.8
        if door:
            continue
        xa, ya = x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n
        xb, yb = x0 + (x1 - x0) * (j + 1) / n, y0 + (y1 - y0) * (j + 1) / n
        g = hill(0.5 * (xa + xb), 0.5 * (ya + yb))
        h = h0 + (h1 - h0) * (0.5 + 0.35 * math.sin(0.9 * j + k) + 0.15 * math.sin(2.7 * j + 2 * k))
        K.box('inca', min(xa, xb) - 0.5 * t, min(ya, yb) - 0.5 * t, max(xa, xb) + 0.5 * t, max(ya, yb) + 0.5 * t, g - 0.6, g + h)


kx0, ky0, kx1, ky1 = KALLANKA
ruin_wall(kx0 + 0.45, ky1 - 0.45, kx1 - 0.45, ky1 - 0.45, 0.9, 1.5, 2.7, 1, gaps=(1.8, 4.7, 7.6, 10.5, 13.4, 16.3))   # doorways to the plaza
ruin_wall(kx0 + 0.45, ky0 + 0.45, kx1 - 0.45, ky0 + 0.45, 0.9, 0.5, 1.4, 2)
ruin_wall(kx0 + 0.45, ky0 + 0.45, kx0 + 0.45, ky1 - 0.45, 0.9, 0.9, 2.1, 3)
ruin_wall(kx1 - 0.45, ky0 + 0.45, kx1 - 0.45, ky1 - 0.45, 0.9, 0.9, 2.1, 4)
for k, (x0, y0, x1, y1) in enumerate(HOUSES):
    ruin_wall(x0, y1, x1, y1, 0.8, 0.6, 1.4, 5 + k, gaps=(3.0,))
    ruin_wall(x0, y0, x1, y0, 0.8, 0.4, 1.0, 7 + k)
    ruin_wall(x0, y0, x0, y1, 0.8, 0.5, 1.2, 9 + k)
    ruin_wall(x1, y0, x1, y1, 0.8, 0.5, 1.2, 11 + k)

# ------------------------------------------------------------------ trees, shrubs, stones, the signboard, visitors
for k, (x, y) in enumerate(TREES):
    p = PL.p(x, y, hill(x, y))
    tree(f'tree{k}', p.x, p.y, h=rng.uniform(9.0, 10.5) * S, r=rng.uniform(3.3, 3.8) * S, mat='saLeaf', z=p.z)
z = hill(*SIGN)
for dx in (-0.5, 0.5):
    bar(f'signPost{dx}', M['saSign'], PL.p(SIGN[0] + dx, SIGN[1], z - 0.2), PL.p(SIGN[0] + dx, SIGN[1], z + 1.0), 0.1 * S)
K.box('sign', SIGN[0] - 0.7, SIGN[1] - 0.06, SIGN[0] + 0.7, SIGN[1] + 0.06, z + 0.75, z + 1.55)
K.box('board', SIGN[0] - 0.6, SIGN[1] - 0.08, SIGN[0] + 0.6, SIGN[1] - 0.06, z + 0.85, z + 1.45)


def open_ground(X, Y, m):
    """Whether (X, Y) is open hillside, m metres clear of the rock, the paths, the ruins, the trees, the
    visitors and the edge."""
    clear = PL.r(X, Y) < PL.reach - 1.0 and edge(X - RX, Y - RY) > 1.5 and loop_dist(X, Y) > 1.1 + m and access_dist(X, Y) > 1.1 + m
    clear = clear and not (KALLANKA[0] - m < X < KALLANKA[2] + m and KALLANKA[1] - m < Y < KALLANKA[3] + m)
    for hx0, hy0, hx1, hy1 in HOUSES:
        clear = clear and not (hx0 - m < X < hx1 + m and hy0 - m < Y < hy1 + m)
    for tx, ty in TREES:
        clear = clear and math.hypot(X - tx, Y - ty) > 1.6 + m
    for px, py in SPOTS_XY:
        clear = clear and math.hypot(X - px, Y - py) > 0.6 + m
    return clear and math.hypot(X - SIGN[0], Y - SIGN[1]) > 0.9 + m


def scatter(n, m):
    """n spots on open hillside, m metres clear."""
    spots = []
    while len(spots) < n:
        X, Y = rng.uniform(-30.0, 30.0), rng.uniform(-30.0, 30.0)
        if open_ground(X, Y, m):
            spots.append((X, Y))
    return spots


for X, Y in scatter(60, 0.5):                                                         # shrubs
    r = rng.uniform(0.6, 1.1)
    K.blob('shrub', X, Y, hill(X, Y) + 0.45 * r, r, 0.75)
    K.blob('shrub', X + 0.6 * r, Y - 0.3 * r, hill(X, Y) + 0.3 * r, 0.7 * r, 0.75)
for X, Y in scatter(90, 0.2):                                                         # tufts of rough grass
    r = rng.uniform(0.3, 0.5)
    K.blob('tuft', X, Y, hill(X, Y) + 0.4 * r, r, 1.1)
for X, Y in scatter(25, 0.2):                                                         # fallen sandstone
    r = rng.uniform(0.4, 0.9)
    K.blob('stone', X, Y, hill(X, Y) + 0.15 * r, r, 0.55)
K.people([(x, y, hill(x, y)) for x, y in SPOTS_XY], PL.people_scale(), seed=876451)
K.build({'face': M['saFace'], 'niche': M['saNiche'], 'inca': M['saInca'], 'sign': M['saSign'], 'board': M['saBoard'],
         'shrub': M['saShrub'], 'tuft': M['saTuft'], 'stone': M['saSide']})

# turned a little so the niche wall looks to the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('samaipata')

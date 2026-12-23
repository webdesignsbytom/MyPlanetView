# Providence Island in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres, after the
# toon: the low island in the Mesurado River at Monrovia, Liberia, where the settlers landed in 1822.
# The island fills the middle of the tile, a sandy beach all round it, its lawn crossed by concrete
# walks with lamps. At its west end the white obelisk of the monument on its stepped base; by the walk
# the tall flagpole with the Liberian flag flying, its stripes and its blue canton with the white star;
# on the east side the semicircular amphitheatre, its concrete tiers rising away from a low stage,
# people sitting on them. Coconut palms lean over the walks, round shade trees stand in clumps
# (scenery.py's wood). From the island's east end the bridge climbs on its piers over the channel to the
# far shore, cars and people on it. Across the back, Monrovia's waterfront: a walled quay and a street
# along it, then two rows of concrete houses and shops in pale paint, flat-roofed or under grey zinc,
# awnings over the shopfronts, cars and people in the street. Dugout canoes with paddlers on the river,
# one tied at the little jetty. The river runs off the tile at both sides and the front, its edge a
# flat matte section down to the wooden band; the far shore's ground comes down to the turf top.
# Run: blender -b --factory-startup -P providence-island.py -- providence-island-1024.png 1024 providence-island.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import hq
import scenery
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.02, origin=(0.0, 0.0))
S = PL.S
W = -0.6                                                          # the river's surface
BED = -3.0                                                        # its bed
IX, IY, IA, IB = -6.0, -14.0, 52.0, 28.0                          # the island: its centre, half its length and width
LAND = 1.8                                                        # the far shore's ground
rng = random.Random(1822)

# ------------------------------------------------------------------ materials
RIVER = '#4e7d72'
M['pvWater'] = material('pvWater', RIVER, 0.1, vary='#5b8d80', vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)
M['pvWaterSide'] = material('pvWaterSide', '#42695f', 0.75)
M['pvBed'] = material('pvBed', '#5a5040', 0.9, vary='#4c4436', vary_scale=30.0)
M['pvSand'] = material('pvSand', '#d9c69c', 0.95, vary='#cbb68b', vary_scale=0.3 / S, bump=0.15, bump_scale=2.0 / S)
M['pvPave'] = material('pvPave', '#c4bfb3', 0.85, vary='#b8b2a5', vary_scale=0.2 / S)
M['pvConcrete'] = cavity(material('pvConcrete', '#bdb8ac', 0.85, vary='#aea99d', vary_scale=0.15 / S), 0.8 * S, 0.55)
M['pvWhite'] = cavity(material('pvWhite', '#efece4', 0.6, vary='#e4e0d6', vary_scale=0.3 / S), 0.6 * S, 0.6)
M['pvPole'] = material('pvPole', '#d8d8d4', 0.35, metallic=0.6)
M['pvFlagRed'] = material('pvFlagRed', '#b8323a', 0.8)
M['pvFlagWhite'] = material('pvFlagWhite', '#f2f0ea', 0.8)
M['pvFlagBlue'] = material('pvFlagBlue', '#1f3a78', 0.8)
M['pvTrunk'] = material('pvTrunk', '#7d6a52', 0.9, vary='#6c5b46', vary_scale=3.0 / S, bump=0.4, bump_scale=6.0 / S)
M['pvFrond'] = material('pvFrond', '#4f8034', 0.8, vary='#5d8f3d', vary_scale=0.5 / S)
M['pvFrondDry'] = material('pvFrondDry', '#a58e55', 0.85)
M['pvNut'] = material('pvNut', '#6e5c2c', 0.7)
M['pvTimber'] = material('pvTimber', '#7a6048', 0.85, vary='#6a523c', vary_scale=1.0 / S)
M['pvCanoe'] = material('pvCanoe', '#5f4430', 0.8, vary='#523a28', vary_scale=1.0 / S)
M['pvAsphalt'] = material('pvAsphalt', '#55575a', 0.9, vary='#4d4f52', vary_scale=0.2 / S)
M['pvZinc'] = material('pvZinc', '#8d9397', 0.5, metallic=0.4, vary='#7f8589', vary_scale=0.4 / S)
M['pvRoof'] = material('pvRoof', '#a7a399', 0.9)
M['pvTrim'] = material('pvTrim', '#f2efe8', 0.7)
M['pvGlass'] = material('pvGlass', '#3c4e59', 0.2)
M['pvDoor'] = material('pvDoor', '#4a3b2e', 0.8)
M['pvIron'] = material('pvIron', '#3a3a3a', 0.6)
M['pvLampGlass'] = material('pvLampGlass', '#f3edd2', 0.4)
WALLS = (('wallA', '#e9dfc4'), ('wallB', '#e3d28c'), ('wallC', '#bdd3dc'), ('wallD', '#cfdfbf'), ('wallE', '#dcd5ca'), ('wallF', '#d8b98c'))
for role, colour in WALLS:
    M['pv' + role] = cavity(material('pv' + role, colour, 0.85, vary='#d2cbbf', vary_scale=0.2 / S), 0.6 * S, 0.6)
CARS = (('carA', '#e9e9e6'), ('carB', '#2f5d8a'), ('carC', '#d9b43c'), ('carD', '#3a3a3c'))
for role, colour in CARS:
    M['pv' + role] = material('pv' + role, colour, 0.35, coat=0.4)


# ------------------------------------------------------------------ the ground: the island, the river's bed, the far shore
def isle_rho(X, Y):
    """How far out from the island's middle, 1 at about its waterline; its outline wavering."""
    a = math.atan2((Y - IY) / IB, (X - IX) / IA)
    wave = 1.0 + 0.05 * mnoise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, 2.0))) + 0.02 * mnoise.noise(Vector((math.cos(a) * 5.0, math.sin(a) * 5.0, 3.0)))
    return math.hypot((X - IX) / IA, (Y - IY) / IB) / wave


def quay(X):
    """Where the far shore meets the river, slanting a little across the back."""
    return 36.0 - 0.1 * X + 1.2 * mnoise.noise(Vector((X / 18.0, 0.0, 4.0)))


QUAY = (-46.0, 34.0)                                              # the walled stretch of the far shore


def walled(X):
    return sst(QUAY[0] - 4.0, QUAY[0], X) * sst(QUAY[1] + 4.0, QUAY[1], X)


def H(X, Y):
    rho = isle_rho(X, Y)
    isle = BED + 4.2 * sst(1.22, 0.86, rho) + 0.25 * mnoise.noise(Vector((X / 9.0, Y / 9.0, 5.0))) * sst(0.9, 0.6, rho)
    q = quay(X)
    w = 2.5 - 2.0 * walled(X)                                     # the bank's width: steep behind the quay wall
    shore = BED + (LAND - BED) * sst(q - w, q + 0.6 * w, Y) + 0.1 * mnoise.noise(Vector((X / 7.0, Y / 7.0, 6.0)))
    return max(isle, shore, BED + 0.3 * mnoise.noise(Vector((X / 12.0, Y / 12.0, 7.0))))


def level(x, y):
    return H(x / S, y / S) * S


def seg_d(X, Y, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = min(1.0, max(0.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(X - ax - t * dx, Y - ay - t * dy)


A, B = (36.0, -2.0), (56.0, 40.0)                                 # the bridge, from the island to the far shore
OBELISK, FLAG, AMPHI = (-30.0, -14.0), (-12.0, -6.0), (18.0, -20.0)
STAGE = (16.4, -22.6)
WALKS = (((36.0, -2.0), (14.0, 0.0)), ((14.0, 0.0), FLAG), (FLAG, OBELISK), (FLAG, (-6.0, -24.0)), ((-6.0, -24.0), (-6.0, -41.0)),
         ((-6.0, -24.0), (10.0, -27.0)))
PLAZAS = ((OBELISK, 8.0), (FLAG, 4.5), (STAGE, 6.0))


def walk_d(X, Y):
    return min(seg_d(X, Y, a, b) for a, b in WALKS)


def paved(X, Y):
    """On a walk, a plaza, or the far shore's two streets."""
    q = quay(X)
    if q + 0.5 < Y < q + 6.0 or q + 20.0 < Y < q + 24.0:
        return True
    return walk_d(X, Y) < 1.6 or any(math.hypot(X - px, Y - py) < r for (px, py), r in PLAZAS)


class Riverside(Land):
    """scenery.py's ground under the river: its bed, the island's beach, the walks and the streets;
    scenery's grass elsewhere; at the rim, water's colour under the river and grass on the far shore."""

    def pick(self, z, nzv, x, y):
        Z = z / S
        if math.hypot(x, y) > PLINTH_R - 0.05:
            if Z < W + 0.2:
                return SIDE
            return Land.pick(self, z, nzv, x, y)
        X, Y = x / S, y / S
        if Z < W - 0.15:
            return RIVERBED
        if paved(X, Y) and Z > 0.9:
            return PAVE
        if Z < 0.7:
            return SAND
        return Land.pick(self, z, nzv, x, y)


land = Riverside(base=level, grass=('#6f9a43', '#79a34a'))
SIDE, RIVERBED, SAND, PAVE = [land.mat(M[k]) for k in ('pvWaterSide', 'pvBed', 'pvSand', 'pvPave')]
land.build()


# ------------------------------------------------------------------ the river: level, under the banks, cut clean at the tile's edge
def river():
    R_EDGE = PLINTH_R - 0.005
    NR, NS = 200, 640
    lv = W * S
    cut = scenery._water_cut('pvWaterCut', RIVER, lv, -hq.TURF + 0.002)   # down to the wooden band: water stays water
    V, F, idx, vid = [], [], [], {}

    def vert(i, j):
        key = (i, j % NS)
        if key not in vid:
            r, a = R_EDGE * i / NR, 2 * math.pi * key[1] / NS
            vid[key] = len(V)
            V.append((r * math.cos(a), r * math.sin(a), G + lv))
        return vid[key]

    def wet(r, a):
        return level(r * math.cos(a), r * math.sin(a)) < lv + 0.3 * S
    edge = []
    for i in range(1, NR):
        r = R_EDGE * (i + 0.5) / NR
        for j in range(NS):
            if wet(r, 2 * math.pi * (j + 0.5) / NS):
                F.append((vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)))
                idx.append(0)
                if i == NR - 1:
                    edge.append(j)
    for j in edge:
        a0, a1 = 2 * math.pi * j / NS, 2 * math.pi * (j + 1) / NS
        b0 = len(V)
        V.extend(((R_EDGE * math.cos(a0), R_EDGE * math.sin(a0), G - hq.TURF + 0.002), (R_EDGE * math.cos(a1), R_EDGE * math.sin(a1), G - hq.TURF + 0.002)))
        F.append((vert(NR, j), b0, b0 + 1, vert(NR, j + 1)))
        idx.append(1)
    scenery._mesh('pvRiver', V, F, [M['pvWater'], cut], idx, smooth=False)


river()
K = Kit(PL)


def ground(X, Y):
    return H(X, Y)


# ------------------------------------------------------------------ the monument: the white obelisk on its stepped base
ox, oy = OBELISK
g = ground(ox, oy)
for k, (half, rise) in enumerate(((4.2, 0.6), (3.3, 0.6), (2.4, 0.7))):
    z0 = g - 0.3 + 0.6 * k
    K.box('white', ox - half, oy - half, ox + half, oy + half, z0, z0 + rise + 0.3)
ob = K.bm('white')
zb, zt, za = g + 2.0, g + 15.5, g + 17.0
corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
low = [ob.verts.new(PL.p(ox + 1.1 * u, oy + 1.1 * v, zb)) for u, v in corners]
high = [ob.verts.new(PL.p(ox + 0.72 * u, oy + 0.72 * v, zt)) for u, v in corners]
apex = ob.verts.new(PL.p(ox, oy, za))
ob.faces.new(list(reversed(low)))
for k in range(4):
    j = (k + 1) % 4
    ob.faces.new((low[k], low[j], high[j], high[k]))
    ob.faces.new((high[k], high[j], apex))

# ------------------------------------------------------------------ the flagpole and the Liberian flag, flying east
fx, fy = FLAG
g = ground(fx, fy)
K.box('white', fx - 1.4, fy - 1.4, fx + 1.4, fy + 1.4, g - 0.3, g + 0.6)
tube('pvPoleShaft', M['pvPole'], [PL.p(fx, fy, g + 0.5), PL.p(fx, fy, g + 17.0)], 0.13 * S)
K.blob('pole', fx, fy, g + 17.15, 0.25)
FL, FH, NU = 5.2, 2.8, 14                                          # the flag's fly and hoist, drawn large to read
flag = bmesh.new()


def cloth(u, v):
    """A point on the flag, u along its fly, v up its hoist, rippling more towards the fly."""
    t = u / FL
    return PL.p(fx + 0.15 + u, fy + 0.35 * t * math.sin(2 * math.pi * (1.3 * t - 0.1 * v / FH)), g + 16.6 - FH + v)


grid = [[flag.verts.new(cloth(FL * i / NU, FH * j / 10)) for j in range(11)] for i in range(NU + 1)]
for i in range(NU):
    for j in range(10):
        f = flag.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
        f.material_index = (j // 2) % 2                           # five stripes, red and white
        if i < 6 and j >= 6:
            f.material_index = 2                                  # the blue canton
star = []
cx, cv = FL * 3 / NU, FH * 0.8                                    # the canton's middle
for k in range(10):
    a = math.pi / 2 + k * math.pi / 5
    rr = 0.42 * (1.0 - 0.6 * (k % 2))
    p = cloth(cx + rr * math.cos(a), cv + rr * math.sin(a))
    star.append(flag.verts.new(p - Vector((0.0, 0.06 * S, 0.0))))
f = flag.faces.new(star)
f.material_index = 1
multi('flag', flag, [M['pvFlagRed'], M['pvFlagWhite'], M['pvFlagBlue']], smooth=True)

# ------------------------------------------------------------------ the amphitheatre: concrete tiers rising away from the stage
ax, ay = AMPHI
A0, A1 = math.radians(-32.0), math.radians(148.0)                 # the tiers' half ring, behind the stage as seen
g = ground(ax, ay)


def sector(role, r0, r1, a0, a1, z0, z1, n=24):
    out = [(ax + r1 * math.cos(a0 + (a1 - a0) * k / n), ay + r1 * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inn = [(ax + r0 * math.cos(a1 - (a1 - a0) * k / n), ay + r0 * math.sin(a1 - (a1 - a0) * k / n)) for k in range(n + 1)]
    K.solid(role, out + inn, z0, z1)


seats = []
for i in range(7):
    r0 = 5.5 + 1.3 * i
    top = g + 0.5 * (i + 1)
    sector('concrete', r0, r0 + 1.3, A0, A1, g - 0.6, top)
    if i < 6:
        for _ in range(2):
            b = rng.uniform(A0 + 0.2, A1 - 0.2)
            seats.append((ax + (r0 + 0.65) * math.cos(b), ay + (r0 + 0.65) * math.sin(b), top))
sector('white', 5.5 + 1.3 * 7, 5.5 + 1.3 * 7 + 0.35, A0, A1, g + 3.4, g + 4.4)   # a low wall round the top walk
K.solid('concrete', [(ax + 4.5 * math.cos(A1 + math.pi * k / 24), ay + 4.5 * math.sin(A1 + math.pi * k / 24)) for k in range(25)], g - 0.4, g + 0.9)   # the stage
K.box('white', STAGE[0] - 0.2, STAGE[1] - 0.2, STAGE[0] + 0.2, STAGE[1] + 0.2, g + 0.9, g + 1.9)   # a lectern

# ------------------------------------------------------------------ the bridge on its piers, from the island over the channel
ux, uy = B[0] - A[0], B[1] - A[1]
LB = math.hypot(ux, uy)
ux, uy = ux / LB, uy / LB
sx, sy = -uy, ux                                                  # across the bridge


def deck(t):
    """The bridge's road at t along it: rising from the island, over the channel, down onto the shore."""
    return A[0] + ux * LB * t, A[1] + uy * LB * t, 1.8 + 0.6 * t + 3.4 * math.sin(math.pi * t)


NB = 28
bm = K.bm('concrete')
rings = []
for i in range(NB + 1):
    x, y, z = deck(i / NB)
    rings.append([bm.verts.new(PL.p(x + sx * o, y + sy * o, z + dz)) for o, dz in
                  ((-4.6, -0.9), (4.6, -0.9), (4.6, 1.0), (4.2, 1.0), (4.2, 0.0), (-4.2, 0.0), (-4.2, 1.0), (-4.6, 1.0))])
for i in range(NB):
    for j in range(8):
        k = (j + 1) % 8
        bm.faces.new((rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]))
bm.faces.new(list(reversed(rings[0])))
bm.faces.new(rings[-1])
road = K.bm('asphalt')
strip = []
for i in range(NB + 1):
    x, y, z = deck(i / NB)
    strip.append([road.verts.new(PL.p(x + sx * o, y + sy * o, z + 0.05)) for o in (-3.2, 3.2)])
for i in range(NB):
    road.faces.new((strip[i][0], strip[i][1], strip[i + 1][1], strip[i + 1][0]))
for i in range(2, NB - 1, 4):                                     # piers where the river runs under it
    x, y, z = deck(i / NB)
    if ground(x, y) < W + 0.3:
        for o in (-2.6, 2.6):
            K.turned_box('concrete', x + sx * o, y + sy * o, 1.2, 1.2, BED, z - 0.85, math.atan2(uy, ux))
        K.turned_box('concrete', x, y, 1.6, 7.2, z - 1.6, z - 0.85, math.atan2(uy, ux))
lamps = []
for i in (4, 12, 20):
    for o in (-4.4, 4.4):
        x, y, z = deck(i / NB)
        lamps.append((x + sx * o, y + sy * o, z + 1.0))
bridge_cars = []
for t, o, role in ((0.3, -1.6, 'carB'), (0.62, 1.6, 'carA'), (0.8, -1.6, 'carC')):
    x, y, z = deck(t)
    bridge_cars.append((x + sx * o, y + sy * o, z, math.atan2(uy, ux), role))

# ------------------------------------------------------------------ the walks' lamps, the jetty and its canoe
for a, b in WALKS:
    n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 11.0)
    for k in range(1, n + 1):
        t = k / (n + 1)
        x, y = a[0] + (b[0] - a[0]) * t + 2.0, a[1] + (b[1] - a[1]) * t
        lamps.append((x, y, ground(x, y)))
for x, y, z in lamps:
    K.box('iron', x - 0.09, y - 0.09, x + 0.09, y + 0.09, z - 0.2, z + 4.4)
    K.blob('lampGlass', x, y, z + 4.65, 0.32, 1.2)
K.box('timber', -7.3, -51.0, -4.7, -40.0, 0.15, 0.45)
for y in (-50.5, -47.0, -43.5):
    for x in (-7.1, -4.9):
        K.box('timber', x - 0.18, y - 0.18, x + 0.18, y + 0.18, BED, 0.6)


def canoe(x, y, a, L):
    """A dugout: a long hull, pointed at both ends, round-bottomed, sitting low in the water."""
    bm = K.bm('canoe')
    c, s = math.cos(a), math.sin(a)
    rows = []
    for i in range(11):
        t = i / 10
        u = (t - 0.5) * L
        w = 0.6 * math.sin(math.pi * t) ** 0.7 + 0.03
        d = 0.5 * math.sin(math.pi * t) ** 0.5 + 0.05
        row = []
        for k in range(7):
            b = math.pi * k / 6
            v, dz = -math.cos(b) * w, -math.sin(b) * d
            row.append(bm.verts.new(PL.p(x + c * u - s * v, y + s * u + c * v, W + 0.2 + dz)))
        rows.append(row)
    for i in range(10):
        for k in range(6):
            bm.faces.new((rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]))
        bm.faces.new((rows[i][6], rows[i + 1][6], rows[i + 1][0], rows[i][0]))


paddlers = []
for x, y, a, L, crew in ((-10.0, -48.5, 1.45, 7.0, 0), (-30.0, -54.0, 0.35, 8.5, 2), (24.0, -50.0, 2.9, 8.0, 2), (-42.0, 24.0, 0.1, 7.5, 1)):
    canoe(x, y, a, L)
    for k in range(crew):
        u = (k - 0.5 * (crew - 1)) * 2.4
        paddlers.append((x + math.cos(a) * u, y + math.sin(a) * u, W - 0.1))

# ------------------------------------------------------------------ the far shore: the quay, its streets, Monrovia's houses and shops
outline = [(X, quay(X) - 0.3) for X in range(int(QUAY[0]), int(QUAY[1]) + 1, 4)]
outline += [(X, quay(X) + 1.2) for X in range(int(QUAY[1]), int(QUAY[0]) - 1, -4)]
K.solid('concrete', outline, BED, LAND + 0.3)
buildings = []
shop_spots = []
for row, depth in ((7.0, 11.0), (25.0, 12.0)):
    X = -74.0
    while X < 74.0:
        w = rng.uniform(9.0, 12.5)
        x0, x1 = X, X + w
        y0 = quay(X + w / 2) + row
        y1 = y0 + depth * rng.uniform(0.85, 1.0)
        X = x1 + rng.uniform(1.5, 3.5)
        inside = all(PL.r(cx, cy) < PL.reach - 3.0 for cx, cy in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))
        if inside and seg_d((x0 + x1) / 2, (y0 + y1) / 2, A, (B[0] + ux * 8.0, B[1] + uy * 8.0)) > 4.0 + w / 2:
            wall, _ = rng.choice(WALLS)
            buildings.append((x0, y0, x1, y1, rng.randint(2, 5), wall, rng.random() < 0.5, rng.random() < 0.5))
for x0, y0, x1, y1, floors, wall, zinc, awning in buildings:
    top = LAND + 3.2 * floors
    K.box(wall, x0, y0, x1, y1, LAND - 0.3, top)
    n = int((x1 - x0) / 2.8)
    for f in range(floors):
        z = LAND + 1.0 + 3.2 * f
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.5) / n
            if f == 0:
                K.opening('door', x, y0, LAND, 1.8, 2.5, 0.0, -1.0, 'rect', 0.3)
            else:
                K.window(x, y0, z, 1.2, 1.5, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=False, depth=0.25)
        m = int((y1 - y0) / 3.0)
        for k in range(m):
            K.window(x0, y0 + (y1 - y0) * (k + 0.5) / m, z, 1.1, 1.4, -1.0, 0.0, 'rect', frame='trim', glass='glass', sill=True, bars=False, depth=0.25)
    if zinc:
        K.hip('zinc', x0, y0, x1, y1, top, 1.8, over=0.5)
    else:
        K.band('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], top - 0.2, top + 0.7, 0.2)
        K.box('roof', x0 + 0.1, y0 + 0.1, x1 - 0.1, y1 - 0.1, top - 0.3, top + 0.05)
    if awning:
        K.box('zinc', x0, y0 - 2.2, x1, y0 - 0.1, LAND + 3.0, LAND + 3.2)
        for x in (x0 + 0.3, x1 - 0.3):
            K.box('iron', x - 0.08, y0 - 2.1, x + 0.08, y0 - 1.9, LAND, LAND + 3.0)
    shop_spots.append(((x0 + x1) / 2 + rng.uniform(-2.0, 2.0), y0 - rng.uniform(1.0, 3.5)))
street_cars = []
for X, role in ((-50.0, 'carA'), (-28.0, 'carD'), (-6.0, 'carB'), (12.0, 'carC'), (30.0, 'carA'), (-60.0, 'carC')):
    street_cars.append((X, quay(X) + 3.4, LAND, 0.0, role))
for x, y, z, a, role in street_cars + bridge_cars:
    if PL.r(x, y) < PL.reach - 4.0:
        K.turned_box(role, x, y, 4.2, 1.8, z + 0.25, z + 1.15, a)
        K.turned_box('glass', x - 0.3 * math.cos(a), y - 0.3 * math.sin(a), 2.3, 1.6, z + 1.1, z + 1.65, a)

# ------------------------------------------------------------------ coconut palms leaning over the walks
NUTS = []
FRONDS, DRY = bmesh.new(), bmesh.new()


def frond(bm, base, a, L, lift, droop):
    """A coconut frond: its midrib arching out and down from the crown, leaflets along both sides
    hanging down in a V."""
    ca, sa = math.cos(a), math.sin(a)
    prev = None
    for i in range(13):
        t = i / 12
        p = base + Vector((ca * L * t, sa * L * t, L * (lift * t - droop * t * t)))
        w = 0.55 * math.sin(math.pi * min(1.0, t * 1.15)) + 0.05
        left = p + Vector((-sa * w, ca * w, -0.35 * w))
        right = p + Vector((sa * w, -ca * w, -0.35 * w))
        cur = [bm.verts.new(PL.p(*q)) for q in (left, p, right)]
        if prev:
            bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            bm.faces.new((prev[1], prev[2], cur[2], cur[1]))
        prev = cur


def palm(name, x, y, h, lean, la, seed):
    """A coconut palm: its trunk curving as it rises, its crown of arching fronds, a couple of dry ones
    hanging, and its cluster of nuts."""
    pr = random.Random(seed)
    z = ground(x, y)
    pts = [Vector((x + math.cos(la) * lean * t * t, y + math.sin(la) * lean * t * t, z - 0.3 + h * t)) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    tube(name + 'Trunk', M['pvTrunk'], [PL.p(*p) for p in pts], 0.2 * S)
    top = pts[-1]
    for k in range(13):
        a = 2 * math.pi * k / 13 + pr.uniform(-0.15, 0.15)
        frond(FRONDS, top, a, pr.uniform(3.2, 4.0), pr.uniform(0.25, 0.75), pr.uniform(0.75, 1.0))
    for _ in range(2):
        frond(DRY, top - Vector((0, 0, 0.3)), pr.uniform(0, 2 * math.pi), 2.6, -0.6, 0.3)
    for k in range(5):
        a = 2 * math.pi * k / 5
        NUTS.append((PL.p(top.x + 0.26 * math.cos(a), top.y + 0.26 * math.sin(a), top.z - 0.4), 0.16 * S, 1.0))


PALMS = ((-44.0, -16.0), (-37.0, -28.0), (-21.0, -33.0), (2.0, -35.0), (27.0, -33.0), (36.0, -16.0), (-24.0, 2.0), (0.0, 6.0),
         (26.0, 4.0), (-48.0, -4.0))
for k, (x, y) in enumerate(PALMS):
    out = math.atan2(y - IY, x - IX)                              # leaning out over the water
    palm(f'palm{k}', x, y, rng.uniform(9.0, 12.5), rng.uniform(1.0, 2.2), out + rng.uniform(-0.4, 0.4), 300 + k)
finish('fronds', FRONDS, M['pvFrond'], smooth_all=True)
finish('dryFronds', DRY, M['pvFrondDry'], smooth_all=True)
blob_cloud('nuts', M['pvNut'], NUTS, subdivisions=2)


# ------------------------------------------------------------------ shade trees in clumps on the island and in the town's yards (scenery.py's wood)
def isle(x, y):
    """scenery's wood mask for the island's lawn, back from the beach."""
    return (0.86 - isle_rho(x / S, y / S)) / 0.3


def town(x, y):
    """scenery's wood mask for the yards behind the waterfront."""
    X, Y = x / S, y / S
    return min(Y - quay(X) - 8.0, 40.0) / 12.0


def keep_clear(x, y, r):
    """Off the walks, the plazas, the monuments, the amphitheatre, the bridge, the palms and the houses."""
    X, Y = x / S, y / S
    m = r / S
    if walk_d(X, Y) < 2.0 + m or any(math.hypot(X - px, Y - py) < rr + 2.0 + m for (px, py), rr in PLAZAS):
        return True
    if math.hypot(X - AMPHI[0], Y - AMPHI[1]) < 16.5 + m or seg_d(X, Y, A, B) < 6.0 + m:
        return True
    if any(math.hypot(X - px, Y - py) < 3.0 + m for px, py in PALMS):
        return True
    return any(x0 - 1.5 - m < X < x1 + 1.5 + m and y0 - 3.0 - m < Y < y1 + 1.5 + m for x0, y0, x1, y1, *_ in buildings)


wood(land, isle, kind='broadleaf', size=0.07, density=1.4, cap=30, seed=61, colours=('#3f6b2b', '#4b7a31', '#355d27'), avoid=keep_clear)
wood(land, town, kind='broadleaf', size=0.065, density=1.2, cap=24, seed=62, colours=('#3f6b2b', '#4b7a31', '#355d27'), avoid=keep_clear)

# ------------------------------------------------------------------ people: on the walks, the tiers and the stage, the bridge, the street, the canoes
pr = random.Random(1823)
walkers = []
for a, b in WALKS:
    for _ in range(3):
        t = pr.uniform(0.1, 0.9)
        x, y = a[0] + (b[0] - a[0]) * t + pr.uniform(-0.8, 0.8), a[1] + (b[1] - a[1]) * t + pr.uniform(-0.8, 0.8)
        walkers.append((x, y, ground(x, y)))
for (px, py), r in PLAZAS:
    for _ in range(2):
        b = pr.uniform(0.0, 2 * math.pi)
        x, y = px + 0.6 * r * math.cos(b), py + 0.6 * r * math.sin(b)
        walkers.append((x, y, ground(x, y) + 0.4))
on_bridge = []
for t in (0.15, 0.45, 0.7, 0.9):
    x, y, z = deck(t)
    on_bridge.append((x + sx * 3.7, y + sy * 3.7, z))
in_town = [(x, y, LAND) for x, y in shop_spots] + [(X, quay(X) + 1.6, LAND) for X in (-40.0, -18.0, 4.0, 22.0)]
K.people(walkers + seats + on_bridge + in_town + paddlers, PL.people_scale(exaggerate=1.5), seed=1824)

# ------------------------------------------------------------------ finish
ROLES = {'white': 'pvWhite', 'pole': 'pvPole', 'concrete': 'pvConcrete', 'asphalt': 'pvAsphalt', 'iron': 'pvIron', 'lampGlass': 'pvLampGlass',
         'timber': 'pvTimber', 'canoe': 'pvCanoe', 'zinc': 'pvZinc', 'roof': 'pvRoof', 'trim': 'pvTrim', 'glass': 'pvGlass', 'door': 'pvDoor'}
ROLES.update({role: 'pv' + role for role, _ in WALLS + CARS})
K.build({role: M[name] for role, name in ROLES.items()}, name='pv')

render('providence-island')

# San Gimignano in the high-quality look (hq.py), laid out in metres: the Tuscan hill town of towers on
# the top of its hill, its walls round the brow with the gates at either end; inside, the close-packed
# stone and brick houses under red tiled roofs, the Piazza della Cisterna with its well and the Piazza
# del Duomo with the Collegiata up its steps and the crenellated Palazzo Comunale; and over them the
# thirteen tall square towers of the old families, the Torre Grossa the tallest with its belfry; on the
# slopes below the vineyards in rows, olive groves, wheat and meadow, the road winding up between
# cypresses, and people.
# Run: blender -b --factory-startup -P san-gimignano.py -- san-gimignano-1024.png 1024 san-gimignano.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2316)
M['sgTower'] = [material(f'sgTower{i}', c, 0.85, vary=v, vary_scale=60, bump=0.4, bump_scale=500) for i, (c, v) in
                enumerate((('#c2b195', '#b3a285'), ('#b8a27f', '#a89270'), ('#a88a6a', '#98795b')))]
M['sgHouse'] = [material(f'sgHouse{i}', c, 0.85, vary=v, vary_scale=50, bump=0.3, bump_scale=400) for i, (c, v) in
                enumerate((('#cdbb9c', '#bfad8e'), ('#b98b67', '#aa7d5a'), ('#c9a77a', '#ba986b'), ('#d6c6aa', '#c8b89b')))]
M['sgRoof'] = banded(material('sgRoof', '#b5643f', 0.8, vary='#a4573a', vary_scale=40), 'Z', 60.0, 0.4)
M['sgPaving'] = material('sgPaving', '#b8a58a', 0.88, vary='#ab987c', vary_scale=60, bump=0.3, bump_scale=300)
M['sgVines'] = striped('sgVines', ['#5f8a33', '#8a7350'], 'X', 9.0, rough=0.85)
M['sgOlive'] = material('sgOliveGround', '#a39c6c', 0.9, vary='#968f60', vary_scale=40)
M['sgMeadow'] = material('sgMeadow', '#8fb14e', 0.88, vary='#9dbb5a', vary_scale=24)
M['sgWheat'] = material('sgWheat', '#d8c07a', 0.9, vary='#ccb36c', vary_scale=30, bump=0.2, bump_scale=300)
M['sgRoad'] = material('sgRoad', '#cbbd9e', 0.9, vary='#bfb091', vary_scale=40)
M['sgOliveTree'] = material('sgOliveTree', '#7f8c5c', 0.85, vary='#8c9a68', vary_scale=40, bump=0.3, bump_scale=300)
M['sgCypress'] = material('sgCypress', '#2f5130', 0.8, vary='#3a5e37', vary_scale=40, bump=0.4, bump_scale=300)
M['sgDark'] = material('sgDark', '#2d241e', 0.9)
bpy.data.objects['turf'].data.materials[0] = M['sgMeadow']

S = 0.0172              # metres to the tile's units
XO, YO = 0.0, -4.0
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S
T = 30.0                # the town's level above the plain
EC, EA, EB = (0.0, 4.0), 58.0, 38.0     # the hilltop's ellipse


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def ell(u, v):
    return math.hypot((u - EC[0]) / EA, (v - EC[1]) / EB)


def ground_m(u, v):
    e = ell(u, v)
    out = math.hypot(u - EC[0], v - EC[1]) * (1.0 - 1.0 / e) if e > 1.0 else 0.0    # metres beyond the brow
    h = T * (1.0 - sst(0.0, 27.0, out))
    h += 2.0 * math.sin(u * 0.05 + 1.3) * math.cos(v * 0.06) * sst(0.0, 8.0, out)
    return max(0.3, h * (1.0 - sst(RC - 14.0, RC - 0.6, math.hypot(u + XO, v + YO))))


ROAD = [(-70.0, -100.0), (-46.0, -74.0), (-24.0, -58.0), (-14.0, -44.0), (-9.0, -33.0)]


def road_dist(u, v):
    best = 1e9
    for (ax, ay), (bx, by) in zip(ROAD, ROAD[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((u - ax) * dx + (v - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(u - ax - t * dx, v - ay - t * dy))
    return best


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def gable(bm, x0, x1, y0, y1, z0, rise, along, over=0.45):
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    if along == 'x':
        ym = (y0 + y1) / 2
        f, b = [P(xa, ya, z0), P(xa, yb, z0), P(xa, ym, z0 + rise)], [P(xb, ya, z0), P(xb, yb, z0), P(xb, ym, z0 + rise)]
    else:
        xm = (x0 + x1) / 2
        f, b = [P(xa, ya, z0), P(xb, ya, z0), P(xm, ya, z0 + rise)], [P(xa, yb, z0), P(xb, yb, z0), P(xm, yb, z0 + rise)]
    add_prism(bm, [bm.verts.new(p) for p in f], [bm.verts.new(p) for p in b])


def window(x, y, z, w, h, n, shape='rect'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


BEFORE = set(bpy.data.objects)
WIN = []
towers = [bmesh.new() for _ in M['sgTower']]
houses = [bmesh.new() for _ in M['sgHouse']]
roofs, stonework = bmesh.new(), bmesh.new()

# ------------------------------------------------------------------ the towers: (u, v, side, height)
TOWERS = [(24.0, 2.0, 9.0, 54.0), (0.0, 20.0, 6.5, 51.0), (8.0, 1.0, 7.0, 44.0), (13.5, -2.0, 6.5, 40.0), (-8.0, -10.0, 6.0, 35.0),
          (-2.5, -10.5, 6.0, 33.0), (-17.0, 2.0, 6.0, 30.0), (-25.0, -5.0, 6.5, 32.0), (-20.0, -14.0, 6.5, 38.0), (-11.0, 16.0, 6.5, 38.0),
          (31.0, -7.0, 6.5, 33.0), (-31.0, 7.0, 6.0, 28.0), (-6.0, 27.0, 6.0, 26.0)]
for i, (u, v, a, H) in enumerate(TOWERS):
    bm = towers[i % len(towers)]
    h2 = a / 2
    mbox(bm, u - h2, u + h2, v - h2, v + h2, T - 3.0, T + H)
    if i in (0, 1, 4, 8):                                             # a corbelled, crenellated top
        mbox(bm, u - h2 - 0.4, u + h2 + 0.4, v - h2 - 0.4, v + h2 + 0.4, T + H - 0.2, T + H + 0.7)
        for j in range(4):
            t = -h2 + 0.35 + (a - 0.7) * j / 3
            for mx, my in ((u + t, v - h2 - 0.1), (u + t, v + h2 + 0.1), (u - h2 - 0.1, v + t), (u + h2 + 0.1, v + t)):
                mbox(bm, mx - 0.35, mx + 0.35, my - 0.35, my + 0.35, T + H + 0.6, T + H + 1.5)
    else:
        mbox(bm, u - h2 - 0.2, u + h2 + 0.2, v - h2 - 0.2, v + h2 + 0.2, T + H - 0.6, T + H + 0.1)
    if i == 0:                                                        # the Torre Grossa's belfry
        for sx in (-1, 1):
            for sy in (-1, 1):
                mbox(bm, u + sx * 2.2 - 0.5, u + sx * 2.2 + 0.5, v + sy * 2.2 - 0.5, v + sy * 2.2 + 0.5, T + H + 0.7, T + H + 4.2)
        add_prism(roofs, [roofs.verts.new(P(u + sx * 3.0, v + sy * 3.0, T + H + 4.2)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                  [roofs.verts.new(P(u + sx * 0.2, v + sy * 0.2, T + H + 6.4)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for n in ((0, -1), (-1, 0)):                                      # openings up the sides the camera sees
        for z in [T + 14.0 + 7.0 * k for k in range(int((H - 16.0) / 7.0) + 1)]:
            window(u + n[0] * h2, v + n[1] * h2, z, 1.1, 2.0, n, 'arch')
        window(u + n[0] * h2, v + n[1] * h2, T + 6.0, 1.6, 3.2, n, 'arch')

# ------------------------------------------------------------------ the Collegiata, the Palazzo Comunale, the well
CX0, CX1, CY0, CY1 = 6.0, 18.0, 22.0, 42.0
mbox(houses[3], CX0, CX1, CY0, CY1, T - 3.0, T + 13.0)
gable(roofs, CX0, CX1, CY0, CY1, T + 13.0, 4.0, 'y', over=0.6)
for j in range(8):                                                    # the steps up to it
    mbox(stonework, CX0 + 1.0, CX1 - 1.0, CY0 - 0.6 * (j + 1), CY0 - 0.6 * j + (0.05 if j == 0 else 0.0), T - 0.5, T + 3.0 - 0.4 * j)
window(12.0, CY0, T + 3.0, 2.4, 3.8, (0, -1), 'arch')
window(12.0, CY0, T + 9.5, 2.2, 2.2, (0, -1), 'round')
mbox(houses[1], 19.0, 34.0, 6.5, 16.0, T - 3.0, T + 19.0)             # the Palazzo Comunale
for j in range(8):
    t = 19.6 + 13.8 * j / 7
    mbox(houses[1], t - 0.5, t + 0.5, 6.1, 6.9, T + 19.0, T + 20.6)
for j in range(4):
    for z in (T + 7.0, T + 13.0):
        window(21.5 + 3.4 * j, 6.5, z, 1.5, 2.6, (0, -1), 'arch')
lathe('well', M['sgTower'][0], [(r * S, h * S) for r, h in ((2.4, 0.0), (2.4, 1.2), (2.7, 1.4), (2.0, 1.4), (2.0, 0.6))], P(-4.0, 0.0, T), segs=8)

# ------------------------------------------------------------------ the houses packed inside the walls
SQUARES = [(-13.0, 2.0, -7.0, 7.0), (2.0, 20.0, 7.0, 21.5)]          # Piazza della Cisterna, Piazza del Duomo
STREETS = [lambda u, v: abs(v - 4.0 - 0.06 * u) < 2.6, lambda u, v: abs(u + 9.0 + 0.25 * (v - 4.0)) < 2.4]
spots = []
for tries in range(30000):
    if len(spots) >= 220:
        break
    w, d = rng.uniform(6.0, 11.0), rng.uniform(6.0, 10.0)
    u, v = rng.uniform(-EA, EA), rng.uniform(EC[1] - EB, EC[1] + EB)
    if max(ell(u + sx * w / 2, v + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1)) > 0.9:
        continue
    if any(x0 - w / 2 < u < x1 + w / 2 and y0 - d / 2 < v < y1 + d / 2 for x0, x1, y0, y1 in SQUARES):
        continue
    if any(f(u, v) for f in STREETS):
        continue
    if CX0 - w / 2 - 1 < u < CX1 + w / 2 + 1 and CY0 - 6 - d / 2 < v < CY1 + d / 2 + 1 or 19.0 - w / 2 - 1 < u < 34.0 + w / 2 + 1 and 6.5 - d / 2 - 1 < v < 16.0 + d / 2 + 1:
        continue
    if any(abs(u - a) < (w + c) / 2 + 0.4 and abs(v - b) < (d + c) / 2 + 0.4 for a, b, c, _ in TOWERS):
        continue
    if any(abs(u - a) < (w + c) / 2 + 0.6 and abs(v - b) < (d + e) / 2 + 0.6 for a, b, c, e in spots):
        continue
    spots.append((u, v, w, d))
for i, (u, v, w, d) in enumerate(spots):
    h = rng.choice((8.0, 9.5, 11.0, 12.5, 14.0))
    mbox(houses[i % len(houses)], u - w / 2, u + w / 2, v - d / 2, v + d / 2, T - 3.0, T + h)
    gable(roofs, u - w / 2, u + w / 2, v - d / 2, v + d / 2, T + h, min(w, d) * 0.28, 'x' if w > d else 'y')
    for z in (T + h - 3.4, T + h - 6.6):
        for t in (-0.25, 0.25):
            window(u + w * t, v - d / 2, z, 1.0, 1.6, (0, -1))
        window(u - w / 2, v + d * 0.2, z, 1.0, 1.6, (-1, 0))

# ------------------------------------------------------------------ the walls round the brow, with their gates
WALL = []
for k in range(160):
    a = 2 * math.pi * k / 160
    WALL.append((EC[0] + 0.955 * EA * math.cos(a), EC[1] + 0.955 * EB * math.sin(a)))
GATES = [(-0.955 * EA, EC[1]), (0.955 * EA, EC[1]), (-9.0, -32.4)]
for k in range(160):
    (ax, ay), (bx, by) = WALL[k], WALL[(k + 1) % 160]
    mx, my = (ax + bx) / 2, (ay + by) / 2
    if any(math.hypot(mx - gx, my - gy) < 4.0 for gx, gy in GATES):
        continue
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    quad = [(ax + nx * 0.9, ay + ny * 0.9), (bx + nx * 0.9, by + ny * 0.9), (bx - nx * 0.9, by - ny * 0.9), (ax - nx * 0.9, ay - ny * 0.9)]
    add_prism(stonework, [stonework.verts.new(P(x, y, T - 12.0)) for x, y in quad], [stonework.verts.new(P(x, y, T + 7.5)) for x, y in quad])
    if k % 2 == 0:
        mbox(stonework, mx - 0.6, mx + 0.6, my - 0.6, my + 0.6, T + 7.5, T + 8.7)
for gx, gy in GATES:                                                  # the gate towers
    mbox(towers[0], gx - 4.0, gx + 4.0, gy - 4.0, gy + 4.0, T - 12.0, T + 12.5)
    window(gx, gy - 4.0, T - 0.2, 3.2, 5.4, (0, -1), 'arch')
    window(gx - 4.0, gy, T - 0.2, 3.2, 5.4, (-1, 0), 'arch')
for i, bm in enumerate(towers):
    finish(f'towers{i}', bm, M['sgTower'][i], smooth_sides=False)
for i, bm in enumerate(houses):
    finish(f'houses{i}', bm, M['sgHouse'][i], smooth_sides=False)
finish('roofs', roofs, M['sgRoof'], smooth_sides=False)
finish('walls', stonework, M['sgTower'][1], smooth_sides=False)
windows('openings', M['sgDark'], WIN, depth=0.4 * S)


# ------------------------------------------------------------------ the hill: the town's paving, vineyards, olive groves, wheat, meadow, the road
def ground(x, y):
    return ground_m(x / S - XO, y / S - YO) * S


def field(u, v):
    k = int(math.floor((u + 400.0) / 34.0)) * 7 + int(math.floor((v + 400.0) / 26.0 + 0.3 * math.sin(u * 0.03)))
    return (1, 2, 1, 3, 4, 1, 2)[k % 7]


def pick(z, nz, x, y):
    u, v = x / S - XO, y / S - YO
    if ell(u, v) < 0.98:
        return 0
    if road_dist(u, v) < 3.0:
        return 5
    return field(u, v)


terrain('hill', ground, [M['sgPaving'], M['sgVines'], M['sgOlive'], M['sgMeadow'], M['sgWheat'], M['sgRoad']], pick, rings=130, segs=360)

# ------------------------------------------------------------------ olives, cypresses, people
OLIVES = []
for tries in range(30000):
    if len(OLIVES) >= 520:
        break
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if math.hypot(u + XO, v + YO) > RC - 5.0 or ell(u, v) < 1.05 or road_dist(u, v) < 5.0 or field(u, v) != 2:
        continue
    q = P(u, v, ground_m(u, v) + 2.0)
    OLIVES.append(((q.x, q.y, q.z), rng.uniform(1.4, 2.0) * S, 0.8))
blob_cloud('olives', M['sgOliveTree'], OLIVES, subdivisions=1)
cyp = bmesh.new()
CYP = []
for (ax, ay), (bx, by) in zip(ROAD, ROAD[1:]):
    L = math.hypot(bx - ax, by - ay)
    n = int(L / 7.0)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        nx, ny = -(by - ay) / L, (bx - ax) / L
        for s in (-1, 1):
            CYP.append((x + nx * s * 4.5, y + ny * s * 4.5))
for _ in range(30):
    a = rng.uniform(0, 2 * math.pi)
    e = rng.uniform(1.15, 1.6)
    CYP.append((EC[0] + e * EA * math.cos(a), EC[1] + e * EB * math.sin(a)))
for x, y in CYP:
    if math.hypot(x + XO, y + YO) > RC - 4.0:
        continue
    h = rng.uniform(11.0, 15.0)
    z = ground_m(x, y)
    bm_ = bmesh.new()
    prof = [(0.0, 0.0), (1.1, 0.08), (1.3, 0.3), (1.05, 0.65), (0.45, 0.9), (0.0, 1.0)]
    rings = [[cyp.verts.new(P(x + r * 1.0 * math.cos(2 * math.pi * k / 10), y + r * math.sin(2 * math.pi * k / 10), z + 0.5 + f * h)) for k in range(10)] for r, f in prof[1:-1]]
    tip = cyp.verts.new(P(x, y, z + 0.5 + h))
    base = cyp.verts.new(P(x, y, z + 0.3))
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(10):
            cyp.faces.new((a_[k], a_[(k + 1) % 10], b_[(k + 1) % 10], b_[k]))
    for k in range(10):
        cyp.faces.new((rings[-1][k], rings[-1][(k + 1) % 10], tip))
        cyp.faces.new((rings[0][(k + 1) % 10], rings[0][k], base))
finish('cypresses', cyp, M['sgCypress'], smooth_all=True)
for i, (u, v, rot, shirt) in enumerate(((-6.0, -2.0, 1.4, 'red'), (-1.0, 3.0, 4.6, 'yellow'), (10.0, 12.0, 0.6, 'white'), (14.0, 16.0, 2.4, 'blue'),
                                        (-16.0, -50.0, 0.8, 'green'), (-30.0, -64.0, 3.8, 'denim'))):
    q = P(u, v, ground_m(u, v) if ell(u, v) > 1.0 else T)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075 * 1.6, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('san-gimignano')

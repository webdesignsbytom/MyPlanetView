# Shirakawa-go in the high-quality look (hq.py), laid out in metres: the village of Ogimachi in its
# valley, the gassho-zukuri farmhouses all turned the same way, their steep thick thatched roofs like
# hands joined in prayer, ridge caps, dark timber walls with white paper panels and the gable ends'
# rows of windows; little storehouses, the lane through the village and its water channel, the rice
# paddies green in their grid of earth banks (a few still flooded), vegetable plots, cedars and maples
# round the houses, the forested mountains rising behind, and people on the lane.
# Run: blender -b --factory-startup -P shirakawa-go.py -- shirakawa-go-1024.png 1024 shirakawa-go.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2402)
M['sgThatch'] = material('sgThatch', '#9a7b4c', 0.95, vary='#86683e', vary_scale=40, bump=0.9, bump_scale=900)
M['sgThatchOld'] = material('sgThatchOld', '#857152', 0.95, vary='#74613f', vary_scale=40, bump=0.9, bump_scale=900)
M['sgTimber'] = material('sgTimber', '#4b3526', 0.8, vary='#3f2c20', vary_scale=60, bump=0.3, bump_scale=500)
M['sgBoard'] = material('sgBoard', '#6a4d36', 0.8, vary='#5c422e', vary_scale=60, bump=0.3, bump_scale=500)
M['sgPaper'] = material('sgPaper', '#efe8d8', 0.6)
M['sgStone'] = material('sgStone', '#8d8a82', 0.9, vary='#7e7b73', vary_scale=60, bump=0.3, bump_scale=300)
M['sgRice'] = striped('sgRice', ['#7fb540', '#6ea535'], 'X', 30.0, rough=0.8)
M['sgBank'] = material('sgBank', '#8e9a5a', 0.9, vary='#7f8a4e', vary_scale=40)
M['sgYard'] = material('sgYard', '#ab9d80', 0.9, vary='#9e9074', vary_scale=50, bump=0.2, bump_scale=300)
M['sgVeg'] = striped('sgVeg', ['#6a4f36', '#5f9a3a'], 'Y', 45.0, rough=0.9)
M['sgForest'] = material('sgForest', '#4c6638', 0.9, vary='#43592f', vary_scale=40)
M['sgCedar'] = material('sgCedar', '#2d4a2b', 0.85, vary='#365634', vary_scale=40, bump=0.4, bump_scale=300)
M['sgMaple'] = material('sgMaple', '#c8552e', 0.8, vary='#d97a35', vary_scale=30, bump=0.3, bump_scale=200)
M['sgPaddyWater'] = material('sgPaddyWater', '#7fa9b8', 0.08, vary='#8db5c2', vary_scale=20)
bpy.data.objects['turf'].data.materials[0] = M['sgBank']

S = 0.0176              # metres to the tile's units
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S
BACK = (math.cos(math.radians(58.0)), math.sin(math.radians(58.0)))     # away from the camera


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def hgt(u, v):
    b = u * BACK[0] + v * BACK[1]
    side = u * -BACK[1] + v * BACK[0]
    h = 34.0 * sst(34.0, 86.0, b + 0.004 * side * side) + 3.0 * math.sin(side * 0.07 + 0.6) * sst(38.0, 70.0, b)
    return max(0.0, h) * (1.0 - sst(RC - 3.0, RC - 0.4, math.hypot(u, v)))


def rot_pts(cx, cy, pts, a):
    c, s = math.cos(a), math.sin(a)
    return [(cx + c * x - s * y, cy + s * x + c * y) for x, y in pts]


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def section(bm, cx, cy, a, x0, x1, yz):
    """A solid with the cross-section yz [(y, z)] running from x0 to x1 along the house's length."""
    f = [bm.verts.new(P(*rot_pts(cx, cy, [(x0, y)], a)[0], z)) for y, z in yz]
    b = [bm.verts.new(P(*rot_pts(cx, cy, [(x1, y)], a)[0], z)) for y, z in yz]
    add_prism(bm, f, b)


BEFORE = set(bpy.data.objects)
WIN, PANES = [], []
timber, boards, stone = bmesh.new(), bmesh.new(), bmesh.new()
thatch = [bmesh.new(), bmesh.new()]


def window(x, y, z, w, h, n, into):
    q = P(x, y, z)
    into.append((q.x, q.y, q.z, w * S, h * S, n, 'rect'))


def gassho(cx, cy, L, Wd, a, old=False):
    g = hgt(cx, cy)
    z0 = g + 0.35
    foot = rot_pts(cx, cy, [(-L / 2, -Wd / 2), (L / 2, -Wd / 2), (L / 2, Wd / 2), (-L / 2, Wd / 2)], a)
    prism(stone, rot_pts(cx, cy, [(-L / 2 - 0.4, -Wd / 2 - 0.4), (L / 2 + 0.4, -Wd / 2 - 0.4), (L / 2 + 0.4, Wd / 2 + 0.4), (-L / 2 - 0.4, Wd / 2 + 0.4)], a), g - 0.8, z0)
    EZ = z0 + 3.3                                                        # the eaves
    prism(timber, foot, z0 - 0.1, EZ + 0.2)
    over, th = 1.5, 1.1
    ey = Wd / 2 + over
    rz = EZ + ey * math.tan(math.radians(60.0))                         # the ridge
    k = th / math.cos(math.radians(60.0))
    bm = thatch[1 if old else 0]
    for s in (-1, 1):
        section(bm, cx, cy, a, -L / 2 - 1.2, L / 2 + 1.2, [(s * ey, EZ - 0.3), (s * (ey - 0.05), EZ - 0.3 + th), (0.0, rz + 0.6), (0.0, rz + 0.6 - k)][::s])
    section(boards, cx, cy, a, -L / 2 - 0.25, L / 2 + 0.25, [(-Wd / 2, EZ), (Wd / 2, EZ), (0.0, rz - 1.4)])        # the gable walls
    section(timber, cx, cy, a, -L / 2 - 0.9, L / 2 + 0.9, [(-0.55, rz + 0.3), (0.55, rz + 0.3), (0.55, rz + 1.0), (-0.55, rz + 1.0)])   # the ridge cap
    for j in range(int(L / 2.4) + 1):                                    # its crossed pieces
        x = -L / 2 - 0.4 + (L + 0.8) * j / int(L / 2.4)
        section(timber, cx, cy, a, x - 0.18, x + 0.18, [(-1.1, rz + 0.1), (-0.8, rz + 0.1), (0.0, rz + 1.5), (0.0, rz + 1.9)])
        section(timber, cx, cy, a, x - 0.18, x + 0.18, [(1.1, rz + 0.1), (0.8, rz + 0.1), (0.0, rz + 1.5), (0.0, rz + 1.9)][::-1])
    ca, sa = math.cos(a), math.sin(a)
    for sx in (-1, 1):                                                   # the gable ends' windows
        n = (sx * ca, sx * sa)
        for z, xs in ((EZ + 1.0, (-3.0, 0.0, 3.0)), (EZ + 4.0, (-1.6, 1.6)), (EZ + 7.0, (0.0,))):
            for t in xs:
                if abs(t) > (rz - 1.4 - z - 1.6) / math.tan(math.radians(60.0)) - 0.4:
                    continue
                x, y = rot_pts(cx, cy, [(sx * (L / 2 + 0.25), t)], a)[0]
                window(x, y, z, 1.5, 1.4, n, PANES)
                window(x, y, z - 0.1, 1.8, 1.6, n, WIN)
    for sy in (-1, 1):                                                   # the paper panels under the eaves
        n = (-sa * sy, ca * sy)
        m = int(L / 2.6)
        for j in range(m):
            t = -L / 2 + L * (j + 0.5) / m
            x, y = rot_pts(cx, cy, [(t, sy * Wd / 2)], a)[0]
            window(x, y, z0 + 0.5, 1.8, 2.2, n, PANES)
    return foot


def kura(cx, cy, a):
    g = hgt(cx, cy)
    L, Wd = 5.5, 4.2
    foot = rot_pts(cx, cy, [(-L / 2, -Wd / 2), (L / 2, -Wd / 2), (L / 2, Wd / 2), (-L / 2, Wd / 2)], a)
    prism(stone, rot_pts(cx, cy, [(-L / 2 - 0.3, -Wd / 2 - 0.3), (L / 2 + 0.3, -Wd / 2 - 0.3), (L / 2 + 0.3, Wd / 2 + 0.3), (-L / 2 - 0.3, Wd / 2 + 0.3)], a), g - 0.6, g + 0.5)
    prism(boards, foot, g + 0.4, g + 3.6)
    ey = Wd / 2 + 0.8
    rz = g + 3.6 + ey * math.tan(math.radians(55.0))
    for s in (-1, 1):
        section(thatch[0], cx, cy, a, -L / 2 - 0.7, L / 2 + 0.7, [(s * ey, g + 3.3), (s * (ey - 0.05), g + 4.0), (0.0, rz + 0.4), (0.0, rz - 0.6)][::s])
    section(boards, cx, cy, a, -L / 2 - 0.1, L / 2 + 0.1, [(-Wd / 2, g + 3.6), (Wd / 2, g + 3.6), (0.0, rz - 1.0)])
    return foot


def inside(pt, poly):
    x, y = pt
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


# ------------------------------------------------------------------ the farmhouses and storehouses
ROAD = [(-80.0, -26.0), (-50.0, -18.0), (-22.0, -14.0), (2.0, -6.0), (24.0, 4.0), (48.0, 8.0), (80.0, 14.0)]


def road_dist(u, v):
    best = 1e9
    for (ax, ay), (bx, by) in zip(ROAD, ROAD[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((u - ax) * dx + (v - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(u - ax - t * dx, v - ay - t * dy))
    return best


HOUSES = [(-44.0, 2.0, 20.0, 12.0, 4.0, False), (-16.0, 10.0, 24.0, 13.0, -3.0, False), (14.0, 22.0, 19.0, 11.0, 2.0, True),
          (34.0, -16.0, 22.0, 12.0, -2.0, False), (-34.0, -42.0, 18.0, 11.0, 3.0, True), (-4.0, -30.0, 21.0, 12.0, -4.0, False),
          (42.0, 20.0, 18.0, 11.0, 5.0, False), (-56.0, 26.0, 17.0, 10.5, -2.0, True), (20.0, -44.0, 18.0, 11.0, 1.0, False),
          (60.0, -6.0, 16.0, 10.0, -5.0, True), (-60.0, -16.0, 15.0, 10.0, 2.0, False)]
YARDS, KURA = [], []
for cx, cy, L, Wd, a, old in HOUSES:
    gassho(cx, cy, L, Wd, math.radians(a), old)
    YARDS.append(rot_pts(cx, cy, [(-L / 2 - 4.0, -Wd / 2 - 4.5), (L / 2 + 4.0, -Wd / 2 - 4.5), (L / 2 + 4.0, Wd / 2 + 4.0), (-L / 2 - 4.0, Wd / 2 + 4.0)], math.radians(a)))
for cx, cy, a in ((-29.0, 4.0, 2.0), (-2.0, 22.0, -3.0), (27.0, 30.0, 4.0), (48.0, -24.0, 0.0), (-18.0, -38.0, 2.0), (6.0, -48.0, -2.0), (-44.0, 34.0, 3.0)):
    kura(cx, cy, math.radians(a))
    YARDS.append(rot_pts(cx, cy, [(-5.5, -4.5), (5.5, -4.5), (5.5, 4.5), (-5.5, 4.5)], math.radians(a)))
finish('timber', timber, M['sgTimber'], smooth_sides=False)
finish('boards', boards, M['sgBoard'], smooth_sides=False)
finish('stone', stone, M['sgStone'], smooth_sides=False)
finish('thatch', thatch[0], M['sgThatch'], smooth_sides=False)
finish('thatchold', thatch[1], M['sgThatchOld'], smooth_sides=False)
windows('frames', M['sgTimber'], WIN, depth=0.35 * S)
windows('panes', M['sgPaper'], PANES, depth=0.5 * S)


# ------------------------------------------------------------------ the ground: paddies, banks, yards, the lane, plots, the forest floor
def ground(x, y):
    return hgt(x / S, y / S) * S


FLOODED = {(1, -2), (-2, 1), (3, 1), (-1, -3)}
VEG = {(0, 1), (-3, -1), (2, -2)}


def pick(z, nz, x, y):
    u, v = x / S, y / S
    if any(inside((u, v), yd) for yd in YARDS):
        return 3
    if z > 1.2 * S:
        return 6
    if road_dist(u, v) < 2.4:
        return 3
    i, j = int(math.floor(u / 17.0)), int(math.floor((v + 0.12 * u) / 12.0))
    fu, fv = u / 17.0 - i, (v + 0.12 * u) / 12.0 - j
    if min(fu, 1 - fu) * 17.0 < 0.7 or min(fv, 1 - fv) * 12.0 < 0.7:
        return 1
    if (i, j) in FLOODED:
        return 4
    if (i, j) in VEG:
        return 5
    return 0


terrain('valley', ground, [M['sgRice'], M['sgBank'], M['sgPaddyWater'], M['sgYard'], M['sgPaddyWater'], M['sgVeg'], M['sgForest']], pick, rings=170, segs=420)
WATERWAY = []
for (ax, ay), (bx, by) in zip(ROAD, ROAD[1:]):                         # the water channel beside the lane
    L = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / L * 3.2, (bx - ax) / L * 3.2
    WATERWAY.append((ax + nx, ay + ny))
WATERWAY.append((ROAD[-1][0] + nx, ROAD[-1][1] + ny))
ch = bmesh.new()
for (ax, ay), (bx, by) in zip(WATERWAY, WATERWAY[1:]):
    L = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / L * 0.6, (bx - ax) / L * 0.6
    pts = [(ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny), (ax + nx, ay + ny)]
    if max(math.hypot(px, py) for px, py in pts) > RC - 1.0 or max(hgt(px, py) for px, py in pts) > 0.6:
        continue
    ch.faces.new([ch.verts.new(P(px, py, hgt(px, py) + 0.06)) for px, py in pts])
finish('channel', ch, M['water'], smooth_sides=False)

# ------------------------------------------------------------------ cedars and maples round the village, the forest on the mountains
cones = bmesh.new()
TREES, MAPLES, BROAD = [], [], []
for tries in range(30000):
    if len(TREES) + len(BROAD) >= 560:
        break
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    r = math.hypot(u, v)
    if r > RC - 3.0:
        continue
    g = hgt(u, v)
    if g < 1.5 or road_dist(u, v) < 5.0 or any(inside((u, v), yd) for yd in YARDS):
        continue
    if any((u - a) ** 2 + (v - b) ** 2 < 16.0 for a, b, _, _ in TREES[-60:]):
        continue
    if rng.random() < 0.3:
        if r < RC - 6.0:
            BROAD.append((u, v, g))
    else:
        TREES.append((u, v, g, rng.uniform(7.0, 11.0)))
GROVES = [(-28.0, 18.0), (2.0, 34.0), (-48.0, -30.0), (32.0, 40.0), (-8.0, -50.0), (56.0, 16.0)]
for gx, gy in GROVES:
    for k in range(7):
        u, v = gx + rng.uniform(-6.0, 6.0), gy + rng.uniform(-5.0, 5.0)
        if any(inside((u, v), yd) for yd in YARDS[:len(HOUSES)]) or road_dist(u, v) < 4.0 or math.hypot(u, v) > RC - 4.0:
            continue
        if k < 4:
            TREES.append((u, v, hgt(u, v), rng.uniform(14.0, 20.0)))
        else:
            MAPLES.append((u, v, hgt(u, v)))
for u, v, g, h in TREES:
    rr = h * 0.17
    bmesh.ops.create_cone(cones, cap_ends=True, segments=8, radius1=rr * S, radius2=0.0, depth=h * 0.85 * S, matrix=Matrix.Translation(P(u, v, g + h * 0.15 + h * 0.425)))
    bmesh.ops.create_cone(cones, cap_ends=True, segments=6, radius1=0.25 * S, radius2=0.25 * S, depth=h * 0.3 * S, matrix=Matrix.Translation(P(u, v, g + h * 0.15)))
finish('cedars', cones, M['sgCedar'], smooth_sides=False)
for j, mat in enumerate(('leaf', 'leafDark')):
    blob_cloud(f'broadleaf{j}', M[mat], [((P(u, v, g + 4.0).x, P(u, v, g).y, P(u, v, g + 4.0).z), rng.uniform(2.6, 3.4) * S, 0.85) for i, (u, v, g) in enumerate(BROAD) if i % 2 == j], subdivisions=2)
blob_cloud('maples', M['leaf'], [((P(u, v, g + 4.5).x, P(u, v, g).y, P(u, v, g + 4.5).z), 3.0 * S, 0.8) for u, v, g in MAPLES], subdivisions=2)

SHIRTS = ('red', 'yellow', 'white', 'blue', 'green', 'denim')
for i, t in enumerate((0.08, 0.2, 0.33, 0.47, 0.6, 0.71, 0.85)):
    k = min(len(ROAD) - 2, int(t * (len(ROAD) - 1)))
    f = t * (len(ROAD) - 1) - k
    (ax, ay), (bx, by) = ROAD[k], ROAD[k + 1]
    u, v = ax + (bx - ax) * f + rng.uniform(-1.0, 1.0), ay + (by - ay) * f + rng.uniform(-1.0, 1.0)
    if math.hypot(u, v) > RC - 4.0:
        continue
    q = P(u, v, hgt(u, v))
    person(f'visitor{i}', q.x, q.y, rng.uniform(0, 2 * math.pi), SHIRTS[i % len(SHIRTS)], scale=1.75 * S / 0.075 * 1.5, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('shirakawa-go')

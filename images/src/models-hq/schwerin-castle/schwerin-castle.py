# Schwerin Castle in the high-quality look (hq.py), laid out in metres: the dukes' romantic castle on its
# island in the lake: cream walls in a ring of wings round a courtyard on a stone terrace rising from the
# island, steep blue-grey slate roofs with dormers, the main tower over the city front with its golden
# dome and lantern, round towers and corbelled turrets at the corners under slate cones and little gilded
# domes, rows of windows; the garden of box parterres with a fountain in front of it, old trees behind,
# the bridge off to the mainland and a boat on the lake. The equestrian Niklot over the entrance is
# sculpture and is left out.
# Run: blender -b --factory-startup -P schwerin-castle.py -- schwerin-castle-1024.png 1024 schwerin-castle.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1857)
M['swWall'] = material('swWall', '#eadcbd', 0.7, vary='#dccca9', vary_scale=24, bump=0.12, bump_scale=200)
M['swTrim'] = material('swTrim', '#c9a979', 0.7, vary='#b8986a', vary_scale=24, bump=0.12, bump_scale=200)
M['swSlate'] = banded(material('swSlate', '#56616f', 0.5, vary='#4b5562', vary_scale=14, bump=0.12, bump_scale=300), 'Z', 120.0, 0.3)
M['swGold'] = material('swGold', '#e2b347', 0.22, vary='#d4a23a', vary_scale=20, metallic=1.0)
M['swBase'] = material('swBase', '#a99c86', 0.85, vary='#968a74', vary_scale=24, bump=0.5, bump_scale=200)
M['swWin'] = material('swWin', '#3b4652', 0.25, metallic=0.2)
M['swLake'] = material('swLake', '#47829e', 0.1, vary='#548fa9', vary_scale=14, bump=0.2, bump_scale=90, coat=0.5)
M['swHedge'] = material('swHedge', '#3f7a35', 0.85, vary='#356b2d', vary_scale=40, bump=0.4, bump_scale=300)
M['swFlower'] = material('swFlower', '#c8434f', 0.8, vary='#b13643', vary_scale=40, bump=0.3, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['swLake']

S = 0.0158              # metres to the tile's units
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S
IC = (0.0, 6.0)         # the island's middle
ISL = 2.2               # the island's height above the lake
TER = 7.0               # the castle's terrace


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def isl_r(a):
    return 66.0 + 5.0 * math.sin(2 * a + 1.0) + 3.0 * math.sin(3 * a)


def window(x, y, z, w, h, n, shape='rect'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


BEFORE = set(bpy.data.objects)
wall, trim, base, slate = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN, GOLD = [], []
CAMD = (math.cos(math.radians(-100.0)), math.sin(math.radians(-100.0)))

# ------------------------------------------------------------------ the ring of wings round the courtyard
C = (0.0, 14.0)
OUTER = [(0.0, -16.0), (36.0, 0.0), (30.0, 40.0), (-30.0, 40.0), (-36.0, 0.0)]
cen = (sum(x for x, y in OUTER) / 5, sum(y for x, y in OUTER) / 5)


def inset(p, d):
    """The pentagon's corner p moved d metres inwards along its bisector."""
    i = OUTER.index(p)
    a, b = OUTER[i - 1], OUTER[(i + 1) % 5]
    def unit(v):
        L = math.hypot(*v)
        return (v[0] / L, v[1] / L)
    e1, e2 = unit((p[0] - a[0], p[1] - a[1])), unit((b[0] - p[0], b[1] - p[1]))
    n1, n2 = (-e1[1], e1[0]), (-e2[1], e2[0])
    if (cen[0] - p[0]) * n1[0] + (cen[1] - p[1]) * n1[1] < 0:
        n1, n2 = (-n1[0], -n1[1]), (-n2[0], -n2[1])
    bis = unit((n1[0] + n2[0], n1[1] + n2[1]))
    k = d / max(0.3, bis[0] * n1[0] + bis[1] * n1[1])
    return (p[0] + bis[0] * k, p[1] + bis[1] * k)


TERR = [inset(p, -6.0) for p in OUTER]
prism(base, TERR, -0.5, TER)
prism(trim, [inset(p, -6.4) for p in OUTER], TER, TER + 0.5)
INNER = [inset(p, 12.0) for p in OUTER]
HEIGHTS = [20.0, 17.0, 16.0, 17.0, 20.0]                     # each wing's eaves, from the edge starting at OUTER[i]
for i in range(5):
    a, b = OUTER[i], OUTER[(i + 1) % 5]
    ia, ib = INNER[i], INNER[(i + 1) % 5]
    h = TER + HEIGHTS[i]
    prism(wall, [a, b, ib, ia], TER, h)
    prism(trim, [a, b, ib, ia], h, h + 0.8)
    ma, mb = ((a[0] + ia[0]) / 2, (a[1] + ia[1]) / 2), ((b[0] + ib[0]) / 2, (b[1] + ib[1]) / 2)
    v = [slate.verts.new(P(x, y, h + 0.8)) for x, y in (a, b, ib, ia)] + [slate.verts.new(P(x, y, h + 9.5)) for x, y in (ma, mb)]
    slate.faces.new((v[0], v[1], v[5], v[4]))
    slate.faces.new((v[2], v[3], v[4], v[5]))
    slate.faces.new((v[1], v[2], v[5]))
    slate.faces.new((v[3], v[0], v[4]))
    slate.faces.new((v[0], v[3], v[2], v[1]))
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = ty, -tx
    if (cen[0] - a[0]) * nx + (cen[1] - a[1]) * ny > 0:
        nx, ny = -nx, -ny
    if nx * CAMD[0] + ny * CAMD[1] > 0.0:
        m = int((L - 14.0) / 3.6)
        for j in range(m):
            f = (7.0 + (j + 0.5) * (L - 14.0) / m) / L
            x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            for k, zz in enumerate((1.6, 6.2, 10.6, 14.6)):
                if zz + 3.0 < HEIGHTS[i]:
                    window(x, y, TER + zz, 1.5, 2.8 if k < 2 else 2.4, (nx, ny), 'round' if k == 1 else 'rect')
            if j % 2 == 0:                                           # dormers in the slate
                dx, dy = x - nx * 1.6, y - ny * 1.6
                q0 = h + 2.2
                box(wall, dx - 0.9, dy - 0.9, dx + 0.9, dy + 0.9, h + 0.8, q0 + 1.8)
                window(dx + nx * 0.9, dy + ny * 0.9, q0 - 0.4, 0.9, 1.4, (nx, ny))
                lathe(f'dormercap{i}{j}', M['swSlate'], [(1.35 * S, 0.0), (0.0, 1.6 * S)], P(dx, dy, q0 + 1.8), segs=4)
        for f in (0.33, 0.67):                                       # corbelled turrets on the facade
            x, y = a[0] + (b[0] - a[0]) * f + nx * 1.6, a[1] + (b[1] - a[1]) * f + ny * 1.6
            lathe(f'corbel{i}{f}', M['swTrim'], [(0.3 * S, 0.0), (2.3 * S, 3.0 * S)], P(x, y, h - 6.0), segs=16)
            cylinder(f'turret{i}{f}', M['swWall'], 2.3 * S, 10.0 * S, P(x, y, h - 3.0), segs=20)
            for k in range(4):
                ang = math.atan2(ny, nx) + (k - 1.5) * 0.7
                window(x + 2.3 * math.cos(ang), y + 2.3 * math.sin(ang), h + 1.0, 0.8, 1.8, (math.cos(ang), math.sin(ang)))
            if f == 0.33 and i in (0, 4):
                lathe(f'turretdome{i}', M['swGold'], [(2.5 * S, 0.0), (2.6 * S, 1.2 * S), (1.6 * S, 3.2 * S), (0.4 * S, 4.4 * S), (0.0, 5.6 * S)], P(x, y, h + 7.0), segs=24, smooth=True)
            else:
                lathe(f'turretcone{i}{f}', M['swSlate'], [(2.7 * S, 0.0), (2.2 * S, 1.2 * S), (1.0 * S, 4.6 * S), (0.15 * S, 7.6 * S), (0.0, 8.0 * S)], P(x, y, h + 7.0), segs=24, smooth=True)
                q = P(x, y, h + 15.4)
                GOLD.append(((q.x, q.y, q.z), 0.35 * S, 1.2))

# ------------------------------------------------------------------ the main tower and its golden dome
TXC, TYC = 0.0, -19.0
box(wall, TXC - 8.0, TYC - 7.0, TXC + 8.0, TYC + 9.0, ISL - 0.5, TER + 30.0)
box(trim, TXC - 8.4, TYC - 7.4, TXC + 8.4, TYC + 9.4, TER + 30.0, TER + 31.2)
for sx in (-1, 1):
    box(trim, TXC + sx * 8.0 - 0.6, TYC - 7.6, TXC + sx * 8.0 + 0.6, TYC - 6.4, ISL - 0.5, TER + 30.0)
for zz, h, shape in ((1.0, 6.0, 'round'), (9.0, 4.0, 'round'), (15.0, 4.0, 'rect'), (21.0, 5.6, 'round')):
    for u in ((-4.0, 0.0, 4.0) if zz > 3.0 else (0.0,)):
        window(TXC + u, TYC - 7.0, TER + zz, 2.4 if zz > 3.0 else 4.6, h, (0, -1), shape)
    for u in (-4.0, 0.0, 4.0):
        window(TXC - 8.0, TYC + 1.0 + u, TER + max(zz, 9.0), 2.2, h, (-1, 0), shape)
cylinder('drum', M['swWall'], 6.4 * S, 7.0 * S, P(TXC, TYC + 1.0, TER + 31.2), segs=8)
for k in range(8):
    ang = math.radians(22.5 + 45.0 * k)
    window(TXC + 6.0 * math.cos(ang), TYC + 1.0 + 6.0 * math.sin(ang), TER + 32.6, 1.6, 3.6, (math.cos(ang), math.sin(ang)), 'round')
lathe('maindome', M['swGold'], [(r * S, z * S) for r, z in ((6.9, 0.0), (7.2, 1.6), (6.6, 4.2), (4.8, 7.0), (2.4, 9.2), (1.4, 10.4))],
      P(TXC, TYC + 1.0, TER + 38.2), segs=48, smooth=True)
cylinder('lantern', M['swGold'], 1.5 * S, 3.4 * S, P(TXC, TYC + 1.0, TER + 48.4), segs=12)
lathe('lanterncap', M['swGold'], [(r * S, z * S) for r, z in ((1.9, 0.0), (1.6, 0.8), (0.5, 2.6), (0.15, 4.8), (0.0, 5.2))], P(TXC, TYC + 1.0, TER + 51.8), segs=16, smooth=True)

# ------------------------------------------------------------------ round towers at the corners
for (x, y), r, h, top in (((36.0, 0.0), 5.2, 26.0, 'cone'), ((-36.0, 0.0), 5.2, 28.0, 'gold'), ((30.0, 40.0), 4.6, 23.0, 'cone'), ((-30.0, 40.0), 4.6, 24.0, 'cone')):
    cylinder(f'tower{x}{y}', M['swWall'], r * S, h * S, P(x, y, TER), segs=28)
    cylinder(f'towerband{x}{y}', M['swTrim'], (r + 0.4) * S, 1.0 * S, P(x, y, TER + h), segs=28)
    for k in range(6):
        ang = math.radians(-160.0 + 36.0 * k)
        for zz in (4.0, 11.0, 18.0):
            if zz + 4.0 < h:
                window(x + r * math.cos(ang), y + r * math.sin(ang), TER + zz, 1.4, 3.0, (math.cos(ang), math.sin(ang)), 'round')
    if top == 'gold':
        lathe(f'towerdome{x}', M['swGold'], [(rr * S, z * S) for rr, z in ((r + 0.6, 0.0), (r + 0.9, 1.6), (r * 0.7, 4.6), (1.0, 7.0), (0.6, 8.2))], P(x, y, TER + h + 1.0), segs=32, smooth=True)
        cylinder(f'towerlantern{x}', M['swGold'], 0.7 * S, 2.0 * S, P(x, y, TER + h + 9.2), segs=10)
        q = P(x, y, TER + h + 11.6)
        GOLD.append(((q.x, q.y, q.z), 0.5 * S, 1.2))
    else:
        lathe(f'towercone{x}{y}', M['swSlate'], [(rr * S, z * S) for rr, z in ((r + 0.7, 0.0), (r + 0.2, 1.4), (r * 0.45, 6.0), (0.2, 10.5), (0.0, 11.0))], P(x, y, TER + h + 1.0), segs=32, smooth=True)
        q = P(x, y, TER + h + 12.4)
        GOLD.append(((q.x, q.y, q.z), 0.45 * S, 1.2))

finish('walls', wall, M['swWall'], smooth_sides=False)
finish('trim', trim, M['swTrim'], smooth_sides=False)
finish('terrace', base, M['swBase'], smooth_sides=False)
finish('roofs', slate, M['swSlate'], smooth_sides=False)
windows('windows', M['swWin'], WIN, depth=0.4 * S)
blob_cloud('goldtips', M['swGold'], GOLD, subdivisions=2)

# ------------------------------------------------------------------ the garden of parterres in front
hedge, flower = bmesh.new(), bmesh.new()
GX0, GX1, GY0, GY1 = -26.0, 26.0, -46.0, -30.0
for sx in (-1, 1):
    if True:
        bx0, bx1 = (GX0 + 1.5, -3.0) if sx < 0 else (3.0, GX1 - 1.5)
        by0, by1 = GY0 + 1.5, GY1 - 1.5
        for x0, y0, x1, y1 in ((bx0, by0, bx1, by0 + 0.8), (bx0, by1 - 0.8, bx1, by1), (bx0, by0, bx0 + 0.8, by1), (bx1 - 0.8, by0, bx1, by1)):
            box(hedge, x0, y0, x1, y1, ISL, ISL + 0.7)
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        hw, hd = (bx1 - bx0) / 2 - 2.2, (by1 - by0) / 2 - 2.0
        for k in range(4):                                           # a diamond of box hedge with flowers inside
            pa = ((cx - hw, cy), (cx, cy - hd), (cx + hw, cy), (cx, cy + hd))[k]
            pb = ((cx - hw, cy), (cx, cy - hd), (cx + hw, cy), (cx, cy + hd))[(k + 1) % 4]
            L = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
            nx, ny = -(pb[1] - pa[1]) / L * 0.4, (pb[0] - pa[0]) / L * 0.4
            prism(hedge, [(pa[0] - nx, pa[1] - ny), (pb[0] - nx, pb[1] - ny), (pb[0] + nx, pb[1] + ny), (pa[0] + nx, pa[1] + ny)], ISL, ISL + 0.6)
        prism(flower, [(cx - hw * 0.55, cy), (cx, cy - hd * 0.55), (cx + hw * 0.55, cy), (cx, cy + hd * 0.55)], ISL, ISL + 0.35)
        for px in (bx0, bx1):
            for py in (by0, by1):
                lathe(f'yew{sx}{px:.0f}{py:.0f}', M['leafDark'], [(1.2 * S, 0.0), (0.9 * S, 1.6 * S), (0.0, 4.2 * S)], P(px, py, ISL), segs=12, smooth=True)
finish('hedges', hedge, M['swHedge'], smooth_sides=False)
finish('flowers', flower, M['swFlower'], smooth_sides=False)
cylinder('fountainrim', M['swTrim'], 3.6 * S, 0.7 * S, P(0.0, (GY0 + GY1) / 2, ISL), segs=32)
cylinder('fountainwater', M['water'], 3.1 * S, 0.75 * S, P(0.0, (GY0 + GY1) / 2, ISL), segs=32)
cylinder('fountainjet', M['white'], 0.35 * S, 3.2 * S, P(0.0, (GY0 + GY1) / 2, ISL + 0.7), segs=10, r2=0.1 * S)

# ------------------------------------------------------------------ the bridge to the mainland and a boat
brg = bmesh.new()
BY = 12.0
x0 = -isl_r(math.pi - math.atan2(BY - IC[1], 60.0)) + 1.0
xe = -math.sqrt(max(0.0, (RC - 0.8) ** 2 - (BY + 5.0) ** 2))
box(brg, xe, BY - 4.0, x0, BY + 4.0, 3.6, 4.6)
for sy in (-1, 1):
    box(brg, xe, BY + sy * 4.0 - (0.4 if sy > 0 else 0.0), x0, BY + sy * 4.0 + (0.0 if sy > 0 else 0.4), 4.6, 5.6)
for k in range(1, 3):
    xp = x0 + (xe - x0) * k / 3
    box(brg, xp - 1.2, BY - 4.6, xp + 1.2, BY + 4.6, -1.0, 3.6)
finish('bridge', brg, M['swBase'], smooth_sides=False)
boat = bmesh.new()
BX, BYB = 52.0, -52.0
prism(boat, [(BX - 2.0, BYB - 7.0), (BX + 2.0, BYB - 7.0), (BX + 2.0, BYB + 5.0), (BX, BYB + 8.0), (BX - 2.0, BYB + 5.0)], -0.3, 0.9)
box(boat, BX - 1.4, BYB - 4.0, BX + 1.4, BYB + 2.0, 0.9, 2.4)
finish('boat', boat, M['white'], smooth_sides=False)


# ------------------------------------------------------------------ the island and the lake
def inside(u, v, poly):
    c = False
    for k in range(len(poly)):
        (x1, y1), (x2, y2) = poly[k - 1], poly[k]
        if (y1 > v) != (y2 > v) and u < x1 + (v - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def hgt(u, v):
    r, a = math.hypot(u - IC[0], v - IC[1]), math.atan2(v - IC[1], u - IC[0])
    return ISL * (1.0 - sst(isl_r(a) - 1.2, isl_r(a), r))


def ground(x, y):
    return hgt(x / S, y / S) * S


def pick(z, nz, x, y):
    u, v = x / S, y / S
    if z / S < 0.3:
        return 0
    if nz < 0.6:
        return 1
    if GX0 < u < GX1 and GY0 < v < GY1:
        return 2
    if abs(u) < 2.5 and -30.0 < v < -26.0 or (abs(u) < 3.0 and v < -46.0):
        return 2
    return 3


terrain('ground', ground, [M['swLake'], M['swBase'], M['gravel'], M['lawn']], pick, rings=200, segs=720)
LEAF, LEAFD = [], []
for k in range(500):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(8.0, isl_r(a) - 4.0)
    u, v = IC[0] + r * math.cos(a), IC[1] + r * math.sin(a)
    if inside(u, v, TERR) or v < -24.0 or (v < 14.0 and abs(u) < 46.0) or (abs(v - BY) < 8.0 and u < -40.0):
        continue
    if math.hypot(u, v) > RC - 4.0:
        continue
    q = P(u, v, ISL + rng.uniform(5.5, 9.0))
    (LEAF if k % 3 else LEAFD).append(((q.x, q.y, q.z), rng.uniform(2.6, 3.8) * S, 0.85))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
blob_cloud('leavesDark', M['leafDark'], LEAFD, subdivisions=2)

SC = 1.75 * S / 0.075 * 1.5
for k, (x, y) in enumerate(((-8.0, -38.0), (6.0, -40.0), (14.0, -32.0), (-18.0, -33.0), (1.0, -28.0), (-1.5, -49.0))):
    q = P(x, y, ISL)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('schwerin-castle')

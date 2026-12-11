# Mohenjo-daro in the high-quality look (hq.py), laid out in metres (the citadel and the lower town drawn
# closer together than they lie, and the citadel's buildings closer to one another, the Great Bath in front
# of the stupa as the usual view shows them): the great mound of the citadel, its slopes eroded, and on it
# the ruined brick stupa on its square platform with the monks' cells beside it, the Great Bath, its brick
# pool with the stairs going down into it at both ends and the brick piers of the verandah round it, the
# granary's brick blocks and the "college"'s rooms; below, the lower town's houses as their broken brick
# walls are now, room by room along straight streets and lanes with their brick-covered drains, its round
# brick wells standing up where the ground round them was dug away; dry ground, scrub, a few acacias, and
# visitors.
# Run: blender -b --factory-startup -P mohenjo-daro.py -- mohenjo-daro-1024.png 1024 mohenjo-daro.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2500)
S = 0.027               # metres to the tile's units
RC = 1.48 / S

M['mdBrick'] = cavity(ashlar('mdBrick', '#ab6a40', '#caa77c', '#9b5d38', 0.9, 0.4, S, rough=0.9), 0.02, 0.4)
M['mdStupa'] = cavity(banded(striped('mdStupa', ['#a66e48', '#94603e', '#ad7550', '#9c6644', '#a46b46', '#8d5a3a'], 'Z', 0.314 / (2.4 * S), rough=0.94), 'Z', 0.314 / (0.4 * S), 0.7), 0.05, 0.3)
M['mdPaving'] = cavity(ashlar('mdPaving', '#b9794d', '#9a6440', '#ad7047', 0.9, 0.45, S, rough=0.9), 0.015, 0.5)
M['mdDust'] = material('mdDust', '#d6bf93', 0.95, vary='#cbb284', vary_scale=10, bump=0.25, bump_scale=500)
M['mdFloor'] = material('mdFloor', '#c2a273', 0.95, vary='#b6966a', vary_scale=16, bump=0.25, bump_scale=500)
M['mdPath'] = material('mdPath', '#e2d2ae', 0.95, vary='#d8c69e', vary_scale=14, bump=0.2, bump_scale=500)
M['mdMound'] = cavity(material('mdMound', '#c4a170', 0.96, vary='#b08d5e', vary_scale=9, bump=0.45, bump_scale=260), 0.05, 0.55)
M['mdScrub'] = material('mdScrub', '#7d8a4a', 0.9, vary='#6b7a40', vary_scale=14, bump=0.35, bump_scale=110)
M['mdAcacia'] = material('mdAcacia', '#5f7f3a', 0.88, vary='#55733a', vary_scale=14, bump=0.35, bump_scale=110)
bpy.data.objects['turf'].data.materials[0] = M['mdDust']


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def cubes(bm, c, size):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


BRICK = bmesh.new()
PAVE = bmesh.new()


def ruin(x0, y0, x1, y1, z0, hmin, hmax, thick=0.8, gaps=0.15):
    """A wall along x or y as it is now: broken into lengths of different heights, here and there a gap."""
    along_x = abs(x1 - x0) >= abs(y1 - y0)
    L = abs(x1 - x0) if along_x else abs(y1 - y0)
    t = 0.0
    while t < L - 0.2:
        ln = min(rng.uniform(1.2, 3.2), L - t)
        if rng.random() > gaps:
            h = rng.uniform(hmin, hmax)
            m = t + ln / 2
            if along_x:
                cubes(BRICK, P(min(x0, x1) + m, y0, z0 + h / 2 - 0.2), (ln * S, thick * S, (h + 0.4) * S))
            else:
                cubes(BRICK, P(x0, min(y0, y1) + m, z0 + h / 2 - 0.2), (thick * S, ln * S, (h + 0.4) * S))
        t += ln


def rooms(x0, x1, y0, y1, z0, size, hmin, hmax, floor=None):
    """A block of rooms: its outer walls, and walls between rooms of about `size` metres."""
    nx_ = max(1, round((x1 - x0) / size))
    ny_ = max(1, round((y1 - y0) / size))
    xs = [x0 + (x1 - x0) * i / nx_ for i in range(nx_ + 1)]
    ys = [y0 + (y1 - y0) * j / ny_ for j in range(ny_ + 1)]
    for i in range(nx_):
        for j in range(ny_):
            ax, bx, ay, by = xs[i], xs[i + 1], ys[j], ys[j + 1]
            if max(math.hypot(ax, ay), math.hypot(bx, ay), math.hypot(ax, by), math.hypot(bx, by)) > RC - 2.5:
                continue
            if floor is not None:
                cubes(floor, P((ax + bx) / 2, (ay + by) / 2, z0 + 0.06), ((bx - ax) * S, (by - ay) * S, 0.14 * S))
            outer = 0.1
            ruin(ax, ay, bx, ay, z0, hmin, hmax, gaps=outer if j == 0 else 0.3)
            ruin(ax, ay, ax, by, z0, hmin, hmax, gaps=outer if i == 0 else 0.3)
            if i == nx_ - 1:
                ruin(bx, ay, bx, by, z0, hmin, hmax, gaps=outer)
            if j == ny_ - 1:
                ruin(ax, by, bx, by, z0, hmin, hmax, gaps=outer)


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the citadel mound, its slopes eroded
ZM = 6.0
TX0, TX1, TY0, TY1, TC = -34.0, 30.0, -19.0, 27.0, 5.0


def ring(d, z, wob, k=7):
    x0, x1, y0, y1, c = TX0 - d, TX1 + d, TY0 - d, TY1 + d, TC + d * 0.41
    corners = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    out = []
    for i in range(8):
        a, b = corners[i], corners[(i + 1) % 8]
        for s in range(k):
            t = s / k
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            n = math.sin(i * 3.1 + s * 1.7) * 0.6 + math.sin(i * 1.3 + s * 4.3) * 0.4
            ex, ey = b[1] - a[1], -(b[0] - a[0])
            L = math.hypot(ex, ey)
            out.append((x + ex / L * n * wob, y + ey / L * n * wob, z + n * wob * 0.15))
    return out


bm = bmesh.new()
rings = [ring(8.0, -0.4, 1.2), ring(5.2, ZM * 0.3, 1.7), ring(2.1, ZM * 0.78, 1.0), ring(0.0, ZM, 0.3)]
vs = [[bm.verts.new(P(*p)) for p in r] for r in rings]
n = len(vs[0])
bm.faces.new(list(reversed(vs[0])))
bm.faces.new(vs[-1])
for a, b in zip(vs, vs[1:]):
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((a[k], a[j], b[j], b[k]))
finish('mound', bm, M['mdMound'], smooth_sides=False)
RX0, RX1 = 2.0, 8.0                                     # the visitors' path up the mound's front
HEAPS = []                                              # heaps of brick spoil at the slopes' feet
for k in range(26):
    i = rng.randrange(n)
    t = rng.uniform(0.1, 0.45)
    x = rings[0][i][0] * (1 - t) + rings[1][i][0] * t
    y = rings[0][i][1] * (1 - t) + rings[1][i][1] * t
    if math.hypot(x, y) > RC - 4.0 or (RX0 - 3.0 < x < RX1 + 3.0 and y < TY0):
        continue
    HEAPS.append((P(x, y, ZM * 0.3 * t).to_tuple(), rng.uniform(1.2, 2.2) * S, 0.3))
blob_cloud('heaps', M['mdMound'], HEAPS)
bm = bmesh.new()
ramp = [(RX0, -34.0, 0.0), (RX1, -34.0, 0.0), (RX1, TY0 + 0.5, ZM), (RX0, TY0 + 0.5, ZM)]
add_prism(bm, [bm.verts.new(P(x, y, z - 1.0)) for x, y, z in ramp], [bm.verts.new(P(x, y, z + 0.2)) for x, y, z in ramp])
finish('ramp', bm, M['mdPath'], smooth_sides=False)

# ------------------------------------------------------------------ the stupa on its platform, the monks' cells beside it
SX, SY = 6.0, 14.0
slab('topPath', M['mdPath'], [(x * S, y * S) for x, y in ((RX0, TY0 + 0.4), (RX1, TY0 + 0.4), (RX1, SY - 16.6), (RX0, SY - 16.6), (RX0, -6.0), (0.4, -6.0), (0.4, -10.0), (RX0, -10.0))],
     G + (ZM - 0.2) * S, G + (ZM + 0.14) * S)
cubes(BRICK, P(SX, SY, ZM + 1.4), (22.0 * S, 22.0 * S, 3.2 * S))
ruin(SX - 10.2, SY - 10.2, SX - 3.0, SY - 10.2, ZM + 3.0, 0.3, 0.9, gaps=0.3)      # the platform's broken parapet
ruin(SX + 3.0, SY - 10.2, SX + 10.2, SY - 10.2, ZM + 3.0, 0.3, 0.9, gaps=0.3)
ruin(SX + 10.2, SY - 10.2, SX + 10.2, SY + 10.2, ZM + 3.0, 0.3, 0.9, gaps=0.3)
ruin(SX - 10.2, SY - 10.2, SX - 10.2, SY + 10.2, ZM + 3.0, 0.3, 0.9, gaps=0.3)
ruin(SX - 10.2, SY + 10.2, SX + 10.2, SY + 10.2, ZM + 3.0, 0.3, 1.0, gaps=0.3)
stupa = lathe('stupa', M['mdStupa'], [(9.2 * S, 0.0), (9.0 * S, 2.4 * S), (8.5 * S, 2.9 * S), (8.3 * S, 5.2 * S), (7.4 * S, 6.0 * S), (6.8 * S, 8.0 * S),
                                      (5.5 * S, 9.0 * S), (4.1 * S, 10.4 * S), (2.2 * S, 11.3 * S), (0.0, 11.6 * S)], P(SX, SY, ZM + 3.1), segs=48, smooth=True)
for v in stupa.data.vertices:                           # eroded: its brick slumped unevenly
    d = Vector((v.co.x - SX * S, v.co.y - SY * S, 0.0))
    if d.length > 1e-6 and v.co.z > G + (ZM + 3.3) * S:
        a = math.atan2(d.y, d.x)
        nz = math.sin(3 * a + 0.7) * 0.5 + math.sin(7 * a + 2.1) * 0.3 + math.sin(11 * a) * 0.2
        v.co += d.normalized() * nz * 0.35 * S
        v.co.z += nz * 0.2 * S
lathe('stupaDrum', M['mdBrick'], [(10.0 * S, 0.0), (10.0 * S, 1.2 * S), (9.2 * S, 1.4 * S), (0.0, 1.4 * S)], P(SX, SY, ZM + 3.05), segs=48)
for j in range(6):                                      # the steps up to the platform
    cubes(BRICK, P(SX, SY - 11.0 - 0.45 - j * 0.9, ZM + (3.2 - j * 0.55) / 2 - 0.05), (5.0 * S, 0.9 * S, (3.2 - j * 0.55 + 0.1) * S))
rooms(19.0, 29.0, 4.0, 26.0, ZM, 4.4, 0.8, 2.4, floor=PAVE)    # the monks' cells

# ------------------------------------------------------------------ the Great Bath, its rooms and verandah
BX0, BX1, BY0, BY1 = -20.0, 0.0, -17.0, 1.0
PX0, PX1, PY0, PY1 = -13.5, -6.5, -14.0, -2.0            # the pool, 7 by 12 metres
DH = 2.4                                                # the floor round it, over the pool's bottom
for x0, x1, y0, y1 in ((BX0 + 0.4, PX0, BY0 + 0.4, BY1 - 0.4), (PX1, BX1 - 0.4, BY0 + 0.4, BY1 - 0.4), (PX0, PX1, BY0 + 0.4, PY0), (PX0, PX1, PY1, BY1 - 0.4)):
    cubes(PAVE, P((x0 + x1) / 2, (y0 + y1) / 2, ZM + DH / 2 - 0.2), ((x1 - x0) * S, (y1 - y0) * S, (DH + 0.4) * S))
cubes(PAVE, P((PX0 + PX1) / 2, (PY0 + PY1) / 2, ZM - 0.05), ((PX1 - PX0) * S, (PY1 - PY0) * S, 0.3 * S))
for end in (-1, 1):                                     # the stairs down at each end, nearly the pool's width
    for j in range(6):
        h = DH * (6 - j) / 6
        y = PY0 + 0.2 + j * 0.4 if end < 0 else PY1 - 0.2 - j * 0.4
        cubes(BRICK, P((PX0 + PX1) / 2, y, ZM + h / 2), ((PX1 - PX0 - 0.8) * S, 0.4 * S, h * S))
for side in range(4):                                   # the verandah's brick piers round the pool
    for t in (range(5) if side % 2 == 0 else range(1, 6)):
        if side == 0:
            x, y = PX0 - 1.6 + t * (PX1 - PX0 + 3.2) / 4, PY0 - 1.8
        elif side == 2:
            x, y = PX0 - 1.6 + t * (PX1 - PX0 + 3.2) / 4, PY1 + 1.8
        elif side == 1:
            x, y = PX1 + 1.6, PY0 - 1.8 + t * (PY1 - PY0 + 3.6) / 6
        else:
            x, y = PX0 - 1.6, PY0 - 1.8 + t * (PY1 - PY0 + 3.6) / 6
        cubes(BRICK, P(x, y, ZM + DH + 0.9), (0.9 * S, 0.9 * S, (1.8 + rng.uniform(-0.6, 0.4)) * S))
ruin(BX0, BY0, BX1, BY0, ZM + DH, 0.8, 1.6, thick=1.1, gaps=0.15)                 # the front walls lower, so the pool shows
ruin(BX1, BY0, BX1, -10.0, ZM + DH, 0.8, 1.6, thick=1.1, gaps=0.1)
ruin(BX1, -6.0, BX1, BY1, ZM + DH, 0.8, 1.6, thick=1.1, gaps=0.1)
ruin(BX0, BY1, BX1, BY1, ZM + DH, 1.2, 2.8, thick=1.1, gaps=0.1)
ruin(BX0, BY0, BX0, BY1, ZM + DH, 1.2, 2.8, thick=1.1, gaps=0.1)
ruin(BX0 + 3.0, BY0, BX0 + 3.0, BY1, ZM + DH, 0.8, 2.0, gaps=0.3)                 # the rooms down its sides
for y in (BY0 + 4.5, BY0 + 9.0, BY0 + 13.5):
    ruin(BX0, y, BX0 + 3.0, y, ZM + DH, 0.8, 2.0)

# ------------------------------------------------------------------ the granary's brick blocks, the "college"
GX0, GY0 = 10.0, -16.0
cubes(PAVE, P(GX0 + 8.6, GY0 + 5.0, ZM + 0.5), (17.2 * S, 10.0 * S, 1.4 * S))
for i in range(4):
    for j in range(2):
        x, y = GX0 + 1.2 + i * 4.2, GY0 + 1.2 + j * 4.2
        cubes(BRICK, P(x + 1.6, y + 1.6, ZM + 1.2 + 1.0), (3.2 * S, 3.2 * S, (2.0 + rng.uniform(-0.5, 0.6)) * S))
rooms(-32.0, -12.0, 6.0, 25.0, ZM, 5.0, 0.8, 2.6, floor=PAVE)
HX0, HX1, HY0, HY1 = -32.0, -23.0, -17.0, -1.0             # the pillared hall: its rows of brick plinths
cubes(PAVE, P((HX0 + HX1) / 2, (HY0 + HY1) / 2, ZM + 0.1), ((HX1 - HX0) * S, (HY1 - HY0) * S, 0.5 * S))
for i in range(3):
    for j in range(5):
        cubes(BRICK, P(HX0 + 1.8 + i * 2.7, HY0 + 1.8 + j * 3.1, ZM + 0.9), (1.1 * S, 1.1 * S, (1.2 + rng.uniform(-0.3, 0.5)) * S))
ruin(HX0, HY0, HX1, HY0, ZM, 0.6, 1.6, gaps=0.25)
ruin(HX0, HY0, HX0, HY1, ZM, 0.8, 2.0, gaps=0.15)
ruin(HX0, HY1, HX1, HY1, ZM, 0.8, 2.0, gaps=0.2)
ruin(HX1, HY0, HX1, HY1, ZM, 0.6, 1.6, gaps=0.35)

# ------------------------------------------------------------------ the lower town: blocks of houses along streets and lanes, wells
FLOORS = bmesh.new()
XS = [(-42.0, -24.0), (-21.0, 1.0), (9.0, 24.0), (27.0, 44.0)]
YS = [(-54.0, -44.0), (-41.5, -32.0)]
for (x0, x1) in XS:
    for (y0, y1) in YS:
        rooms(x0, x1, y0, y1, 0.0, rng.uniform(5.0, 6.5), 0.5, 2.8, floor=FLOORS)
finish('houseFloors', FLOORS, M['mdFloor'], smooth_sides=False)
DRAIN = bmesh.new()                                     # the brick-covered drains down the streets
for y in range(-54, -34, 3):
    if math.hypot(5.0, y) < RC - 3.0:
        cubes(DRAIN, P(5.0, y + 1.0, 0.12), (1.0 * S, 2.6 * S, 0.3 * S))
for x in range(-48, 48, 3):
    if math.hypot(x, -42.75) < RC - 3.0 and not (1.0 < x < 9.0):
        cubes(DRAIN, P(x + 1.0, -42.75, 0.12), (2.6 * S, 0.8 * S, 0.3 * S))
finish('drains', DRAIN, M['mdPaving'], smooth_sides=False)
for k, (x, y, h) in enumerate(((-14.0, -37.0, 4.6), (16.0, -48.0, 5.4), (34.0, -37.0, 4.0), (-32.0, -46.0, 4.8))):
    if math.hypot(x, y) > RC - 4.0:
        continue
    lathe(f'well{k}', M['mdBrick'], [(1.4 * S, 0.0), (1.4 * S, h * S), (0.0, h * S)], P(x, y, -0.2), segs=20)
    lathe(f'wellMouth{k}', M['shadow'], [(0.8 * S, 0.0), (0.8 * S, 0.06 * S), (0.0, 0.06 * S)], P(x, y, h - 0.17), segs=16)
finish('bricks', BRICK, M['mdBrick'], smooth_sides=False)
finish('paving', PAVE, M['mdPaving'], smooth_sides=False)

# ------------------------------------------------------------------ scrub, acacias, visitors
SCRUB = []
for k in range(90):
    x, y = rng.uniform(-55.0, 55.0), rng.uniform(-55.0, 55.0)
    if math.hypot(x, y) > RC - 3.0:
        continue
    if y > 36.0 or x > 39.0 or x < -43.0 or (-31.5 < y < -27.0 and not (RX0 - 3.0 < x < RX1 + 3.0)):
        SCRUB.append((P(x, y, 0.3).to_tuple(), rng.uniform(0.7, 1.4) * S, 0.6))
blob_cloud('scrub', M['mdScrub'], SCRUB)
ACC = []
for k, (x, y) in enumerate(((44.0, 10.0), (26.0, 42.0), (-46.0, 14.0), (-18.0, 44.0), (4.0, 46.0), (45.0, -14.0))):
    if math.hypot(x, y) > RC - 5.0:
        continue
    cylinder(f'acaciaTrunk{k}', M['trunk'], 0.3 * S, 5.0 * S, P(x, y, 0.0), segs=8, r2=0.2 * S)
    for j in range(6):
        a = 2 * math.pi * j / 6 + k
        ACC.append((P(x + 2.0 * math.cos(a), y + 2.0 * math.sin(a), 5.2 + 0.3 * (j % 2)).to_tuple(), rng.uniform(1.8, 2.3) * S, 0.32))
    ACC.append((P(x, y, 5.6).to_tuple(), 2.2 * S, 0.35))
blob_cloud('acacias', M['mdAcacia'], ACC)
for j in range(24):
    zone = rng.random()
    if zone < 0.25:
        x, y, z = rng.uniform(RX0 + 1.0, RX1 - 1.0), rng.uniform(-52.0, -32.0), 0.0
    elif zone < 0.4:
        x, y, z = rng.uniform(-36.0, 36.0), rng.uniform(-31.0, -29.0), 0.0
    elif zone < 0.55:
        x, y = rng.uniform(RX0 + 0.5, RX1 - 0.5), rng.uniform(-32.0, -21.0)
        z = ZM * (y + 34.0) / (TY0 + 34.5) + 0.2
    elif zone < 0.8:
        x, y, z = rng.uniform(RX0 + 0.5, RX1 - 0.5), rng.uniform(TY0 + 1.0, SY - 17.0), ZM + 0.15
    else:
        x, y, z = rng.uniform(PX0 - 1.0, PX1 + 1.0), rng.choice((BY0 + 1.0, BY1 - 1.0)), ZM + DH
    if math.hypot(x, y) > RC - 4.0:
        continue
    c = P(x, y, z)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[j % 6], z=c.z, scale=0.85)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('mohenjo-daro')

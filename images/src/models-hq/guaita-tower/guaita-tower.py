# The Guaita Tower in the high-quality look (hq.py), laid out in metres along Monte Titano's ridge: the
# first of San Marino's three towers on its peak at the edge of the sheer limestone cliff, its outer
# walls with square merlons following the rock, their corner turrets, the gate towards the town, the
# inner ring, the keep with its machicolated parapet and the little turret on top carrying the iron
# feather, the bell tower with its open belfry, the hall, the paved courtyard; the cliff's grey rock
# above the grassy foot with a few trees; the ridge running on to the right; the old town's stone houses and red roofs on the slope towards the gate; cypresses and trees on the
# slopes; people. The Cesta and the Montale, the second and third towers along the ridge, are left out.
# Run: blender -b --factory-startup -P guaita-tower.py -- guaita-tower-1024.png 1024 guaita-tower.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(301)
S = 0.045
TURN = math.radians(-15.0)
R_EDGE = PLINTH_R - 0.04

M['stone'] = cavity(ashlar('titanoStone', '#d4ccb9', '#b4ab98', '#c7bfab', 0.7, 0.34, S, rough=0.85), 0.03, 0.4)
M['keep'] = cavity(ashlar('titanoKeep', '#cbc2ae', '#aba290', '#bfb6a2', 0.65, 0.32, S, rough=0.85), 0.03, 0.4)
M['trim'] = cavity(material('titanoTrim', '#ddd6c5', 0.75, vary='#cfc8b6', vary_scale=24, bump=0.12, bump_scale=260), 0.015, 0.5)
M['rock'] = layered('titanoRock', ['#c2bba9', '#d0c9b8', '#aaa392', '#bdb6a4'], scale=6.0, distortion=6.0, bump=0.8, bump_scale=45.0, axis='Z')
M['court'] = masonry('titanoCourt', '#c9c0ad', '#9a917f', scale=1.0 / (0.8 * S), rough=0.85, vary='#bcb39f')
M['iron'] = material('titanoIron', '#2c2b2a', 0.45, metallic=0.6)
M['roofTile'] = banded(material('titanoTile', '#b85a3b', 0.7, vary='#9f4c32', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.5 * S), strength=0.3)
M['frame'] = material('titanoFrame', '#efe9dc', 0.5)
M['slope'] = material('titanoSlope', '#78a04a', 0.85, vary='#678f3e', vary_scale=5, bump=0.2, bump_scale=200)
HOUSE = [cavity(ashlar(f'titanoHouse{k}', c, '#b3a994', v, 0.8, 0.4, S, rough=0.85), 0.02, 0.45) for k, (c, v) in enumerate((
    ('#e2d9c4', '#d6ccb6'), ('#d8cbb0', '#cbbea3'), ('#ebe3d2', '#ded5c3'), ('#dcc9a2', '#cfbc95')))]


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def interp(pts, x):
    """A smooth curve through (x, value) points."""
    if x <= pts[0][0]:
        return pts[0][1]
    for (xa, va), (xb, vb) in zip(pts, pts[1:]):
        if x <= xb:
            return va + (vb - va) * smooth((x - xa) / (xb - xa))
    return pts[-1][1]


def crenel_path(name, mat, pts, z0, z1, thick, closed=True, merlon=0.95, gap=0.75, mh=1.25):
    """A wall along a path of (x, y) points from z0 to z1, square merlons on top."""
    WALL, MER = bmesh.new(), bmesh.new()
    segs = list(zip(pts, pts[1:] + ([pts[0]] if closed else [])))
    for (xa, ya), (xb, yb) in segs:
        L = math.hypot(xb - xa, yb - ya)
        a = math.atan2(yb - ya, xb - xa)
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        cube(WALL, mx, my, (z0 + z1) / 2, L + thick, thick, z1 - z0, a)
        n = max(1, int((L + gap) / (merlon + gap)))
        for i in range(n):
            u = -L / 2 + L * (i + 0.5) / n
            cube(MER, mx + math.cos(a) * u, my + math.sin(a) * u, z1 + mh / 2, merlon, thick, mh, a)
    finish(name, WALL, mat, smooth_sides=False)
    finish(name + 'Merlons', MER, mat, smooth_sides=False)


def merlon_square(bm, cx, cy, half, z, thick=0.55, merlon=0.9, mh=1.2):
    """Square merlons round the top of a square tower of half-width `half`."""
    for side in range(4):
        a = side * math.pi / 2
        nx, ny = round(math.cos(a)), round(math.sin(a))
        tx_, ty_ = -ny, nx
        n = max(2, int(2 * half / 1.6))
        for i in range(n):
            u = -half + thick / 2 + (2 * half - thick) * i / (n - 1)
            cube(bm, cx + nx * (half - thick / 2) + tx_ * u, cy + ny * (half - thick / 2) + ty_ * u, z + mh / 2,
                 abs(nx) * thick + abs(tx_) * merlon, abs(ny) * thick + abs(ty_) * merlon, mh)


def feather(name, x, y, z, size=1.0):
    """San Marino's iron feather on a rod, the weathervane on top of each tower."""
    cylinder(name + 'Rod', M['iron'], 0.09 * S, 2.6 * size * S, P(x, y, z), segs=8)
    edge = [(0.0, 0.0), (-0.2, 0.55), (-0.27, 1.25), (-0.17, 1.95), (0.05, 2.55), (0.36, 2.95), (0.26, 2.35), (0.28, 1.6), (0.2, 0.8), (0.06, 0.0)]
    bm = bmesh.new()
    zf = z + 2.1 * size
    add_prism(bm, [bm.verts.new(P(x + u * size, y - 0.05, zf + v * size)) for u, v in edge], [bm.verts.new(P(x + u * size, y + 0.05, zf + v * size)) for u, v in edge])
    finish(name, bm, M['iron'], smooth_sides=False)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ Monte Titano: the peak, its cliff towards the camera, the wooded foot, the town's slope
CZ = 18.0                                                             # the peak's level under the fortress
CREST = [(-36.0, 2.0), (-27.0, 6.0), (-15.5, 17.0), (-11.0, 18.0), (13.0, 18.0), (22.0, 15.0), (36.0, 13.0)]
CLIFF_W = [(-26.0, 13.0), (-14.0, 6.0), (-9.0, 3.5), (36.0, 3.5)]


def ye(x):
    return -7.6 + 0.06 * x                                            # the cliff's top edge


def hill_m(x, y):
    c = interp(CREST, x)
    w = interp(CLIFF_W, x)
    front = smooth((y - (ye(x) + 0.6 - w)) / w)
    back = 1.0 - smooth((y - (ye(x) + 12.0)) / 16.0)
    h = c * min(front, back)
    foot = 3.0 * smooth((y - (ye(x) - 26.0)) / 20.0) * min(1.0, back * 1.5)
    return max(h, min(foot, c))


def hill_rim(x, y):
    return smooth((PLINTH_R * 0.985 - math.hypot(x * S, y * S)) / 0.3)


def ground(x, y):
    return hill_m(x, y) * hill_rim(x, y)


def H(x, y):
    return ground(x / S, y / S) * S - 0.002


def pick(z, nz, x, y):
    if z < 0.4 * S:
        return 0
    return 2 if nz < 0.55 and z > 3.3 * S and x > -20.0 * S else 1


terrain('titano', H, [M['grass'], M['slope'], M['rock']], pick, rings=210, segs=600)

# ------------------------------------------------------------------ the Guaita: outer walls on the cliff's edge, the inner ring, the keep, the bell tower
OUTER = [(-13.0, -6.9), (-4.0, -7.9), (6.0, -7.3), (13.5, -5.7), (15.0, -1.0), (12.0, 5.0), (2.0, 6.5), (-9.0, 5.5), (-15.0, 0.0)]
crenel_path('outerWall', M['stone'], OUTER, CZ - 6.0, CZ + 5.5, 1.4)
OCX, OCY = sum(x for x, _ in OUTER) / len(OUTER), sum(y for _, y in OUTER) / len(OUTER)
COURT = [(OCX + (x - OCX) * 0.93, OCY + (y - OCY) * 0.93) for x, y in OUTER]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(x, y, CZ - 3.0)) for x, y in COURT], [bm.verts.new(P(x, y, CZ + 0.15)) for x, y in COURT])
finish('courtyard', bm, M['court'], smooth_sides=False)
TUR = bmesh.new()
for i, (x, y) in enumerate(OUTER):
    if i in (0, 3, 5, 8):
        cube(TUR, x, y, CZ + 0.5, 4.2, 4.2, 15.0)
        merlon_square(TUR, x, y, 2.1, CZ + 8.0)
finish('cornerTurrets', TUR, M['stone'], smooth_sides=False)
SL = []                                                               # arrow slits in the walls and turrets
for (xa, ya), (xb, yb) in zip(OUTER, OUTER[1:] + OUTER[:1]):
    L = math.hypot(xb - xa, yb - ya)
    nx, ny = (yb - ya) / L, -(xb - xa) / L
    if nx * 0.34 + ny * 0.94 > -0.2:
        continue
    for t in (0.33, 0.67):
        p = P(xa + (xb - xa) * t + nx * 0.72, ya + (yb - ya) * t + ny * 0.72, 0)
        SL.append((p.x, p.y, G + (CZ + 2.2) * S, 0.35 * S, 1.5 * S, (nx, ny), 'rect'))
windows('wallSlits', M['shadow'], SL, depth=0.2 * S)
# the gate on the town's side
GX, GY = -14.6, -2.3
block('gateTower', M['stone'], GX - 2.2, GX + 2.4, GY - 2.6, GY + 2.6, CZ - 6.0, CZ + 9.0)
bm = bmesh.new()
merlon_square(bm, GX + 0.1, GY, 2.5, CZ + 9.0)
finish('gateMerlons', bm, M['stone'], smooth_sides=False)
p = P(GX - 2.25, GY, 0)
windows('gateArch', M['shadow'], [(p.x, p.y, G + (CZ - 1.6) * S, 2.2 * S, 3.6 * S, (-1, 0), 'round')], depth=0.3 * S)
windows('gateFrame', M['trim'], [(p.x, p.y, G + (CZ - 1.9) * S, 3.0 * S, 4.2 * S, (-1, 0), 'round')], depth=0.18 * S)
# the inner ring and the keep
INNER = [(-8.5, -5.5), (1.5, -5.9), (2.2, 3.0), (-8.0, 3.3)]
crenel_path('innerWall', M['stone'], INNER, CZ - 1.0, CZ + 5.0, 1.0)
KX, KY, KW = -3.4, -1.3, 3.9
block('keep', M['keep'], KX - KW, KX + KW, KY - KW, KY + KW, CZ - 1.0, CZ + 16.5)
MAC = bmesh.new()
for side in range(4):
    a = side * math.pi / 2
    nx, ny = round(math.cos(a)), round(math.sin(a))
    tx_, ty_ = -ny, nx
    for i in range(7):
        u = -KW + 0.5 + i * (2 * KW - 1.0) / 6
        cube(MAC, KX + nx * (KW + 0.2) + tx_ * u, KY + ny * (KW + 0.2) + ty_ * u, CZ + 16.0, abs(nx) * 0.5 + abs(tx_) * 0.45, abs(ny) * 0.5 + abs(ty_) * 0.45, 1.0)
cube(MAC, KX, KY, CZ + 17.1, 2 * KW + 1.0, 2 * KW + 1.0, 1.2)
merlon_square(MAC, KX, KY, KW + 0.5, CZ + 17.7)
finish('keepParapet', MAC, M['keep'], smooth_sides=False)
block('keepTurret', M['keep'], KX - 1.5, KX + 1.5, KY - 1.5, KY + 1.5, CZ + 17.7, CZ + 21.5)
bm = bmesh.new()
merlon_square(bm, KX, KY, 1.5, CZ + 21.5, thick=0.4, merlon=0.6, mh=0.9)
finish('keepTurretMerlons', bm, M['keep'], smooth_sides=False)
feather('keepFeather', KX, KY, CZ + 21.5, size=1.25)
SLITS = []
for nx, ny in ((0, -1), (-1, 0)):
    for z in (CZ + 4.0, CZ + 8.5, CZ + 13.0):
        p = P(KX + nx * (KW + 0.03), KY + ny * (KW + 0.03), 0)
        SLITS.append((p.x, p.y, G + z * S, 0.55 * S, 1.6 * S, (nx, ny), 'round'))
p = P(KX - 2.3, KY - KW - 0.03, 0)
SLITS.append((p.x, p.y, G + (CZ + 0.2) * S, 1.2 * S, 2.4 * S, (0, -1), 'round'))
windows('keepSlits', M['shadow'], SLITS, depth=0.2 * S)
# the bell tower with its open belfry and pyramid roof
BX, BY, BW = 7.5, 0.0, 2.1
block('bellTower', M['stone'], BX - BW, BX + BW, BY - BW, BY + BW, CZ - 1.0, CZ + 12.5)
BEL = []
for nx, ny in ((0, -1), (-1, 0), (1, 0), (0, 1)):
    p = P(BX + nx * (BW + 0.02), BY + ny * (BW + 0.02), 0)
    BEL.append((p.x, p.y, G + (CZ + 9.0) * S, 1.6 * S, 2.7 * S, (nx, ny), 'round'))
windows('belfry', M['shadow'], BEL, depth=0.2 * S)
lathe('bell', M['bronze'], [(0.0, 0.0), (0.55 * S, 0.0), (0.48 * S, 0.25 * S), (0.36 * S, 0.8 * S), (0.0, 1.0 * S)], P(BX, BY, CZ + 9.4), segs=16, smooth=True)
block('bellCornice', M['trim'], BX - BW - 0.3, BX + BW + 0.3, BY - BW - 0.3, BY + BW + 0.3, CZ + 12.5, CZ + 13.0)
hip_roof('bellRoof', M['roofTile'], BX * S, BY * S, G + (CZ + 13.0) * S, 2 * (BW + 0.3) * S, 2 * (BW + 0.3) * S, 3.0 * S, over=0.15 * S)
# a hall along the back wall
block('hall', M['stone'], -1.0, 11.0, 2.5, 5.3, CZ - 1.0, CZ + 6.0)
gable_roof('hallRoof', M['roofTile'], -1.0 * S, 11.0 * S, 2.5 * S, 5.3 * S, G + (CZ + 6.0) * S, 1.6 * S, over=0.2 * S, along='x')

# ------------------------------------------------------------------ the old town on the slope below the gate: stone houses with red roofs
HW = []
houses = []
tries = 0
while len(houses) < 10 and tries < 8000:
    tries += 1
    x, y = rng.uniform(-32.0, -17.5), rng.uniform(-6.0, 26.0)
    w, d = rng.uniform(6.0, 8.0), rng.uniform(5.5, 7.0)
    xa, xb, ya, yb = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    if max(math.hypot(xx * S, yy * S) for xx in (xa, xb) for yy in (ya, yb)) > R_EDGE - 0.03:
        continue
    if any(xa < hb + 1.0 and xb > ha - 1.0 and ya < kb + 1.0 and yb > ka - 1.0 for ha, hb, ka, kb in houses):
        continue
    gs = [ground(xx, yy) for xx in (xa, xb) for yy in (ya, yb)]
    if max(gs) - min(gs) > 5.0:
        continue
    houses.append((xa, xb, ya, yb))
for k, (xa, xb, ya, yb) in enumerate(houses):
    gs = [ground(xx, yy) for xx in (xa, xb) for yy in (ya, yb)]
    z0, hh = min(gs) - 0.5, max(gs) + rng.choice((5.5, 6.5, 7.5))
    block(f'house{k}', HOUSE[k % len(HOUSE)], xa, xb, ya, yb, z0, hh)
    if k % 3:
        gable_roof(f'houseRoof{k}', M['roofTile'], xa * S, xb * S, ya * S, yb * S, G + hh * S, (yb - ya) * 0.32 * S, over=0.3 * S, along='x')
    else:
        hip_roof(f'houseRoof{k}', M['roofTile'], (xa + xb) / 2 * S, (ya + yb) / 2 * S, G + hh * S, (xb - xa) * S, (yb - ya) * S, (yb - ya) * 0.3 * S, over=0.3 * S)
    n = max(2, int((xb - xa) / 2.4))
    for f in range(3):
        z = hh - 2.3 - f * 2.8
        if z < max(ground(xa, ya), ground(xb, ya)) + 0.6:
            break
        for i in range(n):
            p = P(xa + (xb - xa) * (i + 0.5) / n, ya - 0.04, 0)
            HW.append((p.x, p.y, G + z * S, 0.95 * S, 1.5 * S, (0, -1), 'rect'))
        for v in (0.3, 0.7):
            if z > max(ground(xa, ya), ground(xa, yb)) + 0.6:
                p = P(xa - 0.04, ya + (yb - ya) * v, 0)
                HW.append((p.x, p.y, G + z * S, 0.95 * S, 1.5 * S, (-1, 0), 'rect'))
glazed('townWindows', HW, M['frame'], depth=0.25 * S)

# ------------------------------------------------------------------ trees: a few at the cliff's foot, cypresses and trees on the slopes behind and to the right
placed, tries = 0, 0
while placed < 26 and tries < 6000:
    tries += 1
    x, y = rng.uniform(-33.0, 33.0), rng.uniform(-33.0, 33.0)
    if math.hypot(x * S, y * S) > R_EDGE - 0.1:
        continue
    if any(xa - 2.5 < x < xb + 2.5 and ya - 2.5 < y < yb + 2.5 for xa, xb, ya, yb in houses):
        continue
    if -19.0 < x < 19.0 and -14.0 < y < 9.0:
        continue
    if -12.0 < x < 10.0 and y < -14.0:
        continue
    g = ground(x, y)
    d = 1.0
    sl = math.hypot(ground(x + d, y) - ground(x - d, y), ground(x, y + d) - ground(x, y - d)) / (2 * d)
    if sl > 0.8 or g < 0.3:
        continue
    c = P(x, y, g - 0.3)
    if y > ye(x) and rng.random() < 0.4:
        cypress(f'cypress{placed}', c.x, c.y, h=rng.uniform(8.0, 10.0) * S, r=rng.uniform(1.0, 1.3) * S, z=c.z)
    else:
        tree(f'tree{placed}', c.x, c.y, h=rng.uniform(5.5, 7.5) * S, r=rng.uniform(2.0, 2.7) * S, mat=rng.choice(('leaf', 'leafDark')), z=c.z)
    placed += 1

# ------------------------------------------------------------------ people in the courtyard, on the walls' path and in the town
for k, (x, y) in enumerate(((-9.6, -4.2), (3.5, -3.0), (5.0, 1.5), (-10.5, 2.0), (-18.0, -1.5), (-20.0, 1.5), (-11.0, -1.0), (0.0, -14.0), (6.0, -17.0))):
    z = CZ + 0.15 if -14.0 < x < 14.0 and y > -8.0 else ground(x, y)
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.95)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('guaita-tower')

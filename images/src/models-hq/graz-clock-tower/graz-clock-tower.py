# The Graz Clock Tower in the high-quality look (hq.py), laid out in metres with the old town to the
# south: the Uhrturm on its stone bastion at the Schlossberg's edge, its whitewashed body on a stone
# plinth with its door and little windows, the wooden gallery round it on brackets with its parapet,
# posts and shingled skirt roof, the clock storey's four great dials whose big hand tells the hour and
# the small one the minutes, the cornice, the steep shingled roof flaring at its foot, the open lantern
# with its bell, its cap, the gilt ball and spike; the bastion's battered walls with their cordon and
# parapet, the terrace; the Schlossberg's rock faces and its wooded top, the octagonal bell tower
# among the trees; the old town's coloured houses with their steep red roofs round the square below;
# people. The hill is far lower than the real one, so the tower stands near the town.
# Run: blender -b --factory-startup -P graz-clock-tower.py -- graz-clock-tower-1024.png 1024 graz-clock-tower.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material

setup(top='paving')
rng = random.Random(1560)
S = 0.032
TURN = math.radians(-12.0)
R_EDGE = PLINTH_R - 0.04

M['render'] = material('grazRender', '#f3efe5', 0.8, vary='#e7e1d3', vary_scale=14, bump=0.06, bump_scale=220)
M['trim'] = cavity(material('grazTrim', '#d8cfbd', 0.7, vary='#cbc1ae', vary_scale=24, bump=0.1, bump_scale=260), 0.015, 0.55)
M['bastion'] = cavity(ashlar('grazBastion', '#a99e8b', '#7f7566', '#b6ab97', 1.3, 0.6, S, rough=0.85), 0.03, 0.4)
M['gravel'] = material('grazGravel', '#d3c9b5', 0.9, vary='#c4b9a3', vary_scale=60, bump=0.2, bump_scale=400)
M['rock'] = layered('grazRock', ['#a39a88', '#afa592', '#958d7d', '#a89e8b'], scale=5.0, distortion=7.0, bump=0.8, bump_scale=45.0, axis='Z')
M['hillGrass'] = material('grazGrass', '#6f9c46', 0.85, vary='#5f8c3b', vary_scale=5, bump=0.2, bump_scale=200)
M['setts'] = masonry('grazSetts', '#bdb19e', '#8f8474', scale=1.0 / (1.0 * S), rough=0.85, vary='#ada190')
M['gallery'] = wood_material('grazGallery', '#7d512e', '#57361c')
M['shingle'] = banded(material('grazShingle', '#74382a', 0.75, vary='#5f2d21', vary_scale=14, bump=0.15, bump_scale=200), 'Z', 0.25 / (0.5 * S), strength=0.3)
M['roofTile'] = banded(material('grazTile', '#b8563a', 0.7, vary='#9f4a32', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.5 * S), strength=0.3)
M['dial'] = material('grazDial', '#f8f5ec', 0.4)
M['ink'] = material('grazInk', '#26221f', 0.5)
M['frame'] = material('grazFrame', '#f4efe4', 0.5)
M['bellTower'] = material('grazBellTower', '#efe2c4', 0.85, vary='#e2d4b4', vary_scale=14, bump=0.06, bump_scale=220)
HOUSE = [material(f'grazHouse{k}', c, 0.85, vary=v, vary_scale=16, bump=0.06, bump_scale=220) for k, (c, v) in enumerate((
    ('#ebc98b', '#dfbc7e'), ('#f2dcc6', '#e6cfb8'), ('#dc9370', '#cf8564'), ('#f4f0e6', '#e8e2d5'),
    ('#e8d273', '#dbc566'), ('#c8d9c3', '#bacbb5'), ('#eab9a1', '#dcab93'), ('#d9c2a0', '#ccb593')))]
bpy.data.objects['turf'].data.materials[0] = M['setts']


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def square_lathe(name, mat, cx, cy, z0, profile):
    """A square solid of revolution about (cx, cy) from (half-width, height) pairs in metres."""
    pts = [(h * math.sqrt(2) * S, z * S) for h, z in profile]
    return lathe(name, mat, pts, (0, 0, 0), segs=4, matrix=Matrix.Translation(P(cx, cy, z0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the Schlossberg: rock faces at the front, its wooded top
TX, TY, TZ = 0.0, -8.5, 13.0        # the tower's middle and the terrace's level
K = 1.4                             # the tower drawn larger than the rest, to stand out
TW = 4.25                           # the tower's half-width


def hill_m(mx, my):
    yc = -5.0 + 0.010 * mx * mx                       # the cliff's top edge, curving back at the sides
    face = smooth((my - (yc - 5.5)) / 5.5)
    top = 15.0 + 6.0 * smooth((26.0 - math.hypot(mx * 0.9, my - 16.0)) / 22.0)
    return top * face


def hill_rim(mx, my):
    return smooth((PLINTH_R * 0.985 - math.hypot(mx * S, my * S)) / 0.45)


def H(x, y):
    mx, my = x / S, y / S
    return hill_m(mx, my) * hill_rim(mx, my) * S - 0.002    # the town's flat parts tuck under the turf


def pick(z, nz, x, y):
    if z < 0.4 * S:
        return 0
    return 2 if nz < 0.5 else 1


terrain('schlossberg', H, [M['setts'], M['hillGrass'], M['rock']], pick, rings=200, segs=560)

# ------------------------------------------------------------------ the bastion: battered walls, a cordon, the parapet and the terrace
TOP = [(-13.0, -2.0), (-13.0, -13.0), (-8.0, -19.0), (8.0, -19.0), (13.0, -13.0), (13.0, -2.0)]
FOOT = [(-14.4, -2.0), (-14.4, -13.6), (-8.6, -20.4), (8.6, -20.4), (14.4, -13.6), (14.4, -2.0)]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(x, y, -0.1)) for x, y in FOOT], [bm.verts.new(P(x, y, TZ)) for x, y in TOP])
finish('bastion', bm, M['bastion'], smooth_sides=False)
INSET = [(-12.4, -2.0), (-12.4, -12.75), (-7.75, -18.4), (7.75, -18.4), (12.4, -12.75), (12.4, -2.0)]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(x, y, TZ - 0.2)) for x, y in INSET], [bm.verts.new(P(x, y, TZ + 0.12)) for x, y in INSET])
finish('terrace', bm, M['gravel'], smooth_sides=False)
PAR, COR = bmesh.new(), bmesh.new()
for (xa, ya), (xb, yb) in zip(TOP, TOP[1:]):
    L = math.hypot(xb - xa, yb - ya)
    a = math.atan2(yb - ya, xb - xa)
    nx, ny = math.sin(a), -math.cos(a)                            # outward, for the edges going round clockwise
    mx, my = (xa + xb) / 2, (ya + yb) / 2
    cube(PAR, mx - nx * 0.3, my - ny * 0.3, TZ + 0.6, L + 0.6, 0.6, 1.2, a)
    cube(COR, mx - nx * 0.3, my - ny * 0.3, TZ + 1.3, L + 0.8, 0.8, 0.2, a)
    cube(COR, mx + nx * 0.05, my + ny * 0.05, TZ - 1.0, L + 0.6, 0.5, 0.45, a)   # the cordon
finish('parapet', PAR, M['bastion'], smooth_sides=False)
finish('parapetCope', COR, M['trim'], smooth_sides=False)

# ------------------------------------------------------------------ the Uhrturm (built at the set's scale, then drawn K times larger about its foot)
TOWER_BEFORE = set(bpy.data.objects)
block('towerPlinth', M['bastion'], TX - TW - 0.3, TX + TW + 0.3, TY - TW - 0.3, TY + TW + 0.3, TZ - 0.1, TZ + 0.9)
block('towerBody', M['render'], TX - TW, TX + TW, TY - TW, TY + TW, TZ + 0.9, TZ + 24.0)
QU = bmesh.new()                                                  # stone quoins up the corners
for sx in (-1, 1):
    for sy in (-1, 1):
        for k in range(22):
            z = TZ + 1.0 + k * 1.05
            if 12.4 < z - TZ < 17.6 or z - TZ > 22.6:
                continue
            l = 1.1 if k % 2 else 0.75
            cube(QU, TX + sx * (TW - l / 2 + 0.06), TY + sy * (TW + 0.03), z + 0.25, l, 0.06 + 0.06, 0.5)
            cube(QU, TX + sx * (TW + 0.03), TY + sy * (TW - (1.85 - l) / 2 + 0.06), z + 0.25, 0.12, 1.85 - l, 0.5)
finish('quoins', QU, M['trim'], smooth_sides=False)
OPEN, DOOR = [], []
for nx, ny in ((0, -1), (-1, 0), (1, 0), (0, 1)):
    for z, h in ((4.6, 1.5), (9.0, 1.5)):
        p = P(TX + nx * (TW + 0.02), TY + ny * (TW + 0.02), 0)
        OPEN.append((p.x, p.y, G + (TZ + z) * S, 0.85 * S, h * S, (nx, ny), 'round'))
p = P(TX, TY - TW - 0.32, 0)
DOOR.append((p.x, p.y, G + (TZ + 0.1) * S, 1.5 * S, 2.7 * S, (0, -1), 'round'))
glazed('towerWindows', OPEN, M['frame'], depth=0.25 * S, bars=False)
glazed('towerDoor', DOOR, M['trim'], glass=M['door'], depth=0.3 * S, bars=False)
# the wooden gallery: floor on brackets, a parapet of boards, posts, and its shingled skirt roof
GH = 6.0                                                          # the gallery's half-width
GZ = TZ + 13.0
block('galleryFloor', M['gallery'], TX - GH, TX + GH, TY - GH, TY + GH, GZ, GZ + 0.35)
WOOD = bmesh.new()
for side in range(4):
    a = side * math.pi / 2
    nx, ny = round(math.cos(a)), round(math.sin(a))
    tx_, ty_ = -ny, nx
    for u in (-3.0, 0.0, 3.0):                                    # the brackets
        cube(WOOD, TX + nx * (TW + 0.8) + tx_ * u, TY + ny * (TW + 0.8) + ty_ * u, GZ - 0.5, abs(nx) * 1.6 + abs(tx_) * 0.35, abs(ny) * 1.6 + abs(ty_) * 0.35, 1.0)
    cube(WOOD, TX + nx * (GH - 0.1), TY + ny * (GH - 0.1), GZ + 0.9, abs(nx) * 0.2 + abs(tx_) * 2 * GH, abs(ny) * 0.2 + abs(ty_) * 2 * GH, 1.1)
    cube(WOOD, TX + nx * (GH - 0.1), TY + ny * (GH - 0.1), GZ + 1.55, abs(nx) * 0.35 + abs(tx_) * 2 * GH, abs(ny) * 0.35 + abs(ty_) * 2 * GH, 0.2)
    for i in range(9):
        u = -GH + 0.15 + i * (2 * GH - 0.3) / 8
        cube(WOOD, TX + nx * (GH - 0.15) + tx_ * u, TY + ny * (GH - 0.15) + ty_ * u, GZ + 1.5, 0.26, 0.26, 2.3)
finish('galleryWood', WOOD, M['gallery'], smooth_sides=False)
square_lathe('galleryRoof', M['shingle'], TX, TY, 0, [(GH + 0.4, GZ + 2.55), (GH + 0.4, GZ + 2.75), (GH - 0.6, GZ + 3.55), (TW + 0.06, GZ + 4.5), (TW + 0.06, GZ + 4.55)])
# the clock storey's four dials
for side in range(4):
    a = side * math.pi / 2 - math.pi / 2
    n = Vector((round(math.cos(a)), round(math.sin(a)), 0))
    t = Vector((-n.y, n.x, 0))
    C = P(TX + n.x * TW, TY + n.y * TW, TZ + 20.6)
    B = Matrix(((t.x * S, n.x * S, 0, 0), (t.y * S, n.y * S, 0, 0), (0, 0, S, 0), (0, 0, 0, 1)))
    rot = n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    cylinder(f'dial{side}', M['dial'], 2.75 * S, 0.14 * S, (0, 0, 0), segs=48, matrix=Matrix.Translation(C) @ rot)
    annulus(f'dialRim{side}', M['ink'], 2.9 * S, 2.62 * S, 0.0, 0.24 * S, segs=48, matrix=Matrix.Translation(C) @ rot)
    annulus(f'dialRing{side}', M['ink'], 1.62 * S, 1.52 * S, 0.0, 0.2 * S, segs=40, matrix=Matrix.Translation(C) @ rot)
    MK, HD = bmesh.new(), bmesh.new()
    for k in range(12):
        phi = 2 * math.pi * k / 12
        L = 0.75 if k % 3 == 0 else 0.5
        bmesh.ops.create_cube(MK, size=1.0, matrix=Matrix.Translation(C) @ B @ Matrix.Translation((math.sin(phi) * 2.1, 0.2, math.cos(phi) * 2.1)) @ Matrix.Rotation(phi, 4, 'Y') @ Matrix.Diagonal((0.24, 0.12, L, 1)))
    finish(f'dialMarks{side}', MK, M['ink'], smooth_sides=False)
    for phi, L, w, off in ((math.radians(300), 2.25, 0.36, 0.32), (math.radians(62), 1.45, 0.22, 0.42)):   # the big hand tells the hour
        bmesh.ops.create_cube(HD, size=1.0, matrix=Matrix.Translation(C) @ B @ Matrix.Translation((math.sin(phi) * (L / 2 - 0.25), off, math.cos(phi) * (L / 2 - 0.25))) @ Matrix.Rotation(phi, 4, 'Y') @ Matrix.Diagonal((w, 0.08, L, 1)))
    finish(f'dialHands{side}', HD, M['gold'], smooth_sides=False)
    cylinder(f'dialBoss{side}', M['gold'], 0.3 * S, 0.5 * S, (0, 0, 0), segs=16, matrix=Matrix.Translation(C) @ rot)
block('cornice', M['trim'], TX - TW - 0.35, TX + TW + 0.35, TY - TW - 0.35, TY + TW + 0.35, TZ + 23.9, TZ + 24.6)
block('corniceBand', M['trim'], TX - TW - 0.12, TX + TW + 0.12, TY - TW - 0.12, TY + TW + 0.12, TZ + 23.3, TZ + 23.9)
# the roof, flaring at its foot, and the lantern with its bell, cap, ball and spike
square_lathe('roof', M['shingle'], TX, TY, 0, [(TW + 0.75, TZ + 24.55), (TW + 0.75, TZ + 24.75), (TW - 0.3, TZ + 25.7), (2.7, TZ + 27.6), (1.65, TZ + 30.0), (0.95, TZ + 32.6), (0.95, TZ + 32.7)])
cylinder('lanternFloor', M['trim'], 1.2 * S, 0.25 * S, P(TX, TY, TZ + 32.6), segs=8)
LP = bmesh.new()
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    bmesh.ops.create_cone(LP, cap_ends=True, segments=8, radius1=0.12 * S, radius2=0.12 * S, depth=1.9 * S, matrix=Matrix.Translation(P(TX + 0.95 * math.cos(a), TY + 0.95 * math.sin(a), TZ + 33.8)))
finish('lanternPosts', LP, M['trim'], smooth_sides=True)
lathe('lanternBell', M['bronze'], [(0.0, 0.0), (0.62 * S, 0.0), (0.55 * S, 0.25 * S), (0.42 * S, 0.8 * S), (0.3 * S, 1.05 * S), (0.0, 1.12 * S)], P(TX, TY, TZ + 33.0), segs=20, smooth=True)
cylinder('lanternCap', M['trim'], 1.25 * S, 0.3 * S, P(TX, TY, TZ + 34.75), segs=8)
lathe('lanternDome', M['shingle'], [(1.15 * S, 0.0), (1.05 * S, 0.35 * S), (0.75 * S, 0.8 * S), (0.3 * S, 1.25 * S), (0.12 * S, 1.45 * S), (0.0, 1.5 * S)], P(TX, TY, TZ + 35.05), segs=8, smooth=True)
cylinder('spike', M['gold'], 0.07 * S, 2.2 * S, P(TX, TY, TZ + 36.4), segs=8, r2=0.03 * S)
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.3 * S, matrix=Matrix.Translation(P(TX, TY, TZ + 37.0)))
finish('ball', bm, M['gold'], smooth_all=True)
foot = P(TX, TY, TZ)
SC = Matrix.Translation(foot) @ Matrix.Scale(K, 4) @ Matrix.Translation(-foot)
for ob in set(bpy.data.objects) - TOWER_BEFORE:
    ob.matrix_world = SC @ ob.matrix_world

# ------------------------------------------------------------------ the octagonal bell tower among the trees
BX, BY = 24.0, 25.0
BZ = hill_m(BX, BY) * hill_rim(BX, BY) - 0.8
lathe('bellTowerBody', M['bellTower'], [(3.1 * S, 0.0), (3.1 * S, 12.0 * S)], P(BX, BY, BZ), segs=8)
lathe('bellTowerCornice', M['trim'], [(3.35 * S, 0.0), (3.35 * S, 0.6 * S)], P(BX, BY, BZ + 12.0), segs=8)
lathe('bellTowerRoof', M['shingle'], [(3.5 * S, 0.0), (3.4 * S, 0.5 * S), (2.6 * S, 1.8 * S), (1.2 * S, 3.4 * S), (0.5 * S, 4.6 * S), (0.0, 5.6 * S)], P(BX, BY, BZ + 12.6), segs=8, smooth=False)
cylinder('bellTowerSpike', M['gold'], 0.06 * S, 1.6 * S, P(BX, BY, BZ + 18.0), segs=8)
BO = []
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    r = 3.1 * math.cos(math.pi / 8)
    p = P(BX + r * math.cos(a), BY + r * math.sin(a), 0)
    BO.append((p.x, p.y, G + (BZ + 8.4) * S, 1.0 * S, 2.4 * S, (math.cos(a), math.sin(a)), 'round'))
windows('bellTowerOpenings', M['shadow'], BO, depth=0.3 * S)

# ------------------------------------------------------------------ the Schlossberg's trees, kept clear of the tower
placed = 0
tries = 0
while placed < 46 and tries < 4000:
    tries += 1
    x, y = rng.uniform(-44.0, 44.0), rng.uniform(-8.0, 44.0)
    if math.hypot(x * S, y * S) > R_EDGE - 0.12:
        continue
    if abs(x - TX) < 15.0 and y < 4.0:
        continue
    if math.hypot(x - BX, y - BY) < 6.5:
        continue
    h0 = hill_m(x, y) * hill_rim(x, y)
    if h0 < 9.0:
        continue
    d = 1.0
    sl = math.hypot(hill_m(x + d, y) * hill_rim(x + d, y) - hill_m(x - d, y) * hill_rim(x - d, y),
                    hill_m(x, y + d) * hill_rim(x, y + d) - hill_m(x, y - d) * hill_rim(x, y - d)) / (2 * d)
    if sl > 0.9:
        continue
    c = P(x, y, h0 - 0.5)
    tree(f'tree{placed}', c.x, c.y, h=rng.uniform(8.0, 11.5) * S, r=rng.uniform(2.8, 3.8) * S, mat=rng.choice(('leaf', 'leafDark', 'leaf')), z=c.z)
    placed += 1
BUSH = []                                                         # bushes clinging to the rock faces at the sides
tries = 0
while len(BUSH) < 70 and tries < 6000:
    tries += 1
    x, y = rng.uniform(-46.0, 46.0), rng.uniform(-12.0, 46.0)
    if math.hypot(x * S, y * S) > R_EDGE - 0.06 or (abs(x) < 17.0 and y < 2.0):
        continue
    h0 = hill_m(x, y) * hill_rim(x, y)
    if not 1.5 < h0 < 14.0:
        continue
    r = rng.uniform(1.0, 1.8)
    BUSH.append((tuple(P(x, y, h0 + r * 0.3)), r * S, 0.75))
blob_cloud('bushes', M['leafDark'], BUSH, subdivisions=1)

# ------------------------------------------------------------------ the old town below: coloured houses with steep red roofs round the square
HW, HDR = [], []
k = 0
for (x0, x1, y0, tall) in ((-25.0, -13.0, -37.0, 1), (9.0, 25.0, -37.0, 1), (-37.0, -19.5, -25.0, 0), (18.5, 37.0, -25.0, 0)):
    x = x0
    while x < x1 - 4.0:
        w = rng.uniform(5.5, 8.0)
        xa, xb = x, min(x + w, x1)
        if x1 - xb < 4.0:
            xb = x1
        x = xb + 0.15
        d = rng.uniform(10.0, 11.5)
        ya, yb = y0, y0 + d
        if max(math.hypot(xx * S, yy * S) for xx in (xa, xb) for yy in (ya, yb)) > R_EDGE - 0.03:
            continue
        hh = rng.choice((10.5, 12.0, 13.5) if tall else (9.0, 10.5))
        mat = HOUSE[k % len(HOUSE)]
        block(f'house{k}', mat, xa, xb, ya, yb, -0.3, hh)
        block(f'houseBand{k}', M['trim'], xa - 0.1, xb + 0.1, ya - 0.1, yb + 0.1, hh - 0.5, hh)
        gable_roof(f'houseRoof{k}', M['roofTile'], xa * S, xb * S, ya * S, yb * S, G + hh * S, (yb - ya) * 0.5 * S, over=0.35 * S, along='x')
        n = max(2, int((xb - xa) / 2.3))
        for f in range(int(hh / 3.2)):
            for i in range(n):
                u = xa + (xb - xa) * (i + 0.5) / n
                p = P(u, ya - 0.04, 0)
                if f == 0 and i == 0:
                    HDR.append((p.x, p.y, G, 1.3 * S, 2.6 * S, (0, -1), 'round'))
                    continue
                HW.append((p.x, p.y, G + (f * 3.2 + 0.9) * S, 1.1 * S, 1.75 * S, (0, -1), 'rect'))
        if xa == x0:                                             # the row's end towards the camera
            for f in range(int(hh / 3.2)):
                for v in (0.3, 0.7):
                    p = P(xa - 0.04, ya + (yb - ya) * v, 0)
                    HW.append((p.x, p.y, G + (f * 3.2 + 0.9) * S, 1.1 * S, 1.75 * S, (-1, 0), 'rect'))
        k += 1
glazed('townWindows', HW, M['frame'], depth=0.25 * S)
glazed('townDoors', HDR, M['frame'], glass=M['door'], depth=0.3 * S, bars=False)

# ------------------------------------------------------------------ people on the terrace, the square and the street
for k, (x, y, z) in enumerate(((-9.5, -15.0, TZ + 0.12), (8.8, -14.5, TZ + 0.12), (-10.6, -6.5, TZ + 0.12), (10.4, -5.5, TZ + 0.12), (-3.0, -17.3, TZ + 0.12),
                               (3.6, -17.1, TZ + 0.12), (-4.0, -28.0, 0.0), (2.0, -32.0, 0.0), (6.5, -24.0, 0.0), (-8.0, -36.0, 0.0), (0.5, -21.0, 0.0),
                               (-12.0, -21.0, 0.0), (14.0, -20.0, 0.0))):
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.7)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('graz-clock-tower')

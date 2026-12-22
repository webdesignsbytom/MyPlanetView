# The Basilica of Notre-Dame de Fourvière in the high-quality look (hq.py), laid out in metres on top of
# its hill and turned to face the camera: the white basilica, its four octagonal corner towers with their
# corbelled tops and battlements, the porch of four granite columns under its sculpted pediment, the
# loggia and the gable over it, the long slate roof, the apse with St Michael on its roof (the scanned
# St Michael, CUNO jiannibang, CC BY 4.0, in _sources/st-michael/); beside it the old chapel and its bell
# tower with the golden Virgin on its dome (the scanned Madonnina, UBICA.srl, CC BY 4.0, in
# _sources/madonnina/), and behind, the little iron tower (drawn at well under half its height); the esplanade and
# its balustrade, the hill's wooded gardens falling away with the path zigzagging down, and at the foot
# Vieux Lyon's coloured houses along the quay of the Saône; people.
# Run: blender -b --factory-startup -P fourviere.py -- fourviere-1024.png 1024 fourviere.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1872)
M['stoneW'] = material('fourviereStone', '#f2ede3', 0.6, vary='#e6e0d3', vary_scale=18, bump=0.08, bump_scale=200)
M['stoneS'] = material('fourviereShade', '#dcd5c6', 0.65, vary='#d0c8b8', vary_scale=18, bump=0.08, bump_scale=200)
M['granite'] = material('fourviereGranite', '#b28c84', 0.4, vary='#9c766f', vary_scale=70, bump=0.1, bump_scale=600)
M['slate'] = banded(material('fourviereSlate', '#59626e', 0.55, vary='#4d5661', vary_scale=14), 'Z', 140.0, 0.25)
M['relief'] = material('fourviereRelief', '#cbc0ab', 0.7, vary='#bdb29c', vary_scale=60, bump=0.6, bump_scale=160)
M['verdigris'] = material('chapelCopper', '#5f9a86', 0.5, vary='#538a77', vary_scale=20, metallic=0.3)
M['iron'] = material('ironTower', '#8a8e95', 0.45, metallic=0.5)
M['hillLawn'] = material('fourviereLawn', '#6f9c45', 0.85, vary='#63903f', vary_scale=20, bump=0.15, bump_scale=200)
M['esplanade'] = masonry('fourviereEsplanade', '#d8d1c3', '#aea797', scale=90, rough=0.85, vary='#ccc5b6')
M['quay'] = masonry('saoneQuay', '#c9c2b4', '#a19a8c', scale=70, rough=0.85, vary='#bdb6a8')
M['path'] = material('gardenPath', '#d9cdb4', 0.9, vary='#cdc1a8', vary_scale=20, bump=0.15, bump_scale=300)
M['saone'] = material('saone', '#3d7287', 0.07, vary='#4a8197', vary_scale=5, bump=0.04, bump_scale=40, coat=0.75)
M['roofTile'] = banded(material('lyonTile', '#b8603e', 0.7, vary='#a55236', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 300.0, strength=0.3)
HOUSE = [material(f'lyonHouse{k}', c, 0.85, vary=v, vary_scale=16, bump=0.08, bump_scale=200) for k, (c, v) in enumerate((
    ('#e3a35a', '#d6964f'), ('#e8c27a', '#dcb46c'), ('#d9826a', '#cc755e'), ('#f0dca8', '#e4cf9b'), ('#c9744c', '#bc6842'), ('#e6b48c', '#d9a77f'), ('#efe3c8', '#e2d6bb')))]

S = 0.017               # metres to the tile's units
SH = 0.0135             # the houses' metres
FY = -0.25              # the basilica's front wall on the tile (before the turn)
HILL = 0.3              # the hilltop above the turf
ZT = G + HILL
TURN = math.radians(-32.0)
BROW = FY - 20.0 * S    # where the esplanade ends and the hill falls
QUAY_Y = -1.04          # the hill's foot, behind the houses
FRONT_Y = -1.17        # the houses' fronts
RIVER_Y = -1.22         # the quay's edge


def P(x, y, z):
    """A point x metres across, y metres back from the basilica's front, z above the hilltop."""
    return Vector((x * S, FY + y * S, ZT + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def unturn(x, y):
    c, s_ = math.cos(-TURN), math.sin(-TURN)
    return x * c - y * s_, x * s_ + y * c


def H(x, y):
    rim = smooth((1.47 - math.hypot(x, y)) / 0.2)
    if y >= BROW:
        h = HILL
    elif y > QUAY_Y:
        h = 0.012 + (HILL - 0.012) * smooth((y - QUAY_Y) / (BROW - QUAY_Y))
    elif y > RIVER_Y:
        h = 0.012
    else:
        return 0.006                    # the Saône's surface, the ground's own out to the rim
    return h * rim


def pick(z, nz, x, y):
    if y < RIVER_Y and z < 0.0061:
        return 3
    if y >= BROW - 0.004 and z > HILL * 0.97:
        return 0 if abs(x) < 0.56 and y < FY + 0.1 else 1
    return 2 if y < QUAY_Y + 0.01 else 1


ground_tile(lambda x, y: H(*unturn(x, y)), [M['esplanade'], M['hillLawn'], M['quay'], M['saone']], lambda z, nz, x, y: pick(z, nz, *unturn(x, y)), rings=360, segs=1000)
GROUND_Z = lambda x, y: G + H(x, y)
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the Saône and its quay, Vieux Lyon's houses along it
QW = bmesh.new()                                         # the quay wall
for k in range(60):
    x0, x1 = -1.5 + 3.0 * k / 60, -1.5 + 3.0 * (k + 1) / 60
    if max(math.hypot(x0, RIVER_Y), math.hypot(x1, RIVER_Y)) > 1.45:
        continue
    bmesh.ops.create_cube(QW, size=1.0, matrix=Matrix.Translation(((x0 + x1) / 2, RIVER_Y + 0.004, G + 0.006)) @ Matrix.Diagonal((x1 - x0, 0.008, 0.02, 1)))
finish('quayWall', QW, M['quay'], smooth_sides=False)
x = -1.0
k = 0
WIN, DOORS = [], []
while x < 1.0:
    w = rng.uniform(0.075, 0.115)
    if max(math.hypot(x, FRONT_Y), math.hypot(x + w, FRONT_Y)) < 1.42 and math.hypot(x + w / 2, QUAY_Y - 0.02) < 1.42:
        floors = rng.choice((4, 4, 5, 5, 6))
        h = floors * 3.2 * SH
        d = QUAY_Y + 0.02 - FRONT_Y
        z0 = G + 0.012
        box(f'house{k}', HOUSE[k % len(HOUSE)], (x + w / 2, FRONT_Y + d / 2, z0 + h / 2), (w - 0.002, d, h), bevel=0.0015)
        hip_roof(f'houseRoof{k}', M['roofTile'], x + w / 2, FRONT_Y + d / 2, z0 + h, w + 0.004, d + 0.004, 0.022, over=0.006)
        box(f'houseCornice{k}', M['stoneS'], (x + w / 2, FRONT_Y - 0.002, z0 + h - 0.004), (w - 0.002, 0.006, 0.006), bevel=0.0)
        n = max(2, round(w / (2.6 * SH)))
        for f in range(1, floors):
            for i in range(n):
                wx = x + w * (i + 0.5) / n
                WIN.append((wx, FRONT_Y - 0.0005, z0 + f * 3.2 * SH + 0.8 * SH, 1.0 * SH, 1.6 * SH, (0, -1), 'rect'))
        DOORS.append((x + w * 0.5, FRONT_Y - 0.0005, z0, 1.6 * SH, 2.4 * SH, (0, -1), 'round'))
        k += 1
    x += w
glazed('houseWindows', WIN, M['white'], depth=0.25 * SH)
glazed('houseDoors', DOORS, M['stoneS'], glass=M['wood'], depth=0.3 * SH, bars=False)
for k in range(14):                                     # the quay's plane trees
    x = -1.0 + 2.0 * k / 13
    y = (FRONT_Y + RIVER_Y) / 2
    if math.hypot(x, y) > 1.4:
        continue
    tree(f'quayTree{k}', x, y, h=0.09, r=0.024, z=G + 0.012)
for k in range(10):
    x = rng.uniform(-0.9, 0.9)
    y = rng.uniform(RIVER_Y + 0.008, FRONT_Y - 0.008)
    person(f'quayPerson{k}', x, y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[k % 5], z=G + 0.012, scale=0.6)

# ------------------------------------------------------------------ the hill: the gardens' trees, the path zigzagging down, the esplanade's balustrade
ZIG = [(-0.42, BROW), (0.3, -0.72), (-0.36, -0.86), (0.28, -0.98), (0.05, QUAY_Y - 0.01)]
PATHS = bmesh.new()
for (xa, ya), (xb, yb) in zip(ZIG, ZIG[1:]):
    n = int(math.hypot(xb - xa, yb - ya) / 0.012) + 1
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        pa = Vector((xa + (xb - xa) * t0, ya + (yb - ya) * t0, 0))
        pb = Vector((xa + (xb - xa) * t1, ya + (yb - ya) * t1, 0))
        pa.z, pb.z = GROUND_Z(pa.x, pa.y) + 0.003, GROUND_Z(pb.x, pb.y) + 0.003
        d = pb - pa
        bmesh.ops.create_cube(PATHS, size=1.0, matrix=Matrix.Translation((pa + pb) / 2) @ d.normalized().to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal((0.024, d.length + 0.004, 0.006, 1)))
finish('gardenPath', PATHS, M['path'], smooth_sides=False)


def near_path(x, y):
    for (xa, ya), (xb, yb) in zip(ZIG, ZIG[1:]):
        a, b, p = Vector((xa, ya)), Vector((xb, yb)), Vector((x, y))
        t = max(0.0, min(1.0, (p - a).dot(b - a) / (b - a).length_squared))
        if (a + (b - a) * t - p).length < 0.035:
            return True
    return False


trees, trees2 = [], []
for k in range(7000):
    x, y = rng.uniform(-1.45, 1.45), rng.uniform(QUAY_Y + 0.02, BROW - 0.035)
    if math.hypot(x, y) > 1.38 or near_path(x, y) or rng.random() > 0.4:
        continue
    r = rng.uniform(0.024, 0.036)
    (trees if rng.random() < 0.6 else trees2).append(((x, y, GROUND_Z(x, y) + r * 0.85), r, 0.95))
for k in range(5000):                                   # trees on the hilltop round the basilica
    x, y = rng.uniform(-1.45, 1.45), rng.uniform(BROW, 1.45)
    if math.hypot(x, y) > 1.36 or (abs(x) < 0.58 and y < FY + 0.12) or (abs(x) < 0.42 and y < FY + 1.36) or (-0.66 < x < -0.3 and y < FY + 0.58) or (0.6 < x < 0.92 and 0.78 < y < 1.12) or rng.random() > 0.25:
        continue
    r = rng.uniform(0.024, 0.036)
    (trees if rng.random() < 0.6 else trees2).append(((x, y, GROUND_Z(x, y) + r * 0.85), r, 0.95))
blob_cloud('hillTrees', M['leaf'], trees)
blob_cloud('hillTreesDark', M['leafDark'], trees2)
BAL = bmesh.new()                                       # the esplanade's balustrade along the brow
for k in range(40):
    x0, x1 = -0.56 + 1.12 * k / 40, -0.56 + 1.12 * (k + 1) / 40
    if abs((x0 + x1) / 2 + 0.42) < 0.02:
        continue
    bmesh.ops.create_cube(BAL, size=1.0, matrix=Matrix.Translation(((x0 + x1) / 2, BROW + 0.004, ZT + 0.006)) @ Matrix.Diagonal((x1 - x0, 0.006, 0.014, 1)))
finish('balustrade', BAL, M['stoneW'], smooth_sides=False)

# ------------------------------------------------------------------ the basilica: the body, its side walls and windows
TX, TYF, TYB, TA = 14.0, 4.0, 58.0, 4.8                 # the towers' centres and apothem
block('body', M['stoneW'], -12.5, 12.5, 0.0, 62.0, -0.3, 28.0)
block('bodyCornice', M['stoneS'], -13.0, 13.0, 8.8, 53.2, 27.6, 28.6)
block('bodyBalustrade', M['stoneW'], -12.9, 12.9, 8.8, 53.2, 28.5, 29.8)
block('plinthCourse', M['stoneS'], -12.9, 12.9, 8.8, 53.2, -0.3, 1.6)
SIDE = []
for sx in (-1, 1):
    for k in range(6):
        y = 12.5 + k * 7.6
        block(f'pilaster{sx}{k}', M['stoneS'], sx * 12.5 - 0.5, sx * 12.5 + 0.5, y - 4.4, y - 3.2, 1.6, 27.6)
        c = P(sx * 12.52, y, 0)
        SIDE.append((c.x, c.y, ZT + 13.0 * S, 3.0 * S, 10.0 * S, (sx, 0), 'round'))
        SIDE.append((c.x, c.y, ZT + 4.0 * S, 2.0 * S, 4.6 * S, (sx, 0), 'round'))
    block(f'pilasterLast{sx}', M['stoneS'], sx * 12.5 - 0.5, sx * 12.5 + 0.5, 52.0, 53.2, 1.6, 27.6)
glazed('sideWindows', SIDE, M['stoneS'], depth=0.35 * S)
gable_roof('roof', M['slate'], -12.6 * S, 12.6 * S, FY + 1.6 * S, FY + 60.0 * S, ZT + 29.6 * S, 8.4 * S, over=0.4 * S, along='y')

# ------------------------------------------------------------------ the front: the porch, its columns and pediment, the loggia, the gable
block('front', M['stoneW'], -9.4, 9.4, -0.2, 1.8, -0.3, 30.0)
block('porchFloor', M['stoneS'], -9.6, 9.6, -10.4, 0.0, -0.3, 1.0)
for j in range(3):
    block(f'porchStair{j}', M['stoneS'], -9.0 + j * 0.01, 9.0 - j * 0.01, -11.6 + j * 0.4, -10.3, -0.3, 0.33 * (j + 1))
for k, x in enumerate((-8.0, -2.9, 2.9, 8.0)):
    c = P(x, -8.6, 1.0)
    lathe(f'columnBase{k}', M['stoneS'], [(1.15 * S, 0.0), (1.15 * S, 0.7 * S), (0.95 * S, 1.0 * S)], (c.x, c.y, c.z), segs=24)
    cylinder(f'column{k}', M['granite'], 0.8 * S, 11.4 * S, (c.x, c.y, c.z + 1.0 * S), segs=24, r2=0.72 * S)
    lathe(f'columnCapital{k}', M['stoneW'], [(0.74 * S, 0.0), (0.9 * S, 0.6 * S), (1.2 * S, 1.4 * S), (1.2 * S, 1.6 * S)], (c.x, c.y, c.z + 12.4 * S), segs=24, smooth=True)
for sx in (-1, 1):                                      # the porch's side piers
    block(f'porchPier{sx}', M['stoneW'], *sorted((sx * 8.0, sx * 9.4)), -5.0, 0.0, 1.0, 14.0)
block('entablature', M['stoneW'], -9.8, 9.8, -9.8, 0.0, 14.0, 16.4)
block('frieze', M['relief'], -9.6, 9.6, -9.9, -9.7, 14.5, 15.6)
bm = bmesh.new()
tri = [(-10.2, 16.3), (10.2, 16.3), (0.0, 22.2)]
add_prism(bm, [bm.verts.new(P(x, -10.0, z)) for x, z in tri], [bm.verts.new(P(x, 0.2, z)) for x, z in tri])
finish('pediment', bm, M['stoneW'], smooth_sides=False)
bm = bmesh.new()
tri = [(-8.0, 17.1), (8.0, 17.1), (0.0, 21.2)]
add_prism(bm, [bm.verts.new(P(x, -10.12, z)) for x, z in tri], [bm.verts.new(P(x, -9.9, z)) for x, z in tri])
finish('tympanum', bm, M['relief'], smooth_sides=False)
gable_roof('porchRoof', M['slate'], -10.2 * S, 10.2 * S, FY - 9.9 * S, FY + 0.0 * S, ZT + 16.35 * S, 5.6 * S, over=0.1 * S, along='y')
DOOR = []
for x, w, h in ((-5.0, 2.6, 6.0), (0.0, 3.6, 7.4), (5.0, 2.6, 6.0)):
    c = P(x, -0.25, 0)
    DOOR.append((c.x, c.y, ZT + 1.0 * S, w * S, h * S, (0, -1), 'round'))
glazed('portals', DOOR, M['stoneS'], glass=M['bronze'], depth=0.4 * S)
block('loggiaBack', M['stoneS'], -8.6, 8.6, -0.3, 0.0, 19.4, 26.6)  # the loggia: its colonnade before a shaded wall
block('loggiaRail', M['stoneW'], -8.8, 8.8, -1.6, 0.0, 22.2, 23.0)
for k in range(8):
    x = -7.7 + k * 2.2
    cylinder(f'loggiaColumn{k}', M['granite'], 0.38 * S, 4.6 * S, (P(x, -1.0, 0).x, P(x, -1.0, 0).y, ZT + 23.0 * S), segs=12)
block('loggiaLintel', M['stoneW'], -8.9, 8.9, -1.6, 0.0, 27.6, 28.8)
block('frontCornice', M['stoneS'], -9.6, 9.6, -0.6, 1.8, 29.6, 30.4)
bm = bmesh.new()
tri = [(-9.6, 30.3), (9.6, 30.3), (0.0, 38.4)]
add_prism(bm, [bm.verts.new(P(x, -0.4, z)) for x, z in tri], [bm.verts.new(P(x, 1.8, z)) for x, z in tri])
finish('frontGable', bm, M['stoneW'], smooth_sides=False)
bm = bmesh.new()
tri = [(-7.2, 31.1), (7.2, 31.1), (0.0, 37.0)]
add_prism(bm, [bm.verts.new(P(x, -0.52, z)) for x, z in tri], [bm.verts.new(P(x, -0.3, z)) for x, z in tri])
finish('frontRelief', bm, M['relief'], smooth_sides=False)

# ------------------------------------------------------------------ the four towers: octagonal shafts, string courses, corbelled tops, battlements
C8 = math.cos(math.pi / 8)


def octo(name, mat, cx, cy, profile, z0):
    """An octagonal solid with its faces turned to the axes and diagonals: profile of (apothem, height)."""
    prof = [(a / C8 * S, h * S) for a, h in profile]
    c = P(cx, cy, z0)
    return lathe(name, mat, prof, (0.0, 0.0, c.z), segs=8, matrix=Matrix.Translation((c.x, c.y, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))


TOWER_WIN = []
for sx in (-1, 1):
    for ty in (TYF, TYB):
        nm = f'tower{sx}{int(ty)}'
        octo(nm, M['stoneW'], sx * TX, ty, [(TA, 0.0), (TA, 39.6)], -0.3)
        octo(nm + 'Base', M['stoneS'], sx * TX, ty, [(TA + 0.4, 0.0), (TA + 0.4, 2.0), (TA, 2.4)], -0.3)
        for zc in (12.0, 27.0):
            octo(nm + f'Course{int(zc)}', M['stoneS'], sx * TX, ty, [(TA + 0.25, 0.0), (TA + 0.25, 0.8)], zc)
        octo(nm + 'Corbel', M['stoneS'], sx * TX, ty, [(TA, 0.0), (TA + 0.4, 0.6), (TA + 0.7, 1.4), (TA + 0.7, 1.8)], 39.4)
        octo(nm + 'Top', M['stoneW'], sx * TX, ty, [(TA + 0.6, 0.0), (TA + 0.6, 5.4)], 41.1)
        octo(nm + 'Parapet', M['stoneS'], sx * TX, ty, [(TA + 0.8, 0.0), (TA + 0.8, 0.6)], 46.4)
        for f in range(8):                              # two merlons a face
            a = math.pi / 4 * f
            n = Vector((math.cos(a), math.sin(a), 0))
            t = Vector((-n.y, n.x, 0))
            for u in (-1.2, 1.2):
                p = n * (TA + 0.55) + t * u
                box_m(nm + f'Merlon{f}{u}', M['stoneW'], Matrix.Translation(P(sx * TX + p.x, ty + p.y, 48.0)) @ Matrix.Rotation(a, 4, 'Z'), (0.5 * S, 1.3 * S, 2.0 * S))
            c = P(sx * TX + n.x * (TA + 0.62), ty + n.y * (TA + 0.62), 0)
            TOWER_WIN.append((c.x, c.y, ZT + 42.2 * S, 1.5 * S, 3.4 * S, (n.x, n.y), 'round'))
            c = P(sx * TX + n.x * TA, ty + n.y * TA, 0)
            if f % 2 == 0 or (sx * n.x > 0.1 or (ty == TYF and n.y < -0.1) or (ty == TYB and n.y > 0.1)):
                TOWER_WIN.append((c.x, c.y, ZT + 31.0 * S, 1.1 * S, 5.0 * S, (n.x, n.y), 'round'))
                TOWER_WIN.append((c.x, c.y, ZT + 17.0 * S, 1.0 * S, 4.2 * S, (n.x, n.y), 'round'))
glazed('towerWindows', TOWER_WIN, M['stoneS'], depth=0.3 * S)

# ------------------------------------------------------------------ the choir and apse, St Michael on its roof
block('choir', M['stoneW'], -11.0, 11.0, 60.0, 64.0, -0.3, 27.0)
gable_roof('choirRoof', M['slate'], -11.1 * S, 11.1 * S, FY + 60.0 * S, FY + 64.0 * S, ZT + 27.0 * S, 7.2 * S, over=0.3 * S, along='y')
lathe('apse', M['stoneW'], [(11.0 * S, 0.0), (11.0 * S, 27.3 * S)], P(0.0, 64.0, -0.3), segs=48)
lathe('apseCornice', M['stoneS'], [(11.0 * S, 0.0), (11.5 * S, 0.6 * S), (11.5 * S, 1.2 * S), (11.0 * S, 1.3 * S)], P(0.0, 64.0, 26.2), segs=48)
lathe('apseRoof', M['slate'], [(11.6 * S, 0.0)] + [(11.6 * S * math.cos(a), 7.6 * S * math.sin(a)) for a in [math.pi / 2 * k / 8 for k in range(1, 9)]], P(0.0, 64.0, 27.4), segs=48, smooth=True)
APSE = []
for k in range(5):
    a = math.radians(20.0 + 35.0 * k)
    c = P(11.03 * math.cos(a), 64.0 + 11.03 * math.sin(a), 0)
    APSE.append((c.x, c.y, ZT + 12.0 * S, 2.6 * S, 9.4 * S, (math.cos(a), math.sin(a)), 'round'))
glazed('apseWindows', APSE, M['stoneS'], depth=0.35 * S)


def figure(folder, cut, height, mat):
    """A sourced statue as reusable mesh data: cut from its base, scaled, standing at 0."""
    src = import_model(folder, folder + 'Source')
    if src is None:
        return None
    stand_sourced(src, cut=cut, turn=0.0, height=height * S, z=0.0, mat=mat, report=False)
    src.data.polygons.foreach_set('use_smooth', [True] * len(src.data.polygons))
    data = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return data


def place(name, data, x, y, z, turn, scale=1.0):
    if data is None:
        return
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Scale(scale, 4)


block('michaelPedestal', M['stoneS'], -1.2, 1.2, 67.0, 69.4, 33.0, 36.0)
place('stMichael', figure('st-michael', 0.33, 6.0, M['gold']), 0.0, 68.2, 35.9, -90.0)

# ------------------------------------------------------------------ the old chapel and its bell tower with the golden Virgin
block('chapel', M['stoneW'], -33.0, -22.5, 6.0, 28.0, -0.3, 13.0)
gable_roof('chapelRoof', M['slate'], -33.4 * S, -22.1 * S, FY + 5.6 * S, FY + 28.4 * S, ZT + 13.0 * S, 4.4 * S, over=0.2 * S, along='y')
CH = []
for k in range(3):
    c = P(-33.02, 11.0 + k * 6.0, 0)
    CH.append((c.x, c.y, ZT + 4.0 * S, 1.8 * S, 5.0 * S, (-1, 0), 'round'))
    c = P(-22.48, 11.0 + k * 6.0, 0)
    CH.append((c.x, c.y, ZT + 4.0 * S, 1.8 * S, 5.0 * S, (1, 0), 'round'))
BX, BY = -27.75, 2.6
block('bellTower', M['stoneW'], BX - 3.2, BX + 3.2, BY - 3.2, BY + 3.2, -0.3, 21.0)
block('bellTowerCourse', M['stoneS'], BX - 3.5, BX + 3.5, BY - 3.5, BY + 3.5, 21.0, 21.8)
block('belfry', M['stoneW'], BX - 3.0, BX + 3.0, BY - 3.0, BY + 3.0, 21.8, 28.6)
block('belfryCornice', M['stoneS'], BX - 3.4, BX + 3.4, BY - 3.4, BY + 3.4, 28.6, 29.4)
for nx, ny in ((0, -1), (-1, 0), (1, 0), (0, 1)):
    c = P(BX + nx * 3.02, BY + ny * 3.02, 0)
    CH.append((c.x, c.y, ZT + 23.0 * S, 2.0 * S, 4.6 * S, (nx, ny), 'round'))
    c = P(BX + nx * 3.22, BY + ny * 3.22, 0)
    CH.append((c.x, c.y, ZT + 12.0 * S, 1.2 * S, 3.6 * S, (nx, ny), 'round'))
c = P(BX, BY - 3.22, 0)
CH.append((c.x, c.y, ZT - 0.2 * S, 2.2 * S, 4.0 * S, (0, -1), 'round'))
glazed('chapelWindows', CH, M['stoneS'], depth=0.3 * S)
octo('bellLantern', M['stoneW'], BX, BY, [(2.4, 0.0), (2.4, 3.4)], 29.4)
lathe('bellDome', M['verdigris'], [(r * S, z * S) for r, z in ((2.9, 0.0), (2.9, 0.5), (2.6, 1.6), (1.8, 3.0), (0.8, 3.9), (0.5, 4.2))], P(BX, BY, 32.7), segs=32, smooth=True)
lathe('virginPedestal', M['gold'], [(0.6 * S, 0.0), (0.6 * S, 1.0 * S), (0.9 * S, 1.2 * S), (0.9 * S, 1.5 * S)], P(BX, BY, 36.8), segs=16)
place('goldenVirgin', figure('madonnina', 0.34, 5.6, M['gold']), BX, BY, 38.25, 180.0)

# ------------------------------------------------------------------ the little iron tower behind (at well under half its height)
IX, IY, IH = 44.0, 70.0, 36.0
legs = []
for cx_, cy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    pts = [P(IX + cx_ * (5.5 * (1 - t) ** 1.6 + 0.9), IY + cy_ * (5.5 * (1 - t) ** 1.6 + 0.9), IH * t - 0.3) for t in (0.0, 0.2, 0.45, 0.7, 1.0)]
    tube(f'ironLeg{cx_}{cy_}', M['iron'], pts, 0.35 * S)
    legs.append(pts)
for t in (0.18, 0.42, 0.66):
    w = 5.5 * (1 - t) ** 1.6 + 0.9
    pts = [P(IX + cx_ * w, IY + cy_ * w, IH * t - 0.3) for cx_, cy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
    tube(f'ironRing{t}', M['iron'], pts, 0.25 * S)
    block(f'ironDeck{t}', M['iron'], IX - w - 0.4, IX + w + 0.4, IY - w - 0.4, IY + w + 0.4, IH * t - 0.6, IH * t - 0.3)
for k in range(4):                                      # the cross-bracing down each face
    for t0 in (0.0, 0.18, 0.42):
        t1 = {0.0: 0.18, 0.18: 0.42, 0.42: 0.66}[t0]
        a, b = legs[k], legs[(k + 1) % 4]
        w0, w1 = 5.5 * (1 - t0) ** 1.6 + 0.9, 5.5 * (1 - t1) ** 1.6 + 0.9
        ca, cb = ((-1, -1), (1, -1), (1, 1), (-1, 1))[k], ((-1, -1), (1, -1), (1, 1), (-1, 1))[(k + 1) % 4]
        tube(f'ironBrace{k}{t0}a', M['iron'], [P(IX + ca[0] * w0, IY + ca[1] * w0, IH * t0), P(IX + cb[0] * w1, IY + cb[1] * w1, IH * t1)], 0.16 * S)
        tube(f'ironBrace{k}{t0}b', M['iron'], [P(IX + cb[0] * w0, IY + cb[1] * w0, IH * t0), P(IX + ca[0] * w1, IY + ca[1] * w1, IH * t1)], 0.16 * S)
cylinder('ironMast', M['iron'], 0.4 * S, 12.0 * S, P(IX, IY, IH - 0.3), segs=8, r2=0.15 * S)

# ------------------------------------------------------------------ people on the esplanade
for k in range(14):
    x, y = rng.uniform(-0.5, 0.5), rng.uniform(BROW + 0.03, FY - 12.5 * S)
    person(f'p{k}', x, y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=ZT, scale=0.7)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('fourviere')

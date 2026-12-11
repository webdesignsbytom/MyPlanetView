# Sighișoara's Clock Tower in the high-quality look (hq.py), laid out in metres and turned a little to
# the camera: the 64 m gate tower of the Saxon citadel, its plastered shaft with stone quoins and the
# vaulted gateway through its foot, the clock faces, the wooden gallery running round under the eaves,
# the steep roof of coloured glazed tiles with its four little corner turrets and the spire with its
# gilded ball; the citadel's wall either side on its retaining wall with another of the guilds' towers,
# the pastel houses of the citadel round the square behind under their steep red roofs, the lower
# town's houses below the gate, the covered Scholars' Stairs climbing the wooded hill towards the
# Church on the Hill (left out, as it stands well beyond), trees, people.
# Run: blender -b --factory-startup -P sighisoara.py -- sighisoara-1024.png 1024 sighisoara.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material

setup(top='paving')
rng = random.Random(1556)
S = 0.0252
TURN = math.radians(-20.0)
ZC = 8.0                # the citadel above the lower town
ZH = 17.0               # the hill of the church above the lower town

M['plaster'] = material('towerPlaster', '#f0e7d3', 0.85, vary='#e4dbc6', vary_scale=18, bump=0.08, bump_scale=240)
M['quoin'] = cavity(ashlar('towerQuoins', '#b8ad97', '#8e8471', '#a99f89', 0.9, 0.45, S, rough=0.85), 0.02, 0.4)
M['wall'] = cavity(masonry('citadelWall', '#b3aa98', '#8a8273', scale=55, rough=0.88, vary='#a59c8a'), 0.02, 0.45)
M['cobbles'] = masonry('citadelCobbles', '#a8a092', '#837c6f', scale=150, rough=0.9, vary='#9c9486')
M['glazed'] = banded(striped('glazedTiles', ['#c45a2e', '#c45a2e', '#4d8a48', '#e0b23f', '#4d8a48', '#c45a2e', '#c45a2e', '#7b4a2a'], 'Z', 0.314 / (4.8 * 0.0252), rough=0.25), 'Z', 0.314 / (0.3 * 0.0252), strength=0.45)
M['shingle'] = banded(material('shingles', '#7a5a3e', 0.8, vary='#6b4d34', vary_scale=20, bump=0.2, bump_scale=300), 'Z', 0.314 / (0.35 * S), strength=0.4)
M['gallery'] = wood_material('galleryWood', '#9a6a40', '#6e4a2a')
M['roofTile'] = banded(material('saxonTile', '#b85a3a', 0.7, vary='#a44e32', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.45 * S), strength=0.3)
M['frame'] = material('windowFrame', '#f4f1e8', 0.45)
M['hillGrass'] = material('hillGrass', '#73a44a', 0.85, vary='#679942', vary_scale=20, bump=0.15, bump_scale=200)
HOUSE = [material(f'saxonHouse{k}', c, 0.85, vary=v, vary_scale=16, bump=0.08, bump_scale=200) for k, (c, v) in enumerate((
    ('#f1d27a', '#e5c56d'), ('#e9a7a0', '#dc9a93'), ('#b9d4a2', '#acc795'), ('#a9c5dc', '#9cb8cf'), ('#f0b27a', '#e3a56d'), ('#efe2c4', '#e2d5b7'), ('#d7b4d4', '#caa7c7'), ('#f4e6a2', '#e7d995')))]
bpy.data.objects['turf'].data.materials[0] = M['cobbles']

WALL_Y = -7.0           # the citadel's wall and retaining wall, through the tower's middle


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the ground: the lower town, the citadel's terrace, the church's hill
slab('citadel', M['wall'], [(-2.0, WALL_Y * S), (2.0, WALL_Y * S), (2.0, 2.0), (-2.0, 2.0)], G - 0.05, G + ZC * S, margin=-0.0015)
slab('citadelPaving', M['cobbles'], [(-2.0, (WALL_Y + 0.6) * S), (2.0, (WALL_Y + 0.6) * S), (2.0, 2.0), (-2.0, 2.0)], G + ZC * S, G + ZC * S + 0.001, margin=0.004)
HILL = [(0.0, 41.0), (75.0, 41.0), (75.0, 80.0), (0.0, 80.0)]
slab('churchHill', M['wall'], [(x * S, y * S) for x, y in HILL], G + ZC * S - 0.002, G + ZH * S, margin=-0.0015)
slab('churchHillGrass', M['hillGrass'], [(x * S, y * S) for x, y in ((1.0, 42.0), (75.0, 42.0), (75.0, 80.0), (1.0, 80.0))], G + ZH * S, G + ZH * S + 0.0012, margin=0.004)

# ------------------------------------------------------------------ the citadel's wall either side of the tower, and another guild's tower on it
WALL = bmesh.new()
for x0, x1 in ((-80.0, -6.0), (6.0, 80.0)):
    n = int((x1 - x0) / 2.0)
    for i in range(n):
        xa, xb = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        if max(math.hypot(xa * S, WALL_Y * S), math.hypot(xb * S, WALL_Y * S)) > 1.45:
            continue
        bmesh.ops.create_cube(WALL, size=1.0, matrix=Matrix.Translation(P((xa + xb) / 2, WALL_Y + 0.4, ZC + 2.8)) @ Matrix.Diagonal(((xb - xa) * S, 1.6 * S, 5.6 * S, 1)))
finish('citadelWall', WALL, M['wall'], smooth_sides=False)
ROOF = bmesh.new()                                      # its covered walkway's lean-to roof of shingles
for x0, x1 in ((-80.0, -6.0), (6.0, 80.0)):
    xa, xb = x0, x1
    while math.hypot(xa * S, WALL_Y * S) > 1.42:
        xa += 1.0
    while math.hypot(xb * S, WALL_Y * S) > 1.42:
        xb -= 1.0
    prof = [(WALL_Y - 0.6, ZC + 5.6), (WALL_Y + 4.0, ZC + 5.6), (WALL_Y + 4.0, ZC + 6.0), (WALL_Y - 0.6, ZC + 8.0)]
    add_prism(ROOF, [ROOF.verts.new(P(xa, y, z)) for y, z in prof], [ROOF.verts.new(P(xb, y, z)) for y, z in prof])
finish('walkwayRoof', ROOF, M['shingle'], smooth_sides=False)
POSTS = bmesh.new()
for x in range(-60, 61, 4):
    if abs(x) < 8 or math.hypot(x * S, (WALL_Y + 3.6) * S) > 1.4:
        continue
    bmesh.ops.create_cube(POSTS, size=1.0, matrix=Matrix.Translation(P(x, WALL_Y + 3.6, ZC + 2.8)) @ Matrix.Diagonal((0.3 * S, 0.3 * S, 5.6 * S, 1)))
finish('walkwayPosts', POSTS, M['gallery'], smooth_sides=False)
GX = 44.0               # a guild tower on the wall
block('guildTower', M['wall'], GX - 5.0, GX + 5.0, WALL_Y - 4.0, WALL_Y + 5.0, -0.5, ZC + 15.0)
hip_roof('guildTowerRoof', M['roofTile'], P(GX, 0, 0).x, P(0, WALL_Y + 0.5, 0).y, G + (ZC + 15.0) * S, 11.4 * S, 10.4 * S, 9.0 * S, over=0.0)
GW = []
for z in (ZC + 4.0, ZC + 10.0):
    for u in (-2.0, 2.0):
        c = P(GX + u, WALL_Y - 4.02, 0)
        GW.append((c.x, c.y, G + z * S, 0.6 * S, 1.8 * S, (0, -1), 'rect'))
c = P(GX, WALL_Y - 4.02, 0)
GW.append((c.x, c.y, G, 3.2 * S, 4.8 * S, (0, -1), 'round'))
glazed('guildTowerOpenings', GW, M['quoin'], glass=M['shadow'], depth=0.3 * S, bars=False)

# ------------------------------------------------------------------ the Clock Tower: the shaft, its quoins and gateway, windows, clock faces
TW = 11.0               # the shaft's width
TOP = 36.0              # the shaft's top, where the gallery runs round
T2 = TW / 2
block('towerShaft', M['plaster'], -T2, T2, WALL_Y - T2, WALL_Y + T2, -0.5, TOP)
block('towerPlinth', M['quoin'], -T2 - 0.4, T2 + 0.4, WALL_Y - T2 - 0.4, WALL_Y + T2 + 0.4, -0.5, 2.2)
Q = bmesh.new()
for ex in (-1, 1):
    for ey in (-1, 1):
        for k in range(int(TOP / 1.2)):
            z = 2.2 + k * 1.2
            if z + 1.0 > TOP:
                break
            long = k % 2 == 0
            sx, sy = (1.8, 0.9) if long else (0.9, 1.8)
            cx, cy = ex * (T2 - sx / 2 + 0.08), WALL_Y + ey * (T2 - sy / 2 + 0.08)
            bmesh.ops.create_cube(Q, size=1.0, matrix=Matrix.Translation(P(cx, cy, z + 0.5)) @ Matrix.Diagonal((sx * S, sy * S, 1.0 * S, 1)))
finish('towerQuoins', Q, M['quoin'], smooth_sides=False)
for zc in (14.0, 26.0):
    block(f'towerString{zc}', M['quoin'], -T2 - 0.15, T2 + 0.15, WALL_Y - T2 - 0.15, WALL_Y + T2 + 0.15, zc, zc + 0.6)
OPEN = []
for sy in (-1, 1):                                       # the gateway through the foot
    c = P(0.0, WALL_Y + sy * (T2 + 0.42), 0)
    OPEN.append((c.x, c.y, G + (0.0 if sy < 0 else ZC) * S, 4.2 * S, (6.4 if sy < 0 else 4.8) * S, (0, sy), 'round'))
glazed('towerGateway', OPEN, M['quoin'], glass=M['shadow'], depth=0.9 * S, bars=False)
TWIN = []
for nx, ny in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    for z, h, w in ((9.0, 1.8, 0.5), (16.0, 2.2, 1.2), (20.5, 2.2, 1.2), (28.5, 2.0, 1.2)):
        if ny == 1 and z < ZC + 2.0:
            continue
        for u in ((-2.2, 2.2) if z > 15 else (0.0,)):
            x = nx * (T2 + 0.02) + (u if ny else 0.0)
            y = WALL_Y + ny * (T2 + 0.02) + (u if nx else 0.0)
            c = P(x, y, 0)
            TWIN.append((c.x, c.y, G + z * S, w * S, h * S, (nx, ny), 'rect'))
glazed('towerWindows', TWIN, M['frame'], depth=0.3 * S)
for ny in (-1, 1):                                       # the clock faces, with the figures' niches beside them
    c = P(0.0, WALL_Y + ny * (T2 + 0.1), 31.6)
    m = Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    cylinder(f'clockRim{ny}', M['gold'], 2.5 * S, 0.3 * S, (0, 0, -0.15 * S), segs=32, matrix=m)
    cylinder(f'clockFace{ny}', M['shadow'], 2.2 * S, 0.36 * S, (0, 0, -0.18 * S), segs=32, matrix=m)
    for h in range(12):
        a = 2 * math.pi * h / 12
        c2 = c + Vector((1.75 * math.cos(a) * S, ny * 0.22 * S, 1.75 * math.sin(a) * S))
        box(f'clockMark{ny}{h}', M['gold'], c2, (0.3 * S, 0.1 * S, 0.3 * S), bevel=0.0)
    bar(f'clockHand{ny}a', M['gold'], c + Vector((0, ny * 0.26 * S, 0)), c + Vector((0.9 * S, ny * 0.26 * S, 1.2 * S)), 0.22 * S)
    bar(f'clockHand{ny}b', M['gold'], c + Vector((0, ny * 0.26 * S, 0)), c + Vector((-1.5 * S, ny * 0.26 * S, 0.3 * S)), 0.16 * S)
    NICHE = []
    for u in (-4.0, 4.0):
        c2 = P(u, WALL_Y + ny * (T2 + 0.02), 0)
        NICHE.append((c2.x, c2.y, G + 29.6 * S, 1.6 * S, 3.6 * S, (0, ny), 'round'))
    glazed(f'figureNiches{ny}', NICHE, M['gold'], glass=M['gallery'], depth=0.4 * S, bars=False)

# ------------------------------------------------------------------ the gallery round under the eaves
GO = T2 + 1.5
block('galleryFloor', M['gallery'], -GO, GO, WALL_Y - GO, WALL_Y + GO, TOP - 0.4, TOP + 0.2)
block('galleryBody', M['gallery'], -GO + 0.1, GO - 0.1, WALL_Y - GO + 0.1, WALL_Y + GO - 0.1, TOP + 0.2, TOP + 3.6)
GAL = []
for nx, ny in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    for i in range(6):
        u = -GO + 1.4 + i * (2 * GO - 2.8) / 5
        x = nx * (GO - 0.08) + (u if ny else 0.0)
        y = WALL_Y + ny * (GO - 0.08) + (u if nx else 0.0)
        c = P(x, y, 0)
        GAL.append((c.x, c.y, G + (TOP + 1.0) * S, 1.3 * S, 1.6 * S, (nx, ny), 'rect'))
glazed('galleryOpenings', GAL, M['gallery'], glass=M['shadow'], depth=0.2 * S, bars=False)
BR = bmesh.new()                                         # the brackets under the gallery's floor
for nx, ny in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    for i in range(5):
        u = -T2 + 1.2 + i * (TW - 2.4) / 4
        x = nx * T2 + (u if ny else 0.0)
        y = WALL_Y + ny * T2 + (u if nx else 0.0)
        p0, p1 = P(x, y, TOP - 2.6), P(x + nx * 1.4, y + ny * 1.4, TOP - 0.4)
        d = p1 - p0
        rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cube(BR, size=1.0, matrix=Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((0.35 * S, 0.35 * S, d.length, 1)))
finish('galleryBrackets', BR, M['gallery'], smooth_sides=False)

# ------------------------------------------------------------------ the glazed roof, its corner turrets, the spire and its gilded ball
RB = GO + 1.0           # the eaves' half-width
RZ = TOP + 3.6
prof = [(RB * 1.4142 * S, 0.0)]
for k in range(1, 11):
    t = k / 10
    hw = RB * (1 - t) ** 1.25 + 0.6 * t
    prof.append((hw * 1.4142 * S, 19.0 * t * S))
lathe('glazedRoof', M['glazed'], prof, (0.0, 0.0, P(0, 0, RZ).z), segs=4, matrix=Matrix.Translation((0.0, WALL_Y * S, 0.0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
EAV = bmesh.new()
for nx, ny in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    x, y = nx * RB, WALL_Y + ny * RB
    sx, sy = (2 * RB + 0.6, 0.5) if ny else (0.5, 2 * RB + 0.6)
    bmesh.ops.create_cube(EAV, size=1.0, matrix=Matrix.Translation(P(x, y, RZ + 0.1)) @ Matrix.Diagonal((sx * S, sy * S, 0.5 * S, 1)))
finish('roofEaves', EAV, M['gallery'], smooth_sides=False)
C8 = math.cos(math.pi / 8)
for ex in (-1, 1):                                       # the four little turrets at the roof's corners
    for ey in (-1, 1):
        cx, cy = ex * (RB - 1.0), WALL_Y + ey * (RB - 1.0)
        m = Matrix.Translation((0, 0, 0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z')
        lathe(f'turret{ex}{ey}', M['plaster'], [(1.0 / C8 * S, 0.0), (1.0 / C8 * S, 5.4 * S), (1.25 / C8 * S, 5.8 * S)], (0, 0, 0), segs=8, matrix=Matrix.Translation(P(cx, cy, RZ)) @ m)
        lathe(f'turretCap{ex}{ey}', M['glazed'], [(1.3 / C8 * S, 0.0), (0.8 / C8 * S, 2.0 * S), (0.0, 7.2 * S)], (0, 0, 0), segs=8, matrix=Matrix.Translation(P(cx, cy, RZ + 5.8)) @ m)
        lathe(f'turretBall{ex}{ey}', M['gold'], [(0.0, 0.0), (0.32 * S, 0.3 * S), (0.0, 0.7 * S)], P(cx, cy, RZ + 12.9), segs=10, smooth=True)
        TWIN2 = []
        for f in range(8):
            a = 2 * math.pi * (f + 0.5) / 8
            if (math.cos(a) * ex < -0.2) and (math.sin(a) * ey < -0.2):
                continue
            c = P(cx + 1.0 * math.cos(a), cy + 1.0 * math.sin(a), 0)
            TWIN2.append((c.x, c.y, G + (RZ + 2.4) * S, 0.5 * S, 1.6 * S, (math.cos(a), math.sin(a)), 'round'))
        glazed(f'turretWindows{ex}{ey}', TWIN2, M['frame'], glass=M['shadow'], depth=0.15 * S, bars=False)
SZ = RZ + 19.0
lathe('spireLantern', M['plaster'], [(0.9 * S, 0.0), (0.9 * S, 1.4 * S), (1.1 * S, 1.6 * S)], P(0.0, WALL_Y, SZ - 0.2), segs=8)
lathe('spire', M['glazed'], [(1.1 * S, 0.0), (0.7 * S, 1.2 * S), (0.15 * S, 4.6 * S), (0.0, 5.2 * S)], P(0.0, WALL_Y, SZ + 1.4), segs=8)
lathe('spireBall', M['gold'], [(0.0, 0.0), (0.6 * S, 0.2 * S), (0.75 * S, 0.7 * S), (0.6 * S, 1.2 * S), (0.0, 1.4 * S)], P(0.0, WALL_Y, SZ + 5.6), segs=16, smooth=True)
cylinder('spireRod', M['gold'], 0.08 * S, 2.2 * S, P(0.0, WALL_Y, SZ + 7.0), segs=6)
bm = bmesh.new()
cock = [(-0.7, 0.0), (0.5, 0.0), (0.8, 0.4), (0.6, 1.1), (0.2, 0.6), (-0.2, 0.7), (-0.8, 1.2), (-0.6, 0.4)]
add_prism(bm, [bm.verts.new(P(x, WALL_Y - 0.06, SZ + 8.6 + z)) for x, z in cock], [bm.verts.new(P(x, WALL_Y + 0.06, SZ + 8.6 + z)) for x, z in cock])
finish('weathercock', bm, M['gold'], smooth_sides=False)

# ------------------------------------------------------------------ the houses: the citadel's round its square, the lower town's below the gate
R_EDGE = 1.43
WIN, DOORS = [], []


def house(k, x0, x1, y0, y1, z, h, mat, facing):
    c = P((x0 + x1) / 2, (y0 + y1) / 2, z)
    box(f'house{k}', mat, (c.x, c.y, c.z - 0.25 * S + h * S / 2), ((x1 - x0) * S, (y1 - y0) * S, (h + 0.5) * S), bevel=0.0015)
    rise = 0.75 * min(x1 - x0, y1 - y0)
    if facing[0] == 0:
        gable_roof(f'houseRoof{k}', M['roofTile'], x0 * S, x1 * S, y0 * S, y1 * S, c.z + h * S, rise * S, over=0.45 * S, along='x')
    else:
        gable_roof(f'houseRoof{k}', M['roofTile'], x0 * S, x1 * S, y0 * S, y1 * S, c.z + h * S, rise * S, over=0.45 * S, along='y')
    floors = int(h / 3.1)
    for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        length = (y1 - y0) if nx else (x1 - x0)
        n = max(1, int(length / 3.0))
        for f in range(floors):
            for i in range(n):
                u = (y0 if nx else x0) + length * (i + 0.5) / n
                xx = ((x1 if nx > 0 else x0) + nx * 0.03) if nx else u
                yy = u if nx else ((y1 if ny > 0 else y0) + ny * 0.03)
                c2 = P(xx, yy, 0)
                if f == 0 and (nx, ny) == facing:
                    if i == n // 2:
                        DOORS.append((c2.x, c2.y, G + z * S, 1.6 * S, 2.6 * S, facing, 'round'))
                    continue
                WIN.append((c2.x, c2.y, G + (z + f * 3.1 + 0.8) * S, 1.0 * S, 1.5 * S, (nx, ny), 'rect'))


k = 0
ROWS = (  # (y0, y1, z, facing): the citadel's rows behind the wall, round the square, and the lower town's
    (WALL_Y + 2.0, WALL_Y + 12.0, ZC, (0, 1)),
    (28.0, 38.0, ZC, (0, -1)),
    (42.0, 52.0, ZC, (0, -1)),
    (-22.0, -12.0, 0.0, (0, 1)),
    (-46.0, -34.0, 0.0, (0, 1)),
    (-64.0, -54.0, 0.0, (0, 1)),
)
for y0, y1, z, facing in ROWS:
    x = -80.0 + rng.uniform(0.0, 4.0)
    while x < 80.0:
        w = rng.uniform(8.0, 12.0)
        xa, xb = x, x + w - 0.6
        x += w
        corners = [(xx * S, yy * S) for xx in (xa, xb) for yy in (y0, y1)]
        if max(math.hypot(*c) for c in corners) > R_EDGE - 0.02:
            continue
        if y0 > WALL_Y and y0 < 20.0 and (xb > -GO - 2.0 and xa < GO + 2.0):
            continue                                     # the square behind the tower
        if y0 > WALL_Y and (xb > GX - 7.0 and xa < GX + 7.0) and y0 < 10.0:
            continue
        if z == 0.0 and (xb > -9.0 and xa < 9.0):
            continue                                     # the street up to the gate
        if y0 >= 40.0 and xb > -1.0:
            continue                                     # the church's hill
        h = rng.choice((6.5, 7.0, 8.0, 9.0)) if z == 0.0 and y1 < -30.0 else rng.choice((7.0, 8.0, 9.5))
        house(k, xa, xb, y0, y1, z, h, HOUSE[k % len(HOUSE)], facing)
        k += 1
glazed('houseWindows', WIN, M['frame'], depth=0.25 * S)
glazed('houseDoors', DOORS, M['frame'], glass=M['door'], depth=0.3 * S, bars=False)

# ------------------------------------------------------------------ the covered Scholars' Stairs, climbing to the Church on the Hill
CHX, CHY = 999.0, 999.0
for i in range(16):                                      # the covered stairs, climbing the hill in steps
    y0 = 24.0 + i * 1.2
    z0 = ZC + (ZH - ZC) * i / 16
    block(f'stairStep{i}', M['gallery'], 2.0, 6.0, y0, y0 + 1.2, ZC - 0.3, z0 + 0.4)
bm = bmesh.new()
prof = [(1.4, ZC + 2.8), (6.6, ZC + 2.8), (6.6, ZC + 3.2), (4.0, ZC + 5.0), (1.4, ZC + 3.2)]
add_prism(bm, [bm.verts.new(P(x, 24.0, z)) for x, z in prof], [bm.verts.new(P(x, 43.2, z + ZH - ZC)) for x, z in prof])
finish('stairRoof', bm, M['shingle'], smooth_sides=False)
SP = bmesh.new()
for i in range(9):
    y = 24.4 + i * 2.35
    z0 = ZC + (ZH - ZC) * (y - 24.0) / 19.2
    for x in (1.8, 6.2):
        bmesh.ops.create_cube(SP, size=1.0, matrix=Matrix.Translation(P(x, y, z0 + 1.6)) @ Matrix.Diagonal((0.3 * S, 0.3 * S, 3.4 * S, 1)))
finish('stairPosts', SP, M['gallery'], smooth_sides=False)

# ------------------------------------------------------------------ trees on the hill and in the square, people
blobs, blobs2 = [], []
for k2 in range(1400):
    x, y = rng.uniform(8.0, 75.0), rng.uniform(41.0, 80.0)
    if math.hypot(x * S, y * S) > 1.36 or (CHX - 16.0 < x < CHX + 11.0 and CHY - 7.0 < y < CHY + 7.0) or x < 8.0 or rng.random() > 0.3:
        continue
    r = rng.uniform(2.4, 3.4)
    (blobs if rng.random() < 0.55 else blobs2).append(((x * S, y * S, G + (ZH + r * 0.9) * S), r * S, 0.95))
for x, y in ((-9.0, 18.0), (11.0, 20.0)):
    r = 2.8
    blobs.append(((x * S, y * S, G + (ZC + 2.4 + r * 0.9) * S), r * S, 0.95))
    cylinder(f'squareTrunk{x}', M['trunk'], 0.3 * S, 2.6 * S, P(x, y, ZC), segs=8)
blob_cloud('hillTrees', M['leaf'], blobs)
blob_cloud('hillTreesDark', M['leafDark'], blobs2)
for k2 in range(18):
    if k2 < 9:
        x, y, z = rng.uniform(-14.0, 14.0), rng.uniform(WALL_Y + 7.0, 24.0), ZC
    else:
        x, y, z = rng.uniform(-7.0, 7.0), rng.uniform(-40.0, WALL_Y - T2 - 1.0), 0.0
    c = P(x, y, z)
    person(f'p{k2}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k2 % 6], z=c.z, scale=0.4)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('sighisoara')

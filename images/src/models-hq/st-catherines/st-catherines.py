# Saint Catherine's Monastery in the high-quality look (hq.py), laid out in metres: Justinian's walls of
# tawny granite with their parapet and corner towers, the small gate in the west wall; inside, the
# basilica of the Transfiguration with its lead-grey nave and aisle roofs and its apse, the bell tower at
# its west end with arched openings and a little cupola, the Fatimid mosque's white minaret beside it,
# and the monks' buildings of plaster and stone round the walls; outside the walled garden of cypresses
# and olive trees; round about the sandy floor of the valley, and the red granite mountains of Sinai
# rising steeply behind; pilgrims on the path.
# Run: blender -b --factory-startup -P st-catherines.py -- st-catherines-1024.png 1024 st-catherines.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='sand')
rng = random.Random(2468)
M['scSand'] = material('scSand', '#d8bb8f', 0.92, vary='#c9aa7c', vary_scale=4, bump=0.25, bump_scale=300)
M['scRock'] = material('scRock', '#a5634a', 0.9, vary='#7c4635', vary_scale=4.5, bump=0.8, bump_scale=90)

M['scScree'] = material('scScree', '#b98a6a', 0.92, vary='#a67659', vary_scale=6, bump=0.4, bump_scale=200)
M['scWall'] = masonry('scWall', '#c9a679', '#a3825a', scale=85.0, vary='#bc996c')
M['scStone'] = material('scStone', '#d6bf98', 0.8, vary='#c8af87', vary_scale=9, bump=0.25, bump_scale=200)
M['scWhite'] = material('scWhite', '#efe9dd', 0.85, vary='#e3dccd', vary_scale=8, bump=0.12, bump_scale=200)
M['scOchre'] = material('scOchre', '#dbbb8c', 0.85, vary='#cfad7d', vary_scale=8, bump=0.15, bump_scale=200)
M['scGrey'] = material('scGrey', '#c9c0b0', 0.8, vary='#bab09f', vary_scale=9, bump=0.2, bump_scale=200)
M['scLead'] = banded(material('scLead', '#8d9497', 0.5, vary='#7e8588', vary_scale=10, metallic=0.3), 'X', 40.0)
M['scTile'] = material('scTile', '#b6603f', 0.65, vary='#a3533a', vary_scale=9, bump=0.15, bump_scale=140)
M['scCypress'] = material('scCypress', '#3f5f37', 0.85, vary='#34522e', vary_scale=12, bump=0.35, bump_scale=90)
M['scOlive'] = material('scOlive', '#7f9361', 0.85, vary='#94a473', vary_scale=14, bump=0.4, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['scSand']

S = 0.0182              # metres to the tile's units
CX0, CY0 = 0.0, 6.0
RC = (PLINTH_R - 0.006) / S
WALL = [(-40.0, -34.0), (38.0, -38.0), (42.0, 34.0), (-38.0, 38.0)]
ZW = 13.0               # the walls' top


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def smooth(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def H(x, y):
    """The valley floor, then the mountains rising behind and to the right, falling at the base's edge."""
    back = smooth(43.0, 70.0, y + 0.18 * x) * (40.0 + 8.0 * math.sin(x * 0.07 + 1.1) + 5.0 * math.sin(x * 0.19))
    side = smooth(52.0, 74.0, x - 0.25 * y) * (28.0 + 5.0 * math.sin(y * 0.11))
    h = max(back, side)
    crag = 2.5 * math.sin(x * 0.31 + y * 0.23) + 1.8 * math.sin(x * 0.53 - y * 0.41) + 1.1 * math.sin(x * 1.07 + y * 0.83) + 0.7 * math.sin(x * 1.9 - y * 1.6)
    crag += 5.0 * (abs(math.sin(x * 0.13 - y * 0.06)) - 0.5) + 3.0 * (abs(math.sin(x * 0.27 + y * 0.11 + 0.7)) - 0.5)
    h += crag * min(1.0, h / 8.0)
    return max(0.0, h) * (1.0 - smooth(0.9, 0.997, rad(x, y) / RC))


def pick(z, nz, xs, ys):
    if z < 1.2 * S:
        return 0
    return 1


land = terrain('ground', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['scSand'], M['scRock'], M['scScree']], pick, rings=140, segs=420)
BEFORE = set(bpy.data.objects)
WL, ST, WH, OC, GY, TL = (bmesh.new() for _ in range(6))


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def obox(bm, cx, cy, ang, w, d, z0, z1):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


WIN = []


def win(x, y, z0, w, h, nx, ny, shape='rect'):
    q = P(x, y, z0)
    WIN.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


def gable(bm, x0, x1, y0, y1, z0, rise, along='x'):
    if along == 'x':
        ym = (y0 + y1) / 2
        out = [(y0, z0), (y1, z0), (ym, z0 + rise)]
        add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in out], [bm.verts.new(P(x1, y, z)) for y, z in out])
    else:
        xm = (x0 + x1) / 2
        out = [(x0, z0), (x1, z0), (xm, z0 + rise)]
        add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in out], [bm.verts.new(P(x, y1, z)) for x, z in out])


# ------------------------------------------------------------------ Justinian's walls, their towers and the gate
T = 2.6
for (ax, ay), (bx, by) in zip(WALL, WALL[1:] + WALL[:1]):
    L = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / L, (by - ay) / L
    nx, ny = ty, -tx                                                             # outward
    out = [(0.0, 0.0), (-T, 0.0), (-T, ZW), (0.0, ZW)]
    add_prism(WL, [WL.verts.new(P(ax + nx * u, ay + ny * u, z)) for u, z in out], [WL.verts.new(P(bx + nx * u, by + ny * u, z)) for u, z in out])
    add_prism(WL, [WL.verts.new(P(ax + nx * u, ay + ny * u, z)) for u, z in ((0.25, ZW), (-0.6, ZW), (-0.6, ZW + 1.3), (0.25, ZW + 1.3))],
              [WL.verts.new(P(bx + nx * u, by + ny * u, z)) for u, z in ((0.25, ZW), (-0.6, ZW), (-0.6, ZW + 1.3), (0.25, ZW + 1.3))])
    for k in range(1, int(L // 9)):                                              # slits and drains
        u = L * k / int(L // 9)
        win(ax + tx * u + nx * 0.02, ay + ty * u + ny * 0.02, ZW - 3.5, 0.5, 1.6, nx, ny)
for x, y in WALL:                                                                # the corner towers
    box3(WL, x - 3.4, y - 3.4, x + 3.4, y + 3.4, 0.0, ZW + 3.0)
    box3(ST, x - 3.7, y - 3.7, x + 3.7, y + 3.7, ZW + 3.0, ZW + 3.6)
for (x, y) in ((0.0, -36.1), (40.1, 0.0)):                                       # mid towers on the south and east walls
    box3(WL, x - 3.0, y - 3.0, x + 3.0, y + 3.0, 0.0, ZW + 2.0)
    box3(ST, x - 3.3, y - 3.3, x + 3.3, y + 3.3, ZW + 2.0, ZW + 2.5)
gx, gy = -39.0, -8.0                                                             # the gate in the west wall
box3(WL, gx - 2.6, gy - 3.0, gx + 0.5, gy + 3.0, 0.0, 6.5)
win(gx - 2.62, gy, 0.0, 2.0, 3.2, -1.0, 0.0, 'round')
box3(WL, -38.6 - 2.2, 20.0 - 2.0, -38.6 + 0.5, 20.0 + 2.0, ZW - 2.0, ZW + 2.2)   # the old lift door's hood
win(-38.6 - 2.22, 20.0, ZW - 1.6, 1.4, 1.9, -1.0, 0.0)

# ------------------------------------------------------------------ the basilica, its bell tower, the mosque and minaret
BX0, BX1 = -16.0, 18.0
NY0, NY1 = 0.5, 8.5                                                              # the nave
box3(ST, BX0, NY0, BX1, NY1, 0.0, 11.0)
gable(GY, BX0 - 0.4, BX1 + 0.4, NY0 - 0.6, NY1 + 0.6, 11.0, 3.4)
for y0, y1, zt in ((NY0 - 4.5, NY0, 7.5), (NY1, NY1 + 4.5, 7.5)):                # the aisles and their lean-to roofs
    box3(ST, BX0, y0, BX1, y1, 0.0, zt)
    yi, yo = (y1, y0) if y0 < NY0 else (y0, y1)
    add_prism(GY, [GY.verts.new(P(BX0 - 0.3, y, z)) for y, z in ((yo + (0.5 if yo > yi else -0.5), zt - 0.3), (yi, zt - 0.3), (yi, zt + 1.6))],
              [GY.verts.new(P(BX1 + 0.3, y, z)) for y, z in ((yo + (0.5 if yo > yi else -0.5), zt - 0.3), (yi, zt - 0.3), (yi, zt + 1.6))])
lathe('apse', M['scStone'], [(4.0 * S, 0.0), (4.0 * S, 9.0 * S), (0.0, 9.0 * S)], P(BX1, 4.5, 0.0), segs=24)
lathe('apseRoof', M['scLead'], [(4.4 * S, 0.0), (0.0, 2.4 * S)], P(BX1, 4.5, 9.0), segs=24)
for x in range(-12, 18, 4):                                                      # the clerestory and the aisles' windows
    win(x, NY0 - 0.02, 9.3, 0.9, 1.5, 0.0, -1.0, 'round')
    win(x, NY0 - 4.52, 3.0, 0.9, 2.2, 0.0, -1.0, 'round')
box3(ST, BX0 - 4.0, NY0 - 4.5, BX0, NY1 + 4.5, 0.0, 7.0)                           # the narthex
box3(GY, BX0 - 4.3, NY0 - 4.8, BX0 + 0.3, NY1 + 4.8, 7.0, 7.6)
for y in (-2.0, 4.5, 11.0):
    win(BX0 - 4.02, y, 1.0, 1.4, 3.0, -1.0, 0.0, 'round')
TX, TY = BX0 - 2.0, -6.5                                                         # the bell tower
box3(WH, TX - 2.9, TY - 2.9, TX + 2.9, TY + 2.9, 0.0, 19.0)
box3(GY, TX - 3.2, TY - 3.2, TX + 3.2, TY + 3.2, 19.0, 19.5)
for i in range(4):
    for j in range(4):
        if 0 < i < 3 and 0 < j < 3:
            continue
        px, py = TX - 2.9 + i * 4.9 / 3, TY - 2.9 + j * 4.9 / 3
        box3(WH, px, py, px + 0.9, py + 0.9, 19.5, 23.0)
box3(GY, TX - 2.3, TY - 2.3, TX + 2.3, TY + 2.3, 19.5, 22.8)
box3(GY, TX - 3.2, TY - 3.2, TX + 3.2, TY + 3.2, 23.0, 23.6)
lathe('belfryCupola', M['scLead'], [(2.4 * S, 0.0), (2.4 * S, 0.6 * S), (2.0 * S, 1.8 * S), (1.0 * S, 3.0 * S), (0.25 * S, 3.6 * S), (0.0, 3.8 * S)],
      P(TX, TY, 23.6), segs=8)
bar('cross', M['gold'], P(TX, TY, 27.4), P(TX, TY, 29.4), 0.22 * S)
bar('crossArm', M['gold'], P(TX - 0.6, TY, 28.7), P(TX + 0.6, TY, 28.7), 0.18 * S)
for z in (5.0, 10.0, 14.5):
    win(TX, TY - 2.92, z, 1.0, 2.4, 0.0, -1.0, 'round')
    win(TX - 2.92, TY, z, 1.0, 2.4, -1.0, 0.0, 'round')
box3(WH, -14.0, 16.0, -4.0, 24.0, 0.0, 7.0)                                       # the mosque
box3(WH, -14.3, 15.7, -3.7, 24.3, 7.0, 7.6)
MX, MY = -2.0, 17.5                                                              # its minaret
box3(WH, MX - 1.8, MY - 1.8, MX + 1.8, MY + 1.8, 0.0, 17.0)
box3(WH, MX - 2.5, MY - 2.5, MX + 2.5, MY + 2.5, 17.0, 17.6)
box3(WH, MX - 1.4, MY - 1.4, MX + 1.4, MY + 1.4, 17.6, 21.0)
lathe('minaretTop', M['scWhite'], [(1.6 * S, 0.0), (1.6 * S, 0.4 * S), (0.9 * S, 1.6 * S), (0.0, 2.6 * S)], P(MX, MY, 21.0), segs=8)
for z in (6.0, 11.0, 18.3):
    win(MX, MY - 1.82, z, 0.6, 1.6, 0.0, -1.0, 'round')

# ------------------------------------------------------------------ the monks' buildings round the walls
BLOCKS = [(-36.0, -31.5, -20.0, -22.0, 15.0, 'w'), (-19.0, -32.0, -2.0, -24.0, 12.0, 'o'), (-1.0, -33.0, 16.0, -25.0, 16.5, 'g'),
          (17.0, -34.0, 34.0, -26.0, 13.5, 'w'), (28.0, -24.0, 37.0, -6.0, 14.0, 'o'), (28.0, -4.0, 38.0, 14.0, 12.0, 'w'),
          (26.0, 16.0, 38.0, 31.0, 15.5, 'g'), (6.0, 24.0, 24.0, 33.0, 13.0, 'o'), (-35.0, 27.0, -16.0, 35.0, 14.0, 'w'),
          (-36.0, 4.0, -27.0, 24.0, 12.5, 'o'), (-36.0, -20.0, -27.0, -12.0, 11.0, 'g'), (4.0, -20.0, 14.0, -12.0, 8.0, 'w')]
for n, (x0, y0, x1, y1, h, kind) in enumerate(BLOCKS):
    bm_ = {'w': WH, 'o': OC, 'g': ST}[kind]
    box3(bm_, x0, y0, x1, y1, 0.0, h)
    box3(ST if kind != 'g' else WH, x0 - 0.2, y0 - 0.2, x1 + 0.2, y1 + 0.2, h, h + 0.45)

    if n in (2, 7):                                                              # two with tiled roofs
        gable(TL, x0, x1, y0, y1, h + 0.45, 2.6, along='x')
    rows = int((h - 2.0) // 3.2)
    for r_ in range(rows):
        for k in range(int((x1 - x0) // 3.4)):
            win(x0 + 1.8 + k * 3.4, y0 - 0.02, 1.6 + r_ * 3.2, 1.0, 1.7, 0.0, -1.0, 'round' if r_ == rows - 1 else 'rect')
        for k in range(int((y1 - y0) // 3.4)):
            win(x0 - 0.02, y0 + 1.8 + k * 3.4, 1.6 + r_ * 3.2, 1.0, 1.7, -1.0, 0.0, 'round' if r_ == rows - 1 else 'rect')
for x0, x1, y in ((7.0, 23.0, 24.0), (-34.0, -17.0, 27.0)):                         # wooden balconies
    box3(OC, x0, y - 1.2, x1, y, 7.6, 7.9)
    for k in range(int((x1 - x0) // 1.4) + 1):
        bar(f'rail{x0:.0f}{k}', M['door'], P(x0 + k * 1.4, y - 1.15, 7.9), P(x0 + k * 1.4, y - 1.15, 8.9), 0.12 * S)
    bar(f'railTop{x0:.0f}', M['door'], P(x0, y - 1.15, 8.9), P(x1, y - 1.15, 8.9), 0.15 * S)
for k, (x, y) in enumerate(((-24.0, -6.0), (22.0, -14.0), (-22.0, 18.0), (20.0, 18.0))):
    q = P(x, y, 0.0)
    cypress(f'innerCypress{k}', q.x, q.y, h=11.0 * S, r=1.5 * S, z=q.z)

# ------------------------------------------------------------------ the garden outside the west wall
GARD = [(-72.0, -6.0), (-44.0, -10.0), (-43.0, 30.0), (-70.0, 30.0)]
slab('garden', M['lawn'], [P(x, y, 0)[:2] for x, y in GARD], G - 0.004, G + 0.0012)
for (ax, ay), (bx, by) in zip(GARD, GARD[1:] + GARD[:1]):
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    out = [(0.5, 0.0), (-0.5, 0.0), (-0.5, 2.6), (0.5, 2.6)]
    add_prism(ST, [ST.verts.new(P(ax + nx * u, ay + ny * u, z)) for u, z in out], [ST.verts.new(P(bx + nx * u, by + ny * u, z)) for u, z in out])
CROWNS = []
for k, (x, y) in enumerate([(-66.0 + 5.6 * i + rng.uniform(-0.8, 0.8), -2.0 + 6.2 * j + rng.uniform(-0.8, 0.8)) for i in range(5) for j in range(5)]):
    if rad(x, y) > RC - 4.0 or x > -46.0:
        continue
    q = P(x, y, 0.0)
    if (i := k % 3) == 0:
        cypress(f'gardenCypress{k}', q.x, q.y, h=rng.uniform(9.0, 12.0) * S, r=1.4 * S, z=q.z)
    else:
        bar(f'oliveTrunk{k}', M['trunk'], P(x, y, -0.1), P(x + 0.3, y + 0.2, 2.4), 0.4 * S)
        for j in range(6):
            a = rng.uniform(0, 2 * math.pi)
            CROWNS.append((P(x + 1.2 * math.cos(a), y + 1.2 * math.sin(a), rng.uniform(2.6, 4.2)).to_tuple(), rng.uniform(1.2, 1.7) * S, 0.75))
blob_cloud('olives', M['scOlive'], CROWNS, subdivisions=2)
box3(WH, -58.0, -20.0, -50.0, -13.0, 0.0, 6.0)                                   # the charnel house
gable(GY, -58.3, -49.7, -20.3, -12.7, 6.0, 1.8, along='x')

# ------------------------------------------------------------------ the path, and pilgrims
PATH = [(-20.0, -88.0), (-28.0, -60.0), (-44.0, -42.0), (-46.0, -16.0), (-42.0, -8.0)]
for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L * 2.2, -(bx - ax) / L * 2.2
    slab(f'path{ax:.0f}', M['gravel'], [P(x, y, 0)[:2] for x, y in ((ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny))], G - 0.004, G + 0.0008)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = []
for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
    for _ in range(3):
        t = rng.random()
        SPOTS.append((ax + (bx - ax) * t + rng.uniform(-1.2, 1.2), ay + (by - ay) * t + rng.uniform(-1.2, 1.2)))
SPOTS += [(rng.uniform(-24.0, 24.0), rng.uniform(-16.0, -6.0)) for _ in range(5)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, H(x, y))
    person(f'pilgrim{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)

windows('openings', M['shadow'], WIN, depth=0.004)
finish('walls', WL, M['scWall'], smooth_sides=False)
finish('stone', ST, M['scStone'], smooth_sides=False)
finish('white', WH, M['scWhite'], smooth_sides=False)
finish('ochre', OC, M['scOchre'], smooth_sides=False)
finish('roofs', GY, M['scLead'], smooth_sides=False)
finish('tiles', TL, M['scTile'], smooth_sides=False)


R = Matrix.Rotation(math.radians(4.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE) + [land]:
    ob.matrix_world = R @ ob.matrix_world
render('st-catherines')

# Melaka in the high-quality look (hq.py), laid out in metres (the square, the river and St Paul's Hill
# drawn closer together than they are): the red Dutch Square, its paving and the road round it; Christ
# Church painted deep red, its plain gable with the white cross, its porch with the church's name, its
# arched windows and tiled roof; the long two-storey Stadthuys with its louvred windows and its
# pedimented door; the red clock tower and Queen Victoria's fountain with her bust in the square; the
# Dutch windmill by the Melaka River, its stone banks and railing, a river cruise boat; behind, St Paul's
# Hill with the roofless laterite walls of St Paul's Church on its top, the old tombstones inside, the
# small lighthouse on its front and St Francis Xavier's white statue; trishaws decked in flowers, flame
# trees, palms and flower beds, people.
# Run: blender -b --factory-startup -P melaka.py -- melaka-1024.png 1024 melaka.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='water')
rng = random.Random(1753)
S = 0.034
TURN = math.radians(-18.0)
SEA = 0.6                                             # the river's surface over the turf, in metres
PL = 1.8                                              # the square's level over the river

M['river'] = material('melakaRiver', '#5f7f5c', 0.1, vary='#6a8b63', vary_scale=6, bump=0.05, bump_scale=30, coat=0.6)
M['paving'] = cavity(masonry('dutchSquarePaving', '#cdb49c', '#9f8670', scale=1 / (0.45 * S), rough=0.8, vary='#c3a78e'), 0.01, 0.7)
M['mRoad'] = material('melakaRoad', '#5d5a57', 0.85, vary='#545250', vary_scale=30, bump=0.15, bump_scale=300)
M['mGrass'] = material('melakaGrass', '#5e9a3c', 0.85, vary='#6caa46', vary_scale=10, bump=0.35, bump_scale=220)
M['mSoil'] = material('hillSoil', '#8a5d3e', 0.9, vary='#7b5236', vary_scale=12, bump=0.3, bump_scale=200)
M['mud'] = material('riverMud', '#55503d', 0.9)
M['dutchRed'] = cavity(material('dutchRed', '#a73a2c', 0.7, vary='#9b3427', vary_scale=40, bump=0.1, bump_scale=300), 0.02, 0.65)
M['trimW'] = material('melakaTrim', '#f4f1ea', 0.55)
M['tilesM'] = banded(material('melakaTiles', '#7c3127', 0.7, vary='#6e2b22', vary_scale=40, bump=0.2, bump_scale=300), 'Y', 1 / (0.28 * S), 0.3)
M['tilesMX'] = banded(material('melakaTilesX', '#7c3127', 0.7, vary='#6e2b22', vary_scale=40, bump=0.2, bump_scale=300), 'X', 1 / (0.28 * S), 0.3)
M['louvre'] = material('stadthuysLouvre', '#5a2a22', 0.6, vary='#4e241d', vary_scale=60)
M['laterite'] = cavity(masonry('stPaulsLaterite', '#8d5a43', '#5a3727', scale=1 / (0.45 * S), rough=0.95, vary='#7d4c37'), 0.02, 0.55)
M['marble'] = material('xavierMarble', '#f1efe9', 0.35)
M['bank'] = cavity(masonry('riverBank', '#8c8679', '#5a564e', scale=1 / (0.5 * S), rough=0.9, vary='#7e786c'), 0.02, 0.6)
M['railM'] = material('riverRail', '#2f3a36', 0.5, metallic=0.3)
M['sail'] = material('windmillSail', '#efe9dc', 0.6)
M['fountainW'] = material('fountainWater', '#4e9bc4', 0.05, coat=0.8)
M['boatBlue'] = material('cruiseBlue', '#2b6aa8', 0.45, coat=0.4)
M['flame'] = material('flameTree', '#d9452b', 0.75, vary='#e8603a', vary_scale=40)
M['bloomPink'] = material('bougainvillea', '#e04a9a', 0.75, vary='#ec6bb0', vary_scale=40)
M['bloomYellow'] = material('marigold', '#f1b52a', 0.7)
M['bloomBlue'] = material('trishawBlue', '#3fa2df', 0.6)
M['tyre'] = material('tyre', '#262528', 0.7)
M['palm'] = material('palmTrunk', '#8a7458', 0.85, vary='#7a6448', vary_scale=30, bump=0.4, bump_scale=200)
M['frond'] = material('palmFrond', '#4f8a32', 0.7, vary='#5f9a3a', vary_scale=20, sss=0.1)
M['recessM'] = material('melakaRecess', '#2b2422', 0.9)
M['tomb'] = material('tombstones', '#6f6d68', 0.8, vary='#7c7a74', vary_scale=40)
M['stepStone'] = material('hillSteps', '#bcae9a', 0.85, vary='#ad9f8a', vary_scale=40, bump=0.2, bump_scale=300)


def P(x, y, z):
    return Vector((x * S, y * S, G + (z + SEA) * S))


def Z(z):
    return G + (z + SEA) * S


def xy(x, y):
    return (x * S, y * S)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def box3(bm, x0, y0, x1, y1, z0, z1):
    cube(bm, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0)


def gable_along_y(bm, x0, x1, y0, y1, z0, rise):
    """A pitched roof (or a gable wall's triangle) with its ridge along y, into a mesh."""
    xm = (x0 + x1) / 2
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in ((x0, z0), (x1, z0), (xm, z0 + rise))], [bm.verts.new(P(x, y1, z)) for x, z in ((x0, z0), (x1, z0), (xm, z0 + rise))])


def gable_along_x(bm, x0, x1, y0, y1, z0, rise):
    ym = (y0 + y1) / 2
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in ((y0, z0), (y1, z0), (ym, z0 + rise))], [bm.verts.new(P(x1, y, z)) for y, z in ((y0, z0), (y1, z0), (ym, z0 + rise))])


def hip(bm, x0, y0, x1, y1, z0, rise):
    cx, cy, w2, d2 = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    r = max(0.1, abs(w2 - d2))
    top = [(cx - r, cy - 0.1), (cx + r, cy - 0.1), (cx + r, cy + 0.1), (cx - r, cy + 0.1)] if w2 >= d2 else \
          [(cx - 0.1, cy - r), (cx + 0.1, cy - r), (cx + 0.1, cy + r), (cx - 0.1, cy + r)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [bm.verts.new(P(x, y, z0 + rise)) for x, y in top])


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lattice(i, j):
    v = math.sin(i * 127.1 + j * 311.7) * 43758.5453
    return v - math.floor(v)


def vnoise(x, y):
    """Smooth value noise in -1..1."""
    i, j = math.floor(x), math.floor(y)
    fx, fy = x - i, y - j
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = lattice(i, j) + (lattice(i + 1, j) - lattice(i, j)) * sx
    b = lattice(i, j + 1) + (lattice(i + 1, j + 1) - lattice(i, j + 1)) * sx
    return 2.0 * (a + (b - a) * sy) - 1.0


def rect_d(x, y, cx, cy, w, d, r=3.0):
    """How far outside a rounded rectangle (negative inside)."""
    qx, qy = abs(x - cx) - w + r, abs(y - cy) - d + r
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


# ------------------------------------------------------------------ the ground: the square, the river on the left, St Paul's Hill behind
CCX, CCY0, CCY1, CCW = -13.0, 6.0, 29.0, 6.8          # Christ Church: middle, front, back, half width
SX0, SX1, SY0, SY1 = 0.0, 25.0, 7.0, 16.0             # the Stadthuys
TX, TY = -2.5, -9.5                                   # the clock tower
FX, FY = 9.0, -14.0                                   # Queen Victoria's fountain
WX, WY = -22.0, -29.0                                 # the windmill
HX, HY, HR, HH = 12.0, 30.0, 23.0, 11.0              # St Paul's Hill: a flat top 10 m round, then its slopes
RX0, RX1, RY0, RY1 = 5.0, 19.0, 27.0, 33.5           # the ruin of St Paul's Church on its top
ISLAND = (2.0, -13.0, 16.0, 8.0)                      # the square's middle, the road round it
RIM = PLINTH_R * 0.995 / S                            # the land's edge
STAIR = ((32.0, 3.0), (22.0, 29.0))                   # the steps up the hill


def bank_x(y):
    """The river's east bank."""
    return -31.0 + 1.8 * math.sin(y / 13.0)


def hill(x, y):
    r = math.hypot(x - HX, (y - HY) * 1.3)
    t = smooth((HR - r) / (HR - 10.0))
    return HH * t + 0.8 * vnoise(x / 6.0, y / 6.0) * t * (1.0 - t) * 4.0


def height(x, y):
    if x < bank_x(y):
        return -2.0 + 0.5 * smooth((x - bank_x(y) + 6.0) / 6.0)
    h = PL + hill(x, y)
    return 0.08 + (h - 0.08) * smooth((RIM - math.hypot(x, y)) / (2.0 + 0.5 * (h - PL)))      # down to the water at the base's edge


def seg_d(x, y, a, b):
    """How far (x, y) is from the segment a-b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    if xm < bank_x(ym):
        return 2
    e = rect_d(xm, ym, *ISLAND)
    if 0.0 < e < 6.5 or (ym < -27.0 and -5.0 < xm < 2.0):
        return 4
    if math.hypot(xm, ym) > RIM - 2.2:
        return 5
    if hill(xm, ym) > 0.4:
        return 0 if nz > 0.3 else 3
    if e <= 0.0 or (-22.0 < xm < 30.0 and -2.0 < ym < 8.0) or seg_d(xm, ym, *STAIR) < 2.2:
        return 1
    return 0


land = terrain('ground', lambda x, y: max(-0.004, (height(x / S, y / S) + SEA) * S),
               [M['mGrass'], M['paving'], M['mud'], M['mSoil'], M['mRoad'], M['bank']], pick, rings=220, segs=660)
slab('river', M['river'], [(-2.0, -2.0), (2.0, -2.0), (2.0, 2.0), (-2.0, 2.0)], G - 0.003, G + SEA * S, margin=0.015)
BEFORE = set(bpy.data.objects)
DARK, SHUT, WHITE = [], [], bmesh.new()

# the river's stone bank and its railing
BK = bmesh.new()
ys = [-46.0 + k * 1.5 for k in range(62)]
pts = [(bank_x(y), y) for y in ys if math.hypot(bank_x(y), y) < 43.6]
tops = [min(PL, height(x + 0.4, y)) + 0.05 for x, y in pts]
rows = [[BK.verts.new(P(x + dx, y, z)) for dx, z in ((-0.9, -2.2), (0.0, -2.2), (0.0, t), (-0.9, t))] for (x, y), t in zip(pts, tops)]
for ra, rb in zip(rows, rows[1:]):
    for k in range(4):
        j = (k + 1) % 4
        BK.faces.new((ra[k], ra[j], rb[j], rb[k]))
finish('riverBank', BK, M['bank'], smooth_sides=False)
tube('railTop', M['railM'], [P(x - 0.5, y, t + 1.05) for (x, y), t in zip(pts, tops)], 0.05 * S)
tube('railMid', M['railM'], [P(x - 0.5, y, t + 0.55) for (x, y), t in zip(pts, tops)], 0.035 * S)
RP = bmesh.new()
for (x, y), t in list(zip(pts, tops))[::2]:
    cube(RP, x - 0.5, y, t + 0.5, 0.08, 0.08, 1.1)
finish('railPosts', RP, M['railM'], smooth_sides=False)

# ------------------------------------------------------------------ Christ Church
CC, CR = bmesh.new(), bmesh.new()
WALL_H = 9.5
box3(CC, CCX - CCW, CCY0, CCX + CCW, CCY1, PL - 0.3, PL + WALL_H)
gable_along_y(CC, CCX - CCW, CCX + CCW, CCY0, CCY0 + 0.6, PL + WALL_H, 7.2)          # the front gable, a little proud
gable_along_y(CR, CCX - CCW - 0.6, CCX + CCW + 0.6, CCY0 + 0.6, CCY1 + 0.6, PL + WALL_H - 0.2, 7.2 + 0.4)
box3(CC, CCX - 3.6, CCY0 - 4.2, CCX + 3.6, CCY0, PL - 0.3, PL + 6.0)                 # the porch
gable_along_y(CC, CCX - 3.6, CCX + 3.6, CCY0 - 4.2, CCY0 - 3.6, PL + 6.0, 2.4)
gable_along_y(CR, CCX - 3.9, CCX + 3.9, CCY0 - 3.6, CCY0 + 0.2, PL + 5.9, 2.6)
finish('christChurch', CC, M['dutchRed'], smooth_sides=False)
finish('christChurchRoof', CR, M['tilesM'], smooth_sides=False)
box3(WHITE, CCX - CCW - 0.15, CCY0 - 0.15, CCX + CCW + 0.15, CCY1 + 0.15, PL - 0.3, PL + 0.6)        # the plinth
box3(WHITE, CCX - CCW - 0.12, CCY0 - 0.12, CCX + CCW + 0.12, CCY1 + 0.12, PL + WALL_H - 0.5, PL + WALL_H)  # the cornice
box3(WHITE, CCX - 3.75, CCY0 - 4.35, CCX + 3.75, CCY0 - 4.0, PL + 4.2, PL + 5.2)                    # the porch's name board
box3(WHITE, CCX - 0.28, CCY0 - 0.05, CCX + 0.28, CCY0 + 0.4, PL + WALL_H + 7.0, PL + WALL_H + 10.0)   # the cross
box3(WHITE, CCX - 1.2, CCY0 - 0.05, CCX + 1.2, CCY0 + 0.4, PL + WALL_H + 8.6, PL + WALL_H + 9.1)
LETTERS = []
for k in range(14):
    LETTERS.append((*xy(CCX - 3.0 + 6.0 * (k + 0.5) / 14, CCY0 - 4.36), Z(PL + 4.45), 0.24 * S, 0.5 * S, (0, -1), 'rect'))
windows('porchLetters', M['dutchRed'], LETTERS, depth=0.08 * S)
DARK.append((*xy(CCX, CCY0 - 4.22), Z(PL), 1.9 * S, 3.6 * S, (0, -1), 'round'))
for x in (-4.6, 4.6):
    SHUT.append((*xy(CCX + x, CCY0 - 0.02), Z(PL + 2.2), 1.3 * S, 4.2 * S, (0, -1), 'round'))
SHUT.append((*xy(CCX, CCY0 - 0.02), Z(PL + WALL_H + 1.0), 1.4 * S, 2.6 * S, (0, -1), 'round'))
for k in range(5):
    yy = CCY0 + 3.5 + 4.4 * k
    for s in (-1, 1):
        SHUT.append((*xy(CCX + s * (CCW + 0.02), yy), Z(PL + 2.6), 1.4 * S, 4.4 * S, (s, 0), 'round'))

# ------------------------------------------------------------------ the Stadthuys
ST, STR = bmesh.new(), bmesh.new()
SH = 10.0
box3(ST, SX0, SY0, SX1, SY1, PL - 0.3, PL + SH)
hip(STR, SX0 - 0.7, SY0 - 0.7, SX1 + 0.7, SY1 + 0.7, PL + SH, 4.2)
MXs = (SX0 + SX1) / 2
box3(ST, MXs - 3.6, SY0 - 1.6, MXs + 3.6, SY0, PL - 0.3, PL + SH + 1.2)               # the entrance bay
gable_along_y(ST, MXs - 3.6, MXs + 3.6, SY0 - 1.6, SY0 - 1.0, PL + SH + 1.2, 2.6)
gable_along_y(STR, MXs - 3.9, MXs + 3.9, SY0 - 1.0, SY0 + 2.0, PL + SH + 1.1, 2.9)
for k in range(4):                                    # steps up to the door
    box3(ST, MXs - 2.6 + 0.3 * k, SY0 - 3.6 + 0.5 * k, MXs + 2.6 - 0.3 * k, SY0 - 1.6, PL - 0.3, PL + 0.2 * (k + 1))
finish('stadthuys', ST, M['dutchRed'], smooth_sides=False)
finish('stadthuysRoof', STR, M['tilesMX'], smooth_sides=False)
box3(WHITE, SX0 - 0.12, SY0 - 0.12, SX1 + 0.12, SY1 + 0.12, PL + SH - 0.5, PL + SH)
box3(WHITE, SX0 - 0.1, SY0 - 0.1, SX1 + 0.1, SY1 + 0.1, PL + 4.6, PL + 5.0)
DARK.append((*xy(MXs, SY0 - 1.62), Z(PL + 1.0), 2.0 * S, 3.4 * S, (0, -1), 'round'))
DARK.append((*xy(MXs, SY0 - 1.62), Z(PL + SH + 1.3), 1.0 * S, 1.2 * S, (0, -1), 'round'))
for k in range(10):
    x = SX0 + 1.4 + (SX1 - SX0 - 2.8) * k / 9
    if abs(x - MXs) < 4.2:
        continue
    for z in (1.4, 6.0):
        SHUT.append((*xy(x, SY0 - 0.02), Z(PL + z), 1.1 * S, 2.6 * S, (0, -1), 'rect'))
SHUT.append((*xy(MXs, SY0 - 1.62), Z(PL + 6.0), 1.3 * S, 2.6 * S, (0, -1), 'rect'))
for k in range(3):
    for z in (1.4, 6.0):
        SHUT.append((*xy(SX1 + 0.02, SY0 + 2.5 + 3.0 * k), Z(PL + z), 1.1 * S, 2.6 * S, (1, 0), 'rect'))

# ------------------------------------------------------------------ the clock tower and the fountain in the square
CT = bmesh.new()
box3(CT, TX - 2.2, TY - 2.2, TX + 2.2, TY + 2.2, PL - 0.3, PL + 11.0)
box3(CT, TX - 2.5, TY - 2.5, TX + 2.5, TY + 2.5, PL - 0.3, PL + 1.2)
box3(CT, TX - 2.0, TY - 2.0, TX + 2.0, TY + 2.0, PL + 11.0, PL + 14.2)
finish('clockTower', CT, M['dutchRed'], smooth_sides=False)
for z in (4.0, 10.8, 14.0):
    box3(WHITE, TX - 2.35, TY - 2.35, TX + 2.35, TY + 2.35, PL + z, PL + z + 0.35)
pyramid('clockTowerRoof', M['tilesM'], *xy(TX, TY), Z(PL + 14.35), 5.0 * S, 3.4 * S)
HANDS = []
for nx, ny in ((0, -1), (1, 0), (-1, 0), (0, 1)):
    m = Matrix.Translation(P(TX + nx * 2.02, TY + ny * 2.02, PL + 12.6)) @ Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    lathe(f'clockFace{nx}{ny}', M['trimW'], [(0.0, 0.0), (1.25 * S, 0.0), (1.25 * S, 0.1 * S), (0.0, 0.1 * S)], (0, 0, 0), segs=24, matrix=m)
    HANDS.append((*xy(TX + nx * 2.14, TY + ny * 2.14), Z(PL + 12.55), 0.12 * S, 0.95 * S, (nx, ny), 'rect'))
    HANDS.append((*xy(TX + nx * 2.14 - 0.3 * ny, TY + ny * 2.14 + 0.3 * nx), Z(PL + 12.55), 0.65 * S, 0.12 * S, (nx, ny), 'rect'))
    for z in (2.0, 6.0):
        DARK.append((*xy(TX + nx * 2.21, TY + ny * 2.21), Z(PL + z), 0.8 * S, 2.2 * S, (nx, ny), 'round'))
windows('clockHands', M['recessM'], HANDS, depth=0.14 * S)
lathe('fountainBasin', M['dutchRed'], [(3.4 * S, 0.0), (3.4 * S, 0.75 * S), (3.1 * S, 0.75 * S), (3.1 * S, 0.3 * S), (0.0, 0.3 * S)], P(FX, FY, PL - 0.1), segs=48)
lathe('fountainRim', M['trimW'], [(3.45 * S, 0.0), (3.45 * S, 0.18 * S), (3.0 * S, 0.18 * S), (3.0 * S, 0.0)], P(FX, FY, PL + 0.65), segs=48)
cylinder('fountainPool', M['fountainW'], 3.1 * S, 0.3 * S, P(FX, FY, PL + 0.2), segs=48)
lathe('fountain', M['trimW'], [(1.0 * S, 0.0), (1.0 * S, 0.6 * S), (0.55 * S, 0.9 * S), (0.45 * S, 2.6 * S), (1.6 * S, 2.8 * S), (1.6 * S, 3.0 * S),
                               (0.4 * S, 3.2 * S), (0.35 * S, 4.6 * S), (0.75 * S, 4.8 * S), (0.75 * S, 5.0 * S), (0.3 * S, 5.2 * S), (0.3 * S, 5.6 * S),
                               (0.0, 5.6 * S)], P(FX, FY, PL), segs=24, smooth=True)
lathe('fountainBands', M['dutchRed'], [(0.47 * S, 0.0), (0.47 * S, 0.5 * S), (0.0, 0.5 * S)], P(FX, FY, PL + 1.6), segs=24)
blob_cloud('victoriaBust', M['trimW'], [(P(FX, FY, PL + 6.05).to_tuple(), 0.45 * S, 1.3), (P(FX, FY, PL + 6.7).to_tuple(), 0.3 * S, 1.2)], subdivisions=2)

# ------------------------------------------------------------------ the windmill by the river
lathe('windmill', M['dutchRed'], [(3.0 * S, 0.0), (3.0 * S, 1.2 * S), (2.7 * S, 1.3 * S), (2.1 * S, 8.0 * S), (2.3 * S, 8.2 * S), (0.0, 8.2 * S)],
      P(WX, WY, PL - 0.2), segs=8)
lathe('windmillCap', M['tilesM'], [(2.4 * S, 0.0), (2.1 * S, 1.2 * S), (1.2 * S, 2.4 * S), (0.0, 2.8 * S)], P(WX, WY, PL + 8.0), segs=8, smooth=True)
lathe('windmillBalcony', M['trimW'], [(3.4 * S, 0.0), (3.4 * S, 0.2 * S), (0.0, 0.2 * S)], P(WX, WY, PL + 3.2), segs=8)
SAILS = bmesh.new()
HUB = P(WX + 0.6, WY - 2.5, PL + 9.0)
for k in range(4):
    a = math.radians(30.0 + 90.0 * k)
    d = Vector((math.cos(a), 0.0, math.sin(a)))
    m = Matrix.Translation(HUB + d * 3.5 * S) @ Matrix.Rotation(-a + math.pi / 2, 4, 'Y')
    bmesh.ops.create_cube(SAILS, size=1.0, matrix=m @ Matrix.Diagonal((0.25 * S, 0.15 * S, 7.0 * S, 1)))
    bmesh.ops.create_cube(SAILS, size=1.0, matrix=m @ Matrix.Translation((0.75 * S, 0.0, 0.5 * S)) @ Matrix.Diagonal((1.3 * S, 0.06 * S, 5.6 * S, 1)))
finish('windmillSails', SAILS, M['sail'], smooth_sides=False)
DARK.append((*xy(WX, WY - 2.75), Z(PL), 1.2 * S, 2.2 * S, (0, -1), 'round'))

# ------------------------------------------------------------------ St Paul's Hill: the ruined church, its tombstones, the lighthouse, St Francis Xavier
RZ = height((RX0 + RX1) / 2, (RY0 + RY1) / 2)
RU = bmesh.new()
for x0, y0, x1, y1, h in ((RX0, RY0, RX1, RY0 + 0.9, 7.5), (RX0, RY1 - 0.9, RX1, RY1, 7.5), (RX1 - 0.9, RY0, RX1, RY1, 7.5)):
    box3(RU, x0, y0, x1, y1, RZ - 1.0, RZ + h)
add_prism(RU, [RU.verts.new(P(RX0, y, z)) for y, z in ((RY0, RZ - 1.0), (RY1, RZ - 1.0), (RY1, RZ + 7.5), ((RY0 + RY1) / 2, RZ + 11.0), (RY0, RZ + 7.5))],
          [RU.verts.new(P(RX0 + 1.0, y, z)) for y, z in ((RY0, RZ - 1.0), (RY1, RZ - 1.0), (RY1, RZ + 7.5), ((RY0 + RY1) / 2, RZ + 11.0), (RY0, RZ + 7.5))])
finish('stPauls', RU, M['laterite'], smooth_sides=False)
GAPS = []
for k in range(4):
    x = RX0 + 3.0 + (RX1 - RX0 - 5.0) * k / 3
    GAPS.append((*xy(x, RY0 - 0.02), Z(RZ + 1.8), 1.6 * S, 4.2 * S, (0, -1), 'round'))
GAPS.append((*xy(RX0 - 0.02, (RY0 + RY1) / 2), Z(RZ), 2.2 * S, 4.4 * S, (-1, 0), 'round'))
GAPS.append((*xy(RX0 - 0.02, (RY0 + RY1) / 2), Z(RZ + 6.6), 1.0 * S, 2.0 * S, (-1, 0), 'round'))
windows('stPaulsOpenings', M['recessM'], GAPS, depth=0.25 * S)
TOMBS = bmesh.new()
for k in range(9):
    x = RX0 + 2.6 + 1.6 * k
    cube(TOMBS, x, RY1 - 1.25, RZ + 1.1, 1.1, 0.25, 2.4, rot=rng.uniform(-0.05, 0.05))
    if k % 2 == 0:
        cube(TOMBS, x + 0.4, RY0 + 1.25, RZ + 0.9, 1.0, 0.25, 2.0, rot=rng.uniform(-0.05, 0.05))
finish('tombstones', TOMBS, M['tomb'], smooth_sides=False)
LHX, LHY = RX0 - 1.8, RY1 - 1.2                       # the little lighthouse beside the church's west end
LHZ = height(LHX, LHY)
lathe('hillLighthouse', M['trimW'], [(1.3 * S, 0.0), (1.3 * S, 0.4 * S), (1.0 * S, 0.6 * S), (0.85 * S, 6.5 * S), (1.3 * S, 6.7 * S), (1.3 * S, 6.9 * S),
                                    (0.0, 6.9 * S)], P(LHX, LHY, LHZ - 0.3), segs=24)
cylinder('hillLantern', M['recessM'], 0.75 * S, 1.2 * S, P(LHX, LHY, LHZ + 6.6), segs=16)
lathe('hillLanternDome', M['dutchRed'], [(0.95 * S, 0.0), (0.6 * S, 0.6 * S), (0.0, 0.9 * S)], P(LHX, LHY, LHZ + 7.8), segs=16, smooth=True)
XVX, XVY = RX0 + 1.2, RY0 - 2.4                       # St Francis Xavier in front of the ruin
XVZ = height(XVX, XVY)
cylinder('xavierPlinth', M['tomb'], 0.9 * S, 1.9 * S, P(XVX, XVY, XVZ - 0.3), segs=8)
lathe('xavier', M['marble'], [(0.55 * S, 0.0), (0.5 * S, 0.8 * S), (0.35 * S, 1.6 * S), (0.42 * S, 1.9 * S), (0.2 * S, 2.1 * S), (0.24 * S, 2.3 * S),
                              (0.0, 2.55 * S)], P(XVX, XVY, XVZ + 1.6), segs=16, smooth=True)

# the steps up St Paul's Hill from the square, east of the Stadthuys
STEPS = bmesh.new()
(SAX, SAY), (SBX, SBY) = STAIR
for k in range(40):
    t = k / 39
    x, y = SAX + (SBX - SAX) * t, SAY + (SBY - SAY) * t
    if height(x, y) < PL + 0.25:
        continue
    top = math.ceil(height(x, y) / 0.3) * 0.3
    cube(STEPS, x, y, top - 1.5, 2.6, 0.8, 3.0, rot=math.atan2(SBY - SAY, SBX - SAX) - math.pi / 2)
finish('hillSteps', STEPS, M['stepStone'], smooth_sides=False)


# ------------------------------------------------------------------ trishaws decked in flowers, round the square
def trishaw(k, x, y, ang, colours):
    m = Matrix.Translation(P(x, y, height(x, y))) @ Matrix.Rotation(ang, 4, 'Z')

    def at(px, py, pz):
        return (m @ Vector((px * S, py * S, pz * S))).to_tuple()

    body = bmesh.new()
    for cx, cy, cz, sx, sy, sz in ((0.3, 0.0, 0.95, 1.5, 1.3, 0.7), (-0.35, 0.0, 1.55, 0.25, 1.3, 1.0), (0.2, 0.0, 2.45, 1.9, 1.5, 0.12),
                                   (-0.85, -0.4, 0.8, 1.6, 0.1, 0.1), (-1.6, -0.4, 1.2, 0.5, 0.35, 0.12)):
        bmesh.ops.create_cube(body, size=1.0, matrix=m @ Matrix.Translation((cx * S, cy * S, cz * S)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))
    for px in (-0.65, 1.0):
        for py in (-0.65, 0.65):
            bmesh.ops.create_cube(body, size=1.0, matrix=m @ Matrix.Translation((px * S, py * S, 1.9 * S)) @ Matrix.Diagonal((0.08 * S, 0.08 * S, 1.1 * S, 1)))
    finish(f'trishaw{k}', body, M[colours[0]], smooth_sides=False)
    for wx, wy in ((0.3, -0.8), (0.3, 0.8), (-1.7, -0.4)):
        cylinder(f'trishawWheel{k}{wx}{wy}', M['tyre'], 0.38 * S, 0.1 * S, (0, 0, -0.05 * S), segs=14,
                 matrix=m @ Matrix.Translation((wx * S, wy * S, 0.38 * S)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    blooms = {c: [] for c in colours[1:]}
    lr = random.Random(k * 31 + 5)
    for q in range(26):
        c = colours[1 + q % (len(colours) - 1)]
        u = lr.uniform(-0.75, 1.15)
        v = lr.uniform(-0.75, 0.75)
        blooms[c].append((at(u, v, 2.6 + 0.15 * lr.random()), (0.22 + 0.1 * lr.random()) * S, 0.8))
    for q in range(14):
        c = colours[1 + q % (len(colours) - 1)]
        side = (-1, 1)[q % 2]
        blooms[c].append((at(lr.uniform(-0.4, 1.0), side * 0.72, lr.uniform(0.8, 1.3)), (0.2 + 0.08 * lr.random()) * S, 0.9))
    return blooms


BLOOMS = {}
for k, (x, y, a, cols) in enumerate(((-17.5, -8.0, 0.1, ('bloomBlue', 'bloomPink', 'bloomYellow')), (-10.0, -24.5, 1.4, ('bloomPink', 'bloomYellow', 'flame')),
                                     (21.0, -20.0, 2.0, ('bloomYellow', 'bloomPink', 'bloomBlue')), (21.5, -6.0, 1.7, ('bloomPink', 'bloomBlue', 'bloomYellow')),
                                     (6.5, -1.5, 3.1, ('bloomBlue', 'bloomYellow', 'bloomPink')))):
    for c, bl in trishaw(k, x, y, a, cols).items():
        BLOOMS.setdefault(c, []).extend(bl)

# flower beds in the square, round the fountain and the clock tower
for k, (bx, by, br) in enumerate(((-9.5, -16.5, 2.6), (14.5, -7.5, 2.4), (2.5, -18.5, 2.2), (-8.5, -7.0, 1.8))):
    lathe(f'bedKerb{k}', M['trimW'], [(br * S, 0.0), (br * S, 0.45 * S), ((br - 0.25) * S, 0.45 * S), ((br - 0.25) * S, 0.3 * S), (0.0, 0.3 * S)],
          P(bx, by, PL - 0.1), segs=32)
    lr = random.Random(k + 70)
    for q in range(int(br * br * 7)):
        a, r = lr.uniform(0, 2 * math.pi), (br - 0.5) * math.sqrt(lr.random())
        c = ('bloomPink', 'bloomYellow', 'flame', 'leaf')[q % 4]
        BLOOMS.setdefault(c, []).append((P(bx + r * math.cos(a), by + r * math.sin(a), PL + 0.35 + 0.1 * lr.random()).to_tuple(), (0.28 + 0.1 * lr.random()) * S, 0.8))
for c, bl in BLOOMS.items():
    blob_cloud(f'blooms{c}', M[c], bl, subdivisions=1)


# ------------------------------------------------------------------ trees: flame trees and palms, kept off the buildings' fronts
def palm(name, x, y, z, h, lean):
    pts = [P(x, y, z), P(x + lean * 0.3, y, z + h * 0.35), P(x + lean * 0.75, y + lean * 0.1, z + h * 0.7), P(x + lean, y + lean * 0.15, z + h)]
    tube(name + 'Trunk', M['palm'], pts, 0.24 * S)
    top = pts[-1]
    bm = bmesh.new()
    for kk in range(9):
        a = 2 * math.pi * kk / 9 + 0.2
        ca, sa = math.cos(a), math.sin(a)
        prev = None
        for q in range(5):
            t = q / 4
            c = Vector((top.x + ca * 3.6 * t * S, top.y + sa * 3.6 * t * S, top.z + (0.9 * t - 2.4 * t * t) * S))
            side = Vector((-sa, ca, 0)) * 0.62 * math.sin(math.pi * min(0.95, t * 0.85 + 0.12)) * S
            pair = (bm.verts.new(c - side), bm.verts.new(c + side))
            if prev:
                bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair
    finish(name + 'Fronds', bm, M['frond'], smooth_all=True)


for k, (x, y, h, r) in enumerate(((-28.0, -14.0, 9.0, 4.2), (-21.0, 29.0, 10.0, 4.8), (37.0, 12.0, 9.0, 4.0), (32.0, -22.0, 8.5, 4.0))):
    tree(f'flameTree{k}', *xy(x, y), h=h * S, r=r * S, mat='flame', z=Z(height(x, y)) - 0.1 * S)
for k, (x, y, h, lean) in enumerate(((-13.0, 37.0, 11.0, 0.8), (-3.0, 34.0, 12.0, -0.7), (32.0, 20.0, 11.0, 0.9), (28.0, 28.0, 10.0, -0.6),
                                     (-10.0, -37.0, 9.5, 0.7), (18.0, -35.0, 10.5, -0.8), (38.0, -8.0, 10.0, 0.5))):
    palm(f'palm{k}', x, y, height(x, y) - 0.2, h, lean)
GREEN = []
KEEP_CLEAR = [(LHX, LHY), (XVX, XVY)]
for _ in range(900):
    x, y = rng.uniform(-14, 40), rng.uniform(14, 44)
    hz = height(x, y)
    if (math.hypot(x, y) > 40.0 or hz < PL + 1.5 or rect_d(x, y, (RX0 + RX1) / 2, (RY0 + RY1) / 2, (RX1 - RX0) / 2 + 2.5, (RY1 - RY0) / 2 + 2.5) < 0.0
            or (RX0 - 4.0 < x < RX1 + 4.0 and y < RY0) or (LHX - 6.0 < x < LHX + 4.0 and y < LHY + 2.0) or x < CCX + CCW + 2.0 or seg_d(x, y, *STAIR) < 4.0
            or any(math.hypot(x - a, y - b) < 3.5 for a, b in KEEP_CLEAR) or any(math.hypot(x - a, y - b) < 3.2 for a, b, _ in GREEN)):
        continue
    GREEN.append((x, y, hz))
for k, (x, y, hz) in enumerate(GREEN[:20]):
    tree(f'hillTree{k}', *xy(x, y), h=rng.uniform(5.0, 7.5) * S, r=rng.uniform(2.4, 3.4) * S, mat=('leaf', 'leafDark')[k % 2], z=Z(hz) - 0.1 * S)

# ------------------------------------------------------------------ the river cruise boat
BTX, BTY = -38.0, 2.0
HULL = bmesh.new()
top = [(-1.6, -7.0), (1.6, -7.0), (1.6, 4.0), (0.9, 6.3), (0.0, 7.4), (-0.9, 6.3), (-1.6, 4.0)]
add_prism(HULL, [HULL.verts.new(P(BTX + x, BTY + y, 0.9)) for x, y in top], [HULL.verts.new(P(BTX + 0.8 * x, BTY + 0.92 * y, -0.7)) for x, y in top])
finish('cruiseHull', HULL, M['boatBlue'], smooth_sides=False)
DECK = bmesh.new()
cube(DECK, BTX, BTY - 1.0, 3.2, 3.4, 10.4, 0.15)
for px in (-1.45, 1.45):
    for py in (-5.8, -1.0, 3.8):
        cube(DECK, BTX + px, BTY + py, 2.05, 0.1, 0.1, 2.3)
cube(DECK, BTX, BTY - 1.0, 1.0, 3.2, 10.0, 0.2)
finish('cruiseCanopy', DECK, M['trimW'], smooth_sides=False)
box3(WHITE, BTX - 1.62, BTY - 7.02, BTX + 1.62, BTY + 4.0, 0.55, 0.85)
for k, py in enumerate((-5.0, -3.0, -1.0, 1.0, 3.0)):
    for px in (-0.8, 0.8):
        person(f'rider{k}{px}', *xy(BTX + px, BTY + py), 1.57, ('red', 'yellow', 'blue', 'green', 'white')[(k + int(px > 0)) % 5], scale=0.7, z=Z(1.1))

# ------------------------------------------------------------------ people in the square
SPOTS = [(-15.0, -3.0), (-9.0, -1.0), (-4.5, -13.0), (5.0, -10.0), (12.0, -17.5), (16.0, -11.0), (-1.0, -20.0), (23.0, 3.0), (2.0, 3.0), (-18.0, -15.0),
         (14.0, 24.5), (10.0, 24.0), (28.5, 12.0)]
for k, (x, y) in enumerate(SPOTS):
    person(f'p{k}', *xy(x, y), rng.random() * 6, ('red', 'yellow', 'blue', 'green', 'white', 'denim')[k % 6], scale=0.8, z=Z(height(x, y)) + 0.0005)

finish('whiteTrim', WHITE, M['trimW'], smooth_sides=False)
windows('openings', M['recessM'], DARK, depth=0.15 * S)
glazed('shutters', SHUT, M['trimW'], glass=M['louvre'], depth=0.12 * S)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
land.matrix_world = R @ land.matrix_world
render('melaka')

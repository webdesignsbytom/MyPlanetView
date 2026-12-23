# The wooden articular church of Hronsek (1726), one of the Wooden Churches of the Slovak Carpathians,
# in the high-quality look (hq.py, parts.py), laid out in metres. The Lutheran church built of logs
# without a nail: a cross of two arms, 23 and 18 metres long, its low log walls on a stone sill with
# thirty small windows in two rows for the galleries inside, the doors under little gabled porches; one
# great steep roof of shingles hipped at every arm's end, oak crosses on its ridge on three sides; no
# tower, as the law of 1681 forbade one, so the wooden belfry stands apart: log walls, the overhanging
# belfry with its arched openings, the tented roof, needle and cross. Four great lime trees shade the
# churchyard inside its whitewashed wall with a shingle coping, the gate and the gravel path to the
# door; the lawn round it, people.
# Run: blender -b --factory-startup -P slovak-carpathian-wooden-churches-hronsek.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material
from scenery import wood

setup()
rng = random.Random(1726)
PL = Plan(0.058, origin=(-3.9, -0.9))
S = PL.S
M['hrGrass'] = material('hrGrass', '#7ea64e', 0.9, vary='#6f9645', vary_scale=6, bump=0.3, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['hrGrass']
M['hrShingle'] = cavity(banded(material('hrShingle', '#6f6352', 0.9, vary='#5d5346', vary_scale=40, bump=0.6, bump_scale=420), 'Z', 1.0 / (0.3 * S), 0.8), 0.02, 0.45)
M['hrLog'] = cavity(banded(material('hrLog', '#634632', 0.9, vary='#533b2a', vary_scale=40, bump=0.6, bump_scale=420), 'Z', 1.0 / (0.28 * S), 0.75), 0.02, 0.45)
M['hrBoards'] = cavity(boarded(material('hrBoards', '#6a5240', 0.85, vary='#5a4535', vary_scale=30, bump=0.3, bump_scale=200), 0.26 * S, 0.4), 0.02, 0.45)
M['hrStone'] = cavity(masonry('hrStone', '#a8a092', '#71695f', scale=40.0, rough=0.9, vary='#989082'), 0.02, 0.45)
M['hrLime'] = material('hrLime', '#ebe6da', 0.9, vary='#ddd6c6', vary_scale=30, bump=0.2, bump_scale=300)
M['hrWood'] = wood_material('hrWood', '#a07a52', '#6e4f33')
M['hrDark'] = material('hrDark', '#231c16', 0.95)
M['hrGlass'] = material('hrGlass', '#3b4650', 0.2, coat=0.6)
M['hrIron'] = material('hrIron', '#2a2826', 0.45, metallic=0.6)
M['hrPath'] = material('hrPath', '#cdbf9f', 0.9, vary='#b9aa8a', vary_scale=60, bump=0.3, bump_scale=600)
M['hrBark'] = material('hrBark', '#5a4b3c', 0.9, bump=0.6, bump_scale=300)
K = Kit(PL)


def framed(x, y, nx, ny, z, w, h):
    """A small window: its glass deep in a light plank frame with a sill."""
    K.opening('glass', x, y, z, w, h, nx, ny, 'rect', 0.22)
    K.relief('wood', x, y, nx, ny, -0.06, 0.1, [(-w / 2 - 0.14, z - 0.16), (w / 2 + 0.14, z - 0.16), (w / 2 + 0.14, z + h + 0.14), (-w / 2 - 0.14, z + h + 0.14)])


def cross(x, y, z, h=1.8, along_x=True, name='cross'):
    """An oak cross standing on the ridge."""
    K.box('wood', x - 0.1, y - 0.1, x + 0.1, y + 0.1, z, z + h)
    if along_x:
        K.box('wood', x - 0.09, y - 0.55, x + 0.09, y + 0.55, z + 0.66 * h - 0.09, z + 0.66 * h + 0.09)
    else:
        K.box('wood', x - 0.55, y - 0.09, x + 0.55, y + 0.09, z + 0.66 * h - 0.09, z + 0.66 * h + 0.09)


# ------------------------------------------------------------------ the church: a cross of two arms on a stone sill, log walls, two rows of windows
LX, LY = 11.5, 4.25                                   # the long arm's half-length and half-width (east-west)
SX, SY = 4.25, 9.0                                    # the short arm's (north-south)
ZW = 4.1                                              # the walls' top
LONG = [(-LX, -LY), (LX, -LY), (LX, LY), (-LX, LY)]
SHORT = [(-SX, -SY), (SX, -SY), (SX, SY), (-SX, SY)]
for arm in (LONG, SHORT):
    K.solid('stone', offset_outline(arm, 0.2), -0.2, 0.55)
    K.solid('log', arm, 0.5, ZW)
    K.band('wood', arm, ZW - 0.3, ZW, 0.06)          # the wall plate under the eaves
ROWS = ((1.05, 1.05), (2.65, 0.8))                    # the windows' sills and heights: the floor's, the galleries'
for z, h in ROWS:
    for x in (-9.3, -6.4, 6.4, 9.3):                  # along the long arm's sides
        framed(x, -LY, 0.0, -1.0, z, 0.8, h)
        framed(x, LY, 0.0, 1.0, z, 0.8, h)
    for y in (-6.6, 6.6):                             # along the short arm's sides
        framed(-SX, y, -1.0, 0.0, z, 0.8, h)
        framed(SX, y, 1.0, 0.0, z, 0.8, h)
    for y in (-2.0, 2.0):                             # the west end
        framed(-LX, y, -1.0, 0.0, z, 0.8, h)
    for y in (-3.1, 3.1):                             # the east end, either side of its door
        framed(LX, y, 1.0, 0.0, z, 0.8, h)
    framed(-2.0, SY, 0.0, 1.0, z, 0.8, h)             # the north end
    framed(2.0, SY, 0.0, 1.0, z, 0.8, h)
for z, h in ROWS:                                     # the south end, either side of the door
    for x in (-3.1, 3.1):
        framed(x, -SY, 0.0, -1.0, z, 0.8, h)


def door(x, y, nx, ny, w=1.6, h=2.3):
    """A plank door deep in its frame, under a little gabled porch on two posts."""
    K.opening('dark', x, y, 0.5, w, h, nx, ny, 'rect', 0.3)
    K.relief('wood', x, y, nx, ny, -0.06, 0.14, [(-w / 2 - 0.2, 0.45), (w / 2 + 0.2, 0.45), (w / 2 + 0.2, h + 0.7), (-w / 2 - 0.2, h + 0.7)])
    tx, ty = -ny, nx                                  # along the wall
    for u in (-1.5, 1.5):
        px, py = x + tx * u + nx * 2.1, y + ty * u + ny * 2.1
        K.box('wood', px - 0.13, py - 0.13, px + 0.13, py + 0.13, 0.4, 3.0)
    if nx == 0.0:
        K.prism_y('shingle', min(y, y + ny * 2.6), max(y, y + ny * 2.6), [(x - 2.0, 2.95), (x + 2.0, 2.95), (x, 4.15)])
    else:
        K.prism_x('shingle', min(x, x + nx * 2.6), max(x, x + nx * 2.6), [(y - 2.0, 2.95), (y + 2.0, 2.95), (y, 4.15)])
    sx, sy = x + nx * 1.4, y + ny * 1.4               # its stone step
    hx, hy = 1.5 * abs(ny) + 0.6 * abs(nx), 1.5 * abs(nx) + 0.6 * abs(ny)
    K.box('stone', sx - hx, sy - hy, sx + hx, sy + hy, -0.2, 0.38)


door(0.0, -SY, 0.0, -1.0)                             # the main door, to the gate
door(LX, 0.0, 1.0, 0.0)

# ------------------------------------------------------------------ the great roof: each arm hipped at its end, the two crossing at one ridge
ZE, RISE, EAVE = ZW - 0.1, 7.6, 0.85
K.hip('shingle', -LX, -LY, LX, LY, ZE, RISE, over=EAVE)
K.hip('shingle', -SX, -SY, SX, SY, ZE, RISE, over=EAVE)
RL = LX + EAVE - (LY + EAVE)                          # where the long ridge ends and its hips begin
RS = SY + EAVE - (SX + EAVE)
K.box('wood', -RL, -0.14, RL, 0.14, ZE + RISE - 0.15, ZE + RISE + 0.12)   # the ridge boards
K.box('wood', -0.14, -RS, 0.14, RS, ZE + RISE - 0.15, ZE + RISE + 0.12)
cross(-RL, 0.0, ZE + RISE, along_x=True, name='crossW')
cross(RL, 0.0, ZE + RISE, along_x=True, name='crossE')
cross(0.0, -RS, ZE + RISE, along_x=False, name='crossS')

# ------------------------------------------------------------------ the belfry apart: log walls, the overhanging belfry, the tented roof, needle and cross
BX, BY = -17.0, -3.5
TB, TT, ZT = 2.5, 2.0, 9.0                            # its half-width at the ground and at the top of the walls, their top
bm = K.bm('log')
sq = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
add_prism(bm, [bm.verts.new(PL.p(BX + TB * a, BY + TB * b, 0.4)) for a, b in sq], [bm.verts.new(PL.p(BX + TT * a, BY + TT * b, ZT)) for a, b in sq])
K.solid('stone', [(BX - TB - 0.25, BY - TB - 0.25), (BX + TB + 0.25, BY - TB - 0.25), (BX + TB + 0.25, BY + TB + 0.25), (BX - TB - 0.25, BY + TB + 0.25)], -0.2, 0.45)
K.opening('dark', BX + TB * 0.98, BY, 0.45, 1.1, 2.0, 1.0, 0.0, 'rect', 0.3)       # its door, to the church
K.relief('wood', BX + TB * 0.98, BY, 1.0, 0.0, -0.08, 0.14, [(-0.75, 0.4), (0.75, 0.4), (0.75, 2.65), (-0.75, 2.65)])
for z in (4.0, 6.6):                                   # slit windows
    hz = TB + (TT - TB) * (z + 0.4) / ZT
    K.opening('dark', BX, BY - hz, z, 0.3, 0.8, 0.0, -1.0, 'rect', 0.25)
    K.opening('dark', BX + hz, BY, z, 0.3, 0.8, 1.0, 0.0, 'rect', 0.25)
BH, ZB0, ZB1 = 2.45, 8.8, 11.8                         # the belfry: its half-width, floor, top
BSQ = [(BX - BH, BY - BH), (BX + BH, BY - BH), (BX + BH, BY + BH), (BX - BH, BY + BH)]
K.box('boards', BX - BH, BY - BH, BX + BH, BY + BH, ZB0, ZB1)
K.band('wood', BSQ, ZB0, ZB0 + 0.2, 0.12)
K.band('wood', BSQ, ZB1 - 0.25, ZB1, 0.1)
for nx, ny in ((0.0, -1.0), (0.0, 1.0), (-1.0, 0.0), (1.0, 0.0)):
    for u in (-1.2, 0.0, 1.2):
        K.opening('dark', BX + nx * BH - ny * u, BY + ny * BH + nx * u, ZB0 + 0.9, 0.62, 1.3, nx, ny, 'round', 0.26)
K.hip('shingle', BX - BH, BY - BH, BX + BH, BY + BH, ZB1 - 0.05, 4.4, over=0.65)
bm = K.bm('shingle')                                   # the needle
add_prism(bm, [bm.verts.new(PL.p(BX + 0.34 * a, BY + 0.34 * b, ZB1 + 3.4)) for a, b in sq], [bm.verts.new(PL.p(BX + 0.03 * a, BY + 0.03 * b, ZB1 + 6.6)) for a, b in sq])
K.blob('iron', BX, BY, ZB1 + 6.6, 0.24)
K.box('iron', BX - 0.06, BY - 0.06, BX + 0.06, BY + 0.06, ZB1 + 6.6, ZB1 + 8.0)
K.box('iron', BX - 0.06, BY - 0.42, BX + 0.06, BY + 0.42, ZB1 + 7.4, ZB1 + 7.52)

# ------------------------------------------------------------------ the churchyard: its whitewashed wall with a shingle coping round the yard, the gate, the gravel paths
YC, YH, YR = (-3.75, -1.25), (19.75, 13.75), 6.0       # the yard: its middle, half-sizes, the rounding of its corners
GX, GY = 0.0, YC[1] - YH[1]                            # the gate, on the south side before the main door


def yard_outline(step=1.8):
    """The wall's line round the yard, anticlockwise: a corner's arc, then the side to the next."""
    cx, cy = YC
    hx, hy = YH[0] - YR, YH[1] - YR
    corners = ((hx, -hy, -90.0), (hx, hy, 0.0), (-hx, hy, 90.0), (-hx, -hy, 180.0))
    arcs = [[(cx + qx + YR * math.cos(math.radians(a0 + 15.0 * j)), cy + qy + YR * math.sin(math.radians(a0 + 15.0 * j))) for j in range(7)]
            for qx, qy, a0 in corners]
    pts = []
    for i, arc in enumerate(arcs):
        pts += arc
        (ex, ey), (tx, ty) = arc[-1], arcs[(i + 1) % 4][0]
        n = max(1, int(math.hypot(tx - ex, ty - ey) / step))
        pts += [(ex + (tx - ex) * j / n, ey + (ty - ey) * j / n) for j in range(1, n)]
    return pts


WALL = yard_outline()
bmw, bmr = K.bm('lime'), K.bm('shingle')
for k, a in enumerate(WALL):
    b = WALL[(k + 1) % len(WALL)]
    if abs(a[1] - GY) < 0.01 and abs(b[1] - GY) < 0.01:  # the south side, running east: open for the gateway
        if a[0] > GX - 1.9 and b[0] < GX + 1.9:
            continue
        if a[0] < GX - 1.9 < b[0]:
            b = (GX - 1.9, b[1])
        elif a[0] < GX + 1.9 < b[0]:
            a = (GX + 1.9, a[1])
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, ny = (b[1] - a[1]) / length, -(b[0] - a[0]) / length
    PL.solid(bmw, [(a[0] - nx * 0.25, a[1] - ny * 0.25), (b[0] - nx * 0.25, b[1] - ny * 0.25), (b[0] + nx * 0.25, b[1] + ny * 0.25), (a[0] + nx * 0.25, a[1] + ny * 0.25)], -0.2, 1.3)
    prof = [(-0.42, 1.25), (0.42, 1.25), (0.0, 1.62)]
    add_prism(bmr, [bmr.verts.new(PL.p(a[0] + nx * u, a[1] + ny * u, z)) for u, z in prof], [bmr.verts.new(PL.p(b[0] + nx * u, b[1] + ny * u, z)) for u, z in prof])
for px in (GX - 1.9, GX + 1.9):                         # the gate piers either side
    K.box('lime', px - 0.45, GY - 0.45, px + 0.45, GY + 0.45, -0.2, 2.1)
    K.hip('shingle', px - 0.45, GY - 0.45, px + 0.45, GY + 0.45, 2.1, 0.55, over=0.12)
slab('hrPath', M['hrPath'], [PL.xy(x, y) for x, y in ((-1.1, GY - 14.0), (1.1, GY - 14.0), (1.1, -SY - 2.6), (-1.1, -SY - 2.6))], G - 0.002, G + 0.002, margin=0.006, ground=False)
slab('hrApron', M['hrPath'], [PL.xy(x, y) for x, y in ((-2.6, -SY - 2.7), (2.6, -SY - 2.7), (2.6, -SY - 0.2), (-2.6, -SY - 0.2))], G - 0.002, G + 0.002, margin=0.006, ground=False)


# ------------------------------------------------------------------ the four old lime trees: each a group of lumpy crowns, lower than the church's roof
def in_yard(xm, ym, m):
    """Inside the wall by m metres."""
    dx = max(0.0, abs(xm - YC[0]) - (YH[0] - YR))
    dy = max(0.0, abs(ym - YC[1]) - (YH[1] - YR))
    return math.hypot(dx, dy) < YR - m


def keep_clear(x, y, r):
    """True where a crown must not stand: over the church or the belfry, past the wall, on the path."""
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S
    if (abs(xm) < LX + 1.0 + 0.6 * m and abs(ym) < LY + 1.0 + 0.6 * m) or (abs(xm) < SX + 1.0 + 0.6 * m and abs(ym) < SY + 2.8 + 0.6 * m):
        return True
    if abs(xm - BX) < TB + 1.0 + 0.6 * m and abs(ym - BY) < TB + 1.0 + 0.6 * m:
        return True
    return not in_yard(xm, ym, 0.5 * m + 0.6) or (abs(xm) < 2.0 + m and ym < -SY)


for k, (tx, ty, seed) in enumerate(((13.2, -10.6, 3), (-18.0, 7.5, 5), (9.5, 9.0, 7), (-9.0, 9.4, 11))):
    wood(area=(*PL.xy(tx, ty), 4.2 * S), kind='broadleaf', size=3.3 * S, cap=5, seed=seed, avoid=keep_clear, edge=0.2, gaps=0.0,
         colours=('#4f7d30', '#5a8634', '#46702a'))

# ------------------------------------------------------------------ people
K.people([(GX + 0.4, GY - 2.6), (GX - 0.5, GY - 5.4), (0.3, -SY - 4.6), (-0.6, -SY - 6.2), (1.4, -SY - 2.1), (-1.5, -SY - 1.9),
          (-13.5, -4.5), (-13.0, -2.0), (8.0, -7.5), (9.0, -8.3), (-9.5, -7.2), (12.5, -6.5), (-5.5, 10.5), (6.0, -14.0)],
         PL.people_scale(1.5), seed=1726)

K.build({'log': M['hrLog'], 'shingle': M['hrShingle'], 'boards': M['hrBoards'], 'stone': M['hrStone'], 'wood': M['hrWood'],
         'dark': M['hrDark'], 'glass': M['hrGlass'], 'iron': M['hrIron'], 'lime': M['hrLime']})
render('slovak-carpathian-wooden-churches-hronsek')

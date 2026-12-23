# Fontenay Abbey, France, in the high-quality look (hq.py, parts.py), laid out in metres: the Cistercian abbey
# founded by Saint Bernard in 1118, in pale golden stone under steep brown Burgundy tiles, plain as the order
# wanted it and with no bell tower. The church: its west front with the round-arched doorway in its orders,
# the row of corbels that held the lost porch's roof and the seven round-headed windows, the buttresses; the
# nave under its steep roof, the aisles under lean-tos with their buttresses and small windows, the transept
# with its gables, the low chapels on its east side, the square presbytery and its gable. The cloister on
# the church's south side: its four walks under one ring of lean-to roofs, each bay a round relieving arch
# over twin arches on paired colonnettes between buttresses, the lawn of the garth, the walls left by the
# lost ranges with their blocked arches. The east range of the chapter house, the monks' room and the
# dormitory over them, two storeys under a great roof, its gable and the warming room's chimneys. The forge
# to the south with its heavy buttresses, the canal along it and the mill race running in under its wall;
# lawns, gravel walks, clipped yews, people, and the woods of the valley round about.
# The forge is drawn a little shorter and nearer the cloister than it stands.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P fontenay.py -- fontenay-1024.png 1024 fontenay.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(464918)
PL = Plan(0.0255, origin=(-6.0, -10.0))
S = PL.S

M['fnStone'] = cavity(material('fnStone', '#e6d5b5', 0.72, vary='#d5c29f', vary_scale=22, bump=0.22, bump_scale=240), 0.02, 0.5)
M['fnShade'] = cavity(material('fnShade', '#c9b590', 0.78, vary='#b9a580', vary_scale=22, bump=0.22, bump_scale=240), 0.02, 0.5)
M['fnTrim'] = material('fnTrim', '#efe3c8', 0.62, vary='#e1d3b5', vary_scale=20, bump=0.15, bump_scale=240)
M['fnTile'] = banded(material('fnTile', '#8a5d43', 0.8, vary='#76503a', vary_scale=16, bump=0.2, bump_scale=200), 'Z', 64.0, 0.3)
M['fnDark'] = material('fnDark', '#3b3530', 0.8, vary='#302b27', vary_scale=30)
M['fnDoor'] = material('fnDoor', '#5b4030', 0.7, vary='#4d3626', vary_scale=40)
M['fnGlass'] = material('fnGlass', '#2f3a4c', 0.3, vary='#3a4458', vary_scale=8)
M['fnLawn'] = material('fnLawn', '#77a24b', 0.95, vary='#86ae55', vary_scale=14, bump=0.3, bump_scale=200)
M['fnGarth'] = material('fnGarth', '#82b052', 0.95, vary='#8fba5d', vary_scale=18, bump=0.3, bump_scale=220)
M['fnMeadow'] = material('fnMeadow', '#8daa53', 0.95, vary='#a2b660', vary_scale=40, bump=0.4, bump_scale=260)
M['fnGravel'] = material('fnGravel', '#d9ccb0', 0.95, vary='#cabd9f', vary_scale=40, bump=0.3, bump_scale=380)
M['fnLeaf'] = material('fnLeaf', '#4d7d38', 0.85, vary='#5d8c42', vary_scale=16, bump=0.45, bump_scale=120)
M['fnYew'] = material('fnYew', '#2e5a2e', 0.85, vary='#386838', vary_scale=20, bump=0.4, bump_scale=160)
M['fnLeaf2'] = material('fnLeaf2', '#5f8a3c', 0.85, vary='#6f9846', vary_scale=16, bump=0.45, bump_scale=120)

XW = -38.0                     # the church's west front
YC = 22.0                      # the church's axis
YN0, YN1 = 17.6, 26.4          # the nave's walls
YA0, YA1 = 13.4, 30.6          # the aisles' walls
ZA, ZAR, ZN = 9.0, 13.0, 15.5  # the aisles' walls, their roofs against the nave, the nave's walls
GX0, GY0, GX1, GY1 = -29.5, -19.5, -2.5, 8.9      # the garth, inside the arcades
CX0, CY0 = -34.0, -24.0                            # the cloister's outer corner (south-west)
ER = (2.0, -42.0, 14.0, 7.0)                       # the east range
FG = (-20.0, -56.0, 24.0, -44.0)                   # the forge
CANAL = (-62.1, -58.9)
RACE = (3.9, 6.1)


# ------------------------------------------------------------------ the ground: lawns, walks, the garth, water
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def wet(X, Y):
    return (CANAL[0] < Y < CANAL[1]) or (RACE[0] < X < RACE[1] and CANAL[1] - 0.2 < Y < FG[1] + 0.1)


def height(x, y):
    return -0.5 * S if wet(*plan_of(x, y)) else 0.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if z < -0.25 * S:
        return 2
    if GX0 < X < GX1 and GY0 < Y < GY1:
        return 4
    if (-52.0 < X < XW and 6.0 < Y < 36.0) or (X < -52.0 and 18.5 < Y < 25.5):     # the forecourt and the drive
        return 1
    if (-47.0 < X < -42.0 and -42.0 < Y < 6.0) or (-47.0 < X < 27.0 and -43.0 < Y < -39.5) or (-3.0 < X < 16.0 and -45.0 < Y < -42.0) or \
            (CANAL[1] < Y < CANAL[1] + 1.6 and -40.0 < X < 30.0):
        return 1                                                                  # the gravel walks
    if PL.r(X, Y) > 46.0:
        return 3
    return 0


land = ground_tile(height, [M['fnLawn'], M['fnGravel'], M['water'], M['fnMeadow'], M['fnGarth']], pick, rings=340, segs=1000, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def chevron_x(role, x0, x1, ya, yb, z, ridge, over=0.6, thick=0.6):
    """A gabled roof run along x as a slab, so a stone gable under it shows at its ends."""
    ym = (ya + yb) / 2
    K.prism_x(role, x0, x1, [(ya - over, z), (ym, ridge + thick), (yb + over, z), (yb, z), (ym, ridge), (ya, z)])


def chevron_y(role, y0, y1, xa, xb, z, ridge, over=0.6, thick=0.6):
    xm = (xa + xb) / 2
    K.prism_y(role, y0, y1, [(xa - over, z), (xm, ridge + thick), (xb + over, z), (xb, z), (xm, ridge), (xa, z)])


def round_window(x, y, z, w, h, nx, ny, glass='glass'):
    """A plain round-headed window, deeply set in its frame."""
    K.opening('trim', x, y, z - 0.15, w + 0.45, h + 0.35, nx, ny, 'round', 0.3)
    K.opening(glass, x, y, z, w, h, nx, ny, 'round', 0.38)


# ------------------------------------------------------------------ the church
K.box('stone', XW, YA0, 2.0, YA1, -0.2, ZA)                                      # the aisles
K.box('stone', XW, YN0, 2.0, YN1, -0.2, ZN)                                      # the nave
K.box('stone', 2.0, 7.0, 11.0, 37.0, -0.2, ZN)                                   # the transept
K.box('stone', 11.0, 17.5, 20.0, 26.5, -0.2, 12.0)                               # the presbytery
for y0, y1, r0, r1 in ((7.0, 17.5, 6.7, 17.5), (26.5, 37.0, 26.5, 37.3)):      # the chapels on the transept's east side
    K.box('stone', 11.0, y0, 15.2, y1, -0.2, 6.6)
    K.prism_y('tile', r0, r1, [(15.7, 6.5), (11.0, 9.5), (11.0, 9.05), (15.7, 6.05)])
    K.buttress(15.2, (y0 + y1) / 2, 1.0, 0.0, 1.0, 0.8, 6.0, steps=1)
K.opening('trim', 13.1, 7.0, 2.3, 1.3, 2.6, 0.0, -1.0, 'round', 0.3)
K.opening('glass', 13.1, 7.0, 2.5, 0.8, 2.2, 0.0, -1.0, 'round', 0.38)
K.prism_x('tile', XW, 2.0, [(YA0 - 0.5, ZA - 0.1), (YN0, ZAR), (YN0, ZAR - 0.42), (YA0 - 0.5, ZA - 0.5)])       # the aisles' lean-tos
K.prism_x('tile', XW, 2.0, [(YA1 + 0.5, ZA - 0.1), (YN1, ZAR), (YN1, ZAR - 0.42), (YA1 + 0.5, ZA - 0.5)])
K.prism_x('stone', XW, XW + 1.0, [(YN0, ZN), (YN1, ZN), (YC, 22.0)])                                       # the west gable
chevron_x('tile', XW - 0.3, 6.5, YN0, YN1, ZN - 0.3, 22.3)                                                  # the nave's roof
K.prism_y('stone', 7.0, 8.0, [(2.0, ZN), (11.0, ZN), (6.5, 22.0)])                                         # the transept's gables
K.prism_y('stone', 36.0, 37.0, [(2.0, ZN), (11.0, ZN), (6.5, 22.0)])
chevron_y('tile', 6.7, 37.3, 2.0, 11.0, ZN - 0.3, 22.3)
K.prism_x('stone', 19.0, 20.0, [(17.5, 12.0), (26.5, 12.0), (YC, 18.2)])                                    # the presbytery's gable
chevron_x('tile', 8.0, 20.3, 17.5, 26.5, 11.7, 18.5)
K.string_course('trim', [(XW, YA0), (2.0, YA0), (2.0, YA1), (XW, YA1)], ZA - 0.25, out=0.25, h=0.3)
K.string_course('trim', [(XW, YN0), (2.0, YN0), (2.0, YN1), (XW, YN1)], ZN - 0.25, out=0.25, h=0.3)
K.blob('stone', XW + 0.2, YC, 23.0, 0.45, 1.6)
K.relief('stone', XW + 0.2, YC, -1.0, 0.0, -0.1, 0.25, [(-0.15, 22.0), (0.15, 22.0), (0.15, 24.4), (-0.15, 24.4)])
K.relief('stone', XW + 0.2, YC, -1.0, 0.0, -0.1, 0.25, [(-0.7, 23.5), (0.7, 23.5), (0.7, 23.8), (-0.7, 23.8)])

# the west front: the doorway, the corbels of the lost porch, the seven windows, the buttresses
K.portal(XW, YC, 0.0, 2.3, 4.2, -1.0, 0.0, orders=3, shape='round', frame='trim', inner='shade', door='door')
K.opening('trim', XW, YC, 3.05, 2.3, 1.2, -1.0, 0.0, 'round', 0.26)
for k in range(9):
    K.side_prism('trim', XW, YN0 + 1.3 + k * (YN1 - YN0 - 2.6) / 8, -1.0, 0.0, 0.4, [(-0.2, 6.3), (0.65, 6.6), (0.65, 6.95), (-0.2, 6.95)])
for y in (YC - 1.9, YC, YC + 1.9):
    round_window(XW, y, 8.0, 1.1, 3.4, -1.0, 0.0)
for y in (YC - 1.0, YC + 1.0):
    round_window(XW, y, 12.4, 1.0, 2.8, -1.0, 0.0)
for y in ((YA0 + YN0) / 2, (YA1 + YN1) / 2):
    round_window(XW, y, 4.2, 1.0, 3.0, -1.0, 0.0)
for y in (YN0, YN1):
    K.buttress(XW, y, -1.0, 0.0, 1.6, 1.5, 13.5, steps=2)
for y in (YA0 + 0.5, YA1 - 0.5):
    K.buttress(XW, y, -1.0, 0.0, 1.0, 1.1, 8.0, steps=2)

# down the sides: buttresses and small windows
for k in range(1, 8):
    x = XW + 5.0 * k
    K.buttress(x, YA0, 0.0, -1.0, 1.1, 0.9, 8.6, steps=1)
    K.buttress(x, YA1, 0.0, 1.0, 1.2, 1.2, 8.4, steps=2)
for k in range(8):
    x = XW + 2.5 + 5.0 * k
    round_window(x, YA0, 7.0, 0.8, 1.6, 0.0, -1.0)
    round_window(x, YA1, 4.0, 1.0, 2.8, 0.0, 1.0)
round_window(2.0, 10.2, 9.0, 1.0, 3.0, -1.0, 0.0)
round_window(15.5, 17.5, 9.8, 1.0, 1.6, 0.0, -1.0)
round_window(15.5, 26.5, 9.8, 1.0, 1.6, 0.0, 1.0)
for y in (YC - 2.6, YC, YC + 2.6):                                               # the presbytery's east wall
    round_window(20.0, y, 3.5, 1.1, 3.4, 1.0, 0.0)
    round_window(20.0, y, 8.0, 1.0, 2.8, 1.0, 0.0)
round_window(20.0, YC, 13.6, 0.9, 1.6, 1.0, 0.0)
K.buttress(19.4, 17.5, 0.0, -1.0, 1.1, 1.0, 11.0, steps=2)
K.buttress(19.4, 26.5, 0.0, 1.0, 1.1, 1.0, 11.0, steps=2)


# ------------------------------------------------------------------ the cloister
def arcade(x0, y0, x1, y1, n):
    """A cloister walk's arcade on the garth's edge from (x0, y0) to (x1, y1), the garth to its right: n
    bays, each a round relieving arch over twin arches on paired colonnettes, between buttresses."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    w = length / n
    W = w - 1.5
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    K.relief('trim', cx, cy, nx, ny, -0.1, 0.18, [(-length / 2, 0.7), (length / 2, 0.7), (length / 2, 0.9), (-length / 2, 0.9)])
    K.relief('trim', cx, cy, nx, ny, -0.1, 0.22, [(-length / 2, 3.55), (length / 2, 3.55), (length / 2, 3.9), (-length / 2, 3.9)])
    for k in range(n):
        bx, by = x0 + ux * w * (k + 0.5), y0 + uy * w * (k + 0.5)
        K.opening('shade', bx, by, 1.9, W, 1.5, nx, ny, 'round', 0.12)
        K.relief('trim', bx, by, nx, ny, -0.1, 0.16, [(u, 0.9 + z) for u, z in K.arch_band(W + 0.32, 2.66, W, 2.5, 'round')])
        for s in (-1, 1):
            u = s * (W / 4 + 0.06)
            K.opening('dark', bx + ux * u, by + uy * u, 0.9, (W - 0.45) / 2, 1.85, nx, ny, 'round', 0.45)
            K.opening('trim', bx + ux * s * (W / 2 - 0.12), by + uy * s * (W / 2 - 0.12), 0.9, 0.24, 1.2, nx, ny, 'rect', 0.55)
        K.opening('trim', bx, by, 0.9, 0.36, 1.25, nx, ny, 'rect', 0.62)
        K.opening('trim', bx, by, 2.1, 0.62, 0.22, nx, ny, 'rect', 0.66)
    for k in range(1, n):
        K.side_prism('stone', x0 + ux * w * k, y0 + uy * w * k, nx, ny, 0.95, [(-0.3, -0.2), (0.85, -0.2), (0.85, 2.6), (0.25, 3.5), (-0.3, 3.5)])


K.box('stone', GX0 - 0.9, GY0 - 0.9, GX1 + 0.9, GY0, -0.2, 3.9)                  # the arcade walls
K.box('stone', GX0 - 0.9, GY1, GX1 + 0.9, GY1 + 0.9, -0.2, 3.9)
K.box('stone', GX0 - 0.9, GY0, GX0, GY1, -0.2, 3.9)
K.box('stone', GX1, GY0, GX1 + 0.9, GY1, -0.2, 3.9)
arcade(GX1, GY0, GX0, GY0, 6)
arcade(GX0, GY1, GX1, GY1, 6)
arcade(GX0, GY0, GX0, GY1, 6)
arcade(GX1, GY1, GX1, GY0, 6)
for x, y in ((GX0, GY0), (GX1, GY0), (GX1, GY1), (GX0, GY1)):                   # the corner piers
    K.box('stone', x - 0.6, y - 0.6, x + 0.6, y + 0.6, -0.2, 3.6)

# the walls of the lost ranges, south and west, with their blocked arches and the doorway
K.box('stone', CX0 - 0.6, CY0 - 0.6, 2.0, CY0, -0.2, 7.0)
K.box('stone', CX0 - 0.6, CY0, CX0, YA0, -0.2, 7.0)
K.box('trim', CX0 - 0.75, CY0 - 0.75, 2.0, CY0 + 0.15, 7.0, 7.25)
K.box('trim', CX0 - 0.75, CY0 + 0.15, CX0 + 0.15, YA0, 7.0, 7.25)
for x in (-28.0, -19.0, -10.0, -1.0):
    K.opening('shade', x, CY0 - 0.6, 0.0, 2.4, 4.4, 0.0, -1.0, 'round', 0.2)
    K.opening('trim', x, CY0 - 0.6, 3.15, 2.4, 1.25, 0.0, -1.0, 'round', 0.26)
for y in (-18.0, -6.0, 6.0):
    K.opening('shade', CX0 - 0.6, y, 0.0, 2.6, 4.8, -1.0, 0.0, 'round', 0.2)
K.portal(CX0 - 0.6, 0.0, 0.0, 1.8, 3.4, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='shade', door='door')

# the walks' roofs: one ring of lean-tos from the arcades' eaves up to the walls behind
bm = K.bm('tile')
inner = [(GX0 + 0.5, GY0 + 0.5), (GX1 - 0.5, GY0 + 0.5), (GX1 - 0.5, GY1 - 0.5), (GX0 + 0.5, GY1 - 0.5)]
outer = [(CX0, CY0), (2.0, CY0), (2.0, YA0), (CX0, YA0)]
it = [bm.verts.new(PL.p(x, y, 3.75)) for x, y in inner]
ot = [bm.verts.new(PL.p(x, y, 6.6)) for x, y in outer]
ib = [bm.verts.new(PL.p(x, y, 3.45)) for x, y in inner]
ob = [bm.verts.new(PL.p(x, y, 6.3)) for x, y in outer]
for k in range(4):
    j = (k + 1) % 4
    bm.faces.new((ot[k], ot[j], it[j], it[k]))
    bm.faces.new((ob[k], ib[k], ib[j], ob[j]))
    bm.faces.new((it[k], it[j], ib[j], ib[k]))
    bm.faces.new((ot[k], ob[k], ob[j], ot[j]))


# ------------------------------------------------------------------ the east range: chapter house, monks' room, dormitory
x0, y0, x1, y1 = ER
K.box('stone', x0, y0, x1, y1, -0.2, 11.5)
K.prism_y('stone', y0, y0 + 1.0, [(x0, 11.2), (x1, 11.2), ((x0 + x1) / 2, 20.2)])
chevron_y('tile', y0 - 0.6, y1, x0, x1, 11.2, 20.3)
K.string_course('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 6.0, out=0.2, h=0.3)
for y in (-39.0, -35.0, -31.0, -27.0):
    round_window(x0, y, 1.6, 1.3, 2.8, -1.0, 0.0)
    round_window(x0, y, 7.2, 0.9, 2.2, -1.0, 0.0)
for k in range(8):
    round_window(x0, -20.5 + 3.5 * k, 7.5, 0.8, 1.9, -1.0, 0.0)
for y in (-37.0, -33.0, -29.0, -25.0):
    K.buttress(x0, y, -1.0, 0.0, 1.0, 1.0, 9.5, steps=2)
for x in (5.0, 11.0):
    round_window(x, y0, 1.6, 1.3, 2.9, 0.0, -1.0)
    round_window(x, y0, 7.2, 1.0, 2.4, 0.0, -1.0)
K.portal((x0 + x1) / 2, y0, 0.0, 1.6, 3.0, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='shade', door='door')
K.opening('trim', (x0 + x1) / 2, y0, 13.4, 1.5, 1.5, 0.0, -1.0, 'round', 0.3)
K.opening('glass', (x0 + x1) / 2, y0, 13.6, 1.1, 1.1, 0.0, -1.0, 'round', 0.38)
for x in (x0, x1):
    K.buttress(x + (0.6 if x == x0 else -0.6), y0, 0.0, -1.0, 1.2, 1.2, 10.0, steps=2)
for y in (-35.0, -30.0):
    K.chimney(5.2, y, 15.0, 5.6, w=1.2, role='stone', cap='trim')


# ------------------------------------------------------------------ the forge, the canal and the mill race
x0, y0, x1, y1 = FG
K.box('stone', x0, y0, x1, y1, -0.2, 8.1)
K.prism_x('stone', x0, x1, [(y0, 7.8), (y1, 7.8), ((y0 + y1) / 2, 15.9)])
chevron_x('tile', x0 - 0.6, x1 + 0.6, y0, y1, 7.8, 16.0)
for x in (-16.0, -10.0, -4.0, 2.0, 8.0, 14.0, 20.0):
    K.buttress(x, y0, 0.0, -1.0, 1.4, 1.8, 7.4, steps=2)
    K.buttress(x, y1, 0.0, 1.0, 1.4, 1.8, 7.4, steps=2)
for x in (-13.0, -7.0, -1.0, 11.0, 17.0):
    round_window(x, y0, 4.6, 0.9, 2.0, 0.0, -1.0)
for x in (-13.0, 11.0):
    K.portal(x, y0, 0.0, 2.2, 3.4, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='shade', door='door')
K.opening('trim', 5.0, y0, -0.6, 2.7, 2.4, 0.0, -1.0, 'round', 0.3)
K.opening('dark', 5.0, y0, -0.6, 2.2, 2.0, 0.0, -1.0, 'round', 0.38)
round_window(5.0, y0, 4.6, 0.9, 2.0, 0.0, -1.0)
for y in (y0 + 1.5, y1 - 1.5):
    K.buttress(x0, y, -1.0, 0.0, 1.4, 1.6, 7.4, steps=2)
K.portal(x0, (y0 + y1) / 2, 0.0, 2.6, 3.8, -1.0, 0.0, orders=1, shape='round', frame='trim', inner='shade', door='door')
for y in (y0 + 3.0, y1 - 3.0):
    round_window(x0, y, 4.4, 0.9, 2.0, -1.0, 0.0)
round_window(x0, (y0 + y1) / 2, 10.6, 0.9, 1.4, -1.0, 0.0)


def clipped_kerb(y, half=0.25, top=0.3):
    """A stone kerb along the canal's bank at y, cut where the base ends."""
    span = math.sqrt(max(0.0, (PL.reach - 1.2) ** 2 - (y - PL.oy) ** 2))
    K.box('trim', PL.ox - span, y - half, PL.ox + span, y + half, -0.7, top)


clipped_kerb(CANAL[0] - 0.25)
K.box('trim', PL.ox - math.sqrt((PL.reach - 1.2) ** 2 - (CANAL[1] + 0.25 - PL.oy) ** 2), CANAL[1], RACE[0] - 0.5, CANAL[1] + 0.5, -0.7, 0.3)
K.box('trim', RACE[1] + 0.5, CANAL[1], PL.ox + math.sqrt((PL.reach - 1.2) ** 2 - (CANAL[1] + 0.25 - PL.oy) ** 2), CANAL[1] + 0.5, -0.7, 0.3)
for x in (RACE[0] - 0.5, RACE[1]):
    K.box('trim', x, CANAL[1] + 0.5, x + 0.5, y0, -0.7, 0.3)

# clipped yews along the walk past the forge
for k, x in enumerate(range(-40, 24, 8)):
    c = PL.p(float(x), -38.0, 0.0)
    lathe(f'yew{k}', M['fnYew'], [(0.0, 0.0), (1.1 * S, 0.0), (1.2 * S, 0.6 * S), (0.75 * S, 2.4 * S), (0.0, 3.6 * S)], c, segs=14, smooth=True)


# ------------------------------------------------------------------ the woods of the valley
BUILDINGS = [(XW - 2.0, YA0 - 2.0, 21.0, 38.0), (CX0 - 1.0, CY0 - 1.0, 15.0, YA0), (ER[0], ER[1] - 2.0, ER[2] + 1.0, ER[3]), (FG[0] - 2.0, FG[1] - 3.0, FG[2] + 1.0, FG[3] + 2.0),
             (-60.0, 0.0, XW, 38.0)]


def clear(x, y, gap):
    return all(not (bx0 - gap < x < bx1 + gap and by0 - gap < y < by1 + gap) for bx0, by0, bx1, by1 in BUILDINGS) and not (CANAL[0] - gap < y < CANAL[1] + gap)


k = 0
for ring_r, step, start in ((PL.reach - 5.0, 7.0, 0.0), (PL.reach - 11.0, 8.5, 3.0), (PL.reach - 17.0, 10.0, 6.0)):
    n = int(2 * math.pi * ring_r / step)
    for i in range(n):
        a = 2 * math.pi * (i + start / 10.0) / n
        deg = math.degrees(a) % 360.0
        if (160.0 < deg < 280.0 and ring_r < PL.reach - 6.0) or 195.0 < deg < 245.0:
            continue
        x = PL.ox + ring_r * math.cos(a) + rng.uniform(-1.5, 1.5)
        y = PL.oy + ring_r * math.sin(a) + rng.uniform(-1.5, 1.5)
        if PL.r(x, y) > PL.reach - 4.2 or not clear(x, y, 4.0):
            continue
        c = PL.p(x, y, 0.0)
        if rng.random() < 0.3:
            fir(f'fir{k}', c.x, c.y, h=rng.uniform(11.0, 15.0) * S, r=rng.uniform(2.6, 3.2) * S, z=c.z)
        else:
            tree(f'tree{k}', c.x, c.y, h=rng.uniform(10.0, 14.0) * S, r=rng.uniform(3.2, 3.9) * S, mat=rng.choice(('fnLeaf', 'fnLeaf2')), z=c.z)
        k += 1

# ------------------------------------------------------------------ people
SPOTS = [(-44.0, 20.0), (-41.0, 23.5), (-46.0, 12.0), (-49.0, 28.0), (-44.5, -10.0), (-44.0, -30.0), (-30.0, -41.0), (-6.0, -41.5), (16.0, -41.0),
         (8.0, -43.5), (-57.0, 22.0), (-25.0, -57.5), (12.0, -57.5)]
K.people(SPOTS, PL.people_scale(), seed=1118)
K.build({'stone': M['fnStone'], 'shade': M['fnShade'], 'trim': M['fnTrim'], 'tile': M['fnTile'], 'dark': M['fnDark'], 'door': M['fnDoor'],
         'glass': M['fnGlass']})

# turned so the west front and the cloister face the camera
R = Matrix.Rotation(math.radians(20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('fontenay')

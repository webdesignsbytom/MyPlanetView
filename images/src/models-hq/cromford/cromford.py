# Cromford Mills, Derbyshire, England, in the high-quality look (hq.py, parts.py), laid out in metres:
# Sir Richard Arkwright's water-powered cotton mills of 1771 onwards, the birthplace of the factory
# system. The gritstone mill buildings round the cobbled mill yard: the tall five-storey mill across
# its north side with its rows of small-paned windows, stone lintels and quoins, its taking-in doors and
# timber lucam; the long four-storey mill on the east; the three-storey range on the west and the low
# range on Mill Road on the south, its yard wall and gate between, all under slate roofs with their
# chimneys. The mill pond up on its terrace behind its retaining walls, its water carried by the leat
# in the cast-iron aqueduct over the lane to the overshot water wheel on the west range, and the tail
# race running away beside the lane. The row of three-storey workers' cottages on North Street with
# their long top-floor workshop windows, coloured doors, chimneys and walled gardens; the end of the
# Cromford Canal in front with a narrowboat on it; a few trees on the slope behind, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P cromford.py -- cromford-1024.png 1024 cromford.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.031, origin=(-4.0, 0.0))
S = PL.S

M['cmGrit'] = banded(material('cmGrit', '#a59377', 0.85, vary='#968669', vary_scale=40, bump=0.3, bump_scale=300), 'Z', 1.0 / (0.32 * S), strength=0.1)
M['cmGrit2'] = banded(material('cmGrit2', '#9a8a70', 0.85, vary='#8c7d63', vary_scale=40, bump=0.35, bump_scale=300), 'Z', 1.0 / (0.3 * S), strength=0.12)
M['cmDress'] = material('cmDress', '#c6b99e', 0.75, vary='#b9ac91', vary_scale=40, bump=0.15, bump_scale=300)
M['cmSlate'] = material('cmSlate', '#4f565f', 0.7, vary='#474e57', vary_scale=18, bump=0.2, bump_scale=250)
M['cmStoneSlate'] = material('cmStoneSlate', '#6b6359', 0.8, vary='#615a51', vary_scale=18, bump=0.3, bump_scale=250)
M['cmFrame'] = material('cmFrame', '#ece8de', 0.6)
M['cmGlass'] = material('cmGlass', '#36434f', 0.3, vary='#404d5a', vary_scale=8)
M['cmDoor'] = material('cmDoor', '#2f4a3a', 0.6)
M['cmDoor2'] = material('cmDoor2', '#2d3a52', 0.6)
M['cmDoor3'] = material('cmDoor3', '#2f5d5f', 0.6)
M['cmTimber'] = material('cmTimber', '#5e4a38', 0.8, vary='#544232', vary_scale=30)
M['cmIron'] = material('cmIron', '#3e4a46', 0.5)
M['cmDark'] = material('cmDark', '#2b2a28', 0.8)
M['cmWater'] = material('cmWater', '#4b6b67', 0.05, vary='#56786f', vary_scale=3, coat=0.7, bump=0.1, bump_scale=40)
M['cmLawn'] = material('cmLawn', '#6f9c48', 0.95, vary='#7ea852', vary_scale=14, bump=0.3, bump_scale=200)
M['cmSetts'] = material('cmSetts', '#8b8579', 0.9, vary='#7e786d', vary_scale=90, bump=0.45, bump_scale=900)
M['cmRoad'] = material('cmRoad', '#6f6d69', 0.9, vary='#67655f', vary_scale=60, bump=0.2, bump_scale=400)
M['cmGravel'] = material('cmGravel', '#a69d88', 0.95, vary='#9a917c', vary_scale=60, bump=0.3, bump_scale=500)
M['cmSoil'] = material('cmSoil', '#6b5640', 0.95, vary='#5f4c38', vary_scale=40, bump=0.4, bump_scale=300)
M['cmBoat'] = material('cmBoat', '#2f4f3a', 0.5)
M['cmCream'] = material('cmCream', '#e6dcc0', 0.6)
M['cmLeaf'] = material('cmLeaf', '#4d7d38', 0.85, vary='#5d8c42', vary_scale=16, bump=0.45, bump_scale=120)
M['cmLeaf2'] = material('cmLeaf2', '#628d3e', 0.85, vary='#729a48', vary_scale=16, bump=0.45, bump_scale=120)

POND = (-40.0, 6.5, -23.5, 20.0)                  # the mill pond up on its terrace, its water at 4.6 m
WATER_Z = 4.6
CANAL = (-37.6, -30.4)                            # the canal's banks, its end at x 20
RACE = (-13.5, -11.0)                             # the tail race beside the lane, its wheel pit from x -13.5 to -10
PIT = (7.0, 12.5)
YARD = (-1.0, -6.0, 26.0, 14.0)
COURT = (-10.0, -20.0, 35.0, -6.0)                # the forecourt on Mill Road
ROADS = ((-25.0, -20.0),)                         # Mill Road
LANE = (-20.0, -14.5, -20.0, 21.0)                # the lane under the aqueduct
NORTH_ST = (-17.0, -12.0)                         # North Street, west of the lane
ROW = (-47.0, -23.0, -11.0)                       # the cottages: from x, to x, their fronts
BEDS = [(-47.0 + 4.8 * i + 0.8, 0.0, -47.0 + 4.8 * (i + 1) - 0.8, 3.5) for i in range(5)]


# ------------------------------------------------------------------ the ground
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def inside(X, Y, rect):
    x0, y0, x1, y1 = rect
    return x0 < X < x1 and y0 < Y < y1


def in_canal(X, Y):
    return X < 20.0 and CANAL[0] < Y < CANAL[1]


def in_race(X, Y):
    return (RACE[0] < X < RACE[1] and -18.0 < Y < PIT[0]) or (RACE[0] < X < -10.0 and PIT[0] <= Y < PIT[1])


def ground(X, Y):
    """The ground's height in metres: the pond's terrace and the slope behind the mills, eased down at the rim."""
    r = PL.r(X, Y)
    if inside(X, Y, POND):
        return WATER_Z
    if in_canal(X, Y):
        return -0.8 * smooth((PL.reach - 0.5 - r) / 4.0)
    if in_race(X, Y):
        return -0.6
    terrace = 5.0 * smooth((Y - 4.6) / 1.4) * smooth((-21.6 - X) / 1.8)
    back = 5.0 * smooth((Y - 21.0) / 7.0)
    return max(terrace, back) * smooth((PL.reach - 1.0 - r) / 6.0)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if inside(X, Y, POND) or in_canal(X, Y) or in_race(X, Y):
        return 3
    if inside(X, Y, YARD) or inside(X, Y, COURT):
        return 1
    if any(a < Y < b for a, b in ROADS) or inside(X, Y, LANE) or (X < -14.5 and NORTH_ST[0] < Y < NORTH_ST[1]):
        return 2
    if -30.0 < Y < -26.0:
        return 4
    if any(inside(X, Y, b) for b in BEDS):
        return 5
    return 0


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['cmLawn'], M['cmSetts'], M['cmRoad'], M['cmWater'], M['cmGravel'], M['cmSoil']],
                   pick, rings=360, segs=1000, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def roof_x(roof, wall, x0, x1, ya, yb, eave, rise, over=0.35):
    """A gabled roof with its ridge along x: a slab of slates over the eaves, the gables walled in stone."""
    mid, top = (ya + yb) / 2, eave + rise
    K.prism_x(roof, x0 - over, x1 + over, [(ya - 0.45, eave - 0.15), (mid, top), (yb + 0.45, eave - 0.15), (yb + 0.45, eave - 0.45), (mid, top - 0.35), (ya - 0.45, eave - 0.45)])
    K.prism_x(wall, x0, x1, [(ya, eave), (yb, eave), (mid, top - 0.4)])


def roof_y(roof, wall, y0, y1, xa, xb, eave, rise, over=0.35):
    """The same with its ridge along y."""
    mid, top = (xa + xb) / 2, eave + rise
    K.prism_y(roof, y0 - over, y1 + over, [(xa - 0.45, eave - 0.15), (mid, top), (xb + 0.45, eave - 0.15), (xb + 0.45, eave - 0.45), (mid, top - 0.35), (xa - 0.45, eave - 0.45)])
    K.prism_y(wall, y0, y1, [(xa, eave), (xb, eave), (mid, top - 0.4)])


def quoins(x, y, nx, ny, sgn, z0, z1, phase=0):
    """Dressed quoin stones up a corner at (x, y), long and short in turn, on the face with normal (nx, ny)."""
    for c in range(int((z1 - z0) / 0.5)):
        z, length = z0 + c * 0.5, (0.95, 0.5)[(c + phase) % 2]
        u0, u1 = sorted((0.0, sgn * length))
        K.relief('dress', x, y, nx, ny, -0.05, 0.07, [(u0, z), (u1, z), (u1, z + 0.45), (u0, z + 0.45)])


def mill_window(x, y, z, w, h, nx, ny):
    K.window(x, y, z, w, h, nx, ny, frame='frame', glass='glass', depth=0.25)
    K.relief('dress', x, y, nx, ny, -0.05, 0.08, [(-w / 2 - 0.2, z + h + 0.05), (w / 2 + 0.2, z + h + 0.05), (w / 2 + 0.2, z + h + 0.4), (-w / 2 - 0.2, z + h + 0.4)])


# ------------------------------------------------------------------ the mills round the yard
STOREY = 3.1


def mill(x0, y0, x1, y1, floors, ridge, faces, doors=None, lucam=False):
    """A gritstone mill: plinth, eaves band, quoins, rows of small-paned windows with stone lintels on the
    given faces (a column of taking-in doors where asked, a lucam at its top), a slate roof, gable chimneys."""
    eave = 0.6 + floors * STOREY + 0.5
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('grit', x0, y0, x1, y1, -0.5, eave)
    K.band('dress', outline, -0.5, 0.6, 0.1)
    K.band('dress', outline, eave - 0.45, eave, 0.22)
    if ridge == 'x':
        rise = (y1 - y0) * 0.3
        roof_x('slate', 'grit', x0, x1, y0, y1, eave, rise)
        for x in (x0 + 1.4, x1 - 1.4):
            K.chimney(x, (y0 + y1) / 2, eave + rise - 1.0, 2.4, 1.1, role='grit', cap='dress')
    else:
        rise = (x1 - x0) * 0.3
        roof_y('slate', 'grit', y0, y1, x0, x1, eave, rise)
        for y in (y0 + 1.4, y1 - 1.4):
            K.chimney((x0 + x1) / 2, y, eave + rise - 1.0, 2.4, 1.1, role='grit', cap='dress')
    sides = {'S': ((x0, y0), (x1, y0), (0.0, -1.0)), 'W': ((x0, y1), (x0, y0), (-1.0, 0.0)),
             'E': ((x1, y0), (x1, y1), (1.0, 0.0)), 'N': ((x1, y1), (x0, y1), (0.0, 1.0))}
    for face in faces:
        (ax, ay), (bx, by), (nx, ny) = sides[face]
        length = math.hypot(bx - ax, by - ay)
        m = max(1, int(length / 3.0))
        door = (doors or {}).get(face, -1)
        for k in range(m):
            t = (k + 0.5) / m
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            for f in range(floors):
                z = 0.6 + f * STOREY
                if k == door:
                    if f == 0:
                        K.opening('dress', px, py, 0.0, 3.0, 3.5, nx, ny, 'rect', 0.25)
                        K.opening('timber', px, py, 0.0, 2.5, 3.2, nx, ny, 'rect', 0.32)
                    elif not (lucam and f == floors - 1):
                        K.opening('dress', px, py, z + 0.1, 1.8, 2.6, nx, ny, 'rect', 0.25)
                        K.opening('timber', px, py, z + 0.2, 1.4, 2.35, nx, ny, 'rect', 0.32)
                    continue
                mill_window(px, py, z + 0.75, 1.3, 1.7, nx, ny)
            if k == door and lucam:                                            # the lucam, the hoist's timber housing
                ox, oy = px + nx * 1.4, py + ny * 1.4
                z0, z1 = eave - STOREY - 0.2, eave + 0.4
                K.box('timber', min(px, ox) - 1.3 * abs(ny), min(py, oy) - 1.3 * abs(nx), max(px, ox) + 1.3 * abs(ny), max(py, oy) + 1.3 * abs(nx), z0, z1)
                K.opening('dark', ox, oy, z0 + 0.6, 1.3, 2.2, nx, ny, 'rect', 0.3)
                K.prism_y('slate', oy - 0.3, py + 0.8, [(px - 1.6, z1 - 0.1), (px, z1 + 1.2), (px + 1.6, z1 - 0.1)])
        quoins(ax, ay, nx, ny, 1.0, 0.6, eave - 0.45)
        quoins(bx, by, nx, ny, -1.0, 0.6, eave - 0.45, phase=1)
    return eave


NORTH = (-10.0, 14.0, 25.8, 22.0)
mill(*NORTH, 5, 'x', ('S', 'W', 'E'), doors={'S': 6}, lucam=True)                  # the tall mill across the yard
mill(26.0, -10.0, 35.0, 22.0, 4, 'y', ('S', 'W'), doors={'W': 2})                  # the long mill on the east
WEST = (-10.0, -10.0, -1.0, 13.8)
mill(*WEST, 3, 'y', ('S', 'W', 'E'))                                                 # the west range with the wheel
mill(12.0, -14.0, 25.8, -6.0, 2, 'x', ('S',), doors={'S': 2})                       # the low range on Mill Road

# the yard wall and its gate
K.box('grit', -1.0, -7.0, 3.0, -6.0, -0.3, 3.0)
K.box('grit', 8.0, -7.0, 12.0, -6.0, -0.3, 3.0)
K.box('dress', -1.1, -7.1, 3.0, -5.9, 3.0, 3.25)
K.box('dress', 8.0, -7.1, 12.1, -5.9, 3.0, 3.25)
for x in (3.0, 8.0):
    K.box('dress', x - 0.55, -7.2, x + 0.55, -5.8, -0.3, 3.8)
    K.polygon_roof('dress', [(x - 0.65, -7.3), (x + 0.65, -7.3), (x + 0.65, -5.7), (x - 0.65, -5.7)], (x, -6.5, 4.5), 3.8)
for x0, x1 in ((3.55, 3.7), (7.3, 7.45)):                                           # the gates standing open
    K.box('timber', x0, -6.0, x1, -3.6, 0.1, 2.5)

# ------------------------------------------------------------------ the pond, the aqueduct, the wheel and the tail race
K.box('grit', -44.0, 4.5, -21.5, 6.5, -0.4, 5.2)                                     # the pond's retaining walls
K.box('dress', -44.0, 4.4, -21.4, 6.6, 5.2, 5.45)
K.box('grit', -23.5, 6.5, -21.5, 26.0, -0.4, 5.2)
K.box('dress', -23.6, 6.6, -21.4, 26.0, 5.2, 5.45)
px0, py0, px1, py1 = POND
K.box('dress', px0 - 0.4, py1 - 0.5, px1, py1 + 0.4, WATER_Z - 0.3, 5.15)               # the coping round its banks
K.box('dress', px0 - 0.4, py0, px0 + 0.5, py1 - 0.5, WATER_Z - 0.3, 5.15)
for x in (-38.0, -31.0):
    K.box('grit', x - 0.7, 3.6, x + 0.7, 4.5, -0.4, 4.6)                              # buttresses on the wall
    K.relief('dress', x, 3.6, 0.0, -1.0, -0.05, 0.05, [(-0.7, 4.6), (0.7, 4.6), (0.0, 5.2)])

AQ_Y0, AQ_Y1, AQ_Z = 12.9, 14.1, 4.2


def trough(x0, y0, x1, y1, along_x):
    """A cast-iron trough carrying the leat: bottom, flanged sides with ribs, its water."""
    K.box('iron', x0, y0, x1, y1, AQ_Z - 0.15, AQ_Z + 0.15)
    if along_x:
        K.box('iron', x0, y0 - 0.1, x1, y0 + 0.15, AQ_Z - 0.15, AQ_Z + 1.0)
        K.box('iron', x0, y1 - 0.15, x1, y1 + 0.1, AQ_Z - 0.15, AQ_Z + 1.0)
        K.box('water', x0, y0 + 0.15, x1, y1 - 0.15, AQ_Z + 0.15, AQ_Z + 0.8)
        for x in [x0 + 0.4 + 0.9 * j for j in range(int((x1 - x0 - 0.4) / 0.9) + 1)]:
            for y in (y0 - 0.2, y1 + 0.1):
                K.box('iron', x - 0.06, y, x + 0.06, y + 0.1, AQ_Z - 0.2, AQ_Z + 1.05)
    else:
        K.box('iron', x0 - 0.1, y0, x0 + 0.15, y1, AQ_Z - 0.15, AQ_Z + 1.0)
        K.box('iron', x1 - 0.15, y0, x1 + 0.1, y1, AQ_Z - 0.15, AQ_Z + 1.0)
        K.box('water', x0 + 0.15, y0, x1 - 0.15, y1, AQ_Z + 0.15, AQ_Z + 0.8)


trough(-23.5, AQ_Y0, -14.3, AQ_Y1, True)                                            # the aqueduct over the lane
K.box('grit', -14.3, PIT[1], -10.5, 14.6, -0.6, AQ_Z - 0.15)                        # the head pier
K.box('dress', -14.4, PIT[1] - 0.1, -10.4, 14.7, AQ_Z - 0.3, AQ_Z - 0.15)
trough(-11.65, 9.4, -10.15, PIT[1], False)                                          # the launder onto the wheel

WX0, WX1, WY, WZ, WR = -11.55, -10.25, 10.0, 1.75, 2.4                              # the overshot wheel
for j, x in enumerate((WX0, WX1)):
    ring = [PL.p(x, WY + WR * math.cos(2 * math.pi * k / 24), WZ + WR * math.sin(2 * math.pi * k / 24)) for k in range(24)]
    for k in range(24):
        bar(f'wheelRim{j}_{k}', M['cmIron'], ring[k], ring[(k + 1) % 24], 0.16 * S)
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        bar(f'wheelSpoke{j}_{k}', M['cmIron'], PL.p(x, WY, WZ), PL.p(x, WY + WR * math.cos(a), WZ + WR * math.sin(a)), 0.12 * S)
for k in range(24):
    a = 2 * math.pi * (k + 0.5) / 24
    c, s = WR * 0.93 * math.cos(a), WR * 0.93 * math.sin(a)
    bar(f'wheelBucket{k}', M['cmTimber'], PL.p(WX0, WY + c, WZ + s), PL.p(WX1, WY + c, WZ + s), 0.2 * S)
bar('wheelAxle', M['cmIron'], PL.p(WX0 - 0.3, WY, WZ), PL.p(-10.0, WY, WZ), 0.4 * S)
bar('wheelSpill', M['cmWater'], PL.p(-10.9, 9.5, AQ_Z + 0.3), PL.p(-10.9, 9.0, AQ_Z - 0.4), 0.5 * S)

K.box('dress', RACE[0] - 0.4, -18.4, RACE[0] + 0.4, PIT[1], -0.6, 0.25)             # the tail race's stone edges, over the banks' slopes
K.box('dress', RACE[1] - 0.4, -18.4, RACE[1] + 0.4, PIT[0] - 0.4, -0.6, 0.25)
K.box('dress', RACE[1], PIT[0] - 0.4, -10.0, PIT[0], -0.6, 0.25)
K.box('grit', RACE[0] - 0.6, -19.4, RACE[1] + 0.6, -18.4, -0.6, 1.6)               # the culvert under Mill Road
K.opening('dark', (RACE[0] + RACE[1]) / 2, -18.4, -0.6, 1.9, 1.5, 0.0, 1.0, 'round', 0.3)

# ------------------------------------------------------------------ the workers' cottages on North Street
cx0, cx1, yf = ROW
cw = (cx1 - cx0) / 5
y1 = yf + 7.0
CEAVE = 8.6
K.box('grit2', cx0, yf, cx1, y1, -0.4, CEAVE)
K.band('dress', [(cx0, yf), (cx1, yf), (cx1, y1), (cx0, y1)], -0.4, 0.3, 0.08)
K.band('dress', [(cx0, yf), (cx1, yf), (cx1, y1), (cx0, y1)], CEAVE - 0.3, CEAVE, 0.15)
roof_x('stoneslate', 'grit2', cx0, cx1, yf, y1, CEAVE, 2.4)
quoins(cx0, yf, 0.0, -1.0, 1.0, 0.3, CEAVE - 0.3)
quoins(cx1, yf, 0.0, -1.0, -1.0, 0.3, CEAVE - 0.3, phase=1)
quoins(cx1, yf, 1.0, 0.0, 1.0, 0.3, CEAVE - 0.3, phase=1)
for i, door in enumerate(('door', 'door2', 'door3', 'door', 'door2')):
    x0 = cx0 + i * cw
    K.opening('dress', x0 + 1.1, yf, 0.0, 1.35, 2.45, 0.0, -1.0, 'rect', 0.25)
    K.opening(door, x0 + 1.1, yf, 0.05, 0.95, 2.15, 0.0, -1.0, 'rect', 0.32)
    mill_window(x0 + 3.4, yf, 0.8, 1.1, 1.4, 0.0, -1.0)
    for x in (x0 + 1.2, x0 + 3.5):
        mill_window(x, yf, 3.5, 1.0, 1.4, 0.0, -1.0)
    mill_window(x0 + cw / 2, yf, 6.2, 3.2, 1.1, 0.0, -1.0)                          # the long workshop window
    for u in (-0.55, 0.55):
        K.relief('dress', x0 + cw / 2 + u, yf, 0.0, -1.0, -0.05, 0.1, [(-0.09, 6.2), (0.09, 6.2), (0.09, 7.3), (-0.09, 7.3)])
    K.chimney(max(x0, cx0 + 0.5), yf + 3.5, CEAVE + 2.4 - 1.0, 2.0, 0.9, role='grit2', cap='dress')
    K.box('grit2', x0 - 0.2, y1, x0 + 0.2, 4.5, -0.2, 1.1)                         # the garden walls
K.chimney(cx1 - 0.5, yf + 3.5, CEAVE + 2.4 - 1.0, 2.0, 0.9, role='grit2', cap='dress')
K.box('grit2', cx1 - 0.2, y1, cx1 + 0.2, 4.5, -0.2, 1.1)
for y in (yf + 1.9, yf + 5.1):                                                     # windows in the east gable
    mill_window(cx1, y, 3.5, 1.0, 1.4, 1.0, 0.0)

# ------------------------------------------------------------------ the canal and its narrowboat
K.clipped('dress', [(-60.0, CANAL[1] - 0.5), (20.8, CANAL[1] - 0.5), (20.8, CANAL[1] + 0.8), (-60.0, CANAL[1] + 0.8)], -0.8, 0.25)
K.clipped('dress', [(-60.0, CANAL[0] - 0.8), (20.8, CANAL[0] - 0.8), (20.8, CANAL[0] + 0.5), (-60.0, CANAL[0] + 0.5)], -0.8, 0.25)
K.box('dress', 19.5, CANAL[0] + 0.5, 20.8, CANAL[1] - 0.5, -0.8, 0.25)
BY = (CANAL[0] + CANAL[1]) / 2
K.box('boat', -26.0, BY - 1.05, -6.0, BY + 1.05, -1.0, 0.1)
K.box('cream', -26.05, BY - 1.1, -5.95, BY + 1.1, -0.05, 0.12)
K.box('boat', -23.5, BY - 0.95, -9.0, BY + 0.95, 0.1, 1.45)
K.box('cream', -23.55, BY - 1.0, -8.95, BY + 1.0, 1.0, 1.15)
K.box('dark', -23.6, BY - 1.0, -8.9, BY + 1.0, 1.45, 1.55)
for x in range(-22, -9, 2):
    K.window(x + 0.5, BY - 0.95, 0.45, 0.6, 0.45, 0.0, -1.0, frame='cream', glass='glass', sill=False, bars=False, depth=0.2)
K.box('dark', -11.0, BY - 0.12, -10.75, BY + 0.12, 1.55, 2.3)
bar('tiller', M['cmTimber'], PL.p(-5.8, BY, 0.4), PL.p(-4.6, BY, 1.4), 0.1 * S)

# ------------------------------------------------------------------ a few trees on the slope behind, and people
for j, (x, y, h, rr) in enumerate(((-12.0, 30.0, 10.0, 3.0), (2.0, 32.0, 11.0, 3.2), (16.0, 30.0, 10.0, 3.0), (30.0, 29.0, 9.5, 2.8),
                                   (-31.0, 27.0, 9.0, 2.8), (40.0, 8.0, 9.0, 2.8), (39.0, -6.0, 8.5, 2.6))):
    if PL.r(x, y) + rr < PL.reach - 0.6:
        c = PL.p(x, y, ground(x, y))
        tree(f'tree{j}', c.x, c.y, h=h * S, r=rr * S, mat=('cmLeaf', 'cmLeaf2')[j % 2], z=c.z)

SPOTS = [(5.0, 2.0), (14.0, 6.0), (19.0, 0.0), (9.0, 10.0), (5.5, -9.0), (-17.0, -2.0), (-16.0, 8.0), (-30.0, -14.5), (-38.0, -14.0),
         (-6.0, -22.5), (18.0, -23.0), (-20.0, -28.0), (2.0, -27.5)]
K.people([(x, y, ground(x, y)) for x, y in SPOTS], PL.people_scale(), seed=1771)
K.build({'grit': M['cmGrit'], 'grit2': M['cmGrit2'], 'dress': M['cmDress'], 'slate': M['cmSlate'], 'stoneslate': M['cmStoneSlate'],
         'frame': M['cmFrame'], 'glass': M['cmGlass'], 'door': M['cmDoor'], 'door2': M['cmDoor2'], 'door3': M['cmDoor3'],
         'timber': M['cmTimber'], 'iron': M['cmIron'], 'dark': M['cmDark'], 'water': M['cmWater'], 'boat': M['cmBoat'], 'cream': M['cmCream']})

# turned a little so the yard, the wheel and the cottages' fronts face the camera
R = Matrix.Rotation(math.radians(-5.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('cromford')

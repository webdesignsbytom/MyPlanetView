# The Olivetti ICO Workshops on Via Jervis, standing for Ivrea, Industrial City of the 20th Century, in the
# high-quality look (hq.py, parts.py), laid out in metres and seen from across the street: Camillo
# Olivetti's Red Brick building of 1898, two storeys of brick between brick piers over a stone plinth, its
# windows with stone sills and lintels, its string course, cornice and parapet and the glazed lantern on
# its roof; Figini and Pollini's first extension (1934-36), its long ribbon windows and the glazed strip at
# its foot; their second (1936-39), three storeys behind the glass wall hung in front of the pillars,
# iron frames dividing it into squares, following the curve of the street, its floor bands of pale grès
# tiles and its entrance; and behind them New ICO (1955-58), four storeys with its stair tower in yellow
# and white grès. In front Via Jervis, its pavements and street lamps, the trees across it and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P ivrea.py -- ivrea-1024.png 1024 ivrea.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1908)
PL = Plan(0.05, origin=(0.0, 6.0))
S = PL.S

M['ivBrick'] = cavity(banded(material('ivBrick', '#a8523b', 0.82, vary='#93452f', vary_scale=1.0 / (1.5 * S), bump=0.25, bump_scale=1.0 / (0.1 * S)),
                             'Z', 0.314 / (0.16 * S), strength=0.3), 0.02, 0.5)
M['ivStone'] = cavity(material('ivStone', '#ddd5c4', 0.6, vary='#d0c7b5', vary_scale=14, bump=0.12, bump_scale=200), 0.02, 0.5)
M['ivConcrete'] = cavity(material('ivConcrete', '#d9d5cc', 0.85, vary='#ccc7bd', vary_scale=4, bump=0.2, bump_scale=1.0 / (0.1 * S)), 0.02, 0.5)
M['ivTile'] = cavity(masonry('ivTile', '#e6dfcf', '#cbc1ad', scale=1.0 / (0.3 * S), rough=0.55, vary='#ddd5c3'), 0.02, 0.5)
M['ivYellow'] = cavity(masonry('ivYellow', '#e2b03c', '#c39633', scale=1.0 / (0.3 * S), rough=0.55, vary='#d8a637'), 0.02, 0.5)
M['ivWhite'] = cavity(material('ivWhite', '#f0ede5', 0.5, vary='#e6e2d8', vary_scale=14), 0.02, 0.5)
M['ivFrame'] = material('ivFrame', '#3c4045', 0.45, metallic=0.4)
M['ivRoof'] = material('ivRoof', '#8f8a82', 0.9, vary='#827d76', vary_scale=10, bump=0.3, bump_scale=300)
M['ivAsphalt'] = material('ivAsphalt', '#5e5d5b', 0.9, vary='#565553', vary_scale=20, bump=0.15, bump_scale=300)
M['ivPave'] = masonry('ivPave', '#c3bcb0', '#a39c90', scale=1.0 / (0.8 * S), rough=0.8, vary='#b9b2a5')
M['ivLawn'] = material('ivLawn', '#6c9443', 0.92, vary='#62893c', vary_scale=6, bump=0.15, bump_scale=320)
M['ivKerb'] = material('ivKerb', '#a9a49b', 0.8)
M['ivMark'] = material('ivMark', '#ecebe6', 0.6)
M['ivLeaf'] = material('ivLeaf', '#466b36', 0.85, vary='#3d6030', vary_scale=60, bump=0.6, bump_scale=200)
M['ivLeaf2'] = material('ivLeaf2', '#56803d', 0.85, vary='#4c7436', vary_scale=60, bump=0.6, bump_scale=200)
M['ivBark'] = material('ivBark', '#6b5a4a', 0.9, vary='#5c4c3e', vary_scale=40, bump=0.6, bump_scale=200)

# ------------------------------------------------------------------ the plan, in metres (x along Via Jervis, y from the street back)
RB0, RB1, RBH, RBD = -25.0, -11.0, 9.6, 14.0      # the Red Brick building
E10, E11, E1H, E1D = -11.0, -3.0, 13.4, 15.0      # the first extension
E20, E21, E2H, E2D = -3.0, 25.0, 13.6, 14.0       # the second, behind its glass wall
FLOORS = (0.0, 4.5, 9.0)                          # its floors' levels
NX0, NX1, NY0, NY1, NH = 4.0, 17.0, 18.0, 27.0, 17.6   # New ICO, behind
ROAD0, ROAD1 = -9.0, -2.2                         # Via Jervis between its kerbs


def fy(x):
    """The street front's line: straight, then bending back with the curve of Via Jervis."""
    return 0.0 if x <= 6.0 else (x - 6.0) ** 2 / 160.0


def holes_wall(role, a0, a1, b0, b1, z0, z1, holes, axis='x'):
    """A wall from a0 to a1 along `axis`, b0 to b1 across it, z0 to z1, less its holes (u0, u1, h0, h1)."""
    us = sorted({a0, a1, *[h[0] for h in holes], *[h[1] for h in holes]})
    zs = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
    for i in range(len(us) - 1):
        for j in range(len(zs) - 1):
            uc, zc = (us[i] + us[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(h[0] < uc < h[1] and h[2] < zc < h[3] for h in holes):
                continue
            if axis == 'x':
                K.box(role, us[i], b0, us[i + 1], b1, zs[j], zs[j + 1])
            else:
                K.box(role, b0, us[i], b1, us[i + 1], zs[j], zs[j + 1])


def parapet_ring(role, x0, y0, x1, y1, z0, z1, t=0.3, over=0.12):
    K.box(role, x0 - over, y0 - over, x1 + over, y0 + t, z0, z1)
    K.box(role, x0 - over, y1 - t, x1 + over, y1 + over, z0, z1)
    K.box(role, x0 - over, y0 + t, x0 + t, y1 - t, z0, z1)
    K.box(role, x1 - t, y0 + t, x1 + over, y1 - t, z0, z1)


def to_plan(x, y):
    return x / S + PL.ox, y / S + PL.oy


ASPHALT, PAVE, LAWN = range(3)


def pick(z, nzv, x, y):
    X, Y = to_plan(x, y)
    road = fy(X)
    if ROAD0 + road < Y < ROAD1 + road:
        return ASPHALT
    if ROAD0 + road - 2.4 < Y < ROAD0 + road or ROAD1 + road < Y < road + 0.5 or (-25.6 < X < 25.6 + 0.5 * road and road < Y < 28.0):
        return PAVE
    return LAWN


land = Land(base=lambda x, y: 0.0)
land.mats = [M['ivAsphalt'], M['ivPave'], M['ivLawn']]
land.pick = pick
land.build(rings=300, segs=1000)

K = Kit(PL)

# ------------------------------------------------------------------ the Red Brick building
RBF = [(RB0, 0.0), (RB1, 0.0), (RB1, RBD), (RB0, RBD)]
K.box('brick', RB0, 0.0, RB1, RBD, -0.2, RBH)
K.plinth('stone', RBF, h=0.9, out=0.25)
K.string_course('stone', RBF, 4.6, out=0.2, h=0.3)
K.cornice('stone', RBF, RBH, out=0.55, h=0.7)
parapet_ring('brick', RB0, 0.0, RB1, RBD, RBH, RBH + 0.9, t=0.35, over=0.0)
K.box('stone', RB0 - 0.05, -0.05, RB1 + 0.05, RBD + 0.05, RBH + 0.9, RBH + 1.05)
K.pilasters(RB0, 0.0, RB1, 0.0, 5, 0.9, RBH - 0.7, w=0.8, out=0.3, role='brick', capitals=False)       # the piers between its bays
K.pilasters(RB0, RBD, RB0, 0.0, 5, 0.9, RBH - 0.7, w=0.8, out=0.3, role='brick', capitals=False)
for k in range(4):
    X = RB0 + 1.75 + 3.5 * k
    for z0 in (1.4, 5.4):
        K.window(X, 0.0, z0, 2.0, 2.8, 0.0, -1.0, frame='stone', glass='glass', hood='cornice', depth=0.3)
for k in range(4):
    Y = 1.75 + 3.5 * k
    for z0 in (1.4, 5.4):
        K.window(RB0, Y, z0, 2.0, 2.8, -1.0, 0.0, frame='stone', glass='glass', hood='cornice', depth=0.3)
K.prism_x('roofGlass', RB0 + 2.0, RB1 - 2.0, [(4.6, RBH), (9.4, RBH), (7.0, RBH + 2.0)])              # the glazed lantern on the roof
K.prism_x('frame', RB0 + 1.8, RB0 + 2.0, [(4.4, RBH), (9.6, RBH), (7.0, RBH + 2.2)])
K.prism_x('frame', RB1 - 2.0, RB1 - 1.8, [(4.4, RBH), (9.6, RBH), (7.0, RBH + 2.2)])
for k in range(1, 8):
    X = RB0 + 2.0 + (RB1 - RB0 - 4.0) * k / 8
    K.prism_x('frame', X - 0.06, X + 0.06, [(4.55, RBH), (9.45, RBH), (7.0, RBH + 2.06)])
K.box('roof', RB0 + 0.35, 0.35, RB1 - 0.35, RBD - 0.35, RBH - 0.1, RBH + 0.02)

# ------------------------------------------------------------------ the first extension: ribbon windows over a glazed strip at its foot
D = 0.45
RIB = [(E10 + 0.6, E11 - 0.4, 0.2, 0.9)] + [(E10 + 0.6, E11 - 0.4, z + 1.6, z + 3.8) for z in (0.0, 4.4, 8.8)]
holes_wall('concrete', E10, E11, 0.0, D, -0.2, E1H, RIB)
K.box('concrete', E10, D, E11, E1D, -0.2, E1H)
for x0, x1, z0, z1 in RIB:
    K.box('glass', x0, D - 0.05, x1, D + 0.01, z0, z1)
    n = max(2, int((x1 - x0) / 1.2))
    for k in range(1, n):
        u = x0 + (x1 - x0) * k / n
        K.box('frame', u - 0.04, D - 0.14, u + 0.04, D - 0.04, z0, z1)
    if z1 - z0 > 1.5:
        K.box('frame', x0, D - 0.14, x1, D - 0.04, z0 + 1.35, z0 + 1.42)
        K.box('concrete', x0 - 0.05, -0.12, x1 + 0.05, 0.02, z0 - 0.12, z0)      # the sill
parapet_ring('concrete', E10, 0.0, E11, E1D, E1H, E1H + 0.8, t=0.3, over=0.0)
K.box('roof', E10 + 0.3, 0.3, E11 - 0.3, E1D - 0.3, E1H - 0.1, E1H + 0.02)

# ------------------------------------------------------------------ the second extension: the glass wall following the street's curve
N2 = 9                                       # its bays, each of three squares
XS = [E20 + (E21 - E20) * k / N2 for k in range(N2 + 1)]
FRONT = [(x, fy(x)) for x in XS]
BACK = [(x, fy(x) + E2D) for x in XS]
K.solid('concrete', [(x, y + 0.25) for x, y in FRONT] + list(reversed(BACK)), -0.2, E2H)
SQ = []                                       # every square's corner heights on a floor
for z in FLOORS:
    SQ.append([z + 0.45 + (4.5 - 0.6) * j / 4 for j in range(5)])
for k in range(N2):
    (ax, ay), (bx, by) = FRONT[k], FRONT[k + 1]
    a = math.atan2(by - ay, bx - ax)
    ln = math.hypot(bx - ax, by - ay)
    nx, ny = math.sin(a), -math.cos(a)                                  # out to the street
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    K.turned_box('glass', cx - nx * 0.05, cy - ny * 0.05, ln + 0.02, 0.1, 0.2, E2H - 0.5, a)
    for j in range(4):                                                  # the iron frames' uprights, every third one heavier
        t = j / 3
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        heavy = j in (0, 3)
        K.turned_box('frame', px + nx * 0.06, py + ny * 0.06, 0.14 if heavy else 0.07, 0.22 if heavy else 0.14, 0.2, E2H - 0.5, a)
    for f, zs in enumerate(SQ):
        for j, z in enumerate(zs):                                      # the frames' rails
            heavy = j in (0, 4)
            K.turned_box('frame', cx + nx * 0.05, cy + ny * 0.05, ln, 0.14 if heavy else 0.1, z - (0.06 if heavy else 0.035), z + (0.06 if heavy else 0.035), a)
        z = FLOORS[f]
        K.turned_box('tile', cx + nx * 0.12, cy + ny * 0.12, ln + 0.04, 0.3, z + 0.1, z + 0.42, a)     # the floor band of grès tiles
    K.turned_box('tile', cx + nx * 0.12, cy + ny * 0.12, ln + 0.04, 0.3, E2H - 0.5, E2H + 0.8, a)        # the band along its top
    K.turned_box('tile', cx + nx * 0.02, cy + ny * 0.02, ln + 0.04, 0.12, -0.2, 0.2, a)
# its ends in grès tiles, its roof and parapet, the entrance with its canopy
K.box('tile', E21 - 0.1, fy(E21) - 0.3, E21 + 0.5, fy(E21) + E2D, -0.2, E2H + 0.8)
K.solid('tile', [(x, y + E2D - 0.3) for x, y in FRONT] + list(reversed([(x, y + E2D) for x, y in FRONT])), E2H, E2H + 0.8)
K.solid('roof', [(x, y + 0.3) for x, y in FRONT] + list(reversed([(x, y + E2D - 0.3) for x, y in FRONT])), E2H - 0.1, E2H + 0.02)
EX = 7.5
K.box('frame', EX - 2.2, fy(EX) - 2.6, EX + 2.2, fy(EX) + 0.1, 3.4, 3.62)            # the entrance canopy
K.box('frame', EX - 2.05, fy(EX) - 2.5, EX - 1.95, fy(EX) - 2.4, -0.1, 3.4)
K.box('frame', EX + 1.95, fy(EX) - 2.5, EX + 2.05, fy(EX) - 2.4, -0.1, 3.4)
K.box('door', EX - 1.4, fy(EX) - 0.22, EX + 1.4, fy(EX) - 0.1, 0.0, 2.8)
K.prism_x('roofGlass', 1.0, 18.0, [(4.0, E2H), (7.0, E2H), (5.5, E2H + 1.4)])        # the glazed rooflight, its ribs
for k in range(10):
    X = 1.0 + 17.0 * k / 9
    K.prism_x('frame', X - 0.07, X + 0.07, [(3.9, E2H), (7.1, E2H), (5.5, E2H + 1.5)])
K.box('concrete', 14.0, 8.0, 18.0, 11.0, E2H, E2H + 2.4)                              # the lift's motor room, its coping and door
K.box('concrete', 13.85, 7.85, 18.15, 11.15, E2H + 2.4, E2H + 2.6)
K.box('frame', 15.4, 7.92, 16.5, 8.0, E2H, E2H + 2.0)
# New ICO behind: four storeys of glass, its stair tower in yellow and white grès
K.box('concrete', NX0, NY0 + 0.3, NX1, NY1, -0.2, NH)
for k in range(13):
    X = NX0 + 0.5 + (NX1 - NX0 - 1.0) * k / 12
    K.box('frame', X - 0.06, NY0 - 0.08, X + 0.06, NY0 + 0.3, 0.5, NH - 0.6)
for z in (0.0, 4.4, 8.8, 13.2):
    K.box('glass', NX0 + 0.4, NY0 + 0.05, NX1 - 0.4, NY0 + 0.32, z + 0.9, z + 3.9)
    K.box('concrete', NX0, NY0 - 0.25, NX1, NY0 + 0.3, z + 3.9, z + 4.4)
    K.box('concrete', NX0, NY0 - 0.7, NX1, NY0 - 0.25, z + 3.9, z + 4.6)
K.box('concrete', NX0, NY0 - 0.1, NX1, NY1, NH - 0.6, NH + 0.6)
TW0, TW1, TY0, TY1, TH = NX0 - 3.2, NX0 + 0.2, NY0 + 0.8, NY0 + 6.0, NH + 3.0
K.box('yellow', TW0, TY0, TW1, TY1, -0.2, TH)
for k in range(5):
    Y = TY0 + 0.5 + (TY1 - TY0 - 1.0) * k / 4
    K.box('white', TW0 - 0.12, Y - 0.22, TW0 + 0.05, Y + 0.22, 0.6, TH - 0.6)
for k in range(3):
    X = TW0 + 0.6 + (TW1 - TW0 - 1.2) * k / 2
    K.box('white', X - 0.22, TY0 - 0.12, X + 0.22, TY0 + 0.05, 0.6, TH - 0.6)
K.box('white', TW0 - 0.15, TY0 - 0.15, TW1 + 0.05, TY1 + 0.05, TH - 0.6, TH + 0.3)
K.box('roof', TW0 + 0.15, TY0 + 0.15, TW1 - 0.25, TY1 - 0.25, TH + 0.3, TH + 0.4)
for z in (2.4, 6.8, 11.2, 15.6):
    K.box('glass', TW0 - 0.06, TY0 + 1.6, TW0 + 0.02, TY1 - 1.6, z, z + 1.6)
# ------------------------------------------------------------------ Via Jervis: kerbs, the centre line, lamps
def along(y_off, x0, x1, step):
    out, x = [], x0
    while x <= x1:
        out.append((x, fy(x) + y_off))
        x += step
    return out


for y_off, (w0, w1) in ((ROAD1, (0.0, 0.18)), (ROAD0, (-0.18, 0.0))):
    pts = along(y_off, -32.0, 32.0, 1.5)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        K.clipped('kerb', [(ax, ay + w0), (bx, by + w0), (bx, by + w1), (ax, ay + w1)], -0.1, 0.14)
pts = along((ROAD0 + ROAD1) / 2, -32.0, 32.0, 1.0)
for k, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
    if k % 4 < 2:
        K.clipped('mark', [(ax, ay - 0.07), (bx, by - 0.07), (bx, by + 0.07), (ax, ay + 0.07)], -0.1, 0.012)
for X in (-20.0, -10.0, 0.0, 10.0, 20.0):
    K.lamp(X, fy(X) + ROAD1 + 0.6, h=6.0, role='frame')

K.build({'brick': M['ivBrick'], 'stone': M['ivStone'], 'concrete': M['ivConcrete'], 'tile': M['ivTile'], 'yellow': M['ivYellow'],
         'white': M['ivWhite'], 'frame': M['ivFrame'], 'glass': M['window'], 'roofGlass': M['window'], 'roof': M['ivRoof'],
         'door': M['door'], 'kerb': M['ivKerb'], 'mark': M['ivMark'], 'lampGlass': M['whiteStone']}, name='iv')

# ------------------------------------------------------------------ the trees across the street, people on the pavements
crowns = {'ivLeaf': [], 'ivLeaf2': []}


def street_tree(name, X, Y, h, r, seed, mat):
    pr = random.Random(seed)
    x, y = PL.xy(X, Y)
    top = Vector((x, y, G + 0.45 * h * S))
    tube(name + 'Trunk', M['ivBark'], [(x, y, G - 0.004), tuple(top)], 0.025 * h * S)
    lobes = []
    for k in range(4):
        b = 1.57 * k + pr.uniform(-0.5, 0.5)
        end = top + Vector((0.5 * r * math.cos(b) * S, 0.5 * r * math.sin(b) * S, pr.uniform(0.15, 0.25) * h * S))
        tube(name + f'Branch{k}', M['ivBark'], [tuple(top), tuple(end)], 0.012 * h * S)
        lobes.append(end)
    lobes.append(top + Vector((0, 0, 0.35 * h * S)))
    for k in range(26):
        c = lobes[k % len(lobes)]
        u = pr.uniform(0, 2 * math.pi)
        d = pr.uniform(0.0, 0.5) * r
        crowns[mat].append((c + Vector((d * math.cos(u) * S, d * math.sin(u) * S, pr.uniform(-0.05, 0.1) * h * S)), pr.uniform(0.26, 0.4) * r * S, pr.uniform(0.6, 0.8)))
    land.occupy(x, y, r * S)


for k, X in enumerate((-16.0, -8.0, 0.0, 8.0, 16.0)):
    street_tree(f'ivTree{k}', X + rng.uniform(-0.8, 0.8), fy(X) + ROAD0 - 4.5, 6.5, 2.4, 40 + k, ('ivLeaf', 'ivLeaf2')[k % 2])
for mat, blobs in crowns.items():
    blob_cloud(f'{mat}Crowns', M[mat], blobs)


def lawn(x, y):
    X, Y = to_plan(x, y)
    return 0.5 if pick(0, 1, x, y) == LAWN else -1.0


grass_drifts(land, lawn, size=0.018, cap=360, seed=61, colours=('#6f8f3e', '#809a48', '#5e8237'))

SHIRTS = ('red', 'blue', 'yellow', 'green', 'white')
SPOTS = [(X, fy(X) + rng.uniform(-1.6, -0.6)) for X in (-22.0, -17.5, -6.0, 3.0, 4.2, 12.0, 19.0)]
SPOTS += [(X, fy(X) + ROAD0 - rng.uniform(0.6, 1.8)) for X in (-12.0, 4.0, 13.0)]
for k, (X, Y) in enumerate(SPOTS):
    x, y = PL.xy(X, Y)
    person(f'ivPerson{k}', x, y, rng.uniform(0, 6), SHIRTS[k % 5], z=G, scale=PL.people_scale())

TURN = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in bpy.data.objects:
    if ob not in BEFORE:
        ob.matrix_world = TURN @ ob.matrix_world
render('ivrea')

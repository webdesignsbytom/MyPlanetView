# New Lanark, in the high-quality look (hq.py, parts.py), laid out in metres (the mills drawn shorter than
# they are, the rows set on an arc round the front): the three mill blocks by the River Clyde, Mill 3 and
# Mill 2 of coursed sandstone rubble, Mill 1 harled, five storeys of small-paned windows in pale stone
# margins, their slate roofs in courses between gables with stone skews and Venetian attic windows, and
# Mill 2's flat roof with its garden; the mill lade in its stone channel along their fronts, footbridges
# over it to their doors, falling into the river at the bend; the street and the square; the workers'
# tenement rows, harled, with their doors, chimney stacks and slate roofs: Long Row, and New Buildings
# with its pediment and bellcote; the New Institute with its tall arched hall windows, quoins and hipped
# roof; the river in its gorge with the rocky far bank, lawns, paths, trees, lamps and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P new-lanark.py -- new-lanark-1024.png 1024 new-lanark.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1786)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S

M['nlMill3'] = cavity(rubble('nlMill3', '#b5a48a', '#8e8170', 1.2, 0.5, S, vary='#c2b196', joint=0.05), 0.03, 0.5)
M['nlMill2'] = cavity(rubble('nlMill2', '#c6b08e', '#9a8872', 1.1, 0.5, S, vary='#d1bc9a', joint=0.05), 0.03, 0.5)
M['nlMill1'] = cavity(material('nlMill1', '#e4d6b6', 0.9, vary='#dbcaa6', vary_scale=10, bump=0.12, bump_scale=260), 0.03, 0.5)
M['nlRow'] = cavity(material('nlRow', '#ece5d3', 0.9, vary='#e2d8c0', vary_scale=10, bump=0.12, bump_scale=260), 0.03, 0.5)
M['nlNew'] = cavity(material('nlNew', '#e9dbbb', 0.9, vary='#e0d0ab', vary_scale=10, bump=0.12, bump_scale=260), 0.03, 0.5)
M['nlInst'] = cavity(material('nlInst', '#e3c994', 0.9, vary='#dbbf86', vary_scale=10, bump=0.12, bump_scale=260), 0.03, 0.5)
M['nlDress'] = cavity(material('nlDress', '#dccfb5', 0.75, vary='#d2c4a8', vary_scale=14, bump=0.06, bump_scale=220), 0.02, 0.55)
M['nlSlate'] = cavity(banded(material('nlSlate', '#4d5560', 0.6, vary='#444b55', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.35 * S), strength=0.3),
                      0.02, 0.55)
M['nlGlass'] = material('nlGlass', '#3f4b55', 0.3, vary='#4a5763', vary_scale=4)
M['nlDark'] = material('nlDark', '#2c2a28', 0.9)
M['nlDoor'] = material('nlDoor', '#2f4b40', 0.6, vary='#28423a', vary_scale=20)
M['nlIron'] = material('nlIron', '#2b2e31', 0.5, metallic=0.6)
M['nlWood'] = material('nlWood', '#6b4a2e', 0.75)
M['nlPot'] = material('nlPot', '#a99079', 0.8)
M['nlBed'] = material('nlBed', '#5d8f3a', 0.9, vary='#4f7d31', vary_scale=30, bump=0.4, bump_scale=200)
M['nlShrub'] = material('nlShrub', '#4f7f35', 0.85, vary='#5d8d3c', vary_scale=20)
M['nlLampGlass'] = material('nlLampGlass', '#f4e7c4', 0.3)
M['nlGrass'] = material('nlGrass', '#6c9d45', 0.9, vary='#5f8f3c', vary_scale=12, bump=0.3, bump_scale=200)
M['nlBank'] = material('nlBank', '#5c8c3b', 0.9, vary='#517f33', vary_scale=10, bump=0.4, bump_scale=160)
M['nlSetts'] = ashlar('nlSetts', '#a39d92', '#857f75', '#9a948a', 0.55, 0.35, S)
M['nlPave'] = ashlar('nlPave', '#c6beb0', '#a79f92', '#bdb5a7', 1.0, 0.8, S)
M['nlPath'] = material('nlPath', '#d3c6ac', 0.9, vary='#c8baa0', vary_scale=40, bump=0.2, bump_scale=300)
M['nlWater'] = material('nlWater', '#5b8b9a', 0.12, vary='#6697a6', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['nlLade'] = material('nlLade', '#4f7782', 0.12, vary='#5a838e', vary_scale=4, coat=0.8, bump=0.04, bump_scale=40)
M['nlRock'] = rubble('nlRock', '#8d8274', '#6b6258', 1.4, 0.8, S, vary='#9a8f80', joint=0.06)
M['nlCliff'] = material('nlCliff', '#877b6c', 0.95, vary='#796e60', vary_scale=8, bump=0.6, bump_scale=60)
M['nlSoil'] = material('nlSoil', '#6e5640', 0.95, vary='#7a6249', vary_scale=12, bump=0.4, bump_scale=120)
M['nlSideSand'] = cavity(banded(material('nlSideSand', '#c2a67a', 0.9, vary='#b5996c', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['nlClay'] = banded(material('nlClay', '#a07c5a', 0.92, vary='#926f4f', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

EAVE = 17.6                                      # the mills' eaves over five storeys
FLOORS = (0.0, 3.8, 7.25, 10.7, 14.15)
MY0 = 5.6                                        # the mills' fronts
MILLS = [('mill3', -44.0, -21.0, 18.0, 'gable', 11, 5),     # role, x0, x1, back, roof, bays, the door's bay
         ('mill2', -17.0, 5.0, 18.0, 'flat', 10, 4),
         ('mill1', 9.0, 25.0, 16.0, 'gable', 7, 3)]
LY0, LY1, LZ = 0.3, 4.0, -0.4                    # the lade's water between its walls, and its level
LX1 = 30.4                                       # where its channel ends and it falls into the river
WZ, RHW = -1.5, 6.0                              # the river's level and half its width
SQUARE = (-16.0, -16.0, 4.0, -6.0)
LANE = ((-3.0, -16.0), (-6.5, -50.0))
PATHS = [((-16.0, -11.0), (-31.0, -15.5)), ((4.0, -11.0), (11.0, -27.0)), ((-30.0, -6.0), (-44.0, -9.0))]
ROW_R = 44.0                                     # the rows' fronts on their arc round the front


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def river(X, Y):
    """The distance from the river's middle line (along the back, round the bend, down the right side)
    and whether (X, Y) lies on its far side."""
    cands = [((abs(Y - 30.0) if X <= 12.0 else math.hypot(X - 12.0, Y - 30.0)), Y > 30.0),
             ((abs(X - 38.0) if Y <= 4.0 else math.hypot(X - 38.0, Y - 4.0)), X > 38.0)]
    if X >= 12.0 and Y >= 4.0:
        r = math.hypot(X - 12.0, Y - 4.0)
        cands.append((abs(r - 26.0), r > 26.0))
    return min(cands)


def near_seg(X, Y, a, b, w):
    (x0, y0), (x1, y1) = a, b
    dx, dy = x1 - x0, y1 - y0
    t = min(1.0, max(0.0, ((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy)))
    return math.hypot(X - x0 - t * dx, Y - y0 - t * dy) < w / 2


# ------------------------------------------------------------------ the ground: the village, the lade's channel, the river, the far bank
def gh(X, Y):
    d, far = river(X, Y)
    if far:
        z = WZ + (0.8 - WZ) * smooth(RHW, RHW + 1.8, d) + 1.4 * smooth(RHW + 1.8, RHW + 12.0, d)
    else:
        z = WZ * (1.0 - smooth(RHW + 0.2, RHW + 1.4, d))
    if LY0 - 0.3 < Y < LY1 + 0.3 and X < LX1 + 2.5:
        z = min(z, LZ + (WZ - LZ) * smooth(LX1, LX1 + 1.8, X))
    return z


NAMES = ['nlGrass', 'nlSetts', 'nlPave', 'nlPath', 'nlWater', 'nlLade', 'nlRock', 'nlBank', 'nlCliff', 'nlSoil', 'nlSideSand', 'nlClay']
GRASS, SETTS, PAVE, PATH, WATER, LADE, ROCK, BANK, CLIFF, SOIL, SIDESAND, CLAY = range(len(NAMES))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    d, far = river(X, Y)
    if d < RHW + 0.3:
        return WATER
    if far:
        return CLIFF if d < RHW + 1.8 else BANK
    if LY0 - 0.1 < Y < LY1 + 0.1 and X < LX1 + 2.5:
        return LADE
    if d < RHW + 1.5:
        return ROCK
    if Y > -6.0:
        return SETTS
    if SQUARE[0] < X < SQUARE[2] and SQUARE[1] < Y < SQUARE[3] or near_seg(X, Y, LANE[0], LANE[1], 6.0):
        return SETTS
    if math.hypot(X, Y) > ROW_R - 0.5 and -170.0 < math.degrees(math.atan2(Y, X)) < -57.0:
        return PAVE
    if any(near_seg(X, Y, a, b, 2.2) for a, b in PATHS):
        return PATH
    return GRASS


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SIDESAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def venetian(x, y, z, nx, ny):
    """A Venetian window: a round-headed light between two lower square ones."""
    K.window(x, y, z, 1.2, 2.0, nx, ny, shape='round', frame='dress', sill=False, bars=False, depth=0.26)
    for s in (-1, 1):
        u = s * 1.3
        K.window(x - ny * u, y + nx * u, z, 0.7, 1.3, nx, ny, frame='dress', sill=False, bars=False, depth=0.26)


def gable(role, x, y, nx, ny, half, z0, ridge):
    """A gable's triangle of walling over the roof's end, and the stone skews along its rakes."""
    K.relief(role, x, y, nx, ny, -0.3, 0.03, [(-half, z0 - 0.02), (half, z0 - 0.02), (0.0, ridge - 0.3)])
    K.relief('dress', x, y, nx, ny, -0.3, 0.12, [(-half - 0.15, z0 + 0.1), (0.0, ridge + 0.12), (half + 0.15, z0 + 0.1),
                                                 (half - 0.35, z0 + 0.1), (0.0, ridge - 0.35), (-half + 0.35, z0 + 0.1)])


def stack(x, y, z0, a, role, n=4):
    """A chimney stack along a ridge with its cope and a row of pots."""
    c, s_ = math.cos(a), math.sin(a)
    w = 0.6 * n + 0.2
    K.turned_box(role, x, y, w, 0.95, z0, z0 + 2.6, a)
    K.turned_box('dress', x, y, w + 0.25, 1.2, z0 + 2.5, z0 + 2.75, a)
    for k in range(n):
        u = -0.3 * (n - 1) + 0.6 * k
        K.turned_box('pot', x + c * u, y + s_ * u, 0.32, 0.32, z0 + 2.75, z0 + 3.25, a)


# ------------------------------------------------------------------ the mills
DOORS = []
for role, x0, x1, y1, roof, bays, dbay in MILLS:
    y0, cy, half = MY0, (MY0 + y1) / 2, (y1 - MY0) / 2
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box(role, x0, y0, x1, y1, -0.6, EAVE)
    K.band('dress', out, -0.6, 0.5, 0.15)
    K.band('dress', out, EAVE - 0.5, EAVE + 0.05, 0.28)
    step = (x1 - x0) / bays
    for f, fz in enumerate(FLOORS):
        h = 2.0 if f == 0 else 1.75
        for k in range(bays):
            if f == 0 and k == dbay:
                continue
            K.window(x0 + step * (k + 0.5), y0, fz + 0.95, 1.15, h, 0.0, -1.0, frame='dress', sill=True, bars=True, depth=0.26)
        for k in range(4):
            K.window(x0, y0 + (y1 - y0) * (k + 0.5) / 4, fz + 0.95, 1.15, h, -1.0, 0.0, frame='dress', sill=True, bars=True, depth=0.26)
    dx = x0 + step * (dbay + 0.5)
    DOORS.append(dx)
    K.opening('dress', dx, y0, 0.55, 2.7, 3.5, 0.0, -1.0, 'round', 0.26)
    K.opening('door', dx, y0, 0.48, 1.8, 2.9, 0.0, -1.0, 'round', 0.34)
    if roof == 'gable':
        ridge = EAVE + (half + 0.55) * 0.7
        K.prism_x('slate', x0, x1, coursed_profile(y0 - 0.55, y1 + 0.55, EAVE - 0.05, cy, ridge, 9, 0.1))
        for gx, nx in ((x0, -1.0), (x1, 1.0)):
            gable(role, gx, cy, nx, 0.0, half, EAVE, ridge)
            stack(gx - nx * 1.2, cy, ridge - 1.2, math.radians(90.0), role, 3)
        venetian(x0, cy, EAVE + 0.45, -1.0, 0.0)
    else:
        K.box('roofdeck', x0 + 0.3, y0 + 0.3, x1 - 0.3, y1 - 0.3, EAVE - 0.2, EAVE + 0.12)
        for bx0, by0, bx1, by1 in ((x0 - 0.05, y0 - 0.05, x1 + 0.05, y0 + 0.4), (x0 - 0.05, y1 - 0.4, x1 + 0.05, y1 + 0.05),
                                   (x0 - 0.05, y0 - 0.05, x0 + 0.4, y1 + 0.05), (x1 - 0.4, y0 - 0.05, x1 + 0.05, y1 + 0.05)):
            K.box(role, bx0, by0, bx1, by1, EAVE - 0.3, EAVE + 0.95)
            K.box('dress', bx0 - 0.08, by0 - 0.08, bx1 + 0.08, by1 + 0.08, EAVE + 0.9, EAVE + 1.1)
        for bx0, by0, bx1, by1 in ((1.5, 1.5, 7.0, 5.0), (1.5, 7.0, 7.0, 10.5), (9.5, 1.5, 13.0, 6.0), (15.5, 1.5, 20.5, 5.0), (15.5, 7.0, 20.5, 10.5)):
            ax, ay, bx, by = x0 + bx0, y0 + by0, x0 + bx1, y0 + by1
            K.box('dress', ax, ay, bx, by, EAVE + 0.1, EAVE + 0.6)
            K.box('bed', ax + 0.2, ay + 0.2, bx - 0.2, by - 0.2, EAVE + 0.1, EAVE + 0.55)
            for k in range(int((bx - ax) * (by - ay) / 4.0)):
                K.blob('shrub', rng.uniform(ax + 0.6, bx - 0.6), rng.uniform(ay + 0.6, by - 0.6), EAVE + 0.85, rng.uniform(0.45, 0.7), 0.8)
        tree('roofTree', *PL.xy(x0 + 11.25, y0 + 3.8), h=3.4 * S, r=1.4 * S, mat='leaf', z=PL.p(0, 0, EAVE + 0.5).z)
        px0, py0, px1, py1 = x0 + 9.5, y0 + 8.5, x0 + 12.5, y0 + 11.5
        K.box('glass', px0, py0, px1, py1, EAVE + 0.1, EAVE + 2.6)
        K.box('dress', px0 - 0.2, py0 - 0.2, px1 + 0.2, py1 + 0.2, EAVE + 2.6, EAVE + 2.85)
        for px, py in ((px0, py0), (px1, py0), (px0, py1), (px1, py1)):
            K.box('iron', px - 0.08, py - 0.08, px + 0.08, py + 0.08, EAVE + 0.1, EAVE + 2.6)


# ------------------------------------------------------------------ the lade: its walls and copes, the sluice at its end, the footbridges
for ya, yb in ((LY0 - 0.6, LY0), (LY1, LY1 + 0.6)):
    K.clipped('ladeWall', [(-60.0, ya), (LX1, ya), (LX1, yb), (-60.0, yb)], LZ - 0.6, 0.17)
    K.clipped('dress', [(-60.0, ya - 0.06), (LX1 + 0.06, ya - 0.06), (LX1 + 0.06, yb + 0.06), (-60.0, yb + 0.06)], 0.15, 0.3)
K.box('wood', LX1 - 0.4, LY0, LX1, LY1, LZ - 0.3, LZ + 0.2)
for py in (LY0 - 0.1, LY1 + 0.1):
    K.box('iron', LX1 - 1.6, py - 0.1, LX1 - 1.4, py + 0.1, 0.45, 2.6)
K.box('iron', LX1 - 1.65, LY0 - 0.2, LX1 - 1.35, LY1 + 0.2, 2.5, 2.75)
K.box('wood', LX1 - 1.58, LY0, LX1 - 1.42, LY1, LZ + 0.4, 1.6)
for dx in DOORS:
    K.box('dress', dx - 1.3, -0.9, dx + 1.3, MY0 + 0.2, 0.32, 0.5)
    for s in (-1, 1):
        K.box('iron', dx + s * 1.2 - 0.04, -0.9, dx + s * 1.2 + 0.04, MY0 - 0.1, 1.4, 1.5)
        for k in range(5):
            py = -0.85 + k * 1.4
            K.box('iron', dx + s * 1.2 - 0.04, py - 0.04, dx + s * 1.2 + 0.04, py + 0.04, 0.5, 1.45)


# ------------------------------------------------------------------ the rows and the Institute on their arc round the front
def block_at(th, depth):
    """A block whose front lies on the rows' arc at angle th: its centre, its run (e) and its front (n)."""
    t = math.radians(th)
    n = (math.cos(t), math.sin(t))
    r = ROW_R - depth / 2
    return (r * n[0], r * n[1]), (-n[1], n[0]), n


def framed(c, e, n):
    def P(u, v):
        return c[0] + e[0] * u + n[0] * v, c[1] + e[1] * u + n[1] * v
    return P


def door(P, n, u, v):
    x, y = P(u, v)
    K.opening('dress', x, y, 0.0, 1.6, 2.95, n[0], n[1], 'rect', 0.24)
    K.opening('door', x, y, 0.05, 1.05, 2.25, n[0], n[1], 'rect', 0.32)
    K.opening('glass', x, y, 2.4, 1.05, 0.42, n[0], n[1], 'rect', 0.32)


def tenement(role, th, L, D, floors, eave, bays, doors, stacks, skip=()):
    c, e, n = block_at(th, D)
    P = framed(c, e, n)
    a = math.atan2(e[1], e[0])
    out = [P(-L / 2, -D / 2), P(L / 2, -D / 2), P(L / 2, D / 2), P(-L / 2, D / 2)]
    K.solid(role, out, -0.4, eave)
    K.band('dress', out, -0.4, 0.45, 0.12)
    K.band('dress', out, eave - 0.45, eave + 0.05, 0.26)
    ridge = eave + (D / 2 + 0.5) * 0.75
    sx, sy = P(-L / 2, 0.0)
    K.relief('slate', sx, sy, e[0], e[1], 0.0, L, coursed_profile(-D / 2 - 0.5, D / 2 + 0.5, eave - 0.05, 0.0, ridge, 6, 0.1))
    for s in (-1, 1):
        gx, gy = P(s * L / 2, 0.0)
        gable(role, gx, gy, s * e[0], s * e[1], D / 2, eave, ridge)
        for fz in floors:
            for v in (-D / 4, D / 4):
                wx, wy = P(s * L / 2, v)
                K.window(wx, wy, fz + 0.9, 1.0, 1.5, s * e[0], s * e[1], frame='dress', sill=True, bars=True, depth=0.24)
    for f, fz in enumerate(floors):
        for k in range(bays):
            if k in skip:
                continue
            u = -L / 2 + (k + 0.5) * L / bays
            if f == 0 and k in doors:
                door(P, n, u, D / 2)
                continue
            wx, wy = P(u, D / 2)
            K.window(wx, wy, fz + 0.9, 1.0, 1.5, n[0], n[1], frame='dress', sill=True, bars=True, depth=0.24)
    for u in stacks:
        x, y = P(u, 0.0)
        stack(x, y, ridge - 1.2, a, role)
    return P, n, a


# Long Row: three storeys
tenement('row', -152.0, 20.0, 8.5, (0.0, 3.2, 6.2), 9.4, 8, (1, 4, 6), (-8.6, -2.5, 3.5, 8.6))

# New Buildings: four storeys, the middle three bays brought forward under a pediment with the bellcote on it
NL, ND, NE = 22.0, 9.0, 12.4
P, n, a = tenement('new', -120.0, NL, ND, (0.0, 3.2, 6.2, 9.2), NE, 9, (1, 7), (-9.6, -5.5, 5.5, 9.6), skip=(3, 4, 5))
K.solid('new', [P(-3.9, ND / 2 - 0.2), P(3.9, ND / 2 - 0.2), P(3.9, ND / 2 + 0.35), P(-3.9, ND / 2 + 0.35)], -0.4, NE - 0.02)
for f, fz in enumerate((0.0, 3.2, 6.2, 9.2)):
    for u in (-2.44, 0.0, 2.44):
        if f == 0 and u == 0.0:
            door(P, n, u, ND / 2 + 0.35)
            continue
        wx, wy = P(u, ND / 2 + 0.35)
        K.window(wx, wy, fz + 0.9, 1.0, 1.5, n[0], n[1], frame='dress', sill=True, bars=True, depth=0.24)
K.pediment(*P(-3.9, ND / 2 + 0.35), *P(3.9, ND / 2 + 0.35), NE - 0.1, 2.6, out=0.45, role='dress', fill='new')
gx, gy = P(0.0, ND / 2 + 0.35)
K.relief('slate', gx, gy, n[0], n[1], -4.2, -0.1, [(-4.6, NE - 0.05), (4.6, NE - 0.05), (0.0, NE + 2.95)])
K.opening('dress', gx, gy, NE + 0.6, 1.2, 1.2, n[0], n[1], 'round', 0.62)
K.opening('dark', gx, gy, NE + 0.75, 0.85, 0.9, n[0], n[1], 'round', 0.7)
bx, by = P(0.0, ND / 2 - 0.2)
K.turned_box('new', bx, by, 1.7, 1.3, NE + 2.4, NE + 5.0, a)
K.turned_box('dress', bx, by, 2.0, 1.6, NE + 2.35, NE + 2.7, a)
K.turned_box('dress', bx, by, 2.0, 1.6, NE + 4.9, NE + 5.2, a)
fx, fy = P(0.0, ND / 2 + 0.45)
K.opening('dark', fx, fy, NE + 3.0, 0.8, 1.55, n[0], n[1], 'round', 0.3)
ex, ey = framed((bx, by), (math.cos(a), math.sin(a)), n)(0.85, 0.0)
K.opening('dark', ex, ey, NE + 3.0, 0.6, 1.55, math.cos(a), math.sin(a), 'round', 0.3)
ex, ey = framed((bx, by), (math.cos(a), math.sin(a)), n)(-0.85, 0.0)
K.opening('dark', ex, ey, NE + 3.0, 0.6, 1.55, -math.cos(a), -math.sin(a), 'round', 0.3)
cap = framed((bx, by), (math.cos(a), math.sin(a)), n)
K.polygon_roof('slate', [cap(-1.0, -0.8), cap(1.0, -0.8), cap(1.0, 0.8), cap(-1.0, 0.8)], (bx, by, NE + 6.6), NE + 5.18)
K.box('iron', bx - 0.04, by - 0.04, bx + 0.04, by + 0.04, NE + 6.5, NE + 7.4)
K.blob('iron', bx, by, NE + 7.45, 0.16)

# The New Institute: two tall storeys, its hall's arched windows over the ground floor's, quoins, cornice and hipped roof
IL, ID, IE = 22.0, 12.0, 10.4
c, e, n = block_at(-77.0, ID)
P = framed(c, e, n)
out = [P(-IL / 2, -ID / 2), P(IL / 2, -ID / 2), P(IL / 2, ID / 2), P(-IL / 2, ID / 2)]
K.solid('inst', out, -0.4, IE)
K.band('dress', out, -0.4, 0.6, 0.15)
K.band('dress', out, 4.45, 4.75, 0.14)
K.cornice('dress', out, IE + 0.1, out=0.6, h=0.8)
xa, xb, ya, yb = -IL / 2 - 0.55, IL / 2 + 0.55, -ID / 2 - 0.55, ID / 2 + 0.55
r = ((xb - xa) - (yb - ya)) / 2
bm = K.bm('slate')
add_prism(bm, [bm.verts.new(PL.p(*P(u, v), IE + 0.05)) for u, v in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))],
          [bm.verts.new(PL.p(*P(u, v), IE + 4.3)) for u, v in ((-r, -0.02), (r, -0.02), (r, 0.02), (-r, 0.02))])
for k in range(7):
    u = -IL / 2 + (k + 0.5) * IL / 7
    wx, wy = P(u, ID / 2)
    if k == 3:
        K.opening('dress', wx, wy, 0.0, 2.6, 3.9, n[0], n[1], 'round', 0.26)
        K.opening('door', wx, wy, 0.05, 1.7, 3.2, n[0], n[1], 'round', 0.34)
        K.window(wx, wy, 5.45, 1.5, 3.4, n[0], n[1], shape='round', frame='dress', sill=True, hood='pediment', bars=False, depth=0.26)
        continue
    K.window(wx, wy, 1.1, 1.4, 2.3, n[0], n[1], frame='dress', sill=True, bars=True, depth=0.26)
    K.window(wx, wy, 5.45, 1.5, 3.4, n[0], n[1], shape='round', frame='dress', sill=True, bars=False, depth=0.26)
for s in (-1, 1):
    for k in range(3):
        v = -ID / 2 + (k + 0.5) * ID / 3
        wx, wy = P(s * IL / 2, v)
        K.window(wx, wy, 1.1, 1.4, 2.3, s * e[0], s * e[1], frame='dress', sill=True, bars=True, depth=0.26)
        K.window(wx, wy, 5.45, 1.5, 3.4, s * e[0], s * e[1], shape='round', frame='dress', sill=True, bars=False, depth=0.26)
for i in range(13):
    z0 = 0.6 + i * 0.73
    w, ww = (0.6, 0.4) if i % 2 else (0.4, 0.6)
    for s in (-1, 1):
        qx, qy = P(s * (IL / 2 - w / 2 + 0.02), ID / 2)
        K.relief('dress', qx, qy, n[0], n[1], -0.1, 0.1, [(-w / 2, z0), (w / 2, z0), (w / 2, z0 + 0.66), (-w / 2, z0 + 0.66)])
        qx, qy = P(s * IL / 2, ID / 2 - ww / 2 + 0.02)
        K.relief('dress', qx, qy, s * e[0], s * e[1], -0.1, 0.1, [(-ww / 2, z0), (ww / 2, z0), (ww / 2, z0 + 0.66), (-ww / 2, z0 + 0.66)])
for u in (-6.5, 6.5):
    x, y = P(u, 0.0)
    stack(x, y, IE + 2.6, math.atan2(e[1], e[0]), 'inst', 3)


# ------------------------------------------------------------------ trees, lamps, benches and people
TREES = [(-44.0, -6.0, 8.0, 3.2, 'leaf'), (-12.0, -22.0, 7.5, 3.0, 'leaf'), (12.5, -19.0, 7.5, 3.0, 'leafDark'), (26.0, -30.0, 8.5, 3.4, 'leafDark'),
         (28.0, -17.0, 8.0, 3.0, 'leaf'), (45.5, -10.0, 7.0, 2.2, 'leafDark'), (46.0, 6.0, 7.0, 2.2, 'leaf'), (40.0, 24.0, 7.5, 2.2, 'leafDark'),
         (-20.0, 42.0, 8.0, 2.4, 'leafDark'), (0.0, 44.0, 8.0, 2.4, 'leaf')]
for x, y, h, rr, mat in TREES:
    tree(f'tree{x:+.0f}{y:+.0f}', *PL.xy(x, y), h=h * S, r=rr * S, mat=mat, z=PL.p(0, 0, gh(x, y)).z)
for x in (-40.0, -24.0, -8.0, 8.0, 24.0):
    K.lamp(x, -5.4, 4.2, 'iron')
for x, y in ((-14.5, -17.0), (2.5, -17.0)):
    K.box('wood', x - 1.0, y - 0.25, x + 1.0, y + 0.25, 0.4, 0.5)
    K.box('wood', x - 1.0, y - 0.25, x + 1.0, y - 0.15, 0.5, 1.0)
    for u in (-0.8, 0.8):
        K.box('iron', x + u - 0.05, y - 0.2, x + u + 0.05, y + 0.2, 0.0, 0.4)
spots = [(rng.uniform(-42.0, 28.0), rng.uniform(-5.5, -1.0)) for _ in range(12)] + [(rng.uniform(-15.0, 3.0), rng.uniform(-15.0, -7.0)) for _ in range(6)]
spots += [(-3.0 - 3.5 * t, -18.0 - 30.0 * t) for t in (0.15, 0.4, 0.65, 0.85)]
spots += [(46.5 * math.cos(math.radians(t)), 46.5 * math.sin(math.radians(t))) for t in (-162.0, -147.0, -138.0, -126.0, -112.0, -86.0, -72.0, -64.0)]
spots = [(x, y) for x, y in spots if all(math.hypot(x - t[0], y - t[1]) > t[3] + 0.6 for t in TREES)]
spots += [(dx + 0.4, 2.2, 0.5) for dx in DOORS[:2]]
K.people(spots, PL.people_scale(), seed=1786)

K.build({'mill3': M['nlMill3'], 'mill2': M['nlMill2'], 'mill1': M['nlMill1'], 'ladeWall': M['nlMill3'], 'row': M['nlRow'], 'new': M['nlNew'],
         'inst': M['nlInst'], 'dress': M['nlDress'], 'slate': M['nlSlate'], 'glass': M['nlGlass'], 'dark': M['nlDark'], 'door': M['nlDoor'],
         'iron': M['nlIron'], 'wood': M['nlWood'], 'pot': M['nlPot'], 'bed': M['nlBed'], 'shrub': M['nlShrub'], 'lampGlass': M['nlLampGlass'],
         'roofdeck': M['nlPave']})
TURN = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('new-lanark')

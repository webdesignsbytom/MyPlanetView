# Naumburg Cathedral, Germany, in the high-quality look (hq.py, parts.py), laid out in metres: the cathedral of
# St Peter and St Paul, its late Romanesque nave of the early 1200s between two Gothic choirs, in its grey-gold
# sandstone under slate. The nave with its round-headed clerestory windows, the lesenes between its double
# bays and the Lombard bands under its eaves and the aisles'; the transept and its gables. The west choir of
# the Naumburg Master, five-sided, its tall two-light windows between stepped buttresses, between the two
# west towers: square, with corner piers, Lombard bands, twin belfry arches, then octagons of pointed
# openings ringed by pinnacles, under tall slate spires with lucarnes and gilt crosses. The east choir with
# its three-light windows, between the two Romanesque east towers with their twin arches and octagonal
# belfries: the north-east one under its Baroque copper helm and lantern, the south-east one under a
# pointed copper spire. The cloister on the south side: its arcades of twin round arches on colonnettes
# under one ring of lean-to roofs round the garth and its cross of paths, the east range against the
# transept. The cathedral garden before it, its hedged beds of lavender, white and yellow flowers; the
# canons' houses of the close round about, the cobbled lanes, limes and other trees, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P naumburg.py -- naumburg-1024.png 1024 naumburg.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1028)
PL = Plan(0.0245, origin=(-2.0, -8.0))
S = PL.S

M['nbStone'] = cavity(material('nbStone', '#cdbf9e', 0.75, vary='#bfb08e', vary_scale=22, bump=0.24, bump_scale=240), 0.02, 0.5)
M['nbShade'] = cavity(material('nbShade', '#b3a582', 0.8, vary='#a59675', vary_scale=22, bump=0.24, bump_scale=240), 0.02, 0.5)
M['nbTrim'] = material('nbTrim', '#e2d7bb', 0.65, vary='#d6caac', vary_scale=20, bump=0.15, bump_scale=240)
M['nbSlate'] = banded(material('nbSlate', '#4f5764', 0.55, vary='#454c58', vary_scale=14, bump=0.15, bump_scale=200), 'Z', 70.0, 0.3)
M['nbCopper'] = banded(material('nbCopper', '#5e9d87', 0.5, vary='#6caa93', vary_scale=12, bump=0.12, bump_scale=200), 'Z', 60.0, 0.2)
M['nbTile'] = banded(material('nbTile', '#9a5a40', 0.8, vary='#87503a', vary_scale=16, bump=0.2, bump_scale=200), 'Z', 64.0, 0.3)
M['nbDark'] = material('nbDark', '#383430', 0.8, vary='#2e2a27', vary_scale=30)
M['nbDoor'] = material('nbDoor', '#5b4030', 0.7, vary='#4d3626', vary_scale=40)
M['nbGlass'] = material('nbGlass', '#2f3a4c', 0.3, vary='#3a4458', vary_scale=8)
M['nbPlaster'] = material('nbPlaster', '#efe6d2', 0.85, vary='#e5dcc6', vary_scale=20, bump=0.1, bump_scale=200)
M['nbOchre'] = material('nbOchre', '#e2c68e', 0.85, vary='#d8bb82', vary_scale=20, bump=0.1, bump_scale=200)
M['nbGrey'] = material('nbGrey', '#dcd8cf', 0.85, vary='#d0ccc2', vary_scale=20, bump=0.1, bump_scale=200)
M['nbCobble'] = material('nbCobble', '#a49b8c', 0.9, vary='#948b7c', vary_scale=60, bump=0.35, bump_scale=420)
M['nbGravel'] = material('nbGravel', '#d8cbae', 0.95, vary='#cabc9e', vary_scale=40, bump=0.3, bump_scale=380)
M['nbLawn'] = material('nbLawn', '#76a14a', 0.95, vary='#85ad54', vary_scale=14, bump=0.3, bump_scale=200)
M['nbLawn2'] = material('nbLawn2', '#82ac52', 0.95, vary='#8fb65c', vary_scale=16, bump=0.3, bump_scale=200)
M['nbGarth'] = material('nbGarth', '#80ae50', 0.95, vary='#8db95b', vary_scale=18, bump=0.3, bump_scale=220)
M['nbSoil'] = material('nbSoil', '#6e5c47', 0.95, vary='#625140', vary_scale=40, bump=0.4, bump_scale=300)
M['nbBox'] = material('nbBox', '#3f6a30', 0.85, vary='#4a7838', vary_scale=40, bump=0.5, bump_scale=300)
M['nbLavender'] = material('nbLavender', '#9a8ccc', 0.9, vary='#b3a8dc', vary_scale=60, bump=0.4, bump_scale=300)
M['nbWhiteBed'] = material('nbWhiteBed', '#ecebe2', 0.9, vary='#d9dccb', vary_scale=60, bump=0.4, bump_scale=300)
M['nbYellowBed'] = material('nbYellowBed', '#e6cd55', 0.9, vary='#d9c070', vary_scale=60, bump=0.4, bump_scale=300)
M['nbLeaf'] = material('nbLeaf', '#4d7d38', 0.85, vary='#5d8c42', vary_scale=16, bump=0.45, bump_scale=120)
M['nbLeaf2'] = material('nbLeaf2', '#628d3e', 0.85, vary='#729a48', vary_scale=16, bump=0.45, bump_scale=120)

XWC, XWT, XT0, XT1, XET, XEC = -44.0, -34.0, 4.0, 16.0, 25.0, 38.0   # west choir, west towers' east faces, transept, east towers, east choir
YN, YA, YT = 6.0, 13.0, 21.0                                          # the nave's, the aisles' and the transept's half widths
ZA, ZAR, ZN, ZR = 10.5, 13.8, 19.0, 28.5
CX0, CY0 = -34.0, -46.0                                               # the cloister's outer west and south lines
GX0, GY0, GX1, GY1 = -29.5, -41.5, -0.5, -17.5                        # the garth
ER = (4.0, -46.8, 12.0, -21.0)                                        # the east range
DG = (-36.0, -68.0, 14.0, -49.0)                                      # the cathedral garden
DGX, DGY = -11.0, -57.0                                               # its cross of paths


# ------------------------------------------------------------------ the ground: lanes, the garden, the garth
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if GX0 < X < GX1 and GY0 < Y < GY1:
        return 2 if abs(X - (GX0 + GX1) / 2) < 0.9 or abs(Y - (GY0 + GY1) / 2) < 0.9 else 4
    if DG[0] < X < DG[2] and DG[1] < Y < DG[3]:
        if abs(X - DGX) < 1.5 or abs(Y - DGY) < 1.5 or X < DG[0] + 2.0 or X > DG[2] - 2.0 or Y > DG[3] - 2.0:
            return 2
        return 3
    if Y > YA + 2.0 or X < -47.0 or (X < CX0 - 1.5 and Y > DG[3]) or (X > XEC + 9.0 and Y > -14.0):
        return 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['nbLawn'], M['nbCobble'], M['nbGravel'], M['nbLawn2'], M['nbGarth']], pick, rings=340, segs=1000, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def chevron_x(role, x0, x1, ya, yb, z, ridge, over=0.6, thick=0.6):
    """A gabled roof run along x as a slab, so a gable under it shows at its ends."""
    ym = (ya + yb) / 2
    K.prism_x(role, x0, x1, [(ya - over, z), (ym, ridge + thick), (yb + over, z), (yb, z), (ym, ridge), (ya, z)])


def chevron_y(role, y0, y1, xa, xb, z, ridge, over=0.6, thick=0.6):
    xm = (xa + xb) / 2
    K.prism_y(role, y0, y1, [(xa - over, z), (xm, ridge + thick), (xb + over, z), (xb, z), (xm, ridge), (xa, z)])


def round_window(x, y, z, w, h, nx, ny, glass='glass'):
    """A plain round-headed window, deeply set in its frame."""
    K.opening('trim', x, y, z - 0.15, w + 0.45, h + 0.35, nx, ny, 'round', 0.3)
    K.opening(glass, x, y, z, w, h, nx, ny, 'round', 0.38)


def oct_lathe(name, mat, profile, x, y, z):
    """An octagonal solid of revolution about (x, y) from z, (radius, height) in metres, its faces square
    to the plan's axes, so it sits true on a square tower."""
    b = PL.p(x, y, z)
    turn = Matrix.Translation(b) @ Matrix.Rotation(math.radians(22.5), 4, 'Z') @ Matrix.Translation(-b)
    lathe(name, mat, [(r * S, h * S) for r, h in profile], b, segs=8, matrix=turn)


def finial(name, x, y, z):
    """A gilt ball and cross on a tip at z."""
    lathe(f'{name}Ball', M['gold'], [(0.0, 0.0), (0.45 * S, 0.22 * S), (0.45 * S, 0.62 * S), (0.0, 0.9 * S)], PL.p(x, y, z - 0.2), segs=12, smooth=True)
    cylinder(f'{name}Rod', M['gold'], 0.09 * S, 2.6 * S, PL.p(x, y, z + 0.5), segs=6)
    bar(f'{name}Bar', M['gold'], PL.p(x - 0.7, y, z + 2.3), PL.p(x + 0.7, y, z + 2.3), 0.16 * S)


def faces(x0, y0, x1, y1):
    """The four faces of a rectangle: their middles and outward normals."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return ((cx, y0, 0.0, -1.0), (x1, cy, 1.0, 0.0), (cx, y1, 0.0, 1.0), (x0, cy, -1.0, 0.0))


def corner_piers(x0, y0, x1, y1, top, out=0.3, inner=1.2):
    """A square pier clasping each corner of a tower, standing `out` beyond its faces."""
    for px, sx in ((x0, -1.0), (x1, 1.0)):
        for py, sy in ((y0, -1.0), (y1, 1.0)):
            K.box('stone', px + sx * out, py + sy * out, px - sx * inner, py - sy * inner, -0.2, top)


# ------------------------------------------------------------------ the church: nave, aisles, transept, choirs
K.box('stone', XWT, -YA, XT0, YA, -0.2, ZA)                                       # the aisles
K.box('stone', XWC, -YN, XEC, YN, -0.2, ZN)                                       # the nave and both choirs
K.box('stone', XT0, -YT, XT1, YT, -0.2, ZN)                                       # the transept
for s in (-1.0, 1.0):
    K.prism_x('slate', XWT, XT0, [(s * (YA + 0.5), ZA - 0.1), (s * YN, ZAR), (s * YN, ZAR - 0.42), (s * (YA + 0.5), ZA - 0.5)])
chevron_x('slate', XWC, XEC, -YN, YN, ZN - 0.3, ZR)
for y0, y1 in ((-YT, -YT + 1.0), (YT - 1.0, YT)):
    K.prism_y('stone', y0, y1, [(XT0, ZN), (XT1, ZN), ((XT0 + XT1) / 2, ZR - 0.4)])
chevron_y('slate', -YT - 0.3, YT + 0.3, XT0, XT1, ZN - 0.3, ZR)

for k in range(8):                                                                # clerestory and aisle windows
    x = XWT + 2.375 + 4.75 * k
    for s in (-1.0, 1.0):
        round_window(x, s * YN, 15.0, 1.0, 2.3, 0.0, s)
        round_window(x, s * YA, 6.9, 1.1, 2.4, 0.0, s)
for x in (XWT + 9.5, XWT + 19.0, XWT + 28.5):                                     # lesenes between the double bays
    for s in (-1.0, 1.0):
        K.relief('stone', x, s * YN, 0.0, s, -0.1, 0.4, [(-0.55, ZAR - 0.2), (0.55, ZAR - 0.2), (0.55, ZN - 1.1), (-0.55, ZN - 1.1)])
K.arch_frieze(XWT, -YN, XT0, -YN, ZN - 0.35, 32, 0.8, 'trim', 'shade')            # the Lombard bands under the eaves
K.arch_frieze(XT0, YN, XWT, YN, ZN - 0.35, 32, 0.8, 'trim', 'shade')
K.arch_frieze(XWT, -YA, XT0, -YA, ZA - 0.3, 32, 0.7, 'trim', 'shade')
K.arch_frieze(XT0, YA, XWT, YA, ZA - 0.3, 32, 0.7, 'trim', 'shade')

for s in (-1.0, 1.0):                                                             # the transept's ends and sides
    for x in (7.5, 12.5):
        round_window(x, s * YT, 13.0, 1.4, 4.2, 0.0, s)
    round_window((XT0 + XT1) / 2, s * YT, 20.6, 1.2, 3.0, 0.0, s)
    for x, nx in ((XT0, -1.0), (XT1, 1.0)):
        round_window(x, s * 17.5, 11.0, 1.3, 3.8, nx, 0.0)
    for x in (XT0 + 0.6, XT1 - 0.6):
        K.relief('stone', x, s * YT, 0.0, s, -0.1, 0.4, [(-0.6, -0.2), (0.6, -0.2), (0.6, ZN - 0.6), (-0.6, ZN - 0.6)])
K.arch_frieze(XT0 + 1.2, -YT, XT1 - 1.2, -YT, ZN - 0.35, 8, 0.8, 'trim', 'shade')
K.arch_frieze(XT1 - 1.2, YT, XT0 + 1.2, YT, ZN - 0.35, 8, 0.8, 'trim', 'shade')

# the two choirs: five-sided, tall traceried windows between stepped buttresses
for cx, facing, lights in ((XWC, 180.0, 2), (XEC, 0.0, 3)):
    K.apse(cx, 0.0, YN, ZN, ZR + 0.65 - ZN, facing, wall='stone', roof='slate', trim='trim', recess='shade', sides=5, plinth=1.0)
    f = math.radians(facing)
    for k in range(5):
        a = f - math.pi / 2 + math.pi * (k + 0.5) / 5
        K.gothic_window(cx + YN * math.cos(a), YN * math.sin(a), 4.5, 2.3, 11.0, math.cos(a), math.sin(a), lights=lights, frame='trim', glass='glass')
    rr = YN / math.cos(math.pi / 10)
    for k in range(1, 5):
        a = f - math.pi / 2 + math.pi * k / 5
        K.buttress(cx + rr * math.cos(a), rr * math.sin(a), math.cos(a), math.sin(a), 1.1, 1.8, 16.5, steps=3)
for s in (-1.0, 1.0):                                                             # the east choir's straight bays
    for x in (28.25, 34.75):
        K.gothic_window(x, s * YN, 4.5, 2.6, 11.0, 0.0, s, lights=3, frame='trim', glass='glass')
    for x in (XET + 0.6, 31.5):
        K.buttress(x, s * YN, 0.0, s, 1.1, 1.8, 16.5, steps=3)


# ------------------------------------------------------------------ the west towers
def west_tower(name, cx, cy):
    x0, y0, x1, y1 = cx - 5.0, cy - 5.0, cx + 5.0, cy + 5.0
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('stone', x0, y0, x1, y1, -0.2, 30.0)
    corner_piers(x0, y0, x1, y1, 30.4)
    K.plinth('trim', outline, 1.0, 0.55)
    for z in (ZA, ZN + 1.0):
        K.string_course('trim', outline, z, out=0.5, h=0.4)
    for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
        ux, uy = (bx - ax) / 10.0, (by - ay) / 10.0
        K.arch_frieze(ax + ux * 1.2, ay + uy * 1.2, bx - ux * 1.2, by - uy * 1.2, 29.6, 6, 0.8, 'trim', 'shade')
    for fx, fy, nx, ny in faces(x0, y0, x1, y1):
        round_window(fx, fy, 12.5, 1.1, 3.0, nx, ny)
        K.opening('trim', fx, fy, 21.2, 5.0, 6.0, nx, ny, 'round', 0.3)
        K.opening('shade', fx, fy, 21.4, 4.4, 5.6, nx, ny, 'round', 0.36)
        for u in (-1.1, 1.1):
            K.opening('dark', fx - ny * u, fy + nx * u, 21.6, 1.5, 4.2, nx, ny, 'round', 0.45)
        K.opening('trim', fx, fy, 21.6, 0.35, 3.4, nx, ny, 'rect', 0.5)
    for sx in (-1.0, 1.0):                                                        # pinnacles on the corner piers
        for sy in (-1.0, 1.0):
            K.pinnacle(cx + sx * 4.55, cy + sy * 4.55, 30.4, 8.5, 1.4, shaft='stone', top='trim')
    a = 4.3                                                                       # the octagon: its faces' distance from the axis
    R = a / math.cos(math.pi / 8)
    oct_lathe(f'{name}Octagon', M['nbStone'], [(R, 0.0), (R, 15.8), (0.0, 15.8)], cx, cy, 30.0)
    oct_lathe(f'{name}OctBand', M['nbTrim'], [(R + 0.3, 7.4), (R + 0.3, 7.8), (0.0, 7.8)], cx, cy, 30.0)
    oct_lathe(f'{name}OctCornice', M['nbTrim'], [(R + 0.5, 15.3), (R + 0.5, 16.0), (0.0, 16.0)], cx, cy, 30.0)
    for k in range(8):
        t = math.radians(45.0 * k)
        c, s_ = math.cos(t), math.sin(t)
        for z, hh in ((31.6, 5.4), (38.6, 5.2)):
            K.opening('trim', cx + a * c, cy + a * s_, z - 0.2, 2.1, hh + 0.4, c, s_, 'pointed', 0.3)
            K.opening('dark', cx + a * c, cy + a * s_, z, 1.5, hh, c, s_, 'pointed', 0.4)
    oct_lathe(f'{name}Spire', M['nbSlate'], [(R + 0.25, 0.0), (R + 0.25, 0.4), (0.0, 24.0)], cx, cy, 46.0)
    lucarne = (R + 0.25) * math.cos(math.pi / 8) * (1.0 - 3.6 / 23.6)            # the spire's face 4 m up
    for k in range(4):
        t = math.radians(90.0 * k)
        K.dormer(cx + lucarne * math.cos(t), cy + lucarne * math.sin(t), 50.0, 1.2, 1.8, math.cos(t), math.sin(t), wall='slate', roof='slate', glass='dark', out=1.2)
    finial(name, cx, cy, 70.0)


west_tower('southWest', -39.0, -11.0)
west_tower('northWest', -39.0, 11.0)


# ------------------------------------------------------------------ the east towers
def east_tower(name, cx, cy):
    """A Romanesque east tower: its square body with corner piers and Lombard band, twin arches in its
    belfry, and an octagon of round-headed openings. Returns the octagon's top and its radius."""
    x0, y0, x1, y1 = cx - 4.5, cy - 4.25, cx + 4.5, cy + 4.25
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('stone', x0, y0, x1, y1, -0.2, 28.0)
    corner_piers(x0, y0, x1, y1, 27.0, out=0.25, inner=1.0)
    K.plinth('trim', outline, 1.0, 0.45)
    for z in (ZA, ZN + 0.5):
        K.string_course('trim', outline, z, out=0.4, h=0.4)
    K.lombard(outline, 28.0, size=1.2, h=0.75, role='trim', recess='shade')
    for fx, fy, nx, ny in faces(x0, y0, x1, y1):
        round_window(fx, fy, 13.0, 1.0, 2.6, nx, ny)
        K.opening('shade', fx, fy, 20.4, 4.0, 5.4, nx, ny, 'round', 0.3)
        for u in (-0.95, 0.95):
            K.opening('dark', fx - ny * u, fy + nx * u, 20.6, 1.3, 3.8, nx, ny, 'round', 0.4)
        K.opening('trim', fx, fy, 20.6, 0.32, 3.0, nx, ny, 'rect', 0.45)
    a = 3.7
    R = a / math.cos(math.pi / 8)
    oct_lathe(f'{name}Octagon', M['nbStone'], [(R, 0.0), (R, 7.2), (0.0, 7.2)], cx, cy, 28.0)
    oct_lathe(f'{name}OctCornice', M['nbTrim'], [(R + 0.4, 6.8), (R + 0.4, 7.4), (0.0, 7.4)], cx, cy, 28.0)
    for k in range(8):
        t = math.radians(45.0 * k)
        c, s_ = math.cos(t), math.sin(t)
        round_window(cx + a * c, cy + a * s_, 29.6, 1.2, 3.4, c, s_, glass='dark')
    return 35.4, R


z, R = east_tower('northEast', 20.5, 10.25)                                       # the Baroque helm and its lantern
oct_lathe('northEastHelm', M['nbCopper'], [(R + 0.4, 0.0), (R + 0.7, 0.5), (R + 0.5, 1.6), (3.4, 3.0), (2.2, 4.3), (1.35, 5.0), (0.0, 5.0)], 20.5, 10.25, z)
oct_lathe('northEastLantern', M['nbCopper'], [(1.3, 0.0), (1.3, 2.6), (0.0, 2.6)], 20.5, 10.25, z + 5.0)
for k in range(8):
    t = math.radians(45.0 * k)
    K.opening('dark', 20.5 + 1.2 * math.cos(t), 10.25 + 1.2 * math.sin(t), z + 5.5, 0.55, 1.5, math.cos(t), math.sin(t), 'round', 0.2)
oct_lathe('northEastCap', M['nbCopper'], [(1.65, 0.0), (1.65, 0.3), (1.25, 0.9), (0.55, 2.0), (0.18, 3.2), (0.0, 3.4)], 20.5, 10.25, z + 7.6)
finial('northEast', 20.5, 10.25, z + 11.0)

z, R = east_tower('southEast', 20.5, -10.25)                                      # the pointed spire
oct_lathe('southEastSpire', M['nbCopper'], [(R + 0.3, 0.0), (R + 0.3, 0.4), (0.0, 17.0)], 20.5, -10.25, z)
finial('southEast', 20.5, -10.25, z + 17.0)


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
arcade(GX0, GY0, GX0, GY1, 5)
arcade(GX1, GY1, GX1, GY0, 5)
K.box('stone', CX0 - 0.8, CY0 - 0.8, CX0, -16.0, -0.2, 6.2)                       # the walks' outer walls
K.box('stone', CX0 - 0.8, CY0 - 0.8, ER[0], CY0, -0.2, 6.2)
for y in (-40.0, -33.0, -26.0, -20.0):
    round_window(CX0 - 0.8, y, 3.0, 0.8, 1.8, -1.0, 0.0)
for x in (-28.0, -20.0, -12.0, -4.0):
    round_window(x, CY0 - 0.8, 3.0, 0.8, 1.8, 0.0, -1.0)
K.portal(CX0 - 0.8, -36.5, 0.0, 1.8, 3.0, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='shade', door='door')
bm = K.bm('slate')                                                                # the walks' roofs, one ring round the garth
inner = [(GX0 + 0.5, GY0 + 0.5), (GX1 - 0.5, GY0 + 0.5), (GX1 - 0.5, GY1 - 0.5), (GX0 + 0.5, GY1 - 0.5)]
outer = [(CX0 - 1.1, CY0 - 1.2), (ER[0], CY0 - 1.2), (ER[0], -YA), (CX0 - 1.1, -YA)]
it = [bm.verts.new(PL.p(x, y, 3.8)) for x, y in inner]
ot = [bm.verts.new(PL.p(x, y, 6.4)) for x, y in outer]
ib = [bm.verts.new(PL.p(x, y, 3.5)) for x, y in inner]
ob = [bm.verts.new(PL.p(x, y, 6.1)) for x, y in outer]
for k in range(4):
    j = (k + 1) % 4
    bm.faces.new((ot[k], ot[j], it[j], it[k]))
    bm.faces.new((ob[k], ib[k], ib[j], ob[j]))
    bm.faces.new((it[k], it[j], ib[j], ib[k]))
    bm.faces.new((ot[k], ob[k], ob[j], ot[j]))

# the east range against the transept
K.box('stone', ER[0], ER[1], ER[2], ER[3], -0.2, 7.5)
K.string_course('trim', [(ER[0], ER[1]), (ER[2], ER[1]), (ER[2], ER[3]), (ER[0], ER[3])], 3.6, out=0.2, h=0.3)
chevron_y('slate', ER[1] - 0.6, ER[3] + 1.0, ER[0], ER[2], 7.2, 12.8)
K.prism_y('stone', ER[1], ER[1] + 1.0, [(ER[0], 7.2), (ER[2], 7.2), ((ER[0] + ER[2]) / 2, 12.7)])
for y in (-43.0, -38.0, -33.0, -28.0, -24.0):
    round_window(ER[2], y, 1.4, 1.0, 1.8, 1.0, 0.0)
    K.window(ER[2], y, 4.6, 0.8, 1.3, 1.0, 0.0, frame='trim', glass='glass', depth=0.3)
for x in (6.0, 10.0):
    round_window(x, ER[1], 1.4, 1.0, 2.2, 0.0, -1.0)
K.window(8.0, ER[1], 8.6, 0.8, 1.3, 0.0, -1.0, frame='trim', glass='glass', depth=0.3)


# ------------------------------------------------------------------ the cathedral garden: hedged beds of flowers
BEDS = ('lavender', 'white', 'yellow', 'lavender')
k = 0
for bx0, bx1 in ((DG[0] + 2.0, DGX - 1.5), (DGX + 1.5, DG[2] - 2.0)):
    for by0, by1 in ((DG[1], DGY - 1.5), (DGY + 1.5, DG[3] - 2.0)):
        K.clipped('soil', [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], 0.0, 0.25)
        K.clipped('box', [(bx0, by0), (bx1, by0), (bx1, by0 + 0.6), (bx0, by0 + 0.6)], 0.25, 0.75)
        K.clipped('box', [(bx0, by1 - 0.6), (bx1, by1 - 0.6), (bx1, by1), (bx0, by1)], 0.25, 0.75)
        K.clipped('box', [(bx0, by0 + 0.6), (bx0 + 0.6, by0 + 0.6), (bx0 + 0.6, by1 - 0.6), (bx0, by1 - 0.6)], 0.25, 0.75)
        K.clipped('box', [(bx1 - 0.6, by0 + 0.6), (bx1, by0 + 0.6), (bx1, by1 - 0.6), (bx1 - 0.6, by1 - 0.6)], 0.25, 0.75)
        n = max(2, round((bx1 - bx0 - 1.2) / 2.6))
        w = (bx1 - bx0 - 1.2) / n
        for j in range(n):
            xa = bx0 + 0.6 + w * j
            K.clipped(BEDS[(j + k) % 4], [(xa + 0.25, by0 + 0.9), (xa + w - 0.25, by0 + 0.9), (xa + w - 0.25, by1 - 0.9), (xa + 0.25, by1 - 0.9)], 0.25, 0.6)
        k += 1


# ------------------------------------------------------------------ the canons' houses of the close
def fits(x0, y0, x1, y1, margin=2.5):
    return all(PL.r(x, y) < PL.reach - margin for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))


HOUSES = [(-46.0, -43.0, -38.0, -34.0, 9.5, 'plaster', (-1.0, 0.0)), (-46.0, -31.0, -38.0, -22.0, 8.5, 'ochre', (-1.0, 0.0)),
          (-48.0, 16.0, -40.0, 24.0, 9.0, 'grey', (-1.0, 0.0)), (34.0, -42.0, 44.0, -33.0, 9.0, 'ochre', (-1.0, 0.0)),
          (34.0, -30.0, 44.0, -21.0, 10.0, 'plaster', (-1.0, 0.0)), (32.0, -18.0, 42.0, -12.0, 8.5, 'grey', (0.0, -1.0)),
          (30.0, 16.0, 40.0, 24.0, 9.0, 'plaster', (0.0, -1.0)), (-22.0, 26.0, -10.0, 34.0, 10.0, 'ochre', (0.0, -1.0)),
          (-6.0, 26.0, 6.0, 33.0, 9.0, 'plaster', (0.0, -1.0)), (10.0, 26.0, 20.0, 34.0, 9.5, 'grey', (0.0, -1.0))]
PLACED = []
for x0, y0, x1, y1, h, wall, front in HOUSES:
    if not fits(x0, y0, x1, y1):
        continue
    K.house(x0, y0, x1, y1, h, wall, roof='tile', trim='trim', front=front, door='door', glass='glass')
    if front[0]:                                                                  # windows in the end facing the camera
        n = max(1, int((x1 - x0) / 3.0))
        for j in range(n):
            for f in range(int((h - 1.0) / 3.3)):
                K.window(x0 + (x1 - x0) * (j + 0.5) / n, y0, 0.9 + 3.3 * f, 1.0, 1.6, 0.0, -1.0, frame='trim', glass='glass', depth=0.2)
    PLACED.append((x0, y0, x1, y1))


# ------------------------------------------------------------------ trees round the close
BUILDINGS = [(XWC - 7.0, -YT - 2.0, XEC + 8.0, YT + 1.0), (CX0 - 1.5, DG[3] - 1.0, ER[2] + 1.0, -YA)] + PLACED
k = 0
for ring_r, step in ((PL.reach - 5.0, 7.0), (PL.reach - 11.0, 8.5)):
    n = int(2 * math.pi * ring_r / step)
    for i in range(n):
        a = 2 * math.pi * i / n
        deg = math.degrees(a) % 360.0
        if 150.0 < deg < 300.0:                                                    # keep the front open
            continue
        x = PL.ox + ring_r * math.cos(a) + rng.uniform(-1.5, 1.5)
        y = PL.oy + ring_r * math.sin(a) + rng.uniform(-1.5, 1.5)
        if PL.r(x, y) > PL.reach - 4.2 or any(bx0 - 4.0 < x < bx1 + 4.0 and by0 - 4.0 < y < by1 + 4.0 for bx0, by0, bx1, by1 in BUILDINGS):
            continue
        c = PL.p(x, y, 0.0)
        tree(f'tree{k}', c.x, c.y, h=rng.uniform(10.0, 14.0) * S, r=rng.uniform(3.2, 3.9) * S, mat=rng.choice(('nbLeaf', 'nbLeaf2')), z=c.z)
        k += 1
for k, (x, y, h) in enumerate(((21.0, -44.0, 11.0), (27.0, -53.0, 10.0), (19.0, -58.0, 9.5), (25.0, -34.0, 10.5))):   # limes east of the garden
    c = PL.p(x, y, 0.0)
    tree(f'gardenLime{k}', c.x, c.y, h=h * S, r=3.4 * S, mat='nbLeaf', z=c.z)

# ------------------------------------------------------------------ people
SPOTS = [(-52.0, -8.0), (-55.0, 12.0), (-54.0, 3.0), (-49.0, -18.0), (-41.0, -20.0), (-42.0, -47.0), (-28.0, -50.0), (-11.0, -52.0),
         (-11.5, -62.0), (-20.0, -57.0), (2.0, -57.5), (8.0, -51.0), (-36.0, 18.0), (26.0, 18.0), (48.0, -8.0), (28.0, -10.0)]
K.people(SPOTS, PL.people_scale(), seed=1242)
K.build({'stone': M['nbStone'], 'shade': M['nbShade'], 'trim': M['nbTrim'], 'slate': M['nbSlate'], 'dark': M['nbDark'], 'door': M['nbDoor'],
         'glass': M['nbGlass'], 'plaster': M['nbPlaster'], 'ochre': M['nbOchre'], 'grey': M['nbGrey'], 'tile': M['nbTile'], 'box': M['nbBox'], 'soil': M['nbSoil'],
         'lavender': M['nbLavender'], 'white': M['nbWhiteBed'], 'yellow': M['nbYellowBed']})

# turned a little, so the west choir and the cloister's side face the camera
R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('naumburg')

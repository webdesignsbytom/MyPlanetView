# Maulbronn Monastery, Germany, in the high-quality look (hq.py, parts.py), laid out in metres: the Cistercian
# abbey founded in 1147, the most complete medieval monastery north of the Alps, in its yellow-grey sandstone
# under steep red-brown tiles. The Romanesque church: the nave with its small clerestory windows, the aisles
# under lean-tos, the transept and its gables, the square chancel, the slender ridge turret over the crossing
# with its louvres, slate spire and gilt finial; the west front's great pointed window over the Paradise, the
# vaulted porch before it, its three bays of round arches over twin openings and roundels between buttresses
# under its lean-to roof; the row of Gothic chapels on the south side. The cloister on the church's north
# side, its walks lit by pointed tracery windows between buttresses under one ring of lean-to roofs round the
# garth, and in the garth the nine-sided fountain house on the north walk with its tracery, its half-timbered
# upper storey and tall roof. The ranges round it: the east range of the chapter house and dormitory, the
# north range with the kitchen's chimney, the monks' refectory reaching north with its buttresses, tall
# windows and gable, the lay brothers' range on the west with its two storeys of windows. The outer court
# before the church with its cobbles, its fountain, lime trees and a half-timbered building; the orchard,
# lawns, trees round about, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P maulbronn.py -- maulbronn-1024.png 1024 maulbronn.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(157886)
PL = Plan(0.0249, origin=(-10.0, 20.0))
S = PL.S

M['mbStone'] = cavity(material('mbStone', '#d6c39b', 0.75, vary='#c7b28a', vary_scale=22, bump=0.24, bump_scale=240), 0.02, 0.5)
M['mbShade'] = cavity(material('mbShade', '#bea983', 0.8, vary='#ae9975', vary_scale=22, bump=0.24, bump_scale=240), 0.02, 0.5)
M['mbTrim'] = material('mbTrim', '#e6d7b6', 0.65, vary='#d8c8a6', vary_scale=20, bump=0.15, bump_scale=240)
M['mbTile'] = banded(material('mbTile', '#93503a', 0.8, vary='#7f4532', vary_scale=16, bump=0.2, bump_scale=200), 'Z', 64.0, 0.3)
M['mbSlate'] = banded(material('mbSlate', '#4e5662', 0.55, vary='#434a55', vary_scale=14, bump=0.15, bump_scale=200), 'Z', 70.0, 0.3)
M['mbDark'] = material('mbDark', '#3a332e', 0.8, vary='#2f2a26', vary_scale=30)
M['mbDoor'] = material('mbDoor', '#5b4030', 0.7, vary='#4d3626', vary_scale=40)
M['mbGlass'] = material('mbGlass', '#2f3a4c', 0.3, vary='#3a4458', vary_scale=8)
M['mbPlaster'] = material('mbPlaster', '#efe8da', 0.85, vary='#e5ddcc', vary_scale=20, bump=0.1, bump_scale=200)
M['mbTimber'] = material('mbTimber', '#4e3526', 0.8, vary='#422c1f', vary_scale=30)
M['mbCobble'] = material('mbCobble', '#a69c8c', 0.9, vary='#968c7c', vary_scale=60, bump=0.35, bump_scale=420)
M['mbGravel'] = material('mbGravel', '#d6c9ac', 0.95, vary='#c8ba9c', vary_scale=40, bump=0.3, bump_scale=380)
M['mbLawn'] = material('mbLawn', '#76a14a', 0.95, vary='#85ad54', vary_scale=14, bump=0.3, bump_scale=200)
M['mbGarth'] = material('mbGarth', '#80ae50', 0.95, vary='#8db95b', vary_scale=18, bump=0.3, bump_scale=220)
M['mbLeaf'] = material('mbLeaf', '#4d7d38', 0.85, vary='#5d8c42', vary_scale=16, bump=0.45, bump_scale=120)
M['mbLeaf2'] = material('mbLeaf2', '#628d3e', 0.85, vary='#729a48', vary_scale=16, bump=0.45, bump_scale=120)

XW, XT0, XT1, XC = -35.0, 18.0, 28.0, 38.0     # the west front, the transept, the chancel's east end
YN, YA, YT = 5.0, 10.0, 16.0                   # the nave's, the aisles' and the transept's half widths
ZA, ZAR, ZN, ZR = 8.0, 12.5, 17.0, 26.0
PX = -42.0                                     # the Paradise's west face
GX0, GY0, GX1, GY1 = -23.5, 14.5, 13.5, 43.5   # the garth
CX0, CY1 = -28.0, 48.0                         # the cloister's outer west and north lines
BHX, BHY, BHR = -8.0, 39.5, 4.6                # the fountain house


# ------------------------------------------------------------------ the ground: the outer court, walks, lawns
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if GX0 < X < GX1 and GY0 < Y < GY1:
        return 4
    if X < -38.0 and -14.0 < Y < 60.0:                                            # the outer court
        return 1
    if (-46.0 < X < -38.0 and -20.0 < Y < -14.0) or (-38.0 < X < 40.0 and -21.0 < Y < -17.5) or (-30.0 < X < -12.0 and 60.0 < Y < 63.0) or \
            (-44.0 < X < -40.0 and 56.0 < Y < 80.0) or (30.0 < X < 34.0 and -17.5 < Y < 62.0):
        return 2
    return 0


land = ground_tile(lambda x, y: 0.0, [M['mbLawn'], M['mbCobble'], M['mbGravel'], M['mbLawn'], M['mbGarth']], pick, rings=340, segs=1000, side=0)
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


def fachwerk(x0, y0, x1, y1, z0, z1, nx, ny, step=1.6):
    """Timber framing on a plastered face from (x0, y0) to (x1, y1), z0 to z1: its sill and head rails,
    posts, and a brace in each end panel."""
    length = math.hypot(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    n = max(2, round(length / step))
    w = length / n
    for zz in (z0, z1 - 0.25):
        K.relief('timber', cx, cy, nx, ny, -0.1, 0.1, [(-length / 2, zz), (length / 2, zz), (length / 2, zz + 0.25), (-length / 2, zz + 0.25)])
    for k in range(n + 1):
        u = -length / 2 + w * k
        K.relief('timber', cx, cy, nx, ny, -0.1, 0.12, [(u - 0.12, z0), (u + 0.12, z0), (u + 0.12, z1), (u - 0.12, z1)])
    for u0, sgn in ((-length / 2, 1.0), (length / 2, -1.0)):
        K.relief('timber', cx, cy, nx, ny, -0.1, 0.11, [(u0, z0 + 0.25), (u0 + sgn * 0.32, z0 + 0.25), (u0 + sgn * w, z1 - 0.25), (u0 + sgn * (w - 0.32), z1 - 0.25)])
    return n, w


# ------------------------------------------------------------------ the church
K.box('stone', XW, -YA, XT0, YA, -0.2, ZA)                                       # the aisles
K.box('stone', XW, -YN, XT0, YN, -0.2, ZN)                                       # the nave
K.box('stone', XT0, -YT, XT1, YT, -0.2, ZN)                                      # the transept
K.box('stone', XT1, -YN, XC, YN, -0.2, 14.0)                                     # the chancel
K.prism_x('tile', XW, XT0, [(-YA - 0.5, ZA - 0.1), (-YN, ZAR), (-YN, ZAR - 0.42), (-YA - 0.5, ZA - 0.5)])
K.prism_x('tile', XW, XT0, [(YA + 0.5, ZA - 0.1), (YN, ZAR), (YN, ZAR - 0.42), (YA + 0.5, ZA - 0.5)])
K.prism_x('stone', XW, XW + 1.0, [(-YN, ZN), (YN, ZN), (0.0, ZR - 0.4)])
chevron_x('tile', XW - 0.3, (XT0 + XT1) / 2, -YN, YN, ZN - 0.3, ZR - 0.1)
for y0, y1 in ((-YT, -YT + 1.0), (YT - 1.0, YT)):
    K.prism_y('stone', y0, y1, [(XT0, ZN), (XT1, ZN), ((XT0 + XT1) / 2, ZR - 0.4)])
chevron_y('tile', -YT - 0.3, YT + 0.3, XT0, XT1, ZN - 0.3, ZR - 0.1)
K.prism_x('stone', XC - 1.0, XC, [(-YN, 14.0), (YN, 14.0), (0.0, 22.0)])
chevron_x('tile', (XT0 + XT1) / 2 + 2.0, XC + 0.3, -YN, YN, 13.7, 22.3)
K.string_course('trim', [(XW, -YN), (XT0, -YN), (XT0, YN), (XW, YN)], ZN - 0.3, out=0.25, h=0.35)
for k in range(10):                                                               # the clerestory
    x = XW + 2.65 + 5.3 * k
    for s in (-1.0, 1.0):
        round_window(x, s * YN, 13.6, 0.9, 2.2, 0.0, s)
for s in (-1.0, 1.0):                                                             # the transept's ends and the chancel
    round_window(XT0 + 3.0, s * YT, 4.0, 1.2, 3.6, 0.0, s)
    round_window(XT1 - 3.0, s * YT, 4.0, 1.2, 3.6, 0.0, s)
    round_window((XT0 + XT1) / 2, s * YT, 10.5, 1.3, 3.8, 0.0, s)
    round_window(XT1 + 5.0, s * YN, 7.0, 1.2, 3.6, 0.0, s)
    for x in (XT0, XT1):
        K.buttress(x + (0.7 if x == XT0 else -0.7), s * YT, 0.0, s, 1.4, 1.2, 12.0, steps=2)
for y in (-2.4, 0.0, 2.4):
    round_window(XC, y, 4.0, 1.1, 4.0, 1.0, 0.0)
round_window(XC, 0.0, 10.0, 1.4, 4.4, 1.0, 0.0)
for x in (XW + 9.0, XW + 18.0, XW + 27.0, XW + 36.0, XW + 45.0):                  # the Gothic chapels on the south side
    K.box('stone', x - 4.3, -YA - 5.0, x + 4.3, -YA, -0.2, 8.6)
    K.prism_y('tile', -YA - 5.3, -YA + 0.5, [(x - 4.8, 8.4), (x, 12.1), (x + 4.8, 8.4)])
    K.gothic_window(x, -YA - 5.0, 2.4, 2.4, 5.0, 0.0, -1.0, lights=2, frame='trim', glass='glass')
    K.buttress(x + 4.3, -YA - 5.0, 0.0, -1.0, 0.9, 1.0, 8.0, steps=2)
# the ridge turret over the crossing
TX = (XT0 + XT1) / 2
base = PL.p(TX, 0.0, ZR - 2.0)
lathe('turretShaft', M['mbStone'], [(1.5 * S, 0.0), (1.5 * S, 7.8 * S), (0.0, 7.8 * S)], base, segs=8)
lathe('turretBand', M['mbTrim'], [(1.5 * S, 7.6 * S), (1.75 * S, 7.8 * S), (1.75 * S, 8.2 * S), (0.0, 8.2 * S)], base, segs=8)
for k in range(8):
    a = math.radians(22.5 + 45.0 * k)
    K.opening('dark', TX + 1.4 * math.cos(a), 1.4 * math.sin(a), ZR + 1.6, 0.7, 2.6, math.cos(a), math.sin(a), 'round', 0.3)
K.spire(TX, 0.0, ZR + 6.2, 1.85, 10.5, M['mbSlate'], sides=8, finial='ball', finial_mat=M['gold'], name='turretSpire')

# the west front: the great window over the Paradise, buttresses, the oculus in the gable
K.gothic_window(XW, 0.0, 13.4, 3.2, 7.6, -1.0, 0.0, lights=3, frame='trim', glass='glass')
K.opening('trim', XW, 0.0, 22.2, 1.4, 1.4, -1.0, 0.0, 'round', 0.3)
K.opening('glass', XW, 0.0, 22.4, 1.0, 1.0, -1.0, 0.0, 'round', 0.38)
for y in (-YN, YN):
    K.buttress(XW, y, -1.0, 0.0, 1.4, 1.2, 17.0, steps=2, z0=11.0)

# the Paradise: the vaulted porch before the west front
K.box('stone', PX, -10.5, XW, 10.5, -0.2, 8.5)
for y0, y1 in ((-10.5, -10.0), (10.0, 10.5)):
    K.prism_y('stone', y0, y1, [(PX, 8.5), (XW, 8.5), (XW, 12.4)])
K.prism_y('tile', -11.0, 11.0, [(PX - 0.6, 8.3), (XW, 12.6), (XW, 12.15), (PX - 0.6, 7.85)])
K.relief('trim', PX, 0.0, -1.0, 0.0, -0.1, 0.25, [(-10.5, 7.7), (10.5, 7.7), (10.5, 8.1), (-10.5, 8.1)])
for k, y in enumerate((-7.0, 0.0, 7.0)):
    K.relief('trim', PX, y, -1.0, 0.0, -0.1, 0.22, [(u, 0.5 + z) for u, z in K.arch_band(5.5, 6.9, 4.9, 6.6, 'round')])
    K.opening('shade', PX, y, 0.5, 4.9, 6.6, -1.0, 0.0, 'round', 0.12)
    if k == 1:
        K.opening('dark', PX, y, 0.0, 2.6, 4.6, -1.0, 0.0, 'round', 0.3)
        K.opening('trim', PX, y, 4.75, 1.5, 1.5, -1.0, 0.0, 'round', 0.26)
        K.opening('dark', PX, y, 4.95, 1.1, 1.1, -1.0, 0.0, 'round', 0.32)
    else:
        for s in (-1.0, 1.0):
            K.opening('dark', PX, y + s * 1.05, 1.0, 1.55, 3.2, -1.0, 0.0, 'round', 0.3)
        K.opening('trim', PX, y, 1.0, 0.36, 2.4, -1.0, 0.0, 'rect', 0.4)
        K.opening('trim', PX, y, 3.3, 0.6, 0.22, -1.0, 0.0, 'rect', 0.42)
        K.opening('trim', PX, y, 4.6, 1.5, 1.5, -1.0, 0.0, 'round', 0.26)
        K.opening('dark', PX, y, 4.8, 1.1, 1.1, -1.0, 0.0, 'round', 0.32)
for y in (-10.2, -3.5, 3.5, 10.2):
    K.buttress(PX, y, -1.0, 0.0, 0.9, 1.0, 7.6, steps=2)


# ------------------------------------------------------------------ the cloister and its fountain house
K.box('stone', GX0 - 0.9, GY0 - 0.9, GX1 + 0.9, GY0, -0.2, 5.0)                  # the walls of the walks on the garth
K.box('stone', GX0 - 0.9, GY1, GX1 + 0.9, GY1 + 0.9, -0.2, 5.0)
K.box('stone', GX0 - 0.9, GY0, GX0, GY1, -0.2, 5.0)
K.box('stone', GX1, GY0, GX1 + 0.9, GY1, -0.2, 5.0)


def walk(x0, y0, x1, y1, n, skip=False):
    """A walk's wall on the garth's edge from (x0, y0) to (x1, y1), the garth to its right: n bays of
    pointed tracery windows between buttresses, a sill and a coping."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    w = length / n
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    K.relief('trim', cx, cy, nx, ny, -0.1, 0.18, [(-length / 2, 0.55), (length / 2, 0.55), (length / 2, 0.8), (-length / 2, 0.8)])
    K.relief('trim', cx, cy, nx, ny, -0.1, 0.22, [(-length / 2, 4.7), (length / 2, 4.7), (length / 2, 5.0), (-length / 2, 5.0)])
    for k in range(n):
        bx, by = x0 + ux * w * (k + 0.5), y0 + uy * w * (k + 0.5)
        if skip and math.hypot(bx - BHX, by - BHY) < BHR + 1.5:
            continue
        K.gothic_window(bx, by, 1.1, 2.4, 3.0, nx, ny, lights=2, frame='trim', glass='dark')
    for k in range(1, n):
        K.side_prism('stone', x0 + ux * w * k, y0 + uy * w * k, nx, ny, 0.7, [(-0.3, -0.2), (0.75, -0.2), (0.75, 3.6), (0.2, 4.6), (-0.3, 4.6)])


walk(GX1, GY0, GX0, GY0, 8)
walk(GX0, GY1, GX1, GY1, 8, skip=True)
walk(GX0, GY0, GX0, GY1, 6)
walk(GX1, GY1, GX1, GY0, 6)
bm = K.bm('tile')                                                                 # the walks' roofs, one ring round the garth
inner = [(GX0 + 0.5, GY0 + 0.5), (GX1 - 0.5, GY0 + 0.5), (GX1 - 0.5, GY1 - 0.5), (GX0 + 0.5, GY1 - 0.5)]
outer = [(CX0, YA), (XT0, YA), (XT0, CY1), (CX0, CY1)]
it = [bm.verts.new(PL.p(x, y, 4.9)) for x, y in inner]
ot = [bm.verts.new(PL.p(x, y, 7.6)) for x, y in outer]
ib = [bm.verts.new(PL.p(x, y, 4.6)) for x, y in inner]
ob = [bm.verts.new(PL.p(x, y, 7.3)) for x, y in outer]
for k in range(4):
    j = (k + 1) % 4
    bm.faces.new((ot[k], ot[j], it[j], it[k]))
    bm.faces.new((ob[k], ib[k], ib[j], ob[j]))
    bm.faces.new((it[k], it[j], ib[j], ib[k]))
    bm.faces.new((ot[k], ob[k], ob[j], ot[j]))

# the fountain house: nine sides of stone and tracery, a half-timbered storey, its tall roof
base = PL.p(BHX, BHY, -0.2)
lathe('fountainHouse', M['mbStone'], [(BHR * S, 0.0), (BHR * S, 6.7 * S), (0.0, 6.7 * S)], base, segs=9)
lathe('fountainCornice', M['mbTrim'], [(BHR * S, 6.2 * S), ((BHR + 0.3) * S, 6.4 * S), ((BHR + 0.3) * S, 6.9 * S), (0.0, 6.9 * S)], base, segs=9)
lathe('fountainStorey', M['mbPlaster'], [(4.4 * S, 6.9 * S), (4.4 * S, 9.9 * S), (0.0, 9.9 * S)], base, segs=9)
lathe('fountainRoof', M['mbTile'], [(5.0 * S, 9.7 * S), (0.0, 19.0 * S)], base, segs=9)
lathe('fountainFinial', M['gold'], [(0.0, 0.0), (0.35 * S, 0.2 * S), (0.35 * S, 0.6 * S), (0.0, 0.85 * S), (0.06 * S, 0.85 * S), (0.06 * S, 1.9 * S), (0.0, 2.0 * S)],
      PL.p(BHX, BHY, 18.7), segs=10)
inr = BHR * math.cos(math.pi / 9)
for k in range(9):
    a0, a1 = 2 * math.pi * k / 9, 2 * math.pi * (k + 1) / 9
    am = (a0 + a1) / 2
    c, s_ = math.cos(am), math.sin(am)
    if math.sin(am) > 0.75:                                                       # the side on the north walk
        continue
    K.gothic_window(BHX + inr * c, BHY + inr * s_, 1.3, 1.6, 3.4, c, s_, lights=2, frame='trim', glass='dark')
    K.buttress(BHX + BHR * math.cos(a0), BHY + BHR * math.sin(a0), math.cos(a0), math.sin(a0), 0.55, 0.8, 6.0, steps=2)
    fachwerk(BHX + 4.4 * math.cos(a0), BHY + 4.4 * math.sin(a0), BHX + 4.4 * math.cos(a1), BHY + 4.4 * math.sin(a1), 7.0, 9.8, c, s_, step=1.5)


# ------------------------------------------------------------------ the ranges round the cloister
def range_block(x0, y0, x1, y1, h, ridge, along_y, ends=()):
    """A range: its walls, a string course, a gabled roof (along y or x) and stone gables at the ends named."""
    K.box('stone', x0, y0, x1, y1, -0.2, h)
    K.string_course('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h * 0.45, out=0.2, h=0.3)
    if along_y:
        chevron_y('tile', y0 - (0.6 if 'S' in ends else 0.0), y1 + (0.6 if 'N' in ends else 0.0), x0, x1, h - 0.3, ridge)
        for e, ya, yb in (('S', y0, y0 + 1.0), ('N', y1 - 1.0, y1)):
            if e in ends:
                K.prism_y('stone', ya, yb, [(x0, h - 0.3), (x1, h - 0.3), ((x0 + x1) / 2, ridge - 0.1)])
    else:
        chevron_x('tile', x0 - (0.6 if 'W' in ends else 5.0), x1 + (0.6 if 'E' in ends else 6.0), y0, y1, h - 0.3, ridge)
        for e, xa, xb in (('W', x0, x0 + 1.0), ('E', x1 - 1.0, x1)):
            if e in ends:
                K.prism_x('stone', xa, xb, [(y0, h - 0.3), (y1, h - 0.3), ((y0 + y1) / 2, ridge - 0.1)])


range_block(XT0, YT, 30.0, 60.0, 12.0, 21.5, True, ends='N')                     # the east range: chapter house and dormitory
for k in range(10):
    y = YT + 2.5 + 4.2 * k
    K.window(XT0, y, 8.6, 0.8, 1.4, -1.0, 0.0, frame='trim', glass='glass', depth=0.3)
    K.gothic_window(30.0, y, 2.0, 1.6, 3.6, 1.0, 0.0, lights=2, frame='trim', glass='glass')
for x in (21.0, 27.0):
    round_window(x, 60.0, 2.2, 1.2, 2.8, 0.0, 1.0)
    K.window(x, 60.0, 7.8, 0.9, 1.5, 0.0, 1.0, frame='trim', glass='glass', depth=0.3)
K.window(24.0, 60.0, 14.0, 0.8, 1.3, 0.0, 1.0, frame='trim', glass='glass', depth=0.3)
for x in (XT0 + 0.6, 29.4):
    K.buttress(x, 60.0, 0.0, 1.0, 1.2, 1.2, 11.0, steps=2)

range_block(CX0, CY1, XT0, 56.0, 10.0, 17.0, False)                              # the north range with the kitchen
for x in (-25.0, -20.5, -16.0, 6.0, 10.5, 15.0):
    round_window(x, 56.0, 1.8, 1.0, 2.6, 0.0, 1.0)
    K.window(x, 56.0, 6.4, 0.9, 1.4, 0.0, 1.0, frame='trim', glass='glass', depth=0.3)
K.chimney(-18.0, 52.0, 13.0, 7.5, w=1.6, role='stone', cap='trim')

range_block(-12.0, CY1, 2.0, 72.0, 13.0, 24.5, True, ends='NS')                   # the monks' refectory
for y in (52.5, 57.5, 62.5, 67.5):
    for x, nx in ((-12.0, -1.0), (2.0, 1.0)):
        K.buttress(x, y, nx, 0.0, 1.0, 1.4, 11.5, steps=2)
for y in (55.0, 60.0, 65.0, 70.0):
    for x, nx in ((-12.0, -1.0), (2.0, 1.0)):
        K.gothic_window(x, y, 3.0, 2.0, 7.0, nx, 0.0, lights=2, frame='trim', glass='glass')
K.gothic_window(-5.0, 72.0, 3.0, 3.6, 8.0, 0.0, 1.0, lights=3, frame='trim', glass='glass')
K.opening('trim', -5.0, 72.0, 15.6, 1.7, 1.7, 0.0, 1.0, 'round', 0.3)
K.opening('glass', -5.0, 72.0, 15.85, 1.2, 1.2, 0.0, 1.0, 'round', 0.38)
for x in (-11.4, 1.4):
    K.buttress(x, 72.0, 0.0, 1.0, 1.2, 1.4, 12.0, steps=2)

range_block(-38.0, YA, CX0, 68.0, 12.0, 21.5, True, ends='NS')                    # the lay brothers' range
for k in range(11):
    y = 14.0 + 5.0 * k
    round_window(-38.0, y, 2.0, 1.1, 2.6, -1.0, 0.0)
    K.window(-38.0, y, 7.4, 0.9, 1.5, -1.0, 0.0, frame='trim', glass='glass', depth=0.3)
    if k:
        K.buttress(-38.0, y - 2.5, -1.0, 0.0, 0.9, 1.0, 5.0, steps=1)
K.portal(-38.0, 26.5, 0.0, 2.2, 3.4, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='shade', door='door')
for x in (-35.5, -30.5):
    round_window(x, 68.0, 2.0, 1.1, 2.6, 0.0, 1.0)
    K.window(x, 68.0, 7.4, 0.9, 1.5, 0.0, 1.0, frame='trim', glass='glass', depth=0.3)
K.window(-33.0, 68.0, 14.0, 0.8, 1.3, 0.0, 1.0, frame='trim', glass='glass', depth=0.3)


# ------------------------------------------------------------------ the outer court
FX0, FY0, FX1, FY1 = -63.0, 26.0, -53.0, 38.0                                     # a half-timbered building of the court
K.box('stone', FX0, FY0, FX1, FY1, -0.2, 3.4)
K.box('plaster', FX0, FY0, FX1, FY1, 3.4, 9.8)
chevron_y('tile', FY0 - 0.6, FY1 + 0.6, FX0, FX1, 9.5, 18.5)
K.prism_y('plaster', FY1 - 0.3, FY1, [(FX0, 9.8), (FX1, 9.8), ((FX0 + FX1) / 2, 18.4)])
for z0, z1 in ((3.4, 6.6), (6.6, 9.8)):
    n, w = fachwerk(FX0, FY1, FX1, FY1, z0, z1, 0.0, 1.0)
    for k in range(n):
        if k % 2:
            K.window(FX0 + w * (k + 0.5), FY1, z0 + 0.9, 0.9, 1.4, 0.0, 1.0, frame='trim', glass='glass', depth=0.3)
    n, w = fachwerk(FX0, FY0, FX0, FY1, z0, z1, -1.0, 0.0)
    for k in range(n):
        if k % 2:
            K.window(FX0, FY0 + w * (k + 0.5), z0 + 0.9, 0.9, 1.4, -1.0, 0.0, frame='trim', glass='glass', depth=0.3)
fachwerk(FX0 + 2.8, FY1, FX1 - 2.8, FY1, 9.8, 12.6, 0.0, 1.0)
K.window((FX0 + FX1) / 2, FY1, 10.6, 0.9, 1.4, 0.0, 1.0, frame='trim', glass='glass', depth=0.3)
for y in (FY0 + 3.0, FY1 - 3.0):
    K.opening('door', FX0, y, 0.0, 1.4, 2.6, -1.0, 0.0, 'round', 0.3)
    round_window(FX0, y + 1.6 if y < 30 else y - 1.6, 1.0, 0.8, 1.6, -1.0, 0.0)
c = PL.p(-52.0, 12.0, 0.0)                                                         # the court's fountain
lathe('courtBasin', M['mbTrim'], [(3.0 * S, 0.0), (3.0 * S, 0.8 * S), (2.7 * S, 0.8 * S), (2.7 * S, 0.3 * S), (0.0, 0.3 * S)], c, segs=8)
cylinder('courtWater', M['water'], 2.75 * S, 0.65 * S, c, segs=8)
lathe('courtColumn', M['mbTrim'], [(0.5 * S, 0.0), (0.35 * S, 0.4 * S), (0.3 * S, 3.0 * S), (0.55 * S, 3.3 * S), (0.55 * S, 3.6 * S), (0.0, 3.6 * S)], c, segs=12)
K.blob('trim', -52.0, 12.0, 4.3, 0.5, 1.6)
for k, (x, y, h) in enumerate(((-50.0, -8.0, 13.0), (-58.0, -3.0, 12.0))):        # lime trees in the court
    c = PL.p(x, y, 0.0)
    tree(f'courtLime{k}', c.x, c.y, h=h * S, r=3.6 * S, mat='mbLeaf', z=c.z)

# the orchard to the north, and trees round the back
for k, (x, y) in enumerate(((-24.0, 66.0), (-18.0, 66.5), (-24.0, 71.5), (-18.0, 72.0), (-21.0, 75.5))):
    if PL.r(x, y) < PL.reach - 3.0:
        c = PL.p(x, y, 0.0)
        tree(f'fruit{k}', c.x, c.y, h=5.5 * S, r=2.2 * S, mat='mbLeaf2', z=c.z)
BUILDINGS = [(XW - 8.0, -YT - 6.0, XC + 2.0, YT + 1.0), (-40.0, YA, 32.0, 62.0), (-14.0, CY1, 4.0, 74.0), (FX0 - 1.0, FY0 - 1.0, FX1 + 1.0, FY1 + 1.0)]
k = 0
for ring_r, step in ((PL.reach - 5.0, 7.0), (PL.reach - 11.0, 8.0)):
    n = int(2 * math.pi * ring_r / step)
    for i in range(n):
        a = 2 * math.pi * i / n
        deg = math.degrees(a) % 360.0
        if 60.0 < deg < 215.0:                                                     # keep the front open
            continue
        x = PL.ox + ring_r * math.cos(a) + rng.uniform(-1.5, 1.5)
        y = PL.oy + ring_r * math.sin(a) + rng.uniform(-1.5, 1.5)
        if PL.r(x, y) > PL.reach - 4.2 or any(bx0 - 4.0 < x < bx1 + 4.0 and by0 - 4.0 < y < by1 + 4.0 for bx0, by0, bx1, by1 in BUILDINGS):
            continue
        c = PL.p(x, y, 0.0)
        if rng.random() < 0.25:
            fir(f'fir{k}', c.x, c.y, h=rng.uniform(11.0, 15.0) * S, r=rng.uniform(2.6, 3.2) * S, z=c.z)
        else:
            tree(f'tree{k}', c.x, c.y, h=rng.uniform(10.0, 14.0) * S, r=rng.uniform(3.2, 3.9) * S, mat=rng.choice(('mbLeaf', 'mbLeaf2')), z=c.z)
        k += 1

# ------------------------------------------------------------------ people
SPOTS = [(-45.0, 1.0), (-44.0, -5.0), (-48.0, 6.0), (-55.0, 18.0), (-47.0, 22.0), (-50.0, 34.0), (-44.0, 44.0), (-56.0, 2.0), (-42.0, -16.0),
         (-41.0, 64.0), (-42.0, 58.0), (-20.0, 61.5), (32.0, 30.0), (32.0, 10.0), (10.0, -19.0)]
K.people(SPOTS, PL.people_scale(), seed=1147)
K.build({'stone': M['mbStone'], 'shade': M['mbShade'], 'trim': M['mbTrim'], 'tile': M['mbTile'], 'dark': M['mbDark'], 'door': M['mbDoor'],
         'glass': M['mbGlass'], 'plaster': M['mbPlaster'], 'timber': M['mbTimber']})

# turned so the west front and the cloister's north side face the camera
R = Matrix.Rotation(math.radians(103.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('maulbronn')

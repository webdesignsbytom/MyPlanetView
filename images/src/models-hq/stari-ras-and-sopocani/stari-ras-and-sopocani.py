# Sopoćani monastery (Stari Ras and Sopoćani), Serbia, in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres: the Church of the Holy Trinity (1260s) in the Raška manner, its
# cream plastered walls and grey lead roofs: the tall nave under its gable, the narthex with its side
# chapels and the sanctuary's side rooms under lean-to roofs, the lateral choirs under their own gables,
# the dome on its square base and twelve-sided drum, the apse and the little side apses at the east end,
# little arched friezes under the eaves; the roofless ruin of King Dušan's exonarthex and bell tower at
# the west end; the low ruined walls of the old refectory and cells; the monastery's newer house with its
# red tiled roof; the stone wall round it all; trees round the outside, the lawn, a gravel path, people.
# Run: blender -b --factory-startup -P stari-ras-and-sopocani.py -- stari-ras-and-sopocani-1024.png 1024 stari-ras-and-sopocani.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(1265)
PL = Plan(0.052, origin=(-3.5, -0.5))
S = PL.S
M['spGrass'] = material('spGrass', '#77a04a', 0.9, vary='#6a9443', vary_scale=6, bump=0.3, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['spGrass']   # hq.py paints the rim as the ground meeting it
M['spWall'] = cavity(material('spWall', '#eee6d3', 0.85, vary='#e4dac4', vary_scale=15, bump=0.15, bump_scale=200), 0.04, 0.5)
M['spTrim'] = cavity(material('spTrim', '#d6caae', 0.8, vary='#cbbfa2', vary_scale=30, bump=0.2, bump_scale=200), 0.03, 0.5)
M['spRecess'] = material('spRecess', '#b9ad95', 0.9)
M['spShade'] = material('spShade', '#a99c84', 0.9)
M['spDark'] = material('spDark', '#3a322b', 0.95)
M['spDoor'] = material('spDoor', '#5b4331', 0.7)
M['spRuin'] = cavity(rubble('spRuin', '#c8b899', '#d9ccb2', 1.0, 0.55, S, vary='#d6c8aa', joint=0.05), 0.04, 0.5)
M['spLeadX'] = banded(material('spLeadX', '#9ea5a8', 0.5, vary='#929a9e', vary_scale=8, metallic=0.25), 'X', 1.0 / (0.7 * S), 0.3)
M['spLeadY'] = banded(material('spLeadY', '#9ea5a8', 0.5, vary='#929a9e', vary_scale=8, metallic=0.25), 'Y', 1.0 / (0.7 * S), 0.3)
M['spLead'] = material('spLead', '#a0a7aa', 0.45, vary='#939b9f', vary_scale=8, metallic=0.25)
M['spKonak'] = cavity(material('spKonak', '#f3efe6', 0.85, vary='#ebe6da', vary_scale=15), 0.04, 0.5)
M['spTile'] = cavity(banded(material('spTile', '#b0573a', 0.8, vary='#9c4c33', vary_scale=30, bump=0.5, bump_scale=300), 'Z', 1.0 / (0.4 * S), 0.6), 0.02, 0.45)
M['spGravel'] = material('spGravel', '#cfc6b3', 0.9, vary='#c0b6a2', vary_scale=60, bump=0.3, bump_scale=700)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

NW0, NE1, HN = -14.0, 10.0, 11.5                     # the nave: its west and east walls, the height of its eaves
DX = 1.0                                             # the dome's centre


def dome(name, mat, x, y, z, r, rise, segs=32):
    prof = [(r * math.cos(t * math.pi / 2) ** 0.8 * S, rise * math.sin(t * math.pi / 2) * S) for t in [k / 10 for k in range(10)]] + [(0.0, rise * S)]
    lathe(name, mat, prof, PL.p(x, y, z), segs=segs, smooth=True)


def cross(x, y, z, h=1.6):
    K.box('gold', x - 0.07, y - 0.07, x + 0.07, y + 0.07, z, z + h)
    K.box('gold', x - 0.07, y - 0.45, x + 0.07, y + 0.45, z + h * 0.62, z + h * 0.72)


def frame_window(x, y, z, w, h, nx, ny):
    K.window(x, y, z, w, h, nx, ny, shape='round', frame='trim', glass='dark', sill=False, hood=None, bars=False, depth=0.3)


# ------------------------------------------------------------------ the church: nave, narthex, choirs, sanctuary
K.box('wall', NW0, -4.5, NE1, 4.5, -0.2, HN)
K.plinth('trim', [(NW0, -4.5), (NE1, -4.5), (NE1, 4.5), (NW0, 4.5)], 0.8, 0.22)
K.prism_x('wall', NW0, NE1, [(-4.5, HN - 0.05), (4.5, HN - 0.05), (0.0, 14.45)])
K.prism_x('leadX', NW0 - 0.45, NE1 + 0.45, [(-5.0, HN - 0.25), (0.0, 14.7), (5.0, HN - 0.25), (5.0, HN + 0.15), (0.0, 15.1), (-5.0, HN + 0.15)])
for x0, x1 in ((NW0, -2.0), (4.0, NE1)):
    K.arch_frieze(x0, -4.5, x1, -4.5, HN - 0.2, max(2, round((x1 - x0) / 1.1)), 0.6, 'trim', 'recess')
    K.arch_frieze(x1, 4.5, x0, 4.5, HN - 0.2, max(2, round((x1 - x0) / 1.1)), 0.6, 'trim', 'recess')
for ny in (-1.0, 1.0):
    frame_window(-4.8, 4.5 * ny, 5.2, 0.9, 2.8, 0.0, ny)
K.window(NE1, 0.0, 11.9, 0.7, 1.2, 1.0, 0.0, shape='round', frame='trim', glass='dark', sill=False, bars=False)

for sy in (-1.0, 1.0):                               # the narthex's side chapels under lean-to roofs
    ya, yb = sorted((4.4 * sy, 9.0 * sy))
    K.box('wall', -14.0, ya, -8.0, yb, -0.2, 7.3)
    K.prism_x('wall', -14.0, -8.0, [(-9.0, 7.25), (-4.5, 7.25), (-4.5, 9.4)] if sy < 0 else [(4.5, 7.25), (9.0, 7.25), (4.5, 9.4)])
    K.prism_x('leadX', -14.4, -7.6, [(-9.4, 7.15), (-4.4, 9.6), (-4.4, 10.0), (-9.4, 7.55)] if sy < 0 else [(4.4, 9.6), (9.4, 7.15), (9.4, 7.55), (4.4, 10.0)])
    frame_window(-11.0, 9.0 * sy, 3.0, 0.8, 2.2, 0.0, sy)
    xa, xb = (-14.0, -8.0) if sy < 0 else (-8.0, -14.0)
    K.arch_frieze(xa, 9.0 * sy, xb, 9.0 * sy, 7.1, 5, 0.5, 'trim', 'recess')

    yc0, yc1 = sorted((4.4 * sy, 8.6 * sy))         # the lateral choirs under their own gables
    K.box('wall', -1.6, yc0, 3.6, yc1, -0.2, 9.0)
    yw0, yw1 = sorted((4.5 * sy, 8.6 * sy))
    K.prism_y('wall', yw0, yw1, [(-1.6, 8.95), (3.6, 8.95), (DX, 10.8)])
    yr0, yr1 = sorted((4.4 * sy, 9.05 * sy))
    K.prism_y('leadY', yr0, yr1, [(-2.05, 8.8), (DX, 11.1), (4.05, 8.8), (4.05, 9.2), (DX, 11.5), (-2.05, 9.2)])
    for x in (0.1, 1.9):
        frame_window(x, 8.6 * sy, 3.2, 0.8, 2.6, 0.0, sy)
    K.opening('dark', DX, 8.6 * sy, 9.2, 0.6, 0.8, 0.0, sy, 'round', 0.3)

    ys0, ys1 = sorted((4.4 * sy, 7.2 * sy))          # the sanctuary's side rooms and their little apses
    K.box('wall', 3.6, ys0, 9.0, ys1, -0.2, 7.5)
    K.prism_x('wall', 3.6, 9.0, [(-7.2, 7.45), (-4.5, 7.45), (-4.5, 8.8)] if sy < 0 else [(4.5, 7.45), (7.2, 7.45), (4.5, 8.8)])
    K.prism_x('leadX', 3.4, 9.2, [(-7.6, 7.35), (-4.4, 9.0), (-4.4, 9.4), (-7.6, 7.75)] if sy < 0 else [(4.4, 9.0), (7.6, 7.35), (7.6, 7.75), (4.4, 9.4)])
    frame_window(6.3, 7.2 * sy, 3.0, 0.7, 2.0, 0.0, sy)
    K.apse(9.0, 5.8 * sy, 1.2, 5.8, 1.1, 0.0, wall='wall', roof='lead', trim='trim', recess='recess', windows=(0,), window_w=0.4, window_h=1.4, plinth=0.6)

K.apse(NE1, 0.0, 3.3, 9.5, 2.2, 0.0, wall='wall', roof='lead', trim='trim', recess='recess', bays=3, frieze=2, windows=(0,), window_w=0.8, window_h=3.0)

# the dome: its square base, the twelve-sided drum with its windows and colonnettes, the lead dome
K.box('wall', DX - 2.8, -2.8, DX + 2.8, 2.8, 11.0, 15.4)
K.band('trim', [(DX - 2.8, -2.8), (DX + 2.8, -2.8), (DX + 2.8, 2.8), (DX - 2.8, 2.8)], 15.0, 15.4, 0.2)
RD, ZD0, ZD1 = 2.55, 15.3, 19.3
lathe('spDrum', M['spWall'], [(RD * S, 0.0), (RD * S, (ZD1 - ZD0) * S), (0.0, (ZD1 - ZD0) * S)], PL.p(DX, 0.0, ZD0), segs=12)
AP = RD * math.cos(math.pi / 12)
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    if k % 2 == 0:
        K.opening('dark', DX + AP * math.cos(a), AP * math.sin(a), 16.0, 0.5, 2.1, math.cos(a), math.sin(a), 'round', 0.3)
    else:
        K.opening('recess', DX + AP * math.cos(a), AP * math.sin(a), 16.0, 0.6, 2.1, math.cos(a), math.sin(a), 'round', 0.12)
    b = 2 * math.pi * k / 12
    K.relief('trim', DX + RD * math.cos(b), RD * math.sin(b), math.cos(b), math.sin(b), -0.2, 0.12, [(-0.16, ZD0 + 0.1), (0.16, ZD0 + 0.1), (0.16, ZD1 - 0.3), (-0.16, ZD1 - 0.3)])
lathe('spDrumCornice', M['spTrim'], [((RD + 0.3) * S, 0.0), ((RD + 0.3) * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(DX, 0.0, ZD1 - 0.2), segs=12)
dome('spDome', M['spLead'], DX, 0.0, ZD1 + 0.1, RD + 0.2, 1.9)
cross(DX, 0.0, ZD1 + 1.9)
cross(NE1 + 0.3, 0.0, 14.75, 1.2)

K.portal(NW0, 0.0, 0.0, 1.8, 3.2, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='shade', door='door', step=0.4)


# ------------------------------------------------------------------ the ruins: exonarthex and bell tower, refectory, cells
def ruin_wall(ax, ay, bx, by, th, hmin, hmax, seg=1.3, gaps=()):
    L = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    n = max(1, round(L / seg))
    h = rng.uniform(hmin, hmax)
    for k in range(n):
        if any(g0 < (k + 0.5) / n * L < g1 for g0, g1 in gaps):
            continue
        h = min(hmax, max(hmin, h + rng.uniform(-0.8, 0.8)))
        t = (k + 0.5) / n
        K.turned_box('ruin', ax + (bx - ax) * t, ay + (by - ay) * t, L / n + 0.04, th - 0.08 * (k % 2), -0.2, h, a)


ruin_wall(-22.0, -9.0, -14.1, -9.0, 1.0, 2.2, 5.0, gaps=((3.2, 5.0),))
ruin_wall(-14.1, 9.0, -22.0, 9.0, 1.0, 2.2, 5.0)
ruin_wall(-21.5, -8.5, -21.5, -2.9, 1.0, 2.6, 5.5)
ruin_wall(-21.5, 2.9, -21.5, 8.5, 1.0, 2.6, 5.5)
TX0, TX1, TY = -23.2, -17.6, 2.8                     # the bell tower, roofless
ruin_wall(TX0, -TY, TX1, -TY, 1.2, 8.8, 11.6, seg=1.1)
ruin_wall(TX1, TY, TX0, TY, 1.2, 8.8, 11.6, seg=1.1)
ruin_wall(TX0 + 0.6, -TY + 0.55, TX0 + 0.6, TY - 0.55, 1.2, 8.8, 11.6, seg=1.1)
ruin_wall(TX1 - 0.6, -TY + 0.55, TX1 - 0.6, TY - 0.55, 1.2, 8.0, 10.5, seg=1.1, gaps=((1.6, 3.0),))
K.opening('dark', TX0, 0.0, 0.0, 2.0, 3.6, -1.0, 0.0, 'round', 0.3)
K.opening('dark', (TX0 + TX1) / 2, -TY, 5.0, 0.9, 2.0, 0.0, -1.0, 'round', 0.3)
K.opening('dark', TX0, 0.0, 6.2, 0.9, 2.0, -1.0, 0.0, 'round', 0.3)

ruin_wall(-4.0, -18.0, 10.0, -18.0, 0.9, 0.4, 1.3, gaps=((6.0, 7.6),))       # the old refectory's footings
ruin_wall(10.0, -18.0, 10.0, -13.5, 0.9, 0.4, 1.3)
ruin_wall(10.0, -13.5, -4.0, -13.5, 0.9, 0.4, 1.3)
ruin_wall(-4.0, -13.5, -4.0, -18.0, 0.9, 0.4, 1.3)
ruin_wall(3.0, -17.6, 3.0, -13.9, 0.7, 0.3, 0.9)
ruin_wall(-18.0, 11.0, -9.0, 11.0, 0.8, 0.4, 1.4, gaps=((4.0, 5.4),))          # the cells
ruin_wall(-9.0, 11.0, -9.0, 14.5, 0.8, 0.4, 1.4)
ruin_wall(-9.0, 14.5, -18.0, 14.5, 0.8, 0.4, 1.4)
ruin_wall(-18.0, 14.5, -18.0, 11.0, 0.8, 0.4, 1.4)
ruin_wall(-13.5, 11.3, -13.5, 14.2, 0.6, 0.3, 1.0)

# ------------------------------------------------------------------ the monastery's house, the wall round it, the path
K.house(6.0, 10.5, 14.0, 14.5, 6.6, 'konak', roof='tile', trim='trim', front=(0.0, -1.0), roof_kind='hip', door='door', storey=3.0, glass='dark')

EX, EY, EA, EB = -3.5, -0.5, 26.0, 21.0              # the wall round the monastery, an ellipse with its gate to the south
NSEG = 84
gate = -math.pi / 2
for k in range(NSEG):
    a0, a1 = 2 * math.pi * k / NSEG, 2 * math.pi * (k + 1) / NSEG
    am = (a0 + a1) / 2
    if abs(math.atan2(math.sin(am - gate), math.cos(am - gate))) < 0.075:
        continue
    p0 = (EX + EA * math.cos(a0), EY + EB * math.sin(a0))
    p1 = (EX + EA * math.cos(a1), EY + EB * math.sin(a1))
    cx, cy, L, ang = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, math.hypot(p1[0] - p0[0], p1[1] - p0[1]), math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    K.turned_box('ruin', cx, cy, L + 0.06, 0.7, -0.2, 1.9, ang)
    K.turned_box('trim', cx, cy, L + 0.1, 0.9, 1.85, 2.1, ang)
for sx in (-1.0, 1.0):
    gx, gy = EX + sx * EA * math.sin(0.075), EY - EB * math.cos(0.075)
    K.box('ruin', gx - 0.7, gy - 0.7, gx + 0.7, gy + 0.7, -0.2, 2.8)
    K.box('trim', gx - 0.85, gy - 0.85, gx + 0.85, gy + 0.85, 2.75, 3.0)
GY = EY - EB
slab('spPath', M['spGravel'], [PL.xy(x, y) for x, y in ((EX - 1.2, GY - 6.0), (EX + 1.2, GY - 6.0), (-15.3, -9.2), (-17.7, -10.8))], G - 0.002, G + 0.0015, margin=0.006, ground=False)

# ------------------------------------------------------------------ trees and people
def keep_clear(x, y, r):
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S
    e = ((xm - EX) / (EA + 1.5 + m)) ** 2 + ((ym - EY) / (EB + 1.5 + m)) ** 2
    return e < 1.0 or (abs(xm - EX) < 7.0 + m and ym < EY - EB + 2.0)


wood(area=None, kind='mixed', size=0.075, cap=90, seed=31, avoid=keep_clear, gaps=0.25, density=1.2)
wood(area=(PL.xy(18.0, -7.5)[0], PL.xy(18.0, -7.5)[1], 3.5 * S), kind='broadleaf', size=0.085, cap=4, seed=33)
wood(area=(PL.xy(-24.0, -12.5)[0], PL.xy(-24.0, -12.5)[1], 2.5 * S), kind='broadleaf', size=0.08, cap=3, seed=34)
K.people([(-6.0, -17.0), (-9.5, -14.0), (-12.5, -12.0), (-17.0, -6.0), (-19.0, 0.5), (2.0, -11.0), (12.0, -10.0), (6.0, 9.0), (-3.0, -24.5)],
         PL.people_scale(exaggerate=1.5), seed=1265)

K.build({'wall': M['spWall'], 'trim': M['spTrim'], 'recess': M['spRecess'], 'shade': M['spShade'], 'dark': M['spDark'], 'door': M['spDoor'],
         'ruin': M['spRuin'], 'leadX': M['spLeadX'], 'leadY': M['spLeadY'], 'lead': M['spLead'], 'konak': M['spKonak'], 'tile': M['spTile'],
         'gold': M['gold']})

R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('stari-ras-and-sopocani')

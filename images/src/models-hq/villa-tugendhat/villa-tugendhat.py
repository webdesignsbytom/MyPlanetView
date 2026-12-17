# Villa Tugendhat in the high-quality look (hq.py), laid out in metres: Mies van der Rohe's villa in
# Brno, built into its slope; the white upper storey at the street's level with its band of windows
# under the thin overhanging roof plate, the garage wing beside it and the passage between them, the
# milk-glass wall curving round the stair on the street side; below, facing the garden, the long
# living room glazed from end to end in great panes with thin chrome frames, the conservatory at its
# end; the travertine terrace over it with its steel railing and the broad stair down to the garden;
# the pergola on the terrace, the roof plate's edge; the sloping lawn with its stepping
# stones, flower beds and bench, the old trees and shrubs, and people.
# Run: blender -b --factory-startup -P villa-tugendhat.py -- villa-tugendhat-1024.png 1024 villa-tugendhat.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1930)
M['vtWhite'] = material('vtWhite', '#f3f1eb', 0.7, vary='#e9e6de', vary_scale=14, bump=0.03)
M['vtTravertine'] = masonry('vtTravertine', '#e4d8bf', '#cfc2a6', scale=220.0, vary='#dbcfb4')
M['vtGlass'] = material('vtGlass', '#6f8ea3', 0.06, vary='#5f7f96', vary_scale=6, coat=0.7)
M['vtMilk'] = material('vtMilk', '#e9eef0', 0.25, sss=0.05)
M['vtChrome'] = material('vtChrome', '#c9ccd0', 0.18, metallic=0.9)
M['vtLawn'] = material('vtLawn', '#6db745', 0.85, vary='#7cc354', vary_scale=10, bump=0.2, bump_scale=300)

PL = Plan(0.055, origin=(0.0, 2.0))
UP = 4.6                                                                                  # the street's level over the garden's


def ground(x, y):
    """The slope: the garden's lawn at the foot, the street's level behind the villa, brought down at the base's edge."""
    rise = UP * sst(-2.0, 12.0, y)
    return rise * sst(PL.reach, PL.reach - 4.5, PL.r(x, y))


BEFORE = set(bpy.data.objects)
land = terrain('slope', lambda x, y: ground(x / PL.S, y / PL.S + PL.oy) * PL.S, [M['vtLawn']], lambda z, nz, x, y: 0, rings=120, segs=360)
WHITE, TRAV, CHROME, GLASS = (bmesh.new() for _ in range(4))
BANDS = []

# ------------------------------------------------------------------ the living storey facing the garden
LX0, LX1, LY0, LY1 = -16.0, 12.0, -4.0, 10.0
PL.box(WHITE, LX0, LY0 + 0.3, LX0 + 4.0, LY1, -0.2, UP - 0.2)                             # its solid west end, under the floor slab
PL.box(WHITE, LX0 + 4.0, LY0 + 0.8, LX1, LY1, -0.2, UP - 0.2)                             # the room behind the glass
PL.box(GLASS, LX0 + 4.0, LY0 + 0.3, LX1 - 3.0, LY0 + 0.4, 0.1, UP - 0.35)                # the great panes
for k in range(7):
    x = LX0 + 4.0 + (LX1 - 3.0 - LX0 - 4.0) * k / 6
    PL.box(CHROME, x - 0.07, LY0 + 0.22, x + 0.07, LY0 + 0.48, 0.1, UP - 0.35)
PL.box(CHROME, LX0 + 4.0, LY0 + 0.22, LX1 - 3.0, LY0 + 0.48, 0.0, 0.14)
PL.box(GLASS, LX1 - 3.0, LY0 + 0.3, LX1 - 0.1, LY0 + 0.4, 0.1, UP - 0.35)                # the conservatory, glazed round its corner
PL.box(GLASS, LX1 - 0.4, LY0 + 0.3, LX1 - 0.3, LY1 - 4.0, 0.1, UP - 0.35)
for x in (LX1 - 3.0, LX1 - 1.5, LX1 - 0.3):
    PL.box(CHROME, x - 0.07, LY0 + 0.22, x + 0.07, LY0 + 0.48, 0.1, UP - 0.35)
PL.box(WHITE, LX0 - 0.1, LY0, LX1 + 0.1, LY1, UP - 0.4, UP)                              # the floor slab over it
for k in range(5):                                                                        # the chromed cross columns inside
    x = LX0 + 6.5 + 4.5 * k
    PL.box(CHROME, x - 0.16, LY0 + 2.6, x + 0.16, LY0 + 2.7, 0.0, UP - 0.4)
    PL.box(CHROME, x - 0.05, LY0 + 2.49, x + 0.05, LY0 + 2.81, 0.0, UP - 0.4)

# ------------------------------------------------------------------ the terrace over it, its railing and stair
slab('terrace', M['vtTravertine'], [PL.xy(x, y) for x, y in ((LX0, LY0), (LX1, LY0), (LX1, 2.0), (5.0, 2.0), (5.0, 13.6), (1.0, 13.6), (1.0, 2.0), (LX0, 2.0))],
     PL.p(0, 0, UP - 0.05).z, PL.p(0, 0, UP + 0.12).z)
for x0, y0, x1, y1 in ((LX0 + 0.1, LY0 + 0.1, LX1 - 0.1, LY0 + 0.1), (LX0 + 0.1, LY0 + 0.1, LX0 + 0.1, 2.0)):
    bar(f'rail{x0:.0f}{y1:.0f}', M['vtChrome'], PL.p(x0, y0, UP + 1.1), PL.p(x1, y1, UP + 1.1), 0.06 * PL.S)
    n = int(math.hypot(x1 - x0, y1 - y0) / 1.8)
    for k in range(n + 1):
        t = k / n
        cylinder(f'post{x0:.0f}{y1:.0f}{k}', M['vtChrome'], 0.04 * PL.S, 1.0 * PL.S, PL.p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, UP + 0.1), segs=6)
SX0, SX1 = LX1 + 0.4, LX1 + 4.6                                                           # the broad stair down to the lawn
for k in range(14):
    y = 2.0 - 0.6 * (k + 1)
    PL.box(TRAV, SX0, y, SX1, 2.0, -0.2, UP + 0.1 - UP * (k + 1) / 15)
PL.box(TRAV, LX1, -6.6, SX0, 2.0, -0.2, 0.15)

# ------------------------------------------------------------------ the upper storey, the garage wing, the roof plate
UX0, UX1, UY0, UY1 = -16.0, 1.0, 1.5, 13.0
PL.box(WHITE, UX0, UY0, UX1, UY1, UP - 0.2, UP + 3.3)
PL.box(WHITE, 5.0, 4.0, 14.0, UY1, UP - 0.2, UP + 3.3)
PL.box(WHITE, UX0 - 0.6, UY0 - 0.6, 14.6, UY1 + 0.6, UP + 3.3, UP + 3.65)
for x0, x1 in ((UX0 + 0.8, -10.0), (-9.0, -3.0), (-2.0, UX1 - 0.8)):
    PL.opening(BANDS, (x0 + x1) / 2, UY0, UP + 0.9, x1 - x0, 1.9, 0.0, -1.0)
PL.opening(BANDS, UX0, (UY0 + UY1) / 2, UP + 0.9, 6.0, 1.9, -1.0, 0.0)
PL.opening(BANDS, 9.5, 4.0, UP + 0.9, 6.0, 1.6, 0.0, -1.0)
lathe('milkWall', M['vtMilk'], [(2.2 * PL.S, 0.0), (2.2 * PL.S, 3.3 * PL.S)], PL.p(3.0, UY1 - 1.6, UP - 0.1), segs=24)
cylinder('passageColumn', M['vtChrome'], 0.15 * PL.S, 3.3 * PL.S, PL.p(3.0, 2.5, UP), segs=8)
K = Kit(PL)
K.band('fascia', [(UX0 - 0.6, UY0 - 0.6), (14.6, UY0 - 0.6), (14.6, UY1 + 0.6), (UX0 - 0.6, UY1 + 0.6)], UP + 3.25, UP + 3.75, 0.08)   # the roof plate's edge
PX0, PX1, PY0, PY1 = 6.0, 11.6, -3.4, 1.2                                                 # the pergola on the terrace, its climbing plants
for x in (PX0, PX1):
    for y in (PY0, PY1):
        K.box('chrome', x - 0.06, y - 0.06, x + 0.06, y + 0.06, UP + 0.1, UP + 2.8)
for y in (PY0, PY1):
    K.box('chrome', PX0 - 0.2, y - 0.06, PX1 + 0.2, y + 0.06, UP + 2.8, UP + 2.92)
for k in range(8):
    x = PX0 + (PX1 - PX0) * k / 7
    K.box('chrome', x - 0.04, PY0 - 0.2, x + 0.04, PY1 + 0.2, UP + 2.92, UP + 3.0)
    K.blob('plant', x + rng.uniform(-0.3, 0.3), (PY0 + PY1) / 2 + rng.uniform(-1.6, 1.6), UP + 3.05, 0.7, 0.45)
for x in (PX0, PX1):
    for k in range(4):
        K.blob('plant', x, PY0 + 0.2, UP + 0.5 + 0.65 * k, 0.4, 1.2)
for k in range(9):                                                                         # stepping stones down the lawn from the stair
    x, y = 14.5 - 1.1 * k, -7.6 - 1.4 * k
    K.turned_box('trav', x, y, 1.3, 0.8, -0.05, 0.06, 0.6)
for k in range(30):                                                                        # flower beds along the front
    x = -14.5 + 25.0 * k / 29
    K.blob(rng.choice(('flowerRed', 'flowerYellow', 'flowerPink', 'plant')), x + rng.uniform(-0.3, 0.3), -5.2 + rng.uniform(-0.4, 0.4), 0.3, 0.42, 0.7)
BX, BY = -6.0, -13.0                                                                       # a bench on the lawn
K.box('wood', BX - 1.0, BY - 0.25, BX + 1.0, BY + 0.25, 0.42, 0.52)
K.box('wood', BX - 1.0, BY + 0.18, BX + 1.0, BY + 0.28, 0.52, 1.0)
for dx in (-0.85, 0.85):
    K.box('chrome', BX + dx - 0.06, BY - 0.2, BX + dx + 0.06, BY + 0.2, 0.0, 0.42)

# ------------------------------------------------------------------ the garden: old trees, shrubs, people
for x, y, h, r in ((-19.0, 8.0, 13.0, 4.2), (18.0, 13.0, 13.0, 4.2), (-6.0, 21.0, 12.0, 4.0), (20.0, -2.0, 10.0, 3.6)):
    if PL.r(x, y) < PL.reach - 5.0:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=h * PL.S, r=r * PL.S, mat=rng.choice(('leaf', 'leafDark')), z=PL.p(0, 0, ground(x, y)).z - 0.002)
SHRUBS = [(rng.uniform(-20.0, 20.0), rng.uniform(-20.0, -10.0)) for _ in range(9)]
blob_cloud('shrubs', M['leafDark'], [(PL.p(x, y, ground(x, y) + 0.6), 1.3 * PL.S, 0.7) for x, y in SHRUBS if PL.r(x, y) < PL.reach - 3.0])
SC = PL.people_scale()
for k, (x, y, z) in enumerate(((-6.0, -2.0, UP + 0.12), (-3.0, -1.5, UP + 0.12), (2.0, -13.0, 0.0), (-9.0, -11.0, 0.0), (9.0, -9.0, 0.0))):
    person(f'visitor{k}', *PL.xy(x, y), rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=PL.p(0, 0, z).z)

for bm, name, mat in ((WHITE, 'white', 'vtWhite'), (TRAV, 'travertine', 'vtTravertine'), (CHROME, 'chrome', 'vtChrome'), (GLASS, 'glass', 'vtGlass')):
    finish(name, bm, M[mat], smooth_sides=False)
glazed('windows', BANDS, M['vtChrome'], glass=M['vtGlass'], depth=0.25 * PL.S, bars=False)
K.build({'fascia': M['vtWhite'], 'chrome': M['vtChrome'], 'trav': M['vtTravertine'], 'plant': M['leafDark'], 'flowerRed': M['red'],
         'flowerYellow': M['yellow'], 'flowerPink': M['blossom'], 'wood': M['wood']})

R = Matrix.Rotation(math.radians(8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('villa-tugendhat')

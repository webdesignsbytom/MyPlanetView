# The Luis Barragán House and Studio, Tacubaya, Mexico City, in the high-quality look (hq.py, parts.py),
# laid out in metres and seen from its garden: the house of 1948 in rough white render, the living room's
# great cruciform window, set deep in the wall, its cross of mullions dividing four panes, the garden door
# and the windows with their thick wooden shutters, the wooden waterspouts at the parapet, the chimney; on
# the roof the terrace walled in rosa mexicano, burnt orange and white over its red tile floor, its low
# garden wall with the wooden railing; the studio beside it, its big window on the Patio de las Ollas
# with the clay pots, the workshop wing, the stair house and water tank on its roof. Round it the
# overgrown garden: the lawn, the terrace and stepping stones of black volcanic stone, the little
# fountain, tall ash trees and a jacaranda in bloom, ivy on the high walls, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P luis-barragan-house.py -- luis-barragan-house-1024.png 1024 luis-barragan-house.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1948)
PL = Plan(0.07, origin=(0.0, 1.0))
S = PL.S


def render_mat(name, base, vary):
    return cavity(material(name, base, 0.92, vary=vary, vary_scale=3.0, bump=0.35, bump_scale=1.0 / (0.08 * S)), 0.02, 0.5)


M['bhRender'] = render_mat('bhRender', '#e6dfd1', '#d8cfbe')
M['bhOchre'] = render_mat('bhOchre', '#b9a98b', '#ab9a7c')
M['bhPink'] = render_mat('bhPink', '#c9456c', '#bb3c62')
M['bhOrange'] = render_mat('bhOrange', '#cc7838', '#bd6b30')
M['bhWhite'] = render_mat('bhWhite', '#efebe2', '#e3ded3')
M['bhGrey'] = render_mat('bhGrey', '#9c968d', '#8f8981')
M['bhTile'] = masonry('bhTile', '#ad5a3d', '#8c4730', scale=1.0 / (0.3 * S), rough=0.75, vary='#a05136')
M['bhRoof'] = masonry('bhRoof', '#a8654a', '#8e523b', scale=1.0 / (0.3 * S), rough=0.8, vary='#9c5b42')
M['bhBasalt'] = masonry('bhBasalt', '#5d5853', '#403c38', scale=1.0 / (0.6 * S), rough=0.85, vary='#544f4a')
M['bhSlab'] = cavity(material('bhSlab', '#55504b', 0.85, vary='#4a4541', vary_scale=40, bump=0.5, bump_scale=300), 0.01, 0.5)
M['bhLava'] = cavity(material('bhLava', '#4b4643', 0.9, vary='#3d3936', vary_scale=40, bump=0.9, bump_scale=200), 0.02, 0.5)
M['bhWood'] = material('bhWood', '#7a5333', 0.6, vary='#694629', vary_scale=60, bump=0.1, bump_scale=400)
M['bhFrame'] = material('bhFrame', '#3f3a35', 0.5)
M['bhLawn'] = material('bhLawn', '#6c9443', 0.92, vary='#62893c', vary_scale=6, bump=0.15, bump_scale=320)
M['bhWalk'] = material('bhWalk', '#b8b1a4', 0.85, vary='#aca597', vary_scale=20, bump=0.2, bump_scale=300)
M['bhStreet'] = material('bhStreet', '#6d6a66', 0.9, vary='#64615d', vary_scale=20, bump=0.15, bump_scale=300)
M['bhLeaf'] = material('bhLeaf', '#3f6534', 0.85, vary='#375c2e', vary_scale=60, bump=0.6, bump_scale=200)
M['bhLeaf2'] = material('bhLeaf2', '#4f7a3b', 0.85, vary='#456f34', vary_scale=60, bump=0.6, bump_scale=200)
M['bhLeaf3'] = material('bhLeaf3', '#5e8a42', 0.85, vary='#537e3b', vary_scale=60, bump=0.6, bump_scale=200)
M['bhIvy'] = material('bhIvy', '#36592d', 0.85, vary='#2f5128', vary_scale=60, bump=0.6, bump_scale=260)
M['bhJacaranda'] = material('bhJacaranda', '#8b72c2', 0.8, vary='#7c64b3', vary_scale=60, bump=0.5, bump_scale=200)
M['bhBark'] = material('bhBark', '#6b5a4a', 0.9, vary='#5c4c3e', vary_scale=40, bump=0.6, bump_scale=200)
M['bhPot'] = cavity(material('bhPot', '#b86a45', 0.7, vary='#a55d3b', vary_scale=30, bump=0.1, bump_scale=300), 0.01, 0.6)

# ------------------------------------------------------------------ the plan, in metres (x along the garden front, y from the garden to the street)
HX0, HX1, FACE, HBACK, HH = -13.0, 1.0, 4.0, 16.0, 8.2       # the house
D = 0.55                                                      # its walls' depth, for the openings' reveals
SX0, SX1, SFACE, SH = 1.0, 13.0, 2.0, 6.2                     # the studio
TX0, TX1, TY0, TY1, TZ = -7.0, 1.0, 5.4, 14.0, 12.0           # the roof terrace
PX0, PX1, PY0 = 3.0, 9.0, -3.4                                # the Patio de las Ollas
WX = -17.5                                                    # the garden's west wall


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
    """A parapet round a flat roof: four walls t metres thick inside the edge, standing `over` out from it."""
    K.box(role, x0 - over, y0 - over, x1 + over, y0 + t, z0, z1)
    K.box(role, x0 - over, y1 - t, x1 + over, y1 + over, z0, z1)
    K.box(role, x0 - over, y0 + t, x0 + t, y1 - t, z0, z1)
    K.box(role, x1 - t, y0 + t, x1 + over, y1 - t, z0, z1)


def box_d(X, Y, x0, y0, x1, y1):
    dx, dy = max(x0 - X, 0.0, X - x1), max(y0 - Y, 0.0, Y - y1)
    return math.hypot(dx, dy) if dx or dy else -min(X - x0, x1 - X, Y - y0, y1 - Y)


def built_d(X, Y):
    """How far a point is from the buildings and the garden walls, in metres (negative inside)."""
    return min(box_d(X, Y, HX0, FACE, HX1, HBACK), box_d(X, Y, SX0, SFACE, SX1, HBACK), box_d(X, Y, PX1, PY0, SX1, SFACE),
               box_d(X, Y, PX0 - 0.4, PY0, PX1, SFACE), box_d(X, Y, WX, FACE, HX0, FACE + 0.4))


def to_plan(x, y):
    return x / S + PL.ox, y / S + PL.oy


LAWN, BASALT, WALK, STREET = range(4)


def pick(z, nzv, x, y):
    X, Y = to_plan(x, y)
    if Y > 17.6:
        return STREET
    if Y > 16.0:
        return WALK
    if box_d(X, Y, HX0 - 0.5, 2.0, SX0 + 2.0, FACE + 1.0) < 0.0 or box_d(X, Y, PX0, PY0, PX1, SFACE) < 0.0:
        return BASALT
    return LAWN


land = Land(base=lambda x, y: 0.0)
land.mats = [M['bhLawn'], M['bhBasalt'], M['bhWalk'], M['bhStreet']]
land.pick = pick
land.build(rings=300, segs=1000)

K = Kit(PL)

# ------------------------------------------------------------------ the house: its garden front and the openings set deep in it
CW = (-10.6, -4.4, 0.5, 6.0)            # the cruciform window: x0, x1, z0, z1
DOOR = (-12.5, -11.3, 0.0, 2.5)         # the garden door
LOW = (-3.6, -0.4, 0.7, 3.3)            # the breakfast room's window
UP = [(-12.6, -11.2, 5.4, 7.0), (-3.4, -2.0, 5.2, 6.9), (-1.2, 0.2, 5.2, 6.9)]   # the upper windows with their shutters
holes_wall('render', HX0, HX1, FACE, FACE + D, -0.2, HH, [CW, DOOR, LOW] + UP)
K.box('render', HX0 + D, FACE + D, HX1, HBACK, -0.2, HH)
# the cruciform window: its four panes at the back of the reveal, the cross and the frame round them
x0, x1, z0, z1 = CW
xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
K.box('glass', x0, FACE + D - 0.05, x1, FACE + D + 0.01, z0, z1)
for a, b, c, d in ((x0, x0 + 0.12, z0, z1), (x1 - 0.12, x1, z0, z1), (x0, x1, z0, z0 + 0.12), (x0, x1, z1 - 0.12, z1)):
    K.box('frame', a, FACE + D - 0.2, b, FACE + D - 0.03, c, d)
K.box('frame', xm - 0.1, FACE + 0.12, xm + 0.1, FACE + D - 0.03, z0, z1)
K.box('frame', x0, FACE + 0.12, x1, FACE + D - 0.03, zm - 0.1, zm + 0.1)
K.box('render', x0 - 0.1, FACE - 0.12, x1 + 0.1, FACE + 0.02, z0 - 0.22, z0)          # the sill, stood a little out
# the garden door, its two leaves and the step
x0, x1, z0, z1 = DOOR
K.box('wood', x0, FACE + D - 0.12, (x0 + x1) / 2 - 0.02, FACE + D + 0.01, z0, z1)
K.box('wood', (x0 + x1) / 2 + 0.02, FACE + D - 0.12, x1, FACE + D + 0.01, z0, z1)
K.box('frame', x0, FACE + D - 0.16, x1, FACE + D - 0.1, z1 - 0.12, z1)
K.box('slab', x0 - 0.3, FACE - 0.6, x1 + 0.3, FACE + 0.05, -0.2, 0.16)
# the breakfast room's window: glazing bars at the back of the reveal
x0, x1, z0, z1 = LOW
K.box('glass', x0, FACE + D - 0.05, x1, FACE + D + 0.01, z0, z1)
for k in range(1, 4):
    u = x0 + (x1 - x0) * k / 4
    K.box('frame', u - 0.05, FACE + D - 0.16, u + 0.05, FACE + D - 0.03, z0, z1)
K.box('frame', x0, FACE + D - 0.16, x1, FACE + D - 0.03, z0 + (z1 - z0) * 0.6 - 0.05, z0 + (z1 - z0) * 0.6 + 0.05)
# the upper windows: thick wooden shutters, one of each pair folded back to show the glass
for k, (x0, x1, z0, z1) in enumerate(UP):
    xm = (x0 + x1) / 2
    K.box('glass', x0, FACE + D - 0.05, x1, FACE + D + 0.01, z0, z1)
    K.box('wood', x0, FACE + D - 0.2, xm - 0.02, FACE + D - 0.04, z0, z1)
    if k == 1:
        K.box('wood', x1 - 0.12, FACE + 0.05, x1 - 0.02, FACE + D - 0.05, z0, z1)
    else:
        K.box('wood', xm + 0.02, FACE + D - 0.2, x1, FACE + D - 0.04, z0, z1)
    K.box('render', x0 - 0.08, FACE - 0.1, x1 + 0.08, FACE + 0.02, z0 - 0.16, z0)
# the parapet round the roof and the wooden waterspouts
parapet_ring('render', HX0, FACE, HX1, HBACK, HH - 0.1, HH + 0.75)
K.box('roof', HX0 + 0.3, FACE + 0.3, HX1 - 0.3, HBACK - 0.3, HH - 0.1, HH + 0.05)
for X in (-12.2, -8.4, -1.6):
    K.box('wood', X - 0.14, FACE - 0.95, X + 0.14, FACE + 0.2, HH + 0.05, HH + 0.3)
    K.box('wood', X - 0.14, FACE - 0.95, X - 0.08, FACE + 0.2, HH + 0.3, HH + 0.42)
    K.box('wood', X + 0.08, FACE - 0.95, X + 0.14, FACE + 0.2, HH + 0.3, HH + 0.42)
K.chimney(-11.0, 12.5, HH, 2.4, w=1.0, role='render', cap='render')
# the house's west end: a small window high up, the wall plain to the parapet
holes_wall('render', FACE + D, HBACK, HX0, HX0 + D, -0.2, HH, [(8.0, 9.2, 5.6, 6.8)], axis='y')
K.box('glass', HX0 + D - 0.05, 8.0, HX0 + D + 0.01, 9.2, 5.6, 6.8)
K.box('wood', HX0 + D - 0.18, 8.0, HX0 + D - 0.05, 8.58, 5.6, 6.8)
K.box('render', HX0 - 0.1, 7.92, HX0 + 0.02, 9.28, 5.44, 5.6)

# ------------------------------------------------------------------ the roof terrace: its high coloured walls over the red tile floor
K.box('tile', TX0, TY0, TX1, TY1, HH - 0.1, HH + 0.1)
K.box('pink', TX0, TY1 - 0.4, TX1, TY1, HH - 0.1, TZ)
K.box('orange', TX1 - 0.4, TY0, TX1, TY1 - 0.4, HH - 0.1, TZ)
K.box('white', TX0, TY0, TX0 + 0.4, TY1 - 0.4, HH - 0.1, TZ)
K.box('grey', TX0 + 0.4, TY0, TX1 - 0.4, TY0 + 0.35, HH - 0.1, HH + 0.9)
for k in range(9):                                                   # the wooden railing on the garden side
    X = TX0 + 0.6 + (TX1 - TX0 - 1.2) * k / 8
    K.box('wood', X - 0.06, TY0 + 0.12, X + 0.06, TY0 + 0.24, HH + 0.9, HH + 1.65)
K.box('wood', TX0 + 0.4, TY0 + 0.08, TX1 - 0.4, TY0 + 0.28, HH + 1.65, HH + 1.78)
K.box('wood', TX0 + 0.4, TY0 + 0.12, TX1 - 0.4, TY0 + 0.24, HH + 1.25, HH + 1.32)
K.box('render', TX0 + 0.5, TY1 - 2.4, TX0 + 2.6, TY1 - 0.4, HH + 0.1, HH + 0.4)    # the stair's head, a stone step down

# ------------------------------------------------------------------ the studio: its window on the patio, the workshop wing, the roof
SW = (4.0, 8.2, 0.7, 4.4)
SD = (1.5, 2.6, 0.0, 2.5)
holes_wall('ochre', SX0, SX1, SFACE, SFACE + D, -0.2, SH, [SW, SD])
K.box('ochre', SX0, SFACE + D, SX1, HBACK, -0.2, SH)
x0, x1, z0, z1 = SW
K.box('glass', x0, SFACE + D - 0.05, x1, SFACE + D + 0.01, z0, z1)
for k in range(1, 3):
    u = x0 + (x1 - x0) * k / 3
    K.box('frame', u - 0.07, SFACE + D - 0.18, u + 0.07, SFACE + D - 0.03, z0, z1)
K.box('frame', x0, SFACE + D - 0.18, x1, SFACE + D - 0.03, z0 + 2.3, z0 + 2.42)
x0, x1, z0, z1 = SD
K.box('wood', x0, SFACE + D - 0.12, x1, SFACE + D + 0.01, z0, z1)
K.box('slab', x0 - 0.3, SFACE - 0.5, x1 + 0.3, SFACE + 0.05, -0.2, 0.16)
parapet_ring('ochre', SX0, SFACE, SX1, HBACK, SH - 0.1, SH + 0.65)
K.box('roof', SX0 + 0.2, SFACE + 0.2, SX1 - 0.3, HBACK - 0.3, SH - 0.1, SH + 0.05)
K.box('ochre', 6.0, 10.5, 10.0, 14.5, SH, SH + 2.6)                 # the stair house
K.box('ochre', 5.8, 10.3, 10.2, 14.7, SH + 2.5, SH + 2.75)
K.box('ochre', 10.8, 11.0, 12.4, 13.6, SH, SH + 1.6)                # the water tank
K.box('wood', 7.2, 10.46, 8.3, 10.55, SH, SH + 2.1)                 # the stair house's door
for X in (3.5, 9.8):
    K.box('wood', X - 0.14, SFACE - 0.9, X + 0.14, SFACE + 0.2, SH + 0.05, SH + 0.28)
# the workshop wing closing the patio's east side
holes_wall('ochre', PY0, SFACE, PX1, PX1 + D, -0.2, 4.4, [(-1.6, -0.4, 0.0, 2.4)], axis='y')
K.box('ochre', PX1 + D, PY0, SX1, SFACE, -0.2, 4.4)
K.box('wood', PX1 + D - 0.1, -1.6, PX1 + D + 0.01, -0.4, 0.0, 2.4)
parapet_ring('ochre', PX1, PY0 - D, SX1, SFACE + 0.3, 4.3, 4.9)
K.box('roof', PX1 + 0.2, PY0 - D + 0.2, SX1 - 0.2, SFACE, 4.3, 4.45)
holes_wall('ochre', PX1, SX1, PY0 - D, PY0, -0.2, 4.4, [(10.4, 11.8, 1.4, 3.2)])
K.box('glass', 10.4, PY0 - 0.06, 11.8, PY0 + 0.01, 1.4, 3.2)
K.box('wood', 10.4, PY0 - 0.2, 11.1, PY0 - 0.06, 1.4, 3.2)
# the patio's walls, low enough to see the pots over, its gateway open to the garden
holes_wall('white', PX0 - 0.4, PX1, PY0, PY0 + 0.4, -0.2, 2.6, [(5.2, 6.6, -0.2, 2.2)])
K.box('white', PX0 - 0.4, PY0 + 0.4, PX0, SFACE, -0.2, 2.6)
K.box('white', PX0 - 0.5, PY0 - 0.1, PX1, PY0 + 0.5, 2.6, 2.75)
K.box('white', PX0 - 0.5, PY0 + 0.5, PX0 + 0.1, SFACE, 2.6, 2.75)
K.box('wood', 5.2, PY0 + 0.4, 5.3, PY0 + 1.6, -0.1, 2.2)            # the gate, folded back

# ------------------------------------------------------------------ the garden's walls, the fountain, the stepping stones
K.box('ochre', WX, FACE, HX0, FACE + 0.4, -0.2, 4.4)                # the garden wall west of the house
K.box('ochre', WX - 0.1, FACE - 0.1, HX0, FACE + 0.5, 4.4, 4.55)
FX, FY = -8.0, -9.0                                                  # the fountain: a stone basin and its spout
K.box('slab', FX - 1.4, FY - 0.95, FX + 1.4, FY - 0.7, -0.2, 0.55)
K.box('slab', FX - 1.4, FY + 0.7, FX + 1.4, FY + 0.95, -0.2, 0.55)
K.box('slab', FX - 1.4, FY - 0.7, FX - 1.15, FY + 0.7, -0.2, 0.55)
K.box('slab', FX + 1.15, FY - 0.7, FX + 1.4, FY + 0.7, -0.2, 0.55)
K.box('water', FX - 1.15, FY - 0.7, FX + 1.15, FY + 0.7, -0.2, 0.42)
K.box('slab', FX - 0.5, FY + 0.95, FX + 0.5, FY + 1.35, -0.2, 1.3)
K.box('slab', FX - 0.1, FY + 0.6, FX + 0.1, FY + 1.0, 1.0, 1.12)
STONES = []
for k in range(15):                                                  # stepping stones from the garden door to the fountain and on
    t = k / 14
    X = -11.9 + 6.0 * t - 2.0 * math.sin(t * math.pi) + rng.uniform(-0.2, 0.2)
    Y = 1.4 - 16.0 * t
    if abs(Y - FY) < 1.6 and abs(X - FX) < 2.2:
        continue
    STONES.append((X, Y))
    K.turned_box('slab', X, Y, rng.uniform(0.8, 1.05), rng.uniform(0.55, 0.7), -0.05, 0.05, rng.uniform(-0.3, 0.3))

# ------------------------------------------------------------------ the Patio de las Ollas: its clay pots
POT = [(0.0, 0.0), (0.14, 0.0), (0.26, 0.1), (0.32, 0.28), (0.29, 0.44), (0.18, 0.55), (0.15, 0.6), (0.17, 0.64), (0.0, 0.64)]
for k, (X, Y, sc) in enumerate(((4.0, -2.0, 1.6), (4.9, -0.6, 1.2), (4.1, 0.9, 1.4), (7.4, 0.8, 1.7), (8.1, -0.6, 1.1), (7.0, -2.2, 1.3), (5.8, 1.2, 1.0))):
    x, y = PL.xy(X, Y)
    lathe(f'bhPot{k}', M['bhPot'], [(r * sc * S, z * sc * S) for r, z in POT], (x, y, G - 0.0005), segs=24, smooth=True)

K.build({'render': M['bhRender'], 'ochre': M['bhOchre'], 'pink': M['bhPink'], 'orange': M['bhOrange'], 'white': M['bhWhite'],
         'grey': M['bhGrey'], 'tile': M['bhTile'], 'roof': M['bhRoof'], 'slab': M['bhSlab'], 'wood': M['bhWood'], 'frame': M['bhFrame'],
         'glass': M['window'], 'water': M['water']}, name='bh')

# ------------------------------------------------------------------ the garden's trees: tall ash trees, a jacaranda, ivy on the walls
crowns = {'bhLeaf': [], 'bhLeaf2': [], 'bhLeaf3': [], 'bhJacaranda': [], 'bhIvy': []}


def garden_tree(name, X, Y, h, r, seed, mat):
    pr = random.Random(seed)
    x, y = PL.xy(X, Y)
    a = pr.uniform(0, 2 * math.pi)
    lean = pr.uniform(0.04, 0.1) * h
    top = Vector((x + lean * math.cos(a) * S, y + lean * math.sin(a) * S, G + 0.42 * h * S))
    tube(name + 'Trunk', M['bhBark'], [(x, y, G - 0.004), (x + 0.4 * lean * math.cos(a) * S, y + 0.4 * lean * math.sin(a) * S, G + 0.3 * h * S), tuple(top)],
         0.022 * h * S)
    lobes = []
    for k in range(4):                                               # the limbs, each carrying a lobe of the crown
        b = a + 1.57 * k + pr.uniform(-0.5, 0.5)
        end = top + Vector((0.55 * r * math.cos(b) * S, 0.55 * r * math.sin(b) * S, pr.uniform(0.18, 0.3) * h * S))
        tube(name + f'Branch{k}', M['bhBark'], [tuple(top), tuple(end)], 0.012 * h * S)
        lobes.append(end)
    lobes.append(top + Vector((0, 0, 0.4 * h * S)))
    for k in range(30):                                              # leafy clusters round the lobes, loose at the edge
        c = lobes[k % len(lobes)]
        u = pr.uniform(0, 2 * math.pi)
        d = pr.uniform(0.0, 0.5) * r
        p = c + Vector((d * math.cos(u) * S, d * math.sin(u) * S, pr.uniform(-0.06, 0.1) * h * S))
        crowns[mat].append((p, pr.uniform(0.26, 0.4) * r * S, pr.uniform(0.6, 0.8)))
    land.occupy(x, y, r * S)


# the tall ones stand at the sides and behind; those in front are kept low enough to leave the house clear
TREES = ((-16.5, -1.5, 9.0, 2.0, 'bhLeaf'), (-15.5, 6.5, 11.0, 2.3, 'bhLeaf2'),
         (15.0, 7.0, 10.5, 2.4, 'bhLeaf'), (15.5, -2.0, 9.0, 2.2, 'bhLeaf2'), (8.5, -11.0, 6.5, 2.6, 'bhJacaranda'),
         (-13.0, -10.0, 5.0, 1.9, 'bhLeaf3'), (2.0, -16.0, 5.5, 2.0, 'bhLeaf2'))
for k, (X, Y, h, r, mat) in enumerate(TREES):
    garden_tree(f'bhTree{k}', X, Y, h, r, 70 + k, mat)
for X0 in (-17.0, -15.2):                                              # ivy over the garden wall
    for j in range(9):
        p = PL.p(X0 + rng.uniform(0.0, 1.6), FACE - 0.1, rng.uniform(0.8, 4.4))
        crowns['bhIvy'].append((p, rng.uniform(0.45, 0.7) * S, 0.6))
for j in range(10):                                                    # and up the house's west end
    p = PL.p(HX0 - 0.1, FACE + 1.0 + rng.uniform(0.0, 3.5), rng.uniform(0.4, 3.8))
    crowns['bhIvy'].append((p, rng.uniform(0.45, 0.7) * S, 0.6))
for k in range(36):                                                   # shrubs and ferns along the walls and under the trees
    X, Y = rng.choice(((rng.uniform(-17.0, -14.0), rng.uniform(-8.0, 3.0)), (rng.uniform(-11.0, -8.0), rng.uniform(-14.0, -10.0)),
                       (rng.uniform(10.0, 14.0), rng.uniform(-10.0, -5.0)), (rng.uniform(2.0, 9.0), rng.uniform(-5.8, -4.6)),
                       (rng.uniform(-13.0, -0.5), rng.uniform(1.0, 1.6)), (rng.uniform(-6.0, 6.0), rng.uniform(-18.5, -16.5))))
    p = PL.p(X, Y, rng.uniform(0.15, 0.35))
    crowns[rng.choice(('bhLeaf2', 'bhLeaf3'))].append((p, rng.uniform(0.45, 0.8) * S, 0.65))
ROCKS = []
for k in range(12):                                                    # boulders of black lava beside the path
    X, Y = rng.choice(STONES)
    side = rng.choice((-1.0, 1.0))
    ROCKS.append((PL.p(X + side * rng.uniform(1.0, 1.8), Y + rng.uniform(-0.6, 0.6), 0.05), rng.uniform(0.28, 0.5) * S, rng.uniform(0.5, 0.7)))
blob_cloud('bhRocks', M['bhLava'], ROCKS)
for mat, blobs in crowns.items():
    blob_cloud(f'{mat}Crowns', M[mat], blobs)


def lawn(x, y):
    X, Y = to_plan(x, y)
    if Y > 15.5 or built_d(X, Y) < 0.6 or pick(0, 1, x, y) != LAWN:
        return -1.0
    return 0.5


def keep_clear(x, y, r):
    X, Y = to_plan(x, y)
    return built_d(X, Y) < 0.6 + r / S or any(math.hypot(X - sx, Y - sy) < 0.7 + r / S for sx, sy in STONES) or math.hypot(X - FX, Y - FY) < 2.2 + r / S


grass_drifts(land, lawn, size=0.018, cap=520, seed=61, colours=('#6f8f3e', '#809a48', '#5e8237'), avoid=keep_clear)

# ------------------------------------------------------------------ visitors in the garden and on the terrace
SHIRTS = ('red', 'blue', 'yellow', 'green', 'white')
for k, (X, Y, z) in enumerate(((-6.2, -3.5, 0.0), (-4.8, -4.4, 0.0), (-9.5, -12.0, 0.0), (-1.0, -8.0, 0.0), (4.6, -5.0, 0.0),
                               (-4.0, 9.5, HH + 0.1), (-2.2, 11.0, HH + 0.1))):
    x, y = PL.xy(X, Y)
    person(f'bhPerson{k}', x, y, rng.uniform(0, 6), SHIRTS[k % 5], z=G + z * S, scale=PL.people_scale())

TURN = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in bpy.data.objects:
    if ob not in BEFORE:
        ob.matrix_world = TURN @ ob.matrix_world
render('luis-barragan-house')

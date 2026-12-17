# The Aljafería, Zaragoza, in the high-quality look (hq.py, parts.py), laid out in metres: the 11th-century
# palace of the Banu Hud inside its square of walls, every wall set with round towers, their merlons, the
# gate between two of them reached by the bridge over the moat; the Troubadour Tower at the front, its
# stone foot and its brick top with pointed windows and merlons; inside, the court of Santa Isabel, its
# portico of arches under a band of interlaced lozenges, its pool and orange trees, the palace range of the
# Catholic Monarchs behind it under tiled roofs, the low ranges along the side walls, and the gravelled
# parade ground before them; all in ochre stone; the grassed moat, its parapet, the trees and people.
# Run: blender -b --factory-startup -P aljaferia.py -- aljaferia-1024.png 1024 aljaferia.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1065)
PL = Plan(0.034, origin=(0.0, 1.0))
S = PL.S
M['ajStone'] = cavity(ashlar('ajStone', '#c99f6c', '#b38c5c', '#bf9562', 0.5, 0.22, S), 0.02, 0.45)
M['ajBrick'] = cavity(ashlar('ajBrick', '#bd8258', '#a87049', '#b47a50', 0.3, 0.1, S), 0.02, 0.45)
M['ajTrim'] = cavity(material('ajTrim', '#e3d2b3', 0.65, vary='#d8c6a5', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.45)
M['ajStucco'] = material('ajStucco', '#efe4cf', 0.7, vary='#e6dac3', vary_scale=14)
M['ajRoof'] = banded(material('ajRoof', '#b0623e', 0.7, vary='#a05736', vary_scale=12), 'Z', 130.0, strength=0.3)
M['ajGravel'] = material('ajGravel', '#d8c7a6', 0.95, vary='#cbb995', vary_scale=60, bump=0.15, bump_scale=400)
M['ajOrange'] = material('ajOrange', '#e98a1f', 0.5)
M['ajMoat'] = material('ajMoat', '#6fa654', 0.9, vary='#64994b', vary_scale=20)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

W, D, WH, T = 25.0, 22.0, 9.5, 2.5                                                               # the walls' half sizes, height, thickness


def ring(cx, cy, r, n=16):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def round_tower(x, y, r=2.8, h=WH + 1.6):
    lathe(f'tower{x:.0f}{y:.0f}', M['ajStone'], [(r * S, 0.0), (r * S, h * S)], PL.p(x, y, -0.2), segs=20)
    lathe(f'towerFoot{x:.0f}{y:.0f}', M['ajStone'], [((r + 0.5) * S, 0.0), (r * S, 2.0 * S), (0.0, 2.0 * S)], PL.p(x, y, -0.2), segs=20)
    K.band('trim', ring(x, y, r, 20), h - 1.4, h - 1.1, 0.15)
    K.merlons(ring(x, y, r - 0.35, 20), h, w=0.9, h=1.3, step=1.6)
    K.opening('dark', x + r * math.cos(math.atan2(y, x)), y + r * math.sin(math.atan2(y, x)), 6.0, 0.3, 1.8,
              math.cos(math.atan2(y, x)), math.sin(math.atan2(y, x)), 'rect', 0.4)


# ------------------------------------------------------------------ the walls and their round towers
for x0, y0, x1, y1 in ((-W, -D, W, -D + T), (-W, D - T, W, D), (-W, -D, -W + T, D), (W - T, -D, W, D)):
    K.box('stone', x0, y0, x1, y1, -0.2, WH)
    K.plinth('stone', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h=1.6, out=0.4)
K.merlons([(-W + 0.35, -D + 0.35), (W - 0.35, -D + 0.35), (W - 0.35, D - 0.35), (-W + 0.35, D - 0.35)], WH, w=0.9, h=1.3, step=1.7)
for x, y in ((-W, -D), (W, -D), (W, D), (-W, D)):
    round_tower(x, y, 3.4, WH + 2.4)
for x in (-16.0, 16.0, -8.0, 8.0):
    round_tower(x, D)
round_tower(16.0, -D)
for y in (-11.0, 0.0, 11.0):
    round_tower(-W, y)
    round_tower(W, y)
GX = 4.5                                                                                         # the gate between two towers
for x in (-GX, GX):
    round_tower(x, -D, 3.0, WH + 2.4)
K.box('stone', -GX, -D - 1.0, GX, -D + T, -0.2, WH + 1.0)
K.portal(0.0, -D - 1.0, 0.0, 3.0, 5.2, 0.0, -1.0, orders=2, shape='pointed', frame='trim', inner='shade', step=0.35)
K.relief('trim', 0.0, -D - 1.0, 0.0, -1.0, -0.2, 0.25, [(-1.0, 7.0), (1.0, 7.0), (1.0, 8.6), (0.0, 9.4), (-1.0, 8.6)])

# ------------------------------------------------------------------ the Troubadour Tower
TX0, TY0, TX1, TY1, TH = -17.0, -D - 1.5, -9.0, -D + 7.5, 27.0
K.box('stone', TX0, TY0, TX1, TY1, -0.2, 11.0)
K.box('brick', TX0 + 0.1, TY0 + 0.1, TX1 - 0.1, TY1 - 0.1, 10.8, TH)
K.plinth('stone', [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)], h=1.6, out=0.4)
K.string_course('trim', [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)], 11.0, out=0.3, h=0.4)
for mx, my, nx, ny in (((TX0 + TX1) / 2, TY0, 0.0, -1.0), (TX0, (TY0 + TY1) / 2, -1.0, 0.0), (TX1, (TY0 + TY1) / 2, 1.0, 0.0), ((TX0 + TX1) / 2, TY1, 0.0, 1.0)):
    tx, ty = -ny, nx
    for u in (-1.6, 1.6):
        K.opening('trim', mx + tx * u, my + ty * u, 18.6, 1.6, 3.6, nx, ny, 'pointed', 0.45)
        K.opening('dark', mx + tx * u, my + ty * u, 18.8, 1.1, 3.2, nx, ny, 'pointed', 0.55)
    K.opening('dark', mx, my, 8.0, 0.35, 2.0, nx, ny, 'rect', 0.4)
    K.relief('trim', mx, my, nx, ny, -0.2, 0.22, [(-3.2, 23.4), (3.2, 23.4), (3.2, 23.8), (-3.2, 23.8)])
    for k in range(6):                                                                           # a frieze of brick lozenges
        u = -2.5 + k
        K.relief('stucco', mx, my, nx, ny, -0.2, 0.26, [(u, 24.2), (u + 0.35, 24.65), (u, 25.1), (u - 0.35, 24.65)])
K.cornice('trim', [(TX0 + 0.1, TY0 + 0.1), (TX1 - 0.1, TY0 + 0.1), (TX1 - 0.1, TY1 - 0.1), (TX0 + 0.1, TY1 - 0.1)], TH, out=0.4, h=0.6)
K.merlons([(TX0 + 0.45, TY0 + 0.45), (TX1 - 0.45, TY0 + 0.45), (TX1 - 0.45, TY1 - 0.45), (TX0 + 0.45, TY1 - 0.45)], TH, w=0.9, h=1.3, step=1.5, caps='brick')

# ------------------------------------------------------------------ the palace: its ranges, the court of Santa Isabel and its portico
PY0, PH = 10.0, 15.0
K.box('stucco', -W + T, PY0, W - T, D - T, -0.2, PH)
K.hip('roof', -W + T - 0.4, PY0 - 0.6, W - T + 0.4, D - T + 0.4, PH, 5.0, over=0.4)
K.cornice('trim', [(-W + T, PY0), (W - T, PY0), (W - T, D - T), (-W + T, D - T)], PH, out=0.5, h=0.7)
for k in range(9):
    x = -18.0 + 4.5 * k
    K.window(x, PY0, 10.6, 1.4, 2.4, 0.0, -1.0, frame='trim', glass='glass', depth=0.3)
for x0, x1 in ((-W + T, -12.0), (12.0, W - T)):                                                  # the side ranges
    K.box('stucco', x0, -7.0, x1, PY0, -0.2, 8.0)
    K.hip('roof', x0 - 0.4, -7.4, x1 + 0.4, PY0, 8.0, 3.6, over=0.4)
    xe, nx = (x1, 1.0) if x0 < 0 else (x0, -1.0)
    for k in range(4):
        K.window(xe, -5.0 + 4.5 * k, 4.0, 1.2, 2.0, nx, 0.0, shape='pointed', frame='trim', glass='glass', depth=0.3)
K.box('stucco', -12.0, PY0 - 3.6, 12.0, PY0, -0.2, 7.2)                                        # the portico on the court's north side
K.prism_x('roof', -12.0, 12.0, [(PY0 - 4.0, 7.0), (PY0 + 0.2, 7.0), (PY0 + 0.2, 9.4)])
K.row('dark', -11.0, PY0 - 3.6, 11.0, PY0 - 3.6, 9, 0.0, 1.9, 4.2, shape='pointed', depth=0.5)
K.relief('trim', 0.0, PY0 - 3.6, 0.0, -1.0, -0.2, 0.22, [(-11.6, 4.8), (11.6, 4.8), (11.6, 6.6), (-11.6, 6.6)])
for k in range(23):                                                                              # its band of interlaced lozenges
    u = -11.0 + k
    K.relief('stucco', 0.0, PY0 - 3.6, 0.0, -1.0, -0.2, 0.3, [(u, 5.1), (u + 0.45, 5.7), (u, 6.3), (u - 0.45, 5.7)])
slab('court', M['paving'], [PL.xy(x, y) for x, y in ((-12.0, -7.0), (12.0, -7.0), (12.0, PY0 - 3.6), (-12.0, PY0 - 3.6))], G - 0.003, G, margin=0.005)
K.band('trim', [(-2.6, -1.2), (2.6, -1.2), (2.6, 3.2), (-2.6, 3.2)], -0.2, 0.5, 0.4)
K.box('water', -2.6, -1.2, 2.6, 3.2, -0.2, 0.3)
for x, y in ((-8.0, -4.0), (8.0, -4.0), (-8.0, 3.0), (8.0, 3.0), (-4.5, -5.0), (4.5, -5.0)):
    K.orange_tree(x, y, h=4.0, r=1.7, name=f'orange{x:.0f}{y:.0f}')
slab('parade', M['ajGravel'], [PL.xy(x, y) for x, y in ((-W + T, -D + T), (W - T, -D + T), (W - T, -7.0), (-W + T, -7.0))], G - 0.003, G, margin=0.005)

# ------------------------------------------------------------------ the moat, its parapet and bridge, trees and people
MX, MY = W + 6.0, D + 6.0
for k, (x0, y0, x1, y1) in enumerate(((-MX, -MY, MX, -D), (-MX, D, MX, MY), (-MX, -D, -W, D), (W, -D, MX, D))):
    slab(f'moat{k}', M['ajMoat'], [PL.xy(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], G - 0.003, G, margin=0.005)
for x0, y0, x1, y1 in ((-MX - 0.8, -MY - 0.8, -2.6, -MY), (2.6, -MY - 0.8, MX + 0.8, -MY), (-MX - 0.8, MY, MX + 0.8, MY + 0.8),
                       (-MX - 0.8, -MY, -MX, MY), (MX, -MY, MX + 0.8, MY)):
    K.box('stone', x0, y0, x1, y1, -0.2, 1.1)
    K.box('trim', x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1, 1.1, 1.3)
K.box('stone', -2.6, -MY - 0.8, 2.6, -D - 1.0, -0.2, 0.5)                                       # the bridge
for x in (-2.6, 2.2):
    K.box('stone', x, -MY - 0.8, x + 0.4, -D - 1.0, 0.5, 1.5)
slab('street', M['paving'], [PL.xy(x, y) for x, y in ((-50.0, -50.0), (50.0, -50.0), (50.0, -MY - 0.8), (-50.0, -MY - 0.8))], G - 0.003, G, margin=0.005)
for x, y in ((-36.0, -12.0), (36.0, -14.0), (-36.0, 12.0), (34.0, 18.0)):
    if PL.r(x, y) < PL.reach - 4.0:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=9.0 * S, r=3.4 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-26.0, 26.0), rng.uniform(-38.0, -30.0)) for _ in range(12)] + [(rng.uniform(-18.0, 18.0), rng.uniform(-18.0, -9.0)) for _ in range(6)],
         PL.people_scale(), seed=1065)

K.build({'stone': M['ajStone'], 'brick': M['ajBrick'], 'trim': M['ajTrim'], 'stucco': M['ajStucco'], 'roof': M['ajRoof'], 'glass': M['window'],
         'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door'], 'water': M['water'], 'fruit': M['ajOrange'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('aljaferia')

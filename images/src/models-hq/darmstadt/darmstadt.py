# The Wedding Tower in the high-quality look (hq.py, parts.py), laid out in metres: Joseph Maria
# Olbrich's tower of 1908 on the Mathildenhöhe in Darmstadt; its dark clinker brick on a stone plinth,
# the crown of five round-topped "fingers" stepping up to the middle, each roofed in green copper with
# its little window, the stone band under them, the clock, the ribbon windows wrapping round its
# corner in their stone frames, the mosaic sundial with its gnomon, the staircase's narrow windows and
# the doorway in its stone arches; beside it Olbrich's exhibition building in pale render with its
# pilasters, tall windows, cornice and set-back upper storey, the terrace before it on its stone
# podium with steps and a balustrade, the pergola of white posts and beams grown over; the paved
# square with lamps and people, and the plane trees.
# Run: blender -b --factory-startup -P darmstadt.py -- darmstadt-1024.png 1024 darmstadt.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1908)
PL = Plan(0.045, origin=(12.0, 1.5))
S = PL.S
M['wtBrick'] = cavity(ashlar('wtBrick', '#7a4034', '#4e2a22', '#6a372c', 0.9, 0.3, S), 0.02, 0.4)
M['wtStone'] = cavity(material('wtStone', '#e8e0cf', 0.6, vary='#dbd2bf', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.5)
M['wtCopper'] = banded(material('wtCopper', '#62a487', 0.5, vary='#56987b', vary_scale=12, metallic=0.2), 'Y', 60.0, strength=0.25)
M['wtRender'] = cavity(material('wtRender', '#ece5d4', 0.75, vary='#e2dac7', vary_scale=14, bump=0.04), 0.02, 0.45)
M['wtMosaic'] = material('wtMosaic', '#2e5a96', 0.4, vary='#3d6aa8', vary_scale=40)
M['wtPaving'] = masonry('wtPaving', '#cfc6b6', '#ada493', scale=170.0, vary='#c3baa9')
M['wtVine'] = material('wtVine', '#5b9a42', 0.8, vary='#4b8a36', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the tower's shaft
TX0, TX1, TY0, TY1 = -6.0, 6.0, -4.0, 4.0
TOWER = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('brick', TX0, TY0, TX1, TY1, -0.2, 40.2)
K.plinth('stone', TOWER, h=1.5, out=0.3)
K.string_course('stone', TOWER, 40.0, out=0.35, h=0.5)
K.string_course('stone', TOWER, 33.0, out=0.15, h=0.25)

# the crown of five fingers, each with its copper barrel roof and a little window
FW = (TX1 - TX0) / 5
for k, zs in enumerate((41.6, 43.4, 45.4, 43.4, 41.6)):
    x0, x1 = TX0 + FW * k + 0.04, TX0 + FW * (k + 1) - 0.04
    xc, r = (x0 + x1) / 2, (x1 - x0) / 2
    angles = [math.pi * j / 14 for j in range(15)]
    K.prism_y('brick', TY0, TY1, [(x1, 39.9)] + [(xc + r * math.cos(a), zs + r * math.sin(a)) for a in angles] + [(x0, 39.9)])
    K.prism_y('copper', TY0 - 0.3, TY1 + 0.3, [(xc + (r + 0.2) * math.cos(a), zs + (r + 0.2) * math.sin(a)) for a in angles] +
              [(xc + (r - 0.06) * math.cos(a), zs + (r - 0.06) * math.sin(a)) for a in reversed(angles)])
    for ny, y in ((-1.0, TY0), (1.0, TY1)):
        K.window(xc, y, zs - 2.6, 0.8, 2.2, 0.0, ny, shape='round', frame='stone', glass='glass', sill=True, bars=False)

# the clock, the ribbon windows round the corner, the sundial, the staircase windows, the doorway
K.opening('stone', 0.0, TY0, 35.0, 3.0, 3.0, 0.0, -1.0, 'round', 0.45)
K.opening('white', 0.0, TY0, 35.25, 2.5, 2.5, 0.0, -1.0, 'round', 0.55)
for k in range(12):
    a = 2 * math.pi * k / 12
    K.blob('gold', 1.05 * math.cos(a), TY0 - 0.3, 36.5 + 1.05 * math.sin(a), 0.1)
K.relief('gold', 0.0, TY0, 0.0, -1.0, 0.25, 0.32, [(-0.07, 36.5), (0.07, 36.5), (0.07, 37.4), (-0.07, 37.4)])
K.relief('gold', 0.0, TY0, 0.0, -1.0, 0.25, 0.32, [(0.0, 36.43), (0.65, 36.43), (0.65, 36.57), (0.0, 36.57)])
for z in (24.0, 28.2):                                                                           # the ribbon windows round the front-left corner
    for nx, ny, ax, ay, n in ((0.0, -1.0, 1.0, 0.0, 4), (-1.0, 0.0, 0.0, 1.0, 3)):              # each face: its normal, the way along it from the corner
        run = 1.25 * n + 0.35
        cx, cy = TX0 + ax * run / 2, TY0 + ay * run / 2
        lo, hi = (-run / 2 - 0.35, run / 2) if ny else (-run / 2, run / 2 + 0.35)              # each frame runs on round the corner
        for zz in (z - 0.55, z + 2.6):
            K.relief('stone', cx, cy, nx, ny, -0.1, 0.45, [(lo, zz), (hi, zz), (hi, zz + 0.55), (lo, zz + 0.55)])
        for j in range(n):
            t = 0.35 + 1.25 * (j + 0.5)
            K.window(TX0 + ax * t, TY0 + ay * t, z, 1.0, 2.6, nx, ny, frame='stone', glass='glass', sill=False, bars=True, depth=0.35)
K.opening('stone', 3.0, TY0, 13.6, 4.2, 6.0, 0.0, -1.0, 'rect', 0.35)
K.opening('mosaic', 3.0, TY0, 14.0, 3.6, 5.2, 0.0, -1.0, 'rect', 0.45)
for k in range(9):
    a = math.pi * (0.1 + 0.8 * k / 8)
    K.blob('gold', 3.0 + 1.4 * math.cos(a), TY0 - 0.28, 18.4 - 1.4 * math.sin(a), 0.13)
bar('gnomon', M['gold'], PL.p(3.0, TY0 - 0.25, 18.4), PL.p(3.0, TY0 - 1.4, 16.8), 0.1 * S)
for z in (4.0, 8.4, 12.8, 17.2):
    K.window(-3.6, TY0, z, 0.9, 1.9, 0.0, -1.0, frame='stone', glass='glass', bars=False)
    K.window(TX0, 1.6, z + 2.2, 0.9, 1.9, -1.0, 0.0, frame='stone', glass='glass', bars=False)
K.portal(0.0, TY0, 0.0, 2.2, 3.6, 0.0, -1.0, orders=2, shape='round', frame='stone', inner='stone', step=0.45)

# ------------------------------------------------------------------ the exhibition building, its terrace and pergola
BX0, BX1, BY0, BY1 = 5.0, 36.0, 1.0, 19.0
HALL = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
K.box('render', BX0, BY0, BX1, BY1, -0.2, 11.0)
K.plinth('stone', HALL, h=1.0, out=0.3)
K.cornice('stone', HALL, 11.6, out=0.8, h=1.0)
UP = [(BX0 + 4.0, BY0 + 4.0), (BX1 - 4.0, BY0 + 4.0), (BX1 - 4.0, BY1 - 3.0), (BX0 + 4.0, BY1 - 3.0)]
K.box('render', BX0 + 4.0, BY0 + 4.0, BX1 - 4.0, BY1 - 3.0, 11.0, 15.0)
K.cornice('stone', UP, 15.5, out=0.6, h=0.8)
K.pilasters(BX0 + 1.5, BY0, BX1, BY0, 7, 1.0, 10.4, w=0.9, out=0.3, role='stone')
for k in range(7):
    x = BX0 + 1.5 + (BX1 - BX0 - 1.5) * (k + 0.5) / 7
    K.window(x, BY0, 2.2, 2.0, 6.2, 0.0, -1.0, frame='stone', glass='glass', hood='cornice')
for k in range(6):
    x = BX0 + 4.0 + (BX1 - BX0 - 8.0) * (k + 0.5) / 6
    K.window(x, BY0 + 4.0, 12.2, 2.4, 1.8, 0.0, -1.0, frame='stone', glass='glass', sill=False)
for k in range(4):
    y = BY0 + 2.0 + (BY1 - BY0 - 2.0) * (k + 0.5) / 4
    K.window(BX1, y, 2.2, 2.0, 6.2, 1.0, 0.0, frame='stone', glass='glass', hood='cornice')
PY0 = -11.0                                                                                      # the terrace on its podium
K.box('stone', BX0 + 1.0, PY0, BX1, BY0 + 0.1, -0.2, 1.6)
K.parapet([(BX0 + 1.3, PY0 + 0.3), (16.0, PY0 + 0.3)], 1.6, h=1.0, spacing=0.7, role='stone')
K.parapet([(24.0, PY0 + 0.3), (BX1 - 0.3, PY0 + 0.3), (BX1 - 0.3, BY0 - 0.2)], 1.6, h=1.0, spacing=0.7, role='stone')
for k in range(4):
    K.box('stone', 16.2, PY0 - 0.6 * (k + 1), 23.8, PY0 - 0.6 * k, -0.2, 1.6 - 0.32 * (k + 1))
for k in range(9):
    x = BX0 + 2.5 + (BX1 - BX0 - 4.0) * k / 8
    if 16.0 < x < 24.0:
        continue
    K.box('white', x - 0.3, PY0 + 1.2, x + 0.3, PY0 + 1.8, 1.6, 5.8)
    K.box('wood', x - 0.15, PY0 + 0.9, x + 0.15, BY0, 5.8, 6.3)
    K.blob('vine', x, PY0 + 4.0, 6.5, 1.3, 0.5)
    K.blob('vine', x, PY0 + 8.0, 6.5, 1.1, 0.5)
K.box('wood', BX0 + 2.0, PY0 + 1.3, BX1 - 1.4, PY0 + 1.7, 5.8, 6.25)

# ------------------------------------------------------------------ the square, lamps, plane trees and people
slab('square', M['wtPaving'], [PL.xy(x, y) for x, y in ((-40.0, -60.0), (60.0, -60.0), (60.0, -11.6), (BX0 + 1.0, -11.6), (BX0 + 1.0, -4.6), (-12.0, -4.6), (-12.0, 6.0), (-40.0, 6.0))],
     G - 0.003, G, margin=0.005)
for x, y in ((-10.0, -14.0), (10.0, -15.0), (30.0, -15.0), (-14.0, -2.0)):
    K.lamp(x, y, 4.2)
for x, y in ((-12.0, 12.0), (-4.0, 15.0), (39.0, 13.0), (22.0, 24.0)):
    if PL.r(x, y) < PL.reach - 4.0:
        tree(f'plane{x:.0f}{y:.0f}', *PL.xy(x, y), h=10.0 * S, r=3.6 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-14.0, 34.0), rng.uniform(-24.0, -13.0)) for _ in range(12)] + [(rng.uniform(8.0, 34.0), rng.uniform(-9.0, -1.0), 1.6) for _ in range(5)],
         PL.people_scale(), seed=1908)

K.build({'brick': M['wtBrick'], 'stone': M['wtStone'], 'copper': M['wtCopper'], 'render': M['wtRender'], 'mosaic': M['wtMosaic'], 'glass': M['window'],
         'door': M['door'], 'white': M['white'], 'gold': M['gold'], 'wood': M['wood'], 'vine': M['wtVine'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('darmstadt')

# The Royal Monastery of Guadalupe in the high-quality look (hq.py, parts.py), laid out in metres: the
# church's Gothic-Mudéjar front of the 15th century between its two towers, up its stair from the square;
# two pointed portals of three orders with their bronze doors, a pier between them, a great tracery
# window over each, the band of brick lozenges and the stepped merlons along its top; the Portería tower
# on its left with its corner turrets and merlons; the clock tower on its right, its clock, belfry and
# tiled spire; the nave behind with its buttresses, windows and crested walls, the baroque camarín with
# its drum, dome and lantern, the Santa Ana tower with its glazed spire, and the monastery's crenellated
# ranges either side; all in honey stone; the terrace, the stair, the square, its fountain, lamps and people.
# Run: blender -b --factory-startup -P guadalupe.py -- guadalupe-1024.png 1024 guadalupe.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(665)
PL = Plan(0.045, origin=(0.0, 7.0))
S = PL.S
M['gdStone'] = cavity(ashlar('gdStone', '#c7ad80', '#b39a70', '#bca274', 0.5, 0.22, S), 0.02, 0.45)
M['gdTrim'] = cavity(material('gdTrim', '#dcc8a2', 0.65, vary='#d0bb93', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.45)
M['gdBrick'] = masonry('gdBrick', '#b3664a', '#d6c4a4', scale=260.0, vary='#a65d42')
M['gdRoof'] = banded(material('gdRoof', '#ad6440', 0.7, vary='#9d5838', vary_scale=12), 'Z', 130.0, strength=0.3)
M['gdGlaze'] = banded(material('gdGlaze', '#3f7c62', 0.3, vary='#356c55', vary_scale=10), 'Z', 150.0, strength=0.4)
M['gdPaving'] = masonry('gdPaving', '#cdbfa6', '#a99b82', scale=170.0, vary='#c2b399')
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def octagon(cx, cy, rv):
    return [(cx + rv * math.cos(math.pi / 8 + k * math.pi / 4), cy + rv * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def bartizan(x, y, z0, z1):
    lathe(f'bartizan{x:.0f}{y:.0f}', M['gdStone'], [(0.0, 0.0), (0.6 * S, 0.4 * S), (1.1 * S, 1.6 * S), (1.1 * S, (z1 - z0) * S), (0.0, (z1 - z0) * S)], PL.p(x, y, z0), segs=16)
    lathe(f'bartizanCap{x:.0f}{y:.0f}', M['gdRoof'], [(1.3 * S, 0.0), (1.3 * S, 0.2 * S), (0.0, 2.6 * S)], PL.p(x, y, z1), segs=16)


def faces(x0, y0, x1, y1):
    """Each face of a box: its middle and outward normal."""
    return (((x0 + x1) / 2, y0, 0.0, -1.0), (x1, (y0 + y1) / 2, 1.0, 0.0), ((x0 + x1) / 2, y1, 0.0, 1.0), (x0, (y0 + y1) / 2, -1.0, 0.0))


TZ = 3.2                                                                                          # the terrace's top
# ------------------------------------------------------------------ the terrace and its stair
K.box('stone', -18.0, -5.0, 17.0, 1.0, -0.2, TZ)
for k in range(7):
    K.box('stone', -10.0, -5.0 - 0.6 * (k + 1), 10.0, -5.0 - 0.6 * k, -0.2, TZ - 0.4 * (k + 1))
for x0, x1 in ((-18.0, -10.2), (10.2, 17.0)):
    K.parapet([(x0 + 0.3, -4.7), (x1 - 0.3, -4.7)], TZ, h=1.0, spacing=0.7, role='trim')

# ------------------------------------------------------------------ the front between the towers
FH = 23.0
K.box('stone', -9.0, 0.0, 9.0, 5.0, -0.2, FH)
for x in (-4.2, 4.2):
    K.portal(x, 0.0, TZ, 3.6, 7.2, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='shade', step=0.35)
    K.gothic_window(x, 0.0, 12.0, 3.4, 5.6, 0.0, -1.0, lights=3, frame='trim')
K.buttress(0.0, 0.0, 0.0, -1.0, 1.0, 1.0, 17.0, steps=2, role='stone')
K.string_course('trim', [(-9.0, 0.0), (9.0, 0.0), (9.0, 5.0), (-9.0, 5.0)], 11.2, out=0.25, h=0.35)
K.relief('brick', 0.0, 0.0, 0.0, -1.0, -0.2, 0.2, [(-9.0, 18.4), (9.0, 18.4), (9.0, 21.4), (-9.0, 21.4)])
for k in range(15):                                                                              # the brick lozenges
    u = -8.4 + 1.2 * k
    K.relief('trim', 0.0, 0.0, 0.0, -1.0, -0.2, 0.32, [(u, 19.3), (u + 0.5, 19.9), (u, 20.5), (u - 0.5, 19.9)])
K.cornice('trim', [(-9.0, 0.0), (9.0, 0.0), (9.0, 5.0), (-9.0, 5.0)], FH, out=0.4, h=0.6)
K.merlons([(-8.6, 0.35), (8.6, 0.35)], FH, closed=False, w=0.9, h=1.3, step=1.5, caps='trim')

# ------------------------------------------------------------------ the Portería tower, left
PX0, PY0, PX1, PY1, PH = -18.0, -2.0, -9.0, 7.0, 30.0
K.box('stone', PX0, PY0, PX1, PY1, -0.2, PH)
K.string_course('trim', [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)], 18.0, out=0.25, h=0.35)
K.cornice('trim', [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)], PH, out=0.5, h=0.8)
for mx, my, nx, ny in faces(PX0, PY0, PX1, PY1):
    K.gothic_window(mx, my, 20.0, 1.7, 4.4, nx, ny, lights=2, frame='trim')
    K.window(mx, my, 10.0, 1.2, 2.4, nx, ny, shape='pointed', frame='trim', glass='glass', depth=0.35)
K.merlons([(PX0 + 0.35, PY0 + 0.35), (PX1 - 0.35, PY0 + 0.35), (PX1 - 0.35, PY1 - 0.35), (PX0 + 0.35, PY1 - 0.35)], PH, w=0.9, h=1.3, step=1.5, caps='trim')
for x, y in ((PX0, PY0), (PX1, PY0), (PX0, PY1)):
    bartizan(x, y, 23.0, 31.6)

# ------------------------------------------------------------------ the clock tower, right
CX0, CY0, CX1, CY1, CH = 9.0, -1.0, 17.0, 7.0, 33.0
K.box('stone', CX0, CY0, CX1, CY1, -0.2, CH)
for z in (12.0, 23.0):
    K.string_course('trim', [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)], z, out=0.25, h=0.35)
K.cornice('trim', [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)], CH, out=0.5, h=0.8)
for mx, my, nx, ny in faces(CX0, CY0, CX1, CY1):
    tx, ty = -ny, nx
    for u in (-1.6, 1.6):
        K.opening('trim', mx + tx * u, my + ty * u, 24.6, 2.2, 5.0, nx, ny, 'pointed', 0.45)
        K.opening('dark', mx + tx * u, my + ty * u, 24.8, 1.6, 4.6, nx, ny, 'pointed', 0.55)
    K.window(mx, my, 14.0, 1.1, 2.6, nx, ny, shape='pointed', frame='trim', glass='glass', depth=0.35)
K.opening('trim', 13.0, CY0, 18.0, 3.4, 3.4, 0.0, -1.0, 'round', 0.45)                           # the clock
K.opening('white', 13.0, CY0, 18.3, 2.8, 2.8, 0.0, -1.0, 'round', 0.55)
K.relief('iron', 13.0, CY0, 0.0, -1.0, 0.25, 0.33, [(-0.08, 19.7), (0.08, 19.7), (0.08, 20.8), (-0.08, 20.8)])
K.relief('iron', 13.0, CY0, 0.0, -1.0, 0.25, 0.33, [(0.0, 19.62), (0.8, 19.62), (0.8, 19.78), (0.0, 19.78)])
K.merlons([(CX0 + 0.35, CY0 + 0.35), (CX1 - 0.35, CY0 + 0.35), (CX1 - 0.35, CY1 - 0.35), (CX0 + 0.35, CY1 - 0.35)], CH, w=0.9, h=1.3, step=1.5, caps='trim')
K.hip('roof', CX0 + 0.9, CY0 + 0.9, CX1 - 0.9, CY1 - 0.9, CH, 7.0, over=0.0)
cylinder('clockFinial', M['iron'], 0.08 * S, 2.6 * S, PL.p(13.0, 3.0, CH + 6.8), segs=6)
lathe('clockBall', M['gold'], [(0.0, 0.0), (0.28 * S, 0.2 * S), (0.28 * S, 0.4 * S), (0.0, 0.6 * S)], PL.p(13.0, 3.0, CH + 7.6), segs=10, smooth=True)

# ------------------------------------------------------------------ the nave, the camarín and the monastery's ranges
NH = 24.0
K.box('stone', -9.0, 5.0, 9.0, 30.0, -0.2, NH)
K.prism_y('roof', 4.8, 30.2, [(-8.6, NH - 0.2), (8.6, NH - 0.2), (0.0, 26.6)])
K.merlons([(-8.65, 5.5), (-8.65, 29.5)], NH, closed=False, w=0.8, h=1.1, step=1.5, caps='trim')
K.merlons([(8.65, 5.5), (8.65, 29.5)], NH, closed=False, w=0.8, h=1.1, step=1.5, caps='trim')
for y in (12.0, 18.0, 24.0):
    K.gothic_window(-9.0, y + 3.0, 12.0, 2.0, 6.4, -1.0, 0.0, lights=2, frame='trim')
for y in (9.0, 15.0, 21.0, 27.0):
    K.buttress(-9.0, y, -1.0, 0.0, 1.2, 1.6, 19.0, steps=3, role='stone')
K.box('stone', -6.0, 30.0, 6.0, 37.0, -0.2, 21.0)                                                 # the camarín
K.cornice('trim', [(-6.0, 30.0), (6.0, 30.0), (6.0, 37.0), (-6.0, 37.0)], 21.0, out=0.5, h=0.8)
lathe('camarinDrum', M['gdStone'], [(4.2 * S, 0.0), (4.2 * S, 4.0 * S)], PL.p(0.0, 33.5, 20.8), segs=16)
K.cornice('trim', octagon(0.0, 33.5, 4.35), 25.0, out=0.4, h=0.6)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    K.opening('dark', 4.2 * math.cos(a), 33.5 + 4.2 * math.sin(a), 21.8, 0.9, 2.2, math.cos(a), math.sin(a), 'round', 0.4)
lathe('camarinDome', M['gdRoof'], [(r * S, z * S) for r, z in ((4.3, 0.0), (4.0, 1.3), (3.0, 2.6), (1.6, 3.5), (0.8, 3.8))], PL.p(0.0, 33.5, 25.0), segs=24, smooth=True)
lathe('camarinLantern', M['gdTrim'], [(0.8 * S, 0.0), (0.8 * S, 1.8 * S), (1.0 * S, 1.8 * S), (1.0 * S, 2.1 * S), (0.0, 2.1 * S)], PL.p(0.0, 33.5, 28.7), segs=8)
lathe('camarinCap', M['gdRoof'], [(1.0 * S, 0.0), (0.0, 1.6 * S)], PL.p(0.0, 33.5, 30.8), segs=8)
SX0, SY0, SX1, SY1, SH = -19.0, 16.0, -12.0, 23.0, 38.0                                         # the Santa Ana tower
K.box('stone', SX0, SY0, SX1, SY1, -0.2, SH)
for z in (14.0, 26.0):
    K.string_course('trim', [(SX0, SY0), (SX1, SY0), (SX1, SY1), (SX0, SY1)], z, out=0.25, h=0.35)
K.cornice('trim', [(SX0, SY0), (SX1, SY0), (SX1, SY1), (SX0, SY1)], SH, out=0.5, h=0.8)
for mx, my, nx, ny in faces(SX0, SY0, SX1, SY1):
    K.opening('trim', mx, my, 30.0, 2.4, 5.0, nx, ny, 'pointed', 0.45)
    K.opening('dark', mx, my, 30.2, 1.8, 4.6, nx, ny, 'pointed', 0.55)
    K.window(mx, my, 19.0, 1.0, 2.6, nx, ny, shape='pointed', frame='trim', glass='glass', depth=0.35)
K.merlons([(SX0 + 0.35, SY0 + 0.35), (SX1 - 0.35, SY0 + 0.35), (SX1 - 0.35, SY1 - 0.35), (SX0 + 0.35, SY1 - 0.35)], SH, w=0.9, h=1.3, step=1.5, caps='trim')
K.hip('glaze', SX0 + 0.9, SY0 + 0.9, SX1 - 0.9, SY1 - 0.9, SH, 9.0, over=0.0)
cylinder('santaAnaFinial', M['iron'], 0.08 * S, 2.4 * S, PL.p(-15.5, 19.5, SH + 8.8), segs=6)
for x0, y0, x1, y1, h in ((-18.0, 7.0, -9.2, 16.0, 18.0), (-18.0, 23.0, -9.2, 32.0, 17.0), (9.2, 7.0, 17.0, 26.0, 17.0)):
    K.box('stone', x0, y0, x1, y1, -0.2, h)
    K.merlons([(x0 + 0.35, y0 + 0.35), (x1 - 0.35, y0 + 0.35), (x1 - 0.35, y1 - 0.35), (x0 + 0.35, y1 - 0.35)], h, w=0.9, h=1.2, step=1.6, caps='trim')
    K.box('roof', x0 + 0.8, y0 + 0.8, x1 - 0.8, y1 - 0.8, h - 0.2, h + 0.3)
    xe, nx = (x0, -1.0) if x0 < 0 else (x1, 1.0)
    for k in range(int((y1 - y0) / 3.0)):
        y = y0 + 1.5 + 3.0 * k
        for z in (6.0, 12.0):
            K.window(xe, y, z, 1.0, 2.2, nx, 0.0, shape='pointed', frame='trim', glass='glass', depth=0.3)

# ------------------------------------------------------------------ the square, its fountain, lamps and people
slab('square', M['gdPaving'], [PL.xy(x, y) for x, y in ((-34.0, -30.0), (34.0, -30.0), (34.0, -4.8), (-34.0, -4.8))], G - 0.003, G, margin=0.005)
F = octagon(0.0, -18.0, 3.2)
K.band('stone', F, -0.2, 0.9, 0.45)
K.solid('water', F, -0.2, 0.6)
lathe('fountainColumn', M['gdTrim'], [(r * S, z * S) for r, z in ((0.6, 0.0), (0.45, 0.4), (0.3, 0.6), (0.3, 2.4), (1.1, 2.7), (1.2, 3.0), (0.25, 3.1), (0.25, 3.9), (0.45, 4.2), (0.0, 4.6))],
      PL.p(0.0, -18.0, 0.6), segs=16, smooth=True)
for x, y in ((-12.0, -10.0), (12.0, -10.0), (-14.0, -22.0), (14.0, -22.0)):
    if PL.r(x, y) < PL.reach - 2.5:
        K.lamp(x, y, 4.2)
K.people([(rng.uniform(-20.0, 20.0), rng.uniform(-26.0, -6.5)) for _ in range(18)], PL.people_scale(), seed=665)

K.build({'stone': M['gdStone'], 'trim': M['gdTrim'], 'brick': M['gdBrick'], 'roof': M['gdRoof'], 'glaze': M['gdGlaze'], 'glass': M['window'],
         'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door'], 'white': M['white'], 'gold': M['gold'], 'iron': M['iron'],
         'water': M['water'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('guadalupe')

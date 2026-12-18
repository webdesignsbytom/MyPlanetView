# The Hospicio Cabañas in the high-quality look (hq.py, parts.py), laid out in metres: Manuel Tolsá's great
# neoclassical hospice in Guadalajara, Mexico, begun in 1805, home of José Clemente Orozco's murals. Its long low
# front of pale cantera stone on a plinth, pilasters between framed windows with their little cornices, the
# cornice and parapet with urns along the roofline; the portico in the middle on its steps, six columns, the
# entablature and pediment, the doorway in its arches; the courtyards behind with their arcades and orange trees,
# the brick terraces of the roofs; the cross-shaped chapel rising over the middle, its front and pediment on the
# entrance patio, and its tall drum, ribbed dome and lantern; the plaza before it with its fountains, trees and
# people. Its twenty-three courtyards are drawn as five, and the whole building much smaller than it is.
# Run: blender -b --factory-startup -P hospicio-cabanas.py -- hospicio-cabanas-1024.png 1024 hospicio-cabanas.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material

setup(top='paving')
rng = random.Random(1805)
PL = Plan(0.044, origin=(0.0, 0.0))
S = PL.S
M['cbStone'] = cavity(ashlar('cbStone', '#dcc6a4', '#cfb894', '#d2bb98', 1.4, 0.5, S, rough=0.88), 0.04, 0.4)
M['cbTrim'] = cavity(material('cbTrim', '#e8d9bd', 0.78, vary='#dccbab', vary_scale=10, bump=0.2, bump_scale=200), 0.03, 0.45)
M['cbRoof'] = masonry('cbRoof', '#b8694a', '#9e5a40', scale=130, rough=0.88, vary='#a95f43')
M['cbDome'] = cavity(material('cbDome', '#d3b98f', 0.7, vary='#c4a97f', vary_scale=8, bump=0.3, bump_scale=200), 0.03, 0.4)
M['cbGlass'] = material('cbGlass', '#4f6873', 0.15, coat=0.6)
M['cbDoor'] = wood_material('cbDoor', '#6b4a2f', '#4b331f')
M['cbWater'] = material('cbWater', '#3d93ad', 0.05, vary='#55a9bf', vary_scale=4, coat=0.8)
M['cbLawn'] = material('cbLawn', '#6f9a45', 0.9, vary='#5f8a3b', vary_scale=40, bump=0.3, bump_scale=300)
M['cbFruit'] = material('cbFruit', '#f0a024', 0.5)
M['cbLeaf'] = material('cbLeaf', '#3f6f35', 0.85, vary='#335f2c', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

X0, X1, Y0, Y1, ZR = -22.0, 22.0, -10.0, 22.0, 7.5                                             # the building, its ranges' top
OUT = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]

# ------------------------------------------------------------------ the ranges round the courtyards, their brick terraces
RANGES = [(X0, Y0, X1, -5.0), (X0, 17.0, X1, Y1), (X0, -5.0, -17.0, 17.0), (17.0, -5.0, X1, 17.0),
          (-9.5, -5.0, -5.0, 17.0), (5.0, -5.0, 9.5, 17.0), (-17.0, 4.5, -9.5, 8.0), (9.5, 4.5, 17.0, 8.0)]
for x0, y0, x1, y1 in RANGES:
    K.box('stone', x0, y0, x1, y1, -0.2, ZR)
    K.box('roof', x0 + 0.1, y0 + 0.1, x1 - 0.1, y1 - 0.1, ZR - 0.02, ZR + 0.15)
K.plinth('trim', OUT, h=1.0, out=0.25)
K.cornice('trim', OUT, ZR, out=0.6, h=0.8)
K.band('stone', offset_outline(OUT, -0.45), ZR, ZR + 0.9, 0.45)                                    # the parapet and its coping
K.band('trim', offset_outline(OUT, -0.5), ZR + 0.9, ZR + 1.1, 0.55)

# ------------------------------------------------------------------ the front and side: pilasters, windows, urns on the parapet
for xa, xb in ((X0, -7.0), (7.0, X1)):
    K.pilasters(xa, Y0, xb, Y0, 5, 1.2, ZR - 0.8, w=0.8, out=0.25, role='trim')
    for k in range(5):
        x = xa + (xb - xa) * (k + 0.5) / 5
        K.window(x, Y0, 2.0, 1.3, 3.6, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice')
K.pilasters(X0, Y1, X0, Y0, 8, 1.2, ZR - 0.8, w=0.8, out=0.25, role='trim')
for k in range(8):
    K.window(X0, Y1 - 4.0 * (k + 0.5), 2.0, 1.3, 3.6, -1.0, 0.0, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice')
URNS = [(x, Y0 + 0.22) for x in (-22.0 + 0.22, -19.0, -16.0, -13.0, -10.0, -7.0, 7.0, 10.0, 13.0, 16.0, 19.0, 22.0 - 0.22)] + \
       [(X0 + 0.22, y) for y in (-6.0, -2.0, 2.0, 6.0, 10.0, 14.0, 18.0, 22.0 - 0.22)]
for k, (x, y) in enumerate(URNS):
    lathe(f'urn{k}', M['cbTrim'], [(r * S, z * S) for r, z in ((0.3, 0.0), (0.3, 0.15), (0.14, 0.3), (0.32, 0.6), (0.3, 0.85), (0.12, 1.05), (0.0, 1.25))],
          PL.p(x, y, ZR + 1.1), segs=12, smooth=True)

# ------------------------------------------------------------------ the portico: steps, six columns, entablature, pediment, doorway
K.prism_x('trim', -7.0, 7.0, [(-10.0, -0.2), (-15.8, -0.2), (-15.8, 0.2), (-15.2, 0.2), (-15.2, 0.4), (-14.6, 0.4), (-14.6, 0.6), (-10.0, 0.6)])
K.colonnade(-5.5, -13.6, 5.5, -13.6, 6, 0.6, 7.6, 0.42, M['cbStone'], cap_mat=M['cbTrim'], name='portico')
K.box('trim', -6.4, -14.4, 6.4, -10.05, 8.15, 9.45)
K.box('stone', -6.4, -14.3, 6.4, -10.05, 9.44, 9.46)
K.prism_y('roof', -14.3, -10.05, [(-6.4, 9.45), (6.4, 9.45), (0.0, 11.95)])
K.pediment(-6.4, -14.4, 6.4, -14.4, 9.45, 2.5, out=0.5, role='trim', fill='stone')
K.portal(0.0, Y0, 0.6, 2.4, 4.4, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='stone', door='door', step=0.35)
for x in (-3.8, 3.8):
    K.window(x, Y0, 2.6, 1.2, 3.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True)

# ------------------------------------------------------------------ the chapel: its cross, front, pediment, drum, ribbed dome and lantern
CROSS = [(-5.0, 4.0), (5.0, 4.0), (5.0, 8.0), (9.3, 8.0), (9.3, 12.5), (5.0, 12.5), (5.0, 17.0), (-5.0, 17.0), (-5.0, 12.5), (-9.3, 12.5), (-9.3, 8.0), (-5.0, 8.0)]
ZC = 11.5
K.solid('stone', CROSS, -0.2, ZC)
K.solid('roof', offset_outline(CROSS, -0.3), ZC - 0.02, ZC + 0.15)
K.cornice('trim', CROSS, ZC, out=0.5, h=0.8)
K.portal(0.0, 4.0, 0.0, 2.2, 4.0, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='stone', door='door', step=0.35)
K.window(0.0, 4.0, 6.6, 1.6, 3.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, hood='pediment')
K.pediment(-5.2, 4.0, 5.2, 4.0, ZC, 2.2, out=0.45, role='trim', fill='stone')
for sx in (-1, 1):
    K.window(sx * 9.3, 10.25, 8.0, 1.3, 2.4, sx, 0.0, shape='round', frame='trim', glass='glass', sill=True)
lathe('domeBase', M['cbTrim'], [(4.7 * S, 0.0), (4.7 * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(0.0, 10.25, ZC + 0.1), segs=8)
K.dome(0.0, 10.25, ZC + 0.95, 4.0, 4.6, M['cbDome'], ribs=16, rib_mat=M['cbTrim'], drum=6.0, drum_mat=M['cbStone'], cornice_mat=M['cbTrim'], drum_windows=8,
       frame='trim', glass='glass', lantern_mat=M['cbTrim'], finial='ball', finial_mat=M['cbTrim'], name='dome')

# ------------------------------------------------------------------ the courtyards: arcades, orange trees, a fountain in the patio
YARDS = [(-17.0, -5.0, -9.5, 4.5), (-17.0, 8.0, -9.5, 17.0), (9.5, -5.0, 17.0, 4.5), (9.5, 8.0, 17.0, 17.0), (-5.0, -5.0, 5.0, 4.0)]
AD = 1.5
for k, (x0, y0, x1, y1) in enumerate(YARDS):
    inner = [(x0 + AD, y0 + AD), (x1 - AD, y0 + AD), (x1 - AD, y1 - AD), (x0 + AD, y1 - AD)]
    K.band('roof', inner, 4.2, 4.55, AD)
    K.band('trim', inner, 3.95, 4.2, 0.12)
    for (ax, ay), (bx, by) in zip(inner, inner[1:] + inner[:1]):
        n = max(1, round(math.hypot(bx - ax, by - ay) / 2.1))
        for j in range(n):
            t = j / n
            K.colonnade(ax + (bx - ax) * t, ay + (by - ay) * t, ax + (bx - ax) * t, ay + (by - ay) * t, 1, 0.0, 3.95, 0.24, M['cbTrim'], name=f'arc{k}_{ax:.0f}{ay:.0f}{j}')
    for j in range(int((x1 - x0) / 2.1)):                                                          # windows over the arcade, on the walls in view
        K.window(x0 + (x1 - x0) * (j + 0.5) / int((x1 - x0) / 2.1), y1, 4.95, 0.8, 1.5, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, bars=False)
    for j in range(int((y1 - y0) / 2.1)):
        K.window(x1, y0 + (y1 - y0) * (j + 0.5) / int((y1 - y0) / 2.1), 4.95, 0.8, 1.5, -1.0, 0.0, shape='rect', frame='trim', glass='glass', sill=True, bars=False)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if k < 4:
        slab(f'yardLawn{k}', M['cbLawn'], [PL.xy(cx + sx * 1.3, cy + sy * 1.9) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], G - 0.002, G + 0.0012, margin=0.006, ground=False)
        K.orange_tree(cx, cy, h=5.4, r=1.5, name=f'orange{k}')
    else:
        lathe('patioBasin', M['cbTrim'], [(1.6 * S, 0.0), (1.6 * S, 0.6 * S), (1.3 * S, 0.6 * S), (1.3 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(cx, cy, 0.0), segs=24)
        lathe('patioWater', M['cbWater'], [(1.32 * S, 0.4 * S), (1.32 * S, 0.52 * S), (0.0, 0.52 * S)], PL.p(cx, cy, 0.0), segs=24)
        lathe('patioSpout', M['cbTrim'], [(0.25 * S, 0.0), (0.2 * S, 1.2 * S), (0.35 * S, 1.4 * S), (0.0, 1.6 * S)], PL.p(cx, cy, 0.5), segs=12, smooth=True)

# ------------------------------------------------------------------ the plaza: two fountains, trees, people
for k, x in enumerate((-12.0, 12.0)):
    y = -21.0
    lathe(f'basin{k}', M['cbTrim'], [(3.2 * S, -0.2 * S), (3.2 * S, 0.7 * S), (2.9 * S, 0.7 * S), (2.9 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(x, y, 0.0), segs=32)
    lathe(f'water{k}', M['cbWater'], [(2.92 * S, 0.45 * S), (2.92 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(x, y, 0.0), segs=32)
    lathe(f'tier{k}', M['cbTrim'], [(r * S, z * S) for r, z in ((0.5, 0.5), (0.35, 1.4), (1.3, 1.6), (1.3, 1.8), (0.3, 1.9), (0.25, 2.6), (0.5, 2.8), (0.0, 3.1))],
          PL.p(x, y, 0.0), segs=24, smooth=True)
    for j in range(10):                                                                            # the jets falling into the basin
        a = j * math.pi / 5
        tube(f'jet{k}{j}', M['cbWater'], [PL.p(x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), 3.0), PL.p(x + 1.4 * math.cos(a), y + 1.4 * math.sin(a), 3.4),
                                          PL.p(x + 2.4 * math.cos(a), y + 2.4 * math.sin(a), 0.6)], 0.07 * S)
LEAVES = []
for k, (x, y) in enumerate(((-22.0, -18.0), (-19.0, -26.0), (21.0, -18.0), (18.0, -26.0), (-27.0, -6.0), (27.0, -6.0))):
    if PL.r(x, y) + 3.0 > PL.reach - 0.5:
        continue
    tube(f'trunk{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x, y, 3.0)], 0.3 * S)
    for j in range(14):
        LEAVES.append((PL.p(x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.8, 1.8), 4.6 + rng.uniform(-0.8, 1.2)).to_tuple(), rng.uniform(0.8, 1.2) * S, 0.8))
blob_cloud('plazaTrees', M['cbLeaf'], LEAVES, subdivisions=3)
K.people([(rng.uniform(-18.0, 18.0), rng.uniform(-27.0, -16.5)) for _ in range(9)] + [(-1.5, -15.0), (2.0, -16.0)], PL.people_scale(), seed=1805)

K.build({'stone': M['cbStone'], 'trim': M['cbTrim'], 'roof': M['cbRoof'], 'glass': M['cbGlass'], 'door': M['cbDoor'], 'dark': M['shadow'], 'fruit': M['cbFruit']})
render('hospicio-cabanas')

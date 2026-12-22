# Nelson's Dockyard, Antigua, in the high-quality look (hq.py, parts.py), laid out in metres: English
# Harbour's Georgian dockyard. The Boat House pillars, two rows of massive stone piers that held up the sail
# loft, standing out into the water; the Copper and Lumber Store behind, its ground floor of stone arches,
# brick above with white sashes under a hipped roof of grey shingles; the quay's stones, a capstan, palms and
# a great tree, yachts on the harbour, people.
# The ground is one piece with the base (ground_tile): the harbour runs out over the edge.
# Run: blender -b --factory-startup -P nelsons-dockyard.py -- nelsons-dockyard-1024.png 1024 nelsons-dockyard.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5501)
PL = Plan(0.062, origin=(0.0, 0.0))
S = PL.S
M['ndStone'] = masonry('ndStone', '#a89a85', '#857866', scale=30, rough=0.9, vary='#9a8c77')
M['ndBrick'] = masonry('ndBrick', '#a4603f', '#c4b39a', scale=90, rough=0.85, vary='#955638')
M['ndTrim'] = material('ndTrim', '#f0ede6', 0.7, vary='#e6e2da', vary_scale=9)
M['ndShingle'] = banded(material('ndShingle', '#6d6c6a', 0.8, vary='#636260', vary_scale=10, bump=0.4, bump_scale=160), 'Z', 1.0 / (0.25 * S), strength=0.3)
M['ndQuay'] = masonry('ndQuay', '#b3a893', '#8d8371', scale=50, rough=0.85, vary='#a79c87')
M['ndLawn'] = material('ndLawn', '#79a74b', 0.9, vary='#6d9a44', vary_scale=8, bump=0.3, bump_scale=240)
M['ndWater'] = material('ndWater', '#2b8a97', 0.08, vary='#3797a3', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)
M['ndLeaf'] = material('ndLeaf', '#4f8c37', 0.8, vary='#5d9a40', vary_scale=14)
M['ndHull'] = material('ndHull', '#f2f1ee', 0.4, coat=0.4)
M['ndHull2'] = material('ndHull2', '#24365c', 0.4, coat=0.4)
M['ndMast'] = material('ndMast', '#d9d8d4', 0.4, metallic=0.5)
M['trunk'] = material('ndTrunk', '#8a6a48', 0.9)
Z0 = 0.06
QUAY_Y = -6.0                   # the quay's edge
WATER = Z0 - 1.4                # the harbour, below the quay


def in_water(mx, my):
    return my < QUAY_Y


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if in_water(mx, my):
        return 3
    if my < QUAY_Y + 5.0 or (-17.0 < mx < 17.0 and my < 2.6):
        return 0
    return 1


land = ground_tile(lambda x, y: (WATER if in_water(x / S + PL.ox, y / S + PL.oy) else Z0) * S, [M['ndQuay'], M['ndLawn'], M['ndStone'], M['ndWater']], pick,
                   rings=340, segs=960, side=lambda z, x, y: 3 if in_water(x / S + PL.ox, y / S + PL.oy) else 2)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the Boat House pillars: two rows of piers out into the water
PX = (-4.6, 4.6)
for k in range(5):
    y = -15.0 + k * 3.6
    for x in PX:
        z0 = WATER - 0.5 if in_water(x, y - 1.0) else Z0 - 0.3
        K.box('stone', x - 0.8, y - 0.8, x + 0.8, y + 0.8, z0, Z0 + 5.2)
        K.box('quay', x - 0.95, y - 0.95, x + 0.95, y + 0.95, Z0 + 5.2, Z0 + 5.55)
for x in PX:
    K.box('quay', x - 1.0, -16.0, x + 1.0, QUAY_Y, WATER - 0.5, WATER + 0.25)
QX = math.sqrt(max(0.0, ((PLINTH_R - 0.03) / S) ** 2 - (QUAY_Y - PL.oy) ** 2))
K.box('quay', PL.ox - QX, QUAY_Y - 0.45, PL.ox + QX, QUAY_Y + 0.35, WATER - 0.5, Z0 + 0.03)      # the quay's edge

# ------------------------------------------------------------------ the Copper and Lumber Store: stone arches below, brick above, the roof
SX0, SX1, SY0, SY1 = -15.0, 15.0, 3.0, 13.0
Z1, Z2 = Z0 + 4.2, Z0 + 8.6
K.box('stone', SX0, SY0, SX1, SY1, Z0 - 0.3, Z1)
K.box('brick', SX0, SY0, SX1, SY1, Z1, Z2)
OUT = [(SX0, SY0), (SX1, SY0), (SX1, SY1), (SX0, SY1)]
K.string_course('trim', OUT, Z1, out=0.15, h=0.3)
K.cornice('trim', OUT, Z2, out=0.45, h=0.5)
for k in range(9):
    x = SX0 + 1.8 + k * (SX1 - SX0 - 3.6) / 8
    K.opening('shade', x, SY0, Z0, 2.0, 3.3, 0.0, -1.0, 'round', 0.5)
    K.window(x, SY0, Z1 + 1.1, 1.1, 2.2, 0.0, -1.0, 'rect', frame='trim', sill=True, bars=True)
for y in (SY0 + 3.0, SY1 - 3.0):
    for x, nx in ((SX0, -1.0), (SX1, 1.0)):
        K.opening('shade', x, y, Z0, 2.0, 3.3, nx, 0.0, 'round', 0.5)
        K.window(x, y, Z1 + 1.1, 1.1, 2.2, nx, 0.0, 'rect', frame='trim', sill=True, bars=True)
K.hip('roof', SX0 - 0.3, SY0 - 0.3, SX1 + 0.3, SY1 + 0.3, Z2 + 0.5, 4.6, over=0.0)
for x in (-8.0, 8.0):
    K.chimney(x, (SY0 + SY1) / 2 + 2.0, Z2 + 3.0, 3.2, 1.0, 'brick')

# ------------------------------------------------------------------ the capstan, palms and the great tree, yachts, people
lathe('capstan', M['ndStone'], [(0.6 * S, 0.0), (0.45 * S, 0.3 * S), (0.4 * S, 1.0 * S), (0.6 * S, 1.2 * S), (0.0, 1.25 * S)], PL.p(9.0, -3.0, Z0), segs=12)
for k, (x, y, h) in enumerate(((-11.0, -1.5, 9.0), (12.5, 0.0, 9.5), (-17.0, 6.0, 8.5), (17.5, 8.0, 9.0))):
    K.palm(x, y, h, Z0, name=f'palm{k}')
p = PL.p(-6.0, 17.0, Z0)
tree('bigTree', p.x, p.y, h=0.62, r=0.28, z=p.z, mat='ndLeaf')
for k, (bx, by, a, hull) in enumerate(((-13.0, -11.5, 0.25, 'hull'), (12.0, -12.0, -0.2, 'hull2'))):
    shape = [(-5.0, 0.0), (-3.6, -1.4), (3.2, -1.4), (5.6, 0.0), (3.2, 1.4), (-3.6, 1.4)]
    pts = [(bx + x * math.cos(a) - y * math.sin(a), by + x * math.sin(a) + y * math.cos(a)) for x, y in shape]
    K.solid(hull, pts, WATER - 0.3, WATER + 1.1)
    K.solid('trim', [(bx + 0.8 * (x * math.cos(a) - y * math.sin(a)), by + 0.8 * (x * math.sin(a) + y * math.cos(a))) for x, y in shape[1:5]], WATER + 1.1, WATER + 1.7)
    cylinder(f'mast{k}', M['ndMast'], 0.1 * S, 12.0 * S, PL.p(bx, by, WATER + 1.1), segs=8)
K.people([(-1.0, -4.0, Z0), (1.5, -2.5, Z0), (6.0, -1.0, Z0), (-7.0, 0.5, Z0), (-12.0, 1.5, Z0), (4.0, 1.8, Z0)], PL.people_scale() * 0.8, seed=5501)
K.build({'stone': M['ndStone'], 'brick': M['ndBrick'], 'trim': M['ndTrim'], 'roof': M['ndShingle'], 'quay': M['ndQuay'], 'hull': M['ndHull'],
         'hull2': M['ndHull2'], 'palm': M['ndLeaf'], 'shade': M['shadow'], 'glass': M['shadow']})

# turned so the rows of pillars run across the view, the store's arcaded front beyond them
R = Matrix.Rotation(math.radians(-46.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('nelsons-dockyard')

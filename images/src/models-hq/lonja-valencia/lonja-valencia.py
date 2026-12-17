# The Lonja de la Seda in the high-quality look (hq.py, parts.py), laid out in metres: Valencia's Gothic
# silk exchange in coursed golden stone on the Plaza del Mercado; the Contract Hall's front with its
# great portal in its orders, the tall traceried windows, the plinth and string courses, the corner
# buttresses and the crown of merlons with their little pointed caps round its flat roof; the square
# tower in the middle, its string courses, framed windows and its own crown; the Consulate of the Sea,
# its doorway, framed windows with their hoods, the row of medallions and the Renaissance gallery of
# round arches on slender columns under its merlons; the walled courtyard of orange trees behind with
# its fountain and paths; a few of the old town's houses beside it with their balconies and shutters,
# orange trees and lamps in the square, and people. The gargoyles, the carved figures and the heads in
# the medallions are sculpture and are left out, so the medallions stand empty.
# Run: blender -b --factory-startup -P lonja-valencia.py -- lonja-valencia-1024.png 1024 lonja-valencia.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1482)
PL = Plan(0.033, origin=(2.0, 12.0))
S = PL.S
M['lvSquare'] = masonry('lvSquare', '#cfc6b6', '#ada392', scale=160.0, vary='#c5bcab')
bpy.data.objects['turf'].data.materials[0] = M['lvSquare']
M['lvStone'] = cavity(ashlar('lvStone', '#d8b077', '#c09a63', '#cfa66d', 1.4, 0.55, S), 0.02, 0.35)
M['lvLight'] = material('lvLight', '#e6c48f', 0.6, vary='#dab680', vary_scale=14, bump=0.1, bump_scale=200)
M['lvTerrace'] = masonry('lvTerrace', '#b8866a', '#9a6e55', scale=260.0, vary='#ad7c60')
M['lvHouseA'] = cavity(ashlar('lvHouseA', '#ead7b6', '#d3bf9c', '#ddc9a6', 1.2, 0.5, S), 0.02, 0.25)
M['lvHouseB'] = cavity(ashlar('lvHouseB', '#dbb4a0', '#c39c88', '#cfa792', 1.2, 0.5, S), 0.02, 0.25)
M['lvTile'] = banded(material('lvTile', '#b9674a', 0.7, vary='#a95c41', vary_scale=12), 'Z', 140.0, strength=0.3)
M['lvShutter'] = material('lvShutter', '#3f6f56', 0.6)
M['lvIron'] = material('lvIron', '#2c2a28', 0.5, metallic=0.4)
M['lvOrange'] = material('lvOrange', '#f08a24', 0.5)
M['lvGarden'] = material('lvGarden', '#b79a72', 0.9, vary='#a98d66', vary_scale=20, bump=0.2, bump_scale=300)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the Contract Hall
HX0, HX1, HY1, HZ = -32.0, 0.0, 21.0, 17.0
HALL = [(HX0, 0.0), (HX1, 0.0), (HX1, HY1), (HX0, HY1)]
K.solid('stone', HALL, -0.2, HZ)
K.plinth('light', HALL, h=1.0, out=0.3)
K.string_course('light', HALL, 5.4, out=0.25, h=0.35)
K.string_course('light', HALL, 13.0, out=0.3, h=0.5)
K.cornice('light', HALL, HZ + 0.1, out=0.5, h=0.8)
slab('hallTerrace', M['lvTerrace'], [PL.xy(x, y) for x, y in ((HX0 + 0.8, 0.8), (HX1 - 0.8, 0.8), (HX1 - 0.8, HY1 - 0.8), (HX0 + 0.8, HY1 - 0.8))],
     PL.p(0, 0, HZ - 0.4).z, PL.p(0, 0, HZ + 0.25).z)
K.merlons(HALL, HZ + 0.1, closed=True, step=1.7, role='stone', caps='light')
K.portal(-16.0, 0.0, 0.0, 3.4, 7.0, 0.0, -1.0, orders=5, shape='pointed', frame='light', inner='stone', step=0.45)
for x in (-26.5, -5.5):
    K.gothic_window(x, 0.0, 6.4, 3.2, 8.8, 0.0, -1.0, lights=3, frame='light')
    K.portal(x, 0.0, 0.0, 1.7, 3.6, 0.0, -1.0, orders=2, shape='pointed', frame='light', inner='stone', step=0.3)
for k in range(4):
    K.gothic_window(HX0, 3.0 + 5.0 * k, 6.4, 2.4, 8.2, -1.0, 0.0, lights=2, frame='light')
for x in (HX0, HX1):
    K.buttress(x, 0.0, 0.0, -1.0, 1.8, 1.2, HZ - 0.8, steps=2, role='light')
for y in (8.0, 16.0):
    K.buttress(HX0, y, -1.0, 0.0, 1.4, 1.0, HZ - 0.8, steps=2, role='light')

# ------------------------------------------------------------------ the tower
TX0, TX1, TY0, TY1, TZ = 0.0, 10.0, -0.8, 10.0, 31.0
TOWER = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.solid('stone', TOWER, -0.2, TZ)
K.plinth('light', TOWER, h=1.0, out=0.3)
for z in (5.4, 13.0, 19.6, 25.0):
    K.string_course('light', TOWER, z, out=0.25, h=0.35)
K.cornice('light', TOWER, TZ + 0.1, out=0.5, h=0.8)
K.merlons(TOWER, TZ + 0.1, closed=True, step=1.6, role='stone', caps='light')
TOWER_FACES = ((0.0, -1.0, (TX0 + TX1) / 2, TY0), (1.0, 0.0, TX1, (TY0 + TY1) / 2), (-1.0, 0.0, TX0, (TY0 + TY1) / 2))
for z, w, h in ((14.2, 1.4, 3.4), (20.6, 1.4, 3.4), (26.0, 1.8, 3.4)):
    for nx, ny, px, py in TOWER_FACES:
        K.gothic_window(px, py, z, w, h, nx, ny, lights=1 if w < 1.7 else 2, frame='light')
for nx, ny, px, py in TOWER_FACES[1:]:                                                            # the ground floor's sides (the door is in front)
    K.gothic_window(px, py, 1.4, 1.6, 3.4, nx, ny, lights=1, frame='light')
K.portal((TX0 + TX1) / 2, TY0, 0.0, 1.6, 3.4, 0.0, -1.0, orders=2, shape='pointed', frame='light', inner='stone', step=0.3)

# ------------------------------------------------------------------ the Consulate of the Sea and its gallery
CX0, CX1, CY1, CZ = 10.0, 34.0, 15.0, 15.0
CONS = [(CX0, 0.0), (CX1, 0.0), (CX1, CY1), (CX0, CY1)]
K.solid('stone', CONS, -0.2, CZ)
K.plinth('light', CONS, h=1.0, out=0.3)
K.string_course('light', CONS, 4.6, out=0.25, h=0.35)
K.string_course('light', CONS, 10.4, out=0.3, h=0.5)
K.cornice('light', CONS, CZ + 0.1, out=0.5, h=0.8)
slab('consulateTerrace', M['lvTerrace'], [PL.xy(x, y) for x, y in ((CX0 + 0.8, 0.8), (CX1 - 0.8, 0.8), (CX1 - 0.8, CY1 - 0.8), (CX0 + 0.8, CY1 - 0.8))],
     PL.p(0, 0, CZ - 0.4).z, PL.p(0, 0, CZ + 0.25).z)
K.merlons([(CX0, 0.0), (CX1, 0.0), (CX1, CY1)], CZ + 0.1, closed=False, step=1.7, role='stone', caps='light')
K.portal(22.0, 0.0, 0.0, 2.4, 4.2, 0.0, -1.0, orders=2, shape='round', frame='light', inner='stone', step=0.35)
for k in range(4):
    x = CX0 + 24.0 * (k + 0.5) / 4
    if abs(x - 22.0) > 2.0:
        K.window(x, 0.0, 1.4, 1.4, 2.4, 0.0, -1.0, frame='light')
    K.window(x, 0.0, 5.6, 1.8, 3.2, 0.0, -1.0, frame='light', hood='cornice')
for k in range(3):
    K.window(CX1, 3.0 + 4.5 * k, 5.6, 1.8, 3.2, 1.0, 0.0, frame='light', hood='cornice')
for k in range(12):                                                                                 # the row of empty medallions
    x = CX0 + 24.0 * (k + 0.5) / 12
    K.opening('light', x, 0.0, 9.0, 0.9, 0.9, 0.0, -1.0, 'round', 0.3)
    K.opening('stone', x, 0.0, 9.15, 0.6, 0.6, 0.0, -1.0, 'round', 0.4)
K.row('dark', CX0, 0.0, CX1, 0.0, 12, 11.2, 1.1, 2.8, 'round', 0.45)                                  # the gallery's round arches on their columns
K.colonnade(CX0 + 1.0, -0.15, CX1 - 1.0, -0.15, 13, 11.0, 3.2, 0.16, M['lvLight'], name='galleryColumns')
K.row('dark', CX1, 1.0, CX1, CY1 - 1.0, 7, 11.2, 1.1, 2.8, 'round', 0.45)

# ------------------------------------------------------------------ the courtyard of orange trees
YX0, YX1, YY0, YY1 = -4.0, 34.0, 15.0, 33.0
for x0, y0, x1, y1 in ((YX0, YY1 - 0.4, YX1, YY1 + 0.4), (YX1 - 0.4, YY0, YX1 + 0.4, YY1), (YX0 - 0.4, HY1, YX0 + 0.4, YY1)):
    K.box('stone', x0, y0, x1, y1, -0.2, 4.6)
K.merlons([(YX0, YY1), (YX1, YY1), (YX1, YY0)], 4.6, closed=False, step=2.0, role='stone', caps='light')
slab('garden', M['lvGarden'], [PL.xy(x, y) for x, y in ((YX0 + 0.4, HY1), (TX0, HY1), (TX0, TY1), (CX0, TY1), (CX0, CY1), (YX1 - 0.4, CY1), (YX1 - 0.4, YY1 - 0.4),
                                                        (YX0 + 0.4, YY1 - 0.4))], G - 0.003, G)
slab('gardenPath', M['lvSquare'], [PL.xy(x, y) for x, y in ((0.0, 25.7), (YX1 - 0.4, 25.7), (YX1 - 0.4, 27.3), (0.0, 27.3))], G - 0.0025, G + 0.0004)
for i in range(4):
    for j, y in enumerate((19.0, 23.5, 30.0)):
        K.orange_tree(4.0 + 8.5 * i, y, h=5.0, r=1.9, name=f'courtOrange{i}{j}')
lathe('fountain', M['lvLight'], [(2.2 * S, 0.0), (2.2 * S, 0.7 * S), (1.9 * S, 0.7 * S), (1.9 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(15.0, 26.5, -0.1), segs=8)
lathe('fountainWater', M['water'], [(1.9 * S, 0.0), (0.0, 0.0)], PL.p(15.0, 26.5, 0.62), segs=8)
lathe('fountainPillar', M['lvLight'], [(0.3 * S, 0.0), (0.3 * S, 1.6 * S), (0.7 * S, 1.7 * S), (0.0, 1.9 * S)], PL.p(15.0, 26.5, 0.0), segs=12)

# ------------------------------------------------------------------ the old town's houses beside it, orange trees and lamps in the square, people
K.house(-40.5, 3.0, -34.5, 18.0, 16.0, 'houseA', roof='tile', trim='light', front=(0.0, -1.0), roof_kind='hip', shutters='shutter', storey=3.4)
K.house(36.0, 0.0, 43.0, 13.0, 13.0, 'houseB', roof='tile', trim='light', front=(0.0, -1.0), roof_kind='hip', shutters='shutter', storey=3.4)
K.house(36.0, 14.0, 42.0, 24.0, 15.0, 'houseA', roof='tile', trim='light', front=(-1.0, 0.0), roof_kind='hip', shutters='shutter', storey=3.4)
for x0, x1, y0, top in ((-40.5, -34.5, 3.0, 16.0), (36.0, 43.0, 0.0, 13.0)):
    for z in [4.2 + 3.4 * k for k in range(int((top - 4.4) / 3.4))]:
        for k in range(2):
            K.balcony(x0 + (x1 - x0) * (k + 0.5) / 2, y0, z - 0.2, 1.8, 0.0, -1.0, depth=0.9, slab='light', rail='iron')
for x, y in ((-28.0, -14.0), (-6.0, -16.0), (16.0, -14.0), (30.0, -18.0)):
    K.orange_tree(x, y, h=5.5, r=2.1, name=f'squareOrange{x:.0f}')
for x in (-22.0, 4.0, 26.0):
    K.lamp(x, -8.0, 4.2)
K.people([(rng.uniform(-34.0, 34.0), rng.uniform(-30.0, -3.0)) for _ in range(18)], PL.people_scale(), seed=1482)

K.build({'stone': M['lvStone'], 'light': M['lvLight'], 'houseA': M['lvHouseA'], 'houseB': M['lvHouseB'], 'tile': M['lvTile'], 'shutter': M['lvShutter'],
         'iron': M['lvIron'], 'glass': M['window'], 'door': M['door'], 'dark': M['shadow'], 'fruit': M['lvOrange'],
         'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-5.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('lonja-valencia')

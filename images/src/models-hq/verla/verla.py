# Verla Groundwood and Board Mill in the high-quality look (hq.py, parts.py), laid out in metres: the
# red-brick board mill of 1892 on the Verla rapids, three storeys of round-arched windows between brick
# lesenes on a granite plinth, its stair tower and the grinding hall by the weir; the stone weir with its
# sluice posts and the white water below it; the wooden drying house in Falu red with white trim and its
# louvred upper storey; the wooden bridge over the river; the riverside path, the pine forest round it
# and people.
# Run: blender -b --factory-startup -P verla.py -- verla-1024.png 1024 verla.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(445)
PL = Plan(0.045, origin=(0.0, 4.0))
S = PL.S
M['vBrick'] = cavity(masonry('vBrick', '#a2513a', '#7d3c2b', scale=230.0, vary='#93472f'), 0.02, 0.45)
M['vBrickDark'] = cavity(masonry('vBrickDark', '#83402d', '#653022', scale=230.0, vary='#773a28'), 0.02, 0.45)
M['vGranite'] = cavity(masonry('vGranite', '#8d8a85', '#6f6c67', scale=70.0, vary='#84817b'), 0.02, 0.45)
M['vRoof'] = banded(material('vRoof', '#3c3b3a', 0.55, vary='#353433', vary_scale=14), 'X', 1.0 / (0.5 * S), strength=0.15)
M['vFalu'] = banded(material('vFalu', '#8e2f22', 0.85, vary='#82291e', vary_scale=14), 'X', 1.0 / (0.25 * S), strength=0.12)
M['vLouvre'] = banded(material('vLouvre', '#5a2219', 0.85), 'Z', 1.0 / (0.2 * S), strength=0.35)
M['vWhite'] = material('vWhite', '#efebe3', 0.7)
M['vWood'] = material('vWood', '#7a5a3c', 0.8, vary='#6d5035', vary_scale=20)
M['vFoam'] = material('vFoam', '#f4f6f6', 0.5)
M['vRiver'] = material('vRiver', '#3f5c66', 0.12, vary='#4a6872', vary_scale=8, bump=0.05, bump_scale=30)
M['vPath'] = material('vPath', '#c2b59a', 0.9, vary='#b5a88d', vary_scale=40, bump=0.1, bump_scale=300)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def poly(x0, y0, x1, y1):
    return [PL.xy(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the river, its banks and the path
slab('river', M['vRiver'], poly(-60.0, -8.0, 60.0, 5.0), G - 0.003, G + 0.002, margin=0.02)
slab('quay', M['vGranite'], poly(-60.0, 5.0, 60.0, 7.6), G - 0.003, PL.p(0, 0, 0.6).z, margin=0.02)
slab('bankS', M['vGranite'], poly(-60.0, -9.0, 60.0, -8.0), G - 0.003, PL.p(0, 0, 0.5).z, margin=0.02)
slab('pathS', M['vPath'], poly(-60.0, -12.0, 60.0, -9.0), G - 0.003, G + 0.0015, margin=0.02)

# ------------------------------------------------------------------ the board mill
MX0, MX1, MY0, MY1 = -22.0, 8.0, 8.0, 20.0
MH = 12.5
MILL = rect(MX0, MY0, MX1, MY1)
K.box('brick', MX0, MY0, MX1, MY1, -0.2, MH)
K.band('granite', MILL, -0.2, 1.2, 0.25)
K.string_course('brickDark', MILL, 4.6, out=0.2, h=0.3)
K.string_course('brickDark', MILL, 8.6, out=0.2, h=0.3)
K.cornice('brickDark', MILL, MH, out=0.6, h=0.9)
K.prism_x('roof', MX0 - 0.5, MX1 + 0.5, [(MY0 - 0.7, MH - 0.1), (MY1 + 0.7, MH - 0.1), (14.0, MH + 5.0)])
K.relief('brick', MX1, 14.0, 1.0, 0.0, -0.4, 0.0, [(-6.0, MH), (6.0, MH), (0.0, MH + 4.6)])
K.relief('brick', MX0, 14.0, -1.0, 0.0, -0.4, 0.0, [(6.0, MH), (-6.0, MH), (0.0, MH + 4.6)])
K.pilasters(MX0, MY0, -9.5, MY0, 4, 1.2, MH - 0.6, w=0.7, out=0.25, role='brickDark', capitals=False)
K.pilasters(-2.5, MY0, MX1, MY0, 3, 1.2, MH - 0.6, w=0.7, out=0.25, role='brickDark', capitals=False)
K.pilasters(MX0, MY1, MX0, MY0, 3, 1.2, MH - 0.6, w=0.7, out=0.25, role='brickDark', capitals=False)
FRONT_BAYS = [MX0 + 1.5625 + 3.125 * k for k in range(4)] + [-0.75 + 3.5 * k for k in range(3)]
for z, h in ((1.8, 2.4), (5.4, 2.6), (9.4, 2.4)):
    for x in FRONT_BAYS:
        K.window(x, MY0, z, 1.3, h, 0.0, -1.0, shape='round')
    for y in (10.0, 14.0, 18.0):
        K.window(MX0, y, z, 1.3, h, -1.0, 0.0, shape='round')

TX0, TX1, TY0, TY1 = -9.5, -2.5, 6.5, 13.0                                                     # the stair tower
TOWER = rect(TX0, TY0, TX1, TY1)
K.box('brick', TX0, TY0, TX1, TY1, -0.2, MH + 6.0)
K.band('granite', TOWER, -0.2, 1.2, 0.25)
K.string_course('brickDark', TOWER, MH, out=0.2, h=0.3)
K.cornice('brickDark', TOWER, MH + 6.0, out=0.5, h=0.8)
K.hip('roof', TX0, TY0, TX1, TY1, MH + 5.9, 4.5, over=0.6)
K.portal(-6.0, TY0, 0.0, 2.2, 3.4, 0.0, -1.0, orders=1, shape='round')
for z in (5.4, 9.4, MH + 1.8):
    K.window(-6.0, TY0, z, 1.4, 2.6, 0.0, -1.0, shape='round')
    K.window(TX0, 9.8, z, 1.2, 2.4, -1.0, 0.0, shape='round')
K.spire(-6.0, 9.75, MH + 10.3, 0.05, 1.6, M['iron'], sides=4, finial='ball', finial_mat=M['iron'], name='towerFlag')

GX0, GX1, GY0, GY1 = -29.0, -22.0, 7.0, 14.0                                                   # the grinding hall by the weir
K.box('brick', GX0, GY0, GX1, GY1, -0.2, 7.0)
K.band('granite', rect(GX0, GY0, GX1, GY1), -0.2, 1.2, 0.25)
K.cornice('brickDark', rect(GX0, GY0, GX1, GY1), 7.0, out=0.5, h=0.7)
K.prism_y('roof', GY0 - 0.6, GY1 + 0.6, [(GX0 - 0.6, 6.9), (GX1 + 0.6, 6.9), (-25.5, 10.2)])
K.relief('brick', -25.5, GY0, 0.0, -1.0, -0.4, 0.0, [(-3.5, 7.0), (3.5, 7.0), (0.0, 9.8)])
K.window(-25.5, GY0, 1.8, 2.6, 4.0, 0.0, -1.0, shape='round')
K.opening('shade', -25.5, GY0, 7.6, 0.9, 0.9, 0.0, -1.0, 'round', 0.3)
for y in (9.0, 12.0):
    K.window(GX0, y, 1.8, 1.8, 4.0, -1.0, 0.0, shape='round')

# ------------------------------------------------------------------ the weir, its sluice posts and the white water
K.box('granite', -27.0, -8.2, -25.0, 5.2, -0.2, 1.0)
for k in range(8):
    y = -7.4 + 1.8 * k
    K.box('wood', -26.25, y - 0.2, -25.75, y + 0.2, 1.0, 2.7)
K.box('wood', -26.6, -8.0, -25.4, 5.0, 2.7, 2.95)
FOAM = [(x, y) for x in (-24.6, -23.6, -22.4, -21.0) for y in [-7.2 + 1.5 * k for k in range(9)]]
for x, y in FOAM:
    K.blob('foam', x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.4, 0.4), 0.15, rng.uniform(0.5, 0.95) * (1.0 - (x + 24.6) / 5.0), 0.5)

# ------------------------------------------------------------------ the wooden bridge over the river
K.box('wood', 9.2, -9.5, 11.8, 7.8, 0.75, 1.0)
for y in (-6.0, -1.5, 3.0):
    for x in (9.5, 11.5):
        K.box('wood', x - 0.15, y - 0.15, x + 0.15, y + 0.15, -0.2, 0.75)
for x in (9.3, 11.7):
    for k in range(9):
        y = -9.2 + 2.1 * k
        K.box('wood', x - 0.08, y - 0.08, x + 0.08, y + 0.08, 1.0, 2.0)
    K.box('wood', x - 0.1, -9.4, x + 0.1, 7.7, 1.95, 2.1)

# ------------------------------------------------------------------ the drying house in Falu red
DX0, DX1, DY0, DY1 = 13.0, 27.0, 8.0, 16.5
DRYER = rect(DX0, DY0, DX1, DY1)
K.box('falu', DX0, DY0, DX1, DY1, -0.2, 8.5)
K.band('granite', DRYER, -0.2, 0.7, 0.2)
K.band('white', DRYER, 8.3, 8.6, 0.25)
K.prism_x('roof', DX0 - 0.6, DX1 + 0.6, [(DY0 - 0.7, 8.5), (DY1 + 0.7, 8.5), (12.25, 12.6)])
K.relief('falu', DX0, 12.25, -1.0, 0.0, -0.4, 0.0, [(4.25, 8.6), (-4.25, 8.6), (0.0, 12.0)])
for x, y in ((DX0, DY0), (DX1, DY0), (DX0, DY1)):
    K.box('white', x - 0.2, y - 0.2, x + 0.2, y + 0.2, 0.7, 8.4)
K.box('white', DX0 - 0.15, DY0 - 0.15, DX1 + 0.15, DY1 + 0.15, 4.5, 4.75)
for x in [DX0 + 1.4 + 2.0 * k for k in range(6)] + [DX0 + 13.4]:
    K.opening('louvre', x, DY0, 5.2, 1.5, 2.6, 0.0, -1.0, 'rect', 0.3)
for y in (9.6, 11.6, 13.6, 15.6):
    K.opening('louvre', DX0, y, 5.2, 1.5, 2.6, -1.0, 0.0, 'rect', 0.3)
for x in (15.0, 18.0, 24.0):
    K.window(x, DY0, 1.5, 1.2, 1.8, 0.0, -1.0, frame='white')
K.opening('white', 21.0, DY0, 0.0, 3.0, 3.6, 0.0, -1.0, 'rect', 0.3)
K.opening('door', 21.0, DY0, 0.0, 2.5, 3.3, 0.0, -1.0, 'rect', 0.4)
for y in (10.5, 14.0):
    K.window(DX0, y, 1.5, 1.2, 1.8, -1.0, 0.0, frame='white')

# ------------------------------------------------------------------ the pine forest, birches and people
for x, y in ((20.0, -18.0), (24.0, -12.0), (-14.0, 26.0), (0.0, 28.0), (14.0, 24.0), (22.0, 20.0), (-24.0, 21.0), (28.0, 2.0), (6.0, 26.0)):
    if PL.r(x, y) + 2.6 < PL.reach - 0.3:
        fir(f'pine{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(10.0, 13.0) * S, r=2.4 * S)
for x, y in ((-6.0, -16.0), (2.0, -17.0)):
    tree(f'birch{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(7.0, 8.5) * S, r=2.2 * S, mat='leaf')
K.people([(rng.uniform(-18.0, 18.0), rng.uniform(-11.5, -9.5)) for _ in range(7)] + [(10.5, y, 1.0) for y in (-4.0, 2.5)] + [(rng.uniform(-8.0, 6.0), 6.6, 0.6) for _ in range(3)],
         PL.people_scale(), seed=445)

K.build({'brick': M['vBrick'], 'brickDark': M['vBrickDark'], 'granite': M['vGranite'], 'roof': M['vRoof'], 'falu': M['vFalu'], 'louvre': M['vLouvre'],
         'white': M['vWhite'], 'wood': M['vWood'], 'foam': M['vFoam'], 'trim': M['vWhite'], 'glass': M['window'], 'shade': M['shadow'], 'dark': M['shadow'],
         'door': M['door']})

R = Matrix.Rotation(math.radians(5.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('verla')

# The Wouda Steam Pumping Station (Ir. D.F. Woudagemaal) at Lemmer in the high-quality look (hq.py,
# parts.py), laid out in metres: the largest steam pumping station ever built (1920), in brick in the
# Amsterdam School's manner: the pump hall standing over its four outlet arches on the basin towards the
# IJsselmeer, its tall window groups between brick lesenes, the corbel arches under its eaves and its
# hipped roof; the stepped central pavilion with its name panel; the boiler house behind; the 60-metre
# square brick chimney with its banded crown; the outlet basin and the inlet canal behind, copings,
# a few trees and people.
# Run: blender -b --factory-startup -P wouda.py -- wouda-1024.png 1024 wouda.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(446)
PL = Plan(0.034, origin=(0.0, 0.0))
S = PL.S
M['wBrick'] = cavity(masonry('wBrick', '#9b5641', '#7b4232', scale=240.0, vary='#8d4c39'), 0.02, 0.45)
M['wBrickDark'] = cavity(masonry('wBrickDark', '#71392a', '#572b20', scale=240.0, vary='#673325'), 0.02, 0.45)
M['wStone'] = cavity(material('wStone', '#ddd5c4', 0.8, vary='#d2c9b6', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.45)
M['wRoof'] = banded(material('wRoof', '#5a3a30', 0.65, vary='#50332a', vary_scale=14), 'Z', 1.0 / (0.35 * S), strength=0.2)
M['wCoping'] = cavity(masonry('wCoping', '#9c968b', '#7d776d', scale=70.0, vary='#918b80'), 0.02, 0.45)
M['wLake'] = material('wLake', '#4d6f7a', 0.12, vary='#587b86', vary_scale=8, bump=0.05, bump_scale=30)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def poly(x0, y0, x1, y1):
    return [PL.xy(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the outlet basin and the inlet canal, their copings
slab('outlet', M['wLake'], poly(-21.0, -60.0, 21.0, -8.0), G - 0.003, G + 0.002, margin=0.02)
slab('inlet', M['wLake'], poly(-14.0, 26.0, 14.0, 60.0), G - 0.003, G + 0.002, margin=0.02)
for x0, x1 in ((-23.0, -21.0), (21.0, 23.0)):
    slab(f'outletCoping{x0:.0f}', M['wCoping'], poly(x0, -60.0, x1, -8.0), G - 0.004, PL.p(0, 0, 0.8).z, margin=0.02)
for x0, x1 in ((-16.0, -14.0), (14.0, 16.0)):
    slab(f'inletCoping{x0:.0f}', M['wCoping'], poly(x0, 25.0, x1, 60.0), G - 0.004, PL.p(0, 0, 0.8).z, margin=0.02)

# ------------------------------------------------------------------ the pump hall over its outlet arches
HX0, HX1, HY0, HY1 = -18.0, 18.0, -8.0, 5.0
HH = 12.0
HALL = rect(HX0, HY0, HX1, HY1)
K.box('brick', HX0, HY0, HX1, HY1, -0.2, HH)
K.band('brickDark', HALL, -0.2, 2.6, 0.3)
K.string_course('stone', HALL, 2.6, out=0.35, h=0.4)
K.cornice('brickDark', HALL, HH, out=0.6, h=0.8)
K.hip('roof', HX0, HY0, HX1, HY1, HH - 0.1, 6.0, over=0.7)
for x in (-13.5, -7.5, 7.5, 13.5):                                                             # the outlet arches at the water
    K.opening('stone', x, HY0, -0.2, 4.6, 2.6, 0.0, -1.0, 'round', 0.4)
    K.opening('dark', x, HY0, -0.2, 3.8, 2.2, 0.0, -1.0, 'round', 0.6)
    for dx in (-1.6, 0.0, 1.6):                                                                 # the window groups over them
        K.window(x + dx, HY0, 3.6, 1.1, 6.6, 0.0, -1.0, shape='round')
K.pilasters(HX0, HY0, -10.5, HY0, 1, 2.8, HH - 0.6, w=0.9, out=0.35, role='brickDark', capitals=False)
K.pilasters(10.5, HY0, HX1, HY0, 1, 2.8, HH - 0.6, w=0.9, out=0.35, role='brickDark', capitals=False)
K.row('dark', HX0 + 0.5, HY0, -5.5, HY0, 12, HH - 1.4, 0.7, 0.7, shape='round', depth=0.25)
K.row('dark', 5.5, HY0, HX1 - 0.5, HY0, 12, HH - 1.4, 0.7, 0.7, shape='round', depth=0.25)
K.row('dark', HX0, HY1 - 0.5, HX0, HY0 + 0.5, 12, HH - 1.4, 0.7, 0.7, shape='round', depth=0.25)
for y in (-4.5, -0.5, 3.0):
    K.window(HX0, y, 3.6, 1.2, 6.6, -1.0, 0.0, shape='round')

# ------------------------------------------------------------------ the stepped central pavilion and its name panel
PX0, PX1, PY0 = -5.0, 5.0, -9.6
K.box('brick', PX0, PY0, PX1, HY0 + 4.0, -0.2, 15.0)
K.band('brickDark', rect(PX0, PY0, PX1, HY0 + 4.0), -0.2, 2.6, 0.3)
K.box('brick', -3.4, PY0 + 0.3, 3.4, HY0 + 3.0, 15.0, 17.5)
K.box('brick', -1.8, PY0 + 0.6, 1.8, HY0 + 2.0, 17.5, 19.0)
K.cornice('brickDark', rect(PX0, PY0, PX1, HY0 + 4.0), 15.0, out=0.4, h=0.6)
K.cornice('brickDark', rect(-3.4, PY0 + 0.3, 3.4, HY0 + 3.0), 17.5, out=0.3, h=0.5)
K.cornice('stone', rect(-1.8, PY0 + 0.6, 1.8, HY0 + 2.0), 19.0, out=0.3, h=0.5)
K.box('stone', -4.0, PY0 - 0.15, 4.0, PY0, 12.2, 13.6)
K.opening('dark', 0.0, PY0 - 0.15, 12.55, 6.4, 0.7, 0.0, -1.0, 'rect', 0.1)
for dx in (-2.6, -1.3, 0.0, 1.3, 2.6):
    K.window(dx, PY0, 3.6, 0.9, 7.6, 0.0, -1.0, shape='rect', sill=False)

# ------------------------------------------------------------------ the boiler house behind, and the chimney
BX0, BX1, BY0, BY1 = -20.0, 20.0, 5.0, 19.0
BOILER = rect(BX0, BY0, BX1, BY1)
K.box('brick', BX0, BY0, BX1, BY1, -0.2, 9.5)
K.band('brickDark', BOILER, -0.2, 1.2, 0.3)
K.cornice('brickDark', BOILER, 9.5, out=0.5, h=0.7)
K.prism_x('roof', BX0 - 0.6, BX1 + 0.6, [(BY0 - 0.7, 9.4), (BY1 + 0.7, 9.4), (12.0, 14.2)])
K.relief('brick', BX0, 12.0, -1.0, 0.0, -0.4, 0.0, [(7.0, 9.5), (-7.0, 9.5), (0.0, 14.0)])
for y in (8.0, 12.0, 16.0):
    K.window(BX0, y, 2.4, 1.6, 4.6, -1.0, 0.0, shape='round')
K.row('dark', BX0, BY1 - 0.5, BX0, BY0 + 0.5, 14, 8.4, 0.6, 0.6, shape='round', depth=0.25)
CY = 21.0
bm = K.bm('brick')
add_prism(bm, [bm.verts.new(PL.p(x, CY + y, -0.2)) for x, y in ((-2.4, -2.4), (2.4, -2.4), (2.4, 2.4), (-2.4, 2.4))],
          [bm.verts.new(PL.p(x, CY + y, 56.0)) for x, y in ((-1.6, -1.6), (1.6, -1.6), (1.6, 1.6), (-1.6, 1.6))])
K.box('brickDark', -3.0, CY - 3.0, 3.0, CY + 3.0, -0.2, 3.0)
K.cornice('stone', rect(-3.0, CY - 3.0, 3.0, CY + 3.0), 3.0, out=0.3, h=0.5)
for z0, z1 in ((50.0, 51.0), (53.0, 54.0)):
    K.box('brickDark', -1.85, CY - 1.85, 1.85, CY + 1.85, z0, z1)
K.box('brickDark', -2.1, CY - 2.1, 2.1, CY + 2.1, 56.0, 58.0)
K.box('stone', -2.3, CY - 2.3, 2.3, CY + 2.3, 58.0, 58.5)
K.box('dark', -1.4, CY - 1.4, 1.4, CY + 1.4, 58.45, 58.55)
for k in range(5):                                                                              # its corner lesenes' recessed panels
    z = 8.0 + 8.0 * k
    w = 2.4 - 0.8 * z / 56.0
    K.opening('brickDark', 0.0, CY - w, z, 1.2, 5.0, 0.0, -1.0, 'rect', 0.3)
    K.opening('brickDark', -w, CY, z, 1.2, 5.0, -1.0, 0.0, 'rect', 0.3)

# ------------------------------------------------------------------ trees and people
for x, y in ((-28.0, 8.0), (-26.0, 18.0), (26.0, 10.0), (28.0, -2.0)):
    if PL.r(x, y) + 3.0 < PL.reach - 0.3:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(7.0, 9.0) * S, r=3.0 * S, mat='leaf')
K.people([(-22.0, y, 0.8) for y in (-30.0, -24.0, -14.0)] + [(22.0, y, 0.8) for y in (-26.0, -18.0)] + [(rng.uniform(-30.0, -24.0), rng.uniform(-12.0, 2.0)) for _ in range(3)],
         PL.people_scale(), seed=446)

K.build({'brick': M['wBrick'], 'brickDark': M['wBrickDark'], 'stone': M['wStone'], 'roof': M['wRoof'], 'trim': M['wStone'], 'glass': M['window'],
         'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('wouda')

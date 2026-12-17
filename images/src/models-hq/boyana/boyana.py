# Boyana Church near Sofia in the high-quality look (hq.py, parts.py), laid out in metres: the church in
# its three parts; at the east the little cross-in-square church of the 10th century, its apse, its cross
# of gabled roofs and the dome on its drum with arched windows; in the middle Sebastocrator Kaloyan's
# two-storey church of 1259, its walls of cloisonné masonry (stone blocks framed in brick) set with blind
# arcades in two tiers, brick arches and ceramic rosettes; at the west the plainer part of the 19th
# century with its porch; roofs of red curved tiles; the park's lawn and paths, its tall firs and trees,
# a low stone wall and people.
# Run: blender -b --factory-startup -P boyana.py -- boyana-1024.png 1024 boyana.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(435)
PL = Plan(0.079, origin=(0.0, -1.5))
S = PL.S
M['bwWall'] = cavity(ashlar('bwWall', '#c4b08c', '#a8563a', '#b8a480', 0.3, 0.15, S), 0.02, 0.45)
M['bwBrick'] = cavity(ashlar('bwBrick', '#b0603f', '#9a5236', '#a85b3b', 0.22, 0.07, S), 0.02, 0.45)
M['bwRender'] = cavity(material('bwRender', '#e6dcc8', 0.85, vary='#dbd0ba', vary_scale=10, bump=0.05, bump_scale=200), 0.02, 0.45)
M['bwRecess'] = material('bwRecess', '#7a4634', 0.9)
M['bwTiles'] = banded(material('bwTiles', '#a8503a', 0.7, vary='#984633', vary_scale=14), 'Z', 1.0 / (0.25 * S), strength=0.35)
M['bwCeramic'] = material('bwCeramic', '#2f6b6a', 0.35)
M['bwPath'] = material('bwPath', '#cfc4ac', 0.95, vary='#c2b69c', vary_scale=60, bump=0.15, bump_scale=400)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def gable(x0, x1, hw, h, ridge, wall, over=0.45):
    """A gabled roof of curved tiles along x over walls hw either side of y 0, the gable ends filled."""
    K.prism_x(wall, x0, x1, [(-hw, h - 0.05), (hw, h - 0.05), (0.0, ridge - 0.25)])
    K.prism_x('tiles', x0 - over, x1 + over, [(-hw - 0.6, h - 0.2), (0.0, ridge), (hw + 0.6, h - 0.2), (hw + 0.6, h - 0.45), (0.0, ridge - 0.25), (-hw - 0.6, h - 0.45)])


def arcade(x0, x1, y, ny, z, h, n, w):
    """Blind arcades: n tall niches with brick arches over them, on the wall at y (normal ny)."""
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        K.opening('recess', x, y, z, w, h, 0.0, ny, 'round', 0.12)
        K.relief('brick', x, y, 0.0, ny, -0.1, 0.18, [(u, z + zz) for u, zz in Kit.arch_band(w + 0.5, h + 0.25, w, h, 'round')])
        K.blob('ceramic', x, y + ny * 0.2, z + h + 0.55, 0.16, 0.6)


# ------------------------------------------------------------------ the east church of the 10th century
EX0, EX1, EW, EH = -10.0, -3.0, 3.4, 6.4
K.box('wall', EX0, -EW, EX1, EW, -0.2, EH)
K.plinth('brick', rect(EX0, -EW, EX1, EW), h=0.5, out=0.2)
gable(EX0, EX1, EW, EH, EH + 2.8, 'wall')
K.prism_y('wall', -EW, EW, [(-8.6, EH - 0.05), (-4.4, EH - 0.05), (-6.5, EH + 2.3)])                 # the cross's arms
K.prism_y('tiles', -EW - 0.45, EW + 0.45, [(-9.2, EH - 0.2), (-6.5, EH + 2.55), (-3.8, EH - 0.2), (-3.8, EH - 0.45), (-6.5, EH + 2.3), (-9.2, EH - 0.45)])
for sy in (-1.0, 1.0):
    K.relief('wall', -6.5, sy * EW, 0.0, sy, -0.2, 0.12, [(-2.1, EH), (2.1, EH), (0.0, EH + 2.3)])
    K.relief('brick', -6.5, sy * EW, 0.0, sy, -0.1, 0.2, [(-2.3, EH - 0.1), (2.3, EH - 0.1), (2.3, EH + 0.15), (-2.3, EH + 0.15)])   # the gable's brick sill
    arcade(EX0 + 0.6, EX1 - 0.6, sy * EW, sy, 1.2, 3.4, 2, 1.6)
    K.opening('trim', -6.5, sy * EW, EH + 0.5, 0.9, 1.2, 0.0, sy, 'round', 0.3)
    K.opening('dark', -6.5, sy * EW, EH + 0.6, 0.55, 0.95, 0.0, sy, 'round', 0.4)
K.apse(EX0, 0.0, 2.1, 5.2, 1.5, 180.0, wall='wall', roof='tiles', trim='brick', bays=3, windows=(0.0,), window_w=0.4, window_h=1.4)
DX, DR = -6.5, 1.6                                                                                # the dome on its drum
DRUM = [(DX + DR * math.cos(math.pi / 8 + k * math.pi / 4), DR * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.box('wall', DX - 1.9, -1.9, DX + 1.9, 1.9, EH, EH + 2.6)
K.solid('wall', DRUM, EH + 2.5, EH + 5.2)
K.band('brick', DRUM, EH + 4.9, EH + 5.3, 0.2)
for k in range(8):
    a = k * math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    K.opening('trim', DX + 1.48 * c, 1.48 * s_, EH + 3.0, 0.75, 1.7, c, s_, 'round', 0.25)
    K.opening('dark', DX + 1.48 * c, 1.48 * s_, EH + 3.1, 0.45, 1.45, c, s_, 'round', 0.35)
K.polygon_roof('tiles', [(DX + 2.0 * math.cos(math.pi / 8 + k * math.pi / 4), 2.0 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], (DX, 0.0, EH + 6.6), EH + 5.15)
K.spire(DX, 0.0, EH + 6.5, 0.05, 1.3, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='domeCross')

# ------------------------------------------------------------------ Kaloyan's church of 1259, in two storeys
MX0, MX1, MW, MH = -3.0, 6.0, 4.0, 9.0
K.box('wall', MX0, -MW, MX1, MW, -0.2, MH)
K.plinth('brick', rect(MX0, -MW, MX1, MW), h=0.5, out=0.2)
K.string_course('brick', rect(MX0, -MW, MX1, MW), 4.6, out=0.15, h=0.3)
K.lombard(rect(MX0, -MW, MX1, MW), MH - 0.1, size=0.9, h=0.45, role='brick', course=False)
gable(MX0, MX1, MW, MH, MH + 3.0, 'wall')
for sy in (-1.0, 1.0):
    arcade(MX0 + 0.4, MX1 - 0.4, sy * MW, sy, 0.9, 2.8, 4, 1.3)                                     # two tiers of blind arcades
    arcade(MX0 + 0.4, MX1 - 0.4, sy * MW, sy, 5.2, 2.3, 4, 1.3)
    for x in (MX0 + 2.6, MX1 - 2.6):
        K.opening('dark', x, sy * MW, 6.0, 0.5, 1.2, 0.0, sy, 'round', 0.3)
K.portal(MX0 + 5.6, -MW, 0.0, 1.5, 2.6, 0.0, -1.0, orders=2, shape='round', frame='brick', inner='shade', step=0.25)
K.relief('wall', MX0, 0.0, -1.0, 0.0, -0.2, 0.12, [(-MW, MH), (MW, MH), (0.0, MH + 2.75)])       # its east gable over the old church
K.opening('dark', MX0, 0.0, MH + 0.6, 0.5, 1.0, -1.0, 0.0, 'round', 0.3)

# ------------------------------------------------------------------ the west part of the 19th century and its porch
WX0, WX1, WW, WH = 6.0, 11.5, 3.6, 6.0
K.box('render', WX0, -WW, WX1, WW, -0.2, WH)
K.plinth('brick', rect(WX0, -WW, WX1, WW), h=0.5, out=0.2)
gable(WX0, WX1, WW, WH, WH + 2.6, 'render')
for sy in (-1.0, 1.0):
    K.window(8.8, sy * WW, 2.2, 0.8, 1.6, 0.0, sy, shape='round', frame='brick', glass='glass', sill=True, bars=True, depth=0.3)
K.box('render', WX1, -1.6, WX1 + 2.2, 1.6, -0.2, 3.0)
gable(WX1 - 0.3, WX1 + 2.2, 1.6, 3.0, 4.4, 'render', over=0.3)
K.opening('door', WX1 + 2.2, 0.0, 0.0, 1.2, 2.2, 1.0, 0.0, 'round', 0.3)

# ------------------------------------------------------------------ the park: lawn, paths, wall, firs, trees and people
slab('path', M['bwPath'], [PL.xy(x, y) for x, y in ((MX0 + 4.6, -6.2), (MX0 + 6.6, -6.2), (MX0 + 8.0, -30.0), (MX0 + 4.0, -30.0))], G - 0.003, G, margin=0.005)
slab('round', M['bwPath'], [PL.xy(x, y) for x, y in ((-12.5, -6.2), (14.0, -6.2), (14.0, -4.4), (-12.5, -4.4))], G - 0.003, G, margin=0.005)
for x0, x1 in ((-12.0, 0.6), (5.4, 13.0)):                                                         # the low wall at the front
    K.box('wall', x0, -12.4, x1, -11.8, -0.2, 0.8)
    K.box('brick', x0 - 0.05, -12.5, x1 + 0.05, -11.7, 0.8, 0.95)
for x, y, h in ((-15.0, 3.0, 15.0), (-12.5, 9.5, 17.0), (12.5, 8.0, 16.0), (16.0, 1.0, 14.0), (-3.0, 12.5, 18.0), (5.5, 12.0, 15.0)):
    if PL.r(x, y) + 2.6 < PL.reach - 0.3:
        fir(f'fir{x:.0f}{y:.0f}', *PL.xy(x, y), h=h * S, r=2.4 * S)
for x, y in ((-16.0, -6.0), (16.5, -7.5), (-9.0, 13.5)):
    if PL.r(x, y) + 3.0 < PL.reach - 0.3:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(7.0, 8.5) * S, r=2.6 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(MX0 + 4.0, MX0 + 7.5), rng.uniform(-16.0, -6.5)) for _ in range(5)] + [(rng.uniform(-10.0, 12.0), rng.uniform(-6.0, -4.8)) for _ in range(3)],
         PL.people_scale(), seed=435)

K.build({'wall': M['bwWall'], 'brick': M['bwBrick'], 'render': M['bwRender'], 'recess': M['bwRecess'], 'tiles': M['bwTiles'], 'ceramic': M['bwCeramic'],
         'trim': M['bwBrick'], 'glass': M['window'], 'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door'], 'iron': M['iron']})

R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('boyana')

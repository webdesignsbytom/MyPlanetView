# The Monastery of St John the Theologian on Patmos in the high-quality look (hq.py, parts.py), laid out in
# metres: the fortress-monastery founded in 1088 on the hilltop over Chora; its battered walls of grey
# stone, the great sloping buttresses, the towers at its corners and the crenellations all round, the gate;
# inside, over the flat white roofs, the katholikon's whitewashed bell gable with its arches, its dome on a
# drum and the little domes of the chapels; a few of Chora's whitewashed houses with blue doors at its
# foot, one of the island's windmills, the dry hillside, the path and people.
# Run: blender -b --factory-startup -P patmos.py -- patmos-1024.png 1024 patmos.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(442)
PL = Plan(0.039, origin=(0.0, -2.0))
S = PL.S
M['ptStone'] = cavity(masonry('ptStone', '#9d917e', '#786d5d', scale=70.0, vary='#918571'), 0.02, 0.45)
M['ptTrim'] = cavity(material('ptTrim', '#aa9f8c', 0.85, vary='#a09581', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.45)
M['ptWhite'] = cavity(material('ptWhite', '#f3f1ec', 0.8, vary='#ebe8e1', vary_scale=10, bump=0.04, bump_scale=220), 0.02, 0.45)
M['ptBlue'] = material('ptBlue', '#2f6ea8', 0.5)
M['ptRoof'] = material('ptRoof', '#ddd8cd', 0.85, vary='#d3cec1', vary_scale=20)
M['ptGround'] = material('ptGround', '#c8b993', 0.95, vary='#bcac84', vary_scale=40, bump=0.15, bump_scale=300)
M['ptPath'] = material('ptPath', '#dcd5c5', 0.9, vary='#d0c8b6', vary_scale=40, bump=0.1, bump_scale=300)
M['ptWood'] = material('ptWood', '#6a5036', 0.7)
M['ptSail'] = material('ptSail', '#efe9dc', 0.8)
bpy.data.objects['turf'].data.materials[0] = M['ptGround']
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def batter(role, outline, z0, z1, out):
    """A battered foot round an outline: `out` metres proud at z0, sloping back to the wall at z1."""
    bm, pl = K.bm(role), K.pl
    add_prism(bm, [bm.verts.new(pl.p(x, y, z0)) for x, y in offset_outline(outline, out)], [bm.verts.new(pl.p(x, y, z1)) for x, y in outline])


def buttress(a, b, t, d, h, w):
    """A great sloping buttress at t along the wall from point a to point b (its normal to the right),
    d metres deep at its foot, h high, w wide."""
    (x0, y0), (x1, y1) = a, b
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    K.side_prism('stone', x0 + ux * length * t, y0 + uy * length * t, uy, -ux, w, [(-0.3, -0.2), (d, -0.2), (0.7, h), (-0.3, h)])


def white_house(x0, y0, x1, y1, h, door, windows):
    """A whitewashed house of Chora: its flat roof behind a parapet, a blue door at (x, y, nx, ny) and
    blue-shuttered windows at the (x, y, nx, ny) given."""
    K.box('white', x0, y0, x1, y1, -0.2, h)
    K.band('white', offset_outline(rect(x0, y0, x1, y1), -0.25), h, h + 0.45, 0.25)
    x, y, nx, ny = door
    K.opening('blue', x, y, 0.0, 0.95, 2.0, nx, ny, 'rect', 0.3)
    for x, y, nx, ny in windows:
        K.opening('blue', x, y, h * 0.55, 0.8, 1.0, nx, ny, 'rect', 0.3)


def windmill(x, y, name):
    """One of the island's stone windmills: its whitewashed tower, conical wooden cap and sails."""
    lathe(f'{name}Tower', M['ptWhite'], [(2.3 * S, 0.0), (2.0 * S, 6.5 * S), (0.0, 6.5 * S)], PL.p(x, y, -0.2), segs=24)
    lathe(f'{name}Cap', M['ptWood'], [(2.25 * S, 0.0), (0.0, 1.9 * S)], PL.p(x, y, 6.4), segs=16)
    K.opening('blue', x, y - 2.25, 0.0, 0.9, 1.9, 0.0, -1.0, 'rect', 0.3)
    hub = PL.p(x, y - 2.5, 6.0)
    for k in range(8):
        a = math.radians(22.5 + k * 45.0)
        tip = PL.p(x + 4.2 * math.cos(a), y - 2.5, 6.0 + 4.2 * math.sin(a))
        bar(f'{name}Spar{k}', M['ptWood'], hub, tip, 0.09 * S)
        side = PL.p(x + 3.6 * math.cos(a + 0.35), y - 2.45, 6.0 + 3.6 * math.sin(a + 0.35))
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(hub), bm.verts.new(tip), bm.verts.new(side)])
        finish(f'{name}Sail{k}', bm, M['ptSail'])


# ------------------------------------------------------------------ the fortress walls, buttresses and towers
P = [(-27.0, -14.0), (-4.0, -21.0), (14.0, -19.0), (27.0, -9.0), (28.0, 8.0), (14.0, 20.0), (-12.0, 19.0), (-28.0, 6.0)]
WH = 13.0
K.solid('stone', P, -0.2, WH)
batter('stone', P, -0.2, 5.0, 1.6)
K.solid('roof', offset_outline(P, -1.1), WH - 0.1, WH + 0.15)
K.merlons(P, WH, closed=True, w=1.1, h=1.3, step=2.1, depth=0.9, role='stone')
for a, b, t in ((P[0], P[1], 0.32), (P[0], P[1], 0.68), (P[1], P[2], 0.3), (P[2], P[3], 0.5), (P[7], P[0], 0.5)):
    buttress(a, b, t, 4.2, 10.5, 2.6)
for k, (x, y) in enumerate((P[0], P[3], P[5], P[7])):                                               # the towers at the corners
    tw = [(x - 3.6, y - 3.6), (x + 3.6, y - 3.6), (x + 3.6, y + 3.6), (x - 3.6, y + 3.6)]
    K.solid('stone', tw, -0.2, 16.5)
    batter('stone', tw, -0.2, 5.0, 1.4)
    K.merlons(tw, 16.5, closed=True, w=1.0, h=1.2, step=1.9, depth=0.8, role='stone')
    K.solid('roof', offset_outline(tw, -0.9), 16.4, 16.6)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
        K.opening('dark', x + nx * 3.6, y + ny * 3.6, 12.0, 0.4, 1.1, nx, ny, 'rect', 0.3)
GATE = (7.0, -19.8)                                                                               # the gate in the front wall
K.opening('trim', GATE[0], GATE[1], 0.0, 4.0, 5.6, 0.11, -0.99, 'round', 0.45)
K.opening('dark', GATE[0], GATE[1], 0.0, 3.0, 4.9, 0.11, -0.99, 'round', 0.6)
for a, b, t in ((P[0], P[1], 0.5), (P[1], P[2], 0.75), (P[2], P[3], 0.25), (P[2], P[3], 0.75), (P[3], P[4], 0.5), (P[7], P[0], 0.3), (P[7], P[0], 0.7)):
    (x0, y0), (x1, y1) = a, b                                                                      # arrow slits high in the walls
    length = math.hypot(x1 - x0, y1 - y0)
    K.opening('dark', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 9.5, 0.35, 1.1, (y1 - y0) / length, -(x1 - x0) / length, 'rect', 0.3)

# ------------------------------------------------------------------ inside: the roofs, the katholikon, its bell gable and the chapels' domes
for x0, y0, x1, y1, h, role in ((-20.0, -6.0, -11.0, 8.0, 2.8, 'white'), (12.0, 4.0, 20.0, 12.0, 3.2, 'stone'), (-6.0, 8.0, 8.0, 15.0, 2.4, 'white'),
                                (12.0, -13.0, 19.0, -6.0, 2.0, 'white'), (-10.0, -15.0, -1.0, -11.0, 1.6, 'white'), (21.0, -4.0, 25.0, 6.0, 2.5, 'stone')):
    K.box(role, x0, y0, x1, y1, WH, WH + h)
    K.solid('roof', offset_outline(rect(x0, y0, x1, y1), -0.3), WH + h - 0.05, WH + h + 0.12)
    for k in range(int((x1 - x0) // 3)):
        K.opening('dark', x0 + 1.5 + 3.0 * k, y0, WH + h * 0.45, 0.6, 0.9, 0.0, -1.0, 'rect', 0.3)
KX0, KX1, KY0, KY1 = -6.0, 9.0, -9.0, 4.0                                                         # the katholikon
K.box('white', KX0, KY0, KX1, KY1, WH, WH + 4.5)
K.solid('roof', offset_outline(rect(KX0, KY0, KX1, KY1), -0.3), WH + 4.45, WH + 4.6)
K.box('white', -1.6, -6.1, 4.6, 0.1, WH + 4.5, WH + 6.0)
DRUM = [(1.5 + 2.4 * math.cos(math.pi / 8 + k * math.pi / 4), -3.0 + 2.4 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('white', DRUM, WH + 5.9, WH + 8.6)
for k in range(8):
    a = k * math.pi / 4
    K.opening('dark', 1.5 + 2.22 * math.cos(a), -3.0 + 2.22 * math.sin(a), WH + 6.4, 0.45, 1.4, math.cos(a), math.sin(a), 'round', 0.3)
lathe('kathDome', M['ptWhite'], [(2.6 * S, 0.0)] + [(2.6 * math.cos(t) * S, 2.2 * math.sin(t) * S) for t in [k * math.pi / 20 for k in range(1, 11)]],
      PL.p(1.5, -3.0, WH + 8.5), segs=32, smooth=True)
K.spire(1.5, -3.0, WH + 10.6, 0.05, 1.3, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='kathCross')
BX0, BX1, BY0, BY1 = -12.5, -5.5, -10.6, -9.4                                                      # the bell gable
K.box('white', BX0, BY0, BX1, BY1, WH, WH + 7.0)
K.prism_x('white', BX0, BX1, [(BY0, WH + 6.95), (BY1, WH + 6.95), ((BY0 + BY1) / 2, WH + 8.4)])
K.relief('white', (BX0 + BX1) / 2, BY0, 0.0, -1.0, -0.6, 0.0, [(-3.5, WH + 6.95), (3.5, WH + 6.95), (0.0, WH + 8.4)])
for x in (-11.0, -9.0, -7.0):
    K.opening('dark', x, BY0, WH + 4.0, 1.2, 2.2, 0.0, -1.0, 'round', 0.35)
for x in (-10.0, -8.0):
    K.opening('dark', x, BY0, WH + 1.2, 1.2, 2.0, 0.0, -1.0, 'round', 0.35)
K.spire(-9.0, -10.0, WH + 8.3, 0.05, 1.2, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='gableCross')
for k, (x, y) in enumerate(((16.0, 8.0), (-15.5, 1.0), (15.5, -9.5))):                             # the chapels' little domes
    h = WH + {0: 3.2, 1: 2.8, 2: 2.0}[k]
    lathe(f'chapelDrum{k}', M['ptWhite'], [(1.3 * S, 0.0), (1.3 * S, 1.2 * S), (0.0, 1.2 * S)], PL.p(x, y, h), segs=24)
    lathe(f'chapelDome{k}', M['ptWhite'], [(1.45 * S, 0.0)] + [(1.45 * math.cos(t) * S, 1.2 * math.sin(t) * S) for t in [j * math.pi / 20 for j in range(1, 11)]],
          PL.p(x, y, h + 1.15), segs=24, smooth=True)

# ------------------------------------------------------------------ Chora's houses, the windmills, the path and people
white_house(-18.0, -30.0, -12.0, -25.5, 5.5, (-15.0, -30.0, 0.0, -1.0), ((-13.2, -30.0, 0.0, -1.0), (-18.0, -27.7, -1.0, 0.0)))
white_house(-9.5, -32.0, -4.0, -27.5, 4.5, (-6.8, -32.0, 0.0, -1.0), ((-8.4, -32.0, 0.0, -1.0),))
white_house(15.0, -29.0, 21.0, -24.5, 5.0, (18.0, -29.0, 0.0, -1.0), ((16.2, -29.0, 0.0, -1.0), (19.8, -29.0, 0.0, -1.0)))
white_house(23.0, -23.0, 28.0, -18.0, 6.0, (23.0, -20.5, -1.0, 0.0), ((25.5, -23.0, 0.0, -1.0),))
windmill(-28.0, 17.0, 'mill0')
slab('path', M['ptPath'], [PL.xy(x, y) for x, y in ((5.0, -50.0), (9.5, -50.0), (9.5, -21.0), (5.0, -21.0))], G - 0.003, G, margin=0.005)
for x, y in ((-2.0, -27.0), (26.0, -14.5), (-22.0, -27.0)):
    if PL.r(x, y) + 2.5 < PL.reach - 0.3:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(5.0, 6.5) * S, r=2.2 * S, mat='leafDark')
K.people([(rng.uniform(5.5, 9.0), rng.uniform(-34.0, -22.0)) for _ in range(6)] + [(rng.uniform(-16.0, 20.0), rng.uniform(-34.0, -31.0)) for _ in range(4)],
         PL.people_scale(), seed=442)

K.build({'stone': M['ptStone'], 'trim': M['ptTrim'], 'white': M['ptWhite'], 'blue': M['ptBlue'], 'roof': M['ptRoof'], 'dark': M['shadow'],
         'shade': M['shadow'], 'door': M['door'], 'glass': M['window'], 'iron': M['iron']})

R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('patmos')

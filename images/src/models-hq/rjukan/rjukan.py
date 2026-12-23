# Rjukan–Notodden industrial heritage in Norway's Vestfjord valley, in the high-quality look (hq.py, parts.py),
# laid out in metres: at the back, on its rock ledge above the gorge of the Måna, the Vemork power station of
# 1911, a long hall of grey granite with a rough-faced plinth, pilasters between thirteen tall round-arched
# windows glazed in a grid of small panes, its end bays standing forward, a cornice, and dark slate hipped
# roofs; its lower switch house at one end. Behind it the ten great
# penstocks run straight down the cleared slope on their concrete saddles and anchor blocks from the valve
# house at the top. The river in its gorge below, the cliff of the ledge over it. In front, on the valley
# floor, the industrial town: the railway along the river with a train of wagons, the road, rows of
# Rjukan's two-storey wooden workers' houses in pale paints, and Såheim power station of 1915 with its stone
# hall and tower. Pines on the slopes and the ledge, birches in the town, people in the streets.
# Run: blender -b --factory-startup -P rjukan.py -- rjukan-1024.png 1024 rjukan.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1911)
PL = Plan(0.022, origin=(0.0, 0.0))
S = PL.S

M['rjGrass'] = material('rjGrass', '#6f9446', 0.9, vary='#7d9f50', vary_scale=9, bump=0.3, bump_scale=220)
M['rjForest'] = material('rjForest', '#5b6a3b', 0.95, vary='#4f5e33', vary_scale=12, bump=0.35, bump_scale=200)
M['rjRock'] = material('rjRock', '#76726b', 0.9, vary='#68645e', vary_scale=30, bump=0.5, bump_scale=120)
M['rjGravel'] = material('rjGravel', '#a39d90', 0.95, vary='#958f82', vary_scale=40, bump=0.3, bump_scale=300)
M['rjLawn'] = material('rjLawn', '#7ea04c', 0.9, vary='#8aaa56', vary_scale=10, bump=0.3, bump_scale=220)
M['rjAsphalt'] = material('rjAsphalt', '#57595b', 0.85, vary='#5f6163', vary_scale=20)
M['rjBallast'] = material('rjBallast', '#8b857b', 0.95, vary='#7d776d', vary_scale=60, bump=0.4, bump_scale=400)
M['rjWater'] = material('rjWater', '#3f7078', 0.06, vary='#4a7d84', vary_scale=4, bump=0.08, bump_scale=40, coat=0.8)
M['rjStone'] = ashlar('rjStone', '#8f8b84', '#e2ded6', '#878379', 1.3, 0.6, S)
for nd in M['rjStone'].node_tree.nodes:           # big granite blocks, their joints only just pressed in
    if nd.bl_idname == 'ShaderNodeBump':
        nd.inputs['Strength'].default_value = 0.2
M['rjDress'] = material('rjDress', '#a6a29a', 0.75, vary='#9d998f', vary_scale=40)
M['rjPlinth'] = rubble('rjPlinth', '#6f6b65', '#aaa69e', 0.7, 0.45, S, vary='#625e58', joint=0.06)
M['rjSlate'] = banded(material('rjSlate', '#3e4347', 0.6, vary='#454a4e', vary_scale=14), 'Z', 2 * math.pi / (20.0 * 0.35 * S), strength=0.3)
M['rjGlass'] = material('rjGlass', '#2b3438', 0.12, coat=0.6)
M['rjBar'] = material('rjBar', '#c9c7c0', 0.6)
M['rjDark'] = material('rjDark', '#25282a', 0.9)
M['rjConcrete'] = material('rjConcrete', '#a7a49c', 0.85, vary='#9c998f', vary_scale=30, bump=0.2, bump_scale=200)
M['rjPipe'] = material('rjPipe', '#3b3d3f', 0.45, vary='#44474a', vary_scale=20, metallic=0.5)
M['rjRoof'] = banded(material('rjRoof', '#3a3d40', 0.65, vary='#414447', vary_scale=14), 'Z', 2 * math.pi / (20.0 * 0.3 * S), strength=0.25)
M['rjWagon'] = material('rjWagon', '#3f5a48', 0.6)
M['rjWagon2'] = material('rjWagon2', '#6b6f72', 0.6)
M['rjPine'] = material('rjPine', '#3c5a2f', 0.85, vary='#486937', vary_scale=14)
M['rjBirch'] = material('rjBirch', '#8aa64e', 0.85, vary='#97b158', vary_scale=14)
M['rjBirchBark'] = material('rjBirchBark', '#e4e1d8', 0.8)
M['rjBark'] = material('rjBark', '#6f5f4f', 0.9)
HOUSE_PAINT = {'woodWhite': '#e9e4d6', 'woodOchre': '#d9b860', 'woodGreen': '#a3b89c', 'woodBlue': '#8fa3b0'}
for key, col in HOUSE_PAINT.items():
    M['rj' + key] = boarded(material('rj' + key, col, 0.8), 0.2 * S, strength=0.25, gap=0.2)
M['rjTrim'] = material('rjTrim', '#f2efe7', 0.7)
M['rjDoor'] = material('rjDoor', '#4a3d31', 0.7)


# ------------------------------------------------------------------ the ground: the valley floor, the gorge, the ledge, the slope to the valve house
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


ZL, ZP = 6.0, 23.0                                # the ledge, the plateau at the top of the penstocks
YS0, YS1 = 24.0, 46.0                             # the slope between them


def river(X):
    return -9.0 + 2.0 * math.sin(X / 16.0 + 0.3)


def H(X, Y):
    d = Y - river(X)
    if d < -7.0:
        return 0.0
    if d < -4.5:
        return -3.5 * (1.0 - smooth((-4.5 - d) / 2.5))
    if d < 4.5:
        return -3.5
    if d < 6.5:
        return -3.5 + (ZL + 3.5) * smooth((d - 4.5) / 2.0)
    t = max(0.0, min(1.0, (Y - YS0) / (YS1 - YS0)))
    return ZL + (ZP - ZL) * t


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    d = Y - river(X)
    if nz < 0.6:
        return 2
    if d < -7.0:
        if -31.5 < Y < -24.5 or abs(Y + 47.0) < 2.5 or (abs(X + 20.0) < 1.8 and Y < -24.5):
            return 3
        return 4
    if d < 6.5:
        return 2
    if Y < YS0 and -40.0 < X < 50.0:
        return 1
    if abs(X) < 17.0:
        return 0
    return 5


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['rjGrass'], M['rjGravel'], M['rjRock'], M['rjAsphalt'], M['rjLawn'], M['rjForest']], pick,
                   rings=300, segs=900, side=lambda z, x, y: 2 if z > 2.0 * S else 4)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
XS = [-70.0 + 2.0 * k for k in range(71)]
K.clipped('water', [(x, river(x) - 4.7) for x in XS] + [(x, river(x) + 4.7) for x in reversed(XS)], -3.6, -1.6)

# ------------------------------------------------------------------ Vemork power station
VX0, VX1, VY0, VY1, VH = -32.0, 32.0, 2.0, 19.0, 14.0
BAYS = 13
BW = (VX1 - VX0) / BAYS


def arched_window(x, y, z, w, h, nx, ny, panes=3):
    """A tall round-arched window in a dressed stone surround, its glass in a grid of light glazing bars."""
    K.opening('dress', x, y, z - 0.3, w + 0.9, h + 0.6, nx, ny, 'arch', 0.4)
    K.opening('glass', x, y, z, w, h, nx, ny, 'arch', 0.5)
    for k in range(1, panes):
        K.opening('bar', x - ny * (w * (k / panes - 0.5)), y + nx * (w * (k / panes - 0.5)), z, 0.12, h - w * 0.3, nx, ny, 'rect', 0.56)
    for j in range(1, int((h - w * 0.5) / 1.3) + 1):
        K.opening('bar', x, y, z + 1.3 * j, w, 0.12, nx, ny, 'rect', 0.56)


def hall(x0, y0, x1, y1, z, h, k):
    """A granite block standing on the ledge: its rough plinth, string course and cornice."""
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('stone', x0, y0, x1, y1, z - 0.5, z + h)
    K.band('plinth', out, z - 0.5, z + 2.4 + 0.01 * k, 0.3)
    K.string_course('dress', out, z + 2.55 + 0.01 * k, out=0.4, h=0.3)
    K.cornice('dress', out, z + h + 0.01 * k, out=0.9, h=1.2)
    return out


hall(VX0 + BW, VY0, VX1 - BW, VY1, ZL, VH, 0)
for s in (-1, 1):                                 # the end bays, standing forward and a little taller
    xa, xb = (VX0, VX0 + BW) if s < 0 else (VX1 - BW, VX1)
    hall(xa, VY0 - 0.8, xb, VY1 + 0.8, ZL, VH + 1.2, 1 + (s > 0))
    K.hip('slate', xa, VY0 - 0.8, xb, VY1 + 0.8, ZL + VH + 1.2, 3.8, over=0.9)
K.hip('slate', VX0 + BW, VY0, VX1 - BW, VY1, ZL + VH, 4.6, over=0.9)
for k in range(BAYS):                             # the thirteen tall windows, pilasters between them
    x = VX0 + BW * (k + 0.5)
    y = VY0 - 0.8 if k in (0, BAYS - 1) else VY0
    arched_window(x, y, ZL + 3.4, 2.7, 8.6, 0.0, -1.0)
K.pilasters(VX0 + BW, VY0, VX1 - BW, VY0, BAYS - 2, ZL + 2.7, ZL + VH - 1.2, w=0.95, out=0.35, role='dress')
for y in (6.0, 10.5, 15.0):                       # and down the ends
    for x, nx in ((VX0, -1.0), (VX1, 1.0)):
        arched_window(x, y, ZL + 3.4, 2.4, 8.2, nx, 0.0)

# the lower switch house at the east end
SX0, SX1, SY0, SY1, SH = VX1, 45.0, 4.5, 16.5, 10.0
hall(SX0, SY0, SX1, SY1, ZL, SH, 3)
K.hip('slate', SX0, SY0, SX1, SY1, ZL + SH, 3.6, over=0.8)
for x in (35.2, 38.5, 41.8):
    arched_window(x, SY0, ZL + 3.2, 2.0, 5.2, 0.0, -1.0, panes=2)
for y in (7.5, 13.5):
    arched_window(SX1, y, ZL + 3.2, 2.0, 5.2, 1.0, 0.0, panes=2)

# ------------------------------------------------------------------ the penstocks on their saddles, the anchor blocks, the valve house
PIPES = [-13.5 + 3.0 * k for k in range(10)]
PR = 0.85


def pipe_z(y):
    return H(0.0, y) + 1.3


for k, x in enumerate(PIPES):
    tube(f'penstock{k}', M['rjPipe'], [PL.p(x, VY1 - 0.5, ZL + 1.3), PL.p(x, YS0, ZL + 1.3), PL.p(x, YS1, ZP + 1.3), PL.p(x, YS1 + 3.0, ZP + 1.3)], PR * S)
    for j in range(1, 8):
        y = YS0 + 1.0 + (YS1 - YS0 - 2.0) * j / 8
        g = H(x, y)
        K.box('concrete', x - 1.0, y - 0.35, x + 1.0, y + 0.35, g - 0.4, pipe_z(y) - PR + 0.15)
for y0, y1 in ((YS0 - 1.5, YS0 + 2.0), (34.0, 36.5), (YS1 - 1.5, YS1 + 2.5)):
    z0, z1 = H(0.0, y0), H(0.0, y1)
    K.box('concrete', PIPES[0] - 1.6, y0, PIPES[-1] + 1.6, y1, min(z0, z1) - 0.5, max(z0, z1) + 1.3 + PR + 0.5)

VVY0, VVY1, VVH = YS1 + 2.5, YS1 + 9.0, 6.5      # the valve house
hall(-16.0, VVY0, 16.0, VVY1, ZP, VVH, 4)
K.hip('slate', -16.0, VVY0, 16.0, VVY1, ZP + VVH, 3.2, over=0.8)
for x in (-11.0, -5.5, 5.5, 11.0):
    arched_window(x, VVY0, ZP + 2.9, 1.8, 3.0, 0.0, -1.0, panes=2)
K.opening('dress', 0.0, VVY0, ZP - 0.3, 3.4, 4.2, 0.0, -1.0, 'arch', 0.62)
K.opening('dark', 0.0, VVY0, ZP - 0.3, 2.6, 3.7, 0.0, -1.0, 'arch', 0.7)

# ------------------------------------------------------------------ the valley floor: the railway and its train, the road, the workers' houses, Såheim
RLY = -19.5
K.railway(-75.0, RLY, 75.0, RLY, M['rjBallast'])
for k, (x, role) in enumerate(((-34.0, 'wagon'), (-24.2, 'wagon2'), (-14.4, 'wagon'), (-4.6, 'wagon2'))):
    K.box(role, x, RLY - 1.4, x + 9.2, RLY + 1.4, 1.0, 3.9)
    K.prism_x(role, x - 0.1, x + 9.3, [(RLY - 1.5, 3.85), (RLY + 1.5, 3.85), (RLY, 4.35)])
    for wx in (x + 1.6, x + 7.6):
        K.box('dark', wx - 1.2, RLY - 1.25, wx + 1.2, RLY + 1.25, 0.45, 1.05)
K.box('wagon', 4.8, RLY - 1.4, 16.0, RLY + 1.4, 1.0, 4.2)          # the electric locomotive, its cab windows
K.box('dark', 4.6, RLY - 1.45, 16.2, RLY + 1.45, 1.6, 1.75)
for wx in (6.8, 14.0):
    K.box('dark', wx - 1.5, RLY - 1.25, wx + 1.5, RLY + 1.25, 0.45, 1.05)
K.opening('glass', 4.8, RLY, 2.6, 2.0, 0.9, -1.0, 0.0, 'rect', 0.1)
K.box('dark', 9.4, RLY - 0.2, 11.4, RLY + 0.2, 4.2, 5.4)
for k in range(19):                               # the road is the ground's asphalt; its dashed centre line
    x = -74.0 + 8.0 * k
    K.clipped('white', [(x, -28.09), (x + 4.0, -28.09), (x + 4.0, -27.91), (x, -27.91)], 0.0, 0.03)

HOUSE_KEYS = list(HOUSE_PAINT)
houses = 0
for row, (y0, y1) in enumerate(((-43.0, -35.0), (-59.0, -51.0))):
    for k in range(8):
        x0 = -60.0 + 14.0 * k
        x1 = x0 + 10.0
        if max(PL.r(x0, y0), PL.r(x1, y0), PL.r(x0, y1), PL.r(x1, y1)) > PL.reach - 1.5 or x1 > (20.0 if row else 10.0):
            continue
        K.house(x0, y0, x1, y1, 6.6, HOUSE_KEYS[(k + row) % 4], roof='roofDark', trim='trim', front=(0.0, -1.0), door='door', storey=3.0)
        houses += 1

QX0, QX1, QY0, QY1, QH = 12.0, 40.0, -42.0, -31.0, 13.0       # Såheim power station, its tower at the east end
hall(QX0, QY0, QX1, QY1, 0.0, QH, 5)
K.hip('slate', QX0, QY0, QX1, QY1, QH, 4.0, over=0.8)
for k in range(6):
    arched_window(QX0 + 2.6 + 4.55 * k, QY0, 3.2, 2.3, 7.6, 0.0, -1.0)
TX0, TX1, TY0, TY1, TH = 40.0, 47.0, -43.0, -35.0, 24.0
hall(TX0, TY0, TX1, TY1, 0.0, TH, 6)
K.polygon_roof('slate', [(TX0 - 0.8, TY0 - 0.8), (TX1 + 0.8, TY0 - 0.8), (TX1 + 0.8, TY1 + 0.8), (TX0 - 0.8, TY1 + 0.8)], ((TX0 + TX1) / 2, (TY0 + TY1) / 2, TH + 6.5), TH - 0.02)
for z in (6.0, 13.0):
    arched_window((TX0 + TX1) / 2, TY0, z, 1.8, 4.6, 0.0, -1.0, panes=2)
for x in (TX0 + 1.9, TX1 - 1.9):                 # the belfry-like pair under the tower's roof
    arched_window(x, TY0, 19.0, 1.3, 2.6, 0.0, -1.0, panes=2)
print('HOUSES', houses)


# ------------------------------------------------------------------ trees: pines on the slopes and the ledge, birches in the town
def pine(x, y, h, seed):
    """A spruce-dark pine: a straight trunk, its crown a stack of tiers narrowing to the top."""
    lr = random.Random(seed)
    z = H(x, y)
    tube(f'pineTrunk{seed}', M['rjBark'], [PL.p(x, y, z - 0.3), PL.p(x, y, z + h * 0.5)], 0.3 * S)
    for j in range(4):
        t = j / 3
        K.blob('pine', x + lr.uniform(-0.2, 0.2), y + lr.uniform(-0.2, 0.2), z + h * (0.32 + 0.55 * t), 2.2 * (1.0 - 0.6 * t), 0.75)


def birch(x, y, h, seed):
    lr = random.Random(seed)
    tube(f'birchTrunk{seed}', M['rjBirchBark'], [PL.p(x, y, -0.2), PL.p(x + 0.3, y, h * 0.7)], 0.2 * S)
    for k in range(5):
        a = 2 * math.pi * k / 5
        K.blob('birch', x + 1.0 * math.cos(a), y + 1.0 * math.sin(a), h * 0.72 + lr.uniform(-0.4, 0.6), lr.uniform(1.3, 1.7), 1.1)


placed = []
for k in range(1500):
    x, y = rng.uniform(-68.0, 68.0), rng.uniform(-68.0, 68.0)
    if PL.r(x, y) > PL.reach - 3.0 or y - river(x) < 8.0 or any(math.hypot(x - px, y - py) < 5.5 for px, py in placed):
        continue
    if (-42.0 < x < 52.0 and y < YS0 + 1.0) or (abs(x) < 19.0 and y < YS1 + 12.0):
        continue
    placed.append((x, y))
for k, (x, y) in enumerate(placed):
    pine(x, y, rng.uniform(9.0, 13.0), k)
for k, (x, y) in enumerate([(-6.0, -40.0), (9.0, -47.0), (-30.0, -33.5), (52.0, -30.0), (-46.0, -48.0), (10.0, -55.0)]):
    if PL.r(x, y) < PL.reach - 3.0:
        birch(x, y, rng.uniform(7.0, 9.0), k)
print('PINES', len(placed))

spots = [(-20.0, -31.0), (-19.0, -46.0), (2.0, -32.0), (14.0, -27.0), (30.0, -27.0), (-40.0, -46.5), (-8.0, -47.5), (20.0, -45.5)]
spots = [(x, y, 0.0) for x, y in spots] + [(-20.0, -1.0, ZL), (8.0, 0.0, ZL), (26.0, 0.0, ZL)]
K.people(spots, PL.people_scale(1.0), seed=1911)

K.build({'stone': M['rjStone'], 'dress': M['rjDress'], 'plinth': M['rjPlinth'], 'slate': M['rjSlate'], 'glass': M['rjGlass'], 'bar': M['rjBar'],
         'dark': M['rjDark'], 'concrete': M['rjConcrete'], 'water': M['rjWater'], 'wagon': M['rjWagon'], 'wagon2': M['rjWagon2'], 'roofDark': M['rjRoof'],
         'trim': M['rjTrim'], 'door': M['rjDoor'], 'pine': M['rjPine'], 'birch': M['rjBirch'], 'sleeper': M['rjBark'], 'rail': M['rjPipe'],
         'white': M['rjTrim'], **{key: M['rj' + key] for key in HOUSE_PAINT}})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the station's front turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('rjukan')

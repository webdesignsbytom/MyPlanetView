# The Roman Temple of Évora in the high-quality look (hq.py, parts.py), laid out in metres: the granite
# podium of the 1st century, 25 by 15 metres and 3.5 high, with its moulded foot and crown; the fourteen
# columns that stand, six across the front and four more down each side, each a fluted granite shaft on a
# round white marble base under a marble Corinthian capital of two rows of acanthus, volutes and abacus;
# the granite architrave of two fasciae over them, and the frieze along the front; the paved square round
# it, the garden on its west with its hedges and trees, the lamps and the people.
# Run: blender -b --factory-startup -P evora.py -- evora-1024.png 1024 evora.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(2063)
PL = Plan(0.068, origin=(0.0, 0.0))
S = PL.S
M['evGranite'] = cavity(ashlar('evGranite', '#a39e94', '#948f85', '#aaa59b', 1.3, 0.6, S), 0.02, 0.5)
M['evShaft'] = cavity(material('evShaft', '#a7a298', 0.8, vary='#9a958b', vary_scale=30, bump=0.25, bump_scale=300), 0.02, 0.5)
M['evMarble'] = cavity(material('evMarble', '#ece7dc', 0.45, vary='#e2dccf', vary_scale=18, bump=0.05, bump_scale=220), 0.03, 0.55)
M['evPaving'] = masonry('evPaving', '#d9d3c7', '#b8b1a4', scale=260.0, vary='#cec8bb')
M['evHedge'] = material('evHedge', '#4f7d3c', 0.9, vary='#456f34', vary_scale=30, bump=0.3, bump_scale=200)
bpy.data.objects['turf'].data.materials[0] = M['evPaving']
BEFORE = set(bpy.data.objects)
K = Kit(PL)

PW, PD0, PD1, P = 7.5, -12.5, 12.5, 3.5                                                         # the podium's half width, ends and height
SHAFT, BASE, CAP = 6.1, 0.45, 1.05


def column(x, y):
    z = P + BASE
    lathe(f'base{x:.0f}{y:.0f}', M['evMarble'], [(r * S, h * S) for r, h in ((0.86, 0.0), (0.86, 0.12), (0.78, 0.16), (0.8, 0.27), (0.68, 0.33), (0.66, 0.4), (0.61, BASE))],
          PL.p(x, y, P), segs=24, smooth=True)
    flutes = [(x + (0.6 if k % 2 == 0 else 0.54) * math.cos(math.pi * k / 24), y + (0.6 if k % 2 == 0 else 0.54) * math.sin(math.pi * k / 24)) for k in range(48)]
    K.solid('shaft', flutes, z - 0.02, z + SHAFT)
    z += SHAFT
    lathe(f'cap{x:.0f}{y:.0f}', M['evMarble'], [(r * S, h * S) for r, h in ((0.6, 0.0), (0.64, 0.12), (0.7, 0.6), (0.8, CAP), (0.0, CAP))], PL.p(x, y, z), segs=20, smooth=True)
    for row, (zz, rr) in enumerate(((0.32, 0.66), (0.66, 0.74))):                               # the two rows of acanthus
        for k in range(8):
            a = 2 * math.pi * (k + 0.5 * row) / 8
            K.blob('marble', x + rr * math.cos(a), y + rr * math.sin(a), z + zz, 0.2, 1.6)
    for k in range(4):                                                                            # the volutes under the abacus's corners
        a = math.pi / 4 + k * math.pi / 2
        K.blob('marble', x + 0.86 * math.cos(a), y + 0.86 * math.sin(a), z + CAP - 0.12, 0.2)
    K.box('marble', x - 0.95, y - 0.95, x + 0.95, y + 0.95, z + CAP, z + CAP + 0.22)


# ------------------------------------------------------------------ the podium
POD = [(-PW, PD0), (PW, PD0), (PW, PD1), (-PW, PD1)]
K.box('granite', -PW, PD0, PW, PD1, -0.2, P)
K.band('granite', POD, -0.2, 0.5, 0.45)
K.band('granite', POD, 0.5, 0.75, 0.25)
K.band('granite', POD, P - 0.55, P - 0.3, 0.2)
K.band('granite', POD, P - 0.3, P, 0.35)
for x, y, w, d, h in ((2.0, 6.0, 2.4, 1.2, 0.7), (-3.0, 9.0, 1.6, 1.0, 0.5), (4.5, 10.5, 1.2, 1.2, 0.9)):   # stones fallen on the podium
    K.turned_box('granite', x, y, w, d, P - 0.05, P + h, rng.uniform(-0.4, 0.4))

# ------------------------------------------------------------------ the columns, architrave and frieze
YF = PD0 + 1.2
XS = (-6.3, -3.78, -1.26, 1.26, 3.78, 6.3)
SIDE = [YF + 2.6 * k for k in range(1, 5)]
for x in XS:
    column(x, YF)
for x in (XS[0], XS[-1]):
    for y in SIDE:
        column(x, y)
TOP = P + BASE + SHAFT + CAP + 0.22
for x0, y0, x1, y1 in ((XS[0] - 0.95, YF - 0.95, XS[-1] + 0.95, YF + 0.95), (XS[0] - 0.95, YF - 0.95, XS[0] + 0.95, SIDE[-1] + 0.95),
                       (XS[-1] - 0.95, YF - 0.95, XS[-1] + 0.95, SIDE[-1] + 0.95)):
    K.box('shaft', x0 + 0.1, y0 + 0.1, x1 - 0.1, y1 - 0.1, TOP, TOP + 0.5)
    K.box('shaft', x0, y0, x1, y1, TOP + 0.5, TOP + 1.05)
    K.box('shaft', x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, TOP + 1.05, TOP + 1.2)
K.box('shaft', XS[0] - 0.85, YF - 0.85, XS[-1] + 0.85, YF + 0.85, TOP + 1.2, TOP + 2.0)          # the frieze along the front
K.box('shaft', XS[0] - 1.05, YF - 1.05, XS[-1] - 3.4, YF + 1.05, TOP + 2.0, TOP + 2.35)

# ------------------------------------------------------------------ the square, the garden, trees, lamps and people
slab('garden', M['lawn'], [PL.xy(x, y) for x, y in ((-30.0, -16.0), (-13.0, -16.0), (-13.0, 18.0), (-30.0, 18.0))], G - 0.003, G, margin=0.005)
for y0, y1 in ((-14.0, -3.0), (3.0, 16.0)):
    K.box('hedge', -13.6, y0, -12.6, y1, -0.2, 1.0)
for x, y in ((-17.0, -8.0), (-18.0, 4.0), (-15.0, 12.0), (13.0, 12.0)):
    if PL.r(x, y) < PL.reach - 3.5:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=7.5 * S, r=3.0 * S, mat=rng.choice(('leaf', 'leafDark')))
for x, y in ((10.5, -10.0), (-10.5, -14.0), (10.5, 8.0)):
    K.lamp(x, y, 4.2)
K.people([(rng.uniform(-11.0, 16.0), rng.uniform(-18.0, -14.0)) for _ in range(9)] + [(rng.uniform(9.5, 16.0), rng.uniform(-12.0, 12.0)) for _ in range(5)],
         PL.people_scale(), seed=2063)

K.build({'granite': M['evGranite'], 'shaft': M['evShaft'], 'marble': M['evMarble'], 'hedge': M['evHedge'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('evora')

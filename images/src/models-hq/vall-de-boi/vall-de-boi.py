# Sant Climent de Taüll in the high-quality look (hq.py, parts.py), laid out in metres: the Romanesque
# church of the Vall de Boí, consecrated in 1123; its tall square bell tower of six storeys at the
# south-east corner, each storey ringed by a Lombard band of little blind arches between corner
# lesenes, its openings growing from slits to paired arches, under a low pyramid roof; the basilica's
# nave and two aisles under roofs of stone slabs; the three apses at the east, the great one divided by
# lesenes into bays with blind arches under its eaves; all in the valley's grey rubble stone; the
# churchyard wall, its gate and path, a few trees and people.
# Run: blender -b --factory-startup -P vall-de-boi.py -- vall-de-boi-1024.png 1024 vall-de-boi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(431)
PL = Plan(0.07, origin=(2.5, -2.0))
S = PL.S
M['tlStone'] = cavity(masonry('tlStone', '#a99c86', '#857a68', scale=45.0, vary='#9b8e78'), 0.02, 0.45)
M['tlTrim'] = cavity(ashlar('tlTrim', '#b0a38c', '#a39680', '#aa9d86', 0.5, 0.22, S), 0.02, 0.45)
M['tlRecess'] = material('tlRecess', '#8a7f6c', 0.9, vary='#807562', vary_scale=20)
M['tlSlab'] = banded(material('tlSlab', '#77746c', 0.8, vary='#6b6861', vary_scale=12), 'Z', 40.0, strength=0.4)
M['tlWall'] = masonry('tlWall', '#a3967f', '#7f735f', scale=90.0, vary='#958871')
M['tlGravel'] = material('tlGravel', '#cbbfa6', 0.95, vary='#bfb398', vary_scale=60, bump=0.15, bump_scale=400)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def edges(outline):
    return [(outline[k], outline[(k + 1) % len(outline)]) for k in range(len(outline))]


# ------------------------------------------------------------------ the basilica: nave, aisles and apses
EX, WX = -5.0, 13.0                                                                               # the east and west walls
NW, AW = 3.6, 7.4                                                                                 # the nave's and the aisles' half widths
K.prism_x('stone', EX, WX, [(-NW, -0.2), (NW, -0.2), (NW, 9.3), (0.0, 11.9), (-NW, 9.3)])
K.prism_x('slab', EX - 0.35, WX + 0.35, [(-4.2, 9.25), (0.0, 12.35), (4.2, 9.25), (4.2, 8.95), (0.0, 12.05), (-4.2, 8.95)])
for sy in (-1.0, 1.0):
    K.prism_x('stone', EX, WX, [(sy * AW, -0.2), (sy * NW, -0.2), (sy * NW, 7.6), (sy * AW, 5.6)])
    K.prism_x('slab', EX - 0.3, WX + 0.3, [(sy * (AW + 0.5), 5.45), (sy * NW, 7.75), (sy * NW, 8.05), (sy * (AW + 0.5), 5.75)])
K.plinth('trim', rect(EX, -AW, WX, AW), h=0.7, out=0.25)
K.string_course('trim', [(EX, -NW), (WX, -NW), (WX, NW), (EX, NW)], 9.2, out=0.2, h=0.25)
for k in range(4):                                                                                # the south aisle's windows and the door
    x = -1.0 + 4.0 * k
    if k != 2:
        K.opening('trim', x, -AW, 2.9, 0.9, 1.9, 0.0, -1.0, 'round', 0.3)
        K.opening('dark', x, -AW, 3.05, 0.5, 1.6, 0.0, -1.0, 'round', 0.4)
K.portal(7.0, -AW, 0.0, 1.8, 3.2, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='shade', step=0.3)
for k in range(5):                                                                                # the nave's little windows over the aisles
    x = -1.5 + 3.4 * k
    for sy in (-1.0, 1.0):
        K.opening('dark', x, sy * NW, 8.15, 0.35, 0.8, 0.0, sy, 'round', 0.3)
K.portal(WX, 0.0, 0.0, 2.0, 3.6, 1.0, 0.0, orders=2, shape='round', frame='trim', inner='shade', step=0.3)
K.opening('trim', WX, 0.0, 6.0, 1.0, 1.8, 1.0, 0.0, 'round', 0.3)
K.opening('dark', WX, 0.0, 6.15, 0.6, 1.5, 1.0, 0.0, 'round', 0.4)
K.relief('stone', EX, 0.0, -1.0, 0.0, -0.1, 0.15, [(-NW, 9.3), (NW, 9.3), (0.0, 11.9)])            # the east gable over the apse
K.opening('trim', EX, 0.0, 10.0, 0.7, 1.0, -1.0, 0.0, 'round', 0.45)
K.opening('dark', EX, 0.0, 10.1, 0.4, 0.8, -1.0, 0.0, 'round', 0.55)
K.apse(EX, 0.0, 3.4, 8.0, 2.4, 180.0, roof='slab', bays=4, frieze=3, windows=(-35.0, 0.0, 35.0))
for sy in (-1.0, 1.0):
    K.apse(EX, sy * 5.5, 1.75, 5.2, 1.4, 180.0, roof='slab', bays=2, frieze=3, windows=(0.0,))

# ------------------------------------------------------------------ the bell tower
TX0, TX1, TY0, TY1 = -5.1, 0.3, -12.8, -7.4
TOWER = rect(TX0, TY0, TX1, TY1)
STOREYS = (0.0, 5.6, 9.0, 12.4, 15.8, 19.2, 22.6)
K.box('stone', TX0, TY0, TX1, TY1, -0.2, STOREYS[-1])
K.plinth('trim', TOWER, h=0.8, out=0.25)
for k, ((x0, y0), (x1, y1)) in enumerate(edges(TOWER)):
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    for u in (0.45, length - 0.45):                                                               # the corner lesenes
        K.relief('trim', x0 + ux * u, y0 + uy * u, nx, ny, -0.2, 0.2, [(-0.45, 0.8), (0.45, 0.8), (0.45, STOREYS[-1] - 0.3), (-0.45, STOREYS[-1] - 0.3)])
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    K.opening('dark', mx, my, 3.0, 0.25, 1.0, nx, ny, 'rect', 0.3)                                # a slit in the foot
    K.opening('trim', mx, my, 6.6, 0.9, 1.6, nx, ny, 'round', 0.3)                                # a single window
    K.opening('dark', mx, my, 6.75, 0.5, 1.3, nx, ny, 'round', 0.4)
    K.opening('trim', mx, my, 9.9, 1.3, 1.8, nx, ny, 'round', 0.3)
    K.opening('dark', mx, my, 10.05, 0.85, 1.5, nx, ny, 'round', 0.4)
    for z in STOREYS[3:-1]:                                                                       # paired arches over the rest
        K.opening('trim', mx, my, z + 0.75, 2.6, 2.05, nx, ny, 'round', 0.3)
        for u in (-0.6, 0.6):
            K.opening('dark', mx + ux * u, my + uy * u, z + 0.85, 0.95, 1.7, nx, ny, 'round', 0.4)
        K.relief('trim', mx, my, nx, ny, -0.2, 0.22, [(-0.13, z + 0.85), (0.13, z + 0.85), (0.13, z + 2.25), (-0.13, z + 2.25)])   # the colonnette
        K.relief('trim', mx, my, nx, ny, -0.2, 0.25, [(-0.25, z + 2.25), (0.25, z + 2.25), (0.25, z + 2.45), (-0.25, z + 2.45)])   # its capital
for z in STOREYS[1:]:
    K.lombard(TOWER, z, size=1.05, h=0.6)
K.hip('slab', TX0, TY0, TX1, TY1, STOREYS[-1], 2.6, over=0.35)
K.spire((TX0 + TX1) / 2, (TY0 + TY1) / 2, STOREYS[-1] + 2.5, 0.06, 1.3, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='towerCross')

# ------------------------------------------------------------------ the churchyard, its wall and gate, trees and people
YARD = rect(-11.0, -16.0, 16.0, 10.0)
slab('path', M['tlGravel'], [PL.xy(x, y) for x, y in ((5.8, -16.0), (8.2, -16.0), (8.2, -AW - 0.2), (5.8, -AW - 0.2))], G - 0.003, G, margin=0.005)
for (x0, y0), (x1, y1) in edges(YARD):
    if y0 == y1 == -16.0:
        for xa, xb, ca, cb in ((x0 - 0.35, 5.2, x0 - 0.45, 5.25), (8.8, x1 + 0.35, 8.75, x1 + 0.45)):
            K.box('wall', xa, y0 - 0.35, xb, y0 + 0.35, -0.2, 1.1)
            K.box('trim', ca, y0 - 0.45, cb, y0 + 0.45, 1.1, 1.3)
        for x in (5.2, 8.8):
            K.box('wall', x - 0.45, y0 - 0.45, x + 0.45, y0 + 0.45, -0.2, 1.8)
            K.hip('slab', x - 0.45, y0 - 0.45, x + 0.45, y0 + 0.45, 1.8, 0.5, over=0.1)
    else:
        xa, xb, ya, yb = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
        if xa != xb:
            K.box('wall', xa - 0.35, ya - 0.35, xb + 0.35, yb + 0.35, -0.2, 1.1)
            K.box('trim', xa - 0.45, ya - 0.45, xb + 0.45, yb + 0.45, 1.1, 1.3)
            continue
        K.box('wall', xa - 0.35, ya + 0.35, xb + 0.35, yb - 0.35, -0.2, 1.1)                       # the side walls stop between the end walls
        K.box('trim', xa - 0.45, ya + 0.45, xb + 0.45, yb - 0.45, 1.1, 1.3)
for x, y in ((18.5, 1.5), (-7.0, 13.0), (12.0, 12.5)):
    if PL.r(x, y) < PL.reach - 2.5:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(7.0, 9.0) * S, r=2.8 * S, mat=rng.choice(('leaf', 'leafDark')))
for x, y in ((4.0, 15.0), (18.0, -6.5)):
    if PL.r(x, y) < PL.reach - 2.0:
        fir(f'fir{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(8.0, 10.0) * S, r=1.9 * S)
K.people([(rng.uniform(5.5, 8.5), rng.uniform(-15.0, -9.0)) for _ in range(4)] + [(rng.uniform(-9.0, 14.0), rng.uniform(-15.0, -13.0)) for _ in range(3)],
         PL.people_scale(), seed=431)

K.build({'stone': M['tlStone'], 'trim': M['tlTrim'], 'recess': M['tlRecess'], 'slab': M['tlSlab'], 'wall': M['tlWall'], 'dark': M['shadow'],
         'shade': M['shadow'], 'door': M['door'], 'glass': M['window'], 'iron': M['iron']})

R = Matrix.Rotation(math.radians(18.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('vall-de-boi')

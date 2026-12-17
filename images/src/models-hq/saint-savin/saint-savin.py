# The abbey church of Saint-Savin-sur-Gartempe in the high-quality look (hq.py, parts.py), laid out in
# metres: the Romanesque church of the 11th century; its west porch tower with the great arch, corner
# buttresses and paired belfry openings, crowned in the 14th century with pinnacles, gablets and the
# octagonal stone spire with its lucarnes and crockets, 77 metres to the cross; the hall nave under one
# slate roof, its buttresses and round-headed windows; the transept with its gable windows, the crossing
# tower and its pyramid roof; the choir, apse, ambulatory and five radiating chapels of the chevet; all in
# pale limestone; the Gartempe in front with the Pont-Vieux's pointed arches, the meadow, trees and people.
# Run: blender -b --factory-startup -P saint-savin.py -- saint-savin-1024.png 1024 saint-savin.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(230)
PL = Plan(0.0272, origin=(28.0, -8.0))
S = PL.S
M['ssStone'] = cavity(ashlar('ssStone', '#ddd4c1', '#cac0ac', '#d4cab6', 0.5, 0.22, S), 0.02, 0.45)
M['ssSpire'] = cavity(ashlar('ssSpire', '#cbc3b2', '#b9b19f', '#c2baa8', 0.5, 0.22, S), 0.02, 0.45)
M['ssTrim'] = cavity(material('ssTrim', '#e9e2d3', 0.6, vary='#e0d8c8', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.45)
M['ssSlate'] = banded(material('ssSlate', '#5e6571', 0.6, vary='#555c68', vary_scale=12), 'Z', 150.0, strength=0.35)
M['ssGravel'] = material('ssGravel', '#d9cfba', 0.95, vary='#cdc2ab', vary_scale=60, bump=0.15, bump_scale=400)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

HALL, ROOF = 17.0, 26.0                                                                          # the walls' and the ridge's heights


def faces(x0, y0, x1, y1):
    return (((x0 + x1) / 2, y0, 0.0, -1.0), (x1, (y0 + y1) / 2, 1.0, 0.0), ((x0 + x1) / 2, y1, 0.0, 1.0), (x0, (y0 + y1) / 2, -1.0, 0.0))


# ------------------------------------------------------------------ the west tower and its spire
TX0, TX1, TW, TH = -10.0, 0.0, 5.0, 30.0
TOWER = [(TX0, -TW), (TX1, -TW), (TX1, TW), (TX0, TW)]
TCX = (TX0 + TX1) / 2
K.box('stone', TX0, -TW, TX1, TW, -0.2, TH)
K.plinth('stone', TOWER, h=1.2, out=0.35)
for z in (14.0, 20.0):
    K.string_course('trim', TOWER, z, out=0.25, h=0.35)
K.cornice('trim', TOWER, TH, out=0.5, h=0.8)
for x, y in TOWER:                                                                                # a pair of buttresses at each corner
    sx, sy = math.copysign(1.0, x - TCX), math.copysign(1.0, y)
    K.buttress(x, y - sy * 1.4, sx, 0.0, 1.3, 1.2, 18.0, steps=2, role='stone')
    K.buttress(x - sx * 1.4, y, 0.0, sy, 1.3, 1.2, 18.0, steps=2, role='stone')
for mx, my, nx, ny in faces(TX0, -TW, TX1, TW):
    tx, ty = -ny, nx
    for u in (-1.5, 1.5):
        K.opening('trim', mx + tx * u, my + ty * u, 21.4, 2.0, 5.0, nx, ny, 'round', 0.45)
        K.opening('dark', mx + tx * u, my + ty * u, 21.6, 1.5, 4.6, nx, ny, 'round', 0.55)
    K.window(mx, my, 15.2, 1.0, 2.4, nx, ny, shape='round', frame='trim', glass='glass', depth=0.3)
K.portal(TX0, 0.0, 0.0, 4.4, 8.0, -1.0, 0.0, orders=3, shape='round', frame='trim', inner='shade', step=0.4)
for x, y in TOWER:                                                                                # pinnacles at the corners
    K.pinnacle(x + (TCX - x) * 0.08, y * 0.92, TH, 6.4, 1.2, shaft='spire', top='spire', crockets='spire')
for mx, my, nx, ny in faces(TX0, -TW, TX1, TW):                                                    # gablets over each face
    tx, ty = -ny, nx
    K.pediment(mx - tx * 2.6, my - ty * 2.6, mx + tx * 2.6, my + ty * 2.6, TH, 3.4, out=0.2, role='spire', fill='spire')
SPIRE_Z, SPIRE_H = TH, 44.5
K.spire(TCX, 0.0, SPIRE_Z, 4.3, SPIRE_H, M['ssSpire'], sides=8, crockets='spire', finial='cross', finial_mat=M['iron'],
        bands=(0.3, 0.62), band_mat=M['ssTrim'], name='spire')
for k in range(4):                                                                                # lucarnes on alternate faces
    a = math.pi / 8 + k * math.pi / 2
    r = 3.5
    K.dormer(TCX + r * math.cos(a), r * math.sin(a), TH + 6.0, 0.9, 1.8, math.cos(a), math.sin(a), wall='spire', roof='spire', glass='dark', out=1.2)

# ------------------------------------------------------------------ the hall nave
NX0, NX1, NW = TX1, 42.0, 8.5
K.box('stone', NX0, -NW, NX1, NW, -0.2, HALL)
K.plinth('stone', [(NX0, -NW), (NX1, -NW), (NX1, NW), (NX0, NW)], h=1.0, out=0.3)
K.cornice('trim', [(NX0, -NW), (NX1, -NW), (NX1, NW), (NX0, NW)], HALL, out=0.4, h=0.6)
K.prism_x('slate', NX0 - 0.3, NX1, [(-NW - 0.6, HALL - 0.1), (NW + 0.6, HALL - 0.1), (0.0, ROOF)])
for k in range(8):
    x = 2.6 + 5.0 * k
    K.window(x + 2.5, -NW, 6.0, 1.5, 4.4, 0.0, -1.0, shape='round', frame='trim', glass='glass', depth=0.35)
    K.window(x + 2.5, NW, 6.0, 1.5, 4.4, 0.0, 1.0, shape='round', frame='trim', glass='glass', depth=0.35)
    K.buttress(x, -NW, 0.0, -1.0, 1.4, 1.2, 13.0, steps=2, role='stone')
    K.buttress(x, NW, 0.0, 1.0, 1.4, 1.2, 13.0, steps=2, role='stone')
K.portal(20.0, -NW, 0.0, 2.6, 4.6, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='shade', step=0.35)

# ------------------------------------------------------------------ the transept and the crossing tower
RX0, RX1, RY = NX1, 52.0, 14.0
K.box('stone', RX0, -RY, RX1, RY, -0.2, HALL)
K.plinth('stone', [(RX0, -RY), (RX1, -RY), (RX1, RY), (RX0, RY)], h=1.0, out=0.3)
K.cornice('trim', [(RX0, -RY), (RX1, -RY), (RX1, RY), (RX0, RY)], HALL, out=0.4, h=0.6)
K.prism_y('slate', -RY - 0.3, RY + 0.3, [(RX0 - 0.6, HALL - 0.1), (RX1 + 0.6, HALL - 0.1), ((RX0 + RX1) / 2, ROOF - 0.6)])
for sy in (-1, 1):
    K.relief('stone', (RX0 + RX1) / 2, sy * (RY + 0.3), 0.0, float(sy), -0.4, 0.05, [(-5.6, HALL - 0.1), (5.6, HALL - 0.1), (0.0, ROOF - 0.9)])
    K.window((RX0 + RX1) / 2, sy * RY, 7.0, 1.8, 5.0, 0.0, float(sy), shape='round', frame='trim', glass='glass', depth=0.35)
    K.window((RX0 + RX1) / 2, sy * (RY + 0.3), HALL + 2.4, 1.1, 2.4, 0.0, float(sy), shape='round', frame='trim', glass='glass', depth=0.3)
    for x in (RX0, RX1):
        K.buttress(x, sy * RY, 0.0, float(sy), 1.4, 1.2, 14.0, steps=2, role='stone')
CT0, CT1, CTH = 44.0, 50.0, 32.0
K.box('stone', CT0, -3.0, CT1, 3.0, HALL, CTH)
K.cornice('trim', [(CT0, -3.0), (CT1, -3.0), (CT1, 3.0), (CT0, 3.0)], CTH, out=0.4, h=0.6)
for mx, my, nx, ny in faces(CT0, -3.0, CT1, 3.0):
    tx, ty = -ny, nx
    for u in (-1.1, 1.1):
        K.opening('trim', mx + tx * u, my + ty * u, 26.0, 1.5, 3.6, nx, ny, 'round', 0.45)
        K.opening('dark', mx + tx * u, my + ty * u, 26.2, 1.1, 3.2, nx, ny, 'round', 0.55)
K.hip('slate', CT0 - 0.4, -3.4, CT1 + 0.4, 3.4, CTH, 5.0, over=0.0)

# ------------------------------------------------------------------ the chevet
CX1, AX, AR = 57.0, 57.0, 6.0
K.box('stone', RX1, -6.0, CX1, 6.0, -0.2, 15.0)
K.prism_x('slate', RX1, CX1, [(-6.6, 14.9), (6.6, 14.9), (0.0, 21.0)])
lathe('apse', M['ssStone'], [(AR * S, 0.0), (AR * S, 15.2 * S)], PL.p(AX, 0.0, -0.2), segs=24)
lathe('apseRoof', M['ssSlate'], [((AR + 0.5) * S, 0.0), ((AR + 0.5) * S, 0.2 * S), (0.0, 5.8 * S)], PL.p(AX, 0.0, 14.9), segs=24)
lathe('ambulatory', M['ssStone'], [(9.4 * S, 0.0), (9.4 * S, 8.6 * S)], PL.p(AX, 0.0, -0.2), segs=32)
lathe('ambulatoryRoof', M['ssSlate'], [(9.9 * S, 0.0), (9.9 * S, 0.2 * S), (AR * S, 3.0 * S)], PL.p(AX, 0.0, 8.3), segs=32)
for k in range(5):
    a = -math.radians(72) + k * math.radians(36)
    cx, cy = AX + 10.0 * math.cos(a), 10.0 * math.sin(a)
    lathe(f'chapel{k}', M['ssStone'], [(3.0 * S, 0.0), (3.0 * S, 7.0 * S)], PL.p(cx, cy, -0.2), segs=16)
    lathe(f'chapelRoof{k}', M['ssSlate'], [(3.3 * S, 0.0), (3.3 * S, 0.2 * S), (0.0, 2.6 * S)], PL.p(cx, cy, 6.7), segs=16)
    K.window(AX + 13.0 * math.cos(a), 13.0 * math.sin(a), 2.4, 0.9, 2.6, math.cos(a), math.sin(a), shape='round', frame='trim', glass='glass', depth=0.3)
for k in range(5):
    a = math.radians(-60 + 30 * k)
    K.window(AX + AR * math.cos(a), AR * math.sin(a), 10.0, 1.0, 2.8, math.cos(a), math.sin(a), shape='round', frame='trim', glass='glass', depth=0.3)

# ------------------------------------------------------------------ the square, the Gartempe and the Pont-Vieux, trees and people
RIVER0, RIVER1 = -40.0, -27.0
slab('square', M['ssGravel'], [PL.xy(x, y) for x, y in ((-28.0, -14.0), (TX0, -14.0), (TX0, 14.0), (-28.0, 14.0))], G - 0.003, G, margin=0.005)
slab('path', M['ssGravel'], [PL.xy(x, y) for x, y in ((14.0, RIVER1 + 0.6), (17.0, RIVER1 + 0.6), (21.5, -NW - 1.4), (18.5, -NW - 1.4))], G - 0.003, G, margin=0.005)
slab('river', M['water'], [PL.xy(x, y) for x, y in ((-80.0, RIVER0), (120.0, RIVER0), (120.0, RIVER1), (-80.0, RIVER1))], G - 0.003, G, margin=0.005)
BX0, BX1 = 13.0, 18.0                                                                             # the Pont-Vieux
K.box('stone', BX0, RIVER0 - 1.5, BX1, RIVER1 + 0.6, -0.2, 4.2)
for k in range(4):
    y = RIVER0 + 0.8 + (RIVER1 - RIVER0 - 1.6) * (k + 0.5) / 4
    for x, nx in ((BX0, -1.0), (BX1, 1.0)):
        K.opening('dark', x, y, -0.1, 2.4, 3.0, nx, 0.0, 'pointed', 0.5)
for k in range(3):
    y = RIVER0 + 0.8 + (RIVER1 - RIVER0 - 1.6) * (k + 1) / 4
    K.prism_y('stone', y - 0.9, y + 0.9, [(BX0 - 1.6, -0.2), (BX0, -0.2), (BX0, 3.0)])            # the cutwaters
    K.prism_y('stone', y - 0.9, y + 0.9, [(BX1, -0.2), (BX1 + 1.6, -0.2), (BX1, 3.0)])
for x in (BX0, BX1 - 0.5):
    K.box('stone', x, RIVER0 - 1.5, x + 0.5, RIVER1 + 0.6, 4.2, 5.2)
for x, y in ((-20.0, -22.0), (-4.0, -20.0), (32.0, -20.0), (46.0, -22.0), (-24.0, 20.0), (64.0, 16.0), (8.0, 20.0), (34.0, 22.0)):
    if PL.r(x, y) < PL.reach - 4.0:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(9.0, 12.0) * S, r=3.8 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-24.0, -13.0), rng.uniform(-10.0, 10.0)) for _ in range(8)] + [(rng.uniform(14.5, 16.5), rng.uniform(-22.0, -12.0)) for _ in range(3)],
         PL.people_scale(), seed=230)

K.build({'stone': M['ssStone'], 'spire': M['ssSpire'], 'trim': M['ssTrim'], 'slate': M['ssSlate'], 'glass': M['window'], 'dark': M['shadow'],
         'shade': M['shadow'], 'door': M['door'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(30.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('saint-savin')

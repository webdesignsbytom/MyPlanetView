# The Hôtel Negresco in the high-quality look (hq.py), laid out in metres: the Belle Époque hotel on
# the Promenade des Anglais in Nice; its white front with the tall windows of the ground floor, the rows
# of windows with their iron balconies, the cornice and the grey mansard with its dormers; the rotunda
# on its corner at the Rue de Rivoli under the famous pink dome with its white ribs and green-tipped
# lantern; the green canopy over the door; the neighbouring hotels in pastel colours; the Promenade
# des Anglais with its palms down the middle and along the walk, its lamps and the blue chairs, the
# flags over the door, the pebble beach with its parasols and loungers, the Baie des Anges, and people.
# Run: blender -b --factory-startup -P nice.py -- nice-1024.png 1024 nice.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1913)
M['ngPave'] = masonry('ngPave', '#d7d0c4', '#b8b0a3', scale=200.0, vary='#cec7ba')
bpy.data.objects['turf'].data.materials[0] = M['ngPave']
M['ngWhite'] = cavity(ashlar('ngWhite', '#f5f1e8', '#e2dccf', '#ece6da', 1.6, 0.6, 0.025), 0.02, 0.25)
M['ngTrim'] = material('ngTrim', '#ddd3c2', 0.6, vary='#d2c7b4', vary_scale=14)
M['ngSlate'] = banded(material('ngSlate', '#6d747c', 0.5, vary='#636a72', vary_scale=14), 'Z', 120.0, strength=0.25)
M['ngPink'] = banded(material('ngPink', '#ea9f97', 0.45, vary='#df928a', vary_scale=12), 'Z', 140.0, strength=0.2)
M['ngVerdigris'] = material('ngVerdigris', '#4f9a7e', 0.45, metallic=0.2)
M['ngIron'] = material('ngIron', '#26282b', 0.5, metallic=0.4)
M['ngYellow'] = material('ngYellow', '#ead9a6', 0.7, vary='#e0cf98', vary_scale=14)
M['ngRose'] = material('ngRose', '#e8c4b4', 0.7, vary='#dfb8a8', vary_scale=14)
M['ngRoad'] = material('ngRoad', '#5d5f63', 0.85, vary='#55575b', vary_scale=40)
M['ngWalk'] = masonry('ngWalk', '#e6ddcd', '#cfc5b3', scale=180.0, vary='#ded5c4')
M['ngPebbles'] = material('ngPebbles', '#b9b0a3', 0.95, vary='#a79e91', vary_scale=180, bump=0.45, bump_scale=600)
M['ngChair'] = material('ngChair', '#2f6fb7', 0.45)
M['ngAwning'] = material('ngAwning', '#2f7a57', 0.6)
M['palm'] = material('ngPalm', '#3f7d3a', 0.7, vary='#4f8f45', vary_scale=10)

PL = Plan(0.025, origin=(0.0, -6.0))
BEFORE = set(bpy.data.objects)
K = Kit(PL)
WHITE, TRIM, SLATE, IRON, YELLOW, ROSE, CHAIRS = (bmesh.new() for _ in range(7))
WIN, DOORS, DORMERS = [], [], []


def palm(name, x, y, h):
    bx, by = PL.xy(x, y)
    tube(name + 'Trunk', M['trunk'], [(bx, by, G), (bx + 0.25 * PL.S, by, G + h * 0.5 * PL.S), (bx + 0.5 * PL.S, by, G + h * PL.S)], 0.35 * PL.S)
    bm = bmesh.new()
    for j in range(12):
        a = 2 * math.pi * j / 12
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation((bx + 0.5 * PL.S + 1.6 * PL.S * math.cos(a), by + 1.6 * PL.S * math.sin(a), G + (h - 0.4) * PL.S))
                                   @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((2.2 * PL.S, 0.55 * PL.S, 0.4 * PL.S, 1)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0 * PL.S, matrix=Matrix.Translation((bx + 0.5 * PL.S, by, G + h * PL.S)))
    finish(name, bm, M['palm'], smooth_all=True)


def front(x0, x1, y, floors, z0, h, n):
    """Each floor of a front: a string course, then its windows in their frames with hoods, and iron
    balconies on brackets."""
    for f in range(floors):
        z = z0 + h * f
        K.relief('trim', (x0 + x1) / 2, y, 0.0, -1.0, -0.2, 0.3, [(-(x1 - x0) / 2, z - 0.85), ((x1 - x0) / 2, z - 0.85), ((x1 - x0) / 2, z - 0.55), (-(x1 - x0) / 2, z - 0.55)])
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.5) / n
            K.window(x, y, z, 1.4, 2.4, 0.0, -1.0, frame='trim', glass='glass', hood='pediment' if f == 0 else 'cornice', depth=0.3)
            K.balcony(x, y, z - 0.05, 2.2, 0.0, -1.0, depth=0.9, slab='trim', rail='iron')


# ------------------------------------------------------------------ the hotel
HX0, HX1, HY1, HZ = -30.0, 24.0, 24.0, 24.0
PL.box(WHITE, HX0, 0.0, HX1, HY1, -0.2, HZ)
PL.box(TRIM, HX0 - 0.3, -0.3, HX1 + 0.3, HY1 + 0.3, -0.2, 1.0)
PL.box(TRIM, HX0 - 0.4, -0.5, HX1 + 0.4, HY1 + 0.4, 5.6, 6.1)
PL.box(TRIM, HX0 - 0.6, -0.8, HX1 + 0.6, HY1 + 0.6, HZ - 0.7, HZ + 0.2)
for x in (HX0, -12.0, 6.0):
    PL.box(TRIM, x - 0.5, -0.4, x + 0.5, 0.2, 1.0, HZ - 0.7)
PL.row(WIN, HX0, 0.0, HX1, 0.0, 13, 1.2, 2.2, 4.0, 0.0, -1.0, 'round')
front(HX0, HX1 - 6.0, 0.0, 5, 7.0, 3.4, 12)
PL.row(WIN, HX0, 0.0, HX0, HY1, 5, 1.2, 2.2, 4.0, -1.0, 0.0, 'round')
for f in range(5):
    PL.row(WIN, HX0, 0.0, HX0, HY1, 5, 7.0 + 3.4 * f, 1.5, 2.5, -1.0, 0.0)
# the mansard and its dormers
add_prism(SLATE, [SLATE.verts.new(PL.p(x, y, HZ + 0.2)) for x, y in ((HX0 - 0.2, -0.2), (HX1 - 6.0, -0.2), (HX1 - 6.0, HY1 + 0.2), (HX0 - 0.2, HY1 + 0.2))],
          [SLATE.verts.new(PL.p(x, y, HZ + 5.0)) for x, y in ((HX0 + 2.0, 2.0), (HX1 - 7.0, 2.0), (HX1 - 7.0, HY1 - 2.0), (HX0 + 2.0, HY1 - 2.0))])
for k in range(10):
    x = HX0 + 2.5 + (HX1 - 9.0 - HX0 - 2.5) * (k + 0.5) / 10
    PL.box(WHITE, x - 0.9, 0.6, x + 0.9, 1.6, HZ + 0.2, HZ + 3.4)
    PL.prism_y(SLATE, 0.4, 1.8, [(x - 1.1, HZ + 3.3), (x + 1.1, HZ + 3.3), (x, HZ + 4.4)])
    PL.opening(DORMERS, x, 0.6, HZ + 0.7, 1.1, 2.0, 0.0, -1.0, 'round')
# the flags over the door, each in three stripes, and the canopy
for k, colours in enumerate((('blue', 'white', 'red'), ('white', 'red', 'white'), ('blue', 'yellow', 'blue'))):
    fx = -6.5 + 3.5 * k
    bar(f'flagPole{k}', M['ngIron'], PL.p(fx, -0.3, 6.0), PL.p(fx, -3.2, 8.2), 0.08 * PL.S)
    for j, colour in enumerate(colours):
        K.box(colour, fx - 0.04, -3.1 + 0.55 * j, fx + 0.04, -2.55 + 0.55 * j, 6.6, 7.9)
PL.opening(DOORS, -3.0, 0.0, 0.0, 3.0, 4.2, 0.0, -1.0, 'round')
bm = bmesh.new()
PL.box(bm, -5.5, -4.5, -0.5, 0.0, 4.4, 4.8)
finish('canopy', bm, M['ngAwning'], smooth_sides=False)
for x in (-5.3, -0.7):
    cylinder(f'canopyPost{x:.0f}', M['ngIron'], 0.08 * PL.S, 4.4 * PL.S, PL.p(x, -4.3, 0.0), segs=6)

# the rotunda on the corner, its pink dome and green lantern
RX, RY, RR = HX1 - 1.0, 3.0, 8.0
lathe('rotunda', M['ngWhite'], [(RR * PL.S, 0.0), (RR * PL.S, (HZ + 4.2) * PL.S)], PL.p(RX, RY, -0.2), segs=32)
lathe('rotundaCornice', M['ngTrim'], [((RR + 0.5) * PL.S, 0.0), ((RR + 0.5) * PL.S, 0.9 * PL.S), (0.0, 0.9 * PL.S)], PL.p(RX, RY, HZ - 0.7), segs=32)
lathe('rotundaBand', M['ngTrim'], [((RR + 0.4) * PL.S, 0.0), ((RR + 0.4) * PL.S, 0.5 * PL.S), (0.0, 0.5 * PL.S)], PL.p(RX, RY, 5.6), segs=32)
lathe('drumCornice', M['ngTrim'], [((RR + 0.3) * PL.S, 0.0), ((RR + 0.3) * PL.S, 0.6 * PL.S), (0.0, 0.6 * PL.S)], PL.p(RX, RY, HZ + 3.8), segs=32)
for k in range(12):
    a = -math.pi * 0.95 + 2 * math.pi * k / 12
    c, s_ = math.cos(a), math.sin(a)
    if RY + RR * s_ > 0.3 and RX + RR * c < HX1 - 0.3:                                    # inside the hotel's own walls
        continue
    PL.opening(WIN, RX + RR * c, RY + RR * s_, 1.2, 2.0, 4.0, c, s_, 'round')
    for f in range(5):
        PL.opening(WIN, RX + RR * c, RY + RR * s_, 7.0 + 3.4 * f, 1.4, 2.5, c, s_)
    PL.opening(DORMERS, RX + RR * c, RY + RR * s_, HZ + 0.6, 1.2, 2.2, c, s_, 'round')
DOME = ((8.4, 0.0), (8.2, 1.6), (7.4, 4.0), (5.6, 6.8), (3.2, 8.8), (1.4, 9.8), (0.9, 10.0))
DZ = HZ + 4.4
lathe('dome', M['ngPink'], [(r * PL.S, z * PL.S) for r, z in DOME], PL.p(RX, RY, DZ), segs=48, smooth=True)
for k in range(12):
    a = 2 * math.pi * k / 12
    pts = [PL.p(RX + (r + 0.08) * math.cos(a), RY + (r + 0.08) * math.sin(a), DZ + z) for r, z in DOME[:-1]]
    tube(f'rib{k}', M['ngWhite'], pts, 0.18 * PL.S)
lathe('lantern', M['ngVerdigris'], [(r * PL.S, z * PL.S) for r, z in ((1.0, 0.0), (1.0, 1.8), (1.3, 1.8), (1.3, 2.2), (0.5, 3.6), (0.15, 6.0), (0.0, 6.2))],
      PL.p(RX, RY, DZ + 9.9), segs=12)

# ------------------------------------------------------------------ the neighbouring hotels
for x0, x1, h, bm in ((33.0, 50.0, 22.0, YELLOW), (-48.0, -34.0, 20.0, ROSE)):
    PL.box(bm, x0, 0.0, x1, HY1, -0.2, h)
    PL.box(TRIM, x0 - 0.4, -0.5, x1 + 0.4, HY1, h - 0.6, h + 0.2)
    hip_roof(f'roof{x0:.0f}', M['terracotta'], *PL.xy((x0 + x1) / 2, HY1 / 2), PL.p(0, 0, h + 0.2).z, (x1 - x0 + 0.8) * PL.S, (HY1 + 1.0) * PL.S, 3.5 * PL.S, over=0.0)
    PL.row(WIN, x0, 0.0, x1, 0.0, 5, 1.2, 2.0, 3.4, 0.0, -1.0, 'round')
    front(x0, x1, 0.0, int((h - 7.0) / 3.4), 6.0, 3.4, 5)

# ------------------------------------------------------------------ the Promenade des Anglais, the beach and the sea
slab('road', M['ngRoad'], [PL.xy(x, y) for x, y in ((-90.0, -23.0), (90.0, -23.0), (90.0, -6.0), (-90.0, -6.0))], G - 0.003, G, margin=0.005)
slab('median', M['ngWalk'], [PL.xy(x, y) for x, y in ((-90.0, -15.2), (90.0, -15.2), (90.0, -13.8), (-90.0, -13.8))], G - 0.002, G + 0.0006, margin=0.005)
for k in range(13):
    x = -60.0 + 10.0 * k
    for y in (-18.8, -10.2):
        slab(f'lane{k}{y:.0f}', M['white'], [PL.xy(x + dx, y + dy) for dx, dy in ((-2.0, -0.12), (2.0, -0.12), (2.0, 0.12), (-2.0, 0.12))], G - 0.002, G + 0.0004)
slab('walk', M['ngWalk'], [PL.xy(x, y) for x, y in ((-90.0, -36.0), (90.0, -36.0), (90.0, -23.0), (-90.0, -23.0))], G - 0.003, G, margin=0.005)
slab('beach', M['ngPebbles'], [PL.xy(x, y) for x, y in ((-90.0, -45.0), (90.0, -45.0), (90.0, -36.0), (-90.0, -36.0))], G - 0.003, G, margin=0.005)
slab('sea', M['water'], [PL.xy(x, y) for x, y in ((-90.0, -90.0), (90.0, -90.0), (90.0, -45.0), (-90.0, -45.0))], G - 0.003, G, margin=0.005)
slab('wall', M['ngTrim'], [PL.xy(x, y) for x, y in ((-90.0, -36.4), (90.0, -36.4), (90.0, -35.8), (-90.0, -35.8))], G - 0.003, G + 0.7 * PL.S, margin=0.005)
for k in range(12):
    x = -55.0 + 10.0 * k
    for y, h in ((-14.5, 9.0), (-26.0, 10.0)):
        if PL.r(x, y) < PL.reach - 3.0:
            palm(f'palm{k}{y:.0f}', x, y, h)
for k in range(30):                                                                       # the blue chairs along the walk
    x, y = -50.0 + 3.4 * k + rng.uniform(-0.4, 0.4), -33.0 + rng.uniform(-0.5, 0.5)
    if PL.r(x, y) > PL.reach - 2.0:
        continue
    a = math.pi + rng.uniform(-0.3, 0.3)
    PL.turned_box(CHAIRS, x, y, 0.5, 0.5, 0.4, 0.5, a)
    PL.turned_box(CHAIRS, x - 0.25 * math.cos(a + math.pi / 2), y - 0.25 * math.sin(a + math.pi / 2), 0.5, 0.08, 0.5, 1.1, a)
for k in range(6):                                                                        # the chimneys on the mansard
    K.chimney(HX0 + 4.0 + 7.0 * k, HY1 - 5.0, HZ + 3.5, 3.0, w=1.0, role='trim', cap='trim')
for k in range(9):                                                                        # parasols and loungers on the beach
    x = -40.0 + 10.0 * k
    if PL.r(x, -40.5) < PL.reach - 3.0:
        K.box('iron', x - 0.05, -40.55, x + 0.05, -40.45, 0.0, 2.3)
        lathe(f'parasol{k}', M['red'] if k % 2 else M['ngChair'], [(1.6 * PL.S, 0.0), (0.0, 0.7 * PL.S)], PL.p(x, -40.5, 2.0), segs=12)
        for dx in (-1.1, 1.1):
            K.box('lounger', x + dx - 0.35, -41.6, x + dx + 0.35, -39.6, 0.25, 0.4)
            K.side_prism('lounger', x + dx, -39.6, 0.0, 1.0, 0.7, [(-0.05, 0.4), (0.1, 0.4), (-0.4, 1.0), (-0.55, 1.0)])
for k in range(9):                                                                        # the Promenade's lamps
    x = -48.0 + 12.0 * k
    if PL.r(x, -24.4) < PL.reach - 2.0:
        K.lamp(x, -24.4, 4.6)
SC = PL.people_scale(1.8)
SPOTS = [(rng.uniform(-50.0, 50.0), rng.uniform(-35.0, -27.0)) for _ in range(14)] + [(rng.uniform(-40.0, 40.0), rng.uniform(-44.0, -38.0)) for _ in range(8)] + \
        [(rng.uniform(-28.0, 20.0), rng.uniform(-5.5, -1.5)) for _ in range(6)]
for k, (x, y) in enumerate(SPOTS):
    if PL.r(x, y) < PL.reach - 2.0:
        person(f'visitor{k}', *PL.xy(x, y), rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC)

for bm, name, mat in ((WHITE, 'white', 'ngWhite'), (TRIM, 'trim', 'ngTrim'), (SLATE, 'mansard', 'ngSlate'), (IRON, 'balconies', 'ngIron'),
                      (YELLOW, 'yellowHotel', 'ngYellow'), (ROSE, 'roseHotel', 'ngRose'), (CHAIRS, 'chairs', 'ngChair')):
    finish(name, bm, M[mat], smooth_sides=False)
glazed('windows', WIN, M['ngTrim'], depth=0.35 * PL.S)
glazed('dormers', DORMERS, M['ngWhite'], depth=0.3 * PL.S)
glazed('doors', DOORS, M['ngTrim'], glass=M['door'], depth=0.5 * PL.S)

K.build({'trim': M['ngTrim'], 'glass': M['window'], 'iron': M['ngIron'], 'blue': M['blue'], 'white': M['white'], 'red': M['red'], 'yellow': M['yellow'],
         'lounger': M['white'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-4.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('nice')

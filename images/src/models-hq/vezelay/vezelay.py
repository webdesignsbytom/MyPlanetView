# Vézelay Abbey in the high-quality look (hq.py, parts.py), laid out in metres (the nave two bays
# shorter): the Basilica of Sainte-Marie-Madeleine on its hill in golden Burgundy limestone; the west
# front as Viollet-le-Duc restored it, the great round-arched portal in its orders with its tympanum
# and a portal either side, the five graded lancets over them under the gable with its statue niche,
# the Saint-Michel tower on the south with its tiers of paired arches, string courses and low tiled
# roof, the stump of the north tower; the narthex; the Romanesque nave with its round-arched aisle and
# clerestory windows, buttresses and flying buttresses, the arched frieze under its eaves; the
# transept; the Gothic choir with its tall lancets, buttresses and flyers, the ambulatory and its
# radiating chapels round the apse, and the Saint-Antoine tower by the south transept; the tiled
# roofs; the paved parvis, the lawns with lime trees, lamps and people.
# Run: blender -b --factory-startup -P vezelay.py -- vezelay-1024.png 1024 vezelay.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1120)
PL = Plan(0.0245, origin=(54.0, -2.0))
S = PL.S
M['vzStone'] = cavity(ashlar('vzStone', '#dccbaa', '#b9a786', '#d1bf9c', 1.3, 0.5, S), 0.02, 0.42)
M['vzTrim'] = material('vzTrim', '#e6d8bb', 0.62, vary='#dccdaf', vary_scale=14, bump=0.06, bump_scale=200)
M['vzShade'] = material('vzShade', '#a99877', 0.8, vary='#9c8b6b', vary_scale=14)
M['vzTileX'] = banded(material('vzTileX', '#9c6650', 0.72, vary='#8d5a46', vary_scale=12), 'X', 140.0, strength=0.25)
M['vzTileY'] = banded(material('vzTileY', '#9c6650', 0.72, vary='#8d5a46', vary_scale=12), 'Y', 140.0, strength=0.25)
M['vzTile'] = banded(material('vzTile', '#9c6650', 0.72, vary='#8d5a46', vary_scale=12), 'Z', 140.0, strength=0.25)
M['vzPaving'] = masonry('vzPaving', '#cfc2a8', '#ac9f86', scale=170.0, vary='#c3b69c')
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def square_tower(x0, y0, x1, y1, z0, top, tiers, rise, name):
    """A Romanesque tower: string courses, a pair of tall round arches on every face in each of its
    upper tiers (blind below, open above), a cornice and a low tiled pyramid."""
    sq = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('stone', x0, y0, x1, y1, z0, top)
    for z in tiers:
        K.string_course('trim', sq, z, out=0.3, h=0.4)
    for (ax, ay), (bx, by) in zip(sq, sq[1:] + sq[:1]):
        length = math.hypot(bx - ax, by - ay)
        for k, (za, zb) in enumerate(zip(tiers, tiers[1:] + [top - 0.4])):
            h = zb - za - 1.6
            K.row('trim', ax, ay, bx, by, 2, za + 0.6, length / 2 - 0.8, h + 0.3, 'round', 0.3)
            K.row('dark' if k else 'shade', ax, ay, bx, by, 2, za + 0.8, length / 2 - 1.5, h - 0.1, 'round', 0.38)
    K.cornice('trim', sq, top + 0.5, out=0.6, h=0.8)
    K.hip('tile', x0, y0, x1, y1, top + 0.4, rise, over=0.5)


# ------------------------------------------------------------------ the narthex and the west front
NY = 13.0
K.box('stone', 0.0, -NY, 20.0, NY, -0.2, 21.0)
K.plinth('trim', [(0.0, -NY), (20.0, -NY), (20.0, NY), (0.0, NY)], h=1.0, out=0.3)
K.prism_x('tileX', 0.4, 20.0, [(-NY - 0.5, 20.8), (NY + 0.5, 20.8), (0.0, 28.5)])
K.relief('stone', 0.0, 0.0, -1.0, 0.0, -0.6, 0.3, [(-8.0, 20.8), (8.0, 20.8), (0.0, 32.0)])
K.relief('trim', 0.0, 0.0, -1.0, 0.0, -0.7, 0.45, [(-8.6, 20.5), (-8.0, 20.5), (0.0, 32.0), (0.0, 32.7), (-8.6, 21.2)])
K.relief('trim', 0.0, 0.0, -1.0, 0.0, -0.7, 0.45, [(8.0, 20.5), (8.6, 20.5), (8.6, 21.2), (0.0, 32.7), (0.0, 32.0)])
K.opening('shade', 0.0, 0.0, 25.6, 1.4, 3.0, -1.0, 0.0, 'pointed', 0.4)                         # the statue niche in the gable
K.blob('trim', -0.3, 0.0, 26.8, 0.5, 2.2)
for s in (-1, 1):                                                                                # the buttresses dividing the front
    for y in (s * 7.6, s * 12.6):
        K.buttress(0.0, y, -1.0, 0.0, 1.4, 1.6, 19.0, steps=3, role='stone')
K.string_course('trim', [(0.0, -NY), (20.0, -NY), (20.0, NY), (0.0, NY)], 10.8, out=0.35, h=0.45)
K.portal(0.0, 0.0, 0.0, 4.2, 6.0, -1.0, 0.0, orders=4, shape='round', frame='trim', inner='stone', step=0.5)
K.opening('shade', 0.0, 0.0, 6.0, 4.2, 2.1, -1.0, 0.0, 'round', 0.5)                           # its tympanum
K.relief('trim', 0.0, 0.0, -1.0, 0.0, -0.1, 0.62, [(-2.4, 5.8), (2.4, 5.8), (2.4, 6.2), (-2.4, 6.2)])
for s in (-1, 1):
    K.portal(0.0, s * 10.1, 0.0, 2.2, 4.4, -1.0, 0.0, orders=3, shape='round', frame='trim', inner='stone', step=0.4)
for u in (-4.6, -2.3, 0.0, 2.3, 4.6):                                                           # the five graded lancets
    K.window(0.0, u, 12.0, 1.3, 7.6 - abs(u) * 0.55, -1.0, 0.0, shape='pointed', frame='trim', glass='glass', bars=False, sill=False)
for u in (-3.45, -1.15, 1.15, 3.45):                                                            # the colonnettes between them
    K.opening('trim', 0.0, u, 11.6, 0.4, 6.0, -1.0, 0.0, 'rect', 0.45)
square_tower(-0.4, -NY - 0.4, 7.0, -6.0, -0.2, 40.0, [21.0, 30.5], 4.0, 'saintMichel')
K.box('stone', -0.4, 6.0, 7.0, NY + 0.4, -0.2, 25.0)
K.cornice('trim', [(-0.4, 6.0), (7.0, 6.0), (7.0, NY + 0.4), (-0.4, NY + 0.4)], 25.5, out=0.5, h=0.7)
K.hip('tile', -0.4, 6.0, 7.0, NY + 0.4, 25.4, 2.0, over=0.4)

# ------------------------------------------------------------------ the Romanesque nave
NX0, NX1 = 20.0, 70.0
NAVE = [(NX0, -6.5), (NX1, -6.5), (NX1, 6.5), (NX0, 6.5)]
AISLES = [(NX0, -12.0), (NX1, -12.0), (NX1, 12.0), (NX0, 12.0)]
K.solid('stone', NAVE, -0.2, 21.5)
K.solid('stone', AISLES, -0.2, 11.0)
K.plinth('trim', AISLES, h=1.0, out=0.3)
K.band('trim', AISLES, 10.5, 11.0, 0.35)
K.band('trim', NAVE, 21.0, 21.5, 0.35)
K.prism_x('tileX', NX0, NX1, [(-7.3, 21.3), (7.3, 21.3), (0.0, 29.5)])
BAYS = [NX0 + 6.25 * k for k in range(9)]
for s in (-1, 1):
    K.prism_x('tileX', NX0, NX1, [(s * 12.7, 10.8), (s * 6.4, 10.8), (s * 6.4, 14.6)])
    a, b = ((NX0, s * 12.0), (NX1, s * 12.0)) if s < 0 else ((NX1, s * 12.0), (NX0, s * 12.0))
    K.row('shade', *a, *b, 34, 9.6, 0.9, 0.7, 'round', 0.22)
    a, b = ((NX0, s * 6.5), (NX1, s * 6.5)) if s < 0 else ((NX1, s * 6.5), (NX0, s * 6.5))
    K.row('shade', *a, *b, 34, 20.1, 0.9, 0.7, 'round', 0.22)
    for k, x in enumerate(BAYS):
        K.buttress(x, s * 12.0, 0.0, float(s), 1.2, 1.7, 10.4, steps=2, role='stone')
        if 0 < k < 8:
            K.flying_buttress(x, s * 12.6, 10.2, x, s * 6.7, 17.8, w=0.7, thick=0.8, drop=2.0, role='stone')
            K.buttress(x, s * 6.5, 0.0, float(s), 1.0, 0.6, 21.0, steps=1, role='stone', z0=14.0)
        if k < 8:
            xm = x + 3.125
            K.window(xm, s * 12.0, 3.4, 1.6, 4.0, 0.0, float(s), shape='round', frame='trim', glass='glass', bars=False)
            K.window(xm, s * 6.5, 15.6, 1.5, 3.4, 0.0, float(s), shape='round', frame='trim', glass='glass', bars=False)
K.portal(NX0 + 9.4, -12.0, 0.0, 2.0, 3.8, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='stone', step=0.4)

# ------------------------------------------------------------------ the transept and the Saint-Antoine tower
TX0, TX1, TY = 70.0, 80.0, 18.0
K.solid('stone', [(TX0, -TY), (TX1, -TY), (TX1, TY), (TX0, TY)], -0.2, 23.0)
K.plinth('trim', [(TX0, -TY), (TX1, -TY), (TX1, TY), (TX0, TY)], h=1.0, out=0.3)
K.prism_y('tileY', -TY - 0.4, TY + 0.4, [(TX0 - 0.5, 22.8), (TX1 + 0.5, 22.8), ((TX0 + TX1) / 2, 30.5)])
for s in (-1, 1):
    yf = s * TY
    K.relief('stone', (TX0 + TX1) / 2, yf, 0.0, float(s), -0.5, 0.25, [(-5.4, 22.8), (5.4, 22.8), (0.0, 30.8)])
    K.gothic_window((TX0 + TX1) / 2, yf, 9.0, 3.2, 9.0, 0.0, float(s), lights=2, frame='trim')
    K.window((TX0 + TX1) / 2, yf, 24.6, 1.2, 2.4, 0.0, float(s), shape='round', frame='trim', glass='glass', bars=False)
    K.portal((TX0 + TX1) / 2, yf, 0.0, 2.2, 4.0, 0.0, float(s), orders=2, shape='round', frame='trim', inner='stone', step=0.4)
    for x in (TX0, TX1):
        K.buttress(x, yf, 0.0, float(s), 1.3, 1.6, 21.0, steps=3, role='stone')
square_tower(TX1, -TY, TX1 + 6.0, -TY + 6.0, -0.2, 34.0, [12.0, 23.0], 9.0, 'saintAntoine')

# ------------------------------------------------------------------ the Gothic choir, its ambulatory and chapels
CX0, CX1 = 80.0, 98.0
K.solid('stone', [(CX0, -6.5), (CX1, -6.5), (CX1, 6.5), (CX0, 6.5)], -0.2, 26.0)
K.solid('stone', [(CX0, -12.0), (CX1, -12.0), (CX1, 12.0), (CX0, 12.0)], -0.2, 12.0)
K.prism_x('tileX', CX0 - 0.4, CX1, [(-7.2, 25.8), (7.2, 25.8), (0.0, 35.0)])
for s in (-1, 1):
    K.prism_x('tileX', CX0, CX1, [(s * 12.7, 11.8), (s * 6.4, 11.8), (s * 6.4, 16.0)])
    for k in range(3):
        x = CX0 + 2.0 + 6.0 * k
        if s > 0 or k > 0:
            K.buttress(x, s * 12.0, 0.0, float(s), 1.2, 1.9, 11.6, steps=2, role='stone')
            K.pinnacle(x, s * 12.9, 11.6, 4.6, 1.1, shaft='stone', top='trim', crockets='trim')
            K.flying_buttress(x, s * 13.0, 14.8, x, s * 6.7, 22.6, w=0.7, thick=0.9, drop=2.4, role='stone')
        K.gothic_window(x + 3.0, s * 12.0, 2.8, 2.0, 7.0, 0.0, float(s), lights=2, frame='trim')
        K.gothic_window(x + 3.0, s * 6.5, 17.2, 2.4, 7.0, 0.0, float(s), lights=2, frame='trim')
lathe('ambulatory', M['vzStone'], [(12.0 * S, 0.0), (12.0 * S, 12.2 * S)], PL.p(CX1, 0.0, -0.2), segs=24)
lathe('ambulatoryRoof', M['vzTile'], [(12.7 * S, 0.0), (12.7 * S, 0.3 * S), (6.4 * S, 4.4 * S)], PL.p(CX1, 0.0, 11.8), segs=24)
lathe('apse', M['vzStone'], [(6.5 * S, 0.0), (6.5 * S, 14.4 * S)], PL.p(CX1, 0.0, 11.8), segs=10)
lathe('apseBand', M['vzTrim'], [(6.9 * S, 0.0), (6.9 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(CX1, 0.0, 25.6), segs=10)
lathe('apseRoof', M['vzTile'], [(7.2 * S, 0.0), (7.2 * S, 0.3 * S), (0.0, 9.2 * S)], PL.p(CX1, 0.0, 25.8), segs=10)
for k in range(5):
    a = -math.radians(72.0) + math.radians(36.0) * k
    c, s_ = math.cos(a), math.sin(a)
    K.gothic_window(CX1 + 6.3 * c, 6.3 * s_, 15.6, 1.6, 8.0, c, s_, lights=1, frame='trim')
    cx, cy = CX1 + 12.4 * c, 12.4 * s_
    lathe(f'chapel{k}', M['vzStone'], [(3.4 * S, 0.0), (3.4 * S, 9.4 * S)], PL.p(cx, cy, -0.2), segs=16)
    lathe(f'chapelRoof{k}', M['vzTile'], [(3.8 * S, 0.0), (3.8 * S, 0.3 * S), (0.0, 3.4 * S)], PL.p(cx, cy, 9.0), segs=16)
    for j in (-1, 0, 1):
        b = a + j * 0.75
        K.window(cx + 3.35 * math.cos(b), cy + 3.35 * math.sin(b), 3.2, 0.9, 3.4, math.cos(b), math.sin(b), shape='pointed', frame='trim', glass='glass', bars=False)
    b = a + math.radians(18.0)
    K.buttress(CX1 + 12.0 * math.cos(b), 12.0 * math.sin(b), math.cos(b), math.sin(b), 1.1, 1.7, 11.2, steps=2, role='stone')

# ------------------------------------------------------------------ the parvis, the lawns and the row of lime trees along the hill's edge, lamps and people
slab('parvis', M['vzPaving'], [PL.xy(x, y) for x, y in ((-60.0, -30.0), (2.0, -30.0), (2.0, 30.0), (-60.0, 30.0))], G - 0.003, G, margin=0.005)
slab('path', M['vzPaving'], [PL.xy(x, y) for x, y in ((2.0, -26.0), (120.0, -26.0), (120.0, -20.5), (2.0, -20.5))], G - 0.003, G, margin=0.005)
for x, y in ((-4.0, -16.0), (-4.0, 16.0), (30.0, -24.5), (60.0, -24.5)):
    if PL.r(x, y) < PL.reach - 3.0:
        K.lamp(x, y, 4.2)
for x, y in ((40.0, 22.0), (64.0, 25.0), (100.0, 22.0)) + tuple((x, -44.0 - 2.0 * (k % 2)) for k, x in enumerate(range(20, 96, 12))):
    if PL.r(x, y) < PL.reach - 5.0:
        tree(f'lime{x:.0f}{y:.0f}', *PL.xy(x, y), h=11.0 * S, r=4.2 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-6.0, -1.5), rng.uniform(-12.0, 12.0)) for _ in range(9)] + [(rng.uniform(8.0, 92.0), rng.uniform(-25.0, -21.5)) for _ in range(9)],
         PL.people_scale(), seed=1120)

K.build({'stone': M['vzStone'], 'trim': M['vzTrim'], 'shade': M['vzShade'], 'tile': M['vzTile'], 'tileX': M['vzTileX'], 'tileY': M['vzTileY'],
         'glass': M['window'], 'dark': M['shadow'], 'door': M['door'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('vezelay')

# Sarnath in the high-quality look (hq.py, parts.py), laid out in metres: the deer park near Varanasi where
# the Buddha first taught. The Dhamek Stupa, 43.6 metres high and 28 across: its drum of stone with eight
# faces standing out round it, each with its empty niche, the band of carved flowers and patterns running
# round it, the cornice, and the brick tower above, worn round at the top; round it on the lawns the low brick
# ruins of a monastery's cells round their court, the ring of the Dharmarajika Stupa's base, the walls of the
# Mulagandhakuti temple, and the stump of Ashoka's pillar in its railing; paths, trees and pilgrims.
# Run: blender -b --factory-startup -P sarnath.py -- sarnath-1024.png 1024 sarnath.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(249)
PL = Plan(0.045, origin=(0.0, 0.0))
S = PL.S
M['snStone'] = cavity(ashlar('snStone', '#c9bca4', '#a89c86', '#bcae95', 1.6, 0.6, S, rough=0.85), 0.03, 0.4)
M['snCarved'] = cavity(material('snCarved', '#c2b296', 0.85, vary='#9c8c72', vary_scale=60, bump=0.8, bump_scale=420), 0.04, 0.35)
M['snBrick'] = cavity(masonry('snBrick', '#a06d52', '#6f5d50', scale=70, rough=0.9, vary='#7a5240'), 0.04, 0.3)
M['snRuin'] = cavity(masonry('snRuin', '#a5634a', '#8a7a6b', scale=160, rough=0.9, vary='#8a4f3a'), 0.03, 0.4)
M['snPillar'] = cavity(material('snPillar', '#cdb995', 0.45, vary='#bba783', vary_scale=10, bump=0.06, bump_scale=160), 0.03, 0.5)
M['snPath'] = material('snPath', '#d8ccb3', 0.9, vary='#cabda2', vary_scale=60, bump=0.4, bump_scale=600)
M['snIron'] = material('snIron', '#2c2c2c', 0.5, metallic=0.6)
M['snLeaf'] = material('snLeaf', '#3f7d34', 0.8, vary='#356d2b', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

DX, DY = 3.0, 6.0                                                                                  # the stupa's middle
R0 = 14.0
ZD = 11.2                                                                                          # the stone drum's top

# ------------------------------------------------------------------ the paths round and to the stupa
annulus('walk', M['snPath'], (R0 + 4.5) * S, (R0 - 0.5) * S, G - 0.003, G + 0.0006, segs=96, center=PL.xy(DX, DY))
slab('path', M['snPath'], [PL.xy(x, y) for x, y in ((DX - 2.0, -30.0), (DX + 2.0, -30.0), (DX + 2.0, DY - R0 - 4.0), (DX - 2.0, DY - R0 - 4.0))],
     G - 0.003, G + 0.0006, margin=0.006, ground=False)

# ------------------------------------------------------------------ the Dhamek Stupa: the stone drum, its faces, band and niches
lathe('drum', M['snStone'], [(R0 * S, -0.2 * S), (R0 * S, ZD * S), (0.0, ZD * S)], PL.p(DX, DY, 0.0), segs=96)
lathe('drumFoot', M['snStone'], [((R0 + 0.6) * S, -0.2 * S), ((R0 + 0.6) * S, 0.5 * S), ((R0 + 0.3) * S, 0.8 * S), (R0 * 0.9 * S, 0.8 * S)], PL.p(DX, DY, 0.0), segs=96)
annulus('flowerBand', M['snCarved'], (R0 + 0.18) * S, (R0 - 0.6) * S, PL.p(0, 0, 4.9).z, PL.p(0, 0, 7.1).z, segs=96, center=PL.xy(DX, DY))
for k in range(8):
    a = k * math.pi / 4 + math.pi / 8
    nx, ny = math.cos(a), math.sin(a)
    cx, cy = DX + nx * (R0 - 0.35), DY + ny * (R0 - 0.35)
    K.turned_box('stone', cx, cy, 6.4, 2.1, 0.75, ZD + 0.02, a + math.pi / 2)                      # a face standing out
    K.turned_box('carved', DX + nx * (R0 - 0.2), DY + ny * (R0 - 0.2), 6.6, 2.1, 4.8, 7.2, a + math.pi / 2)
    fx, fy = DX + nx * (R0 + 0.7), DY + ny * (R0 + 0.7)
    K.opening('stone', fx, fy, 7.7, 2.6, 3.0, nx, ny, 'round', 0.12)                               # its niche's frame, and the niche
    K.opening('dark', fx, fy, 7.95, 1.7, 2.4, nx, ny, 'round', 0.22)
    K.opening('carved', fx, fy, 2.0, 4.4, 1.6, nx, ny, 'rect', 0.1)                                 # a carved panel low on it
lathe('cornice', M['snStone'], [((R0 + 0.2) * S, 0.0), ((R0 + 0.9) * S, 0.3 * S), ((R0 + 0.9) * S, 0.65 * S), ((R0 - 0.3) * S, 0.65 * S), ((R0 - 0.3) * S, 0.0)],
      PL.p(DX, DY, ZD - 0.05), segs=96)

# ------------------------------------------------------------------ the brick tower above, worn round at its top
TOWER = [(13.0, 0.0), (12.9, 8.0), (12.7, 16.0), (12.4, 22.0), (12.0, 26.0), (11.0, 28.8), (9.0, 30.8), (6.0, 32.0), (2.5, 32.4), (0.0, 32.4)]
lathe('tower', M['snBrick'], [(r * S, z * S) for r, z in TOWER], PL.p(DX, DY, ZD + 0.55), segs=96, smooth=True)
for k in range(24):                                                                                # the stone facing's broken remnants above the cornice
    a0 = 2 * math.pi * k / 24
    h = rng.choice((0.0, 0.0, 0.7, 1.3, 2.0, 2.8))
    if h:
        bmr = bmesh.new()
        ring = [(13.35 * math.cos(a0 + 0.26 * t), 13.35 * math.sin(a0 + 0.26 * t)) for t in (0.0, 0.5, 1.0)] + \
               [(12.6 * math.cos(a0 + 0.26 * t), 12.6 * math.sin(a0 + 0.26 * t)) for t in (1.0, 0.5, 0.0)]
        PL.solid(bmr, [(DX + x, DY + y) for x, y in ring], ZD + 0.5, ZD + 0.6 + h)
        finish(f'facing{k}', bmr, M['snStone'])
GRASS = [(PL.p(DX + rng.uniform(-3.5, 3.5), DY + rng.uniform(-3.5, 3.5), ZD + 0.55 + 32.2).to_tuple(), rng.uniform(0.25, 0.45) * S, 0.5) for _ in range(14)]
blob_cloud('topGrass', M['snLeaf'], GRASS, subdivisions=2)

# ------------------------------------------------------------------ the monastery's cells, the Dharmarajika ring, the Mulagandhakuti temple, the pillar
MX, MY, MH = -13.5, -12.5, 9.0                                                                      # the monastery's middle and half width
for (x0, y0, x1, y1) in ((MX - MH, MY - MH, MX + MH, MY - MH + 0.9), (MX - MH, MY + MH - 0.9, MX + MH, MY + MH), (MX - MH, MY - MH + 0.9, MX - MH + 0.9, MY + MH - 0.9),
                         (MX + MH - 0.9, MY - MH + 0.9, MX + MH, MY + MH - 0.9)):
    K.box('ruin', x0, y0, x1, y1, -0.2, rng.uniform(1.3, 1.8))
for (x0, y0, x1, y1) in ((MX - 5.0, MY - 5.0, MX + 5.0, MY - 4.3), (MX - 5.0, MY + 4.3, MX + 5.0, MY + 5.0), (MX - 5.0, MY - 4.3, MX - 4.3, MY + 4.3),
                         (MX + 4.3, MY - 4.3, MX + 5.0, MY + 4.3)):
    K.box('ruin', x0, y0, x1, y1, -0.2, 0.9)
for k in range(5):                                                                                 # the walls between the cells
    u = MY - MH + 0.9 + (2 * MH - 1.8) * (k + 0.5) / 5
    for (ax, bx) in ((MX - MH + 0.85, MX - 4.95), (MX + 4.95, MX + MH - 0.85)):
        K.box('ruin', ax, u - 0.3, bx, u + 0.3, -0.2, rng.uniform(0.8, 1.3))
    for (ay, by) in ((MY - MH + 0.85, MY - 4.95), (MY + 4.95, MY + MH - 0.85)):
        x = MX - MH + 0.9 + (2 * MH - 1.8) * (k + 0.5) / 5
        K.box('ruin', x - 0.3, ay, x + 0.3, by, -0.2, rng.uniform(0.8, 1.3))
K.box('ruin', MX - 1.2, MY - 1.2, MX + 1.2, MY + 1.2, -0.2, 0.7)                                     # the well in the court
cylinder('well', M['shadow'], 0.8 * S, 0.02 * S, PL.p(MX, MY, 0.7), segs=20)
annulus('dharmarajika', M['snRuin'], 6.5 * S, 4.6 * S, PL.p(0, 0, -0.2).z, PL.p(0, 0, 1.0).z, segs=64, center=PL.xy(16.5, -14.0))
annulus('dharmarajikaInner', M['snRuin'], 3.2 * S, 2.2 * S, PL.p(0, 0, -0.2).z, PL.p(0, 0, 0.6).z, segs=40, center=PL.xy(16.5, -14.0))
TX, TY, TH = -18.0, 11.0, 5.5                                                                       # the Mulagandhakuti temple's walls
for (x0, y0, x1, y1, h) in ((TX - TH, TY - TH, TX - 1.2, TY - TH + 1.4, 2.6), (TX + 1.2, TY - TH, TX + TH, TY - TH + 1.4, 2.3), (TX - TH, TY + TH - 1.4, TX + TH, TY + TH, 3.0),
                            (TX - TH, TY - TH + 1.4, TX - TH + 1.4, TY + TH - 1.4, 2.8), (TX + TH - 1.4, TY - TH + 1.4, TX + TH, TY + TH - 1.4, 2.4)):
    K.box('ruin', x0, y0, x1, y1, -0.2, h)
K.box('ruin', TX - TH - 1.0, TY - TH - 1.0, TX + TH + 1.0, TY + TH + 1.0, -0.2, 0.45)
PX, PY = -3.0, -20.0                                                                               # Ashoka's pillar, its stump in its railing
K.box('ruin', PX - 1.8, PY - 1.8, PX + 1.8, PY + 1.8, -0.2, 0.4)
lathe('pillarStump', M['snPillar'], [(0.42 * S, 0.0), (0.4 * S, 2.4 * S), (0.3 * S, 2.6 * S), (0.0, 2.55 * S)], PL.p(PX, PY, 0.35), segs=24, smooth=True)
for i in range(5):
    for j in range(5):
        if 0 < i < 4 and 0 < j < 4:
            continue
        x, y = PX - 1.5 + 0.75 * i, PY - 1.5 + 0.75 * j
        K.box('iron', x - 0.05, y - 0.05, x + 0.05, y + 0.05, 0.35, 1.5)
for z in (0.9, 1.45):
    K.band('iron', [(PX - 1.45, PY - 1.45), (PX + 1.45, PY - 1.45), (PX + 1.45, PY + 1.45), (PX - 1.45, PY + 1.45)], z, z + 0.06, 0.1)

# ------------------------------------------------------------------ trees and pilgrims
LEAVES = []
for k, (x, y) in enumerate(((-26.0, -2.0), (24.0, 4.0), (-8.0, 26.0), (26.0, -4.0), (13.0, -26.0))):
    if PL.r(x, y) + 4.8 < PL.reach - 0.6:
        tube(f'treeTrunk{k}', M['trunk'], [PL.p(x, y, 0.0), PL.p(x + 0.3, y, 3.0), PL.p(x - 0.3, y + 0.3, 5.0)], 0.35 * S)
        for j in range(18):
            a = rng.uniform(0.0, 6.283)
            d = rng.uniform(0.0, 2.8)
            LEAVES.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), 6.0 + rng.uniform(-1.0, 1.6)).to_tuple(), rng.uniform(1.2, 1.8) * S, 0.8))
blob_cloud('trees', M['snLeaf'], LEAVES, subdivisions=3)
K.people([(DX + rng.uniform(-1.6, 1.6), rng.uniform(-26.0, -12.0)) for _ in range(4)] + [(DX + 16.5 * math.cos(a), DY + 16.5 * math.sin(a)) for a in (3.6, 4.0, 4.6, 5.3)],
         PL.people_scale(), seed=249)

K.build({'stone': M['snStone'], 'carved': M['snCarved'], 'ruin': M['snRuin'], 'iron': M['snIron'], 'dark': M['shadow']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('sarnath')

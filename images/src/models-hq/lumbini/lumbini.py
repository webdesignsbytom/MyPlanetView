# Lumbini in the high-quality look (hq.py, parts.py), laid out in metres: the Buddha's birthplace in Nepal.
# The white Maya Devi Temple over the ruins, its plinth, slit windows, cornices and porch, the stage on its
# roof and the little tower with its gilded spire; the paved precinct it stands on, the sacred pool before
# it where his mother bathed, its brick steps going down on every side to the water; the Ashoka pillar of
# sandstone, broken off, in its iron railing; the Bodhi tree on its round platform with strings of prayer
# flags running out from it to their poles; the brick bases of old stupas on the lawn, and pilgrims.
# Run: blender -b --factory-startup -P lumbini.py -- lumbini-1024.png 1024 lumbini.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(249)
PL = Plan(0.058, origin=(0.0, -2.0))
S = PL.S
M['lbWhite'] = cavity(material('lbWhite', '#f3f0e8', 0.6, vary='#e8e4da', vary_scale=12, bump=0.05, bump_scale=120), 0.03, 0.55)
M['lbWhiteShade'] = cavity(material('lbWhiteShade', '#e2ddd1', 0.65, vary='#d6d1c4', vary_scale=12, bump=0.05, bump_scale=120), 0.03, 0.5)
M['lbGold'] = material('lbGold', '#e0b24a', 0.25, vary='#cf9f3a', vary_scale=20, metallic=1.0)
M['lbPaving'] = masonry('lbPaving', '#c9bfae', '#a69c8b', scale=60, rough=0.85, vary='#bdb3a2')
M['lbBrick'] = cavity(masonry('lbBrick', '#a95a40', '#8c7b6c', scale=200, rough=0.88, vary='#904a33'), 0.03, 0.4)
M['lbPillar'] = cavity(material('lbPillar', '#c8b08e', 0.55, vary='#b89f7d', vary_scale=10, bump=0.08, bump_scale=160), 0.03, 0.5)
M['lbIron'] = material('lbIron', '#2c2c2c', 0.5, metallic=0.6)
M['lbLeaf'] = material('lbLeaf', '#3f7d34', 0.8, vary='#356d2b', vary_scale=14, bump=0.4, bump_scale=90)
M['lbBark'] = material('lbBark', '#8a7d6c', 0.85, vary='#75695a', vary_scale=30, bump=0.4, bump_scale=120)
M['lbPond'] = material('lbPond', '#4f7d6a', 0.08, vary='#5d8c78', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
FLAGS = {'flagBlue': '#2f5fb8', 'flagWhite': '#f2f0ea', 'flagRed': '#c8322d', 'flagGreen': '#2f9a4f', 'flagYellow': '#e8c22c'}
for k, c in FLAGS.items():
    M[k] = material(k, c, 0.6)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

ZP = 1.0                                                                                           # the precinct's paving

# ------------------------------------------------------------------ the precinct, with the pool sunk in it
PX0, PY0, PX1, PY1 = -15.0, -19.0, 15.0, 16.0
HX0, HY0, HX1, HY1 = -8.0, -16.0, 8.0, -8.0                                                         # the pool's top edge
for (x0, y0, x1, y1) in ((PX0, PY0, HX0, PY1), (HX1, PY0, PX1, PY1), (HX0, PY0, HX1, HY0), (HX0, HY1, HX1, PY1)):
    K.box('paving', x0, y0, x1, y1, -0.2, ZP)
K.band('brick', [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)], -0.2, ZP + 0.05, 0.35)
for j in range(4):                                                                                 # the steps down to the precinct at the front
    K.box('paving', -3.0, PY0 - 0.35 - (j + 1) * 0.5, 3.0, PY0 - 0.35 - j * 0.5 + 0.02, -0.2, ZP - (j + 1) * 0.22)
for k in range(5):                                                                                 # the pool's steps, ring inside ring
    inner = [(HX0 + (k + 1) * 0.6, HY0 + (k + 1) * 0.6), (HX1 - (k + 1) * 0.6, HY0 + (k + 1) * 0.6), (HX1 - (k + 1) * 0.6, HY1 - (k + 1) * 0.6),
             (HX0 + (k + 1) * 0.6, HY1 - (k + 1) * 0.6)]
    K.band('brick', inner, -0.2, ZP - (k + 1) * 0.17, 0.6)
K.box('pond', HX0 + 3.0, HY0 + 3.0, HX1 - 3.0, HY1 - 3.0, -0.2, 0.08)

# ------------------------------------------------------------------ the Maya Devi Temple
TX0, TY0, TX1, TY1 = -10.0, -4.0, 10.0, 14.0
T = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('whiteShade', TX0 - 0.6, TY0 - 0.6, TX1 + 0.6, TY1 + 0.6, ZP - 0.05, ZP + 0.7)
K.box('white', TX0, TY0, TX1, TY1, ZP + 0.65, 8.4)
K.string_course('whiteShade', T, ZP + 2.0, out=0.15, h=0.25)
K.cornice('whiteShade', T, 8.4, out=0.6, h=0.8)
for (x, y, nx, ny, L) in ((0.0, TY0, 0.0, -1.0, TX1 - TX0), (TX0, (TY0 + TY1) / 2, -1.0, 0.0, TY1 - TY0)):
    n = int(L / 2.5)
    for i in range(n):
        u = -L / 2 + L * (i + 0.5) / n
        if abs(u) < 2.6 and ny:
            continue
        K.opening('dark', x + (u if ny else 0.0), y + (u if nx else 0.0), ZP + 3.0, 0.45, 2.8, nx, ny, 'rect', 0.15)
K.box('white', -2.6, TY0 - 2.6, 2.6, TY0 + 0.1, ZP + 0.65, 5.6)                                    # the porch
K.cornice('whiteShade', [(-2.6, TY0 - 2.6), (2.6, TY0 - 2.6), (2.6, TY0), (-2.6, TY0)], 5.6, out=0.4, h=0.5)
K.opening('dark', 0.0, TY0 - 2.6, ZP + 0.7, 1.8, 3.0, 0.0, -1.0, 'rect', 0.15)
for j in range(3):
    K.box('whiteShade', -2.0, TY0 - 2.6 - (j + 1) * 0.45, 2.0, TY0 - 2.6 - j * 0.45 + 0.02, ZP - 0.05, ZP + 0.65 - (j + 1) * 0.2)
K.band('white', offset_outline(T, -0.5), 8.35, 9.2, 0.4)                                           # the parapet round the roof
K.box('whiteShade', TX0 + 0.3, TY0 + 0.3, TX1 - 0.3, TY1 - 0.3, 8.0, 8.45)
UX, UY = 0.0, 5.0
K.box('white', UX - 5.0, UY - 4.5, UX + 5.0, UY + 4.5, 8.4, 11.0)                                  # the stage on the roof
K.cornice('whiteShade', [(UX - 5.0, UY - 4.5), (UX + 5.0, UY - 4.5), (UX + 5.0, UY + 4.5), (UX - 5.0, UY + 4.5)], 11.0, out=0.45, h=0.6)
for i in (-1, 0, 1):
    K.opening('dark', UX + i * 2.6, UY - 4.5, 9.0, 0.4, 1.5, 0.0, -1.0, 'rect', 0.12)
K.box('white', UX - 2.2, UY - 2.2, UX + 2.2, UY + 2.2, 10.95, 13.0)                                # the little tower
K.cornice('whiteShade', [(UX - 2.2, UY - 2.2), (UX + 2.2, UY - 2.2), (UX + 2.2, UY + 2.2), (UX - 2.2, UY + 2.2)], 13.0, out=0.35, h=0.45)
lathe('spire', M['lbGold'], [(1.9 * S, 0.0), (1.9 * S, 0.4 * S), (1.5 * S, 1.0 * S), (0.9 * S, 1.5 * S), (0.5 * S, 1.7 * S), (0.55 * S, 2.0 * S),
                             (0.3 * S, 2.3 * S), (0.3 * S, 3.6 * S), (0.55 * S, 3.7 * S), (0.2 * S, 4.4 * S), (0.0, 4.6 * S)], PL.p(UX, UY, 12.95), segs=24, smooth=True)

# ------------------------------------------------------------------ the Ashoka pillar in its railing
AX, AY = -12.0, 7.0
K.box('brick', AX - 1.6, AY - 1.6, AX + 1.6, AY + 1.6, ZP - 0.05, ZP + 0.4)
lathe('ashokaPillar', M['lbPillar'], [(0.5 * S, 0.0), (0.42 * S, 6.2 * S), (0.36 * S, 6.25 * S), (0.0, 6.3 * S)], PL.p(AX, AY, ZP + 0.35), segs=20, smooth=True)
for i in range(5):
    for j in range(5):
        if 0 < i < 4 and 0 < j < 4:
            continue
        x, y = AX - 1.4 + 0.7 * i, AY - 1.4 + 0.7 * j
        K.box('iron', x - 0.05, y - 0.05, x + 0.05, y + 0.05, ZP + 0.35, ZP + 1.6)
for z in (ZP + 0.9, ZP + 1.5):
    K.band('iron', [(AX - 1.35, AY - 1.35), (AX + 1.35, AY - 1.35), (AX + 1.35, AY + 1.35), (AX - 1.35, AY + 1.35)], z, z + 0.06, 0.1)

# ------------------------------------------------------------------ the Bodhi tree and its prayer flags
BX, BY = 11.5, -12.0
lathe('treeRing', M['lbBrick'], [(3.0 * S, 0.0), (3.0 * S, 0.7 * S), (2.7 * S, 0.7 * S), (2.7 * S, 0.55 * S), (0.0, 0.55 * S)], PL.p(BX, BY, ZP - 0.05), segs=40)
for b in range(5):                                                                                 # its trunk and the great limbs
    a = b * 1.26 + 0.3
    tube(f'bodhiLimb{b}', M['lbBark'], [PL.p(BX, BY, ZP + 0.5), PL.p(BX + 0.4 * math.cos(a), BY + 0.4 * math.sin(a), ZP + 3.0),
                                        PL.p(BX + 3.2 * math.cos(a), BY + 3.2 * math.sin(a), ZP + 6.0)], (0.65 if b == 0 else 0.4) * S)
LEAVES = []
for j in range(70):
    a = rng.uniform(0.0, 6.283)
    d = 6.2 * math.sqrt(rng.uniform(0.0, 1.0))
    LEAVES.append((PL.p(BX + d * math.cos(a), BY + d * math.sin(a), ZP + 7.0 + rng.uniform(-1.2, 2.2) - 0.08 * d * d / 6).to_tuple(), rng.uniform(1.1, 1.7) * S, 0.75))
blob_cloud('bodhiLeaves', M['lbLeaf'], LEAVES, subdivisions=3)
COLOURS = list(FLAGS)
ANCHORS = [(BX + 9.0 * math.cos(a), BY + 9.0 * math.sin(a)) for a in (2.2, 2.9, 3.6, 4.4, 5.3)] + [(TX1 + 0.3, TY0 - 0.3), (HX1 - 0.5, HY1 - 0.4)]
for k, (ax, ay) in enumerate(ANCHORS):
    on_temple = k == len(ANCHORS) - 2
    if not on_temple and PL.r(ax, ay) > PL.reach - 1.0:
        continue
    base = ZP if (PX0 < ax < PX1 and PY0 < ay < PY1) else 0.0
    az = 8.6 if on_temple else base + 3.2
    if not on_temple:
        cylinder(f'flagPole{k}', M['lbIron'], 0.06 * S, (az - base) * S, PL.p(ax, ay, base), segs=8)
    p0, p1 = Vector((BX, BY, ZP + 6.6)), Vector((ax, ay, az))
    pts = []
    for i in range(13):
        t = i / 12
        q = p0.lerp(p1, t)
        q.z -= 1.2 * 4 * t * (1 - t)
        pts.append(q)
    tube(f'flagString{k}', M['lbIron'], [PL.p(q.x, q.y, q.z) for q in pts], 0.025 * S)
    ang = math.atan2(p1.y - p0.y, p1.x - p0.x)
    for i in range(1, 22):
        t = i / 22
        q = p0.lerp(p1, t)
        q.z -= 1.2 * 4 * t * (1 - t)
        if PL.r(q.x, q.y) > PL.reach - 0.8:
            continue
        K.turned_box(COLOURS[i % 5], q.x, q.y, 0.5, 0.04, q.z - 0.55, q.z - 0.02, ang)

# ------------------------------------------------------------------ the old stupas' brick bases on the lawn, pilgrims
for (x, y, r) in ((-19.0, -10.0, 2.2), (-20.0, 1.0, 1.8), (-18.0, 12.0, 2.4), (-8.0, -23.0, 1.8), (18.0, 4.0, 2.0), (6.0, 20.5, 1.8)):
    if PL.r(x, y) + r + 0.5 < PL.reach - 0.6:
        K.box('brick', x - r, y - r, x + r, y + r, -0.2, 0.6)
        lathe(f'stupaBase{x}{y}', M['lbBrick'], [(r * 0.8 * S, 0.0), (r * 0.8 * S, 0.5 * S), (r * 0.5 * S, 0.9 * S), (0.0, 1.0 * S)], PL.p(x, y, 0.55), segs=20, smooth=True)
K.people([(rng.uniform(-6.0, 6.0), rng.uniform(-18.6, -16.8), ZP) for _ in range(4)] + [(rng.uniform(-13.0, -10.0), rng.uniform(-6.0, 2.0), ZP) for _ in range(2)] +
         [(rng.uniform(-2.0, 2.0), rng.uniform(-23.5, -21.5)) for _ in range(2)], PL.people_scale(), seed=249)

K.build({'paving': M['lbPaving'], 'brick': M['lbBrick'], 'white': M['lbWhite'], 'whiteShade': M['lbWhiteShade'], 'iron': M['lbIron'], 'pond': M['lbPond'],
         'dark': M['shadow'], **{k: M[k] for k in FLAGS}})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('lumbini')

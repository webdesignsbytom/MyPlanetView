# Jatiluwih's rice terraces in the high-quality look (hq.py, parts.py), laid out in metres: Bali's
# subak landscape, the paddies stepping gently up the slope in curving bands of bright green, each
# held by its grassy bund, the irrigation channels running along the foot of every bund and one main
# channel coming straight down through them, a couple of paddies newly flooded and shining. On a
# terrace at the left the small water temple in its stone-walled court: the split gate (candi
# bentar) with its stepped halves, the meru tower of seven stacked black-thatched roofs on its stone
# base and wooden shrine, an open pavilion and two little shrines. Coconut palms among the
# terraces, farmers in the paddies and visitors at the gate. No mountain: only the gentle slope.
# The ground is one piece with the base, cut straight at its edge.
# Run: blender -b --factory-startup -P bali-subak.py -- bali-subak-1024.png 1024 bali-subak.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05, origin=(-10.0, 6.0))
S = PL.S
rng = random.Random(1994)

M['bkPaddyA'] = banded(material('bkPaddyA', '#7cc242', 0.85, vary='#8bcf4c', vary_scale=14, bump=0.3, bump_scale=300), 'X', 22.0, 0.3)
M['bkPaddyB'] = banded(material('bkPaddyB', '#95d24f', 0.85, vary='#a4db5e', vary_scale=14, bump=0.3, bump_scale=300), 'X', 22.0, 0.3)
M['bkBund'] = material('bkBund', '#5c9a3a', 0.95, vary='#6a8f45', vary_scale=20, bump=0.4, bump_scale=200)
M['bkYard'] = material('bkYard', '#8f9a6a', 0.95, vary='#9aa377', vary_scale=20, bump=0.3, bump_scale=200)
M['bkFlood'] = material('bkFlood', '#7fbfb4', 0.08, vary='#93cbc0', vary_scale=6, coat=0.8)
M['bkWater'] = material('bkWater', '#6fb4c8', 0.05, vary='#86c4d2', vary_scale=6, coat=0.7)
M['bkStone'] = material('bkStone', '#77736b', 0.9, vary='#8a857b', vary_scale=40, bump=0.5, bump_scale=220)
M['bkStoneLight'] = material('bkStoneLight', '#a8a294', 0.85, vary='#b8b2a4', vary_scale=40, bump=0.4, bump_scale=220)
M['bkThatch'] = material('bkThatch', '#1f1d1b', 0.95, vary='#2b2825', vary_scale=40, bump=0.9, bump_scale=260)
M['bkWood'] = material('bkWood', '#5a4232', 0.8, vary='#4c3729', vary_scale=40)
M['bkGold'] = material('bkGold', '#c9a24a', 0.35, metallic=0.6)
M['bkBush'] = material('bkBush', '#3f7d34', 0.85, vary='#4c8c3c', vary_scale=12, bump=0.5, bump_scale=120)
M['bkPalm'] = material('bkPalm', '#5f9a3c', 0.8, vary='#6ea846', vary_scale=10, bump=0.3, bump_scale=120)

P, RISE, LOW = 4.5, 0.8, 0.2               # a terrace's depth, the height of each step, the lowest terrace
CX0, CY0, CX1, CY1 = -26.0, 4.0, -10.0, 18.0  # the temple court
GX = -18.0                                  # the gate's middle


def contour(X, Y):
    return Y + 4.0 * math.sin(X / 11.0) + 1.5 * math.sin(X / 5.0 + 1.0) - 0.008 * (X + 10.0) ** 2 + 40.0


def terrace(X, Y):
    c = contour(X, Y)
    n = math.floor(c / P)
    return RISE * (n + sst(0.8, 1.0, c / P - n)) + LOW


def court_mask(X, Y):
    dx = max(CX0 - X, X - CX1, 0.0)
    dy = max(CY0 - Y, Y - CY1, 0.0)
    return 1.0 - sst(0.0, 2.5, math.hypot(dx, dy))


TH = terrace(-18.0, 11.0)


def ground(X, Y):
    m = court_mask(X, Y)
    return terrace(X, Y) * (1.0 - m) + TH * m


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if court_mask(X, Y) > 0.5:
        return 3
    if nz < 0.93:
        return 2
    n = math.floor(contour(X, Y) / P)
    if n % 6 == 3 and X > -6.0:
        return 4
    return n % 2


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['bkPaddyA'], M['bkPaddyB'], M['bkBund'], M['bkYard'], M['bkFlood']], pick, rings=360, segs=1100)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the irrigation channels
for n in range(19):
    for k in range(14):
        xa, xb = -45.0 + 5.0 * k, -40.0 + 5.0 * k
        edge = [(x, (n + 0.74) * P - contour(x, 0.0)) for x in (xa, xa + 1.25, xa + 2.5, xa + 3.75, xb)]
        if max(court_mask(x, y) for x, y in edge) < 0.01:
            poly = edge + [(x, y + 0.45) for x, y in reversed(edge)]
            z = RISE * n + LOW
            K.clipped('water', poly, z - 0.1, z + 0.05)
for n in range(19):                                                                         # the main channel down through the terraces
    y0 = n * P - contour(2.0, 0.0)
    z = RISE * n + LOW
    K.clipped('water', [(1.55, y0 + 0.1), (2.45, y0 + 0.1), (2.45, y0 + 0.78 * P), (1.55, y0 + 0.78 * P)], z - 0.1, z + 0.06)
    K.clipped('water', [(1.75, y0 + 0.78 * P), (2.25, y0 + 0.78 * P), (2.25, y0 + P + 0.1), (1.75, y0 + P + 0.1)], z - 0.2, z + RISE + 0.05)   # its fall

# ------------------------------------------------------------------ the temple court (built low, lifted to its terrace)
UP = set(bpy.data.objects)
K2 = Kit(PL)
for (x0, y0, x1, y1) in ((CX0, CY0, GX - 3.1, CY0 + 0.6), (GX + 3.1, CY0, CX1, CY0 + 0.6), (CX0, CY1 - 0.6, CX1, CY1), (CX0, CY0, CX0 + 0.6, CY1),
                         (CX1 - 0.6, CY0, CX1, CY1)):
    K2.box('stone', x0, y0, x1, y1, -1.5, 1.6)
    K2.box('stoneLight', x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, 1.6, 1.85)
GY = CY0 + 0.3
TIERS = ((-1.5, 1.2, 2.6, 'stone'), (1.2, 2.8, 2.3, 'stone'), (2.8, 3.1, 2.5, 'stoneLight'), (3.1, 4.4, 2.0, 'stone'), (4.4, 4.7, 2.2, 'stoneLight'),
         (4.7, 5.8, 1.6, 'stone'), (5.8, 6.0, 1.75, 'stoneLight'), (6.0, 6.9, 1.1, 'stone'), (6.9, 7.7, 0.6, 'stoneLight'))
for s in (-1.0, 1.0):                                                                       # the two halves of the split gate
    for z0, z1, w, role in TIERS:
        hd = 1.1 * w / 2.6
        K2.box(role, GX + s * 0.7, GY - hd, GX + s * (0.7 + w), GY + hd, z0, z1)
for k in range(4):                                                                          # the steps up to it
    K2.box('stoneLight', GX - 1.6, GY - 1.2 - 0.6 * k, GX + 1.6, GY - 0.6 * k, -2.0, -0.35 * k)
MX, MY = -18.0, 13.2
K2.box('stone', MX - 2.6, MY - 2.6, MX + 2.6, MY + 2.6, -0.3, 0.9)
K2.box('stoneLight', MX - 1.8, MY - 1.8, MX + 1.8, MY + 1.8, 0.9, 1.6)
K2.box('wood', MX - 1.3, MY - 1.3, MX + 1.3, MY + 1.3, 1.6, 3.2)
K2.relief('gold', MX, MY - 1.3, 0.0, -1.0, -0.05, 0.08, [(-0.45, 1.75), (0.45, 1.75), (0.45, 2.9), (-0.45, 2.9)])
z = 3.2
for i in range(7):                                                                          # the meru's seven roofs
    w = 3.2 - 0.3 * i
    bm = K2.bm('thatch')
    K2.box('thatch', MX - w, MY - w, MX + w, MY + w, z, z + 0.32)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z + 0.32)) for x, y in ((MX - w, MY - w), (MX + w, MY - w), (MX + w, MY + w), (MX - w, MY + w))],
              [bm.verts.new(PL.p(x, y, z + 0.95)) for x, y in ((MX - 0.42 * w, MY - 0.42 * w), (MX + 0.42 * w, MY - 0.42 * w), (MX + 0.42 * w, MY + 0.42 * w),
                                                                (MX - 0.42 * w, MY + 0.42 * w))])
    K2.box('wood', MX - 0.45 * w, MY - 0.45 * w, MX + 0.45 * w, MY + 0.45 * w, z + 0.9, z + 1.35)
    z += 1.35
K2.blob('gold', MX, MY, z + 0.25, 0.32, 1.4)
for sx in (-1.0, 1.0):                                                                      # the open pavilion
    for sy in (-1.0, 1.0):
        K2.box('wood', -13.0 + sx * 1.6 - 0.15, 9.0 + sy * 1.2 - 0.15, -13.0 + sx * 1.6 + 0.15, 9.0 + sy * 1.2 + 0.15, 0.6, 2.6)
K2.box('stone', -15.0, 7.4, -11.0, 10.6, -0.3, 0.6)
K2.hip('thatch', -14.6, 7.8, -11.4, 10.2, 2.55, 1.7, over=0.6)
for x in (-23.5, -12.5):                                                                    # two little shrines by the back wall
    K2.box('stone', x - 0.7, 15.3, x + 0.7, 16.7, -0.3, 1.6)
    K2.box('wood', x - 0.5, 15.5, x + 0.5, 16.5, 1.6, 2.4)
    K2.hip('thatch', x - 0.6, 15.4, x + 0.6, 16.6, 2.35, 1.0, over=0.25)
K2.build({'stone': M['bkStone'], 'stoneLight': M['bkStoneLight'], 'thatch': M['bkThatch'], 'wood': M['bkWood'], 'gold': M['bkGold']}, name='court')
LIFT = Matrix.Translation((0.0, 0.0, TH * S))
for ob in set(bpy.data.objects) - UP:
    ob.matrix_world = LIFT @ ob.matrix_world

# ------------------------------------------------------------------ palms and people
for k, (x, y, h) in enumerate(((-32.0, 3.0, 10.0), (-2.0, -12.0, 11.0), (0.0, -10.0, 9.5), (8.0, 4.0, 10.5), (9.0, 8.0, 9.5), (-4.0, 22.0, 11.5),
                               (4.0, 20.0, 10.0), (-31.0, 14.0, 10.5), (-10.0, -18.0, 9.0))):
    K.palm(x, y, h, z=ground(x, y), name=f'palm{k}')
FIELD = ((-4.0, -14.0), (6.0, -2.0), (12.0, 12.0), (-20.0, -12.0))
SPOTS = [(x, y, ground(x, y)) for x, y in FIELD] + [(GX - 2.6, CY0 - 3.2, ground(GX - 2.6, CY0 - 3.2)), (GX + 2.4, CY0 - 3.6, ground(GX + 2.4, CY0 - 3.6)),
                                                     (-14.0, 12.0, TH)]
K.people(SPOTS, PL.people_scale(), seed=1994)
BUSH = []
for x, y in ((-28.0, 8.0), (-28.5, 13.0), (-27.5, 18.5), (-8.0, 16.5), (-8.5, 20.0), (-23.0, 20.0)):
    BUSH.append((PL.p(x, y, ground(x, y) + 0.8), 1.6 * S, 0.8))
    BUSH.append((PL.p(x + 0.9, y + 0.6, ground(x, y) + 1.6), 1.1 * S, 0.8))
blob_cloud('bushes', M['bkBush'], BUSH, subdivisions=3)
K.build({'water': M['bkWater'], 'palm': M['bkPalm']})

# turned a little so the terraces' bunds and the temple's gate face the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('bali-subak')

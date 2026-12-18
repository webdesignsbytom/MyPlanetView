# The California Lighthouse in the high-quality look (hq.py, parts.py), laid out in metres: the lighthouse on
# Aruba's north-western tip, finished in 1916 and named after the steamship California wrecked off the coast.
# Its tapering round tower of pale stone on its plinth, the doorway in its surround, the little windows climbing
# it, the corbelled band carrying the gallery and its railing, and the lantern with its glazing, dome, vent ball
# and rod; the stone house at its foot with its arched veranda; the paved round about the tower and the path;
# the dry hilltop of sand and rock, the columnar kadushi cacti and the divi-divi trees bent by the trade wind,
# the beach and the Caribbean below. The house and the sea stand nearer the tower than they do.
# Run: blender -b --factory-startup -P california-lighthouse.py -- california-lighthouse-1024.png 1024 california-lighthouse.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='sand')
rng = random.Random(1916)
PL = Plan(0.056, origin=(0.0, 1.0))
S = PL.S
M['clStone'] = cavity(ashlar('clStone', '#dcd6c8', '#cfc8b8', '#c9c2b2', 0.9, 0.42, S, rough=0.88), 0.03, 0.45)
M['clTrim'] = cavity(material('clTrim', '#ece8de', 0.75, vary='#ded9cc', vary_scale=10, bump=0.15, bump_scale=200), 0.02, 0.5)
M['clHouse'] = cavity(material('clHouse', '#f2efe6', 0.8, vary='#e6e1d4', vary_scale=8, bump=0.25, bump_scale=200), 0.03, 0.4)
M['clRoof'] = material('clRoof', '#b9b4aa', 0.85, vary='#a9a49a', vary_scale=20)
M['clBase'] = cavity(ashlar('clBase', '#b8a68a', '#a59479', '#a8957a', 0.8, 0.4, S, rough=0.9), 0.03, 0.4)
M['clIron'] = material('clIron', '#2f3a3c', 0.45, metallic=0.6)
M['clGlass'] = material('clGlass', '#9cc3cf', 0.08, coat=0.8)
M['clDome'] = material('clDome', '#e9ebe8', 0.35, metallic=0.3)
M['clDoor'] = material('clDoor', '#5f4630', 0.7)
M['clPave'] = masonry('clPave', '#c9bfae', '#ada290', scale=70, rough=0.85, vary='#bcb19d')
M['clSea'] = material('clSea', '#1f9bb0', 0.06, vary='#2bb3c2', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['clBeach'] = material('clBeach', '#f1e7cf', 0.95, vary='#e8dcbf', vary_scale=40, bump=0.3, bump_scale=500)
M['clRock'] = material('clRock', '#8f8676', 0.9, vary='#6f675a', vary_scale=6, bump=0.6, bump_scale=60)
M['clCactus'] = banded(material('clCactus', '#5f8a5a', 0.7, vary='#4f7a4c', vary_scale=20), 'Z', 900.0, strength=0.35)
M['clLeaf'] = material('clLeaf', '#6f8f3e', 0.85, vary='#5e7d35', vary_scale=14, bump=0.4, bump_scale=90)
M['clScrub'] = material('clScrub', '#8f9a5a', 0.9, vary='#7a8450', vary_scale=14, bump=0.4, bump_scale=90)
M['clBark'] = material('clBark', '#6e5a46', 0.85, vary='#5c4a39', vary_scale=20)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

TX, TY = 0.0, 4.0                                                                                  # the tower's foot
NX, NY = -0.53, -0.85                                                                              # its face to the camera


def radius(z):
    return 3.1 - 0.75 * z / 26.6


# ------------------------------------------------------------------ the sea, the beach, the paving
SH = [(40.0, 22.0), (22.0, 6.0), (13.0, -6.0), (8.0, -18.0), (6.0, -40.0)]
slab('sea', M['clSea'], [PL.xy(x, y) for x, y in SH + [(60.0, -60.0), (60.0, 22.0)]], G - 0.003, G + 0.0006, margin=0.006)
slab('beach', M['clBeach'], [PL.xy(x, y) for x, y in SH + [(x - 3.0, y + 1.2) for x, y in reversed(SH)]], G - 0.002, G + 0.0009, margin=0.006)
slab('round', M['clPave'], [PL.xy(TX + 6.2 * math.cos(k * math.pi / 16), TY + 6.2 * math.sin(k * math.pi / 16)) for k in range(32)], G - 0.002, G + 0.0011, margin=0.006, ground=False)
slab('path', M['clPave'], [PL.xy(x, y) for x, y in ((-4.0, -1.0), (-1.4, 0.2), (-10.0, -20.0), (-13.0, -19.0))], G - 0.002, G + 0.001, margin=0.006)

# ------------------------------------------------------------------ the tower: plinth, shaft, doorway and windows
lathe('plinth', M['clTrim'], [(r * S, z * S) for r, z in ((3.6, -0.2), (3.6, 1.0), (3.35, 1.25), (3.35, 1.5), (0.0, 1.5))], PL.p(TX, TY, 0.0), segs=48, smooth=True)
lathe('shaft', M['clStone'], [(radius(z) * S, z * S) for z in (1.4, 8.0, 16.0, 24.0, 26.6)] + [(0.0, 26.6 * S)], PL.p(TX, TY, 0.0), segs=48, smooth=True)
for z in (9.0, 18.0):
    lathe(f'band{z:.0f}', M['clTrim'], [(radius(z) * S + 0.12 * S, z * S), (radius(z + 0.5) * S + 0.12 * S, (z + 0.5) * S), (0.0, (z + 0.5) * S)], PL.p(TX, TY, 0.0),
          segs=48, smooth=True)
r0 = radius(1.5)
K.portal(TX + NX * r0, TY + NY * r0, 1.5, 1.3, 2.6, NX, NY, orders=1, shape='round', frame='trim', inner='trim', door='door', step=0.35)
for z in (5.0, 12.5, 21.0):                                                                        # the little windows up its face
    r = radius(z + 0.7)
    K.window(TX + NX * r, TY + NY * r, z, 0.8, 1.4, NX, NY, shape='round', frame='trim', glass='dark', sill=True, bars=False)
for a in (math.atan2(NY, NX) - 1.6, math.atan2(NY, NX) + 1.6):
    for z in (8.0, 16.5):
        r = radius(z + 0.7)
        K.window(TX + math.cos(a) * r, TY + math.sin(a) * r, z, 0.7, 1.2, math.cos(a), math.sin(a), shape='round', frame='trim', glass='dark', sill=True, bars=False)

# ------------------------------------------------------------------ the corbelled band, the gallery, the lantern
lathe('corbelBand', M['clTrim'], [(r * S, z * S) for r, z in ((2.4, 25.4), (2.75, 25.9), (2.95, 26.6), (2.95, 27.0), (0.0, 27.0))], PL.p(TX, TY, 0.0), segs=48, smooth=True)
for k in range(20):
    a = k * math.pi / 10
    K.turned_box('trim', TX + 2.62 * math.cos(a), TY + 2.62 * math.sin(a), 0.6, 0.3, 25.6, 27.0, a)
lathe('gallery', M['clTrim'], [(3.35 * S, 26.95 * S), (3.35 * S, 27.3 * S), (0.0, 27.3 * S)], PL.p(TX, TY, 0.0), segs=48, smooth=True)
tube('rail', M['clIron'], [PL.p(TX + 3.2 * math.cos(k * math.pi / 24), TY + 3.2 * math.sin(k * math.pi / 24), 28.3) for k in range(49)], 0.06 * S)
tube('railLow', M['clIron'], [PL.p(TX + 3.2 * math.cos(k * math.pi / 24), TY + 3.2 * math.sin(k * math.pi / 24), 27.8) for k in range(49)], 0.04 * S)
for k in range(24):
    a = k * math.pi / 12
    bar(f'baluster{k}', M['clIron'], PL.p(TX + 3.2 * math.cos(a), TY + 3.2 * math.sin(a), 27.3), PL.p(TX + 3.2 * math.cos(a), TY + 3.2 * math.sin(a), 28.35), 0.06 * S)
lathe('lanternBase', M['clTrim'], [(2.05 * S, 27.25 * S), (2.05 * S, 28.4 * S), (1.95 * S, 28.55 * S), (0.0, 28.55 * S)], PL.p(TX, TY, 0.0), segs=8, smooth=False)
lathe('lanternGlass', M['clGlass'], [(1.8 * S, 28.5 * S), (1.8 * S, 30.9 * S), (0.0, 30.9 * S)], PL.p(TX, TY, 0.0), segs=8, smooth=False)
for k in range(8):                                                                                 # the glazing's frames
    a = (k + 0.5) * math.pi / 4
    rr = 1.8 / math.cos(math.pi / 8)
    bar(f'mullion{k}', M['clIron'], PL.p(TX + rr * math.cos(a), TY + rr * math.sin(a), 28.5), PL.p(TX + rr * math.cos(a), TY + rr * math.sin(a), 31.0), 0.12 * S)
lathe('lanternRing', M['clIron'], [(1.88 * S, 29.6 * S), (1.88 * S, 29.75 * S), (0.0, 29.75 * S)], PL.p(TX, TY, 0.0), segs=8, smooth=False)
lathe('dome', M['clDome'], [(r * S, z * S) for r, z in ((2.1, 30.85), (2.1, 31.1), (1.8, 31.7), (1.2, 32.3), (0.5, 32.6), (0.0, 32.7))], PL.p(TX, TY, 0.0), segs=24, smooth=True)
lathe('ball', M['clIron'], [(0.35 * S * math.sin(t), (32.6 + 0.35 - 0.35 * math.cos(t)) * S) for t in [k * math.pi / 8 for k in range(9)]], PL.p(TX, TY, 0.0), segs=16, smooth=True)
bar('rod', M['clIron'], PL.p(TX, TY, 33.2), PL.p(TX, TY, 34.4), 0.08 * S)

# ------------------------------------------------------------------ the stone house and its arched veranda
HX, HY, HA = -12.0, 2.0, math.radians(-32.0)
K.turned_box('house', HX, HY, 10.0, 6.5, 0.9, 4.4, HA)
K.turned_box('base', HX, HY, 10.2, 6.7, -0.2, 0.92, HA)
ca, sa = math.cos(HA), math.sin(HA)


def hp(u, v):
    return (HX + u * ca - v * sa, HY + u * sa + v * ca)


K.turned_box('roof', HX, HY, 10.4, 6.9, 4.4, 4.75, HA)
for k in range(9):                                                                                 # the parapet's merlons
    u = -4.8 + 9.6 * k / 8
    for v in (-3.3, 3.3):
        K.turned_box('house', *hp(u, v), 0.6, 0.3, 4.7, 5.3, HA)
for k in range(5):
    v = -2.6 + 5.2 * k / 4
    for u in (-5.05, 5.05):
        K.turned_box('house', *hp(u, v), 0.3, 0.6, 4.7, 5.3, HA)
VD = -3.25 - 2.6                                                                                   # the veranda before its front
K.turned_box('house', *hp(0.0, VD + 0.2), 10.0, 0.5, 2.9, 3.6, HA)
for k in range(5):
    K.turned_box('trim', *hp(-4.8 + 2.4 * k, VD + 0.2), 0.55, 0.55, 0.25, 2.95, HA)
for k in range(4):
    u = -3.6 + 2.4 * k
    K.relief('house', *hp(u, VD + 0.2), sa, -ca, -0.25, 0.25, [(-1.2, 2.95), (1.2, 2.95), (1.2, 2.6)] + [(0.92 * math.cos(t), 2.0 + 0.6 * math.sin(t)) for t in [j * math.pi / 8 for j in range(9)]] + [(-1.2, 2.6)])
K.turned_box('roof', *hp(0.0, VD / 2 - 1.62), 10.3, abs(VD) - 3.25 + 0.4, 3.55, 3.8, HA)
K.turned_box('base', *hp(0.0, VD / 2 - 1.62), 10.2, abs(VD) - 3.25 + 0.2, -0.2, 0.3, HA)
for u in (-3.0, 0.0, 3.0):
    K.window(*hp(u, -3.25), 0.9, 1.1, 1.8, sa, -ca, shape='rect', frame='trim', glass='dark', sill=True, bars=False)
K.window(*hp(-5.0, 1.2), 1.0, 1.0, 1.6, -ca, -sa, shape='rect', frame='trim', glass='dark', sill=True, bars=False)

# ------------------------------------------------------------------ the dry hilltop: rocks, scrub, kadushi cacti, divi-divi trees
def on_land(x, y, room=0.0):
    """True where (x, y) is on the land behind the beach, `room` metres inside the base."""
    for (ax, ay), (bx, by) in zip(SH, SH[1:]):
        if min(ay, by) <= y <= max(ay, by):
            sx = ax + (bx - ax) * (y - ay) / (by - ay)
            return x < sx - 3.5 and PL.r(x, y) + room < PL.reach - 0.5
    return False


ROCKS, SCRUB = [], []
for k in range(60):
    x, y = rng.uniform(-26.0, 26.0), rng.uniform(-26.0, 26.0)
    if on_land(x, y, 1.2) and math.hypot(x - TX, y - TY) > 7.0 and math.hypot(x - HX, y - HY) > 7.5:
        (ROCKS if k % 2 else SCRUB).append((x, y))
blob_cloud('rocks', M['clRock'], [(PL.p(x, y, 0.1).to_tuple(), rng.uniform(0.4, 1.1) * S, 0.55) for x, y in ROCKS], subdivisions=2)
blob_cloud('scrub', M['clScrub'], [(PL.p(x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), 0.4).to_tuple(), rng.uniform(0.5, 0.9) * S, 0.6)
                                   for x, y in SCRUB for _ in range(3)], subdivisions=2)
for k, (x, y, h) in enumerate(((-6.0, -8.0, 4.2), (-3.0, -15.0, 3.4), (5.0, -10.0, 3.8), (-21.0, -2.0, 3.6), (-19.0, 9.0, 4.0), (-8.0, 14.0, 3.2),
                               (6.0, 16.0, 4.4), (11.0, 11.0, 3.0), (-15.0, -15.0, 3.6))):
    if not on_land(x, y, 1.5):
        continue
    tube(f'cactus{k}', M['clCactus'], [PL.p(x, y, -0.2), PL.p(x, y, h * 0.5), PL.p(x, y, h)], 0.26 * S)
    for j in range(rng.randint(2, 3)):                                                             # its arms, turning up
        a, z0 = rng.uniform(0.0, 6.283), h * rng.uniform(0.3, 0.55)
        tube(f'cactus{k}arm{j}', M['clCactus'], [PL.p(x, y, z0), PL.p(x + 0.55 * math.cos(a), y + 0.55 * math.sin(a), z0 + 0.25),
                                                PL.p(x + 0.65 * math.cos(a), y + 0.65 * math.sin(a), z0 + h * 0.35)], 0.2 * S)
LEAVES = []
for k, (x, y) in enumerate(((-17.0, -14.0), (4.0, -15.0), (-6.0, 19.0), (-16.0, 15.0))):           # bent west by the trade wind
    dx, dy = -0.95, -0.3
    tube(f'divi{k}', M['clBark'], [PL.p(x, y, -0.2), PL.p(x + dx * 0.8, y + dy * 0.8, 1.4), PL.p(x + dx * 2.2, y + dy * 2.2, 2.4), PL.p(x + dx * 3.6, y + dy * 3.6, 2.8)], 0.22 * S)
    for j in range(16):
        t = rng.uniform(0.3, 1.25)
        lx, ly, lr = x + dx * 4.2 * t + rng.uniform(-1.0, 1.0), y + dy * 4.2 * t + rng.uniform(-1.0, 1.0), rng.uniform(0.7, 1.1)
        if PL.r(lx, ly) + lr < PL.reach - 0.4:
            LEAVES.append((PL.p(lx, ly, 2.7 + 0.5 * t + rng.uniform(-0.3, 0.4)).to_tuple(), lr * S, 0.45))
blob_cloud('divi', M['clLeaf'], LEAVES, subdivisions=3)
K.people([(-3.0, -3.0), (2.5, -2.5), (-7.0, -10.0), (-9.5, -15.0), (4.0, 0.5)], PL.people_scale(), seed=1916)

K.build({'trim': M['clTrim'], 'door': M['clDoor'], 'dark': M['shadow'], 'house': M['clHouse'], 'roof': M['clRoof'], 'base': M['clBase']})
render('california-lighthouse')

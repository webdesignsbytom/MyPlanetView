# The pile dwellings of Unteruhldingen on Lake Constance, Germany, in the high-quality look (hq.py, parts.py),
# laid out in metres: the open-air museum's houses of the Stone and Bronze Ages, rebuilt on piles in the lake
# as the dwellings round the Alps' lakes stood, a World Heritage Site. Each house on its platform of split
# planks over a forest of piles driven into the lake bed, its walls of wattle and daub or of planks, its door
# in the gable end, its steep roof thatched with reed to the ridge bundle, a smoke hole at the top; the
# footbridges on their piles joining them and running to the shore; the palisade of stakes round the
# village in the water; dugout canoes; the shore's reed beds, meadow and trees; people on the walkways.
# Run: blender -b --factory-startup -P pile-dwellings.py -- pile-dwellings-1024.png 1024 pile-dwellings.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1922)
PL = Plan(0.064, origin=(0.0, 1.0))
S = PL.S
M['pdLake'] = material('pdLake', '#3d8fa8', 0.08, vary='#4aa3b6', vary_scale=3, bump=0.05, bump_scale=40, coat=0.8)
bpy.data.objects['turf'].data.materials[0] = M['pdLake']   # hq.py paints the rim as the ground meeting it
M['pdReed'] = cavity(thatch('pdReed', '#c2a46c', '#7e6744', scale=120.0, streak=10.0), 0.04, 0.45)
M['pdReedOld'] = cavity(thatch('pdReedOld', '#a29276', '#6b5f4c', scale=120.0, streak=10.0), 0.04, 0.45)
M['pdDaub'] = cavity(material('pdDaub', '#b59a76', 0.95, vary='#a48a67', vary_scale=10, bump=0.45, bump_scale=160), 0.03, 0.5)
M['pdPlank'] = cavity(banded(material('pdPlank', '#8a6a4a', 0.85, vary='#7a5c3f', vary_scale=30, bump=0.15, bump_scale=300), 'X', 0.314 / (0.28 * S),
                             strength=0.5), 0.03, 0.45)
M['pdPlankY'] = cavity(banded(material('pdPlankY', '#8a6a4a', 0.85, vary='#7a5c3f', vary_scale=30, bump=0.15, bump_scale=300), 'Y', 0.314 / (0.28 * S),
                              strength=0.5), 0.03, 0.45)
M['pdDeck'] = banded(material('pdDeck', '#9d7a55', 0.85, vary='#8b6a48', vary_scale=30, bump=0.15, bump_scale=300), 'X', 0.314 / (0.4 * S), strength=0.45)
M['pdPile'] = material('pdPile', '#5e4631', 0.85, vary='#4f3a28', vary_scale=40, bump=0.2, bump_scale=300)
M['pdMeadow'] = material('pdMeadow', '#6fb048', 0.85, vary='#62a03f', vary_scale=6, bump=0.15, bump_scale=420)
M['pdReedBed'] = material('pdReedBed', '#9fae5e', 0.85, vary='#b3a764', vary_scale=20, bump=0.4, bump_scale=200)
M['pdDark'] = material('pdDark', '#241a12', 0.9)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
DECK = 2.0                       # the platforms' top above the water


def piles(x0, y0, x1, y1, step=1.3, top=DECK - 0.2):
    """A grid of piles under a platform, a little out of line as driven by hand."""
    nx, ny = max(2, int((x1 - x0) / step) + 1), max(2, int((y1 - y0) / step) + 1)
    for i in range(nx):
        for j in range(ny):
            x = x0 + (x1 - x0) * i / (nx - 1) + rng.uniform(-0.12, 0.12)
            y = y0 + (y1 - y0) * j / (ny - 1) + rng.uniform(-0.12, 0.12)
            r = rng.uniform(0.11, 0.16)
            K.solid('pile', [(x + r * math.cos(a), y + r * math.sin(a)) for a in (2 * math.pi * k / 7 for k in range(7))], -0.2, top + rng.uniform(-0.05, 0.25))


def house(cx, cy, w, d, wall, roof, ridge=7.8, along_y=True):
    """A house on its platform: the deck and its piles, walls, a door in the gable end, the reed roof, its
    ridge bundle and the smoke hole."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    piles(x0 - 1.0, y0 - 1.6, x1 + 1.0, y1 + 1.0)
    K.box('deck', x0 - 1.2, y0 - 1.9, x1 + 1.2, y1 + 1.2, DECK - 0.35, DECK)
    K.box(wall, x0, y0, x1, y1, DECK - 0.1, DECK + 2.2)
    for x in (x0 + 0.15, x1 - 0.15):                                                    # the corner posts
        for y in (y0 + 0.15, y1 - 0.15):
            K.box('pile', x - 0.18, y - 0.18, x + 0.18, y + 0.18, DECK - 0.1, DECK + 2.35)
    K.opening('dark', cx, y0, DECK, 1.0, 1.75, 0.0, -1.0, 'rect', 0.4)
    K.relief('pile', cx, y0, 0.0, -1.0, -0.1, 0.25, [(-0.7, DECK + 1.75), (0.7, DECK + 1.75), (0.7, DECK + 1.95), (-0.7, DECK + 1.95)])
    ez = DECK + 2.1
    # the gable ends: wattle in the triangle under the roof
    K.relief(wall, cx, y0, 0.0, -1.0, -0.2, 0.0, [(-w / 2, ez), (w / 2, ez), (0.0, DECK + ridge - 0.6)])
    K.relief(wall, cx, y1, 0.0, 1.0, -0.2, 0.0, [(-w / 2, ez), (w / 2, ez), (0.0, DECK + ridge - 0.6)])
    rz = DECK + ridge
    K.prism_y(roof, y0 - 0.9, y1 + 0.9, [(x0 - 1.0, ez - 0.55), (x0 - 0.7, ez - 0.55), (cx, rz - 0.55), (x1 + 0.7, ez - 0.55), (x1 + 1.0, ez - 0.55), (cx, rz)])
    tube(f'ridge{cx:.0f}{cy:.0f}', M['pdReedOld'], [PL.p(cx, y0 - 0.9, rz - 0.05), PL.p(cx, y1 + 0.9, rz - 0.05)], 0.38 * S)
    for t in (0.2, 0.5, 0.8):                                                           # the ridge's pegs
        y = y0 - 0.9 + (d + 1.8) * t
        bar(f'peg{cx:.0f}{cy:.0f}{t}', M['pdPile'], PL.p(cx - 0.6, y, rz - 0.35), PL.p(cx + 0.6, y, rz + 0.15), 0.08 * S)
    K.relief('dark', cx, y0 - 0.9, 0.0, -1.0, -0.05, 0.02, [(-0.45, rz - 1.4), (0.45, rz - 1.4), (0.0, rz - 0.75)])


def walkway(x0, y0, x1, y1, width=1.6, z=DECK - 0.15):
    """A footbridge of planks on its pairs of piles."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    px, py = -uy * width / 2, ux * width / 2
    K.solid('deck', [(x0 - px, y0 - py), (x1 - px, y1 - py), (x1 + px, y1 + py), (x0 + px, y0 + py)], z - 0.25, z)
    for k in range(int(length / 2.0) + 1):
        t = min(1.0, k * 2.0 / length)
        for s in (-1, 1):
            x, y = x0 + (x1 - x0) * t + s * px * 1.05, y0 + (y1 - y0) * t + s * py * 1.05
            K.solid('pile', [(x + 0.12 * math.cos(a), y + 0.12 * math.sin(a)) for a in (2 * math.pi * j / 6 for j in range(6))], -0.2, z + 0.9)
    for s in (-1, 1):                                                                  # its hand rails
        a = (x0 + s * px * 1.05, y0 + s * py * 1.05)
        b = (x1 + s * px * 1.05, y1 + s * py * 1.05)
        tube(f'rail{x0:.0f}{y0:.0f}{s}', M['pdPile'], [PL.p(a[0], a[1], z + 0.85), PL.p(b[0], b[1], z + 0.85)], 0.06 * S)


# ------------------------------------------------------------------ the shore: meadow, reed beds, trees
shore = [(x, 15.5 + 1.4 * math.sin(x / 4.0) + 0.8 * math.sin(x / 1.7)) for x in [-40.0 + 1.0 * k for k in range(81)]]
slab('meadow', M['pdMeadow'], [PL.xy(x, y) for x, y in shore + [(40.0, 60.0), (-40.0, 60.0)]], G - 0.002, G + 0.0014, margin=0.006)
REEDS = []
for x, y in shore[::1]:
    for _ in range(4):
        rx, ry = x + rng.uniform(-0.5, 0.5), y - rng.uniform(0.2, 2.6)
        if PL.r(rx, ry) < PL.reach - 0.6:
            REEDS.append((rx, ry, rng.uniform(1.2, 2.0)))
blob_cloud('reedBeds', M['pdReedBed'], [(PL.p(x, y, h * 0.42).to_tuple(), 0.42 * S, h * 1.25) for x, y, h in REEDS], subdivisions=2)
LEAVES = []
for k, (x, y, h, r) in enumerate(((-12.0, 20.5, 9.0, 3.6), (-4.0, 22.0, 10.0, 3.4), (6.0, 21.0, 9.5, 3.8), (14.5, 18.5, 8.5, 3.2), (-18.0, 17.0, 8.0, 2.8))):
    if PL.r(x, y) + r < PL.reach - 0.6:
        tube(f'trunk{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.2, y, h * 0.5), PL.p(x - 0.2, y + 0.2, h * 0.72)], 0.32 * S)
        for j in range(20):
            a = rng.uniform(0.0, 6.283)
            dd = rng.uniform(0.0, r * 0.85)
            LEAVES.append((PL.p(x + dd * math.cos(a), y + dd * math.sin(a), h * 0.76 + rng.uniform(-1.0, 1.4)).to_tuple(), rng.uniform(1.2, 1.7) * S, 0.85))
blob_cloud('trees', M['leaf'], LEAVES, subdivisions=3)

# ------------------------------------------------------------------ the houses, the footbridges, the palisade
HOUSES = [(-8.5, -1.0, 5.0, 7.5, 'daub', 'reed', 7.6), (-1.0, -6.0, 5.4, 8.0, 'plank', 'reed', 8.2), (7.0, -2.0, 5.0, 7.0, 'daub', 'reedOld', 7.4),
          (-3.0, 7.0, 4.6, 6.6, 'plank', 'reedOld', 7.0), (6.0, 8.0, 4.4, 6.0, 'daub', 'reed', 6.8), (13.0, 7.0, 4.2, 6.0, 'plank', 'reedOld', 6.6)]
for cx, cy, w, d, wall, roof, ridge in HOUSES:
    house(cx, cy, w, d, wall, roof, ridge)
walkway(0.0, 16.0, 0.0, 3.0)
walkway(-9.0, 3.0, 13.0, 3.0)
walkway(-1.0, 3.0, -1.0, -1.0)
walkway(-8.5, 3.0, -8.5, 3.6)
for k in range(64):                                                                    # the palisade in the water
    a = math.radians(196 + 150 * k / 63)
    x, y = 18.5 * math.cos(a) + 0.5, 1.0 + 15.0 * math.sin(a) * 1.05
    if PL.r(x, y) < PL.reach - 0.8 and not (-1.6 < x < 1.6):
        h = rng.uniform(2.4, 3.4)
        K.solid('pile', [(x + 0.17 * math.cos(b), y + 0.17 * math.sin(b)) for b in (2 * math.pi * j / 6 for j in range(6))], -0.2, h)
        bmesh.ops.create_cone(K.bm('pile'), cap_ends=True, segments=6, radius1=0.17 * S, radius2=0.0, depth=0.5 * S,
                              matrix=Matrix.Translation(PL.p(x, y, h + 0.25)))

# ------------------------------------------------------------------ dugout canoes and people
for k, (x, y, a) in enumerate(((10.5, -10.0, 0.5), (13.0, 9.5, -0.3), (-16.0, 4.0, 1.4))):
    if PL.r(x, y) < PL.reach - 3.5:
        c, s_ = math.cos(a), math.sin(a)
        hull = [(x + c * u * 2.6 - s_ * v * 0.45, y + s_ * u * 2.6 + c * v * 0.45) for u, v in ((-1, -0.5), (-0.8, -1), (0.8, -1), (1, -0.4), (1, 0.4), (0.8, 1), (-0.8, 1), (-1, 0.5))]
        K.solid('pile', hull, -0.15, 0.35)
        K.solid('dark', [(x + (px - x) * 0.82, y + (py - y) * 0.82) for px, py in hull], 0.2, 0.37)
spots = [(rng.uniform(-0.5, 0.5), rng.uniform(4.0, 14.0), DECK - 0.15) for _ in range(4)] + \
        [(rng.uniform(-8.0, 7.0), rng.uniform(2.6, 3.4), DECK - 0.15) for _ in range(4)]
K.people(spots, PL.people_scale(), seed=1922)

K.build({'pile': M['pdPile'], 'deck': M['pdDeck'], 'daub': M['pdDaub'], 'plank': M['pdPlankY'], 'reed': M['pdReed'], 'reedOld': M['pdReedOld'],
         'reedBed': M['pdReedBed'], 'dark': M['pdDark']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('pile-dwellings')

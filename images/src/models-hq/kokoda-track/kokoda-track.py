# The Kokoda Track in the high-quality look (hq.py, parts.py), laid out in metres. The Isurava memorial
# on the track over Papua New Guinea's Owen Stanley Range: its stone-walled terrace in a jungle clearing,
# paved in flagstones, with the four black granite pillars standing in a row on their bases, each with
# its word cut near the top (Courage, Endurance, Mateship, Sacrifice), the bronze plaques set in the
# paving before them and on two lecterns at the front, a low stone wall along the back and the steps up
# from the track; the muddy track itself winding past and on into the forest, with log steps on its
# climb; the lawn of the clearing, the rainforest behind it with its undergrowth, the ground falling
# away to the valley in front, and trekkers.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P kokoda-track.py -- kokoda-track-1024.png 1024 kokoda-track.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.135, origin=(0.0, 0.0))
S = PL.S
M['kkGrass'] = material('kkGrass', '#5f9a3c', 0.9, vary='#6ea845', vary_scale=16, bump=0.5, bump_scale=420)
M['kkMud'] = material('kkMud', '#6e5238', 0.75, vary='#5d4530', vary_scale=30, bump=0.8, bump_scale=300)
M['kkLitter'] = material('kkLitter', '#4f5631', 0.95, vary='#5b4a32', vary_scale=24, bump=0.8, bump_scale=300)
M['kkSoil'] = material('kkSoil', '#7a6247', 0.95, vary='#6b553d', vary_scale=24, bump=0.8, bump_scale=200)
M['kkPave'] = material('kkPave', '#aca699', 0.85, vary='#a29c8f', vary_scale=20, bump=0.5, bump_scale=200)
M['kkPaveB'] = material('kkPaveB', '#a39d90', 0.85, vary='#9a9487', vary_scale=20, bump=0.5, bump_scale=200)
M['kkJoint'] = material('kkJoint', '#8e887c', 0.9)
M['kkWall'] = cavity(rubble('kkWall', '#8e877a', '#b3ad9f', 2.2, 1.4, S, vary='#7d766a'), 0.04, 0.45)
M['kkGranite'] = material('kkGranite', '#1a1b1e', 0.16, vary='#25272b', vary_scale=60, coat=0.5)
M['kkLetters'] = material('kkLetters', '#cdb985', 0.4, metallic=0.6)
M['kkBronze'] = cavity(material('kkBronze', '#6e5a3a', 0.45, vary='#7d6844', vary_scale=40, metallic=0.8), 0.02, 0.6)
M['kkLog'] = material('kkLog', '#5c4632', 0.85, vary='#4d3a29', vary_scale=40)
M['kkLeaf'] = material('kkLeaf', '#2f5f2c', 0.85, vary='#3b6f33', vary_scale=12, bump=0.6, bump_scale=150)
M['kkLeafLight'] = material('kkLeafLight', '#4b7f35', 0.85, vary='#5a8e3e', vary_scale=12, bump=0.6, bump_scale=150)
M['kkShrub'] = material('kkShrub', '#4f8a34', 0.85, vary='#8aa63c', vary_scale=30, bump=0.6, bump_scale=200)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


TX, TY, ZT = 6.5, 3.5, 0.6                         # the terrace: half its width and depth, its paving's height
PATHS = [((-13.0, -5.4), (-6.0, -5.8)), ((-6.0, -5.8), (0.0, -5.6)), ((0.0, -5.6), (5.0, -5.6)), ((5.0, -5.6), (8.4, -3.2)),
         ((8.4, -3.2), (8.8, 1.0)), ((8.8, 1.0), (7.6, 5.5)), ((7.6, 5.5), (6.0, 9.5)), ((0.0, -5.6), (0.0, -4.4))]


def ground(mx, my):
    """The lawn of the clearing, the forest floor rising a little behind, the ground falling to the valley in front."""
    g = 0.1 * math.sin(0.4 * mx + 0.3) * math.sin(0.35 * my) + 0.12 * max(0.0, my - 4.5)
    return g - 0.55 * smooth((-my - 6.5) / 3.5)


def path_distance(mx, my):
    best = 99.0
    for (ax, ay), (bx, by) in PATHS:
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((mx - ax) * dx + (my - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(mx - ax - dx * t, my - ay - dy * t))
    return best


def in_forest(mx, my):
    return math.hypot(mx, my) > 8.0 + 0.6 * math.sin(3.0 * math.atan2(my, mx)) and my > -4.5


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if path_distance(mx, my) < 0.85 + 0.15 * math.sin(1.1 * mx + my):
        return 1
    if nz < 0.8:
        return 3
    if in_forest(mx, my):
        return 2
    return 0


NAMES = ['kkGrass', 'kkMud', 'kkLitter', 'kkSoil']
land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=300, segs=900, side=3)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
rnd = random.Random(2002)

# ------------------------------------------------------------------ the terrace: stone walls, flagstones, steps, the back wall
K.box('wall', -TX, -TY, TX, TY, -0.6, ZT - 0.06)
K.box('joint', -TX - 0.06, -TY - 0.06, TX + 0.06, TY + 0.06, ZT - 0.06, ZT - 0.02)
for row in range(7):                                # the flagstones, in staggered rows, a narrow joint between
    fy0 = -TY - 0.06 + row * (2 * TY + 0.12) / 7
    fx = -TX - 0.06
    size = rnd.uniform(0.6, 1.5)
    while fx < TX + 0.05:
        fx1 = min(fx + size, TX + 0.06)
        K.box(rnd.choice(('pave', 'paveB')), fx + 0.012, fy0 + 0.012, fx1 - 0.012, fy0 + (2 * TY + 0.12) / 7 - 0.012, ZT - 0.06, ZT)
        fx, size = fx1, rnd.uniform(1.1, 1.8)
for y0, z1 in ((-4.7, 0.15), (-4.3, 0.35), (-3.9, ZT - 0.06)):
    K.box('pave', -1.7, y0, 1.7, -TY, -0.4, z1)
K.box('wall', -TX + 0.5, TY - 0.55, TX - 0.5, TY - 0.1, ZT, ZT + 0.5)
K.box('pave', -TX + 0.45, TY - 0.6, TX - 0.45, TY - 0.05, ZT + 0.5, ZT + 0.58)

# ------------------------------------------------------------------ the four black granite pillars and their words
WORDS = ['COURAGE', 'ENDURANCE', 'MATESHIP', 'SACRIFICE']
for k, word in enumerate(WORDS):
    px, py = -3.3 + 2.2 * k, 0.9
    K.box('granite', px - 0.6, py - 0.38, px + 0.6, py + 0.38, ZT, ZT + 0.16)
    K.box('granite', px - 0.45, py - 0.25, px + 0.45, py + 0.25, ZT + 0.16, ZT + 3.0)
    span = 0.075 * len(word)
    for j in range(len(word)):                      # the word cut near the top, picked out in gold
        u = -span / 2 + 0.075 * j + 0.01
        K.relief('letters', px, py - 0.25, 0.0, -1.0, 0.0, 0.006, [(u, ZT + 2.52), (u + 0.055, ZT + 2.52), (u + 0.055, ZT + 2.62), (u, ZT + 2.62)])
    K.box('bronze', px - 0.38, py - 1.75, px + 0.38, py - 1.3, ZT, ZT + 0.025)
for lx in (-5.0, 5.0):                              # the lecterns with their plaques at the front
    K.box('wall', lx - 0.5, -2.75, lx + 0.5, -2.25, ZT, ZT + 0.75)
    K.side_prism('wall', lx, -2.5, 0.0, -1.0, 1.0, [(-0.25, ZT + 0.75), (0.25, ZT + 0.75), (-0.25, ZT + 0.98)])
    K.side_prism('bronze', lx, -2.5, 0.0, -1.0, 0.8, [(0.2, ZT + 0.785), (-0.2, ZT + 0.97), (-0.2, ZT + 0.99), (0.2, ZT + 0.805)])

# ------------------------------------------------------------------ log steps where the track climbs into the forest
for k in range(4):
    ly = 1.6 + 1.2 * k
    lx = 8.8 - 0.3 * (ly - 1.0)
    tube(f'log{k}', M['kkLog'], [PL.p(ex, ly, ground(ex, ly) + 0.08).to_tuple() for ex in (lx - 0.8, lx + 0.8)], 0.12 * S)


# ------------------------------------------------------------------ the rainforest round the clearing
def tree(x, y, h, cr):
    z = ground(x, y)
    cylinder(f'trunk{len(TRUNKS)}', M['trunk'], 0.32 * S, (h - 1.0) * S, PL.p(x, y, z - 0.2).to_tuple(), segs=10, r2=0.18 * S)
    for b in range(4):                              # buttress roots
        a = math.pi / 2 * b + 0.4
        K.side_prism('root', x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), math.cos(a), math.sin(a), 0.12, [(0.0, z - 0.1), (0.9, z - 0.1), (0.0, z + 1.4)])
    TRUNKS.append((x, y))
    crowns = CROWNS if rnd.random() < 0.55 else LIGHT
    for i in range(7):
        b = 2 * math.pi * i / 7 + rnd.uniform(-0.3, 0.3)
        crowns.append((PL.p(x + cr * 0.55 * math.cos(b), y + cr * 0.55 * math.sin(b), z + h - cr * rnd.uniform(0.4, 0.7)),
                       cr * rnd.uniform(0.5, 0.62) * S, 0.8))
    crowns.append((PL.p(x, y, z + h - cr * 0.25), cr * 0.62 * S, 0.85))


TRUNKS, CROWNS, LIGHT = [], [], []
for ang, r, h, cr in ((38.0, 8.3, 5.2, 1.7), (88.0, 8.5, 6.0, 1.8), (112.0, 8.4, 5.6, 1.8), (138.0, 8.3, 5.2, 1.7), (162.0, 8.2, 4.8, 1.6)):
    tree(r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang)), h, cr)
SHRUBS = []
for ang in range(-20, 205, 8):                      # the undergrowth along the forest's edge
    a = math.radians(ang + rnd.uniform(-3.0, 3.0))
    r = rnd.uniform(7.9, 9.6)
    x, y = r * math.cos(a), r * math.sin(a)
    if path_distance(x, y) > 1.4 and PL.r(x, y) < PL.reach - 1.2:
        rr = rnd.uniform(0.65, 1.05)
        SHRUBS.append((PL.p(x, y, ground(x, y) + 0.4 * rr), rr * S, 0.8))
for x, y in ((-7.4, -3.2), (7.2, -0.4), (-7.3, 2.4), (6.3, 3.9)):
    SHRUBS.append((PL.p(x, y, ground(x, y) + 0.35), 0.75 * S, 0.8))
    SHRUBS.append((PL.p(x + 0.6, y - 0.4, ground(x, y) + 0.3), 0.6 * S, 0.8))
blob_cloud('forest', M['kkLeaf'], CROWNS, subdivisions=2)
blob_cloud('forestLight', M['kkLeafLight'], LIGHT, subdivisions=2)
blob_cloud('shrubs', M['kkShrub'], SHRUBS, subdivisions=2)

SPOTS = []
for x, y in ((-7.5, -5.6), (-4.0, -5.8), (6.2, -4.9)):
    SPOTS.append((x, y, ground(x, y)))
SPOTS += [(1.8, -1.6, ZT), (-1.4, -2.2, ZT)]
K.people(SPOTS, PL.people_scale(1.0), seed=2002)
K.build({'wall': M['kkWall'], 'pave': M['kkPave'], 'paveB': M['kkPaveB'], 'joint': M['kkJoint'], 'granite': M['kkGranite'],
         'letters': M['kkLetters'], 'bronze': M['kkBronze'], 'root': M['trunk']})

# turned a little, so the pillars face the camera
R_TURN = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('kokoda-track')

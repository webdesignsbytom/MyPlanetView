# L'Anse aux Meadows, Newfoundland, Canada, in the high-quality look (hq.py, parts.py), laid out in metres: the
# Norse camp of about 1000, the only known one in the Americas, as Parks Canada rebuilt three of its houses
# beside the excavated ones. The great hall, its thick walls of turf laid in courses, each course of cut sod
# under a thinner one of grass standing out a little, its round-cornered roof of turf growing grass to the
# ridge, the smoke vents of boards on top, the doorways in their timber frames; the smaller hut and the
# workshop built the same way; the boardwalk, the fire with its
# cooking pot, the rack of drying fish, the woodpile; Epaves Bay with its rocks and a small boat drawn up on
# the shore; people dressed as Norse settlers.
# Run: blender -b --factory-startup -P lanse-aux-meadows.py -- lanse-aux-meadows-1024.png 1024 lanse-aux-meadows.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material

setup()
rng = random.Random(1000)
PL = Plan(0.08, origin=(0.0, -1.0))
S = PL.S
M['laGrass'] = material('laGrass', '#7cba4a', 0.85, vary='#6aa83f', vary_scale=6, bump=0.25, bump_scale=420)
bpy.data.objects['turf'].data.materials[0] = M['laGrass']   # hq.py paints the rim as the ground meeting it
M['laSod'] = cavity(material('laSod', '#6e5236', 0.95, vary='#5c442c', vary_scale=40, bump=0.6, bump_scale=300), 0.03, 0.45)
M['laSodDark'] = cavity(material('laSodDark', '#55402b', 0.95, vary='#473524', vary_scale=40, bump=0.6, bump_scale=300), 0.03, 0.45)
M['laSodGrass'] = cavity(material('laSodGrass', '#7d9a45', 0.9, vary='#9a9550', vary_scale=30, bump=0.6, bump_scale=300), 0.03, 0.5)
M['laRoof'] = cavity(material('laRoof', '#86b04c', 0.9, vary='#9aa95a', vary_scale=9, bump=0.5, bump_scale=260), 0.04, 0.55)
M['laTimber'] = wood_material('laTimber', '#8a6845', '#5e452c')
M['laBoard'] = banded(material('laBoard', '#9c7a55', 0.85, vary='#8a6a48', vary_scale=30, bump=0.15, bump_scale=300), 'Y', 0.314 / (0.35 * S), strength=0.45)
M['laSea'] = material('laSea', '#2d6f93', 0.12, vary='#3a83a8', vary_scale=3, bump=0.05, bump_scale=40, coat=0.7)
M['laShingle'] = material('laShingle', '#a39c8e', 0.9, vary='#8f887b', vary_scale=40, bump=0.4, bump_scale=300)
M['laRock'] = material('laRock', '#8d8a82', 0.85, vary='#75726b', vary_scale=6, bump=0.5, bump_scale=60)
M['laWool'] = material('laWool', '#8b6b48', 0.9)
M['laWoolRed'] = material('laWoolRed', '#9b3b2c', 0.9)
M['laFish'] = material('laFish', '#d8cfb8', 0.6)
M['laFire'] = material('laFire', '#ff8a2a', 0.5, emission=('#ff7a1c', 4.0))
M['laSmoke'] = material('laSmoke', '#d9d6d0', 0.9)
M['laDark'] = material('laDark', '#21180f', 0.95)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rounded_rect(cx, cy, hx, hy, rc, n=5):
    pts = []
    for qx, qy, a0 in ((1, -1, -math.pi / 2), (1, 1, 0.0), (-1, 1, math.pi / 2), (-1, -1, math.pi)):
        for k in range(n + 1):
            a = a0 + math.pi / 2 * k / n
            pts.append((cx + qx * (hx - rc) + rc * math.cos(a), cy + qy * (hy - rc) + rc * math.sin(a)))
    return pts


def sod_house(name, cx, cy, hx, hy, wall=2.0, ridge=5.0, doors=(), vents=()):
    """A Norse house of turf: its walls in courses, a thick course of sod under a thin one of grassy turf
    standing out a little, battered as they rise; the roof of turf rounded at the ends and grassed to the
    ridge; its doorways in timber frames and its smoke vents of boards."""
    z, k, inset = -0.2, 0, 0.0
    while z < wall - 0.05:
        thick = k % 2 == 0
        h = 0.32 if thick else 0.1
        grow = 0.0 if thick else 0.07
        role = ('sod' if (k // 2) % 2 == 0 else 'sodDark') if thick else 'sodGrass'
        K.solid(role, rounded_rect(cx, cy, hx - inset + grow, hy - inset + grow, 2.0 - inset), z - 0.02,
                min(wall, z + h + (0.2 if z < 0 else 0.0)))
        z += h + (0.2 if z < 0 else 0.0)
        inset += 0.07
        k += 1
    rings = []
    for j in range(9):
        t = j / 8
        f = math.sin(t * math.pi / 2)
        sx = (hx - inset + 0.35) * (1.0 - 0.55 * f ** 1.6)
        sy = (hy - inset + 0.35) * (1.0 - 0.94 * f ** 1.3)
        rc = max(0.25, min(sy, 2.4 * (1.0 - 0.8 * f)))
        zz = wall - 0.1 + (ridge - wall + 0.1) * math.sin(t * math.pi / 2) ** 0.75
        rings.append([PL.p(x, y, zz).to_tuple() for x, y in rounded_rect(cx, cy, sx, max(sy, 0.3), min(rc, max(sy, 0.3) - 0.01))])
    loft(name + 'Roof', M['laRoof'], rings, cap=True, smooth=True)
    for dx, side in doors:                                                         # each doorway in its timber frame
        y = cy + side * (hy + 0.1)
        K.opening('dark', cx + dx, y, -0.2, 1.1, 1.9, 0.0, float(side), 'rect', 1.0)
        for u in (-0.75, 0.75):
            K.box('timber', cx + dx + u - 0.13, min(y, y + side * 0.5), cx + dx + u + 0.13, max(y, y + side * 0.5), -0.2, 1.95)
        K.box('timber', cx + dx - 0.95, min(y, y + side * 0.5), cx + dx + 0.95, max(y, y + side * 0.5), 1.85, 2.15)
        K.box('board', cx + dx - 0.6, min(y + side * 0.42, y + side * 0.5), cx + dx + 0.6, max(y + side * 0.42, y + side * 0.5), -0.2, 1.75)
    for vx in vents:                                                               # the smoke vents on the ridge
        K.box('board', cx + vx - 0.5, cy - 0.4, cx + vx + 0.5, cy + 0.4, ridge - 0.4, ridge + 0.6)
        K.box('dark', cx + vx - 0.38, cy - 0.28, cx + vx + 0.38, cy + 0.28, ridge + 0.4, ridge + 0.61)
        K.prism_x('board', cx + vx - 0.65, cx + vx + 0.65, [(-0.55, ridge + 0.6), (0.55, ridge + 0.6), (0.0, ridge + 1.05)])


# ------------------------------------------------------------------ Epaves Bay: the shingle, the rocks, the sea
shore = [(x, 12.5 + 1.2 * math.sin(x / 3.5) + 0.6 * math.sin(x / 1.4) - 0.04 * x) for x in [-30.0 + 0.8 * k for k in range(76)]]
slab('shingle', M['laShingle'], [PL.xy(x, y - 2.6) for x, y in shore] + [PL.xy(30.0, 40.0), PL.xy(-30.0, 40.0)], G - 0.002, G + 0.0012, margin=0.006)
slab('sea', M['laSea'], [PL.xy(x, y) for x, y in shore] + [PL.xy(30.0, 40.0), PL.xy(-30.0, 40.0)], G - 0.002, G + 0.0018, margin=0.006)
ROCKS = []
for k in range(40):
    x = rng.uniform(-20.0, 20.0)
    y = 12.5 + 1.2 * math.sin(x / 3.5) - 0.04 * x + rng.uniform(-2.4, 1.5)
    if PL.r(x, y) < PL.reach - 1.2:
        ROCKS.append((PL.p(x, y, 0.0).to_tuple(), rng.uniform(0.35, 0.9) * S, rng.uniform(0.5, 0.8)))
blob_cloud('rocks', M['laRock'], ROCKS, subdivisions=2)

# ------------------------------------------------------------------ the houses
sod_house('hall', -1.0, 2.6, 11.0, 5.0, wall=2.1, ridge=5.4, doors=((-4.5, -1), (4.0, -1)), vents=(-5.0, 2.0))
sod_house('hut', -9.0, -8.5, 3.8, 3.0, wall=1.9, ridge=4.0, doors=((0.5, -1),), vents=(0.0,))
sod_house('workshop', 9.0, -8.3, 4.2, 3.2, wall=1.9, ridge=4.1, doors=((-0.8, -1),), vents=(0.6,))

# ------------------------------------------------------------------ the boardwalk, the fire, the fish rack, the woodpile, a boat
slab('boardwalk', M['laBoard'], [PL.xy(x, y) for x, y in ((-1.2, -30.0), (1.2, -30.0), (1.2, -4.5), (-1.2, -4.5))], G - 0.002, G + 0.1 * S, margin=0.006, ground=False)
slab('boardwalkCross', M['laBoard'], [PL.xy(x, y) for x, y in ((-9.0, -5.2), (9.0, -5.2), (9.0, -3.6), (-9.0, -3.6))], G - 0.002, G + 0.11 * S, margin=0.006,
     ground=False)
FX, FY = 3.4, -11.6
for k in range(10):                                                                # the fire's ring of stones, its logs and flames
    a = 2 * math.pi * k / 10
    K.blob('rock', FX + 1.0 * math.cos(a), FY + 1.0 * math.sin(a), 0.15, 0.32, 0.7)
for a in (0.3, 1.4, 2.5):
    bar(f'log{a}', M['laTimber'], PL.p(FX - 0.7 * math.cos(a), FY - 0.7 * math.sin(a), 0.15), PL.p(FX + 0.7 * math.cos(a), FY + 0.7 * math.sin(a), 0.3), 0.18 * S)
lathe('flames', M['laFire'], [(0.45 * S, 0.0), (0.38 * S, 0.4 * S), (0.12 * S, 1.0 * S), (0.0, 1.3 * S)], PL.p(FX, FY, 0.2), segs=8, smooth=True)
for s in (-1, 1):                                                                  # the tripod and its pot
    bar(f'tripod{s}', M['laTimber'], PL.p(FX + s * 1.1, FY - 0.6, 0.0), PL.p(FX, FY, 2.3), 0.09 * S)
bar('tripodBack', M['laTimber'], PL.p(FX, FY + 1.2, 0.0), PL.p(FX, FY, 2.3), 0.09 * S)
lathe('pot', M['laDark'], [(0.0, 0.0), (0.42 * S, 0.12 * S), (0.5 * S, 0.45 * S), (0.4 * S, 0.7 * S), (0.36 * S, 0.7 * S)], PL.p(FX, FY, 1.2), segs=14, smooth=True)
blob_cloud('smoke', M['laSmoke'], [(PL.p(FX + 0.3 * j + 0.2 * math.sin(j), FY + 0.25 * j, 2.6 + 0.85 * j).to_tuple(), (0.35 + 0.12 * j) * S, 0.7) for j in range(4)],
           subdivisions=2)
RX, RY = -3.6, -14.2                                                               # the rack of drying fish
for u in (-2.0, 2.0):
    bar(f'rackPost{u}', M['laTimber'], PL.p(RX + u, RY, -0.2), PL.p(RX + u, RY, 2.2), 0.14 * S)
bar('rackBar', M['laTimber'], PL.p(RX - 2.2, RY, 2.1), PL.p(RX + 2.2, RY, 2.1), 0.12 * S)
for k in range(9):
    x = RX - 1.7 + 3.4 * k / 8
    K.blob('fish', x, RY, 1.55, 0.16, 3.2)
for j in range(5):                                                                 # the woodpile against the hall
    for k in range(8):
        bar(f'wood{j}{k}', M['laTimber'], PL.p(-13.2 + 0.32 * k + 0.16 * (j % 2), -1.4, 0.15 + 0.3 * j), PL.p(-13.2 + 0.32 * k + 0.16 * (j % 2), -2.8, 0.15 + 0.3 * j),
            0.26 * S)
BX, BY, BA = 9.0, 11.0, 0.35                                                      # the boat drawn up on the shingle
c, s_ = math.cos(BA), math.sin(BA)
rings = []
for j in range(9):
    t = j / 8
    half = 1.1 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.7
    rise = 0.35 * (2 * t - 1) ** 2
    u = -3.2 + 6.4 * t
    rings.append([PL.p(BX + c * u - s_ * v, BY + s_ * u + c * v, z).to_tuple() for v, z in
                  ((-half, 0.95 + rise), (-half * 0.8, 0.35), (0.0, 0.05), (half * 0.8, 0.35), (half, 0.95 + rise), (0.0, 0.8 + rise))])
loft('boat', M['laBoard'], rings, cap=True, smooth=True)
bar('mast', M['laTimber'], PL.p(BX, BY, 0.5), PL.p(BX, BY, 4.2), 0.12 * S)

# ------------------------------------------------------------------ people dressed as Norse settlers
for k, (x, y, rot) in enumerate(((2.2, -12.9, 0.8), (5.0, -10.6, 2.6), (-2.6, -15.4, 1.2), (-0.4, -8.6, 0.2), (0.6, -15.0, 1.8), (-0.4, -17.2, 0.4),
                                  (6.0, -5.6, 2.0))):
    person(f'norse{k}', *PL.xy(x, y), rot, 'laWool' if k % 3 else 'laWoolRed', scale=PL.people_scale(1.25))

K.build({'sod': M['laSod'], 'sodDark': M['laSodDark'], 'sodGrass': M['laSodGrass'], 'timber': M['laTimber'], 'board': M['laBoard'], 'dark': M['laDark'],
         'mound': M['laRoof'], 'turfDip': M['laSodDark'], 'rock': M['laRock'], 'fish': M['laFish']})

R = Matrix.Rotation(math.radians(-6.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('lanse-aux-meadows')

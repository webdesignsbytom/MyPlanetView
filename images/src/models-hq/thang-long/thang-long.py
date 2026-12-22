# Đoan Môn, the south gate of the Imperial Citadel of Thang Long in Hanoi, Vietnam, in the high-quality look
# (hq.py, parts.py), laid out in metres: the gate of 1428 into the citadel's Forbidden City. Its long base of
# grey brick weathered dark, battered a little, the five arched passages through it, the middle one the
# biggest, each in its moulded arch; the stone tablet over the middle arch; the merlons along its top; on
# the base the pavilion of lim wood: its platform, the red columns, the lower roof all round, the upper
# storey with its lattice doors and the upper roof, both hipped, their eaves turned up at the corners,
# the ridges with their dragon ends; the paved court before it, the lawns and the old trees, people.
# The Flag Tower, which the cartoon model showed beside it, is left out.
# Run: blender -b --factory-startup -P thang-long.py -- thang-long-1024.png 1024 thang-long.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1428)
PL = Plan(0.058, origin=(0.0, 1.0))
S = PL.S
bpy.data.objects['turf'].data.materials[0] = M['lawn']   # hq.py paints the rim as the ground meeting it
M['tlBrick'] = cavity(ashlar('tlBrick', '#8c877d', '#6b675f', '#7d7a6c', 0.6, 0.22, S, rough=0.9), 0.025, 0.4)
M['tlBrickDark'] = cavity(material('tlBrickDark', '#6f6c63', 0.9, vary='#5e6355', vary_scale=8, bump=0.35, bump_scale=200), 0.02, 0.45)
M['tlStone'] = cavity(material('tlStone', '#b7b1a3', 0.75, vary='#a7a092', vary_scale=14, bump=0.15, bump_scale=200), 0.02, 0.45)
M['tlRed'] = material('tlRed', '#a4302a', 0.55, vary='#8e2822', vary_scale=20)
M['tlWood'] = cavity(material('tlWood', '#8a3a26', 0.65, vary='#743020', vary_scale=20, bump=0.1), 0.02, 0.5)
M['tlLattice'] = material('tlLattice', '#5a2a1c', 0.7)
M['tlTile'] = cavity(banded(material('tlTile', '#6e5a48', 0.6, vary='#5d4b3c', vary_scale=10, bump=0.15, bump_scale=200), 'Z', 300.0, strength=0.35), 0.03, 0.5)
M['tlRidge'] = material('tlRidge', '#5a4a3b', 0.6, vary='#4b3d30', vary_scale=10)
M['tlGold'] = material('tlGold', '#d6a840', 0.3, metallic=0.8)
M['tlPave'] = masonry('tlPave', '#b9b1a1', '#958d7d', scale=80.0, vary='#aaa291')
BEFORE = set(bpy.data.objects)
K = Kit(PL)

HX, HY, ZB = 22.0, 6.0, 6.4                     # the base's half length, half depth and height
OPEN = [(0.0, 3.4, 5.0), (-7.0, 2.6, 4.2), (7.0, 2.6, 4.2), (-14.2, 2.2, 3.6), (14.2, 2.2, 3.6)]


def intrados(cx, w, h, n=14):
    return [(cx + w / 2 * math.cos(math.pi * k / n), h - w / 2 + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]


# ------------------------------------------------------------------ the court before the gate and its path on through
slab('court', M['tlPave'], [PL.xy(x, y) for x, y in ((-24.0, -30.0), (24.0, -30.0), (24.0, -HY - 0.2), (-24.0, -HY - 0.2))], G - 0.002, G + 0.0008, margin=0.006)
slab('pathBehind', M['tlPave'], [PL.xy(x, y) for x, y in ((-3.0, HY - 0.2), (3.0, HY - 0.2), (3.0, 40.0), (-3.0, 40.0))], G - 0.002, G + 0.0008, margin=0.006)

# ------------------------------------------------------------------ the base: piers, the arches' walls, battered faces, the merlons
OUT = [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)]
edges = sorted([-HX, HX] + [c + s * w / 2 for c, w, _ in OPEN for s in (-1, 1)])
for xa, xb in zip(edges[0::2], edges[1::2]):
    K.box('brick', xa, -HY, xb, HY, -0.2, ZB)
for cx, w, h in OPEN:
    K.prism_y('brick', -HY, HY, intrados(cx, w, h)[::-1] + [(cx + w / 2, ZB), (cx - w / 2, ZB)])
K.plinth('stone', OUT, h=0.9, out=0.35)
K.band('stone', OUT, ZB - 0.45, ZB, 0.3)
for ny in (-1.0, 1.0):
    yf = ny * HY
    for cx, w, h in OPEN:                                                         # each arch's moulded ring and its stone springers
        K.relief('stone', cx, yf, 0.0, ny, -0.1, 0.25, Kit.arch_band(w + 0.8, h + 0.4, w, h, 'round'))
        for s in (-1, 1):
            K.relief('stone', cx + s * (w / 2 + 0.25), yf, 0.0, ny, -0.1, 0.22, [(-0.35, h - w / 2 - 0.3), (0.35, h - w / 2 - 0.3), (0.35, h - w / 2), (-0.35, h - w / 2)])
    for x in (-10.6, -3.6, 3.6, 10.6, -18.0, 18.0):                               # the weathered strips down the face
        K.relief('dark', x, yf, 0.0, ny, -0.05, 0.03, [(-0.6, 1.0), (0.6, 1.0), (0.5, ZB - 0.6), (-0.5, ZB - 0.6)])
K.relief('stone', 0.0, -HY, 0.0, -1.0, -0.1, 0.3, [(-1.7, 5.3), (1.7, 5.3), (1.7, 6.0), (-1.7, 6.0)])     # the tablet
K.relief('gold', 0.0, -HY, 0.0, -1.0, -0.1, 0.34, [(-1.4, 5.42), (1.4, 5.42), (1.4, 5.88), (-1.4, 5.88)])
K.relief('dark', 0.0, -HY, 0.0, -1.0, -0.1, 0.36, [(-1.25, 5.48), (1.25, 5.48), (1.25, 5.82), (-1.25, 5.82)])
K.merlons([(-HX + 0.3, -HY + 0.35), (HX - 0.3, -HY + 0.35), (HX - 0.3, HY - 0.35), (-HX + 0.3, HY - 0.35)], ZB, closed=True, w=0.9, h=0.95, step=1.5, depth=0.55,
          role='brick')
K.box('stone', -HX + 0.7, -HY + 0.7, HX - 0.7, HY - 0.7, ZB - 0.1, ZB + 0.12)                 # the terrace on top

# ------------------------------------------------------------------ the pavilion on the base
PX, PY, PZ = 9.6, 4.2, ZB + 0.12
K.box('stone', -PX - 0.6, -PY - 0.6, PX + 0.6, PY + 0.6, PZ, PZ + 0.7)
K.band('stone', [(-PX - 0.6, -PY - 0.6), (PX + 0.6, -PY - 0.6), (PX + 0.6, PY + 0.6), (-PX - 0.6, PY + 0.6)], PZ + 0.55, PZ + 0.72, 0.12)
Z1 = PZ + 0.7
COLS_X = [-PX + 2.4 * k for k in range(9)]
for x in COLS_X:                                                                  # the outer columns
    for y in (-PY, PY):
        cylinder(f'col{x:.1f}{y:.0f}', M['tlRed'], 0.26 * S, 3.4 * S, PL.p(x, y, Z1), segs=12)
        lathe(f'colBase{x:.1f}{y:.0f}', M['tlStone'], [(0.4 * S, 0.0), (0.4 * S, 0.25 * S), (0.0, 0.25 * S)], PL.p(x, y, Z1), segs=12)
for y in (-PY + 2.8, 0.0, PY - 2.8):
    for x in (-PX, PX):
        cylinder(f'colSide{x:.0f}{y:.1f}', M['tlRed'], 0.26 * S, 3.4 * S, PL.p(x, y, Z1), segs=12)
K.box('wood', -PX + 2.4, -PY + 1.6, PX - 2.4, PY - 1.6, Z1, Z1 + 3.4)                         # the inner walls
for x in COLS_X[1:-1]:
    if abs(x) < PX - 2.0:
        K.opening('lattice', x + 1.2, -PY + 1.6, Z1 + 0.3, 1.6, 2.6, 0.0, -1.0, 'rect', 0.25)
K.box('wood', -PX - 0.25, -PY - 0.25, PX + 0.25, PY + 0.25, Z1 + 3.4, Z1 + 3.9)                  # the beam over the columns
K.east_roof('lowerRoof', M['tlTile'], 0.0, 0.0, Z1 + 3.95, 2 * PX + 3.6, 2 * PY + 3.6, 2 * PX - 4.0, 2.4, 0.75, ridge_h=0.4, roll_r=0.13, roll_step=0.9)
UX, UY, Z2 = PX - 2.8, PY - 1.6, Z1 + 5.6                                          # the upper storey
K.box('wood', -UX, -UY, UX, UY, Z1 + 4.6, Z2 + 2.2)
for k in range(7):
    x = -UX + 2 * UX * (k + 0.5) / 7
    K.opening('lattice', x, -UY, Z2 - 0.2, 1.5, 1.9, 0.0, -1.0, 'rect', 0.25)
    K.opening('lattice', x, UY, Z2 - 0.2, 1.5, 1.9, 0.0, 1.0, 'rect', 0.25)
for y in (-UY + 1.2, 0.0, UY - 1.2):
    K.opening('lattice', -UX, y, Z2 - 0.2, 1.4, 1.9, -1.0, 0.0, 'rect', 0.25)
K.box('red', -UX - 0.2, -UY - 0.2, UX + 0.2, UY + 0.2, Z2 + 2.2, Z2 + 2.6)
K.east_roof('upperRoof', M['tlTile'], 0.0, 0.0, Z2 + 2.6, 2 * UX + 3.6, 2 * UY + 3.4, 2 * UX - 1.0, 3.6, 0.85, ridge_h=0.8, roll_r=0.13, roll_step=0.9,
            ends='chiwen', ends_mat=M['tlRidge'])

# ------------------------------------------------------------------ old trees, people
LEAVES = []
for k, (x, y, h, r) in enumerate(((-21.0, -16.0, 9.0, 4.0), (21.0, -15.0, 9.5, 4.2), (-17.0, 16.0, 10.0, 4.6), (18.0, 16.0, 9.0, 4.2))):
    if PL.r(x, y) + r < PL.reach - 0.6:
        tube(f'trunk{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.4, y, h * 0.45), PL.p(x - 0.3, y + 0.3, h * 0.7)], 0.45 * S)
        for j in range(24):
            a = rng.uniform(0.0, 6.283)
            dd = rng.uniform(0.0, r * 0.85)
            LEAVES.append((PL.p(x + dd * math.cos(a), y + dd * math.sin(a), h * 0.76 + rng.uniform(-1.0, 1.4)).to_tuple(), rng.uniform(1.3, 1.9) * S, 0.8))
blob_cloud('trees', M['leafDark'], LEAVES, subdivisions=3)
K.people([(rng.uniform(-12.0, 12.0), rng.uniform(-20.0, -9.0)) for _ in range(11)] + [(rng.choice((-1, 1)) * rng.uniform(12.0, 19.0), rng.uniform(-4.0, 4.0), ZB + 0.12) for _ in range(4)],
         PL.people_scale(), seed=1428)

K.build({'brick': M['tlBrick'], 'stone': M['tlStone'], 'dark': M['tlBrickDark'], 'gold': M['tlGold'], 'wood': M['tlWood'], 'lattice': M['tlLattice'],
         'red': M['tlRed']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('thang-long')

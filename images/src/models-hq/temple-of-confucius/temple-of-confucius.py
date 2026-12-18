# The Temple of Confucius at Qufu in the high-quality look (hq.py, parts.py), laid out in metres: the Dacheng
# Hall, nine bays wide, its double-eaved hip-and-gable roof of yellow glazed tiles with its tile rolls, ridges,
# dragon finials and red gables, the painted brackets under both eaves, the blue board under the upper eaves;
# the ten stone columns along its front each coiled with a dragon, the plain columns round its sides, the red
# walls and lattice doors; its two tiers of white marble terrace with their balustrades and stairs and the
# carved ramp up the middle; the Apricot Altar's pavilion before it, drawn to one side, with apricot trees in
# blossom; the old cypresses of the courtyard, its paving, and people.
# Run: blender -b --factory-startup -P temple-of-confucius.py -- temple-of-confucius-1024.png 1024 temple-of-confucius.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1724)
PL = Plan(0.037, origin=(0.0, 2.0))
S = PL.S
M['tcMarble'] = material('tcMarble', '#f0ece2', 0.4, vary='#e3ddd0', vary_scale=18, bump=0.06, bump_scale=120, sss=0.03)
M['tcMarbleShade'] = material('tcMarbleShade', '#dcd5c7', 0.45, vary='#cfc8b9', vary_scale=18, bump=0.06, bump_scale=120)
M['tcLacquer'] = material('tcLacquer', '#a3232a', 0.35, vary='#902027', vary_scale=20, coat=0.4)
M['tcDoor'] = material('tcDoor', '#7c1d22', 0.45, vary='#6c191d', vary_scale=20)
M['tcGilt'] = material('tcGilt', '#c79a3a', 0.35, metallic=0.6)
M['tcBlue'] = material('tcBlue', '#1f3f73', 0.4)
M['tcDougong'] = striped('tcDougong', ['#1e6f90', '#2f8a58', '#e2b33d', '#1e6f90', '#3a5fa8', '#2f8a58'], 'Z', 140.0, rough=0.45)
M['tcTile'] = banded(material('tcTile', '#e0a821', 0.25, vary='#d29a1a', vary_scale=10, coat=0.6), 'Z', 140.0, strength=0.45)
M['tcColumn'] = cavity(material('tcColumn', '#cbc4b4', 0.7, vary='#bcb5a5', vary_scale=14, bump=0.2, bump_scale=200), 0.03, 0.45)
M['tcDragon'] = cavity(material('tcDragon', '#b9b1a0', 0.6, vary='#a9a190', vary_scale=14, bump=0.35, bump_scale=260), 0.03, 0.4)
M['tcPaving'] = masonry('tcPaving', '#b2aca2', '#8d877e', scale=70, rough=0.85, vary='#a59f95')
M['tcCypress'] = material('tcCypress', '#33583a', 0.85, vary='#2a4b30', vary_scale=14, bump=0.4, bump_scale=90)
M['tcBark'] = material('tcBark', '#6e5a48', 0.85, vary='#5a4939', vary_scale=30, bump=0.4, bump_scale=120)
M['tcBlossom'] = material('tcBlossom', '#f3d3d8', 0.7, vary='#ecc0c8', vary_scale=14, bump=0.3, bump_scale=120)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def balustrade(x0, y0, x1, y1, z, gaps=(), step=1.8):
    """A white marble balustrade from (x0, y0) to (x1, y1) on a terrace at z: posts with round heads and the
    panels between them, broken where the stairs come up (gaps: (from, to) along it in metres)."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    n = max(1, int(L / step))
    for k in range(n + 1):
        s = L * k / n
        if any(a - 0.2 <= s <= b + 0.2 for a, b in gaps):
            continue
        x, y = x0 + ux * s, y0 + uy * s
        K.box('marble', x - 0.18, y - 0.18, x + 0.18, y + 0.18, z - 0.05, z + 1.1)
        K.blob('marble', x, y, z + 1.22, 0.2, 1.1)
        if k < n:
            s2 = s + L / n / 2
            if any(a <= s2 <= b for a, b in gaps):
                continue
            xm, ym = x0 + ux * s2, y0 + uy * s2
            hl = L / n / 2 - 0.24
            K.box('marbleShade', xm - abs(ux) * hl - abs(uy) * 0.07, ym - abs(uy) * hl - abs(ux) * 0.07, xm + abs(ux) * hl + abs(uy) * 0.07,
                  ym + abs(uy) * hl + abs(ux) * 0.07, z + 0.1, z + 0.85)


def stair(cx, yt, yb, zt, zb, half, ramp=0.0, n=8):
    """Stairs down the front of a terrace from yt (top) to yb at x = cx +- half, with a carved ramp up the middle."""
    for j in range(n):
        y0, y1 = yt - (yt - yb) * (j + 1) / n, yt - (yt - yb) * j / n
        zt_j = zt - (zt - zb) * (j + 1) / n
        for (a, b) in (((cx - half, cx - ramp), (cx + ramp, cx + half)) if ramp else ((cx - half, cx + half),)):
            K.box('marble', a, y0, b, y1 + 0.3, zb - 0.2, zt_j + (zt - zb) / n)
    if ramp:
        c = math.hypot(yt - yb, zt - zb)
        m = Matrix.Translation(PL.p(cx, (yt + yb) / 2, (zt + zb) / 2 + 0.05)) @ Matrix.Rotation(-math.atan2(zt - zb, yt - yb), 4, 'X')
        box_m(f'ramp{yt}', M['tcMarbleShade'], m, (2 * ramp * S, c * S, 0.5 * S))
    for sx in (-1, 1):                                                                                # the stair's side walls
        K.prism_y('marble', yb, yt + 0.3, [(cx + sx * half, zb - 0.2), (cx + sx * (half + 0.5), zb - 0.2), (cx + sx * (half + 0.5), zt + 0.2), (cx + sx * half, zt + 0.2)])


# ------------------------------------------------------------------ the courtyard and the two tiers of terrace
slab('courtyard', M['tcPaving'], [PL.xy(x, y) for x, y in ((-42.0, -40.0), (42.0, -40.0), (42.0, 44.0), (-42.0, 44.0))], G - 0.003, G + 0.0006,
     margin=0.006, ground=False)
HX, HY, W, D = 0.0, 8.0, 44.0, 24.0
T1, T2, T3 = 1.4, 2.8, 3.4                                                                         # the two tiers' tops, the hall's plinth
K.box('marble', -30.0, -16.0, 30.0, 25.0, -0.2, T1)
K.band('marbleShade', [(-30.0, -16.0), (30.0, -16.0), (30.0, 25.0), (-30.0, 25.0)], T1 - 0.35, T1 - 0.05, 0.2)
K.box('marble', -27.0, -9.0, 27.0, 23.0, T1 - 0.05, T2)
K.band('marbleShade', [(-27.0, -9.0), (27.0, -9.0), (27.0, 23.0), (-27.0, 23.0)], T2 - 0.35, T2 - 0.05, 0.2)
K.box('marbleShade', -23.5, -5.5, 23.5, 21.5, T2 - 0.05, T3)
balustrade(-29.6, -15.6, -7.6, -15.6, T1)
balustrade(7.6, -15.6, 29.6, -15.6, T1)
balustrade(-29.6, -15.6, -29.6, 24.6, T1)
balustrade(29.6, -15.6, 29.6, 24.6, T1)
balustrade(-26.6, -8.6, -6.6, -8.6, T2)
balustrade(6.6, -8.6, 26.6, -8.6, T2)
balustrade(-26.6, -8.6, -26.6, 22.6, T2)
balustrade(26.6, -8.6, 26.6, 22.6, T2)
stair(0.0, -16.0, -20.5, T1, 0.0, 7.0, ramp=2.0)
stair(0.0, -9.0, -13.0, T2, T1, 6.0, ramp=2.0)

# ------------------------------------------------------------------ the hall: columns, the dragons on the front ones, walls and doors
Z1, Z2 = T3 + 7.2, T3 + 8.8                                                                         # the columns' tops, the brackets' top
FY, BY = HY - D / 2, HY + D / 2                                                                    # the front and back column lines
WY = FY + W / 9                                                                                    # the door wall, a bay inside the front columns
K.box('lacquer', -W / 2, WY, W / 2, BY, T3 - 0.05, Z1)
for i in range(9):                                                                                 # the lattice doors of the front wall
    x = -W / 2 + W * (i + 0.5) / 9
    K.opening('door', x, WY, T3 + 0.3, W / 9 - 1.2, Z1 - T3 - 1.6, 0.0, -1.0, 'rect', 0.25)
    for j in range(1, 6):
        K.opening('gilt', x - (W / 9 - 1.2) / 2 + (W / 9 - 1.2) * j / 6, WY, T3 + 2.2, 0.08, Z1 - T3 - 3.6, 0.0, -1.0, 'rect', 0.32)
    for j in range(4):
        K.opening('gilt', x, WY, T3 + 2.2 + (Z1 - T3 - 3.6) * j / 3, W / 9 - 1.2, 0.08, 0.0, -1.0, 'rect', 0.32)
    K.opening('gilt', x, WY, T3 + 1.2, W / 9 - 1.2, 0.12, 0.0, -1.0, 'rect', 0.32)
K.box('marbleShade', -W / 2 - 0.6, FY - 0.6, W / 2 + 0.6, WY, T3 - 0.05, T3 + 0.12)                 # the porch's floor
for i in range(10):                                                                                # the ten dragon columns along the front
    x = -W / 2 + W * i / 9
    cylinder(f'dragonCol{i}', M['tcColumn'], 0.42 * S, (Z1 - T3) * S, PL.p(x, FY, T3), segs=16)
    lathe(f'dragonColBase{i}', M['tcMarbleShade'], [(0.75 * S, 0.0), (0.75 * S, 0.3 * S), (0.5 * S, 0.6 * S), (0.0, 0.62 * S)], PL.p(x, FY, T3 + 0.1), segs=16)
    pts = [PL.p(x + 0.58 * math.cos(a), FY + 0.58 * math.sin(a), T3 + 0.9 + (Z1 - T3 - 1.8) * a / (5 * math.pi)) for a in
           (5 * math.pi * k / 40 for k in range(41))]
    tube(f'dragon{i}', M['tcDragon'], pts, 0.24 * S)
    K.blob('dragon', x + 0.5 * math.cos(5 * math.pi), FY + 0.5 * math.sin(5 * math.pi) - 0.3, Z1 - 0.8, 0.45, 0.8)
    for c in range(4):                                                                             # the clouds carved round it
        a = c * 1.9 + i
        K.blob('dragon', x + 0.52 * math.cos(a), FY + 0.52 * math.sin(a), T3 + 1.4 + c * 1.4, 0.26, 0.7)
for (x, y) in [(x, BY) for x in (-W / 2 + W * i / 9 for i in range(10))] + [(sx * W / 2, FY + D * j / 5) for sx in (-1, 1) for j in range(1, 5)]:
    cylinder(f'col{x:.1f}{y:.1f}', M['tcColumn'], 0.42 * S, (Z1 - T3) * S, PL.p(x, y, T3), segs=8)
K.band('lacquer', [(-W / 2 - 0.4, FY - 0.4), (W / 2 + 0.4, FY - 0.4), (W / 2 + 0.4, BY + 0.4), (-W / 2 - 0.4, BY + 0.4)], Z1 - 0.7, Z1, 0.15)
K.box('dougong', -W / 2 - 0.9, FY - 0.9, W / 2 + 0.9, BY + 0.9, Z1 - 0.05, Z2)
K.east_roof('lowerRoof', M['tcTile'], HX, HY, Z2 + 0.1, W + 10.0, D + 10.0, W - D, 3.2, 1.3, ridge_h=0.6)
# the upper storey set in a bay, its board, brackets and the hip-and-gable roof
UW, UD = W - 2 * W / 9, D - 2 * D / 5
Z3 = Z2 + 4.6
K.box('lacquer', -UW / 2, HY - UD / 2, UW / 2, HY + UD / 2, Z2 + 0.5, Z3)
for i in range(8):                                                                                 # its lattice windows
    x = -UW / 2 + UW * (i + 0.5) / 8
    K.opening('door', x, HY - UD / 2, Z3 - 2.4, UW / 8 - 1.4, 1.6, 0.0, -1.0, 'rect', 0.2)
K.box('blue', -1.3, HY - UD / 2 - 0.55, 1.3, HY - UD / 2 - 0.05, Z2 + 1.3, Z3 - 0.2)              # the board, Dacheng Hall, blue and gold
K.box('gilt', -1.5, HY - UD / 2 - 0.45, 1.5, HY - UD / 2 - 0.02, Z2 + 1.1, Z3)
K.box('dougong', -UW / 2 - 0.8, HY - UD / 2 - 0.8, UW / 2 + 0.8, HY + UD / 2 + 0.8, Z3 - 0.05, Z3 + 1.4)
K.east_roof('upperRoof', M['tcTile'], HX, HY, Z3 + 1.5, UW + 9.0, UD + 9.0, UW + 9.0 - UD - 9.0, 6.8, 1.5, ridge_h=1.5, ends='chiwen',
            gable=0.5, gable_mat=M['tcLacquer'])

# ------------------------------------------------------------------ the Apricot Altar's pavilion and its apricot trees
AX, AY = -12.0, -26.0
K.box('marble', AX - 5.2, AY - 5.2, AX + 5.2, AY + 5.2, -0.2, 1.0)
for j in range(3):
    K.box('marble', AX - 2.0, AY - 5.2 - (j + 1) * 0.4, AX + 2.0, AY - 5.2 - j * 0.4, -0.2, 1.0 - (j + 1) * 0.3)
for i in range(4):
    for j in range(4):
        if 0 < i < 3 and 0 < j < 3:
            continue
        cylinder(f'altarCol{i}{j}', M['tcLacquer'], 0.3 * S, 4.6 * S, PL.p(AX - 4.2 + 2.8 * i, AY - 4.2 + 2.8 * j, 1.0), segs=12)
K.box('dougong', AX - 4.7, AY - 4.7, AX + 4.7, AY + 4.7, 5.55, 6.4)
K.east_roof('altarLower', M['tcTile'], AX, AY, 6.5, 12.0, 12.0, 0.0, 2.4, 0.9, ridge_h=0.5, roll_step=1.2)
K.box('lacquer', AX - 2.9, AY - 2.9, AX + 2.9, AY + 2.9, 7.0, 9.2)
K.box('dougong', AX - 3.3, AY - 3.3, AX + 3.3, AY + 3.3, 9.15, 9.8)
K.east_roof('altarUpper', M['tcTile'], AX, AY, 9.9, 9.0, 9.0, 0.0, 3.6, 1.0, ridge_h=0.7, gable=0.5, gable_mat=M['tcLacquer'], roll_step=1.2)
BLOSSOM = []
for k, (x, y) in enumerate(((AX - 9.5, AY + 3.0), (AX + 9.0, AY + 1.0), (AX + 6.5, AY - 9.0))):
    if PL.r(x, y) + 3.0 < PL.reach - 0.6:
        tube(f'apricotTrunk{k}', M['tcBark'], [PL.p(x, y, 0.0), PL.p(x + 0.3, y, 2.0), PL.p(x - 0.2, y + 0.3, 3.4)], 0.22 * S)
        for j in range(8):
            a = j * 2.3
            BLOSSOM.append((PL.p(x + 1.6 * math.cos(a) * rng.uniform(0.3, 1.0), y + 1.6 * math.sin(a) * rng.uniform(0.3, 1.0), 3.6 + rng.uniform(0.0, 1.3)).to_tuple(),
                            rng.uniform(0.9, 1.3) * S, 0.75))
blob_cloud('blossom', M['tcBlossom'], BLOSSOM, subdivisions=3)

# ------------------------------------------------------------------ the old cypresses, people
CROWNS = []
for k, (x, y) in enumerate(((-34.0, -8.0), (-34.0, 6.0), (-33.0, 20.0), (33.0, -12.0), (25.0, -24.0), (34.0, 2.0))):
    if PL.r(x, y) + 3.0 < PL.reach - 0.5:
        h = rng.uniform(13.0, 16.0)
        lean = rng.uniform(-1.2, 1.2)
        tube(f'cypressTrunk{k}', M['tcBark'], [PL.p(x, y, 0.0), PL.p(x + lean * 0.4, y + 0.3, h * 0.35), PL.p(x + lean, y - 0.2, h * 0.7)], 0.55 * S)
        for j in range(26):                                                                       # its crown in many small clumps
            f = rng.uniform(0.35, 0.95)
            spread = 2.6 - 1.6 * (f - 0.35)
            a = rng.uniform(0.0, 6.283)
            d = spread * rng.uniform(0.2, 1.0)
            CROWNS.append((PL.p(x + lean * f + d * math.cos(a), y + d * math.sin(a), h * f + 1.0).to_tuple(), rng.uniform(1.0, 1.5) * S, 0.75))
blob_cloud('cypresses', M['tcCypress'], CROWNS, subdivisions=3)
K.people([(rng.uniform(-5.0, 6.0), rng.uniform(-26.0, -21.0)) for _ in range(4)] + [(rng.uniform(-12.0, 12.0), rng.uniform(-14.0, -11.0)) for _ in range(3)],
         PL.people_scale(), seed=1724)

K.build({'marble': M['tcMarble'], 'marbleShade': M['tcMarbleShade'], 'lacquer': M['tcLacquer'], 'door': M['tcDoor'], 'gilt': M['tcGilt'],
         'blue': M['tcBlue'], 'dougong': M['tcDougong'], 'dragon': M['tcDragon']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('temple-of-confucius')

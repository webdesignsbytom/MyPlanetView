# The amphitheatre of Tarraco in the high-quality look (hq.py, parts.py), laid out in metres: the
# amphitheatre of the 2nd century by the sea, its ellipse of tiers rising on the north side where they were
# cut into the rock, worn down to a few rows on the seaward side, its outer wall standing on the north, the
# gates at the ends of its long axis and the podium wall round the arena; in the arena the cross-shaped
# pits, the low walls of the Visigothic basilica and the roofless Romanesque church of Santa Maria del
# Miracle with its apse, door and windows; all in golden limestone; the promenade and its palms, the
# beach, the sea and people.
# Run: blender -b --factory-startup -P tarraco.py -- tarraco-1024.png 1024 tarraco.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1135)
PL = Plan(0.0345, origin=(0.0, -5.0))
S = PL.S
M['tcStone'] = cavity(ashlar('tcStone', '#cfb58a', '#bba077', '#c5aa7f', 0.6, 0.27, S), 0.02, 0.45)
M['tcWorn'] = cavity(material('tcWorn', '#c9ae84', 0.9, vary='#b79c73', vary_scale=20, bump=0.35, bump_scale=120), 0.02, 0.45)
M['tcSand'] = material('tcSand', '#dcc79e', 0.95, vary='#d2bc92', vary_scale=40, bump=0.1, bump_scale=300)
M['tcBeach'] = material('tcBeach', '#e6d6b0', 0.95, vary='#ddcca5', vary_scale=40, bump=0.1, bump_scale=300)
M['tcPaving'] = masonry('tcPaving', '#d3c7b1', '#b2a690', scale=170.0, vary='#c9bca5')
BEFORE = set(bpy.data.objects)
K = Kit(PL)

AA, AB, OA, OB = 20.0, 12.5, 36.0, 28.0                                                         # the arena's and the outer ellipse's half axes
ROWS, PODIUM, RISE = 12, 3.0, 0.56
N = 80


def at(t, th):
    return ((AA + (OA - AA) * t) * math.cos(th), (AB + (OB - AB) * t) * math.sin(th))


# ------------------------------------------------------------------ the tiers, worn on the seaward side
for j in range(N):
    th0, th1 = 2 * math.pi * j / N, 2 * math.pi * (j + 1) / N
    thm = (th0 + th1) / 2
    if abs(math.sin(thm)) < 0.1:                                                                  # the gates at the ends of the long axis
        continue
    if math.sin(thm) > 0:
        rows = ROWS
    else:
        rows = 3 + int(3 * abs(math.cos(thm))) + rng.choice((0, 0, 1))
    for k in range(rows):
        t0, t1 = k / ROWS, (k + 1) / ROWS
        K.solid('worn' if k % 2 else 'stone', [at(t0, th0), at(t0, th1), at(t1, th1), at(t1, th0)], -0.2, PODIUM + RISE * (k + 1))
    if math.sin(thm) > 0.25:                                                                      # the outer wall where it stands
        K.solid('stone', [at(1.0, th0), at(1.0, th1), at(1.035, th1), at(1.035, th0)], -0.2, PODIUM + RISE * ROWS + 1.6)
        if j % 2 == 0:
            ox, oy = at(1.035, thm)
            nx, ny = math.cos(thm) / OA, math.sin(thm) / OB
            nl = math.hypot(nx, ny)
            K.opening('dark', ox, oy, 2.0, 1.8, 3.6, nx / nl, ny / nl, 'round', 0.6)
for j in range(N):                                                                                 # the podium wall round the arena
    th0, th1 = 2 * math.pi * j / N, 2 * math.pi * (j + 1) / N
    if abs(math.sin((th0 + th1) / 2)) < 0.1:
        continue
    K.solid('stone', [at(-0.012, th0), at(-0.012, th1), at(0.0, th1), at(0.0, th0)], -0.2, PODIUM + 0.25)
for sx in (-1, 1):                                                                                 # the gates' vaults
    gx = sx * (AA + (OA - AA) * 0.5)
    for sy in (-1, 1):
        K.box('stone', gx - 8.0, sy * 3.4 - 0.9, gx + 8.0, sy * 3.4 + 0.9, -0.2, 5.4)
    K.box('stone', gx - 8.0, -4.3, gx + 8.0, 4.3, 5.4, 6.4)
    K.opening('dark', gx - sx * 8.0, 0.0, 0.0, 4.6, 5.0, float(-sx), 0.0, 'round', 0.6)
    K.opening('dark', gx + sx * 8.0, 0.0, 0.0, 4.6, 5.0, float(sx), 0.0, 'round', 0.6)

# ------------------------------------------------------------------ the arena: its pits, the basilica's walls and the church
slab('arena', M['tcSand'], [PL.xy(*at(-0.012, 2 * math.pi * j / 64)) for j in range(64)], G - 0.003, G, margin=0.005)
for x0, y0, x1, y1 in ((-18.0, -1.0, -4.0, 1.0), (-11.0, -10.5, -9.0, 10.5)):                   # the cross-shaped pits
    K.box('dark', x0, y0, x1, y1, -0.2, 0.05)
    K.band('worn', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.2, 0.5, 0.45)
BX0, BY0, BX1, BY1 = -2.0, -6.5, 16.5, 7.5                                                        # the Visigothic basilica's low walls
for x0, y0, x1, y1 in ((BX0, BY0, BX1, BY0 + 0.7), (BX0, BY1 - 0.7, BX1, BY1), (BX0, BY0, BX0 + 0.7, BY1), (BX1 - 0.7, BY0, BX1, BY1),
                       (BX0, -2.2, BX1 - 4.0, -1.6), (BX0, 2.6, BX1 - 4.0, 3.2)):
    K.box('worn', x0, y0, x1, y1, -0.2, 0.7)
CX0, CY0, CX1, CY1, CH = 1.5, -3.6, 13.0, 4.6, 6.4                                                # the Romanesque church
for x0, y0, x1, y1 in ((CX0, CY0, CX1, CY0 + 0.9), (CX0, CY1 - 0.9, CX1, CY1), (CX0, CY0, CX0 + 0.9, CY1)):
    K.box('stone', x0, y0, x1, y1, -0.2, CH)
K.portal(CX0, 0.5, 0.0, 1.8, 3.6, -1.0, 0.0, orders=2, shape='round', frame='worn', inner='dark', step=0.3)
K.prism_y('stone', CY0, CY1, [(CX0 - 0.2, CH), (CX0 + 0.9, CH), (CX0 + 0.9, CH + 2.6)])
for x in (5.0, 9.0):
    K.opening('dark', x, CY0, 3.2, 0.7, 1.8, 0.0, -1.0, 'round', 0.95)
    K.opening('dark', x, CY1, 3.2, 0.7, 1.8, 0.0, 1.0, 'round', 0.95)
apse = [(CX1 + 4.1 * math.cos(a), 0.5 + 4.1 * math.sin(a)) for a in [math.pi / 2 - math.pi * k / 10 for k in range(11)]]
inner = [(CX1 + 3.2 * math.cos(a), 0.5 + 3.2 * math.sin(a)) for a in [math.pi / 2 - math.pi * k / 10 for k in range(11)]]
for k in range(10):
    K.solid('stone', [apse[k], apse[k + 1], inner[k + 1], inner[k]], -0.2, CH - 0.8 - (0.0 if k in (3, 4, 5, 6) else 0.6 * abs(k - 5) / 5))
K.opening('dark', CX1 + 4.1, 0.5, 2.6, 0.6, 1.6, 1.0, 0.0, 'round', 0.95)

# ------------------------------------------------------------------ the promenade, the beach, the sea, palms and people
SEA, BEACH = -38.0, -33.0
slab('sea', M['water'], [PL.xy(x, y) for x, y in ((-60.0, -80.0), (60.0, -80.0), (60.0, SEA), (-60.0, SEA))], G - 0.003, G, margin=0.005)
slab('beach', M['tcBeach'], [PL.xy(x, y) for x, y in ((-60.0, SEA), (60.0, SEA), (60.0, BEACH), (-60.0, BEACH))], G - 0.003, G, margin=0.005)
slab('promenade', M['tcPaving'], [PL.xy(x, y) for x, y in ((-60.0, BEACH), (60.0, BEACH), (60.0, BEACH + 4.0), (-60.0, BEACH + 4.0))], G - 0.003, G, margin=0.005)
for x in range(-36, 40, 8):
    if PL.r(x, BEACH + 2.0) < PL.reach - 3.0:
        K.palm(float(x), BEACH + 2.0, 8.0 + rng.uniform(-1.0, 1.0), name=f'palm{x}')
K.people([(rng.uniform(-30.0, 30.0), rng.uniform(BEACH + 0.5, BEACH + 3.5)) for _ in range(12)] + [(rng.uniform(-14.0, -2.0), rng.uniform(-8.0, 8.0)) for _ in range(5)],
         PL.people_scale(), seed=1135)

K.build({'stone': M['tcStone'], 'worn': M['tcWorn'], 'dark': M['shadow'], 'iron': M['iron'], 'door': M['door'],
         'lampGlass': M['white'], 'palm': M['leaf'], 'trunk': M['trunk']})

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('tarraco')

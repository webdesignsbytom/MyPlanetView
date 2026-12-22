# The painted churches of the Troodos, Cyprus, in the high-quality look (hq.py, parts.py), laid out in metres:
# one of the mountain churches standing for the group, drawn after Panagia Phorbiotissa at Asinou. Its
# low walls of brown rubble stone with dressed quoins and buttresses, the naos and the wider narthex at its west end, the apse at the east;
# over all of it the steep protective timber roof of flat clay tiles laid in courses, rafters' ends under
# its eaves, which come down low over the
# walls and its gable ends boarded in timber; the arched west door, the little window over it; the
# clearing in the pine woods it stands in, the flagged forecourt and the earth path to its door, the bell
# on its timber frame, pines and plane trees, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P troodos.py -- troodos-1024.png 1024 troodos.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5302)
PL = Plan(0.096, origin=(0.0, 1.5))
S = PL.S
M['trStone'] = cavity(rubble('trStone', '#a48d6e', '#7a6852', 0.55, 0.32, S, vary='#94806a'), 0.03, 0.45)
M['trDressed'] = cavity(material('trDressed', '#c2ad8a', 0.85, vary='#b39f7d', vary_scale=30, bump=0.3, bump_scale=300), 0.02, 0.5)
M['trTile'] = cavity(material('trTile', '#9a5638', 0.8, vary='#8a4b30', vary_scale=14, bump=0.25, bump_scale=200), 0.02, 0.5)
M['trWood'] = banded(material('trWood', '#6f4e33', 0.8, vary='#62442c', vary_scale=30, bump=0.2, bump_scale=200), 'X', 0.314 / (0.22 * S), strength=0.3)
M['trGrass'] = material('trGrass', '#8fa95a', 0.9, vary='#809b4e', vary_scale=6, bump=0.3, bump_scale=400)
M['trEarth'] = material('trEarth', '#b59d76', 0.92, vary='#a68e68', vary_scale=30, bump=0.4, bump_scale=300)
M['trNeedles'] = material('trNeedles', '#a08f62', 0.95, vary='#8f8055', vary_scale=10, bump=0.4, bump_scale=300)
M['trBoards'] = cavity(banded(material('trBoards', '#6f4e33', 0.8, vary='#62442c', vary_scale=30, bump=0.2, bump_scale=200), 'Y', 0.314 / (0.25 * S), strength=0.35), 0.02, 0.5)
M['trFlags'] = ashlar('trFlags', '#bfae90', '#8f8068', '#b3a284', 0.7, 0.5, S)
M['trBronze'] = material('trBronze', '#6b5a3a', 0.4, metallic=0.7)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def g(x, y):
    """Metres: the clearing level round the church, the wooded slope rising behind and to the right."""
    return 0.3 + 1.6 * smooth((y - 7.0) / 10.0) + 0.8 * smooth((x - 9.0) / 8.0) * smooth((y + 4.0) / 10.0)


def H(x, y):
    return g(x / S + PL.ox, y / S + PL.oy) * S


def on_path(x, y):
    return abs(x + 12.0 + 0.25 * y) < 1.1 + 0.03 * max(0.0, -y) and y < 0.5


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if -13.6 < mx < -9.5 and abs(my) < 2.4:
        return 3                                    # the flagged forecourt before the west door
    if on_path(mx, my) and mx < -9.5:
        return 1
    return 2 if my > 9.0 else 0


land = ground_tile(H, [M['trGrass'], M['trEarth'], M['trNeedles'], M['trFlags']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
Z0 = 0.3

# ------------------------------------------------------------------ the walls: narthex, naos, apse
NX0, NX1, NW, NZW = -9.5, -4.0, 4.0, 3.0           # the narthex
AX1, AW, AZW = 7.0, 3.0, 3.4                       # the naos
K.box('stone', NX0, -NW, NX1, NW, Z0 - 0.4, Z0 + NZW)
K.box('stone', NX1, -AW, AX1, AW, Z0 - 0.4, Z0 + AZW)
K.apse(AX1, 0.0, 2.1, 2.9, 1.3, 0.0, wall='stone', roof='tile', trim='dressed', recess='shade', sides=0, windows=(0.0,), plinth=0.4)

# ------------------------------------------------------------------ the steep roofs, eaves low over the walls, the gables boarded in timber
def roof(x0, x1, w, zw, ridge, over, eave_out):
    slope = (ridge - zw) / w
    we = w + eave_out
    ze = zw - eave_out * slope
    K.prism_x('tile', x0 - over, x1 + over, coursed_profile(-we, we, Z0 + ze, 0.0, Z0 + ridge, 14, lip=0.1))
    K.prism_x('tile', x0 - over, x1 + over, [(-0.24, Z0 + ridge - 0.1), (0.24, Z0 + ridge - 0.1), (0.2, Z0 + ridge + 0.18), (0.0, Z0 + ridge + 0.3),
                                              (-0.2, Z0 + ridge + 0.18)])                  # the ridge's tiles
    for k in range(int((x1 - x0 + 2 * over) / 0.8)):                                        # the rafters' ends under the eaves
        x = x0 - over + 0.4 + 0.8 * k
        for s in (-1.0, 1.0):
            ya, yb = sorted((s * w, s * (we - 0.12)))
            K.box('wood', x - 0.07, ya, x + 0.07, yb, Z0 + ze - 0.2, Z0 + ze)
    return ze


ZE_A = roof(NX1 - 0.3, AX1, AW, AZW, 8.7, 0.6, 1.0)
ZE_N = roof(NX0, NX1, NW, NZW, 8.1, 0.6, 1.0)
for x, we, ze, ridge, sgn in ((NX0 - 0.6, NW + 1.0, ZE_N, 8.1, -1.0), (AX1 + 0.6, AW + 1.0, ZE_A, 8.7, 1.0)):   # the gable ends' vertical boards
    xa, xb = sorted((x + sgn * 0.08, x - sgn * 0.04))
    K.prism_x('boards', xa, xb, [(-we + 0.35, Z0 + ze + 0.12), (we - 0.35, Z0 + ze + 0.12), (0.0, Z0 + ridge - 0.4)])
# where the naos roof rises over the narthex's, its gable boarded too
K.prism_x('wood', NX1 - 0.32, NX1 - 0.2, [(-AW - 0.2, Z0 + 7.0), (AW + 0.2, Z0 + 7.0), (0.0, Z0 + 8.65)])

# ------------------------------------------------------------------ dressed quoins at the corners, buttresses along the naos
def quoins(x, y, sx, sy, top):
    """Dressed stones up a corner at (x, y), its walls running back from it along -sx and -sy, laid long and short in turn."""
    z, k = Z0 - 0.3, 0
    while z < top - 0.1:
        a, b = (0.9, 0.45) if k % 2 == 0 else (0.45, 0.9)
        K.box('dressed', min(x - sx * a, x + sx * 0.03), min(y - sy * b, y + sy * 0.03), max(x - sx * a, x + sx * 0.03), max(y - sy * b, y + sy * 0.03),
              z, min(z + 0.42, top))
        z, k = z + 0.42, k + 1


for sy in (-1.0, 1.0):
    quoins(NX0, sy * NW, -1.0, sy, Z0 + ZE_N)
    quoins(NX1, sy * NW, 1.0, sy, Z0 + ZE_N)
    quoins(AX1, sy * AW, 1.0, sy, Z0 + ZE_A)
for x in (-1.5, 3.0):
    K.buttress(x, -AW, 0.0, -1.0, 0.9, 0.8, Z0 + ZE_A - 0.1, steps=1, role='stone', z0=Z0 - 0.3)

# ------------------------------------------------------------------ the west door and window, a side door under the eaves
K.opening('dressed', NX0, 0.0, Z0 - 0.05, 1.9, 2.9, -1.0, 0.0, 'round', 0.26)
K.opening('door', NX0, 0.0, Z0, 1.3, 2.4, -1.0, 0.0, 'round', 0.32)
K.opening('dressed', NX0, 0.0, Z0 + 4.3, 0.75, 1.15, -1.0, 0.0, 'round', 0.3)
K.opening('shade', NX0, 0.0, Z0 + 4.4, 0.45, 0.9, -1.0, 0.0, 'round', 0.36)
for x in (-7.8, -5.6):
    K.box('dressed', x - 0.25, -NW - 0.25, x + 0.25, -NW + 0.1, Z0 - 0.2, Z0 + 0.35)
K.opening('door', -6.7, -NW, Z0, 1.1, 1.75, 0.0, -1.0, 'rect', 0.3)
K.box('dressed', NX0 - 1.4, -1.3, NX0, 1.3, Z0 - 0.3, Z0 + 0.12)

# ------------------------------------------------------------------ the woods round the clearing, a plane tree, people
PINES = [(-5.0, 12.0), (3.0, 12.5), (9.5, 9.5), (12.0, 2.5)]
for k, (x, y) in enumerate(PINES):
    if PL.r(x, y) < PL.reach - 2.0:
        bx, by = PL.xy(x, y)
        h = rng.uniform(8.5, 10.5)
        fir(f'pine{k}', bx, by, h=h * S, r=h * 0.26 * S, z=G + (g(x, y) - 0.2) * S)
BX, BY = 10.0, -5.5                                   # the bell on its timber frame beside the church
for u in (-0.9, 0.9):
    K.box('wood', BX + u - 0.12, BY - 0.12, BX + u + 0.12, BY + 0.12, Z0 - 0.2, Z0 + 3.4)
K.box('wood', BX - 1.2, BY - 0.12, BX + 1.2, BY + 0.12, Z0 + 3.4, Z0 + 3.65)
K.prism_x('tile', BX - 1.4, BX + 1.4, coursed_profile(BY - 0.8, BY + 0.8, Z0 + 3.6, BY, Z0 + 4.4, 3, lip=0.06))
lathe('bell', M['trBronze'], [(0.0, 0.0), (0.42 * S, 0.0), (0.38 * S, 0.12 * S), (0.26 * S, 0.5 * S), (0.2 * S, 0.75 * S), (0.0, 0.8 * S)], PL.p(BX, BY, Z0 + 2.55),
      segs=24, smooth=True)
for k, (x, y) in enumerate(((-11.5, 5.5), (-1.0, 13.0))):
    if PL.r(x, y) < PL.reach - 3.0:
        bx, by = PL.xy(x, y)
        tree(f'plane{k}', bx, by, h=7.5 * S, r=3.0 * S, z=G + (g(x, y) - 0.2) * S)
K.people([(rng.uniform(-14.0, -11.0), rng.uniform(-8.0, -2.0), Z0) for _ in range(3)] + [(rng.uniform(-3.0, 4.0), rng.uniform(-9.0, -6.0), Z0) for _ in range(2)],
         PL.people_scale(), seed=5302)

K.build({'stone': M['trStone'], 'dressed': M['trDressed'], 'tile': M['trTile'], 'wood': M['trWood'], 'boards': M['trBoards'], 'door': M['door'], 'shade': M['shadow'],
         'dark': M['shadow'], 'glass': M['shadow'], 'trim': M['trDressed'], 'recess': M['shadow']})

R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('troodos')

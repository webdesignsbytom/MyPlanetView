# The painted churches of the Troodos, Cyprus, in the high-quality look (hq.py, parts.py), laid out in metres:
# one of the mountain churches standing for the group, drawn after Panagia Phorbiotissa at Asinou. Its
# low walls of brown rubble stone, the naos and the wider narthex at its west end, the apse at the east;
# over all of it the steep protective timber roof of flat clay tiles, its eaves coming down low over the
# walls and its gable ends boarded in timber; the arched west door, the little window over it; the
# clearing in the pine woods it stands in, the earth path to its door, pines and a plane tree, people.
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
M['trStone'] = masonry('trStone', '#a48d6e', '#7a6852', scale=70, rough=0.9, vary='#94806a')
M['trDressed'] = material('trDressed', '#c2ad8a', 0.85, vary='#b39f7d', vary_scale=30, bump=0.3, bump_scale=300)
M['trTile'] = banded(material('trTile', '#9a5638', 0.8, vary='#8a4b30', vary_scale=14, bump=0.25, bump_scale=200), 'Z', 1.0 / (0.45 * S), strength=0.6)
M['trWood'] = banded(material('trWood', '#6f4e33', 0.8, vary='#62442c', vary_scale=30, bump=0.2, bump_scale=200), 'X', 1.0 / (0.22 * S), strength=0.3)
M['trGrass'] = material('trGrass', '#8fa95a', 0.9, vary='#809b4e', vary_scale=6, bump=0.3, bump_scale=400)
M['trEarth'] = material('trEarth', '#b59d76', 0.92, vary='#a68e68', vary_scale=30, bump=0.4, bump_scale=300)
M['trNeedles'] = material('trNeedles', '#a08f62', 0.95, vary='#8f8055', vary_scale=10, bump=0.4, bump_scale=300)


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
    if on_path(mx, my) and mx < -9.5:
        return 1
    return 2 if my > 9.0 else 0


land = ground_tile(H, [M['trGrass'], M['trEarth'], M['trNeedles']], pick, rings=320, segs=900)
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
    K.prism_x('tile', x0 - over, x1 + over, [(-we, Z0 + ze), (0.0, Z0 + ridge), (we, Z0 + ze),
                                              (we, Z0 + ze + 0.28), (0.0, Z0 + ridge + 0.38), (-we, Z0 + ze + 0.28)])
    K.prism_x('wood', x0 - over, x1 + over, [(-0.12, Z0 + ridge + 0.3), (0.12, Z0 + ridge + 0.3), (0.12, Z0 + ridge + 0.55), (-0.12, Z0 + ridge + 0.55)])
    return slope


roof(NX1 - 0.3, AX1, AW, AZW, 8.7, 0.6, 1.0)
roof(NX0, NX1, NW, NZW, 8.1, 0.6, 1.0)
for x, w, zw, ridge in ((NX0, NW, NZW, 8.1), (AX1, AW, AZW, 8.7)):
    sgn = -1.0 if x < 0 else 1.0
    K.prism_x('wood', x - 0.12 if sgn < 0 else x - 0.05, x + 0.05 if sgn < 0 else x + 0.12,
              [(-w, Z0 + zw - 0.02), (w, Z0 + zw - 0.02), (0.0, Z0 + ridge - 0.05)])
# where the naos roof rises over the narthex's, its gable boarded too
K.prism_x('wood', NX1 - 0.32, NX1 - 0.2, [(-AW - 0.2, Z0 + 7.0), (AW + 0.2, Z0 + 7.0), (0.0, Z0 + 8.65)])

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
for k, (x, y) in enumerate(((-11.5, 5.5), (10.0, -7.5), (-1.0, 13.0))):
    if PL.r(x, y) < PL.reach - 3.0:
        bx, by = PL.xy(x, y)
        tree(f'plane{k}', bx, by, h=7.5 * S, r=3.0 * S, z=G + (g(x, y) - 0.2) * S)
K.people([(rng.uniform(-14.0, -11.0), rng.uniform(-8.0, -2.0), Z0) for _ in range(3)] + [(rng.uniform(-3.0, 4.0), rng.uniform(-9.0, -6.0), Z0) for _ in range(2)],
         PL.people_scale(), seed=5302)

K.build({'stone': M['trStone'], 'dressed': M['trDressed'], 'tile': M['trTile'], 'wood': M['trWood'], 'door': M['door'], 'shade': M['shadow'],
         'dark': M['shadow'], 'glass': M['shadow'], 'trim': M['trDressed'], 'recess': M['shadow']})

R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('troodos')

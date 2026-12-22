# The churches of Chiloé, Chile, in the high-quality look (hq.py, parts.py), laid out in metres: one of the
# island's wooden churches of the Chilote school, as they stand by the shore of its villages. The long
# nave built all of timber and clad in shingles painted yellow, its round-headed windows down each side
# in white frames, its grey shingled roof; across its front the arcaded porch of five round arches on
# white posts under its lean-to roof; rising from the front over the porch the tiered tower, square
# then square again then eight-sided, its louvred openings and white cornices, and its eight-sided
# spire with a cross; the green before it, the gravel path, the beach and the sea of the bay with a
# fishing boat drawn up, a few trees, and people. The village's houses and palafitos are left out.
# The ground is one piece with the base (ground_tile): the bay runs out over the edge.
# Run: blender -b --factory-startup -P chiloe-churches.py -- chiloe-churches-1024.png 1024 chiloe-churches.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1730)
PL = Plan(0.054, origin=(2.0, 1.0))
S = PL.S
M['clLawn'] = material('clLawn', '#86ad50', 0.9, vary='#79a046', vary_scale=6, bump=0.3, bump_scale=400)
M['clSand'] = material('clSand', '#cbbd9c', 0.92, vary='#bdae8d', vary_scale=30, bump=0.4, bump_scale=300)
M['clGravel'] = material('clGravel', '#bfb6a6', 0.9, vary='#afa695', vary_scale=40, bump=0.4, bump_scale=400)
M['clSea'] = material('clSea', '#3f7286', 0.08, vary='#4b8094', vary_scale=6, bump=0.04, bump_scale=30, coat=0.5)
M['clShingle'] = cavity(banded(material('clShingle', '#e8c25a', 0.75, vary='#d9b04a', vary_scale=18, bump=0.25, bump_scale=300), 'Z', 0.314 / (0.24 * S), strength=0.4), 0.02, 0.5)
M['clTowerSh'] = cavity(banded(material('clTowerSh', '#f0ece2', 0.7, vary='#e2ddd0', vary_scale=18, bump=0.2, bump_scale=300), 'Z', 0.314 / (0.24 * S), strength=0.3), 0.02, 0.5)
M['clRoof'] = cavity(banded(material('clRoof', '#7f8891', 0.75, vary='#717a83', vary_scale=18, bump=0.2, bump_scale=300), 'Z', 0.314 / (0.26 * S), strength=0.35), 0.02, 0.5)
M['clTrim'] = cavity(material('clTrim', '#f6f3ec', 0.6, vary='#ece8df', vary_scale=20), 0.02, 0.55)
M['clDeck'] = cavity(boarded(material('clDeck', '#8c6f50', 0.8, vary='#7c6146', vary_scale=40, bump=0.2, bump_scale=200), 0.2 * S), 0.02, 0.5)
M['clLouvre'] = material('clLouvre', '#5a5048', 0.8)
M['clDoor'] = cavity(boarded(material('clDoor', '#8a3a2c', 0.65, vary='#7a3326', vary_scale=12), 0.14 * S), 0.02, 0.5)
M['clGlass'] = material('clGlass', '#3d5566', 0.25, vary='#4a6475', vary_scale=4)
M['clIron'] = material('clIron', '#2e3134', 0.5, metallic=0.6)
M['clLampGlass'] = material('clLampGlass', '#f4e7c4', 0.3)
M['clPile'] = material('clPile', '#5e4a38', 0.85, vary='#4f3e2f', vary_scale=20)
M['clHull'] = material('clHull', '#2f6aa3', 0.55, vary='#2a5f93', vary_scale=20)
M['clCabin'] = material('clCabin', '#f1ece0', 0.6, vary='#e6e0d2', vary_scale=20)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def shore_x(y):
    return 15.0 + 2.5 * math.sin(y * 0.13 + 0.8)


def g(x, y):
    """Metres above the bay: the level green round the church, the beach, the slope rising behind."""
    sx = shore_x(y)
    if x > sx:
        return 0.0
    land = 0.3 + 0.45 * smooth((sx - x) / 3.5)
    return land + 2.8 * smooth((-x - 10.0) / 16.0) * smooth((y + 10.0) / 20.0)


def H(x, y):
    return g(x / S + PL.ox, y / S + PL.oy) * S


NAMES = ['clLawn', 'clSand', 'clSea', 'clGravel']


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z < 0.02 * S and mx > shore_x(my) - 0.2:
        return 2
    if z < 0.62 * S:
        return 1
    if abs(mx) < 1.8 and my < -15.4:
        return 3
    return 0


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
Z0 = 0.75                                                   # the green the church stands on

# ------------------------------------------------------------------ the nave: shingled walls, windows, roof
NX, NY0, NY1, ZE, ZR = 7.0, -12.0, 18.0, 7.0, 12.6
K.box('wall', -NX, NY0, NX, NY1, Z0 - 0.4, Z0 + ZE)
K.prism_y('wall', NY0, NY1, [(-NX, Z0 + ZE - 0.05), (NX, Z0 + ZE - 0.05), (0.0, Z0 + ZR - 0.1)])
K.band('trim', [(-NX, NY0), (NX, NY0), (NX, NY1), (-NX, NY1)], Z0 - 0.4, Z0 + 0.45, 0.12)
K.band('trim', [(-NX, NY0), (NX, NY0), (NX, NY1), (-NX, NY1)], Z0 + ZE - 0.45, Z0 + ZE - 0.05, 0.15)
K.prism_y('roof', NY0 - 0.6, NY1 + 0.6, coursed_profile(-NX - 0.7, NX + 0.7, Z0 + ZE - 0.3, 0.0, Z0 + ZR + 0.3, 18, lip=0.1))
K.prism_y('trim', NY1 + 0.6, NY1 + 0.75, [(-NX - 0.75, Z0 + ZE - 0.35), (0.0, Z0 + ZR + 0.25), (NX + 0.75, Z0 + ZE - 0.35), (NX + 0.75, Z0 + ZE), (0.0, Z0 + ZR + 0.6), (-NX - 0.75, Z0 + ZE)])
K.box('roof', -0.25, NY0 - 0.6, 0.25, NY1 + 0.6, Z0 + ZR + 0.2, Z0 + ZR + 0.55)                 # the ridge board
for cx, cy in ((-NX, NY0), (NX, NY0), (-NX, NY1), (NX, NY1)):                           # the white corner boards
    K.box('trim', cx - 0.22, cy - 0.22, cx + 0.22, cy + 0.22, Z0 - 0.4, Z0 + ZE - 0.1)
for k in range(6):
    y = NY0 + 4.5 + k * 4.6
    for sx in (-1, 1):
        K.window(sx * NX, y, Z0 + 2.2, 1.4, 3.0, float(sx), 0.0, shape='round', frame='trim', glass='glass', bars=False, sill=True, hood='cornice')
        K.relief('trim', sx * NX, y + 2.3, float(sx), 0.0, -0.1, 0.12, [(-0.18, Z0 + 0.5), (0.18, Z0 + 0.5), (0.18, Z0 + ZE - 0.5), (-0.18, Z0 + ZE - 0.5)])
K.window(0.0, NY1, Z0 + 2.2, 1.6, 3.2, 0.0, 1.0, shape='round', frame='trim', glass='glass', bars=False, sill=True)

# ------------------------------------------------------------------ the porch: its arcade of five round arches, its lean-to roof
PY0, PY1, ZP = NY0 - 3.6, NY0, 4.9
K.box('deck', -NX - 0.3, PY0 - 0.3, NX + 0.3, PY1, Z0 - 0.4, Z0 + 0.35)
K.box('deck', -1.8, PY0 - 1.4, 1.8, PY0 - 0.3, Z0 - 0.4, Z0 + 0.15)                        # the step down to the path
POSTS = [-NX + 2.8 * k for k in range(6)]
for x in POSTS:
    K.box('trim', x - 0.26, PY0 - 0.26, x + 0.26, PY0 + 0.26, Z0 + 0.3, Z0 + ZP)
    K.box('trim', x - 0.4, PY0 - 0.4, x + 0.4, PY0 + 0.4, Z0 + 0.3, Z0 + 0.75)
    K.box('trim', x - 0.38, PY0 - 0.38, x + 0.38, PY0 + 0.38, Z0 + 3.1, Z0 + 3.4)
for x0, x1 in zip(POSTS, POSTS[1:]):
    if abs((x0 + x1) / 2) > 1.0:
        K.box('trim', x0 + 0.3, PY0 - 0.08, x1 - 0.3, PY0 + 0.08, Z0 + 1.2, Z0 + 1.32)
        for j in range(1, 7):
            xx = x0 + (x1 - x0) * j / 7
            K.box('trim', xx - 0.05, PY0 - 0.05, xx + 0.05, PY0 + 0.05, Z0 + 0.35, Z0 + 1.2)
for x0, x1 in zip(POSTS, POSTS[1:]):
    cx, r = (x0 + x1) / 2, (x1 - x0) / 2 - 0.26
    arc = [(cx + r * math.cos(math.pi * j / 12), Z0 + 3.4 + r * math.sin(math.pi * j / 12)) for j in range(13)]
    K.prism_y('trim', PY0 - 0.2, PY0 + 0.2, [(x0 + 0.2, Z0 + ZP), (x0 + 0.2, Z0 + 3.4)] + arc[::-1] + [(x1 - 0.2, Z0 + 3.4), (x1 - 0.2, Z0 + ZP)])
K.box('trim', -NX - 0.35, PY0 - 0.3, NX + 0.35, PY0 + 0.3, Z0 + ZP, Z0 + ZP + 0.45)
for k in range(29):                                                                        # the frieze's little brackets
    x = -NX + 0.25 + (2 * NX - 0.5) * k / 28
    K.box('trim', x - 0.08, PY0 - 0.42, x + 0.08, PY0 - 0.28, Z0 + ZP - 0.25, Z0 + ZP)
for x in (-2.6, 2.6):                                                                    # the front's windows over the porch roof
    K.window(x, NY0, Z0 + ZE + 0.3, 1.0, 1.8, 0.0, -1.0, shape='round', frame='trim', glass='glass', bars=False, sill=True)
K.prism_x('roof', -NX - 0.6, NX + 0.6, [(PY0 - 0.8, Z0 + ZP + 0.3), (PY1, Z0 + ZP + 1.9), (PY1, Z0 + ZP + 2.2), (PY0 - 0.8, Z0 + ZP + 0.6)])
K.relief('door', 0.0, NY0, 0.0, -1.0, -0.2, 0.04, [(-1.0, Z0 + 0.3), (1.0, Z0 + 0.3), (1.0, Z0 + 3.0)]
         + [(math.cos(math.pi * j / 10), Z0 + 3.0 + math.sin(math.pi * j / 10)) for j in range(1, 10)] + [(-1.0, Z0 + 3.0)])
for x in (-4.2, 4.2):
    K.relief('door', x, NY0, 0.0, -1.0, -0.2, 0.04, [(-0.7, Z0 + 0.3), (0.7, Z0 + 0.3), (0.7, Z0 + 2.6), (-0.7, Z0 + 2.6)])

# ------------------------------------------------------------------ the tower: two square tiers, the octagon, the spire
TY = NY0 + 2.3
T1, T2 = 2.5, 1.95
K.box('tower', -T1, TY - T1, T1, TY + T1, Z0 + ZE, Z0 + 17.0)
K.band('trim', [(-T1, TY - T1), (T1, TY - T1), (T1, TY + T1), (-T1, TY + T1)], Z0 + 16.5, Z0 + 17.0, 0.3)
K.box('tower', -T2, TY - T2, T2, TY + T2, Z0 + 17.0, Z0 + 21.0)
K.band('trim', [(-T2, TY - T2), (T2, TY - T2), (T2, TY + T2), (-T2, TY + T2)], Z0 + 20.5, Z0 + 21.0, 0.28)
for half, z, h, z0, z1 in ((T1, 13.2, 2.4, Z0 + ZE, Z0 + 16.5), (T2, 18.0, 2.0, Z0 + 17.0, Z0 + 20.5)):
    for nx, ny in ((0, -1), (-1, 0), (1, 0), (0, 1)):
        K.window(nx * half, TY + ny * half, Z0 + z, 1.0, h, float(nx), float(ny), shape='round', frame='trim', glass='louvre', bars=False, sill=True)
        for j in range(1, 6):
            K.relief('trim', nx * half, TY + ny * half, float(nx), float(ny), 0.0, 0.2, [(-0.5, Z0 + z + h * j / 7), (0.5, Z0 + z + h * j / 7), (0.5, Z0 + z + h * j / 7 + 0.08), (-0.5, Z0 + z + h * j / 7 + 0.08)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('trim', sx * half - 0.2, TY + sy * half - 0.2, sx * half + 0.2, TY + sy * half + 0.2, z0, z1)
            K.box('trim', sx * (half + 0.15) - 0.18, TY + sy * (half + 0.15) - 0.18, sx * (half + 0.15) + 0.18, TY + sy * (half + 0.15) + 0.18, z1 + 0.5, z1 + 1.5)
            K.blob('trim', sx * (half + 0.15), TY + sy * (half + 0.15), z1 + 1.75, 0.28, 1.2)
    K.parapet([(-half - 0.15, TY - half - 0.15), (half + 0.15, TY - half - 0.15), (half + 0.15, TY + half + 0.15), (-half - 0.15, TY + half + 0.15)], z1 + 0.5,
              closed=True, h=0.9, spacing=0.45, role='trim')
for j in range(8):                                                                         # the octagon's little louvred openings
    a = 2 * math.pi * (j + 0.5) / 8
    K.window(1.6 * math.cos(math.pi / 8) * math.cos(a), TY + 1.6 * math.cos(math.pi / 8) * math.sin(a), Z0 + 21.6, 0.55, 1.4, math.cos(a), math.sin(a), shape='round',
             frame='trim', glass='louvre', bars=False, sill=False, depth=0.2)
lathe('towerOctagon', M['clTowerSh'], [(1.6 * S, 0.0), (1.6 * S, 2.6 * S), (1.85 * S, 2.6 * S), (1.85 * S, 2.9 * S), (0.0, 2.9 * S)], PL.p(0.0, TY, Z0 + 21.0), segs=8)
K.spire(0.0, TY, Z0 + 23.9, 1.75, 7.8, M['clRoof'], sides=8, finial='cross', finial_mat=M['iron'])
K.box('trim', -0.12, TY - 0.12, 0.12, TY + 0.12, Z0 + 31.6, Z0 + 33.4)
K.box('trim', -0.7, TY - 0.12, 0.7, TY + 0.12, Z0 + 32.6, Z0 + 32.85)


# ------------------------------------------------------------------ a fishing boat drawn up on the beach, trees, people
def boat(name, x, y, a, L=7.0, B=1.4):
    c, s_ = math.cos(a), math.sin(a)

    def w(u, v, z):
        return PL.p(x + c * u - s_ * v, y + s_ * u + c * v, z).to_tuple()
    rings = []
    for k in range(9):
        u = -L / 2 + L * k / 8
        t = (u + L / 2) / L
        b = B * max(0.08, min(1.0, 1.2 * math.sqrt(max(0.0, 1.0 - ((t - 0.42) / 0.62) ** 2))))
        rise = 0.4 * t ** 3
        rings.append([w(u, -b, 0.85 + rise), w(u, -0.55 * b, -0.3 + rise * 0.6), w(u, 0.55 * b, -0.3 + rise * 0.6), w(u, b, 0.85 + rise)])
    loft(name + 'Hull', M['clHull'], rings, smooth=False)
    K.turned_box('deck', x - c * 0.6, y - s_ * 0.6, 3.6, 1.7, 0.5, 0.65, a)
    K.turned_box('cabin', x - c * 1.4, y - s_ * 1.4, 1.7, 1.5, 0.6, 2.2, a)
    K.turned_box('roof', x - c * 1.4, y - s_ * 1.4, 2.0, 1.8, 2.2, 2.4, a)


boat('boat', shore_x(-6.0) + 3.5, -6.0, 0.35)
boat('boatMoored', 21.5, 11.6, 0.05, L=6.0, B=1.2)
JY = 8.6                                                                                  # the jetty out into the bay, on its piles
K.box('deck', shore_x(JY) - 1.5, JY - 1.1, 24.0, JY + 1.1, 1.05, 1.3)
for k in range(6):
    x = shore_x(JY) - 0.5 + 1.9 * k
    for sy in (-1, 1):
        K.box('pile', x - 0.16, JY + sy * 1.0 - 0.16, x + 0.16, JY + sy * 1.0 + 0.16, -1.0, 2.2)
    K.box('deck', x - 0.06, JY - 1.05, x + 0.06, JY + 1.05, 1.95, 2.05)
for sy in (-1, 1):
    K.box('deck', shore_x(JY) - 0.5, JY + sy * 1.0 - 0.06, 24.0, JY + sy * 1.0 + 0.06, 1.9, 2.0)
for x0, x1 in ((-12.0, -2.2), (2.2, 12.0)):                                               # the white picket fence along the front of the green
    K.box('trim', x0, -17.0, x1, -16.92, Z0 + 0.35, Z0 + 0.45)
    K.box('trim', x0, -17.0, x1, -16.92, Z0 + 0.8, Z0 + 0.9)
    for j in range(int((x1 - x0) / 0.4) + 1):
        x = x0 + 0.4 * j
        K.box('trim', x - 0.05, -17.08, x + 0.05, -16.98, Z0 - 0.2, Z0 + 1.1)
for gx in (-2.2, 2.2):                                                                     # the gate's posts
    K.box('trim', gx - 0.12, -17.14, gx + 0.12, -16.9, Z0 - 0.2, Z0 + 1.35)
for x in (-5.5, 5.5):                                                                      # benches on the green
    K.box('deck', x - 1.0, -14.4, x + 1.0, -14.0, Z0 + 0.45, Z0 + 0.55)
    K.box('deck', x - 1.0, -14.0, x + 1.0, -13.9, Z0 + 0.55, Z0 + 1.0)
    for u in (-0.8, 0.8):
        K.box('iron', x + u - 0.05, -14.4, x + u + 0.05, -14.0, Z0 - 0.2, Z0 + 0.45)
for k, (x, y) in enumerate(((-17.0, 6.0), (-15.0, 13.0), (-20.0, -2.0), (-11.0, 20.0), (8.0, 22.0))):
    if PL.r(x, y) < PL.reach - 4.0:
        bx, by = PL.xy(x, y)
        h = rng.uniform(8.0, 10.0)
        tree(f'tree{k}', bx, by, h=h * S, r=h * 0.4 * S, z=G + (g(x, y) - 0.2) * S)
K.people([(rng.uniform(-4.0, 4.0), rng.uniform(-22.0, -17.0), Z0) for _ in range(4)] + [(rng.uniform(-5.0, 5.0), PY0 + 1.6, Z0 + 0.35) for _ in range(2)]
         + [(rng.uniform(10.0, 13.0), rng.uniform(-12.0, 0.0), 0.6) for _ in range(2)], PL.people_scale(), seed=1730)

K.build({'wall': M['clShingle'], 'tower': M['clTowerSh'], 'roof': M['clRoof'], 'trim': M['clTrim'], 'deck': M['clDeck'], 'door': M['clDoor'],
         'glass': M['clGlass'], 'shade': M['shadow'], 'cabin': M['clCabin'], 'louvre': M['clLouvre'], 'pile': M['clPile'], 'iron': M['clIron']})

R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('chiloe-churches')

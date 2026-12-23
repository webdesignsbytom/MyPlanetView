# Berat (Historic Centres of Berat and Gjirokastra): the Mangalem quarter, built to the HQ standard
# (hq.py, parts.py, scenery.py), laid out in metres in a frame turned square to the camera (a across,
# +b away). The steep hillside over the Osum climbs from the riverside walk to the castle's walls and
# round towers on the crest; up it the white Ottoman houses stand in rows, one above another, their
# lower storeys of stone, their upper storeys rows of tall dark-framed windows (the town of a thousand
# windows), low tile roofs; stepped cobbled lanes between them; the Lead Mosque with its grey dome and
# pencil minaret at the foot; the river across the front (meander_river), trees on the slope and the
# crest (wood), people on the walk.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, meander_river, wood, grass_drifts, RIM_IN
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(2711)
PL = Plan(1.494 / 45.0)
S = PL.S
K = Kit(PL)

TH = math.radians(-32.0)
CT, SN = math.cos(TH), math.sin(TH)


def P2(a, b):
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN, -x * SN + y * CT


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


# ------------------------------------------------------------------ the hillside, in metres above G
FOOT, CREST, TOP = -17.0, 20.0, 19.0                                  # where the slope starts and ends, the crest's height


def H(a, b):
    t = sst(FOOT, CREST, b + 1.5 * mnoise.noise(Vector((a * 0.06, 0.3, 1.7))))
    h = TOP * t + 0.25 * mnoise.noise(Vector((a * 0.15, b * 0.15, 3.3)))
    return max(0.0, h) * (1.0 - sst(27.0, 43.0, math.hypot(a, b)))           # the hill rounded off well inside the rim


# ------------------------------------------------------------------ lanes: cobbled, climbing between the houses
LANES = [(-12.0, 1.2), (10.0, 1.2)]                      # (a, half-width), from the walk to the walls
WALK = (-24.5, -18.0)                                                 # the riverside walk, between these b


def lane_d(a, b):
    return min(abs(a - la + 1.2 * math.sin(b * 0.18 + k)) - hw for k, (la, hw) in enumerate(LANES))


class Paving:
    """The cobbled lanes and the riverside walk, picked on the ground; trees kept off them."""
    order = 0

    def __init__(self, land):
        self.i = land.mat(material('brCobble', '#a59d8e', 0.92, vary='#988f80', vary_scale=60.0, bump=0.35, bump_scale=900.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        a, b = plan(x / S, y / S)
        if WALK[0] < b < WALK[1] or (lane_d(a, b) < 0.0 and WALK[1] - 0.5 < b < CREST + 1.0):
            return self.i
        return None

    def clear(self, x, y, r):
        a, b = plan(x / S, y / S)
        g = r / S + 0.4
        return not (WALK[0] - g < b < WALK[1] + g) and lane_d(a, b) > g

    def dress(self):
        pass


land = Land(base=lambda x, y: H(*plan(x / S, y / S)) * S, grass=('#6f9842', '#79a24a'))
land.add(Paving(land))
P2t = lambda a, b: (P2(a, b)[0] * S, P2(a, b)[1] * S)
meander_river(land, [P2t(-24.0, -33.0), P2t(0.0, -33.8), P2t(24.0, -33.3)], width=0.44, depth=0.035, level=-0.026, wiggle=0.15, seed=2712,
              bar='pebble', reeds=0, riffles=0, colour='#4f8a86')
land.build()

# ------------------------------------------------------------------ materials
M['brWhite'] = cavity(material('brWhite', '#f1ede3', 0.88, vary='#e7e2d5', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['brCream'] = cavity(material('brCream', '#efe4cc', 0.88, vary='#e6dac0', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['brStone'] = cavity(material('brStone', '#b3a58c', 0.9, vary='#a6977d', vary_scale=1.0 / (0.7 * S), bump=0.4, bump_scale=1.0 / (0.15 * S)), 0.03, 0.55)
M['brTile'] = material('brTile', '#a8573a', 0.85, vary='#954c33', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['brWood'] = material('brWood', '#4e3623', 0.8, vary='#432e1e', vary_scale=1.0 / (0.4 * S))
M['brGlass'] = material('brGlass', '#2f3a40', 0.35)
M['brDoor'] = boarded(material('brDoor', '#5a3b24', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['brLead'] = material('brLead', '#8d949a', 0.45, vary='#838a90', vary_scale=1.0 / (1.0 * S), metallic=0.5)
M['brWall'] = cavity(material('brWall', '#c2b394', 0.9, vary='#b5a587', vary_scale=1.0 / (1.0 * S), bump=0.45, bump_scale=1.0 / (0.2 * S)), 0.03, 0.55)


# ------------------------------------------------------------------ the houses: rows up the hill, fronts to the river
def house(a0, a1, b0, D, h):
    """A house from a0 to a1 along the hill, its front at b0, D deep, h high over its front's ground."""
    b1 = b0 + D
    corners = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    zs = [H(a, b) for a, b in corners]
    zf = min(H(a0, b0), H(a1, b0), H((a0 + a1) / 2, b0))
    top = zf + h
    poly = rect(a0, a1, b0, b1)
    K.solid('stone', poly, min(zs) - 0.8, zf + 2.6)
    K.solid(('white', 'cream', 'white')[int(abs(a0) * 3.7 + b0) % 3], poly, zf + 2.6, top)   # off-white and cream walls
    K.band('wood', poly, zf + 2.6, zf + 2.85, 0.15)
    nfx, nfy = N2(0.0, -1.0)
    W = a1 - a0
    n = max(3, int(W / 1.5))
    for k in range(n):
        u = a0 + W * (k + 0.5) / n
        for z in (zf + 3.3, zf + 5.9) if h > 7.2 else (zf + 3.3,):
            K.window(*P2(u, b0), z, 0.85, 1.7, nfx, nfy, shape='rect', frame='wood', glass='glass', sill=False, bars=True)
    K.window(*P2(a0 + W * 0.3, b0), zf, 1.1, 2.1, nfx, nfy, shape='rect', frame='wood', glass='door', sill=False, bars=False)
    K.window(*P2(a0 + W * 0.7, b0), zf + 0.9, 0.6, 0.8, nfx, nfy, shape='rect', frame='wood', glass='glass', sill=False, bars=True)
    x, y = P2((a0 + a1) / 2, b0 + D / 2)
    K.side_prism('tile', x, y, *N2(0.0, -1.0), W + 1.2, [(-D / 2 - 0.9, top - 0.15), (D / 2 + 0.6, top - 0.15), (0.2, top + 1.9)])
    for sa in (-1.0, 1.0):                                            # the gable ends' hip pieces, so the roof reads hipped
        ea = a0 - 0.6 if sa < 0 else a1 + 0.6
        add_prism(K.bm('tile'), [K.bm('tile').verts.new(PL.p(*P2(ea, b0 - 0.9), top - 0.15)),
                                 K.bm('tile').verts.new(PL.p(*P2(ea, b1 + 0.6), top - 0.15)),
                                 K.bm('tile').verts.new(PL.p(*P2(ea - sa * 1.6, (b0 + b1) / 2 + 0.2), top + 1.6))],
                  [K.bm('tile').verts.new(PL.p(*P2(ea, b0 - 0.9), top + 0.05)),
                   K.bm('tile').verts.new(PL.p(*P2(ea, b1 + 0.6), top + 0.05)),
                   K.bm('tile').verts.new(PL.p(*P2(ea - sa * 1.6, (b0 + b1) / 2 + 0.2), top + 1.8))])
    return (a0, a1, b0, b1)


BLOCKS = []
ROWS = [(-15.5, 4.8), (-10.0, 4.8), (-4.5, 4.8), (1.0, 4.8), (6.5, 4.6), (12.0, 4.6)]
for i, (rb, D) in enumerate(ROWS):
    a = -40.0 + rng.uniform(0.0, 2.0)
    while a < 40.0:
        W = rng.uniform(5.8, 8.2)
        a1 = a + W
        b0 = rb + rng.uniform(-0.3, 0.3)
        mid = (a + a1) / 2
        ok = all(math.hypot(*P2(ca, cb)) < 40.5 for ca in (a, a1) for cb in (b0 - 1.0, b0 + D + 0.7))
        ok = ok and all(abs(mid - la) > W / 2 + hw + 1.2 for la, hw in LANES) and not (a < -22.0 and b0 < -6.0)
        if ok:
            BLOCKS.append(house(a, a1, b0, D, rng.choice((6.0, 6.6, 7.2, 7.6))))
        a = a1 + rng.uniform(0.3, 0.8)

# ------------------------------------------------------------------ the castle's walls along the crest, with round towers
WALL_B = CREST + 2.5
for k in range(12):
    a0, a1 = -24.0 + 48.0 * k / 12, -24.0 + 48.0 * (k + 1) / 12
    zs = [H(a0, WALL_B), H(a1, WALL_B), H(a0, WALL_B + 1.4), H(a1, WALL_B + 1.4)]
    K.solid('wall', rect(a0, a1 + 0.02, WALL_B, WALL_B + 1.4), min(zs) - 1.0, max(zs) + 5.0 + 0.4 * math.sin(k * 1.7))
for j, a in enumerate((-24.0, -8.0, 8.0, 24.0)):
    x, y = P2(a, WALL_B + 0.7)
    zg = H(a, WALL_B + 0.7) - 1.2
    cylinder(f'tower{j}', M['brWall'], 2.6 * S, 8.4 * S, PL.p(x, y, zg), segs=40)
    K.merlons([P2(a + 2.4 * math.cos(2 * math.pi * k / 10), WALL_B + 0.7 + 2.4 * math.sin(2 * math.pi * k / 10)) for k in range(10)], zg + 8.4,
              closed=True, w=0.9, h=0.9, step=1.6, depth=0.5, role='wall')

# ------------------------------------------------------------------ the Lead Mosque at the foot: its hall, grey dome, portico and pencil minaret
MA, MB = -31.0, -13.0
K.solid('stone', rect(MA - 5.0, MA + 5.0, MB - 5.0, MB + 5.0), -0.4, 7.0)
K.cornice('white', rect(MA - 5.0, MA + 5.0, MB - 5.0, MB + 5.0), 6.6, out=0.35, h=0.5)
x, y = P2(MA, MB)
lathe('mosqueDrum', M['brStone'], [(4.4 * S, 0.0), (4.4 * S, 1.2 * S), (0.0, 1.2 * S)], PL.p(x, y, 7.0), segs=8)
K.dome(x, y, 8.2, 4.4, 3.6, M['brLead'], ribs=0, lantern_mat=None, finial='ball', finial_mat=M['brLead'], name='mosqueDome')
nfx, nfy = N2(0.0, -1.0)
K.solid('stone', rect(MA - 5.0, MA + 5.0, MB - 8.0, MB - 5.0), -0.3, 0.3)
for k in range(4):
    u = MA - 4.4 + 8.8 * k / 3
    cylinder(f'porticoCol{k}', M['brWhite'], 0.28 * S, 4.2 * S, PL.p(*P2(u, MB - 7.6), 0.3), segs=12)
K.solid('stone', rect(MA - 5.2, MA + 5.2, MB - 8.2, MB - 5.0), 4.5, 5.0)
for k in range(3):
    u = MA - 2.9 + 2.9 * k
    K.dome(*P2(u, MB - 6.6), 5.0, 1.35, 1.1, M['brLead'], ribs=0, finial='ball', finial_mat=M['brLead'], name=f'porticoDome{k}')
K.window(*P2(MA, MB - 5.0), 0.3, 1.6, 3.0, nfx, nfy, shape='round', frame='white', glass='door', sill=False, bars=False)
for u in (MA - 3.0, MA + 3.0):
    K.window(*P2(u, MB - 5.0), 1.4, 1.1, 1.9, nfx, nfy, shape='round', frame='white', glass='glass', sill=True, bars=True)
NA, NB = MA + 6.6, MB - 2.0
nx_, ny_ = P2(NA, NB)
cylinder('minaret', M['brStone'], 1.05 * S, 21.0 * S, PL.p(nx_, ny_, -0.3), segs=16)
lathe('minaretBalcony', M['brWhite'], [(1.0 * S, 0.0), (1.75 * S, 0.5 * S), (1.75 * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(nx_, ny_, 16.0), segs=16)
K.spire(nx_, ny_, 20.7, 1.15, 4.6, M['brLead'], sides=12, finial='ball', finial_mat=M['brLead'], name='minaretCap')

# ------------------------------------------------------------------ trees: the crest inside the walls, gaps on the slope, along the walk
def built(x, y, r):
    a, b = plan(x / S, y / S)
    g = r / S + 0.8
    if any(a0 - g < a < a1 + g and b0 - 1.0 - g < b < b1 + 0.8 + g for a0, a1, b0, b1 in BLOCKS):
        return True
    if MA - 5.5 - g < a < NA + 1.5 + g and MB - 8.5 - g < b < MB + 5.5 + g:
        return True
    return WALL_B - 3.0 - g < b < WALL_B + 1.8 + g and abs(a) < 27.0


wood(land, lambda x, y: 1.0 if (plan(x / S, y / S)[1] > CREST - 3.0 or abs(plan(x / S, y / S)[0]) > 31.0) else -1.0, kind='broadleaf', size=0.085, density=0.9, cap=60, seed=2713, gaps=0.3, avoid=built, colours=('#3f7735', '#4b873c', '#36692f'))
grass_drifts(land, None, size=0.026, density=0.5, cap=120, seed=2714, colours=('#6a9440', '#77a048', '#5f8a3a'), avoid=built)

SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 12:
        break
    a, b = rng.uniform(-34.0, 34.0), rng.uniform(WALK[0] + 0.6, WALK[1] - 0.6)
    if rng.random() < 0.3:
        la, hw = rng.choice(LANES)
        b = rng.uniform(-14.0, 10.0)
        a = la - 1.2 * math.sin(b * 0.18 + LANES.index((la, hw)))
    x, y = P2(a, b)
    if math.hypot(x, y) > 40.0 or any(math.hypot(x - p, y - q) < 2.6 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, H(a, b)))
K.people(SPOTS, PL.people_scale(1.5), seed=2715)

K.build({'white': M['brWhite'], 'cream': M['brCream'], 'stone': M['brStone'], 'tile': M['brTile'], 'wood': M['brWood'], 'glass': M['brGlass'], 'door': M['brDoor'],
         'wall': M['brWall']})
render('berat-and-gjirokaster-berat')

# Huanglong (Sichuan): the travertine pools, built to the HQ standard (hq.py, parts.py, scenery.py), laid
# out in metres in a frame turned so the valley climbs away from the camera (a across it, b up it).
# Down the valley floor the terraced pools step one below another, each held by its scalloped cream
# dam of travertine and split into cells by low walls, the water turquoise, jade and blue row by row;
# in the middle a stretch of dry golden travertine; at the head the old Huanglong temple on its terrace
# with its gate; a wooden boardwalk climbs beside the pools; forested slopes rise either side, a snow
# peak at the back; people on the boardwalk.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, mountain, RIM_IN
import bmesh

setup(base=False)
rng = random.Random(3311)
PL = Plan(1.494 / 34.0)
S = PL.S
K = Kit(PL)

TH = math.radians(-32.0)                                              # the valley's floor climbing away from the camera
CT, SN = math.cos(TH), math.sin(TH)
OB = -3.0                                                             # the valley set a little towards the camera


def P2(a, b):
    b = b + OB
    return (a * CT - b * SN, a * SN + b * CT)


def plan(x, y):
    a, b = x * CT + y * SN, -x * SN + y * CT
    return a, b - OB


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def P2t(a, b):
    x, y = P2(a, b)
    return x * S, y * S


def zf(b):
    """The valley floor's rise, metres."""
    return 0.17 * (b + 27.0)


def Wf(b):
    """The floor's half-width, metres: where the slopes begin."""
    return 8.5 + 1.6 * math.sin(b / 8.0 + 0.6)


# ------------------------------------------------------------------ the terraces: rows of scalloped dams across the floor
NR = 15
B = [-22.5 + 2.8 * i for i in range(NR)]
L = [zf(bb) + 0.1 for bb in B]                                        # each row's water level
LAM, AMP, PHI = [], [], []
for i in range(NR):
    if i >= 11:
        LAM.append(rng.uniform(2.6, 3.4)); AMP.append(0.55)
    elif i >= 5:
        LAM.append(rng.uniform(4.0, 5.4)); AMP.append(0.8)
    else:
        LAM.append(rng.uniform(5.0, 6.8)); AMP.append(1.0)
    PHI.append(rng.uniform(0.0, 6.0))
WP = [Wf(bb) - 1.0 for bb in B]                                       # the pools' half-width in each row
DRY = {5, 6, 7, 10}                                                   # the golden flow: dry travertine


def dam(i, a):
    return B[i] - AMP[i] * math.sin(math.pi * (a - PHI[i]) / LAM[i]) ** 2


def wall_d(i, a):
    """Distance across the floor to the nearest cell wall of row i."""
    f = ((a - PHI[i]) / LAM[i]) % 1.0
    return LAM[i] * min(f, 1.0 - f)


def wet_row(i):
    if i in DRY or i >= NR - 1:
        return False
    return all(math.hypot(*P2(a, b)) < 25.5 for a in (-WP[i] - 0.3, WP[i] + 0.3) for b in (B[i] - 1.2, B[i + 1] + 0.5))


WET = [wet_row(i) for i in range(NR)]
ZP = zf(20.0)                                                         # the temple's terrace


def ridge_nz(a, b):
    return 0.5 + 0.25 * math.sin(a * 0.21 + b * 0.13) + 0.2 * math.sin(a * 0.37 - b * 0.29 + 1.1) + 0.05 * math.sin(a * 0.9 + b * 0.7)


def classify(a, b):
    """The floor's height (metres) and its kind: 'crest' (dams and walls), 'bottom' (under water), 'gold'."""
    if b < dam(0, a):
        return min(zf(b), L[0] + 0.1), 'gold'
    if b >= dam(NR - 1, a) + 0.5:
        return max(zf(b), L[NR - 1] + 0.1), 'gold'
    i = min(NR - 1, max(0, int((b - B[0]) / 2.8)))
    while i < NR - 1 and dam(i + 1, a) <= b:
        i += 1
    while i > 0 and dam(i, a) > b:
        i -= 1
    t = b - dam(i, a)
    if t < 0.5 or i == NR - 1:
        return L[i] + 0.1, 'crest'
    u = dam(i + 1, a) - b
    up = L[i + 1] + 0.1
    if not WET[i] or abs(a) > WP[i]:
        g = (t - 0.5) / max(0.5, dam(i + 1, a) - dam(i, a) - 0.5)
        return L[i] + 0.1 + (up - L[i] - 0.1) * g * g, 'gold'
    if wall_d(i, a) < 0.22:
        z = L[i] + 0.1
        if u < 0.6:
            z = max(z, L[i] - 0.35 + (up - L[i] + 0.35) * (1.0 - u / 0.6))
        return z, 'crest'
    if u < 0.6:
        return L[i] - 0.35 + (up - L[i] + 0.35) * (1.0 - u / 0.6), 'crest'
    if t < 0.8:
        return L[i] + 0.1 - 0.45 * (t - 0.5) / 0.3, 'crest'
    return L[i] - 0.35, 'bottom'


def H(a, b):
    zc, _k = classify(a, b)
    side = sst(Wf(b) - 0.5, Wf(b) + 13.0, abs(a))
    z = zc + side * (9.0 + 5.0 * ridge_nz(a, b))
    pad = (1.0 - sst(6.0, 8.5, abs(a))) * sst(18.5, 20.0, b) * (1.0 - sst(28.0, 30.0, b))
    z = z + (ZP - z) * pad * (1.0 - side)
    r = math.hypot(*P2(a, b))
    return z * (1.0 - sst(26.5, 32.5, r))


# ------------------------------------------------------------------ the ground
M['hlCream'] = material('hlCream', '#ece2bf', 0.85, vary='#e2d6ae', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
M['hlGold'] = material('hlGold', '#d9bb66', 0.85, vary='#cfae58', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.2 * S))
M['hlBottom'] = material('hlBottom', '#c9dcc3', 0.8)


class Travertine:
    """The valley floor's travertine: cream dams and walls, golden flows; kept clear of trees."""
    order = 0

    def __init__(self, land):
        self.i_cream = land.mat(M['hlCream'])
        self.i_gold = land.mat(M['hlGold'])
        self.i_bottom = land.mat(M['hlBottom'])

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN - 0.02:
            return None
        a, b = plan(x / S, y / S)
        w = Wf(b)
        if abs(a) > w + 0.8 + 0.8 * nzv:
            return None
        if 18.5 < b < 29.0 and abs(a) < 7.5:
            return self.i_cream if nzv < 0.5 else None
        if abs(a) > w - 0.5:
            return self.i_cream
        _z, kind = classify(a, b)
        if kind == 'crest':
            return self.i_cream
        if kind == 'bottom':
            return self.i_bottom
        return self.i_gold if nzv > 0.3 else self.i_cream

    def clear(self, x, y, r):
        a, b = plan(x / S, y / S)
        m = r / S
        if abs(a) < Wf(b) + 1.6 + m:
            return False
        if 17.5 - m < b < 30.0 + m and abs(a) < 9.0 + m:
            return False
        return True

    def dress(self):
        pass


land = Land(base=lambda x, y: H(*plan(x / S, y / S)) * S, grass=('#5f8f3a', '#699942'))
land.add(Travertine(land))
mountain(land, P2t(-16.0, 19.0), radius=0.36, height=0.5, seed=3312, snowline=0.5)
land.build(rings=360, segs=1100)

# ------------------------------------------------------------------ the water in each wet row, its colour by row
WATER = ['#3fbcc6', '#52c8bb', '#2ea6cf', '#5ccfc4', '#47b4d2']
for k, c in enumerate(WATER):
    M[f'hlWater{k}'] = material(f'hlWater{k}', c, 0.1, vary=c, vary_scale=1.0 / (2.0 * S), bump=0.03, bump_scale=1.0 / (0.5 * S))
for i in range(NR - 1):
    if not WET[i]:
        continue
    n = max(8, int(2 * (WP[i] + 0.2) / 0.25))
    xs = [-WP[i] - 0.2 + 2 * (WP[i] + 0.2) * j / n for j in range(n + 1)]
    pts = [(a, dam(i, a) + 0.3) for a in xs] + [(a, dam(i + 1, a) + 0.3) for a in reversed(xs)]
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(PL.p(*P2(a, b), L[i])) for a, b in pts])
    finish(f'pool{i}', bm, M[f'hlWater{(i * 3) % len(WATER)}'], smooth_sides=False)


# ------------------------------------------------------------------ the old temple on its terrace at the valley's head, and its gate
def hip_roof(role, a0, a1, b0, b1, z, rise):
    """A hipped roof over a0..a1 by b0..b1 from z, its ridge along a."""
    bm = K.bm(role)
    inset = (b1 - b0) / 2
    bv = [bm.verts.new(PL.p(*P2(a, b), z)) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
    rv = [bm.verts.new(PL.p(*P2(a, (b0 + b1) / 2), z + rise)) for a in (a0 + inset, a1 - inset)]
    bm.faces.new((bv[0], bv[1], rv[1], rv[0]))
    bm.faces.new((bv[1], bv[2], rv[1]))
    bm.faces.new((bv[2], bv[3], rv[0], rv[1]))
    bm.faces.new((bv[3], bv[0], rv[0]))
    bm.faces.new(list(reversed(bv)))


TB0, TB1 = 22.6, 27.0
K.solid('stone', [P2(a, b) for a, b in ((-5.6, 21.0), (5.6, 21.0), (5.6, 27.9), (-5.6, 27.9))], ZP - 0.6, ZP + 0.6)
K.solid('timber', [P2(a, b) for a, b in ((-4.4, TB0), (4.4, TB0), (4.4, TB1), (-4.4, TB1))], ZP + 0.5, ZP + 4.0)
for j in range(6):
    a = -4.4 + 8.8 * j / 5
    K.turned_box('timber', *P2(a, 21.9), 0.4, 0.4, ZP + 0.6, ZP + 4.0, TH)
K.turned_box('timber', *P2(0.0, 21.9), 9.2, 0.4, ZP + 3.6, ZP + 4.0, TH)
K.window(*P2(0.0, TB0), ZP + 0.6, 1.6, 2.6, *N2(0.0, -1.0), shape='rect', frame='timber', glass='dark', sill=False, bars=False)
for a in (-2.9, 2.9):
    K.window(*P2(a, TB0), ZP + 1.4, 1.6, 1.6, *N2(0.0, -1.0), shape='rect', frame='timber', glass='dark', sill=False, bars=True)
hip_roof('roof', -5.8, 5.8, 21.2, 27.8, ZP + 4.0, 2.6)
hip_roof('roof', -3.2, 3.2, 23.4, 25.6, ZP + 5.9, 1.4)
K.turned_box('roof', *P2(0.0, 24.5), 6.6, 0.4, ZP + 6.5, ZP + 7.4, TH)
for sa in (-1.0, 1.0):                                                # the gate below the terrace
    K.turned_box('timber', *P2(sa * 1.7, 19.3), 0.4, 0.4, zf(19.3) - 0.2, zf(19.3) + 3.6, TH)
K.turned_box('timber', *P2(0.0, 19.3), 4.0, 0.45, zf(19.3) + 3.0, zf(19.3) + 3.5, TH)
hip_roof('roof', -2.5, 2.5, 18.7, 19.9, zf(19.3) + 3.5, 0.9)

# ------------------------------------------------------------------ the boardwalk climbing beside the pools to the gate
WALK = [(Wf(b) + 1.4, b) for b in [-25.0 + 1.0 * k for k in range(42)]] + [(7.5, 17.6), (5.0, 18.6), (2.6, 19.0)]
WXY = [P2(a, b) for a, b in WALK]
DECK = []
for (x0, y0), (x1, y1) in zip(WXY, WXY[1:]):
    if math.hypot(x0, y0) > 31.0 or math.hypot(x1, y1) > 31.0:
        continue
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    z = land.z(cx * S, cy * S) / S + 0.45
    ang = math.atan2(y1 - y0, x1 - x0)
    ln = math.hypot(x1 - x0, y1 - y0) + 0.08
    K.turned_box('deck', cx, cy, ln, 1.8, z - 0.18, z, ang)
    K.turned_box('deck', cx, cy, 0.25, 0.25, z - 1.2, z - 0.18, ang)
    for s in (-0.85, 0.85):
        K.turned_box('rail', cx - s * math.sin(ang), cy + s * math.cos(ang), ln, 0.08, z + 0.85, z + 0.95, ang)
    DECK.append((cx, cy, z))


def off_walk(x, y, r):
    return any(math.hypot(x / S - px, y / S - py) < r / S + 1.8 for px, py, _z in DECK)


# ------------------------------------------------------------------ the forest on the slopes, people on the boardwalk
def slopes(x, y):
    a, b = plan(x / S, y / S)
    return (abs(a) - Wf(b) - 1.6) / 2.5


wood(land, slopes, kind='mixed', size=0.055, density=1.0, cap=260, seed=3313, gaps=0.25, avoid=off_walk)
SPOTS = []
for k in range(0, len(DECK), 5):
    cx, cy, z = DECK[k]
    SPOTS.append((cx, cy, z))
K.people(SPOTS[:8], PL.people_scale(1.5), seed=3314)

roles = {'stone': material('hlStone', '#b9b2a4', 0.85), 'timber': material('hlTimber', '#8b4a2f', 0.75), 'roof': material('hlRoof', '#5b6166', 0.7),
         'dark': material('hlDark', '#2b2826', 0.95), 'deck': material('hlDeck', '#7a5a3c', 0.85), 'rail': material('hlRail', '#5e4430', 0.85),
         'trim': material('hlTrim', '#d9d2c2', 0.8), 'glass': material('hlGlass', '#38434a', 0.35)}
K.build(roles)
render('huanglong')

# The Mozu-Furuichi Kofun Group, built to the HQ standard (hq.py, parts.py, scenery.py), drawn as its greatest
# tomb, the Daisen Kofun (Emperor Nintoku's, Sakai): the keyhole mound, a round rear mound and a square front
# one flaring to its front, raised in three tiers and grown over with old forest, the small platforms at its
# waist; the wide moat round it, its stone-faced outer edge; the wooded bank beyond; at the front the worship
# place across the water, its gravel court, the plain wooden torii, the stone fence and lanterns; the
# promenade round the moat, the park lawns and their trees out to the edge, visitors.
# Run: blender -b --factory-startup -P mozu-furuichi-kofun-group.py -- out.png 1024 out.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(4860)
R = 360.0

AV = math.atan2(0.73, 0.68)
VX, VY = math.cos(AV), math.sin(AV)                                   # away from the camera
UX, UY = VY, -VX                                                      # to the right on screen
PHI = math.radians(72.0)                                              # the mound's axis, its front towards the camera
AX, AY = math.cos(PHI) * UX + math.sin(PHI) * VX, math.cos(PHI) * UY + math.sin(PHI) * VY
BX, BY = -AY, AX


class RPlan(Plan):
    """The plan laid out in metres along the mound's axis (a, to the round end) and across it (b)."""

    def p(self, x, y, z=0.0):
        return Vector(((x * AX + y * BX) * self.S, (x * AY + y * BY) * self.S, G + z * self.S))

    def xy(self, x, y):
        return ((x * AX + y * BX) * self.S, (x * AY + y * BY) * self.S)

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        super().opening(lst, x, y, z, w, h, nx * AX + ny * BX, nx * AY + ny * BY, shape)


PL = RPlan(1.494 / R)
S = PL.S
K = Kit(PL)


def loc(x, y):
    """A tile point's plan metres (a, b)."""
    return ((x * AX + y * AY) / S, (x * BX + y * BY) / S)


def nz(x, y, f, s):
    return mnoise.noise(Vector((x * f, y * f, s)))


# ------------------------------------------------------------------ the keyhole: the round mound, the front mound flaring out, the waist platforms
RC, AC = 124.5, 138.5                                                 # the round mound's radius and centre
AF, WF = -223.0, 153.5                                                # the front's face and its half width
AN, WN = 58.0, 95.0                                                   # the waist, where the front mound meets the round one
SIDE = math.atan2(WF - WN, AN - AF)


def half_w(a):
    return WF + (WN - WF) * (a - AF) / (AN - AF)


def inside(a, b):
    """How far (a, b) lies inside the keyhole's foot, metres (negative outside)."""
    dc = RC - math.hypot(a - AC, b)
    dt = min(a - AF, (half_w(a) - abs(b)) * math.cos(SIDE)) if a < AN + 40.0 else -1e3
    return max(dc, dt)


def platform(a, b):
    """How far inside the waist's two small square platforms."""
    return 13.0 - max(abs(a - 30.0), abs(abs(b) - (half_w(30.0) + 11.0)))


WATER = -1.6                                                          # the moat's water, metres under the park
MOAT = 40.0                                                           # its width
TIER = 1.5                                                            # the mound's height drawn half as high again, so its tiers read


def h_m(a, b, x, y):
    d = inside(a, b)
    dp = platform(a, b)
    if d >= 0.0 or dp >= 0.0:
        zm = WATER + TIER * (11.0 * sst(0.0, 13.0, d) + 11.0 * sst(21.0, 34.0, d) + 12.0 * sst(42.0, 62.0, d) + 2.0 * sst(62.0, 115.0, d))
        return max(zm if d >= 0.0 else WATER, WATER + 7.0 * sst(0.0, 6.0, dp))
    if d > -MOAT:
        return WATER
    return WATER * (1.0 - sst(-MOAT - 0.2, -MOAT - 1.4, d)) + 0.4 * nz(x, y, 6.0, 2.1) * sst(-MOAT - 6.0, -MOAT - 20.0, d)


def h_land(x, y):
    a, b = loc(x, y)
    return h_m(a, b, x, y) * S * (1.0 - sst(1.30, 1.46, math.hypot(x, y)))


# the worship place across the moat from the front, the promenade round the moat, the approach to the worship place
WP = (AF - MOAT - 2.0, AF - MOAT - 42.0, 26.0)                         # its court: from a, to a, half width
PROM = -MOAT - 34.0                                                   # the promenade, as an inside() distance


def in_court(a, b):
    return WP[1] <= a <= WP[0] and abs(b) <= WP[2]


# ------------------------------------------------------------------ materials
M['kfWood'] = cavity(material('kfWood', '#a39478', 0.75, vary='#978a6f', vary_scale=1.0 / (0.6 * S), bump=0.2, bump_scale=1.0 / (0.08 * S)), 0.02, 0.6)
M['kfStone'] = cavity(material('kfStone', '#aaa699', 0.85, vary='#a09c8f', vary_scale=1.0 / (0.8 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)), 0.02, 0.6)
M['kfCopper'] = cavity(material('kfCopper', '#5d8c7a', 0.6, vary='#679684', vary_scale=1.0 / (0.8 * S)), 0.02, 0.6)
M['kfBoard'] = material('kfBoard', '#e9e4d6', 0.7)
M['kfIron'] = material('kfIron', '#3e4144', 0.6, metallic=0.4)


class Grounds:
    order = 5

    def __init__(self):
        self.i_water = land.mat(material('kfMoat', '#3f6f68', 0.06, vary='#467a70', vary_scale=4, coat=0.8, bump=0.05, bump_scale=30))
        self.i_edge = land.mat(cavity(masonry('kfRevet', '#9b978a', '#7f7b70', scale=1.0 / (1.2 * S), rough=0.85, vary='#a19d90'), 0.02, 0.6))
        self.i_gravel = land.mat(material('kfGravel', '#d2cab5', 0.95, vary='#c6bea8', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)))
        self.i_path = land.mat(material('kfPath', '#b9ae95', 0.95, vary='#ab9f87', vary_scale=1.0 / (3.0 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)))
        self.i_litter = land.mat(material('kfLitter', '#46592f', 0.95, vary='#4f6234', vary_scale=1.0 / (3.0 * S), bump=0.3, bump_scale=1.0 / (0.2 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        a, b = loc(x, y)
        d = inside(a, b)
        r = math.hypot(x, y)
        if d >= 0.0 or platform(a, b) >= 0.0:
            return self.i_litter if d > 0.6 or platform(a, b) > 0.6 else self.i_water
        if d > -MOAT - 0.3:
            return self.i_water
        if d > -MOAT - 1.6:
            return self.i_edge
        if in_court(a, b):
            return self.i_gravel
        fade = r < 1.30 + 0.05 * nz(x, y, 8.0, 1.3)
        if abs(d - PROM) < 3.0 + 0.4 * nz(x, y, 30.0, 0.4) and fade:
            return self.i_path
        if a < WP[1] and abs(b) < 3.5 + 0.4 * nz(x, y, 30.0, 0.9) and fade:
            return self.i_path
        return None

    def clear(self, x, y, r):
        a, b = loc(x, y)
        rr = r / S
        d = inside(a, b)
        if platform(a, b) > 1.5 + rr:
            return True
        if d > -MOAT - 2.5 - rr and d < 0.5:
            return False
        if WP[1] - 14.0 - rr <= a <= WP[0] + 4.0 + rr and abs(b) <= WP[2] + 12.0 + rr:
            return False
        if abs(d - PROM) < 5.0 + rr or (a < WP[1] and abs(b) < 6.0 + rr):
            return False
        return True

    def dress(self):
        return None


land = Land(base=h_land, grass=('#5f8b3e', '#6a9545'), earth='#6d5f45', cut='#615440')
land.add(Grounds())
land.build(rings=420, segs=1260)

# ------------------------------------------------------------------ the worship place: the torii, the stone fence on the moat's edge, lanterns, a notice board
Z = 0.0
TK = 1.6                                                              # the torii and the fence drawn larger, so they show
TA = WP[0] - 10.0                                                     # the torii, facing the mound
TH, TS = 7.5 * TK, 3.6 * TK                                           # its height, its posts' half span
for s_ in (-1, 1):
    cylinder(f'kfPost{s_}', M['kfWood'], 0.42 * TK * S, (TH + 0.3) * S, PL.p(TA, s_ * TS, Z - 0.3), segs=16)
    cylinder(f'kfFoot{s_}', M['kfStone'], 0.6 * TK * S, 0.5 * TK * S, PL.p(TA, s_ * TS, Z - 0.2), segs=16)
K.box('wood', TA - 0.45 * TK, -TS - 1.6 * TK, TA + 0.45 * TK, TS + 1.6 * TK, Z + TH - 0.2 * TK, Z + TH + 0.55 * TK)    # the kasagi, the top beam
K.box('wood', TA - 0.3 * TK, -TS - 0.9 * TK, TA + 0.3 * TK, TS + 0.9 * TK, Z + TH - 1.9 * TK, Z + TH - 1.35 * TK)    # the nuki, the tie beam
K.box('wood', TA - 0.22 * TK, -0.4 * TK, TA + 0.22 * TK, 0.4 * TK, Z + TH - 1.35 * TK, Z + TH - 0.2 * TK)           # the post between them
for s_ in (-1, 1):                                                    # the top beam's ends turned up
    K.box('wood', TA - 0.36 * TK, s_ * (TS + 1.6 * TK) - 0.35 * TK, TA + 0.36 * TK, s_ * (TS + 1.6 * TK) + 0.35 * TK, Z + TH - 0.1 * TK,
          Z + TH + 0.72 * TK)
FA = WP[0] - 1.0                                                      # the stone fence along the water, its posts and rails
b = -WP[2]
while b <= WP[2] + 0.01:
    K.box('stone', FA - 0.22 * TK, b - 0.22 * TK, FA + 0.22 * TK, b + 0.22 * TK, Z - 0.3, Z + 1.5 * TK)
    K.box('stone', FA - 0.3 * TK, b - 0.3 * TK, FA + 0.3 * TK, b + 0.3 * TK, Z + 1.5 * TK, Z + 1.7 * TK)
    b += 2.6 * TK
for zz in (Z + 0.45 * TK, Z + 1.15 * TK):
    K.box('stone', FA - 0.12 * TK, -WP[2], FA + 0.12 * TK, WP[2], zz, zz + 0.2 * TK)
for s_ in (-1, 1):                                                    # stone lanterns either side of the way in
    lb = s_ * 9.0
    la = TA - 9.0
    K.box('stone', la - 0.7, lb - 0.7, la + 0.7, lb + 0.7, Z - 0.2, Z + 0.4)
    cylinder(f'kfLanternShaft{s_}', M['kfStone'], 0.28 * S, 1.6 * S, PL.p(la, lb, Z + 0.4), segs=12)
    K.box('stone', la - 0.55, lb - 0.55, la + 0.55, lb + 0.55, Z + 2.0, Z + 2.3)
    K.box('stone', la - 0.4, lb - 0.4, la + 0.4, lb + 0.4, Z + 2.3, Z + 3.0)
    K.relief('dark', la - 0.4, lb, -1.0, 0.0, -0.05, 0.03, [(-0.2, Z + 2.4), (0.2, Z + 2.4), (0.2, Z + 2.85), (-0.2, Z + 2.85)])
    K.hip('stone', la - 0.75, lb - 0.75, la + 0.75, lb + 0.75, Z + 3.0, 0.7, over=0.1)
    K.blob('stone', la, lb, Z + 3.85, 0.2, 1.0)
for s_ in (-1, 1):                                                    # the low stone kerbs of the court
    K.box('stone', WP[1], s_ * WP[2] - 0.3, WP[0] - 1.4, s_ * WP[2] + 0.3, Z - 0.3, Z + 0.35)
NB = (WP[1] + 10.0, WP[2] - 4.0)                                       # the notice board
for o in (-1.2, 1.2):
    K.box('wood', NB[0] - 0.1, NB[1] + o - 0.1, NB[0] + 0.1, NB[1] + o + 0.1, Z - 0.3, Z + 2.4)
K.box('board', NB[0] - 0.08, NB[1] - 1.4, NB[0] + 0.08, NB[1] + 1.4, Z + 1.0, Z + 2.2)
K.hip('copper', NB[0] - 0.5, NB[1] - 1.7, NB[0] + 0.5, NB[1] + 1.7, Z + 2.4, 0.5, over=0.05)

# ------------------------------------------------------------------ visitors: at the worship place, on the promenade
SPOTS = []
for _ in range(12):
    SPOTS.append((rng.uniform(WP[1] + 3.0, WP[0] - 4.0), rng.uniform(-WP[2] + 3.0, WP[2] - 3.0), Z))
for k in range(26):
    t = 2 * math.pi * k / 26 + rng.uniform(-0.05, 0.05)
    a, b_ = AC, 0.0
    for _ in range(60):                                               # walk out from the mound to the promenade's line
        pa = a + math.cos(t) * 6.0
        pb = b_ + math.sin(t) * 6.0
        if inside(pa, pb) < PROM:
            break
        a, b_ = pa, pb
    x, y = PL.xy(a, b_)
    if math.hypot(x, y) < 1.24:
        SPOTS.append((a, b_, land.z(x, y) / S))
K.people(SPOTS, PL.people_scale(1.5), seed=4861)

K.build({'wood': M['kfWood'], 'stone': M['kfStone'], 'copper': M['kfCopper'], 'board': M['kfBoard'], 'dark': M['kfIron']})

# ------------------------------------------------------------------ the forest over the mound, the wooded bank, the park's trees; grass in drifts
def on_mound(x, y):
    a, b = loc(x, y)
    return max(inside(a, b), platform(a, b)) - 0.5


wood(land, lambda x, y: 0.6 if on_mound(x, y) > 0.0 else -1.0, kind='broadleaf', size=0.034, density=1.9, cap=1900, seed=4870,
     colours=('#426d35', '#4a773a', '#55833f'), edge=0.05, gaps=0.04, trunks=False)


def bank(x, y):
    a, b = loc(x, y)
    d = inside(a, b)
    return 0.4 if -MOAT - 4.0 > d > PROM + 6.0 else -1.0


wood(land, bank, kind='broadleaf', size=0.026, density=0.75, cap=380, seed=4871, colours=('#4c7b38', '#588841', '#456f33'), edge=0.3, gaps=0.25,
     trunks=True)


def park(x, y):
    a, b = loc(x, y)
    return 0.3 if inside(a, b) < PROM - 7.0 else -1.0


for k, (ga, gb, gr) in enumerate(((-150.0, -235.0, 28.0), (120.0, -215.0, 30.0), (-120.0, 230.0, 30.0), (190.0, 175.0, 26.0), (-300.0, 140.0, 22.0))):
    gx, gy = PL.xy(ga, gb)
    wood(land, (gx, gy, gr * S), kind='broadleaf', size=0.028, density=1.0, cap=30, seed=4872 + k, colours=('#4f7e3a', '#5b8b43', '#47733a'),
         edge=0.4, gaps=0.2, trunks=True)
grass_drifts(land, lambda x, y: 0.3 if park(x, y) > 0.0 and nz(x, y, 6.0, 4.4) > 0.15 else -1.0, size=0.02, density=0.9, cap=350, seed=4873,
             colours=('#6f9a46', '#7ea551', '#5e8a3c'))
render('mozu-furuichi-kofun-group')

# Khinalig and the Koc Yolu Route (Azerbaijan): the high stone village, built to the HQ standard (hq.py,
# parts.py, scenery.py), laid out in metres in a frame turned so its front slope faces the camera (a
# across, b back). The village stacked up its round hill: rings of grey stone houses one above another,
# their flat earth roofs the yards of the houses above, small dark windows looking out downhill, hay
# stacked on the roofs, chimneys; the little mosque and its minaret on the top; packed-earth lanes
# winding between the rings; the green summer pastures round the foot of the hill; people in the lanes.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, grass_drifts, RIM_IN

setup(base=False)
rng = random.Random(3611)
PL = Plan(1.494 / 40.0)
S = PL.S
K = Kit(PL)

TH = math.radians(-32.0)                                              # the hill's front slope to the camera
CT, SN = math.cos(TH), math.sin(TH)
HA, HB = 0.0, 2.0                                                     # the hilltop
HR, HH = 34.0, 15.0                                                   # the hill's foot radius and height


def P2(a, b):
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return P2(na, nb)


def plan(x, y):
    return x * CT + y * SN, -x * SN + y * CT


def H(a, b):
    """The hill, metres: a rounded dome, with a gentle swell of pasture round its foot inside the rim."""
    r = math.hypot(a - HA, b - HB)
    z = HH * max(0.0, 1.0 - (r / HR) ** 2) ** 1.5
    rr = math.hypot(*P2(a, b))
    z += (1.6 + 1.2 * math.sin(a * 0.17 + 0.4) * math.cos(b * 0.14 - 0.3)) * sst(27.0, 33.0, r) * (1.0 - sst(34.5, 39.0, rr))
    return z


def VR(a, b):
    """The village's edge, metres from the hilltop, ragged."""
    t = math.atan2(b - HB, a - HA)
    return 31.0 + 1.2 * math.sin(5.0 * t + 0.8) + 0.8 * math.sin(9.0 * t)


# ------------------------------------------------------------------ the ground: the lanes' packed earth in the village, pasture beyond
M['khLane'] = material('khLane', '#a39883', 0.92, vary='#988d78', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
M['khWorn'] = material('khWorn', '#7f8c56', 0.92, vary='#75824e', vary_scale=1.0 / (1.2 * S), bump=0.2, bump_scale=1.0 / (0.15 * S))


class Village:
    """The village's lanes, kept clear of anything else."""
    order = 0

    def __init__(self, land):
        self.i_lane = land.mat(M['khLane'])
        self.i_worn = land.mat(M['khWorn'])

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN - 0.02:
            return None
        a, b = plan(x / S, y / S)
        if math.hypot(a - HA, b - HB) >= VR(a, b):
            return None
        m = math.sin(a * 0.9 + b * 0.4) * math.cos(b * 0.7 - a * 0.3) + 0.5 * math.sin(a * 2.1 - b * 1.7)
        return self.i_worn if m > 0.2 else self.i_lane                # the lanes' earth, worn grass between

    def clear(self, x, y, r):
        a, b = plan(x / S, y / S)
        return math.hypot(a - HA, b - HB) > VR(a, b) + 1.0 + r / S

    def dress(self):
        pass


land = Land(base=lambda x, y: H(*plan(x / S, y / S)) * S, grass=('#4a7430', '#56823a'), earth='#4f7a34', cut='#4b7332')
land.add(Village(land))
land.build()


def gz(a, b):
    x, y = P2(a, b)
    return land.z(x * S, y * S) / S


# ------------------------------------------------------------------ materials
M['khStone'] = masonry('khStone', '#9b968d', '#7f7a71', scale=1.0 / (0.55 * S), vary='#928d84')
M['khStone2'] = masonry('khStone2', '#a59c8c', '#857c6d', scale=1.0 / (0.55 * S), vary='#9a9182')
M['khRoof'] = material('khRoof', '#857b6b', 0.95, vary='#7a705f', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.2 * S))
M['khHay'] = material('khHay', '#c9a85a', 0.95, vary='#b9984d', vary_scale=1.0 / (0.4 * S), bump=0.4, bump_scale=1.0 / (0.08 * S))
M['khWood'] = material('khWood', '#5b3d27', 0.8)
M['khDark'] = material('khDark', '#2b2826', 0.95)
M['khIron'] = material('khIron', '#3a3c3e', 0.5, metallic=0.5)


def at(r, t):
    return HA + r * math.cos(t), HB + r * math.sin(t)


# ------------------------------------------------------------------ the houses: dense and irregular up the slope, each turned roughly downhill,
# each one's flat roof level with the lane or yard of the house above it
HOUSES = []
for _ in range(24000):
    if len(HOUSES) >= 80:
        break
    r = 29.0 * math.sqrt(rng.uniform(0.05, 1.0))
    t = rng.uniform(0.0, 2 * math.pi)
    if r < 6.5:
        continue
    w, d = rng.uniform(4.4, 6.8), rng.uniform(3.8, 5.4)
    a, b = at(r, t)
    rad = 0.5 * math.hypot(w, d)
    if any(math.hypot(a - oa, b - ob) < 0.7 * (rad + orad) + 0.3 for oa, ob, orad, *_rest in HOUSES):
        continue
    HOUSES.append((a, b, rad, w, d, t + rng.uniform(-0.45, 0.45)))
HAY = set(rng.sample(range(len(HOUSES)), 2))
for n_house, (ca, cb, _rad, w, d, th) in enumerate(HOUSES):
    na, nb = math.cos(th), math.sin(th)                               # downhill, out of the front
    va, vb = -nb, na
    pts = [(ca + sa * na * d / 2 + sv * va * w / 2, cb + sa * nb * d / 2 + sv * vb * w / 2) for sa, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    zs = [gz(a, b) for a, b in pts] + [gz(ca, cb)]
    z0, z1 = min(zs) - 0.4, max(zs) + rng.uniform(0.2, 0.7)           # the roof level with the ground behind: the yard of the house above
    z1 = max(z1, min(zs) + 2.8)
    role = 'stone' if rng.random() < 0.6 else 'stone2'
    K.solid(role, [P2(a, b) for a, b in pts], z0, z1)
    K.solid('roof', [P2(ca + 1.06 * (a - ca), cb + 1.06 * (b - cb)) for a, b in pts], z1, z1 + 0.3)
    nrm = N2(na, nb)
    fa, fb = ca + na * d / 2, cb + nb * d / 2
    lo = gz(fa, fb)
    for u in (-w * 0.25, w * 0.25):                                   # small windows looking downhill
        pa, pb = fa + va * u, fb + vb * u
        K.window(*P2(pa, pb), lo + 1.0, 0.8, 1.0, *nrm, shape='rect', frame='wood', glass='dark', sill=False, bars=False)
        if z1 - lo > 5.0:
            K.window(*P2(pa, pb), z1 - 2.0, 0.8, 1.0, *nrm, shape='rect', frame='wood', glass='dark', sill=False, bars=False)
    if n_house in HAY:                                                # hay stacked on a roof
        for j, (u, v) in enumerate(((-0.25, -0.2), (0.15, 0.1), (0.3, -0.25))):
            hx, hy = P2(ca + na * d * v + va * w * u, cb + nb * d * v + vb * w * u)
            hh = rng.uniform(1.6, 2.1)
            lathe(f'hay{n_house}_{j}', M['khHay'], [(hh * 0.62 * S, 0.0), (hh * 0.6 * S, hh * 0.45 * S), (hh * 0.35 * S, hh * 0.85 * S), (0.0, hh * S)],
                  PL.p(hx, hy, z1 + 0.3), segs=16, smooth=True)
    elif rng.random() < 0.35:                                         # a chimney at the back
        K.turned_box('stone', *P2(ca - na * d * 0.3, cb - nb * d * 0.3), 0.6, 0.6, z1, z1 + 1.1, TH + th)


# ------------------------------------------------------------------ the little mosque and its minaret on the hilltop
zt = gz(HA, HB)
MQ = [P2(HA + a, HB + b) for a, b in ((-3.6, -2.6), (3.6, -2.6), (3.6, 2.6), (-3.6, 2.6))]
K.solid('stone', MQ, zt - 0.6, zt + 4.2)
K.solid('roof', [P2(HA + a, HB + b) for a, b in ((-3.8, -2.8), (3.8, -2.8), (3.8, 2.8), (-3.8, 2.8))], zt + 4.2, zt + 4.5)
for u in (-2.0, 0.0, 2.0):
    K.window(*P2(HA + u, HB - 2.6), zt + (0.0 if u == 0.0 else 1.6), 1.0 if u else 1.2, 1.4 if u else 2.2, *N2(0.0, -1.0), shape='round', frame='wood',
             glass='dark', sill=False, bars=False)
mx, my = P2(HA + 2.4, HB + 1.4)
K.turned_box('stone2', mx, my, 1.8, 1.8, zt + 4.0, zt + 9.0, TH)
K.turned_box('roof', mx, my, 2.1, 2.1, zt + 9.0, zt + 9.3, TH)
K.polygon_roof('roof', [P2(HA + 2.4 + a, HB + 1.4 + b) for a, b in ((-1.05, -1.05), (1.05, -1.05), (1.05, 1.05), (-1.05, 1.05))], (mx, my, zt + 11.0), zt + 9.3)
K.turned_box('iron', mx, my, 0.12, 0.12, zt + 11.0, zt + 11.8, TH)

# ------------------------------------------------------------------ the mountain pasture out to the rim, people in the lanes
def pasture(x, y):
    a, b = plan(x / S, y / S)
    return (math.hypot(a - HA, b - HB) - VR(a, b) - 1.5) / 2.0


grass_drifts(land, pasture, size=0.022, density=1.3, cap=480, seed=3613, colours=('#4f7a34', '#5a8538', '#45702e'))

SPOTS = []
for _ in range(3000):
    if len(SPOTS) >= 12:
        break
    a, b = at(rng.uniform(8.0, 30.0), rng.uniform(0.0, 2 * math.pi))
    if any(math.hypot(a - oa, b - ob) < orad + 0.6 for oa, ob, orad, *_rest in HOUSES):
        continue
    x, y = P2(a, b)
    if math.hypot(x, y) > 37.0 or any(math.hypot(x - p, y - q) < 3.0 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, gz(a, b)))
K.people(SPOTS, PL.people_scale(1.5), seed=3612)

roles = {'stone': M['khStone'], 'stone2': M['khStone2'], 'roof': M['khRoof'], 'wood': M['khWood'], 'dark': M['khDark'], 'iron': M['khIron'],
         'glass': M['khDark']}
K.build(roles)
render('khinalig-and-the-koc-yolu-route')

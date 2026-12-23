# Dilmun Burial Mounds (Bahrain), built to the HQ standard (hq.py, parts.py, scenery.py), laid out in
# metres in a frame turned square to the camera (a across, +b away). A field of the Dilmun tumuli on the
# desert gravel: two of the great royal mounds of A'ali at the back, each girdled by the stub of its
# stone ring wall, and round them the small mounds packed close, every one a little different; a road
# across the front, the edge of A'ali village with its flat-roofed houses and date palms on the right,
# visitors at the royal mounds. The ground and the mounds are one scenery.py Land.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, grass_drifts, RIM_IN
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(2611)
PL = Plan(1.494 / 56.0)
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


# ------------------------------------------------------------------ the mounds: two royal ones, then the small ones packed round them
ROYAL = [(-15.0, 17.0, 17.0, 12.0), (19.0, 24.0, 14.0, 10.0)]          # (a, b, radius, height)
ROAD_B = -33.0
VILLAGE = (27.0, 52.0, -27.0, 2.0)


def in_village(a, b, m=0.0):
    return VILLAGE[0] - m < a < VILLAGE[1] + m and VILLAGE[2] - m < b < VILLAGE[3] + m


MOUNDS = list(ROYAL)
for _ in range(80000):
    if len(MOUNDS) >= 320:
        break
    a, b = rng.uniform(-54.0, 54.0), rng.uniform(-54.0, 54.0)
    r = rng.uniform(2.2, 5.6)
    if math.hypot(a, b) > 51.0 - r or abs(b - ROAD_B) < 4.5 + r or in_village(a, b, r + 2.0):
        continue
    if any(math.hypot(a - ra, b - rb) < rr + r + 2.5 for ra, rb, rr, _h in ROYAL):
        continue
    if any(math.hypot(a - ma, b - mb) < (r + mr) * 0.86 for ma, mb, mr, _h in MOUNDS[2:]):
        continue
    MOUNDS.append((a, b, r, 1.4 * rng.uniform(1.1, 2.4) * (r / 3.7) ** 0.6))
BUCKET = {}
for m in MOUNDS:
    ma, mb, mr, _h = m
    for i in range(int(math.floor((ma - mr) / 8.0)), int(math.floor((ma + mr) / 8.0)) + 1):
        for j in range(int(math.floor((mb - mr) / 8.0)), int(math.floor((mb + mr) / 8.0)) + 1):
            BUCKET.setdefault((i, j), []).append(m)


def H(a, b):
    h = 0.0
    for ma, mb, mr, mh in BUCKET.get((int(math.floor(a / 8.0)), int(math.floor(b / 8.0))), ()):
        d = math.hypot(a - ma, b - mb) / mr
        if d < 1.0:
            h = max(h, mh * (1.0 - d * d * d) ** 1.2)              # a rounded dome: flattened crown, convex shoulders
    h += 0.06 * mnoise.noise(Vector((a * 0.2, b * 0.2, 2.6)))
    return h * (1.0 - sst(52.0, 55.6, math.hypot(a, b)))


class Gravel:
    """The mounds' looser, darker gravel, picked by their own height (its edge ragged by noise)."""
    order = 0

    def __init__(self, land):
        self.i = land.mat(material('dmMound', '#a5794a', 0.95, vary='#976c41', vary_scale=40.0, bump=0.4, bump_scale=700.0))
        self.road = land.mat(material('dmRoad', '#5f5b57', 0.85, vary='#57534f', vary_scale=30.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        a, b = plan(x / S, y / S)
        if abs(b - ROAD_B) < 3.2 and math.hypot(a, b) < 53.0:
            return self.road
        hm = z / S
        return self.i if hm > 0.35 + 0.15 * mnoise.noise(Vector((a * 0.3, b * 0.3, 5.1))) else None

    def clear(self, x, y, r):
        a, b = plan(x / S, y / S)
        return H(a, b) < 0.2 and abs(b - ROAD_B) > 4.0 + r / S

    def dress(self):
        pass


land = Land(base=lambda x, y: H(*plan(x / S, y / S)) * S, grass=('#dcc79f', '#d3bd93'))
land.add(Gravel(land))
land.build()

# ------------------------------------------------------------------ materials
M['dmStone'] = material('dmStone', '#bfae8e', 0.9, vary='#b09f80', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.15 * S))
M['dmWall'] = cavity(material('dmWall', '#e6dcc6', 0.88, vary='#ddd2ba', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['dmTrim'] = material('dmTrim', '#f2ede1', 0.8)
M['dmDoor'] = boarded(material('dmDoor', '#6a4a2d', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['dmGlass'] = material('dmGlass', '#3c454b', 0.35)
M['dmPalm'] = material('dmPalm', '#5c7f36', 0.8)

# ------------------------------------------------------------------ the royal mounds' ring walls: the stub of coursed stone, broken here and there
for ra, rb, rr, rh in ROYAL:
    R = rr + 0.6
    n = 72
    for k in range(n):
        if rng.random() < 0.16:
            continue
        t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        hgt = rng.uniform(0.7, 1.3)
        pts = [P2(ra + R * math.cos(t0), rb + R * math.sin(t0)), P2(ra + R * math.cos(t1), rb + R * math.sin(t1)),
               P2(ra + (R - 1.1) * math.cos(t1), rb + (R - 1.1) * math.sin(t1)), P2(ra + (R - 1.1) * math.cos(t0), rb + (R - 1.1) * math.sin(t0))]
        pts.reverse()
        K.solid('stone', pts, -0.3, hgt)

# ------------------------------------------------------------------ the edge of A'ali: flat-roofed houses with parapets, date palms
HOUSES = [(30.0, 38.0, -24.0, -16.0, 6.4), (39.5, 47.0, -22.0, -14.5, 3.6), (29.0, 36.0, -12.0, -5.0, 3.6), (37.5, 45.5, -11.5, -3.0, 6.4)]
for a0, a1, b0, b1, h in HOUSES:
    poly = rect(a0, a1, b0, b1)
    zb = min(H(a, b) for a in (a0, a1) for b in (b0, b1))
    K.solid('wall', poly, zb - 0.4, h)
    K.band('trim', poly, h, h + 0.9, -0.3)
    nfx, nfy = N2(0.0, -1.0)
    n = max(2, int((a1 - a0) / 2.6))
    for k in range(n):
        u = a0 + (a1 - a0) * (k + 0.5) / n
        if k == n // 2:
            K.window(*P2(u, b0), 0.0, 1.2, 2.3, nfx, nfy, shape='rect', frame='trim', glass='door', sill=False, bars=False)
        else:
            K.window(*P2(u, b0), 1.0, 1.0, 1.4, nfx, nfy, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
        if h > 5.0:
            K.window(*P2(u, b0), 4.0, 1.0, 1.4, nfx, nfy, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
    nsx, nsy = N2(-1.0, 0.0)
    K.window(*P2(a0, (b0 + b1) / 2), 1.0, 1.0, 1.4, nsx, nsy, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
for j, (a, b) in enumerate(((27.0, -27.5), (37.5, -27.0), (48.0, -10.0), (26.5, -1.5), (34.0, 1.0), (44.0, 0.5), (49.0, -21.0))):
    x, y = P2(a, b)
    if math.hypot(x, y) < 51.5:
        K.palm(x, y, rng.uniform(7.0, 9.0), z=H(a, b), name=f'palm{j}')


# ------------------------------------------------------------------ desert scrub between the mounds, visitors at the royal mounds
def scrub(x, y):
    a, b = plan(x / S, y / S)
    return -1.0 if in_village(a, b, 1.0) else 1.0 - math.hypot(x, y) / 1.5


grass_drifts(land, scrub, size=0.022, density=0.5, cap=140, seed=2612, colours=('#9b9a5a', '#a8a265', '#8c8c50'))

SPOTS = []
for ra, rb, rr, rh in ROYAL:
    for k in range(4):
        t = math.radians(-90.0 + rng.uniform(-60.0, 60.0))
        a, b = ra + (rr + 2.2) * math.cos(t), rb + (rr + 2.2) * math.sin(t)
        SPOTS.append((*P2(a, b), H(a, b)))
for a, b in ((-24.0, ROAD_B + 4.6), (5.0, ROAD_B + 4.4)):
    SPOTS.append((*P2(a, b), H(a, b)))
K.people(SPOTS, PL.people_scale(1.5), seed=2613)

K.build({'stone': M['dmStone'], 'wall': M['dmWall'], 'trim': M['dmTrim'], 'door': M['dmDoor'], 'glass': M['dmGlass'], 'palm': M['dmPalm']})
render('dilmun-burial-mounds')

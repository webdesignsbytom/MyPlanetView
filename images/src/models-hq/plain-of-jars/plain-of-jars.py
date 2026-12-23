# The Plain of Jars in the high-quality look (hq.py, parts.py, scenery.py): Site 1, Thong Hai Hin, in Laos. On a
# low grassy rise, the Iron Age jars hewn from grey sandstone stand in loose groups: rough, thick-walled,
# hollow, some leaning, some broken at the rim, a few fallen on their sides, their stone lids lying by them;
# Hai Jeuam, the biggest, in the middle. A worn walkway winds through them past grassed-over bomb craters;
# woods in clumps round the back. Visitors on the path. The jars drawn a little larger than life so they read.
# Run: blender -b --factory-startup -P plain-of-jars.py -- plain-of-jars-1024.png 1024 plain-of-jars.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
import scenery as SC
from mathutils import noise as mnoise

setup(base=False)
S = 0.11
PJ = Plan(S)
KJ = Kit(PJ)
BIG = 1.3                                     # the jars drawn this much larger than life


def nz(x, y, z=0.0):
    return mnoise.noise(Vector((x, y, z)))


# bomb craters (x, y, radius, depth), grassed over; the walkway through the site
CRATERS = [(-0.78, -0.42, 0.23, 0.07), (0.86, 0.38, 0.2, 0.06), (0.62, -0.7, 0.16, 0.05)]
PATH = [(0.05, -1.5), (0.0, -1.05), (-0.22, -0.62), (-0.22, -0.22), (0.02, 0.12), (-0.08, 0.55), (-0.38, 0.95),
        (-0.5, 1.45)]
PW = 0.05


def path_d(x, y):
    best = 9.0
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def base(x, y):
    z = 0.1 * math.exp(-((x + 0.05) ** 2 + (y - 0.2) ** 2) / 1.2) + 0.008 * nz(x * 1.6, y * 1.6, 3.7) \
        + 0.014 * nz(x * 0.7, y * 0.7, 1.1)
    for cx, cy, r, dp in CRATERS:
        d = math.hypot(x - cx, y - cy) / r
        if d < 1.0:
            z -= dp * (1.0 - d * d) ** 1.4
        z += 0.22 * dp * math.exp(-((d - 1.0) / 0.25) ** 2)
    return z


class Site:
    """The walkway's worn earth and the craters' bare floors."""
    order = 0

    def __init__(self, land):
        self.path = land.mat(material('pjPath', '#a88a62', 0.95, vary='#9a7d57', vary_scale=40.0, bump=0.3, bump_scale=300.0))
        self.bare = land.mat(material('pjCrater', '#8c7352', 0.95, vary='#7d6648', vary_scale=40.0, bump=0.3, bump_scale=300.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        if path_d(x, y) < PW + 0.012 * nz(x * 9.0, y * 9.0, 2.0):
            return self.path
        for cx, cy, r, dp in CRATERS:
            if math.hypot(x - cx, y - cy) < r * (0.5 + 0.12 * nz(x * 7.0, y * 7.0, 5.0)):
                return self.bare
        return None

    def clear(self, x, y, r):
        if path_d(x, y) < PW + r + 0.02:
            return False
        return all(math.hypot(x - cx, y - cy) > cr * 1.1 + r for cx, cy, cr, dp in CRATERS)

    def dress(self):
        pass


land = Land(base=base, grass=('#8a9f4a', '#94a752'), earth='#8c7352')
site = land.add(Site(land))
land.build(rings=320, segs=1000)

# ------------------------------------------------------------------ the jars
# a jar's profile as fractions of its radius and height: out and up, over the flat rim, down inside to the floor
JAR = [(0.93, -0.12), (0.96, 0.0), (1.0, 0.22), (1.02, 0.5), (0.99, 0.78), (0.93, 0.93), (0.88, 1.0),
       (0.7, 1.0), (0.66, 0.93), (0.68, 0.62), (0.62, 0.38), (0.4, 0.33)]
JFLOOR = 0.32
LID = [(0.98, -0.04), (1.0, 0.05), (0.9, 0.11), (0.55, 0.14), (0.2, 0.15)]
LTOP = 0.155


def revolve(prof, top, r, h, seed, broken=0.0, na=44):
    """Local verts and faces of a rough solid of revolution: the radius worn by noise, a broken rim's lip
    dropped on one side, the middle closed with a fan."""
    ph = seed * 1.37
    V, F, rows = [], [], []
    for pr, pz in prof:
        row = []
        for i in range(na):
            a = 2 * math.pi * i / na
            ca, sa = math.cos(a), math.sin(a)
            w = 1.0 + 0.06 * nz(ca * 2.5 + ph, sa * 2.5, pz * 2.0) + 0.025 * nz(ca * 8.0, sa * 8.0 + ph, pz * 6.0)
            zz = pz + 0.01 * nz(ca * 6.0, sa * 6.0, pz * 9.0 + ph)
            if broken > 0.0 and pz > 0.7:
                zz -= broken * max(0.0, math.cos(a - ph)) ** 3 * (pz - 0.55) / 0.45
            row.append(len(V))
            V.append(Vector((pr * r * w * ca, pr * r * w * sa, zz * h)))
        rows.append(row)
    for j in range(len(rows) - 1):
        for i in range(na):
            k = (i + 1) % na
            F.append((rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]))
    V.append(Vector((0.0, 0.0, top * h)))
    for i in range(na):
        F.append((rows[-1][i], rows[-1][(i + 1) % na], len(V) - 1))
    return V, F


STONES = [scenery_rock('pjJarA', '#a59d8b', dark='#8a8873', scale=0.05), scenery_rock('pjJarB', '#9a9384', dark='#82806c', scale=0.05),
          scenery_rock('pjJarC', '#aca390', dark='#918b74', scale=0.05)]
PARTS = [([], [], []) for _ in STONES]


def put(V, F, m, stone):
    pv, pf, _ = PARTS[stone]
    b = len(pv)
    pv += [tuple(m @ v) for v in V]
    pf += [tuple(b + i for i in f) for f in F]


rng = random.Random(870258)
JARS = []                                      # (x, y, footprint radius)


def free(x, y, rr):
    if math.hypot(x, y) + rr > RIM_IN - 0.08 or path_d(x, y) < PW + rr + 0.04:
        return False
    if any(math.hypot(x - cx, y - cy) < cr * 1.05 + rr for cx, cy, cr, dp in CRATERS):
        return False
    return all(math.hypot(x - ox, y - oy) > rr + orr + 0.07 for ox, oy, orr in JARS)


def jar(x, y, rm, hm, lean, broken, lying=False):
    r, h = rm * S * BIG, hm * S * BIG
    V, F = revolve(JAR, JFLOOR, r, h, len(JARS) + 1, broken)
    rot = rng.uniform(0.0, 2 * math.pi)
    if lying:
        zg = land.ground(x, y, h * 0.5)
        m = (Matrix.Translation((x, y, G + zg + r * 0.88)) @ Matrix.Rotation(rot, 4, 'Z')
             @ Matrix.Rotation(math.pi / 2 - 0.06, 4, 'Y') @ Matrix.Translation((0.0, 0.0, -h * 0.5)))
        JARS.append((x, y, h * 0.55))
    else:
        zg = land.ground(x, y, r)
        m = Matrix.Translation((x, y, G + zg)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(lean, 4, 'X')
        JARS.append((x, y, r))
    put(V, F, m, rng.randrange(len(STONES)))
    land.occupy(x, y, JARS[-1][2] + 0.02)


def lid(x, y, rm):
    r = rm * S * BIG
    V, F = revolve(LID, LTOP, r, r * 1.2, len(JARS) + 50)
    m = Matrix.Translation((x, y, G + land.ground(x, y, r) - 0.01)) @ Matrix.Rotation(rng.uniform(-0.12, 0.12), 4, 'X')
    put(V, F, m, rng.randrange(len(STONES)))
    land.occupy(x, y, r)


jar(0.2, 0.18, 1.25, 2.9, 0.04, 0.0)                              # Hai Jeuam
n, tries = 0, 0
while n < 40 and tries < 6000:
    tries += 1
    x, y = rng.uniform(-1.2, 1.2), rng.uniform(-1.15, 1.2)
    if nz(x * 1.7, y * 1.7, 9.0) < -0.12:                       # in loose groups, open ground between
        continue
    rm, hm = rng.uniform(0.45, 0.95), 0.0
    hm = rm * rng.uniform(1.6, 2.4)
    lying = n % 10 == 7
    rr = (hm * 0.55 if lying else rm) * S * BIG
    if not free(x, y, rr):
        continue
    lean = rng.uniform(0.0, 0.08) if rng.random() < 0.8 else rng.uniform(0.16, 0.28)
    broken = rng.uniform(0.15, 0.33) if rng.random() < 0.3 else 0.0
    jar(x, y, rm, hm, lean, broken, lying)
    if rng.random() < 0.2:                                       # its lid on the ground beside it
        a = rng.uniform(0.0, 2 * math.pi)
        lx, ly = x + math.cos(a) * (rr + 0.09), y + math.sin(a) * (rr + 0.09)
        if free(lx, ly, rm * S * BIG):
            lid(lx, ly, rm * 0.95)
    n += 1
print('JARS', len(JARS))
for k, (pv, pf, _) in enumerate(PARTS):
    if pf:
        SC._mesh('pjJars%d' % k, pv, pf, [STONES[k]], None, smooth=True)


def avoid(x, y, r):
    return any(math.hypot(x - ox, y - oy) < orr + r + 0.04 for ox, oy, orr in JARS)


# ------------------------------------------------------------------ woods round the back, grass
def back_wood(x, y):
    return min((nz(x * 2.0, y * 2.0, 4.2) + 0.05) * 7.0, (math.hypot(x, y) - 1.12) / 0.08, (y + 0.15) / 0.1)


wood(land, back_wood, kind='broadleaf', size=0.2, density=1.6, cap=40, seed=5, colours=('#4f7a35', '#5d8a3c', '#46702f'),
     gaps=0.1, edge=0.0, avoid=avoid)
grass_drifts(land, None, size=0.05, density=1.2, cap=360, seed=9, colours=('#8f9a48', '#a2a256', '#7d8f42'), avoid=avoid)

spots = []
for x, y in ((-0.2, -0.45), (-0.16, -0.5), (0.0, 0.32)):
    spots.append((x / S, y / S, land.z(x, y) / S))
KJ.people(spots, PJ.people_scale(1.5), seed=870258)
KJ.build({'dark': material('pjShade', '#2d2621', 0.95)}, 'pjPeople')

render('plain-of-jars')

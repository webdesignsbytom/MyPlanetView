# Tassili n'Ajjer in the high-quality look (hq.py, scenery.py): the sandstone plateau of the Algerian Sahara
# whose rock the wind and old rivers have cut into a forest of stone. The plateau is broken along its
# joints into a labyrinth of towers and blocks, sheer-sided and round-shouldered, of every height, with
# corridors of orange sand between them and open sandy floors where the rock has gone; desert varnish
# darkens the tops and runs down the walls in streaks, the lower walls rust, the sand-blasted feet pale.
# At the left a great natural arch spans an open floor on its two legs; dunes drift in the open ground;
# two of the ancient Saharan cypresses and a few acacias grow there. Drawn in tile units.
# Run: blender -b --factory-startup -P tassili-n-ajjer.py -- tassili-n-ajjer-1024.png 1024 tassili-n-ajjer.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from scenery import *
from mathutils import noise as mnoise
import numpy as np

setup(base=False)
rng = random.Random(190048)


def nz(x, y, s):
    return mnoise.noise(Vector((x, y, s)))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def gsst(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------ the rock: a dissected plateau on a grid (tile units)
STEP = 0.004
AX = np.arange(-1.52, 1.52 + STEP / 2, STEP)
GX, GY = np.meshgrid(AX, AX)
GR = np.hypot(GX, GY)
NS = len(AX)


def field(sigma, seed):
    """Smooth noise over the grid, about `sigma` tile units across, 0..1."""
    r = np.random.default_rng(seed)
    g = r.standard_normal((NS, NS))
    k = np.exp(-0.5 * (np.arange(-int(3 * sigma / STEP), int(3 * sigma / STEP) + 1) * STEP / sigma) ** 2)
    k /= k.sum()
    g = np.apply_along_axis(lambda v: np.convolve(v, k, mode='same'), 0, g)
    g = np.apply_along_axis(lambda v: np.convolve(v, k, mode='same'), 1, g)
    g = (g - g.min()) / (g.max() - g.min())
    return g


ARCH = ((-1.0, 0.0), (-0.5, 0.2))                 # the arch's two feet, on an open floor
# where the plateau still stands: big masses with open sandy floors between, none near the rim
MASS = field(0.22, 1) + 0.25 * field(0.08, 2)
MASS -= 0.7 * np.exp(-((GX + 0.75) ** 2 + (GY - 0.1) ** 2) / 0.07)         # the arch's floor
MASS -= 0.3 * np.exp(-((GX - 0.35) ** 2 + (GY + 0.45) ** 2) / 0.03)        # a small open floor at the front
MASSK = gsst(0.45, 0.49, MASS) * (1.0 - gsst(1.18, 1.3, GR))
HSCALE = 0.55 + 0.45 * gsst(0.47, 0.62, MASS)       # the towers lower towards the massif's edges
# the joints: two sets crossing, wandering, some sealed so the blocks join into bigger ones
W1 = 0.05 * (field(0.15, 3) - 0.5)
W2 = 0.05 * (field(0.15, 4) - 0.5)
A1, A2 = math.radians(18.0), math.radians(104.0)
U1 = GX * math.cos(A1) + GY * math.sin(A1) + W1
U2 = GX * math.cos(A2) + GY * math.sin(A2) + W2
SP1, SP2 = 0.15, 0.12
D1 = np.abs(np.sin(np.pi * U1 / SP1)) * SP1 / np.pi + 0.05 * gsst(0.62, 0.7, field(0.1, 5))
D2 = np.abs(np.sin(np.pi * U2 / SP2)) * SP2 / np.pi + 0.05 * gsst(0.6, 0.68, field(0.1, 6))
A3 = math.radians(62.0)                           # a third set where the rock is broken into pillars and fins
U3 = GX * math.cos(A3) + GY * math.sin(A3) + W1
D3 = np.abs(np.sin(np.pi * U3 / 0.1)) * 0.1 / np.pi + 0.08 * (1.0 - gsst(0.6, 0.66, field(0.2, 12)))
DJ = np.minimum(np.minimum(D1, D2), D3)
DJ += 0.006 * (field(0.006, 13) - 0.5)            # grooves and knobs down the walls
LANE = 0.01 + 0.022 * field(0.2, 11)              # the sand lanes, narrow clefts here, wide winding lanes there
HB = 0.2 + 0.42 * field(0.16, 7) ** 1.2 + 0.08 * field(0.05, 8)             # each tower's height
INNER = gsst(LANE + 0.004, LANE + 0.018, DJ)      # sheer walls; a sliver too thin to stand is gone, never a spike
SHOULDER = 0.8 + 0.2 * gsst(LANE + 0.012, LANE + 0.04, DJ)                   # round-shouldered, knobbly tops
ROCKZ = HB * HSCALE * INNER * MASSK * SHOULDER + 0.018 * field(0.012, 9) * INNER * MASSK
REL = np.where(HB > 0, ROCKZ / HB, 0.0)
STREAK = field(0.01, 10)
VARNISH = field(0.1, 14)                          # the desert varnish in broad patches


def sample(grid, x, y):
    fx, fy = (x - AX[0]) / STEP, (y - AX[0]) / STEP
    i, j = int(min(NS - 2, max(0, fx))), int(min(NS - 2, max(0, fy)))
    a, b = min(1.0, max(0.0, fx - i)), min(1.0, max(0.0, fy - j))
    return float(grid[j, i] * (1 - a) * (1 - b) + grid[j, i + 1] * a * (1 - b) + grid[j + 1, i] * (1 - a) * b + grid[j + 1, i + 1] * a * b)


def dunes(x, y):
    """Sand drifts: low swells everywhere, heaps in the open floors, all down to the turf's height at the rim."""
    rim = 1.0 - sst(1.2, 1.42, math.hypot(x, y))
    swell = 0.01 * (1.0 + nz(x * 2.2, y * 2.2, 4.4))
    heap = 0.0
    for cx, cy, a, L, W, h in ((0.35, -0.5, 0.5, 0.3, 0.1, 0.06), (-0.2, -0.95, 0.2, 0.3, 0.09, 0.05), (1.05, -0.55, 0.9, 0.22, 0.08, 0.045)):
        u = (x - cx) * math.cos(a) + (y - cy) * math.sin(a)
        v = -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
        heap = max(heap, h * math.exp(-(u / L) ** 2 - (v / (W * (1.6 if v > 0 else 0.7))) ** 2))   # gentle to the wind, steep in the lee
    return (swell + heap) * rim


class Rock:
    """The plateau's towers on the sand: varnish dark on the tops and streaking the walls, rust low down,
    the sand-blasted feet pale."""
    order = 0

    def __init__(self, land):
        self.i_top = land.mat(cavity(material('taTop', '#b0633b', 0.85, vary='#9e5634', vary_scale=30.0, bump=0.8, bump_scale=300.0), 0.015, 0.5))
        self.i_dark = land.mat(cavity(material('taVarnish', '#5a3d2e', 0.85, vary='#6a4635', vary_scale=40.0, bump=0.8, bump_scale=260.0), 0.015, 0.5))
        self.i_rust = land.mat(cavity(material('taRust', '#a3552f', 0.88, vary='#8f4a2a', vary_scale=40.0, bump=0.9, bump_scale=260.0), 0.015, 0.5))
        self.i_foot = land.mat(material('taFoot', '#c58450', 0.9, vary='#b57746', vary_scale=40.0, bump=0.5, bump_scale=300.0))

    def shape(self, x, y, z):
        return z + sample(ROCKZ, x, y)

    def pick(self, z, nzv, x, y):
        rz = sample(ROCKZ, x, y)
        if rz < 0.006:
            return None
        rel = sample(REL, x, y)
        varnish = sample(VARNISH, x, y)
        streak = sample(STREAK, x, y)
        if rel < 0.14 + 0.08 * streak:
            return self.i_foot
        if nzv > 0.8 and rel > 0.6:
            return self.i_dark if varnish > 0.62 else self.i_top
        if varnish > 0.55 + 0.25 * (1.0 - rel) or (streak > 0.68 and rel > 0.35):
            return self.i_dark                    # varnish in broad patches, and streaking down the walls
        return self.i_rust

    def clear(self, x, y, r):
        return sample(ROCKZ, x, y) < 0.004 and sample(INNER * MASSK, x, y) < 0.05

    def dress(self):
        pass


land = Land(base=dunes, grass=('#cf8a4e', '#d8965a'), earth='#c98650')
land.add(Rock(land))
land.build(rings=380, segs=1300)


# ------------------------------------------------------------------ the natural arch
ROCK_BM = bmesh.new()


def arch(a, b, h, thick, seed):
    """The natural arch: a rough band of rock bowed over the floor between its two feet, its section
    lumpy and thinning at the crown."""
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    px, py = -uy, ux
    n, m = 18, 34
    za, zb = G + land.ground(ax, ay, 0.05) - 0.03, G + land.ground(bx, by, 0.05) - 0.03

    def cz(t):
        return za + (zb - za) * t + h * max(0.0, math.sin(math.pi * t)) ** 0.7

    rows = []
    for i in range(m + 1):
        t = i / m
        cxx, cyy = ax + (bx - ax) * t, ay + (by - ay) * t
        zc = cz(t)
        w = thick * (1.35 - 0.55 * math.sin(math.pi * t)) * (1.0 + 0.12 * nz(t * 6.0, seed, 0.3))
        dep = thick * (1.7 - 0.6 * math.sin(math.pi * t))
        t0, t1 = max(0.0, t - 0.01), min(1.0, t + 0.01)
        dz = (cz(t1) - cz(t0)) / (t1 - t0)
        norm = math.hypot(dz, L)
        nxx, nzz = -dz / norm, L / norm               # the band's normal in its own plane
        row = []
        for k in range(n):
            ph = 2 * math.pi * k / n
            lump = 1.0 + 0.15 * nz(math.cos(ph) * 1.5 + t * 4.0, math.sin(ph) * 1.5, seed + 2.0)
            off_d = dep * 0.5 * math.cos(ph) * lump
            off_w = w * 0.5 * math.sin(ph) * lump
            row.append(ROCK_BM.verts.new((cxx + px * off_d + ux * nxx * off_w, cyy + py * off_d + uy * nxx * off_w, zc + nzz * off_w)))
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(n):
            ROCK_BM.faces.new((r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]))
    ROCK_BM.faces.new(rows[0])
    ROCK_BM.faces.new(rows[-1][::-1])


arch(ARCH[0], ARCH[1], 0.5, 0.1, 3.0)
ARCH_MAT = material('taArch', '#a3552f', 0.88, vary='#6a4635', vary_scale=30.0, bump=0.9, bump_scale=260.0)
multi('taArch', ROCK_BM, [cavity(ARCH_MAT, 0.015, 0.5)])


# ------------------------------------------------------------------ the Saharan cypresses and a few acacias on the open floors
def open_ground(x, y, r):
    return land.clear(x, y, r) and math.hypot(x - (ARCH[0][0] + ARCH[1][0]) / 2, y - (ARCH[0][1] + ARCH[1][1]) / 2) > 0.3 + r


TRUNK = material('taTrunk', '#5a4030', 0.85, vary='#4a3426', vary_scale=200.0)
CYP = material('taCypress', '#3f5a33', 0.85, vary='#34502c', vary_scale=150.0, bump=0.5, bump_scale=400.0)
ACA = material('taAcacia', '#6d7a3c', 0.85, vary='#5f6c34', vary_scale=150.0, bump=0.4, bump_scale=400.0)
crowns, acacias = [], []
for x, y, hh in ((-0.62, -0.42, 0.2), (0.42, -0.3, 0.16), (-0.25, 0.35, 0.17)):
    if not open_ground(x, y, 0.05):
        continue
    z = G + land.ground(x, y, 0.02)
    tube('taCypTrunk', TRUNK, [(x, y, z - 0.01), (x + 0.01, y, z + hh * 0.45), (x - 0.005, y + 0.01, z + hh * 0.8)], 0.012)
    for k in range(9):                            # a broad gnarled crown in lumps, never a cone
        t = k / 8
        a = rng.uniform(0, 6.28)
        rr = 0.045 * (1.0 - 0.55 * t) + rng.uniform(0.0, 0.01)
        crowns.append((Vector((x + 0.035 * (1 - t) * math.cos(a), y + 0.035 * (1 - t) * math.sin(a), z + hh * (0.4 + 0.6 * t))), rr, 0.85))
for x, y in ((-1.2, -0.3), (0.95, -0.85), (-0.1, -1.05), (1.15, 0.3), (0.2, -0.62)):
    if not open_ground(x, y, 0.06):
        continue
    z = G + land.ground(x, y, 0.02)
    tube('taAcTrunk', TRUNK, [(x, y, z - 0.01), (x + 0.012, y + 0.006, z + 0.06)], 0.007)
    for k in range(5):
        a = 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3)
        acacias.append((Vector((x + 0.035 * math.cos(a), y + 0.035 * math.sin(a), z + 0.075)), 0.035, 0.35))
blob_cloud('taCypressCrowns', CYP, crowns, subdivisions=2)
if acacias:
    blob_cloud('taAcaciaCrowns', ACA, acacias, subdivisions=2)

# blocks fallen from the walls, lying at their feet in the corridors and on the floors' edges
stones = []
for _ in range(20000):
    if len(stones) > 260:
        break
    x, y = rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3)
    if math.hypot(x, y) > 1.3 or sample(ROCKZ, x, y) > 0.004:
        continue
    near = max(sample(ROCKZ, x + 0.025 * i, y + 0.025 * j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    if near < 0.05:
        continue
    r = rng.uniform(0.006, 0.016)
    stones.append((Vector((x, y, G + land.ground(x, y) + 0.3 * r)), r, 0.6))
blob_cloud('taStones', material('taStone', '#4a3226', 0.85, vary='#5a3c2c', vary_scale=200.0), stones, subdivisions=1)

render('tassili-n-ajjer')

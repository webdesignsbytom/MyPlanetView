# Pueblo Bonito, Chaco Canyon, in the high-quality look (hq.py): the great house of the Ancestral
# Puebloans, a D of roofless rooms in fine banded sandstone masonry, its curved back wall four storeys
# high and the rooms stepping down in tiers to the plaza, their walls broken to different heights as
# the ruin stands; T-shaped doorways in the tiers; the straight front range of rooms closing the plaza
# and the line of rooms dividing it; the two great kivas sunk in the plaza with their benches and the
# smaller round kivas among the rooms; behind, the canyon's north wall of layered sandstone with the
# boulders of Threatening Rock fallen at its foot; desert soil and sagebrush to the edge.
# Run: blender -b --factory-startup -P chaco.py -- chaco-1024.png 1024 chaco.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from mathutils.noise import noise

setup(base=False)
rng = random.Random(1030)


def smoothstep(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def nz2(x, y, s, z=0.83):
    return noise(Vector((x * s, y * s, z)))


YF = -0.5                        # the front wall's line
RX, RY = 1.08, 1.18              # the D's curve: half its width, its depth from the front wall
RING = 0.088                     # the depth of a tier of rooms
TIERS = [0.2, 0.165, 0.13, 0.095, 0.062, 0.036]  # each tier's wall height, the outermost first
GREAT_KIVAS = [(-0.42, -0.16, 0.16), (0.44, -0.12, 0.15)]
KIVAS = []                       # the small kivas among the rooms, placed below
T = 0.012                        # a wall's thickness


def d_curve(t, d):
    """A point on the D's curve, t from 0 (east end) round the back to pi (west end), d in from it."""
    return ((RX - d) * math.cos(t), YF + (RY - d) * math.sin(t))


def in_d(x, y):
    return y > YF and (x / RX) ** 2 + ((y - YF) / RY) ** 2 < 1.0


# the small kivas: round rooms set into the tiers
for t, j in ((0.55, 3), (1.05, 2), (1.45, 4), (1.9, 3), (2.35, 2), (2.7, 4), (0.85, 4), (2.05, 1)):
    x, y = d_curve(t, (j + 0.5) * RING)
    KIVAS.append((x, y, 0.052))
ALL_KIVAS = GREAT_KIVAS + KIVAS


def cliff_y(x):
    return 0.97 + 0.05 * math.sin(3.1 * x + 0.4) + 0.02 * nz2(x, 0.0, 5)


def H(x, y):
    h = 0.002 * nz2(x, y, 9)
    cy = cliff_y(x)
    h += 0.05 * smoothstep(cy - 0.16, cy, y)                                    # the talus at the cliff's foot
    h += (0.4 + 0.035 * nz2(x, y, 4)) * smoothstep(cy - 0.005, cy + 0.045, y + 0.012 * nz2(x, y, 14) + 0.012 * nz2(x, 0.0, 45))   # the canyon's north wall, its face jointed, its rim broken
    h += 0.015 * smoothstep(cy + 0.06, cy + 0.3, y) * nz2(x, y, 6)
    for kx, ky, r in ALL_KIVAS:
        e = math.hypot(x - kx, y - ky) / r
        if e < 1.0:
            h = -0.03 if e < 0.8 else -0.014                                   # sunk: the floor, the bench round it
    return h


def in_kiva(x, y, grow=1.0):
    return any(math.hypot(x - kx, y - ky) < r * grow for kx, ky, r in ALL_KIVAS)


M['soil'] = material('desertSoil', '#cfc39f', 0.92, vary='#bfb38d', vary_scale=10, bump=0.3, bump_scale=260)
M['plazaSoil'] = material('plazaSoil', '#ddcda8', 0.92, vary='#d2c09a', vary_scale=12, bump=0.25, bump_scale=260)
M['kivaFloor'] = material('kivaFloor', '#94785a', 0.9, vary='#86694d', vary_scale=14, bump=0.3, bump_scale=200)
M['cliff'] = layered('canyonWall', ['#c99f72', '#a77a52', '#d7b487', '#9a6f4a', '#c4966a', '#e0c49a'], scale=26.0, distortion=1.1, detail=2.0, rough=0.88, bump=0.5, bump_scale=60)
M['mesaTop'] = material('mesaTop', '#c2b08a', 0.92, vary='#b2a07b', vary_scale=12, bump=0.35, bump_scale=200)
NAMES = ['soil', 'plazaSoil', 'kivaFloor', 'cliff', 'mesaTop']


def pick(z, nz, x, y):
    if z < -0.005:
        return NAMES.index('kivaFloor')
    if z > 0.072:
        return NAMES.index('cliff' if nz < 0.8 else 'mesaTop')
    if in_d(x, y):
        return NAMES.index('plazaSoil')
    return NAMES.index('soil')


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=460, segs=1800)     # fine enough that the canyon wall shows no facets or ragged foot

# ------------------------------------------------------------------ the walls: fine banded sandstone, every room roofless, broken to its own height
M['wall'] = banded(masonry('chacoMasonry', '#ab8964', '#5a4634', scale=420.0), 'Z', 260.0, strength=0.3)
M['door'] = material('tDoor', '#3b2c20', 0.9)
walls = bmesh.new()
doors = bmesh.new()


def wall(ax, ay, bx, by, h, z0=0.0):
    """A wall from (ax, ay) to (bx, by), T thick, standing h high (its top broken a little)."""
    if h < 0.006:
        return
    L = math.hypot(bx - ax, by - ay)
    if L < 1e-4:
        return
    a = math.atan2(by - ay, bx - ax)
    m = Matrix.Translation(((ax + bx) / 2, (ay + by) / 2, G + z0 + (h - z0) / 2 - 0.003)) @ Matrix.Rotation(a, 4, 'Z')
    bmesh.ops.create_cube(walls, size=1.0, matrix=m @ Matrix.Diagonal((L + T * 0.5, T, h - z0 + 0.006, 1)))


def ruin(h, keep=0.55):
    return h * rng.uniform(keep, 1.0) if rng.random() > 0.08 else h * rng.uniform(0.1, 0.3)


def t_door(x, y, nx, ny, z):
    """A T-shaped doorway on a wall facing (nx, ny): a narrow lower part, a wider upper part."""
    a = math.atan2(ny, nx) + math.pi / 2
    for w, h, dz in ((0.009, 0.016, 0.0), (0.016, 0.009, 0.0125)):
        m = Matrix.Translation((x + nx * T * 0.52, y + ny * T * 0.52, G + z + dz + h / 2)) @ Matrix.Rotation(a, 4, 'Z')
        bmesh.ops.create_cube(doors, size=1.0, matrix=m @ Matrix.Diagonal((w, 0.003, h, 1)))


# the tiers of rooms round the D's curve
for j, top in enumerate(TIERS):
    d0, d1 = j * RING, (j + 1) * RING
    n = max(8, int(math.pi * (RX + RY) / 2 / 0.085 * (1 - j * 0.05)))
    ts = [math.pi * k / n for k in range(n + 1)]
    for k in range(n):
        ta, tb = ts[k], ts[k + 1]
        h = top if j == 0 else ruin(top)
        ax, ay = d_curve(ta, d0)
        bx, by = d_curve(tb, d0)
        mx, my = (ax + bx) / 2, (ay + by) / 2
        if not in_kiva(mx, my, 1.15):
            wall(ax, ay, bx, by, top * rng.uniform(0.85, 1.0) if j == 0 else ruin(TIERS[j - 1], 0.7))
        # the room's side wall, running in from the curve
        cx, cy = d_curve(ta, d0)
        ex, ey = d_curve(ta, d1)
        if k > 0 and not in_kiva((cx + ex) / 2, (cy + ey) / 2, 1.15):
            wall(cx, cy, ex, ey, h)
        # a T door on the tier's face above the next tier, facing the plaza
        if 0 < j < 4 and k % 3 == 1:
            fx, fy = d_curve((ta + tb) / 2, d0)
            nx, ny = -math.cos((ta + tb) / 2) * RY, -math.sin((ta + tb) / 2) * RX
            L = math.hypot(nx, ny)
            if not in_kiva(fx, fy, 1.2):
                t_door(fx, fy, nx / L, ny / L, top * 0.35)
    # the tier's inner face, toward the plaza
    if j == len(TIERS) - 1:
        for k in range(n):
            ax, ay = d_curve(ts[k], d1)
            bx, by = d_curve(ts[k + 1], d1)
            if not in_kiva((ax + bx) / 2, (ay + by) / 2, 1.15):
                wall(ax, ay, bx, by, ruin(top, 0.6))

# the front range closing the plaza, its outer wall unbroken, and the line of rooms dividing the plaza
FRONT_H = 0.05
wall(-RX, YF, RX, YF, FRONT_H * 0.95)
wall(-RX, YF + 0.08, RX, YF + 0.08, FRONT_H * 0.75)
x = -RX
while x < RX - 0.01:
    wall(x, YF, x, YF + 0.08, ruin(FRONT_H))
    x += 0.085
_, back_y = d_curve(math.pi / 2, len(TIERS) * RING)
y = YF + 0.08
while y < back_y:
    y2 = min(back_y, y + 0.085)
    for dx in (-0.04, 0.04):
        wall(dx, y, dx, y2, ruin(0.045))
    wall(-0.04, y2, 0.04, y2, ruin(0.045))
    y = y2
finish('ruinWalls', walls, M['wall'], smooth_sides=False)
finish('tDoors', doors, M['door'], smooth_sides=False)

# ------------------------------------------------------------------ the kivas: round walls lining the sunk floors, benches, pilasters, hearths
for i, (kx, ky, r) in enumerate(ALL_KIVAS):
    great = r > 0.1
    annulus(f'kivaWall{i}', M['wall'], r + T, r, G - 0.033, G + (0.012 if great else 0.03), segs=64, center=(kx, ky))
    annulus(f'kivaBench{i}', M['wall'], r, r * 0.8, G - 0.033, G - 0.011, segs=64, center=(kx, ky))
    for k in range(6 if not great else 0):
        a = k * math.pi / 3
        box(f'pilaster{i}_{k}', M['wall'], (kx + r * 0.9 * math.cos(a), ky + r * 0.9 * math.sin(a), G - 0.004), (0.014, 0.014, 0.014), rot_z=a, bevel=0.0)
    if great:                                                       # the great kivas' four roof-pillar seats and raised fire box
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            cylinder(f'seat{i}_{k}', M['wall'], 0.016, 0.012, (kx + r * 0.45 * math.cos(a), ky + r * 0.45 * math.sin(a), G - 0.031), segs=16)
        box(f'firebox{i}', M['wall'], (kx, ky, G - 0.026), (0.03, 0.022, 0.01), bevel=0.0)
    cylinder(f'hearth{i}', M['shadow'], r * 0.12, 0.004, (kx, ky + r * 0.15, G - 0.0305), segs=16)

# ------------------------------------------------------------------ Threatening Rock's boulders, sagebrush and saltbush, a few visitors on the trail
M['boulder'] = material('rockfall', '#c3a078', 0.88, vary='#b08c66', vary_scale=6, bump=0.45, bump_scale=60)
BOULDERS = []
for k in range(26):
    x = rng.uniform(0.15, 0.62)
    y = cliff_y(x) - rng.uniform(0.04, 0.2)
    BOULDERS.append(((x, y, G + H(x, y) + 0.008), rng.uniform(0.018, 0.045), rng.uniform(0.55, 0.85)))
blob_cloud('threateningRock', M['boulder'], BOULDERS, subdivisions=2)
M['sage'] = material('sagebrush', '#8e9a76', 0.9, vary='#9ca684', vary_scale=14, bump=0.4, bump_scale=200)
SAGE = []
for p in scatter_on(land, 30000, (-1.5, 1.5, -1.5, 1.5), lambda p, m: True, seed=6):
    r = math.hypot(p.x, p.y)
    if r > 1.46 or in_d(p.x, p.y + 0.02) or (abs(p.y - YF) < 0.06 and abs(p.x) < RX + 0.05) or in_kiva(p.x, p.y, 1.3):
        continue
    steep = cliff_y(p.x) - 0.02 < p.y < cliff_y(p.x) + 0.06
    if steep or rng.random() > 0.045:
        continue
    rad = min(rng.uniform(0.01, 0.022), 1.488 - r)
    SAGE.append(((p.x, p.y, p.z + 0.003), rad, 0.6))
blob_cloud('sagebrush', M['sage'], SAGE, subdivisions=1)
for k, (x, y) in enumerate(((-0.6, -0.62), (-0.52, -0.66), (0.25, -0.6), (0.9, -0.58), (1.18, -0.3))):
    person(f'visitor{k}', x, y, rng.uniform(0, 6.3), ['red', 'blue', 'yellow', 'white', 'green'][k], scale=0.6, z=G + H(x, y))
print('SAGE', len(SAGE))
render('chaco')

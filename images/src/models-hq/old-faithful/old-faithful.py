# Old Faithful, Yellowstone, in the high-quality look (hq.py): the geyser in eruption, its column of
# boiling water shooting up from the little cone and breaking into a billow of steam that drifts with
# the wind, water falling back round its foot; the broad low mound of pale grey geyserite, its runoff
# channels stained orange and brown by the mats that live in the hot water, a few steaming pools; the
# boardwalk round it with its benches and the crowd watching from the front; and the lodgepole pines
# of the Upper Geyser Basin behind. A stylised landscape, drawn from shapes, not elevation data.
# Run: blender -b --factory-startup -P old-faithful.py -- old-faithful-1024.png 1024 old-faithful.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from mathutils.noise import noise

setup(base=False)
rng = random.Random(1872)


def smoothstep(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def nz2(x, y, s, z=0.53):
    return noise(Vector((x * s, y * s, z)))


def conifers(name, spots, mats=('pine', 'pineDark')):
    """Lodgepole pines, tall and narrow: a trunk and four stacked cones each, as two meshes."""
    bms = {m: bmesh.new() for m in mats}
    trunks = bmesh.new()
    for i, (x, y, z, h, r) in enumerate(spots):
        bm = bms[mats[i % len(mats)]]
        bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=6, radius1=r * 0.18, radius2=r * 0.1, depth=h * 0.45,
                              matrix=Matrix.Translation((x, y, z + h * 0.2)))
        for z0, rr, hh in ((0.3, 1.0, 0.36), (0.48, 0.8, 0.3), (0.64, 0.6, 0.26), (0.78, 0.38, 0.24)):
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=9, radius1=r * rr, radius2=0.0, depth=h * hh,
                                  matrix=Matrix.Translation((x, y, z + h * z0 + h * hh / 2)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, 'Z'))
    finish(name + 'Trunks', trunks, M['trunk'], smooth_sides=False)
    for m, bm in bms.items():
        finish(name + m, bm, M[m], smooth_all=True)


M['sinter'] = material('geyserite', '#ddd7cb', 0.75, vary='#cbc4b6', vary_scale=12, bump=0.3, bump_scale=140)
M['sinterGrey'] = material('greySinter', '#bdb7ab', 0.8, vary='#aaa498', vary_scale=12, bump=0.3, bump_scale=140)
M['mat'] = material('bacterialMat', '#cf8a3a', 0.7, vary='#b8692b', vary_scale=18, bump=0.15, bump_scale=120)
M['matDark'] = material('brownMat', '#8f5a2e', 0.75, vary='#7a4b27', vary_scale=18, bump=0.15, bump_scale=120)
M['pool'] = material('hotPool', '#4fb3c9', 0.05, vary='#2f93b5', vary_scale=4, bump=0.02, bump_scale=40, coat=0.8)
M['dry'] = material('basinGrass', '#9fb35a', 0.88, vary='#8fa54f', vary_scale=10, bump=0.25, bump_scale=300)
M['water'] = material('eruptingWater', '#f5f8fb', 0.45, vary='#e4ecf3', vary_scale=6, sss=0.2)
M['steam'] = material('steam', '#eef2f6', 0.85, vary='#dde5ee', vary_scale=3, sss=0.15)
M['pine'] = material('lodgepole', '#3c6a3d', 0.85, vary='#477847', vary_scale=14, bump=0.35, bump_scale=90)
M['pineDark'] = material('lodgepoleDark', '#2e5a37', 0.85, vary='#386640', vary_scale=14, bump=0.35, bump_scale=90)
M['deck'] = material('boardwalk', '#9a6a40', 0.7, vary='#86593a', vary_scale=40, bump=0.2, bump_scale=300)
M['post'] = material('boardwalkPost', '#6e4a2c', 0.8)

MOUND_R, MOUND_H = 0.74, 0.085
VENT = (0.0, 0.12)
FLOOR = 0.0                 # the basin at the base's top: the ground and the rim one piece
POOLS = [(-0.42, -0.05, 0.07, 0.05), (0.38, 0.38, 0.06, 0.045), (0.46, -0.12, 0.05, 0.04)]
WALK_R = 0.98


def in_pool(x, y):
    return any(math.hypot((x - cx) / rx, (y - cy) / ry) < 1.0 for cx, cy, rx, ry in POOLS)


def H(x, y):
    r = math.hypot(x - VENT[0], y - VENT[1])
    h = FLOOR + 0.004 * nz2(x, y, 9)
    if r < MOUND_R * 1.15:
        q = r / (MOUND_R * (1.0 + 0.08 * math.sin(math.atan2(y, x) * 3.0)))
        h = max(h, FLOOR + MOUND_H * max(0.0, 1.0 - q * q) ** 1.3 + 0.004 * nz2(x, y, 20))
    if r < 0.11:                                            # the little cone, its vent open at the top
        h = max(h, FLOOR + MOUND_H + 0.05 * (1.0 - r / 0.11) ** 0.8)
        if r < 0.022:
            h = FLOOR + MOUND_H + 0.02
    for cx, cy, rx, ry in POOLS:
        e = math.hypot((x - cx) / rx, (y - cy) / ry)
        if e < 1.4:
            base = FLOOR + MOUND_H * max(0.0, 1.0 - (math.hypot(cx - VENT[0], cy - VENT[1]) / MOUND_R) ** 2) ** 1.3
            h = min(h, base - 0.008 + 0.012 * smoothstep(0.9, 1.4, e)) if e < 1.0 else h
    return h


NAMES = ['dry', 'sinter', 'sinterGrey', 'mat', 'matDark', 'pool']


def pick(z, nz, x, y):
    if in_pool(x, y):
        return NAMES.index('pool')
    r = math.hypot(x - VENT[0], y - VENT[1])
    if r > MOUND_R * (1.05 + 0.1 * nz2(x, y, 3)):
        return NAMES.index('dry')
    if r < 0.11:
        return NAMES.index('sinterGrey')
    a = math.atan2(y - VENT[1], x - VENT[0])
    # runoff channels: wavy rays out from the cone, stained orange, brown further out
    ray = abs(math.sin(a * 5.0 + 0.9 * nz2(x, y, 6) + 2.0 * r))
    if ray < 0.22 and r > 0.16:
        return NAMES.index('matDark' if r > 0.5 else 'mat')
    for cx, cy, rx, ry in POOLS:
        if math.hypot((x - cx) / rx, (y - cy) / ry) < 1.45:
            return NAMES.index('mat')
    return NAMES.index('sinterGrey' if nz2(x, y, 7) > 0.25 else 'sinter')


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=260, segs=780)
top = FLOOR + MOUND_H + 0.05

# ------------------------------------------------------------------ the eruption: a column of water breaking into steam
WATER, STEAM = [], []
WIND = (0.32, -0.08)
for k in range(150):
    t = k / 149.0
    z = G + top + 0.02 + t * 1.45
    rr = 0.035 + 0.085 * t ** 1.2
    cx = VENT[0] + WIND[0] * t ** 2.2
    cy = VENT[1] + WIND[1] * t ** 2.2
    for j in range(4):
        a = rng.uniform(0, 6.3)
        d = rr * rng.uniform(0.0, 0.7)
        WATER.append(((cx + d * math.cos(a), cy + d * math.sin(a), z), rr * rng.uniform(0.55, 0.85), rng.uniform(1.0, 1.6)))
for k in range(140):                                        # the billow at the top, spreading and drifting
    t = rng.uniform(0.55, 1.15)
    z = G + top + 0.02 + t * 1.45 + rng.uniform(-0.05, 0.1)
    spread = 0.12 + 0.26 * (t - 0.55)
    cx = VENT[0] + WIND[0] * t ** 2.2 + rng.uniform(-1, 1) * spread
    cy = VENT[1] + WIND[1] * t ** 2.2 + rng.uniform(-1, 1) * spread * 0.7
    STEAM.append(((cx, cy, z), rng.uniform(0.09, 0.17) * (0.7 + t * 0.5), rng.uniform(0.75, 1.0)))
for k in range(70):                                         # water falling back round the cone's foot
    a = rng.uniform(0, 6.3)
    d = rng.uniform(0.05, 0.2)
    STEAM.append(((VENT[0] + d * math.cos(a), VENT[1] + d * math.sin(a), G + top + rng.uniform(0.0, 0.12)), rng.uniform(0.03, 0.07), 0.8))
blob_cloud('eruptionColumn', M['water'], WATER, subdivisions=2)
blob_cloud('steamBillow', M['steam'], STEAM, subdivisions=2)
# wisps from the pools
WISP = []
for cx, cy, rx, ry in POOLS:
    for k in range(4):                                      # a thin wisp, drifting and spreading as it rises
        t = k / 3.0
        WISP.append(((cx + 0.05 * t + rng.uniform(-0.012, 0.012), cy - 0.015 * t + rng.uniform(-0.012, 0.012), G + FLOOR + 0.07 + 0.05 * t),
                     0.02 + 0.016 * t, 0.55))
blob_cloud('poolSteam', M['steam'], WISP, subdivisions=2)

# ------------------------------------------------------------------ the boardwalk round the mound, its benches and the crowd at the front
DECK_Z = FLOOR + 0.026
bm = bmesh.new()
N = 220
for k in range(N):
    a0, a1 = 2 * math.pi * k / N, 2 * math.pi * (k + 0.9) / N
    pts = [(WALK_R - 0.035, a0), (WALK_R + 0.035, a0), (WALK_R + 0.035, a1), (WALK_R - 0.035, a1)]
    lo = [bm.verts.new((VENT[0] + r * math.cos(a), VENT[1] + r * math.sin(a), G + DECK_Z - 0.006)) for r, a in pts]
    hi = [bm.verts.new((VENT[0] + r * math.cos(a), VENT[1] + r * math.sin(a), G + DECK_Z)) for r, a in pts]
    add_prism(bm, lo, hi)
finish('boardwalkPlanks', bm, M['deck'], smooth_sides=False)
posts = bmesh.new()
for k in range(0, N, 5):
    a = 2 * math.pi * k / N
    for r in (WALK_R - 0.03, WALK_R + 0.03):
        bmesh.ops.create_cube(posts, size=1.0, matrix=Matrix.Translation((VENT[0] + r * math.cos(a), VENT[1] + r * math.sin(a), G + DECK_Z / 2)) @ Matrix.Diagonal((0.008, 0.008, DECK_Z, 1)))
finish('boardwalkPosts', posts, M['post'], smooth_sides=False)
# the benches along the front, facing the geyser
benches = bmesh.new()
for k in range(15):
    a = math.radians(205 + k * 9.5)
    r = WALK_R + 0.06
    m = Matrix.Translation((VENT[0] + r * math.cos(a), VENT[1] + r * math.sin(a), G + FLOOR)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z')
    for sx in (-0.022, 0.022):
        bmesh.ops.create_cube(benches, size=1.0, matrix=m @ Matrix.Translation((sx, 0, 0.012)) @ Matrix.Diagonal((0.005, 0.016, 0.024, 1)))
    bmesh.ops.create_cube(benches, size=1.0, matrix=m @ Matrix.Translation((0, 0, 0.026)) @ Matrix.Diagonal((0.06, 0.02, 0.005, 1)))
finish('benches', benches, M['deck'], smooth_sides=False)
for k in range(26):
    a = math.radians(rng.uniform(200, 345))
    r = WALK_R + rng.uniform(-0.02, 0.03)
    x, y = VENT[0] + r * math.cos(a), VENT[1] + r * math.sin(a)
    person(f'watcher{k}', x, y, a + math.pi + rng.uniform(-0.3, 0.3), ['red', 'blue', 'white', 'green', 'yellow'][k % 5], scale=0.95, z=G + DECK_Z)
# paths from the boardwalk out to the edge, to the lodge and the other geysers
for a, w in ((math.radians(250), 0.06), (math.radians(330), 0.05), (math.radians(160), 0.05)):
    x0, y0 = VENT[0] + (WALK_R + 0.03) * math.cos(a), VENT[1] + (WALK_R + 0.03) * math.sin(a)
    poly = [(x0 - w / 2 * math.sin(a), y0 + w / 2 * math.cos(a)), (x0 + w / 2 * math.sin(a), y0 - w / 2 * math.cos(a)),
            (x0 + 1.0 * math.cos(a) + w / 2 * math.sin(a), y0 + 1.0 * math.sin(a) - w / 2 * math.cos(a)),
            (x0 + 1.0 * math.cos(a) - w / 2 * math.sin(a), y0 + 1.0 * math.sin(a) + w / 2 * math.cos(a))]
    slab(f'path{a:.1f}', M['deck'], poly, G, G + DECK_Z, margin=0.02, ground=False)

# ------------------------------------------------------------------ lodgepole pines round the basin, thick behind, thin in front
TREES = []
for p in scatter_on(land, 30000, (-1.5, 1.5, -1.5, 1.5), lambda p, m: True, seed=9):
    r = math.hypot(p.x - VENT[0], p.y - VENT[1])
    rr = math.hypot(p.x, p.y)
    if r < WALK_R + 0.12 or rr > 1.42:
        continue
    behind = p.y > 0.25 or p.x > 0.75
    if not behind and rng.random() < 0.85:
        continue
    if rng.random() < 0.12 and len(TREES) < 330:
        h = rng.uniform(0.16, 0.26)
        TREES.append((p.x, p.y, p.z - 0.004, h, h * rng.uniform(0.17, 0.21)))
conifers('lodgepoles', TREES)
print('TREES', len(TREES))
render('old-faithful')

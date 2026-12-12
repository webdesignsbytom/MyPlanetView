# Český Krumlov in the high-quality look (hq.py), laid out in metres from OpenStreetMap (osm-plan.json:
# every building, street, garden, cliff and the Vltava's banks, ODbL) with north up, seen from the
# south-west over the old town in the river's loop to the castle on its rock: the round castle tower at
# the rock's east end, its painted shaft, the gallery of nineteen Tuscan columns under its sloping roof,
# the drum with its clocks, the green copper helmet with four dormers and the lantern; Hrádek round it,
# the Lower and Upper Castle's wings along the ridge in their painted sgraffito, the bear moat crossed by
# a bridge with St Joseph and the Virgin; the Cloak Bridge over the cleft to the theatre, its arches on
# tall piers, two covered floors and the open top with its four saints; the long corridor on arches over
# Latrán to the monastery; below, the Vltava round the old town with the weir at Jelení lávka, the
# footbridges, the Lazebnický bridge with St John of Nepomuk and the crucifix; the old town's houses in
# their pastel plaster under steep red roofs, the square with the Marian plague column and its saints,
# St Vitus on its terrace above the river, its tall slate roof and its west tower with four gables and
# a black spire; gardens, the wooded slopes under the castle, canoes on the river, people in the streets.
# The statues are the scanned St John of Nepomuk in _sources/nepomuk/ (CC0) and the scanned Madonnina in
# _sources/madonnina/ (UBICA.srl, CC BY 4.0), in stone. The ground's heights are drawn from the plan's
# cliffs: the river at the turf, the old town rising about 10 metres in the loop, the castle's ridge
# 20 to 33 metres over the water.
# Run: blender -b --factory-startup -P cesky-krumlov.py -- cesky-krumlov-1024.png 1024 cesky-krumlov.blend [samples]
import os, sys, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from hq import *
import numpy as np

setup()
rng = random.Random(1253)
S = 0.0073              # metres to the tile's units
TURN = 3.0              # seen from the south-west, over the old town to the castle
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale
WL = 1.0                # the Vltava's surface over the turf, in metres
PLAN = json.load(open(os.path.join(HERE, 'osm-plan.json'), encoding='utf-8'))

M['tile0'] = banded(material('krumlovTile0', '#b4553a', 0.7, vary='#a44c33', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.32 * S), strength=0.45)
M['tile1'] = banded(material('krumlovTile1', '#a24631', 0.7, vary='#933f2c', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.32 * S), strength=0.45)
M['tile2'] = banded(material('krumlovTile2', '#b65a3c', 0.7, vary='#a85236', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.32 * S), strength=0.45)
M['tile3'] = banded(material('krumlovTile3', '#8f4734', 0.7, vary='#7f3f2e', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.32 * S), strength=0.45)
M['slate'] = banded(material('vitusSlate', '#455954', 0.5, vary='#3c4e4a', vary_scale=14, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.3 * S), strength=0.35)
M['spire'] = banded(material('vitusSpire', '#2e3134', 0.45, vary='#383b3e', vary_scale=14, metallic=0.2), 'Z', 0.314 / (0.3 * S), strength=0.3)
M['copper'] = material('towerCopper', '#6ebe9f', 0.45, vary='#62b090', vary_scale=18, bump=0.05, bump_scale=200, metallic=0.25)
M['gold'] = material('krumlovGold', '#e3ae36', 0.3, metallic=0.9)
M['towerPink'] = cavity(material('towerPink', '#e5ac9f', 0.72, vary='#dc9f92', vary_scale=24, bump=0.06, bump_scale=200), 0.02, 0.5)
M['towerOchre'] = cavity(material('towerOchre', '#d9b26a', 0.7, vary='#cfa760', vary_scale=24), 0.02, 0.5)
M['towerGreen'] = material('towerPaintGreen', '#7d9a6b', 0.7)
M['column'] = material('galleryColumn', '#f1ece0', 0.6, vary='#e6e0d2', vary_scale=24)
M['stone'] = cavity(ashlar('castleStone', '#c9bfaa', '#a99f8a', '#d2c9b6', 1.1, 0.55, S, rough=0.85), 0.02, 0.5)
M['sgraffito'] = cavity(ashlar('castleSgraffito', '#ede3cd', '#a39479', '#f3eada', 2.1, 1.05, S, rough=0.75), 0.02, 0.5)
M['churchWall'] = cavity(material('vitusWall', '#e9e5dc', 0.75, vary='#dfdad0', vary_scale=24, bump=0.05, bump_scale=200), 0.02, 0.5)
M['dial'] = material('clockDial', '#f3eee0', 0.5)
M['dark'] = material('krumlovOpening', '#2a2724', 0.85)
M['frame'] = material('krumlovFrame', '#f6f2ea', 0.5)
M['wood'] = material('bridgeWood', '#7a5a3d', 0.75, vary='#6b4e34', vary_scale=30, bump=0.1, bump_scale=200)
M['statue'] = material('krumlovStatue', '#e3ddd0', 0.7, vary='#d5cfc1', vary_scale=20, bump=0.1, bump_scale=200)
M['meadow'] = material('krumlovMeadow', '#77a24a', 0.85, vary='#6a9640', vary_scale=12, bump=0.3, bump_scale=120)
M['cobbles'] = ashlar('krumlovCobbles', '#9c9283', '#857c6f', '#a89e90', 0.45, 0.45, S, rough=0.9)
M['rock'] = material('krumlovRock', '#8d877b', 0.9, vary='#79736a', vary_scale=8, bump=0.6, bump_scale=60)
M['forest'] = material('forestFloor', '#557a35', 0.9, vary='#4a6d2e', vary_scale=10, bump=0.4, bump_scale=90)
M['quay'] = cavity(ashlar('vltavaQuay', '#a69c8b', '#8c8373', '#b0a796', 1.0, 0.5, S, rough=0.85), 0.02, 0.5)
M['path'] = material('gardenPath', '#cbbc98', 0.9, vary='#bdae8b', vary_scale=20, bump=0.2, bump_scale=300)
M['bed'] = material('vltavaBed', '#6d6a55', 0.9)
M['earth'] = material('krumlovEarth', '#8a7253', 0.9, vary='#7b6447', vary_scale=14, bump=0.4, bump_scale=120)
M['river'] = material('vltava', '#4d7a6c', 0.06, vary='#58877a', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['foam'] = material('weirFoam', '#eef2f1', 0.4, vary='#dfe6e5', vary_scale=40, bump=0.4, bump_scale=200)
M['strata'] = banded(material('krumlovStrata', '#8b7558', 0.9, vary='#7a6449', vary_scale=10, bump=0.4, bump_scale=100), 'Z', 0.314 / (1.2 * S), strength=0.5)
M['canoeRed'] = material('canoeRed', '#c8402f', 0.4)
M['canoeYellow'] = material('canoeYellow', '#e8b52f', 0.4)
M['canoeGreen'] = material('canoeGreen', '#3f8f4a', 0.4)
HOUSE_COLOURS = ['#e9cf8e', '#e3a98a', '#eab8ac', '#f1e6cc', '#c3d6a4', '#b4ccd8', '#f3efe4', '#ecca6e', '#d88f7e', '#cbb2d0', '#e5b678', '#cfdfbd']
HOUSES = [cavity(material(f'krumlovHouse{k}', c, 0.75, vary=c, vary_scale=30, bump=0.05, bump_scale=300), 0.02, 0.5) for k, c in enumerate(HOUSE_COLOURS)]
TILES = [M['tile0'], M['tile1'], M['tile2'], M['tile3']]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground, worked out on a one-metre grid
STEP = 1.0
GX0 = -RC - 6.0
NG = int(2 * (RC + 6.0) / STEP) + 1
XX, YY = np.meshgrid(GX0 + STEP * np.arange(NG), GX0 + STEP * np.arange(NG))


def inside(poly):
    res = np.zeros(XX.shape, dtype=bool)
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if ay != by:
            res ^= ((ay > YY) != (by > YY)) & (XX < ax + (bx - ax) * (YY - ay) / (by - ay))
    return res


def distance(lines, closed=True):
    d = np.full(XX.shape, 1e6)
    for line in lines:
        ends = line[1:] + line[:1] if closed else line[1:]
        for (ax, ay), (bx, by) in zip(line, ends):
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy
            if L2 > 1e-9:
                t = np.clip(((XX - ax) * dx + (YY - ay) * dy) / L2, 0.0, 1.0)
                d = np.minimum(d, np.hypot(XX - ax - t * dx, YY - ay - t * dy))
    return d


def smooth_np(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def grow(mask, cells):
    """The mask widened by `cells` grid cells."""
    out = mask.copy()
    for _ in range(cells):
        nxt = out.copy()
        nxt[1:, :] |= out[:-1, :]
        nxt[:-1, :] |= out[1:, :]
        nxt[:, 1:] |= out[:, :-1]
        nxt[:, :-1] |= out[:, 1:]
        out = nxt
    return out


RIVER = [[tuple(p) for p in ring] for ring in PLAN['water']]
STREAMS = [[tuple(p) for p in ring] for ring in PLAN['streams']]
CLIFFS = [[tuple(p) for p in line] for line in PLAN['cliffs']]
wet = np.zeros(XX.shape, dtype=bool)
for ring in RIVER:
    wet ^= inside(ring)
for ring in STREAMS:
    wet |= inside(ring)
SHORE = np.where(wet, -1.0, 1.0) * distance(RIVER + STREAMS)
CLIFF_D = distance(CLIFFS, closed=False)

# the castle's ridge between the Vltava and the valley to its north, and the high west bank with the
# theatre: their tops, cut down to the river by the plan's cliffs
RIDGE = [(-117.1, 128.0), (-111.5, 114.8), (-103.2, 101.5), (-98.2, 98.5), (-75.0, 107.5), (-42.1, 122.3), (-21.9, 120.5), (1.7, 115.1),
         (55.0, 91.4), (63.2, 81.3), (69.2, 66.9), (93.8, 71.5), (101.0, 73.6), (105.3, 79.1), (97.6, 90.2), (91.7, 98.2), (84.9, 105.0),
         (79.3, 114.5), (105.0, 128.0), (150.0, 135.0), (178.0, 152.0), (178.0, 225.0), (-13.0, 225.0), (-13.5, 174.6), (-82.0, 157.9),
         (-115.3, 136.9)]
RIDGE_X = [-120.0, -60.0, -20.0, 10.0, 40.0, 90.0, 110.0, 140.0, 180.0]
RIDGE_H = [32.5, 31.5, 29.5, 23.0, 21.0, 20.0, 15.0, 13.0, 11.0]
WEST = [(-260.0, -260.0), (-195.0, -201.7), (-203.6, -175.3), (-208.2, -149.6), (-213.4, -115.2), (-217.9, -79.4), (-218.9, -57.2),
        (-212.3, -23.5), (-202.9, -3.7), (-189.1, 22.0), (-180.9, 34.0), (-162.8, 61.6), (-146.8, 80.5), (-141.1, 85.6), (-136.6, 93.5),
        (-135.4, 107.1), (-140.2, 124.5), (-146.7, 132.5), (-156.0, 135.2), (-180.2, 140.3), (-260.0, 160.0)]
MOAT = (86.0, 94.0, 113.0, 142.0)    # the bear moat, across the ridge between the first two courtyards


def top_of(poly, heights):
    """How far a plateau stands over the ground (0 to 1) and its height: sharp at the plan's cliffs."""
    within = inside(poly)
    depth = np.where(within, distance([poly]), 0.0)
    width = np.where(CLIFF_D < 7.0, 2.5, 14.0)
    return smooth_np(depth / width), heights


base = 2.6 + 8.5 * smooth_np((SHORE - 1.5) / 50.0) + 6.0 * smooth_np(1.0 - np.hypot(XX - 100.0, YY + 152.0) / 60.0)
land = WL + 0.25 + (base - WL - 0.25) * smooth_np(SHORE / 1.5)
for share, height in (top_of(RIDGE, np.interp(XX, RIDGE_X, RIDGE_H)), top_of(WEST, 33.0 - 0.02 * np.clip(-YY, 0.0, 200.0))):
    land = np.maximum(land, land + (height - land) * share)
x0, x1, y0, y1 = MOAT
moat = smooth_np(np.minimum(np.minimum(XX - x0, x1 - XX), np.minimum(YY - y0, y1 - YY)) / 1.5)
land = land - 8.0 * moat
HEIGHT = np.where(SHORE >= 0.0, land, WL - 0.5 - 1.5 * smooth_np(-SHORE / 5.0))

# what the ground is: the streets, squares, gardens and woods
BUILDINGS = PLAN['buildings']
built = np.zeros(XX.shape, dtype=bool)
for b in BUILDINGS:
    built |= inside([tuple(p) for p in b['p']])
LABEL = np.where(grow(built, 7) | (grow(built, 14) & (inside(RIDGE) | inside(WEST))), 1, 0)   # 0 meadow, 1 cobbles, 2 rock, 3 woodland, 5 path, 6 riverbed
STREET_W = {'pedestrian': 6.0, 'service': 5.0, 'residential': 6.0, 'track': 3.5}
FOOT_W = {'footway': 2.6, 'path': 2.2, 'steps': 2.6}
streets = [[tuple(p) for p in r['p']] for r in PLAN['roads'] if r['h'] in STREET_W and not r.get('b') and r.get('layer') not in ('-1', '1', '2')]
paths = [[tuple(p) for p in r['p']] for r in PLAN['roads'] if r['h'] in FOOT_W and not r.get('b') and r.get('layer') not in ('-1', '1', '2')]
for g in PLAN['green']:
    poly = [tuple(p) for p in g['p']]
    if len(poly) < 3:
        continue
    kind = {'grass': 0, 'garden': 0, 'park': 0, 'grassland': 0, 'forest': 3, 'scrub': 3, 'bare_rock': 2, 'square': 1, 'parking': 1, 'fountain': 1}.get(g['k'])
    if kind is not None:
        LABEL = np.where(inside(poly), kind, LABEL)
LABEL = np.where(distance(paths, closed=False) < 1.2, np.where(LABEL == 1, 1, 5), LABEL)
LABEL = np.where(distance(streets, closed=False) < 3.0, 1, LABEL)
LABEL = np.where(SHORE < 0.0, 6, LABEL)
H_L, D_L, L_L, C_L, B_L = HEIGHT.tolist(), SHORE.tolist(), LABEL.tolist(), CLIFF_D.tolist(), built.tolist()


def at(grid, x, y):
    """The grid's value at (x, y) metres, read bilinearly."""
    fx, fy = (x - GX0) / STEP, (y - GX0) / STEP
    i, j = min(NG - 2, max(0, int(fx))), min(NG - 2, max(0, int(fy)))
    tx, ty = fx - i, fy - j
    r0, r1 = grid[j], grid[j + 1]
    return (r0[i] * (1 - tx) + r0[i + 1] * tx) * (1 - ty) + (r1[i] * (1 - tx) + r1[i + 1] * tx) * ty


def cell(grid, x, y):
    return grid[min(NG - 1, max(0, round((y - GX0) / STEP)))][min(NG - 1, max(0, round((x - GX0) / STEP)))]


def height(x, y):
    return at(H_L, x, y)


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    label = cell(L_L, X, Y)
    if label == 6:
        return 6
    if nz < 0.6:
        if cell(C_L, X, Y) < 9.0 or z > 18.0 * S:
            return 2
        return 4 if cell(D_L, X, Y) < 4.0 else 7
    return label


land_ob = terrain('ground', lambda x, y: height(x / S, y / S) * S + 0.0006,
                  [M['meadow'], M['cobbles'], M['rock'], M['forest'], M['quay'], M['path'], M['bed'], M['earth']], pick, rings=320, segs=1300)
vltava = slab('vltava', M['river'], [(-2.0, -2.0), (2.0, -2.0), (2.0, 2.0), (-2.0, 2.0)], G - 0.002, G + WL * S, margin=0.0085)
# the cut down the base's rim where the ground stands above it
RIM = PLINTH_R * 0.995
bm = bmesh.new()
ring = []
for k in range(1441):
    a = 2 * math.pi * k / 1440
    x, y = RIM * math.cos(a), RIM * math.sin(a)
    ring.append((x, y, max(0.0, height(x / S, y / S) * S + 0.0006)))
for (x0, y0, h0), (x1, y1, h1) in zip(ring, ring[1:]):
    if h0 > 0.0005 or h1 > 0.0005:
        bm.faces.new((bm.verts.new((x0, y0, G)), bm.verts.new((x1, y1, G)), bm.verts.new((x1, y1, G + h1)), bm.verts.new((x0, y0, G + h0))))
rim_cut = finish('rimCut', bm, M['strata'], smooth_sides=False)

BEFORE = set(bpy.data.objects)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def spec(x, y, z, w, h, normal, shape='rect'):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def in_tile(x, y, pad=0.0):
    return math.hypot(x, y) < RC - pad


def prism(bm_, pts, z0, z1):
    add_prism(bm_, [bm_.verts.new(P(x, y, z0)) for x, y in pts], [bm_.verts.new(P(x, y, z1)) for x, y in pts])


def circle(cx, cy, r, n=24, phase=0.0):
    return [(cx + r * math.cos(phase + 2 * math.pi * k / n), cy + r * math.sin(phase + 2 * math.pi * k / n)) for k in range(n)]


def clip_circle(pts, r):
    """A polygon cut to the circle of radius r (Sutherland-Hodgman against a 256-gon)."""
    out = list(pts)
    n = 256
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        ax, ay, bx, by = r * math.cos(a0), r * math.sin(a0), r * math.cos(a1), r * math.sin(a1)

        def side(p):
            return (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)

        res = []
        for i in range(len(out)):
            p, q = out[i - 1], out[i]
            sp, sq = side(p), side(q)
            if sq >= 0:
                if sp < 0:
                    t = sp / (sp - sq)
                    res.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
                res.append(q)
            elif sp >= 0:
                t = sp / (sp - sq)
                res.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        out = res
        if len(out) < 3:
            return []
    return out


def signed_area(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


WALL_BM = {}        # material name: bmesh, for everything walled or roofed
WINDOWS, ARCHED = [], []
STATUES = []


def mesh_for(mat):
    if mat.name not in WALL_BM:
        WALL_BM[mat.name] = (bmesh.new(), mat)
    return WALL_BM[mat.name][0]


# ------------------------------------------------------------------ every building, roofed from its own outline
OV = 0.45           # the roofs' overhang, metres
GRID = 0.6          # the roofs' grid, metres
SKIP = {'Zámecká věž', 'svatý Vít'}
RIDGE_POLY = inside(RIDGE) | inside(WEST)
ON_RIDGE = RIDGE_POLY.tolist()


def frame_of(pts):
    """The building's long axis: (t, n) unit vectors and its extent (u0, u1, v0, v1) along them."""
    best = None
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(bx - ax, by - ay)
        if L < 0.8:
            continue
        t = ((bx - ax) / L, (by - ay) / L)
        us = [x * t[0] + y * t[1] for x, y in pts]
        vs = [-x * t[1] + y * t[0] for x, y in pts]
        area = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or area < best[0]:
            best = (area, t, min(us), max(us), min(vs), max(vs))
    _, t, u0, u1, v0, v1 = best
    if u1 - u0 < v1 - v0:
        t, u0, u1, v0, v1 = (-t[1], t[0]), v0, v1, -u1, -u0
    return t, (-t[1], t[0]), (u0, u1, v0, v1)


def local_sd(rings, X, Y):
    """Signed distance (inside positive) from points to the outline's rings."""
    within = np.zeros(X.shape, dtype=bool)
    d = np.full(X.shape, 1e6)
    for ring_ in rings:
        for (ax, ay), (bx, by) in zip(ring_, ring_[1:] + ring_[:1]):
            if ay != by:
                within ^= ((ay > Y) != (by > Y)) & (X < ax + (bx - ax) * (Y - ay) / (by - ay))
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy
            if L2 > 1e-9:
                tt = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0.0, 1.0)
                d = np.minimum(d, np.hypot(X - ax - tt * dx, Y - ay - tt * dy))
    return np.where(within, d, -d)


def roof_rise(kind, sd, U, V, ext, pitch, cap):
    """The roof's height over the eaves (metres) for its shape: hipped from the outline, gabled or
    half-hipped across the long axis."""
    u0, u1, v0, v1 = ext
    hw, hl = (v1 - v0) / 2, (u1 - u0) / 2
    across = hw - np.abs(V - (v0 + v1) / 2)
    if kind == 'gable':
        f = across
    elif kind == 'half':
        f = np.minimum(across, 0.55 * hw + 1.6 * (hl - np.abs(U - (u0 + u1) / 2)))
    elif kind == 'flat':
        f = np.minimum(sd, 0.3)
    else:
        f = sd
    return pitch * np.clip(f, -OV, cap / pitch)


def house(name, rings, levels, wall_mat, roof_mat, kind, pitch=1.25, cap=8.0, windows_too=True, big=False):
    outer = rings[0]
    t, n, ext = frame_of(outer)
    gz = [at(H_L, x, y) for x, y in outer]
    gu = [x * t[0] + y * t[1] for x, y in outer]
    g_low = min(gz)
    z_foot = g_low - 1.5
    # a long house on a slope steps down it: its eaves follow the ground along its length (castles stand level)
    tilt = 0.0
    if not big and ext[1] - ext[0] > 14.0:
        mu, mg = sum(gu) / len(gu), sum(gz) / len(gz)
        var = sum((u - mu) ** 2 for u in gu)
        tilt = sum((u - mu) * (g - mg) for u, g in zip(gu, gz)) / var if var > 1e-6 else 0.0
    uc = (ext[0] + ext[1]) / 2
    eave0 = max(g - tilt * (u - uc) for u, g in zip(gu, gz)) + levels * 3.1 + 0.4

    def eave_at(u):
        return eave0 + tilt * (u - uc)

    # the roof: a grid over the outline in the building's own frame, its edge vertices moved onto the eaves
    u0, u1, v0, v1 = ext
    us = np.arange(u0 - OV - GRID, u1 + OV + 2 * GRID, GRID)
    vs = np.arange(v0 - OV - GRID, v1 + OV + 2 * GRID, GRID)
    U, V = np.meshgrid(us, vs)
    X, Y = U * t[0] + V * n[0], U * t[1] + V * n[1]
    sd = local_sd(rings, X, Y)
    covered = sd > -OV
    if covered.sum() < 4:
        return
    near = covered.copy()
    near[1:, :] |= covered[:-1, :]
    near[:-1, :] |= covered[1:, :]
    near[:, 1:] |= covered[:, :-1]
    near[:, :-1] |= covered[:, 1:]
    gv, gu = np.gradient(sd, GRID)
    g2 = np.maximum(gu * gu + gv * gv, 1e-6)
    step_ = np.where(covered, 0.0, (-OV - sd) / g2)
    U2, V2 = U + step_ * gu, V + step_ * gv
    sd2 = np.where(covered, sd, -OV)
    Z = eave_at(U2) + roof_rise(kind, sd2, U2, V2, ext, pitch, cap)
    X2, Y2 = U2 * t[0] + V2 * n[0], U2 * t[1] + V2 * n[1]
    rb = mesh_for(roof_mat)
    verts = {}
    rows, cols = U.shape
    for j in range(rows):
        for i in range(cols):
            if near[j, i]:
                verts[j, i] = rb.verts.new(P(float(X2[j, i]), float(Y2[j, i]), float(Z[j, i])))
    for j in range(rows - 1):
        for i in range(cols - 1):
            quad = [verts.get(k) for k in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))]
            if all(quad) and (covered[j, i] or covered[j, i + 1] or covered[j + 1, i] or covered[j + 1, i + 1]):
                rb.faces.new(quad)
    # the walls, their tops following the roof (the gables rise with it)
    wb = mesh_for(wall_mat)
    for ring_ in rings:
        pts = ring_ + ring_[:1]
        tops = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            m = max(1, math.ceil(math.hypot(bx - ax, by - ay) / 1.2))
            for k in range(m):
                x, y = ax + (bx - ax) * k / m, ay + (by - ay) * k / m
                uu, vv = x * t[0] + y * t[1], x * n[0] + y * n[1]
                rise = roof_rise(kind, np.array(0.0), np.array(uu), np.array(vv), ext, pitch, cap)
                tops.append((x, y, eave_at(uu) + float(max(rise, 0.0))))
        tops.append(tops[0])
        for (xa, ya, za), (xb, yb, zb) in zip(tops, tops[1:]):
            wb.faces.new((wb.verts.new(P(xa, ya, z_foot)), wb.verts.new(P(xb, yb, z_foot)), wb.verts.new(P(xb, yb, zb)), wb.verts.new(P(xa, ya, za))))
    # a chimney or two
    if (u1 - u0) * (v1 - v0) > 70.0 and kind != 'flat':
        for _ in range(1 + int((u1 - u0) > 16.0)):
            j, i = rng.randrange(rows), rng.randrange(cols)
            if sd[j, i] > 1.4:
                x, y = float(X[j, i]), float(Y[j, i])
                zt = float(eave_at(float(U[j, i])) + roof_rise(kind, sd[j:j + 1, i:i + 1], U[j:j + 1, i:i + 1], V[j:j + 1, i:i + 1], ext, pitch, cap)[0, 0])
                prism(mesh_for(wall_mat), [(x - 0.4, y - 0.4), (x + 0.4, y - 0.4), (x + 0.4, y + 0.4), (x - 0.4, y + 0.4)], zt - 1.0, zt + 1.3)
    if not windows_too:
        return
    # windows on the walls that face the street, not a neighbour
    turn_ = 1.0 if signed_area(outer) > 0 else -1.0
    gap, ww, wh = (3.0, 1.15, 1.6) if big else (2.7, 0.95, 1.35)
    for (ax, ay), (bx, by) in zip(outer, outer[1:] + outer[:1]):
        L = math.hypot(bx - ax, by - ay)
        count = int((L - 0.8) / gap)
        if count < 1:
            continue
        nx, ny = turn_ * (by - ay) / L, -turn_ * (bx - ax) / L
        mx, my = (ax + bx) / 2, (ay + by) / 2
        if cell(B_L, mx + nx * 1.6, my + ny * 1.6) or not in_tile(mx, my, 1.0):
            continue
        g_edge = min(at(H_L, ax, ay), at(H_L, bx, by))
        z = g_edge + 1.0
        top = min(eave_at(ax * t[0] + ay * t[1]), eave_at(bx * t[0] + by * t[1]))
        while z + wh < top - 0.5:
            for k in range(count):
                s_ = (k + 0.5) / count
                WINDOWS.append(spec(ax + (bx - ax) * s_, ay + (by - ay) * s_, z, ww, wh, (nx, ny)))
            z += 3.1


def outline_of(b):
    outer = [tuple(p) for p in b['p']]
    if signed_area(outer) < 0:
        outer = outer[::-1]
    if any(math.hypot(x, y) > RC - 0.6 for x, y in outer):
        outer = clip_circle(outer, RC - 0.6)
    if len(outer) < 3:
        return []
    inner = [[tuple(p) for p in r] for r in (b.get('i') or []) if all(math.hypot(x, y) < RC - 0.6 for x, y in r)]
    return [outer] + inner


CASTLE_NAMES = {'Hrádek', 'Horní hrad', 'Dolní hrad', 'Zámecké barokní divadlo', 'Máselnice', 'Nové purkrabství', 'Staré purkrabství', 'Archiv', 'Kočárovny', 'Prachárna', 'Vrátnice (bývalá)'}
for idx, b in enumerate(BUILDINGS):
    if b.get('n') in SKIP or b.get('k') == 'bridge':
        continue
    rings = outline_of(b)
    if not rings:
        continue
    outer = rings[0]
    cx_, cy_ = sum(x for x, _ in outer) / len(outer), sum(y for _, y in outer) / len(outer)
    castle = b.get('n') in CASTLE_NAMES or cell(ON_RIDGE, cx_, cy_)
    try:
        levels = int(float(b.get('l') or 0))
    except ValueError:
        levels = 0
    if b.get('k') in ('garage', 'garages'):
        levels = 1
    if not levels:
        levels = rng.choice((2, 2, 3, 3, 4)) if castle else rng.choice((2, 2, 3, 3))
    levels = min(levels, 5)
    t_, n_, (u0, u1, v0, v1) = frame_of(outer)
    fill = abs(signed_area(outer)) / max(1.0, (u1 - u0) * (v1 - v0))
    roof_tag = b.get('r')
    if roof_tag == 'flat':
        kind = 'flat'
    elif roof_tag in ('half-hipped', 'side_half-hipped') or (roof_tag is None and fill > 0.85 and rng.random() < 0.3):
        kind = 'half'
    elif roof_tag in ('hipped', 'many') or fill < 0.82 or len(rings) > 1 or (v1 - v0) > 17.0:
        kind = 'hip'
    else:
        kind = 'gable'
    if castle:
        house(f'castle{idx}', rings, levels, M['sgraffito'], M['tile2'] if rng.random() < 0.6 else M['tile0'], kind, pitch=1.05, cap=8.5, big=True)
    else:
        house(f'house{idx}', rings, levels, rng.choice(HOUSES), rng.choice(TILES), kind, pitch=1.25, cap=8.0)


# ------------------------------------------------------------------ the castle tower
TX, TY = 86.2, 87.6
TG = at(H_L, TX, TY)
TR = 5.9


def ring_lathe(name, mat, profile, segs=48):
    return lathe(name, mat, [(r * S, z * S) for r, z in profile], P(TX, TY, TG), segs=segs)


ring_lathe('towerFoot', M['stone'], [(TR + 0.5, -4.0), (TR + 0.5, 1.2), (TR, 1.6), (TR, 12.0), (0.0, 12.0)])
ring_lathe('towerShaft', M['towerPink'], [(TR, 12.0), (TR, 27.0), (0.0, 27.0)])
for z, h in ((12.0, 0.7), (19.5, 0.5), (26.2, 0.9)):
    ring_lathe(f'towerBand{z}', M['towerOchre'], [(TR + 0.12, z), (TR + 0.25, z + h * 0.3), (TR + 0.25, z + h), (0.0, z + h)])
for k in range(12):           # the painted pilasters between the shaft's bands
    a = 2 * math.pi * (k + 0.5) / 12
    for z0, z1 in ((12.7, 19.5), (20.0, 26.2)):
        windows('towerPilaster', M['towerOchre'], [spec(TX + TR * math.cos(a), TY + TR * math.sin(a), z0, 0.7, z1 - z0, (math.cos(a), math.sin(a)))], depth=0.12 * S)
    a2 = 2 * math.pi * k / 12
    for z0 in (14.0, 21.5):
        ARCHED.append(spec(TX + TR * math.cos(a2), TY + TR * math.sin(a2), z0, 0.9, 2.0, (math.cos(a2), math.sin(a2)), 'round'))
    windows('towerPainting', M['towerGreen'], [spec(TX + TR * math.cos(a2), TY + TR * math.sin(a2), 17.0, 1.3, 1.2, (math.cos(a2), math.sin(a2)), 'round')], depth=0.1 * S)
# the gallery: nineteen Tuscan columns round the drum, under a ring of arches and the sloping roof
ring_lathe('galleryFloor', M['towerOchre'], [(TR + 0.6, 27.0), (TR + 0.6, 27.6), (0.0, 27.6)])
ring_lathe('galleryCore', M['towerPink'], [(TR - 1.6, 27.6), (TR - 1.6, 31.2), (0.0, 31.2)])
for k in range(19):
    a = 2 * math.pi * k / 19
    column(f'galleryColumn{k}', M['column'], (TX + (TR + 0.15) * math.cos(a)) * S, (TY + (TR + 0.15) * math.sin(a)) * S, G + (TG + 27.6) * S, 2.6 * S, 0.24 * S, cap_mat=M['column'])
arcade_ring('galleryArches', M['towerPink'], (TR + 0.45) * S, 0.5 * S, G + (TG + 30.2) * S, 1.3 * S, 19, 0.75 * S, center=(TX * S, TY * S))
ring_lathe('galleryRoof', M['copper'], [(TR + 1.0, 31.4), (TR + 1.0, 31.6), (TR - 1.9, 33.2), (0.0, 33.2)])
ring_lathe('drum', M['towerPink'], [(TR - 1.7, 33.2), (TR - 1.9, 37.6), (TR - 1.7, 37.6), (TR - 1.6, 38.2), (0.0, 38.2)])
for k in range(4):            # the clocks
    a = math.pi / 4 + k * math.pi / 2
    r = TR - 1.75
    windows('clockFace', M['dial'], [spec(TX + r * math.cos(a), TY + r * math.sin(a), 34.4, 2.0, 2.0, (math.cos(a), math.sin(a)), 'round')], depth=0.25 * S)
    windows('clockHands', M['dark'], [spec(TX + (r + 0.05) * math.cos(a), TY + (r + 0.05) * math.sin(a), 35.0, 0.16, 0.9, (math.cos(a), math.sin(a)))], depth=0.3 * S)
    b2 = a + math.pi / 4
    ARCHED.append(spec(TX + (r - 0.1) * math.cos(b2), TY + (r - 0.1) * math.sin(b2), 34.0, 0.9, 2.6, (math.cos(b2), math.sin(b2)), 'round'))
# the helmet roof in green copper, its four dormers, the lantern with its bells and the gilded top
ring_lathe('helmet', M['copper'], [(TR - 1.4, 38.2), (TR - 1.0, 39.4), (TR - 1.3, 40.8), (TR - 2.4, 42.6), (TR - 4.3, 44.2), (1.1, 44.6), (0.0, 44.6)], segs=64)
for k in range(4):
    a = k * math.pi / 2
    dx, dy = math.cos(a), math.sin(a)
    r = TR - 1.6
    cx_, cy_ = TX + dx * r, TY + dy * r
    box_m('dormer', M['towerPink'], Matrix.Translation(P(cx_, cy_, 40.5)) @ Matrix.Rotation(a, 4, 'Z'), (1.6 * S, 1.5 * S, 2.2 * S))
    ARCHED.append(spec(cx_ + dx * 0.8, cy_ + dy * 0.8, 40.0, 0.7, 1.3, (dx, dy), 'round'))
    pyramid('dormerRoof', M['copper'], cx_ * S, cy_ * S, G + (TG + 41.6) * S, 2.0 * S, 1.3 * S, rot=a)
ring_lathe('lantern', M['towerPink'], [(1.2, 44.6), (1.2, 47.4), (0.0, 47.4)], segs=24)
for k in range(6):
    a = 2 * math.pi * k / 6
    ARCHED.append(spec(TX + 1.2 * math.cos(a), TY + 1.2 * math.sin(a), 45.2, 0.55, 1.7, (math.cos(a), math.sin(a)), 'round'))
ring_lathe('lanternCap', M['copper'], [(1.45, 47.4), (1.4, 47.8), (0.9, 49.0), (0.2, 50.4), (0.15, 52.6), (0.0, 52.6)], segs=24)
ring_lathe('finial', M['gold'], [(0.0, 52.4), (0.45, 52.9), (0.45, 53.2), (0.0, 53.8), (0.08, 53.8), (0.08, 54.5), (0.0, 54.5)], segs=16)


# ------------------------------------------------------------------ St Vitus: the nave, the chancel and the west tower
VG = at(H_L, 96.0, -155.0)
NAVE = [(80.0, -167.0), (109.0, -167.0), (109.0, -145.0), (80.0, -145.0)]
CHANCEL = [(108.0, -161.0), (125.0, -161.0), (128.0, -155.5), (125.0, -150.0), (108.0, -150.0)]


def church_block(name, pts, wall_h, rise, roof_mat, kind):
    """A part of the church: its walls `wall_h` metres up from the ground and its roof `rise` over them."""
    t, n, ext = frame_of(pts)
    hw = (ext[3] - ext[2]) / 2
    gz = [at(H_L, x, y) for x, y in pts]
    levels = (min(gz) + wall_h - max(gz) - 0.4) / 3.1
    house(name, [pts], levels, M['churchWall'], roof_mat, kind, pitch=rise / hw, cap=rise, windows_too=False)


church_block('vitusNave', NAVE, 25.0, 15.0, M['slate'], 'half')
church_block('vitusChancel', CHANCEL, 20.0, 9.0, M['tile2'], 'hip')
for x in (84.0, 90.0, 96.0, 102.0):          # the nave's tall pointed windows and buttresses
    for y, ny in ((-167.0, -1.0), (-145.0, 1.0)):
        ARCHED.append(spec(x, y, VG + 5.0, 2.0, 13.0, (0.0, ny), 'pointed'))
        prism(mesh_for(M['churchWall']), [(x + 2.6, y), (x + 3.4, y), (x + 3.4, y + ny * 1.2), (x + 2.6, y + ny * 1.2)], VG - 1.5, VG + 18.0)
for x, y, nrm in ((113.0, -161.0, (0.0, -1.0)), (119.0, -161.0, (0.0, -1.0)), (113.0, -150.0, (0.0, 1.0)), (119.0, -150.0, (0.0, 1.0)), (127.0, -155.5, (1.0, 0.0))):
    ARCHED.append(spec(x, y, VG + 4.0, 1.8, 10.0, nrm, 'pointed'))
# the west tower: a square shaft, four gables round the foot of a black spire
WX, WY = 78.0, -155.5
wt = mesh_for(M['churchWall'])
prism(wt, [(WX - 3.2, WY - 2.8), (WX + 3.2, WY - 2.8), (WX + 3.2, WY + 2.8), (WX - 3.2, WY + 2.8)], VG - 1.5, VG + 40.0)
for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
    half = 3.2 if dx == 0 else 2.8         # half the face's width
    fx, fy = WX + dx * 3.2, WY + dy * 2.8   # the face's middle
    tx_, ty_ = -dy, dx
    gable_pts = [(fx + tx_ * half, fy + ty_ * half), (fx - tx_ * half, fy - ty_ * half)]
    bmg = mesh_for(M['churchWall'])
    a0 = bmg.verts.new(P(gable_pts[0][0], gable_pts[0][1], VG + 40.0))
    a1 = bmg.verts.new(P(gable_pts[1][0], gable_pts[1][1], VG + 40.0))
    a2 = bmg.verts.new(P(fx, fy, VG + 43.5))
    bmg.faces.new((a0, a1, a2))
    for z0 in (VG + 30.0, VG + 35.5):
        ARCHED.append(spec(fx + dx * 0.05, fy + dy * 0.05, z0, 1.0, 3.4, (dx, dy), 'pointed'))
    ARCHED.append(spec(fx + dx * 0.05, fy + dy * 0.05, VG + 41.0, 0.6, 1.4, (dx, dy), 'pointed'))
    windows('vitusClock', M['dial'], [spec(fx + dx * 0.1, fy + dy * 0.1, VG + 26.0, 1.8, 1.8, (dx, dy), 'round')], depth=0.2 * S)
pyramid('vitusSpire', M['spire'], WX * S, WY * S, G + (VG + 40.0) * S, 6.0 * S, 15.0 * S)
lathe('vitusCross', M['gold'], [(0.0, 0.0), (0.25 * S, 0.3 * S), (0.0, 0.9 * S)], P(WX, WY, VG + 55.0), segs=12)
bar('vitusCrossBar', M['gold'], P(WX - 0.6, WY, VG + 56.3), P(WX + 0.6, WY, VG + 56.3), 0.12 * S)
bar('vitusCrossPost', M['gold'], P(WX, WY, VG + 55.4), P(WX, WY, VG + 57.4), 0.12 * S)


# ------------------------------------------------------------------ the statues (the scans, in stone)
def scan_mesh(folder, cut):
    src = import_model(folder, folder + 'Figure')
    stand_sourced(src, cut=cut, turn=0.0, height=S, z=0.0, mat=M['statue'], report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


FIGURES = {'nepomuk': scan_mesh('nepomuk', 0.2), 'madonnina': scan_mesh('madonnina', 0.34)}


def statue(figure, x, y, z, height_, facing):
    """A statue `height_` metres tall standing at (x, y, z), facing `facing` radians (0 east)."""
    ob = bpy.data.objects.new(f'statue{len(STATUES)}', FIGURES[figure])
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(height_, 4)
    STATUES.append(ob)


def pedestal(x, y, z, w, h):
    prism(mesh_for(M['stone']), [(x - w / 2, y - w / 2), (x + w / 2, y - w / 2), (x + w / 2, y + w / 2), (x - w / 2, y + w / 2)], z, z + h)


CAM_FACING = math.radians(-122.0 - TURN)


# ------------------------------------------------------------------ the Cloak Bridge, across the cleft from the Upper Castle to the theatre
CA, CB = (-108.0, 123.6), (-152.0, 116.6)
cl = math.dist(CA, CB)
ct = ((CB[0] - CA[0]) / cl, (CB[1] - CA[1]) / cl)
cn = (-ct[1], ct[0])
DECK = 32.5
HALF = 3.1
BAYS = 4


def along(u, v):
    return (CA[0] + ct[0] * u + cn[0] * v, CA[1] + ct[1] * u + cn[1] * v)


bay = cl / BAYS
for k in range(BAYS + 1):          # the piers, down to the cleft's floor
    u = k * bay
    px, py = along(u, 0.0)
    g = at(H_L, px, py)
    w = 1.2 if k in (0, BAYS) else 1.6
    prism(mesh_for(M['sgraffito']), [along(u - w, -HALF - 0.4), along(u + w, -HALF - 0.4), along(u + w, HALF + 0.4), along(u - w, HALF + 0.4)], g - 2.0, 15.0)
tiers = ((15.0, 4.6, 3.6), (19.6, 6.0, 1.9))            # spring height, band height, arch radius
for z0, h, a in tiers:
    for v in (-HALF, HALF - 0.8):
        pts = [along(k * bay, v) for k in range(BAYS + 1)]
        arcade_path(f'cloakArcade{z0}{v}', M['sgraffito'], [(x * S, y * S) for x, y in pts], 0.8 * S, G + z0 * S, h * S, a * S)
# the two covered floors, their windows, and the open top with its balustrade and saints
prism(mesh_for(M['sgraffito']), [along(0.0, -HALF), along(cl, -HALF), along(cl, HALF), along(0.0, HALF)], 19.4, 19.9)
prism(mesh_for(M['sgraffito']), [along(0.0, -HALF), along(cl, -HALF), along(cl, HALF), along(0.0, HALF)], 25.6, DECK)
prism(mesh_for(M['stone']), [along(0.0, -HALF - 0.25), along(cl, -HALF - 0.25), along(cl, HALF + 0.25), along(0.0, HALF + 0.25)], DECK - 0.6, DECK)
for v_, sgn in ((-HALF - 0.25, -1.0), (HALF + 0.25, 1.0)):
    for k in range(int(cl / 2.4)):
        u = (k + 0.5) * cl / int(cl / 2.4)
        x, y = along(u, v_)
        ARCHED.append(spec(x, y, 27.0, 1.0, 1.7, (cn[0] * sgn, cn[1] * sgn), 'round'))
        x, y = along(u, v_)
        ARCHED.append(spec(x, y, 21.0, 1.2, 2.4, (cn[0] * sgn, cn[1] * sgn), 'round'))
    pts = [along(u, v_ - sgn * 0.2) for u in (0.0, cl)]
    prism(mesh_for(M['stone']), [pts[0], pts[1], along(cl, v_ - sgn * 0.6), along(0.0, v_ - sgn * 0.6)], DECK, DECK + 1.05)
for (sx, sy), figure in (((-122.1, 120.0), 'nepomuk'), ((-123.0, 123.1), 'nepomuk'), ((-131.3, 121.7), 'nepomuk'), ((-130.6, 118.5), 'nepomuk')):
    u = (sx - CA[0]) * ct[0] + (sy - CA[1]) * ct[1]
    v = math.copysign(HALF - 0.7, (sx - CA[0]) * cn[0] + (sy - CA[1]) * cn[1])
    x, y = along(u, v)
    pedestal(x, y, DECK, 0.9, 0.9)
    statue(figure, x, y, DECK + 0.9, 2.2, math.atan2(-cn[1] * math.copysign(1, v), -cn[0] * math.copysign(1, v)))


# ------------------------------------------------------------------ the bear moat's bridge with St Joseph and the Virgin, the corridor over Latrán
BA, BB = (98.6, 122.3), (80.7, 127.8)
bz = at(H_L, 100.0, 122.0)
bl = math.dist(BA, BB)
bt = ((BB[0] - BA[0]) / bl, (BB[1] - BA[1]) / bl)
bn = (-bt[1], bt[0])


def moat_at(u, v):
    return (BA[0] + bt[0] * u + bn[0] * v, BA[1] + bt[1] * u + bn[1] * v)


prism(mesh_for(M['stone']), [moat_at(-1.0, -2.6), moat_at(bl + 1.0, -2.6), moat_at(bl + 1.0, 2.6), moat_at(-1.0, 2.6)], bz - 0.6, bz + 0.1)
arcade_path('moatArch', M['stone'], [(x * S, y * S) for x, y in (moat_at(2.0, -2.6), moat_at(bl - 2.0, -2.6))], 5.2 * S, G + (bz - 9.0) * S, 8.4 * S, 4.6 * S)
for v in (-2.4, 2.4):
    prism(mesh_for(M['stone']), [moat_at(0.0, v - 0.2), moat_at(bl, v - 0.2), moat_at(bl, v + 0.2), moat_at(0.0, v + 0.2)], bz + 0.1, bz + 1.0)
for (sx, sy), figure in (((89.6, 127.7), 'nepomuk'), ((88.5, 122.7), 'madonnina')):
    u = (sx - BA[0]) * bt[0] + (sy - BA[1]) * bt[1]
    v = math.copysign(2.4, (sx - BA[0]) * bn[0] + (sy - BA[1]) * bn[1])
    x, y = moat_at(u, v)
    pedestal(x, y, bz + 1.0, 0.8, 0.8)
    statue(figure, x, y, bz + 1.8, 2.0, math.atan2(-bn[1] * math.copysign(1, v), -bn[0] * math.copysign(1, v)))
CORRIDOR = [(139.2, 90.3), (155.0, 100.6), (166.0, 107.8)]
for (ax, ay), (bx, by) in zip(CORRIDOR, CORRIDOR[1:]):
    L = math.hypot(bx - ax, by - ay)
    tx_, ty_ = (bx - ax) / L, (by - ay) / L
    za = max(at(H_L, ax, ay), at(H_L, bx, by)) + 6.5
    pts = [(ax - ty_ * 1.6, ay + tx_ * 1.6), (bx - ty_ * 1.6, by + tx_ * 1.6), (bx + ty_ * 1.6, by - tx_ * 1.6), (ax + ty_ * 1.6, ay - tx_ * 1.6)]
    prism(mesh_for(rng.choice(HOUSES[:4])), pts, za, za + 3.6)
    arcade_path(f'corridorArches{ax}', M['stone'], [(x * S, y * S) for x, y in ((ax - ty_ * 1.6, ay + tx_ * 1.6), (bx - ty_ * 1.6, by + tx_ * 1.6))], 3.2 * S, G + (za - 6.5) * S, 6.5 * S, 2.6 * S, normal_side=-1)
    gable_pts = [(ax, ay), (bx, by)]
    rb = mesh_for(M['tile1'])
    e = [rb.verts.new(P(x + sg * -ty_ * 2.0, y + sg * tx_ * 2.0, za + 3.6)) for (x, y) in gable_pts for sg in (1, -1)]
    r_ = [rb.verts.new(P(x, y, za + 5.2)) for (x, y) in gable_pts]
    rb.faces.new((e[0], e[2], r_[1], r_[0]))
    rb.faces.new((e[1], r_[0], r_[1], e[3]))
    for k in range(int(L / 2.6)):
        s_ = (k + 0.5) / int(L / 2.6)
        for sg in (1, -1):
            WINDOWS.append(spec(ax + (bx - ax) * s_ + sg * -ty_ * 1.6, ay + (by - ay) * s_ + sg * tx_ * 1.6, za + 1.2, 0.8, 1.2, (sg * -ty_, sg * tx_)))


# ------------------------------------------------------------------ the bridges over the river and the weir
def deck_bridge(name, a, b, width, z, mat, piers, rail_mat, rail_h=1.0):
    L = math.dist(a, b)
    tx_, ty_ = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx_, ny_ = -ty_, tx_

    def q(u, v):
        return (a[0] + tx_ * u + nx_ * v, a[1] + ty_ * u + ny_ * v)

    prism(mesh_for(mat), [q(-2.0, -width / 2), q(L + 2.0, -width / 2), q(L + 2.0, width / 2), q(-2.0, width / 2)], z - 0.8, z)
    for v in (-width / 2, width / 2 - 0.3):
        prism(mesh_for(rail_mat), [q(-2.0, v), q(L + 2.0, v), q(L + 2.0, v + 0.3), q(-2.0, v + 0.3)], z, z + rail_h)
    for k in range(1, piers + 1):
        u = L * k / (piers + 1)
        prism(mesh_for(M['stone']), [q(u - 0.9, -width / 2 - 0.3), q(u + 0.9, -width / 2 - 0.3), q(u + 0.9, width / 2 + 0.3), q(u - 0.9, width / 2 + 0.3)], -1.5, z - 0.8)
    return q


laz = deck_bridge('lazebnicky', (56.8, 15.3), (81.0, 42.6), 7.0, WL + 2.9, M['stone'], 2, M['stone'])
lz_u = math.dist((56.8, 15.3), (69.6, 26.3))
x, y = laz(lz_u, -3.0)
pedestal(x, y, WL + 2.9, 1.0, 1.3)
statue('nepomuk', x, y, WL + 4.2, 2.3, math.atan2(-(81.0 - 56.8), (42.6 - 15.3)))
x, y = laz(math.dist((56.8, 15.3), (66.0, 28.7)), 3.0)
pedestal(x, y, WL + 2.9, 0.9, 1.0)
bar('crucifixPost', M['wood'], P(x, y, WL + 3.9), P(x, y, WL + 8.4), 0.22 * S)
bar('crucifixBeam', M['wood'], P(x - 0.9, y, WL + 7.3), P(x + 0.9, y, WL + 7.3), 0.2 * S)
deck_bridge('jeleniLavka', (-105.7, 90.7), (-77.5, 49.5), 3.0, WL + 3.2, M['wood'], 2, M['wood'])
for a_, b_, w_ in (((-78.9, 18.1), (-78.0, 28.9), 4.0), ((-19.2, 46.4), (-16.0, 40.7), 3.0), ((-162.4, 27.4), (-157.4, 25.2), 3.0)):
    deck_bridge('millBridge', a_, b_, w_, max(at(H_L, *a_), at(H_L, *b_)) + 0.3, M['stone'], 0, M['stone'], rail_h=0.9)
WEIR = [(-107.3, 37.4), (-135.0, 28.7), (-149.4, 23.1), (-155.0, 24.9)]
for (ax, ay), (bx, by) in zip(WEIR, WEIR[1:]):
    L = math.hypot(bx - ax, by - ay)
    nx_, ny_ = -(by - ay) / L, (bx - ax) / L
    prism(mesh_for(M['quay']), [(ax, ay), (bx, by), (bx + nx_ * 1.2, by + ny_ * 1.2), (ax + nx_ * 1.2, ay + ny_ * 1.2)], -1.0, WL + 0.18)
    for k in range(int(L / 1.4)):
        s_ = (k + rng.random()) / int(L / 1.4)
        fx, fy = ax + (bx - ax) * s_, ay + (by - ay) * s_
        off = 1.4 + 2.5 * rng.random()
        prism(mesh_for(M['foam']), circle(fx - nx_ * off, fy - ny_ * off, 0.7 + 0.8 * rng.random(), 8), WL - 0.1, WL + 0.12)


# ------------------------------------------------------------------ the Marian plague column on the square
MX, MY = 13.0, -118.0
MG = at(H_L, MX, MY)
lathe('columnBasin', M['stone'], [(r * S, z * S) for r, z in ((5.2, 0.0), (5.2, 0.9), (4.8, 0.9), (4.8, 0.3), (0.0, 0.3))], P(MX, MY, MG - 0.3), segs=8)
lathe('columnBase', M['stone'], [(r * S, z * S) for r, z in ((2.3, 0.0), (2.3, 1.2), (1.8, 1.4), (1.6, 3.6), (1.9, 3.9), (1.9, 4.3), (0.0, 4.3))], P(MX, MY, MG), segs=8)
for k in range(8):
    a = 2 * math.pi * k / 8 + math.pi / 8
    x, y = MX + 3.6 * math.cos(a), MY + 3.6 * math.sin(a)
    pedestal(x, y, MG + 0.6, 0.8, 1.0)
    statue('nepomuk' if k % 2 else 'madonnina', x, y, MG + 1.6, 1.8, a)
lathe('columnShaft', M['statue'], [(r * S, z * S) for r, z in ((0.55, 0.0), (0.5, 9.0), (0.75, 9.3), (0.75, 9.8), (0.0, 9.8))], P(MX, MY, MG + 4.3), segs=24, smooth=True)
statue('madonnina', MX, MY, MG + 14.1, 2.6, CAM_FACING)
lathe('halo', M['gold'], [(0.5 * S, 0.0), (0.55 * S, 0.06 * S), (0.0, 0.06 * S)], P(MX, MY, MG + 16.6), segs=16)


# ------------------------------------------------------------------ the windows, then every wall and roof
glazed('windows', WINDOWS, M['frame'], bars=True)
glazed('arched', ARCHED, M['frame'], glass=M['dark'], bars=False)
for name, (bm_, mat) in WALL_BM.items():
    finish(f'built_{name}', bm_, mat, smooth_sides=False)


# ------------------------------------------------------------------ trees: the woods under the castle, the gardens, a few by the river
def free_for_tree(x, y, room):
    if not in_tile(x, y, 6.0) or cell(D_L, x, y) < 2.0:
        return False
    return not any(cell(B_L, x + dx, y + dy) for dx, dy in ((0, 0), (room, 0), (-room, 0), (0, room), (0, -room)))


GREEN_TREES = {'forest': 0.006, 'scrub': 0.004, 'park': 0.003, 'garden': 0.002, 'grassland': 0.0015, 'grass': 0.0012}
trees = 0
for g in PLAN['green']:
    rate = GREEN_TREES.get(g['k'])
    poly = [tuple(p) for p in g['p']]
    if rate is None or len(poly) < 3:
        continue
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    area = abs(signed_area(poly))
    mask = inside(poly).tolist()
    for _ in range(int(area * rate) + 1):
        x, y = rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys))
        if not cell(mask, x, y) or not free_for_tree(x, y, 3.5):
            continue
        h = rng.uniform(8.0, 15.0)
        z = height(x, y)
        if rng.random() < 0.2 and g['k'] in ('forest', 'scrub'):
            fir(f'fir{trees}', x * S, y * S, h * 1.2 * S, h * 0.22 * S, z=G + z * S)
        else:
            tree(f'tree{trees}', x * S, y * S, h * S, h * 0.36 * S, mat=rng.choice(('leaf', 'leaf', 'leafDark')), z=G + z * S)
        trees += 1
print('TREES', trees)


# ------------------------------------------------------------------ canoes on the river, people in the streets and on the bridges
CANOES = [(-140.0, -20.0, 1.75), (-150.0, -70.0, 1.65), (-60.0, 70.0, -0.3), (20.0, 58.0, -0.4), (110.0, 15.0, -0.5), (-120.0, -150.0, 2.4), (-30.0, -185.0, 3.1), (150.0, -5.0, -0.35)]
for k, (x, y, a) in enumerate(CANOES):
    if cell(D_L, x, y) > -2.5 or not in_tile(x, y, 6.0):
        continue
    m = Matrix.Translation(P(x, y, WL - 0.15)) @ Matrix.Rotation(a, 4, 'Z')
    hull = (M['canoeRed'], M['canoeYellow'], M['canoeGreen'])[k % 3]
    lathe(f'canoe{k}', hull, [(r * S, z * S) for r, z in ((0.0, 0.0), (0.3, 0.6), (0.45, 2.3), (0.3, 4.0), (0.0, 4.6))], (0, 0, 0), segs=16,
          matrix=m @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -2.3 * S)), sx=0.6, smooth=True)
    for s_ in (-1.1, 1.1):
        q = m @ Vector((s_ * S, 0.0, 0.0))
        person(f'paddler{k}{s_}', q.x, q.y, a, ('red', 'blue', 'yellow', 'white', 'green')[(k + int(s_ > 0)) % 5], scale=PS * 0.75, z=q.z)
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
people = 0
for _ in range(900):
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if not in_tile(x, y, 3.0) or cell(L_L, x, y) not in (1, 5) or cell(B_L, x, y) or cell(D_L, x, y) < 2.0:
        continue
    if rng.random() > 0.35 and math.hypot(x - 23.0, y + 107.0) > 30.0:
        continue
    person(f'p{people}', x * S, y * S, rng.random() * 6.28, SHIRTS[people % 5], scale=PS, z=G + height(x, y) * S)
    people += 1
    if people >= 150:
        break
for k in range(8):
    x, y = laz(3.0 + k * 3.6, rng.uniform(-2.0, 2.0))
    person(f'bridgeP{k}', x * S, y * S, rng.random() * 6.28, SHIRTS[k % 5], scale=PS, z=G + (WL + 2.9) * S)
print('PEOPLE', people)

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land_ob, vltava, rim_cut] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('cesky-krumlov')

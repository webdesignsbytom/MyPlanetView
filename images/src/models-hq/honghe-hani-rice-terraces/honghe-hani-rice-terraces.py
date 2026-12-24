# The Cultural Landscape of Honghe Hani Rice Terraces (Yunnan, China) in the high-quality look (hq.py,
# parts.py), laid out in metres (drawn steeper and the terraces taller than life): the Hani's four
# parts of one system, top to bottom. The forest on the crest and its steep flanks; under it the
# villages of mushroom houses, rammed-earth walls under tall rounded thatched roofs, some with a flat
# earthen roof on a side wing, on their stone-faced platforms; below them the terraces stepping down
# the mountainside along its contours, round its spurs and into its gullies, the paddies flooded and
# shining with the sky, silver, blue and muddy, a few green with young rice, a grassy bund along every
# lip and across between the fields; a stone path climbing from the valley to the village.
# Run: blender -b --factory-startup -P honghe-hani-rice-terraces.py -- honghe-hani-rice-terraces-1024.png 1024 honghe-hani-rice-terraces.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
S = 0.0075                      # metres to the tile's units
PL = Plan(S)
K = Kit(PL)
RIN = PLINTH_R - 0.01           # as ground_tile lays its rings
R = RIN / S                     # the tile's radius in metres
RISE, WALL, LIP, BUND_H = 3.4, 1.0, 1.4, 0.4      # a terrace's height, its wall's lean, the lip's width, the bunds' height
RISE_V = 2.4                    # the village's platforms
rng = random.Random(1111)

M['hnSilver'] = material('haniFloodedSilver', '#86aec6', 0.05, vary='#7aa4bd', vary_scale=20, coat=0.35, bump=0.02, bump_scale=60)
M['hnBlue'] = material('haniFloodedBlue', '#5a8db5', 0.05, vary='#5083ab', vary_scale=20, coat=0.35, bump=0.02, bump_scale=60)
M['hnMud'] = material('haniFloodedMud', '#9c8b66', 0.12, vary='#8e7e5b', vary_scale=20, coat=0.3, bump=0.03, bump_scale=60)
M['hnYoung'] = material('haniYoungRice', '#94bf4f', 0.8, vary='#86b346', vary_scale=40, bump=0.25, bump_scale=300)
M['hnSeed'] = material('haniSeedBed', '#5e9a39', 0.8, vary='#548e32', vary_scale=40, bump=0.25, bump_scale=300)
M['hnRiser'] = cavity(material('haniTerraceWall', '#6a5d39', 0.9, vary='#56602f', vary_scale=6, bump=0.45, bump_scale=60), 0.02, 0.55)
M['hnBund'] = material('haniBund', '#6a9638', 0.85, vary='#5d8a31', vary_scale=10, bump=0.3, bump_scale=200)
M['hnForest'] = material('haniForestFloor', '#33572a', 0.9, vary='#2c4d24', vary_scale=10, bump=0.3, bump_scale=120)
M['hnYard'] = material('haniYard', '#b08b5f', 0.9, vary='#a07d53', vary_scale=20, bump=0.2, bump_scale=200)
M['hnStone'] = cavity(material('haniStoneWall', '#8f8675', 0.9, vary='#7a7262', vary_scale=8, bump=0.5, bump_scale=60), 0.02, 0.5)
M['hnPath'] = material('haniPath', '#a6987c', 0.85, vary='#968a70', vary_scale=30, bump=0.3, bump_scale=200)
M['hnWall'] = cavity(material('haniRammedEarth', '#bb9263', 0.9, vary='#a98157', vary_scale=25, bump=0.25, bump_scale=200), 0.02, 0.6)
M['hnEarthRoof'] = material('haniEarthRoof', '#a3825a', 0.92, vary='#93754f', vary_scale=25, bump=0.3, bump_scale=200)
M['hnThatch'] = thatch('haniThatch', '#a08a5f', '#6f5e43')
M['hnShade'] = material('haniShade', '#2e2620', 0.9)
M['hnLeafA'] = material('haniLeafA', '#2f6330', 0.85, vary='#285629', vary_scale=14, bump=0.35, bump_scale=90)
M['hnLeafB'] = material('haniLeafB', '#3f7634', 0.85, vary='#36692d', vary_scale=14, bump=0.35, bump_scale=90)
M['hnLeafC'] = material('haniLeafC', '#567f39', 0.85, vary='#4b7231', vary_scale=14, bump=0.35, bump_scale=90)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------ the mountainside (metres; the slope climbs to +y, turned to face the camera at the end)
VILLAGES = ((0.20, 0.20, 0.25, 0.13), (-0.56, 0.17, 0.13, 0.09))     # each village's middle and half-widths, in tile radii


def raw(x, y):
    """The slope from the valley at the front to the crest at the back, bent round its spurs and gullies."""
    xn, yn = x / R, y / R
    spur = (0.11 * np.cos(2 * np.pi * (xn - 0.18) / 0.74) + 0.04 * np.cos(2 * np.pi * (xn + 0.21) / 0.31)
            + 0.03 * np.sin(2 * np.pi * (0.9 * xn + 0.6 * yn) / 0.27))
    t = yn + spur * np.exp(-((yn + 0.1) / 0.8) ** 2)
    return 84.0 * sstep(-1.08, 0.95, t) + 2.5 * np.sin(7.3 * xn + 1.2) * np.cos(6.1 * yn - 0.4) * sstep(-0.85, -0.55, yn)    # no bumps on the valley's floor


def village_w(x, y):
    w = np.zeros(np.shape(x))
    for cx, cy, ax, ay in VILLAGES:
        w = np.maximum(w, 1.0 - sstep(0.6, 1.0, np.hypot((x / R - cx) / ax, (y / R - cy) / ay)))
    return w


V_LEVEL = [float(raw(np.array(cx * R), np.array(cy * R))) for cx, cy, _, _ in VILLAGES]


def smooth_h(x, y):
    """The ground before it is terraced: each village's shoulder eased flatter, all brought down to the rim."""
    h = raw(x, y)
    for (cx, cy, ax, ay), hv in zip(VILLAGES, V_LEVEL):
        w = 1.0 - sstep(0.6, 1.05, np.hypot((x / R - cx) / ax, (y / R - cy) / ay))
        h = h * (1 - w) + (hv + 0.10 * (y - cy * R)) * w
    return h * (1.0 - sstep(0.80, 0.985, np.hypot(x, y) / R))


def grade(x, y, e=0.6):
    return np.hypot((smooth_h(x + e, y) - smooth_h(x - e, y)) / (2 * e), (smooth_h(x, y + e) - smooth_h(x, y - e)) / (2 * e))


def wobble(x, y):
    xn, yn = x / R, y / R
    return 0.5 * np.sin(9.1 * xn + 2.0 * yn + 0.7) + 0.35 * np.sin(-4.3 * xn + 11.7 * yn + 2.1) + 0.25 * np.cos(17.0 * xn - 13.0 * yn)


def forestness(x, y, h, g):
    """Above 0 the forest: over the crest and on the steepest ground."""
    return np.maximum((g - 1.25) / 0.35, (h - 74.0) / 4.5) + 0.45 * wobble(x, y)


def stepped(h, g, rise):
    """Level at each step, the terrace wall rising at its back, leaning WALL metres over its height."""
    n = np.floor(h / rise)
    tw = np.clip(WALL * g / rise, 0.05, 0.5)
    u = np.clip((h / rise - n - 1.0 + tw) / tw, 0.0, 1.0)
    return (n + u * u * (3.0 - 2.0 * u)) * rise


# the fields: each terrace parted where jittered nineteen-metre cells meet, a bund along each parting
CELL, NC = 19.0, 13
_jit = np.random.default_rng(23).uniform(0.12, 0.88, (2, 2 * NC, 2 * NC))
SITE_X = (np.arange(-NC, NC)[:, None] + _jit[0]) * CELL
SITE_Y = (np.arange(-NC, NC)[None, :] + _jit[1]) * CELL
KIND_SHARES = ((0, 0.36), (1, 0.56), (2, 0.71), (3, 0.92), (4, 1.0))      # silver, blue, muddy, young rice, seed bed


def fields(x, y):
    """The nearest site's cell and how far the point is from the parting with the next."""
    i0, j0 = np.floor(x / CELL).astype(int), np.floor(y / CELL).astype(int)
    d1, d2 = np.full(x.shape, 1e9), np.full(x.shape, 1e9)
    bi, bj = np.zeros(x.shape, dtype=np.int64), np.zeros(x.shape, dtype=np.int64)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = np.clip(i0 + di, -NC, NC - 1), np.clip(j0 + dj, -NC, NC - 1)
            d = np.hypot(x - SITE_X[i + NC, j + NC], y - SITE_Y[i + NC, j + NC])
            first = d < d1
            d2 = np.where(first, d1, np.minimum(d2, d))
            bi, bj = np.where(first, i, bi), np.where(first, j, bj)
            d1 = np.where(first, d, d1)
    return bi, bj, 0.5 * (d2 - d1)


PATHS = [[(0.05, -0.99), (0.11, -0.72), (0.06, -0.47), (0.14, -0.22), (0.17, 0.02), (0.19, 0.10)],
         [(0.05, 0.16), (-0.18, 0.20), (-0.40, 0.17), (-0.47, 0.17)]]


def path_d(x, y):
    d = np.full(np.shape(x), 1e9)
    for line in PATHS:
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            ax, ay, bx, by = ax * R, ay * R, bx * R, by * R
            dx, dy = bx - ax, by - ay
            t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
            d = np.minimum(d, np.hypot(x - ax - t * dx, y - ay - t * dy))
    return d


def surface(x, y):
    """The ground's height (metres) and what it is, at points x, y (metres, arrays)."""
    h = smooth_h(x, y)
    g = grade(x, y)
    F = forestness(x, y, h, g)
    inV = village_w(x, y) > 0.5
    z = h + (1.0 - sstep(0.0, 0.3, F)) * (np.where(inV, stepped(h, g, RISE_V), stepped(h, g, RISE)) - h)
    paddy = ~inV & (F <= 0.0)
    n = np.floor(h / RISE)
    f = h / RISE - n
    tw = np.clip(WALL * g / RISE, 0.05, 0.5)
    bi, bj, edge = fields(x, y)
    lip = paddy & (f < np.clip(LIP * g / RISE, 0.04, 0.35)) & (h > 1.5)
    cross = paddy & (f < 1.0 - tw) & (edge < 0.55) & (h > 1.5)
    r = np.hypot(x, y) / R
    z = z + np.where(lip | cross, BUND_H, 0.0) * (1.0 - sstep(0.95, 0.975, r))
    v = ((n.astype(np.int64) * 73856093) ^ (bi * 19349663) ^ (bj * 83492791)) % 1000 / 1000.0
    kind = np.select([v < top for _, top in KIND_SHARES], [k for k, _ in KIND_SHARES])
    kind = np.where((n < 1) | (r > 0.955), 3, kind)                  # the valley's floor and the rim's edge one green
    info = dict(F=F, inV=inV, riser=paddy & (f > 1.0 - tw), bund=lip | cross, kind=kind, path=path_d(x, y) < 1.3)
    return z, info


def ground_at(x, y):
    return float(surface(np.array([x]), np.array([y]))[0][0])


# ------------------------------------------------------------------ the ground and the rim one piece, worked out over ground_tile's grid at once
TR, TS = 420, 2100
_rad = RIN * np.arange(1, TR + 1) / TR
_ang = 2 * np.pi * np.arange(TS) / TS
_vx, _vy = _rad[:, None] * np.cos(_ang), _rad[:, None] * np.sin(_ang)
VH = (surface(_vx.ravel() / S, _vy.ravel() / S)[0] * S).reshape(TR, TS)
H_MID = ground_at(0.0, 0.0) * S
_v = np.stack([_vx, _vy, VH], axis=-1)
_n = np.roll(_v, -1, axis=1)
_c0 = np.array([0.0, 0.0, H_MID])
_centres = np.concatenate([((_c0 + _v[0] + _n[0]) / 3)[None], (_v[:-1] + _v[1:] + _n[1:] + _n[:-1]) / 4])
_normals = np.concatenate([np.cross(_v[0] - _c0, _n[0] - _c0)[None], np.cross(_n[1:] - _v[:-1], _n[:-1] - _v[1:])])
_nzs = np.abs(_normals[..., 2]) / np.linalg.norm(_normals, axis=-1)
_info = surface(_centres[..., 0].ravel() / S, _centres[..., 1].ravel() / S)[1]
_steep = _nzs.ravel() < 0.72
# 0-4 the paddies' kinds, 5 terrace walls, 6 bunds, 7 forest floor, 8 yards, 9 the village's stone walls, 10 the path
FACE_MAT = np.select([_info['F'] > 0.0, _info['path'], _info['inV'] & _steep, _info['inV'], _steep | _info['riser'], _info['bund']],
                     [7, 10, 9, 8, 5, 6], default=_info['kind']).reshape(TR, TS)


def _polar(x, y):
    return math.hypot(x, y) * TR / RIN, (math.atan2(y, x) % (2 * math.pi)) * TS / (2 * math.pi)


def tile_height(x, y):
    r, a = _polar(x, y)
    return H_MID if r < 0.5 else float(VH[int(round(r)) - 1, int(round(a)) % TS])


def tile_pick(z, nz, x, y):
    r, a = _polar(x, y)
    return int(FACE_MAT[min(int(r), TR - 1), int(a) % TS])


ground_tile(tile_height, [M['hnSilver'], M['hnBlue'], M['hnMud'], M['hnYoung'], M['hnSeed'], M['hnRiser'], M['hnBund'],
                          M['hnForest'], M['hnYard'], M['hnStone'], M['hnPath']], tile_pick, rings=TR, segs=TS)


# ------------------------------------------------------------------ the mushroom houses
def rounded(hu, hv, rc, per=4):
    """A rounded rectangle's points (u, v) about its middle, `per` to each corner."""
    rc = min(rc, hu, hv)
    pts = []
    for cu, cv, a0 in ((hu - rc, hv - rc, 0.0), (-hu + rc, hv - rc, 0.5 * math.pi), (-hu + rc, -hv + rc, math.pi), (hu - rc, -hv + rc, 1.5 * math.pi)):
        for k in range(per):
            a = a0 + 0.5 * math.pi * k / (per - 1)
            pts.append((cu + rc * math.cos(a), cv + rc * math.sin(a)))
    return pts


def house(cx, cy, a, w, d, wh, wing):
    """A Hani mushroom house about (cx, cy), its front (-v) turned by a: the stone platform, the rammed-earth
    walls, the tall rounded thatched roof, a flat-roofed wing on one side."""
    c, s = math.cos(a), math.sin(a)

    def W(u, v):
        return (cx + c * u - s * v, cy + s * u + c * v)

    ext = wing * (w / 2 + 3.8)                                 # the wing's far side (0: no wing)
    ua, ub = min(-w / 2, ext) - 0.6, max(w / 2, ext) + 0.6
    corners = [W(u, v) for u in (ua, ub) for v in (-d / 2 - 0.6, d / 2 + 0.6)]
    zs = [ground_at(x, y) for x, y in corners] + [ground_at(cx, cy)]
    zp = max(zs) + 0.35
    K.solid('hnStone', [W(ua, -d / 2 - 0.6), W(ub, -d / 2 - 0.6), W(ub, d / 2 + 0.6), W(ua, d / 2 + 0.6)], min(zs) - 0.8, zp)
    K.turned_box('hnWall', cx, cy, w, d, zp - 0.05, zp + wh, a)
    nx, ny = s, -c                                             # the front's outward normal (-v)
    fx, fy = W(0.0, -d / 2)
    K.opening('hnShade', fx, fy, zp, 1.1, 2.0, nx, ny, 'rect', 0.3)
    for u in (-w / 2 + 1.2, w / 2 - 1.2):
        x, y = W(u, -d / 2)
        K.opening('hnShade', x, y, zp + 2.7, 0.55, 0.55, nx, ny, 'rect', 0.3)
    if wing:
        wu = wing * (w / 2 + 1.85)
        wx, wy = W(wu, -0.6)
        K.turned_box('hnWall', wx, wy, 3.8, d - 1.2, zp - 0.05, zp + 3.0, a)
        K.turned_box('hnEarthRoof', wx, wy, 4.0, d - 1.0, zp + 2.98, zp + 3.25, a)
        for k in (-1, 1):                                      # its parapet
            px, py = W(wu, -0.6 + k * (d / 2 - 0.55))
            K.turned_box('hnWall', px, py, 4.0, 0.25, zp + 3.24, zp + 3.6, a)
        ox, oy = W(wu, -0.6 - (d - 1.2) / 2)
        K.opening('hnShade', ox, oy, zp, 0.9, 1.8, nx, ny, 'rect', 0.3)
    # the roof: rounded loops from the eave's underside up to the short ridge
    ze = zp + wh - 0.4
    prof = [(ze - 0.35, w / 2 + 0.75, d / 2 + 0.75, 0.9), (ze, w / 2 + 1.35, d / 2 + 1.35, 1.3), (ze + 0.9, w / 2 + 1.1, d / 2 + 1.1, 1.6),
            (ze + 2.6, w / 2 + 0.15, d / 2 + 0.15, 1.7), (ze + 4.1, 0.3 * w + 0.4, 1.25, 1.0), (ze + 4.9, 0.22 * w, 0.28, 0.27)]
    bm = K.bm('hnThatch')
    loops = [[bm.verts.new(PL.p(*W(u, v), z)) for u, v in rounded(hu, hv, rc)] for z, hu, hv, rc in prof]
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    for la, lb in zip(loops, loops[1:]):
        m = len(la)
        for k in range(m):
            bm.faces.new((la[k], la[(k + 1) % m], lb[(k + 1) % m], lb[k]))


def facing(x, y):
    """The angle that turns a house's front down the slope."""
    e = 1.0
    gx = float(smooth_h(np.array(x + e), np.array(y)) - smooth_h(np.array(x - e), np.array(y)))
    gy = float(smooth_h(np.array(x), np.array(y + e)) - smooth_h(np.array(x), np.array(y - e)))
    return math.atan2(gy, gx) - 0.5 * math.pi


HOUSES = []
for (cx, cy, ax, ay), want, gap in zip(VILLAGES, (26, 9), (11.0, 11.0)):
    tries = 0
    while sum(1 for hx, hy, _ in HOUSES if math.hypot((hx / R - cx) / ax, (hy / R - cy) / ay) < 1.0) < want and tries < 4000:
        tries += 1
        x, y = (cx + ax * (2 * rng.random() - 1) * 0.85) * R, (cy + ay * (2 * rng.random() - 1) * 0.85) * R
        if math.hypot((x / R - cx) / ax, (y / R - cy) / ay) > 0.82 or math.hypot(x, y) > 0.92 * R:
            continue
        if any(math.hypot(x - hx, y - hy) < gap for hx, hy, _ in HOUSES):
            continue
        if path_d(np.array(x), np.array(y)) < 5.0:
            continue
        HOUSES.append((x, y, facing(x, y) + rng.uniform(-0.15, 0.15)))
for x, y, a in HOUSES:
    house(x, y, a, rng.uniform(6.4, 7.6), rng.uniform(5.8, 6.8), rng.uniform(4.2, 5.0), rng.choice((0, 0, -1, 1)))
K.build({'hnStone': M['hnStone'], 'hnWall': M['hnWall'], 'hnShade': M['hnShade'], 'hnEarthRoof': M['hnEarthRoof'], 'hnThatch': M['hnThatch']}, name='hani')

# ------------------------------------------------------------------ the forest over the crest and down its steep flanks, a few trees round the villages
blobs = {'hnLeafA': [], 'hnLeafB': [], 'hnLeafC': []}
roles = list(blobs)
STEP = 5.6
for i in range(int(-R / STEP), int(R / STEP) + 1):
    for j in range(int(-R / STEP), int(R / STEP) + 1):
        x, y = (i + rng.uniform(-0.4, 0.4)) * STEP, (j + rng.uniform(-0.4, 0.4)) * STEP
        cr = rng.uniform(3.6, 5.4)
        if math.hypot(x, y) > 0.965 * R - cr:
            continue
        hx, hy = np.array([x]), np.array([y])
        h = smooth_h(hx, hy)
        if float(forestness(hx, hy, h, grade(hx, hy))[0]) < 0.12:
            continue
        z = float(h[0]) + 0.5 * cr
        role = roles[rng.randrange(3)]
        blobs[role].append((PL.p(x, y, z + cr * 0.35), cr * S, 0.85))
        for _ in range(2):
            a = rng.uniform(0, 2 * math.pi)
            blobs[roles[rng.randrange(3)]].append((PL.p(x + 0.5 * cr * math.cos(a), y + 0.5 * cr * math.sin(a), z + cr * 0.75), 0.6 * cr * S, 0.85))
for role, bl in blobs.items():
    blob_cloud('hani' + role, M[role], bl)
n_trees = 0
for _ in range(600):
    if n_trees >= 16:
        break
    cx, cy, ax, ay = VILLAGES[0] if rng.random() < 0.7 else VILLAGES[1]
    a = rng.uniform(0, 2 * math.pi)
    x, y = (cx + ax * 0.92 * math.cos(a)) * R, (cy + ay * 0.92 * math.sin(a)) * R
    if any(math.hypot(x - hx, y - hy) < 8.0 for hx, hy, _ in HOUSES) or math.hypot(x, y) > 0.9 * R:
        continue
    z = ground_at(x, y)
    tree(f'haniTree{n_trees}', x * S, y * S, rng.uniform(9.0, 12.0) * S, rng.uniform(3.2, 4.2) * S, mat=rng.choice(roles), z=G + z * S)
    n_trees += 1

# turn it all so the mountainside faces the camera
TURN = Matrix.Rotation(math.radians(-24), 4, 'Z')
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        ob.matrix_world = TURN @ ob.matrix_world
render('honghe-hani-rice-terraces')

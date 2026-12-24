# The Hanging Houses of Cuenca in the high-quality look (hq.py), laid out in metres (the cliff drawn
# lower than it stands, and the bridge's spans shorter) and seen from the Huécar gorge: the limestone
# cliff rising in its ochre and grey beds, ledge over ledge, with scrub in its cracks, and on its brink
# the hanging houses, whitewashed, their dark wooden balconies on two and three floors jutting out over
# the drop on their beams, under the deep tiled eaves, the walls running down into the rock; the old
# town's houses along the edge either side and behind, in their colours under red tiled roofs; the San
# Pablo bridge crossing the gorge to the right, its red iron lattice on tall stone piers; below, the
# gorge's floor with the little river, its path, poplars and trees, and people on the bridge.
# Run: blender -b --factory-startup -P cuenca-hanging-houses.py -- cuenca-hanging-houses-1024.png 1024 cuenca-hanging-houses.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1478)
S = 0.028
TURN = math.radians(4.0)
ZT = 22.0                      # the clifftop above the gorge's floor
R_EDGE = PLINTH_R - 0.05
RM = R_EDGE / S

M['cliff'] = cavity(layered('cuencaLimestone', ['#d4b27e', '#9d8f78', '#e0c696', '#ab8856', '#c7bda6', '#b9965f'], scale=9.0, distortion=1.4, rough=0.9, bump=0.6, bump_scale=60), 0.03, 0.4)
M['street'] = masonry('cuencaStreet', '#b9ad98', '#958a76', scale=1.0 / (0.9 * S), rough=0.9, vary='#ab9f8a')
M['river'] = material('huecar', '#4f8079', 0.15, vary='#5a8d84', vary_scale=4, bump=0.05, bump_scale=40, coat=0.4)
M['path'] = material('gorgePath', '#cdb994', 0.95, vary='#c0ab85', vary_scale=10)
M['colgada'] = cavity(material('colgadaWhite', '#f1ece2', 0.85, vary='#ddd5c5', vary_scale=7, bump=0.12, bump_scale=300), 0.015, 0.5)
M['colgadaOchre'] = cavity(material('colgadaOchre', '#e2c48a', 0.85, vary='#cfb077', vary_scale=7, bump=0.12, bump_scale=300), 0.015, 0.5)
M['balcony'] = material('colgadaBalcony', '#4b2f1f', 0.62, vary='#3b2416', vary_scale=50, bump=0.2, bump_scale=500)
M['tile'] = banded(material('cuencaTile', '#b65f3c', 0.7, vary='#a35233', vary_scale=12, bump=0.1, bump_scale=200), 'Y', 1.0 / (0.25 * S), strength=0.45)
M['bridgeIron'] = material('sanPabloIron', '#9a3f2a', 0.5, vary='#843526', vary_scale=40, metallic=0.4)
M['pier'] = cavity(ashlar('sanPabloPier', '#bba886', '#968665', '#b09b78', 1.1, 0.55, S, rough=0.88), 0.02, 0.45)
M['frame'] = material('cuencaFrame', '#3b2a20', 0.6)
HOUSE = [cavity(material(f'cuencaHouse{k}', c, 0.85, vary=v, vary_scale=8, bump=0.1, bump_scale=300), 0.015, 0.5)
         for k, (c, v) in enumerate((('#efe6d2', '#dbcfb6'), ('#e9cf8f', '#d6ba78'), ('#e7d9b8', '#d1c29c'), ('#c9d6dc', '#b4c3ca'), ('#e8b98c', '#d4a574'), ('#f1e8d8', '#ddd2bd')))]


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def member(bm, p0, p1, t):
    p0, p1 = P(*p0), P(*p1)
    d = p1 - p0
    if d.length < 1e-6:
        return
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((t * S, t * S, d.length, 1)))


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the cliff: beds of limestone of uneven thickness, each with its own ragged edge
HX0, HX1 = -24.5, 10.5         # the hanging houses along the brink
BX = 25.0                      # the bridge's line
BEDS = [0.0]
while BEDS[-1] < ZT - 0.5:
    BEDS.append(min(ZT, BEDS[-1] + rng.uniform(1.4, 3.2)))
BEDS[-1] = ZT
ZB = min(BEDS, key=lambda b: abs(b - (ZT - 8.0)))         # where the houses' walls stand on the rock
KNOTS = [[rng.uniform(-1.6, 1.6) for _ in range(90)] for _ in BEDS]


def brink(x, i):
    """The cliff's face (y) at x in bed i."""
    z = (BEDS[i] + BEDS[min(i + 1, len(BEDS) - 1)]) / 2
    u = (x + 90.0) / 2.2
    j = int(u)
    f = u - j
    y = 3.0 + 1.6 * math.sin(x / 9.0 + 0.4) + 0.8 * math.sin(x / 4.1 + 1.7)
    y += KNOTS[i][j] * (1 - f) + KNOTS[i][j + 1] * f
    if z < 5.0:                                           # the scree at the foot
        y -= (5.0 - z) * 1.1
    if HX0 - 2.0 < x < HX1 + 2.0:
        jag = KNOTS[i][j] * (1 - f) + KNOTS[i][j + 1] * f
        y = min(y, -0.2 - 0.12 * (ZB - z) + 0.7 * jag) if z < ZB else max(y, 1.6)   # the rock juts under the houses, and is set back where their walls stand on it
    if BX - 4.0 < x < BX + 4.0 and z > ZT - 4.0:
        y = min(y, -0.6)                                  # the bridge's landing
    return y


# The rock comes down inside the rim (23 Dec 2026, the user's rule: no cliff sheared off at the base's edge): each bed is
# set back from the one under it round the town's sides and back, its edge ragged, so the cliff steps down to the grass
# a little way in from the rim, which stays grass all round behind the gorge.
RB0, STEP = 50.0, 0.33         # the lowest bed's edge (metres from the middle), the set-back per metre of height


def bed_r(i, a):
    """How far out bed i reaches at bearing a, in metres: less the higher it lies, ragged."""
    return RB0 - STEP * BEDS[i] - 0.8 * (1.0 + 0.6 * math.sin(7.0 * a + 1.9 * i) + 0.4 * math.sin(17.0 * a + 0.7 * i))


def bed_outline(poly, i, inset=0.0):
    """A bed's outline (tile units) cut to its reach round the sides and back."""
    top = RB0 - STEP * BEDS[i] - inset
    out = []
    for x, y in clip_to_plinth(poly, margin=PLINTH_R - top * S):
        r = math.hypot(x, y)
        if abs(r - top * S) < 1e-5:                      # on the cut circle: drawn in to the bed's ragged edge
            k = (bed_r(i, math.atan2(y, x)) - inset) * S / r
            x, y = x * k, y * k
        out.append((x, y))
    return out


for i in range(len(BEDS) - 1):
    z0, z1 = BEDS[i] - 0.05, BEDS[i + 1]
    xs = [-80.0 + 1.5 * k for k in range(107)]
    poly = [(x * S, brink(x, i) * S) for x in xs] + [(xs[-1] * S, 3.0), (xs[0] * S, 3.0)]
    slab(f'cliff{i}', M['cliff'], bed_outline(poly, i), G + z0 * S, G + z1 * S, margin=0.0015, ground=False)
TOPI = len(BEDS) - 2
TOWN_R = RB0 - STEP * BEDS[TOPI] - 1.6 - 0.3 - 0.6    # the town's houses stay this far in (metres), on the clifftop


def top_brink(x):
    return brink(x, TOPI)


xs = [-80.0 + 1.5 * k for k in range(107)]
slab('clifftop', M['street'], bed_outline([(x * S, (top_brink(x) + 0.3) * S) for x in xs] + [(xs[-1] * S, 3.0), (xs[0] * S, 3.0)], TOPI, inset=0.3),
     G + ZT * S - 0.0005, G + (ZT + 0.2) * S, margin=0.0035, ground=False)
SCRUB = []                                                # scrub in the cracks and on the ledges
for k in range(160):
    x = rng.uniform(-70.0, 70.0)
    i = rng.randrange(0, len(BEDS) - 2)
    if HX0 - 2.0 < x < HX1 + 2.0 and BEDS[i] > ZB - 3.0:
        continue
    if abs(x - BX) < 4.0:
        continue
    y = brink(x, i)
    y2 = brink(x, i + 1)
    if y2 - y < 0.8:
        continue
    if math.hypot(x, y) * S > R_EDGE - 0.04 or math.hypot(x, y + 0.5) > bed_r(i, math.atan2(y + 0.5, x)) - 1.0:
        continue
    c = P(x, y + 0.5, BEDS[i + 1])
    SCRUB.append(((c.x, c.y, c.z), rng.uniform(0.7, 1.4) * S, 0.7))
blob_cloud('scrub', M['leafDark'], SCRUB)

# ------------------------------------------------------------------ the gorge's floor: the river, its path, poplars and trees
def river_y(x):
    return -21.0 + 4.0 * math.sin(x / 17.0) + 1.6 * math.sin(x / 6.0)


xs = [-80.0 + 2.0 * k for k in range(81)]
slab('river', M['river'], [(x * S, (river_y(x) - 2.4) * S) for x in xs] + [(x * S, (river_y(x) + 2.4) * S) for x in reversed(xs)], G - 0.002, G + 0.12 * S, margin=0.0035)
slab('gorgePath', M['path'], [(x * S, (river_y(x) + 5.5) * S) for x in xs] + [(x * S, (river_y(x) + 7.5) * S) for x in reversed(xs)], G - 0.002, G + 0.1 * S, margin=0.006)
TREES, POP = [], bmesh.new()
for k in range(60):
    x, y = rng.uniform(-60.0, 60.0), rng.uniform(-50.0, -3.0)
    if math.hypot(x, y) * S > R_EDGE - 0.08:
        continue
    yr = river_y(x)
    if abs(y - yr) < 3.4 or yr + 4.8 < y < yr + 8.2:
        continue
    if y > min(brink(x, 0), brink(x, 1)) - 2.5:
        continue
    if abs(x - BX) < 4.0:
        continue
    c = P(x, y, 0)
    if rng.random() < 0.4:                                # poplars, tall and slim
        h = rng.uniform(11.0, 15.0)
        r = h * 0.17
        bmesh.ops.create_cone(POP, cap_ends=True, segments=10, radius1=0.25 * S, radius2=0.15 * S, depth=2.0 * S, matrix=Matrix.Translation(P(x, y, 1.0)))
        for zf, rf in ((0.25, 0.7), (0.45, 1.0), (0.65, 0.9), (0.82, 0.6), (0.95, 0.3)):
            TREES.append(((c.x, c.y, G + h * zf * S), r * rf * S, 1.25))
    else:
        r = rng.uniform(2.4, 3.6)
        cylinder(f'tree{k}Trunk', M['trunk'], 0.3 * S, 3.0 * S, (c.x, c.y, G), segs=8)
        TREES.append(((c.x, c.y, G + (3.0 + r * 0.8) * S), r * S, 0.9))
        TREES.append(((c.x + r * 0.5 * S, c.y - r * 0.3 * S, G + (2.6 + r * 0.6) * S), r * 0.7 * S, 0.9))
finish('poplarTrunks', POP, M['trunk'], smooth_all=True)
blob_cloud('gorgeTrees', M['leaf'], [t for i, t in enumerate(TREES) if i % 3 != 0])
blob_cloud('gorgeTreesDark', M['leafDark'], [t for i, t in enumerate(TREES) if i % 3 == 0])

# ------------------------------------------------------------------ the hanging houses on the brink, their balconies over the drop
HOUSES = [(-24.5, -15.8, ZT + 13.0, 3, 'colgada'), (-15.3, -6.6, ZT + 14.2, 3, 'colgada'), (-6.1, 2.0, ZT + 10.6, 2, 'colgadaOchre'), (2.5, 10.5, ZT + 12.0, 2, 'colgada')]
BAL, POST, BEAM, GL, SMALL = bmesh.new(), bmesh.new(), bmesh.new(), [], []
HF, HD = 0.0, 11.0             # the houses' front, and their depth
for k, (x0, x1, top, nb, mat) in enumerate(HOUSES):
    block(f'colgada{k}', M[mat], x0, x1, HF, HF + HD, ZB - 0.1, top)
    gable_roof(f'colgadaRoof{k}', M['tile'], x0 * S, x1 * S, (HF - 1.4) * S, (HF + HD) * S, G + top * S, 3.0 * S, over=0.5 * S, along='x')
    block(f'colgadaEave{k}', M['balcony'], x0 - 0.5, x1 + 0.5, HF - 2.2, HF - 1.7, top - 0.25, top + 0.05)
    for j in range(nb):                                   # the balconies, one over another, under the eaves
        z = top - 3.1 * (j + 1) + 0.2
        w = x1 - x0 - 0.4
        xm = (x0 + x1) / 2
        cube(BAL, xm, HF - 0.95, z, w, 1.9, 0.32)
        cube(BAL, xm, HF - 1.85, z + 1.1, w, 0.16, 0.16)
        cube(BAL, xm, HF - 1.85, z + 0.32, w, 0.14, 0.14)
        n = int(w / 0.36)
        for i in range(n + 1):
            cube(POST, x0 + 0.2 + w * i / n, HF - 1.85, z + 0.72, 0.08, 0.08, 0.78)
        for xx in (x0 + 0.3, x1 - 0.3, xm - w / 6, xm + w / 6):
            cube(BAL, xx, HF - 1.85, z + 1.55, 0.2, 0.2, 2.8 - 0.3)
        for i in range(int(w / 0.75) + 1):                 # the floor beams' ends, and the struts under them
            xx = x0 + 0.2 + w * i / int(w / 0.75)
            cube(BEAM, xx, HF - 1.0, z - 0.32, 0.22, 2.0, 0.3)
        for xx in (x0 + 0.6, xm, x1 - 0.6):
            member(BEAM, (xx, HF, z - 1.6), (xx, HF - 1.7, z - 0.3), 0.22)
        for i in range(3):
            xx = x0 + (x1 - x0) * (i + 0.5) / 3
            c = P(xx, HF - 0.03, 0)
            GL.append((c.x, c.y, G + (z + 0.25) * S, 1.2 * S, 2.3 * S, (0, -1), 'rect'))
    zl = top - 3.1 * nb - 1.0
    for zz in (zl - 2.6, zl - 5.4):                       # the small windows in the walls running down to the rock
        if zz < ZB + 0.8:
            continue
        for i in range(2):
            xx = x0 + (x1 - x0) * (i + 0.5) / 2 + rng.uniform(-0.6, 0.6)
            c = P(xx, HF - 0.03, 0)
            SMALL.append((c.x, c.y, G + zz * S, 0.9 * S, 1.3 * S, (0, -1), 'rect'))
    c = P(x0 - 0.03, HF + HD / 2, 0)
    if k == 0:
        for zz in (ZT + 1.0, ZT + 4.0, ZT + 7.0):
            SMALL.append((c.x, c.y, G + zz * S, 0.9 * S, 1.3 * S, (-1, 0), 'rect'))
finish('colgadaBalconies', BAL, M['balcony'], smooth_sides=False)
finish('colgadaBalusters', POST, M['balcony'], smooth_sides=False)
finish('colgadaBeams', BEAM, M['balcony'], smooth_sides=False)
glazed('colgadaDoors', GL, M['frame'], glass=M['shadow'], depth=0.2 * S, bars=True)
glazed('colgadaWindows', SMALL, M['frame'], glass=M['shadow'], depth=0.2 * S, bars=True)

# ------------------------------------------------------------------ the old town along the edge and behind it
TAKEN = [(HX0 - 0.6, HX1 + 0.6, -10.0, HD + 1.0), (BX - 3.5, BX + 3.5, -10.0, 6.0)]
WIN = []
k = 0
for gy in range(0, 6):
    for gx in range(-9, 9):
        x0 = gx * 8.4 + rng.uniform(-0.5, 0.5) + (gy % 2) * 3.0
        x1 = x0 + rng.uniform(6.6, 7.8)
        if gy == 0:
            if not (x1 < HX0 - 0.6 or x0 > HX1 + 0.6):
                continue
            y0 = max(top_brink(x) for x in (x0, x1, (x0 + x1) / 2)) + 0.8
        else:
            y0 = HD + 2.5 + (gy - 1) * 9.6 + rng.uniform(-0.5, 0.5)
        y1 = y0 + rng.uniform(7.6, 8.8)
        if max(math.hypot(xx, yy) for xx in (x0, x1) for yy in (y0, y1)) > TOWN_R:
            continue
        if any(x0 < b and a < x1 and y0 < d and c < y1 for a, b, c, d in TAKEN):
            continue
        TAKEN.append((x0 - 0.5, x1 + 0.5, y0 - 0.5, y1 + 0.5))
        h = rng.choice((7.0, 8.0, 9.0)) + (1.0 if gy > 2 else 0.0)
        mat = HOUSE[rng.randrange(len(HOUSE))]
        z0 = ZT - (5.0 if gy == 0 else 0.4)
        block(f'house{k}', mat, x0, x1, y0, y1, z0, ZT + h)
        gable_roof(f'houseRoof{k}', M['tile'], x0 * S, x1 * S, y0 * S, y1 * S, G + (ZT + h) * S, 2.5 * S, over=0.4 * S, along='x')
        floors = int((h + (5.0 if gy == 0 else 0.0) - 1.6) / 3.0)
        for f in range(floors):
            zz = z0 + 1.2 + 3.0 * f
            if zz > ZT + h - 2.2:
                continue
            nw = max(1, int((x1 - x0) / 2.6))
            for i in range(nw):
                xx = x0 + (x1 - x0) * (i + 0.5) / nw
                c = P(xx, y0 - 0.03, 0)
                WIN.append((c.x, c.y, G + zz * S, 0.95 * S, 1.6 * S, (0, -1), 'rect'))
            c = P(x0 - 0.03, (y0 + y1) / 2, 0)
            WIN.append((c.x, c.y, G + zz * S, 0.95 * S, 1.6 * S, (-1, 0), 'rect'))
        k += 1
glazed('townWindows', WIN, M['frame'], glass=M['shadow'], depth=0.15 * S, bars=True)

# ------------------------------------------------------------------ the San Pablo bridge: a red iron lattice on tall stone piers, out to the base's edge
DZ = ZT - 1.0                  # the deck
BY0 = top_brink(BX) - 0.4
BY1 = -math.sqrt(RM ** 2 - (BX + 2.2) ** 2) + 0.6
PIERS = (-13.0, -27.0, BY1 + 2.6)
for k, py in enumerate(PIERS):
    base_w, top_w = 5.6, 3.4
    bm = bmesh.new()
    bot = [(-base_w / 2, -base_w * 0.6), (base_w / 2, -base_w * 0.6), (base_w / 2, base_w * 0.6), (-base_w / 2, base_w * 0.6)]
    topq = [(-top_w / 2, -top_w * 0.55), (top_w / 2, -top_w * 0.55), (top_w / 2, top_w * 0.55), (-top_w / 2, top_w * 0.55)]
    if k == 2:
        bot = [(x, max(y, -1.8)) for x, y in bot]
        topq = [(x, max(y, -1.6)) for x, y in topq]
    add_prism(bm, [bm.verts.new(P(BX + x, py + y, -0.3)) for x, y in bot], [bm.verts.new(P(BX + x, py + y, DZ - 2.3)) for x, y in topq])
    finish(f'pier{k}', bm, M['pier'], smooth_sides=False)
    block(f'pierCap{k}', M['pier'], BX - top_w / 2 - 0.35, BX + top_w / 2 + 0.35, py - (1.6 if k == 2 else top_w * 0.55) - 0.35, py + top_w * 0.55 + 0.35, DZ - 2.3, DZ - 1.8)
FOOT = []                                                 # rocks round the piers' feet
for py in PIERS:
    for j in range(5):
        c = P(BX + rng.uniform(-3.6, 3.6), py + rng.uniform(-2.4, 2.4), 0.2)
        if math.hypot(c.x, c.y) < R_EDGE - 0.06:
            FOOT.append(((c.x, c.y, c.z), rng.uniform(0.8, 1.5) * S, 0.6))
blob_cloud('pierRocks', M['cliff'], FOOT)
IRON = bmesh.new()
W = 3.2
for sx in (-1, 1):
    x = BX + sx * W / 2
    member(IRON, (x, BY0, DZ + 2.4), (x, BY1, DZ + 2.4), 0.35)          # the top and bottom chords
    member(IRON, (x, BY0, DZ - 1.8), (x, BY1, DZ - 1.8), 0.45)
    n = int((BY0 - BY1) / 2.2)
    for i in range(n + 1):
        y = BY0 - (BY0 - BY1) * i / n
        member(IRON, (x, y, DZ - 1.8), (x, y, DZ + 2.4), 0.24)
        if i < n:
            y2 = BY0 - (BY0 - BY1) * (i + 1) / n
            member(IRON, (x, y, DZ - 1.8), (x, y2, DZ + 2.4), 0.15)
            member(IRON, (x, y, DZ + 2.4), (x, y2, DZ - 1.8), 0.15)
    member(IRON, (x, BY0, DZ + 1.1), (x, BY1, DZ + 1.1), 0.12)
for i in range(int((BY0 - BY1) / 4.4) + 1):
    y = BY0 - 4.4 * i
    member(IRON, (BX - W / 2, y, DZ - 1.8), (BX + W / 2, y, DZ - 1.8), 0.3)
finish('bridgeIron', IRON, M['bridgeIron'], smooth_sides=False)
block('bridgeDeck', M['balcony'], BX - W / 2 + 0.2, BX + W / 2 - 0.2, BY1, BY0, DZ - 0.15, DZ + 0.1)
for k in range(4):
    y = BY0 - (BY0 - BY1) * (k + 0.5) / 4
    c = P(BX + rng.uniform(-0.7, 0.7), y, DZ + 0.1)
    person(f'bridgePerson{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[k % 5], z=c.z, scale=0.62)
for k in range(5):
    x = rng.uniform(-40.0, 10.0)
    y = river_y(x) + 6.5
    if math.hypot(x, y) * S < R_EDGE - 0.06:
        c = P(x, y, 0.1)
        person(f'pathPerson{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[k % 5], z=c.z, scale=0.62)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('cuenca-hanging-houses')

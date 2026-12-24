# The Alto Douro Wine Region in the high-quality look (hq.py, parts.py, scenery.py): the Douro winding
# through its steep valley, the hills above it terraced from the river to the crest, each terrace held up by
# its dry-stone wall of grey schist, two rows of vines on its bench of brown schist soil, olive trees along
# some of the walls, scrub and cork oaks on the crests, woods in the ravine; on the north bank the road and
# the Douro railway along the river wall; a quinta on its levelled terrace half-way up: the white manor with
# its granite trim, green shutters and hipped roof of terracotta tiles, its chapel with the bell-cote and the
# cross, the long armazém behind, the palm and the cypresses; on the river a rabelo under its square sail,
# laden with port casks, and a white cruise boat; a gentler terraced slope on the near bank with its road.
# The ground is one piece with the base (ground_tile): the river runs out over the edge, the hills come down
# inside it. Turned so the terraces face the camera.
# Run: blender -b --factory-startup -P alto-douro-wine-region.py -- alto-douro-wine-region-1024.png 1024 alto-douro-wine-region.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
import hq
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1756)


def nz(x, y, f, seed):
    return mnoise.noise(Vector((x * f, y * f, seed)))


M['adRiver'] = material('adRiver', '#2f5754', 0.25, vary='#365f5b', vary_scale=6, bump=0.04, bump_scale=80, coat=0.15)
M['adSoil'] = material('adSoil', '#a07b52', 0.95, vary='#946f49', vary_scale=40, bump=0.4, bump_scale=400)
M['adWall'] = cavity(material('adWall', '#7a7064', 0.9, vary='#6a6157', vary_scale=60, bump=0.8, bump_scale=600), 0.01, 0.5)
M['adScrub'] = material('adScrub', '#8e8a56', 0.95, vary='#7f7c4c', vary_scale=12, bump=0.4, bump_scale=350)
M['adGrass'] = material('adGrass', '#7f9049', 0.95, vary='#738443', vary_scale=10, bump=0.3, bump_scale=350)
M['adRoad'] = material('adRoad', '#5b5c5f', 0.85, vary='#525356', vary_scale=30)
M['adBallast'] = material('adBallast', '#8c857a', 0.95, vary='#7e776d', vary_scale=60, bump=0.5, bump_scale=700)
M['adQuay'] = cavity(material('adQuay', '#9b9385', 0.85, vary='#8c8477', vary_scale=40, bump=0.5, bump_scale=400), 0.01, 0.55)
M['adGravel'] = material('adGravel', '#cdbfa3', 0.95, vary='#c2b397', vary_scale=40, bump=0.3, bump_scale=600)
M['adRail'] = material('adRail', '#4a4844', 0.4, metallic=0.7)
VINES = [material(f'adVine{k}', c, 0.85, vary=v, vary_scale=60, bump=0.6, bump_scale=300)
         for k, (c, v) in enumerate((('#5d8a2c', '#527d27'), ('#6c9431', '#5f862c'), ('#7d9a36', '#708c30')))]
OLIVE = material('adOlive', '#7f8b5f', 0.85, vary='#717d55', vary_scale=60, bump=0.5, bump_scale=200)
M['adHull'] = material('adHull', '#4b3727', 0.7, vary='#3f2e21', vary_scale=40, bump=0.3, bump_scale=300)
M['adSail'] = material('adSail', '#efe8d6', 0.75, sss=0.05)
M['adSailBand'] = material('adSailBand', '#2f2b28', 0.7)
M['adCask'] = material('adCask', '#7b5434', 0.7, vary='#6a472b', vary_scale=40)
M['adCruise'] = material('adCruise', '#f2f2ee', 0.45)
M['adCruiseGlass'] = material('adCruiseGlass', '#2c3a48', 0.2, coat=0.4)
M['adCanopy'] = material('adCanopy', '#2f5f8f', 0.7)
PLS = 0.018               # the quinta's plan, tile units to the metre
QS = 1.0 / PLS
M['adWhite'] = material('adWhite', '#f3f1ea', 0.8, vary='#e8e5dc', vary_scale=1.0 / (3.0 * PLS), bump=0.08, bump_scale=1.0 / (0.4 * PLS))
M['adGranite'] = material('adGranite', '#8f8b84', 0.8, vary='#83807a', vary_scale=1.0 / (1.0 * PLS), bump=0.2, bump_scale=1.0 / (0.2 * PLS))
M['adRoof'] = cavity(banded(material('adRoof', '#b8633c', 0.75, vary='#a55633', vary_scale=1.0 / (2.0 * PLS), bump=0.3, bump_scale=1.0 / (0.3 * PLS)), 'Z',
                            0.314 / (0.3 * PLS), strength=0.35), 0.02, 0.55)
M['adShutter'] = material('adShutter', '#3e5b47', 0.6)
M['adGlass'] = material('adGlass', '#2f3d4f', 0.3)
M['adDoor'] = material('adDoor', '#5a3a24', 0.6)
M['adDark'] = material('adDark', '#2b2a29', 0.8)
M['adFruit'] = material('adFruit', '#e8892a', 0.6)

# ------------------------------------------------------------------ the plan (x across, y away from the camera, before the turn)
BANK, FBANK = 0.022, 0.018     # the road along each bank, above the river
TERRACE = 0.04                 # a terrace's rise
Q = (0.3, 0.14)                # the quinta's terrace
QA = math.radians(22)          # turned so its front and its left side show
QW, QD = 0.56, 0.4             # its size


def river_c(x):
    return -0.55 + 0.22 * math.sin(1.3 * x + 0.3) - 0.04 * x


def river_w(x):
    return 0.17 + 0.02 * math.sin(2.1 * x + 1.0)


def back_d(x, y):
    return y - river_c(x) - river_w(x)


def front_d(x, y):
    return river_c(x) - river_w(x) - y


def quinta_local(x, y):
    dx, dy = x - Q[0], y - Q[1]
    c, s = math.cos(QA), math.sin(QA)
    return c * dx + s * dy, -s * dx + c * dy


def quinta_in(x, y, grow=0.0):
    u, v = quinta_local(x, y)
    return max(abs(u) - QW / 2, abs(v) - QD / 2) - grow


def rim_ease(x, y):
    return 1.0 - sst(1.12, 1.44, math.hypot(x, y))


def hill(x, y):
    """The smooth hills before the terraces are cut: (height above G, the bank's level, how much of it is
    terraced)."""
    db = back_d(x, y)
    if db >= 0.0:
        if db < 0.09:
            return BANK * sst(0.0, 0.008, db), BANK, 0.0
        rise = (0.4 * (1.0 - math.exp(-(db - 0.09) / 0.42)) * (1.0 + 0.12 * math.sin(3.1 * x + 0.7))
                + 0.07 * math.sin(4.4 * x + 1.3 + 2.5 * db) * sst(0.12, 0.5, db) + 0.012 * nz(x, y, 3.0, 2.0) * sst(0.1, 0.3, db))
        h = BANK + rise
        crest = sst(0.3, 0.34, rise + 0.03 * nz(x, y, 2.5, 3.0))
        ravine = 1.0 - sst(0.05, 0.09, abs(x + 0.55 + 0.25 * (db - 0.1) + 0.03 * nz(x, y, 4.0, 4.0)))
        return h, BANK, sst(0.09, 0.1, db) * (1.0 - crest) * (1.0 - ravine)
    df = front_d(x, y)
    if df >= 0.0:
        if df < 0.045:
            return FBANK * sst(0.0, 0.006, df), FBANK, 0.0
        rise = 0.13 * (1.0 - math.exp(-(df - 0.045) / 0.32)) * (1.0 + 0.15 * math.sin(2.4 * x + 2.0))
        return FBANK + rise, FBANK, sst(0.045, 0.055, df)
    return 0.0, 0.0, 0.0


def terraced(h, base):
    """The terrace's height at a point of the smooth hill: its bench almost level, then its wall."""
    u = (h - base) / TERRACE
    n = math.floor(u)
    f = u - n
    return base + TERRACE * (n + 0.1 * f + 0.9 * sst(0.8, 1.0, f)), f


def H(x, y):
    h0, base, w = hill(x, y)
    if w > 0.0:
        ht, _f = terraced(h0, base)
        h0 = h0 + (ht - h0) * w
    q = quinta_in(x, y)
    if q < 0.03:
        k = sst(0.03, 0.0, q)
        h0 = h0 + (QZ - h0) * k
    return h0 * rim_ease(x, y)


QZ = hill(*Q)[0] - 0.006       # the quinta's levelled terrace

WATER, SOIL, WALL, SCRUB, GRASS, ROAD, BALLAST, QUAY, GRAVEL = range(9)


def pick(z, nzv, x, y):
    i = ground_at(z, nzv, x, y)
    return SOIL if i == WALL and math.hypot(x, y) > RIM_IN else i


def ground_at(z, nzv, x, y):
    if quinta_in(x, y) < -0.004:
        return GRAVEL
    db, df = back_d(x, y), front_d(x, y)
    if db < 0.0 and df < 0.0:
        return WATER
    if 0.0 <= db < 0.008 or 0.0 <= df < 0.006:
        return QUAY
    if 0.008 <= db < 0.05 or 0.006 <= df < 0.045:
        return ROAD
    if 0.05 <= db < 0.09:
        return BALLAST
    h0, base, w = hill(x, y)
    if quinta_in(x, y) < 0.03 and nzv < 0.7:
        return WALL
    if w > 0.5:
        _h, f = terraced(h0, base)
        return WALL if f > 0.8 else SOIL
    if nzv < 0.5:
        return WALL
    return SCRUB if h0 - base > 0.25 else GRASS


land = Land(base=H)
land.mats = [M['adRiver'], M['adSoil'], M['adWall'], M['adScrub'], M['adGrass'], M['adRoad'], M['adBallast'], M['adQuay'], M['adGravel']]
land.pick = pick
land.build(rings=480, segs=1600)

# ------------------------------------------------------------------ the railway along the north bank
for db in (0.062, 0.077):
    pts = []
    for k in range(400):
        x = -1.5 + 3.0 * k / 399
        y = river_c(x) + river_w(x) + db
        if math.hypot(x, y) < 1.43:
            pts.append((x, y, G + H(x, y) + 0.002))
    tube(f'adRail{db}', M['adRail'], pts, 0.0012)

# ------------------------------------------------------------------ the woods: scrub and cork oaks on the crests, the ravine
def wild(x, y):
    if quinta_in(x, y) < 0.05:
        return -1.0
    h0, base, w = hill(x, y)
    if back_d(x, y) < 0.12:
        return -1.0
    return 0.6 - w * 1.2


wood(land, wild, size=0.026, cap=260, seed=12, gaps=0.35, edge=0.3, colours=('#4d6635', '#5a7039', '#465f33'))

# olive trees along a few of the terrace walls
crowns, trunks = [], bmesh.new()
for _ in range(60000):
    if len(crowns) >= 110:
        break
    x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4)
    if math.hypot(x, y) > 1.36 or quinta_in(x, y) < 0.04:
        continue
    h0, base, w = hill(x, y)
    if w < 0.95 or nz(x, y, 3.0, 9.0) < 0.15:
        continue
    _h, f = terraced(h0, base)
    if not 0.66 < f < 0.76:
        continue
    r = rng.uniform(0.011, 0.016)
    if not land.clear(x, y, r * 1.2):
        continue
    z = G + land.z(x, y)
    crowns.append(((x, y, z + r * 1.5), r, 0.75))
    crowns.append(((x + 0.4 * r, y + 0.2 * r, z + r * 1.8), r * 0.7, 0.8))
    bmesh.ops.create_cone(trunks, cap_ends=True, segments=6, radius1=r * 0.18, radius2=r * 0.12, depth=r * 1.4, matrix=Matrix.Translation((x, y, z + r * 0.6)))
    land.occupy(x, y, r)
blob_cloud('adOlives', OLIVE, crowns)
finish('adOliveTrunks', trunks, M['trunk'], smooth_sides=False)

# ------------------------------------------------------------------ the vines: two rows along every bench
rows = [[] for _ in VINES]
grid = {}
SP_ = 0.0068
gx = -1.42
while gx < 1.42:
    gy = -1.42
    while gy < 1.42:
        x, y = gx + rng.uniform(-0.0015, 0.0015), gy + rng.uniform(-0.0015, 0.0015)
        gy += 0.0045
        if math.hypot(x, y) > 1.38 or quinta_in(x, y) < 0.03:
            continue
        h0, base, w = hill(x, y)
        if w < 0.95:
            continue
        _h, f = terraced(h0, base)
        if not (0.17 < f < 0.25 or 0.48 < f < 0.56):
            continue
        cx, cy = int(x // SP_), int(y // SP_)
        if any(math.hypot(x - ox, y - oy) < SP_ for i in (-1, 0, 1) for j in (-1, 0, 1) for ox, oy in grid.get((cx + i, cy + j), ())):
            continue
        if not land.clear(x, y, 0.002):
            continue
        grid.setdefault((cx, cy), []).append((x, y))
        tone = nz(x, y, 2.0, 11.0) + rng.uniform(-0.06, 0.06)
        k = 0 if tone < -0.12 else (2 if tone > 0.15 else 1)
        rows[k].append(((x, y, G + land.z(x, y) + 0.006), 0.0066, rng.uniform(0.95, 1.1)))
    gx += 0.0045
print('VINES', sum(len(r) for r in rows))
for k, blobs in enumerate(rows):
    if blobs:
        blob_cloud(f'adVines{k}', VINES[k], blobs, subdivisions=1)


# ------------------------------------------------------------------ the boats: a rabelo under sail, a cruise boat
def rabelo(name, x, y, a):
    m = Matrix.Translation((x, y, G)) @ Matrix.Rotation(a, 4, 'Z')
    L, B = 0.11, 0.02
    rings = []
    for j in range(13):
        u = -1.0 + 2.0 * j / 12
        w = B * (1.0 - abs(u) ** 2.4) ** 0.5 + 0.001
        sheer = 0.012 * max(0.0, u) ** 3 + 0.006 * max(0.0, -u) ** 2
        rings.append([m @ Vector((u * L, w * math.cos(t), (0.008 + sheer) * (1.0 + math.sin(t)) - 0.002))
                      for t in [math.pi + math.pi * k / 10 for k in range(11)]])
    loft(name, M['adHull'], rings)
    box_m(name + 'Deck', M['adHull'], m @ Matrix.Translation((-0.085, 0.0, 0.012)), (0.03, 0.03, 0.004))
    tube(name + 'Oar', M['adHull'], [tuple(m @ Vector((-0.09, 0.0, 0.026))), tuple(m @ Vector((-0.16, 0.0, 0.0)))], 0.0016)
    tube(name + 'Mast', M['adHull'], [tuple(m @ Vector((0.02, 0.0, 0.004))), tuple(m @ Vector((0.02, 0.0, 0.11)))], 0.0014)
    tube(name + 'Yard', M['adHull'], [tuple(m @ Vector((0.02, -0.04, 0.104))), tuple(m @ Vector((0.02, 0.04, 0.104)))], 0.0011)
    rows_ = []
    for j in range(7):
        v = j / 6
        rows_.append([m @ Vector((0.024 + 0.008 * math.sin(math.pi * u) * (0.4 + 0.6 * v), -0.038 + 0.076 * u, 0.102 - 0.07 * v)) for u in [i / 8 for i in range(9)]])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows_]
    for ra, rb in zip(vs, vs[1:]):
        for i in range(8):
            bm.faces.new((ra[i], ra[i + 1], rb[i + 1], rb[i]))
    finish(name + 'Sail', bm, M['adSail'], smooth_all=True)
    tube(name + 'SailBand', M['adSailBand'], [tuple(m @ Vector((0.0262 + 0.008 * math.sin(math.pi * u) * 0.82, -0.036 + 0.072 * u, 0.072))) for u in [i / 8 for i in range(9)]], 0.0035)
    bm = bmesh.new()
    for i in range(4):
        for s_ in (-1, 1):
            p = m @ Vector((-0.045 + 0.022 * i, s_ * 0.0085, 0.004))
            bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.0075, radius2=0.0075, depth=0.014, matrix=Matrix.Translation(p + Vector((0, 0, 0.007))))
    finish(name + 'Casks', bm, M['adCask'], smooth_sides=True)


def cruiser(name, x, y, a):
    m = Matrix.Translation((x, y, G)) @ Matrix.Rotation(a, 4, 'Z')
    L, B = 0.13, 0.022
    rings = []
    for j in range(11):
        u = -1.0 + 2.0 * j / 10
        w = B * (1.0 - max(0.0, u) ** 2.2) ** 0.5 * (1.0 - 0.15 * max(0.0, -u) ** 6) + 0.001
        rings.append([m @ Vector((u * L, w * math.cos(t), 0.009 + 0.01 * math.sin(t) + 0.003 * max(0.0, u) ** 2)) for t in [math.pi + math.pi * k / 10 for k in range(11)]])
    loft(name, M['adCruise'], rings)
    box_m(name + 'Cabin', M['adCruise'], m @ Matrix.Translation((-0.02, 0.0, 0.017)), (0.17, 0.036, 0.016), bevel=0.002)
    box_m(name + 'Windows', M['adCruiseGlass'], m @ Matrix.Translation((-0.02, 0.0, 0.019)), (0.165, 0.0375, 0.007))
    box_m(name + 'Canopy', M['adCanopy'], m @ Matrix.Translation((-0.04, 0.0, 0.034)), (0.11, 0.034, 0.003), bevel=0.001)
    for u in (-0.09, 0.01):
        for s_ in (-1, 1):
            tube(name + f'Post{u}{s_}', M['adRail'], [tuple(m @ Vector((u, s_ * 0.015, 0.025))), tuple(m @ Vector((u, s_ * 0.015, 0.033)))], 0.0008)


rabelo('adRabelo', -0.6, river_c(-0.6) - 0.02, math.atan(0.16 * 1.25 * math.cos(1.25 * -0.6 + 0.5) - 0.05) + math.pi)
cruiser('adCruiser', 0.72, river_c(0.72) - 0.05, math.atan(0.16 * 1.25 * math.cos(1.25 * 0.72 + 0.5) - 0.05))

# ------------------------------------------------------------------ the quinta: the manor, its chapel, the armazém, its trees
ON_QUINTA = set(bpy.data.objects)
PL = Plan(PLS)
K = Kit(PL)
HW, HD = (-10.0, 8.0), (-4.0, 4.0)
K.house(HW[0], HD[0], HW[1], HD[1], 7.6, 'white', roof='roof', trim='granite', front=(0.0, -1.0), roof_kind='hip', shutters='shutter',
        door='door', storey=3.4, glass='glass')
for f in range(2):
    for yy in (-1.6, 1.6):
        K.window(HW[0], yy, 0.9 + f * 3.4, 1.0, 1.6, -1.0, 0.0, frame='granite', glass='glass', depth=0.2)
        for s_ in (-1, 1):
            K.opening('shutter', HW[0], yy + s_ * 0.85, 0.85 + f * 3.4, 0.5, 1.7, -1.0, 0.0, 'rect', 0.22)
K.band('granite', [(HW[0], HD[0]), (HW[1], HD[0]), (HW[1], HD[1]), (HW[0], HD[1])], 3.35, 3.6, 0.15)
for cx in (-6.0, 4.5):
    K.chimney(cx, 1.5, 8.6, 1.8, w=0.9, role='white', cap='granite')
for cx in (-8.6, -6.6, -4.6, -2.6, 1.6, 3.6, 5.6):
    K.box('granite', cx - 0.08, HD[0] - 0.22, cx + 0.08, HD[0] - 0.02, 0.0, 7.2)          # the granite pilasters between the bays
CX0, CX1, CY0, CY1, CH = 9.5, 15.0, -3.0, 4.0, 5.4                     # the chapel
K.box('white', CX0, CY0, CX1, CY1, -0.2, CH)
K.prism_y('white', CY0, CY1, [(CX0, CH - 0.05), (CX1, CH - 0.05), ((CX0 + CX1) / 2, CH + 1.9)])
K.prism_y('roof', CY0 + 0.25, CY1 + 0.4, [(CX0 - 0.35, CH - 0.15), (CX1 + 0.35, CH - 0.15), ((CX0 + CX1) / 2, CH + 2.15)])
MID = (CX0 + CX1) / 2
K.prism_y('granite', CY0 - 0.12, CY0 + 0.3, [(CX0 - 0.15, CH - 0.1), (CX0 + 0.3, CH - 0.1), (MID, CH + 1.72), (CX1 - 0.3, CH - 0.1), (CX1 + 0.15, CH - 0.1), (MID, CH + 2.12)])
K.band('granite', [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)], -0.2, 0.7, 0.12)
for xx in (CX0 + 0.12, CX1 - 0.12):
    K.box('granite', xx - 0.22, CY0 - 0.2, xx + 0.22, CY0 + 0.1, 0.0, CH + 0.1)
BX = (CX0 + CX1) / 2
K.box('white', BX - 0.9, CY0 - 0.1, BX + 0.9, CY0 + 0.6, CH + 1.5, CH + 3.6)                   # the bell-cote on the gable
K.prism_x('granite', BX - 1.05, BX + 1.05, [(CY0 - 0.2, CH + 3.55), (CY0 + 0.7, CH + 3.55), (CY0 + 0.25, CH + 4.05)])
K.opening('dark', BX, CY0 - 0.1, CH + 1.9, 0.9, 1.4, 0.0, -1.0, 'arch', 0.25)
K.box('granite', BX - 0.09, CY0 + 0.15, BX + 0.09, CY0 + 0.35, CH + 4.0, CH + 5.3)                # the cross
K.box('granite', BX - 0.45, CY0 + 0.15, BX + 0.45, CY0 + 0.35, CH + 4.75, CH + 4.95)
K.opening('door', BX, CY0, 0.0, 1.4, 2.8, 0.0, -1.0, 'arch', 0.25)
for u0, u1 in ((-1.05, -0.72), (0.72, 1.05)):
    K.relief('granite', BX, CY0, 0.0, -1.0, -0.1, 0.22, [(u0, 0.0), (u1, 0.0), (u1, 3.0), (u0, 3.0)])
K.relief('granite', BX, CY0, 0.0, -1.0, -0.1, 0.22, [(-1.15, 3.0), (1.15, 3.0), (1.15, 3.35), (-1.15, 3.35)])
K.window(BX, CY0, 3.6, 0.8, 1.0, 0.0, -1.0, shape='arch', frame='granite', glass='glass', depth=0.2)
K.window(CX0, 0.5, 1.8, 0.8, 1.8, -1.0, 0.0, shape='arch', frame='granite', glass='glass', depth=0.2)
AX0, AX1, AY0, AY1, AH = -15.0, 7.0, 5.5, 10.0, 5.0                  # the armazém, the winery's long store
K.box('white', AX0, AY0, AX1, AY1, -0.2, AH)
K.prism_x('roof', AX0 - 0.4, AX1 + 0.4, [(AY0 - 0.4, AH - 0.05), (AY1 + 0.4, AH - 0.05), ((AY0 + AY1) / 2, AH + 1.8)])
K.band('granite', [(AX0, AY0), (AX1, AY0), (AX1, AY1), (AX0, AY1)], -0.2, 0.6, 0.12)
K.band('granite', [(AX0, AY0), (AX1, AY0), (AX1, AY1), (AX0, AY1)], AH - 0.35, AH, 0.2)
for yy in (6.8, 8.7):
    K.opening('door', AX0, yy, 0.0, 1.6, 2.6, -1.0, 0.0, 'arch', 0.25)
for xx in (-13.0, 2.0, 5.0):
    K.window(xx, AY0, 2.4, 0.8, 1.0, 0.0, -1.0, frame='granite', glass='glass', depth=0.2)
FRONT = -QD / 2 * QS
K.box('white', -QW / 2 * QS + 0.6, FRONT + 0.3, QW / 2 * QS - 0.6, FRONT + 0.75, -0.2, 0.9)         # the terrace's parapet
K.box('granite', -QW / 2 * QS + 0.5, FRONT + 0.2, QW / 2 * QS - 0.5, FRONT + 0.85, 0.9, 1.05)
K.palm(-13.0, -6.5, 9.0)
K.orange_tree(-3.0, -8.0, 4.5, 1.8, name='adOrange1')
K.orange_tree(3.0, -8.2, 4.2, 1.7, name='adOrange2')
K.people([(-1.0, -7.0), (6.0, -6.5), (12.0, -6.0)], PL.people_scale(1.5), seed=7)
K.build({'white': M['adWhite'], 'granite': M['adGranite'], 'roof': M['adRoof'], 'shutter': M['adShutter'], 'glass': M['adGlass'],
         'door': M['adDoor'], 'dark': M['adDark'], 'brick': M['adWhite'], 'trim': M['adGranite'], 'palm': M['leaf'], 'fruit': M['adFruit']})
for k, (cx, cy, h) in enumerate(((14.4, 8.0, 12.0), (14.6, 5.6, 10.5), (-14.6, 2.0, 11.0), (-14.8, -1.5, 9.5))):
    cypress(f'adCypress{k}', *PL.xy(cx, cy), h=h * PLS, r=1.2 * PLS)
QM = Matrix.Translation((Q[0], Q[1], QZ)) @ Matrix.Rotation(QA, 4, 'Z')
for ob in bpy.data.objects:
    if ob not in ON_QUINTA:
        ob.matrix_world = QM @ ob.matrix_world

# ------------------------------------------------------------------ people and cars on the roads
SHIRTS = ('red', 'blue', 'yellow', 'green', 'white')
for k, x in enumerate((-0.9, -0.2, 0.5)):
    y = river_c(x) + river_w(x) + 0.03
    person(f'adWalker{k}', x, y, rng.uniform(0, 6), SHIRTS[k % 5], z=G + land.z(x, y), scale=0.5)
for k, x in enumerate((-0.35, 0.95)):
    y = river_c(x) - river_w(x) - 0.025
    person(f'adFront{k}', x, y, rng.uniform(0, 6), SHIRTS[(k + 3) % 5], z=G + land.z(x, y), scale=0.5)

TURN = Matrix.Rotation(math.radians(-32), 4, 'Z')
for ob in bpy.data.objects:
    if ob not in BEFORE:
        ob.matrix_world = TURN @ ob.matrix_world

render('alto-douro-wine-region')

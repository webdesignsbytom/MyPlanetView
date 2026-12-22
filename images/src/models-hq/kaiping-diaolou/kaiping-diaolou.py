# The Kaiping Diaolou in the high-quality look (hq.py, parts.py), laid out in metres: a village of
# Guangdong's Kaiping county with the fortified tower houses its emigrants built when they came home in the
# 1920s, each a plain shaft of rendered concrete with small windows behind iron shutters and gun holes,
# rising to a top of Western fancy. The tallest, after Ruishi Lou, has a corbelled colonnade, round corner
# bartizans with little domes, an octagonal pavilion and a dome; another, after Mingshi Lou in Zili, a
# columned loggia and a round domed gazebo on its roof terrace; one a green glazed Chinese roof with
# upturned eaves; one merlons between four corner bartizans; one pointed windows, gables and pinnacles.
# Below them the village's grey-brick Lingnan houses in their comb of rows and lanes, with dark tiled
# roofs between gable walls capped in white; the concrete drying ground and the fish pond in front with its
# washing steps and the banyan; bamboo groves behind, bananas and lychees round the houses; and all about,
# rice paddies between their bunds, some green, some young, some ripe, some flooded, crossed by concrete
# field paths. Turned a little towards the camera.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P kaiping-diaolou.py -- kaiping-diaolou-1024.png 1024 kaiping-diaolou.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(2007)
PL = Plan(0.04, origin=(0.0, 2.0))
S = PL.S

M['kpConc'] = cavity(material('kpConc', '#ddd3bc', 0.85, vary='#c4b99f', vary_scale=7, bump=0.25, bump_scale=90), 0.03, 0.5)
M['kpConcOchre'] = cavity(material('kpConcOchre', '#d9c497', 0.85, vary='#c3ad80', vary_scale=7, bump=0.25, bump_scale=90), 0.03, 0.5)
M['kpConcGrey'] = cavity(material('kpConcGrey', '#c9c5ba', 0.85, vary='#b2ada1', vary_scale=7, bump=0.25, bump_scale=90), 0.03, 0.5)
M['kpTrim'] = cavity(material('kpTrim', '#f0ebdf', 0.7, vary='#e4dece', vary_scale=14, bump=0.1, bump_scale=200), 0.02, 0.55)
M['kpShutter'] = material('kpShutter', '#2f4a3c', 0.5, vary='#36533f', vary_scale=20)
M['kpDark'] = material('kpDark', '#2b2723', 0.9)
M['kpDome'] = cavity(material('kpDome', '#cdb07c', 0.75, vary='#bd9f6c', vary_scale=10, bump=0.15, bump_scale=120), 0.02, 0.5)
M['kpGlazed'] = material('kpGlazed', '#3f7d58', 0.3, vary='#36704d', vary_scale=30, coat=0.4)
M['kpGranite'] = cavity(material('kpGranite', '#b9b6ae', 0.8, vary='#a9a69e', vary_scale=30, bump=0.3, bump_scale=200), 0.02, 0.5)
M['kpBrick'] = cavity(material('kpBrick', '#7f8589', 0.85, vary='#737a7f', vary_scale=40, bump=0.3, bump_scale=500), 0.02, 0.5)
M['kpRoof'] = material('kpRoof', '#585b5f', 0.75, vary='#4e5155', vary_scale=30, bump=0.35, bump_scale=400)
M['kpPlaster'] = material('kpPlaster', '#ebe8e0', 0.7, vary='#dedad0', vary_scale=20)
M['kpDoor'] = material('kpDoor', '#4a3426', 0.7)
M['kpPaddy'] = material('kpPaddy', '#6aa434', 0.8, vary='#5c9529', vary_scale=40, bump=0.25, bump_scale=300)
M['kpYoung'] = material('kpYoung', '#a2c955', 0.8, vary='#92bd48', vary_scale=40, bump=0.2, bump_scale=300)
M['kpRipe'] = material('kpRipe', '#cbb04c', 0.8, vary='#ba9f3e', vary_scale=40, bump=0.25, bump_scale=300)
M['kpFlooded'] = material('kpFlooded', '#86a1a4', 0.06, vary='#78939a', vary_scale=20, coat=0.6, bump=0.02, bump_scale=60)
M['kpBund'] = material('kpBund', '#4f7f30', 0.85, vary='#457229', vary_scale=10, bump=0.3, bump_scale=200)
M['kpPond'] = material('kpPond', '#4f706b', 0.05, vary='#59796f', vary_scale=6, coat=0.7, bump=0.03, bump_scale=40)
M['kpYard'] = material('kpYard', '#bdb7aa', 0.85, vary='#aea89b', vary_scale=30, bump=0.15, bump_scale=300)
M['kpConcrete'] = material('kpConcrete', '#cfcac0', 0.85, vary='#c1bcb1', vary_scale=40, bump=0.1, bump_scale=300)
M['kpGrass'] = material('kpGrass', '#5e8f37', 0.9, vary='#52812f', vary_scale=10, bump=0.35, bump_scale=300)
M['kpSoil'] = material('kpSoil', '#5a4331', 0.95, vary='#664d39', vary_scale=12, bump=0.4, bump_scale=120)
M['kpLaterite'] = cavity(banded(material('kpLaterite', '#a5603e', 0.9, vary='#b06c48', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['kpClay'] = banded(material('kpClay', '#c08a5c', 0.92, vary='#b27e52', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)
M['kpBamboo'] = material('kpBamboo', '#7ea84a', 0.85, vary='#8db455', vary_scale=14, bump=0.5, bump_scale=110)
M['kpBambooDark'] = material('kpBambooDark', '#5f8c3a', 0.85, vary='#6b9842', vary_scale=14, bump=0.5, bump_scale=110)
M['kpBanana'] = material('kpBanana', '#6fae3c', 0.7, vary='#7fbb48', vary_scale=20)
M['kpBananaTrunk'] = material('kpBananaTrunk', '#8a8f52', 0.8)

POND = (-7.0, -22.5, 13.5, 6.2, math.radians(6.0))          # the pond's middle, half-length, half-width and turn
VILLAGE = (-24.0, -16.0, 10.0, 13.0)                         # the village's yard: x0, y0, x1, y1
GRID_A = math.radians(8.0)                                   # the paddies' grid, turned a little, and its cells
CELL_U, CELL_V = 11.0, 14.0
TOWERS = {'ruishi': (16.5, 4.0, 8.0), 'mingshi': (-5.0, 19.5, 6.5), 'chinese': (23.0, -12.0, 6.0), 'castle': (-28.0, 13.0, 5.5), 'gothic': (19.0, 22.0, 5.0),
          'castle2': (-26.0, -14.5, 4.6), 'castle3': (19.0, -24.0, 4.6)}
BAMBOO = [(-21.0, 15.2), (-14.0, 14.6), (2.5, 15.0), (8.0, 14.6)]
LYCHEES = [(-27.0, 4.5), (11.0, -12.0), (12.5, 15.5), (-17.0, 23.0), (27.0, 8.0), (-24.0, 24.0)]
BANANAS = [(-26.5, -8.5), (-25.5, 6.5), (11.0, -3.5), (11.2, 11.5), (14.5, -5.0), (-17.0, 12.5), (17.0, -8.0), (-33.0, 3.0)]
BANYAN = (10.0, -19.0)
GARDENS = [(x, y, 3.0) for x, y in BAMBOO] + [(x, y, 3.2) for x, y in LYCHEES] + [(x, y, 2.4) for x, y in BANANAS] + [BANYAN + (6.5,)]
PATHS = [[(10.0, -13.0), (19.5, -13.0)], [(-5.0, 13.0), (-5.0, 16.5)], [(-24.0, 10.0), (-26.0, 11.0)], [(19.0, 8.0), (19.0, 19.5)],
         [(-24.0, -14.0), (-40.0, -17.0)], [(20.0, -13.0), (40.0, -17.0)], [(10.0, -6.0), (40.0, -1.0)], [(-5.0, 22.5), (-3.0, 42.0)], [(19.0, -15.0), (19.0, -21.7)]]


def pond_d(X, Y):
    """How far outside the pond's shore a point is (metres, about; negative in the water)."""
    cx, cy, a, b, t = POND
    u = (X - cx) * math.cos(t) + (Y - cy) * math.sin(t)
    v = -(X - cx) * math.sin(t) + (Y - cy) * math.cos(t)
    return (math.hypot(u / a, v / b) - 1.0) * b


def seg_d(X, Y, line):
    best = 1e9
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        L2 = (bx - ax) ** 2 + (by - ay) ** 2
        t = max(0.0, min(1.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / L2))
        best = min(best, math.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay)))
    return best


def near_tower(X, Y, margin):
    return any(abs(X - x) < w / 2 + margin and abs(Y - y) < w / 2 + margin for x, y, w in TOWERS.values())


def in_garden(X, Y):
    return any(math.hypot(X - x, Y - y) < r for x, y, r in GARDENS)


def in_village(X, Y):
    x0, y0, x1, y1 = VILLAGE
    return x0 <= X <= x1 and y0 <= Y <= y1


def cell(X, Y):
    """The paddy a point is in, and how far it is from the paddy's bunds."""
    u = X * math.cos(GRID_A) + Y * math.sin(GRID_A)
    v = -X * math.sin(GRID_A) + Y * math.cos(GRID_A)
    i, j = math.floor(u / CELL_U), math.floor(v / CELL_V)
    fu, fv = u - i * CELL_U, v - j * CELL_V
    return i, j, min(fu, CELL_U - fu, fv, CELL_V - fv)


KINDS = {}


def kind(i, j):
    if (i, j) not in KINDS:
        roll = random.Random(i * 7919 + j * 104729 + 17).random()
        KINDS[(i, j)] = 0 if roll < 0.42 else 1 if roll < 0.66 else 2 if roll < 0.8 else 3
    return KINDS[(i, j)]


# ------------------------------------------------------------------ the ground: the pond, the village's yard, the paddies and their bunds
def gh(X, Y):
    pd = pond_d(X, Y)
    if pd < 0.0:
        return -0.9
    if pd < 0.5:
        return -0.9 * (1.0 - pd / 0.5)
    if in_village(X, Y) or near_tower(X, Y, 1.6) or pd < 2.5 or in_garden(X, Y) or min(seg_d(X, Y, p) for p in PATHS) < 0.9:
        return 0.0
    return -0.05 if cell(X, Y)[2] < 0.35 else -0.3


NAMES = ['kpPaddy', 'kpYoung', 'kpRipe', 'kpFlooded', 'kpBund', 'kpPond', 'kpYard', 'kpConcrete', 'kpGrass', 'kpGranite', 'kpSoil', 'kpLaterite', 'kpClay']
PADDY, YOUNG, RIPE, FLOODED, BUND, POND_W, YARD, CONCRETE, GRASS, GRANITE, SOIL, LATERITE, CLAY = range(len(NAMES))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    pd = pond_d(X, Y)
    if pd < -0.15:
        return POND_W
    if pd < 0.7:
        return GRANITE
    if in_village(X, Y):
        return CONCRETE if Y < -11.5 else YARD
    if near_tower(X, Y, 1.6) or min(seg_d(X, Y, p) for p in PATHS) < 0.9:
        return CONCRETE
    if pd < 2.5 or in_garden(X, Y):
        return GRASS
    i, j, edge = cell(X, Y)
    return BUND if edge < 0.35 else kind(i, j)


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its dark soil, then Guangdong's red laterite and clay."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.4)
    return CLAY if math.sin(u * 95.0) + 0.5 * math.sin(u * 220.0 + 0.9) > 0.65 else LATERITE


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=360, segs=1000, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
FACES = ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))


def square(cx, cy, w):
    return [(cx - w / 2, cy - w / 2), (cx + w / 2, cy - w / 2), (cx + w / 2, cy + w / 2), (cx - w / 2, cy + w / 2)]


# ------------------------------------------------------------------ the towers
def shaft(cx, cy, w, top, role, floors):
    """A diaolou's plain shaft to `top`: its granite plinth, the door, and on every floor windows behind
    iron shutters and gun holes."""
    K.box(role, cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2, -0.4, top)
    K.band('granite', square(cx, cy, w), -0.4, 0.8, 0.12)
    for nx, ny in FACES:
        fx, fy = cx + nx * w / 2, cy + ny * w / 2
        for f in range(floors):
            z = 1.6 + f * 3.2
            for u in (-w * 0.24, w * 0.24):
                if f == 0 and ny < 0:
                    continue
                K.window(fx - ny * u, fy + nx * u, z, 0.75, 1.05, nx, ny, shape='rect', frame='trim', glass='shutter', sill=True, bars=False, depth=0.3)
            K.opening('dark', fx, fy, z + 0.35, 0.16, 0.36, nx, ny, 'rect', 0.3)
    K.opening('door', cx, cy - w / 2, 0.0, 1.2, 2.3, 0.0, -1.0, 'rect', 0.3)
    K.relief('granite', cx, cy - w / 2, 0.0, -1.0, -0.1, 0.22, Kit.arch_band(1.8, 2.65, 1.2, 2.3, 'rect'))


def corbel_band(cx, cy, w, z, out, role, n):
    """A slab carried `out` metres beyond the walls on stepped corbels, its top at z."""
    K.band(role, square(cx, cy, w), z - 0.35, z, out)
    for nx, ny in FACES:
        for k in range(n):
            u = -w / 2 + (k + 0.5) * w / n
            K.side_prism(role, cx + nx * w / 2 - ny * u, cy + ny * w / 2 + nx * u, nx, ny, 0.32,
                         [(-0.1, z - 1.2), (out * 0.35, z - 1.2), (out * 0.35, z - 0.85), (out * 0.7, z - 0.85), (out * 0.7, z - 0.5), (out - 0.05, z - 0.5),
                          (out - 0.05, z - 0.3), (-0.1, z - 0.3)])


def turret(name, x, y, z0, r, hc, rise, role):
    """A round corner bartizan on its corbelled cone, slits round it and a little dome."""
    lathe(name, M[role], [(0.15 * S, 0.0), (r * S, 1.2 * S), (r * S, (1.2 + hc) * S)], PL.p(x, y, z0), segs=24)
    annulus(name + 'Ring', M['kpTrim'], (r + 0.12) * S, (r - 0.2) * S, PL.p(0, 0, z0 + 1.2 + hc - 0.3).z, PL.p(0, 0, z0 + 1.2 + hc).z, segs=24, center=PL.xy(x, y))
    lathe(name + 'Dome', M['kpDome'], [((r + 0.05) * S * math.cos(math.pi / 2 * k / 8), rise * S * math.sin(math.pi / 2 * k / 8)) for k in range(8)]
          + [(0.04 * S, rise * S)], PL.p(x, y, z0 + 1.2 + hc - 0.02), segs=24, smooth=True)
    lathe(name + 'Finial', M['kpTrim'], [(0.12 * S, 0.0), (0.06 * S, 0.5 * S), (0.18 * S, 0.65 * S), (0.02 * S, 1.0 * S)], PL.p(x, y, z0 + 1.2 + hc + rise - 0.05), segs=10)
    for k in range(4):
        a = 2 * math.pi * (k + 0.5) / 4
        K.opening('dark', x + r * math.cos(a), y + r * math.sin(a), z0 + 1.2 + hc * 0.35, 0.18, hc * 0.4, math.cos(a), math.sin(a), 'rect', 0.2)


def dome(name, x, y, z0, r, rise, finial=1.6):
    lathe(name, M['kpDome'], [(r * S * math.cos(math.pi / 2 * k / 12), rise * S * math.sin(math.pi / 2 * k / 12)) for k in range(12)] + [(0.05 * S, rise * S)],
          PL.p(x, y, z0), segs=40, smooth=True)
    lathe(name + 'Finial', M['kpTrim'], [(0.3 * S, 0.0), (0.12 * S, 0.4 * finial * S), (0.3 * S, 0.55 * finial * S), (0.03 * S, finial * S)], PL.p(x, y, z0 + rise - 0.1), segs=12)


def ruishi(cx, cy, w):
    """After Ruishi Lou: the colonnade on its corbels, corner bartizans, the octagon and the dome."""
    shaft(cx, cy, w, 20.6, 'conc', 5)
    corbel_band(cx, cy, w, 17.0, 1.1, 'trim', 5)
    for nx, ny in FACES:
        fx, fy = cx + nx * w / 2, cy + ny * w / 2
        for u in (-2.2, 0.0, 2.2):
            K.opening('dark', fx - ny * u, fy + nx * u, 17.2, 1.5, 2.5, nx, ny, 'round', 0.3)
        K.colonnade(fx + nx * 0.85 - ny * w / 2, fy + ny * 0.85 + nx * w / 2, fx + nx * 0.85 + ny * w / 2, fy + ny * 0.85 - nx * w / 2, 5, 17.0, 3.0, 0.2,
                    M['kpTrim'], name=f'rsCol{nx:+.0f}{ny:+.0f}')
    K.parapet(offset_outline(square(cx, cy, w), 0.95), 17.0, closed=True, h=0.85, spacing=0.5, role='trim')
    K.band('trim', square(cx, cy, w), 20.0, 20.6, 1.15)
    K.box('concOchre', cx - 3.4, cy - 3.4, cx + 3.4, cy + 3.4, 20.5, 24.3)               # the seventh floor between the bartizans
    for nx, ny in FACES:
        for u in (-1.0, 1.0):
            K.window(cx + nx * 3.4 - ny * u, cy + ny * 3.4 + nx * u, 21.4, 0.8, 1.5, nx, ny, shape='round', frame='trim', glass='shutter', sill=True, bars=False)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            turret(f'rsTurret{sx:+.0f}{sy:+.0f}', cx + sx * 3.75, cy + sy * 3.75, 20.0, 1.25, 3.6, 1.5, 'kpConc')
    K.cornice('trim', square(cx, cy, 6.8), 24.3, out=0.45, h=0.5)
    K.parapet(offset_outline(square(cx, cy, 6.8), 0.2), 24.3, closed=True, h=0.8, spacing=0.5, role='trim')
    octagon = [(cx + 2.6 * math.cos(math.pi / 8 + k * math.pi / 4), cy + 2.6 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    K.solid('concOchre', octagon, 24.2, 27.8)                                             # the octagonal pavilion
    for k in range(8):
        a = k * math.pi / 4
        c, s_ = math.cos(a), math.sin(a)
        K.opening('dark', cx + 2.4 * c, cy + 2.4 * s_, 24.6, 1.0, 2.0, c, s_, 'round', 0.3)
        column(f'rsOct{k}', M['kpTrim'], *PL.xy(cx + 2.75 * math.cos(a + math.pi / 8), cy + 2.75 * math.sin(a + math.pi / 8)), PL.p(0, 0, 24.3).z, 3.1 * S, 0.16 * S, segs=10)
    K.cornice('trim', octagon, 27.8, out=0.4, h=0.5)
    dome('rsDome', cx, cy, 27.75, 2.45, 2.7, finial=2.0)


def mingshi(cx, cy, w):
    """After Mingshi Lou: the loggia round the top floor, the roof terrace and the round domed gazebo."""
    shaft(cx, cy, w, 17.4, 'concGrey', 4)
    corbel_band(cx, cy, w, 14.2, 0.9, 'trim', 4)
    for nx, ny in FACES:
        fx, fy = cx + nx * w / 2, cy + ny * w / 2
        for u in (-1.6, 0.0, 1.6):
            K.opening('dark', fx - ny * u, fy + nx * u, 14.4, 1.1, 2.3, nx, ny, 'round', 0.3)
        K.colonnade(fx + nx * 0.7 - ny * w / 2, fy + ny * 0.7 + nx * w / 2, fx + nx * 0.7 + ny * w / 2, fy + ny * 0.7 - nx * w / 2, 4, 14.2, 2.8, 0.18,
                    M['kpTrim'], name=f'msCol{nx:+.0f}{ny:+.0f}')
    K.band('trim', square(cx, cy, w), 17.0, 17.5, 0.95)
    K.parapet(offset_outline(square(cx, cy, w), 0.75), 17.5, closed=True, h=0.85, spacing=0.5, role='trim')
    cylinder('msPlatform', M['kpTrim'], 2.3 * S, 0.45 * S, PL.p(cx, cy, 17.35), segs=32)
    for k in range(8):
        a = 2 * math.pi * k / 8
        column(f'msGazebo{k}', M['kpTrim'], *PL.xy(cx + 1.85 * math.cos(a), cy + 1.85 * math.sin(a)), PL.p(0, 0, 17.8).z, 2.6 * S, 0.15 * S, segs=10)
    annulus('msRing', M['kpTrim'], 2.25 * S, 1.5 * S, PL.p(0, 0, 20.35).z, PL.p(0, 0, 20.75).z, segs=32, center=PL.xy(cx, cy))
    dome('msDome', cx, cy, 20.7, 2.2, 2.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            K.pinnacle(cx + sx * (w / 2 + 0.7), cy + sy * (w / 2 + 0.7), 17.45, 1.8, 0.45, shaft='trim', top='trim')


def chinese(cx, cy, w):
    """A diaolou crowned with a veranda and a green glazed Chinese roof."""
    shaft(cx, cy, w, 19.4, 'concOchre', 5)
    corbel_band(cx, cy, w, 16.6, 1.0, 'trim', 4)
    for nx, ny in FACES:
        fx, fy = cx + nx * w / 2, cy + ny * w / 2
        for u in (-1.3, 1.3):
            K.window(fx - ny * u, fy + nx * u, 17.3, 0.9, 1.4, nx, ny, shape='rect', frame='trim', glass='shutter', sill=False, bars=False)
        K.colonnade(fx + nx * 0.8 - ny * w / 2, fy + ny * 0.8 + nx * w / 2, fx + nx * 0.8 + ny * w / 2, fy + ny * 0.8 - nx * w / 2, 4, 16.6, 2.9, 0.16,
                    M['kpShutter'], cap_mat=M['kpTrim'], name=f'cnCol{nx:+.0f}{ny:+.0f}')
    K.parapet(offset_outline(square(cx, cy, w), 0.85), 16.6, closed=True, h=0.8, spacing=0.45, role='trim')
    K.band('trim', square(cx, cy, w), 19.3, 19.6, 1.0)
    K.east_roof('cnRoof', M['kpGlazed'], cx, cy, 19.55, w + 3.0, w + 3.0, 1.2, 3.0, 0.45, ridge_h=0.45, roll_r=0.12, roll_step=0.7)


def castle(cx, cy, w, role='conc', floors=4, name='cs'):
    """A diaolou with merlons on its corbel table and a bartizan at each corner."""
    top = 1.4 + floors * 3.2
    shaft(cx, cy, w, top, role, floors)
    corbel_band(cx, cy, w, top, 0.5, role, 4)
    K.band(role, offset_outline(square(cx, cy, w), 0.52), top - 0.1, top + 1.0, -0.42)
    K.merlons(offset_outline(square(cx, cy, w), 0.3), top + 1.0, closed=True, w=0.7, h=0.9, step=1.25, depth=0.4, role=role)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            turret(f'{name}Turret{sx:+.0f}{sy:+.0f}', cx + sx * w / 2, cy + sy * w / 2, top - 2.2, 0.95, 3.4, 1.2, 'kp' + role[0].upper() + role[1:])


def gothic(cx, cy, w):
    """A diaolou whose top storey has pointed windows under a gable on each face, pinnacles at its corners."""
    shaft(cx, cy, w, 16.6, 'concGrey', 4)
    K.cornice('trim', square(cx, cy, w), 13.6, out=0.35, h=0.4)
    for nx, ny in FACES:
        fx, fy = cx + nx * w / 2, cy + ny * w / 2
        K.window(fx, fy, 14.0, 1.0, 2.0, nx, ny, shape='pointed', frame='trim', glass='shutter', sill=True, bars=False)
        K.relief('trim', fx, fy, nx, ny, -0.1, 0.25, [(-w / 2 - 0.1, 16.45), (w / 2 + 0.1, 16.45), (0.0, 18.4)])
        K.relief('concGrey', fx, fy, nx, ny, -0.2, 0.32, [(-w / 2 + 0.35, 16.65), (w / 2 - 0.35, 16.65), (0.0, 17.95)])
    K.polygon_roof('roof', square(cx, cy, w - 0.4), (cx, cy, 19.4), 16.55)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            K.pinnacle(cx + sx * w / 2, cy + sy * w / 2, 16.5, 2.4, 0.5, shaft='trim', top='trim')


ruishi(*TOWERS['ruishi'])
mingshi(*TOWERS['mingshi'])
chinese(*TOWERS['chinese'])
castle(*TOWERS['castle'])
castle(*TOWERS['castle2'], role='concGrey', floors=4, name='cs2')
castle(*TOWERS['castle3'], role='concOchre', floors=3, name='cs3')
gothic(*TOWERS['gothic'])


# ------------------------------------------------------------------ the village: Lingnan houses in rows and lanes
def lingnan(x0, y0, x1, y1, h=5.6, rise=2.3):
    """A grey-brick house: granite plinth, the recessed door in its granite frame, little high windows, a
    white frieze under the eaves, the dark tiled roof between gable walls capped in white."""
    mid = (y0 + y1) / 2
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('brick', x0, y0, x1, y1, -0.2, h)
    K.band('granite', outline, -0.2, 0.6, 0.08)
    K.band('plaster', outline, h - 0.75, h - 0.2, 0.04)
    cx = (x0 + x1) / 2
    K.opening('door', cx, y0, 0.0, 1.4, 2.7, 0.0, -1.0, 'rect', 0.3)
    K.relief('granite', cx, y0, 0.0, -1.0, -0.1, 0.2, Kit.arch_band(2.1, 3.1, 1.4, 2.7, 'rect'))
    for u in (-2.1, 2.1):
        K.window(cx + u, y0, 3.1, 0.6, 0.7, 0.0, -1.0, shape='rect', frame='granite', glass='dark', sill=False, bars=True, depth=0.25)
    K.prism_x('roof', x0 + 0.2, x1 - 0.2, [(y0 - 0.55, h - 0.1), (y1 + 0.55, h - 0.1), (mid, h + rise)])
    K.box('plaster', x0 + 0.1, mid - 0.2, x1 - 0.1, mid + 0.2, h + rise - 0.2, h + rise + 0.25)
    for xa, xb in ((x0 - 0.05, x0 + 0.3), (x1 - 0.3, x1 + 0.05)):
        K.prism_x('brick', xa, xb, [(y0 - 0.3, h - 0.15), (y1 + 0.3, h - 0.15), (mid, h + rise + 0.35)])
        K.prism_x('plaster', xa - 0.04, xb + 0.04, [(y0 - 0.38, h - 0.12), (y0 - 0.08, h - 0.12), (mid, h + rise + 0.2), (y1 + 0.08, h - 0.12),
                                                    (y1 + 0.38, h - 0.12), (mid, h + rise + 0.5)])


for c in range(4):
    x0 = -22.0 + 7.8 * c
    for y0, y1 in ((-10.5, -1.0), (0.5, 10.0)):
        lingnan(x0, y0, x0 + 6.8, y1)


# ------------------------------------------------------------------ the pond's washing steps, the trees, bamboo and bananas
for k in range(3):                                                            # the washing steps down into the pond
    K.box('granite', -9.0 + 0.06 * k, -17.3 - 0.5 * k, -5.5 - 0.06 * k, -16.2 - 0.5 * k, -1.2, 0.03 - 0.32 * k)
tree('banyan', *PL.xy(*BANYAN), h=10.0 * S, r=6.0 * S, mat='leafDark', z=PL.p(0, 0, 0).z)
for k, (x, y) in enumerate(LYCHEES):
    if PL.r(x, y) < PL.reach - 3.5:
        tree(f'lychee{k}', *PL.xy(x, y), h=6.5 * S, r=2.8 * S, mat='leafDark', z=PL.p(0, 0, 0).z)


def bamboo(x, y, r=1.4):
    lr = random.Random(int(x * 31 + y * 17))
    for k in range(11):
        a = 2 * math.pi * k / 11 + lr.uniform(-0.3, 0.3)
        rr = r * lr.uniform(0.6, 1.25)
        K.blob(lr.choice(('bamboo', 'bambooDark')), x + rr * math.cos(a), y + rr * math.sin(a), lr.uniform(3.6, 6.4), lr.uniform(1.1, 1.6), lr.uniform(1.5, 2.1))
    K.blob('bamboo', x, y, 7.0, 1.5, 1.9)


for x, y in BAMBOO:
    bamboo(x, y)


def banana(x, y, h):
    lr = random.Random(int(x * 13 + y * 29))
    z0 = PL.p(0, 0, 0).z
    bx, by = PL.xy(x, y)
    tube(f'bananaTrunk{x:.0f}{y:.0f}', M['kpBananaTrunk'], [(bx, by, z0), (bx, by, z0 + h * S)], 0.18 * S)
    bm = K.bm('banana')
    for k in range(7):
        a = 2 * math.pi * k / 7 + lr.uniform(-0.3, 0.3)
        pitch = lr.uniform(-0.6, 0.3)
        c = Vector((bx, by, z0 + h * S)) + Vector((math.cos(a), math.sin(a), -math.sin(pitch) * 0.8)) * 1.1 * S
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y')
                                   @ Matrix.Diagonal((1.3 * S, 0.42 * S, 0.07 * S, 1)))


for x, y in BANANAS:
    for k in range(3):
        banana(x + rng.uniform(-1.4, 1.4), y + rng.uniform(-1.2, 1.2), rng.uniform(2.8, 3.6))

K.people([(rng.uniform(-20.0, 4.0), rng.uniform(-15.0, -12.5)) for _ in range(6)]
         + [(rng.uniform(12.0, 18.0), -13.0) for _ in range(2)] + [(-5.0, 14.5), (19.0, 14.0), (30.0, -15.0), (19.0, -19.0)]
         + [(rng.uniform(-22.0, 8.0), rng.choice((-0.25, 10.75))) for _ in range(4)], PL.people_scale(), seed=2007)

K.build({'conc': M['kpConc'], 'concOchre': M['kpConcOchre'], 'concGrey': M['kpConcGrey'], 'trim': M['kpTrim'], 'shutter': M['kpShutter'], 'dark': M['kpDark'],
         'door': M['kpDoor'], 'granite': M['kpGranite'], 'brick': M['kpBrick'], 'roof': M['kpRoof'], 'plaster': M['kpPlaster'], 'glass': M['kpShutter'],
         'bamboo': M['kpBamboo'], 'bambooDark': M['kpBambooDark'], 'banana': M['kpBanana']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('kaiping-diaolou')

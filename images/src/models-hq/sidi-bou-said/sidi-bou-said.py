# Sidi Bou Said, Tunisia, in the high-quality look (hq.py, parts.py), laid out in metres (the cliff drawn
# lower and the village packed closer): the white village on Cap Carthage above the Gulf of Tunis. Its
# whitewashed houses in terraces climbing the hill, flat-roofed behind their parapets, some with a little
# dome or a stair-head on the roof: the blue doors in their arched frames of yellow kadhel stone, studded
# in black, up a step; the windows behind blue bowed iron grilles or between blue shutters on stone sills,
# arched windows with blue lattices, the blue latticed mashrabiya bays on their brackets; bougainvillea
# climbing the walls. The main street climbing in flights of steps to the Café des Nattes up its steep
# stair, its porch on two green-and-white banded columns; beside it the mosque and zaouia of Sidi Bou Said,
# its crenellated parapet, its domes on octagonal drums and the square minaret with its blind arches,
# string courses, the corbelled balcony with its merlons, the lantern with its arched openings, the green
# tiled pyramid and the gilded finial with its three balls and crescent. The lighthouse at the top in its
# walled garden. The cobbled lanes, the white terrace walls; the promenade along the cliff behind its low
# white wall; the Café des Délices' terraces stepping down the cliff with their blue railings, tables and
# parasols; the cliff of layered ochre sandstone with prickly pears and scrub, the rocks at its foot, the
# surf, the shallows and the deep blue gulf with fishing boats; palms and Aleppo pines; people.
# The ground is one piece with the base (ground_tile): the sea runs out over the edge.
# Run: blender -b --factory-startup -P sidi-bou-said.py -- sidi-bou-said-1024.png 1024 sidi-bou-said.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(877391)
PL = Plan(0.0356, origin=(0.0, 0.0))
S = PL.S

M['sbWhite'] = cavity(material('sbWhite', '#f6f4ee', 0.8, vary='#ebe7dd', vary_scale=9, bump=0.18, bump_scale=180), 0.02, 0.5)
M['sbBlue'] = cavity(material('sbBlue', '#1f6cb3', 0.5, vary='#1b62a4', vary_scale=30), 0.02, 0.5)
M['sbGrille'] = chequer('sbGrille', '#2475c0', '#123a63', scale=1.0 / (0.16 * S), rough=0.5)
M['sbKadhel'] = cavity(material('sbKadhel', '#d9c38f', 0.75, vary='#c9b27c', vary_scale=14, bump=0.25, bump_scale=220), 0.02, 0.5)
M['sbStair'] = cavity(material('sbStair', '#cdc5b5', 0.8, vary='#bdb4a3', vary_scale=14, bump=0.25, bump_scale=200), 0.02, 0.5)
M['sbShade'] = material('sbShade', '#2a2d33', 0.9)
M['sbGreen'] = cavity(material('sbGreen', '#2f8a5c', 0.45, vary='#287a50', vary_scale=20), 0.02, 0.5)
M['sbGreenTile'] = cavity(banded(material('sbGreenTile', '#2f8a5c', 0.4, vary='#3a9a68', vary_scale=9), 'Z', 0.314 / (0.3 * S), strength=0.5, profile='SIN'), 0.02, 0.5)
M['sbGold'] = material('sbGold', '#d2a640', 0.3, metallic=0.8)
M['sbIron'] = material('sbIron', '#2f3236', 0.5, metallic=0.5)
M['sbGlass'] = material('sbGlass', '#cfe3e8', 0.1, coat=0.6)
M['sbWood'] = material('sbWood', '#7a5434', 0.7, vary='#684629', vary_scale=30)
M['sbCanvas'] = material('sbCanvas', '#f1ede2', 0.8)
M['sbBougain'] = material('sbBougain', '#c8338e', 0.7, vary='#d9499f', vary_scale=18, bump=0.3, bump_scale=150)
M['sbLeaf'] = material('sbLeaf', '#4d7d35', 0.8, vary='#5d8d3f', vary_scale=14, bump=0.3, bump_scale=120)
M['sbPine'] = material('sbPine', '#3c6331', 0.85, vary='#4a7339', vary_scale=14, bump=0.35, bump_scale=110)
M['sbCactus'] = material('sbCactus', '#7d985a', 0.7, vary='#8ea866', vary_scale=14, bump=0.2, bump_scale=160)
M['sbBark'] = material('sbBark', '#6a5444', 0.85, vary='#5a4637', vary_scale=30, bump=0.3)
M['sbRock'] = cavity(material('sbRock', '#8a7358', 0.85, vary='#a08766', vary_scale=30, bump=0.45, bump_scale=120), 0.02, 0.5)
M['sbTrunk'] = cavity(banded(material('sbTrunk', '#8a7860', 0.85, vary='#776650', vary_scale=30), 'Z', 0.314 / (0.3 * S), strength=0.6), 0.02, 0.6)
M['sbFrond'] = material('sbFrond', '#4c8a3a', 0.75, vary='#5b9a44', vary_scale=20, bump=0.2, bump_scale=200)
M['sbFrondLight'] = material('sbFrondLight', '#76a04a', 0.78, vary='#85ad52', vary_scale=20, bump=0.2, bump_scale=200)
M['sbCrown'] = material('sbCrown', '#7c7450', 0.7)
M['sbBoatWhite'] = cavity(material('sbBoatWhite', '#f0ede6', 0.55, vary='#e4e0d6', vary_scale=30), 0.02, 0.5)
M['sbBoatBlue'] = cavity(material('sbBoatBlue', '#2a6db0', 0.55, vary='#2663a1', vary_scale=30), 0.02, 0.5)
M['sbBoatYellow'] = cavity(material('sbBoatYellow', '#e8b83a', 0.55, vary='#dcab31', vary_scale=30), 0.02, 0.5)
M['sbOar'] = material('sbOar', '#b08a5a', 0.7)
# the ground
M['sbSetts'] = masonry('sbSetts', '#bfb4a1', '#8d8373', scale=83.0, rough=0.88, vary='#b0a591')
M['sbCliff'] = layered('sbCliff', ['#c99a63', '#b6814f', '#ddb882', '#a47249', '#d2a46c'], scale=0.314 / (1.1 * S), distortion=1.4, rough=0.9, bump=0.5,
                       bump_scale=70, detail=2.0)
M['sbGarden'] = material('sbGarden', '#a98e64', 0.95, vary='#987f57', vary_scale=14, bump=0.4, bump_scale=300)
M['sbScrub'] = material('sbScrub', '#7f8c48', 0.95, vary='#6f7c3e', vary_scale=30, bump=0.5, bump_scale=260)
M['sbBeach'] = masonry('sbBeach', '#9a8a74', '#5e5247', scale=60.0, rough=0.7, vary='#b09d84')
M['sbFoam'] = material('sbFoam', '#f4f7f6', 0.4, vary='#d6ebee', vary_scale=40, bump=0.2, bump_scale=200)
M['sbShallow'] = material('sbShallow', '#2f9fb5', 0.06, vary='#3fb0bf', vary_scale=5, coat=0.8, bump=0.04, bump_scale=40)
M['sbSea'] = material('sbSea', '#1b5d9a', 0.06, vary='#2269a6', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)

SEA = -1.0
ROWS = [(-18.0, 7.0), (-8.0, 9.5), (2.0, 12.0), (12.0, 14.5), (22.0, 17.0)]      # each terrace's front line and level
MX0, MX1 = -8.0, -4.5                                                          # the main street
STREET = [(-18.0, 7.0), (-11.6, 9.5), (-8.0, 9.5), (-1.6, 12.0), (2.0, 12.0), (8.4, 14.5)]
TERR = [(12.8, 23.4, -25.0, -21.4, 5.0), (13.6, 22.6, -27.6, -25.0, 3.0), (14.4, 21.6, -30.0, -27.6, 1.2)]   # the Café des Délices' terraces
LIGHT = (-14.5, 25.6)


def shore(x):
    return -31.0 + 1.2 * math.sin(x / 7.0 + 0.5) + 0.5 * math.sin(x / 2.9 + 1.7)


def cliff_top(x):
    return -22.0 + 0.7 * math.sin(x / 5.3 + 1.0) + 0.3 * math.sin(x / 2.1)


CLIFF = [(0.0, 0.0), (0.12, 0.1), (0.5, 0.55), (0.62, 0.6), (0.95, 0.97), (1.0, 1.0)]


def cliff_f(t):
    for (t0, f0), (t1, f1) in zip(CLIFF, CLIFF[1:]):
        if t <= t1:
            return f0 + (f1 - f0) * (t - t0) / (t1 - t0)
    return 1.0


def terrace(y):
    z = ROWS[0][1]
    for (f0, l0), (f1, l1) in zip(ROWS, ROWS[1:]):
        z += (l1 - l0) * sst(f1 - 4.4, f1 - 3.6, y)
    return z + 0.8 * sst(31.0, 41.0, y)


def street_z(y):
    if y <= STREET[0][0]:
        return STREET[0][1]
    for (y0, z0), (y1, z1) in zip(STREET, STREET[1:]):
        if y <= y1:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return STREET[-1][1]


def in_terr(x, y):
    for x0, x1, yf, yb, lv in TERR:
        if x0 < x < x1 and yf < y < yb:
            return lv
    return None


def gh(x, y):
    s, c = shore(x), cliff_top(x)
    if y < s:
        return SEA
    if y < c:
        z = SEA + (ROWS[0][1] - SEA) * cliff_f((y - s) / (c - s)) + 0.15 * math.sin(x * 1.3 + y * 0.7)
    else:
        z = terrace(y)
        if MX0 < x < MX1:
            for k in range(3):
                f, lv = ROWS[k]
                if f < y < f + 6.4:
                    z = lv - 0.1
    lv = in_terr(x, y)
    if lv is not None:
        z = min(z, lv - 0.05)
    return z


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


SETTS, WHITE, CLIFF_, GARDEN, SCRUB, BEACH, FOAM, SHALLOW, DEEP = range(9)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    s, c = shore(X), cliff_top(X)
    if Y < s + 0.04:
        d = s - Y
        if d < 0.5 + 0.15 * math.sin(X * 2.1):
            return FOAM
        wave = s - 2.2 - 0.35 * math.sin(X / 2.4 + 1.3)
        if abs(Y - wave) < 0.18 and math.sin(X * 1.1) + 0.6 * math.sin(X * 2.9 + 1.0) > -0.3:
            return FOAM
        return SHALLOW if d < 3.4 + 0.6 * math.sin(X / 3.0) else DEEP
    if PL.r(X, Y) > PL.reach - 0.4:
        return CLIFF_
    if Y < c:
        if Y < s + 1.2:
            return BEACH
        return SCRUB if nz > 0.82 and math.sin(X * 0.9) + math.sin(Y * 1.3 + X * 0.4) > 0.3 else CLIFF_
    if nz < 0.6:
        return WHITE
    if Y < 29.0 and PL.r(X, Y) < PL.reach - 2.2:
        return SETTS
    return SCRUB if math.sin(X * 0.5 + Y * 0.3) + math.sin(X * 0.21 - Y * 0.6 + 2.0) > 0.7 else GARDEN


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S,
                   [M['sbSetts'], M['sbWhite'], M['sbCliff'], M['sbGarden'], M['sbScrub'], M['sbBeach'], M['sbFoam'], M['sbShallow'], M['sbSea']],
                   pick, rings=340, segs=1000, side=lambda z, x, y: DEEP if plan_of(x, y)[1] < shore(plan_of(x, y)[0]) else CLIFF_)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
FRONDS = [bmesh.new(), bmesh.new()]


def sq(cx, cy, w, d=None):
    d = w if d is None else d
    return [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]


def door(x, y, z, nx, ny, role='blue', w=1.15, h=2.35, studs=True):
    """A door under its round arch in a frame of kadhel stone, up a step, studded in black."""
    K.opening(role, x, y, z, w, h, nx, ny, 'round', 0.24)
    K.relief('kadhel', x, y, nx, ny, -0.1, 0.17, [(u, z + v) for u, v in K.arch_band(w + 0.7, h + 0.4, w, h, 'round')])
    K.side_prism('kadhel', x, y, nx, ny, w + 0.9, [(-0.1, z - 0.4), (0.5, z - 0.4), (0.5, z + 0.12), (-0.1, z + 0.12)])
    if studs:
        for k in range(7):
            a = math.pi * k / 6
            u, v = 0.36 * math.cos(a), h - w / 2 + 0.36 * math.sin(a) - 0.12
            K.blob('iron', x - ny * u + nx * 0.14, y + nx * u + ny * 0.14, z + v, 0.05)
        for k in range(4):
            K.blob('iron', x + nx * 0.14, y + ny * 0.14, z + 0.4 + 0.38 * k, 0.05)


def window(x, y, z, kind, nx, ny):
    """A window: 'grille' behind a bowed blue iron grille, 'shutters' between open blue shutters,
    'arch' an arched window filled with a blue lattice in a kadhel frame."""
    if kind == 'grille':
        K.opening('shade', x, y, z, 0.85, 1.15, nx, ny, 'rect', 0.2)
        K.side_prism('grille', x, y, nx, ny, 1.05, [(-0.05, z - 0.12), (0.2, z - 0.12), (0.36, z + 0.2), (0.4, z + 0.58), (0.36, z + 0.96), (0.2, z + 1.27), (-0.05, z + 1.27)])
        K.side_prism('blue', x, y, nx, ny, 1.25, [(-0.05, z - 0.3), (0.34, z - 0.3), (0.34, z - 0.13), (-0.05, z - 0.13)])
        K.side_prism('blue', x, y, nx, ny, 1.2, [(-0.05, z + 1.28), (0.26, z + 1.28), (0.12, z + 1.45), (-0.05, z + 1.45)])
    elif kind == 'shutters':
        K.opening('shade', x, y, z, 0.75, 1.1, nx, ny, 'rect', 0.2)
        for s in (-1, 1):
            K.opening('blue', x - ny * s * 0.62, y + nx * s * 0.62, z - 0.02, 0.42, 1.15, nx, ny, 'rect', 0.3)
        K.relief('kadhel', x, y, nx, ny, -0.1, 0.22, [(-0.6, z - 0.17), (0.6, z - 0.17), (0.6, z - 0.03), (-0.6, z - 0.03)])
    else:
        K.opening('blue', x, y, z, 0.95, 1.45, nx, ny, 'round', 0.22)
        K.opening('grille', x, y, z + 0.08, 0.75, 1.25, nx, ny, 'round', 0.27)
        K.relief('kadhel', x, y, nx, ny, -0.1, 0.16, [(u, z + v) for u, v in K.arch_band(1.35, 1.65, 0.95, 1.45, 'round')])
        K.relief('kadhel', x, y, nx, ny, -0.1, 0.22, [(-0.62, z - 0.16), (0.62, z - 0.16), (0.62, z - 0.02), (-0.62, z - 0.02)])


def mashrabiya(x, y, z, nx, ny, w=1.5):
    """A blue latticed bay on its bracket under a little roof."""
    K.side_prism('grille', x, y, nx, ny, w, [(-0.05, z), (0.7, z), (0.7, z + 1.5), (-0.05, z + 1.5)])
    K.side_prism('blue', x, y, nx, ny, w + 0.1, [(-0.05, z - 0.5), (0.12, z - 0.5), (0.78, z - 0.02), (-0.05, z - 0.02)])
    K.side_prism('blue', x, y, nx, ny, w + 0.25, [(-0.05, z + 1.48), (0.9, z + 1.48), (0.9, z + 1.62), (0.45, z + 1.85), (-0.05, z + 1.92)])


def bougainvillea(x, y, nx, ny, z0, z1, seed):
    """Bougainvillea climbing a wall from its foot, spreading as it rises and spilling over the top."""
    lr = random.Random(seed)
    K.box('wood', x + nx * 0.2 - 0.07, y + ny * 0.2 - 0.07, x + nx * 0.2 + 0.07, y + ny * 0.2 + 0.07, z0 - 0.1, z0 + 1.2)
    for k in range(int(5 * (z1 - z0))):
        t = lr.random() ** 0.7
        z = z0 + 0.6 + (z1 - z0) * t
        u = lr.uniform(-1.0, 1.0) * (0.3 + 0.7 * t)
        d = lr.uniform(0.15, 0.5)
        K.blob('bougain' if lr.random() < 0.72 else 'leaf', x - ny * u + nx * d, y + nx * u + ny * d, z, lr.uniform(0.26, 0.46), 0.85)


def small_dome(name, x, y, z, r, rise, drum=0.5):
    """A whitewashed dome on its square base and short octagonal drum, with a little finial."""
    K.box('white', x - r - 0.25, y - r - 0.25, x + r + 0.25, y + r + 0.25, z - 0.2, z + 0.45)
    lathe(name + 'Drum', M['sbWhite'], [(r * 1.06 * S, 0.0), (r * 1.06 * S, drum * S), (r * 1.12 * S, drum * S), (r * 1.12 * S, (drum + 0.15) * S)],
          PL.p(x, y, z + 0.4), segs=8)
    prof = [(r * math.cos(a) * S, (drum + 0.15 + rise * math.sin(a)) * S) for a in [math.pi / 2 * k / 10 for k in range(10)]] + [(0.0, (drum + 0.15 + rise) * S)]
    lathe(name, M['sbWhite'], prof, PL.p(x, y, z + 0.4), segs=32, smooth=True)
    K.blob('kadhel', x, y, z + 0.4 + drum + 0.15 + rise + 0.12, 0.16, 1.4)


def house(x0, x1, y0, depth, lv, h, seed, open_left=False, zb=None):
    """A whitewashed house facing down the hill, flat-roofed behind its parapet: its door, its windows
    behind grilles or shutters, a mashrabiya now and then upstairs, perhaps a dome or a stair-head on the
    roof, perhaps bougainvillea at a corner."""
    lr = random.Random(seed)
    y1 = y0 + depth
    zt = lv + h
    K.box('white', x0, y0, x1, y1, (lv if zb is None else zb) - 0.6, zt)
    K.band('white', sq((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0), zt - 0.1, zt + 0.5, 0.12)
    w = x1 - x0
    n = max(1, int(w / 2.4))
    us = [x0 + w * (i + 0.5) / n for i in range(n)]
    di = lr.randrange(n)
    mi = (di + 1) % n if n > 1 and lr.random() < 0.55 else -1
    for i, u in enumerate(us):
        if i == di:
            door(u, y0, lv, 0.0, -1.0)
        else:
            window(u, y0, lv + 1.0, lr.choice(('grille', 'grille', 'shutters')), 0.0, -1.0)
        if h > 6.0:
            if i == mi:
                mashrabiya(u, y0, lv + 3.9, 0.0, -1.0)
            else:
                window(u, y0, lv + 4.2, lr.choice(('shutters', 'arch', 'shutters')), 0.0, -1.0)
    if open_left and depth > 4.0:
        window(x0, y0 + depth / 2, lv + (4.2 if h > 6.0 else 1.0), 'shutters', -1.0, 0.0)
    roll = lr.random()
    if roll < 0.28 and w > 4.5:
        small_dome(f'dome{seed}', x0 + w * lr.uniform(0.35, 0.65), y0 + depth * 0.55, zt, 1.25, 1.35)
    elif roll < 0.6:
        sx = x1 - 2.6 if lr.random() < 0.5 else x0 + 0.4
        K.box('white', sx, y1 - 3.0, sx + 2.2, y1 - 0.5, zt - 0.1, zt + 2.5)
        K.band('white', sq(sx + 1.1, y1 - 1.75, 2.2, 2.5), zt + 2.4, zt + 2.7, 0.1)
        K.opening('blue', sx + 1.1, y1 - 3.0, zt, 0.9, 1.95, 0.0, -1.0, 'rect', 0.2)
    if lr.random() < 0.38:
        cx = x0 + 0.55 if lr.random() < 0.5 else x1 - 0.55
        bougainvillea(cx, y0, 0.0, -1.0, lv, zt + 0.4, seed + 1)
    return zt


# ------------------------------------------------------------------ the terraces of houses
RESERVED = {0: [(MX0 - 0.4, MX1 + 0.4), (12.6, 23.8)], 1: [(MX0 - 0.4, MX1 + 0.4)], 2: [(MX0 - 0.4, MX1 + 0.4)], 3: [(-11.0, 14.6)], 4: [(-19.4, -9.6)]}
R2 = PL.reach - 2.6
for k, (F, lv) in enumerate(ROWS):
    xl = math.sqrt(R2 ** 2 - max(F * F, (F + 6.4) ** 2))
    x = -xl
    first = True
    while x < xl - 3.0:
        x1 = min(x + rng.uniform(5.0, 8.0), xl)
        blocked = False
        for a, b in RESERVED.get(k, []):
            if x < b and x1 > a:
                if x < a - 3.0:
                    x1 = a
                else:
                    x, blocked, first = b, True, True
                break
        if blocked:
            continue
        if x1 - x < 3.0:
            x = x1 + 0.5
            continue
        y0 = F + rng.uniform(0.0, 0.9)
        h = rng.choice((4.2, 4.6, 7.0, 7.4, 7.2)) + rng.uniform(-0.25, 0.25)
        depth = F + 6.1 - y0 if k < 4 else rng.uniform(5.0, 6.4) - (y0 - F)                # backed against the terrace wall behind
        house(x, x1, y0, depth, lv, h, 1000 + 50 * k + int(x + 50), open_left=first)
        alley = rng.random() < 0.3
        first = alley
        x = x1 + (rng.uniform(1.4, 2.0) if alley else 0.0)

# ------------------------------------------------------------------ the main street's flights of steps, the promenade's wall
for k in range(3):
    F, lv = ROWS[k]
    for i in range(8):
        ys = F + 0.8 * i
        K.box('stair', MX0, ys, MX1, ys + 0.82, lv - 0.3, lv + 0.3125 * (i + 1))
        K.box('kadhel', MX0 - 0.02, ys - 0.02, MX1 + 0.02, ys + 0.1, lv + 0.3125 * (i + 1) - 0.08, lv + 0.3125 * (i + 1) + 0.02)
xs = [-40.0 + 1.5 * i for i in range(54)]
for xa, xb in zip(xs, xs[1:]):
    if 12.5 < xa < 23.6:
        continue
    ya, yb = cliff_top(xa) + 0.45, cliff_top(xb) + 0.45
    if PL.r(xa, ya) < PL.reach - 1.6 and PL.r(xb, yb) < PL.reach - 1.6:
        K.turned_box('white', (xa + xb) / 2, (ya + yb) / 2, math.hypot(xb - xa, yb - ya) + 0.05, 0.4, ROWS[0][1] - 0.5, ROWS[0][1] + 0.75 + 0.01 * (xa % 3), math.atan2(yb - ya, xb - xa))


def lantern(x, y, z, h=3.6):
    K.box('iron', x - 0.07, y - 0.07, x + 0.07, y + 0.07, z - 0.1, z + h)
    K.box('iron', x - 0.22, y - 0.22, x + 0.22, y + 0.22, z + h, z + h + 0.08)
    K.blob('glass', x, y, z + h + 0.3, 0.22, 1.3)
    K.box('iron', x - 0.2, y - 0.2, x + 0.2, y + 0.2, z + h + 0.55, z + h + 0.65)


for x in (-28.0, -16.0, 2.0, 28.0):
    lantern(x, cliff_top(x) + 1.2, ROWS[0][1])

# ------------------------------------------------------------------ the Café des Délices: its house on the cliff top, its terraces down the cliff
L0 = ROWS[0][1]
K.box('white', 13.2, -17.6, 23.2, -12.2, L0 - 0.6, L0 + 4.6)
K.band('white', sq(18.2, -14.9, 10.0, 5.4), L0 + 4.5, L0 + 5.1, 0.12)
for u in (14.8, 17.0, 19.4, 21.6):
    window(u, -17.6, L0 + 1.0, 'arch', 0.0, -1.0)
door(18.2, -17.6, L0, 0.0, -1.0)
small_dome('delicesDome', 20.4, -14.2, L0 + 4.6, 1.4, 1.5)
for k, (x0, x1, yf, yb, lv) in enumerate(TERR):
    K.box('white', x0, yf, x1, yb, lv - 3.5, lv)
    K.box('kadhel', x0 - 0.08, yf - 0.08, x1 + 0.08, yf + 0.3, lv - 0.05, lv + 0.06)
    for (ax, ay), (bx, by) in (((x0, yf), (x1, yf)), ((x0, yf), (x0, yb)), ((x1, yf), (x1, yb))):
        L = math.hypot(bx - ax, by - ay)
        n = int(L / 1.0)
        for i in range(n + 1):
            px, py = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            K.box('blue', px - 0.05, py - 0.05, px + 0.05, py + 0.05, lv, lv + 1.0)
        K.turned_box('blue', (ax + bx) / 2, (ay + by) / 2, L + 0.1, 0.09, lv + 0.95, lv + 1.05, math.atan2(by - ay, bx - ax))
        K.turned_box('blue', (ax + bx) / 2, (ay + by) / 2, L + 0.05, 0.05, lv + 0.5, lv + 0.56, math.atan2(by - ay, bx - ax))
    for i, tx in enumerate([x0 + 1.6 + 2.2 * j for j in range(int((x1 - x0 - 2.0) / 2.2))]):
        ty = yf + 1.3
        lathe(f'table{k}{i}', M['sbWhite'], [(0.12 * S, 0.0), (0.08 * S, 0.7 * S), (0.42 * S, 0.7 * S), (0.42 * S, 0.78 * S), (0.0, 0.78 * S)], PL.p(tx, ty, lv), segs=12)
        if i % 2 == 0:
            K.box('wood', tx - 0.04, ty - 0.04, tx + 0.04, ty + 0.04, lv, lv + 2.4)
            lathe(f'parasol{k}{i}', M['sbCanvas'], [(1.2 * S, 0.0), (0.0, 0.5 * S)], PL.p(tx, ty, lv + 2.1), segs=8)
        for s in (-1, 1):
            K.box('blue', tx + s * 0.65 - 0.18, ty - 0.18, tx + s * 0.65 + 0.18, ty + 0.18, lv, lv + 0.45)

# ------------------------------------------------------------------ the Café des Nattes up its stair at the head of the main street
L3 = ROWS[3][1]
FL = L3 + 2.5
for i in range(8):
    ys = 9.0 + 0.5 * i
    K.box('stair', -7.5, ys, -5.0, ys + 0.52, L3 - 0.3, L3 + 0.3125 * (i + 1))
    K.box('kadhel', -7.52, ys - 0.02, -4.98, ys + 0.08, L3 + 0.3125 * (i + 1) - 0.08, L3 + 0.3125 * (i + 1) + 0.02)
for xa in (-7.9, -4.6):
    K.prism_x('white', xa - 0.2, xa + 0.2, [(9.0, L3 - 0.3), (13.0, L3 - 0.3), (13.0, FL + 0.9), (9.0, L3 + 0.9)])
K.box('stair', -8.4, 13.0, -4.1, 14.2, L3 - 0.3, FL)
for xa, xb in ((-10.6, -8.4), (-4.1, -2.4)):
    K.box('white', xa, 13.0, xb, 19.6, L3 - 0.6, L3 + 7.0)
K.box('white', -8.4, 14.2, -4.1, 19.6, L3 - 0.6, L3 + 7.0)
K.band('white', sq(-6.5, 16.3, 8.2, 6.6), L3 + 6.9, L3 + 7.5, 0.12)
K.box('white', -8.6, 12.9, -3.9, 14.2, FL + 2.8, FL + 3.25)
for cx in (-8.0, -4.5):                                              # the porch's banded columns
    for j in range(8):
        bmesh.ops.create_cone(K.bm('green' if j % 2 else 'white'), cap_ends=True, segments=14, radius1=0.2 * S, radius2=0.2 * S, depth=0.35 * S,
                              matrix=Matrix.Translation(PL.p(cx, 13.25, FL + 0.175 + 0.35 * j)))
    K.box('kadhel', cx - 0.28, 13.0, cx + 0.28, 13.5, FL - 0.02, FL + 0.12)
door(-6.25, 14.2, FL, 0.0, -1.0, role='green', w=1.3, h=2.5)
for u in (-9.5, -3.25):
    window(u, 13.0, FL + 0.6, 'arch', 0.0, -1.0)
    window(u, 13.0, L3 + 0.6, 'grille', 0.0, -1.0)
mashrabiya(-10.6, 16.0, FL + 1.0, -1.0, 0.0, w=1.8)
bougainvillea(-2.7, 13.0, 0.0, -1.0, L3, L3 + 6.6, 77)

# ------------------------------------------------------------------ the mosque and zaouia of Sidi Bou Said, its minaret
QX0, QX1, QY0, QY1 = 4.3, 14.2, 12.6, 19.8
K.box('white', QX0, QY0, QX1, QY1, L3 - 0.6, L3 + 5.6)
K.band('kadhel', sq((QX0 + QX1) / 2, (QY0 + QY1) / 2, QX1 - QX0, QY1 - QY0), L3 - 0.6, L3 + 0.6, 0.1)
K.band('white', sq((QX0 + QX1) / 2, (QY0 + QY1) / 2, QX1 - QX0, QY1 - QY0), L3 + 5.5, L3 + 5.9, 0.15)
K.merlons(sq((QX0 + QX1) / 2, (QY0 + QY1) / 2, QX1 - QX0 + 0.1, QY1 - QY0 + 0.1), L3 + 5.9, closed=True, w=0.45, h=0.45, step=0.9, depth=0.2, role='white')
door(7.4, QY0, L3, 0.0, -1.0, role='green', w=1.4, h=2.8)
for u in (10.2, 12.6):
    window(u, QY0, L3 + 1.4, 'arch', 0.0, -1.0)
window(QX0, 17.6, L3 + 1.6, 'arch', -1.0, 0.0)
small_dome('zaouiaDome', 9.8, 16.6, L3 + 5.6, 2.2, 2.5, drum=0.9)
small_dome('zaouiaDome2', 12.7, 18.3, L3 + 5.6, 1.0, 1.1)
MXA, MYA, MW = 2.6, 14.3, 3.2
MZ = L3 + 15.0
SHAFT = sq(MXA, MYA, MW)
K.box('white', MXA - MW / 2, MYA - MW / 2, MXA + MW / 2, MYA + MW / 2, L3 - 0.6, MZ)
K.band('kadhel', SHAFT, L3 - 0.6, L3 + 0.6, 0.1)
for z in (L3 + 5.6, L3 + 10.4):
    K.string_course('kadhel', SHAFT, z, out=0.12, h=0.25)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    fx, fy = MXA + nx * MW / 2, MYA + ny * MW / 2
    K.opening('shade', fx, fy, L3 + 2.2, 0.45, 1.2, nx, ny, 'round', 0.16)
    for u in (-0.6, 0.6):
        K.opening('shade', fx - ny * u, fy + nx * u, L3 + 6.4, 0.5, 3.0, nx, ny, 'round', 0.14)
        K.relief('kadhel', fx - ny * u, fy + nx * u, nx, ny, -0.1, 0.12, [(a, L3 + 6.4 + b) for a, b in K.arch_band(0.8, 3.15, 0.5, 3.0, 'round')])
    K.opening('shade', fx, fy, L3 + 11.4, 0.6, 1.9, nx, ny, 'round', 0.16)
    K.relief('kadhel', fx, fy, nx, ny, -0.1, 0.12, [(a, L3 + 11.4 + b) for a, b in K.arch_band(1.0, 2.1, 0.6, 1.9, 'round')])
K.band('kadhel', SHAFT, MZ - 0.7, MZ - 0.35, 0.3)                    # the balcony on its corbels
K.band('kadhel', SHAFT, MZ - 0.35, MZ, 0.62)
K.band('white', offset_outline(SHAFT, 0.44), MZ, MZ + 0.95, 0.18)
K.merlons(offset_outline(SHAFT, 0.53), MZ + 0.95, closed=True, w=0.34, h=0.38, step=0.75, depth=0.18, role='white')
LW = 2.1
K.box('white', MXA - LW / 2, MYA - LW / 2, MXA + LW / 2, MYA + LW / 2, MZ - 0.2, MZ + 3.6)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    fx, fy = MXA + nx * LW / 2, MYA + ny * LW / 2
    K.opening('shade', fx, fy, MZ + 0.6, 0.75, 1.9, nx, ny, 'round', 0.16)
    K.relief('kadhel', fx, fy, nx, ny, -0.1, 0.12, [(a, MZ + 0.6 + b) for a, b in K.arch_band(1.15, 2.1, 0.75, 1.9, 'round')])
K.cornice('kadhel', sq(MXA, MYA, LW), MZ + 3.75, out=0.28, h=0.45)
K.polygon_roof('greenTile', sq(MXA, MYA, LW + 0.5), (MXA, MYA, MZ + 5.6), MZ + 3.72)
K.box('gold', MXA - 0.05, MYA - 0.05, MXA + 0.05, MYA + 0.05, MZ + 5.4, MZ + 7.0)
for z, r in ((MZ + 5.85, 0.24), (MZ + 6.3, 0.18), (MZ + 6.68, 0.13)):
    K.blob('gold', MXA, MYA, z, r)
tube('crescent', M['sbGold'], [PL.p(MXA + 0.24 * math.cos(a), MYA, MZ + 7.15 + 0.24 * math.sin(a)) for a in [math.radians(-50.0 + 280.0 * k / 14) for k in range(15)]], 0.045 * S)

# ------------------------------------------------------------------ the lighthouse in its walled garden at the top
L4 = ROWS[4][1]
LX, LY = LIGHT
for xa, xb in ((LX - 4.2, LX - 1.0), (LX + 1.0, LX + 4.2)):            # its garden wall, the gate between two piers
    K.box('white', xa, LY - 3.2, xb, LY - 2.8, L4 - 0.5, L4 + 1.2)
for xa in (LX - 1.3, LX + 1.0):
    K.box('white', xa, LY - 3.3, xa + 0.3, LY - 2.7, L4 - 0.5, L4 + 1.7)
K.box('white', LX - 4.2, LY + 2.8, LX + 4.2, LY + 3.2, L4 - 0.5, L4 + 1.25)
for xa in (LX - 4.2, LX + 3.8):
    K.box('white', xa, LY - 3.2, xa + 0.4, LY + 3.2, L4 - 0.5, L4 + 1.15)
LT = L4 + 11.0
lathe('lightTower', M['sbWhite'], [(1.8 * S, 0.0), (1.8 * S, 0.9 * S), (1.6 * S, 1.0 * S), (1.35 * S, 11.6 * S), (0.0, 11.6 * S)], PL.p(LX, LY, L4 - 0.6), segs=32, smooth=True)
lathe('lightGallery', M['sbKadhel'], [(1.25 * S, 0.0), (2.05 * S, 0.25 * S), (2.05 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(LX, LY, LT - 0.3), segs=32)
for k in range(16):
    a = 2 * math.pi * k / 16
    K.box('iron', LX + 1.9 * math.cos(a) - 0.04, LY + 1.9 * math.sin(a) - 0.04, LX + 1.9 * math.cos(a) + 0.04, LY + 1.9 * math.sin(a) + 0.04, LT + 0.2, LT + 1.1)
lathe('lightRail', M['sbIron'], [(1.88 * S, 0.0), (1.96 * S, 0.0), (1.96 * S, 0.08 * S), (1.88 * S, 0.08 * S)], PL.p(LX, LY, LT + 1.05), segs=32)
lathe('lightLantern', M['sbGlass'], [(1.0 * S, 0.0), (1.0 * S, 1.7 * S), (0.0, 1.7 * S)], PL.p(LX, LY, LT + 0.2), segs=16)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.box('iron', LX + 1.02 * math.cos(a) - 0.05, LY + 1.02 * math.sin(a) - 0.05, LX + 1.02 * math.cos(a) + 0.05, LY + 1.02 * math.sin(a) + 0.05, LT + 0.2, LT + 1.9)
lathe('lightCap', M['sbIron'], [(1.25 * S, 0.0)] + [(1.25 * math.cos(a) * S, 0.9 * math.sin(a) * S) for a in [math.pi / 2 * k / 8 for k in range(1, 8)]] + [(0.0, 0.9 * S)],
      PL.p(LX, LY, LT + 1.9), segs=24, smooth=True)
K.blob('iron', LX, LY, LT + 2.95, 0.2)
door(LX, LY - 1.62, L4, 0.0, -1.0, studs=False, w=0.9, h=2.1)
for z in (L4 + 4.5, L4 + 8.0):
    K.opening('shade', LX, LY - 1.48, z, 0.45, 0.8, 0.0, -1.0, 'round', 0.2)


# ------------------------------------------------------------------ palms, pines, prickly pears, scrub on the cliff
def leaf(bm, x, y, z, a, length, lift, droop, width, serrate=0.0, rows=10):
    """A frond: a strip folded down its middle, rising from the top and arching over and down;
    `serrate` cuts its edges into leaflets."""
    ca, sa = math.cos(a), math.sin(a)
    rows_v = []
    for i in range(rows + 1):
        t = i / rows
        r = length * t
        zc = z + lift * math.sin(math.pi * t * 0.8) - droop * t * t
        w = width * math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7 + 0.05
        w *= 1.0 - serrate * (i % 2)
        rows_v.append([bm.verts.new(PL.p(x + ca * r - sa * s * w, y + sa * r + ca * s * w, zc + (0.14 if s == 0 else -0.06))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows_v, rows_v[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


def palm(x, y, z, h, lean, a_lean, seed):
    """A date palm: its trunk curving as it leans, ringed with old leaf bases, the crown and its fronds in
    two greens cut into leaflets."""
    lr = random.Random(seed)
    ca, sa = math.cos(a_lean), math.sin(a_lean)
    rings_ = []
    for i in range(15):
        t = i / 14
        cx, cy = x + lean * t ** 1.7 * ca, y + lean * t ** 1.7 * sa
        r = 0.34 - 0.06 * t + 0.14 * (1 - t) ** 8
        rings_.append([tuple(PL.p(cx + r * math.cos(2 * math.pi * k / 12), cy + r * math.sin(2 * math.pi * k / 12), z - 0.2 + (h + 0.2) * t)) for k in range(12)])
    loft(f'palmTrunk{seed}', M['sbTrunk'], rings_)
    tx, ty = x + lean * ca, y + lean * sa
    lathe(f'palmCrown{seed}', M['sbCrown'], [(0.34 * S, 0.0), (0.48 * S, 0.5 * S), (0.34 * S, 1.0 * S), (0.0, 1.2 * S)], PL.p(tx, ty, z + h - 0.6), segs=12, smooth=True)
    for f in range(16):
        leaf(FRONDS[f % 2], tx, ty, z + h + 0.3, 2 * math.pi * f / 16 + seed, lr.uniform(3.4, 4.0), lr.uniform(0.9, 1.3), lr.uniform(2.2, 2.9), 0.6, serrate=0.35)
    for f in range(5):
        leaf(FRONDS[0], tx, ty, z + h + 0.5, 2 * math.pi * (f + 0.5) / 5 + seed, 2.4, 1.8, 0.5, 0.5, serrate=0.35)


def pine(x, y, z, h, seed):
    """An Aleppo pine: its crooked trunk and its broken umbrella of dark crowns."""
    lr = random.Random(seed)
    a, lean = lr.uniform(0, 2 * math.pi), lr.uniform(0.6, 1.6)
    tx, ty = x + lean * math.cos(a), y + lean * math.sin(a)
    tube(f'pine{seed}', M['sbBark'], [PL.p(x, y, z - 0.3), PL.p(x + 0.4 * lean * math.cos(a), y + 0.4 * lean * math.sin(a), z + h * 0.5), PL.p(tx, ty, z + h * 0.85)], 0.2 * S)
    for k in range(9):
        b, d = lr.uniform(0, 2 * math.pi), lr.uniform(0.0, 1.9)
        K.blob('pine', tx + d * math.cos(b), ty + d * math.sin(b), z + h + lr.uniform(-0.5, 0.4) - 0.15 * d, lr.uniform(0.9, 1.4), 0.5)


def cactus(x, y, z, seed):
    """A prickly pear: its pads in a clump."""
    lr = random.Random(seed)
    pads = [(x, y, z + 0.35)]
    for k in range(8):
        px, py, pz = lr.choice(pads)
        b = lr.uniform(0, 2 * math.pi)
        pads.append((px + 0.32 * math.cos(b), py + 0.32 * math.sin(b), pz + lr.uniform(0.22, 0.42)))
    for px, py, pz in pads:
        K.blob('cactus', px, py, pz, 0.3, 1.5)


for k, (x, y, z, h, lean, a) in enumerate(((-30.5, -20.4, L0, 8.5, 0.9, 2.6), (26.6, -20.0, L0, 9.0, 1.0, 0.4), (16.6, 22.2, L3, 8.8, 0.8, 1.0),
                                           (-21.0, 30.5, L4, 8.0, 1.0, 2.2), (6.0, 33.0, L4 + 0.3, 9.0, 0.8, 0.5))):
    palm(x, y, z, h, lean, a, 90 + k)
for k, (x, y) in enumerate(((-10.0, 34.0), (14.0, 32.0), (-26.0, 26.5), (24.0, 26.0), (0.0, 37.5), (-17.0, 35.0), (20.0, 33.5))):
    if PL.r(x, y) < PL.reach - 3.4:
        pine(x, y, gh(x, y), rng.uniform(5.0, 6.5), 120 + k)
for k, x in enumerate((-29.0, -21.5, -12.0, -1.5, 28.5)):                       # Aleppo pines low on the cliff
    y = shore(x) + (cliff_top(x) - shore(x)) * 0.33
    if PL.r(x, y) < PL.reach - 3.4:
        pine(x, y, gh(x, y), rng.uniform(4.0, 5.0), 140 + k)
for k in range(70):
    x = rng.uniform(-36.0, 36.0)
    t = rng.uniform(0.2, 0.9)
    y = shore(x) + (cliff_top(x) - shore(x)) * t
    if PL.r(x, y) < PL.reach - 2.0 and in_terr(x, y) is None and not 11.8 < x < 24.4:
        if k % 3 == 0:
            cactus(x, y, gh(x, y), 200 + k)
        else:
            for j in range(3):
                K.blob('leaf', x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.4, 0.4), gh(x, y) + 0.2, rng.uniform(0.35, 0.6), 0.6)
for k in range(70):
    x = rng.uniform(-38.0, 38.0)
    y = shore(x) + rng.uniform(-0.6, 1.6)
    if PL.r(x, y) < PL.reach - 1.0:
        K.blob('rock', x, y, gh(x, y) - 0.1, rng.uniform(0.3, 0.75), 0.55)


# ------------------------------------------------------------------ boats in the gulf
def boat(name, x, y, heading, length, width, depth, body, stripe):
    """A fishing boat afloat: its hull with sheer and keel rising to the bow, a stripe along each gunwale,
    two thwarts, a stem post and a pair of oars."""
    ca, sa = math.cos(heading), math.sin(heading)
    N = 14
    hull, sides = [], ([], [])
    for i in range(N + 1):
        t = i / N
        if t < 0.45:
            hw = width / 2 * (0.74 + 0.26 * math.sin(math.pi / 2 * t / 0.45))
        else:
            hw = width / 2 * max(0.04, math.sqrt(max(0.0, 1.0 - ((t - 0.45) / 0.55) ** 2)))
        u = -length / 2 + length * t
        cx, cy = x + ca * u, y + sa * u
        base = SEA - 0.22
        zk = base + 0.35 * depth * max(0.0, (t - 0.6) / 0.4) ** 2
        zg = base + depth + 0.3 * depth * t ** 3
        th = min(0.06, hw * 0.5)
        zm = (zk + zg) / 2
        sec = [(-hw, zg), (-hw * 0.96, zm), (-hw * 0.62, zk), (hw * 0.62, zk), (hw * 0.96, zm), (hw, zg),
               (hw - th, zg), (hw * 0.96 - th, zm + th * 0.3), (hw * 0.62 - th, zk + th), (-hw * 0.62 + th, zk + th), (-hw * 0.96 + th, zm + th * 0.3), (-hw + th, zg)]
        hull.append([tuple(PL.p(cx - sa * v, cy + ca * v, zz)) for v, zz in sec])
        for j, s in enumerate((-1, 1)):
            sides[j].append([tuple(PL.p(cx - sa * s * v, cy + ca * s * v, zz)) for v, zz in ((hw + 0.025, zg + 0.03), (hw * 0.985 + 0.025, zg - 0.22),
                                                                                               (hw * 0.985 - 0.01, zg - 0.22), (hw - 0.01, zg + 0.03))])
        if i in (4, 8):
            K.turned_box('wood', cx, cy, 0.24, 2 * hw - 0.08, zg - 0.26, zg - 0.17, heading)
        if i == 6:
            for s in (-0.18, 0.18):
                K.turned_box('oar', cx - sa * s, cy + ca * s, length * 0.72, 0.08, zg - 0.17, zg - 0.11, heading + s * 0.15)
        if i == N:
            K.turned_box('wood', cx - ca * 0.05, cy - sa * 0.05, 0.14, 0.12, zg - 0.3, zg + 0.28, heading)
    loft(name, M[body], hull, smooth=False)
    for j in range(2):
        loft(f'{name}Stripe{j}', M[stripe], sides[j], smooth=False)


boat('boatA', -9.0, -36.0, 0.35, 4.6, 1.5, 0.7, 'sbBoatWhite', 'sbBoatBlue')
boat('boatB', 3.0, -38.0, 2.9, 4.4, 1.45, 0.68, 'sbBoatBlue', 'sbBoatYellow')
boat('boatC', 9.5, -35.4, 0.15, 4.2, 1.4, 0.66, 'sbBoatYellow', 'sbBoatBlue')

finish('fronds', FRONDS[0], M['sbFrond'], smooth_all=True)
finish('frondsLight', FRONDS[1], M['sbFrondLight'], smooth_all=True)

# ------------------------------------------------------------------ people
SPOTS = [(x, cliff_top(x) + 2.0, L0) for x in (-33.0, -24.0, -19.5, -11.0, -2.0, 6.0, 9.5, 25.0, 31.0)]
SPOTS += [(-6.6, -15.0, street_z(-15.0) + 0.15), (-5.6, -5.2, street_z(-5.2) + 0.15), (-6.9, 4.8, street_z(4.8) + 0.15), (-6.0, 9.8, L3 + 0.35)]
SPOTS += [(x, ROWS[k][0] - 1.8, ROWS[k][1]) for k, x in ((1, -20.0), (1, 6.0), (1, 24.0), (2, -14.0), (2, 15.0), (3, -20.0), (3, 18.0), (4, 4.0))]
SPOTS += [(15.5, -23.8, 5.0), (20.5, -23.6, 5.0), (17.0, -26.6, 3.0), (16.0, -29.0, 1.2), (2.0, 10.4, L3), (-6.3, 13.6, FL)]
K.people(SPOTS, PL.people_scale(), seed=877)
K.build({'white': M['sbWhite'], 'blue': M['sbBlue'], 'grille': M['sbGrille'], 'kadhel': M['sbKadhel'], 'stair': M['sbStair'], 'shade': M['sbShade'],
         'green': M['sbGreen'], 'greenTile': M['sbGreenTile'], 'gold': M['sbGold'], 'iron': M['sbIron'], 'glass': M['sbGlass'], 'wood': M['sbWood'],
         'bougain': M['sbBougain'], 'leaf': M['sbLeaf'], 'pine': M['sbPine'], 'cactus': M['sbCactus'], 'rock': M['sbRock'], 'oar': M['sbOar']})

# turned a little so the houses' fronts and the gulf face the camera
R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('sidi-bou-said')

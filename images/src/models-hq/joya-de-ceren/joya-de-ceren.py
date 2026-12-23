# Joya de Cerén in El Salvador, in the high-quality look (hq.py, parts.py), laid out in metres: the Maya
# village buried by the Loma Caldera's ash fourteen centuries ago, dug out in three pits whose cut walls
# show the ash in its pale and grey layers, each pit's near side graded down as a bank. In them, under
# the modern shelters of corrugated iron on steel posts, the houses' eroded clay platforms with their
# cracked floors and the worn stumps of their wattle-and-daub walls, the posts' stubs and holes: a
# household and its storehouse, and the big communal building with its pillars, step and bench; in
# front, open to the sky, the domed sweat bath of rough daub beside a small shrine. Round them the
# gravel paths of the visit, the mown lawn with a few shrubs, the milpas of maize in their rows, and
# trees kept back. The ground is one piece with the base, a low terrace of ash with the pits sunk in it.
# Run: blender -b --factory-startup -P joya-de-ceren.py -- joya-de-ceren-1024.png 1024 joya-de-ceren.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(590)
PL = Plan(0.075, origin=(-0.3, -1.0))
S = PL.S
M['jcClay'] = cavity(masonry('jcClay', '#b99d79', '#a08868', scale=1.0 / (0.32 * S), rough=0.95, vary='#ad916d'), 0.02, 0.5)
M['jcDaub'] = cavity(thatch('jcDaub', '#c9ad86', '#a68863', scale=170.0, streak=5.0, rough=0.95, bump=0.6), 0.02, 0.5)
M['jcDome'] = cavity(material('jcDome', '#c4a67f', 0.95, vary='#ab8e69', vary_scale=40, bump=0.9, bump_scale=90), 0.02, 0.5)
M['jcPost'] = material('jcPost', '#4e3e2f', 0.85, vary='#45362a', vary_scale=20)
M['jcHole'] = material('jcHole', '#3b3129', 0.95)
M['jcSteel'] = material('jcSteel', '#5a5f63', 0.45, metallic=0.5)
M['jcRoof'] = cavity(banded(material('jcRoof', '#a6aca9', 0.45, vary='#928e85', vary_scale=6, metallic=0.45), 'X', 0.314 / (0.15 * S), strength=0.9, profile='SIN'), 0.02, 0.5)
M['jcRidge'] = material('jcRidge', '#959b98', 0.4, metallic=0.5)
M['jcShade'] = material('jcShade', '#3e352c', 0.9)
M['jcStalk'] = material('jcStalk', '#93a552', 0.8)
M['jcLeaf'] = material('jcLeaf', '#5f9a3c', 0.75, vary='#6ea845', vary_scale=20)
M['jcTassel'] = material('jcTassel', '#d9c27c', 0.8)
M['jcTree'] = material('jcTree', '#3f7a36', 0.85, vary='#4c8a40', vary_scale=8, bump=0.3, bump_scale=90)
M['jcShrub'] = material('jcShrub', '#557f38', 0.85, vary='#4a7231', vary_scale=10, bump=0.4, bump_scale=120)
M['jcTrunk'] = material('jcTrunk', '#7d6d5c', 0.9, vary='#706150', vary_scale=10)

M['jcGrass'] = banded(striped('jcGrass', ['#7aa84c', '#6c9a43'], 'X', 0.314 / (5.0 * S), rough=0.9), 'Y', 0.314 / (0.3 * S), strength=0.12)
M['jcGravel'] = material('jcGravel', '#cdc1a6', 0.92, vary='#c2b69b', vary_scale=24, bump=0.4, bump_scale=400)
M['jcEarth'] = material('jcEarth', '#9f876a', 0.95, vary='#927b5f', vary_scale=14, bump=0.4, bump_scale=200)
M['jcAsh'] = cavity(layered('jcAsh', ['#e2ddd2', '#8f887e', '#d3c6aa', '#6f675e', '#c9c2b5', '#7f776c', '#ddd2bb', '#9a9285'], scale=0.314 / (0.4 * S),
                            distortion=1.6, rough=0.9, bump=0.5, bump_scale=160), 0.02, 0.5)
M['jcFloor'] = masonry('jcFloor', '#b3a086', '#a08e76', scale=1.0 / (0.5 * S), rough=0.95, vary='#a99679')
M['jcMilpa'] = banded(material('jcMilpa', '#76593f', 0.95, vary='#6b5039', vary_scale=10, bump=0.4, bump_scale=120), 'X', 0.314 / (0.5 * S), strength=0.6)

TOP = 1.7                                        # the ash terrace the village is sunk in
FLOOR = -1.0                                     # the pits' floor, the old ground
BATTER, BANK = 0.4, 2.7                          # the cut walls lean back a little; the near side is graded as a bank
PITS = {'A': (-14.2, 0.5, -2.4, 9.1), 'B': (0.0, -3.0, 13.6, 7.2), 'C': (-7.5, -14.5, 1.9, -6.4)}
SHELTERED = ('A', 'B')
MILPA = [(-14.5, -9.5, -9.5, -2.0), (3.5, -13.0, 11.5, -6.2)]
PATHS = [[(2.7, -22.0), (2.7, -5.0), (-1.2, -1.5), (-1.2, 12.0), (1.0, 20.0)], [(-16.5, -0.8), (-1.2, -1.5)], [(2.7, -5.0), (14.0, -5.0)]]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def rect_distance(x, y, x0, y0, x1, y1):
    """Metres outside a rectangle, less than nothing inside it."""
    dx, dy = max(x0 - x, 0.0, x - x1), max(y0 - y, 0.0, y - y1)
    if dx or dy:
        return math.hypot(dx, dy)
    return -min(x - x0, x1 - x, y - y0, y1 - y)


def path_distance(x, y):
    best = 1e9
    for path in PATHS:
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def g(x, y):
    """Metres over the base: the terrace, falling to the rim, and the pits cut in it."""
    z = TOP * smooth((PL.reach - 0.8 - PL.r(x, y)) / 1.6)
    for x0, y0, x1, y1 in PITS.values():
        if x0 < x < x1 and y0 < y < y1:
            cut = min(1.0, min(x - x0, x1 - x, y1 - y) / BATTER, (y - y0) / BANK)
            z = min(z, TOP + (FLOOR - TOP) * cut)
    return z


NAMES = ['jcGrass', 'jcGravel', 'jcAsh', 'jcFloor', 'jcMilpa', 'jcEarth']
GRASS, GRAVEL, ASH, PITFLOOR, MILPAM, EARTH = range(len(NAMES))


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    zm = z / S
    if any(rect_distance(mx, my, *pit) < 0.12 for pit in PITS.values()):
        return PITFLOOR if zm < FLOOR + 0.05 else ASH
    d = path_distance(mx, my)
    if d < 0.85:
        return GRAVEL
    if any(x0 < mx < x1 and y0 < my < y1 for x0, y0, x1, y1 in MILPA):
        return MILPAM
    if d < 1.5 and math.sin(mx * 1.7 + 0.4) * math.sin(my * 1.3) > 0.1:   # worn earth along the paths' edges
        return EARTH
    return GRASS


land = ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=340, segs=960)
K = Kit(PL)
Z = FLOOR                                        # the old ground, where the houses stand


def bump(x, y):
    return math.sin(x * 2.3 + y * 0.7) * math.sin(y * 1.9 - x * 0.5) + 0.5 * math.sin(x * 5.1 + y * 4.3)


def platform(x0, y0, x1, y1, h, step=None):
    """A house's platform of packed clay, its top worn uneven and its edges eroded round, the floor
    cracked; with its step at the front when given (x0, x1, depth)."""
    bm, rnd = K.bm('clay'), 0.35
    nx, ny = max(2, int((x1 - x0) / 0.3)), max(2, int((y1 - y0) / 0.3))

    def top(i, j):
        x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
        e = min(x - x0, x1 - x, y - y0, y1 - y)
        return PL.p(x, y, Z + h - rnd * (1.0 - smooth(e / rnd)) + 0.05 * bump(x, y) * smooth(e / rnd))
    grid = [[bm.verts.new(top(i, j)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    loop = [grid[i][0] for i in range(nx + 1)] + [grid[nx][j] for j in range(1, ny + 1)] + \
           [grid[i][ny] for i in range(nx - 1, -1, -1)] + [grid[0][j] for j in range(ny - 1, 0, -1)]
    foot = [bm.verts.new((v.co.x, v.co.y, PL.p(0, 0, Z - 0.1).z)) for v in loop]
    for k in range(len(loop)):
        bm.faces.new((loop[k], loop[k - 1], foot[k - 1], foot[k]))
    bm.faces.new(foot)
    if step:
        sx0, sx1, sd = step
        K.box('clay', sx0, y0 - sd, sx1, y0 + 0.3, Z - 0.1, Z + h * 0.45)


def wall(x0, y0, x1, y1, z, h, t=0.32, posts_at=()):
    """The worn stump of a wattle-and-daub wall: its top broken uneven and rounded at the ends, the
    posts of its frame standing out of it here and there."""
    length = math.hypot(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = (y1 - y0) / length, -(x1 - x0) / length
    n = max(3, int(length / 0.55))
    prof = [(-length / 2, z - 0.4), (length / 2, z - 0.4), (length / 2, z + h * 0.45), (length / 2 - 0.12, z + h * 0.62)]
    for k in range(n - 1, 0, -1):
        u = -length / 2 + length * k / n
        prof.append((u, z + h * (0.8 + 0.12 * math.sin(k * 1.3 + x0 * 3.0) + 0.04 * math.sin(k * 2.9 + y0))))
    prof += [(-length / 2 + 0.12, z + h * 0.6), (-length / 2, z + h * 0.42)]
    K.relief('daub', cx, cy, nx, ny, -t / 2, t / 2, prof)
    for f in posts_at:                                                 # the frame's posts, broken off above the daub
        px, py = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        K.box('post', px - 0.07, py - 0.07, px + 0.07, py + 0.07, z + h * 0.5, z + h * 1.05)


def holes(points, z):
    """Post holes left in a platform's floor."""
    for x, y in points:
        K.box('hole', x - 0.09, y - 0.09, x + 0.09, y + 0.09, z - 0.05, z + 0.08)


# ------------------------------------------------------------------ pit A: a household, its house and storehouse
platform(-13.4, 4.0, -7.4, 8.1, 0.9, step=(-11.4, -9.4, 0.6))
wall(-13.2, 7.85, -7.6, 7.85, Z + 0.85, 1.3, posts_at=(0.2, 0.55, 0.85))
wall(-13.15, 4.3, -13.15, 7.85, Z + 0.85, 1.1, posts_at=(0.4,))
wall(-7.65, 4.3, -7.65, 7.85, Z + 0.85, 1.1, posts_at=(0.5,))
wall(-13.15, 4.3, -11.6, 4.3, Z + 0.85, 0.7)
K.box('clay', -12.9, 6.6, -9.4, 7.6, Z + 0.8, Z + 1.3)                 # the bench along the back
holes([(-9.0, 4.3), (-8.2, 4.3), (-10.4, 5.6)], Z + 0.85)
platform(-6.4, 4.6, -3.4, 7.6, 0.7)
wall(-6.25, 7.45, -3.55, 7.45, Z + 0.65, 1.4, posts_at=(0.5,))
wall(-6.25, 4.75, -6.25, 7.45, Z + 0.65, 1.4)
wall(-3.55, 4.75, -3.55, 7.45, Z + 0.65, 1.4, posts_at=(0.3,))
wall(-6.25, 4.75, -5.4, 4.75, Z + 0.65, 1.2)
holes([(-4.4, 4.75), (-3.8, 4.75)], Z + 0.65)

# ------------------------------------------------------------------ pit B: the communal building, its pillars, step and bench
platform(0.8, 1.6, 9.8, 6.5, 1.1, step=(4.0, 6.6, 0.8))
wall(1.0, 6.25, 9.6, 6.25, Z + 1.05, 1.6, 0.36, posts_at=(0.15, 0.45, 0.75))
wall(0.95, 1.9, 0.95, 6.25, Z + 1.05, 1.4, 0.36, posts_at=(0.5,))
wall(9.65, 1.9, 9.65, 6.25, Z + 1.05, 1.4, 0.36)
for x in (2.2, 8.4):                                                   # its two front pillars, worn
    K.box('daub', x - 0.35, 1.75, x + 0.35, 2.45, Z + 1.0, Z + 2.3)
    K.box('daub', x - 0.28, 1.82, x + 0.28, 2.38, Z + 2.3, Z + 2.55)
K.box('clay', 1.3, 5.0, 9.2, 6.0, Z + 1.0, Z + 1.55)                    # the long bench inside
holes([(3.3, 1.9), (5.3, 3.2), (7.4, 1.9), (6.2, 4.6)], Z + 1.1)
platform(10.8, 2.2, 12.8, 5.8, 0.6)

# ------------------------------------------------------------------ pit C, open: the sweat bath and a shrine
platform(-6.7, -11.2, -2.7, -7.6, 0.4)
lathe('sweatBath', M['jcDome'], [(0.0, 0.0), (1.6 * S, 0.0), (1.62 * S, 0.5 * S), (1.45 * S, 1.2 * S), (1.15 * S, 1.75 * S), (0.65 * S, 2.15 * S), (0.0, 2.3 * S)],
      PL.p(-4.7, -9.4, Z + 0.3), segs=28, smooth=True, sx=1.0, sy=0.95)
K.opening('shade', -4.7, -10.95, Z + 0.35, 0.7, 0.85, 0.0, -1.0, 'arch', 0.4)
K.box('clay', -3.5, -11.0, -2.9, -10.3, Z + 0.3, Z + 0.85)              # the firebox beside its door
platform(-1.8, -11.0, 1.2, -7.9, 0.8, step=(-0.8, 0.2, 0.5))
wall(-1.65, -8.05, 1.05, -8.05, Z + 0.75, 1.3, posts_at=(0.5,))
wall(-1.65, -10.8, -1.65, -8.05, Z + 0.75, 1.1)
wall(1.05, -10.8, 1.05, -8.05, Z + 0.75, 1.1)

# ------------------------------------------------------------------ the shelters: corrugated iron on steel posts over the pits
for name in SHELTERED:
    x0, y0, x1, y1 = PITS[name]
    ra, rb = y0 + 1.5, y1 + 1.0
    xa, xb = x0 - 1.0, x1 + 1.0
    eave, ridge = TOP + 3.4, TOP + 4.6
    mid = (ra + rb) / 2
    K.prism_x('roof', xa, xb, [(ra, eave), (mid, ridge), (rb, eave), (rb, eave + 0.08), (mid, ridge + 0.08), (ra, eave + 0.08)])
    rise = (ridge - eave) / (mid - ra) * 0.35
    K.prism_x('ridge', xa - 0.05, xb + 0.05, [(mid - 0.35, ridge + 0.08 - rise + 0.02), (mid, ridge + 0.22), (mid + 0.35, ridge + 0.08 - rise + 0.02), (mid, ridge + 0.13)])
    for y in (ra, rb):                                                 # the gutters along the eaves
        K.box('steel', xa, y - 0.1, xb, y + 0.1, eave - 0.14, eave + 0.02)
    for y in (ra + 0.3, rb - 0.3):                                     # the beams under them
        K.box('steel', xa + 0.3, y - 0.11, xb - 0.3, y + 0.11, eave - 0.38, eave - 0.14)
    n = max(2, round((xb - xa) / 4.5))
    for k in range(n + 1):
        x = x0 - 0.5 + (x1 - x0 + 1.0) * k / n
        K.box('steel', x - 0.11, rb - 0.41, x + 0.11, rb - 0.19, TOP - 0.1, eave - 0.38)
    for x in (x0 - 0.5, x1 + 0.5):
        for y in (ra + 0.3, mid):
            K.box('steel', x - 0.11, y - 0.11, x + 0.11, y + 0.11, TOP - 0.1, eave - 0.38)

# ------------------------------------------------------------------ the milpa: maize in rows


def blade(x0, y0, z0, x1, y1, z1, w):
    """A maize leaf: a thin strip from the stalk out and up to its tip, its width level."""
    length = math.hypot(x1 - x0, y1 - y0)
    px, py = -(y1 - y0) / length * w / 2, (x1 - x0) / length * w / 2
    bm = K.bm('leaf')
    pts = [(x0 - px, y0 - py, z0), (x0 + px, y0 + py, z0), (x1, y1, z1)]
    add_prism(bm, [bm.verts.new(PL.p(*p)) for p in pts], [bm.verts.new(PL.p(qx, qy, qz - 0.04)) for qx, qy, qz in pts])


for x0, y0, x1, y1 in MILPA:
    for i in range(int((x1 - x0) / 0.9)):
        for j in range(int((y1 - y0) / 0.9)):
            x = x0 + 0.45 + i * 0.9 + rng.uniform(-0.1, 0.1)
            y = y0 + 0.45 + j * 0.9 + rng.uniform(-0.1, 0.1)
            if PL.r(x, y) > PL.reach - 3.0:
                continue
            h = rng.uniform(1.7, 2.2)
            K.box('stalk', x - 0.05, y - 0.05, x + 0.05, y + 0.05, TOP - 0.05, TOP + h)
            a0 = rng.uniform(0, 2 * math.pi)
            for k in range(4):
                a = a0 + k * math.pi / 2 + rng.uniform(-0.3, 0.3)
                z = TOP + h * (0.3 + 0.16 * k)
                blade(x, y, z, x + 0.7 * math.cos(a), y + 0.7 * math.sin(a), z + 0.35, 0.15)
            K.box('tassel', x - 0.07, y - 0.07, x + 0.07, y + 0.07, TOP + h, TOP + h + 0.3)

# ------------------------------------------------------------------ trees kept back, low shrubs on the lawn, people on the paths
for x, y, r in ((-8.0, 13.5, 2.0), (6.5, 11.5, 2.2), (15.5, -6.0, 1.8), (8.5, -16.0, 1.5)):
    cylinder(f'trunk{x:+.0f}', M['jcTrunk'], 0.28 * S, 4.2 * S, PL.p(x, y, TOP - 0.1), segs=10)
    K.blob('tree', x, y, TOP + 4.3 + r * 0.4, r, 0.8)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        K.blob('tree', x + r * 0.75 * math.cos(a), y + r * 0.75 * math.sin(a), TOP + 3.9 + 0.3 * (k % 2), r * 0.7, 0.8)
shrubs = 0
for _ in range(400):
    if shrubs >= 14:
        break
    x, y = PL.ox + rng.uniform(-PL.reach, PL.reach), PL.oy + rng.uniform(-PL.reach, PL.reach)
    if PL.r(x, y) > PL.reach - 3.2 or path_distance(x, y) < 1.8:
        continue
    if any(rect_distance(x, y, *pit) < 2.0 for pit in PITS.values()) or any(rect_distance(x, y, *m) < 1.2 for m in MILPA):
        continue
    shrubs += 1
    K.blob('shrub', x, y, TOP + 0.25, rng.uniform(0.45, 0.75), 0.7)

K.people([(2.7, -17.0, TOP), (2.9, -9.5, TOP), (-1.2, 4.0, TOP), (-8.0, -1.0, TOP), (8.0, -5.1, TOP), (-1.0, 9.5, TOP), (12.0, -5.0, TOP)],
         PL.people_scale(1.0), seed=590)
K.build({'clay': M['jcClay'], 'daub': M['jcDaub'], 'post': M['jcPost'], 'hole': M['jcHole'], 'steel': M['jcSteel'], 'roof': M['jcRoof'],
         'ridge': M['jcRidge'], 'shade': M['jcShade'], 'stalk': M['jcStalk'], 'leaf': M['jcLeaf'], 'tassel': M['jcTassel'], 'tree': M['jcTree'],
         'shrub': M['jcShrub']})
render('joya-de-ceren')

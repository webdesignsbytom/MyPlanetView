# Khami in the high-quality look (hq.py, parts.py), laid out in metres: the Hill Ruin of the Torwa
# kingdom's capital near Bulawayo, Zimbabwe, built after Great Zimbabwe: its platforms raised one
# behind and above another on retaining walls of small dressed granite blocks laid without mortar,
# each wall battered back as it rises and decorated along its top, the great front wall with its
# chequer band of blocks and voids, the wall above with herringbone, the highest with a cord of
# leaning blocks; the straight stone stairs between low cheek walls climbing to each platform; on
# the platforms the round daga floors of the huts with the stubs of their walls; the green savanna
# round it, msasa trees in their bronze and green, the earth path up to the stairs, and visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P khami.py -- khami-1024.png 1024 khami.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.065, origin=(0.0, 2.0))
S = PL.S
# the platforms: centre, half sizes, their outline's ripple, the top's level, the wall's batter, its foot
P1 = (0.0, 3.5, 19.0, 12.5, 0.4, 5.5, 0.35, 0.0)
P2 = (-4.0, 8.0, 11.0, 7.5, 1.7, 8.6, 0.25, 5.5)
P3 = (8.5, 9.0, 6.5, 5.0, 2.9, 10.6, 0.25, 5.5)
TERRACES = [P3, P2, P1]                                # highest first
FALL = -2.25                                           # where the front wall has fallen, as an angle round it


M['khGranite'] = cavity(ashlar('khGranite', '#b1a794', '#d3ccbf', '#bfb5a2', 0.5, 0.22, S), 0.03, 0.45)
M['khSavanna'] = material('khSavanna', '#7f8a45', 0.95, vary='#8d9750', vary_scale=40, bump=0.4, bump_scale=700)
M['khPath'] = material('khPath', '#a8865e', 0.95, vary='#9a7a54', vary_scale=60, bump=0.3, bump_scale=400)
M['khRubble'] = rubble('khRubble', '#a9a08e', '#7a7365', 0.45, 0.25, S, vary='#bab09c')
M['khBoulder'] = cavity(material('khBoulder', '#6f695d', 0.85, vary='#7d7668', vary_scale=10, bump=0.6, bump_scale=160), 0.04, 0.55)
M['khDaga'] = material('khDaga', '#b98a5c', 0.95, vary='#ad7f52', vary_scale=40, bump=0.3, bump_scale=300)
M['khDagaWall'] = cavity(material('khDagaWall', '#a87a4e', 0.9, vary='#9c6f45', vary_scale=30, bump=0.3, bump_scale=260), 0.02, 0.5)
M['khMsasa'] = material('khMsasa', '#a5582f', 0.7, vary='#b8693a', vary_scale=60, bump=0.4, bump_scale=300)
M['khMsasaGreen'] = material('khMsasaGreen', '#5f7f34', 0.7, vary='#6f8f40', vary_scale=60, bump=0.4, bump_scale=300)


# ------------------------------------------------------------------ the platforms' outlines
def ripple(tr, t):
    return 1.0 + 0.05 * math.sin(3 * t + tr[4]) + 0.03 * math.sin(5 * t + 2 * tr[4])


def edge(tr, t):
    """The point at angle t round a platform's retaining wall, at its outer foot."""
    k = ripple(tr, t)
    return tr[0] + tr[2] * k * math.cos(t), tr[1] + tr[3] * k * math.sin(t)


def normal(tr, t):
    """The wall's outward direction at angle t."""
    (x0, y0), (x1, y1) = edge(tr, t - 1e-3), edge(tr, t + 1e-3)
    ln = math.hypot(x1 - x0, y1 - y0)
    return (y1 - y0) / ln, (x0 - x1) / ln


def inside(tr, X, Y, margin):
    """Whether (X, Y) is on a platform's top, `margin` metres in from its wall's foot."""
    u, v = (X - tr[0]) / tr[2], (Y - tr[1]) / tr[3]
    return math.hypot(u, v) < ripple(tr, math.atan2(v, u)) - margin / min(tr[2], tr[3])


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def drop(tr, t):
    """How far the wall's top has fallen at angle t: only on the great front wall, by its left end."""
    if tr != P1:
        return 0.0
    return 1.8 * smooth(1.0 - abs(math.atan2(math.sin(t - FALL), math.cos(t - FALL))) / 0.13)


def front_y(tr, x):
    """Where the wall's foot crosses x on the platform's front."""
    lo, hi = -math.pi, 0.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if edge(tr, mid)[0] < x:
            lo = mid
        else:
            hi = mid
    return edge(tr, lo)[1]


STAIRS = [(P1, 2.0), (P2, -6.0), (P3, 9.5)]           # each flight: the platform it climbs to, its middle
TREAD = 0.4


def stair_foot(tr, sx):
    n = round((tr[5] - tr[7]) / 0.3)
    return front_y(tr, sx) - n * TREAD


def path_x(Y):
    return 2.0 + 1.4 * math.sin((Y + 15.0) / 3.0)


# ------------------------------------------------------------------ the ground: the savanna, the platforms' tops, the path
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def fall(X, Y):
    """By the fallen stretch of the front wall: how far the platform's fill has slumped behind it, and
    how high the heap of fallen blocks lies before it (metres)."""
    u, v = (X - P1[0]) / P1[2], (Y - P1[1]) / P1[3]
    t = math.atan2(v, u)
    d = (math.hypot(u, v) - ripple(P1, t)) * P1[3]                       # metres out from the wall's foot (in when negative)
    return drop(P1, t) * smooth((4.5 + d) / 3.3), 0.8 * drop(P1, t) * smooth(1.0 - d / 3.2)


def height_m(X, Y):
    for tr in TERRACES:
        if inside(tr, X, Y, 0.5) and tr == P1:
            return tr[5] - fall(X, Y)[0]
        if inside(tr, X, Y, 0.5):
            return tr[5]
    return 0.12 * math.sin(X / 4.0 + 1.0) * math.sin(Y / 5.0) + fall(X, Y)[1]


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if z < 1.0 * S and abs(X - path_x(Y)) < 0.75 and Y < stair_foot(P1, 2.0) + 0.3:
        return 1
    if z < 2.0 * S and fall(X, Y)[1] > 0.15:
        return 2
    return 0


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S, [M['khSavanna'], M['khPath'], M['khRubble']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def skin(role, rings, closed):
    """Joins outline rings into one solid; `closed` joins the last ring back to the first, else the
    first and last rings are capped."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(*p)) for p in ring] for ring in rings]
    n = len(rings[0])
    pairs = list(zip(vs, vs[1:])) + ([(vs[-1], vs[0])] if closed else [])
    for a, b in pairs:
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if not closed:
        bm.faces.new(vs[0][::-1])
        bm.faces.new(vs[-1])


def along(tr, t0, t1, step):
    """Angles round a platform's wall from t0 to t1, `step` metres apart along it."""
    n = 1500
    pts = [edge(tr, t0 + (t1 - t0) * i / n) for i in range(n + 1)]
    out, run, nxt = [], 0.0, step / 2
    for i in range(n):
        seg = math.dist(pts[i], pts[i + 1])
        while run + seg >= nxt:
            out.append(t0 + (t1 - t0) * (i + (nxt - run) / seg) / n)
            nxt += step
        run += seg
    return out


# ------------------------------------------------------------------ the retaining walls: battered, a band near the top set back for the patterns of blocks
def face(tr, z):
    """How far the wall's face has stepped back at height z, by its batter."""
    return -tr[6] * (z - tr[7]) / (tr[5] - tr[7])


def platform_wall(tr):
    foot = tr[7]
    rings = []
    for k in range(360):
        t = 2 * math.pi * k / 360
        (x, y), (nx, ny) = edge(tr, t), normal(tr, t)
        top = tr[5] + 0.15 - drop(tr, t)                                     # lower where it has fallen
        zb1 = min(tr[5] - 0.25, top - 0.1)
        zb0 = min(tr[5] - 1.0, zb1 - 0.05)
        prof = [(-1.1, foot - 0.3), (0.0, foot - 0.3), (face(tr, zb0), zb0), (face(tr, zb0) - 0.2, zb0), (face(tr, zb1) - 0.2, zb1),
                (face(tr, zb1), zb1), (face(tr, top), top), (-1.1, top)]
        rings.append([(x + nx * d, y + ny * d, z) for d, z in prof])
    skin('gran', rings, True)


def band_blocks(tr, step, rows):
    """The pattern along a wall's band, round its front and the side the camera sees: for each row
    its height and the blocks' outline (u along the wall, z up from the row's foot), drawn at every
    other step when `alternate`."""
    zb0 = tr[5] - 1.0
    for i, t in enumerate(along(tr, -math.pi - 0.8, 0.15, step)):
        (x, y), (nx, ny) = edge(tr, t), normal(tr, t)
        if drop(tr, t) > 0.3:
            continue
        for r, (dz, shape, alternate) in enumerate(rows):
            if alternate and (i + r) % 2:
                continue
            z0 = zb0 + dz
            d = face(tr, z0 + 0.17)
            K.relief('gran', x, y, nx, ny, d - 0.25, d + 0.03, [(u, z0 + v) for u, v in shape])


for tr in TERRACES:
    platform_wall(tr)
SQUARE = [(-0.24, 0.0), (0.24, 0.0), (0.24, 0.33), (-0.24, 0.33)]
LEAN_R = [(-0.19, 0.0), (0.01, 0.0), (0.19, 0.33), (-0.01, 0.33)]
LEAN_L = [(-0.01, 0.0), (0.19, 0.0), (0.01, 0.33), (-0.19, 0.33)]
band_blocks(P1, 0.5, [(0.03, SQUARE, True), (0.4, SQUARE, True)])          # the chequer
band_blocks(P2, 0.36, [(0.03, LEAN_R, False), (0.4, LEAN_L, False)])       # the herringbone
band_blocks(P3, 0.36, [(0.03, LEAN_R, False), (0.4, LEAN_R, False)])       # the cord


# ------------------------------------------------------------------ the stairs
def stair(tr, sx, w=2.2):
    """A straight flight from the foot of a platform's wall to its top, between low cheek walls."""
    top, foot = tr[5], tr[7]
    n = round((top - foot) / 0.3)
    rise = (top + 0.18 - foot) / n
    yw = front_y(tr, sx)
    y0 = yw - n * TREAD
    prof = [(y0, foot - 0.3)]
    for i in range(n):
        prof += [(y0 + i * TREAD, foot + (i + 1) * rise), (y0 + (i + 1) * TREAD, foot + (i + 1) * rise)]
    prof += [(yw + 0.6, top + 0.18), (yw + 0.6, foot - 0.3)]
    K.prism_x('gran', sx - w / 2, sx + w / 2, prof)
    cheek = [(y0 - 0.25, foot - 0.3), (y0 - 0.25, foot + 0.5), (yw, top + 0.65), (yw + 0.6, top + 0.65), (yw + 0.6, foot - 0.3)]
    for s in (-1, 1):
        xa, xb = sorted((sx + s * (w / 2 - 0.05), sx + s * (w / 2 + 0.45)))
        K.prism_x('gran', xa, xb, cheek)


for tr, sx in STAIRS:
    stair(tr, sx)


# ------------------------------------------------------------------ the huts' daga floors, the stubs of their walls
def hut(x, y, z, r=2.4, door=-math.pi / 2):
    lathe('khHutFloor', M['khDaga'], [(r * S, 0.0), (r * S, 0.38 * S), (0.0, 0.38 * S)], PL.p(x, y, z - 0.1), segs=40)
    rings = []
    for k in range(41):
        t = door + 0.35 + (2 * math.pi - 0.7) * k / 40
        c, s = math.cos(t), math.sin(t)
        rings.append([(x + (r - 0.3) * c, y + (r - 0.3) * s, z + 0.2), (x + (r - 0.05) * c, y + (r - 0.05) * s, z + 0.2),
                      (x + (r - 0.05) * c, y + (r - 0.05) * s, z + 0.75), (x + (r - 0.3) * c, y + (r - 0.3) * s, z + 0.75)])
    skin('daga', rings, False)


for hx, hy, r in ((-12.0, -1.0, 2.4), (-1.8, -5.0, 2.2), (5.2, -4.6, 2.2), (14.5, 0.0, 2.4)):
    hut(hx, hy, P1[5], r)
for hx, hy in ((-8.5, 8.5), (-1.8, 10.2)):
    hut(hx, hy, P2[5], 2.2)
hut(9.0, 9.8, P3[5], 2.1)

# ------------------------------------------------------------------ the fallen blocks, the granite boulders, msasa trees, visitors
rng = random.Random(938685)
fx, fy = edge(P1, FALL)
fnx, fny = normal(P1, FALL)
for k in range(16):
    u, d = rng.uniform(-2.6, 2.6), rng.uniform(0.4, 3.2)
    x, y = fx - fny * u + fnx * d, fy + fnx * u + fny * d
    z = height_m(x, y)
    K.turned_box('gran', x, y, rng.uniform(0.35, 0.55), rng.uniform(0.18, 0.3), z - 0.1, z + rng.uniform(0.12, 0.22), rng.uniform(0.0, math.pi))
for x, y, r, h, sy in ((11.5, -14.5, 2.2, 2.3, 0.8), (13.6, -13.4, 1.4, 1.6, 0.9), (10.2, -15.8, 0.9, 1.0, 1.0),
                       (-11.5, -14.0, 1.8, 2.0, 0.85), (-9.8, -15.6, 0.9, 0.9, 1.0)):
    lathe('khBoulder', M['khBoulder'], [(0.7 * r * S, 0.0), (r * S, 0.3 * h * S), (0.9 * r * S, 0.65 * h * S), (0.55 * r * S, 0.92 * h * S),
                                        (0.15 * r * S, h * S)], PL.p(x, y, height_m(x, y) - 0.2), segs=24, smooth=True, sy=sy)
for k, (x, y, h, mat) in enumerate(((-8.0, 19.0, 7.5, 'khMsasaGreen'), (7.0, 19.5, 7.0, 'khMsasa'), (-15.0, 14.0, 6.5, 'khMsasaGreen'),
                                    (13.5, 16.0, 6.0, 'khMsasa'), (-11.0, 11.0, 5.5, 'khMsasaGreen'), (16.5, 6.0, 5.0, 'khMsasa'))):
    tree(f'msasa{k}', *PL.xy(x, y), h=h * S, r=2.6 * S, mat=mat, z=PL.p(x, y, height_m(x, y)).z)
spots = [(path_x(-18.0), -18.0, 0.0), (path_x(-16.2) + 0.3, -16.2, 0.0), (-8.5, -4.5, P1[5]), (0.0, -6.8, P1[5]), (10.5, -4.5, P1[5]),
         (-4.0, 4.5, P2[5])]
K.people(spots, PL.people_scale(), seed=938685)
K.build({'gran': M['khGranite'], 'daga': M['khDagaWall']})

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('khami')

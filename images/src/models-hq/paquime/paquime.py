# Paquimé (Casas Grandes) in the high-quality look (hq.py, parts.py), laid out in metres: a block of the
# great adobe town's rooms, its thick walls of poured earth in layers, worn to soft ragged tops and
# standing highest at the heart of the block where the houses rose three and four storeys, the rows of
# beam sockets of the fallen floors on the tall walls, T-shaped doorways; the plaza at its corner with
# the macaws' adobe nesting pens; before it the I-shaped ball court within its stone-faced banks, and the
# Mound of the Cross with the round mounds at its arms' ends. Pale desert ground, gravel paths, mesquite
# and creosote scrub, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P paquime.py -- paquime-1024.png 1024 paquime.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1340)
PL = Plan(0.048, origin=(0.0, 0.0))
S = PL.S
XS = [-20.0, -15.0, -10.5, -6.0, -1.0, 3.5, 8.0, 12.5, 16.0, 20.0]     # the room block's wall lines
YS = [-7.0, -2.5, 2.0, 6.0, 10.5, 15.0, 19.0]
PLAZA = {(5, 0), (6, 0), (5, 1), (6, 1)}                                # the cells left open as the plaza
COURT = [(-14.0, -21.0), (-10.0, -21.0), (-10.0, -18.5), (10.0, -18.5), (10.0, -21.0), (14.0, -21.0), (14.0, -12.0), (10.0, -12.0), (10.0, -14.5),
         (-10.0, -14.5), (-10.0, -12.0), (-14.0, -12.0)]               # the I-shaped ball court
CX_, CY_ = -21.0, -16.0                                                 # the Mound of the Cross

M['pqAdobe'] = cavity(banded(material('pqAdobe', '#c79c6b', 0.95, vary='#b98d5e', vary_scale=7, bump=0.45, bump_scale=110), 'Z', 0.314 / (0.55 * S), strength=0.22), 0.04, 0.45)
M['pqStone'] = cavity(rubble('pqStone', '#a99479', '#7f6e59', 0.35, 0.25, S, vary='#988368'), 0.03, 0.5)
M['pqShade'] = material('pqShade', '#3a2a1c', 0.9)
M['pqWood'] = material('pqWood', '#6a4d33', 0.8)
M['pqDesert'] = material('pqDesert', '#dcc59c', 0.95, vary='#d2b98d', vary_scale=14, bump=0.3, bump_scale=240)
M['pqFloor'] = material('pqFloor', '#c9aa7f', 0.95, vary='#bf9f73', vary_scale=20, bump=0.25, bump_scale=200)
M['pqCourt'] = material('pqCourt', '#e2cfa8', 0.95, vary='#d9c49a', vary_scale=30, bump=0.15, bump_scale=300)
M['pqPath'] = material('pqPath', '#cfc0a2', 0.95, vary='#c2b393', vary_scale=60, bump=0.35, bump_scale=320)
M['pqGrass'] = material('pqGrass', '#bfae76', 0.95, vary='#b0a06a', vary_scale=12, bump=0.35, bump_scale=200)
M['pqScrub'] = material('pqScrub', '#6d7a45', 0.85, vary='#7c8852', vary_scale=30, bump=0.45, bump_scale=200)


def inside(x, y, poly):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def room(i, j):
    """Whether cell (i, j) of the block is a room."""
    return 0 <= i < len(XS) - 1 and 0 <= j < len(YS) - 1 and (i, j) not in PLAZA


def seg_dist(X, Y, a, b):
    (ax, ay), (bx, by) = a, b
    t = max(0.0, min(1.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
    return math.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay))


PATHS = [((-29.0, -9.5), (25.0, -9.5)), ((-23.0, -9.5), (-23.0, 21.0)), ((23.0, -9.5), (23.0, 14.0)), ((16.0, -24.0), (16.0, -9.5)), ((-16.5, -9.5), (-17.5, -16.0))]


# ------------------------------------------------------------------ the ground: desert, the rooms' floors, the plaza, the ball court, the paths
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if inside(X, Y, COURT):
        return 2
    if XS[0] < X < XS[-1] and YS[0] < Y < YS[-1]:
        return 2 if XS[5] < X < XS[7] and Y < YS[2] else 1
    if any(seg_dist(X, Y, a, b) < 1.1 for a, b in PATHS):
        return 3
    return 4 if math.sin(X * 0.27) + math.sin(Y * 0.23 + X * 0.09) > 1.1 else 0


land = ground_tile(lambda x, y: 0.0, [M['pqDesert'], M['pqFloor'], M['pqCourt'], M['pqPath'], M['pqGrass']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def core_h(x, y):
    """How high the walls stand here: highest at the heart of the block, where the houses rose four storeys."""
    return 1.3 + 4.6 * math.exp(-((x + 3.0) ** 2 / 150.0 + (y - 9.0) ** 2 / 90.0))


def wall(ax, ay, bx, by, thick):
    """An adobe wall from a to b in one piece, worn to a soft ragged top about core_h; returns its top's
    height along it."""
    length = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / length, (by - ay) / length
    n = max(2, round(length / 0.6))
    phase = rng.uniform(0.0, 6.0)
    tops = []
    for k in range(n + 1):
        u = length * k / n
        base = core_h(ax + dx * u, ay + dy * u)
        wave = 0.3 * math.sin(phase + k * 0.33) + 0.18 * math.sin(phase * 1.7 + k * 0.9)
        tops.append((u, max(0.6, base * (1.0 + wave) + rng.uniform(-0.08, 0.08))))
    tops[0] = (0.0, tops[0][1] * 0.75)                                    # the ends worn lower
    tops[-1] = (length, tops[-1][1] * 0.75)
    K.relief('adobe', ax, ay, dy, -dx, -thick / 2, thick / 2, [(0.0, -0.3), (length, -0.3)] + tops[::-1])

    def top_at(u):
        k = min(n - 1, max(0, int(u / length * n)))
        (u0, h0), (u1, h1) = tops[k], tops[k + 1]
        return h0 + (h1 - h0) * (u - u0) / (u1 - u0)
    return top_at


def details(ax, ay, bx, by, thick, top_at, cells):
    """T-shaped doorways in some of the cells' sides along a wall, and the beam sockets where it stands tall."""
    length = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / length, (by - ay) / length
    nx, ny = dy, -dx
    for c0, c1 in cells:
        u = (c0 + c1) / 2 + rng.uniform(-0.6, 0.6)
        if c1 - c0 > 3.0 and rng.random() < 0.5 and min(top_at(u - 0.7), top_at(u + 0.7)) > 2.6:
            x, y = ax + dx * u, ay + dy * u
            K.opening('shade', x, y, 0.0, 0.62, 1.15, nx, ny, 'rect', thick + 0.12)
            K.opening('shade', x, y, 1.1, 1.15, 0.65, nx, ny, 'rect', thick + 0.12)
    u = 0.6
    while u < length - 0.6:
        if top_at(u) > 3.9:
            K.opening('shade', ax + dx * u, ay + dy * u, 2.7, 0.24, 0.24, nx, ny, 'rect', thick + 0.1)
        u += 0.95


# ------------------------------------------------------------------ the room block: its walls run by run along each line, thicker on the y lines
for j, y in enumerate(YS):                                                 # walls along x
    runs, cur = [], None
    for i in range(len(XS) - 1):
        below, above = room(i, j - 1), room(i, j)
        has = (below or above) and (below != above or rng.random() < 0.85)
        if has:
            cur = [i, i] if cur is None else [cur[0], i]
        elif cur is not None:
            runs.append(cur)
            cur = None
    if cur is not None:
        runs.append(cur)
    for i0, i1 in runs:
        t = 0.8 if j in (0, len(YS) - 1) else 0.65
        top_at = wall(XS[i0] - t / 2, y, XS[i1 + 1] + t / 2, y, t)
        details(XS[i0] - t / 2, y, XS[i1 + 1] + t / 2, y, t, top_at, [(XS[i] - XS[i0] + t / 2, XS[i + 1] - XS[i0] + t / 2) for i in range(i0, i1 + 1)])
for i, x in enumerate(XS):                                                 # walls along y
    runs, cur = [], None
    for j in range(len(YS) - 1):
        left, right = room(i - 1, j), room(i, j)
        has = (left or right) and (left != right or rng.random() < 0.8)
        if has:
            cur = [j, j] if cur is None else [cur[0], j]
        elif cur is not None:
            runs.append(cur)
            cur = None
    if cur is not None:
        runs.append(cur)
    for j0, j1 in runs:
        t = 0.85 if i in (0, len(XS) - 1) else 0.7
        e = t / 2 - 0.06
        top_at = wall(x, YS[j0] - e, x, YS[j1 + 1] + e, t)
        details(x, YS[j0] - e, x, YS[j1 + 1] + e, t, top_at, [(YS[j] - YS[j0] + e, YS[j + 1] - YS[j0] + e) for j in range(j0, j1 + 1)])

# ------------------------------------------------------------------ the macaws' nesting pens in the plaza, their stone lids
for k in range(6):
    x, y = XS[5] + 1.3 + 1.25 * k, YS[0] + 1.6
    K.box('adobe', x - 0.4, y - 0.4, x + 0.4, y + 0.4, -0.2, 0.6)
    K.box('stone', x - 0.45, y - 0.45, x + 0.45, y + 0.45, 0.6, 0.72)
    K.opening('shade', x, y - 0.4, 0.15, 0.24, 0.24, 0.0, -1.0, 'round', 0.1)
for k in range(4):
    x, y = XS[5] + 1.3 + 1.25 * k, YS[0] + 3.0
    K.box('adobe', x - 0.4, y - 0.4, x + 0.4, y + 0.4, -0.2, 0.6)
    K.box('stone', x - 0.45, y - 0.45, x + 0.45, y + 0.45, 0.6, 0.72)
    K.opening('shade', x, y - 0.4, 0.15, 0.24, 0.24, 0.0, -1.0, 'round', 0.1)

# ------------------------------------------------------------------ the I-shaped ball court in its banks
K.band('stone', COURT, -0.3, 1.05, 0.8)
K.band('adobe', offset_outline(COURT, 0.6), -0.3, 0.55, 1.1)
for x in (-12.0, 12.0):                                                    # the stones set at its ends' middles
    K.box('stone', x - 0.35, -16.85, x + 0.35, -16.15, -0.2, 0.35)
K.box('stone', -0.4, -16.9, 0.4, -16.1, -0.2, 0.25)

# ------------------------------------------------------------------ the Mound of the Cross and the round mounds at its arms' ends
for a in range(4):
    c, s_ = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
    K.turned_box('stone', CX_ + c * 2.4, CY_ + s_ * 2.4, 3.6, 2.2, -0.3, 0.9 + 0.03 * (a % 2), a * math.pi / 2)
    lathe(f'mound{a}', M['pqStone'], [(1.3 * S, -0.3 * S), (1.3 * S, 0.2 * S), (0.9 * S, 0.55 * S), (0.0, 0.65 * S)], PL.p(CX_ + c * 5.6, CY_ + s_ * 5.6, 0.0), segs=20)
K.box('stone', CX_ - 1.1, CY_ - 1.1, CX_ + 1.1, CY_ + 1.1, -0.3, 1.0)

# ------------------------------------------------------------------ mesquite and creosote scrub; visitors on the paths
SCRUB = [(-27.0, 4.0), (-26.5, 12.0), (25.5, 2.0), (26.0, 9.0), (-6.0, -25.0), (5.0, -26.0), (21.0, -18.0), (-28.0, -6.0), (19.0, 21.5), (-14.0, 24.0), (8.0, 24.0)]
for k, (x, y) in enumerate(SCRUB):
    if PL.r(x, y) < PL.reach - 2.5:
        c = PL.p(x, y, 0.0)
        big = k % 3 == 0
        tree(f'scrub{k}', c.x, c.y, h=(3.2 if big else 1.6) * S, r=(2.0 if big else 1.1) * S, mat='pqScrub', z=c.z)
spots = [(rng.uniform(-20.0, 20.0), rng.uniform(-10.2, -8.8)) for _ in range(7)] + [(-23.0 + rng.uniform(-0.5, 0.5), rng.uniform(-6.0, 16.0)) for _ in range(3)]
spots += [(23.0 + rng.uniform(-0.5, 0.5), rng.uniform(-6.0, 10.0)) for _ in range(2)] + [(16.0, rng.uniform(-20.0, -12.0)) for _ in range(2)]
K.people(spots, PL.people_scale(), seed=1341)
K.build({'adobe': M['pqAdobe'], 'stone': M['pqStone'], 'shade': M['pqShade']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('paquime')

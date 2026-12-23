# The Vallée de Mai on Praslin in the high-quality look (hq.py, parts.py), laid out in metres: a piece of
# the palm forest where the coco de mer grows wild, the palms at every age crowding it: the old ones on
# their tall straight ringed trunks, each crowned with its huge pleated fan leaves, the oldest yellowing
# and the dead ones hanging; the great double nuts in clusters under the crowns of the females and the
# long catkins of the males; the young palms with no trunk yet, their fans standing straight up from the
# floor; the forest floor deep in litter and fallen leaves, a few rounded granite boulders, and the
# wooden boardwalk winding through it on its posts, with its handrails and its visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P vallee-de-mai.py -- vallee-de-mai-1024.png 1024 vallee-de-mai.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.06, origin=(0.0, 0.0))
S = PL.S

M['vmLeaf'] = material('vmLeaf', '#5e8f2c', 0.45, vary='#538226', vary_scale=6, bump=0.3, bump_scale=120)
M['vmLeafOld'] = material('vmLeafOld', '#a3a23c', 0.5, vary='#939235', vary_scale=6, bump=0.3, bump_scale=120)
M['vmLeafDeep'] = material('vmLeafDeep', '#43702a', 0.45, vary='#3a6324', vary_scale=6, bump=0.3, bump_scale=120)
M['vmLeafDead'] = material('vmLeafDead', '#7b6143', 0.8, vary='#6b5339', vary_scale=6, bump=0.4, bump_scale=120)
M['vmTrunk'] = cavity(banded(material('vmTrunk', '#7b7268', 0.85, vary='#6b635a', vary_scale=20, bump=0.6, bump_scale=120), 'Z', 0.314 / (0.13 * S),
                             strength=1.1), 0.03, 0.5)
M['vmLitter'] = material('vmLitter', '#6b5638', 0.95, vary='#5c4a30', vary_scale=14, bump=0.8, bump_scale=260)
M['vmMoss'] = material('vmMoss', '#5d6b34', 0.95, vary='#525f2e', vary_scale=14, bump=0.6, bump_scale=260)
M['vmGranite'] = cavity(material('vmGranite', '#8e8a82', 0.85, vary='#7e7a73', vary_scale=10, bump=0.7, bump_scale=110), 0.06, 0.4)
M['vmDeck'] = cavity(material('vmDeck', '#8f6f4c', 0.8, vary='#7e6141', vary_scale=60, bump=0.4, bump_scale=200), 0.02, 0.6)
M['vmNut'] = material('vmNut', '#43552a', 0.5, vary='#4c5d2e', vary_scale=20, coat=0.3)
M['vmNutRipe'] = material('vmNutRipe', '#5a4428', 0.55, vary='#4d3a22', vary_scale=20, coat=0.3)
M['vmCatkin'] = material('vmCatkin', '#6b5434', 0.85, vary='#5d482c', vary_scale=40, bump=0.8, bump_scale=200)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------ the ground and the boardwalk's line
WALK = [(-20.5, -8.5), (-13.0, -14.0), (-4.0, -12.5), (4.0, -15.5), (12.0, -13.0), (19.5, -7.5)]
BOULDERS = [(-6.5, -19.5, 1.7), (14.0, -2.5, 1.6), (-15.0, 2.0, 1.4)]


def seg_distance(mx, my, pts):
    best = 99.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((mx - ax) * dx + (my - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(mx - ax - dx * t, my - ay - dy * t))
    return best


def walk_y(x):
    """Where the boardwalk runs across at x."""
    for (ax, ay), (bx, by) in zip(WALK, WALK[1:]):
        if x <= bx:
            return ay + (by - ay) * smooth((x - ax) / (bx - ax))
    return WALK[-1][1]


def ground(x, y):
    """The valley's floor, falling a little toward the front and rolling."""
    return 0.04 * y + 0.4 * math.sin(0.17 * x + 0.3) * math.sin(0.14 * y - 0.5) + 0.15 * math.sin(0.5 * x + 1.0) * math.sin(0.45 * y)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    patch = math.sin(0.31 * mx + 0.4) * math.sin(0.27 * my - 0.2) + 0.5 * math.sin(0.9 * mx) * math.sin(0.8 * my + 0.6)
    return 1 if patch > 0.55 and nz > 0.8 else 0


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['vmLitter'], M['vmMoss']], pick, rings=260, segs=780, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the fan leaves, all as one mesh
FB = bmesh.new()


def leaf(base, yaw, pitch, lp, rl, tilt, kind, rr):
    """A coco de mer leaf: its stalk lp long rising at `pitch` from `base` toward `yaw`, then the fan rl
    across, tilted `tilt` further down, folded up along its middle, pleated rib by rib, its tip drooping
    and its edge split between the ribs. kind: 0 green, 1 yellowing, 2 dead, 3 a deeper green."""
    dx, dy = math.cos(yaw), math.sin(yaw)
    bx, by, bz = base
    px, py, pz = bx + lp * math.cos(pitch) * dx, by + lp * math.cos(pitch) * dy, bz + lp * math.sin(pitch)
    pb = pitch - tilt
    ux, uy, uz = math.cos(pb) * dx, math.cos(pb) * dy, math.sin(pb)
    vx, vy = -dy, dx
    nx, ny, nz = -math.sin(pb) * dx, -math.sin(pb) * dy, math.cos(pb)
    stalk = []                                          # the stalk, three-sided
    for f in (0.0, 1.0):
        sx, sy, sz = bx + (px - bx) * f, by + (py - by) * f, bz + (pz - bz) * f
        w = 0.1 - 0.04 * f
        stalk.append([FB.verts.new(PL.p(sx + w * vx, sy + w * vy, sz)), FB.verts.new(PL.p(sx - w * vx, sy - w * vy, sz)), FB.verts.new(PL.p(sx, sy, sz + w))])
    for k in range(3):
        FB.faces.new((stalk[0][k], stalk[0][(k + 1) % 3], stalk[1][(k + 1) % 3], stalk[1][k])).material_index = kind
    span, nk, nj = math.radians(rr.uniform(70.0, 85.0)), 22, 6
    droop, fold = rr.uniform(0.18, 0.3), rr.uniform(0.25, 0.4)
    centre = FB.verts.new(PL.p(px, py, pz))
    ribs = []
    for k in range(nk + 1):
        a = -span + 2.0 * span * k / nk
        reach = rl * (0.9 + 0.1 * math.cos(a)) * (1.0 if k % 2 == 0 else 0.9)
        rib = []
        for j in range(1, nj + 1):
            r = reach * j / nj
            along, across = r * math.cos(a), r * math.sin(a)
            lift = fold * abs(across) * 0.35 + 0.06 * r * (1.0 if k % 2 else -1.0)
            sag = droop * rl * (along / rl) ** 2
            qx, qy = px + along * ux + across * vx + lift * nx, py + along * uy + across * vy + lift * ny
            rib.append(FB.verts.new(PL.p(qx, qy, pz + along * uz + lift * nz - sag)))
        ribs.append(rib)
    for k in range(nk):
        a, b = ribs[k], ribs[k + 1]
        FB.faces.new((centre, a[0], b[0])).material_index = kind
        for j in range(nj - 1):
            FB.faces.new((a[j], a[j + 1], b[j + 1], b[j])).material_index = kind


# ------------------------------------------------------------------ the palms
NUTS, RIPE = [], []


def palm(x, y, h, n, rr, female, size):
    """A coco de mer h metres to its crown (h 0 for a young one with no trunk yet), with n leaves `size`
    times the usual; its nuts if female, its catkins if not."""
    z0 = ground(x, y)
    if h > 0.0:
        lathe(f'trunk{x:.1f}{y:.1f}', M['vmTrunk'], [(r * S, z * S) for r, z in ((0.5, -0.4), (0.46, 0.0), (0.32, 0.6), (0.25, 1.6), (0.22, h))],
              PL.p(x, y, z0).to_tuple(), segs=14)
    top = (x, y, z0 + h + 0.1)
    g = rr.uniform(0.0, 6.28)
    for k in range(n):
        f = k / max(1, n - 1)                           # 0 the newest, upright; 1 the oldest, spread low
        yaw = g + 2.39996 * k
        if h > 0.0:
            pitch = math.radians(62.0 - 72.0 * f + rr.uniform(-6.0, 6.0))
            kind = 1 if f > 0.85 and rr.random() < 0.3 else (3 if rr.random() < 0.4 else 0)
            leaf(top, yaw, pitch, rr.uniform(1.6, 2.4), rr.uniform(2.6, 3.3), math.radians(38.0), kind, rr)
        else:
            pitch = math.radians(78.0 - 26.0 * f + rr.uniform(-5.0, 5.0))
            kind = 1 if f > 0.9 and rr.random() < 0.3 else (3 if rr.random() < 0.35 else 0)
            leaf((x, y, z0 + 0.1), yaw, pitch, size * rr.uniform(1.2, 2.0), size * rr.uniform(2.1, 2.8), math.radians(48.0), kind, rr)
    if h > 0.0:
        leaf(top, g + 1.0, math.radians(-78.0), 1.2, 2.4, math.radians(8.0), 2, rr)      # a dead leaf hanging down the trunk
        if female:
            for k in range(rr.randint(6, 10)):          # the double nuts hanging under the crown, one under another
                a, r, zn = rr.uniform(0.0, 6.28), rr.uniform(0.5, 0.95), top[2] - 0.6 - 0.12 * k - rr.uniform(0.0, 0.4)
                bag = RIPE if rr.random() < 0.35 else NUTS
                for s in (-0.2, 0.2):
                    bag.append((PL.p(x + r * math.cos(a) - s * math.sin(a), y + r * math.sin(a) + s * math.cos(a), zn), 0.27 * S, 1.15))
        else:
            for k in range(rr.randint(3, 5)):           # the catkins hanging out of the crown
                a = rr.uniform(0.0, 6.28)
                tube(f'catkin{x:.1f}{y:.1f}{k}', M['vmCatkin'], [PL.p(x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), top[2] - 0.3),
                                                                 PL.p(x + 0.8 * math.cos(a), y + 0.8 * math.sin(a), top[2] - 0.9),
                                                                 PL.p(x + 1.0 * math.cos(a), y + 1.0 * math.sin(a), top[2] - 1.6)], 0.08 * S)


rng = random.Random(4171)
for gy in range(-6, 7):                                 # the palms on a loose grid, the youngest in front, the tallest at the back
    for gx in range(-6, 7):
        x = (gx + 0.5 * (gy % 2)) * 4.3 + rng.uniform(-1.3, 1.3)
        y = gy * 3.8 + rng.uniform(-1.1, 1.1)
        if seg_distance(x, y, WALK) < 2.7 or any(math.hypot(x - bx, y - by) < br + 2.2 for bx, by, br in BOULDERS):
            continue
        behind = y - walk_y(x)
        roll = rng.random()
        if behind < 0.0:                                # between the boardwalk and the rim: only small young ones, here and there
            if roll < 0.45 and PL.r(x, y) < PL.reach - 3.6:
                palm(x, y, 0.0, rng.randint(3, 4), rng, False, 0.75)
        elif behind > 13.0 and roll < 0.7 and PL.r(x, y) < PL.reach - 5.4:
            palm(x, y, rng.uniform(11.0, 14.0), 11, rng, rng.random() < 0.5, 1.0)
        elif behind > 6.0 and roll < 0.65 and PL.r(x, y) < PL.reach - 5.2:
            palm(x, y, rng.uniform(5.0, 8.5), 10, rng, rng.random() < 0.5, 1.0)
        elif PL.r(x, y) < PL.reach - 4.4:
            palm(x, y, 0.0, rng.randint(4, 6), rng, False, 1.0)
for k in range(14):                                     # fallen leaves lying in the litter
    x, y = -19.5 + 3.0 * k + rng.uniform(-1.0, 1.0), rng.uniform(-20.0, 20.0)
    if PL.r(x, y) < PL.reach - 4.5 and seg_distance(x, y, WALK) > 1.4:
        leaf((x, y, ground(x, y) + 0.05), rng.uniform(0.0, 6.28), math.radians(-2.0), 1.2, rng.uniform(2.0, 2.8), math.radians(2.0), 2, rng)
multi('fronds', FB, [M['vmLeaf'], M['vmLeafOld'], M['vmLeafDead'], M['vmLeafDeep']], smooth=False)
blob_cloud('nuts', M['vmNut'], NUTS, subdivisions=2)
blob_cloud('ripeNuts', M['vmNutRipe'], RIPE, subdivisions=2)

# ------------------------------------------------------------------ the granite boulders
STONES = []
for bx, by, br in BOULDERS:
    zb = ground(bx, by)
    STONES.append((PL.p(bx, by, zb + 0.2 * br), br * S, 0.72))
    STONES.append((PL.p(bx + 0.7 * br, by - 0.4 * br, zb), 0.65 * br * S, 0.7))
    STONES.append((PL.p(bx - 0.6 * br, by + 0.5 * br, zb - 0.1 * br), 0.55 * br * S, 0.65))
blob_cloud('boulders', M['vmGranite'], STONES, subdivisions=3)

# ------------------------------------------------------------------ the boardwalk: planks on bearers on posts, handrails both sides
ZB = 0.45                                               # the deck over the ground
rails = ([], [])
for (ax, ay), (bx, by) in zip(WALK, WALK[1:]):
    ln = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    n = int(ln / 0.34)
    for k in range(n):
        f = (k + 0.5) / n
        x, y = ax + (bx - ax) * f, ay + (by - ay) * f
        zd = ground(x, y) + ZB
        K.turned_box('deck', x, y, 0.29, 1.6, zd - 0.07, zd, a)
        if k % 6 == 0:
            for side in (-1.0, 1.0):
                qx, qy = x - side * 0.85 * math.sin(a), y + side * 0.85 * math.cos(a)
                K.turned_box('deck', qx, qy, 0.12, 0.12, ground(qx, qy) - 0.3, zd + 0.95, a)
    for k in range(int(ln / 1.0) + 1):
        f = min(1.0, k / max(1, int(ln / 1.0)))
        x, y = ax + (bx - ax) * f, ay + (by - ay) * f
        for side, rail in zip((-1.0, 1.0), rails):
            rail.append(PL.p(x - side * 0.85 * math.sin(a), y + side * 0.85 * math.cos(a), ground(x, y) + ZB + 0.9))
for k, rail in enumerate(rails):
    tube(f'handrail{k}', M['vmDeck'], rail, 0.05 * S)

SPOTS = []
for f, seg in ((0.5, 0), (0.3, 1), (0.75, 1), (0.4, 2), (0.3, 3), (0.8, 3), (0.5, 4)):
    (ax, ay), (bx, by) = WALK[seg], WALK[seg + 1]
    x, y = ax + (bx - ax) * f, ay + (by - ay) * f
    SPOTS.append((x, y, ground(x, y) + ZB))
K.people(SPOTS, PL.people_scale(1.0), seed=1983)
K.build({'deck': M['vmDeck']})

# turned a little, so the boardwalk runs across the front of the forest
R_TURN = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('vallee-de-mai')

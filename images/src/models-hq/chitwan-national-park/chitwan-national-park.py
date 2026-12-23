# Chitwan National Park, Nepal, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and kept
# low: the Rapti river winding across the Terai's grassland under the sal forest, as a museum model. Across the water
# the forest stands thick to the back; on the near bank the tall elephant grass grows in drifts. A greater one-horned
# rhinoceros grazes there with her calf, another wallows in the river under the far bank, an elephant bathes in the
# shallows with its mahout on its back, and a dugout canoe carries visitors downstream. A wooden machan watchtower
# with its thatched roof stands over the grass, an elephant carries visitors in its howdah along the bank, a safari
# jeep waits on the dirt track with visitors walking behind it, and a herd of chital grazes in front.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P chitwan-national-park.py -- chitwan-national-park-1024.png 1024 chitwan-national-park.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import Quaternion

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.065, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1075)
LEVEL = -0.025                                      # the river's surface, tile units above G
ZW = LEVEL / S                                      # the same in metres
RIM = PLINTH_R - 0.05                               # the track shows inside this; the meadow's grass outside it
TRACK_LINE = [(-1.56, -0.5), (-1.0, -0.88), (-0.35, -1.02), (0.45, -0.98), (1.05, -0.8), (1.5, -0.42)]   # tile units


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def to_line(pts, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


class Track:
    """The park's dirt track across the near grassland: worn a hair into the ground, bare earth, kept clear of trees
    and grass, and the meadow's grass again at the rim."""
    order = 0

    def __init__(self, land_, pts, half):
        self.pts, self.half = pts, half
        self.i = land_.mat(material('cnTrack', '#a48d68', 0.95, vary='#957f5c', vary_scale=40.0, bump=0.3, bump_scale=300.0))

    def shape(self, x, y, z):
        if y > -0.2:
            return z
        return z - 0.003 * smooth((self.half - to_line(self.pts, x, y)) / (0.5 * self.half))

    def pick(self, z, nzv, x, y):
        if y > -0.2 or math.hypot(x, y) > RIM or to_line(self.pts, x, y) > self.half:
            return None
        return self.i

    def clear(self, x, y, r):
        return y > -0.15 or to_line(self.pts, x, y) > self.half + r

    def dress(self):
        """Nothing to lay: the track is its paint and its hollow."""


# ------------------------------------------------------------------ the ground: the grassland, the track, the Rapti
land = Land(grass=('#6b9b3f', '#75a547'))
land.add(Track(land, TRACK_LINE, 0.045))
riv = meander_river(land, [(1.7, 0.2), (0.6, 0.04), (-0.5, 0.12), (-1.7, 0.0)], width=0.36, level=LEVEL, wiggle=0.45, seed=11,
                    bar='sand', reeds=60, riffles=1, colour='#5e8a72')
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    """The ground's height in metres under (x, y) metres, the lowest under a footprint of radius r metres."""
    return land.ground(x * S, y * S, r * S) / S


def dry(tx, ty, r):
    """A tile point moved towards the front until a footprint of radius r (tile units) stands on dry ground."""
    for k in range(30):
        if land.ground(tx, ty - 0.02 * k, r) > LEVEL + 0.012:
            return tx, ty - 0.02 * k
    return tx, ty - 0.6


def in_river(tx, ty, side):
    """A point in the river by the sample nearest (tx, ty), tile units: side -1 towards the near bank, 1 the far, 0
    mid-stream; with the river's heading downstream there."""
    k = min(range(len(riv.P)), key=lambda j: math.hypot(riv.P[j][0] - tx, riv.P[j][1] - ty))
    m = 0.45 * min(riv.hwIn[k], riv.hwOut[k])
    a_, b_ = riv.at(k, m), riv.at(k, -m)
    near, far = (a_, b_) if a_[1] < b_[1] else (b_, a_)
    p = (near, riv.at(k, 0.0), far)[side + 1]
    return p[0], p[1], math.atan2(riv.F[k][5], riv.F[k][4])


# ------------------------------------------------------------------ materials
RHINO = material('cnRhino', '#76695d', 0.8, vary='#6b5f54', vary_scale=200, bump=0.5, bump_scale=900)
FOLD = material('cnRhinoFold', '#564c43', 0.85)
HORN = material('cnHorn', '#3c342d', 0.6)
ELE = material('cnElephant', '#7c7a78', 0.8, vary='#72706e', vary_scale=200, bump=0.4, bump_scale=900)
MUD = material('cnMud', '#594c3f', 0.85, vary='#4e4236', vary_scale=200)
DEER = material('cnChital', '#a86b3e', 0.8, vary='#9c6238', vary_scale=200)
BELLY = material('cnBelly', '#ece4d2', 0.8)
WOOD = cavity(material('cnSal', '#7a5f43', 0.85, vary='#6d543b', vary_scale=60, bump=0.4, bump_scale=400), 0.02, 0.5)
THATCH = cavity(material('cnThatch', '#b8955a', 0.95, vary='#a9864f', vary_scale=200, bump=0.8, bump_scale=900), 0.02, 0.5)
HULL = cavity(material('cnDugout', '#86664a', 0.8, vary='#7a5c42', vary_scale=80, bump=0.3, bump_scale=500), 0.02, 0.5)
JEEP = material('cnJeep', '#5f6b3c', 0.55, vary='#58633a', vary_scale=300)
GLASS = material('cnGlass', '#2d3d4c', 0.1)
TYRE = material('cnTyre', '#1f1f21', 0.85)

# ------------------------------------------------------------------ the sculpted shapes: metaball bodies, tapered limbs
BODIES = {}
SHAPES = {}


def part(mat):
    return SHAPES.setdefault(mat, bmesh.new())


def ball(mat, x, y, z, r, size=(1.0, 1.0, 1.0), yaw=0.0, pitch=0.0):
    BODIES.setdefault(mat, []).append((PL.p(x, y, z), r * S, size, Quaternion((0.0, 0.0, 1.0), yaw) @ Quaternion((0.0, 1.0, 0.0), pitch)))


def local(x0, y0, a, u, v):
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def limb(bm, p0, p1, r0, r1, segs=8):
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


def rhino(x0, y0, a, s, z0, graze=0.0):
    """A greater one-horned rhinoceros, s of its size: the long barrel body, its shoulder shield and rump plate parted
    by deep folds of skin, the head carried low with its one thick horn, small ears, short pillar legs."""

    def b(u, v, w, r, size=(1.0, 1.0, 1.0), pitch=0.0):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(RHINO, x, y, z0 + w * s, r * s, size, a, pitch)
    b(0.75, 0.0, 1.12, 0.6, (1.05, 0.95, 1.0))
    b(-0.6, 0.0, 1.1, 0.64, (1.1, 1.0, 1.0))
    b(0.08, 0.0, 1.0, 0.56, (1.15, 0.98, 0.95))
    b(1.55, 0.0, 1.0 - 0.45 * graze, 0.36, (1.35, 0.8, 0.85), 0.25 + 0.45 * graze)
    b(2.05, 0.0, 0.8 - 0.55 * graze, 0.25, (1.1, 0.85, 0.85))
    for v in (-1.0, 1.0):
        b(1.3, 0.2 * v, 1.38 - 0.35 * graze, 0.12, (0.6, 0.6, 1.4))
        for u in (0.75, -0.7):
            b(u, 0.36 * v, 0.55, 0.24, (1.0, 1.0, 1.9))
            b(u, 0.36 * v, 0.14, 0.22)
    b(-1.3, 0.0, 1.0, 0.07, (1.0, 1.0, 3.0))
    for n, (u, rf) in enumerate(((0.22, 0.62), (-0.2, 0.64), (1.12, 0.45))):
        ring = []
        for j in range(13):
            t = math.radians(-25.0 + 230.0 * j / 12)
            ring.append(PL.p(*local(x0, y0, a, u * s, rf * math.cos(t) * s), z0 + (1.04 + rf * math.sin(t)) * s))
        tube(f'rhinoFold{n}_{int(x0)}_{int(y0)}', FOLD, ring, 0.06 * s * S)
    root = local(x0, y0, a, 2.12 * s, 0.0) + (z0 + (0.86 - 0.55 * graze) * s,)
    tip = local(x0, y0, a, 2.3 * s, 0.0) + (z0 + (1.5 - 0.55 * graze) * s,)
    limb(part(HORN), root, tip, 0.17 * s, 0.04 * s)


def elephant(x0, y0, a, s, z0, trunk_up=False):
    """An Asian elephant, s of its size: the back highest at its middle, the twin domes of its head, small ears, no
    tusks, the trunk hanging (or raised high to spray), its legs dark with mud."""

    def b(mat, u, v, w, r, size=(1.0, 1.0, 1.0), yaw=0.0):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(mat, x, y, z0 + w * s, r * s, size, a + yaw)
    b(ELE, 0.05, 0.0, 1.95, 0.95, (1.35, 0.95, 1.05))
    b(ELE, -0.8, 0.0, 1.8, 0.82, (1.0, 0.95, 1.0))
    b(ELE, 0.75, 0.0, 1.95, 0.85, (1.0, 0.95, 1.0))
    b(ELE, 1.55, 0.0, 2.3, 0.6, (0.95, 0.85, 1.05))
    for v in (-1.0, 1.0):
        b(ELE, 1.7, 0.2 * v, 2.72, 0.33, (1.0, 1.0, 0.9))
        b(ELE, 1.3, 0.55 * v, 2.25, 0.42, (0.22, 1.0, 1.2), 0.35 * v)
        for u in (0.8, -0.85):
            for k, w in enumerate((1.4, 1.0, 0.65, 0.32)):
                b(ELE if w > 1.2 else MUD, u, 0.45 * v, w, 0.33 - 0.01 * k)
    for k in range(10):
        t = k / 9.0
        if trunk_up:
            u, w = 2.0 + 0.55 * math.sin(1.2 * t), 2.0 + 1.6 * t * t
        else:
            u, w = 2.0 + 0.18 * math.sin(math.pi * t) + 0.1 * t ** 3, 2.1 - 1.8 * t
        b(ELE, u, 0.0, w, 0.21 - 0.1 * t)
    b(ELE, -1.65, 0.0, 1.35, 0.07, (1.0, 1.0, 3.2))


def chital(x0, y0, a, s, graze):
    """A chital, s of its size: the slim rufous body with its pale belly, the neck up or down to graze, thin legs."""
    z0 = gz(x0, y0)

    def b(mat, u, w, r, size=(1.0, 1.0, 1.0), pitch=0.0):
        x, y = local(x0, y0, a, u * s, 0.0)
        ball(mat, x, y, z0 + w * s, r * s, size, a, pitch)
    b(DEER, 0.0, 0.82, 0.3, (1.7, 0.85, 0.95))
    b(BELLY, 0.0, 0.7, 0.24, (1.5, 0.8, 0.6))
    b(DEER, 0.55, 1.0 - 0.35 * graze, 0.13, (1.0, 1.0, 1.9), 0.5 + 0.8 * graze)
    b(DEER, 0.72 + 0.1 * graze, 1.32 - 0.95 * graze, 0.12, (1.7, 0.8, 0.85), 0.2 + 0.9 * graze)
    for u in (0.35, -0.35):
        for v in (-0.12, 0.12):
            hip = local(x0, y0, a, u * s, v * s) + (z0 + 0.72 * s,)
            foot = local(x0, y0, a, (u + 0.03) * s, v * s) + (z0,)
            limb(part(DEER), hip, foot, 0.06 * s, 0.035 * s)


# ------------------------------------------------------------------ the layout, tile units: kept clear before the wood and the grass
TOWER = dry(-0.95, -0.45, 0.2)
RHINO_AT = dry(0.08, -0.42, 0.26)
CALF_AT = (RHINO_AT[0] + 0.3, RHINO_AT[1] - 0.12)
HOWDAH = dry(-0.45, -0.3, 0.26)
JEEP_AT = (0.75, -0.9)
HERD = [(0.98 + 0.2 * math.cos(2.4 * k) + rng.uniform(-0.04, 0.04), -0.32 + 0.12 * math.sin(2.4 * k) + rng.uniform(-0.03, 0.03)) for k in range(6)]
for (tx, ty), tr in [(TOWER, 0.24), (RHINO_AT, 0.3), (CALF_AT, 0.16), (HOWDAH, 0.3), (JEEP_AT, 0.2)] + [(h, 0.07) for h in HERD]:
    land.occupy(tx, ty, tr)

# ------------------------------------------------------------------ the sal forest across the river, clumps on the near bank, the elephant grass


def far_bank(x, y):
    return (y - 0.45 - 0.1 * math.sin(1.7 * x + 0.6)) / 0.4


wood(land, far_bank, kind='broadleaf', size=0.16, cap=170, seed=12, density=1.1, gaps=0.15)
wood(land, (-1.25, -0.2, 0.24), kind='broadleaf', size=0.12, cap=14, seed=13)
wood(land, (1.25, -0.7, 0.2), kind='broadleaf', size=0.11, cap=10, seed=14)
wood(land, (-0.9, -1.12, 0.22), kind='broadleaf', size=0.11, cap=10, seed=16)
grass_drifts(land, lambda x, y: (0.3 - y) / 0.4, size=0.12, cap=1100, seed=15, density=2.2, colours=('#9ea64e', '#b5ad5c', '#86a148'))

# ------------------------------------------------------------------ the animals
SPOTS = []
RX, RY = RHINO_AT[0] / S, RHINO_AT[1] / S
rhino(RX, RY, math.radians(200.0), 1.6, gz(RX, RY, 2.0), graze=0.25)
CX, CY = CALF_AT[0] / S, CALF_AT[1] / S
rhino(CX, CY, math.radians(220.0), 0.95, gz(CX, CY, 1.2), graze=0.3)
wx, wy, wa = in_river(1.18, 0.2, 1)
rhino(wx / S, wy / S, wa + math.pi, 1.6, ZW - 1.45)

bx, by, ba = in_river(0.4, 0.05, -1)
BX, BY = bx / S, by / S
bz = gz(BX, BY, 1.5)
elephant(BX, BY, ba + math.radians(160.0), 1.4, bz)
SPOTS.append(local(BX, BY, ba + math.radians(160.0), 0.1 * 1.4, 0.0) + (bz + 2.95 * 1.4 - 0.1,))

HX, HY, HA = HOWDAH[0] / S, HOWDAH[1] / S, math.radians(10.0)
hz = gz(HX, HY, 3.0)
elephant(HX, HY, HA, 1.4, hz)
FLOOR = hz + 2.95 * 1.4
K.turned_box('howdah', *local(HX, HY, HA, 0.0, 0.0), 1.6, 1.7, FLOOR - 0.15, FLOOR + 0.08, HA)
for k, (u, v) in enumerate(((-0.75, -0.8), (0.75, -0.8), (0.75, 0.8), (-0.75, 0.8))):
    u2, v2 = ((0.75, -0.8), (0.75, 0.8), (-0.75, 0.8), (-0.75, -0.8))[k]
    tube(f'howdahPost{k}', WOOD, [PL.p(*local(HX, HY, HA, u, v), FLOOR), PL.p(*local(HX, HY, HA, u, v), FLOOR + 0.75)], 0.05 * S)
    tube(f'howdahRail{k}', WOOD, [PL.p(*local(HX, HY, HA, u, v), FLOOR + 0.7), PL.p(*local(HX, HY, HA, u2, v2), FLOOR + 0.7)], 0.04 * S)
SPOTS += [local(HX, HY, HA, -0.2, -0.38) + (FLOOR - 0.75,), local(HX, HY, HA, -0.2, 0.38) + (FLOOR - 0.75,),
          local(HX, HY, HA, 1.15 * 1.4, 0.0) + (hz + 2.8 * 1.4 - 0.85,)]

for k, (tx, ty) in enumerate(HERD):
    chital(tx / S, ty / S, rng.uniform(0.0, 2 * math.pi), 1.5, 1.0 if k % 3 else 0.0)


# ------------------------------------------------------------------ the dugout canoe with its boatman and visitors
def dugout(X, Y, a):
    """A dugout canoe hollowed from one sal log, drawn 1.3 times its size like the people: round in section, both
    ends rising to a point; its boatman poling at the stern, three visitors sitting."""
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v, z):
        return PL.p(X + 1.3 * (u * ca - v * sa), Y + 1.3 * (u * sa + v * ca), ZW + 1.3 * z)

    def spot(u, z):
        return X + 1.3 * u * ca, Y + 1.3 * u * sa, ZW + z
    rings = []
    for i in range(15):
        t = 2.0 * i / 14 - 1.0
        w = 0.42 * (1.0 - abs(t) ** 2.4) + 0.03
        zg = 0.3 + 0.14 * abs(t) ** 3
        outer = [(-w * math.cos(math.pi * k / 6), zg - 0.68 * math.sin(math.pi * k / 6) ** 0.8) for k in range(7)]
        inner = [(-0.84 * w * math.cos(math.pi * k / 6), zg - 0.56 * math.sin(math.pi * k / 6) ** 0.8) for k in range(6, -1, -1)]
        rings.append([at(3.6 * t, v, z) for v, z in outer + inner])
    loft('dugout', HULL, rings, cap=True, smooth=False)
    tube('dugoutPole', WOOD, [at(-2.6, 0.35, 1.9), at(-4.0, 0.55, -0.9)], 0.04 * S)
    return [spot(-2.85, -0.34), spot(-1.1, -0.95), spot(0.1, -0.95), spot(1.3, -0.95)]


kx, ky, ka = in_river(0.78, 0.1, 0)
SPOTS += dugout(kx / S, ky / S, ka)


# ------------------------------------------------------------------ the machan: the watchtower over the grass
def machan(X, Y, a):
    """A wooden watchtower on four sal posts leaning in a little, braced on each face, its deck at 6 m railed round, a
    ladder up its front, and a thatched hip roof on the posts' tops; returns the deck's height."""
    z0 = gz(X, Y, 2.6)
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v, z):
        return PL.p(X + u * ca - v * sa, Y + u * sa + v * ca, z0 + z)

    def corner(k, z):
        u, v = ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0))[k]
        h = 1.55 - 0.2 * z / 8.6
        return at(u * h, v * h, z)
    for k in range(4):
        j = (k + 1) % 4
        tube(f'machanPost{k}', WOOD, [corner(k, -0.3), corner(k, 8.6)], 0.16 * S)
        tube(f'machanBraceA{k}', WOOD, [corner(k, 0.5), corner(j, 3.0)], 0.07 * S)
        tube(f'machanBraceB{k}', WOOD, [corner(j, 3.0), corner(k, 5.6)], 0.07 * S)
        tube(f'machanRailLow{k}', WOOD, [corner(k, 6.55), corner(j, 6.55)], 0.06 * S)
        tube(f'machanRailTop{k}', WOOD, [corner(k, 7.0), corner(j, 7.0)], 0.06 * S)
    K.turned_box('deck', X, Y, 3.6, 3.6, z0 + 5.85, z0 + 6.1, a)
    for v in (-0.38, 0.38):
        tube(f'machanLadder{v}', WOOD, [at(v, -2.9, -0.2), at(v, -1.8, 5.95)], 0.05 * S)
    for i in range(1, 15):
        t = i / 15
        tube(f'machanRung{i}', WOOD, [at(-0.38, -2.9 + 1.1 * t, -0.2 + 6.15 * t), at(0.38, -2.9 + 1.1 * t, -0.2 + 6.15 * t)], 0.035 * S)
    lathe('machanRoof', THATCH, [(r * S, h * S) for r, h in ((2.8, 0.0), (2.65, 0.3), (2.0, 0.95), (1.15, 1.5), (0.35, 1.9), (0.0, 2.0))],
          (0.0, 0.0, 0.0), segs=4, matrix=Matrix.Translation(at(0.0, 0.0, 8.35)) @ Matrix.Rotation(a + math.pi / 4, 4, 'Z'))
    return z0 + 6.1


TX, TY, TA = TOWER[0] / S, TOWER[1] / S, math.radians(30.0)
deck = machan(TX, TY, TA)
SPOTS += [local(TX, TY, TA, -0.6, -0.7) + (deck,), local(TX, TY, TA, 0.7, -0.6) + (deck,)]


# ------------------------------------------------------------------ the safari jeep on the track, visitors walking with their guide
def jeep(X, Y, a):
    """An open safari jeep: its olive body, the bonnet, the windscreen, a roll bar behind the front seats, the spare
    wheel on its tail; returns the floor's height."""
    z = gz(X, Y, 2.4)
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v):
        return X + u * ca - v * sa, Y + u * sa + v * ca
    K.turned_box('jeep', X, Y, 4.3, 1.85, z + 0.5, z + 1.25, a)
    K.turned_box('jeep', *at(1.55, 0.0), 1.2, 1.75, z + 1.25, z + 1.42, a)
    K.turned_box('glass', *at(0.85, 0.0), 0.1, 1.75, z + 1.25, z + 1.9, a)
    tube('jeepBar', JEEP, [PL.p(*at(-0.2, -0.85), z + 1.25), PL.p(*at(-0.2, -0.85), z + 2.2), PL.p(*at(-0.2, 0.85), z + 2.2),
                           PL.p(*at(-0.2, 0.85), z + 1.25)], 0.05 * S)
    bm = bmesh.new()
    for u in (-1.35, 1.35):
        for v in (-0.92, 0.92):
            m = Matrix.Translation(PL.p(*at(u, v), z + 0.4)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.4 * S, radius2=0.4 * S, depth=0.3 * S, matrix=m)
    m = Matrix.Translation(PL.p(*at(-2.3, 0.0), z + 0.95)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.4 * S, radius2=0.4 * S, depth=0.25 * S, matrix=m)
    finish('jeepWheels', bm, TYRE)
    return z + 0.6


JX, JY = JEEP_AT[0] / S, JEEP_AT[1] / S
JA = math.atan2(TRACK_LINE[4][1] - TRACK_LINE[3][1], TRACK_LINE[4][0] - TRACK_LINE[3][0])
floor = jeep(JX, JY, JA)
SPOTS += [local(JX, JY, JA, 0.3, 0.42) + (floor - 0.45,), local(JX, JY, JA, -0.9, -0.42) + (floor,), local(JX, JY, JA, -1.5, 0.4) + (floor,),
          local(JX, JY, JA, -1.1, 0.05) + (floor,)]
for k in range(4):
    x, y = local(JX, JY, JA, -6.0 - 1.6 * k, 0.5 * (k % 2) - 0.25)
    SPOTS.append((x, y, gz(x, y)))
K.people(SPOTS, PL.people_scale(1.5), seed=1075)

K.build({'howdah': WOOD, 'deck': WOOD, 'jeep': JEEP, 'glass': GLASS})
for mat_, els in BODIES.items():
    mb = bpy.data.metaballs.new(f'{mat_.name}Body')
    mb.resolution = mb.render_resolution = 0.0014
    for c, r, size, q in els:
        el = mb.elements.new(type='ELLIPSOID')
        el.co = c
        el.radius = 1.6 * r
        el.size_x, el.size_y, el.size_z = size
        el.rotation = q
    mb.materials.append(mat_)
    bpy.context.collection.objects.link(bpy.data.objects.new(f'{mat_.name}Body', mb))
for mat_, bm_ in SHAPES.items():
    finish(f'{mat_.name}Shape', bm_, mat_, smooth_all=True)

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the near bank and its rhinos to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('chitwan-national-park')

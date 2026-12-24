# The Little Mermaid in Copenhagen, in the high-quality look (hq.py, parts.py), laid out in metres (the statue drawn
# far larger than life, so she is the tile's star): Edvard Eriksen's bronze mermaid, green with its patina, sitting on
# her granite boulder at the water's edge by the Langelinie promenade, her legs folded to her side and ending in fins,
# one hand on the rock and one on her knee, her head bowed. Round her the boulders she sits among, the rough granite
# stones along the shore, the granite steps down from the promenade where visitors stand to see her; the promenade
# with its paving and granite coping, benches and lamp posts, the lawn and lime trees behind it; the harbour with
# a canal tour boat and a little motor boat, and visitors.
# The figure is drawn in code (no open scan of the statue exists): gathered from ellipsoids and tapering limbs, welded
# into one smooth surface by a voxel remesh and softened, so it reads as cast bronze.
# The ground is one piece with the base (ground_tile): the harbour lies level with the base's turf top, so it runs
# over the edge at the wood band's height, and the promenade comes down to it inside the rim.
# Run: blender -b --factory-startup -P little-mermaid.py -- little-mermaid-1024.png 1024 little-mermaid.blend [samples]
import os, sys, random, itertools
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material
from parts import *

setup(base=False)
rng = random.Random(1913)
PL = Plan(0.105, origin=(0.0, 0.0))
S = PL.S
K = Kit(PL)
UID = itertools.count()


def nm(prefix):
    return f'{prefix}{next(UID)}'


M['lmBronze'] = cavity(material('lmBronze', '#6f9e88', 0.42, vary='#5a8a74', vary_scale=7, bump=0.12, bump_scale=200, metallic=0.35), 0.012, 0.45)
M['lmGranite'] = cavity(material('lmGranite', '#8f8a83', 0.85, vary='#a7a199', vary_scale=5, bump=0.6, bump_scale=90), 0.025, 0.5)
M['lmStone'] = cavity(material('lmStone', '#9d968c', 0.85, vary='#878077', vary_scale=7, bump=0.5, bump_scale=110), 0.02, 0.55)
M['lmCoping'] = cavity(material('lmCoping', '#b3aea6', 0.7, vary='#a5a098', vary_scale=40, bump=0.1, bump_scale=300), 0.01, 0.6)
M['lmGrass'] = material('lmGrass', '#6da447', 0.9, vary='#5f963f', vary_scale=10, bump=0.3, bump_scale=200)
M['lmPath'] = material('lmPath', '#cdc5b3', 0.85, vary='#bdb3a0', vary_scale=30, bump=0.25, bump_scale=320)
M['lmBank'] = material('lmBank', '#8b8274', 0.95, vary='#7a7264', vary_scale=14, bump=0.5, bump_scale=200)
M['lmShallow'] = material('lmShallow', '#3a86ab', 0.08, vary='#4391b4', vary_scale=4, coat=0.7, bump=0.05, bump_scale=40)
M['lmSea'] = material('lmSea', '#2f6f9c', 0.08, vary='#3a7ba7', vary_scale=4, coat=0.7, bump=0.05, bump_scale=40)
M['lmLeaf'] = material('lmLeaf', '#5a9a3e', 0.8, vary='#4b8a34', vary_scale=12, bump=0.35, bump_scale=110)
M['lmLeafDark'] = material('lmLeafDark', '#467f34', 0.8, vary='#3c712c', vary_scale=12, bump=0.35, bump_scale=110)
M['lmBark'] = material('lmBark', '#5e4a3a', 0.85, vary='#6e5946', vary_scale=40, bump=0.3, bump_scale=200)
M['lmPost'] = material('lmPost', '#2f4038', 0.5, metallic=0.4)
M['lmLampGlass'] = material('lmLampGlass', '#f1ead2', 0.3)
M['lmWood'] = wood_material('lmWood', '#9a6c44', '#6f4a2c')
M['lmHullBlue'] = material('lmHullBlue', '#28476e', 0.35, coat=0.5)
M['lmHullWhite'] = material('lmHullWhite', '#f2f2ef', 0.3, coat=0.5)
M['lmDeck'] = wood_material('lmDeck', '#b68a5c', '#8e663f')
M['lmCanopy'] = material('lmCanopy', '#3a4a58', 0.12, coat=0.7)
M['lmTrim'] = material('lmTrim', '#e9e7e1', 0.45)
M['lmSeat'] = material('lmSeat', '#c46e35', 0.6)
M['lmBuoy'] = material('lmBuoy', '#e8e4da', 0.5)

# ------------------------------------------------------------------ the plan: the shore runs along the camera's line, the promenade to the left, the harbour to the right
NX, NY = 0.848, -0.530                                         # across the shore, out to the water (the camera's right)
DX, DY = 0.530, 0.848                                          # along it, away from the camera


def ca(x, y):
    """A plan point's place across (c, out to the water) and along (a) the shore."""
    return x * NX + y * NY, x * DX + y * DY


def xy(c, a):
    return c * NX + a * DX, c * NY + a * DY


def P(c, a, z=0.0):
    return PL.p(*xy(c, a), z)


ACROSS = math.atan2(NY, NX)          # the way out to the water
ALONG = math.atan2(DY, DX)           # the way along the shore
TOP = 1.1                            # the promenade above the water


def shore(a):
    """Where the land's slope meets the water (c), along the shore."""
    return -0.2 + 0.3 * math.sin(a * 0.42 + 0.6)


def gh(c, a):
    """The ground in metres above the water: the promenade, the slope of the shore down into the water, the water."""
    s = shore(a)
    if c <= s - 2.4:
        return TOP + 0.08 * sst(s - 6.6, s - 9.0, c)
    t = (c - (s - 2.4)) / 2.9
    return max(0.0, TOP - 1.45 * sst(0.0, 1.0, t))


LAWN, PATH, BANK, SHALLOW, SEA = range(5)


def pick(z, nz, x, y):
    c, a = ca(x / S, y / S)
    s = shore(a)
    if gh(c, a) < 0.02:                  # by the ground's own height, so the land brought down at the rim keeps its colour
        return SHALLOW if c < s + 1.1 + 0.3 * math.sin(a * 0.7) else SEA
    if c > s - 2.45:
        return BANK
    if c > s - 6.6:
        return PATH
    return LAWN


land = ground_tile(lambda x, y: gh(*ca(x / S, y / S)) * S, [M['lmGrass'], M['lmPath'], M['lmBank'], M['lmShallow'], M['lmSea']], pick,
                   rings=340, segs=1000)


# ------------------------------------------------------------------ sculpting: a frame, and the welded figures and rocks
class Frame:
    """A figure's own axes: u forward along `heading`, v to its left, w up, from (x, y, z) in the plan, in units
    of k metres."""

    def __init__(self, x, y, z, heading, k):
        self.x, self.y, self.z, self.h, self.k = x, y, z, heading, k
        self.fx, self.fy = math.cos(heading), math.sin(heading)

    def plan(self, u, v, w):
        k = self.k
        return (self.x + k * (u * self.fx - v * self.fy), self.y + k * (u * self.fy + v * self.fx), self.z + k * w)

    def p(self, u, v, w):
        return PL.p(*self.plan(u, v, w))

    def t(self, m):
        return m * self.k * S

    def rot(self):
        return Matrix.Rotation(self.h, 4, 'Z')


class Sculpt:
    """An organic form gathered from ellipsoids and tapering limbs in one mesh and welded into one smooth surface by
    a voxel remesh and a softening pass (with `relief`, a cloudy displacement first, for rock)."""

    def __init__(self, name, mat, voxel=0.0017, soften=4, relief=0.0, grain=0.035, subdiv=3):
        self.name, self.mat, self.voxel, self.soften, self.relief, self.grain = name, mat, voxel, soften, relief, grain
        self.subdiv = subdiv            # finer for a figure seen large, so no facets of its parts show through the weld
        self.bm = bmesh.new()

    def ell(self, f, u, v, w, a, b, c, pitch=0.0, yaw=0.0, roll=0.0):
        m = (Matrix.Translation(f.p(u, v, w)) @ f.rot() @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(-pitch, 4, 'Y')
             @ Matrix.Rotation(roll, 4, 'X') @ Matrix.Diagonal((f.t(a), f.t(b), f.t(c), 1.0)))
        bmesh.ops.create_icosphere(self.bm, subdivisions=self.subdiv, radius=1.0, matrix=m)

    def limb(self, f, a, b, r0, r1):
        p0, p1 = f.p(*a), f.p(*b)
        d = p1 - p0
        rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(self.bm, cap_ends=True, segments=8 * 2 ** (self.subdiv - 2), radius1=f.t(r0), radius2=f.t(r1), depth=d.length,
                              matrix=Matrix.Translation((p0 + p1) / 2) @ rot)
        for p, r in ((p0, r0), (p1, r1)):
            bmesh.ops.create_icosphere(self.bm, subdivisions=self.subdiv - 1, radius=f.t(r), matrix=Matrix.Translation(p))

    def done(self):
        ob = finish(self.name, self.bm, self.mat, smooth_all=True)
        rm = ob.modifiers.new('weld', 'REMESH')
        rm.mode = 'VOXEL'
        rm.voxel_size = self.voxel
        rm.use_smooth_shade = True
        if self.relief:
            tex = bpy.data.textures.new(self.name + 'Relief', 'CLOUDS')
            tex.noise_scale = self.grain
            tex.noise_depth = 3
            dm = ob.modifiers.new('relief', 'DISPLACE')
            dm.texture = tex
            dm.texture_coords = 'GLOBAL'
            dm.strength = self.relief
            dm.mid_level = 0.5
        if self.soften:
            sm = ob.modifiers.new('soften', 'SMOOTH')
            sm.factor = 0.5
            sm.iterations = self.soften
        return ob


PLAN1 = Frame(0.0, 0.0, 0.0, ALONG, 1.0)      # metres in the shore's own axes: u along, v back towards the land (-c), w up


def shore_frame(c, a, z=0.0):
    x, y = xy(c, a)
    return Frame(x, y, z, 0.0, 1.0)


# ------------------------------------------------------------------ the mermaid's boulders
MC, MA = 1.55, -0.6                  # her boulder at the water's edge off the steps
SEAT = 3.08                          # where she sits on it
ROCKS = Sculpt('lmBoulders', M['lmGranite'], voxel=0.0026, soften=2, relief=0.028, grain=0.055)
F0 = shore_frame(MC, MA)
for dc, da, z, a, b, c in ((0.0, 0.0, 1.2, 2.7, 2.35, 1.55), (0.0, 0.0, 0.25, 3.1, 2.7, 0.85), (0.4, 0.7, 0.15, 2.5, 2.2, 0.6), (-0.15, -0.1, 2.1, 1.75, 1.55, 0.7), (1.4, 2.1, 0.6, 1.8, 1.55, 1.1),
                           (-1.2, -2.0, 0.4, 1.5, 1.35, 0.85), (1.9, -2.0, 0.2, 1.3, 1.15, 0.65), (-2.4, 0.6, 0.35, 1.2, 1.05, 0.7),
                           (0.7, 1.2, 1.65, 1.2, 1.05, 0.75), (-1.0, 1.6, 0.9, 1.1, 1.0, 0.7), (0.9, -1.2, 1.3, 1.2, 1.1, 0.7)):
    dc, da, z, a, b, c = (1.12 * q for q in (dc, da, z, a, b, c))       # the pile a little larger than life, like her
    ROCKS.ell(F0, dc * NX + da * DX, dc * NY + da * DY, z, a, b, c, yaw=rng.uniform(0, math.pi), pitch=rng.uniform(-0.15, 0.15))

# ------------------------------------------------------------------ the mermaid
HEAD = math.radians(183.0)           # she faces the shore, turned a little to the camera
MF = Frame(*xy(MC + 0.3, MA - 0.15), SEAT, HEAD, 9.5)
# the boulder's broad top under her, her hand and her folded legs, so nothing of her floats
ROCKS.ell(MF, 0.07, 0.08, -0.13, 0.42, 0.4, 0.145, yaw=0.3)
ROCKS.ell(MF, -0.02, 0.3, -0.12, 0.3, 0.22, 0.13, yaw=0.6)
ROCKS.done()


def mermaid(sc, f):
    """Seated on the rock: hips, the thighs turned to her left, the shins folded back along her left side and ending
    in fins; the slim body leaning forward, the shoulders, the right arm straight down to the rock, the left hand on
    her knee; the neck and the bowed head turned down to her left, her hair gathered behind and falling down her back."""
    E = lambda *a, **k: sc.ell(f, *a, **k)
    L = lambda *a: sc.limb(f, *a)
    E(0.0, 0.0, 0.1, 0.14, 0.17, 0.11)                                   # the hips
    E(0.16, 0.11, 0.08, 0.2, 0.08, 0.07, yaw=0.5)                        # the thighs to the knees
    E(0.17, 0.03, 0.13, 0.2, 0.08, 0.07, yaw=0.45)
    L((0.31, 0.22, 0.08), (0.05, 0.36, 0.03), 0.06, 0.04)                # the shins folded back
    L((0.33, 0.13, 0.14), (0.08, 0.29, 0.08), 0.06, 0.04)
    for (u, v, w) in ((0.03, 0.37, 0.03), (0.06, 0.3, 0.08)):           # the broad fins at the ankles, spread apart
        E(u - 0.13, v + 0.07, w - 0.01, 0.17, 0.065, 0.018, yaw=0.85)
        E(u - 0.14, v - 0.06, w, 0.17, 0.065, 0.018, yaw=-0.6)
    E(0.01, 0.0, 0.26, 0.09, 0.115, 0.13)                                # the waist
    E(0.04, 0.0, 0.41, 0.1, 0.13, 0.1, pitch=-0.15)                      # the ribs
    for s in (-1, 1):
        E(0.11, s * 0.05, 0.41, 0.045, 0.05, 0.05)
    E(0.02, 0.0, 0.5, 0.075, 0.165, 0.05)                                # the shoulders
    L((0.03, 0.01, 0.52), (0.08, 0.03, 0.61), 0.037, 0.032)              # the neck
    E(0.1, 0.04, 0.655, 0.07, 0.058, 0.08, pitch=-0.45, yaw=0.35)        # the head, bowed
    E(0.15, 0.055, 0.625, 0.03, 0.03, 0.036, pitch=-0.45, yaw=0.35)      # the face and chin
    E(0.075, 0.04, 0.695, 0.07, 0.064, 0.05, pitch=-0.3)                 # the hair over the crown
    E(0.025, 0.035, 0.685, 0.04, 0.04, 0.04)                             # the knot
    E(-0.04, 0.0, 0.5, 0.035, 0.09, 0.12)                                # falling down her back
    L((0.01, -0.155, 0.5), (-0.02, -0.21, 0.3), 0.034, 0.028)            # the right arm to the rock
    L((-0.02, -0.21, 0.3), (0.0, -0.225, 0.07), 0.028, 0.022)
    E(0.03, -0.23, 0.035, 0.05, 0.025, 0.02)
    L((0.01, 0.155, 0.5), (0.1, 0.22, 0.33), 0.034, 0.028)               # the left arm to her knee
    L((0.1, 0.22, 0.33), (0.24, 0.2, 0.19), 0.028, 0.022)
    E(0.28, 0.2, 0.17, 0.05, 0.03, 0.02, pitch=-0.4)


MER = Sculpt('lmMermaid', M['lmBronze'], voxel=0.0012, soften=4, subdiv=5)
mermaid(MER, MF)
MER.done()


# ------------------------------------------------------------------ the shore's stones, the coping, the steps down
STEP_A = (-6.2, -3.6)                # the steps' reach along the shore


def on_steps(c, a, m=0.0):
    return STEP_A[0] - m < a < STEP_A[1] + m and c > shore(a) - 2.6


RIP = Sculpt('lmShoreStones', M['lmStone'], voxel=0.003, soften=2, relief=0.022, grain=0.045)
a = -12.0
while a < 12.0:
    for row in range(3):
        c = shore(a) - 2.2 + row * 1.05 + rng.uniform(-0.25, 0.25)
        aa = a + rng.uniform(-0.3, 0.3) + row * 0.4
        x, y = xy(c, aa)
        if math.hypot(x, y) > 12.2 or on_steps(c, aa, 0.6) or math.hypot(c - MC, aa - MA) < 3.2:
            continue
        r = rng.uniform(0.45, 0.75)
        z = gh(c, aa) - r * 0.15
        RIP.ell(shore_frame(c, aa), 0.0, 0.0, z, r * rng.uniform(1.0, 1.3), r, r * rng.uniform(0.5, 0.7), yaw=rng.uniform(0, math.pi))
    a += 0.95
RIP.done()
# the granite coping along the promenade's edge
a = -12.0
while a < 12.0:
    c = shore(a) - 2.55
    x, y = xy(c, a)
    if math.hypot(x, y) < 12.0 and not (STEP_A[0] - 0.1 < a < STEP_A[1] + 0.1):
        K.turned_box('coping', x, y, 0.55, 1.15, TOP - 0.4, TOP + 0.22, ALONG)
    a += 1.2
# the granite steps from the promenade down towards her, and the landing at their foot
s_mid = shore((STEP_A[0] + STEP_A[1]) / 2)
for k in range(5):
    c0 = s_mid - 2.6 + 0.62 * k
    x, y = xy(c0 + 0.31, (STEP_A[0] + STEP_A[1]) / 2)
    K.turned_box('coping', x, y, 1.26, STEP_A[1] - STEP_A[0], -0.6, TOP + 0.08 - 0.22 * k, ACROSS)
x, y = xy(s_mid + 0.75, (STEP_A[0] + STEP_A[1]) / 2)
K.turned_box('coping', x, y, 1.6, STEP_A[1] - STEP_A[0] + 0.6, -0.6, 0.22, ACROSS)
for s_ in (-1, 1):                                           # the cheeks either side of the steps
    a_ = (STEP_A[0] - 0.25) if s_ < 0 else (STEP_A[1] + 0.25)
    for k in range(5):
        c0 = s_mid - 2.6 + 0.62 * k
        x, y = xy(c0 + 0.31, a_)
        K.turned_box('coping', x, y, 0.64, 0.5, -0.6, TOP + 0.3 - 0.22 * k, ACROSS)


# ------------------------------------------------------------------ the promenade: benches, lamp posts, the lime trees
def bench(c, a):
    """A park bench facing the water: its slatted seat and back on cast-iron ends."""
    z = gh(c, a)
    for k in range(3):
        x, y = xy(c - 0.22 + 0.17 * k, a)
        K.turned_box('wood', x, y, 0.13, 1.9, z + 0.42, z + 0.47, ACROSS)
    for k in range(2):
        x, y = xy(c - 0.33, a)
        K.turned_box('wood', x, y, 0.05, 1.9, z + 0.58 + 0.17 * k, z + 0.7 + 0.17 * k, ACROSS)
    for s_ in (-1, 1):
        x, y = xy(c - 0.05, a + s_ * 0.85)
        K.turned_box('post', x, y, 0.5, 0.06, z - 0.05, z + 0.42, ACROSS)
        x, y = xy(c - 0.33, a + s_ * 0.85)
        K.turned_box('post', x, y, 0.06, 0.06, z - 0.05, z + 0.95, ACROSS)


def lamp(c, a):
    """A Copenhagen lamp post: its base, the slim post and the lantern with its cap."""
    z = gh(c, a)
    base = P(c, a, z)
    lathe(nm('lmLamp'), M['lmPost'], [(0.16 * S, 0.0), (0.14 * S, 0.45 * S), (0.07 * S, 0.6 * S), (0.06 * S, 3.6 * S), (0.1 * S, 3.7 * S), (0.0, 3.75 * S)],
          base, segs=12, smooth=True)
    lathe(nm('lmLantern'), M['lmLampGlass'], [(0.12 * S, 0.0), (0.24 * S, 0.3 * S), (0.24 * S, 0.5 * S), (0.0, 0.5 * S)], base + Vector((0, 0, 3.72 * S)), segs=12, smooth=True)
    lathe(nm('lmLampCap'), M['lmPost'], [(0.3 * S, 0.0), (0.12 * S, 0.18 * S), (0.0, 0.3 * S)], base + Vector((0, 0, 4.2 * S)), segs=12, smooth=True)


def lime(name, c, a, h, r):
    """A lime tree: its trunk and limbs, the crown a group of soft rounded masses."""
    tr = random.Random(sum(map(ord, name)))
    z = gh(c, a)
    x, y = xy(c, a)
    lathe(name + 'Trunk', M['lmBark'], [(0.35 * S, 0.0), (0.24 * S, 0.5 * S), (0.2 * S, h * 0.45 * S), (0.0, h * 0.5 * S)], PL.p(x, y, z), segs=10, smooth=True)
    for k in range(3):
        ang = 2 * math.pi * k / 3 + tr.random()
        bar(f'{name}Limb{k}', M['lmBark'], PL.p(x, y, z + h * 0.4), PL.p(x + r * 0.35 * math.cos(ang), y + r * 0.35 * math.sin(ang), z + h * 0.62), 0.18 * S)
    blobs = [(PL.p(x, y, z + h * 0.78), r * 0.72 * S, 0.9)]
    for k in range(7):
        ang = 2 * math.pi * k / 7 + tr.random()
        blobs.append((PL.p(x + math.cos(ang) * r * 0.52, y + math.sin(ang) * r * 0.52, z + h * tr.uniform(0.6, 0.76)), r * tr.uniform(0.45, 0.6) * S, 0.85))
    for k in range(3):
        ang = 2 * math.pi * k / 3 + tr.random()
        blobs.append((PL.p(x + math.cos(ang) * r * 0.25, y + math.sin(ang) * r * 0.25, z + h * 0.96), r * 0.42 * S, 0.85))
    blob_cloud(name, M['lmLeaf' if tr.random() < 0.5 else 'lmLeafDark'], blobs, subdivisions=3)


for a in (-7.4, 2.6):
    bench(shore(a) - 6.6, a)
for a in (-9.4, -1.6, 6.2):
    lamp(shore(a) - 6.8, a)
for j, (c, a, h, r) in enumerate(((-9.0, -5.4, 4.9, 2.0), (-9.4, 0.0, 5.2, 2.1), (-8.8, 5.4, 4.9, 2.0), (-7.9, -9.0, 4.4, 1.7),
                                     (-12.0, -2.6, 4.6, 1.7))):
    lime(f'lmLime{j}', c, a, h, r)


# ------------------------------------------------------------------ the harbour: a canal tour boat and a little motor boat
def hull(name, c, a, ang, L, B, free, draft, mat, deck):
    """A boat's hull lofted through its sections, from the rounded stern to the sharp bow: the sides flaring
    to the bilge, the bottom rising to the stem, the sheer rising at the bow; its deck laid on top."""
    x0, y0 = xy(c, a)
    ux, uy = math.cos(ang), math.sin(ang)
    rings = []
    n = 18
    for i in range(n + 1):
        t = i / n
        bow = max(0.0, (t - 0.55) / 0.45)
        hw = max(0.03, B / 2 * (1.0 - bow ** 1.7) * (0.82 + 0.18 * min(1.0, t / 0.1)))
        keel = -draft * (1.0 - 0.75 * bow ** 1.4)
        sheer = free + 0.35 * bow ** 2
        u = -L / 2 + L * t
        sec = [(hw, sheer), (hw * 0.98, sheer * 0.4), (hw * 0.9, keel * 0.6), (hw * 0.55, keel * 0.95), (0.0, keel),
               (-hw * 0.55, keel * 0.95), (-hw * 0.9, keel * 0.6), (-hw * 0.98, sheer * 0.4), (-hw, sheer), (0.0, sheer + 0.04)]
        rings.append([PL.p(x0 + ux * u - uy * v, y0 + uy * u + ux * v, z) for v, z in sec])
    loft(name, mat, rings)
    return x0, y0, ux, uy


def boat_box(role, x0, y0, ux, uy, u0, u1, hw, z0, z1):
    K.turned_box(role, x0 + ux * (u0 + u1) / 2, y0 + uy * (u0 + u1) / 2, u1 - u0, 2 * hw, z0, z1, math.atan2(uy, ux))


# the open canal-tour boat: a long low hull, its gunwale, rows of benches with their backs, the wheelhouse at the stern
x0, y0, ux, uy = hull('lmTourHull', 8.3, -5.2, ALONG + 0.08, 9.0, 2.8, 0.7, 0.5, M['lmHullBlue'], M['lmDeck'])
boat_box('trim', x0, y0, ux, uy, -4.3, 2.6, 1.4, 0.7, 0.86)
for k in range(7):
    u0 = -2.9 + 0.72 * k
    boat_box('seat', x0, y0, ux, uy, u0, u0 + 0.34, 1.0, 0.72, 0.96)
    boat_box('seat', x0, y0, ux, uy, u0 - 0.06, u0, 1.0, 0.96, 1.26)
boat_box('trim', x0, y0, ux, uy, -4.1, -3.3, 0.85, 0.7, 1.8)
boat_box('canopy', x0, y0, ux, uy, -4.0, -3.4, 0.88, 1.25, 1.66)
boat_box('trim', x0, y0, ux, uy, -4.2, -3.2, 0.95, 1.8, 1.88)
BOAT_SPOTS = [(x0 + ux * 1.9 - uy * 0.5, y0 + uy * 1.9 + ux * 0.5, 0.74), (x0 - ux * 1.6 + uy * 0.55, y0 - uy * 1.6 - ux * 0.55, 0.74)]
# the little motor boat: white hull, wooden deck, windscreen
x0, y0, ux, uy = hull('lmMotorHull', 8.4, 5.4, ALONG + math.pi - 0.25, 4.6, 1.8, 0.55, 0.35, M['lmHullWhite'], M['lmDeck'])
boat_box('deck', x0, y0, ux, uy, -2.1, 0.9, 0.72, 0.5, 0.6)
boat_box('canopy', x0, y0, ux, uy, 0.4, 0.55, 0.7, 0.6, 1.0)
boat_box('trim', x0, y0, ux, uy, -1.6, -0.6, 0.5, 0.6, 0.95)
# three swans out on the harbour: the body, the tail raised, the neck curving up to the head
M['lmSwan'] = material('lmSwan', '#f3f1ea', 0.6)
SW = Sculpt('lmSwans', M['lmSwan'], voxel=0.0012, soften=3, subdiv=4)
for c, a, h in ((9.6, -0.4, 2.4), (10.5, 0.7, 2.1), (9.1, 1.5, 2.7)):
    f = Frame(*xy(c, a), 0.0, h, 1.5)
    SW.ell(f, 0.0, 0.0, 0.16, 0.5, 0.28, 0.2)
    SW.ell(f, -0.42, 0.0, 0.26, 0.16, 0.12, 0.08, pitch=0.5)
    SW.limb(f, (0.34, 0.0, 0.26), (0.5, 0.0, 0.58), 0.075, 0.065)
    SW.limb(f, (0.5, 0.0, 0.58), (0.46, 0.0, 0.86), 0.065, 0.055)
    SW.limb(f, (0.46, 0.0, 0.86), (0.56, 0.0, 0.98), 0.055, 0.05)
    SW.ell(f, 0.62, 0.0, 0.98, 0.1, 0.055, 0.06)
SW.done()

# ------------------------------------------------------------------ visitors
K.people(BOAT_SPOTS + [(*xy(shore(-4.4) - 1.1, -4.4), 0.62), (*xy(shore(-5.4) - 0.3, -5.4), 0.3), (*xy(shore(-8.8) - 4.0, -8.8), TOP),
          (*xy(shore(-2.6) - 3.6, -2.6), TOP), (*xy(shore(1.6) - 4.2, 1.6), TOP), (*xy(shore(4.6) - 3.4, 4.6), TOP), (*xy(shore(8.2) - 4.6, 8.2), TOP),
          (*xy(shore(-1.2) - 8.4, -1.2), TOP + 0.05)],
         PL.people_scale(1.5), seed=1913)

K.build({'coping': M['lmCoping'], 'wood': M['lmWood'], 'post': M['lmPost'], 'trim': M['lmTrim'], 'canopy': M['lmCanopy'], 'seat': M['lmSeat'],
         'deck': M['lmDeck']})
render('little-mermaid')

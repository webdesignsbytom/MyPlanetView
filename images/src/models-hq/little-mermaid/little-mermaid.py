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

    def boulder(self, f, u, v, w, a, b, c, n=3.3, yaw=0.0):
        """A rounded boulder: a superellipsoid (exponent n) at (u, v, w), half-sizes a, b, c, so its top is broad and
        flattish, its sides full down to its widest at the centre's height, with no ledge anywhere."""
        m = Matrix.Translation(f.p(u, v, w)) @ f.rot() @ Matrix.Rotation(yaw, 4, 'Z')
        e = 2.0 / n
        for vt in bmesh.ops.create_icosphere(self.bm, subdivisions=5, radius=1.0)['verts']:
            x, y, z = vt.co
            r = math.hypot(x, y)
            k = r ** e / r if r > 1e-9 else 0.0
            vt.co = m @ Vector((f.t(a) * x * k, f.t(b) * y * k, f.t(c) * math.copysign(abs(z) ** e, z)))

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
ROCKS = Sculpt('lmBoulders', M['lmGranite'], voxel=0.0026, soften=4, relief=0.028, grain=0.055)
F0 = shore_frame(MC, MA)
for dc, da, z, a, b, c in ((1.4, 2.1, 0.6, 1.8, 1.55, 1.1),
                           (-1.2, -2.0, 0.4, 1.5, 1.35, 0.85), (1.9, -2.0, 0.2, 1.3, 1.15, 0.65), (-2.4, 0.6, 0.35, 1.2, 1.05, 0.7),
                           (0.7, 1.2, 1.65, 1.2, 1.05, 0.75), (-1.0, 1.6, 0.9, 1.1, 1.0, 0.7), (0.9, -1.2, 1.3, 1.2, 1.1, 0.7)):
    dc, da, z, a, b, c = (1.12 * q for q in (dc, da, z, a, b, c))       # the pile a little larger than life, like her
    ROCKS.ell(F0, dc * NX + da * DX, dc * NY + da * DY, z, a, b, c, yaw=rng.uniform(0, math.pi), pitch=rng.uniform(-0.15, 0.15))
# her boulder, broadest at the waterline and rounding up to the seat, and the smaller one against it under her tail
for dc, da, z, a, b, c in ((0.0, 0.0, 0.6, 4.6, 4.2, 2.52), (3.5, -2.4, 0.4, 2.3, 2.1, 2.55)):
    ROCKS.boulder(F0, dc * NX + da * DX, dc * NY + da * DY, z, a, b, c, yaw=rng.uniform(0, math.pi))

# ------------------------------------------------------------------ the mermaid
HEAD = math.radians(183.0)           # she faces the shore, turned a little to the camera
MF = Frame(*xy(MC + 0.3, MA - 0.15), SEAT, HEAD, 10.5)
# the boulder's broad top under her, her hand and her folded legs, so nothing of her floats
ROCKS.done()


def mermaid(sc, f):
    """Seated on the rock like Eriksen's bronze: a slim young woman, her hips on the stone, her legs folded to her
    left and drawn back along her side, narrowing past the ankles into the tail with one small forked fin; the
    slender body upright and leaning a little forward, the right hand resting on the rock beside her, the left on
    her knee; the neck and the head bowed and turned to her left towards the water, her hair gathered in a bun."""
    E = lambda *a, **k: sc.ell(f, *a, **k)
    L = lambda *a: sc.limb(f, *a)
    E(0.0, 0.0, 0.085, 0.11, 0.12, 0.08)                                 # the hips
    L((0.03, -0.05, 0.08), (0.24, 0.09, 0.1), 0.068, 0.046)              # the thighs, to the knees ahead and to her left
    L((0.01, 0.05, 0.06), (0.2, 0.19, 0.055), 0.068, 0.046)
    L((0.24, 0.09, 0.1), (0.05, 0.29, 0.06), 0.046, 0.03)                # the shins drawn back along her left side
    L((0.2, 0.19, 0.055), (0.03, 0.33, 0.035), 0.046, 0.03)
    L((0.04, 0.31, 0.04), (-0.1, 0.35, 0.0), 0.034, 0.02)               # the ankles together, narrowing into the tail
    for yaw in (0.55, -0.35):                                            # the small forked fin at its end, on the stone
        E(-0.15, 0.355, -0.005, 0.06, 0.028, 0.01, yaw=math.pi + yaw, pitch=0.1)
    E(0.0, 0.0, 0.19, 0.065, 0.085, 0.09)                                # the slim waist
    E(0.025, 0.0, 0.31, 0.068, 0.098, 0.085, pitch=-0.12)                # the ribs
    for s in (-1, 1):
        E(0.085, s * 0.043, 0.315, 0.03, 0.034, 0.034)                   # the breasts
    E(0.025, 0.0, 0.4, 0.05, 0.118, 0.035)                               # the shoulders
    L((0.035, 0.01, 0.41), (0.075, 0.03, 0.49), 0.026, 0.023)            # the neck
    E(0.1, 0.05, 0.54, 0.052, 0.044, 0.062, pitch=-0.5, yaw=0.6)         # the head, bowed and turned to her left
    E(0.135, 0.072, 0.52, 0.022, 0.022, 0.03, pitch=-0.5, yaw=0.6)       # the face and chin
    E(0.088, 0.045, 0.565, 0.052, 0.047, 0.038, pitch=-0.3, yaw=0.6)     # the hair over the crown
    E(0.055, 0.02, 0.575, 0.03, 0.03, 0.028)                             # the bun
    L((0.02, -0.11, 0.395), (0.0, -0.155, 0.235), 0.025, 0.021)          # the right arm straight down to the rock
    L((0.0, -0.155, 0.235), (0.025, -0.175, 0.0), 0.021, 0.017)
    E(0.055, -0.18, -0.025, 0.04, 0.022, 0.011)                          # its hand flat on the stone
    L((0.03, 0.11, 0.395), (0.1, 0.165, 0.25), 0.025, 0.021)             # the left arm to her knee
    L((0.1, 0.165, 0.25), (0.2, 0.15, 0.135), 0.021, 0.017)
    E(0.225, 0.135, 0.12, 0.034, 0.02, 0.011, pitch=-0.3)


MER = Sculpt('lmMermaid', M['lmBronze'], voxel=0.0011, soften=30, subdiv=5)
mermaid(MER, MF)
MER.done()


# ------------------------------------------------------------------ the promenade's granite kerb, the boulders below it
# the kerb: one long smooth granite edge along the paved walk, its top rounded
KERB = [(-0.27, TOP - 0.35), (0.27, TOP - 0.35), (0.27, TOP + 0.1), (0.24, TOP + 0.16), (0.17, TOP + 0.2), (0.06, TOP + 0.22),
        (-0.06, TOP + 0.22), (-0.17, TOP + 0.2), (-0.24, TOP + 0.16), (-0.27, TOP + 0.1)]
kr = []
a = -12.5
while a <= 12.5:
    c = shore(a) - 2.5
    if math.hypot(*xy(c, a)) < 11.9:
        kr.append([P(c + v, a, z) for v, z in KERB])
    a += 0.2
loft('lmKerb', M['lmCoping'], kr, smooth=False)
# rounded granite boulders of every size from under the kerb down into the water, clear of her own pile
RIP = Sculpt('lmShoreStones', M['lmStone'], voxel=0.003, soften=2, relief=0.02, grain=0.05)
a = -12.0
while a < 12.0:
    for j in range(3):
        s0 = shore(a)
        c = rng.uniform(s0 - 2.1, s0 + 1.3)
        aa = a + rng.uniform(-0.35, 0.35)
        x, y = xy(c, aa)
        if math.hypot(x, y) > 11.8 or math.hypot(c - MC, aa - MA) < 3.0:
            continue
        r = rng.uniform(0.35, 0.65) + 0.45 * rng.random() * (c - (s0 - 2.1)) / 3.4
        z = gh(c, aa) - r * 0.3
        RIP.ell(shore_frame(c, aa), 0.0, 0.0, z, r * rng.uniform(1.0, 1.35), r, r * rng.uniform(0.55, 0.75), yaw=rng.uniform(0, math.pi))
    a += 0.75
RIP.done()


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
def hull_ends(t):
    """How far into the bow and into the rounded stern a hull's station t (0 stern, 1 bow) lies, 0 to 1."""
    return max(0.0, (t - 0.55) / 0.45), max(0.0, (0.1 - t) / 0.1)


def hull_sheer(t, free):
    """The sheer: low amidships, curving up a little to the stern and well up to the bow."""
    return free + 0.1 * ((t - 0.45) / 0.55) ** 2 + 0.45 * hull_ends(t)[0] ** 2


def well_floor(t, free):
    """The floor of an open hull's well, shallower into the bow and the stern."""
    bow, stern = hull_ends(t)
    return hull_sheer(t, free) - 0.4 * (1.0 - max(bow, stern) ** 0.7)


def hull(name, c, a, ang, L, B, free, draft, mat, deck, open_=False):
    """A boat's hull lofted through its sections, from the rounded stern to the sharp raised bow: the sides flaring
    to the bilge, the bottom rising to the stem, the sheer curving up to the bow and a little at the stern. An open
    hull is a shell: its gunwale round a well whose floor (in the deck's wood) carries the benches."""
    x0, y0 = xy(c, a)
    ux, uy = math.cos(ang), math.sin(ang)
    rings = []
    n = 40
    for i in range(n + 1):
        t = i / n
        bow, stern = hull_ends(t)
        hw = max(0.03, B / 2 * (1.0 - bow ** 1.7) * math.sqrt(max(0.0, 1.0 - stern ** 2)))
        keel = -draft * (1.0 - 0.75 * bow ** 1.4) * (1.0 - 0.4 * stern ** 2)
        sheer = hull_sheer(t, free)
        u = -L / 2 + L * t
        sec = [(hw, sheer), (hw * 0.98, sheer * 0.4), (hw * 0.9, keel * 0.6), (hw * 0.55, keel * 0.95), (0.0, keel),
               (-hw * 0.55, keel * 0.95), (-hw * 0.9, keel * 0.6), (-hw * 0.98, sheer * 0.4), (-hw, sheer)]
        if open_:
            wt = min(0.12, hw * 0.4)
            well = sheer - well_floor(t, free)
            sec += [(-(hw - wt), sheer), (-(hw - wt) * 0.95, sheer - well), ((hw - wt) * 0.95, sheer - well), (hw - wt, sheer)]
        else:
            sec += [(0.0, sheer + 0.04)]
        rings.append([PL.p(x0 + ux * u - uy * v, y0 + uy * u + ux * v, z) for v, z in sec])
    ob = loft(name, mat, rings)
    if open_:
        ob.data.materials.append(deck)
        for poly in ob.data.polygons:
            if poly.normal.z > 0.85 and poly.center.z < PL.p(x0, y0, free - 0.2).z:
                poly.material_index = 1
    return x0, y0, ux, uy


def boat_box(role, x0, y0, ux, uy, u0, u1, hw, z0, z1):
    K.turned_box(role, x0 + ux * (u0 + u1) / 2, y0 + uy * (u0 + u1) / 2, u1 - u0, 2 * hw, z0, z1, math.atan2(uy, ux))


# the open canal-tour boat: a long low open hull, its raised bow and rounded stern, rows of benches in its well
x0, y0, ux, uy = hull('lmTourHull', 9.0, -4.6, ALONG + 0.08, 9.0, 2.8, 0.75, 0.5, M['lmHullBlue'], M['lmDeck'], open_=True)
for k in range(6):
    u0 = -2.9 + 0.72 * k
    fl = well_floor((u0 + 4.5) / 9.0, 0.75)
    boat_box('seat', x0, y0, ux, uy, u0, u0 + 0.34, 1.0, fl - 0.05, fl + 0.32)
    boat_box('seat', x0, y0, ux, uy, u0 - 0.06, u0, 1.0, fl + 0.32, fl + 0.58)
BOAT_SPOTS = [(x0 + ux * 1.9, y0 + uy * 1.9, well_floor(6.4 / 9.0, 0.75)), (x0 - ux * 3.55, y0 - uy * 3.55, well_floor(0.95 / 9.0, 0.75))]
# the little motor boat: white hull, wooden deck, windscreen
x0, y0, ux, uy = hull('lmMotorHull', 8.4, 5.4, ALONG + math.pi - 0.25, 4.6, 1.8, 0.55, 0.35, M['lmHullWhite'], M['lmDeck'])
boat_box('deck', x0, y0, ux, uy, -2.1, 0.9, 0.72, 0.5, 0.6)
boat_box('canopy', x0, y0, ux, uy, 0.4, 0.55, 0.7, 0.6, 1.0)
boat_box('trim', x0, y0, ux, uy, -1.6, -0.6, 0.5, 0.6, 0.95)
# three swans out on the harbour: the body, the tail raised, the neck curving up to the head
M['lmSwan'] = material('lmSwan', '#f3f1ea', 0.6)
SW = Sculpt('lmSwans', M['lmSwan'], voxel=0.0012, soften=3, subdiv=4)
for c, a, h in ((10.0, 0.9, 2.4), (10.9, 1.7, 2.1), (9.6, 1.9, 2.7)):
    f = Frame(*xy(c, a), 0.0, h, 1.5)
    SW.ell(f, 0.0, 0.0, 0.16, 0.5, 0.28, 0.2)
    SW.ell(f, -0.42, 0.0, 0.26, 0.16, 0.12, 0.08, pitch=0.5)
    SW.limb(f, (0.34, 0.0, 0.26), (0.5, 0.0, 0.58), 0.075, 0.065)
    SW.limb(f, (0.5, 0.0, 0.58), (0.46, 0.0, 0.86), 0.065, 0.055)
    SW.limb(f, (0.46, 0.0, 0.86), (0.56, 0.0, 0.98), 0.055, 0.05)
    SW.ell(f, 0.62, 0.0, 0.98, 0.1, 0.055, 0.06)
SW.done()

# ------------------------------------------------------------------ visitors
K.people(BOAT_SPOTS + [(*xy(shore(-4.4) - 3.3, -4.4), TOP), (*xy(shore(-6.2) - 4.4, -6.2), TOP), (*xy(shore(-8.8) - 4.0, -8.8), TOP),
          (*xy(shore(-2.6) - 3.6, -2.6), TOP), (*xy(shore(1.6) - 4.2, 1.6), TOP), (*xy(shore(4.6) - 3.4, 4.6), TOP), (*xy(shore(8.2) - 4.6, 8.2), TOP),
          (*xy(shore(-1.2) - 8.4, -1.2), TOP + 0.05)],
         PL.people_scale(1.5), seed=1913)

K.build({'coping': M['lmCoping'], 'wood': M['lmWood'], 'post': M['lmPost'], 'trim': M['lmTrim'], 'canopy': M['lmCanopy'], 'seat': M['lmSeat'],
         'deck': M['lmDeck']})
render('little-mermaid')

# Wadi Al-Hitan, Whale Valley, in the high-quality look (hq.py, parts.py), laid out in metres: the open
# desert of Egypt's Western Desert where the bones of the first whales lie where they died in a sea forty
# million years gone. In the middle lies a Basilosaurus skeleton the length of a bus, its long spine
# curving through the sand, the ribs splayed either side of its chest, the long-snouted skull with its
# teeth, the little front flippers; a ring of stones marks it off and a wooden sign stands by it, visitors
# and their guide on the path of lined stones that leads to it from the museum. A second skeleton, half
# buried, lies to the front left, and a third, smaller, at the front. Round them the wind has carved the soft pale rock: mushroom rocks with
# dark hard caps on narrowing stems, conical buttes under dark caps at the back left, and at the
# back right a flat-topped hill under its dark caprock, its sides gullied, scree at its foot. At the right
# the museum, its domes and vaults of mud plaster half sunk in the sand. Sand ripples everywhere, dark
# stones broken from the caps scattered over it. The scale is shrunk for the rock, the skeletons at real
# size, the people at real size.
# Run: blender -b --factory-startup -P wadi-al-hitan-whale-valley.py -- wadi-al-hitan-whale-valley-1024.png 1024 wadi-al-hitan-whale-valley.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise
import numpy as np

setup(base=False)
rng = random.Random(501833)
PL = Plan(0.06, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: the desert's heights in metres
STEP = 0.1
AXIS = np.arange(-26.0, 26.0 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def field(sigma, seed):
    g = np.random.default_rng(seed).standard_normal(GX.shape)
    t = np.arange(-3.0 * sigma, 3.0 * sigma + STEP, STEP)
    ker = np.exp(-0.5 * (t / sigma) ** 2)
    for axis in (0, 1):
        g = np.apply_along_axis(np.convolve, axis, g, ker / ker.sum(), mode='same')
    return np.clip(0.5 + 0.18 * g / g.std(), 0.0, 1.0)


def at(X, Y):
    return (min(len(AXIS) - 1, max(0, int(round((Y - AXIS[0]) / STEP)))), min(len(AXIS) - 1, max(0, int(round((X - AXIS[0]) / STEP)))))


def sample(grid, X, Y):
    fx = np.clip((np.asarray(X) - AXIS[0]) / STEP, 0.0, len(AXIS) - 1.001)
    fy = np.clip((np.asarray(Y) - AXIS[0]) / STEP, 0.0, len(AXIS) - 1.001)
    i, j = fx.astype(int), fy.astype(int)
    a, b = fx - i, fy - j
    return grid[j, i] * (1 - a) * (1 - b) + grid[j, i + 1] * a * (1 - b) + grid[j + 1, i] * (1 - a) * b + grid[j + 1, i + 1] * a * b


SAND_H = 0.35 + 0.7 * (field(5.0, 1) - 0.5) + 0.25 * (field(1.6, 2) - 0.5)      # low drifts of sand
# the flat-topped hill at the back right: steep gullied sides under a dark caprock, scree at its foot
MX, MY, MR, MH = 8.0, 10.5, 5.5, 8.0
ANG = np.arctan2(GY - MY, GX - MX)
GULLY = np.zeros(GX.shape)
for k, (f, a) in enumerate(((5, 0.9), (8, 0.55), (13, 0.35))):
    GULLY += a * np.sin(f * ANG + 1.7 * k)
MD = np.hypot((GX - MX) / 1.15, GY - MY) + 0.55 * GULLY + 1.6 * (field(2.0, 3) - 0.5)
MESA = MH * sstep(MR + 2.2, MR - 0.4, MD) + 0.25 * (field(1.5, 4) - 0.5) * (MD < MR)
TALUS = 1.8 * sstep(MR + 7.5, MR + 1.5, MD) ** 1.4
# the conical buttes at the back left: a talus skirt, gullied cliffs, a dark caprock on the flat top
BUTTE = np.zeros(GX.shape)
BTAL = np.zeros(GX.shape)
CAPZ = np.where((MESA > 0.5) & (MD < MR + 1.2), MH - 1.6, 1e9)
for k, (cx, cy, R, H) in enumerate(((-10.5, 10.0, 3.4, 6.5), (-16.0, 1.5, 2.6, 5.0), (-2.0, 16.5, 2.4, 4.2))):
    ang = np.arctan2(GY - cy, GX - cx)
    g = 0.8 * np.sin(5 * ang + k) + 0.5 * np.sin(9 * ang + 2 * k) + 0.3 * np.sin(14 * ang + 3 * k)
    d = np.hypot(GX - cx, GY - cy) + 0.12 * R * g + 0.8 * (field(1.5, 20 + k) - 0.5)
    body = H * (0.22 * sstep(1.75 * R, 0.95 * R, d) + 0.78 * sstep(0.98 * R, 0.6 * R, d)) + 0.2 * (field(1.2, 30 + k) - 0.5) * (d < 0.6 * R)
    BUTTE = np.maximum(BUTTE, body)
    BTAL = np.maximum(BTAL, sstep(1.9 * R, 1.0 * R, d))
    CAPZ = np.where(d < 1.0 * R, np.minimum(CAPZ, H - 1.0), CAPZ)
HEIGHT = np.maximum(SAND_H, np.maximum(MESA, np.maximum(TALUS + SAND_H, BUTTE + SAND_H * 0.5)))
SKIRT = np.maximum(TALUS / 1.8, BTAL)


def raw_ground(X, Y):
    return float(sample(HEIGHT, X, Y))


def ground(X, Y):
    """The ground's height as the tile lays it: hq.py's ground_tile brings ground above G down to G over a
    band inside the rim (the side band the wood's height), so whatever stands near the rim sits on it."""
    h = raw_ground(X, Y)
    if h <= 0.0:
        return h
    band = min(max(1.2 * h * S, 0.04), 0.3)
    t = min(1.0, max(0.0, (PLINTH_R - 0.01 - PL.r(X, Y) * S) / band))
    return h * t * t * (3.0 - 2.0 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


class Nodes:
    def __init__(self, mat):
        self.nt = mat.node_tree
        self.n, self.l = self.nt.nodes, self.nt.links
        self.bsdf = self.n['Principled BSDF']
        self.obj = self.n.new('ShaderNodeTexCoord').outputs['Object']

    def noise(self, metres, detail=4.0, rough=0.5):
        tex = self.n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        tex.inputs['Detail'].default_value = detail
        tex.inputs['Roughness'].default_value = rough
        self.l.new(self.obj, tex.inputs['Vector'])
        return tex.outputs['Fac']

    def ramp(self, fac, stops):
        rp = self.n.new('ShaderNodeValToRGB')
        els = rp.color_ramp.elements
        els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
        els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
        for p, c in stops[1:-1]:
            els.new(p).color = lin(c)
        self.l.new(fac, rp.inputs['Fac'])
        return rp.outputs['Color']

    def bump(self, height, strength):
        b = self.n.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = strength
        b.inputs['Distance'].default_value = 0.002
        self.l.new(height, b.inputs['Height'])
        self.l.new(b.outputs['Normal'], self.bsdf.inputs['Normal'])


def sand():
    """The desert's sand: warm pale gold, wind ripples pressed in it (bump only, a wave bent by noise)."""
    mat = material('whSand', '#e0c38c', 0.95)
    k = Nodes(mat)
    col = k.ramp(k.noise(3.0, detail=2.0), [(0.35, '#d8b981'), (0.65, '#e6cb96')])
    k.l.new(col, k.bsdf.inputs['Base Color'])
    wave = k.n.new('ShaderNodeTexWave')
    wave.inputs['Scale'].default_value = 1.0 / (0.55 * S) / 6.28
    wave.inputs['Distortion'].default_value = 6.0
    wave.inputs['Detail'].default_value = 2.0
    wave.inputs['Detail Scale'].default_value = 1.5
    k.l.new(k.obj, wave.inputs['Vector'])
    k.bump(wave.outputs['Fac'], 0.12)
    return mat


def soft_rock(name, base, light, dark):
    """The soft pale rock the wind carves: mottled, pitted and knobbly by its bump, never banded."""
    mat = material(name, base, 0.9)
    k = Nodes(mat)
    col = k.ramp(k.noise(1.4, detail=4.0), [(0.3, dark), (0.5, base), (0.72, light)])
    k.l.new(col, k.bsdf.inputs['Base Color'])
    b1 = k.noise(0.5, detail=6.0, rough=0.65)
    k.bump(b1, 0.7)
    return mat


SAND = sand()
ROCK = soft_rock('whRock', '#d2b48a', '#e2c8a0', '#b8966c')
CAP = soft_rock('whCap', '#6e5640', '#86684c', '#55402e')
SCREE = material('whScree', '#c4a274', 0.95, vary='#a88660', vary_scale=80, bump=0.6, bump_scale=900)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    h = z / S
    if h > CAPZ[j, i]:
        return 2
    if nz < 0.78:
        return 1
    if SKIRT[j, i] > 0.3 and nz < 0.95:
        return 3
    return 0


land = ground_tile(lambda x, y: raw_ground(*plan_of(x, y)) * S, [SAND, ROCK, CAP, SCREE], pick, rings=340, segs=1150)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the mushroom rocks: a pale stem narrowing under its dark hard cap
def mushroom(cx, cy, r, h, seed):
    """A mushroom rock: a pale stem flaring to the sand, pinched in where the blown sand cut it, under
    a heavy dark cap wider than the stem; its plan wobbling and its faces knobbly with noise."""
    lr = random.Random(seed)
    ph = [lr.uniform(0, 6.28) for _ in range(3)]
    z0 = ground(cx, cy) - 0.4
    prof = ((0.0, 1.25), (0.15 * h, 1.0), (0.35 * h, 0.62), (0.55 * h, 0.5), (0.68 * h, 0.62), (0.74 * h, 1.05), (0.82 * h, 1.18),
            (0.92 * h, 1.12), (0.98 * h, 0.9), (h, 0.55), (h + 0.15, 0.0))
    n = 40
    bm = bmesh.new()
    rows = []
    for z, f in prof:
        row = []
        for k in range(n):
            t = 2 * math.pi * k / n
            R = r * (1.0 + 0.15 * math.cos(t + ph[0]) + 0.09 * math.cos(2 * t + ph[1]) + 0.05 * math.cos(3 * t + ph[2]))
            x, y = cx + R * f * math.cos(t), cy + R * f * math.sin(t)
            push = (0.28 * noise.noise(Vector((x * 0.7 + seed, y * 0.7, z * 0.8))) + 0.1 * noise.noise(Vector((x * 2.2, y * 2.2, z * 2.2 + seed)))) * min(1.0, r / 1.5) * (f > 0.01)
            row.append(bm.verts.new(PL.p(cx + (R * f + push) * math.cos(t), cy + (R * f + push) * math.sin(t), z0 + z)))
        rows.append(row)
    for ri, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(n):
            f = bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
            f.material_index = 1 if prof[ri][0] >= 0.7 * h else 0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    multi(f'whMushroom{seed}', bm, [ROCK, CAP])


for n_, (x, y, r, h) in enumerate(((-7.0, 2.5, 1.9, 5.5), (-3.0, 7.5, 1.5, 4.4), (3.5, 4.0, 1.7, 4.8), (16.0, 2.0, 1.6, 4.4), (-17.0, -8.0, 1.7, 4.6),
                                   (0.5, 11.5, 1.2, 3.4), (-12.0, -2.0, 1.1, 3.0))):
    mushroom(x, y, r, h, n_ + 1)

# the dark stones broken from the caps, lying in the skirts at the foot of the hills only
stones = []
for _ in range(6000):
    x, y = rng.uniform(-25.0, 25.0), rng.uniform(-25.0, 25.0)
    j, i = at(x, y)
    if PL.r(x, y) > PL.reach - 0.8 or HEIGHT[j, i] > SAND_H[j, i] + 1.2 or SKIRT[j, i] < 0.08:
        continue
    if rng.random() > 0.8 * SKIRT[j, i]:
        continue
    r = rng.uniform(0.1, 0.3) * (1.0 + 0.6 * SKIRT[j, i])
    stones.append((PL.p(x, y, ground(x, y) + 0.3 * r), r * S, 0.6))
    if len(stones) > 220:
        break
blob_cloud('whStones', material('whStone', '#5e4a38', 0.8, vary='#4e3c2e', vary_scale=200), stones, subdivisions=1)

# ------------------------------------------------------------------ the skeletons
BONE = material('whBone', '#6e5a46', 0.75, vary='#5e4c3c', vary_scale=300, bump=0.4, bump_scale=1500, emission=('#6e5a46', 0.06))
BONE_BM = bmesh.new()
TOOTH = bmesh.new()


def limb(bm, p0, p1, r0, r1, segs=8):
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


def blob(bm, x, y, z, rx, ry, rz, yaw, segs=10):
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(6, segs // 2), radius=1.0, matrix=m)


def skeleton(path, sink=0.0, ribs=True, skull=True, flippers=True, scale=1.0):
    """A Basilosaurus lying on its side in the sand along `path` (head first): the vertebrae, big
    through the chest and the long body, small down the tail, each a centrum with its spine and
    side processes; the ribs splayed out either side over the chest; the long skull and jaw with its
    teeth; the small front flippers."""
    pts = np.array(path)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    cum = np.concatenate(([0.0], np.cumsum(seg)))
    n = int(cum[-1] / (0.42 * scale))
    for k in range(n):
        s_ = k / (n - 1)
        d = s_ * cum[-1]
        x, y = float(np.interp(d, cum, pts[:, 0])), float(np.interp(d, cum, pts[:, 1]))
        x2, y2 = float(np.interp(d + 0.1, cum, pts[:, 0])), float(np.interp(d + 0.1, cum, pts[:, 1]))
        a = math.atan2(y2 - y, x2 - x)
        size = scale * (0.28 + 0.2 * math.sin(math.pi * min(1.0, s_ / 0.75)) ** 0.6) * (1.0 - 0.75 * max(0.0, s_ - 0.75) / 0.25)
        z = ground(x, y) + size * 0.55 - sink
        ca, sa = math.cos(a), math.sin(a)
        limb(BONE_BM, (x - 0.16 * scale * ca, y - 0.16 * scale * sa, z), (x + 0.16 * scale * ca, y + 0.16 * scale * sa, z), size * 0.62, size * 0.62, 10)
        limb(BONE_BM, (x, y, z), (x - 0.06 * ca, y - 0.06 * sa, z + size * 1.5), size * 0.22, size * 0.12, 6)   # the spine standing up
        for v in (-1.0, 1.0):                     # the side processes
            limb(BONE_BM, (x, y, z), (x - v * size * 1.3 * sa, y + v * size * 1.3 * ca, z - size * 0.15), size * 0.16, size * 0.08, 6)
        if ribs and 0.06 < s_ < 0.3:
            for v in (-1.0, 1.0):
                L = scale * (1.4 + 1.2 * math.sin(math.pi * (s_ - 0.06) / 0.24))
                p0 = (x - v * 0.25 * sa, y + v * 0.25 * ca, z)
                p1 = (x - v * 0.55 * L * sa + 0.15 * L * ca, y + v * 0.55 * L * ca + 0.15 * L * sa, z + 0.25 * L)
                p2 = (x - v * L * sa + 0.35 * L * ca, y + v * L * ca + 0.35 * L * sa, ground(x, y) + 0.05)
                limb(BONE_BM, p0, p1, 0.07 * scale, 0.06 * scale, 6)
                limb(BONE_BM, p1, p2, 0.06 * scale, 0.04 * scale, 6)
        if k == int(0.08 * n) and flippers:
            for v in (-1.0, 1.0):                 # the front flippers: the upper arm and fanned fingers
                bx, by = x - v * 0.7 * scale * sa, y + v * 0.7 * scale * ca
                ex, ey = bx - v * 1.0 * scale * sa + 0.4 * scale * ca, by + v * 1.0 * scale * ca + 0.4 * scale * sa
                limb(BONE_BM, (bx, by, ground(bx, by) + 0.15), (ex, ey, ground(ex, ey) + 0.1), 0.12 * scale, 0.09 * scale, 6)
                for f in (-0.35, 0.0, 0.35):
                    fa = a + math.pi / 2 * v + f - 0.4 * v
                    limb(BONE_BM, (ex, ey, ground(ex, ey) + 0.08), (ex + 0.8 * scale * math.cos(fa), ey + 0.8 * scale * math.sin(fa), ground(ex, ey) + 0.05), 0.06 * scale, 0.03 * scale, 5)
    if skull:                                     # the skull: a long snout, the jaw beside it, teeth
        x, y = float(pts[0, 0]), float(pts[0, 1])
        a = math.atan2(float(pts[0, 1] - pts[1, 1]), float(pts[0, 0] - pts[1, 0]))
        ca, sa = math.cos(a), math.sin(a)
        z = ground(x, y) + 0.25 * scale - sink
        blob(BONE_BM, x + 0.3 * scale * ca, y + 0.3 * scale * sa, z + 0.1, 0.55 * scale, 0.42 * scale, 0.32 * scale, a, 14)
        limb(BONE_BM, (x + 0.5 * scale * ca, y + 0.5 * scale * sa, z + 0.15), (x + 1.75 * scale * ca, y + 1.75 * scale * sa, z), 0.26 * scale, 0.07 * scale, 10)
        jx, jy = x - 0.25 * scale * sa, y + 0.25 * scale * ca
        limb(BONE_BM, (jx + 0.2 * scale * ca, jy + 0.2 * scale * sa, z - 0.12), (jx + 1.7 * scale * ca + 0.35 * scale * sa, jy + 1.7 * scale * sa - 0.35 * scale * ca, z - 0.18), 0.13 * scale, 0.05 * scale, 8)
        for t in np.linspace(0.75, 1.6, 6):
            tx, ty = x + t * scale * ca, y + t * scale * sa
            limb(TOOTH, (tx, ty, z), (tx + 0.04 * ca, ty + 0.04 * sa, z - 0.22 * scale), 0.05 * scale, 0.01 * scale, 5)


skeleton([(-12.0, -3.6), (-9.6, -4.3), (-6.3, -5.3), (-3.0, -5.6), (0.3, -4.9), (3.2, -3.7), (5.5, -3.5), (7.4, -4.2)], scale=1.2)
skeleton([(-14.0, -12.0), (-11.5, -13.2), (-8.5, -13.8), (-5.8, -13.3), (-4.0, -12.4)], sink=0.25, ribs=True, skull=True, flippers=False, scale=1.0)
skeleton([(-6.5, -19.0), (-4.0, -19.9), (-1.0, -20.1), (1.6, -19.4)], sink=0.3, ribs=True, skull=True, flippers=False, scale=0.85)
finish('whBones', BONE_BM, BONE, smooth_all=True)
finish('whTeeth', TOOTH, material('whTooth', '#e6dcc4', 0.5), smooth_all=True)

# the ring of stones round the great skeleton, its sign, the path of lined stones from the museum
ring_ = []
for k in range(96):
    t = 2 * math.pi * k / 96
    x, y = -2.3 + 11.6 * math.cos(t), -4.6 + 4.4 * math.sin(t)
    ring_.append((PL.p(x, y, ground(x, y) + 0.06), rng.uniform(0.17, 0.24) * S, 0.65))
PATH = [(-2.3 + 11.6 * math.cos(-0.75), -4.6 + 4.4 * math.sin(-0.75)), (5.6, -11.5), (6.0, -15.5), (8.0, -19.0)]
for (x0, y0), (x1, y1) in zip(PATH, PATH[1:]):
    L = math.hypot(x1 - x0, y1 - y0)
    for k in range(int(L / 0.55)):
        t = k * 0.55 / L
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        for v in (-1.0, 1.0):
            ring_.append((PL.p(x + v * 1.0 * nx, y + v * 1.0 * ny, ground(x, y) + 0.05), rng.uniform(0.13, 0.19) * S, 0.65))
blob_cloud('whMarkers', material('whMarker', '#ece2cc', 0.85), ring_, subdivisions=1)
SX, SY = -1.5, -10.0
SZ = ground(SX, SY)
for dx in (-0.7, 0.7):
    K.box('post', SX + dx - 0.07, SY - 0.07, SX + dx + 0.07, SY + 0.07, SZ - 0.3, SZ + 1.6)
K.box('board', SX - 0.95, SY - 0.06, SX + 0.95, SY + 0.04, SZ + 0.85, SZ + 1.75)
K.box('boardFace', SX - 0.82, SY - 0.09, SX + 0.82, SY - 0.05, SZ + 0.95, SZ + 1.65)

# ------------------------------------------------------------------ the museum: domes and vaults of mud plaster, half sunk in the sand
PLASTER = material('whPlaster', '#d6b082', 0.9, vary='#c9a274', vary_scale=200, bump=0.4, bump_scale=900)
UX, UY = 13.5, -12.5
UZ = ground(UX, UY) - 0.6
lathe('whDrum', PLASTER, [(4.6 * S, -0.5 * S), (4.6 * S, 2.2 * S), (4.9 * S, 2.25 * S), (4.9 * S, 2.6 * S), (4.6 * S, 2.65 * S)], PL.p(UX, UY, UZ), segs=48)
K.dome(UX, UY, UZ + 2.6, 4.5, 3.4, PLASTER, name='whDome')
lathe('whCrown', PLASTER, [(0.9 * S, 0.0), (0.9 * S, 0.7 * S), (1.1 * S, 0.75 * S), (0.0, 1.0 * S)], PL.p(UX, UY, UZ + 5.85), segs=24, smooth=True)
for k in range(8):                                # the drum's arched windows in their frames
    a = 2 * math.pi * (k + 0.5) / 8
    c, s_ = math.cos(a), math.sin(a)
    K.window(UX + 4.6 * c, UY + 4.6 * s_, UZ + 0.6, 0.9, 1.3, c, s_, shape='round', frame='trim', glass='glass', bars=False, sill=True)
for k, (dx, dy, r) in enumerate(((-1.5, 5.6, 1.9), (4.5, 3.8, 1.9))):   # the little domes round it
    x, y = UX + dx, UY + dy
    if PL.r(x, y) + r > PL.reach - 0.6:
        continue
    z = ground(x, y) - 0.5
    lathe(f'whSmallDrum{k}', PLASTER, [(r * S, -0.4 * S), (r * S, 1.4 * S), ((r + 0.2) * S, 1.45 * S), ((r + 0.2) * S, 1.7 * S), (r * S, 1.75 * S)], PL.p(x, y, z), segs=32)
    K.dome(x, y, z + 1.7, r * 0.95, r * 0.8, PLASTER, name=f'whSmallDome{k}')
    c, s_ = math.cos(math.atan2(-dy, -dx) + math.pi), math.sin(math.atan2(-dy, -dx) + math.pi)
    K.window(x + r * c, y + r * s_, z + 0.5, 0.6, 0.8, c, s_, shape='round', frame='trim', glass='glass', bars=False, sill=False)
EA = math.radians(235.0)                          # the entrance: a vaulted porch to the path, its arch framed
EX, EY = UX + 5.2 * math.cos(EA), UY + 5.2 * math.sin(EA)
K.turned_box('porch', EX, EY, 3.4, 3.2, UZ, UZ + 2.6, EA)
ca, sa = math.cos(EA), math.sin(EA)
K.opening('door', EX + 1.7 * ca, EY + 1.7 * sa, UZ + 0.6, 1.4, 1.8, ca, sa, 'round', 0.3)
K.opening('trim', EX + 1.7 * ca, EY + 1.7 * sa, UZ + 0.5, 1.9, 2.15, ca, sa, 'round', 0.2)
bm_v = bmesh.new()                                # the porch's barrel vault
vault = []
for k in range(9):
    th = math.pi * k / 8
    vault.append((1.6 * math.cos(th), 2.6 + 1.0 * math.sin(th)))
ring0 = [bm_v.verts.new(PL.p(EX - 1.75 * ca - v * sa, EY - 1.75 * sa + v * ca, UZ + z)) for v, z in vault]
ring1 = [bm_v.verts.new(PL.p(EX + 1.75 * ca - v * sa, EY + 1.75 * sa + v * ca, UZ + z)) for v, z in vault]
add_prism(bm_v, ring0, ring1)
finish('whVault', bm_v, PLASTER, smooth_sides=True)

K.build({'post': material('whPost', '#6e5236', 0.8), 'board': material('whBoard', '#8a6a46', 0.8), 'boardFace': material('whBoardFace', '#e8dcc0', 0.7),
         'trim': material('whTrim', '#e4cfa8', 0.8), 'glass': material('whGlass', '#3e4a52', 0.2), 'porch': PLASTER, 'door': material('whDoor', '#4a3424', 0.8)}, 'wh')

# ------------------------------------------------------------------ the people: visitors and their guide at the skeleton, more on the path
spots = [(x, y, ground(x, y)) for x, y in ((1.2, -9.8), (2.6, -10.4), (4.0, -9.9), (-3.5, -10.3), (5.8, -12.8), (6.6, -16.8))]
K.people(spots, PL.people_scale(1.5), seed=501833)

R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')  # the skeleton side on to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('wadi-al-hitan-whale-valley')

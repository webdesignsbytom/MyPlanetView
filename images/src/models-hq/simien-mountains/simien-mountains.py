# The Simien Mountains in the high-quality look (hq.py, parts.py), laid out in metres: one headland of
# the great escarpment. Its top is afroalpine grassland, golden-green and tufted with tussocks, running
# to the brink; there it breaks off all round in a sheer cliff of basalt, four lava flows stacked one
# on another, each a face of columns with long dark stains down it, fluted into buttresses that run the
# whole height, its narrow grassy ledges coming and going. Under it scree, then the green valley, giant
# heath in clumps, and pinnacles of basalt columns, kinked and broken off aslant, rising from it. On
# the grassy edge a troop of gelada monkeys graze and sit, the males in their long brown capes, every
# one with the red patch on its chest; giant lobelias stand behind them, some in flower; a walia ibex
# with its great curved horns stands on a rock at the tip of the promontory; three hikers come along
# the edge path behind an armed scout, at real size. The cliff is drawn 7.5 m high, a sliver of its
# height, the headland ending in cliff on every side so nothing is cut at the tile's edge, and the
# geladas half as large again as life, the ibex a third, so the edge and the animals fill the tile.
# Run: blender -b --factory-startup -P simien-mountains.py -- simien-mountains-1024.png 1024 simien-mountains.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(504315)
PL = Plan(0.1, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: a height grid in metres
TOP = 7.5                                         # the brink's height above the valley floor under the cloud
FOOT = 1.2                                        # where the cliff meets its scree
STEP = 0.05
AXIS = np.arange(-15.2, 15.2 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def edge_y(x):
    """Where the brink runs along the front: out to a promontory on the left, back into a bay on the right."""
    return (-3.6 - 1.8 * np.exp(-((x + 3.5) / 3.2) ** 2) + 1.2 * np.exp(-((x - 5.0) / 2.8) ** 2) + 0.35 * np.sin(x / 2.6 + 0.4)
            + 0.3 * np.sin(x / 0.95 + 1.3))       # buttresses and bays


def out_at(x, y):
    """Metres out past the headland's edge, all round (negative on its top), its corners rounded: out past
    the front brink, past its ends and its back."""
    e = edge_y(x) - y
    f = 10.0 * (np.cbrt(((np.abs(x) + 0.3 * np.sin(y / 0.95 + 0.4)) / 10.0) ** 3 + (np.clip(y - 1.5, 0.0, None) / 6.0) ** 3) - 1.0)
    return 0.5 * (e + f) + 0.5 * np.sqrt((e - f) ** 2 + 2.0)


def w_at(x, y):
    """How far out the cliff's foot lies from its brink: sheerest under the front."""
    return 0.75 + 0.35 * (1.0 - (1.0 - sstep(6.0, 10.0, np.abs(x))) * (1.0 - sstep(0.0, 4.0, y)))


PATH = [(-9.6, 3.0), (-8.0, 1.2), (-5.0, 0.4), (0.0, 0.6), (5.0, 1.9), (8.5, 1.2), (9.6, 3.2)]


def to_path(x, y):
    """Metres to the edge path."""
    best = np.full(np.shape(x), 1e9)
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, np.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


OUT, W = out_at(GX, GY), w_at(GX, GY)
ROLL = 0.25 * np.sin(GX / 3.1) * np.cos(GY / 3.7) + 0.1 * np.sin(GX / 1.3 + GY / 1.7)
INLAND = np.clip(-OUT, 0.0, None)
PLATEAU = TOP + 0.04 * INLAND + ROLL - 0.35 * (1.0 - np.clip(INLAND / 1.2, 0.0, 1.0)) ** 2 - 0.06 * np.exp(-(to_path(GX, GY) / 0.5) ** 2)
TALUS = FOOT * (1.0 - np.clip((OUT - W) / 3.5, 0.0, 1.0)) ** 1.5 + 0.12 * np.sin(GX / 1.9) * np.sin(GY / 2.3)   # scree aprons down to the valley
HEIGHT = np.where(OUT <= -0.3, PLATEAU, np.where(OUT < W - 0.2, FOOT - 0.6, TALUS))   # under the cliff (its own mesh) a hidden trench


def at(X, Y):
    """The grid cell nearest a plan point."""
    return (min(len(AXIS) - 1, max(0, int(round((Y - AXIS[0]) / STEP)))), min(len(AXIS) - 1, max(0, int(round((X - AXIS[0]) / STEP)))))


def sample(grid, X, Y):
    """Bilinear lookup of a grid at plan points (arrays or numbers)."""
    fx = np.clip((np.asarray(X) - AXIS[0]) / STEP, 0.0, len(AXIS) - 1.001)
    fy = np.clip((np.asarray(Y) - AXIS[0]) / STEP, 0.0, len(AXIS) - 1.001)
    i, j = fx.astype(int), fy.astype(int)
    a, b = fx - i, fy - j
    return grid[j, i] * (1 - a) * (1 - b) + grid[j, i + 1] * a * (1 - b) + grid[j + 1, i] * (1 - a) * b + grid[j + 1, i + 1] * a * b


def ground(X, Y):
    return float(sample(HEIGHT, X, Y))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


class Nodes:
    """Shorthand for building a material's nodes."""

    def __init__(self, mat):
        self.nt = mat.node_tree
        self.n, self.l = self.nt.nodes, self.nt.links
        self.bsdf = self.n['Principled BSDF']
        self.obj = self.n.new('ShaderNodeTexCoord').outputs['Object']

    def mapped(self, squash):
        mp = self.n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = squash
        self.l.new(self.obj, mp.inputs['Vector'])
        return mp.outputs['Vector']

    def noise(self, metres, squash=(1.0, 1.0, 1.0), detail=4.0):
        tex = self.n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        tex.inputs['Detail'].default_value = detail
        self.l.new(self.mapped(squash), tex.inputs['Vector'])
        return tex.outputs['Fac']

    def span(self, value, a, b, lo=0.0, hi=1.0):
        mr = self.n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = a, b
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = lo, hi
        self.l.new(value, mr.inputs['Value'])
        return mr.outputs['Result']

    def attr(self, name):
        a = self.n.new('ShaderNodeAttribute')
        a.attribute_name = name
        return a.outputs['Fac']

    def times(self, a, b):
        m = self.n.new('ShaderNodeMath')
        m.operation = 'MULTIPLY'
        self.l.new(a, m.inputs[0])
        self.l.new(b, m.inputs[1])
        return m.outputs[0]

    def mix(self, fac, a, b):
        mx = self.n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        self.l.new(fac, mx.inputs['Factor'])
        self.l.new(a, mx.inputs[6])
        mx.inputs[7].default_value = lin(b)
        return mx.outputs[2]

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


def grass():
    """Afroalpine grassland: golden and green by turns, pale dry tufts, shade between the tussocks."""
    mat = material('smGrass', '#a6a25a', 0.95)
    k = Nodes(mat)
    col = k.ramp(k.noise(3.0, detail=3.0), [(0.35, '#9a9a50'), (0.5, '#b0a85e'), (0.65, '#8c9a4c')])
    col = k.mix(k.span(k.noise(0.4, detail=4.0), 0.58, 0.68, 0.0, 0.5), col, '#c6b872')
    col = k.mix(k.span(k.noise(0.25, detail=3.0), 0.66, 0.72, 0.0, 0.45), col, '#676c3e')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.2, detail=5.0), 0.5)
    return mat


def basalt(name, banded=True):
    """Basalt: each lava flow's weathered top a brown band under its ledge (`flow`), then a sheer face of
    dark columns, each facet catching the light its own way."""
    mat = material(name, '#524c47', 0.9)
    k = Nodes(mat)
    if banded:
        col = k.ramp(k.attr('flow'), [(0.0, '#685e50'), (0.3, '#615950'), (0.6, '#544e49'), (1.0, '#4a4541')])
    else:
        col = k.ramp(k.noise(2.0, detail=3.0), [(0.4, '#4c4743'), (0.6, '#5a534d')])
    streak = k.noise(0.5, squash=(1.0, 1.0, 0.1), detail=3.0)
    col = k.mix(k.span(streak, 0.5, 0.64, 0.0, 0.6), col, '#36322f')
    col = k.mix(k.span(streak, 0.42, 0.3, 0.0, 0.4), col, '#7a736b')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.4, detail=6.0), 0.5)
    return mat


GRASS = grass()
BASALT = basalt('smBasalt')
MATS = [GRASS, BASALT, material('smPath', '#8f7c62', 0.95, vary='#9c8a6e', vary_scale=40, bump=0.3),
        material('smScree', '#5f5a52', 0.95, vary='#6b655c', vary_scale=120, bump=0.8, bump_scale=600),
        material('smValley', '#647048', 0.95, vary='#717d52', vary_scale=40), material('smEarth', '#6e5a48', 0.9, vary='#5e4c3c')]
PATHD = to_path(GX, GY)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if OUT[j, i] > W[j, i] - 0.3:
        return 3 if z > 0.5 * S else 4
    if PATHD[j, i] < 0.45 and OUT[j, i] < 0.0:
        return 2
    return 0 if nz > 0.8 else 1


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, MATS, pick, rings=480, segs=1500, side=lambda z, x, y: 5)
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
BEFORE = set(bpy.data.objects)
K_ = Kit(PL)

# ------------------------------------------------------------------ the cliff: a section of four lava flows swept round the headland's edge
RIM_C = (0.0, 1.0)
N_EDGE = 1400
reach_r = np.arange(0.5, 16.0, 0.01)
EDGE_PTS = []
for t in 2.0 * math.pi * np.arange(N_EDGE) / N_EDGE:
    o = out_at(RIM_C[0] + reach_r * math.cos(t), RIM_C[1] + reach_r * math.sin(t))
    k = int(np.argmax(o >= 0.0))
    r = reach_r[k - 1] + 0.01 * (-o[k - 1]) / (o[k] - o[k - 1])
    EDGE_PTS.append((RIM_C[0] + r * math.cos(t), RIM_C[1] + r * math.sin(t)))
EX, EY_ = np.array([p_[0] for p_ in EDGE_PTS]), np.array([p_[1] for p_ in EDGE_PTS])
GXN = (out_at(EX + 0.01, EY_) - out_at(EX - 0.01, EY_)) / 0.02
GYN = (out_at(EX, EY_ + 0.01) - out_at(EX, EY_ - 0.01)) / 0.02
NX, NY = GXN / np.hypot(GXN, GYN), GYN / np.hypot(GXN, GYN)
ARC = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(EX), np.diff(EY_)))])


def tri(u):
    """A triangle wave, 0 to 1: the columns' facets."""
    return np.abs(2.0 * (u - np.floor(u + 0.5)))


def section(n):
    """The cliff's cross-section at edge point n: (out, up, how far down its flow) from a lip of turf over
    the brink, four sheer faces of columns, each on a narrow grassy ledge, down into the scree."""
    x, y, a = EX[n], EY_[n], ARC[n]
    w = float(w_at(x, y))
    top = float(sample(PLATEAU, x, y))
    hs = [1.0 + 0.35 * math.sin(a / 5.0 + 2.0 * i) + 0.15 * math.sin(a / 1.9 + 3.0 * i) for i in range(4)]
    fws = [0.13 + 0.05 * math.sin(a / 3.1 + i) for i in range(4)]
    lws = [0.3 * max(0.0, math.sin(a / 4.3 + 1.7 * i)) ** 2 for i in range(3)]
    scale = w / (sum(fws) + sum(lws))
    rib = 0.24 * float(tri(a / 3.3)) ** 2       # buttresses, the full height of the wall
    cols = [rib + 0.07 * float(tri(a / 0.8 + 0.37 * i)) for i in range(4)]
    rows = [(d, float(sample(PLATEAU, x + NX[n] * d, y + NY[n] * d)) + 0.01, 0.0) for d in (-0.45, -0.15)]
    d, z = 0.0, top
    rows.append((d + cols[0], z, 0.0))
    for i in range(4):
        h = (top - FOOT) * hs[i] / sum(hs)
        for q in (0.33, 0.66, 1.0):
            rows.append((d + fws[i] * scale * q + cols[i], z - h * q, q))
        d, z = d + fws[i] * scale, z - h
        if i < 3:
            d += lws[i] * scale
            rows.append((d + cols[i + 1], z, 0.0))
    rows.append((d + 0.35, FOOT - 0.35, 1.0))
    return rows


SECTIONS = [section(n) for n in range(N_EDGE)]
cliff = bmesh.new()
flow_ = cliff.verts.layers.float.new('flow')
grid_ = []
LEDGE_SPOTS = []                                  # the middles of the ledges, for grass on them
for n, rows in enumerate(SECTIONS):
    ring = []
    for d, z, f in rows:
        v = cliff.verts.new(PL.p(EX[n] + NX[n] * d, EY_[n] + NY[n] * d, z))
        v[flow_] = f
        ring.append(v)
    grid_.append(ring)
    LEDGE_SPOTS += [(EX[n] + NX[n] * (d0 + d1) / 2, EY_[n] + NY[n] * (d0 + d1) / 2, z0, n)
                    for (d0, z0, _), (d1, z1, _) in zip(rows[3:-1], rows[4:-1]) if abs(z1 - z0) < 1e-6 and d1 - d0 > 0.06]
for n in range(N_EDGE):
    a, b, rows = grid_[n], grid_[(n + 1) % N_EDGE], SECTIONS[n]
    for m in range(len(a) - 1):
        f = cliff.faces.new((a[m], b[m], b[m + 1], a[m + 1]))
        if abs(rows[m + 1][1] - rows[m][1]) < 0.2 and m < len(a) - 2:      # turf on the lip, darker grass on the ledges
            f.material_index = 2 if m < 2 else 1
cliff_ob = finish('smCliff', cliff, BASALT, smooth_sides=False)
LEDGE = material('smLedge', '#66733e', 0.95, vary='#5c6a38', vary_scale=80, bump=0.6, bump_scale=900)
cliff_ob.data.materials.append(LEDGE)
cliff_ob.data.materials.append(GRASS)

# ------------------------------------------------------------------ the pinnacles in the valley: clusters of basalt columns, kinked, their tops broken
SPIRE = basalt('smSpire', banded=False)
SPIRES = ((-9.5, -9.5, 6.2, 1.2), (2.5, -12.0, 4.4, 1.0), (10.0, -9.0, 5.6, 1.1))   # where, how tall, how wide
spires = bmesh.new()
for sx, sy, h, spread in SPIRES:
    lr = random.Random(int(sx * 10))
    for c in range(6):
        a = lr.uniform(0.0, 2.0 * math.pi)
        d = spread * lr.uniform(0.45, 0.85) * min(c, 1)
        cx, cy = sx + d * math.cos(a), sy + d * math.sin(a)
        ch = h * (lr.uniform(0.45, 0.85) if c else 1.0)
        r = spread * lr.uniform(0.38, 0.55) * (0.85 if c else 1.0)
        z0, turn, tx, ty = ground(cx, cy) - 0.3, lr.uniform(0.0, 1.0), lr.uniform(-0.5, 0.5), lr.uniform(-0.5, 0.5)
        kx, ky, kz = lr.uniform(-0.12, 0.12) * r, lr.uniform(-0.12, 0.12) * r, lr.uniform(0.4, 0.6)
        rings_ = []
        for q, rs, ox, oy in ((0.0, 1.15, 0.0, 0.0), (kz, 0.97, kx, ky), (kz + 0.02, 0.92, kx, ky), (1.0, 0.8, 0.0, 0.0)):
            ring = []
            for k in range(6):
                t = turn + 2.0 * math.pi * k / 6
                top = (tx * math.cos(t) + ty * math.sin(t)) * r if q == 1.0 else 0.0     # the top broken off aslant
                ring.append(spires.verts.new(PL.p(cx + ox + rs * r * math.cos(t), cy + oy + rs * r * math.sin(t), z0 + (ch + 0.3) * q + top)))
            rings_.append(ring)
        for lo, hi in zip(rings_, rings_[1:]):
            for k in range(6):
                spires.faces.new((lo[k], lo[(k + 1) % 6], hi[(k + 1) % 6], hi[k]))
        spires.faces.new(rings_[-1])
for f in spires.faces:
    f.normal_update()
    f.material_index = 1 if f.normal.z > 0.7 else 0
finish('smSpires', spires, SPIRE, smooth_sides=False).data.materials.append(LEDGE)

CLUMP = np.random.default_rng(5).random((14, 14))


def clumpy(x, y):
    """A smooth random field, 0 to 1, its patches some 3 m across."""
    fx, fy = (x + 21.0) / 3.0, (y + 21.0) / 3.0
    i, j = int(fx), int(fy)
    a, b = fx - i, fy - j
    a, b = a * a * (3.0 - 2.0 * a), b * b * (3.0 - 2.0 * b)
    return CLUMP[j, i] * (1 - a) * (1 - b) + CLUMP[j, i + 1] * a * (1 - b) + CLUMP[j + 1, i] * (1 - a) * b + CLUMP[j + 1, i + 1] * a * b


HEATH = [material('smHeath', '#3d5a2e', 0.9, vary='#486837', vary_scale=80), material('smHeathDark', '#2f4626', 0.9, vary='#37512c', vary_scale=80)]
for mat_ in HEATH:                                # light through the leaves: no black holes between the bushes
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.2
heath = [[], []]
for _ in range(9000):                             # giant heath and scrub in clumps over the scree and the valley floor
    x, y = rng.uniform(-14.8, 14.8), rng.uniform(-14.8, 14.8)
    r = rng.uniform(0.22, 0.48)
    j, i = at(x, y)
    if (OUT[j, i] < W[j, i] + 0.5 or PL.r(x, y) > PL.reach - 2.5 * r - 0.3 or len(heath[0]) + len(heath[1]) > 900
            or any(math.hypot(x - a, y - b) < 1.6 * c for a, b, _, c in SPIRES)
            or clumpy(x, y) < 0.55):
        continue
    z, m = ground(x, y), rng.random() < 0.4
    heath[m].append((PL.p(x, y, z + 0.6 * r), r * S, 0.95))
    heath[m].append((PL.p(x + 0.25 * r, y - 0.2 * r, z + 1.15 * r), 0.7 * r * S, 0.95))
for n, (mat_, blobs) in enumerate(zip(HEATH, heath)):
    blob_cloud(f'smHeath{n}', mat_, blobs, subdivisions=2)

# ------------------------------------------------------------------ the plateau's tussocks, its rocks, grass on the cliff's ledges
TUSSOCK = [material('smTussock', '#8e8846', 0.95, vary='#9a9250', vary_scale=60, bump=0.6, bump_scale=900),
           material('smTussockGreen', '#6c7a3c', 0.95, vary='#637236', vary_scale=60, bump=0.6, bump_scale=900)]
ROCK = material('smRock', '#59534d', 0.9, vary='#6a635b', vary_scale=150, bump=0.8, bump_scale=700)
KEEP = []                                         # spots kept clear of tussocks: (x, y, metres)


def clear_of(x, y):
    return all(math.hypot(x - kx, y - ky) > kr for kx, ky, kr in KEEP)


def boulder(bm, x, y, z, r, seed):
    """A faceted basalt boulder."""
    lr = random.Random(seed)
    one = bmesh.new()
    bmesh.ops.create_icosphere(one, subdivisions=1, radius=1.0)
    for v in one.verts:
        v.co = Vector((v.co.x * r * 1.1 * lr.uniform(0.8, 1.15), v.co.y * r * 0.9 * lr.uniform(0.8, 1.15), max(-0.4, v.co.z) * r * 0.95 * lr.uniform(0.8, 1.15)))
    bmesh.ops.transform(one, matrix=Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(lr.uniform(0, 6.3), 4, 'Z') @ Matrix.Scale(S, 4), verts=one.verts)
    me = bpy.data.meshes.new('tmp')
    one.to_mesh(me)
    one.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


# ------------------------------------------------------------------ the walia ibex on its rock at the promontory's tip
COAT, BELLY, DARK, HORN = (material('smIbex', '#7a5538', 0.85, vary='#6c4a30', vary_scale=200), material('smIbexBelly', '#cbb28a', 0.85),
                           material('smIbexDark', '#3b2d24', 0.8), material('smHorn', '#4b4136', 0.7, bump=1.0, bump_scale=1500))
FUR, CAPE, FACE, CHEST = (material('smGelada', '#7a5434', 0.9, vary='#6c4a2e', vary_scale=300), material('smGeladaCape', '#94704a', 0.95, vary='#a07a50', vary_scale=300),
                          material('smGeladaFace', '#34292a', 0.7), material('smGeladaChest', '#c63d2e', 0.6))
PARTS = {m.name: [] for m in (COAT, BELLY, DARK, FUR, CAPE, FACE, CHEST)}


def put(mat, x, y, z, yaw, lx, ly, lz, r, squat=1.0, sc=1.0):
    """A blob of an animal at (lx, ly, lz) metres in its own frame, facing `yaw`."""
    c, s = math.cos(yaw), math.sin(yaw)
    PARTS[mat.name].append((PL.p(x + (lx * c - ly * s) * sc, y + (lx * s + ly * c) * sc, z + lz * sc), r * sc * S, squat))


RX, RY = -3.5, float(edge_y(-3.5)) + 0.9
rocks = bmesh.new()
boulder(rocks, RX, RY, ground(RX, RY) - 0.15, 0.8, 1)
KEEP.append((RX, RY, 1.4))
IZ = ground(RX, RY) - 0.15 + 0.62
IYAW = math.pi + 0.35
IS = 1.3                                          # the ibex a little larger than life, so it reads


def ibex(x, y, z, yaw):
    """A walia ibex standing in profile, head up: chestnut, pale-bellied, dark-legged and bearded."""
    def b(mat, lx, ly, lz, r, squat=1.0):
        put(mat, x, y, z, yaw, lx, ly, lz, r, squat, IS)
    b(COAT, -0.42, 0.0, 0.82, 0.25, 0.95)
    b(COAT, -0.12, 0.0, 0.8, 0.27, 0.9)
    b(COAT, 0.22, 0.0, 0.84, 0.26, 1.0)
    b(BELLY, -0.15, 0.0, 0.66, 0.2, 0.6)
    b(DARK, 0.33, 0.0, 0.78, 0.15, 1.1)
    b(COAT, 0.42, 0.0, 1.04, 0.13, 1.25)
    b(COAT, 0.52, 0.0, 1.22, 0.115)
    b(COAT, 0.66, 0.0, 1.17, 0.07, 0.9)
    b(DARK, 0.56, 0.0, 1.06, 0.055, 1.4)
    b(DARK, -0.67, 0.0, 0.93, 0.05)
    for lx in (0.25, -0.42):
        for s_ in (-1, 1):
            for n, lz in enumerate((0.62, 0.49, 0.36, 0.23, 0.1)):
                b(COAT if n < 2 else DARK, lx + 0.02 * n, 0.11 * s_, lz, 0.07 - 0.006 * n, 1.3)
    c, s = math.cos(yaw), math.sin(yaw)
    for side_ in (-1, 1):                         # the horns: great ridged arcs swept back over the neck
        horn = bmesh.new()
        ringsh = []
        for i in range(25):
            t = i / 24
            th = math.radians(8.0 + 160.0 * t)
            lx, lz = IS * (0.25 + 0.27 * math.cos(th)), IS * (1.33 + 0.27 * math.sin(th))
            ly = IS * side_ * (0.05 + 0.08 * t)
            rad = IS * (0.05 - 0.037 * t) * (1.0 + 0.12 * (i % 2))
            ring = []
            for k in range(8):
                ph = 2 * math.pi * k / 8
                px, py, pz = lx + rad * math.sin(ph) * math.cos(th), ly + rad * math.cos(ph), lz + rad * math.sin(ph) * math.sin(th)
                ring.append(horn.verts.new(PL.p(x + px * c - py * s, y + px * s + py * c, z + pz)))
            ringsh.append(ring)
        for a, b_ in zip(ringsh, ringsh[1:]):
            for k in range(8):
                horn.faces.new((a[k], a[(k + 1) % 8], b_[(k + 1) % 8], b_[k]))
        horn.faces.new(ringsh[-1])
        finish(f'smHorn{side_}', horn, HORN, smooth_all=True)


ibex(RX + 0.1, RY, IZ, IYAW)

# ------------------------------------------------------------------ the geladas
GS = 1.5                                          # half as large again as life, so they read


def gelada(x, y, yaw, pose, male=False, size=1.0):
    """A gelada: cinnamon fur, a dark face, the red patch on its chest; a male in his long pale cape.
    Sitting upright plucking grass, or on all fours grazing."""
    z = ground(x, y)
    sc = GS * size

    def b(mat, lx, ly, lz, r, squat=1.0):
        put(mat, x, y, z, yaw, lx, ly, lz, r, squat, sc)
    if pose == 'sit':
        b(FUR, -0.04, 0.0, 0.17, 0.19, 0.8)
        b(FUR, 0.0, 0.0, 0.37, 0.15, 1.25)
        b(FUR, 0.05, 0.0, 0.6, 0.1)
        b(FACE, 0.13, 0.0, 0.58, 0.06, 0.9)
        b(CHEST, 0.1, 0.0, 0.36, 0.065, 1.3)
        for s_ in (-1, 1):
            b(FUR, 0.1, 0.09 * s_, 0.2, 0.045, 1.6)
            b(FUR, 0.13, 0.11 * s_, 0.04, 0.05, 0.6)
        b(FUR, -0.25, 0.03, 0.04, 0.035, 0.8)
        b(FUR, -0.36, 0.08, 0.04, 0.04, 0.8)
        if male:                                  # his mantle of long hair over the shoulders and down the back
            b(CAPE, -0.08, 0.0, 0.5, 0.17, 1.0)
            b(CAPE, -0.12, 0.0, 0.33, 0.17, 1.2)
            b(CAPE, 0.0, 0.0, 0.64, 0.115)
    else:
        b(FUR, -0.16, 0.0, 0.3, 0.17, 0.9)
        b(FUR, 0.1, 0.0, 0.32, 0.16, 0.95)
        b(FUR, 0.33, 0.0, 0.2, 0.09)
        b(FACE, 0.41, 0.0, 0.14, 0.055, 0.9)
        b(CHEST, 0.22, 0.0, 0.25, 0.055, 1.2)
        for lx in (-0.2, 0.15):
            for s_ in (-1, 1):
                b(FUR, lx, 0.08 * s_, 0.16, 0.045, 1.8)
                b(FUR, lx + 0.02, 0.08 * s_, 0.04, 0.045, 0.7)
        for n in range(4):
            b(FUR, -0.32 - 0.08 * n, 0.0, 0.26 - 0.06 * n, 0.035)
        b(FUR, -0.62, 0.0, 0.06, 0.05)
        if male:
            b(CAPE, 0.06, 0.0, 0.4, 0.17, 0.9)
            b(CAPE, -0.08, 0.0, 0.38, 0.15, 0.8)
            b(CAPE, 0.27, 0.0, 0.26, 0.11)


troop = 0
for _ in range(4000):
    x = rng.uniform(-9.5, 9.5)
    y = float(edge_y(x)) + rng.uniform(0.8, 4.5)
    j, i = at(x, y)
    if troop < 24 and OUT[j, i] < -0.5 and PATHD[j, i] > 0.6 and clear_of(x, y) and PL.r(x, y) < PL.reach - 2.0:
        troop += 1
        pose = 'sit' if troop % 5 in (1, 3) else 'graze'
        male = troop % 6 == 0
        gelada(x, y, rng.uniform(0, 2 * math.pi), pose, male)
        KEEP.append((x, y, 0.6))
        if troop % 7 == 2:                        # a young one beside its mother
            gelada(x + 0.5, y + 0.25, rng.uniform(0, 2 * math.pi), 'sit', size=0.5)
            KEEP.append((x + 0.5, y + 0.25, 0.4))

# ------------------------------------------------------------------ giant lobelias
LEAF = [material('smLobelia', '#7a9a70', 0.7, vary='#86a678', vary_scale=60, sss=0.1), material('smLobeliaYoung', '#95b282', 0.7, sss=0.1)]
DEAD = material('smLobeliaDead', '#6b5a43', 0.95, vary='#7a6850', vary_scale=200, bump=1.0, bump_scale=900)
SPIKE = material('smLobeliaSpike', '#8c9a83', 0.85, bump=1.0, bump_scale=1600)
sk = Nodes(SPIKE)
sk.l.new(sk.mix(sk.span(sk.noise(0.12, detail=3.0), 0.6, 0.68), sk.ramp(sk.noise(0.5), [(0.4, '#869680'), (0.6, '#9aa68e')]), '#5a5f98'), sk.bsdf.inputs['Base Color'])
LEAVES = [bmesh.new(), bmesh.new()]
STEMS, SPIKES = bmesh.new(), bmesh.new()


def strap(bm, x, y, z, a, length, rise, droop, width):
    """A lobelia leaf: a long strap broad at its base, rising from the crown and arching out to a point."""
    ca, sa = math.cos(a), math.sin(a)
    rows = []
    for i in range(7):
        t = i / 6
        d = length * t * math.cos(rise)
        h = z + length * t * math.sin(rise) - droop * t * t
        w = width * (1.0 - 0.85 * t) * math.sin(math.pi * min(1.0, 0.2 + t)) ** 0.4 + 0.004
        rows.append([bm.verts.new(PL.p(x + ca * d - sa * s * w, y + sa * d + ca * s * w, h + (0.02 if s == 0 else 0.0))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


def column(bm, x, y, z0, h, profile, segs=10, knobs=0.0):
    """A solid of revolution from (radius, height fraction) pairs, knobbly if asked."""
    rings_ = [[bm.verts.new(PL.p(x + r * (1.0 + knobs * math.sin(7 * k + 3 * n)) * math.cos(2 * math.pi * k / segs),
                                 y + r * (1.0 + knobs * math.sin(7 * k + 3 * n)) * math.sin(2 * math.pi * k / segs), z0 + t * h))
               for k in range(segs)] for n, (r, t) in enumerate(profile)]
    for a, b in zip(rings_, rings_[1:]):
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    bm.faces.new(rings_[-1])
    bm.faces.new(rings_[0][::-1])


def lobelia(x, y, trunk, spike, seed):
    """A giant lobelia: a stout trunk in a shaggy skirt of dead leaves, a great rosette of long straps,
    and in flower a tall spike thick with bracts."""
    lr = random.Random(seed)
    z = ground(x, y)
    column(STEMS, x, y, z - 0.2, trunk + 0.2, [(0.17, 0.0), (0.15, 1.0)])
    column(STEMS, x, y, z + trunk - 0.6, 0.55, [(0.27, 0.0), (0.3, 0.5), (0.2, 1.0)], knobs=0.12)
    top = z + trunk
    for n in range(42):
        t = n / 41
        strap(LEAVES[0 if t > 0.3 else 1], x, y, top, n * 2.4 + seed, lr.uniform(0.5, 0.8) * (0.7 + 0.3 * t), math.radians(75 - 62 * t),
              0.1 + 0.3 * t, 0.075)
    if spike:
        column(SPIKES, x, y, top - 0.1, spike, [(0.17, 0.0), (0.21, 0.15), (0.22, 0.4), (0.2, 0.65), (0.16, 0.82), (0.09, 0.94), (0.03, 1.0)], segs=12, knobs=0.06)
    KEEP.append((x, y, 1.0))


for n, (x, y, trunk, spike) in enumerate(((-6.0, 3.8, 1.2, 2.8), (-2.5, 5.0, 0.8, 0.0), (1.5, 3.6, 1.5, 3.2), (4.6, 5.0, 1.0, 0.0),
                                          (6.6, 3.0, 0.6, 2.4), (-7.4, 1.4, 0.9, 0.0), (-9.0, 4.2, 1.1, 2.6), (9.0, 2.4, 0.7, 0.0))):
    lobelia(x, y, trunk, spike, n)
for n, (mat_, bm) in enumerate(zip(LEAF, LEAVES)):
    finish(f'smLeaves{n}', bm, mat_, smooth_all=True)
finish('smTrunks', STEMS, DEAD, smooth_all=True)
finish('smSpikes', SPIKES, SPIKE, smooth_all=True)

# ------------------------------------------------------------------ the hikers and their scout on the edge path
HIKERS = [(-0.8, 0.55), (1.0, 0.8), (2.4, 1.15), (3.8, 1.5)]
for x, y in HIKERS:
    KEEP.append((x, y, 0.8))
spots = [(x, y, ground(x, y)) for x, y in HIKERS]
K_.people(spots, PL.people_scale(1.0), seed=504315)
sx_, sy_, sz_ = spots[0]
rifle = bmesh.new()                               # the scout's rifle, slung across his back
bmesh.ops.create_cube(rifle, size=1.0, matrix=Matrix.Translation(PL.p(sx_ + 0.22, sy_ + 0.18, sz_ + 1.15)) @ Matrix.Rotation(0.4, 4, 'Y')
                      @ Matrix.Diagonal((0.035 * S, 0.035 * S, 1.05 * S, 1.0)))
finish('smRifle', rifle, material('smRifleWood', '#2b2520', 0.6))

for n in range(9):                                # boulders strewn on the plateau
    for _ in range(50):
        x, y = rng.uniform(-9.0, 9.0), rng.uniform(-3.0, 6.5)
        j, i = at(x, y)
        if OUT[j, i] < -0.8 and PATHD[j, i] > 0.8 and clear_of(x, y):
            boulder(rocks, x, y, ground(x, y) + 0.05, rng.uniform(0.25, 0.5), n + 10)
            KEEP.append((x, y, 0.7))
            break
finish('smRocks', rocks, ROCK)

tufts = [[], []]
for _ in range(3000):                             # tussocks in clumps over the grassland, open ground between
    x, y = rng.uniform(-10.0, 10.0), rng.uniform(-6.0, 8.0)
    j, i = at(x, y)
    if OUT[j, i] > -0.6 or math.sin(x / 1.7) * math.sin(y / 1.3 + 0.5) + 0.4 * math.sin(x / 0.7 + y) < 0.2:
        continue
    for _ in range(rng.randint(3, 7)):
        tx, ty = x + rng.uniform(-0.7, 0.7), y + rng.uniform(-0.7, 0.7)
        tj, ti = at(tx, ty)
        if OUT[tj, ti] < -0.4 and PATHD[tj, ti] > 0.5 and clear_of(tx, ty):
            r = rng.uniform(0.08, 0.17)
            tufts[rng.random() < 0.45].append((PL.p(tx, ty, ground(tx, ty) + 0.2 * r), r * S, 0.75))
for x, y, z, n in LEDGE_SPOTS:                    # grass on the ledges, in clumps where they widen
    if math.sin(ARC[n] / 1.9 + z) + 0.6 * math.sin(ARC[n] / 0.7) > 0.6 and rng.random() < 0.45:
        r = rng.uniform(0.06, 0.14)
        tufts[1].append((PL.p(x, y, z + 0.15 * r), r * S, 0.7))
for n, (mat_, blobs) in enumerate(zip(TUSSOCK, tufts)):
    blob_cloud(f'smTussocks{n}', mat_, blobs, subdivisions=2)
for mat_ in (COAT, BELLY, DARK, FUR, CAPE, FACE, CHEST):    # the animals as metaballs: each body one smooth, fused shape
    mb = bpy.data.metaballs.new(f'{mat_.name}Body')
    mb.resolution = mb.render_resolution = 0.0022
    for c, r, squat in PARTS[mat_.name]:
        el = mb.elements.new(type='ELLIPSOID')
        el.co = c
        el.radius = 1.6 * r
        el.size_z = squat
    mb.materials.append(mat_)
    bpy.context.collection.objects.link(bpy.data.objects.new(f'{mat_.name}Body', mb))

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('simien-mountains')

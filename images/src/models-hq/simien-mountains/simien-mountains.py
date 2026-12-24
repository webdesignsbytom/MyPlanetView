# The Simien Mountains in the high-quality look (hq.py, parts.py), laid out in metres: a stretch of the
# great escarpment running across the tile, the afroalpine plateau behind, the drop to the lowlands in
# front. The brink is jagged: two sharp promontories, deep bays between and beside them. Below it a
# sheer wall of basalt, four lava flows of uneven thickness, stepping where one gives way to the next,
# their narrow grassy ledges pinching out; buttresses fluted the whole height, the columns chunky,
# each one's lower block standing out. Towards each side the cliff loses height and breaks down into
# steep stepped slopes, rock spurs and scree, so it ends inside the tile. On top: tussock grass in
# drifts, bare rock in patches, a few heather clumps; a troop of gelada monkeys grazing and sitting on
# the edge, the males in their long brown capes, every one with the red patch on its chest; giant
# lobelias, each a rosette on a short rough trunk, most with a tall spike clad in leafy bracts; a walia
# ibex with its great curved horns on a rock at a promontory's tip; three hikers on the edge path behind
# an armed scout, at real size. Below: scree aprons, then the green lowlands, trees with rounded crowns
# and scrub, and pinnacles, clusters of tapering basalt columns, kinked and broken off, rising from them.
# The drop is drawn 11 m high, a sliver of its height; the geladas half as large again as life, the ibex
# a third, so the edge and the animals fill the tile.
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
STEP = 0.05
AXIS = np.arange(-15.2, 15.2 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def field(sigma, seed):
    """A smooth random field over the grid, about 0 to 1, its blobs about `sigma` metres across."""
    g = np.random.default_rng(seed).standard_normal(GX.shape)
    t = np.arange(-3.0 * sigma, 3.0 * sigma + STEP, STEP)
    ker = np.exp(-0.5 * (t / sigma) ** 2)
    for axis in (0, 1):
        g = np.apply_along_axis(np.convolve, axis, g, ker / ker.sum(), mode='same')
    return np.clip(0.5 + 0.18 * g / g.std(), 0.0, 1.0)


def pk(u, s):
    """A sharp peak, 1 at u = 0, falling away to either side over about s metres."""
    return np.exp((0.3 - np.sqrt(u * u + 0.09)) / s)


def edge_y(x):
    """Where the brink runs across the tile: out to two sharp promontories, back into deep bays between and beside them."""
    return 1.4 - 4.6 * pk(x + 5.2, 1.9) - 3.6 * pk(x - 4.2, 1.6) + 0.25 * np.sin(x / 1.1 + 0.4)


def edge_slope(x):
    return (edge_y(x + 0.005) - edge_y(x - 0.005)) / 0.01


def side_fall(x):
    """0 under the middle of the escarpment, 1 at its ends: the cliff dying away towards each side."""
    return sstep(6.8, 13.8, np.abs(x))


def brink(x):
    """The brink's height: 11 m in the middle, coming down in steps towards each side."""
    b = 9.4 * (1.0 - side_fall(x))
    return 1.6 + b - 2.0 / (2.0 * math.pi) * np.sin(2.0 * math.pi * b / 2.0)


def foot(x):
    """The cliff's foot, where its scree begins."""
    return 0.9 + 0.5 * side_fall(x)


PATH = [(-8.5, 3.6), (-6.5, 1.4), (-5.2, 0.4), (-3.5, 1.2), (-1.0, 3.0), (1.5, 2.6), (3.2, 1.2), (4.6, 1.0), (6.5, 2.6), (8.5, 3.8)]


def to_path(x, y):
    """Metres to the edge path."""
    best = np.full(np.shape(x), 1e9)
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, np.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


OUT = (edge_y(GX) - GY) / np.sqrt(1.0 + edge_slope(GX) ** 2)    # metres out past the brink, negative on the plateau
BRINK, FOOT = brink(GX), foot(GX)
DROP = BRINK - FOOT
W = 0.5 + 1.3 * np.clip(DROP / 9.6, 0.0, 1.0)     # how far out the cliff's foot lies from its brink
SIDE = side_fall(GX)
PATHD = to_path(GX, GY)
INLAND = np.clip(-OUT, 0.0, None)
SPURS = 1.2 * (np.abs(np.sin((GY + 0.3 * GX) / 1.6)) ** 0.6 - 0.6) * sstep(0.08, 0.3, SIDE) * (1.0 - sstep(0.9, 1.0, SIDE))   # spurs and gullies down the broken ends
ROLL = 0.25 * np.sin(GX / 3.1) * np.cos(GY / 3.7) + 0.1 * np.sin(GX / 1.3 + GY / 1.7)
PLAT = BRINK + ROLL + SPURS - 0.35 * (1.0 - np.clip(INLAND / 1.2, 0.0, 1.0)) ** 2 - 0.06 * np.exp(-(PATHD / 0.5) ** 2)
PLAT -= (PLAT - 1.5) * sstep(PL.reach - 4.8, PL.reach - 0.3, np.hypot(GX, GY))    # falling away behind, down to the tile's edge
LOW = 0.25 + 1.15 * sstep(8.5, 13.5, np.abs(GX)) + 0.15 * np.sin(GX / 2.3) * np.sin(GY / 1.9)
TALUS = FOOT * (1.0 - np.clip((OUT - W) / 4.0, 0.0, 1.0)) ** 1.5 + 0.12 * np.sin(GX / 1.9) * np.sin(GY / 2.3)   # scree aprons under the cliff
HEIGHT = np.where(OUT <= np.where(DROP > 0.4, -0.3, 0.0), PLAT,
                  np.where((OUT < W - 0.2) & (DROP > 0.4), FOOT - 0.6, np.maximum(LOW, TALUS)))   # under the cliff (its own mesh) a hidden trench
ROCKY = (field(2.0, 7) > 0.66) & (OUT < -0.8) & (PATHD > 0.8)     # bare rock in patches on the plateau
DRIFT = field(1.2, 4)                             # where the tussocks grow thick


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
    """Basalt, dark grey-brown, each lava flow's weathered top a little browner (`flow`); its light and
    shade come from the columns' facets and blocks, not from paint."""
    mat = material(name, '#544c45', 0.9)
    k = Nodes(mat)
    if banded:
        col = k.ramp(k.attr('flow'), [(0.0, '#665b4d'), (0.35, '#5a524a'), (1.0, '#4c4640')])
    else:
        col = k.ramp(k.noise(2.0, detail=2.0), [(0.4, '#4e4842'), (0.6, '#5c554e')])
    col = k.mix(k.span(k.noise(3.0, detail=2.0), 0.55, 0.7, 0.0, 0.35), col, '#6b6258')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.l.new(col, k.bsdf.inputs['Emission Color'])      # light bounced into the deep joints: no black holes
    k.bsdf.inputs['Emission Strength'].default_value = 0.12
    k.bump(k.noise(0.3, detail=3.0), 0.25)
    return mat


GRASS = grass()
BASALT = basalt('smBasalt')
MATS = [GRASS, basalt('smCrag', banded=False), material('smPath', '#8f7c62', 0.95, vary='#9c8a6e', vary_scale=40, bump=0.3),
        material('smScree', '#5f5a52', 0.95, vary='#6b655c', vary_scale=120, bump=0.8, bump_scale=600),
        material('smValley', '#647048', 0.95, vary='#717d52', vary_scale=40), material('smEarth', '#6e5a48', 0.9, vary='#5e4c3c')]


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if OUT[j, i] > W[j, i] - 0.3:                 # below the cliff: scree on its aprons, the valley's grass beyond
        return 3 if z > (LOW[j, i] + 0.45) * S else 4
    if PATHD[j, i] < 0.45:
        return 2
    if nz < 0.75 or ROCKY[j, i]:
        return 1
    return 3 if nz < 0.9 and SIDE[j, i] > 0.15 else 0


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, MATS, pick, rings=480, segs=1500, side=lambda z, x, y: 5)
BEFORE = set(bpy.data.objects)
K_ = Kit(PL)

# ------------------------------------------------------------------ the cliff: four lava flows of uneven thickness swept along the brink
TAB = np.random.default_rng(504315).random((8, 400))     # steady random numbers for the flows and columns
xs = np.arange(-13.3, 13.3, 0.002)
xs = xs[brink(xs) - foot(xs) > 0.25]
arc_ = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(xs), np.diff(edge_y(xs))))])
N_EDGE = int(arc_[-1] / 0.025)
ARC = np.linspace(0.0, arc_[-1], N_EDGE)
EX = np.interp(ARC, arc_, xs)
EY_ = edge_y(EX)
NX, NY = edge_slope(EX) / np.sqrt(1.0 + edge_slope(EX) ** 2), -1.0 / np.sqrt(1.0 + edge_slope(EX) ** 2)


def tri(u):
    """A triangle wave, 0 to 1: the columns' facets."""
    return np.abs(2.0 * (u - np.floor(u + 0.5)))


def thick(i, a):
    """Flow i's thickness along the brink: steady for a stretch, then stepping to the next."""
    u = a / 3.2 + 0.45 * i
    z = int(math.floor(u))
    t0, t1 = TAB[i, z % 400], TAB[i, (z + 1) % 400]
    return 0.45 + 1.25 * (t0 + (t1 - t0) * float(sstep(0.82, 1.0, u - z)))


def section(n):
    """The cliff's cross-section at edge point n: (out, up, how far down its flow, kind) from a lip of turf
    over the brink, four faces of columns, each column's lower block standing out, the flows on ledges
    that come and go, down into the scree. Buttresses run the full height."""
    x, y, a = EX[n], EY_[n], ARC[n]
    j, i_ = at(x, y)
    w, top, bottom = float(W[j, i_]), float(sample(PLAT, x, y)), float(foot(x))
    hs = [thick(i, a) for i in range(4)]
    fws = [0.12 + 0.05 * math.sin(a / 2.9 + i) for i in range(4)]
    lws = [0.55 * max(0.0, math.sin(a / 3.1 + 1.7 * i) + 0.25 * math.sin(a / 1.3 + i)) ** 2 for i in range(3)]
    scale = w / (sum(fws) + sum(lws))
    rib = 0.5 * float(tri(a / 2.6 + 0.2)) + 0.2 * float(tri(a / 1.15 + 0.6))     # angular buttresses, flat-faced
    rows = [(dd, float(sample(PLAT, x + NX[n] * dd, y + NY[n] * dd)) + 0.01, 0.0, 'lip') for dd in (-0.45, -0.15)]
    d, z = 0.0, top
    rows.append((d + rib, z, 0.0, 'lip'))
    for i in range(4):
        u = a / 1.1 + 0.37 * i
        c = int(math.floor(u + 0.5))
        col = rib + 0.38 * float(tri(u))          # the columns, chunky facets
        step_q = 0.36 if TAB[4 + i, c % 400] < 0.5 else 0.61
        jut = 0.45 * TAB[(i + 6) % 8, (3 * c + 11) % 400]
        h = (top - bottom) * hs[i] / sum(hs)
        for q in (0.15, 0.35, 0.36, 0.6, 0.61, 0.85, 1.0):
            rows.append((d + fws[i] * scale * q + col + (jut if step_q <= q < 1.0 else 0.0), z - h * q, q, 'face'))
        d, z = d + fws[i] * scale, z - h
        if i < 3:
            d += lws[i] * scale
            rows.append((d + rib + 0.38 * float(tri(a / 1.1 + 0.37 * (i + 1))), z, 0.0, 'ledge'))
    rows.append((d + 0.4, bottom - 0.4, 1.0, 'foot'))
    return rows


SECTIONS = [section(n) for n in range(N_EDGE)]
cliff = bmesh.new()
flow_ = cliff.verts.layers.float.new('flow')
grid_ = []
LEDGE_SPOTS = []                                  # the middles of the ledges, for grass on them
for n, rows in enumerate(SECTIONS):
    ring = []
    for d, z, f, _ in rows:
        v = cliff.verts.new(PL.p(EX[n] + NX[n] * d, EY_[n] + NY[n] * d, z))
        v[flow_] = f
        ring.append(v)
    grid_.append(ring)
    LEDGE_SPOTS += [(EX[n] + NX[n] * (r0[0] + r1[0]) / 2, EY_[n] + NY[n] * (r0[0] + r1[0]) / 2, r1[1], n)
                    for r0, r1 in zip(rows, rows[1:]) if r1[3] == 'ledge' and r1[0] - r0[0] > 0.1]
for n in range(N_EDGE - 1):
    a, b, rows = grid_[n], grid_[n + 1], SECTIONS[n]
    for m in range(len(a) - 1):
        f = cliff.faces.new((a[m], b[m], b[m + 1], a[m + 1]))
        if m < 2:
            f.material_index = 2                  # the turf over the brink
        elif rows[m + 1][3] == 'ledge':
            f.material_index = 1                  # grass on the ledges
cliff.faces.new(grid_[0][::-1])                   # its ends, where it has died away into the broken slopes
cliff.faces.new(grid_[-1])
cliff_ob = finish('smCliff', cliff, BASALT, smooth_sides=False)
LEDGE = material('smLedge', '#66733e', 0.95, vary='#5c6a38', vary_scale=80, bump=0.6, bump_scale=900)
cliff_ob.data.materials.append(LEDGE)
cliff_ob.data.materials.append(GRASS)

# ------------------------------------------------------------------ the pinnacles in the lowlands: clusters of tapering basalt columns, kinked, their tops broken
SPIRE = basalt('smSpire', banded=False)
SPIRES = ((-11.0, -5.5, 5.5, 1.3), (-8.0, -10.0, 6.5, 1.4), (-3.2, -12.4, 4.2, 1.1), (1.2, -9.5, 3.4, 0.9),
          (6.2, -11.4, 5.8, 1.3), (10.2, -7.0, 6.2, 1.3), (12.3, -2.6, 3.8, 1.0))   # where, how tall, how wide
spires = bmesh.new()
for sx, sy, h, spread in SPIRES:
    lr = random.Random(int(sx * 100 + sy))
    for c in range(lr.randint(5, 8)):
        a = lr.uniform(0.0, 2.0 * math.pi)
        d = spread * lr.uniform(0.35, 0.8) * min(c, 1)
        cx, cy = sx + d * math.cos(a), sy + d * math.sin(a)
        ch = h * (lr.uniform(0.35, 0.85) if c else 1.0)
        r = spread * lr.uniform(0.3, 0.42) * (0.85 if c else 1.0)
        z0, turn = ground(cx, cy) - 0.4, lr.uniform(0.0, 1.0)
        jag = [lr.uniform(0.86, 1.12) for _ in range(8)]
        k1, k2 = lr.uniform(0.3, 0.45), lr.uniform(0.6, 0.75)
        o1 = (lr.uniform(-0.15, 0.15) * r, lr.uniform(-0.15, 0.15) * r)
        o2 = (o1[0] + lr.uniform(-0.15, 0.15) * r, o1[1] + lr.uniform(-0.15, 0.15) * r)
        rings_ = []
        for q, rs, (ox, oy) in ((0.0, 1.15, (0.0, 0.0)), (k1, 0.95, (0.0, 0.0)), (k1 + 0.015, 0.88, o1), (k2, 0.74, o1),
                                (k2 + 0.015, 0.68, o2), (0.9, 0.52, o2)):
            rings_.append([spires.verts.new(PL.p(cx + ox + rs * r * jag[k] * math.cos(turn + 2.0 * math.pi * k / 8),
                                                 cy + oy + rs * r * jag[k] * math.sin(turn + 2.0 * math.pi * k / 8), z0 + (ch + 0.4) * q)) for k in range(8)])
        tip = spires.verts.new(PL.p(cx + o2[0] + lr.uniform(-0.3, 0.3) * r, cy + o2[1] + lr.uniform(-0.3, 0.3) * r, z0 + (ch + 0.4) * lr.uniform(0.96, 1.04)))
        for lo, hi in zip(rings_, rings_[1:]):
            for k in range(8):
                spires.faces.new((lo[k], lo[(k + 1) % 8], hi[(k + 1) % 8], hi[k]))
        for k in range(8):
            spires.faces.new((rings_[-1][k], rings_[-1][(k + 1) % 8], tip))
finish('smSpires', spires, SPIRE, smooth_sides=False)

# ------------------------------------------------------------------ the lowlands' trees and scrub: rounded crowns of every size, grass between
CROWN = [material(f'smTree{n}', c, 0.9, vary=v, vary_scale=60) for n, (c, v) in enumerate((('#3f5a2e', '#4a6837'), ('#536b35', '#5f783d'), ('#34502b', '#3d5a31')))]
for mat_ in CROWN:                                # light through the leaves: no black holes under the crowns
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.3
CLUMP = field(2.5, 11)
crowns, boles = [[], [], []], bmesh.new()
trees = scrub = 0
for _ in range(12000):
    x, y = rng.uniform(-14.8, 14.8), rng.uniform(-14.8, 14.8)
    j, i = at(x, y)
    big = rng.random() < 0.45
    r = rng.uniform(0.7, 1.5) if big else rng.uniform(0.25, 0.45)
    if (OUT[j, i] < W[j, i] + 0.8 or PL.r(x, y) > PL.reach - r - 0.4 or CLUMP[j, i] < (0.48 if big else 0.4)
            or any(math.hypot(x - a, y - b) < c + 1.3 + r for a, b, _, c in SPIRES)
            or (trees >= 75 if big else scrub >= 170)):
        continue
    z, m = ground(x, y), rng.randrange(3)
    if big:
        trees += 1
        bole = 0.5 * r + rng.uniform(0.2, 0.6)
        crowns[m].append((PL.p(x, y, z + bole + 0.8 * r), r * S, 0.85))
        if rng.random() < 0.5:
            crowns[m].append((PL.p(x + rng.uniform(-0.5, 0.5) * r, y + rng.uniform(-0.5, 0.5) * r, z + bole + 0.55 * r), 0.65 * r * S, 0.85))
        bmesh.ops.create_cone(boles, cap_ends=True, segments=7, radius1=0.12 * S, radius2=0.08 * S, depth=(bole + 0.6 * r) * S,
                              matrix=Matrix.Translation(PL.p(x, y, z + (bole + 0.6 * r) / 2 - 0.1)))
    else:
        scrub += 1
        crowns[m].append((PL.p(x, y, z + 0.4 * r), r * S, 0.7))
BOLE = material('smBole', '#4a3d31', 0.9)
BOLE.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = lin('#4a3d31')
BOLE.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.3
finish('smBoles', boles, BOLE)
for n, (mat_, blobs) in enumerate(zip(CROWN, crowns)):
    blob_cloud(f'smCrowns{n}', mat_, blobs, subdivisions=2)

# ------------------------------------------------------------------ the plateau's rocks, kept clear of the tussocks
ROCK = material('smRock', '#59534d', 0.9, vary='#6a635b', vary_scale=150, bump=0.8, bump_scale=700)
KEEP = []                                         # spots kept clear of tussocks: (x, y, metres)


def clear_of(x, y):
    return all(math.hypot(x - kx, y - ky) > kr for kx, ky, kr in KEEP)


def boulder(bm, x, y, z, r, seed, flat=0.95):
    """A faceted basalt boulder, or a low slab of rock if flat."""
    lr = random.Random(seed)
    one = bmesh.new()
    bmesh.ops.create_icosphere(one, subdivisions=1, radius=1.0)
    for v in one.verts:
        v.co = Vector((v.co.x * r * 1.1 * lr.uniform(0.8, 1.15), v.co.y * r * 0.9 * lr.uniform(0.8, 1.15), max(-0.4, v.co.z) * r * flat * lr.uniform(0.8, 1.15)))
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


RX, RY = -5.2, float(edge_y(-5.2)) + 1.0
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
    """A gelada: cinnamon fur, a dark face, the red patch on its chest; a male in his long brown cape.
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
    x = rng.uniform(-8.0, 8.0)
    y = float(edge_y(x)) + rng.uniform(0.9, 4.5)
    j, i = at(x, y)
    if troop < 24 and OUT[j, i] < -0.5 and PATHD[j, i] > 0.6 and clear_of(x, y) and SIDE[j, i] < 0.15 and PL.r(x, y) < PL.reach - 2.0:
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
CORE = material('smLobeliaCore', '#5f6b52', 0.9)
BRACT = material('smLobeliaBract', '#8c9a83', 0.8, vary='#7a8a70', vary_scale=200, sss=0.05)
BLOOM = material('smLobeliaBloom', '#5a5f98', 0.6)
LEAVES, BRACTS = [bmesh.new(), bmesh.new()], bmesh.new()
STEMS, CORES, BLOOMS = bmesh.new(), bmesh.new(), []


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
    """A giant lobelia: a short rough trunk in a shaggy skirt of dead leaves, a great rosette of long
    straps on it, and in flower a tall tapering spike rising from the rosette, clad all over in leafy
    bracts, the blue flowers peeping between them."""
    lr = random.Random(seed)
    z = ground(x, y)
    column(STEMS, x, y, z - 0.2, trunk + 0.2, [(0.22, 0.0), (0.24, 0.35), (0.18, 1.0)], knobs=0.18)
    top = z + trunk
    for n in range(42):
        t = n / 41
        strap(LEAVES[0 if t > 0.3 else 1], x, y, top, n * 2.4 + seed, lr.uniform(0.5, 0.8) * (0.7 + 0.3 * t), math.radians(75 - 62 * t),
              0.1 + 0.3 * t, 0.075)
    if spike:
        column(CORES, x, y, top - 0.1, spike, [(0.15, 0.0), (0.16, 0.25), (0.13, 0.65), (0.07, 0.9), (0.02, 1.0)], segs=8)
        count = int(spike * 40)
        for k in range(count):
            t = k / (count - 1)
            zt, rr, a = top + spike * 0.97 * t, 0.15 * (1.0 - 0.75 * t ** 1.5), k * 2.4 + seed
            strap(BRACTS, x + rr * math.cos(a), y + rr * math.sin(a), zt, a, lr.uniform(0.18, 0.28) * (1.0 - 0.5 * t), math.radians(lr.uniform(40, 65)), 0.03, 0.05)
            if k % 3 == 0:
                BLOOMS.append((PL.p(x + (rr + 0.05) * math.cos(a + 1.2), y + (rr + 0.05) * math.sin(a + 1.2), zt + 0.06), 0.04 * S, 1.0))
    KEEP.append((x, y, 1.0))


for n, (x, d, trunk, spike) in enumerate(((-8.2, 4.5, 0.6, 3.4), (-6.4, 5.2, 0.9, 0.0), (-3.0, 4.2, 0.4, 4.1), (-0.6, 3.6, 0.7, 2.6),
                                          (2.0, 4.6, 0.3, 3.0), (5.2, 4.8, 0.8, 0.0), (7.0, 3.8, 0.5, 2.3))):
    lobelia(x, float(edge_y(x)) + d, trunk, spike, n)
for n, (mat_, bm) in enumerate(zip(LEAF, LEAVES)):
    finish(f'smLeaves{n}', bm, mat_, smooth_all=True)
finish('smBracts', BRACTS, BRACT, smooth_all=True)
finish('smTrunks', STEMS, DEAD, smooth_all=True)
finish('smCores', CORES, CORE, smooth_all=True)
blob_cloud('smBlooms', BLOOM, BLOOMS, subdivisions=1)

# ------------------------------------------------------------------ the hikers and their scout on the edge path
HIKERS = [(-1.0, 3.0), (0.2, 2.82), (1.4, 2.62), (2.5, 1.85)]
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
        x, y = rng.uniform(-9.0, 9.0), rng.uniform(-3.5, 8.0)
        j, i = at(x, y)
        if OUT[j, i] < -0.8 and PATHD[j, i] > 0.8 and clear_of(x, y):
            boulder(rocks, x, y, ground(x, y) + 0.05, rng.uniform(0.25, 0.5), n + 10)
            KEEP.append((x, y, 0.7))
            break
for _ in range(500):                              # bare rock breaking through in its patches: low slabs
    x, y = rng.uniform(-10.0, 10.0), rng.uniform(-3.0, 9.0)
    j, i = at(x, y)
    if ROCKY[j, i] and clear_of(x, y) and rng.random() < 0.3:
        boulder(rocks, x, y, ground(x, y) - 0.1, rng.uniform(0.3, 0.65), int(x * 100 + y), flat=0.35)
finish('smRocks', rocks, ROCK)

# ------------------------------------------------------------------ heather clumps here and there; tussock grass in drifts; grass on the cliff's ledges
HEATHER = material('smHeather', '#55603a', 0.9, vary='#4c5634', vary_scale=60)
heather = []
for x, d, size in ((-9.4, 6.0, 1.0), (-4.4, 6.4, 0.8), (-1.8, 2.4, 0.6), (3.6, 6.2, 1.1), (6.0, 5.6, 0.7), (8.4, 2.8, 0.9)):
    y = float(edge_y(x)) + d
    if not clear_of(x, y):
        continue
    for _ in range(rng.randint(3, 6)):
        bx, by = x + rng.uniform(-0.7, 0.7) * size, y + rng.uniform(-0.6, 0.6) * size
        r = rng.uniform(0.35, 0.6) * size
        heather.append((PL.p(bx, by, ground(bx, by) + 0.45 * r), r * S, 0.8))
    KEEP.append((x, y, 1.0 * size + 0.4))
blob_cloud('smHeather', HEATHER, heather, subdivisions=2)

BLADES = [material('smTussock', '#a89a58', 0.9, vary='#b5a865', vary_scale=200), material('smTussockGreen', '#7f8a46', 0.9, vary='#74803f', vary_scale=200)]
TUFTS = [bmesh.new(), bmesh.new()]


def tussock(bm, x, y, h, seed):
    """A tussock: a fountain of narrow blades from one root, arching out and over."""
    lr = random.Random(seed)
    z = ground(x, y) - 0.03
    for k in range(14):
        a = 2.0 * math.pi * k / 14 + lr.uniform(-0.25, 0.25)
        lean, length = lr.uniform(0.2, 0.7), h * lr.uniform(0.7, 1.1)
        ca, sa = math.cos(a), math.sin(a)
        mid_out, mid_up = 0.05 + 0.55 * length * math.sin(0.7 * lean), 0.55 * length * math.cos(0.7 * lean)
        tip_out, tip_up = mid_out + 0.45 * length * math.sin(1.7 * lean), mid_up + 0.45 * length * math.cos(1.7 * lean)
        base = [bm.verts.new(PL.p(x + 0.05 * ca - s * 0.035 * sa, y + 0.05 * sa + s * 0.035 * ca, z)) for s in (-1, 1)]
        mid = [bm.verts.new(PL.p(x + mid_out * ca - s * 0.022 * sa, y + mid_out * sa + s * 0.022 * ca, z + mid_up)) for s in (-1, 1)]
        tip = bm.verts.new(PL.p(x + tip_out * ca, y + tip_out * sa, z + tip_up))
        bm.faces.new((base[0], base[1], mid[1], mid[0]))
        bm.faces.new((mid[0], mid[1], tip))


placed = 0
for _ in range(30000):                            # thick in drifts, a few strays between
    x, y = rng.uniform(-11.0, 11.0), rng.uniform(-4.0, 9.5)
    j, i = at(x, y)
    if (OUT[j, i] > -0.5 or PATHD[j, i] < 0.6 or ROCKY[j, i] or SIDE[j, i] > 0.35 or PL.r(x, y) > PL.reach - 1.5
            or rng.random() > (0.9 if DRIFT[j, i] > 0.56 else 0.04) or not clear_of(x, y)):
        continue
    placed += 1
    if placed > 1100:
        break
    tussock(TUFTS[int(DRIFT[j, i] + rng.uniform(-0.08, 0.08) < 0.6)], x, y, rng.uniform(0.35, 0.6), placed)
for n, (mat_, bm) in enumerate(zip(BLADES, TUFTS)):
    finish(f'smTussocks{n}', bm, mat_, smooth_all=True)
tufts = []
for x, y, z, n in LEDGE_SPOTS:                    # grass on the ledges, in clumps where they widen
    if math.sin(ARC[n] / 1.9 + z) + 0.6 * math.sin(ARC[n] / 0.7) > 0.6 and rng.random() < 0.45:
        r = rng.uniform(0.06, 0.14)
        tufts.append((PL.p(x, y, z + 0.15 * r), r * S, 0.7))
blob_cloud('smLedgeTufts', LEDGE, tufts, subdivisions=2)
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

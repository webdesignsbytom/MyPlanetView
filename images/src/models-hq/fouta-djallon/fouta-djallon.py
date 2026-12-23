# The Fouta Djallon highlands in the high-quality look (hq.py, parts.py), laid out in metres: the edge of
# Guinea's sandstone plateau running across the tile. Its brink wanders out to a promontory and back into
# a bay, and in the bay a stream off the plateau's grassland pours over a notch as a waterfall, a white
# ribbon dropping clear of the rock into a plunge pool in the green gorge below, foam and spray at its
# foot; from the pool a stream winds away to the front. The cliff is warm red-brown sandstone, two
# massive beds one above the other, the cap rock rounded and bulging over the brink, blocks split by
# joints into buttresses, a narrow ledge with bushes coming and going between the beds; towards each
# side it loses height and breaks down into spurs and slopes, so it ends inside the tile. On top
# grassland with tussocks, rock slabs and a few low trees; below, trees thick on the talus either side
# of the pool. In front a Fula village: round huts of ochre mud under thick conical thatch, a woven
# fence about the compound, mango trees spreading dark crowns, villagers; zebu grazing by the stream,
# their herder with them. The drop is drawn 12 m high, a fraction of its height; the zebu a fifth
# larger than life; the people at real size.
# Run: blender -b --factory-startup -P fouta-djallon.py -- fouta-djallon-1024.png 1024 fouta-djallon.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(850245)
PL = Plan(0.075, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: a height grid in metres
STEP = 0.05
AXIS = np.arange(-20.4, 20.4 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]
LEVEL = 0.0                                       # the pool and the stream below the cliff
FX = 3.0                                          # where the waterfall comes over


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
    """Where the brink runs across the tile: out to a promontory at the left, back into the bay the
    waterfall has cut, out a little again to the right."""
    return 3.4 - 2.4 * pk(x + 6.5, 1.8) + 2.2 * pk(x - FX, 1.0) - 1.1 * pk(x - 9.5, 1.5) + 0.2 * np.sin(x / 1.3 + 0.4)


def edge_slope(x):
    return (edge_y(x + 0.005) - edge_y(x - 0.005)) / 0.01


def side_fall(x):
    """0 under the middle of the escarpment, 1 at its ends: the cliff dying away towards each side."""
    return sstep(7.0, 15.0, np.abs(x))


def brink(x):
    """The brink's height: 12 m in the middle, a notch where the water comes over, stepping down towards each side."""
    b = 10.5 * (1.0 - side_fall(x))
    return 1.5 + b - 1.6 / (2.0 * math.pi) * np.sin(2.0 * math.pi * b / 1.6) - 0.9 * np.exp(-((x - FX) / 1.2) ** 2)


def foot(x):
    """The cliff's foot, where its talus begins."""
    return 0.9 + 0.5 * side_fall(x)


def smooth_path(pts, step=0.25):
    """A Catmull-Rom curve through the points, a point every `step` metres or so."""
    P = [np.array(p, float) for p in [pts[0]] + list(pts) + [pts[-1]]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int(np.hypot(*(p2 - p1)) / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return np.array(out)


def to_line(pts, x, y):
    """Metres to a polyline."""
    best = np.full(np.shape(x), 1e9)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, np.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


OUT = (edge_y(GX) - GY) / np.sqrt(1.0 + edge_slope(GX) ** 2)    # metres out past the brink, negative on the plateau
BRINK, FOOT = brink(GX), foot(GX)
DROP = BRINK - FOOT
W = 0.4 + 1.0 * np.clip(DROP / 10.5, 0.0, 1.0)     # how far out the cliff's foot lies from its brink
SIDE = side_fall(GX)
INLAND = np.clip(-OUT, 0.0, None)
SPURS = 1.2 * (np.abs(np.sin((GY + 0.3 * GX) / 1.7)) ** 0.6 - 0.6) * sstep(0.08, 0.3, SIDE) * (1.0 - sstep(0.9, 1.0, SIDE))   # spurs and gullies down the broken ends
ROLL = 0.3 * np.sin(GX / 3.1) * np.cos(GY / 3.7) + 0.1 * np.sin(GX / 1.3 + GY / 1.7)
BROOK = smooth_path([(-3.5, 21.0), (-1.5, 15.5), (1.5, 11.0), (FX, 7.5), (FX, float(edge_y(FX)) - 0.6)])   # the stream across the plateau to the brink
BD = to_line(BROOK, GX, GY)
PLAT = BRINK + ROLL + SPURS - 0.4 * (1.0 - np.clip(INLAND / 1.2, 0.0, 1.0)) ** 2
PLAT += 0.9 * sstep(1.0, 6.0, INLAND) * np.exp(-((GX - FX) / 3.0) ** 2) * (1.0 - np.exp(-(BD / 2.5) ** 2))   # the brook's valley rising to either side
PLAT -= 0.75 * np.exp(-(BD / 1.0) ** 2)            # its bed
PLAT -= (PLAT - 1.5) * sstep(PL.reach - 4.5, PL.reach - 0.3, np.hypot(GX, GY))    # falling away behind, down to the tile's edge
LOW = 0.8 + 1.0 * sstep(9.0, 15.0, np.abs(GX)) + 0.12 * np.sin(GX / 2.3) * np.sin(GY / 1.9)
TALUS = FOOT * (1.0 - np.clip((OUT - W) / 4.0, 0.0, 1.0)) ** 1.5 + 0.15 * np.sin(GX / 1.9) * np.sin(GY / 2.3)   # talus aprons under the cliff
HEIGHT = np.where(OUT <= np.where(DROP > 0.4, -0.3, 0.0), PLAT,
                  np.where((OUT < W - 0.2) & (DROP > 0.4), FOOT - 0.6, np.maximum(LOW, TALUS)))   # under the cliff (its own mesh) a hidden trench
PX0, PY0 = FX + 0.2, float(edge_y(FX)) - 1.4 - 3.0
POOLD = np.hypot((GX - PX0) / 3.4, (GY - PY0) / 2.8)
STREAM = smooth_path([(PX0 + 0.5, PY0 - 2.0), (5.5, -4.5), (8.5, -9.0), (10.8, -12.5), (13.5, -17.0)])
SD = to_line(STREAM, GX, GY)
SHALF = 1.4 + 0.3 * np.sin(GY / 2.5)
POOLBED = np.where(POOLD < 1.0, LEVEL - 1.3 * sstep(0.0, 0.6, 1.0 - POOLD), LEVEL + 0.08 + 1.2 * (POOLD - 1.0))
STREAMBED = np.where(SD < SHALF, LEVEL - 0.55 * sstep(0.0, 1.0, SHALF - SD), LEVEL + 0.08 + 0.3 * (SD - SHALF))
HEIGHT = np.where(OUT > W - 0.2, np.minimum(HEIGHT, np.minimum(POOLBED, STREAMBED)), HEIGHT)
WET = HEIGHT < LEVEL
VCX, VCY = -8.0, -8.5                             # the village
TRACK = smooth_path([(VCX + 3.5, VCY + 2.0), (-1.5, -3.5), (PX0 - 2.4, PY0 - 1.8)])
TD_ = to_line(TRACK, GX, GY)
ROCKY = (field(2.0, 7) > 0.66) & (OUT < -0.8) & (BD > 1.8)     # bare rock in patches on the plateau
DRIFT = field(1.2, 4)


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

    def height(self, lo, hi):
        """0 at lo metres above the ground's zero, 1 at hi."""
        pos = self.n.new('ShaderNodeSeparateXYZ')
        self.l.new(self.obj, pos.inputs[0])
        return self.span(pos.outputs['Z'], G + lo * S, G + hi * S)

    def span(self, value, a, b, lo=0.0, hi=1.0):
        mr = self.n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = a, b
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = lo, hi
        self.l.new(value, mr.inputs['Value'])
        return mr.outputs['Result']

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


def grass(name, base, light, dark):
    """Grassland: green and gold by turns, pale dry tufts, shade between."""
    mat = material(name, base, 0.95)
    k = Nodes(mat)
    col = k.ramp(k.noise(3.0, detail=3.0), [(0.35, dark), (0.5, base), (0.65, light)])
    col = k.mix(k.span(k.noise(0.4, detail=4.0), 0.6, 0.7, 0.0, 0.4), col, '#b9ad6a')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.2, detail=5.0), 0.5)
    return mat


def sandstone(name):
    """Sandstone, warm red-brown, weathered darker and paler in broad patches; its light and shade come
    from the blocks and joints, not from paint."""
    mat = material(name, '#9a6a48', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.noise(2.5, detail=2.0), [(0.35, '#8e6042'), (0.5, '#9c6c4a'), (0.65, '#ab7c56')])
    col = k.mix(k.span(k.noise(5.0, detail=2.0), 0.58, 0.72, 0.0, 0.5), col, '#6f5646')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.l.new(col, k.bsdf.inputs['Emission Color'])      # light bounced into the deep joints: no black holes
    k.bsdf.inputs['Emission Strength'].default_value = 0.12
    k.bump(k.noise(0.35, detail=3.0), 0.3)
    return mat


def water_cut():
    """The water's cut at the tile's edge: a flat, matte section, darkening downward, lit the same whichever way a face turns."""
    mat = material('fjWaterCut', '#000000', 1.0)
    k = Nodes(mat)
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.0
    col = k.ramp(k.height(-0.7, LEVEL), [(0.0, '#2e4a40'), (1.0, '#4d7462')])
    k.l.new(col, k.bsdf.inputs['Emission Color'])
    k.bsdf.inputs['Emission Strength'].default_value = 1.0
    return mat


PLATEAU = grass('fjPlateau', '#9aa05a', '#b3ad66', '#848c4c')
VALLEY = grass('fjValley', '#6f8a40', '#829a48', '#5d7a38')
ROCK = sandstone('fjSandstone')
WATER_CUT = water_cut()
MATS = [PLATEAU, sandstone('fjCrag'), material('fjTrack', '#a07c58', 0.95, vary='#946f4e', vary_scale=40),
        material('fjTalus', '#7e6248', 0.95, vary='#8c6c50', vary_scale=120, bump=0.8, bump_scale=600), VALLEY,
        material('fjEarth', '#7a5a42', 0.9, vary='#6a4e3a'), material('fjBed', '#6a6040', 0.9, vary='#5c5338', vary_scale=60),
        material('fjYard', '#a6845e', 0.95, vary='#98785a', vary_scale=60), WATER_CUT, material('fjTurfCut', '#6a6a38', 0.9)]


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if WET[j, i]:
        return 6
    if OUT[j, i] > W[j, i] - 0.3:                 # below the cliff: talus on its aprons, the valley's grass beyond
        if z > (LOW[j, i] + 0.45) * S and OUT[j, i] < W[j, i] + 4.0:
            return 3
        if math.hypot(X - VCX, (Y - VCY) * 1.15) < 5.6:
            return 7
        if TD_[j, i] < 0.6:
            return 2
        return 4
    if nz < 0.75 or ROCKY[j, i]:
        return 1
    return 3 if nz < 0.9 and SIDE[j, i] > 0.15 else 0


def side(z, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if HEIGHT[j, i] < LEVEL:
        return 8 if z > (HEIGHT[j, i] - 0.4) * S else 5
    return 9 if z > (HEIGHT[j, i] - 0.3) * S else 5


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, MATS, pick, rings=480, segs=1500, side=side)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the cliff: two massive beds of sandstone swept along the brink
TAB = np.random.default_rng(850245).random((8, 400))     # steady random numbers for the blocks
xs = np.arange(-15.3, 15.3, 0.002)
xs = xs[brink(xs) - foot(xs) > 0.25]
arc_ = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(xs), np.diff(edge_y(xs))))])
N_EDGE = int(arc_[-1] / 0.025)
ARC = np.linspace(0.0, arc_[-1], N_EDGE)
EX = np.interp(ARC, arc_, xs)
EY_ = edge_y(EX)
NX, NY = edge_slope(EX) / np.sqrt(1.0 + edge_slope(EX) ** 2), -1.0 / np.sqrt(1.0 + edge_slope(EX) ** 2)


def tri(u):
    """A triangle wave, 0 to 1: the blocks' faces between the joints."""
    return np.abs(2.0 * (u - np.floor(u + 0.5)))


def section(n):
    """The cliff's cross-section at edge point n: (out, up, kind) from a lip of turf over the rounded cap
    rock, tucking in under it, down the upper bed's blocks, out onto a ledge where there is one, over the
    lower bed's bulging top and down its blocks into the talus. Buttresses run the full height."""
    x, y, a = EX[n], EY_[n], ARC[n]
    j, i_ = at(x, y)
    w, top, bottom = float(W[j, i_]), float(sample(PLAT, x, y)), float(foot(x))
    hgt = top - bottom
    rib = 0.45 * float(tri(a / 3.0 + 0.2)) + 0.2 * float(tri(a / 1.3 + 0.6))       # buttresses, flat-faced
    split = 0.48 + 0.12 * math.sin(a / 4.1 + 0.5)
    ledge = 0.55 * max(0.0, math.sin(a / 3.3 + 1.1) + 0.3 * math.sin(a / 1.2)) ** 2
    rows = [(dd, float(sample(PLAT, x + NX[n] * dd, y + NY[n] * dd)) + 0.01, 'lip') for dd in (-0.45, -0.15)]
    rows += [(rib - 0.05, top, 'lip'), (rib + 0.2, top - 0.3, 'face'), (rib + 0.24, top - 0.55, 'face'), (rib + 0.08, top - 0.95, 'face')]
    u0 = a / 1.5
    block = 0.3 * float(tri(u0)) + 0.18 * TAB[0, int(math.floor(u0 + 0.5)) % 400]   # each block standing out or set back between joints
    z_mid = top - hgt * split
    d = rib + 0.08
    for q in (0.12, 0.4, 0.75, 1.0):
        rows.append((d + 0.35 * w * q + 0.1 - block, top - 0.95 - (top - 0.95 - z_mid) * q, 'face'))
    d += 0.35 * w + ledge
    rows.append((d + 0.1 - block, z_mid, 'ledge' if ledge > 0.06 else 'face'))
    u1 = a / 1.8 + 0.37
    block2 = 0.3 * float(tri(u1)) + 0.18 * TAB[1, int(math.floor(u1 + 0.5)) % 400]
    rows += [(d + 0.3, z_mid - 0.3, 'face'), (d + 0.3, z_mid - 0.6, 'face'), (d + 0.12 - block2, z_mid - 0.9, 'face')]
    for q in (0.2, 0.5, 0.8, 1.0):
        rows.append((d + 0.12 + 0.45 * w * q - block2, z_mid - 0.9 - (z_mid - 0.9 - bottom) * q, 'face'))
    rows.append((d + 0.45 * w + 0.5, bottom - 0.4, 'foot'))
    return rows


SECTIONS = [section(n) for n in range(N_EDGE)]
cliff = bmesh.new()
grid_ = []
LEDGE_SPOTS = []                                  # the ledges' middles, for bushes on them
for n, rows in enumerate(SECTIONS):
    grid_.append([cliff.verts.new(PL.p(EX[n] + NX[n] * d, EY_[n] + NY[n] * d, z)) for d, z, _ in rows])
    LEDGE_SPOTS += [(EX[n] + NX[n] * (r0[0] + r1[0]) / 2, EY_[n] + NY[n] * (r0[0] + r1[0]) / 2, r1[1], n)
                    for r0, r1 in zip(rows, rows[1:]) if r1[2] == 'ledge' and r1[0] - r0[0] > 0.15]
for n in range(N_EDGE - 1):
    a, b, rows = grid_[n], grid_[n + 1], SECTIONS[n]
    for m in range(len(a) - 1):
        f = cliff.faces.new((a[m], b[m], b[m + 1], a[m + 1]))
        if m < 2:
            f.material_index = 2
        elif rows[m + 1][2] == 'ledge':
            f.material_index = 1
cliff.faces.new(grid_[0][::-1])                   # its ends, where it has died away into the broken slopes
cliff.faces.new(grid_[-1])
cliff_ob = finish('fjCliff', cliff, ROCK, smooth_sides=False)
cliff_ob.data.materials.append(material('fjLedge', '#5f7538', 0.95, vary='#55692f', vary_scale=80, bump=0.6, bump_scale=900))
cliff_ob.data.materials.append(PLATEAU)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('fouta-djallon')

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
from mathutils import Quaternion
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
        material('fjBed', '#6a6040', 0.9, vary='#5c5338', vary_scale=60), material('fjYard', '#a6845e', 0.95, vary='#98785a', vary_scale=60)]


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if WET[j, i]:
        return 5
    if OUT[j, i] > W[j, i] - 0.3:                 # below the cliff: talus on its aprons, the valley's grass beyond
        if z > (LOW[j, i] + 0.45) * S and OUT[j, i] < W[j, i] + 4.0:
            return 3
        if math.hypot(X - VCX, (Y - VCY) * 1.15) < 5.6:
            return 6
        if TD_[j, i] < 0.6:
            return 2
        return 4
    if nz < 0.75:
        return 1
    return 3 if nz < 0.9 and SIDE[j, i] > 0.15 else 0


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, MATS, pick, rings=480, segs=1500)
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

# ------------------------------------------------------------------ the water: the pool and the stream (a sheet at LEVEL, its edge at the rim the water's own), the brook on the top
def pool_water():
    """Clear water over the pool's bed, a skin of green-brown, the light through to the bed."""
    mat = bpy.data.materials.new('fjWater')
    mat.use_nodes = True
    k = Nodes(mat)
    k.bsdf.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    k.bsdf.inputs['Roughness'].default_value = 0.08
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.3
    k.bsdf.inputs['IOR'].default_value = 1.33
    ripple = k.n.new('ShaderNodeBump')
    ripple.inputs['Strength'].default_value = 0.05
    ripple.inputs['Distance'].default_value = 0.002
    k.l.new(k.noise(0.8, detail=3.0), ripple.inputs['Height'])
    k.l.new(ripple.outputs['Normal'], k.bsdf.inputs['Normal'])
    fres = k.n.new('ShaderNodeFresnel')
    fres.inputs['IOR'].default_value = 1.33
    k.l.new(ripple.outputs['Normal'], fres.inputs['Normal'])
    through = k.n.new('ShaderNodeMath')
    through.operation = 'SUBTRACT'
    through.inputs[0].default_value = 1.0
    k.l.new(fres.outputs[0], through.inputs[1])
    clear = k.n.new('ShaderNodeBsdfTransparent')
    k.l.new(through.outputs[0], clear.inputs['Color'])
    surface = k.n.new('ShaderNodeAddShader')
    k.l.new(clear.outputs[0], surface.inputs[0])
    k.l.new(k.bsdf.outputs[0], surface.inputs[1])
    skin = k.n.new('ShaderNodeBsdfPrincipled')
    skin.inputs['Base Color'].default_value = lin('#4f6e5a')
    skin.inputs['Roughness'].default_value = 0.12
    k.l.new(ripple.outputs['Normal'], skin.inputs['Normal'])
    mx = k.n.new('ShaderNodeMixShader')
    mx.inputs[0].default_value = 0.3
    k.l.new(surface.outputs[0], mx.inputs[1])
    k.l.new(skin.outputs[0], mx.inputs[2])
    shadow = k.n.new('ShaderNodeMixShader')
    k.l.new(k.n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], shadow.inputs[0])
    k.l.new(mx.outputs[0], shadow.inputs[1])
    k.l.new(k.n.new('ShaderNodeBsdfTransparent').outputs[0], shadow.inputs[2])
    out = k.n['Material Output']
    k.l.new(shadow.outputs[0], out.inputs['Surface'])
    soak = np.array([0.7, 0.5, 0.8]) / S          # what a metre of water soaks up, red, green, blue
    tint = k.n.new('ShaderNodeVolumeAbsorption')
    tint.inputs['Density'].default_value = float(soak.max())
    tint.inputs['Color'].default_value = (*(1.0 - soak / soak.max()), 1.0)
    k.l.new(tint.outputs[0], out.inputs['Volume'])
    return mat


RINGS, SEGS = 120, 900
RW = PLINTH_R * 0.997 - 0.0002                   # just inside the base's edge
ang = 2.0 * math.pi * np.arange(SEGS) / SEGS
rad = RW * np.arange(1, RINGS + 1) / RINGS
WZ = float(G + LEVEL * S)
foot_z = G - TURF + 0.002
RIM = [(float(RW * math.cos(a)), float(RW * math.sin(a))) for a in ang]
wv = [(0.0, 0.0, WZ)] + [(float(r * math.cos(a)), float(r * math.sin(a)), WZ) for r in rad for a in ang] + [(x, y, WZ) for x, y in RIM] + [(x, y, foot_z) for x, y in RIM]
wf = [(0, 1 + k, 1 + (k + 1) % SEGS) for k in range(SEGS)]
for i in range(RINGS - 1):
    a0, b0 = 1 + i * SEGS, 1 + (i + 1) * SEGS
    wf += [(a0 + k, b0 + k, b0 + (k + 1) % SEGS, a0 + (k + 1) % SEGS) for k in range(SEGS)]
lip_, low_ = 1 + RINGS * SEGS, 1 + (RINGS + 1) * SEGS   # the edge's top its own ring: the surface's shading not bent down over it
cut_from = len(wf)
wf += [(lip_ + k, low_ + k, low_ + (k + 1) % SEGS, lip_ + (k + 1) % SEGS) for k in range(SEGS)]
wf.append(tuple(low_ + k for k in range(SEGS))[::-1])
wmesh = bpy.data.meshes.new('fjWater')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(pool_water())
wmesh.materials.append(WATER_CUT)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + [1] * (len(wf) - cut_from))
wmesh.polygons.foreach_set('use_smooth', [True] * cut_from + [False] * (len(wf) - cut_from))
bpy.context.collection.objects.link(bpy.data.objects.new('fjWater', wmesh))

BROOK_PTS = [(float(x), float(y)) for x, y in BROOK if PL.r(x, y) < PL.reach - 5.0 and y > float(edge_y(x)) + 0.05]
bk = bmesh.new()
pairs = []
for n, (x, y) in enumerate(BROOK_PTS):
    (ax, ay), (bx, by) = BROOK_PTS[max(0, n - 1)], BROOK_PTS[min(len(BROOK_PTS) - 1, n + 1)]
    ln = math.hypot(bx - ax, by - ay)
    nx_, ny_ = -(by - ay) / ln, (bx - ax) / ln
    z = ground(x, y) + 0.3
    hw = 0.95 + 0.15 * math.sin(n / 5.0)
    pairs.append((bk.verts.new(PL.p(x - nx_ * hw, y - ny_ * hw, z)), bk.verts.new(PL.p(x + nx_ * hw, y + ny_ * hw, z))))
for (a0, a1), (b0, b1) in zip(pairs, pairs[1:]):
    bk.faces.new((a0, a1, b1, b0))
finish('fjBrook', bk, material('fjBrookWater', '#62878a', 0.12, emission=('#6f9496', 0.08)), smooth_sides=False)
LIP = (BROOK_PTS[-1][0], BROOK_PTS[-1][1], ground(*BROOK_PTS[-1]) + 0.3)

# ------------------------------------------------------------------ the waterfall: thin streaks leaping clear, broken by gaps that show the rock, spray and foam at the foot
fall = bmesh.new()
V0 = 2.0                                           # the water's speed over the lip, metres a second
for dx in (-0.62, -0.38, -0.14, 0.1, 0.33, 0.58):
    w0 = rng.uniform(0.07, 0.15)
    z = LIP[2] - rng.uniform(0.0, 0.3)
    while z > LEVEL + 0.15:
        zb = max(LEVEL - 0.05, z - rng.uniform(0.9, 2.6))
        nq = int((z - zb) / 0.2) + 1
        row = []
        for q in range(nq + 1):
            zz = z - (z - zb) * q / nq
            t = math.sqrt(2.0 * max(0.0, LIP[2] - zz) / 9.8)
            spread = 1.0 + 0.5 * (LIP[2] - zz) / LIP[2]
            x, y = LIP[0] + dx * spread + 0.08 * math.sin(zz * 1.7 + dx * 9.0), LIP[1] - V0 * t
            w = w0 * spread
            row.append((fall.verts.new(PL.p(x - w, y, zz)), fall.verts.new(PL.p(x + w, y, zz))))
        for (a0, a1), (b0, b1) in zip(row, row[1:]):
            fall.faces.new((a0, a1, b1, b0))
        z = zb - (rng.uniform(0.2, 0.6) if rng.random() < 0.45 else 0.05)
finish('fjFall', fall, material('fjFallWater', '#f2f6f5', 0.3, emission=('#eef3f2', 0.3)), smooth_sides=False)
T_LAND = math.sqrt(2.0 * (LIP[2] - LEVEL) / 9.8)
IMPACT = (LIP[0], LIP[1] - V0 * T_LAND)
mb = bpy.data.metaballs.new('fjSpray')
mb.resolution = mb.render_resolution = 0.003
for _ in range(16):
    el = mb.elements.new(type='BALL')
    el.co = PL.p(IMPACT[0] + rng.uniform(-0.9, 0.9), IMPACT[1] + rng.uniform(-0.5, 0.6), LEVEL + rng.uniform(0.1, 0.9))
    el.radius = 1.6 * rng.uniform(0.3, 0.55) * S
for _ in range(26):                                # foam spreading over the pool
    a, d = rng.uniform(0.0, 6.283), rng.uniform(0.6, 2.2)
    el = mb.elements.new(type='ELLIPSOID')
    el.co = PL.p(IMPACT[0] + d * math.cos(a), IMPACT[1] + 0.7 * d * math.sin(a), LEVEL + 0.02)
    el.radius = 1.6 * rng.uniform(0.25, 0.45) * S
    el.size_z = 0.25
mb.materials.append(material('fjFoam', '#f1f4f2', 0.6, emission=('#f1f4f2', 0.2)))
bpy.context.collection.objects.link(bpy.data.objects.new('fjSpray', mb))

# ------------------------------------------------------------------ the Fula village: round mud huts under thick tiered thatch, the woven fence round the compound
MATS_K = {'mud': material('fjMud', '#b27a4a', 0.95, vary='#a06c42', vary_scale=60, bump=0.5, bump_scale=600),
          'door': material('fjDoor', '#3a2c22', 0.9), 'fence': material('fjFence', '#8f7048', 0.95, vary='#7d6240', vary_scale=200, bump=0.6, bump_scale=900),
          'post': material('fjPost', '#5e4632', 0.9), 'trunk': material('fjTrunk', '#5b4634', 0.9, vary='#4e3c2d', vary_scale=200),
          'pot': material('fjPot', '#8a4f32', 0.8), 'cloth': material('fjCloth', '#d4a23a', 0.8)}
THATCH = thatch('fjThatch', '#b49a5e', '#7c6338')
roofs = bmesh.new()


def hut(cx, cy, r, wall_h, roof_h, door_a):
    """A round hut: mud walls, a dark doorway, and over them a thick thatch roof in two tiers, the lower
    one sweeping out and down over the wall, its eave ragged, a bound topknot at the top."""
    z0 = ground(cx, cy) - 0.1
    K.solid('mud', [(cx + r * math.cos(2.0 * math.pi * k / 28), cy + r * math.sin(2.0 * math.pi * k / 28)) for k in range(28)], z0, z0 + wall_h + 0.2)
    K.opening('door', cx + r * math.cos(door_a), cy + r * math.sin(door_a), z0 + 0.1, 0.75, 1.55, math.cos(door_a), math.sin(door_a), 'round', 0.15)
    R0, ze = r + 0.55, z0 + wall_h - 0.25
    prof = [(0.55 * R0, ze + 0.45), (R0, ze), (R0 * 1.01, ze + 0.14), (0.58 * R0, ze + 0.5 * roof_h), (0.68 * R0, ze + 0.44 * roof_h),
            (0.68 * R0, ze + 0.53 * roof_h), (0.1 * R0, ze + roof_h), (0.13 * R0, ze + roof_h + 0.06), (0.05 * R0, ze + roof_h + 0.5)]
    nt = 36
    rings = []
    for m, (pr, pz) in enumerate(prof):
        eave = m in (1, 2, 4, 5)
        ring_ = []
        for k in range(nt):
            a = 2.0 * math.pi * k / nt
            rr = pr * (1.0 + 0.05 * math.sin(a * 7.0 + cx) + 0.03 * math.sin(a * 13.0 + cy)) if eave else pr
            zz = pz - 0.06 * math.sin(a * 5.0 + cx) if eave else pz
            ring_.append(roofs.verts.new(PL.p(cx + rr * math.cos(a), cy + rr * math.sin(a), zz)))
        rings.append(ring_)
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(nt):
            roofs.faces.new((a_[k], a_[(k + 1) % nt], b_[(k + 1) % nt], b_[k]))
    roofs.faces.new(list(reversed(rings[0])))
    roofs.faces.new(rings[-1])


for a, r, wall_h, roof_h in ((math.radians(80.0), 2.2, 1.9, 3.6), (math.radians(150.0), 1.8, 1.7, 3.1), (math.radians(212.0), 1.9, 1.8, 3.3),
                             (math.radians(280.0), 1.6, 1.6, 2.9), (math.radians(338.0), 1.2, 1.3, 2.3)):
    hx, hy = VCX + 4.3 * math.cos(a), VCY + 4.3 / 1.15 * math.sin(a)
    hut(hx, hy, r, wall_h, roof_h, math.atan2(VCY - hy, VCX - hx))
finish('fjRoofs', roofs, THATCH, smooth_all=True)
GATE = math.atan2(-1.6 - VCY, -1.5 - VCX)          # the compound's way out, towards the track
for k in range(60):
    a = 2.0 * math.pi * k / 60
    if abs((a - GATE + math.pi) % (2.0 * math.pi) - math.pi) < 0.28:
        continue
    fx_, fy_ = VCX + 7.3 * math.cos(a), VCY + 7.3 / 1.15 * math.sin(a)
    if PL.r(fx_, fy_) > PL.reach - 1.2:
        continue
    zf = ground(fx_, fy_)
    K.turned_box('fence', fx_, fy_, 0.8, 0.09, zf - 0.1, zf + 1.25 + 0.08 * math.sin(k * 1.7), a + 0.5 * math.pi)
    if k % 3 == 0:
        K.box('post', fx_ - 0.06, fy_ - 0.06, fx_ + 0.06, fy_ + 0.06, zf - 0.1, zf + 1.5)
for _ in range(6):                                  # pots and a cloth drying in the yard
    a, d = rng.uniform(0.0, 6.283), rng.uniform(0.5, 2.2)
    px_, py_ = VCX + d * math.cos(a), VCY + d * math.sin(a)
    K.blob('pot', px_, py_, ground(px_, py_) + 0.25, 0.28, 0.9)
ZY = ground(VCX, VCY)
K.box('post', VCX - 1.9, VCY - 0.9, VCX - 1.8, VCY - 0.8, ZY - 0.1, ZY + 1.4)
K.box('post', VCX + 0.8, VCY - 0.9, VCX + 0.9, VCY - 0.8, ZY - 0.1, ZY + 1.4)
K.box('cloth', VCX - 1.4, VCY - 0.88, VCX + 0.4, VCY - 0.82, ZY + 0.6, ZY + 1.3)

# ------------------------------------------------------------------ the trees: mangoes about the village, the gallery woods on the talus, low trees on the top, bushes on the ledges


def crowns(name, colour, vary, items, res=0.0018):
    """Metaball crowns, each item (x, y, z, r, squash) a lobe."""
    mb_ = bpy.data.metaballs.new(name)
    mb_.resolution = mb_.render_resolution = res
    for x, y, z, r, sq in items:
        el_ = mb_.elements.new(type='ELLIPSOID')
        el_.co = PL.p(x, y, z)
        el_.radius = 1.6 * r * S
        el_.size_z = sq
    mb_.materials.append(material(name, colour, 0.85, vary=vary, vary_scale=300, bump=0.6, bump_scale=2000, emission=(colour, 0.1)))
    bpy.context.collection.objects.link(bpy.data.objects.new(name, mb_))


TAKEN = [(VCX, VCY, 7.6), (IMPACT[0], IMPACT[1], 4.2)]


def free(x, y, gap):
    return PL.r(x, y) < PL.reach - 1.8 and all(math.hypot(x - tx, y - ty) > tr + gap for tx, ty, tr in TAKEN)


MANGO = []
for mx_, my_, h in ((VCX - 3.5, VCY + 8.6, 8.5), (VCX + 3.8, VCY + 8.0, 7.5), (VCX - 9.2, VCY + 2.8, 8.0), (2.0, -8.5, 7.5)):
    z = ground(mx_, my_)
    K.turned_box('trunk', mx_, my_, 0.6, 0.6, z - 0.1, z + 0.45 * h, 0.3)
    for _ in range(9):
        a, d = rng.uniform(0.0, 6.283), rng.uniform(0.0, 0.28 * h)
        MANGO.append((mx_ + d * math.cos(a), my_ + d * math.sin(a), z + h * rng.uniform(0.6, 0.78), 0.23 * h, 0.75))
    TAKEN.append((mx_, my_, 0.4 * h))
crowns('fjMango', '#2c5428', '#335f2d', MANGO)
WOOD_A, WOOD_B, n_w = [], [], 0
for _ in range(4000):                               # the gallery woods, thick on the talus either side of the pool
    x, y = rng.uniform(-19.0, 19.0), rng.uniform(-6.0, 6.0)
    j, i = at(x, y)
    o = float(OUT[j, i] - W[j, i])
    if not (-0.2 < o < 5.5) or DRIFT[j, i] < 0.42 or abs(x - FX) < 4.6 or TD_[j, i] < 1.4 or SD[j, i] < SHALF[j, i] + 0.6 or not free(x, y, 0.5):
        continue
    if any(math.hypot(x - tx, y - ty) < 1.7 for tx, ty, *_ in WOOD_A + WOOD_B):
        continue
    h = rng.uniform(4.5, 8.0) * (1.0 - 0.3 * float(SIDE[j, i]))
    z = ground(x, y)
    K.box('trunk', x - 0.12, y - 0.12, x + 0.12, y + 0.12, z - 0.1, z + 0.6 * h)
    lobes = WOOD_A if rng.random() < 0.5 else WOOD_B
    for _ in range(3):
        lobes.append((x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), z + h * rng.uniform(0.7, 0.85), 0.24 * h, 0.8))
    n_w += 1
    if n_w >= 90:
        break
for _ in range(600):                                # the valley's scattered trees and the stream's bushes
    x, y = rng.uniform(-19.0, 19.0), rng.uniform(-19.0, 0.0)
    j, i = at(x, y)
    near_stream = SD[j, i] < SHALF[j, i] + 2.5
    if OUT[j, i] < W[j, i] + 5.0 or SD[j, i] < SHALF[j, i] + 0.5 or TD_[j, i] < 1.2 or not free(x, y, 1.0) or (not near_stream and DRIFT[j, i] < 0.6):
        continue
    if any(math.hypot(x - tx, y - ty) < 2.2 for tx, ty, *_ in WOOD_A + WOOD_B):
        continue
    h = rng.uniform(2.0, 3.2) if near_stream else rng.uniform(5.0, 7.0)
    z = ground(x, y)
    if h > 4.0:
        K.box('trunk', x - 0.12, y - 0.12, x + 0.12, y + 0.12, z - 0.1, z + 0.6 * h)
    lobes = WOOD_A if rng.random() < 0.5 else WOOD_B
    for _ in range(3):
        lobes.append((x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), z + h * rng.uniform(0.55, 0.8), 0.27 * h, 0.8))
    n_w += 1
    if n_w >= 130:
        break
TOP = []
for _ in range(900):                                # low trees on the plateau, in clumps
    x, y = rng.uniform(-18.0, 18.0), rng.uniform(5.0, 19.0)
    j, i = at(x, y)
    if OUT[j, i] > -1.5 or BD[j, i] < 2.0 or DRIFT[j, i] < 0.58 or PL.r(x, y) > PL.reach - 4.0 or any(math.hypot(x - tx, y - ty) < 1.8 for tx, ty, *_ in TOP):
        continue
    h, z = rng.uniform(3.0, 4.5), ground(x, y)
    K.box('trunk', x - 0.1, y - 0.1, x + 0.1, y + 0.1, z - 0.1, z + 0.7 * h)
    for _ in range(3):
        TOP.append((x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), z + h * rng.uniform(0.72, 0.88), 0.3 * h, 0.55))
    if len(TOP) >= 75:
        break
LEDGE_BUSH = []
for x, y, z, n in LEDGE_SPOTS[::23]:
    if all(math.hypot(x - bx, y - by) > 1.2 for bx, by, *_ in LEDGE_BUSH):
        LEDGE_BUSH.append((x, y, z + 0.25, rng.uniform(0.3, 0.5), 0.8))
crowns('fjWoodA', '#3d6a2e', '#467534', WOOD_A)
crowns('fjWoodB', '#4f7a34', '#58853a', WOOD_B + LEDGE_BUSH)
crowns('fjTopTrees', '#6b8a3c', '#789844', TOP)

# ------------------------------------------------------------------ rock slabs on the top, boulders in the stream
SL = bmesh.new()
for _ in range(10):
    cx_, cy_ = 0.0, 12.0
    for _ in range(200):
        cx_, cy_ = rng.uniform(-17.0, 17.0), rng.uniform(6.0, 18.0)
        j, i = at(cx_, cy_)
        if OUT[j, i] < -1.2 and BD[j, i] > 2.0 and PL.r(cx_, cy_) < PL.reach - 3.0:
            break
    for _ in range(rng.randint(2, 5)):
        x, y, r = cx_ + rng.uniform(-1.5, 1.5), cy_ + rng.uniform(-1.2, 1.2), rng.uniform(0.4, 1.0)
        geom = bmesh.ops.create_icosphere(SL, subdivisions=2, radius=r * S, matrix=Matrix.Translation(PL.p(x, y, ground(x, y) - 0.1)) @ Matrix.Rotation(rng.uniform(0.0, 6.3), 4, 'Z') @ Matrix.Diagonal((1.4, 1.0, 0.45, 1.0)))
        for v in geom['verts']:
            v.co += Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), rng.uniform(-0.06, 0.06))) * r * S
for k in range(4, len(STREAM) - 4, 9):
    x, y = float(STREAM[k][0]) + rng.uniform(-0.9, 0.9), float(STREAM[k][1]) + rng.uniform(-0.6, 0.6)
    if PL.r(x, y) < PL.reach - 1.5:
        r = rng.uniform(0.25, 0.5)
        bmesh.ops.create_icosphere(SL, subdivisions=2, radius=r * S, matrix=Matrix.Translation(PL.p(x, y, LEVEL - 0.15)) @ Matrix.Diagonal((1.3, 1.0, 0.7, 1.0)))
finish('fjSlabs', SL, ROCK, smooth_sides=False)

# ------------------------------------------------------------------ zebu grazing by the stream, white and brown, humped, their herder; villagers


def zebu(parts_, x, y, a, grazing, s=1.2):
    """A zebu as metaballs: the long body, the hump over the shoulders, the dewlap, the head (down to the
    grass when grazing), legs and tail."""
    ca, sa = math.cos(a), math.sin(a)
    z0 = ground(x, y)

    def P(u, v, z):
        return PL.p(x + ca * u - sa * v, y + sa * u + ca * v, z0 + z)

    q = Quaternion((0.0, 0.0, 1.0), a)
    parts_.append(('ELLIPSOID', P(0.0, 0.0, 1.0 * s), 0.5 * s, (1.8, 0.95, 1.0), q))
    parts_.append(('BALL', P(0.55 * s, 0.0, 1.42 * s), 0.26 * s, (1.0, 1.0, 1.0), q))
    parts_.append(('BALL', P(0.85 * s, 0.0, 0.72 * s), 0.17 * s, (1.0, 1.0, 1.0), q))
    hz, hu = (0.45, 1.25) if grazing else (1.15, 1.2)
    parts_.append(('ELLIPSOID', P(0.95 * s, 0.0, 0.5 * (hz + 1.15) * s), 0.18 * s, (1.6, 0.9, 1.0), q))
    parts_.append(('ELLIPSOID', P(hu * s, 0.0, hz * s), 0.17 * s, (1.5, 0.85, 1.0), q))
    leg = q @ Quaternion((0.0, 1.0, 0.0), 0.5 * math.pi)
    for u in (-0.6, 0.55):
        for v in (-0.2, 0.2):
            parts_.append(('CAPSULE', P(u * s, v * s, 0.4 * s), 0.08 * s, (3.6, 1.0, 1.0), leg))
    parts_.append(('CAPSULE', P(-0.95 * s, 0.0, 0.75 * s), 0.05 * s, (4.0, 1.0, 1.0), q @ Quaternion((0.0, 1.0, 0.0), 1.2)))


HERD = {'fjZebuWhite': ('#d8d2c4', []), 'fjZebuBrown': ('#9c7350', []), 'fjZebuDark': ('#584536', [])}
COWS = []
for _ in range(800):
    x, y = rng.uniform(2.0, 16.0), rng.uniform(-17.0, -3.0)
    j, i = at(x, y)
    if not (SHALF[j, i] + 1.6 < SD[j, i] < 7.0) or OUT[j, i] < W[j, i] + 3.0 or PL.r(x, y) > PL.reach - 2.6 or any(math.hypot(x - cx_, y - cy_) < 3.2 for cx_, cy_ in COWS):
        continue
    COWS.append((x, y))
    name = ('fjZebuWhite', 'fjZebuWhite', 'fjZebuBrown', 'fjZebuDark')[len(COWS) % 4]
    zebu(HERD[name][1], x, y, rng.uniform(0.0, 6.283), rng.random() < 0.6)
    if len(COWS) >= 5:
        break
for name, (colour, parts_) in HERD.items():
    mb_ = bpy.data.metaballs.new(name)
    mb_.resolution = mb_.render_resolution = 0.0016
    for kind, co, r, size, q in parts_:
        el_ = mb_.elements.new(type=kind)
        el_.co, el_.radius, el_.rotation = co, 1.6 * r * S, q
        el_.size_x, el_.size_y, el_.size_z = size
    mb_.materials.append(material(name, colour, 0.8))
    bpy.context.collection.objects.link(bpy.data.objects.new(name, mb_))
K.build(MATS_K, 'fj')
spots = [(COWS[0][0] + 2.0, COWS[0][1] - 1.0)]
for _ in range(60):
    a, d = rng.uniform(0.0, 6.283), rng.uniform(0.6, 3.0)
    x, y = VCX + d * math.cos(a), VCY + d * math.sin(a)
    if all(math.hypot(x - sx_, y - sy_) > 0.9 for sx_, sy_ in spots):
        spots.append((x, y))
    if len(spots) >= 8:
        break
spots += [(PX0 - 3.2, PY0 - 1.6), (PX0 - 2.6, PY0 - 2.4), (-2.0, -4.0)]
K.people([(x, y, ground(x, y)) for x, y in spots], PL.people_scale(1.0), seed=850245)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('fouta-djallon')

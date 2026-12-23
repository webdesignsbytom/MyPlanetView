# East Rennell in the high-quality look (hq.py, parts.py), laid out in metres, after the toon: Lake
# Tegano, the old lagoon of Rennell Island's raised coral atoll and the largest lake in the islands of
# the Pacific. Its dark teal, brackish water fills the middle of the tile and runs off at the back, and
# out of it rise its limestone islets, a few large and many small, gathered in groups: each a pale grey
# rock undercut deep at the waterline into a mushroom's stalk, its forest a green cap overhanging the
# notch. Round the lake the raised rim of the atoll stands a few metres over the water, its shore a low
# limestone bank notched by the lake, a headland of forest reaching out at the left and another at the
# right; on it the rainforest, crowns of many greens leaning out over the water. On the near shore at the
# right a village clearing comes down to a beach of coral sand: three houses under steep thatch of sago
# leaf, coconut palms, an outrigger canoe drawn up; another canoe is out on the lake with two paddlers.
# The lake is cut clean at the tile's back edge, its surface level to the rim over a matte section. The
# scale is shrunk: islets 2 to 13 m across, the forest 6 to 11 m high, the people at real size.
# Run: blender -b --factory-startup -P east-rennell.py -- east-rennell-1024.png 1024 east-rennell.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF
from parts import *
from mathutils import noise
import numpy as np

setup(base=False)
rng = random.Random(161033)
PL = Plan(0.04, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: height and region grids in metres
STEP = 0.125
AXIS = np.arange(-38.0, 38.0 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]
LEVEL = 0.0                                       # the lake's surface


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


def at(X, Y):
    return (min(len(AXIS) - 1, max(0, int(round((Y - AXIS[0]) / STEP)))), min(len(AXIS) - 1, max(0, int(round((X - AXIS[0]) / STEP)))))


def sample(grid, X, Y):
    fx = np.clip((np.asarray(X) - AXIS[0]) / STEP, 0.0, len(AXIS) - 1.001)
    fy = np.clip((np.asarray(Y) - AXIS[0]) / STEP, 0.0, len(AXIS) - 1.001)
    i, j = fx.astype(int), fy.astype(int)
    a, b = fx - i, fy - j
    return grid[j, i] * (1 - a) * (1 - b) + grid[j, i + 1] * a * (1 - b) + grid[j + 1, i] * (1 - a) * b + grid[j + 1, i + 1] * a * b


# the lake: an oval running off the back edge, its shore wandering in bays, a headland from each side
D = 1.0 - ((GX + 1.0) / 30.5) ** 2 - ((GY - 4.0) / np.where(GY > 4.0, 45.0, 27.5)) ** 2
D += 0.5 * (field(5.0, 1) - 0.5)
D -= 0.5 * np.exp(-(((GX + 27.0) / 7.0) ** 2 + ((GY + 2.0) / 3.4) ** 2))
D -= 0.42 * np.exp(-(((GX - 27.0) / 6.0) ** 2 + ((GY - 14.0) / 3.0) ** 2))
_gy, _gx = np.gradient(D, STEP)
SD = D / np.maximum(np.hypot(_gx, _gy), 0.02)    # about how many metres from the shore, in the lake positive
LAKE = SD > 0.0
INL = np.maximum(SD, 0.0)
OUT = np.maximum(-SD, 0.0)
VX, VY = 16.5, -25.0                              # the village clearing on the near shore at the right
ELL = np.hypot((GX - VX) / 9.5, (GY - VY) / 7.5)
CW = 1.0 - sstep(0.7, 1.05, ELL)                 # how much a point is the clearing
NOISE = field(3.0, 2)
BED = (1.0 - CW) * (LEVEL - 0.3 - 1.4 * sstep(0.0, 4.5, INL)) + CW * (LEVEL - 0.06 - 1.55 * sstep(0.0, 8.0, INL))
RR = np.hypot(GX, GY)
NEAR_RIM = sstep(PL.reach - 9.0, PL.reach - 2.0, RR)          # by the tile's rim the bank lies down to a gentle slope
RIM = LEVEL + 0.18 + 0.85 * sstep(0.05, 0.9 + 8.0 * NEAR_RIM, OUT) + 0.9 * sstep(1.5, 12.0, OUT) + 0.4 * (NOISE - 0.5)
FLAT = LEVEL + 0.06 + np.minimum(0.8, 0.13 * OUT) + 0.1 * (NOISE - 0.5)
HEIGHT = np.where(LAKE, BED, (1.0 - CW) * RIM + CW * FLAT)
CLEAR = (CW > 0.5) & ~LAKE
SANDY = CLEAR & (OUT < 3.6 + 1.2 * (NOISE - 0.5))
BANK = ~LAKE & (OUT < 0.75) & ~CLEAR & (NEAR_RIM < 0.3)
FOREST = ~LAKE & (CW < 0.15) & (OUT > 0.4)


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


def lake_at(X, Y):
    return float(sample(SD, X, Y))


def shore_y(x):
    """Where the near shore runs at `x`: the first point coming in from the front that is lake."""
    for y in np.arange(-37.0, 10.0, 0.1):
        if lake_at(x, y) > 0.0:
            return float(y)
    return 0.0


class Nodes:
    """Shorthand for building a material's nodes."""

    def __init__(self, mat):
        self.nt = mat.node_tree
        self.n, self.l = self.nt.nodes, self.nt.links
        self.bsdf = self.n['Principled BSDF']
        self.obj = self.n.new('ShaderNodeTexCoord').outputs['Object']

    def attr(self, name):
        a = self.n.new('ShaderNodeAttribute')
        a.attribute_name = name
        return a.outputs['Fac']

    def noise(self, metres, detail=4.0, rough=0.5):
        tex = self.n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        tex.inputs['Detail'].default_value = detail
        tex.inputs['Roughness'].default_value = rough
        self.l.new(self.obj, tex.inputs['Vector'])
        return tex.outputs['Fac']

    def height(self, lo, hi):
        pos = self.n.new('ShaderNodeSeparateXYZ')
        self.l.new(self.obj, pos.inputs[0])
        return self.span(pos.outputs['Z'], G + lo * S, G + hi * S)

    def span(self, value, a, b, lo=0.0, hi=1.0):
        mr = self.n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = a, b
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = lo, hi
        self.l.new(value, mr.inputs['Value'])
        return mr.outputs['Result']

    def add(self, a, b, k=1.0):
        m = self.n.new('ShaderNodeMath')
        m.operation = 'MULTIPLY_ADD'
        self.l.new(b, m.inputs[0])
        m.inputs[1].default_value = k
        self.l.new(a, m.inputs[2])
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


def limestone(name, lo, hi):
    """Raised coral limestone: pale grey, darkening and greening down to the waterline where the lake has
    eaten its notch; its face pitted and knobbly (bump at two scales), never banded."""
    mat = material(name, '#b4ae9d', 0.9)
    k = Nodes(mat)
    tone = k.add(k.height(lo, hi), k.noise(1.6, detail=3.0), 0.35)
    col = k.ramp(tone, [(0.05, '#3c4438'), (0.28, '#646a5a'), (0.55, '#958f7d'), (0.95, '#aaa38e')])
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.add(k.noise(0.45, detail=6.0, rough=0.65), k.noise(0.12, detail=3.0), 0.5), 0.75)
    return mat


def sand():
    mat = material('erSand', '#e2d7b8', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.noise(2.5, detail=2.0), [(0.35, '#d9cdab'), (0.65, '#e8dec2')])
    col = k.mix(k.span(k.attr('wet'), 0.0, 1.0, 0.0, 0.7), col, '#b3a888')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.3, detail=3.0), 0.15)
    return mat


def bed():
    """The lake's bed: pale coral sand in the shallows, dark green silt down the deep."""
    mat = material('erBed', '#8a8a6a', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.attr('deep'), [(0.05, '#cfc6a2'), (0.35, '#7f8a66'), (1.0, '#2f3d33')])
    k.l.new(col, k.bsdf.inputs['Base Color'])
    return mat


def water_cut():
    """The lake's section at the tile's edge: flat and matte, its teal darkening downward."""
    mat = material('erWaterCut', '#000000', 1.0)
    k = Nodes(mat)
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.0
    col = k.ramp(k.height(-1.8, LEVEL), [(0.0, '#1d4646'), (1.0, '#2f6a66')])
    k.l.new(col, k.bsdf.inputs['Emission Color'])
    k.bsdf.inputs['Emission Strength'].default_value = 1.0
    return mat


WATER_CUT = water_cut()
BANK_ROCK = limestone('erBankRock', -0.4, 1.6)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if LAKE[j, i]:
        return 4
    if SANDY[j, i]:
        return 0
    if (nz < 0.62 and NEAR_RIM[j, i] < 0.3) or BANK[j, i]:
        return 5
    if CLEAR[j, i]:
        return 3
    if FOREST[j, i]:
        return 2
    return 1


land = ground_tile(lambda x, y: raw_ground(*plan_of(x, y)) * S,
                   [sand(), material('erGrassEdge', '#5f8034', 0.95, vary='#6b8c3a', vary_scale=60, bump=0.5, bump_scale=600),
                    material('erLitter', '#4f5130', 0.95, vary='#5a5a36', vary_scale=60, emission=('#4f5130', 0.15)),
                    material('erGrass', '#6f9440', 0.95, vary='#7ca04a', vary_scale=50, bump=0.5, bump_scale=600), bed(), BANK_ROCK,
                    material('erRockCut', '#766c5a', 0.9, vary='#665c4c', vary_scale=40, bump=0.5, bump_scale=300), material('erSoilCut', '#5a4632', 0.9, vary='#665038'), WATER_CUT],
                   pick, rings=380, segs=1300, side_as={4: 8})
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
PX, PY = co[0::3] / S + PL.ox, co[1::3] / S + PL.oy
GV = sample(HEIGHT, PX, PY)
for name, values in (('wet', np.clip(1.0 - (GV - LEVEL) / 0.3, 0.0, 1.0)), ('deep', np.clip((LEVEL - GV) / 1.6, 0.0, 1.0))):
    land.data.attributes.new(name, 'FLOAT', 'POINT')
    land.data.attributes[name].data.foreach_set('value', values)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the lake's water: clear, brackish teal
def lake_water():
    """Clear water: the surface lets the light through but for a little sky it mirrors and a teal skin;
    inside it soaks up red most and blue next, so the shallows show the coral sand pale green and the
    deep goes dark teal."""
    mat = bpy.data.materials.new('erWater')
    mat.use_nodes = True
    k = Nodes(mat)
    k.bsdf.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    k.bsdf.inputs['Roughness'].default_value = 0.08
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.3
    k.bsdf.inputs['IOR'].default_value = 1.33
    ripple = k.n.new('ShaderNodeBump')
    ripple.inputs['Strength'].default_value = 0.05
    ripple.inputs['Distance'].default_value = 0.002
    k.l.new(k.noise(1.2, detail=3.0), ripple.inputs['Height'])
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
    skin.inputs['Base Color'].default_value = lin('#2e6f6a')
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
    soak = np.array([1.5, 0.55, 0.75]) / S
    tint = k.n.new('ShaderNodeVolumeAbsorption')
    tint.inputs['Density'].default_value = float(soak.max())
    tint.inputs['Color'].default_value = (*(1.0 - soak / soak.max()), 1.0)
    k.l.new(tint.outputs[0], out.inputs['Volume'])
    return mat


RINGS, SEGS = 120, 900
RW = PLINTH_R * 0.997 - 0.0002
ang = 2.0 * math.pi * np.arange(SEGS) / SEGS
rad = RW * np.arange(1, RINGS + 1) / RINGS
WZ = float(G + (LEVEL - 0.1) * S)                # a hair under G, so the rim's ground (brought down to G) lies over it
foot_z = G - TURF + 0.002
ring = [(float(RW * math.cos(a)), float(RW * math.sin(a))) for a in ang]
wv = [(0.0, 0.0, WZ)] + [(float(r * math.cos(a)), float(r * math.sin(a)), WZ) for r in rad for a in ang] + [(x, y, WZ) for x, y in ring] + [(x, y, foot_z) for x, y in ring]
wf = [(0, 1 + k, 1 + (k + 1) % SEGS) for k in range(SEGS)]
for i in range(RINGS - 1):
    a0, b0 = 1 + i * SEGS, 1 + (i + 1) * SEGS
    wf += [(a0 + k, b0 + k, b0 + (k + 1) % SEGS, a0 + (k + 1) % SEGS) for k in range(SEGS)]
lip_, foot = 1 + RINGS * SEGS, 1 + (RINGS + 1) * SEGS
cut_from = len(wf)
wf += [(lip_ + k, foot + k, foot + (k + 1) % SEGS, lip_ + (k + 1) % SEGS) for k in range(SEGS)]
wf.append(tuple(foot + k for k in range(SEGS))[::-1])
wmesh = bpy.data.meshes.new('erWater')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(lake_water())
wmesh.materials.append(WATER_CUT)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + [1] * (len(wf) - cut_from))
wmesh.polygons.foreach_set('use_smooth', [True] * cut_from + [False] * (len(wf) - cut_from))
bpy.context.collection.objects.link(bpy.data.objects.new('erWater', wmesh))

# ------------------------------------------------------------------ the forest's materials
CANOPY = [material('erLeafDark', '#2c5628', 0.9, vary='#346030', vary_scale=60), material('erLeaf', '#447a2e', 0.9, vary='#4d8534', vary_scale=60),
          material('erLeafLight', '#6a9a3a', 0.9, vary='#78a642', vary_scale=60), material('erLeafOlive', '#6d7a36', 0.9, vary='#7a863c', vary_scale=60),
          material('erLeafBlue', '#356247', 0.9, vary='#3d6e50', vary_scale=60)]
for mat_ in CANOPY:                               # light through the leaves: no black holes under the crowns
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.28
crowns = [[] for _ in CANOPY]
BARK = material('erBark', '#8a8272', 0.85, vary='#766e60', vary_scale=200, bump=0.5, bump_scale=600, emission=('#8a8272', 0.12))
WOOD = bmesh.new()


def crown(x, y, top, r, m, flat=0.72, n=4):
    """A crown: one broad mass and a few round shoulders merged into one smooth billow, its top at `top`."""
    crowns[m].append((PL.p(x, y, top - 0.62 * r * flat), 0.86 * r * S, flat))
    for _ in range(n):
        a, d = rng.uniform(0.0, 2.0 * math.pi), r * rng.uniform(0.3, 0.5)
        rr = r * rng.uniform(0.58, 0.72)
        crowns[m].append((PL.p(x + d * math.cos(a), y + d * math.sin(a), top - rr * flat - rng.uniform(0.1, 0.35) * r), rr * S, flat))


def bole(x, y, z0, z1, r0, r1, sides=7, tx=None, ty=None):
    """A trunk, tapering, from (x, y) up to (tx, ty) (a lean out over the light)."""
    tx = x if tx is None else tx
    ty = y if ty is None else ty
    rings_ = []
    for t in (0.0, 0.5, 1.0):
        r = r0 + (r1 - r0) * t
        cx, cy = x + (tx - x) * t ** 1.5, y + (ty - y) * t ** 1.5
        rings_.append([WOOD.verts.new(PL.p(cx + r * math.cos(2 * math.pi * k / sides), cy + r * math.sin(2 * math.pi * k / sides), z0 - 0.3 + (z1 - z0 + 0.3) * t)) for k in range(sides)])
    for a, b in zip(rings_, rings_[1:]):
        for k in range(sides):
            WOOD.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))


# ------------------------------------------------------------------ the islets: pale limestone undercut at the waterline, capped with forest
ISLET_ROCK = cavity(limestone('erIsletRock', -0.3, 2.4), 0.03, 0.45)
ISLETS = ((-12.0, 16.0, 7.0, 2.6), (13.0, 21.0, 6.0, 2.4), (15.0, 4.0, 4.2, 2.2), (3.0, 8.0, 3.6, 2.0), (-20.0, 24.0, 3.6, 2.0),
          (-19.0, -3.0, 3.0, 1.8), (-5.0, 25.0, 3.0, 1.8), (21.0, 13.0, 3.2, 1.8), (6.0, 30.0, 2.6, 1.6), (-8.0, 3.0, 2.2, 1.5),
          (-22.0, 12.0, 2.2, 1.5), (-16.0, 30.0, 2.0, 1.4), (22.0, 26.0, 2.0, 1.4), (-6.0, -8.0, 1.8, 1.3), (6.0, -6.0, 1.5, 1.2),
          (-14.0, -12.0, 1.6, 1.2), (12.0, -9.0, 1.3, 1.1), (0.0, -15.0, 1.2, 1.0), (24.0, -2.0, 1.6, 1.2), (-26.0, 6.0, 1.6, 1.2),
          (8.0, 16.0, 1.4, 1.1), (-1.0, 18.0, 1.3, 1.0))
isle_bm = bmesh.new()
placed = []


def islet(cx, cy, r0, hr, seed):
    """One islet: its plan a wobbling round, the rock flaring out under the water to the bed, undercut
    at the waterline into a notch as deep as a stalk can bear, the face above rising a little proud to a
    rounded top; every point pushed in and out by noise so its face is knobbly and fretted."""
    lr = random.Random(seed)
    ph = [lr.uniform(0.0, 2.0 * math.pi) for _ in range(4)]
    amp = (0.13, 0.09, 0.05, 0.03)
    notch = min(1.0, 0.42 * r0)
    prof = ((-2.3, 0.3), (-1.3, 0.18), (-0.55, 0.05), (-0.15, -0.4 * notch), (0.15, -notch), (0.45, -0.85 * notch), (0.8, -0.2 * notch),
            (1.1, 0.08), (1.1 + 0.25 * (hr - 1.1), 0.14), (1.1 + 0.5 * (hr - 1.1), 0.1), (1.1 + 0.75 * (hr - 1.1), 0.14), (hr - 0.12, 0.04),
            (hr, -0.25), (hr + 0.15, -0.75))
    n = min(80, 24 + int(9 * r0))

    def plan_r(t):
        return r0 * (1.0 + sum(a * math.cos((q + 1) * t + p) for q, (a, p) in enumerate(zip(amp, ph))))
    rows = []
    for z, dr in prof:
        row = []
        for k in range(n):
            t = 2.0 * math.pi * k / n
            wander = noise.noise(Vector((math.cos(t) * 1.4 + seed, math.sin(t) * 1.4, 0.5)))
            dr_ = dr * (0.8 + 0.6 * wander) if dr < 0.0 and z < 1.0 else dr
            rr = max(0.18, plan_r(t) + dr_)
            x, y = cx + rr * math.cos(t), cy + rr * math.sin(t)
            zz = z if z <= 1.1 else 1.1 + (z - 1.1) * (1.0 + 0.45 * noise.noise(Vector((math.cos(t) * 1.1 - seed, math.sin(t) * 1.1, 2.0))))
            push = (0.42 * noise.noise(Vector((x * 0.45 + seed * 7.1, y * 0.45, zz * 0.7))) + 0.16 * noise.noise(Vector((x * 1.6, y * 1.6 + seed, zz * 1.6)))
                    + 0.06 * noise.noise(Vector((x * 4.5, y * 4.5, zz * 4.5 + seed))))
            push *= min(1.0, r0 / 2.5)
            row.append(isle_bm.verts.new(PL.p(cx + (rr + push) * math.cos(t), cy + (rr + push) * math.sin(t), zz)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(n):
            isle_bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    top = isle_bm.verts.new(PL.p(cx, cy, hr + 0.4))
    for k in range(n):
        isle_bm.faces.new((rows[-1][k], rows[-1][(k + 1) % n], top))
    # its forest: one broad smooth dome over the top, big shoulders round its lip just overhanging the rock
    # face, and on the large islets a tree or two standing over it
    m0, m1 = lr.sample(range(len(CANOPY)), 2)
    crowns[m0].append((PL.p(cx, cy, hr + 0.1 + 0.25 * r0 * 0.75), 0.78 * r0 * S, 0.42))
    m_ring = max(3, min(8, int(r0 * 1.3)))
    for k in range(m_ring):
        t = 2.0 * math.pi * (k + lr.uniform(-0.2, 0.2)) / m_ring
        rr = r0 * lr.uniform(0.42, 0.52)
        d = plan_r(t) - 0.9 * rr
        crowns[m0 if lr.random() < 0.6 else m1].append((PL.p(cx + d * math.cos(t), cy + d * math.sin(t), hr + 0.55 * rr), rr * S, 0.6))
    if r0 > 3.5:
        for k in range(1 if r0 < 5.0 else 2):
            a, d = lr.uniform(0.0, 2.0 * math.pi), 0.3 * r0 * lr.random()
            x, y = cx + d * math.cos(a), cy + d * math.sin(a)
            bole(x, y, hr, hr + 0.3 * r0 + 2.5, 0.3, 0.18)
            crown(x, y, hr + 0.3 * r0 + 4.5, 0.4 * r0, m1, flat=0.6, n=3)


def fits(cx, cy, r0):
    """An islet fits where open water runs all round it, clear of the shore, the others and the edge."""
    if PL.r(cx, cy) + r0 + 1.6 > PL.reach - 0.5 or any(math.hypot(cx - px, cy - py) < r0 + pr + 1.5 for px, py, pr in placed):
        return False
    return all(lake_at(cx + (r0 + 1.6) * math.cos(t), cy + (r0 + 1.6) * math.sin(t)) > 0.6 for t in np.linspace(0, 2 * math.pi, 24, endpoint=False))


for n_, (cx, cy, r0, hr) in enumerate(ISLETS):
    for step in range(8):                         # where the shore comes too near, drawn in towards the lake's middle and a little smaller
        if fits(cx, cy, r0):
            break
        dx, dy = 0.0 - cx, 10.0 - cy
        dn = math.hypot(dx, dy) or 1.0
        cx, cy = cx + 1.5 * dx / dn, cy + 1.5 * dy / dn
        r0 = max(1.0, 0.9 * r0)
    else:
        print('ISLET SKIPPED', n_, cx, cy, r0)
        continue
    placed.append((cx, cy, r0))
    islet(cx, cy, r0, hr, n_ + 11)
print('ISLETS', len(placed))
ob_isle = finish('erIslets', isle_bm, ISLET_ROCK, smooth_all=True)

# ------------------------------------------------------------------ the rainforest on the rim, leaning out over the lake at the shore
trees = []
for _ in range(30000):
    x, y = rng.uniform(-37.0, 37.0), rng.uniform(-37.0, 37.0)
    j, i = at(x, y)
    if not FOREST[j, i]:
        continue
    out_d = OUT[j, i]
    front = y < -14.0
    if out_d < 3.0:
        h = rng.uniform(5.0, 6.5)
    elif front:
        h = rng.uniform(4.5, 6.5)
    else:
        h = rng.uniform(6.5, 9.5)
    r = rng.uniform(2.6, 3.8)
    if PL.r(x, y) + r > PL.reach - 0.5 or any(math.hypot(x - tx, y - ty) < 0.56 * (r + tr) for tx, ty, tr in trees):
        continue
    trees.append((x, y, r))
    z0 = ground(x, y)
    lx, ly = x, y
    if out_d < 2.5:                               # at the shore they lean out over the water
        gx, gy = float(_gx[j, i]), float(_gy[j, i])
        gn = math.hypot(gx, gy) or 1.0
        lean = 1.0 + 0.6 * rng.random()
        lx, ly = x + lean * gx / gn, y + lean * gy / gn
        if PL.r(lx, ly) + r > PL.reach - 0.5:
            lx, ly = x, y
    bole(x, y, z0, z0 + h - 0.7 * r, 0.3, 0.18, tx=lx, ty=ly)
    m = rng.choices(range(len(CANOPY)), weights=(3, 4, 1.4, 1.2, 2))[0]
    crown(lx, ly, z0 + h, r, m, flat=rng.uniform(0.62, 0.8))
    if len(trees) > 240:
        break
print('TREES', len(trees))
UNDER = material('erUnder', '#3c6a2c', 0.9, vary='#467534', vary_scale=60, emission=('#3c6a2c', 0.3))
under = []
for _ in range(15000):                            # the understory, thick at the forest's edge
    x, y = rng.uniform(-37.0, 37.0), rng.uniform(-37.0, 37.0)
    j, i = at(x, y)
    if not FOREST[j, i] or PL.r(x, y) > PL.reach - 1.8 or OUT[j, i] > 7.0:
        continue
    r = rng.uniform(1.1, 1.9)
    under.append((PL.p(x, y, ground(x, y) + 0.4 * r + rng.uniform(0.0, 0.8)), r * S, 0.75))
    if len(under) > 380:
        break
blob_cloud('erUnder', UNDER, under, subdivisions=2)

# ------------------------------------------------------------------ the village: houses of sago thatch, coconut palms, canoes
FROND_MATS = [material('erFrond', '#5a8a2e', 0.7, vary='#689836', vary_scale=40, sss=0.1), material('erFrondDry', '#9a9a4a', 0.7, vary='#a8a452', vary_scale=40, sss=0.1)]
for mat_ in FROND_MATS:
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.22
FRONDS = [bmesh.new() for _ in FROND_MATS]
NUTS = []


def leaf(bm, x, y, z, a, length, lift, droop, width, serrate=0.45, rows=10):
    """A frond: a strip folded down its middle, rising and arching over and down, its edges cut into
    leaflets."""
    ca, sa = math.cos(a), math.sin(a)
    rows_v = []
    for i in range(rows + 1):
        t = i / rows
        r = length * t
        zc = z + lift * math.sin(math.pi * t * 0.8) - droop * t * t
        w = (width * math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7 + 0.04) * (1.0 - serrate * (i % 2))
        rows_v.append([bm.verts.new(PL.p(x + ca * r - sa * s * w, y + sa * r + ca * s * w, zc + (0.1 if s == 0 else -0.05))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows_v, rows_v[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


TRUNK = material('erPalmTrunk', '#8c7c62', 0.85, vary='#7a6b54', vary_scale=300, bump=0.6, bump_scale=900)


def coconut(x, y, h, lean, a_lean, seed):
    """A coconut palm: a slender trunk curving up from its lean, a crown of arching fronds, nuts under it."""
    lr = random.Random(seed)
    z0 = ground(x, y)
    tx, ty = x + lean * math.cos(a_lean), y + lean * math.sin(a_lean)
    pts = []
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        f = 1.0 - (1.0 - t) ** 2
        pts.append(tuple(PL.p(x + (tx - x) * f, y + (ty - y) * f, z0 - 0.3 + (h + 0.3) * t)))
    tube(f'erPalm{seed}', TRUNK, pts, 0.17 * S, resolution=3)
    for f in range(13):
        a = 2 * math.pi * f / 13 + lr.uniform(-0.15, 0.15)
        dry = f % 5 == 0
        leaf(FRONDS[1 if dry else 0], tx, ty, z0 + h, a, lr.uniform(3.4, 4.2), lr.uniform(0.5, 1.0), lr.uniform(2.0, 3.0) + (0.8 if dry else 0.0), 0.5)
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.uniform(-0.3, 0.3)
        NUTS.append((PL.p(tx + 0.28 * math.cos(a), ty + 0.28 * math.sin(a), z0 + h - 0.3), 0.17 * S, 1.0))


for n_, (x, d, h, lean, a) in enumerate(((8.0, 2.4, 8.0, 1.6, 2.3), (10.0, 1.4, 9.0, 1.8, 1.2), (24.0, 2.0, 7.5, 1.2, 0.6),
                                          (15.0, 9.0, 8.5, 1.4, 2.8), (26.5, 6.0, 6.5, 1.0, 1.9))):
    coconut(x, shore_y(x) - d, h, lean, a, n_ + 3)
for n_, (mat_, bm_f) in enumerate(zip(FROND_MATS, FRONDS)):
    finish(f'erFronds{n_}', bm_f, mat_, smooth_all=True)
blob_cloud('erNuts', material('erNut', '#6e6a2e', 0.7), NUTS, subdivisions=1)

THATCH = thatch('erThatch', '#a08a5c', '#6e5c3c', scale=300.0)
WALL = material('erWeave', '#b39a6c', 0.9, vary='#9c845a', vary_scale=400, bump=0.6, bump_scale=1400)


def house(x0, y0, L, W, wh, rise):
    """A house of the island, its gable end to the viewer: a raised floor of coral stones, low walls of
    woven panels between posts, a doorway in the gable end, and a steep roof of sago-leaf thatch down low
    over the walls, its ridge capped."""
    xl, xr, yf, yb = x0 - W / 2, x0 + W / 2, y0 - L / 2, y0 + L / 2
    z = min(ground(xl + u * W, yf + v * L) for u in (0, 1) for v in (0, 1))
    K.box('floor', xl - 0.25, yf - 0.25, xr + 0.25, yb + 0.25, z - 0.5, z + 0.22)
    t = 0.12
    K.box('wall', xl, yf, xl + t, yb, z + 0.22, z + wh)
    K.box('wall', xr - t, yf, xr, yb, z + 0.22, z + wh)
    K.box('wall', xl + t, yf, xr - t, yf + t, z + 0.22, z + wh)
    K.box('wall', xl + t, yb - t, xr - t, yb, z + 0.22, z + wh)
    for gy in (yf + 0.01, yb - 0.13):             # the gable ends, woven too
        K.prism_y('wall', gy, gy + 0.12, [(xl + 0.05, z + wh - 0.02), (xr - 0.05, z + wh - 0.02), (x0, z + wh + rise - 0.35)])
    for py in (yf, y0, yb):                       # posts at the corners and the middle
        for px in (xl, xr):
            K.box('post', px - 0.11, py - 0.11, px + 0.11, py + 0.11, z + 0.2, z + wh + 0.1)
    K.box('door', x0 - 0.42, yf - 0.05, x0 + 0.42, yf + 0.04, z + 0.22, z + 1.3)
    K.box('post', x0 - 0.55, yf - 0.08, x0 - 0.42, yf + 0.04, z + 0.22, z + 1.4)
    K.box('post', x0 + 0.42, yf - 0.08, x0 + 0.55, yf + 0.04, z + 0.22, z + 1.4)
    K.box('post', x0 - 0.55, yf - 0.08, x0 + 0.55, yf + 0.04, z + 1.3, z + 1.43)
    over, th = 0.85, 0.32
    xe_l, xe_r, ze, zr = xl - over, xr + over, z + wh - 0.42, z + wh + rise
    K.prism_y('thatch', yf - 0.55, yb + 0.55, [(xe_l, ze), (x0, zr), (xe_r, ze), (xe_r, ze - th), (x0, zr - 1.5 * th), (xe_l, ze - th)])
    K.prism_y('ridge', yf - 0.7, yb + 0.7, [(x0 - 0.32, zr - 0.22), (x0, zr + 0.16), (x0 + 0.32, zr - 0.22)])


house(11.5, -25.5, 5.2, 3.4, 1.5, 2.6)
house(17.0, -23.5, 4.4, 3.0, 1.4, 2.3)
house(22.5, -21.0, 4.4, 3.0, 1.4, 2.3)
RZ = ground(20.2, -25.6)
K.box('rack', 19.0, -25.7, 19.2, -25.5, RZ - 0.2, RZ + 1.4)            # a drying rack
K.box('rack', 21.2, -25.7, 21.4, -25.5, RZ - 0.2, RZ + 1.4)
K.box('rack', 19.0, -25.72, 21.4, -25.48, RZ + 1.3, RZ + 1.42)

HULL = material('erHull', '#6a4c34', 0.8, vary='#5a3f2c', vary_scale=200, bump=0.4, bump_scale=700)
FLOAT = material('erFloat', '#8a7356', 0.8, vary='#7a6448', vary_scale=200)


def canoe(x, y, a, length, z_water, beached=False):
    """An outrigger canoe: a dugout hull of round section, its ends drawn up to points; on its left the
    float, a slim pointed log, joined by two booms on short stanchions."""
    hull = bmesh.new()
    ca, sa = math.cos(a), math.sin(a)
    secs = []
    for n_ in range(13):
        t = n_ / 12 * 2.0 - 1.0
        w = 0.36 * (1.0 - abs(t) ** 2.3) + 0.03
        lift = 0.22 * abs(t) ** 3
        sec = []
        for q in range(9):
            ph = math.pi * q / 8
            lx, ly = t * length / 2, -w * math.cos(ph)
            lz = z_water + 0.22 - 0.42 * math.sin(ph) * (1.0 - abs(t) ** 3) + lift
            sec.append(hull.verts.new(PL.p(x + lx * ca - ly * sa, y + lx * sa + ly * ca, lz)))
        secs.append(sec)
    for p, q_ in zip(secs, secs[1:]):
        for q in range(8):
            hull.faces.new((p[q], p[q + 1], q_[q + 1], q_[q]))
    finish(f'erCanoe{x:.0f}', hull, HULL, smooth_all=True)
    fb = bmesh.new()
    off = 1.6
    fx, fy = x - off * sa, y + off * ca
    fz = z_water + 0.02 if not beached else z_water + 0.12
    bmesh.ops.create_uvsphere(fb, u_segments=14, v_segments=8, radius=1.0,
                              matrix=Matrix.Translation(PL.p(fx, fy, fz)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.38 * length * S, 0.12 * S, 0.11 * S, 1.0)))
    finish(f'erFloat{x:.0f}', fb, FLOAT, smooth_all=True)
    for u in (-0.18 * length, 0.18 * length):
        bx, by = x + u * ca, y + u * sa
        K.turned_box('boom', bx - 0.85 * sa, by + 0.85 * ca, 0.1, 2.0, z_water + 0.3, z_water + 0.4, a)
        K.turned_box('boom', bx - off * sa, by + off * ca, 0.07, 0.07, fz, z_water + 0.36, a)


PCX, PCY, PCA = -7.5, -16.0, 0.5
canoe(PCX, PCY, PCA, 5.4, LEVEL)
CBX = 20.5
CBY = shore_y(CBX) - 1.8
canoe(CBX, CBY, 0.15, 5.0, ground(CBX, CBY) + 0.12, beached=True)

for n_, (mat_, blobs) in enumerate(zip(CANOPY, crowns)):
    blob_cloud(f'erCrowns{n_}', mat_, blobs, subdivisions=3)
finish('erWood', WOOD, BARK, smooth_all=True)
K.build({'floor': limestone('erFloorStone', -0.5, 0.5), 'wall': WALL, 'post': material('erPost', '#6e5a42', 0.85), 'door': material('erDoorway', '#2a241c', 0.95),
         'thatch': THATCH, 'ridge': thatch('erRidge', '#8a7650', '#5c4c32', scale=300.0), 'rack': material('erRack', '#7a6448', 0.85),
         'boom': material('erBoom', '#9a8462', 0.8)}, 'er')

# ------------------------------------------------------------------ the people: two paddling on the lake, the village by its houses
ca_, sa_ = math.cos(PCA), math.sin(PCA)
spots = [(PCX - 1.3 * ca_, PCY - 1.3 * sa_, LEVEL - 0.3), (PCX + 1.2 * ca_, PCY + 1.2 * sa_, LEVEL - 0.3)]
spots += [(x, y, ground(x, y)) for x, y in ((14.5, -27.8), (19.2, -23.0), (20.8, -26.5), (9.0, -27.5))]
spots += [(x, shore_y(x) - d, ground(x, shore_y(x) - d)) for x, d in ((13.0, 1.2), (18.0, 1.5))]
K.people(spots, PL.people_scale(1.5), seed=161033)

R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')  # the near shore and the village to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('east-rennell')

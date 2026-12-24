# The Funafuti Conservation Area in the high-quality look (hq.py, parts.py), laid out in metres: a
# stretch of the atoll's western rim, three of its narrow islets (motu) strung along the reef flat with
# a channel between each. The open Pacific in front, the set's waves rising over the reef's outer
# slope in sections; the set wave breaking on the crest, peeling: a smooth glassy shoulder, a lip
# pitching over, turquoise where the light comes through and tearing white, foam thrown up in heaps
# where it lands and spray blown back off it, already broken into a rolling bore of foam at the ends.
# Its whitewater spreads over the reef flat in sheets, torn into lace and holes, thinning towards the
# islets. The flat lies under half a metre of clear water, a turquoise wash with glints of sun over a
# pavement of coral patches, ochre, olive and cream, pale sand in the runnels between them. The
# islets: coral rubble heaped in a ridge on the ocean side, white sand on the lagoon side and round
# their ends, coconut palms leaning out over both, scrub round their edges. Behind them the lagoon,
# clear water over white sand, turquoise deepening to blue, its coral heads dark on the floor. The
# water is a body you look into, tinted by its depth, and every wave dies away before the tile's edge,
# so its cut is flat and level, a matte section of the sea. A small boat run in to a sandy landing on
# the middle islet's ocean side, its visitors on the beach, one wading, one up on the rubble watching
# the surf, all at real size. The islets are drawn shorter and narrower than they are, the reef flat
# narrower, the set wave taller and steeper.
# Run: blender -b --factory-startup -P funafuti.py -- funafuti-1024.png 1024 funafuti.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(851667)
PL = Plan(0.025, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: height and region grids in metres
STEP = 0.2
AXIS = np.arange(-61.0, 61.0 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]
LEVEL = 2.0                                       # the sea; the ocean floor stays above the wood and its rounded edge clear of it


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def across(x, y):
    """Metres across the rim from its middle line, out to the ocean negative, in to the lagoon positive;
    the rim curving round the lagoon."""
    return (y + 1.0 - 0.004 * x * x) / np.sqrt(1.0 + (0.008 * x) ** 2)


def crest_at(x):
    """How far out the reef's crest runs at `x`, in metres across the rim."""
    return -28.0 + 0.8 * np.sin(x / 7.0) + 0.5 * np.sin(x / 2.9 + 1.0)


def y_of(x, v):
    """The plan y of the point `v` metres across the rim at `x`."""
    return v * np.sqrt(1.0 + (0.008 * x) ** 2) - 1.0 + 0.004 * x * x


V = across(GX, GY)
CREST = crest_at(GX)                              # the reef's crest, where the surf breaks
grain = 0.08 * np.sin(GX / 1.3 + GY / 1.7) + 0.06 * np.sin(GX / 0.7 - GY / 1.1)
FLAT = LEVEL - 0.45 + grain + 0.3 * np.exp(-((V - CREST - 1.5) / 1.5) ** 2)                 # the reef flat, its algal ridge by the crest
SLOPE = LEVEL - 0.3 - 4.3 * sstep(CREST, CREST - 13.0, V)                                    # the outer slope
LAGOON = LEVEL - 0.45 - 4.0 * sstep(16.0, 42.0, V) + 0.15 * np.sin(GX / 4.1 + GY / 5.3)
BASE = np.where(V < CREST, SLOPE, np.where(V < 15.0, FLAT, np.minimum(FLAT, LAGOON)))
BASE = np.where((V > CREST - 1.0) & (V < CREST + 1.0), np.maximum(BASE, LEVEL - 0.3 + grain), BASE)

ISLETS = [(-45.0, 19.0, 1.0, 15.0), (3.0, 21.0, 0.0, 19.0), (50.0, 15.0, 0.0, 15.0)]   # middle along, half its length, middle across, half its width
EDGE = np.full(GX.shape, -1.0)                    # 1 in an islet's middle, 0 at its edge
for xm, hl, vc, hw in ISLETS:
    wob = 1.0 + 0.06 * np.sin(GX / 5.3 + xm) + 0.04 * np.sin(GX / 2.1)
    q = ((GX - xm) / hl) ** 4 + ((V - vc) / (hw * wob)) ** 2
    EDGE = np.maximum(EDGE, 1.0 - q)
OCEAN_SIDE = np.zeros(GX.shape, dtype=bool)
for xm, hl, vc, hw in ISLETS:
    OCEAN_SIDE |= (np.abs(GX - xm) < hl + 3.0) & (V < vc)
LAND_X = 8.0                                      # the landing: a beach on the middle islet's ocean side, the boat run in to it
SHORE = sstep(0.0, 6.0, 11.0 - np.abs(GX - LAND_X)) * (V < -14.0)
RIDGE = 0.9 * np.exp(-((EDGE - 0.22) / 0.1) ** 2) * OCEAN_SIDE * (1.0 - 0.5 * SHORE)        # rubble heaped by storms on the ocean side
ISLE = LEVEL - 0.6 + 2.6 * sstep(0.0, 0.32, EDGE) + RIDGE + 0.1 * np.sin(GX / 3.1) * np.sin(GY / 2.3) * sstep(0.3, 0.5, EDGE)
HEIGHT = np.where(EDGE > 0.0, np.maximum(BASE, ISLE), BASE)
BEACH = LEVEL + 1.0 - 0.24 * np.clip(-15.5 - V - 1.6 * np.exp(-((GX - LAND_X) / 6.0) ** 2), 0.0, None)   # the landing's sand shelving into the water, bowed out
HEIGHT = np.where(SHORE > 0.0, np.maximum(HEIGHT, BEACH - 4.0 * (1.0 - SHORE)), HEIGHT)
SANDY = (SHORE > 0.25) & (EDGE < 0.24) & (V > -22.2 + 0.5 * np.sin(GX / 1.9))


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

    def attr(self, name):
        a = self.n.new('ShaderNodeAttribute')
        a.attribute_name = name
        return a.outputs['Fac']

    def noise(self, metres, detail=4.0, stretch=None):
        tex = self.n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        tex.inputs['Detail'].default_value = detail
        if stretch is None:
            self.l.new(self.obj, tex.inputs['Vector'])
        else:
            mp = self.n.new('ShaderNodeMapping')
            mp.inputs['Scale'].default_value = stretch
            self.l.new(self.obj, mp.inputs['Vector'])
            self.l.new(mp.outputs[0], tex.inputs['Vector'])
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

    def plus(self, a, b):
        m = self.n.new('ShaderNodeMath')
        self.l.new(a, m.inputs[0])
        self.l.new(b, m.inputs[1])
        return m.outputs[0]

    def ramp(self, fac, stops, step=False):
        rp = self.n.new('ShaderNodeValToRGB')
        if step:
            rp.color_ramp.interpolation = 'CONSTANT'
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
    """Coral sand: white on the beaches, darker where the water wets it (`wet`); on the lagoon's floor
    rippled and netted with light focused by the ripples on the surface."""
    mat = material('fuSand', '#f2ecdc', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.noise(1.5, detail=3.0), [(0.3, '#ebe3cf'), (0.7, '#f6f1e4')])
    col = k.mix(k.span(k.noise(0.15, detail=2.0), 0.64, 0.72, 0.0, 0.35), col, '#b9ab90')
    col = k.mix(k.span(k.attr('wet'), 0.0, 1.0, 0.0, 0.6), col, '#d3c7aa')
    net = k.n.new('ShaderNodeTexVoronoi')
    net.feature = 'DISTANCE_TO_EDGE'
    net.inputs['Scale'].default_value = 1.0 / (1.1 * S)
    k.l.new(k.obj, net.inputs['Vector'])
    under = k.span(k.attr('depth'), 0.02, 0.1)
    col = k.mix(k.times(k.span(net.outputs['Distance'], 0.0, 0.07, 0.55, 0.0), under), col, '#ffffff')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.3, detail=4.0), 0.2)
    return mat


def reef():
    """The reef flat's pavement under its half metre of water: patches of coral and coralline crust of every
    size and shape, a little raised, ochre, olive or cream by turns and dotted with darker coral heads,
    pale sand in the winding runnels between them, drawn out across the flat towards the islets; down
    the outer slope, plain and darker."""
    mat = material('fuReef', '#a08a64', 0.85)
    k = Nodes(mat)
    runnel = k.span(k.noise(2.0, detail=3.0, stretch=(1.0, 0.6, 1.0)), 0.44, 0.4)
    col = k.ramp(k.noise(4.0, detail=2.0), [(0.4, '#cc8a36'), (0.47, '#cc8a36'), (0.5, '#7d8936'), (0.55, '#7d8936'), (0.59, '#ecd9a4')])
    col = k.mix(k.span(k.noise(0.35, detail=3.0), 0.6, 0.7, 0.0, 0.55), col, '#5f5d3c')
    col = k.mix(runnel, col, '#f1eadb')
    col = k.mix(k.span(k.attr('depth'), 0.1, 0.25), col, '#8f8a76')
    col = k.mix(k.span(k.attr('depth'), 0.3, 0.6), col, '#7a8590')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    rough = k.n.new('ShaderNodeBump')
    rough.inputs['Strength'].default_value = 0.6
    rough.inputs['Distance'].default_value = 0.002
    k.l.new(k.noise(0.4, detail=6.0), rough.inputs['Height'])
    raised = k.n.new('ShaderNodeBump')
    raised.inputs['Strength'].default_value = 0.5
    raised.inputs['Distance'].default_value = 0.004
    k.l.new(k.span(runnel, 0.0, 1.0, 1.0, 0.0), raised.inputs['Height'])
    k.l.new(rough.outputs['Normal'], raised.inputs['Normal'])
    k.l.new(raised.outputs['Normal'], k.bsdf.inputs['Normal'])
    return mat


def rubble():
    """Coral rubble: broken branches and plates of coral, bleached grey-white, heaped by storms."""
    mat = material('fuRubble', '#c9c4b8', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.noise(0.25, detail=5.0), [(0.35, '#9d978a'), (0.5, '#c6c0b2'), (0.65, '#e2ddd2')])
    col = k.mix(k.span(k.noise(2.0, detail=2.0), 0.55, 0.65, 0.0, 0.35), col, '#8a8478')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.18, detail=6.0), 1.0)
    return mat


def litter():
    """The islets' floor under the palms: fallen fronds and husks, thin grass in the light."""
    mat = material('fuLitter', '#8f8458', 0.95)
    k = Nodes(mat)
    col = k.ramp(k.noise(2.0, detail=4.0), [(0.3, '#827c48'), (0.5, '#99925a'), (0.7, '#7d9048')])
    col = k.mix(k.span(k.noise(0.5, detail=3.0), 0.6, 0.7, 0.0, 0.5), col, '#5f5236')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.3, detail=5.0), 0.6)
    return mat


def water_cut():
    """The water's cut at the tile's edge: a flat, matte section of the sea's blue, deepening downward,
    lit the same whichever way a face turns, so the floor's rounded edge under it shows no bevel; turquoise
    where it cuts the shallows."""
    mat = material('fuWaterCut', '#000000', 1.0)
    k = Nodes(mat)
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.0
    col = k.ramp(k.height(-3.2, LEVEL), [(0.0, '#0b3a68'), (0.7, '#145f92'), (1.0, '#186c9c')])
    col = k.mix(k.span(k.attr('depth'), 0.3, 0.08), col, '#3d9aa2')       # where it cuts the shallows, their turquoise
    k.l.new(col, k.bsdf.inputs['Emission Color'])
    k.bsdf.inputs['Emission Strength'].default_value = 1.0
    return mat


WATER_CUT = water_cut()


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    e, v = EDGE[j, i], V[j, i]
    if SANDY[j, i]:
        return 0
    if e > 0.3:
        return 3
    if e > 0.0 and HEIGHT[j, i] > BASE[j, i] + 0.05:
        return 2 if OCEAN_SIDE[j, i] else 0
    return 0 if v > 15.0 else 1


def side(z, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if HEIGHT[j, i] < LEVEL:                      # under the sea: its blue carried down over the floor's rounded edge
        return 6 if z > (HEIGHT[j, i] - 0.4) * S else 4
    return 5 if z > (HEIGHT[j, i] - 0.8) * S else 4


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [sand(), reef(), rubble(), litter(), material('fuEarthCut', '#9a8462', 0.9, vary='#86704f'),
                                                              material('fuSandCut', '#e2d8bf', 0.9, vary='#d2c6a8'), WATER_CUT],
                   pick, rings=400, segs=1300, side=side)
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
PX, PY = co[0::3] / S + PL.ox, co[1::3] / S + PL.oy
GV = sample(HEIGHT, PX, PY)
for name, values in (('depth', np.clip((LEVEL - GV) / 5.0, 0.0, 1.0)),
                     ('wet', np.clip(1.0 - np.abs(GV - LEVEL - 0.15) / 0.35, 0.0, 1.0))):
    land.data.attributes.new(name, 'FLOAT', 'POINT')
    land.data.attributes[name].data.foreach_set('value', values)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the sea: the set wave breaking on the crest, the whitewater thinning over the flat
RIM = 1.0 - sstep(PL.reach - 5.0, PL.reach - 1.5, np.hypot(GX, GY))      # every wave dies away before the tile's edge: a flat cut


def field(sigma, seed):
    """A smooth random field over the grid, about 0 to 1, its blobs about `sigma` metres across."""
    g = np.random.default_rng(seed).standard_normal(GX.shape)
    t = np.arange(-3.0 * sigma, 3.0 * sigma + STEP, STEP)
    ker = np.exp(-0.5 * (t / sigma) ** 2)
    for axis in (0, 1):
        g = np.apply_along_axis(np.convolve, axis, g, ker / ker.sum(), mode='same')
    return np.clip(0.5 + 0.18 * g / g.std(), 0.0, 1.0)


def breaker(x):
    """The set wave at `x`: where its crest runs (metres across the rim), how tall it stands, how far it
    has pitched its lip over (`curl`) and how far it has broken into a rolling bore (`broken`); it
    peels from the right, curling in the middle, a smooth shoulder to the left, already broken at the
    ends, and dies away before the tile's edge."""
    vb = crest_at(x) - 4.0 + 0.5 * np.sin(x / 5.0 + 1.3)
    curl = np.exp(-((x - 6.0) / 13.0) ** 2)
    broken = np.clip(sstep(15.0, 25.0, x) + sstep(-24.0, -34.0, x), 0.0, 1.0)
    fade = sstep(PL.reach - 2.0, PL.reach - 14.0, np.hypot(x, y_of(x, vb)))
    return vb, (2.1 + 0.8 * curl - 0.9 * broken) * fade, curl * fade, broken * fade


def front_of(tall, broken):
    """How far the wave's face reaches in front of its crest."""
    return 0.32 * tall + 0.5 + 1.0 * broken


VB, TALL, CURL, BROKEN = breaker(GX)
BRK = 0.96 * TALL * np.exp(-((V - VB) / np.where(V < VB, 4.5, front_of(TALL, BROKEN))) ** 2)
SWELL = BRK.copy()
for n, (back, height) in enumerate(((13.0, 0.9), (23.0, 0.6))):     # the set's next waves, in sections, not in step
    c = CREST - back + 1.4 * np.sin(GX / 8.5 + 2.1 * n) + 0.6 * np.sin(GX / 3.3 + n)
    tall = height * (0.4 + 0.6 * (0.5 + 0.5 * np.sin(GX / 10.0 + 1.7 * n)) * (0.75 + 0.25 * np.sin(GX / 4.3 + n)))
    SWELL += tall * np.exp(-((V - c) / np.where(V < c, 4.5, 2.6)) ** 2)
SHEETS = 0.65 * field(1.6, 1) + 0.35 * field(0.6, 2)
DENSE = sstep(VB + 0.5, VB + 2.5, V) * np.exp(-np.clip(V - VB - 2.5, 0.0, None) / 5.5) * sstep(-0.15, -0.5, EDGE)
DENSE *= 1.0 - 0.8 * sstep(0.0, 4.0, 11.0 - np.abs(GX - LAND_X)) * sstep(-26.0, -24.0, V)       # calm at the landing
WHITE = sstep(0.62 - 0.4 * DENSE, 0.7 - 0.4 * DENSE, SHEETS) * (DENSE > 0.04)                   # whitewater in sheets, thinning
SWELL += 0.12 * WHITE * DENSE
FOAM = np.maximum(WHITE * (0.55 + 0.45 * DENSE), BROKEN * np.exp(-((V - VB - 0.4) / 1.8) ** 2))
FOAM = np.maximum(FOAM, CURL * np.exp(-((V - VB - 0.9 * TALL) / 1.5) ** 2))
LIFT = np.clip((BRK / np.maximum(TALL, 0.5) - 0.62) / 0.34, 0.0, 1.0) * (1.0 - BROKEN) * sstep(0.8, 1.6, TALL)
SWELL *= np.clip(-EDGE / 0.1, 0.0, 1.0) * RIM     # none over the islets, none at the edge
FOAM *= RIM


def sea():
    """Clear water: the surface lets the light through, all but a little sky it mirrors. Over the reef
    flat and the shallows a turquoise wash, light scattered back from within (`wash`), with a sheen
    and glints of sun; a paler turquoise up the set wave's back where the light comes through it
    (`lift`). The whitewater (`surf`) solid where the wave has just broken, torn into lace and holes
    as it thins over the flat, and lacy where the water laps the shore (`shoal`). Inside, the water
    soaks up red first, then green, so the floor shows turquoise over the sand and deep blue over the
    ocean's slope."""
    mat = bpy.data.materials.new('fuSea')
    mat.use_nodes = True
    k = Nodes(mat)
    k.bsdf.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    k.bsdf.inputs['Roughness'].default_value = 0.22      # wind-ruffled: the palms' reflections blurred and faint
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.25
    k.bsdf.inputs['IOR'].default_value = 1.33
    ripple = k.n.new('ShaderNodeBump')
    ripple.inputs['Strength'].default_value = 0.06
    ripple.inputs['Distance'].default_value = 0.002
    k.l.new(k.noise(0.9, detail=3.0), ripple.inputs['Height'])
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
    layers = surface.outputs[0]
    wash = k.n.new('ShaderNodeBsdfPrincipled')
    wash.inputs['Base Color'].default_value = lin('#55d2c8')
    wash.inputs['Roughness'].default_value = 0.3
    face = k.n.new('ShaderNodeBsdfPrincipled')
    face.inputs['Base Color'].default_value = lin('#58cfc6')
    face.inputs['Roughness'].default_value = 0.15
    for bsdf, fac in ((wash, k.span(k.attr('wash'), 0.0, 1.0, 0.0, 0.26)), (face, k.span(k.attr('lift'), 0.0, 1.0, 0.0, 0.65))):
        k.l.new(ripple.outputs['Normal'], bsdf.inputs['Normal'])
        mx = k.n.new('ShaderNodeMixShader')
        k.l.new(fac, mx.inputs[0])
        k.l.new(layers, mx.inputs[1])
        k.l.new(bsdf.outputs[0], mx.inputs[2])
        layers = mx.outputs[0]
    dots = k.n.new('ShaderNodeTexVoronoi')         # glints of sun off the ripples
    dots.inputs['Scale'].default_value = 1.0 / (0.7 * S)
    k.l.new(k.obj, dots.inputs['Vector'])
    spark = k.times(k.times(k.span(dots.outputs['Distance'], 0.13, 0.08), k.span(k.noise(2.5, detail=2.0), 0.6, 0.7)), k.span(k.attr('wash'), 0.3, 0.7))
    glint = k.n.new('ShaderNodeEmission')
    glint.inputs['Strength'].default_value = 6.0
    foam = k.n.new('ShaderNodeBsdfDiffuse')
    foam.inputs['Color'].default_value = lin('#e8efef')
    churn = k.n.new('ShaderNodeBump')
    churn.inputs['Strength'].default_value = 0.4
    churn.inputs['Distance'].default_value = 0.002
    k.l.new(k.noise(0.25, detail=4.0), churn.inputs['Height'])
    k.l.new(churn.outputs['Normal'], foam.inputs['Normal'])
    lace = k.span(k.plus(k.attr('surf'), k.span(k.noise(0.4, detail=5.0), 0.0, 1.0, -0.55, 0.55)), 0.3, 0.55)
    white = k.n.new('ShaderNodeMath')
    white.operation = 'MAXIMUM'
    k.l.new(lace, white.inputs[0])
    k.l.new(k.times(k.attr('shoal'), k.span(k.noise(0.3, detail=4.0), 0.42, 0.55)), white.inputs[1])
    for bsdf, fac in ((glint, spark), (foam, white.outputs[0])):
        mx = k.n.new('ShaderNodeMixShader')
        k.l.new(fac, mx.inputs[0])
        k.l.new(layers, mx.inputs[1])
        k.l.new(bsdf.outputs[0], mx.inputs[2])
        layers = mx.outputs[0]
    shadow = k.n.new('ShaderNodeMixShader')      # sunlight passes the clear surface whole, so the floor is lit
    k.l.new(k.n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], shadow.inputs[0])
    k.l.new(layers, shadow.inputs[1])
    k.l.new(k.n.new('ShaderNodeBsdfTransparent').outputs[0], shadow.inputs[2])
    out = k.n['Material Output']
    k.l.new(shadow.outputs[0], out.inputs['Surface'])
    soak = np.array([0.22, 0.06, 0.016]) / S      # what a metre of water soaks up, red, green, blue
    tint = k.n.new('ShaderNodeVolumeAbsorption')
    tint.inputs['Density'].default_value = float(soak.max())
    tint.inputs['Color'].default_value = (*(1.0 - soak / soak.max()), 1.0)
    k.l.new(tint.outputs[0], out.inputs['Volume'])
    return mat


RINGS, SEGS = 300, 1200
RW = PLINTH_R * 0.997 - 0.0002                   # just inside the base's edge
ang = 2.0 * math.pi * np.arange(SEGS) / SEGS
rad = RW * np.arange(1, RINGS + 1) / RINGS
WX = np.concatenate([[0.0], np.outer(rad, np.cos(ang)).ravel()])
WY = np.concatenate([[0.0], np.outer(rad, np.sin(ang)).ravel()])
WZ = G + (LEVEL + sample(SWELL, WX / S + PL.ox, WY / S + PL.oy)) * S
foot_z = G - TURF + 0.002
ring = [(float(RW * math.cos(a)), float(RW * math.sin(a))) for a in ang]
wv = list(zip(WX.tolist(), WY.tolist(), WZ.tolist())) + [(x, y, float(G + LEVEL * S)) for x, y in ring] + [(x, y, foot_z) for x, y in ring]
wf = [(0, 1 + k, 1 + (k + 1) % SEGS) for k in range(SEGS)]
for i in range(RINGS - 1):
    a0, b0 = 1 + i * SEGS, 1 + (i + 1) * SEGS
    wf += [(a0 + k, b0 + k, b0 + (k + 1) % SEGS, a0 + (k + 1) % SEGS) for k in range(SEGS)]
lip_, foot = 1 + RINGS * SEGS, 1 + (RINGS + 1) * SEGS   # the cut's top edge its own ring: the surface's shading not bent down over it
cut_from = len(wf)
wf += [(lip_ + k, foot + k, foot + (k + 1) % SEGS, lip_ + (k + 1) % SEGS) for k in range(SEGS)]
wf.append(tuple(foot + k for k in range(SEGS))[::-1])
wmesh = bpy.data.meshes.new('fuSea')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(sea())
wmesh.materials.append(WATER_CUT)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + [1] * (len(wf) - cut_from))
wmesh.polygons.foreach_set('use_smooth', [True] * cut_from + [False] * (len(wf) - cut_from))
PXW, PYW = np.array([v[0] for v in wv]) / S + PL.ox, np.array([v[1] for v in wv]) / S + PL.oy
shallow = LEVEL - sample(HEIGHT, PXW, PYW)
for name, values in (('surf', sample(FOAM, PXW, PYW)), ('lift', sample(LIFT, PXW, PYW)), ('wash', np.clip((2.2 - shallow) / 1.4, 0.0, 1.0)), ('depth', np.clip(shallow / 5.0, 0.0, 1.0)),
                     ('shoal', np.clip(1.0 - shallow / 0.3, 0.0, 1.0) * (shallow > -0.3))):
    wmesh.attributes.new(name, 'FLOAT', 'POINT')
    wmesh.attributes[name].data.foreach_set('value', values)
bpy.context.collection.objects.link(bpy.data.objects.new('fuSea', wmesh))

# ------------------------------------------------------------------ the set wave's lip, pitching over where it curls; its foam
LIP = ((-0.42, -0.22, 0.10), (-0.22, -0.03, 0.10), (0.0, 0.0, 0.10), (0.2, -0.015, 0.09), (0.4, -0.08, 0.08), (0.56, -0.2, 0.07),
       (0.67, -0.38, 0.06), (0.71, -0.57, 0.05), (0.66, -0.74, 0.04), (0.56, -0.85, 0.03))    # forward, up, thick: in the wave's height, from its crest


def lip_mat():
    """The lip: glassy turquoise where it leaves the crest, the light coming through it, tearing into
    white along the crest as it pitches over and falls (`fall`)."""
    mat = material('fuLip', '#4cc6c4', 0.12)
    k = Nodes(mat)
    fall = k.attr('fall')
    col = k.ramp(fall, [(0.0, '#1f8aa3'), (0.2, '#55cdc6'), (0.3, '#b9e9e2')])
    tear = k.span(k.plus(fall, k.span(k.noise(0.3, detail=4.0, stretch=(1.0, 0.3, 0.3)), 0.0, 1.0, -0.2, 0.2)), 0.17, 0.27)
    col = k.mix(tear, col, '#f4f7f7')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.l.new(col, k.bsdf.inputs['Emission Color'])
    k.bsdf.inputs['Emission Strength'].default_value = 0.15
    return mat


def lift_point(x, vb, forward, up):
    """A point `forward` metres in front of the crest line at `x` and `up` metres above the sea."""
    s = math.sqrt(1.0 + (0.008 * x) ** 2)
    return PL.p(x - 0.008 * x / s * forward, float(y_of(x, vb)) + forward / s, LEVEL + up)


bm = bmesh.new()
fall_ = bm.verts.layers.float.new('fall')
loops = []
for x in np.arange(-14.0, 26.0, 0.3):
    vb, tall, curl, _ = (float(q) for q in breaker(x))
    grow = float(sstep(0.12, 0.3, curl))
    sx, sz = tall * (0.3 + 0.7 * curl) * grow, tall * (0.25 + 0.75 * curl) * grow
    outer = [(f * sx, u * sz) for f, u, _ in LIP]
    inner = []
    for i in range(len(LIP)):
        th = LIP[i][2]
        (f0, u0), (f1, u1) = outer[max(0, i - 1)], outer[min(len(LIP) - 1, i + 1)]
        d = math.hypot(f1 - f0, u1 - u0) + 1e-9
        inner.append((outer[i][0] + th * tall * grow * (u1 - u0) / d, outer[i][1] - th * tall * grow * (f1 - f0) / d))
    top = tall * (0.96 + 0.04 * grow)
    loop = []
    for i, (f, u) in enumerate(outer + inner[::-1]):
        v = bm.verts.new(lift_point(x, vb, f, top + u))
        v[fall_] = (i if i < len(LIP) else 2 * len(LIP) - 1 - i) / (len(LIP) - 1)
        loop.append(v)
    loops.append(loop)
for a, b in zip(loops, loops[1:]):
    for k in range(len(a)):
        bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(a)], b[k]))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
finish('fuLip', bm, lip_mat(), smooth_all=True)

FOAM_MAT = material('fuFoam', '#f3f6f5', 0.8, vary='#dfe8e7', vary_scale=300.0, bump=0.5, bump_scale=700.0)
FOAM_MAT.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = lin('#e6eff0')     # light scattered through the foam: no dark undersides
FOAM_MAT.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.35
piles, spray = [], []
for x in np.arange(-56.0, 56.0, 0.6):
    x += rng.uniform(-0.25, 0.25)
    vb, tall, curl, broken = (float(q) for q in breaker(x))
    if curl > 0.25:                               # where the lip lands: foam thrown up
        for n in range(5):
            f = tall * rng.uniform(0.5, 1.6) * (0.3 + 0.7 * curl)
            r = tall * (0.36 if n == 0 and rng.random() < 0.4 else rng.uniform(0.06, 0.22)) * (0.4 + 0.6 * curl)
            piles.append((lift_point(x, vb, f, 0.96 * tall * math.exp(-(f / float(front_of(tall, broken))) ** 2) + rng.uniform(0.1, 0.6) * r), r * S, rng.uniform(0.6, 0.9)))
    if broken > 0.15:                             # the broken wave: a rolling heap of foam
        for _ in range(7):
            f = rng.uniform(-1.2, 2.6)
            r = (0.18 + 1.0 * rng.random() ** 2) * (0.4 + 0.6 * broken)
            w = 4.5 if f < 0.0 else float(front_of(tall, broken))
            piles.append((lift_point(x, vb, f, 0.96 * tall * math.exp(-(f / w) ** 2) + rng.uniform(0.0, 0.45) * r), r * S, rng.uniform(0.55, 0.85)))
    if curl > 0.35 or broken > 0.3:               # spray blown back off the crest
        for _ in range(2):
            r = rng.uniform(0.4, 0.9)
            spray.append((lift_point(x, vb, rng.uniform(-1.6, 0.2), 0.96 * tall + rng.uniform(0.2, 0.9)), r * S, 0.55))
clumps = 0
for _ in range(9000):                             # the whitewater's lumps where it runs on thick over the flat
    x, v = rng.uniform(-56.0, 56.0), rng.uniform(-32.0, -16.0)
    y = float(y_of(x, v))
    j, i = at(x, y)
    if clumps < 420 and WHITE[j, i] > 0.6 and DENSE[j, i] > 0.3 and EDGE[j, i] < -0.05 and PL.r(x, y) < PL.reach - 4.0:
        clumps += 1
        piles.append((PL.p(x, y, LEVEL + SWELL[j, i] + 0.05), rng.uniform(0.3, 0.7) * S, 0.4))
SPRAY = material('fuSpray', '#f4f7f7', 0.9)
veil = SPRAY.node_tree.nodes
see = veil.new('ShaderNodeMixShader')             # half see-through: a veil, not a lump
see.inputs[0].default_value = 0.4
SPRAY.node_tree.links.new(veil['Principled BSDF'].outputs[0], see.inputs[1])
SPRAY.node_tree.links.new(veil.new('ShaderNodeBsdfTransparent').outputs[0], see.inputs[2])
SPRAY.node_tree.links.new(see.outputs[0], veil['Material Output'].inputs['Surface'])
for name, mat_, blobs in (('fuFoamPiles', FOAM_MAT, piles), ('fuSpray', SPRAY, spray)):
    blob_cloud(name, mat_, [b for b in blobs if math.hypot(b[0].x, b[0].y) + b[1] < PL.reach * S - 3.0 * S], subdivisions=2)

# ------------------------------------------------------------------ coral heads on the lagoon's floor
CORAL = [material(f'fuCoral{n}', c, 0.8, vary=v, vary_scale=60.0, bump=0.8) for n, (c, v) in enumerate((('#8a7656', '#6e5e44'), ('#6f7f5a', '#5a6a48'),
                                                                                                        ('#a38c62', '#8c7650'), ('#6a6070', '#56505c')))]
heads = [[] for _ in CORAL]
for _ in range(3000):
    x, y = rng.uniform(-58.0, 58.0), rng.uniform(0.0, 60.0)
    j, i = at(x, y)
    if V[j, i] > 17.0 and EDGE[j, i] < -0.2 and PL.r(x, y) < PL.reach - 4.0 and sum(len(h) for h in heads) < 160:
        cx, cy, z = x, y, ground(x, y)
        size = rng.uniform(1.0, 2.6)
        if z + size < LEVEL - 0.8:
            for _ in range(rng.randint(3, 6)):
                heads[rng.randrange(len(CORAL))].append((PL.p(cx + rng.uniform(-size, size), cy + rng.uniform(-size, size), z + rng.uniform(0.0, 0.5 * size)),
                                                         rng.uniform(0.5, 1.0) * size * S, 0.6))
for n, (mat_, blobs) in enumerate(zip(CORAL, heads)):
    blob_cloud(f'fuCoralHeads{n}', mat_, blobs, subdivisions=2)

# ------------------------------------------------------------------ the islets: coconut palms, the scrub round their edges
TRUNK = cavity(material('fuTrunk', '#857a69', 0.9, vary='#6f6556', vary_scale=200, bump=0.8, bump_scale=900), 0.02, 0.5)
FROND_MATS = [material('fuFrond', '#4f7a2c', 0.7, vary='#5d8a33', vary_scale=40, sss=0.1),
              material('fuFrondLight', '#76973a', 0.7, vary='#86a544', vary_scale=40, sss=0.1),
              material('fuFrondDry', '#9a8f4a', 0.8, vary='#a89a56', vary_scale=40)]
SCRUB_MAT = material('fuScrub', '#4f7a34', 0.9, vary='#5f8a3c', vary_scale=30, bump=0.9, bump_scale=500)
for mat_, glow in zip(FROND_MATS + [SCRUB_MAT], ('#4f7a2c', '#76973a', '#9a8f4a', '#4f7a34')):
    bsdf = mat_.node_tree.nodes['Principled BSDF']    # light through the canopy: no black holes under the crowns
    bsdf.inputs['Emission Color'].default_value = lin(glow)
    bsdf.inputs['Emission Strength'].default_value = 0.25
FRONDS = [bmesh.new() for _ in FROND_MATS]
TRUNKS = bmesh.new()
COCO, CROWNS, SCRUB = [], [], []


def leaf(bm, x, y, z, a, length, lift, droop, width, serrate=0.3, rows=8):
    """A palm's frond: a strip folded down its middle, rising from the top and arching over and down;
    `serrate` cuts its edges into leaflets."""
    ca, sa = math.cos(a), math.sin(a)
    rows_v = []
    for i in range(rows + 1):
        t = i / rows
        r = length * t
        zc = z + lift * math.sin(math.pi * t * 0.8) - droop * t * t
        w = (width * math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7 + 0.05) * (1.0 - serrate * (i % 2))
        rows_v.append([bm.verts.new(PL.p(x + ca * r - sa * s * w, y + sa * r + ca * s * w, zc + (0.14 if s == 0 else -0.06))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows_v, rows_v[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


def palm(x, y, z0, h, lean, a_lean, seed):
    """A coconut palm: its trunk curving as it leans, the crown, fronds in two greens and a dead one
    hanging, its nuts."""
    lr = random.Random(seed)
    ca, sa = math.cos(a_lean), math.sin(a_lean)
    vs = []
    for i in range(9):
        t = i / 8
        cx, cy = x + lean * t ** 1.7 * ca, y + lean * t ** 1.7 * sa
        r = 0.28 - 0.08 * t + 0.15 * (1 - t) ** 8
        vs.append([TRUNKS.verts.new(PL.p(cx + r * math.cos(2 * math.pi * k / 8), cy + r * math.sin(2 * math.pi * k / 8), z0 - 0.3 + (h + 0.3) * t))
                   for k in range(8)])
    for a, b in zip(vs, vs[1:]):
        for k in range(8):
            TRUNKS.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]))
    tx, ty = x + lean * ca, y + lean * sa
    for f in range(13):
        leaf(FRONDS[f % 2], tx, ty, z0 + h + 0.3, 2 * math.pi * f / 13 + seed, lr.uniform(4.2, 5.4), lr.uniform(0.8, 1.3), lr.uniform(2.6, 3.8), 0.8)
    for f in range(3):
        leaf(FRONDS[0], tx, ty, z0 + h + 0.5, 2 * math.pi * (f + 0.5) / 3 + seed, 2.8, 1.9, 0.6, 0.6)
    leaf(FRONDS[2], tx, ty, z0 + h - 0.1, lr.uniform(0.0, 2.0 * math.pi), 3.6, 0.1, 3.4, 0.55)
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.uniform(-0.3, 0.3)
        COCO.append((PL.p(tx + 0.4 * math.cos(a), ty + 0.4 * math.sin(a), z0 + h - 0.3 + lr.uniform(-0.15, 0.15)), 0.22 * S, 1.0))
    CROWNS.append((PL.p(tx, ty, z0 + h - 0.2), 0.5 * S, 1.3))


palms = 0
for gx in range(-14, 15):
    for gy in range(-4, 14):
        x, y = gx * 4.4 + rng.uniform(-1.7, 1.7), gy * 4.4 + rng.uniform(-1.7, 1.7)
        j, i = at(x, y)
        e = EDGE[j, i]
        if e < 0.22 or PL.r(x, y) > PL.reach - 7.0:
            continue
        outward = -math.pi / 2 if OCEAN_SIDE[j, i] else math.pi / 2
        palms += 1
        palm(x, y, ground(x, y), rng.uniform(10.5, 17.0), rng.uniform(0.6, 2.4) * (1.5 - e), outward + rng.uniform(-0.8, 0.8), palms)
for gx in range(-32, 33):
    for gy in range(-8, 30):
        x, y = gx * 1.8 + rng.uniform(-0.7, 0.7), gy * 1.8 + rng.uniform(-0.7, 0.7)
        j, i = at(x, y)
        e = EDGE[j, i]
        if PL.r(x, y) > PL.reach - 3.0 or e < 0.18 or SHORE[j, i] > 0.3 and e < 0.45:    # none on the landing's beach
            continue
        if e < 0.34 and rng.random() < 0.6 or rng.random() < (0.7 if PL.r(x, y) > PL.reach - 9.0 else 0.22):   # thick where no palm fits
            size = rng.uniform(0.9, 1.8)
            for _ in range(rng.randint(2, 4)):       # a bush: a few rounded clumps run together
                SCRUB.append((PL.p(x + rng.uniform(-0.6, 0.6) * size, y + rng.uniform(-0.6, 0.6) * size, ground(x, y) + rng.uniform(0.2, 0.7) * size),
                              rng.uniform(0.55, 0.85) * size * S, rng.uniform(0.6, 0.85)))
finish('fuTrunks', TRUNKS, TRUNK, smooth_all=True)
for n, (mat_, bm) in enumerate(zip(FROND_MATS, FRONDS)):
    finish(f'fuFronds{n}', bm, mat_, smooth_all=True)
blob_cloud('fuCoconuts', material('fuCoco', '#6b6b2a', 0.6), COCO, subdivisions=1)
blob_cloud('fuPalmCrowns', material('fuCrown', '#6a5a3c', 0.9), CROWNS, subdivisions=1)
blob_cloud('fuScrub', SCRUB_MAT, SCRUB, subdivisions=2)

# ------------------------------------------------------------------ the boat run in to the landing, the visitors
HULL = material('fuHull', '#2b6cb0', 0.4)
BAND = material('fuHullBand', '#f2f4f0', 0.4)
INSIDE = material('fuHullInside', '#cfd3cc', 0.6)
bx_ = LAND_X + 2.0
by_, yaw_ = float(y_of(bx_, -23.0)), 0.5


def skiff(x, y, yaw):
    """A small open boat 6 m long, blue with a white band, its outboard tilted up at the stern."""
    bm = bmesh.new()
    rings = []
    for n in range(15):
        u = -1.0 + 2.0 * n / 14
        w = max(0.05, 0.9 * (1.0 - max(0.0, u) ** 2.4) ** 0.6 * (1.0 - 0.15 * max(0.0, -u)))
        top = 0.75 + 0.2 * max(0.0, u) ** 3
        rings.append([bm.verts.new((3.0 * u, sx * w, top - dd * 0.75)) for sx, dd in ((-1.0, 0.0), (-1.0, 0.2), (-0.8, 0.75), (0.0, 1.0), (0.8, 0.75), (1.0, 0.2), (1.0, 0.0))])
    for a, b in zip(rings, rings[1:]):
        for k in range(6):
            f = bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
            f.material_index = 1 if k in (0, 5) else 0
        f = bm.faces.new((a[6], a[0], b[0], b[6]))
        f.material_index = 2
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    m = Matrix.Translation(PL.p(x, y, LEVEL - 0.3)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(S, 4)
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    ob = finish('fuSkiff', bm, HULL, bevel=0.0, segments=1)
    ob.data.materials.append(BAND)
    ob.data.materials.append(INSIDE)
    motor = bmesh.new()
    bmesh.ops.create_cube(motor, size=1.0, matrix=m @ Matrix.Translation((-3.15, 0.0, 1.0)) @ Matrix.Diagonal((0.55, 0.4, 0.7, 1.0)))
    bmesh.ops.create_cube(motor, size=1.0, matrix=m @ Matrix.Translation((-3.35, 0.0, 0.45)) @ Matrix.Rotation(0.5, 4, 'Y') @ Matrix.Diagonal((0.12, 0.1, 0.9, 1.0)))
    finish('fuOutboard', motor, material('fuOutboard', '#2c2f33', 0.5), bevel=0.0, segments=1)


skiff(bx_, by_, yaw_)
people = [(LAND_X - 1.2, -18.6), (LAND_X + 0.3, -18.4), (LAND_X - 2.6, -19.0), (LAND_X + 2.9, -18.8), (bx_ + 3.4, -21.0), (-7.0, -16.8)]
people = [(x, float(y_of(x, v))) for x, v in people]
people = [(x, y, max(ground(x, y), LEVEL - 0.6)) for x, y in people]
K.people(people, PL.people_scale(1.0), seed=851667)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the rim turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('funafuti')

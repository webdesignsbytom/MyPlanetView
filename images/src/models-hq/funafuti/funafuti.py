# The Funafuti Conservation Area in the high-quality look (hq.py, parts.py), laid out in metres: a
# stretch of the atoll's western rim, three of its narrow islets (motu) strung along the reef flat with
# a channel between each. The open Pacific in front, its swells rising over the reef's outer slope,
# turquoise up their faces, and breaking white along the crest, the whitewater running
# on over the reef flat in streaks. The islets: coral rubble heaped in a ridge on the ocean side, white
# sand on the lagoon side and round their ends, coconut palms leaning out over both, scrub round their
# edges. Behind them the lagoon, clear water over white sand, turquoise deepening to blue, its coral
# heads dark on the floor. The water is a body you look into, tinted by its depth. A small boat run
# into the channel by the middle islet, visitors on the sand at its end and one wading, one on the
# rubble watching the surf, all at real size. The islets are drawn shorter and narrower than they are,
# the reef flat narrower, the swells steeper.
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


V = across(GX, GY)
CREST = -28.0 + 0.8 * np.sin(GX / 7.0) + 0.5 * np.sin(GX / 2.9 + 1.0)    # the reef's crest, where the surf breaks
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
RIDGE = 0.9 * np.exp(-((EDGE - 0.22) / 0.1) ** 2) * OCEAN_SIDE                             # rubble heaped by storms on the ocean side
ISLE = LEVEL - 0.6 + 2.6 * sstep(0.0, 0.32, EDGE) + RIDGE + 0.1 * np.sin(GX / 3.1) * np.sin(GY / 2.3) * sstep(0.3, 0.5, EDGE)
HEIGHT = np.where(EDGE > 0.0, np.maximum(BASE, ISLE), BASE)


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
    """The reef flat's pavement: coral and coralline crust, ochre and olive in patches, dark coral heads
    dotted over it, pale sand in the hollows; deeper on the outer slope, darker."""
    mat = material('fuReef', '#a08a64', 0.85)
    k = Nodes(mat)
    col = k.ramp(k.noise(2.5, detail=4.0), [(0.3, '#9c8050'), (0.5, '#b39a66'), (0.7, '#8e8a52')])
    shallow = k.span(k.attr('depth'), 0.25, 0.1)
    col = k.mix(k.times(k.span(k.noise(0.6, detail=3.0), 0.6, 0.7, 0.0, 0.7), shallow), col, '#5d5a3e')
    col = k.mix(k.times(k.span(k.noise(1.2, detail=3.0), 0.3, 0.25, 0.0, 0.5), shallow), col, '#e4dcc4')
    col = k.mix(k.span(k.attr('depth'), 0.15, 0.6), col, '#7a8590')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.4, detail=6.0), 0.6)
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
    """The water's cut at the tile's edge: the sea's blue, deepening downward."""
    mat = material('fuWaterCut', '#2a9cc0', 0.6)
    mat.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.2    # no sky glinting off the floor's rounded edge
    k = Nodes(mat)
    k.l.new(k.ramp(k.height(-3.2, LEVEL), [(0.0, '#0f4f86'), (0.6, '#1c86b6'), (1.0, '#3dbccb')]), k.bsdf.inputs['Base Color'])
    return mat


WATER_CUT = water_cut()


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    e, v = EDGE[j, i], V[j, i]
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

# ------------------------------------------------------------------ the sea: swells rising over the outer slope, breaking white on the crest
SWELL = np.zeros(GX.shape)
FOAM = np.zeros(GX.shape)
for n, (back, height, rear, front) in enumerate(((2.5, 1.5, 3.5, 0.9), (10.5, 0.85, 3.8, 1.8), (19.0, 0.55, 4.0, 2.4))):
    c = CREST - back + 0.6 * np.sin(GX / 6.0 + n)
    tall = height * (0.75 + 0.25 * np.sin(GX / 9.0 + 2.0 * n))
    SWELL += tall * np.exp(-((V - c) / np.where(V < c, rear, front)) ** 2)
    FOAM = np.maximum(FOAM, (0.35 if n else 1.0) * np.exp(-((V - c - 0.6) / (1.3 if n else 2.0)) ** 2))
for back, height in ((-4.0, 0.22), (-10.0, 0.14)):    # the whitewater running on over the flat
    SWELL += height * np.exp(-((V - CREST + back) / np.where(V < CREST - back, 2.5, 1.0)) ** 2)
FOAM = np.maximum(FOAM, 0.75 * sstep(CREST - 1.0, CREST + 0.5, V) * (1.0 - sstep(CREST + 2.0, CREST + 9.0, V)))
SWELL *= np.clip(-EDGE / 0.1, 0.0, 1.0)          # none over the islets


def sea():
    """Clear water: the surface lets the light through, all but a little sky it mirrors, a paler
    turquoise up the swells' faces (`lift`) and the foam,
    thick and white where the swells break (`surf`) and lacy where the water laps the shore (`shoal`);
    inside, the water soaks up red first, then green, so the floor shows turquoise over the sand and
    deep blue over the ocean's slope."""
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
    foam = k.n.new('ShaderNodeBsdfDiffuse')
    foam.inputs['Color'].default_value = lin('#f6f8f8')
    streaks = k.span(k.noise(0.6, detail=5.0, stretch=(0.3, 1.0, 1.0)), 0.3, 0.6)
    surf = k.n.new('ShaderNodeMath')
    surf.operation = 'MAXIMUM'
    k.l.new(k.times(k.span(k.attr('surf'), 0.15, 0.95), k.span(streaks, 0.0, 1.0, 0.0, 1.0)), surf.inputs[0])
    k.l.new(k.times(k.attr('shoal'), k.span(k.noise(0.3, detail=4.0), 0.42, 0.55)), surf.inputs[1])
    face = k.n.new('ShaderNodeBsdfPrincipled')     # the light through a swell's upper face, a paler turquoise
    face.inputs['Base Color'].default_value = lin('#58cfc6')
    face.inputs['Roughness'].default_value = 0.15
    k.l.new(ripple.outputs['Normal'], face.inputs['Normal'])
    lit = k.n.new('ShaderNodeMixShader')
    k.l.new(k.span(k.attr('lift'), 0.1, 1.0, 0.0, 0.6), lit.inputs[0])
    k.l.new(surface.outputs[0], lit.inputs[1])
    k.l.new(face.outputs[0], lit.inputs[2])
    white = k.n.new('ShaderNodeMixShader')
    k.l.new(surf.outputs[0], white.inputs[0])
    k.l.new(lit.outputs[0], white.inputs[1])
    k.l.new(foam.outputs[0], white.inputs[2])
    shadow = k.n.new('ShaderNodeMixShader')      # sunlight passes the clear surface whole, so the floor is lit
    k.l.new(k.n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], shadow.inputs[0])
    k.l.new(white.outputs[0], shadow.inputs[1])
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
wv = list(zip(WX.tolist(), WY.tolist(), WZ.tolist())) + [(float(RW * math.cos(a)), float(RW * math.sin(a)), foot_z) for a in ang]
wf = [(0, 1 + k, 1 + (k + 1) % SEGS) for k in range(SEGS)]
for i in range(RINGS - 1):
    a0, b0 = 1 + i * SEGS, 1 + (i + 1) * SEGS
    wf += [(a0 + k, b0 + k, b0 + (k + 1) % SEGS, a0 + (k + 1) % SEGS) for k in range(SEGS)]
outer, foot = 1 + (RINGS - 1) * SEGS, 1 + RINGS * SEGS
cut_from = len(wf)
wf += [(outer + k, foot + k, foot + (k + 1) % SEGS, outer + (k + 1) % SEGS) for k in range(SEGS)]
wf.append(tuple(foot + k for k in range(SEGS))[::-1])
wmesh = bpy.data.meshes.new('fuSea')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(sea())
wmesh.materials.append(WATER_CUT)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + [1] * (len(wf) - cut_from))
wmesh.polygons.foreach_set('use_smooth', [True] * cut_from + [False] * (len(wf) - cut_from))
PXW, PYW = np.array([v[0] for v in wv]) / S + PL.ox, np.array([v[1] for v in wv]) / S + PL.oy
shallow = LEVEL - sample(HEIGHT, PXW, PYW)
for name, values in (('surf', sample(FOAM, PXW, PYW)), ('lift', np.clip(sample(SWELL, PXW, PYW) / 1.3, 0.0, 1.0)), ('shoal', np.clip(1.0 - shallow / 0.3, 0.0, 1.0) * (shallow > -0.3))):
    wmesh.attributes.new(name, 'FLOAT', 'POINT')
    wmesh.attributes[name].data.foreach_set('value', values)
bpy.context.collection.objects.link(bpy.data.objects.new('fuSea', wmesh))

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
        if PL.r(x, y) > PL.reach - 3.0 or e < 0.18:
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

# ------------------------------------------------------------------ the boat run into the channel, the visitors
HULL = material('fuHull', '#eef0ec', 0.4)
BAND = material('fuHullBand', '#2f6fae', 0.4)
INSIDE = material('fuHullInside', '#cfd3cc', 0.6)
bx_, by_, yaw_ = -20.0, -1.0 + 0.004 * 400.0 + 1.0, 1.75


def skiff(x, y, yaw):
    """A small open boat 6 m long, white with a blue band, its outboard tilted up at the stern."""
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
people = [(-16.0, 1.5), (-15.3, -0.5), (-16.4, -2.5), (bx_ + 1.6, by_ - 1.2), (5.0, -18.0)]
people = [(x, y, max(ground(x, y), LEVEL - 0.6)) for x, y in people]
K.people(people, PL.people_scale(1.0), seed=851667)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the rim turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('funafuti')

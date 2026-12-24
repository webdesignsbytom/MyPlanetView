# Odzala-Kokoua National Park in the high-quality look (hq.py, parts.py), laid out in metres, after the
# toon: a bai in the Congo's rainforest, the open marshy clearing where the forest's animals come out to
# drink and dig for salts. The bai fills the middle and the front of the tile, a meadow of short sedge,
# tussocks in drifts, its ground trodden to bare red-brown mud round the water. A stream comes out of the
# forest at the back left and wanders across it in loose bends, wider and narrower by turns, past a mud
# wallow where it spreads, and so off the tile at the front, cut clean over a matte section of water.
# Round the back and the sides the forest wall: crowns of every height and green, giants with spreading
# crowns above them, the edge thick with the big paddle leaves of the Marantaceae. Forest elephants are
# out in the bai, smaller than the savanna's, their tusks straight and pointing down, their legs red with
# the mud: one drinking at the wallow, a cow and her calf walking across; a herd of red forest buffalo
# grazes at the front right; a gorilla family sits at the forest's edge on the left. At the back stands
# Lango camp on its stilts at the forest's edge: a deck over the bai with its rail, a lodge of boards
# under a hipped thatch roof, stairs down to the ground, visitors on the deck watching. The forest is
# drawn at a fraction of its height, the trees 8 to 16 m; the animals a third larger than life so they
# read; the people at real size.
# Run: blender -b --factory-startup -P odzala.py -- odzala-1024.png 1024 odzala.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF
from parts import *
from mathutils import noise, Quaternion
import numpy as np

setup(base=False)
rng = random.Random(263883)
PL = Plan(0.045, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: height and region grids in metres
STEP = 0.1
AXIS = np.arange(-34.0, 34.0 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]
LEVEL = 0.0                                       # the stream's surface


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


# the stream: a line of bends from the forest at the back left to the front edge, smoothed, its width wandering
PTS = np.array([(-21.0, 33.0), (-16.0, 21.0), (-9.0, 13.0), (-12.5, 5.5), (-6.5, -0.5), (1.5, -2.0), (7.0, -8.5), (2.0, -15.5), (5.5, -23.0), (1.5, -35.0)])
seg = np.hypot(*np.diff(PTS, axis=0).T)
cum = np.concatenate(([0.0], np.cumsum(seg)))
TT = np.linspace(0.0, cum[-1], 900)
LX, LY = np.interp(TT, cum, PTS[:, 0]), np.interp(TT, cum, PTS[:, 1])
for _ in range(40):
    LX[1:-1] = 0.25 * LX[:-2] + 0.5 * LX[1:-1] + 0.25 * LX[2:]
    LY[1:-1] = 0.25 * LY[:-2] + 0.5 * LY[1:-1] + 0.25 * LY[2:]
HW_LINE = 1.15 + 0.55 * np.sin(TT * 0.33 + 1.0) + 0.25 * np.sin(TT * 0.95)
DIST = np.full(GX.shape, 1e9)
HW = np.zeros(GX.shape)
for k in range(0, len(TT), 2):                    # the distance to the stream's middle line, and its width there
    d = np.hypot(GX - LX[k], GY - LY[k])
    nearer = d < DIST
    DIST = np.where(nearer, d, DIST)
    HW = np.where(nearer, HW_LINE[k], HW)
POOLS = ((-4.0, 3.8, 2.9), (10.5, -3.5, 1.7))     # the wallow by the stream, a smaller pool to the right
PD = np.full(GX.shape, 1e9)
for px, py, pr in POOLS:
    PD = np.minimum(PD, np.hypot(GX - px, (GY - py) * 1.25) - pr)
NOISE = field(2.5, 3)
WDIST = np.minimum(DIST - HW, PD + 0.4 * (NOISE - 0.5))   # metres from the water's edge, in the water negative
WATER = WDIST < 0.0
BQ = (GX / 22.5) ** 2 + (np.maximum(GY + 8.0, 0.0) / 20.0) ** 2 + 0.5 * (field(4.0, 4) - 0.5)
BW = 1.0 - sstep(0.85, 1.12, BQ)                 # how much a point is the bai
INSIDE_BAI = BW > 0.5
BED = LEVEL - 0.12 - 0.55 * sstep(0.0, 1.2, -WDIST)
BAI_H = LEVEL + 0.1 + 0.25 * sstep(0.0, 3.5, WDIST) + 0.18 * (NOISE - 0.5)
FOREST_H = LEVEL + 0.55 + 0.5 * sstep(0.0, 6.0, WDIST) + 0.5 * (field(5.0, 5) - 0.5)
HEIGHT = np.where(WATER, BED, BW * BAI_H + (1.0 - BW) * FOREST_H)
FINE = field(0.8, 9)
MUD = ~WATER & (WDIST < 0.35 + 1.9 * (FINE - 0.3) + 0.8 * (NOISE - 0.5)) & (BW > 0.3)   # trodden mud in tongues and bays, the sedge reaching the water between
FOREST = BW < 0.25


def ground(X, Y):
    return float(sample(HEIGHT, X, Y))


def wet_at(X, Y):
    return float(sample(WDIST, X, Y))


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

    def noise(self, metres, detail=4.0):
        tex = self.n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        tex.inputs['Detail'].default_value = detail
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


def mud():
    """The bai's trodden mud: red-brown, darker and wetter down to the water (`wet`), pocked."""
    mat = material('odMud', '#8a5e3e', 0.85)
    k = Nodes(mat)
    col = k.ramp(k.noise(1.8, detail=3.0), [(0.3, '#74503a'), (0.7, '#86604a')])
    col = k.mix(k.span(k.attr('wet'), 0.0, 1.0, 0.0, 0.8), col, '#4e3626')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.25, detail=4.0), 0.35)
    return mat


def bed():
    mat = material('odBed', '#6a4e36', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.attr('deep'), [(0.05, '#7d5c3e'), (0.5, '#4e3a28'), (1.0, '#33281e')])
    k.l.new(col, k.bsdf.inputs['Base Color'])
    return mat


def water_cut():
    mat = material('odWaterCut', '#000000', 1.0)
    k = Nodes(mat)
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.0
    col = k.ramp(k.height(-1.0, LEVEL), [(0.0, '#3e3a24'), (1.0, '#5e5a36')])
    k.l.new(col, k.bsdf.inputs['Emission Color'])
    k.bsdf.inputs['Emission Strength'].default_value = 1.0
    return mat


WATER_CUT = water_cut()


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if WATER[j, i]:
        return 4
    if MUD[j, i]:
        return 0
    if FOREST[j, i]:
        return 2
    if BW[j, i] < 0.6:
        return 3
    return 1


def side(z, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if HEIGHT[j, i] < LEVEL:
        return 7 if z > (HEIGHT[j, i] - 0.3) * S else 5
    return 6 if z > (HEIGHT[j, i] - 0.3) * S else 5


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S,
                   [mud(), material('odSedge', '#8aa83e', 0.95, vary='#7c9c36', vary_scale=50, bump=0.6, bump_scale=700),
                    material('odLitter', '#5a5232', 0.95, vary='#655c38', vary_scale=60, emission=('#5a5232', 0.15)),
                    material('odEdgeGrass', '#6e8e34', 0.95, vary='#7a9a3a', vary_scale=60, bump=0.5, bump_scale=600), bed(),
                    material('odEarthCut', '#7a5238', 0.9, vary='#6c4832'), material('odTurfCut', '#5d5a32', 0.9, vary='#55522e'), WATER_CUT],
                   pick, rings=340, segs=1150, side=side, side_as={4: 7})
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
PX, PY = co[0::3] / S + PL.ox, co[1::3] / S + PL.oy
GV = sample(HEIGHT, PX, PY)
for name, values in (('wet', np.clip(1.0 - (GV - LEVEL) / 0.25, 0.0, 1.0)), ('deep', np.clip((LEVEL - GV) / 0.65, 0.0, 1.0))):
    land.data.attributes.new(name, 'FLOAT', 'POINT')
    land.data.attributes[name].data.foreach_set('value', values)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the water, clear and tinged olive-brown
def stream_water():
    mat = bpy.data.materials.new('odWater')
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
    skin.inputs['Base Color'].default_value = lin('#7e7a52')
    skin.inputs['Roughness'].default_value = 0.12
    k.l.new(ripple.outputs['Normal'], skin.inputs['Normal'])
    mx = k.n.new('ShaderNodeMixShader')
    mx.inputs[0].default_value = 0.25
    k.l.new(surface.outputs[0], mx.inputs[1])
    k.l.new(skin.outputs[0], mx.inputs[2])
    shadow = k.n.new('ShaderNodeMixShader')
    k.l.new(k.n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], shadow.inputs[0])
    k.l.new(mx.outputs[0], shadow.inputs[1])
    k.l.new(k.n.new('ShaderNodeBsdfTransparent').outputs[0], shadow.inputs[2])
    out = k.n['Material Output']
    k.l.new(shadow.outputs[0], out.inputs['Surface'])
    soak = np.array([0.55, 0.7, 1.4]) / S
    tint = k.n.new('ShaderNodeVolumeAbsorption')
    tint.inputs['Density'].default_value = float(soak.max())
    tint.inputs['Color'].default_value = (*(1.0 - soak / soak.max()), 1.0)
    k.l.new(tint.outputs[0], out.inputs['Volume'])
    return mat


RINGS, SEGS = 120, 900
RW = PLINTH_R * 0.997 - 0.0002
ang = 2.0 * math.pi * np.arange(SEGS) / SEGS
rad = RW * np.arange(1, RINGS + 1) / RINGS
WZ = float(G + LEVEL * S)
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
wmesh = bpy.data.meshes.new('odWater')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(stream_water())
wmesh.materials.append(WATER_CUT)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + [1] * (len(wf) - cut_from))
wmesh.polygons.foreach_set('use_smooth', [True] * cut_from + [False] * (len(wf) - cut_from))
bpy.context.collection.objects.link(bpy.data.objects.new('odWater', wmesh))

# ------------------------------------------------------------------ Lango camp: a deck on stilts at the forest's edge, the lodge behind it
CX, CY = 11.0, 11.5                               # the deck's front middle
ZG = max(ground(CX + u, CY + v) for u in (-4.5, 4.5) for v in (0.0, 6.0))
DZ = ZG + 2.6                                     # the deck's top
for px in (-4.2, -1.4, 1.4, 4.2):                 # the stilts
    for py in (0.3, 3.0, 5.8):
        x, y = CX + px, CY + py
        K.box('stilt', x - 0.14, y - 0.14, x + 0.14, y + 0.14, ground(x, y) - 0.3, DZ - 0.18)
    K.box('beam', CX + px - 0.12, CY + 0.1, CX + px + 0.12, CY + 6.0, DZ - 0.42, DZ - 0.18)
K.box('deck', CX - 4.6, CY - 0.1, CX + 4.6, CY + 6.2, DZ - 0.18, DZ)
for k in range(10):                               # the deck's boards, each a hair proud
    x0 = CX - 4.55 + 0.91 * k
    K.box('board', x0 + 0.02, CY - 0.06, x0 + 0.88, CY + 2.6, DZ - 0.02, DZ + 0.025)
for px in np.linspace(-4.45, 4.45, 9):            # the rail round the deck's open front and ends
    K.box('rail', CX + px - 0.06, CY + 0.0, CX + px + 0.06, CY + 0.12, DZ, DZ + 1.0)
for s_ in (-1, 1):
    for py in (1.0, 2.0):
        K.box('rail', CX + s_ * 4.45 - 0.06, CY + py - 0.06, CX + s_ * 4.45 + 0.06, CY + py + 0.06, DZ, DZ + 1.0)
for zr in (DZ + 0.5, DZ + 0.96):
    K.box('rail', CX - 4.5, CY - 0.0, CX + 4.5, CY + 0.12, zr, zr + 0.07)
    K.box('rail', CX - 4.5, CY + 0.0, CX - 4.38, CY + 2.6, zr, zr + 0.07)
    K.box('rail', CX + 4.38, CY + 0.0, CX + 4.5, CY + 2.6, zr, zr + 0.07)
LX0, LX1, LY0, LY1 = CX - 3.6, CX + 3.6, CY + 2.8, CY + 5.8   # the lodge
K.box('plank', LX0, LY1 - 0.15, LX1, LY1, DZ, DZ + 2.4)
K.box('plank', LX0, LY0, LX0 + 0.15, LY1, DZ, DZ + 2.4)
K.box('plank', LX1 - 0.15, LY0, LX1, LY1, DZ, DZ + 2.4)
K.box('plank', LX0, LY0, CX - 1.0, LY0 + 0.15, DZ, DZ + 2.4)
K.box('plank', CX + 1.0, LY0, LX1, LY0 + 0.15, DZ, DZ + 2.4)
K.box('plank', CX - 1.0, LY0, CX + 1.0, LY0 + 0.15, DZ + 2.0, DZ + 2.4)
K.box('shade', CX - 1.0, LY0 + 0.05, CX + 1.0, LY0 + 0.1, DZ, DZ + 2.0)     # the open doorway, dark inside
for px in (-2.4, 2.4):                            # windows either side, their frames and sills
    K.box('shade', CX + px - 0.6, LY0 - 0.03, CX + px + 0.6, LY0 + 0.05, DZ + 0.9, DZ + 1.8)
    K.box('frame', CX + px - 0.72, LY0 - 0.08, CX + px + 0.72, LY0 + 0.02, DZ + 0.78, DZ + 0.9)
    K.box('frame', CX + px - 0.68, LY0 - 0.06, CX + px + 0.68, LY0 + 0.02, DZ + 1.8, DZ + 1.9)
    for dx in (-0.66, 0.0, 0.6):
        K.box('frame', CX + px + dx, LY0 - 0.06, CX + px + dx + 0.06, LY0 + 0.02, DZ + 0.9, DZ + 1.8)
for px in (-3.6, 0.0, 3.6):                       # posts holding the roof out over the deck
    K.box('stilt', CX + px - 0.11, CY + 1.0 - 0.11, CX + px + 0.11, CY + 1.0 + 0.11, DZ, DZ + 2.35)
K.box('beam', LX0 - 0.1, CY + 0.9, LX1 + 0.1, CY + 1.1, DZ + 2.25, DZ + 2.45)
K.hip('thatch', LX0 - 0.2, CY + 1.0, LX1 + 0.2, LY1, DZ + 2.4, 2.6, over=0.9)
K.box('ridgecap', CX - 1.6, CY + 3.35, CX + 1.6, CY + 3.75, DZ + 4.9, DZ + 5.12)
for k in range(9):                                # the stairs down the deck's right end
    t = k / 9.0
    sx = CX + 4.6 + 0.35 * k
    zt = DZ - (k + 1) * (DZ - ZG) / 10.0
    K.box('board', sx, CY + 3.4, sx + 0.38, CY + 4.5, zt - 0.08, zt)
K.box('beam', CX + 4.55, CY + 3.3, CX + 7.9, CY + 3.4, ZG - 0.2, DZ - 0.05)
K.box('beam', CX + 4.55, CY + 4.5, CX + 7.9, CY + 4.6, ZG - 0.2, DZ - 0.05)

# ------------------------------------------------------------------ the forest: canopy of every height and green, giants above, the Marantaceae at the edge
CANOPY = [material('odLeafDark', '#2f5a2a', 0.9, vary='#376531', vary_scale=60), material('odLeaf', '#46742f', 0.9, vary='#4f7f34', vary_scale=60),
          material('odLeafLight', '#6c9036', 0.9, vary='#799c3e', vary_scale=60), material('odLeafBronze', '#7d7b3c', 0.9, vary='#8a8442', vary_scale=60),
          material('odLeafBlue', '#3a6346', 0.9, vary='#426e4e', vary_scale=60)]
for mat_ in CANOPY:
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.3
BARK = material('odBark', '#8e8676', 0.85, vary='#7a7264', vary_scale=200, bump=0.5, bump_scale=600, emission=('#8e8676', 0.15))
WOOD = bmesh.new()
crowns = [[] for _ in CANOPY]


def bole(x, y, z0, z1, r0, r1, sides=8):
    kx, ky = rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)
    rings_ = []
    for t in (0.0, 0.5, 1.0):
        r = r0 + (r1 - r0) * t
        cx, cy = x + kx * math.sin(math.pi * t), y + ky * math.sin(math.pi * t)
        rings_.append([WOOD.verts.new(PL.p(cx + r * math.cos(2 * math.pi * k / sides), cy + r * math.sin(2 * math.pi * k / sides), z0 - 0.3 + (z1 - z0 + 0.3) * t)) for k in range(sides)])
    for a, b in zip(rings_, rings_[1:]):
        for k in range(sides):
            WOOD.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))


def buttresses(x, y, z0, r, h, n, seed):
    lr = random.Random(seed)
    for f in range(n):
        a = 2.0 * math.pi * f / n + lr.uniform(-0.3, 0.3)
        reach_ = lr.uniform(1.4, 2.2) * h / 4.0
        ca, sa = math.cos(a), math.sin(a)
        top = h * lr.uniform(0.8, 1.1)
        prof = [(r * 0.8, top)] + [(r * 0.8 + reach_ * t, top * (1.0 - t) ** 2 + 0.05) for t in (0.25, 0.5, 0.75, 1.0)] + [(r * 0.8, -0.3)]
        front = [WOOD.verts.new(PL.p(x + d * ca - 0.12 * sa, y + d * sa + 0.12 * ca, z0 + zz)) for d, zz in prof]
        back = [WOOD.verts.new(PL.p(x + d * ca + 0.12 * sa, y + d * sa - 0.12 * ca, z0 + zz)) for d, zz in prof]
        add_prism(WOOD, front, back)


def crown(x, y, top, r, m, flat=0.7, n=5):
    crowns[m].append((PL.p(x, y, top - 0.6 * r * flat), 0.84 * r * S, flat))
    for _ in range(n):
        a, d = rng.uniform(0.0, 2.0 * math.pi), r * rng.uniform(0.28, 0.5)
        rr = r * rng.uniform(0.56, 0.74)
        crowns[m].append((PL.p(x + d * math.cos(a), y + d * math.sin(a), top - rr * flat - rng.uniform(0.0, 0.35) * r), rr * S, flat))


def clear_of_camp(x, y, r):
    return not (CX - 6.5 - r < x < CX + 9.0 + r and CY - 2.0 - r < y < CY + 7.5)


GIANTS = ((-6.0, 22.0, 16.0, 5.5, 3), (16.0, 22.5, 15.0, 5.0, 1), (-21.0, 9.0, 15.0, 5.0, 0), (24.5, 4.0, 14.0, 4.8, 4), (2.0, 27.0, 15.5, 5.0, 2))
trees = []
for n, (x, y, h, r, m) in enumerate(GIANTS):
    z0 = ground(x, y)
    bole(x, y, z0, z0 + h - 1.5, 0.75, 0.4)
    if n in (2, 3):
        buttresses(x, y, z0, 0.75, 3.0, 6, n)
    for a in (0.4, 2.5, 4.4):
        ex, ey = x + 0.45 * r * math.cos(a), y + 0.45 * r * math.sin(a)
        bole(ex, ey, z0 + h - 4.5, z0 + h - 0.8, 0.28, 0.15, 6)
    crown(x, y, z0 + h, r, m, flat=0.5, n=7)
    trees.append((x, y, r + 1.0))
for _ in range(25000):
    x, y = rng.uniform(-33.0, 33.0), rng.uniform(-33.0, 33.0)
    j, i = at(x, y)
    if not FOREST[j, i]:
        continue
    h = rng.uniform(9.0, 13.0) if rng.random() < 0.7 else rng.uniform(6.0, 8.5)
    r = rng.uniform(3.0, 4.4) * (0.85 if h < 8.6 else 1.0)
    if PL.r(x, y) + r > PL.reach - 0.4 or not clear_of_camp(x, y, r) or any(math.hypot(x - tx, y - ty) < 0.62 * (r + tr) for tx, ty, tr in trees):
        continue
    trees.append((x, y, r))
    z0 = ground(x, y)
    bole(x, y, z0, z0 + h - 0.8 * r, 0.32, 0.2)
    m = rng.choices(range(len(CANOPY)), weights=(3, 4, 1.5, 1.2, 2))[0]
    crown(x, y, z0 + h, r, m, flat=rng.uniform(0.6, 0.85))
    if len(trees) > 110:
        break
print('TREES', len(trees))
UNDER = material('odUnder', '#3f6a2c', 0.9, vary='#497634', vary_scale=60, emission=('#3f6a2c', 0.3))
under = []
for _ in range(12000):
    x, y = rng.uniform(-33.0, 33.0), rng.uniform(-33.0, 33.0)
    j, i = at(x, y)
    if not FOREST[j, i] or PL.r(x, y) > PL.reach - 2.0 or not clear_of_camp(x, y, 1.5):
        continue
    if len(under) > 320:
        break
    r = rng.uniform(1.3, 2.2)
    under.append((PL.p(x, y, ground(x, y) + 0.45 * r + rng.uniform(0.0, 1.2)), r * S, 0.75))
blob_cloud('odUnder', UNDER, under, subdivisions=2)

# the Marantaceae: clumps of tall paddle leaves on their stalks along the forest's edge
MARANT = [material('odMarant', '#4f8a32', 0.6, vary='#5b963a', vary_scale=40, sss=0.1, emission=('#4f8a32', 0.2)),
          material('odMarantLight', '#7aa646', 0.6, vary='#86b04e', vary_scale=40, sss=0.1, emission=('#7aa646', 0.2))]
PADDLES = [bmesh.new(), bmesh.new()]
STALKS = bmesh.new()


def paddle(bm, x, y, z, a, tilt, length, width, stalk):
    """A leaf: a stalk rising then a broad pointed blade folded a little along its midrib, curving out."""
    ca, sa = math.cos(a), math.sin(a)
    rows_v = []
    for i in range(9):
        t = i / 8
        out = stalk * math.sin(tilt) + length * t * math.sin(tilt + 0.6 * t)
        up = stalk * math.cos(tilt) + length * t * math.cos(tilt + 0.6 * t)
        w = width * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.8 + 0.02
        rows_v.append([bm.verts.new(PL.p(x + ca * out - sa * s * w, y + sa * out + ca * s * w, z + up + (0.06 if s == 0 else -0.04))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows_v, rows_v[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))
    sx, sy = x + ca * stalk * math.sin(tilt), y + sa * stalk * math.sin(tilt)
    a0 = [STALKS.verts.new(PL.p(x + 0.04 * u, y + 0.04 * v, z - 0.1)) for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1))]
    a1 = [STALKS.verts.new(PL.p(sx + 0.03 * u, sy + 0.03 * v, z + stalk * math.cos(tilt))) for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1))]
    for k in range(4):
        STALKS.faces.new((a0[k], a0[(k + 1) % 4], a1[(k + 1) % 4], a1[k]))


clumps = 0
for _ in range(20000):
    x, y = rng.uniform(-32.0, 32.0), rng.uniform(-32.0, 32.0)
    j, i = at(x, y)
    if not (0.12 < BW[j, i] < 0.55) or WATER[j, i] or PL.r(x, y) > PL.reach - 2.0 or not clear_of_camp(x, y, 1.0):
        continue
    clumps += 1
    z0 = ground(x, y)
    for f in range(rng.randint(6, 9)):
        paddle(PADDLES[int(rng.random() < 0.3)], x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), z0, rng.uniform(0, 2 * math.pi),
               rng.uniform(0.25, 0.8), rng.uniform(1.0, 1.4), rng.uniform(0.32, 0.42), rng.uniform(0.8, 1.6))
    if clumps > 46:
        break
for n, (mat_, bm_) in enumerate(zip(MARANT, PADDLES)):
    finish(f'odPaddles{n}', bm_, mat_, smooth_all=True)
finish('odStalks', STALKS, material('odStalk', '#5e7a36', 0.7), smooth_all=True)
for n, (mat_, blobs) in enumerate(zip(CANOPY, crowns)):
    blob_cloud(f'odCrowns{n}', mat_, blobs, subdivisions=3)

# ------------------------------------------------------------------ the bai's sedge: tussocks in drifts, thicker towards the forest, none on the mud
TUFT = [material('odTuft', '#8fae44', 0.9, vary='#9cb84c', vary_scale=60), material('odTuftDry', '#a8ac58', 0.9, vary='#b4b662', vary_scale=60)]
tufts_bm = [bmesh.new(), bmesh.new()]


def tuft(x, y, h, seed):
    lr = random.Random(seed)
    bm = tufts_bm[int(lr.random() < 0.3)]
    z = ground(x, y) - 0.03
    for k in range(10):
        a = 2.0 * math.pi * k / 10 + lr.uniform(-0.25, 0.25)
        lean, length = lr.uniform(0.15, 0.6), h * lr.uniform(0.7, 1.1)
        ca, sa = math.cos(a), math.sin(a)
        mid_out, mid_up = 0.05 + 0.55 * length * math.sin(0.7 * lean), 0.55 * length * math.cos(0.7 * lean)
        tip_out, tip_up = mid_out + 0.45 * length * math.sin(1.7 * lean), mid_up + 0.45 * length * math.cos(1.7 * lean)
        base = [bm.verts.new(PL.p(x + 0.05 * ca - q * 0.05 * sa, y + 0.05 * sa + q * 0.05 * ca, z)) for q in (-1, 1)]
        mid = [bm.verts.new(PL.p(x + mid_out * ca - q * 0.035 * sa, y + mid_out * sa + q * 0.035 * ca, z + mid_up)) for q in (-1, 1)]
        tip = bm.verts.new(PL.p(x + tip_out * ca, y + tip_out * sa, z + tip_up))
        bm.faces.new((base[0], base[1], mid[1], mid[0]))
        bm.faces.new((mid[0], mid[1], tip))


DRIFT = field(3.5, 7)
tufted = 0
for _ in range(40000):
    x, y = rng.uniform(-32.0, 32.0), rng.uniform(-32.0, 32.0)
    j, i = at(x, y)
    if BW[j, i] < 0.3 or WATER[j, i] or MUD[j, i] or PL.r(x, y) > PL.reach - 0.8:
        continue
    if rng.random() > (DRIFT[j, i] - 0.3) * 2.6 + (1.0 - BW[j, i]) * 0.8:
        continue
    tufted += 1
    tuft(x, y, rng.uniform(0.5, 0.95), tufted)
    if tufted > 2600:
        break
for n, (mat_, bm_) in enumerate(zip(TUFT, tufts_bm)):
    finish(f'odTufts{n}', bm_, mat_, smooth_all=True)


# ------------------------------------------------------------------ the animals: smooth fused bodies (metaballs), placed in metres
BODIES = {}


def ball(mat, x, y, z, r, size=(1.0, 1.0, 1.0), yaw=0.0, pitch=0.0):
    """One ellipsoid of a body, semi-axes r * size (metres), turned to `yaw` and tipped by `pitch`."""
    BODIES.setdefault(mat, []).append((PL.p(x, y, z), r * S, size, Quaternion((0.0, 0.0, 1.0), yaw) @ Quaternion((0.0, 1.0, 0.0), pitch)))


def local(x0, y0, a, u, v):
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def limb(bm, p0, p1, r0, r1, segs=8):
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


ELE = material('odElephant', '#6e665e', 0.8, vary='#625a52', vary_scale=200, bump=0.4, bump_scale=900, emission=('#6e665e', 0.12))
ELE_MUD = material('odElephantMud', '#7c5440', 0.85, vary='#6e4a38', vary_scale=200, emission=('#7c5440', 0.1))
IVORY = bmesh.new()
HORNS = bmesh.new()


def elephant(x0, y0, a, s, drink=0.0):
    """A forest elephant drawn s of its size: the round body, high domed head, rounded ears, the trunk
    down (to the water when drinking), the tusks slim and straight, pointing down; legs red with mud."""
    z0 = ground(x0, y0)

    def b(mat, u, v, w, r, size=(1, 1, 1), yaw=0.0, pitch=0.0):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(mat, x, y, z0 + w * s, r * s, size, a + yaw, pitch)
    b(ELE, 0.0, 0.0, 2.0, 1.0, (1.45, 0.92, 0.95))
    b(ELE, -0.85, 0.0, 2.0, 0.9, (1.0, 0.95, 1.0))
    b(ELE, 0.75, 0.0, 2.15, 0.9, (1.0, 1.0, 1.05))
    b(ELE, 1.75, 0.0, 2.55 - 0.15 * drink, 0.62, (1.0, 0.9, 1.1))
    b(ELE, 1.65, 0.0, 2.95 - 0.15 * drink, 0.42, (1.0, 0.95, 0.8))
    for v in (-1.0, 1.0):
        b(ELE, 1.38, 0.66 * v, 2.62 - 0.15 * drink, 0.55, (0.22, 0.95, 1.0), 0.35 * v)       # the rounded ears
        for u in (0.85, -0.95):                   # the legs, pillars red with mud below the knee
            for k, w in enumerate((1.55, 1.15, 0.8, 0.5, 0.25)):
                b(ELE if w > 0.9 else ELE_MUD, u, 0.48 * v, w, 0.36 - 0.015 * k)
        bx, by = local(x0, y0, a, 2.1 * s, 0.24 * v * s)
        ox, oy = local(x0, y0, a, 2.45 * s, 0.2 * v * s)
        limb(IVORY, (bx, by, z0 + (2.05 - 0.15 * drink) * s), (ox, oy, z0 + (1.15 - 0.1 * drink) * s), 0.075 * s, 0.03 * s)
    tip_w = 0.35 if drink else 0.75
    tip_u = 2.75 if drink else 2.25
    for k in range(9):                            # the trunk, hanging (or reaching to the water) and curling at its tip
        t = k / 8.0
        u = 2.25 + (tip_u - 2.25) * t ** 1.4 + 0.15 * math.sin(math.pi * t)
        w = (2.25 - 0.15 * drink) + (tip_w - 2.25 + 0.15 * drink) * t
        b(ELE, u, 0.0, w, 0.22 - 0.1 * t)
    b(ELE, -1.75, 0.0, 1.6, 0.07, (1.0, 1.0, 3.0))   # the tail
    b(ELE, -1.8, 0.0, 1.05, 0.08)


BUF = material('odBuffalo', '#8a4a2a', 0.8, vary='#7a4024', vary_scale=200, emission=('#8a4a2a', 0.1))
BUF_DARK = material('odBuffaloDark', '#4a2c1c', 0.8, emission=('#4a2c1c', 0.1))
EAR_FRINGE = material('odEarFringe', '#d8c8a8', 0.9)


def buffalo(x0, y0, a, graze, s=1.5):
    """A forest buffalo: small and red, its horns swept back off its brow, its big ears fringed pale;
    graze 1 with its head down to the sedge."""
    z0 = ground(x0, y0)

    def b(mat, u, v, w, r, size=(1, 1, 1), yaw=0.0, pitch=0.0):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(mat, x, y, z0 + w * s, r * s, size, a + yaw, pitch)
    b(BUF, 0.0, 0.0, 0.92, 0.42, (1.9, 0.95, 0.95))
    b(BUF, 0.5, 0.0, 0.98, 0.42, (1.1, 1.0, 1.12))
    b(BUF, -0.55, 0.0, 0.92, 0.38, (1.1, 1.0, 1.0))
    hw = 1.0 - 0.6 * graze
    b(BUF, 0.92, 0.0, 0.92 - 0.3 * graze, 0.24, (1.2, 1.0, 1.0))
    b(BUF, 1.18, 0.0, hw, 0.2, (1.4, 0.95, 1.0), 0.0, 0.6 + 0.5 * graze)
    b(BUF_DARK, 1.42, 0.0, hw - 0.12 - 0.12 * graze, 0.1, (1.0, 1.2, 0.9))
    for v in (-1.0, 1.0):
        b(EAR_FRINGE, 1.06, 0.26 * v, hw + 0.08, 0.13, (0.5, 1.2, 0.8), 0.3 * v)
        b(BUF, 1.04, 0.25 * v, hw + 0.08, 0.11, (0.5, 1.1, 0.75), 0.3 * v)
        bx, by = local(x0, y0, a, 1.12 * s, 0.1 * v * s)
        ox, oy = local(x0, y0, a, 0.92 * s, 0.32 * v * s)
        limb(HORNS, (bx, by, z0 + (hw + 0.17) * s), (ox, oy, z0 + (hw + 0.27) * s), 0.08 * s, 0.025 * s, 6)
        for u in (0.5, -0.6):
            for k, w in enumerate((0.62, 0.42, 0.24)):
                b(BUF if k == 0 else BUF_DARK, u, 0.2 * v, w, 0.1 - 0.012 * k)
            b(BUF_DARK, u, 0.2 * v, 0.06, 0.08)
    b(BUF, -0.95, 0.0, 0.7, 0.05, (1.0, 1.0, 3.5))


FUR = material('odGorilla', '#2c2926', 0.75, vary='#34302c', vary_scale=200, emission=('#2c2926', 0.25))
SILVER = material('odSilver', '#9c9a94', 0.8, emission=('#9c9a94', 0.1))
FACE = material('odFace', '#24221f', 0.5, emission=('#24221f', 0.2))
GS = 1.8


def gorilla_sitting(x0, y0, a, silverback, sc=1.0):
    z0 = ground(x0, y0)

    def b(mat, u, v, w, r, size=(1, 1, 1)):
        x, y = local(x0, y0, a, u * GS * sc, v * GS * sc)
        ball(mat, x, y, z0 + w * GS * sc, r * GS * sc, size, a)
    b(FUR, -0.12, 0.0, 0.45, 0.4, (1.0, 1.0, 0.95))
    b(FUR, 0.0, 0.0, 0.8, 0.38, (1.0, 1.0, 1.05))
    for v in (-1, 1):
        b(FUR, 0.08, 0.27 * v, 0.98, 0.22)
        b(FUR, 0.22, 0.34 * v, 0.74, 0.15, (1.0, 1.0, 1.2))
        b(FUR, 0.34, 0.35 * v, 0.45, 0.13, (1.0, 1.0, 1.2))
        b(FUR, 0.4, 0.33 * v, 0.14, 0.12, (1.0, 1.0, 0.8))
        b(FUR, 0.15, 0.26 * v, 0.22, 0.18, (1.0, 1.0, 0.8))
    b(FUR, 0.16, 0.0, 1.22, 0.19)
    b(FUR, 0.1, 0.0, 1.38, 0.11 if silverback else 0.08, (1.0, 1.0, 1.2))
    b(FACE, 0.31, 0.0, 1.17, 0.1, (1.0, 1.0, 0.9))
    if silverback:
        b(SILVER, -0.3, 0.0, 0.62, 0.3, (1.0, 1.0, 0.9))
        b(SILVER, -0.24, 0.0, 0.86, 0.24, (1.0, 1.0, 0.8))


def gorilla_walking(x0, y0, a, sc=1.0):
    z0 = ground(x0, y0)

    def b(mat, u, v, w, r, size=(1, 1, 1)):
        x, y = local(x0, y0, a, u * GS * sc, v * GS * sc)
        ball(mat, x, y, z0 + w * GS * sc, r * GS * sc, size, a)
    b(FUR, -0.4, 0.0, 0.62, 0.3, (1.0, 1.0, 0.9))
    b(FUR, -0.05, 0.0, 0.74, 0.34, (1.0, 1.0, 0.95))
    b(FUR, 0.25, 0.0, 0.84, 0.31)
    b(FUR, 0.5, 0.0, 0.88, 0.16)
    b(FUR, 0.46, 0.0, 1.0, 0.08, (1.0, 1.0, 1.2))
    b(FACE, 0.63, 0.0, 0.83, 0.09, (1.0, 1.0, 0.9))
    for v in (-1, 1):
        b(FUR, 0.32, 0.25 * v, 0.55, 0.13, (1.0, 1.0, 1.4))
        b(FUR, 0.36, 0.27 * v, 0.28, 0.12, (1.0, 1.0, 1.3))
        b(FUR, 0.4, 0.28 * v, 0.08, 0.11, (1.0, 1.0, 0.7))
        b(FUR, -0.48, 0.2 * v, 0.36, 0.15, (1.0, 1.0, 1.2))
        b(FUR, -0.42, 0.2 * v, 0.12, 0.11, (1.0, 1.0, 0.8))


def dry_spot(x, y, need=0.8):
    """The nearest point to (x, y) at least `need` metres from the water."""
    for k in range(40):
        if wet_at(x, y) > need:
            return x, y
        x, y = x + 0.35 * math.cos(k * 2.4), y + 0.35 * math.sin(k * 2.4)
    return x, y


elephant(*dry_spot(-0.6, 4.6, 0.3), math.pi + 0.15, 1.45, drink=1.0)
elephant(*dry_spot(6.8, -6.0), 2.75, 1.45)
elephant(*dry_spot(4.4, -8.9), 2.6, 0.78)
for (x, y, a, g) in ((11.0, -14.0, 2.2, 1.0), (14.5, -11.5, 2.9, 0.0), (12.5, -18.5, 1.9, 1.0), (16.5, -16.0, 2.5, 1.0), (9.0, -20.5, 0.6, 0.0),
                     (-7.0, -15.0, 0.3, 1.0), (-10.5, -18.5, 0.9, 1.0), (-4.5, -20.0, 2.8, 0.0), (-12.5, -12.5, -0.4, 1.0)):
    buffalo(*dry_spot(x, y), a, g)
gorilla_sitting(-18.5, -4.0, -0.5, True)
gorilla_walking(-16.0, -1.5, -0.2)
gorilla_sitting(-16.8, -6.0, 0.2, False, 0.55)
gorilla_sitting(-20.0, -1.5, -0.8, False, 0.85)

for mat_, els in BODIES.items():                  # each body one smooth, fused shape
    mb = bpy.data.metaballs.new(f'{mat_.name}Body')
    mb.resolution = mb.render_resolution = 0.0018
    for c, r, size, q in els:
        el = mb.elements.new(type='ELLIPSOID')
        el.co = c
        el.radius = 1.6 * r
        el.size_x, el.size_y, el.size_z = size
        el.rotation = q
    mb.materials.append(mat_)
    bpy.context.collection.objects.link(bpy.data.objects.new(f'{mat_.name}Body', mb))
finish('odIvory', IVORY, material('odIvoryMat', '#e8dfc8', 0.5), smooth_all=True)
finish('odHorns', HORNS, material('odHorn', '#3a3028', 0.6), smooth_all=True)
finish('odWood', WOOD, BARK, smooth_all=True)

TIMBER = material('odTimber', '#8a6a4a', 0.8, vary='#7a5c40', vary_scale=300, bump=0.4, bump_scale=1200)
K.build({'stilt': material('odStilt', '#6a5038', 0.85, vary='#5c442e', vary_scale=300), 'beam': material('odBeam', '#5e4632', 0.85), 'deck': TIMBER,
         'board': material('odBoard', '#9a7a56', 0.8, vary='#8a6c4a', vary_scale=300), 'rail': material('odRail', '#6e5238', 0.8), 'plank': TIMBER,
         'shade': material('odShade', '#2a231c', 0.95), 'frame': material('odFrame', '#c9b48e', 0.7), 'thatch': thatch('odThatch', '#a68e5c', '#705c3a', scale=300.0),
         'ridgecap': thatch('odRidge', '#8a7650', '#5c4c32', scale=300.0)}, 'od')

# ------------------------------------------------------------------ the people: visitors on the deck, a guide on the stairs
spots = [(CX + x, CY + y, DZ) for x, y in ((-3.0, 1.3), (-1.2, 1.0), (0.8, 1.6), (2.8, 1.2))]
spots += [(CX + 6.2, CY + 3.95, ZG + (DZ - ZG) * 0.45)]
K.people(spots, PL.people_scale(1.5), seed=263883)

R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')  # the bai and the camp to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('odzala')

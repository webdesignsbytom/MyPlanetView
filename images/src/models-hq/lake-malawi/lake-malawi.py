# Lake Malawi in the high-quality look (hq.py, parts.py), laid out in metres: a bay of the lake's clear
# water at Cape Maclear, the water a body you look down into, tinted by its depth from pale turquoise
# over the sand to a deep blue out in the bay, the sand bed rippled and netted with sunlight, the cut
# at the tile's edge a band of the lake's blue. On the right a granite shore: rounded whalebacks and
# boulders heaped on the land and spilling into the water, an islet of boulders in the bay and a reef
# of drowned boulders furred with algae, shoals of bright cichlids (blue, yellow, orange) over the reef
# seen through the shallows. Foam where the water laps the beach and the rocks. On the left the
# fishing village's sandy beach: dugout canoes drawn up on the sand, racks of little fish drying in
# the sun, round thatched huts and a long one on the bank behind, two baobabs and a mango tree. A
# fisherman standing in his dugout out in the bay and two more paddling, villagers on the beach, two
# wading, two visitors on the rocks, a fish eagle on a dead tree over the granite, all at real size
# but the fish and the eagle, drawn larger so they read. The bay is drawn smaller and shallower than
# it is.
# Run: blender -b --factory-startup -P lake-malawi.py -- lake-malawi-1024.png 1024 lake-malawi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF
from parts import *
import numpy as np
from mathutils import noise

setup(base=False)
rng = random.Random(14033)
PL = Plan(0.045, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: height and region grids in metres
STEP = 0.1
AXIS = np.arange(-35.0, 35.0 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]
LEVEL = 4.0                                       # the lake's surface; its bed stays above the wood


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smax(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.maximum(a, b) + h * h * k / 4.0


def shore_y(x):
    """The waterline round the bay: y of the shore at x."""
    return 13.0 - 0.02 * (x + 4.0) ** 2 + 1.2 * np.sin(x / 4.5)


def inland(x, y):
    """Metres in from the waterline (negative out in the water)."""
    slope = -0.04 * (x + 4.0) + 1.2 / 4.5 * np.cos(x / 4.5)
    return (y - shore_y(x)) / np.sqrt(1.0 + slope ** 2)


U = inland(GX, GY)
ROCKS = sstep(3.0, 12.0, GX + 0.6 * np.sin(GY / 3.0))     # 0 on the sandy side, 1 on the granite side
LAND = LEVEL + (0.07 + 0.18 * ROCKS) * U + (1.6 - 0.6 * ROCKS) * sstep(9.0, 20.0, U)
BED = LEVEL - 5.0 * (1.0 - np.exp((0.2 + 0.15 * ROCKS) * np.minimum(U, 0.0) / 5.0))
GROUND = np.where(U > 0.0, LAND, BED) + 0.08 * np.sin(GX / 1.9 + GY / 2.7) * sstep(12.0, 16.0, U)

# granite whalebacks: on the headland, and one drowned in the bay as the reef's floor
DOMES = [(22.0, 13.0, 9.0, 7.0, 9.5), (29.0, 1.0, 6.0, 7.5, 7.5), (13.0, 21.0, 7.0, 5.0, 7.8), (30.0, 15.0, 5.5, 6.0, 8.5),
         (20.0, -3.0, 5.0, 4.0, 4.6), (9.0, -9.0, 6.0, 4.5, 2.6), (16.0, -16.0, 4.0, 3.5, 2.2)]
DOME = np.full(GX.shape, -2.0)
for cx, cy, rx, ry, top in DOMES:
    q = np.hypot((GX - cx) / rx, (GY - cy) / ry) * (1.0 + 0.06 * np.sin(np.arctan2(GY - cy, GX - cx) * 3.0 + cx))
    DOME = np.maximum(DOME, -2.0 + (top + 2.0) * np.sqrt(np.clip(1.0 - q * q, 0.0, 1.0)))
GRANITE = DOME > GROUND + 0.05
HEIGHT = smax(GROUND, DOME, 0.8)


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

    def noise(self, metres, detail=4.0):
        tex = self.n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        tex.inputs['Detail'].default_value = detail
        self.l.new(self.obj, tex.inputs['Vector'])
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
    """The beach and the lake's bed: dry pale sand, darker where wet at the waterline (`wet`); under the
    water rippled and netted with light focused by the waves, the net fading with depth (`deepness`)."""
    mat = material('mwSand', '#ecdcb4', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.noise(1.5, detail=3.0), [(0.3, '#e6d3a8'), (0.7, '#f0e2bf')])
    col = k.mix(k.span(k.noise(0.12, detail=2.0), 0.62, 0.72, 0.0, 0.4), col, '#a8957a')
    col = k.mix(k.span(k.attr('wet'), 0.0, 1.0, 0.0, 0.75), col, '#c8b386')
    ripples = k.n.new('ShaderNodeTexWave')
    ripples.bands_direction = 'Y'
    ripples.inputs['Scale'].default_value = 2.0 * math.pi / (20.0 * 0.7 * S)
    ripples.inputs['Distortion'].default_value = 4.0
    ripples.inputs['Detail'].default_value = 2.0
    k.l.new(k.obj, ripples.inputs['Vector'])
    under = k.span(k.attr('deepness'), 0.0, 0.04)
    col = k.mix(k.times(k.span(ripples.outputs['Fac'], 0.6, 1.0, 0.0, 0.3), under), col, '#cdb98c')
    net = k.n.new('ShaderNodeTexVoronoi')
    net.feature = 'DISTANCE_TO_EDGE'
    net.inputs['Scale'].default_value = 1.0 / (0.9 * S)
    k.l.new(k.obj, net.inputs['Vector'])
    light = k.times(k.span(net.outputs['Distance'], 0.0, 0.08, 1.0, 0.0), k.times(under, k.span(k.attr('deepness'), 0.1, 0.7, 0.6, 0.0)))
    col = k.mix(light, col, '#fff8e2')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.25, detail=4.0), 0.25)
    return mat


def granite():
    """Weathered granite by its height (the object's own z): grey, each boulder its own shade (`tone`),
    coarse-grained with dark mica and white quartz, streaked dark down its sides where rain runs,
    grey-green lichen in patches; a dark wet band at the waterline; furred olive with algae under the
    water."""
    mat = material('mwGranite', '#93897e', 0.75)
    k = Nodes(mat)
    col = k.ramp(k.noise(2.0, detail=3.0), [(0.25, '#7e756b'), (0.5, '#93897e'), (0.75, '#a3978a')])
    col = k.mix(k.span(k.attr('tone'), 0.0, 1.0, 0.0, 0.45), col, '#6f665c')
    col = k.mix(k.span(k.attr('tone'), 0.0, -1.0, 0.0, 0.35), col, '#a8988a')
    col = k.mix(k.span(k.noise(0.22, detail=2.0), 0.6, 0.68, 0.0, 0.5), col, '#5f584f')
    col = k.mix(k.span(k.noise(0.18, detail=2.0), 0.32, 0.38, 0.45, 0.0), col, '#d9d3c8')
    stretch = k.n.new('ShaderNodeMapping')       # rain streaks: noise drawn out up and down
    stretch.inputs['Scale'].default_value = (1.0, 1.0, 0.25)
    k.l.new(k.obj, stretch.inputs['Vector'])
    streaks = k.n.new('ShaderNodeTexNoise')
    streaks.inputs['Scale'].default_value = 1.0 / (0.7 * S)
    streaks.inputs['Detail'].default_value = 3.0
    k.l.new(stretch.outputs[0], streaks.inputs['Vector'])
    col = k.mix(k.span(streaks.outputs['Fac'], 0.58, 0.7, 0.0, 0.45), col, '#5a534b')
    col = k.mix(k.span(k.noise(1.2, detail=4.0), 0.56, 0.62, 0.0, 0.6), col, '#a9ad95')
    col = k.mix(k.span(k.noise(3.0, detail=2.0), 0.58, 0.68, 0.0, 0.5), col, '#6c645b')
    col = k.mix(k.height(LEVEL + 0.7, LEVEL + 0.15), col, '#7f7569')
    col = k.mix(k.span(k.height(LEVEL + 0.05, LEVEL - 0.3), 0.0, 1.0, 0.0, 0.45), col, '#bdb27c')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.45, detail=6.0), 0.55)
    return mat


def grass():
    """The bank behind the beach and the soil among the rocks: dry-season grass, greener in patches,
    sand showing through."""
    mat = material('mwGrass', '#a3a45a', 0.95)
    k = Nodes(mat)
    col = k.ramp(k.noise(2.5, detail=4.0), [(0.3, '#8f9a4c'), (0.7, '#adaa60')])
    col = k.mix(k.span(k.noise(4.0, detail=3.0), 0.55, 0.65, 0.0, 0.7), col, '#d9c79c')
    col = k.mix(k.span(k.noise(0.4, detail=3.0), 0.6, 0.7, 0.0, 0.4), col, '#6f7e3c')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.2, detail=4.0), 0.4)
    return mat


GRANITE_MAT = granite()


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if GRANITE[j, i]:
        return 1
    if U[j, i] > 9.0 + 6.0 * (1.0 - ROCKS[j, i]) or ROCKS[j, i] > 0.6 and U[j, i] > 1.2:
        return 2
    return 0


def water_cut():
    """The water's cut at the tile's edge: the lake's blue, deepening downward."""
    mat = material('mwWaterCut', '#2a9cc0', 0.2)
    k = Nodes(mat)
    k.l.new(k.ramp(k.height(-1.5, LEVEL), [(0.0, '#145f8f'), (0.7, '#1f8fb8'), (1.0, '#3db5c9')]), k.bsdf.inputs['Base Color'])
    return mat


WATER_CUT = water_cut()


def side(z, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if GRANITE[j, i] and z > (DOME[j, i] - 3.0) * S:
        return 4
    if HEIGHT[j, i] < LEVEL:                      # under the lake: its blue carried down over the bed's rounded edge
        return 6 if z > (HEIGHT[j, i] - 0.3) * S else 3
    return 5 if z > (HEIGHT[j, i] - 0.7) * S else 3


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [sand(), GRANITE_MAT, grass(), material('mwEarthCut', '#7a5c40', 0.9, vary='#654a34'),
                                                              material('mwGraniteCut', '#a39789', 0.85, vary='#8c8177'), material('mwSandCut', '#d9c69b', 0.9, vary='#c7b388'),
                                                              WATER_CUT],
                   pick, rings=380, segs=1200, side=side)
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
PX, PY = co[0::3] / S + PL.ox, co[1::3] / S + PL.oy
GV = sample(HEIGHT, PX, PY)
UV_ = sample(U, PX, PY)
for name, values in (('deepness', np.clip((LEVEL - GV) / 5.0, 0.0, 1.0)),
                     ('wet', np.clip(1.0 - np.abs(UV_ - 0.6) / 1.4, 0.0, 1.0))):
    land.data.attributes.new(name, 'FLOAT', 'POINT')
    land.data.attributes[name].data.foreach_set('value', values)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ granite boulders: heaped on the headland, along the shore, the islet, the reef
stones = []                                       # (x, y, z of the middle, radius across, height half, yaw)


KEEP_CLEAR = [(19.0, 6.5, 2.0), (22.0, 11.0, 2.0), (23.5, 10.0, 1.6)]     # the eagle's tree and the visitors' spots


def place(x, y, r, squat, sink):
    """A boulder at (x, y) if it clears the others and the tile's edge."""
    if PL.r(x, y) > PL.reach - r - 0.6:
        return False
    if any(math.hypot(x - p, y - q) < 0.8 * (r + s) for p, q, _, s, _, _ in stones) or any(math.hypot(x - p, y - q) < r + c for p, q, c in KEEP_CLEAR):
        return False
    h = r * squat
    stones.append((x, y, ground(x, y) + h * (1.0 - sink), r, h, rng.uniform(0.0, math.pi)))
    return True


for _ in range(4000):                             # the headland's heap
    x, y = rng.uniform(8.0, 34.0), rng.uniform(-6.0, 32.0)
    if U[at(x, y)] > 1.0 and ROCKS[at(x, y)] > 0.7 and (not GRANITE[at(x, y)] or rng.random() < 0.15) and len(stones) < 26:
        place(x, y, rng.uniform(1.4, 3.6), rng.uniform(0.6, 0.85), 0.35)
for _ in range(4000):                             # along the rocky waterline, in and out of the water
    x, y = rng.uniform(4.0, 34.0), rng.uniform(-14.0, 24.0)
    u = U[at(x, y)]
    if -4.0 < u < 1.5 and ROCKS[at(x, y)] > 0.5 and len(stones) < 52:
        place(x, y, rng.uniform(1.0, 2.6), rng.uniform(0.6, 0.9), 0.3)
for x, y, r in ((15.0, -15.0, 3.4), (18.5, -13.0, 2.6), (12.0, -17.5, 2.4), (16.5, -18.5, 2.0), (19.5, -16.5, 1.6), (13.5, -12.5, 1.4)):
    place(x, y, r, 0.85, 0.2)                     # the islet
for _ in range(6000):                             # the drowned reef
    x, y = rng.uniform(-4.0, 26.0), rng.uniform(-26.0, 4.0)
    if U[at(x, y)] < -2.0 and len(stones) < 86:
        r = rng.uniform(0.8, 2.0)
        if ground(x, y) + 1.6 * r < LEVEL - 0.5:
            place(x, y, r, rng.uniform(0.75, 0.95), 0.3)
for x, y, r in ((-2.0, 14.5, 1.3), (1.5, 13.0, 1.0), (-30.0, 8.0, 1.6), (-27.5, 10.5, 1.1)):
    place(x, y, r, 0.7, 0.35)                     # a few on the beach

TMPL = bmesh.new()
bmesh.ops.create_icosphere(TMPL, subdivisions=3, radius=1.0)
TV = [v.co.copy() for v in TMPL.verts]
TF = [[v.index for v in f.verts] for f in TMPL.faces]
TMPL.free()
sv, sf = [], []
for n, (x, y, z, r, h, yaw) in enumerate(stones):
    base = len(sv)
    ca, sa = math.cos(yaw), math.sin(yaw)
    joints = [(Vector((rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0), rng.uniform(-0.2, 0.6))).normalized(), rng.uniform(0.6, 0.8)) for _ in range(2)]
    for v in TV:
        lump = 1.0 + 0.22 * noise.noise(v * 1.2 + Vector((n * 3.1, n * 1.7, 0.0))) + 0.06 * noise.noise(v * 3.5 + Vector((0.0, n * 2.3, 1.0)))
        u = v * lump
        for nrm, cut in joints:                   # split along joints: a face or two worn flat
            out = u.dot(nrm) - cut
            if out > 0.0:
                u = u - nrm * 0.8 * out
        lx, ly, lz = u.x * r * 1.1, u.y * r * 0.9, u.z * h
        if lz < -0.6 * h:
            lz = -0.6 * h + 0.3 * (lz + 0.6 * h)  # flattened underneath, where it sits
        sv.append(tuple(PL.p(x + lx * ca - ly * sa, y + lx * sa + ly * ca, z + lz)))
    sf += [[base + i for i in f] for f in TF]
mesh = bpy.data.meshes.new('mwBoulders')
mesh.from_pydata(sv, [], sf)
mesh.polygons.foreach_set('use_smooth', [True] * len(mesh.polygons))
mesh.materials.append(GRANITE_MAT)
mesh.attributes.new('tone', 'FLOAT', 'POINT')
mesh.attributes['tone'].data.foreach_set('value', np.repeat([rng.uniform(-1.0, 1.0) for _ in stones], len(TV)))
bpy.context.collection.objects.link(bpy.data.objects.new('mwBoulders', mesh))
TOPS = HEIGHT.copy()                              # the ground with the boulders on it, for the foam round them
for x, y, z, r, h, _ in stones:
    j, i = at(x, y)
    n = int(1.2 * r / STEP) + 1
    sl = (slice(max(0, j - n), j + n + 1), slice(max(0, i - n), i + n + 1))
    q = np.hypot((GX[sl] - x) / (1.1 * r), (GY[sl] - y) / (1.1 * r))
    TOPS[sl] = np.maximum(TOPS[sl], np.where(q < 1.0, z + h * np.sqrt(np.clip(1.0 - q * q, 0.0, 1.0)) - 0.05, -9.0))

# ------------------------------------------------------------------ the lake: a body of clear water you look down into
def lake():
    """Clear water: the surface lets the light through, all but a little sky it mirrors (more at a slant)
    and the lacy foam where it laps the shore (`shoal`); inside, the water soaks up red first, then
    green, so the bed shows pale turquoise in the shallows and deep blue out in the bay."""
    mat = bpy.data.materials.new('mwLake')
    mat.use_nodes = True
    k = Nodes(mat)
    k.bsdf.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    k.bsdf.inputs['Roughness'].default_value = 0.06
    k.bsdf.inputs['IOR'].default_value = 1.33
    ripple = k.n.new('ShaderNodeBump')
    ripple.inputs['Strength'].default_value = 0.08
    ripple.inputs['Distance'].default_value = 0.002
    k.l.new(k.noise(1.6, detail=3.0), ripple.inputs['Height'])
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
    foam.inputs['Color'].default_value = lin('#f4f6f4')
    lacy = k.n.new('ShaderNodeMixShader')
    k.l.new(k.times(k.attr('shoal'), k.span(k.noise(0.35, detail=4.0), 0.42, 0.55)), lacy.inputs[0])
    k.l.new(surface.outputs[0], lacy.inputs[1])
    k.l.new(foam.outputs[0], lacy.inputs[2])
    shadow = k.n.new('ShaderNodeMixShader')      # sunlight passes the surface whole, so the bed is lit
    k.l.new(k.n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], shadow.inputs[0])
    k.l.new(lacy.outputs[0], shadow.inputs[1])
    k.l.new(k.n.new('ShaderNodeBsdfTransparent').outputs[0], shadow.inputs[2])
    out = k.n['Material Output']
    k.l.new(shadow.outputs[0], out.inputs['Surface'])
    soak = np.array([0.25, 0.075, 0.02]) / S       # what a metre of water soaks up, red, green, blue
    tint = k.n.new('ShaderNodeVolumeAbsorption')
    tint.inputs['Density'].default_value = float(soak.max())
    tint.inputs['Color'].default_value = (*(1.0 - soak / soak.max()), 1.0)
    k.l.new(tint.outputs[0], out.inputs['Volume'])
    return mat


RINGS, SEGS = 240, 960
RW = PLINTH_R * 0.997 - 0.0002                   # just inside the base's edge
ang = 2.0 * math.pi * np.arange(SEGS) / SEGS
rad = RW * np.arange(1, RINGS + 1) / RINGS
WXY = np.stack([np.outer(rad, np.cos(ang)).ravel(), np.outer(rad, np.sin(ang)).ravel()], axis=1)
top_z, foot_z = G + LEVEL * S, G - TURF + 0.002
wv = [(0.0, 0.0, top_z)] + [(float(x), float(y), top_z) for x, y in WXY] + [(float(RW * math.cos(a)), float(RW * math.sin(a)), foot_z) for a in ang]
wf = [(0, 1 + k, 1 + (k + 1) % SEGS) for k in range(SEGS)]
for i in range(RINGS - 1):
    a0, b0 = 1 + i * SEGS, 1 + (i + 1) * SEGS
    wf += [(a0 + k, b0 + k, b0 + (k + 1) % SEGS, a0 + (k + 1) % SEGS) for k in range(SEGS)]
outer, foot = 1 + (RINGS - 1) * SEGS, 1 + RINGS * SEGS
cut_from = len(wf)
wf += [(outer + k, foot + k, foot + (k + 1) % SEGS, outer + (k + 1) % SEGS) for k in range(SEGS)]
wf.append(tuple(foot + k for k in range(SEGS))[::-1])
wmesh = bpy.data.meshes.new('mwLake')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(lake())
wmesh.materials.append(WATER_CUT)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + [1] * (len(wf) - cut_from))
wmesh.polygons.foreach_set('use_smooth', [False] * len(wf))
WX_, WY_ = np.array([v[0] for v in wv]) / S + PL.ox, np.array([v[1] for v in wv]) / S + PL.oy
shallow = LEVEL - sample(TOPS, WX_, WY_)
wmesh.attributes.new('shoal', 'FLOAT', 'POINT')
wmesh.attributes['shoal'].data.foreach_set('value', np.clip(1.0 - shallow / 0.35, 0.0, 1.0) * (shallow > -0.3))
bpy.context.collection.objects.link(bpy.data.objects.new('mwLake', wmesh))

# ------------------------------------------------------------------ cichlids over the reef, drawn larger than life so they read
FISH_COLOURS = [material(f'mwCichlid{n}', c, 0.4) for n, c in enumerate(('#2f6bff', '#ffd21a', '#ff8a1f', '#56c8ff'))]
for mat_ in FISH_COLOURS:
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.6
FISH_RINGS = [(-0.5, 0.0, 0.0), (-0.36, 0.08, 0.035), (-0.12, 0.15, 0.06), (0.12, 0.15, 0.06), (0.34, 0.1, 0.045), (0.5, 0.0, 0.0)]
schools = [bmesh.new() for _ in FISH_COLOURS]


def fish(bm, x, y, z, yaw, length):
    """A cichlid: a deep spindle of a body and a forked tail, `length` metres long, heading `yaw`."""
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(length * S, 4)
    rings = []
    for fx, hh, hw in FISH_RINGS:
        if hh == 0.0:
            rings.append([bm.verts.new(m @ Vector((fx, 0.0, 0.0)))])
        else:
            rings.append([bm.verts.new(m @ Vector((fx, hw * math.cos(2 * math.pi * k / 6), hh * math.sin(2 * math.pi * k / 6)))) for k in range(6)])
    for a, b in zip(rings, rings[1:]):
        for k in range(6):
            if len(a) == 1:
                bm.faces.new((a[0], b[k], b[(k + 1) % 6]))
            elif len(b) == 1:
                bm.faces.new((a[k], b[0], a[(k + 1) % 6]))
            else:
                bm.faces.new((a[k], b[k], b[(k + 1) % 6], a[(k + 1) % 6]))
    bm.faces.new([bm.verts.new(m @ Vector(v)) for v in ((-0.44, 0.0, 0.0), (-0.7, 0.0, 0.16), (-0.6, 0.0, 0.0), (-0.7, 0.0, -0.16))])


def clear_of_stones(x, y, z):
    return all(math.hypot(x - p, y - q) > r + 0.3 or abs(z - c) > h + 0.3 for p, q, c, r, h, _ in stones)


SHOALS = [(8.0, -6.0, 2.2, 0), (14.0, -9.5, 2.0, 1), (11.0, -20.0, 2.2, 2), (3.0, -13.0, 2.4, 3), (20.0, -9.0, 1.8, 0), (21.0, -21.0, 1.8, 1),
          (1.0, -3.0, 2.0, 2), (17.0, -1.5, 1.6, 3), (6.0, -25.0, 2.0, 1), (-6.0, -18.0, 2.2, 0)]
for sx, sy, spread, c in SHOALS:
    heading = rng.uniform(0.0, 2.0 * math.pi)
    count = 0
    for _ in range(300):
        x, y = sx + rng.gauss(0.0, spread), sy + rng.gauss(0.0, 0.7 * spread)
        bed = ground(x, y)
        if PL.r(x, y) > PL.reach - 1.5 or LEVEL - bed < 1.0 or count >= 40:
            continue
        z = rng.uniform(max(bed + 0.5, LEVEL - 1.4), LEVEL - 0.35)
        if clear_of_stones(x, y, z):
            pick_ = c if rng.random() < 0.8 else rng.randrange(len(FISH_COLOURS))
            fish(schools[pick_], x, y, z, heading + rng.gauss(0.0, 0.35), rng.uniform(0.7, 0.9))
            count += 1
for mat_, bm in zip(FISH_COLOURS, schools):
    finish(f'{mat_.name}s', bm, mat_, bevel=0.0, segments=1)

# ------------------------------------------------------------------ dugouts: drawn up on the beach and out in the bay
DUGOUT = material('mwDugout', '#4e3524', 0.8, vary='#3f2a1c', vary_scale=90.0, bump=0.3)
HOLLOW = material('mwDugoutHollow', '#7a5638', 0.9)


def dugout(name, x, y, yaw, z):
    """A canoe hollowed from one log, 5.5 m long, narrow, its ends pointed and rising."""
    bm = bmesh.new()
    rings = []
    for n in range(15):
        u = -1.0 + 2.0 * n / 14
        w = max(0.03, 0.34 * (1.0 - abs(u) ** 2.6) ** 0.6)
        top = 0.42 + 0.1 * u ** 6
        rings.append([bm.verts.new((2.75 * u, sx * w, top - dd * 0.42)) for sx, dd in ((-1.0, 0.0), (-0.85, 0.65), (0.0, 1.0), (0.85, 0.65), (1.0, 0.0))])
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
        f = bm.faces.new((a[4], a[0], b[0], b[4]))
        f.material_index = 1
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    bmesh.ops.transform(bm, matrix=Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(S, 4), verts=bm.verts)
    ob = finish(name, bm, DUGOUT, bevel=0.0, segments=1)
    ob.data.materials.append(HOLLOW)


BEACHED = [(-21.0, 10.0, 1.2), (-17.0, 12.5, 1.45), (-11.5, 13.8, 1.65), (-3.0, 14.8, 1.5)]
for n, (x, y, yaw) in enumerate(BEACHED):
    dugout(f'mwBeached{n}', x, y, yaw, ground(x, y) - 0.12)
AFLOAT = [(-4.0, -8.0, 0.3), (-14.0, -14.0, 2.4), (2.0, -22.0, -0.6)]
for n, (x, y, yaw) in enumerate(AFLOAT):
    dugout(f'mwDugout{n}', x, y, yaw, LEVEL - 0.2)

# ------------------------------------------------------------------ the beach: fish drying on racks, the huts, the trees
RACKS = [(-15.0, 15.5, 5.0, 1.6), (-8.0, 16.5, 4.5, 1.5)]
for x, y, w, d in RACKS:
    z = ground(x, y)
    for px in (x - w / 2 + 0.2, x, x + w / 2 - 0.2):
        for py in (y - d / 2 + 0.15, y + d / 2 - 0.15):
            K.box('pole', px - 0.06, py - 0.06, px + 0.06, py + 0.06, z - 0.3, z + 0.95)
    K.box('rack', x - w / 2, y - d / 2, x + w / 2, y + d / 2, z + 0.9, z + 1.0)


def round_hut(x, y, r, wall_h):
    z = ground(x, y) - 0.15
    lathe('mwHutWall', K_MATS['mud'], [(r * S, 0.0), (r * S, (wall_h + 0.15) * S), (0.0, (wall_h + 0.15) * S)], PL.p(x, y, z), segs=24)
    lathe('mwHutRoof', K_MATS['thatch'], [(0.0, (wall_h - 0.1) * S), ((r + 0.9) * S, (wall_h - 0.25) * S), ((r + 0.95) * S, (wall_h + 0.1) * S),
                                          ((r * 0.35) * S, (wall_h + 2.1) * S), (0.0, (wall_h + 2.6) * S)], PL.p(x, y, z), segs=24)
    a = math.atan2(-5.0 - y, -x)                  # the door faces the lake
    K.turned_box('door', x + r * math.cos(a), y + r * math.sin(a), 0.3, 0.9, z + 0.15, z + 1.85, a)


K_MATS = {'mud': material('mwMud', '#b98e60', 0.9, vary='#a77c50', vary_scale=30.0, bump=0.4),
          'thatch': material('mwThatch', '#ad8a52', 0.95, vary='#8e6e3e', vary_scale=60.0, bump=0.8),
          'door': material('mwDoor', '#3a2a20', 0.9), 'pole': material('mwPole', '#6e5438', 0.9),
          'rack': material('mwRack', '#b49868', 0.9)}
th = Nodes(K_MATS['thatch'])                      # thatch laid in courses
courses = th.n.new('ShaderNodeTexWave')
courses.bands_direction = 'Z'
courses.inputs['Scale'].default_value = 2.0 * math.pi / (20.0 * 0.45 * S)
courses.inputs['Distortion'].default_value = 2.0
th.l.new(th.obj, courses.inputs['Vector'])
th.l.new(th.mix(th.span(courses.outputs['Fac'], 0.55, 1.0, 0.0, 0.45), th.ramp(th.noise(0.5), [(0.3, '#a6834c'), (0.7, '#b8955c')]), '#7c5f34'),
         th.bsdf.inputs['Base Color'])
rk = Nodes(K_MATS['rack'])                        # the racks' mats silver with little fish
rk.l.new(rk.mix(rk.span(rk.noise(0.04, detail=2.0), 0.45, 0.52), rk.ramp(rk.noise(0.3), [(0.3, '#a88c5e'), (0.7, '#bfa475')]), '#dfe4e6'),
         rk.bsdf.inputs['Base Color'])
for x, y, r in ((-24.0, 13.5, 2.0), (-18.0, 19.0, 2.2), (-11.5, 21.0, 1.9)):
    round_hut(x, y, r, 2.0)
hx, hy, hz = -4.5, 22.5, ground(-4.5, 22.5) - 0.15
K.box('mud', hx - 3.0, hy - 1.8, hx + 3.0, hy + 1.8, hz, hz + 2.3)
K.hip('thatch', hx - 3.0, hy - 1.8, hx + 3.0, hy + 1.8, hz + 2.1, 2.2, over=0.8)
K.box('door', hx - 0.5, hy - 1.88, hx + 0.5, hy - 1.75, hz + 0.1, hz + 1.9)
K.build(K_MATS, name='mw')

BARK = material('mwBark', '#968a7e', 0.9, vary='#827669', vary_scale=40.0, bump=0.5)
LEAVES = material('mwLeaves', '#5f7f3a', 0.85, vary='#4e6e30', vary_scale=20.0, bump=0.3)
MANGO = material('mwMango', '#3d6b33', 0.85, vary='#335c2b', vary_scale=20.0, bump=0.3)
crowns, mangoes = [], []
wood = bmesh.new()


def limb(bm, a, b, r0, r1):
    """A tapering branch from a to b (plan metres)."""
    d = Vector(b) - Vector(a)
    m = Matrix.Translation(PL.p(*((Vector(a) + Vector(b)) / 2))) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=r0 * S, radius2=r1 * S, depth=d.length * S, matrix=m)


def baobab(x, y, h, girth):
    """A bottle of a trunk and a few thick limbs, each ending in a round clump of leaves."""
    z = ground(x, y) - 0.3
    lathe('mwBaobab', BARK, [((girth * f) * S, (h * t) * S) for t, f in ((0.0, 1.05), (0.06, 1.15), (0.3, 1.0), (0.55, 0.85), (0.75, 0.62), (0.88, 0.42), (0.9, 0.0))],
          PL.p(x, y, z), segs=20, smooth=True)
    for n in range(7):
        a = 2.0 * math.pi * n / 7 + rng.uniform(-0.3, 0.3)
        reach, lift = rng.uniform(0.32, 0.45) * h, rng.uniform(0.15, 0.3) * h
        reach = min(reach, PL.reach - 2.8 - PL.r(x + reach * math.cos(a), y + reach * math.sin(a)) + reach)   # kept inside the tile
        start = (x + 0.3 * girth * math.cos(a), y + 0.3 * girth * math.sin(a), z + 0.86 * h)
        tip = (x + reach * math.cos(a), y + reach * math.sin(a), z + 0.86 * h + lift)
        limb(wood, start, tip, 0.32 * girth, 0.1 * girth)
        for _ in range(3):
            crowns.append((PL.p(tip[0] + rng.uniform(-1.0, 1.0), tip[1] + rng.uniform(-1.0, 1.0), tip[2] + rng.uniform(0.2, 1.2)), rng.uniform(1.2, 1.8) * S, 0.8))


baobab(2.0, 25.0, 11.0, 1.9)
baobab(-27.0, 5.0, 8.5, 1.5)
for x, y, h in ((-12.5, 24.5, 7.5),):     # mango trees, dense and dark
    z = ground(x, y)
    limb(wood, (x, y, z - 0.3), (x, y, z + 0.45 * h), 0.35, 0.25)
    for _ in range(9):
        mangoes.append((PL.p(x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6), z + h * rng.uniform(0.55, 0.85)), rng.uniform(1.8, 2.4) * S, 0.85))
finish('mwWood', wood, BARK, bevel=0.0, segments=1)
blob_cloud('mwCrowns', LEAVES, crowns, subdivisions=2)
blob_cloud('mwMangoes', MANGO, mangoes, subdivisions=2)

# ------------------------------------------------------------------ the fish eagle on a dead tree over the granite
SNAG = material('mwSnag', '#8c847a', 0.85, vary='#79726a', vary_scale=60.0, bump=0.4)
snag = bmesh.new()
ex, ey = 19.0, 6.5
ez = ground(ex, ey)
limb(snag, (ex, ey, ez - 0.3), (ex + 0.3, ey, ez + 6.5), 0.42, 0.18)
for a, length, z0 in ((0.4, 3.0, 3.4), (2.6, 2.6, 4.3), (4.4, 2.2, 5.0), (1.5, 1.8, 5.6), (5.6, 1.6, 2.6)):
    bx, by, bz = ex + 0.2 + length * math.cos(a), ey + length * math.sin(a), ez + z0 + 1.3
    limb(snag, (ex + 0.2, ey, ez + z0), (bx, by, bz), 0.16, 0.06)
    limb(snag, (bx, by, bz), (bx + 0.8 * math.cos(a + 0.6), by + 0.8 * math.sin(a + 0.6), bz + 0.7), 0.06, 0.03)
finish('mwSnag', snag, SNAG, bevel=0.0, segments=1)
EAGLE = {'body': material('mwEagleBody', '#4a2e1e', 0.7), 'chest': material('mwEagleChest', '#7a3e22', 0.7),
         'white': material('mwEagleWhite', '#f2efe8', 0.6), 'beak': material('mwEagleBeak', '#e8b830', 0.5)}
perch = ez + 6.5                                  # perched on the top, facing the bay: drawn half as big again so it reads
blob_cloud('mwEagleBody', EAGLE['body'], [(PL.p(ex + 0.3 + dx, ey + 0.08, perch + 0.6), 0.26 * S, 2.2) for dx in (-0.22, 0.22)]
           + [(PL.p(ex + 0.3, ey + 0.25, perch + 0.15), 0.16 * S, 2.0)])
blob_cloud('mwEagleChest', EAGLE['chest'], [(PL.p(ex + 0.3, ey - 0.08, perch + 0.55), 0.3 * S, 1.6)])
blob_cloud('mwEagleWhite', EAGLE['white'], [(PL.p(ex + 0.3, ey - 0.12, perch + 1.35), 0.27 * S, 1.1), (PL.p(ex + 0.3, ey - 0.16, perch + 0.98), 0.3 * S, 1.0)])
cylinder('mwEagleBeak', EAGLE['beak'], 0.08 * S, 0.24 * S, (0, 0, 0), segs=8, r2=0.01 * S,
         matrix=Matrix.Translation(PL.p(ex + 0.3, ey - 0.36, perch + 1.35)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))

# ------------------------------------------------------------------ people: villagers on the beach, two wading, fishermen, visitors on the rocks
people = [(-19.0, 12.0), (-14.0, 13.5), (-13.5, 17.0), (-9.5, 15.0), (-6.0, 18.0), (-22.5, 11.5), (-16.0, 18.5), (-1.0, 15.5)]
people = [(x, y, ground(x, y)) for x, y in people]
for x, y in ((-9.0, 8.5), (-10.5, 9.2)):          # wading in the shallows
    people.append((x, y, ground(x, y)))
for x, y in ((22.0, 11.0), (23.5, 10.0)):          # visitors on the granite
    people.append((x, y, ground(x, y)))
x, y, yaw = AFLOAT[0]
people.append((x + 0.5 * math.cos(yaw), y + 0.5 * math.sin(yaw), LEVEL - 0.2))   # the fisherman, standing
for x, y, yaw in AFLOAT[1:]:
    for s in (-1.0, 1.0):
        people.append((x + s * 1.0 * math.cos(yaw), y + s * 1.0 * math.sin(yaw), LEVEL - 0.15))
K.people(people, PL.people_scale(1.0), seed=14033)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the bay turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('lake-malawi')

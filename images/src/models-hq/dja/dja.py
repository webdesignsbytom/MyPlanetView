# The Dja Faunal Reserve in the high-quality look (hq.py, parts.py), laid out in metres: Cameroon's
# lowland rainforest where the Dja river loops through it. The river, tea-brown and slow, swings in a
# great bend towards the viewer; inside the bend a sandbank at the forest's edge, and on it a family of
# western lowland gorillas, the silverback sitting with the grey saddle across his back, a female
# knuckle-walking, a young one, another female resting; a chimpanzee by a fallen log at the end of the
# sand. Behind them the forest wall, nothing like a uniform carpet: canopy trees of every height and
# green, some bronze with new leaves, giants standing out above them with spreading crowns, the nearest
# on great plank buttress roots; raffia palms leaning over the water, the understory thick at the edge.
# On the near bank a clearing, a path down to the water, where a Baka family stands by their mongulu,
# a dome hut shingled with big leaves; grass tussocks and thickets of shrub about it. On the river a
# dugout pirogue with researchers, one standing to pole it. The forest is drawn at a fraction of its
# height, the trees 5 to 15 m; the gorillas and the chimpanzee near twice as large as life so they
# read; the people at real size.
# Run: blender -b --factory-startup -P dja.py -- dja-1024.png 1024 dja.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(843147)
PL = Plan(0.05, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: height and region grids in metres
STEP = 0.1
AXIS = np.arange(-30.5, 30.5 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]
LEVEL = 0.0                                       # the river; the forest floor stands a little above it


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
    """The grid cell nearest a plan point."""
    return (min(len(AXIS) - 1, max(0, int(round((Y - AXIS[0]) / STEP)))), min(len(AXIS) - 1, max(0, int(round((X - AXIS[0]) / STEP)))))


def sample(grid, X, Y):
    """Bilinear lookup of a grid at plan points (arrays or numbers)."""
    fx = np.clip((np.asarray(X) - AXIS[0]) / STEP, 0.0, len(AXIS) - 1.001)
    fy = np.clip((np.asarray(Y) - AXIS[0]) / STEP, 0.0, len(AXIS) - 1.001)
    i, j = fx.astype(int), fy.astype(int)
    a, b = fx - i, fy - j
    return grid[j, i] * (1 - a) * (1 - b) + grid[j, i + 1] * a * (1 - b) + grid[j + 1, i] * (1 - a) * b + grid[j + 1, i + 1] * a * b


RIVER_PTS = np.array([(-36.0, 0.5), (-26.0, -2.0), (-16.0, -9.0), (-6.0, -14.5), (4.0, -14.5), (14.0, -9.5), (23.0, -3.5), (36.0, -1.0)])
RX_ = np.linspace(-36.0, 36.0, 721)
RY_ = np.interp(RX_, RIVER_PTS[:, 0], RIVER_PTS[:, 1])
for _ in range(60):                               # smoothed into an easy bend
    RY_[1:-1] = 0.25 * RY_[:-2] + 0.5 * RY_[1:-1] + 0.25 * RY_[2:]


def river_y(x):
    """Where the river's middle runs at `x`."""
    return np.interp(x, RX_, RY_)


SLOPE_ = np.gradient(RY_, RX_)
OFF = (GY - river_y(GX)) / np.sqrt(1.0 + np.interp(GX, RX_, SLOPE_) ** 2)   # metres from the river's middle, inside the bend positive
RD = np.abs(OFF)


def half(x):
    """Half the river's width at `x`."""
    return 3.8 + 0.5 * np.sin(x / 6.0 + 1.0)


def off_river(x, d):
    """The plan point `d` metres from the river's edge at `x`, inside the bend positive, out over the water negative."""
    w = float(half(x)) + abs(d)
    return x, float(river_y(x)) + math.copysign(w, d) * math.sqrt(1.0 + float(np.interp(x, RX_, SLOPE_)) ** 2)


HALF = half(GX)
BAR = 6.0 * np.exp(-(GX / 9.0) ** 2)              # the sandbank inside the bend, widest at its middle
EDGE = HALF + 1.6 + BAR + 0.9 * (field(1.5, 1) - 0.5) * 2.0    # where the forest starts, inside the bend
FLOOR = LEVEL + 0.9 + 0.4 * (field(4.0, 2) - 0.5)
HEIGHT = np.where(RD < HALF, LEVEL - 1.2 * sstep(0.0, 2.6, HALF - RD), np.minimum(FLOOR, LEVEL + 0.08 + 0.3 * (RD - HALF)))
INSIDE = OFF > 0.0
HEIGHT = np.where(INSIDE & (RD >= HALF) & (RD < EDGE + 1.0), np.minimum(FLOOR, LEVEL + 0.12 + 0.11 * (RD - HALF)), HEIGHT)   # the sand rising gently from the water
SAND = INSIDE & (RD >= HALF - 0.3) & (RD < EDGE) & (BAR > 0.8)
FOREST = INSIDE & (RD > EDGE)
CLX, CLY = 10.0, -21.0                            # the Baka camp's clearing on the near bank, its path down to the water
CLEAR = (np.hypot(GX - CLX, (GY - CLY) / 1.2) < 4.5) & ~INSIDE
PATHM = (np.abs(GX - (CLX - 1.0 - 0.2 * (GY - CLY))) < 0.7) & (GY > CLY) & ~INSIDE & (RD > HALF)
MUDDY = (RD >= HALF - 0.3) & (RD < HALF + 1.0) & ~SAND
WET = HEIGHT < LEVEL
NOISE = field(2.0, 3)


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
    """The sandbank: pale sand, darker and wet down to the water (`wet`)."""
    mat = material('djSand', '#cdb487', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.noise(2.0, detail=2.0), [(0.3, '#c3a97b'), (0.7, '#d6bf93')])
    col = k.mix(k.span(k.attr('wet'), 0.0, 1.0, 0.0, 0.75), col, '#94805c')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.3, detail=3.0), 0.2)
    return mat


def bed():
    """The river's bed: sand in the shallows, dark silt down the channel (`deep`)."""
    mat = material('djBed', '#8a7752', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.attr('deep'), [(0.1, '#9c8760'), (0.5, '#5a4c34'), (1.0, '#3a3024')])
    k.l.new(col, k.bsdf.inputs['Base Color'])
    return mat


def water_cut():
    """The river's cut at the tile's edge: a flat, matte section of its tea brown, darkening downward,
    lit the same whichever way a face turns."""
    mat = material('djWaterCut', '#000000', 1.0)
    k = Nodes(mat)
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.0
    col = k.ramp(k.height(-1.3, LEVEL), [(0.0, '#4a3a26'), (1.0, '#6e5836')])
    k.l.new(col, k.bsdf.inputs['Emission Color'])
    k.bsdf.inputs['Emission Strength'].default_value = 1.0
    return mat


WATER_CUT = water_cut()


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if WET[j, i]:
        return 4
    if SAND[j, i]:
        return 0
    if CLEAR[j, i] or PATHM[j, i]:
        return 3
    if MUDDY[j, i]:
        return 5
    if FOREST[j, i]:
        return 2
    return 1


def side(z, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if HEIGHT[j, i] < LEVEL:                      # under the water: its colour carried down over the bed's edge
        return 8 if z > (HEIGHT[j, i] - 0.4) * S else 6
    return 7 if z > (HEIGHT[j, i] - 0.3) * S else 6


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S,
                   [sand(), material('djBankGrass', '#6e8a38', 0.95, vary='#7c9840', vary_scale=60, bump=0.6, bump_scale=600),
                    material('djLitter', '#5e5536', 0.95, vary='#6a5f3c', vary_scale=60, emission=('#5e5536', 0.15)),
                    material('djEarth', '#8a6f4c', 0.95, vary='#7a6242', vary_scale=60), bed(),
                    material('djMud', '#7c6a4a', 0.9, vary='#6e5d40', vary_scale=60),
                    material('djEarthCut', '#75593e', 0.9, vary='#674e36'), material('djTurfCut', '#5f5a34', 0.9, vary='#555030'), WATER_CUT],
                   pick, rings=380, segs=1300, side=side)
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
PX, PY = co[0::3] / S + PL.ox, co[1::3] / S + PL.oy
GV = sample(HEIGHT, PX, PY)
for name, values in (('wet', np.clip(1.0 - (GV - LEVEL) / 0.35, 0.0, 1.0)), ('deep', np.clip((LEVEL - GV) / 1.1, 0.0, 1.0))):
    land.data.attributes.new(name, 'FLOAT', 'POINT')
    land.data.attributes[name].data.foreach_set('value', values)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the river's water, clear and tea-brown
def river_water():
    """Clear water: the surface lets the light through, all but a little sky it mirrors, with a skin of
    brown; inside it soaks up blue and green, so the shallows show the sand gold and the channel tea-dark."""
    mat = bpy.data.materials.new('djWater')
    mat.use_nodes = True
    k = Nodes(mat)
    k.bsdf.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    k.bsdf.inputs['Roughness'].default_value = 0.08
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.3
    k.bsdf.inputs['IOR'].default_value = 1.33
    ripple = k.n.new('ShaderNodeBump')
    ripple.inputs['Strength'].default_value = 0.05
    ripple.inputs['Distance'].default_value = 0.002
    k.l.new(k.noise(1.0, detail=3.0), ripple.inputs['Height'])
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
    skin.inputs['Base Color'].default_value = lin('#7a6440')
    skin.inputs['Roughness'].default_value = 0.12
    k.l.new(ripple.outputs['Normal'], skin.inputs['Normal'])
    mx = k.n.new('ShaderNodeMixShader')
    mx.inputs[0].default_value = 0.25
    k.l.new(surface.outputs[0], mx.inputs[1])
    k.l.new(skin.outputs[0], mx.inputs[2])
    shadow = k.n.new('ShaderNodeMixShader')      # sunlight passes the clear surface whole, so the bed is lit
    k.l.new(k.n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], shadow.inputs[0])
    k.l.new(mx.outputs[0], shadow.inputs[1])
    k.l.new(k.n.new('ShaderNodeBsdfTransparent').outputs[0], shadow.inputs[2])
    out = k.n['Material Output']
    k.l.new(shadow.outputs[0], out.inputs['Surface'])
    soak = np.array([0.45, 0.8, 1.5]) / S         # what a metre of water soaks up, red, green, blue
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
ring = [(float(RW * math.cos(a)), float(RW * math.sin(a))) for a in ang]
wv = [(0.0, 0.0, WZ)] + [(float(r * math.cos(a)), float(r * math.sin(a)), WZ) for r in rad for a in ang] + [(x, y, WZ) for x, y in ring] + [(x, y, foot_z) for x, y in ring]
wf = [(0, 1 + k, 1 + (k + 1) % SEGS) for k in range(SEGS)]
for i in range(RINGS - 1):
    a0, b0 = 1 + i * SEGS, 1 + (i + 1) * SEGS
    wf += [(a0 + k, b0 + k, b0 + (k + 1) % SEGS, a0 + (k + 1) % SEGS) for k in range(SEGS)]
lip_, foot = 1 + RINGS * SEGS, 1 + (RINGS + 1) * SEGS   # the cut's top edge its own ring: the surface's shading not bent down over it
cut_from = len(wf)
wf += [(lip_ + k, foot + k, foot + (k + 1) % SEGS, lip_ + (k + 1) % SEGS) for k in range(SEGS)]
wf.append(tuple(foot + k for k in range(SEGS))[::-1])
wmesh = bpy.data.meshes.new('djWater')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(river_water())
wmesh.materials.append(WATER_CUT)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + [1] * (len(wf) - cut_from))
wmesh.polygons.foreach_set('use_smooth', [True] * cut_from + [False] * (len(wf) - cut_from))
bpy.context.collection.objects.link(bpy.data.objects.new('djWater', wmesh))

# ------------------------------------------------------------------ the forest: canopy trees of every height and green, giants above them, the understory
CANOPY = [material('djLeafDark', '#2f5a2a', 0.9, vary='#376531', vary_scale=60), material('djLeaf', '#46742f', 0.9, vary='#4f7f34', vary_scale=60),
          material('djLeafLight', '#6f9238', 0.9, vary='#7c9e3e', vary_scale=60), material('djLeafBronze', '#7c7a3a', 0.9, vary='#8a8442', vary_scale=60),
          material('djLeafBlue', '#3c6447', 0.9, vary='#44704f', vary_scale=60)]
for mat_ in CANOPY:                               # light through the leaves: no black holes under the crowns
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.3
BARK = material('djBark', '#8a8070', 0.85, vary='#766c5e', vary_scale=200, bump=0.5, bump_scale=600)
BARK.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = lin('#8a8070')
BARK.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.15
WOOD = bmesh.new()
crowns = [[] for _ in CANOPY]


def bole(x, y, z0, z1, r0, r1, sides=8):
    """A trunk, tapering, a slight kink halfway."""
    kx, ky = rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25)
    rings_ = []
    for t in (0.0, 0.5, 1.0):
        r = r0 + (r1 - r0) * t
        cx, cy = x + kx * math.sin(math.pi * t), y + ky * math.sin(math.pi * t)
        rings_.append([WOOD.verts.new(PL.p(cx + r * math.cos(2 * math.pi * k / sides), cy + r * math.sin(2 * math.pi * k / sides), z0 - 0.3 + (z1 - z0 + 0.3) * t)) for k in range(sides)])
    for a, b in zip(rings_, rings_[1:]):
        for k in range(sides):
            WOOD.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))


def buttresses(x, y, z0, r, h, n, seed):
    """Plank buttress roots: thin fins flaring from the trunk, curving down to the ground."""
    lr = random.Random(seed)
    for f in range(n):
        a = 2.0 * math.pi * f / n + lr.uniform(-0.3, 0.3)
        reach_ = lr.uniform(1.6, 2.6) * h / 4.0
        ca, sa = math.cos(a), math.sin(a)
        top = h * lr.uniform(0.8, 1.1)
        prof = [(r * 0.8, top)] + [(r * 0.8 + reach_ * t, top * (1.0 - t) ** 2 + 0.05) for t in (0.25, 0.5, 0.75, 1.0)] + [(r * 0.8, -0.3)]
        front = [WOOD.verts.new(PL.p(x + d * ca - 0.12 * sa, y + d * sa + 0.12 * ca, z0 + zz)) for d, zz in prof]
        back = [WOOD.verts.new(PL.p(x + d * ca + 0.12 * sa, y + d * sa - 0.12 * ca, z0 + zz)) for d, zz in prof]
        add_prism(WOOD, front, back)


def crown(x, y, top, r, m, flat=0.7, n=6):
    """A crown: a few rounded masses merging into one smooth billow, its top at `top`."""
    crowns[m].append((PL.p(x, y, top - 0.6 * r * flat), 0.82 * r * S, flat))
    for _ in range(n):
        a, d = rng.uniform(0.0, 2.0 * math.pi), r * rng.uniform(0.25, 0.5)
        rr = r * rng.uniform(0.55, 0.75)
        crowns[m].append((PL.p(x + d * math.cos(a), y + d * math.sin(a), top - rr * flat - rng.uniform(0.0, 0.35) * r), rr * S, flat))


GIANTS = ((-9.0, -5.0, 15.0, 5.5, 3), (10.5, 1.0, 14.0, 5.0, 1), (-16.0, 12.0, 15.5, 5.5, 0), (4.5, 14.5, 15.0, 5.5, 4), (18.0, 11.0, 13.5, 5.0, 3))
for n, (x, y, h, r, m) in enumerate(GIANTS):     # the giants standing out above the canopy, broad flat crowns
    z0 = ground(x, y)
    bole(x, y, z0, z0 + h - 1.5, 0.7, 0.38)
    if n < 2:
        buttresses(x, y, z0, 0.7, 3.0, 6, n)
    for a in (0.4, 2.5, 4.4):                     # its limbs up into the crown
        ex, ey = x + 0.45 * r * math.cos(a), y + 0.45 * r * math.sin(a)
        bole(ex, ey, z0 + h - 4.5, z0 + h - 0.8, 0.28, 0.15, 6)
    crown(x, y, z0 + h, r, m, flat=0.5, n=8)
trees = [(x, y, r + 1.0) for x, y, _, r, _ in GIANTS]
for _ in range(20000):                            # the canopy: trees of every height, never two crowns in one place
    x, y = rng.uniform(-29.0, 29.0), rng.uniform(-12.0, 29.0)
    j, i = at(x, y)
    if not FOREST[j, i]:
        continue
    edge_d = RD[j, i] - EDGE[j, i]
    h = rng.uniform(7.0, 11.0) if rng.random() < 0.75 else rng.uniform(4.5, 6.5)
    r = rng.uniform(3.2, 4.8) * (0.8 if h < 6.6 else 1.0)
    if PL.r(x, y) + r > PL.reach - 0.4 or any(math.hypot(x - tx, y - ty) < 0.62 * (r + tr) for tx, ty, tr in trees):
        continue
    trees.append((x, y, r))
    z0 = ground(x, y)
    lean_x, lean_y = 0.0, 0.0
    if edge_d < 2.0:                              # at the edge they lean out over the light
        n_x, n_y = -float(np.interp(x, RX_, SLOPE_)), 1.0
        nn = math.hypot(n_x, n_y)
        lean_x, lean_y = -1.2 * n_x / nn, -1.2 * n_y / nn
    bole(x, y, z0, z0 + h - 0.8 * r, 0.32, 0.2)
    m = rng.choices(range(len(CANOPY)), weights=(3, 4, 1.5, 1.2, 2))[0]
    crown(x + lean_x, y + lean_y, z0 + h, r, m, flat=rng.uniform(0.6, 0.85))
    if len(trees) > 120:
        break
UNDER = material('djUnder', '#3f6a2c', 0.9, vary='#497634', vary_scale=60, emission=('#3f6a2c', 0.3))
under = []
for _ in range(12000):                            # the understory: thick at the edge, filling under the crowns
    x, y = rng.uniform(-29.0, 29.0), rng.uniform(-14.0, 29.0)
    j, i = at(x, y)
    if not FOREST[j, i] or PL.r(x, y) > PL.reach - 2.2 or any(math.hypot(x - gx, y - gy) < 3.4 for gx, gy, _, _, _ in GIANTS[:2]):
        continue
    if len(under) > 450:
        break
    r = rng.uniform(1.4, 2.4)
    under.append((PL.p(x, y, ground(x, y) + 0.45 * r + rng.uniform(0.0, 1.5)), r * S, 0.75))
blob_cloud('djUnder', UNDER, under, subdivisions=2)

# raffia palms leaning out over the water; thickets and tussocks on the near bank
FROND_MATS = [material('djFrond', '#4f7a2c', 0.7, vary='#5d8a33', vary_scale=40, sss=0.1), material('djFrondLight', '#76973a', 0.7, vary='#86a544', vary_scale=40, sss=0.1)]
for mat_ in FROND_MATS:
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.25
FRONDS = [bmesh.new() for _ in FROND_MATS]


def leaf(bm, x, y, z, a, length, lift, droop, width, serrate=0.3, rows=8):
    """A frond: a strip folded down its middle, rising from the top and arching over and down; `serrate`
    cuts its edges into leaflets."""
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


def raffia(x, y, h, lean, a_lean, seed):
    """A raffia palm: a short leaning trunk, its great fronds arching up and out."""
    lr = random.Random(seed)
    z0 = ground(x, y)
    tx, ty = x + lean * math.cos(a_lean), y + lean * math.sin(a_lean)
    bole(x, y, z0, z0 + h, 0.3, 0.26, 7)
    for f in range(11):
        leaf(FRONDS[f % 2], tx, ty, z0 + h, 2 * math.pi * f / 11 + seed, lr.uniform(4.5, 5.5), lr.uniform(1.6, 2.4), lr.uniform(2.0, 3.0), 0.8)


for n, (x, d, h, lean, a) in enumerate(((-21.0, 1.4, 3.5, 1.0, -1.7), (-13.0, 1.6, 3.0, 1.2, -1.4), (13.5, 1.4, 3.2, 1.0, -1.8), (19.5, 1.5, 3.8, 1.0, -1.6))):
    raffia(*off_river(x, d), h, lean, a, n)

SHRUB = material('djShrub', '#557d30', 0.9, vary='#62893a', vary_scale=60, emission=('#557d30', 0.25))
TUFT = material('djTuft', '#6f9038', 0.9, vary='#7c9c40', vary_scale=60)
shrubs, tufts_bm = [], bmesh.new()


def tuft(x, y, h, seed):
    """A tussock: a fountain of narrow blades from one root, arching out and over."""
    lr = random.Random(seed)
    z = ground(x, y) - 0.03
    for k in range(12):
        a = 2.0 * math.pi * k / 12 + lr.uniform(-0.25, 0.25)
        lean, length = lr.uniform(0.15, 0.6), h * lr.uniform(0.7, 1.1)
        ca, sa = math.cos(a), math.sin(a)
        mid_out, mid_up = 0.05 + 0.55 * length * math.sin(0.7 * lean), 0.55 * length * math.cos(0.7 * lean)
        tip_out, tip_up = mid_out + 0.45 * length * math.sin(1.7 * lean), mid_up + 0.45 * length * math.cos(1.7 * lean)
        base = [tufts_bm.verts.new(PL.p(x + 0.05 * ca - q * 0.045 * sa, y + 0.05 * sa + q * 0.045 * ca, z)) for q in (-1, 1)]
        mid = [tufts_bm.verts.new(PL.p(x + mid_out * ca - q * 0.03 * sa, y + mid_out * sa + q * 0.03 * ca, z + mid_up)) for q in (-1, 1)]
        tip = tufts_bm.verts.new(PL.p(x + tip_out * ca, y + tip_out * sa, z + tip_up))
        tufts_bm.faces.new((base[0], base[1], mid[1], mid[0]))
        tufts_bm.faces.new((mid[0], mid[1], tip))


clumps, tufted = 0, 0
for _ in range(20000):                            # the near bank: thickets of shrub, tussocks between
    x, y = rng.uniform(-29.0, 29.0), rng.uniform(-29.5, -6.0)
    j, i = at(x, y)
    if INSIDE[j, i] or RD[j, i] < HALF[j, i] + 0.8 or PL.r(x, y) > PL.reach - 1.2 or CLEAR[j, i] or PATHM[j, i]:
        continue
    if NOISE[j, i] > 0.62 and clumps < 14 and RD[j, i] > HALF[j, i] + 2.5 and PL.r(x, y) < PL.reach - 3.0:
        clumps += 1
        for _ in range(6):
            bx, by, r = x + rng.uniform(-1.4, 1.4), y + rng.uniform(-1.0, 1.0), rng.uniform(0.9, 1.4)
            shrubs.append((PL.p(bx, by, ground(bx, by) + 0.45 * r), r * S, 0.7))
    elif rng.random() < 0.5 and tufted < 1400:
        tufted += 1
        tuft(x, y, rng.uniform(0.4, 0.75), tufted)
blob_cloud('djShrubs', SHRUB, shrubs, subdivisions=2)
finish('djTufts', tufts_bm, TUFT, smooth_all=True)
for n, (mat_, blobs) in enumerate(zip(CANOPY, crowns)):
    blob_cloud(f'djCrowns{n}', mat_, blobs, subdivisions=2)
for n, (mat_, bm_f) in enumerate(zip(FROND_MATS, FRONDS)):
    finish(f'djFronds{n}', bm_f, mat_, smooth_all=True)

# ------------------------------------------------------------------ the log at the end of the sand, the mongulu in its clearing
LOG = bmesh.new()
LGX, LGY = off_river(8.5, 3.4)
LGA = 0.35
rings_ = []
for t, r in ((-3.2, 0.42), (3.2, 0.34)):
    cx, cy = LGX + t * math.cos(LGA), LGY + t * math.sin(LGA)
    rings_.append([LOG.verts.new(PL.p(cx - r * math.cos(2 * math.pi * q / 8) * math.sin(LGA), cy + r * math.cos(2 * math.pi * q / 8) * math.cos(LGA),
                                     ground(cx, cy) + r * 0.8 + r * math.sin(2 * math.pi * q / 8))) for q in range(8)])
for q in range(8):
    LOG.faces.new((rings_[0][q], rings_[0][(q + 1) % 8], rings_[1][(q + 1) % 8], rings_[1][q]))
LOG.faces.new(rings_[0][::-1])
LOG.faces.new(rings_[1])
finish('djLog', LOG, material('djLogWood', '#6e5d4a', 0.9, vary='#5e4f3e', vary_scale=200, bump=0.6, bump_scale=600), smooth_sides=True)

HUT = material('djHutLeaf', '#6f7a3a', 0.85, vary='#5f6a32', vary_scale=200, emission=('#6f7a3a', 0.1))
HUT_DRY = material('djHutDry', '#8c7f4a', 0.85, vary='#7e7242', vary_scale=200)
HUTX, HUTY = CLX + 0.5, CLY - 0.8
hz = ground(HUTX, HUTY)
lathe('djHutCore', material('djHutCore', '#4a4530', 0.9), [(1.9 * S, -0.2 * S), (1.9 * S, 0.4 * S), (1.6 * S, 1.2 * S), (0.9 * S, 1.75 * S), (0.0, 1.95 * S)],
      PL.p(HUTX, HUTY, hz), segs=24, smooth=True)
shingles = [bmesh.new(), bmesh.new()]
for row in range(6):                              # the leaves laid in overlapping rows, bottom up
    th = math.radians(8.0 + 14.0 * row)
    n = max(6, int(22 * math.cos(th)))
    for q in range(n):
        a = 2 * math.pi * (q + 0.5 * (row % 2)) / n
        if math.cos(a + math.pi / 2) > 0.94 and row < 3:
            continue                              # the doorway, to the front
        bm_s = shingles[int(rng.random() < 0.25)]
        r0 = 2.0 * math.cos(th)
        z_ = 2.0 * math.sin(th) * 0.98
        r1 = 2.0 * math.cos(th + 0.42)
        z1 = 2.0 * math.sin(th + 0.42) * 0.98 + 0.05
        w = 0.55 * math.cos(th) + 0.15
        ca, sa = math.cos(a), math.sin(a)
        v = [bm_s.verts.new(PL.p(HUTX + (r0 + 0.08) * ca - w * sa, HUTY + (r0 + 0.08) * sa + w * ca, hz + z_ - 0.15)),
             bm_s.verts.new(PL.p(HUTX + (r0 + 0.08) * ca + w * sa, HUTY + (r0 + 0.08) * sa - w * ca, hz + z_ - 0.15)),
             bm_s.verts.new(PL.p(HUTX + r1 * ca + 0.6 * w * sa, HUTY + r1 * sa - 0.6 * w * ca, hz + z1)),
             bm_s.verts.new(PL.p(HUTX + r1 * ca - 0.6 * w * sa, HUTY + r1 * sa + 0.6 * w * ca, hz + z1))]
        bm_s.faces.new(v)
for n, (mat_, bm_s) in enumerate(zip((HUT, HUT_DRY), shingles)):
    finish(f'djShingles{n}', bm_s, mat_, smooth_all=True)
K.box('door', HUTX - 0.45, HUTY - 2.0, HUTX + 0.45, HUTY - 1.75, hz - 0.1, hz + 1.1)
K.box('firewood', HUTX + 1.4, HUTY - 3.2, HUTX + 2.2, HUTY - 2.8, hz - 0.05, hz + 0.18)

# ------------------------------------------------------------------ the pirogue and its researchers
PGX = -11.0
PGY = float(river_y(PGX)) - 0.6
PGA = math.atan(float(np.interp(PGX, RX_, SLOPE_)))
hull = bmesh.new()
sections = []
for n in range(13):                               # a dugout: a round-bottomed hull, its ends drawn to points and lifted
    t = n / 12 * 2.0 - 1.0
    w = 0.42 * (1.0 - abs(t) ** 2.4) + 0.03
    lift = 0.18 * abs(t) ** 3
    sec = []
    for q in range(9):
        ph = math.pi * q / 8
        sec.append((t * 3.6, -w * math.cos(ph), LEVEL - 0.18 - 0.22 * math.sin(ph) * (1.0 - abs(t) ** 3) + lift + (0.4 if q in (0, 8) else 0.0)))
    sections.append(sec)
ca_, sa_ = math.cos(PGA), math.sin(PGA)
vs = [[hull.verts.new(PL.p(PGX + lx * ca_ - ly * sa_, PGY + lx * sa_ + ly * ca_, lz)) for lx, ly, lz in sec] for sec in sections]
for a, b in zip(vs, vs[1:]):
    for q in range(8):
        hull.faces.new((a[q], a[q + 1], b[q + 1], b[q]))
finish('djPirogue', hull, material('djDugout', '#5b4532', 0.8, vary='#4e3b2b', vary_scale=200, bump=0.5, bump_scale=700), smooth_all=True)
K.turned_box('pole', PGX - 2.9 * ca_ + 0.4, PGY - 2.9 * sa_ - 0.5, 0.06, 0.06, LEVEL - 1.0, LEVEL + 3.1, PGA)

# ------------------------------------------------------------------ the gorillas and the chimpanzee
FUR = material('djGorilla', '#2c2926', 0.75, vary='#34302c', vary_scale=200, emission=('#2c2926', 0.25))
SILVER = material('djSilver', '#9c9a94', 0.8, emission=('#9c9a94', 0.1))
SKIN = material('djFace', '#24221f', 0.5, emission=('#24221f', 0.2))
CHIMP = material('djChimp', '#2e2823', 0.75, vary='#383029', vary_scale=200, emission=('#2e2823', 0.25))
CFACE = material('djChimpFace', '#9a7d60', 0.6)
PARTS = {m.name: [] for m in (FUR, SILVER, SKIN, CHIMP, CFACE)}
AS = 1.8                                          # near twice as large as life, so they read


def put(mat, x, y, z, yaw, lx, ly, lz, r, squat=1.0, sc=1.0):
    """A blob of an animal at (lx, ly, lz) metres in its own frame, facing `yaw`."""
    c, s = math.cos(yaw), math.sin(yaw)
    k = AS * sc
    PARTS[mat.name].append((PL.p(x + (lx * c - ly * s) * k, y + (lx * s + ly * c) * k, z + lz * k), r * k * S, squat))


def gorilla_sitting(x, y, yaw, silverback, sc=1.0):
    """A gorilla sitting: the great chest and shoulders, long arms down to the knuckles in front, the
    head with its crest; a silverback's saddle grey across his back."""
    z = ground(x, y)

    def b(mat, lx, ly, lz, r, squat=1.0):
        put(mat, x, y, z, yaw, lx, ly, lz, r, squat, sc)
    b(FUR, -0.12, 0.0, 0.45, 0.4, 0.95)
    b(FUR, 0.0, 0.0, 0.8, 0.38, 1.05)
    for s_ in (-1, 1):
        b(FUR, 0.08, 0.27 * s_, 0.98, 0.22)
        b(FUR, 0.22, 0.34 * s_, 0.74, 0.15, 1.2)
        b(FUR, 0.34, 0.35 * s_, 0.45, 0.13, 1.2)
        b(FUR, 0.4, 0.33 * s_, 0.14, 0.12, 0.8)
        b(FUR, 0.15, 0.26 * s_, 0.22, 0.18, 0.8)
        b(FUR, 0.4, 0.22 * s_, 0.1, 0.12, 0.7)
    b(FUR, 0.16, 0.0, 1.22, 0.19)
    b(FUR, 0.1, 0.0, 1.38, 0.11 if silverback else 0.08, 1.2)
    b(SKIN, 0.31, 0.0, 1.17, 0.1, 0.9)
    if silverback:
        b(SILVER, -0.3, 0.0, 0.62, 0.3, 0.9)
        b(SILVER, -0.24, 0.0, 0.86, 0.24, 0.8)


def gorilla_walking(x, y, yaw, sc=1.0):
    """A gorilla knuckle-walking: shoulders high on the long arms, the back sloping down to the rump."""
    z = ground(x, y)

    def b(mat, lx, ly, lz, r, squat=1.0):
        put(mat, x, y, z, yaw, lx, ly, lz, r, squat, sc)
    b(FUR, -0.4, 0.0, 0.62, 0.3, 0.9)
    b(FUR, -0.05, 0.0, 0.74, 0.34, 0.95)
    b(FUR, 0.25, 0.0, 0.84, 0.31)
    b(FUR, 0.5, 0.0, 0.88, 0.16)
    b(FUR, 0.46, 0.0, 1.0, 0.08, 1.2)
    b(SKIN, 0.63, 0.0, 0.83, 0.09, 0.9)
    for s_ in (-1, 1):
        b(FUR, 0.32, 0.25 * s_, 0.55, 0.13, 1.4)
        b(FUR, 0.36, 0.27 * s_, 0.28, 0.12, 1.3)
        b(FUR, 0.4, 0.28 * s_, 0.08, 0.11, 0.7)
        b(FUR, -0.48, 0.2 * s_, 0.36, 0.15, 1.2)
        b(FUR, -0.42, 0.2 * s_, 0.12, 0.11, 0.8)


def chimp(x, y, yaw):
    """A chimpanzee squatting by the log: black, its bare face and ears pale brown."""
    z = ground(x, y)

    def b(mat, lx, ly, lz, r, squat=1.0):
        put(mat, x, y, z, yaw, lx, ly, lz, r, squat)
    b(CHIMP, -0.05, 0.0, 0.35, 0.24, 1.0)
    b(CHIMP, 0.02, 0.0, 0.58, 0.2, 1.1)
    b(CHIMP, 0.08, 0.0, 0.83, 0.13)
    b(CFACE, 0.18, 0.0, 0.8, 0.075, 1.1)
    for s_ in (-1, 1):
        b(CFACE, 0.05, 0.14 * s_, 0.86, 0.04)
        b(CHIMP, 0.12, 0.2 * s_, 0.45, 0.08, 1.6)
        b(CHIMP, 0.22, 0.18 * s_, 0.18, 0.08, 1.2)
        b(CHIMP, 0.12, 0.14 * s_, 0.12, 0.11, 0.8)


gorilla_sitting(*off_river(-1.5, 3.6), -0.3, True)
gorilla_walking(*off_river(2.8, 2.6), 0.15)
gorilla_sitting(*off_river(0.9, 4.6), -0.9, False, 0.55)
gorilla_sitting(*off_river(-5.2, 4.4), 0.5, False, 0.85)
chimp(LGX + 1.2, LGY - 1.2, 2.6)
for mat_ in (FUR, SILVER, SKIN, CHIMP, CFACE):    # each body one smooth, fused shape
    mb = bpy.data.metaballs.new(f'{mat_.name}Body')
    mb.resolution = mb.render_resolution = 0.0018
    for c, r, squat in PARTS[mat_.name]:
        el = mb.elements.new(type='ELLIPSOID')
        el.co = c
        el.radius = 1.6 * r
        el.size_z = squat
    mb.materials.append(mat_)
    bpy.context.collection.objects.link(bpy.data.objects.new(f'{mat_.name}Body', mb))
finish('djWood', WOOD, BARK, smooth_all=True)

K.build({'door': material('djDoorway', '#2a2620', 0.9), 'firewood': material('djFirewood', '#6b5642', 0.9), 'pole': material('djPole', '#8a7458', 0.8)}, 'dj')

# ------------------------------------------------------------------ the people: researchers in the pirogue, the Baka family at the camp
spots = [(PGX - 2.4 * ca_, PGY - 2.4 * sa_, LEVEL - 0.3), (PGX + 0.2 * ca_, PGY + 0.2 * sa_, LEVEL - 0.3), (PGX + 1.9 * ca_, PGY + 1.9 * sa_, LEVEL - 0.3)]
spots += [(x, y, ground(x, y)) for x, y in ((HUTX - 2.7, HUTY - 1.4), (HUTX + 2.5, HUTY - 1.8), (HUTX - 1.2, HUTY - 3.0))]
K.people(spots, PL.people_scale(1.0), seed=843147)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('dja')

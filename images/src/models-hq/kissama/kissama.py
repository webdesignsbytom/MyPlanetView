# Kissama National Park in the high-quality look (hq.py, parts.py), laid out in metres, after the toon:
# Angola's dry coastal savanna where the Kwanza meets the Atlantic. Golden grass in drifts of tussocks
# covers the tile; in the middle stands a giant baobab, its grey-pink trunk swollen like a bottle and
# fluted down its sides, its stubby limbs thrown out at the top with tufts of new leaf at their tips, two
# smaller baobabs behind it. Candelabra euphorbias hold up their rounded crowns of green arms, umbrella
# thorns and thorn scrub stand about. At the left the Kwanza winds down from the back in bends of
# changing width, muddy and khaki, mangroves on stilt roots along its lower banks, out across the beach
# into the sea; the Atlantic fills the front left, turquoise over the sand and deep blue beyond, lines of
# white surf running in, a leatherback turtle crawling up the beach. Elephants stand in the baobab's
# shade, a cow, a bull and their calf; two Angolan giraffes browse a thorn at the right; three zebras
# graze at the front. A dirt track runs in from the front, a game drive's open truck on it with its
# visitors. The river and the sea are cut clean at the tile's edge, their surface level to the rim over a
# matte section. The trees are drawn at a fraction of their height, the animals a third larger than
# life so they read, the people at real size.
# Run: blender -b --factory-startup -P kissama.py -- kissama-1024.png 1024 kissama.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF
from parts import *
from mathutils import noise, Quaternion
import numpy as np

setup(base=False)
rng = random.Random(3179197)
PL = Plan(0.045, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: height and region grids in metres
STEP = 0.1
AXIS = np.arange(-34.0, 34.0 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]
LEVEL = 0.0                                       # the sea's and the river's surface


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


def line_field(pts, widths, smooth=40):
    """The distance from a smoothed line through pts, and its half width (from widths along it) at the nearest point."""
    pts = np.array(pts)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    cum = np.concatenate(([0.0], np.cumsum(seg)))
    tt = np.linspace(0.0, cum[-1], 700)
    lx, ly = np.interp(tt, cum, pts[:, 0]), np.interp(tt, cum, pts[:, 1])
    for _ in range(smooth):
        lx[1:-1] = 0.25 * lx[:-2] + 0.5 * lx[1:-1] + 0.25 * lx[2:]
        ly[1:-1] = 0.25 * ly[:-2] + 0.5 * ly[1:-1] + 0.25 * ly[2:]
    hw_line = widths(tt)
    dist, hw = np.full(GX.shape, 1e9), np.zeros(GX.shape)
    for k in range(0, len(tt), 2):
        d = np.hypot(GX - lx[k], GY - ly[k])
        nearer = d < dist
        dist = np.where(nearer, d, dist)
        hw = np.where(nearer, hw_line[k], hw)
    return dist, hw, lx, ly


# the coast: the sea at the front left, its shore a long gentle curve
U = 0.6 * GX + 0.8 * GY                           # towards the land, the back right
V = -0.8 * GX + 0.6 * GY                          # along the shore


def shore_u(v):
    return -21.5 + 1.6 * np.sin(v / 6.5 + 0.7)


SEA_D = shore_u(V) - U                            # metres out to sea from the shoreline (the land negative)
# the Kwanza: down from the back left in bends to its mouth across the beach
RIV_D, RIV_HW, RLX, RLY = line_field([(-13.0, 33.5), (-19.0, 22.0), (-12.5, 13.0), (-20.0, 4.5), (-22.0, -4.0), (-25.5, -12.0), (-30.0, -18.0)],
                                     lambda t: 2.7 + 0.7 * np.sin(t * 0.3 + 0.5) + 0.4 * np.sin(t * 0.8) + 1.0 * sstep(28.0, 50.0, t))
RIV_W = RIV_D - RIV_HW                            # metres from the river's bank, in the river negative
TRK_D, _, TKX, TKY = line_field([(2.0, -34.0), (7.0, -23.0), (15.0, -14.0), (19.5, -8.0), (27.0, -1.0), (34.0, 4.0)], lambda t: np.ones_like(t), smooth=30)
NOISE = field(3.0, 2)
SEA = SEA_D > 0.0
RIVER = (RIV_W < 0.0) & ~SEA
WATER = SEA | RIVER
BEACH = ~WATER & (SEA_D > -3.8 - 0.8 * (NOISE - 0.5))
BANK = ~WATER & ~BEACH & (RIV_W < 1.3 + 0.8 * NOISE)
TRACK = ~WATER & ~BEACH & (TRK_D < 1.15)
SEA_BED = LEVEL - 0.15 - 1.45 * sstep(0.0, 9.0, SEA_D)   # kept above the turf's foot so the section stays whole
RIV_BED = LEVEL - 0.2 - 0.85 * sstep(0.0, 1.8, -RIV_W)
LANDH = LEVEL + 0.55 + 0.5 * (field(6.0, 3) - 0.5) + 0.35 * sstep(-12.0, 10.0, U) + 0.15 * (NOISE - 0.5)
LANDH = np.minimum(LANDH, LEVEL + 0.08 + 0.45 * np.maximum(RIV_W, 0.0))            # the river's soft banks
LANDH = np.minimum(LANDH, LEVEL + 0.06 + 0.16 * np.maximum(-SEA_D, 0.0))           # the beach shelving to the sea
LANDH = LANDH - 0.12 * sstep(1.2, 0.0, TRK_D) * (LANDH > 0.3)                       # the track worn a little in
HEIGHT = np.where(SEA, SEA_BED, np.where(RIVER, np.maximum(RIV_BED, SEA_BED), LANDH))
SAVANNA = ~WATER & ~BEACH & ~BANK & ~TRACK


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
    mat = material('kiSand', '#e3cfa2', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.noise(2.5, detail=2.0), [(0.35, '#dcc698'), (0.65, '#e9d8b0')])
    col = k.mix(k.span(k.attr('wet'), 0.0, 1.0, 0.0, 0.7), col, '#b09a70')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.3, detail=3.0), 0.15)
    return mat


def bed():
    mat = material('kiBed', '#b8a47a', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.attr('deep'), [(0.05, '#d6c49a'), (0.35, '#a08a64'), (1.0, '#4e4a3a')])
    k.l.new(col, k.bsdf.inputs['Base Color'])
    return mat


def water_cut(name, top, bottom):
    mat = material(name, '#000000', 1.0)
    k = Nodes(mat)
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.0
    col = k.ramp(k.height(-1.7, LEVEL), [(0.0, bottom), (1.0, top)])
    k.l.new(col, k.bsdf.inputs['Emission Color'])
    k.bsdf.inputs['Emission Strength'].default_value = 1.0
    return mat


SEA_CUT = water_cut('kiSeaCut', '#2f7f9a', '#173e5a')
RIVER_CUT = water_cut('kiRiverCut', '#8a7a52', '#4a4030')


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if WATER[j, i]:
        return 4
    if BEACH[j, i]:
        return 0
    if BANK[j, i]:
        return 3
    if TRACK[j, i]:
        return 2
    return 1


def side(z, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if HEIGHT[j, i] < LEVEL:
        if z > (HEIGHT[j, i] - 0.4) * S:
            return 7 if SEA[j, i] else 8
        return 5
    return 6 if z > (HEIGHT[j, i] - 0.3) * S else 5


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S,
                   [sand(), material('kiSavanna', '#a8944c', 0.95, vary='#b49c54', vary_scale=40, bump=0.6, bump_scale=700),
                    material('kiTrack', '#a8724a', 0.95, vary='#9a6842', vary_scale=60, bump=0.4, bump_scale=800),
                    material('kiBank', '#8a6a48', 0.9, vary='#7c5e40', vary_scale=60), bed(),
                    material('kiEarthCut', '#9a6040', 0.9, vary='#8a563a'), material('kiTurfCut', '#8e7448', 0.9, vary='#806842'), SEA_CUT, RIVER_CUT],
                   pick, rings=340, segs=1150, side=side, side_as={4: 7})
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
PX, PY = co[0::3] / S + PL.ox, co[1::3] / S + PL.oy
GV = sample(HEIGHT, PX, PY)
for name, values in (('wet', np.clip(1.0 - (GV - LEVEL) / 0.25, 0.0, 1.0)), ('deep', np.clip((LEVEL - GV) / 1.5, 0.0, 1.0))):
    land.data.attributes.new(name, 'FLOAT', 'POINT')
    land.data.attributes[name].data.foreach_set('value', values)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the water: the Atlantic clear over the sand, the Kwanza khaki with silt
def water():
    """Clear water whose skin turns from a little turquoise sky over the sea to a thick khaki over the
    river (`river`), soaking up red most, so the sea's shallows go turquoise and its deep blue."""
    mat = bpy.data.materials.new('kiWater')
    mat.use_nodes = True
    k = Nodes(mat)
    k.bsdf.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    k.bsdf.inputs['Roughness'].default_value = 0.08
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.3
    k.bsdf.inputs['IOR'].default_value = 1.33
    ripple = k.n.new('ShaderNodeBump')
    ripple.inputs['Strength'].default_value = 0.06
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
    k.l.new(k.ramp(k.attr('river'), [(0.0, '#3f9aa6'), (1.0, '#7a6c44')]), skin.inputs['Base Color'])
    skin.inputs['Roughness'].default_value = 0.15
    k.l.new(ripple.outputs['Normal'], skin.inputs['Normal'])
    mx = k.n.new('ShaderNodeMixShader')
    k.l.new(k.span(k.attr('river'), 0.0, 1.0, 0.16, 0.42), mx.inputs[0])
    k.l.new(surface.outputs[0], mx.inputs[1])
    k.l.new(skin.outputs[0], mx.inputs[2])
    shadow = k.n.new('ShaderNodeMixShader')
    k.l.new(k.n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], shadow.inputs[0])
    k.l.new(mx.outputs[0], shadow.inputs[1])
    k.l.new(k.n.new('ShaderNodeBsdfTransparent').outputs[0], shadow.inputs[2])
    out = k.n['Material Output']
    k.l.new(shadow.outputs[0], out.inputs['Surface'])
    soak = np.array([1.3, 0.42, 0.3]) / S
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
wmesh = bpy.data.meshes.new('kiWater')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(water())
wmesh.materials.append(SEA_CUT)
wmesh.materials.append(RIVER_CUT)
cut_mat = []
for k in range(SEGS):                             # the section at the edge in the sea's colours or the river's
    a = 2.0 * math.pi * (k + 0.5) / SEGS
    j, i = at(*plan_of(RW * math.cos(a), RW * math.sin(a)))
    cut_mat.append(1 if SEA[j, i] else 2)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + cut_mat + [1])
wmesh.polygons.foreach_set('use_smooth', [True] * cut_from + [False] * (len(wf) - cut_from))
wv_np = np.array(wv)
WXp, WYp = wv_np[:, 0] / S + PL.ox, wv_np[:, 1] / S + PL.oy
riv = np.clip(1.0 - sample(SEA_D.astype(float), WXp, WYp) / 1.5, 0.0, 1.0) * (sample(RIV_W, WXp, WYp) < 2.0)
wmesh.attributes.new('river', 'FLOAT', 'POINT').data.foreach_set('value', riv.astype(float))
bpy.context.collection.objects.link(bpy.data.objects.new('kiWater', wmesh))

# the surf: broken white lines of foam running in parallel to the shore
FOAM = material('kiFoam', '#f4f6f2', 0.6, emission=('#f4f6f2', 0.25))
fn = FOAM.node_tree.nodes
fl = FOAM.node_tree.links
ftex = fn.new('ShaderNodeTexNoise')
ftex.inputs['Scale'].default_value = 1.0 / (1.6 * S)
ftex.inputs['Detail'].default_value = 3.0
fl.new(fn.new('ShaderNodeTexCoord').outputs['Object'], ftex.inputs['Vector'])
fmr = fn.new('ShaderNodeMapRange')
fmr.inputs['From Min'].default_value, fmr.inputs['From Max'].default_value = 0.42, 0.58
fl.new(ftex.outputs['Fac'], fmr.inputs['Value'])
fmix = fn.new('ShaderNodeMixShader')
fl.new(fmr.outputs['Result'], fmix.inputs[0])
fl.new(fn.new('ShaderNodeBsdfTransparent').outputs[0], fmix.inputs[1])
fl.new(fn['Principled BSDF'].outputs[0], fmix.inputs[2])
fl.new(fmix.outputs[0], fn['Material Output'].inputs['Surface'])
foam_bm = bmesh.new()
for off, w in ((0.5, 0.7), (2.6, 0.55), (5.0, 0.45)):
    row = []
    for v in np.arange(-34.0, 34.0, 0.4):
        u0 = float(shore_u(v)) - off - 0.25 * math.sin(v * 0.9 + off)
        pair = []
        for du in (-w / 2, w / 2):
            u = u0 + du
            pair.append((0.6 * u - 0.8 * v, 0.8 * u + 0.6 * v))
        row.append(pair)
    prev = None
    for pair in row:
        if any(PL.r(*p) > PL.reach - 0.35 for p in pair) or any(float(sample(RIV_W, *p)) < 1.0 and float(sample(SEA_D, *p)) < 1.5 for p in pair):
            prev = None
            continue
        cur = [foam_bm.verts.new(PL.p(px, py, LEVEL + 0.03)) for px, py in pair]
        if prev:
            foam_bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
        prev = cur
finish('kiSurf', foam_bm, FOAM, smooth_all=True)

# ------------------------------------------------------------------ the sculpted shapes: limbs, ellipsoids, metaball bodies
BODIES = {}
SHAPES = {}


def part(mat):
    return SHAPES.setdefault(mat, bmesh.new())


def ball(mat, x, y, z, r, size=(1.0, 1.0, 1.0), yaw=0.0, pitch=0.0):
    BODIES.setdefault(mat, []).append((PL.p(x, y, z), r * S, size, Quaternion((0.0, 0.0, 1.0), yaw) @ Quaternion((0.0, 1.0, 0.0), pitch)))


def local(x0, y0, a, u, v):
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def limb(bm, p0, p1, r0, r1, segs=8):
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


BARK = material('kiBaobab', '#a28e80', 0.85, vary='#8e7c70', vary_scale=120, bump=0.7, bump_scale=500, emission=('#a28e80', 0.08))
LEAF = [material('kiLeaf', '#6a9a3a', 0.85, vary='#78a642', vary_scale=60, emission=('#6a9a3a', 0.25)),
        material('kiLeafDark', '#48783a', 0.85, vary='#528242', vary_scale=60, emission=('#48783a', 0.25)),
        material('kiLeafOlive', '#8a9446', 0.85, vary='#96a04e', vary_scale=60, emission=('#8a9446', 0.22))]
leaves = [[] for _ in LEAF]
trees = []


def baobab(x0, y0, h, r0, seed):
    """A baobab: the trunk a bottle, flaring at its roots and swelling, then drawn in to the crown, its
    sides fluted in deep folds; stubby limbs thrown out and up from the top, forking, each with a tuft
    of new leaf."""
    br = random.Random(seed)
    z0 = ground(x0, y0)
    bm = part(BARK)
    n = 40
    prof = ((-0.4, 1.12), (0.0, 1.1), (0.5, 1.0), (0.25 * h, 1.04), (0.45 * h, 0.95), (0.58 * h, 0.78), (0.64 * h, 0.6), (0.68 * h, 0.45))
    ph = br.uniform(0.0, 6.28)
    rows = []
    for z, f in prof:
        row = []
        for k in range(n):
            t = 2.0 * math.pi * k / n
            flute = 1.0 + 0.07 * math.cos(9 * t + ph + 0.15 * z) + 0.04 * math.cos(5 * t + 2.0 * ph)
            lump = 0.06 * noise.noise(Vector((math.cos(t) * 1.5 + seed, math.sin(t) * 1.5, z * 0.4)))
            rr = r0 * f * (flute + lump)
            row.append(bm.verts.new(PL.p(x0 + rr * math.cos(t), y0 + rr * math.sin(t), z0 + z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    top = bm.verts.new(PL.p(x0, y0, z0 + 0.7 * h))
    for k in range(n):
        bm.faces.new((rows[-1][k], rows[-1][(k + 1) % n], top))
    zt = z0 + 0.62 * h
    for k in range(7):
        a = 2.0 * math.pi * k / 7 + br.uniform(-0.25, 0.25)
        reach = br.uniform(0.25, 0.36) * h
        rise = br.uniform(0.2, 0.32) * h
        sx, sy = x0 + 0.35 * r0 * math.cos(a), y0 + 0.35 * r0 * math.sin(a)
        ex, ey, ez = x0 + reach * math.cos(a), y0 + reach * math.sin(a), zt + rise
        limb(bm, (sx, sy, zt - 0.3), (ex, ey, ez), 0.36 * r0, 0.16 * r0, 10)
        for f in (-0.45, 0.45):
            b2 = a + f + br.uniform(-0.15, 0.15)
            fx, fy, fz = ex + 0.12 * h * math.cos(b2), ey + 0.12 * h * math.sin(b2), ez + br.uniform(0.06, 0.12) * h
            limb(bm, (ex, ey, ez - 0.1), (fx, fy, fz), 0.15 * r0, 0.06 * r0, 8)
            m = br.choice(range(len(LEAF)))
            for q in range(3):
                leaves[m].append((PL.p(fx + br.uniform(-0.4, 0.4), fy + br.uniform(-0.4, 0.4), fz + 0.3 + br.uniform(0.0, 0.4)), br.uniform(0.75, 1.1) * S * (h / 14.0), 0.62))
    trees.append((x0, y0, 0.36 * h))


ACACIA = material('kiAcacia', '#6e8e3e', 0.85, vary='#7a9846', vary_scale=60, emission=('#6e8e3e', 0.22))
THORN_BARK = material('kiThornBark', '#6a5a4a', 0.85, vary='#5c4e40', vary_scale=200)
acacia_blobs = []


def acacia(x0, y0, h, r, seed):
    """An umbrella thorn: a slim trunk forking into a few rising limbs under a broad flat crown."""
    tr = random.Random(seed)
    z0 = ground(x0, y0)
    fx, fy, fz = x0 + tr.uniform(-0.3, 0.3), y0 + tr.uniform(-0.3, 0.3), z0 + 0.45 * h
    limb(part(THORN_BARK), (x0, y0, z0 - 0.2), (fx, fy, fz), 0.24, 0.17, 10)
    for k in range(4):
        b = 2 * math.pi * k / 4 + tr.uniform(-0.3, 0.3)
        limb(part(THORN_BARK), (fx, fy, fz), (fx + 0.45 * r * math.cos(b), fy + 0.45 * r * math.sin(b), z0 + 0.88 * h), 0.14, 0.07, 8)
    for _ in range(9):
        b, dd = tr.uniform(0.0, 2 * math.pi), r * math.sqrt(tr.uniform(0.0, 0.65))
        acacia_blobs.append((PL.p(x0 + dd * math.cos(b), y0 + dd * math.sin(b), z0 + h + tr.uniform(-0.15, 0.15)), r * tr.uniform(0.42, 0.55) * S, 0.34))
    trees.append((x0, y0, r))


EUPH = material('kiEuphorbia', '#4e7a3a', 0.6, vary='#5a8644', vary_scale=80, bump=0.3, bump_scale=900, emission=('#4e7a3a', 0.15))


def euphorbia(x0, y0, h, seed):
    """A candelabra euphorbia: a short grey trunk, then a rounded crown of green succulent arms, each
    curving out from the top and turning straight up."""
    er = random.Random(seed)
    z0 = ground(x0, y0)
    zt = z0 + 0.4 * h
    limb(part(THORN_BARK), (x0, y0, z0 - 0.2), (x0, y0, zt + 0.2), 0.32, 0.26, 10)
    bm = part(EUPH)
    for ring_, (n, out) in enumerate(((7, 0.9), (11, 1.9), (13, 2.7))):
        for k in range(n):
            a = 2.0 * math.pi * (k + 0.5 * ring_) / n + er.uniform(-0.1, 0.1)
            bx, by = x0 + out * math.cos(a), y0 + out * math.sin(a)
            zb = zt + 0.3 * ring_ + er.uniform(0.0, 0.3)
            limb(bm, (x0 + 0.2 * math.cos(a), y0 + 0.2 * math.sin(a), zt), (bx, by, zb), 0.16, 0.15, 7)
            top = z0 + h * (1.0 - 0.12 * ring_) + er.uniform(-0.3, 0.3)
            limb(bm, (bx, by, zb - 0.1), (bx, by, top), 0.16, 0.13, 7)
            ellipsoid = Matrix.Translation(PL.p(bx, by, top)) @ Matrix.Diagonal((0.13 * S, 0.13 * S, 0.16 * S, 1.0))
            bmesh.ops.create_uvsphere(bm, u_segments=7, v_segments=4, radius=1.0, matrix=ellipsoid)
    trees.append((x0, y0, 3.0))


MANGROVE = material('kiMangrove', '#2f5a34', 0.7, vary='#38663c', vary_scale=60, emission=('#2f5a34', 0.25))
ROOT = material('kiRoot', '#6a5e4e', 0.85)
mangrove_blobs = []


def mangrove(x0, y0, h, seed):
    """A mangrove: a dark glossy crown of merged billows held up on arching stilt roots."""
    mr = random.Random(seed)
    zc = LEVEL + 0.9
    for k in range(6):
        a = 2.0 * math.pi * k / 6 + mr.uniform(-0.3, 0.3)
        fx, fy = x0 + 1.4 * math.cos(a), y0 + 1.4 * math.sin(a)
        mx, my = x0 + 0.8 * math.cos(a), y0 + 0.8 * math.sin(a)
        limb(part(ROOT), (x0, y0, zc + 0.3), (mx, my, zc + 0.15), 0.09, 0.07, 6)
        limb(part(ROOT), (mx, my, zc + 0.15), (fx, fy, min(LEVEL, ground(fx, fy)) - 0.3), 0.07, 0.05, 6)
    limb(part(ROOT), (x0, y0, zc + 0.2), (x0, y0, zc + 0.6 * h), 0.16, 0.1, 7)
    mangrove_blobs.append((PL.p(x0, y0, zc + 0.75 * h), 1.6 * S, 0.62))
    for k in range(4):
        a = mr.uniform(0.0, 6.28)
        mangrove_blobs.append((PL.p(x0 + 1.0 * math.cos(a), y0 + 1.0 * math.sin(a), zc + 0.62 * h + mr.uniform(0.0, 0.4)), mr.uniform(1.0, 1.3) * S, 0.62))


baobab(3.0, 9.0, 15.0, 2.6, 1)
baobab(15.0, 18.0, 11.5, 1.9, 2)
baobab(-5.5, 23.0, 9.5, 1.6, 3)
acacia(20.5, 4.5, 6.5, 3.6, 4)
acacia(-9.5, 15.0, 6.0, 3.2, 5)
acacia(25.0, -7.5, 5.5, 3.0, 6)
acacia(5.5, 26.5, 6.0, 3.2, 7)
acacia(23.5, -15.0, 5.0, 2.8, 11)
euphorbia(-9.0, 0.5, 5.5, 8)
euphorbia(23.0, 13.5, 6.0, 9)
euphorbia(-2.5, -15.0, 4.8, 10)
grown = 0
for n, k in enumerate((330, 380, 420, 465, 505, 545, 590, 625)):   # along the river's lower banks, either side by turns
    dx, dy = RLX[k + 1] - RLX[k - 1], RLY[k + 1] - RLY[k - 1]
    dn = math.hypot(dx, dy)
    side_ = 1.0 if n % 2 else -1.0
    off = float(sample(RIV_HW, RLX[k], RLY[k])) + 1.0
    x, y = float(RLX[k]) - side_ * off * dy / dn, float(RLY[k]) + side_ * off * dx / dn
    if float(sample(SEA_D, x, y)) < -1.5 and PL.r(x, y) < PL.reach - 2.5:
        mangrove(x, y, 3.2, n + 20)
        grown += 1
print('MANGROVES', grown)

# thorn scrub in thickets, and the golden tussocks in drifts
SCRUB = material('kiScrub', '#7a8a46', 0.9, vary='#86964e', vary_scale=60, emission=('#7a8a46', 0.18))
scrub = []
for _ in range(6000):
    x, y = rng.uniform(-32.0, 32.0), rng.uniform(-32.0, 32.0)
    j, i = at(x, y)
    if not SAVANNA[j, i] or NOISE[j, i] < 0.55 or PL.r(x, y) > PL.reach - 2.5 or any(math.hypot(x - tx, y - ty) < tr + 2.5 for tx, ty, tr in trees):
        continue
    for _ in range(4):
        bx, by, r = x + rng.uniform(-1.2, 1.2), y + rng.uniform(-0.9, 0.9), rng.uniform(0.7, 1.1)
        scrub.append((PL.p(bx, by, ground(bx, by) + 0.4 * r), r * S, 0.7))
    if len(scrub) > 150:
        break
TUFT = [material('kiTuft', '#c9a858', 0.9, vary='#d4b464', vary_scale=60), material('kiTuftPale', '#d8c07a', 0.9, vary='#e0ca86', vary_scale=60),
        material('kiTuftGreen', '#9a9a4a', 0.9, vary='#a6a452', vary_scale=60)]
tufts_bm = [bmesh.new() for _ in TUFT]


def tuft(x, y, h, seed, green=False):
    lr = random.Random(seed)
    bm = tufts_bm[2 if green else int(lr.random() < 0.35)]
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


DRIFT = field(3.0, 7)
tufted = 0
for _ in range(40000):
    x, y = rng.uniform(-32.5, 32.5), rng.uniform(-32.5, 32.5)
    j, i = at(x, y)
    if not (SAVANNA[j, i] or BANK[j, i]) or PL.r(x, y) > PL.reach - 0.8:
        continue
    if rng.random() > (DRIFT[j, i] - 0.28) * 2.6:
        continue
    tufted += 1
    tuft(x, y, rng.uniform(0.6, 1.1), tufted, green=bool(BANK[j, i]))
    if tufted > 3200:
        break

# ------------------------------------------------------------------ the animals
ELE = material('kiElephant', '#8a827a', 0.8, vary='#7c746c', vary_scale=200, bump=0.4, bump_scale=900, emission=('#8a827a', 0.1))
ELE_DUST = material('kiElephantDust', '#9a7458', 0.85, vary='#8c6a50', vary_scale=200, emission=('#9a7458', 0.08))
IVORY = material('kiIvory', '#ece4cc', 0.5)


def elephant(x0, y0, a, s, trunk=0.0):
    """A savanna elephant drawn s of its size: the great body, high head, wide ears spread, the tusks
    curving forward, the trunk hanging and curling (trunk 1 lifted to the baobab), its legs red with dust."""
    z0 = ground(x0, y0)

    def b(mat, u, v, w, r, size=(1, 1, 1), yaw=0.0, pitch=0.0):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(mat, x, y, z0 + w * s, r * s, size, a + yaw, pitch)
    b(ELE, 0.0, 0.0, 2.15, 1.0, (1.5, 0.95, 1.0))
    b(ELE, -0.9, 0.0, 2.15, 0.9, (1.0, 0.95, 1.0))
    b(ELE, 0.8, 0.0, 2.35, 0.95, (1.0, 1.0, 1.05))
    b(ELE, 1.85, 0.0, 2.8, 0.62, (1.0, 0.9, 1.1))
    b(ELE, 1.75, 0.0, 3.2, 0.42, (1.0, 0.95, 0.8))
    for v in (-1.0, 1.0):
        b(ELE, 1.35, 0.75 * v, 2.7, 0.62, (0.2, 1.25, 1.35), 0.45 * v)
        for u in (0.9, -1.0):
            for k, w in enumerate((1.6, 1.2, 0.85, 0.55, 0.28)):
                b(ELE if w > 1.0 else ELE_DUST, u, 0.5 * v, w, 0.37 - 0.015 * k)
        pts = [local(x0, y0, a, (2.15 + 0.55 * t) * s, (0.25 + 0.06 * t) * v * s) + (z0 + (2.25 - 0.75 * t + 0.55 * t * t) * s,) for t in (0.0, 0.5, 1.0)]
        limb(part(IVORY), pts[0], pts[1], 0.09 * s, 0.065 * s)
        limb(part(IVORY), pts[1], pts[2], 0.065 * s, 0.025 * s)
    for k in range(9):
        t = k / 8.0
        if trunk:
            u, w = 2.3 + 0.9 * t, 2.5 + 1.6 * t * t
        else:
            u, w = 2.35 + 0.2 * math.sin(math.pi * t) + 0.15 * t ** 3, 2.5 - 1.95 * t
        b(ELE, u, 0.0, w, 0.23 - 0.1 * t)
    b(ELE, -1.85, 0.0, 1.7, 0.07, (1.0, 1.0, 3.0))
    b(ELE, -1.9, 0.0, 1.1, 0.08)


def coat(name, base, line):
    """A giraffe's coat: patches in `base` parted by a net of pale lines (a Voronoi's edges)."""
    mat = material(name, base, 0.8, emission=(base, 0.08))
    k = Nodes(mat)
    vor = k.n.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 1.0 / (0.55 * S)
    k.l.new(k.obj, vor.inputs['Vector'])
    col = k.ramp(vor.outputs['Distance'], [(0.04, line), (0.09, base), (1.0, base)])
    k.l.new(col, k.bsdf.inputs['Base Color'])
    return mat


GIRAFFE = coat('kiGiraffe', '#a8622c', '#eadcc0')
GIRAFFE_LEG = material('kiGiraffeLeg', '#e2d4b6', 0.8)
DARK = material('kiDark', '#2e2620', 0.7)


def giraffe(x0, y0, a, browse, s=1.35):
    """An Angolan giraffe: the long legs, the back sloping from the shoulders, the long neck reaching up
    (browse 1 stretching into a crown), the small head with its ossicones."""
    z0 = ground(x0, y0)

    def b(mat, u, v, w, r, size=(1, 1, 1), pitch=0.0):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(mat, x, y, z0 + w * s, r * s, size, a, pitch)
    b(GIRAFFE, 0.0, 0.0, 2.15, 0.5, (1.6, 0.8, 0.9), -0.18)
    b(GIRAFFE, 0.55, 0.0, 2.35, 0.48, (1.0, 0.85, 1.05))
    b(GIRAFFE, -0.6, 0.0, 2.05, 0.42, (1.0, 0.85, 1.0))
    hx, hz = 1.35 + 0.35 * browse, 4.55 + 0.25 * browse
    for k in range(9):
        t = k / 8.0
        b(GIRAFFE, 0.75 + (hx - 0.85 - 0.75) * t, 0.0, 2.6 + (hz - 0.15 - 2.6) * t, 0.27 - 0.12 * t)
    b(GIRAFFE, hx, 0.0, hz, 0.17, (1.7, 0.75, 0.85), 0.5 - 0.3 * browse)
    for v in (-1.0, 1.0):
        ox, oy = local(x0, y0, a, (hx - 0.12) * s, 0.06 * v * s)
        limb(part(DARK), (ox, oy, z0 + (hz + 0.1) * s), (ox, oy, z0 + (hz + 0.32) * s), 0.03 * s, 0.025 * s, 6)
        b(GIRAFFE, hx - 0.18, 0.15 * v, hz + 0.08, 0.06, (0.6, 1.8, 0.6))
        for u in (0.55, -0.62):
            for k in range(8):
                w = 1.95 - 0.26 * k
                b(GIRAFFE if w > 1.1 else GIRAFFE_LEG, u, 0.2 * v, w, 0.11 - 0.006 * k)
            b(DARK, u, 0.2 * v, 0.06, 0.07)
    for k in range(4):
        b(GIRAFFE, -0.95 - 0.04 * k, 0.0, 2.0 - 0.25 * k, 0.04)
    b(DARK, -1.12, 0.0, 1.05, 0.06, (1.0, 1.0, 1.8))


def stripes():
    """A zebra's stripes: black and white bands across the body (the zebras face along x), a little wavy."""
    mat = material('kiZebra', '#f0ece2', 0.8, emission=('#f0ece2', 0.06))
    k = Nodes(mat)
    wave = k.n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.inputs['Scale'].default_value = 1.0 / (0.36 * S) / 6.28
    wave.inputs['Distortion'].default_value = 1.5
    wave.inputs['Detail'].default_value = 1.0
    k.l.new(k.obj, wave.inputs['Vector'])
    col = k.ramp(wave.outputs['Fac'], [(0.45, '#f0ece2'), (0.52, '#1e1c1a'), (1.0, '#1e1c1a')])
    k.l.new(col, k.bsdf.inputs['Base Color'])
    return mat


ZEBRA = stripes()


def zebra(x0, y0, a, graze, s=1.45):
    """A plains zebra grazing: a round barrel on slim legs, the neck with its upright mane, head down to
    the grass when grazing; its stripes black and white."""
    z0 = ground(x0, y0)

    def b(mat, u, v, w, r, size=(1, 1, 1), pitch=0.0):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(mat, x, y, z0 + w * s, r * s, size, a, pitch)
    b(ZEBRA, 0.0, 0.0, 1.05, 0.4, (1.75, 0.85, 0.95))
    b(ZEBRA, 0.5, 0.0, 1.1, 0.4, (1.0, 0.85, 1.05))
    b(ZEBRA, -0.5, 0.0, 1.08, 0.38, (1.0, 0.9, 1.0))
    hx, hz = 1.15 + 0.1 * graze, 1.65 - 1.05 * graze
    for k in range(6):
        t = k / 5.0
        b(ZEBRA, 0.75 + (hx - 0.15 - 0.75) * t, 0.0, 1.35 + (hz + 0.1 - 1.35) * t * (1.0 if graze else 0.8), 0.2 - 0.05 * t)
        b(DARK, 0.72 + (hx - 0.2 - 0.72) * t, 0.0, 1.55 + (hz + 0.25 - 1.55) * t, 0.05, (1.0, 0.6, 1.3))
    b(ZEBRA, hx, 0.0, hz, 0.17, (1.6, 0.7, 0.85), 0.9 + 0.5 * graze)
    for v in (-1.0, 1.0):
        b(ZEBRA, hx - 0.12, 0.09 * v, hz + 0.22, 0.05, (0.6, 0.6, 1.8))
        for u in (0.48, -0.55):
            for k in range(5):
                b(ZEBRA, u, 0.17 * v, 0.75 - 0.15 * k, 0.085 - 0.006 * k)
            b(DARK, u, 0.17 * v, 0.05, 0.06)
    b(DARK, -0.85, 0.0, 0.8, 0.05, (1.0, 1.0, 4.0))


TURTLE = material('kiTurtle', '#3e3c38', 0.6, vary='#4a4844', vary_scale=200, emission=('#3e3c38', 0.1))


def turtle(x0, y0, a):
    """A leatherback crawling up the beach: the long ridged shell, the great fore flippers, its head."""
    z0 = ground(x0, y0)

    def b(u, v, w, r, size=(1, 1, 1), yaw=0.0):
        x, y = local(x0, y0, a, u, v)
        ball(TURTLE, x, y, z0 + w, r, size, a + yaw)
    b(0.0, 0.0, 0.3, 0.55, (1.75, 1.1, 0.55))
    b(1.05, 0.0, 0.35, 0.25, (1.2, 0.9, 0.85))
    for v in (-1.0, 1.0):
        b(0.45, 0.95 * v, 0.1, 0.35, (0.5, 1.6, 0.2), 0.5 * v)
        b(-0.85, 0.45 * v, 0.08, 0.2, (0.8, 1.0, 0.25), -0.4 * v)


def truck(x0, y0, a):
    """A game drive's open truck: its olive body and bonnet, the windscreen's frame, three tiers of bench
    seats stepping up behind, the spare wheel on the back, four wheels."""
    z0 = ground(x0, y0)

    def at_(u, v=0.0):
        return local(x0, y0, a, u, v)
    K.turned_box('truck', *at_(-0.4), 4.2, 2.0, z0 + 0.55, z0 + 1.2, a)
    K.turned_box('truck', *at_(1.95), 1.4, 1.9, z0 + 0.55, z0 + 1.5, a)
    K.turned_box('truckDark', *at_(2.66), 0.06, 1.5, z0 + 0.7, z0 + 1.35, a)       # the grille
    K.turned_box('frame', *at_(1.22, -0.92), 0.08, 0.08, z0 + 1.45, z0 + 2.15, a)
    K.turned_box('frame', *at_(1.22, 0.92), 0.08, 0.08, z0 + 1.45, z0 + 2.15, a)
    K.turned_box('frame', *at_(1.22), 0.08, 1.92, z0 + 2.1, z0 + 2.18, a)
    K.turned_box('glass', *at_(1.24), 0.03, 1.78, z0 + 1.5, z0 + 2.08, a)
    for n, u in enumerate((0.5, -0.55, -1.55)):
        K.turned_box('seat', *at_(u), 0.7, 1.9, z0 + 1.2 + 0.2 * n, z0 + 1.45 + 0.2 * n, a)
        K.turned_box('seat', *at_(u - 0.35), 0.12, 1.9, z0 + 1.45 + 0.2 * n, z0 + 2.0 + 0.2 * n, a)
    K.turned_box('tyre', *at_(-2.6), 0.3, 0.8, z0 + 0.75, z0 + 1.55, a)
    for u in (1.65, -1.4):
        for v in (-1.0, 1.0):
            wx, wy = at_(u, v)
            bmesh.ops.create_cone(part(TYRE), cap_ends=True, segments=16, radius1=0.45 * S, radius2=0.45 * S, depth=0.32 * S,
                                  matrix=Matrix.Translation(PL.p(wx, wy, z0 + 0.42)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    return z0


TYRE = material('kiTyre', '#26241f', 0.8)

for x, y, a, s, t in ((-4.2, 9.0, 0.0, 1.35, 1), (7.0, 2.0, 2.8, 1.4, 0), (4.6, 0.0, 2.6, 0.75, 0)):
    elephant(x, y, a, s, t)
giraffe(17.6, 2.6, 0.55, 1.0)
giraffe(21.5, 8.0, -2.0, 0.6)
for x, y, a, g in ((6.5, -10.0, 3.0, 1.0), (10.0, -8.0, 0.15, 0.0), (9.0, -12.5, 0.1, 1.0)):
    zebra(x, y, a, g)
TX, TY = -12.0, -15.5
for k in range(40):                               # on the beach, a little above the water
    if float(sample(SEA_D, TX, TY)) < -1.6:
        break
    TX, TY = TX + 0.15 * 0.6, TY + 0.15 * 0.8
turtle(TX, TY, math.atan2(0.8, 0.6))
k_tr = int(np.argmin(np.hypot(TKX - 13.0, TKY + 16.5)))
TRX, TRY = float(TKX[k_tr]), float(TKY[k_tr])
TRA = math.atan2(float(TKY[k_tr + 3] - TKY[k_tr - 3]), float(TKX[k_tr + 3] - TKX[k_tr - 3]))
TRZ = truck(TRX, TRY, TRA)

for mat_, els in BODIES.items():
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
for mat_, bm_ in SHAPES.items():
    finish(f'{mat_.name}Shape', bm_, mat_, smooth_all=True)
for n, (mat_, blobs) in enumerate(zip(LEAF, leaves)):
    blob_cloud(f'kiLeaves{n}', mat_, blobs, subdivisions=3)
blob_cloud('kiAcaciaCrowns', ACACIA, acacia_blobs, subdivisions=3)
blob_cloud('kiMangroves', MANGROVE, mangrove_blobs, subdivisions=3)
blob_cloud('kiScrub', SCRUB, scrub, subdivisions=2)
for n, (mat_, bm_) in enumerate(zip(TUFT, tufts_bm)):
    finish(f'kiTufts{n}', bm_, mat_, smooth_all=True)
K.build({'truck': material('kiTruck', '#6a6e3e', 0.6, vary='#62663a', vary_scale=300), 'truckDark': material('kiGrille', '#2e2e28', 0.6),
         'frame': material('kiFrameBar', '#3a3a34', 0.5), 'glass': material('kiGlass', '#9ab4c0', 0.1, transmission=0.6),
         'seat': material('kiSeat', '#7a5a3e', 0.7), 'tyre': TYRE}, 'ki')

# ------------------------------------------------------------------ the people: the driver and visitors in the truck, a ranger by it
ca_, sa_ = math.cos(TRA), math.sin(TRA)
spots = [(TRX + u * ca_ - v * sa_, TRY + u * sa_ + v * ca_, TRZ + zz) for u, v, zz in ((0.75, 0.45, 0.35), (0.25, -0.5, 0.45), (-0.8, 0.4, 0.65), (-1.8, -0.45, 0.85))]
gx_, gy_ = TRX + 0.5 * ca_ + 2.4 * sa_, TRY + 0.5 * sa_ - 2.4 * ca_
spots.append((gx_, gy_, ground(gx_, gy_)))
K.people(spots, PL.people_scale(1.5), seed=3179197)

R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')  # the sea and the river's mouth to the viewer, at the left
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('kissama')

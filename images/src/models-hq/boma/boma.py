# Boma National Park in the high-quality look (hq.py, parts.py), laid out in metres: South Sudan's
# floodplain grassland in the dry season, golden grass with green in its hollows, and across it the
# great migration, a long column of white-eared kob streaming from one side of the tile to the other,
# bunched and thinning, the bucks near black with their lyre-shaped horns, the does fawn, every one
# white-bellied and white about the eyes and ears; the trail they have trampled pale under them. A
# group of tiang grazing in front, their dark shoulder patches on rufous coats. Behind, the Boma
# plateau's hills, grassed, with rock breaking through and flat-topped acacias on their lower slopes;
# termite mounds on the plain. In front a swampy river winding across, its open channel edged with
# shallows, papyrus standing in clumps, their heads in mops of fine rays, water cabbage floating; doum
# palms on its banks, their trunks forking, each branch crowned with fans. On a track at the left a
# park vehicle, an olive pickup, two rangers standing in its bed watching the herd, one beside it.
# The kob and tiang are drawn nearly half as large again as life so they read; the people at real size.
# Run: blender -b --factory-startup -P boma.py -- boma-1024.png 1024 boma.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(891743)
PL = Plan(0.06, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: height and region grids in metres
STEP = 0.08
AXIS = np.arange(-25.6, 25.6 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]
RAD = np.hypot(GX, GY)
LEVEL = 0.0                                       # the river; the plain stands a little above it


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


def smooth_path(pts, step=0.3):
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


PLAIN = 0.75 + 0.5 * (field(4.0, 1) - 0.5) + 0.05 * np.sin(GX / 1.7) * np.sin(GY / 2.1)

# the Boma plateau's hills along the back: peaks and saddles, a gentle foot, falling away behind
CREST_Y = 18.5 + 1.5 * np.sin(GX / 7.0 + 0.4)
PEAK = (5.5 + 1.6 * np.sin(GX / 4.3 + 1.0) + 0.8 * np.sin(GX / 2.1 + 0.3)) * (1.0 - 0.45 * sstep(6.0, 17.0, np.abs(GX)))
T_ = np.clip((GY - CREST_Y + 10.0) / 10.0, 0.0, 1.0)
HILLS = PEAK * (0.5 * T_ + 0.5 * T_ * T_ * (3.0 - 2.0 * T_)) * sstep(PL.reach - 0.6, PL.reach - 10.0, RAD)
HILLS *= 1.0 + 0.12 * (field(1.6, 2) - 0.5)
HEIGHT = PLAIN + HILLS

MOUNDS = ((-15.5, 1.0, 1.3, 2.1), (-4.5, 8.5, 1.1, 1.6), (12.5, 7.5, 1.4, 2.4), (19.0, 5.0, 1.0, 1.5), (3.5, -5.5, 0.9, 1.3))
MOUND = np.zeros_like(GX)
for mx, my, mr, mh in MOUNDS:                     # termite mounds: steep, rounded, a knob or two on top
    d_ = np.hypot(GX - mx, GY - my) / mr
    MOUND = np.maximum(MOUND, mh * np.clip(1.0 - d_ * d_, 0.0, None) ** 1.3 + 0.35 * mh * np.clip(1.0 - (np.hypot(GX - mx - 0.3 * mr, GY - my) / (0.35 * mr)) ** 2, 0.0, None))
HEIGHT += MOUND

# the river: an open channel winding across the front, edged with swampy shallows, soft banks up to the plain
RIVER = smooth_path([(-29.0, -9.5), (-20.0, -13.0), (-11.0, -11.0), (-3.0, -13.5), (5.0, -15.0), (12.0, -12.0), (18.0, -14.5), (24.0, -19.5)])
RD = to_line(RIVER, GX, GY)
CHAN = 1.5 + 0.4 * np.sin(GX / 5.0 + 1.0)
MARSH = CHAN + 0.6 + 1.1 * field(2.5, 4)
BED = np.where(RD < CHAN, LEVEL - 0.25 - 0.6 * sstep(0.0, 1.8, CHAN - RD),
               np.where(RD < MARSH, LEVEL - 0.25 + 0.17 * (RD - CHAN) / (MARSH - CHAN), LEVEL - 0.08 + 0.16 * (RD - MARSH) + 0.01 * (RD - MARSH) ** 2))
HEIGHT = np.minimum(HEIGHT, BED)
WET = HEIGHT < LEVEL

# the migration's way across the plain, the park's track in from the left
KPATH = smooth_path([(-28.0, 8.0), (-19.0, 5.0), (-10.0, 3.6), (-1.0, 4.3), (8.0, 2.9), (15.0, 0.9), (21.0, -0.8), (28.0, -1.8)])
KD = to_line(KPATH, GX, GY)
NOISE = field(2.0, 3)
DRIFT = field(3.0, 5)
TRAMPLED = KD < 3.0 + 1.6 * (NOISE - 0.5)
TRACK = [(-27.0, -0.4), (-20.0, -1.4), (-14.5, -2.1), (-10.5, -2.0)]
TD_ = to_line(TRACK, GX, GY)
RUTS = (np.abs(TD_ - 0.8) < 0.3) & (GX < -10.0)
ROCK = (HILLS > 1.2) & (field(1.2, 6) > 0.6)
MARSHY = ~WET & (RD < MARSH + 1.2 + 1.5 * NOISE)
GREEN = (DRIFT < 0.42) | MARSHY                   # the grass still green in the hollows and by the water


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


def grassland():
    """The dry-season grass: gold and straw, green where it is still lush (`green`), mottled."""
    mat = material('bmGrass', '#b3a656', 0.95)
    k = Nodes(mat)
    col = k.ramp(k.noise(2.0, detail=3.0), [(0.35, '#a99a4c'), (0.5, '#b9ab5c'), (0.65, '#c4b46a')])
    col = k.mix(k.span(k.noise(0.6, detail=3.0), 0.6, 0.72, 0.0, 0.35), col, '#8f8a42')
    col = k.mix(k.span(k.attr('green'), 0.0, 1.0, 0.0, 0.85), col, '#7f9a42')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.25, detail=5.0), 0.5)
    return mat


def trampled():
    """The migration's trail: the grass trodden flat and pale, dust between."""
    mat = material('bmTrail', '#bcab76', 0.95)
    k = Nodes(mat)
    col = k.ramp(k.noise(1.0, detail=3.0), [(0.35, '#b09e68'), (0.65, '#c6b787')])
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.2, detail=4.0), 0.4)
    return mat


def water_cut():
    """The river's cut at the tile's edge: a flat, matte section of its peaty olive, darkening downward,
    lit the same whichever way a face turns."""
    mat = material('bmWaterCut', '#000000', 1.0)
    k = Nodes(mat)
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.0
    col = k.ramp(k.height(-0.9, LEVEL), [(0.0, '#46502f'), (1.0, '#68754a')])
    k.l.new(col, k.bsdf.inputs['Emission Color'])
    k.bsdf.inputs['Emission Strength'].default_value = 1.0
    return mat


WATER_CUT = water_cut()


def river_bed():
    """The river's bed: green with drowned grass in the shallows, dark peaty mud down the channel (`deep`)."""
    mat = material('bmBed', '#6a7442', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.attr('deep'), [(0.15, '#6f7a45'), (0.6, '#4a4a30'), (1.0, '#3a3826')])
    col = k.mix(k.span(k.noise(0.8, detail=3.0), 0.55, 0.7, 0.0, 0.4), col, '#5a6a38')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    return mat


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if WET[j, i]:
        return 6
    if MOUND[j, i] > 0.15:
        return 3
    if ROCK[j, i] and nz < 0.93:
        return 4
    if RUTS[j, i]:
        return 2
    if TRAMPLED[j, i] and HILLS[j, i] < 0.5 and not MARSHY[j, i]:
        return 1
    if MARSHY[j, i]:
        return 5
    return 0


def side(z, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if HEIGHT[j, i] < LEVEL:                      # under the water: its colour carried down over the bed's edge
        return 9 if z > (HEIGHT[j, i] - 0.4) * S else 7
    return 8 if z > (HEIGHT[j, i] - 0.3) * S else 7


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S,
                   [grassland(), trampled(), material('bmTrack', '#9c8660', 0.95, vary='#8d7754', vary_scale=60),
                    material('bmMound', '#8f6e4c', 0.95, vary='#7e5f40', vary_scale=120, bump=0.8, bump_scale=500),
                    material('bmRock', '#8a8172', 0.9, vary='#77705f', vary_scale=60, bump=0.7, bump_scale=300),
                    material('bmMarsh', '#5f7838', 0.95, vary='#6d8640', vary_scale=60, bump=0.6, bump_scale=600),
                    river_bed(),
                    material('bmEarthCut', '#7a6248', 0.9, vary='#6c563e'), material('bmTurfCut', '#6e6a3e', 0.9, vary='#62602f'), WATER_CUT],
                   pick, rings=360, segs=1200, side=side)
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
PX, PY = co[0::3] / S + PL.ox, co[1::3] / S + PL.oy
for name, values in (('green', np.clip(sample(GREEN.astype(float) * 0.7 + 0.3 * (HILLS > 1.0), PX, PY), 0.0, 1.0)),
                     ('deep', np.clip((LEVEL - sample(HEIGHT, PX, PY)) / 0.8, 0.0, 1.0))):
    land.data.attributes.new(name, 'FLOAT', 'POINT')
    land.data.attributes[name].data.foreach_set('value', values)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the river's water, clear and peaty
def swamp_water():
    """Clear water: the surface lets the light through, all but a little sky it mirrors, with a skin of
    olive from the swamp; inside it soaks up blue and red, so the shallows show the bed olive-brown and
    the channel dark."""
    mat = bpy.data.materials.new('bmWater')
    mat.use_nodes = True
    k = Nodes(mat)
    k.bsdf.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    k.bsdf.inputs['Roughness'].default_value = 0.1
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
    skin.inputs['Base Color'].default_value = lin('#6c7a4c')
    skin.inputs['Roughness'].default_value = 0.15
    k.l.new(ripple.outputs['Normal'], skin.inputs['Normal'])
    mx = k.n.new('ShaderNodeMixShader')
    mx.inputs[0].default_value = 0.3
    k.l.new(surface.outputs[0], mx.inputs[1])
    k.l.new(skin.outputs[0], mx.inputs[2])
    shadow = k.n.new('ShaderNodeMixShader')      # sunlight passes the clear surface whole, so the bed is lit
    k.l.new(k.n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], shadow.inputs[0])
    k.l.new(mx.outputs[0], shadow.inputs[1])
    k.l.new(k.n.new('ShaderNodeBsdfTransparent').outputs[0], shadow.inputs[2])
    out = k.n['Material Output']
    k.l.new(shadow.outputs[0], out.inputs['Surface'])
    soak = np.array([0.9, 0.55, 1.2]) / S         # what a metre of water soaks up, red, green, blue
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
wmesh = bpy.data.meshes.new('bmWater')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(swamp_water())
wmesh.materials.append(WATER_CUT)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + [1] * (len(wf) - cut_from))
wmesh.polygons.foreach_set('use_smooth', [True] * cut_from + [False] * (len(wf) - cut_from))
bpy.context.collection.objects.link(bpy.data.objects.new('bmWater', wmesh))

# ------------------------------------------------------------------ grass tussocks, in drifts; thin on the trail, none in the water
TUFT = [material('bmTuftGold', '#b8a95c', 0.9, vary='#c4b56a', vary_scale=60), material('bmTuftGreen', '#829a46', 0.9, vary='#8ea64e', vary_scale=60)]
TUFTS_BM = [bmesh.new(), bmesh.new()]


def tuft(bm, x, y, h, seed):
    """A tussock: a fountain of narrow blades from one root, arching out and over."""
    lr = random.Random(seed)
    z = ground(x, y) - 0.03
    for k in range(12):
        a = 2.0 * math.pi * k / 12 + lr.uniform(-0.25, 0.25)
        lean, length = lr.uniform(0.1, 0.5), h * lr.uniform(0.7, 1.1)
        ca, sa = math.cos(a), math.sin(a)
        mid_out, mid_up = 0.05 + 0.55 * length * math.sin(0.7 * lean), 0.55 * length * math.cos(0.7 * lean)
        tip_out, tip_up = mid_out + 0.45 * length * math.sin(1.7 * lean), mid_up + 0.45 * length * math.cos(1.7 * lean)
        base = [bm.verts.new(PL.p(x + 0.05 * ca - q * 0.04 * sa, y + 0.05 * sa + q * 0.04 * ca, z)) for q in (-1, 1)]
        mid = [bm.verts.new(PL.p(x + mid_out * ca - q * 0.028 * sa, y + mid_out * sa + q * 0.028 * ca, z + mid_up)) for q in (-1, 1)]
        tip = bm.verts.new(PL.p(x + tip_out * ca, y + tip_out * sa, z + tip_up))
        bm.faces.new((base[0], base[1], mid[1], mid[0]))
        bm.faces.new((mid[0], mid[1], tip))


KEEP = [(mx, my, mr + 0.4) for mx, my, mr, _ in MOUNDS]
TIANGS = ((-4.5, -3.0, 0.2, False), (-1.0, -4.4, 2.9, True), (2.5, -2.6, -0.3, False), (-2.8, -6.6, 3.3, False), (1.4, -7.0, 0.4, False), (5.2, -5.2, 2.8, True))   # seen side on
tufted = 0
for _ in range(40000):
    x, y = rng.uniform(-25.0, 25.0), rng.uniform(-22.0, 25.0)
    j, i = at(x, y)
    if PL.r(x, y) > PL.reach - 0.8 or HEIGHT[j, i] < LEVEL + 0.06 or MOUND[j, i] > 0.05 or RUTS[j, i] or (TD_[j, i] < 1.4 and x < -9.0) \
            or any(math.hypot(x - tx, y - ty) < 2.2 for tx, ty, _, _ in TIANGS):
        continue
    dense = float(sstep(0.35, 0.65, DRIFT[j, i])) * (0.15 if KD[j, i] < 2.6 else 1.0) * (0.5 if HILLS[j, i] > 1.0 else 1.0)
    if rng.random() > dense:
        continue
    tufted += 1
    tuft(TUFTS_BM[int(GREEN[j, i] or rng.random() < 0.2)], x, y, rng.uniform(0.45, 0.85), tufted)
    if tufted >= 2600:
        break
for n, (mat_, bm_t) in enumerate(zip(TUFT, TUFTS_BM)):
    finish(f'bmTufts{n}', bm_t, mat_, smooth_all=True)

# ------------------------------------------------------------------ papyrus in clumps in the shallows, water cabbage floating
PAPYRUS = [material('bmPapyrus', '#5f8a2e', 0.7, vary='#6c9634', vary_scale=60, sss=0.1), material('bmPapyrusHead', '#7fa23c', 0.7, vary='#8cae46', vary_scale=60, sss=0.1)]
for mat_ in PAPYRUS:
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.2
STEMS, HEADS = bmesh.new(), bmesh.new()


def papyrus(x, y, n, seed):
    """A clump of papyrus: three-sided stems rising from the shallows, leaning out, each topped with a
    mop of fine rays."""
    lr = random.Random(seed)
    for _ in range(n):
        a, d = lr.uniform(0.0, 2.0 * math.pi), lr.uniform(0.0, 0.9)
        bx, by = x + d * math.cos(a), y + d * math.sin(a)
        h, lean = lr.uniform(1.8, 2.8), lr.uniform(0.1, 0.5) * (0.4 + d)
        tx, ty, tz = bx + lean * math.cos(a), by + lean * math.sin(a), LEVEL + h
        z0 = min(ground(bx, by), LEVEL) - 0.1
        ring0 = [STEMS.verts.new(PL.p(bx + 0.05 * math.cos(2 * math.pi * q / 3), by + 0.05 * math.sin(2 * math.pi * q / 3), z0)) for q in range(3)]
        ring1 = [STEMS.verts.new(PL.p(tx + 0.03 * math.cos(2 * math.pi * q / 3), ty + 0.03 * math.sin(2 * math.pi * q / 3), tz)) for q in range(3)]
        for q in range(3):
            STEMS.faces.new((ring0[q], ring0[(q + 1) % 3], ring1[(q + 1) % 3], ring1[q]))
        for r_ in range(20):                      # the head: rays out and over, like a burst mop
            ra = 2.0 * math.pi * r_ / 20 + lr.uniform(-0.2, 0.2)
            up = lr.uniform(-0.4, 0.9)
            length = lr.uniform(0.45, 0.7)
            ex, ey = math.cos(ra) * math.cos(up) * length, math.sin(ra) * math.cos(up) * length
            ez = math.sin(up) * length - 0.12
            w = 0.035
            b0 = HEADS.verts.new(PL.p(tx - w * math.sin(ra), ty + w * math.cos(ra), tz))
            b1 = HEADS.verts.new(PL.p(tx + w * math.sin(ra), ty - w * math.cos(ra), tz))
            tip = HEADS.verts.new(PL.p(tx + ex, ty + ey, tz + ez))
            HEADS.faces.new((b0, b1, tip))


clumps = []
for _ in range(6000):
    x, y = rng.uniform(-25.0, 25.0), rng.uniform(-23.0, -3.0)
    j, i = at(x, y)
    if PL.r(x, y) > PL.reach - 2.4 or not (CHAN[j, i] + 0.4 < RD[j, i] < MARSH[j, i] + 0.6) or NOISE[j, i] < 0.45:
        continue
    if any(math.hypot(x - cx, y - cy) < 1.5 for cx, cy in clumps):
        continue
    clumps.append((x, y))
    papyrus(x, y, rng.randint(7, 12), len(clumps))
    if len(clumps) >= 30:
        break
finish('bmPapyrusStems', STEMS, PAPYRUS[0], smooth_all=True)
finish('bmPapyrusHeads', HEADS, PAPYRUS[1], smooth_all=True)
floats, rafts = [], 0
for _ in range(3000):                             # water cabbage in a few rafts on the still water by the edges
    x, y = rng.uniform(-25.0, 25.0), rng.uniform(-23.0, -3.0)
    j, i = at(x, y)
    if not WET[j, i] or RD[j, i] < CHAN[j, i] - 0.4 or DRIFT[j, i] < 0.6 or PL.r(x, y) > PL.reach - 2.0 or rafts >= 14:
        continue
    rafts += 1
    for _ in range(7):
        floats.append((PL.p(x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), LEVEL + 0.03), rng.uniform(0.25, 0.4) * S, 0.3))
blob_cloud('bmCabbage', material('bmCabbage', '#7c9e3c', 0.6, vary='#8aae46', vary_scale=200), floats, subdivisions=1)

# ------------------------------------------------------------------ flat-topped acacias, doum palms by the river, bushes
BARK = material('bmBark', '#4f4237', 0.9, vary='#5e5044', vary_scale=200)
CROWN = [material('bmAcacia', '#6a8a3a', 0.9, vary='#78963f', vary_scale=60), material('bmAcaciaDark', '#55732f', 0.9, vary='#5f7d34', vary_scale=60)]
for mat_ in CROWN:
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.2
WOOD = bmesh.new()
crowns = [[], []]


def limb(x0, y0, z0, x1, y1, z1, r0, r1, sides=6):
    """A tapering branch from one point to another."""
    a = math.atan2(y1 - y0, x1 - x0)
    rings_ = []
    for (x, y, z), r in (((x0, y0, z0), r0), ((x1, y1, z1), r1)):
        rings_.append([WOOD.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / sides) * math.sin(a), y - r * math.cos(2 * math.pi * k / sides) * math.cos(a),
                                           z + r * math.sin(2 * math.pi * k / sides))) for k in range(sides)])
    for k in range(sides):
        WOOD.faces.new((rings_[0][k], rings_[0][(k + 1) % sides], rings_[1][(k + 1) % sides], rings_[1][k]))


def trunk(x, y, z0, z1, r0, r1, sides=7):
    rings_ = [[WOOD.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / sides), y + r * math.sin(2 * math.pi * k / sides), z)) for k in range(sides)]
              for z, r in ((z0 - 0.3, r0), (z1, r1))]
    for k in range(sides):
        WOOD.faces.new((rings_[0][k], rings_[0][(k + 1) % sides], rings_[1][(k + 1) % sides], rings_[1][k]))


def acacia(x, y, h, w, seed):
    """A flat-topped acacia: a short trunk forking into spreading limbs, the crown a wide flat umbrella."""
    lr = random.Random(seed)
    z0 = ground(x, y)
    fork = z0 + 0.4 * h
    trunk(x, y, z0, fork, 0.26, 0.2)
    for k in range(3):
        a = 2.0 * math.pi * k / 3 + lr.uniform(-0.4, 0.4)
        ex, ey = x + 0.45 * w * math.cos(a), y + 0.45 * w * math.sin(a)
        limb(x, y, fork - 0.1, ex, ey, z0 + 0.86 * h, 0.17, 0.08)
    for _ in range(26):
        a, d = lr.uniform(0.0, 2.0 * math.pi), w * math.sqrt(lr.random()) * 0.75
        r = lr.uniform(0.4, 0.55) * w
        crowns[lr.random() < 0.3].append((PL.p(x + d * math.cos(a), y + d * math.sin(a), z0 + h - 0.15 * r + 0.15 * (1.0 - d / w)), r * S, 0.32))


for n, (x, y, h, w) in enumerate(((-17.0, 12.5, 5.8, 3.4), (-7.0, 11.0, 6.2, 3.6), (6.0, 12.0, 5.4, 3.2), (15.5, 9.0, 6.4, 3.6), (-19.5, 7.0, 5.0, 2.8))):
    acacia(x, y, h, w, n)
    KEEP.append((x, y, 1.0))

FAN = [material('bmFan', '#7a9a4a', 0.75, vary='#86a654', vary_scale=60, sss=0.08), material('bmFanDry', '#a8955c', 0.85, vary='#b3a066', vary_scale=60)]
for mat_ in FAN:
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.2
FANS = [bmesh.new(), bmesh.new()]


def fan_leaf(bm, x, y, z, a, tilt, size):
    """A doum palm's fan: a pleated half-disc on its stalk, facing out and up."""
    ca, sa = math.cos(a), math.sin(a)
    sx, sy, sz = x + 0.5 * size * ca, y + 0.5 * size * sa, z + 0.25 * size * math.sin(tilt)
    centre = bm.verts.new(PL.p(sx, sy, sz))
    rim_ = []
    for q in range(13):
        th = math.radians(-75.0 + 150.0 * q / 12)
        r = size * (1.0 if q % 2 == 0 else 0.82)
        lx, lz = r * math.cos(th), r * math.sin(th)
        out = lx * math.cos(tilt)
        up = lx * math.sin(tilt) + lz * 0.35
        side_ = lz
        rim_.append(bm.verts.new(PL.p(sx + out * ca - side_ * sa, sy + out * sa + side_ * ca, sz + up + (0.04 if q % 2 else -0.04) * size)))
    for p, q in zip(rim_, rim_[1:]):
        bm.faces.new((centre, p, q))
    stalk = bm.verts.new(PL.p(x, y, z))
    bm.faces.new((stalk, rim_[0], centre))


def doum(x, y, h, seed):
    """A doum palm: a grey trunk forking once or twice, each branch crowned with stiff fans, dead ones hanging."""
    lr = random.Random(seed)
    z0 = ground(x, y)
    fork = z0 + 0.45 * h
    trunk(x, y, z0, fork, 0.24, 0.2)
    tops = []
    for s_ in (-1, 1):
        a = lr.uniform(0.0, 2.0 * math.pi) if s_ < 0 else tops[0][3] + math.pi + lr.uniform(-0.5, 0.5)
        spread = lr.uniform(1.2, 2.0)
        tx, ty, tz = x + spread * math.cos(a), y + spread * math.sin(a), z0 + h * lr.uniform(0.85, 1.0)
        limb(x, y, fork - 0.1, tx, ty, tz, 0.18, 0.15)
        tops.append((tx, ty, tz, a))
    for tx, ty, tz, a in tops:
        for f in range(12):
            fa = 2.0 * math.pi * f / 12 + lr.uniform(-0.2, 0.2)
            fan_leaf(FANS[0], tx, ty, tz, fa, lr.uniform(0.2, 0.9), lr.uniform(0.9, 1.2))
        for f in range(5):
            fa = 2.0 * math.pi * f / 5 + lr.uniform(-0.3, 0.3)
            fan_leaf(FANS[1], tx, ty, tz - 0.3, fa, -lr.uniform(0.9, 1.3), lr.uniform(0.8, 1.0))


for n, (x, y, h) in enumerate(((-18.5, -7.0, 10.0), (15.5, -9.0, 10.5), (19.0, -8.0, 9.0))):
    doum(x, y, h, 100 + n)
    KEEP.append((x, y, 2.2))

thickets = 0
for _ in range(400):                              # thickets of bush, by the termite mounds and up the hills' foot
    x, y = rng.uniform(-22.0, 22.0), rng.uniform(-6.0, 22.0)
    j, i = at(x, y)
    if PL.r(x, y) > PL.reach - 3.5 or KD[j, i] < 4.5 or WET[j, i] or MARSHY[j, i] or any(math.hypot(x - kx, y - ky) < kr + 1.5 for kx, ky, kr in KEEP):
        continue
    if HILLS[j, i] < 0.6 and min(math.hypot(x - mx, y - my) for mx, my, _, _ in MOUNDS) > 4.0:
        continue
    thickets += 1
    for _ in range(rng.randint(2, 4)):
        bx, by = x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6)
        z, r = ground(bx, by), rng.uniform(0.6, 1.0)
        for _ in range(4):
            crowns[1].append((PL.p(bx + rng.uniform(-0.5, 0.5), by + rng.uniform(-0.5, 0.5), z + 0.45 * r), r * S, 0.7))
    if thickets >= 9:
        break
for n, (mat_, blobs) in enumerate(zip(CROWN, crowns)):
    blob_cloud(f'bmCrowns{n}', mat_, blobs, subdivisions=2)
finish('bmWood', WOOD, BARK, smooth_all=True)
for n, (mat_, bm_f) in enumerate(zip(FAN, FANS)):
    finish(f'bmFans{n}', bm_f, mat_, smooth_all=True)

ROCKS = bmesh.new()
for _ in range(3000):                             # rock breaking through on the hills
    x, y = rng.uniform(-22.0, 22.0), rng.uniform(8.0, 24.0)
    j, i = at(x, y)
    if not ROCK[j, i] or PL.r(x, y) > PL.reach - 1.2 or rng.random() > 0.3:
        continue
    r = rng.uniform(0.4, 1.1)
    z = ground(x, y)
    bm_r = bmesh.ops.create_icosphere(ROCKS, subdivisions=1, radius=r * S)
    for v in bm_r['verts']:
        v.co = Vector((v.co.x * rng.uniform(0.8, 1.25), v.co.y * rng.uniform(0.8, 1.25), v.co.z * 0.55)) + PL.p(x, y, z + 0.1 * r)
finish('bmRocks', ROCKS, material('bmBoulder', '#8c8475', 0.9, vary='#7a7364', vary_scale=200, bump=0.6, bump_scale=600))

# ------------------------------------------------------------------ the animals: the kob column, the tiang
KOB_DARK = material('bmKobDark', '#3b2c22', 0.7, vary='#46352a', vary_scale=200)
KOB_TAN = material('bmKobTan', '#7e6040', 0.7, vary='#886846', vary_scale=200)
WHITE = material('bmKobWhite', '#efe9dc', 0.7)
HOOF = material('bmHoof', '#262220', 0.6)
TIANG = material('bmTiang', '#714a2e', 0.65, vary='#7b5233', vary_scale=200)
TIANG_DARK = material('bmTiangDark', '#3a2c2c', 0.65)
TIANG_LEG = material('bmTiangLeg', '#b48a55', 0.7)
HORN = material('bmHorn', '#2c2622', 0.5)
PARTS = {m.name: [] for m in (KOB_DARK, KOB_TAN, WHITE, HOOF, TIANG, TIANG_DARK, TIANG_LEG)}
HORNS = bmesh.new()
KS = 1.45                                         # half as large again as life, near enough, so they read


def put(mat, x, y, z, yaw, lx, ly, lz, r, squat=1.0):
    """A blob of an animal at (lx, ly, lz) metres in its own frame, facing `yaw`."""
    c, s = math.cos(yaw), math.sin(yaw)
    PARTS[mat.name].append((PL.p(x + (lx * c - ly * s) * KS, y + (lx * s + ly * c) * KS, z + lz * KS), r * KS * S, squat))


def horn(x, y, z, yaw, pts, r0, r1):
    """A horn: a tapering tube along points in the animal's frame."""
    c, s = math.cos(yaw), math.sin(yaw)
    rings_ = []
    for n, (lx, ly, lz) in enumerate(pts):
        r = (r0 + (r1 - r0) * n / (len(pts) - 1)) * KS
        cx, cy = x + (lx * c - ly * s) * KS, y + (lx * s + ly * c) * KS
        rings_.append([HORNS.verts.new(PL.p(cx - r * math.cos(2 * math.pi * q / 5) * s + r * math.sin(2 * math.pi * q / 5) * c,
                                            cy + r * math.cos(2 * math.pi * q / 5) * c + r * math.sin(2 * math.pi * q / 5) * s, z + lz * KS)) for q in range(5)])
    for a, b in zip(rings_, rings_[1:]):
        for q in range(5):
            HORNS.faces.new((a[q], a[(q + 1) % 5], b[(q + 1) % 5], b[q]))


def legs(coat, x, y, z, yaw, front, back, top, gait, lower=None):
    """Four legs, swinging as it walks: upper in the coat, lower in `lower`, dark hooves."""
    for lx, ph in ((front, gait), (back, gait + math.pi)):
        for s_ in (-1, 1):
            swing = 0.13 * math.sin(ph + (0.0 if s_ < 0 else math.pi))
            for n in range(5):
                t = n / 4
                lz = top - (top - 0.06) * t
                mat_ = coat if n < 2 else (lower or coat)
                put(HOOF if n == 4 else mat_, x, y, z, yaw, lx + swing * t, 0.1 * s_, lz, 0.062 - 0.008 * n, 1.3)


def kob(x, y, yaw, male, gait, graze):
    """A white-eared kob walking: a buck near black, a doe fawn; white belly, white about the eyes, white ears."""
    z = ground(x, y)
    coat = KOB_DARK if male else KOB_TAN
    for lx, lz, r, sq in ((-0.42, 0.8, 0.22, 0.95), (-0.12, 0.8, 0.24, 0.92), (0.2, 0.84, 0.23, 1.0)):
        put(coat, x, y, z, yaw, lx, 0.0, lz, r, sq)
    put(WHITE, x, y, z, yaw, -0.14, 0.0, 0.66, 0.17, 0.55)
    put(WHITE, x, y, z, yaw, -0.62, 0.0, 0.86, 0.06)
    if graze:
        for lx, lz, r in ((0.42, 0.72, 0.11), (0.55, 0.48, 0.09), (0.62, 0.26, 0.085)):
            put(coat, x, y, z, yaw, lx, 0.0, lz, r, 1.2)
        put(coat, x, y, z, yaw, 0.68, 0.0, 0.14, 0.05)
        for s_ in (-1, 1):
            put(WHITE, x, y, z, yaw, 0.6, 0.075 * s_, 0.37, 0.035, 1.6)
        head = (0.6, 0.34)
    else:
        for lx, lz, r, sq in ((0.4, 1.0, 0.115, 1.3), (0.5, 1.16, 0.1, 1.0), (0.62, 1.2, 0.085, 1.0)):
            put(coat, x, y, z, yaw, lx, 0.0, lz, r, sq)
        put(coat, x, y, z, yaw, 0.74, 0.0, 1.14, 0.05)
        put(WHITE, x, y, z, yaw, 0.67, 0.0, 1.23, 0.05, 0.8)
        put(WHITE, x, y, z, yaw, 0.45, 0.0, 1.03, 0.065, 0.8)
        for s_ in (-1, 1):
            put(WHITE, x, y, z, yaw, 0.55, 0.08 * s_, 1.31, 0.035, 1.6)
        head = (0.58, 1.27)
    legs(coat, x, y, z, yaw, 0.25, -0.42, 0.66, gait)
    if male:                                      # lyre-shaped horns: back, out, then up and forward at the tips
        hx, hz = head
        for s_ in (-1, 1):
            pts = []
            for n in range(7):
                t = n / 6
                pts.append((hx - 0.16 * math.sin(math.pi * t * 0.85) + 0.05 * t * t, s_ * (0.045 + 0.08 * math.sin(math.pi * t * 0.8)), hz + 0.46 * t))
            horn(x, y, z, yaw, pts, 0.028, 0.01)


def tiang(x, y, yaw, graze, gait):
    """A tiang: high-shouldered, its back sloping down to the rump; rufous, dark patches on the shoulders
    and thighs and down the long face, the lower legs tawny; ringed horns curving back."""
    z = ground(x, y)
    for lx, lz, r, sq in ((-0.5, 0.98, 0.25, 0.95), (-0.15, 1.06, 0.28, 0.92), (0.25, 1.16, 0.27, 1.0)):
        put(TIANG, x, y, z, yaw, lx, 0.0, lz, r, sq)
    for lx, lz in ((0.27, 1.02), (-0.5, 0.86)):
        for s_ in (-1, 1):
            put(TIANG_DARK, x, y, z, yaw, lx, 0.12 * s_, lz, 0.16, 1.2)
    if graze:
        neck = ((0.52, 0.9, 0.13), (0.66, 0.6, 0.1), (0.74, 0.34, 0.09))
        face = ((0.8, 0.18, 0.06),)
        head = (0.72, 0.48)
    else:
        neck = ((0.5, 1.36, 0.13), (0.62, 1.52, 0.11))
        face = ((0.78, 1.5, 0.07), (0.9, 1.4, 0.055))
        head = (0.66, 1.62)
    for lx, lz, r in neck:
        put(TIANG, x, y, z, yaw, lx, 0.0, lz, r, 1.2)
    for lx, lz, r in face:
        put(TIANG_DARK, x, y, z, yaw, lx, 0.0, lz, r)
    legs(TIANG_DARK, x, y, z, yaw, 0.28, -0.5, 0.82, gait, TIANG_LEG)
    hx, hz = head
    for s_ in (-1, 1):
        horn(x, y, z, yaw, [(hx - 0.2 * t * t, s_ * (0.05 + 0.06 * t), hz + 0.3 * t - 0.05 * t * t) for t in (k / 5 for k in range(6))], 0.03, 0.012)


# the column: bunched and thinning along the way, every animal clear of the next
ARC = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(KPATH, axis=0).T))])
herd = []
for _ in range(30000):
    k = rng.randrange(len(KPATH) - 1)
    (ax, ay), (bx, by) = KPATH[k], KPATH[k + 1]
    tx_, ty_ = (bx - ax), (by - ay)
    tl = math.hypot(tx_, ty_)
    tx_, ty_ = tx_ / tl, ty_ / tl
    width = 1.5 + 1.1 * math.sin(ARC[k] / 6.5 + 0.7) ** 2
    bunch = 0.45 + 0.55 * math.sin(ARC[k] / 4.3) ** 2
    if rng.random() > bunch:
        continue
    o = rng.gauss(0.0, width * 0.55)
    x, y = ax - ty_ * o + tx_ * rng.uniform(0.0, tl), ay + tx_ * o + ty_ * rng.uniform(0.0, tl)
    j, i = at(x, y)
    if PL.r(x, y) > PL.reach - 2.2 or WET[j, i] or MOUND[j, i] > 0.0 or any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in KEEP):
        continue
    if any(math.hypot((x - hx) * tx_ + (y - hy) * ty_, ((x - hx) * -ty_ + (y - hy) * tx_) * 1.9) < 2.5 for hx, hy, _ in herd):
        continue
    graze = abs(o) > 1.6 * width and rng.random() < 0.5
    yaw = math.atan2(ty_, tx_) + (rng.uniform(-1.5, 1.5) if graze else rng.uniform(-0.2, 0.2))
    herd.append((x, y, yaw))
    kob(x, y, yaw, rng.random() < 0.55, rng.uniform(0.0, 2.0 * math.pi), graze)
    if len(herd) >= 135:
        break
for x, y, yaw, graze in TIANGS:
    tiang(x, y, yaw, graze, rng.uniform(0.0, 2.0 * math.pi))
for mat_ in (KOB_DARK, KOB_TAN, WHITE, HOOF, TIANG, TIANG_DARK, TIANG_LEG):    # each body one smooth, fused shape
    mb = bpy.data.metaballs.new(f'{mat_.name}Body')
    mb.resolution = mb.render_resolution = 0.0016
    for c, r, squat in PARTS[mat_.name]:
        el = mb.elements.new(type='ELLIPSOID')
        el.co = c
        el.radius = 1.6 * r
        el.size_z = squat
    mb.materials.append(mat_)
    bpy.context.collection.objects.link(bpy.data.objects.new(f'{mat_.name}Body', mb))
finish('bmHorns', HORNS, HORN, smooth_all=True)

# ------------------------------------------------------------------ the park vehicle on its track, the rangers
MATS = {'body': material('bmPickup', '#5c6a3e', 0.45, coat=0.4), 'glass': material('bmGlass', '#2a3236', 0.1, coat=0.8),
        'dark': material('bmTrim', '#25262a', 0.6), 'lamp': material('bmLamp', '#ecebe4', 0.2), 'door': material('bmDoorPanel', '#e9e6da', 0.5),
        'tyre': material('bmTyre', '#1f1f21', 0.85)}


def frame(x, y, z, *turns):
    m = Matrix.Translation(Vector((*PL.xy(x, y), G + z * S)))
    for t in turns:
        m = m @ t
    return m @ Matrix.Translation(Vector((0.0, 0.0, -G)))


def build_at(m, make):
    """Builds make(kit) about the origin, then moves it all by m."""
    before = set(bpy.data.objects)
    kit = Kit(PL)
    make(kit)
    kit.build(MATS)
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = m @ ob.matrix_world


def pickup(kit):
    """A pickup: the cab forward, an open bed behind with a roll bar, a white panel on the doors."""
    kit.box('body', -2.5, -0.95, 2.4, 0.95, 0.5, 1.15)
    kit.box('body', 1.05, -0.9, 2.4, 0.9, 1.15, 1.35)
    kit.box('body', -0.45, -0.92, 1.05, 0.92, 1.15, 2.05)
    kit.box('glass', -0.35, -0.94, 0.95, 0.94, 1.45, 1.95)
    kit.box('glass', 1.03, -0.8, 1.09, 0.8, 1.42, 1.95)
    kit.box('door', 0.0, -0.955, 0.8, 0.955, 0.75, 1.1)
    for s_ in (-1, 1):
        kit.box('body', -2.5, s_ * 0.88 - 0.035, -0.45, s_ * 0.88 + 0.035, 1.15, 1.55)
        kit.box('dark', -0.65, s_ * 0.85 - 0.04, -0.57, s_ * 0.85 + 0.04, 1.15, 2.15)
        kit.box('lamp', 2.38, s_ * 0.65 - 0.14, 2.44, s_ * 0.65 + 0.14, 1.0, 1.15)
    kit.box('body', -2.5, -0.95, -2.43, 0.95, 1.15, 1.55)
    kit.box('dark', -0.65, -0.85, -0.57, 0.85, 2.07, 2.15)
    kit.box('dark', 2.38, -0.95, 2.52, 0.95, 0.5, 0.78)
    kit.box('dark', -2.58, -0.95, -2.48, 0.95, 0.5, 0.72)
    for x in (-1.6, 1.55):
        for y in (-0.88, 0.88):
            along = Matrix.Translation(PL.p(x, y, 0.42)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
            lathe(f'bmWheel{x}{y}', MATS['tyre'], [(0.42 * S, -0.15 * S), (0.42 * S, 0.15 * S), (0.0, 0.15 * S)], (0.0, 0.0, 0.0), segs=16, matrix=along)


VX, VY, VA = -11.5, -2.0, 0.15
build_at(frame(VX, VY, ground(VX, VY), Matrix.Rotation(VA, 4, 'Z')), pickup)


def on_truck(lx, ly):
    return VX + lx * math.cos(VA) - ly * math.sin(VA), VY + lx * math.sin(VA) + ly * math.cos(VA)


BESIDE = on_truck(0.6, -1.5)
spots = [(*on_truck(-1.3, 0.35), ground(VX, VY) + 1.15), (*on_truck(-1.9, -0.3), ground(VX, VY) + 1.15), (*BESIDE, ground(*BESIDE))]
K.people(spots, PL.people_scale(1.0), seed=891743)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('boma')

# Moraine Lake in the high-quality look (hq.py, parts.py), laid out in metres: the foot of the glacial
# lake in Banff National Park, its water a vivid opaque turquoise with a soft sheen, pale over the
# gravel shallows, deeper out from the shores, faintly mirroring the scree, the cliff and the spruces
# (the scree and cliff traced along the camera's line, the spruces' spires laid out from the side
# shores). At the back the foot of the Valley of the Ten Peaks, a low cliff of grey-brown beds cut flat
# on top like a museum model, gullied, snow lying in three gullies, pale streaked scree fans running
# down into the water with boulders rolled to their feet. At the front left the Rockpile, a heap of
# angular grey quartzite boulders, its trail crossing the outlet on a footbridge and climbing to a
# viewpoint on top; at the outlet a jam of bleached drift logs; on the right shore a dock with canoes
# moored in yellow, green, blue and white, and canoes out on the lake trailing small fading wakes;
# spruce forest down both shores, shorter toward the front. Visitors on the viewpoint, the trail, the
# bridge and the dock, paddlers in the canoes, at real size. The Ten Peaks themselves are left out; the
# Rockpile is drawn lower and nearer the dock than it stands, the lake shorter, the spruces lower.
# Run: blender -b --factory-startup -P moraine-lake.py -- moraine-lake-1024.png 1024 moraine-lake.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(72895)
PL = Plan(0.046, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: height and region grids in metres
STEP = 0.1
AXIS = np.arange(-38.0, 38.0 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]
LEVEL = 0.0


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smax(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.maximum(a, b) + h * h * k / 4.0


def spline(pts, step):
    """A Catmull-Rom curve through the points, about `step` metres between samples."""
    ends = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for k in range(1, len(ends) - 2):
        p0, p1, p2, p3 = ends[k - 1:k + 3]
        n = max(2, int(math.dist(p1, p2) / step))
        for m in range(n):
            t = m / n
            out.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                    + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def line_field(pts):
    """The distance from each grid point to a line of points, and how far along it (0 to 1) the nearest
    point lies."""
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    run = np.concatenate([[0.0], np.cumsum(seg)])
    best = np.full(GX.shape, 1e9)
    along = np.zeros(GX.shape)
    for k, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
        dx, dy = bx - ax, by - ay
        t = np.clip(((GX - ax) * dx + (GY - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.hypot(GX - ax - t * dx, GY - ay - t * dy)
        near = d < best
        best = np.where(near, d, best)
        along = np.where(near, (run[k] + t * seg[k]) / run[-1], along)
    return best, along


# the shores: left, right and front, each sloping on down under the water as the lake's bed
wig = 1.2 * np.sin(GY / 6.3) + 0.6 * np.sin(GY / 2.9 + 1.0)
left = 0.3 * (-GX - 21.0 + wig)
right = 0.3 * (GX - 23.0 + 1.2 * np.sin(GY / 5.1 + 2.0) + 0.6 * np.sin(GY / 2.3))
front = 0.28 * (-GY - 9.0 + 1.0 * np.sin(GX / 4.7) + 0.5 * np.sin(GX / 2.1 + 1.0))
raw = smax(smax(left, right, 3.0), front, 3.0)
GROUND = np.where(raw > 0.0, 3.6 * (1.0 - np.exp(-raw / 3.6)), np.maximum(raw, -5.0)) + 0.15 * np.sin(GX / 1.7 + GY / 2.3) * (raw > 0.3)

# the outlet, flowing out under the log jam toward the front
OUTLET_D, OUTLET_T = line_field(spline([(6.0, -6.0), (6.5, -14.0), (5.0, -22.0), (5.5, -30.0), (4.0, -40.0)], 0.5))
GROUND = np.minimum(GROUND, -0.9 + 0.55 * np.maximum(0.0, OUTLET_D - (3.4 - 1.4 * OUTLET_T)))

# the Rockpile: a mound under its boulders, flattened for the viewpoint on top
PILE = (-14.0, -13.5)
PILE_Q = np.hypot((GX - PILE[0]) / 11.0, (GY - PILE[1]) / 8.5)
TOP = 8.5
MOUND = np.where(PILE_Q < 1.0, TOP * np.clip(1.0 - PILE_Q ** 2, 0.0, 1.0) ** 0.6, -6.0 * (PILE_Q - 1.0))   # falling away outside, so the lake keeps its bed
GROUND = smax(GROUND, np.minimum(MOUND, TOP - 0.8), 1.0)

# the foot of the Valley of the Ten Peaks: a low cliff of layered rock across the back, cut flat on top,
# gullied, with pale scree fans running down into the lake
WALL_TOP = 8.0
CLIFF_Y = 25.5 + 1.2 * np.sin(GX / 7.0) + 0.6 * np.sin(GX / 3.1 + 1.0)
WALL_GULLIES = [(-19.0, 2.6, 2.4), (-10.5, 2.2, 1.8), (-2.5, 3.0, 2.6), (5.5, 2.4, 2.0), (13.0, 2.8, 2.4), (20.5, 2.2, 1.8)]
RUNNELS = 0.4 * (0.5 + 0.5 * np.sin(GX / 0.9 + 1.5 * np.sin(GX / 3.7))) ** 3           # small runnels all down the face
RECESS = RUNNELS.copy()
for gx_, w, d in WALL_GULLIES:
    RECESS = np.maximum(RECESS, d * np.clip(1.0 - np.abs(GX - gx_) / w, 0.0, 1.0) ** 0.8)
INTO = GY - CLIFF_Y - RECESS                      # metres into the cliff from its top edge
WBEDS = [(0.6, 0.45, 0.55), (1.1, -0.2, 0.42), (0.4, 0.6, 0.7), (0.9, 0.0, 0.5), (1.5, -0.35, 0.62), (0.5, 0.5, 0.38), (1.2, 0.1, 0.58),
         (0.8, -0.25, 0.46), (1.6, 0.3, 0.66), (0.7, 0.0, 0.5)]                       # thickness, how far it stands out, its shade
WBED_TOPS = np.concatenate([[0.0], np.cumsum([b[0] for b in WBEDS])])
WSTAND = np.array([b[1] for b in WBEDS])


def wall_bed(X, z):
    """Which bed of the cliff lies at height z, the beds dipping gently along it."""
    return np.clip(np.searchsorted(WBED_TOPS, WALL_TOP - z + 0.3 * np.sin(X / 9.0)) - 1, 0, len(WBEDS) - 1)


zone = INTO > -5.0
cliff = np.full(GX[zone].shape, -9.0)
for z in np.arange(0.05, WALL_TOP + 0.01, 0.05):
    stand = WSTAND[wall_bed(GX[zone], z)]
    cliff = np.where(INTO[zone] > -0.42 * (WALL_TOP - z) - stand, z, cliff)
WALL = np.full(GX.shape, -9.0)
WALL[zone] = cliff
FOOT = CLIFF_Y - 0.42 * WALL_TOP                  # where the face meets the lake
FAN = np.minimum(1.4 - 0.55 * (FOOT - GY), 2.0)   # a talus apron all along the foot
STREAK = 0.5 + 0.5 * np.sin(GX / 0.7 + 2.0 * np.sin(GX / 2.3))
for n, (gx_, w, d) in enumerate(WALL_GULLIES):    # and a scree fan out of each gully, streaked down its fall line
    apex = 25.5 + 1.2 * math.sin(gx_ / 7.0) + 0.6 * math.sin(gx_ / 3.1 + 1.0) + 0.5 * d
    cone = 4.9 - 0.6 * np.hypot(GX - gx_, np.maximum(apex - GY, 0.0))
    fall = np.arctan2(GX - gx_, apex - GY + 0.5)
    STREAK = np.where(cone > FAN, 0.5 + 0.5 * np.sin(fall * 15.0 + 3.0 * np.sin(fall * 4.0 + n)), STREAK)
    FAN = np.maximum(FAN, cone)
SNOWY = np.zeros_like(GX)                         # snow lying in three of the gullies and on one fan's head
for gx_, w, d in (WALL_GULLIES[1], WALL_GULLIES[3], WALL_GULLIES[4]):
    SNOWY = np.maximum(SNOWY, np.clip(1.3 - 2.6 * np.abs(GX - gx_) / w, 0.0, 1.0))
GROUND = np.maximum(GROUND, np.maximum(WALL, FAN))

# the trail: in from the lodge, over the outlet by the bridge, round and up the Rockpile
PATH_LINE = spline([(22.0, -24.5), (14.0, -22.0), (10.0, -20.5), (1.0, -20.5), (-3.0, -21.5), (-7.0, -20.0), (-7.5, -16.5), (-10.5, -15.0),
                    (-12.8, -13.5)], 0.4)
PATH_D, _ = line_field(PATH_LINE)
BRIDGE = (0.5, 10.5, -20.5, 1.3)                  # x from, x to, y, deck height


def blur(grid, cells):
    """A box blur `cells` either way, run twice: softens the risers under the beds that stand out, which
    the tile's mesh can't draw straight up."""
    for _ in range(2):
        for axis in (0, 1):
            pad = np.pad(grid, [(cells, cells) if a == axis else (0, 0) for a in (0, 1)], mode='edge')
            run = np.cumsum(pad, axis=axis)
            run = np.concatenate([np.zeros_like(run.take([0], axis=axis)), run], axis=axis)
            grid = (run.take(range(2 * cells + 1, run.shape[axis]), axis=axis) - run.take(range(0, run.shape[axis] - 2 * cells - 1), axis=axis)) / (2 * cells + 1)
    return grid


HEIGHT = np.where(INTO > -9.0, blur(GROUND, 3), GROUND) - 0.05 * sstep(0.8, 0.3, PATH_D)
ROCKY = np.maximum(WALL, FAN) > -0.3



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


def H(X, Y):
    return max(ground(X, Y), LEVEL)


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


def shore():
    """The ground from its attributes: grey-tan gravel by the water (`beach`), the dark needle-strewn
    floor of the forest (`forest`), grass and moss between."""
    mat = material('mlGround', '#5f6b3c', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.noise(3.0), [(0.3, '#56633a'), (0.7, '#6f7a45')])
    col = k.mix(k.span(k.attr('forest'), 0.0, 1.0, 0.0, 0.85), col, '#4d5538')
    col = k.mix(k.span(k.noise(1.2, detail=5.0), 0.55, 0.65, 0.0, 0.5), col, '#5a4c38')
    gravel = k.ramp(k.noise(0.4, detail=5.0), [(0.3, '#8f8778'), (0.7, '#aaa192')])
    mx = k.n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    k.l.new(k.attr('beach'), mx.inputs['Factor'])
    k.l.new(col, mx.inputs[6])
    k.l.new(gravel, mx.inputs[7])
    k.l.new(mx.outputs[2], k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.3, detail=5.0), 0.35)
    return mat


def water():
    """Glacial water, opaque with rock flour (the ground's `deep`): pale green over the gravel shallows,
    the vivid turquoise, then a deeper blue; a soft sheen in patches, and the shores faintly mirrored
    (`mirror`: how strong, `mirrored`: dark spruce, olive shore, the cliff's grey-brown or pale scree)."""
    mat = material('mlWater', '#1fb0c8', 0.12)
    mat.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.2
    k = Nodes(mat)
    col = k.ramp(k.attr('deep'), [(0.0, '#86d2bd'), (0.04, '#3cbcb6'), (0.12, '#0aaec2'), (0.4, '#06a8c2'), (1.0, '#0897b4')])
    col = k.mix(k.span(k.noise(7.0, detail=2.0), 0.52, 0.7, 0.0, 0.3), col, '#46c4d0')
    mirror = k.ramp(k.attr('mirrored'), [(0.0, '#1c3a2a'), (0.5, '#3f5a3a'), (0.75, '#5a534b'), (1.0, '#8f897f')])
    mx = k.n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    k.l.new(k.attr('mirror'), mx.inputs['Factor'])
    k.l.new(col, mx.inputs[6])
    k.l.new(mirror, mx.inputs[7])
    k.l.new(mx.outputs[2], k.bsdf.inputs['Base Color'])
    k.bump(k.noise(2.0, detail=2.0), 0.04)
    return mat

def path():
    mat = material('mlPath', '#b3a994', 0.95)
    k = Nodes(mat)
    k.l.new(k.ramp(k.noise(0.6), [(0.3, '#a89e89'), (0.7, '#bdb39f')]), k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.25, detail=4.0), 0.3)
    return mat


ROCK = material('mlRock', '#958f85', 0.85, vary='#7c776f', vary_scale=40.0, bump=0.6)


def cliff_rock():
    """The cliff: beds of grey-brown limestone and shale each their own shade, worked out from the height
    as the beds lie; from the ground's attributes darker down the runnels (`gully`), pale scree streaked down its fall line in the fans (`fan`,
    `streak`), snow lying in the gullies (`snow`), the cut top the grey of the tile's cut side."""
    mat = material('mlCliff', '#6b6257', 0.9)
    k = Nodes(mat)
    pos = k.n.new('ShaderNodeSeparateXYZ')
    k.l.new(k.obj, pos.inputs[0])
    total = WBED_TOPS[-1]
    depth = k.n.new('ShaderNodeMath')            # how far down the beds, 0 at the cut top, 1 at the last bed's foot
    depth.operation = 'MULTIPLY_ADD'
    k.l.new(pos.outputs['Z'], depth.inputs[0])
    depth.inputs[1].default_value = -1.0 / (S * total)
    depth.inputs[2].default_value = (WALL_TOP + G / S) / total
    along = k.n.new('ShaderNodeMath')
    along.operation = 'MULTIPLY'
    k.l.new(pos.outputs['X'], along.inputs[0])
    along.inputs[1].default_value = 1.0 / (9.0 * S)
    sine = k.n.new('ShaderNodeMath')
    sine.operation = 'SINE'
    k.l.new(along.outputs[0], sine.inputs[0])
    dip = k.n.new('ShaderNodeMath')              # the beds dipping gently along the cliff
    dip.operation = 'MULTIPLY_ADD'
    k.l.new(sine.outputs[0], dip.inputs[0])
    dip.inputs[1].default_value = 0.3 / total
    k.l.new(depth.outputs[0], dip.inputs[2])
    beds = k.n.new('ShaderNodeValToRGB')
    beds.color_ramp.interpolation = 'CONSTANT'
    dark, pale = lin('#544d45'), lin('#85796a')
    shades = [tuple(a + (b - a) * (shade - 0.38) / 0.32 for a, b in zip(dark, pale)) for _, _, shade in WBEDS]
    els = beds.color_ramp.elements
    els[0].position, els[0].color = 0.0, shades[0]
    els[1].position, els[1].color = WBED_TOPS[1] / total, shades[1]
    for top, shade in zip(WBED_TOPS[2:-1], shades[2:]):
        els.new(top / total).color = shade
    k.l.new(dip.outputs[0], beds.inputs['Fac'])
    col = beds.outputs['Color']
    col = k.mix(k.span(k.noise(1.0), 0.3, 0.7, 0.0, 0.35), col, '#4c463f')
    col = k.mix(k.span(k.attr('gully'), 0.2, 1.0, 0.0, 0.45), col, '#47413b')
    scree = k.ramp(k.noise(0.5, detail=5.0), [(0.3, '#9d968a'), (0.7, '#b3ac9f')])
    scree = k.mix(k.span(k.attr('streak'), 0.55, 1.0, 0.0, 0.55), scree, '#7f786d')
    mx = k.n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    k.l.new(k.attr('fan'), mx.inputs['Factor'])
    k.l.new(col, mx.inputs[6])
    k.l.new(scree, mx.inputs[7])
    col = k.mix(k.attr('top'), mx.outputs[2], '#7a7268')
    snow = k.n.new('ShaderNodeMath')
    snow.operation = 'MULTIPLY'
    k.l.new(k.attr('snow'), snow.inputs[0])
    k.l.new(k.span(k.noise(0.9, detail=4.0), 0.44, 0.52), snow.inputs[1])
    lying = k.n.new('ShaderNodeSeparateXYZ')     # snow lies where the rock faces up: on the ledges and the gully floors
    k.l.new(k.n.new('ShaderNodeNewGeometry').outputs['Normal'], lying.inputs[0])
    flat = k.n.new('ShaderNodeMath')
    flat.operation = 'MULTIPLY'
    k.l.new(snow.outputs[0], flat.inputs[0])
    k.l.new(k.span(lying.outputs['Z'], 0.3, 0.6), flat.inputs[1])
    col = k.mix(flat.outputs[0], col, '#eef1f4')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.4, detail=6.0), 0.5)
    return mat

def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if z < (LEVEL + 0.02) * S:
        return 1
    j, i = at(X, Y)
    if PATH_D[j, i] < 0.6:
        return 2
    if ROCKY[j, i]:
        return 6
    return 3 if PILE_Q[j, i] < 1.0 else 0


def side(z, x, y):
    X, Y = plan_of(x, y)
    if H(X, Y) < LEVEL + 0.02:
        return 4
    return 7 if ROCKY[at(X, Y)] else 5


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [shore(), water(), path(), ROCK, material('mlWaterCut', '#1395b4', 0.2), material('mlEarthCut', '#5a4b3c', 0.9, vary='#4a3e32'),
                                                         cliff_rock(), material('mlRockCut', '#7a7268', 0.9, vary='#655e56')],
                   pick, rings=380, segs=1200, side=side)
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
PX, PY, PZ = co[0::3] / S + PL.ox, co[1::3] / S + PL.oy, (co[2::3] - G) / S
GV = sample(HEIGHT, PX, PY)
FANV = sample(FAN, PX, PY)
for name, values in (('deep', np.clip((LEVEL - GV) / 4.0, 0.0, 1.0)),
                     ('beach', np.clip(1.0 - (GV - LEVEL) / 0.6, 0.0, 1.0) * (GV > LEVEL - 0.05)),
                     ('forest', np.clip((GV - 1.2) / 1.0, 0.0, 1.0) * (sample(PILE_Q, PX, PY) > 1.1)),
                     ('fan', np.clip((FANV - sample(WALL, PX, PY)) / 1.2 + 0.5, 0.0, 1.0)),
                     ('top', np.clip((PZ - WALL_TOP + 0.3) / 0.25, 0.0, 1.0)),
                     ('gully', sample(RUNNELS, PX, PY) / 0.4),
                     ('streak', sample(STREAK, PX, PY)),
                     ('snow', sample(SNOWY, PX, PY) * np.clip((PZ - 3.8) / 0.5, 0.0, 1.0) * np.clip((WALL_TOP - 0.3 - PZ) / 0.4, 0.0, 1.0))):
    land.data.attributes.new(name, 'FLOAT', 'POINT')
    land.data.attributes[name].data.foreach_set('value', values)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the Rockpile's boulders, angular and grey, clear of the trail
boulders = bmesh.new()


def boulder(bm, x, y, size, z):
    pts = []
    for _ in range(10):
        a, b = rng.uniform(0.0, 2.0 * math.pi), rng.uniform(-0.9, 0.9)
        r = size * rng.uniform(0.6, 1.0)
        pts.append(PL.p(x + r * math.cos(a) * math.sqrt(1 - b * b), y + r * math.sin(a) * math.sqrt(1 - b * b), z + 0.7 * r * b))
    hull = bmesh.ops.convex_hull(bm, input=[bm.verts.new(p) for p in pts])
    bmesh.ops.delete(bm, geom=list({v for v in hull['geom_interior'] + hull['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')


placed = []
for _ in range(9000):
    x, y = PILE[0] + rng.uniform(-14.0, 14.0), PILE[1] + rng.uniform(-11.0, 11.0)
    j, i = at(x, y)
    q, d = PILE_Q[j, i], PATH_D[j, i]
    size = rng.uniform(0.8, 1.8) if q < 0.75 else rng.uniform(1.0, 2.6)
    if q < 1.15 and d > size + 0.6 and math.hypot(x - PILE[0] + 1.5, y - PILE[1]) > 3.2 and PL.r(x, y) < PL.reach - size - 0.5 \
            and all(math.hypot(x - p, y - q_) > 0.75 * (size + s) for p, q_, s in placed) and len(placed) < 260:
        placed.append((x, y, size))
        boulder(boulders, x, y, size, ground(x, y) + 0.1 * size)
finish('mlBoulders', boulders, ROCK, bevel=0.0, segments=1)

# ------------------------------------------------------------------ boulders rolled to the foot of the scree fans
screes = bmesh.new()
fallen = []
for _ in range(6000):
    x, y = rng.uniform(-26.0, 26.0), rng.uniform(14.0, 24.0)
    j, i = at(x, y)
    size = rng.uniform(0.4, 1.0)
    if FAN[j, i] > WALL[j, i] and -0.3 < HEIGHT[j, i] < 1.6 and PL.r(x, y) < PL.reach - size - 0.5 \
            and all(math.hypot(x - p, y - q_) > 1.5 * (size + s) for p, q_, s in fallen) and len(fallen) < 45:
        fallen.append((x, y, size))
        boulder(screes, x, y, size, ground(x, y) + 0.1 * size)
finish('mlScreeBoulders', screes, ROCK, bevel=0.0, segments=1)

# ------------------------------------------------------------------ the log jam at the outlet, bleached and tangled
logs = bmesh.new()
for n in range(70):
    t = rng.uniform(0.0, 1.0)
    cx, cy = 6.3 + rng.uniform(-3.5, 3.5), -8.0 - 9.0 * t + rng.uniform(-1.0, 1.0)
    yaw = rng.uniform(-0.6, 0.6) + (math.pi / 2 if rng.random() < 0.2 else 0.0)
    length, r = rng.uniform(4.0, 10.0), rng.uniform(0.18, 0.36)
    z = -0.05 + rng.choice((0.0, 0.0, 0.35, 0.7)) + rng.uniform(0.0, 0.15)
    pitch = rng.uniform(-0.12, 0.12)
    m = Matrix.Translation(PL.p(cx, cy, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.pi / 2 + pitch, 4, 'Y')
    bmesh.ops.create_cone(logs, cap_ends=True, cap_tris=False, segments=8, radius1=r * S, radius2=r * 0.8 * S, depth=length * S, matrix=m)
finish('mlLogs', logs, material('mlLog', '#b9b1a2', 0.8, vary='#8f887c', vary_scale=80.0, bump=0.4), bevel=0.0, segments=1)

# ------------------------------------------------------------------ the footbridge over the outlet and the dock with its canoes
WOOD = material('mlWood', '#7a5a3c', 0.8, vary='#5e442e', vary_scale=120.0, bump=0.3)
x0, x1, by, deck = BRIDGE
wood = bmesh.new()
PL.box(wood, x0, by - 0.8, x1, by + 0.8, deck, deck + 0.15)
for x in np.linspace(x0, x1, 6):
    for s in (-0.75, 0.75):
        PL.box(wood, x - 0.07, by + s - 0.07, x + 0.07, by + s + 0.07, min(-0.5, ground(x, by + s)), deck + 1.05)
for s in (-0.75, 0.75):
    PL.box(wood, x0, by + s - 0.05, x1, by + s + 0.05, deck + 0.95, deck + 1.05)
DOCK = (16.5, -11.0, -1.0, 0.45)                  # x, y from, y to, deck height
dx_, dy0, dy1, dz = DOCK
PL.box(wood, dx_ - 1.1, dy0, dx_ + 1.1, dy1, dz, dz + 0.12)
for y in np.linspace(dy0 + 0.5, dy1, 5):
    for s in (-1.0, 1.0):
        PL.box(wood, dx_ + s - 0.08, y - 0.08, dx_ + s + 0.08, y + 0.08, -0.8, dz + 0.25)
finish('mlWoodwork', wood, WOOD, bevel=0.0, segments=1)

CANOE_COLOURS = [material(f'mlCanoe{n}', c, 0.45) for n, c in enumerate(('#e3b23c', '#3d8c5c', '#2e6fae', '#ece8de'))]
INSIDE = material('mlCanoeInside', '#b48c5a', 0.7)


def canoe(name, x, y, yaw, colour):
    """A canoe 5 m long: a hull swept up at bow and stern, its open top drawn as the wooden inside."""
    bm = bmesh.new()
    rings = []
    for n in range(17):
        u = -1.0 + 2.0 * n / 16
        w = max(0.04, 0.43 * (1.0 - abs(u) ** 2.2) ** 0.7)
        d = 0.34 - 0.08 * u ** 4
        top = 0.26 + 0.12 * u ** 4
        rings.append([bm.verts.new((2.6 * u, sx * w, top - dd * d)) for sx, dd in ((-1.0, 0.0), (-0.82, 0.6), (0.0, 1.0), (0.82, 0.6), (1.0, 0.0))])
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
        f = bm.faces.new((a[4], a[0], b[0], b[4]))
        f.material_index = 1
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    bmesh.ops.transform(bm, matrix=Matrix.Translation(PL.p(x, y, LEVEL)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(S, 4), verts=bm.verts)
    ob = finish(name, bm, colour, bevel=0.0, segments=1)
    ob.data.materials.append(INSIDE)


for n, (s, y) in enumerate(((-1.0, -9.5), (-1.0, -6.5), (-1.0, -3.5), (1.0, -8.5), (1.0, -5.0))):
    canoe(f'mlMoored{n}', dx_ + s * 1.75, y, math.pi / 2 + rng.uniform(-0.05, 0.05), CANOE_COLOURS[n % 4])
AFLOAT = [(-3.0, 3.5, 0.4, 2), (9.0, 8.0, -0.9, 1), (-11.0, 9.0, 1.2, 0)]
for n, (x, y, yaw, c) in enumerate(AFLOAT):
    canoe(f'mlCanoe{n}', x, y, yaw, CANOE_COLOURS[c])
WAKE = material('mlWake', '#eef7f6', 0.3)         # soft ripples: clear at their edges and fading out behind
wk = Nodes(WAKE)
uvw = wk.n.new('ShaderNodeSeparateXYZ')
wk.l.new(wk.n.new('ShaderNodeTexCoord').outputs['UV'], uvw.inputs[0])
centred = wk.n.new('ShaderNodeMath')
centred.operation = 'MULTIPLY_ADD'
wk.l.new(uvw.outputs['X'], centred.inputs[0])
centred.inputs[1].default_value, centred.inputs[2].default_value = 2.0, -1.0
edge = wk.n.new('ShaderNodeMath')
edge.operation = 'ABSOLUTE'
wk.l.new(centred.outputs[0], edge.inputs[0])
across = wk.span(edge.outputs[0], 0.0, 1.0, 0.85, 0.0)
fading = wk.n.new('ShaderNodeMath')
fading.operation = 'MULTIPLY'
wk.l.new(across, fading.inputs[0])
wk.l.new(wk.span(uvw.outputs['Y'], 0.0, 1.0, 1.0, 0.0), fading.inputs[1])
foam = wk.n.new('ShaderNodeMixShader')
wk.l.new(fading.outputs[0], foam.inputs[0])
wk.l.new(wk.n.new('ShaderNodeBsdfTransparent').outputs[0], foam.inputs[1])
wk.l.new(wk.bsdf.outputs[0], foam.inputs[2])
wk.l.new(foam.outputs[0], wk.n['Material Output'].inputs['Surface'])
wakes = bmesh.new()
wake_uv = wakes.loops.layers.uv.new('UVMap')


def ripple(x0, y0, a, length, w0, w1):
    """A strip of wake from (x0, y0) heading `a`, widening from w0 to w1 as it fades."""
    ux, uy = math.cos(a), math.sin(a)
    rows = []
    for t in np.linspace(0.0, 1.0, 9):
        cx_, cy_, w = x0 + ux * length * t, y0 + uy * length * t, w0 + (w1 - w0) * t
        rows.append((t, wakes.verts.new(PL.p(cx_ - uy * w / 2, cy_ + ux * w / 2, LEVEL + 0.03)), wakes.verts.new(PL.p(cx_ + uy * w / 2, cy_ - ux * w / 2, LEVEL + 0.03))))
    for (t0, a0, b0), (t1, a1, b1) in zip(rows, rows[1:]):
        face = wakes.faces.new((a0, b0, b1, a1))
        for loop, uv in zip(face.loops, ((0.0, t0), (1.0, t0), (1.0, t1), (0.0, t1))):
            loop[wake_uv].uv = uv


for x, y, yaw, _ in AFLOAT:
    fx, fy = math.cos(yaw), math.sin(yaw)
    ripple(x - 2.4 * fx, y - 2.4 * fy, yaw + math.pi, 5.0, 0.5, 0.9)          # the churned track straight behind
    for turn in (-1.0, 1.0):                      # a V opening behind the stern, and a ripple off the bow
        ripple(x - 2.2 * fx, y - 2.2 * fy, yaw + math.pi + turn * 0.33, 9.0, 0.35, 1.3)
        ripple(x + 2.5 * fx, y + 2.5 * fy, yaw + turn * 1.2, 2.2, 0.3, 0.6)
finish('mlWakes', wakes, WAKE, bevel=0.0, segments=1)

# ------------------------------------------------------------------ spruce forest down both shores, shorter toward the front
TIERS, RING = 7, 9
tv, tf = [], []


def add_spruce(x, y, h, lean):
    """A narrow spire of drooping tiers on a short trunk, as Engelmann spruces grow."""
    base = ground(x, y)
    for t in range(TIERS):
        z_top = base + h * (0.32 + 0.68 * (1.0 - t / TIERS))
        z_low = base + h * (0.18 + 0.68 * (1.0 - (t + 1) / TIERS))
        rr = h * 0.2 * (0.35 + 0.65 * (t + 1) / TIERS)
        apex = len(tv)
        tv.append((x + lean[0] * (z_top - base), y + lean[1] * (z_top - base), z_top))
        for k in range(RING):
            a = 2.0 * math.pi * (k + 0.5 * (t % 2)) / RING
            jag = rr * rng.uniform(0.85, 1.1)
            tv.append((x + jag * math.cos(a) + lean[0] * (z_low - base), y + jag * math.sin(a) + lean[1] * (z_low - base), z_low))
        for k in range(RING):
            tf.append((apex, apex + 1 + k, apex + 1 + (k + 1) % RING))
        tf.append(tuple(apex + 1 + k for k in range(RING))[::-1])


spots = []
for _ in range(30000):
    x, y = rng.uniform(-37.0, 37.0), rng.uniform(-37.0, 37.0)
    j, i = at(x, y)
    h = (6.0 + 7.0 * sstep(-30.0, 10.0, y)) * rng.uniform(0.8, 1.15)
    if PL.r(x, y) + 0.22 * h > PL.reach - 0.4 or HEIGHT[j, i] < 0.9 or PILE_Q[j, i] < 1.15 or PATH_D[j, i] < 2.2 or OUTLET_D[j, i] < 5.0:
        continue
    if -9.0 < x < 22.0 and y > -30.0 or -28.0 < x < -1.0 and y < -9.0 or abs(x - dx_) < 6.0 and y > -16.0 or ROCKY[j, i] or INTO[j, i] > -8.0:
        continue                                  # keep the dock, the bridge and the log jam in view
    if all(math.hypot(x - p, y - q) > 2.6 for p, q, _ in spots) and len(spots) < 300:
        spots.append((x, y, h))
for x, y, h in spots:
    add_spruce(x, y, h, (rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02)))
mesh = bpy.data.meshes.new('mlSpruces')
mesh.from_pydata([tuple(PL.p(x, y, z)) for x, y, z in tv], [], tf)
mesh.update()
for p in mesh.polygons:
    p.use_smooth = False
spruce = bpy.data.objects.new('mlSpruces', mesh)
bpy.context.collection.objects.link(spruce)
NEEDLES = material('mlSpruce', '#2b4a33', 0.85, vary='#385a3f', vary_scale=25.0, bump=0.4)
NEEDLES.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = lin('#2b4a33')
NEEDLES.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.35      # light through the boughs: no black holes under the tiers
spruce.data.materials.append(NEEDLES)
trunks = bmesh.new()
for x, y, h in spots:
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=6, radius1=0.035 * h * S, radius2=0.02 * h * S, depth=0.3 * h * S,
                          matrix=Matrix.Translation(PL.p(x, y, ground(x, y) + 0.15 * h)))
finish('mlTrunks', trunks, material('mlBark', '#5c4a3a', 0.9), bevel=0.0, segments=1)

# ------------------------------------------------------------------ the shores mirrored faintly in the still water: each water cell traced
# up along the camera's line, reflected, to the first spruce, shore or rock it meets inside the tile
TREES = np.full(GX.shape, -9.0)
for x, y, h in spots:
    j, i = at(x, y)
    n = int(0.2 * h / STEP) + 1
    sl = (slice(max(0, j - n), j + n + 1), slice(max(0, i - n), i + n + 1))
    TREES[sl] = np.maximum(TREES[sl], ground(x, y) + h - 4.1 * np.hypot(GX[sl] - x, GY[sl] - y))
TOPS = np.where(np.hypot(GX - PL.ox, GY - PL.oy) < PL.reach, np.maximum(HEIGHT, TREES), -9.0)
ROCKISH = (ROCKY | (PILE_Q < 1.1)).astype(float)
wj, wi = np.nonzero(HEIGHT < LEVEL)
met = np.full(wj.shape, 99.0)
kind = np.zeros(wj.shape)
for d in np.arange(0.15, 20.0, 0.15):
    qj = np.clip(np.round(wj + 0.978 * d / STEP).astype(int), 0, len(AXIS) - 1)
    qi = np.clip(np.round(wi + 0.208 * d / STEP).astype(int), 0, len(AXIS) - 1)
    hit = (TOPS[qj, qi] > LEVEL + 0.445 * d) & (met > 90.0)
    met[hit] = d
    kind[hit] = np.where(TREES[qj, qi] > HEIGHT[qj, qi], 0.0, np.where((WALL[qj, qi] > -0.5) & (WALL[qj, qi] >= FAN[qj, qi]), 0.75, 0.5 + 0.5 * ROCKISH[qj, qi]))[hit]
MIRROR = np.zeros_like(GX)
MIRRORED = np.zeros_like(GX)
MIRROR[wj, wi] = np.where(kind > 0.8, 0.45, 0.55) * np.exp(-met / 25.0)
MIRRORED[wj, wi] = kind
SPIRES = np.zeros_like(GX)                        # the spruces' dark spires, mirrored out from the side shores
WET = HEIGHT < LEVEL
for x, y, h in spots:
    j, i = at(x, y)
    n = int(8.0 / STEP)
    sl = (slice(max(0, j - n), j + n + 1), slice(max(0, i - n), i + n + 1))
    wy, wx = np.nonzero(WET[sl])
    if len(wy) == 0:
        continue
    sx, sy = GX[sl][wy, wx], GY[sl][wy, wx]
    near = np.argmin(np.hypot(sx - x, sy - y))
    gap = math.hypot(sx[near] - x, sy[near] - y)
    nx, ny = (sx[near] - x) / gap, (sy[near] - y) / gap
    out = (GX[sl] - sx[near]) * nx + (GY[sl] - sy[near]) * ny
    aside = np.abs((GX[sl] - sx[near]) * ny - (GY[sl] - sy[near]) * nx)
    spire = (out > -0.5) * np.clip(1.6 - 1.6 * aside / (0.2 * h * np.clip(1.0 - out / (0.55 * h), 0.01, 1.0)), 0.0, 1.0)
    SPIRES[sl] = np.maximum(SPIRES[sl], spire * np.clip(1.2 - gap / 10.0, 0.0, 1.0))
SPIRES = 0.65 * blur(SPIRES, 1) * WET
MIRRORED = np.where(SPIRES > MIRROR, 0.0, MIRRORED)
MIRROR = np.maximum(MIRROR, SPIRES)
for name, grid in (('mirror', MIRROR), ('mirrored', MIRRORED)):
    land.data.attributes.new(name, 'FLOAT', 'POINT')
    land.data.attributes[name].data.foreach_set('value', sample(grid, PX, PY))

# ------------------------------------------------------------------ visitors: the viewpoint, the trail, the bridge, the dock, the canoes
people = []
for x, y in ((-12.0, -12.6), (-13.4, -11.9), (-11.2, -14.0), (-14.6, -13.8)):
    people.append((x, y, ground(x, y)))
for f in (0.45, 0.78):
    x, y = PATH_LINE[int(f * (len(PATH_LINE) - 1))]
    people.append((x, y, ground(x, y)))
people += [(4.5, by + 0.2, deck + 0.15), (6.0, by - 0.3, deck + 0.15), (dx_ + 0.3, -2.5, dz + 0.12), (dx_ - 0.4, -4.0, dz + 0.12)]
for x, y, yaw, _ in AFLOAT:
    people.append((x + 0.9 * math.cos(yaw), y + 0.9 * math.sin(yaw), LEVEL - 0.55))
    people.append((x - 1.4 * math.cos(yaw), y - 1.4 * math.sin(yaw), LEVEL - 0.55))
K.people(people, PL.people_scale(1.0), seed=72895)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the lake turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('moraine-lake')

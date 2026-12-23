# The Lençóis Maranhenses in the high-quality look (hq.py, parts.py), laid out in metres: the dunes of
# the Maranhão coast filling the tile, sunlit ivory sand, three barchanoid ridges of linked crescents,
# each with a gentle windward back lined with wind ripples meeting a steep shaded slip face along a
# knife-edge crest, the horns of the crescents reaching downwind; the rain's lagoons lie in the crescent
# bays and the troughs between, clear water over sandy floors, pale green at the shore through turquoise
# to deep blue, a band of wet sand round each one. Visitors walk a crest, their footprints trailing
# behind them, and wade at a lagoon's edge, at real size. The dunes are drawn closer together than they
# stand, the ripples coarser.
# Run: blender -b --factory-startup -P lencois-maranhenses.py -- lencois-maranhenses-1024.png 1024 lencois-maranhenses.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(248333)
PL = Plan(0.045, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: a height grid in metres
LEVEL = 2.2                                       # the lagoons' water
STEP = 0.1
AXIS = np.arange(-35.0, 35.0 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]
CREST_R = 0.08                                    # how round the knife-edge crest is


def crest_line(i, Y):
    """Ridge i's crest: linked crescents, their bays set back upwind, their horns pointing downwind (+x),
    lower at the horns; returns the crest's x and height at Y."""
    x0, phase, top = ((-21.0, 3.0, 9.4), (9.0, 19.0, 10.2), (39.0, 7.0, 9.2))[i]
    s = np.sqrt(np.sin(math.pi * (Y - phase) / 32.0) ** 2 + 0.002)
    return x0 - 7.0 * s ** 0.7 + 1.5 * np.sin(Y / 23.0 + i), top * (0.5 + 0.5 * s) + 0.5 * np.sin(Y / 7.3 + 2.0 * i)


def ridge_height(i):
    """The ridge's surface over the grid: the crest less the distance from it, steep on the lee (+x) side,
    gentle on the windward."""
    ys = np.arange(-48.0, 48.01, 0.3)
    xs, hs = crest_line(i, ys)
    best = np.full(GX.shape, 1e9)
    crest = np.zeros(GX.shape)
    lee = np.zeros(GX.shape, dtype=bool)
    for k in range(len(ys) - 1):
        ax, ay, dx, dy = xs[k], ys[k], xs[k + 1] - xs[k], ys[k + 1] - ys[k]
        t = np.clip(((GX - ax) * dx + (GY - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.hypot(GX - ax - t * dx, GY - ay - t * dy)
        near = d < best
        best = np.where(near, d, best)
        crest = np.where(near, hs[k] + (hs[k + 1] - hs[k]) * t, crest)
        lee = np.where(near, dx * (GY - ay) - dy * (GX - ax) < 0, lee)
    return crest - np.where(lee, 0.8, 0.4) * (np.sqrt(best * best + CREST_R * CREST_R) - CREST_R)


def smax(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.maximum(a, b) + h * h * k / 4.0


SAND = -1.6 + 0.3 * np.sin(GX / 5.1 + GY / 6.7) + 3.9 * np.maximum(0.0, np.sin(GY / 10.0 + 0.8 * np.sin(GX / 13.0))) ** 3
for i in range(3):
    SAND = smax(SAND, ridge_height(i), 1.2)
SLOPE_X = np.gradient(SAND, STEP, axis=1)         # rising to the east on the windward backs


def sample(grid, X, Y):
    """Bilinear lookup of a grid at plan points (arrays or numbers)."""
    fx = np.clip((np.asarray(X) - AXIS[0]) / STEP, 0.0, len(AXIS) - 1.001)
    fy = np.clip((np.asarray(Y) - AXIS[0]) / STEP, 0.0, len(AXIS) - 1.001)
    i, j = fx.astype(int), fy.astype(int)
    u, v = fx - i, fy - j
    return (grid[j, i] * (1 - u) * (1 - v) + grid[j, i + 1] * u * (1 - v) + grid[j + 1, i] * (1 - u) * v + grid[j + 1, i + 1] * u * v)


def sand_height(X, Y):
    return float(sample(SAND, X, Y))


def H(X, Y):
    return max(sand_height(X, Y), LEVEL)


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

    def ripples(self, period):
        """Wind ripples `period` metres apart, their lines running north-south, wavering."""
        wave = self.n.new('ShaderNodeTexWave')
        wave.bands_direction = 'X'
        wave.inputs['Scale'].default_value = 2.0 * math.pi / (20.0 * period * S)
        wave.inputs['Distortion'].default_value = 6.0
        wave.inputs['Detail'].default_value = 1.0
        wave.inputs['Detail Scale'].default_value = 0.4
        self.l.new(self.obj, wave.inputs['Vector'])
        return wave.outputs['Fac']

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
    """Sunlit ivory quartz sand from the ground's attributes: fine ripple lines over the windward backs
    (`wind`), the slip faces (`lee`) a warmer shade, the troughs (`low`) warmer still, wet and darker in a
    thin band round each lagoon (`wet`)."""
    mat = material('lmSand', '#f5e6c4', 0.95)
    k = Nodes(mat)
    wave = k.ripples(0.9)
    wind = k.attr('wind')
    col = k.ramp(k.noise(7.0), [(0.35, '#f5e3bd'), (0.65, '#faeed3')])
    col = k.mix(k.span(k.attr('low'), 0.0, 1.0, 0.0, 0.75), col, '#eed19e')
    col = k.mix(k.times(k.span(wave, 0.08, 0.0, 0.0, 0.8), wind), col, '#e2c799')
    col = k.mix(k.span(k.attr('lee'), 0.0, 1.0, 0.0, 0.55), col, '#e0c394')
    col = k.mix(k.attr('wet'), col, '#c9a979')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.times(wave, wind), 0.15)
    return mat


def lagoon():
    """Clear rainwater over a sandy floor (the ground's `deep`, how far below the water the floor lies):
    the sand showing through at the shore, pale green, turquoise, then deep blue; a little sky in it."""
    mat = material('lmLagoon', '#3fb5b0', 0.03)
    k = Nodes(mat)
    col = k.ramp(k.attr('deep'), [(0.0, '#dcd5a8'), (0.05, '#a8dcbc'), (0.22, '#3fc0b4'), (0.5, '#1a98ac'), (1.0, '#157a96')])
    sky = k.n.new('ShaderNodeValue')
    sky.outputs[0].default_value = 0.1
    k.l.new(k.mix(sky.outputs[0], col, '#d4ebf3'), k.bsdf.inputs['Base Color'])
    return mat


def pick(z, nz, x, y):
    return 1 if z < (LEVEL + 0.02) * S else 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [sand(), lagoon(), material('lmLagoonCut', '#2b9fb0', 0.2)], pick, rings=380, segs=1200,
                   side=lambda z, x, y: 2 if H(*plan_of(x, y)) < LEVEL + 0.02 else 0)
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
PX, PY = co[0::3] / S + PL.ox, co[1::3] / S + PL.oy
h = sample(SAND, PX, PY)
gx = sample(SLOPE_X, PX, PY)
wet = np.clip(1.0 - (h - LEVEL) / 0.3, 0.0, 1.0) * (h > LEVEL - 0.1)
top = np.hypot(co[0::3], co[1::3]) < PLINTH_R - 0.015          # the top, not the cut side
for name, values in (('deep', np.clip((LEVEL - h) / 2.4, 0.0, 1.0)),
                     ('wind', np.clip((gx - 0.08) / 0.15, 0.0, 1.0) * (1.0 - wet) * top),
                     ('lee', np.clip((-gx - 0.35) / 0.25, 0.0, 1.0) * top),
                     ('low', np.clip((LEVEL + 2.2 - h) / 2.2, 0.0, 1.0)),
                     ('wet', wet)):
    land.data.attributes.new(name, 'FLOAT', 'POINT')
    land.data.attributes[name].data.foreach_set('value', values)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ visitors: a line along a crest, their footprints behind them
ys = np.arange(-12.0, 22.0, 0.05)
cx, ch = crest_line(1, ys)
walk = [(float(cx[n]), float(ys[n]), float(ch[n])) for n in (40, 100, 160)]
prints = bmesh.new()
for n, y in enumerate(np.arange(-5.0, 22.0, 0.65)):
    q = int((y - ys[0]) / 0.05)
    side = 0.13 if n % 2 else -0.13
    fx, fy = float(cx[q]) - 0.35 + side, float(y)
    ring = [prints.verts.new(PL.p(fx + 0.1 * math.cos(a), fy + 0.17 * math.sin(a), sand_height(fx + 0.1 * math.cos(a), fy + 0.17 * math.sin(a)) + 0.01))
            for a in np.linspace(0.0, 2.0 * math.pi, 9)[:-1]]
    prints.faces.new(ring)
finish('lmPrints', prints, material('lmPrint', '#bea37c', 1.0), bevel=0.0, segments=1)

# and three wading at a lagoon's shallow edge, standing on its sandy floor
wading = []
for _ in range(40000):
    x, y = rng.uniform(-14.0, 4.0), rng.uniform(-22.0, -4.0)
    f = sand_height(x, y)
    if LEVEL - 0.45 < f < LEVEL - 0.15 and len(wading) < 3 and (not wading or math.hypot(x - wading[0][0], y - wading[0][1]) < 3.5):
        wading.append((x, y, f))
K.people(walk + wading, PL.people_scale(1.0), seed=248333)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the dunes turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('lencois-maranhenses')

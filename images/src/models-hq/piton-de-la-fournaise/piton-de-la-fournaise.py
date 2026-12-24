# Piton de la Fournaise in the high-quality look (hq.py, parts.py), laid out in metres: the summit of
# Réunion's volcano cut out like a museum model, the shield rising from the front of the tile to the
# Dolomieu crater at the back. The crater's walls are cliffs of basalt in beds of uneven thickness and
# shade, harder beds standing out and overhanging, cut by gullies and the scoops of old collapses, with
# talus cones spilling onto a floor of dark recent lava with pale fumarole crusts. High on the front
# flank a fissure of spatter cones glows under a faint warm haze, and a fresh flow of glassy black
# pahoehoe runs down toward the viewer in ropy lobes and toes, glowing only in a few cracks and at the
# toes breaking out along its front. On the flank to the left the little scoria cone of Formica Leo,
# rust-brown and ochre, gullied, with a crisp crater; around it aa clinker, older ropy pahoehoe, pale
# lichen and clumps of heather and fern. The hikers' path climbs past it to a viewpoint on the rim,
# marked by white paint on rocks. Hikers on the path and at the rim, two watching the flow, at real size.
# The crater is drawn much smaller and nearer Formica Leo than it lies.
# Run: blender -b --factory-startup -P piton-de-la-fournaise.py -- piton-de-la-fournaise-1024.png 1024 piton-de-la-fournaise.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(55480)
PL = Plan(0.045, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: height and region grids in metres
STEP = 0.08
AXIS = np.arange(-34.0, 34.0 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smax(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.maximum(a, b) + h * h * k / 4.0


def ripple(X, Y, metres, seed):
    """A cheap smooth noise from crossed waves, about `metres` across, -1 to 1."""
    r = random.Random(seed)
    out = np.zeros_like(X)
    for _ in range(3):
        a, p = r.uniform(0.0, math.pi), r.uniform(0.0, 6.3)
        f = r.uniform(0.8, 1.25) / metres
        out = out + np.sin((X * math.cos(a) + Y * math.sin(a)) * f + p + 0.8 * np.sin((X * math.sin(a) - Y * math.cos(a)) * f * 0.7 + p))
    return out / 3.0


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
    """The distance from each grid point to a line of points."""
    best = np.full(GX.shape, 1e9)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((GX - ax) * dx + (GY - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, np.hypot(GX - ax - t * dx, GY - ay - t * dy))
    return best


# the shield, rising from the front of the tile to the crater's rim; Q is 1 along the rim, less inside
CX, CY, AX, AY, RM = 0.0, 13.0, 24.0, 17.0, 20.0


def wobble(a):
    return 1.0 + 0.04 * np.sin(3.0 * a + 0.7) + 0.025 * np.sin(7.0 * a + 1.9) + 0.012 * np.sin(13.0 * a + 0.4)


def rim_height(a):
    return 12.0 + 1.2 * np.sin(a) + 0.5 * np.sin(4.0 * a + 1.0) + 0.25 * np.sin(9.0 * a)          # higher at the back


def crater_point(a, inward):
    """The plan point `inward` metres in from the rim at angle a."""
    f = (1.0 - inward / RM) / wobble(a)
    return CX + f * AX * math.cos(a), CY + f * AY * math.sin(a)


TH = np.arctan2((GY - CY) / AY, (GX - CX) / AX)
Q = np.hypot((GX - CX) / AX, (GY - CY) / AY) * wobble(TH)
RIM = rim_height(TH)
AA = sstep(0.1, 0.35, ripple(GX, GY, 7.0, 3))                                             # fields of aa clinker
FLANK = smax(RIM - 0.3 * (Q - 1.0) * RM, 1.0, 2.0) + 0.25 * ripple(GX, GY, 4.0, 5) + 0.12 * AA * ripple(GX, GY, 0.5, 7)

# Dolomieu: walls in beds, gullies and collapse scars, scree, talus cones, the floor
FLOOR = 4.6 + 0.12 * np.sin(GX / 3.1 + GY / 4.3)
BEDS = [(0.8, 0.45, 0.62), (1.7, -0.15, 0.48), (0.6, 0.75, 0.7), (1.3, 0.0, 0.4), (2.1, -0.3, 0.55), (0.7, 0.65, 0.78), (1.4, 0.1, 0.45),
        (1.0, -0.2, 0.6), (1.9, 0.4, 0.5), (0.9, 0.0, 0.66), (3.0, 0.2, 0.52)]          # thickness, how far it stands out, its shade
BED_TOPS = np.concatenate([[0.0], np.cumsum([b[0] for b in BEDS])])
STAND = np.array([b[1] for b in BEDS])
GULLIES = [(math.radians(a), w, d) for a, w, d in ((28, 3.0, 2.2), (47, 2.4, 1.8), (66, 3.4, 2.6), (95, 2.6, 2.0), (118, 3.2, 2.4), (141, 2.2, 1.7),
                                                   (163, 3.0, 2.2), (198, 2.6, 2.0), (232, 3.0, 2.4), (300, 2.8, 2.2), (335, 2.4, 1.8))]
SCARS = [(math.radians(a), w, d) for a, w, d in ((80, 9.0, 3.6), (130, 7.0, 3.0), (12, 8.0, 3.2))]


def angle_gap(a, b):
    return np.abs((a - b + math.pi) % (2.0 * math.pi) - math.pi)


def talus_top(th):
    return 7.0 + 1.0 * np.sin(4.0 * th + 0.5)


def bed_of(th, depth):
    """Which bed lies at `depth` metres below the rim, the beds dipping a little round the crater."""
    d = depth * (1.0 + 0.12 * np.sin(2.0 * th + 1.0)) + 0.35 * np.sin(5.0 * th + 0.4)
    return np.clip(np.searchsorted(BED_TOPS, d) - 1, 0, len(BEDS) - 1)


def wall_at(th, rim, z, gaps):
    """How far in from the rim (metres) the crater's wall stands at height z, and how fresh the rock
    there is (a collapse scar's); gaps are each gully's and scar's distance along the rim."""
    foot = talus_top(th)
    depth = np.maximum(rim - np.maximum(z, foot), 0.0)
    share = depth / np.maximum(rim - foot, 1.0)
    bed = bed_of(th, depth)
    inward = 0.55 * depth + 0.6 * STAND[bed] * (0.6 + 0.4 * np.sin(3.0 * th + 1.7 * bed))
    fresh = np.zeros_like(th)
    for (_, w, d), gap in zip(GULLIES, gaps):
        inward = inward - d * np.clip(1.0 - (gap / (w * (0.35 + 0.65 * share))) ** 2, 0.0, 1.0)
    for (_, w, d), gap in zip(SCARS, gaps[len(GULLIES):]):
        cut = d * np.clip(1.0 - (gap / w) ** 2, 0.0, 1.0) * (0.55 + 0.45 * share)
        inward = inward - cut
        fresh = np.maximum(fresh, cut / d)
    return inward + np.maximum(foot - z, 0.0) / 0.7, fresh          # the scree apron below the cliff


ring = (Q > 0.5) & (Q < 1.22)
th, rim, inwards = TH[ring], RIM[ring], (1.0 - Q[ring]) * RM
gaps = [angle_gap(th, a) * RM for a, _, _ in GULLIES + SCARS]
crater = np.full(th.shape, 4.6)
for z in np.arange(4.65, 14.0, 0.05):
    inward, _ = wall_at(th, rim, z, gaps)
    crater = np.where((inwards < inward) & (z <= rim), z, crater)
CRATER = np.where(Q < 1.0, FLOOR, FLANK)
CRATER[ring] = np.maximum(crater, FLOOR[ring])
for a, w, d in GULLIES + SCARS:                   # talus cones spilling from the gullies and scars
    ax_, ay_ = crater_point(a, 0.55 * 5.0 + 2.4 / 0.7 + 0.5)
    CRATER = np.maximum(CRATER, np.where(Q < 1.0, 7.6 + 0.25 * d - 0.62 * np.hypot(GX - ax_, GY - ay_), -9.0))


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


HEIGHT = np.minimum(FLANK, np.where(Q < 1.25, blur(CRATER, 5), CRATER))

# Formica Leo, the little scoria cone, gullied, with a crisp crater
LEO = (-17.0, -13.0)
LEO_R = np.hypot(GX - LEO[0], GY - LEO[1])
LEO_A = np.arctan2(GY - LEO[1], GX - LEO[0])
LEO_BASE = float(FLANK[int(round((LEO[1] - AXIS[0]) / STEP)), int(round((LEO[0] - AXIS[0]) / STEP))])
GULLY = 0.45 * np.clip(np.cos(9.0 * LEO_A + 0.8 * np.sin(4.0 * LEO_A)), 0.0, 1.0) ** 6 * sstep(2.6, 4.0, LEO_R) * sstep(8.0, 5.5, LEO_R)
CONE = LEO_BASE + np.where(LEO_R < 2.4, 4.6 - 1.8 * (1.0 - (LEO_R / 2.4) ** 2), 4.6 - 0.66 * (LEO_R - 2.4)) - GULLY
HEIGHT = smax(HEIGHT, CONE, 0.6)

# the fresh flow: lobes and toes of pahoehoe down the flank from the fissure
FISSURE = [(10.5, -3.6), (13.0, -5.2), (15.5, -6.8)]
FLOW_LINE = spline([(13.0, -6.0), (14.5, -11.0), (13.0, -16.0), (10.5, -20.0), (9.5, -23.0)], 0.5)
LOBES = []
for n, (x, y) in enumerate(FLOW_LINE[::5]):
    t = n / (len(FLOW_LINE[::5]) - 1)
    for _ in range(2 + int(3 * t)):
        w = 1.6 + 3.2 * t
        LOBES.append((x + rng.uniform(-w, w), y + rng.uniform(-1.0, 1.0), rng.uniform(1.6, 2.6) + 0.8 * t, rng.uniform(0.15, 0.3)))
TOES = []
for _ in range(400):
    a = rng.uniform(math.radians(200), math.radians(340))
    x, y = 9.5 + 5.6 * math.cos(a) + rng.uniform(-0.6, 0.6), -23.0 + 3.6 * math.sin(a) + rng.uniform(-0.6, 0.6)
    if len(TOES) < 16 and all(math.hypot(x - p, y - q) > 1.6 for p, q, _, _ in TOES):
        TOES.append((x, y, rng.uniform(0.8, 1.2), rng.uniform(0.2, 0.32)))
lobe_top = np.full(GX.shape, -9.0)
FLOW_IN = np.full(GX.shape, -9.0)                  # > 0 inside the flow
for x, y, r, h in LOBES + TOES:
    d = np.hypot(GX - x, GY - y)
    FLOW_IN = np.maximum(FLOW_IN, r - d)
    lobe_top = np.maximum(lobe_top, h * np.sqrt(np.clip(1.0 - (d / r) ** 2, 0.0, 1.0)))
FISSURE_D = line_field(spline([(9.8, -3.2), (16.3, -7.3)], 0.4))
HEIGHT = HEIGHT + 0.45 * sstep(0.0, 0.7, FLOW_IN) + np.maximum(lobe_top, 0.0) + 0.7 * sstep(1.6, 0.4, FISSURE_D) - 0.5 * sstep(0.35, 0.0, FISSURE_D)

# the hikers' path, past Formica Leo and up the flank to a viewpoint on the rim
PATH_LINE = spline([(-31.0, -12.0), (-25.0, -21.0), (-15.0, -26.5), (-6.0, -22.0), (-3.0, -15.0), (-6.0, -9.5), (-4.0, -5.4)], 0.4)
PATH_D = line_field(PATH_LINE)
HEIGHT = HEIGHT - 0.05 * sstep(0.7, 0.2, PATH_D)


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


def H(X, Y):
    return float(sample(HEIGHT, X, Y))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


class Nodes:
    """Shorthand for building a material's nodes."""

    def __init__(self, mat):
        self.mat = mat
        self.nt = mat.node_tree
        self.n, self.l = self.nt.nodes, self.nt.links
        self.bsdf = self.n['Principled BSDF']
        self.obj = self.n.new('ShaderNodeTexCoord').outputs['Object']

    def attr(self, name):
        a = self.n.new('ShaderNodeAttribute')
        a.attribute_name = name
        return a.outputs['Fac']

    def mapped(self, squash, offset=(0.0, 0.0, 0.0)):
        mp = self.n.new('ShaderNodeMapping')
        mp.inputs['Location'].default_value = offset
        mp.inputs['Scale'].default_value = squash
        self.l.new(self.obj, mp.inputs['Vector'])
        return mp.outputs['Vector']

    def noise(self, metres, squash=(1.0, 1.0, 1.0), detail=4.0):
        tex = self.n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        tex.inputs['Detail'].default_value = detail
        self.l.new(self.mapped(squash), tex.inputs['Vector'])
        return tex.outputs['Fac']

    def cells(self, metres, feature='DISTANCE_TO_EDGE'):
        tex = self.n.new('ShaderNodeTexVoronoi')
        tex.feature = feature
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        self.l.new(self.mapped((1.0, 1.0, 1.0)), tex.inputs['Vector'])
        return tex.outputs['Distance']

    def cracks(self, metres, width):
        """1 along the edges of Voronoi cells, 0 inside them."""
        return self.span(self.cells(metres), width, 0.0)

    def ropes(self, period, centre):
        """Ropy folds: rings `period` metres apart about a vent, so they bow downstream, wavering."""
        wave = self.n.new('ShaderNodeTexWave')
        wave.wave_type = 'RINGS'
        wave.inputs['Scale'].default_value = 2.0 * math.pi / (20.0 * period * S)
        wave.inputs['Distortion'].default_value = 9.0
        wave.inputs['Detail'].default_value = 2.0
        wave.inputs['Detail Scale'].default_value = 1.5
        self.l.new(self.mapped((1.0, 1.0, 1.0), (-centre[0], -centre[1], 0.0)), wave.inputs['Vector'])
        return wave.outputs['Fac']

    def span(self, value, a, b, lo=0.0, hi=1.0):
        mr = self.n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = a, b
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = lo, hi
        self.l.new(value, mr.inputs['Value'])
        return mr.outputs['Result']

    def math(self, op, a, b):
        m = self.n.new('ShaderNodeMath')
        m.operation = op
        for k, v in enumerate((a, b)):
            if isinstance(v, float):
                m.inputs[k].default_value = v
            else:
                self.l.new(v, m.inputs[k])
        return m.outputs[0]

    def mix(self, fac, a, b):
        mx = self.n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        self.l.new(fac, mx.inputs['Factor'])
        self.l.new(a, mx.inputs[6])
        if isinstance(b, str):
            mx.inputs[7].default_value = lin(b)
        else:
            self.l.new(b, mx.inputs[7])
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

    def glow(self, colour, strength):
        """Glowing, seen by the camera only, and kept near 1 so the view transform keeps orange orange."""
        self.l.new(colour, self.bsdf.inputs['Emission Color'])
        self.l.new(self.math('MULTIPLY', strength, self.n.new('ShaderNodeLightPath').outputs['Is Camera Ray']), self.bsdf.inputs['Emission Strength'])
        self.mat.cycles.emission_sampling = 'NONE'


def lava():
    """The flank's old lava from the ground's attributes: fields of aa clinker (`aa`), rough and brown;
    older pahoehoe between, grey with ropy folds; pale lichen patches; scoria browns by the rim
    (`flank`)."""
    mat = material('pfLava', '#4b4541', 0.9)
    k = Nodes(mat)
    aa = k.attr('aa')
    clinker = k.cells(0.5, 'F1')
    old = k.ramp(k.noise(2.5), [(0.3, '#4c4744'), (0.7, '#5f5a55')])
    old = k.mix(k.span(k.ropes(0.6, (0.0, 0.0)), 0.7, 0.95, 0.0, 0.3), old, '#6d6862')
    rough = k.ramp(clinker, [(0.0, '#2e2622'), (0.4, '#4a3c33'), (1.0, '#66503f')])
    col = k.mix(aa, old, rough)
    col = k.mix(k.span(k.noise(3.0, detail=5.0), 0.62, 0.7, 0.0, 0.75), col, '#9a978c')
    col = k.mix(k.span(k.attr('flank'), 0.0, 1.0, 0.0, 0.5), col, '#5f554d')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.math('ADD', k.math('MULTIPLY', k.span(clinker, 0.0, 0.8, 1.0, 0.0), aa), k.math('MULTIPLY', k.noise(0.4, detail=6.0), 0.3)), 0.8)
    return mat


def wall():
    """The crater's walls: each bed of basalt its own shade (the ground's `bed`), grey to buff, the harder
    ones standing out over the softer; the scars of collapses (`fresh`) a paler rusty grey; the scree (`talus`) loose
    and brown."""
    mat = material('pfWall', '#615952', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.attr('bed'), [(0.4, '#4b4541'), (0.55, '#625a53'), (0.68, '#776c60'), (0.8, '#8c8172')])
    col = k.mix(k.span(k.noise(1.2), 0.3, 0.7, 0.0, 0.3), col, '#433d39')
    col = k.mix(k.span(k.attr('fresh'), 0.0, 1.0, 0.0, 0.65), col, '#8f7e6b')
    scree = k.ramp(k.noise(0.6, detail=5.0), [(0.3, '#564c45'), (0.7, '#76685a')])
    col = k.mix(k.attr('talus'), col, scree)
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.5, detail=6.0), 0.6)
    return mat


def crater_floor():
    """The crater's floor: dark recent lava, older flows browner, with a few pale yellow fumarole crusts."""
    mat = material('pfFloor', '#3a3634', 0.8)
    k = Nodes(mat)
    col = k.ramp(k.noise(3.0), [(0.3, '#2f2c2a'), (0.7, '#45403c')])
    col = k.mix(k.span(k.noise(7.0, detail=3.0), 0.5, 0.62, 0.0, 0.7), col, '#5a4d43')
    col = k.mix(k.span(k.noise(2.5, detail=2.0), 0.7, 0.75, 0.0, 0.8), col, '#c9bf8a')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.6, detail=5.0), 0.4)
    return mat


VENT = PL.xy(13.0, -5.2)


def pahoehoe():
    """The fresh flow: glassy black pahoehoe, its lobes catching the light, ropy folds bowed downstream;
    glowing only in a few sparse cracks, more of them by the fissure (`vent`) and in the toes breaking
    out along the front (`toe`)."""
    mat = material('pfFlow', '#151417', 0.16)
    k = Nodes(mat)
    rope = k.ropes(0.45, VENT)
    col = k.ramp(k.noise(1.5), [(0.3, '#1b1a1d'), (0.7, '#2b2a2f')])
    col = k.mix(k.span(rope, 0.75, 0.95, 0.0, 0.3), col, '#4a4a50')
    few = k.span(k.noise(3.0, detail=3.0), 0.57, 0.62)                    # where a crack is still hot
    hot = k.math('MAXIMUM', few, k.math('MAXIMUM', k.attr('vent'), k.math('MULTIPLY', k.span(k.noise(0.8, detail=3.0), 0.48, 0.55), k.attr('toe'))))
    veins = k.math('MULTIPLY', k.math('MAXIMUM', k.cracks(2.6, 0.06), k.math('MULTIPLY', k.attr('toe'), 0.9)), hot)
    hearts = k.math('MULTIPLY', k.cracks(2.6, 0.022), hot)
    col = k.mix(veins, col, '#070505')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.l.new(k.span(veins, 0.0, 1.0, 0.5, 0.0), k.bsdf.inputs['Specular IOR Level'])     # no sun's sheen over the glow
    orange = k.mix(hearts, k.ramp(k.noise(1.0), [(0.3, '#ff8a10'), (0.7, '#ffa020')]), '#ffd050')
    k.glow(orange, k.math('MAXIMUM', k.math('MULTIPLY', veins, 1.15), k.math('MULTIPLY', hearts, 1.45)))
    k.bump(k.math('SUBTRACT', k.math('MULTIPLY', rope, 0.3), k.math('MULTIPLY', veins, 0.6)), 0.45)
    return mat


def path():
    mat = material('pfPath', '#74695d', 0.95)
    k = Nodes(mat)
    k.l.new(k.ramp(k.noise(0.8), [(0.3, '#6a5f54'), (0.7, '#7e7264')]), k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.3, detail=4.0), 0.3)
    return mat


def leo():
    """Formica Leo's scoria: rust-brown to ochre, speckled dark, its gullies (`gully`) darker, darker
    scoria about its foot (`foot`)."""
    mat = material('pfLeo', '#7a4a33', 0.95)
    k = Nodes(mat)
    col = k.ramp(k.noise(1.4), [(0.3, '#6e432f'), (0.6, '#7e5236'), (0.8, '#94683f')])
    col = k.mix(k.span(k.noise(0.12, detail=2.0), 0.62, 0.68), col, '#2f241f')
    col = k.mix(k.span(k.attr('gully'), 0.0, 0.3, 0.0, 0.6), col, '#4e3427')
    col = k.mix(k.span(k.attr('foot'), 0.0, 1.0, 0.0, 0.8), col, '#3b2e27')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.15, detail=4.0), 0.6)
    return mat


def pick(z, nz, x, y):
    j, i = at(*plan_of(x, y))
    if FLOW_IN[j, i] > 0.0 or FISSURE_D[j, i] < 1.4:
        return 4
    if LEO_R[j, i] < 9.0 and CONE[j, i] > FLANK[j, i] + 0.05:
        return 6
    if PATH_D[j, i] < 0.45:
        return 5
    if Q[j, i] < 1.0:
        return 3 if HEIGHT[j, i] < 4.75 else 2
    return 2 if HEIGHT[j, i] < FLANK[j, i] - 0.3 else 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [lava(), material('pfCut', '#4e4742', 0.9, vary='#3e3834'), wall(), crater_floor(), pahoehoe(), path(), leo()],
                   pick, rings=420, segs=1300, side=1)
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
PX, PY, PZ = co[0::3] / S + PL.ox, co[1::3] / S + PL.oy, (co[2::3] - G) / S
TV = np.arctan2((PY - CY) / AY, (PX - CX) / AX)
RV = rim_height(TV)
_, FRESH = wall_at(TV, RV, PZ, [angle_gap(TV, a) * RM for a, _, _ in GULLIES + SCARS])
SHADES = np.array([b[2] for b in BEDS])
toe_d = np.min([np.hypot(PX - x, PY - y) - r for x, y, r, _ in TOES], axis=0)
for name, values in (('aa', sample(AA, PX, PY)),
                     ('flank', np.clip(1.0 - (sample(Q, PX, PY) - 1.0) / 0.5, 0.0, 1.0) * (sample(Q, PX, PY) >= 0.99)),
                     ('bed', SHADES[bed_of(TV, np.maximum(RV - PZ, 0.0))]),
                     ('fresh', FRESH),
                     ('talus', np.clip((talus_top(TV) - PZ) / 0.6, 0.0, 1.0)),
                     ('vent', np.clip(1.0 - sample(FISSURE_D, PX, PY) / 1.4, 0.0, 1.0)),
                     ('toe', np.clip(1.0 - toe_d / 0.3, 0.0, 1.0)),
                     ('gully', sample(GULLY, PX, PY)),
                     ('foot', np.clip(1.0 - (PZ - LEO_BASE) / 1.6, 0.0, 1.0) * (sample(LEO_R, PX, PY) < 9.5))):
    land.data.attributes.new(name, 'FLOAT', 'POINT')
    land.data.attributes[name].data.foreach_set('value', values)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def free(X, Y, clear=1.5):
    """Open flank: off the flow, the path, the crater and Formica Leo."""
    j, i = at(X, Y)
    return FLOW_IN[j, i] < -clear and FISSURE_D[j, i] > 2.0 and PATH_D[j, i] > clear and Q[j, i] > 1.12 and LEO_R[j, i] > 9.5 and PL.r(X, Y) < PL.reach - 1.0


# ------------------------------------------------------------------ the fissure's spatter cones, glowing in their throats under a warm haze
GLOW = material('pfGlow', '#000000', 1.0)
GLOW.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.0
k = Nodes(GLOW)
crust = k.span(k.noise(0.35, detail=3.0), 0.55, 0.62)
k.glow(k.ramp(k.noise(0.4), [(0.3, '#ff7c00'), (0.55, '#ff951a'), (0.8, '#ffce50')]), k.math('MULTIPLY', k.span(k.noise(0.4), 0.3, 0.8, 0.8, 1.4), k.math('SUBTRACT', 1.0, crust)))
SPATTER = material('pfSpatter', '#2b2422', 0.85, vary='#5e4532', vary_scale=60.0, bump=0.5)
HAZE = bpy.data.materials.new('pfHaze')
HAZE.use_nodes = True
hz = HAZE.node_tree
hz.nodes.remove(hz.nodes['Principled BSDF'])
vol = hz.nodes.new('ShaderNodeVolumePrincipled')
vol.inputs['Density'].default_value = 0.25
vol.inputs['Color'].default_value = lin('#f0e0cc')
vol.inputs['Emission Color'].default_value = lin('#ff9a3a')
vol.inputs['Emission Strength'].default_value = 0.5
hz.links.new(vol.outputs[0], hz.nodes['Material Output'].inputs['Volume'])
for n, (vx, vy) in enumerate(FISSURE):
    z = H(vx, vy)
    r = (1.3, 1.6, 1.2)[n]
    lathe(f'pfHornito{n}', SPATTER, [(r * S, 0.0), (r * 0.78 * S, 0.7 * S), (r * 0.45 * S, 1.35 * S), (r * 0.3 * S, 1.45 * S), (r * 0.24 * S, 1.1 * S)],
          (*PL.xy(vx, vy), G + (z - 0.3) * S), segs=24, bevel=0.002)
    cylinder(f'pfThroat{n}', GLOW, r * 0.26 * S, 0.05 * S, (*PL.xy(vx, vy), G + (z + 0.8) * S), segs=16)
blob_cloud('pfHazeCloud', HAZE, [((*PL.xy(x, y), G + (H(x, y) + 2.6 + 0.8 * m) * S), (2.0 + 0.4 * m) * S, 0.7) for m, (x, y) in enumerate(FISSURE)], subdivisions=3)

# ------------------------------------------------------------------ boulders, heather and fern, and the path's white paint marks
rocks, heather, fern, marks = [], [], [], []
for _ in range(3000):
    X, Y = rng.uniform(-33.0, 33.0), rng.uniform(-33.0, 33.0)
    if free(X, Y) and len(rocks) < 40:
        r = rng.uniform(0.3, 0.7)
        rocks.append(((*PL.xy(X, Y), G + (H(X, Y) + 0.2 * r) * S), r * S, 0.65))
patches = 0
for _ in range(4000):
    PX0, PY0 = rng.uniform(-33.0, 33.0), rng.uniform(-33.0, 33.0)
    if patches < 34 and free(PX0, PY0, 2.5) and PL.r(PX0, PY0) > 0.55 * PL.reach:
        patches += 1
        clump = heather if rng.random() < 0.6 else fern
        for _ in range(rng.randint(6, 14)):
            X, Y = PX0 + rng.gauss(0.0, 1.3), PY0 + rng.gauss(0.0, 1.0)
            if free(X, Y, 0.8):
                r = rng.uniform(0.25, 0.45)
                clump.append(((*PL.xy(X, Y), G + (H(X, Y) + 0.3 * r) * S), r * S, 0.7))
for n in range(6, len(PATH_LINE) - 3, 8):
    (ax, ay), (bx, by) = PATH_LINE[n], PATH_LINE[n + 1]
    ln = math.hypot(bx - ax, by - ay)
    side = 1.0 if n % 2 else -1.0
    X, Y = ax - side * (by - ay) / ln * 0.95, ay + side * (bx - ax) / ln * 0.95
    if PL.r(X, Y) < PL.reach - 1.0:
        rocks.append(((*PL.xy(X, Y), G + (H(X, Y) + 0.12) * S), 0.38 * S, 0.7))
        marks.append(((*PL.xy(X, Y), G + (H(X, Y) + 0.36) * S), 0.2 * S, 0.35))
blob_cloud('pfRocks', material('pfRock', '#3b3633', 0.9, vary='#55493f', vary_scale=40.0, bump=0.6), rocks)
blob_cloud('pfHeather', material('pfHeather', '#55522f', 0.9, vary='#6a6236', vary_scale=40.0, bump=0.5), heather)
blob_cloud('pfFern', material('pfFernLeaf', '#4f6330', 0.85, vary='#5d6f36', vary_scale=40.0, bump=0.5), fern)
blob_cloud('pfMarks', material('pfPaint', '#f4f2ec', 0.6), marks)

# ------------------------------------------------------------------ hikers on the path and at the rim, two watching the flow
spots = []
for f in (0.28, 0.3, 0.55, 0.8):
    X, Y = PATH_LINE[int(f * (len(PATH_LINE) - 1))]
    spots.append((X, Y, H(X, Y)))
for X, Y in ((-4.0, -4.9), (-5.4, -4.6), (-2.8, -4.7), (2.0, -17.5), (2.8, -18.6)):
    j, i = at(X, Y)
    if Q[j, i] > 1.02 and FLOW_IN[j, i] < -2.0:
        spots.append((X, Y, H(X, Y)))
K.people(spots, PL.people_scale(1.0), seed=55480)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the crater turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('piton-de-la-fournaise')

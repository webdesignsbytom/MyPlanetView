# The Sigatoka Sand Dunes in the high-quality look (hq.py, parts.py), laid out in metres: Fiji's golden
# dunes on the Coral Coast where the Sigatoka river meets the Pacific. In front the open sea, a set
# wave peeling over the sand bar, its lip pitching over and foam thrown up, broken into bores of
# whitewater that run in across the whole beach and lap up it in lace. The beach of golden sand, darker
# where the swash wets it; behind it a low foredune of grassed hummocks, then the dunes: chains of crests
# across the wind off the sea, weaving in lobes, rising to peaks and dipping to saddles, one splitting
# off another, a crescent by the river with its horns trailing; each a long gentle back combed in fine
# wind ripples up to a crisp brink, a steep paler slip face behind it, the ends dying away into the
# plain. Beach grass in tussock drifts in the hollows and up the lower backs, a few out on the bare sand.
# In front an old grassed dune with a blowout scoured into it down to the old ground, Lapita pottery
# shards lying exposed on its floor; in it an excavation, a trench strung out in squares on stakes, its
# spoil heap, a sieve on legs, buckets, a blue tarp on poles for shade, archaeologists at work. A
# boardwalk on posts runs from a bure, its walls of reed and its steep thatched roof on a raised stone
# platform, over the foredune to the beach, with visitors on it; a sandy trail leads off it up to the
# blowout. Ironwood trees by the bure, a forest behind the dunes, and on the right the river, wide and
# shallow, meandering down between soft sandy banks over sand bars into a lagoon behind a spit, breaking
# out through the beach to the sea over its bar; a loose grove of coconut palms on its banks. The dunes
# are drawn up to 9 m high, a fraction of their height, the blowout and the shards larger than life so
# they show; the people at real size.
# Run: blender -b --factory-startup -P sigatoka-dunes.py -- sigatoka-dunes-1024.png 1024 sigatoka-dunes.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(7511961)
PL = Plan(0.04, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: height and region grids in metres
STEP = 0.1
AXIS = np.arange(-38.0, 38.0 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)                  # [row = y, column = x]
LEVEL = 1.0                                       # the sea; its floor stays above the wood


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


def shore_y(x):
    """Where the sea meets the sand at `x`."""
    return -18.0 + 0.8 * np.sin(x / 11.0 + 0.5) + 0.35 * np.sin(x / 4.3 + 1.0)


def y_of(x, v):
    """The plan y of the point `v` metres up the beach from the water's edge at `x`."""
    return shore_y(x) + v


V = GY - shore_y(GX)
UP, DOWN = np.clip(V, 0.0, None), np.clip(-V, 0.0, None)
OX = 25.5                                         # where the river breaks out through the beach
BASE = (LEVEL + 1.2 * (1.0 - np.exp(-UP / 4.0)) + 0.006 * np.clip(V - 8.0, 0.0, None)          # the beach, the plain behind it
        - np.minimum(0.15 * DOWN, 2.4) + 0.5 * np.exp(-((V + 8.0) / 1.8) ** 2)                # the sea's floor, its sand bar
        + 0.4 * np.exp(-((GX - OX) / 5.0) ** 2 - ((V + 3.5) / 2.0) ** 2))                     # the river's bar off its mouth


def smax(a, b, k=1.0):
    """The higher of two heights, rounded where they meet."""
    return np.maximum(a, b) + np.clip(k - np.abs(a - b), 0.0, None) ** 2 / (4.0 * k)


WU, WS = 0.97, 0.243                             # the trade wind's way over the dunes, in off the sea from the left


def frame(x, y):
    """Plan metres to along the wind (u) and across it (s)."""
    return x * WU + y * WS, -x * WS + y * WU


def unframe(u, s):
    return u * WU - s * WS, u * WS + s * WU


U, SS = frame(GX, GY)
CHAINS = (  # the crest's line (u at s = 0, drift per metre, lobes: size, wavelength, phase; how far its ends bend downwind), height
            # (and its peaks: size, wavelength, phase), where along it the dune rises and dies away (s), windward and lee run per metre of height
    ((-11.0, 0.10, 2.4, 8.0, 0.3, 0.0), (9.5, 0.2, 6.0, 0.5), (-8.0, 44.0), 2.5, 1.7),
    ((3.5, -0.08, 3.5, 9.0, 1.9, 0.0), (8.0, 0.2, 5.0, 2.0), (-7.0, 38.0), 2.5, 1.7),
    ((-5.0, 0.9, 1.2, 5.0, 4.0, 0.0), (5.0, 0.15, 4.0, 1.0), (8.0, 34.0), 2.5, 1.7),     # a branch splitting off the second
    ((15.5, 0.0, 0.8, 7.0, 0.8, 4.5), (5.5, 0.1, 4.5, 3.0), (-15.0, 18.0), 2.5, 1.7),   # a crescent by the river, its horns trailing
)


def chain(line, rise, span, wind, lee):
    """A chain of dunes across the wind: its height above the plain, how far up it (1 on the crest), metres past
    its crest downwind and its height there. A long gentle windward back up to a crisp brink, the slip face
    behind it at the sand's angle of rest, a soft apron at its foot; the crest weaves in lobes, rising to
    peaks and dipping to saddles, and dies away gently at both ends."""
    u0, drift, lobe, wl, ph, bend = line
    top, size, pwl, pph = rise
    h = (top * (1.0 + size * np.sin(SS / pwl + pph) + 0.06 * np.sin(SS / 2.3 + 2.0 * pph))
         * sstep(span[0], span[0] + 3.2 * top, SS) * sstep(span[1], span[1] - 3.2 * top, SS))
    d = U - (u0 + drift * SS + lobe * np.sin(SS / wl + ph) + bend * ((2.0 * SS - span[0] - span[1]) / (span[1] - span[0])) ** 2)
    a = np.clip(-d / (wind * h + 1e-3), 0.0, 1.0)
    w = np.clip(d / (lee * h + 1e-3), 0.0, 1.0)
    prof = np.where(d < 0.0, 1.0 - 0.5 * a - 2.0 * a * a + 1.5 * a ** 3, (1.0 - w) ** 1.2)
    return h * prof, prof, d, h


PARTS_ = [chain(*c) for c in CHAINS]
HS = np.stack([p_[0] for p_ in PARTS_])
WHICH = np.argmax(HS, axis=0)
FRAC, DD, HL = (np.take_along_axis(np.stack([p_[k] for p_ in PARTS_]), WHICH[None], 0)[0] for k in (1, 2, 3))
DUNEH = HS[0]
for h_ in HS[1:]:
    DUNEH = smax(DUNEH, h_)
BX, BY = -5.0, -1.0                               # the blowout, scoured into an old grassed dune at the front
DOME = 4.5 * (1.0 - sstep(0.0, 1.0, np.hypot((GX - BX) / 14.0, (GY - BY - 1.0) / 11.0)))
DUNEH = smax(DUNEH, DOME)
FORE = (1.6 * (0.75 + 0.25 * np.sin(GX / 2.7) + 0.12 * np.sin(GX / 1.3 + 1.0)) * sstep(-30.0, -21.0, GX) * sstep(13.0, 4.0, GX)
        * np.clip(1.0 - (np.abs(GY + 11.5 - 0.6 * np.sin(GX / 6.0) - 0.4 * np.sin(GX / 2.2 + 0.5)) / 3.6) ** 2, 0.0, None) ** 1.5)
DUNEH = smax(DUNEH, FORE, 0.5)                    # the foredune behind the beach, low hummocks under grass
DUNEH *= sstep(PL.reach - 2.0, PL.reach - 16.0, np.hypot(GX, GY))
HEIGHT = BASE + DUNEH
ELL = np.hypot((GX - BX) / 6.3, (GY - BY) / 7.5) * (0.8 + 0.4 * field(2.0, 9))     # its rim ragged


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


MOUTH = float(sample(HEIGHT, BX, BY - 7.8))
FLOOR = MOUTH + 0.14 * (GY - BY + 7.8) + 0.05 * np.sin(GX / 0.9) * np.sin(GY / 1.1)
BOWL = FLOOR + 4.2 * np.clip(ELL - 1.0, 0.0, None)
CARVED = HEIGHT - BOWL > 0.08
HEIGHT = np.minimum(HEIGHT, BOWL)
TX, TY, TA = BX, BY - 1.2, 0.1                    # the excavation's trench: middle, turn
TW, TD = 5.1, 2.7
LX = (GX - TX) * math.cos(TA) + (GY - TY) * math.sin(TA)
LY = -(GX - TX) * math.sin(TA) + (GY - TY) * math.cos(TA)
TRENCH = (np.abs(LX) < TW / 2) & (np.abs(LY) < TD / 2)
TZ = float(sample(FLOOR, TX, TY))
HEIGHT = np.where(TRENCH, TZ - 1.0, HEIGHT)
SPX, SPY = TX + 4.4, TY - 1.0                     # its spoil heap
SPOIL = 0.8 * np.exp(-((GX - SPX) ** 2 + (GY - SPY) ** 2) / 1.2 ** 2)
HEIGHT += SPOIL * CARVED


def to_line(pts, x, y):
    """Metres to a polyline."""
    best = np.full(np.shape(x), 1e9)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, np.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def past_edge(pts, x, y):
    """Metres outside a channel laid along `pts` (x, y, half its width); negative inside."""
    best = np.full(np.shape(x), 1e9)
    for (ax, ay, aw), (bx, by, bw) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, np.hypot(x - ax - t * dx, y - ay - t * dy) - (aw + (bw - aw) * t))
    return best


def smin(a, b, k):
    return -smax(-a, -b, k)


RIVER = [(19.5, 40.0, 3.8), (22.5, 26.0, 4.2), (27.5, 15.5, 4.8), (27.0, 6.0, 5.2), (22.5, -1.0, 5.6), (22.0, -6.0, 6.0)]
OUTLET = [(23.5, -10.0, 2.6), (25.0, -15.5, 2.8), (OX, -21.0, 3.4)]
LAGOON = (np.hypot((GX - 23.0) / 8.5, (GY + 9.3) / 4.4) - 1.0) * 4.4
GAP = smin(smin(past_edge(RIVER, GX, GY), LAGOON, 2.0), past_edge(OUTLET, GX, GY), 1.5)   # metres from the river's water, inside negative
BED = np.where(GAP < 0.0, LEVEL - 0.65 * sstep(0.0, 3.5, -GAP), LEVEL + 0.13 * GAP + 0.015 * GAP ** 2)   # shallow, soft sandy banks
for sx_, sy_, sl_, sw_, sa_ in ((27.0, 11.0, 4.2, 1.5, 1.6), (23.5, -2.0, 3.4, 1.3, 1.0), (19.5, -9.5, 4.6, 1.7, 0.2), (28.5, -9.0, 2.8, 1.1, 0.9)):
    al_ = (GX - sx_) * math.cos(sa_) + (GY - sy_) * math.sin(sa_)       # sand bars in the stream, drawn out along the flow
    ac_ = -(GX - sx_) * math.sin(sa_) + (GY - sy_) * math.cos(sa_)
    BED = np.where(GAP < 0.0, np.maximum(BED, LEVEL + 0.12 - 0.7 * ((al_ / sl_) ** 2 + (ac_ / sw_) ** 2)), BED)
HEIGHT = np.minimum(HEIGHT, BED)
RIVERM = np.clip((1.0 - GAP) / 1.5, 0.0, 1.0) * sstep(-3.0, 2.5, V)   # the river's water, not the sea's

BOARD = [(-29.0, -11.0), (-26.0, -10.0), (-22.0, -9.5), (-19.5, -11.5), (-18.0, -14.0)]
TRAIL = [(-22.0, -9.5), (-16.0, -8.5), (-11.0, -8.6), (BX - 1.2, BY - 7.9)]
NOISE = field(2.5, 3)
DRIFT = field(3.0, 5)
BEACH = V < 6.0 + 3.0 * (NOISE - 0.5)
SANDBANK = GAP < 2.0 + 2.5 * NOISE
FOREST = (GY > 26.0 + 1.5 * np.sin(GX / 5.0)) & (DUNEH < 0.8)
SLIP = (DD > 0.0) & (FRAC < 0.97) & (HL > 1.0)
GRASSED = (((DUNEH < 1.0) & (DRIFT > 0.42)) | ((DUNEH < 2.6) & (DRIFT > 0.58) & ~SLIP)   # drifts in the hollows and up the lower backs
           | ((np.abs(DD) < 2.6) & (HL > 2.0) & (DRIFT > 0.62) & ~SLIP)            # tussocks on some crests
           | ((DOME > 2.0) & (DUNEH - DOME < 0.6) & (DRIFT > 0.3))                 # the old grassed dune round the blowout
           | (FORE > 0.4) | FOREST)
BARE = ~GRASSED
GRASSY = ~BEACH & GRASSED & ~SANDBANK & (to_line(TRAIL, GX, GY) > 0.45) & ~CARVED
RIPPLE = ~GRASSY & ~BEACH & ~SANDBANK & (DUNEH > 0.6) & ~SLIP & ~CARVED        # wind ripples on the bare sand, not on the slip faces
OLD = (CARVED & (ELL < 0.92 + 0.3 * (NOISE - 0.5)) & (field(0.8, 11) > 0.4)) | TRENCH   # the old ground, sand drifted over it in places
MUD = (GAP < 0.0) & (HEIGHT < LEVEL + 0.05)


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

    def plus(self, a, b):
        m = self.n.new('ShaderNodeMath')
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
    """Golden sand, smooth; darker where the swash wets it (`wet`), paler down the slip faces where it has
    freshly slid (`slip`). Over the dunes' bare backs and the hollows, fine ripples the wind has combed
    across the sand (`ripple`), wandering, square to the wind."""
    mat = material('sgSand', '#d9b97f', 0.9)
    k = Nodes(mat)
    col = k.ramp(k.noise(4.0, detail=2.0), [(0.3, '#cfae74'), (0.7, '#e0c48e')])
    col = k.mix(k.span(k.attr('wet'), 0.0, 1.0, 0.0, 0.7), col, '#a68d64')
    col = k.mix(k.span(k.attr('slip'), 0.0, 1.0, 0.0, 0.55), col, '#ecd7a8')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    turn = k.n.new('ShaderNodeMapping')
    turn.inputs['Rotation'].default_value = (0.0, 0.0, -math.atan2(WS, WU))
    k.l.new(k.obj, turn.inputs['Vector'])
    wave = k.n.new('ShaderNodeTexWave')
    wave.wave_type, wave.bands_direction = 'BANDS', 'X'
    wave.inputs['Scale'].default_value = 2.0 * math.pi / (20.0 * 0.55 * S)     # a ripple every 0.55 m
    wave.inputs['Distortion'].default_value = 3.0
    wave.inputs['Detail'].default_value = 1.0
    k.l.new(turn.outputs['Vector'], wave.inputs['Vector'])
    grain = k.n.new('ShaderNodeBump')
    grain.inputs['Strength'].default_value = 0.15
    grain.inputs['Distance'].default_value = 0.002
    k.l.new(k.noise(0.4, detail=3.0), grain.inputs['Height'])
    ripple = k.n.new('ShaderNodeBump')
    ripple.inputs['Strength'].default_value = 0.7
    ripple.inputs['Distance'].default_value = 0.004
    k.l.new(k.times(k.attr('ripple'), wave.outputs['Fac']), ripple.inputs['Height'])
    k.l.new(grain.outputs['Normal'], ripple.inputs['Normal'])
    k.l.new(ripple.outputs['Normal'], k.bsdf.inputs['Normal'])
    return mat


def grass():
    """Beach grass and creepers over the sand: green, golden where it thins, darker in the hollows."""
    mat = material('sgGrass', '#7a9145', 0.95)
    k = Nodes(mat)
    col = k.ramp(k.noise(2.5, detail=3.0), [(0.35, '#6f8a3e'), (0.5, '#7f9748'), (0.65, '#93a04f')])
    col = k.mix(k.span(k.noise(0.5, detail=3.0), 0.6, 0.7, 0.0, 0.4), col, '#b8a86c')
    col = k.mix(k.span(k.noise(0.3, detail=3.0), 0.66, 0.72, 0.0, 0.4), col, '#55703a')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.25, detail=5.0), 0.5)
    return mat


def old_ground():
    """The old ground surface the wind has laid bare in the blowout: grey-brown, darker in patches."""
    mat = material('sgOldGround', '#8c7a5e', 0.95)
    k = Nodes(mat)
    col = k.ramp(k.noise(1.2, detail=3.0), [(0.35, '#7c6a50'), (0.65, '#958266')])
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.3, detail=4.0), 0.4)
    return mat


def water_cut():
    """The water's cut at the tile's edge: a flat, matte section of the sea's blue, deepening downward,
    lit the same whichever way a face turns; turquoise where it cuts the shallows."""
    mat = material('sgWaterCut', '#000000', 1.0)
    k = Nodes(mat)
    k.bsdf.inputs['Specular IOR Level'].default_value = 0.0
    col = k.ramp(k.height(-1.6, LEVEL), [(0.0, '#0e3f66'), (0.7, '#16618c'), (1.0, '#1a6e96')])
    col = k.mix(k.span(k.attr('depth'), 0.3, 0.08), col, '#3d9a9c')
    k.l.new(col, k.bsdf.inputs['Emission Color'])
    k.bsdf.inputs['Emission Strength'].default_value = 1.0
    return mat


WATER_CUT = water_cut()


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if MUD[j, i]:
        return 3
    if OLD[j, i]:
        return 2
    if GRASSY[j, i]:
        return 7 if FOREST[j, i] else 1
    return 0


def side(z, x, y):
    X, Y = plan_of(x, y)
    j, i = at(X, Y)
    if HEIGHT[j, i] < LEVEL:                      # under the water: its blue carried down over the floor's rounded edge
        return 6 if z > (HEIGHT[j, i] - 0.4) * S else 4
    return 5 if z > (HEIGHT[j, i] - 0.8) * S else 4


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S,
                   [sand(), grass(), old_ground(), material('sgRiverBed', '#b39b6c', 0.9, vary='#a68e62', vary_scale=60),
                    material('sgEarthCut', '#8e7656', 0.9, vary='#7c6648'), material('sgSandCut', '#cdb27c', 0.9, vary='#c0a46e'), WATER_CUT,
                    material('sgLitter', '#6a6a3c', 0.95, vary='#5c5c34', vary_scale=40, bump=0.6, bump_scale=600)],
                   pick, rings=420, segs=1400, side=side)
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
PX, PY = co[0::3] / S + PL.ox, co[1::3] / S + PL.oy
GV = sample(HEIGHT, PX, PY)
for name, values in (('depth', np.clip((LEVEL - GV) / 5.0, 0.0, 1.0)),
                     ('wet', np.clip(1.0 - np.abs(GV - LEVEL - 0.2) / 0.4, 0.0, 1.0) * (sample(RIVERM, PX, PY) < 0.5)),
                     ('ripple', sample(RIPPLE.astype(float), PX, PY)), ('slip', sample((SLIP & BARE & (DUNEH > 1.0)).astype(float), PX, PY))):
    land.data.attributes.new(name, 'FLOAT', 'POINT')
    land.data.attributes[name].data.foreach_set('value', values)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the sea: the set wave peeling over the bar, bores of whitewater running in
RIM = 1.0 - sstep(PL.reach - 4.0, PL.reach - 1.2, np.hypot(GX, GY))      # every wave dies away before the tile's edge: a flat cut


def breaker(x):
    """The set wave at `x`: where its crest runs (metres out from the water's edge, negative), how tall
    it stands, how far it has pitched its lip over (`curl`) and how far it has broken into a rolling bore
    (`broken`); curling in the middle, broken to both sides, dying away before the tile's edge."""
    vb = -8.0 + 0.5 * np.sin(x / 6.0 + 1.3)
    curl = np.exp(-((x + 1.0) / 7.5) ** 2)
    broken = np.clip(sstep(7.0, 14.0, x) + sstep(-9.0, -17.0, x), 0.0, 1.0)
    fade = sstep(PL.reach - 1.5, PL.reach - 8.0, np.hypot(x, y_of(x, vb)))
    return vb, (2.0 + 0.6 * curl - 0.6 * broken) * fade, curl * fade, broken * fade


def front_of(tall, broken):
    """How far the wave's face reaches in front of its crest."""
    return 0.32 * tall + 0.5 + 1.0 * broken


VB, TALL, CURL, BROKEN = breaker(GX)
BRK = 0.96 * TALL * np.exp(-((V - VB) / np.where(V < VB, 3.5, front_of(TALL, BROKEN))) ** 2)
SWELL = BRK.copy()
NEXT = VB - 7.0 + 0.8 * np.sin(GX / 6.5 + 2.1)    # the set's next wave, coming in behind
SWELL += 0.6 * (0.5 + 0.5 * np.sin(GX / 7.0 + 1.7)) * np.exp(-((V - NEXT) / np.where(V < NEXT, 3.5, 2.2)) ** 2)
BORE_LINES = ((-3.8, 0.35, 5.0, 0.7, 0.35), (-1.4, 0.25, 3.6, 2.0, 0.18))   # broken waves running in to the beach: where, swing, wavelength, phase, height


def bore_v(b, x):
    return b[0] + b[1] * np.sin(x / b[2] + b[3])


BORES = [(bore_v(b, GX), b[4]) for b in BORE_LINES]
for vb2, tall2 in BORES:
    SWELL += tall2 * np.exp(-((V - vb2) / np.where(V < vb2, 1.6, 0.7)) ** 2)
SHEETS = 0.65 * field(1.2, 1) + 0.35 * field(0.5, 2)
DENSE = sstep(VB + 0.5, VB + 2.0, V) * np.exp(-np.clip(V - VB - 2.0, 0.0, None) / 3.0)
for vb2, _ in BORES:
    DENSE = np.maximum(DENSE, 0.85 * np.exp(-((V - vb2 + 0.6) / 0.9) ** 2))
DENSE *= V < -0.1
WHITE = sstep(0.62 - 0.4 * DENSE, 0.7 - 0.4 * DENSE, SHEETS) * (DENSE > 0.04)                   # whitewater in sheets, thinning
SWELL += 0.1 * WHITE * DENSE
FOAM = np.maximum(WHITE * (0.55 + 0.45 * DENSE), BROKEN * np.exp(-((V - VB - 0.4) / 1.4) ** 2))
FOAM = np.maximum(FOAM, CURL * np.exp(-((V - VB - 0.9 * TALL) / 1.2) ** 2))
LIFT = np.clip((BRK / np.maximum(TALL, 0.5) - 0.62) / 0.34, 0.0, 1.0) * (1.0 - BROKEN) * sstep(0.8, 1.3, TALL)
SWELL *= RIM * (1.0 - RIVERM)
FOAM *= RIM * (1.0 - RIVERM)


def sea():
    """Clear water: the surface lets the light through, all but a little sky it mirrors. Over the bar and
    the shallows a turquoise wash, light scattered back from within (`wash`), with glints of sun; a paler
    turquoise up the set wave's back where the light comes through it (`lift`). The whitewater (`surf`)
    solid where the wave has just broken, torn into lace and holes as it thins, and lacy where the water
    laps the beach (`shoal`). The river a paler green-blue (`murk`), blending into the sea at its mouth. Inside, the water soaks up red
    first, then green, so the floor shows turquoise over the sand and deep blue further out."""
    mat = bpy.data.materials.new('sgSea')
    mat.use_nodes = True
    k = Nodes(mat)
    k.bsdf.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    k.bsdf.inputs['Roughness'].default_value = 0.22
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
    wash.inputs['Base Color'].default_value = lin('#52c4bc')
    wash.inputs['Roughness'].default_value = 0.3
    face = k.n.new('ShaderNodeBsdfPrincipled')
    face.inputs['Base Color'].default_value = lin('#58cfc6')
    face.inputs['Roughness'].default_value = 0.15
    murk = k.n.new('ShaderNodeBsdfPrincipled')
    murk.inputs['Base Color'].default_value = lin('#86c4b2')
    murk.inputs['Roughness'].default_value = 0.12
    for bsdf, fac in ((wash, k.span(k.attr('wash'), 0.0, 1.0, 0.0, 0.26)), (face, k.span(k.attr('lift'), 0.0, 1.0, 0.0, 0.65)),
                      (murk, k.span(k.attr('murk'), 0.0, 1.0, 0.0, 0.4))):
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
    soak = np.array([0.22, 0.07, 0.02]) / S      # what a metre of water soaks up, red, green, blue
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
wmesh = bpy.data.meshes.new('sgSea')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(sea())
wmesh.materials.append(WATER_CUT)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + [1] * (len(wf) - cut_from))
wmesh.polygons.foreach_set('use_smooth', [True] * cut_from + [False] * (len(wf) - cut_from))
PXW, PYW = np.array([v[0] for v in wv]) / S + PL.ox, np.array([v[1] for v in wv]) / S + PL.oy
shallow = LEVEL - sample(HEIGHT, PXW, PYW)
murky = sample(RIVERM, PXW, PYW)
for name, values in (('surf', sample(FOAM, PXW, PYW)), ('lift', sample(LIFT, PXW, PYW)), ('wash', np.clip((2.2 - shallow) / 1.4, 0.0, 1.0) * (1.0 - murky)),
                     ('depth', np.clip(shallow / 5.0, 0.0, 1.0)), ('shoal', np.clip(1.0 - shallow / 0.3, 0.0, 1.0) * (shallow > -0.3) * (1.0 - murky)),
                     ('murk', murky)):
    wmesh.attributes.new(name, 'FLOAT', 'POINT')
    wmesh.attributes[name].data.foreach_set('value', values)
bpy.context.collection.objects.link(bpy.data.objects.new('sgSea', wmesh))

# ------------------------------------------------------------------ the set wave's lip, pitching over where it curls; its foam
LIP = ((-0.42, -0.22, 0.10), (-0.22, -0.03, 0.10), (0.0, 0.0, 0.10), (0.2, -0.015, 0.09), (0.4, -0.08, 0.08), (0.56, -0.2, 0.07),
       (0.67, -0.38, 0.06), (0.71, -0.57, 0.05), (0.66, -0.74, 0.04), (0.56, -0.85, 0.03))    # forward, up, thick: in the wave's height, from its crest


def lip_mat():
    """The lip: glassy turquoise where it leaves the crest, the light coming through it, tearing into
    white along the crest as it pitches over and falls (`fall`)."""
    mat = material('sgLip', '#4cc6c4', 0.12)
    k = Nodes(mat)
    fall = k.attr('fall')
    col = k.ramp(fall, [(0.0, '#1f8aa3'), (0.2, '#55cdc6'), (0.3, '#b9e9e2')])
    tear = k.span(k.plus(fall, k.span(k.noise(0.3, detail=4.0), 0.0, 1.0, -0.2, 0.2)), 0.17, 0.27)
    col = k.mix(tear, col, '#f4f7f7')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.l.new(col, k.bsdf.inputs['Emission Color'])
    k.bsdf.inputs['Emission Strength'].default_value = 0.15
    return mat


def crest_line(x):
    return float(y_of(x, breaker(x)[0]))


def lift_point(x, vb, forward, up):
    """A point `forward` metres in front of the crest line at `x` (towards the beach) and `up` metres above the sea."""
    s = (crest_line(x + 0.01) - crest_line(x - 0.01)) / 0.02
    n = math.sqrt(1.0 + s * s)
    return PL.p(x - s / n * forward, float(y_of(x, vb)) + forward / n, LEVEL + up)


bm = bmesh.new()
fall_ = bm.verts.layers.float.new('fall')
loops = []
for x in np.arange(-12.0, 10.0, 0.2):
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
finish('sgLip', bm, lip_mat(), smooth_all=True)

FOAM_MAT = material('sgFoam', '#f3f6f5', 0.8, vary='#dfe8e7', vary_scale=300.0, bump=0.5, bump_scale=700.0)
FOAM_MAT.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = lin('#e6eff0')     # light scattered through the foam: no dark undersides
FOAM_MAT.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.35
piles, spray = [], []
for x in np.arange(-30.0, 30.0, 0.45):
    x += rng.uniform(-0.18, 0.18)
    vb, tall, curl, broken = (float(q) for q in breaker(x))
    if curl > 0.25:                               # where the lip lands: foam thrown up
        for n in range(5):
            f = tall * rng.uniform(0.5, 1.6) * (0.3 + 0.7 * curl)
            r = tall * (0.36 if n == 0 and rng.random() < 0.4 else rng.uniform(0.06, 0.22)) * (0.4 + 0.6 * curl)
            piles.append((lift_point(x, vb, f, 0.96 * tall * math.exp(-(f / float(front_of(tall, broken))) ** 2) + rng.uniform(0.1, 0.6) * r), r * S, rng.uniform(0.6, 0.9)))
    if broken > 0.15:                             # the broken wave: a rolling heap of foam
        for _ in range(6):
            f = rng.uniform(-0.8, 1.8)
            r = (0.12 + 0.6 * rng.random() ** 2) * (0.4 + 0.6 * broken)
            w = 3.5 if f < 0.0 else float(front_of(tall, broken))
            piles.append((lift_point(x, vb, f, 0.96 * tall * math.exp(-(f / w) ** 2) + rng.uniform(0.0, 0.45) * r), r * S, rng.uniform(0.55, 0.85)))
    if curl > 0.35 or broken > 0.3:               # spray blown back off the crest
        r = rng.uniform(0.3, 0.6)
        spray.append((lift_point(x, vb, rng.uniform(-1.2, 0.2), 0.96 * tall + rng.uniform(0.15, 0.6)), r * S, 0.55))
    for b in BORE_LINES:                          # the bores' rolling fronts of foam
        y2 = float(y_of(x, bore_v(b, x) + rng.uniform(-0.15, 0.35)))
        if PL.r(x, y2) < PL.reach - 3.0 and RIVERM[at(x, y2)] < 0.05:
            r = rng.uniform(0.12, 0.3) * b[4] / 0.32 + 0.05
            piles.append((PL.p(x, y2, LEVEL + float(sample(SWELL, x, y2)) + 0.2 * r), r * S, 0.5))
clumps = 0
for _ in range(9000):                             # the whitewater's lumps where it runs on thick
    x, v = rng.uniform(-32.0, 32.0), rng.uniform(-8.0, -0.3)
    y = float(y_of(x, v))
    j, i = at(x, y)
    if clumps < 380 and WHITE[j, i] > 0.6 and DENSE[j, i] > 0.3 and RIVERM[j, i] < 0.1 and PL.r(x, y) < PL.reach - 3.0:
        clumps += 1
        piles.append((PL.p(x, y, LEVEL + SWELL[j, i] + 0.03), rng.uniform(0.18, 0.4) * S, 0.4))
SPRAY = material('sgSpray', '#f4f7f7', 0.9)
veil = SPRAY.node_tree.nodes
see = veil.new('ShaderNodeMixShader')             # half see-through: a veil, not a lump
see.inputs[0].default_value = 0.4
SPRAY.node_tree.links.new(veil['Principled BSDF'].outputs[0], see.inputs[1])
SPRAY.node_tree.links.new(veil.new('ShaderNodeBsdfTransparent').outputs[0], see.inputs[2])
SPRAY.node_tree.links.new(see.outputs[0], veil['Material Output'].inputs['Surface'])
for name, mat_, blobs in (('sgFoamPiles', FOAM_MAT, piles), ('sgSpray', SPRAY, spray)):
    blob_cloud(name, mat_, [b for b in blobs if math.hypot(b[0].x, b[0].y) + b[1] < PL.reach * S - 3.0 * S], subdivisions=2)

# ------------------------------------------------------------------ beach grass lining the crests, in clumps over the grassed ground
TUFT = [material('sgTuft', '#7c9644', 0.9, vary='#88a04c', vary_scale=60),
        material('sgTuftGold', '#a9a45c', 0.9, vary='#b5ad66', vary_scale=60)]
TUFTS_BM = [bmesh.new(), bmesh.new()]


def tuft(bm, x, y, h, seed):
    """A tuft of beach grass: a fountain of narrow blades from one root, arching out and over."""
    lr = random.Random(seed)
    z = ground(x, y) - 0.03
    for k in range(12):
        a = 2.0 * math.pi * k / 12 + lr.uniform(-0.25, 0.25)
        lean, length = lr.uniform(0.15, 0.6), h * lr.uniform(0.7, 1.1)
        ca, sa = math.cos(a), math.sin(a)
        mid_out, mid_up = 0.06 + 0.55 * length * math.sin(0.7 * lean), 0.55 * length * math.cos(0.7 * lean)
        tip_out, tip_up = mid_out + 0.45 * length * math.sin(1.7 * lean), mid_up + 0.45 * length * math.cos(1.7 * lean)
        base = [bm.verts.new(PL.p(x + 0.06 * ca - q * 0.045 * sa, y + 0.06 * sa + q * 0.045 * ca, z)) for q in (-1, 1)]
        mid = [bm.verts.new(PL.p(x + mid_out * ca - q * 0.03 * sa, y + mid_out * sa + q * 0.03 * ca, z + mid_up)) for q in (-1, 1)]
        tip = bm.verts.new(PL.p(x + tip_out * ca, y + tip_out * sa, z + tip_up))
        bm.faces.new((base[0], base[1], mid[1], mid[0]))
        bm.faces.new((mid[0], mid[1], tip))


tufted = 0
for _ in range(60000):
    x, y = rng.uniform(-36.0, 36.0), rng.uniform(-14.0, 34.0)
    j, i = at(x, y)
    if PL.r(x, y) > PL.reach - 1.0 or FOREST[j, i] or BEACH[j, i] or CARVED[j, i] or SANDBANK[j, i]:
        continue
    if GRASSY[j, i]:                              # thick in the drifts, thinning to their edges
        dense = float(sstep(0.4, 0.7, DRIFT[j, i]))
    elif SLIP[j, i]:
        continue
    else:                                         # a few pioneers out on the bare sand by the drifts
        dense = 0.06 * float(sstep(0.3, 0.42, DRIFT[j, i]))
    if rng.random() > dense or float(to_line(BOARD, x, y)) < 1.2 or float(to_line(TRAIL, x, y)) < 0.6:
        continue
    tufted += 1
    tuft(TUFTS_BM[int(rng.random() < 0.35)], x, y, rng.uniform(0.35, 0.75), tufted)
    if tufted >= 2600:
        break
for n, (mat_, bm_t) in enumerate(zip(TUFT, TUFTS_BM)):
    finish(f'sgTufts{n}', bm_t, mat_, smooth_all=True)

# ------------------------------------------------------------------ the excavation in the blowout: the trench strung out on stakes, a sieve, buckets, a tarp; the shards
CA, SA = math.cos(TA), math.sin(TA)


def tp(u, v):
    """A point u metres along the trench and v across it, from its middle."""
    return TX + u * CA - v * SA, TY + u * SA + v * CA


for u in (-1.0, -0.5, 0.0, 0.5, 1.0):             # the trench strung out in squares on stakes
    for v in (-1.0, 1.0):
        x, y = tp(u * (TW / 2 + 0.05), v * (TD / 2 + 0.05))
        K.turned_box('stake', x, y, 0.08, 0.08, TZ - 0.2, TZ + 0.48, TA)
for u in (-1.0, 1.0):
    x, y = tp(u * (TW / 2 + 0.05), 0.0)
    K.turned_box('stake', x, y, 0.08, 0.08, TZ - 0.2, TZ + 0.48, TA)
for v in (-1.0, 0.0, 1.0):
    x, y = tp(0.0, v * (TD / 2 + 0.05))
    K.turned_box('string', x, y, TW + 0.1, 0.07, TZ + 0.36, TZ + 0.43, TA)
for u in (-1.0, -0.5, 0.0, 0.5, 1.0):
    x, y = tp(u * (TW / 2 + 0.05), 0.0)
    K.turned_box('string', x, y, TD + 0.1, 0.07, TZ + 0.36, TZ + 0.43, TA + math.pi / 2)
SVX, SVY = tp(-TW / 2 - 1.6, 0.8)                 # the sieve on its legs
sz = ground(SVX, SVY)
for u, v in ((-0.5, -0.3), (-0.5, 0.3), (0.5, -0.3), (0.5, 0.3)):
    x, y = SVX + u * CA - v * SA, SVY + u * SA + v * CA
    K.turned_box('stake', x, y, 0.07, 0.07, sz - 0.1, sz + 0.9, TA)
K.turned_box('stake', SVX, SVY, 1.15, 0.75, sz + 0.86, sz + 0.98, TA)
K.turned_box('sieve', SVX, SVY, 0.95, 0.55, sz + 0.9, sz + 0.99, TA)
poles = [tp(-2.9, 1.6), tp(2.9, 1.6), tp(2.9, 3.7), tp(-2.9, 3.7)]   # the tarp, a lean-to behind the trench for shade
tops = [ground(x, y) + h for (x, y), h in zip(poles, (2.1, 2.1, 1.6, 1.6))]
for (x, y), zt in zip(poles, tops):
    K.turned_box('pole', x, y, 0.07, 0.07, zt - 2.4, zt, TA)
bm_t = K.bm('tarp')
add_prism(bm_t, [bm_t.verts.new(PL.p(x, y, zt + 0.06)) for (x, y), zt in zip(poles, tops)], [bm_t.verts.new(PL.p(x, y, zt)) for (x, y), zt in zip(poles, tops)])
for (u, v), mat_ in (((TW / 2 + 0.7, 1.9), 'bucket'), ((TW / 2 + 1.2, 1.5), 'bucketYellow'), ((-TW / 2 - 0.7, -1.9), 'bucket'), ((-TW / 2 - 0.4, 2.2), 'bucketYellow')):
    x, y = tp(u, v)
    K.turned_box(mat_, x, y, 0.32, 0.32, ground(x, y) - 0.05, ground(x, y) + 0.34, TA + 0.4)
KEEP = [(SPX, SPY, 1.1), (SVX, SVY, 1.0)] + [(x, y, 0.4) for x, y in poles]
shards = 0
for _ in range(4000):
    x, y = BX + rng.uniform(-6.0, 6.0), BY + rng.uniform(-7.2, 6.9)
    j, i = at(x, y)
    if not CARVED[j, i] or TRENCH[j, i] or ELL[j, i] > 0.9 or any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in KEEP):
        continue
    shards += 1
    if shards > 64:
        break
    z = ground(x, y)
    K.turned_box('shard' if rng.random() < 0.6 else 'shardDark', x, y, rng.uniform(0.25, 0.45), rng.uniform(0.15, 0.3), z - 0.03, z + 0.06, rng.uniform(0.0, math.pi))
for u, v in ((-1.7, -0.6), (-0.9, 0.75), (1.35, -0.3), (1.95, 0.7), (0.2, -0.8)):   # and in the trench's floor
    x, y = tp(u, v)
    K.turned_box('shard', x, y, 0.32, 0.2, TZ - 1.03, TZ - 0.94, rng.uniform(0.0, math.pi))

# ------------------------------------------------------------------ the boardwalk from the bure over the foredune to the beach, on posts
pts = []
for (ax, ay), (bx, by) in zip(BOARD, BOARD[1:]):
    n = max(1, int(math.hypot(bx - ax, by - ay) / 0.5))
    pts += [(ax + (bx - ax) * t / n, ay + (by - ay) * t / n) for t in range(n)]
pts.append(BOARD[-1])
gz = [ground(x, y) for x, y in pts]
lift_ = [max(gz[max(0, k - 3):k + 4]) + 0.45 for k in range(len(pts))]    # over the ground's bumps, never into them
deck = [sum(lift_[max(0, k - 2):k + 3]) / len(lift_[max(0, k - 2):k + 3]) for k in range(len(pts))]
for k in range(len(pts) - 1):
    (x0, y0), (x1, y1) = pts[k], pts[k + 1]
    a = math.atan2(y1 - y0, x1 - x0)
    zc = max(deck[k], deck[k + 1])
    mx_, my_ = (x0 + x1) / 2, (y0 + y1) / 2
    K.turned_box('deck', mx_, my_, math.hypot(x1 - x0, y1 - y0) + 0.03, 1.5, zc - 0.1, zc, a)
    for s_ in (-1, 1):
        ox, oy = -math.sin(a) * 0.72 * s_, math.cos(a) * 0.72 * s_
        K.turned_box('rail', mx_ + ox, my_ + oy, math.hypot(x1 - x0, y1 - y0) + 0.03, 0.07, zc + 0.82, zc + 0.9, a)
        if k % 3 == 0:
            K.turned_box('rail', x0 + ox, y0 + oy, 0.1, 0.1, ground(x0 + ox, y0 + oy) - 0.3, zc + 0.9, a)

# ------------------------------------------------------------------ the bure on its raised platform: reed walls, a steep thatched roof, its ridge beam
BUX, BUY = -29.0, -7.6
zb = min(ground(BUX + u, BUY + v) for u in (-3.7, 0.0, 3.7) for v in (-2.9, 0.0, 2.9))
K.box('yavu', BUX - 3.7, BUY - 2.9, BUX + 3.7, BUY + 2.9, zb - 0.6, zb + 0.5)
K.box('yavu', BUX - 0.8, BUY - 3.6, BUX + 0.8, BUY - 2.9, zb - 0.4, zb + 0.15)
K.box('reed', BUX - 3.0, BUY - 2.2, BUX + 3.0, BUY + 2.2, zb + 0.5, zb + 2.6)
K.box('dark', BUX - 0.55, BUY - 2.27, BUX + 0.55, BUY - 2.18, zb + 0.5, zb + 2.15)
for wx in (-2.0, 2.0):
    K.box('dark', BUX + wx - 0.4, BUY - 2.27, BUX + wx + 0.4, BUY - 2.18, zb + 1.3, zb + 1.95)
bm_r = K.bm('thatch')
add_prism(bm_r, [bm_r.verts.new(PL.p(BUX + u, BUY + v, zb + 2.5)) for u, v in ((-3.7, -2.9), (3.7, -2.9), (3.7, 2.9), (-3.7, 2.9))],
          [bm_r.verts.new(PL.p(BUX + u, BUY + v, zb + 7.0)) for u, v in ((-1.6, -0.1), (1.6, -0.1), (1.6, 0.1), (-1.6, 0.1))])
K.box('thatch', BUX - 3.78, BUY - 2.98, BUX + 3.78, BUY + 2.98, zb + 2.2, zb + 2.52)
K.box('ridge', BUX - 2.4, BUY - 0.25, BUX + 2.4, BUY + 0.25, zb + 6.85, zb + 7.3)
for ex in (-2.55, 2.55):
    K.box('dark', BUX + ex - 0.18, BUY - 0.3, BUX + ex + 0.18, BUY + 0.3, zb + 6.8, zb + 7.35)

# ------------------------------------------------------------------ ironwood trees, the forest behind the dunes, coconut palms along the river
BARK = material('sgBark', '#4e4036', 0.9, vary='#5c4c40', vary_scale=200)
IRON = [material('sgIronwood', '#56664a', 0.9, vary='#4c5c42', vary_scale=60), material('sgIronwoodDark', '#475840', 0.9, vary='#3f5039', vary_scale=60)]
CANOPY = [material('sgCanopy', '#3f5f2e', 0.9, vary='#4a6c35', vary_scale=60), material('sgCanopyLight', '#56783a', 0.9, vary='#62843f', vary_scale=60),
          material('sgCanopyDark', '#33502a', 0.9, vary='#3b5a30', vary_scale=60)]
for mat_ in IRON + CANOPY:                        # light through the leaves: no black holes under the crowns
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.2
trunks = bmesh.new()
iron, canopy = [[], []], [[], [], []]


def trunk(x, y, z0, h, r0):
    rings_ = []
    for t in (0.0, 0.5, 1.0):
        r = r0 * (1.0 - 0.6 * t)
        rings_.append([trunks.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / 7), y + r * math.sin(2 * math.pi * k / 7), z0 - 0.3 + (h + 0.3) * t)) for k in range(7)])
    for a, b in zip(rings_, rings_[1:]):
        for k in range(7):
            trunks.faces.new((a[k], a[(k + 1) % 7], b[(k + 1) % 7], b[k]))


def ironwood(x, y, h, seed):
    """An ironwood: a tall trunk, its wispy grey-green foliage a ragged column, widest low down and thinning to the top."""
    lr = random.Random(seed)
    z0 = ground(x, y)
    trunk(x, y, z0, 0.85 * h, 0.22)
    for n in range(8):
        t = (n + lr.uniform(0.0, 0.8)) / 8.0
        env = h * 0.2 * (1.0 - 0.6 * t) + 0.3
        a, d = lr.uniform(0.0, 2.0 * math.pi), env * lr.uniform(0.1, 0.4)
        iron[lr.random() < 0.3].append((PL.p(x + d * math.cos(a), y + d * math.sin(a), z0 + h * (0.4 + 0.58 * t)), env * lr.uniform(0.75, 0.95) * S, 0.8))


for n, (x, y, h) in enumerate(((-33.0, -3.0, 10.0), (-30.0, 0.5, 9.0), (-26.0, -3.5, 8.0), (-33.5, 4.0, 10.5), (-27.5, 5.5, 9.5),
                               (12.5, -10.0, 7.5), (31.5, -1.5, 7.0))):
    ironwood(x, y, h, n)
for gx in range(-10, 11):
    for gy in range(7, 11):
        x, y = gx * 3.6 + rng.uniform(-1.4, 1.4), gy * 3.6 + rng.uniform(-1.4, 1.4)
        j, i = at(x, y)
        if not FOREST[j, i] or GAP[j, i] < 2.0 or PL.r(x, y) > PL.reach - 4.0:
            continue
        h, z0, m = rng.uniform(6.0, 9.0), ground(x, y), rng.randrange(3)
        trunk(x, y, z0, 0.35 * h, 0.3)
        for _ in range(rng.randint(2, 3)):
            r = rng.uniform(1.9, 2.7)
            canopy[m].append((PL.p(x + rng.uniform(-1.0, 1.0), y + rng.uniform(-1.0, 1.0), z0 + h - 0.9 * r + rng.uniform(-0.4, 0.4)), r * S, 0.85))

TRUNK = cavity(material('sgPalmTrunk', '#857a69', 0.9, vary='#6f6556', vary_scale=200, bump=0.8, bump_scale=900), 0.02, 0.5)
FROND_MATS = [material('sgFrond', '#4f7a2c', 0.7, vary='#5d8a33', vary_scale=40, sss=0.1),
              material('sgFrondLight', '#76973a', 0.7, vary='#86a544', vary_scale=40, sss=0.1),
              material('sgFrondDry', '#9a8f4a', 0.8, vary='#a89a56', vary_scale=40)]
for mat_ in FROND_MATS:
    bsdf = mat_.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.25
FRONDS = [bmesh.new() for _ in FROND_MATS]
PALM_TRUNKS = bmesh.new()
COCO, CROWNS = [], []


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


def palm(x, y, h, lean, a_lean, seed):
    """A coconut palm: its trunk curving as it leans, the crown, fronds in two greens and a dead one
    hanging, its nuts."""
    lr = random.Random(seed)
    z0 = ground(x, y)
    ca, sa = math.cos(a_lean), math.sin(a_lean)
    vs = []
    for i in range(9):
        t = i / 8
        cx, cy = x + lean * t ** 1.7 * ca, y + lean * t ** 1.7 * sa
        r = 0.26 - 0.08 * t + 0.14 * (1 - t) ** 8
        vs.append([PALM_TRUNKS.verts.new(PL.p(cx + r * math.cos(2 * math.pi * k / 8), cy + r * math.sin(2 * math.pi * k / 8), z0 - 0.3 + (h + 0.3) * t))
                   for k in range(8)])
    for a, b in zip(vs, vs[1:]):
        for k in range(8):
            PALM_TRUNKS.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]))
    tx, ty = x + lean * ca, y + lean * sa
    for f in range(13):
        leaf(FRONDS[f % 2], tx, ty, z0 + h + 0.3, 2 * math.pi * f / 13 + seed, lr.uniform(3.6, 4.6), lr.uniform(0.7, 1.1), lr.uniform(2.2, 3.2), 0.7)
    for f in range(3):
        leaf(FRONDS[0], tx, ty, z0 + h + 0.5, 2 * math.pi * (f + 0.5) / 3 + seed, 2.4, 1.6, 0.5, 0.5)
    leaf(FRONDS[2], tx, ty, z0 + h - 0.1, lr.uniform(0.0, 2.0 * math.pi), 3.0, 0.1, 2.9, 0.5)
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.uniform(-0.3, 0.3)
        COCO.append((PL.p(tx + 0.35 * math.cos(a), ty + 0.35 * math.sin(a), z0 + h - 0.3 + lr.uniform(-0.15, 0.15)), 0.2 * S, 1.0))
    CROWNS.append((PL.p(tx, ty, z0 + h - 0.2), 0.45 * S, 1.3))


palms, crowns_at, feet = 0, [], [(12.5, -10.0), (31.5, -1.5)]
for _ in range(6000):                             # a loose grove on the banks by the river's mouth: each crown clear of the others as seen
    x, y = (rng.uniform(27.0, 36.0), rng.uniform(-15.0, 20.0)) if rng.random() < 0.7 else (rng.uniform(11.0, 18.0), rng.uniform(-15.0, -7.0))
    j, i = at(x, y)
    if PL.r(x, y) > PL.reach - 5.5 or GAP[j, i] < 1.2 or GAP[j, i] > 9.0 or DUNEH[j, i] > 1.0 or HEIGHT[j, i] < LEVEL + 0.2:
        continue
    h, lean, a = rng.uniform(6.5, 12.5), rng.uniform(0.4, 3.2), rng.uniform(0.0, 2.0 * math.pi)
    tx, ty = x + lean * math.cos(a), y + lean * math.sin(a)
    sx_, sy_ = 0.990 * tx + 0.139 * ty, 0.914 * (ground(x, y) + h) + 0.407 * (0.990 * ty - 0.139 * tx)
    if any(math.hypot(sx_ - qx, sy_ - qy) < 6.5 for qx, qy in crowns_at) or any(math.hypot(x - qx, y - qy) < 2.6 for qx, qy in feet):
        continue
    crowns_at.append((sx_, sy_))
    feet.append((x, y))
    palms += 1
    palm(x, y, h, lean, a, palms)
    if palms >= 8:
        break
for x, y, a in ((-24.0, -15.2, -1.9), (-21.5, -7.0, -1.4)):
    palms += 1
    palm(x, y, rng.uniform(8.5, 10.5), 1.2, a, palms)
finish('sgTrunks', trunks, BARK, smooth_all=True)
finish('sgPalmTrunks', PALM_TRUNKS, TRUNK, smooth_all=True)
for n, (mat_, bm_f) in enumerate(zip(FROND_MATS, FRONDS)):
    finish(f'sgFronds{n}', bm_f, mat_, smooth_all=True)
blob_cloud('sgCoconuts', material('sgCoco', '#6b6b2a', 0.6), COCO, subdivisions=1)
blob_cloud('sgPalmCrowns', material('sgCrown', '#6a5a3c', 0.9), CROWNS, subdivisions=1)
for n, (mat_, blobs) in enumerate(zip(IRON, iron)):
    blob_cloud(f'sgIron{n}', mat_, blobs, subdivisions=2)
for n, (mat_, blobs) in enumerate(zip(CANOPY, canopy)):
    blob_cloud(f'sgCanopy{n}', mat_, blobs, subdivisions=2)

K.build({'stake': material('sgStake', '#8e7152', 0.85, vary='#7c6246', vary_scale=200), 'string': material('sgString', '#f0ede2', 0.7),
         'sieve': material('sgSieve', '#3d3b36', 0.8), 'tarp': material('sgTarp', '#2f6aa8', 0.6), 'pole': material('sgPole', '#c9c6bc', 0.5),
         'shard': material('sgShard', '#a8653e', 0.8, vary='#b8744a', vary_scale=300), 'shardDark': material('sgShardDark', '#7e4c32', 0.8),
         'bucket': material('sgBucket', '#2e2f31', 0.6), 'bucketYellow': material('sgBucketYellow', '#d9a62e', 0.5),
         'deck': material('sgDeck', '#a08562', 0.85, vary='#8f7556', vary_scale=200), 'rail': material('sgRail', '#86694c', 0.85),
         'yavu': material('sgYavu', '#857a6a', 0.9, vary='#766b5c', vary_scale=200, bump=0.8, bump_scale=700),
         'reed': material('sgReed', '#cdb489', 0.85, vary='#bfa57a', vary_scale=200, bump=0.5, bump_scale=900),
         'dark': material('sgDark', '#2e2925', 0.8), 'thatch': material('sgThatch', '#9c875c', 0.95, vary='#8c7850', vary_scale=150, bump=1.0, bump_scale=900),
         'ridge': material('sgRidge', '#5a4634', 0.85)}, 'sg')

# ------------------------------------------------------------------ the people: archaeologists, visitors on the boardwalk and the trail, on the beach and a crest


def crest_at(c, s_, back):
    """The plan point `back` metres downwind of chain `c`'s crest (upwind negative), `s_` along it."""
    u0, drift, lobe, wl, ph, _ = CHAINS[c][0]
    return unframe(u0 + drift * s_ + lobe * math.sin(s_ / wl + ph) + back, s_)


spots = [(*tp(0.6, 0.1), TZ - 1.0), (*tp(-TW / 2 - 1.6, 1.45), None), (*tp(TW / 2 + 1.0, -0.5), None),
         (-15.0, -8.55, None), (-12.5, -8.6, None), (*tp(-1.6, -0.5), TZ - 1.0), (-6.0, float(shore_y(-6.0)) + 2.0, None), (-4.8, float(shore_y(-4.8)) + 1.5, None),
         (8.0, float(shore_y(8.0)) + 0.4, None), (10.6, float(shore_y(10.6)) + 3.0, None),
         (*crest_at(1, 8.0, -0.5), None), (*crest_at(1, 9.0, -0.7), None)]
spots = [(x, y, ground(x, y) if z is None else z) for x, y, z in spots]
spots += [(pts[k][0], pts[k][1], deck[k]) for k in (5, 11, 19, 24) if k < len(pts)]
K.people(spots, PL.people_scale(1.0), seed=7511961)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('sigatoka-dunes')

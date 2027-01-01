# The Ajanta Caves (Maharashtra) in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the
# horseshoe of dark basalt cliff curving round the Waghora's gorge, its lava flows laid one over another, each
# flow's hard rock standing out over a weathered foot and stepping back in a ledge of dry grass and scrub, its top
# rounding back onto the plateau where the teak grows in groups. Cut into the cliff along the curve, seven caves,
# each a real recess with its own floor, walls and dark hall behind: the monasteries (Caves 1, 2, 16 and 17) with
# their rock-cut verandas, a row of pillars across each (square moulded bases, octagonal collars, round shafts with
# a carved band, ribbed cushion capitals, abaci and long brackets under the beam), the frieze of carved panels, the
# cornice and the row of little horseshoe arches over it, the pilasters at the ends, the doorways and windows in
# the veranda's back wall in their carved frames, the shrine's Buddha in the dark beyond; Cave 6, two storeys of
# verandas one over the other behind a balcony; the prayer halls, Cave 19 in its forecourt with the great horseshoe
# window in its keeled frames over a pillared porch, seated Buddhas in arched niches between pilasters each side,
# and Cave 26 behind its pillared veranda, its window larger, its side bays carved with rows of Buddhas in niches,
# the stupa in each dark hall. The overhanging brow of natural rock over every front. Along the caves the paved
# path with its parapet, flights of steps between the caves' levels and down the end of the horseshoe; the steep
# stair down the bank to the footbridge, the path up the hill inside the bend to the viewpoint and its shelter. The
# river's rocky bed below, its pools between water-worn slabs and boulders, level with the turf where it runs off
# the tile; scrub on the ledges and the bank, teak on the hill and the plateau, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P ajanta.py -- ajanta-1024.png 1024 ajanta.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.030)
S = PL.S
REACH = PL.reach                                                    # the base's radius in metres
K = Kit(PL)
rng = random.Random(19826)

CA, SA = math.cos(math.radians(32)), math.sin(math.radians(32))   # the site turned to the camera: a to the right, b away
CB, R = -6.0, 30.0                                                  # the horseshoe's middle (0, CB) and the caves' radius
TH_A, TH_B = -20.0, 200.0                                           # the cliff's ends, in degrees round the middle
TH_C0, TH_C1 = 8.0, 172.0                                           # the caves' stretch
T_TOP = 31.0                                                        # the cliff's top over the river, at the bend's back
T_LOW = 20.5                                                        # and over the caves at the two ends
ZB = 3.4                                                            # the cliff face's foot, under the path everywhere
ZN_TOP = T_TOP + 0.8
EPSZ = 0.06
D_BANK, D_BENCH = 17.0, R - 5.8                                     # the bank's foot and the path's terrace
VP = (4.0, -24.0)                                                   # the viewpoint on the knoll inside the bend


# ------------------------------------------------------------------ where things are
def site(a, b):
    return CA * a + SA * b, -SA * a + CA * b


def unsite(x, y):
    return CA * x - SA * y, SA * x + CA * y


def polar(a, b):
    """Distance from the horseshoe's middle and the angle round it in degrees, -90 to 270."""
    th = math.degrees(math.atan2(b - CB, a))
    return math.hypot(a, b - CB), th + 360.0 if th < -90.0 else th


def at(d, th):
    t = math.radians(th)
    return d * math.cos(t), CB + d * math.sin(t)


def nz(a, b, f, seed):
    return mnoise.noise(Vector((a * f + seed * 17.31, b * f - seed * 9.17, seed * 3.71)))


def d_rim(th):
    """How far from the horseshoe's middle the tile's edge is, along angle th."""
    s_ = math.sin(math.radians(th))
    return -CB * s_ + math.sqrt(CB * CB * s_ * s_ - CB * CB + REACH * REACH)


# ------------------------------------------------------------------ materials
def tone(mat, pale, dark, scale, amount):
    """Broad drifts of a paler and a darker tone, and the undersides darker."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    nzn = n.new('ShaderNodeTexNoise')
    nzn.inputs['Scale'].default_value = 1.0 / (scale * S)
    nzn.inputs['Detail'].default_value = 2.0
    l.new(geo.outputs['Position'], nzn.inputs['Vector'])
    rmp = n.new('ShaderNodeValToRGB')
    rmp.color_ramp.elements[0].position, rmp.color_ramp.elements[1].position = 0.35, 0.65
    rmp.color_ramp.elements[0].color = (*lin(dark)[:3], 1.0)
    rmp.color_ramp.elements[1].color = (*lin(pale)[:3], 1.0)
    l.new(nzn.outputs['Fac'], rmp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type, mix.blend_type = 'RGBA', 'MIX'
    mix.inputs['Factor'].default_value = amount
    l.new(src, mix.inputs[6])
    l.new(rmp.outputs['Color'], mix.inputs[7])
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], sep.inputs['Vector'])
    under = n.new('ShaderNodeMapRange')
    under.clamp = True
    l.new(sep.outputs['Z'], under.inputs['Value'])
    under.inputs['From Min'].default_value, under.inputs['From Max'].default_value = -0.1, -0.8
    under.inputs['To Min'].default_value, under.inputs['To Max'].default_value = 0.0, 0.35
    mix2 = n.new('ShaderNodeMix')
    mix2.data_type, mix2.blend_type = 'RGBA', 'MULTIPLY'
    l.new(under.outputs['Result'], mix2.inputs['Factor'])
    l.new(mix.outputs[2], mix2.inputs[6])
    mix2.inputs[7].default_value = (0.55, 0.53, 0.5, 1.0)
    l.new(mix2.outputs[2], base)
    return mat


def lava_bands(mat, period, strength):
    """The lava's thin beds pressed into the rock as level grooves (no lines drawn)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    geo = n.new('ShaderNodeNewGeometry')
    wave = n.new('ShaderNodeTexWave')
    wave.bands_direction = 'Z'
    wave.inputs['Scale'].default_value = math.pi / 10.0 / (period * S)
    wave.inputs['Distortion'].default_value = 2.5
    wave.inputs['Detail'].default_value = 2.0
    l.new(geo.outputs['Position'], wave.inputs['Vector'])
    bn = n.new('ShaderNodeBump')
    bn.inputs['Strength'].default_value = strength
    bn.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bn.inputs['Height'])
    if bsdf.inputs['Normal'].links:
        l.new(bsdf.inputs['Normal'].links[0].from_socket, bn.inputs['Normal'])
    l.new(bn.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def topped(mat, colour, lo, hi):
    """Dry grass on every flatter step of the rock: blended by the surface's own (smooth) slope, so its
    edges follow the ledges' curves rather than the mesh's faces."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], sep.inputs['Vector'])
    nzn = n.new('ShaderNodeTexNoise')
    nzn.inputs['Scale'].default_value = 1.0 / (2.5 * S)
    nzn.inputs['Detail'].default_value = 3.0
    l.new(geo.outputs['Position'], nzn.inputs['Vector'])
    add = n.new('ShaderNodeMath')
    add.operation = 'MULTIPLY_ADD'
    l.new(nzn.outputs['Fac'], add.inputs[0])
    add.inputs[1].default_value, add.inputs[2].default_value = 0.3, -0.15
    add2 = n.new('ShaderNodeMath')
    add2.operation = 'ADD'
    l.new(sep.outputs['Z'], add2.inputs[0])
    l.new(add.outputs['Value'], add2.inputs[1])
    rng_ = n.new('ShaderNodeMapRange')
    rng_.clamp = True
    l.new(add2.outputs['Value'], rng_.inputs['Value'])
    rng_.inputs['From Min'].default_value, rng_.inputs['From Max'].default_value = lo, hi
    mix = n.new('ShaderNodeMix')
    mix.data_type, mix.blend_type = 'RGBA', 'MIX'
    l.new(rng_.outputs['Result'], mix.inputs['Factor'])
    l.new(src, mix.inputs[6])
    mix.inputs[7].default_value = (*lin(colour)[:3], 1.0)
    l.new(mix.outputs[2], base)
    return mat


def u_mat(name, base, rough, vary, size, bump, grain):
    """A material whose variation is `size` metres across and bump grain `grain` metres."""
    return material(name, base, rough, vary=vary, vary_scale=1.0 / (size * S), bump=bump, bump_scale=1.0 / (grain * S))


M['ajRock'] = lava_bands(topped(tone(cavity(u_mat('ajRock', '#635a50', 0.93, '#574f46', 3.0, 0.55, 0.25), 0.03, 0.5), '#7f7467', '#4d463f', 9.0, 0.35),
                               '#6d8c3a', 0.5, 0.68), 0.9, 0.3)
M['ajCut'] = tone(cavity(u_mat('ajCut', '#7a6f62', 0.9, '#6f655a', 4.0, 0.3, 0.2), 0.03, 0.45), '#8d8172', '#5f574e', 6.0, 0.3)
M['ajCarve'] = tone(cavity(u_mat('ajCarve', '#988872', 0.86, '#8c7c67', 3.0, 0.3, 0.12), 0.025, 0.4), '#aa9a83', '#6f6253', 5.0, 0.28)
M['ajPave'] = cavity(u_mat('ajPave', '#bcb3a3', 0.85, '#aea594', 2.0, 0.2, 0.15), 0.02, 0.55)
M['ajWall'] = cavity(rubble('ajWall', '#a99d8a', '#c2b7a5', 0.9, 0.45, S, vary='#9a8e7b', joint=0.07), 0.02, 0.55)
M['ajGrass'] = u_mat('ajGrass', '#64923c', 0.95, '#6f9c44', 7.0, 0.35, 0.3)
M['ajLedge'] = u_mat('ajLedge', '#6a8c3c', 0.95, '#7a9846', 3.0, 0.4, 0.25)
M['ajBench'] = u_mat('ajBench', '#8f8474', 0.93, '#83786a', 3.0, 0.3, 0.2)
M['ajBed'] = cavity(u_mat('ajBed', '#958e82', 0.88, '#857e72', 2.5, 0.45, 0.3), 0.03, 0.55)
M['ajWater'] = u_mat('ajWater', '#2a564c', 0.24, '#2f5f54', 8.0, 0.04, 1.5)
M['ajEarth'] = u_mat('ajEarth', '#a38463', 0.93, '#96785a', 2.0, 0.25, 0.2)
M['ajBoulder'] = cavity(u_mat('ajBoulder', '#665e55', 0.9, '#776e63', 1.5, 0.5, 0.2), 0.03, 0.5)
M['ajScrub'] = u_mat('ajScrub', '#4f7430', 0.9, '#5c8036', 1.5, 0.4, 0.3)
M['ajScrubDry'] = u_mat('ajScrubDry', '#6f8a3a', 0.92, '#7a9040', 1.5, 0.4, 0.3)
M['ajRail'] = material('ajRail', '#3c3a37', 0.5, metallic=0.4)
M['ajRoof'] = cavity(u_mat('ajRoof', '#8e8579', 0.85, '#81786c', 1.5, 0.25, 0.15), 0.02, 0.5)

# ------------------------------------------------------------------ the caves along the curve, right to left
# (the two great chaitya halls set at the bend's back, facing the view, where the cliff is tallest)
CAVES = [('1', 'vihara', 13.0, 5.4, 6), ('6', 'double', 11.5, 5.2, 4), ('19', 'chaitya19', 11.0, 6.0, 2),
         ('26', 'chaitya26', 16.0, 6.2, 4), ('17', 'vihara', 13.0, 5.8, 6), ('2', 'vihara', 12.0, 5.6, 4)]
HIGH = {'vihara': 9.3, 'double': 13.4, 'chaitya19': 14.6, 'chaitya26': 16.8}         # each front's top over its floor
DEPTH = {'vihara': 1.0, 'double': 1.0, 'chaitya19': 4.5, 'chaitya26': 4.0}          # how far back the front is cut


class Cave:
    def __init__(self, num, kind, width, z0, n, th0):
        self.num, self.kind, self.W, self.z0, self.n = num, kind, width, z0, n
        self.span = 2 * math.degrees(math.asin(width / 2 / R))
        self.th0, self.th1 = th0, th0 + self.span
        self.tc, self.half = math.radians(th0 + self.span / 2), math.radians(self.span / 2)
        self.DF, self.Dback = DEPTH[kind], 13.0 if kind.startswith('chaitya') else 10.0
        self.zlow, self.Hf = z0 - 1.6, z0 + HIGH[kind]
        self.L = z0 - 0.6                                           # the path's level in front


GAP = (TH_C1 - TH_C0 - sum(2 * math.degrees(math.asin(c[2] / 2 / R)) for c in CAVES)) / (len(CAVES) - 1)
CV = []
_th = TH_C0
for num, kind, width, z0, n in CAVES:
    CV.append(Cave(num, kind, width, z0, n, _th))
    _th = CV[-1].th1 + GAP
HOLD = max(c.Hf for c in CV) + 2.2
DS_R = CV[0].th0 - 1.0                                              # where the flight down the right end starts
LEDGES = [(27.0, 0.9), (29.6, 0.8)]                    # the flows' tops: height, how far the next stands back


def walk_level(th):
    """The path's level along the cliff: each cave's own, steps between, down the horseshoe's right end."""
    first, last = CV[0], CV[-1]
    if th <= first.th0:
        if th >= DS_R:
            return first.L
        return first.L + (1.2 - first.L) * min(1.0, (DS_R - th) / (DS_R - TH_A + 2.0))
    if th >= last.th1:
        if th <= last.th1 + 5.0:
            return last.L
        return last.L + (1.2 - last.L) * sst(last.th1 + 5.0, TH_B + 4.0, th)
    for c, c2 in zip(CV, CV[1:] + [None]):
        if c.th0 <= th <= c.th1:
            return c.L
        if c2 is not None and c.th1 < th < c2.th0:
            return c.L + (c2.L - c.L) * (th - c.th1) / (c2.th0 - c.th1)
    return last.L


def bench(th):
    return walk_level(th) - 0.3


def cliff_c(th):
    """How much of the cliff's full height stands at angle th: all of it along the caves, none at its ends."""
    def fall(u):
        u = min(1.0, max(0.0, u))
        return 0.6 * u + 0.4 * sst(0.0, 1.0, u)
    return fall((th - TH_A) / (TH_C0 - 1.0 - TH_A)) * fall((TH_B - th) / (TH_B - TH_C1 - 1.0))


def top_z(th):
    B = bench(th)
    tm = T_LOW + (T_TOP - T_LOW) * sst(TH_C0 + 8.0, TH_C0 + 36.0, th) * sst(TH_C1 - 8.0, TH_C1 - 36.0, th)
    return B + (tm - B) * cliff_c(th)


def lean(th):
    """How far the cliff's face leans back per metre up: none along the caves, more toward its two ends,
    where it lies back into a steep grassy slope instead of ending in a sheer face."""
    return 1.6 * (1.0 - sst(TH_A, TH_C0 - 4.0, th) * sst(TH_B, TH_C1 + 4.0, th))


def foot(th):
    return min(ZB, bench(th) - 0.8)                                 # the face's foot, down with the path at the ends


def rec(th):
    """How far behind the caves' line the rock runs before the plateau's ground (deep over the caves)."""
    band = sst(TH_C0 - 6.0, TH_C0 - 3.0, th) * sst(TH_C1 + 6.0, TH_C1 + 3.0, th)
    halls = sst(CV[2].th0 - 4.0, CV[2].th0 - 1.0, th) * sst(CV[3].th1 + 4.0, CV[3].th1 + 1.0, th)   # the chaitya halls run deepest
    base = 5.0 + 6.5 * band + 3.0 * halls
    return base + lean(th) * max(0.0, top_z(th) + 0.6 - foot(th))


def sink(th):
    """The cliff's mesh sunk under the ground at its two ends, so they never show."""
    return 1.6 * (1.0 - sst(TH_A, TH_A + 8.0, th) * sst(TH_B, TH_B - 8.0, th))


def brow(th):
    s = math.radians(th) * R
    return 0.45 * math.sin(s / 2.3 + 0.4) + 0.3 * math.sin(s / 0.9 + 2.3) - 0.2


# ------------------------------------------------------------------ the river and the stair down to it
# the Waghora: from the pool under the waterfall at the gorge's head (the horseshoe's right end), round the
# gorge's floor below the caves, out at the front left
TH_F = 0.0                                                          # the waterfall's line down the cliff's right end
_RP = [at(15.4, TH_F - 1.0), at(13.6, 0.0), at(12.8, 8.0), at(12.3, 40.0), at(12.0, 70.6),
       at(12.2, 100.0), at(12.5, 130.0), at(13.2, 160.0), at(14.2, 188.0), (-16.5, -18.0), (-25.0, -31.0), (-40.0, -46.0)]


def _river_line():
    pts = []
    P = [_RP[0]] + _RP + [_RP[-1]]
    for k in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[k - 1], P[k], P[k + 1], P[k + 2]
        n = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / 0.8))
        for j in range(n):
            t = j / n
            pts.append(tuple(0.5 * (2 * p1[i] + (-p0[i] + p2[i]) * t + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t * t
                                    + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t * t * t) for i in (0, 1)))
    pts.append(_RP[-1])
    out, t = [], 0.0
    for k, p in enumerate(pts):
        if k:
            t += math.hypot(p[0] - pts[k - 1][0], p[1] - pts[k - 1][1])
        out.append((p[0], p[1], t))
    return out


RIVER = _river_line()


def _river_grid(step=0.5):
    """The river's signed distance (minus on the cliff's side) and how far along it, on a grid."""
    import numpy as np
    n = int(2 * (REACH + 2.0) / step) + 1
    ax_ = -REACH - 2.0 + step * np.arange(n)
    A, B_ = np.meshgrid(ax_, ax_, indexing='ij')
    best = np.full(A.shape, 1e9)
    sd = np.zeros(A.shape)
    tt = np.zeros(A.shape)
    for (x0, y0, t0), (x1, y1, t1) in zip(RIVER, RIVER[1:]):
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        u = np.clip(((A - x0) * dx + (B_ - y0) * dy) / L2, 0.0, 1.0)
        ex, ey = A - x0 - dx * u, B_ - y0 - dy * u
        dist = np.hypot(ex, ey)
        m = dist < best
        best = np.where(m, dist, best)
        sgn = np.where(dx * (B_ - y0) - dy * (A - x0) >= 0.0, 1.0, -1.0)
        sd = np.where(m, dist * sgn, sd)
        tt = np.where(m, t0 + (t1 - t0) * u, tt)
    return -REACH - 2.0, step, n, sd.tolist(), tt.tolist()


_RG0, _RGS, _RGN, _RSD, _RT = _river_grid()


def hw_t(t):
    return 2.9 + 0.45 * math.sin(t / 6.5 + 1.0) + 1.3 * (1.0 - sst(0.0, 7.0, t))      # wider in the plunge pool


def river_e(a, b, d=None, th=None):
    """How far from the river's middle line, whether on the cliff's side, and the half width there."""
    fx = min(_RGN - 1.001, max(0.0, (a - _RG0) / _RGS))
    fy = min(_RGN - 1.001, max(0.0, (b - _RG0) / _RGS))
    i, j = int(fx), int(fy)
    u, v = fx - i, fy - j
    def bl(G):
        return (G[i][j] * (1 - u) * (1 - v) + G[i + 1][j] * u * (1 - v) + G[i][j + 1] * (1 - u) * v + G[i + 1][j + 1] * u * v)
    sd = bl(_RSD)
    return abs(sd), sd < 0.0, hw_t(bl(_RT))


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - dx * t, py - ay - dy * t)


TH_S = 0.5 * (CV[2].th1 + CV[3].th0)                                # the stair's head, between Caves 19 and 26
TH_BR = 70.6                                                        # the footbridge's line across the river
SP1, SP2 = at(24.3, TH_S), at(16.9, TH_BR)                          # the stair down the bank: its head and its foot
ST_TOP, ST_FOOT = max(walk_level(TH_S - 1.5), walk_level(TH_S + 1.5)), 1.62
SP_L = math.hypot(SP2[0] - SP1[0], SP2[1] - SP1[1])
SP_U = ((SP2[0] - SP1[0]) / SP_L, (SP2[1] - SP1[1]) / SP_L)


def stair_frame(a, b):
    """Along the stair from its head (0 to SP_L) and across it."""
    da, db = a - SP1[0], b - SP1[1]
    return da * SP_U[0] + db * SP_U[1], -da * SP_U[1] + db * SP_U[0]


def stair_z(s):
    return ST_TOP + (ST_FOOT - ST_TOP) * min(1.0, max(0.0, s / SP_L))


BRIDGE = (at(16.7, TH_BR), at(7.3, TH_BR))
PATH = [at(5.4, TH_BR), (2.6, -6.5), (3.6, -15.0), VP]


# ------------------------------------------------------------------ the lie of the land
def low_z(a, b):
    """The gorge's floor inside the bend and out to the front: a low knoll under the viewpoint."""
    z = 1.0 + 0.5 * nz(a, b, 1 / 11.0, 1) + 0.25 * nz(a, b, 1 / 4.0, 2)
    z += 3.2 * math.exp(-((a - VP[0]) / 11.0) ** 2 - ((b - VP[1]) / 9.0) ** 2)
    return max(z, 0.35)


def terrace(f, n=3):
    k = min(n - 1, int(math.floor(f * n)))
    return (k + sst(0.25, 0.85, f * n - k)) / n


def massif(d, th, a, b):
    """The horseshoe of high ground: the bank up from the river, the path's terrace, the cliff's top behind
    it, falling in rock steps to the tile's edge; at its two ends it falls away to the river's level."""
    if th < TH_A - 24.0 or th > TH_B + 24.0 or d < D_BANK:
        return None
    B = bench(th)
    if B < 0.95:
        return None
    if d < D_BENCH:
        f = (d - D_BANK) / (D_BENCH - D_BANK)
        f += 0.13 * nz(a, b, 1 / 9.0, 11) * math.sin(math.pi * min(1.0, max(0.0, f)))
        g = 0.12 * f + 0.88 * sst(0.0, 1.0, f) ** 0.85
        bump = 0.8 * max(0.0, nz(a, b, 1 / 4.5, 12) - 0.15) * math.sin(math.pi * min(1.0, max(0.0, f)))
        return 1.2 + (B - 1.2) * g + bump
    rr = R + rec(th)
    if d < rr + 0.2:
        return B
    top = max(B, top_z(th) - sink(th))
    if d < rr + 1.0:
        return B + (top - B) * sst(rr + 0.2, rr + 1.0, d)
    p1 = rr + 1.9 + 1.0 * cliff_c(th)
    if d < p1:
        return top
    f = (d - p1) / max(1.5, d_rim(th) - 0.6 - p1)
    if f >= 1.0:
        return 0.6
    g = 1.0 - (0.55 * f + 0.45 * sst(0.0, 1.0, f))
    return 0.6 + (top - 0.6) * (0.85 * g + 0.15 * (1.0 - terrace(f, 4))) + 1.4 * nz(a, b, 1 / 9.0, 15) * math.sin(math.pi * f)


def ground_m(a, b):
    d, th = polar(a, b)
    z = low_z(a, b)
    zm = massif(d, th, a, b)
    if zm is not None:
        z = max(z, zm)
    # the river's gorge: its bed level water with water-worn slabs standing out, the banks rocky
    e, outer, w = river_e(a, b, d, th)
    if e < w + 12.0:
        slab = 0.9 * nz(a, b, 1 / 5.5, 7) + 0.45 * nz(a, b, 1 / 2.2, 8) - 0.32
        if math.hypot(a, b) > REACH - 6.0:
            slab = -1.0                                            # open water where it runs off the tile
        bed = 0.0 if slab <= 0.0 else 0.6 * sst(0.0, 0.25, slab) + 0.5 * slab
        if e < w:
            zr = bed
        else:
            x_ = e - w
            zr = max(bed, 0.25 + x_ * (1.25 if outer else 0.7)) + 3.0 * max(0.0, x_ - 4.0) ** 2
        z = min(z, zr)
    # the stair down the bank: its ramp cut into the slope
    s, c = stair_frame(a, b)
    if -1.0 < s < SP_L + 1.0 and abs(c) < 3.4:
        zs = stair_z(s) - 0.3
        k = 1.0 - sst(1.7, 3.4, abs(c))
        z = z + (zs - z) * k
    return z


def height_t(x, y):
    return ground_m(*unsite(x / S, y / S)) * S


GRASS, ROCK, BED, WATER, BENCH, LEDGE = range(6)


def pick(z, nzv, x, y):
    a, b = unsite(x / S, y / S)
    zm = z / S
    d, th = polar(a, b)
    e, outer, w = river_e(a, b, d, th)
    if math.hypot(x, y) > PLINTH_R - 0.03:
        return WATER if e < w + 0.5 and zm < 0.05 else GRASS
    if e < w + 0.6 and zm < 0.03:
        return WATER
    if e < w + 2.4 and zm < 1.8:
        return BED
    bank = TH_A - 22.0 < th < TH_B + 22.0 and D_BANK - 1.0 < d < D_BENCH
    back = TH_A - 24.0 < th < TH_B + 24.0 and d > R + rec(th) + 1.6
    if TH_A - 2.0 < th < TH_B + 2.0 and R + rec(th) - 0.6 < d < R + rec(th) + 2.0:
        return GRASS                                                # the riser hidden under the cliff's top
    if nzv < (0.45 + 0.12 * nz(a, b, 1 / 5.0, 14) if bank else (0.1 if back else (0.62 if TH_C0 - 3.0 < th < TH_C1 + 3.0 else 0.3))):
        return ROCK
    if DS_R - 1.0 < th < CV[-1].th1 + 5.5 and D_BENCH - 0.4 < d < R + 3.0 and abs(zm - bench(th)) < 0.5:
        return BENCH
    if bank:
        return LEDGE
    return GRASS


TURF = ground_tile(height_t, [M['ajGrass'], M['ajRock'], M['ajBed'], M['ajWater'], M['ajBench'], M['ajLedge']], pick, rings=360, segs=1080)


# ------------------------------------------------------------------ the cliff: one rock face round the bend, the caves cut into it
def nat_out(s, z, c):
    """How far the natural rock stands out toward the bend's middle from the caves' radius, s metres along
    it, at nominal height z; c scales the steps back (the cliff's ends being lower)."""
    o = 2.0 + 0.9 * math.sin(s / 11.3 + 0.4) + 0.45 * math.sin(s / 4.1 + 1.9)
    o += 0.38 * math.tanh(3.0 * math.sin(s / 2.3 + 1.3 * math.sin(s / 6.1)))           # buttresses and gullies, jointed upright
    o += 0.35 * mnoise.noise(Vector((s / 6.0, z / 4.0, 1.7)))
    o -= 0.03 * max(0.0, z - ZB - 1.0)
    for zl, back in LEDGES:
        zw = ledge_z(s, zl)
        bk = back * (0.35 + 0.65 * (0.5 + 0.5 * math.sin(s / 5.7 + 1.3 * zl)))
        o -= c * bk * sst(zw - 0.18, zw + 0.18, z)
        o -= c * 0.45 * sst(zw + 0.1, zw + 0.3, z) * (1.0 - sst(zw + 0.7, zw + 1.1, z))     # the soft rock at a flow's foot, weathered back
    o -= c * 1.4 * sst(ZN_TOP - 3.0, ZN_TOP, z)
    return o + 0.12 * mnoise.noise(Vector((s / 1.3, z / 1.1, 4.2)))


def ledge_z(s, zl):
    """A flow's top, wandering up and down along the cliff."""
    return zl + 0.9 * math.sin(s / 7.3 + zl) + 0.4 * math.sin(s / 2.9 + 2.0 * zl)


def lips(th, z):
    """The brow of natural rock standing out over each cave's front."""
    out = 0.0
    for c in CV:
        dl = math.degrees(1.0 / R)
        if c.th0 - dl <= th <= c.th1 + dl and c.Hf < z < c.Hf + 2.2:
            out = max(out, 0.6 * (1.0 - sst(c.Hf + 0.6, c.Hf + 2.0, z)))
    return out


def cave_at(th):
    for c in CV:
        if c.th0 < th < c.th1:
            return c
    return None


def cliff_columns():
    e = math.degrees(0.03 / R)
    keys = []
    for c in CV:
        keys += [c.th0 - e, c.th0 + e, c.th1 - e, c.th1 + e]
    n = int((TH_B - TH_A) * math.pi / 180.0 * R / 0.35)
    sep = math.degrees(0.12 / R)
    grid = [TH_A + (TH_B - TH_A) * k / n for k in range(n + 1)]
    return sorted(keys + [t for t in grid if min(abs(t - k) for k in keys) > sep])


def cliff_rows():
    keys = []
    for c in CV:
        keys += [c.zlow - EPSZ, c.zlow, c.Hf, c.Hf + EPSZ]
    n = round((ZN_TOP - ZB) / 0.35)
    grid = [ZB + (ZN_TOP - ZB) * k / n for k in range(n + 1)]
    return sorted(keys + [z for z in grid if min(abs(z - k) for k in keys) > 0.1])


COLS, ROWS = cliff_columns(), cliff_rows()
NR = len(ROWS)
bm = bmesh.new()
V, CUT = [], []
for th in COLS:
    t = math.radians(th)
    s = t * R
    cav = cave_at(th)
    top = top_z(th)
    Tc = top + brow(th) * cliff_c(th)
    sk = sink(th)
    c_eff = min(1.0, max(0.0, (Tc - bench(th)) / (T_TOP - ZB - 2.5)))
    hold = min(HOLD, ZB + 0.75 * (Tc - ZB))
    zf, lk = foot(th), lean(th)
    col, cut = [], []
    for zn in ROWS:
        if zf < ZB - 1e-6:
            z = zf + (Tc - zf) * (zn - ZB) / (ZN_TOP - ZB)
        else:
            z = zn if zn <= hold else hold + (zn - hold) * (Tc - hold) / (ZN_TOP - hold)
        if cav is not None and cav.zlow - 1e-6 <= zn <= cav.Hf + 1e-6:
            r = (R * math.cos(cav.half) + cav.Dback) / math.cos(t - cav.tc)
            cut.append(True)
        else:
            r = R - nat_out(s, zn, c_eff) - lips(th, zn) + lk * (z - zf)
            cut.append(False)
        col.append(bm.verts.new(PL.p(*site(*at(r, th)), z - sk)))
    r_top = R - nat_out(s, ZN_TOP, c_eff) + lk * (Tc - zf)
    r_b = max(R + 1.0, r_top + 0.7)
    r_rear = max(R + rec(th) + 0.8, r_b + 0.8)
    for rr, dz in ((r_b, -0.02), (r_rear, -0.02), (r_rear + 1.0, -1.6)):
        col.append(bm.verts.new(PL.p(*site(*at(rr, th)), top + dz - sk)))
    V.append(col)
    CUT.append(cut)
faces, FLEAN = [], []
for j in range(len(COLS) - 1):
    lj = lean(0.5 * (COLS[j] + COLS[j + 1]))
    for k in range(NR + 2):
        FLEAN.append((lj, k))
        f_ = bm.faces.new((V[j][k], V[j + 1][k], V[j + 1][k + 1], V[j][k + 1]))
        f_.smooth = True
        if k >= NR - 1:
            f_.material_index = 2 if k >= NR else 0
        elif CUT[j][k] or CUT[j][k + 1] or CUT[j + 1][k] or CUT[j + 1][k + 1]:
            f_.material_index = 1
        faces.append(f_)
bm.normal_update()
mid = faces[(len(COLS) // 2) * (NR + 2) + NR // 3]
tm = math.radians(COLS[len(COLS) // 2])
want = Vector((*site(-math.cos(tm), -math.sin(tm)), 0.0))
if mid.normal.dot(want) < 0:
    for f_ in faces:
        f_.normal_flip()
    bm.normal_update()
for f_, (lj, kf) in zip(faces, FLEAN):                              # (the ledges' dry grass is in the rock's own shader)
    if f_.material_index == 2 and f_.normal.z < 0.6 and lj < 0.3 and kf < NR + 1:
        f_.material_index = 0
me = bpy.data.meshes.new('ajCliff')
bm.to_mesh(me)
bm.free()
for m_ in (M['ajRock'], M['ajCut'], M['ajGrass'], M['ajLedge']):
    me.materials.append(m_)
me.set_sharp_from_angle(angle=math.radians(40))
bpy.context.scene.collection.objects.link(bpy.data.objects.new('ajCliff', me))


def cliff_point(th, zn):
    """The natural face's radius and height at angle th, nominal height zn (for the ledges' scrub)."""
    top = top_z(th)
    Tc = top + brow(th) * cliff_c(th)
    c_eff = min(1.0, max(0.0, (Tc - bench(th)) / (T_TOP - ZB - 2.5)))
    hold = min(HOLD, ZB + 0.75 * (Tc - ZB))
    zf = foot(th)
    if zf < ZB - 1e-6:
        z = zf + (Tc - zf) * (zn - ZB) / (ZN_TOP - ZB)
    else:
        z = zn if zn <= hold else hold + (zn - hold) * (Tc - hold) / (ZN_TOP - hold)
    return R - nat_out(math.radians(th) * R, zn, c_eff) + lean(th) * (z - zf), z - sink(th), c_eff


# ------------------------------------------------------------------ the caves' fronts: each laid out on the chord across its mouth
ROUND = {}


class Face:
    """u along the chord across a cave's mouth (to the right facing the cliff), d into the rock from it."""

    def __init__(self, c):
        self.c = c
        k = R * math.cos(c.half)
        self.oa, self.ob = k * math.cos(c.tc), CB + k * math.sin(c.tc)
        self.ua, self.ub = math.sin(c.tc), -math.cos(c.tc)
        self.na, self.nb = math.cos(c.tc), math.sin(c.tc)
        self.out = site(-self.na, -self.nb)
        ux, uy = site(self.ua, self.ub)
        self.ang = math.atan2(uy, ux)

    def p(self, u, d):
        return site(self.oa + u * self.ua + d * self.na, self.ob + u * self.ub + d * self.nb)

    def box(self, role, u0, u1, d0, d1, z0, z1):
        K.turned_box(role, *self.p((u0 + u1) / 2, (d0 + d1) / 2), abs(u1 - u0), abs(d1 - d0), min(z0, z1), max(z0, z1), self.ang)

    def relief(self, role, d, d0, d1, prof):
        """A shape of (u, z) points on the plane d metres into the rock, from d0 to d1 metres out of it."""
        K.relief(role, *self.p(0.0, d), *self.out, d0, d1, prof)

    def side(self, role, u, prof, inward):
        """A shape of (d, z) points on a side wall at u, standing `inward` metres off it toward the middle
        (and set 0.15 into the wall)."""
        sgn = -1.0 if u > 0 else 1.0
        bm_ = K.bm(role)
        a_ = [bm_.verts.new(PL.p(*self.p(u - sgn * 0.15, dd), z)) for dd, z in prof]
        b_ = [bm_.verts.new(PL.p(*self.p(u + sgn * inward, dd), z)) for dd, z in prof]
        add_prism(bm_, a_, b_)


def rbm(role):
    return ROUND.setdefault(role, bmesh.new())


def lathe_at(role, x, y, z, prof, segs=16, ribs=0, rib=0.0):
    """A solid of revolution of (radius, height) pairs in metres, standing at plan (x, y), its foot at z."""
    bm_ = rbm(role)
    rings = []
    for r, h in prof:
        ring = []
        for k in range(segs):
            ph = 2 * math.pi * k / segs
            rr = r * (1.0 + rib * math.cos(ribs * ph)) if ribs else r
            ring.append(bm_.verts.new(PL.p(x + rr * math.cos(ph), y + rr * math.sin(ph), z + h)))
        rings.append(ring)
    for A, B_ in zip(rings, rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm_.faces.new((A[k], A[j], B_[j], B_[k]))
    bm_.faces.new(list(reversed(rings[0])))
    bm_.faces.new(rings[-1])


def octagon(x, y, r, a):
    return [(x + r * math.cos(a + math.pi / 8 + k * math.pi / 4), y + r * math.sin(a + math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def pillar(f, u, d, z0, h, s=1.0):
    """An Ajanta pillar from the floor z0 to the beam: the square base in its mouldings, the octagonal collar,
    the round shaft with its carved band, the ribbed cushion capital, the abacus and the long bracket."""
    x, y = f.p(u, d)
    b = 0.5 * s
    f.box('carve', u - b - 0.08, u + b + 0.08, d - b - 0.08, d + b + 0.08, z0 - 0.05, z0 + 0.04 * h)
    f.box('carve', u - b, u + b, d - b, d + b, z0 + 0.03 * h, z0 + 0.24 * h)
    f.box('carve', u - b - 0.06, u + b + 0.06, d - b - 0.06, d + b + 0.06, z0 + 0.24 * h, z0 + 0.27 * h)
    K.solid('carve', octagon(x, y, 0.47 * s, f.ang), z0 + 0.265 * h, z0 + 0.33 * h)
    z1, z2 = z0 + 0.325 * h, z0 + 0.74 * h
    L = z2 - z1
    lathe_at('carve', x, y, z1, [(0.38 * s, 0.0), (0.38 * s, 0.1), (0.35 * s, 0.18), (0.34 * s, 0.42 * L), (0.41 * s, 0.42 * L + 0.03),
                                  (0.41 * s, 0.42 * L + 0.32), (0.34 * s, 0.42 * L + 0.35), (0.32 * s, L)])
    lathe_at('carve', x, y, z2 - 0.02, [(0.3 * s, 0.0), (0.33 * s, 0.06 * h), (0.55 * s, 0.075 * h), (0.6 * s, 0.093 * h), (0.52 * s, 0.105 * h),
                                         (0.36 * s, 0.112 * h)], segs=24, ribs=14, rib=0.07)
    f.box('carve', u - 0.47 * s, u + 0.47 * s, d - 0.47 * s, d + 0.47 * s, z0 + 0.826 * h, z0 + 0.858 * h)
    zb = z0 + 0.856 * h
    hb = 0.1 * h
    f.relief('carve', d + 0.3 * s, 0.0, 0.6 * s, [(u - 1.05 * s, zb + 0.45 * hb), (u - 0.75 * s, zb), (u + 0.75 * s, zb), (u + 1.05 * s, zb + 0.45 * hb),
                                                   (u + 1.05 * s, zb + hb), (u - 1.05 * s, zb + hb)])


def horseshoe(r, yc, foot, n=18):
    """A horseshoe arch: its legs from `foot` up to the springing, round over the top to a keeled point."""
    pts = [(0.643 * r, foot)]
    for k in range(n + 1):
        t = math.radians(-50 + 280 * k / n)
        keel = 0.18 * r * max(0.0, math.sin(t)) ** 6
        pts.append((r * math.cos(t), yc + r * math.sin(t) + keel))
    return pts + [(-0.643 * r, foot)]


def hs_band(r0, r1, yc, foot, u=0.0):
    """The band between two horseshoes (r0 inside r1), as one outline open at the foot, moved u along."""
    outer, inner = horseshoe(r1, yc, foot), horseshoe(r0, yc, foot)
    return [(u + x, z) for x, z in outer + list(reversed(inner))]


def kudu(f, d, u, z, w, proud):
    """The little horseshoe arch of the friezes: its frame standing out, the hollow inside it."""
    r = w / 2
    f.relief('carve', d, -0.05, proud, hs_band(r * 0.62, r, z + 0.55 * w, z, u))
    f.relief('carve', d, -0.05, proud * 0.45, [(u - 0.08 * w, z + 0.12 * w), (u + 0.08 * w, z + 0.12 * w), (u + 0.08 * w, z + 0.5 * w), (u - 0.08 * w, z + 0.5 * w)])


BUDDHAS = []


def buddha(f, u, d, z, h):
    """A seated Buddha (the sourced scan) at u on the plane d, sitting at z, h metres tall, facing out."""
    BUDDHAS.append((f.p(u, d - 0.42 * h), z, h, math.atan2(f.out[1], f.out[0]) + math.pi / 2))


def niche(f, u, d, z, w, h, depth=0.55, bh=None):
    """An arched niche: its keeled horseshoe frame standing out on pilaster legs, the sill under it and a
    seated Buddha inside, the wall behind it the niche's back."""
    r = w / 2
    yc = z + h - 1.15 * r - 0.18 * r
    f.relief('carve', d, -0.08, depth, hs_band(r, r + 0.24, yc, z, u))
    f.relief('carve', d, -0.08, depth + 0.12, [(u - r - 0.36, z - 0.28), (u + r + 0.36, z - 0.28), (u + r + 0.36, z + 0.02), (u - r - 0.36, z + 0.02)])
    buddha(f, u, d, z + 0.02, bh or 0.62 * h)


def pilaster(f, d, u, z0, z1, w, proud):
    f.relief('carve', d, -0.08, proud, [(u - w / 2, z0 + 0.5), (u + w / 2, z0 + 0.5), (u + w / 2, z1 - 0.45), (u - w / 2, z1 - 0.45)])
    f.relief('carve', d, -0.08, proud + 0.12, [(u - w / 2 - 0.12, z0), (u + w / 2 + 0.12, z0), (u + w / 2 + 0.12, z0 + 0.52), (u - w / 2 - 0.12, z0 + 0.52)])
    f.relief('carve', d, -0.08, proud + 0.18, [(u - w / 2 - 0.16, z1 - 0.47), (u + w / 2 + 0.16, z1 - 0.47), (u + w / 2 + 0.16, z1), (u - w / 2 - 0.16, z1)])


def frame(f, d, u, z0, w, h, proud=0.18):
    """A doorway's or window's carved frame: jambs, a lintel with its ears, a sill or a threshold."""
    m = 0.32
    for s_ in (-1, 1):
        f.relief('carve', d, -0.08, proud, [(u + s_ * w / 2, z0), (u + s_ * (w / 2 + m), z0), (u + s_ * (w / 2 + m), z0 + h), (u + s_ * w / 2, z0 + h)])
    f.relief('carve', d, -0.08, proud + 0.06, [(u - w / 2 - m - 0.3, z0 + h), (u + w / 2 + m + 0.3, z0 + h), (u + w / 2 + m + 0.3, z0 + h + 0.42),
                                                (u - w / 2 - m - 0.3, z0 + h + 0.42)])
    f.relief('carve', d, -0.08, proud + 0.1, [(u - w / 2 - m - 0.1, z0 - 0.12), (u + w / 2 + m + 0.1, z0 - 0.12), (u + w / 2 + m + 0.1, z0 + 0.03),
                                               (u - w / 2 - m - 0.1, z0 + 0.03)])


def wall_with(f, u0, u1, d0, d1, z0, z1, holes):
    """A wall across u0..u1 with real openings through it: holes are (u, w, bottom, top); piers between, the
    wall over each and under each the boxes abutting, never overlapping."""
    holes = sorted(holes)
    u = u0
    for hu, hw_, hb, ht in holes:
        f.box('carve', u, hu - hw_ / 2, d0, d1, z0, z1)
        f.box('carve', hu - hw_ / 2, hu + hw_ / 2, d0, d1, ht, z1)
        if hb > z0 + 1e-6:
            f.box('carve', hu - hw_ / 2, hu + hw_ / 2, d0, d1, z0, hb)
        u = hu + hw_ / 2
    f.box('carve', u, u1, d0, d1, z0, z1)


def u_out(c):
    """How far each side the front's rock masses run, to meet the cut's side walls behind."""
    return c.W / 2 * (1.0 + (c.Dback + 0.6) / R) + 0.6


def plinth(f, c, d_front):
    """The floor of the cave, its moulded front and the steps up to it from the path."""
    z0, uo = c.z0, u_out(c)
    f.box('cut', -uo, uo, d_front, c.Dback + 0.3, z0 - 1.5, z0)
    f.relief('carve', d_front, -0.08, 0.16, [(-c.W / 2 + 0.25, z0 - 0.26), (c.W / 2 - 0.25, z0 - 0.26), (c.W / 2 - 0.25, z0 - 0.04), (-c.W / 2 + 0.25, z0 - 0.04)])
    f.box('carve', -1.65, 1.65, d_front - 0.75, d_front + 0.05, z0 - 1.0, z0 - 0.4)
    f.box('carve', -1.55, 1.55, d_front - 0.4, d_front + 0.05, z0 - 1.0, z0 - 0.2)


def frieze(f, d, hwv, zb, zt_kudu):
    """Over a veranda's beam: the band of carved panels between little pilasters, the cornice, the row of
    little horseshoe arches, the top band."""
    f.relief('carve', d, -0.08, 0.12, [(-hwv - 0.2, zb - 0.05), (hwv + 0.2, zb - 0.05), (hwv + 0.2, zb + 1.35), (-hwv - 0.2, zb + 1.35)])
    n = max(3, round(2 * hwv / 1.35))
    for k in range(n):
        u = -hwv + 2 * hwv * (k + 0.5) / n
        f.relief('carve', d, -0.08, 0.3, [(u - 0.48, zb + 0.18), (u + 0.48, zb + 0.18), (u + 0.48, zb + 1.18), (u - 0.48, zb + 1.18)])
        f.relief('carve', d, -0.08, 0.38, [(u - 0.12, zb + 0.4), (u + 0.12, zb + 0.4), (u + 0.12, zb + 0.95), (u - 0.12, zb + 0.95)])
        if k:
            ub = -hwv + 2 * hwv * k / n
            f.relief('carve', d, -0.08, 0.34, [(ub - 0.1, zb + 0.05), (ub + 0.1, zb + 0.05), (ub + 0.1, zb + 1.3), (ub - 0.1, zb + 1.3)])
    f.relief('carve', d, -0.08, 0.55, [(-hwv - 0.5, zb + 1.38), (hwv + 0.5, zb + 1.38), (hwv + 0.5, zb + 1.7), (-hwv - 0.5, zb + 1.7)])
    f.relief('carve', d, -0.08, 0.42, [(-hwv - 0.4, zb + 1.3), (hwv + 0.4, zb + 1.3), (hwv + 0.4, zb + 1.4), (-hwv - 0.4, zb + 1.4)])
    m = max(3, round(2 * hwv / 1.25))
    f.relief('carve', d, -0.08, 0.1, [(-hwv - 0.3, zb + 1.68), (hwv + 0.3, zb + 1.68), (hwv + 0.3, zt_kudu + 0.1), (-hwv - 0.3, zt_kudu + 0.1)])
    for k in range(m):
        kudu(f, d, -hwv + 2 * hwv * (k + 0.5) / m, zb + 1.8, 0.82, 0.32)
    f.relief('carve', d, -0.08, 0.24, [(-hwv - 0.4, zt_kudu), (hwv + 0.4, zt_kudu), (hwv + 0.4, zt_kudu + 0.32), (-hwv - 0.4, zt_kudu + 0.32)])


def storey(f, c, z0, h, n, s, hwv, shrine):
    """One veranda: the pillars across its mouth, the beam on their brackets, the back wall with its doorways
    and windows in carved frames, the dark hall beyond with two pillars and, deep in, the shrine's Buddha."""
    DF, Db = c.DF, c.Dback
    dp = DF + 0.7
    for k in range(n):
        pillar(f, -hwv + 2 * hwv * (k + 0.5) / n, dp, z0, h, s)
    f.box('carve', -hwv - 0.3, hwv + 0.3, DF - 0.2, dp + 0.45, z0 + 0.95 * h, z0 + 1.06 * h)
    dw0, dw1 = DF + 3.8, DF + 4.6
    holes = [(0.0, 2.2, z0, z0 + 0.66 * h)]
    if hwv > 5.5:
        holes += [(s_ * 0.66 * hwv, 1.4, z0, z0 + 0.55 * h) for s_ in (-1, 1)]
        holes += [(s_ * 0.33 * hwv, 1.0, z0 + 0.25 * h, z0 + 0.5 * h) for s_ in (-1, 1)]
    else:
        holes += [(s_ * 0.55 * hwv, 1.2, z0 + 0.25 * h, z0 + 0.52 * h) for s_ in (-1, 1)]
    wall_with(f, -hwv - 0.3, hwv + 0.3, dw0, dw1, z0, z0 + h + 0.05, holes)
    for hu, w_, hb, ht in holes:
        frame(f, dw0, hu, hb, w_, ht - hb)
    for s_ in (-1, 1):                                              # the hall's pillars, seen through the doorway
        x, y = f.p(s_ * 2.3, dw1 + 2.2)
        K.solid('cut', octagon(x, y, 0.42, f.ang), z0 - 0.02, z0 + h + 0.05)
    if shrine:
        f.box('carve', -1.5, 1.5, Db - 1.9, Db + 0.3, z0 - 0.02, z0 + 0.9)
        buddha(f, 0.0, Db - 0.35, z0 + 0.9, min(2.6, 0.45 * h))


def vihara(f, c):
    """A monastery's front: the veranda between its end walls, the frieze and the rock mass over it."""
    z0, h, DF, Db, uo = c.z0, 6.0, c.DF, c.Dback, u_out(c)
    hwv = c.W / 2 - 1.3
    plinth(f, c, DF - 0.7)
    for s_ in (-1, 1):
        f.box('carve', s_ * hwv, s_ * uo, DF, Db + 0.3, z0 - 0.02, c.Hf + 0.3)
        pilaster(f, DF, s_ * (hwv + 0.6), z0, z0 + h - 0.1, 0.62, 0.25)
    f.box('carve', -hwv, hwv, DF, Db + 0.3, z0 + h, c.Hf + 0.3)
    storey(f, c, z0, h, c.n, 1.0, hwv, True)
    frieze(f, DF, hwv, z0 + 1.06 * h, c.Hf - 0.4)


def double(f, c):
    """Cave 6: two verandas, one over the other, the upper behind its balcony."""
    z0, DF, Db, uo = c.z0, c.DF, c.Dback, u_out(c)
    h1, h2 = 5.0, 4.3
    zu = z0 + h1 + 1.7
    hwv = c.W / 2 - 1.2
    plinth(f, c, DF - 0.7)
    for s_ in (-1, 1):
        f.box('carve', s_ * hwv, s_ * uo, DF, Db + 0.3, z0 - 0.02, c.Hf + 0.3)
        pilaster(f, DF, s_ * (hwv + 0.55), z0, z0 + h1 - 0.1, 0.56, 0.25)
        pilaster(f, DF, s_ * (hwv + 0.55), zu, zu + h2 - 0.1, 0.5, 0.25)
    f.box('carve', -hwv, hwv, DF, Db + 0.3, z0 + h1, zu)
    f.box('carve', -hwv, hwv, DF, Db + 0.3, zu + h2, c.Hf + 0.3)
    storey(f, c, z0, h1, c.n, 0.92, hwv, True)
    storey(f, c, zu, h2, c.n, 0.8, hwv, False)
    f.relief('carve', DF, -0.08, 0.14, [(-hwv - 0.2, z0 + 1.06 * h1 - 0.05), (hwv + 0.2, z0 + 1.06 * h1 - 0.05), (hwv + 0.2, zu - 0.05), (-hwv - 0.2, zu - 0.05)])
    f.box('carve', -hwv + 0.02, hwv - 0.02, DF - 0.25, DF + 0.15, zu - 0.03, zu + 0.95)       # the balcony's parapet
    for k in range(6):
        u = -hwv + 2 * hwv * (k + 0.5) / 6
        f.relief('carve', DF - 0.25, -0.05, 0.12, [(u - 0.5, zu + 0.15), (u + 0.5, zu + 0.15), (u + 0.5, zu + 0.8), (u - 0.5, zu + 0.8)])
    frieze(f, DF, hwv, zu + 1.06 * h2, c.Hf - 0.4)


def stupa(f, d, z0, r, s_h):
    """The stupa in a prayer hall: drum, dome, the railed box on top and its umbrella."""
    x, y = f.p(0.0, d)
    lathe_at('cut', x, y, z0, [(r + 0.3, 0.0), (r + 0.3, 0.4), (r, 0.45), (r, s_h)], segs=24)
    dome = [(r * math.cos(math.radians(a_)), s_h + r * 0.9 * math.sin(math.radians(a_))) for a_ in range(0, 90, 10)] + [(0.05, s_h + r * 0.9)]
    lathe_at('cut', x, y, z0 - 0.01, [(r - 0.01, 0.0)] + dome, segs=24)
    zt = z0 + s_h + r * 0.85
    f.box('cut', -0.5, 0.5, d - 0.5, d + 0.5, zt, zt + 0.7)
    lathe_at('cut', x, y, zt + 0.7, [(0.12, 0.0), (0.12, 0.6), (0.7, 0.62), (0.7, 0.75), (0.1, 0.8)], segs=16)


def chaitya(f, c, porch):
    """A prayer hall's front in its forecourt: the forecourt's floor, the lower front with its doorways behind
    a pillared porch, the great horseshoe window in its keeled frames, the carved side bays with their Buddhas
    in niches, the frieze; the dark hall behind with its pillars and the stupa."""
    z0, DF, Db, uo, W = c.z0, c.DF, c.Dback, u_out(c), c.W
    big = c.kind == 'chaitya26'
    zA = z0 + (7.2 if big else 6.2)                                 # the window's sill
    zC = z0 + (14.2 if big else 12.2)                               # the window zone's top
    ro = 2.5 if big else 2.2                                        # the window's half width
    yc = zA + (6.6 if big else 5.6) - 1.15 * ro
    thick = 1.3
    f.box('cut', -uo, uo, -0.2, DF + 0.5, z0 - 1.5, z0 - 0.3)       # the forecourt's floor, a step up from the path
    f.box('cut', -uo, uo, DF - 0.4, Db + 0.3, z0 - 1.45, z0)
    doors = [(0.0, 2.4, z0, z0 + (4.2 if big else 3.8))]
    if big:
        doors += [(s_ * 4.25, 1.4, z0, z0 + 3.4) for s_ in (-1, 1)]
    wall_with(f, -uo, uo, DF, DF + thick, z0 - 0.02, zA, doors)
    for hu, w_, hb, ht in doors:
        frame(f, DF, hu, hb, w_, ht - hb, 0.22)
    # the window zone: the front with the horseshoe opening through it, open at its sill
    hole = horseshoe(ro, yc, zA)
    prof = [(-uo, zA), (-uo, zC), (uo, zC), (uo, zA)] + hole
    f.relief('carve', DF + thick, 0.0, thick, prof)
    f.box('carve', -uo, uo, DF, Db + 0.3, zC, c.Hf + 0.3)
    f.relief('carve', DF, -0.08, 0.5, hs_band(ro, ro + 0.55, yc, zA - 0.25))
    f.relief('carve', DF, -0.08, 0.28, hs_band(ro + 0.55, ro + 1.0, yc, zA - 0.25))
    for s_ in (-1, 1):                                              # ribs down the window's reveal
        for k in range(3):
            f.relief('carve', DF + 0.4, 0.0, 0.4, [(s_ * (0.643 * ro - 0.25 - 0.4 * k), zA), (s_ * (0.643 * ro - 0.05 - 0.4 * k), zA),
                                                   (s_ * (0.643 * ro - 0.05 - 0.4 * k), zA + 1.0 + 0.3 * k), (s_ * (0.643 * ro - 0.25 - 0.4 * k), zA + 1.0 + 0.3 * k)])
    ztop = yc + (ro + 1.0) * (1.0 + 0.18) + 0.05
    f.relief('carve', DF, -0.08, 0.36, [(-0.28, ztop - 0.1), (0.28, ztop - 0.1), (0.0, ztop + 0.9)])
    f.relief('carve', DF, -0.08, 0.14, [(-W / 2, zA - 0.65), (W / 2, zA - 0.65), (W / 2, zA - 0.05), (-W / 2, zA - 0.05)])
    # the porch or veranda before the doorways
    if big:
        hp, us = 6.2, (-5.9, -2.2, 2.2, 5.9)
        up = W / 2 - 0.4
    else:
        hp, us = 5.0, (-1.75, 1.75)
        up = 2.7
    dp = DF - 2.6
    for u in us:
        pillar(f, u, dp, z0, hp, 0.95 if big else 0.85)
    f.box('carve', -up + 0.1, up - 0.1, dp - 0.45, dp + 0.45, z0 + 0.95 * hp, z0 + hp + 0.02)
    f.box('carve', -up, up, dp - 0.8, DF + 0.3, z0 + hp, z0 + hp + 0.6)
    f.box('carve', -up - 0.08, up + 0.08, dp - 0.95, dp - 0.55, z0 + hp + 0.45, z0 + hp + 0.75)
    f.box('carve', -up + 0.05, up - 0.05, dp - 0.75, dp - 0.45, z0 + hp + 0.74, z0 + hp + 1.3)
    for k in range(max(3, round(2 * up / 1.1))):
        n_ = max(3, round(2 * up / 1.1))
        kudu(f, dp - 0.75, -up + 2 * up * (k + 0.5) / n_, z0 + hp + 0.8, 0.6, 0.15)
    # the side bays: pilasters, niches with seated Buddhas, bands
    if big:
        k_ = (W / 2 - 0.25) / 8.2
        for s_ in (-1, 1):
            for u_ in (3.95, 5.95, 8.2):
                pilaster(f, DF, s_ * u_ * k_, zA - 0.05, zC, 0.34, 0.3)
            for u_ in (4.95, 7.08):
                for zr in (zA + 0.3, zA + 2.6, zA + 4.9):
                    niche(f, s_ * u_ * k_, DF, zr, 1.15, 2.0, 0.45)
            pilaster(f, DF, s_ * 8.2 * k_, z0, zA - 0.7, 0.44, 0.3)
            pilaster(f, DF, s_ * 6.2 * k_, z0, zA - 0.7, 0.44, 0.3)
    else:
        for s_ in (-1, 1):
            pilaster(f, DF, s_ * 2.95, z0, zC, 0.5, 0.35)
            pilaster(f, DF, s_ * (W / 2 - 0.25), z0, zC, 0.44, 0.3)
            niche(f, s_ * 4.12, DF, z0 + 0.4, 1.2, 2.9, 0.5)
            niche(f, s_ * 4.12, DF, zA + 0.4, 1.15, 2.5, 0.5)
            f.relief('carve', DF, -0.08, 0.2, [(s_ * 3.3, z0 + 3.6), (s_ * (W / 2 - 0.55), z0 + 3.6), (s_ * (W / 2 - 0.55), z0 + 4.0), (s_ * 3.3, z0 + 4.0)])
            kudu(f, DF, s_ * 4.12, zA + 3.4, 0.9, 0.3)
    # the frieze over the window zone and the cornice under the brow
    f.relief('carve', DF, -0.08, 0.12, [(-W / 2, zC - 0.05), (W / 2, zC - 0.05), (W / 2, c.Hf - 0.5), (-W / 2, c.Hf - 0.5)])
    nk = max(5, round(W / 1.15))
    for k in range(nk):
        u = -W / 2 + W * (k + 0.5) / nk
        if abs(u) > 1.1:
            kudu(f, DF, u, zC + 0.35, 0.8, 0.34)
    f.relief('carve', DF, -0.08, 0.5, [(-W / 2 - 0.2, c.Hf - 0.5), (W / 2 + 0.2, c.Hf - 0.5), (W / 2 + 0.2, c.Hf - 0.15), (-W / 2 - 0.2, c.Hf - 0.15)])
    # the forecourt's side walls: an arched niche with its Buddha on each, and a bench along the wall's foot
    for s_ in (-1, 1):
        dm = DF / 2
        uw = s_ * (W / 2) * (1.0 + dm / R) + s_ * 0.06
        f.side('carve', uw, [(dd, z) for dd, z in hs_band(0.62, 0.86, z0 + 2.2, z0 + 0.5, dm)], 0.45)
        f.side('carve', uw, [(dm - 1.2, z0 + 0.2), (dm + 1.2, z0 + 0.2), (dm + 1.2, z0 + 0.52), (dm - 1.2, z0 + 0.52)], 0.62)
        f.side('carve', uw, [(0.4, z0 - 0.35), (DF - 0.5, z0 - 0.35), (DF - 0.5, z0 + 0.12), (0.4, z0 + 0.12)], 0.55)
        x, y = f.p(uw - s_ * 0.75, dm)
        na_, nb_ = site(-s_ * f.ua, -s_ * f.ub)
        BUDDHAS.append(((x, y), z0 + 0.52, 1.75, math.atan2(nb_, na_) + math.pi / 2))
    # inside: the nave's pillars and the stupa
    for s_ in (-1, 1):
        for dd in (DF + thick + 1.6, DF + thick + 3.6):
            x, y = f.p(s_ * (ro + 0.4), dd)
            K.solid('cut', octagon(x, y, 0.4, f.ang), z0 - 0.02, zC + 0.05)
    stupa(f, Db - 2.6, z0, 1.6 if big else 1.4, 2.6 if big else 2.3)
    buddha(f, 0.0, Db - 4.0, z0 + 0.4, 2.2 if big else 1.9)


for c in CV:
    f = Face(c)
    {'vihara': vihara, 'double': double}.get(c.kind, lambda f_, c_: chaitya(f_, c_, True))(f, c)


# ------------------------------------------------------------------ the path along the caves, its parapet, its steps
def arc_poly(th0, th1, d0, d1):
    n = max(2, int(abs(th1 - th0) * math.pi / 180.0 * d1 / 0.7) + 1)
    return ([site(*at(d1, th0 + (th1 - th0) * k / n)) for k in range(n + 1)]
            + [site(*at(d0, th1 - (th1 - th0) * k / n)) for k in range(n + 1)])


D_IN, D_OUT, D_PAR = R + 1.0, R - 5.5, R - 5.12
STAIR_GAP = (TH_S - 2.75, TH_S + 2.75)                              # the parapet's opening at the stair's head


def walk_piece(th0, th1, z, parapet=True, d_in=D_IN):
    K.solid('pave', arc_poly(th0, th1, D_OUT, d_in), z - 1.6, z)
    if not parapet:
        return
    for a0, a1 in ((th0, min(th1, STAIR_GAP[0])), (max(th0, STAIR_GAP[1]), th1)):
        if a1 - a0 > 0.05:
            K.solid('wall', arc_poly(a0, a1, D_OUT + 0.02, D_PAR), z - 0.05, z + 0.78)
            K.solid('pave', arc_poly(a0, a1, D_OUT - 0.06, D_PAR + 0.06), z + 0.78, z + 0.9)


for c, c2 in zip(CV, CV[1:] + [None]):
    walk_piece(c.th0, c.th1, c.L)
    if c2 is None:
        break
    n = max(1, round(abs(c2.L - c.L) / 0.2))
    for k in range(n):                                              # the steps in the gap between two caves
        a0 = c.th1 + (c2.th0 - c.th1) * k / n
        a1 = c.th1 + (c2.th0 - c.th1) * (k + 1) / n
        walk_piece(a0, a1, c.L + (c2.L - c.L) * (k + 0.5) / n if n > 1 else max(c.L, c2.L))
walk_piece(CV[-1].th1, CV[-1].th1 + 5.0, CV[-1].L)
K.solid('wall', arc_poly(CV[-1].th1 + 4.3, CV[-1].th1 + 5.0, D_PAR, R - 1.0), CV[-1].L - 0.05, CV[-1].L + 0.78)
walk_piece(DS_R, CV[0].th0, CV[0].L)
K.solid('wall', arc_poly(DS_R, DS_R + 0.7, D_PAR, R - 1.0), CV[0].L - 0.05, CV[0].L + 0.78)


# ------------------------------------------------------------------ the stair down the bank, the footbridge, the path to the viewpoint
ST_N = int((ST_TOP - ST_FOOT) / 0.3)
K.turned_box('pave', *site(SP1[0] - SP_U[0] * 0.55, SP1[1] - SP_U[1] * 0.55), 1.3, 2.4, ST_TOP - 1.2, ST_TOP - 0.15, math.atan2(*reversed(site(*SP_U))))
for k in range(ST_N):
    s0, s1 = SP_L * k / ST_N, SP_L * (k + 1) / ST_N
    sm = (s0 + s1) / 2
    zt = ST_TOP + (ST_FOOT - ST_TOP) * (k + 1) / ST_N
    ca, cb = SP1[0] + SP_U[0] * sm, SP1[1] + SP_U[1] * sm
    ang = math.atan2(*reversed(site(*SP_U)))
    K.turned_box('pave', *site(ca, cb), s1 - s0 + 0.02, 2.4, zt - 1.0, zt, ang)
    pa, pb = ca - SP_U[1] * 1.35, cb + SP_U[0] * 1.35                # the low wall on the downhill side
    K.turned_box('wall', *site(pa, pb), s1 - s0 + 0.03, 0.3, zt - 0.9, zt + 0.75, ang)
(ba, bb), (ea, eb) = BRIDGE
bl = math.hypot(ea - ba, eb - bb)
bu = ((ea - ba) / bl, (eb - bb) / bl)
bang = math.atan2(*reversed(site(*bu)))
DECK = ST_FOOT - 0.14
K.turned_box('pave', *site((ba + ea) / 2, (bb + eb) / 2), bl + 0.6, 2.6, DECK - 0.55, DECK, bang)
for s_ in (-1, 1):
    K.turned_box('wall', *site((ba + ea) / 2 - s_ * bu[1] * 1.15, (bb + eb) / 2 + s_ * bu[0] * 1.15), bl + 0.4, 0.25, DECK - 0.02, DECK + 0.85, bang)
for t in (0.33, 0.67):
    K.turned_box('wall', *site(ba + (ea - ba) * t, bb + (eb - bb) * t), 0.9, 2.2, -0.6, DECK - 0.5, bang)
for k in range(4):                                                  # steps down from the bridge's end onto the path
    sa = bl + 0.3 + 0.35 * (k + 0.5)
    K.turned_box('pave', *site(ba + bu[0] * sa, bb + bu[1] * sa), 0.37, 2.2 - 0.04 * k, -0.4, DECK - 0.2 * (k + 1), bang)


def path_ribbon(points, width, step=0.6):
    """A path laid on the ground: a thin solid following the ground's rise and fall."""
    pts = []
    for p, q in zip(points, points[1:]):
        n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / step))
        pts += [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(n)]
    pts.append(points[-1])
    sm = [pts[0]] + [((pts[k - 1][0] + 2 * pts[k][0] + pts[k + 1][0]) / 4, (pts[k - 1][1] + 2 * pts[k][1] + pts[k + 1][1]) / 4) for k in range(1, len(pts) - 1)] + [pts[-1]]
    bm_ = bmesh.new()
    rows = []
    for k, (a, b) in enumerate(sm):
        pa_, pb_ = sm[max(0, k - 1)], sm[min(len(sm) - 1, k + 1)]
        ln = math.hypot(pb_[0] - pa_[0], pb_[1] - pa_[1]) or 1.0
        na_, nb_ = -(pb_[1] - pa_[1]) / ln, (pb_[0] - pa_[0]) / ln
        row = []
        for cw in (-width / 2, width / 2):
            qa, qb = a + na_ * cw, b + nb_ * cw
            g = max(ground_m(qa, qb), ground_m(a, b))
            row.append((qa, qb, g))
        rows.append(row)
    vt = [[bm_.verts.new(PL.p(*site(qa, qb), g + 0.14)) for qa, qb, g in row] for row in rows]
    vb = [[bm_.verts.new(PL.p(*site(qa, qb), g - 0.5)) for qa, qb, g in row] for row in rows]
    for k in range(len(rows) - 1):
        bm_.faces.new((vt[k][0], vt[k][1], vt[k + 1][1], vt[k + 1][0]))
        bm_.faces.new((vb[k][1], vb[k][0], vb[k + 1][0], vb[k + 1][1]))
        for i in (0, 1):
            bm_.faces.new((vt[k][i], vt[k + 1][i], vb[k + 1][i], vb[k][i]))
    for k in (0, len(rows) - 1):
        bm_.faces.new((vt[k][0], vt[k][1], vb[k][1], vb[k][0]))
    finish('ajPath', bm_, M['ajEarth'], smooth_sides=False)


path_ribbon(PATH, 1.8)

# the viewpoint: a paved platform on the hill, its parapet, the little shelter with its stepped stone roof
VZ = max(ground_m(VP[0] + 4.6 * math.cos(k * math.pi / 6), VP[1] + 4.6 * math.sin(k * math.pi / 6)) for k in range(12))
VZ = max(VZ, ground_m(*VP)) + 0.35
oct_v = [site(VP[0] + 4.6 * math.cos(k * math.pi / 4 + math.pi / 8), VP[1] + 4.6 * math.sin(k * math.pi / 4 + math.pi / 8)) for k in range(8)]
K.solid('pave', oct_v, VZ - 3.0, VZ)
for k in range(8):
    if k == 0:
        continue                                                    # the opening toward the path
    a0, a1 = k * math.pi / 4 + math.pi / 8, (k + 1) * math.pi / 4 + math.pi / 8
    pts = []
    for r_ in (4.5, 4.15):
        for a_ in ((a0, a1) if r_ > 4.3 else (a1, a0)):
            pts.append(site(VP[0] + r_ * math.cos(a_), VP[1] + r_ * math.sin(a_)))
    K.solid('wall', pts, VZ - 0.05, VZ + 0.85)
    pts = []
    for r_ in (4.56, 4.08):
        for a_ in ((a0, a1) if r_ > 4.3 else (a1, a0)):
            pts.append(site(VP[0] + r_ * math.cos(a_), VP[1] + r_ * math.sin(a_)))
    K.solid('pave', pts, VZ + 0.85, VZ + 0.97)
SH = (VP[0] - 1.6, VP[1] - 1.4)                                     # the shelter, at the platform's back
for i in (-1, 1):
    for j in (-1, 1):
        K.solid('wall', [site(SH[0] + i * 1.3 + p, SH[1] + j * 1.3 + q) for p, q in ((-0.16, -0.16), (0.16, -0.16), (0.16, 0.16), (-0.16, 0.16))], VZ - 0.02, VZ + 2.6)
for k, (hw_, z0_, z1_) in enumerate(((1.75, 2.6, 2.85), (1.6, 2.85, 3.05), (1.35, 3.05, 3.25), (1.08, 3.25, 3.45), (0.8, 3.45, 3.65), (0.52, 3.65, 3.85))):
    K.solid('roof', [site(SH[0] + p * hw_, SH[1] + q * hw_) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], VZ + z0_, VZ + z1_)
lathe_at('roof', *site(*SH), VZ + 3.84, [(0.3, 0.0), (0.34, 0.12), (0.12, 0.3), (0.16, 0.42), (0.03, 0.75)], segs=12)

K.build({'carve': M['ajCarve'], 'cut': M['ajCut'], 'pave': M['ajPave'], 'wall': M['ajWall'], 'roof': M['ajRoof']})
for role, bm_ in ROUND.items():
    finish(f'ajRound{role}', bm_, {'carve': M['ajCarve'], 'cut': M['ajCut'], 'roof': M['ajRoof']}[role], smooth_all=True)

# ------------------------------------------------------------------ the Buddhas: one CC0 scan, stood and placed many times
src = import_model('artsmia-buddha', 'ajBuddhaSrc')
if src is not None:
    stand_sourced(src, cut=0.06, turn=0.0, height=1.0, z=0.0, mat=M['ajCarve'], report=False)
    for k, ((x, y), z, h, rot) in enumerate(BUDDHAS):
        ob = bpy.data.objects.new(f'ajBuddha{k}', src.data)
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(h * S, 4)
    bpy.data.objects.remove(src, do_unlink=True)


# ------------------------------------------------------------------ boulders in the river, scrub on the ledges and the bank, teak in groups
# ------------------------------------------------------------------ the waterfall at the gorge's head, and its stream down to the pool
M['ajFall'] = u_mat('ajFall', '#d3e5e0', 0.35, '#9ec3bb', 1.2, 0.5, 0.15)


def fall_course():
    """The water's course at TH_F: down the cliff's lain-back face a little out from the rock, then over the
    path's terrace and down the bank to the pool; (d, z, on the cliff) from the top."""
    pts = []
    for k in range(48):
        zn = ZN_TOP - 0.4 - (ZN_TOP - 0.4 - ZB) * k / 47
        r, z, _ = cliff_point(TH_F, zn)
        if z < ground_m(*at(r - 0.45, TH_F)) + 0.15:
            break
        pts.append((r - 0.45, z + 0.05, True))
    d = pts[-1][0]
    while d > 15.9:
        d -= 0.45
        pts.append((d, max(ground_m(*at(d, TH_F)), 0.0) + 0.12, False))
    return pts


FALL = fall_course()
bm_ = bmesh.new()
rows = []
for k, (d, z, on_cliff) in enumerate(FALL):
    hwf = 1.5 + 1.0 * k / (len(FALL) - 1)
    dth = math.degrees(hwf / d)
    rows.append([bm_.verts.new(PL.p(*site(*at(d, TH_F + j * dth)), z + (0.0 if on_cliff else 0.04 * abs(j)))) for j in (-1, -0.5, 0, 0.5, 1)])
for r0, r1 in zip(rows, rows[1:]):
    for j in range(4):
        bm_.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))
finish('ajFall', bm_, M['ajFall'], smooth_all=True)
foam = []
for k in range(60):                                                 # white water where it lands and down the cascade
    d, z, on_cliff = FALL[rng.randrange(len(FALL))] if k < 30 else (rng.uniform(14.0, 17.0), 0.05, False)
    th = TH_F + math.degrees(rng.uniform(-2.0, 2.0) / d)
    r = rng.uniform(0.3, 0.75)
    a, b = at(d - (0.25 if on_cliff else 0.0), th)
    foam.append((PL.p(*site(a, b), z + 0.12 * r), r * S, rng.uniform(0.45, 0.65)))
blob_cloud('ajFoam', M['ajFall'], foam, subdivisions=2)

rocks = []
for k in range(900):                                                # boulders along the river's bed and banks
    kr = rng.randrange(len(RIVER) - 1)
    (x0, y0, t0), (x1, y1, _) = RIVER[kr], RIVER[kr + 1]
    ln = math.hypot(x1 - x0, y1 - y0) or 1.0
    off = (1.0 if rng.random() < 0.5 else -1.0) * (hw_t(t0) * rng.uniform(0.55, 1.0) ** 0.5 + rng.uniform(-0.4, 2.4))
    a, b = x0 - (y1 - y0) / ln * off, y0 + (x1 - x0) / ln * off
    if math.hypot(a, b) > REACH - 2.5 or rng.random() < 0.4 or t0 < 3.0:
        continue
    if seg_d(a, b, *BRIDGE[0], *BRIDGE[1]) < 2.0:
        continue
    r = rng.uniform(0.3, 1.0) * (1.25 if abs(off) > hw_t(t0) else 1.0)
    rocks.append((PL.p(*site(a, b), max(ground_m(a, b), 0.0) + 0.25 * r), r * S, rng.uniform(0.55, 0.8)))
blob_cloud('ajBoulders', M['ajBoulder'], rocks, subdivisions=2)

scrub, dry = [], []
for lz, _ in LEDGES[1:] + [(ZN_TOP - 0.2, 0.0)]:
    th = TH_A + 6.0
    while th < TH_B - 6.0:
        th += math.degrees(rng.uniform(0.8, 2.0) / R)
        if nz(th, lz, 0.09, 5) < -0.05 or abs(th - TH_F) < 5.0:
            continue
        zw = ledge_z(math.radians(th) * R, lz) if lz < ZN_TOP - 1.0 else lz
        r_lo, z_lo, ce = cliff_point(th, zw - 0.25)
        r_hi, z_hi, _ = cliff_point(th, zw + 0.25)
        if ce < 0.3:
            continue
        rr = (r_lo + r_hi) / 2 if lz < ZN_TOP - 1.0 else r_hi + 1.2
        rad = rng.uniform(0.45, 1.0)
        a, b = at(rr, th)
        (scrub if rng.random() < 0.6 else dry).append((PL.p(*site(a, b), (z_lo + z_hi) / 2 + 0.3 * rad), rad * S, rng.uniform(0.6, 0.85)))
blob_cloud('ajScrubs', M['ajScrub'], scrub, subdivisions=2)
blob_cloud('ajScrubsDry', M['ajScrubDry'], dry, subdivisions=2)


def vis_m(a, b):
    """The visible ground's height: the cliff's top strip over the caves, the tile's ground elsewhere."""
    d, th = polar(a, b)
    if TH_A + 4.0 < th < TH_B - 4.0 and R - 3.3 < d < R + rec(th) + 0.9:
        top, lk, sk = top_z(th) - 0.02 - sink(th), lean(th), sink(th)
        if lk > 0.05:                                               # on the lain-back face (its lowest likely surface)
            return min(top, max(bench(th) - sk, foot(th) - sk + (d - R + 3.3) / lk))
        if d > R + 1.0:
            return top
    return ground_m(a, b)


LAND = Land(base=lambda x, y: vis_m(*unsite(x / S, y / S)) * S)


def keep_clear(x, y, r):
    a, b = unsite(x / S, y / S)
    d, th = polar(a, b)
    rm = r / S
    if DS_R - 3.0 < th < CV[-1].th1 + 8.0 and D_BANK - 2.0 - rm < d < R + 1.5 + rm:
        return True                                                 # the bank, the path, the cliff's face over the caves
    e, outer, w = river_e(a, b, d, th)
    if e < w + 3.5 + rm:
        return True
    s_, c_ = stair_frame(a, b)
    if -3.0 < s_ < SP_L + 3.0 and abs(c_) < 3.5 + rm:
        return True
    if min(seg_d(a, b, *p, *q) for p, q in zip(PATH, PATH[1:])) < 2.2 + rm or math.hypot(a - VP[0], b - VP[1]) < 7.0 + rm:
        return True
    if seg_d(a, b, *BRIDGE[0], *BRIDGE[1]) < 3.0 + rm:
        return True
    if abs(th - TH_F) < math.degrees((2.8 + rm) / max(d, 1.0)) and d < R + 1.5:
        return True                                                 # the waterfall and its stream
    return False


FOREST = ('#4b7a2c', '#5d8a36', '#729646')                         # dry deciduous woods: teak and its mixed greens


def lip_mask(x, y):
    """The cliff's top: a thin lip, and the slopes falling from it to the tile's edge."""
    a, b = unsite(x / S, y / S)
    d, th = polar(a, b)
    if not TH_A - 14.0 < th < TH_B + 14.0:
        return -1.0
    if th < DS_R - 3.0 or th > CV[-1].th1 + 8.0:                    # the horseshoe's ends: wooded from the bank up
        return min((d - D_BANK) / 2.0, 1.0) + 0.25 * nz(a, b, 1 / 9.0, 13)
    return min((d - R - 1.5) / 2.0, 1.0) + 0.25 * nz(a, b, 1 / 9.0, 13)


def floor_mask(x, y):
    """The gorge's floor inside the bend and the land out to the front."""
    a, b = unsite(x / S, y / S)
    d, th = polar(a, b)
    if TH_A - 8.0 < th < TH_B + 8.0 and d > D_BANK - 1.5:
        return -1.0
    return 0.75 + 0.4 * nz(a, b, 1 / 13.0, 21)


class SteepLand(Land):
    """The same ground, its woods let onto the steep falls behind the cliff's lip (thick on them in life)."""
    def slope(self, x, y, e=0.008):
        return min(Land.slope(self, x, y, e), 1.2)


LAND_LIP = SteepLand(base=lambda x, y: vis_m(*unsite(x / S, y / S)) * S)
wood(LAND_LIP, lip_mask, kind='broadleaf', size=0.058, density=1.5, cap=650, seed=41, colours=FOREST, gaps=0.08, avoid=keep_clear)
wood(LAND, floor_mask, kind='broadleaf', size=0.058, density=1.6, cap=450, seed=43, colours=FOREST, gaps=0.08, avoid=keep_clear)


def bank_mask(x, y):
    """The bank below the path along the caves: thick low scrub, never tall enough to hide the verandas."""
    a, b = unsite(x / S, y / S)
    d, th = polar(a, b)
    if not DS_R - 3.0 < th < CV[-1].th1 + 8.0 or not D_BANK - 1.0 < d < D_BENCH - 0.6:
        return -1.0
    return 0.6 + 0.5 * nz(a, b, 1 / 6.0, 23)


def bank_clear(x, y, r):
    a, b = unsite(x / S, y / S)
    d, th = polar(a, b)
    rm = r / S
    e, _, w = river_e(a, b)
    s_, c_ = stair_frame(a, b)
    return (e < w + 1.2 + rm or -1.5 < s_ < SP_L + 1.5 and abs(c_) < 2.2 + rm
            or seg_d(a, b, *BRIDGE[0], *BRIDGE[1]) < 2.4 + rm or abs(th - TH_F) < math.degrees((2.6 + rm) / max(d, 1.0)))


wood(LAND, bank_mask, kind='broadleaf', size=0.026, density=1.4, cap=520, seed=53, colours=('#4f7430', '#5e8236', '#6f8c3c'),
     gaps=0.25, trunks=False, avoid=bank_clear)

# ------------------------------------------------------------------ visitors
spots = []
for c in CV:
    for k in range(2 if c.W > 13 else 1):
        th = c.th0 + c.span * rng.uniform(0.2, 0.8)
        spots.append((*site(*at(R - 4.4 + rng.uniform(-0.4, 0.6), th)), c.L))
for s_ in (0.3, 0.62):
    a, b = SP1[0] + SP_U[0] * SP_L * s_, SP1[1] + SP_U[1] * SP_L * s_
    spots.append((*site(a, b), stair_z(SP_L * s_) + 0.05))
spots.append((*site((BRIDGE[0][0] + BRIDGE[1][0]) / 2, (BRIDGE[0][1] + BRIDGE[1][1]) / 2), ST_FOOT))
for p, q in ((-1.2, 1.4), (1.6, 0.6), (0.4, -2.0)):
    spots.append((*site(VP[0] + p, VP[1] + q), VZ))
for t in (0.35, 0.7):
    a, b = PATH[1][0] + (PATH[3][0] - PATH[1][0]) * t, PATH[1][1] + (PATH[3][1] - PATH[1][1]) * t
    spots.append((*site(a, b), ground_m(a, b) + 0.12))
K.people(spots, PL.people_scale(1.5), seed=19826)
render('ajanta')

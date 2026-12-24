# Tien Shan (Ala-Archa) in the high-quality look (hq.py, parts.py, scenery.py's spruce and tussocks): the
# head of the Ala-Archa gorge in Kyrgyzstan's Tien Shan, as a museum model cut from the range. Across the
# back the main crest, its granite peaks standing in jagged towers (the crown of Korona among them), their
# faces ribbed by buttresses with couloirs between, bare rock on the steep and snow on the ledges, the
# gentler tops and down the gullies; a glacier filling the cirque between two spurs and flowing down its
# trough, smooth and pale blue, to its snout among moraines; rock walls on either side, rising inside the
# rim and falling to it in long slopes. Down the valley the glacier's river, milky turquoise, meandering
# over stones and riffles between gravel bars to run out over the edge; dark Tien Shan spruce, tall and
# narrow, in groups on the lower slopes and at the walls' feet; alpine meadow on the valley floor with its
# tussocks, flowers and granite boulders; a trail up the valley with hikers on it and a plank footbridge
# over the river to a yurt (its felt walls, patterned band, the crown's crossed bars) with horses grazing.
# The ground is one piece with the base (ground_tile); its rock, scree, snow and ice are painted from
# fields worked out once on a grid, so their edges are crisp and never stepped.
# Run: blender -b --factory-startup -P ala-archa.py -- ala-archa-1024.png 1024 ala-archa.blend [samples]
import os, sys, math, random, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import scenery as sc
import hq
import numpy as np

setup(base=False)
T0 = time.time()
PL = Plan(0.022)
S = PL.S
rng = random.Random(7342)
CA, SA = math.cos(math.radians(32.0)), math.sin(math.radians(32.0))     # u across the camera's view, v away from it


def to_xy(u, v):
    return u * CA + v * SA, -u * SA + v * CA


# ------------------------------------------------------------------ noise on whole arrays
_PERMS = {}
_GA = np.arange(256) * 2.39996323
_GX, _GY = np.cos(_GA), np.sin(_GA)


def perlin(x, y, seed=0):
    """Gradient noise over arrays, about -0.7 to 0.7."""
    if seed not in _PERMS:
        p = np.random.RandomState(seed).permutation(256)
        _PERMS[seed] = np.concatenate([p, p])
    p = _PERMS[seed]
    x, y = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
    fx, fy = np.floor(x), np.floor(y)
    xf, yf = x - fx, y - fy
    xi, yi = fx.astype(np.int64) & 255, fy.astype(np.int64) & 255
    a, b = p[xi], p[xi + 1]
    h00, h01, h10, h11 = p[a + yi], p[a + yi + 1], p[b + yi], p[b + yi + 1]
    n00 = _GX[h00] * xf + _GY[h00] * yf
    n10 = _GX[h10] * (xf - 1) + _GY[h10] * yf
    n01 = _GX[h01] * xf + _GY[h01] * (yf - 1)
    n11 = _GX[h11] * (xf - 1) + _GY[h11] * (yf - 1)
    fu = xf * xf * xf * (xf * (xf * 6 - 15) + 10)
    fv = yf * yf * yf * (yf * (yf * 6 - 15) + 10)
    nx0 = n00 + fu * (n10 - n00)
    nx1 = n01 + fu * (n11 - n01)
    return nx0 + fv * (nx1 - nx0)


def fbm(x, y, octaves, seed):
    out, amp, f = 0.0, 1.0, 1.0
    for i in range(octaves):
        out = out + amp * perlin(x * f, y * f, seed + i)
        amp, f = amp * 0.5, f * 2.03
    return out


def ridged(x, y, octaves, seed):
    """Ridged noise, 0 to about 1: sharp crests branching like a drainage net, never even stripes."""
    out, amp, f, tot = 0.0, 1.0, 1.0, 0.0
    for i in range(octaves):
        out = out + amp * (1.0 - np.minimum(1.0, 1.5 * np.abs(perlin(x * f, y * f, seed + i)))) ** 2
        tot += amp
        amp, f = amp * 0.5, f * 2.07
    return out / tot


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the grid every field is worked out on
N = 1201
EXT = 1.5
DX = 2 * EXT / (N - 1)
_xs = np.linspace(-EXT, EXT, N)
X, Y = np.meshgrid(_xs, _xs, indexing='ij')
U, V = X * CA - Y * SA, X * SA + Y * CA
R = np.hypot(X, Y)


def polyline_field(pts, ds=0.008, reach=0.45):
    """Distance from each grid point to a polyline (through `pts`, smoothed), and how far along it (0..1),
    worked out within `reach` of it (9 beyond)."""
    line, _ = sc._resample(sc._spline(pts, 12), ds)
    D, T = np.full(U.shape, 9.0), np.zeros(U.shape)
    n = len(line) - 1
    for i, ((u0, v0), (u1, v1)) in enumerate(zip(line, line[1:])):
        (x0, y0), (x1, y1) = to_xy(u0, v0), to_xy(u1, v1)
        i0, i1 = max(0, int((min(x0, x1) - reach + EXT) / DX)), min(N, int((max(x0, x1) + reach + EXT) / DX) + 2)
        j0, j1 = max(0, int((min(y0, y1) - reach + EXT) / DX)), min(N, int((max(y0, y1) + reach + EXT) / DX) + 2)
        if i0 >= i1 or j0 >= j1:
            continue
        Us, Vs = U[i0:i1, j0:j1], V[i0:i1, j0:j1]
        du, dv = u1 - u0, v1 - v0
        L2 = du * du + dv * dv or 1e-12
        t = np.clip(((Us - u0) * du + (Vs - v0) * dv) / L2, 0.0, 1.0)
        d = np.hypot(Us - u0 - t * du, Vs - v0 - t * dv)
        Ds, Ts = D[i0:i1, j0:j1], T[i0:i1, j0:j1]
        c = d < Ds
        Ds[c] = d[c]
        Ts[c] = (i + t[c]) / n
    return D, T, line


# ------------------------------------------------------------------ the ranges: ridge lines and the faces falling from them
RIDGES = [  # (u, v, crest height): each line's crest, the faces falling from it on both sides; peaks and cols along it
    ([(-0.82, 0.44, 0.34), (-0.64, 0.60, 0.58), (-0.52, 0.66, 0.50), (-0.40, 0.70, 1.00), (-0.26, 0.76, 0.62), (-0.08, 0.84, 0.80),
      (0.10, 0.84, 0.64), (0.32, 0.74, 0.98), (0.50, 0.66, 0.60), (0.66, 0.56, 0.72), (0.84, 0.40, 0.40)], 2.3),   # the main crest
    ([(-0.64, 0.60, 0.58), (-0.90, 0.32, 0.52), (-1.00, -0.02, 0.44), (-0.95, -0.42, 0.30), (-0.80, -0.84, 0.10)], 2.0),   # the left wall
    ([(0.66, 0.56, 0.72), (0.97, 0.26, 0.55), (1.03, -0.12, 0.42), (0.94, -0.50, 0.26), (0.76, -0.86, 0.10)], 2.0),        # the right wall
    ([(-0.40, 0.70, 1.00), (-0.46, 0.44, 0.50), (-0.52, 0.18, 0.18)], 2.0),   # the spurs either side of the glacier
    ([(0.32, 0.74, 0.98), (0.46, 0.46, 0.48), (0.56, 0.18, 0.16)], 2.0),
    ([(-1.00, -0.02, 0.44), (-0.80, -0.18, 0.24), (-0.64, -0.26, 0.09)], 2.0),   # shorter spurs off the walls
    ([(1.03, -0.12, 0.42), (0.82, -0.02, 0.22), (0.66, 0.02, 0.09)], 2.0),
    ([(-0.45, 0.71, 1.02), (-0.40, 0.74, 1.08), (-0.35, 0.72, 1.03)], 2.6),   # Korona's crown of towers
]


def up2(c):
    """A coarse grid (every other point) brought back to the full one, bilinearly."""
    out = np.zeros((2 * c.shape[0] - 1, 2 * c.shape[1] - 1))
    out[::2, ::2] = c
    out[1::2, ::2] = 0.5 * (c[:-1] + c[1:])
    out[:, 1::2] = 0.5 * (out[:, :-1:2] + out[:, 2::2])
    return out


def ranges():
    """The ranges' height worked out on every other grid point (their shape needs no finer), then brought
    to the full grid with the fine relief added there."""
    Uc, Vc = U[::2, ::2], V[::2, ::2]
    best = np.full(Uc.shape, -2.0)
    gully = np.zeros(Uc.shape)
    for ri, (line, slope) in enumerate(RIDGES):
        acc = 0.0
        for si, ((u0, v0, h0), (u1, v1, h1)) in enumerate(zip(line, line[1:])):
            du, dv = u1 - u0, v1 - v0
            Lg = math.hypot(du, dv)
            a0, acc = acc, acc + Lg
            al = ((Uc - u0) * du + (Vc - v0) * dv) / Lg                          # along the line, running on past its ends
            t = np.clip(al / Lg, 0.0, 1.0)
            d = np.hypot(Uc - u0 - t * du, Vc - v0 - t * dv)
            crest0 = h0 + (h1 - h0) * t
            m = 1.06 * crest0 + 0.06 - 0.4 * slope * d > best - 0.01            # only where this face may stand highest
            if not m.any():
                continue
            t, d, crest = t[m], d[m], crest0[m]
            a = a0 + t * Lg
            an = a0 + al[m]                                                     # the ribs' run, never rings round a line's end
            sd = 100 * ri + 10 * si
            crest = crest + 0.055 * crest * ((1.0 - np.minimum(1.0, 1.4 * np.abs(perlin(a * 9.0, np.full(a.shape, 0.37 + ri), sd + 1)))) ** 2 - 0.42) \
                * ss(0.2, 0.45, crest)                                          # towers and notches along the crest
            w = 0.010 + 0.016 * ss(-0.2, 0.3, perlin(a * 5.0, np.full(a.shape, 1.7 + ri), sd + 2))
            p = np.where(d > w, d, d * d / (2 * w) + w / 2)                       # the crest rounded a little under its snow
            rib = (0.30 * perlin(an * 13.0 + 2.0 * d, d * 5.0, sd + 3) * (0.6 + 0.8 * ss(-0.3, 0.3, perlin(an * 3.0, d * 3.0, sd + 4)))
                   + 0.10 * perlin(an * 36.0, d * 10.0, sd + 5))                 # buttresses down the faces, branching and fading
            g = np.maximum(0.0, 1.0 - 4.0 * np.abs(perlin(an * 8.5, d * 1.6, sd + 6))) ** 2 * ss(0.03, 0.12, d)
            z = crest - slope * p * (1.6 - 0.95 * ss(0.0, 0.3, p)) * (1.0 - rib) - 0.10 * crest * g   # steep high, a long foot
            sub = best[m]
            up = z > sub
            sub[up] = z[up]
            best[m] = sub
            gs = gully[m]
            gs[up] = g[up]
            gully[m] = gs
    best, gully = up2(best), up2(gully)
    k = 0.1
    z = 0.5 * (best + np.sqrt(best * best + k * k))                          # a scree apron at the foot, never a wall onto the meadow
    z = np.maximum(0.0, z - 0.016)
    z = z + (0.038 * (ridged(U * 6.0, V * 6.0, 5, 50) - 0.45) + 0.009 * (ridged(U * 17.0, V * 17.0, 3, 60) - 0.45)) * ss(0.03, 0.3, z)   # rock relief branching over every face
    z = np.maximum(0.0, z) * (1.0 - ss(1.12, 1.40, R))                         # down to the meadow before the rim
    return z, gully


MZ, GULLY = ranges()
print('ranges', round(time.time() - T0, 1))

# ------------------------------------------------------------------ the cirque glacier high under the headwall
GLACIER = [(-0.02, 0.62), (0.01, 0.52), (0.04, 0.42)]
GD, GT, _ = polyline_field(GLACIER, 0.006)
GZ = np.interp(GT, [0.0, 0.5, 1.0], [0.615, 0.545, 0.475])                    # the ice filling the hollow under the crest
GW = np.interp(GT, [0.0, 0.6, 1.0], [0.15, 0.12, 0.08]) * (1.0 + 0.22 * perlin(U * 7.0, V * 7.0, 97) + 0.08 * perlin(U * 19.0, V * 19.0, 98))   # ragged margins
CREV = ss(0.86, 0.95, np.abs(np.sin(GT * 40.0 + 2.5 * perlin(U * 6, V * 6, 95)))) * ss(0.0, 0.25, perlin(U * 22, V * 22, 96)) * (GD < GW * 0.85) \
    * ss(0.4, 0.6, GT)                                                          # crevasses where it spills down from the hollow

# ------------------------------------------------------------------ the valley floor, the river, the trail
RIVER_PTS = [(0.00, 0.20), (-0.025, 0.13), (0.01, 0.03), (0.09, -0.10), (0.17, -0.33), (0.06, -0.57), (-0.06, -0.80), (0.05, -1.02), (0.15, -1.23), (0.08, -1.45), (0.03, -1.80)]
RD, RT, RIVER = polyline_field(RIVER_PTS, 0.006)
RD = RD + 0.004 * perlin(U * 40.0, V * 40.0, 71)                              # ragged banks
TRAIL_PTS = [(-0.50, -1.60), (-0.37, -1.25), (-0.30, -0.98), (-0.30, -0.72), (-0.22, -0.46), (-0.12, -0.25), (-0.06, -0.05),
             (-0.11, 0.14), (-0.21, 0.27)]
TD, TT, TRAIL = polyline_field(TRAIL_PTS, 0.006)
BRIDGE = (0.0, -0.915)                                                          # where the footbridge crosses
YURT = (0.44, -0.74)
SPUR_PTS = [(-0.30, -0.98), (-0.16, -0.94), (BRIDGE[0], BRIDGE[1]), (0.18, -0.86), (0.33, -0.79), (YURT[0] - 0.07, YURT[1] - 0.03)]
SD_, ST_, SPUR = polyline_field(SPUR_PTS, 0.006)

FLOOR = 0.012 + 0.085 * ss(-1.25, 0.2, V) + 0.006 * fbm(U * 4.0, V * 4.0, 3, 80) + 0.03 * ss(0.03, 0.4, RD)
H0 = FLOOR + MZ
SERAC = ss(0.7, 0.85, GT) * (ridged(U * 26.0, V * 26.0, 3, 92) - 0.4)            # its snout broken into seracs
ICE_TOP = GZ + 0.02 * (1.0 - np.minimum(1.0, GD / GW) ** 2) + 0.004 * perlin(U * 12, V * 12, 91) - 0.008 * CREV + 0.02 * SERAC   # bulging, crevassed
E = np.maximum(0.0, GD - GW)                                                    # how far out from the ice's margin
H = np.maximum(H0, (ICE_TOP - 1.2 * E) * (E < 0.12))                             # the ice fills the hollow; the rock stands up through it where higher
WG = ss(1.04 * GW, 0.92 * GW, GD) * ss(0.0, 0.006, ICE_TOP - H0)                 # the ice itself
MOR = ss(0.0, 0.006, E) * ss(0.002, 0.008, H - H0)                              # the moraine banked round its edge and snout
H = H + 0.006 * MOR * (0.7 + 0.5 * perlin(U * 30, V * 30, 90))
STREAM_PTS = [(0.04, 0.40), (0.02, 0.35), (-0.01, 0.29), (0.00, 0.21)]   # the meltwater tumbling down the gorge to the river
SDD, STT, STREAM = polyline_field(STREAM_PTS, 0.006)
SDD = SDD + 0.002 * perlin(U * 50.0, V * 50.0, 72)
STREAM_W = 0.007 + 0.012 * STT
CASC = ss(STREAM_W + 0.003, STREAM_W - 0.002, SDD) * (1.0 - ss(0.3, 0.6, WG))
H = H - 0.007 * ss(STREAM_W + 0.012, STREAM_W, SDD) * (1.0 - ss(0.3, 0.6, WG))
HW_R = 0.024 + 0.022 * RT                                                       # the river's half-width, widening downstream
CARVE = 0.013 * (1.0 - ss(HW_R, HW_R + 0.022, RD)) * (1.0 - ss(1.34, 1.46, R))
H = H - CARVE
H = H - 0.0025 * (1.0 - ss(0.008, 0.016, np.minimum(TD, SD_))) * (MZ < 0.05)  # the trail worn a little into the meadow
H = np.maximum(H, 0.0)

GY_, GX_ = np.gradient(H, DX)
SLOPE = np.hypot(GX_, GY_)


def sample(F, x, y):
    """A field's value at a point (bilinear)."""
    fx, fy = (x + EXT) / DX, (y + EXT) / DX
    i, j = min(max(int(fx), 0), N - 2), min(max(int(fy), 0), N - 2)
    a, b = min(max(fx - i, 0.0), 1.0), min(max(fy - j, 0.0), 1.0)
    return (F[i, j] * (1 - a) + F[i + 1, j] * a) * (1 - b) + (F[i, j + 1] * (1 - a) + F[i + 1, j + 1] * a) * b


def sample_many(F, x, y):
    fx, fy = np.clip((x + EXT) / DX, 0, N - 1.001), np.clip((y + EXT) / DX, 0, N - 1.001)
    i, j = fx.astype(np.int64), fy.astype(np.int64)
    a, b = fx - i, fy - j
    return (F[i, j] * (1 - a) + F[i + 1, j] * a) * (1 - b) + (F[i, j + 1] * (1 - a) + F[i + 1, j + 1] * a) * b


def hgt(x, y):
    return sample(H, x, y)


def huv(u, v):
    return hgt(*to_xy(u, v))


# ------------------------------------------------------------------ what lies where: fields the ground's paint reads
NOISE1 = perlin(U * 6.0, V * 6.0, 201) + 0.5 * perlin(U * 15.0, V * 15.0, 202)
ROCKP = np.maximum(ss(0.55, 1.05, SLOPE + 0.25 * NOISE1), ss(0.30, 0.44, H + 0.05 * NOISE1)) * ss(0.012, 0.05, MZ)
SNOWLINE = 0.46 + 0.06 * perlin(U * 3.0, V * 3.0, 203)
SNOWP = ss(SNOWLINE - 0.05, SNOWLINE + 0.05, H) * (1.0 - ss(1.7, 2.8, SLOPE)) + 0.75 * GULLY * ss(0.28, 0.42, H) + 0.35 * ss(0.7, 0.95, H)
SNOWP = np.clip(np.maximum(SNOWP, ss(0.2, 0.6, WG) * (1.0 - ss(0.42, 0.62, GT + 0.1 * perlin(U * 14, V * 14, 99)))), 0.0, 1.0)   # the glacier's upper part under snow
SCREEP = (ss(0.25, 0.5, SLOPE) * (1.0 - ss(0.22, 0.36, H)) * ss(0.01, 0.04, MZ) * ss(-0.1, 0.25, perlin(U * 9.0, V * 9.0, 204) + 0.5 * GULLY)
          + 1.0 * ss(0.3, 0.6, MOR) * (1.0 - ss(0.6, 0.9, WG)) + 1.0 * ((RD > HW_R - 0.002) & (RD < HW_R + 0.014 + 0.012 * perlin(U * 25, V * 25, 205) + 0.03 * (RT < 0.12))))
SCREEP = np.clip(SCREEP, 0.0, 1.0)
ICEP = ss(0.45, 0.7, WG + 0.15 * perlin(U * 40, V * 40, 206)) * ss(0.42, 0.62, GT + 0.1 * perlin(U * 14, V * 14, 99))
DIRT = ICEP * np.clip(ss(0.8, 1.0, GT) + 0.7 * ss(0.75, 1.0, GD / GW), 0.0, 1.0)   # grey with grit at its snout and edges, blue in its cracks
FOREST = ss(0.02, 0.2, fbm(U * 3.4, V * 3.4, 3, 210) + 0.4 * ss(0.03, 0.12, MZ) - 0.12) * ss(0.005, 0.03, MZ + 0.04 * ss(0.12, 0.3, RD)) \
    * (1.0 - ss(0.3, 0.4, H)) * (R < 1.32)
LAP = (np.roll(H, 1, 0) + np.roll(H, -1, 0) + np.roll(H, 1, 1) + np.roll(H, -1, 1) - 4.0 * H) / (DX * DX)
for _ in range(3):
    LAP = (LAP + np.roll(LAP, 2, 0) + np.roll(LAP, -2, 0) + np.roll(LAP, 2, 1) + np.roll(LAP, -2, 1)) / 5.0
CAV = np.clip(0.5 - 0.006 * LAP, 0.0, 1.0)                                       # hollows dark, ribs and crests pale
WATER = RD < HW_R - 0.003
TRAILM = (np.minimum(TD, SD_) < 0.011) & ~WATER

# ------------------------------------------------------------------ materials
M['aaWater'] = material('aaWater', '#5f9ea6', 0.08, vary='#558f98', vary_scale=9, bump=0.05, bump_scale=50, coat=0.5)
M['aaTrail'] = material('aaTrail', '#a99a7f', 0.95, vary='#9a8b70', vary_scale=40, bump=0.35, bump_scale=500)


def land_material():
    """The ground's one paint: meadow, then scree, rock, snow and ice laid over it by the fields."""
    mat = bpy.data.materials.new('aaLand')
    mat.use_nodes = True
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    geo = n.new('ShaderNodeNewGeometry')

    def attr(name):
        a = n.new('ShaderNodeAttribute')
        a.attribute_name = name
        return a.outputs['Fac']

    def noise(scale, detail=4.0):
        t = n.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = scale
        t.inputs['Detail'].default_value = detail
        l.new(tc.outputs['Object'], t.inputs['Vector'])
        return t.outputs['Fac']

    def op(kind, a, b=None, c=None):
        m = n.new('ShaderNodeMath')
        m.operation = kind
        for k, s in enumerate((a, b, c)):
            if s is None:
                continue
            if isinstance(s, (int, float)):
                m.inputs[k].default_value = s
            else:
                l.new(s, m.inputs[k])
        return m.outputs[0]

    def jitter(src, *terms):
        out = src
        for sock, amt in terms:
            out = op('MULTIPLY_ADD', op('SUBTRACT', sock, 0.5), amt, out)
        return out

    def step(src, lo, hi):
        r = n.new('ShaderNodeMapRange')
        r.clamp = True
        l.new(src, r.inputs['Value'])
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
        return r.outputs['Result']

    def mix(fac, a, b):
        m = n.new('ShaderNodeMix')
        m.data_type = 'RGBA'
        if isinstance(fac, (int, float)):
            m.inputs['Factor'].default_value = fac
        else:
            l.new(fac, m.inputs['Factor'])
        for idx, c in ((6, a), (7, b)):
            if isinstance(c, str):
                m.inputs[idx].default_value = lin(c)
            else:
                l.new(c, m.inputs[idx])
        return m.outputs[2]

    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], sep.inputs[0])
    nz = sep.outputs['Z']
    w_scree = step(jitter(attr('screep'), (noise(22.0), 0.35), (noise(90.0), 0.2)), 0.47, 0.53)
    w_rock = step(jitter(attr('rockp'), (noise(16.0), 0.35), (noise(70.0), 0.18)), 0.47, 0.53)
    w_snow = step(op('MULTIPLY_ADD', op('SUBTRACT', nz, 0.70), 0.65, jitter(attr('snowp'), (noise(12.0), 0.4), (noise(55.0), 0.16))), 0.47, 0.53)
    w_ice = step(jitter(attr('icep'), (noise(26.0), 0.25)), 0.45, 0.55)
    meadow = mix(step(noise(7.0), 0.42, 0.62), '#6f9440', '#8fa04c')
    meadow = mix(op('MULTIPLY', step(noise(3.0), 0.5, 0.66), 0.7), meadow, '#5b8636')
    meadow = mix(op('MULTIPLY', attr('forest'), 0.75), meadow, '#4b6a32')
    scree = mix(step(noise(45.0, 6.0), 0.35, 0.65), '#a39e93', '#8a857b')
    rock = mix(step(noise(5.0), 0.38, 0.66), '#6c6862', '#857e72')
    rock = mix(op('MULTIPLY', step(noise(140.0, 6.0), 0.55, 0.7), 0.55), rock, '#4f4c48')
    cav = attr('cav')
    rock = mix(step(cav, 0.5, 0.15), rock, '#45423e')                  # dark down the gullies and hollows
    rock = mix(op('MULTIPLY', step(cav, 0.55, 0.85), 0.6), rock, '#9a9286')   # pale along the ribs and crests
    snow = mix(step(noise(18.0), 0.4, 0.7), '#f4f7fa', '#e3eaf1')
    ice = mix(step(noise(11.0), 0.35, 0.7), '#c4d8e1', '#a9c4d1')
    ice = mix(op('MULTIPLY', step(noise(70.0, 6.0), 0.5, 0.75), 0.5), ice, '#e3ecef')   # pale wind-scoured patches
    ice = mix(op('MULTIPLY', step(jitter(attr('dirt'), (noise(30.0), 0.4)), 0.35, 0.65), 0.85), ice, '#8e9391')
    ice = mix(step(attr('crev'), 0.25, 0.6), ice, '#5d8ca6')
    col = mix(w_scree, meadow, scree)
    col = mix(w_rock, col, rock)
    col = mix(w_snow, col, snow)
    col = mix(w_ice, col, ice)
    w_casc = step(attr('casc'), 0.4, 0.6)
    col = mix(w_casc, col, mix(step(noise(60.0, 6.0), 0.4, 0.7), '#eef4f5', '#a7c8d1'))   # the meltwater white over its stones
    l.new(col, bsdf.inputs['Base Color'])
    rough = op('MULTIPLY_ADD', w_casc, -0.4, op('MULTIPLY_ADD', w_snow, -0.3, op('MULTIPLY_ADD', w_ice, -0.5, 0.92)))
    l.new(rough, bsdf.inputs['Roughness'])
    bt = n.new('ShaderNodeTexNoise')
    bt.inputs['Scale'].default_value = 380.0
    bt.inputs['Detail'].default_value = 8.0
    l.new(tc.outputs['Object'], bt.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value = 0.002
    l.new(op('MULTIPLY_ADD', op('MULTIPLY', w_rock, op('SUBTRACT', 1.0, w_snow)), 0.55, 0.2), bump.inputs['Strength'])
    l.new(bt.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return cavity(mat, 0.03, 0.55)


M['aaLand'] = land_material()
LAND, WAT, TRL = 0, 1, 2


def pick(z, nz, x, y):
    fx, fy = int(round((x + EXT) / DX)), int(round((y + EXT) / DX))
    if WATER[fx, fy]:
        return WAT
    if TRAILM[fx, fy]:
        return TRL
    return LAND


RINGS, SEGS = (420, 1300) if hq.SIZE >= 700 else (230, 720)                   # a coarser ground for quick checks
turf = ground_tile(hgt, [M['aaLand'], M['aaWater'], M['aaTrail']], pick, rings=RINGS, segs=SEGS)
print('tile', round(time.time() - T0, 1))
# the fields onto the ground's vertices, so the paint reads them smoothly
me = turf.data
co = np.zeros(len(me.vertices) * 3)
me.vertices.foreach_get('co', co)
vx, vy = co[0::3], co[1::3]
for name, F in (('rockp', ROCKP), ('snowp', SNOWP), ('screep', SCREEP), ('icep', ICEP), ('forest', FOREST), ('dirt', DIRT), ('crev', CREV * ICEP), ('cav', CAV), ('casc', CASC)):
    at = me.attributes.new(name, 'FLOAT', 'POINT')
    at.data.foreach_set('value', sample_many(F.astype(np.float64), vx, vy).astype(np.float32))
me.update()
print('ground', round(time.time() - T0, 1))


# ------------------------------------------------------------------ helpers for things standing on the ground
def at_uv(u, v):
    return to_xy(u, v)


def on_ground(x, y, r=0.0):
    if r <= 0.0:
        return hgt(x, y)
    return min(hgt(x + r * i, y + r * j) for i, j in ((0, 0), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)))


def field(F, x, y):
    return F[int(round((x + EXT) / DX)), int(round((y + EXT) / DX))]


TAKEN = {}


def free(x, y, r):
    cx, cy = int(math.floor(x / 0.08)), int(math.floor(y / 0.08))
    return not any(math.hypot(x - ox, y - oy) < (r + orr) for i in (-1, 0, 1) for j in (-1, 0, 1) for ox, oy, orr in TAKEN.get((cx + i, cy + j), ()))


def take(x, y, r):
    TAKEN.setdefault((int(math.floor(x / 0.08)), int(math.floor(y / 0.08))), []).append((x, y, r))


def open_ground(x, y, r, margin=0.05):
    """Whether a spot is meadow or slope free of the river, the trail, the glacier and the base's edge."""
    return (math.hypot(x, y) + r < 1.45 - margin and field(RD, x, y) > field(HW_R, x, y) + 0.02 + r and min(field(TD, x, y), field(SD_, x, y)) > 0.02 + r
            and field(GD, x, y) > field(GW, x, y) + 0.05 and math.hypot(x - to_xy(*YURT)[0], y - to_xy(*YURT)[1]) > 0.14 + r)


# keep clear of the yurt, the bridge and the horses' meadow
for (u, v), r in ((YURT, 0.13), (BRIDGE, 0.06), ((0.60, -0.58), 0.05), ((0.30, -0.56), 0.05), ((0.57, -0.93), 0.05)):
    take(*to_xy(u, v), r)

# ------------------------------------------------------------------ Tien Shan spruce, tall and narrow, in groups
SPRUCE = ('#22402f', '#2a4b37', '#1d3a2e')
smats = [material(f'aaSpruce{k}', c, 0.85, vary=sc._shade(c, 0.88), vary_scale=40.0, bump=0.35, bump_scale=120.0) for k, c in enumerate(SPRUCE)]
SV, SF = [[] for _ in smats], [[] for _ in smats]
TV, TF = [], []
trees = 0
for _ in range(60000):
    if trees >= 330:
        break
    x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4)
    f = field(FOREST, x, y)
    if f < 0.35 or rng.random() > f:
        continue
    r = rng.uniform(0.017, 0.028)
    if field(SLOPE, x, y) > 1.45 or not open_ground(x, y, r) or field(ROCKP, x, y) > 0.6 or not free(x, y, 0.8 * r):
        continue
    h = r * rng.uniform(6.2, 7.6)
    z = on_ground(x, y, 0.6 * r) - 0.004
    ti = 0 if perlin(np.array(x * 5.0), np.array(y * 5.0), 220) > 0.08 else (2 if rng.random() < 0.4 else 1)
    sc._conifer(SV[ti], SF[ti], x, y, z, h, r, rng)
    sc._prism(TV, TF, x, y, z - 0.004, z + 0.22 * h, 0.1 * r, 0.07 * r, sides=5)
    take(x, y, 0.8 * r)
    trees += 1
for k, mat in enumerate(smats):
    if SV[k]:
        sc._mesh(f'aaSpruce{k}', SV[k], SF[k], [mat], smooth=True)
sc._mesh('aaSpruceTrunks', TV, TF, [M['trunk']], smooth=True)
print('spruce', trees, round(time.time() - T0, 1))

# ------------------------------------------------------------------ the river's stones and riffles
STV, STF = [], []
FOAM = []
for k in range(4, len(RIVER) - 2, 2):
    u0, v0 = RIVER[k]
    x0, y0 = to_xy(u0, v0)
    if math.hypot(x0, y0) > 1.38:
        continue
    u1, v1 = RIVER[k + 1]
    L = math.hypot(u1 - u0, v1 - v0) or 1.0
    nu, nv = -(v1 - v0) / L, (u1 - u0) / L
    t = k / (len(RIVER) - 1)
    hw = 0.024 + 0.022 * t
    zw = huv(u0, v0)
    if k % 8 == 0:                                           # a riffle: a line of stones across, white water over and behind them
        for j in range(5):
            o = -0.85 * hw + 1.7 * hw * j / 4 + rng.uniform(-0.004, 0.004)
            x, y = to_xy(u0 + o * nu, v0 + o * nv)
            rr = rng.uniform(0.006, 0.010)
            sc._stone(STV, STF, (x, y, G + zw - 0.3 * rr), 1.25 * rr, rr, 0.6 * rr, rng.uniform(0, 3), 10.0 + k + j)
        for j in range(9):
            o = -0.9 * hw + 1.8 * hw * j / 8
            a = rng.uniform(0.004, 0.02)
            x, y = to_xy(u0 + o * nu - a * (u1 - u0) / L, v0 + o * nv - a * (v1 - v0) / L)
            FOAM.append(((x, y, G + zw + 0.0005), rng.uniform(0.006, 0.010), 0.18))
    for side in (-1, 1):                                     # boulders half in the water along its edges
        if rng.random() < 0.55:
            o = side * (hw + rng.uniform(-0.006, 0.01))
            x, y = to_xy(u0 + o * nu, v0 + o * nv)
            rr = rng.uniform(0.006, 0.014)
            sc._stone(STV, STF, (x, y, G + min(zw, hgt(x, y)) - 0.25 * rr), 1.2 * rr, rr, 0.65 * rr, rng.uniform(0, 3), 40.0 + k + side)
    if rng.random() < 0.35:                                  # and a boulder out in the stream with water breaking round it
        o = rng.uniform(-0.5, 0.5) * hw
        x, y = to_xy(u0 + o * nu, v0 + o * nv)
        rr = rng.uniform(0.007, 0.011)
        sc._stone(STV, STF, (x, y, G + zw - 0.25 * rr), 1.2 * rr, rr, 0.6 * rr, rng.uniform(0, 3), 70.0 + k)
        for j in range(3):
            FOAM.append(((x + rng.uniform(-0.6, 0.6) * rr, y + rng.uniform(-0.6, 0.6) * rr, G + zw + 0.0005), 0.6 * rr, 0.2))
sc._mesh('aaRiverStones', STV, STF, [cavity(material('aaStone', '#9a968d', 0.8, vary='#84807a', vary_scale=60.0, bump=0.3, bump_scale=300), 0.01, 0.6)])
blob_cloud('aaRiffles', material('aaFoam', '#eef5f4', 0.6), FOAM, subdivisions=2)

# ------------------------------------------------------------------ the ice cave the river leaves the glacier by
su, sv = GLACIER[-1]
for k in range(60):                                                             # walk down from the glacier's end to its snout
    if field(WG, *to_xy(su + 0.3 * 0.004 * k, sv - 0.004 * k)) < 0.5:
        break
cx_, cy_ = to_xy(su + 0.3 * 0.004 * (k - 3), sv - 0.004 * (k - 3))
blob_cloud('aaIceCave', material('aaCaveDark', '#22323c', 0.6), [((cx_, cy_, G + hgt(cx_, cy_) + 0.004), 0.022, 0.75)], subdivisions=3)
blob_cloud('aaIceCaveLip', material('aaCaveIce', '#9fc0cf', 0.3), [((cx_ + dx, cy_ + dy, G + hgt(cx_, cy_) + 0.02), 0.012, 0.5)
                                                                for dx, dy in ((0.012, 0.004), (-0.012, -0.004), (0.0, 0.006))], subdivisions=2)

# ------------------------------------------------------------------ granite boulders on the meadow and the slopes' feet
BV, BF = [], []
placed = 0
for _ in range(4000):
    if placed >= 46:
        break
    x, y = rng.uniform(-1.35, 1.35), rng.uniform(-1.35, 1.35)
    r = rng.uniform(0.012, 0.03)
    if field(MZ, x, y) > 0.12 or field(SLOPE, x, y) > 0.6 or not open_ground(x, y, r) or not free(x, y, r):
        continue
    sc._block(BV, BF, x, y, on_ground(x, y, 0.5 * r) - 0.25 * r, r, rng)
    take(x, y, r)
    placed += 1
M['aaGranite'] = cavity(material('aaGranite', '#8b867e', 0.85, vary='#77736c', vary_scale=50.0, bump=0.5, bump_scale=300), 0.01, 0.55)
sc._mesh('aaBoulders', BV, BF, [M['aaGranite']], smooth=False)


# ------------------------------------------------------------------ the meadow's tussocks and flowers
class _Meadow:
    flat = False
    feats = []

    def z(self, x, y):
        return hgt(x, y)

    def ground(self, x, y, r=0.0):
        return on_ground(x, y, r)

    def slope(self, x, y, e=0.008):
        return field(SLOPE, x, y)

    def clear(self, x, y, r=0.0, margin=0.03):
        return open_ground(x, y, r, margin) and field(ROCKP, x, y) < 0.3 and field(SCREEP, x, y) < 0.3 and free(x, y, 0.5 * r)

    def occupy(self, x, y, r):
        take(x, y, r)


MEADOW = _Meadow()
sc.grass_drifts(MEADOW, None, size=0.026, cap=520, seed=33, colours=('#7d9442', '#94a050', '#64883a'))
FL = ([], [], [])
for _ in range(9000):
    if sum(len(f) for f in FL) >= 420:
        break
    x, y = rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3)
    if perlin(np.array(x * 6.0), np.array(y * 6.0), 230) < 0.12 or not MEADOW.clear(x, y, 0.005):
        continue
    for j in range(rng.randint(2, 5)):
        fx, fy = x + rng.uniform(-0.02, 0.02), y + rng.uniform(-0.02, 0.02)
        FL[rng.randrange(3)].append(((fx, fy, G + hgt(fx, fy) + 0.004), rng.uniform(0.0035, 0.005), 0.8))
for k, (c, blobs) in enumerate(zip(('#f1d64a', '#f4f1e6', '#9a86c9'), FL)):
    if blobs:
        blob_cloud(f'aaFlowers{k}', material(f'aaFlower{k}', c, 0.6), blobs, subdivisions=1)

# ------------------------------------------------------------------ the plank footbridge over the river
K = Kit(PL)
bx, by = to_xy(*BRIDGE)
ku = RIVER[min(range(len(RIVER)), key=lambda k: math.hypot(RIVER[k][0] - BRIDGE[0], RIVER[k][1] - BRIDGE[1]))]
kk = RIVER.index(ku)
tu, tv = RIVER[kk + 1][0] - RIVER[kk - 1][0], RIVER[kk + 1][1] - RIVER[kk - 1][1]
ang_uv = math.atan2(tv, tu) + math.pi / 2                                  # across the stream
ax, ay = to_xy(math.cos(ang_uv), math.sin(ang_uv))
ANG = math.atan2(ay, ax)
SPAN, BW = 0.15, 0.028
zb = max(hgt(bx + ax * SPAN / 2, by + ay * SPAN / 2), hgt(bx - ax * SPAN / 2, by - ay * SPAN / 2)) + 0.004
BM = bmesh.new()


def plank_box(cx, cy, w, d, z0, z1, a):
    c, s_ = math.cos(a), math.sin(a)
    pts = [(cx + c * p - s_ * q, cy + s_ * p + c * q) for p, q in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    add_prism(BM, [BM.verts.new((x, y, G + z0)) for x, y in pts], [BM.verts.new((x, y, G + z1)) for x, y in pts])


for side in (-1, 1):                                                    # the two logs it rests on
    ox, oy = -math.sin(ANG) * side * BW * 0.38, math.cos(ANG) * side * BW * 0.38
    plank_box(bx + ox, by + oy, SPAN + 0.03, 0.006, zb - 0.007, zb - 0.001, ANG)
n_pl = 15
for k in range(n_pl):                                                  # the planks across, a hair apart
    t = -SPAN / 2 + SPAN * (k + 0.5) / n_pl
    plank_box(bx + ax * t, by + ay * t, SPAN / n_pl * 0.82, BW, zb - 0.001, zb + 0.0025, ANG)
for side in (-1, 1):                                                    # its handrails on posts
    ox, oy = -math.sin(ANG) * side * BW * 0.5, math.cos(ANG) * side * BW * 0.5
    for k in range(5):
        t = -SPAN / 2 + 0.01 + (SPAN - 0.02) * k / 4
        plank_box(bx + ax * t + ox, by + ay * t + oy, 0.0028, 0.0028, zb, zb + 0.026, ANG)
    plank_box(bx + ox, by + oy, SPAN - 0.012, 0.0028, zb + 0.023, zb + 0.027, ANG)
AV, AF = [], []
for end in (-1, 1):                                                     # stone abutments on the banks
    for j in range(3):
        o = (j - 1) * 0.011
        ex, ey = bx + ax * end * (SPAN / 2 - 0.004) - math.sin(ANG) * o, by + ay * end * (SPAN / 2 - 0.004) + math.cos(ANG) * o
        sc._block(AV, AF, ex, ey, hgt(ex, ey) - 0.006, 0.011, rng)
sc._mesh('aaAbutments', AV, AF, [M['aaGranite']], smooth=False)
finish('aaBridge', BM, material('aaPlank', '#7a5a3c', 0.85, vary='#6a4c32', vary_scale=200, bump=0.3, bump_scale=400), smooth_sides=False)


# ------------------------------------------------------------------ the yurt: felt walls, patterned band, roof straps, the crown's crossed bars
def ellipsoid(bm, centre, axes, along=None):
    """A smooth ellipsoid, its long axis laid along the vector `along` if given."""
    m = Matrix.Translation(centre)
    if along is not None:
        m = m @ Vector(along).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=m @ Matrix.Diagonal((*axes, 1.0)))


def flat_box(bm, centre, w, d, h, a, tilt=0.0):
    """A box w x d x h about `centre`, turned by a about z (and tilted by `tilt` about its own x)."""
    m = Matrix.Translation(centre) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
    bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal((w, d, h, 1.0)))


yx, yy = to_xy(*YURT)
YR, YW, YH, YC = 0.102, 0.056, 0.128, 0.024                              # radius, wall height, crown height, crown radius
yz = G + on_ground(yx, yy, YR) - 0.003
FELT = cavity(material('aaFelt', '#ede6d7', 0.95, vary='#e3dccb', vary_scale=60, bump=0.25, bump_scale=500), 0.012, 0.7)
ROOF = cavity(material('aaRoofFelt', '#e1d8c5', 0.95, vary='#d6ccb7', vary_scale=40, bump=0.25, bump_scale=500), 0.012, 0.7)
BAND = material('aaBand', '#33507d', 0.8, vary='#2c466f', vary_scale=80)
OCHRE = material('aaOchre', '#cf9f45', 0.6)
STRAP = material('aaStrap', '#5a4130', 0.9)
WOOD = cavity(material('aaYurtWood', '#8b5d34', 0.7, vary='#7a5030', vary_scale=200), 0.006, 0.6)
DOOR = cavity(material('aaDoor', '#a7743c', 0.65, vary='#96672f', vary_scale=150), 0.006, 0.55)
lathe('aaYurtWall', FELT, [(YR, -0.004), (YR * 1.012, YW * 0.5), (YR, YW)], (yx, yy, yz), segs=72, smooth=True)
annulus('aaYurtSkirt', STRAP, YR * 1.004 + 0.0018, YR * 0.97, yz, yz + 0.008, segs=72, center=(yx, yy))
annulus('aaYurtBand', BAND, YR * 1.006 + 0.002, YR * 0.97, yz + YW * 0.70, yz + YW * 0.86, segs=72, center=(yx, yy))
DOOR_A = math.atan2(*reversed(to_xy(-0.35, -1.0)))                    # the door faces down the valley, towards the camera
OB = bmesh.new()
for k in range(28):                                                     # the band's ochre motifs, set out round it
    a = DOOR_A + 2 * math.pi * (k + 0.5) / 28
    if abs((a - DOOR_A + math.pi) % (2 * math.pi) - math.pi) < 0.22:
        continue
    rr = YR * 1.006 + 0.0028
    flat_box(OB, (yx + rr * math.cos(a), yy + rr * math.sin(a), yz + YW * 0.78), 0.0016, 0.0075, 0.0075, a + math.pi / 2, math.pi / 4)
finish('aaYurtMotifs', OB, OCHRE, smooth_sides=False)
prof = []
for k in range(13):
    t = k / 12
    prof.append((YR * 1.04 + (YC - YR * 1.04) * t, YW - 0.003 + (YH - YW + 0.003) * (1 - (1 - t) ** 1.35)))
lathe('aaYurtRoof', ROOF, [(YR * 1.04, YW - 0.006)] + prof, (yx, yy, yz), segs=72, smooth=True)
for k in range(12):                                                     # the straps from the eaves up to the crown
    a = DOOR_A + 2 * math.pi * (k + 0.5) / 12
    pts = [(yx + (r + 0.0014) * math.cos(a), yy + (r + 0.0014) * math.sin(a), yz + z + 0.0012) for r, z in prof[:-1]]
    tube(f'aaYurtStrap{k}', STRAP, pts, 0.0011, 1)
for t_ in (0.18, 0.55):                                                 # and the bands tied round it
    j = int(t_ * 12)
    r, z = prof[j]
    pts = [(yx + (r + 0.0016) * math.cos(2 * math.pi * k / 72), yy + (r + 0.0016) * math.sin(2 * math.pi * k / 72), yz + z + 0.0012) for k in range(73)]
    tube(f'aaYurtTie{j}', STRAP, pts, 0.0014, 1)
annulus('aaYurtCrown', WOOD, YC + 0.0035, YC - 0.003, yz + YH - 0.003, yz + YH + 0.0045, segs=40, center=(yx, yy))
cylinder('aaYurtHole', material('aaSmokeHole', '#2b2621', 0.9), YC - 0.002, 0.001, (yx, yy, yz + YH - 0.004), segs=32)
for k in range(3):                                                     # the tunduk: three bars each way, arched
    for a in (0.0, math.pi / 2):
        o = (k - 1) * YC * 0.45
        ca, sa = math.cos(a + DOOR_A), math.sin(a + DOOR_A)
        half = math.sqrt(max(YC * YC - o * o, 0.0))
        pts = [(yx + ca * s_ - sa * o, yy + sa * s_ + ca * o, yz + YH + 0.003 + 0.006 * (1 - (s_ / half) ** 2) + (0.0012 if a else 0.0))
               for s_ in np.linspace(-half, half, 7)]
        tube(f'aaTunduk{k}{int(a)}', WOOD, pts, 0.0012, 1)
# the door: its frame standing out of the wall, two carved leaves, a lintel and a step
DB = bmesh.new()
DD = bmesh.new()
ca, sa = math.cos(DOOR_A), math.sin(DOOR_A)
DW, DH = 0.034, 0.047


def door_box(bm, lat, out, z, w, d, h):
    c = (yx + ca * (YR + out) - sa * lat, yy + sa * (YR + out) + ca * lat, yz + z)
    flat_box(bm, c, w, d, h, DOOR_A + math.pi / 2)


for s_ in (-1, 1):
    door_box(DB, s_ * (DW / 2 + 0.003), 0.0035, DH / 2 + 0.001, 0.006, 0.008, DH + 0.002)        # the posts
door_box(DB, 0.0, 0.0035, DH + 0.004, DW + 0.014, 0.009, 0.006)                                    # the lintel
door_box(DB, 0.0, 0.0045, 0.0015, DW + 0.012, 0.011, 0.003)                                        # the threshold
door_box(DB, 0.0, 0.010, -0.001, DW + 0.004, 0.012, 0.004)                                         # a flat stone step
for s_ in (-1, 1):
    door_box(DD, s_ * DW / 4, 0.0012, DH / 2 + 0.002, DW / 2 - 0.0012, 0.0024, DH - 0.002)         # the leaves
    for zz in (0.33, 0.72):
        door_box(DB, s_ * DW / 4, 0.0026, DH * zz, DW / 2 - 0.008, 0.0016, DH * 0.26)              # their carved panels
finish('aaDoorFrame', DB, WOOD, smooth_sides=False)
finish('aaDoorLeaves', DD, DOOR, smooth_sides=False)


# ------------------------------------------------------------------ horses grazing by the yurt
def horse(u, v, heading, coat, dark, grazing, name):
    hs = S * 1.5                                                        # tile units to the metre, drawn as large as the people
    x0, y0 = to_xy(u, v)
    z0 = G + on_ground(x0, y0, 0.03) - 0.002
    c, s_ = math.cos(heading), math.sin(heading)

    def P(a, b, h):
        return Vector((x0 + (a * c - b * s_) * hs, y0 + (a * s_ + b * c) * hs, z0 + h * hs))

    def D(a, b, h):
        return (a * c - b * s_, a * s_ + b * c, h)
    body, hair = bmesh.new(), bmesh.new()
    ellipsoid(body, P(0.0, 0.0, 1.32), (0.80 * hs, 0.31 * hs, 0.36 * hs), D(1.0, 0.0, 0.0))
    ellipsoid(body, P(-0.52, 0.0, 1.30), (0.30 * hs, 0.30 * hs, 0.34 * hs))                     # the quarters
    ellipsoid(body, P(0.52, 0.0, 1.34), (0.30 * hs, 0.28 * hs, 0.36 * hs))                      # the chest
    if grazing:
        n0, n1, hd = (0.70, 0.0, 1.35), (1.12, 0.0, 0.62), (1.22, 0.0, 0.28)
    else:
        n0, n1, hd = (0.70, 0.0, 1.45), (1.02, 0.0, 1.95), (1.25, 0.0, 1.80)
    mid = [(a + b) / 2 for a, b in zip(n0, n1)]
    nl = math.dist(n0, n1)
    ellipsoid(body, P(*mid), (0.17 * hs, 0.15 * hs, 0.5 * nl * hs * 1.15), D(*(b - a for a, b in zip(n0, n1))))
    hdir = (hd[0] - n1[0], 0.0, hd[2] - n1[2])
    ellipsoid(body, P((n1[0] + hd[0]) / 2, 0.0, (n1[2] + hd[2]) / 2), (0.12 * hs, 0.11 * hs, 0.33 * hs), D(*hdir))
    for side in (-1, 1):                                                # the ears
        ellipsoid(body, P(n1[0] - 0.02, side * 0.06, n1[2] + 0.12), (0.03 * hs, 0.03 * hs, 0.07 * hs), D(0.2, side * 0.3, 1.0))
    for a in (0.55, -0.52):
        for b in (-0.16, 0.16):                                         # the legs, each with its hoof
            ellipsoid(body, P(a, b, 0.55), (0.075 * hs, 0.075 * hs, 0.55 * hs))
            ellipsoid(hair, P(a, b, 0.05), (0.07 * hs, 0.07 * hs, 0.06 * hs))
    ellipsoid(hair, P(mid[0], 0.0, mid[2] + 0.12), (0.05 * hs, 0.05 * hs, 0.5 * nl * hs), D(*(b - a for a, b in zip(n0, n1))))   # the mane
    ellipsoid(hair, P(-0.92, 0.0, 1.0), (0.07 * hs, 0.07 * hs, 0.42 * hs), D(-0.25, 0.0, -1.0))   # the tail
    finish(name + 'Body', body, coat, smooth_all=True)
    finish(name + 'Hair', hair, dark, smooth_all=True)


MANE = material('aaMane', '#2b221c', 0.8)
horse(0.60, -0.58, math.radians(200), material('aaChestnut', '#7c4c2b', 0.7, vary='#6d4226', vary_scale=200), MANE, True, 'aaHorse1')
horse(0.30, -0.56, math.radians(35), material('aaBay', '#4f3424', 0.7, vary='#45301f', vary_scale=200), MANE, True, 'aaHorse2')
horse(0.57, -0.93, math.radians(150), material('aaGrey', '#d2cdc3', 0.7, vary='#c4beb3', vary_scale=200), material('aaGreyMane', '#8b867d', 0.8), False, 'aaHorse3')

# ------------------------------------------------------------------ hikers on the trail, at the glacier's snout, on the bridge and by the yurt
spots = []
for t_ in (0.12, 0.26, 0.29, 0.47, 0.62, 0.66, 0.84):
    k = int(t_ * (len(TRAIL) - 1))
    x, y = to_xy(*TRAIL[k])
    spots.append((x / S, y / S, hgt(x, y) / S))
for u, v in ((-0.16, 0.22), (-0.19, 0.25), (YURT[0] - 0.05, YURT[1] - 0.15)):
    x, y = to_xy(u, v)
    spots.append((x / S, y / S, hgt(x, y) / S))
spots.append((bx / S, by / S, (zb + 0.0025) / S))                       # one crossing the bridge
K.people(spots, PL.people_scale(exaggerate=1.5), seed=7342)
K.build({})
print('scene', round(time.time() - T0, 1))
render('ala-archa')

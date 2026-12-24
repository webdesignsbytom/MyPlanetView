# Trunk Bay on St John, US Virgin Islands, in the high-quality look (hq.py, parts.py, scenery.py's woods): the
# long crescent of white sand curving between two rocky headlands, sea grape sprawling along its back and
# coconut palms leaning out over it; behind it the green hills of the national park, three rounded shoulders
# with their woods in groups, thickest in the hollows, open grass, scrub and grey outcrops between, rising
# inside the rim and falling to it. Out in front the turquoise bay, pale over the sand
# and deepening seawards, dark with reef round the little rocky Trunk Cay, its scrub on top and the surf at
# its foot; the buoys marking its snorkel trail curving out from the beach round the cay, snorkellers
# along it, swimmers in the shallows, and visitors on the sand by their towels and umbrellas.
# The ground is one piece with the base (ground_tile); its sand, rock, wood floor and water are one paint
# laid by fields worked out once on a grid, so the waterline is crisp and never stepped; the sea lies level
# with the base's top and runs out over the edge matte, at the wood's height.
# Run: blender -b --factory-startup -P trunk-bay.py -- trunk-bay-1024.png 1024 trunk-bay.blend [samples]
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
rng = random.Random(5521)
CA, SA = math.cos(math.radians(32.0)), math.sin(math.radians(32.0))     # u across the camera's view, v away from it


def to_xy(u, v):
    return u * CA + v * SA, -u * SA + v * CA


def to_uv(x, y):
    return x * CA - y * SA, x * SA + y * CA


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
    out, amp, f, tot = 0.0, 1.0, 1.0, 0.0
    for i in range(octaves):
        out = out + amp * (1.0 - np.minimum(1.0, 1.5 * np.abs(perlin(x * f, y * f, seed + i)))) ** 2
        tot += amp
        amp, f = amp * 0.5, f * 2.07
    return out / tot


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def blur(F, cells, passes=3):
    """A box blur `cells` wide, run a few times (near enough a Gaussian)."""
    out = F.astype(np.float64)
    for _ in range(passes):
        for ax in (0, 1):
            c = np.cumsum(np.pad(out, [(cells + 1, cells) if a == ax else (0, 0) for a in (0, 1)], mode='edge'), axis=ax)
            hi = np.take(c, np.arange(2 * cells + 1, c.shape[ax]), axis=ax)
            lo = np.take(c, np.arange(0, c.shape[ax] - 2 * cells - 1), axis=ax)
            out = (hi - lo) / (2 * cells + 1)
    return out


# ------------------------------------------------------------------ the grid every field is worked out on
N = 1201
EXT = 1.5
DX = 2 * EXT / (N - 1)
_xs = np.linspace(-EXT, EXT, N)
X, Y = np.meshgrid(_xs, _xs, indexing='ij')
U, V = X * CA - Y * SA, X * SA + Y * CA
R = np.hypot(X, Y)


def ridges(lines, rounding, rough, seed):
    """Land raised along ridge lines [(u, v, crest)] with the faces falling from them at `slope`; crests
    rounded `rounding` wide; ribs and hollows down the faces."""
    best = np.full(U.shape, -1.0)
    for ri, (line, slope) in enumerate(lines):
        acc = 0.0
        for si, ((u0, v0, h0), (u1, v1, h1)) in enumerate(zip(line, line[1:])):
            du, dv = u1 - u0, v1 - v0
            Lg = math.hypot(du, dv)
            a0, acc = acc, acc + Lg
            al = ((U - u0) * du + (V - v0) * dv) / Lg                             # along the line, running on past its ends
            t = np.clip(al / Lg, 0.0, 1.0)
            d = np.hypot(U - u0 - t * du, V - v0 - t * dv)
            crest = h0 + (h1 - h0) * t
            m = 1.04 * crest + 0.05 - 0.3 * slope * d > best - 0.01            # only where this face may stand highest
            if not m.any():
                continue
            t, d, crest = t[m], d[m], crest[m]
            a = a0 + al[m]                                                      # so the ribs never ring a line's end
            sd = seed + 100 * ri + 10 * si
            crest = crest + 0.03 * crest * perlin(a * 6.0, np.full(a.shape, 0.4 + ri), sd + 1)
            p = np.where(d > rounding, d, d * d / (2 * rounding) + rounding / 2)
            rib = rough * (perlin(a * 12.0 + 1.5 * d, d * 5.0, sd + 3) + 0.4 * perlin(a * 30.0, d * 10.0, sd + 5))
            z = crest - slope * p * (1.3 - 0.6 * ss(0.0, 0.4, p)) * (1.0 - rib)
            sub = best[m]
            up = z > sub
            sub[up] = z[up]
            best[m] = sub
    return best


# ------------------------------------------------------------------ the coast: the beach's crescent, the headlands, the hills, the cay
def coast_v(u):
    """Where the waterline runs, as v for each u: the crescent of the beach, turning back past the headlands."""
    au = np.abs(u)
    return np.where(au < 1.0, -0.14 - 0.30 * au * au, -0.44 + 1.1 * (au - 1.0))


SAND_DEPTH = 0.36                                                                  # the beach's depth from the waterline to the sea grape
DL = (V - coast_v(U)) / np.sqrt(1.0 + (0.6 * np.minimum(np.abs(U), 1.0)) ** 2) + 0.006 * perlin(U * 30.0, V * 30.0, 11)   # how far inland
BEACH = (np.where(DL > 0.0, 0.021 * (1.0 - np.exp(-DL / 0.05)) + 0.012 * ss(0.15, 0.45, DL), -0.02)
         + 0.0025 * fbm(U * 9.0, V * 9.0, 2, 12) * ss(0.03, 0.08, DL))
# three hill shoulders: the left one, the high one in the middle and a lower one on the right, each with a spur running
# down towards the beach and hollows between them, rounded on top
HILLS = ridges([([(-1.04, 0.44, 0.26), (-0.66, 0.80, 0.44), (-0.28, 0.94, 0.30), (0.22, 1.00, 0.50), (0.72, 0.78, 0.40), (1.04, 0.44, 0.26)], 1.0),
                ([(-0.66, 0.80, 0.44), (-0.56, 0.50, 0.20)], 1.0), ([(0.22, 1.00, 0.50), (0.10, 0.62, 0.22)], 1.0),
                ([(0.72, 0.78, 0.40), (0.60, 0.50, 0.18)], 1.0)], 0.14, 0.14, 300)
HILLS = np.maximum(0.0, HILLS) * ss(0.42, 0.68, DL) * (1.0 - ss(1.12, 1.40, R))
HEADS = ridges([([(-0.96, 0.36, 0.30), (-1.06, -0.16, 0.18), (-0.96, -0.60, 0.065)], 1.05),
                ([(0.96, 0.34, 0.30), (1.07, -0.18, 0.17), (0.95, -0.59, 0.06)], 1.05)], 0.04, 0.16, 400)
HEADS = HEADS * (1.0 - ss(1.25, 1.44, R)) + 0.012 * (ridged(U * 14.0, V * 14.0, 4, 410) - 0.4) * ss(0.0, 0.03, HEADS)
# Trunk Cay: a rocky dome, highest in its middle, its faces ribbed and knobbly, spurs running down into the water
CAY_AT = (-0.28, -0.92)
CAY = ridges([([(-0.58, -0.91, 0.10), (-0.44, -0.95, 0.25), (-0.28, -0.93, 0.32), (-0.12, -0.87, 0.22), (0.02, -0.81, 0.06)], 1.8),
              ([(-0.44, -0.95, 0.25), (-0.48, -1.06, 0.10)], 1.9), ([(-0.28, -0.93, 0.32), (-0.24, -0.79, 0.12)], 1.9),
              ([(-0.20, -0.90, 0.28), (-0.16, -1.04, 0.10)], 1.9)], 0.05, 0.30, 500)
CAY = CAY + (0.03 * (ridged(U * 12.0, V * 12.0, 4, 510) - 0.4) + 0.012 * (ridged(U * 35.0, V * 35.0, 3, 520) - 0.4)
             + 0.02 * fbm(U * 6.0, V * 6.0, 2, 515)) * ss(0.0, 0.03, CAY)
H = np.maximum.reduce([BEACH + HILLS, HEADS, CAY])
# the North Shore Road winding along the hillside behind the bay, benched into the slope, with the overlook's pull-off
ROAD_PTS = [(-1.50, 0.12), (-1.10, 0.30), (-0.72, 0.44), (-0.36, 0.54), (0.0, 0.58), (0.34, 0.55), (0.70, 0.44), (1.06, 0.28), (1.50, 0.10)]
ROAD_LINE, _ = sc._resample(sc._spline(ROAD_PTS, 12), 0.008)
RDIST, RT_ = np.full(U.shape, 9.0), np.zeros(U.shape)
for i, ((u0, v0), (u1, v1)) in enumerate(zip(ROAD_LINE, ROAD_LINE[1:])):
    (x0, y0), (x1, y1) = to_xy(u0, v0), to_xy(u1, v1)
    i0, i1 = max(0, int((min(x0, x1) - 0.12 + EXT) / DX)), min(N, int((max(x0, x1) + 0.12 + EXT) / DX) + 2)
    j0, j1 = max(0, int((min(y0, y1) - 0.12 + EXT) / DX)), min(N, int((max(y0, y1) + 0.12 + EXT) / DX) + 2)
    if i0 >= i1 or j0 >= j1:
        continue
    Us, Vs = U[i0:i1, j0:j1], V[i0:i1, j0:j1]
    du, dv = u1 - u0, v1 - v0
    t = np.clip(((Us - u0) * du + (Vs - v0) * dv) / (du * du + dv * dv), 0.0, 1.0)
    d = np.hypot(Us - u0 - t * du, Vs - v0 - t * dv)
    Ds, Ts = RDIST[i0:i1, j0:j1], RT_[i0:i1, j0:j1]
    c = d < Ds
    Ds[c] = d[c]
    Ts[c] = (i + t[c]) / (len(ROAD_LINE) - 1)
_rz = []
for u, v in ROAD_LINE:                                                        # the road's level: the hillside's, smoothed along it
    x, y = to_xy(u, v)
    _rz.append(H[min(max(int(round((x + EXT) / DX)), 0), N - 1), min(max(int(round((y + EXT) / DX)), 0), N - 1)])
_rz = np.convolve(np.pad(_rz, 12, mode='edge'), np.ones(25) / 25.0, mode='valid')
ROADZ = np.interp(RT_, np.linspace(0.0, 1.0, len(_rz)), _rz)
OVERLOOK = (-0.36, 0.54)
RW = 0.018 + 0.016 * np.exp(-((U - OVERLOOK[0]) ** 2 + (V - OVERLOOK[1] + 0.02) ** 2) / 0.004)   # wider at the overlook
WROAD = ss(RW + 0.035, RW, RDIST) * (R < 1.47)
H = H * (1.0 - WROAD) + (ROADZ + 0.002) * WROAD
ROADP = ss(RW + 0.002, RW - 0.002, RDIST) * (H > 0.004)
H = np.where(H > 0.0, H, 0.0)
LAND = H > 0.0004
GY_, GX_ = np.gradient(H, DX)
SLOPE = np.hypot(GX_, GY_)
print('fields', round(time.time() - T0, 1))


def sample(F, x, y):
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


def field(F, x, y):
    return F[min(max(int(round((x + EXT) / DX)), 0), N - 1), min(max(int(round((y + EXT) / DX)), 0), N - 1)]


# ------------------------------------------------------------------ what lies where: the fields the ground's paint reads
LANDW = ss(0.0002, 0.0012, H)                                                      # 0 on the water, 1 on land
NEAR = blur(LAND.astype(np.float64), 28)                                            # how near the shore, out on the water
SHALLOW = np.clip(1.4 * blur(LAND.astype(np.float64), 70) + 0.55 * ss(-1.35, -0.55, V), 0.0, 1.0) * (1.0 - LANDW) + LANDW   # a sandy bay, deepening seawards
NEAR_ROCK = blur(((HEADS > 0.0004) | (CAY > 0.0004)).astype(np.float64), 22)
REEF = np.clip(ss(0.04, 0.3, NEAR_ROCK) * ss(-0.05, 0.25, fbm(U * 7.0, V * 7.0, 3, 600) + 0.3 * NEAR_ROCK), 0.0, 1.0) * (1.0 - LANDW)
SAND = ss(-0.05, 0.05, SAND_DEPTH + 0.02 * perlin(U * 8.0, V * 8.0, 610) - DL) * (np.abs(U) < 1.06) * (HEADS < 0.012) * (CAY < 0.0004)
ROCK = np.clip(np.maximum(ss(0.5, 0.9, SLOPE) * ss(0.0004, 0.004, HEADS) * (1.0 - ss(0.03, 0.06, HEADS)), ss(0.0004, 0.003, CAY) * (1.0 - ss(0.03, 0.05, CAY) * (1.0 - ss(1.4, 1.9, SLOPE))))
               * (1.0 - SAND), 0.0, 1.0)
ROCK = np.maximum(ROCK, ss(0.0004, 0.002, HEADS) * (1.0 - ss(0.015, 0.035, HEADS)) * (BEACH + HILLS < HEADS))   # the headlands' rocky feet
WET = ss(0.0, 0.006, DL) * (1.0 - ss(0.012, 0.026, DL)) * SAND
# where the woods stand: groups of every size, thickest in the hollows between the shoulders and thinning on their
# upper slopes to open grass and scrub
HOLLOW = blur(H, 20) - H
WM = fbm(U * 2.3, V * 2.3, 3, 700) + 0.02 + 10.0 * HOLLOW - 0.36 * ss(0.14, 0.38, HILLS) + 0.12 * ss(0.30, 0.42, DL) * (1.0 - ss(0.55, 0.75, DL))
WM = np.where((H > 0.003) & (SAND < 0.05) & (CAY < 0.0004), WM, -1.0)
# a few grey outcrops of rock on the open shoulders
OUT = np.zeros(U.shape)
OUTCROPS = []
for _ in range(4000):
    if len(OUTCROPS) >= 6:
        break
    x, y = rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3)
    f = (min(max(int(round((x + EXT) / DX)), 0), N - 1), min(max(int(round((y + EXT) / DX)), 0), N - 1))
    if math.hypot(x, y) > 1.25 or HILLS[f] < 0.10 or WM[f] > -0.06 or RDIST[f] < 0.08 or any(math.hypot(x - ox, y - oy) < 0.32 for ox, oy, _ in OUTCROPS):
        continue
    r = rng.uniform(0.045, 0.07)
    OUTCROPS.append((x, y, r))
    d = np.hypot(X - x, Y - y) / r + 0.35 * perlin(X * 30.0, Y * 30.0, 720 + len(OUTCROPS))
    OUT = np.maximum(OUT, ss(1.0, 0.75, d))
ROCK = np.maximum(ROCK, OUT)
WM = np.where(OUT > 0.05, -1.0, WM)
_hill = (H > 0.003) & (SAND < 0.05) & (CAY < 0.0004)
print('wooded share', round(float((WM > 0)[_hill].mean()), 2), 'outcrops', len(OUTCROPS))
FOREST = (1.0 - SAND) * ss(0.0004, 0.01, H) * (1.0 - ROCK)

# ------------------------------------------------------------------ the one paint: water, sand, rock and the woods' floor
def coast_material():
    mat = bpy.data.materials.new('tbCoast')
    mat.use_nodes = True
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')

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

    w_land = step(jitter(attr('land'), (noise(120.0), 0.08)), 0.46, 0.54)
    w_sand = step(jitter(attr('sand'), (noise(25.0), 0.3), (noise(90.0), 0.12)), 0.46, 0.54)
    w_rock = step(jitter(attr('rock'), (noise(30.0), 0.3), (noise(110.0), 0.15)), 0.46, 0.54)
    shade = mix(step(noise(6.0), 0.4, 0.65), '#4d7a35', '#5e8642')                 # the woods' floor
    grass = mix(step(noise(5.0), 0.35, 0.7), '#86a44f', '#9ab35d')                  # the open slopes' grass
    grass = mix(op('MULTIPLY', step(noise(28.0, 5.0), 0.55, 0.75), 0.6), grass, '#6f8f42')
    floor = mix(step(jitter(attr('wood'), (noise(40.0), 0.3)), 0.3, 0.6), grass, shade)
    sand = mix(step(noise(60.0, 6.0), 0.4, 0.7), '#f2ecdb', '#e7dec7')
    sand = mix(op('MULTIPLY', attr('wet'), 0.9), sand, '#d8c9a6')
    rock = mix(step(noise(9.0), 0.35, 0.65), '#757069', '#8a857d')
    rock = mix(op('MULTIPLY', step(noise(150.0, 6.0), 0.55, 0.7), 0.5), rock, '#57534e')
    land = mix(w_sand, floor, sand)
    land = mix(w_rock, land, rock)
    land = mix(step(attr('road'), 0.4, 0.6), land, mix(step(noise(80.0), 0.3, 0.7), '#6f6d68', '#7b7973'))
    sh = jitter(attr('shallow'), (noise(5.0), 0.25))
    water = mix(step(sh, 0.05, 0.5), '#1f8fbc', '#31bfc6')
    water = mix(step(sh, 0.5, 0.95), water, '#86e2d3')
    water = mix(op('MULTIPLY', step(jitter(attr('reef'), (noise(14.0, 5.0), 0.6)), 0.45, 0.6), 0.75), water, '#3b8582')
    water = mix(op('MULTIPLY', op('MULTIPLY', step(noise(3.0), 0.55, 0.75), 0.35), op('SUBTRACT', 1.0, attr('reef'))), water, '#9ce6d9')
    col = mix(w_land, water, land)
    l.new(col, bsdf.inputs['Base Color'])
    # matte over the base's rounded edge and down its side, as a glossy top always is (matte_twin)
    pos = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], pos.inputs[0])
    rad = op('SQRT', op('ADD', op('MULTIPLY', pos.outputs['X'], pos.outputs['X']), op('MULTIPLY', pos.outputs['Y'], pos.outputs['Y'])))
    edge = step(rad, PLINTH_R - 0.014, PLINTH_R - 0.008)
    wet_ = op('MULTIPLY', op('SUBTRACT', 1.0, w_land), op('SUBTRACT', 1.0, edge))
    l.new(op('MULTIPLY_ADD', wet_, -0.84, 0.92), bsdf.inputs['Roughness'])
    l.new(op('MULTIPLY', wet_, 0.6), bsdf.inputs['Coat Weight'])
    bt = n.new('ShaderNodeTexNoise')
    bt.inputs['Scale'].default_value = 300.0
    bt.inputs['Detail'].default_value = 8.0
    l.new(tc.outputs['Object'], bt.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value = 0.002
    l.new(op('MULTIPLY_ADD', w_rock, 0.5, op('MULTIPLY_ADD', w_land, 0.2, 0.04)), bump.inputs['Strength'])
    l.new(bt.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return cavity(mat, 0.025, 0.6)


def build_ground(woodf):
    M['tbCoast'] = coast_material()
    RINGS, SEGS = (420, 1300) if hq.SIZE >= 700 else (230, 720)               # a coarser ground for quick checks
    turf = ground_tile(hgt, [M['tbCoast']], lambda z, nz, x, y: 0, rings=RINGS, segs=SEGS)
    me = turf.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get('co', co)
    vx, vy = co[0::3], co[1::3]
    for name, F in (('land', LANDW), ('sand', SAND), ('rock', ROCK), ('wet', WET), ('shallow', SHALLOW), ('reef', REEF), ('road', ROADP),
                    ('wood', woodf)):
        at = me.attributes.new(name, 'FLOAT', 'POINT')
        at.data.foreach_set('value', sample_many(F.astype(np.float64), vx, vy).astype(np.float32))
    me.update()
    print('ground', round(time.time() - T0, 1))


TAKEN = {}


def free(x, y, r):
    cx, cy = int(math.floor(x / 0.08)), int(math.floor(y / 0.08))
    return not any(math.hypot(x - ox, y - oy) < (r + orr) for i in (-1, 0, 1) for j in (-1, 0, 1) for ox, oy, orr in TAKEN.get((cx + i, cy + j), ()))


def take(x, y, r):
    TAKEN.setdefault((int(math.floor(x / 0.08)), int(math.floor(y / 0.08))), []).append((x, y, r))


def on_ground(x, y, r=0.0):
    if r <= 0.0:
        return hgt(x, y)
    return min(hgt(x + r * i, y + r * j) for i, j in ((0, 0), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)))


# ------------------------------------------------------------------ the woods on the hills and headlands
class _Woodland:
    flat = False
    feats = []

    def z(self, x, y):
        return hgt(x, y)

    def ground(self, x, y, r=0.0):
        return on_ground(x, y, r)

    def slope(self, x, y, e=0.008):
        return min(field(SLOPE, x, y), 1.3)                         # the woods climb the steepest of these hills

    def clear(self, x, y, r=0.0, margin=0.03):
        return (math.hypot(x, y) + r < 1.46 - margin and field(SAND, x, y) < 0.05 and field(ROCK, x, y) < 0.2 and field(H, x, y) > 0.002
                and field(CAY, x, y) < 0.0004 and field(RDIST, x, y) > field(RW, x, y) + 0.006 + 0.5 * r and free(x, y, 0.5 * r))

    def occupy(self, x, y, r):
        pass                                                            # crowns crowd each other as wood() lets them


WOODS = _Woodland()

# ------------------------------------------------------------------ coconut palms leaning out over the sand
TRUNK = cavity(material('tbPalmTrunk', '#8c7b63', 0.85, vary='#7a6a55', vary_scale=300, bump=0.6, bump_scale=900), 0.004, 0.6)
FRONDS = [material('tbFrond0', '#5e9a3b', 0.75, vary='#6ba844', vary_scale=120, bump=0.3, bump_scale=600),
          material('tbFrond1', '#6aa443', 0.75, vary='#77b04b', vary_scale=120, bump=0.3, bump_scale=600)]
NUT = material('tbCoconut', '#6b5a2e', 0.7)
PTV, PTF = [], []
PFV, PFF = ([], []), ([], [])
NUTS = []


def palm(x, y, h, lean_a, lean, prng):
    """A coconut palm: its ringed trunk curving up from a lean, a crown of arching, drooping fronds cut
    into leaflets, coconuts under them."""
    z0 = on_ground(x, y, 0.006) - 0.004
    lx, ly = math.cos(lean_a), math.sin(lean_a)
    rings, sides = 26, 7
    base = len(PTV)
    for i in range(rings + 1):
        s = i / rings
        cx, cy = x + lx * lean * h * s ** 1.5, y + ly * lean * h * s ** 1.5
        cz = z0 + h * s
        r = 0.0062 * (1.0 - 0.32 * s) * (1.12 if i % 2 else 1.0) * (1.25 - 0.25 * min(1.0, s * 8.0))
        for k in range(sides):
            a = 2 * math.pi * k / sides
            PTV.append((cx + r * math.cos(a), cy + r * math.sin(a), G + cz))
    for i in range(rings):
        for k in range(sides):
            j = (k + 1) % sides
            PTF.append((base + i * sides + k, base + i * sides + j, base + (i + 1) * sides + j, base + (i + 1) * sides + k))
    top = (x + lx * lean * h, y + ly * lean * h, z0 + h)
    nf = prng.randint(11, 14)
    fi = prng.randrange(2)
    for k in range(nf):
        a = 2 * math.pi * k / nf + prng.uniform(-0.2, 0.2)
        rise = prng.uniform(-0.15, 0.55)                          # some fronds held up, most arching over and down
        L = h * prng.uniform(0.36, 0.48)
        da, db = math.cos(a), math.sin(a)
        segs = 14
        mids, lefts, rights = [], [], []
        for i in range(segs + 1):
            s = i / segs
            px = top[0] + da * L * s
            py = top[1] + db * L * s
            pz = top[2] + L * (rise * s - (0.55 + 0.5 * (1 - rise)) * s * s)
            w = 0.16 * L * math.sin(math.pi * min(1.0, s * 1.05)) ** 0.6 * (1.0 if i % 2 else 0.55)   # cut into leaflets
            fold = 0.45 * w
            mids.append((px, py, G + pz + 0.003 * math.sin(math.pi * s)))
            lefts.append((px - db * w, py + da * w, G + pz - fold))
            rights.append((px + db * w, py - da * w, G + pz - fold))
        V_, F_ = PFV[fi], PFF[fi]
        b0 = len(V_)
        V_ += mids + lefts + rights
        n1 = segs + 1
        for i in range(segs):
            F_.append((b0 + i, b0 + n1 + i, b0 + n1 + i + 1, b0 + i + 1))
            F_.append((b0 + i, b0 + i + 1, b0 + 2 * n1 + i + 1, b0 + 2 * n1 + i))
    for k in range(prng.randint(3, 5)):
        a = prng.uniform(0, 2 * math.pi)
        NUTS.append(((top[0] + 0.006 * math.cos(a), top[1] + 0.006 * math.sin(a), G + top[2] - 0.006), 0.0042, 0.95))


PALMS = []
for k in range(17):
    for _ in range(200):
        u = -0.94 + 1.88 * (k + rng.uniform(0.1, 0.9)) / 17
        dl = rng.uniform(SAND_DEPTH - 0.11, SAND_DEPTH - 0.01)
        v = float(coast_v(np.array(u))) + dl * math.sqrt(1.0 + (0.6 * min(abs(u), 1.0)) ** 2)
        x, y = to_xy(u, v)
        if field(SAND, x, y) > 0.3 and free(x, y, 0.03):
            h = rng.uniform(0.20, 0.27)
            sea_a = math.atan2(*reversed(to_xy(-0.6 * u, -1.0)))     # leaning out towards the water
            palm(x, y, h, sea_a + rng.uniform(-0.35, 0.35), rng.uniform(0.12, 0.3), rng)
            take(x, y, 0.03)
            PALMS.append((x, y))
            break
sc._mesh('tbPalmTrunks', PTV, PTF, [TRUNK], smooth=True)
for k in range(2):
    sc._mesh(f'tbFronds{k}', PFV[k], PFF[k], [FRONDS[k]], smooth=True)
blob_cloud('tbCoconuts', NUT, NUTS, subdivisions=1)
print('palms', len(PALMS), round(time.time() - T0, 1))

# ------------------------------------------------------------------ sea grape sprawling along the back of the beach
GRAPE = []
for _ in range(9000):
    if len(GRAPE) >= 820:
        break
    u = rng.uniform(-1.0, 1.0)
    dl = rng.uniform(SAND_DEPTH - 0.06, SAND_DEPTH + 0.10)
    if perlin(np.array(u * 5.0), np.array(dl * 5.0), 620) < -0.12:
        continue
    v = float(coast_v(np.array(u))) + dl * math.sqrt(1.0 + (0.6 * min(abs(u), 1.0)) ** 2)
    x, y = to_xy(u, v)
    r = rng.uniform(0.016, 0.03) * (0.7 if dl < SAND_DEPTH - 0.02 else 1.0)
    if math.hypot(x, y) + r > 1.42 or not free(x, y, 0.35 * r) or field(HEADS, x, y) > 0.03:
        continue
    GRAPE.append(((x, y, G + on_ground(x, y, 0.5 * r) + 0.55 * r), r, rng.uniform(0.55, 0.75)))
    take(x, y, 0.35 * r)
gmats = [material('tbGrape0', '#6c983b', 0.8, vary='#7aa446', vary_scale=60, bump=0.4, bump_scale=200),
         material('tbGrape1', '#86a948', 0.8, vary='#93b253', vary_scale=60, bump=0.4, bump_scale=200)]
for k in range(2):
    blob_cloud(f'tbSeaGrape{k}', gmats[k], GRAPE[k::2], subdivisions=2)

# ------------------------------------------------------------------ the woods: rounded crowns over the hills and headlands
CROWNS = sc.wood(WOODS, lambda x, y: field(WM, x, y), kind='broadleaf', size=0.068, density=1.3,
                 cap=900, seed=631, colours=('#3d7530', '#4d8538', '#2f6128'), gaps=0.06, edge=0.10)
CROWNS += sc.wood(WOODS, lambda x, y: field(WM, x, y) - 0.08, kind='broadleaf', size=0.055, density=1.0,
                  cap=170, seed=632, colours=('#6b9a3f', '#7aa648', '#5a8a36'), gaps=0.3, edge=0.10)   # paler crowns among them, gumbo limbo and genip
CROWNS += sc.wood(WOODS, lambda x, y: field(WM, x, y) - 0.1 if field(H, x, y) > 0.03 and perlin(np.array(x * 4.0), np.array(y * 4.0), 633) > 0.05 else -1.0,
                  kind='broadleaf', size=0.055, density=1.0, cap=90, seed=634, colours=('#94b04e', '#a3bb5a', '#88a646'), gaps=0.4, edge=0.15)   # yellow-green dry forest
print('woods', len(CROWNS), round(time.time() - T0, 1))
WOODF = np.zeros(U.shape)                                                       # the woods' shaded floor under the crowns
for x, y, r in CROWNS:
    rr = 1.15 * r
    i0, i1 = max(0, int((x - rr + EXT) / DX)), min(N, int((x + rr + EXT) / DX) + 2)
    j0, j1 = max(0, int((y - rr + EXT) / DX)), min(N, int((y + rr + EXT) / DX) + 2)
    WOODF[i0:i1, j0:j1] = np.maximum(WOODF[i0:i1, j0:j1], np.hypot(X[i0:i1, j0:j1] - x, Y[i0:i1, j0:j1] - y) < rr)
WOODF = blur(WOODF, 4)
build_ground(WOODF)

# ------------------------------------------------------------------ the open slopes: scrub in clumps over the grass, the grey outcrops
HSCRUB = []
for _ in range(20000):
    if len(HSCRUB) >= 900:
        break
    x, y = rng.uniform(-1.42, 1.42), rng.uniform(-1.42, 1.42)
    r = rng.uniform(0.008, 0.02)
    if (math.hypot(x, y) + r > 1.42 or field(H, x, y) < 0.006 or field(SAND, x, y) > 0.02 or field(CAY, x, y) > 0.0 or field(WOODF, x, y) > 0.15
            or field(ROCK, x, y) > 0.3 or field(RDIST, x, y) < field(RW, x, y) + 0.01 or perlin(np.array(x * 9.0), np.array(y * 9.0), 640) < 0.02):
        continue
    HSCRUB.append(((x, y, G + on_ground(x, y, 0.5 * r) + 0.3 * r), r, rng.uniform(0.5, 0.65)))
hsm = [material('tbHillScrub0', '#6f8f3f', 0.85, vary='#7c9a46', vary_scale=60, bump=0.4, bump_scale=200),
       material('tbHillScrub1', '#88a34b', 0.85, vary='#94ac55', vary_scale=60, bump=0.4, bump_scale=200)]
for k in range(2):
    blob_cloud(f'tbHillScrub{k}', hsm[k], HSCRUB[k::2], subdivisions=2)
OV, OF = [], []
for ox, oy, orad in OUTCROPS:
    for _ in range(rng.randint(6, 9)):                                     # blocks breaking out of the slope, their tops well clear of it
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(0.0, 0.7) * orad
        x, y = ox + d * math.cos(a), oy + d * math.sin(a)
        r = rng.uniform(0.028, 0.05) * (1.0 - 0.35 * d / orad)
        sc._block(OV, OF, x, y, hgt(x, y) - 0.2 * r, r, rng)
sc._mesh('tbOutcrops', OV, OF, [cavity(material('tbOutcrop', '#96918a', 0.85, vary='#7d7871', vary_scale=50, bump=0.5, bump_scale=300), 0.01, 0.55)], smooth=False)

# ------------------------------------------------------------------ Trunk Cay: its scrub, the surf at its foot
SCRUB = []
for _ in range(6000):
    if len(SCRUB) >= 520:
        break
    u, v = CAY_AT[0] + rng.uniform(-0.34, 0.34), CAY_AT[1] + rng.uniform(-0.2, 0.2)
    x, y = to_xy(u, v)
    if field(CAY, x, y) > 0.06 and field(ROCK, x, y) < 0.5 and perlin(np.array(x * 12.0), np.array(y * 12.0), 650) > -0.15:
        r = rng.uniform(0.010, 0.024)
        SCRUB.append(((x, y, G + hgt(x, y) + 0.35 * r), r, 0.7))
scm = [material('tbScrub', '#5f7d36', 0.85, vary='#73893f', vary_scale=60, bump=0.4, bump_scale=200),
       material('tbScrub1', '#738f3e', 0.85, vary='#829a48', vary_scale=60, bump=0.4, bump_scale=200)]
for k in range(2):
    blob_cloud(f'tbCayScrub{k}', scm[k], SCRUB[k::2], subdivisions=2)
SURF = []
for k in range(1300):
    x, y = rng.uniform(-1.45, 1.45), rng.uniform(-1.45, 1.45)
    h_ = field(H, x, y)
    if 0.0 < h_ or math.hypot(x, y) > 1.44:
        continue
    near = field(NEAR, x, y)
    if 0.42 < near < 0.62 and field(NEAR_ROCK, x, y) > 0.25:
        SURF.append(((x, y, G + 0.0006), rng.uniform(0.004, 0.009), 0.15))
blob_cloud('tbSurf', material('tbFoam', '#f4f8f7', 0.6), SURF, subdivisions=2)
# the waves breaking along the sand: a thin line of foam just off the waterline
SWASH = []
for k in range(900):
    u = rng.uniform(-1.0, 1.0)
    v = float(coast_v(np.array(u))) - rng.uniform(0.004, 0.016) * math.sqrt(1.0 + (0.6 * min(abs(u), 1.0)) ** 2)
    x, y = to_xy(u, v)
    if field(H, x, y) <= 0.0 and math.hypot(x, y) < 1.43 and field(CAY, x, y) <= 0.0 and perlin(np.array(u * 9.0), np.array(0.3), 640) > -0.2:
        SWASH.append(((x, y, G + 0.0005), rng.uniform(0.004, 0.008), 0.12))
blob_cloud('tbSwash', bpy.data.materials['tbFoam'], SWASH, subdivisions=2)
# boulders at the beach's ends, under the headlands
BV, BF = [], []
rocks = 0
for _ in range(600):
    if rocks >= 26:
        break
    u = rng.choice((-1, 1)) * rng.uniform(0.82, 1.02)
    v = float(coast_v(np.array(u))) + rng.uniform(-0.02, 0.1)
    x, y = to_xy(u, v)
    r = rng.uniform(0.012, 0.028)
    if free(x, y, r) and math.hypot(x, y) < 1.4:
        sc._block(BV, BF, x, y, max(0.0, on_ground(x, y, 0.5 * r)) - 0.3 * r, r, rng)
        take(x, y, r)
        rocks += 1
rocks = 0
for _ in range(4000):                                                    # boulders round the cay's foot and on its shoulders
    if rocks >= 30:
        break
    u, v = CAY_AT[0] + rng.uniform(-0.42, 0.42), CAY_AT[1] + rng.uniform(-0.24, 0.24)
    x, y = to_xy(u, v)
    c = field(CAY, x, y)
    r = rng.uniform(0.012, 0.03)
    if not (-0.02 < c < 0.012 or (0.03 < c < 0.2 and field(SLOPE, x, y) > 1.2)) or not free(x, y, 0.8 * r):
        continue
    if c <= 0.0 and field(NEAR, x, y) < 0.38:                                # in the water only right at its foot
        continue
    sc._block(BV, BF, x, y, max(0.0, hgt(x, y) if c > 0.03 else on_ground(x, y, 0.5 * r)) - 0.3 * r, r, rng)
    take(x, y, 0.8 * r)
    rocks += 1
sc._mesh('tbBoulders', BV, BF, [cavity(material('tbBoulder', '#7f7a73', 0.85, vary='#6e6a64', vary_scale=50, bump=0.5, bump_scale=300), 0.01, 0.55)], smooth=False)

# ------------------------------------------------------------------ the snorkel trail's buoys curving out round the cay
BUOYS, BUOYS2 = [], []
trail = sc._resample(sc._spline([(-0.66, -0.36), (-0.84, -0.62), (-0.90, -0.96), (-0.66, -1.22), (-0.30, -1.28), (0.04, -1.20), (0.20, -0.96), (0.18, -0.66),
                                  (0.10, -0.42)], 10), 0.06)[0]
for k, (u, v) in enumerate(trail):
    x, y = to_xy(u, v)
    if field(H, x, y) <= 0.0 and math.hypot(x, y) < 1.4:
        (BUOYS if k % 2 else BUOYS2).append(((x, y, G + 0.002), 0.0065, 0.8))
blob_cloud('tbBuoysWhite', material('tbBuoyWhite', '#f3f1ea', 0.4), BUOYS, subdivisions=2)
blob_cloud('tbBuoysYellow', material('tbBuoyYellow', '#f0b429', 0.4), BUOYS2, subdivisions=2)
sx, sy = to_xy(-0.68, -0.40)                                            # the trail's marker at its start
cylinder('tbMarkerFloat', bpy.data.materials['tbBuoyWhite'], 0.011, 0.012, (sx, sy, G - 0.004), segs=20)
cylinder('tbMarkerPole', material('tbPole', '#6d6a66', 0.5, metallic=0.5), 0.0016, 0.03, (sx, sy, G + 0.008), segs=8)
blob_cloud('tbMarkerTop', bpy.data.materials['tbBuoyYellow'], [((sx, sy, G + 0.04), 0.0045, 1.0)], subdivisions=2)


# ------------------------------------------------------------------ people: snorkellers on the trail, swimmers, visitors on the sand
def lying(name, x, y, z, a, shirt, scale, face_down=False):
    """A figure lying on its back (or front) along the angle a, as person() draws one standing."""
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Scale(scale, 4)
    cylinder(name + 'legs', M['denim' if not face_down else 'skin'], 0.0085, 0.032, (0, 0, -0.045), segs=10, r2=0.0095, matrix=m)
    cylinder(name + 'body', M[shirt], 0.011, 0.026, (0, 0, -0.013), segs=12, r2=0.009, matrix=m)
    cylinder(name + 'head', M['skin'], 0.0075, 0.012, (0, 0, 0.014), segs=12, r2=0.007, matrix=m)
    lathe(name + 'hair', M['hair'], [(0.0078, 0), (0.0068, 0.004), (0.0, 0.006)], (0, 0, 0), segs=12, matrix=m @ Matrix.Translation((0, 0, 0.024)))
    return m


PS = PL.people_scale(exaggerate=1.5)
SNORKEL = material('tbSnorkel', '#f2c232', 0.4)
MASK = material('tbMask', '#2c3e50', 0.3)
for k, (u, v) in enumerate(((-0.86, -0.80), (-0.60, -1.22), (-0.10, -1.22), (0.16, -0.82))):
    x, y = to_xy(u, v)
    a = rng.uniform(0, 2 * math.pi)
    m = lying(f'tbSnork{k}', x, y, G - 0.0055 * PS, a, rng.choice(('blue', 'green', 'yellow')), PS, face_down=True)
    hx, hy = x + math.cos(a) * 0.026 * PS, y + math.sin(a) * 0.026 * PS
    tube(f'tbSnorkTube{k}', SNORKEL, [(hx - math.sin(a) * 0.006 * PS, hy + math.cos(a) * 0.006 * PS, G + 0.002),
                                      (hx - math.sin(a) * 0.007 * PS, hy + math.cos(a) * 0.007 * PS, G + 0.016 * PS)], 0.0011, 1)
    blob_cloud(f'tbKick{k}', bpy.data.materials['tbFoam'], [((x - math.cos(a) * (0.05 + 0.01 * j) * PS, y - math.sin(a) * (0.05 + 0.01 * j) * PS, G + 0.0006),
                                                           0.006 - 0.0015 * j, 0.2) for j in range(3)], subdivisions=2)
spots = []
for u, dl in ((-0.55, -0.05), (-0.18, -0.06), (0.05, -0.04), (0.42, -0.07), (0.62, -0.03)):        # swimmers waist deep in the shallows
    v = float(coast_v(np.array(u))) + dl
    x, y = to_xy(u, v)
    spots.append((x / S, y / S, -0.030 / S))
for u, dl in ((-0.72, 0.05), (-0.40, 0.14), (-0.20, 0.04), (-0.02, 0.21), (0.16, 0.07), (0.36, 0.04), (0.50, 0.23), (0.72, 0.10),
              (-0.60, 0.23), (0.26, 0.15)):   # visitors on the sand
    v = float(coast_v(np.array(u))) + dl
    x, y = to_xy(u, v)
    spots.append((x / S, y / S, hgt(x, y) / S))
    take(x, y, 0.02)
K = Kit(PL)
K.people(spots, PS, seed=5521)
TOWELS = [material(f'tbTowel{k}', c, 0.9) for k, c in enumerate(('#f0c03c', '#3e78b8', '#f1efe8', '#4fa88f'))]
for k, (u, dl) in enumerate(((-0.50, 0.17), (-0.10, 0.12), (0.30, 0.20), (0.60, 0.16))):        # sunbathers on their towels
    v = float(coast_v(np.array(u))) + dl
    x, y = to_xy(u, v)
    a = math.atan2(*reversed(to_xy(-0.6 * u, -1.0))) + rng.uniform(-0.4, 0.4)
    z = G + on_ground(x, y, 0.03)
    box(f'tbTowel{k}', TOWELS[k], (x, y, z + 0.0006), (0.075 * PS, 0.032 * PS, 0.0012), rot_z=a, bevel=0.0)
    lying(f'tbSun{k}', x, y, z + 0.0012 + 0.0105 * PS, a, rng.choice(('red', 'white', 'blue', 'yellow')), PS)
    take(x, y, 0.04)
CANOPIES = [material('tbShade0', '#f2c94c', 0.7), material('tbShade1', '#3f80c0', 0.7)]
for k, (u, dl) in enumerate(((-0.42, 0.20), (0.38, 0.23))):           # two beach umbrellas by them
    v = float(coast_v(np.array(u))) + dl
    x, y = to_xy(u, v)
    z = G + hgt(x, y) - 0.004
    cylinder(f'tbUmbPole{k}', bpy.data.materials['tbPole'], 0.0013, 0.07, (x, y, z), segs=8)
    UR = 0.048
    prof_ = [(UR, 0.06), (UR * 0.55, 0.0705), (0.004, 0.078), (0.0, 0.0795)]
    lathe(f'tbUmb{k}', CANOPIES[k], prof_, (x, y, z), segs=8)
    for j in range(8):                                                 # its ribs under the canopy's seams
        a = 2 * math.pi * j / 8
        tube(f'tbRib{k}{j}', bpy.data.materials['tbPole'], [(x, y, z + 0.072), (x + UR * 0.98 * math.cos(a), y + UR * 0.98 * math.sin(a), z + 0.0592)], 0.0007, 1)
# ------------------------------------------------------------------ a sloop riding at anchor outside the swimming area
def sloop(u, v, heading, L):
    """A sailing sloop: a lofted hull with its sheer rising to the bow and a transom stern, a teak deck,
    the cabin with its windows, the mast with its boom, the mainsail furled on it and the stays."""
    cx, cy = to_xy(u, v)
    c, s_ = math.cos(heading), math.sin(heading)

    def P(a, b, z):
        return (cx + a * c - b * s_, cy + a * s_ + b * c, G + z)
    B, D = 0.17 * L, 0.11 * L
    st = 24

    def half_beam(t):
        """Half the hull's beam, t from the transom (0) to the bow (1): widest a little aft of the middle,
        the transom most of that, the bow drawn to a point."""
        if t < 0.5:
            return B * (0.74 + 0.26 * math.sin(0.5 * math.pi * t / 0.5))
        return B * math.cos(0.5 * math.pi * (t - 0.5) / 0.5) ** 0.75
    rings = []
    for i in range(st + 1):
        t = i / st                                                        # 0 the transom, 1 the bow
        a = -L / 2 + L * t
        b = half_beam(t)
        sheer = 0.030 * L + 0.035 * L * t ** 2.2
        keel = -D * (0.55 + 0.45 * math.sin(math.pi * min(1.0, t * 1.1))) * (1.0 - 0.6 * t ** 4)
        sec = [(b, sheer), (0.97 * b, 0.4 * sheer), (0.82 * b, 0.3 * keel), (0.5 * b, 0.8 * keel), (0.0, keel)]
        rings.append([P(a, side * w, z) for side in (-1, 1) for (w, z) in (sec if side == 1 else reversed(sec))])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(vs[0])
    for ra, rb in zip(vs, vs[1:]):
        for k in range(n - 1):
            bm.faces.new((ra[k], ra[k + 1], rb[k + 1], rb[k]))
    bm.faces.new(list(reversed(vs[0])))                                  # the transom
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    finish('tbHull', bm, material('tbHullWhite', '#f1f0ea', 0.35, coat=0.3), smooth_sides=False)
    deck = [P(-L / 2 + L * i / st, side * half_beam(i / st) * 0.93, 0.030 * L + 0.035 * L * (i / st) ** 2.2 - 0.0015)
            for side, order in ((1, range(st + 1)), (-1, range(st, -1, -1))) for i in order]
    bm = bmesh.new()
    top = [bm.verts.new((x, y, z + 0.0022)) for x, y, z in deck]
    low = [bm.verts.new((x, y, z - 0.002)) for x, y, z in deck]
    add_prism(bm, low, top)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    finish('tbDeck', bm, material('tbDeckPaint', '#e6e2d6', 0.7, vary='#dcd8cb', vary_scale=300), smooth_sides=False)
    cab = bmesh.new()
    zc = G + 0.030 * L + 0.035 * L * 0.25 ** 2.2
    for (a0, a1, w, h) in ((-0.22 * L, 0.12 * L, 0.11 * L, 0.05 * L), (-0.18 * L, 0.08 * L, 0.085 * L, 0.065 * L)):
        flat_c = P((a0 + a1) / 2, 0.0, 0.0)
        m = Matrix.Translation((flat_c[0], flat_c[1], zc + h / 2)) @ Matrix.Rotation(heading, 4, 'Z')
        bmesh.ops.create_cube(cab, size=1.0, matrix=m @ Matrix.Diagonal((a1 - a0, 2 * w, h, 1.0)))
    finish('tbCabin', cab, material('tbCabinWhite', '#f4f3ee', 0.45), smooth_sides=False)
    win = bmesh.new()
    for side in (-1, 1):
        for k in range(3):
            a = -0.15 * L + k * 0.07 * L
            m = Matrix.Translation(P(a, side * 0.0855 * L, 0.0)[:2] + (zc + 0.045 * L,)) @ Matrix.Rotation(heading, 4, 'Z')
            bmesh.ops.create_cube(win, size=1.0, matrix=m @ Matrix.Diagonal((0.045 * L, 0.004, 0.014 * L, 1.0)))
    finish('tbCabinWindows', win, material('tbBoatGlass', '#27323d', 0.2), smooth_sides=False)
    MET = material('tbAlloy', '#c9cdd1', 0.3, metallic=0.8)
    mx, my, _ = P(0.1 * L, 0.0, 0.0)
    cylinder('tbMast', MET, 0.0035, 1.05 * L, (mx, my, zc), segs=10, r2=0.0024)
    bx0, by0, _ = P(0.1 * L, 0.0, 0.0)
    bx1, by1, _ = P(-0.4 * L, 0.0, 0.0)
    tube('tbBoom', MET, [(bx0, by0, zc + 0.1 * L), (bx1, by1, zc + 0.11 * L)], 0.0018, 1)
    tube('tbSailCover', material('tbSailBag', '#2d5f8c', 0.8), [P(0.08 * L, 0.0, 0.0)[:2] + (zc + 0.115 * L,), P(-0.36 * L, 0.0, 0.0)[:2] + (zc + 0.123 * L,)],
         0.0042, 2)
    fx, fy, fz = P(0.5 * L, 0.0, 0.065 * L)
    WIRE = material('tbWire', '#9ea3a8', 0.4, metallic=0.6)
    tube('tbForestay', WIRE, [(fx, fy, fz), (mx, my, zc + 1.02 * L)], 0.0005, 1)
    sx_, sy_, sz_ = P(-0.5 * L, 0.0, 0.03 * L)
    tube('tbBackstay', WIRE, [(sx_, sy_, sz_ + 0.01), (mx, my, zc + 1.02 * L)], 0.0005, 1)
    rail = [P(-0.48 * L + 0.9 * L * i / 10, side * 0.15 * L * math.sin(math.pi * (0.15 + 0.8 * i / 10)), 0.0) for side in (1, -1) for i in range(11)]
    for k, (x, y, _) in enumerate(rail):                                # stanchions round the deck
        cylinder(f'tbStanchion{k}', MET, 0.0006, 0.022, (x, y, G + 0.030 * L + 0.035 * L * ((k % 11) / 11) ** 2.2), segs=6)


sloop(0.56, -0.86, math.atan2(*reversed(to_xy(0.4, 1.0))) + 0.5, 0.30)

# ------------------------------------------------------------------ the lifeguard's stand on the sand
LG = bmesh.new()
lu = 0.12
lv = float(coast_v(np.array(lu))) + 0.19
lx, ly = to_xy(lu, lv)
la = math.atan2(*reversed(to_xy(0.0, -1.0)))
lz = G + hgt(lx, ly) - 0.003


def lg_box(a, b, z0, z1, w, d):
    c, s_ = math.cos(la), math.sin(la)
    m = Matrix.Translation((lx + a * c - b * s_, ly + a * s_ + b * c, lz + (z0 + z1) / 2)) @ Matrix.Rotation(la, 4, 'Z')
    bmesh.ops.create_cube(LG, size=1.0, matrix=m @ Matrix.Diagonal((w, d, z1 - z0, 1.0)))


for a in (-0.014, 0.014):
    for b in (-0.014, 0.014):
        lg_box(a, b, 0.0, 0.05, 0.003, 0.003)                            # its four legs
lg_box(0.0, 0.0, 0.048, 0.052, 0.036, 0.036)                             # the platform
lg_box(-0.01, 0.0, 0.052, 0.062, 0.012, 0.026)                           # the seat
lg_box(-0.017, 0.0, 0.062, 0.082, 0.003, 0.026)                          # its back
for b in (-0.016, 0.016):
    lg_box(0.0, b, 0.052, 0.062, 0.032, 0.002)                           # the side rails
    lg_box(-0.016, b, 0.052, 0.098, 0.002, 0.002)                        # the roof's posts
lg_box(0.012, 0.0, 0.03, 0.033, 0.004, 0.02)                             # a rung of the ladder
lg_box(0.02, 0.0, 0.015, 0.018, 0.004, 0.02)
lg_box(-0.006, 0.0, 0.098, 0.102, 0.044, 0.044)                          # the sunshade roof
finish('tbLifeguard', LG, material('tbLifeguardWood', '#f1efe6', 0.6), smooth_sides=False)
K.people([(lx / S, ly / S, (lz - G + 0.052) / S)], PS, seed=77)            # the lifeguard on watch

K.build({})
print('scene', round(time.time() - T0, 1))
render('trunk-bay')

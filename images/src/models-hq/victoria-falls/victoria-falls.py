# Victoria Falls (Mosi-oa-Tunya) in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres (the
# drop drawn at about half its height, the falls' sections, the gorges and the bridge drawn nearer together to fit)
# and seen from the south, face-on to the falls: the Zambezi pouring over the long lip of dark layered basalt into
# the First Gorge in many separate curtains between the rock buttresses and islands on the brink (the Main Falls,
# Livingstone Island with the Devil's Pool, the Rainbow Falls, the Armchair Falls and the thin streams of the Eastern
# Cataract); the broad, matte river above with its rapids, rock ledges and wooded islands; the spray rising from the
# gorge as soft masses; the sheer basalt walls of the gorges, layered in flows with their ledges and plants; the
# outlet past Danger Point into the Boiling Pot and the Second Gorge; the Knife-Edge point and its footbridge; the
# steel arch of the Victoria Falls Bridge across the Second Gorge; the rainforest on the facing cliff with its trail
# and viewpoints; visitors. The ground is one piece with the base (ground_tile); the high ground steps down to the
# rim in broken basalt terraces under the forest, so no wall ends at the edge.
# Run: blender -b --factory-startup -P victoria-falls.py -- victoria-falls-1024.png 1024 victoria-falls.blend [samples]
import bisect, itertools, math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import hq
import scenery
import numpy as np
from mathutils import noise as mnoise
from mathutils.kdtree import KDTree

setup(base=False)
S = 0.0115                      # tile units to the metre
PL = Plan(S)
K = Kit(PL)
THETA = -40.0                   # the scene turned so the falls face the camera and the Second Gorge runs towards it
rng = random.Random(1855)
UID = itertools.count()
PLAT, W_L, BED = 48.0, 46.6, 45.2   # the high ground above the falls, the river there, its bed (metres above the turf)
PLAT_S = 36.0                   # the facing side, drawn lower so the falls show to their foot
RT = PLINTH_R / S
R1E = 128.0                      # where the land meets the rim


def nm(prefix):
    return f'{prefix}{next(UID)}'


def nz(x, y, z=0.0):
    return mnoise.noise(Vector((x, y, z)))


def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def nss(a, b, A):
    t = np.clip((A - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ materials
M_FLOOR = material('vfForestFloor', '#4b7632', 0.92, vary='#57833a', vary_scale=9, bump=0.2, bump_scale=220)
M_GRASS = material('vfBankGrass', '#64983e', 0.9, vary='#70a446', vary_scale=8, bump=0.15, bump_scale=300)
M_B1 = material('vfBasalt1', '#4a4541', 0.86, vary='#3f3b38', vary_scale=14, bump=0.55, bump_scale=140)
M_B2 = material('vfBasalt2', '#57504a', 0.86, vary='#4a443e', vary_scale=14, bump=0.55, bump_scale=140)
M_B3 = material('vfBasalt3', '#413d3b', 0.86, vary='#4b4642', vary_scale=14, bump=0.55, bump_scale=140)
M_WET = material('vfBasaltWet', '#3a3735', 0.55, vary='#43403c', vary_scale=18, bump=0.4, bump_scale=160)
M_SHORE = material('vfShoreRock', '#45413c', 0.7, vary='#3a3734', vary_scale=20, bump=0.5, bump_scale=160)
M_RIVER = material('vfZambezi', '#4d6f62', 0.68, vary='#5a7c6d', vary_scale=9, bump=0.06, bump_scale=70)
M_GWATER = material('vfGorgeWater', '#46655b', 0.68, vary='#6f8b83', vary_scale=22, bump=0.08, bump_scale=120)
M_FOAM = material('vfFoam', '#eef2ef', 0.85, vary='#dde6e2', vary_scale=60, bump=0.3, bump_scale=300)
M_TRAIL = material('vfTrail', '#b39a73', 0.92, vary='#a48b65', vary_scale=40, bump=0.25, bump_scale=300)
M_ROAD = material('vfRoad', '#6c6b67', 0.85, vary='#62615d', vary_scale=40, bump=0.1, bump_scale=300)
M_CONC = material('vfConcrete', '#bcb6a9', 0.78, vary='#aca699', vary_scale=30, bump=0.1, bump_scale=200)
M_STEEL = material('vfBridgeSteel', '#8d948e', 0.5, vary='#838a84', vary_scale=20, metallic=0.35)
M_RAIL = material('vfRailing', '#4b5853', 0.5, metallic=0.3)
M_SLEEPER = material('vfSleeper', '#6b5038', 0.85)
M_ABUT = ashlar('vfAbutment', '#a69882', '#7e7262', '#998b76', 1.2, 0.6, S)
M_PALM = material('vfPalm', '#4f8236', 0.8, vary='#3f6e2c', vary_scale=30, bump=0.3, bump_scale=200)
M_LEDGE = [material(f'vfLedgePlant{i}', c, 0.85, vary=v, vary_scale=40, bump=0.35, bump_scale=150)
           for i, (c, v) in enumerate((('#4c7a30', '#426d2a'), ('#5e8c37', '#527f31'), ('#3c6629', '#345a24')))]


def falls_material():
    """Falling water: white with blue-grey streaks running down it, the river's own colour where it slides over the lip."""
    mat = bpy.data.materials.new('vfFalls')
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.6
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 1.0, 0.07)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 170.0
    tex.inputs['Detail'].default_value = 6.0
    l.new(mp.outputs['Vector'], tex.inputs['Vector'])
    streak = n.new('ShaderNodeValToRGB')
    streak.color_ramp.elements[0].position = 0.38
    streak.color_ramp.elements[0].color = lin('#bccbc7')
    streak.color_ramp.elements[1].position = 0.64
    streak.color_ramp.elements[1].color = lin('#f6f9f8')
    l.new(tex.outputs['Fac'], streak.inputs['Fac'])
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs['Vector'])
    top = n.new('ShaderNodeMapRange')
    top.inputs['From Min'].default_value = G + (W_L - 2.4) * S
    top.inputs['From Max'].default_value = G + (W_L + 0.1) * S
    l.new(sep.outputs['Z'], top.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(top.outputs['Result'], mix.inputs[0])
    l.new(streak.outputs['Color'], mix.inputs[6])
    mix.inputs[7].default_value = lin('#7d9c90')
    l.new(mix.outputs[2], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.35
    bump.inputs['Distance'].default_value = 0.002
    l.new(tex.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def mist_material(name, density):
    """Spray as a soft volume: dense in a blob's middle and fading to nothing at its edge, broken into wisps by noise."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    for node in list(n):
        n.remove(node)
    out = n.new('ShaderNodeOutputMaterial')
    vol = n.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = lin('#f3f6f6')
    vol.inputs['Anisotropy'].default_value = 0.2
    tc = n.new('ShaderNodeTexCoord')
    ln = n.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    l.new(tc.outputs['Object'], ln.inputs[0])
    fall = n.new('ShaderNodeMapRange')
    fall.interpolation_type = 'SMOOTHSTEP'
    fall.inputs['From Min'].default_value = 1.0
    fall.inputs['From Max'].default_value = 0.0
    l.new(ln.outputs['Value'], fall.inputs['Value'])
    geo = n.new('ShaderNodeNewGeometry')
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 16.0
    tex.inputs['Detail'].default_value = 3.0
    l.new(geo.outputs['Position'], tex.inputs['Vector'])
    wisp = n.new('ShaderNodeMapRange')
    wisp.inputs['From Min'].default_value = 0.36
    wisp.inputs['From Max'].default_value = 0.64
    wisp.inputs['To Min'].default_value = 0.0
    l.new(tex.outputs['Fac'], wisp.inputs['Value'])
    mul = n.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    l.new(fall.outputs['Result'], mul.inputs[0])
    l.new(wisp.outputs['Result'], mul.inputs[1])
    dens = n.new('ShaderNodeMath')
    dens.operation = 'MULTIPLY'
    dens.inputs[1].default_value = density
    l.new(mul.outputs['Value'], dens.inputs[0])
    l.new(dens.outputs['Value'], vol.inputs['Density'])
    glow = n.new('ShaderNodeMath')                        # a little light of its own, as spray lit all round reads white
    glow.operation = 'MULTIPLY'
    glow.inputs[1].default_value = 0.045
    l.new(dens.outputs['Value'], glow.inputs[0])
    l.new(glow.outputs['Value'], vol.inputs['Emission Strength'])
    vol.inputs['Emission Color'].default_value = lin('#f3f6f6')
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


M_FALLS = falls_material()

# ------------------------------------------------------------------ the plan, in metres (x east, y north; the falls face south)
# the First Gorge, the Boiling Pot, the Second Gorge (running out past the rim) and the cleft round the Knife-Edge point,
# as one outline walked with the gorge on its right; it starts beyond the rim, so the walls' seam falls off the tile
OUTER = [(58.0, -140.0), (24.0, -140.0),
         (22.0, -124.0), (19.0, -112.0), (17.0, -100.0), (16.0, -90.0), (16.5, -80.0), (18.0, -72.0), (17.0, -64.0), (17.5, -55.0),
         (19.0, -47.0), (22.0, -41.5),
         (16.0, -39.0), (6.0, -39.5), (-6.0, -38.5), (-18.0, -39.5), (-30.0, -38.5), (-42.0, -39.5), (-54.0, -38.5), (-66.0, -37.5),
         (-76.0, -34.0), (-84.0, -27.0), (-89.0, -15.0), (-90.5, 0.0), (-90.0, 14.0), (-88.5, 25.0),
         (-86.0, 33.0), (-78.0, 36.0), (-66.0, 37.5), (-54.0, 37.0), (-42.0, 38.5), (-30.0, 37.5), (-18.0, 38.5), (-6.0, 37.5),
         (6.0, 38.0), (16.0, 37.0), (28.0, 38.0), (40.0, 36.5), (50.0, 37.0), (60.0, 36.0), (70.0, 34.0), (78.5, 30.0),
         (84.5, 22.0), (88.0, 10.0), (88.5, -4.0), (87.5, -18.0), (85.0, -30.0),
         (78.0, -37.0), (70.0, -38.5), (66.0, -40.0),
         (67.0, -47.0), (66.5, -55.0), (63.0, -63.0), (57.0, -69.0), (51.0, -73.5),
         (50.0, -80.0), (51.0, -90.0), (52.0, -100.0), (54.0, -112.0), (57.0, -124.0)]
POINT = [(58.5, -47.0), (57.5, -55.0), (54.0, -61.0), (48.0, -66.0), (42.5, -65.5), (41.0, -58.0), (41.0, -48.0), (42.0, -41.0),
         (50.0, -40.5), (57.5, -40.0)]
RIVER = [(-74.0, 20.0), (-75.0, 48.0), (-80.0, 60.0), (-74.0, 74.0), (-58.0, 84.0), (-30.0, 92.0), (0.0, 94.0), (30.0, 90.0),
         (54.0, 80.0), (70.0, 68.0), (78.0, 56.0), (77.0, 46.0), (76.0, 20.0)]
# open glades in the rainforest, each with a path in from the trail
CLEARINGS = [(-42.0, -80.0, 8.0), (-73.0, -72.0, 6.5), (-16.0, -97.0, 6.5)]
# the high ground kept level: the falls, the river above them, the rainforest and the bridge's ends; outside it the land falls to the rim
CORE = [(-97.0, -57.0), (-99.0, 0.0), (-97.0, 40.0), (-88.0, 66.0), (-72.0, 84.0), (-46.0, 98.0), (-16.0, 105.0), (16.0, 105.0),
        (46.0, 98.0), (72.0, 84.0), (88.0, 66.0), (97.0, 40.0), (97.0, -50.0), (76.0, -56.0), (73.0, -85.0), (-7.0, -85.0),
        (-9.0, -58.0), (-40.0, -57.0)]
ISLANDS = [(4.0, 50.0, 13.0, 17.0, -4.0),            # Livingstone Island on the brink
           (-46.0, 76.0, 7.0, 12.0, 15.0), (-12.0, 84.0, 6.0, 11.0, -10.0), (34.0, 72.0, 6.0, 11.0, 20.0), (58.0, 66.0, 5.0, 9.0, 10.0),
           (-62.0, 64.0, 4.5, 7.0, 5.0)]
LEDGES = [(-28.0, 54.0, 1.6, 4.5, 20.0, 0.6), (-52.0, 57.0, 1.8, 5.0, -15.0, 0.5), (24.0, 52.0, 1.5, 4.0, 10.0, 0.6),
          (46.0, 54.0, 1.6, 4.2, -10.0, 0.55), (68.0, 52.0, 1.4, 3.5, 25.0, 0.5), (-14.0, 66.0, 1.3, 3.2, 0.0, 0.5),
          (14.0, 70.0, 1.6, 4.0, 30.0, 0.5), (-36.0, 66.0, 1.4, 3.0, -20.0, 0.5), (40.0, 82.0, 1.5, 3.5, 0.0, 0.5),
          (-66.0, 50.0, 1.2, 3.0, 0.0, 0.5), (60.0, 46.0, 1.2, 2.6, 0.0, 0.5), (-4.0, 76.0, 1.2, 2.8, 15.0, 0.45),
          (-40.0, 47.0, 1.0, 2.4, 10.0, 0.4), (-58.0, 46.0, 1.0, 2.2, -5.0, 0.4), (32.0, 46.0, 1.0, 2.2, 5.0, 0.4)]
# the rock buttresses between the curtains on the lip
KNOBS = [(x, 44.0, w / 2, 8.0, 0.0, 1.4) for x, w in ((-50.0, 3.6), (-27.0, 4.2), (27.0, 2.6), (40.0, 4.6), (52.0, 3.6), (57.0, 1.6),
                                                         (60.2, 2.4), (65.6, 1.5), (68.4, 2.6), (74.6, 1.8))]


def chaikin(pts, it=3):
    for _ in range(it):
        out = []
        n = len(pts)
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
            out += [(0.75 * ax + 0.25 * bx, 0.75 * ay + 0.25 * by), (0.25 * ax + 0.75 * bx, 0.25 * ay + 0.75 * by)]
        pts = out
    return pts


def resample(pts, ds):
    """A closed outline as points `ds` apart along it."""
    n = len(pts)
    segs = [(pts[i], pts[(i + 1) % n]) for i in range(n)]
    lens = [math.dist(a, b) for a, b in segs]
    total = sum(lens)
    m = max(8, int(round(total / ds)))
    step = total / m
    out, acc, i = [], 0.0, 0
    for k in range(m):
        target = k * step
        while i < n - 1 and acc + lens[i] < target:
            acc += lens[i]
            i += 1
        (ax, ay), (bx, by) = segs[i]
        t = (target - acc) / lens[i] if lens[i] > 0 else 0.0
        out.append((ax + (bx - ax) * t, ay + (by - ay) * t))
    return out


# ------------------------------------------------------------------ the ground, worked out on a grid
GE, GN = 143.5, 700
gx = np.linspace(-GE, GE, GN).astype(np.float32)
GS = float(gx[1] - gx[0])
X, Y = np.meshgrid(gx, gx)


def sdf_poly(poly):
    """Signed distance to a closed outline over the grid (below 0 inside)."""
    P = np.array(list(poly) + [poly[0]], dtype=np.float32)
    d2 = np.full(X.shape, 1e12, dtype=np.float32)
    inside = np.zeros(X.shape, dtype=bool)
    for (ax, ay), (bx, by) in zip(P[:-1], P[1:]):
        ex, ey = bx - ax, by - ay
        wx, wy = X - ax, Y - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-9), 0.0, 1.0)
        dx, dy = wx - t * ex, wy - t * ey
        np.minimum(d2, dx * dx + dy * dy, out=d2)
        if ay != by:
            inside ^= ((ay > Y) != (by > Y)) & (X < ax + (Y - ay) * (bx - ax) / (by - ay))
    d = np.sqrt(d2)
    return np.where(inside, -d, d)


def sdf_ell(cx, cy, rx, ry, ang, wob=0.0, seed=0.0):
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    u = (X - cx) * c + (Y - cy) * s_
    v = -(X - cx) * s_ + (Y - cy) * c
    q = np.sqrt((u / rx) ** 2 + (v / ry) ** 2)
    th = np.arctan2(v / ry, u / rx)
    w = 1.0 + wob * (0.6 * np.sin(3 * th + seed) + 0.4 * np.sin(5 * th + 2.1 * seed))
    return (q - w) * min(rx, ry)


def waves(seed, n, wl0, wl1, amp):
    r_ = random.Random(seed)
    out = []
    for _ in range(n):
        wl, a = r_.uniform(wl0, wl1), r_.uniform(0, 2 * math.pi)
        k = 2 * math.pi / wl
        out.append((k * math.cos(a), k * math.sin(a), r_.uniform(0, 2 * math.pi), amp * r_.uniform(0.6, 1.0) / math.sqrt(n)))
    return out


HUM_W = waves(5, 14, 7.0, 26.0, 0.8)
HUM = sum(a * np.sin(X * kx + Y * ky + ph) for kx, ky, ph, a in HUM_W)
R_ = np.hypot(X, Y)
TH_ = np.arctan2(Y, X)
# the high ground falls away to the rim in a wooded slope, gentle in front where there is room, steeper at the sides
RW = R_ + 1.6 * np.sin(3 * TH_ + 1.0) + 1.0 * np.sin(7 * TH_ + 2.3) + 0.6 * np.sin(13 * TH_ + 0.4)
D_CORE = np.maximum(0.0, sdf_poly(resample(chaikin(CORE, 3), 1.5)))
D_RIM = np.maximum(0.0, R1E - RW)
TT = np.clip(D_CORE / (D_CORE + D_RIM + 1e-6), 0.0, 1.0)
ESC = 1.0 - (0.6 * nss(0.0, 1.0, TT) + 0.4 * TT)
BASE = PLAT_S + (PLAT - PLAT_S) * nss(-24.0, 20.0, Y)
U = (BASE + HUM) * ESC
MR = nss(3.0, -2.5, sdf_poly(resample(chaikin(RIVER, 3), 2.0)))
U = U * (1.0 - MR) + BED * MR
ROCKM = np.zeros_like(X)
for cx, cy, rx, ry, ang, h in LEDGES + KNOBS:
    m = nss(0.9, -0.5, sdf_ell(cx, cy, rx, ry, ang, 0.15, cx * 0.1))
    T_ = W_L + h + 0.25 * HUM
    U = np.where(T_ > U, U + (T_ - U) * m, U)
    ROCKM = np.maximum(ROCKM, m)
ISL = np.zeros_like(X)
for cx, cy, rx, ry, ang in ISLANDS:
    m = nss(2.8, -1.8, sdf_ell(cx, cy, rx, ry, ang, 0.1, cy * 0.07))
    U = U + (PLAT + 0.6 + 0.8 * HUM - U) * m
    ISL = np.maximum(ISL, m)
OUT_FINE = resample(chaikin(OUTER, 3), 0.6)
PT_FINE = resample(chaikin(POINT, 3), 0.6)
DG = np.maximum(sdf_poly(resample(chaikin(OUTER, 3), 1.8)), -sdf_poly(resample(chaikin(POINT, 3), 1.0)))
HM = U * nss(5.0, 7.5, DG)                      # the gorge cut: water at the turf's top, the ramp behind the walls hidden by them

FLOOR, GRASS, ROCK, SHORE, GWATER = range(5)
MAT = np.full(X.shape, FLOOR, dtype=np.int8)
MAT[Y > 25.0] = GRASS
MAT[(MR > 0.02) & (U < W_L + 0.8)] = SHORE
MAT[ROCKM > 0.4] = SHORE
MAT[(ESC < 0.98) & (DG > 7.6)] = FLOOR
for cx, cy, cr in CLEARINGS:
    MAT[np.hypot(X - cx, Y - cy) < cr + 1.5 * HUM] = GRASS
MAT[(DG < 7.6) & (R_ < RT - 6.0)] = ROCK
MAT[(DG < 0.0) | ((HM < 0.3) & (DG < 5.1))] = GWATER
GY_, GX_ = np.gradient(HM, GS)
SLP = np.hypot(GX_, GY_)
HML, UL, DGL, MRL, ISLL, MATL, ESCL, SLPL = (A.tolist() for A in (HM, U, DG, MR, ISL, MAT, ESC, SLP))


def bil(A, x, y):
    fx, fy = (x + GE) / GS, (y + GE) / GS
    i, j = min(GN - 2, max(0, int(fx))), min(GN - 2, max(0, int(fy)))
    tx, ty = min(1.0, max(0.0, fx - i)), min(1.0, max(0.0, fy - j))
    a, b = A[j], A[j + 1]
    return (a[i] * (1 - tx) + a[i + 1] * tx) * (1 - ty) + (b[i] * (1 - tx) + b[i + 1] * tx) * ty


def near(A, x, y):
    i = min(GN - 1, max(0, int(round((x + GE) / GS))))
    j = min(GN - 1, max(0, int(round((y + GE) / GS))))
    return A[j][i]


def gz(x, y):
    """The ground's height in metres at plan (x, y)."""
    return bil(HML, x, y)


# ------------------------------------------------------------------ paths and places to keep clear of trees
KEEP = [(cx, cy, cr + 1.0) for cx, cy, cr in CLEARINGS]   # (x, y, r) in metres
PATHS = []                      # (points, half width)


def path_tree():
    kd = KDTree(sum(len(p) for p, _ in PATHS) + 1)
    i = 0
    for pts, hw in PATHS:
        for x, y in pts:
            kd.insert((x, y, hw), i)
            i += 1
    kd.insert((9999.0, 9999.0, 0.0), i)
    kd.balance()
    return kd


def densify(pts, ds=0.7):
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.dist((ax, ay), (bx, by)) / ds))
        out += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
    out.append(pts[-1])
    # a gentle curve through the corners
    for _ in range(3):
        out = [out[0]] + [((a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4) for a, b, c in zip(out, out[1:], out[2:])] + [out[-1]]
    return out


# ------------------------------------------------------------------ the land
class Site:
    """The falls' ground: its paint by the grid, and where nothing may grow."""
    order = 0

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        m = near(MATL, x / S, y / S)
        if m == GWATER:
            return IDX[GWATER]
        if nzv < 0.62 and m in (FLOOR, GRASS) and (bil(ESCL, x / S, y / S) > 0.98 or nz(x / (16.0 * S), y / (16.0 * S), 7.7) < -0.32):
            return IDX[ROCK]
        return IDX[m]

    def clear(self, x, y, r):
        xm, ym, rm = x / S, y / S, r / S
        if bil(DGL, xm, ym) < 8.5 + 0.6 * rm:
            return False
        if bil(MRL, xm, ym) > 0.03 and bil(HML, xm, ym) < W_L + 0.7:
            return False
        if bil(ROCKM_L, xm, ym) > 0.2:
            return False
        if PKD is not None:
            (px, py, hw), _, d = PKD.find((xm, ym, 0.0))
            if math.hypot(xm - px, ym - py) < hw + 0.9 + 0.6 * rm:
                return False
        return not any(math.hypot(xm - cx, ym - cy) < cr + rm for cx, cy, cr in KEEP)

    def dress(self):
        pass


ROCKM_L = ROCKM.tolist()
PKD = None
land = Land(base=lambda x, y: bil(HML, x / S, y / S) * S)
IDX = {FLOOR: land.mat(M_FLOOR), GRASS: land.mat(M_GRASS), ROCK: land.mat(M_B2), SHORE: land.mat(M_SHORE), GWATER: land.mat(M_GWATER)}
land.add(Site())
land.build()


# ------------------------------------------------------------------ the gorge walls: basalt flows in layers
RF = random.Random(77)
FL, FZ = [], []
_z, _last = -3.0, -1.0
while _z < 64.0:
    jut = RF.choice([j for j in (0.0, 0.35, 0.7, 1.05) if abs(j - _last) > 0.3])
    FL.append((jut, RF.randrange(3), RF.uniform(0.55, 0.72), RF.uniform(1.4, 2.4)))
    FZ.append(_z)
    _last = jut
    _z += RF.uniform(3.8, 7.0)
FZ.append(_z)
NR = 110
DS = 0.6


def relief_at(s, z, ztop):
    """How far the wall's face stands back from its line at s along it, z up (metres): each flow of basalt its own
    step, its lower part in columns, its top weathered back; bays and buttresses along it; the brink rounding back."""
    dip = 0.7 * math.sin(s / 41.0 + 0.6) + 0.5 * nz(s / 23.0, 0.0, 1.7)
    zz = z - dip
    b = min(len(FL) - 1, max(0, bisect.bisect_right(FZ, zz) - 1))
    f = (zz - FZ[b]) / (FZ[b + 1] - FZ[b])
    jut, tone, ent, cw = FL[b]
    u = s / cw + 0.37 * b
    col = abs(2.0 * (u - math.floor(u + 0.5)))
    w = ss(ent - 0.05, ent + 0.05, f)
    r = jut + 0.32 * col * (1.0 - w) + (0.6 + 0.35 * nz(s / 3.1, zz / 2.2, b * 1.3)) * w
    r += 0.18 * nz(s / 2.0, zz / 1.6, 3.3)
    r += min(1.2, max(0.0, 0.6 + 0.55 * nz(s / 19.0, 0.0, 5.1) + 0.3 * nz(s / 7.0, 0.0, 6.2)))
    if z > ztop - 1.3:
        r += (z - (ztop - 1.3)) * 0.85
    return r, tone, b


def frames_of(pts):
    n = len(pts)
    out = []
    for k in range(n):
        (ax, ay), (bx, by) = pts[k - 1], pts[(k + 1) % n]
        tx, ty = bx - ax, by - ay
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        px, py = pts[k]
        if bil(DGL, px + nx * 0.9, py + ny * 0.9) > bil(DGL, px - nx * 0.9, py - ny * 0.9):
            nx, ny = -nx, -ny                                  # the normal points into the gorge
        out.append([px, py, nx, ny, 1.0])
    # where the line turns sharply round a point of rock, the face's relief is held back so it never folds
    ang = [math.atan2(out[k][3], out[k][2]) for k in range(n)]
    sc = []
    for k in range(n):
        da = abs((ang[(k + 1) % n] - ang[k - 1] + math.pi) % (2 * math.pi) - math.pi) / (2 * DS)
        sc.append(min(1.0, 0.2 / max(da, 1e-6)))
    for k in range(n):
        out[k][4] = min(sc[(k + j) % n] for j in range(-4, 5))
    return out


WALL_MATS = [M_B1, M_B2, M_B3, M_WET, M_FLOOR, M_GRASS, M_SHORE]


def build_walls(pts, name, closed_blend):
    fr = frames_of(pts)
    n = len(fr)
    total = n * DS
    cols = []
    V = []
    for k, (px, py, nx, ny, sc) in enumerate(fr):
        s = k * DS
        if math.hypot(px, py) > R1E - 0.5:
            cols.append(None)
            continue
        ub = bil(UL, px - nx * 8.5, py - ny * 8.5)
        chute = (W_L - 3.5 < ub < W_L + 0.15) and ny < -0.3 and py > 20.0
        ztop = W_L - 0.8 if chute else ub
        if ztop < 0.4:
            cols.append(None)
            continue
        ids, rows = [], []
        for j in range(NR + 1):
            z = -1.2 + (ztop + 1.2) * j / NR
            r, tone, b = relief_at(s, z, ztop)
            if closed_blend and s > total - 6.0:               # the loop's seam: the relief runs on into its start
                r = r + (relief_at(s - total, z, ztop)[0] - r) * ss(total - 6.0, total, s)
            r = max(0.0, r * sc)
            ids.append(len(V))
            V.append(((px - nx * r) * S, (py - ny * r) * S, G + z * S))
            rows.append((z, r, tone, b))
        rt = rows[-1][1]
        for d, dz in ((rt + 0.7, 0.22), (rt + 2.0, 0.26), (max(6.8, rt + 2.6), 0.08), (max(9.0, rt + 4.2), -0.75)):
            ids.append(len(V))
            V.append(((px - nx * d) * S, (py - ny * d) * S, G + (ztop + dz) * S))
        behind = near(MATL, px - nx * 10.0, py - ny * 10.0)
        knob = bil(ROCKM_L, px - nx * 8.5, py - ny * 8.5) > 0.3
        top = 6 if (chute or knob or behind == SHORE) else (5 if behind == GRASS else (4 if behind == FLOOR else 1))
        cols.append(dict(k=k, px=px, py=py, nx=nx, ny=ny, s=s, ztop=ztop, chute=chute, rt=rt, rows=rows, ids=ids, top=top,
                         edge=(px - nx * (rt + 0.4), py - ny * (rt + 0.4))))
    for k in range(n):
        c = cols[k]
        if c is not None:
            c['wet'] = any(cols[(k + j) % n] is not None and cols[(k + j) % n]['chute'] for j in range(-3, 4))
    F, MI = [], []
    for k in range(n):
        a, b_ = cols[k], cols[(k + 1) % n]
        if a is None or b_ is None:
            continue
        for j in range(NR + 4):
            F.append((a['ids'][j], b_['ids'][j], b_['ids'][j + 1], a['ids'][j + 1]))
            if j < NR:
                MI.append(3 if a['wet'] and a['rows'][j][0] < a['ztop'] + 0.5 else a['rows'][j][2])
            elif j < NR + 2:
                MI.append(6 if a['top'] == 6 else a['rows'][-1][2])
            else:
                MI.append(a['top'])
    scenery._mesh(name, V, F, WALL_MATS, MI, smooth=False)
    return cols


COLS_O = build_walls(OUT_FINE, 'vfWalls', False)
COLS_P = build_walls(PT_FINE, 'vfPointWalls', True)
print('walls', sum(c is not None for c in COLS_O), sum(c is not None for c in COLS_P), 'chutes', sum(1 for c in COLS_O if c and c['chute']))


def face_r(c, z):
    j = int(round((z + 1.2) / (c['ztop'] + 1.2) * NR))
    return c['rows'][min(NR, max(0, j))][1]


# ------------------------------------------------------------------ the curtains of falling water
def frame_at(cols, kf):
    k = int(math.floor(kf))
    t = kf - k
    a = cols[k] or cols[(k + 1) % len(cols)]
    b = cols[(k + 1) % len(cols)] or a
    px, py = a['px'] + (b['px'] - a['px']) * t, a['py'] + (b['py'] - a['py']) * t
    nx, ny = a['nx'] + (b['nx'] - a['nx']) * t, a['ny'] + (b['ny'] - a['ny']) * t
    L = math.hypot(nx, ny) or 1.0
    return px, py, nx / L, ny / L, a['rt'] + (b['rt'] - a['rt']) * t


def runs_of(cols):
    out, cur = [], []
    for c in cols:
        if c is not None and c['chute']:
            cur.append(c['k'])
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


RUNS = runs_of(COLS_O)
FV, FF = [], []
FROTH = []
TFALL = math.sqrt((W_L + 0.8) / 4.9)


def strand(k_lo, k_hi, kc, half, v, seed, front):
    rows = []
    c0 = COLS_O[int(round(kc))]
    rt = c0['rt']
    for d, z in ((9.2, W_L - 0.3), (7.8, W_L + 0.03), (6.4, W_L + 0.08), (5.0, W_L + 0.1), (3.6, W_L + 0.12)):
        if d > rt + 0.5:
            rows.append((d, z, 1.0, 0.0))
    nf = 44
    for i in range(nf + 1):
        tau = TFALL * i / nf
        z = W_L + 0.12 - 4.9 * tau * tau
        q = tau / TFALL
        d = rt + 0.1 - v * tau - 0.1 - (0.25 + 0.9 * q) * max(0.0, nz(kc * 0.31, i * 0.23, seed)) * q
        rows.append((d, z, 1.0 + 0.45 * q, q))
    base = len(FV)
    for d, z, spread, q in rows:
        for side in (-1.0, 0.0, 1.0):
            kk = kc + side * half * spread * (1.0 + 0.15 * nz(kc * 0.5 + side, z * 0.3, seed + 2.0))
            kk = min(k_hi + 0.35, max(k_lo - 0.35, kk))
            kk = min(len(COLS_O) - 1.001, max(0.0, kk))
            px, py, nx, ny, _ = frame_at(COLS_O, kk)
            dd = d - (0.35 + 0.3 * q if side == 0.0 else 0.0)
            if z < W_L - 0.2:
                cc = COLS_O[int(round(kk))]
                if cc is not None:
                    dd = min(dd, face_r(cc, z) - 0.5)
            FV.append(((px - nx * dd) * S, (py - ny * dd) * S, G + z * S))
            if front and side == 0.0 and 0.4 < q < 0.95 and rng.random() < 0.16:
                FROTH.append(((px - nx * (dd - 0.15), py - ny * (dd - 0.15), z), rng.uniform(0.55, 1.1), math.atan2(nx, -ny)))
    nrow = len(rows)
    for i in range(nrow - 1):
        for c in range(2):
            a = base + i * 3 + c
            FF.append((a, a + 1, a + 4, a + 3))


for run in RUNS:
    k_lo, k_hi = run[0], run[-1]
    width_m = (k_hi - k_lo + 1) * DS
    east = COLS_O[k_lo]['px'] > 53.0
    gaps = []                                             # narrow breaks where the curtain parts and the dark rock shows
    if width_m > 12.0 and not east:
        for _ in range(int(width_m / 15.0)):
            gaps.append((rng.uniform(k_lo + 4.0 / DS, k_hi - 4.0 / DS), rng.uniform(0.2, 0.55) / DS))
    for layer, (vlo, vhi) in enumerate(((1.6, 2.2), (2.4, 3.6))):
        spacing = (rng.uniform(1.2, 2.2) if east else 1.7) / DS
        if width_m < 2.4:
            strand(k_lo, k_hi, (k_lo + k_hi) / 2, max(0.9, (k_hi - k_lo) / 2 + 0.3), rng.uniform(vlo, vhi), rng.uniform(0, 50), layer == 1)
            continue
        kc = k_lo + rng.uniform(0.2, 0.6) * spacing
        while kc < k_hi:
            if not any(abs(kc - g) < w + 0.45 * spacing for g, w in gaps) and (layer == 0 or rng.random() < (0.35 if east else 0.65)):
                strand(k_lo, k_hi, kc, spacing * rng.uniform(0.55, 1.05), rng.uniform(vlo, vhi), rng.uniform(0, 50), layer == 1)
            kc += spacing * rng.uniform(0.7, 1.3)
scenery._mesh('vfFalls', FV, FF, [M_FALLS], smooth=True)
print('curtains', len(RUNS), 'runs', len(FF), 'faces', len(FROTH), 'froth')


# ------------------------------------------------------------------ helpers: ellipsoids (foam, rocks), beams
TPL = {}


def tpl(sub):
    if sub not in TPL:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
        TPL[sub] = ([tuple(v.co) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces])
        bm.free()
    return TPL[sub]


def ellipsoids(name, mat, specs, sub=2, smooth=True, jitter=0.0, seed=0):
    """Ellipsoids as one mesh: specs ((x, y, z), (rx, ry, rz), turn) in metres."""
    tv, tf = tpl(sub)
    r_ = random.Random(seed)
    V, F = [], []
    for (cx, cy, cz), (rx, ry, rz), a in specs:
        c, s_ = math.cos(a), math.sin(a)
        base = len(V)
        for vx, vy, vz in tv:
            k = 1.0 + r_.uniform(-jitter, jitter)
            ex, ey, ez = vx * rx * k, vy * ry * k, vz * rz * k
            V.append(((cx + ex * c - ey * s_) * S, (cy + ex * s_ + ey * c) * S, G + (cz + ez) * S))
        F += [[base + i for i in f] for f in tf]
    if V:
        return scenery._mesh(name, V, F, [mat], smooth=smooth)


def beam(bm, a, b, w, h=None):
    """A box of w x h metres between two points in metres."""
    h = w if h is None else h
    p0, p1 = PL.p(*a), PL.p(*b)
    d = p1 - p0
    L = d.length
    if L < 1e-7:
        return
    zx = d.normalized()
    up = Vector((0, 0, 1)) if abs(zx.z) < 0.95 else Vector((1, 0, 0))
    xx = up.cross(zx).normalized()
    yy = zx.cross(xx)
    m = Matrix((xx, yy, zx)).transposed().to_4x4()
    m.translation = (p0 + p1) / 2
    bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal((w * S, h * S, L, 1.0)))


ellipsoids('vfFroth', M_FOAM, [(c, (s_ * 1.0, s_ * 0.55, s_ * 2.2), a) for c, s_, a in FROTH], sub=2)


# ------------------------------------------------------------------ the river above: its water, rapids and rocks
LIP_PTS = [c for c in COLS_O if c is not None and c['ny'] < -0.3 and c['py'] > 15.0]
LIP_PTS.sort(key=lambda c: c['px'])
south = []
for c in LIP_PTS:
    q = (c['px'] - c['nx'] * 6.0, c['py'] - c['ny'] * 6.0)
    if not south or q[0] > south[-1][0] + 0.3:
        south.append(q)
RV, RFc = [], []
for i, (x, y) in enumerate(south):
    yn = math.sqrt(max(0.0, 104.0 ** 2 - x * x))
    RV += [(x * S, y * S, G + W_L * S), (x * S, yn * S, G + W_L * S)]
    if i:
        RFc.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
scenery._mesh('vfRiver', RV, RFc, [M_RIVER], smooth=False)


def on_river(x, y):
    return bil(HML, x, y) < W_L - 0.15 and bil(MRL, x, y) > 0.3 and bil(DGL, x, y) > 9.0


FOAM = []
for cx, cy, rx, ry, ang, h in LEDGES + [(i[0], i[1], i[2], i[3], i[4], 1.0) for i in ISLANDS[1:]]:
    for j in range(5):                                    # the white wake below each rock and island, and its pillow above
        side = (-1) ** j
        t = j // 2
        x = cx + side * (rx * 0.6 + 0.5 * t) + rng.uniform(-0.4, 0.4)
        y = cy - ry - 0.8 - 1.6 * t
        if on_river(x, y):
            FOAM.append(((x, y, W_L + 0.02), (rng.uniform(0.9, 1.8), rng.uniform(0.3, 0.55), rng.uniform(0.12, 0.2)), math.radians(90 + side * 25)))
    if on_river(cx, cy + ry + 1.0):
        FOAM.append(((cx, cy + ry + 1.0, W_L + 0.02), (rx * 1.1, 0.5, 0.14), 0.0))
for yr in (62.0, 79.0):                                    # broken standing waves in the channels between the islands
    x = -72.0
    while x < 76.0:
        x += rng.uniform(2.5, 6.0)
        y = yr + rng.uniform(-1.5, 1.5) + 2.0 * math.sin(x / 9.0)
        if on_river(x, y) and rng.random() < 0.3:
            FOAM.append(((x, y, W_L + 0.02), (rng.uniform(0.9, 2.0), rng.uniform(0.3, 0.5), rng.uniform(0.1, 0.18)), rng.uniform(-0.3, 0.3)))
ellipsoids('vfRapids', M_FOAM, FOAM, sub=2)
BOULDERS = []
for cx, cy, rx, ry, ang, h in LEDGES + KNOBS[:8]:
    for _ in range(3):
        x, y = cx + rng.uniform(-rx - 1.5, rx + 1.5), cy + rng.uniform(-ry - 1.0, ry + 1.0)
        if bil(HML, x, y) < W_L + 0.3 and bil(DGL, x, y) > 8.0:
            r = rng.uniform(0.5, 1.1)
            BOULDERS.append(((x, y, W_L + 0.1), (r, r * rng.uniform(0.7, 1.0), r * 0.6), rng.uniform(0, 3)))
ellipsoids('vfRiverRocks', M_SHORE, BOULDERS, sub=1, smooth=False, jitter=0.18, seed=4)
print('rapids', len(FOAM), 'rocks', len(BOULDERS))


# ------------------------------------------------------------------ the gorge's water: the Boiling Pot's whirl, the rapids of the Second Gorge
def in_gorge(x, y, margin=2.0):
    return bil(DGL, x, y) < -margin


GFOAM = []
for i in range(46):                                       # the Boiling Pot's whirlpool: broken arcs of white turning round it
    th = 0.42 * i + rng.uniform(-0.15, 0.15)
    r = 3.0 + 1.1 * th + rng.uniform(-1.0, 1.0)
    x, y = 30.0 + r * math.cos(th), -56.0 + r * math.sin(th) * 0.85
    if in_gorge(x, y, 1.8) and rng.random() < 0.7:
        GFOAM.append(((x, y, 0.03), (rng.uniform(1.2, 2.6), rng.uniform(0.35, 0.8), 0.14), th + math.pi / 2 + rng.uniform(-0.2, 0.2)))
y = -69.0
while y > -124.0:                                         # lines of broken white water down the Second Gorge
    xc = 33.5 + max(0.0, -y - 90.0) * 0.18
    for j in range(rng.randint(1, 2)):
        x = xc + rng.uniform(-8.0, 8.0)
        yy = y + rng.uniform(-1.0, 1.0)
        if in_gorge(x, yy, 2.2) and math.hypot(x, yy) < RT - 6.0:
            GFOAM.append(((x, yy, 0.03), (rng.uniform(1.4, 2.6), rng.uniform(0.4, 0.75), rng.uniform(0.12, 0.22)), rng.uniform(-0.25, 0.25)))
    y -= rng.uniform(7.0, 12.0)
for _ in range(150):                                      # churned water under the falls and out through the outlet
    x, y = rng.uniform(-86.0, 86.0), rng.uniform(-38.0, 34.0)
    if not in_gorge(x, y, 1.5):
        continue
    if y < 20.0 and not (5.0 < x < 45.0 and rng.random() < 0.5):
        continue
    GFOAM.append(((x, y, 0.03), (rng.uniform(1.2, 2.8), rng.uniform(0.5, 1.0), rng.uniform(0.15, 0.3)), rng.uniform(0, 3.1)))
ellipsoids('vfGorgeFoam', M_FOAM, GFOAM, sub=2)
TALUS = []
for cols in (COLS_O, COLS_P):
    for c in cols:
        if c is None or c['chute'] or rng.random() > 0.08 or c['py'] > 30.0:
            continue
        r = rng.uniform(0.8, 2.2)
        d = face_r(c, 0.5) - rng.uniform(0.6, 2.5)
        TALUS.append(((c['px'] - c['nx'] * d, c['py'] - c['ny'] * d, 0.1), (r, r * rng.uniform(0.7, 1.0), r * 0.7), rng.uniform(0, 3)))
ellipsoids('vfTalus', M_WET, TALUS, sub=1, smooth=False, jitter=0.2, seed=9)


# ------------------------------------------------------------------ plants on the walls' ledges and along the brink
LEDGE_BLOBS = [[], [], []]
for cols in (COLS_O, COLS_P):
    for c in cols:
        if c is None or c['wet']:
            continue
        rows = c['rows']
        for j in range(4, NR - 2):
            if rows[j][3] != rows[j - 1][3] and rows[j - 1][1] < rows[j][1] - 0.25 and rng.random() < 0.06:
                z, r = rows[j][0], rows[j][1]
                d = r - 0.3
                k = rng.randrange(3)
                for _ in range(rng.randint(2, 4)):
                    u = rng.uniform(-0.8, 0.8)
                    LEDGE_BLOBS[k].append((PL.p(c['px'] - c['nx'] * d - c['ny'] * u, c['py'] - c['ny'] * d + c['nx'] * u, z + 0.25),
                                           rng.uniform(0.45, 0.95) * S, rng.uniform(0.6, 0.85)))
        if c['top'] in (4, 5) and rng.random() < 0.16:
            k = rng.randrange(3)
            d = c['rt'] + rng.uniform(0.6, 1.6)
            LEDGE_BLOBS[k].append((PL.p(c['px'] - c['nx'] * d, c['py'] - c['ny'] * d, c['ztop'] + 0.55), rng.uniform(0.6, 1.2) * S, 0.7))
for k in range(3):
    blob_cloud(f'vfLedgePlants{k}', M_LEDGE[k], LEDGE_BLOBS[k], subdivisions=1)


# ------------------------------------------------------------------ the spray rising from the gorge
MISTS = []


def mist(c, rads, mat):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    me = bpy.data.meshes.new(nm('vfSprayMesh'))
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(nm('vfSpray'), me)
    hq.COL.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(*c)) @ Matrix.Diagonal((rads[0] * S, rads[1] * S, rads[2] * S, 1.0))
    MISTS.append(ob)


bpy.context.scene.cycles.volume_bounces = 1
MIST_FOOT = mist_material('vfSprayFoot', 60.0)
MIST_PLUME = mist_material('vfSprayPlume', 26.0)
for c in LIP_PTS[::14]:
    if any(COLS_O[(c['k'] + j) % len(COLS_O)] is not None and COLS_O[(c['k'] + j) % len(COLS_O)]['chute'] for j in range(-8, 9)):
        x, y = c['px'] + c['nx'] * 10.0, c['py'] + c['ny'] * 10.0
        mist((x + rng.uniform(-2, 2), y, rng.uniform(5.0, 8.0)), (rng.uniform(8.0, 10.0), rng.uniform(7.0, 9.0), rng.uniform(8.0, 10.0)), MIST_FOOT)
        mist((x + rng.uniform(-3, 3), y - 14.0, 3.0), (rng.uniform(9.0, 11.0), 8.0, 5.0), MIST_FOOT)
MIST_HIGH = mist_material('vfSprayHigh', 11.0)
for x0, lean, top in ((-44.0, -0.25, 1.0), (22.0, 0.2, 0.8), (-80.0, 0.1, 0.55)):   # the smoke that thunders: columns of spray rising out of the chasm
    for j in range(6):
        q = j / 5.0
        z = 8.0 + 52.0 * q * top
        c = (x0 + lean * z + rng.uniform(-2.0, 2.0), 4.0 + 30.0 * q * q, z)
        rads = (9.0 + 6.0 * q + rng.uniform(-1, 1), 8.0 + 5.0 * q, 9.0 + 4.0 * q)
        mist(c, rads, MIST_PLUME if q < 0.5 else MIST_HIGH)
mist((30.0, -54.0, 4.0), (10.0, 9.0, 6.0), MIST_PLUME)


# ------------------------------------------------------------------ the rainforest's trail and its viewpoints
def wall_col_near(cols, x, y, want_ny=None):
    best, bd = None, 1e9
    for c in cols:
        if c is None or c['chute']:
            continue
        if want_ny is not None and (c['nx'] * want_ny[0] + c['ny'] * want_ny[1]) < 0.5:
            continue
        d = math.hypot(c['px'] - x, c['py'] - y)
        if d < bd:
            best, bd = c, d
    return best


VIEWS = []


def viewpoint(c, r=3.0):
    """A viewing platform at the brink: a slab of concrete reaching out a little over the edge, railed round its front."""
    ex, ey = c['edge']
    nx, ny = c['nx'], c['ny']
    tx, ty = -ny, nx
    cx, cy = ex - nx * 1.1, ey - ny * 1.1
    top = max(c['ztop'], gz(cx - nx * 3.0, cy - ny * 3.0)) + 0.5
    arc = [(cx + r * (math.cos(a) * tx + math.sin(a) * nx), cy + r * (math.cos(a) * ty + math.sin(a) * ny)) for a in [math.pi * i / 12 for i in range(13)]]
    poly = arc + [(cx - tx * r - nx * 3.0, cy - ty * r - ny * 3.0), (cx + tx * r - nx * 3.0, cy + ty * r - ny * 3.0)]
    K.solid('deck', poly, top - 1.4, top)
    rb = K.bm('rail')
    posts = [(cx + (r - 0.2) * (math.cos(a) * tx + math.sin(a) * nx), cy + (r - 0.2) * (math.cos(a) * ty + math.sin(a) * ny)) for a in [math.pi * i / 9 for i in range(10)]]
    for x, y in posts:
        beam(rb, (x, y, top), (x, y, top + 1.05), 0.12)
    for a, b in zip(posts, posts[1:]):
        for h in (0.55, 1.0):
            beam(rb, (a[0], a[1], top + h), (b[0], b[1], top + h), 0.07)
    VIEWS.append((cx, cy, top, nx, ny))
    KEEP.append((cx - nx * 1.0, cy - ny * 1.0, 4.5))
    return (cx - nx * 3.0, cy - ny * 3.0)


def ribbon(name, mat, pts, w, zf, lift=0.1, skirt=0.45, follow=False):
    """A path or road laid on the ground in real depth: its surface a hair above the ground, its sides down into it."""
    V, F = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        L = math.hypot(bx - ax, by - ay) or 1.0
        px, py = -(by - ay) / L * w / 2, (bx - ax) / L * w / 2
        z = max(zf(x, y), zf(x + px, y + py), zf(x - px, y - py)) + lift
        for sx, sz in ((1, -skirt), (1, 0.0), (-1, 0.0), (-1, -skirt)):
            zs = zf(x + sx * px, y + sx * py) + lift if follow else z      # a road down a slope lies on it, side to side too
            V.append(((x + sx * px) * S, (y + sx * py) * S, G + (zs + sz) * S))
    for i in range(n - 1):
        a, b = 4 * i, 4 * i + 4
        F += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3)]
    F += [(0, 1, 2, 3), (4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4)]
    return scenery._mesh(name, V, F, [mat], smooth=False)


TRAIL = [(-84.0, -47.0)] + [(x, -49.5 + 1.2 * math.sin(x / 11.0)) for x in range(-78, 16, 6)] + [(18.5, -47.5)]
spur_ends = []
for xt in (-74.0, -52.0, -30.0, -8.0, 9.0):
    c = wall_col_near(COLS_O, xt, -39.0, (0.0, 1.0))
    spur_ends.append((xt, viewpoint(c)))
dp = wall_col_near(COLS_O, 21.5, -42.5, (0.6, 0.8))       # Danger Point, looking over the outlet into the Boiling Pot
dp_back = viewpoint(dp, 2.6)
PATHS.append((densify(TRAIL), 1.1))
for xt, (bx, by) in spur_ends:
    ty_ = -49.5 + 1.2 * math.sin(xt / 11.0)
    PATHS.append((densify([(xt, ty_), (bx, by)], 0.5), 0.9))
PATHS.append((densify([(18.5, -47.5), dp_back]), 0.9))
PATHS.append((densify([(18.5, -47.5), (13.0, -58.0), (8.0, -68.0), (4.0, -74.0)]), 1.1))    # down to the bridge's road
PATHS.append((densify([(-40.0, -50.5), (-43.5, -61.0), (-41.0, -72.5)]), 0.9))
PATHS.append((densify([(-66.0, -50.0), (-70.0, -59.0), (-72.5, -66.0)]), 0.9))
PATHS.append((densify([(-36.0, -85.0), (-27.0, -90.0), (-20.0, -93.5)]), 0.8))
for i, (pts, hw) in enumerate(PATHS):
    ribbon(f'vfTrail{i}', M_TRAIL, pts, hw * 2.0, gz)


# ------------------------------------------------------------------ the Victoria Falls Bridge across the Second Gorge
YB = -76.0
XA, XB = 17.9, 49.6                          # the arch's springings on the gorge's walls
ZS, ZC, ZT = 12.0, 30.0, 34.2                # the springing, the lower chord's crown, the top chord
DECK0, DECK1 = 2.0, 66.0
L_A = XB - XA


def zbot(x):
    t = (x - (XA + XB) / 2) / (L_A / 2)
    return ZS + (ZC - ZS) * (1.0 - t * t)


st = K.bm('steel')
NP = 12
PX = [XA + L_A * i / NP for i in range(NP + 1)]
for sy in (-4.2, 4.2):
    y = YB + sy
    for i in range(NP):
        beam(st, (PX[i], y, zbot(PX[i])), (PX[i + 1], y, zbot(PX[i + 1])), 1.0, 1.1)
    beam(st, (XA - 0.5, y, ZT), (XB + 0.5, y, ZT), 0.8, 0.9)
    for i in range(NP + 1):
        beam(st, (PX[i], y, zbot(PX[i])), (PX[i], y, ZT), 0.8 if i in (0, NP) else 0.45)
    for i in range(NP):
        a, b = (PX[i], y, ZT), (PX[i + 1], y, zbot(PX[i + 1]))
        if i >= NP // 2:
            a, b = (PX[i], y, zbot(PX[i])), (PX[i + 1], y, ZT)
        beam(st, a, b, 0.32)
for i in range(NP + 1):                                  # the bracing between the two arch ribs
    beam(st, (PX[i], YB - 4.2, ZT - 0.2), (PX[i], YB + 4.2, ZT - 0.2), 0.35)
    beam(st, (PX[i], YB - 4.2, zbot(PX[i]) + 0.2), (PX[i], YB + 4.2, zbot(PX[i]) + 0.2), 0.4)
for i in range(NP):
    for s1 in (-1, 1):
        beam(st, (PX[i], YB - 4.2 * s1, zbot(PX[i]) + 0.25), (PX[i + 1], YB + 4.2 * s1, zbot(PX[i + 1]) + 0.25), 0.22)
        beam(st, (PX[i], YB - 4.2 * s1, ZT - 0.3), (PX[i + 1], YB + 4.2 * s1, ZT - 0.3), 0.18)
for sy in (-4.6, 4.6):                                   # the deck's plate girders
    beam(st, (DECK0, YB + sy, 35.1), (DECK1, YB + sy, 35.1), 0.45, 1.6)
K.box('deck', DECK0, YB - 5.4, DECK1, YB + 5.4, 35.9, 36.3)
rb = K.bm('rail')
for sy in (-5.2, 5.2):
    x = DECK0 + 0.5
    while x < DECK1:
        beam(rb, (x, YB + sy, 36.3), (x, YB + sy, 37.4), 0.12)
        x += 2.0
    for h in (36.85, 37.35):
        beam(rb, (DECK0 + 0.5, YB + sy, h), (DECK1 - 0.5, YB + sy, h), 0.08)
for sy in (-0.75, 0.75):
    K.box('track', DECK0 + 0.3, YB + sy - 0.07, DECK1 - 0.3, YB + sy + 0.07, 36.42, 36.6)
x = DECK0 + 0.6
while x < DECK1 - 0.5:
    K.box('sleeper', x - 0.14, YB - 1.3, x + 0.14, YB + 1.3, 36.3, 36.42)
    x += 1.0
for x0, x1 in ((XA - 9.0, XA + 0.3), (XB - 0.3, XB + 9.0)):            # the springings' bearings, set into the rock
    K.box('deck', x0, YB - 6.0, x1, YB + 6.0, ZS - 2.6, ZS + 0.2)
for x0, x1 in ((DECK0 + 3.0, XA - 0.2), (XB + 0.2, DECK1 - 3.0)):      # the abutments at the brink
    K.box('abut', x0, YB - 6.2, x1, YB + 6.2, 28.0, 35.95)
KEEP += [((DECK0 + XA) / 2, YB, 10.0), ((DECK1 + XB) / 2, YB, 10.0)]
ROADS = [densify([(DECK0 + 0.5, YB), (-6.0, -79.0), (-15.0, -86.0), (-22.0, -94.0), (-30.0, -102.0), (-38.0, -109.5), (-46.5, -116.5)]),
         densify([(DECK1 - 0.5, YB), (72.0, -72.0), (80.0, -69.5), (90.0, -71.0), (98.0, -75.0), (102.5, -77.0)])]
for i, pts in enumerate(ROADS):                  # out over the edge of the high ground and down the slope to the rim
    ribbon(f'vfRoad{i}', M_ROAD, pts, 7.0, lambda x, y: max(gz(x, y), 36.2 - 0.8 * min(math.hypot(x - DECK0, y - YB), math.hypot(x - DECK1, y - YB))),
           lift=0.12, skirt=1.0, follow=True)
    PATHS.append((pts, 3.5))


# ------------------------------------------------------------------ the Knife-Edge: its footbridge over the cleft, the walkway on the point
YK = -47.0
cw_ = [c for c in COLS_P if c is not None and abs(c['py'] - YK) < 2.0 and c['nx'] > 0.6]
ce_ = [c for c in COLS_O if c is not None and abs(c['py'] - YK) < 2.0 and c['nx'] < -0.6 and c['px'] > 60.0]
KX0 = min(c['edge'][0] for c in cw_) - 1.8 if cw_ else 75.5
KX1 = max(c['edge'][0] for c in ce_) + 1.8 if ce_ else 92.5
KZ = PLAT_S + 0.6
K.box('deck', KX0, YK - 1.4, KX1, YK + 1.4, KZ - 0.3, KZ)
for sy in (-1.15, 1.15):
    beam(st, (KX0 + 0.4, YK + sy, KZ - 0.7), (KX1 - 0.4, YK + sy, KZ - 0.7), 0.3, 0.8)
for sy in (-1.3, 1.3):
    x = KX0 + 0.3
    while x < KX1:
        beam(rb, (x, YK + sy, KZ), (x, YK + sy, KZ + 1.1), 0.1)
        x += 1.2
    for h in (0.5, 1.05):
        beam(rb, (KX0 + 0.3, YK + sy, KZ + h), (KX1 - 0.3, YK + sy, KZ + h), 0.07)
for x0, x1 in ((KX0 - 1.2, KX0 + 2.0), (KX1 - 2.0, KX1 + 1.2)):
    K.box('deck', x0, YK - 1.9, x1, YK + 1.9, KZ - 2.2, KZ - 0.25)
tip = wall_col_near(COLS_P, 41.5, -44.0, (-0.8, 0.3))
tip_back = viewpoint(tip, 2.6)
north_vp = wall_col_near(COLS_P, 50.0, -41.0, (0.0, 1.0))
nvp_back = viewpoint(north_vp, 2.4)
WALK = densify([(KX0 + 0.5, YK), (52.0, -49.5), (47.0, -48.5), tip_back])
ribbon('vfWalk', M_CONC, WALK, 2.2, lambda x, y: PLAT_S + 0.15, lift=0.3, skirt=1.2)
ribbon('vfWalk2', M_CONC, densify([(50.5, -49.0), nvp_back]), 1.8, lambda x, y: PLAT_S + 0.15, lift=0.3, skirt=1.2)
ZAM = densify([(KX1 - 0.5, YK), (73.0, -53.0), (73.5, -61.0), (70.5, -68.0), (66.5, -74.0)])
PATHS += [(WALK, 1.1), (ZAM, 1.1)]
ribbon('vfZambiaTrail', M_TRAIL, ZAM, 2.2, gz)
KEEP += [((KX0 + KX1) / 2, YK, 9.0)]


# ------------------------------------------------------------------ the Devil's Pool on Livingstone Island's lip
dpc = wall_col_near(COLS_O, 10.5, 37.5, (0.0, -1.0))
DPX, DPY = dpc['px'] - dpc['nx'] * (dpc['rt'] + 2.6), dpc['py'] - dpc['ny'] * (dpc['rt'] + 2.6)
DPZ = max(dpc['ztop'], gz(DPX, DPY)) + 0.1
POOL_ROCKS = []
for i in range(11):
    a = 2 * math.pi * i / 11
    r = rng.uniform(0.7, 1.1)
    POOL_ROCKS.append(((DPX + 2.4 * math.cos(a), DPY + 1.8 * math.sin(a), DPZ + 0.1), (r, r * 0.8, r * 0.55), a))
ellipsoids('vfPoolRocks', M_WET, POOL_ROCKS, sub=1, smooth=False, jitter=0.15, seed=12)
K.solid('pool', [(DPX + 2.0 * math.cos(a), DPY + 1.5 * math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(16)]], DPZ - 0.6, DPZ + 0.25)
KEEP.append((DPX, DPY, 4.0))

PKD = path_tree()


# ------------------------------------------------------------------ the forest: grouped crowns, palms
def avoid(x, y, r):
    return not land.clear(x, y, r)


def region_mask(fn):
    def mask(x, y):
        xm, ym = x / S, y / S
        return fn(xm, ym, bil(DGL, xm, ym), math.hypot(xm, ym))
    return mask


RAIN = ('#2f5a28', '#3c6c2e', '#4a7c35')
RAIN_LIGHT = ('#4f8a39', '#5f9a41', '#467d33')
RIVERINE = ('#3a6a2d', '#4d7f36', '#5e8f3e')
EMERGENT = ('#2b5326', '#36612c', '#2f5a2a')
south = lambda xm, ym, dg, r: ym < -34.0 and xm < 14.0
wood(land, region_mask(lambda xm, ym, dg, r: min((dg - 30.0) / 16.0, (RT - 14.0 - r) / 10.0) if south(xm, ym, dg, r) else -1.0),
     kind='broadleaf', size=0.075, density=1.0, cap=12, seed=17, colours=EMERGENT, edge=0.1, gaps=0.0)
wood(land, region_mask(lambda xm, ym, dg, r: min((dg - 28.0) / 14.0, (RT - 12.0 - r) / 8.0) if south(xm, ym, dg, r) else -1.0),
     kind='broadleaf', size=0.07, density=0.9, cap=26, seed=27, colours=EMERGENT, edge=0.2, gaps=0.3)
wood(land, region_mask(lambda xm, ym, dg, r: min((dg - 25.0) / 14.0, (RT - 5.0 - r) / 6.0) if south(xm, ym, dg, r) else -1.0),
     kind='broadleaf', size=0.05, density=1.6, cap=240, seed=11, colours=RAIN, edge=0.25, gaps=0.08)
wood(land, region_mask(lambda xm, ym, dg, r: min((dg - 10.0) / 4.0, (26.0 - dg) / 5.0, (RT - 5.0 - r) / 6.0) if south(xm, ym, dg, r) else -1.0),
     kind='broadleaf', size=0.028, density=1.4, cap=110, seed=12, colours=RAIN_LIGHT, edge=0.2, gaps=0.25)
wood(land, region_mask(lambda xm, ym, dg, r: min((dg - 10.0) / 10.0, (RT - 5.0 - r) / 6.0) if (xm > 41.0 and ym < 22.0) else -1.0),
     kind='broadleaf', size=0.046, density=1.6, cap=200, seed=13, colours=RAIN, edge=0.25, gaps=0.1)
wood(land, region_mask(lambda xm, ym, dg, r: min((dg - 9.0) / 5.0, (RT - 4.0 - r) / 5.0) if (xm > 41.0 and ym < 22.0) else -1.0),
     kind='broadleaf', size=0.03, density=1.3, cap=90, seed=23, colours=RAIN_LIGHT, edge=0.2, gaps=0.2)
wood(land, region_mask(lambda xm, ym, dg, r: min((dg - 9.0) / 6.0, (RT - 5.0 - r) / 6.0) if (xm > 50.0 and ym < -50.0) else -1.0),
     kind='broadleaf', size=0.042, density=1.6, cap=160, seed=24, colours=RIVERINE, edge=0.25, gaps=0.1)
wood(land, region_mask(lambda xm, ym, dg, r: min((dg - 10.0) / 10.0, (RT - 5.0 - r) / 6.0) if (xm < -80.0 and ym < 30.0) else -1.0),
     kind='broadleaf', size=0.048, density=1.4, cap=60, seed=14, colours=RAIN, edge=0.25, gaps=0.15)
wood(land, region_mask(lambda xm, ym, dg, r: min((dg - 9.0) / 8.0, (RT - 5.0 - r) / 6.0, (bil(HML, xm, ym) - W_L - 0.7) * 2.0) if ym > 22.0 else -1.0),
     kind='broadleaf', size=0.044, density=1.5, cap=150, seed=15, colours=RIVERINE, edge=0.25, gaps=0.1)
wood(land, region_mask(lambda xm, ym, dg, r: (bil(ISLL, xm, ym) - 0.55) * 3.0 if dg > 8.0 else -1.0),
     kind='broadleaf', size=0.036, density=1.7, cap=80, seed=16, colours=RIVERINE, edge=0.1, gaps=0.0)
PALMS = 0
for _ in range(400):
    if PALMS >= 26:
        break
    on_isl = rng.random() < 0.35
    if on_isl:
        cx, cy, rx, ry, ang = ISLANDS[rng.randrange(len(ISLANDS))]
        x, y = cx + rng.uniform(-rx, rx) * 0.8, cy + rng.uniform(-ry, ry) * 0.8
    else:
        x, y = rng.uniform(-84.0, 12.0), rng.uniform(-60.0, -52.0)
    if not land.clear(x * S, y * S, 2.0 * S):
        continue
    for j in range(rng.randint(1, 3)):
        px_, py_ = x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6)
        K.palm(px_, py_, rng.uniform(5.0, 8.0), z=gz(px_, py_) - 0.2, name=nm('vfPalm'))
    land.occupy(x * S, y * S, 2.5 * S)
    PALMS += 1


# a few tall trees standing out of the rainforest's canopy, their umbrella crowns on bare trunks
EMERGE, TALL = [], []
for _ in range(600):
    if len(TALL) >= 9:
        break
    x, y = rng.uniform(-88.0, 8.0), rng.uniform(-104.0, -58.0)
    if math.hypot(x, y) > RT - 16.0 or bil(DGL, x, y) < 22.0 or PKD.find((x, y, 0.0))[2] < 6.0:
        continue
    if any(math.hypot(x - cx, y - cy) < cr + 6.0 for cx, cy, cr in CLEARINGS) or any(math.hypot(x - tx, y - ty) < 17.0 for tx, ty in TALL):
        continue
    TALL.append((x, y))
    z0, h, cr = gz(x, y), rng.uniform(16.0, 20.0), rng.uniform(4.8, 6.4)
    cylinder(nm('vfTallTrunk'), M['trunk'], 0.55 * S, (h - 1.0) * S, PL.p(x, y, z0 - 0.5), segs=10, r2=0.3 * S)
    EMERGE.append((PL.p(x, y, z0 + h + 0.6), cr * S, 0.5))
    for k in range(5):
        a = 2 * math.pi * k / 5 + rng.uniform(0, 1.2)
        o = cr * rng.uniform(0.5, 0.7)
        EMERGE.append((PL.p(x + o * math.cos(a), y + o * math.sin(a), z0 + h + rng.uniform(-0.6, 0.4)), cr * S * rng.uniform(0.5, 0.66), 0.6))
blob_cloud('vfTallCrowns', material('vfTallCrown', '#4f7f34', 0.85, vary='#3f6d2c', vary_scale=40, bump=0.35, bump_scale=120), EMERGE, subdivisions=2)
print('tall trees', len(TALL))


# the forest down the slope to the rim, crowns hugging it in groups with rock showing between
SLOPE = [[], [], []]
SLOPE_TRUNKS = []
grid_ = {}
CAM = (0.14, -0.99)                                       # towards the camera, before the turn
tries = 0
while tries < 9000:
    tries += 1
    a = rng.uniform(0.0, 2 * math.pi)
    r = rng.uniform(85.0, R1E + 1.0)
    x, y = r * math.cos(a), r * math.sin(a)
    if (x * CAM[0] + y * CAM[1]) / r < -0.45:            # the far side, out of sight
        continue
    e = bil(ESCL, x, y)
    if not 0.02 < e < 0.98 or bil(SLPL, x, y) < 1.1 or bil(DGL, x, y) < 9.0:
        continue
    if nz(x / 16.0, y / 16.0, 7.7) < -0.32:              # clearings where the basalt shows
        continue
    cr = rng.uniform(2.6, 4.8) * (0.8 if e < 0.3 else 1.0)
    if r + 1.25 * cr > RT - 1.6 or PKD.find((x, y, 0.0))[2] < 4.0:
        continue
    gx_, gy_ = int(x // 6), int(y // 6)
    if any(math.hypot(x - ox, y - oy) < 0.62 * (cr + orr) for i in (-1, 0, 1) for j in (-1, 0, 1) for ox, oy, orr in grid_.get((gx_ + i, gy_ + j), ())):
        continue
    grid_.setdefault((gx_, gy_), []).append((x, y, cr))
    z = min(gz(x, y), gz(x + 0.5 * cr * math.cos(a), y + 0.5 * cr * math.sin(a)))
    tone = 0 if nz(x / 22.0, y / 22.0, 2.2) > 0.1 else (2 if nz(x / 22.0, y / 22.0, 2.2) < -0.15 else 1)
    cz = z + cr * rng.uniform(0.85, 1.15)
    SLOPE[tone].append((PL.p(x, y, cz), cr * S * rng.uniform(0.85, 1.0), rng.uniform(0.7, 0.85)))
    for _ in range(rng.randint(2, 3)):
        aa, o = rng.uniform(0, 2 * math.pi), rng.uniform(0.45, 0.7) * cr
        SLOPE[tone].append((PL.p(x + o * math.cos(aa), y + o * math.sin(aa), cz - rng.uniform(0.1, 0.4) * cr), cr * S * rng.uniform(0.45, 0.66), 0.75))
for k, col in enumerate(('#36632b', '#447233', '#2d5426')):
    blob_cloud(f'vfSlopeWood{k}', material(f'vfSlopeCrown{k}', col, 0.85, vary=col, vary_scale=40, bump=0.35, bump_scale=120), SLOPE[k], subdivisions=2)
print('slope crowns', sum(len(b) for b in SLOPE))


# ------------------------------------------------------------------ visitors
SPOTS = []
for cx, cy, top, nx, ny in VIEWS:
    for u in (-1.1, 0.9):
        SPOTS.append((cx - ny * u + nx * 0.6, cy + nx * u + ny * 0.6, top))
for x in (-60.0, -38.0, -18.0, 2.0):
    y = -49.5 + 1.2 * math.sin(x / 11.0)
    SPOTS.append((x, y, gz(x, y) + 0.2))
SPOTS += [((KX0 + KX1) / 2 - 2.0, YK + 0.4, KZ), ((KX0 + KX1) / 2 + 1.5, YK - 0.5, KZ), (49.0, -49.0, PLAT_S + 0.45)]
SPOTS += [(26.0, YB + 3.6, 36.3), (38.0, YB - 3.8, 36.3), (33.0, YB + 3.9, 36.3)]
SPOTS += [(DPX + 2.6, DPY - 0.4, DPZ + 0.5), (DPX - 2.5, DPY + 0.6, DPZ + 0.5)]
SPOTS += [(x, y, gz(x, y) + 0.1) for x, y in ((-40.0, -78.0), (-44.5, -82.0), (-72.0, -70.5), (-15.0, -95.5))]
K.people(SPOTS, PL.people_scale(1.5), seed=18550)

K.build({'deck': M_CONC, 'rail': M_RAIL, 'steel': M_STEEL, 'track': M['iron'], 'sleeper': M_SLEEPER, 'abut': M_ABUT, 'palm': M_PALM,
         'pool': M_RIVER}, 'vf')

# the whole scene turned to face the camera
R = Matrix.Rotation(math.radians(THETA), 4, 'Z')
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        ob.matrix_world = R @ ob.matrix_world
render('victoria-falls')

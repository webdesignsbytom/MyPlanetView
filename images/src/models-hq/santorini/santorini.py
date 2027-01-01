# Santorini's Oia in the high-quality look (hq.py, parts.py), laid out in metres: the edge of the caldera seen from the
# sea, close in. The whitewashed cave houses stacked down the cliff in terraces, each house's front a real wall pierced
# by its door and windows: doors set back in the reveal with blue panelled leaves and arched fanlights with their bars,
# windows with blue casements, glazing bars, louvred shutters closed in the reveal or folded back on the wall, and sills;
# barrel-vault roofs whose arched ends stand proud of the fronts, flat roof terraces behind rounded parapets or blue
# railings, plunge pools in white copings with loungers beside them, Cycladic chimneys with their little caps; a few
# houses in ochre, salmon and cream among the white; stepped lanes running straight down between the houses from the
# marble-paved lane along the rim; bougainvillea spilling over the walls in grouped crowns. Three blue-domed churches:
# the nave's barrel vault, the drum of twelve faces with arched windows set in, the ribbed blue dome, its lantern and
# iron cross, and the bell gable over the front with its arches, bronze bells on their yokes and crosses on its peaks.
# At the west end the windmills on the ridge: round whitewashed towers with doors and windows cut into them, caps of
# reed thatch laid in courses, the sail wheels' spars, bowsprits and rope stays, cloth sails set on one and furled on
# another. Below them the zigzag donkey path down to Ammoudi bay, real steps with whitewashed nosings between parapets,
# landings at each turn, retaining walls of rubble; at its foot the quay with the fish tavernas, their pergolas, tables
# and blue chairs, the fishing caiques moored along it. The caldera's cliff below the village is layered volcanic rock
# in beds of black lava, red scoria, grey andesite, ochre tuff and white pumice, each bed a real step with its ledge,
# the faces cut by erosion runnels; the cliff's ends come down to the sea inside the rim. The
# Aegean deep blue and matte, level with the base's top at the rim. People on the lane, the terraces, the path and the
# quay. The ground is one piece with the base (ground_tile); the scene is turned a little on the tile at the end.
# Run: blender -b --factory-startup -P santorini.py -- santorini-1024.png 1024 santorini.blend [samples]
import math, os, random, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

T0 = time.time()


def stage(what):
    print(f'STAGE {what} {time.time() - T0:.1f}s', flush=True)


_ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
CROP_BOX = _ARGS[4] if len(_ARGS) > 4 else ''                  # a part of the picture only, for close checks
FAST = (int(_ARGS[1]) if len(_ARGS) > 1 else 1024) < 600 and not CROP_BOX

setup(base=False)
BEFORE = set(bpy.data.objects)
S = 0.032                                             # metres to the tile's units
PL = Plan(S)
K = Kit(PL)
R = PL.reach                                          # the base's radius in metres
TURN = math.radians(-14.0)                            # the scene turned on the tile at the end


# ------------------------------------------------------------------ materials
def plaster(name, base, vary, rough=0.86, cav=0.5):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (2.5 * S), bump=0.08, bump_scale=1.0 / (0.25 * S)), 0.006, cav)


def stone(name, base, vary, rough=0.85, bump=0.22, cav=0.5):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (1.2 * S), bump=bump, bump_scale=1.0 / (0.2 * S)), 0.01, cav)


def rock(name, base, vary, bump=0.45):
    return cavity(material(name, base, 0.92, vary=vary, vary_scale=1.0 / (1.3 * S), bump=bump, bump_scale=1.0 / (0.3 * S)), 0.02, 0.5)


def wood(name, base, vary):
    return material(name, base, 0.62, vary=vary, vary_scale=1.0 / (0.6 * S), bump=0.1, bump_scale=1.0 / (0.08 * S))


def paint(name, base, vary):
    return cavity(material(name, base, 0.5, vary=vary, vary_scale=1.0 / (1.5 * S)), 0.003, 0.6)


WHITE = plaster('stWhite', '#f6f4ef', '#edeae2', cav=0.55)
ROLES = {
    'w': WHITE, 'wb': WHITE,
    'ochre': plaster('stOchre', '#e3b566', '#d9a95a'),
    'salmon': plaster('stSalmon', '#eaab92', '#e09e86'),
    'cream': plaster('stCream', '#f2e0b6', '#e8d5a8'),
    'blue': paint('stBlue', '#2b5fa8', '#2859a0'),
    'teal': paint('stTeal', '#2b8796', '#287f8d'),
    'green': paint('stGreen', '#3e7154', '#386a4e'),
    'glass': material('stGlass', '#27384b', 0.3, vary='#34485e', vary_scale=1.0 / (1.0 * S)),
    'bronze': material('stBronze', '#8c6a36', 0.35, vary='#6f5530', vary_scale=1.0 / (0.3 * S), metallic=0.85),
    'iron': material('stIron', '#34312e', 0.45, metallic=0.5),
    'flag': cavity(rubble('stFlags', '#a9a39a', '#f0ede7', 0.6, 0.6, S, vary='#958f85', joint=0.1), 0.005, 0.6),
    'pool': material('stPool', '#4cbfd0', 0.25, vary='#40b2c6', vary_scale=1.0 / (1.2 * S)),
    'wood': wood('stWood', '#8b6a48', '#78593b'),
    'timber': wood('stTimber', '#6f5640', '#5f4935'),
    'thatch': thatch('stThatch', '#c2a670', '#8e724a'),
    'sail': material('stSail', '#f0ebdf', 0.8, vary='#e6e0d1', vary_scale=1.0 / (1.5 * S)),
    'rope': material('stRope', '#c8b994', 0.9),
    'cane': thatch('stCane', '#d4bb8c', '#a88f62', scale=520.0, streak=6.0),
    'cloth': material('stCloth', '#f2eee4', 0.8),
    'bouga': material('stBouga', '#c42f80', 0.75, vary='#da4c9f', vary_scale=1.0 / (0.5 * S), bump=0.4, bump_scale=1.0 / (0.12 * S)),
    'bleaf': material('stBougaLeaf', '#4d7833', 0.8, vary='#5d8a3d', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.15 * S)),
    'shrub': material('stShrub', '#7f7c4c', 0.9, vary='#6c6a40', vary_scale=1.0 / (0.8 * S), bump=0.4, bump_scale=1.0 / (0.2 * S)),
    'hullW': material('stHullWhite', '#f1efe9', 0.45),
    'hullB': material('stHullBlue', '#2d62a6', 0.45),
    'hullY': material('stHullYellow', '#e8c14a', 0.45),
    'hullG': material('stHullGreen', '#3b7d58', 0.45),
    'hullL': material('stHullSky', '#72a9d1', 0.45),
    'deck': wood('stDeck', '#a07850', '#8d6943'),
    'quay': stone('stQuay', '#bbb3a5', '#aca496', bump=0.12),
    'rubble': cavity(rubble('stRubble', '#8d8174', '#4e463e', 0.45, 0.3, S, vary='#a39686'), 0.01, 0.55),
}
DOME = material('stDome', '#2357ae', 0.42, vary='#2a62b8', vary_scale=1.0 / (2.0 * S), bump=0.04, bump_scale=1.0 / (0.3 * S))
# the caldera's beds from the sea up: (thickness, rock colour, how much of the bed's run its ledge takes)
LAVA, SCORIA, ANDESITE, BROWNLAVA, OCHRETUFF, PUMICEW = '#3f3936', '#8a4432', '#857c72', '#6b4c3c', '#aa7a4e', '#dbd2c1'
BED_T = [(2.4, LAVA, 0.3), (2.7, SCORIA, 0.15), (1.4, ANDESITE, 0.34), (0.9, LAVA, 0.35), (2.8, BROWNLAVA, 0.14), (1.2, ANDESITE, 0.3),
         (3.0, SCORIA, 0.15), (1.0, LAVA, 0.35), (2.2, OCHRETUFF, 0.14), (3.6, PUMICEW, 0.1), (1.0, ANDESITE, 0.35), (6.0, PUMICEW, 0.1),
         (40.0, PUMICEW, 0.1)]
BEDS = np.cumsum([-1.0] + [t for t, _, _ in BED_T])
BED_L = np.array([l for _, _, l in BED_T])
WOB_A, WOB_FX, WOB_SX, WOB_FY, WOB_SY, TILT = 0.45, 0.11, 1.7, 0.0957, -2.21, 0.035
# the beds swelling and thinning along the cliff, some pinching out: the height warped by two waves running along x
# (their slopes kept under 1, so the beds never fold back)
WARP = [(0.85, 0.45, 0.115, 0.6), (0.3, 1.05, 0.23, 2.3)]


def strata_mat():
    """The caldera's rock: each bed its own colour, read from the height in the shader (the beds tilted a little along
    x and wavering), so a bed's edge runs smooth along the cliff where the ground steps; the ledges' tops dusted paler
    by their slope; a rock bump over all."""
    mat = material('stStrata', SCORIA, 0.92, bump=0.5, bump_scale=1.0 / (0.3 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links

    def m(op, a, b=0.0, c=0.0):
        node = n.new('ShaderNodeMath')
        node.operation = op
        for i, v in enumerate((a, b, c)):
            if isinstance(v, (int, float)):
                node.inputs[i].default_value = float(v)
            else:
                l.new(v, node.inputs[i])
        return node.outputs[0]
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs[0])
    xm, ym = m('MULTIPLY', sep.outputs[0], 1.0 / S), m('MULTIPLY', sep.outputs[1], 1.0 / S)
    zm = m('MULTIPLY', m('SUBTRACT', sep.outputs[2], G), 1.0 / S)
    wob = m('MULTIPLY', m('MULTIPLY', m('SINE', m('MULTIPLY_ADD', xm, WOB_FX, WOB_SX)), m('COSINE', m('MULTIPLY_ADD', ym, WOB_FY, WOB_SY))), WOB_A)
    zd0 = m('ADD', m('MULTIPLY_ADD', xm, TILT, zm), wob)
    zd = zd0
    for A, kz, kx, ph in WARP:
        zd = m('ADD', zd, m('MULTIPLY', m('SINE', m('ADD', m('MULTIPLY', zd0, kz), m('MULTIPLY_ADD', xm, kx, ph))), A))
    b0, b1 = float(BEDS[0]), float(BEDS[-1])
    fac = m('MULTIPLY_ADD', zd, 1.0 / (b1 - b0), -b0 / (b1 - b0))
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(BED_T[0][1])
    els[1].position, els[1].color = 1.0, lin(BED_T[-1][1])
    for k in range(1, len(BED_T)):
        e = els.new((float(BEDS[k]) - b0) / (b1 - b0))
        e.color = lin(BED_T[k][1])
    l.new(fac, ramp.inputs['Fac'])
    # a mottle of the rock's own colour
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0 / (1.1 * S)
    nz.inputs['Detail'].default_value = 4.0
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    mot = n.new('ShaderNodeMapRange')
    mot.inputs['To Min'].default_value, mot.inputs['To Max'].default_value = 0.82, 1.12
    l.new(nz.outputs['Fac'], mot.inputs['Value'])
    mul = n.new('ShaderNodeMix')
    mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    l.new(ramp.outputs['Color'], mul.inputs[6])
    l.new(mot.outputs['Result'], mul.inputs[7])
    # the ledges' tops dusted with the paler scree
    geo = n.new('ShaderNodeNewGeometry')
    sn = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], sn.inputs[0])
    up = n.new('ShaderNodeMapRange')
    up.inputs['From Min'].default_value, up.inputs['From Max'].default_value = 0.74, 0.92
    up.inputs['To Min'].default_value, up.inputs['To Max'].default_value = 0.0, 0.55
    l.new(sn.outputs[2], up.inputs['Value'])
    dust = n.new('ShaderNodeMix')
    dust.data_type = 'RGBA'
    l.new(up.outputs['Result'], dust.inputs['Factor'])
    l.new(mul.outputs[2], dust.inputs[6])
    dust.inputs[7].default_value = lin('#b3a58f')
    # the rockfall scars (the ground's 'scar' attribute): fresh broken rock, paler and greyer, the beds still showing
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'scar'
    sf = n.new('ShaderNodeMapRange')
    sf.inputs['From Min'].default_value, sf.inputs['From Max'].default_value = 0.1, 0.7
    sf.inputs['To Min'].default_value, sf.inputs['To Max'].default_value = 0.0, 0.38
    l.new(att.outputs['Fac'], sf.inputs['Value'])
    fresh = n.new('ShaderNodeMix')
    fresh.data_type = 'RGBA'
    l.new(sf.outputs['Result'], fresh.inputs['Factor'])
    l.new(dust.outputs[2], fresh.inputs[6])
    fresh.inputs[7].default_value = lin('#a39484')
    l.new(fresh.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return cavity(mat, 0.02, 0.5)


GM = [material('stSea', '#1b4b8b', 0.62, vary='#20569a', vary_scale=1.0 / (8.0 * S), bump=0.04, bump_scale=1.0 / (1.5 * S)),
      material('stSeaNear', '#215e9b', 0.62, vary='#2768a3', vary_scale=1.0 / (3.0 * S), bump=0.05, bump_scale=1.0 / (1.0 * S)),
      material('stSurf', '#86b6cf', 0.7, vary='#9cc5da', vary_scale=1.0 / (0.6 * S), bump=0.1, bump_scale=1.0 / (0.3 * S)),
      strata_mat(),
      rock('stTuff', '#d3c7b0', '#c6b99f', bump=0.3),
      material('stScrub', '#b2a283', 0.92, vary='#a08f6d', vary_scale=1.0 / (2.0 * S), bump=0.35, bump_scale=1.0 / (0.3 * S)),
      ROLES['flag'],
      cavity(rubble('stCobble', '#a39886', '#6f665b', 0.34, 0.34, S, vary='#b6ac9b'), 0.006, 0.6),
      ROLES['rubble'],
      ROLES['quay']]
SEA, NEAR, SURF, STRATA, TUFF, SCRUB, PAVE, PATH, DRY, QUAY = range(10)


# ------------------------------------------------------------------ the lie of the land
def nsst(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def pn(x, y, f, s):
    """A smooth wavering field of about -1 to 1 (works on arrays and on numbers)."""
    return (np.sin(x * f + s) * np.cos(y * f * 0.87 - 1.3 * s) + 0.6 * np.sin((x * 0.71 - y * 1.13) * f * 1.9 + 2.3 * s)) / 1.6


YR = 5.0                                              # the rim's line
QZ = 1.0                                              # the quay
RISE, RUN, NR = 3.2, 3.7, 6                           # a row of houses' rise and run, the rows
ZC = 9.0                                              # the village's lowest floor (the sea cliff's top)
ZL = ZC + RISE * NR                                   # the lane on the rim
WB = 1.3 + RUN * (NR - 1) + 3.0                       # the village's band of houses down the slope
VX0, VX1 = -9.5, 31.5                                 # the village's houses
ZX = ([-90.0, -48.0, -43.0, -38.0, -33.0, -28.0, -23.0, -18.0, -13.0, 34.0, 38.0, 42.0, 46.0, 90.0],
      [0.0, 0.0, 4.0, 8.5, 12.5, 16.0, 19.5, 23.5, ZL, ZL, 21.0, 11.0, 2.5, 0.0])


def Zf(x):
    """The height of the caldera's rim along x: the village's level, falling to the windmills' ridge in the west."""
    x = np.asarray(x, dtype=float)
    return sum(np.interp(x + o, *ZX) for o in (-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0)) / 7.0


def coast(x):
    """The cliff's foot (the sea to the south): Ammoudi bay cutting in at x = -29, the ends turning in."""
    c = -25.0 + 0.7 * np.sin(0.21 * x + 0.4) + 0.5 * np.sin(0.47 * x + 1.3)
    c = c + 7.0 * np.exp(-((x + 29.0) / 10.0) ** 4)
    c = c + 0.45 * np.maximum(0.0, -44.0 - x) ** 1.6 + 0.45 * np.maximum(0.0, x - 38.0) ** 1.6
    return c


PY0 = -20.5                                           # the foot of the path's slope
MILLS = [(-22.5, YR + 7.5, -0.62, 'set'), (-29.5, YR + 6.6, -0.95, 'furled'), (-36.0, YR + 5.0, -0.45, 'bare')]


def profile(X, Y):
    """The ground before its strata: the village's slope over the sea cliff, Ammoudi's quay under the red cliff, the
    path's even slope between them, the headland beyond; the lane and the outer slope behind the rim."""
    C = coast(X)
    dC = (coast(X + 0.05) - coast(X - 0.05)) / 0.1
    sq = np.sqrt(1.0 + dC * dC)
    D = (Y - C) / sq
    Zx = Zf(X)
    U = YR - Y
    zc = Zx * ZC / ZL
    back = Zx - 1.2 * np.maximum(0.0, -U - 14.0)
    dl = np.maximum((YR - WB - C) / sq, 3.0)
    low = zc * np.clip(D / dl, 0.0, 1.0) ** 0.8
    band = zc + (Zx - zc) * np.clip(1.0 - U / WB, 0.0, 1.0)
    Pv = np.where(U > WB, low, np.where(U > 0.0, band, back))
    dt = np.maximum((YR - C) / sq, 14.0)
    ca = np.clip((D - 10.0) / (dt - 10.0), 0.0, 1.0)
    Pa = np.where(U > 0.0, np.where(D < 10.0, QZ, QZ + (Zx - QZ) * ca ** 0.8), back)
    Pp = np.where(U > 0.0, QZ + (Zx - QZ) * np.clip((Y - PY0) / (YR - PY0), 0.0, 1.0), back)
    Ph = np.where(U > 0.0, Zx * np.clip(D / dt, 0.0, 1.0) ** 0.75, back)
    wv = nsst(-12.0, -9.6, X)
    wp = nsst(-24.0, -21.6, X)
    wh = 1.0 - nsst(-42.0, -38.0, X)
    Hs = wv * Pv + (1.0 - wv) * (wp * Pp + (1.0 - wp) * ((1.0 - wh) * Pa + wh * Ph))
    Hs = np.where(D > 0.0, Hs, 0.0)
    return Hs, D, U


class Grid:
    """A field sampled on a square grid of metres, read back by bilinear lookup."""

    def __init__(self, arr, x0, step):
        self.a, self.x0, self.st, self.n = arr.tolist(), x0, step, arr.shape[0]

    def __call__(self, x, y):
        fx, fy = (x - self.x0) / self.st, (y - self.x0) / self.st
        i, j = min(max(int(fx), 0), self.n - 2), min(max(int(fy), 0), self.n - 2)
        tx, ty = fx - i, fy - j
        r0, r1 = self.a[j], self.a[j + 1]
        return (r0[i] * (1.0 - tx) + r0[i + 1] * tx) * (1.0 - ty) + (r1[i] * (1.0 - tx) + r1[i + 1] * tx) * ty


GR = 0.2 if FAST else 0.1
_g = np.arange(-60.0, 60.0 + GR / 2, GR)
_X, _Y = np.meshgrid(_g, _g)
HS, _D, _U = profile(_X, _Y)
HSg = Grid(HS, -60.0, GR)

# the zigzag path's turns, from the quay at the foot of the village up to the lane: each turn on the slope
PATH_HW = 1.05


def on_slope(x, z):
    """Where the slope at x first reaches height z, going up from the quay."""
    y = float(coast(x)) + 3.0
    while y < YR + 2.0 and HSg(x, y) < z:
        y += 0.05
    return y


NODES = []
PX0, PX1 = -12.8, -19.8                              # the path's turns, east and west
Z_TOP = float(Zf(PX0)) - 0.1
Z5 = float(Zf(PX1)) - 0.6                            # the last turn just under the rim, the last flight up along it
for i, zn in enumerate([QZ + 0.02 + (Z_TOP - QZ) * i / 6.0 for i in range(5)] + [Z5, Z_TOP]):
    xn = PX0 if i % 2 == 0 else PX1
    yn = YR + 0.6 if i == 6 else on_slope(xn, zn)
    NODES.append((xn, yn, zn))
FLIGHTS = list(zip(NODES, NODES[1:]))


def carve(H, X, Y, pad=0.0):
    """The path's bed in the slope: across each flight and landing the ground level 0.35 under the steps, between
    one flight and the next a rock bank rising evenly from the lower to the upper, the made-up ground under the lowest
    sloping down to the quay; blended into the slope beyond the turns. Returns the mask of the path and its pad."""
    e0, e1 = PX1 - 1.3, PX0 + 1.3
    xs = np.clip(X, e0, e1)
    YS, ZS, BW, DZ = [], [], [], []
    for (xa, ya, za), (xb, yb, zb_) in FLIGHTS:
        t = np.clip((xs - xa) / (xb - xa), 0.0, 1.0)
        Lf = math.hypot(xb - xa, yb - ya)
        bw = (PATH_HW + 0.45) * Lf / abs(xb - xa)
        YS.append(ya + (yb - ya) * t)
        ZS.append(za + (zb_ - za) * t - 0.35)
        BW.append(bw)
        DZ.append((zb_ - za) * bw * (yb - ya) / (Lf * Lf))     # the level at the band's edges: the steps are level across
    Hz = H.copy()
    for j in range(H.shape[1]):
        yc, zc_ = [], []
        for Ys, Zs, bw, dz in zip(YS, ZS, BW, DZ):
            for sg in (-1.0, 1.0):
                yy = Ys[0, j] + sg * bw
                yc.append(max(yy, yc[-1] + 0.01) if yc else yy)
                zc_.append(Zs[0, j] + sg * dz)
        col = Y[:, j]
        hz = np.interp(col, yc, zc_)
        below, above = col < yc[0], col > yc[-1]
        hz = np.where(below, np.clip(H[:, j], zc_[0] - 1.2 * (yc[0] - col), zc_[0] + 1.7 * (yc[0] - col)), hz)
        hz = np.where(above, np.clip(H[:, j], zc_[-1] - 1.0 * (col - yc[-1]), zc_[-1] + 1.7 * (col - yc[-1])), hz)
        Hz[:, j] = hz
    wx = nsst(e1 + 3.0, e1, X) * nsst(e0 - 3.0, e0, X)
    H[...] = wx * Hz + (1.0 - wx) * H
    mask = np.zeros_like(H, dtype=bool)
    for (xa, ya, za), (xb, yb, zb_) in FLIGHTS:
        vx, vy = xb - xa, yb - ya
        t = np.clip(((X - xa) * vx + (Y - ya) * vy) / (vx * vx + vy * vy), 0.0, 1.0)
        mask |= np.hypot(X - (xa + vx * t), Y - (ya + vy * t)) < PATH_HW + pad
    for xn, yn, zn in NODES:
        mask |= np.maximum(np.abs(X - xn), np.abs(Y - yn)) < 1.3 + pad
    return mask


def wob(x, y):
    """The beds' waver (the shader's strata read the same)."""
    return WOB_A * np.sin(WOB_FX * x + WOB_SX) * np.cos(WOB_FY * y + WOB_SY)


def zwarp(zd, x):
    """The beds' height warped (the shader reads the same), and its rate of change with height."""
    out, d = zd.copy(), np.ones_like(zd)
    for A, kz, kx, ph in WARP:
        out = out + A * np.sin(kz * zd + kx * x + ph)
        d = d + A * kz * np.cos(kz * zd + kx * x + ph)
    return out, d


# the gullies cut down the cliffs (where along the cliff, depth), the rockfall scars (where, height, half-width,
# half-height): all in metres
GULLIES = [(-45.0, 1.3), (-38.5, 1.0), (-31.0, 1.2), (-9.0, 1.1), (4.5, 1.4), (14.0, 0.9), (24.0, 1.3), (34.0, 1.0)]
SCARS = [(-3.0, 4.6, 1.4, 2.8), (12.5, 4.0, 1.2, 2.5), (27.0, 4.8, 1.5, 2.8)]


def land():
    H = HS.copy()
    X, Y, D, U = _X, _Y, _D, _U
    Rr = np.hypot(X, Y)
    quay = (X > -41.0) & (X < -11.5) & (D < 10.4) & (D > -1.0) & (HS < QZ + 0.3)
    vil = (X > VX0 - 0.25) & (X < VX1 + 0.25) & (U > 0.3) & (U < WB + 0.6)
    lane = (X > -13.5) & (X < VX1 + 2.5) & (U < 0.3) & (U > -14.0)
    # the ground under the houses lowered out of their way, and beside the village's west end
    H = H - 1.6 * nsst(VX0 - 3.0, VX0 - 0.25, X) * (X < VX1 + 0.25) * (U > 0.3) * (U < WB + 0.6)
    # the windmills' pads on the ridge
    for xm, ym, _, _ in MILLS:
        z = HSg(xm, ym)
        dm = np.hypot(X - xm, Y - ym)
        H = np.where(dm < 5.0, z + (H - z) * nsst(3.8, 5.0, dm), H)
    # the path
    box = (X > PX1 - 6.0) & (X < PX0 + 5.0) & (Y > -26.0) & (Y < YR + 5.0)
    sub = np.ix_(np.any(box, axis=1), np.any(box, axis=0))
    Hb = H[sub]
    pwide = np.zeros_like(H, dtype=bool)
    pwide[sub] = carve(Hb, X[sub], Y[sub], pad=0.5)
    H[sub] = Hb
    # down to the sea inside the rim, all round
    ang = np.arctan2(Y, X)
    Re = R - 1.5 - 0.8 * (1.0 + np.sin(3.0 * ang + 1.0))
    H = np.maximum(H, 0.0) * nsst(Re, Re - 6.0, Rr)
    # the strata: beds of rock, each a step with its ledge, where the ground stands steep; erosion's runnels down them
    gy, gx = np.gradient(H, GR)
    wc = nsst(0.45, 0.8, np.hypot(gx, gy)) * (~quay) * (~vil) * (~lane) * (~pwide) * (H > 0.05)
    zd, dzd = zwarp(H + TILT * X + wob(X, Y), X)
    k = np.clip(np.searchsorted(BEDS, zd, side='right') - 1, 0, len(BEDS) - 2)
    th = BEDS[k + 1] - BEDS[k]
    f = (zd - BEDS[k]) / th
    # where along the cliff (metres round it, 0 at the front): the gullies and the rockfall scars are placed by it
    sc = np.arctan2(X - 4.0, 8.0 - Y) * 30.0
    gul = np.zeros_like(H)
    for sg, dep in GULLIES:
        gul = np.maximum(gul, dep * np.clip(1.0 - np.abs(sc - sg + 0.6 * pn(X, Y, 0.3, sg)) / 1.9, 0.0, 1.0) ** 1.4)
    scar = np.zeros_like(H)
    for sg, zg, a, b in SCARS:
        dz = (H - zg) / np.where(H > zg, 0.6 * b, b)          # the scarp at its head sharper than its foot
        r2 = ((sc - sg) / (a * (1.0 + 0.35 * np.sin(0.9 * H + sg)))) ** 2 + dz ** 2 + 0.45 * pn(X, Y, 1.4, sg)
        scar = np.maximum(scar, np.clip(1.0 - r2, 0.0, 1.0))
    keep = (1.0 - 0.75 * np.minimum(1.0, gul / 0.6)) * (1.0 - nsst(0.0, 0.25, scar))
    H = H + wc * keep * th * (nsst(BED_L[k], 1.0, f) - f) / np.maximum(dzd, 0.4)
    gp = 0.5 + 0.5 * np.cos(1.3 * sc + 1.6 * pn(X, Y, 0.17, 0.9))
    H = np.maximum(H - wc * (0.4 * gp ** 4 + gul + 0.8 * np.sqrt(scar)), 0.0)
    return dict(H=H, D=D, wc=wc, vil=vil.astype(float), lane=lane.astype(float), quay=quay.astype(float), path=pwide.astype(float),
                scar=(wc * np.sqrt(scar)))


_A = land()
Hm = Grid(_A['H'], -60.0, GR)
A_D, A_WC, A_VB, A_LANE, A_Q, A_PATH = (Grid(_A[k], -60.0, GR) for k in ('D', 'wc', 'vil', 'lane', 'quay', 'path'))
SCAR_A = _A['scar']
del _A
stage('fields')


def pick(z, nzl, x, y):
    xm, ym, zm = x / S, y / S, z / S
    r = math.hypot(xm, ym)
    if zm < 0.05:
        if r > R - 2.0:
            return SEA
        d = A_D(xm, ym)
        return SURF if d > -0.8 else (NEAR if d > -4.5 else SEA)
    if A_PATH(xm, ym) > 0.5:
        return PATH if nzl > 0.8 else DRY
    if A_Q(xm, ym) > 0.5 and zm < QZ + 0.5:
        return QUAY
    if A_LANE(xm, ym) > 0.5 and nzl > 0.9:
        return PAVE
    if A_WC(xm, ym) > 0.3 or nzl < 0.7:
        return STRATA
    if A_VB(xm, ym) > 0.5:
        return TUFF
    return SCRUB


ground = ground_tile(lambda x, y: Hm(x / S, y / S) * S, GM, pick, rings=200 if FAST else 520, segs=600 if FAST else 1560)
_co = np.empty(len(ground.data.vertices) * 3)
ground.data.vertices.foreach_get('co', _co)
_fx = np.clip((_co[0::3] / S + 60.0) / GR, 0.0, SCAR_A.shape[1] - 1.001)
_fy = np.clip((_co[1::3] / S + 60.0) / GR, 0.0, SCAR_A.shape[0] - 1.001)
_i, _j = _fx.astype(int), _fy.astype(int)
_tx, _ty = _fx - _i, _fy - _j
_sv = (SCAR_A[_j, _i] * (1 - _tx) + SCAR_A[_j, _i + 1] * _tx) * (1 - _ty) + (SCAR_A[_j + 1, _i] * (1 - _tx) + SCAR_A[_j + 1, _i + 1] * _tx) * _ty
ground.data.attributes.new('scar', 'FLOAT', 'POINT').data.foreach_set('value', _sv.astype(np.float32))
del _co, _fx, _fy, _i, _j, _tx, _ty, _sv
stage('ground')


# ------------------------------------------------------------------ walls pierced by real openings
def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def tidy(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-5 or abs(p[1] - out[-1][1]) > 1e-5:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-5 and abs(out[0][1] - out[-1][1]) < 1e-5:
        out.pop()
    return out


def parea(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def arc(cu, cz, r, a0, a1, n):
    return [(cu + r * math.cos(a0 + (a1 - a0) * k / n), cz + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def head(uc, w, h1, shape, n=10):
    """An opening's head from its left to its right side: flat, or a round arch springing at h1."""
    if shape == 'rect':
        return [(uc - w / 2, h1), (uc + w / 2, h1)]
    return arc(uc, h1, w / 2, math.pi, 0.0, n)


def top_of(o):
    return o[3] + (o[1] / 2 if o[4] == 'round' else 0.0)


def outline(o, g=0.0):
    uc, w, h0, h1, shape = o[:5]
    return tidy([(uc - w / 2 - g, h0 - g), (uc + w / 2 + g, h0 - g)] + head(uc, w + 2 * g, h1 + (g if shape == 'rect' else 0.0), shape)[::-1])


def band_shape(uc, wo, wi, z0, h1, shape, up_o=0.0, up_i=0.0):
    """The U of a frame between two openings of one shape, open at its foot."""
    outer = head(uc, wo, h1 + up_o, shape)
    inner = head(uc, wi, h1 + up_i, shape)
    return tidy([(uc - wo / 2, z0)] + outer + [(uc + wo / 2, z0), (uc + wi / 2, z0)] + inner[::-1] + [(uc - wi / 2, z0)])


def louvre(z0, z1, d0, d1, pitch=0.12):
    """A louvred shutter seen side-on: its slats sloping out and down."""
    n = max(3, int((z1 - z0) / pitch))
    s = (z1 - z0) / n
    pts = [(d0, z0)]
    for k in range(n):
        zk = z0 + k * s
        pts += [(d1, zk), (d1 - 0.035, zk + 0.9 * s)]
    return pts + [(d1, z1), (d0, z1)]


def leaf(x, y, nx, ny, u0, u1, z0, z1, d0, d1, role):
    """A louvred shutter leaf from u0 to u1: its stiles and rails, the slats between."""
    px, py = at(x, y, nx, ny, (u0 + u1) / 2)
    K.side_prism(role, px, py, nx, ny, u1 - u0 - 0.1, louvre(z0 + 0.06, z1 - 0.06, d0, d1 - 0.012))
    K.relief(role, x, y, nx, ny, d0, d1, rect(u0, z0, u0 + 0.06, z1))
    K.relief(role, x, y, nx, ny, d0, d1, rect(u1 - 0.06, z0, u1, z1))
    K.relief(role, x, y, nx, ny, d0, d1, rect(u0 + 0.05, z0, u1 - 0.05, z0 + 0.07))
    K.relief(role, x, y, nx, ny, d0, d1, rect(u0 + 0.05, z1 - 0.07, u1 - 0.05, z1))


def fill(x, y, nx, ny, t, o):
    """What stands in an opening, set back in its reveal: a door's panelled leaf and fanlight, a window's glass,
    casement and shutters, and the sill or step in front."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    j = opt.get('j', 'blue')
    Rl = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    a, b = uc - w / 2, uc + w / 2
    bk = -t
    if kind == 'door':
        Rl(j, bk - 0.03, bk + 0.06, rect(a, h0, b, h1))
        hh = h1 - h0
        for s in (-1, 1):
            u0, u1 = sorted((uc + s * 0.07, uc + s * (w / 2 - 0.1)))
            Rl(j, bk, bk + 0.12, rect(u0, h0 + 0.14, u1, h0 + 0.42 * hh))
            Rl(j, bk, bk + 0.12, rect(u0, h0 + 0.52 * hh, u1, h1 - 0.14))
        Rl(j, bk, bk + 0.1, rect(uc - 0.03, h0, uc + 0.03, h1))
        if shape == 'round':                                    # the fanlight over the door, its bars fanning out
            Rl('glass', bk - 0.03, bk + 0.02, tidy(head(uc, w, h1, 'round')[::-1]))
            Rl(j, bk - 0.02, bk + 0.1, rect(a, h1 - 0.03, b, h1 + 0.06))
            Rl(j, bk - 0.02, bk + 0.1, band_shape(uc, w, w - 0.12, h1, h1, 'round'))
            for ang in (math.radians(45.0), math.radians(90.0), math.radians(135.0)):
                c_, s_ = math.cos(ang), math.sin(ang)
                p0 = (uc + 0.12 * c_, h1 + 0.12 * s_)
                p1 = (uc + (w / 2 - 0.05) * c_, h1 + (w / 2 - 0.05) * s_)
                Rl(j, bk - 0.01, bk + 0.09, [(p0[0] - 0.025 * s_, p0[1] + 0.025 * c_), (p1[0] - 0.025 * s_, p1[1] + 0.025 * c_),
                                             (p1[0] + 0.025 * s_, p1[1] - 0.025 * c_), (p0[0] + 0.025 * s_, p0[1] - 0.025 * c_)])
            Rl(j, bk - 0.01, bk + 0.1, arc(uc, h1, 0.13, 0.0, math.pi, 6))
        if opt.get('step', True):
            Rl(opt.get('steprole', 'w'), bk - 0.02, 0.32, rect(a - 0.14, h0 - 0.2, b + 0.14, h0 + 0.01))
        if opt.get('surround'):                                 # a raised surround standing proud of the wall
            Rl('wb', -0.04, 0.1, band_shape(uc, w + 0.44, w + 0.02, h0 - 0.02, h1, shape, 0.22 if shape == 'rect' else 0.0, 0.01 if shape == 'rect' else 0.0))
    elif kind == 'win':
        Rl('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        Rl(j, bk - 0.02, bk + 0.08, band_shape(uc, w + 0.02, w - 0.12, h0 - 0.01, h1, shape, 0.01 if shape == 'rect' else 0.0, -0.06 if shape == 'rect' else 0.0))
        Rl(j, bk - 0.02, bk + 0.08, rect(a, h0 - 0.01, b, h0 + 0.07))
        Rl(j, bk - 0.01, bk + 0.1, rect(uc - 0.03, h0, uc + 0.03, h1 + (w / 2 if shape == 'round' else 0.0)))
        zm = h0 + 0.6 * (h1 - h0)
        Rl(j, bk - 0.01, bk + 0.1, rect(a, zm - 0.03, b, zm + 0.03))
        sh = opt.get('sh')
        if sh == 'closed':
            for s0, s1 in ((a + 0.01, uc), (uc, b - 0.01)):
                leaf(x, y, nx, ny, s0, s1, h0 + 0.01, h1 - 0.01, -0.34, -0.22, j)
        elif sh == 'open':
            for s0, s1 in ((a - w / 2 - 0.06, a - 0.06), (b + 0.06, b + w / 2 + 0.06)):
                leaf(x, y, nx, ny, s0, s1, h0 - 0.02, h1 + 0.02, -0.02, 0.07, j)
        if opt.get('sill', True):
            Rl('w', -0.06, 0.13, rect(a - 0.1, h0 - 0.12, b + 0.1, h0 + 0.0))
    elif kind == 'oculus':
        Rl('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        Rl(j, bk - 0.02, bk + 0.09, band_shape(uc, w + 0.02, w - 0.12, h0, h1, 'round'))
        Rl(j, bk - 0.02, bk + 0.09, rect(a, h0, b, h0 + 0.06))
        Rl(j, bk - 0.01, bk + 0.1, rect(uc - 0.025, h0, uc + 0.025, top_of(o)))


def wall(role, x, y, nx, ny, lo, hi, zb, top, t, ops, fills=True, step=0.25):
    """A wall's face from u = lo to hi, zb up to its top (a height, or a function of u for an arched top): a skin t
    thick, pierced right through by its openings (each its own column; stacked ones share one), so the core behind
    shows at the back of each and the reveals stand between."""
    tf = top if callable(top) else (lambda u, _z=top: _z)

    def piece(poly):
        poly = tidy(poly)
        if len(poly) >= 3 and abs(parea(poly)) > 1e-4:
            K.relief(role, x, y, nx, ny, -t, 0.0, poly)

    def topline(a, b):
        n = max(1, int(math.ceil((b - a) / step)))
        return [(b - (b - a) * i / n, tf(b - (b - a) * i / n)) for i in range(n + 1)]
    cols = {}
    for o in ops:
        cols.setdefault((round(o[0], 3), round(o[1], 3)), []).append(o)
    cur = lo
    for (uc, w), col in sorted(cols.items()):
        a, b = uc - w / 2, uc + w / 2
        if a < cur + 0.04 or b > hi - 0.04:
            continue
        piece([(cur, zb), (a, zb)] + topline(cur, a))
        prev = [(a, zb), (b, zb)]
        for o in sorted(col, key=lambda o: o[2]):
            piece(prev + [(b, o[2]), (a, o[2])])
            prev = head(uc, w, o[3], o[4])
        piece(prev + topline(a, b))
        cur = b
    piece([(cur, zb), (hi, zb)] + topline(cur, hi))
    if fills:
        for (uc, w), col in cols.items():
            if uc - w / 2 >= lo + 0.04 and uc + w / 2 <= hi - 0.04:
                for o in col:
                    fill(x, y, nx, ny, t, o)


def parapet(role, x, y, nx, ny, lo, hi, z, h=0.85, th=0.42, ends=(True, True)):
    """A rounded parapet along a terrace's edge, its ends curving down."""
    r = min(0.42, h * 0.5, (hi - lo) * 0.3)
    pts = [(lo, z - 0.04), (hi, z - 0.04)]
    pts += [(hi, z + h - r)] + arc(hi - r, z + h - r, r, 0.0, math.pi / 2, 5)[1:] if ends[1] else [(hi, z + h)]
    pts += arc(lo + r, z + h - r, r, math.pi / 2, math.pi, 5) if ends[0] else [(lo, z + h)]
    K.relief(role, x, y, nx, ny, -th, 0.03, tidy(pts))


def railing(x, y, nx, ny, lo, hi, z, role='blue', h=0.95):
    """A railing of painted iron: posts, top rail, a lower rail and bars between."""
    K.relief(role, x, y, nx, ny, -0.12, -0.02, rect(lo, z + h - 0.06, hi, z + h))
    K.relief(role, x, y, nx, ny, -0.11, -0.03, rect(lo, z + 0.12, hi, z + 0.17))
    n = max(2, int((hi - lo) / 0.24))
    for i in range(n + 1):
        u = lo + (hi - lo) * i / n
        wd = 0.05 if i % 5 else 0.08
        K.relief(role, x, y, nx, ny, -0.1, -0.04, rect(u - wd / 2, z - 0.02, u + wd / 2, z + h - 0.03))


def seg_arch(u, hw, rise):
    """A segmental arch's height over its springing at u (span 2 hw)."""
    rho = (hw * hw + rise * rise) / (2.0 * rise)
    return rise - rho + math.sqrt(max(0.0, rho * rho - u * u))


def p3(role, lo, hi):
    """A solid between two outlines of (x, y, z) points in metres."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*p)) for p in lo], [bm.verts.new(PL.p(*p)) for p in hi])


def beam(role, a, b, w, h):
    """A bar of w x h from a to b (metres with z), its h kept upright."""
    A, B = PL.p(*a), PL.p(*b)
    v = B - A
    side = v.cross(Vector((0, 0, 1)))
    if side.length < 1e-9:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(v).normalized()
    sw, sh = side * (w * S / 2), up * (h * S / 2)
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(A + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)], [bm.verts.new(B + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)])


def chimney(x, y, z0):
    """A Cycladic chimney: its whitewashed stack, a cap slab on little piers with the smoke's openings between."""
    K.box('wb', x - 0.3, y - 0.3, x + 0.3, y + 0.3, z0 - 0.3, z0 + 1.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('wb', x + sx * 0.22 - 0.08, y + sy * 0.22 - 0.08, x + sx * 0.22 + 0.08, y + sy * 0.22 + 0.08, z0 + 1.04, z0 + 1.36)
    K.box('wb', x - 0.42, y - 0.42, x + 0.42, y + 0.42, z0 + 1.35, z0 + 1.47)
    K.prism_x('wb', x - 0.36, x + 0.36, [(y - 0.36, z0 + 1.46), (y + 0.36, z0 + 1.46), (y, z0 + 1.72)])


def bouga(x, y, z, seed, drop=1.8, spread=1.3):
    """Bougainvillea spilling over a wall: a group of leafy crowns, the magenta flowers over them, trailing down."""
    br = random.Random(seed)
    for k in range(4):
        K.blob('bleaf', x + br.uniform(-spread, spread) * 0.6, y + br.uniform(0.1, 0.5), z - br.uniform(0.0, drop * 0.7), br.uniform(0.4, 0.65), 0.9)
    for k in range(9):
        K.blob('bouga', x + br.uniform(-spread, spread), y + br.uniform(-0.35, 0.15), z + 0.3 - br.uniform(0.0, drop), br.uniform(0.32, 0.55), 0.85)


SPOTS = []                                            # where the people stand: (x, y, z)


# ------------------------------------------------------------------ the houses
TH = 0.7                                              # the walls' thickness at the openings
JOIN = ('blue', 'blue', 'blue', 'blue', 'blue', 'teal', 'green')


def front_ops(w, floors, hr, z0, vault=False, j='blue', z_lim=None):
    """A house front's openings, floor by floor: the door with its fanlight or flat head and windows beside it below,
    windows over each of them above."""
    ops = []
    du = 0.0 if vault or hr.random() < 0.4 else hr.choice((-1, 1)) * (w / 2 - 1.3)
    fan = vault or hr.random() < 0.55
    ops.append((du, 1.0, z0 + 0.03, z0 + (1.72 if fan else 2.12), 'round' if fan else 'rect', 'door', {'j': j}))
    n_w = 1 if w < 4.4 else 2
    used = []
    for u in (-w / 2 + 0.9, w / 2 - 0.9, du - 1.45, du + 1.45):
        if abs(u - du) < 1.25 or abs(u) > w / 2 - 0.6 or any(abs(u - v) < 1.65 for v in used) or len(used) >= n_w:
            continue
        shape = 'round' if (vault or hr.random() < 0.3) else 'rect'
        h0 = z0 + 0.95
        h1 = z0 + (1.62 if shape == 'round' else 1.95)
        if z_lim is not None and top_of((u, 0.72, h0, h1, shape)) > z_lim:
            continue
        sh = hr.choice(('open', 'open', 'closed', None))
        if sh == 'open' and (abs(u) + 0.82 > w / 2 or abs(u - du) < 1.36):
            sh = 'closed'
        used.append(u)
        ops.append((u, 0.72, h0, h1, shape, 'win', {'j': j, 'sh': sh}))
    for f in range(1, floors):                                  # the floor above: a window over each opening below
        z = z0 + f * RISE
        for u, w_ in [(du, 1.0)] + [(u, 0.72) for u in used]:
            sh = hr.choice(('open', 'closed', None))
            if sh == 'open' and (abs(u) + w_ / 2 + w_ / 2 + 0.1 > w / 2 or any(abs(u - v) < w_ + 0.9 for v in [du] + used if v != u)):
                sh = 'closed'
            ops.append((u, w_, z + 0.95, z + 1.95, 'rect', 'win', {'j': j, 'sh': sh}))
    return ops


def west_side(tone, xa, y0, y1, zb, ztop, z0, floors, hr, j, shape='rect'):
    """The west end of a house at the village's end, seen from the path: a wall pierced by windows near its front,
    each set above the ground beside it, one over the other on a house of two floors; the core set in behind it; the
    end wall's span from y0 to y1."""
    Lw = y1 - y0
    if Lw < 1.6:
        K.box(tone, xa, y0, xa + TH, y1, zb, ztop)
        return
    yc = (y0 + y1) / 2
    ops = []
    hw = 1.62 - 0.95 if shape == 'round' else 1.0
    for yw in (y0 + 0.75, y0 + 2.45):
        if yw > y1 - 0.75:
            continue
        gz = max(Hm(xa - 0.45, yw + e) for e in (-0.45, 0.0, 0.45))
        for f in range(floors):
            sill = max(z0 + f * RISE + 0.95, gz + 0.4 if f == 0 else 0.0)
            if sill + hw + 0.35 > min(ztop, z0 + (f + 1) * RISE + 0.2):
                continue
            ops.append((yc - yw, 0.72, sill, sill + hw, shape, 'win', {'j': j, 'sh': hr.choice(('closed', None))}))
    wall(tone, xa, yc, -1.0, 0.0, -Lw / 2, Lw / 2, zb, ztop, TH, ops)


def house(xa, xb, y0, z0, z_next, y_back, kind, seed, tone='w', west=None):
    """A cave house cut into the slope: its front pierced by its door and windows, the core behind; a flat roof
    terrace (the floor of the row above) behind a rounded parapet or a railing, or a barrel vault whose arched end
    stands proud of the front; chimneys, a pool, bougainvillea. `west`: the y where the end wall of a house at the
    village's west end goes in under the row above (its windows seen from the path), or None."""
    hr = random.Random(seed)
    xc = xa + (TH if west is not None else 0.0)        # the core's west face, set in behind an end wall
    w = xb - xa
    xm = (xa + xb) / 2
    zb = z0 - 3.6
    j = hr.choice(JOIN)
    floors = 2 if kind == 'tall' else 1
    if kind == 'vault':
        zw = z0 + 2.9
        rise = 0.24 * w
        dv = max(2.2, y_back - 1.0 - y0 - 1.4)
        ops = front_ops(w, 1, hr, z0, vault=True, j=j, z_lim=zw - 0.6)
        wall(tone, xm, y0, 0.0, -1.0, -w / 2, w / 2, zb, zw - 0.45, TH, ops)
        K.box(tone, xc, y0 + TH, xb, y0 + dv, zb, zw - 0.45)
        if west is not None:
            west_side(tone, xa, y0 + TH, y0 + dv, zb, zw - 0.45, z0, 1, hr, j, 'round')
        hw = w / 2 + 0.03
        prof = [(xm - hw, zw - 0.5), (xm + hw, zw - 0.5)] + [(xm + hw - 2 * hw * i / 16, zw + seg_arch(hw - 2 * hw * i / 16, hw, rise)) for i in range(17)]
        K.prism_y('wb' if tone == 'w' else tone, y0 - 0.06, y0 + dv, tidy(prof))
        K.box('w', xa, y0 + dv - 0.05, xb, y_back, zb, z_next)
        if hr.random() < 0.5:
            chimney(xm + hr.uniform(-0.3, 0.3) * w, y0 + dv - 0.6, zw + seg_arch(0.3 * w, hw, rise) - 0.1)
        if hr.random() < 0.3:
            bouga(xa + 0.3 if hr.random() < 0.5 else xb - 0.3, y0 - 0.25, zw - 0.2, seed + 3, drop=1.6, spread=1.0)
        return
    ops = front_ops(w, floors, hr, z0, j=j)
    wall(tone, xm, y0, 0.0, -1.0, -w / 2, w / 2, zb, z_next, TH, ops)
    K.box(tone, xc, y0 + TH, xb, y_back, zb, z_next)
    if west is not None:
        west_side(tone, xa, y0 + TH, west, zb, z_next, z0, floors, hr, j)
        if y_back > west + 0.01:
            K.box(tone, xa, west, xa + TH, y_back, zb, z_next)
    rail = hr.random() < 0.3
    if rail:
        K.relief('wb', xm, y0, 0.0, -1.0, -0.42, 0.03, rect(-w / 2, z_next - 0.04, w / 2, z_next + 0.22))
        railing(xm, y0, 0.0, -1.0, -w / 2 + 0.15, w / 2 - 0.15, z_next + 0.2, role=j)
    else:
        parapet('wb', xm, y0, 0.0, -1.0, -w / 2, w / 2, z_next, h=hr.choice((0.75, 0.85, 0.95)))
    depth = y_back - 1.0 - y0
    if hr.random() < 0.3 and depth > 3.2 and w > 4.6:              # a plunge pool on the roof terrace, loungers by it
        px0, px1 = xa + 0.7, xb - 0.7 - (1.0 if w > 5.6 else 0.0)
        py0, py1 = y0 + 0.75, y0 + min(2.6, depth - 0.7)
        for bx0, by0, bx1, by1 in ((px0, py0, px1, py0 + 0.25), (px0, py1 - 0.25, px1, py1), (px0, py0, px0 + 0.25, py1), (px1 - 0.25, py0, px1, py1)):
            K.box('wb', bx0, by0, bx1, by1, z_next - 0.05, z_next + 0.42)
        K.box('pool', px0 + 0.24, py0 + 0.24, px1 - 0.24, py1 - 0.24, z_next - 0.05, z_next + 0.33)
        if w > 5.6:                                             # two loungers, their backs raised
            for k in range(2):
                lx = xb - 1.3 + k * 0.62
                K.side_prism('cloth', lx, py0, 0.0, 1.0, 0.55, [(0.0, z_next), (1.75, z_next), (1.75, z_next + 0.85), (1.55, z_next + 0.9),
                                                               (1.2, z_next + 0.38), (0.0, z_next + 0.36)])
        SPOTS.append((xa + 0.5, py1 + 0.4, z_next))
    elif hr.random() < 0.3 and depth > 2.6:                       # a table and chairs on the terrace
        tx, ty = xm + hr.uniform(-0.25, 0.25) * w, y0 + 1.4
        K.box('w', tx - 0.06, ty - 0.06, tx + 0.06, ty + 0.06, z_next, z_next + 0.72)
        K.blob('w', tx, ty, z_next + 0.74, 0.45, 0.07)
        for s in (-1, 1):
            K.box(j, tx + s * 0.75 - 0.2, ty - 0.2, tx + s * 0.75 + 0.2, ty + 0.2, z_next + 0.42, z_next + 0.48)
            K.box(j, tx + s * 0.95 - 0.03, ty - 0.2, tx + s * 0.95 + 0.03, ty + 0.2, z_next, z_next + 0.95)
            for sy in (-1, 1):
                K.box(j, tx + s * 0.75 - 0.03, ty + sy * 0.17 - 0.03, tx + s * 0.75 + 0.03, ty + sy * 0.17 + 0.03, z_next, z_next + 0.44)
    if hr.random() < 0.45:
        chimney(xa + 0.7 if hr.random() < 0.5 else xb - 0.7, y_back - 1.0 - 0.55, z_next)
    if hr.random() < 0.25:
        bouga(xa + 0.4 if hr.random() < 0.5 else xb - 0.4, y0 - 0.25, z_next + 0.6, seed + 5, drop=2.2, spread=1.2)


# ------------------------------------------------------------------ the village's columns and rows
cr = random.Random(4711)
COLS = []
STAIRS = [1.4, 18.6]
x = VX0
si = 0
while x < VX1 - 2.6:
    if si < len(STAIRS) and x >= STAIRS[si] - 0.4:
        COLS.append([x, x + 2.4, 'stair'])
        x += 2.4
        si += 1
        continue
    w = cr.choice((4.8, 5.2, 5.6, 6.0, 6.4))
    if si < len(STAIRS) and x + w > STAIRS[si] + 0.6:
        w = max(3.8, STAIRS[si] - x)
    if x + w > VX1 - 2.6:
        w = VX1 - x
    COLS.append([x, x + w, 'h'])
    x += w
CH_B = [c for c, (xa, xb, kd) in enumerate(COLS) if kd == 'h' and 5.0 < (xa + xb) / 2 < 17.0]
CH_C = [c for c, (xa, xb, kd) in enumerate(COLS) if kd == 'h' and 21.5 < (xa + xb) / 2 < 31.0]
YF, ZF = [], []
for c, (xa, xb, kd) in enumerate(COLS):
    yr_, zr_ = [], []
    for k in range(NR):
        fixed = kd == 'stair' or c in CH_B or c in CH_C
        jy = 0.0 if fixed else cr.choice((-0.5, 0.0, 0.5))
        jz = 0.0 if fixed else (cr.choice((0.0, 0.3)) if k == 0 else cr.choice((0.0, 0.3, -0.3)))
        yr_.append(YR - WB + 1.3 + RUN * k + jy)
        zr_.append(ZC + RISE * k + jz)
    yr_.append(YR + 0.3)
    zr_.append(ZL + 0.03)
    YF.append(yr_)
    ZF.append(zr_)

TONES = ['w'] * 11 + ['ochre', 'ochre', 'salmon', 'salmon', 'cream', 'cream']
for c, (xa, xb, kd) in enumerate(COLS):
    if kd == 'stair':
        continue
    # the walk along the cliff's top in front of the lowest row, its parapet on the edge
    yw = YR - WB - 0.65
    K.box('w', xa, yw, xb, YF[c][0] + 0.5, ZF[c][0] - 4.5, ZF[c][0])
    parapet('wb', (xa + xb) / 2, yw, 0.0, -1.0, -(xb - xa) / 2, (xb - xa) / 2, ZF[c][0], h=0.8,
            ends=(c == 0, c == len(COLS) - 1))
    k = 0
    while k < NR:
        seed = 100 * c + k
        if (c in CH_B and k in (2, 3)) or (c in CH_C and k in (1, 2)):
            k += 1
            continue
        hr = random.Random(seed * 7 + 1)
        depth = YF[c][k + 1] - YF[c][k]
        kind = 'flat'
        if k < NR - 2 and hr.random() < 0.18 and not ((c in CH_B and k + 1 in (2, 3)) or (c in CH_C and k + 1 in (1, 2))):
            kind = 'tall'
        elif depth >= 3.5 and hr.random() < 0.4:
            kind = 'vault'
        k2 = k + (2 if kind == 'tall' else 1)
        tone = hr.choice(TONES)
        house(xa, xb, YF[c][k], ZF[c][k], ZF[c][k2], YF[c][k2] + (1.0 if k2 < NR else 0.0), kind, seed, tone,
              west=YF[c][k2] if c == 0 else None)
        if hr.random() < 0.35:
            SPOTS.append((hr.uniform(xa + 0.8, xb - 0.8), YF[c][k] - 1.2, ZF[c][k]))
        k = k2
stage('houses')

# the stepped lanes straight down the slope from the lane on the rim to the walk along the cliff's top
for c, (xa, xb, kd) in enumerate(COLS):
    if kd != 'stair':
        continue
    y_lo, y_hi = YR - WB - 0.65, YR + 0.3
    n = int(round((ZL - ZC) / 0.31))
    tr = (y_hi - y_lo - 1.6) / n
    rz = (ZL - ZC) / n
    K.box('w', xa, y_lo, xb, y_lo + 1.6, ZC - 4.5, ZC)
    K.box('flag', xa, y_lo + 0.03, xb, y_lo + 1.6, ZC, ZC + 0.04)
    parapet('wb', (xa + xb) / 2, y_lo, 0.0, -1.0, -(xb - xa) / 2, (xb - xa) / 2, ZC, h=0.8, ends=(False, False))
    for i in range(n):
        y_i = y_lo + 1.6 + i * tr
        z_i = ZC + (i + 1) * rz
        K.box('w', xa, y_i, xb, y_i + tr, z_i - 4.0, z_i)
        K.box('flag', xa, y_i + 0.04, xb, y_i + tr, z_i, z_i + 0.04)
    for k in (1, 3):
        SPOTS.append(((xa + xb) / 2, y_lo + 1.6 + (n * (k / 4.0)) * tr, ZC + n * (k / 4.0) * rz + 0.04))
stage('stairs')


# ------------------------------------------------------------------ the churches
def drum_dome(cx, cy, z0, r, hd, rise, name, n=12):
    """A drum of n faces with arched windows set in every other face, its cornice, the ribbed blue dome, the
    little lantern and the iron cross."""
    rA = r * math.cos(math.pi / n)
    hw = r * math.sin(math.pi / n)
    t = 0.4
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        nx, ny = math.cos(a), math.sin(a)
        ops = [(0.0, min(0.5, hw * 0.8), z0 + 0.35, z0 + hd - 0.55 - min(0.5, hw * 0.8) / 2, 'round', 'win', {'sill': False})] if i % 2 == 0 else []
        wall('w', cx + rA * nx, cy + rA * ny, nx, ny, -hw, hw, z0 - 0.4, z0 + hd, t, ops)
    ri = (rA - t) / math.cos(math.pi / n)
    K.solid('w', [(cx + ri * math.cos(2 * math.pi * i / n), cy + ri * math.sin(2 * math.pi * i / n)) for i in range(n)], z0 - 0.4, z0 + hd)
    outer = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    K.band('wb', outer, z0 + hd - 0.08, z0 + hd + 0.28, 0.2)
    K.band('wb', outer, z0 - 0.4, z0 + 0.12, 0.12)
    zd = z0 + hd + 0.18
    prof = [((r + 0.04) * math.cos(tt * math.pi / 2) ** 0.85, rise * math.sin(tt * math.pi / 2)) for tt in [i / 14 for i in range(15)]]
    prof[-1] = (0.0, rise)
    lathe(f'{name}Dome', DOME, [(rr * S, zz * S) for rr, zz in prof], PL.p(cx, cy, zd), segs=64, smooth=True)
    for i in range(n):
        a = 2 * math.pi * i / n
        tube(f'{name}Rib{i}', DOME, [PL.p(cx + (rr + 0.05) * math.cos(a), cy + (rr + 0.05) * math.sin(a), zd + zz) for rr, zz in prof[:-2]], 0.15 * S)
    lathe(f'{name}Lantern', WHITE, [(0.42 * S, 0.0), (0.42 * S, 0.5 * S), (0.5 * S, 0.5 * S), (0.5 * S, 0.62 * S), (0.0, 0.62 * S)], PL.p(cx, cy, zd + rise - 0.12), segs=16)
    zc_ = zd + rise + 0.5
    K.box('iron', cx - 0.06, cy - 0.06, cx + 0.06, cy + 0.06, zc_, zc_ + 1.5)
    K.box('iron', cx - 0.42, cy - 0.06, cx + 0.42, cy + 0.06, zc_ + 0.92, zc_ + 1.04)


def bell(cx, cy, cz, r=0.3):
    """A bronze bell hanging with its top at cz, its yoke over it."""
    lathe(f'bell{len(BELLS)}', ROLES['bronze'], [(r * S, 0.0), (r * 0.9 * S, 0.06 * S), (r * 0.66 * S, r * 0.75 * S), (r * 0.52 * S, r * 1.35 * S),
                                                 (r * 0.3 * S, r * 1.55 * S), (0.0, r * 1.6 * S)], PL.p(cx, cy, cz - r * 1.6), segs=20, smooth=True)
    BELLS.append((cx, cy, cz))


BELLS = []


def bell_gable(xg, yg, zb, zt, wd, name):
    """The bell gable over a church's front: a wall pierced right through by two arches below and one above, a bell
    hanging in each on its yoke, the top stepping up in rounded shoulders to a round crest, crosses on its peaks."""
    hwd = wd / 2
    t = 0.7

    def top(u):
        a = abs(u)
        if a <= 0.78:
            return zt + math.sqrt(max(0.0, 0.78 * 0.78 - a * a)) * 0.9
        if a >= hwd - 0.35:
            return zt - 0.95 + math.sqrt(max(0.0, 0.35 * 0.35 - (a - (hwd - 0.35)) ** 2))
        return zt - 0.6
    ops = [(-0.92, 0.78, zt - 2.4, zt - 1.75, 'round', 'bell'), (0.92, 0.78, zt - 2.4, zt - 1.75, 'round', 'bell'),
           (0.0, 0.66, zt - 1.05, zt - 0.62, 'round', 'bell')]
    wall('w', xg, yg, 0.0, -1.0, -hwd, hwd, zb, top, t, ops, fills=False, step=0.08)
    for uc, w, h0, h1, _, _ in ops:
        K.relief('w', xg, yg, 0.0, -1.0, -t - 0.02, 0.06, rect(uc - w / 2 - 0.12, h1 - 0.12, uc - w / 2 + 0.02, h1))
        K.relief('w', xg, yg, 0.0, -1.0, -t - 0.02, 0.06, rect(uc + w / 2 - 0.02, h1 - 0.12, uc + w / 2 + 0.12, h1))
        K.relief('w', xg, yg, 0.0, -1.0, -t - 0.02, 0.07, rect(uc - w / 2 - 0.1, h0 - 0.12, uc + w / 2 + 0.1, h0))
        K.box('timber', xg + uc - w / 2, yg + 0.25, xg + uc + w / 2, yg + 0.45, h1 - 0.02, h1 + 0.1)
        bell(xg + uc, yg + t / 2, h1 - 0.02, r=min(0.28, w * 0.36))
    for uc, zc_ in ((0.0, zt + 0.7), (-(hwd - 0.35), zt - 0.6), (hwd - 0.35, zt - 0.6)):
        K.box('iron', xg + uc - 0.05, yg + 0.3, xg + uc + 0.05, yg + 0.4, zc_ - 0.05, zc_ + 0.95)
        K.box('iron', xg + uc - 0.3, yg + 0.3, xg + uc + 0.3, yg + 0.4, zc_ + 0.58, zc_ + 0.68)


def church(name, xa, xb, yf, z0, Wd=6.6, H=5.2, gable_u=0.24, dome_u=0.64, dome_r=2.2, drum_h=1.8, dome_rise=2.6, gable_w=3.4):
    """A Cycladic church: the nave under its barrel vault (its ends standing proud of the walls), the front pierced by
    an arched door in a raised surround and arched windows, an oculus in the west end; the dome on its square base and
    drum over the nave; the bell gable over the door."""
    L = xb - xa
    xm = (xa + xb) / 2
    T = 0.8
    zw = z0 + H
    vr = 0.22 * Wd
    xg, xd = xa + L * gable_u, xa + L * dome_u
    ym = yf + Wd / 2
    ops = [(xg - xm, 1.25, z0 + 0.03, z0 + 2.3, 'round', 'door', {'j': 'blue', 'surround': True}),
           (xd - xm, 0.68, z0 + 1.7, z0 + 3.05, 'round', 'win', {'sh': None}),
           (min(L / 2 - 1.1, xd - xm + 2.2), 0.68, z0 + 1.7, z0 + 3.05, 'round', 'win', {'sh': None})]
    wall('w', xm, yf, 0.0, -1.0, -L / 2, L / 2, z0 - 3.6, zw - 0.45, T, ops)
    ws = (Wd - T) / 2
    wall('w', xa, yf + T + ws, -1.0, 0.0, -ws, ws, z0 - 3.6, zw - 0.45, T, [(0.0, 0.9, zw - 2.0, zw - 1.45, 'round', 'oculus')])
    K.box('w', xa + T, yf + T, xb, yf + Wd, z0 - 3.6, zw - 0.45)
    hw = Wd / 2 + 0.06
    prof = [(ym - hw, zw - 0.5), (ym + hw, zw - 0.5)] + [(ym + hw - 2 * hw * i / 20, zw + seg_arch(hw - 2 * hw * i / 20, hw, vr)) for i in range(21)]
    K.prism_x('wb', xa - 0.06, xb + 0.06, tidy(prof))
    K.band('wb', [(xa, yf), (xb, yf), (xb, yf + Wd), (xa, yf + Wd)], z0 - 0.3, z0 + 0.25, 0.14)
    # the dome's square base rising through the vault, the drum and the dome
    bh = dome_r + 0.3
    zbt = zw + vr + 0.35
    K.box('wb', xd - bh, ym - bh, xd + bh, ym + bh, zw - 0.5, zbt)
    K.band('wb', [(xd - bh, ym - bh), (xd + bh, ym - bh), (xd + bh, ym + bh), (xd - bh, ym + bh)], zbt - 0.2, zbt + 0.05, 0.14)
    drum_dome(xd, ym, zbt + 0.05, dome_r, drum_h, dome_rise, name)
    bell_gable(xg, yf - 0.1, zw - 0.6, zw + vr + 2.0, gable_w, name)


def column_span(cs):
    return min(COLS[c][0] for c in cs), max(COLS[c][1] for c in cs)


if CH_B:
    xa, xb = column_span(CH_B)
    y2, z2 = YR - WB + 1.3 + RUN * 2, ZC + RISE * 2
    church('chB', xa + 0.3, xb - 0.3, y2, z2, Wd=6.4, dome_r=2.3, dome_rise=2.7)
    K.box('w', xa, y2 + 0.5, xb, y2 + 6.4, z2 - 3.6, z2)
    for c in CH_B:
        K.box('w', COLS[c][0], y2 + 6.35, COLS[c][1], YF[c][4] + 1.0, z2 - 3.6, ZF[c][4])
        parapet('wb', (COLS[c][0] + COLS[c][1]) / 2, y2 + 6.35, 0.0, -1.0, -(COLS[c][1] - COLS[c][0]) / 2, (COLS[c][1] - COLS[c][0]) / 2, ZF[c][4], h=0.8,
                ends=(c == CH_B[0], c == CH_B[-1]))
    SPOTS.append((xa + 1.2, y2 - 1.4, z2))
    SPOTS.append((xb - 1.5, y2 - 2.0, z2))
if CH_C:
    xa, xb = column_span(CH_C)
    y1, z1 = YR - WB + 1.3 + RUN * 1, ZC + RISE * 1
    church('chC', xa + 0.3, xb - 0.3, y1, z1, Wd=6.0, H=5.0, dome_r=2.0, dome_rise=2.4, gable_u=0.74, dome_u=0.3, gable_w=3.0)
    K.box('w', xa, y1 + 0.5, xb, y1 + 6.0, z1 - 3.6, z1)
    for c in CH_C:
        K.box('w', COLS[c][0], y1 + 5.95, COLS[c][1], YF[c][3] + 1.0, z1 - 3.6, ZF[c][3])
        parapet('wb', (COLS[c][0] + COLS[c][1]) / 2, y1 + 5.95, 0.0, -1.0, -(COLS[c][1] - COLS[c][0]) / 2, (COLS[c][1] - COLS[c][0]) / 2, ZF[c][3], h=0.8,
                ends=(c == CH_C[0], c == CH_C[-1]))
    SPOTS.append((xa + 1.5, y1 - 1.3, z1))
stage('churches')

# ------------------------------------------------------------------ across the lane: its houses and the big church
YB = YR + 6.0
xq = -11.5
bq = random.Random(99)
CH_A = (8.0, 18.0)
while xq < 27.0:
    if CH_A[0] - 0.5 < xq < CH_A[1]:
        xq = CH_A[1] + 0.4
        continue
    w = min(bq.choice((5.0, 5.6, 6.2, 7.0)), 30.5 - xq)
    if xq < CH_A[0] < xq + w:
        w = CH_A[0] - 0.4 - xq
    if w < 3.5:
        xq += w + 0.4
        continue
    yq = YB + bq.choice((0.0, 0.5, 1.0))
    tall = bq.random() < 0.45
    zt = ZL + (6.6 if tall else 3.5)
    hr = random.Random(int(xq * 13) + 5)
    tone = hr.choice(TONES)
    j = hr.choice(JOIN)
    ops = front_ops(w, 2 if tall else 1, hr, ZL, j=j)
    wall(tone, xq + w / 2, yq, 0.0, -1.0, -w / 2, w / 2, ZL - 3.0, zt, TH, ops)
    K.box(tone, xq, yq + TH, xq + w, yq + 8.0, ZL - 3.0, zt)
    parapet('wb', xq + w / 2, yq, 0.0, -1.0, -w / 2, w / 2, zt, h=0.8)
    if hr.random() < 0.5:
        chimney(xq + w * hr.uniform(0.2, 0.8), yq + 5.5, zt)
    if hr.random() < 0.35:
        bouga(xq + 0.4, yq - 0.25, zt - 0.4, int(xq * 7) + 11, drop=2.6)
    SPOTS.append((xq + w * 0.5, YR + 2.5 + bq.uniform(-1.0, 1.0), ZL))
    xq += w + bq.choice((0.0, 0.0, 1.4))
church('chA', CH_A[0], CH_A[1], YB, ZL, Wd=7.0, H=5.6, dome_r=2.6, dome_rise=3.0, drum_h=2.0, gable_w=3.8)
SPOTS += [(CH_A[0] + 2.0, YB - 1.5, ZL), (CH_A[0] + 5.0, YR + 1.2, ZL)]
stage('lane')


# ------------------------------------------------------------------ the windmills on the ridge
def mill_cut(bm, ang, rad, depth, w, z0, h):
    """A block cut out of the round tower: an opening's hole, `depth` into the wall at `rad`."""
    c_, s_ = math.cos(ang), math.sin(ang)
    pts = [(rad - depth, -w / 2), (rad + 1.0, -w / 2), (rad + 1.0, w / 2), (rad - depth, w / 2)]
    ring0 = [bm.verts.new(Vector((CX_ + (r_ * c_ - u * s_) * S, CY_ + (r_ * s_ + u * c_) * S, G + z0 * S))) for r_, u in pts]
    ring1 = [bm.verts.new(Vector((CX_ + (r_ * c_ - u * s_) * S, CY_ + (r_ * s_ + u * c_) * S, G + (z0 + h) * S))) for r_, u in pts]
    add_prism(bm, ring0, ring1)


def windmill(k, cx, cy, face, sails):
    """A Cycladic windmill: the whitewashed round tower with its door and windows cut into it, the cap of reed thatch
    laid in courses, the boss of its axle, the spars of the sail wheel, the bowsprit with stays to the spars' ends, the
    rope rim joining them; cloth sails set, furled round the spars, or none."""
    global CX_, CY_
    z0 = HSg(cx, cy)
    r0, r1, h = 3.0, 2.7, 7.6
    CX_, CY_ = PL.xy(cx, cy)
    tower = lathe(f'mill{k}', WHITE, [(r0 * S, 0.0), (r1 * S, (h + 0.8) * S), (0.0, (h + 0.8) * S)], PL.p(cx, cy, z0 - 0.8), segs=96)
    fa = math.atan2(face[1], face[0])
    rz = lambda z: r0 + (r1 - r0) * (z - (z0 - 0.8)) / (h + 0.8)
    holes = [(fa + 0.55, 0.92, z0 + 0.04, 1.95, 'door'), (fa - 0.35, 0.5, z0 + 3.7, 0.72, 'win'), (fa + 1.5, 0.5, z0 + 5.2, 0.72, 'win'),
             (fa - 1.2, 0.5, z0 + 2.2, 0.72, 'win'), (fa + 0.15, 0.5, z0 + 5.5, 0.72, 'win')]
    cut = bmesh.new()
    dp = 0.75
    for ang, w, zz, hh, kind in holes:
        mill_cut(cut, ang, rz(zz + hh / 2), dp, w, zz, hh)
    bmesh.ops.recalc_face_normals(cut, faces=cut.faces)
    me = bpy.data.meshes.new(f'mill{k}Cut')
    cut.to_mesh(me)
    cut.free()
    cutter = bpy.data.objects.new(f'mill{k}Cut', me)
    bpy.context.scene.collection.objects.link(cutter)
    cutter.hide_render = True
    cutter.display_type = 'WIRE'
    mod = tower.modifiers.new('openings', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    try:
        mod.solver = 'EXACT'
    except TypeError:
        pass
    CUTTERS.append(cutter.name)
    for ang, w, zz, hh, kind in holes:
        c_, s_ = math.cos(ang), math.sin(ang)
        rb = rz(zz + hh / 2) - dp
        px, py = cx + c_ * rb, cy + s_ * rb
        if kind == 'door':
            K.relief('blue', px, py, c_, s_, -0.05, 0.05, rect(-w / 2, zz, w / 2, zz + hh))
            for sgn in (-1, 1):
                K.relief('blue', px, py, c_, s_, -0.03, 0.11, rect(min(sgn * 0.06, sgn * (w / 2 - 0.08)), zz + 0.15, max(sgn * 0.06, sgn * (w / 2 - 0.08)), zz + hh * 0.45))
                K.relief('blue', px, py, c_, s_, -0.03, 0.11, rect(min(sgn * 0.06, sgn * (w / 2 - 0.08)), zz + hh * 0.55, max(sgn * 0.06, sgn * (w / 2 - 0.08)), zz + hh - 0.15))
            ro = rz(zz) + 0.0
            K.relief('w', cx + c_ * ro, cy + s_ * ro, c_, s_, -dp - 0.05, 0.35, rect(-w / 2 - 0.15, zz - 0.22, w / 2 + 0.15, zz + 0.01))
        else:
            K.relief('glass', px, py, c_, s_, -0.05, 0.03, rect(-w / 2, zz, w / 2, zz + hh))
            K.relief('wood', px, py, c_, s_, -0.04, 0.08, band_shape(0.0, w, w - 0.1, zz, zz + hh, 'rect', 0.0, -0.05))
            K.relief('wood', px, py, c_, s_, -0.03, 0.09, rect(-0.03, zz, 0.03, zz + hh))
            ro = rz(zz)
            K.relief('w', cx + c_ * ro, cy + s_ * ro, c_, s_, -dp - 0.05, 0.16, rect(-w / 2 - 0.08, zz - 0.12, w / 2 + 0.08, zz + 0.01))
    # a whitewashed step round the foot
    lathe(f'mill{k}Foot', WHITE, [((r0 + 0.45) * S, 0.0), ((r0 + 0.45) * S, 0.62 * S), ((r0 + 0.3) * S, 0.72 * S), (0.0, 0.72 * S)], PL.p(cx, cy, z0 - 0.5), segs=72)
    # the cap of thatch in courses, on its wooden ring
    zt = z0 + h
    rc, hc, nC = r1 + 0.5, 3.4, 7
    lathe(f'mill{k}Ring', ROLES['timber'], [((r1 + 0.12) * S, 0.0), ((r1 + 0.12) * S, 0.34 * S), (0.0, 0.34 * S)], PL.p(cx, cy, zt - 0.2), segs=72)
    prof = [((r1 - 0.3) * S, 0.0)]
    for i in range(nC):
        t0, t1 = i / nC, (i + 1) / nC
        ra, rb_ = rc * (1 - t0) ** 0.85, rc * (1 - t1) ** 0.85
        prof += [((ra + 0.25) * S, (hc * t0 - 0.12) * S), ((ra + 0.1) * S, (hc * t0 + 0.04) * S), (max(rb_, 0.02) * S, hc * t1 * S)]
    prof += [(0.0, (hc + 0.05) * S)]
    lathe(f'mill{k}Cap', ROLES['thatch'], prof, PL.p(cx, cy, zt + 0.1), segs=72)
    K.box('timber', cx - 0.07, cy - 0.07, cx + 0.07, cy + 0.07, zt + hc - 0.2, zt + hc + 0.75)
    K.blob('timber', cx, cy, zt + hc + 0.78, 0.13)
    # the sail wheel
    fx, fy = face
    tilt = math.radians(9.0)
    ax = Vector((fx * math.cos(tilt), fy * math.cos(tilt), math.sin(tilt)))
    hub = Vector((cx, cy, zt + 0.9)) + ax * (r1 + 1.0)
    e1 = Vector((-fy, fx, 0.0)).normalized()
    e2 = ax.cross(e1).normalized()

    def P(v):
        return PL.p(v.x, v.y, v.z)
    beam('timber', tuple(Vector((cx, cy, zt + 0.9)) + ax * 1.0), tuple(hub + ax * 0.5), 0.55, 0.55)
    lathe(f'mill{k}Hub', ROLES['timber'], [(0.0, 0.0), (0.42 * S, 0.0), (0.42 * S, 0.5 * S), (0.0, 0.62 * S)], (0, 0, 0), segs=16,
          matrix=Matrix.Translation(P(hub)) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    tip = hub + ax * 3.0
    beam('timber', tuple(hub), tuple(tip), 0.16, 0.16)
    n = 8
    Ls = 5.3
    ends = []
    for i in range(n):
        a = 2 * math.pi * i / n + 0.2 * k
        d = e1 * math.cos(a) + e2 * math.sin(a)
        p_end = hub + d * Ls
        beam('timber', tuple(hub + d * 0.3), tuple(p_end), 0.15, 0.15)
        ends.append((d, p_end))
        tube(f'mill{k}Stay{i}', ROLES['rope'], [P(tip), P(p_end)], 0.035 * S)
    for i in range(n):
        tube(f'mill{k}Rim{i}', ROLES['rope'], [P(ends[i][1]), P(ends[(i + 1) % n][1])], 0.04 * S)
    if sails == 'set':
        bm = K.bm('sail')
        for i in range(n):
            d, p_end = ends[i]
            q = ends[(i + 1) % n][1]
            c0 = hub + d * 1.2
            c2 = p_end + (q - p_end) * 0.42
            pts = [c0, p_end, c2]
            off = ax * 0.03
            add_prism(bm, [bm.verts.new(P(p - off)) for p in pts], [bm.verts.new(P(p + off)) for p in pts])
    elif sails == 'furled':
        for i in range(n):
            d, p_end = ends[i]
            tube(f'mill{k}Furl{i}', ROLES['sail'], [P(hub + d * 1.1 + ax * 0.08), P(hub + d * (Ls - 0.7) + ax * 0.08)], 0.17 * S)
    SPOTS.append((cx + math.cos(fa - 0.95) * 4.3, cy + math.sin(fa - 0.95) * 4.3, z0))


CX_, CY_ = 0.0, 0.0
CUTTERS = []
for k, (mx, my, fa_, sl) in enumerate(MILLS):
    windmill(k, mx, my, (math.sin(fa_), -math.cos(fa_)), sl)
stage('mills')


# ------------------------------------------------------------------ the donkey path down to Ammoudi
for (xa, ya, za), (xb, yb, zb_) in FLIGHTS:
    vx, vy = xb - xa, yb - ya
    Lf = math.hypot(vx, vy)
    ux, uy = vx / Lf, vy / Lf
    px, py = -uy, ux                                  # across the flight, to its left
    l0, l1 = 1.3, Lf - 1.3                           # the flight between its landings
    n = max(4, int(round((zb_ - za) / 0.24)))
    run = (l1 - l0) / n
    for i in range(n):
        s0 = l0 + i * run
        z_i = za + (zb_ - za) * (i + 1) / (n + 1)
        c0x, c0y = xa + ux * s0, ya + uy * s0
        c1x, c1y = xa + ux * (s0 + run), ya + uy * (s0 + run)
        q = lambda cx_, cy_, s: (cx_ + px * s * PATH_HW, cy_ + py * s * PATH_HW)
        zg = min(z_i - 0.8, min(Hm(*q(cx_, cy_, e)) for cx_, cy_ in ((c0x, c0y), (c1x, c1y)) for e in (-1, 1)) - 0.3)
        lo = [(*q(c0x, c0y, -1), zg), (*q(c1x, c1y, -1), zg), (*q(c1x, c1y, 1), zg), (*q(c0x, c0y, 1), zg)]
        p3('w', lo, [(a_, b_, z_i - 0.03) for a_, b_, _ in lo])
        lo2 = [(*q(c0x + ux * 0.07, c0y + uy * 0.07, -0.99), z_i - 0.03), (*q(c1x, c1y, -0.99), z_i - 0.03), (*q(c1x, c1y, 0.99), z_i - 0.03), (*q(c0x + ux * 0.07, c0y + uy * 0.07, 0.99), z_i - 0.03)]
        p3('stoneP', lo2, [(a_, b_, z_i + 0.02) for a_, b_, _ in lo2])
    # the parapet on the flight's downhill side: which side is downhill
    sgn = 1.0 if HSg(xa + ux * Lf / 2 + px * 2.5, ya + uy * Lf / 2 + py * 2.5) < HSg(xa + ux * Lf / 2 - px * 2.5, ya + uy * Lf / 2 - py * 2.5) else -1.0
    o_in, o_out = sgn * (PATH_HW - 0.02), sgn * (PATH_HW + 0.36)
    segs = 6
    for i in range(segs):
        s0, s1 = l0 - 1.0 + (l1 - l0 + 2.0) * i / segs, l0 - 1.0 + (l1 - l0 + 2.0) * (i + 1) / segs
        za_, zb2 = za + (zb_ - za) * s0 / Lf, za + (zb_ - za) * s1 / Lf
        A0, A1 = (xa + ux * s0 + px * o_in, ya + uy * s0 + py * o_in), (xa + ux * s0 + px * o_out, ya + uy * s0 + py * o_out)
        B0, B1 = (xa + ux * s1 + px * o_in, ya + uy * s1 + py * o_in), (xa + ux * s1 + px * o_out, ya + uy * s1 + py * o_out)
        zlo = min(Hm(*A1), Hm(*B1), za_ - 0.3, zb2 - 0.3) - 0.5
        p3('wb', [(*A0, za_ - 0.22), (*B0, zb2 - 0.22), (*B1, zb2 - 0.22), (*A1, za_ - 0.22)], [(*A0, za_ + 0.72), (*B0, zb2 + 0.72), (*B1, zb2 + 0.72), (*A1, za_ + 0.72)])
        # the retaining wall of rubble under it, battered out at its foot
        bat = 0.18 * max(0.0, min(za_, zb2) - zlo)
        A2 = (A1[0] + px * sgn * bat, A1[1] + py * sgn * bat)
        B2 = (B1[0] + px * sgn * bat, B1[1] + py * sgn * bat)
        p3('rubble', [(*A0, zlo), (*B0, zlo), (*B2, zlo), (*A2, zlo)], [(*A0, za_ - 0.22), (*B0, zb2 - 0.22), (*B1, zb2 - 0.22), (*A1, za_ - 0.22)])
    SPOTS.append((xa + ux * Lf * 0.5, ya + uy * Lf * 0.5, za + (zb_ - za) * 0.5))
for xn, yn, zn in NODES:
    zg = min(zn - 1.0, min(Hm(xn + ex, yn + ey) for ex in (-1.3, 1.3) for ey in (-1.3, 1.3)) - 0.3)
    K.box('rubble', xn - 1.3, yn - 1.3, xn + 1.3, yn + 1.3, zg, zn - 0.6)
    K.box('w', xn - 1.3, yn - 1.3, xn + 1.3, yn + 1.3, zn - 0.6, zn - 0.03)
    K.box('stoneP', xn - 1.27, yn - 1.27, xn + 1.27, yn + 1.27, zn - 0.03, zn + 0.02)
stage('path')


# ------------------------------------------------------------------ Ammoudi: the quay, the tavernas, the caiques
def coast_at(x):
    return float(coast(x))


TAV = [(-37.4, -33.2, 'w', 3.6), (-32.8, -29.0, 'ochre', 6.8), (-28.6, -25.0, 'w', 3.6)]
for i, (xa, xb, tone, ht) in enumerate(TAV):
    xm = (xa + xb) / 2
    yt = coast_at(xm) + 5.2
    hr = random.Random(300 + i)
    w = xb - xa
    ops = [(-w / 2 + 1.1, 1.05, QZ + 0.03, QZ + 2.15, 'rect', 'door', {'j': 'blue', 'step': False}),
           (0.55, 0.8, QZ + 0.95, QZ + 2.0, 'rect', 'win', {'j': 'blue', 'sh': 'open'})]
    if w > 4.3:
        ops.append((w / 2 - 0.8, 0.7, QZ + 0.95, QZ + 2.0, 'rect', 'win', {'j': 'blue', 'sh': 'open'}))
    if ht > 4:
        ops += [(-w / 4, 0.72, QZ + 4.35, QZ + 5.4, 'rect', 'win', {'j': 'blue', 'sh': 'closed'}), (w / 4, 0.72, QZ + 4.35, QZ + 5.4, 'rect', 'win', {'j': 'blue', 'sh': 'open'})]
    wall(tone, xm, yt, 0.0, -1.0, -w / 2, w / 2, QZ - 1.5, QZ + ht, TH, ops)
    K.box(tone, xa, yt + TH, xb, yt + 7.0, QZ - 1.5, QZ + ht)
    parapet('wb', xm, yt, 0.0, -1.0, -w / 2, w / 2, QZ + ht, h=0.75)
    # the pergola over the tables: posts, beams, a roof of cane
    yp = yt - 3.7
    for xpp in [xa + 0.25 + (w - 0.5) * q / 2 for q in range(3)]:
        K.box('timber', xpp - 0.09, yp - 0.09, xpp + 0.09, yp + 0.09, QZ, QZ + 2.65)
    K.box('timber', xa + 0.1, yp - 0.11, xb - 0.1, yp + 0.11, QZ + 2.6, QZ + 2.82)
    for q in range(5):
        xpp = xa + 0.25 + (w - 0.5) * q / 4
        K.box('timber', xpp - 0.06, yp - 0.2, xpp + 0.06, yt + 0.05, QZ + 2.82, QZ + 2.94)
    K.box('cane', xa + 0.05, yp - 0.3, xb - 0.05, yt - 0.02, QZ + 2.94, QZ + 3.02)
    # the tables and blue chairs on the quay
    for q in range(2):
        for r_ in range(2):
            tx, ty = xa + 1.1 + (w - 2.2) * q, yt - 1.3 - 1.9 * r_
            K.box('w', tx - 0.05, ty - 0.05, tx + 0.05, ty + 0.05, QZ, QZ + 0.72)
            K.box('w', tx - 0.42, ty - 0.42, tx + 0.42, ty + 0.42, QZ + 0.72, QZ + 0.78)
            for s in (-1, 1):
                cx_ = tx + s * 0.72
                K.box('blue', cx_ - 0.2, ty - 0.2, cx_ + 0.2, ty + 0.2, QZ + 0.42, QZ + 0.48)
                K.box('blue', cx_ + s * 0.17 - 0.03, ty - 0.2, cx_ + s * 0.17 + 0.03, ty + 0.2, QZ + 0.48, QZ + 0.95)
                for sy in (-1, 1):
                    K.box('blue', cx_ - 0.03, ty + sy * 0.16 - 0.03, cx_ + 0.03, ty + sy * 0.16 + 0.03, QZ, QZ + 0.42)
    SPOTS += [(xa + 0.6, yt - 4.4, QZ), (xb - 0.8, yt - 2.2, QZ)]
for xbo in (-36.0, -30.5, -25.0, -19.5):
    yb_ = coast_at(xbo) + 0.45
    lathe(f'bollard{xbo}', ROLES['iron'], [(0.0, 0.0), (0.16 * S, 0.0), (0.13 * S, 0.45 * S), (0.2 * S, 0.56 * S), (0.0, 0.64 * S)], PL.p(xbo, yb_, QZ - 0.05), segs=12, smooth=True)


def caique(cx, cy, heading, L=7.0, W=2.3, Dp=1.05, hull='hullW', band='hullB', cabin=True):
    """A fishing caique: its hull a shell of planking, the sheer rising to a tall stem, a band of colour along the
    gunwale, the wheelhouse aft, a mast; moored with her keel under the water."""
    ch, sh_ = math.cos(heading), math.sin(heading)

    def T(s, v, w):
        return (cx + s * ch - v * sh_, cy + s * sh_ + v * ch, w)
    n = 14
    secs = []
    for i in range(n + 1):
        s = -L / 2 + L * i / n
        t = (2 * s / L)
        tb = min(1.0, abs(t))
        hw = max(0.05, W / 2 * (1 - tb ** (2.6 if t > 0 else 3.4)) ** 0.55)
        ws = Dp + (0.45 * max(0.0, t) ** 2.0) + 0.12 * max(0.0, -t) ** 2.0
        secs.append((s, hw, ws))
    keel = -0.55

    def section(s, hw, ws, g):
        prof = [(-1.0, 1.0), (-0.97, 0.66), (-0.82, 0.34), (-0.5, 0.1), (0.0, 0.0), (0.5, 0.1), (0.82, 0.34), (0.97, 0.66), (1.0, 1.0)]
        return [(s, (hw - g) * a, keel + g + (ws - keel - g) * b) for a, b in prof]
    rings = []
    for s, hw, ws in secs:
        rings.append([T(*p) for p in section(s, hw, ws, 0.0) + section(s, max(0.03, hw - 0.08), ws, 0.08)[::-1]])
    loft(hull, rings)
    for e in (-1, 1):
        rings = []
        for s, hw, ws in secs:
            vo, vi = e * (hw + 0.02), e * max(0.0, hw - 0.06)
            rings.append([T(s, vo, ws + 0.02), T(s, vo * 0.99, ws - 0.2), T(s, vi, ws - 0.2), T(s, vi, ws + 0.02)])
        loft(band, rings)
    pts = [(s, 0.5 * max(0.0, hw - 0.1)) for s, hw, ws in secs if -L * 0.4 <= s <= L * 0.36]
    lo_ = [T(s, -v, Dp - 0.32) for s, v in pts] + [T(s, v, Dp - 0.32) for s, v in pts[::-1]]
    p3('deck', lo_, [(a, b, c + 0.08) for a, b, c in lo_])
    if cabin:
        s0, s1 = -L * 0.36, -L * 0.1
        bw = W * 0.32
        p3('hullW', [T(s0, -bw, Dp - 0.3), T(s1, -bw, Dp - 0.3), T(s1, bw, Dp - 0.3), T(s0, bw, Dp - 0.3)],
           [T(s0, -bw, Dp + 1.05), T(s1, -bw, Dp + 1.05), T(s1, bw, Dp + 1.05), T(s0, bw, Dp + 1.05)])
        p3(band, [T(s0 - 0.12, -bw - 0.12, Dp + 1.03), T(s1 + 0.12, -bw - 0.12, Dp + 1.03), T(s1 + 0.12, bw + 0.12, Dp + 1.03), T(s0 - 0.12, bw + 0.12, Dp + 1.03)],
           [T(s0 - 0.12, -bw - 0.12, Dp + 1.13), T(s1 + 0.12, -bw - 0.12, Dp + 1.13), T(s1 + 0.12, bw + 0.12, Dp + 1.13), T(s0 - 0.12, bw + 0.12, Dp + 1.13)])
        for e in (-1, 1):
            p3('glass', [T(s0 + 0.18, e * (bw + 0.01), Dp + 0.45), T(s1 - 0.18, e * (bw + 0.01), Dp + 0.45), T(s1 - 0.18, e * (bw + 0.04), Dp + 0.45), T(s0 + 0.18, e * (bw + 0.04), Dp + 0.45)],
               [T(s0 + 0.18, e * (bw + 0.01), Dp + 0.85), T(s1 - 0.18, e * (bw + 0.01), Dp + 0.85), T(s1 - 0.18, e * (bw + 0.04), Dp + 0.85), T(s0 + 0.18, e * (bw + 0.04), Dp + 0.85)])
    ms = L * 0.12
    p3('timber', [T(ms - 0.07, -0.07, Dp - 0.3), T(ms + 0.07, -0.07, Dp - 0.3), T(ms + 0.07, 0.07, Dp - 0.3), T(ms - 0.07, 0.07, Dp - 0.3)],
       [T(ms - 0.05, -0.05, Dp + 3.6), T(ms + 0.05, -0.05, Dp + 3.6), T(ms + 0.05, 0.05, Dp + 3.6), T(ms - 0.05, 0.05, Dp + 3.6)])
    p3(band, [T(L / 2 - 0.35, -0.06, Dp), T(L / 2 + 0.05, -0.06, Dp + 0.3), T(L / 2 + 0.05, 0.06, Dp + 0.3), T(L / 2 - 0.35, 0.06, Dp)],
       [T(L / 2 - 0.25, -0.06, Dp + 0.75), T(L / 2 + 0.12, -0.06, Dp + 0.85), T(L / 2 + 0.12, 0.06, Dp + 0.85), T(L / 2 - 0.25, 0.06, Dp + 0.75)])


def loft(role, rings):
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y, z in r] for r in rings]
    n = len(rings[0])
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


BOATS = [(-34.0, -3.8, 1.45, 'hullB', 'hullW', False), (-30.4, -4.3, 1.7, 'hullW', 'hullG', True),
         (-26.4, -3.9, 1.55, 'hullY', 'hullB', False), (-22.2, -4.2, 1.62, 'hullW', 'hullL', True)]
for bx, off, hd_, hc, bc, cab in BOATS:
    caique(bx, coast_at(bx) + off, hd_, hull=hc, band=bc, cabin=cab)
for bx, by, hd_, hc, bc in ((-9.0, -34.5, 0.4, 'hullW', 'hullB'), (14.0, -37.5, 2.9, 'hullB', 'hullW')):
    caique(bx, by, hd_, L=8.0, W=2.6, hull=hc, band=bc)
stage('ammoudi')


# ------------------------------------------------------------------ boulders at the cliffs' feet, scrub on the ridge
BOULD = []
brr = random.Random(91)
for k in range(700):
    x = brr.uniform(-56.0, 56.0)
    y = coast_at(x) + brr.uniform(-1.4, 0.8)
    if math.hypot(x, y) > R - 4.0 or (-40.0 < x < -11.5):
        continue
    if A_D(x, y) > 1.0 or A_D(x, y) < -1.6:
        continue
    rb = brr.uniform(0.3, 0.9)
    BOULD.append((PL.p(x, y, max(0.0, Hm(x, y)) + rb * 0.12), rb * S, brr.uniform(0.45, 0.75)))
for sg, zg, a, b in SCARS:                            # the talus fallen from the scars under the village
    if sg < -25.0:
        continue
    for k in range(400):
        x = brr.uniform(-12.0, 40.0)
        y = coast_at(x) + brr.uniform(-0.8, 1.6)
        if abs(math.atan2(x - 4.0, 8.0 - y) * 30.0 - sg) > 0.8 * a or math.hypot(x, y) > R - 4.0 or A_D(x, y) < -1.4:
            continue
        rb = brr.uniform(0.3, 0.75)
        BOULD.append((PL.p(x, y, max(0.0, Hm(x, y)) + rb * 0.15), rb * S, brr.uniform(0.5, 0.8)))
blob_cloud('boulders', cavity(material('stBoulder', '#615953', 0.9, vary='#766b62', vary_scale=1.0 / (0.8 * S), bump=0.5, bump_scale=1.0 / (0.25 * S)), 0.01, 0.5),
           BOULD, subdivisions=1)
for k in range(260):
    x, y = brr.uniform(-46.0, 40.0), brr.uniform(-6.0, 30.0)
    if math.hypot(x, y) > R - 6.0 or A_WC(x, y) > 0.2 or A_PATH(x, y) > 0.2 or A_VB(x, y) > 0.2 or A_LANE(x, y) > 0.2 or Hm(x, y) < 2.0:
        continue
    if any(math.hypot(x - mx, y - my) < 5.5 for mx, my, _, _ in MILLS):
        continue
    if -12.5 < x < 33.0 and y < YR + 15.0:
        continue
    zg = Hm(x, y)
    for q in range(3):
        K.blob('shrub', x + brr.uniform(-0.6, 0.6), y + brr.uniform(-0.6, 0.6), zg + 0.15, brr.uniform(0.35, 0.6), 0.7)
stage('scenery')

# ------------------------------------------------------------------ people
K.people(SPOTS, PL.people_scale(1.5), seed=1956)
stage('people')
ROLES['stoneP'] = GM[PATH]
K.build(ROLES, 'st')
wb = bpy.data.objects.get('stwb')
if wb is not None:
    mod = wb.modifiers.new('round', 'BEVEL')
    mod.width = 0.09 * S
    mod.segments = 2
    mod.limit_method = 'ANGLE'
stage('build')

R_ = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    if ob.type in ('MESH', 'CURVE'):
        ob.matrix_world = R_ @ ob.matrix_world
if CROP_BOX:
    _sc = bpy.context.scene
    _sc.render.use_border = True
    _sc.render.use_crop_to_border = True
    _sc.render.border_min_x, _sc.render.border_min_y, _sc.render.border_max_x, _sc.render.border_max_y = map(float, CROP_BOX.split(','))
render('santorini')

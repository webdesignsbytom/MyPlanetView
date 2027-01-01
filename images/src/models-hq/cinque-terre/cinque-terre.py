# Cinque Terre in the high-quality look (hq.py, parts.py), laid out in metres: Manarola, the village most pictured of
# the five, seen from the sea. Its tall, narrow tower houses in the Ligurian colours (ochre, lemon, salmon, terracotta,
# pink, peach, cream) stand packed on the dark rock spur running down into the sea, stepping up it row behind row:
# every window a real recess with its cream frame, stone sill, glass and glazing bars, and green louvred shutters
# (persiane) closed in the reveal or folded back on the wall; doors set back in stone surrounds with panelled leaves
# and a step; iron balconies on brackets; a string course over the ground floor, a cornice under the eaves; slate roofs
# laid in courses with ridge slates and chimneys under their little slate caps. To the left, the cove: the boat ramp
# running down into the water between the rocks, the fishermen's gozzi hauled up on it and in the little square above,
# behind its parapet; the main street running up the valley between the houses to the parish church of San Lorenzo on
# its piazza: its front of grey stone banded with white marble, the Gothic portal of stepped orders round the door and
# its carved lunette, the marble rose window with its ring of colonnettes, lancets, pilaster strips, the raking
# cornices on their corbels, the aisles' lean-to roofs and clerestory oculi; and across the piazza the bell tower, its
# stages divided by string courses, the clock, the belfry pierced by twin arched openings with its bells, the cornice
# and the slate cap laid in courses with balls at its corners and a cross. All round, the hills cut into dry-stone
# terraces, real stone walls stepping up the slope, the vines on low pergolas over their treads, olive groves in groups,
# macchia on the slopes; the cliffs of layered dark rock with ledges and boulders at their feet; the sea deep
# blue-green, matte, level with the base's top at the rim, with boats; people in the square, the street and the piazza.
# The ground is one piece with the base (ground_tile); the land comes down to the sea and to the rim inside the edge.
# Run: blender -b --factory-startup -P cinque-terre.py -- cinque-terre-1024.png 1024 cinque-terre.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np
import time
T0 = time.time()


def stage(what):
    print(f'STAGE {what} {time.time() - T0:.1f}s', flush=True)


_ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
CROP_BOX = _ARGS[4] if len(_ARGS) > 4 else ''                  # a part of the picture only, for close checks
FAST = (int(_ARGS[1]) if len(_ARGS) > 1 else 1024) < 600 and not CROP_BOX

setup(base=False)
BEFORE = set(bpy.data.objects)
S = 0.026                                             # metres to the tile's units
PL = Plan(S)
K = Kit(PL)
R = PL.reach                                          # the base's radius in metres
TURN = math.radians(-22.0)                            # the scene turned on the tile at the end
rng = random.Random(1338)


# ------------------------------------------------------------------ materials
def plaster(name, base, vary, rough=0.86, cav=0.5):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (2.5 * S), bump=0.1, bump_scale=1.0 / (0.25 * S)), 0.006, cav)


def stone(name, base, vary, rough=0.82, bump=0.16, cav=0.55):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (1.2 * S), bump=bump, bump_scale=1.0 / (0.2 * S)), 0.008, cav)


def slate(name, base, vary, axis):
    m = material(name, base, 0.6, vary=vary, vary_scale=1.0 / (1.6 * S), bump=0.12, bump_scale=1.0 / (0.18 * S))
    return cavity(banded(m, axis, 0.628 / (0.34 * S), strength=0.22), 0.005, 0.62)


def wood(name, base, vary):
    return material(name, base, 0.62, vary=vary, vary_scale=1.0 / (0.6 * S), bump=0.1, bump_scale=1.0 / (0.08 * S))


TONES = [('#e8b347', '#dca63c'), ('#f0cf6e', '#e5c260'), ('#e8917a', '#dc836c'), ('#cd5d43', '#c0523a'),
         ('#eba69c', '#df988e'), ('#f2b987', '#e6ab79'), ('#efdcac', '#e4cf9d'), ('#de7b4b', '#d16e42'),
         ('#e9c48e', '#ddb681'), ('#c6cf9b', '#b9c28e')]
ROLES = {f'w{k}': plaster(f'ctWall{k}', c, v) for k, (c, v) in enumerate(TONES)}
ROLES.update({
    'trim': plaster('ctTrim', '#f3ecdd', '#e9e1d0', rough=0.8, cav=0.6),
    'trimS': stone('ctTrimStone', '#c4bdaf', '#b6ae9f'),
    'glass': material('ctGlass', '#2c3c49', 0.3, vary='#3a4f60', vary_scale=1.0 / (1.5 * S)),
    'glassC': material('ctGlassChurch', '#2b3550', 0.3, vary='#3c3f62', vary_scale=1.0 / (0.8 * S)),
    'sash': material('ctSash', '#eeebe3', 0.6),
    'shut0': cavity(material('ctShutter', '#3e6c4a', 0.62, vary='#376343', vary_scale=1.0 / (3.0 * S)), 0.003, 0.6),
    'shut1': cavity(material('ctShutter2', '#50805a', 0.62, vary='#48774f', vary_scale=1.0 / (3.0 * S)), 0.003, 0.6),
    'shut2': cavity(material('ctShutter3', '#6c4b31', 0.62, vary='#5f412a', vary_scale=1.0 / (3.0 * S)), 0.003, 0.6),
    'door': wood('ctDoor', '#5c3d27', '#4d321f'),
    'doorG': wood('ctDoorGreen', '#355a41', '#2d4e38'),
    'iron': material('ctIron', '#2f2d2b', 0.45, metallic=0.5),
    'slX': slate('ctSlateX', '#6e7279', '#61656c', 'X'),
    'slY': slate('ctSlateY', '#6e7279', '#61656c', 'Y'),
    'ridge': stone('ctRidge', '#53565c', '#4a4d53', rough=0.6, bump=0.1),
    'cstone': cavity(ashlar('ctChurchStone', '#8f8b84', '#6b6862', '#86827b', 0.9, 0.45, S), 0.01, 0.5),
    'marble': stone('ctMarble', '#efece5', '#e4e0d8', rough=0.45, bump=0.06, cav=0.62),
    'tower': plaster('ctTower', '#ece6d8', '#e1dacb'),
    'bronze': material('ctBronze', '#8a6a3a', 0.35, metallic=0.85),
    'conc': stone('ctConcrete', '#b4aea2', '#a7a195', rough=0.9, bump=0.2),
    'timber': wood('ctTimber', '#6e5741', '#5f4b38'),
    'post': material('ctPost', '#8a7c66', 0.85, vary='#7a6d58', vary_scale=1.0 / (0.5 * S)),
    'trunk': material('ctTrunk', '#6d6152', 0.9, vary='#5a4f42', vary_scale=1.0 / (0.4 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)),
    'dry': cavity(rubble('ctParapet', '#8f8677', '#4f483f', 0.42, 0.26, S, vary='#a59c8c'), 0.01, 0.55),
    'hullW': material('ctHullWhite', '#f1efe9', 0.4),
    'hullB': material('ctHullBlue', '#2f63a3', 0.4),
    'hullL': material('ctHullSky', '#6fa7cf', 0.4),
    'hullG': material('ctHullGreen', '#3c7f57', 0.4),
    'hullY': material('ctHullYellow', '#e9c24a', 0.4),
    'deck': wood('ctBoatWood', '#a07850', '#8d6943'),
})
GM = [material('ctSea', '#1e6670', 0.58, vary='#1a5a68', vary_scale=1.0 / (9.0 * S), bump=0.05, bump_scale=1.0 / (1.2 * S)),
      material('ctSeaShallow', '#2b7a7c', 0.58, vary='#286f74', vary_scale=1.0 / (3.0 * S), bump=0.05, bump_scale=1.0 / (1.0 * S)),
      material('ctSurf', '#86bcb3', 0.62, vary='#9ccbc2', vary_scale=1.0 / (0.7 * S), bump=0.1, bump_scale=1.0 / (0.3 * S)),
      cavity(layered('ctRock', ['#4a443e', '#5a5249', '#403b36', '#655c51', '#4c4540'], scale=0.628 / (2.2 * S), distortion=3.0, rough=0.9,
                     bump=0.5, bump_scale=1.0 / (0.35 * S)), 0.02, 0.45),
      material('ctLedge', '#66694a', 0.92, vary='#58633f', vary_scale=1.0 / (1.5 * S), bump=0.45, bump_scale=1.0 / (0.3 * S)),
      cavity(rubble('ctDryStone', '#8d8474', '#4a443c', 0.45, 0.28, S, vary='#a39a89'), 0.01, 0.55),
      material('ctSoil', '#7e6448', 0.95, vary='#6f573f', vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.2 * S)),
      material('ctGrass', '#8a9850', 0.92, vary='#7c8b48', vary_scale=1.0 / (2.0 * S), bump=0.35, bump_scale=1.0 / (0.3 * S)),
      material('ctScrub', '#6b7944', 0.92, vary='#5e6c3c', vary_scale=1.0 / (2.5 * S), bump=0.4, bump_scale=1.0 / (0.35 * S)),
      stone('ctLane', '#a49b8e', '#968d80', rough=0.85, bump=0.2),
      cavity(rubble('ctSetts', '#b0a797', '#7c7469', 0.38, 0.38, S, vary='#a1988a'), 0.006, 0.6)]
DEEP, SHALLOW, FOAM, ROCK, LEDGE, DRY, SOIL, GRASS, SCRUB, LANE, SETT = range(11)
VINE_M = [material(f'ctVine{k}', c, 0.85, vary=v, vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.25 * S))
          for k, (c, v) in enumerate((('#6f9a3e', '#638c37'), ('#7da447', '#71963f'), ('#628c38', '#577e32')))]
OLIVE_M = [material(f'ctOlive{k}', c, 0.85, vary=v, vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.3 * S))
           for k, (c, v) in enumerate((('#7f8c5a', '#73804f'), ('#8f9a67', '#838e5c')))]
SHRUB_M = [material(f'ctShrub{k}', c, 0.88, vary=v, vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.3 * S))
           for k, (c, v) in enumerate((('#4f6a35', '#465f2f'), ('#5d7a3b', '#536e35')))]
BOULDER = cavity(material('ctBoulder', '#4e4842', 0.9, vary='#5d554c', vary_scale=1.0 / (0.8 * S), bump=0.5, bump_scale=1.0 / (0.25 * S)), 0.01, 0.5)


# ------------------------------------------------------------------ the lie of the land
def nsst(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def pn(x, y, f, s):
    """A smooth wavering field of about -1 to 1 (works on arrays and on numbers)."""
    return (np.sin(x * f + s) * np.cos(y * f * 0.87 - 1.3 * s) + 0.6 * np.sin((x * 0.71 - y * 1.13) * f * 1.9 + 2.3 * s)) / 1.6


def coast(x):
    """The shore's y at x: the sea lies on its south side. The spur runs out at x = 7, the cove cuts in at x = -16.5,
    the left headland's point at x = -43."""
    u = (x - 7.0) / 13.0
    return (-27.0 + 1.6 * np.sin(0.11 * x + 0.5) + 1.0 * np.sin(0.29 * x + 1.3) - 6.0 * np.exp(-((x + 43.0) / 10.0) ** 2)
            - 19.0 * np.exp(-np.abs(u) ** 2.6) + 13.0 * np.exp(-((x + 16.5) / 7.5) ** 4))


def coast_d(x, y):
    """About how far a point lies inland of the shore (negative out at sea)."""
    c = coast(x)
    dc = (coast(x + 0.05) - coast(x - 0.05)) / 0.1
    return (y - c) / np.sqrt(1.0 + dc * dc)


def box_w(x, y, x0, x1, y0, y1, soft=1.5):
    return nsst(x0 - soft, x0, x) * nsst(x1 + soft, x1, x) * nsst(y0 - soft, y0, y) * nsst(y1 + soft, y1, y)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1.0 - h) + a * h - k * h * (1.0 - h)


SQ = 2.6                                              # the harbour square's level
PZ = 9.2                                              # the church piazza's level
CF = 9.55                                             # the church's floor
# the valley floor up from the square, its half width and its middle line, by y
ZF = ([-60.0, -1.5, 11.0, 12.5, 42.0, 60.0], [SQ, SQ, 8.85, PZ, PZ, PZ + 8.0])
HWV = ([-60.0, -2.0, 0.5, 10.0, 12.8, 21.5, 23.0, 42.0, 48.0, 60.0], [8.5, 8.5, 3.6, 3.6, 13.75, 13.75, 9.5, 9.5, 3.5, 3.5])
XCV = ([-60.0, -2.0, 0.5, 10.0, 12.8, 21.5, 23.0, 60.0], [-17.5, -17.5, -15.3, -15.3, -16.75, -16.75, -15.0, -15.0])
FLATS = [(-26.0, -9.0, -12.8, -2.0), (-18.9, -11.7, -2.0, 12.8), (-30.5, -3.0, 12.8, 21.5), (-24.0, -6.0, 21.5, 41.5)]
TV = 2.0                                              # the terraces' rise
TR = 2.2                                              # the rock's beds


def land(X, Y):
    Rr = np.hypot(X, Y)
    D = coast_d(X, Y)
    Bg = (5.5 + 22.5 * nsst(-30.0, 24.0, Y) + 1.8 * np.sin(0.075 * X + 0.6) * nsst(-24.0, 6.0, Y)
          + 6.0 * np.exp(-((X + 45.0) / 11.0) ** 2 - ((Y + 14.0) / 13.0) ** 2))
    ws = nsst(15.0, 8.0, np.abs(X - 7.0)) * nsst(18.0, 8.0, Y)
    B1 = Bg + ws * np.maximum(0.0, 9.5 + 0.27 * (Y + 44.0) - Bg)          # the spur's ridge
    zf, hw, xc = np.interp(Y, *ZF), np.interp(Y, *HWV), np.interp(Y, *XCV)
    Bv = zf + 0.6 * np.maximum(0.0, np.abs(X - xc) - hw) ** 1.15
    B = B1 + nsst(-27.0, -20.0, Y) * (smin(B1, Bv, 1.5) - B1)             # the valley, the square, the piazza
    cove = np.exp(-((X + 16.5) / 8.0) ** 4) * nsst(-4.0, -10.0, Y)
    dcl = 5.6 + 0.6 * ws - 3.0 * cove                                       # how far the cliff runs in
    q = np.clip(D / dcl, 0.0, 1.0)
    E = nsst(R - 0.8, R - 10.0, Rr)                                        # down to the rim inside the edge
    Bc = B * E
    Hs = Bc * (1.0 - (1.0 - q) ** 2)
    # the rock's beds: a ledge where the cliff's face crosses each bed, the beds dipping a little
    wc = (D > 0.0) * (1.0 - nsst(dcl * 0.85, dcl + 1.2, D))
    zd = Hs + 0.05 * X + 0.6 * pn(X, Y, 0.15, 1.0)
    f = np.mod(zd / TR, 1.0)
    rock = TR * (nsst(0.32, 1.0, f) - f) * wc * nsst(0.25, 1.0, Hs) * (1.0 - nsst(Bc - 1.0, Bc - 0.15, Hs))
    # the village and its flat places; the terraces everywhere else above the cliffs
    spur = box_w(X, Y, -11.4, 25.5, -60.0, 14.5)
    left = np.maximum(box_w(X, Y, -40.0, -18.9, -2.5, 12.5), box_w(X, Y, -40.0, -26.5, -12.5, -2.5))
    fl = np.zeros_like(X)
    for x0, x1, y0, y1 in FLATS:
        fl = np.maximum(fl, box_w(X, Y, x0, x1, y0, y1, 1.0))
    V = np.maximum(np.maximum(spur, left), fl)
    wv = (1.0 - V) * nsst(dcl + 0.5, dcl + 3.5, D)
    f2 = np.mod(Hs / TV, 1.0)
    terr = TV * (nsst(0.76, 1.0, f2) - f2) * wv
    H = np.where(D > 0.0, Hs + rock + terr, 0.0)
    # the boat ramp's tongue running down into the cove
    wr = box_w(X, Y, -19.2, -13.8, -24.0, -12.6, 0.6)
    H = H + wr * (np.clip(SQ + (Y + 12.6) * 0.43, 0.0, None) - H)
    return dict(H=np.maximum(H, 0.0), Hs=Hs, D=D, wc=np.maximum(wc, wr), V=V, fl=fl, wv=wv)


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
Hm = Grid(land(_X, _Y)['H'], -60.0, GR)                # the ground's height in metres
_g = np.arange(-60.0, 60.25, 0.25)
_X, _Y = np.meshgrid(_g, _g)
_A = land(_X, _Y)
A_D, A_WC, A_V, A_FL, A_WV, A_HS = (Grid(_A[k], -60.0, 0.25) for k in ('D', 'wc', 'V', 'fl', 'wv', 'Hs'))
del _X, _Y, _A, _g
stage('fields')


def patch(x, y, k):
    """What a terrace grows here: 'vine' mostly, some olive groves, some left to grass."""
    p = float(pn(x, y, 0.055, 7.0)) + 0.35 * math.sin(k * 2.3 + x * 0.02)
    return 'olive' if p > 0.62 else ('grass' if p > 0.4 else 'vine')


def pick(z, nzl, x, y):
    xm, ym, zm = x / S, y / S, z / S
    r = math.hypot(xm, ym)
    if zm < 0.04:
        if r > R - 2.0:
            return DEEP
        d = A_D(xm, ym)
        return FOAM if d > -0.8 else (SHALLOW if d > -5.0 else DEEP)
    if r > R - 2.5:
        return SCRUB
    if A_WC(xm, ym) > 0.45:
        return LEDGE if nzl > 0.82 else ROCK
    if A_FL(xm, ym) > 0.5:
        return SETT if nzl > 0.8 else DRY
    if A_V(xm, ym) > 0.5:
        return LANE if nzl > 0.78 else DRY
    if A_WV(xm, ym) > 0.3:
        if nzl < 0.74:
            return DRY
        return GRASS if patch(xm, ym, int(A_HS(xm, ym) / TV)) == 'grass' else SOIL
    return SCRUB


ground = ground_tile(lambda x, y: Hm(x / S, y / S) * S, GM, pick, rings=200 if FAST else 520, segs=600 if FAST else 1560)
stage('ground')


# ------------------------------------------------------------------ walls with real openings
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
    """An opening's head from its left to its right side, springing at h1."""
    hw = w / 2
    if shape == 'rect':
        return [(uc - hw, h1), (uc + hw, h1)]
    if shape == 'seg':
        rise = 0.17 * w
        rr = (hw * hw + rise * rise) / (2 * rise)
        a0 = math.asin(hw / rr)
        return [(uc + rr * math.sin(-a0 + 2 * a0 * k / n), h1 + rise - rr + rr * math.cos(-a0 + 2 * a0 * k / n)) for k in range(n + 1)]
    if shape in ('round', 'circle'):
        return arc(uc, h1, hw, math.pi, 0.0, n)
    rad = 0.85 * w                                    # pointed: two arcs meeting at the apex
    ta = math.acos((hw - rad) / rad)
    m = max(3, n // 2)
    left = [(uc - hw + rad + rad * math.cos(math.pi + (ta - math.pi) * k / m), h1 + rad * math.sin(math.pi + (ta - math.pi) * k / m)) for k in range(m + 1)]
    return left + [(2 * uc - u, z) for u, z in reversed(left[:-1])]


def foot(uc, w, h0, shape, n=10):
    if shape == 'circle':
        return arc(uc, h0 + w / 2, w / 2, math.pi, 2 * math.pi, n)
    return [(uc - w / 2, h0), (uc + w / 2, h0)]


def lines(o):
    uc, w, h0, h1, shape = o[:5]
    n = 16 if shape == 'circle' else 10
    return foot(uc, w, h0, shape, n), head(uc, w, h1, shape, n)


def top_of(o):
    return max(z for _, z in lines(o)[1])


def outline(o, g=0.0):
    uc, w, h0, h1, shape = o[:5]
    if shape == 'circle':
        return tidy(foot(uc, w + 2 * g, h0 - g, 'circle', 16) + head(uc, w + 2 * g, h1, 'circle', 16)[::-1])
    return tidy(foot(uc, w + 2 * g, h0 - g, shape) + head(uc, w + 2 * g, h1 + (g if shape == 'rect' else 0.0), shape)[::-1])


def band_shape(uc, wo, wi, z0, h1, shape, up_o=0.0, up_i=0.0):
    """The U of a frame between two openings of one shape, open at its foot."""
    outer = head(uc, wo, h1 + up_o, shape)
    inner = head(uc, wi, h1 + up_i, shape)
    return tidy([(uc - wo / 2, z0)] + outer + [(uc + wo / 2, z0), (uc + wi / 2, z0)] + inner[::-1] + [(uc - wi / 2, z0)])


def ring_segs(role, x, y, nx, ny, uc, zc, r0, r1, d0, d1, n=28):
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n + 0.004
        K.relief(role, x, y, nx, ny, d0, d1, [(uc + r0 * math.cos(a0), zc + r0 * math.sin(a0)), (uc + r1 * math.cos(a0), zc + r1 * math.sin(a0)),
                                              (uc + r1 * math.cos(a1), zc + r1 * math.sin(a1)), (uc + r0 * math.cos(a1), zc + r0 * math.sin(a1))])


def disc(r, n=24, uc=0.0, zc=0.0):
    return [(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def louvre(z0, z1, d0, d1, pitch=0.15):
    """A louvred shutter seen side-on: its slats sloping out and down, each casting a line of shadow under it."""
    n = max(3, int((z1 - z0) / pitch))
    s = (z1 - z0) / n
    pts = [(d0, z0)]
    for k in range(n):
        zk = z0 + k * s
        pts += [(d1, zk), (d1 - 0.035, zk + 0.9 * s)]
    return pts + [(d1, z1), (d0, z1)]


def leaf(x, y, nx, ny, u0, u1, z0, z1, d0, d1, role):
    """A louvred shutter leaf from u0 to u1: its slats between stiles and rails."""
    px, py = at(x, y, nx, ny, (u0 + u1) / 2)
    K.side_prism(role, px, py, nx, ny, u1 - u0 - 0.1, louvre(z0 + 0.06, z1 - 0.06, d0, d1 - 0.012))
    K.relief(role, x, y, nx, ny, d0, d1, rect(u0, z0, u0 + 0.065, z1))
    K.relief(role, x, y, nx, ny, d0, d1, rect(u1 - 0.065, z0, u1, z1))
    K.relief(role, x, y, nx, ny, d0, d1, rect(u0 + 0.05, z0, u1 - 0.05, z0 + 0.075))
    K.relief(role, x, y, nx, ny, d0, d1, rect(u0 + 0.05, z1 - 0.075, u1 - 0.05, z1))


def frame(x, y, nx, ny, o, b, proud, role, sill=True, zbot=None):
    """An opening's surround standing proud of the wall, a hair outside the reveal, and its sill."""
    uc, w, h0, h1, shape = o[:5]
    if shape == 'circle':
        ring_segs(role, x, y, nx, ny, uc, h1, w / 2 + 0.01, w / 2 + b, -0.05, proud, 28)
        return
    z0 = h0 if zbot is None else zbot
    K.relief(role, x, y, nx, ny, -0.05, proud, band_shape(uc, w + 2 * b, w + 0.02, z0, h1, shape, b if shape == 'rect' else 0.0, 0.01 if shape == 'rect' else 0.0))
    if sill:
        K.relief('trimS', x, y, nx, ny, -0.05, proud + 0.14, rect(uc - w / 2 - b - 0.09, h0 - 0.17, uc + w / 2 + b + 0.09, h0 + 0.02))


def fill(x, y, nx, ny, t, o):
    """What stands in an opening, set back in it, and its surround on the wall."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    Rl = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    a, b = uc - w / 2, uc + w / 2
    bk = -t
    fr = opt.get('frame', 'trim')
    top = top_of(o)
    if kind in ('win', 'balc'):
        bw = opt.get('b', 0.14)
        frame(x, y, nx, ny, o, bw, opt.get('proud', 0.06), fr, sill=kind == 'win')
        Rl('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        Rl('sash', bk - 0.01, bk + 0.09, rect(uc - 0.04, h0 - 0.02, uc + 0.04, h1 + 0.02))
        zm = h0 + 0.62 * (h1 - h0)
        Rl('sash', bk - 0.01, bk + 0.09, rect(a - 0.02, zm - 0.035, b + 0.02, zm + 0.035))
        Rl('sash', bk - 0.02, bk + 0.07, band_shape(uc, w + 0.04, w - 0.1, h0 - 0.02, h1, shape, 0.02, -0.05 if shape == 'rect' else 0.0))
        if kind == 'win':
            Rl('sash', bk - 0.02, bk + 0.07, rect(a - 0.02, h0 - 0.02, b + 0.02, h0 + 0.05))
        sh, role = opt.get('sh'), opt.get('shr', 'shut0')
        if sh == 'half':
            sh = 'left' if (int(uc * 7.0 + h0 * 3.0) % 2) else 'right'
        if sh in ('closed', 'left', 'right'):                     # leaves shut in the outer part of the reveal
            for s0, s1, side in ((a - 0.02, uc, 'left'), (uc, b + 0.02, 'right')):
                if sh == 'closed' or sh == side:
                    leaf(x, y, nx, ny, s0, s1, h0 - 0.02, h1 + 0.02, -0.17, -0.05, role)
        if sh in ('open', 'left', 'right'):                        # leaves folded back flat on the wall
            for s0, s1, side in ((a - bw - 0.04 - w / 2, a - bw - 0.04, 'right'), (b + bw + 0.04, b + bw + 0.04 + w / 2, 'left')):
                if sh == 'open' or sh == side:
                    leaf(x, y, nx, ny, s0, s1, h0 - 0.02, h1 + 0.02, -0.02, 0.07, role)
        hw = w / 2 + bw + 0.2
        tz = top + (bw if shape == 'rect' else 0.0)
        if opt.get('hood') == 'cornice':
            Rl(fr, -0.05, opt.get('proud', 0.06) + 0.2, rect(uc - hw, tz + 0.03, uc + hw, tz + 0.24))
            Rl(fr, -0.05, opt.get('proud', 0.06) + 0.1, rect(uc - hw + 0.1, tz - 0.02, uc + hw - 0.1, tz + 0.05))
        elif opt.get('hood') == 'pediment':
            Rl(fr, -0.05, opt.get('proud', 0.06) + 0.18, [(uc - hw, tz + 0.03), (uc + hw, tz + 0.03), (uc + hw, tz + 0.16), (uc, tz + 0.16 + hw * 0.38), (uc - hw, tz + 0.16)])
        if kind == 'balc':
            dep = 0.72
            Rl('trimS', -0.05, dep, rect(a - 0.38, h0 - 0.2, b + 0.38, h0 - 0.04))
            for u in (a - 0.22, b + 0.22):
                px, py = at(x, y, nx, ny, u)
                K.side_prism('trimS', px, py, nx, ny, 0.16, [(-0.05, h0 - 0.62), (0.07, h0 - 0.62), (dep * 0.8, h0 - 0.19), (-0.05, h0 - 0.19)])
            Rl('iron', dep - 0.07, dep - 0.01, rect(a - 0.36, h0 + 0.86, b + 0.36, h0 + 0.93))
            Rl('iron', dep - 0.07, dep - 0.01, rect(a - 0.36, h0 + 0.1, b + 0.36, h0 + 0.15))
            n = max(4, int((w + 0.72) / 0.13))
            for k in range(n + 1):
                u = a - 0.34 + (w + 0.68) * k / n
                Rl('iron', dep - 0.06, dep - 0.02, rect(u - 0.017, h0 - 0.05, u + 0.017, h0 + 0.88))
            for u in (a - 0.35, b + 0.35):
                px, py = at(x, y, nx, ny, u)
                K.side_prism('iron', px, py, nx, ny, 0.05, [(-0.03, h0 + 0.86), (dep - 0.02, h0 + 0.86), (dep - 0.02, h0 + 0.93), (-0.03, h0 + 0.93)])
                for dd in (0.22, 0.45):
                    K.side_prism('iron', px, py, nx, ny, 0.035, [(dd, h0 - 0.05), (dd + 0.035, h0 - 0.05), (dd + 0.035, h0 + 0.88), (dd, h0 + 0.88)])
    elif kind == 'door':
        frame(x, y, nx, ny, o, opt.get('b', 0.2), opt.get('proud', 0.08), opt.get('frame', 'trimS'), sill=False, zbot=h0 - 0.1)
        dm = opt.get('door', 'door')
        Rl(dm, bk - 0.03, bk + 0.05, outline(o, 0.02))
        if shape != 'rect':
            Rl('glass', bk + 0.02, bk + 0.07, tidy(head(uc, w - 0.14, h1, shape) + [(uc + w / 2 - 0.07, h1 - 0.02), (uc - w / 2 + 0.07, h1 - 0.02)]))
            Rl(dm, bk - 0.01, bk + 0.1, rect(a, h1 - 0.1, b, h1 + 0.02))
        hh = h1 - h0
        for s in (-1, 1):
            u0, u1 = sorted((uc + s * 0.07, uc + s * (w / 2 - 0.1)))
            Rl(dm, bk - 0.02, bk + 0.1, rect(u0, h0 + 0.16, u1, h0 + 0.44 * hh))
            Rl(dm, bk - 0.02, bk + 0.1, rect(u0, h0 + 0.53 * hh, u1, h1 - 0.18))
        Rl('trimS', bk - 0.05, 0.32, rect(a - 0.24, h0 - 0.2, b + 0.24, h0 + 0.02))
    elif kind in ('lancet', 'slit', 'oculus'):
        frame(x, y, nx, ny, o, opt.get('b', 0.2), opt.get('proud', 0.1), opt.get('frame', 'marble'), sill=shape != 'circle')
        Rl(opt.get('glass', 'glassC'), bk - 0.03, bk + 0.03, outline(o, 0.02))
        if kind == 'lancet':
            Rl('marble', bk - 0.02, bk + 0.12, rect(uc - 0.05, h0, uc + 0.05, h1 + 0.2))
    elif kind == 'bell':
        frame(x, y, nx, ny, o, 0.18, 0.08, 'trimS', sill=True)
        for u in (a - 0.12, b - 0.06):                            # the imposts the arch springs from
            Rl('trimS', -0.05, 0.12, rect(u, h1 - 0.18, u + 0.18, h1))


def wall(role, x, y, nx, ny, lo, hi, zb, zt, t, cols):
    """A wall's face from u = lo to hi and zb to zt: a skin t thick in front of the core, pierced right through by its
    openings in columns [(A, B, openings)], the core showing at the back of each, the reveals between."""
    d0 = -t - 0.05

    def piece(poly):
        poly = tidy(poly)
        if len(poly) >= 3 and abs(parea(poly)) > 1e-4:
            K.relief(role, x, y, nx, ny, d0, 0.0, poly)
    cur = lo
    for A, B, ops in sorted(cols, key=lambda c: c[0]):
        A, B = max(A, lo), min(B, hi)
        if A > cur + 1e-4:
            piece(rect(cur, zb, A, zt))
        prev = [(A, zb), (B, zb)]
        for o in sorted(ops, key=lambda o: o[2]):
            lower, upper = lines(o)
            piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, lower[-1][1])] + lower[::-1] + [(A, lower[0][1])])
            if lower[0][0] > A + 1e-4:
                piece(rect(A, lower[0][1], lower[0][0], upper[0][1]))
            if lower[-1][0] < B - 1e-4:
                piece(rect(lower[-1][0], lower[-1][1], B, upper[-1][1]))
            prev = upper
        piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, zt), (A, zt)])
        cur = B
    if hi > cur + 1e-4:
        piece(rect(cur, zb, hi, zt))
    for A, B, ops in cols:
        for o in ops:
            fill(x, y, nx, ny, t, o)


# ------------------------------------------------------------------ roofs in courses of slate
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


def beam(role, a, b, w, h):
    """A bar of w x h from a to b (plan metres with z), its h kept upright."""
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


def roof_gable(role, x0, y0, x1, y1, zt, along, pitch=21.0, ov=0.4, ovg=0.25, th=0.2, course=0.5, lip=0.07, wall_role=None):
    """A pitched roof of slates in courses, each course's foot standing proud, over walls stopping at zt; the gable
    ends' walls under it and ridge slates along its top. along: the ridge's axis. Returns the ridge's height."""
    tp = math.tan(math.radians(pitch))
    p0, p1, a0, a1 = (y0, y1, x0, x1) if along == 'x' else (x0, x1, y0, y1)
    m, half = (p0 + p1) / 2, (p1 - p0) / 2
    zu = zt - 0.04
    z_e, z_r = zu - ov * tp, zu + half * tp
    n = max(2, round((half + ov) / course))
    shell = coursed_profile(p0 - ov, p1 + ov, z_e + th, m, z_r + th, n, lip) + [(p1 + ov, z_e), (m, z_r), (p0 - ov, z_e)]
    prism = K.prism_x if along == 'x' else K.prism_y
    prism(role, a0 - ovg, a1 + ovg, shell)
    if wall_role:
        prism(wall_role, a0 + 0.02, a1 - 0.02, [(p0 + 0.02, zt - 0.2), (p1 - 0.02, zt - 0.2), (p1 - 0.02, zu + 0.06), (m, z_r + 0.06), (p0 + 0.02, zu + 0.06)])
    zr = z_r + th
    prism('ridge', a0 - ovg - 0.04, a1 + ovg + 0.04, [(m - 0.17, zr - 0.08), (m + 0.17, zr - 0.08), (m + 0.1, zr + 0.11), (m - 0.1, zr + 0.11)])
    return zr


def roof_hip(role, x0, y0, x1, y1, zt, pitch=22.0, ov=0.4, course=0.5, lip=0.07):
    """A hipped roof in courses, each a ring standing proud of the one above, ridge slates up its hips and along its top."""
    tp = math.tan(math.radians(pitch))
    X0, Y0, X1, Y1 = x0 - ov, y0 - ov, x1 + ov, y1 + ov
    hm = min(X1 - X0, Y1 - Y0) / 2
    z_e = zt - 0.04 - ov * tp
    n = max(2, round(hm / course))

    def rr(i, z):
        return [(X0 + i, Y0 + i, z), (X1 - i, Y0 + i, z), (X1 - i, Y1 - i, z), (X0 + i, Y1 - i, z)]
    for k in range(n):
        i0, i1 = hm * k / n, min(hm * (k + 1) / n, hm - 0.03)
        loft(role, [rr(i0, z_e + i0 * tp - 0.05), rr(i0, z_e + i0 * tp + lip), rr(i1, z_e + i1 * tp)])
    zr = z_e + (hm - 0.03) * tp
    cx0, cy0, cx1, cy1 = X0 + hm, Y0 + hm, X1 - hm, Y1 - hm
    for (ex, ey), (qx, qy) in (((X0, Y0), (cx0, cy0)), ((X1, Y0), (cx1, cy0)), ((X1, Y1), (cx1, cy1)), ((X0, Y1), (cx0, cy1))):
        beam('ridge', (ex, ey, z_e + lip + 0.05), (qx, qy, zr + 0.07), 0.28, 0.18)
    if abs(cx1 - cx0) + abs(cy1 - cy0) > 0.1:
        beam('ridge', (cx0, cy0, zr + 0.07), (cx1, cy1, zr + 0.07), 0.32, 0.2)
    return zr


def roof_lean(role, x_lo, x_hi, y0, y1, z_lo, z_hi, ov=0.4, th=0.2, course=0.5, lip=0.07):
    """A lean-to roof of slates in courses along y, falling from x_hi (against a wall) to x_lo."""
    run = x_hi - x_lo
    tp = (z_hi - z_lo) / abs(run)
    s = 1.0 if run > 0 else -1.0
    a0, z0 = x_lo - s * ov, z_lo - ov * tp
    n = max(2, round((abs(run) + ov) / course))
    top = [(a0, z0 + th)]
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        top += [(a0 + (x_hi - a0) * t0, z0 + (z_hi - z0) * t0 + th + lip), (a0 + (x_hi - a0) * t1, z0 + (z_hi - z0) * t1 + th)]
    K.prism_y(role, y0, y1, top + [(x_hi, z_hi), (a0, z0)])


def chimney(x, y, z0, h, role):
    K.box(role, x - 0.36, y - 0.28, x + 0.36, y + 0.28, z0, z0 + h)
    K.box('trim', x - 0.44, y - 0.36, x + 0.44, y + 0.36, z0 + h - 0.1, z0 + h + 0.06)
    for s in (-1, 1):
        K.box(role, x + s * 0.3 - 0.06, y - 0.06, x + s * 0.3 + 0.06, y + 0.06, z0 + h + 0.03, z0 + h + 0.38)
    K.prism_x('slX', x - 0.52, x + 0.52, [(y - 0.46, z0 + h + 0.35), (y + 0.46, z0 + h + 0.35), (y + 0.46, z0 + h + 0.43), (y, z0 + h + 0.66), (y - 0.46, z0 + h + 0.43)])


# ------------------------------------------------------------------ the tower houses
SH = 3.0                                               # a storey
TH = 0.4                                               # the walls' thickness at the openings
HOUSES = []                                            # (x0, y0, x1, y1, zt)


def columns(L, n_min=1):
    n = max(n_min, int((L + 0.4) / 2.45))
    return [-L / 2 + L * (i + 0.5) / n for i in range(n)], L / n


def house(x0, y0, x1, y1, nst, seed, tone, hide=None):
    """A tower house: walls of plaster on a core, its south and west faces pierced by real openings in columns,
    floor by floor; string course, cornice, a slate roof in courses, chimneys. hide: (ya, yb, z) where the house to its
    west covers its west face up to z."""
    hr = random.Random(seed)
    zj = hr.uniform(-0.14, 0.14)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    gfront = [Hm(x, y0 - 0.15) for x in (x0 + 0.3, xm, x1 - 0.3)]
    gs = [Hm(x, y) for x in (x0, xm, x1) for y in (y0, ym, y1)] + gfront
    z0 = min(gfront) + 0.08 + zj
    zb = min(gs) - 1.3
    nst = max(nst, math.ceil((max(gs) + 2.0 * SH - z0) / SH))
    nst = min(nst, 8)
    zt = z0 + nst * SH + 0.35
    role = f'w{tone}'
    fr = 'trimS' if tone in (6, 8) else 'trim'
    shr = hr.choice(('shut0', 'shut0', 'shut0', 'shut1', 'shut1', 'shut2'))
    style = hr.choice(('closed', 'closed', 'open', 'open', 'mix'))
    hood = 'cornice' if hr.random() < 0.3 else ('pediment' if hr.random() < 0.12 else None)
    quoins = style == 'closed' and hr.random() < 0.45

    def wopt(k):
        sh = style if style != 'mix' else hr.choice(('closed', 'open', 'half', None))
        if style != 'mix' and hr.random() < 0.18:
            sh = hr.choice((None, 'closed')) if quoins else hr.choice(('half', None, 'closed', 'open'))
        return {'sh': sh, 'shr': shr, 'frame': fr, 'hood': hood if k > 0 else None}

    t = TH
    # the south face
    Ls = x1 - x0
    ucs, pitch = columns(Ls)
    door_i = -1
    g_lane = [Hm(xm + u, y0 - 1.2) for u in ucs]
    lane_ok = [abs(g - z0) < 0.9 and float(A_D(xm + u, y0 - 1.6)) > 7.5 for u, g in zip(ucs, g_lane)]
    if any(lane_ok):
        door_i = max((i for i in range(len(ucs)) if lane_ok[i]), key=lambda i: -abs(ucs[i]))
    balc = hr.random() < 0.4
    cols = []
    for i, uc in enumerate(ucs):
        ops = []
        half = min(0.95, pitch / 2 - 0.02)
        for k in range(nst):
            z = z0 + k * SH
            if k == 0 and i == door_i:
                shape = hr.choice(('rect', 'rect', 'seg'))
                ops.append((uc, 1.15, z + 0.0, z + 2.35, shape, 'door', {'door': hr.choice(('door', 'doorG')), 'frame': 'trimS'}))
                continue
            if Hm(xm + uc, y0 - 0.15) > z + 0.6:
                continue
            o = wopt(k)
            if pitch < 2.28 and o['sh'] in ('open', 'half'):
                o['sh'] = 'closed'
            if balc and k >= 1 and k < nst - 1 and hr.random() < 0.3:
                ops.append((uc, 1.0, z + 0.16, z + 2.4, 'rect', 'balc', o))
            else:
                ops.append((uc, 0.9, z + 0.95, z + 2.35, 'rect', 'win', o))
        cols.append((uc - half, uc + half, ops))
    wall(role, xm, y0, 0.0, -1.0, -Ls / 2 - 0.01, Ls / 2, zb, zt, t, cols)
    # the west face, between the south skin and the back
    ya, yb = y0 + t + 0.02, y1
    fyw, Lw = (ya + yb) / 2, yb - ya
    ucs, pitch = columns(Lw)
    cols = []
    for uc in ucs:
        ops = []
        yy = fyw - uc
        half = min(0.95, pitch / 2 - 0.02)
        gw = Hm(x0 - 0.15, yy)
        for k in range(nst):
            z = z0 + k * SH
            if hide and hide[0] - 0.5 < yy < hide[1] + 0.5 and z + 2.6 < hide[2] + 0.4:
                continue
            if gw > z - 0.45 and gw < z + 0.75 and k == max(0, math.floor((gw - z0 + 0.45) / SH)) and hr.random() < 0.6:
                ops.append((uc, 1.1, max(z, gw) + 0.03, z + 2.35, 'rect', 'door', {'door': hr.choice(('door', 'doorG')), 'frame': 'trimS'}))
                continue
            if gw > z + 0.55:
                continue
            o = wopt(k)
            if pitch < 2.28 and o['sh'] in ('open', 'half'):
                o['sh'] = 'closed'
            ops.append((uc, 0.9, z + 0.95, z + 2.35, 'rect', 'win', o))
        if ops:
            cols.append((uc - half, uc + half, ops))
    wall(role, x0, fyw, -1.0, 0.0, -Lw / 2, Lw / 2, zb, zt, t, cols)
    K.box(role, x0 + t, y0 + t, x1 - 0.01, y1 - 0.01, zb, zt - 0.03)
    # string course, quoins, the cornice under the eaves
    ol = [(x0 + 0.05, y0 + 0.05), (x1 - 0.05, y0 + 0.05), (x1 - 0.05, y1 - 0.05), (x0 + 0.05, y1 - 0.05)]
    K.band(fr, ol, z0 + SH - 0.1, z0 + SH + 0.1, 0.12)
    if quoins:
        for u in (-Ls / 2, Ls / 2 - 0.42):
            K.relief(fr, xm, y0, 0.0, -1.0, -0.05, 0.05, rect(u, z0 + SH + 0.1, u + 0.42, zt - 0.45))
    K.band(fr, ol, zt - 0.45, zt - 0.24, 0.13)
    K.band(fr, ol, zt - 0.25, zt + 0.02, 0.26)
    # the roof
    sl = hr.random()
    if sl < 0.2:
        zr = roof_hip('slX', x0, y0, x1, y1, zt)
    elif sl < 0.6:
        zr = roof_gable('slX', x0, y0, x1, y1, zt, 'x', pitch=hr.uniform(19.0, 23.0), wall_role=role)
    else:
        zr = roof_gable('slY', x0, y0, x1, y1, zt, 'y', pitch=hr.uniform(19.0, 23.0), wall_role=role)
    for _ in range(hr.choice((1, 1, 2))):
        cx, cy = hr.uniform(x0 + 0.9, x1 - 0.9), hr.uniform(y0 + 1.5, y1 - 1.2)
        chimney(cx, cy, zr - 1.6, 2.4, role)
    HOUSES.append((x0, y0, x1, y1, zt))
    return zt


# ------------------------------------------------------------------ where the houses go
def flat_hit(x0, y0, x1, y1, m=0.3):
    return any(x0 < b + m and a - m < x1 and y0 < d + m and c - m < y1 for a, b, c, d in FLATS)


TOWER = (-27.4, 16.8)


def fits(x0, y0, x1, y1, zone):
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1), ((x0 + x1) / 2, y0)):
        if math.hypot(x, y) > R - 4.0 or float(A_D(x, y)) < 3.4 or not zone(x, y):
            return False
    return not flat_hit(x0, y0, x1, y1)


def free(x0, y0, x1, y1):
    return not any(x0 < b - 0.3 and a + 0.3 < x1 and y0 < d - 0.3 and c + 0.3 < y1 for a, c, b, d, _ in HOUSES)


hr0 = random.Random(77)
spur_zone = lambda x, y: -11.4 <= x <= 25.5 and y <= (14.0 if x > -2.5 else 10.5)
left_zone = lambda x, y: -40.0 <= x <= -19.0 and (-2.5 <= y <= 12.4 or (x <= -26.5 and -12.5 <= y <= -2.5))
last_tone = -1


def new_tone():
    global last_tone
    t = hr0.randrange(len(TONES))
    while t == last_tone:
        t = hr0.randrange(len(TONES))
    last_tone = t
    return t


for row, y_row in enumerate([-41.5 + 9.2 * k for k in range(6)]):
    x, prev = -11.4, None
    while x < 25.5:
        w, d = hr0.uniform(4.6, 6.3), hr0.uniform(7.0, 7.8)
        yj = y_row + hr0.uniform(-0.5, 0.5)
        if prev and abs(yj - prev[1]) < 0.15:
            yj += 0.3
        placed = False
        for ww in (w, 4.0):
            if fits(x, yj, x + ww, yj + d, spur_zone) and free(x, yj, x + ww, yj + d):
                nst = hr0.choice((5, 5, 6)) if row < 2 else hr0.choice((4, 4, 5))
                hide = (prev[1], prev[3], prev[4]) if prev and abs(prev[2] - x - 0.2) < 0.01 else None
                zt = house(x, yj, x + ww, yj + d, nst, 500 + 31 * row + int(x * 3), new_tone(), hide)
                prev = (x, yj, x + ww, yj + d, zt)
                x = x + ww - 0.2 if hr0.random() > 0.12 else x + ww + 1.3
                placed = True
                break
        if not placed:
            x += 0.8
            prev = None
for row, y_row in enumerate([-12.5 + 7.9 * k for k in range(4)]):
    x, prev = -40.0, None
    while x < -19.1:
        w, d = hr0.uniform(5.2, 6.4), hr0.uniform(6.6, 7.4)
        yj = y_row + hr0.uniform(-0.5, 0.5)
        x1 = min(x + w, -19.05)
        if x1 - x < 3.8:
            break
        if fits(x, yj, x1, yj + d, left_zone) and free(x, yj, x1, yj + d):
            hide = (prev[1], prev[3], prev[4]) if prev and abs(prev[2] - x - 0.2) < 0.01 else None
            zt = house(x, yj, x1, yj + d, hr0.choice((3, 4, 4)), 900 + 31 * row + int(-x * 3), new_tone(), hide)
            prev = (x, yj, x1, yj + d, zt)
            x = x1 - 0.2
        else:
            x += 0.8
            prev = None
print('HOUSES', len(HOUSES))
stage('houses')


# ------------------------------------------------------------------ San Lorenzo: the front, banded, its portal and rose
CX, CY = -15.0, 22.0                                    # the front's middle and its face
NAVE, AISLE, CBACK = 4.6, 8.0, 40.0                     # half widths of the nave and of the whole front; the back wall
ZA, ZL, ZN = 7.2, 8.9, 12.2                             # above the floor: the aisles' eaves, their roofs' tops, the nave's eaves
ZP = ZN + NAVE * math.tan(math.radians(29.4))           # the gable's apex
FT = 0.9                                                # the front's thickness at its openings


def clip_poly(poly, clip):
    """Sutherland-Hodgman: poly cut to the convex polygon clip (both counter-clockwise (u, z) lists)."""
    out = poly
    for k in range(len(clip)):
        a, b = clip[k], clip[(k + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            break

        def inside(p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0.0

        def cut(p, q):
            dx, dy = q[0] - p[0], q[1] - p[1]
            ex, ey = b[0] - a[0], b[1] - a[1]
            den = dx * ey - dy * ex
            s_ = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / den
            return (p[0] + dx * s_, p[1] + dy * s_)
        for i in range(len(inp)):
            p, q = inp[i - 1], inp[i]
            if inside(q):
                if not inside(p):
                    out.append(cut(p, q))
                out.append(q)
            elif inside(p):
                out.append(cut(p, q))
    return out


def F(role, d0, d1, prof):
    K.relief(role, CX, CY, 0.0, -1.0, d0, d1, prof)


PORTAL = (0.0, 2.7, CF - 0.03, CF + 3.7, 'pointed', 'portal')
LANCETS = [(-6.3, 0.75, CF + 3.0, CF + 4.8, 'pointed', 'lancet'), (6.3, 0.75, CF + 3.0, CF + 4.8, 'pointed', 'lancet')]
RR = 1.55                                              # the rose's radius
ROSE = (0.0, 2 * RR, CF + 9.8 - RR, CF + 9.8, 'circle', 'oculusR')
zb_c = CF - 2.0
wall('cstone', CX, CY, 0.0, -1.0, -AISLE, AISLE, zb_c, CF + ZA, FT, [(-2.3, 2.3, [PORTAL])] + [(o[0] - 0.7, o[0] + 0.7, [o]) for o in LANCETS])
wall('cstone', CX, CY, 0.0, -1.0, -NAVE, NAVE, CF + ZA - 0.02, CF + ZN, FT, [(-2.1, 2.1, [ROSE])])
for s in (-1, 1):
    F('cstone', -FT - 0.05, 0.0, [(s * AISLE, CF + ZA - 0.02), (s * (NAVE - 0.05), CF + ZA - 0.02), (s * (NAVE - 0.05), CF + ZL)][::s])
F('cstone', -FT - 0.05, 0.0, [(-NAVE, CF + ZN - 0.02), (NAVE, CF + ZN - 0.02), (0.0, CF + ZP)])
# the white marble bands across the grey stone, stopping at the openings
SECTIONS = [[(-AISLE, CF + 0.75), (AISLE, CF + 0.75), (AISLE, CF + ZA - 0.18), (-AISLE, CF + ZA - 0.18)],
            [(-NAVE, CF + ZA + 0.12), (NAVE, CF + ZA + 0.12), (NAVE, CF + ZN - 0.2), (-NAVE, CF + ZN - 0.2)],
            [(-AISLE, CF + ZA + 0.12), (-NAVE, CF + ZA + 0.12), (-NAVE, CF + ZL - 0.12)], [(NAVE, CF + ZA + 0.12), (AISLE, CF + ZA + 0.12), (NAVE, CF + ZL - 0.12)],
            [(-NAVE + 0.3, CF + ZN + 0.15), (NAVE - 0.3, CF + ZN + 0.15), (0.0, CF + ZP - 0.28)]]
HOLES = [(-2.75, 2.75, CF - 0.1, CF + 6.4), (-6.95, -5.65, CF + 2.75, CF + 5.75), (5.65, 6.95, CF + 2.75, CF + 5.75), (-2.05, 2.05, CF + 7.7, CF + 11.95)]
for zs in [CF + 1.2 + 1.1 * k for k in range(13)]:
    z0s, z1s = zs, zs + 0.38
    cuts = sorted((a, b) for a, b, c, d in HOLES if c < z1s and d > z0s)
    spans, cur = [], -AISLE - 0.1
    for a, b in cuts:
        spans.append((cur, a))
        cur = max(cur, b)
    spans.append((cur, AISLE + 0.1))
    for a, b in spans:
        if b - a < 0.2:
            continue
        for sec in SECTIONS:
            pc = clip_poly(rect(a, z0s, b, z1s), sec)
            if len(pc) >= 3 and abs(parea(pc)) > 0.02:
                F('marble', -0.02, 0.035, pc)
# pilaster strips, the plinth, string courses, the raking cornices on their corbels
for u, z1 in ((-NAVE, CF + ZN - 0.05), (NAVE, CF + ZN - 0.05), (-AISLE + 0.35, CF + ZA - 0.05), (AISLE - 0.35, CF + ZA - 0.05)):
    F('cstone', -0.05, 0.24, rect(u - 0.35, zb_c, u + 0.35, z1))
for a, b in ((-AISLE - 0.12, -1.55), (1.55, AISLE + 0.12)):
    F('cstone', -0.05, 0.3, rect(a, zb_c, b, CF + 0.62))
    F('marble', -0.05, 0.36, rect(a, CF + 0.58, b, CF + 0.76))
F('marble', -0.05, 0.3, rect(-AISLE - 0.1, CF + ZA - 0.16, AISLE + 0.1, CF + ZA + 0.1))
F('marble', -0.05, 0.32, rect(-NAVE - 0.4, CF + ZN - 0.18, NAVE + 0.4, CF + ZN + 0.12))


def rake(p, q, h=0.38, proud=0.34, corbels=True):
    (u0, z0), (u1, z1) = p, q
    L = math.hypot(u1 - u0, z1 - z0)
    eu, ez = (u1 - u0) / L, (z1 - z0) / L
    F('marble', -0.05, proud, [(u0 - eu * 0.3, z0 - ez * 0.3), (u1 + eu * 0.05, z1 + ez * 0.05), (u1 + eu * 0.05, z1 + ez * 0.05 + h), (u0 - eu * 0.3, z0 - ez * 0.3 + h)])
    if corbels:
        n = int(L / 0.55)
        for k in range(1, n):
            uc_, zc_ = u0 + (u1 - u0) * k / n, z0 + (z1 - z0) * k / n
            F('cstone', -0.05, 0.2, rect(uc_ - 0.09, zc_ - 0.32, uc_ + 0.09, zc_ + 0.02))


rake((-NAVE - 0.4, CF + ZN + 0.1), (0.0, CF + ZP + 0.02))
rake((NAVE + 0.4, CF + ZN + 0.1), (0.0, CF + ZP + 0.02))
rake((-AISLE - 0.1, CF + ZA + 0.08), (-NAVE + 0.36, CF + ZL - 0.02), h=0.3, proud=0.3)
rake((AISLE + 0.1, CF + ZA + 0.08), (NAVE - 0.36, CF + ZL - 0.02), h=0.3, proud=0.3)
# the cross on the gable, the finials on the aisles' corners
F('cstone', -0.75, -0.15, rect(-0.32, CF + ZP - 0.1, 0.32, CF + ZP + 0.5))
F('iron', -0.52, -0.38, rect(-0.065, CF + ZP + 0.45, 0.065, CF + ZP + 1.95))
F('iron', -0.52, -0.38, rect(-0.38, CF + ZP + 1.3, 0.38, CF + ZP + 1.43))
for s in (-1, 1):
    px = CX + s * (AISLE - 0.36)
    K.box('cstone', px - 0.3, CY - 0.3, px + 0.3, CY + 0.32, CF + ZA, CF + ZA + 0.5)
    loft('marble', [[(px - 0.24 * (1 - t_) * a, CY + 0.01 - 0.24 * (1 - t_) * b, CF + ZA + 0.46 + 1.0 * t_) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
                    for t_ in (0.0, 0.5, 0.97)])
# the portal: orders stepping in, a colonnette in each step, the door at the back, its lintel and carved lunette, the hood
h1p = PORTAL[3]
for k, (wo, wi, dd) in enumerate(((2.7, 2.3, -0.26), (2.3, 1.92, -0.5), (1.92, 1.56, -0.72))):
    F('marble' if k != 1 else 'cstone', -FT - 0.07, dd, band_shape(0.0, wo + 0.02, wi, CF - 0.12, h1p, 'pointed'))
    for s in (-1, 1):
        px, py = at(CX, CY, 0.0, -1.0, s * (wi / 2 + 0.1), dd - 0.02)
        K.box('marble', px - 0.08, py - 0.08, px + 0.08, py + 0.08, CF - 0.1, h1p - 0.24)
        K.box('cstone', px - 0.13, py - 0.13, px + 0.13, py + 0.13, h1p - 0.28, h1p)
F('door', -FT - 0.07, -FT + 0.05, rect(-0.8, CF - 0.12, 0.8, h1p - 0.3))
for s in (-1, 1):
    for z_a, z_b in ((CF + 0.25, CF + 1.45), (CF + 1.65, h1p - 0.52)):
        F('door', -FT, -FT + 0.1, rect(0.09, z_a, 0.7, z_b) if s > 0 else rect(-0.7, z_a, -0.09, z_b))
F('marble', -FT - 0.07, -FT + 0.14, rect(-0.9, h1p - 0.34, 0.9, h1p + 0.02))
F('marble', -FT - 0.07, -FT + 0.08, tidy(head(0.0, 1.58, h1p, 'pointed') + [(0.79, h1p - 0.02), (-0.79, h1p - 0.02)]))
F('cstone', -FT, -FT + 0.16, tidy(head(0.0, 1.08, h1p + 0.08, 'pointed') + [(0.54, h1p + 0.08), (-0.54, h1p + 0.08)]))
F('marble', -0.05, 0.2, band_shape(0.0, 3.5, 2.78, h1p, h1p, 'pointed'))
for s in (-1, 1):
    F('marble', -0.05, 0.24, rect(s * 1.75 - 0.2, h1p - 0.33, s * 1.75 + 0.2, h1p + 0.05))
# the rose: its glass at the back, the marble rim, a ring of colonnettes round a hub, little roundels between them
zr_c = ROSE[3]
F('glassC', -FT - 0.03, -FT + 0.03, disc(RR + 0.03, 32, 0.0, zr_c))
ring_segs('marble', CX, CY, 0.0, -1.0, 0.0, zr_c, RR - 0.04, RR + 0.42, -0.05, 0.16, 36)
ring_segs('marble', CX, CY, 0.0, -1.0, 0.0, zr_c, RR - 0.18, RR + 0.05, -0.62, -0.3, 32)
ring_segs('marble', CX, CY, 0.0, -1.0, 0.0, zr_c, 0.62 * RR, 0.69 * RR, -0.6, -0.38, 28)
F('marble', -0.62, -0.32, disc(0.23 * RR, 20, 0.0, zr_c))
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    ca, sa = math.cos(a), math.sin(a)
    r0, r1, hw_ = 0.22 * RR, 0.9 * RR, 0.055
    F('marble', -0.6, -0.4, [(r0 * ca - hw_ * sa, zr_c + r0 * sa + hw_ * ca), (r1 * ca - hw_ * sa, zr_c + r1 * sa + hw_ * ca),
                             (r1 * ca + hw_ * sa, zr_c + r1 * sa - hw_ * ca), (r0 * ca + hw_ * sa, zr_c + r0 * sa - hw_ * ca)])
    b_ = 2 * math.pi * k / 12
    ring_segs('marble', CX, CY, 0.0, -1.0, 0.79 * RR * math.cos(b_), zr_c + 0.79 * RR * math.sin(b_), 0.07 * RR, 0.11 * RR, -0.58, -0.42, 10)
# the church's body: aisles and nave, the west aisle's lancets between buttresses, the clerestory's oculi, roofs
YW0, YW1 = CY + FT + 0.02, CBACK
fyw = (YW0 + YW1) / 2
Lw = YW1 - YW0
lanc_y = [26.2, 30.4, 34.6, 38.6]
wall('cstone', CX - AISLE, fyw, -1.0, 0.0, -Lw / 2, Lw / 2, zb_c, CF + ZA, 0.7,
     [(fyw - y - 0.75, fyw - y + 0.75, [(fyw - y, 0.8, CF + 2.6, CF + 4.6, 'pointed', 'lancet')]) for y in lanc_y])
K.box('cstone', CX - AISLE + 0.7, YW0 - 0.05, CX + AISLE, CBACK, zb_c, CF + ZA - 0.03)
for y in (28.3, 32.5, 36.6):
    K.side_prism('cstone', CX - AISLE, y, -1.0, 0.0, 0.75, [(-0.1, zb_c), (0.75, zb_c), (0.75, CF + 3.4), (0.45, CF + 4.2), (0.45, CF + 5.8), (-0.1, CF + ZA - 0.5)])
K.relief('marble', CX - AISLE, fyw, -1.0, 0.0, -0.05, 0.28, rect(-Lw / 2, CF + ZA - 0.28, Lw / 2 + 0.3, CF + ZA))
wall('cstone', CX - NAVE, fyw, -1.0, 0.0, -Lw / 2, Lw / 2, CF + ZL - 0.3, CF + ZN, 0.6,
     [(fyw - y - 0.65, fyw - y + 0.65, [(fyw - y, 0.84, CF + 10.55 - 0.42, CF + 10.55, 'circle', 'oculus')]) for y in lanc_y])
K.box('cstone', CX - NAVE + 0.6, YW0 - 0.05, CX + NAVE, CBACK, CF + ZA - 0.1, CF + ZN - 0.03)
K.box('cstone', CX - NAVE, YW0 - 0.05, CX - NAVE + 0.65, CBACK, CF + ZA - 0.1, CF + ZL - 0.25)
K.relief('marble', CX - NAVE, fyw, -1.0, 0.0, -0.05, 0.3, rect(-Lw / 2, CF + ZN - 0.28, Lw / 2, CF + ZN + 0.02))
roof_gable('slY', CX - NAVE, YW0 - 0.04, CX + NAVE, CBACK, CF + ZN, 'y', pitch=29.4, ov=0.45, ovg=0.0, course=0.55, wall_role='cstone')
roof_lean('slY', CX - AISLE, CX - NAVE, YW0 - 0.04, CBACK + 0.3, CF + ZA, CF + ZL + 0.05)
roof_lean('slY', CX + AISLE, CX + NAVE, YW0 - 0.04, CBACK + 0.3, CF + ZA, CF + ZL + 0.05)
# the steps up from the piazza
K.box('cstone', CX - 3.3, CY - 1.6, CX + 3.3, CY + 0.3, PZ - 0.5, PZ + 0.18)
K.box('cstone', CX - 2.7, CY - 0.9, CX + 2.7, CY + 0.3, PZ + 0.1, CF + 0.01)
# benches round the piazza
for x_b, y_b in ((-21.0, 14.2), (-9.5, 14.2), (-25.5, 20.0)):
    K.box('trimS', x_b - 0.95, y_b - 0.22, x_b + 0.95, y_b + 0.22, PZ + 0.35, PZ + 0.47)
    for s in (-1, 1):
        K.box('trimS', x_b + s * 0.7 - 0.1, y_b - 0.18, x_b + s * 0.7 + 0.1, y_b + 0.18, PZ - 0.2, PZ + 0.36)
stage('church')

# ------------------------------------------------------------------ the bell tower: stages, clock, belfry, cap in courses
TX, TY = TOWER
TA = 2.3
TG = PZ
zb_t = min(Hm(TX + u, TY + v) for u in (-TA, TA) for v in (-TA, TA)) - 1.5
tt = 0.5
wall('tower', TX, TY - TA, 0.0, -1.0, -TA - 0.01, TA, zb_t, TG + 16.5, tt,
     [(-0.9, 0.9, [(0.0, 1.2, TG + 0.03, TG + 2.1, 'round', 'door', {'door': 'door', 'frame': 'trimS', 'b': 0.24}),
                   (0.0, 0.42, TG + 7.2, TG + 8.4, 'round', 'slit', {'frame': 'trimS', 'b': 0.14, 'glass': 'glass'}),
                   (0.0, 0.42, TG + 10.4, TG + 11.4, 'round', 'slit', {'frame': 'trimS', 'b': 0.14, 'glass': 'glass'})])])
ya_t = TY - TA + tt + 0.02
wall('tower', TX - TA, (ya_t + TY + TA) / 2, -1.0, 0.0, -(TY + TA - ya_t) / 2, (TY + TA - ya_t) / 2, zb_t, TG + 16.5, tt,
     [(-0.9, 0.9, [(0.0, 0.42, TG + 7.2, TG + 8.4, 'round', 'slit', {'frame': 'trimS', 'b': 0.14, 'glass': 'glass'}),
                   (0.0, 0.42, TG + 12.6, TG + 13.8, 'round', 'slit', {'frame': 'trimS', 'b': 0.14, 'glass': 'glass'})])])
K.box('tower', TX - TA + tt, TY - TA + tt, TX + TA - 0.01, TY + TA - 0.01, zb_t, TG + 16.47)
t_ol = [(TX - TA + 0.04, TY - TA + 0.04), (TX + TA - 0.04, TY - TA + 0.04), (TX + TA - 0.04, TY + TA - 0.04), (TX - TA + 0.04, TY + TA - 0.04)]
for a, b in ((-TA - 0.17, -0.92), (0.92, TA + 0.17)):                # the plinth either side of the door
    K.relief('trimS', TX, TY - TA, 0.0, -1.0, -0.05, 0.17, rect(a, zb_t, b, TG + 0.6))
K.relief('trimS', TX - TA, TY, -1.0, 0.0, -0.05, 0.17, rect(-TA - 0.17, zb_t, TA, TG + 0.6))
for zc in (TG + 6.0, TG + 12.0):
    K.band('trimS', t_ol, zc - 0.13, zc + 0.13, 0.14)
K.band('trimS', t_ol, TG + 16.1, TG + 16.35, 0.14)
K.band('trimS', t_ol, TG + 16.33, TG + 16.58, 0.26)
for nx_, ny_, fx, fy in ((0.0, -1.0, TX, TY - TA), (-1.0, 0.0, TX - TA, TY)):
    for u in (-TA, TA - 0.5):
        K.relief('trimS', fx, fy, nx_, ny_, -0.05, 0.1, rect(u, TG + 0.6, u + 0.5, TG + 16.1))
# the clock
zk = TG + 14.0
K.relief('marble', TX, TY - TA, 0.0, -1.0, -0.05, 0.1, disc(0.82, 32, 0.0, zk))
ring_segs('trimS', TX, TY - TA, 0.0, -1.0, 0.0, zk, 0.8, 1.0, -0.05, 0.15, 28)
for k in range(12):
    a = 2 * math.pi * k / 12
    K.relief('iron', TX, TY - TA, 0.0, -1.0, 0.08, 0.13, rect(0.64 * math.cos(a) - 0.04, zk + 0.64 * math.sin(a) - 0.04, 0.64 * math.cos(a) + 0.04, zk + 0.64 * math.sin(a) + 0.04))
for a, L_, w_ in ((math.radians(150), 0.42, 0.06), (math.radians(60), 0.64, 0.045)):
    ca, sa = math.cos(a), math.sin(a)
    K.relief('iron', TX, TY - TA, 0.0, -1.0, 0.1, 0.16, [(-w_ * sa, zk + w_ * ca), (L_ * ca - w_ * sa, zk + L_ * sa + w_ * ca), (L_ * ca + w_ * sa, zk + L_ * sa - w_ * ca), (w_ * sa, zk - w_ * ca)])
# the belfry: four walls each pierced by twin arches, the bells hung inside
bt = 0.55
BELF = [(-0.68, 0.95, TG + 17.1, TG + 19.6, 'round', 'bell'), (0.68, 0.95, TG + 17.1, TG + 19.6, 'round', 'bell')]
bcols = [(o[0] - 0.5, o[0] + 0.5, [o]) for o in BELF]
wall('tower', TX, TY - TA, 0.0, -1.0, -TA - 0.01, TA + 0.01, TG + 16.45, TG + 21.05, bt, bcols)
wall('tower', TX, TY + TA, 0.0, 1.0, -TA - 0.01, TA + 0.01, TG + 16.45, TG + 21.05, bt, bcols)
for nx_, fx in ((-1.0, TX - TA), (1.0, TX + TA)):
    wall('tower', fx, TY, nx_, 0.0, -(TA - 0.52), TA - 0.52, TG + 16.45, TG + 21.05, bt, bcols)
K.box('tower', TX - TA + 0.4, TY - TA + 0.4, TX + TA - 0.4, TY + TA - 0.4, TG + 16.3, TG + 16.95)
K.box('tower', TX - TA + 0.4, TY - TA + 0.4, TX + TA - 0.4, TY + TA - 0.4, TG + 20.55, TG + 21.0)
for nx_, ny_, fx, fy in ((0.0, -1.0, TX, TY - TA), (-1.0, 0.0, TX - TA, TY)):
    for u in (-TA, TA - 0.42):
        K.relief('trimS', fx, fy, nx_, ny_, -0.05, 0.09, rect(u, TG + 16.6, u + 0.42, TG + 20.95))
beam('timber', (TX, TY - TA + 0.5, TG + 19.75), (TX, TY + TA - 0.5, TG + 19.75), 0.3, 0.3)
beam('timber', (TX - TA + 0.5, TY, TG + 19.45), (TX + TA - 0.5, TY, TG + 19.45), 0.25, 0.25)
BELL = [(0.0, 1.08), (0.36, 1.03), (0.5, 0.78), (0.57, 0.3), (0.86, 0.0), (0.82, -0.05), (0.0, -0.05)]
for k, (bx, by, rb) in enumerate(((TX - 0.62, TY - 0.55, 0.58), (TX + 0.7, TY + 0.6, 0.48), (TX - 0.55, TY + 0.75, 0.4))):
    zb_b = TG + 19.4 - 1.08 * rb
    lathe(f'bell{k}', ROLES['bronze'], [(p * rb * S, q * rb * S) for p, q in BELL], PL.p(bx, by, zb_b), segs=20, smooth=True)
# the cornice, the cap in courses, its corner balls and the cross
K.band('trimS', t_ol, TG + 20.95, TG + 21.25, 0.16)
K.band('trimS', t_ol, TG + 21.22, TG + 21.5, 0.34)
K.band('trimS', t_ol, TG + 21.47, TG + 21.78, 0.52)
half0, capz, n_c = TA + 0.4, TG + 21.76, 11
for k in range(n_c):
    r0, r1 = half0 * (1 - k / n_c), max(0.05, half0 * (1 - (k + 1) / n_c))
    za, zb2 = capz + 5.4 * k / n_c, capz + 5.4 * (k + 1) / n_c
    loft('slX', [[(TX + s * rad, TY + q * rad, z) for s, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for rad, z in ((r0, za - 0.04), (r0, za + 0.1), (r1, zb2))])
for s, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    px, py = TX + s * (TA + 0.25), TY + q * (TA + 0.25)
    K.box('trimS', px - 0.24, py - 0.24, px + 0.24, py + 0.24, TG + 21.7, TG + 22.4)
    lathe(f'towerBall{s}{q}', ROLES['trimS'], [(0.0, 0.0), (0.18 * S, 0.0), (0.18 * S, 0.06 * S)] + [(0.27 * math.sin(math.pi * k / 10) * S, (0.33 - 0.27 * math.cos(math.pi * k / 10)) * S) for k in range(1, 11)],
          PL.p(px, py, TG + 22.38), segs=16, smooth=True)
lathe('towerTopBall', ROLES['marble'], [(0.0, 0.0)] + [(0.3 * math.sin(math.pi * k / 10) * S, (0.3 - 0.3 * math.cos(math.pi * k / 10)) * S) for k in range(1, 11)],
      PL.p(TX, TY, capz + 5.3), segs=16, smooth=True)
K.box('iron', TX - 0.06, TY - 0.06, TX + 0.06, TY + 0.06, capz + 5.85, capz + 7.3)
K.box('iron', TX - 0.45, TY - 0.06, TX + 0.45, TY + 0.06, capz + 6.62, capz + 6.76)
stage('tower')


# ------------------------------------------------------------------ the harbour: the ramp, the square's parapet, the gozzi
def p3(role, lo, hi):
    """A solid between two outlines of 3D points in metres."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*p)) for p in lo], [bm.verts.new(PL.p(*p)) for p in hi])


RX0, RX1, RY0, RY1 = -18.9, -14.1, -12.6, -21.0
ramp_z = lambda y: SQ + (y + 12.6) * 0.43
K.prism_x('conc', RX0, RX1, [(RY0 + 0.3, ramp_z(RY0 + 0.3) + 0.14), (RY0 + 0.3, ramp_z(RY0) - 1.6), (RY1, ramp_z(RY1) - 1.0), (RY1, ramp_z(RY1) + 0.14)])
for s in (RX0 - 0.05, RX1 - 0.25):
    K.prism_x('conc', s, s + 0.3, [(RY0 + 0.3, ramp_z(RY0 + 0.3) + 0.3), (RY0 + 0.3, ramp_z(RY0) - 1.0), (RY1, ramp_z(RY1) - 0.6), (RY1, ramp_z(RY1) + 0.3)])
for xs_ in (-17.4, -15.6):                                        # the timber skids the boats are hauled up
    K.prism_x('timber', xs_ - 0.1, xs_ + 0.1, [(RY0 + 0.2, ramp_z(RY0 + 0.2) + 0.24), (RY0 + 0.2, ramp_z(RY0) + 0.05), (RY1, ramp_z(RY1) + 0.05), (RY1, ramp_z(RY1) + 0.24)])
y_ = RY0 - 0.5
while y_ > RY1 + 0.3:                                             # ribs across it for a grip
    K.prism_x('conc', RX0 + 0.25, RX1 - 0.25, [(y_ + 0.06, ramp_z(y_ + 0.06) + 0.1), (y_ - 0.06, ramp_z(y_ - 0.06) + 0.1), (y_ - 0.06, ramp_z(y_ - 0.06) + 0.2), (y_ + 0.06, ramp_z(y_ + 0.06) + 0.2)])
    y_ -= 0.5


def parapet(pts, h=0.95, w=0.45):
    """A low wall of rubble with its coping along a line of (x, y) points, standing on the ground."""
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        L = math.hypot(xb - xa, yb - ya)
        if L < 0.05:
            continue
        nx_, ny_ = -(yb - ya) / L * w / 2, (xb - xa) / L * w / 2
        za, zb2 = Hm(xa, ya), Hm(xb, yb)
        lo = [(xa - nx_, ya - ny_, za - 0.6), (xb - nx_, yb - ny_, zb2 - 0.6), (xb + nx_, yb + ny_, zb2 - 0.6), (xa + nx_, ya + ny_, za - 0.6)]
        hi = [(xa - nx_, ya - ny_, za + h), (xb - nx_, yb - ny_, zb2 + h), (xb + nx_, yb + ny_, zb2 + h), (xa + nx_, ya + ny_, za + h)]
        p3('dry', lo, hi)
        k_ = 1.3
        p3('trimS', [(xa - nx_ * k_, ya - ny_ * k_, za + h - 0.05), (xb - nx_ * k_, yb - ny_ * k_, zb2 + h - 0.05), (xb + nx_ * k_, yb + ny_ * k_, zb2 + h - 0.05), (xa + nx_ * k_, ya + ny_ * k_, za + h - 0.05)],
           [(xa - nx_ * k_, ya - ny_ * k_, za + h + 0.14), (xb - nx_ * k_, yb - ny_ * k_, zb2 + h + 0.14), (xb + nx_ * k_, yb + ny_ * k_, zb2 + h + 0.14), (xa + nx_ * k_, ya + ny_ * k_, za + h + 0.14)])


def brink(x0, x1, off=0.6, step=0.8):
    """Points along the square's edge over the rocks, where its flat top meets the drop."""
    pts = []
    n = max(2, int((x1 - x0) / step))
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        y = -12.4
        while y > -26.0 and Hm(x, y - 0.4) > SQ - 0.15:
            y -= 0.2
        pts.append((x, y + off))
    return pts


parapet(brink(-25.0, -19.4))
parapet(brink(-13.6, -9.6))


def gozzo(cx, cy, cz, heading, tilt=0.0, L=5.4, W=1.75, Dp=0.78, hull='hullW', band='hullB', chocks=False):
    """A Ligurian gozzo: its hull a shell of planking pointed at both ends, the sheer rising to bow and stern, a band
    of colour along the gunwale, floorboards and thwarts inside, the stem posts standing up at each end."""
    ch, sh_, ct, st = math.cos(heading), math.sin(heading), math.cos(tilt), math.sin(tilt)

    def T(s, v, w):
        s2, w2 = s * ct - w * st, s * st + w * ct
        return (cx + s2 * ch - v * sh_, cy + s2 * sh_ + v * ch, cz + w2)

    n = 14
    secs = []
    for i in range(n + 1):
        s = -L / 2 + L * i / n
        t = min(1.0, abs(2 * s / L))
        hw = max(0.04, W / 2 * (1 - t ** 2.2) ** 0.6)
        wk = 0.3 * Dp * t ** 3
        ws = Dp + 0.2 * t ** 2.4
        secs.append((s, hw, wk, ws))

    def section(s, hw, wk, ws, g, top):
        prof = [(-1.0, 1.0), (-0.97, 0.7), (-0.85, 0.38), (-0.55, 0.12), (0.0, 0.0), (0.55, 0.12), (0.85, 0.38), (0.97, 0.7), (1.0, 1.0)]
        return [(s, (hw + g) * a, wk + (top - wk) * b) for a, b in prof]

    rings = []
    for s, hw, wk, ws in secs:                               # the planking: a shell of the hull's shape
        outer = section(s, hw, wk, ws, 0.0, ws)
        inner = section(s, max(0.02, hw - 0.07), wk + 0.07, ws, 0.0, ws)
        rings.append([T(*p) for p in outer + inner[::-1]])
    loft(hull, rings)
    for e in (-1, 1):                                        # the band of colour along each gunwale
        rings = []
        for s, hw, wk, ws in secs:
            vo, vi = e * (hw + 0.015), e * max(0.0, hw - 0.05)
            rings.append([T(s, vo, ws + 0.012), T(s, vo * 0.99, ws - 0.16), T(s, vi, ws - 0.16), T(s, vi, ws + 0.012)])
        loft(band, rings)
    for s0, s1 in ((-L * 0.36, L * 0.36),):                  # the floorboards
        pts = [(s, 0.45 * (hw - 0.07)) for s, hw, wk, ws in secs if s0 <= s <= s1]
        lo = [T(s, -v, 0.16) for s, v in pts] + [T(s, v, 0.16) for s, v in pts[::-1]]
        hi = [T(s, -v, 0.24) for s, v in pts] + [T(s, v, 0.24) for s, v in pts[::-1]]
        bm = K.bm('deck')
        add_prism(bm, [bm.verts.new(PL.p(*p)) for p in lo], [bm.verts.new(PL.p(*p)) for p in hi])
    for s in (-L * 0.2, L * 0.12):
        hw = W / 2 * max(0.0, 1 - abs(2 * s / L) ** 2.2) ** 0.6 - 0.08
        p3('deck', [T(s - 0.14, -hw, Dp - 0.2), T(s + 0.14, -hw, Dp - 0.2), T(s + 0.14, hw, Dp - 0.2), T(s - 0.14, hw, Dp - 0.2)],
           [T(s - 0.14, -hw, Dp - 0.12), T(s + 0.14, -hw, Dp - 0.12), T(s + 0.14, hw, Dp - 0.12), T(s - 0.14, hw, Dp - 0.12)])
    for e in (-1, 1):
        s = e * L / 2
        p3(band, [T(s - e * 0.25, -0.05, Dp - 0.2), T(s + e * 0.02, -0.05, Dp - 0.2), T(s + e * 0.02, 0.05, Dp - 0.2), T(s - e * 0.25, 0.05, Dp - 0.2)],
           [T(s - e * 0.25, -0.05, Dp + 0.5), T(s + e * 0.02, -0.05, Dp + 0.5), T(s + e * 0.02, 0.05, Dp + 0.5), T(s - e * 0.25, 0.05, Dp + 0.5)])
    if chocks:
        for s in (-L * 0.25, L * 0.25):
            p3('timber', [T(s - 0.15, -0.6, -0.3), T(s + 0.15, -0.6, -0.3), T(s + 0.15, 0.6, -0.3), T(s - 0.15, 0.6, -0.3)],
               [T(s - 0.15, -0.6, 0.12), T(s + 0.15, -0.6, 0.12), T(s + 0.15, 0.6, 0.12), T(s - 0.15, 0.6, 0.12)])


COL_B = [('hullW', 'hullB'), ('hullB', 'hullW'), ('hullG', 'hullW'), ('hullL', 'hullW'), ('hullW', 'hullG'), ('hullY', 'hullB'), ('hullW', 'hullL'), ('hullB', 'hullY')]
tilt_r = math.atan(0.43)
for k, (y_b, x_b) in enumerate(((-17.6, -16.6), (-14.6, -15.9), (-15.2, -17.6))):
    hc, bc = COL_B[k]
    gozzo(x_b, y_b, ramp_z(y_b) + 0.32, math.pi / 2 + (0.04 if k else -0.05), tilt=tilt_r, L=4.6, hull=hc, band=bc)
for k, (x_b, y_b, a_b) in enumerate(((-23.6, -6.0, 1.35), (-21.4, -9.8, 1.62), (-11.4, -5.4, 1.75), (-12.2, -9.6, 1.48), (-17.4, 1.8, 1.57), (-13.0, 4.6, 1.6),
                                         (-25.0, -9.6, 1.5), (-19.2, -7.2, 1.25), (-14.2, -4.2, 1.85), (-17.2, 7.4, 1.55), (-13.4, 10.0, 1.58))):
    hc, bc = COL_B[(k + 3) % len(COL_B)]
    gozzo(x_b, y_b, Hm(x_b, y_b) + 0.42, a_b, L=hr0.uniform(4.6, 5.6), hull=hc, band=bc, chocks=True)
for k, (x_b, y_b, a_b) in enumerate(((-16.0, -24.5, 0.5), (-4.0, -46.0, 2.6), (27.0, -38.0, -0.4), (-36.0, -35.0, 0.9))):
    hc, bc = COL_B[(k + 1) % len(COL_B)]
    gozzo(x_b, y_b, -0.42, a_b, L=5.6, hull=hc, band=bc)
# benches and bollards in the square, a lamp
for x_b, y_b in ((-24.5, -3.2), (-21.0, -3.2)):
    K.box('trimS', x_b - 0.9, y_b - 0.22, x_b + 0.9, y_b + 0.22, SQ + 0.35, SQ + 0.47)
    for s in (-1, 1):
        K.box('trimS', x_b + s * 0.65 - 0.1, y_b - 0.18, x_b + s * 0.65 + 0.1, y_b + 0.18, SQ - 0.2, SQ + 0.36)
for x_b, y_b in ((-19.6, -11.9), (-13.4, -11.9)):
    lathe(f'bollard{x_b}', ROLES['iron'], [(0.0, 0.0), (0.16 * S, 0.0), (0.13 * S, 0.5 * S), (0.2 * S, 0.62 * S), (0.0, 0.7 * S)], PL.p(x_b, y_b, Hm(x_b, y_b) - 0.05), segs=12, smooth=True)
K.box('iron', -9.9, -4.9, -9.75, -4.75, SQ - 0.1, SQ + 3.6)
K.blob('trim', -9.82, -4.82, SQ + 3.8, 0.24, 1.2)
stage('harbour')

# ------------------------------------------------------------------ the boulders at the cliffs' feet
BOULD = []
br = random.Random(91)
for k in range(1400):
    x = br.uniform(-58.0, 58.0)
    if not (-55.0 < x < 55.0):
        continue
    c = float(coast(x))
    y = c + br.uniform(-1.6, 0.4)
    if math.hypot(x, y) > R - 3.0 or (-20.0 < x < -13.0 and y > -24.0):
        continue
    if float(A_D(x, y)) > 0.6 or float(A_D(x, y)) < -1.8:
        continue
    rb = br.uniform(0.35, 1.25)
    BOULD.append((PL.p(x, y, max(0.0, Hm(x, y)) + rb * 0.15), rb * S, br.uniform(0.45, 0.75)))
blob_cloud('boulders', BOULDER, BOULD, subdivisions=1)

# ------------------------------------------------------------------ the vineyards: pergolas, olive groves, macchia
VINES = [[], [], []]
OLIVES = [[], []]
SHRUBS = [[], []]
vr = random.Random(42)
step = 0.95
nn = int(118.0 / step)
for gi in range(nn):
    for gj in range(nn):
        x = -59.0 + gi * step + vr.uniform(-0.3, 0.3)
        y = -59.0 + gj * step + vr.uniform(-0.3, 0.3)
        rr_ = math.hypot(x, y)
        if rr_ > R - 2.6 or A_WV(x, y) < 0.85:
            continue
        hs = A_HS(x, y)
        k = int(hs / TV)
        f = hs / TV - k
        if not (0.07 < f < 0.72) or hs < 1.0:
            continue
        kind = patch(x, y, k)
        z = Hm(x, y)
        if kind == 'vine':
            tone = (k + int(x / 9.0)) % 3
            VINES[tone].append((PL.p(x, y, z + 1.08), 0.8 * S, 0.36))
            if f < 0.2 and (gi + gj) % 2 == 0:
                K.box('post', x - 0.05, y - 0.05, x + 0.05, y + 0.05, z - 0.2, z + 1.0)
        elif kind == 'olive' and gi % 3 == 0 and gj % 3 == 0 and 0.18 < f < 0.55:
            hgt = vr.uniform(1.3, 1.7)
            lean = vr.uniform(-0.35, 0.35)
            beam('trunk', (x, y, z - 0.2), (x + lean, y + 0.15, z + hgt), 0.3, 0.3)
            beam('trunk', (x + lean, y + 0.15, z + hgt * 0.8), (x + lean - 0.5, y - 0.2, z + hgt + 0.5), 0.17, 0.17)
            tone = vr.randrange(2)
            for _ in range(vr.randint(5, 7)):
                cr = vr.uniform(0.85, 1.25)
                OLIVES[tone].append((PL.p(x + lean + vr.uniform(-1.0, 1.0), y + vr.uniform(-0.9, 0.9), z + hgt + 0.7 + vr.uniform(-0.25, 0.45)), cr * S, 0.72))
        elif kind == 'grass' and vr.random() < 0.05:
            for _ in range(vr.randint(2, 3)):
                cr = vr.uniform(0.45, 0.8)
                SHRUBS[vr.randrange(2)].append((PL.p(x + vr.uniform(-0.6, 0.6), y + vr.uniform(-0.5, 0.5), z + cr * 0.5), cr * S, 0.8))
# macchia on the cliff tops and the rough ground
for k in range(2600):
    x, y = vr.uniform(-57.0, 57.0), vr.uniform(-57.0, 57.0)
    if math.hypot(x, y) > R - 2.8:
        continue
    d = float(A_D(x, y))
    if d < 1.0 or A_V(x, y) > 0.3 or A_FL(x, y) > 0.1:
        continue
    wc = A_WC(x, y)
    wv = A_WV(x, y)
    if not ((wc > 0.05 and wc < 0.6 and vr.random() < 0.5) or (wv < 0.5 and wc < 0.05 and vr.random() < 0.25)):
        continue
    z = Hm(x, y)
    for _ in range(vr.randint(2, 4)):
        cr = vr.uniform(0.45, 0.95)
        SHRUBS[vr.randrange(2)].append((PL.p(x + vr.uniform(-0.7, 0.7), y + vr.uniform(-0.7, 0.7), z + cr * 0.45), cr * S, 0.78))
for k in range(5000):
    x, y = vr.uniform(-57.0, 57.0), vr.uniform(-57.0, 57.0)
    if math.hypot(x, y) > R - 2.8 or A_WC(x, y) < 0.6 or (RX0 - 1.0 < x < RX1 + 1.0 and y < -11.0):
        continue
    z = Hm(x, y)
    if z < 1.2 or abs(Hm(x + 0.35, y) - Hm(x - 0.35, y)) + abs(Hm(x, y + 0.35) - Hm(x, y - 0.35)) > 0.35:
        continue
    for _ in range(vr.randint(1, 2)):
        cr = vr.uniform(0.3, 0.55)
        SHRUBS[vr.randrange(2)].append((PL.p(x + vr.uniform(-0.3, 0.3), y + vr.uniform(-0.3, 0.3), z + cr * 0.4), cr * S, 0.75))
for k, blobs in enumerate(VINES):
    if blobs:
        blob_cloud(f'vines{k}', VINE_M[k], blobs, subdivisions=1)
for k, blobs in enumerate(OLIVES):
    if blobs:
        blob_cloud(f'olives{k}', OLIVE_M[k], blobs, subdivisions=2)
for k, blobs in enumerate(SHRUBS):
    if blobs:
        blob_cloud(f'shrubs{k}', SHRUB_M[k], blobs, subdivisions=2)
print('VINES', sum(len(v) for v in VINES), 'OLIVES', sum(len(v) for v in OLIVES), 'SHRUBS', sum(len(v) for v in SHRUBS))
stage('green')

# ------------------------------------------------------------------ people
SPOTS = [(-16.6, -4.0), (-16.8, -9.0), (-19.8, -2.6), (-10.0, -11.8), (-23.0, -11.9),
         (-14.6, -18.5), (-14.5, -12.9), (-15.6, 1.5), (-15.3, 5.5), (-15.0, 9.5),
         (-20.5, 16.0), (-12.5, 18.5), (-9.0, 15.5), (-24.0, 19.5), (-15.5, 20.2)]
K.people([(x, y, Hm(x, y) + (0.16 if RX0 < x < RX1 and y < RY0 else 0.0)) for x, y in SPOTS], PL.people_scale(1.5), seed=7071)

stage('people')
K.build(ROLES, 'ct')
stage('build')

R_ = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    if ob.type == 'MESH':
        ob.matrix_world = R_ @ ob.matrix_world
if CROP_BOX:
    _sc = bpy.context.scene
    _sc.render.use_border = True
    _sc.render.use_crop_to_border = True
    _sc.render.border_min_x, _sc.render.border_min_y, _sc.render.border_max_x, _sc.render.border_max_y = map(float, CROP_BOX.split(','))
render('cinque-terre')

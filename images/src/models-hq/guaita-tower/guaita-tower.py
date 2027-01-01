# The Guaita, the First Tower of San Marino, in the high-quality look (hq.py, parts.py), laid out in metres on the crest of
# Monte Titano. The fortress stands on the brink of the mountain's sheer limestone cliff, every wall built of real coursed
# stone blocks, each block its own tone with its edges chamfered so the joints read: the pentagonal outer walls on their
# battered foot under the round cordon, the wall walk on top behind a parapet of Guelph (square) merlons with real crenels,
# their copings and the arrow loops in the merlons; square corner towers; the gate tower towards the town with its arched
# gateway (voussoirs, plank doors with iron straps, the arms of San Marino over it); the prison tower at the back corner
# with its barred windows; inside, the keep with its plinth, string courses, arrow loops and round-headed windows as real
# recesses, the prison door seven metres up reached by its stone stair, the parapet carried out on corbels with little
# arches, and the crenellated turret on top carrying San Marino's iron feather; the bell tower with its open belfry, the
# bell hung inside on its beam, and its tiled pyramid cap; the chapel with its tiled roof; the stair up to the wall walk.
# The cliff: beds of limestone of uneven thickness, undercut into ledges, benches and weathered slopes, split by joints,
# cut by gullies, scrub on its ledges and talus with fallen blocks at its foot; it dies away inside the rim at both ends.
# Along the ridge to the right the walled path towards the Cesta, the second tower, stepping down behind its crenellated
# parapet. On the gentler slope to the left the old town on its terraces: stone and plastered houses rising from one
# lane to the next, their windows and doors real recesses with frames, sills, glass, glazing bars and shutters, under
# hipped roofs of coursed tiles with chimneys; the stairs between the terraces. Holm oaks in groups, cypresses in groups
# (columnar crowns of leaf masses), scrub; people on the walls, at the gate, in the lanes and on the ridge path.
# The ground is one piece with the base (ground_tile); the cliff's face stands on it and wraps back onto its top.
# Run: blender -b --factory-startup -P guaita-tower.py -- guaita-tower-1024.png 1024 guaita-tower.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise
import numpy as np
import time
T0 = time.time()


def stage(what):
    print(f'STAGE {what} {time.time() - T0:.1f}s', flush=True)


setup(base=False)
BEFORE = set(bpy.data.objects)
S = 0.042                                             # metres to the tile's units
PL = Plan(S)
K = Kit(PL)
REACH = PL.reach                                      # the base's radius in metres
TURN = math.radians(0.0)                              # the scene turned on the tile at the end
_cw = (-math.sin(math.radians(32.0)), -math.cos(math.radians(32.0)))   # towards render()'s camera, seen from above
CAM = (_cw[0] * math.cos(TURN) + _cw[1] * math.sin(TURN), -_cw[0] * math.sin(TURN) + _cw[1] * math.cos(TURN))
rng = random.Random(1253)
_ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
CROP_BOX = _ARGS[4] if len(_ARGS) > 4 else ''              # a part of the picture only, for close checks
FAST = (int(_ARGS[1]) if len(_ARGS) > 1 else 1024) < 600 or bool(CROP_BOX)


def nz(a, b, seed):
    return mnoise.noise(Vector((a, b, seed)))


# ------------------------------------------------------------------ materials
def stone(name, base, vary, rough=0.86, bump=0.12, cav=0.6, scale=1.6):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (scale * S), bump=bump, bump_scale=1.0 / (0.09 * S)), 0.006, cav)


def rockmat(name, c, v):
    return cavity(material(name, c, 0.92, vary=v, vary_scale=1.0 / (1.4 * S), bump=0.5, bump_scale=1.0 / (0.3 * S)), 0.03, 0.45)


def tiles(name, base, vary):
    return cavity(material(name, base, 0.84, vary=vary, vary_scale=1.0 / (2.0 * S), bump=0.18, bump_scale=1.0 / (0.12 * S)), 0.006, 0.6)


def leaf(name, c, v):
    return material(name, c, 0.85, vary=v, vary_scale=1.0 / (2.0 * S), bump=0.35, bump_scale=1.0 / (0.3 * S))


ROLES = {
    'sA': stone('gtStoneA', '#dcd3c0', '#d1c7b3'),
    'sB': stone('gtStoneB', '#cfc5af', '#c4b9a2'),
    'sC': stone('gtStoneC', '#e4dccb', '#d9d0be'),
    'sD': stone('gtStoneD', '#c4b79c', '#b8ab90'),
    'core': material('gtCore', '#8e8574', 0.9),
    'plain': cavity(ashlar('gtPlain', '#d5ccb8', '#aea490', '#cac0ab', 0.9, 0.5, S), 0.006, 0.6),
    'trim': stone('gtTrim', '#ebe4d6', '#e0d8c8', rough=0.78),
    'walk': masonry('gtWalk', '#cdc3ad', '#a0967f', scale=1.0 / (0.7 * S), rough=0.86, vary='#c2b8a1'),
    'court': masonry('gtCourt', '#c8bea7', '#9a907a', scale=1.0 / (0.8 * S), rough=0.86, vary='#bdb39b'),
    'pave': masonry('gtPave', '#cfc4ab', '#a1977f', scale=1.0 / (0.6 * S), rough=0.86, vary='#c4b99f'),
    'dark': material('gtDark', '#3d3630', 0.9),
    'door': cavity(material('gtDoor', '#5e3f27', 0.66, vary='#4e3420', vary_scale=1.0 / (0.6 * S), bump=0.12, bump_scale=1.0 / (0.08 * S)), 0.004, 0.6),
    'wood': material('gtWood', '#6a4a30', 0.75, vary='#5a3d27', vary_scale=1.0 / (0.8 * S)),
    'ironD': material('gtIron', '#3a3633', 0.5, metallic=0.5),
    'bronze': material('gtBell', '#8f6a36', 0.34, metallic=0.85),
    'ridge': tiles('gtRidge', '#a4573a', '#965035'),
    'glass': material('gtGlass', '#435666', 0.35, vary='#506577', vary_scale=1.0 / (2.0 * S)),
    'sash': material('gtSash', '#ece7dc', 0.6),
    'shutG': cavity(banded(material('gtShutG', '#58704c', 0.62, vary='#4d6343', vary_scale=1.0 / (3.0 * S)), 'Z', 0.628 / (0.12 * S), strength=0.35), 0.004, 0.6),
    'shutB': cavity(banded(material('gtShutB', '#6e4d33', 0.64, vary='#5f412b', vary_scale=1.0 / (3.0 * S)), 'Z', 0.628 / (0.12 * S), strength=0.35), 0.004, 0.6),
    'trunk': material('gtTrunk', '#6a5643', 0.85, vary='#5a4838', vary_scale=1.0 / (0.6 * S)),
    'hA1': stone('gtHouseA1', '#d8cdb5', '#cdc1a8'), 'hA2': stone('gtHouseA2', '#cbbfa5', '#bfb398'),
    'hB1': stone('gtHouseB1', '#e0d3b5', '#d4c6a7'), 'hB2': stone('gtHouseB2', '#d2c2a0', '#c6b593'),
    'plA': stone('gtPlasterA', '#ecdcb9', '#e3d2ae', bump=0.05, cav=0.7, scale=3.0),
    'plB': stone('gtPlasterB', '#efe7d8', '#e6ddcc', bump=0.05, cav=0.7, scale=3.0),
    'plC': stone('gtPlasterC', '#e6c999', '#dcbd8b', bump=0.05, cav=0.7, scale=3.0),
}
for _k, (_c, _v) in enumerate((('#b9643f', '#a95a39'), ('#c17049', '#b06442'), ('#ad5c3c', '#9d5236'), ('#c47b54', '#b46e4a'))):
    ROLES[f'rf{_k}'] = tiles(f'gtTiles{_k}', _c, _v)
GREENS = {'oakA': leaf('gtOakA', '#55703a', '#4c6534'), 'oakB': leaf('gtOakB', '#617d3f', '#577238'), 'oakC': leaf('gtOakC', '#73884a', '#687c43'),
          'cyA': leaf('gtCyA', '#34502d', '#2e4728'), 'cyB': leaf('gtCyB', '#3e5b33', '#37512d'),
          'shA': leaf('gtShrubA', '#6c8143', '#62763d'), 'shB': leaf('gtShrubB', '#5d7139', '#546733'), 'shC': leaf('gtShrubC', '#858f4e', '#7a8447')}
STONES = ('sA', 'sA', 'sB', 'sB', 'sC', 'sD')

ROCKC = [('#bcae92', '#b0a286'), ('#a99b80', '#9d8f75'), ('#c6b99d', '#baad91'), ('#9e8f75', '#92836a'), ('#b5a88f', '#a99c83'), ('#c9bea6', '#bdb29a')]
ROCKM = [rockmat(f'gtBed{k}', c, v) for k, (c, v) in enumerate(ROCKC)]
ROCKM.append(rockmat('gtStain', '#918a7e', '#868074'))
STAIN = len(ROCKM) - 1
GM = [material('gtScrub', '#7d8946', 0.92, vary='#717d40', vary_scale=1.0 / (3.0 * S), bump=0.35, bump_scale=1.0 / (0.35 * S)),
      material('gtScrubD', '#66773b', 0.92, vary='#5c6c36', vary_scale=1.0 / (3.0 * S), bump=0.35, bump_scale=1.0 / (0.35 * S)),
      material('gtDry', '#a09d5e', 0.92, vary='#949153', vary_scale=1.0 / (3.0 * S), bump=0.3, bump_scale=1.0 / (0.3 * S)),
      rockmat('gtRockG', '#b2a68d', '#a69a81'),
      rockmat('gtRockD', '#9d907a', '#918470'),
      cavity(material('gtScree', '#bdb096', 0.92, vary='#aea086', vary_scale=1.0 / (1.2 * S), bump=0.6, bump_scale=1.0 / (0.3 * S)), 0.015, 0.6),
      material('gtGravel', '#cbc0a8', 0.9, vary='#bfb39a', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.15 * S)),
      masonry('gtStreet', '#c9bea6', '#9d937d', scale=1.0 / (0.55 * S), rough=0.86, vary='#beb39a')]
SCRUB, SCRUBD, DRY, ROCKG, ROCKD, SCREE, GRAVEL, STREET = range(8)


# ------------------------------------------------------------------ lines and outlines
def ccw(pts):
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return list(pts) if a > 0 else list(reversed(pts))


_OFF = {}


def offr(pts, d, closed=True):
    """A line moved d metres along its right-hand normals (outward for an anticlockwise outline), its corners mitred."""
    key = (tuple(pts), round(d, 4), closed)
    if key in _OFF:
        return _OFF[key]
    n = len(pts)
    m = n if closed else n - 1
    nr = []
    for k in range(m):
        (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        nr.append(((y1 - y0) / L, -(x1 - x0) / L))
    out = []
    for k in range(n):
        a, b = (nr[k - 1], nr[k % m]) if closed else (nr[max(k - 1, 0)], nr[min(k, m - 1)])
        dot = a[0] * b[0] + a[1] * b[1]
        out.append((pts[k][0] + d * (a[0] + b[0]) / (1 + dot), pts[k][1] + d * (a[1] + b[1]) / (1 + dot)))
    _OFF[key] = out
    return out


def spline(pts, per=16):
    """A Catmull-Rom curve through the points."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            t = k / per
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                    + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def resample(poly, ds):
    out = [poly[0]]
    prev, need = poly[0], ds
    for p in poly[1:]:
        seg = math.dist(prev, p)
        while seg >= need:
            t = need / seg
            prev = (prev[0] + (p[0] - prev[0]) * t, prev[1] + (p[1] - prev[1]) * t)
            out.append(prev)
            seg, need = math.dist(prev, p), ds
        need -= seg
        prev = p
    return out


def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def tidy(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-5 or abs(p[1] - out[-1][1]) > 1e-5:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-5 and abs(out[0][1] - out[-1][1]) < 1e-5:
        out.pop()
    return out


def arc(uc, r, zs, a0, a1, n=12):
    return [(uc + r * math.cos(a0 + (a1 - a0) * i / n), zs + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


# ------------------------------------------------------------------ the plan: levels and lines
HC = 0.5                                              # the courses' height: every wall shares one grid of courses
DEP = 0.5                                             # how deep a wall's skin of blocks is, in front of its core
ZT = 15.0                                             # the crag's top under the fortress
ZC = ZT + 0.25                                        # the courtyard's paving
ZW = 21.5                                             # the wall walk
STEP_IN = 2.6                                         # where the crag's top begins, behind the cliff's line
DMAX = 2.0                                            # the deepest the face goes in behind its line


def snap(z):
    return round(z / HC) * HC


def snap_up(z):
    return math.ceil(z / HC - 1e-6) * HC


def course_grid(z0, z1):
    zs = [z0]
    k = math.floor(z0 / HC + 1e-9) + 1
    while k * HC < z1 - 0.12:
        if k * HC > z0 + 0.12:
            zs.append(k * HC)
        k += 1
    zs.append(z1)
    return zs


OUT = ccw([(-14.0, -17.0), (2.0, -20.5), (16.0, -15.5), (17.0, 4.0), (-12.0, 5.0)])   # the outer walls' outer face
TW = 2.4                                              # their thickness
BRINK = [(-42.0, -19.0), (-30.0, -21.5), (-21.0, -22.5), (-11.0, -25.0), (0.0, -26.0), (10.0, -25.0), (20.0, -22.0), (26.0, -16.5),
         (30.0, -12.0), (33.0, -6.0), (35.0, 1.5), (37.5, 10.0), (39.0, 20.0)]      # the cliff's line, the crag on its left
RIDGE = [(15.0, -9.5), (21.0, -10.5), (25.0, -9.5), (28.5, -6.5), (31.0, -2.0), (33.5, 4.0)]
RIDGE_Z = [ZT, ZT - 0.9, ZT - 2.0, ZT - 3.8, ZT - 6.5, ZT - 11.0]
C0 = (-2.0, -4.0)                                     # the town's terraces ring round this point on the left
R0, R1, R2 = 18.0, 24.5, 30.0                         # the terraces' edges
T1, T2, T3 = 11.6, 7.4, 2.0                           # their levels
TOWN_A = (118.0, 126.0, 196.0, 206.0)                 # the town's angles: fading in, full, full, fading out

# ------------------------------------------------------------------ the ground on a grid of heights
GX0, GSTEP = -37.0, 0.35
GN = int(round(74.0 / GSTEP)) + 1
_g = GX0 + GSTEP * np.arange(GN)
XX, YY = np.meshgrid(_g, _g)
RR = np.hypot(XX, YY)


def nsst(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def npnoise(f, seed):
    return (np.sin(XX * f + seed * 1.3) * np.cos(YY * f * 1.13 + seed * 0.7) + 0.5 * np.sin((XX * 0.71 - YY * 0.69) * f * 2.1 + seed * 2.9)
            + 0.25 * np.cos((XX * 0.37 + YY * 0.93) * f * 4.3 + seed * 5.1)) / 1.75


def line_field(pts, closed=False):
    """Each grid point's distance to a line, signed (positive on its left), the distance along it of the nearest point, and that point."""
    best = np.full(XX.shape, 1e9)
    sgn, uu, qx, qy = np.ones(XX.shape), np.zeros(XX.shape), np.zeros(XX.shape), np.zeros(XX.shape)
    u0 = 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + ([pts[0]] if closed else [])):
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        if L2 < 1e-9:
            continue
        t = np.clip(((XX - ax) * dx + (YY - ay) * dy) / L2, 0.0, 1.0)
        px, py = ax + t * dx, ay + t * dy
        d = np.hypot(XX - px, YY - py)
        m = d < best
        best = np.where(m, d, best)
        sgn = np.where(m, np.where(dx * (YY - ay) - dy * (XX - ax) >= 0.0, 1.0, -1.0), sgn)
        uu = np.where(m, u0 + t * math.sqrt(L2), uu)
        qx, qy = np.where(m, px, qx), np.where(m, py, qy)
        u0 += math.sqrt(L2)
    return best * sgn, uu, qx, qy


def nledges(h, w, L=2.2, seed=1.0):
    """Ground falling in ledges of rock, weight w."""
    q = h + 0.9 * npnoise(0.09, seed)
    k = q / L
    fl = np.floor(k)
    led = L * (fl + nsst(0.55, 1.0, k - fl)) - (q - h)
    return h + (led - h) * w


BR_LINE = resample(spline(BRINK), 0.25)
SDA, UA, _, _ = line_field(resample(BR_LINE, 1.0))
OUTX = offr(OUT, 4.0)                                 # the summit round the fortress
SDO, _, QOX, QOY = line_field(OUTX, closed=True)
DC = np.maximum(-SDO, 0.0)
VX, VY = XX - QOX, YY - QOY
VL = np.hypot(VX, VY) + 1e-9
VX, VY = VX / VL, VY / VL
QV = QOX * VX + QOY * VY
RRIM = REACH - 0.8
TRIM = -QV + np.sqrt(np.maximum(QV * QV - (QOX ** 2 + QOY ** 2 - RRIM ** 2), 0.0))
ZG = ZT * (1.0 - np.clip(DC / np.maximum(TRIM, 1.0), 0.0, 1.0)) ** 1.35
ZG = nledges(ZG, 0.9 * nsst(0.5, 3.0, DC), L=1.8)
SDR, URG, _, _ = line_field(RIDGE)
_cum = [0.0]
for (ax, ay), (bx, by) in zip(RIDGE, RIDGE[1:]):
    _cum.append(_cum[-1] + math.hypot(bx - ax, by - ay))
DR = np.abs(SDR)
ZR = np.interp(URG, _cum, RIDGE_Z) - 0.85 * np.maximum(DR - 1.9, 0.0) - 0.05 * np.maximum(DR - 1.9, 0.0) ** 2
ZR = nledges(ZR, 0.6 * nsst(2.5, 5.0, DR), seed=2.0)
RHO = np.hypot(XX - C0[0], YY - C0[1])
THETA = np.degrees(np.arctan2(YY - C0[1], XX - C0[0])) % 360.0
WT = nsst(TOWN_A[0], TOWN_A[1], THETA) * (1.0 - nsst(TOWN_A[2], TOWN_A[3], THETA))
ZTN = np.full(XX.shape, ZT)
for _R, _hi, _lo, _end in ((R0, ZT, T1, 198.0), (R1, T1, T2, 198.0), (R2, T2, T3, 196.0)):
    _w = 4.0 * np.maximum(nsst(_end + 0.5, _end + 5.0, THETA), 1.0 - nsst(122.0, 127.5, THETA)) + 0.02   # a sharp step behind its wall, a slope past it
    ZTN = ZTN - (_hi - _lo) * nsst(_R - _w / 2, _R + _w / 2, RHO)
TOP = np.maximum(ZG, ZR)
TOP = TOP + (ZTN - TOP) * WT
_fg, _ft = 1.0 - nsst(REACH - 6.5, REACH - 0.6, RR), 1.0 - nsst(REACH - 4.5, REACH - 0.6, RR)
TOP = TOP * (_fg + (_ft - _fg) * WT)
# the cliff's foot: talus heaped below the face, most below the gullies
_GU = []
for gx, gy, gw, gd in ((-24.0, -22.3, 2.0, 1.6), (-6.0, -25.7, 1.8, 1.8), (12.5, -24.4, 1.6, 1.5), (27.5, -14.8, 1.5, 1.4)):
    _i = min(range(len(BR_LINE)), key=lambda i: (BR_LINE[i][0] - gx) ** 2 + (BR_LINE[i][1] - gy) ** 2)
    _GU.append((_i * 0.25, gw, gd))
GULLY = _GU
CONES = sum(gd * np.exp(-((UA - gu) / (gw * 1.8)) ** 2) for gu, gw, gd in GULLY)
FL = (1.3 + 1.2 * CONES) * nsst(-8.0, 0.4, SDA) ** 1.6 + 0.45 + 0.3 * npnoise(0.2, 4.0)
FL = FL * (1.0 - nsst(REACH - 5.0, REACH - 0.6, RR))
HM = np.where(SDA < STEP_IN - 0.45, FL, FL + (np.maximum(TOP, FL) - FL) * nsst(STEP_IN - 0.45, STEP_IN, SDA))
HM = np.where(RR > REACH - 0.3, 0.0, HM)
HML, TOPL, FLL, SDAL, WTL, RHOL, DCL, DRL, THETAL = (a.tolist() for a in (HM, TOP, FL, SDA, WT, RHO, DC, DR, THETA))


def look(Gd, x, y):
    fx, fy = (x - GX0) / GSTEP, (y - GX0) / GSTEP
    i, j = min(max(int(fx), 0), GN - 2), min(max(int(fy), 0), GN - 2)
    tx, ty = min(max(fx - i, 0.0), 1.0), min(max(fy - j, 0.0), 1.0)
    r0, r1 = Gd[j], Gd[j + 1]
    return (r0[i] + (r0[i + 1] - r0[i]) * tx) * (1 - ty) + (r1[i] + (r1[i + 1] - r1[i]) * tx) * ty


def ground_m(x, y):
    return look(HML, x, y)


def H(x, y):
    return look(HML, x / S, y / S) * S


def pick(z, nzl, x, y):
    mx, my = x / S, y / S
    r = math.hypot(mx, my)
    if r > REACH - 1.2:
        return SCRUB
    zm = z / S
    sa = look(SDAL, mx, my)
    if nzl < 0.72:
        return ROCKD if nz(mx * 0.07, my * 0.07, 1.9) > 0.15 else ROCKG
    if sa < STEP_IN - 0.5:
        if sa > -2.2 - 2.4 * (0.5 + 0.5 * nz(mx * 0.06, my * 0.06, 5.2)) and zm > 0.6:
            return SCREE
    elif look(DCL, mx, my) < 0.4 and zm > ZT - 0.3:
        return GRAVEL
    elif look(WTL, mx, my) > 0.5 and look(RHOL, mx, my) < R2 + 0.3:
        return STREET
    elif look(DRL, mx, my) < 1.9 and zm > ZT - 7.0:
        return GRAVEL
    n = nz(mx * 0.06, my * 0.06, 8.8) + 0.25 * nz(mx * 0.13, my * 0.13, 3.1)
    if n > 0.35:
        return DRY
    if n < -0.45:
        return ROCKG
    return SCRUBD if n < -0.1 else SCRUB


stage('fields')
land = ground_tile(H, GM, pick, rings=140 if FAST else 300, segs=420 if FAST else 900)
stage('ground')

# ------------------------------------------------------------------ the cliff: beds of limestone, undercut, jointed and gullied
BEDS, BKIND = [], []
_z = -2.0
while _z < ZT + 4.0:
    BEDS.append(_z)
    BKIND.append(rng.choices((0, 1, 2), (0.5, 0.3, 0.2))[0])
    _z += rng.uniform(0.8, 2.0)
BEDS.append(_z)
BREC = [rng.uniform(0.5, 1.1) if k == 0 else (rng.uniform(0.1, 0.3) if k == 1 else rng.uniform(0.4, 0.9)) for k in BKIND]
BCOL = []
for _i in range(len(BEDS)):
    _c = rng.randrange(len(ROCKC))
    while BCOL and _c == BCOL[-1]:
        _c = rng.randrange(len(ROCKC))
    BCOL.append(_c)
BLOCKS = []
for _i in range(len(BEDS) - 1):
    _br = random.Random(500 + _i)
    _u, _bs, _os = -_br.uniform(0.0, 4.0), [], []
    while _u < 140.0:
        _bs.append(_u)
        _os.append(_br.uniform(-0.45, 0.45))
        _u += _br.uniform(2.0, 5.5)
    _bs.append(_u)
    BLOCKS.append((_bs, _os))


def bed_of(z):
    i = 0
    while i + 2 < len(BEDS) and BEDS[i + 1] <= z:
        i += 1
    return i


def block_of(i, u):
    bs = BLOCKS[i][0]
    j = 0
    while j + 2 < len(bs) and bs[j + 1] <= u:
        j += 1
    return j, min(u - bs[j], bs[j + 1] - u)


def face_d(u, z, zt, zf, w):
    """How far the face stands out from its line at u, z (metres; in is negative)."""
    i = bed_of(z)
    t = min(max((z - BEDS[i]) / (BEDS[i + 1] - BEDS[i]), 0.0), 1.0)
    a = BREC[i] * (0.75 + 0.5 * nz(u * 0.1, i * 1.7, 2.0))
    k = BKIND[i]
    if k == 0:                                        # undercut: its foot cut in under a jutting top, a ledge below it
        d = -a * (1.0 - sst(0.1, 0.75, t))
    elif k == 1:                                      # a bench: upright
        d = -a * (1.0 - sst(0.0, 0.3, t))
    else:                                             # weathered back, leaning up to its top
        d = -a * sst(0.25, 1.0, t)
    d -= 0.22 * sst(0.82, 1.0, t) ** 2
    j, e = block_of(i, u)                             # the bed's blocks, each stepped in or out, a rounded joint between
    d += BLOCKS[i][1][j] - 0.4 * (1.0 - sst(0.05, 0.25, e))
    d += 0.9 * nz(u * 0.05, z * 0.04, 7.0) + 0.25 * nz(u * 0.3, z * 0.3, 8.0)
    for ug, wg, dg in GULLY:
        if abs(u - ug) < 3.0 * wg:
            d -= dg * math.exp(-((u - ug) / wg) ** 2) * (0.6 + 0.4 * sst(zt, zf, z))
    d += 0.6 * (1.0 - (z - zf) / max(zt - zf, 0.5))   # its foot stands a little out: the face leans back
    d -= 0.8 * sst(zt - 1.4, zt, z) ** 2               # its brink rounding back onto the top
    return min(max(d * w, -DMAX), 1.4)


CROWNS = {}


def blob(role, x, y, z, r, squat):
    CROWNS.setdefault(role, []).append((PL.p(x, y, z), r * S, squat))


def curtain():
    NR = 70 if FAST else 96
    cols = []
    for idx, ((x, y), (xa, ya), (xb, yb)) in enumerate(zip(BR_LINE, [BR_LINE[0]] + BR_LINE[:-1], BR_LINE[1:] + [BR_LINE[-1]])):
        if math.hypot(x, y) > REACH - 2.2:
            continue
        L = math.hypot(xb - xa, yb - ya)
        nx, ny = (yb - ya) / L, -(xb - xa) / L
        zt = look(TOPL, x - nx * (STEP_IN + 0.6), y - ny * (STEP_IN + 0.6))
        zf = look(FLL, x + nx * 1.0, y + ny * 1.0)
        if zt - zf < 0.9:
            continue
        u = idx * 0.25
        w = sst(0.9, 5.0, zt - zf)
        ring, mats = [], []
        for k in range(NR + 1):
            z = zf - 0.8 + (zt - zf + 0.8) * k / NR
            d = face_d(u, z, zt, zf, w)
            ring.append((x + nx * d, y + ny * d, z))
        dt = face_d(u, zt, zt, zf, w)
        for s_, dz in ((0.35, 0.04), (1.0, 0.05)):
            ring.append((x + nx * (dt - s_), y + ny * (dt - s_), zt + dz))
        for back, dz in ((STEP_IN + 0.9, 0.05), (STEP_IN + 1.7, -0.8)):
            xi, yi = x - nx * back, y - ny * back
            ring.append((xi, yi, look(TOPL, xi, yi) + dz))
        cols.append((idx, x, y, nx, ny, u, zt, zf, w, ring))
    bm = bmesh.new()
    vs = [[bm.verts.new(PL.p(*p)) for p in c[9]] for c in cols]
    for c in range(len(cols) - 1):
        if cols[c + 1][0] != cols[c][0] + 1:
            continue
        idx, x, y, nx, ny, u, zt, zf, w, ring = cols[c]
        st = nz(u * 0.22, 0.0, 11.0)
        slen = 2.0 + 6.0 * max(0.0, nz(u * 0.1, 1.0, 12.0) + 0.3)
        for k in range(len(ring) - 1):
            f = bm.faces.new((vs[c][k], vs[c + 1][k], vs[c + 1][k + 1], vs[c][k + 1]))
            zc = (ring[k][2] + ring[k + 1][2]) / 2
            if k >= NR:
                f.material_index = BCOL[bed_of(zt - 0.5)]
            elif st > 0.3 and zt - 0.8 - slen < zc < zt - 0.6:
                f.material_index = STAIN
            else:
                i = bed_of(zc)
                j = block_of(i, u)[0]
                f.material_index = BCOL[i] if (j * 7 + i) % 4 else BCOL[i + 1]
    multi('cliffFace', bm, ROCKM, smooth=False)
    # scrub on the wider ledges
    sr = random.Random(77)
    for c in range(0, len(cols), 3):
        idx, x, y, nx, ny, u, zt, zf, w, ring = cols[c]
        for i in range(1, len(BEDS) - 1):
            zl = BEDS[i]
            if zl < zf + 1.2 or zl > zt - 1.0:
                continue
            d_lo, d_hi = face_d(u, zl - 0.05, zt, zf, w), face_d(u, zl + 0.3, zt, zf, w)
            if d_lo - d_hi < 0.35 or sr.random() > 0.5:
                continue
            dd = (d_lo + d_hi) / 2 + 0.1
            px, py = x + nx * dd, y + ny * dd
            role = sr.choice(('shA', 'shB', 'shA', 'shC'))
            for _ in range(sr.randint(1, 3)):
                rr = sr.uniform(0.3, 0.6)
                blob(role, px + sr.uniform(-0.5, 0.5), py + sr.uniform(-0.2, 0.2), zl + rr * 0.4, rr, 0.75)


curtain()
stage('cliff')


# ------------------------------------------------------------------ walls of coursed stone blocks
class Face:
    """One straight face of an outline: u along it from its first point, d out along its right-hand normal."""

    def __init__(self, pts, k, closed=True):
        n = len(pts)
        m = n if closed else n - 1
        self.pts, self.k, self.closed, self.n = pts, k, closed, n
        (self.x0, self.y0), (x1, y1) = pts[k], pts[(k + 1) % n]
        self.L = math.hypot(x1 - self.x0, y1 - self.y0)
        self.ex, self.ey = (x1 - self.x0) / self.L, (y1 - self.y0) / self.L
        self.nx, self.ny = self.ey, -self.ex
        self.mit0, self.mit1 = closed or k > 0, closed or k < m - 1

    def P(self, u, d):
        if u <= 1e-6 and self.mit0:
            return offr(self.pts, d, self.closed)[self.k]
        if u >= self.L - 1e-6 and self.mit1:
            return offr(self.pts, d, self.closed)[(self.k + 1) % self.n]
        return (self.x0 + self.ex * u + self.nx * d, self.y0 + self.ey * u + self.ny * d)

    def at(self, u, d=0.0):
        return (self.x0 + self.ex * u + self.nx * d, self.y0 + self.ey * u + self.ny * d)

    def relief(self, role, d0, d1, prof):
        K.relief(role, self.x0, self.y0, self.nx, self.ny, d0, d1, prof)

    def side(self, role, u, w, prof):
        x, y = self.at(u)
        K.side_prism(role, x, y, self.nx, self.ny, w, prof)

    def vis(self, lim=-0.2):
        return self.nx * CAM[0] + self.ny * CAM[1] > lim


def stone_block(role, F, u0, u1, za, zb, rings):
    """One stone, lofted through rings of (d, shrink at u0, shrink at u1, shrink in z) from its back to its face."""
    bm = K.bm(role)
    vs = []
    for d, s0, s1, sz in rings:
        a, b = F.P(u0 + s0, d), F.P(u1 - s1, d)
        vs.append([bm.verts.new(PL.p(a[0], a[1], za + sz)), bm.verts.new(PL.p(b[0], b[1], za + sz)),
                   bm.verts.new(PL.p(b[0], b[1], zb - sz)), bm.verts.new(PL.p(a[0], a[1], zb - sz))])
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    for r0, r1 in zip(vs, vs[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))


def skin(pts, z0, z1, closed=True, holes=None, depth=DEP, full=0.0, seed=0, plain='plain', bl=(0.7, 1.3), c=0.045, roles=STONES,
         lim=-0.2, pr_max=0.035, edges=None):
    """A wall's face of coursed stone blocks along a line, from z0 to z1, its courses on the shared grid, its blocks in running
    bond, each its own tone and standing out its own hair, chamfered round its face so every joint reads; mitred round the
    corners. holes: {edge: [(u0, u1, z0, z1)]} left open for openings. With `full` the blocks run right through a wall that
    thick (a parapet, a belfry), dressed on both faces; else they are `depth` deep in front of a core. A face turned away
    from the camera is one plain slab in `plain` (none when plain is None)."""
    br = random.Random(seed)
    n = len(pts)
    m = n if closed else n - 1
    zs = course_grid(z0, z1)
    for k in range(m):
        if edges is not None and k not in edges:
            continue
        F = Face(pts, k, closed)
        L = F.L
        if not full and not F.vis(lim):
            if plain:
                K.solid(plain, [F.P(0.0, -depth), F.P(L, -depth), F.P(L, 0.0), F.P(0.0, 0.0)], z0, z1)
            continue
        hs = (holes or {}).get(k, ())
        for i in range(len(zs) - 1):
            za, zb = zs[i], zs[i + 1]
            cuts = sorted((max(h[0], 0.0), min(h[1], L)) for h in hs if h[2] < zb - 0.03 and h[3] > za + 0.03)
            runs, cur = [], 0.0
            for a, b in cuts:
                if a > cur + 0.02:
                    runs.append((cur, a))
                cur = max(cur, b)
            if cur < L - 0.02:
                runs.append((cur, L))
            for ra, rb in runs:
                if rb - ra < 0.12:
                    continue
                us = [ra]
                u = ra + (br.uniform(0.25, 1.0) * bl[1] if ra == 0.0 else br.uniform(*bl))
                while u < rb - 0.3:
                    us.append(u)
                    u += br.uniform(*bl)
                us.append(rb)
                for u0, u1 in zip(us, us[1:]):
                    m0, m1 = u0 <= 1e-6 and F.mit0, u1 >= L - 1e-6 and F.mit1
                    cc = c if u1 - u0 > 2 * c + 0.05 else 0.0
                    pr = 0.012 if (m0 or m1) else br.uniform(0.0, pr_max)
                    s0, s1 = (0.0 if m0 else cc), (0.0 if m1 else cc)
                    if cc == 0.0:
                        rings = [(-(full + pr) if full else -depth, 0.0, 0.0, 0.0), (pr, 0.0, 0.0, 0.0)]
                    elif full:
                        pb = 0.012 if (m0 or m1) else br.uniform(0.0, pr_max)
                        rings = [(-full - pb, s0, s1, cc), (-full - pb + cc, 0.0, 0.0, 0.0), (pr - cc, 0.0, 0.0, 0.0), (pr, s0, s1, cc)]
                    else:
                        rings = [(-depth, 0.0, 0.0, 0.0), (pr - cc, 0.0, 0.0, 0.0), (pr, s0, s1, cc)]
                    stone_block(br.choice(roles), F, u0, u1, za, zb, rings)


def core(pts, z0, z1, depth=DEP, role='core'):
    K.solid(role, offr(pts, -(depth - 0.03)), z0, z1)


def ring_solid(role, pts, d0, d1, z0, z1):
    """A ring between two offsets of an outline (d0 > d1), z0 to z1: a wall's core, its walk."""
    a, b = offr(pts, d0), offr(pts, d1)
    n = len(pts)
    for k in range(n):
        j = (k + 1) % n
        K.solid(role, [a[k], a[j], b[j], b[k]], z0, z1)


def scarp(pts, z0, n=5, out=0.75, seed=0):
    """A battered foot stepping in a course at a time."""
    for j in range(n):
        o = out * (1.0 - j / n)
        skin(offr(pts, o), z0 + j * HC, z0 + (j + 1) * HC, depth=DEP + o, seed=seed + j)
    return z0 + n * HC


def cordon(pts, z, r=0.3, role='trim'):
    """The round moulding at the top of the battered foot."""
    for a0, a1 in ((-90, -45), (-45, 0), (0, 45), (45, 90)):
        K.band(role, pts, z + r * math.sin(math.radians(a0)) - 0.004, z + r * math.sin(math.radians(a1)) + 0.004,
               r * math.cos(math.radians((a0 + a1) / 2)))


def parapet(pts, z0, zc, zt, thick, closed=True, seed=0, mw=1.15, cw=0.8, slits=True):
    """A parapet of blocks right through it: its breastwork to zc, then Guelph (square-topped) merlons to zt with real crenels
    between them, coped; arrow loops through every other merlon on the faces the camera sees."""
    holes, mers = {}, {}
    m = len(pts) if closed else len(pts) - 1
    for k in range(m):
        F = Face(pts, k, closed)
        nc = max(1, int(round((F.L - mw) / (mw + cw))))
        mm = (F.L - nc * cw) / (nc + 1)
        hs = [(mm * (j + 1) + cw * j, mm * (j + 1) + cw * (j + 1), zc, zt + 1.0) for j in range(nc)]
        ms = [(0.0 if j == 0 else hs[j - 1][1], hs[j][0] if j < nc else F.L) for j in range(nc + 1)]
        holes[k] = list(hs)
        if slits and F.vis() and zt - zc >= 1.4:
            for j, (a, b) in enumerate(ms):
                if 0 < j < nc and j % 2 == 1:
                    u = (a + b) / 2
                    holes[k].append((u - 0.12, u + 0.12, zc + HC, zc + 2 * HC))
        mers[k] = (F, hs, ms)
    skin(pts, z0, zt, closed, holes, full=thick, seed=seed)
    for k, (F, hs, ms) in mers.items():
        for a, b, *_ in hs:
            K.solid('trim', [F.P(a + 0.01, 0.07), F.P(b - 0.01, 0.07), F.P(b - 0.01, -thick - 0.07), F.P(a + 0.01, -thick - 0.07)], zc - 0.03, zc + 0.1)
        for a, b in ms:
            a2 = a if (a <= 1e-6 and F.mit0) else a - 0.05
            b2 = b if (b >= F.L - 1e-6 and F.mit1) else b + 0.05
            K.solid('trim', [F.P(a2, 0.07), F.P(b2, 0.07), F.P(b2, -thick - 0.07), F.P(a2, -thick - 0.07)], zt - 0.03, zt + 0.15)


def edge_facing(pts, nx, ny):
    """The edge of an outline whose normal best matches (nx, ny)."""
    return max(range(len(pts)), key=lambda k: Face(pts, k).nx * nx + Face(pts, k).ny * ny)


def square(cx, cy, half_x, half_y=None):
    hy = half_x if half_y is None else half_y
    return ccw([(cx - half_x, cy - hy), (cx + half_x, cy - hy), (cx + half_x, cy + hy), (cx - half_x, cy + hy)])


# ------------------------------------------------------------------ openings: holes in the blocks, and what fills them
FILLS = []


def fill_slit(F, uc, zb, zt, w, back, plate=True):
    if plate:
        F.relief('dark', back + 0.01, back + 0.05, rect(uc - w / 2 - 0.02, zb - 0.02, uc + w / 2 + 0.02, zt + 0.02))
    F.relief('trim', -0.1, 0.13, rect(uc - w / 2 - 0.2, zb - 0.16, uc + w / 2 + 0.2, zb + 0.02))
    F.relief('trim', -0.1, 0.08, rect(uc - w / 2 - 0.16, zt - 0.02, uc + w / 2 + 0.16, zt + 0.14))


def slit(holes, pts, k, uc, zb, n=3, w=0.32, closed=True, back=-DEP):
    zt = zb + n * HC
    holes.setdefault(k, []).append((uc - w / 2, uc + w / 2, zb, zt))
    FILLS.append(lambda: fill_slit(Face(pts, k, closed), uc, zb, zt, w, back))


def fill_arch(F, uc, zb, zs, w, ring, zt, back, kind, grille=False, infill='sB'):
    r = w / 2
    uL, uR = uc - r - ring, uc + r + ring
    poly = tidy([(uL, zs), (uc - r, zs)] + arc(uc, r, zs, math.pi, 0.0, 14)[1:-1] + [(uc + r, zs), (uR, zs), (uR, zt), (uL, zt)])
    F.relief(infill, back - 0.02, -0.005, poly)                     # the stones over the arch, its curved reveal
    nv = max(5, int(round(math.pi * (r + ring / 2) / 0.42)))
    nv += 1 - nv % 2
    ro = r + ring - 0.08
    for j in range(nv):                                              # the voussoirs, a keystone at the crown
        a0, a1 = math.pi * (1 - j / nv) - 0.014, math.pi * (1 - (j + 1) / nv) + 0.014
        rr = ro + (0.1 if j == nv // 2 else 0.0)
        inner = [(uc + r * math.cos(a), zs + r * math.sin(a)) for a in (a0, (a0 + a1) / 2, a1)]
        outer = [(uc + rr * math.cos(a), zs + rr * math.sin(a)) for a in (a1, (a0 + a1) / 2, a0)]
        F.relief('trim', -0.04, 0.07, inner + outer)
    shape = tidy([(uc - r - 0.02, zb - 0.02), (uc + r + 0.02, zb - 0.02)] + arc(uc, r + 0.02, zs, 0.0, math.pi, 14))
    if kind == 'win':
        F.relief('dark', back + 0.01, back + 0.05, shape)
        F.relief('trim', -0.1, 0.16, rect(uc - r - 0.2, zb - 0.16, uc + r + 0.2, zb + 0.02))
        if grille:
            nb = max(2, int(w / 0.24))
            for i in range(1, nb):
                u = uc - r + w * i / nb
                top = zs + math.sqrt(max(r * r - (u - uc) ** 2, 0.0))
                F.relief('ironD', back + 0.16, back + 0.22, rect(u - 0.03, zb - 0.02, u + 0.03, top + 0.02))
            F.relief('ironD', back + 0.14, back + 0.2, rect(uc - r - 0.02, zs - 0.03, uc + r + 0.02, zs + 0.03))
    elif kind == 'door':
        db = back + 0.02
        for s in (-1, 1):                                            # two leaves of planks, a hair apart, iron straps across
            if s < 0:
                leaf = tidy([(uc - r - 0.02, zb - 0.02), (uc - 0.025, zb - 0.02), (uc - 0.025, zs + r * 0.999)] + arc(uc, r + 0.02, zs, math.pi / 2, math.pi, 7))
            else:
                leaf = tidy([(uc + 0.025, zb - 0.02), (uc + r + 0.02, zb - 0.02)] + arc(uc, r + 0.02, zs, 0.0, math.pi / 2, 7) + [(uc + 0.025, zs + r * 0.999)])
            F.relief('door', db - 0.03, db + 0.08, leaf)
            for zz in (zb + 0.45, zb + (zs - zb) * 0.55 + 0.2, zs + r * 0.45):
                u0, u1 = sorted((uc + s * 0.06, uc + s * (math.sqrt(max(r * r - max(zz - zs, 0.0) ** 2, 0.0)) - 0.08)))
                F.relief('ironD', db + 0.06, db + 0.12, rect(u0, zz - 0.06, u1, zz + 0.06))
        F.relief('trim', back - 0.05, 0.35, rect(uc - r - 0.25, zb - 0.25, uc + r + 0.25, zb + 0.01))
    elif kind == 'open':
        K.solid('trim', [F.P(uc - r - 0.05, 0.1), F.P(uc + r + 0.05, 0.1), F.P(uc + r + 0.05, back - 0.06), F.P(uc - r - 0.05, back - 0.06)], zb - 0.04, zb + 0.12)


def arch_open(holes, pts, k, uc, zb, w, spring, ring, kind, closed=True, back=-DEP, **kw):
    """An arched opening in edge k of an outline: the holes it leaves in the courses, and what fills it."""
    zs = snap(zb + spring)
    zt = snap_up(zs + w / 2 + ring + 0.1)
    holes.setdefault(k, []).extend([(uc - w / 2, uc + w / 2, zb, zs), (uc - w / 2 - ring, uc + w / 2 + ring, zs, zt)])
    FILLS.append(lambda: fill_arch(Face(pts, k, closed), uc, zb, zs, w, ring, zt, back, kind, **kw))


def fill_rect(F, uc, zb, zt, w, depth, kind, shut=None, frame='trim'):
    a, b = uc - w / 2, uc + w / 2
    if kind == 'door':
        F.relief(frame, -0.05, 0.09, rect(a - 0.2, zb - 0.1, a, zt))
        F.relief(frame, -0.05, 0.09, rect(b, zb - 0.1, b + 0.2, zt))
        F.relief(frame, -0.05, 0.13, rect(a - 0.3, zt, b + 0.3, zt + 0.26))
        db = -depth + 0.05
        F.relief('door', db - 0.03, db + 0.04, rect(a - 0.02, zb - 0.02, b + 0.02, zt + 0.02))
        hh = zt - zb
        for s in (-1, 1):
            u0, u1 = sorted((uc + s * 0.07, uc + s * (w / 2 - 0.11)))
            F.relief('door', db, db + 0.1, rect(u0, zb + 0.2, u1, zb + 0.42 * hh))
            F.relief('door', db, db + 0.1, rect(u0, zb + 0.52 * hh, u1, zt - 0.14))
        F.relief(frame, db - 0.05, 0.3, rect(a - 0.22, zb - 0.2, b + 0.22, zb + 0.01))
        return
    bw = 0.14
    F.relief(frame, -0.05, 0.07, rect(a - bw, zt, b + bw, zt + bw))
    F.relief(frame, -0.05, 0.07, rect(a - bw, zb, a, zt))
    F.relief(frame, -0.05, 0.07, rect(b, zb, b + bw, zt))
    F.relief(frame, -0.05, 0.19, rect(a - bw - 0.08, zb - 0.16, b + bw + 0.08, zb + 0.02))
    gb = -depth + 0.1
    if kind == 'bars':                                               # a prison window: dark inside, iron bars set in it
        F.relief('dark', -depth + 0.01, -depth + 0.05, rect(a - 0.02, zb - 0.02, b + 0.02, zt + 0.02))
        for i in range(1, 4):
            u = a + w * i / 4
            F.relief('ironD', -0.16, -0.1, rect(u - 0.03, zb - 0.02, u + 0.03, zt + 0.02))
        F.relief('ironD', -0.18, -0.12, rect(a - 0.02, zb + (zt - zb) * 0.5 - 0.03, b + 0.02, zb + (zt - zb) * 0.5 + 0.03))
        return
    F.relief('glass', gb - 0.03, gb + 0.02, rect(a - 0.02, zb - 0.02, b + 0.02, zt + 0.02))
    F.relief('sash', gb, gb + 0.07, rect(uc - 0.045, zb, uc + 0.045, zt))
    zm = zb + 0.62 * (zt - zb)
    F.relief('sash', gb, gb + 0.07, rect(a, zm - 0.045, b, zm + 0.045))
    for poly in (rect(a, zb, a + 0.07, zt), rect(b - 0.07, zb, b, zt), rect(a, zt - 0.07, b, zt), rect(a, zb, b, zb + 0.07)):
        F.relief('sash', gb - 0.01, gb + 0.06, poly)
    if shut:                                                         # shutters folded back against the wall
        F.relief(shut, 0.0, 0.06, rect(a - bw - w / 2 - 0.02, zb, a - bw - 0.02, zt))
        F.relief(shut, 0.0, 0.06, rect(b + bw + 0.02, zb, b + bw + w / 2 + 0.02, zt))


def rect_open(holes, pts, k, uc, zb, w, h, kind, depth, closed=True, **kw):
    zt = zb + h
    holes.setdefault(k, []).append((uc - w / 2, uc + w / 2, zb, zt))
    FILLS.append(lambda: fill_rect(Face(pts, k, closed), uc, zb, zt, w, depth, kind, **kw))


def run_fills():
    while FILLS:
        FILLS.pop(0)()


# ------------------------------------------------------------------ roofs of coursed tiles
def loft(role, rings):
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(*p)) for p in r] for r in rings]
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            bm.faces.new((a[i], a[j], b[j], b[i]))


def strut(role, a, b, w, h):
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


def hip_roof(role, frame, w, d, z, pitch=24.0, ov=0.45, course=0.5, lip=0.06, ridge='ridge', rise=None, lam=0.34, amp=0.085):
    """A hipped roof (a pyramid when square) over a w x d rectangle in a local frame (frame(u, v) gives the plan point), its
    eave at the walls' line at z: rows of channel tiles running down each slope, in courses, each course's foot standing
    proud of the one above it with the tiles' rounded ends along it; ridge tiles up its hips and along its top. Returns its top."""
    W, D = w / 2 + ov, d / 2 + ov
    hm = min(W, D)
    tp = math.tan(math.radians(pitch)) if rise is None else rise / hm
    z_e = z - ov * tp
    step = lam / 7
    bm = K.bm(role)

    def wave(s):
        return amp * abs(math.sin(math.pi * s / lam)) ** 0.65

    sides = ((W, lambda s, i: (s, -D + i)), (D, lambda s, i: (W - i, s)), (W, lambda s, i: (-s, D - i)), (D, lambda s, i: (-W + i, -s)))
    n = max(2, round(hm / course))
    for half, uv in sides:
        for k in range(n):
            i0, i1 = hm * k / n, min(hm * (k + 1) / n, hm - 0.02)
            h0, h1 = half - i0, max(half - i1, 0.0)
            if h0 < 0.03:
                continue
            ss = [-h0] + [m * step for m in range(math.floor(-h0 / step) + 1, math.ceil(h0 / step))] + [h0]
            z0, z1 = z_e + i0 * tp, z_e + i1 * tp
            rows = []
            for kind in range(3):
                row = []
                for s_ in ss:
                    if kind == 0:
                        q, zz = (s_, i0), z0 - 0.05
                    elif kind == 1:
                        q, zz = (s_, i0), z0 + lip + wave(s_)
                    else:
                        sc = min(max(s_, -h1), h1)
                        q, zz = (sc, i1), z1 + 0.6 * wave(sc)
                    row.append(bm.verts.new(PL.p(*frame(*uv(*q)), zz)))
                rows.append(row)
            for ra, rb in zip(rows, rows[1:]):
                for j in range(len(ss) - 1):
                    if rb[j].co != rb[j + 1].co or ra[j].co != ra[j + 1].co:
                        bm.faces.new((ra[j], ra[j + 1], rb[j + 1], rb[j]))
    zr = z_e + (hm - 0.02) * tp
    for (eu, ev), (qu, qv) in (((-W, -D), (-W + hm, -D + hm)), ((W, -D), (W - hm, -D + hm)), ((W, D), (W - hm, D - hm)), ((-W, D), (-W + hm, D - hm))):
        strut(ridge, (*frame(eu, ev), z_e + lip + amp + 0.03), (*frame(qu, qv), zr + amp + 0.06), 0.26, 0.2)
    if abs(W - D) > 0.1:
        strut(ridge, (*frame(-W + hm, -D + hm), zr + amp + 0.06), (*frame(W - hm, D - hm), zr + amp + 0.06), 0.3, 0.22)
    return zr + amp


def axis_frame(cx, cy):
    return lambda u, v: (cx + u, cy + v)


stage('helpers')

# ------------------------------------------------------------------ the outer walls: battered foot, cordon, walls, walk, merlons
F_OUT = [Face(OUT, k) for k in range(len(OUT))]
OH = {}
for k, us in ((0, (4.6, 8.6, 12.6)), (1, (3.2, 7.2, 11.0)), (4, (6.9, 16.4, 18.9))):
    for u in us:
        slit(OH, OUT, k, u, 18.0)
ZS_ = scarp(OUT, ZT - 1.0, n=5, out=0.75, seed=11)
cordon(OUT, ZS_, 0.3)
skin(OUT, ZS_, ZW, holes=OH, seed=12)
ring_solid('core', OUT, -(DEP - 0.03), -(TW - DEP + 0.03), ZT - 1.0, ZW - 0.05)
INNER = list(reversed(offr(OUT, -TW)))
skin(INNER, ZC - 0.3, ZW - 0.32, seed=13)
ring_solid('walk', OUT, -0.78, -TW - 0.12, ZW - 0.3, ZW + 0.03)
parapet(OUT, ZW, ZW + 1.0, ZW + 2.5, 0.8, seed=14)
K.solid('court', offr(OUT, -TW + 0.3), ZC - 0.35, ZC)
stage('outer walls')


# the corner towers, standing out from the corners on the cliff's side and at the back
def corner_tower(cx, cy, seed, half=2.3):
    pts = square(cx, cy, half)
    holes = {}
    for k in range(4):
        if Face(pts, k).vis():
            slit(holes, pts, k, half, 18.0)
            slit(holes, pts, k, half, 21.5)
    zt = ZW + 3.0
    z = scarp(pts, ZT - 1.0, n=5, out=0.6, seed=seed)
    cordon(pts, z, 0.3)
    skin(pts, z, zt, holes=holes, seed=seed + 7)
    core(pts, ZT - 1.0, zt - 0.05)
    K.solid('walk', offr(pts, -0.6 + 0.02), zt - 0.3, zt + 0.03)
    parapet(pts, zt, zt + 0.9, zt + 2.2, 0.6, seed=seed + 11, mw=0.95, cw=0.7)


for _n, (_x, _y) in enumerate((OUT[0], OUT[2], OUT[3])):
    corner_tower(_x, _y, 100 + 20 * _n)
stage('corner towers')

# the gate tower on the town's side, its arched gateway and the arms of San Marino over it
F4 = F_OUT[4]
GATE = ccw([F4.at(8.0, -1.0), F4.at(14.0, -1.0), F4.at(14.0, 3.0), F4.at(8.0, 3.0)])
GK = edge_facing(GATE, F4.nx, F4.ny)
GH = {}
arch_open(GH, GATE, GK, Face(GATE, GK).L / 2, ZT, 2.8, 2.5, 0.6, 'door')
for k in range(4):
    if k != GK and Face(GATE, k).vis():
        slit(GH, GATE, k, Face(GATE, k).L / 2, 20.0)
K.band('trim', GATE, ZT - 0.3, ZT + 0.1, 0.2)
skin(GATE, ZT - 0.6, ZW + 3.0, holes=GH, seed=200)
core(GATE, ZT - 0.6, ZW + 2.95)
K.solid('walk', offr(GATE, -0.68), ZW + 2.7, ZW + 3.03)
parapet(GATE, ZW + 3.0, ZW + 3.9, ZW + 5.2, 0.7, seed=211, mw=1.0, cw=0.75)
_FG = Face(GATE, GK)
_uc = _FG.L / 2
_FG.relief('trim', -0.05, 0.12, rect(_uc - 0.8, 20.05, _uc + 0.8, 21.65))      # the arms: three towers, each with its feather
_FG.relief('sC', 0.1, 0.16, rect(_uc - 0.62, 20.22, _uc + 0.62, 21.48))
for _du, _h in ((-0.4, 0.62), (0.0, 0.8), (0.4, 0.62)):
    _FG.relief('trim', 0.14, 0.26, rect(_uc + _du - 0.11, 20.35, _uc + _du + 0.11, 20.35 + _h))
    for _m in (-0.075, 0.075):
        _FG.relief('trim', 0.14, 0.26, rect(_uc + _du + _m - 0.035, 20.35 + _h, _uc + _du + _m + 0.035, 20.35 + _h + 0.08))
    _FG.relief('ironD', 0.18, 0.24, rect(_uc + _du - 0.012, 20.35 + _h + 0.08, _uc + _du + 0.012, 20.35 + _h + 0.24))
stage('gate')

# the prison tower at the back corner on the town's side, its windows barred
PRIS = square(-11.6, 3.2, 3.0, 3.4)
PH = {}
for k in range(4):
    F = Face(PRIS, k)
    if not F.vis():
        continue
    for zb in (19.0, 23.0):
        for u in ((F.L * 0.3, F.L * 0.7) if F.L > 5.0 else (F.L / 2,)):
            rect_open(PH, PRIS, k, u, zb, 0.7, 1.0, 'bars', DEP)
K.band('trim', PRIS, ZT - 0.3, ZT + 0.6, 0.25)
K.band('trim', PRIS, 22.25, 22.55, 0.16)
skin(PRIS, ZT - 0.5, 28.0, holes=PH, seed=300)
core(PRIS, ZT - 0.5, 27.95)
K.solid('walk', offr(PRIS, -0.68), 27.7, 28.03)
parapet(PRIS, 28.0, 29.0, 30.4, 0.7, seed=311, mw=1.05, cw=0.75)
stage('prison')

# ------------------------------------------------------------------ the keep
KEEP = square(-1.0, -7.0, 4.2)
ZK1 = 33.75                                            # its top, under the parapet on corbels
KH = {}
for k in range(4):
    F = Face(KEEP, k)
    if not F.vis():
        continue
    L = F.L
    if F.nx < -0.9:                                     # the side to the town: the prison door seven metres up, its stair below
        arch_open(KH, KEEP, k, L - 1.9, ZC + 6.25, 1.2, 1.75, 0.45, 'door')
        slit(KH, KEEP, k, 2.0, 18.0)
        arch_open(KH, KEEP, k, L / 2, 27.5, 0.9, 1.3, 0.4, 'win', grille=True)
    else:
        slit(KH, KEEP, k, L / 2 - 2.0, 18.0)
        slit(KH, KEEP, k, L / 2 + 2.0, 18.0)
        arch_open(KH, KEEP, k, L / 2, 22.5, 0.95, 1.4, 0.4, 'win', grille=True)
    arch_open(KH, KEEP, k, L / 2 - 1.8, 29.0, 0.85, 1.3, 0.38, 'win')
    arch_open(KH, KEEP, k, L / 2 + 1.8, 29.0, 0.85, 1.3, 0.38, 'win')
K.band('trim', KEEP, ZC - 0.25, ZC + 0.9, 0.32)
K.band('trim', KEEP, ZC + 0.88, ZC + 1.05, 0.18)
for _z in (21.0, 26.5):
    K.string_course('trim', KEEP, _z, out=0.2, h=0.3)
skin(KEEP, ZT - 0.5, ZK1 - 0.3, holes=KH, seed=400)
core(KEEP, ZT - 0.5, ZK1 - 0.32)
# the parapet carried out on corbels, little arches between them
KOUT = 0.75
for k in range(4):
    F = Face(KEEP, k)
    n = max(2, int(round((F.L - 0.9) / 1.25)))
    us = [0.45 + (F.L - 0.9) * i / n for i in range(n + 1)]
    for u in us:
        for j in range(3):
            zj = ZK1 - 1.65 + 0.45 * j
            F.side('trim', u, 0.5, [(-0.1, zj), ((j + 1) * KOUT / 3, zj), ((j + 1) * KOUT / 3, zj + 0.46), (-0.1, zj + 0.46)])
    for a, b in zip(us, us[1:]):
        mid, half = (a + b) / 2, (b - a) / 2 - 0.25
        F.relief('trim', KOUT - 0.16, KOUT - 0.01, tidy([(a + 0.25, ZK1 - 0.95)] + arc(mid, half, ZK1 - 0.95, math.pi, 0.0, 10)[1:-1]
                                                        + [(b - 0.25, ZK1 - 0.95), (b - 0.25, ZK1 - 0.28), (a + 0.25, ZK1 - 0.28)]))
K.band('trim', KEEP, ZK1 - 0.3, ZK1, KOUT + 0.08)
KP = offr(KEEP, KOUT)
K.solid('walk', offr(KEEP, KOUT - 0.62), ZK1 - 0.32, ZK1 + 0.03)
parapet(KP, ZK1, ZK1 + 1.0, ZK1 + 2.5, 0.6, seed=410, mw=1.0, cw=0.75)
# the turret on top, crenellated, carrying the feather
TUR = square(-1.0, -7.0, 1.8)
ZTU = ZK1 + 4.0
TH = {}
for k in range(4):
    if Face(TUR, k).vis():
        arch_open(TH, TUR, k, 1.8, ZK1 + 1.5, 0.6, 0.75, 0.3, 'win')
skin(TUR, ZK1 - 0.3, ZTU, holes=TH, seed=420, depth=0.4)
core(TUR, ZK1 - 0.3, ZTU - 0.05, depth=0.4)
K.solid('walk', offr(TUR, -0.48), ZTU - 0.3, ZTU + 0.03)
parapet(TUR, ZTU, ZTU + 0.7, ZTU + 1.7, 0.5, seed=430, mw=0.8, cw=0.6, slits=False)
# the stone stair up to the prison door, against the keep's side to the town
_FK = Face(KEEP, edge_facing(KEEP, -1.0, 0.0))
ZD = snap(ZC + 6.25)
_land_u0, _land_u1 = _FK.L - 3.2, _FK.L - 0.6
_FK.side('sB', (_land_u0 + _land_u1) / 2, _land_u1 - _land_u0, [(-0.1, ZT - 0.3), (1.6, ZT - 0.3), (1.6, ZD - 0.02), (-0.1, ZD - 0.02)])
_FK.side('trim', (_land_u0 + _land_u1) / 2 + 0.05, _land_u1 - _land_u0 + 0.1, [(-0.1, ZD - 0.2), (1.72, ZD - 0.2), (1.72, ZD + 0.02), (-0.1, ZD + 0.02)])
NSTEP = int(round((ZD - ZC) / 0.29))
for i in range(NSTEP):
    zt_ = ZD - (ZD - ZC) * (i + 1) / NSTEP + 0.0005 * i
    u1 = _land_u0 - i * 0.3
    _FK.side(('sA', 'sB', 'sC')[i % 3], u1 - 0.15, 0.3, [(-0.1, ZT - 0.3), (1.45, ZT - 0.3), (1.45, zt_), (-0.1, zt_)])
_FK.side('sD', _land_u0 - NSTEP * 0.15, NSTEP * 0.3, [(1.45, ZT - 0.3), (1.62, ZT - 0.3), (1.62, ZC + 0.6), (1.45, ZC + 0.6)])
stage('keep')

# ------------------------------------------------------------------ the bell tower: its shaft, the open belfry with the bell, its tiled cap
BT = square(11.1, -7.1, 2.3)
ZB0, ZB1 = 25.0, 29.0
BH = {}
for k in range(4):
    if Face(BT, k).vis():
        slit(BH, BT, k, 2.3, 19.0)
        slit(BH, BT, k, 2.3, 22.5)
K.band('trim', BT, ZC - 0.25, ZC + 0.7, 0.25)
skin(BT, ZT - 0.5, ZB0, holes=BH, seed=500)
core(BT, ZT - 0.5, ZB0 - 0.02)
K.string_course('trim', BT, ZB0, out=0.22, h=0.3)
BELH = {}
for k in range(4):
    arch_open(BELH, BT, k, 2.3, ZB0 + 0.5, 1.8, 1.5, 0.4, 'open', back=-0.75)
skin(BT, ZB0, ZB1, holes=BELH, full=0.75, seed=510)
K.box('wood', 9.55, -8.65, 12.65, -5.55, ZB0 - 0.3, ZB0 + 0.02)
K.solid('trim', offr(BT, -0.02), ZB1 - 0.02, ZB1 + 1.12)
K.cornice('trim', BT, ZB1 + 0.7, out=0.45, h=0.72)
_ztop = hip_roof('rf2', axis_frame(11.1, -7.1), 4.6, 4.6, ZB1 + 1.2, ov=0.6, rise=3.0)
lathe('bellFinial', ROLES['bronze'], [(0.0, 0.0), (0.22 * S, 0.1 * S), (0.24 * S, 0.3 * S), (0.0, 0.5 * S)], PL.p(11.1, -7.1, _ztop + 0.05), segs=12, smooth=True)
cylinder('bellRod', ROLES['ironD'], 0.05 * S, 1.6 * S, PL.p(11.1, -7.1, _ztop + 0.5), segs=6)
bar('bellCross', ROLES['ironD'], PL.p(10.8, -7.1, _ztop + 1.7), PL.p(11.4, -7.1, _ztop + 1.7), 0.09 * S)
# the bell on its beam
K.box('wood', 10.35, -7.32, 11.85, -6.88, 27.55, 27.85)
for _x in (10.55, 11.65):
    K.box('ironD', _x - 0.04, -7.14, _x + 0.04, -7.06, 27.8, ZB1 + 0.02)
_rb = 0.58
lathe('bell', ROLES['bronze'], [(p * _rb * S, q * _rb * S) for p, q in ((0.0, 0.0), (0.95, 0.0), (0.98, 0.08), (0.72, 0.45), (0.6, 1.0), (0.55, 1.6),
                                                                     (0.35, 1.88), (0.0, 1.9))], PL.p(11.1, -7.1, 27.55 - 1.9 * _rb), segs=20, smooth=True)
stage('bell tower')

# ------------------------------------------------------------------ the chapel, and the stair up to the wall walk
CH = square(8.0, -1.3, 3.0, 1.7)
CHH = {}
_kc = edge_facing(CH, 0.0, -1.0)
arch_open(CHH, CH, _kc, 3.0, ZC, 1.2, 1.6, 0.4, 'door')
for _u in (1.2, 4.8):
    arch_open(CHH, CH, _kc, _u, 16.5, 0.7, 1.0, 0.3, 'win')
_kl = edge_facing(CH, -1.0, 0.0)
arch_open(CHH, CH, _kl, 1.7, 16.5, 0.7, 1.0, 0.3, 'win')
skin(CH, ZT - 0.5, 20.0, holes=CHH, seed=600)
core(CH, ZT - 0.5, 19.95)
K.cornice('trim', CH, 19.78, out=0.35, h=0.45)
hip_roof('rf1', axis_frame(8.0, -1.3), 6.0, 3.4, 20.0, pitch=26.0, ov=0.45)
_FB = Face(INNER, edge_facing(INNER, 0.0, -1.0))         # the stair up to the wall walk, against the back wall's inside
NST2 = int(round((ZW - ZC) / 0.3))
for i in range(NST2):
    zt_ = ZC + (ZW - ZC) * (i + 1) / NST2 + 0.0005 * i
    _FB.side(('sA', 'sB', 'sC')[i % 3], _FB.L - 2.55 - 0.3 * i, 0.3, [(-0.05, ZC - 0.2), (1.3, ZC - 0.2), (1.3, zt_), (-0.05, zt_)])
stage('chapel')

# ------------------------------------------------------------------ the ridge path towards the Cesta, its crenellated parapet
PATH = [(16.6, -9.6), (21.0, -10.5), (25.0, -9.5), (28.5, -6.5), (30.4, -3.4)]
_pp = resample(spline(PATH, 12), 1.0)
_pz = [ground_m(x, y) for x, y in _pp]
_lev = []
for i, z in enumerate(_pz):                            # the path stepping down: a level every metre, never above the one before
    _lev.append(min(z, _lev[-1]) if _lev else z)
_lev = [round(z / 0.25) * 0.25 for z in _lev]
for i in range(len(_pp) - 1):
    (xa, ya), (xb, yb) = _pp[i], _pp[i + 1]
    L = math.hypot(xb - xa, yb - ya)
    nx, ny = (yb - ya) / L, -(xb - xa) / L
    ex, ey = (xb - xa) / L, (yb - ya) / L
    q = [(xa - ex * 0.02 + nx * s * 1.2, ya - ey * 0.02 + ny * s * 1.2) for s in (1, -1)] + [(xb + ex * 0.02 + nx * s * 1.2, yb + ey * 0.02 + ny * s * 1.2) for s in (-1, 1)]
    K.solid('pave', q, _lev[i] - 0.6, _lev[i] + 0.08 + 0.0005 * i)
# its parapet on the cliff's side, a run per level
_runs, _cur = [], [0]
for i in range(1, len(_pp) - 1):
    if abs(_lev[i] - _lev[_cur[0]]) > 0.05 or len(_cur) >= 4:
        _runs.append(_cur)
        _cur = [i]
    else:
        _cur.append(i)
_runs.append(_cur)
for n_, run in enumerate(_runs):
    pts = [_pp[i] for i in run] + [_pp[run[-1] + 1]]
    line = offr(pts, 1.25, closed=False)
    z = _lev[run[0]] + 0.08
    zb = math.floor((z - 0.6) / HC) * HC
    parapet(line, zb, snap_up(z + 0.9), snap_up(z + 0.9) + 1.0, 0.55, closed=False, seed=700 + n_, mw=0.9, cw=0.7, slits=False)
stage('ridge path')

# ------------------------------------------------------------------ the old town on its terraces
TAKEN = []


def town_wall(R, z_low, z_high, a0, a1, gaps=(), seed=0):
    """A retaining wall on a terrace's edge, its parapet coped, a gap where a stair comes up."""
    spans, cur = [], a0
    for g0, g1 in sorted(gaps):
        spans.append((cur, g0))
        cur = g1
    spans.append((cur, a1))
    for s0, s1 in spans:
        n = max(2, int((s1 - s0) / 2.5))
        pts = [(C0[0] + (R + 0.55) * math.cos(math.radians(s0 + (s1 - s0) * i / n)), C0[1] + (R + 0.55) * math.sin(math.radians(s0 + (s1 - s0) * i / n))) for i in range(n + 1)]
        zt = snap_up(z_high + 0.85)
        skin(pts, snap(z_low - 0.5), zt, closed=False, full=0.7, seed=seed + int(s0), bl=(0.5, 1.0), plain=None)
        for k in range(len(pts) - 1):
            F = Face(pts, k, closed=False)
            K.solid('trim', [F.P(-0.03 if k == 0 else 0.0, 0.08), F.P(F.L + (0.03 if k == len(pts) - 2 else 0.0), 0.08),
                             F.P(F.L + (0.03 if k == len(pts) - 2 else 0.0), -0.78), F.P(-0.03 if k == 0 else 0.0, -0.78)], zt - 0.03, zt + 0.14)


def town_stair(R, z_top, z_bot, a_top, a_bot, seed=0):
    """Steps down along a terrace wall's face, from the gap at its head."""
    n = max(4, int(round((z_top - z_bot) / 0.22)))
    sr = random.Random(seed)
    for i in range(n):
        a0 = math.radians(a_top + (a_bot - a_top) * i / n)
        a1 = math.radians(a_top + (a_bot - a_top) * (i + 1) / n)
        zz = z_top - (z_top - z_bot) * (i + 1) / n + 0.0005 * i
        pts = ccw([(C0[0] + rr * math.cos(a), C0[1] + rr * math.sin(a)) for rr, a in ((R + 0.6, a0), (R + 2.1, a0), (R + 2.1, a1), (R + 0.6, a1))])
        K.solid(sr.choice(('sA', 'sB', 'sC')), pts, z_bot - 0.3, zz)


def house(a0, a1, R, depth, t_low, t_up, up_storeys, seed, style):
    """A house standing on a terrace's edge: its front rising from the lane below, its back on the lane above; its windows and
    door real recesses, a cornice, a hipped roof of tiles and a chimney."""
    br = random.Random(seed)
    ac = math.radians((a0 + a1) / 2)
    ox, oy = math.cos(ac), math.sin(ac)
    tx, ty = -oy, ox
    rf = R + 0.75
    w = (rf - depth / 2) * math.radians(a1 - a0) * 0.97
    cx, cy = C0[0] + ox * (rf - depth / 2), C0[1] + oy * (rf - depth / 2)

    def fr(u, v):
        return (cx + tx * u + ox * v, cy + ty * u + oy * v)
    pts = ccw([fr(-w / 2, -depth / 2), fr(w / 2, -depth / 2), fr(w / 2, depth / 2), fr(-w / 2, depth / 2)])
    if max(math.hypot(*p) for p in pts) > REACH - 2.2 or min(look(SDAL, *p) for p in pts) < STEP_IN + 0.8:
        return
    TAKEN.append((cx, cy, max(w, depth) / 2 + 0.5))
    stoneish = style == 'stone'
    pal = (('hA1', 'hA2', 'hA1') if br.random() < 0.5 else ('hB1', 'hB2', 'hB1')) if stoneish else (br.choice(('plA', 'plB', 'plC')),)
    shut = 'shutB' if stoneish else 'shutG'
    ze = snap(t_up + 0.4 + up_storeys * 3.0)
    holes = {}
    for k in range(4):
        F = Face(pts, k)
        if not F.vis(-0.1):
            continue
        dot = F.nx * ox + F.ny * oy
        L = F.L
        if dot > 0.9:                                   # the front, down to the lane below
            n = max(1, int(L / 2.2))
            us = [L * (i + 0.5) / n for i in range(n)]
            f = 0
            while t_low + 0.4 + 3.0 * f + 2.6 < ze:
                zf = t_low + 0.4 + 3.0 * f
                for i, u in enumerate(us):
                    if f == 0 and i == n // 2:
                        zb = snap(t_low + 0.2)
                        rect_open(holes, pts, k, u, zb, 1.1, 2.5, 'door', 0.35)
                    else:
                        rect_open(holes, pts, k, u, snap(zf + 0.9), 0.9, 1.5, 'win', 0.35, shut=shut if br.random() < 0.7 else None)
                f += 1
        elif dot > -0.5:                                # a side, above the lane behind
            for f in range(up_storeys):
                rect_open(holes, pts, k, L / 2, snap(t_up + 0.4 + 3.0 * f + 0.9), 0.9, 1.5, 'win', 0.35, shut=shut if br.random() < 0.5 else None)
    if stoneish:
        skin(pts, t_low - 0.3, ze, holes=holes, depth=0.35, seed=seed, roles=pal, bl=(0.45, 0.95), c=0.035, plain='plain')
    else:
        skin(pts, t_low - 0.3, ze, holes=holes, depth=0.35, seed=seed, roles=pal, bl=(3.0, 5.0), c=0.0, pr_max=0.0, plain=pal[0])
        K.band('trim', pts, t_low - 0.3, t_low + 0.5, 0.06)
    core(pts, t_low - 0.3, ze - 0.02, depth=0.35)
    K.band('trim', pts, ze - 0.45, ze - 0.12, 0.22)
    top = hip_roof(br.choice(('rf0', 'rf1', 'rf2', 'rf3')), fr, w, depth, ze, pitch=br.uniform(21.0, 25.0), ov=0.5)
    if br.random() < 0.75:
        u, v = br.uniform(-w * 0.3, w * 0.3), -depth * 0.15
        x, y = fr(u, v)
        K.turned_box('hA2' if stoneish else pal[0], x, y, 0.7, 0.7, top - 1.4, top + 0.9, ac)
        K.turned_box('trim', x, y, 0.95, 0.95, top + 0.8, top + 1.0, ac)
        K.turned_box('rf1', x, y, 0.85, 0.5, top + 1.0, top + 1.25, ac)


town_wall(R0, T1, ZT, 128.0, 198.0, gaps=((184.0, 187.5),), seed=800)
town_wall(R1, T2, T1, 128.0, 198.0, gaps=((162.0, 165.5),), seed=820)
town_wall(R2, -0.3, T2, 128.0, 196.0, seed=840)
town_stair(R0, ZT, T1, 186.0, 198.0, seed=860)
town_stair(R1, T1, T2, 164.0, 177.0, seed=870)
_hs = 0
for a0, a1, st in ((128.0, 140.0, 'plaster'), (141.0, 152.0, 'stone'), (153.0, 163.0, 'plaster'), (178.0, 187.0, 'stone'), (188.0, 196.0, 'plaster')):
    house(a0, a1, R1, 4.8, T2, T1, 2, 900 + _hs, st)
    _hs += 1
for a0, a1, st in ((127.0, 137.0, 'stone'), (138.0, 148.0, 'plaster'), (150.0, 160.0, 'stone'), (161.0, 172.0, 'plaster'), (173.5, 181.0, 'stone'), (182.0, 189.0, 'plaster')):
    house(a0, a1, R2, 3.8, T3, T2, 2, 950 + _hs, st)
    _hs += 1
stage('town')
run_fills()
stage('fills')

# ------------------------------------------------------------------ San Marino's iron feather on the keep's turret
_fx, _fy, _fz = -1.0, -7.0, ZTU + 0.03
cylinder('featherRod', ROLES['ironD'], 0.08 * S, 3.4 * S, PL.p(_fx, _fy, _fz), segs=8)
_edge = [(0.0, 0.0), (-0.22, 0.6), (-0.3, 1.35), (-0.19, 2.1), (0.05, 2.75), (0.4, 3.2), (0.29, 2.55), (0.31, 1.75), (0.22, 0.88), (0.07, 0.0)]
_bm = bmesh.new()
add_prism(_bm, [_bm.verts.new(PL.p(_fx + u, _fy - 0.05, _fz + 1.6 + v)) for u, v in _edge], [_bm.verts.new(PL.p(_fx + u, _fy + 0.05, _fz + 1.6 + v)) for u, v in _edge])
finish('feather', _bm, ROLES['ironD'], smooth_sides=False)
lathe('featherBoss', ROLES['ironD'], [(0.0, 0.0), (0.16 * S, 0.05 * S), (0.16 * S, 0.3 * S), (0.0, 0.36 * S)], PL.p(_fx, _fy, _fz + 1.3), segs=10, smooth=True)

# ------------------------------------------------------------------ trees: holm oaks and cypresses in groups, scrub
PLANTED = []
TRUNKS = []


def clear(x, y, r, slope=2.6, town=False, near=1.2):
    """Room for a plant of reach r: inside the rim, off the walls, the cliff's face, the ridge path, the houses and the lanes."""
    if math.hypot(x, y) + r > REACH - 1.4:
        return False
    if look(DCL, x, y) < near + r:
        return False
    sa = look(SDAL, x, y)
    if -1.2 - 0.6 * r < sa < STEP_IN + 0.6 and look(TOPL, x, y) - look(FLL, x, y) > 1.6:
        return False
    if look(DRL, x, y) < 2.4 + 0.5 * r and sa > 0:
        return False
    if any(math.hypot(x - a, y - b) < c + 0.6 * r for a, b, c in TAKEN):
        return False
    wt, rho = look(WTL, x, y), look(RHOL, x, y)
    if wt > 0.3 and 126.0 < look(THETAL, x, y) < 199.0 and min(abs(rho - R) for R in (R0, R1, R2)) < 1.0 + 0.5 * r:
        return False
    if not town and wt > 0.5 and rho < R2 + 1.0 and look(THETAL, x, y) < 198.0:
        return False
    if slope:
        g = [ground_m(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if max(g) - min(g) > slope:
            return False
    return all(math.hypot(x - a, y - b) > 0.7 * (r + c) for a, b, c in PLANTED)


def oak(x, y, r, role):
    """A holm oak: a dense dome of leaf masses, low over a short trunk."""
    pr = random.Random(int(x * 137 + y * 291) & 0xffff)
    z = min(ground_m(x + i * 0.5 * r, y + j * 0.5 * r) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
    zb = z + pr.uniform(1.0, 1.5)                     # the crown's underside
    cz = zb + 0.62 * r
    TRUNKS.append((x, y, z - 0.3, cz, 0.12 + 0.05 * r))
    blob(role, x, y, cz, r * 0.85, 0.78)
    n = pr.randint(5, 7)
    for k in range(n):
        a = 2 * math.pi * (k + pr.uniform(-0.3, 0.3)) / n
        o = pr.uniform(0.45, 0.7) * r
        blob(role, x + o * math.cos(a), y + o * math.sin(a), cz + pr.uniform(-0.35, 0.05) * r, r * pr.uniform(0.48, 0.62), 0.8)
    for _ in range(pr.randint(1, 3)):
        a, o = pr.uniform(0, 2 * math.pi), pr.uniform(0.0, 0.35) * r
        blob(role, x + o * math.cos(a), y + o * math.sin(a), cz + 0.4 * r, r * pr.uniform(0.42, 0.55), 0.8)
    PLANTED.append((x, y, 1.15 * r))


def cypress_tree(x, y, h, role):
    """A cypress: a tall narrow column of leaf masses round its core, narrowing to its tip."""
    z = ground_m(x, y)
    r = h * 0.09
    base, top = z + 0.5, z + h
    TRUNKS.append((x, y, z - 0.3, base + 1.0, 0.14))
    pr = random.Random(int(x * 311 + y * 173) & 0xffff)
    hc = top - base
    zc = base + hc * 0.45
    rc = r * 0.8
    blob(role, x, y, zc, rc, 0.5 * hc / rc)
    n = pr.randint(15, 19)
    for k in range(n):
        f = (k + pr.uniform(0.1, 0.9)) / n
        zz = base + hc * (0.04 + 0.88 * f)
        q = (zz - zc) / (0.5 * hc)
        wc = rc * math.sqrt(max(0.0, 1.0 - q * q))
        w = r * (0.62 - 0.36 * f)
        a, o = pr.uniform(0.0, 2 * math.pi), max(0.0, wc - w * 0.25)
        blob(role, x + o * math.cos(a), y + o * math.sin(a), zz, w, pr.uniform(1.15, 1.5))
    PLANTED.append((x, y, r * 1.3))


def shrub(x, y, r, role):
    z = ground_m(x, y)
    pr = random.Random(int(x * 71 + y * 53) & 0xffff)
    for _ in range(pr.randint(2, 4)):
        rr = r * pr.uniform(0.5, 0.8)
        blob(role, x + pr.uniform(-0.55, 0.55) * r, y + pr.uniform(-0.55, 0.55) * r, z + rr * 0.4, rr, 0.72)
    PLANTED.append((x, y, r * 0.8))


tr = random.Random(2027)


def grove(cx, cy, n, spread, rr=(1.7, 2.4), slope=3.2, tries=500):
    """Holm oaks in a group, their crowns running together."""
    placed = 0
    for _ in range(tries):
        if placed >= n:
            break
        x, y = cx + tr.uniform(-spread, spread), cy + tr.uniform(-spread, spread)
        r = tr.uniform(*rr)
        if clear(x, y, 1.15 * r, slope=slope):
            oak(x, y, r, tr.choice(('oakA', 'oakB', 'oakA', 'oakC')))
            placed += 1


# at the cliff's foot, to either side of its middle
for cx, cy, n in ((-9.5, -30.0, 2), (9.5, -30.0, 2), (-17.0, -28.5, 3), (17.0, -28.5, 3), (25.0, -23.0, 2), (-25.0, -25.0, 2)):
    grove(cx, cy, n, 2.5, rr=(1.3, 1.8), slope=None)
# the wooded slope below the town's end, falling to the cliff
for cx, cy, n in ((-21.0, -14.5, 3), (-25.0, -16.0, 3), (-22.5, -19.0, 2), (-28.0, -17.5, 3), (-17.5, -20.5, 2), (-24.0, -12.0, 3), (-28.5, -12.5, 2)):
    grove(cx, cy, n, 2.5, slope=5.0)
# the slopes behind the fortress and beyond the ridge
for cx, cy, n in ((24.0, 4.0, 5), (29.0, 9.0, 3), (8.0, 16.0, 5), (-4.0, 18.0, 4), (16.0, 14.0, 4), (-13.0, 22.0, 3), (2.0, 26.0, 3), (-20.0, 20.0, 3)):
    grove(cx, cy, n, 4.0)
# cypresses in groups: peeping over the back walls, along the ridge path's far side, among the oaks below the town
for cx, cy, n, sp in ((-8.0, 11.0, 3, 1.4), (4.0, 10.5, 2, 1.2), (13.5, 9.0, 2, 1.2), (22.0, -5.0, 3, 1.4), (27.5, -1.5, 2, 1.2), (-23.5, -16.0, 2, 1.3),
                      (-27.0, -14.0, 2, 1.2)):
    placed, tries = 0, 0
    while placed < n and tries < 300:
        tries += 1
        x, y = cx + tr.uniform(-sp, sp), cy + tr.uniform(-sp, sp)
        h = tr.uniform(8.5, 11.5)
        if clear(x, y, h * 0.09, slope=None, near=0.6):
            cypress_tree(x, y, h, tr.choice(('cyA', 'cyB')))
            placed += 1
# scrub on the talus, the slopes and the ridge, thickest on the slope below the town
for k in range(2000):
    x, y = (tr.uniform(-36.0, 36.0), tr.uniform(-36.0, 36.0)) if k < 1400 else (tr.uniform(-33.0, -13.0), tr.uniform(-25.0, -7.0))
    r = tr.uniform(0.6, 1.3)
    if not clear(x, y, r * 0.6, slope=None):
        continue
    if look(SDAL, x, y) < 0 and abs(x) < 9.0 and tr.random() < 0.6:
        continue
    shrub(x, y, r, tr.choice(('shA', 'shB', 'shC', 'shA')))
for x, y, z0, z1, rr in TRUNKS:
    K.solid('trunk', [(x + rr * math.cos(2 * math.pi * i / 7), y + rr * math.sin(2 * math.pi * i / 7)) for i in range(7)], z0, z1)
stage('trees')

# ------------------------------------------------------------------ people
SPOTS = [(6.0, 3.0, ZW + 0.03), (-2.5, 3.3, ZW + 0.03), (15.3, -3.5, ZW + 0.03), (-4.4, -9.6, ZK1 + 0.03), (-17.6, -4.0, ZT), (-18.3, -7.8, ZT),
         (-17.2, 1.0, ZT), (20.0, -10.3, _lev[3] + 0.08), (24.2, -9.6, _lev[7] + 0.08), (-6.0, -17.0, ZW + 0.03), (8.5, -16.6, ZW + 0.03)]
for ang, rho, z in ((140.0, 19.6, T1), (172.0, 19.7, T1), (186.0, 19.6, T1), (157.0, 26.0, T2), (175.0, 25.9, T2), (196.0, 26.0, T2)):
    SPOTS.append((C0[0] + rho * math.cos(math.radians(ang)), C0[1] + rho * math.sin(math.radians(ang)), z))
K.people(SPOTS, PL.people_scale(1.5), seed=7071)

K.build(ROLES, 'gt')
for _role, _blobs in CROWNS.items():
    blob_cloud(f'crowns_{_role}', GREENS[_role], _blobs, subdivisions=2)
stage('build')

if TURN:
    _R = Matrix.Rotation(TURN, 4, 'Z')
    for ob in set(bpy.data.objects) - BEFORE:
        if ob.type == 'MESH':
            ob.matrix_world = _R @ ob.matrix_world
if CROP_BOX:
    _sc = bpy.context.scene
    _sc.render.use_border = True
    _sc.render.use_crop_to_border = True
    _sc.render.border_min_x, _sc.render.border_min_y, _sc.render.border_max_x, _sc.render.border_max_y = map(float, CROP_BOX.split(','))
render('guaita-tower')

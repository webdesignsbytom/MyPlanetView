# Tiger's Nest, Paro Taktsang, in the high-quality look (hq.py, parts.py), laid out in metres: the
# monastery clinging to the sheer granite face over the Paro valley. The face rises from the wooded
# slope in buttresses and ribs, split by cracks, stepped by ledges with overhangs over them, bulging
# under its brink, which rises and falls along it, and rounding over onto the pines of the summit
# behind; it ends at both sides where the rock falls away into the slopes. The monastery's buildings
# stand in tiers in an alcove of the face, each on its own shelf of rock: white walls and red ones,
# framed windows, the wooden top storeys with their windows and balconies, the raised roofs on their
# dark gaps, two of them gilded with their finials. To the left the waterfall leaps from a notch in the
# brink and falls down its gully in separate streaks and veils, the dark rock showing between, into a
# pool in its spray; its stream winds away down the slope over rocks. The trail comes through the
# woods, crosses the stream on a roofed bridge, passes the chorten and the tall white flags, and climbs
# the face in flights to the monastery; strings of prayer flags hang across the gorge. Blue pines,
# their crowns irregular clumps of drooping needles, stand in woods with ragged edges, grassy clearings
# and rock knolls between. The cliff is drawn far lower than it is and the monastery larger; the
# people half as large again as life.
# Run: blender -b --factory-startup -P tigers-nest.py -- tigers-nest-1024.png 1024 tigers-nest.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mn
import numpy as np

setup(base=False)
rng = random.Random(1692)
OX, OY = 0.0, 35.0
PL = Plan(0.0092, origin=(OX, OY))
S = PL.S
REACH = PL.reach
K = Kit(PL)
FALL_X = -62.0                                                 # the waterfall's gully

GRANITE = cavity(material('tnGranite', '#7f7970', 0.9, vary='#69635b', vary_scale=25, bump=0.9, bump_scale=120), 0.025, 0.45)
MATS_K = {
    'granite': GRANITE,
    'white': cavity(material('tnWhite', '#f1ede4', 0.8, vary='#e7e1d4', vary_scale=60, bump=0.2, bump_scale=500), 0.008, 0.6),
    'red': cavity(material('tnRed', '#8d3326', 0.85, vary='#802e23', vary_scale=60, bump=0.2, bump_scale=500), 0.008, 0.6),
    'wood': material('tnWood', '#4b3226', 0.85, emission=('#4b3226', 0.1)),
    'frameL': material('tnFrame', '#d9c79a', 0.7),
    'glass': material('tnGlass', '#2a201b', 0.6, emission=('#2a201b', 0.2)),
    'gold': material('tnGold', '#d9a742', 0.3, metallic=0.9),
    'roof': material('tnRoof', '#6a655e', 0.75, vary='#5f5a54', vary_scale=200),
    'shade': material('tnShade', '#2e2824', 0.9, emission=('#2e2824', 0.15)),
    'trunk': material('tnTrunk', '#5a4636', 0.9),
    'pole': material('tnPole', '#e9e5dc', 0.8),
    'f0': material('tnFlagBlue', '#2f6fd0', 0.8), 'f1': material('tnFlagWhite', '#f2f0ea', 0.8),
    'f2': material('tnFlagRed', '#c8452f', 0.8), 'f3': material('tnFlagGreen', '#3f9a4a', 0.8),
    'f4': material('tnFlagYellow', '#eab32f', 0.8),
}


def ss(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------ the face's line, its foot and its brink
def FY(x):
    return -22.0 + 0.0022 * x * x


def ZF(x):
    return 25.0 + 3.0 * math.sin(x / 23.0 + 0.7)


def fpos(x):
    """1 along the face's middle, falling to 0 where the rock ends at either side."""
    return 1.0 - (ss(50.0, 112.0, x) if x >= 0.0 else ss(56.0, 118.0, -x))


def crest(x):
    """The brink's height where the face stands full: lower than it was, rising and falling along it."""
    return 126.0 + 9.0 * math.sin(x / 37.0 + 0.5) + 5.0 * math.sin(x / 13.0 + 2.0)


def brink(x):
    return ZF(x) + (crest(x) - ZF(x) - 16.0 * math.exp(-((x - FALL_X) / 7.0) ** 2)) * fpos(x)


XA, XB = -120.0, 116.0
BUTT = []
bx = XA + rng.uniform(4.0, 10.0)
while bx < XB:
    BUTT.append((bx, rng.uniform(4.0, 10.0), rng.uniform(4.0, 9.0)))
    bx += rng.uniform(11.0, 20.0)
CRACKS = [(rng.uniform(XA + 8.0, XB - 8.0), rng.uniform(0.8, 1.8), rng.uniform(4.0, 7.0), rng.uniform(30.0, 80.0), rng.uniform(95.0, 150.0)) for _ in range(22)]
LEDGES = [(38.0, 4.0), (50.0, 3.5), (68.0, 3.0), (98.0, 4.0), (112.0, 4.5)]


def out(x, z):
    """How far the rock stands out from the face's line at (x, z): buttresses, cracks, ledges with
    overhangs over them, the bulge under the brink, the alcove the monastery stands in, the gully."""
    zt = brink(x)
    gully = math.exp(-((x - FALL_X) / 6.0) ** 2)
    alcove = ss(-58.0, -40.0, x) * (1.0 - ss(70.0, 92.0, x)) * ss(34.0, 48.0, z) * (1.0 - ss(110.0, 122.0, z)) * (0.75 + 0.25 * mn.noise(Vector((x / 9.0, 2.5, z / 9.0))))
    calm = (1.0 - gully) * (1.0 - 0.6 * alcove)
    o = 2.0
    for cx, bw, ba in BUTT:
        o += ba * math.exp(-((x - cx) / bw) ** 2) * calm
    for cx, cw, cd, c0, c1 in CRACKS:
        o -= cd * math.exp(-((x - cx) / cw) ** 2) * ss(c0 - 4.0, c0, z) * (1.0 - ss(c1, c1 + 4.0, z)) * (1.0 - alcove)
    for lz, la in LEDGES:
        m = ss(-0.1, 0.4, mn.noise(Vector((x / 26.0, lz, 0.5))))
        o -= la * m * ss(lz, lz + 1.6, z) * (1.0 - ss(lz + 7.0, lz + 12.0, z)) * calm
    o += 3.5 * ss(zt - 34.0, zt - 22.0, z) * (1.0 - ss(zt - 9.0, zt - 1.0, z)) * calm
    o += 2.0 * mn.noise(Vector((x / 7.0, 0.5, z / 9.0))) + 1.0 * mn.noise(Vector((x / 2.6, 3.5, z / 3.2)))
    o -= 2.5 * alcove + 10.0 * gully * ss(ZF(x) - 2.0, ZF(x) + 4.0, z)
    return max(-10.5, min(14.0, o))


def yface(x, z):
    return FY(x) - out(x, z)


# ------------------------------------------------------------------ the ground: the forested slope, the top, the stream, the trail
POOL_Y = FY(FALL_X) - 8.0
PZ = ZF(FALL_X) - 3.0
STREAM_BASE = [(FALL_X, POOL_Y), (-66.0, -34.0), (-74.0, -52.0), (-86.0, -74.0), (-98.0, -96.0), (-108.0, -116.0)]


def meander(pts, amp, wave):
    """The stream's course: the base line swinging from side to side, the swings growing from the pool."""
    out, s_acc = [], 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy)
        n = max(1, int(ln / 2.0))
        for k in range(n):
            t = k / n
            s_ = s_acc + ln * t
            off = amp * min(1.0, s_ / 18.0) * (math.sin(s_ / wave + 0.4) + 0.4 * math.sin(s_ / (0.43 * wave) + 1.7))
            out.append((ax + dx * t - dy / ln * off, ay + dy * t + dx / ln * off))
        s_acc += ln
    out.append(pts[-1])
    return out


STREAM = meander(STREAM_BASE, 6.0, 9.0)
TRAIL = [(-128.0, -64.0), (-108.0, -58.0), (-96.0, -44.0), (-84.0, -36.0), (-72.0, -31.0), (-58.0, -31.0), (-52.0, -24.0)]
STEP = 0.5
AXIS = np.arange(-REACH - 1.0, REACH + 1.0 + STEP / 2, STEP)
AXX, AXY = AXIS + OX, AXIS + OY
GX, GY = np.meshgrid(AXX, AXY)


def line_dist(px, py, pts):
    """Distance from points (arrays or numbers) to a polyline."""
    best = None
    for (ax, ay), (bx_, by_) in zip(pts, pts[1:]):
        dx, dy = bx_ - ax, by_ - ay
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.hypot(px - ax - t * dx, py - ay - t * dy)
        best = d if best is None else np.minimum(best, d)
    return best


FYg = -22.0 + 0.0022 * GX ** 2
ZFg = 25.0 + 3.0 * np.sin(GX / 23.0 + 0.7)
FPg = 1.0 - np.where(GX >= 0.0, sstep(50.0, 112.0, GX), sstep(56.0, 118.0, -GX))
Tg = ZFg + (126.0 + 9.0 * np.sin(GX / 37.0 + 0.5) + 5.0 * np.sin(GX / 13.0 + 2.0) - ZFg - 16.0 * np.exp(-((GX - FALL_X) / 7.0) ** 2) * (1.0 - sstep(24.0, 55.0, GY - FYg))) * FPg
D = GY - FYg
TOP = ZFg + (Tg - ZFg + 34.0 * FPg * sstep(22.0, 75.0, D) * (1.0 - sstep(85.0, 135.0, D)) * (0.8 + 0.2 * np.sin(GX / 29.0))) * sstep(12.0, 20.0, D) * (1.0 - sstep(95.0, 160.0, D))
TOP = TOP + 2.5 * np.sin(GX / 11.0) * np.sin(GY / 9.0) * sstep(22.0, 34.0, D)
Y0 = OY - REACH + 6.0
U = np.clip((GY - Y0) / (FYg - Y0), 0.0, 1.0) ** 1.4
FRONT = 2.0 + (ZFg - 2.0) * U + 2.0 * np.sin(GX / 17.0 + 1.0) * np.sin(GY / 13.0) * (1.0 - U)
H = np.where(D < 0.0, FRONT, TOP)
WOODS = np.vectorize(lambda x, y: mn.noise(Vector((x / 48.0, y / 48.0, 4.2))) + 0.35 * mn.noise(Vector((x / 11.0, y / 11.0, 7.7))))(GX, GY)
H = H + 3.0 * (1.0 - sstep(-0.75, -0.5, WOODS)) * (D < -10.0)                  # rock knolls in the clearings
DS = line_dist(GX, GY, STREAM)
DT = line_dist(GX, GY, TRAIL)
DP = np.hypot(GX - FALL_X, GY - POOL_Y)
H = H - 3.5 * (1.0 - sstep(1.5, 8.0, DS)) * (D < -6.0)
H = np.where(DP < 11.0, np.minimum(H, PZ + 5.0 * sstep(5.0, 11.0, DP)), H)
H = 1.0 + (H - 1.0) * (1.0 - sstep(REACH - 30.0, REACH - 3.0, np.hypot(GX - OX, GY - OY)))
# 0 forest floor, 1 rock, 2 the trail, 3 water, 4 scree, 5 the clearings' grass
ZONE = np.zeros(GX.shape, np.int8)
ZONE[(D < -9.0) & (WOODS < -0.12)] = 5
ZONE[(D < -9.0) & (WOODS < -0.5)] = 1
ZONE[(D > 11.0) & (D < 30.0) & (FPg > 0.2)] = 1
ZONE[(D > -9.0) & (D < 0.0) & (FPg > 0.08)] = 4
ZONE[DT < 1.7] = 2
ZONE[(DS < 1.4 + 1.1 * (0.5 + 0.5 * np.sin(GX / 9.0 + GY / 11.0))) | (DP < 7.5)] = 3


def at(X, Y):
    return (min(len(AXIS) - 1, max(0, int(round((Y - AXY[0]) / STEP)))), min(len(AXIS) - 1, max(0, int(round((X - AXX[0]) / STEP)))))


def ground(X, Y):
    fx = min(max((X - AXX[0]) / STEP, 0.0), len(AXIS) - 1.001)
    fy = min(max((Y - AXY[0]) / STEP, 0.0), len(AXIS) - 1.001)
    i, j = int(fx), int(fy)
    a, b = fx - i, fy - j
    return float(H[j, i] * (1 - a) * (1 - b) + H[j, i + 1] * a * (1 - b) + H[j + 1, i] * (1 - a) * b + H[j + 1, i + 1] * a * b)


GROUND_MATS = [material('tnFloor', '#66703f', 0.92, vary='#5a6438', vary_scale=120, bump=0.4, bump_scale=900), GRANITE,
               material('tnTrail', '#a8916c', 0.9, vary='#9c855f', vary_scale=120),
               material('tnWater', '#7b9fa8', 0.45, emission=('#8fb0b8', 0.08)),
               material('tnScree', '#8c857b', 0.92, vary='#7c766d', vary_scale=80, bump=0.6, bump_scale=600),
               material('tnMeadow', '#7a8547', 0.92, vary='#6e7a41', vary_scale=120, bump=0.4, bump_scale=900)]


def pick(z, nz, x, y):
    j, i = at(x / S + OX, y / S + OY)
    zone = int(ZONE[j, i])
    return 1 if zone in (0, 4, 5) and nz < 0.7 else zone


land = ground_tile(lambda x, y: ground(x / S + OX, y / S + OY) * S, GROUND_MATS, pick, rings=360, segs=1150)
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the face: a curtain of rock over the slope's jump, folded back over the brink
NU, NV = int((XB - XA) / 1.1) + 1, 70
bm = bmesh.new()
cols = []
for i in range(NU):
    x = XA + (XB - XA) * i / (NU - 1)
    zb, zt = ZF(x) - 5.0, brink(x) - 2.5
    col = []
    for k in range(NV):
        z = zb + (zt - zb) * k / (NV - 1)
        col.append(bm.verts.new(PL.p(x, yface(x, z), z)))
    col.append(bm.verts.new(PL.p(x, FY(x) - 0.5 * out(x, zt) + 2.5, zt + 1.9)))
    col.append(bm.verts.new(PL.p(x, FY(x) + 24.0, zt - 1.5)))
    cols.append(col)
for a, b in zip(cols, cols[1:]):
    for k in range(len(a) - 1):
        bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
finish('tnFace', bm, GRANITE, smooth_sides=False, smooth_all=True)

# ------------------------------------------------------------------ the monastery: its buildings in tiers, each on its shelf of rock


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def loft(role, rings):
    bm_ = K.bm(role)
    vs = [[bm_.verts.new(PL.p(x, y, z)) for x, y in pts] for pts, z in rings]
    bm_.faces.new(list(reversed(vs[0])))
    bm_.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(len(a)):
            j = (k + 1) % len(a)
            bm_.faces.new((a[k], a[j], b[j], b[k]))


def finial(x, y, z, h):
    K.blob('gold', x, y, z + 0.5, 0.7, 0.9)
    K.blob('gold', x, y, z + 1.3, 0.5, 1.3)
    K.box('gold', x - 0.1, y - 0.1, x + 0.1, y + 0.1, z, z + h)


TERRACES = []


def temple(x0, x1, zb, zt, depth, wall, roof, balcony):
    """A building on its shelf: walls from zb to zt standing `depth` out from the face, back into the
    rock; windows; the wooden top storey; eaves, the dark gap and the raised roof, gilded or grey."""
    faces = [yface(x0 + (x1 - x0) * t / 5.0, z) for t in range(6) for z in (zb, (zb + zt) / 2.0, zt)]
    yb, yf = max(faces) + 4.0, min(faces) - depth
    rings = []
    for k, (zz, inset) in enumerate(((zb - 16.0, 0.75), (zb - 10.0, 0.5), (zb - 4.0, 0.22), (zb + 0.2, 0.0))):
        j = 0.0 if k == 3 else rng.uniform(-0.8, 0.8)
        yi = yf - 1.2 + (yb - yf) * inset
        rings.append((rect(x0 - 1.2 + 4.0 * inset + j, yi, x1 + 1.2 - 4.0 * inset + j, yb), zz))
    loft('granite', rings)
    K.box(wall, x0, yf, x1, yb, zb, zt)
    TERRACES.extend((rng.uniform(x0 + 1.0, x1 - 1.0), yf - 0.7, zb + 0.2) for _ in range(2))
    for f in range(1, int((zt - 4.0 - zb) / 3.4)):                            # the storeys' windows, none at the foot
        z = zb + 3.4 * f
        n = max(1, int((x1 - x0 - 3.0) / rng.uniform(3.6, 5.2)))
        for k in range(n):
            if rng.random() < 0.3:
                continue
            xx = x0 + 1.5 + (x1 - x0 - 3.0) * (k + 0.5) / n
            K.opening('wood', xx, yf, z - 0.2, 1.7, 2.0, 0.0, -1.0, 'rect', 0.4)
            K.opening('glass', xx, yf, z, 1.0, 1.5, 0.0, -1.0, 'rect', 0.5)
    K.box('wood', x0 - 0.3, yf - 0.6, x1 + 0.3, yb, zt - 3.4, zt)                # the wooden top storey
    for k in range(int((x1 - x0) / 3.0)):
        xx = x0 + 1.5 + 3.0 * k + rng.uniform(-0.2, 0.2)
        K.opening('frameL', xx, yf - 0.6, zt - 3.0, 2.0, 2.3, 0.0, -1.0, 'rect', 0.35)
        K.opening('glass', xx, yf - 0.6, zt - 2.75, 1.3, 1.7, 0.0, -1.0, 'rect', 0.45)
    if balcony:
        K.box('wood', x0 + 2.0, yf - 2.4, x1 - 2.0, yf - 0.6, zt - 3.6, zt - 3.2)
        K.box('wood', x0 + 2.0, yf - 2.4, x1 - 2.0, yf - 2.2, zt - 3.2, zt - 2.2)
        for xx in (x0 + 2.0, x1 - 2.2):
            K.box('wood', xx, yf - 2.4, xx + 0.2, yf - 0.6, zt - 3.2, zt - 2.2)
    K.box('wood', x0 - 1.2, yf - 1.8, x1 + 1.2, yb, zt, zt + 0.6)               # the eaves
    K.box('shade', x0 - 0.2, yf - 0.6, x1 + 0.2, yb, zt + 0.6, zt + 1.8)        # the gap under the raised roof
    ym, rise = (yf + yb) / 2.0, 0.22 * (yb - yf)
    role = 'gold' if roof == 'gold' else 'roof'
    loft(role, [(rect(x0 - 2.2, yf - 2.8, x1 + 2.2, yb), zt + 1.8), (rect(x0 - 2.2, yf - 2.8, x1 + 2.2, yb), zt + 2.3),
                (rect(x0 - 0.6, ym - 0.3, x1 + 0.6, ym + 0.3), zt + 2.3 + rise)])
    if roof == 'gold':                                                          # the gilt pavilion over it, its finial
        cx = (x0 + x1) / 2.0
        K.box('wood', cx - 2.2, ym - 4.0, cx + 2.2, ym, zt + 2.3, zt + 2.3 + rise + 1.6)
        loft('gold', [(rect(cx - 3.4, ym - 5.2, cx + 3.4, ym + 1.0), zt + 2.3 + rise + 1.6),
                      (rect(cx - 0.3, ym - 2.3, cx + 0.3, ym - 1.7), zt + 2.3 + rise + 3.6)])
        finial(cx, ym - 2.0, zt + 2.3 + rise + 3.6, 3.2)
    else:
        finial((x0 + x1) / 2.0, ym, zt + 2.3 + rise, 1.6)


MX, MZ, MS = 13.0, 80.0, 1.4                                                     # the monastery drawn 1.4 times as large, about its middle
for spec in ((-30.0, -8.0, 60.0, 74.0, 9.0, 'white', 'grey', False), (-10.0, 20.0, 64.0, 82.0, 11.0, 'white', 'gold', True),
             (18.0, 34.0, 70.0, 85.0, 8.0, 'red', 'grey', False), (33.0, 56.0, 62.0, 77.0, 9.0, 'white', 'grey', True),
             (-4.0, 14.0, 84.0, 97.0, 8.0, 'white', 'gold', False), (24.0, 38.0, 88.0, 99.0, 7.0, 'white', 'grey', False),
             (-24.0, -12.0, 76.0, 86.0, 6.0, 'red', 'gold', False), (46.0, 58.0, 79.0, 89.0, 6.0, 'white', 'grey', False)):
    x0, x1, zb, zt, depth = spec[:5]
    temple(MX + (x0 - MX) * MS, MX + (x1 - MX) * MS, MZ + (zb - MZ) * MS, MZ + (zt - MZ) * MS, depth * MS, *spec[5:])

# ------------------------------------------------------------------ the stair up the face, flight by flight, its white parapet
STAIR_PEOPLE = []
za = ZF(-54.0) + 0.5
for xa, z0, xb, z1 in ((-54.0, za, -42.0, 36.0), (-42.0, 36.0, -54.0, 45.0), (-54.0, 45.0, -45.5, 52.2)):
    n = int(abs(xb - xa) / 1.1)
    for k in range(n + 1):
        t = k / n
        x, z = xa + (xb - xa) * t, z0 + (z1 - z0) * t
        y = yface(x, z)
        K.box('granite', x - 0.65, y - 3.0, x + 0.65, y + 1.5, z - 1.2, z)
        K.box('white', x - 0.65, y - 3.2, x + 0.65, y - 2.8, z, z + 1.0)
        if k % 6 == 3:
            STAIR_PEOPLE.append((x, y - 1.6, z))

# ------------------------------------------------------------------ the waterfall: streaks down the gully, spray, the pool
TOPZ = brink(FALL_X) - 1.0
fall = bmesh.new()
for k, dx in enumerate((-3.4, -1.9, -0.6, 0.7, 2.1, 3.3)):                       # separate streaks and veils, broken, the rock showing between
    w = rng.uniform(0.3, 0.7)
    z = TOPZ - rng.choice((0.0, 0.0, 4.0, 12.0))
    rows = []
    while z > PZ + 0.5:
        if rows and rng.random() < 0.18:
            for (a0, a1), (b0, b1) in zip(rows, rows[1:]):
                fall.faces.new((a0, a1, b1, b0))
            rows = []
            z -= rng.uniform(4.0, 9.0)
            continue
        drop = (TOPZ - z) / (TOPZ - PZ)
        x = FALL_X + dx * (0.35 + 0.9 * drop) + 0.5 * math.sin(z / 8.0 + k)
        y = yface(x, z) - 2.2 - 5.0 * math.exp(-(TOPZ - z) / 14.0)
        ww = w * (1.0 + 1.6 * drop * (0.5 + 0.5 * math.sin(z / 6.0 + 2.0 * k)))
        rows.append((fall.verts.new(PL.p(x - ww / 2, y, z)), fall.verts.new(PL.p(x + ww / 2, y, z))))
        z -= 2.0
    for (a0, a1), (b0, b1) in zip(rows, rows[1:]):
        fall.faces.new((a0, a1, b1, b0))
finish('tnFall', fall, material('tnFall', '#eef4f5', 0.4, emission=('#eef4f5', 0.35)), smooth_sides=False)
spray = bpy.data.metaballs.new('tnSpray')
spray.resolution = spray.render_resolution = 0.0022
PUFFS = [(FALL_X + rng.uniform(-6.0, 6.0), POOL_Y + rng.uniform(-3.0, 5.0), PZ + rng.uniform(0.5, 4.0), rng.uniform(1.2, 2.4)) for _ in range(10)]
PUFFS += [(FALL_X + rng.uniform(-3.0, 3.0), yface(FALL_X, zz) - 3.0, zz + rng.uniform(-1.0, 1.0), rng.uniform(0.9, 1.5)) for zz in (38.0, 50.0, 68.0)]
PUFFS += [(FALL_X + rng.uniform(-3.0, 3.0), yface(FALL_X, zz) - 3.5, zz, rng.uniform(1.0, 1.6)) for zz in (PZ + 8.0, PZ + 13.0)]
for x, y, z, r in PUFFS:
    el = spray.elements.new(type='BALL')
    el.co = PL.p(x, y, z)
    el.radius = 1.6 * r * S
spray.materials.append(material('tnSpray', '#eef3f5', 0.9, emission=('#eef3f5', 0.3)))
bpy.context.collection.objects.link(bpy.data.objects.new('tnSpray', spray))

# ------------------------------------------------------------------ the bridge, the chorten, the tall white flags, the strings of prayer flags
zd = max(ground(-73.0, -31.5), ground(-57.0, -31.5)) + 0.6
K.box('wood', -73.0, -33.0, -57.0, -30.0, zd - 0.5, zd)
for yy in (-33.0, -30.2):
    K.box('wood', -73.0, yy, -57.0, yy + 0.2, zd, zd + 1.1)
for xx in (-72.8, -65.1, -57.4):
    for yy in (-33.0, -30.2):
        K.box('wood', xx, yy, xx + 0.25, yy + 0.25, zd, zd + 2.6)
loft('roof', [(rect(-74.0, -34.0, -56.0, -29.0), zd + 2.6), (rect(-74.0, -31.7, -56.0, -31.3), zd + 4.0)])
CX, CY = -92.0, -52.0
cz = ground(CX, CY)
K.box('white', CX - 2.6, CY - 2.6, CX + 2.6, CY + 2.6, cz - 0.5, cz + 1.2)
K.box('white', CX - 2.0, CY - 2.0, CX + 2.0, CY + 2.0, cz + 1.2, cz + 2.4)
K.blob('white', CX, CY, cz + 3.4, 1.9, 0.9)
K.box('white', CX - 0.9, CY - 0.9, CX + 0.9, CY + 0.9, cz + 4.6, cz + 5.4)
for k in range(5):
    K.box('gold', CX - 0.6 + 0.1 * k, CY - 0.6 + 0.1 * k, CX + 0.6 - 0.1 * k, CY + 0.6 - 0.1 * k, cz + 5.4 + 0.45 * k, cz + 5.8 + 0.45 * k)
for px, py in ((-100.0, -50.0), (-98.0, -54.0), (-104.0, -47.0), (-86.0, -44.0), (-89.0, -40.0), (-102.0, -56.0)):
    pz = ground(px, py)
    K.box('pole', px - 0.12, py - 0.12, px + 0.12, py + 0.12, pz, pz + 10.0)
    K.box('f1', px + 0.12, py - 0.04, px + 0.8, py + 0.04, pz + 4.5, pz + 9.6)
for (x0, y0, h0), (x1, y1, z1) in (((-80.0, -44.0, 9.0), (-50.0, -26.0, 40.0)), ((-76.0, -50.0, 8.0), (-48.0, -34.0, 34.0)),
                                   ((-72.0, -28.0, 10.0), (-56.0, -16.0, 44.0)), ((-62.0, -26.0, 9.0), (-44.0, -20.0, 50.0))):
    z0 = ground(x0, y0) + h0
    K.box('pole', x0 - 0.12, y0 - 0.12, x0 + 0.12, y0 + 0.12, z0 - h0, z0)
    length = math.hypot(x1 - x0, y1 - y0)
    a = math.atan2(y1 - y0, x1 - x0)
    nf = int(length / 1.1)
    for k in range(nf):
        t = (k + 0.5) / nf
        z = z0 + (z1 - z0) * t - 0.08 * length * 4.0 * t * (1.0 - t)
        K.turned_box(f'f{k % 5}', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.75, 0.08, z - 0.8, z, a)

# ------------------------------------------------------------------ boulders on the scree at the foot
ROCKS = bmesh.new()
n_rocks = 0
for _ in range(600):
    x = rng.uniform(XA + 12.0, XB - 12.0)
    y = FY(x) - rng.uniform(1.0, 9.0)
    if fpos(x) < 0.15 or math.hypot(x - FALL_X, y - POOL_Y) < 10.0 or float(line_dist(x, y, TRAIL)) < 3.0 or PL.r(x, y) > REACH - 8.0:
        continue
    r = rng.uniform(1.2, 3.5)
    z = ground(x, y)
    geom = bmesh.ops.create_icosphere(ROCKS, subdivisions=1, radius=r * S, matrix=Matrix.Translation(PL.p(x, y, z + r * 0.2)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, 'Z'))
    for v in geom['verts']:
        v.co.x += rng.uniform(-0.3, 0.3) * r * S
        v.co.y += rng.uniform(-0.3, 0.3) * r * S
        v.co.z = PL.p(0, 0, z).z + (v.co.z - PL.p(0, 0, z).z) * 0.6
    n_rocks += 1
    if n_rocks >= 70:
        break
for k in range(0, len(STREAM) - 3, 3):                                          # rocks in and along the stream
    x, y = STREAM[k + 1][0] + rng.uniform(-2.5, 2.5), STREAM[k + 1][1] + rng.uniform(-2.5, 2.5)
    if PL.r(x, y) > REACH - 8.0:
        continue
    r = rng.uniform(0.8, 2.0)
    z = ground(x, y)
    bmesh.ops.create_icosphere(ROCKS, subdivisions=1, radius=r * S, matrix=Matrix.Translation(PL.p(x, y, z + r * 0.1)) @ Matrix.Diagonal((1.0, 0.8, 0.55, 1.0)))
n_rocks = 0
for _ in range(900):                                                            # boulders on the clearings' knolls
    x, y = rng.uniform(-REACH, REACH), rng.uniform(OY - REACH, OY - 10.0)
    if PL.r(x, y) > REACH - 8.0 or y - FY(x) > -10.0 or WOODS[at(x, y)] > -0.45:
        continue
    r = rng.uniform(1.0, 3.0)
    z = ground(x, y)
    bmesh.ops.create_icosphere(ROCKS, subdivisions=1, radius=r * S, matrix=Matrix.Translation(PL.p(x, y, z + r * 0.15)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, 'Z') @ Matrix.Diagonal((1.2, 0.9, 0.6, 1.0)))
    n_rocks += 1
    if n_rocks >= 50:
        break
finish('tnBoulders', ROCKS, GRANITE, smooth_sides=False)

# ------------------------------------------------------------------ blue pines, ragged layered crowns, on the slopes and the top
PINES = []
CELL = {}


def room(x, y, gap):
    key = (int(x // gap), int(y // gap))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for ox, oy in CELL.get((key[0] + dx, key[1] + dy), ()):
                if math.hypot(x - ox, y - oy) < gap:
                    return False
    CELL.setdefault(key, []).append((x, y))
    return True


for _ in range(9000):
    x, y = rng.uniform(-REACH, REACH), rng.uniform(OY - REACH, OY + REACH)
    if PL.r(x, y) > REACH - 7.0:
        continue
    d, fp = y - FY(x), fpos(x)
    front = d < -10.0
    top = 22.0 < d < 80.0 and fp > 0.25
    side = 0.0 < d < 70.0 and fp < 0.25 and PL.r(x, y) < REACH - 10.0
    if not (front or top or side):
        continue
    if WOODS[at(x, y)] < -0.05:                                                  # only in the woods, never the clearings
        continue
    if float(line_dist(x, y, STREAM)) < 5.0 or float(line_dist(x, y, TRAIL)) < 3.5 or math.hypot(x - FALL_X, y - POOL_Y) < 12.0 or math.hypot(x - CX, y - CY) < 6.0:
        continue
    if not room(x, y, 6.0 if front else 7.0):
        continue
    PINES.append((x, y, rng.uniform(13.0, 23.0) if front else rng.uniform(10.0, 17.0)))
    if len(PINES) >= 340:
        break
SHRUBS = bpy.data.metaballs.new('tnShrubs')                                   # rhododendron and juniper scrub in the clearings
SHRUBS.resolution = SHRUBS.render_resolution = 0.0022
n_sh = 0
for _ in range(4000):
    x, y = rng.uniform(-REACH, REACH), rng.uniform(OY - REACH, OY - 10.0)
    if PL.r(x, y) > REACH - 6.0 or y - FY(x) > -10.0 or not -0.5 < WOODS[at(x, y)] < -0.05 or ZONE[at(x, y)] in (2, 3):
        continue
    z = ground(x, y)
    for _ in range(rng.randint(2, 4)):
        el = SHRUBS.elements.new(type='ELLIPSOID')
        el.co = PL.p(x + rng.uniform(-1.5, 1.5), y + rng.uniform(-1.5, 1.5), z + 0.8)
        el.radius = 1.6 * rng.uniform(1.0, 1.8) * S
        el.size_z = 0.6
    n_sh += 1
    if n_sh >= 160:
        break
SHRUBS.materials.append(material('tnShrub', '#4f6a36', 0.85, vary='#5d7a3e', vary_scale=300, bump=0.6, bump_scale=2000, emission=('#4f6a36', 0.12)))
bpy.context.collection.objects.link(bpy.data.objects.new('tnShrubs', SHRUBS))
for half, (name, colour, vary) in enumerate((('tnPineA', '#35573c', '#3e6244'), ('tnPineB', '#45673f', '#4e7247'))):
    mb = bpy.data.metaballs.new(name)
    mb.resolution = mb.render_resolution = 0.0022
    for x, y, h in PINES[half::2]:
        z = ground(x, y)
        K.box('trunk', x - 0.25, y - 0.25, x + 0.25, y + 0.25, z - 0.3, z + h * 0.45)
        w = h / 5.5
        for cz, cr, sz in ((0.95, 0.32, 1.6), (0.66, 0.5, 2.0)):                 # the leading shoot, the upright core
            el = mb.elements.new(type='ELLIPSOID')
            el.co = PL.p(x, y, z + h * cz)
            el.radius = 1.6 * w * cr * S
            el.size_z = sz
        for _ in range(rng.randint(4, 7)):                                        # the drooping clumps of needles, at odd heights and sides
            t = rng.uniform(0.25, 0.85)
            az = rng.uniform(0.0, 6.283)
            off = w * (1.05 - t) * rng.uniform(0.6, 1.0)
            el = mb.elements.new(type='ELLIPSOID')
            el.co = PL.p(x + off * math.cos(az), y + off * math.sin(az), z + h * t - 0.3 * w)
            el.radius = 1.6 * w * (0.75 - 0.4 * t) * rng.uniform(0.8, 1.2) * S
            el.size_z = 0.55
    mb.materials.append(material(name, colour, 0.85, vary=vary, vary_scale=300, bump=0.6, bump_scale=2000, emission=(colour, 0.12)))
    bpy.context.collection.objects.link(bpy.data.objects.new(name, mb))

# ------------------------------------------------------------------ build; people on the trail, the bridge, the stair and the terraces
K.build(MATS_K, 'tn')
spots = STAIR_PEOPLE + TERRACES
for _ in range(34):
    seg = rng.randrange(len(TRAIL) - 1)
    t = rng.random()
    (ax, ay), (bx_, by_) = TRAIL[seg], TRAIL[seg + 1]
    x, y = ax + (bx_ - ax) * t + rng.uniform(-0.8, 0.8), ay + (by_ - ay) * t + rng.uniform(-0.8, 0.8)
    if PL.r(x, y) < REACH - 6.0:
        spots.append((x, y, zd if -73.0 < x < -57.0 and abs(y + 31.5) < 1.6 else ground(x, y)))
K.people(spots, PL.people_scale(1.5), seed=1692)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('tigers-nest')

# Antarctica: Port Lockroy's Bransfield House on Goudier Island, in the high-quality look (hq.py, parts.py, scenery.py),
# laid out in metres, every detail built in depth: the black weatherboarded hut on its plinth, each board a wedge
# standing out of the wall, its chunky red window frames with their sills and glazing bars round glass set back
# behind them, the red panelled doors up their timber steps, the felt roof with its battens and the stove pipe, the
# lean-to at its end; the Nissen hut with its ribbed roof; the Union Jack on its pole, its crosses laid one over
# another; the island's rocks and boulders with soft drifts of snow, gentoo penguins standing and sitting on their
# pebble nests all round, visitors; the cold sea round the island to the base's edge, ice floes and a growler on it,
# and a Zodiac come ashore.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P antarctica.py -- antarctica-1024.png 1024 antarctica.blend [samples]
import math, os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery as sc
import hq
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1944)
R = 22.0
PL = Plan(1.494 / R, origin=(0.0, 2.0))
S = PL.S
LEVEL = -0.003                                      # the sea's surface, tile units above G
ZW = LEVEL / S                                      # the same in metres
SEA_COLOUR = '#2f6f8c'
IC = (0.0, 3.0)                                     # the island's middle
HX0, HY0, HX1, HY1 = -7.0, -1.2, 7.0, 5.2          # Bransfield House
LX1 = 10.2                                          # its lean-to runs on east to here
NC = (-9.5, 10.0)                                   # the Nissen hut
H0 = 2.2                                            # the level the huts stand on
SITES = [(HX0 - 1.0, HY0 - 2.6, LX1 + 0.8, HY1 + 1.0, H0), (NC[0] - 3.2, NC[1] - 2.8, NC[0] + 3.2, NC[1] + 2.8, H0 - 0.2)]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def metres(x, y):
    return x / S + PL.ox, y / S + PL.oy


def nz(x, y, f, s):
    return mnoise.noise(Vector((x * f, y * f, s)))


def coast(a):
    return 15.5 + 2.0 * math.sin(3 * a + 0.7) + 1.2 * math.sin(5 * a + 2.1) + 0.6 * math.sin(8 * a + 1.0)


def tin(x, y):
    """How far inside the island's shore (x, y) metres lies (negative out at sea)."""
    dx, dy = x - IC[0], y - IC[1]
    return coast(math.atan2(dy, dx)) - math.hypot(dx, dy)


def wet(x, y):
    return tin(x, y) < 0.15


def height(x, y):
    """The ground, metres: the island's low rocky hump, levelled where the huts stand, the sea's bed round it; at
    the rim the land comes down to the turf top and the bed up to just under the water."""
    t = tin(x, y)
    z = -0.9 + 1.15 * smooth((t + 1.4) / 2.0) + 2.0 * smooth(t / 7.0) + (0.8 * nz(x, y, 0.3, 1.7) + 0.3 * nz(x, y, 1.1, 4.2)) * smooth(t / 2.5)
    z += 0.7 * (1.0 - abs(nz(x, y, 0.22, 7.3))) ** 4 * smooth(t / 3.0)                        # rocky ridges
    kd = math.hypot((x - 2.0) / 10.0, (y - 15.0) / 5.5)
    z += (7.5 * smooth(1.0 - kd) + 0.8 * nz(x, y, 0.5, 9.1) * smooth(1.2 - kd)) * smooth(t / 3.5)   # the snowy knoll behind the huts
    for x0, y0, x1, y1, lv in SITES:
        e = max(x0 - x, x - x1, y0 - y, y - y1)
        if e < 2.5:
            f = smooth(e / 2.5)
            z = lv + (z - lv) * f
    d = PL.r(x, y)
    if z > 0.0:
        z *= smooth((PL.reach - 0.8 - d) / 4.0)
    if z < ZW - 0.1:
        z = ZW - 0.1 - (ZW - 0.1 - z) * smooth((PL.reach - 0.4 - d) / 2.5)
    return z


class Sea:
    """The sea round the island: its bed, level water to the base's edge in a flat matte cut (at the wood's
    height), the rocks everywhere else."""
    order = 1

    def __init__(self, land_):
        self.land = land_
        self.i_side = land_.mat(material('anSeaSide', sc._shade(SEA_COLOUR, 0.85), 0.75))
        self.i_bed = land_.mat(material('anBed', '#5e6466', 0.9, vary='#555b5d', vary_scale=30.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        X, Y = metres(x, y)
        if math.hypot(x, y) > sc.RIM_IN:
            return self.i_side if wet(X, Y) else 0
        if z < LEVEL + 0.002:
            return self.i_bed
        return 0                                                      # rock, never the earth shade, however steep

    def clear(self, x, y, r):
        X, Y = metres(x, y)
        R_ = r / S
        return min(tin(X + i * R_, Y + j * R_) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) > 1.2

    def dress(self):
        r_edge, nr, ns = PLINTH_R - 0.005, 200, 640
        bottom = -hq.TURF + 0.002
        mat = material('anSea', SEA_COLOUR, 0.1, vary=sc._shade(SEA_COLOUR, 1.12), vary_scale=7.0, bump=0.05, bump_scale=40.0, coat=0.5)
        cut = sc._water_cut('anSeaCut', SEA_COLOUR, LEVEL, bottom)
        V, F, idx, vid = [], [], [], {}

        def vert(i, j):
            key = (i, j % ns) if i else (0, 0)
            if key not in vid:
                r, a = r_edge * i / nr, 2 * math.pi * key[1] / ns
                vid[key] = len(V)
                V.append((r * math.cos(a), r * math.sin(a), G + LEVEL))
            return vid[key]
        edge = []
        for i in range(nr):
            r = r_edge * (i + 0.5) / nr
            for j in range(ns):
                a = 2 * math.pi * (j + 0.5) / ns
                t = tin(*metres(r * math.cos(a), r * math.sin(a)))
                if not (t < 0.15 or (t < 1.6 and r < sc.RIM_IN - 0.01)):
                    continue
                F.append((vert(0, 0), vert(1, j), vert(1, j + 1)) if i == 0 else (vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)))
                idx.append(0)
                if i == nr - 1:
                    edge.append(j)
        for j in edge:
            a0, a1 = 2 * math.pi * j / ns, 2 * math.pi * (j + 1) / ns
            b0 = len(V)
            V += [(r_edge * math.cos(a0), r_edge * math.sin(a0), G + bottom), (r_edge * math.cos(a1), r_edge * math.sin(a1), G + bottom)]
            F.append((vert(nr, j), b0, b0 + 1, vert(nr, j + 1)))
            idx.append(1)
        sc._mesh('anSea', V, F, [mat, cut], idx, smooth=False)


# ------------------------------------------------------------------ materials
BLACK = cavity(material('anBlack', '#2e3034', 0.7, vary='#34363b', vary_scale=40), 0.02, 0.5)
RED = cavity(material('anRed', '#b3261e', 0.5, vary='#a8231c', vary_scale=40), 0.02, 0.5)
ROOFM = cavity(material('anRoof', '#3b3e43', 0.8, vary='#43464b', vary_scale=60), 0.02, 0.5)
BATTEN = material('anBatten', '#4d5056', 0.75)
GLASS = material('anGlass', '#2c3d4b', 0.15, coat=0.6)
STONE = cavity(material('anPlinth', '#6c6b68', 0.9, vary='#62615e', vary_scale=40), 0.02, 0.6)
TIMBER = cavity(material('anTimber', '#7d6f60', 0.85, vary='#716355', vary_scale=60), 0.02, 0.5)
TIN = cavity(material('anTin', '#4b4f54', 0.5, metallic=0.3), 0.02, 0.5)
SNOW = material('anSnow', '#f3f6f8', 0.55, vary='#e6edf2', vary_scale=8.0, bump=0.15, bump_scale=60.0)
ICE = material('anIce', '#e4f0f4', 0.3, vary='#d3e6ee', vary_scale=10.0, coat=0.4)
ROCK = material('anRock', '#6c6862', 0.9, vary='#615d58', vary_scale=20.0, bump=0.4, bump_scale=80.0)
PBLACK = material('anPenguinBlack', '#22252a', 0.6)
PWHITE = material('anPenguinWhite', '#f4f4f2', 0.6)
PORANGE = material('anPenguinOrange', '#e2552a', 0.5)
PEBBLE = material('anPebble', '#8c877f', 0.9, vary='#7b766f', vary_scale=60.0)
FBLUE = material('anFlagBlue', '#1d3f8a', 0.6)
FRED = material('anFlagRed', '#c8102e', 0.6)
FWHITE = material('anFlagWhite', '#f5f5f3', 0.6)
WHITEP = cavity(material('anWhitePaint', '#ecebe6', 0.6), 0.02, 0.5)
ZODIAC = material('anZodiac', '#4a4f55', 0.6)

# ------------------------------------------------------------------ the ground: the island's rocks and the sea
land = Land(base=lambda x, y: height(*metres(x, y)) * S, grass=('#7f7b75', '#736f69'), earth='#736f69', cut='#736f69')
land.add(Sea(land))
land.build(rings=420, segs=1260)
K = Kit(PL)


def gz(x, y):
    return land.z(*PL.xy(x, y)) / S


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


# ------------------------------------------------------------------ Bransfield House: plinth, weatherboarded walls, red windows and doors, roof, stove pipe, lean-to
FZ = H0 + 0.6                                                         # the floor
EZ = FZ + 3.0                                                         # the eaves
RISE = 2.6
BOARD = 0.32


def boards(ax, ay, bx, by, z0, z1, gaps):
    """Weatherboards along a wall from (ax, ay) to (bx, by) (its outside to the right), each a wedge standing out
    from the wall at its foot, rows from z0 to z1, broken round the openings in gaps ((u0, u1, z0, z1) along it)."""
    L = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / L, (by - ay) / L
    nx, ny = dy, -dx
    zb = z0
    while zb < z1 - 0.05:
        spans = [(0.0, L)]
        for g0, g1, gz0, gz1 in gaps:
            if zb < gz1 and zb + BOARD > gz0:
                spans = [s for a, b in spans for s in ((a, min(b, g0)), (max(a, g1), b)) if s[1] - s[0] > 0.05]
        for a, b in spans:
            u = (a + b) / 2
            K.side_prism('black', ax + dx * u, ay + dy * u, nx, ny, b - a,
                         [(-0.03, zb), (0.09, zb), (0.012, min(zb + BOARD + 0.01, z1)), (-0.03, min(zb + BOARD + 0.01, z1))])
        zb += BOARD


def red_window(ax, ay, dx, dy, u, z0, w=1.1, h=1.35):
    """A window on a wall (along (dx, dy) from (ax, ay), its outside to the right): glass set back behind a chunky red
    frame standing well proud, a deep sill, two glazing bars across and one up."""
    nx, ny = dy, -dx
    x, y = ax + dx * u, ay + dy * u
    t = 0.17
    K.relief('glass', x, y, nx, ny, -0.05, 0.02, rect(-w / 2, z0, w / 2, z0 + h))
    K.relief('red', x, y, nx, ny, -0.05, 0.24, rect(-w / 2 - t, z0, -w / 2, z0 + h + t))
    K.relief('red', x, y, nx, ny, -0.05, 0.24, rect(w / 2, z0, w / 2 + t, z0 + h + t))
    K.relief('red', x, y, nx, ny, -0.05, 0.24, rect(-w / 2, z0 + h, w / 2, z0 + h + t))
    K.relief('red', x, y, nx, ny, -0.05, 0.32, rect(-w / 2 - t - 0.1, z0 - 0.2, w / 2 + t + 0.1, z0))
    K.relief('red', x, y, nx, ny, -0.05, 0.15, rect(-0.04, z0, 0.04, z0 + h))
    for f in (1 / 3, 2 / 3):
        K.relief('red', x, y, nx, ny, -0.05, 0.12, rect(-w / 2, z0 + h * f - 0.04, w / 2, z0 + h * f + 0.04))
    return (u - w / 2 - t - 0.1, u + w / 2 + t + 0.1, z0 - 0.2, z0 + h + t)


def red_door(ax, ay, dx, dy, u, z0, w=1.05, h=2.15):
    """A red door in its frame: the leaf set back, four raised panels on it, the frame standing proud round it."""
    nx, ny = dy, -dx
    x, y = ax + dx * u, ay + dy * u
    t = 0.16
    K.relief('red', x, y, nx, ny, -0.05, 0.03, rect(-w / 2, z0, w / 2, z0 + h))
    for pu in (-w / 4, w / 4):
        for pz0, pz1 in ((0.15, 0.95), (1.1, 1.95)):
            K.relief('red', x, y, nx, ny, -0.05, 0.08, rect(pu - w / 4 + 0.08, z0 + pz0, pu + w / 4 - 0.08, z0 + pz1))
    K.relief('red', x, y, nx, ny, -0.05, 0.25, rect(-w / 2 - t, z0, -w / 2, z0 + h + t))
    K.relief('red', x, y, nx, ny, -0.05, 0.25, rect(w / 2, z0, w / 2 + t, z0 + h + t))
    K.relief('red', x, y, nx, ny, -0.05, 0.25, rect(-w / 2, z0 + h, w / 2, z0 + h + t))
    return (u - w / 2 - t, u + w / 2 + t, z0, z0 + h + t)


def steps(x, y, nx, ny, w, z_top, n):
    """Timber steps out from a door at (x, y) down to the ground, a landing at the top, posts and a rail."""
    ux, uy = -ny, nx
    run = 0.9 + 0.32 * n
    for k in range(n + 1):
        d0 = 0.0 if k == 0 else 0.9 + 0.32 * (k - 1)
        d1 = 0.9 if k == 0 else d0 + 0.34
        zt = z_top - 0.2 * k
        pts = [(x + nx * d0 + ux * s * w / 2, y + ny * d0 + uy * s * w / 2) for s in (-1, 1)] + \
              [(x + nx * d1 + ux * s * w / 2, y + ny * d1 + uy * s * w / 2) for s in (1, -1)]
        K.solid('timber', pts, gz(x + nx * d1, y + ny * d1) - 0.4, zt)
    for s in (-1, 1):
        px, py = x + ux * s * (w / 2 - 0.05), y + uy * s * (w / 2 - 0.05)
        K.box('timber', px - 0.05 + nx * 0.85, py - 0.05 + ny * 0.85, px + 0.05 + nx * 0.85, py + 0.05 + ny * 0.85, z_top - 0.4, z_top + 0.95)
        K.box('timber', px - 0.05 + nx * (run - 0.1), py - 0.05 + ny * (run - 0.1), px + 0.05 + nx * (run - 0.1), py + 0.05 + ny * (run - 0.1),
              z_top - 0.2 * n - 0.5, z_top - 0.2 * n + 0.95)
        bar(f'anRail{x:.0f}{s}', TIMBER, PL.p(px + nx * 0.85, py + ny * 0.85, z_top + 0.9),
            PL.p(px + nx * (run - 0.1), py + ny * (run - 0.1), z_top - 0.2 * n + 0.9), 0.07 * S)


K.box('stone', HX0 - 0.1, HY0 - 0.1, HX1 + 0.1, HY1 + 0.1, H0 - 1.0, FZ)
K.box('stone', HX1 + 0.1, HY0 + 0.9, LX1 + 0.1, HY1 - 0.9, H0 - 1.0, FZ - 0.02)
K.box('black', HX0, HY0, HX1, HY1, FZ - 0.05, EZ)
YM = (HY0 + HY1) / 2
# the front: four windows and the door
fg = [red_window(HX0, HY0, 1.0, 0.0, u, FZ + 1.0) for u in (1.6, 4.3, 10.6, 12.6)]
fg.append(red_door(HX0, HY0, 1.0, 0.0, 7.6, FZ))
boards(HX0, HY0, HX1, HY0, FZ, EZ, fg)
steps(HX0 + 7.6, HY0 - 0.03, 0.0, -1.0, 1.6, FZ, 3)
# the west end: two windows; the gable over it boarded too
wg = [red_window(HX0, HY1, 0.0, -1.0, u, FZ + 1.0) for u in (1.7, 4.7)]
boards(HX0, HY1, HX0, HY0, FZ, EZ, wg)
K.prism_x('black', HX0, HX1, [(HY0, EZ), (HY1, EZ), (HY1, EZ + 0.3), (YM, EZ + RISE - 0.05), (HY0, EZ + 0.3)])
for zb in [EZ + k * BOARD for k in range(int((RISE - 0.3) / BOARD))]:        # the gable's boards, each row shorter under the roof
    half = (HY1 - HY0) / 2 * (1.0 - (zb + BOARD - EZ) / RISE)
    if half > 0.2:
        K.side_prism('black', HX0, YM, -1.0, 0.0, 2 * half, [(-0.03, zb), (0.09, zb), (0.012, zb + BOARD + 0.01), (-0.03, zb + BOARD + 0.01)])
# the roof: felt on boards, thick at its eaves, battens down both slopes, a ridge capping, the barge boards; the stove pipe
K.prism_x('roof', HX0 - 0.45, HX1 + 0.45, [(HY0 - 0.55, EZ - 0.12), (YM, EZ + RISE - 0.12), (HY1 + 0.55, EZ - 0.12), (HY1 + 0.55, EZ + 0.16),
                                           (YM, EZ + RISE + 0.2), (HY0 - 0.55, EZ + 0.16)])
K.box('roof', HX0 - 0.5, YM - 0.22, HX1 + 0.5, YM + 0.22, EZ + RISE + 0.05, EZ + RISE + 0.36)
SLOPE = (RISE + 0.04) / ((HY1 - HY0) / 2 + 0.55)
BT = bmesh.new()
for k in range(int((HX1 - HX0 + 0.9) / 0.9) + 1):
    x = HX0 - 0.4 + k * 0.9
    for s in (-1, 1):
        y_e = YM + s * ((HY1 - HY0) / 2 + 0.55)
        a = [BT.verts.new(PL.p(x + o, y_e, EZ + 0.16 + 0.01)) for o in (-0.06, 0.06)]
        b = [BT.verts.new(PL.p(x + o, YM + s * 0.2, EZ + 0.16 + SLOPE * ((HY1 - HY0) / 2 + 0.35) + 0.01)) for o in (-0.06, 0.06)]
        top = [BT.verts.new(PL.p(x, y_e, EZ + 0.16 + 0.12)), BT.verts.new(PL.p(x, YM + s * 0.2, EZ + 0.16 + SLOPE * ((HY1 - HY0) / 2 + 0.35) + 0.12))]
        add_prism(BT, [a[0], a[1], top[0]], [b[0], b[1], top[1]])
finish('anBattens', BT, BATTEN, smooth_sides=False)
for x in (HX0 - 0.47, HX1 + 0.47):                                    # the barge boards
    K.prism_x('black', x - 0.07, x + 0.07, [(HY0 - 0.6, EZ - 0.2), (YM, EZ + RISE - 0.2), (HY1 + 0.6, EZ - 0.2), (HY1 + 0.6, EZ + 0.22),
                                            (YM, EZ + RISE + 0.25), (HY0 - 0.6, EZ + 0.22)])
cylinder('anStovePipe', TIN, 0.2 * S, 2.2 * S, PL.p(-2.5, YM + 1.2, EZ + 1.4), segs=16)
lathe('anStoveCap', TIN, [(0.0, 0.0), (0.42 * S, 0.0), (0.0, 0.35 * S)], PL.p(-2.5, YM + 1.2, EZ + 3.6), segs=16)
# the lean-to on the east end: its walls, a door and a window, its own sloping roof
LZ1, LZ0 = EZ - 0.35, EZ - 0.95                                       # its roof's top at the house, at its end
K.box('black', HX1 - 0.02, HY0 + 1.0, LX1, HY1 - 1.0, FZ - 0.05, LZ0)
K.prism_y('black', HY0 + 1.0, HY1 - 1.0, [(HX1 - 0.02, LZ0 - 0.01), (LX1, LZ0 - 0.01), (HX1 - 0.02, LZ1)])
lg = [red_door(HX1, HY0 + 1.0, 1.0, 0.0, 1.6, FZ - 0.1, w=0.95, h=1.9)]
boards(HX1, HY0 + 1.0, LX1, HY0 + 1.0, FZ, LZ0, lg)
eg = [red_window(LX1, HY0 + 1.0, 0.0, 1.0, (HY1 - HY0 - 2.0) / 2, FZ + 0.9, w=0.9, h=1.1)]
boards(LX1, HY0 + 1.0, LX1, HY1 - 1.0, FZ, LZ0, eg)
K.prism_y('roof', HY0 + 0.6, HY1 - 0.6, [(HX1 - 0.1, LZ1 - 0.12), (LX1 + 0.45, LZ0 - 0.17), (LX1 + 0.45, LZ0 + 0.1), (HX1 - 0.1, LZ1 + 0.15)])
steps(HX1 + 1.6, HY0 + 0.97, 0.0, -1.0, 1.3, FZ - 0.1, 2)
# the east end's gable above the lean-to, boarded
for zb in [EZ + k * BOARD for k in range(int((RISE - 0.3) / BOARD))]:
    half = (HY1 - HY0) / 2 * (1.0 - (zb + BOARD - EZ) / RISE)
    if half > 0.2:
        K.side_prism('black', HX1, YM, 1.0, 0.0, 2 * half, [(-0.03, zb), (0.09, zb), (0.012, zb + BOARD + 0.01), (-0.03, zb + BOARD + 0.01)])

# ------------------------------------------------------------------ the Nissen hut: its ribbed half-round roof, end walls, a red door
NL, NR_ = 5.6, 2.1
NZ0 = H0 - 0.2
for k in range(int(NL / 0.32) + 1):
    x = NC[0] - NL / 2 + k * NL / int(NL / 0.32)
    tube(f'anNissenRib{k}', TIN, [PL.p(x, NC[1] + NR_ * 1.02 * math.cos(math.pi * j / 16), NZ0 + NR_ * 1.02 * math.sin(math.pi * j / 16)) for j in range(17)],
         0.045 * S)
K.prism_x('tin', NC[0] - NL / 2, NC[0] + NL / 2, [(NC[1] + NR_ * math.cos(math.pi * j / 16), NZ0 + NR_ * math.sin(math.pi * j / 16)) for j in range(17)])
for xa, xb in ((NC[0] - NL / 2 - 0.12, NC[0] - NL / 2 + 0.02), (NC[0] + NL / 2 - 0.02, NC[0] + NL / 2 + 0.12)):     # its timber end walls
    K.prism_x('black', xa, xb, [(NC[1] + (NR_ - 0.05) * math.cos(math.pi * j / 16), NZ0 + (NR_ - 0.05) * math.sin(math.pi * j / 16)) for j in range(17)])
K.box('stone', NC[0] - NL / 2 - 0.3, NC[1] - NR_ - 0.2, NC[0] + NL / 2 + 0.2, NC[1] + NR_ + 0.2, NZ0 - 0.8, NZ0 + 0.05)
red_door(NC[0] + NL / 2 + 0.12, NC[1], 0.0, 1.0, 0.0, NZ0 + 0.05, w=1.0, h=1.6)

# ------------------------------------------------------------------ the flagpole and the Union Jack, its crosses laid one over another
FX_, FY_ = -3.6, -5.2
FPZ = gz(FX_, FY_)
K.box('stone', FX_ - 0.45, FY_ - 0.45, FX_ + 0.45, FY_ + 0.45, FPZ - 0.4, FPZ + 0.35)
cylinder('anFlagpole', WHITEP, 0.09 * S, 8.2 * S, PL.p(FX_, FY_, FPZ + 0.35), r2=0.06 * S, segs=12)
lathe('anFlagBall', M['gold'], [(0.0, 0.0), (0.16 * S, 0.06 * S), (0.18 * S, 0.18 * S), (0.1 * S, 0.32 * S), (0.0, 0.36 * S)], PL.p(FX_, FY_, FPZ + 8.55),
      segs=16, smooth=True)
FL_, FH_ = 2.8, 1.4
FZT = FPZ + 8.3
FU0 = 0.1


def flag(role, d0, d1, pts):
    K.relief(role, FX_, FY_, 0.0, -1.0, d0, d1, [(FU0 + u, FZT - FH_ + v) for u, v in pts])


flag('fblue', -0.03, 0.03, rect(0.0, 0.0, FL_, FH_))
e = 0.3 / math.cos(math.atan2(FH_, FL_))                               # the saltires' half widths, measured up the flag's edges
er = 0.12 / math.cos(math.atan2(FH_, FL_))
for k_, (role, ee, d1) in enumerate((('fwhite', e, 0.06), ('fwhite', e, 0.07), ('fred', er, 0.09), ('fred', er, 0.1))):
    q = ee * FL_ / FH_
    if k_ % 2 == 0:
        flag(role, 0.0, d1, [(0.0, 0.0), (q, 0.0), (FL_, FH_ - ee), (FL_, FH_), (FL_ - q, FH_), (0.0, ee)])
    else:
        flag(role, 0.0, d1, [(0.0, FH_), (0.0, FH_ - ee), (FL_ - q, 0.0), (FL_, 0.0), (FL_, ee), (q, FH_)])
cw, cr = FH_ / 6, FH_ / 10
flag('fwhite', 0.0, 0.12, rect(0.0, FH_ / 2 - cw, FL_, FH_ / 2 + cw))
flag('fwhite', 0.0, 0.13, rect(FL_ / 2 - cw, 0.0, FL_ / 2 + cw, FH_))
flag('fred', 0.0, 0.15, rect(0.0, FH_ / 2 - cr, FL_, FH_ / 2 + cr))
flag('fred', 0.0, 0.16, rect(FL_ / 2 - cr, 0.0, FL_ / 2 + cr, FH_))

# ------------------------------------------------------------------ the sea: ice floes, a growler, the Zodiac at the landing
for k, (cx, cy, rr, n) in enumerate(((10.0, -13.0, 2.2, 9), (-12.5, -10.5, 1.6, 8), (16.5, -6.0, 1.3, 7))):
    pts = [(cx + rr * (1.0 + 0.25 * math.sin(3 * j + k)) * math.cos(2 * math.pi * j / n), cy + rr * (1.0 + 0.25 * math.sin(3 * j + k)) * 0.8 * math.sin(2 * math.pi * j / n))
           for j in range(n)]
    K.solid('ice', pts, ZW - 0.4, ZW + 0.32 + 0.05 * k)
for k, (cx, cy, rr) in enumerate(((6.5, -15.5, 0.9), (7.3, -15.1, 0.6), (5.9, -14.9, 0.55))):
    K.blob('ice', cx, cy, ZW + 0.1, rr, 0.8)
ZC, ZA = (3.2, -15.4), 1.74                                           # the Zodiac's middle and its heading, its bow on the rocks
za, zb = math.cos(ZA), math.sin(ZA)
ZK = 1.3                                                              # drawn this much larger, to read at map size
loop = [(-1.9, -0.75), (0.6, -0.75), (1.35, -0.55), (1.8, 0.0), (1.35, 0.55), (0.6, 0.75), (-1.9, 0.75)]
tube('anZodiacTube', ZODIAC, [PL.p(ZC[0] + ZK * (za * u - zb * v), ZC[1] + ZK * (zb * u + za * v), ZW + 0.38) for u, v in loop], 0.36 * S)
K.solid('zodiac', [(ZC[0] + ZK * (za * u - zb * v), ZC[1] + ZK * (zb * u + za * v)) for u, v in ((-1.9, -0.55), (1.2, -0.45), (1.5, 0.0), (1.2, 0.45), (-1.9, 0.55))],
        ZW - 0.05, ZW + 0.16)
K.turned_box('black', ZC[0] - za * 2.05 * ZK, ZC[1] - zb * 2.05 * ZK, 0.3, 0.28, ZW + 0.1, ZW + 1.2, ZA)          # the motor's leg
K.turned_box('black', ZC[0] - za * 2.1 * ZK, ZC[1] - zb * 2.1 * ZK, 0.75, 0.55, ZW + 1.05, ZW + 1.75, ZA)         # its cowling

# ------------------------------------------------------------------ snow lying in soft drifts on the rocks, rounded at its edges
BUSY = [(HX0 - 1.5, HY0 - 3.5, LX1 + 1.2, HY1 + 1.2), (NC[0] - 3.8, NC[1] - 3.2, NC[0] + 3.4, NC[1] + 3.2), (FX_ - 1.2, FY_ - 1.2, FX_ + 1.2, FY_ + 1.2)]


def busy(x, y, m=0.0):
    return any(x0 - m < x < x1 + m and y0 - m < y < y1 + m for x0, y0, x1, y1 in BUSY)


SNOWS = []
for k, a in enumerate((0.25, 0.95, 1.55, 2.2, 2.85, 3.55, 4.3, 5.0, 5.65)):
    rr = rng.uniform(1.6, 2.6)
    cx, cy = IC[0] + (coast(a) - rr - 1.8) * math.cos(a), IC[1] + (coast(a) - rr - 1.8) * math.sin(a)
    if not busy(cx, cy, rr + 0.4) and PL.r(cx, cy) + rr < PL.reach - 1.5:
        SNOWS.append((cx, cy, rr, 0.7 * k))
SNOWS.append((2.0, 15.0, 6.2, 0.4))                                   # the knoll's cap
tries = 0
while len(SNOWS) < 22 and tries < 2000:
    tries += 1
    x, y, rr = rng.uniform(-16.0, 16.0), rng.uniform(-14.0, 20.0), rng.uniform(0.9, 1.8)
    if (tin(x, y) > rr + 1.2 and not busy(x, y, rr + 0.6) and PL.r(x, y) + rr < PL.reach - 1.8
            and all(math.hypot(x - sn[0], y - sn[1]) > rr + sn[2] + 0.8 for sn in SNOWS)
            and all(math.hypot(x - c[0], y - c[1]) > c[2] * 0.6 + rr for c in ((-10.5, -4.5, 3.2), (10.5, -4.0, 2.8), (-1.5, -8.5, 2.2)))):
        SNOWS.append((x, y, rr, rng.uniform(0, 6)))


def snow_r(sn, a):
    cx, cy, r, s = sn
    return r * (1.0 + 0.22 * math.sin(3 * a + s) + 0.12 * math.sin(7 * a + 2 * s))


def on_snow(x, y, margin=0.3):
    return any(math.hypot(x - sn[0], y - sn[1]) < snow_r(sn, math.atan2(y - sn[1], x - sn[0])) + margin for sn in SNOWS)


V, F = [], []
for sn in SNOWS:
    cx, cy = sn[0], sn[1]
    nr, ns = 7, 56
    base = len(V)
    tx, ty = PL.xy(cx, cy)
    V.append((tx, ty, G + land.z(tx, ty) + 0.3 * S))
    for i in range(1, nr + 1):
        f = i / nr
        for j in range(ns):
            a = 2 * math.pi * j / ns
            r = snow_r(sn, a) * f
            while r > 0.2 and tin(cx + r * math.cos(a), cy + r * math.sin(a)) < 1.0:
                r *= 0.9                                              # never down to the water
            tx, ty = PL.xy(cx + r * math.cos(a), cy + r * math.sin(a))
            V.append((tx, ty, G + land.z(tx, ty) + (0.3 * (1.0 - f ** 2.5) - 0.02) * S))
    for j in range(ns):
        F.append((base, base + 1 + j, base + 1 + (j + 1) % ns))
    for i in range(1, nr):
        for j in range(ns):
            a0, a1 = base + 1 + (i - 1) * ns, base + 1 + i * ns
            F.append((a0 + j, a1 + j, a1 + (j + 1) % ns, a0 + (j + 1) % ns))
sc._mesh('anSnowDrifts', V, F, [SNOW], [0] * len(F), smooth=True)

# ------------------------------------------------------------------ boulders: along the shore, and a few on the island
n_b = 0
while n_b < 70:
    a = rng.uniform(0, 2 * math.pi)
    rad = coast(a) - rng.uniform(-0.6, 2.2) if rng.random() < 0.7 else rng.uniform(3.0, coast(a) - 2.0)
    x, y = IC[0] + rad * math.cos(a), IC[1] + rad * math.sin(a)
    if PL.r(x, y) > PL.reach - 2.0 or busy(x, y, 0.8) or on_snow(x, y, 0.2) or math.hypot(x - ZC[0], y - ZC[1]) < 2.8:
        continue
    r = rng.uniform(0.35, 1.0)
    K.blob('rock', x, y, max(gz(x, y), ZW) - 0.25 * r, r, rng.uniform(0.55, 0.85))
    n_b += 1

# ------------------------------------------------------------------ the gentoo penguins: standing and sitting on pebble nests round the huts
PB = {'black': bmesh.new(), 'white': bmesh.new(), 'orange': bmesh.new()}


def ell(role, c, h, radii, tilt=0.0):
    """An ellipsoid into the penguins' mesh: centre c (metres, with z), heading h, radii (forward, side, up)."""
    m = Matrix.Translation(PL.p(*c)) @ Matrix.Rotation(h, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Diagonal((radii[0] * S, radii[1] * S, radii[2] * S, 1.0))
    bmesh.ops.create_uvsphere(PB[role], u_segments=12, v_segments=8, radius=1.0, matrix=m)


def penguin(x, y, z, h, k, sitting):
    fx, fy = math.cos(h), math.sin(h)
    sx, sy = -fy, fx
    if sitting:
        ell('black', (x, y, z + 0.2 * k), h, (0.3 * k, 0.2 * k, 0.19 * k))
        hx, hy, hz = x + fx * 0.26 * k, y + fy * 0.26 * k, z + 0.4 * k
        ell('white', (x + fx * 0.16 * k, y + fy * 0.16 * k, z + 0.17 * k), h, (0.16 * k, 0.15 * k, 0.14 * k))
    else:
        ell('black', (x, y, z + 0.37 * k), h, (0.2 * k, 0.19 * k, 0.36 * k))
        ell('white', (x + fx * 0.07 * k, y + fy * 0.07 * k, z + 0.34 * k), h, (0.15 * k, 0.155 * k, 0.29 * k))
        for s in (-1, 1):
            ell('black', (x + sx * s * 0.18 * k, y + sy * s * 0.18 * k, z + 0.42 * k), h, (0.05 * k, 0.03 * k, 0.2 * k), tilt=s * 0.35)
            ell('orange', (x + fx * 0.07 * k + sx * s * 0.07 * k, y + fy * 0.07 * k + sy * s * 0.07 * k, z + 0.02 * k), h, (0.08 * k, 0.045 * k, 0.025 * k))
        hx, hy, hz = x + fx * 0.04 * k, y + fy * 0.04 * k, z + 0.77 * k
    ell('black', (hx, hy, hz), h, (0.13 * k, 0.12 * k, 0.13 * k))
    for s in (-1, 1):
        ell('white', (hx + sx * s * 0.08 * k + fx * 0.02 * k, hy + sy * s * 0.08 * k + fy * 0.02 * k, hz + 0.06 * k), h, (0.05 * k, 0.03 * k, 0.03 * k))
    ell('orange', (hx + fx * 0.14 * k, hy + fy * 0.14 * k, hz - 0.02 * k), h, (0.08 * k, 0.03 * k, 0.03 * k))


COLONIES = [(-10.5, -4.5, 3.2, 14), (10.5, -4.0, 2.8, 12), (-14.0, 4.0, 2.6, 9), (8.5, 10.5, 3.0, 12), (-1.5, -8.5, 2.2, 8), (-5.5, 14.5, 2.2, 7),
            (15.0, 5.5, 2.0, 6), (2.5, 9.0, 2.0, 7)]
PLACED = []
KP = 1.45                                                             # the penguins drawn this much larger than life, to read at map size
for cx, cy, cr, n in COLONIES:
    tries = 0
    got = 0
    while got < n and tries < 400:
        tries += 1
        a, rr = rng.uniform(0, 2 * math.pi), cr * math.sqrt(rng.random())
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        if tin(x, y) < 1.6 or busy(x, y, 0.7) or on_snow(x, y) or PL.r(x, y) > PL.reach - 2.0 or any(math.hypot(x - px, y - py) < 0.95 for px, py in PLACED):
            continue
        z = min(gz(x + i * 0.3, y + j * 0.3) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        sitting = rng.random() < 0.4
        if sitting or rng.random() < 0.3:
            K.blob('pebble', x, y, z - 0.08, 0.55, 0.28)
        penguin(x, y, z + (0.06 if sitting else 0.0), rng.uniform(-math.pi, math.pi) if not sitting else rng.uniform(-2.4, -0.7), KP * rng.uniform(0.92, 1.05),
                sitting)
        PLACED.append((x, y))
        got += 1
for role, mat in (('black', PBLACK), ('white', PWHITE), ('orange', PORANGE)):
    finish(f'anPenguins{role}', PB[role], mat, smooth_sides=True, smooth_all=True)

K.build({'black': BLACK, 'red': RED, 'roof': ROOFM, 'glass': GLASS, 'stone': STONE, 'timber': TIMBER, 'tin': TIN, 'ice': ICE, 'rock': ROCK,
         'pebble': PEBBLE, 'fblue': FBLUE, 'fred': FRED, 'fwhite': FWHITE, 'zodiac': ZODIAC}, 'an')

# ------------------------------------------------------------------ visitors at the door and by the flag
SPOTS = [(-0.5, -3.4), (1.4, -4.1), (-2.4, -6.6), (4.6, -3.9), (3.8, -13.6)]
K2 = Kit(PL)
K2.people([(x, y, gz(x, y) + 0.1) for x, y in SPOTS], PL.people_scale(1.4), seed=1944)
K2.build({}, 'anP')
R_TURN = Matrix.Rotation(math.radians(-18.0), 4, 'Z')   # the hut's front and its flag a little round to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('antarctica')

# The Venetian works of defence of Bergamo in the high-quality look (hq.py, parts.py, scenery.py): the upper
# town's walls, battered pale stone with their round cordon and parapet, bending across the tile with two
# arrow-headed bastions thrust out at the glacis; in the curtain between them the Porta San Giacomo, its white
# marble front, rusticated, its arch between pilasters, reached by the stone bridge on its arches climbing from
# the glacis. Behind the walls, on the hill they hold up, the upper town's tile roofs, the Campanone and Santa
# Maria Maggiore with the Colleoni Chapel's dome. Trees in clumps on the glacis; the hill comes down inside the
# rim. Drawn closer together than they stand.
# Run: blender -b --factory-startup -P venetian-works-of-defence-bergamo.py -- venetian-works-of-defence-bergamo-1024.png 1024 venetian-works-of-defence-bergamo.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.015
PK = Plan(S)
TH = math.radians(-6.0)
CT, ST = math.cos(TH), math.sin(TH)
OX, OY = 0.0, 0.0
ZP = 14.0                                     # the upper town's ground, metres
GL = 4.0                                      # the glacis at the walls' foot
WALL = [(-70.0, 14.0), (-70.0, -2.0), (-60.0, -24.0), (-46.0, -12.0), (-40.0, -14.0), (0.0, -18.0), (34.0, -16.0),
        (40.0, -20.0), (56.0, -36.0), (68.0, -16.0), (70.0, 0.0), (70.0, 14.0)]
GATE = (17.0, -17.0)
GATE_A = math.atan2(2.0, 34.0)
BRIDGE = 26.0                                 # the bridge's length out from the gate's front
CAMPANONE = (8.0, 16.0)
SMM = (-24.0, 30.0)
MONUMENTS = [(2.0, 14.0, 10.0, 22.0),         # the Campanone
             (-36.0, -12.0, 8.0, 50.0)]       # Santa Maria Maggiore and the Colleoni Chapel


def to_tile(u, v):
    return (OX + (u * CT - v * ST) * S, OY + (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = (x - OX) / S, (y - OY) / S
    return (u * CT + v * ST, -u * ST + v * CT)


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[1] + m and r[2] - m < v < r[3] + m


def seg_d(u, v, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(u - a[0] - t * dx, v - a[1] - t * dy)


POLY = WALL + [(WALL[-1][0], 400.0), (WALL[0][0], 400.0)]      # the walls' line closed far behind, for the side test


def inside(u, v):
    c = False
    for (ax, ay), (bx, by) in zip(POLY, POLY[1:] + POLY[:1]):
        if (ay > v) != (by > v) and u < ax + (v - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def wall_sd(u, v):
    """Signed distance from the walls' line (inside, the town's side, positive) and how far past its ends."""
    best = None
    n = len(WALL)
    for i, (a, b) in enumerate(zip(WALL, WALL[1:])):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        t = ((u - a[0]) * dx + (v - a[1]) * dy) / L2
        tc = max(0.0, min(1.0, t))
        d = math.hypot(u - a[0] - tc * dx, v - a[1] - tc * dy)
        if best is None or d < best[0]:
            past = (-t if (i == 0 and t < 0.0) else (t - 1.0 if (i == n - 2 and t > 1.0) else 0.0)) * math.sqrt(L2)
            best = (d, past)
    d, past = best
    return (d if inside(u, v) else -d), past


def bridge_line(u, v):
    """Distance from the bridge's and the road's line, and how far out along it, from the gate's front."""
    ex, ey = math.sin(GATE_A), -math.cos(GATE_A)
    du, dv = u - GATE[0], v - GATE[1]
    along = du * ex + dv * ey
    return abs(-du * ey + dv * ex), along


def hill(x, y):
    """The glacis rising to the walls, the town's hill held up behind them (its step hidden in the wall, and
    past the walls' ends a bank of grass), all coming down to nothing before the rim."""
    u, v = to_local(x, y)
    sd, past = wall_sd(u, v)
    front = GL * sst(-95.0, -14.0, v)
    w = 1.4 + 4.0 * past                                                   # past the walls' ends a gentle bank
    z = front + (ZP - front) * sst(-w, w, sd)
    return S * z * (1.0 - sst(1.16, 1.42, math.hypot(x, y))) + 0.004 * mnoise.noise(Vector((x * 1.6, y * 1.6, 3.7)))


def on_road(u, v):
    off, along = bridge_line(u, v)
    return BRIDGE - 1.0 < along < 72.0 and off < 2.6 * min(1.0, (72.0 - along) / 18.0)


class Site:
    """The town's cobbles, the walk on the rampart behind the parapet, the road down the glacis."""
    order = 0

    def __init__(self, land):
        self.cobble = land.mat(ashlar('bgCobble', '#aaa398', '#908a7f', '#b4ada2', 0.5, 0.35, S))
        self.gravel = land.mat(material('bgGravel', '#c2b8a4', 0.95, vary='#b3a995', vary_scale=1.0 / (0.8 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        r = math.hypot(x, y)
        if r > RIM_IN:
            return None
        u, v = to_local(x, y)
        sd, past = wall_sd(u, v)
        if past == 0.0 and 1.4 < sd < 7.0:
            return self.gravel
        if sd >= 7.0 and past == 0.0 and r < 1.12 + 0.03 * mnoise.noise(Vector((x * 4.0, y * 4.0, 2.2))):
            return self.cobble
        if on_road(u, v):
            return self.gravel
        return 0                                                         # grass even where steep: never a brown cut face

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 1.0
        sd, past = wall_sd(u, v)
        if sd > -12.0 - m and past < 8.0 and not (sd > 11.0 and math.hypot(x, y) > 1.18):
            return False
        off, along = bridge_line(u, v)
        return not (off < 6.0 + m and along > -2.0)

    def dress(self):
        pass


land = Land(base=hill, grass=('#6f9443', '#86a551'), earth='#7d6a4f')
site = land.add(Site(land))
land.build(rings=340, segs=1080)

# ------------------------------------------------------------------ materials
WSTONE = ashlar('bgWall', '#d5ccb6', '#b8af99', '#ddd4bf', 1.2, 0.5, S)
MARBLE = ashlar('bgMarble', '#efebe2', '#d6d1c6', '#f4f1ea', 1.4, 0.7, S)
TSTONE = ashlar('bgTower', '#c9bfae', '#ada392', '#d2c8b7', 0.8, 0.4, S)
TILE = material('bgTile', '#93604c', 0.75, vary='#84563f', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.2 * S))
TILE2 = material('bgTile2', '#8d6452', 0.75, vary='#7f5a49', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.2 * S))
TILE3 = material('bgTile3', '#87675a', 0.75, vary='#7a5d51', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.2 * S))
LEAD = material('bgLead', '#8b9196', 0.45, vary='#80868b', vary_scale=1.0 / (0.6 * S), metallic=0.3)
PINKM = material('bgPinkMarble', '#e6cabe', 0.5, vary='#f1e7de', vary_scale=1.0 / (0.7 * S))


def render_mat(name, hexa, hexb):
    return cavity(material(name, hexa, 0.85, vary=hexb, vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.25 * S)), 0.02, 0.6)


OCHRE = render_mat('bgOchre', '#dcbc88', '#d1b07c')
CREAM = render_mat('bgCream', '#ece0c2', '#e1d4b5')
APRICOT = render_mat('bgApricot', '#e3c09c', '#d8b590')
YELLOW = render_mat('bgYellow', '#e8d49e', '#ddc891')
WHITE = render_mat('bgWhite', '#efe9dc', '#e5dfd1')
SHADE = material('bgShade', '#2b2724', 0.95)
MATS = {'wall': WSTONE, 'marble': MARBLE, 'stone': TSTONE, 'tile': TILE, 'tile2': TILE2, 'tile3': TILE3, 'lead': LEAD, 'pinkm': PINKM,
        'ochre': OCHRE, 'cream': CREAM, 'apricot': APRICOT, 'yellow': YELLOW, 'white': WHITE, 'shade': SHADE, 'dark': SHADE,
        'trim': TSTONE, 'glass': SHADE}


def lathe_m(name, mat, prof, cx, cy, segs=8, rot=22.5, smooth=False):
    base = PK.p(cx, cy, 0.0)
    m = Matrix.Translation(base) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation(-base)
    lathe(name, mat, [(r * S, z * S) for r, z in prof], base, segs=segs, matrix=m, smooth=smooth)


def roof_y(K, role, wall, x0, x1, y0, y1, h, rise):
    """A gable to -y (ridge along y): its wall's triangle, the roof over it as two slabs."""
    c = (x0 + x1) / 2
    K.prism_y(wall, y0, y1, [(x0, h - 0.1), (x1, h - 0.1), (c, h + rise - 0.1)])
    K.prism_y(role, y0 - 0.5, y1 + 0.5, [(x0 - 0.5, h - 0.75), (c, h + rise - 0.05), (x1 + 0.5, h - 0.75),
                                         (x1 + 0.5, h - 0.4), (c, h + rise + 0.3), (x0 - 0.5, h - 0.4)])


def roof_x(K, role, wall, x0, x1, y0, y1, h, rise):
    """The same with its ridge along x, its gables to the ends."""
    c = (y0 + y1) / 2
    K.prism_x(wall, x0, x1, [(y0, h - 0.1), (y1, h - 0.1), (c, h + rise - 0.1)])
    K.prism_x(role, x0 - 0.5, x1 + 0.5, [(y0 - 0.6, h - 0.75), (c, h + rise - 0.05), (y1 + 0.6, h - 0.75),
                                         (y1 + 0.6, h - 0.4), (c, h + rise + 0.3), (y0 - 0.6, h - 0.4)])


def place(build, u, v, a=0.0, r=0.0, z=None):
    """Builds a piece round its own origin, turns it by a in the scene's frame and sets it at (u, v) on the
    lowest ground under its footprint (radius r metres), or at z."""
    before = set(bpy.data.objects)
    build()
    x, y = to_tile(u, v)
    zz = land.ground(x, y, r * S) if z is None else z
    mw = Matrix.Translation((x, y, zz)) @ Matrix.Rotation(TH + a, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


# ------------------------------------------------------------------ the walls: one battered solid swept along their line
def offset_pts(pts, d):
    """The line offset d metres to its right (outward), mitred at its corners."""
    out = []
    for i in range(len(pts)):
        a = pts[max(i - 1, 0)], pts[max(i, 1)]
        b = pts[min(i, len(pts) - 2)], pts[min(i + 1, len(pts) - 1)]
        da = (a[1][0] - a[0][0], a[1][1] - a[0][1])
        db = (b[1][0] - b[0][0], b[1][1] - b[0][1])
        la, lb = math.hypot(*da), math.hypot(*db)
        na, nb = (da[1] / la, -da[0] / la), (db[1] / lb, -db[0] / lb)
        mx, my = na[0] + nb[0], na[1] + nb[1]
        lm = math.hypot(mx, my)
        mx, my = mx / lm, my / lm
        k = d / (mx * na[0] + my * na[1])
        out.append((pts[i][0] + mx * k, pts[i][1] + my * k))
    return out


def loft(K, role, pts, prof):
    """A solid swept along the line: prof a closed outline of (outward offset, height) pairs in metres."""
    bm = K.bm(role)
    rings = [[bm.verts.new(PK.p(x, y, z)) for x, y in offset_pts(pts, off)] for off, z in prof]
    for j in range(len(prof)):
        r0, r1 = rings[j], rings[(j + 1) % len(prof)]
        for i in range(len(pts) - 1):
            bm.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
    bm.faces.new([r[0] for r in rings])
    bm.faces.new([r[-1] for r in reversed(rings)])


ZB = min(land.z(*to_tile(x, y)) for x, y in offset_pts(WALL, 6.0)) / S - 3.0


def walls():
    K = Kit(PK)
    loft(K, 'wall', WALL, [(4.6, ZB), (1.0, ZP - 1.6), (-4.0, ZP - 1.6), (-4.0, ZB)])            # the battered scarp
    loft(K, 'wall', WALL, [(1.2 + 0.55 * math.cos(math.radians(a)), ZP - 1.45 + 0.55 * math.sin(math.radians(a)))
                           for a in range(-90, 270, 45)])                                     # the round cordon
    loft(K, 'wall', WALL, [(0.8, ZP - 1.7), (0.8, ZP + 0.7), (0.3, ZP + 1.1), (-1.4, ZP + 1.1), (-1.4, ZP - 1.7)])   # the parapet
    K.build(MATS, 'bgWalls')


# ------------------------------------------------------------------ the Porta San Giacomo and its bridge
ZG = ZP - 1.2                                 # the road at the gate


def gate():
    K = Kit(PK)
    ex, ey = math.sin(GATE_A), -math.cos(GATE_A)
    bu, bv = GATE[0] + ex * (BRIDGE + 5.0), GATE[1] + ey * (BRIDGE + 5.0)
    zend = land.z(*to_tile(bu, bv)) / S + 0.3                            # where the bridge lands on the glacis
    zlow = min(land.z(*to_tile(GATE[0] + ex * t, GATE[1] + ey * t)) for t in range(4, 32, 3)) / S - 2.0
    # the gate's block, stone below, the white marble front above
    K.box('wall', -9.0, -5.0, 9.0, 2.0, ZB, ZG - 2.0)
    K.box('marble', -9.0, -5.0, 9.0, 2.0, ZG - 2.0, ZP + 3.2)
    K.opening('shade', 0.0, -5.0, ZG, 4.2, 6.6, 0.0, -1.0, 'round', 0.8)
    for x in (-6.6, -3.6, 3.6, 6.6):                                     # its pilasters
        K.box('marble', x - 0.55, -5.5, x + 0.55, -5.0, ZG - 1.0, ZG + 9.4)
    K.box('marble', -9.4, -5.9, 9.4, 2.0, ZG + 9.4, ZG + 10.4)           # the entablature
    K.box('marble', -5.5, -5.3, 5.5, 2.0, ZG + 10.4, ZG + 12.6)          # the attic, the lion on it
    K.box('marble', -1.2, -5.7, 1.2, -5.3, ZG + 10.8, ZG + 12.2)
    for x in (-8.6, 8.6):
        K.box('marble', x - 0.6, -5.6, x + 0.6, -4.4, ZG + 10.4, ZG + 11.2)
        K.blob('marble', x, -5.0, ZG + 11.7, 0.55)
    # the bridge: its deck falling from the gate to the glacis on three arches, its parapets
    y0, y1 = -5.0, -5.0 - BRIDGE
    K.prism_x('wall', -3.4, 3.4, [(y1, zlow), (y0, zlow), (y0, ZG - 0.6), (y1, zend - 0.6)])
    K.prism_x('wall', -3.6, 3.6, [(y1, zend - 0.6), (y0, ZG - 0.6), (y0, ZG), (y1, zend)])
    for x0 in (-3.6, 3.0):
        K.prism_x('wall', x0, x0 + 0.6, [(y1, zend), (y0, ZG), (y0, ZG + 1.1), (y1, zend + 1.1)])
    for k in range(3):
        y = y0 - BRIDGE * (k + 0.5) / 3.0
        zt = ZG + (zend - ZG) * (k + 0.5) / 3.0
        for nx in (-1.0, 1.0):
            K.opening('shade', 3.4 * nx, y, zlow, 5.2, zt - zlow - 2.4, nx, 0.0, 'round', 0.5)
    K.build(MATS, 'bgGate')


# ------------------------------------------------------------------ the upper town
def campanone():
    """The Campanone: the tall square civic tower, its belfry, its little top."""
    K = Kit(PK)
    K.box('stone', -4.2, -4.2, 4.2, 4.2, -2.0, 44.0)
    for z in (14.0, 30.0):
        K.box('stone', -4.5, -4.5, 4.5, 4.5, z, z + 0.5)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
        K.opening('shade', 4.2 * nx, 4.2 * ny, 45.0, 2.4, 4.4, nx, ny, 'round', 0.5)
        for z in (20.0, 34.0):
            K.opening('shade', 4.2 * nx, 4.2 * ny, z, 0.8, 1.8, nx, ny, 'round', 0.3)
    K.box('stone', -4.2, -4.2, 4.2, 4.2, 44.0, 44.6)
    for px, py in ((-3.6, -3.6), (3.6, -3.6), (-3.6, 3.6), (3.6, 3.6)):
        K.box('stone', px - 0.6, py - 0.6, px + 0.6, py + 0.6, 44.6, 50.0)
    K.box('stone', -4.6, -4.6, 4.6, 4.6, 50.0, 51.0)
    K.box('stone', -2.4, -2.4, 2.4, 2.4, 51.0, 54.0)
    K.hip('tile2', -2.4, -2.4, 2.4, 2.4, 54.0, 2.4, over=0.5)
    K.build(MATS, 'bgCampanone')


def santa_maria():
    """Santa Maria Maggiore, its nave and the lantern over the crossing; before it the Colleoni Chapel, its
    pink and white marble front, its drum and ribbed dome and lantern."""
    K = Kit(PK)
    K.box('stone', -7.0, -2.0, 7.0, 22.0, -2.0, 17.0)
    roof_y(K, 'tile', 'stone', -7.0, 7.0, -2.0, 22.0, 17.0, 5.5)
    K.box('stone', -13.0, 6.0, 13.0, 14.0, -2.0, 15.0)                   # the transepts
    roof_x(K, 'tile2', 'stone', -13.0, 13.0, 6.0, 14.0, 15.0, 4.5)
    lathe_m('bgSMMLantern', TSTONE, [(5.0, 17.0), (5.0, 27.0), (5.4, 27.0), (5.4, 27.6), (0.0, 27.6)], 0.0, 10.0)
    lathe_m('bgSMMRoof', TILE, [(5.6, 27.5), (0.0, 32.5)], 0.0, 10.0)
    for f in range(8):
        a = math.radians(45.0 * f)
        K.opening('shade', 4.62 * math.cos(a), 10.0 + 4.62 * math.sin(a), 22.0, 0.9, 2.6, math.cos(a), math.sin(a), 'round', 0.3)
    for x in (-4.0, 4.0):
        K.opening('shade', -7.0, x + 10.0, 7.0, 1.2, 4.0, -1.0, 0.0, 'round', 0.3)
    # the Colleoni Chapel, its front to the square
    K.box('pinkm', -6.0, -14.0, 6.0, -2.0, -2.0, 13.0)
    K.box('marble', -6.3, -14.3, 6.3, -1.7, 12.6, 13.4)
    K.opening('shade', 0.0, -14.0, 0.0, 2.2, 4.4, 0.0, -1.0, 'round', 0.6)
    for x in (-3.6, 3.6):
        K.opening('shade', x, -14.0, 6.5, 1.6, 2.8, 0.0, -1.0, 'round', 0.3)
    K.box('marble', -6.0, -14.6, 6.0, -14.0, -2.0, 0.6)
    lathe_m('bgColleoniDrum', MARBLE, [(4.8, 13.0), (4.8, 17.5), (5.2, 17.5), (5.2, 18.1), (0.0, 18.1)], 0.0, -8.0)
    for f in range(8):
        a = math.radians(45.0 * f)
        K.opening('shade', 4.43 * math.cos(a), -8.0 + 4.43 * math.sin(a), 14.2, 0.9, 2.2, math.cos(a), math.sin(a), 'round', 0.3)
    lathe_m('bgColleoniDome', LEAD, [(4.8, 18.0), (4.6, 20.2), (3.9, 22.2), (2.6, 23.7), (1.1, 24.5), (0.0, 24.6)], 0.0, -8.0, segs=16, rot=0.0)
    lathe_m('bgColleoniLantern', MARBLE, [(1.1, 24.4), (1.1, 26.6), (1.4, 26.6), (0.0, 28.4)], 0.0, -8.0)
    K.build(MATS, 'bgSMM')


def house(w, d, h, wall, roof, gable, seed):
    def build():
        K = Kit(PK)
        K.box(wall, -w / 2, -d / 2, w / 2, d / 2, -2.5, h)
        K.box(wall, -w / 2 - 0.15, -d / 2 - 0.15, w / 2 + 0.15, d / 2 + 0.15, h - 0.4, h)
        if gable:
            roof_y(K, roof, wall, -w / 2, w / 2, -d / 2, d / 2, h, w * 0.24)
        else:
            K.hip(roof, -w / 2, -d / 2, w / 2, d / 2, h, 0.24 * min(w, d), over=0.5)
        K.box('stone', w * 0.2, -0.5, w * 0.2 + 0.9, 0.5, h, h + 0.3 * min(w, d) + 0.8)
        floors = 2 if h < 8.5 else 3
        for nx, ny, L in ((0.0, -1.0, w), (-1.0, 0.0, d)):
            n = max(2, int(L / 2.8))
            for f in range(floors):
                for c in range(n):
                    t = -L / 2 + L * (c + 0.5) / n
                    x, y = (t, -d / 2) if nx == 0.0 else (-w / 2, t)
                    if f == 0 and c == n // 2 and nx == 0.0:
                        K.opening('shade', x, y, 0.0, 1.3, 2.4, nx, ny, 'round', 0.3)
                    else:
                        K.opening('shade', x, y, 0.9 + 2.9 * f, 0.9, 1.4, nx, ny, 'rect', 0.3)
        K.build(MATS, f'bgHouse{seed}')
    return build


place(walls, 0.0, 0.0, 0.0, z=0.0)
place(gate, *GATE, GATE_A, z=0.0)
place(campanone, *CAMPANONE, 0.0, r=5.0)
place(santa_maria, *SMM, 0.0, r=12.0)

rng = random.Random(3867341)
seed = 0
for j in range(-3, 9):
    for i in range(-9, 10):
        u = i * 9.2 + rng.uniform(-0.6, 0.6) + (4.0 if j % 2 else 0.0)
        v = j * 10.0 + rng.uniform(-0.6, 0.6)
        x, y = to_tile(u, v)
        sd, past = wall_sd(u, v)
        if sd < 11.0 or past > 0.0 or math.hypot(x, y) > 1.08 or any(in_rect(u, v, m, 5.0) for m in MONUMENTS):
            continue
        if bridge_line(u, v)[0] < 6.0 and bridge_line(u, v)[1] < 0.0 and bridge_line(u, v)[1] > -24.0:   # the lane in from the gate
            continue
        seed += 1
        gable = rng.random() < 0.35
        w, d = rng.uniform(7.4, 8.8), rng.uniform(7.6, 8.8)
        wall = rng.choice(('ochre', 'cream', 'apricot', 'yellow', 'white', 'ochre'))
        roof = rng.choice(('tile', 'tile', 'tile2', 'tile3'))
        place(house(w, d, rng.uniform(7.5, 11.0), wall, roof, gable, seed), u, v, rng.uniform(-0.05, 0.05), r=4.5)


# ------------------------------------------------------------------ trees in clumps on the glacis and behind the town, grass, visitors
GROUPS = [225.0, 175.0, 120.0, 55.0, 355.0]   # the trees in five groups round the edge, grass between them


def clumps(x, y):
    a = math.degrees(math.atan2(y, x)) % 360.0
    if not any(abs((a - g + 180.0) % 360.0 - 180.0) < 13.0 for g in GROUPS) or math.hypot(x, y) < 0.95:
        return -1.0
    u, v = to_local(x, y)
    off, along = bridge_line(u, v)
    if off < 9.0 and along > -2.0:
        return -1.0
    return (mnoise.noise(Vector((x * 1.3, y * 1.3, 6.1))) + 0.5) * 7.0


wood(land, clumps, kind='broadleaf', size=0.06, density=3.2, cap=380, seed=61, colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.05, edge=0.0)
grass_drifts(land, None, size=0.026, density=1.8, cap=900, seed=23, colours=('#6a8c3c', '#86a04c', '#5f8236'))
grass_drifts(land, None, size=0.02, density=1.6, cap=600, seed=67, colours=('#7d9a46', '#94a656', '#6f8f3e'))

KP = Kit(PK)
spots = []
ex, ey = math.sin(GATE_A), -math.cos(GATE_A)
for u, v in ((GATE[0] + ex * 34.0, GATE[1] + ey * 34.0), (GATE[0] + ex * 44.0 + 1.0, GATE[1] + ey * 44.0), (-20.0, 2.0), (30.0, -9.0),
             (-50.0, -2.0), (0.0, 8.0), (-24.0, 12.0), (10.0, 4.0)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PK.people_scale(1.5), seed=3867341)
KP.build({'dark': SHADE}, 'bgPeople')

render('venetian-works-of-defence-bergamo')

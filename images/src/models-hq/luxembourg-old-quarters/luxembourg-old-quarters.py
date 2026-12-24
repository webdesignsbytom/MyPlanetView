# The City of Luxembourg's Old Quarters and Fortifications, in the high-quality look (hq.py, parts.py,
# scenery.py): the Gibraltar of the North seen from the Grund. Across the back the sandstone cliff of the
# old town's plateau, its face looking at us, with the Bock jutting out of it towards the front, the
# casemates' dark arched mouths in rows down its rock and the ruins of Count Siegfried's castle on its
# top; along the brink the Corniche's rampart wall, people walking it. On the plateau the upper town:
# terraced houses three and four storeys high in cream, white and pale ochre under steep grey slate,
# along its streets, and the Cathedral of Notre-Dame with its tall west spire and the two slender
# spires of its choir. Below the cliff the Grund: the Alzette meandering through, the long Neumünster
# Abbey on its bank with St John's church and its bulb-capped tower, the Grund's stone bridge, the
# lower town's houses along the river; on the right the Rham's slope with the Wenzel wall and its
# round towers among the trees.
# Run: blender -b --factory-startup -P luxembourg-old-quarters.py -- luxembourg-old-quarters-1024.png 1024 luxembourg-old-quarters.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(963)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a building's own frame (centre, turn, floor) in place."""

    def __init__(self, scale):
        super().__init__(scale)
        self.set()

    def set(self, cx=0.0, cy=0.0, a=0.0, z=0.0):
        self.cx, self.cy, self.c, self.s, self.zoff = cx, cy, math.cos(a), math.sin(a), z

    def xy(self, x, y):
        return ((self.cx + x * self.c - y * self.s) * self.S, (self.cy + x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff) * self.S))

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        q = self.p(x, y, z)
        lst.append((q.x, q.y, q.z, w * self.S, h * self.S, (nx * self.c - ny * self.s, nx * self.s + ny * self.c), shape))


PL = HPlan(0.009)
S = PL.S
K = Kit(PL)
H_CL = 0.27                                   # the cliff's height, tile units


def nz(x, y, f=1.0, s=0.37):
    return mnoise.noise(Vector((x * f, y * f, s)))


# ------------------------------------------------------------------ the land: the plateau's cliff, the Alzette, the Rham
def base(x, y):
    r = math.hypot(x, y)
    rham = 0.1 * sst(0.85, 1.1, x - 0.1 * y + 0.04 * nz(x, y, 3.0)) * sst(1.42, 1.16, r)
    return rham + 0.005 * nz(x * 1.6, y * 1.6, 1.0, 3.7)


class TownGround:
    """The upper town's paving on the plateau's top; trees keep off it."""
    order = 5

    def __init__(self, land):
        self.i = land.mat(material('luPave', '#bdb5a5', 0.9, vary='#b0a898', vary_scale=40.0, bump=0.2, bump_scale=500.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        return self.i if z > 0.2 and nzv > 0.93 and y > -0.45 and x < 0.48 and math.hypot(x, y) < 1.3 else None

    def clear(self, x, y, r):
        return True

    def dress(self):
        pass


CL = [(-0.92, 0.78), (-1.1, 0.42), (-1.05, 0.08), (-0.82, -0.14), (-0.45, -0.2), (-0.12, -0.36), (0.2, -0.22), (0.38, 0.08), (0.46, 0.5), (0.5, 0.95)]
land = Land(base=base)
cliff(land, CL, height=H_CL, seed=11, colours=('#b9a37d', '#c8b38c', '#a9946f', '#c0a983'), talus='#a39377', fade=0.12, back=0.9)
meander_river(land, [(-1.6, -0.9), (-0.7, -0.8), (0.05, -0.86), (0.55, -0.6), (0.72, -0.05), (0.75, 0.55), (0.85, 1.6)],
              width=0.12, seed=5, bar='pebble', reeds=50, riffles=1, colour='#4f7f78')
land.add(TownGround(land))
land.build()

WALLS = ['#efe9dc', '#e9dfc4', '#f3ecd2', '#ddd8cc', '#e8d6c2', '#e3d3a8']
mats = {f'w{k}': material(f'luHouse{k}', c, 0.8, vary=c, vary_scale=40.0, bump=0.2, bump_scale=600.0) for k, c in enumerate(WALLS)}
for k, c in enumerate(('#4e555d', '#555b62', '#474e56')):
    mats[f's{k}'] = material(f'luSlate{k}', c, 0.55, vary='#434950', vary_scale=60.0, bump=0.3, bump_scale=600.0)
M['luSlateM'] = mats['s0']
mats.update({'stone': cavity(material('luStone', '#d8ccb0', 0.85, vary='#cdbfa0', vary_scale=30.0, bump=0.15, bump_scale=300.0), 0.02, 0.5),
             'slate': mats['s1'],
             'trim': material('luTrim', '#f1ece0', 0.75),
             'abbey': material('luAbbey', '#e7dcc3', 0.82, vary='#dccfb3', vary_scale=40.0),
             'rampart': rubble('luRampart', '#bfae8c', '#8a7b60', 0.6, 0.4, S, vary='#ad9c7b'),
             'ruin': rubble('luRuin', '#b8a582', '#857558', 0.6, 0.4, S, vary='#a99674'),
             'wall': rubble('luWall', '#c4b493', '#8c7d62', 0.6, 0.4, S, vary='#b3a383'),
             'bridge': rubble('luBridge', '#b9aa8b', '#857a63', 0.7, 0.45, S, vary='#a89a7c'),
             'door': material('luDoor', '#5a4636', 0.7),
             'glass': material('luGlass', '#3a434b', 0.3),
             'dark': material('luDark', '#2b2724', 0.95),
             'lampGlass': material('luLampGlass', '#f1e8c8', 0.4)})
M['luStoneM'] = mats['stone']
M['luRuinM'] = mats['ruin']
M['luWallM'] = mats['wall']


def gz(X, Y):
    """The ground's height in metres at (X, Y) metres."""
    return land.z(X * S, Y * S) / S


def walker(pts):
    """Along a polyline by distance: at(s) gives the point and the unit direction there."""
    segs, L = [], 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        l = math.hypot(bx - ax, by - ay)
        segs.append((L, l, ax, ay, (bx - ax) / l, (by - ay) / l))
        L += l

    def at(s):
        for L0, l, ax, ay, tx, ty in segs:
            if s <= L0 + l:
                break
        u = s - L0
        return ax + tx * u, ay + ty * u, tx, ty
    return at, L


# ------------------------------------------------------------------ footprints: reserved ground and the houses' rectangles
RECTS = []


def corners(cx, cy, a, w, d):
    c, s_ = math.cos(a), math.sin(a)
    return [(cx + c * u - s_ * v, cy + s_ * u + c * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def apart(P, Q):
    for poly in (P, Q):
        for i in range(4):
            (ax, ay), (bx, by) = poly[i], poly[(i + 1) % 4]
            nx, ny = ay - by, bx - ax
            l = math.hypot(nx, ny)
            p = [(px * nx + py * ny) / l for px, py in P]
            q = [(px * nx + py * ny) / l for px, py in Q]
            if max(p) < min(q) + 0.4 or max(q) < min(p) + 0.4:
                return True
    return False


def free(cs, cx, cy, rad):
    return all(math.hypot(cx - ox, cy - oy) > rad + orad or apart(cs, ocs) for ox, oy, orad, ocs in RECTS)


def reserve(cx, cy, a, w, d):
    RECTS.append((cx, cy, 0.5 * math.hypot(w, d), corners(cx, cy, a, w, d)))


CAT = (-0.5 / S, 0.3 / S)                       # the cathedral's middle
reserve(CAT[0] - 1.0, CAT[1], 0.0, 70.0, 32.0)
RUIN = (-0.08 / S, -0.23 / S)                    # the Bock's castle ruins
reserve(RUIN[0], RUIN[1], 0.35, 34.0, 26.0)
ABBEY_X = -0.37 / S
for k in range(9):                               # the abbey stands as near the river as its bank allows
    ABBEY_Y = (-0.6 + 0.015 * k) / S
    if all(gz(px, py) > -0.6 and land.clear(px * S, py * S, 0.0) for px in (ABBEY_X - 46.0, ABBEY_X - 20.0, ABBEY_X, ABBEY_X + 24.0)
           for py in (ABBEY_Y - 8.0, ABBEY_Y + 7.0)):
        break
reserve(ABBEY_X - 11.0, ABBEY_Y, 0.0, 74.0, 18.0)
BX = -0.05 / S                                   # the Grund's bridge: where the river crosses x = BX
wet = [y for y in [-0.45 - 0.004 * k for k in range(190)] if land.z(BX * S, y) < -0.012]
BRIDGE = None
if wet:
    run = [wet[0]]
    for y in wet[1:]:
        if run[-1] - y > 0.0045:
            break
        run.append(y)
    BRIDGE = (run[-1] / S, run[0] / S)           # its south and north water's edges, metres
    reserve(BX, sum(BRIDGE) / 2, 0.0, 10.0, BRIDGE[1] - BRIDGE[0] + 36.0)
else:
    print('LUX no water found for the bridge')

# ------------------------------------------------------------------ the houses along the streets of the upper town and the Grund
HOUSES = []


def try_house(cx, cy, a, w, d, zone):
    cs = corners(cx, cy, a, w, d)
    if any(PL.r(px, py) > PL.reach - 4.0 for px, py in cs):
        return False
    zs = [gz(px, py) for px, py in cs + [(cx, cy)]]
    if max(zs) - min(zs) > 2.5:
        return False
    if zone == 'up' and min(zs) < 0.6 * H_CL / S:
        return False
    if zone == 'low' and (min(zs) < -0.6 or max(zs) > 6.0):
        return False
    if not all(f.clear(px * S, py * S, 0.0) for px, py in cs for f in land.feats) or not land.clear(cx * S, cy * S, 0.5 * min(w, d) * S):
        return False
    rad = 0.5 * math.hypot(w, d)
    if not free(cs, cx, cy, rad):
        return False
    RECTS.append((cx, cy, rad, cs))
    HOUSES.append((cx, cy, a, w, d, max(zs), min(zs), zone))
    land.occupy(cx * S, cy * S, 0.5 * min(w, d) * S)
    return True


def row(pts_tile, sides, zone):
    at, L = walker([(x / S, y / S) for x, y in pts_tile])
    for side in sides:
        s = rng.uniform(0.0, 3.0)
        while s < L - 6.0:
            w, d = rng.uniform(7.5, 12.0), rng.uniform(10.0, 14.0)
            x, y, tx, ty = at(min(L, s + w / 2))
            nx, ny = -ty * side, tx * side
            try_house(x + nx * (3.6 + d / 2), y + ny * (3.6 + d / 2), math.atan2(ty, tx) + (0.0 if side > 0 else math.pi), w, d, zone)
            s += w + (0.0 if rng.random() < 0.7 else rng.uniform(0.8, 3.0))


row([(-0.93, 0.06), (-0.78, -0.07), (-0.45, -0.13), (-0.3, -0.17)], (1,), 'up')            # behind the Corniche
for pts in ([(-0.98, 0.2), (-0.7, 0.16), (-0.3, 0.12), (0.05, 0.02), (0.22, -0.02)],
            [(-0.95, 0.5), (-0.7, 0.46), (-0.25, 0.44), (0.15, 0.38), (0.3, 0.45)],
            [(-0.84, 0.0), (-0.86, 0.32), (-0.82, 0.68)],
            [(-0.08, 0.0), (-0.12, 0.3), (-0.05, 0.7)],
            [(0.25, 0.0), (0.28, 0.3), (0.3, 0.7)],
            [(-0.85, 0.74), (-0.5, 0.72), (0.0, 0.8)]):
    row(pts, (1, -1), 'up')
for pts in ([(-1.12, -0.58), (-0.78, -0.6)],
            [(0.0, -0.52), (0.3, -0.45), (0.5, -0.25)],
            [(-1.05, -1.0), (-0.6, -1.02), (-0.15, -1.06), (0.25, -0.98), (0.6, -0.82), (0.9, -0.55)],
            [(-0.75, -1.25), (-0.3, -1.3), (0.15, -1.3), (0.5, -1.2)]):
    row(pts, (1, -1), 'low')
print('LUX houses', len(HOUSES), 'upper', sum(1 for h in HOUSES if h[7] == 'up'))

for k, (cx, cy, a, w, d, zt, zb, zone) in enumerate(HOUSES):
    wall = f'w{rng.randrange(len(WALLS))}'
    PL.set(cx, cy, a, zt + 0.1)
    h = rng.choice((9.8, 11.5, 13.2)) if zone == 'up' else rng.choice((8.0, 9.8, 11.5))
    K.house(-w / 2, -d / 2, w / 2, d / 2, h, wall, roof=f's{rng.randrange(3)}', trim='trim', front=(0.0, -1.0),
            roof_kind='hip' if rng.random() < 0.3 else 'gable', door='door', glass='glass')
    if zt - zb > 0.3:
        K.box(wall, -w / 2, -d / 2, w / 2, d / 2, zb - zt - 0.6, 0.0)
PL.set()


# ------------------------------------------------------------------ the Corniche's rampart along the brink, the casemates in the Bock's face
def brink(px, py, nx, ny):
    """The plateau's edge near (px, py): marching out along (nx, ny) till the ground starts to drop."""
    z0 = land.z(px - nx * 0.1, py - ny * 0.1)
    t = -0.1
    while t < 0.2:
        if land.z(px + nx * t, py + ny * t) < 0.92 * z0:
            return px + nx * (t - 0.006), py + ny * (t - 0.006), z0
        t += 0.003
    return None


at, L = walker(CL[2:7])
EDGE = []
s = 0.04
while s < L - 0.05:
    x, y, tx, ty = at(s)
    b = brink(x, y, ty, -tx)
    if b and b[2] > 0.6 * H_CL:
        EDGE.append((b, (ty, -tx)))
    s += 0.018
for (pa, na), (pb, nb) in zip(EDGE, EDGE[1:]):
    (ax, ay, za), (bx_, by_, zb_) = pa, pb
    za, zb_ = land.z(ax, ay) / S, land.z(bx_, by_) / S
    l = math.hypot(bx_ - ax, by_ - ay) / S
    if l > 4.0:
        continue
    K.turned_box('rampart', (ax + bx_) / 2 / S, (ay + by_) / 2 / S, l + 0.4, 0.9, min(za, zb_) - 1.5, max(za, zb_) + 1.2,
                 math.atan2(by_ - ay, bx_ - ax))
at, L = walker(CL[4:7])
s = 0.03
while s < L - 0.03:
    x, y, tx, ty = at(s)
    nx, ny = ty, -tx
    b = brink(x, y, nx, ny)
    if b:
        for frac in (0.36, 0.63):
            zt = frac * b[2]
            t = 0.0
            while t < 0.18 and land.z(b[0] + nx * t, b[1] + ny * t) > zt:
                t += 0.002
            if t < 0.15:
                K.opening('dark', (b[0] + nx * t) / S, (b[1] + ny * t) / S, zt / S - 1.6, 2.2, 3.2, nx, ny, 'round', 1.8)
    s += 0.034

# ------------------------------------------------------------------ the castle ruins on the Bock
zr = gz(*RUIN)
PL.set(RUIN[0], RUIN[1], 0.35, zr)
for (x0, y0, x1, y1, h) in ((-12.0, -8.0, -2.0, -6.6, 4.5), (1.5, -8.0, 12.0, -6.6, 2.4), (10.6, -6.6, 12.0, 2.0, 5.8),
                            (10.6, 4.5, 12.0, 8.0, 3.0), (-12.0, 6.6, 4.0, 8.0, 3.6), (-12.0, -6.6, -10.6, 6.6, 6.5), (-2.0, -6.6, -0.6, 2.5, 2.2)):
    K.box('ruin', x0, y0, x1, y1, -1.5, h)
cylinder('luRuinTower', M['luRuinM'], 3.2 * S, 8.5 * S, PL.p(-12.0, -8.0, -1.5), segs=16)
PL.set()

# ------------------------------------------------------------------ the Cathedral of Notre-Dame
zc = max(gz(CAT[0] + u, CAT[1] + v) for u in (-32.0, 0.0, 30.0) for v in (-13.0, 0.0, 13.0))
zb = min(gz(CAT[0] + u, CAT[1] + v) for u in (-32.0, 0.0, 30.0) for v in (-13.0, 0.0, 13.0))
PL.set(CAT[0], CAT[1], 0.0, zc)
low = zb - zc - 1.0
aisle = [(-22.0, -12.0), (22.0, -12.0), (22.0, 12.0), (-22.0, 12.0)]
K.box('stone', -22.0, -12.0, 22.0, 12.0, low, 9.0)
K.box('stone', -22.0, -8.5, 22.0, 8.5, 8.0, 16.0)
K.plinth('trim', aisle, 0.9, 0.25)
K.cornice('trim', aisle, 9.0, 0.4, 0.5)
K.prism_x('slate', -22.4, 22.4, [(-9.2, 15.8), (9.2, 15.8), (0.0, 23.5)])
K.prism_x('slate', -22.2, 22.2, [(-12.6, 8.8), (-8.5, 8.8), (-8.5, 12.4)])
K.prism_x('slate', -22.2, 22.2, [(8.5, 8.8), (12.6, 8.8), (8.5, 12.4)])
for k in range(6):
    x = -18.5 + k * 7.4
    for yy, ny in ((-12.0, -1.0), (12.0, 1.0)):
        K.gothic_window(x, yy, 2.2, 2.0, 5.2, 0.0, ny, lights=2, frame='trim', glass='glass')
        if k < 5:
            K.buttress(x + 3.7, yy, 0.0, ny, 0.9, 1.0, 8.0, steps=2, role='stone')
    for yy, ny in ((-8.5, -1.0), (8.5, 1.0)):
        K.window(x, yy, 12.9, 1.4, 2.4, 0.0, ny, frame='trim', glass='glass', depth=0.2)
K.apse(22.0, 0.0, 8.5, 15.0, 6.5, 0.0, wall='stone', roof='slate', trim='trim', recess='dark', sides=5, windows=(-36, 0, 36))
tower = [(-31.0, -4.5), (-22.0, -4.5), (-22.0, 4.5), (-31.0, 4.5)]
K.box('stone', -31.0, -4.5, -22.0, 4.5, low, 30.0)
K.plinth('trim', tower, 1.0, 0.3)
for z in (9.0, 20.0):
    K.string_course('trim', tower, z, 0.3, 0.4)
K.cornice('trim', tower, 30.0, 0.5, 0.6)
K.portal(-31.0, 0.0, 0.0, 3.2, 6.5, -1.0, 0.0, orders=3, shape='pointed', frame='trim', inner='dark', door='door')
K.portal(-26.5, -4.5, 0.0, 2.6, 5.0, 0.0, -1.0, orders=2, shape='pointed', frame='trim', inner='dark', door='door')
for fx, fy, nx, ny in ((-31.0, 0.0, -1.0, 0.0), (-26.5, -4.5, 0.0, -1.0), (-22.0, 0.0, 1.0, 0.0), (-26.5, 4.5, 0.0, 1.0)):
    K.gothic_window(fx, fy, 22.5, 1.6, 5.0, nx, ny, lights=2, frame='trim', glass='dark')
for sx in (-31.0, -22.0):
    for sy in (-4.5, 4.5):
        K.pinnacle(sx, sy, 30.0, 3.0, 0.7, shaft='stone', top='trim')
cylinder('luBelfry', M['luStoneM'], 3.6 * S, 7.0 * S, PL.p(-26.5, 0.0, 30.0), segs=8)
K.spire(-26.5, 0.0, 37.0, 3.7, 21.0, M['luSlateM'], sides=8, finial='cross', finial_mat=M['gold'], name='luSpireMain')
for sy in (-1.0, 1.0):
    y0, y1 = sorted((sy * 8.0, sy * 13.5))
    K.box('stone', 18.5, y0, 24.0, y1, low, 25.0)
    K.cornice('trim', [(18.5, y0), (24.0, y0), (24.0, y1), (18.5, y1)], 25.0, 0.4, 0.5)
    K.spire(21.25, (y0 + y1) / 2, 25.0, 2.9, 15.0, M['luSlateM'], sides=8, finial='ball', finial_mat=M['gold'], name=f'luSpireE{sy:.0f}')
PL.set()

# ------------------------------------------------------------------ Neumünster Abbey and St John's in the Grund
za = max(gz(ABBEY_X + u, ABBEY_Y + v) for u in (-44.0, -22.0, 0.0, 22.0) for v in (-6.5, 6.5))
zb = min(gz(ABBEY_X + u, ABBEY_Y + v) for u in (-44.0, -22.0, 0.0, 22.0) for v in (-6.5, 6.5))
PL.set(ABBEY_X, ABBEY_Y, 0.0, za + 0.1)
K.house(-22.0, -6.5, 22.0, 6.5, 12.5, 'abbey', roof='s0', trim='trim', front=(0.0, -1.0), roof_kind='hip', door='door', glass='glass')
K.box('abbey', -22.0, -6.5, 22.0, 6.5, zb - za - 1.0, 0.0)
K.box('abbey', -40.0, -5.0, -26.0, 5.0, zb - za - 1.0, 10.0)
K.cornice('trim', [(-40.0, -5.0), (-26.0, -5.0), (-26.0, 5.0), (-40.0, 5.0)], 10.0, 0.3, 0.4)
K.prism_x('slate', -40.3, -25.7, [(-5.6, 9.8), (5.6, 9.8), (0.0, 15.0)])
K.box('abbey', -26.0, -2.5, -22.0, 2.5, 0.0, 9.0)
for x in (-37.0, -33.0, -29.0):
    K.window(x, -5.0, 3.5, 1.4, 3.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', depth=0.25)
K.box('abbey', -44.5, -2.4, -40.0, 2.4, zb - za - 1.0, 20.0)
K.cornice('trim', [(-44.5, -2.4), (-40.0, -2.4), (-40.0, 2.4), (-44.5, 2.4)], 20.0, 0.3, 0.4)
K.portal(-42.25, -2.4, 0.0, 1.8, 3.4, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='dark', door='door')
for fx, fy, nx, ny in ((-42.25, -2.4, 0.0, -1.0), (-44.5, 0.0, -1.0, 0.0)):
    K.window(fx, fy, 15.5, 1.0, 2.2, nx, ny, shape='round', frame='trim', glass='dark', sill=False, depth=0.25)
lathe('luBulb', M['luSlateM'], [(2.3 * S, 0.0), (2.75 * S, 1.0 * S), (2.5 * S, 2.3 * S), (1.4 * S, 3.4 * S), (0.5 * S, 3.9 * S),
                                (0.7 * S, 4.5 * S), (0.7 * S, 5.5 * S), (0.2 * S, 6.3 * S), (0.0, 7.6 * S)], PL.p(-42.25, 0.0, 20.0), segs=20)
PL.set()

# ------------------------------------------------------------------ the Grund's stone bridge
if BRIDGE:
    ya, yb = BRIDGE
    wid = yb - ya
    n = max(2, round(wid / 9.0))
    pw = 1.6
    sp = (wid + 2.0 - (n - 1) * pw) / n
    spring = -3.2
    deck = max(gz(BX, ya - 4.0), gz(BX, yb + 4.0)) + 2.6
    out = [(ya - 1.0 - 12.0, deck - 3.2), (ya - 1.0, deck), (yb + 1.0, deck), (yb + 1.0 + 12.0, deck - 3.2), (yb + 13.0, -4.5)]
    yr = yb + 1.0
    for i in range(n):
        yl = yr - sp
        ym = (yr + yl) / 2
        out += [(yr, -4.5), (yr, spring)]
        out += [(ym + sp / 2 * math.cos(math.pi * j / 14), spring + sp / 2 * math.sin(math.pi * j / 14)) for j in range(1, 14)]
        out += [(yl, spring), (yl, -4.5)]
        yr = yl - pw
    out.append((ya - 13.0, -4.5))
    K.prism_x('bridge', BX - 3.5, BX + 3.5, out)
    for sx in (-3.5, 3.0):
        K.box('bridge', BX + sx, ya - 1.0, BX + sx + 0.5, yb + 1.0, deck, deck + 1.1)

# ------------------------------------------------------------------ the Wenzel wall and its towers on the Rham
WW = [(0.9, -0.62), (0.95, -0.32), (0.99, -0.02), (1.01, 0.28), (0.99, 0.56)]
for (ax, ay), (bx_, by_) in zip(WW, WW[1:]):
    ax, ay, bx_, by_ = ax / S, ay / S, bx_ / S, by_ / S
    n = 6
    for k in range(n):
        x0, y0 = ax + (bx_ - ax) * k / n, ay + (by_ - ay) * k / n
        x1, y1 = ax + (bx_ - ax) * (k + 1) / n, ay + (by_ - ay) * (k + 1) / n
        z0, z1 = gz(x0, y0), gz(x1, y1)
        K.turned_box('wall', (x0 + x1) / 2, (y0 + y1) / 2, math.hypot(x1 - x0, y1 - y0) + 0.3, 2.4, min(z0, z1) - 1.0,
                     (z0 + z1) / 2 + 6.5, math.atan2(y1 - y0, x1 - x0))
for k, (x, y) in enumerate(WW):
    X, Y = x / S, y / S
    z = gz(X, Y)
    cylinder(f'luWTower{k}', M['luWallM'], 3.0 * S, 13.0 * S, PL.p(X, Y, z - 1.0), segs=20)
    lathe(f'luWRoof{k}', M['luSlateM'], [(3.5 * S, 0.0), (3.0 * S, 0.7 * S), (1.7 * S, 3.0 * S), (0.6 * S, 5.4 * S), (0.0, 7.0 * S)],
          PL.p(X, Y, z + 12.0), segs=20)

# ------------------------------------------------------------------ trees in groups, people
HC = {}
for cx, cy, a, w, d, zt, zb_, zone in HOUSES:
    HC.setdefault((int(cx * S / 0.1), int(cy * S / 0.1)), []).append((cx * S, cy * S, 0.5 * math.hypot(w, d) * S))


def keep_clear(x, y, r):
    if any(math.hypot(x - wx, y - wy) < 0.05 + r for wx, wy in WW):
        return True
    if any(not apart(corners(x / S, y / S, 0.0, 2 * r / S, 2 * r / S), ocs) for ox, oy, orad, ocs in RECTS
           if math.hypot(x / S - ox, y / S - oy) < orad + r / S + 2.0):
        return True
    i, j = int(x / 0.1), int(y / 0.1)
    return any(math.hypot(x - hx, y - hy) < hr + r for di in (-1, 0, 1) for dj in (-1, 0, 1) for hx, hy, hr in HC.get((i + di, j + dj), ()))


wood(land, lambda x, y: min((x - 0.84) / 0.08, (1.42 - math.hypot(x, y)) / 0.1), kind='broadleaf', size=0.045, cap=120, seed=3, avoid=keep_clear)
wood(land, lambda x, y: min((y - 0.66) / 0.1, (1.4 - math.hypot(x, y)) / 0.1), kind='broadleaf', size=0.045, cap=130, seed=4, avoid=keep_clear)
for k, area in enumerate(((-1.08, -0.42, 0.18), (0.42, -0.35, 0.11), (0.58, 0.35, 0.12), (-0.85, -1.08, 0.15), (0.45, -1.12, 0.13),
                          (0.95, -0.85, 0.15), (0.95, 0.78, 0.18), (-1.28, 0.3, 0.16), (-1.3, -0.1, 0.12))):
    wood(land, area, kind='broadleaf', size=0.04, cap=60, seed=20 + k, avoid=keep_clear)

SC = PL.people_scale(exaggerate=1.5)
spots = []
for k in range(0, len(EDGE), 3):
    (bx_, by_, _), (nx, ny) = EDGE[k]
    x, y = bx_ - nx * 0.03, by_ - ny * 0.03
    spots.append((x / S, y / S, land.z(x, y) / S))
for k in range(5):
    spots.append((RUIN[0] + rng.uniform(-6.0, 6.0), RUIN[1] + rng.uniform(-4.0, 4.0), zr))
if BRIDGE:
    for k in range(4):
        spots.append((BX + rng.uniform(-2.0, 2.0), rng.uniform(BRIDGE[0], BRIDGE[1]), deck))
at, L = walker([(x / S, y / S) for x, y in [(-1.05, -1.0), (-0.6, -1.02), (-0.15, -1.06), (0.25, -0.98), (0.6, -0.82)]])
for k in range(8):
    x, y, tx, ty = at(rng.uniform(0.0, L))
    if land.clear(x * S, y * S, 0.0):
        spots.append((x, y, gz(x, y)))
K.people(spots, SC, seed=17)

K.build(mats)
render('luxembourg-old-quarters')

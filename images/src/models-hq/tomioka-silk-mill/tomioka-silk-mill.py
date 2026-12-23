# Tomioka Silk Mill, Japan, in the high-quality look (hq.py, parts.py, scenery.py): the model silk mill
# of 1872, built by a French engineer in timber frames filled with red brick under Japanese tiled roofs.
# In front the long East Cocoon Warehouse, two storeys, its white timber posts and beams ruling the brick
# into bays, a window in each, the arched gateway in the middle with its keystone, the tiled gable roof;
# behind it the West Cocoon Warehouse and the end of the Silk-Reeling Mill with the raised vent along its
# roof; the forecourt, the low wall and gate, and across the street the old town's houses, dark timber
# and white plaster under grey tiles; trees round about.
# Run: blender -b --factory-startup -P tomioka-silk-mill.py -- tomioka-silk-mill-1024.png 1024 tomioka-silk-mill.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1872)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a frame (centre, turn, floor) in place."""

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


PL = HPlan(0.026)
S = PL.S
K = Kit(PL)


def nz(x, y, f=1.0, s=0.43):
    return mnoise.noise(Vector((x * f, y * f, s)))


TA = -math.pi / 4                                         # the frame whose x runs across the picture, -y toward the camera
BA = TA + math.radians(18.0)                              # the mill's: the warehouse's front toward the camera, its left end turned forward
CB, SB = math.cos(BA), math.sin(BA)
OV = -0.1                                                 # the warehouse's centre, brought a little forward (tile units)
CXm, CYm = -OV * math.sin(TA) / S, OV * math.cos(TA) / S


def T(x, y):
    """The mill's frame (metres) to tile units."""
    return (CXm + x * CB - y * SB) * S, (CYm + x * SB + y * CB) * S


def F(x, y):
    """Tile units to the mill's frame (metres)."""
    X, Y = x / S - CXm, y / S - CYm
    return X * CB + Y * SB, -X * SB + Y * CB


def inside(pts, lim=1.38):
    return all(math.hypot(*T(x, y)) < lim for x, y in pts)


EL, ED = 92.0, 13.0                                       # the East Cocoon Warehouse
YF = -ED / 2                                              # its front
YW = -15.0                                                # the forecourt's wall and gate
YS = -21.5                                                # the street before them
FOOT = []                                                 # (x0, y0, x1, y1) in the frame, kept clear


def in_foot(x, y, m):
    for x0, y0, x1, y1 in FOOT:
        if x0 - m < x < x1 + m and y0 - m < y < y1 + m:
            return True
    return False


class Ground:
    """The forecourt's gravel, the street and the lane toward the camera (fading before the rim)."""
    order = 0

    def __init__(self, land):
        self.i_gravel = land.mat(material('tmGravel', '#cdc2a6', 0.95, vary='#c4b99c', vary_scale=60.0, bump=0.3, bump_scale=600.0))
        self.i_road = land.mat(material('tmRoad', '#8a8780', 0.95, vary='#827f78', vary_scale=40.0, bump=0.2, bump_scale=400.0))

    def shape(self, x, y, z):
        return z

    def kind(self, x, y):
        if math.hypot(x, y) > 1.34 + 0.05 * nz(x, y, 9.0):
            return None
        fx, fy = F(x, y)
        if YW + 0.6 < fy < YF + 0.5 and abs(fx) < EL / 2 + 6.0:
            return 'gravel'
        if abs(fy - YS) < 3.6 or (abs(fx) < 3.0 and fy < YS):
            return 'road'
        return None

    def pick(self, z, nzv, x, y):
        k = self.kind(x, y)
        return self.i_gravel if k == 'gravel' else (self.i_road if k == 'road' else None)

    def clear(self, x, y, r):
        fx, fy = F(x, y)
        return self.kind(x, y) is None and not in_foot(fx, fy, r / S)

    def dress(self):
        pass


MATS = {'brick': material('tmBrick', '#a3563c', 0.85, vary='#96503a', vary_scale=80.0, bump=0.35, bump_scale=900.0),
        'timber': material('tmTimber', '#ddd6c6', 0.8, vary='#d3ccbb', vary_scale=40.0),
        'glass': material('tmGlass', '#3e4a52', 0.25),
        'dark': material('tmDark', '#2a2724', 0.9),
        'roof': material('tmRoof', '#4d5157', 0.7, vary='#45494f', vary_scale=60.0, bump=0.5, bump_scale=700.0),
        'ridge': material('tmRidge', '#3b3f44', 0.6),
        'stone': material('tmStone', '#cfc8b8', 0.9),
        'archStone': material('tmArchStone', '#ebe5d6', 0.85),
        'plaster': material('tmPlaster', '#e8e2d4', 0.9),
        'wood': material('tmWood', '#5b4535', 0.85, vary='#523e30', vary_scale=50.0),
        'door': material('tmDoor', '#3a2e25', 0.85)}

land = Land(base=lambda x, y: 0.0010 * nz(x, y, 1.3) + 0.0005 * nz(x, y, 6.0), grass=('#7d9c48', '#87a550'), earth='#7d9c48', cut='#7d9c48')
GROUND = Ground(land)
land.add(GROUND)
ZC = land.z(CXm * S, CYm * S) / S
PL.set(CXm, CYm, BA, ZC)


# ------------------------------------------------------------------ the brick-and-timber warehouses and mill
def gable_roof_x(x0, x1, y0, y1, h, rise, over=0.9, t=0.4):
    """A tiled gable roof running along x, its eaves `over` out, a ridge on top; the brick gables under it."""
    yc, hw = (y0 + y1) / 2, (y1 - y0) / 2
    K.prism_x('brick', x0, x1, [(yc - hw, h - 0.05), (yc + hw, h - 0.05), (yc, h + rise - 0.25)])
    e = hw + over
    drop = rise * over / hw
    K.prism_x('roof', x0 - over, x1 + over, [(yc - e, h - drop), (yc, h + rise), (yc + e, h - drop), (yc + e, h - drop + t), (yc, h + rise + t), (yc - e, h - drop + t)])
    K.box('ridge', x0 - over, yc - 0.35, x1 + over, yc + 0.35, h + rise + t - 0.1, h + rise + t + 0.35)


def gable_roof_y(y0, y1, x0, x1, h, rise, over=0.9, t=0.4):
    xc, hw = (x0 + x1) / 2, (x1 - x0) / 2
    K.prism_y('brick', y0, y1, [(xc - hw, h - 0.05), (xc + hw, h - 0.05), (xc, h + rise - 0.25)])
    e = hw + over
    drop = rise * over / hw
    K.prism_y('roof', y0 - over, y1 + over, [(xc - e, h - drop), (xc, h + rise), (xc + e, h - drop), (xc + e, h - drop + t), (xc, h + rise + t), (xc - e, h - drop + t)])
    K.box('ridge', xc - 0.35, y0 - over, xc + 0.35, y1 + over, h + rise + t - 0.1, h + rise + t + 0.35)


def frame_face(x0, y0, x1, y1, nx, ny, floors, h, arch=None):
    """The timber frame on a wall from (x0, y0) to (x1, y1), facing (nx, ny): posts every bay, a beam at
    the sill, each floor and the eaves, a window in each bay of each floor (but where the arch is)."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    n = max(1, round(L / 3.85))
    fh = h / floors
    AW, AT = 3.45, 6.0                                     # the arch's half width with its stone ring, and its top
    for k in range(n + 1):
        px, py = x0 + ux * L * k / n + nx * 0.06, y0 + uy * L * k / n + ny * 0.06
        z0 = AT if arch is not None and abs(L * k / n - arch) < AW else -0.1
        K.box('timber', px - 0.16, py - 0.16, px + 0.16, py + 0.16, z0, h)
    for zb in [0.45] + [fh * f for f in range(1, floors)] + [h - 0.35]:
        runs = [(0.0, L)] if arch is None or zb > AT else [(0.0, arch - AW), (arch + AW, L)]
        for a, b in runs:
            ax, ay = x0 + ux * a + nx * 0.06, y0 + uy * a + ny * 0.06
            bx, by = x0 + ux * b + nx * 0.06, y0 + uy * b + ny * 0.06
            K.box('timber', min(ax, bx) - 0.16, min(ay, by) - 0.16, max(ax, bx) + 0.16, max(ay, by) + 0.16, zb, zb + 0.3)
    for k in range(n):
        t = (k + 0.5) / n
        px, py = x0 + ux * L * t, y0 + uy * L * t
        for f in range(floors):
            if arch is not None and f == 0 and abs(L * t - arch) < AW + 0.3:
                continue
            K.window(px, py, f * fh + 1.25, 1.3, min(1.9, fh - 2.0), nx, ny, frame='timber', glass='glass', sill=False, bars=True, depth=0.25)


# the East Cocoon Warehouse
EH, ER = 9.8, 5.0
K.box('brick', -EL / 2, YF, EL / 2, -YF, -0.3, EH)
frame_face(-EL / 2, YF, EL / 2, YF, 0.0, -1.0, 2, EH, arch=EL / 2)
frame_face(-EL / 2, -YF, -EL / 2, YF, -1.0, 0.0, 2, EH)
gable_roof_x(-EL / 2, EL / 2, YF, -YF, EH, ER)
SPR, RI, RO = 2.5, 2.55, 3.3                              # the arch: its springing, the ring's inner and outer radii
ring = [(-RO, 0.0)] + [(-RO * math.cos(math.pi * k / 16), SPR + RO * math.sin(math.pi * k / 16)) for k in range(17)] + [(RO, 0.0), (RI, 0.0)] \
    + [(RI * math.cos(math.pi * k / 16), SPR + RI * math.sin(math.pi * k / 16)) for k in range(17)] + [(-RI, 0.0)]
K.relief('archStone', 0.0, YF, 0.0, -1.0, -0.1, 0.3, ring)                         # the light stone ring round the gateway
K.opening('dark', 0.0, YF, 0.0, 5.0, 5.0, 0.0, -1.0, 'round', 0.4)                 # the arched gateway through the warehouse
K.relief('archStone', 0.0, YF, 0.0, -1.0, -0.1, 0.42, [(-0.5, SPR + RI - 0.15), (0.5, SPR + RI - 0.15), (0.65, SPR + RO + 0.35), (-0.65, SPR + RO + 0.35)])   # its keystone
K.opening('dark', -EL / 2, 0.0, EH + 1.0, 1.0, 1.4, -1.0, 0.0, 'rect', 0.25)    # a vent in the gable
FOOT.append((-EL / 2 - 1.5, YF - 1.5, EL / 2 + 1.5, -YF + 1.5))

# the West Cocoon Warehouse, behind
WX0, WX1, WY0, WY1 = -35.0, 27.0, 28.0, 40.0
K.box('brick', WX0, WY0, WX1, WY1, -0.3, EH)
frame_face(WX0, WY0, WX1, WY0, 0.0, -1.0, 2, EH)
frame_face(WX0, WY1, WX0, WY0, -1.0, 0.0, 2, EH)
gable_roof_x(WX0, WX1, WY0, WY1, EH, ER)
FOOT.append((WX0 - 1.5, WY0 - 1.5, WX1 + 1.5, WY1 + 1.5))

# the Silk-Reeling Mill's end, one tall storey under a roof with a raised vent along its ridge
MX0, MX1, MY0, MY1 = 32.0, 44.0, 9.0, 35.0
MH = 6.2
K.box('brick', MX0, MY0, MX1, MY1, -0.3, MH)
frame_face(MX0, MY1, MX0, MY0, -1.0, 0.0, 1, MH)
gable_roof_y(MY0, MY1, MX0, MX1, MH, 3.6)
xc = (MX0 + MX1) / 2
VB, VT = MH + 2.4, MH + 5.6                               # the raised vent along the ridge: tall, glazed both sides
K.box('timber', xc - 2.0, MY0 + 1.0, xc + 2.0, MY1 - 1.0, VB, VT)
K.box('glass', xc - 2.03, MY0 + 1.3, xc + 2.03, MY1 - 1.3, VB + 0.3, VT - 0.35)
nm = int((MY1 - MY0 - 2.6) / 1.4)
for k in range(nm + 1):
    yy = MY0 + 1.3 + (MY1 - MY0 - 2.6) * k / nm
    K.box('timber', xc - 2.07, yy - 0.12, xc + 2.07, yy + 0.12, VB + 0.3, VT - 0.35)
gable_roof_y(MY0 + 0.6, MY1 - 0.6, xc - 2.0, xc + 2.0, VT, 1.3, over=0.6, t=0.25)
FOOT.append((MX0 - 1.5, MY0 - 1.5, MX1 + 1.5, MY1 + 1.5))
print('TOMIOKA reach', round(max(math.hypot(*T(x, y)) for x, y in ((-EL / 2 - 1, YF - 1), (-EL / 2 - 1, -YF + 1), (EL / 2 + 1, -YF + 1), (WX0 - 1, WY1 + 1), (MX1 + 1, MY1 + 1))), 3))

# ------------------------------------------------------------------ the forecourt's wall and gate
for x0, x1 in ((-EL / 2 - 4.0, -3.2), (3.2, EL / 2 + 4.0)):
    segs = max(1, int((x1 - x0) / 4.0))
    for k in range(segs):
        a, b = x0 + (x1 - x0) * k / segs, x0 + (x1 - x0) * (k + 1) / segs
        if inside(((a, YW), (b, YW))):
            K.box('plaster', a, YW - 0.25, b, YW + 0.25, -0.2, 1.6)
            K.box('roof', a, YW - 0.45, b, YW + 0.45, 1.6, 1.9)
for sx in (-1.0, 1.0):
    K.box('stone', sx * 3.2 - 0.5, YW - 0.5, sx * 3.2 + 0.5, YW + 0.5, -0.2, 3.0)
    K.box('stone', sx * 3.2 - 0.65, YW - 0.65, sx * 3.2 + 0.65, YW + 0.65, 3.0, 3.3)
FOOT.append((-EL / 2 - 4.5, YW - 1.0, EL / 2 + 4.5, YW + 1.0))


# ------------------------------------------------------------------ the old town across the street
def box_pts(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def machiya(x0, x1, y0, y1, h, seed):
    r = random.Random(seed)
    if not inside(((x0, y0), (x1, y0), (x0, y1), (x1, y1)), 1.36):
        return
    K.box('wood', x0, y0, x1, y1, -0.2, h)
    K.band('plaster', box_pts(x0, y0, x1, y1), h - 1.9, h - 0.5, 0.06)                # the plastered upper storey under the eaves
    for k in range(max(1, int((x1 - x0) / 3.0))):
        px = x0 + (x1 - x0) * (k + 0.5) / max(1, int((x1 - x0) / 3.0))
        K.opening('dark', px, y0, h - 1.55, 0.9, 0.7, 0.0, -1.0, 'rect', 0.18)
    for k in range(max(1, int((x1 - x0) / 2.2))):
        px = x0 + (x1 - x0) * (k + 0.5) / max(1, int((x1 - x0) / 2.2))
        K.opening('door', px, y1 + 0.05, 0.0, 1.6, 2.2, 0.0, 1.0, 'rect', 0.2)
        K.opening('dark', px, y1 + 0.05, 3.6, 1.4, 1.0, 0.0, 1.0, 'rect', 0.2)
    K.box('roof', x0 - 0.2, y1, x1 + 0.2, y1 + 1.0, 2.9, 3.15)                         # the little eave over the shop front
    gable_roof_x(x0, x1, y0, y1, h, 2.4 + r.uniform(-0.3, 0.3), over=0.7, t=0.3)
    FOOT.append((x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0))


xs = [(-38.0, -29.0), (-28.0, -18.5), (-17.5, -8.0), (8.0, 17.0), (18.0, 27.5), (28.5, 38.0)]
for i, (x0, x1) in enumerate(xs):
    machiya(x0, x1, YS - 15.0, YS - 5.2, 5.6 + 0.4 * (i % 2), 40 + i)
for i, (x0, x1) in enumerate(((-15.0, -5.0), (5.0, 15.0))):                    # and the far side of the lane toward the camera
    machiya(x0, x1, YS - 29.0, YS - 19.0, 5.8, 60 + i)

land.build()


# ------------------------------------------------------------------ trees, grass, people
def trees(x, y):
    fx, fy = F(x, y)
    back = (fy - 42.0) / 4.0
    gaps = max(-abs(fx - 36.0) + 7.0, -abs(fx + 42.0) + 6.0) / 4.0 if 8.0 < fy < 30.0 else -9.0
    front = (math.hypot(x, y) - 0.95) * 6.0 if fy < YS - 4.0 else -9.0
    sides = (abs(fx) - EL / 2 - 2.0) / 4.0 if fy < 8.0 else -9.0
    return max(back, gaps, front, sides) + 0.7 * nz(x, y, 2.8, 3.3) + 0.05


wood(land, trees, kind='broadleaf', size=0.055, density=2.2, cap=280, seed=29, gaps=0.08, colours=('#3f6a2c', '#4b7532', '#5a8238'),
     avoid=lambda x, y, r: in_foot(*F(x, y), r / S + 0.5))


def keep_off(x, y, r):
    return GROUND.kind(x, y) is not None or in_foot(*F(x, y), r / S + 0.3)


grass_drifts(land, None, size=0.026, density=1.4, cap=320, seed=31, colours=('#6f9a42', '#7fa44c', '#66903d'), avoid=keep_off)


def rim_band(x, y):
    return (math.hypot(x, y) - 1.12) * 6.0


def rim_shrubs(x, y):
    return (math.hypot(x, y) - 1.2) * 6.0 + 0.6 * nz(x, y, 3.4, 7.7) - 0.1


wood(land, rim_shrubs, kind='broadleaf', size=0.032, density=2.6, cap=220, seed=33, gaps=0.05, colours=('#4b7532', '#5a8238', '#668c3e'),
     avoid=lambda x, y, r: in_foot(*F(x, y), r / S + 0.3))


for seed in (37, 41, 43):                                 # three passes over the band by the rim, their drifts falling in different places
    grass_drifts(land, rim_band, size=0.045, density=4.0, cap=260, seed=seed, colours=('#5d8836', '#8ea64c', '#a0a457'), avoid=keep_off)

SC = PL.people_scale(exaggerate=1.5)
spots = []
for k in range(8):
    spots.append((rng.uniform(-30.0, 30.0), rng.uniform(YW + 1.5, YF - 2.0)))
for k in range(5):
    spots.append((rng.uniform(-30.0, 30.0), YS + rng.uniform(-2.0, 2.0)))
for k in range(3):
    spots.append((rng.uniform(-1.5, 1.5), rng.uniform(YS - 16.0, YS - 4.0)))
pts = []
for x, y in spots:
    X, Y = T(x, y)
    if math.hypot(X, Y) < 1.3:
        pts.append((X / S, Y / S, land.z(X, Y) / S))
PL.set()
K.people(pts, SC, seed=23)
K.build(MATS)
render('tomioka-silk-mill')

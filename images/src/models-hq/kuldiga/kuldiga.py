# The Old Town of Kuldīga in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres:
# the Venta Rapid and the old brick bridge. The Venta runs across the tile, dark and slow, and drops
# over the rapid, the widest waterfall in Europe: a long low curtain of white water curving obliquely
# from bank to bank, foam spreading below it, people wading along its lip. Downstream the red-brick
# road bridge of 1874 crosses on seven segmental arches, their rings in a darker brick, cutwaters on the
# piers with pilasters over them, a pale string course and coping on its parapets, its cobbled road
# running on over both banks to the tile's edge. On the far bank the old town: plastered and timber
# houses in ochre, cream and sage under steep red tile roofs, a cobbled lane along the river, gardens
# and trees between them; on the near bank a park with a gravel path along the water and trees in
# groups at its ends. The river is cut clean at the tile's edge, level to the rim over a matte section.
# The drop is drawn a little higher than it is so it reads; people a little larger than life.
# Run: blender -b --factory-startup -P kuldiga.py -- kuldiga-1024.png 1024 kuldiga.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, scenery_rock, _water_cut
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1227)


class RPlan(Plan):
    """A Plan turned on the tile: x runs down the river, y across it to the town's bank."""

    def __init__(self, scale, angle, origin=(0.0, 0.0)):
        super().__init__(scale, origin)
        self.c, self.s = math.cos(angle), math.sin(angle)
        self.zoff = 0.0

    def xy(self, x, y):
        x, y = x - self.ox, y - self.oy
        return ((x * self.c - y * self.s) * self.S, (x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff) * self.S))

    def back(self, X, Y):
        """Tile units to the plan's metres."""
        return (X * self.c + Y * self.s) / self.S + self.ox, (-X * self.s + Y * self.c) / self.S + self.oy

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        q = self.p(x, y, z)
        lst.append((q.x, q.y, q.z, w * self.S, h * self.S, (nx * self.c - ny * self.s, nx * self.s + ny * self.c), shape))


PL = RPlan(0.0135, math.radians(-70.0), origin=(0.0, 22.0))       # the river runs across the front half
S = PL.S
K = Kit(PL)

LAND = 0.0            # the banks' top: the turf's own top at the rim
W_HI = -0.6           # the river above the rapid
W_LO = -3.0           # and below it
XF = -30.0            # the rapid's middle
XB = 34.0             # the bridge's middle
BW = 4.0              # half the bridge's width
YA = 40.25            # its arches run from -YA to YA
YE = 48.0             # its ends on the banks
DECK = 2.4            # its road's top
Z_SP = -2.3           # the arches spring here
RISE = 3.4            # and rise this much
BAYS = 7
PIER = 3.0


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def nz(x, y, f=1.0):
    return mnoise.noise(Vector((x * f, y * f, 0.37)))


def lip(Y):
    """The rapid's lip, x at y: oblique and bowed across the river."""
    return XF + 0.32 * Y + 0.0015 * Y * Y


def yc(X):
    """The river's line: a shallow bow away from the town, nearest it at the bridge."""
    return -14.0 * (1.0 - math.cos((X - XB) / 70.0))


def hws(X, side):
    """The river's half-width on one side of its line: both banks wander, the near one opening out at the rapid."""
    calm = smooth((abs(X - XB) - 10.0) / 25.0)
    if side > 0:
        return 30.0 + (6.0 * nz(X, 11.0, 0.025) + 2.5 * nz(X, 17.0, 0.08)) * calm
    return 30.0 + 14.0 * math.exp(-((X - XF) / 45.0) ** 2) + (6.0 * nz(X, 3.0, 0.022) + 2.0 * nz(X, 7.0, 0.07)) * calm


def bank_d(X, Y):
    """How far (x, y) is into the land from the river's edge (negative in the water)."""
    side = 1 if Y > yc(X) else -1
    return (Y - yc(X)) * side - hws(X, side)


BARS = [(-72.0, 30.0, 12.0), (68.0, 28.0, 10.0)]     # gravel bars along the near bank: x, length, width


def wl_bank(X, Y):
    return W_HI + (W_LO - W_HI) * smooth((X - lip(Y) - 0.6) / 9.0)


def road_dist(X, Y):
    """How far (x, y) is from the bridge's road off its ends (negative inside the road)."""
    if abs(Y) < YE - 2.0:
        return 99.0
    return abs(X - XB) - 4.5


def lane(X, Y):
    return 49.0 < Y < 53.5


def path(X, Y):
    d = -(Y - yc(X)) - hws(X, -1)
    return 7.0 < d < 10.0 and Y < 0.0


def ground(X, Y):
    """The ground's height at (x, y) in metres."""
    d = bank_d(X, Y)
    if d < 0.0:
        wl = W_HI if X < lip(Y) else W_LO
        deep = 1.5
        z = wl - 0.6 - (deep - 0.6) * smooth(-d / 20.0)
        if Y < yc(X):
            for bx, L, Wd in BARS:
                e = ((X - bx) / (L / 2)) ** 2 + ((d + 0.45 * Wd) / (0.55 * Wd)) ** 2
                if e < 1.0:
                    z = max(z, wl - 0.25 + 0.6 * (1.0 - e) + 0.08 * nz(X, Y, 0.3))
        return z
    wl = wl_bank(X, Y)
    z = wl - 0.6 + 1.2 * min(d / 1.6, 1.0)
    z += (LAND - wl - 0.6) * smooth((d - 1.6) / 11.0)
    z += 0.1 * nz(X, Y, 0.05) * smooth((d - 4.0) / 6.0)
    if abs(Y) > YE - 1.0:
        ramp = DECK - 0.12 * (abs(Y) - YE) - 0.7 * max(0.0, abs(X - XB) - 4.6)
        z = max(z, ramp)
    return z


M['kuGrass'] = material('kuGrass', '#77a04a', 0.92, vary='#6a9443', vary_scale=4.0, bump=0.15, bump_scale=320.0)
M['kuShore'] = scenery_rock('kuShore', '#8d8572', scale=0.05)
M['kuCobble'] = rubble('kuCobble', '#9e9584', '#6c665b', 0.5, 0.35, S, vary='#8d8473')
M['kuBed'] = material('kuBed', '#5b5846', 0.95)
M['kuGravel'] = material('kuGravel', '#c4b597', 0.95, vary='#b3a385', vary_scale=60.0, bump=0.3, bump_scale=400.0)
GM = [M['kuGrass'], M['kuShore'], M['kuCobble'], M['kuBed'], M['kuGravel']]


def pick(z, nzv, x, y):
    X, Y = PL.back(x, y)
    d = bank_d(X, Y)
    if d < 0.0:
        return 4 if z / S > (W_HI if X < lip(Y) else W_LO) - 0.12 else 3
    if road_dist(X, Y) < 0.0 or lane(X, Y):
        return 2
    if d < 2.6 + 0.8 * nz(X, Y, 0.2):
        return 1
    if path(X, Y):
        return 4
    return 0


ground_tile(lambda x, y: ground(*PL.back(x, y)) * S, GM, pick, rings=300, segs=900)


# ------------------------------------------------------------------ the river: level above and below the rapid, cut at the edge


def edge_y(X, side):
    return yc(X) + side * (hws(X, side) + 1.05)


def lip_meet(side):
    X = XF
    for _ in range(12):
        X = lip(edge_y(X, side))
    return X


def water(name, poly_plan, top, bottom, col, vary, vs, bump, bs):
    pts = clip_to_plinth([PL.xy(x, y) for x, y in poly_plan], 0.005)
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, G + bottom * S)) for x, y in pts]
    hi = [bm.verts.new((x, y, G + top * S)) for x, y in pts]
    add_prism(bm, hi, lo)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.material_index = 0 if f.normal.z > 0.9 else 1
    mat = material(name, col, 0.12, vary=vary, vary_scale=vs, bump=bump, bump_scale=bs, coat=0.5)
    cut = _water_cut(name + 'Cut', col, top * S, bottom * S)
    multi(name, bm, [mat, cut], smooth=False)


XR, XL = lip_meet(-1), lip_meet(1)
YR, YL = edge_y(XR, -1), edge_y(XL, 1)
LIPS = [YR + (YL - YR) * k / 120 for k in range(121)]
up = [(X, edge_y(X, -1)) for X in [-240 + (XR + 240) * k / 80 for k in range(81)]]
up += [(lip(Y), Y) for Y in LIPS[1:-1]]
up += [(X, edge_y(X, 1)) for X in [XL + (-240 - XL) * k / 80 for k in range(81)]]
water('kuUpper', up, W_HI, W_HI - 2.0, '#58797b', '#6c8f8d', 2.5, 0.05, 30.0)     # calm above the rapid
down = [(X, edge_y(X, 1)) for X in [XL + 0.6 + (240 - XL) * k / 80 for k in range(81)]]
down += [(X, edge_y(X, -1)) for X in [240 + (XR + 0.6 - 240) * k / 80 for k in range(81)]]
down += [(lip(Y) + 0.6, Y) for Y in LIPS[1:-1]]
water('kuLower', down, W_LO, W_LO - 1.6, '#3e5b5f', '#557370', 6.0, 0.2, 70.0)     # darker, rougher below


# ------------------------------------------------------------------ the rapid: the falling curtain, foam below, wet rocks at its ends
M['kuFall'] = material('kuFall', '#f3f6f3', 0.35, vary='#d3e0dd', vary_scale=9.0, bump=0.25, bump_scale=90.0)
M['kuFoam'] = material('kuFoam', '#f4f5f0', 0.6, vary='#dde5e1', vary_scale=12.0, bump=0.3, bump_scale=150.0)
M['kuRock'] = scenery_rock('kuRock', '#76705f', scale=0.04)
M['kuSpire'] = material('kuSpire', '#46504b', 0.6, vary='#3e4843', vary_scale=40.0, bump=0.3, bump_scale=400.0)
D = W_HI - W_LO
PROF = [(-0.6, 0.03), (0.6, -0.04 * D), (1.3, -0.14 * D), (2.0, -0.34 * D), (2.6, -0.6 * D), (3.0, -0.85 * D), (3.3, -D - 0.2)]
bm = bmesh.new()
rows = []
for k in range(-3, 124):
    Y = YR + (YL - YR) * k / 120
    tx, ty = 0.32 + 0.003 * Y, 1.0
    nl = math.hypot(1.0, tx)
    nx, ny = 1.0 / nl, -tx / nl
    wob = 0.25 * nz(Y, 3.0, 0.15)
    rows.append([bm.verts.new(PL.p(lip(Y) + (dx + wob * (dx > 0)) * nx, Y + (dx + wob * (dx > 0)) * ny, W_HI + dz)) for dx, dz in PROF])
for a, b in zip(rows, rows[1:]):
    for j in range(len(PROF) - 1):
        bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
finish('kuCurtain', bm, M['kuFall'], smooth_all=True)



def down_frame(Y):
    """Where the lip is at y, and the unit step downstream square to it."""
    tx = 0.32 + 0.003 * Y
    nl = math.hypot(1.0, tx)
    return lip(Y), 1.0 / nl, -tx / nl


bm = bmesh.new()                       # the white water: an unbroken sheet of foam below the whole drop, ragged at its tail
rows = []
for k in range(-3, 124):
    Y = YR + (YL - YR) * k / 120
    X0, nx, ny = down_frame(Y)
    tail = 13.0 + 4.0 * nz(Y, 5.0, 0.08) + 2.0 * nz(Y, 9.0, 0.3)
    row = []
    for j in range(11):
        u = 2.8 + (tail - 2.8) * j / 10
        z = W_LO + (0.22 + 0.2 * nz(X0 + u, Y, 0.7)) * (1.0 - 0.75 * (j / 10) ** 2) - (0.25 if j == 10 else 0.0)
        row.append(bm.verts.new(PL.p(X0 + u * nx, Y + u * ny, z)))
    rows.append(row)
for a_, b_ in zip(rows, rows[1:]):
    for j in range(10):
        bm.faces.new((a_[j], b_[j], b_[j + 1], a_[j + 1]))
finish('kuWhiteWater', bm, M['kuFoam'], smooth_all=True)

foam, rocks, spray = [], [], []
for k in range(900):                   # its boils and heaps
    Y = YR + (YL - YR) * rng.random()
    X0, nx, ny = down_frame(Y)
    u = 2.6 + 13.5 * rng.random() ** 1.6
    r = rng.uniform(0.7, 1.8) * (1.0 - 0.45 * min(1.0, (u - 2.6) / 11.0))
    foam.append((PL.p(X0 + u * nx, Y + u * ny, W_LO + 0.2), r * S, 0.45))
for k in range(45):                    # trails of foam drifting off downstream
    Y = YR + 4.0 + (YL - YR - 8.0) * rng.random()
    X0, nx, ny = down_frame(Y)
    u = rng.uniform(14.0, 19.0)
    for j in range(rng.randint(5, 9)):
        u += rng.uniform(1.2, 2.0)
        Y += rng.uniform(-0.5, 0.5)
        foam.append((PL.p(X0 + u * nx, Y + u * ny, W_LO), rng.uniform(0.45, 0.8) * S, 0.25))
blob_cloud('kuFoamBlobs', M['kuFoam'], foam, subdivisions=2)
for k in range(170):                   # spray hanging over the drop
    Y = YR + (YL - YR) * rng.random()
    X0, nx, ny = down_frame(Y)
    u = rng.uniform(1.0, 4.5)
    spray.append((PL.p(X0 + u * nx, Y + u * ny, W_LO + rng.uniform(0.7, 1.9)), rng.uniform(1.1, 2.2) * S, 0.7))
M['kuSpray'] = material('kuSpray', '#ffffff', 0.6)
M['kuSpray'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.35
blob_cloud('kuSprayBlobs', M['kuSpray'], spray, subdivisions=2)
for side, Yend in ((-1, YR), (1, YL)):
    for k in range(9):
        Y = Yend - side * rng.uniform(0.0, 9.0)
        u = rng.uniform(3.0, 14.0)
        r = rng.uniform(0.9, 2.0)
        rocks.append((PL.p(lip(Y) + u, Y, W_LO - 0.2), r * S, 0.45))
for k in range(10):
    Y = rng.uniform(YR + 10, YL - 10)
    u = rng.uniform(16.0, 40.0)
    r = rng.uniform(0.6, 1.2)
    rocks.append((PL.p(lip(Y) + u, Y, W_LO - 0.25), r * S, 0.45))
blob_cloud('kuRocks', M['kuRock'], rocks, subdivisions=2)


# ------------------------------------------------------------------ the brick bridge
BAY = 2 * YA / BAYS
PIERS = [-YA + BAY * k for k in range(1, BAYS)]
HALF = BAY / 2 - PIER / 2
R_ARC = (HALF * HALF + RISE * RISE) / (2 * RISE)       # the segmental arch's radius


def intrados(yc_, n=18):
    """The arch's soffit from its right springing to its left, (y, z)."""
    a0 = math.asin(HALF / R_ARC)
    zc = Z_SP + RISE - R_ARC
    return [(yc_ + R_ARC * math.sin(a0 - 2 * a0 * k / n), zc + R_ARC * math.cos(a0 - 2 * a0 * k / n)) for k in range(n + 1)]


def arch_ring(yc_, thick, n=18):
    a0 = math.asin(HALF / R_ARC)
    zc = Z_SP + RISE - R_ARC
    inner = [(yc_ + R_ARC * math.sin(a0 - 2 * a0 * k / n), zc + R_ARC * math.cos(a0 - 2 * a0 * k / n)) for k in range(n + 1)]
    outer = [(yc_ + (R_ARC + thick) * math.sin(a0 - 2 * a0 * k / n), zc + (R_ARC + thick) * math.cos(a0 - 2 * a0 * k / n)) for k in range(n + 1)]
    return inner + list(reversed(outer))


FOOT = -4.7


def tetra(role, pts):
    bm_ = K.bm(role)
    v = [bm_.verts.new(PL.p(*q)) for q in pts]
    for a, b, c in ((0, 1, 2), (0, 1, 3), (1, 2, 3), (0, 2, 3)):
        bm_.faces.new((v[a], v[b], v[c]))


body = [(-YE, DECK - 0.4), (YE, DECK - 0.4), (YE, -1.0), (YA - PIER / 2 + 0.01, FOOT + 1.0)]
centres = [-YA + BAY * (k + 0.5) for k in range(BAYS)]
for c in reversed(centres):
    body.append((c + HALF, FOOT))
    body.append((c + HALF, Z_SP))
    body += intrados(c)[1:-1]
    body.append((c - HALF, Z_SP))
    body.append((c - HALF, FOOT))
body.append((-YA + PIER / 2 - 0.01, FOOT + 1.0))
body.append((-YE, -1.0))
K.prism_x('brick', XB - BW, XB + BW, body)
for c in centres:                                        # the arch rings, proud of both faces
    ring = arch_ring(c, 0.6)
    K.prism_x('brickDark', XB - BW - 0.18, XB - BW + 0.05, ring)
    K.prism_x('brickDark', XB + BW - 0.05, XB + BW + 0.18, ring)
for yp in PIERS:                                         # cutwaters upstream, rounded starlings downstream, pilasters over them
    w = PIER / 2
    K.solid('brick', [(XB - BW + 0.1, yp - w), (XB - BW - 3.0, yp), (XB - BW + 0.1, yp + w)], FOOT, Z_SP + 1.2)
    K.solid('stone', [(XB - BW + 0.05, yp - w - 0.15), (XB - BW - 3.3, yp), (XB - BW + 0.05, yp + w + 0.15)], Z_SP + 1.1, Z_SP + 1.35)
    tetra('stone', [(XB - BW - 3.0, yp, Z_SP + 1.34), (XB - BW + 0.1, yp - w, Z_SP + 1.34), (XB - BW + 0.1, yp + w, Z_SP + 1.34), (XB - BW + 0.1, yp, Z_SP + 3.4)])
    star = [(XB + BW - 0.1 + 2.0 * math.cos(a), yp + w * math.sin(a)) for a in [math.pi / 2 - math.pi * k / 10 for k in range(11)]]
    K.solid('brick', star, FOOT, Z_SP + 1.2)
    K.solid('stone', [(x + 0.15 * (x - XB - BW) / 2.0, y + 0.15 * (y - yp) / w) for x, y in star], Z_SP + 1.1, Z_SP + 1.35)
    for s in (-1, 1):
        x0 = XB + s * BW
        K.box('brick', x0 - 0.05 * s, yp - 1.1, x0 + 0.3 * s, yp + 1.1, Z_SP + 1.2, DECK + 1.15)
        K.box('stone', x0 - 0.05 * s, yp - 1.25, x0 + 0.42 * s, yp + 1.25, DECK + 1.15, DECK + 1.4)
for s in (-1, 1):                                        # the string course, the parapets and their coping
    x0 = XB + s * BW
    K.box('stone', x0 - 0.1 * s, -YE, x0 + 0.25 * s, YE, DECK - 0.75, DECK - 0.4)
    K.box('brick', x0 - 0.55 * s, -YE, x0 + 0.02 * s, YE, DECK - 0.5, DECK + 0.95)
    K.box('stone', x0 - 0.65 * s, -YE - 0.3, x0 + 0.1 * s, YE + 0.3, DECK + 0.93, DECK + 1.12)
    for ye in (-YE, YE):
        K.box('brick', x0 - 0.75 * s, ye - 0.8, x0 + 0.2 * s, ye + 0.8, DECK - 0.5, DECK + 1.5)
        K.box('stone', x0 - 0.85 * s, ye - 0.95, x0 + 0.3 * s, ye + 0.95, DECK + 1.5, DECK + 1.75)
K.box('deck', XB - BW + 0.5, -YE, XB + BW - 0.5, YE, DECK - 0.6, DECK)


# ------------------------------------------------------------------ the old town on the far bank
CHURCH = (-46.0, 70.0, -16.0, 84.0)                  # St Catherine's: its nave (the tower at its west end)
HOUSES = []
for y0, y1 in ((55.0, 64.0), (68.0, 77.0), (81.0, 90.0), (94.0, 102.0), (106.0, 113.0), (117.0, 123.0)):
    x = -120.0 + rng.uniform(0.0, 6.0)
    while x < 120.0:
        w = rng.uniform(9.0, 13.5)
        x1 = x + w
        ok = all(PL.r(px, py) < PL.reach - 6.0 for px in (x, x1) for py in (y0, y1 + 4.0))
        ok = ok and (x1 < XB - 7.0 or x > XB + 7.0)
        ok = ok and not (x1 > CHURCH[0] - 12.0 and x < CHURCH[2] + 3.0 and y1 > CHURCH[1] - 3.0 and y0 < CHURCH[3] + 3.0)
        if ok and rng.random() > 0.06:
            HOUSES.append((x, y0, x1, y1, rng.uniform(5.5, 8.0), rng.randrange(4)))
        x = x1 + rng.uniform(1.5, 4.0)
PL.zoff = LAND
for k, (x0, y0, x1, y1, h, w) in enumerate(HOUSES):
    K.house(x0, y0, x1, y1, h, f'wall{w}', roof='roof' if k % 3 else 'roof2', trim='trim', front=(0.0, -1.0),
            shutters='shutter' if w in (0, 1) else None)
    if k % 2 == 0:
        K.chimney(x0 + (x1 - x0) * 0.7, (y0 + y1) / 2 + 1.0, h + 1.0, 3.6, role='chimney', cap='trim')
cx0, cy0, cx1, cy1 = CHURCH
cym = (cy0 + cy1) / 2
nave = [(cx0, cy0), (cx1, cy0), (cx1, cy1), (cx0, cy1)]
K.box('church', cx0, cy0, cx1, cy1, -0.2, 10.0)
K.plinth('trim', nave, 0.9, 0.25)
K.cornice('trim', nave, 10.0, 0.5, 0.8)
K.prism_x('roof2', cx0 - 0.3, cx1 + 0.5, [(cy0 - 0.7, 9.9), (cy1 + 0.7, 9.9), (cym, 17.0)])
for k in range(5):
    K.window(cx0 + 4.5 + k * 5.4, cy0, 3.0, 1.6, 4.4, 0.0, -1.0, shape='round', frame='trim', glass='glass', depth=0.3)
    K.relief('trim', cx0 + 1.8 + k * 5.4, cy0, 0.0, -1.0, -0.05, 0.3, [(-0.45, 0.9), (0.45, 0.9), (0.45, 9.0), (-0.45, 9.0)])
K.apse(cx1, cym, 5.0, 8.5, 3.0, 0.0, wall='church', roof='roof2', trim='trim', recess='dark', windows=(-40, 0, 40))
tx0, tx1, ty0, ty1 = cx0 - 7.0, cx0 + 0.2, cym - 3.5, cym + 3.5
tower = [(tx0, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1)]
K.box('church', tx0, ty0, tx1, ty1, -0.2, 24.0)
K.plinth('trim', tower, 1.0, 0.3)
for z in (10.0, 17.0):
    K.string_course('trim', tower, z, 0.25, 0.4)
K.cornice('trim', tower, 24.0, 0.55, 0.9)
K.portal(tx0, cym, 0.0, 2.6, 4.6, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='dark', door='door')
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)):
    fx, fy = (tx0 + tx1) / 2 + nx * 3.6, cym + ny * 3.5
    K.window(fx, fy, 18.6, 1.3, 3.0, nx, ny, shape='round', frame='trim', glass='dark', sill=False, depth=0.3)
    if (nx, ny) != (1.0, 0.0):
        K.window(fx, fy, 12.0, 1.0, 2.2, nx, ny, shape='round', frame='trim', glass='glass', depth=0.3)
K.spire((tx0 + tx1) / 2, cym, 23.9, 3.9, 13.0, M['kuSpire'], sides=8, finial='cross', finial_mat=M['gold'], name='kuSpire')
PL.zoff = 0.0
print('KULDIGA houses', len(HOUSES))


# ------------------------------------------------------------------ trees, people
land = Land(base=lambda x, y: ground(*PL.back(x, y)) * S, flat=True)


def clear_of(X, Y, r):
    d = bank_d(X, Y)
    if d < 7.0 + r or road_dist(X, Y) < 3.0 + r or (47.0 - r < Y < 55.0 + r) or path(X, Y):
        return False
    for x0, y0, x1, y1, h, w in HOUSES + [CHURCH + (0.0, 0)]:
        if x0 - 3.0 - r < X < x1 + 3.0 + r and y0 - 3.0 - r < Y < y1 + 3.0 + r:
            return False
    return True


def avoid(x, y, r):
    X, Y = PL.back(x, y)
    return not clear_of(X, Y, r / S)


def plan_mask(fn):
    return lambda x, y: fn(*PL.back(x, y))


def edge(X, Y):
    return 1.0 - PL.r(X, Y) / PL.reach


wood(land, plan_mask(lambda X, Y: min((Y - 55.0) / 20.0, edge(X, Y)) if Y > 55.0 else -1.0),
     kind='broadleaf', size=0.04, density=0.5, cap=60, seed=12, avoid=avoid, gaps=0.5)
wood(land, plan_mask(lambda X, Y: min((-48.0 - X) / 22.0, (-Y - 46.0) / 12.0, edge(X, Y))),
     kind='broadleaf', size=0.045, cap=60, seed=14, avoid=avoid)
wood(land, plan_mask(lambda X, Y: min((X - 52.0) / 18.0, (-Y - 44.0) / 12.0, edge(X, Y))),
     kind='broadleaf', size=0.045, cap=50, seed=15, avoid=avoid)
wood(land, plan_mask(lambda X, Y: min((-45.0 - X) / 15.0, Y / 4.0, (48.0 - Y) / 2.5, edge(X, Y))),
     kind='broadleaf', size=0.04, cap=34, seed=16, avoid=avoid)
wood(land, plan_mask(lambda X, Y: min((-Y - 50.0) / 9.0, (X + 47.0) / 7.0, (26.0 - X) / 7.0, edge(X, Y))),
     kind='broadleaf', size=0.045, cap=55, seed=17, avoid=avoid, gaps=0.35)

SC = PL.people_scale(exaggerate=1.5)
spots = []
for k in range(7):                                       # wading along the rapid's lip
    Y = rng.uniform(YR + 12, YL - 20)
    spots.append((lip(Y) - rng.uniform(1.5, 4.0), Y, W_HI - 0.2))
for k in range(6):                                       # on the bridge
    spots.append((XB + rng.uniform(-2.5, 2.5), rng.uniform(-YA, YA), DECK))
for k in range(6):                                       # on the near bank's path
    X = rng.uniform(-45, 25)
    spots.append((X, yc(X) - hws(X, -1) - 8.5, ground(X, yc(X) - hws(X, -1) - 8.5)))
for k in range(8):                                       # in the town's lane
    X = rng.uniform(-80, 80)
    if abs(X - XB) > 6:
        spots.append((X, 51.3, LAND))
K.people(spots, SC, seed=5)

K.build({'brick': cavity(material('kuBrick', '#b4603d', 0.85, vary='#a5553a', vary_scale=40.0, bump=0.25, bump_scale=300.0), 0.02, 0.5),
         'brickDark': cavity(material('kuBrickDark', '#91462d', 0.85, vary='#844029', vary_scale=40.0, bump=0.25, bump_scale=300.0), 0.02, 0.5),
         'stone': material('kuStone', '#d9d2c2', 0.8, vary='#c9c1af', vary_scale=40.0),
         'deck': M['kuCobble'],
         'wall0': material('kuWall0', '#e6cf98', 0.85, vary='#dcc48c', vary_scale=30.0),
         'wall1': material('kuWall1', '#f0e8d6', 0.85, vary='#e6dcc8', vary_scale=30.0),
         'wall2': material('kuWall2', '#d4a46a', 0.85, vary='#c8985f', vary_scale=30.0),
         'wall3': material('kuWall3', '#b9c4ac', 0.85, vary='#adb8a0', vary_scale=30.0),
         'roof': material('kuRoof', '#b65a3a', 0.85, vary='#a24f33', vary_scale=60.0, bump=0.4, bump_scale=500.0),
         'roof2': material('kuRoof2', '#9c4e36', 0.85, vary='#8c452f', vary_scale=60.0, bump=0.4, bump_scale=500.0),
         'trim': material('kuTrim', '#f4efe4', 0.8),
         'door': material('kuDoor', '#5a3f2a', 0.7),
         'glass': material('kuGlass', '#3a4146', 0.35),
         'shutter': material('kuShutter', '#4f6b55', 0.75),
         'chimney': material('kuChimney', '#a5583c', 0.85),
         'church': cavity(material('kuChurch', '#f1ede4', 0.85, vary='#e7e2d6', vary_scale=30.0, bump=0.15, bump_scale=300.0), 0.02, 0.5),
         'dark': material('kuDark', '#34302c', 0.9),
         'lampGlass': material('kuLampGlass', '#f1e8c8', 0.4)})
render('kuldiga')

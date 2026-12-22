# The Tetrapylon of Aphrodisias, Turkey, in the high-quality look (hq.py, parts.py), laid out in metres (the
# Temple of Aphrodite's columns drawn nearer than they stand): the monumental gateway of about 200 AD into
# the sanctuary of Aphrodite, raised again from its fallen marble. Its four rows of four Corinthian columns
# on their moulded pedestals up three steps: Attic bases, shafts with straight flutes on the two fronts and
# spiral flutes on the inner rows, the bells of their capitals with two rows of acanthus, the volutes and
# rosettes, the abacus; the entablature on every row, its architrave in three fasciae, the frieze, the
# dentils and the cornice; the east front's pediment broken by the arch over its middle bay, its archivolt
# and the acanthus in its tympanum, the raking cornices and the acroteria; the west front's plain
# pediment. Before it the marble street; behind, the Temple of Aphrodite's Ionic columns still standing on
# their stylobate with pieces of their architrave; column drums, capitals and blocks lying in the grass
# with its yellow flowers, the visitors' paths, umbrella pines, cypresses and olives; people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P aphrodisias.py -- aphrodisias-1024.png 1024 aphrodisias.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(64699201)
PL = Plan(0.075, origin=(-3.5, 0.5))
S = PL.S

M['apMarble'] = cavity(material('apMarble', '#ece8e0', 0.45, vary='#dcd6cb', vary_scale=14, bump=0.1, bump_scale=180), 0.02, 0.5)
M['apOld'] = cavity(material('apOld', '#d3cdc1', 0.6, vary='#bfb8ab', vary_scale=10, bump=0.25, bump_scale=160), 0.025, 0.45)
M['apStep'] = cavity(ashlar('apStep', '#e1dcd1', '#c9c2b5', '#d6d0c4', 1.4, 0.3, S), 0.02, 0.5)
M['apPave'] = ashlar('apPave', '#e2ddd2', '#bdb6a9', '#d5cfc3', 1.6, 1.1, S)
M['apGrass'] = material('apGrass', '#8fa64e', 0.95, vary='#7f9645', vary_scale=12, bump=0.35, bump_scale=200)
M['apFlowers'] = material('apFlowers', '#b9b44a', 0.95, vary='#cfc254', vary_scale=40, bump=0.4, bump_scale=260)
M['apPath'] = material('apPath', '#c9b58f', 0.95, vary='#baa57f', vary_scale=30, bump=0.3, bump_scale=300)
M['apPine'] = material('apPine', '#3f6b37', 0.85, vary='#4d7a41', vary_scale=14, bump=0.35, bump_scale=110)
M['apCypress'] = material('apCypress', '#2f5531', 0.85, vary='#3a6339', vary_scale=14, bump=0.4, bump_scale=120)
M['apOlive'] = material('apOlive', '#71825a', 0.8, vary='#86956c', vary_scale=30, bump=0.4, bump_scale=200)
M['apBark'] = material('apBark', '#6a5444', 0.85, vary='#5a4637', vary_scale=30, bump=0.3)

XS = (-5.6, -2.2, 2.2, 5.6)          # the columns across each row
YS = (-4.6, -1.6, 1.6, 4.6)          # the rows, east front first
ZP = 0.9                             # the platform's top
ZB = ZP + 1.7                        # the pedestals' tops
ZC = ZB + 0.35 + 6.2 + 0.95          # the capitals' tops
LAYERS = [(ZC, ZC + 0.22, 0.42), (ZC + 0.22, ZC + 0.45, 0.46), (ZC + 0.45, ZC + 0.7, 0.5), (ZC + 0.7, ZC + 0.78, 0.56),   # the fasciae
          (ZC + 0.78, ZC + 1.35, 0.48),                                                                         # the frieze
          (ZC + 1.35, ZC + 1.5, 0.56), (ZC + 1.5, ZC + 1.75, 0.8), (ZC + 1.75, ZC + 1.95, 0.86)]                  # the cornice
ZE = ZC + 1.95
TY = 10.0                            # the temple's colonnade
TXS = [-15.0 + 2.3 * k for k in range(5)]


# ------------------------------------------------------------------ the ground: grass and flowers, the street, the paths
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def path_d(X, Y):
    best = 1e9
    for (ax, ay), (bx, by) in (((-22.0, -14.0), (-8.0, -9.0)), ((-8.6, 5.0), (-11.0, 7.4)), ((8.4, 2.0), (14.0, 5.0)), ((-15.0, 7.5), (-5.0, 7.4))):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - ax - dx * t, Y - ay - dy * t))
    return best


def gh(X, Y):
    return 0.12 * math.sin(X * 0.31 + 1.0) * math.sin(Y * 0.27) + 0.08 * math.sin(X * 0.11 - Y * 0.17)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if -13.2 < Y < -8.4:
        return 2
    if path_d(X, Y) < 1.0:
        return 3
    return 1 if math.sin(X * 0.6 + 1.0) + math.sin(Y * 0.5 - X * 0.2) + 0.4 * math.sin(X * 1.7 + Y * 1.3) > 1.15 else 0


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['apGrass'], M['apFlowers'], M['apPave'], M['apPath']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
SHAFTS = bmesh.new()


def shaft(bm, x, y, z0, h, r0, r1, flutes=20, twist=0.0, depth=0.035, rows=28):
    """A column's shaft with its entasis and flutes, straight, or spiralling by `twist` radians from foot to top."""
    segs = flutes * 4
    rings = []
    for i in range(rows + 1):
        t = i / rows
        r = r0 + (r1 - r0) * t + 0.02 * math.sin(math.pi * t)
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            rr = r - depth * (0.5 + 0.5 * math.cos(flutes * (a - twist * t)))
            ring.append(bm.verts.new(PL.p(x + rr * math.cos(a), y + rr * math.sin(a), z0 + h * t)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((ra[k], ra[j], rb[j], rb[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


ROLE_MAT = {'marble': M['apMarble'], 'old': M['apOld']}


def attic_base(name, x, y, z, r, role):
    """An Attic base on its square plinth: two tori and the scotia between them."""
    K.box(role, x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35, z - 0.05, z + 0.12)
    lathe(name, ROLE_MAT[role], [(r * 1.3 * S, 0.0), (r * 1.33 * S, 0.06 * S), (r * 1.26 * S, 0.12 * S), (r * 1.1 * S, 0.15 * S), (r * 1.08 * S, 0.21 * S),
                      (r * 1.2 * S, 0.25 * S), (r * 1.16 * S, 0.3 * S), (r * 1.02 * S, 0.33 * S), (0.0, 0.33 * S)], PL.p(x, y, z + 0.1), segs=24, smooth=True)


def corinthian(name, x, y, z, r):
    """A Corinthian capital: the bell, two rows of acanthus, the volutes and rosettes, the abacus."""
    lathe(name, M['apMarble'], [(r * S, 0.0), (r * 1.05 * S, 0.4 * S), (r * 1.25 * S, 0.77 * S), (0.0, 0.77 * S)], PL.p(x, y, z), segs=24, smooth=True)
    for row, (zz, rad, sq_) in enumerate(((z + 0.18, 0.15, 1.9), (z + 0.46, 0.14, 1.9))):
        for k in range(8):
            a = 2 * math.pi * (k + 0.5 * row) / 8
            K.blob('marble', x + r * 1.08 * math.cos(a), y + r * 1.08 * math.sin(a), zz, rad, sq_)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        K.blob('marble', x + r * 1.55 * math.cos(a), y + r * 1.55 * math.sin(a), z + 0.7, 0.11)
        b = math.pi / 2 * k
        K.blob('marble', x + r * 1.3 * math.cos(b), y + r * 1.3 * math.sin(b), z + 0.74, 0.07)
    w = r * 1.65
    K.box('marble', x - w, y - w, x + w, y + w, z + 0.76, z + 0.95)


def ionic(name, x, y, z, r, nx_axis=True):
    """An Ionic capital: the echinus with its eggs, the volutes rolled at each side, the abacus."""
    lathe(name, M['apOld'], [(r * S, 0.0), (r * 1.25 * S, 0.18 * S), (r * 1.15 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(x, y, z), segs=20, smooth=True)
    for s in (-1, 1):
        bmesh.ops.create_cone(K.bm('old'), cap_ends=True, segments=12, radius1=0.2 * S, radius2=0.2 * S, depth=0.86 * S,
                              matrix=Matrix.Translation(PL.p(x + s * r * 1.35, y, z + 0.2)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    K.box('old', x - r * 1.45, y - 0.4, x + r * 1.45, y + 0.4, z + 0.12, z + 0.36)
    K.box('old', x - r * 1.5, y - r * 1.4, x + r * 1.5, y + r * 1.4, z + 0.36, z + 0.5)


# ------------------------------------------------------------------ the platform and its three steps, the pedestals, the columns
for k, (hw, hd) in enumerate(((8.6, 6.8), (8.2, 6.4), (7.8, 6.0))):
    K.box('step', -hw, -hd, hw, hd, -0.4, 0.3 * (k + 1))
K.box('pave', -7.6, -5.8, 7.6, 5.8, ZP - 0.1, ZP + 0.02)
for ri, y in enumerate(YS):
    for ci, x in enumerate(XS):
        ped = [(x - 0.65, y - 0.65), (x + 0.65, y - 0.65), (x + 0.65, y + 0.65), (x - 0.65, y + 0.65)]
        K.box('marble', x - 0.65, y - 0.65, x + 0.65, y + 0.65, ZP - 0.05, ZB)
        K.band('marble', ped, ZP - 0.05, ZP + 0.3, 0.12)
        K.band('marble', ped, ZP + 0.3, ZP + 0.4, 0.06)
        K.band('marble', ped, ZB - 0.3, ZB - 0.18, 0.06)
        K.band('marble', ped, ZB - 0.18, ZB, 0.14)
        attic_base(f'base{ri}{ci}', x, y, ZB, 0.4, 'marble')
        spiral = math.pi * 0.9 * (1 if ci % 2 else -1) if ri in (1, 2) else 0.0          # the inner rows spirally fluted
        shaft(SHAFTS, x, y, ZB + 0.42, 6.15, 0.38, 0.33, flutes=20, twist=spiral)
        corinthian(f'cap{ri}{ci}', x, y, ZC - 0.95, 0.34)

# ------------------------------------------------------------------ the entablatures: along every row, and between the rows over the outer columns
for ri, y in enumerate(YS):
    for z0, z1, hd in LAYERS:
        if ri == 0:
            for xa, xb in ((XS[0] - hd, -2.75), (2.75, XS[3] + hd)):
                K.box('marble', xa, y - hd, xb, y + hd, z0, z1)
        else:
            K.box('marble', XS[0] - hd, y - hd, XS[3] + hd, y + hd, z0, z1)
for ya, yb in zip(YS, YS[1:]):
    for x in (XS[0], XS[3]):
        for z0, z1, hd in LAYERS:
            K.box('marble', x - hd, ya + hd, x + hd, yb - hd, z0, z1)
for k in range(int((XS[3] - XS[0] + 1.6) / 0.26)):                     # the dentils under the cornices of both fronts
    x = XS[0] - 0.8 + 0.13 + 0.26 * k
    if abs(x) > 2.75:
        K.box('marble', x - 0.07, YS[0] - 0.68, x + 0.07, YS[0] - 0.5, ZC + 1.35, ZC + 1.48)
    K.box('marble', x - 0.07, YS[3] + 0.5, x + 0.07, YS[3] + 0.68, ZC + 1.35, ZC + 1.48)
for k in range(int((YS[3] - YS[0] + 1.6) / 0.26)):                     # and down the north side
    y = YS[0] - 0.8 + 0.13 + 0.26 * k
    K.box('marble', XS[0] - 0.68, y - 0.07, XS[0] - 0.5, y + 0.07, ZC + 1.35, ZC + 1.48)

# ------------------------------------------------------------------ the east front: the arch over its middle bay, its pediment; the west front's pediment
Y0 = YS[0]
fill = [(-2.75, ZC - 0.02), (-1.7, ZC - 0.02)] + [(-1.7 * math.cos(math.pi * k / 16), ZC - 0.02 + 1.7 * math.sin(math.pi * k / 16)) for k in range(17)][1:-1] + \
       [(1.7, ZC - 0.02), (2.75, ZC - 0.02), (2.75, ZE), (-2.75, ZE)]
K.relief('marble', 0.0, Y0, 0.0, -1.0, -0.46, 0.46, fill)
for d, (wi, wo) in ((0.56, (3.4, 4.1)), (0.62, (4.1, 4.5)), (0.68, (4.5, 5.1))):          # the archivolt in three mouldings
    K.relief('marble', 0.0, Y0, 0.0, -1.0, -0.5, d, [(u, ZC - 0.02 + v) for u, v in K.arch_band(wo, wo / 2, wi, wi / 2, 'round')])
K.relief('marble', 0.0, Y0, 0.0, -1.0, -0.4, 0.75, [(-0.32, ZC + 1.66), (0.32, ZC + 1.66), (0.28, ZC + 2.6), (-0.28, ZC + 2.6)])   # its keystone
PR = 2.55                                                                 # the pediments' rise
for y, arch in ((Y0, True), (YS[3], False)):
    K.prism_y('marble', y - 0.46, y + 0.46, [(XS[0] - 0.6, ZE - 0.02), (XS[3] + 0.6, ZE - 0.02), (0.0, ZE + PR)])
    for s in (-1, 1):
        K.prism_y('marble', y - 0.9, y + 0.9, [(s * (XS[3] + 0.95), ZE - 0.12), (0.0, ZE + PR - 0.05), (0.0, ZE + PR + 0.38), (s * (XS[3] + 0.95), ZE + 0.24)])
        K.blob('marble', s * (XS[3] + 0.75), y, ZE + 0.55, 0.42, 1.3)       # the corner acroteria
    K.blob('marble', 0.0, y, ZE + PR + 0.75, 0.5, 1.4)
    if arch:
        for k in range(8):                                                # the acanthus in the tympanum, either side of the arch
            u = 2.9 + 0.38 * k
            v = ZE + 0.15 + 0.4 * PR * (1.0 - u / (XS[3] + 0.6))
            for s in (-1, 1):
                K.blob('marble', s * u, y - 0.5, v, 0.24 - 0.012 * k, 0.8)
        K.blob('marble', 0.0, y - 0.5, ZE + 1.25, 0.42, 1.0)
finish('shafts', SHAFTS, M['apMarble'], smooth_all=True)

# ------------------------------------------------------------------ the Temple of Aphrodite's standing columns and their architrave
TS = bmesh.new()
K.box('old', TXS[0] - 1.4, TY - 1.5, TXS[-1] + 1.4, TY + 1.5, -0.4, 0.35)
K.box('old', TXS[0] - 1.1, TY - 1.2, TXS[-1] + 1.1, TY + 1.2, 0.3, 0.7)
TH = [7.6, 7.6, 7.6, 6.9, 7.6]
for k, x in enumerate(TXS):
    attic_base(f'tbase{k}', x, TY, 0.7, 0.42, 'old')
    shaft(TS, x, TY, 1.12, TH[k] - 1.12, 0.42, 0.36, flutes=24, depth=0.03)
    if TH[k] > 7.0:
        ionic(f'tcap{k}', x, TY, TH[k], 0.36)
for a, b in ((0, 2),):                                             # the architrave still lying on them, in three fasciae
    for z0, z1, hd in ((TH[0] + 0.5, TH[0] + 0.75, 0.42), (TH[0] + 0.75, TH[0] + 1.0, 0.46), (TH[0] + 1.0, TH[0] + 1.3, 0.5)):
        K.box('old', TXS[a] - 0.6, TY - hd, TXS[b] + 0.6, TY + hd, z0, z1)
finish('templeShafts', TS, M['apOld'], smooth_all=True)

# ------------------------------------------------------------------ fallen drums, capitals and blocks in the grass
LYING = [(-11.5, -4.0), (-13.0, 2.5), (11.0, -2.5), (12.0, 2.5), (9.0, 8.0), (-3.0, 9.2), (3.5, 9.5), (-16.0, -3.0), (-17.0, 5.0), (-9.5, -6.8),
         (6.5, -7.4), (-14.5, -6.5), (1.0, 12.5), (-3.5, 13.0), (-18.0, 1.0)]
for k, (x, y) in enumerate(LYING):
    if PL.r(x, y) > PL.reach - 2.5 or path_d(x, y) < 1.6:
        continue
    kind = k % 3
    a = rng.uniform(0, math.pi)
    if kind == 0:                                                         # a drum on its side
        bmesh.ops.create_cone(K.bm('old'), cap_ends=True, segments=16, radius1=0.4 * S, radius2=0.4 * S, depth=rng.uniform(1.0, 1.8) * S,
                              matrix=Matrix.Translation(PL.p(x, y, 0.32)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    elif kind == 1:                                                       # a capital
        corinthian(f'lyingCap{k}', x, y, -0.1, 0.32)
    else:                                                                 # a block, and another on it
        K.turned_box('old', x, y, rng.uniform(1.1, 1.6), rng.uniform(0.7, 1.0), -0.1, 0.6, a)
        K.turned_box('old', x + 0.2, y - 0.1, 0.8, 0.6, 0.58, 1.0, a + 0.4)


# ------------------------------------------------------------------ umbrella pines, cypresses, olives
PINES = []


def umbrella_pine(x, y, h, seed):
    """A stone pine: its leaning trunk and its broad flat crown in soft clumps."""
    lr = random.Random(seed)
    a = lr.uniform(0, 2 * math.pi)
    tx, ty = x + 0.8 * math.cos(a), y + 0.8 * math.sin(a)
    tube(f'pine{seed}', M['apBark'], [PL.p(x, y, -0.2), PL.p(x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), h * 0.5), PL.p(tx, ty, h * 0.82)], 0.24 * S)
    for k in range(16):
        b, d = lr.uniform(0, 2 * math.pi), lr.uniform(0.0, 2.0)
        PINES.append((PL.p(tx + d * math.cos(b), ty + d * math.sin(b), h + lr.uniform(-0.25, 0.35) - 0.15 * d), lr.uniform(0.9, 1.3) * S, 0.6))


def cypress(name, x, y, h, r):
    lathe(name, M['apCypress'], [(r * 0.6 * S, 0.0), (r * S, h * 0.25 * S), (r * 0.85 * S, h * 0.6 * S), (r * 0.35 * S, h * 0.9 * S), (0.0, h * S)], PL.p(x, y, -0.1),
          segs=14, smooth=True)


umbrella_pine(10.5, 8.0, 9.0, 1)
umbrella_pine(11.0, -4.5, 8.0, 2)
blob_cloud('pineCrowns', M['apPine'], PINES, subdivisions=2)
for k, (x, y, h) in enumerate(((-12.0, 14.0, 10.0), (-8.0, 15.5, 11.0), (-15.5, 12.5, 9.0))):            # behind the temple's columns
    if PL.r(x, y) < PL.reach - 2.0:
        cypress(f'cypress{k}', x, y, h, 1.0)
for k, (x, y) in enumerate(((-16.0, -9.0), (10.0, -7.0))):
    if PL.r(x, y) < PL.reach - 3.0:
        c = PL.p(x, y, gh(x, y))
        tree(f'olive{k}', c.x, c.y, h=5.0 * S, r=2.6 * S, mat='apOlive', z=c.z)

# ------------------------------------------------------------------ people
SPOTS = [(-12.0, -10.5), (-6.0, -11.0), (-1.0, -12.0), (3.5, -10.0), (7.0, -11.5), (-0.6, -2.8, ZP), (0.8, 0.4, ZP), (-3.6, 3.2, ZP), (-9.5, 7.2),
         (-12.0, 7.4), (9.5, 2.5)]
K.people(SPOTS, PL.people_scale(), seed=642)
K.build({'marble': M['apMarble'], 'old': M['apOld'], 'step': M['apStep'], 'pave': M['apPave']})

# turned so the east front faces the camera
R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('aphrodisias')

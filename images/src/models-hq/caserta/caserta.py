# The Royal Palace of Caserta in the high-quality look (hq.py), laid out in metres (its 247-metre
# garden front drawn a little narrower than it is): Vanvitelli's long front of warm salmon brick over a
# rusticated travertine base, its rows of windows (the ground floor, the mezzanine, the piano nobile
# under alternating pediments, the second floor, the attic), stone pilasters between the bays, the
# string course, the great cornice and the balustrade; the projecting middle with its four giant
# columns and pediment and three arched doors, the projecting corner pavilions, the low lead roof and
# the central dome behind; before it the gravel terrace, the parterres in box hedges, the round
# Margherita fountain, and the park's long water axis running away to the front: the canal in its
# travertine kerbs broken by fountain basins with their jets, the gravel walks beside it and the
# holm-oak alleys either side; people.
# Run: blender -b --factory-startup -P caserta.py -- caserta-1024.png 1024 caserta.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(1752)
S = 0.0112              # metres to the tile's units
RC = 1.48 / S

M['csBrick'] = cavity(material('csBrick', '#dba17c', 0.8, vary='#cf9370', vary_scale=50, bump=0.12, bump_scale=400), 0.015, 0.6)
M['csStone'] = cavity(ashlar('csStone', '#f0e8d6', '#c2b8a2', '#e6dcc6', 1.4, 0.6, S), 0.015, 0.55)
M['csRustic'] = cavity(ashlar('csRustic', '#e9e0cb', '#9f957f', '#ddd2ba', 2.4, 1.0, S, rough=0.7), 0.015, 0.5)
M['csLead'] = material('csLead', '#7f858d', 0.5, vary='#737981', vary_scale=20, bump=0.1, bump_scale=300)
M['csGravel'] = material('csGravel', '#e6dbc2', 0.9, vary='#d8cbae', vary_scale=60, bump=0.3, bump_scale=600)
M['csWater'] = material('csWater', '#3f86a6', 0.08, vary='#4d95b4', vary_scale=3, bump=0.03, bump_scale=40, coat=0.6)
M['csBox'] = material('csBox', '#2f6a2c', 0.85, vary='#3a7835', vary_scale=40, bump=0.4, bump_scale=300)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


BEFORE = set(bpy.data.objects)
BRICK, STONE, RUSTIC, LEAD, HEDGE = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
GLASS, DOORS = [], []
X1 = 105.0              # the front's half width
Y0, Y1 = 35.0, 75.0     # the garden wing's front and back
ZB, ZC, ZA = 12.0, 32.0, 36.6       # the base's top, the cornice, the attic's top


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def spec(lst, x, y, z, w, h, shape='rect'):
    q = P(x, y, z)
    lst.append((q.x, q.y, q.z, w * S, h * S, (0.0, -1.0), shape))


def hip(bm, x0, y0, x1, y1, z, rise):
    w, d = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = max(0.05, (w - d) / 2)
    top = [(cx - r, cy - 0.05), (cx + r, cy - 0.05), (cx + r, cy + 0.05), (cx - r, cy + 0.05)]
    add_prism(bm, [bm.verts.new(P(x, y, z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [bm.verts.new(P(x, y, z + rise)) for x, y in top])


def pediment(bm, x0, x1, y, depth, z, rise):
    xm = (x0 + x1) / 2
    add_prism(bm, [bm.verts.new(P(x, y, zz)) for x, zz in ((x0, z), (x1, z), (xm, z + rise))],
              [bm.verts.new(P(x, y + depth, zz)) for x, zz in ((x0, z), (x1, z), (xm, z + rise))])


def block(x0, x1, yf, ze=ZC, za=ZA):
    """A stretch of the front: the rusticated base, the brick above, the string course, the cornice, the
    attic and its balustrade."""
    box3(RUSTIC, x0, yf, x1, Y1, -0.2, ZB)
    box3(BRICK, x0 + 0.3, yf + 0.3, x1 - 0.3, Y1, ZB, ze)
    box3(STONE, x0 - 0.2, yf - 0.45, x1 + 0.2, Y1, ZB, ZB + 0.9)
    box3(STONE, x0 - 0.3, yf - 0.6, x1 + 0.3, Y1, 6.6, 7.0)
    box3(STONE, x0 - 0.6, yf - 1.0, x1 + 0.6, Y1, ze - 0.9, ze + 0.5)
    box3(STONE, x0, yf + 0.2, x1, Y1, ze + 0.5, za)
    box3(STONE, x0 - 0.3, yf - 0.1, x1 + 0.3, Y1, za, za + 0.5)
    n = int((x1 - x0) / 2.4)
    for k in range(n):                                  # the balustrade's posts and its rail
        x = x0 + (x1 - x0) * (k + 0.5) / n
        box3(STONE, x - 0.35, yf - 0.05, x + 0.35, yf + 0.65, za + 0.5, za + 1.6)
    box3(STONE, x0 - 0.3, yf - 0.15, x1 + 0.3, yf + 0.8, za + 1.6, za + 2.0)


def bays(x0, x1, yf, n, skip=()):
    """The windows of n bays across x0..x1 on the face at yf, pilasters between them."""
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        box3(STONE, x - 0.55, yf + 0.05, x + 0.55, yf + 0.5, ZB + 0.9, ZC - 0.9)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        if any(a < x < b for a, b in skip):
            continue
        spec(GLASS, x, yf, 1.4, 2.0, 3.8)
        spec(GLASS, x, yf, 8.0, 1.6, 1.9)
        spec(GLASS, x, yf + 0.3, 14.4, 2.2, 4.6)
        spec(GLASS, x, yf + 0.3, 22.6, 2.0, 3.8)
        spec(GLASS, x, yf + 0.2, ZC + 1.2, 1.5, 1.8)
        if i % 2:                                       # the piano nobile's pediments, triangular and flat in turn
            pediment(STONE, x - 1.75, x + 1.75, yf - 0.25, 0.6, 19.5, 1.1)
        else:
            box3(STONE, x - 1.7, yf - 0.25, x + 1.7, yf + 0.4, 19.5, 20.1)
        box3(STONE, x - 1.55, yf - 0.2, x + 1.55, yf + 0.4, 26.9, 27.4)
        box3(STONE, x - 1.6, yf - 0.25, x + 1.6, yf + 0.4, 13.9, 14.3)


# ------------------------------------------------------------------ the palace
XC, XK = 19.0, 89.0     # the middle's half width; where the corner pavilions begin
block(-XK, -XC, Y0)
block(XC, XK, Y0)
block(-XC, XC, Y0 - 2.6, za=ZA + 1.4)
block(-X1, -XK, Y0 - 1.8, za=ZA + 2.2)
block(XK, X1, Y0 - 1.8, za=ZA + 2.2)
bays(-XK, -XC, Y0, 12)
bays(XC, XK, Y0, 12)
bays(-X1, -XK, Y0 - 1.8, 3)
bays(XK, X1, Y0 - 1.8, 3)
bays(-XC, XC, Y0 - 2.6, 5, skip=((-2.0, 2.0),))
for x in (-14.0, -5.0, 5.0, 14.0):                      # the middle's four giant columns
    q = P(x, Y0 - 4.3, ZB + 0.9)
    column(f'giant{x:.0f}', M['csStone'], q.x, q.y, q.z, (ZC - ZB - 1.8) * S, 1.05 * S, segs=16)
    box3(STONE, x - 1.6, Y0 - 5.9, x + 1.6, Y0 - 2.7, ZB, ZB + 0.9)
box3(STONE, -16.5, Y0 - 5.9, 16.5, Y0 - 2.6, ZC - 0.9, ZC + 0.6)
pediment(STONE, -17.5, 17.5, Y0 - 6.2, 3.8, ZA + 1.9, 6.8)
for x in (-8.0, 0.0, 8.0):                              # three arched doors in the base
    DOORS.append((P(x, Y0 - 2.6, 0.0).x, P(x, Y0 - 2.6, 0.0).y, P(x, Y0 - 2.6, 0.0).z, 3.6 * S, 7.2 * S, (0.0, -1.0), 'round'))
spec(GLASS, 0.0, Y0 - 2.3, 14.4, 3.0, 6.0, 'round')
hip(LEAD, -X1 + 1.0, Y0 + 1.0, X1 - 1.0, Y1, ZA + 0.3, 6.0)
cylinder('drum', M['csStone'], 10.0 * S, 7.0 * S, P(0.0, 58.0, ZA + 3.0), segs=48)
for k in range(12):
    a = 2 * math.pi * k / 12
    q = P(10.0 * math.cos(a), 58.0 + 10.0 * math.sin(a), ZA + 4.2)
    DOORS.append((q.x, q.y, q.z, 1.6 * S, 3.6 * S, (math.cos(a), math.sin(a)), 'round'))
lathe('dome', M['csLead'], [(0.0, 0.0)] + [(10.6 * S * math.cos(t), 8.5 * S * math.sin(t)) for t in [math.pi / 2 * k / 16 for k in range(17)]], P(0.0, 58.0, ZA + 9.8), segs=48, smooth=True)
cylinder('lantern', M['csStone'], 1.8 * S, 3.4 * S, P(0.0, 58.0, ZA + 17.8), segs=16)
lathe('lanternCap', M['csLead'], [(0.0, 0.0), (2.2 * S, 0.0), (1.2 * S, 1.6 * S), (0.0, 2.6 * S)], P(0.0, 58.0, ZA + 21.2), segs=16, smooth=True)

# ------------------------------------------------------------------ the gardens: the terrace, the parterres, the Margherita fountain
slab('terrace', M['csGravel'], [(x * S, y * S) for x, y in ((-140.0, 16.0), (140.0, 16.0), (140.0, Y0 - 2.0), (-140.0, Y0 - 2.0))], G - 0.003, G + 0.003, margin=0.05)
slab('avenue', M['csGravel'], [(x * S, y * S) for x, y in ((-15.0, -140.0), (15.0, -140.0), (15.0, 16.0), (-15.0, 16.0))], G - 0.003, G + 0.0042, margin=0.05)
M['csFlower'] = material('csFlower', '#d6455a', 0.7, vary='#e4a23c', vary_scale=500, bump=0.3, bump_scale=200)
FLOWERS = []
for sx in (-1, 1):                                      # the parterres: four panels a side in box hedges, a round bed in each
    for (x0, x1) in ((22.0, 47.0), (49.0, 74.0)):
        for (y0, y1) in ((-34.0, -12.0), (-10.0, 12.0)):
            a0, a1 = sorted((sx * x0, sx * x1))
            if math.hypot(max(abs(a0), abs(a1)), y0) > RC - 5.0:
                continue
            for (u0, v0, u1, v1) in ((a0, y0, a1, y0 + 0.8), (a0, y1 - 0.8, a1, y1), (a0, y0, a0 + 0.8, y1), (a1 - 0.8, y0, a1, y1)):
                box3(HEDGE, u0, v0, u1, v1, 0.0, 0.9)
            cx, cy = (a0 + a1) / 2, (y0 + y1) / 2
            ring = [(cx + 7.0 * math.cos(2 * math.pi * k / 40), cy + 7.0 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
            inner = [(cx + 6.2 * math.cos(2 * math.pi * k / 40), cy + 6.2 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
            for k in range(40):
                prism(HEDGE, [ring[k], ring[(k + 1) % 40], inner[(k + 1) % 40], inner[k]], 0.0, 0.8)
            for k in range(4):                          # the hedged diagonals from the corners to the bed
                for (px, py) in ((a0, y0), (a1, y0), (a1, y1), (a0, y1)):
                    pass
            for ring_r in (1.2, 2.6, 4.0, 5.3):
                n = int(2 * math.pi * ring_r / 1.2)
                for k in range(n):
                    t = 2 * math.pi * k / n
                    FLOWERS.append((P(cx + ring_r * math.cos(t), cy + ring_r * math.sin(t), 0.35).to_tuple(), 0.75 * S, 0.8))
            FLOWERS.append((P(cx, cy, 0.35).to_tuple(), 0.8 * S, 0.8))
blob_cloud('flowers', M['csFlower'], FLOWERS, subdivisions=1)
for sx in (-1, 1):
    cylinder(f'urn{sx}', M['csStone'], 0.9 * S, 2.2 * S, P(sx * 48.0, -11.0, 0.0), segs=12, r2=0.6 * S)
cylinder('margheritaRim', M['csStone'], 12.0 * S, 0.7 * S, P(0.0, -24.0, 0.0), segs=64)
cylinder('margherita', M['csWater'], 11.0 * S, 0.5 * S, P(0.0, -24.0, 0.28), segs=64)


def fountain(x, y, r=1.0, h=5.0):
    cylinder(f'jet{x:.0f}_{y:.0f}', M['white'], 0.28 * S * r, h * S, P(x, y, 0.6), segs=10, r2=0.06 * S)
    lathe(f'spray{x:.0f}_{y:.0f}', M['white'], [(0.0, 0.0), (1.0 * S * r, 0.35 * S), (1.5 * S * r, 1.1 * S), (0.0, 1.6 * S)], P(x, y, h + 0.2), segs=16, smooth=True)


fountain(0.0, -24.0, 1.3, 7.0)
for a in range(6):
    t = 2 * math.pi * a / 6
    fountain(6.5 * math.cos(t), -24.0 + 6.5 * math.sin(t), 0.6, 3.0)

# ------------------------------------------------------------------ the long water: canal reaches and fountain basins down the axis
REACHES = [(-40.0, -66.0), (-80.0, -108.0), (-122.0, -150.0)]
BASINS = [(-73.0, 7.0), (-115.0, 7.0)]
for k, (ya, yb) in enumerate(REACHES):
    slab(f'kerb{k}', M['csStone'], [(x * S, y * S) for x, y in ((-8.4, yb), (8.4, yb), (8.4, ya), (-8.4, ya))], G - 0.003, G + 0.55 * S, margin=0.05)
    slab(f'canal{k}', M['csWater'], [(x * S, y * S) for x, y in ((-7.0, yb), (7.0, yb), (7.0, ya - 1.2), (-7.0, ya - 1.2))], G - 0.002, G + 0.66 * S, margin=0.06)
    for x in (-3.5, 3.5):
        for j in range(2):
            y = ya - 7.0 - j * 13.0
            if y > yb + 2.0 and math.hypot(x, y) < RC - 5.0:
                fountain(x, y, 0.45, 2.4)
for k, (yc, hw) in enumerate(BASINS):
    slab(f'basinRim{k}', M['csStone'], [(x * S, y * S) for x, y in ((-15.0, yc - hw), (15.0, yc - hw), (15.0, yc + hw), (-15.0, yc + hw))], G - 0.003, G + 0.8 * S, margin=0.05)
    slab(f'basin{k}', M['csWater'], [(x * S, y * S) for x, y in ((-13.8, yc - hw + 1.2), (13.8, yc - hw + 1.2), (13.8, yc + hw - 1.2), (-13.8, yc + hw - 1.2))], G - 0.002, G + 0.92 * S, margin=0.06)
    for x in (-8.0, 0.0, 8.0):
        fountain(x, yc, 0.9 if x else 1.2, 4.0 if x else 6.5)
    for sx in (-1, 1):
        cylinder(f'basinUrn{k}{sx}', M['csStone'], 0.9 * S, 2.4 * S, P(sx * 16.5, yc, 0.0), segs=12, r2=0.6 * S)

# the holm-oak alleys either side of the water
k = 0
for sx in (-1, 1):
    for x in (23.0, 31.0):
        for j in range(11):
            y = -36.0 - j * 8.5
            if math.hypot(x, y) > RC - 6.0:
                continue
            q = P(sx * x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2), 0.0)
            tree(f'oak{k}', q.x, q.y, h=rng.uniform(8.0, 10.0) * S, r=rng.uniform(4.0, 4.8) * S, mat='leafDark')
            k += 1

for sx in (-1, 1):                                      # groves at the front corners, beyond the parterres
    for j in range(40):
        x, y = rng.uniform(48.0, 100.0), rng.uniform(-110.0, -46.0)
        if math.hypot(x, y) > RC - 6.0:
            continue
        q = P(sx * x, y, 0.0)
        tree(f'grove{sx}_{j}', q.x, q.y, h=rng.uniform(8.0, 11.0) * S, r=rng.uniform(4.0, 5.0) * S, mat='leafDark' if j % 3 else 'leaf')

SC = 1.75 * S / 0.075 * 1.5
for k in range(34):
    x, y = rng.choice(((rng.uniform(-100.0, 100.0), rng.uniform(18.0, 30.0)), (rng.uniform(-14.0, 14.0), rng.uniform(-130.0, 12.0))))
    if math.hypot(x, y) > RC - 3.0 or abs(x) < 9.5 and y < -36.0 or math.hypot(x, y + 24.0) < 13.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)

finish('brick', BRICK, M['csBrick'], smooth_sides=False)
finish('stone', STONE, M['csStone'], smooth_sides=False)
finish('rustic', RUSTIC, M['csRustic'], smooth_sides=False)
finish('lead', LEAD, M['csLead'], smooth_sides=False)
finish('hedges', HEDGE, M['csBox'], smooth_sides=False)
glazed('windows', GLASS, M['csStone'], depth=0.35 * S, bars=True)
glazed('doors', DOORS, M['csStone'], glass=M['door'], depth=0.35 * S)

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('caserta')

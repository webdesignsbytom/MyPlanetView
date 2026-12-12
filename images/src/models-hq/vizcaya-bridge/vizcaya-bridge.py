# The Vizcaya Bridge in the high-quality look (hq.py), laid out in metres and turned a little to the
# camera: the world's first transporter bridge, over the mouth of the Nervión between Portugalete and
# Getxo; its two towers, each a pair of tapering iron lattice pylons on granite piers, braced together;
# the lattice girder 45 m over the water between them, held by the fans of inclined cables from the
# towers' tops and the backstays to their anchorages; the carriage running along the girder and the
# gondola hanging from it on its trapeze of cables, carrying cars and people across just above the
# water; the quays either side with Portugalete's and Las Arenas's houses with their glazed balconies,
# the promenade's trees, a boat on the river, people.
# Run: blender -b --factory-startup -P vizcaya-bridge.py -- vizcaya-bridge-1024.png 1024 vizcaya-bridge.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
M['quay'] = masonry('nervionQuay', '#b3ab9c', '#8d8679', scale=110, rough=0.85, vary='#a69e8f')
bpy.data.objects['turf'].data.materials[0] = M['quay']
rng = random.Random(1893)
M['ironRed'] = material('vizcayaIron', '#7c3a30', 0.5, vary='#6c322a', vary_scale=40, metallic=0.3)
M['cable'] = material('vizcayaCable', '#4a3e3a', 0.45, metallic=0.5)
M['pierStone'] = ashlar('vizcayaPier', '#a8a196', '#7f786d', '#9b9488', 1.2, 0.6, 0.0128, rough=0.85)
M['river'] = material('nervion', '#3f7487', 0.22, vary='#4a8296', vary_scale=5, bump=0.06, bump_scale=40, coat=0.3)
M['foam'] = material('foam', '#d9e8ec', 0.6)
M['promenade'] = material('promenade', '#d9cfbc', 0.7, vary='#cdc2ad', vary_scale=14, bump=0.08, bump_scale=200)
M['road'] = material('quayRoad', '#6c6a68', 0.8, vary='#615f5d', vary_scale=20, bump=0.1, bump_scale=300)
M['gondolaDeck'] = material('gondolaDeck', '#5b5d61', 0.7)
M['cabin'] = material('gondolaCabin', '#e8e2d2', 0.5)
M['cabinRoof'] = material('gondolaRoof', '#2f4c66', 0.5)
M['roofTile'] = banded(material('basqueTile', '#b45c3e', 0.7, vary='#a14f35', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 300.0, strength=0.3)
M['frameWhite'] = material('miradorFrame', '#f3f1ea', 0.45)
HOUSE = [material(f'basqueHouse{k}', c, 0.85, vary=v, vary_scale=16, bump=0.08, bump_scale=200) for k, (c, v) in enumerate((
    ('#f1ece0', '#e5dfd2'), ('#e9c98f', '#ddbc82'), ('#cf7f62', '#c27257'), ('#9cb7c4', '#8faab7'), ('#efe2c3', '#e2d5b6'), ('#d8a46a', '#cb975e'), ('#b7c49a', '#aab78d')))]
CAR = [material(f'car{k}', c, 0.35, coat=0.5) for k, c in enumerate(('#c8453a', '#e9e7e2', '#2f5d8a', '#3a3a3e', '#e2b13c'))]

S = 0.0128              # metres to the tile's units
TURN = math.radians(-20.0)
TX = 80.0               # the towers' axes either side of the river's middle
QX = 72.0               # the quays' edges
QZ = 4.0                # the quays above the water
TOP = 61.0              # the towers' top
GB, GT = 45.0, 51.0     # the girder's bottom and top chords
GY = 3.2                # its two trusses either side of the middle
ANCHOR = 100.0          # the backstays' anchorages


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the river and its quays
slab('nervion', M['river'], [(-QX * S, -2.0), (QX * S, -2.0), (QX * S, 2.0), (-QX * S, 2.0)], G - 0.08, G + 0.002, margin=-0.0015)
for sx in (-1, 1):
    x0, x1 = sorted((sx * QX * S, sx * 2.0))
    slab(f'quay{sx}', M['quay'], [(x0, -2.0), (x1, -2.0), (x1, 2.0), (x0, 2.0)], G - 0.08, G + QZ * S, margin=-0.0015)
    x0, x1 = sorted((sx * (QX + 0.6) * S, sx * (QX + 10.0) * S))
    slab(f'promenade{sx}', M['promenade'], [(x0, -2.0), (x1, -2.0), (x1, 2.0), (x0, 2.0)], G + QZ * S, G + QZ * S + 0.0012, margin=0.008)
    x0, x1 = sorted((sx * (QX + 10.0) * S, sx * (QX + 17.0) * S))
    slab(f'road{sx}', M['road'], [(x0, -2.0), (x1, -2.0), (x1, 2.0), (x0, 2.0)], G + QZ * S, G + QZ * S + 0.001, margin=0.008)

# ------------------------------------------------------------------ the iron: every lattice member as one object
BAR = bmesh.new()
CAB = bmesh.new()


def member(p0, p1, t, bm=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    if d.length < 1e-6:
        return
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(BAR if bm is None else bm, size=1.0, matrix=Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((t, t, d.length, 1)))


def mP(x0, y0, z0, x1, y1, z1, t, bm=None):
    member(P(x0, y0, z0), P(x1, y1, z1), t * S, bm)


PIER_Z = QZ + 7.0
PANELS = 13


def pylon_centre(sy, t):
    """The pylon's axis: leaning in from its pier to the tower's top."""
    return Vector((0.0, sy * (8.6 - 4.0 * t), PIER_Z + (TOP - PIER_Z) * t))


def pylon_width(t):
    return 4.6 - 2.4 * t


for sx in (-1, 1):
    X = sx * TX
    for sy in (-1, 1):
        c = P(X, sy * 8.6, QZ)
        box(f'pier{sx}{sy}', M['pierStone'], (c.x, c.y, c.z + (PIER_Z - QZ) * S / 2), (7.4 * S, 7.4 * S, (PIER_Z - QZ) * S), bevel=0.002)
        box(f'pierCap{sx}{sy}', M['pierStone'], (c.x, c.y, G + (PIER_Z + 0.4) * S), (8.0 * S, 8.0 * S, 0.8 * S), bevel=0.001)
        rings = []
        for i in range(PANELS + 1):
            t = i / PANELS
            cc, w = pylon_centre(sy, t), pylon_width(t)
            rings.append([(X + cc.x + ax * w / 2, cc.y + ay * w / 2, cc.z) for ax, ay in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for a, b in zip(rings, rings[1:]):
            for k in range(4):
                j = (k + 1) % 4
                mP(*a[k], *b[k], 0.75)
                mP(*a[k], *a[j], 0.4)
                mP(*a[k], *b[j], 0.28)
                mP(*a[j], *b[k], 0.28)
        for k in range(4):
            mP(*rings[-1][k], *rings[-1][(k + 1) % 4], 0.5)
        cc = pylon_centre(sy, 1.0)
        c = P(X + cc.x, cc.y, TOP)
        box(f'pylonCap{sx}{sy}', M['ironRed'], (c.x, c.y, c.z + 0.6 * S), (3.0 * S, 3.0 * S, 1.2 * S), bevel=0.0)
        lathe(f'pylonFinial{sx}{sy}', M['ironRed'], [(0.9 * S, 0.0), (0.9 * S, 0.6 * S), (0.5 * S, 1.4 * S), (0.2 * S, 3.0 * S), (0.0, 3.4 * S)], (c.x, c.y, c.z + 1.2 * S), segs=12, smooth=True)
    # the struts and bracing between the tower's two pylons
    for i in range(PANELS + 1):
        t = i / PANELS
        z = PIER_Z + (TOP - PIER_Z) * t
        if GB - 1.0 < z < GT + 1.0:
            continue
        w = pylon_width(t)
        inner = 8.6 - 4.0 * t - w / 2
        for ex in (-1, 1):
            mP(X + ex * w / 2, -inner, z, X + ex * w / 2, inner, z, 0.45)
    for ex in (-1, 1):
        for za, zb in ((GT + 1.0, TOP), (PIER_Z + 3.0, GB - 1.0)):
            ta, tb = (za - PIER_Z) / (TOP - PIER_Z), (zb - PIER_Z) / (TOP - PIER_Z)
            ia, ib = 8.6 - 4.0 * ta - pylon_width(ta) / 2, 8.6 - 4.0 * tb - pylon_width(tb) / 2
            n = 2 if za > GT else 5
            for k in range(n):
                z0, z1 = za + (zb - za) * k / n, za + (zb - za) * (k + 1) / n
                i0, i1 = ia + (ib - ia) * k / n, ia + (ib - ia) * (k + 1) / n
                xo = X + ex * pylon_width((z0 - PIER_Z) / (TOP - PIER_Z)) / 2
                mP(xo, -i0, z0, xo, i1, z1, 0.3)
                mP(xo, i0, z0, xo, -i1, z1, 0.3)

# ------------------------------------------------------------------ the girder: two lattice trusses, braced across, through the towers
GX = TX + 6.0
NP = 34
for sy in (-1, 1):
    y = sy * GY
    mP(-GX, y, GB, GX, y, GB, 0.8)
    mP(-GX, y, GT, GX, y, GT, 0.8)
    for i in range(NP + 1):
        x = -GX + 2 * GX * i / NP
        mP(x, y, GB, x, y, GT, 0.45)
        if i < NP:
            x1 = -GX + 2 * GX * (i + 1) / NP
            if x < 0:
                mP(x, y, GT, x1, y, GB, 0.38)
            else:
                mP(x, y, GB, x1, y, GT, 0.38)
for i in range(NP + 1):
    x = -GX + 2 * GX * i / NP
    for z in (GB, GT):
        mP(x, -GY, z, x, GY, z, 0.4)
    if i < NP:
        x1 = -GX + 2 * GX * (i + 1) / NP
        mP(x, -GY, GT, x1, GY, GT, 0.22)
        mP(x, GY, GT, x1, -GY, GT, 0.22)
for sy in (-1, 1):                                       # the rails the carriage runs on, under the bottom chords
    mP(-TX + 4.0, sy * 1.4, GB - 0.3, TX - 4.0, sy * 1.4, GB - 0.3, 0.5)
    for i in range(NP + 1):
        x = -GX + 2 * GX * i / NP
        if abs(x) < TX - 3.0:
            mP(x, sy * 1.4, GB - 0.3, x, sy * GY, GB, 0.25)

# ------------------------------------------------------------------ the cables: the fans from the towers' tops, the backstays
for sx in (-1, 1):
    X = sx * TX
    for sy in (-1, 1):
        cc = pylon_centre(sy, 1.0)
        top = (X + cc.x, cc.y, TOP - 0.6)
        for k in range(1, 10):
            x = X - sx * 8.0 * k
            mP(*top, x, sy * GY, GT, 0.3, CAB)
        for k, (ax, ay) in enumerate(((ANCHOR, 8.0), (ANCHOR - 4.0, 4.0), (ANCHOR + 2.0, 11.5))):
            mP(*top, sx * ax, sy * ay, QZ + 1.2, 0.4, CAB)
    for sy in (-1, 1):                                   # the anchorages
        for ax, ay in ((ANCHOR, 8.0), (ANCHOR - 4.0, 4.0), (ANCHOR + 2.0, 11.5)):
            c = P(sx * ax, sy * ay, QZ)
            box(f'anchor{sx}{sy}{ax}', M['pierStone'], (c.x, c.y, c.z + 0.8 * S), (3.2 * S, 3.2 * S, 1.6 * S), bevel=0.001)

# ------------------------------------------------------------------ the carriage and the gondola on its trapeze of cables
GXC = -22.0
DZ = QZ + 0.6            # the gondola's deck, level with the quays
box('carriage', M['ironRed'], P(GXC, 0.0, GB - 1.6), (16.0 * S, 3.6 * S, 1.6 * S), bevel=0.001)
for k in range(8):
    for sy in (-1, 1):
        cylinder(f'carriageWheel{k}{sy}', M['cable'], 0.5 * S, 0.4 * S, P(GXC - 7.0 + k * 2.0, sy * 1.4, GB - 0.9), segs=10)
box('gondolaDeck', M['gondolaDeck'], P(GXC, 0.0, DZ - 0.35), (24.0 * S, 10.0 * S, 0.7 * S), bevel=0.001)
box('gondolaRim', M['ironRed'], P(GXC, 0.0, DZ - 0.9), (24.4 * S, 10.4 * S, 0.5 * S), bevel=0.0)
HZ = DZ + 5.4            # the frame over the gondola where the cables hold it
for sy in (-1, 1):
    mP(GXC - 12.0, sy * 5.0, HZ, GXC + 12.0, sy * 5.0, HZ, 0.6)
    for k in range(5):
        x = GXC - 12.0 + 6.0 * k
        mP(x, sy * 5.0, DZ, x, sy * 5.0, HZ, 0.45)
for k in range(5):
    x = GXC - 12.0 + 6.0 * k
    mP(x, -5.0, HZ, x, 5.0, HZ, 0.4)
for k in range(9):                                       # the trapeze: cables fanning from the carriage to the frame
    xt = GXC - 7.5 + 15.0 * k / 8
    xb = GXC - 12.0 + 24.0 * k / 8
    for sy in (-1, 1):
        mP(xt, sy * 1.6, GB - 2.4, xb, sy * 5.0, HZ, 0.26, CAB)
CABIN_WIN = []
for sy in (-1, 1):                                       # the passengers' cabins along both sides
    yc = sy * 3.9
    box(f'cabin{sy}', M['cabin'], P(GXC, yc, DZ + 1.3), (20.0 * S, 2.2 * S, 2.6 * S), bevel=0.001)
    box(f'cabinRoof{sy}', M['cabinRoof'], P(GXC, yc, DZ + 2.75), (21.0 * S, 2.8 * S, 0.3 * S), bevel=0.001)
    for k in range(9):
        c = P(GXC - 8.8 + k * 2.2, yc + sy * 1.1, 0)
        CABIN_WIN.append((c.x, c.y, G + (DZ + 1.0) * S, 1.4 * S, 1.2 * S, (0, sy), 'rect'))
    for ex in (-1, 1):
        c = P(GXC + ex * 10.0, yc, 0)
        CABIN_WIN.append((c.x, c.y, G + (DZ + 1.0) * S, 1.2 * S, 1.2 * S, (ex, 0), 'rect'))
glazed('cabinWindows', CABIN_WIN, M['cabinRoof'], depth=0.12 * S, bars=False)


def car(name, x, y, z, ang, mat):
    m = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(ang, 4, 'Z')
    box_m(name + 'Body', mat, m @ Matrix.Translation((0, 0, 0.6 * S)), (4.2 * S, 1.8 * S, 0.8 * S), bevel=0.0)
    box_m(name + 'Top', mat, m @ Matrix.Translation((-0.2 * S, 0, 1.3 * S)), (2.4 * S, 1.6 * S, 0.7 * S), bevel=0.0)
    box_m(name + 'Glass', M['glass'], m @ Matrix.Translation((-0.2 * S, 0, 1.3 * S)), (2.2 * S, 1.66 * S, 0.5 * S), bevel=0.0)
    for wx in (-1.3, 1.3):
        for wy in (-0.85, 0.85):
            cylinder(name + f'Wheel{wx}{wy}', M['shadow'], 0.36 * S, 0.3 * S, (0, 0, 0), segs=10,
                     matrix=m @ Matrix.Translation((wx * S, wy * S - 0.15 * S, 0.36 * S)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))


for k, (x, y) in enumerate(((GXC - 6.0, -1.2), (GXC, 1.2), (GXC + 6.0, -1.2))):
    car(f'gondolaCar{k}', x, y, DZ, 0.0, CAR[k])
for k in range(5):
    c = P(GXC - 9.0 + k * 4.4, (-1) ** k * 2.4, DZ)
    person(f'gondolaPerson{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[k], z=c.z, scale=0.45)

# ------------------------------------------------------------------ the gondola's landing stages and their huts
for sx in (-1, 1):
    x0, x1 = sorted((sx * (QX - 1.0) * S, sx * (QX + 0.6) * S))
    box(f'landingEdge{sx}', M['ironRed'], ((x0 + x1) / 2, 0.0, G + (QZ + 0.3) * S), (x1 - x0, 11.0 * S, 0.6 * S), bevel=0.0)
    for sy in (-1, 1):
        c = P(sx * (QX + 5.0), sy * 9.0, QZ)
        box(f'stationHut{sx}{sy}', M['cabin'], (c.x, c.y, c.z + 1.6 * S), (5.0 * S, 4.0 * S, 3.2 * S), bevel=0.001)
        hip_roof(f'stationHutRoof{sx}{sy}', M['cabinRoof'], c.x, c.y, c.z + 3.2 * S, 5.6 * S, 4.6 * S, 1.4 * S, over=0.002)
        c = P(sx * (QX + 2.49), sy * 9.0, 0)
        glazed(f'stationHutWindow{sx}{sy}', [(c.x, c.y, G + (QZ + 1.0) * S, 1.6 * S, 1.4 * S, (-sx, 0), 'rect')], M['frameWhite'], depth=0.1 * S, bars=False)

# ------------------------------------------------------------------ the towns: Portugalete on the left bank, Las Arenas on the right
R_EDGE = 1.43
WIN, MIR, DOORS = [], [], []
HOUSES = []
k = 0
for sx in (-1, 1):
    y = -110.0
    while y < 110.0:
        d = rng.uniform(11.0, 16.0)
        y0, y1 = y + 0.4, y + d - 0.4
        x0 = QX + 18.0
        floors = rng.choice((4, 4, 5, 5, 6))
        depth = rng.uniform(12.0, 18.0)
        x1 = x0 + depth
        corners = [(sx * xx * S, yy * S) for xx in (x0, x1) for yy in (y0, y1)]
        if max(math.hypot(*c) for c in corners) > R_EDGE - 0.03:
            # a narrower house where the base's edge curves in
            while x1 > x0 + 7.0 and max(math.hypot(sx * x1 * S, yy * S) for yy in (y0, y1)) > R_EDGE - 0.03:
                x1 -= 1.0
            if max(math.hypot(sx * x1 * S, yy * S) for yy in (y0, y1)) > R_EDGE - 0.03:
                y += d
                continue
            floors = min(floors, 4)
        h = floors * 3.1 + 1.0
        xa, xb = sorted((sx * x0, sx * x1))
        HOUSES.append((xa - 1.5, xb + 1.5, y0 - 1.5, y1 + 1.5))
        c = P((xa + xb) / 2, (y0 + y1) / 2, QZ)
        mat = HOUSE[k % len(HOUSE)]
        box(f'house{k}', mat, (c.x, c.y, c.z + h * S / 2), ((xb - xa) * S, (y1 - y0) * S, h * S), bevel=0.0015)
        hip_roof(f'houseRoof{k}', M['roofTile'], c.x, c.y, c.z + h * S, (xb - xa + 1.2) * S, (y1 - y0 + 1.2) * S, 3.0 * S, over=0.002)
        box(f'houseCornice{k}', M['frameWhite'], (c.x, c.y, c.z + (h - 0.3) * S), ((xb - xa + 0.5) * S, (y1 - y0 + 0.5) * S, 0.6 * S), bevel=0.0)
        fx = sx * x0                                     # the front, facing the river
        n = max(2, int((y1 - y0) / 3.2))
        for f in range(floors):
            for i in range(n):
                yy = y0 + (y1 - y0) * (i + 0.5) / n
                if f == 0:
                    if i == n // 2:
                        DOORS.append((fx * S - sx * 0.0005, yy * S, G + QZ * S, 1.6 * S, 2.6 * S, (-sx, 0), 'rect'))
                    continue
                if i == n // 2 and n >= 3:
                    continue
                WIN.append((fx * S - sx * 0.0005, yy * S, G + (QZ + 1.0 + f * 3.1 + 0.6) * S, 1.2 * S, 1.8 * S, (-sx, 0), 'rect'))
        if n >= 3:                                       # the glazed balconies up the middle (miradores)
            yy = (y0 + y1) / 2
            for f in range(1, floors):
                c2 = P(fx - sx * 0.8, yy, QZ + 1.0 + f * 3.1 + 0.2)
                box(f'mirador{k}_{f}', M['frameWhite'], (c2.x, c2.y, c2.z + 1.3 * S), (1.6 * S, 3.0 * S, 2.6 * S), bevel=0.0)
                MIR.append((c2.x - sx * 0.8 * S - sx * 0.0004, c2.y, c2.z + 0.5 * S, 2.6 * S, 1.6 * S, (-sx, 0), 'rect'))
        m = max(2, int((xb - xa) / 3.4))                 # the sides, seen down the streets
        for side in (-1, 1):
            yy = y0 if side < 0 else y1
            for f in range(1, floors):
                for i in range(m):
                    xx = xa + (xb - xa) * (i + 0.5) / m
                    WIN.append((xx * S, yy * S + side * 0.0005, G + (QZ + 1.0 + f * 3.1 + 0.6) * S, 1.1 * S, 1.7 * S, (0, side), 'rect'))
        k += 1
        y += d
glazed('houseWindows', WIN, M['frameWhite'], depth=0.25 * S)
glazed('miradorGlass', MIR, M['frameWhite'], depth=0.12 * S)
glazed('houseDoors', DOORS, M['frameWhite'], glass=M['door'], depth=0.3 * S, bars=False)

# ------------------------------------------------------------------ the promenades' trees, the road's cars, a boat on the river, people
for sx in (-1, 1):
    for k in range(16):
        y = -100.0 + k * 13.0
        x = sx * (QX + 7.0)
        if math.hypot(x * S, y * S) > 1.36 or abs(y) < 14.0 or abs(abs(y) - 9.0) < 5.0:
            continue
        c = P(x, y, QZ)
        tree(f'promenadeTree{sx}{k}', c.x, c.y, h=0.1, r=0.03, z=c.z)
    for k in range(4):
        y = rng.uniform(-70.0, 70.0)
        car(f'roadCar{sx}{k}', sx * (QX + 13.5 + (1.7 if k % 2 else -1.7)), y, QZ, math.pi / 2, CAR[(k + 2) % len(CAR)])
    for k in range(9):
        c = P(sx * rng.uniform(QX + 1.5, QX + 9.0), rng.uniform(-80.0, 80.0), QZ)
        if math.hypot(c.x, c.y) > 1.36:
            continue
        person(f'quayPerson{sx}{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.45)

blobs, blobs2 = [], []                                   # gardens where the bank curves in past the houses
for k in range(4000):
    x, y = rng.uniform(QX + 18.5, 115.0) * rng.choice((-1, 1)), rng.uniform(-115.0, 115.0)
    if math.hypot(x * S, y * S) > 1.4 or any(a <= x <= b and c <= y <= d for a, b, c, d in HOUSES) or rng.random() > 0.3:
        continue
    r = rng.uniform(2.2, 3.4)
    (blobs if rng.random() < 0.6 else blobs2).append(((x * S, y * S, G + (QZ + r * 0.85) * S), r * S, 0.95))
blob_cloud('gardenTrees', M['leaf'], blobs)
blob_cloud('gardenTreesDark', M['leafDark'], blobs2)

BX, BY = 30.0, -62.0                                     # a motor launch heading up river
m = Matrix.Translation(P(BX, BY, 0.0)) @ Matrix.Rotation(math.radians(96.0), 4, 'Z')
bm = bmesh.new()
hull = [(-6.0, -1.6), (4.0, -1.6), (7.0, 0.0), (4.0, 1.6), (-6.0, 1.6)]
add_prism(bm, [bm.verts.new((x * S, y * S, -0.6 * S)) for x, y in hull], [bm.verts.new((x * S * 1.04, y * S * 1.12, 1.2 * S)) for x, y in hull])
bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
finish('launchHull', bm, M['white'], smooth_sides=False)
box_m('launchCabin', M['cabinRoof'], m @ Matrix.Translation((-1.0 * S, 0, 2.2 * S)), (5.0 * S, 2.4 * S, 2.0 * S), bevel=0.0)
box_m('launchStripe', M['red'], m @ Matrix.Translation((0.0, 0, 0.9 * S)), (11.0 * S, 3.4 * S, 0.3 * S), bevel=0.0)

for k, dx in enumerate((-1.0, 1.0)):
    slab(f'wake{k}', M['foam'], [(P(BX + px, BY + py, 0).x, P(BX + px, BY + py, 0).y) for px, py in ((dx * 1.2, -6.0), (dx * 1.8, -6.0), (dx * 5.2, -30.0), (dx * 4.4, -30.0))], G + 0.0021, G + 0.0024, margin=0.02)
for k, (bx, by, ang) in enumerate(((-QX + 3.0, -40.0, 90.0), (-QX + 3.0, 52.0, 90.0), (QX - 3.0, -50.0, -90.0), (QX - 3.0, 34.0, -90.0))):
    m = Matrix.Translation(P(bx, by, 0.0)) @ Matrix.Rotation(math.radians(ang), 4, 'Z')
    bm = bmesh.new()
    hull = [(-4.5, -1.3), (3.0, -1.3), (5.2, 0.0), (3.0, 1.3), (-4.5, 1.3)]
    add_prism(bm, [bm.verts.new((x * S, y * S, -0.5 * S)) for x, y in hull], [bm.verts.new((x * S * 1.04, y * S * 1.12, 1.0 * S)) for x, y in hull])
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    finish(f'mooredHull{k}', bm, (M['white'], M['blue'], M['white'], M['red'])[k], smooth_sides=False)
    box_m(f'mooredDeck{k}', M['wood'], m @ Matrix.Translation((-0.4 * S, 0, 1.05 * S)), (7.0 * S, 2.2 * S, 0.12 * S), bevel=0.0)
    if k % 2 == 0:
        cylinder(f'mooredMast{k}', M['white'], 0.12 * S, 9.0 * S, (0, 0, 1.0 * S), segs=8, matrix=m)
    else:
        box_m(f'mooredCabin{k}', M['white'], m @ Matrix.Translation((-1.0 * S, 0, 1.8 * S)), (3.0 * S, 2.0 * S, 1.4 * S), bevel=0.0)
YX, YY = -28.0, 46.0                                     # a yacht under sail
m = Matrix.Translation(P(YX, YY, 0.0)) @ Matrix.Rotation(math.radians(70.0), 4, 'Z')
bm = bmesh.new()
hull = [(-5.0, -1.5), (3.0, -1.5), (6.0, 0.0), (3.0, 1.5), (-5.0, 1.5)]
add_prism(bm, [bm.verts.new((x * S, y * S, -0.5 * S)) for x, y in hull], [bm.verts.new((x * S * 1.04, y * S * 1.12, 1.1 * S)) for x, y in hull])
bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
finish('yachtHull', bm, M['white'], smooth_sides=False)
cylinder('yachtMast', M['white'], 0.12 * S, 13.0 * S, (0, 0, 1.0 * S), segs=8, matrix=m @ Matrix.Translation((0.8 * S, 0, 0)))
bm = bmesh.new()
for tri in (((0.6, 2.0), (0.6, 13.6), (-4.6, 2.0)), ((1.0, 2.6), (1.0, 12.4), (5.4, 1.6))):
    add_prism(bm, [bm.verts.new((x * S, -0.05 * S, z * S)) for x, z in tri], [bm.verts.new((x * S, 0.05 * S, z * S)) for x, z in tri])
bmesh.ops.transform(bm, matrix=m @ Matrix.Rotation(math.radians(-12.0), 4, 'Z'), verts=bm.verts)
finish('yachtSails', bm, M['white'], smooth_sides=False)

for name, bm_ in (('ironwork', BAR), ('cables', CAB)):
    finish(name, bm_, M['ironRed'] if name == 'ironwork' else M['cable'], smooth_sides=False)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('vizcaya-bridge')

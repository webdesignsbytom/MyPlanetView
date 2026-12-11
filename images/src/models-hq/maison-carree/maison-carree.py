# The Maison Carrée at Nîmes in the high-quality look (hq.py), laid out in metres: the Roman temple of
# warm limestone on its tall podium, the stair of fifteen steps between the podium's cheeks; six fluted
# Corinthian columns across the front and a porch three columns deep, then the cella with its great door
# and twenty half-columns along its walls; the architrave, the frieze, the cornice on its modillions; the
# pediments and the tiled roof; round it the pale grey paving of the square, a few plane trees, and people.
# Run: blender -b --factory-startup -P maison-carree.py -- maison-carree-1024.png 1024 maison-carree.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(16)
S = 0.068               # metres to the tile's units
CY0 = 0.6               # the temple's middle, moved a little back
RC = 1.48 / S

M['mcStone'] = cavity(material('mcStone', '#e7d4ad', 0.78, vary='#d9c398', vary_scale=14, bump=0.25, bump_scale=160), 0.02, 0.45)
M['mcWall'] = cavity(ashlar('mcWall', '#e5d1a8', '#cdb88e', '#d8c296', 1.25, 0.56, S), 0.02, 0.5)
M['mcCarve'] = cavity(material('mcCarve', '#dcc79d', 0.85, vary='#cbb489', vary_scale=40, bump=0.9, bump_scale=900), 0.01, 0.4)
M['mcRoof'] = banded(material('mcRoof', '#b9654a', 0.7, vary='#a45640', vary_scale=10, bump=0.1, bump_scale=200), 'Y', 1.0 / (0.55 * S), strength=0.6)
M['mcPave'] = ashlar('mcPave', '#c6c3bc', '#b3afa7', '#bdb9b1', 2.4, 1.6, S, rough=0.75)
M['mcDoor'] = material('mcDoor', '#5b4129', 0.6, vary='#4a3420', vary_scale=40, bump=0.2, bump_scale=200)
M['mcPlane'] = material('mcPlane', '#6c9a45', 0.8, vary='#7ea955', vary_scale=14, bump=0.4, bump_scale=90)
M['mcBark'] = material('mcBark', '#a49a84', 0.8, vary='#7f7764', vary_scale=20, bump=0.3, bump_scale=120)
bpy.data.objects['turf'].data.materials[0] = M['mcPave']


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


BEFORE = set(bpy.data.objects)
STONE, WALL, COLS, CAPS, CARVE = (bmesh.new() for _ in range(5))


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def prism_y(bm, y0, y1, prof):
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in prof], [bm.verts.new(P(x, y1, z)) for x, z in prof])


def ring(bm, x, y, z, r, segs=24):
    return [bm.verts.new(P(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z)) for k in range(segs)]


def lathe_into(bm, x, y, z0, prof, segs=24):
    rings = [ring(bm, x, y, z0 + z, r, segs) for r, z in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def corinthian(x, y, z0, h, r):
    """A fluted Corinthian column: the Attic base, a swelling shaft of twenty flutes, the bell of its
    capital with two rows of acanthus leaves and the corner volutes, and the abacus."""
    box3(STONE, x - 1.35 * r, y - 1.35 * r, x + 1.35 * r, y + 1.35 * r, z0, z0 + 0.22)
    lathe_into(STONE, x, y, z0 + 0.22, [(1.3 * r, 0.0), (1.32 * r, 0.12), (1.22 * r, 0.24), (1.08 * r, 0.3), (1.12 * r, 0.4), (1.02 * r, 0.5), (1.0 * r, 0.52)])
    zs, zc = z0 + 0.72, z0 + h - 1.25
    rings = []
    for t in (0.0, 0.15, 0.35, 0.55, 0.75, 0.92, 1.0):
        rr = r * (1.0 - 0.13 * t + 0.03 * math.sin(math.pi * t))
        rings.append([COLS.verts.new(P(x + rr * (1.0 if k % 2 == 0 else 0.9) * math.cos(2 * math.pi * k / 40),
                                         y + rr * (1.0 if k % 2 == 0 else 0.9) * math.sin(2 * math.pi * k / 40), zs + (zc - zs) * t)) for k in range(40)])
    for a, b in zip(rings, rings[1:]):
        for k in range(40):
            j = (k + 1) % 40
            COLS.faces.new((a[k], a[j], b[j], b[k]))
    COLS.faces.new(list(reversed(rings[0])))
    COLS.faces.new(rings[-1])
    lathe_into(STONE, x, y, zs - 0.2, [(1.0 * r, 0.0), (0.98 * r, 0.2)])
    rt = 0.87 * r
    lathe_into(CAPS, x, y, zc, [(rt * 1.06, 0.0), (rt * 1.06, 0.08), (rt, 0.1), (rt * 1.08, 0.5), (rt * 1.25, 0.95), (rt * 1.3, 1.05)])
    for row, (zr, out, n, ph) in enumerate(((0.28, 1.08, 8, 0.0), (0.62, 1.2, 8, math.pi / 8))):
        for k in range(n):
            a = ph + 2 * math.pi * k / n
            c = P(x + rt * out * math.cos(a), y + rt * out * math.sin(a), zc + zr)
            m = Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-0.35, 4, 'Y') @ Matrix.Diagonal((0.12 * S, 0.17 * S, 0.3 * S, 1))
            bmesh.ops.create_icosphere(CARVE, subdivisions=1, radius=1.0, matrix=m)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        c = P(x + rt * 1.48 * math.cos(a), y + rt * 1.48 * math.sin(a), zc + 0.93)
        bmesh.ops.create_icosphere(CARVE, subdivisions=1, radius=0.13 * S, matrix=Matrix.Translation(c))
    w = rt * 1.6
    zt = zc + 1.05
    pts = []
    for k in range(4):                                                       # the abacus, its sides hollowed
        a0 = math.pi / 2 * k
        for t in (-1.0, -0.5, 0.0, 0.5, 1.0):
            sag = 0.18 * w * (1.0 - t * t) if abs(t) < 1.0 else 0.0
            u, v = w - sag, t * w
            ca, sa = math.cos(a0), math.sin(a0)
            pts.append((x + u * ca - v * sa, y + u * sa + v * ca))
        pts.pop()
    add_prism(CAPS, [CAPS.verts.new(P(px, py, zt)) for px, py in pts], [CAPS.verts.new(P(px, py, zt + 0.2)) for px, py in pts])


# ------------------------------------------------------------------ the podium and its stair
XP, YP0, YP1 = 6.85, -10.9, 13.6
ZP = 2.85
box3(STONE, -XP - 0.25, YP0, XP + 0.25, YP1 + 0.25, -0.2, 0.45)
box3(WALL, -XP, YP0, XP, YP1, 0.45, ZP - 0.3)
box3(STONE, -XP - 0.22, YP0 + 0.01, XP + 0.22, YP1 + 0.22, ZP - 0.3, ZP)
YS = -15.4
for sx in (-1, 1):                                                           # the stair's cheeks
    x0, x1 = sorted((sx * XP, sx * 5.4))
    box3(STONE, x0 - 0.25, YS - 0.25, x1 + 0.25, YP0, -0.2, 0.45)
    box3(WALL, x0, YS, x1, YP0, 0.45, ZP - 0.3)
    box3(STONE, x0 - 0.22, YS - 0.22, x1 + 0.22, YP0, ZP - 0.3, ZP)
N = 15
pts = [(YP0, 0.0), (YS, 0.0)]
for i in range(N):
    yy = YS + (YP0 - YS) * i / N
    pts += [(yy, ZP * (i + 1) / N), (yy + (YP0 - YS) / N, ZP * (i + 1) / N)]
add_prism(STONE, [STONE.verts.new(P(-5.4, y, z)) for y, z in pts], [STONE.verts.new(P(5.4, y, z)) for y, z in pts])

# ------------------------------------------------------------------ the columns
CH, CR = 9.0, 0.46
SIDE = [12.85 - 2.3 * (10 - k) for k in range(11)]                         # eleven along each flank
for y in SIDE:
    for sx in (-1, 1):
        corinthian(sx * 6.0, y, ZP, CH, CR)
for x in (-3.6, -1.2, 1.2, 3.6):
    corinthian(x, SIDE[0], ZP, CH, CR)
    corinthian(x, SIDE[-1], ZP, CH, CR)
ZA = ZP + CH

# ------------------------------------------------------------------ the cella and its door
YC0 = SIDE[2] + 1.5
box3(WALL, -5.75, YC0, 5.75, SIDE[-1] - 0.2, ZP, ZA)
box3(STONE, -5.95, YC0 - 0.2, 5.95, SIDE[-1], ZA - 0.5, ZA)
DOOR_W, DOOR_H = 3.5, 7.0
box3(STONE, -DOOR_W / 2 - 0.55, YC0 - 0.25, DOOR_W / 2 + 0.55, YC0 + 0.01, ZP, ZP + DOOR_H + 0.55)
box('door', M['mcDoor'], P(0.0, YC0 - 0.255, ZP + DOOR_H / 2), (DOOR_W * S, 0.12 * S, DOOR_H * S), bevel=0)
for i in range(2):
    for j in range(4):
        box(f'doorPanel{i}{j}', M['mcDoor'], P(-0.85 + 1.7 * i, YC0 - 0.33, ZP + 0.9 + 1.6 * j + 0.5), (1.3 * S, 0.08 * S, 1.3 * S), bevel=0.002)

# ------------------------------------------------------------------ the entablature, the pediments, the roof
XE, YE0, YE1 = 6.0 + CR * 1.25, SIDE[0] - CR * 1.25, SIDE[-1] + CR * 1.25
ZF, ZC, ZT = ZA + 0.8, ZA + 1.6, ZA + 2.45
box3(STONE, -XE, YE0, XE, YE1, ZA, ZA + 0.38)
box3(STONE, -XE - 0.06, YE0 - 0.06, XE + 0.06, YE1 + 0.06, ZA + 0.38, ZF)
box3(CARVE, -XE + 0.02, YE0 + 0.02, XE - 0.02, YE1 - 0.02, ZF, ZC)
box3(STONE, -XE - 0.15, YE0 - 0.15, XE + 0.15, YE1 + 0.15, ZC, ZC + 0.25)
box3(STONE, -XE - 0.75, YE0 - 0.75, XE + 0.75, YE1 + 0.75, ZC + 0.5, ZT)
MOD = []
for k in range(int((YE1 - YE0) / 0.7) + 1):                                 # the modillions under the cornice
    y = YE0 - 0.4 + (YE1 - YE0 + 0.8) * k / int((YE1 - YE0) / 0.7)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (XE + 0.1), sx * (XE + 0.7)))
        box3(STONE, x0, y - 0.14, x1, y + 0.14, ZC + 0.25, ZC + 0.5)
for k in range(int(2 * XE / 0.7) + 1):
    x = -XE - 0.4 + (2 * XE + 0.8) * k / int(2 * XE / 0.7)
    for yy, s in ((YE0, -1), (YE1, 1)):
        y0, y1 = sorted((yy + s * 0.1, yy + s * 0.7))
        box3(STONE, x - 0.14, y0, x + 0.14, y1, ZC + 0.25, ZC + 0.5)
RISE = 3.3
for yy, s in ((YE0, -1), (YE1, 1)):
    y0, y1 = sorted((yy - s * 0.3, yy + s * 0.25))
    prism_y(WALL, y0, y1, [(-XE + 0.3, ZT), (XE - 0.3, ZT), (0.0, ZT + RISE - 0.3)])
    y0, y1 = sorted((yy - s * 0.5, yy + s * 0.75))
    prism_y(STONE, y0, y1, [(-XE - 0.75, ZT - 0.02), (0.0, ZT + RISE + 0.05), (XE + 0.75, ZT - 0.02), (XE + 0.75, ZT + 0.5), (0.0, ZT + RISE + 0.6), (-XE - 0.75, ZT + 0.5)])
    for k in range(13):                                                     # the raking cornice's modillions
        t = (k + 0.5) / 13
        x = -XE + 2 * XE * t
        z = ZT + RISE * (1.0 - abs(2 * t - 1.0)) - 0.25
        if abs(x) < XE - 0.6:
            y0, y1 = sorted((yy + s * 0.25, yy + s * 0.65))
            box3(STONE, x - 0.12, y0, x + 0.12, y1, z - 0.2, z + 0.1)
roof = bmesh.new()
prism_y(roof, YE0 - 0.5, YE1 + 0.5, [(-XE - 0.65, ZT + 0.48), (XE + 0.65, ZT + 0.48), (0.0, ZT + RISE + 0.55)])
finish('roof', roof, M['mcRoof'], smooth_sides=False)
RIBS = bmesh.new()
for sx in (-1, 1):                                                          # the cover tiles' ribs down the slopes
    for k in range(int((YE1 - YE0 + 1.0) / 0.55)):
        y = YE0 - 0.4 + 0.55 * k
        a = Vector((0.0, y, ZT + RISE + 0.5))
        b = Vector((sx * (XE + 0.6), y, ZT + 0.5))
        d = (b - a).normalized()
        nrm = Vector((sx * (RISE + 0.05), 0.0, XE + 0.65)).normalized()
        side = Vector((0.0, 0.09, 0.0))
        quad = [a - side, b - side, b + side, a + side]
        add_prism(RIBS, [RIBS.verts.new(P(*v)) for v in quad], [RIBS.verts.new(P(*(v + nrm * 0.11))) for v in quad])
finish('roofRibs', RIBS, M['mcRoof'], smooth_sides=False)
box('ridge', M['mcRoof'], P(0.0, (YE0 + YE1) / 2, ZT + RISE + 0.6), (0.5 * S, (YE1 - YE0 + 1.0) * S, 0.25 * S), bevel=0.003)
for yy in (YE0 - 0.5, YE1 + 0.5):                                           # acroteria
    for x, z in ((0.0, ZT + RISE + 0.6), (-XE - 0.55, ZT + 0.5), (XE + 0.55, ZT + 0.5)):
        box3(STONE, x - 0.35, yy - 0.25, x + 0.35, yy + 0.25, z, z + 0.7)

# ------------------------------------------------------------------ the square: plane trees, benches, people
TREES = [(-15.5, 7.0), (15.5, 8.0), (-11.0, 15.5), (11.5, 16.0), (16.0, -4.0)]
CROWNS = []
for k, (x, y) in enumerate(TREES):
    if rad(x, y) > RC - 3.0:
        continue
    h = rng.uniform(7.5, 9.0)
    cylinder(f'plane{k}', M['mcBark'], 0.32 * S, h * 0.7 * S, P(x, y, 0.0), segs=10, r2=0.22 * S)
    cylinder(f'planeGuard{k}', M['steel'], 0.9 * S, 0.06 * S, P(x, y, 0.0), segs=20)
    for j in range(11):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.0, 2.4)
        CROWNS.append((P(x + d * math.cos(a), y + d * math.sin(a), h * 0.72 + rng.uniform(0.4, 2.8)).to_tuple(), rng.uniform(1.5, 2.1) * S, 0.8))
blob_cloud('planes', M['mcPlane'], CROWNS)
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(80):
    zone = rng.random()
    if zone < 0.08:
        x, y = rng.uniform(-4.6, 4.6), rng.uniform(-15.0, -11.2)
        z = ZP * min(1.0, max(0.0, (y - YS) / (YP0 - YS)))
        z = math.floor(z / (ZP / N)) * ZP / N
    elif zone < 0.14:
        x, y, z = rng.uniform(-4.5, 4.5), rng.uniform(-9.6, -7.0), ZP
    else:
        x, y, z = rng.uniform(-20.0, 20.0), rng.uniform(-21.0, 21.0), 0.0
        if abs(x) < 8.0 and -16.5 < y < 14.5:
            continue
    if rad(x, y) > RC - 2.0 or any(math.hypot(x - a, y - b) < 1.6 for a, b in TREES):
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)
    k += 1
    if k >= 26:
        break

finish('stone', STONE, M['mcStone'], smooth_sides=False)
finish('walls', WALL, M['mcWall'], smooth_sides=False)
finish('columns', COLS, M['mcStone'], smooth_sides=False)
finish('capitals', CAPS, M['mcStone'], smooth_sides=False)
finish('carving', CARVE, M['mcCarve'], smooth_all=True)

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('maison-carree')

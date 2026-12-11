# Fort Jesus in the high-quality look (hq.py), laid out in metres with the ocean to the south-east: the
# Portuguese fort at the harbour mouth of Mombasa, its thick ochre coral-stone walls round a square
# body with an arrowhead bastion at each corner, the parapets with their embrasures and the old iron
# cannons on their carriages on the bastions, the gatehouse on the landward side with its arched
# gate; in the courtyard the long white museum with its arcade, the Omani House, the ruined walls of
# the church, the cistern and a baobab; the coral cliff below the seaward bastions and the Indian
# Ocean; outside, palms and trees on the lawn, the road and a few of the Old Town's white houses;
# people.
# Run: blender -b --factory-startup -P fort-jesus.py -- fort-jesus-1024.png 1024 fort-jesus.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material, TURF

setup(top='grass')
rng = random.Random(1593)
S = 0.024
TURN = math.radians(-10.0)
R_EDGE = PLINTH_R - 0.04
SEA = G + 0.003

M['coral'] = cavity(ashlar('coralStone', '#c79a5f', '#a47b4a', '#b58a55', 0.9, 0.42, S, rough=0.9), 0.03, 0.38)
M['coralTop'] = material('coralTop', '#c2965c', 0.9, vary='#ad8350', vary_scale=10, bump=0.3, bump_scale=160)
M['coralTrim'] = cavity(material('coralTrim', '#d6ad74', 0.85, vary='#c79f68', vary_scale=20, bump=0.2, bump_scale=200), 0.02, 0.45)
M['cliff'] = layered('coralCliff', ['#9c8462', '#8a7354', '#a99070', '#7c6749'], scale=7.0, distortion=7.0, bump=1.0, bump_scale=36.0, axis='Z')
M['sail'] = material('dhowSail', '#eee5cc', 0.8, vary='#e2d8bc', vary_scale=12, sss=0.05)
M['ocean'] = material('indianOcean', '#1f8aa6', 0.06, vary='#2a9cb5', vary_scale=3, coat=0.7, bump=0.12, bump_scale=40)
M['lawn'] = material('mombasaLawn', '#86a748', 0.85, vary='#759740', vary_scale=6, bump=0.2, bump_scale=200)
M['sand'] = material('mombasaSand', '#d8c49a', 0.9, vary='#cbb68b', vary_scale=20, bump=0.15, bump_scale=300)
M['court'] = material('fortCourt', '#cdb58a', 0.9, vary='#c0a87e', vary_scale=24, bump=0.2, bump_scale=300)
M['white'] = material('swahiliWhite', '#f1ede4', 0.85, vary='#e5e0d4', vary_scale=14, bump=0.07, bump_scale=220)
M['carriage'] = wood_material('cannonCarriage', '#6e4a2c', '#4d3119')
M['baobab'] = material('baobabBark', '#9a8a7a', 0.85, vary='#8a7a6a', vary_scale=10, bump=0.4, bump_scale=120)
M['palm'] = material('palmTrunk', '#8a7458', 0.85, vary='#7a6448', vary_scale=30, bump=0.4, bump_scale=200)
M['frond'] = material('palmFrond', '#4f8a32', 0.7, vary='#5f9a3a', vary_scale=20, sss=0.1)
M['road'] = material('mombasaRoad', '#6d6b67', 0.8, vary='#64625e', vary_scale=30, bump=0.1, bump_scale=300)
M['frame'] = material('swahiliFrame', '#f3efe6', 0.5)
M['doorWood'] = material('swahiliDoor', '#5c3a22', 0.6, vary='#4e3019', vary_scale=40, bump=0.2, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['lawn']


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the land on its coral ridge, the cliff, the ocean
LH = 6.0                                       # the land's level
FX, FY = -4.0, 4.0                             # the fort's middle


def coast(x, y):
    return 0.6 * x - 0.8 * y                    # distance towards the ocean, to the south-east


def land_m(x, y):
    c = coast(x, y)
    cl = smooth((c - 43.0) / 2.2)               # the coral cliff, then a strip of sand at its foot
    return LH * (1.0 - cl) + 0.35 * cl * (1.0 - smooth((c - 46.3) / 1.2)) - 0.6 * smooth((c - 46.6) / 1.6)


def rim_at(x, y):
    return smooth((PLINTH_R * 0.985 - math.hypot(x * S, y * S)) / 0.12)


def ground(x, y):
    return land_m(x, y) * rim_at(x, y)


def H(x, y):
    return ground(x / S, y / S) * S - 0.0005


def drape(name, mat, x0, x1, y0, y1, lift, along='x', n=120, m=6):
    """A road from x0..x1 by y0..y1 (metres), cut to the base's edge, lying on the ground, which falls
    to the water at the edge."""
    RC = PLINTH_R - 0.03
    bm = bmesh.new()
    rows = []
    c0, c1 = (y0, y1) if along == 'x' else (x0, x1)
    for j in range(m + 1):
        c = c0 + (c1 - c0) * j / m
        lim = math.sqrt(max(RC ** 2 - (c * S) ** 2, 0.0)) / S
        a, b = (x0, x1) if along == 'x' else (y0, y1)
        a, b = max(a, -lim), min(b, lim)
        row = []
        for i in range(n + 1):
            u = a + (b - a) * i / n
            x, y = (u, c) if along == 'x' else (c, u)
            g = ground(x, y)
            row.append((bm.verts.new(P(x, y, g - 0.4)), bm.verts.new(P(x, y, g + lift))))
        rows.append(row)
    for A, B in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((A[i][1], A[i + 1][1], B[i + 1][1], B[i][1]))
            bm.faces.new((A[i][0], B[i][0], B[i + 1][0], A[i + 1][0]))
        for i in (0, n):
            bm.faces.new((A[i][0], A[i][1], B[i][1], B[i][0]))
    for row in (rows[0], rows[-1]):
        for i in range(n):
            bm.faces.new((row[i][0], row[i + 1][0], row[i + 1][1], row[i][1]))
    return finish(name, bm, mat, smooth_sides=False)


def pick(z, nz, x, y):
    c = coast(x / S, y / S)
    if c > 45.0 and nz > 0.8:
        return 2
    return 1 if c > 42.5 and nz < 0.8 else 0


terrain('ground', H, [M['lawn'], M['cliff'], M['sand']], pick, rings=260, segs=800)
C0 = Vector((0.6 * 47.0, -0.8 * 47.0))                        # the ocean: everything beyond the line at 47 m out
ALONG, OUT = Vector((0.8, 0.6)), Vector((0.6, -0.8))
SEA_POLY = [C0 + ALONG * 200, C0 + ALONG * 200 + OUT * 200, C0 - ALONG * 200 + OUT * 200, C0 - ALONG * 200]
slab('ocean', M['ocean'], [(v.x * S, v.y * S) for v in SEA_POLY], G - 0.002, SEA, margin=0.008)
# the turf again, finer, its edge water where the ocean meets it, so the sea runs to the base's edge
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['lawn'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)],
             (0, 0, G - TURF), segs=720)
turf.data.materials.append(M['ocean'])
for poly in turf.data.polygons:
    pts = [turf.data.vertices[i].co for i in poly.vertices]
    rim = [q for q in pts if math.hypot(q.x, q.y) > PLINTH_R - 0.02] or pts
    mx, my = sum(q.x for q in rim) / len(rim), sum(q.y for q in rim) / len(rim)
    poly.material_index = 1 if coast(mx / S, my / S) > 47.0 else 0

# ------------------------------------------------------------------ the fort: walls and bastions round the courtyard, the terrepleins on top
HH = 22.0                                      # the square body's half-width
WH = 14.0                                      # the walls' height above the land
BL = [(HH, HH - 10.0), (HH + 5.0, HH - 10.0), (HH + 13.0, HH + 13.0), (HH - 10.0, HH + 5.0), (HH - 10.0, HH)]
OUTER = []
for dx, dy in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
    pts = BL if dx * dy > 0 else list(reversed(BL))
    OUTER += [(FX + dx * x, FY + dy * y) for x, y in pts]
CH = 15.0                                      # the courtyard's half-width
INNER = [(FX + CH, FY - CH), (FX + CH, FY + CH), (FX - CH, FY + CH), (FX - CH, FY - CH)]
bm = bmesh.new()
ob_ = [bm.verts.new(P(x, y, LH - 2.0)) for x, y in OUTER]
ot = [bm.verts.new(P(x, y, LH + WH)) for x, y in OUTER]
ib = [bm.verts.new(P(x, y, LH - 0.5)) for x, y in INNER]
it = [bm.verts.new(P(x, y, LH + WH)) for x, y in INNER]
n, m = len(OUTER), len(INNER)
for k in range(n):
    j = (k + 1) % n
    bm.faces.new((ob_[k], ob_[j], ot[j], ot[k]))
for k in range(m):
    j = (k + 1) % m
    bm.faces.new((ib[j], ib[k], it[k], it[j]))
edges = [bm.edges.get((ot[k], ot[(k + 1) % n])) for k in range(n)] + [bm.edges.get((it[k], it[(k + 1) % m])) for k in range(m)]
bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
finish('fortWalls', bm, M['coral'], smooth_sides=False)
bm = bmesh.new()                               # the courtyard's floor
add_prism(bm, [bm.verts.new(P(x, y, LH - 0.8)) for x, y in INNER], [bm.verts.new(P(x, y, LH + 0.1)) for x, y in INNER])
finish('courtyard', bm, M['court'], smooth_sides=False)
# the parapet along the outer edge, with embrasures, and a string course below it
PAR, COR = bmesh.new(), bmesh.new()
EMB = []
for k in range(n):
    (xa, ya), (xb, yb) = OUTER[k], OUTER[(k + 1) % n]
    L = math.hypot(xb - xa, yb - ya)
    a = math.atan2(yb - ya, xb - xa)
    ux, uy = (xb - xa) / L, (yb - ya) / L
    nx, ny = uy, -ux                            # outward, as the outline runs anticlockwise
    gaps = max(0, int(L / 7.0))
    cuts = [L * (i + 1) / (gaps + 1) for i in range(gaps)] if L > 9.0 else []
    t0 = 0.0
    for c in cuts + [L]:
        t1 = c - 0.7 if c < L else L
        if t1 > t0:
            mx, my = xa + ux * (t0 + t1) / 2, ya + uy * (t0 + t1) / 2
            cube(PAR, mx - nx * 0.5, my - ny * 0.5, LH + WH + 0.7, t1 - t0 + (1.0 if c == L else 0.0), 1.0, 1.4, a)
        if c < L:
            EMB.append((xa + ux * c, ya + uy * c, a, nx, ny))
        t0 = c + 0.7
    cube(COR, (xa + xb) / 2 + nx * 0.12, (ya + yb) / 2 + ny * 0.12, LH + WH - 0.9, L + 0.3, 0.5, 0.5, a)
finish('parapet', PAR, M['coral'], smooth_sides=False)
finish('stringCourse', COR, M['coralTrim'], smooth_sides=False)
# the cannons on the bastions, at their embrasures
CAN, CAR = bmesh.new(), bmesh.new()
for x, y, a, nx, ny in EMB:
    if math.hypot(x - FX, y - FY) < HH + 6.0 or rng.random() < 0.25:
        continue
    out = math.atan2(ny, nx)
    cx, cy = x - nx * 2.2, y - ny * 2.2
    cube(CAR, cx, cy, LH + WH + 0.45, 1.9, 1.2, 0.7, out)
    for s in (-1, 1):
        for d in (-0.6, 0.6):
            wx, wy = cx + nx * d - ny * s * 0.7, cy + ny * d + nx * s * 0.7
            bmesh.ops.create_cone(CAR, cap_ends=True, segments=12, radius1=0.38 * S, radius2=0.38 * S, depth=0.18 * S,
                                  matrix=Matrix.Translation(P(wx, wy, LH + WH + 0.38)) @ Matrix.Rotation(out, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    bmesh.ops.create_cone(CAN, cap_ends=True, segments=14, radius1=0.33 * S, radius2=0.22 * S, depth=2.8 * S,
                          matrix=Matrix.Translation(P(cx + nx * 0.6, cy + ny * 0.6, LH + WH + 1.05)) @ Matrix.Rotation(out, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    bmesh.ops.create_uvsphere(CAN, u_segments=10, v_segments=6, radius=0.3 * S, matrix=Matrix.Translation(P(cx - nx * 0.85, cy - ny * 0.85, LH + WH + 1.05)))
finish('cannonCarriages', CAR, M['carriage'], smooth_sides=False)
finish('cannons', CAN, M['iron'], smooth_all=True)
# the gatehouse on the landward side
GX = FX - HH
block('gatehouse', M['coral'], GX - 3.5, GX + 1.0, FY - 5.0, FY + 5.0, LH - 1.0, LH + WH + 2.0)
block('gatehouseCope', M['coralTrim'], GX - 3.8, GX + 1.0, FY - 5.3, FY + 5.3, LH + WH + 2.0, LH + WH + 2.6)
p = P(GX - 3.52, FY, 0)
windows('gateDoor', M['doorWood'], [(p.x, p.y, G + LH * S, 3.0 * S, 5.0 * S, (-1, 0), 'round')], depth=0.3 * S)
windows('gateArch', M['coralTrim'], [(p.x, p.y, G + (LH - 0.2) * S, 4.2 * S, 5.9 * S, (-1, 0), 'round')], depth=0.2 * S)
block('gateStep', M['coralTrim'], GX - 6.0, GX - 3.4, FY - 2.4, FY + 2.4, LH - 0.5, LH + 0.25)

# ------------------------------------------------------------------ the courtyard: the museum, the Omani House, the church's ruins, the cistern, a baobab
MX0, MX1, MY0, MY1 = FX - 12.0, FX + 12.0, FY + 8.5, FY + 14.5
block('museum', M['white'], MX0, MX1, MY0, MY1, LH, LH + 6.5)
block('museumParapet', M['white'], MX0 - 0.2, MX1 + 0.2, MY0 - 0.2, MY1 + 0.2, LH + 6.5, LH + 7.3)
ARC = []
for i in range(9):
    p = P(MX0 + 1.6 + i * (MX1 - MX0 - 3.2) / 8, MY0 - 0.04, 0)
    ARC.append((p.x, p.y, G + (LH + 0.1) * S, 1.8 * S, 3.6 * S, (0, -1), 'round'))
windows('museumArcade', M['shadow'], ARC, depth=0.25 * S)
OX0, OX1, OY0, OY1 = FX - 13.0, FX - 5.0, FY - 6.0, FY + 2.0
block('omaniHouse', M['white'], OX0, OX1, OY0, OY1, LH, LH + 8.5)
block('omaniParapet', M['white'], OX0 - 0.2, OX1 + 0.2, OY0 - 0.2, OY1 + 0.2, LH + 8.5, LH + 9.3)
OW = []
for nx, ny, pts in ((0, -1, [((OX0 + OX1) / 2 + u, OY0 - 0.04) for u in (-2.2, 2.2)]), (-1, 0, [(OX0 - 0.04, (OY0 + OY1) / 2 + u) for u in (-2.2, 2.2)])):
    for x, y in pts:
        p = P(x, y, 0)
        OW.append((p.x, p.y, G + (LH + 5.0) * S, 1.1 * S, 1.6 * S, (nx, ny), 'rect'))
glazed('omaniWindows', OW, M['frame'], glass=M['doorWood'], depth=0.25 * S, bars=False)
p = P((OX0 + OX1) / 2, OY0 - 0.05, 0)
windows('omaniDoor', M['doorWood'], [(p.x, p.y, G + LH * S, 1.6 * S, 2.8 * S, (0, -1), 'rect')], depth=0.3 * S)
RU = bmesh.new()                               # the church's ruined walls
for x0, x1, y0, y1, h in ((3.0, 12.0, -8.0, -7.2, 3.2), (3.0, 12.0, -1.2, -0.4, 2.4), (3.0, 3.8, -8.0, -0.4, 3.6), (11.2, 12.0, -8.0, -3.5, 2.0)):
    cube(RU, FX + (x0 + x1) / 2, FY + (y0 + y1) / 2, LH + h / 2, x1 - x0, y1 - y0, h)
finish('churchRuins', RU, M['coral'], smooth_sides=False)
cylinder('cistern', M['coralTrim'], 2.4 * S, 1.2 * S, P(FX + 9.0, FY + 3.5, LH), segs=24)
cylinder('cisternWater', M['shadow'], 1.9 * S, 0.05 * S, P(FX + 9.0, FY + 3.5, LH + 1.2), segs=24)
BX_, BY_ = FX + 2.0, FY + 3.0                  # the baobab: a fat trunk, crooked branches, a thin crown
lathe('baobabTrunk', M['baobab'], [(0.0, 0.0), (1.9 * S, 0.0), (2.1 * S, 1.5 * S), (1.9 * S, 3.5 * S), (1.4 * S, 5.5 * S), (0.9 * S, 6.6 * S), (0.0, 6.8 * S)], P(BX_, BY_, LH), segs=20, smooth=True)
CROWN = []
for k in range(7):
    a = 2 * math.pi * k / 7 + 0.3
    pts = [P(BX_ + 0.5 * math.cos(a), BY_ + 0.5 * math.sin(a), LH + 6.0), P(BX_ + 2.6 * math.cos(a), BY_ + 2.6 * math.sin(a), LH + 8.0), P(BX_ + 4.0 * math.cos(a + 0.2), BY_ + 4.0 * math.sin(a + 0.2), LH + 9.3)]
    tube(f'baobabBranch{k}', M['baobab'], pts, 0.3 * S)
    c = pts[-1]
    CROWN.append(((c.x, c.y, c.z + 0.4 * S), 1.6 * S, 0.6))
blob_cloud('baobabCrown', M['leaf'], CROWN, subdivisions=2)

# ------------------------------------------------------------------ outside: the road, palms and trees, a few of the Old Town's houses


def palm(name, x, y, z, h, lean):
    pts = [P(x, y, z), P(x + lean * 0.3, y, z + h * 0.35), P(x + lean * 0.75, y + lean * 0.1, z + h * 0.7), P(x + lean, y + lean * 0.15, z + h)]
    tube(name + 'Trunk', M['palm'], pts, 0.32 * S)
    top = pts[-1]
    bm = bmesh.new()
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.2
        ca, sa = math.cos(a), math.sin(a)
        prev = None
        L = 4.2
        for q in range(5):
            t = q / 4
            r = L * t
            dz = 0.9 * t - 2.6 * t * t
            w = 0.75 * math.sin(math.pi * min(0.95, t * 0.85 + 0.12))
            c = Vector((top.x + ca * r * S, top.y + sa * r * S, top.z + dz * S))
            side = Vector((-sa * w * S, ca * w * S, 0))
            pair = (bm.verts.new(c - side), bm.verts.new(c + side))
            if prev:
                bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair
    finish(name + 'Fronds', bm, M['frond'], smooth_all=True)


drape('road', M['road'], -90.0, 40.0, 31.0, 37.0, 0.12, along='x')
drape('roadWest', M['road'], -37.0, -31.0, -90.0, 31.5, 0.13, along='y')
for k, (x, y, h) in enumerate(((-44.0, -10.0, 11.0), (-42.0, 12.0, 12.5), (-28.0, -40.0, 10.5), (-14.0, -46.0, 12.0), (2.0, -48.0, 10.0), (24.0, 42.0, 11.5), (36.0, 30.0, 10.5), (-46.0, 2.0, 10.0), (40.0, 8.0, 11.0), (45.0, -8.0, 9.5), (47.0, 22.0, 12.0), (12.0, -44.0, 10.5))):
    if math.hypot(x * S, y * S) > 1.32 or land_m(x, y) < LH - 0.2:
        continue
    palm(f'palm{k}', x, y, LH - 0.2, h, rng.uniform(-1.6, 1.6))
for k, (x, y) in enumerate(((-26.0, 44.0), (-10.0, 48.0), (12.0, 47.0), (-50.0, -22.0), (-40.0, -30.0))):
    if math.hypot(x * S, y * S) > 1.32:
        continue
    c = P(x, y, LH - 0.3)
    tree(f'tree{k}', c.x, c.y, h=rng.uniform(7.0, 9.0) * S, r=rng.uniform(3.0, 3.8) * S, mat=rng.choice(('leaf', 'leafDark')), z=c.z)
HW, HD = [], []
for k, (x0, x1, y0, y1, hh) in enumerate(((-52.0, -44.0, 10.0, 17.5, 8.0), (-47.0, -40.0, 20.0, 27.0, 9.5), (-31.0, -24.0, 39.0, 45.0, 7.0), (-20.0, -12.0, 40.0, 47.0, 8.0))):
    if max(math.hypot(xx * S, yy * S) for xx in (x0, x1) for yy in (y0, y1)) > 1.34:
        continue
    block(f'house{k}', M['white'], x0, x1, y0, y1, LH - 0.3, LH + hh)
    block(f'houseParapet{k}', M['white'], x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, LH + hh, LH + hh + 0.7)
    for f in range(int(hh / 3.2)):
        for u in (0.3, 0.7):
            p = P(x0 + (x1 - x0) * u, y0 - 0.04, 0)
            if f == 0 and u == 0.3:
                HD.append((p.x, p.y, G + LH * S, 1.3 * S, 2.5 * S, (0, -1), 'rect'))
                continue
            HW.append((p.x, p.y, G + (LH + f * 3.2 + 0.9) * S, 1.0 * S, 1.5 * S, (0, -1), 'rect'))
glazed('townWindows', HW, M['frame'], glass=M['doorWood'], depth=0.25 * S, bars=False)
glazed('townDoors', HD, M['frame'], glass=M['doorWood'], depth=0.3 * S, bars=False)

# ------------------------------------------------------------------ a dhow at anchor off the cliff
def dhow(cx, cy, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    def Q(u, v, z):                              # u along the hull, v across, z up (metres)
        return P(cx + u * ca - v * sa, cy + u * sa + v * ca, z)
    L, B = 7.0, 2.0
    bm = bmesh.new()
    rows = []
    for i in range(13):
        t = -1.0 + 2.0 * i / 12
        w = B * max(0.06, (1.0 - t * t)) ** 0.55
        top = 1.3 + 0.9 * max(t, 0.0) ** 2 + 0.5 * max(-t, 0.0) ** 2
        u = L * t
        rows.append([bm.verts.new(Q(u, -w, top)), bm.verts.new(Q(u, -w * 0.85, 0.2)), bm.verts.new(Q(u, 0.0, -0.6)),
                     bm.verts.new(Q(u, w * 0.85, 0.2)), bm.verts.new(Q(u, w, top))])
    for A, C in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new((A[k], A[k + 1], C[k + 1], C[k]))
    for row in (rows[0], rows[-1]):
        bm.faces.new(row if row is rows[-1] else list(reversed(row)))
    finish('dhowHull', bm, M['doorWood'], smooth_sides=False)
    bm = bmesh.new()                             # the deck
    vs = [bm.verts.new(Q(L * (-0.9 + 1.8 * i / 8), -B * max(0.06, 1 - (-0.9 + 1.8 * i / 8) ** 2) ** 0.55 * 0.92, 1.15)) for i in range(9)]
    vs += [bm.verts.new(Q(L * (0.9 - 1.8 * i / 8), B * max(0.06, 1 - (0.9 - 1.8 * i / 8) ** 2) ** 0.55 * 0.92, 1.15)) for i in range(9)]
    bm.faces.new(vs)
    finish('dhowDeck', bm, M['carriage'], smooth_sides=False)
    tube('dhowMast', M['carriage'], [Q(0.8, 0, 1.1), Q(1.3, 0, 10.0)], 0.16 * S)
    tube('dhowYard', M['carriage'], [Q(-6.5, 0.3, 2.8), Q(7.5, 0.3, 11.8)], 0.1 * S)
    bm = bmesh.new()                             # the lateen sail, bellied a little
    rows = []
    for j in range(7):
        s_ = j / 6
        a = Vector((-6.5 + 14.0 * s_, 0.3, 2.8 + 9.0 * s_))
        b = Vector((-5.4 + 4.8 * s_, 0.3, 2.0))
        row = []
        for i in range(6):
            q = i / 5
            pnt = a.lerp(b, q)
            belly = 0.7 * math.sin(math.pi * q) * math.sin(math.pi * min(1.0, s_ * 1.1 + 0.05))
            row.append(bm.verts.new(Q(pnt.x, pnt.y + belly, pnt.z)))
        rows.append(row)
    for A, C in zip(rows, rows[1:]):
        for i in range(5):
            bm.faces.new((A[i], A[i + 1], C[i + 1], C[i]))
    finish('dhowSail', bm, M['sail'], smooth_all=True)


DC = OUT * 51.5 + ALONG * 4.0
dhow(DC.x, DC.y, math.atan2(ALONG.y, ALONG.x) - 0.5)

# ------------------------------------------------------------------ people on the walls, in the courtyard and at the gate
for k, (x, y, z) in enumerate(((FX - 30.0, FY + 2.0, LH), (FX - 31.0, FY - 3.5, LH), (FX - 6.0, FY + 6.0, LH + 0.1), (FX + 4.0, FY - 3.0, LH + 0.1), (FX + 2.0, FY + 6.5, LH + 0.1),
                               (FX + 18.5, FY - 19.0, LH + WH), (FX - 19.0, FY + 19.0, LH + WH), (FX + 19.0, FY + 9.0, LH + WH), (FX - 34.0, FY - 20.0, LH))):
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.5)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('fort-jesus')

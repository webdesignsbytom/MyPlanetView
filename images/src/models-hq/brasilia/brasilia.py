# Brasília in the high-quality look (hq.py), laid out in metres (drawn closer together, to fit):
# Niemeyer's capital on the Esplanade's lawns: the National Congress, its long white platform over
# a glass floor with the ramp up to its roof, the Chamber of Deputies' upturned bowl and the Senate's
# dome on top, the twin office towers joined in an H standing in their pool behind, the reflecting
# pools in front; the Metropolitan Cathedral, its sixteen white curved ribs rising from the ground to
# meet at a ring and open out above like raised hands, the blue and white glass between them, its
# pool round it, the tall bell tower and the dark way in (the four evangelists at its door, being
# sculpture, left out); two of the ministries' green-glass slabs along the axis; the roads, flowering
# ipê trees, and visitors.
# Run: blender -b --factory-startup -P brasilia.py -- brasilia-1024.png 1024 brasilia.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1557)
S = 0.0136                      # scene units per metre

M['concrete'] = cavity(material('niemeyerConcrete', '#f1efe9', 0.6, vary='#e4e2dc', vary_scale=20, bump=0.15, bump_scale=300), 0.02, 0.45)
M['roofConcrete'] = cavity(material('roofConcrete', '#d9d6ce', 0.75, vary='#cfccc4', vary_scale=30, bump=0.2, bump_scale=300), 0.02, 0.55)
M['brPaving'] = cavity(ashlar('brPaving', '#a29e95', '#918d85', '#aba79e', 2.0, 2.0, S, rough=0.85), 0.02, 0.6)
M['esplanade'] = material('esplanadeLawn', '#5a9a3a', 0.9, vary='#67a845', vary_scale=14, bump=0.2, bump_scale=400)
M['lane'] = material('laneWhite', '#f2f2ee', 0.6)
M['darkGlass'] = material('congressGlass', '#2c4250', 0.12, coat=0.6)
M['towerGlass'] = material('towerGlass', '#4f6f78', 0.1, vary='#3f5a64', vary_scale=30, coat=0.6)
M['stained'] = material('stainedGlass', '#4f86c6', 0.15, vary='#e4eef6', vary_scale=6, coat=0.5)
M['ministryGlass'] = material('ministryGlass', '#4f7d6a', 0.12, vary='#3f6a58', vary_scale=40, coat=0.6)
M['asphalt'] = material('asphalt', '#4b4b4e', 0.9, vary='#444447', vary_scale=40)
M['bronze'] = material('bellBronze', '#8a6a3a', 0.35, metallic=0.8)
M['dark'] = material('doorwayDark', '#2b2b2e', 0.8)
M['ipeYellow'] = material('ipeYellow', '#e8c22e', 0.7, vary='#d8ae22', vary_scale=20)
M['ipePink'] = material('ipePink', '#d97aa8', 0.7, vary='#c76596', vary_scale=20)
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, -2.0                # the plan's middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y):
    q = P(x, y, 0.0)
    return (q.x, q.y)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


con, glassbm, bands = bmesh.new(), bmesh.new(), bmesh.new()

# ------------------------------------------------------------------ the roads and the pools
bpy.data.objects['turf'].data.materials[0] = M['esplanade']


def road(name, pts, w):
    """A road along a centreline: its asphalt, and the white dashes down its middle."""
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a = Vector(pts[max(0, i - 1)]) if i else Vector(pts[0])
        b = Vector(pts[min(len(pts) - 1, i + 1)])
        t = (b - a).normalized()
        n = Vector((-t.y, t.x))
        left.append((x + n.x * w / 2, y + n.y * w / 2))
        right.append((x - n.x * w / 2, y - n.y * w / 2))
    slab(name, M['asphalt'], [Q(x, y) for x, y in left + right[::-1]], Z0, Z0 + 0.15 * S, margin=0.01)
    bm = bmesh.new()
    run = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        k = 0.0
        while k < d:
            if (run + k) % 7.0 < 3.0:
                c = Vector((x0, y0)).lerp(Vector((x1, y1)), k / d)
                if math.hypot(c.x + XO, c.y + YO) < RC - 3.0:
                    ang = math.atan2(y1 - y0, x1 - x0)
                    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(c.x, c.y, 0.17)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((1.0 * S, 0.3 * S, 0.04 * S, 1)))
            k += 1.0
        run += d
    finish(name + 'Dashes', bm, M['lane'], smooth_sides=False)


for s in (-1, 1):
    pts = [(s * 30.5, -140.0), (s * 30.5, -14.0)]
    for k in range(1, 9):
        a = math.pi / 2 * k / 8
        pts.append((s * (40.5 - 10.0 * math.cos(a)), -14.0 + 10.0 * math.sin(a)))
    pts.append((s * 140.0, -4.0))
    road(f'axisRoad{s}', pts, 7.0)
slab('congressPlaza', M['brPaving'], [Q(-70.0, 0.5), Q(70.0, 0.5), Q(70.0, 56.0), Q(-70.0, 56.0)], Z0, Z0 + 0.1 * S, margin=0.01)
for x0, x1 in ((-60.0, -6.0), (6.0, 60.0)):
    slab(f'frontPool{int(x0)}', M['water'], [Q(x0, 3.0), Q(x1, 3.0), Q(x1, 18.5), Q(x0, 18.5)], Z0, Z0 + 0.25 * S, margin=0.01)
slab('towerPool', M['water'], [Q(-30.0, 53.0), Q(30.0, 53.0), Q(30.0, 80.0), Q(-30.0, 80.0)], Z0, Z0 + 0.25 * S, margin=0.01)

# ------------------------------------------------------------------ the Congress: the platform, the ramp, the bowl and the dome
PX, PY0, PY1, PZ = 65.0, 20.0, 52.0, 9.0
mbox(con, -PX, PX, PY0, PY1, PZ - 2.0, PZ)                            # the platform's roof, a square on top
mbox(glassbm, -PX + 2.0, PX - 2.0, PY0 + 2.0, PY1 - 2.0, 0.0, PZ - 2.0)
roofbm = bmesh.new()
mbox(roofbm, -PX + 0.7, PX - 0.7, PY0 + 0.7, PY1 - 0.7, PZ - 0.1, PZ + 0.06)
for x0, x1, y0, y1 in ((-PX, PX, PY0, PY0 + 0.7), (-PX, PX, PY1 - 0.7, PY1), (-PX, -PX + 0.7, PY0, PY1), (PX - 0.7, PX, PY0, PY1)):
    mbox(con, x0, x1, y0, y1, PZ - 0.2, PZ + 0.45)                    # the roof's parapet
mbox(con, -PX - 0.3, PX + 0.3, PY0 - 0.3, PY1 + 0.3, PZ - 2.0, PZ - 1.6)
k = 0
x = -PX + 2.0
while x <= PX - 2.0 + 0.01:                                           # the glass walls' mullions
    for y in (PY0 + 2.0, PY1 - 2.0):
        mbox(con, x - 0.12, x + 0.12, y - 0.12, y + 0.12, 0.0, PZ - 2.0)
    x += 2.4
y = PY0 + 2.0
while y <= PY1 - 2.0 + 0.01:
    for x in (-PX + 2.0, PX - 2.0):
        mbox(con, x - 0.12, x + 0.12, y - 0.12, y + 0.12, 0.0, PZ - 2.0)
    y += 2.4
for x0, x1 in ((-PX + 2.0, PX - 2.0),):
    for y in (PY0 + 2.0, PY1 - 2.0):
        mbox(con, x0, x1, y - 0.14, y + 0.14, 3.2, 3.45)
finish('congressRoof', roofbm, M['roofConcrete'], smooth_sides=False)
for x in [-PX + 3.0 + 6.0 * i for i in range(22)]:
    mbox(con, x - 0.3, x + 0.3, PY0 + 0.6, PY0 + 1.2, 0.0, PZ - 2.0)
    mbox(con, x - 0.3, x + 0.3, PY1 - 1.2, PY1 - 0.6, 0.0, PZ - 2.0)
bm = bmesh.new()                                                      # the ramp up to the roof
sec = [(-24.0, 0.0), (PY0 + 0.5, PZ), (PY0 + 0.5, PZ - 0.9), (-21.0, 0.0)]
add_prism(bm, [bm.verts.new(P(-4.0, y, z)) for y, z in sec], [bm.verts.new(P(4.0, y, z)) for y, z in sec])
finish('ramp', bm, M['concrete'], smooth_sides=False)
for y in (-6.0, 8.0):
    z = (PZ - 0.9) * (y + 21.0) / (PY0 + 21.5) + 0.1
    mbox(con, -2.5, 2.5, y - 0.4, y + 0.4, 0.0, z)
for s in (-1, 1):                                                     # the ramp's railings
    tube(f'rampRail{s}', M['steel'], [tuple(P(s * 3.9, -23.0, 1.1)), tuple(P(s * 3.9, PY0 + 0.5, PZ + 1.1))], 0.07 * S)
CB = (34.0, 34.0)                                                     # the Chamber of Deputies' bowl
lathe('chamberBowl', M['concrete'], [(r * S, q * S) for r, q in ((0.0, 0.0), (9.0, 0.0), (13.5, 1.6), (18.5, 4.2), (22.5, 7.4), (24.8, 9.6), (25.4, 10.4), (24.7, 10.6),
                                                                  (22.0, 8.7), (17.0, 6.6), (10.0, 5.4), (0.0, 5.1))], P(CB[0], CB[1], PZ), segs=96, smooth=True)
cylinder('chamberFoot', M['concrete'], 9.5 * S, 0.6 * S, P(CB[0], CB[1], PZ - 0.1), segs=64)
SD = (-34.0, 36.0)                                                    # the Senate's dome
lathe('senateDome', M['concrete'], [(r * S, q * S) for r, q in ((16.0, 0.0), (15.8, 1.2), (14.5, 3.6), (12.0, 5.9), (8.0, 7.7), (3.5, 8.6), (0.0, 8.8))], P(SD[0], SD[1], PZ), segs=96, smooth=True)

# ------------------------------------------------------------------ the twin towers in their pool, joined in an H
TY0, TY1, TH = 58.0, 68.0, 92.0
for s in (-1, 1):
    x0, x1 = sorted((s * 2.6, s * 17.6))
    mbox(con, x0, x1, TY0, TY1, 0.0, TH)
    mbox(con, x0 - 0.3, x1 + 0.3, TY0 - 0.3, TY1 + 0.3, TH, TH + 1.2)
    for y, d in ((TY0, -1), (TY1, 1)):
        mbox(glassbm, x0 + 0.8, x1 - 0.8, min(y, y + d * 0.25), max(y, y + d * 0.25), 2.0, TH - 0.6)
        for k in range(28):
            z = 2.0 + (TH - 2.6) * k / 28
            mbox(bands, x0 + 0.6, x1 - 0.6, min(y + d * 0.25, y + d * 0.45), max(y + d * 0.25, y + d * 0.45), z, z + 0.55)
    mbox(con, x0 + 2.0, x0 + 6.5, TY0 + 2.0, TY1 - 2.0, TH + 1.2, TH + 3.6)    # the plant on the roof
    mbox(con, x1 - 5.0, x1 - 2.2, TY0 + 3.0, TY1 - 3.0, TH + 1.2, TH + 2.6)
mbox(con, -2.7, 2.7, TY0 + 0.6, TY1 - 0.6, 36.0, 46.0)                 # the bridge between them
mbox(glassbm, -2.7, 2.7, TY0 + 0.4, TY0 + 0.6, 37.0, 45.0)
finish('congress', con, M['concrete'], smooth_sides=False)
finish('glazing', glassbm, M['darkGlass'], smooth_sides=False)
finish('floorBands', bands, M['concrete'], smooth_sides=False)

# ------------------------------------------------------------------ the cathedral: its sixteen ribs, the glass between, the ring
CX, CY = -62.0, -42.0
ZW, ZTOP, RB, RW, RT = 26.0, 37.0, 20.0, 5.2, 10.5


def rib_r(z):
    if z <= ZW:
        return RW + (RB - RW) * ((ZW - z) / ZW) ** 1.7
    return RW + (RT - RW) * ((z - ZW) / (ZTOP - ZW)) ** 1.25


def rib_w(z):
    if z <= ZW:
        return 0.9 + 2.2 * ((ZW - z) / ZW) ** 1.2
    t = (z - ZW) / (ZTOP - ZW)
    return 0.9 + 0.7 * math.sin(math.pi * min(t, 0.6) / 1.2) - 1.3 * max(0.0, t - 0.6) / 0.4


ribs = bmesh.new()
ZS = [ZTOP * (k / 30) ** 0.9 for k in range(31)]
for i in range(16):
    th = 2 * math.pi * i / 16 + math.pi / 16
    ra, ta = Vector((math.cos(th), math.sin(th), 0)), Vector((-math.sin(th), math.cos(th), 0))
    rings = []
    for z in ZS:
        r, w = rib_r(z), max(0.15, rib_w(z))
        dr = 1.5 if z < ZTOP - 2 else 0.5 + 0.5 * (ZTOP - z)
        c = Vector((CX, CY, 0)) + ra * r
        rings.append([c + ra * (s1 * dr / 2) + ta * (s2 * w / 2) for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    vs = [[ribs.verts.new(P(p.x, p.y, z)) for p in ring] for ring, z in zip(rings, ZS)]
    for a_, b_ in zip(vs, vs[1:]):
        for k in range(4):
            ribs.faces.new((a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k]))
    ribs.faces.new(list(reversed(vs[0])))
    ribs.faces.new(vs[-1])
finish('cathedralRibs', ribs, M['concrete'], smooth_sides=True)
lathe('cathedralGlass', M['stained'], [((rib_r(z) - 0.45) * S, z * S) for z in [ZW * k / 16 for k in range(17)]] + [(0.0, ZW * S)], P(CX, CY, 0.0), segs=96, smooth=True)
annulus('cathedralRing', M['concrete'], (RW + 1.0) * S, (RW - 0.6) * S, P(0, 0, ZW - 0.6).z, P(0, 0, ZW + 0.5).z, segs=64, center=Q(CX, CY))
cylinder('cathedralPlaza', M['brPaving'], 30.5 * S, 0.1 * S, P(CX, CY, 0.0), segs=96)
annulus('cathedralPool', M['water'], 27.0 * S, (RB + 2.2) * S, Z0, Z0 + 0.25 * S, segs=96, center=Q(CX, CY))
annulus('cathedralPoolEdge', M['concrete'], 27.6 * S, 27.0 * S, Z0, Z0 + 0.5 * S, segs=96, center=Q(CX, CY))
mbox_e = bmesh.new()                                                  # the dark way in, down a ramp
mbox(mbox_e, CX - 4.0, CX + 4.0, CY - 36.0, CY - 28.0, 0.0, 2.6)
finish('cathedralEntrance', mbox_e, M['concrete'], smooth_sides=False)
windows('cathedralDoor', M['dark'], [(*P(CX, CY - 36.0, 0.0)[:3], 5.0 * S, 2.0 * S, (0, -1), 'rect')], depth=0.006)
BT = (CX + 25.0, CY - 17.0)                                           # the bell tower
bm = bmesh.new()
mbox(bm, BT[0] - 0.7, BT[0] + 0.7, BT[1] - 0.9, BT[1] + 0.9, 0.0, 23.0)
mbox(bm, BT[0] - 0.6, BT[0] + 0.6, BT[1] - 6.0, BT[1] + 6.0, 23.0, 24.0)
finish('bellTower', bm, M['concrete'], smooth_sides=False)
for k, dy in enumerate((-4.6, -2.3, 2.3, 4.6)):
    z = 22.8 - (k % 2) * 0.9
    tube(f'bellHanger{k}', M['steel'], [tuple(P(BT[0], BT[1] + dy, 23.0)), tuple(P(BT[0], BT[1] + dy, z))], 0.06 * S)
    lathe(f'bell{k}', M['bronze'], [(r * S, q * S) for r, q in ((0.0, -1.9), (1.05, -1.9), (0.88, -1.4), (0.6, -0.3), (0.28, 0.0), (0.0, 0.07))], P(BT[0], BT[1] + dy, z), segs=24, smooth=True)

# ------------------------------------------------------------------ two of the ministries along the axis
mins, mglass = bmesh.new(), bmesh.new()
for y0 in (-88.0, -48.0):
    y1 = y0 + 30.0
    mbox(mins, 42.0, 54.0, y0, y1, 0.0, 30.0)
    mbox(mins, 41.7, 54.3, y0 - 0.3, y1 + 0.3, 30.0, 31.0)
    for x, d in ((42.0, -1), (54.0, 1)):
        mbox(mglass, min(x, x + d * 0.25), max(x, x + d * 0.25), y0 + 0.8, y1 - 0.8, 1.5, 29.4)
        for k in range(10):
            z = 1.5 + 27.9 * k / 10
            mbox(mins, min(x + d * 0.25, x + d * 0.45), max(x + d * 0.25, x + d * 0.45), y0 + 0.6, y1 - 0.6, z, z + 0.5)
finish('ministries', mins, M['concrete'], smooth_sides=False)
finish('ministryGlazing', mglass, M['ministryGlass'], smooth_sides=False)

# ------------------------------------------------------------------ ipê trees, visitors
for k, (x, y) in enumerate(((-90.0, 10.0), (-84.0, 30.0), (-96.0, -10.0), (74.0, 10.0), (82.0, -20.0), (72.0, -62.0), (-14.0, -64.0), (14.0, -70.0),
                            (-44.0, 70.0), (48.0, 70.0), (-8.0, -96.0), (10.0, -100.0))):
    if math.hypot(x + XO, y + YO) < RC - 7.0:
        q = P(x, y, 0.0)
        tree(f'ipe{k}', q.x, q.y, 10.0 * S, 4.5 * S, ('ipeYellow', 'ipePink', 'leaf')[k % 3], z=Z0)
for k, (x, y, z, rot, shirt) in enumerate(((-1.5, -10.0, None, 0.0, 'red'), (1.0, 4.0, None, 3.1, 'yellow'), (-10.0, 30.0, PZ, 1.2, 'white'), (5.0, 44.0, PZ, 2.0, 'blue'),
                                           (-14.0, 24.0, PZ, 0.4, 'green'), (12.0, -50.0, 0.0, 0.3, 'denim'), (-62.0, -76.0, 0.0, 0.1, 'white'), (-58.0, -74.0, 0.0, 2.9, 'red'),
                                           (-20.0, -55.0, 0.0, 1.0, 'yellow'), (20.0, 26.0, PZ, 2.5, 'white'), (-30.0, 10.0, 0.1, 0.6, 'red'),
                                           (40.0, 12.0, 0.1, 2.2, 'blue'), (-50.0, 1.5, 0.1, 1.4, 'green'), (-70.0, -73.0, 0.1, 0.5, 'yellow'),
                                           (-84.0, -50.0, 0.1, 1.8, 'blue'), (-86.0, -36.0, 0.1, 2.6, 'white'), (-44.0, -64.0, 0.1, 3.0, 'denim'),
                                           (62.0, 30.0, 0.1, 1.0, 'red'), (-60.0, 54.0, 0.1, 2.0, 'yellow'), (30.0, 46.0, PZ, 0.8, 'green'))):
    if z is None:
        z = max(0.0, PZ * (y + 24.0) / (PY0 + 24.5))
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('brasilia')

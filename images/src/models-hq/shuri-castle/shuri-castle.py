# Shuri Castle in Okinawa in the high-quality look (hq.py), laid out in metres: the Ryukyu kings'
# vermilion Seiden on its stone podium with its balustrade and stair, two storeys under red-tiled
# hipped roofs (red tiles laid in white plaster, the upper roof with its small gables at the ends), the
# great curved karahafu gable over the entrance, gilded lattice doors between the columns; the Una
# courtyard in front with its red and white stripes and the pale path up the middle, the north and south
# halls either side, and the castle's curving walls of pale Ryukyu limestone round it all, with the
# subtropical trees of the castle park outside. The golden dragon pillars by the stair are sculpture
# and are left out.
# Run: blender -b --factory-startup -P shuri-castle.py -- shuri-castle-1024.png 1024 shuri-castle.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1429)
M['shLacquer'] = material('shLacquer', '#c3352b', 0.32, vary='#ad2d24', vary_scale=20, coat=0.4)
M['shTile'] = material('shTile', '#b9503a', 0.55, vary='#a8452f', vary_scale=14, bump=0.15, bump_scale=200)
M['shPlaster'] = material('shPlaster', '#ebe5da', 0.6)
M['shGilt'] = material('shGilt', '#c9a04a', 0.35, metallic=0.6)
M['shPodium'] = material('shPodium', '#d9d1bf', 0.7, vary='#c9c0ac', vary_scale=30, bump=0.15, bump_scale=200)
M['shLime'] = material('shLime', '#d9ccad', 0.85, vary='#c4b694', vary_scale=18, bump=0.6, bump_scale=160)
M['shWood'] = material('shWood', '#9c7a55', 0.6, vary='#8a6a47', vary_scale=40, bump=0.1, bump_scale=200)
M['shDark'] = material('shDark', '#2c2420', 0.8)
M['shUna'] = striped('shUna', ['#b85340', '#ebe4d6'], 'X', 4.0, rough=0.7)
M['shPath'] = material('shPath', '#dcd5c6', 0.7, vary='#cfc7b6', vary_scale=40, bump=0.1, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['grass']

S = 0.027               # metres to the tile's units
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S
HX, HY = 0.0, 25.0      # the Seiden's middle


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def xz(bm, pts, y0, y1):
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in pts], [bm.verts.new(P(x, y1, z)) for x, z in pts])


def yz(bm, pts, x0, x1):
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in pts], [bm.verts.new(P(x1, y, z)) for y, z in pts])


def roof_point(t, edge, u, w, d, ridge, h, z0, kick):
    hw = w / 2 - (w / 2 - ridge / 2) * t
    hd = max(0.3, d / 2 * (1 - t))
    z = z0 + h * t ** 1.4 + kick * (1 - t) ** 3 * abs(u) ** 3
    if edge == 0:
        return Vector((u * hw, -hd, z))
    if edge == 1:
        return Vector((hw, u * hd, z))
    if edge == 2:
        return Vector((-u * hw, hd, z))
    return Vector((-hw, -u * hd, z))


def ry_roof(name, cx, cy, z0, w, d, ridge, h, kick, roll=1.05):
    """A Ryukyu hipped roof: a white plaster bed under rolls of red tile down every slope, and its ridges."""
    NU, NT = 16, 12
    bm = bmesh.new()
    rings = []
    for i in range(NT + 1):
        ring = []
        for e in range(4):
            for j in range(NU):
                q = roof_point(i / NT, e, -1 + 2 * j / NU, w, d, ridge, h, z0, kick)
                ring.append(bm.verts.new(P(cx + q.x, cy + q.y, q.z)))
        rings.append(ring)
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    finish(name, bm, M['shPlaster'], smooth_all=True)
    rolls = bmesh.new()
    for e in range(4):
        count = int((w if e % 2 == 0 else d) / roll)
        for j in range(count):
            u = -0.98 + 1.96 * (j + 0.5) / count
            pts = [roof_point(i / 10, e, u, w, d, ridge, h, z0 + 0.22, kick) for i in range(11)]
            for p0, p1 in zip(pts, pts[1:]):
                if (e % 2 == 1 and abs(p0.y) < 0.4) or (e % 2 == 0 and abs(p0.y - p1.y) < 1e-6):
                    continue
                a, b = P(cx + p0.x, cy + p0.y, p0.z), P(cx + p1.x, cy + p1.y, p1.z)
                dv = b - a
                if dv.length < 1e-6:
                    continue
                rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                bmesh.ops.create_cone(rolls, cap_ends=True, segments=6, radius1=0.36 * S, radius2=0.36 * S, depth=dv.length, matrix=Matrix.Translation((a + b) / 2) @ rot)
    finish(name + 'Rolls', rolls, M['shTile'], smooth_all=True)
    top = z0 + h
    rid = bmesh.new()
    box(rid, cx - ridge / 2 - 0.4, cy - 0.55, cx + ridge / 2 + 0.4, cy + 0.55, top - 0.2, top + 1.0)
    finish(name + 'Ridge', rid, M['shTile'], smooth_sides=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = roof_point(0.0, 1 if sx > 0 else 3, sy * (1 if sx > 0 else -1), w, d, ridge, h, z0 + 0.4, kick)
            pts = [P(cx + a.x + (sx * ridge / 2 - a.x) * k / 8, cy + a.y * (1 - k / 8), a.z + (top + 0.4 - a.z) * (k / 8) ** 1.4 + kick * (1 - k / 8) ** 3)
                   for k in range(9)]
            for p0, p1 in zip(pts, pts[1:]):
                bar(f'{name}Hip{sx}{sy}{p0.z:.3f}', M['shPlaster'], p0, p1, 0.55 * S)
        lathe(f'{name}Finial{sx}', M['shGilt'], [(r * S, z * S) for r, z in ((0.7, 0), (0.8, 0.8), (0.45, 1.6), (0.75, 2.0), (0.0, 2.3))], P(cx + sx * (ridge / 2 + 0.2), cy, top + 0.9), segs=10, smooth=True)


BEFORE = set(bpy.data.objects)
lac, gold, podium = bmesh.new(), bmesh.new(), bmesh.new()
WIN, CARVE = [], []

# ------------------------------------------------------------------ the Seiden: podium, balustrade, stair
box(podium, HX - 16.5, HY - 10.5, HX + 16.5, HY + 10.5, -0.5, 1.5)
box(podium, HX - 16.8, HY - 10.8, HX + 16.8, HY + 10.8, 1.5, 1.75)
for k in range(-16, 17, 2):
    if abs(k) > 3:
        box(podium, HX + k - 0.18, HY - 10.73, HX + k + 0.18, HY - 10.37, 1.75, 2.85)
for sx in (-1, 1):
    box(podium, HX + sx * 4.2, HY - 10.7, HX + sx * 16.6, HY - 10.4, 2.55, 2.85)
for k in range(5):                                                          # the stair up from the Una
    box(podium, HX - 3.6, HY - 10.5 - (5 - k) * 0.6, HX + 3.6, HY - 10.5, -0.5, 0.35 * (k + 1))
for sx in (-1, 1):
    prism(podium, [(HX + sx * 3.6, HY - 13.5), (HX + sx * 4.4, HY - 13.5), (HX + sx * 4.4, HY - 10.5), (HX + sx * 3.6, HY - 10.5)], -0.5, 1.2)
    box(podium, HX + sx * 3.7, HY - 13.6, HX + sx * 4.3, HY - 13.0, 1.2, 2.6)                # stone posts where the dragon pillars stand

# ------------------------------------------------------------------ the lower storey: columns, gilded lattice doors, walls
box(lac, HX - 13.4, HY - 7.9, HX + 13.4, HY + 7.9, 1.75, 7.2)
cols = bmesh.new()
for i in range(11):
    x = HX - 14.0 + 2.8 * i
    for y in (HY - 8.6,):
        bmesh.ops.create_cone(cols, cap_ends=True, segments=12, radius1=0.38 * S, radius2=0.34 * S, depth=5.4 * S, matrix=Matrix.Translation(P(x, y, 4.45)))
    if i < 10:
        xm = x + 1.4
        q = P(xm, HY - 7.9, 2.3)
        WIN.append((q.x, q.y, q.z, 2.1 * S, 3.9 * S, (0, -1), 'rect'))
        for j in range(1, 4):
            box(gold, xm - 1.05 + 2.1 * j / 4 - 0.07, HY - 8.15, xm - 1.05 + 2.1 * j / 4 + 0.07, HY - 7.95, 2.3, 6.2)
        for zz in (2.3, 3.6, 4.9, 6.2):
            box(gold, xm - 1.1, HY - 8.15, xm + 1.1, HY - 7.95, zz - 0.07, zz + 0.07)
for y in (HY - 2.8, HY + 2.8):
    for x in (HX - 14.0, HX + 14.0):
        bmesh.ops.create_cone(cols, cap_ends=True, segments=12, radius1=0.38 * S, radius2=0.34 * S, depth=5.4 * S, matrix=Matrix.Translation(P(x, y, 4.45)))
for k in range(5):
    for x in (HX - 13.4,):
        q = P(x, HY - 6.0 + k * 3.0, 3.0)
        WIN.append((q.x, q.y, q.z, 1.6 * S, 2.6 * S, (-1, 0), 'rect'))
finish('columns', cols, M['shLacquer'], smooth_all=True)
box(gold, HX - 14.4, HY - 8.9, HX + 14.4, HY - 8.3, 7.0, 7.4)
ry_roof('lowerRoof', HX, HY, 7.2, 33.0, 21.5, 11.0, 5.0, 0.8)

# ------------------------------------------------------------------ the upper storey and its roof
box(lac, HX - 11.0, HY - 5.2, HX + 11.0, HY + 5.2, 9.0, 14.6)
for k in range(7):
    q = P(HX - 9.0 + 3.0 * k, HY - 5.2, 11.0)
    WIN.append((q.x, q.y, q.z, 1.8 * S, 2.4 * S, (0, -1), 'rect'))
for k in range(3):
    q = P(HX - 11.0, HY - 3.0 + 3.0 * k, 11.0)
    WIN.append((q.x, q.y, q.z, 1.6 * S, 2.4 * S, (-1, 0), 'rect'))
box(gold, HX - 11.3, HY - 5.5, HX + 11.3, HY + 5.5, 14.3, 14.8)
ry_roof('upperRoof', HX, HY, 14.7, 27.5, 16.0, 13.0, 5.8, 0.9)
for sx in (-1, 1):                                                          # the irimoya's little gables
    gx = HX + sx * 8.6
    pts = [(HY - 2.5, 18.0), (HY + 2.5, 18.0), (HY, 20.9)]
    yz(lac, pts, gx - 0.15, gx + 0.15)
    yz(gold, [(HY - 2.9, 17.8), (HY - 2.5, 17.8), (HY, 20.6), (HY + 2.5, 17.8), (HY + 2.9, 17.8), (HY, 21.3)], gx + sx * 0.15, gx + sx * 0.4)

# ------------------------------------------------------------------ the karahafu over the entrance
KW, KB, KH = 6.6, 7.6, 5.3


def kara(u, off=0.0):
    return KB + KH * (0.5 + 0.5 * math.cos(math.pi * u / KW)) + off


us = [-KW + 2 * KW * k / 32 for k in range(33)]
band = [(HX + u, kara(u, 0.55)) for u in us] + [(HX + u, kara(u)) for u in reversed(us)]
kar = bmesh.new()
xz(kar, band, HY - 11.6, HY - 4.8)
finish('karahafu', kar, M['shTile'], smooth_sides=False)
xz(lac, [(HX + u, kara(u) - 0.05) for u in us] + [(HX + KW, 7.2), (HX - KW, 7.2)], HY - 11.2, HY - 10.8)
xz(gold, [(HX + u, kara(u, -0.05)) for u in us] + [(HX + u, kara(u, -0.75)) for u in reversed(us)], HY - 11.75, HY - 11.45)
for x in (HX - 3.2, HX, HX + 3.2):                                         # carved panels under the curve
    q = P(x, HY - 11.2, 7.9 + (1.0 if x == HX else 0.0))
    CARVE.append((q.x, q.y, q.z, (2.6 if x == HX else 2.0) * S, (2.4 if x == HX else 1.5) * S, (0, -1), 'round'))
for sx in (-1, 1):
    box(lac, HX + sx * (KW - 0.6), HY - 11.6, HX + sx * KW, HY - 10.8, 1.75, 7.6)

finish('lacquer', lac, M['shLacquer'], smooth_sides=False)
finish('gilt', gold, M['shGilt'], smooth_sides=False)
finish('podium', podium, M['shPodium'], smooth_sides=False)

# ------------------------------------------------------------------ the north and south halls either side of the Una
for sx, mat in ((-1, 'shLacquer'), (1, 'shWood')):
    cx = sx * 31.0
    hall = bmesh.new()
    box(hall, cx - 6.0, -10.0, cx + 6.0, 13.0, 0.5, 5.6)
    finish(f'hall{sx}', hall, M[mat], smooth_sides=False)
    base = bmesh.new()
    box(base, cx - 6.8, -10.8, cx + 6.8, 13.8, -0.5, 0.6)
    finish(f'hallbase{sx}', base, M['shPodium'], smooth_sides=False)
    for k in range(6):
        q = P(cx - sx * 6.0, -7.5 + 3.8 * k, 1.3)
        WIN.append((q.x, q.y, q.z, 2.4 * S, 3.2 * S, (-sx, 0), 'rect'))
    for k in range(3):
        q = P(cx - 4.0 + 4.0 * k, -10.0, 1.3)
        WIN.append((q.x, q.y, q.z, 2.0 * S, 3.2 * S, (0, -1), 'rect'))
    ry_roof(f'hallRoof{sx}', cx, 1.5, 5.6, 15.0, 26.5, 4.0, 4.2, 0.5)
windows('openings', M['shDark'], WIN, depth=0.35 * S)
windows('carvings', M['shGilt'], CARVE, depth=0.4 * S)


# ------------------------------------------------------------------ the castle's curving limestone walls
def wall_r(a):
    return 47.0 + 2.5 * math.sin(2 * a + 0.7) + 1.5 * math.sin(3 * a - 0.4)


lime = bmesh.new()
NA = 140
for k in range(NA):
    a0, a1 = 2 * math.pi * k / NA, 2 * math.pi * (k + 1) / NA
    am = (a0 + a1) / 2
    front = max(0.0, -math.sin(am))
    hh = 8.0 - 5.6 * front ** 1.5
    if abs(math.cos(am)) < 0.09 and math.sin(am) < 0:
        continue                                                            # the way in at the front
    pts = []
    for a in (a0, a1):
        r = wall_r(a)
        pts.append((r, a))
    q = []
    for (r, a), e in ((pts[0], -1.4), (pts[1], -1.4), (pts[1], 1.4), (pts[0], 1.4)):
        q.append(((r + e) * math.cos(a), (r + e) * math.sin(a)))
    prism(lime, q, -0.5, hh)
    q2 = [((r + e) * math.cos(a), (r + e) * math.sin(a)) for (r, a), e in ((pts[0], -1.0), (pts[1], -1.0), (pts[1], 1.0), (pts[0], 1.0))]
    prism(lime, q2, hh, hh + 0.6)
finish('walls', lime, M['shLime'], smooth_sides=False)


def ground(x, y):
    return 0.0


def pick(z, nz, x, y):
    u, v = x / S, y / S
    r, a = math.hypot(u, v), math.atan2(v, u)
    if r > wall_r(a) - 1.0:
        return 0
    if abs(u) < 22.5 and -14.0 < v < 14.6:
        return 3 if abs(u) < 1.9 else 2
    if abs(u) < 1.9 and v < -14.0:
        return 3
    return 1


terrain('ground', ground, [M['grass'], M['gravel'], M['shUna'], M['shPath']], pick, rings=180, segs=640)

LEAF, LEAFD = [], []
for k in range(420):
    a = rng.uniform(0, 2 * math.pi)
    if wall_r(a) + 3.0 > RC - 4.6:
        continue
    r = rng.uniform(wall_r(a) + 3.0, RC - 4.6)
    u, v = r * math.cos(a), r * math.sin(a)
    if v < -30.0 and abs(u) < 16.0:
        continue
    q = P(u, v, rng.uniform(4.0, 7.0))
    (LEAF if k % 3 else LEAFD).append(((q.x, q.y, q.z), rng.uniform(2.2, 3.4) * S, 0.85))
for x, y in ((-28.0, 30.0), (28.0, 30.0), (-30.0, -24.0), (30.0, -25.0), (-20.0, 38.0), (20.0, 38.0)):
    for j in range(6):
        q = P(x + rng.uniform(-2.6, 2.6), y + rng.uniform(-2.6, 2.6), rng.uniform(5.0, 8.5))
        (LEAF if j % 3 else LEAFD).append(((q.x, q.y, q.z), rng.uniform(2.4, 3.4) * S, 0.85))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
blob_cloud('leavesDark', M['leafDark'], LEAFD, subdivisions=2)

SC = 1.75 * S / 0.075 * 1.5
for k, (x, y) in enumerate(((-8.0, -6.0), (-3.0, 2.0), (6.0, -2.0), (12.0, 6.0), (-15.0, 8.0), (1.0, -11.0), (16.0, -8.0), (-11.0, -12.0),
                            (0.5, 9.0), (8.0, 11.0))):
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(-17.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('shuri-castle')

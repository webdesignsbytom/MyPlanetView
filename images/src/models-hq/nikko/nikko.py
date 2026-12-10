# Nikkō's Tōshō-gū in the high-quality look (hq.py), laid out in metres (drawn nearer together, the
# buildings a little larger against the cedars): the Yōmeimon gate on its stone terrace, white and gold,
# its columns white, its lintels and walls covered in carving in every colour, tier on tier of brackets
# in green, blue and gold under a balcony with its railing, the upper storey and the black-lacquered
# hip-and-gable roof with its curved karahafu gable in front, gold on every ridge end and corner; the
# carved and painted corridor walls running off either side under their black roofs; the court below with
# its rows of stone lanterns, the granite torii and the water pavilion; the vermilion five-storey pagoda
# on the left; the giant cedars all round; and in front, brought nearer from down the hill, the
# vermilion Shinkyō bridge arching over the Daiya River. The carved figures (the three monkeys, the
# sleeping cat, the gate's guardians and its dragons) are sculpture and are left out.
# Run: blender -b --factory-startup -P nikko.py -- nikko-1024.png 1024 nikko.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1617)
M['nkMoss'] = material('nkMoss', '#5f7d3d', 0.9, vary='#4f6c33', vary_scale=10, bump=0.3, bump_scale=160)
bpy.data.objects['turf'].data.materials[0] = M['nkMoss']
M['nkBank'] = masonry('nkBank', '#8d887c', '#6a655c', scale=60.0, vary='#7f7a6f')
M['nkGravel'] = material('nkGravel', '#c2bdb1', 0.95, vary='#b3ada1', vary_scale=120, bump=0.35, bump_scale=900)
M['nkPave'] = masonry('nkPave', '#b9b3a6', '#938c7e', scale=45.0, vary='#aaa497')
M['nkStone'] = masonry('nkStone', '#a8a296', '#827c70', scale=34.0, vary='#9a9488')
M['nkGranite'] = material('nkGranite', '#a3a097', 0.85, vary='#8f8c84', vary_scale=40, bump=0.3, bump_scale=300)
M['nkWhite'] = material('nkWhite', '#f4f1e9', 0.6, vary='#ebe7dc', vary_scale=30)
M['nkTile'] = banded(material('nkTile', '#2c2d30', 0.45, vary='#25262a', vary_scale=18, bump=0.12, bump_scale=220), 'Z', 220.0, 0.25)
M['nkLacquer'] = material('nkLacquer', '#1c1b1b', 0.3, coat=0.4)
M['nkVermilion'] = material('nkVermilion', '#c9452c', 0.6, vary='#bb3e28', vary_scale=30)
M['nkCarve'] = mosaic('nkCarve', [(0.3, '#d4a636'), (0.2, '#3f8f6b'), (0.18, '#3b6fa8'), (0.12, '#c8442e'), (0.2, '#f3efe6')], scale=70.0, mortar='#3a3226', rough=0.55)
M['nkBracket'] = mosaic('nkBracket', [(0.35, '#3f8f6b'), (0.3, '#3b6fa8'), (0.25, '#d4a636'), (0.1, '#f3efe6')], scale=55.0, mortar='#2a2520', rough=0.55)
M['nkGoldCarve'] = mosaic('nkGoldCarve', [(0.6, '#d9ae3e'), (0.15, '#3f8f6b'), (0.1, '#c8442e'), (0.15, '#f3efe6')], scale=60.0, mortar='#6b5122', rough=0.4)
M['nkCedar'] = material('nkCedar', '#2f5233', 0.85, vary='#284a2d', vary_scale=12, bump=0.45, bump_scale=110)
M['nkCedar2'] = material('nkCedar2', '#3a6038', 0.85, vary='#335633', vary_scale=12, bump=0.45, bump_scale=110)
M['nkMaple'] = material('nkMaple', '#c8452c', 0.8, vary='#b13a25', vary_scale=14, bump=0.4, bump_scale=110)
M['nkMaple2'] = material('nkMaple2', '#e2802e', 0.8, vary='#d06f26', vary_scale=14, bump=0.4, bump_scale=110)
M['nkBark'] = material('nkBark', '#7a4a32', 0.85, vary='#6a3f2a', vary_scale=40, bump=0.3, bump_scale=200)

S = 0.043               # metres to the tile's units
CX0, CY0 = -3.0, 4.0
RC = (PLINTH_R - 0.006) / S
L, W = 1.6, 0.3          # the land's height, the river's
YR = -20.0               # the river's middle


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def H(x, y):
    return W + (L - W) * smoothstep(3.0, 4.4, abs(y - YR))


def ground(z, nz, x, y):
    if abs(y / S + CY0 - YR) > 4.8:
        return 0
    if z / S < W + 0.08:
        return 1
    return 2 if nz < 0.9 else 0


land = terrain('ground', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S * (1.0 - smoothstep(1.30, 1.49, math.hypot(xs, ys))),
               [M['nkMoss'], M['water'], M['nkBank']], ground, rings=150, segs=480)
BEFORE = set(bpy.data.objects)
WHITE, TILE, LACQ, GOLD, CARVE, BRACKET, GCARVE, VERM, GRANITE, STONE = (bmesh.new() for _ in range(10))
DARK = []


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def cbox(bm, cx, cy, w, d, z0, z1):
    box(bm, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, z0, z1)


def post(bm, x, y, z0, z1, r=0.3, segs=12, taper=0.92):
    c = P(x, y, z0)
    h = (z1 - z0) * S
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r * S, radius2=r * taper * S, depth=h,
                          matrix=Matrix.Translation((c.x, c.y, c.z + h / 2)))


def rod(bm, p0, p1, t):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    m = Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((t, t, d.length, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def ring(cx, cy, w, d, z, lift=0.0, n=8):
    """Points round a w x d rectangle at height z, n to a side, the corners lifted (the eaves curl up)."""
    pts = []
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for c in range(4):
        (ax, ay), (bx, by) = corners[c], corners[(c + 1) % 4]
        for i in range(n):
            t = i / n
            u = abs(2 * t - 1)
            pts.append(P(cx + (ax + (bx - ax) * t) * w / 2, cy + (ay + (by - ay) * t) * d / 2, z + lift * u ** 3).to_tuple())
    return pts


def eaves(name, cx, cy, w, d, z, o, drop, top, ztop, lift=0.5, peak=None, hips=True, bells=True):
    """A roof: the soffit from the brackets (w x d, their top at z) out to the eaves `o` beyond, their
    edge `drop` lower with the corners curling up `lift`; the tiles up and in to `top` at ztop, or to a
    point at `peak`; dark hip ridges, gold fittings on the corners."""
    we, de = w + 2 * o, d + 2 * o
    ze = z - drop
    edge = ring(cx, cy, we, de, ze, lift)
    lip = ring(cx, cy, we + 0.15, de + 0.15, ze + 0.45, lift)
    tw, td = top
    mid = ring(cx, cy, we * 0.55 + tw * 0.45, de * 0.55 + td * 0.45, ze + 0.45 + (ztop - ze - 0.45) * 0.36, lift * 0.3)
    upper = ring(cx, cy, tw, td, ztop)
    loft(name + 'Soffit', M['nkLacquer'], [ring(cx, cy, w + 0.6, d + 0.6, z), edge], cap=False, smooth=True)
    loft(name + 'Lip', M['gold'], [edge, lip], cap=False, smooth=True)
    rings = [lip, mid, upper]
    if peak is not None:
        rings.append(ring(cx, cy, 0.05, 0.05, peak))
    loft(name, M['nkTile'], rings, cap=False, smooth=True)
    n = len(lip) // 4
    for c in range(4):
        if hips:
            pts = [lip[c * n], mid[c * n], upper[c * n]] + ([P(cx, cy, peak).to_tuple()] if peak is not None else [])
            for p0, p1 in zip(pts, pts[1:]):
                rod(LACQ, Vector(p0) + Vector((0, 0, 0.1 * S)), Vector(p1) + Vector((0, 0, 0.1 * S)), 0.36 * S)
        if bells:
            q = Vector(lip[c * n])
            rod(GOLD, q + Vector((0, 0, -0.1 * S)), q + Vector((0, 0, -0.9 * S)), 0.35 * S)


def irimoya(name, cx, cy, w, d, z, o, drop, run, zt, ridge, lift=0.5):
    """A hip-and-gable roof: the hipped skirt up to zt, then the gable to a ridge along x, its gilded,
    carved triangles set back under the barge boards, the black ridge with gold ends."""
    we, de = w + 2 * o, d + 2 * o
    wr, dr = we - 2 * run, de - 2 * run
    eaves(name, cx, cy, w, d, z, o, drop, (wr, dr), zt, lift)
    hy = dr / 2 + 0.25
    sec = [(-hy, zt - 0.35), (0.0, ridge), (hy, zt - 0.35), (hy, zt), (0.0, ridge + 0.35), (-hy, zt)]
    xa, xb = cx - wr / 2 - 0.25, cx + wr / 2 + 0.25
    add_prism(TILE, [TILE.verts.new(P(xa, cy + y, zz)) for y, zz in sec], [TILE.verts.new(P(xb, cy + y, zz)) for y, zz in sec])
    for s in (-1, 1):
        x = cx + s * (wr / 2 - 0.15)
        tri = [(-dr / 2, zt - 0.3), (dr / 2, zt - 0.3), (0.0, ridge - 0.08)]
        add_prism(GCARVE, [GCARVE.verts.new(P(x - 0.1, cy + y, zz)) for y, zz in tri], [GCARVE.verts.new(P(x + 0.1, cy + y, zz)) for y, zz in tri])
        for sy in (-1, 1):                                               # gold barge-board edges
            rod(GOLD, P(cx + s * (wr / 2 + 0.3), cy + sy * hy, zt - 0.2), P(cx + s * (wr / 2 + 0.3), cy, ridge + 0.2), 0.22 * S)
    box(LACQ, xa - 0.2, cy - 0.4, xb + 0.2, cy + 0.4, ridge + 0.15, ridge + 0.8)
    for x in (xa - 0.2, xb + 0.2):
        box(GOLD, x - 0.4, cy - 0.55, x + 0.4, cy + 0.55, ridge + 0.1, ridge + 1.6)
        box(GOLD, x - 0.15, cy - 0.15, x + 0.15, cy + 0.15, ridge + 1.6, ridge + 2.2)


def bracket_tiers(cx, cy, tiers, step=0.7):
    """Bracket sets as tiers of carved boxes stepping out, each with a row of gilded bracket ends."""
    for w, d, z0, z1 in tiers:
        cbox(BRACKET, cx, cy, w, d, z0, z1)
        for side in range(4):
            ln = w if side % 2 == 0 else d
            n = max(2, int(ln / step))
            for i in range(n):
                t = -ln / 2 + ln * (i + 0.5) / n
                if side == 0:
                    x, y = cx + t, cy - d / 2 - 0.08
                elif side == 1:
                    x, y = cx + w / 2 + 0.08, cy + t
                elif side == 2:
                    x, y = cx + t, cy + d / 2 + 0.08
                else:
                    x, y = cx - w / 2 - 0.08, cy + t
                cbox(GOLD, x, y, 0.22, 0.22, z1 - 0.22, z1 - 0.02)


def dark(x, y, z, w, h, nrm, shape='rect'):
    q = P(x, y, z)
    DARK.append((q.x, q.y, q.z, w * S, h * S, nrm, shape))


# ------------------------------------------------------------------ the terrace, its stair and parapet
ZT = L + 2.4
TER = [(-15.0, 6.0), (15.0, 6.0), (15.0, 60.0), (-15.0, 60.0)]
slab('terrace', M['nkStone'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in TER], G + (L - 0.2) * S, G + (ZT - 0.02) * S, margin=0.05)
slab('terraceTop', M['nkGravel'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in [(-14.85, 6.15), (14.85, 6.15), (14.85, 60.0), (-14.85, 60.0)]],
     G + (ZT - 0.05) * S, G + ZT * S, margin=0.056)
for k in range(10):                                                      # the stair up from the court
    y0 = 2.0 + 0.4 * k
    box(STONE, -3.2, y0, 3.2, 6.15, L - 0.1, L + 0.24 * (k + 1))
for s in (-1, 1):
    box(GRANITE, s * 3.2, 2.0, s * 3.7, 6.3, L - 0.1, ZT + 0.8)        # the stair's side walls
    box(GRANITE, s * 3.7, 6.2, s * 14.9, 6.55, ZT, ZT + 0.75)          # the parapet
    for k in range(9):
        cbox(GRANITE, s * (4.6 + 1.3 * k), 6.37, 0.42, 0.42, ZT, ZT + 1.0)

# ------------------------------------------------------------------ the Yōmeimon
GX, GY = 0.0, 13.0
Z1 = ZT + 1.0
cbox(STONE, GX, GY, 11.0, 8.4, ZT - 0.1, Z1)                             # its podium and steps
for k in range(3):
    cbox(STONE, GX, GY - 4.2 - 0.35 * (k + 0.5), 4.6, 0.36 * (2 * k + 1) + 0.01, ZT - 0.1, Z1 - 0.33 * k)
XS, YS = (-3.6, -1.2, 1.2, 3.6), (GY - 2.3, GY, GY + 2.3)
for x in XS:
    for y in YS:
        post(WHITE, x, y, Z1, Z1 + 4.4, r=0.32)
        post(GOLD, x, y, Z1, Z1 + 0.35, r=0.42, taper=1.0)
        post(GOLD, x, y, Z1 + 4.05, Z1 + 4.4, r=0.4, taper=1.0)
for s in (-1, 1):                                                        # the side bays, where the guardians sit
    box(WHITE, s * 1.25, GY - 2.05, s * 3.55, GY + 2.05, Z1, Z1 + 4.4)
    cbox(GOLD, s * 2.4, GY - 2.08, 2.0, 0.1, Z1 + 0.5, Z1 + 3.9)
    dark(s * 2.4, GY - 2.14, Z1 + 0.7, 1.7, 3.0, (0, -1))
    dark(s * 2.4, GY + 2.14, Z1 + 0.7, 1.7, 3.0, (0, 1))
    box(CARVE, s * 3.55, GY - 1.9, s * 3.68, GY + 1.9, Z1 + 0.6, Z1 + 3.9)   # the carved side walls
cbox(CARVE, GX, GY, 8.0, 5.3, Z1 + 4.4, Z1 + 5.3)                        # the carved lintels
cbox(LACQ, GX, GY, 8.1, 5.4, Z1 + 4.35, Z1 + 4.5)
cbox(GOLD, GX, GY, 8.12, 5.42, Z1 + 5.25, Z1 + 5.4)
bracket_tiers(GX, GY, [(8.4, 5.8, Z1 + 5.4, Z1 + 5.85), (9.0, 6.4, Z1 + 5.85, Z1 + 6.3), (9.6, 7.0, Z1 + 6.3, Z1 + 6.75)])
cbox(LACQ, GX, GY, 10.4, 7.8, Z1 + 6.75, Z1 + 7.15)                      # the balcony and its railing
cbox(GOLD, GX, GY, 10.5, 7.9, Z1 + 6.85, Z1 + 7.0)
BW, BD = 9.8, 7.2
for side in range(4):
    ln = BW if side % 2 == 0 else BD
    n = int(ln / 0.8)
    for i in range(n + 1):
        t = -ln / 2 + ln * i / n
        x, y = ((GX + t, GY - BD / 2), (GX + BW / 2, GY + t), (GX + t, GY + BD / 2), (GX - BW / 2, GY + t))[side]
        cbox(WHITE, x, y, 0.16, 0.16, Z1 + 7.15, Z1 + 8.1)
for z0, z1, bm in ((Z1 + 7.55, Z1 + 7.65, WHITE), (Z1 + 8.05, Z1 + 8.22, GOLD)):
    for sy in (-1, 1):
        box(bm, GX - BW / 2 - 0.1, GY + sy * BD / 2 - 0.1, GX + BW / 2 + 0.1, GY + sy * BD / 2 + 0.1, z0, z1)
    for sx in (-1, 1):
        box(bm, GX + sx * BW / 2 - 0.1, GY - BD / 2 - 0.1, GX + sx * BW / 2 + 0.1, GY + BD / 2 + 0.1, z0, z1)
UW, UD = 6.6, 4.0                                                        # the upper storey
cbox(WHITE, GX, GY, UW, UD, Z1 + 7.15, Z1 + 9.4)
for x in (-3.3, -1.1, 1.1, 3.3):
    for y in (GY - 2.0, GY + 2.0):
        post(WHITE, x, y, Z1 + 7.15, Z1 + 9.4, r=0.24)
for x in (-2.2, 0.0, 2.2):
    cbox(GOLD, x, GY - 2.02, 1.7, 0.08, Z1 + 7.5, Z1 + 9.1)
    dark(x, GY - 2.07, Z1 + 7.65, 1.45, 1.3, (0, -1))
for y in (GY - 1.0, GY + 1.0):
    cbox(GOLD, -3.32, y, 0.08, 1.5, Z1 + 7.5, Z1 + 9.1)
    dark(-3.37, y, Z1 + 7.65, 1.25, 1.3, (-1, 0))
cbox(CARVE, GX, GY, 6.9, 4.3, Z1 + 9.4, Z1 + 10.2)
cbox(LACQ, GX, GY, 7.0, 4.4, Z1 + 9.35, Z1 + 9.48)
bracket_tiers(GX, GY, [(7.4, 4.8, Z1 + 10.2, Z1 + 10.65), (8.2, 5.6, Z1 + 10.65, Z1 + 11.1), (9.0, 6.4, Z1 + 11.1, Z1 + 11.55)])
irimoya('gateRoof', GX, GY, 9.0, 6.4, Z1 + 11.55, 1.7, 0.9, 2.4, Z1 + 14.0, Z1 + 16.2, lift=1.05)
# the karahafu: a bell-curved gable over the front of the eaves, run back into the roof
KW, KH = 2.9, 1.9
KB = Z1 + 11.55 - 0.9 + 0.35
KY0, KY1 = GY - 4.8 - 0.25, GY - 2.2


def kara_z(u):
    return KB + KH * (1 + math.cos(math.pi * max(-1.0, min(1.0, u)))) / 2 + 0.25 * max(0.0, abs(u) - 0.85) / 0.15


N = 28
US = [-1 + 2 * j / N for j in range(N + 1)]
top = [(GX + KW * u, kara_z(u) + 0.8) for u in US]
bot = [(GX + KW * u, kara_z(u)) for u in reversed(US)]
add_prism(TILE, [TILE.verts.new(P(x, KY0, z)) for x, z in top + bot], [TILE.verts.new(P(x, KY1, z)) for x, z in top + bot])
barge_t = [(GX + KW * u, kara_z(u) + 0.05) for u in US]
barge_b = [(GX + KW * u, kara_z(u) - 0.55) for u in reversed(US)]
add_prism(GOLD, [GOLD.verts.new(P(x, KY0 - 0.12, z)) for x, z in barge_t + barge_b], [GOLD.verts.new(P(x, KY0 + 0.5, z)) for x, z in barge_t + barge_b])
UF = [-0.8 + 1.6 * j / 16 for j in range(17)]
face = [(GX + KW * 0.97 * u, kara_z(u) - 0.5) for u in UF][::-1] + [(GX - KW * 0.97 * 0.8, KB - 0.05), (GX + KW * 0.97 * 0.8, KB - 0.05)]
face = face[:17] + face[17:]
add_prism(GCARVE, [GCARVE.verts.new(P(x, KY0 + 0.35, z)) for x, z in face], [GCARVE.verts.new(P(x, KY1, z)) for x, z in face])

# ------------------------------------------------------------------ the corridors either side
def corridor(xa, ya, xb, yb):
    ang = math.atan2(yb - ya, xb - xa)
    ln = math.hypot(xb - xa, yb - ya)
    c, s = math.cos(ang), math.sin(ang)

    def at(u, v):
        return (xa + u * c - v * s, ya + u * s + v * c)

    def fb(bm, u0, v0, u1, v1, z0, z1):
        prism(bm, [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)], z0, z1)
    fb(WHITE, 0.0, -0.6, ln, 0.6, ZT - 0.05, ZT + 2.6)
    fb(CARVE, 0.0, -0.66, ln, 0.66, ZT + 2.6, ZT + 3.9)
    fb(LACQ, 0.0, -0.7, ln, 0.7, ZT + 3.9, ZT + 4.15)
    fb(GOLD, 0.0, -0.72, ln, 0.72, ZT + 4.15, ZT + 4.3)
    fb(BRACKET, 0.0, -0.9, ln, 0.9, ZT + 4.3, ZT + 4.7)
    n = max(1, int(ln / 2.4))
    for i in range(n + 1):
        fb(VERM, ln * i / n - 0.2, -0.72, ln * i / n + 0.2, 0.72, ZT - 0.05, ZT + 2.6)
    sec = [(-2.1, ZT + 4.25), (-2.1, ZT + 4.45), (0.0, ZT + 6.4), (2.1, ZT + 4.45), (2.1, ZT + 4.25), (0.0, ZT + 6.1)]
    add_prism(TILE, [TILE.verts.new(P(*at(-0.3, v), z)) for v, z in sec], [TILE.verts.new(P(*at(ln + 0.3, v), z)) for v, z in sec])
    fb(LACQ, -0.4, -0.3, ln + 0.4, 0.3, ZT + 6.1, ZT + 6.7)


for s in (-1, 1):
    corridor(s * 5.6, GY, s * 14.2, GY)
    corridor(s * 14.2, GY - 0.7 * 0 + 0.0, s * 14.2, 30.0)

# ------------------------------------------------------------------ the court: gravel, path, lanterns, torii, the water pavilion
slab('court', M['nkGravel'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in [(-15.0, -14.5), (15.0, -14.5), (15.0, 6.05), (-15.0, 6.05)]], G + (L - 0.05) * S, G + (L + 0.05) * S, margin=0.05)
slab('path', M['nkPave'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in [(-2.4, -15.6), (2.4, -15.6), (2.4, 2.1), (-2.4, 2.1)]], G + (L - 0.05) * S, G + (L + 0.12) * S, margin=0.05)


def lantern(x, y):
    q = P(x, y, L + 0.1)
    lathe(f'lantern{x}{y}', M['nkGranite'], [(0.75 * S, 0.0), (0.75 * S, 0.25 * S), (0.55 * S, 0.35 * S), (0.22 * S, 0.5 * S), (0.2 * S, 1.6 * S),
                                            (0.55 * S, 1.7 * S), (0.62 * S, 1.9 * S), (0.42 * S, 1.95 * S), (0.42 * S, 2.6 * S), (0.95 * S, 2.65 * S),
                                            (1.0 * S, 2.8 * S), (0.35 * S, 3.25 * S), (0.2 * S, 3.35 * S), (0.28 * S, 3.55 * S), (0.0, 3.8 * S)], q, segs=6)
    dark(x, y - 0.37, L + 2.15, 0.3, 0.36, (0, -1))


for y in (-8.5, -5.0, -1.5):
    for s in (-1, 1):
        lantern(s * 5.8, y)
        lantern(s * 8.6, y)
TY = -12.0                                                               # the granite torii
for s in (-1, 1):
    q = P(s * 3.5, TY, L)
    cylinder(f'toriiPillar{s}', M['nkGranite'], 0.55 * S, 7.6 * S, (q.x, q.y, q.z), segs=16, r2=0.45 * S)
    cylinder(f'toriiFoot{s}', M['nkGranite'], 0.8 * S, 0.5 * S, (q.x, q.y, q.z), segs=16, r2=0.7 * S)
box(GRANITE, -4.7, TY - 0.3, 4.7, TY + 0.3, L + 5.6, L + 6.2)            # the tie beam
box(GRANITE, -0.35, TY - 0.25, 0.35, TY + 0.25, L + 6.2, L + 7.3)
box(GRANITE, -0.9, TY - 0.32, 0.9, TY + 0.32, L + 6.35, L + 7.15)
KAS = [(-6.1, 7.95), (-4.5, 7.75), (-2.0, 7.62), (0.0, 7.6), (2.0, 7.62), (4.5, 7.75), (6.1, 7.95)]
sec = [(x, z) for x, z in KAS] + [(x, z + 0.55) for x, z in reversed(KAS)]
add_prism(GRANITE, [GRANITE.verts.new(P(x, TY - 0.45, L + z - 0.2)) for x, z in sec], [GRANITE.verts.new(P(x, TY + 0.45, L + z - 0.2)) for x, z in sec])
box(GRANITE, -5.2, TY - 0.33, 5.2, TY + 0.33, L + 7.0, L + 7.45)
OX, OY = 9.5, -4.0                                                       # the water pavilion
for sx in (-1, 1):
    for sy in (-1, 1):
        post(GRANITE, OX + sx * 1.6, OY + sy * 1.15, L, L + 2.7, r=0.22, segs=8, taper=1.0)
cbox(GRANITE, OX, OY, 2.6, 1.3, L, L + 0.85)
slab('basinWater', M['water'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in [(OX - 1.15, OY - 0.5), (OX + 1.15, OY - 0.5), (OX + 1.15, OY + 0.5), (OX - 1.15, OY + 0.5)]],
     G + (L + 0.6) * S, G + (L + 0.88) * S, margin=0.0)
cbox(BRACKET, OX, OY, 3.6, 2.7, L + 2.7, L + 3.2)
eaves('pavilionRoof', OX, OY, 3.6, 2.7, L + 3.2, 1.0, 0.35, (2.4, 0.3), L + 5.0, lift=0.45)

# ------------------------------------------------------------------ the five-storey pagoda
PX, PY = -23.5, 4.0
cbox(STONE, PX, PY, 8.6, 8.6, L - 0.1, L + 1.1)
for k in range(3):
    cbox(STONE, PX + 4.3 + 0.35 * (k + 0.5), PY, 0.36 * (2 * k + 1) + 0.01, 3.0, L - 0.1, L + 1.1 - 0.37 * k)
z = L + 1.1
for i in range(5):
    b = 5.6 - 0.5 * i
    h = 3.0 if i == 0 else 1.8
    cbox(VERM, PX, PY, b, b, z, z + h)
    for sx in (-1, 1):
        for sy in (-1, 1):
            post(VERM, PX + sx * (b / 2 - 0.1), PY + sy * (b / 2 - 0.1), z, z + h, r=0.22, taper=1.0)
    if i == 0:
        cbox(CARVE, PX, PY, b + 0.1, b + 0.1, z + 2.0, z + 3.0)
        for nrm, (dx, dy) in (((0, -1), (0, -1)), ((1, 0), (1, 0)), ((-1, 0), (-1, 0))):
            dark(PX + dx * (b / 2 + 0.03), PY + dy * (b / 2 + 0.03), z + 0.2, 1.6, 1.7, nrm)
    else:
        for nrm, (dx, dy) in (((0, -1), (0, -1)), ((1, 0), (1, 0)), ((-1, 0), (-1, 0))):
            dark(PX + dx * (b / 2 + 0.03), PY + dy * (b / 2 + 0.03), z + 0.3, 1.0, 1.1, nrm)
    zb = z + h + 0.8
    bracket_tiers(PX, PY, [(b + 0.6, b + 0.6, z + h, z + h + 0.4), (b + 1.3, b + 1.3, z + h + 0.4, zb)], step=0.8)
    nb = 5.6 - 0.5 * (i + 1)
    if i < 4:
        eaves(f'pagodaRoof{i}', PX, PY, b + 1.3, b + 1.3, zb, 1.8, 0.7, (nb + 0.4, nb + 0.4), zb + 1.0, lift=0.6)
        z = zb + 0.9
    else:
        eaves(f'pagodaRoof{i}', PX, PY, b + 1.3, b + 1.3, zb, 1.8, 0.7, (1.0, 1.0), zb + 1.8, lift=0.6, peak=zb + 2.1)
        z = zb + 1.9
q = P(PX, PY, z)
lathe('sorin', M['gold'], [(0.0, 0.0), (0.75 * S, 0.0), (0.75 * S, 0.5 * S), (0.55 * S, 0.6 * S), (0.85 * S, 1.0 * S), (0.2 * S, 1.3 * S)]
      + sum(([(0.2 * S, (1.5 + 0.5 * k) * S), (0.42 * S, (1.62 + 0.5 * k) * S), (0.2 * S, (1.74 + 0.5 * k) * S)] for k in range(9)), [])
      + [(0.2 * S, 6.2 * S), (0.5 * S, 6.6 * S), (0.3 * S, 7.0 * S), (0.0, 7.4 * S)], q, segs=14, smooth=True)

# ------------------------------------------------------------------ the Shinkyō bridge over the river
BL = 6.3                                                                # its half length


def deck_z(t):
    return L + 0.35 + 2.7 * (1 - t * t)


NB = 24
TS = [-1 + 2 * j / NB for j in range(NB + 1)]
for x0, x1, zoff0, zoff1, bm in ((-1.7, 1.7, -0.55, 0.0, VERM), (-1.55, 1.55, 0.0, 0.08, LACQ)):
    sec = [(YR + BL * t, deck_z(t) + zoff1) for t in TS] + [(YR + BL * t, deck_z(t) + zoff0 - 0.25 * (1 - abs(t))) for t in reversed(TS)]
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in sec], [bm.verts.new(P(x1, y, z)) for y, z in sec])
for s in (-1, 1):
    for j in range(0, NB + 1, 2):
        t = TS[j]
        y = YR + BL * t
        post(VERM, s * 1.55, y, deck_z(t) - 0.1, deck_z(t) + 1.05, r=0.11, segs=8, taper=1.0)
    for dz, r in ((0.95, 0.09), (0.5, 0.06)):
        tube(f'rail{s}{dz}', M['nkVermilion'], [P(s * 1.55, YR + BL * t, deck_z(t) + dz) for t in TS], r * S * 1.4)
    for t in (-1.0, 1.0):
        q = P(s * 1.55, YR + BL * t, deck_z(t) + 1.05)
        lathe(f'giboshi{s}{t}', M['gold'], [(0.0, 0.0), (0.2 * S, 0.05 * S), (0.24 * S, 0.25 * S), (0.1 * S, 0.5 * S), (0.0, 0.62 * S)], q, segs=10, smooth=True)
for y in (YR - 3.4, YR + 3.4):                                          # its stone piers
    for s in (-1, 1):
        t = (y - YR) / BL
        box(GRANITE, s * 1.25 - 0.5, y - 0.5, s * 1.25 + 0.5, y + 0.5, W - 0.4, deck_z(t) - 0.6)
for t in (-1.0, 1.0):                                                    # the abutments
    y = YR + BL * t
    box(STONE, -2.2, y - (0.9 if t < 0 else 0.1), 2.2, y + (0.1 if t < 0 else 0.9), W - 0.3, L + 0.35)

# ------------------------------------------------------------------ visitors
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-1.8, 1.8), rng.uniform(-13.0, 1.5)) for _ in range(7)]
SPOTS += [(rng.uniform(-12.0, 12.0), rng.uniform(-13.0, 4.0)) for _ in range(9)]
for k, (x, y) in enumerate(SPOTS):
    if any(abs(x - s * xx) < 0.9 and abs(y - yy) < 0.9 for s in (-1, 1) for xx in (5.8, 8.6) for yy in (-8.5, -5.0, -1.5)) or math.hypot(x - OX, y - OY) < 2.8:
        continue
    q = P(x, y, L + 0.1)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)
for k, x in enumerate((-1.5, 1.2, 3.0)):
    q = P(x, GY - 6.0, ZT)
    person(f'upper{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), ('white', 'red', 'blue')[k], scale=SC, z=q.z)

# ------------------------------------------------------------------ the cedars
TRUNK = bmesh.new()
C1, C2, CEDARS = [], [], []
for _ in range(5000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 3.5 or abs(y - YR) < 6.0 or y < YR:
        continue
    if (-16.5 < x < 16.5 and -15.5 < y < 33.0) or math.hypot(x - PX, y - PY) < 9.0:
        continue
    right, away = 0.848 * (x - CX0) - 0.53 * (y - CY0), 0.53 * (x - CX0) + 0.848 * (y - CY0)
    if away < 0.0 and abs(right) < 23.0:                                  # none in front, where they would hide the pagoda and the court
        continue
    if any(math.hypot(x - a, y - b) < 4.6 for a, b in CEDARS):
        continue
    CEDARS.append((x, y))
for x, y in CEDARS:
    h = rng.uniform(13.0, 18.0)
    zb = ZT if (-15 < x < 15 and y > 6) else L
    q0, q1 = P(x, y, zb - 0.2), P(x, y, zb + h * 0.5)
    bmesh.ops.create_cone(TRUNK, cap_ends=True, segments=8, radius1=0.5 * S, radius2=0.32 * S, depth=q1.z - q0.z, matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    for j in range(7):
        f = j / 6
        r = (2.6 - 2.0 * f) * rng.uniform(0.9, 1.1)
        c = P(x + rng.uniform(-0.4, 0.4), y + rng.uniform(-0.4, 0.4), zb + h * (0.38 + 0.56 * f))
        (C1 if (j + len(C1)) % 3 else C2).append((c.to_tuple(), r * S, 1.25))
MAPLES, MP1, MP2 = [], [], []                                          # autumn maples in front, low enough to see over
for _ in range(3000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 4.0 or abs(y - YR) < 5.5 or y < YR:
        continue
    if -19.0 < x < 18.0 or y > 0.0 or math.hypot(x - PX, y - PY) < 8.5:
        continue
    if any(math.hypot(x - a, y - b) < 4.4 for a, b in MAPLES + CEDARS):
        continue
    MAPLES.append((x, y))
    if len(MAPLES) >= 7:
        break
for k, (x, y) in enumerate(MAPLES):
    h = rng.uniform(4.5, 6.0)
    q0, q1 = P(x, y, L - 0.2), P(x, y, L + h * 0.5)
    bmesh.ops.create_cone(TRUNK, cap_ends=True, segments=7, radius1=0.25 * S, radius2=0.16 * S, depth=q1.z - q0.z, matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    for j in range(6):
        c = P(x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6), L + h * rng.uniform(0.65, 0.95))
        (MP1 if (k + j) % 3 else MP2).append((c.to_tuple(), rng.uniform(1.1, 1.5) * S, 0.75))
blob_cloud('maples', M['nkMaple'], MP1, subdivisions=2)
blob_cloud('maples2', M['nkMaple2'], MP2, subdivisions=2)
blob_cloud('cedars', M['nkCedar'], C1, subdivisions=2)
blob_cloud('cedars2', M['nkCedar2'], C2, subdivisions=2)
finish('trunks', TRUNK, M['nkBark'], smooth_sides=False)

for bm, name, mat in ((WHITE, 'white', 'nkWhite'), (TILE, 'tiles', 'nkTile'), (LACQ, 'lacquer', 'nkLacquer'), (GOLD, 'goldWork', 'gold'),
                      (CARVE, 'carving', 'nkCarve'), (BRACKET, 'brackets', 'nkBracket'), (GCARVE, 'gildedCarving', 'nkGoldCarve'),
                      (VERM, 'vermilion', 'nkVermilion'), (GRANITE, 'granite', 'nkGranite'), (STONE, 'stone', 'nkStone')):
    finish(name, bm, M[mat], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=0.25 * S)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('nikko')

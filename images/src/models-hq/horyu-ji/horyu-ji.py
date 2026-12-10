# Hōryū-ji in the high-quality look (hq.py), laid out in metres: the western precinct of the temple at
# Ikaruga, the oldest wooden buildings in the world: the five-storey pagoda and the Kondō, the golden
# hall, side by side on their stone platforms in a courtyard of white gravel; the roofed corridor round
# them, its faded red posts and white walls with lattice windows; the two-storey middle gate in its south
# side; the great lecture hall closing the north side, the sutra repository and the belfry either side
# of it on their flared white bases; grey tiled roofs with deep eaves curling up at the corners, the
# Kondō's dragon posts under its upper eaves, the pagoda's bronze finial with its nine rings, and the
# pines on the sandy grounds outside. The Niō guardians in the gate and the statues in the halls are
# sculpture and are left out.
# Run: blender -b --factory-startup -P horyu-ji.py -- horyu-ji-1024.png 1024 horyu-ji.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='gravel')
rng = random.Random(607)
M['hrWood'] = material('hrWood', '#a5573d', 0.75, vary='#954b34', vary_scale=40)
M['hrDark'] = material('hrDark', '#6b4431', 0.8, vary='#5e3b2a', vary_scale=40)
M['hrWhite'] = material('hrWhite', '#ece6d7', 0.7, vary='#e2dccb', vary_scale=30)
M['hrTile'] = banded(material('hrTile', '#5f6367', 0.55, vary='#54585c', vary_scale=18, bump=0.12, bump_scale=220), 'Z', 220.0, 0.25)
M['hrRidge'] = material('hrRidge', '#3b3e41', 0.5)
M['hrBoard'] = banded(material('hrBoard', '#7a6a5a', 0.8, vary='#6d5e4f', vary_scale=30), 'Z', 220.0, 0.2)
M['hrStone'] = masonry('hrStone', '#c4b9a5', '#a59a84', scale=30.0)
M['hrCourt'] = material('hrCourt', '#ece7dc', 0.9, vary='#e0dacd', vary_scale=90, bump=0.3, bump_scale=700)
M['hrLatBack'] = material('hrLatBack', '#2e2a26', 0.8)
M['hrDoor'] = material('hrDoor', '#5c3d2b', 0.7, vary='#50352a', vary_scale=60)
M['hrBronze'] = material('hrBronze', '#5a665c', 0.45, vary='#4c584f', vary_scale=20, metallic=0.6)
M['hrPine'] = material('hrPine', '#3d6039', 0.85, vary='#486a40', vary_scale=14, bump=0.3, bump_scale=90)

S = 0.029               # metres to the tile's units
Z0 = G + 0.002
CX0, CY0 = 0.0, 2.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def cbox(bm, cx, cy, w, d, z0, z1):
    box(bm, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, z0, z1)


def post(bm, x, y, z0, z1, r=0.26, segs=10):
    c = P(x, y, z0)
    h = (z1 - z0) * S
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r * S, radius2=r * 0.9 * S, depth=h,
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


BEFORE = set(bpy.data.objects)
WHITE, WOOD, DARK, STONE, RIDGE, TILE, BRONZE, TRUNKS = (bmesh.new() for _ in range(8))
DOORS, LATS, BARS, CLATS, CBARS = [], [], [], [], []


def eaves(name, cx, cy, w, d, z, o, drop, top, ztop, lift=0.5, mat='hrTile', peak=None, hips=True):
    """A storey's roof: the soffit from its brackets (w x d, their top at z) out to the deep eaves `o`
    beyond the walls, their edge `drop` lower with the corners curling up `lift`; the tiles then up and
    in to `top` (w, d) at ztop, or on to a point at `peak`; dark hip ridges on the corners."""
    we, de = w + 2 * o, d + 2 * o
    ze = z - drop
    edge = ring(cx, cy, we, de, ze, lift)
    lip = ring(cx, cy, we + 0.15, de + 0.15, ze + 0.5, lift)
    tw, td = top
    mid = ring(cx, cy, we * 0.55 + tw * 0.45, de * 0.55 + td * 0.45, ze + 0.5 + (ztop - ze - 0.5) * 0.36, lift * 0.3)
    upper = ring(cx, cy, tw, td, ztop)
    loft(name + 'Soffit', M['hrDark'], [ring(cx, cy, w + 0.8, d + 0.8, z), edge], cap=False, smooth=True)
    loft(name + 'Lip', M['hrRidge'], [edge, lip], cap=False, smooth=True)
    rings = [lip, mid, upper]
    if peak is not None:
        rings.append(ring(cx, cy, 0.05, 0.05, peak))
    loft(name, M[mat], rings, cap=False, smooth=True)
    if hips:
        n = len(lip) // 4
        for c in range(4):
            pts = [lip[c * n], mid[c * n], upper[c * n]] + ([P(cx, cy, peak).to_tuple()] if peak is not None else [])
            for p0, p1 in zip(pts, pts[1:]):
                rod(RIDGE, Vector(p0) + Vector((0, 0, 0.12 * S)), Vector(p1) + Vector((0, 0, 0.12 * S)), 0.42 * S)


def irimoya(name, cx, cy, w, d, z, o, drop, run, zt, ridge, lift=0.5):
    """A hip-and-gable roof over a w x d storey: the hipped skirt from the deep eaves up to zt, then the
    gable to a ridge along x, its triangles of wood set back under the barge boards, the ridge of dark
    tiles with raised ends."""
    we, de = w + 2 * o, d + 2 * o
    wr, dr = we - 2 * run, de - 2 * run
    eaves(name, cx, cy, w, d, z, o, drop, (wr, dr), zt, lift)
    hy = dr / 2 + 0.25
    sec = [(-hy, zt - 0.35), (0.0, ridge), (hy, zt - 0.35), (hy, zt), (0.0, ridge + 0.35), (-hy, zt)]
    bm = bmesh.new()
    xa, xb = cx - wr / 2 - 0.25, cx + wr / 2 + 0.25
    add_prism(bm, [bm.verts.new(P(xa, cy + y, zz)) for y, zz in sec], [bm.verts.new(P(xb, cy + y, zz)) for y, zz in sec])
    finish(name + 'Gable', bm, M['hrTile'], smooth_sides=False)
    for s in (-1, 1):
        x = cx + s * (wr / 2 - 0.15)
        tri = [(-dr / 2, zt - 0.3), (dr / 2, zt - 0.3), (0.0, ridge - 0.08)]
        add_prism(DARK, [DARK.verts.new(P(x - 0.1, cy + y, zz)) for y, zz in tri], [DARK.verts.new(P(x + 0.1, cy + y, zz)) for y, zz in tri])
    box(RIDGE, xa - 0.2, cy - 0.4, xb + 0.2, cy + 0.4, ridge + 0.15, ridge + 0.8)
    for x in (xa - 0.2, xb + 0.2):
        box(RIDGE, x - 0.35, cy - 0.55, x + 0.35, cy + 0.55, ridge + 0.1, ridge + 1.35)


def opening(x, y, z0, h, bw, nrm, kind, lats, bars):
    q = P(x, y, z0)
    if kind == 'D':
        DOORS.append((q.x, q.y, q.z, (bw - 0.7) * S, h * S, nrm, 'rect'))
        return
    lw = bw - 0.9
    lats.append((q.x, q.y, q.z, lw * S, h * S, nrm, 'rect'))
    tx, ty = -nrm[1], nrm[0]
    n = max(2, int(lw / 0.36))
    for b in range(n):
        u = -lw / 2 + lw * (b + 0.5) / n
        r = P(x + tx * u, y + ty * u, z0)
        bars.append((r.x, r.y, r.z, 0.1 * S, h * S, nrm, 'rect'))


def walls(cx, cy, w, d, z0, h, nx, ny, sides=None):
    """White walls between faded red posts, with sill and head beams; on each side its bays' doors (D),
    lattice windows (L) or plain wall (.)."""
    sides = sides or {}
    cbox(WHITE, cx, cy, w, d, z0, z0 + h)
    for i in range(nx + 1):
        x = cx - w / 2 + w * i / nx
        for y in (cy - d / 2, cy + d / 2):
            box(WOOD, x - 0.22, y - 0.12, x + 0.22, y + 0.12, z0, z0 + h)
    for j in range(1, ny):
        y = cy - d / 2 + d * j / ny
        for x in (cx - w / 2, cx + w / 2):
            box(WOOD, x - 0.12, y - 0.22, x + 0.12, y + 0.22, z0, z0 + h)
    for za, zb in ((z0 + 0.25, z0 + 0.6), (z0 + h - 0.55, z0 + h - 0.15)):
        cbox(WOOD, cx, cy, w + 0.16, d + 0.16, za, zb)
    hh = h - 1.15
    for side, (nx_, ny_) in (('S', (0, -1)), ('N', (0, 1)), ('W', (-1, 0)), ('E', (1, 0))):
        n = nx if side in 'SN' else ny
        for i, kind in enumerate(sides.get(side, '')[:n]):
            if kind == '.':
                continue
            if side in 'SN':
                bw = w / nx
                x, y = cx - w / 2 + bw * (i + 0.5), cy + ny_ * d / 2
            else:
                bw = d / ny
                x, y = cx + nx_ * w / 2, cy - d / 2 + bw * (i + 0.5)
            if kind == 'D':
                opening(x, y, z0 + 0.6, hh, bw, (nx_, ny_), 'D', LATS, BARS)
            else:
                opening(x, y, z0 + 0.6 + hh * 0.28, hh * 0.58, bw, (nx_, ny_), 'L', LATS, BARS)


def brackets(cx, cy, w, d, z0, z1, nx, ny):
    """The bracket sets under the eaves: a dark band round the storey's top, an arm at every post."""
    cbox(DARK, cx, cy, w + 0.6, d + 0.6, z0, z1)
    zm = z0 + (z1 - z0) * 0.4
    for i in range(nx + 1):
        x = cx - w / 2 + w * i / nx
        for s in (-1, 1):
            y = cy + s * (d / 2 + 0.55)
            box(WOOD, x - 0.28, y - 0.5, x + 0.28, y + 0.5, zm, z1 - 0.05)
    for j in range(ny + 1):
        y = cy - d / 2 + d * j / ny
        for s in (-1, 1):
            x = cx + s * (w / 2 + 0.55)
            box(WOOD, x - 0.5, y - 0.28, x + 0.5, y + 0.28, zm, z1 - 0.05)


def railing(cx, cy, w, d, z):
    """A balcony's deck and its railing."""
    cbox(DARK, cx, cy, w, d, z - 0.2, z)
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    for za, zb in ((z + 0.3, z + 0.4), (z + 0.7, z + 0.85)):
        box(WOOD, x0, y0, x1, y0 + 0.16, za, zb)
        box(WOOD, x0, y1 - 0.16, x1, y1, za, zb)
        box(WOOD, x0, y0 + 0.16, x0 + 0.16, y1 - 0.16, za, zb)
        box(WOOD, x1 - 0.16, y0 + 0.16, x1, y1 - 0.16, za, zb)
    for k in range(max(2, int(w / 1.3)) + 1):
        x = x0 + 0.08 + (w - 0.16) * k / max(2, int(w / 1.3))
        for y in (y0 + 0.08, y1 - 0.08):
            box(WOOD, x - 0.08, y - 0.08, x + 0.08, y + 0.08, z, z + 0.95)
    for k in range(1, max(2, int(d / 1.3))):
        y = y0 + 0.08 + (d - 0.16) * k / max(2, int(d / 1.3))
        for x in (x0 + 0.08, x1 - 0.08):
            box(WOOD, x - 0.08, y - 0.08, x + 0.08, y + 0.08, z, z + 0.95)


def platform(cx, cy, tiers, steps='SNEW', width=3.0):
    """A stone platform of one or two tiers ((w, d, z top), ...), a flight of steps in the middle of each side."""
    z = -0.2
    for w, d, zt in tiers:
        cbox(STONE, cx, cy, w, d, z, zt)
        z = zt
    w, d, top = tiers[0][0], tiers[0][1], tiers[-1][2]
    n = max(2, int(round(top / 0.3)))
    for side in steps:
        prev = 0.0
        for k in range(n):
            zt, ext = top * (n - k) / n, 0.38 * (k + 1)
            half = w / 2 if side in 'EW' else d / 2
            if side == 'S':
                box(STONE, cx - width / 2, cy - half - ext, cx + width / 2, cy - half - prev, -0.2, zt)
            elif side == 'N':
                box(STONE, cx - width / 2, cy + half + prev, cx + width / 2, cy + half + ext, -0.2, zt)
            elif side == 'W':
                box(STONE, cx - half - ext, cy - width / 2, cx - half - prev, cy + width / 2, -0.2, zt)
            else:
                box(STONE, cx + half + prev, cy - width / 2, cx + half + ext, cy + width / 2, -0.2, zt)
            prev = ext


# ------------------------------------------------------------------ the five-storey pagoda
PX, PY = -13.5, -1.0
platform(PX, PY, ((16.0, 16.0, 0.7), (14.2, 14.2, 1.5)))
KZ = 1.5
MW = 10.4                                                            # the pent skirt round the first storey
walls(PX, PY, MW, MW, KZ, 2.7, 5, 5, {s: 'LLDLL' for s in 'SNEW'})
cbox(DARK, PX, PY, MW + 0.4, MW + 0.4, KZ + 2.7, KZ + 2.95)
eaves('pagodaSkirt', PX, PY, MW, MW, KZ + 2.95, 1.5, 0.45, (6.1, 6.1), KZ + 3.4, lift=0.25, mat='hrBoard', hips=False)
SPEC = ((6.4, 4.0, 3.7), (5.6, 2.0, 3.5), (4.8, 1.9, 3.3), (4.0, 1.8, 3.1), (3.2, 1.6, 2.9))   # width, wall, eaves
z = KZ
for k, (w, h, o) in enumerate(SPEC):
    nb = 3 if k < 4 else 2
    zw = z if k == 0 else z - 0.3
    walls(PX, PY, w, w, zw, z + h - zw, nb, nb, {} if k == 0 else {s: ('LDL' if nb == 3 else 'LL') for s in 'SNEW'})
    zb = z + h + 0.9
    brackets(PX, PY, w, w, z + h, zb, nb, nb)
    if k < 4:
        wn = SPEC[k + 1][0]
        ztop = zb + 1.2
        eaves(f'pagodaRoof{k}', PX, PY, w, w, zb, o, 1.0, (wn - 0.3, wn - 0.3), ztop, lift=0.55)
        railing(PX, PY, wn + 1.3, wn + 1.3, ztop)
        z = ztop
    else:
        ztop = zb + 2.1
        eaves('pagodaRoof4', PX, PY, w, w, zb, o, 1.0, (1.2, 1.2), ztop, lift=0.5, peak=ztop + 0.25)
# the bronze finial: the dew basin, the upturned bowl, the lotus, nine rings, the water flame and the jewel
SZ = ztop - 0.3
cbox(BRONZE, PX, PY, 1.7, 1.7, SZ, SZ + 0.8)
lathe('fukubachi', M['hrBronze'], [(0.85 * S, 0.0), (0.8 * S, 0.4 * S), (0.5 * S, 0.75 * S), (0.0, 0.85 * S)], P(PX, PY, SZ + 0.8), segs=24, smooth=True)
lathe('ukebana', M['hrBronze'], [(0.3 * S, 0.0), (0.8 * S, 0.35 * S), (0.85 * S, 0.5 * S), (0.0, 0.5 * S)], P(PX, PY, SZ + 1.6), segs=24)
cylinder('sorinPole', M['hrBronze'], 0.16 * S, 6.4 * S, P(PX, PY, SZ + 2.0), segs=12)
for k in range(9):
    cylinder(f'kurin{k}', M['hrBronze'], (0.72 - 0.025 * k) * S, 0.15 * S, P(PX, PY, SZ + 2.3 + 0.44 * k), segs=24)
lathe('suien', M['hrBronze'], [(0.1 * S, 0.0), (0.7 * S, 0.35 * S), (0.75 * S, 0.7 * S), (0.4 * S, 1.1 * S), (0.0, 1.2 * S)], P(PX, PY, SZ + 6.5), segs=24, sy=0.25)
lathe('ryusha', M['hrBronze'], [(0.0, 0.0), (0.3 * S, 0.12 * S), (0.3 * S, 0.3 * S), (0.0, 0.42 * S)], P(PX, PY, SZ + 7.7), segs=16, smooth=True)
lathe('hoju', M['hrBronze'], [(0.0, 0.0), (0.3 * S, 0.15 * S), (0.35 * S, 0.4 * S), (0.0, 0.8 * S)], P(PX, PY, SZ + 8.1), segs=16, smooth=True)

# ------------------------------------------------------------------ the Kondō: the pent skirt, two storeys, the hip-and-gable roof
KX, KY = 16.0, -1.0
platform(KX, KY, ((25.0, 21.4, 0.8), (23.2, 19.6, 1.6)), width=4.0)
KZ2 = 1.6
walls(KX, KY, 19.4, 16.0, KZ2, 2.9, 7, 6, {'S': 'LLLDLLL', 'N': 'LLLDLLL', 'E': 'LLDDLL', 'W': 'LLDDLL'})
cbox(DARK, KX, KY, 19.8, 16.4, KZ2 + 2.9, KZ2 + 3.1)
eaves('kondoSkirt', KX, KY, 19.4, 16.0, KZ2 + 3.1, 1.5, 0.45, (13.7, 10.5), KZ2 + 4.1, lift=0.25, mat='hrBoard', hips=False)
walls(KX, KY, 14.0, 10.8, KZ2, 6.0, 5, 4)
brackets(KX, KY, 14.0, 10.8, KZ2 + 6.0, KZ2 + 7.0, 5, 4)
eaves('kondoRoof1', KX, KY, 14.0, 10.8, KZ2 + 7.0, 3.7, 1.0, (9.1, 6.1), 10.0, lift=0.6)
railing(KX, KY, 10.8, 7.8, 10.0)
walls(KX, KY, 9.4, 6.4, 9.7, 2.6, 4, 3, {'S': 'LDDL', 'N': 'LDDL', 'E': 'LDL', 'W': 'LDL'})
brackets(KX, KY, 9.4, 6.4, 12.3, 13.2, 4, 3)
irimoya('kondoRoof2', KX, KY, 9.4, 6.4, 13.2, 3.5, 1.0, 3.3, 14.9, 18.4, lift=0.6)
for sx in (-1, 1):                                                   # the dragon posts under the upper eaves' corners
    for sy in (-1, 1):
        post(WOOD, KX + sx * 7.9, KY + sy * 6.4, 8.8, 12.95, r=0.3)

# ------------------------------------------------------------------ the middle gate: two storeys, the passage through its middle bays
GX, GY = 0.0, -24.0
platform(GX, GY, ((13.8, 10.6, 0.8),), steps='SN', width=5.6)
for s in (-1, 1):                                                    # the guardians' rooms behind lattice
    walls(GX + s * 4.35, GY, 2.9, 8.4, 0.8, 4.2, 1, 3, {'S': 'L', 'N': 'L'})
for y in (-4.2, -1.4, 1.4, 4.2):
    post(WOOD, GX, GY + y, 0.8, 5.0, r=0.34)
for y in (-4.2, 4.2):
    box(WOOD, GX - 5.9, GY + y - 0.22, GX + 5.9, GY + y + 0.22, 4.4, 5.0)
brackets(GX, GY, 11.6, 8.4, 5.0, 5.9, 4, 3)
eaves('chumonRoof1', GX, GY, 11.6, 8.4, 5.9, 3.0, 0.9, (8.3, 5.5), 7.3, lift=0.5)
railing(GX, GY, 9.8, 7.0, 7.3)
walls(GX, GY, 8.6, 5.8, 7.0, 2.4, 4, 3, {'S': 'LLLL', 'N': 'LLLL', 'E': 'L.L', 'W': 'L.L'})
brackets(GX, GY, 8.6, 5.8, 9.4, 10.2, 4, 3)
irimoya('chumonRoof2', GX, GY, 8.6, 5.8, 10.2, 3.0, 0.9, 2.8, 11.6, 14.4)

# ------------------------------------------------------------------ the great lecture hall, the sutra repository and the belfry
HX, HY = 0.0, 27.5
platform(HX, HY, ((35.0, 17.0, 0.9),), steps='S', width=5.0)
walls(HX, HY, 32.0, 14.0, 0.9, 5.6, 9, 4, {'S': 'LDDDDDDDL', 'N': 'LLLLDLLLL', 'E': 'L..L', 'W': 'L..L'})
brackets(HX, HY, 32.0, 14.0, 6.5, 7.4, 9, 4)
irimoya('hallRoof', HX, HY, 32.0, 14.0, 7.4, 3.0, 0.9, 5.0, 9.6, 13.4)
for s, nm in ((-1, 'kyozo'), (1, 'shoro')):
    bx, by = s * 24.0, 24.0
    platform(bx, by, ((11.0, 8.0, 0.6),), steps='')
    loft(nm + 'Hakama', M['hrWhite'], [ring(bx, by, 10.0, 7.0, 0.6), ring(bx, by, 8.4, 5.4, 4.2)], cap=True, smooth=False)
    for sx in (-1, 1):                                               # the flared base's corner timbers
        for sy in (-1, 1):
            rod(WOOD, P(bx + sx * 5.0, by + sy * 3.5, 0.6), P(bx + sx * 4.2, by + sy * 2.7, 4.2), 0.36 * S)
    cbox(WOOD, bx, by, 8.8, 5.8, 4.0, 4.4)
    railing(bx, by, 9.8, 6.8, 4.6)
    walls(bx, by, 8.0, 5.0, 4.4, 2.8, 3, 2, {'S': 'LDL', 'N': 'LDL', 'E': 'LL', 'W': 'LL'})
    brackets(bx, by, 8.0, 5.0, 7.2, 7.9, 3, 2)
    irimoya(nm + 'Roof', bx, by, 8.0, 5.0, 7.9, 2.6, 0.8, 2.4, 9.1, 11.6)

# ------------------------------------------------------------------ the roofed corridor round the courtyard
XC, YC, CW, BAY = 34.0, 24.0, 1.9, 3.9
SEC = [(-3.2, 3.5), (3.2, 3.5), (3.2, 3.75), (0.0, 5.5), (-3.2, 3.75)]
SEGS = (((-XC, -YC), (-5.8, -YC)), ((5.8, -YC), (XC, -YC)), ((-XC, -YC), (-XC, YC)), ((XC, -YC), (XC, YC)),
        ((-XC, YC), (-28.6, YC)), ((-19.4, YC), (-15.8, YC)), ((15.8, YC), (19.4, YC)), ((28.6, YC), (XC, YC)))


def is_corner(p):
    return abs(abs(p.x) - XC) < 0.01 and abs(abs(p.y) - YC) < 0.01


for a, b in SEGS:
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    across = abs(u.y) > 0.5
    out = Vector((math.copysign(1.0, a.x), 0.0)) if across else Vector((0.0, math.copysign(1.0, a.y)))
    L = (b - a).length
    n = max(1, round(L / BAY))
    bay = L / n
    ca, cb = is_corner(a), is_corner(b)
    # the floor: the long runs reach over the corners, the cross runs stop at them
    fa = a - u * ((CW + 0.4) if ca and not across else (-(CW + 0.4) if ca else 0.5))
    fb = b + u * ((CW + 0.4) if cb and not across else (-(CW + 0.4) if cb else 0.5))
    p0, p1 = fa - out * (CW + 0.4), fb + out * (CW + 0.4)
    box(STONE, p0.x, p0.y, p1.x, p1.y, -0.2, 0.45)
    # the outer wall with its lattice windows, the posts, the beams
    wa = a - u * ((CW + 0.15) if across and ca else (CW if ca else 0.5))
    wb = b + u * ((CW + 0.15) if across and cb else (CW if cb else 0.5))
    q0, q1 = wa + out * (CW - 0.15), wb + out * (CW + 0.15)
    box(WHITE, q0.x, q0.y, q1.x, q1.y, 0.45, 3.45)
    for k in range(n + 1):
        c = a + u * bay * k
        i = c - out * CW
        if not ((k == 0 and ca) or (k == n and cb)):              # the corners have their own post
            post(WOOD, i.x, i.y, 0.45, 3.5)
        o_ = c + out * CW
        box(WOOD, o_.x - 0.22 * abs(u.x) - 0.25 * abs(out.x), o_.y - 0.22 * abs(u.y) - 0.25 * abs(out.y),
            o_.x + 0.22 * abs(u.x) + 0.25 * abs(out.x), o_.y + 0.22 * abs(u.y) + 0.25 * abs(out.y), 0.45, 3.45)
    for k in range(n):
        c = a + u * bay * (k + 0.5) + out * CW
        opening(c.x, c.y, 1.25, 1.5, bay, (out.x, out.y), 'L', CLATS, CBARS)
    for side, (z0, z1) in ((-1, (3.05, 3.45)), (1, (2.9, 3.2))):
        r0, r1 = a + out * (side * CW - 0.18), b + out * (side * CW + 0.18)
        box(WOOD, r0.x, r0.y, r1.x, r1.y, z0, z1)
    # the roof, its ridge
    ra = a - u * (0.0 if ca else 1.0)
    rb = b + u * (0.0 if cb else 1.0)
    add_prism(TILE, [TILE.verts.new(P(ra.x + out.x * s, ra.y + out.y * s, zz)) for s, zz in SEC],
              [TILE.verts.new(P(rb.x + out.x * s, rb.y + out.y * s, zz)) for s, zz in SEC])
    g0, g1 = ra - out * 0.3, rb + out * 0.3
    box(RIDGE, g0.x, g0.y, g1.x, g1.y, 5.35, 5.8)
for sx in (-1, 1):                                                   # the corners: a hipped cap, a post inside
    for sy in (-1, 1):
        cx, cy = sx * XC, sy * YC
        base = [TILE.verts.new(P(cx + ax * 3.2, cy + ay * 3.2, 3.5)) for ax, ay in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        top = [TILE.verts.new(P(cx + ax * 3.2, cy + ay * 3.2, 3.75)) for ax, ay in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        apex = TILE.verts.new(P(cx, cy, 5.5))
        TILE.faces.new(list(reversed(base)))
        for k in range(4):
            j = (k + 1) % 4
            TILE.faces.new((base[k], base[j], top[j], top[k]))
            TILE.faces.new((top[k], top[j], apex))
        for ax, ay in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            rod(RIDGE, P(cx + ax * 3.2, cy + ay * 3.2, 3.85), P(cx, cy, 5.6), 0.4 * S)
        post(WOOD, cx - sx * CW, cy - sy * CW, 0.45, 3.5)

# ------------------------------------------------------------------ the courtyard's white gravel and stone paths, the approach
slab('court', M['hrCourt'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in ((-XC + CW, -YC + CW), (XC - CW, -YC + CW), (XC - CW, YC - CW), (-XC + CW, YC - CW))], G, Z0 + 0.06 * S)
box(STONE, -1.3, GY + 5.3, 1.3, HY - 8.5, -0.2, 0.14)
box(STONE, PX + 8.0, PY - 1.2, KX - 12.5, PY + 1.2, -0.2, 0.15)
slab('approach', M['hrStone'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in ((-3.2, -80.0), (3.2, -80.0), (3.2, GY - 5.3), (-3.2, GY - 5.3))], G, Z0 + 0.12 * S)

# ------------------------------------------------------------------ pines on the grounds outside
PINE = []


def pine(x, y, h):
    ax, ay = rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0)
    rod(TRUNKS, P(x, y, -0.2), P(x + ax, y + ay, h * 0.85), 0.55 * S)
    for j in range(5):
        f = 0.45 + 0.13 * j
        q = P(x + ax * f + rng.uniform(-1.6, 1.6), y + ay * f + rng.uniform(-1.6, 1.6), h * f + 0.3)
        PINE.append((q.to_tuple(), rng.uniform(1.5, 2.3) * (1.2 - 0.35 * f) * S, 0.45))


SPOTS = []
for y in (-33.0, -39.5, -46.0):
    for x in (-8.0, 8.0):
        if rad(x, y) < RC - 6.0:
            SPOTS.append((x, y, rng.uniform(6.0, 7.5)))
for _ in range(600):
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if rad(x, y) > RC - 6.0 or (abs(x) < XC + 5.0 and abs(y) < YC + 5.5):
        continue
    if (abs(x) < 10.0 and y < -28.0) or (abs(x) < 21.0 and 18.0 < y < 41.0):
        continue
    if any(math.hypot(x - a, y - b) < 7.5 for a, b, _ in SPOTS):
        continue
    SPOTS.append((x, y, rng.uniform(6.0, 7.5) if y < -28.0 else rng.uniform(7.5, 10.5)))
    if len(SPOTS) >= 34:
        break
for x, y, h in SPOTS:
    pine(x, y, h)
blob_cloud('pines', M['hrPine'], PINE, subdivisions=2)

# ------------------------------------------------------------------ people on the approach and in the courtyard
SC = 1.75 * S / 0.075 * 1.5
SPOTS_P = [(rng.uniform(-2.4, 2.4), rng.uniform(-44.0, -31.0), 0.12) for _ in range(9)] + \
          [(rng.uniform(-0.9, 0.9), rng.uniform(-16.0, 15.0), 0.14) for _ in range(5)] + \
          [(rng.uniform(-4.0, 3.0), rng.uniform(-1.9, -0.1), 0.15) for _ in range(3)]
for k, (x, y, zz) in enumerate(SPOTS_P):
    if rad(x, y) > RC - 2.0:
        continue
    q = P(x, y, zz)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

# ------------------------------------------------------------------ the parts built in bulk
finish('white', WHITE, M['hrWhite'], smooth_sides=False)
finish('wood', WOOD, M['hrWood'], smooth_sides=False)
finish('dark', DARK, M['hrDark'], smooth_sides=False)
finish('stone', STONE, M['hrStone'], smooth_sides=False)
finish('ridges', RIDGE, M['hrRidge'], smooth_sides=False)
finish('corridorRoof', TILE, M['hrTile'], smooth_sides=False)
finish('finialBase', BRONZE, M['hrBronze'], smooth_sides=False)
finish('pineTrunks', TRUNKS, M['trunk'], smooth_sides=False)
windows('doors', M['hrDoor'], DOORS, depth=0.12 * S)
windows('lattice', M['hrLatBack'], LATS, depth=0.12 * S)
windows('latticeBars', M['hrWood'], BARS, depth=0.22 * S)
windows('corridorLattice', M['hrLatBack'], CLATS, depth=0.5 * S)
windows('corridorBars', M['hrWood'], CBARS, depth=0.62 * S)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('horyu-ji')

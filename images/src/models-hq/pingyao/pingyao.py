# The Ancient City of Pingyao in the high-quality look (hq.py), laid out in metres and turned to look up
# its main street: the Market Building (the Shilou) straddling the street on its brick arch, its two
# timber storeys of red columns and painted brackets under three tiers of curving roofs in yellow and
# green glazed tiles; the street of shops either side with their dark red lattice fronts, signboards and
# rows of red lanterns under grey tiled roofs; behind them the courtyard houses, their wings' roofs
# sloping into the courtyards in the Shanxi way; and across the back the city wall of grey brick, its
# battlements, the gate through it and the two-storey gate tower on top, with watch-houses along the
# wall; people in the street.
# Run: blender -b --factory-startup -P pingyao.py -- pingyao-1024.png 1024 pingyao.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1370)
S = 0.0315
TURN = math.radians(-22.0)

M['greyBrick'] = cavity(ashlar('pingyaoBrick', '#8f908b', '#6e6f6b', '#868782', 0.5, 0.25, S, rough=0.9), 0.02, 0.45)
M['wallBrick'] = cavity(ashlar('cityWallBrick', '#8a8780', '#6a6761', '#7f7c75', 0.6, 0.3, S, rough=0.9), 0.02, 0.45)
M['greyTile'] = banded(material('greyTile', '#5c5f62', 0.6, vary='#53565a', vary_scale=14, bump=0.1, bump_scale=200), 'X', 0.314 / (0.5 * S), strength=0.5)
M['greyTileY'] = banded(material('greyTileY', '#5c5f62', 0.6, vary='#53565a', vary_scale=14, bump=0.1, bump_scale=200), 'Y', 0.314 / (0.5 * S), strength=0.5)
M['glazedYellow'] = banded(material('shilouYellow', '#d9a52a', 0.25, vary='#cc9822', vary_scale=10, coat=0.5), 'Z', 0.314 / (0.45 * S), strength=0.4)
M['glazedGreen'] = banded(material('shilouGreen', '#3f7d4c', 0.25, vary='#367043', vary_scale=10, coat=0.5), 'Z', 0.314 / (0.45 * S), strength=0.4)
M['lacquer'] = material('pingyaoLacquer', '#8e2a24', 0.4, vary='#7f241f', vary_scale=20, coat=0.3)
M['shopWood'] = material('shopWood', '#6a2e22', 0.6, vary='#5b271d', vary_scale=30, bump=0.1, bump_scale=200)
M['lattice'] = material('lattice', '#3b2a22', 0.6)
M['dougong'] = striped('pingyaoDougong', ['#1e6f90', '#2f8a58', '#e2b33d', '#1e6f90', '#3a5fa8', '#2f8a58'], 'Z', 0.314 / (1.2 * S), rough=0.45)
M['lantern'] = material('lantern', '#d8302a', 0.5, sss=0.2)
M['sign'] = material('signboard', '#2a2420', 0.5)
M['signGold'] = material('signGold', '#c9a24a', 0.35, metallic=0.6)
M['street'] = masonry('pingyaoStreet', '#a19c92', '#7f7a71', scale=110, rough=0.88, vary='#958f85')
M['court'] = masonry('courtyardBrick', '#9b968c', '#7a756c', scale=160, rough=0.9, vary='#8f8a80')
bpy.data.objects['turf'].data.materials[0] = M['court']

WALL_Y0, WALL_Y1, WALL_H = 25.0, 35.0, 12.0


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def roof_point(t, edge, u, w, d, ridge, h, z0, kick):
    """A point on a Chinese hipped roof: t from the eave (0) to the ridge (1); edge 0..3 (front, right,
    back, left); u along that edge, -1 to 1. Its slopes curve hollow and its corners turn up."""
    hw = w / 2 - (w / 2 - ridge / 2) * t
    hd = max(0.3, d / 2 * (1 - t))
    z = z0 + h * t ** 1.55 + kick * (1 - t) ** 3 * abs(u) ** 3
    if edge == 0:
        return Vector((u * hw, -hd, z))
    if edge == 1:
        return Vector((hw, u * hd, z))
    if edge == 2:
        return Vector((-u * hw, hd, z))
    return Vector((-hw, -u * hd, z))


def cn_roof(name, mat, cx, cy, z0, w, d, ridge, h, kick, rolls=True):
    NU, NT = 14, 12
    bm = bmesh.new()
    rings = []
    for i in range(NT + 1):
        t = i / NT
        ring = []
        for e in range(4):
            for j in range(NU):
                u = -1 + 2 * j / NU
                q = roof_point(t, e, u, w, d, ridge, h, z0, kick)
                ring.append(bm.verts.new(P(cx + q.x, cy + q.y, q.z)))
        rings.append(ring)
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    finish(name, bm, mat, smooth_all=True)
    if rolls:
        rb = bmesh.new()
        for e in range(4):
            count = int((w if e % 2 == 0 else d) / 1.2)
            for j in range(count):
                u = -0.97 + 1.94 * (j + 0.5) / count
                pts = [roof_point(i / 8, e, u, w, d, ridge, h, z0 + 0.2, kick) for i in range(9)]
                for p0, p1 in zip(pts, pts[1:]):
                    a, b = P(cx + p0.x, cy + p0.y, p0.z), P(cx + p1.x, cy + p1.y, p1.z)
                    dv = b - a
                    if dv.length < 1e-6 or (e % 2 == 0 and abs(p0.y - p1.y) < 1e-6):
                        continue
                    rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                    bmesh.ops.create_cone(rb, cap_ends=True, segments=6, radius1=0.18 * S, radius2=0.18 * S, depth=dv.length, matrix=Matrix.Translation((a + b) / 2) @ rot)
        finish(name + 'Rolls', rb, mat, smooth_all=True)
    top = z0 + h
    box(name + 'Ridge', M['greyTile'] if mat is M['greyTile'] else M['glazedGreen'], P(cx, cy, top + 0.4), (max(ridge, 0.8) * S, 0.8 * S, 1.1 * S), bevel=0.001)
    for sx in (-1, 1):
        lathe(f'{name}Finial{sx}', mat, [(r * S, z * S) for r, z in ((0.5, 0), (0.6, 0.8), (0.4, 1.6), (0.6, 1.9), (0.0, 2.1))], P(cx + sx * ridge / 2, cy, top + 0.8), segs=8, smooth=True, sy=0.5)


def hall(name, cx, cy, z0, w, d, h, bays):
    """A timber storey: red columns round a lattice-walled core, painted brackets under the eaves."""
    box(name + 'Core', M['lattice'], P(cx, cy, z0 + h / 2), ((w - 1.6) * S, (d - 1.6) * S, h * S), bevel=0)
    cols = bmesh.new()
    for i in range(bays + 1):
        x = -w / 2 + w * i / bays
        for y in (-d / 2, d / 2):
            bmesh.ops.create_cone(cols, cap_ends=True, segments=10, radius1=0.32 * S, radius2=0.3 * S, depth=h * S, matrix=Matrix.Translation(P(cx + x, cy + y, z0 + h / 2)))
    for j in range(1, 3):
        y = -d / 2 + d * j / 3
        for x in (-w / 2, w / 2):
            bmesh.ops.create_cone(cols, cap_ends=True, segments=10, radius1=0.32 * S, radius2=0.3 * S, depth=h * S, matrix=Matrix.Translation(P(cx + x, cy + y, z0 + h / 2)))
    finish(name + 'Columns', cols, M['lacquer'], smooth_all=True)
    box(name + 'Beam', M['lacquer'], P(cx, cy, z0 + h - 0.4), ((w + 0.6) * S, (d + 0.6) * S, 0.8 * S), bevel=0)
    box(name + 'Brackets', M['dougong'], P(cx, cy, z0 + h + 0.5), ((w + 1.2) * S, (d + 1.2) * S, 1.0 * S), bevel=0)
    box(name + 'Rail', M['lacquer'], P(cx, cy, z0 + 0.5), ((w + 0.2) * S, (d + 0.2) * S, 1.0 * S), bevel=0)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the main street, paved down the middle
slab('mainStreet', M['street'], [(-5.0 * S, -2.0), (5.0 * S, -2.0), (5.0 * S, WALL_Y0 * S), (-5.0 * S, WALL_Y0 * S)], G, G + 0.25 * S, margin=0.006)

# ------------------------------------------------------------------ the Market Building straddling the street
MY = -9.0
block('shilouBase', M['greyBrick'], -8.0, 8.0, MY - 6.0, MY + 6.0, -0.2, 7.5)
block('shilouBaseCap', M['greyBrick'], -8.4, 8.4, MY - 6.4, MY + 6.4, 7.5, 8.1)
ARCH = []
for sy in (-1, 1):
    c = P(0.0, MY + sy * 6.02, 0)
    ARCH.append((c.x, c.y, G + 0.25 * S, 5.0 * S, 5.6 * S, (0, sy), 'round'))
glazed('shilouArch', ARCH, M['greyBrick'], glass=M['shadow'], depth=0.5 * S, bars=False)
c = P(0.0, MY - 6.45, 0)                                  # the tablet over the arch
box('shilouTablet', M['sign'], (c.x, c.y, G + 6.4 * S), (3.4 * S, 0.2 * S, 1.2 * S), bevel=0)
box('shilouTabletRim', M['signGold'], (c.x, c.y + 0.02 * S, G + 6.4 * S), (3.8 * S, 0.16 * S, 1.6 * S), bevel=0)
POST = bmesh.new()                                        # the base's balustrade
for e, (x0, y0, x1, y1) in enumerate(((-8.0, MY - 6.0, 8.0, MY - 6.0), (8.0, MY - 6.0, 8.0, MY + 6.0), (8.0, MY + 6.0, -8.0, MY + 6.0), (-8.0, MY + 6.0, -8.0, MY - 6.0))):
    L = math.hypot(x1 - x0, y1 - y0)
    for k in range(int(L / 1.4) + 1):
        t = k / int(L / 1.4)
        bmesh.ops.create_cube(POST, size=1.0, matrix=Matrix.Translation(P(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 8.6)) @ Matrix.Diagonal((0.25 * S, 0.25 * S, 1.0 * S, 1)))
    bmesh.ops.create_cube(POST, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, 9.05)) @ Matrix.Diagonal(((abs(x1 - x0) + 0.25) * S, (abs(y1 - y0) + 0.25) * S, 0.15 * S, 1)))
finish('shilouBalustrade', POST, M['lacquer'], smooth_sides=False)
hall('shilou1', 0.0, MY, 8.1, 11.0, 8.0, 4.6, 5)
cn_roof('shilouRoof1', M['glazedGreen'], 0.0, MY, 13.6, 15.4, 12.4, 11.0, 2.4, 1.0)
hall('shilou2', 0.0, MY, 15.6, 9.0, 6.6, 3.8, 3)
cn_roof('shilouRoof2', M['glazedYellow'], 0.0, MY, 20.3, 13.6, 11.0, 6.0, 4.2, 1.1)
box('shilouGable', M['lacquer'], P(0.0, MY, 23.2), (6.2 * S, 3.2 * S, 2.4 * S), bevel=0)
cn_roof('shilouRoof3', M['glazedYellow'], 0.0, MY, 23.9, 8.4, 5.6, 5.2, 2.6, 0.8)
box('shilouSign', M['sign'], P(0.0, MY - 4.4, 17.2), (2.8 * S, 0.2 * S, 1.4 * S), bevel=0)
box('shilouSignRim', M['signGold'], P(0.0, MY - 4.38, 17.2), (3.2 * S, 0.14 * S, 1.8 * S), bevel=0)

# ------------------------------------------------------------------ the city wall across the back, its battlements, the gate and the gate tower
R_EDGE = 1.46
xs = [x for x in range(-90, 91, 2) if math.hypot(x * S, WALL_Y1 * S) < R_EDGE]
WX0, WX1 = xs[0], xs[-1]
bm = bmesh.new()
for sgn, xa, xb in ((-1, WX0, -3.6), (1, 3.6, WX1)):
    prof = [(WALL_Y0, -0.2), (WALL_Y1, -0.2), (WALL_Y1 - 0.8, WALL_H), (WALL_Y0 + 0.8, WALL_H)]
    add_prism(bm, [bm.verts.new(P(xa, y, z)) for y, z in prof], [bm.verts.new(P(xb, y, z)) for y, z in prof])
finish('cityWall', bm, M['wallBrick'], smooth_sides=False)
block('gateArchTop', M['wallBrick'], -3.6, 3.6, WALL_Y0 + 0.4, WALL_Y1 - 0.4, 7.0, WALL_H)
c = P(0.0, WALL_Y0 + 0.38, 0)
glazed('gateway', [(c.x, c.y, G, 6.4 * S, 7.4 * S, (0, -1), 'round')], M['greyBrick'], glass=M['shadow'], depth=0.6 * S, bars=False)
BAT = bmesh.new()
for x in range(int(WX0), int(WX1) + 1, 2):
    if math.hypot(x * S, WALL_Y1 * S) > R_EDGE - 0.02:
        continue
    bmesh.ops.create_cube(BAT, size=1.0, matrix=Matrix.Translation(P(x, WALL_Y1 - 1.2, WALL_H + 0.9)) @ Matrix.Diagonal((1.2 * S, 0.7 * S, 1.8 * S, 1)))
bmesh.ops.create_cube(BAT, size=1.0, matrix=Matrix.Translation(P((WX0 + WX1) / 2, WALL_Y1 - 1.2, WALL_H + 0.35)) @ Matrix.Diagonal(((WX1 - WX0) * S, 0.7 * S, 0.7 * S, 1)))
bmesh.ops.create_cube(BAT, size=1.0, matrix=Matrix.Translation(P((WX0 + WX1) / 2, WALL_Y0 + 1.1, WALL_H + 0.5)) @ Matrix.Diagonal(((WX1 - WX0) * S, 0.5 * S, 1.0 * S, 1)))
finish('battlements', BAT, M['wallBrick'], smooth_sides=False)
GY = (WALL_Y0 + WALL_Y1) / 2
block('gateTowerBase', M['greyBrick'], -10.0, 10.0, GY - 5.5, GY + 5.5, WALL_H, WALL_H + 1.0)
hall('gateTower1', 0.0, GY, WALL_H + 1.0, 17.0, 8.6, 5.4, 5)
cn_roof('gateTowerRoof1', M['greyTile'], 0.0, GY, WALL_H + 7.0, 21.0, 12.6, 15.0, 2.6, 1.0)
hall('gateTower2', 0.0, GY, WALL_H + 9.4, 14.0, 7.0, 4.4, 5)
cn_roof('gateTowerRoof2', M['greyTile'], 0.0, GY, WALL_H + 14.4, 18.0, 11.0, 11.0, 4.6, 1.2)
for wx in (-30.0, 30.0):                                 # watch-houses along the wall
    if abs(wx) * S > 1.3:
        continue
    block(f'watchHouse{wx}', M['greyBrick'], wx - 3.5, wx + 3.5, GY - 3.0, GY + 3.0, WALL_H, WALL_H + 4.0)
    cn_roof(f'watchHouseRoof{wx}', M['greyTile'], wx, GY, WALL_H + 4.0, 9.0, 8.0, 3.0, 2.6, 0.6, rolls=False)

# ------------------------------------------------------------------ the shops lining the street, with their signboards and lanterns
WIN, LANT = [], []
k = 0
SHOPS = []
for sx in (-1, 1):
    y = -52.0
    while y < WALL_Y0 - 1.0:
        w = rng.uniform(6.0, 9.0)
        y0, y1 = y + 0.2, min(WALL_Y0 - 1.5, y + w - 0.2)
        y += w
        if y1 - y0 < 4.0:
            continue
        if MY - 7.0 < y1 and y0 < MY + 7.0:
            y = MY + 7.0
            continue
        reach = min(math.sqrt(max(0.0, ((R_EDGE - 0.03) / S) ** 2 - yy ** 2)) for yy in (y0, y1)) - 0.6
        outer = min(14.0, reach)
        if outer - 5.2 < 4.5:
            continue
        x0, x1 = sorted((sx * 5.2, sx * outer))
        h = rng.choice((5.0, 5.5, 7.5, 8.0))
        SHOPS.append((x0, x1, y0, y1))
        block(f'shop{k}', M['greyBrick'], x0, x1, y0, y1, -0.2, h)
        fx = sx * 5.2
        c = P(fx - sx * 0.05, (y0 + y1) / 2, 0)
        box(f'shopFront{k}', M['shopWood'], (c.x, c.y, G + 1.7 * S), (0.2 * S, (y1 - y0 - 0.8) * S, 3.4 * S), bevel=0)
        LAT = []
        n = max(2, int((y1 - y0) / 1.6))
        for i in range(n):
            yy = y0 + 0.6 + (y1 - y0 - 1.2) * (i + 0.5) / n
            c2 = P(fx - sx * 0.16, yy, 0)
            WIN.append((c2.x, c2.y, G + 0.5 * S, 1.0 * S, 2.4 * S, (-sx, 0), 'rect'))
            if h > 6.0:
                c2 = P(fx - sx * 0.03, yy, 0)
                WIN.append((c2.x, c2.y, G + 4.6 * S, 0.9 * S, 1.6 * S, (-sx, 0), 'rect'))
        c = P(fx - sx * 0.7, (y0 + y1) / 2, 0)               # the signboard over the shop
        box(f'shopSign{k}', M['sign'], (c.x, c.y, G + 3.9 * S), (0.15 * S, (y1 - y0) * 0.6 * S, 0.9 * S), bevel=0)
        box(f'shopSignRim{k}', M['signGold'], (c.x - sx * 0.02 * S, c.y, G + 3.9 * S), (0.1 * S, (y1 - y0) * 0.66 * S, 1.1 * S), bevel=0)
        for i in range(max(2, int((y1 - y0) / 2.4))):        # the red lanterns under the eaves
            yy = y0 + 0.8 + (y1 - y0 - 1.6) * i / max(1, max(2, int((y1 - y0) / 2.4)) - 1)
            LANT.append(P(fx - sx * 1.3, yy, h - 1.3))
        bm = bmesh.new()                                     # the roof, its eaves over the street
        ridge_x = sx * (5.2 + outer) / 2
        prof = [(sx * 3.6, h - 0.4), (ridge_x, h + 3.0), (sx * (outer + 0.4), h - 0.2)]
        add_prism(bm, [bm.verts.new(P(x, y0 - 0.3, z)) for x, z in prof], [bm.verts.new(P(x, y1 + 0.3, z)) for x, z in prof])
        finish(f'shopRoof{k}', bm, M['greyTileY'], smooth_sides=False)
        k += 1
glazed('shopLattice', WIN, M['shopWood'], glass=M['lattice'], depth=0.12 * S, bars=True)
LB = bmesh.new()
for p in LANT:
    bmesh.ops.create_uvsphere(LB, u_segments=10, v_segments=6, radius=0.42 * S, matrix=Matrix.Translation(p) @ Matrix.Diagonal((1.0, 1.0, 1.25, 1)))
finish('lanterns', LB, M['lantern'], smooth_all=True)
LT = bmesh.new()
for p in LANT:
    bmesh.ops.create_cube(LT, size=1.0, matrix=Matrix.Translation(p + Vector((0, 0, 0.62 * S))) @ Matrix.Diagonal((0.4 * S, 0.4 * S, 0.14 * S, 1)))
    bmesh.ops.create_cube(LT, size=1.0, matrix=Matrix.Translation(p - Vector((0, 0, 0.62 * S))) @ Matrix.Diagonal((0.4 * S, 0.4 * S, 0.14 * S, 1)))
finish('lanternCaps', LT, M['signGold'], smooth_sides=False)

# ------------------------------------------------------------------ the courtyard houses behind the shops, their roofs sloping into the courtyards
CW, CT, CD = [], [], []
COURTS = []
GL = []
q = 0
for sx in (-1, 1):
    for gx in range(3):
        for gy in range(5):
            xa = sx * (16.0 + gx * 20.0)
            xb = xa + sx * 18.0
            x0, x1 = sorted((xa, xb))
            y0 = -52.0 + gy * 19.0
            y1 = y0 + 17.5
            if y1 > WALL_Y0 - 2.0:
                y1 = WALL_Y0 - 2.0
            if y1 - y0 < 11.0:
                continue
            if max(math.hypot(xx * S, yy * S) for xx in (x0, x1) for yy in (y0, y1)) > R_EDGE - 0.02:
                continue
            COURTS.append((x0, x1, y0, y1))
            # the main hall across the north end, the side wings, the south wall with its gate
            block(f'court{q}Hall', M['greyBrick'], x0, x1, y1 - 6.0, y1, -0.2, 5.5)
            gable_roof(f'court{q}HallRoof', M['greyTile'], x0 * S, x1 * S, (y1 - 6.0) * S, y1 * S, G + 5.5 * S, 2.6 * S, over=0.6 * S, along='x')
            for side in (-1, 1):
                wx0, wx1 = (x0, x0 + 4.5) if side < 0 else (x1 - 4.5, x1)
                block(f'court{q}Wing{side}', M['greyBrick'], wx0, wx1, y0 + 2.0, y1 - 6.4, -0.2, 4.2)
                bm = bmesh.new()                             # a single slope, high on the outside, falling into the courtyard
                outer, inner = (wx0 - 0.4, wx1 + 0.6) if side < 0 else (wx1 + 0.4, wx0 - 0.6)
                prof = [(outer, 4.2), (inner, 3.6), (inner, 3.9), (outer, 6.8)]
                add_prism(bm, [bm.verts.new(P(x, y0 + 1.6, z)) for x, z in prof], [bm.verts.new(P(x, y1 - 6.2, z)) for x, z in prof])
                finish(f'court{q}WingRoof{side}', bm, M['greyTileY'], smooth_sides=False)
                fx = wx1 if side < 0 else wx0
                for i in range(2):
                    yy = y0 + 4.0 + (y1 - y0 - 11.0) * (i + 0.5) / 2
                    c = P(fx - side * 0.03, yy, 0)
                    CW.append((c.x, c.y, G + 1.0 * S, 1.6 * S, 1.8 * S, (-side, 0), 'rect'))
            block(f'court{q}SouthWall', M['greyBrick'], x0, x1, y0, y0 + 1.0, -0.2, 3.4)
            gable_roof(f'court{q}SouthWallCap', M['greyTile'], x0 * S, x1 * S, y0 * S, (y0 + 1.0) * S, G + 3.4 * S, 0.5 * S, over=0.3 * S, along='x')
            for i in range(3):
                xx = x0 + (x1 - x0) * (i + 0.5) / 3
                c = P(xx, y1 - 6.03, 0)
                CW.append((c.x, c.y, G + 1.0 * S, 2.2 * S, 2.6 * S, (0, -1), 'rect'))
            c = P((x0 + x1) / 2 + rng.uniform(-2.0, 2.0), (y0 + y1) / 2 - 2.5, 0)
            r = rng.uniform(2.2, 2.9)
            CT.append(((c.x, c.y, G + (2.8 + r * 0.9) * S), r * S, 0.95))
            cylinder(f'court{q}Trunk', M['trunk'], 0.3 * S, 3.0 * S, (c.x, c.y, G), segs=8)
            c = P((x0 + x1) / 2, y0 - 0.03, 0)
            CD.append((c.x, c.y, G, 2.0 * S, 2.8 * S, (0, -1), 'rect'))
            for d in (-1, 1):                                # a pair of red lanterns at the gate
                GL.append(P((x0 + x1) / 2 + d * 1.7, y0 - 0.5, 2.6))
            q += 1

# ------------------------------------------------------------------ smaller houses filling the rest of the town out to the rim
TAKEN = [(a - 0.6, b + 0.6, c - 0.6, d + 0.6) for a, b, c, d in COURTS + SHOPS]
f = 0
for sx in (-1, 1):
    for gx in range(8):
        for gy in range(10):
            xa = sx * (15.5 + gx * 10.0)
            x0, x1 = sorted((xa, xa + sx * 9.0))
            y0 = -50.0 + gy * 8.6
            y1 = min(y0 + 7.8, WALL_Y0 - 1.5)
            if y1 - y0 < 5.0:
                continue
            if max(math.hypot(xx * S, yy * S) for xx in (x0, x1) for yy in (y0, y1)) > R_EDGE - 0.03:
                continue
            if any(x0 < b and a < x1 and y0 < d and c < y1 for a, b, c, d in TAKEN):
                continue
            TAKEN.append((x0, x1, y0, y1))
            h = rng.choice((3.8, 4.2, 4.6))
            block(f'house{f}', M['greyBrick'], x0, x1, y0, y1, -0.2, h)
            gable_roof(f'house{f}Roof', M['greyTile'], x0 * S, x1 * S, y0 * S, y1 * S, G + h * S, 2.2 * S, over=0.5 * S, along='x')
            for i in range(2):
                xx = x0 + (x1 - x0) * (i + 0.5) / 2 + (1.2 if i == 0 else -1.2)
                c = P(xx, y0 - 0.03, 0)
                (CD if i == 0 else CW).append((c.x, c.y, G + (0.0 if i == 0 else 1.0) * S, (1.6 if i == 0 else 1.8) * S, (2.6 if i == 0 else 1.6) * S, (0, -1), 'rect'))
            if rng.random() < 0.45:
                c = P(x0 + (x1 - x0) * rng.uniform(0.3, 0.7), y1 + 0.2, 0)
                if math.hypot(c.x, c.y) < R_EDGE - 0.12:
                    r = rng.uniform(1.6, 2.2)
                    CT.append(((c.x, c.y, G + (2.4 + r * 0.9) * S), r * S, 0.95))
                    cylinder(f'house{f}Trunk', M['trunk'], 0.25 * S, 2.6 * S, (c.x, c.y, G), segs=8)
            f += 1
for sx in (-1, 1):                                       # and little ones in the curve of the rim
    for gx in range(12):
        for gy in range(14):
            xa = sx * (5.6 + gx * 6.8)
            x0, x1 = sorted((xa, xa + sx * 6.2))
            y0 = -50.0 + gy * 6.4
            y1 = min(y0 + 5.6, WALL_Y0 - 1.5)
            if y1 - y0 < 4.0:
                continue
            if max(math.hypot(xx * S, yy * S) for xx in (x0, x1) for yy in (y0, y1)) > R_EDGE - 0.03:
                continue
            if any(x0 < b and a < x1 and y0 < d and c < y1 for a, b, c, d in TAKEN):
                continue
            TAKEN.append((x0 - 0.4, x1 + 0.4, y0 - 0.4, y1 + 0.4))
            h = rng.choice((3.4, 3.8, 4.2))
            block(f'house{f}', M['greyBrick'], x0, x1, y0, y1, -0.2, h)
            gable_roof(f'house{f}Roof', M['greyTile'], x0 * S, x1 * S, y0 * S, y1 * S, G + h * S, 1.8 * S, over=0.4 * S, along='x')
            c = P((x0 + x1) / 2, y0 - 0.03, 0)
            CD.append((c.x, c.y, G, 1.5 * S, 2.4 * S, (0, -1), 'rect'))
            f += 1

def clear_of(x, y, gap):
    return all(not (a - gap < x < b + gap and c - gap < y < d + gap) for a, b, c, d in TAKEN)


for gx in range(-60, 61, 5):                              # trees in the gardens left in the curve of the rim
    for gy in range(-60, int(WALL_Y0) - 2, 5):
        x, y = gx + rng.uniform(-1.2, 1.2), gy + rng.uniform(-1.2, 1.2)
        r = rng.uniform(1.7, 2.4)
        if abs(x) < 6.0 + r or math.hypot(x, y) * S > R_EDGE - 0.03 - r * S:
            continue
        if not clear_of(x, y, r + 0.1):
            continue
        TAKEN.append((x - r, x + r, y - r, y + r))
        c = P(x, y, 0)
        CT.append(((c.x, c.y, G + (2.4 + r * 0.9) * S), r * S, 0.95))
        cylinder(f'garden{gx}_{gy}Trunk', M['trunk'], 0.25 * S, 2.6 * S, (c.x, c.y, G), segs=8)

blob_cloud('courtTrees', M['leaf'], CT)
GB = bmesh.new()
for p in GL:
    bmesh.ops.create_uvsphere(GB, u_segments=10, v_segments=6, radius=0.38 * S, matrix=Matrix.Translation(p) @ Matrix.Diagonal((1.0, 1.0, 1.25, 1)))
finish('gateLanterns', GB, M['lantern'], smooth_all=True)
glazed('courtGates', CD, M['greyBrick'], glass=M['lacquer'], depth=0.3 * S, bars=False)
glazed('courtWindows', CW, M['shopWood'], glass=M['lattice'], depth=0.1 * S, bars=True)

# ------------------------------------------------------------------ people in the street
for k2 in range(24):
    x, y = rng.uniform(-3.8, 3.8), rng.uniform(-46.0, WALL_Y0 - 3.0)
    if MY - 6.5 < y < MY + 6.5 and abs(x) > 2.0:
        continue
    c = P(x, y, 0.25)
    person(f'p{k2}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k2 % 6], z=c.z, scale=0.4)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('pingyao')

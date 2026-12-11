# The Shaolin Monastery in the high-quality look (hq.py), laid out in metres (its courtyards drawn
# fewer and closer, and the Pagoda Forest brought up beside it): the mountain gate at the head of its
# steps, its red walls, columns and door under the grey tiled hipped roof curving up at its corners,
# the black name board over the door; the red compound walls under their tiled copings, running back
# up the slope in terraces; the Hall of the Heavenly Kings, the bell and drum towers, and the great
# Mahavira Hall with its double roof at the top, each on its stone platform with steps up the middle;
# the grey-paved courtyards with old cypresses; beside it the Pagoda Forest, the monks' brick and stone
# stupas of many shapes and heights; Mount Song rising behind with its pines; people.
# Run: blender -b --factory-startup -P shaolin.py -- shaolin-1024.png 1024 shaolin.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(495)
S = 0.0215              # metres to the tile's units
SHIFT = -8.0            # everything moved forward, so the halls stand in the middle
RC = 1.48 / S

M['lacquer'] = material('slLacquer', '#a1302a', 0.4, vary='#8f2a25', vary_scale=20, coat=0.3)
M['slLattice'] = material('slLattice', '#6b2620', 0.5, vary='#5d211c', vary_scale=40)
M['dougong'] = striped('slDougong', ['#2b6f74', '#3d7f52', '#c9a54a', '#2b6f74', '#3a5f8a', '#3d7f52'], 'Z', 140.0, rough=0.45)
M['cnTile'] = banded(material('slTile', '#62676c', 0.45, vary='#585d62', vary_scale=10, coat=0.25), 'Z', 140.0, strength=0.45)
M['slStone'] = cavity(masonry('slStone', '#aca89e', '#86827a', scale=60.0, rough=0.85, vary='#9f9b91'), 0.015, 0.55)
M['slPave'] = masonry('slPave', '#b9b5ab', '#99958c', scale=90.0, rough=0.85, vary='#adaa9f')
M['slBrick'] = cavity(material('slBrick', '#8e8c88', 0.8, vary='#83817d', vary_scale=40, bump=0.2, bump_scale=500), 0.015, 0.55)
M['slGrass'] = material('slGrass', '#7c8a4c', 0.9, vary='#6e7c42', vary_scale=16, bump=0.3, bump_scale=200)
M['slRock'] = layered('slRock', ['#8f877b', '#7f786d', '#a0988b'], scale=7.0, distortion=2.5, rough=0.9, bump=0.6, bump_scale=90, axis='Z')
M['slEarth'] = material('slEarth', '#b8a284', 0.9, vary='#a99476', vary_scale=40, bump=0.3, bump_scale=400)
M['black'] = material('slBoard', '#17171a', 0.35)
M['gilt'] = material('slGilt', '#c19a3e', 0.35, metallic=0.6)
BRICKS = [cavity(material(f'stupa{k}', c, 0.85, vary=v, vary_scale=30, bump=0.25, bump_scale=500), 0.01, 0.6) for k, (c, v) in enumerate((('#b59d82', '#a68f75'), ('#a28f7b', '#94826f'), ('#c6b9a4', '#b8aa94'), ('#9e9a92', '#918d85'), ('#b9a68d', '#aa977e')))]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


TERR = [(-31.0, 0.8), (-11.0, 2.2), (22.0, 3.6), (38.0, 5.0)]     # each terrace's front (y) and level
YB = 58.0               # the compound's back wall
XW = 20.0               # the compound's side walls


def level(y):
    lv = TERR[0][1]
    for yf, z in TERR:
        if y >= yf:
            lv = z
    return lv


def ground(x, y):
    """The slope up to Mount Song behind; inside the compound, just under each terrace's level."""
    out = 0.06 * (y + 42.0) + 9.0 * smooth((y - 46.0) / 18.0) + 2.5 * math.exp(-((x + 42.0) ** 2 + (y - 18.0) ** 2) / 260.0)
    f = smooth((XW + 1.0 - abs(x)) / 1.5) * smooth((y + 32.0) / 1.5) * smooth((YB + 1.0 - y) / 1.5)
    return max(0.0, out * (1 - f) + (level(y) - 0.6) * f)


def H(x, y):
    rim = smooth((1.48 - math.hypot(x, y)) / 0.3)
    return ground(x / S, y / S - SHIFT) * S * rim


def HG(x, y):
    return H(x * S, (y + SHIFT) * S) / S


land = terrain('slope', H, [M['slGrass'], M['slRock']], lambda z, nz, x, y: 1 if nz < 0.6 else 0, rings=180, segs=420)
bpy.data.objects['turf'].data.materials[0] = M['slGrass']
BEFORE = set(bpy.data.objects)


def P(x, y, z):
    return Vector((x * S, (y + SHIFT) * S, G + z * S))


STONE, PAVE, RED, TILES, BRICK = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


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


def cn_roof(name, cx, cy, z0, w, d, ridge, h, kick):
    """The roof's tiled surface, its tile rolls, its ridges and the finials at the ridge's ends."""
    NU, NT = 16, 14
    bm = bmesh.new()
    rings = []
    for i in range(NT + 1):
        t = i / NT
        ring = []
        for e in range(4):
            for j in range(NU):
                q = roof_point(t, e, -1 + 2 * j / NU, w, d, ridge, h, z0, kick)
                ring.append(bm.verts.new(P(cx + q.x, cy + q.y, q.z)))
        rings.append(ring)
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    finish(name, bm, M['cnTile'], smooth_all=True)
    rolls = bmesh.new()
    for e in range(4):
        count = int((w if e % 2 == 0 else d) / 1.3)
        for j in range(count):
            u = -0.97 + 1.94 * (j + 0.5) / count
            pts = [roof_point(i / 10, e, u, w, d, ridge, h, z0 + 0.22, kick) for i in range(11)]
            for p0, p1 in zip(pts, pts[1:]):
                if (e % 2 == 1 and abs(p0.y) < 0.4) or (e % 2 == 0 and p0.y == p1.y):
                    continue
                a, b = P(cx + p0.x, cy + p0.y, p0.z), P(cx + p1.x, cy + p1.y, p1.z)
                dv = b - a
                if dv.length < 1e-6:
                    continue
                rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                bmesh.ops.create_cone(rolls, cap_ends=True, segments=6, radius1=0.2 * S, radius2=0.2 * S, depth=dv.length, matrix=Matrix.Translation((a + b) / 2) @ rot)
    finish(name + 'Rolls', rolls, M['cnTile'], smooth_all=True)
    top = z0 + h
    box(name + 'Ridge', M['cnTile'], P(cx, cy, top + 0.5), (ridge * S, 0.9 * S, 1.3 * S), bevel=0.001)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = roof_point(0.0, 1 if sx > 0 else 3, sy * (1 if sx > 0 else -1), w, d, ridge, h, z0 + 0.45, kick)
            b = Vector((sx * ridge / 2, 0, top + 0.45))
            tube(f'{name}Hip{sx}{sy}', M['cnTile'], [P(cx + a.x + (b.x - a.x) * k / 8, cy + a.y + (b.y - a.y) * k / 8, a.z + (b.z - a.z) * (k / 8) ** 1.55 + kick * (1 - k / 8) ** 3) for k in range(9)], 0.45 * S)
        lathe(f'{name}Finial{sx}', M['cnTile'], [(r * S, z * S) for r, z in ((0.8, 0), (0.9, 1.2), (0.6, 2.4), (1.0, 2.8), (0.0, 3.0))], P(cx + sx * ridge / 2, cy, top + 1.0), segs=8, smooth=True, sy=0.5)


def body(name, cx, cy, z0, z1, w, d, bays_w, bays_d, lattice=True):
    """Red columns round the hall, red walls, lattice doors in the front bays, the painted brackets."""
    box(name + 'Wall', M['lacquer'], P(cx, cy, (z0 + z1) / 2), ((w - 1.4) * S, (d - 1.4) * S, (z1 - z0) * S), bevel=0)
    cols, lat = bmesh.new(), bmesh.new()
    for i in range(bays_w + 1):
        x = -w / 2 + w * i / bays_w
        for y in (-d / 2, d / 2):
            bmesh.ops.create_cone(cols, cap_ends=True, segments=12, radius1=0.42 * S, radius2=0.38 * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(cx + x, cy + y, (z0 + z1) / 2)))
    for j in range(1, bays_d):
        y = -d / 2 + d * j / bays_d
        for x in (-w / 2, w / 2):
            bmesh.ops.create_cone(cols, cap_ends=True, segments=12, radius1=0.42 * S, radius2=0.38 * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(cx + x, cy + y, (z0 + z1) / 2)))
    finish(name + 'Columns', cols, M['lacquer'], smooth_all=True)
    if lattice:
        bw = w / bays_w
        for i in range(bays_w):
            x = -w / 2 + bw * (i + 0.5)
            f0 = P(cx + x, cy - d / 2 + 0.68, z0 + 0.3)
            hh, ww = (z1 - z0) - 1.6, bw - 1.1
            for u in (-ww / 2, ww / 2):
                bmesh.ops.create_cube(lat, size=1.0, matrix=Matrix.Translation(f0 + Vector((u * S, 0, hh / 2 * S))) @ Matrix.Diagonal((0.22 * S, 0.18 * S, hh * S, 1)))
            for zz in (0.0, hh * 0.42, hh):
                bmesh.ops.create_cube(lat, size=1.0, matrix=Matrix.Translation(f0 + Vector((0, 0, zz * S))) @ Matrix.Diagonal((ww * S, 0.18 * S, 0.22 * S, 1)))
            for j in range(1, 5):
                bmesh.ops.create_cube(lat, size=1.0, matrix=Matrix.Translation(f0 + Vector(((-ww / 2 + ww * j / 5) * S, 0, hh * 0.71 * S))) @ Matrix.Diagonal((0.09 * S, 0.11 * S, hh * 0.58 * S, 1)))
            for j in range(1, 4):
                bmesh.ops.create_cube(lat, size=1.0, matrix=Matrix.Translation(f0 + Vector((0, 0, (hh * 0.42 + hh * 0.58 * j / 4) * S))) @ Matrix.Diagonal((ww * S, 0.11 * S, 0.09 * S, 1)))
        finish(name + 'Lattice', lat, M['slLattice'], smooth_sides=False)
    box(name + 'Brackets', M['dougong'], P(cx, cy, z1 + 0.25), ((w + 1.1) * S, (d + 1.1) * S, 1.6 * S), bevel=0)


def platform(cx, cy, w, d, z0, z1):
    """A stone platform with its steps up the middle of the front."""
    box3(STONE, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, z0 - 1.0, z1)
    n = max(2, int(round((z1 - z0) / 0.22)))
    for j in range(n):
        zz = z0 + (z1 - z0) * (j + 1) / n
        box3(STONE, cx - 2.6, cy - d / 2 - (n - j) * 0.36, cx + 2.6, cy - d / 2 + 0.2, z0 - 0.3, zz)


# ------------------------------------------------------------------ the terraces, their paving and the compound's walls
for k, (yf, z) in enumerate(TERR):
    yb = TERR[k + 1][0] if k + 1 < len(TERR) else YB
    box3(STONE, -XW, yf, XW, yb + (0.5 if k + 1 < len(TERR) else 0.0), z - 3.0, z - 0.15)
    box3(PAVE, -XW + 0.4, yf + 0.3, XW - 0.4, yb + (0.5 if k + 1 < len(TERR) else 0.0), z - 0.3, z)
    if k:                                               # steps up from the terrace below
        z0 = TERR[k - 1][1]
        n = max(2, int(round((z - z0) / 0.22)))
        for j in range(n):
            box3(STONE, -3.0, yf - (n - j) * 0.36, 3.0, yf + 0.2, z0 - 0.3, z0 + (z - z0) * (j + 1) / n)


def red_wall(x0, y0, x1, y1, z0, z1):
    """A red wall under its little tiled coping."""
    box3(RED, x0, y0, x1, y1, z0, z1)
    if abs(x1 - x0) > abs(y1 - y0):
        cy = (y0 + y1) / 2
        add_prism(TILES, [TILES.verts.new(P(x, y, z1)) for x, y in ((x0 - 0.4, y0 - 0.45), (x1 + 0.4, y0 - 0.45), (x1 + 0.4, y1 + 0.45), (x0 - 0.4, y1 + 0.45))],
                  [TILES.verts.new(P(x, y, z1 + 0.85)) for x, y in ((x0 - 0.4, cy - 0.05), (x1 + 0.4, cy - 0.05), (x1 + 0.4, cy + 0.05), (x0 - 0.4, cy + 0.05))])
    else:
        cx = (x0 + x1) / 2
        add_prism(TILES, [TILES.verts.new(P(x, y, z1)) for x, y in ((x0 - 0.45, y0 - 0.4), (x1 + 0.45, y0 - 0.4), (x1 + 0.45, y1 + 0.4), (x0 - 0.45, y1 + 0.4))],
                  [TILES.verts.new(P(x, y, z1 + 0.85)) for x, y in ((cx - 0.05, y0 - 0.4), (cx + 0.05, y0 - 0.4), (cx + 0.05, y1 + 0.4), (cx - 0.05, y1 + 0.4))])


L0, L1, L2, L3 = (z for _, z in TERR)
GY = -11.0              # the gate's middle
for sx in (-1, 1):
    red_wall(*sorted((sx * 7.6, sx * XW)), GY - 0.6, GY + 0.6, L0 - 0.5, L1 + 3.2)
    for k, (yf, z) in enumerate(TERR[1:], start=1):
        yb = TERR[k + 1][0] if k + 1 < len(TERR) else YB
        red_wall(sx * XW - 0.6, yf, sx * XW + 0.6, yb + (0.6 if k + 1 < len(TERR) else 0.6), z - 3.0, z + 3.2)
red_wall(-XW - 0.6, YB - 0.6, XW + 0.6, YB + 0.6, L3 - 3.0, L3 + 3.2)

# ------------------------------------------------------------------ the mountain gate
platform(0.0, GY, 18.0, 10.0, L0, L1)
GW, GD, GH = 15.0, 8.0, 5.8
box('gateWall', M['lacquer'], P(0.0, GY, L1 + GH / 2), ((GW - 1.0) * S, (GD - 1.0) * S, GH * S), bevel=0)
COLS = bmesh.new()
for x in (-GW / 2, -2.4, 2.4, GW / 2):
    for y in (GY - GD / 2, GY + GD / 2):
        bmesh.ops.create_cone(COLS, cap_ends=True, segments=12, radius1=0.42 * S, radius2=0.38 * S, depth=GH * S, matrix=Matrix.Translation(P(x, y, L1 + GH / 2)))
finish('gateColumns', COLS, M['lacquer'], smooth_all=True)
box('gateDoor', M['door'], P(0.0, GY - GD / 2 + 0.42, L1 + 2.0), (3.2 * S, 0.3 * S, 4.0 * S), bevel=0)
STUDS = bmesh.new()
for i in range(5):
    for j in range(5):
        for sx in (-1, 1):
            bmesh.ops.create_icosphere(STUDS, subdivisions=1, radius=0.08 * S, matrix=Matrix.Translation(P(sx * (0.35 + i * 0.26), GY - GD / 2 + 0.24, L1 + 0.8 + j * 0.62)))
finish('doorStuds', STUDS, M['gilt'], smooth_all=True)
box('nameBoard', M['black'], P(0.0, GY - GD / 2 + 0.3, L1 + 4.85), (3.6 * S, 0.22 * S, 1.2 * S), bevel=0.0005)
box('nameFrame', M['gilt'], P(0.0, GY - GD / 2 + 0.36, L1 + 4.85), (3.9 * S, 0.12 * S, 1.45 * S), bevel=0.0005)
for k in range(3):
    box(f'nameChar{k}', M['gilt'], P(-1.05 + k * 1.05, GY - GD / 2 + 0.18, L1 + 4.85), (0.62 * S, 0.06 * S, 0.62 * S), bevel=0)
box('gateBrackets', M['dougong'], P(0.0, GY, L1 + GH + 0.25), ((GW + 1.1) * S, (GD + 1.1) * S, 1.4 * S), bevel=0)
cn_roof('gateRoof', 0.0, GY, L1 + GH + 0.9, GW + 5.0, GD + 5.0, 9.0, 4.3, 1.3)

# ------------------------------------------------------------------ the Hall of the Heavenly Kings, the bell and drum towers
P1 = L1 + 1.1
platform(0.0, 12.0, 21.0, 13.0, L1, P1)
body('tianwang', 0.0, 12.0, P1, P1 + 6.0, 17.0, 10.0, 5, 3)
cn_roof('tianwangRoof', 0.0, 12.0, P1 + 6.6, 17.0 + 5.0, 10.0 + 5.0, 10.0, 4.8, 1.4)
for sx in (-1, 1):
    tx, ty = sx * 12.5, 30.0
    box3(BRICK, tx - 3.2, ty - 3.2, tx + 3.2, ty + 3.2, L2 - 0.5, L2 + 4.4)
    box3(STONE, tx - 3.4, ty - 3.4, tx + 3.4, ty + 3.4, L2 + 4.4, L2 + 4.8)
    body(f'tower{sx}', tx, ty, L2 + 4.8, L2 + 8.4, 5.2, 5.2, 3, 3, lattice=False)
    cn_roof(f'towerRoof{sx}', tx, ty, L2 + 8.9, 8.6, 8.6, 0.8, 3.4, 1.0)
    q = P(tx, ty - 3.25, L2 + 0.0)
    DOOR = [(q.x, q.y, q.z, 1.6 * S, 2.8 * S, (0.0, -1.0), 'round')]
    windows(f'towerArch{sx}', M['shadow'], DOOR, depth=0.3 * S)

# ------------------------------------------------------------------ the Mahavira Hall
P3 = L3 + 1.4
platform(0.0, 47.0, 28.0, 15.0, L3, P3)
body('mahavira', 0.0, 47.0, P3, P3 + 6.8, 23.0, 12.0, 7, 3)
cn_roof('mahaviraLower', 0.0, 47.0, P3 + 7.3, 23.0 + 6.0, 12.0 + 6.0, 21.0, 2.6, 1.3)
box('mahaviraUpper', M['lacquer'], P(0.0, 47.0, P3 + 9.4), (19.0 * S, 8.4 * S, 3.6 * S), bevel=0)
box('mahaviraUpperBrackets', M['dougong'], P(0.0, 47.0, P3 + 11.4), (20.2 * S, 9.6 * S, 1.2 * S), bevel=0)
cn_roof('mahaviraRoof', 0.0, 47.0, P3 + 11.9, 23.0 + 3.0, 12.0 + 3.0, 14.0, 5.6, 1.8)
lathe('censer', M['bronze'], [(r * S, z * S) for r, z in ((0.9, 0.0), (1.1, 0.5), (1.2, 1.4), (0.8, 1.6), (0.9, 2.0), (0.5, 2.3), (0.6, 3.2), (0.0, 3.6))], P(0.0, 34.0, L2), segs=16, smooth=True)

# ------------------------------------------------------------------ the Pagoda Forest beside the monastery
def stupa(k, x, y):
    z = HG(x, y) - 0.2
    mat = BRICKS[k % len(BRICKS)]
    kind = rng.random()
    h0 = rng.uniform(0.6, 1.0)
    lathe(f'stupaBase{k}', mat, [(1.6 * S, 0.0), (1.6 * S, h0 * S), (1.2 * S, (h0 + 0.2) * S), (0.0, (h0 + 0.2) * S)], P(x, y, z), segs=6)
    z += h0 + 0.2
    if kind < 0.6:                                      # a dense-eaved tower: a tall body, then eave on eave
        r = rng.uniform(0.85, 1.05)
        bh = rng.uniform(2.0, 3.2)
        cylinder(f'stupaBody{k}', mat, r * S, bh * S, P(x, y, z), segs=6)
        z += bh
        for j in range(rng.randint(3, 7)):
            rr = r * (1.0 - 0.07 * j)
            cylinder(f'stupaEave{k}_{j}', mat, (rr + 0.35) * S, 0.24 * S, P(x, y, z), segs=6)
            cylinder(f'stupaStorey{k}_{j}', mat, rr * 0.92 * S, 0.5 * S, P(x, y, z + 0.24), segs=6)
            z += 0.74
    else:                                               # a single storey with a bulb and a spire
        r = rng.uniform(0.8, 1.0)
        bh = rng.uniform(1.6, 2.4)
        cylinder(f'stupaBody{k}', mat, r * S, bh * S, P(x, y, z), segs=6)
        z += bh
        cylinder(f'stupaEave{k}', mat, (r + 0.4) * S, 0.3 * S, P(x, y, z), segs=6)
        lathe(f'stupaBulb{k}', mat, [(0.0, 0.0), (r * 0.9 * S, 0.2 * S), (r * 1.05 * S, 0.9 * S), (r * 0.6 * S, 1.6 * S), (0.0, 1.8 * S)], P(x, y, z + 0.3), segs=12, smooth=True)
        z += 2.0
    lathe(f'stupaSpire{k}', mat, [(0.32 * S, 0.0), (0.4 * S, 0.3 * S), (0.18 * S, 0.6 * S), (0.3 * S, 0.9 * S), (0.0, 1.8 * S)], P(x, y, z), segs=8, smooth=True)


k = 0
for i in range(6):
    for j in range(7):
        x = 26.0 + i * 3.6 + rng.uniform(-1.0, 1.0)
        y = -34.0 + j * 6.4 + rng.uniform(-1.2, 1.2) + (2.0 if i % 2 else 0.0)
        if math.hypot(x, y + SHIFT) > RC - 5.0 or rng.random() < 0.12:
            continue
        stupa(k, x, y)
        k += 1

# ------------------------------------------------------------------ trees: old cypresses in the courtyards, pines on the hill, people
for k, (x, y) in enumerate(((-15.5, -4.0), (15.5, -4.0), (-15.5, 3.0), (15.5, 3.0), (-15.5, 40.0), (15.5, 40.0))):
    q = P(x, y, level(y))
    fir(f'cypress{k}', q.x, q.y, h=9.0 * S, r=2.6 * S, z=q.z)
for k in range(30):
    x, y = rng.uniform(-50.0, 50.0), rng.uniform(-30.0, 70.0)
    if math.hypot(x, y + SHIFT) > RC - 4.0 or (abs(x) < XW + 3.0 and y < YB + 3.0) or (x > 22.0 and y < 16.0):
        continue
    q = P(x, y, HG(x, y) - 0.2)
    fir(f'pine{k}', q.x, q.y, h=rng.uniform(9.0, 13.0) * S, r=rng.uniform(2.6, 3.4) * S, z=q.z)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = []
for k in range(36):
    zone = rng.random()
    if zone < 0.3:
        x, y = rng.uniform(-14.0, 14.0), rng.uniform(-29.0, -18.0)
    elif zone < 0.55:
        x, y = rng.uniform(-14.0, 14.0), rng.uniform(-4.0, 4.0)
    elif zone < 0.75:
        x, y = rng.uniform(-8.0, 8.0), rng.uniform(24.0, 35.0)
    else:
        x, y = rng.uniform(25.0, 46.0), rng.uniform(-34.0, 8.0)
    if math.hypot(x, y + SHIFT) > RC - 3.0:
        continue
    z = level(y) if abs(x) < XW else HG(x, y)
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'yellow', 'denim')), scale=SC, z=q.z + 0.001)

finish('stone', STONE, M['slStone'], smooth_sides=False)
finish('paving', PAVE, M['slPave'], smooth_sides=False)
finish('redWalls', RED, M['lacquer'], smooth_sides=False)
finish('copings', TILES, M['cnTile'], smooth_sides=False)
finish('brick', BRICK, M['slBrick'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
land.matrix_world = R @ land.matrix_world
render('shaolin')

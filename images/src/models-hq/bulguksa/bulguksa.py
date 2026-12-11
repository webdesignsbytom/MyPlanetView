# Bulguksa at Gyeongju in the high-quality look (hq.py), laid out in metres (its courtyards drawn smaller, to
# fit): the great stone terrace, its lower course of natural boulders held in a frame of cut granite beams,
# the upper course of dressed stone; the double stone stairways, Cheongungyo and Baegungyo, climbing to the
# Jahamun gate, the arch under the lower flight, and the smaller pair to the Anyangmun gate; Beomyeongnu's
# pavilion on its stacked stone base at the corner; along the top the long corridor of red columns, green
# painted beams and white walls under grey tiled roofs curving up at the corners; in the courtyard the stone
# pagodas Seokgatap and Dabotap before the main hall Daeungjeon; the forecourt, pines and autumn maples, the
# wooded hill behind, and visitors.
# Run: blender -b --factory-startup -P bulguksa.py -- bulguksa-1024.png 1024 bulguksa.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(751)
S = 0.042               # metres to the tile's units
CY0 = 1.0               # the plan's middle
RC = 1.48 / S

M['bgRed'] = material('bgRed', '#a5392a', 0.6, vary='#983426', vary_scale=40)
M['bgGreen'] = striped('bgGreen', ['#3e7f6e', '#3e7f6e', '#c9a54a', '#3e7f6e', '#3a5f8a', '#3e7f6e'], 'Z', 1.0 / (0.25 * S), rough=0.5)
M['bgWall'] = cavity(material('bgWall', '#f0ece2', 0.8, vary='#e6e1d5', vary_scale=20), 0.015, 0.5)
M['bgLattice'] = chequer('bgLattice', '#c9a06a', '#6b4a2c', scale=1.0 / (0.12 * S), rough=0.7)
M['bgTile'] = banded(material('bgTile', '#4b5055', 0.5, vary='#43484c', vary_scale=40, coat=0.2), 'Z', 1.0 / (0.3 * S), strength=0.4)
M['bgRidge'] = material('bgRidge', '#e9e6df', 0.6)
M['cnTile'] = M['bgTile']
M['bgGranite'] = cavity(ashlar('bgGranite', '#cbc3b4', '#b1a998', '#c1b9a9', 1.6, 0.5, S), 0.02, 0.5)
M['bgStone'] = cavity(material('bgStone', '#c8c0b0', 0.8, vary='#b9b19f', vary_scale=20, bump=0.25, bump_scale=200), 0.02, 0.5)
M['bgBoulder'] = material('bgBoulder', '#a59d8e', 0.85, vary='#8f887a', vary_scale=8, bump=0.5, bump_scale=100)
M['bgGravel'] = material('bgGravel', '#c4ab84', 0.9, vary='#b89d76', vary_scale=60, bump=0.3, bump_scale=600)
M['bgCourt'] = material('bgCourt', '#d6ccb6', 0.9, vary='#c9bea6', vary_scale=60, bump=0.3, bump_scale=600)
M['bgHill'] = material('bgHill', '#5f8a3e', 0.9, vary='#6b9648', vary_scale=10, bump=0.3, bump_scale=300)
M['bgPine'] = material('bgPine', '#2f5a33', 0.85, vary='#3b683d', vary_scale=14, bump=0.3, bump_scale=90)
M['bgMaple'] = material('bgMaple', '#c8442c', 0.8, vary='#d9662f', vary_scale=14, bump=0.3, bump_scale=90)
M['bgGinkgo'] = material('bgGinkgo', '#e0a52e', 0.8, vary='#e8bb45', vary_scale=14, bump=0.3, bump_scale=90)
M['bgLeaf'] = material('bgLeaf', '#5d9a3e', 0.8, vary='#6aa748', vary_scale=14, bump=0.3, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['bgGravel']


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


BEFORE = set(bpy.data.objects)
GRAN, STONE, RED, GREEN, WALL, LATT = (bmesh.new() for _ in range(6))
DARK = []


def box3(bm, x0, y0, x1, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def cprism(bm, pts, z0, z1, margin=0.03):
    """A prism over a polygon (metres) cut to the base's circle."""
    poly = clip_to_plinth([(x * S, (y - CY0) * S) for x, y in pts], margin=margin)
    add_prism(bm, [bm.verts.new((px, py, G + z0 * S)) for px, py in poly], [bm.verts.new((px, py, G + z1 * S)) for px, py in poly])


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
    box(name + 'Ridge', M['bgRidge'], P(cx, cy, top + 0.3), (ridge * S, 0.55 * S, 0.65 * S), bevel=0.001)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = roof_point(0.0, 1 if sx > 0 else 3, sy * (1 if sx > 0 else -1), w, d, ridge, h, z0 + 0.45, kick)
            b = Vector((sx * ridge / 2, 0, top + 0.45))
            tube(f'{name}Hip{sx}{sy}', M['cnTile'], [P(cx + a.x + (b.x - a.x) * k / 8, cy + a.y + (b.y - a.y) * k / 8, a.z + (b.z - a.z) * (k / 8) ** 1.55 + kick * (1 - k / 8) ** 3) for k in range(9)], 0.22 * S)
        pass


def roof(name, cx, cy, w, d, z, rise, lift, ridge=True):
    cn_roof(name, cx, cy, z, w, d, max(w - d * 1.05, w * 0.3), rise, lift * 0.55)


def hall(name, cx, cy, w, d, z0, h, bays_x, bays_y, front_doors=True, walls=False):
    """Red columns, a green painted beam and bracket band, lattice doors or white walls between."""
    for k in range(bays_x + 1):
        x = cx - w / 2 + w * k / bays_x
        for y in (cy - d / 2, cy + d / 2):
            cylinder(f'{name}Col{k}{y:+.1f}', M['bgRed'], 0.3 * S, h * S, P(x, y, z0), segs=10)
    for k in range(1, bays_y):
        y = cy - d / 2 + d * k / bays_y
        for x in (cx - w / 2, cx + w / 2):
            cylinder(f'{name}ColS{k}{x:+.1f}', M['bgRed'], 0.3 * S, h * S, P(x, y, z0), segs=10)
    box3(LATT if front_doors else WALL, cx - w / 2 + 0.1, cy - d / 2 + 0.2, cx + w / 2 - 0.1, cy + d / 2 - 0.2, z0, z0 + h * 0.92)
    if walls:
        box3(WALL, cx - w / 2 + 0.1, cy - d / 2 + 0.18, cx + w / 2 - 0.1, cy + d / 2 - 0.18, z0 + h * 0.15, z0 + h * 0.92)
    box3(RED, cx - w / 2 - 0.15, cy - d / 2 - 0.15, cx + w / 2 + 0.15, cy + d / 2 + 0.15, z0 + h * 0.92, z0 + h + 0.1)
    box3(GREEN, cx - w / 2 - 0.4, cy - d / 2 - 0.4, cx + w / 2 + 0.4, cy + d / 2 + 0.4, z0 + h + 0.1, z0 + h + 0.8)


def stair(cx, half_w, y_bot, y_top, z0, z1, n, rails=True):
    pts = [(y_top, z0), (y_bot, z0)]
    for i in range(n):
        yy = y_bot + (y_top - y_bot) * i / n
        pts += [(yy, z0 + (z1 - z0) * (i + 1) / n), (yy + (y_top - y_bot) / n, z0 + (z1 - z0) * (i + 1) / n)]
    add_prism(STONE, [STONE.verts.new(P(cx - half_w, y, z)) for y, z in pts], [STONE.verts.new(P(cx + half_w, y, z)) for y, z in pts])
    for s in (-1, 1):                                                   # the cheeks and their stone rails
        x0, x1 = sorted((cx + s * half_w, cx + s * (half_w + 0.6)))
        cheek = [(y_bot, z0 - 0.2), (y_top, z0 - 0.2), (y_top, z1 + 0.25), (y_bot, z0 + 0.25)]
        add_prism(GRAN, [GRAN.verts.new(P(x0, y, z)) for y, z in cheek], [GRAN.verts.new(P(x1, y, z)) for y, z in cheek])
        if rails:
            for t in (0.0, 0.33, 0.66, 1.0):
                yy = y_bot + (y_top - y_bot) * t
                zz = z0 + (z1 - z0) * t + 0.25
                box3(STONE, cx + s * (half_w + 0.3) - 0.18, yy - 0.18, cx + s * (half_w + 0.3) + 0.18, yy + 0.18, zz, zz + 1.0)
            tube(f'rail{cx}{y_bot}{s}', M['bgStone'], [P(cx + s * (half_w + 0.3), y_bot, z0 + 1.1), P(cx + s * (half_w + 0.3), y_top, z1 + 1.1)], 0.12 * S)


# ------------------------------------------------------------------ the terrace: boulders in a frame of beams, dressed stone above
XT = 27.0
YL, YU, YB = -15.0, -9.0, 30.0          # the lower wall's face, the upper wall's, the back
ZL, ZU = 2.6, 5.2
cprism(GRAN, [(-XT, YL), (XT, YL), (XT, YB + 20.0), (-XT, YB + 20.0)], -0.2, ZL)
cprism(GRAN, [(-XT, YU), (XT, YU), (XT, YB + 20.0), (-XT, YB + 20.0)], ZL, ZU)
slab('ledge', M['bgCourt'], [(x * S, (y - CY0) * S) for x, y in ((-XT, YL), (XT, YL), (XT, YU), (-XT, YU))], P(0, 0, ZL).z - 0.001, P(0, 0, ZL).z + 0.003)
slab('court', M['bgCourt'], [(x * S, (y - CY0) * S) for x, y in ((-XT, YU), (XT, YU), (XT, YB + 20.0), (-XT, YB + 20.0))], P(0, 0, ZU).z - 0.001, P(0, 0, ZU).z + 0.003, margin=0.03)
BOULDERS = []
for x in [-XT + 0.6 + 1.0 * k for k in range(int(2 * XT))]:
    for z in (0.35, 1.1):
        BOULDERS.append((P(x + rng.uniform(-0.25, 0.25), YL - 0.05, z + rng.uniform(-0.1, 0.1)).to_tuple(), rng.uniform(0.45, 0.6) * S, rng.uniform(0.7, 0.9)))
blob_cloud('boulders', M['bgBoulder'], BOULDERS)
for x in [-XT + 3.0 * k for k in range(int(2 * XT / 3.0) + 1)]:          # the frame of cut beams over the boulders
    box3(STONE, x - 0.25, YL - 0.4, x + 0.25, YL + 0.05, -0.2, ZL)
box3(STONE, -XT - 0.1, YL - 0.45, XT + 0.1, YL + 0.05, 1.65, 2.0)
box3(STONE, -XT - 0.15, YL - 0.5, XT + 0.15, YL + 0.05, ZL - 0.2, ZL + 0.05)
for x in [-XT + 3.0 * k for k in range(int(2 * XT / 3.0) + 1)]:
    box3(STONE, x - 0.22, YU - 0.3, x + 0.22, YU + 0.05, ZL, ZU)
box3(STONE, -XT - 0.15, YU - 0.4, XT + 0.15, YU + 0.05, ZU - 0.25, ZU + 0.05)

# the stairways: Cheongungyo and Baegungyo to Jahamun, Yeonhwagyo and Chilbogyo to Anyangmun
JX, AX = -5.0, 15.0
box3(GRAN, JX - 3.0, YL - 6.0, JX + 3.0, YL, -0.2, 0.0)
stair(JX, 2.2, YL - 6.0, YL, 0.0, ZL, 17)
q = P(JX - 2.85, YL - 2.6, -0.05)
DARK.append((q.x, q.y, q.z, 2.6 * S, 1.6 * S, (-1.0, 0.0), 'round'))
q = P(JX + 2.85, YL - 2.6, -0.05)
DARK.append((q.x, q.y, q.z, 2.6 * S, 1.6 * S, (1.0, 0.0), 'round'))
stair(JX, 2.2, YL + 0.2, YU, ZL, ZU, 16)
stair(AX, 1.5, YL - 4.6, YL, 0.0, ZL, 12)
stair(AX, 1.5, YL + 0.2, YU, ZL, ZU, 12)

# ------------------------------------------------------------------ the corridor along the top, the two gates
CW0, CW1 = YU + 0.3, YU + 4.3
HC = 3.6
for (x0, x1) in ((-XT + 0.3, JX - 4.5), (JX + 4.5, AX - 3.5), (AX + 3.5, XT - 0.3)):
    hall(f'corridor{x0:.0f}', (x0 + x1) / 2, (CW0 + CW1) / 2, x1 - x0, CW1 - CW0, ZU, HC, max(1, int((x1 - x0) / 3.0)), 1, front_doors=False, walls=True)
    roof(f'corridorRoof{x0:.0f}', (x0 + x1) / 2, (CW0 + CW1) / 2, x1 - x0 + 1.6, CW1 - CW0 + 2.6, ZU + HC + 0.8, 2.2, 0.5, ridge=True)
hall('jahamun', JX, (CW0 + CW1) / 2, 9.0, 5.0, ZU, 5.0, 3, 2)
roof('jahamunRoof', JX, (CW0 + CW1) / 2, 12.0, 8.4, ZU + 5.8, 3.4, 1.0)
hall('anyangmun', AX, (CW0 + CW1) / 2, 7.0, 4.6, ZU, 4.4, 3, 2)
roof('anyangmunRoof', AX, (CW0 + CW1) / 2, 9.6, 7.6, ZU + 5.2, 3.0, 0.9)
for gx, w in ((JX, 9.0), (AX, 7.0)):                                    # the open doors, dark inside
    q = P(gx, CW0 - 0.2, ZU + 0.1)
    DARK.append((q.x, q.y, q.z, w / 3 * 0.8 * S, 3.4 * S, (0.0, -1.0), 'rect'))
# Beomyeongnu on its stacked stone base, at the west corner
BX, BY = -21.5, YU + 2.0
for (dx, dy) in ((0.0, 0.0), (-1.3, 0.0), (1.3, 0.0), (0.0, -1.3), (0.0, 1.3)):
    box3(STONE, BX + dx - 0.7, BY + dy - 0.7, BX + dx + 0.7, BY + dy + 0.7, ZL, ZU + 3.2)
for z in (ZU - 0.4, ZU + 1.2, ZU + 2.8):
    box3(STONE, BX - 2.3, BY - 2.3, BX + 2.3, BY + 2.3, z, z + 0.4)
hall('beomyeongnu', BX, BY, 7.0, 6.0, ZU + 3.6, 3.4, 3, 2, front_doors=False)
box3(STONE, BX - 4.0, BY - 3.5, BX + 4.0, BY + 3.5, ZU + 3.2, ZU + 3.6)
roof('beomyeongnuRoof', BX, BY, 10.4, 9.4, ZU + 7.8, 3.6, 1.0)

# ------------------------------------------------------------------ the courtyard: Seokgatap, Dabotap, Daeungjeon
def seokgatap(x, y):
    box3(STONE, x - 2.4, y - 2.4, x + 2.4, y + 2.4, ZU, ZU + 1.0)
    box3(STONE, x - 1.8, y - 1.8, x + 1.8, y + 1.8, ZU + 1.0, ZU + 2.0)
    z = ZU + 2.0
    for i, (b, h) in enumerate(((1.25, 1.6), (1.0, 0.8), (0.85, 0.7))):
        box3(STONE, x - b, y - b, x + b, y + b, z, z + h)
        box3(STONE, x - b - 0.7, y - b - 0.7, x + b + 0.7, y + b + 0.7, z + h, z + h + 0.35)
        z += h + 0.35
    lathe(f'seokgaFinial', M['bgStone'], [(r * S, zz * S) for r, zz in ((0.35, 0.0), (0.3, 0.5), (0.45, 0.8), (0.12, 1.1), (0.3, 1.5), (0.1, 1.9), (0.0, 2.6))], P(x, y, z), segs=12, smooth=True)


def dabotap(x, y):
    box3(STONE, x - 2.6, y - 2.6, x + 2.6, y + 2.6, ZU, ZU + 1.2)
    for (nx, ny) in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        if nx == 0:
            box3(STONE, x - 0.6, y + ny * 2.6, x + 0.6, y + ny * 3.4, ZU, ZU + 0.6)
        else:
            box3(STONE, x + nx * 2.6, y - 0.6, x + nx * 3.4, y + 0.6, ZU, ZU + 0.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box3(STONE, x + sx * 1.6 - 0.25, y + sy * 1.6 - 0.25, x + sx * 1.6 + 0.25, y + sy * 1.6 + 0.25, ZU + 1.2, ZU + 2.8)
    box3(STONE, x - 0.45, y - 0.45, x + 0.45, y + 0.45, ZU + 1.2, ZU + 2.8)
    box3(STONE, x - 2.2, y - 2.2, x + 2.2, y + 2.2, ZU + 2.8, ZU + 3.2)
    z = ZU + 3.2
    lathe('dabotapTiers', M['bgStone'], [(r * S, zz * S) for r, zz in ((1.5, 0.0), (1.5, 0.15), (1.2, 0.2), (1.2, 0.6), (1.4, 0.65), (1.4, 0.8), (0.9, 0.85), (0.9, 1.4), (1.25, 1.45), (1.25, 1.6),
                                                                     (0.75, 1.65), (0.75, 2.0), (1.0, 2.2), (1.05, 2.45), (0.5, 2.55), (1.7, 2.75), (1.65, 2.95), (0.3, 3.05), (0.25, 3.9), (0.4, 4.1), (0.1, 4.4), (0.0, 4.9))],
          P(x, y, z), segs=8, smooth=False)
    for k in range(8):                                                     # the railing posts on its tiers
        a = 2 * math.pi * (k + 0.5) / 8
        for rr, zz in ((1.35, 0.2), (1.18, 1.45)):
            cylinder(f'dabotapPost{k}{rr}', M['bgStone'], 0.07 * S, 0.45 * S, P(x + rr * math.cos(a), y + rr * math.sin(a), z + zz), segs=6)


seokgatap(-10.0, 5.0)
dabotap(0.0, 5.0)
DY = 16.0
box3(STONE, -14.0, DY - 4.5, 4.0, DY + 4.5, ZU, ZU + 1.0)
for j in range(4):
    box3(STONE, -7.5, DY - 4.5 - 0.35 * (4 - j), -2.5, DY - 4.4, ZU, ZU + 0.25 * (j + 1))
hall('daeungjeon', -5.0, DY, 15.0, 8.0, ZU + 1.0, 5.6, 5, 3)
roof('daeungjeonRoof', -5.0, DY, 19.6, 12.6, ZU + 7.4, 5.0, 1.4)
hall('geungnakjeon', AX, 12.0, 10.0, 6.4, ZU + 0.6, 4.8, 3, 2)
roof('geungnakjeonRoof', AX, 12.0, 13.4, 10.0, ZU + 6.2, 4.0, 1.2)
YS1 = CY0 + math.sqrt((RC - 4.0) ** 2 - XT ** 2) - 1.0
for x0, x1, y0, y1 in ((-XT + 0.3, -XT + 4.3, CW1, YS1), (XT - 4.3, XT - 0.3, CW1, YS1)):
    hall(f'sideCorridor{x0:.0f}', (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, ZU, HC, 1, max(1, int((y1 - y0) / 3.0)), front_doors=False, walls=True)
    roof(f'sideCorridorRoof{x0:.0f}', (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 + 2.6, y1 - y0 + 1.6, ZU + HC + 0.8, 2.2, 0.5)

# ------------------------------------------------------------------ pines, maples and ginkgos, people
CROWNS = {'bgPine': [], 'bgMaple': [], 'bgGinkgo': [], 'bgLeaf': []}
TREES = [(-30.0, -8.0, 'bgMaple'), (-31.0, 3.0, 'bgPine'), (-28.0, 13.0, 'bgGinkgo'), (30.0, -6.0, 'bgMaple'), (31.0, 6.0, 'bgPine'),
         (-28.0, -22.0, 'bgPine'), (24.0, -24.0, 'bgMaple'), (-25.0, -21.0, 'bgMaple'), (27.0, 15.0, 'bgLeaf'), (-22.0, 24.0, 'bgLeaf'),
         (-12.0, 28.0, 'bgPine'), (6.0, 29.0, 'bgLeaf'), (17.0, 26.0, 'bgMaple'), (-2.0, 30.0, 'bgGinkgo')]
for k, (x, y, kind) in enumerate(TREES):
    if rad(x, y) > RC - 5.0:
        continue
    z0 = ZU if YU < y < YB and abs(x) < XT else 0.0
    h = rng.uniform(7.0, 9.5)
    cylinder(f'trunk{k}', M['trunk'], 0.3 * S, h * 0.65 * S, P(x, y, z0), segs=8, r2=0.2 * S)
    for j in range(11 if kind != 'bgPine' else 7):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.0, 2.4)
        squat = 0.55 if kind == 'bgPine' else 0.85
        CROWNS[kind].append((P(x + d * math.cos(a), y + d * math.sin(a), z0 + h * 0.72 + rng.uniform(0.3, 2.6)).to_tuple(), rng.uniform(1.6, 2.3) * S, squat))
for name, blobs in CROWNS.items():
    if blobs:
        blob_cloud('trees' + name, M[name], blobs)
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(300):
    zone = rng.random()
    if zone < 0.7:
        x, y, z = rng.uniform(-26.0, 26.0), rng.uniform(-30.0, YL - 1.0), 0.0
        if abs(x - JX) < 3.4 and y > YL - 6.6 or abs(x - AX) < 2.6 and y > YL - 5.2:
            continue
    elif zone < 0.85:
        x, y, z = rng.uniform(-14.0, 6.0), rng.uniform(YU + 6.0, DY - 6.0), ZU
        if abs(x + 10.0) < 3.0 and abs(y - 5.0) < 3.0 or abs(x) < 3.6 and abs(y - 5.0) < 3.6:
            continue
    else:
        x, y, z = rng.uniform(-26.0, 26.0), rng.uniform(YL + 0.6, YU - 0.6), ZL
        if abs(x - JX) < 3.4 or abs(x - AX) < 2.6:
            continue
    if rad(x, y) > RC - 2.0:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0035)
    k += 1
    if k >= 30:
        break

finish('granite', GRAN, M['bgGranite'], smooth_sides=False)
finish('stone', STONE, M['bgStone'], smooth_sides=False)
finish('red', RED, M['bgRed'], smooth_sides=False)
finish('green', GREEN, M['bgGreen'], smooth_sides=False)
finish('walls', WALL, M['bgWall'], smooth_sides=False)
finish('lattice', LATT, M['bgLattice'], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=0.2 * S)

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('bulguksa')

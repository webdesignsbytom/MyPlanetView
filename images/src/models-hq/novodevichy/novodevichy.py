# The Novodevichy Convent in Moscow in the high-quality look (hq.py), laid out in metres (its walls
# drawn closer in, its bell tower a little lower than its 72 metres): the red brick walls with their
# white bands and swallowtail merlons, the round corner towers and square middle ones in red, each
# under its white openwork crown; the white Smolensk Cathedral inside, its arched gables round the
# roof, its apses, and its five drums under onion domes, the middle one gilded and the four round it
# green; the tall bell tower in red and white, its octagonal tiers stepping up to a gilded dome; the
# gate church over the front wall with its three gilded domes; lawns, paths and trees inside, and the
# pond in front with its swans, the park round it, people.
# Run: blender -b --factory-startup -P novodevichy.py -- novodevichy-1024.png 1024 novodevichy.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(1524)
S = 0.0182              # metres to the tile's units
RC = 1.48 / S

M['ndRed'] = cavity(material('ndRed', '#a9392b', 0.8, vary='#983226', vary_scale=40, bump=0.15, bump_scale=500), 0.015, 0.55)
M['ndWhite'] = cavity(material('ndWhite', '#f3f0e8', 0.7, vary='#e8e4da', vary_scale=30, bump=0.1, bump_scale=300), 0.015, 0.45)
M['ndGold'] = material('ndGold', '#d6a93e', 0.28, metallic=0.85, vary='#c99a33', vary_scale=20)
M['ndGreen'] = material('ndGreen', '#3d7a5d', 0.4, vary='#356f53', vary_scale=20, coat=0.3)
M['ndRoof'] = material('ndRoof', '#5f7a6a', 0.5, vary='#57705f', vary_scale=20)
M['ndPath'] = material('ndPath', '#d9ccb0', 0.9, vary='#cbbd9f', vary_scale=40, bump=0.3, bump_scale=500)
M['ndPond'] = material('ndPond', '#3f7690', 0.07, vary='#4a8299', vary_scale=3, bump=0.02, bump_scale=40, coat=0.7)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


BEFORE = set(bpy.data.objects)
RED, WHITE, GREEN, DARK, GLASS = bmesh.new(), bmesh.new(), bmesh.new(), [], []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def seg(bm, a, b, thick, z0, z1, off=0.0, ext=0.0):
    """A wall slab from a to b, `thick` deep, centred `off` to its outer side, ext longer at each end."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = dy, -dx                                    # the outer side (the walls run anticlockwise)
    a2 = (a[0] - dx * ext + nx * off, a[1] - dy * ext + ny * off)
    b2 = (b[0] + dx * ext + nx * off, b[1] + dy * ext + ny * off)
    quad = [(a2[0] - nx * thick / 2, a2[1] - ny * thick / 2), (b2[0] - nx * thick / 2, b2[1] - ny * thick / 2),
            (b2[0] + nx * thick / 2, b2[1] + ny * thick / 2), (a2[0] + nx * thick / 2, a2[1] + ny * thick / 2)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in quad], [bm.verts.new(P(x, y, z1)) for x, y in quad])


def onion(name, mat, x, y, z, r):
    lathe(name, mat, [(rr * r * S, zz * r * S) for rr, zz in ((0.0, 0.0), (0.95, 0.0), (1.12, 0.25), (1.2, 0.55), (1.0, 0.88), (0.55, 1.2), (0.18, 1.5), (0.06, 1.72), (0.0, 1.78))], P(x, y, z), segs=24, smooth=True)
    cylinder(name + 'Neck', M['ndGold'], 0.12 * r * S, 0.5 * r * S, P(x, y, z + 1.74 * r), segs=8)
    box(name + 'CrossV', M['ndGold'], P(x, y, z + 1.74 * r + 1.4), (0.14 * S, 0.14 * S, 1.8 * S), bevel=0)
    box(name + 'CrossH', M['ndGold'], P(x, y, z + 1.74 * r + 1.7), (0.8 * S, 0.14 * S, 0.14 * S), bevel=0)


# ------------------------------------------------------------------ the walls and their towers
WALL = [(-50.0, -28.0), (48.0, -28.0), (55.0, 14.0), (22.0, 50.0), (-36.0, 48.0), (-55.0, 8.0)]
ZW = 9.0
for a, b in zip(WALL, WALL[1:] + WALL[:1]):
    seg(RED, a, b, 3.0, -0.3, ZW, ext=0.0)
    seg(WHITE, a, b, 3.3, ZW - 0.9, ZW - 0.5)
    seg(WHITE, a, b, 3.25, 0.8, 1.2)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = int(L / 2.3)
    for k in range(1, n):
        t = k / n
        cx, cy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for u in (-0.42, 0.42):                         # a swallowtail merlon: two prongs
            p0 = (cx + dx * (u - 0.3), cy + dy * (u - 0.3))
            p1 = (cx + dx * (u + 0.3), cy + dy * (u + 0.3))
            seg(RED, p0, p1, 0.9, ZW, ZW + 1.6, off=1.0)
            seg(WHITE, p0, p1, 1.0, ZW + 1.6, ZW + 1.75, off=1.0)
        seg(RED, (cx - dx * 0.75, cy - dy * 0.75), (cx + dx * 0.75, cy + dy * 0.75), 0.9, ZW, ZW + 0.9, off=1.0)


def tower(k, x, y, r, h, square=False):
    """A tower: red body with white bands, an arcaded stage, a white openwork crown."""
    segs = 4 if square else 16
    rot = math.pi / 4 if square else 0.0
    cylinder(f'tower{k}', M['ndRed'], r * S, h * S, P(x, y, -0.3), segs=segs, matrix=Matrix.Translation(P(x, y, -0.3)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Translation(-P(x, y, -0.3)) if square else None)
    for z in (0.8, h * 0.55, h - 0.4):
        cylinder(f'towerBand{k}_{z:.0f}', M['ndWhite'], (r + 0.25) * S, 0.45 * S, P(x, y, z), segs=segs, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Translation(-P(x, y, z)) if square else None)
    stage_r = r * 0.82
    cylinder(f'towerStage{k}', M['ndRed'], stage_r * S, 3.6 * S, P(x, y, h), segs=segs, matrix=Matrix.Translation(P(x, y, h)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Translation(-P(x, y, h)) if square else None)
    n = 4 if square else 6
    for j in range(n):
        a = 2 * math.pi * (j + 0.5) / n + (0.0 if not square else 0.0)
        if square:
            a = math.pi / 2 * j
        rr = stage_r * (1.0 if not square else 0.71) + 0.02
        q = P(x + rr * math.cos(a), y + rr * math.sin(a), h + 0.6)
        DARK.append((q.x, q.y, q.z, 1.2 * S, 2.2 * S, (math.cos(a), math.sin(a)), 'round'))
    cylinder(f'towerCornice{k}', M['ndWhite'], (stage_r + 0.4) * S, 0.5 * S, P(x, y, h + 3.6), segs=segs, matrix=Matrix.Translation(P(x, y, h + 3.6)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Translation(-P(x, y, h + 3.6)) if square else None)
    cr = stage_r * (1.0 if not square else 0.71) * 0.85
    for j in range(8):                                  # the crown's pinnacles, round a little tent
        a = 2 * math.pi * j / 8
        cylinder(f'towerPin{k}_{j}', M['ndWhite'], 0.42 * S, 2.6 * S, P(x + cr * math.cos(a), y + cr * math.sin(a), h + 4.1), segs=6, r2=0.0)
    lathe(f'towerTent{k}', M['ndWhite'], [(cr * 0.8 * S, 0.0), (cr * 0.55 * S, 1.6 * S), (0.3 * S, 3.6 * S), (0.0, 4.4 * S)], P(x, y, h + 4.1), segs=8, smooth=False)
    lathe(f'towerBall{k}', M['ndGold'], [(0.0, 0.0), (0.45 * S, 0.3 * S), (0.0, 0.9 * S)], P(x, y, h + 8.4), segs=10, smooth=True)


for k, (x, y) in enumerate(WALL):
    tower(k, x, y, 3.6, 15.0)
for k, (a, b) in enumerate(zip(WALL, WALL[1:] + WALL[:1])):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    if L > 60.0 and k != 0:
        tower(10 + k, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 3.2, 13.0, square=True)
tower(20, -24.0, -28.0, 3.2, 13.0, square=True)

# ------------------------------------------------------------------ the gate church over the front wall, three gilded domes
GX, GY = 18.0, -28.0
box3(RED, GX - 6.0, GY - 4.0, GX + 6.0, GY + 4.0, -0.3, 15.0)
for z in (0.8, 7.6, 14.6):
    box3(WHITE, GX - 6.25, GY - 4.25, GX + 6.25, GY + 4.25, z, z + 0.45)
for qx in (GX - 6.0, GX + 6.0):
    box3(WHITE, qx - 0.5, GY - 4.3, qx + 0.5, GY - 3.8, 0.8, 14.6)
q = P(GX, GY - 4.02, 0.0)
DARK.append((q.x, q.y, q.z, 3.6 * S, 5.6 * S, (0.0, -1.0), 'round'))
for x in (GX - 3.4, GX + 3.4):
    q = P(x, GY - 4.02, 9.0)
    GLASS.append((q.x, q.y, q.z, 1.2 * S, 3.0 * S, (0.0, -1.0), 'round'))
for j, x in enumerate((GX - 3.6, GX, GX + 3.6)):
    cylinder(f'gateDrum{j}', M['ndRed'], 1.2 * S, 3.2 * S, P(x, GY, 15.0), segs=12)
    cylinder(f'gateDrumBand{j}', M['ndWhite'], 1.35 * S, 0.35 * S, P(x, GY, 17.9), segs=12)
    onion(f'gateDome{j}', M['ndGold'], x, GY, 18.2, 1.5 if j != 1 else 1.8)

# ------------------------------------------------------------------ the Smolensk Cathedral
CX, CY = -8.0, 14.0
CW, CD, ZC = 24.0, 20.0, 16.0
box3(WHITE, CX - CW / 2, CY - CD / 2, CX + CW / 2, CY + CD / 2, -0.3, ZC)
box3(WHITE, CX - CW / 2 - 0.5, CY - CD / 2 - 0.5, CX + CW / 2 + 0.5, CY + CD / 2 + 0.5, -0.3, 1.2)
for face, (nx, ny) in ((0, (0.0, -1.0)), (1, (1.0, 0.0)), (2, (0.0, 1.0)), (3, (-1.0, 0.0))):
    L = CW if face % 2 == 0 else CD
    for j in range(5):                                  # pilaster strips dividing the face into four bays
        u = -L / 2 + L * j / 4
        if face % 2 == 0:
            yy = CY + ny * CD / 2
            box3(WHITE, CX + u - 0.45, yy - 0.3, CX + u + 0.45, yy + 0.3, 1.2, ZC)
        else:
            xx = CX + nx * CW / 2
            box3(WHITE, xx - 0.3, CY + u - 0.45, xx + 0.3, CY + u + 0.45, 1.2, ZC)
    for j in range(4):                                  # the arched gables, a window under each, two rows of windows
        u = -L / 2 + L * (j + 0.5) / 4
        arc = [(u + (L / 8) * math.cos(math.pi * t / 12), ZC + (L / 8) * 0.85 * math.sin(math.pi * t / 12)) for t in range(13)]
        if face % 2 == 0:
            yy = CY + ny * CD / 2
            add_prism(WHITE, [WHITE.verts.new(P(CX + a, yy - 0.35, z)) for a, z in arc], [WHITE.verts.new(P(CX + a, yy + 0.35, z)) for a, z in arc])
            for z, h in ((3.5, 3.6), (9.5, 3.6)):
                q = P(CX + u, yy + ny * 0.32, z)
                GLASS.append((q.x, q.y, q.z, 1.0 * S, h * S, (nx, ny), 'round'))
        else:
            xx = CX + nx * CW / 2
            add_prism(WHITE, [WHITE.verts.new(P(xx - 0.35, CY + a, z)) for a, z in arc], [WHITE.verts.new(P(xx + 0.35, CY + a, z)) for a, z in arc])
            for z, h in ((3.5, 3.6), (9.5, 3.6)):
                q = P(xx + nx * 0.32, CY + u, z)
                GLASS.append((q.x, q.y, q.z, 1.0 * S, h * S, (nx, ny), 'round'))
box3(GREEN, CX - CW / 2 + 0.4, CY - CD / 2 + 0.4, CX + CW / 2 - 0.4, CY + CD / 2 - 0.4, ZC - 0.2, ZC + 1.8)
for j in range(3):                                      # the apses on the east end
    ay = CY - 6.0 + 6.0 * j
    lathe(f'apse{j}', M['ndWhite'], [(2.8 * S, 0.0), (2.8 * S, 12.0 * S), (0.0, 12.0 * S)], P(CX + CW / 2, ay, -0.3), segs=24)
    lathe(f'apseRoof{j}', M['ndRoof'], [(0.0, 0.0), (3.0 * S, 0.0), (2.4 * S, 1.2 * S), (0.0, 2.0 * S)], P(CX + CW / 2, ay, 11.7), segs=24, smooth=True)
    q = P(CX + CW / 2 + 2.8, ay, 5.0)
    GLASS.append((q.x, q.y, q.z, 0.9 * S, 3.0 * S, (1.0, 0.0), 'round'))
cylinder('mainDrum', M['ndWhite'], 3.2 * S, 7.0 * S, P(CX, CY, ZC + 1.6), segs=24)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    q = P(CX + 3.2 * math.cos(a), CY + 3.2 * math.sin(a), ZC + 3.0)
    GLASS.append((q.x, q.y, q.z, 0.8 * S, 3.2 * S, (math.cos(a), math.sin(a)), 'round'))
onion('mainDome', M['ndGold'], CX, CY, ZC + 8.6, 3.6)
for sx in (-1, 1):
    for sy in (-1, 1):
        dx, dy = CX + sx * 6.6, CY + sy * 5.4
        cylinder(f'drum{sx}{sy}', M['ndWhite'], 2.0 * S, 4.6 * S, P(dx, dy, ZC + 1.6), segs=20)
        onion(f'dome{sx}{sy}', M['ndGreen'], dx, dy, ZC + 6.2, 2.3)

# ------------------------------------------------------------------ the bell tower, tier on tier
BX, BY = 26.0, 2.0
box3(RED, BX - 6.0, BY - 6.0, BX + 6.0, BY + 6.0, -0.3, 13.0)
for z in (0.8, 12.6):
    box3(WHITE, BX - 6.3, BY - 6.3, BX + 6.3, BY + 6.3, z, z + 0.5)
for sx in (-1, 1):
    for sy in (-1, 1):
        q = P(BX + sx * 6.2, BY + sy * 6.2, 1.3)
        column(f'bellCol{sx}{sy}', M['ndWhite'], q.x, q.y, q.z, 11.2 * S, 0.45 * S, segs=10)
for (nx, ny) in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    q = P(BX + nx * 6.02, BY + ny * 6.02, 1.3)
    DARK.append((q.x, q.y, q.z, 3.0 * S, 5.0 * S, (nx, ny), 'round'))
TIERS = [(5.4, 13.1, 8.2), (4.7, 21.3, 7.4), (4.0, 28.7, 6.6), (3.3, 35.3, 5.8), (2.6, 41.1, 5.0)]
for k, (r, z0, h) in enumerate(TIERS):
    cylinder(f'tier{k}', M['ndRed'], r * S, h * S, P(BX, BY, z0), segs=8)
    cylinder(f'tierCornice{k}', M['ndWhite'], (r + 0.45) * S, 0.5 * S, P(BX, BY, z0 + h - 0.5), segs=8)
    cylinder(f'tierBase{k}', M['ndWhite'], (r + 0.25) * S, 0.35 * S, P(BX, BY, z0), segs=8)
    for j in range(8):
        a = 2 * math.pi * (j + 0.5) / 8
        q = P(BX + r * math.cos(a), BY + r * math.sin(a), z0 + h * 0.18)
        if k % 2 == 0 or j % 2 == 0:
            DARK.append((q.x, q.y, q.z, r * 0.45 * S, h * 0.6 * S, (math.cos(a), math.sin(a)), 'round'))
        a2 = 2 * math.pi * j / 8
        q = P(BX + (r + 0.1) * math.cos(a2), BY + (r + 0.1) * math.sin(a2), z0 + 0.35)
        column(f'tierCol{k}_{j}', M['ndWhite'], q.x, q.y, q.z, (h - 0.85) * S, 0.22 * S, segs=8)
ZT = TIERS[-1][1] + TIERS[-1][2]
cylinder('bellDrum', M['ndRed'], 1.6 * S, 2.6 * S, P(BX, BY, ZT), segs=12)
onion('bellDome', M['ndGold'], BX, BY, ZT + 2.6, 2.0)

# ------------------------------------------------------------------ inside: lawns, paths, trees
slab('innerPath', M['ndPath'], [(x * S, y * S) for x, y in ((-6.0, -27.0), (2.0, -27.0), (2.0, 2.0), (-6.0, 2.0))], G - 0.002, G + 0.003, margin=0.05)
slab('cathedralPath', M['ndPath'], [(x * S, y * S) for x, y in ((-24.0, 0.0), (36.0, 0.0), (36.0, 30.0), (-24.0, 30.0))], G - 0.003, G + 0.0025, margin=0.05)
slab('gatePath', M['ndPath'], [(x * S, y * S) for x, y in ((GX - 2.5, -27.0), (GX + 2.5, -27.0), (GX + 2.5, -6.0), (GX - 2.5, -6.0))], G - 0.002, G + 0.003, margin=0.05)
for k, (x, y) in enumerate(((-40.0, 0.0), (-40.0, 18.0), (-30.0, 36.0), (-14.0, 40.0), (6.0, 40.0), (40.0, 18.0), (44.0, 4.0), (-44.0, -14.0), (-32.0, -16.0), (40.0, -14.0))):
    q = P(x, y, 0.0)
    tree(f'inTree{k}', q.x, q.y, h=rng.uniform(9.0, 11.0) * S, r=rng.uniform(4.0, 4.8) * S, mat='leaf' if k % 2 else 'leafDark')

# ------------------------------------------------------------------ outside: the pond and its swans, the park
slab('pondPath', M['ndPath'], [(x * S, y * S) for x, y in ((-90.0, -35.0), (90.0, -35.0), (90.0, -31.0), (-90.0, -31.0))], G - 0.003, G + 0.003, margin=0.05)
POND = [(-4.0 + 34.0 * math.cos(2 * math.pi * k / 64), -51.0 + 11.0 * math.sin(2 * math.pi * k / 64)) for k in range(64)]
slab('pondEdge', M['ndPath'], [(x * S, y * S) for x, y in [(-4.0 + 35.6 * math.cos(2 * math.pi * k / 64), -51.0 + 12.4 * math.sin(2 * math.pi * k / 64)) for k in range(64)]], G - 0.003, G + 0.3 * S, margin=0.04)
slab('pond', M['ndPond'], [(x * S, y * S) for x, y in POND], G - 0.002, G + 0.42 * S, margin=0.05)
SWANS = []
for k, (x, y) in enumerate(((-12.0, -48.0), (-8.0, -52.0), (10.0, -50.0), (14.0, -46.0))):
    q = P(x, y, 0.42)
    SWANS.append((tuple(q + Vector((0, 0, 0.25 * S))), 0.7 * S, 0.5))
    SWANS.append((tuple(P(x - 0.5, y, 0.42 + 1.0)), 0.18 * S, 3.0))
blob_cloud('swans', M['white'], SWANS)
for k, (x, y) in enumerate(((-60.0, -40.0), (-52.0, -56.0), (46.0, -48.0), (54.0, -36.0), (-64.0, -22.0), (62.0, -20.0))):
    if math.hypot(x, y) > RC - 5.0:
        continue
    q = P(x, y, 0.0)
    tree(f'parkTree{k}', q.x, q.y, h=rng.uniform(9.0, 11.0) * S, r=rng.uniform(4.0, 4.8) * S, mat='leafDark')
SC = 1.75 * S / 0.075 * 1.5
for k in range(32):
    zone = rng.random()
    if zone < 0.55:
        x, y = rng.uniform(-60.0, 60.0), rng.uniform(-34.6, -31.4)
    elif zone < 0.8:
        x, y = rng.uniform(-24.0, 36.0), rng.uniform(0.5, 3.5)
    else:
        x, y = rng.uniform(-5.5, 1.5), rng.uniform(-26.0, -1.0)
    if math.hypot(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)

finish('red', RED, M['ndRed'], smooth_sides=False)
finish('white', WHITE, M['ndWhite'], smooth_sides=False)
finish('roofs', GREEN, M['ndRoof'], smooth_sides=False)
glazed('windows', GLASS, M['ndWhite'], depth=0.35 * S, bars=False)
windows('openings', M['shadow'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('novodevichy')

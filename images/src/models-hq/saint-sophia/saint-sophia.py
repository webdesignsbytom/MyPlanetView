# Kyiv's Saint Sophia Cathedral in the high-quality look (hq.py), laid out in metres (the bell tower drawn
# closer to the cathedral and lower than its 76 metres): the white cathedral in its Ukrainian Baroque dress,
# its walls divided by pilasters, the curving gables over its bays, the five apses at the east end, its
# pale green roofs stepping up to the raised crossing, and its gilded pear-shaped domes on their drums, the
# great one over the crossing and eight round it; in front, the sky-blue bell tower over the gate in the
# white enclosure wall, tier on tier with its white columns, bell arches and gilded dome; the paved
# courtyard, lawns, chestnut trees, Sofia Square outside the gate and people.
# Run: blender -b --factory-startup -P saint-sophia.py -- saint-sophia-1024.png 1024 saint-sophia.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(1037)
S = 0.0185              # metres to the tile's units
RC = 1.48 / S

M['ssWhite'] = cavity(material('ssWhite', '#f5f3ec', 0.7, vary='#ebe7dc', vary_scale=30, bump=0.1, bump_scale=300), 0.015, 0.42)
M['ssTrim'] = cavity(material('ssTrim', '#e9e2cf', 0.7, vary='#ded6c0', vary_scale=30), 0.012, 0.5)
M['ssGold'] = material('ssGold', '#dcae42', 0.25, metallic=0.85, vary='#c99a33', vary_scale=20)
M['ssRoof'] = cavity(banded(material('ssRoof', '#7fb59a', 0.5, vary='#74a98e', vary_scale=20), 'Z', 300.0, strength=0.25), 0.015, 0.55)
M['ssBlue'] = cavity(material('ssBlue', '#6aa4d4', 0.6, vary='#6099c9', vary_scale=30, bump=0.08, bump_scale=300), 0.015, 0.5)
M['ssSquare'] = cavity(ashlar('ssSquare', '#c7c2b8', '#a49f95', '#d0cbc1', 1.4, 1.0, S, rough=0.85), 0.02, 0.6)
M['ssPath'] = material('ssPath', '#d8cfbb', 0.9, vary='#ccc2ab', vary_scale=40, bump=0.3, bump_scale=500)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


BEFORE = set(bpy.data.objects)
WHITE, TRIM, GREEN, BLUE, GLASS, DARK = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), [], []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def pear(name, x, y, z, r, mat=None):
    """A Ukrainian Baroque dome: the pear's swelling, its waist, a second little bulb, the lantern, the cap."""
    prof = ((0.0, 0.0), (1.0, 0.0), (1.12, 0.2), (1.08, 0.45), (0.85, 0.72), (0.45, 0.92), (0.38, 1.0), (0.56, 1.12),
            (0.5, 1.25), (0.22, 1.38), (0.2, 1.68), (0.32, 1.72), (0.32, 1.8), (0.12, 1.98), (0.0, 2.05))
    lathe(name, mat or M['ssGold'], [(rr * r * S, zz * r * S) for rr, zz in prof], P(x, y, z), segs=24, smooth=True)
    box(name + 'CrossV', M['ssGold'], P(x, y, z + 2.05 * r + 1.2), (0.16 * S, 0.16 * S, 2.4 * S), bevel=0)
    box(name + 'CrossH', M['ssGold'], P(x, y, z + 2.05 * r + 1.7), (1.0 * S, 0.16 * S, 0.16 * S), bevel=0)


def drum(name, x, y, z, r, h, nwin):
    lathe(name, M['ssWhite'], [(r * S, 0.0), (r * S, h * S), (0.0, h * S)], P(x, y, z), segs=16)
    lathe(name + 'Cornice', M['ssTrim'], [((r + 0.35) * S, 0.0), ((r + 0.35) * S, 0.5 * S), (0.0, 0.5 * S)], P(x, y, z + h - 0.5), segs=16)
    lathe(name + 'Base', M['ssTrim'], [((r + 0.25) * S, 0.0), ((r + 0.25) * S, 0.5 * S), (0.0, 0.5 * S)], P(x, y, z), segs=16)
    for k in range(nwin):
        a = 2 * math.pi * (k + 0.5) / nwin
        q = P(x + r * math.cos(a), y + r * math.sin(a), z + h * 0.22)
        GLASS.append((q.x, q.y, q.z, min(1.1, r * 0.45) * S, h * 0.5 * S, (math.cos(a), math.sin(a)), 'round'))


def curly(bm, face_pt, tan, nrm, w, h, z0, thick, back=0.2):
    """A curving Baroque gable on a facade: ogee shoulders rising to a rounded crown."""
    pts = []
    for k in range(9):                                  # the left shoulder, an S-curve
        t = k / 8
        u = -w / 2 + t * (w * 0.36)
        zz = h * 0.62 * (0.5 - 0.5 * math.cos(math.pi * t)) + h * 0.12 * math.sin(math.pi * t)
        pts.append((u, zz))
    for k in range(1, 12):                              # the crown
        a = math.pi - math.pi * k / 12
        pts.append((w * 0.14 * math.cos(a), h * 0.62 + (h * 0.38) * math.sin(a)))
    for u, zz in reversed(pts[:9]):
        pts.append((-u, zz))
    pts = [(-w / 2, 0.0)] + pts + [(w / 2, 0.0)]
    pts = [(u, zz) for u, zz in pts]
    cleaned = []
    for p in pts:
        if not cleaned or (abs(p[0] - cleaned[-1][0]) > 1e-4 or abs(p[1] - cleaned[-1][1]) > 1e-4):
            cleaned.append(p)
    front = [bm.verts.new(P(face_pt[0] + tan[0] * u + nrm[0] * thick, face_pt[1] + tan[1] * u + nrm[1] * thick, z0 + zz)) for u, zz in cleaned]
    rear = [bm.verts.new(P(face_pt[0] + tan[0] * u - nrm[0] * back, face_pt[1] + tan[1] * u - nrm[1] * back, z0 + zz)) for u, zz in cleaned]
    add_prism(bm, front, rear)


# ------------------------------------------------------------------ the cathedral's body, its pilasters and windows
CX, CY = 2.0, -2.0
CW, CD, ZC = 42.0, 32.0, 15.0
box3(WHITE, CX - CW / 2, CY - CD / 2, CX + CW / 2, CY + CD / 2, -0.3, ZC)
box3(TRIM, CX - CW / 2 - 0.5, CY - CD / 2 - 0.5, CX + CW / 2 + 0.5, CY + CD / 2 + 0.5, -0.3, 1.0)
box3(TRIM, CX - CW / 2 - 0.6, CY - CD / 2 - 0.6, CX + CW / 2 + 0.6, CY + CD / 2 + 0.6, ZC - 1.0, ZC - 0.2)
box3(TRIM, CX - CW / 2 - 0.25, CY - CD / 2 - 0.25, CX + CW / 2 + 0.25, CY + CD / 2 + 0.25, 7.0, 7.5)
GAB = {}
for face, (nx, ny) in ((0, (0.0, -1.0)), (1, (1.0, 0.0)), (2, (0.0, 1.0)), (3, (-1.0, 0.0))):
    L, nb = (CW, 6) if face % 2 == 0 else (CD, 4)
    fx, fy = CX + nx * CW / 2, CY + ny * CD / 2
    tx, ty = -ny, nx
    for j in range(nb + 1):                             # pilasters
        u = -L / 2 + L * j / nb
        c = (fx + tx * u, fy + ty * u)
        box3(TRIM, c[0] - 0.5 * abs(tx) - 0.35 * abs(nx), c[1] - 0.5 * abs(ty) - 0.35 * abs(ny),
             c[0] + 0.5 * abs(tx) + 0.35 * abs(nx), c[1] + 0.5 * abs(ty) + 0.35 * abs(ny), 1.0, ZC - 1.0)
    for j in range(nb):
        u = -L / 2 + L * (j + 0.5) / nb
        if face == 1:
            continue                                    # the apses cover the east end
        for z, h, w in ((2.4, 3.6, 1.6), (9.0, 3.8, 1.6)):
            q = P(fx + tx * u + nx * 0.05, fy + ty * u + ny * 0.05, z)
            GLASS.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), 'round'))
            box3(TRIM, fx + tx * u - abs(tx) * 1.3 - abs(nx) * 0.15 + nx * 0.1, fy + ty * u - abs(ty) * 1.3 - abs(ny) * 0.15 + ny * 0.1,
                 fx + tx * u + abs(tx) * 1.3 + abs(nx) * 0.15 + nx * 0.1, fy + ty * u + abs(ty) * 1.3 + abs(ny) * 0.15 + ny * 0.1, z + h + 0.2, z + h + 0.7)
    GAB[face] = (fx, fy, tx, ty, nx, ny, L, nb)
# the curving gables over the bays of the south, west and north fronts, green roofs running back from them
for face, bays in ((0, ((1, 8.0, 6.0), (2.5, 12.0, 8.5), (4, 8.0, 6.0))), (3, ((1, 9.0, 6.5), (3, 9.0, 6.5))), (2, ((1, 8.0, 6.0), (2.5, 12.0, 8.5), (4, 8.0, 6.0)))):
    fx, fy, tx, ty, nx, ny, L, nb = GAB[face]
    for bj, w, h in bays:
        u = -L / 2 + L * (bj + 0.5) / nb
        c = (fx + tx * u, fy + ty * u)
        curly(WHITE, c, (tx, ty), (nx, ny), w, h, ZC - 0.2, 0.6, back=0.35)
        curly(TRIM, c, (tx, ty), (nx, ny), w + 0.8, h + 0.5, ZC - 0.45, 0.45, back=0.1)
        q = P(c[0] + nx * 0.62, c[1] + ny * 0.62, ZC + h * 0.3)
        GLASS.append((q.x, q.y, q.z, 1.3 * S, 2.4 * S, (nx, ny), 'round'))
        depth = 9.0
        if abs(nx) > 0.5:
            gable_roof(f'gabRoof{face}{bj}', M['ssRoof'], (fx - nx * 0.1) * S if nx > 0 else (fx + 0.1) * S, (fx - nx * depth) * S if nx < 0 else (fx + 0.1) * S,
                       (c[1] - w / 2 + 0.4) * S, (c[1] + w / 2 - 0.4) * S, G + (ZC - 0.3) * S, (h * 0.7) * S, over=0.0, along='x')
        else:
            y0, y1 = sorted(((fy - ny * 0.4), (fy - ny * depth)))
            gable_roof(f'gabRoof{face}{bj}', M['ssRoof'], (c[0] - w / 2 + 0.4) * S, (c[0] + w / 2 - 0.4) * S, y0 * S, y1 * S, G + (ZC - 0.3) * S, (h * 0.7) * S, over=0.0, along='y')
hip_roof('mainRoof', M['ssRoof'], CX * S, CY * S, G + (ZC - 0.25) * S, (CW + 1.4) * S, (CD + 1.4) * S, 5.0 * S, over=0.0)
# the raised crossing, its own roof, and the great drum
box3(WHITE, CX - 8.0, CY - 8.0, CX + 8.0, CY + 8.0, ZC + 2.0, ZC + 8.0)
box3(TRIM, CX - 8.4, CY - 8.4, CX + 8.4, CY + 8.4, ZC + 7.4, ZC + 8.1)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    for u in (-4.0, 0.0, 4.0):
        q = P(CX + nx * 8.05 - ny * u, CY + ny * 8.05 + nx * u, ZC + 3.6)
        GLASS.append((q.x, q.y, q.z, 1.2 * S, 2.6 * S, (nx, ny), 'round'))
hip_roof('crossRoof', M['ssRoof'], CX * S, CY * S, G + (ZC + 8.05) * S, 17.6 * S, 17.6 * S, 2.6 * S, over=0.0)
drum('mainDrum', CX, CY, ZC + 9.2, 4.6, 8.0, 12)
pear('mainDome', CX, CY, ZC + 17.2, 5.0)
for sx in (-1, 1):
    for sy in (-1, 1):
        drum(f'drum{sx}{sy}', CX + sx * 12.5, CY + sy * 9.5, ZC + 1.4, 2.6, 7.6, 8)
        pear(f'dome{sx}{sy}', CX + sx * 12.5, CY + sy * 9.5, ZC + 9.0, 2.7)
        drum(f'smallDrum{sx}{sy}', CX + sx * 18.0, CY + sy * 3.5, ZC + 0.5, 1.8, 5.1, 6)
        pear(f'smallDome{sx}{sy}', CX + sx * 18.0, CY + sy * 3.5, ZC + 5.6, 1.9)
# the five apses at the east end
for j, (dy, r, h) in enumerate(((-12.0, 3.4, 11.0), (-6.0, 3.8, 13.0), (0.0, 4.6, 14.4), (6.0, 3.8, 13.0), (12.0, 3.4, 11.0))):
    ax = CX + CW / 2
    lathe(f'apse{j}', M['ssWhite'], [(r * S, 0.0), (r * S, h * S), (0.0, h * S)], P(ax, CY + dy, -0.3), segs=24)
    lathe(f'apseCornice{j}', M['ssTrim'], [((r + 0.35) * S, 0.0), ((r + 0.35) * S, 0.6 * S), (0.0, 0.6 * S)], P(ax, CY + dy, h - 0.9), segs=24)
    lathe(f'apseRoof{j}', M['ssRoof'], [((r + 0.5) * S, 0.0), ((r + 0.5) * S, 0.2 * S), (r * 0.5 * S, 1.6 * S), (0.0, 2.0 * S)], P(ax, CY + dy, h - 0.35), segs=24, smooth=True)
    q = P(ax + r, CY + dy, h * 0.35)
    GLASS.append((q.x, q.y, q.z, 1.0 * S, h * 0.36 * S, (1.0, 0.0), 'round'))

# ------------------------------------------------------------------ the bell tower over the gate, tier on tier
BX, BY = -44.0, -16.0
TIERS = [(7.5, -0.3, 19.3), (6.0, 19.0, 12.0), (5.0, 31.0, 10.0)]
for k, (h_, z0, h) in enumerate(TIERS):
    box3(BLUE, BX - h_, BY - h_, BX + h_, BY + h_, z0, z0 + h)
    box3(WHITE, BX - h_ - 0.4, BY - h_ - 0.4, BX + h_ + 0.4, BY + h_ + 0.4, z0 + h - 0.9, z0 + h)
    box3(WHITE, BX - h_ - 0.7, BY - h_ - 0.7, BX + h_ + 0.7, BY + h_ + 0.7, z0 + h - 0.45, z0 + h + 0.25)
    box3(WHITE, BX - h_ - 0.25, BY - h_ - 0.25, BX + h_ + 0.25, BY + h_ + 0.25, z0 + 0.3, z0 + 1.0)
    for sx in (-1, 1):                                  # paired white columns at the corners
        for sy in (-1, 1):
            for j, (ux, uy) in enumerate(((h_ - 1.1, h_ + 0.4), (h_ + 0.4, h_ - 1.1))):
                q = P(BX + sx * ux, BY + sy * uy, z0 + 1.0)
                column(f'bellCol{k}{sx}{sy}{j}', M['ssWhite'], q.x, q.y, q.z, (h - 1.9) * S, 0.42 * S, segs=10)
    for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
        if k == 0:
            q = P(BX + nx * (h_ + 0.05), BY + ny * (h_ + 0.05), 0)
            if abs(nx) > 0.5:                           # the gate's passage, west to east
                DARK.append((q.x, q.y, G, 5.0 * S, 8.0 * S, (nx, ny), 'round'))
            else:
                GLASS.append((q.x, q.y, G + 3.0 * S, 1.6 * S, 3.6 * S, (nx, ny), 'round'))
            for u in (-3.6, 0.0, 3.6):
                qq = P(BX + nx * (h_ + 0.05) - ny * u, BY + ny * (h_ + 0.05) + nx * u, 0)
                GLASS.append((qq.x, qq.y, G + 11.5 * S, 1.5 * S, 3.4 * S, (nx, ny), 'round'))
        else:
            q = P(BX + nx * (h_ + 0.03), BY + ny * (h_ + 0.03), 0)
            DARK.append((q.x, q.y, G + (z0 + 1.6) * S, h_ * 0.7 * S, (h - 3.6) * S, (nx, ny), 'round'))
ZT = TIERS[-1][1] + TIERS[-1][2]
lathe('bellTop', M['ssBlue'], [(4.2 / math.cos(math.pi / 8) * S, 0.0), (4.2 / math.cos(math.pi / 8) * S, 6.0 * S), (0.0, 6.0 * S)], P(BX, BY, ZT + 0.25), segs=8, matrix=None)
lathe('bellTopCornice', M['ssWhite'], [(4.9 / math.cos(math.pi / 8) * S, 0.0), (4.9 / math.cos(math.pi / 8) * S, 0.6 * S), (0.0, 0.6 * S)], P(BX, BY, ZT + 5.8), segs=8)
for j in range(8):
    a = 2 * math.pi * (j + 0.5) / 8
    q = P(BX + 4.2 * math.cos(a), BY + 4.2 * math.sin(a), ZT + 1.6)
    GLASS.append((q.x, q.y, q.z, 1.2 * S, 3.0 * S, (math.cos(a), math.sin(a)), 'round'))
pear('bellDome', BX, BY, ZT + 6.4, 4.6)

# ------------------------------------------------------------------ the Metropolitan's House behind, two storeys under a green roof
MX0, MX1, MY0, MY1 = 14.0, 42.0, 27.0, 37.0
box3(WHITE, MX0, MY0, MX1, MY1, -0.3, 10.0)
box3(TRIM, MX0 - 0.3, MY0 - 0.3, MX1 + 0.3, MY1 + 0.3, -0.3, 0.9)
box3(TRIM, MX0 - 0.45, MY0 - 0.45, MX1 + 0.45, MY1 + 0.45, 9.2, 10.0)
box3(TRIM, MX0 - 0.2, MY0 - 0.2, MX1 + 0.2, MY1 + 0.2, 4.8, 5.2)
for j in range(9):
    x = MX0 + (MX1 - MX0) * (j + 0.5) / 9
    for z in (1.6, 6.0):
        q = P(x, MY0 - 0.05, z)
        GLASS.append((q.x, q.y, q.z, 1.3 * S, 2.6 * S, (0.0, -1.0), 'round'))
curly(WHITE, ((MX0 + MX1) / 2, MY0), (1.0, 0.0), (0.0, -1.0), 9.0, 5.5, 9.8, 0.5, back=0.35)
curly(TRIM, ((MX0 + MX1) / 2, MY0), (1.0, 0.0), (0.0, -1.0), 9.8, 6.0, 9.55, 0.35, back=0.1)
hip_roof('metroRoof', M['ssRoof'], (MX0 + MX1) / 2 * S, (MY0 + MY1) / 2 * S, G + 9.95 * S, (MX1 - MX0 + 1.2) * S, (MY1 - MY0 + 1.2) * S, 3.6 * S, over=0.0)
slab('metroPath', M['ssPath'], [(x * S, y * S) for x, y in ((24.0, 23.5), (32.0, 23.5), (32.0, 27.2), (24.0, 27.2))], G - 0.002, G + 0.0025, margin=0.05)

# ------------------------------------------------------------------ the enclosure wall through the bell tower, the grounds
WALLX = BX
for y0, y1 in ((-62.0, BY - 7.5), (BY + 7.5, 62.0)):
    box3(WHITE, WALLX - 1.2, y0, WALLX + 1.2, y1, -0.3, 5.0)
    box3(GREEN, WALLX - 1.6, y0, WALLX + 1.6, y1, 5.0, 5.5)
    box3(GREEN, WALLX - 0.6, y0, WALLX + 0.6, y1, 5.5, 6.1)
slab('courtyard', M['ssSquare'], [(x * S, y * S) for x, y in ((-38.0, -28.0), (34.0, -28.0), (34.0, 24.0), (-38.0, 24.0))], G - 0.002, G + 0.003, margin=0.05)
slab('gatePath', M['ssPath'], [(x * S, y * S) for x, y in ((BX + 1.2, BY - 3.0), (-38.0, BY - 3.0), (-38.0, BY + 3.0), (BX + 1.2, BY + 3.0))], G - 0.002, G + 0.0025, margin=0.05)
slab('sofiaSquare', M['ssSquare'], [(x * S, y * S) for x, y in ((-120.0, -120.0), (WALLX - 1.3, -120.0), (WALLX - 1.3, 120.0), (-120.0, 120.0))], G - 0.003, G + 0.003, margin=0.04)
for k, (x, y) in enumerate(((-26.0, -40.0), (14.0, -50.0), (30.0, -44.0), (46.0, -32.0), (56.0, -14.0), (60.0, 6.0), (56.0, 26.0), (50.0, 44.0), (0.0, 44.0), (-16.0, 40.0), (-32.0, 36.0), (32.0, -60.0), (62.0, -40.0))):
    if math.hypot(x, y) > RC - 6.0:
        continue
    q = P(x, y, 0.0)
    tree(f'chestnut{k}', q.x, q.y, h=rng.uniform(10.0, 12.0) * S, r=rng.uniform(4.2, 5.0) * S, mat='leaf' if k % 2 else 'leafDark')
for k in range(34):
    zone = rng.random()
    if zone < 0.55:
        x, y = rng.uniform(-36.0, 32.0), rng.uniform(-27.0, -19.0)
    elif zone < 0.8:
        x, y = rng.uniform(-70.0, -48.0), rng.uniform(-44.0, 26.0)
    else:
        x, y = rng.uniform(-36.0, -21.0), rng.uniform(-18.0, 22.0)
    if math.hypot(x, y) > RC - 3.0:
        continue
    if abs(x - BX) < 9.5 and abs(y - BY) < 9.5:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), z=q.z + 0.001)

finish('white', WHITE, M['ssWhite'], smooth_sides=False)
finish('trim', TRIM, M['ssTrim'], smooth_sides=False)
finish('roofs', GREEN, M['ssRoof'], smooth_sides=False)
finish('blue', BLUE, M['ssBlue'], smooth_sides=False)
glazed('windows', GLASS, M['ssTrim'], depth=0.35 * S, bars=False)
windows('openings', M['shadow'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('saint-sophia')

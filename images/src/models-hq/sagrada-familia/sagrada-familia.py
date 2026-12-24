# The Sagrada Família in the high-quality look (hq.py, parts.py), laid out in metres on its Eixample
# block, the Nativity façade to the front over the Plaça de Gaudí. The Nativity façade's three portals
# under their gables, framed by their sculpted arches and thick with dripping, organic sculpture, the
# green cypress of the Tree of Life with its white doves over the middle one; its four bell towers rising
# from it, and the Passion façade's four behind, each ribbed, its parabolic spire honeycombed by rows of
# openings climbing round it in a spiral, the dark hollow showing through, and topped by Gaudí's mosaic
# pinnacle, the mitre in red, gold and white with its cross of white balls. Over the crossing the Jesus
# Christ tower, the tallest, its top in white glazed tiles with blue glass in its openings, under its
# cross of white and blue glass; round it the four evangelists' towers with their symbols; over the apse
# the Virgin Mary's tower with its glass star; the nave and transept in warm stones of every age, the
# hyperboloid windows round on the clerestory, the fruit-bowl pinnacles along the aisle walls, the apse's
# chapels and spikes; behind, the Passion façade's leaning, bone-like columns; at the far end the Glory
# façade unfinished, its tower stumps in raw concrete, the tower cranes over it. In front the Plaça de
# Gaudí with its pond and its trees in groves, the Eixample's blocks with their chamfered corners, their
# courtyards' low sheds and trees, the streets lined with plane trees, and crowds. The towers are drawn
# their heights, the plan a little shortened to fit the block; the people half as large again as life.
# Run: blender -b --factory-startup -P sagrada-familia.py -- sagrada-familia-1024.png 1024 sagrada-familia.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1882)
OX, OY = 5.0, 35.0
PL = Plan(0.01494, origin=(OX, OY))
S = PL.S
REACH = PL.reach
K = Kit(PL)

MATS_K = {
    'oldstone': cavity(material('sfOld', '#8f7c60', 0.9, vary='#7d6b51', vary_scale=40, bump=0.7, bump_scale=300), 0.012, 0.45),
    'stone': cavity(material('sfStone', '#c9b597', 0.85, vary='#b9a586', vary_scale=40, bump=0.4, bump_scale=300), 0.01, 0.6),
    'newstone': cavity(material('sfNew', '#dccfb6', 0.85, vary='#d0c2a7', vary_scale=40, bump=0.3, bump_scale=300), 0.01, 0.6),
    'roof': material('sfRoof', '#c4b89f', 0.85, vary='#b8ab91', vary_scale=60),
    'glaze': material('sfGlaze', '#eeece6', 0.3, vary='#e2dfd6', vary_scale=80),
    'concrete': cavity(material('sfConcrete', '#a9a59d', 0.9, vary='#9c988f', vary_scale=60), 0.01, 0.6),
    'shade': material('sfShade', '#2b2522', 0.9, emission=('#2b2522', 0.15)),
    'glass': material('sfGlass', '#6f93b8', 0.2, emission=('#7fa3c8', 0.12)),
    'blueglass': material('sfBlueGlass', '#4f7fb8', 0.2, emission=('#4f7fb8', 0.08)),
    'white': material('sfWhite', '#f2efe8', 0.4),
    'mosaicR': material('sfMosaicRed', '#b8322a', 0.4, vary='#a82c25', vary_scale=400),
    'gold': material('sfGold', '#d9a742', 0.3, metallic=0.9),
    'cypress': material('sfCypress', '#3f6b3a', 0.4, vary='#4a7a42', vary_scale=300),
    'fruitO': material('sfOrange', '#e08a2c', 0.4), 'fruitY': material('sfYellow', '#e3c13a', 0.4),
    'fruitR': material('sfRed', '#c0392b', 0.4), 'fruitG': material('sfGreen', '#5a9a3c', 0.4), 'fruitP': material('sfPurple', '#6b3d7a', 0.4),
    'craneW': material('sfCraneWhite', '#e6e3dc', 0.6), 'craneY': material('sfCraneYellow', '#e0b82e', 0.6), 'weight': material('sfWeight', '#8e8a84', 0.9),
    'bldA': cavity(material('sfBldA', '#e3d6bd', 0.85, vary='#d8cab0', vary_scale=60), 0.008, 0.6),
    'bldB': cavity(material('sfBldB', '#d2bc96', 0.85, vary='#c6af89', vary_scale=60), 0.008, 0.6),
    'bldC': cavity(material('sfBldC', '#c9c4b8', 0.85, vary='#bdb8ac', vary_scale=60), 0.008, 0.6),
    'bldD': cavity(material('sfBldD', '#e6dccb', 0.85, vary='#dad0be', vary_scale=60), 0.008, 0.6),
    'roofT': material('sfRoofTop', '#9e958a', 0.9, vary='#91887e', vary_scale=60),
    'trunk': material('sfTrunk', '#5e4f40', 0.9),
    'win': material('sfWin', '#3b3633', 0.6, emission=('#3b3633', 0.1)),
    'kerb': material('sfKerb', '#bdb5a6', 0.85),
}
FRUIT = ('fruitO', 'fruitY', 'fruitR', 'fruitG', 'fruitP')

# ------------------------------------------------------------------ the ground: streets, pavements, the plaça and its pond, the courtyards
HB, CB, PITCH = 56.65, 14.14, 133.3                            # the Eixample's half block, its chamfer, block to block
BC, PC = (0.0, 50.0), (0.0, 50.0 - PITCH)                      # the basilica's block, the Plaça de Gaudí's
POND_C, POND_R = (-8.0, -46.0), (22.0, 9.5)


def in_block(x, y, c, inset=0.0):
    dx, dy = abs(x - c[0]), abs(y - c[1])
    h = HB - inset
    return dx <= h and dy <= h and dx + dy <= 2.0 * h - CB


def block_of(x, y, inset=0.0):
    c = (round(x / PITCH) * PITCH, round((y - 50.0) / PITCH) * PITCH + 50.0)
    return c if in_block(x, y, c, inset) else ()


def same(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) < 1.0


def in_pond(x, y):
    return ((x - POND_C[0]) / POND_R[0]) ** 2 + ((y - POND_C[1]) / POND_R[1]) ** 2 < 1.0


def fits(poly, margin):
    return all(PL.r(px, py) < REACH - margin for px, py in poly)


def ground(x, y):
    return -0.6 if in_pond(x, y) else 0.0


GROUND_MATS = [material('sfAsphalt', '#605f60', 0.9, vary='#585758', vary_scale=200),
               material('sfPavement', '#bab3a7', 0.9, vary='#b0a99d', vary_scale=200),
               material('sfGravel', '#d4c4a0', 0.95, vary='#c9b995', vary_scale=200, bump=0.3, bump_scale=900),
               material('sfPond', '#6f97a4', 0.35, emission=('#7fa3ae', 0.08)),
               material('sfForecourt', '#cdc1aa', 0.9, vary='#c3b69f', vary_scale=200),
               material('sfCourtyard', '#a39b8b', 0.92, vary='#978f80', vary_scale=200, bump=0.3, bump_scale=900)]


def pick(z, nz, x, y):
    X, Y = x / S + OX, y / S + OY
    c = block_of(X, Y, -5.0)
    if not c:
        return 0
    if not in_block(X, Y, c):
        return 1
    if same(c, PC):
        return 3 if in_pond(X, Y) else 2
    if same(c, BC):
        return 4
    return 5 if in_block(X, Y, c, 18.0) else 1


land = ground_tile(lambda x, y: ground(x / S + OX, y / S + OY) * S, GROUND_MATS, pick, rings=320, segs=1000)
BEFORE = set(bpy.data.objects)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def loft(role, rings):
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y in pts] for pts, z in rings]
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(len(a)):
            j = (k + 1) % len(a)
            bm.faces.new((a[k], a[j], b[j], b[k]))


def ring(cx, cy, r, n=20, ribs=0):
    """A circle of n points; with ribs, fluted into that many rounded ribs."""
    pts = []
    for i in range(n):
        a = 2.0 * math.pi * i / n
        rr = r * (1.0 - 0.14 * (0.5 - 0.5 * math.cos(ribs * a))) if ribs else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def drum(role, cx, cy, r, z0, z1, n=20, ribs=0):
    loft(role, [(ring(cx, cy, r, n, ribs), z0), (ring(cx, cy, r, n, ribs), z1)])


def disc(role, x, y, nx, ny, d0, d1, zc, r):
    K.relief(role, x, y, nx, ny, d0, d1, [(r * math.cos(2.0 * math.pi * k / 16), zc + r * math.sin(2.0 * math.pi * k / 16)) for k in range(16)])


# ------------------------------------------------------------------ spires, their pinnacles, the fruit bowls


def spire(cx, cy, r0, z0, za, ztop, role, core='shade', ribs=10):
    """A ribbed parabolic spire from radius r0 at z0 towards its apex at za, built up to ztop: down each
    groove between the ribs a column of openings, the rows climbing round it in a spiral, the hollow
    inside (core) showing through them."""
    bm = K.bm(role)
    nt, nz = 4 * ribs, max(4, int((ztop - z0) / 1.6))
    rows, inner = [], []
    for j in range(nz + 1):
        z = z0 + (ztop - z0) * j / nz
        r = r0 * math.sqrt(max(0.0, 1.0 - (z - z0) / (za - z0)))
        rows.append([bm.verts.new(PL.p(x, y, z)) for x, y in ring(cx, cy, r, nt, ribs)])
        inner.append((ring(cx, cy, 0.7 * r, 12), z))
    for j in range(nz):
        for i in range(nt):
            if 1 <= j < nz - 2 and i % 4 in (1, 2) and j % 2 == 1 and (i // 4 + j // 2) % 3 != 0:
                continue
            i2 = (i + 1) % nt
            bm.faces.new((rows[j][i], rows[j][i2], rows[j + 1][i2], rows[j + 1][i]))
    bm.faces.new(rows[-1])
    loft(core, inner)


def mitre(cx, cy, z, h, w):
    """Gaudí's pinnacle on a bell tower: the gilt collar ringed with white balls, the mitre in red mosaic
    banded with gold and studded with white, and the cross of white balls over it."""
    drum('gold', cx, cy, 0.8 * w, z, z + 0.1 * h, 14)
    for k in range(10):
        a = 2.0 * math.pi * k / 10
        K.blob('white', cx + 0.85 * w * math.cos(a), cy + 0.85 * w * math.sin(a), z + 0.1 * h, 0.42)
    loft('mosaicR', [(rect(cx - w, cy - 0.8 * w, cx + w, cy + 0.8 * w), z + 0.1 * h), (rect(cx - 0.9 * w, cy - 0.7 * w, cx + 0.9 * w, cy + 0.7 * w), z + 0.45 * h),
                     (rect(cx - 0.45 * w, cy - 0.2 * w, cx + 0.45 * w, cy + 0.2 * w), z + 0.72 * h)])
    K.box('gold', cx - 0.97 * w, cy - 0.78 * w, cx + 0.97 * w, cy + 0.78 * w, z + 0.28 * h, z + 0.33 * h)
    for k in range(5):
        K.blob('white', cx - 0.7 * w + 0.35 * w * k, cy - 0.74 * w, z + 0.2 * h, 0.36)
        K.blob('gold', cx - 0.6 * w + 0.3 * w * k, cy - 0.6 * w, z + 0.52 * h, 0.32)
    zc = z + 0.84 * h
    K.blob('white', cx, cy, zc, 0.8)
    for dx, dy, dz in ((1.3, 0.0, 0.0), (-1.3, 0.0, 0.0), (0.0, 1.3, 0.0), (0.0, -1.3, 0.0), (0.0, 0.0, 1.3)):
        K.blob('white', cx + dx, cy + dy, zc + dz, 0.55)
    K.blob('gold', cx, cy, zc + 2.2, 0.4)


def fruit_bowl(x, y, z):
    K.box('stone', x - 0.8, y - 0.8, x + 0.8, y + 0.8, z, z + 6.0)
    K.blob('white', x, y, z + 6.4, 1.6, 0.45)
    for _ in range(7):
        K.blob(rng.choice(FRUIT), x + rng.uniform(-0.9, 0.9), y + rng.uniform(-0.9, 0.9), z + 7.0 + rng.uniform(0.0, 1.6), rng.uniform(0.55, 0.9))


def tower(cx, cy, r, z_body, h, role):
    """A bell tower: its ribbed drum with slit windows, the honeycombed spire, the pinnacle."""
    drum(role, cx, cy, r, 0.0, z_body, 40, 10)
    for zw in range(44, int(z_body) - 4, 8):
        for k in range(5):
            a = -0.5 * math.pi + 0.45 * (k - 2) + 0.2 * (zw % 3)
            K.opening('shade', cx + r * math.cos(a), cy + r * math.sin(a), float(zw), 0.9, 4.5, math.cos(a), math.sin(a), 'pointed', 0.5)
    ztop = h - 18.0
    spire(cx, cy, r, z_body, h - 4.0, ztop, role)
    mitre(cx, cy, ztop, 18.0, 2.7)


# ------------------------------------------------------------------ the nave, the transept, the apse
K.box('stone', -46.0, 28.0, 24.0, 72.0, 0.0, 30.0)
K.box('newstone', -46.0, 38.0, 24.0, 62.0, 30.0, 46.0)
loft('roof', [(rect(-46.0, 38.0, 24.0, 62.0), 46.0), (rect(-46.0, 49.6, 24.0, 50.4), 60.0)])
K.box('stone', -9.0, 15.0, 21.0, 85.0, 0.0, 30.0)
K.box('newstone', -1.0, 15.0, 13.0, 85.0, 30.0, 46.0)
loft('roof', [(rect(-1.0, 15.0, 13.0, 85.0), 46.0), (rect(5.6, 15.0, 6.4, 85.0), 60.0)])
for x in (-42.0, -35.0, -28.0, -21.0, -14.0):                                            # the aisle's windows, the clerestory's hyperboloids
    K.opening('shade', x, 28.0, 6.0, 3.6, 17.0, 0.0, -1.0, 'pointed', 0.6)
    disc('stone', x, 38.0, 0.0, -1.0, -0.2, 0.5, 38.0, 3.2)
    disc('glass', x, 38.0, 0.0, -1.0, 0.3, 0.7, 38.0, 2.2)
    fruit_bowl(x - 3.5, 28.8, 30.0)
for y in (19.0, 24.0):
    K.opening('shade', 21.0, y, 8.0, 2.6, 14.0, 1.0, 0.0, 'pointed', 0.6)
AX, AY = 34.0, 50.0                                                                     # the apse, its chapels and their spikes
drum('stone', AX, AY, 16.0, 0.0, 36.0, 28)
loft('roof', [(ring(AX, AY, 16.0, 28), 36.0), (ring(AX, AY, 13.5, 28), 42.0), (ring(AX, AY, 9.0, 28), 46.0), (ring(AX, AY, 6.0, 28), 47.5)])
for k in range(7):
    a = math.pi * (k / 6.0 - 0.5)
    px, py = AX + 16.0 * math.cos(a), AY + 16.0 * math.sin(a)
    drum('stone', px, py, 4.4, 0.0, 26.0, 14)
    K.opening('shade', px + 4.4 * math.cos(a), py + 4.4 * math.sin(a), 6.0, 2.0, 12.0, math.cos(a), math.sin(a), 'pointed', 0.6)
    spire(px, py, 2.2, 26.0, 58.0, 52.0, 'stone', 'shade', 6)
    K.blob('gold', px, py, 52.8, 0.9)

# ------------------------------------------------------------------ the Nativity façade: its portals, their arches, its sculpture, the cypress; its towers
K.box('oldstone', -22.0, 4.0, 34.0, 15.0, 0.0, 40.0)
GABLES = ((6.0, 8.0, 64.0, 40.0), (-10.5, 5.0, 50.0, 34.0), (22.5, 5.0, 50.0, 34.0))
for gx, half, peak, foot in GABLES:
    loft('oldstone', [(rect(gx - half, 3.0, gx + half, 15.0), foot), (rect(gx - 0.5, 3.0, gx + 0.5, 15.0), peak)])
PORTALS = ((6.0, 9.0, 24.0), (-10.5, 5.5, 17.0), (22.5, 5.5, 17.0))
for px, pw, ph in PORTALS:
    K.opening('shade', px, 4.0, 0.0, pw, ph, 0.0, -1.0, 'pointed', 1.4)


def gable_top(x):
    """How high the façade's sculpture climbs over x: the gables' slopes."""
    top = 40.0
    for gx, half, peak, foot in GABLES:
        if abs(x - gx) < half:
            top = max(top, peak - (peak - foot) * abs(x - gx) / half)
    return top


for px, pw, ph in PORTALS:                                                              # each portal's arches, ring on ring of sculpture
    for k in range(4):
        a = pw / 2 + 0.6 + 0.85 * k
        zs, zt = ph - 0.75 * pw, ph + 0.6 + 0.85 * k
        arc = math.hypot(a, zt - zs)
        jamb = zs / (zs + arc)
        n = int((zs + arc) * 2.0 / 0.85)
        for m in range(n + 1):
            u = abs(2.0 * m / n - 1.0)
            side = -1.0 if 2 * m < n else 1.0
            if u > 1.0 - jamb:
                x, z = px + side * a, zs * (1.0 - (u - (1.0 - jamb)) / jamb)
            else:
                q = u / (1.0 - jamb)
                x, z = px + side * a * math.sin(0.5 * math.pi * q), zt - (zt - zs) * (1.0 - math.cos(0.5 * math.pi * q))
            K.blob('oldstone', x, 3.2 - 0.25 * k, z, 0.5 - 0.06 * k, 1.2)
n_bl = 0
for _ in range(9000):                                                                   # the sculpture, dense and dripping
    x, z = rng.uniform(-21.5, 33.5), rng.uniform(0.0, 63.0)
    if z > gable_top(x) - 0.4 or any(abs(x - px) < pw / 2 + 0.3 and z < ph + 0.5 for px, pw, ph in PORTALS):
        continue
    r = rng.uniform(0.35, 0.85) * (1.3 if z > 16.0 else 1.0)
    K.blob('oldstone', x, 3.7 - rng.uniform(0.0, 0.8), z, r, rng.uniform(0.8, 1.6))
    n_bl += 1
    if n_bl >= 1100:
        break
for _ in range(70):                                                                     # drips hanging from the gables' edges
    gx, half = rng.choice(GABLES)[:2]
    x = gx + rng.uniform(-half, half)
    z = gable_top(x) - 0.6
    for k in range(5):
        K.blob('oldstone', x, 3.0, z - 1.0 * k, 0.7 - 0.12 * k, 1.7)
for k in range(10):                                                                     # the cypress, the Tree of Life, and its doves
    t = k / 9.0
    K.blob('cypress', 6.0, 3.4, 58.0 + 2.3 * k, 3.0 * (1.0 - t ** 1.6) + 0.5, 0.9)
for _ in range(12):
    a = rng.uniform(0.0, 6.283)
    K.blob('white', 6.0 + 3.4 * math.cos(a), 3.4 + 2.6 * math.sin(a), rng.uniform(60.0, 77.0), 0.5)
for tx, th in ((-18.0, 98.0), (-3.0, 107.0), (15.0, 107.0), (30.0, 98.0)):
    tower(tx, 9.5, 4.4, 50.0, th, 'oldstone')

# ------------------------------------------------------------------ the Passion façade behind: its towers, its leaning bone-like columns
K.box('stone', -22.0, 85.0, 34.0, 96.0, 0.0, 34.0)
for tx, th in ((-18.0, 98.0), (-3.0, 112.0), (15.0, 112.0), (30.0, 98.0)):
    tower(tx, 90.5, 4.4, 50.0, th, 'stone')
K.box('stone', -14.0, 97.0, 26.0, 104.0, 18.0, 21.0)
for k in range(6):
    cx = -12.0 + 7.2 * k
    lean = (cx - 6.0) * 0.12
    loft('newstone', [(ring(cx - lean, 101.0, 1.3, 10), 0.0), (ring(cx - 0.5 * lean, 101.0, 1.8, 10), 9.0), (ring(cx, 101.0, 1.2, 10), 18.0)])

# ------------------------------------------------------------------ the crossing: Jesus Christ's tower and the evangelists'; Mary's over the apse
for ex, ey in ((-6.5, 37.5), (18.5, 37.5), (-6.5, 62.5), (18.5, 62.5)):
    drum('stone', ex, ey, 5.2, 30.0, 100.0, 40, 10)
    for zw in (60.0, 72.0, 84.0):
        K.opening('shade', ex, ey - 5.2, zw, 1.2, 6.0, 0.0, -1.0, 'pointed', 0.5)
    spire(ex, ey, 5.2, 100.0, 133.0, 122.0, 'newstone')
    K.blob('gold', ex, ey, 124.5, 2.2, 0.9)
    K.blob('white', ex, ey, 128.0, 1.8, 1.2)
drum('stone', 6.0, 50.0, 9.5, 30.0, 118.0, 48, 12)
for zw in (66.0, 80.0, 94.0, 106.0):
    for k in range(5):
        a = -0.5 * math.pi + 0.5 * (k - 2)
        K.opening('shade', 6.0 + 9.5 * math.cos(a), 50.0 + 9.5 * math.sin(a), zw, 1.4, 7.0, math.cos(a), math.sin(a), 'pointed', 0.5)
spire(6.0, 50.0, 9.5, 118.0, 166.0, 152.0, 'glaze', 'blueglass', 12)
drum('white', 6.0, 50.0, 3.0, 152.0, 155.0, 16)
K.box('white', 4.8, 48.8, 7.2, 51.2, 155.0, 172.5)                                        # the cross, white and blue glass
K.box('white', -0.5, 48.8, 12.5, 51.2, 163.0, 165.4)
K.box('white', 4.8, 43.5, 7.2, 56.5, 163.0, 165.4)
K.box('blueglass', 5.4, 48.6, 6.6, 49.0, 156.0, 171.5)
K.box('blueglass', 0.0, 48.6, 12.0, 49.0, 163.6, 164.8)
K.box('blueglass', 7.2, 44.0, 7.4, 56.0, 163.6, 164.8)
drum('stone', AX, AY, 7.0, 36.0, 100.0, 40, 10)
for zw in (58.0, 72.0, 86.0):
    K.opening('shade', AX, AY - 7.0, zw, 1.3, 7.0, 0.0, -1.0, 'pointed', 0.5)
    K.opening('shade', AX + 7.0, AY, zw, 1.3, 7.0, 1.0, 0.0, 'pointed', 0.5)
spire(AX, AY, 7.0, 100.0, 134.0, 126.0, 'glaze', 'blueglass', 10)
drum('glass', AX, AY, 1.0, 126.0, 129.0, 10)
K.blob('glass', AX, AY, 131.0, 2.4)                                                        # Mary's star, twelve-pointed
for k in range(12):
    a, e = 2.0 * math.pi * k / 12, (0.6 if k % 2 else -0.6)
    for j in range(1, 5):
        d = 1.5 * j
        K.blob('glass', AX + d * math.cos(a) * math.cos(e), AY + d * math.sin(a) * math.cos(e), 131.0 + d * math.sin(e), 1.0 - 0.2 * j)

# ------------------------------------------------------------------ the Glory façade, unfinished, and the cranes
K.box('concrete', -56.0, 22.0, -46.0, 78.0, 0.0, 26.0)
for y in (26.0, 34.0, 42.0, 58.0, 66.0, 74.0):
    K.opening('shade', -56.0, y, 0.0, 4.0, 18.0, -1.0, 0.0, 'pointed', 1.0)
for ty, th in ((30.0, 48.0), (43.0, 64.0), (57.0, 60.0), (70.0, 44.0)):
    drum('concrete', -51.0, ty, 4.4, 26.0, th)


def crane(x, y, h, jib, a):
    """A tower crane: its lattice mast, the cab, the jib with its trolley, the counter-jib and its weights."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            K.box('craneW', x + sx * 1.1 - 0.15, y + sy * 1.1 - 0.15, x + sx * 1.1 + 0.15, y + sy * 1.1 + 0.15, 0.0, h)
    for z in range(0, int(h) - 4, 4):
        K.relief('craneW', x, y - 1.1, 0.0, -1.0, -0.1, 0.1, [(-1.1, z), (-0.85, z), (1.1, z + 4.0), (0.85, z + 4.0)])
        K.relief('craneW', x + 1.1, y, 1.0, 0.0, -0.1, 0.1, [(-1.1, z + 4.0), (-0.85, z + 4.0), (1.1, z), (0.85, z)])
    K.box('craneY', x - 1.4, y - 1.4, x + 1.4, y + 1.4, h, h + 3.0)
    K.box('craneW', x - 0.6, y - 0.6, x + 0.6, y + 0.6, h + 3.0, h + 10.0)
    ca, sa = math.cos(a), math.sin(a)
    K.turned_box('craneY', x + ca * jib / 2, y + sa * jib / 2, jib, 1.4, h + 1.6, h + 3.2, a)
    K.turned_box('craneY', x - ca * 9.0, y - sa * 9.0, 18.0, 1.6, h + 1.6, h + 3.2, a)
    K.turned_box('weight', x - ca * 15.0, y - sa * 15.0, 4.0, 2.6, h - 1.0, h + 1.6, a)
    K.turned_box('craneW', x + ca * jib * 0.6, y + sa * jib * 0.6, 1.6, 1.6, h, h + 1.6, a)


crane(-52.0, 12.0, 115.0, 50.0, math.radians(25.0))
crane(-48.0, 90.0, 95.0, 42.0, math.radians(-35.0))

# ------------------------------------------------------------------ the Eixample round about: blocks of flats round their courtyards
CAM = (0.342, -0.94)
LOTS, BLOCKS = [], []
for i in range(-1, 2):
    for j in range(-1, 2):
        c = (PITCH * i, 50.0 + PITCH * j)
        if same(c, BC) or same(c, PC):
            continue
        BLOCKS.append(c)
        outer = [(c[0] + x, c[1] + y) for x, y in ((-HB + CB, -HB), (HB - CB, -HB), (HB, -HB + CB), (HB, HB - CB), (HB - CB, HB), (-HB + CB, HB), (-HB, HB - CB), (-HB, -HB + CB))]
        inner = offset_outline(outer, -18.0)
        for k in range(8):
            (ax, ay), (bx, by) = outer[k], outer[(k + 1) % 8]
            (iax, iay), (ibx, iby) = inner[k], inner[(k + 1) % 8]
            ln = math.hypot(bx - ax, by - ay)
            cuts = [0.0]
            while cuts[-1] < 1.0:
                cuts.append(min(1.0, cuts[-1] + rng.uniform(12.0, 20.0) / ln))
            for t0, t1 in zip(cuts, cuts[1:]):
                for a0, a1, f in ((t0, t1, 1.0), (t0, t1, 0.55), (t0, 0.5 * (t0 + t1), 0.55), (0.5 * (t0 + t1), t1, 0.55)):
                    o0, o1 = (ax + (bx - ax) * a0, ay + (by - ay) * a0), (ax + (bx - ax) * a1, ay + (by - ay) * a1)
                    i0 = (iax + (ibx - iax) * a0, iay + (iby - iay) * a0)
                    i1 = (iax + (ibx - iax) * a1, iay + (iby - iay) * a1)
                    poly = [o0, o1, (o1[0] + (i1[0] - o1[0]) * f, o1[1] + (i1[1] - o1[1]) * f), (o0[0] + (i0[0] - o0[0]) * f, o0[1] + (i0[1] - o0[1]) * f)]
                    if (a1 - a0) * ln > 5.0 and fits(poly, 4.0):
                        LOTS.append((poly, (by - ay) / ln, -(bx - ax) / ln))
                        break
for poly, nx, ny in LOTS:
    h = rng.uniform(18.0, 26.0)
    role = rng.choice(('bldA', 'bldB', 'bldC', 'bldD'))
    K.solid(role, poly, 0.0, h)
    K.solid('roofT', offset_outline(poly, -0.6), h, h + 0.3)
    if rng.random() < 0.5:
        mx, my = sum(p[0] for p in poly) / 4.0, sum(p[1] for p in poly) / 4.0
        K.box('roofT', mx - 2.0, my - 2.0, mx + 2.0, my + 2.0, h, h + 3.0)
    if nx * CAM[0] + ny * CAM[1] > 0.15:                                                       # windows on the faces the eye sees
        (ax, ay), (bx, by) = poly[0], poly[1]
        ln = math.hypot(bx - ax, by - ay)
        n = max(1, int((ln - 2.0) / 3.6))
        for k in range(n):
            t = (k + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            for z in range(4, int(h) - 2, 3):
                K.opening('win', x, y, float(z) + 0.5, 1.3, 2.0 if z > 4 else 2.6, nx, ny, 'rect', 0.3)

# ------------------------------------------------------------------ the pond's kerb; the trees: the plaça's groves, the courtyards', the streets' plane trees
POND = [(POND_C[0] + POND_R[0] * math.cos(2.0 * math.pi * k / 40), POND_C[1] + POND_R[1] * math.sin(2.0 * math.pi * k / 40)) for k in range(40)]
K.band('kerb', POND, -0.7, 0.35, 0.8)
TREES = []


def plant(x, y, h, gap):
    if PL.r(x, y) < REACH - 8.0 and not in_pond(x, y) and not any(math.hypot(x - tx, y - ty) < gap for tx, ty, _ in TREES):
        TREES.append((x, y, h))


for gx, gy, n in ((34.0, -40.0, 10), (36.0, -56.0, 7), (-42.0, -38.0, 8), (-40.0, -54.0, 6), (14.0, -56.0, 4), (-22.0, -34.0, 4)):
    for _ in range(n * 10):
        x, y = gx + rng.uniform(-10.0, 10.0), gy + rng.uniform(-7.0, 7.0)
        if in_block(x, y, PC, 6.0) and math.hypot((x - POND_C[0]) / (POND_R[0] + 5.0), (y - POND_C[1]) / (POND_R[1] + 5.0)) > 1.0:
            plant(x, y, rng.uniform(11.0, 14.0), 3.6)
for c in BLOCKS:                                                                        # the courtyards' sheds and trees
    sheds = 0
    for _ in range(30):
        x, y, w, d = c[0] + rng.uniform(-30.0, 30.0), c[1] + rng.uniform(-30.0, 30.0), rng.uniform(7.0, 15.0), rng.uniform(6.0, 12.0)
        poly = rect(x - w / 2, y - d / 2, x + w / 2, y + d / 2)
        if fits(poly, 5.0) and all(in_block(px, py, c, 19.0) for px, py in poly):
            K.solid(rng.choice(('bldA', 'bldC', 'roofT')), poly, 0.0, rng.uniform(3.5, 6.5))
            sheds += 1
            if sheds >= 3:
                break
    for _ in range(2):
        gx, gy = c[0] + rng.uniform(-25.0, 25.0), c[1] + rng.uniform(-25.0, 25.0)
        for _ in range(12):
            x, y = gx + rng.uniform(-7.0, 7.0), gy + rng.uniform(-7.0, 7.0)
            if in_block(x, y, c, 21.0):
                plant(x, y, rng.uniform(9.0, 12.0), 4.4)
STREETS = [((-130.0, -24.2), (130.0, -24.2)), ((59.2, -6.0), (59.2, 106.0)), ((74.2, -130.0), (74.2, 130.0)), ((-74.2, -130.0), (-74.2, 130.0)),
           ((-59.2, -130.0), (-59.2, -29.0)), ((59.2, -130.0), (59.2, -29.0)), ((-130.0, -8.7), (-77.0, -8.7)), ((77.0, -8.7), (130.0, -8.7))]
for (ax, ay), (bx, by) in STREETS:                                                      # plane trees along the pavements, in runs with gaps
    ln = math.hypot(bx - ax, by - ay)
    t = rng.uniform(0.0, 8.0)
    while t < ln:
        if rng.random() < 0.7:
            for k in range(rng.randint(2, 4)):
                s = (t + 7.5 * k) / ln
                if s < 1.0:
                    plant(ax + (bx - ax) * s, ay + (by - ay) * s, rng.uniform(9.0, 12.0), 5.0)
            t += 30.0
        else:
            t += 16.0
for half, (name, colour, vary) in enumerate((('sfTreesA', '#557f3a', '#5f8a40'), ('sfTreesB', '#46703a', '#4f7a40'))):
    mb = bpy.data.metaballs.new(name)
    mb.resolution = mb.render_resolution = 0.0022
    for x, y, h in TREES[half::2]:
        K.box('trunk', x - 0.3, y - 0.3, x + 0.3, y + 0.3, -0.1, h * 0.5)
        for _ in range(4):                                                              # lobes running into the neighbours': a canopy, not lollipops
            el = mb.elements.new(type='ELLIPSOID')
            el.co = PL.p(x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.8, 1.8), h * rng.uniform(0.6, 0.8))
            el.radius = 1.6 * h * rng.uniform(0.24, 0.3) * S
            el.size_z = 0.7
    mb.materials.append(material(name, colour, 0.85, vary=vary, vary_scale=300, bump=0.6, bump_scale=2000, emission=(colour, 0.12)))
    bpy.context.collection.objects.link(bpy.data.objects.new(name, mb))

# ------------------------------------------------------------------ build; crowds
K.build(MATS_K, 'sf')
spots = []
for _ in range(110):                                                                    # before the Nativity façade
    spots.append((rng.uniform(-21.0, 33.0), rng.uniform(-5.5, 2.6)))
for _ in range(400):                                                                    # in the plaça, round the pond
    x, y = rng.uniform(-56.0, 56.0), rng.uniform(-80.0, -27.0)
    if not in_pond(x, y) and in_block(x, y, PC, 2.0) and PL.r(x, y) < REACH - 6.0 and not any(math.hypot(x - tx, y - ty) < 2.0 for tx, ty, _ in TREES):
        spots.append((x, y))
    if len(spots) >= 220:
        break
for _ in range(60):                                                                     # on the pavements
    x, y = rng.uniform(-60.0, 70.0), rng.choice((rng.uniform(-10.0, -7.5), rng.uniform(-25.5, -22.0)))
    if PL.r(x, y) < REACH - 6.0:
        spots.append((x, y))
K.people(spots, PL.people_scale(1.5), seed=1882)

R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # turned so the apse's side shows
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('sagrada-familia')

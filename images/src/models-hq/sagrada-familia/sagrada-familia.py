# The Sagrada Família in the high-quality look (hq.py, parts.py), laid out in metres on its Eixample
# block, the Nativity façade to the front over the Plaça de Gaudí. The Nativity façade's three portals
# under their gables, thick with dripping, organic sculpture, the green cypress of the Tree of Life with
# its white doves over the middle one; its four bell towers rising from it, and the Passion façade's
# four behind, each a parabolic spire cut by its spiral of openings, the dark hollow showing through,
# and topped by Gaudí's mosaic pinnacle, the mitre in red, gold and white with its cross of white balls.
# Over the crossing the Jesus Christ tower, the tallest, its top in white glazed tiles and glass under
# its cross of white and blue glass; round it the four evangelists' towers with their symbols; over the
# apse the Virgin Mary's tower with its star; the nave and transept in warm stones of every age, the
# hyperboloid windows round on the clerestory, the fruit-bowl pinnacles along the aisle walls, the
# apse's chapels and spikes; behind, the Passion façade's leaning, bone-like columns; at the far end
# the Glory façade unfinished, its tower stumps in raw concrete, the tower cranes over it. In front the
# Plaça de Gaudí with its pond and its trees in groves, the Eixample's blocks with their chamfered
# corners and courtyards all round, the streets, and crowds. The towers are drawn their heights; the
# people half as large again as life.
# Run: blender -b --factory-startup -P sagrada-familia.py -- sagrada-familia-1024.png 1024 sagrada-familia.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1882)
OX, OY = 0.0, 15.0
PL = Plan(0.0083, origin=(OX, OY))
S = PL.S
REACH = PL.reach
K = Kit(PL)

MATS_K = {
    'oldstone': cavity(material('sfOld', '#9e8566', 0.9, vary='#8a7255', vary_scale=40, bump=0.6, bump_scale=300), 0.012, 0.5),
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
    'win': material('sfWin', '#3b3633', 0.6, emission=('#3b3633', 0.1)),
    'kerb': material('sfKerb', '#bdb5a6', 0.85),
}
FRUIT = ('fruitO', 'fruitY', 'fruitR', 'fruitG', 'fruitP')

# ------------------------------------------------------------------ the ground: streets, pavements, the plaça, its pond, the courtyards
HB, CB, PITCH = 56.65, 14.14, 133.3                            # the Eixample's half block, its chamfer, block to block
BC, PC = (0.0, 50.0), (0.0, -83.3)                             # the basilica's block, the Plaça de Gaudí's
POND_C, POND_R = (-14.0, -80.0), (34.0, 17.0)


def in_block(x, y, c, inset=0.0):
    dx, dy = abs(x - c[0]), abs(y - c[1])
    h = HB - inset
    return dx <= h and dy <= h and dx + dy <= 2.0 * h - CB


def block_of(x, y):
    c = (round(x / PITCH) * PITCH, round((y - 50.0) / PITCH) * PITCH + 50.0)
    return c if in_block(x, y, c) else ()


def in_pond(x, y):
    return ((x - POND_C[0]) / POND_R[0]) ** 2 + ((y - POND_C[1]) / POND_R[1]) ** 2 < 1.0


GROVES = [(-50.0, -112.0, 5), (24.0, -112.0, 5), (40.0, -72.0, 4), (38.0, -42.0, 4), (-46.0, -46.0, 4), (-2.0, -128.0, 3), (-44.0, -128.0, 3), (48.0, -128.0, 3)]


def ground(x, y):
    return 0.4 if in_pond(x, y) else 1.0


GROUND_MATS = [material('sfAsphalt', '#5f5f62', 0.9, vary='#57575a', vary_scale=200),
               material('sfPavement', '#bdb7ad', 0.9, vary='#b3ada3', vary_scale=200),
               material('sfGravel', '#d8c8a4', 0.95, vary='#cdbd99', vary_scale=200, bump=0.3, bump_scale=900),
               material('sfPond', '#6f97a4', 0.35, emission=('#7fa3ae', 0.08)),
               material('sfLawn', '#6f8a45', 0.92, vary='#647e3e', vary_scale=150, bump=0.3, bump_scale=900),
               material('sfPlaza', '#d3c7b1', 0.9, vary='#c9bca5', vary_scale=200)]


def pick(z, nz, x, y):
    X, Y = x / S + OX, y / S + OY
    c = block_of(X, Y)
    if not c:
        return 0
    if not in_block(X, Y, c, 5.0):
        return 1
    if c == PC:
        if in_pond(X, Y):
            return 3
        if any(math.hypot(X - gx, Y - gy) < 13.0 + 2.0 * math.sin(X / 3.0 + Y / 4.0) for gx, gy, _ in GROVES):
            return 4
        return 2
    return 5 if c == BC else 1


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


def ring(cx, cy, r, n=20):
    return [(cx + r * math.cos(2.0 * math.pi * i / n), cy + r * math.sin(2.0 * math.pi * i / n)) for i in range(n)]


def drum(role, cx, cy, r, z0, z1, n=20):
    loft(role, [(ring(cx, cy, r, n), z0), (ring(cx, cy, r, n), z1)])


def disc(role, x, y, nx, ny, d0, d1, zc, r):
    K.relief(role, x, y, nx, ny, d0, d1, [(r * math.cos(2.0 * math.pi * k / 16), zc + r * math.sin(2.0 * math.pi * k / 16)) for k in range(16)])


# ------------------------------------------------------------------ spires, their pinnacles, the fruit bowls


def spire(cx, cy, r0, z0, za, ztop, role, slots=True):
    """A parabolic spire from radius r0 at z0 towards its apex at za, built up to ztop: its surface cut by
    openings climbing round it in a spiral, its dark hollow inside showing through them."""
    bm = K.bm(role)
    nt, nz = 20, max(4, int((ztop - z0) / 1.8))
    rows, core = [], []
    for j in range(nz + 1):
        z = z0 + (ztop - z0) * j / nz
        r = r0 * math.sqrt(max(0.0, 1.0 - (z - z0) / (za - z0)))
        rows.append([bm.verts.new(PL.p(cx + r * math.cos(2.0 * math.pi * i / nt), cy + r * math.sin(2.0 * math.pi * i / nt), z)) for i in range(nt)])
        core.append((ring(cx, cy, 0.55 * r, 10), z))
    for j in range(nz):
        for i in range(nt):
            if slots and 1 <= j < nz - 2 and (i + 2 * j) % 5 == 0:
                continue
            i2 = (i + 1) % nt
            bm.faces.new((rows[j][i], rows[j][i2], rows[j + 1][i2], rows[j + 1][i]))
    bm.faces.new(rows[-1])
    if slots:
        loft('shade', core)


def mitre(cx, cy, z, h):
    """Gaudí's pinnacle on a bell tower: the gilt collar with its white balls, the mitre in red mosaic
    with gold, and the cross of white balls over it."""
    drum('gold', cx, cy, 1.7, z, z + 0.12 * h, 12)
    for k in range(8):
        a = 2.0 * math.pi * k / 8
        K.blob('white', cx + 1.8 * math.cos(a), cy + 1.8 * math.sin(a), z + 0.12 * h, 0.45)
    loft('mosaicR', [(rect(cx - 1.9, cy - 1.9, cx + 1.9, cy + 1.9), z + 0.12 * h), (rect(cx - 1.7, cy - 1.5, cx + 1.7, cy + 1.5), z + 0.42 * h),
                     (rect(cx - 1.0, cy - 0.35, cx + 1.0, cy + 0.35), z + 0.72 * h)])
    for k in range(5):
        K.blob('gold', cx - 1.2 + 0.6 * k, cy - 1.6, z + 0.26 * h, 0.32)
        K.blob('white', cx - 0.9 + 0.45 * k, cy - 1.0, z + 0.55 * h, 0.28)
    zc = z + 0.8 * h
    K.blob('white', cx, cy, zc, 0.75)
    for dx, dy, dz in ((1.2, 0.0, 0.0), (-1.2, 0.0, 0.0), (0.0, 1.2, 0.0), (0.0, -1.2, 0.0), (0.0, 0.0, 1.2)):
        K.blob('white', cx + dx, cy + dy, zc + dz, 0.5)
    K.blob('gold', cx, cy, zc + 2.0, 0.35)


def fruit_bowl(x, y, z):
    K.box('stone', x - 0.8, y - 0.8, x + 0.8, y + 0.8, z, z + 6.0)
    K.blob('white', x, y, z + 6.4, 1.6, 0.45)
    for _ in range(7):
        K.blob(rng.choice(FRUIT), x + rng.uniform(-0.9, 0.9), y + rng.uniform(-0.9, 0.9), z + 7.0 + rng.uniform(0.0, 1.6), rng.uniform(0.55, 0.9))


def tower(cx, cy, r, z_body, h, role):
    """A bell tower: its drum with slit windows, the perforated parabolic spire, the pinnacle."""
    drum(role, cx, cy, r, 0.0, z_body)
    for zw in range(14, int(z_body) - 6, 9):
        for k in range(6):
            a = math.pi * (k / 6.0 - 0.95) + 0.3 * (zw % 2)
            K.opening('shade', cx + r * math.cos(a), cy + r * math.sin(a), float(zw), 1.0, 4.5, math.cos(a), math.sin(a), 'pointed', 0.5)
    ztop = h - 14.0
    spire(cx, cy, r, z_body, h - 4.0, ztop, role)
    mitre(cx, cy, ztop, 14.0)


# ------------------------------------------------------------------ the nave, the transept, the apse
K.box('stone', -50.0, 28.0, 30.0, 72.0, 0.0, 30.0)
K.box('newstone', -50.0, 38.0, 30.0, 62.0, 30.0, 46.0)
loft('roof', [(rect(-50.0, 38.0, 30.0, 62.0), 46.0), (rect(-50.0, 49.6, 30.0, 50.4), 60.0)])
K.box('stone', -5.0, 15.0, 25.0, 85.0, 0.0, 30.0)
K.box('newstone', 3.0, 15.0, 17.0, 85.0, 30.0, 46.0)
loft('roof', [(rect(3.0, 15.0, 17.0, 85.0), 46.0), (rect(9.6, 15.0, 10.4, 85.0), 60.0)])
for x in (-46.0, -39.0, -32.0, -25.0, -18.0, -11.0):                                     # the aisle's windows, the clerestory's hyperboloids
    K.opening('shade', x, 28.0, 6.0, 3.6, 17.0, 0.0, -1.0, 'pointed', 0.6)
    disc('stone', x, 38.0, 0.0, -1.0, -0.2, 0.5, 38.0, 3.2)
    disc('glass', x, 38.0, 0.0, -1.0, 0.3, 0.7, 38.0, 2.2)
    fruit_bowl(x - 3.5, 28.8, 30.0)
fruit_bowl(-49.0, 28.8, 30.0)
for y in (19.0, 24.0):
    K.opening('shade', 25.0, y, 8.0, 2.6, 14.0, 1.0, 0.0, 'pointed', 0.6)
    K.opening('shade', -5.0, y, 8.0, 2.6, 14.0, -1.0, 0.0, 'pointed', 0.6)
for x in (6.0, 14.0):
    disc('stone', x, 15.0, 0.0, -1.0, -0.2, 0.5, 39.0, 2.6)
    disc('glass', x, 15.0, 0.0, -1.0, 0.3, 0.7, 39.0, 1.8)
AX, AY = 42.0, 50.0                                                                     # the apse, its chapels and their spikes
drum('stone', AX, AY, 20.0, 0.0, 36.0, 28)
loft('roof', [(ring(AX, AY, 20.0, 28), 36.0), (ring(AX, AY, 17.0, 28), 42.0), (ring(AX, AY, 12.0, 28), 46.0), (ring(AX, AY, 8.0, 28), 47.5)])
for k in range(7):
    a = math.pi * (k / 6.0 - 0.5)
    px, py = AX + 20.0 * math.cos(a), AY + 20.0 * math.sin(a)
    drum('stone', px, py, 5.0, 0.0, 26.0, 14)
    K.opening('shade', px + 5.0 * math.cos(a), py + 5.0 * math.sin(a), 6.0, 2.2, 12.0, math.cos(a), math.sin(a), 'pointed', 0.6)
    spire(px, py, 2.2, 26.0, 58.0, 52.0, 'stone', slots=False)
    K.blob('gold', px, py, 52.8, 0.9)

# ------------------------------------------------------------------ the Nativity façade: its portals, its sculpture, the cypress; its towers
K.box('oldstone', -22.0, 4.0, 42.0, 15.0, 0.0, 40.0)
loft('oldstone', [(rect(-1.0, 3.0, 21.0, 15.0), 40.0), (rect(9.0, 3.0, 11.0, 15.0), 62.0)])
for gx in (-9.0, 29.0):
    loft('oldstone', [(rect(gx - 6.0, 3.0, gx + 6.0, 15.0), 32.0), (rect(gx - 0.5, 3.0, gx + 0.5, 15.0), 46.0)])
PORTALS = ((10.0, 11.0, 22.0), (-9.0, 6.5, 15.0), (29.0, 6.5, 15.0))
for px, pw, ph in PORTALS:
    K.opening('shade', px, 4.0, 0.0, pw, ph, 0.0, -1.0, 'pointed', 1.4)


def gable_top(x):
    """How high the façade's sculpture climbs over x: the gables' slopes."""
    top = 40.0
    for gx, half, peak, foot in ((10.0, 11.0, 62.0, 40.0), (-9.0, 6.0, 46.0, 32.0), (29.0, 6.0, 46.0, 32.0)):
        if abs(x - gx) < half:
            top = max(top, peak - (peak - foot) * abs(x - gx) / half)
    return top


n_bl = 0
for _ in range(6000):                                                                   # the sculpture, dense and dripping
    x, z = rng.uniform(-21.0, 41.0), rng.uniform(0.0, 61.0)
    if z > gable_top(x) - 0.5 or any(abs(x - px) < pw / 2 + 0.2 and z < ph - 0.3 for px, pw, ph in PORTALS):
        continue
    r = rng.uniform(0.5, 1.6) * (1.5 if z > 14.0 else 1.0)
    K.blob('oldstone', x, 3.6 - rng.uniform(0.0, 0.9), z, r, rng.uniform(0.9, 1.5))
    n_bl += 1
    if n_bl >= 650:
        break
for _ in range(60):                                                                     # drips hanging from the arches and gables
    px, pw, ph = rng.choice(PORTALS)
    x = px + rng.uniform(-pw / 2 - 1.5, pw / 2 + 1.5)
    z = ph + rng.uniform(0.0, 2.5) if abs(x - px) < pw / 2 else rng.uniform(ph * 0.5, ph)
    for k in range(4):
        K.blob('oldstone', x, 2.9, z - 1.1 * k, 0.75 - 0.15 * k, 1.6)
for k in range(10):                                                                     # the cypress, the Tree of Life, and its doves
    t = k / 9.0
    K.blob('cypress', 10.0, 5.0, 54.0 + 2.3 * k, 3.4 * (1.0 - t ** 1.6) + 0.6, 0.9)
for _ in range(10):
    a = rng.uniform(0.0, 6.283)
    K.blob('white', 10.0 + 3.6 * math.cos(a), 5.0 + 3.0 * math.sin(a), rng.uniform(56.0, 74.0), 0.55)
for tx, th in ((-17.0, 98.0), (-1.0, 107.0), (21.0, 107.0), (37.0, 98.0)):
    tower(tx, 8.0, 4.4, 50.0, th, 'oldstone')

# ------------------------------------------------------------------ the Passion façade behind: its towers, its leaning bone-like columns
K.box('stone', -22.0, 85.0, 42.0, 96.0, 0.0, 34.0)
for tx, th in ((-17.0, 98.0), (-1.0, 112.0), (21.0, 112.0), (37.0, 98.0)):
    tower(tx, 92.0, 4.4, 50.0, th, 'stone')
K.box('stone', -10.0, 97.0, 30.0, 104.0, 18.0, 21.0)
for k in range(6):
    cx = -8.0 + 7.2 * k
    lean = (cx - 10.0) * 0.12
    loft('newstone', [(ring(cx - lean, 101.0, 1.3, 10), 0.0), (ring(cx - 0.5 * lean, 101.0, 1.8, 10), 9.0), (ring(cx, 101.0, 1.2, 10), 18.0)])

# ------------------------------------------------------------------ the crossing: Jesus Christ's tower and the evangelists'; Mary's over the apse
for ex, ey in ((-2.5, 37.5), (22.5, 37.5), (-2.5, 62.5), (22.5, 62.5)):
    drum('stone', ex, ey, 5.2, 30.0, 100.0)
    for zw in (60.0, 72.0, 84.0):
        K.opening('shade', ex, ey - 5.2, zw, 1.2, 6.0, 0.0, -1.0, 'pointed', 0.5)
    spire(ex, ey, 5.2, 100.0, 133.0, 122.0, 'newstone')
    K.blob('gold', ex, ey, 124.5, 2.2, 0.9)
    K.blob('white', ex, ey, 128.0, 1.8, 1.2)
drum('stone', 10.0, 50.0, 9.5, 30.0, 118.0, 24)
for zw in (66.0, 80.0, 94.0, 106.0):
    for k in range(5):
        a = math.pi * (k / 4.0 - 1.0) * 0.8 - 0.35 * math.pi
        K.opening('shade', 10.0 + 9.5 * math.cos(a), 50.0 + 9.5 * math.sin(a), zw, 1.4, 7.0, math.cos(a), math.sin(a), 'pointed', 0.5)
spire(10.0, 50.0, 9.5, 118.0, 166.0, 152.0, 'glaze')
RG = 9.5 * math.sqrt(1.0 - (126.0 - 118.0) / 48.0)
for k in range(12):                                                                     # glass in the glazed top
    a = 2.0 * math.pi * k / 12
    K.opening('blueglass', 10.0 + RG * math.cos(a), 50.0 + RG * math.sin(a), 122.0, 1.2, 9.0, math.cos(a), math.sin(a), 'rect', 0.6)
K.box('white', 8.8, 48.8, 11.2, 51.2, 152.0, 172.5)                                       # the cross, white and blue glass
K.box('white', 3.5, 48.8, 16.5, 51.2, 163.0, 165.4)
K.box('white', 8.8, 43.5, 11.2, 56.5, 163.0, 165.4)
K.box('blueglass', 9.4, 48.6, 10.6, 49.0, 153.5, 171.5)
K.box('blueglass', 4.0, 48.6, 16.0, 49.0, 163.6, 164.8)
K.box('blueglass', 11.2, 44.0, 11.4, 56.0, 163.6, 164.8)
drum('stone', AX, AY, 7.5, 36.0, 100.0)
for zw in (58.0, 72.0, 86.0):
    K.opening('shade', AX, AY - 7.5, zw, 1.3, 7.0, 0.0, -1.0, 'pointed', 0.5)
    K.opening('shade', AX + 7.5, AY, zw, 1.3, 7.0, 1.0, 0.0, 'pointed', 0.5)
spire(AX, AY, 7.5, 100.0, 132.0, 124.0, 'glaze')
K.blob('glass', AX, AY, 131.0, 2.4)                                                        # Mary's star, twelve-pointed
for k in range(12):
    a, e = 2.0 * math.pi * k / 12, (0.6 if k % 2 else -0.6)
    for j in range(1, 4):
        d = 1.6 * j
        K.blob('glass', AX + d * math.cos(a) * math.cos(e), AY + d * math.sin(a) * math.cos(e), 131.0 + d * math.sin(e), 0.9 - 0.22 * j)

# ------------------------------------------------------------------ the Glory façade, unfinished, and the cranes
K.box('concrete', -62.0, 22.0, -50.0, 78.0, 0.0, 26.0)
for y in (26.0, 34.0, 42.0, 58.0, 66.0, 74.0):
    K.opening('shade', -62.0, y, 0.0, 4.0, 18.0, -1.0, 0.0, 'pointed', 1.0)
for ty, th in ((30.0, 48.0), (43.0, 64.0), (57.0, 60.0), (70.0, 44.0)):
    drum('concrete', -56.0, ty, 4.4, 0.0, th)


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


crane(-72.0, 6.0, 115.0, 55.0, math.radians(20.0))
crane(-66.0, 96.0, 95.0, 45.0, math.radians(-30.0))

# ------------------------------------------------------------------ the Eixample round about: blocks of flats round their courtyards
CAM = (0.342, -0.94)
LOTS = []
for i in range(-2, 3):
    for j in range(-2, 2):
        c = (PITCH * i, 50.0 + PITCH * j)
        if c in (BC, PC):
            continue
        outer = [(c[0] + x, c[1] + y) for x, y in ((-HB + CB, -HB), (HB - CB, -HB), (HB, -HB + CB), (HB, HB - CB), (HB - CB, HB), (-HB + CB, HB), (-HB, HB - CB), (-HB, -HB + CB))]
        inner = offset_outline(outer, -18.0)
        for k in range(8):
            (ax, ay), (bx, by) = outer[k], outer[(k + 1) % 8]
            (iax, iay), (ibx, iby) = inner[k], inner[(k + 1) % 8]
            ln = math.hypot(bx - ax, by - ay)
            cuts = [0.0]
            while cuts[-1] < 1.0:
                cuts.append(min(1.0, cuts[-1] + rng.uniform(14.0, 24.0) / ln))
            for t0, t1 in zip(cuts, cuts[1:]):
                poly = [(ax + (bx - ax) * t0, ay + (by - ay) * t0), (ax + (bx - ax) * t1, ay + (by - ay) * t1),
                        (iax + (ibx - iax) * t1, iay + (iby - iay) * t1), (iax + (ibx - iax) * t0, iay + (iby - iay) * t0)]
                if all(PL.r(px, py) < REACH - 5.0 for px, py in poly):
                    LOTS.append((poly, (by - ay) / ln, -(bx - ax) / ln))
for poly, nx, ny in LOTS:
    h = rng.uniform(18.0, 27.0)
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

# ------------------------------------------------------------------ the pond's kerb, the trees in groves, the street trees
POND = [(POND_C[0] + POND_R[0] * math.cos(2.0 * math.pi * k / 40), POND_C[1] + POND_R[1] * math.sin(2.0 * math.pi * k / 40)) for k in range(40)]
K.band('kerb', POND, 0.3, 1.25, 0.8)
TREES = []
for gx, gy, n in GROVES:
    got = 0
    for _ in range(n * 6):
        x, y = gx + rng.uniform(-11.0, 11.0), gy + rng.uniform(-11.0, 11.0)
        if in_pond(x, y) or not in_block(x, y, PC, 7.0) or any(math.hypot(x - tx, y - ty) < 6.0 for tx, ty, _ in TREES):
            continue
        TREES.append((x, y, rng.uniform(10.0, 15.0)))
        got += 1
        if got >= n:
            break
for _ in range(40):                                                                     # along the streets, in twos and threes
    x = rng.uniform(-150.0, 150.0)
    for y in (-9.5, -23.6):
        if rng.random() < 0.45 and PL.r(x, y) < REACH - 8.0 and not any(math.hypot(x - tx, y - ty) < 7.0 for tx, ty, _ in TREES):
            for k in range(rng.randint(2, 3)):
                TREES.append((x + 6.5 * k, y, rng.uniform(9.0, 12.0)))
for half, (name, colour, vary) in enumerate((('sfTreesA', '#5f8a3e', '#6b9646'), ('sfTreesB', '#4e7a36', '#5a863e'))):
    mb = bpy.data.metaballs.new(name)
    mb.resolution = mb.render_resolution = 0.0022
    for x, y, h in TREES[half::2]:
        K.box('roofT', x - 0.3, y - 0.3, x + 0.3, y + 0.3, 1.0, 1.0 + h * 0.5)
        for _ in range(3):
            el = mb.elements.new(type='ELLIPSOID')
            el.co = PL.p(x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2), 1.0 + h * rng.uniform(0.62, 0.78))
            el.radius = 1.6 * h * 0.3 * S
            el.size_z = 0.8
    mb.materials.append(material(name, colour, 0.85, vary=vary, vary_scale=300, bump=0.6, bump_scale=2000, emission=(colour, 0.12)))
    bpy.context.collection.objects.link(bpy.data.objects.new(name, mb))

# ------------------------------------------------------------------ build; crowds
K.build(MATS_K, 'sf')
spots = []
for _ in range(90):
    x, y = rng.uniform(-22.0, 42.0), rng.uniform(-5.0, 2.5)
    spots.append((x, y, 1.0))
for _ in range(60):
    x, y = PC[0] + rng.uniform(-50.0, 50.0), PC[1] + rng.uniform(-50.0, 50.0)
    if not in_pond(x, y) and in_block(x, y, PC, 3.0) and PL.r(x, y) < REACH - 6.0:
        spots.append((x, y, 1.0))
for _ in range(40):
    a = rng.uniform(0.0, 6.283)
    x, y = POND_C[0] + (POND_R[0] + 2.2) * math.cos(a), POND_C[1] + (POND_R[1] + 2.2) * math.sin(a)
    spots.append((x, y, 1.0))
for _ in range(50):
    x, y = rng.uniform(-60.0, 70.0), rng.choice((rng.uniform(-11.0, -8.0), rng.uniform(-25.0, -22.0)))
    spots.append((x, y, 1.0))
K.people(spots, PL.people_scale(1.5), seed=1882)

R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # turned so the apse's side shows
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('sagrada-familia')

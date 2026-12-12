# Hội An in the high-quality look (hq.py), laid out in metres: the old trading port on the Thu Bồn: the
# Japanese Covered Bridge (Chùa Cầu) over the creek, its arched deck under the tiled roof, its posts and
# railings, the little temple on its side under a roof of its own; the rows of ochre-yellow shophouses
# with dark wooden fronts, balconies and shutters under their brown tiled roofs; silk lanterns hung
# from the eaves and strung along the riverside; the creek's stone banks, the river with its wooden
# boats, a few trees.
# Run: blender -b --factory-startup -P hoi-an.py -- hoi-an-1024.png 1024 hoi-an.blend [samples]
import os, sys, random
from mathutils import noise
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1999)
M['haPave'] = material('haPave', '#d7cbb2', 0.8, vary='#c9bca1', vary_scale=30, bump=0.15, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['haPave']
M['haRiver'] = material('haRiver', '#4f8d86', 0.06, vary='#5a9a90', vary_scale=3, coat=0.7, bump=0.06, bump_scale=40)
M['haStone'] = masonry('haStone', '#b9ad96', '#8f846f', scale=60.0, vary='#ab9f88')
M['haWood'] = material('haWood', '#5a3826', 0.7, vary='#4c2f20', vary_scale=40, bump=0.15, bump_scale=200)
M['haTeal'] = material('haTeal', '#3f7f78', 0.6, vary='#367169', vary_scale=30)
M['haLacquer'] = material('haLacquer', '#a8432f', 0.55, vary='#96392a', vary_scale=30)
M['haPink'] = material('haPink', '#e09a7a', 0.8, vary='#d48c6c', vary_scale=20, bump=0.1, bump_scale=200)
M['haRidge'] = material('haRidge', '#d9d2c2', 0.8)
M['haPlaque'] = material('haPlaque', '#3a2a22', 0.5)
M['haBamboo'] = material('haBamboo', '#8a6a3f', 0.85, vary='#7a5c35', vary_scale=30)
M['haBloom'] = material('haBloom', '#d9478f', 0.8, vary='#c43a7f', vary_scale=20, bump=0.4, bump_scale=90)
WALLS = [material(f'haWall{k}', c, 0.85, vary=c, vary_scale=14, bump=0.15, bump_scale=160)
         for k, c in enumerate(('#e3b23c', '#dba734', '#e9c25d', '#d89c2c', '#e6b84a', '#efd9a6'))]
ROOFS = [banded(material(f'haRoof{k}', c, 0.75, vary=v, vary_scale=9, bump=0.15, bump_scale=200), 'X', 48.0, 0.4)
         for k, (c, v) in enumerate((('#7a5d4b', '#5f5a3f'), ('#6e5446', '#57513a'), ('#835f48', '#665c40'), ('#74594c', '#5d553e')))]
LANTERN_COLOURS = ('#d8322a', '#f2c12e', '#ec7a24', '#8e3fa5', '#3b9a4a', '#2f6fc0')
LANTERN = [material(f'haLantern{k}', c, 0.5, sss=0.2) for k, c in enumerate(LANTERN_COLOURS)]
M['haHull'] = material('haHull', '#5a3c2b', 0.6, vary='#4e3324', vary_scale=30)
HULL_BANDS = [material(f'haBand{k}', c, 0.5) for k, c in enumerate(('#2f6fa8', '#3b8a55', '#b8372c'))]

S = 0.037               # metres to the tile's units
CX0, CY0 = 0.0, -8.0
RC = (PLINTH_R - 0.006) / S
L, W = 1.6, 0.3          # the land's and the water's heights
RIVER, CREEK = -27.0, 5.0


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def H(x, y):
    h = W if (y < RIVER or abs(x) < CREEK) else L
    return h * (1.0 - smoothstep(1.30, 1.49, rad(x, y) * S))


land = terrain('town', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['haPave'], M['haRiver']],
               lambda z, nz, x, y: 1 if z / S < 0.9 and ((y / S + CY0) < RIVER + 0.2 or abs(x / S + CX0) < CREEK - 0.2) else 0, rings=170, segs=520)
BEFORE = set(bpy.data.objects)
STONE, WOOD, LACQ, PINK, RIDGE, TEAL = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WALLBM = [bmesh.new() for _ in WALLS]
ROOFBM = [bmesh.new() for _ in ROOFS]
M['haRoofT'] = banded(material('haRoofT', '#7a5d4b', 0.75, vary='#5f5a3f', vary_scale=9, bump=0.15, bump_scale=200), 'Y', 48.0, 0.4)
ROOFT = bmesh.new()
LANTBM = [bmesh.new() for _ in LANTERN]
DARK = []


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def dark(x, y, z, w, h, nrm, shape='rect'):
    q = P(x, y, z)
    DARK.append((q.x, q.y, q.z, w * S, h * S, nrm, shape))


def roof_x(bm, x0, x1, y0, y1, z0, rise):
    """A pitched roof, its ridge along x."""
    ym = (y0 + y1) / 2
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in ((y0, z0), (y1, z0), (ym, z0 + rise))],
              [bm.verts.new(P(x1, y, z)) for y, z in ((y0, z0), (y1, z0), (ym, z0 + rise))])


def roof_y(bm, x0, x1, y0, y1, z0, rise):
    """A pitched roof, its ridge along y."""
    xm = (x0 + x1) / 2
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in ((x1, z0), (x0, z0), (xm, z0 + rise))],
              [bm.verts.new(P(x, y1, z)) for x, z in ((x1, z0), (x0, z0), (xm, z0 + rise))])


def lantern(x, y, ztop, k=None, size=1.0):
    k = rng.randrange(len(LANTERN)) if k is None else k
    bm = LANTBM[k]
    r, h = 0.28 * size, 0.62 * size
    q = P(x, y, ztop - 0.18 * size - h / 2)
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=7, radius=1.0,
                              matrix=Matrix.Translation(q) @ Matrix.Diagonal((r * S, r * S, h / 2 * S, 1.0)))
    box(WOOD, x - 0.03, y - 0.03, x + 0.03, y + 0.03, ztop - 0.2 * size, ztop)
    box(WOOD, x - 0.12 * size, y - 0.12 * size, x + 0.12 * size, y + 0.12 * size, ztop - 0.24 * size - h, ztop - 0.17 * size - h)


# ------------------------------------------------------------------ the river's and the creek's stone banks
for s in (-1, 1):
    for k in range(30):
        xa, xb = s * (CREEK - 0.5 + 3.0 * k), s * (CREEK - 0.5 + 3.0 * (k + 1))
        if rad(xb, RIVER) < RC - 3.0:
            box(STONE, xa, RIVER - 0.5, xb, RIVER + 0.5, -0.3, max(H(xa, RIVER + 0.7), H(xb, RIVER + 0.7)) + 0.15)
    for k in range(40):
        ya, yb = RIVER - 0.5 + 3.0 * k, RIVER - 0.5 + 3.0 * (k + 1)
        if rad(s * CREEK, yb) < RC - 3.0:
            box(STONE, s * (CREEK - 0.5), ya, s * (CREEK + 0.5), yb, -0.3, max(H(s * (CREEK + 0.7), ya), H(s * (CREEK + 0.7), yb)) + 0.15)

# ------------------------------------------------------------------ the Japanese Covered Bridge
BY0, BY1 = -8.2, -1.8                                             # its sides
BX = 9.5                                                          # its half length


def deck(x):
    return L + 0.9 * (1.0 - (x / BX) ** 2)


for s in (-1, 1):                                                 # the abutments on the banks, the pillars in the creek
    box(STONE, s * (CREEK - 0.7), BY0 - 0.4, s * BX, BY1 + 0.4, -0.3, L + 0.1)
    for y in (BY0 + 0.7, BY1 - 0.7):
        cylinder(f'pillar{s}{y}', M['haStone'], 0.35 * S, (deck(2.2) - 0.35) * S, P(s * 2.2, y, 0.0), segs=14)
XS = [-BX + 0.5 * k for k in range(int(2 * BX / 0.5) + 1)]


def band(bm, y0, y1, lo, hi):
    """A strip following the deck's arch, from deck + lo to deck + hi, between y0 and y1."""
    outline = [(x, deck(x) + lo) for x in XS] + [(x, deck(x) + hi) for x in reversed(XS)]
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in outline], [bm.verts.new(P(x, y1, z)) for x, z in outline])


band(WOOD, BY0, BY1, -0.45, 0.0)                                  # the deck
for y0, y1 in ((BY0, BY0 + 0.2), (BY1 - 0.2, BY1)):
    band(PINK, y0, y1, 0.0, 1.0)                                  # the low walls
    band(LACQ, y0 - 0.06, y1 + 0.06, 1.0, 1.16)                   # the rails on them
EAVE = L + 4.0
for k in range(14):                                               # the posts
    x = -BX + 0.3 + (2 * BX - 0.6) * k / 13
    for y in (BY0 + 0.1, BY1 - 0.1):
        box(LACQ, x - 0.13, y - 0.13, x + 0.13, y + 0.13, deck(x), EAVE)
for y in (BY0 + 0.1, BY1 - 0.1):
    box(LACQ, -BX - 0.1, y - 0.18, BX + 0.1, y + 0.18, EAVE - 0.35, EAVE)
for s in (-1, 1):                                                 # the end walls, their doorways and gables
    x0, x1 = sorted((s * (BX - 0.1), s * (BX + 0.15)))
    for ya, yb in ((BY0, -6.2), (-3.8, BY1)):
        box(PINK, x0, ya, x1, yb, L, EAVE)
    box(LACQ, x0 - 0.05, -6.3, x1 + 0.05, -3.7, EAVE - 0.9, EAVE)
    tri = [(BY0 - 0.2, EAVE), (BY1 + 0.2, EAVE), (-5.0, EAVE + 2.2)]
    add_prism(PINK, [PINK.verts.new(P(x0, y, z)) for y, z in tri], [PINK.verts.new(P(x1, y, z)) for y, z in tri])
    dark(s * (BX + 0.15), -5.0, EAVE + 0.3, 1.2, 1.3, (s, 0), 'round')
roof_x(ROOFBM[0], -BX - 0.9, BX + 0.9, BY0 - 0.8, BY1 + 0.8, EAVE, 2.5)
box(RIDGE, -BX - 0.9, -5.2, BX + 0.9, -4.8, EAVE + 2.4, EAVE + 2.75)
for s in (-1, 1):                                                 # its upturned ends
    bar(f'ridgeHorn{s}', M['haRidge'], P(s * (BX + 0.8), -5.0, EAVE + 2.6), P(s * (BX + 1.6), -5.0, EAVE + 3.4), 0.3 * S)
    for y in (BY0 - 0.8, BY1 + 0.8):
        bar(f'eaveHorn{s}{y}', M['haRidge'], P(s * (BX + 0.8), y, EAVE + 0.05), P(s * (BX + 1.3), y + (0.3 if y < -5 else -0.3), EAVE + 0.6), 0.22 * S)
# the little temple on its side, on posts over the water
TY0, TY1 = -12.6, BY0
for x in (-2.4, 2.4):
    for y in (TY0 + 0.2, TY1 - 0.6):
        box(LACQ, x - 0.15, y - 0.15, x + 0.15, y + 0.15, W - 0.2, deck(0.0) - 0.3)
box(WOOD, -2.7, TY0 - 0.1, 2.7, TY1, deck(0.0) - 0.4, deck(0.0) - 0.05)
box(PINK, -2.5, TY0, 2.5, TY1, deck(0.0) - 0.05, L + 3.8)
for x in (-2.55, 2.55):
    box(LACQ, x - 0.15, TY0 - 0.15, x + 0.15, TY0 + 0.15, deck(0.0) - 0.05, L + 3.8)
box(LACQ, -2.65, TY0 - 0.25, 2.65, TY0 + 0.05, L + 3.4, L + 3.8)
dark(0.0, TY0, deck(0.0), 1.5, 2.1, (0, -1))
box(M_PLAQUE := bmesh.new(), -0.9, TY0 - 0.12, 0.9, TY0, L + 2.75, L + 3.3)
finish('plaque', M_PLAQUE, M['haPlaque'], smooth_sides=False)
box(GOLDBM := bmesh.new(), -0.7, TY0 - 0.16, 0.7, TY0 - 0.1, L + 2.85, L + 3.2)
finish('plaqueWords', GOLDBM, M['gold'], smooth_sides=False)
roof_y(ROOFT, -3.2, 3.2, TY0 - 0.9, -4.6, L + 3.8, 2.0)
box(RIDGE, -0.2, TY0 - 0.9, 0.2, -4.6, L + 5.7, L + 6.05)
bar('templeHorn', M['haRidge'], P(0.0, TY0 - 0.8, L + 5.9), P(0.0, TY0 - 1.6, L + 6.6), 0.28 * S)
for x in (-6.0, -3.6, 3.6, 6.0):
    lantern(x, BY0 - 0.5, EAVE - 0.1, k=0)

# ------------------------------------------------------------------ the shophouses
HOUSES = []


def shophouse(x0, x1, yf, depth, face, k):
    """A shophouse: its front at yf facing `face` (-1 south, 1 north), two storeys (some one), a pent roof
    over the shop, the main roof's ridge along the street, a balcony or shutters above, lanterns."""
    yb = yf - face * depth
    ya, yz = min(yf, yb), max(yf, yb)
    two = rng.random() < 0.8
    top = L + (6.2 if two else 3.9) + rng.choice((0.0, 0.2, 0.4, 0.6))
    wall = rng.randrange(len(WALLS)) if rng.random() < 0.9 else 5
    box(WALLBM[wall], x0, ya, x1, yz, L - 0.3, top)
    ROOF = ROOFBM[k % len(ROOFBM)]
    rise = 2.1 + 0.11 * (k % 7) + rng.uniform(0.0, 0.05)
    roof_x(ROOF, x0 - 0.04, x1 + 0.04, ya - 0.7, yz + 0.7, top, rise)
    box(RIDGE, x0 - 0.04, (ya + yz) / 2 - 0.18, x1 + 0.04, (ya + yz) / 2 + 0.18, top + rise - 0.12, top + rise + 0.18)
    w = x1 - x0
    # the shop front: open with goods in the shade, or wooden doors
    if rng.random() < 0.6:
        dark((x0 + x1) / 2, yf, L, w - 1.2, 2.6, (0, face))
    else:
        box(WOOD, x0 + 0.5, yf + face * 0.08, x1 - 0.5, yf, L, L + 2.7)
        for j in range(1, int(w / 0.9)):
            xx = x0 + 0.5 + (w - 1.0) * j / int(w / 0.9)
            box(LACQ if rng.random() < 0.1 else WOOD, xx - 0.04, yf + face * 0.12, xx + 0.04, yf, L, L + 2.7)
    # the pent roof over the shop
    pent = [(yf, L + 3.95), (yf + face * 1.3, L + 3.2), (yf + face * 1.3, L + 3.32), (yf, L + 4.1)]
    add_prism(ROOF, [ROOF.verts.new(P(x0, y, z)) for y, z in pent], [ROOF.verts.new(P(x1, y, z)) for y, z in pent])
    for xx in (x0 + 0.25, x1 - 0.25):
        box(WOOD, xx - 0.08, yf + face * 1.2 - 0.08, xx + 0.08, yf + face * 1.2 + 0.08, L, L + 3.25)
    if two:
        if rng.random() < 0.5:                                    # a wooden balcony across the front
            box(WOOD, x0 + 0.1, yf + face * 0.9, x1 - 0.1, yf, L + 4.15, L + 4.3)
            box(WOOD, x0 + 0.1, yf + face * 0.95, x1 - 0.1, yf + face * 0.85, L + 5.0, L + 5.1)
            n = int(w / 0.3)
            for j in range(n):
                xx = x0 + 0.2 + (w - 0.4) * j / max(1, n - 1)
                box(WOOD, xx - 0.03, yf + face * 0.93, xx + 0.03, yf + face * 0.87, L + 4.3, L + 5.0)
            dark((x0 + x1) / 2, yf, L + 4.3, w - 1.4, 1.9, (0, face))
        else:                                                     # windows with their shutters
            shut = TEAL if rng.random() < 0.5 else WOOD
            for xx in ((x0 + x1) / 2,) if w < 5.0 else (x0 + w * 0.3, x0 + w * 0.7):
                dark(xx, yf, L + 4.5, 0.9, 1.3, (0, face))
                for side in (-1, 1):
                    box(shut, xx + side * 0.47, yf + face * 0.08, xx + side * 0.95, yf, L + 4.45, L + 5.85)
    for xx in (x0 + 0.8, x1 - 0.8):
        lantern(xx, yf + face * 1.05, L + 3.2)
    HOUSES.append((x0, ya, x1, yz))


def row(xa, xb, yf, face, depth=(10.0, 12.5)):
    x = xa
    k = len(HOUSES)
    while x < xb - 3.5:
        w = min(rng.uniform(4.2, 6.2), xb - x)
        d = rng.uniform(*depth)
        if max(rad(x, yf - face * d), rad(x + w, yf - face * d), rad(x, yf), rad(x + w, yf)) < RC - 6.0:
            shophouse(x, x + w, yf + rng.uniform(-0.25, 0.25), d, face, k)
        k += 1
        x += w


for s in (-1, 1):
    row(*sorted((s * 15.0, s * 40.0)), -22.0, -1, depth=(8.0, 9.0))
    row(*sorted((s * 6.0, s * 40.0)), -0.5, -1, depth=(8.0, 9.0))
    row(*sorted((s * 6.0, s * 40.0)), 10.5, -1, depth=(7.0, 8.0))

# ------------------------------------------------------------------ the riverside: lantern strings between posts, trees
POSTS = [s * x for s in (-1, 1) for x in (7.0, 12.5, 18.0, 23.5, 29.0)]
for x in POSTS:
    if rad(x, -25.6) < RC - 6.0:
        box(WOOD, x - 0.1, -25.7, x + 0.1, -25.5, L, L + 4.6)
for s in (-1, 1):
    xs = sorted(x for x in POSTS if s * x > 0 and rad(x, -25.6) < RC - 6.0)
    for xa, xb in zip(xs, xs[1:]):
        n = 5
        for j in range(n + 1):
            t = j / n
            sag = 0.7 * math.sin(math.pi * t)
            if 0 < j < n:
                lantern(xa + (xb - xa) * t, -25.6, L + 4.4 - sag, size=0.8)
        for j in range(8):
            t0, t1 = j / 8, (j + 1) / 8
            bar('wire', M['haPlaque'], P(xa + (xb - xa) * t0, -25.6, L + 4.5 - 0.7 * math.sin(math.pi * t0)),
                P(xa + (xb - xa) * t1, -25.6, L + 4.5 - 0.7 * math.sin(math.pi * t1)), 0.03 * S)
LEAF, DARKLEAF, BLOOM, TRUNKS = [], [], [], bmesh.new()
for x, y, h in ((-13.0, -24.4, 6.0), (13.5, -24.0, 5.5)):
    if rad(x, y) > RC - 5.0:
        continue
    q0, q1 = P(x, y, L - 0.2), P(x, y, L + h * 0.6)
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=7, radius1=0.3 * S, radius2=0.22 * S, depth=q1.z - q0.z, matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    for j in range(5):
        q = P(x + rng.uniform(-1.3, 1.3), y + rng.uniform(-1.3, 1.3), L + h * rng.uniform(0.72, 1.0))
        LEAF.append((q.to_tuple(), rng.uniform(1.2, 1.8) * S, 0.85))
SPOTS = []
for _ in range(3000):                                              # trees round the edge of the town
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if not (25.0 < rad(x, y) < RC - 3.5) or y < -21.0 or abs(x) < CREEK + 1.5:
        continue
    if any(x0 - 1.8 < x < x1 + 1.8 and ya - 1.8 < y < yz + 1.8 for x0, ya, x1, yz in HOUSES):
        continue
    if any(math.hypot(x - a, y - b) < 4.2 for a, b in SPOTS):
        continue
    SPOTS.append((x, y))
    h = rng.uniform(5.0, 7.5)
    g = H(x, y)
    q0, q1 = P(x, y, g - 0.2), P(x, y, g + h * 0.6)
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=7, radius1=0.3 * S, radius2=0.22 * S, depth=q1.z - q0.z, matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    for j in range(5):
        q = P(x + rng.uniform(-1.3, 1.3), y + rng.uniform(-1.3, 1.3), g + h * rng.uniform(0.72, 1.0))
        (LEAF if j % 2 else DARKLEAF).append((q.to_tuple(), rng.uniform(1.2, 1.8) * S, 0.85))
    if len(SPOTS) >= 34:
        break
for x0, ya, x1, yz in rng.sample(HOUSES, 9):                       # bougainvillea over some walls
    yy = ya if ya < -10 else ya
    for j in range(5):
        q = P(rng.uniform(x0 + 0.5, x1 - 0.5), yy - 0.3, L + rng.uniform(3.4, 5.8))
        BLOOM.append((q.to_tuple(), rng.uniform(0.45, 0.8) * S, 0.8))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
blob_cloud('leavesDark', M['leafDark'], DARKLEAF, subdivisions=2)
blob_cloud('blooms', M['haBloom'], BLOOM, subdivisions=2)
finish('trunks', TRUNKS, M['trunk'], smooth_sides=False)

# ------------------------------------------------------------------ boats on the river and in the creek
def boat(k, x, y, ang, canopy, lanterns=0):
    m = Matrix.Translation(P(x, y, W - 0.35)) @ Matrix.Rotation(ang, 4, 'Z')
    lathe(f'boat{k}', M['haHull'], [(0.0, 0.0), (0.5 * S, 0.06 * S), (0.75 * S, 0.4 * S), (0.82 * S, 0.8 * S)], (0, 0, 0), segs=24, matrix=m, sx=4.2, sy=1.0, smooth=True)
    lathe(f'boatBand{k}', HULL_BANDS[k % len(HULL_BANDS)], [(0.83 * S, 0.62 * S), (0.84 * S, 0.8 * S)], (0, 0, 0), segs=24, matrix=m, sx=4.2, sy=1.0)
    lathe(f'boatDeck{k}', M['haWood'], [(0.76 * S, 0.0), (0.0, 0.0)], (0, 0, 0.81 * S), segs=24, matrix=m, sx=4.2, sy=0.95)
    if canopy:
        bm = bmesh.new()
        pts = [(math.cos(a) * 0.8, 0.82 + math.sin(a) * 0.75) for a in [math.pi * j / 8 for j in range(9)]]
        add_prism(bm, [bm.verts.new((-1.1 * S, u * S, v * S)) for u, v in pts], [bm.verts.new((1.1 * S, u * S, v * S)) for u, v in pts])
        bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
        finish(f'canopy{k}', bm, M['haBamboo'], smooth_sides=False)
    for j in range(lanterns):
        u = -2.4 + 4.8 * j / max(1, lanterns - 1)
        q = m @ Vector((u * S, 0.0, 1.9 * S))
        lantern((q.x / S) + CX0, (q.y / S) + CY0, (q.z - G) / S, size=0.8)
        box(WOOD, (q.x / S) + CX0 - 0.04, (q.y / S) + CY0 - 0.04, (q.x / S) + CX0 + 0.04, (q.y / S) + CY0 + 0.04, W + 0.4, (q.z - G) / S)


boat(0, -16.0, -33.0, math.radians(8.0), True)
boat(1, 9.0, -36.5, math.radians(-6.0), False, lanterns=4)
boat(2, 24.0, -31.5, math.radians(14.0), True)
boat(3, -2.0, -18.0, math.radians(92.0), False, lanterns=3)


def stall(x, y):
    """A lantern seller's stall: a wooden frame hung thick with lanterns."""
    for dx in (-1.1, 1.1):
        for dy in (-0.7, 0.7):
            box(WOOD, x + dx - 0.06, y + dy - 0.06, x + dx + 0.06, y + dy + 0.06, L, L + 2.6)
    box(WOOD, x - 1.25, y - 0.8, x + 1.25, y + 0.8, L + 2.6, L + 2.72)
    for j in range(7):
        for dy in (-0.45, 0.45):
            lantern(x - 0.9 + 1.8 * j / 6, y + dy, L + 2.6, size=0.75)


stall(-10.5, -15.0)
stall(11.0, -16.5)

# ------------------------------------------------------------------ people on the bridge, the riverside, the squares
SC = 1.75 * S / 0.075 * 1.5
WHERE = [(rng.uniform(-6.5, 6.5), rng.uniform(-6.5, -3.5), None) for _ in range(4)]
WHERE += [(rng.uniform(-29.0, 29.0), rng.uniform(-26.5, -22.6), L) for _ in range(14)]
WHERE += [(s * rng.uniform(6.5, 14.0), rng.uniform(-21.0, -9.0), L) for s in (-1, 1) for _ in range(4)]
WHERE += [(s * rng.uniform(10.5, 26.0), rng.uniform(-12.0, -1.6), L) for s in (-1, 1) for _ in range(3)]
for k, (x, y, z) in enumerate(WHERE):
    if abs(x) < CREEK + 0.6 and z is not None:
        continue
    zz = deck(x) if z is None else z
    q = P(x, y, zz)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

for k, bm in enumerate(WALLBM):
    finish(f'walls{k}', bm, WALLS[k], smooth_sides=False)
for k, bm in enumerate(ROOFBM):
    finish(f'roofs{k}', bm, ROOFS[k], smooth_sides=False)
for k, bm in enumerate(LANTBM):
    finish(f'lanterns{k}', bm, LANTERN[k], smooth_all=True)
finish('templeRoof', ROOFT, M['haRoofT'], smooth_sides=False)
finish('stone', STONE, M['haStone'], smooth_sides=False)
finish('wood', WOOD, M['haWood'], smooth_sides=False)
finish('lacquer', LACQ, M['haLacquer'], smooth_sides=False)
finish('pink', PINK, M['haPink'], smooth_sides=False)
finish('ridges', RIDGE, M['haRidge'], smooth_sides=False)
finish('shutters', TEAL, M['haTeal'], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=0.3 * S)

R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('hoi-an')

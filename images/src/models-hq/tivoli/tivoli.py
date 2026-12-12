# Tivoli Gardens in Copenhagen in the high-quality look (hq.py), laid out in metres (its pieces drawn closer
# together): the Moorish Nimb palace at the back, white with horseshoe-arched windows, red bands, crenellated
# parapets, two slender towers and the great gilt onion dome over its middle, every cornice strung with
# light bulbs; in front the lake, and on its shore the Chinese Pagoda of four red tiers under curved
# grey-green roofs; the carousel with its striped canopy and painted horses; the tall swing-ride tower with
# its seats flying out; gravel walks, lawns and flower beds, old trees, strings of coloured lights, people.
# Run: blender -b --factory-startup -P tivoli.py -- tivoli-1024.png 1024 tivoli.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1843)
S = 0.04                # metres to the tile's units
RC = 1.48 / S

M['tvWhite'] = cavity(material('tvWhite', '#f5f0e4', 0.75, vary='#ebe5d6', vary_scale=20, bump=0.08, bump_scale=300), 0.02, 0.48)
M['tvRed'] = material('tvRed', '#b8382e', 0.6, vary='#a3312a', vary_scale=20)
M['tvGold'] = material('tvGold', '#d9a93c', 0.25, vary='#c8962f', vary_scale=20, metallic=1.0)
M['tvLacquer'] = material('tvLacquer', '#b32f28', 0.4, vary='#9e2a24', vary_scale=20, coat=0.3)
M['cnTile'] = banded(material('tvTile', '#5d7466', 0.45, vary='#536a5c', vary_scale=10, coat=0.25), 'Z', 140.0, strength=0.45)
M['tvGravel'] = material('tvGravel', '#dccdae', 0.9, vary='#cfbe9c', vary_scale=60, bump=0.3, bump_scale=600)
M['tvLawn'] = material('tvLawn', '#5fa83c', 0.85, vary='#559a37', vary_scale=8, bump=0.15, bump_scale=400)
M['tvRim'] = material('tvRim', '#bdb8ad', 0.8, vary='#aea99e', vary_scale=30, bump=0.2, bump_scale=300)
M['tvBulb'] = material('tvBulb', '#ffe39a', 0.4, emission=('#ffd56a', 3.0))
M['tvWire'] = material('tvWire', '#2a2a2c', 0.6)
M['tvBlue'] = material('tvBlue', '#2f5f9e', 0.5)
M['tvYellow'] = material('tvYellow', '#e8b934', 0.5)
for name, c in (('tvF1', '#e0405a'), ('tvF2', '#f2c03a'), ('tvF3', '#e8732e'), ('tvF4', '#b04fb8'), ('tvF5', '#f4f1ec')):
    M[name] = material(name, c, 0.7, vary=c, vary_scale=20, bump=0.3, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['tvGravel']


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


BEFORE = set(bpy.data.objects)
WHITE, RED, GOLD, BULBS = (bmesh.new() for _ in range(4))
DARK = []


def box3(bm, x0, y0, x1, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def onion(name, x, y, z, r, mat='tvGold'):
    prof = [(r * 0.75, 0.0), (r * 1.05, r * 0.35), (r * 1.18, r * 0.75), (r * 1.05, r * 1.2), (r * 0.7, r * 1.65), (r * 0.3, r * 2.05), (r * 0.12, r * 2.35), (0.0, r * 2.55)]
    lathe(name, M[mat], [(a * S, b * S) for a, b in prof], P(x, y, z), segs=32, smooth=True)
    cylinder(name + 'Spike', M[mat], 0.08 * S, 1.2 * S, P(x, y, z + r * 2.5), segs=8)


def bulbs_line(a, b, step=0.9):
    n = max(1, int((b - a).length / step))
    for k in range(n + 1):
        c = a + (b - a) * k / n
        bmesh.ops.create_icosphere(BULBS, subdivisions=1, radius=0.17 * S, matrix=Matrix.Translation(c))


def crenel(x0, y0, x1, y1, z, step=1.2):
    """Moorish stepped merlons along a parapet's edge."""
    d = Vector((x1 - x0, y1 - y0))
    n = max(1, int(d.length / step))
    u = d.normalized()
    for k in range(n):
        c = Vector((x0, y0)) + u * (d.length * (k + 0.5) / n)
        box3(WHITE, c.x - 0.3, c.y - 0.3, c.x + 0.3, c.y + 0.3, z, z + 0.9)
        box3(WHITE, c.x - 0.18, c.y - 0.18, c.x + 0.18, c.y + 0.18, z + 0.9, z + 1.3)


def win(x, y, z, w, h, n=(0.0, -1.0)):
    q = P(x, y, z)
    DARK.append((q.x, q.y, q.z, w * S, h * S, n, 'round'))


# ------------------------------------------------------------------ the Nimb palace
NX0, NX1, NY0, NY1 = -15.0, 11.0, 9.0, 17.0
ZN = 12.0
box3(WHITE, NX0, NY0, NX1, NY1, -0.2, ZN)
for z in (0.6, 4.4, 8.4, ZN - 0.4):                                   # the red bands
    box3(RED, NX0 - 0.05, NY0 - 0.05, NX1 + 0.05, NY1 + 0.05, z, z + 0.35)
box3(WHITE, NX0 - 0.3, NY0 - 0.3, NX1 + 0.3, NY1 + 0.3, ZN, ZN + 0.4)
crenel(NX0 - 0.1, NY0 - 0.1, NX1 + 0.1, NY0 - 0.1, ZN + 0.4)
crenel(NX0 - 0.1, NY0 - 0.1, NX0 - 0.1, NY1 + 0.1, ZN + 0.4)
bulbs_line(P(NX0 - 0.35, NY0 - 0.35, ZN + 0.2), P(NX1 + 0.35, NY0 - 0.35, ZN + 0.2))
bulbs_line(P(NX0 - 0.35, NY0 - 0.35, ZN + 0.2), P(NX0 - 0.35, NY1 + 0.35, ZN + 0.2))
for x in [NX0 + 2.0 + 2.2 * k for k in range(12)]:
    if -6.5 < x < 2.5:
        continue
    for z, h in ((1.3, 2.6), (5.1, 2.8), (9.0, 2.2)):
        win(x, NY0 - 0.01, z, 1.2, h)
for y in [NY0 + 1.8 + 2.2 * k for k in range(3)]:
    for z, h in ((1.3, 2.6), (5.1, 2.8), (9.0, 2.2)):
        win(NX0 - 0.01, y, z, 1.2, h, (-1.0, 0.0))
# the middle pavilion, its great arch, the drum and the gilt onion dome
PX0, PX1, PY0 = -6.0, 2.0, 6.5
box3(WHITE, PX0, PY0, PX1, NY0 + 0.5, -0.2, ZN + 2.4)
box3(WHITE, PX0 - 0.3, PY0 - 0.3, PX1 + 0.3, NY0 + 0.5, ZN + 2.4, ZN + 2.8)
crenel(PX0 - 0.1, PY0 - 0.1, PX1 + 0.1, PY0 - 0.1, ZN + 2.8, step=1.0)
for z in (0.6, 4.4, 8.4):
    box3(RED, PX0 - 0.05, PY0 - 0.05, PX1 + 0.05, NY0 + 0.4, z, z + 0.35)
win(-2.0, PY0 - 0.01, 0.0, 3.4, 5.6)
win(-4.3, PY0 - 0.01, 6.0, 1.1, 2.4)
win(-2.0, PY0 - 0.01, 6.0, 1.6, 3.2)
win(0.3, PY0 - 0.01, 6.0, 1.1, 2.4)
for z in (ZN + 2.6,):
    bulbs_line(P(PX0 - 0.35, PY0 - 0.35, z), P(PX1 + 0.35, PY0 - 0.35, z))
for x in (PX0 - 0.35, PX1 + 0.35):
    bulbs_line(P(x, PY0 - 0.35, 0.6), P(x, PY0 - 0.35, ZN + 2.6))
cylinder('drum', M['tvWhite'], 3.0 * S, 3.0 * S, P(-2.0, 12.0, ZN + 0.4), segs=32)
for k in range(10):
    a = 2 * math.pi * (k + 0.5) / 10
    win(-2.0 + 3.0 * math.cos(a), 12.0 + 3.0 * math.sin(a), ZN + 1.0, 0.8, 1.8, (math.cos(a), math.sin(a)))
annulus('drumBand', M['tvRed'], 3.05 * S, 2.6 * S, P(0, 0, ZN + 3.0).z, P(0, 0, ZN + 3.4).z, segs=32, center=(-2.0 * S, 12.0 * S))
onion('greatDome', -2.0, 12.0, ZN + 3.4, 3.3)
for k in range(24):
    a = 2 * math.pi * k / 24
    bmesh.ops.create_icosphere(BULBS, subdivisions=1, radius=0.17 * S, matrix=Matrix.Translation(P(-2.0 + 3.15 * math.cos(a), 12.0 + 3.15 * math.sin(a), ZN + 3.5)))
# the two towers at the ends, with little onion domes
for tx in (NX0 + 2.0, NX1 - 2.0):
    box3(WHITE, tx - 2.0, NY0 - 1.0, tx + 2.0, NY0 + 3.0, -0.2, ZN + 4.5)
    for z in (0.6, 4.4, 8.4, ZN + 1.0):
        box3(RED, tx - 2.05, NY0 - 1.05, tx + 2.05, NY0 + 3.05, z, z + 0.35)
    box3(WHITE, tx - 2.3, NY0 - 1.3, tx + 2.3, NY0 + 3.3, ZN + 4.5, ZN + 4.9)
    for z, h in ((1.3, 2.6), (5.1, 2.8), (9.0, 2.2), (ZN + 1.8, 1.8)):
        win(tx, NY0 - 1.01, z, 1.2, h)
        win(tx - 2.01, NY0 + 1.0, z, 1.2, h, (-1.0, 0.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            onion(f'pinnacle{tx}{sx}{sy}', tx + sx * 1.8, NY0 + 1.0 + sy * 1.8, ZN + 4.9, 0.4)
    cylinder(f'towerDrum{tx}', M['tvWhite'], 1.3 * S, 1.6 * S, P(tx, NY0 + 1.0, ZN + 4.9), segs=20)
    onion(f'towerDome{tx}', tx, NY0 + 1.0, ZN + 6.5, 1.45)
    bulbs_line(P(tx - 2.35, NY0 - 1.35, 0.6), P(tx - 2.35, NY0 - 1.35, ZN + 4.7))
    bulbs_line(P(tx + 2.35, NY0 - 1.35, 0.6), P(tx + 2.35, NY0 - 1.35, ZN + 4.7))
    bulbs_line(P(tx - 2.35, NY0 - 1.35, ZN + 4.7), P(tx + 2.35, NY0 - 1.35, ZN + 4.7))
slab('terrace', M['tvRim'], [(x * S, y * S) for x, y in ((NX0 - 1.5, 4.5), (NX1 + 1.5, 4.5), (NX1 + 1.5, NY0), (NX0 - 1.5, NY0))], G - 0.003, G + 0.003)

# ------------------------------------------------------------------ the lake and the Pagoda
LAKE = [(4.0 + 15.0 * math.cos(t) * (1.0 + 0.08 * math.sin(3 * t)), -15.0 + 8.0 * math.sin(t) * (1.0 + 0.1 * math.cos(2 * t))) for t in [2 * math.pi * k / 64 for k in range(64)]]
RIM = [(4.0 + (x - 4.0) * 1.07, -15.0 + (y + 15.0) * 1.13) for x, y in LAKE]
slab('lakeRim', M['tvRim'], [(x * S, y * S) for x, y in RIM], G - 0.004, G + 0.004)
slab('lake', M['water'], [(x * S, y * S) for x, y in LAKE], G - 0.004, G + 0.0045)
QX, QY = 18.0, -7.5
box3(WHITE, QX - 6.0, QY - 6.0, QX + 6.0, QY + 6.0, -0.2, 0.9)
for i in range(4):
    b = 4.0 - 0.65 * i
    z0 = 0.9 + 3.7 * i
    box3(RED, QX - b, QY - b, QX + b, QY + b, z0, z0 + 2.9)
    for (nx, ny) in ((0.0, -1.0), (-1.0, 0.0)):
        for u in (-b * 0.5, 0.0, b * 0.5):
            win(QX + (u if nx == 0.0 else nx * b), QY + (ny * b if nx == 0.0 else u), z0 + 0.5, 0.8, 1.8, (nx, ny))
    box3(GOLD, QX - b - 0.1, QY - b - 0.1, QX + b + 0.1, QY + b + 0.1, z0 + 2.6, z0 + 2.9)
    roof_name = f'pagodaRoof{i}'
    w = 2 * b + 3.4
    NU, NT = 12, 10
    bm = bmesh.new()
    rings = []
    for it in range(NT + 1):
        t = it / NT
        hw = w / 2 * (1 - t) + 0.4 * t
        z = z0 + 2.9 + 1.6 * t ** 1.55 + 0.9 * (1 - t) ** 3
        ring = []
        for e in range(4):
            for j in range(NU):
                u = -1 + 2 * j / NU
                kick = 0.9 * (1 - t) ** 3 * (abs(u) ** 3 - 1.0)
                pts = {0: (u * hw, -hw), 1: (hw, u * hw), 2: (-u * hw, hw), 3: (-hw, -u * hw)}[e]
                ring.append(bm.verts.new(P(QX + pts[0], QY + pts[1], z + kick)))
        rings.append(ring)
    n = len(rings[0])
    for a, c in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], c[(k + 1) % n], c[k]))
    bm.faces.new(list(reversed(rings[0])))
    finish(roof_name, bm, M['cnTile'], smooth_all=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bmesh.ops.create_icosphere(BULBS, subdivisions=1, radius=0.22 * S, matrix=Matrix.Translation(P(QX + sx * w / 2, QY + sy * w / 2, z0 + 3.85)))
ZT = 0.9 + 3.7 * 4
lathe('pagodaSpire', M['tvGold'], [(r * S, z * S) for r, z in ((0.5, 0.0), (0.35, 1.0), (0.6, 1.4), (0.25, 2.0), (0.45, 2.4), (0.1, 3.6), (0.0, 4.2))], P(QX, QY, ZT - 0.2), segs=16, smooth=True)

# ------------------------------------------------------------------ the carousel
CX, CY = -17.0, -9.0
cylinder('carouselBase', M['tvRim'], 7.0 * S, 0.7 * S, P(CX, CY, -0.1), segs=48)
cylinder('carouselFloor', M['wood'], 6.6 * S, 0.15 * S, P(CX, CY, 0.6), segs=48)
cylinder('carouselCore', M['tvWhite'], 1.6 * S, 4.6 * S, P(CX, CY, 0.75), segs=24)
cv = bmesh.new()
NS = 24
apex = cv.verts.new(P(CX, CY, 8.0))
rim = [cv.verts.new(P(CX + 7.4 * math.cos(2 * math.pi * k / NS), CY + 7.4 * math.sin(2 * math.pi * k / NS), 5.4)) for k in range(NS)]
low = [cv.verts.new(P(CX + 7.4 * math.cos(2 * math.pi * k / NS), CY + 7.4 * math.sin(2 * math.pi * k / NS), 4.6)) for k in range(NS)]
for k in range(NS):
    j = (k + 1) % NS
    f = cv.faces.new((apex, rim[k], rim[j]))
    f.material_index = k % 2
    f2 = cv.faces.new((rim[k], low[k], low[j], rim[j]))
    f2.material_index = (k + 1) % 2
multi('carouselCanopy', cv, [M['tvRed'], M['tvWhite']])
onion('carouselTop', CX, CY, 8.0, 0.45)
for k in range(NS):
    a = 2 * math.pi * k / NS
    bmesh.ops.create_icosphere(BULBS, subdivisions=1, radius=0.17 * S, matrix=Matrix.Translation(P(CX + 7.45 * math.cos(a), CY + 7.45 * math.sin(a), 4.6)))
HORSE = bmesh.new()
for ring_r, n, ph in ((5.4, 12, 0.0), (3.6, 8, 0.3)):
    for k in range(n):
        a = ph + 2 * math.pi * k / n
        x, y = CX + ring_r * math.cos(a), CY + ring_r * math.sin(a)
        z = 1.4 + 0.5 * math.sin(3 * a)
        cylinder(f'pole{ring_r}{k}', M['tvGold'], 0.07 * S, 3.85 * S, P(x, y, 0.75), segs=6)
        m = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Diagonal((0.85 * S, 0.3 * S, 0.42 * S, 1))
        bmesh.ops.create_icosphere(HORSE, subdivisions=2, radius=1.0, matrix=m)
        hd = Matrix.Translation(P(x + 0.75 * math.cos(a + math.pi / 2), y + 0.75 * math.sin(a + math.pi / 2), z + 0.55)) @ Matrix.Diagonal((0.28 * S, 0.22 * S, 0.4 * S, 1))
        bmesh.ops.create_icosphere(HORSE, subdivisions=1, radius=1.0, matrix=hd)
finish('horses', HORSE, M['white'], smooth_all=True)

# ------------------------------------------------------------------ the swing-ride tower
TX, TY = 22.0, 13.0
cylinder('towerFoot', M['tvRim'], 3.0 * S, 1.0 * S, P(TX, TY, -0.1), segs=32)
cylinder('mast', M['tvBlue'], 0.8 * S, 30.0 * S, P(TX, TY, 0.9), segs=20, r2=0.55 * S)
cylinder('crown', M['tvYellow'], 4.6 * S, 0.9 * S, P(TX, TY, 24.0), segs=40)
lathe('crownRoof', M['tvRed'], [(4.8 * S, 0.0), (2.0 * S, 1.4 * S), (0.6 * S, 1.8 * S)], P(TX, TY, 24.9), segs=40, smooth=True)
onion('mastTop', TX, TY, 31.0, 0.6)
for k in range(16):
    a = 2 * math.pi * k / 16
    top = P(TX + 4.4 * math.cos(a), TY + 4.4 * math.sin(a), 24.0)
    seat = P(TX + 9.0 * math.cos(a), TY + 9.0 * math.sin(a), 17.6)
    bar(f'chain{k}', M['tvWire'], top, seat, 0.06 * S)
    box(f'seat{k}', M['tvRed'] if k % 2 else M['tvYellow'], seat - Vector((0, 0, 0.3 * S)), (0.7 * S, 0.7 * S, 0.35 * S), rot_z=a, bevel=0.002)

# ------------------------------------------------------------------ walks, lawns, flower beds, trees, light strings, people
LAWNS = [((-30.0, 0.0), (-21.0, 9.0)), ((-12.0, -4.0), (-4.0, 3.5)), ((24.0, -2.0), (33.0, 5.0)), ((-28.0, -22.0), (-19.0, -16.0)), ((-10.0, -31.0), (14.0, -26.5)), ((24.0, -22.0), (31.0, -14.0)), ((-30.0, 12.0), (-18.0, 24.0)), ((14.0, 19.0), (26.0, 30.0))]
for k, ((x0, y0), (x1, y1)) in enumerate(LAWNS):
    slab(f'lawn{k}', M['tvLawn'], [(x * S, y * S) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], G - 0.003, G + 0.0025, margin=0.06)
FLOWERS = {name: [] for name in ('tvF1', 'tvF2', 'tvF3', 'tvF4', 'tvF5')}
for (x0, y0), (x1, y1) in LAWNS[:6]:
    for _ in range(90):
        x, y = rng.uniform(x0 + 0.6, x1 - 0.6), rng.uniform(y0 + 0.6, y1 - 0.6)
        if math.hypot(x, y) > RC - 2.0:
            continue
        FLOWERS[rng.choice(list(FLOWERS))].append((P(x, y, 0.2).to_tuple(), 0.42 * S, 0.7))
for x in [NX0 + 1.0 + 1.0 * k for k in range(25)]:
    if PX0 - 0.5 < x < PX1 + 0.5:
        continue
    FLOWERS[rng.choice(list(FLOWERS))].append((P(x, NY0 - 1.8, 0.25).to_tuple(), 0.55 * S, 0.7))
for name, blobs in FLOWERS.items():
    if blobs:
        blob_cloud(name + 'Bed', M[name], blobs, subdivisions=1)
CROWNS = []
TREES = [(-27.0, 4.0), (-24.0, 17.0), (-29.5, -6.0), (29.0, 1.0), (19.0, 25.0), (-8.0, 22.0), (3.0, 24.0), (-19.0, 26.0)]
for k, (x, y) in enumerate(TREES):
    if math.hypot(x, y) > RC - 4.0:
        continue
    h = rng.uniform(8.0, 10.5)
    cylinder(f'trunk{k}', M['trunk'], 0.35 * S, h * 0.65 * S, P(x, y, 0.0), segs=8, r2=0.24 * S)
    for j in range(12):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.0, 2.6)
        CROWNS.append((P(x + d * math.cos(a), y + d * math.sin(a), h * 0.7 + rng.uniform(0.4, 3.0)).to_tuple(), rng.uniform(1.7, 2.4) * S, 0.85))
blob_cloud('trees', M['leaf'], CROWNS)
POSTS = [(-20.0, 2.0), (-10.0, 5.0), (0.0, 3.0), (11.0, 4.0), (23.0, -1.0), (-24.0, -18.0), (-12.0, -21.0)]
for k, (x, y) in enumerate(POSTS):
    cylinder(f'lampPost{k}', M['tvWire'], 0.12 * S, 4.2 * S, P(x, y, 0.0), segs=8)
    cylinder(f'lampHead{k}', M['tvBulb'], 0.35 * S, 0.5 * S, P(x, y, 4.2), segs=12)
LIGHTS = {k: [] for k in ('tvF1', 'tvF2', 'tvBlue', 'tvBulb')}
for (ax, ay), (bx, by) in zip(POSTS[:5], POSTS[1:5]):
    pts = [P(ax + (bx - ax) * t, ay + (by - ay) * t, 4.0 - 1.1 * math.sin(math.pi * t)) for t in [j / 16 for j in range(17)]]
    tube(f'wire{ax}', M['tvWire'], pts, 0.025 * S)
    for j, q in enumerate(pts[1:-1]):
        LIGHTS[list(LIGHTS)[j % 4]].append((q.to_tuple(), 0.2 * S, 1.0))
for name, blobs in LIGHTS.items():
    blob_cloud('lights' + name, M[name], blobs, subdivisions=1)
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(400):
    x, y = rng.uniform(-32.0, 32.0), rng.uniform(-30.0, 30.0)
    if math.hypot(x, y) > RC - 2.0:
        continue
    if NX0 - 1.0 < x < NX1 + 1.0 and y > PY0 - 0.5 or math.hypot(x - CX, y - CY) < 7.6 or abs(x - QX) < 6.6 and abs(y - QY) < 6.6:
        continue
    if math.hypot((x - 4.0) / 16.5, (y + 15.0) / 9.2) < 1.0 or math.hypot(x - TX, y - TY) < 3.4:
        continue
    if any(x0 < x < x1 and y0 < y < y1 for (x0, y0), (x1, y1) in LAWNS) or any(math.hypot(x - a, y - b) < 1.0 for a, b in TREES + POSTS):
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)
    k += 1
    if k >= 40:
        break

finish('white', WHITE, M['tvWhite'], smooth_sides=False)
finish('red', RED, M['tvLacquer'], smooth_sides=False)
finish('gilt', GOLD, M['tvGold'], smooth_sides=False)
finish('bulbs', BULBS, M['tvBulb'], smooth_all=True)
windows('windows', M['shadow'], DARK, depth=0.15 * S)

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('tivoli')

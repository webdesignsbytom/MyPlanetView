# Golestan Palace in Tehran in the high-quality look (hq.py), laid out in metres (drawn nearer together):
# the Qajar palace round its garden, every wall covered in glazed tiles of yellow, pink and blue, rows of
# pointed niches and windows in tiled panels; on the north side the Takht-e Marmar, the open porch of the
# Marble Throne on its two twisted marble columns, mirror-work glittering at its back, its painted frieze
# and crest; in the corner the Shams-ol-Emareh, the Edifice of the Sun, rising in storeys of arched
# loggias to its two tiled towers with their open kiosks and blue cupolas; on the east side the Emarat-e
# Badgir with its four tiled wind towers under gilded domes; and the garden: the long pool down its middle
# with its fountains, lawns edged with flowers, plane trees, paths, and people. The Marble Throne itself,
# carved with figures, is sculpture and is left out.
# Run: blender -b --factory-startup -P golestan.py -- golestan-1024.png 1024 golestan.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1867)
M['gsPave'] = masonry('gsPave', '#ddd0b6', '#bfb194', scale=120.0, vary='#d4c6aa')
bpy.data.objects['turf'].data.materials[0] = M['gsPave']
M['gsLawn'] = material('gsLawn', '#6aa443', 0.85, vary='#76b04e', vary_scale=12, bump=0.3, bump_scale=200)
M['gsFlowers'] = mosaic('gsFlowers', [(5, '#5f9a3e'), (2, '#d94a6a'), (1, '#f0c040'), (1, '#e87aa0'), (1, '#f4f0e6')], scale=320.0, mortar='#4f8a34', rough=0.8)
M['gsBrick'] = masonry('gsBrick', '#e3cfa2', '#cdb98c', scale=260.0, vary='#dac596')
M['gsStone'] = material('gsStone', '#d8d0c0', 0.7, vary='#cdc4b2', vary_scale=20, bump=0.1, bump_scale=200)
M['gsMarble'] = material('gsMarble', '#f3f0e8', 0.35, vary='#e8e3d8', vary_scale=18, sss=0.04)
M['gsMirror'] = mosaic('gsMirror', [(3, '#dfe6ea'), (2, '#93a6b4'), (2, '#f7f9fb'), (1, '#5f7a8e')], scale=140.0, mortar='#c3ccd3', rough=0.08)
M['gsWood'] = material('gsWood', '#5a3a26', 0.7)
M['gsCupola'] = material('gsCupola', '#2f6db5', 0.3, vary='#3b7cc4', vary_scale=30, coat=0.5)
M['gsPlane'] = material('gsPlane', '#4f8a36', 0.85, vary='#5d9a40', vary_scale=14, bump=0.4, bump_scale=90)
TILES = [mosaic('gsTileYellow', [(4, '#e6b53c'), (2, '#d9607e'), (2, '#2a62b0'), (1, '#f1e6c6')], scale=55.0, mortar='#d9a93a', rough=0.25),
         mosaic('gsTileBlue', [(4, '#2a62b0'), (2, '#e6b53c'), (1, '#f1e6c6'), (1, '#d9607e')], scale=55.0, mortar='#24569e', rough=0.25),
         mosaic('gsTilePink', [(4, '#d9607e'), (2, '#f1e6c6'), (1, '#2a62b0'), (1, '#e6b53c')], scale=55.0, mortar='#c94f6d', rough=0.25)]

S = 0.033               # metres to the tile's units
CX0, CY0 = 2.0, -6.0
RC = (PLINTH_R - 0.006) / S
L = 0.6                 # the court
PX, PY0, PY1 = -11.0, -37.0, 7.0   # the long pool
LAWNS = [(-24.0, -35.0, -15.0, 4.0), (-7.0, -35.0, 2.0, 4.0), (6.0, -33.0, 21.0, -5.0), (6.0, -1.0, 21.0, 7.0)]


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def in_pool(x, y, m=0.0):
    return abs(x - PX) < 2.2 - m and PY0 + m < y < PY1 - m


def H(x, y):
    z = L - 0.45 if in_pool(x, y) else L
    return z * (1.0 - smoothstep(1.30, 1.49, rad(x, y) * S))


def ground(z, nz, x, y):
    x, y = x / S + CX0, y / S + CY0
    if in_pool(x, y, 0.15):
        return 1
    for x0, y0, x1, y1 in LAWNS:
        if x0 < x < x1 and y0 < y < y1:
            return 3 if min(x - x0, x1 - x, y - y0, y1 - y) < 1.0 else 2
    return 0


land = terrain('court', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['gsPave'], M['water'], M['gsLawn'], M['gsFlowers']], ground, rings=170, segs=560)
BEFORE = set(bpy.data.objects)
BRICK, STONE, MARBLE, MIRROR, WOOD, GOLD = (bmesh.new() for _ in range(6))
TILEBM = [bmesh.new() for _ in TILES]
PANELS = [[] for _ in TILES]
DARK = []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def spec(lst, x, y, z, w, h, nx, ny, shape):
    q = P(x, y, z)
    lst.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


def bays(axis, c, a0, a1, nrm, storeys, bay=3.0, tile=0, window='pointed'):
    """A face of tiled bays: each a tile panel round a pointed window; the face runs along `axis` at c."""
    n = max(1, round((a1 - a0) / bay))
    w = (a1 - a0) / n
    for i in range(n):
        a = a0 + w * (i + 0.5)
        x, y = (a, c) if axis == 'x' else (c, a)
        nx, ny = (0.0, nrm) if axis == 'x' else (nrm, 0.0)
        for k, (z0, h) in enumerate(storeys):
            spec(PANELS[(i + k + tile) % 3], x, y, z0 + 0.25, w - 0.45, h - 0.5, nx, ny, 'rect')
            spec(DARK, x, y, z0 + 0.55, w * 0.42, h - 1.3, nx, ny, window)


def frieze(x0, y0, x1, y1, z0, z1, k):
    box3(TILEBM[k], x0, y0, x1, y1, z0, z1)


# ------------------------------------------------------------------ the north range and the Takht-e Marmar
NY = 12.0                # its front
box3(BRICK, -28.0, NY, -17.0, NY + 8.0, L - 0.2, L + 9.0)
box3(BRICK, -5.0, NY, 9.0, NY + 8.0, L - 0.2, L + 9.0)
for x0, x1 in ((-28.0, -17.0), (-5.0, 9.0)):
    bays('x', NY, x0, x1, -1.0, [(L, 4.4), (L + 4.4, 4.2)], tile=int(x0) % 3)
    frieze(x0 - 0.1, NY - 0.25, x1 + 0.1, NY + 8.2, L + 8.6, L + 9.6, 0)
    box3(STONE, x0 - 0.3, NY - 0.6, x1 + 0.3, NY + 8.3, L + 9.6, L + 9.9)
bays('y', -28.0, NY, NY + 8.0, -1.0, [(L, 4.4), (L + 4.4, 4.2)], tile=1)
TX0, TX1 = -17.0, -5.0                                                    # the Takht-e Marmar
TZ = L + 1.6                                                             # its terrace
box3(BRICK, TX0, NY - 1.0, TX1, NY + 10.0, L - 0.2, L + 14.0)
box3(MARBLE, TX0 - 0.3, NY - 2.2, TX1 + 0.3, NY - 1.0, L - 0.2, TZ)
for k in range(4):
    box3(MARBLE, -14.0, NY - 2.2 - 0.5 * (k + 1), -8.0, NY - 2.2, L - 0.2, TZ - 0.4 * (k + 1))
box3(MIRROR, TX0 + 1.4, NY + 3.0, TX1 - 1.4, NY + 3.3, TZ, L + 12.2)          # the porch: its mirror-work back wall
box3(TILEBM[2], TX0 + 1.3, NY - 1.1, TX1 - 1.3, NY + 3.0, L + 12.0, L + 12.4)  # its painted ceiling
box3(MARBLE, TX0 + 1.3, NY - 1.0, TX1 - 1.3, NY + 3.0, L - 0.2, TZ)
for x0, x1 in ((TX0, TX0 + 1.4), (TX1 - 1.4, TX1)):                      # the side piers
    spec(PANELS[1], (x0 + x1) / 2, NY - 1.0, TZ + 0.4, 0.9, 9.6, 0.0, -1.0, 'rect')
frieze(TX0 - 0.15, NY - 1.3, TX1 + 0.15, NY + 0.2, L + 12.2, L + 14.4, 0)
box3(STONE, TX0 - 0.6, NY - 1.9, TX1 + 0.6, NY + 0.4, L + 12.0, L + 12.3)
frieze(-13.0, NY - 1.25, -9.0, NY + 0.1, L + 14.4, L + 16.4, 2)            # the crest
box3(STONE, -13.3, NY - 1.4, -8.7, NY + 0.25, L + 16.4, L + 16.7)
for x in (-12.4, -11.0, -9.6):
    lathe(f'crestFinial{x:.0f}', M['gold'], [(0.16 * S, 0.0), (0.22 * S, 0.25 * S), (0.0, 0.9 * S)], P(x, NY - 0.6, L + 16.7), segs=8)
for x in (TX0 + 2.6, TX1 - 2.6):                                         # the twisted marble columns
    rings = []
    for j in range(41):
        z = TZ + (L + 12.0 - TZ) * j / 40
        tw = 5.0 * math.pi * j / 40
        ring = []
        for k in range(16):
            a = 2 * math.pi * k / 16 + tw
            r = 0.42 + 0.09 * math.cos(4 * (2 * math.pi * k / 16))
            ring.append(P(x + r * math.cos(a), NY - 1.6 + r * math.sin(a), z))
        rings.append(ring)
    loft(f'twisted{x:.0f}', M['gsMarble'], rings)
    lathe(f'twistedBase{x:.0f}', M['gsMarble'], [(0.75 * S, 0.0), (0.75 * S, 0.5 * S), (0.55 * S, 0.8 * S), (0.0, 0.8 * S)], P(x, NY - 1.6, TZ), segs=16)
    lathe(f'twistedCap{x:.0f}', M['gsMarble'], [(0.5 * S, 0.0), (0.8 * S, 0.5 * S), (0.8 * S, 0.8 * S), (0.0, 0.8 * S)], P(x, NY - 1.6, L + 11.2), segs=16)

# ------------------------------------------------------------------ the Shams-ol-Emareh
SX0, SX1, SY0, SY1 = 9.0, 22.0, 11.0, 21.0
box3(BRICK, SX0, SY0, SX1, SY1, L - 0.2, L + 15.0)
bays('x', SY0, SX0, SX1, -1.0, [(L, 3.8), (L + 3.8, 3.7), (L + 7.5, 3.7), (L + 11.2, 3.6)], bay=2.6, tile=2)
bays('y', SX0, SY0, SY1, -1.0, [(L, 3.8), (L + 3.8, 3.7), (L + 7.5, 3.7), (L + 11.2, 3.6)], bay=2.6, tile=0)
frieze(SX0 - 0.15, SY0 - 0.15, SX1 + 0.15, SY1 + 0.15, L + 14.8, L + 15.8, 1)
box3(STONE, SX0 - 0.5, SY0 - 0.5, SX1 + 0.5, SY1 + 0.5, L + 15.8, L + 16.1)
CX_, CY_ = 15.5, 15.5                                                    # the tower block
TW0, TW1, TY0, TY1 = 11.5, 19.5, 12.5, 19.5
box3(BRICK, TW0, TY0, TW1, TY1, L + 15.0, L + 23.0)
bays('x', TY0, TW0, TW1, -1.0, [(L + 16.1, 3.4), (L + 19.5, 3.4)], bay=2.67, tile=1, window='round')
bays('y', TW0, TY0, TY1, -1.0, [(L + 16.1, 3.4), (L + 19.5, 3.4)], bay=2.33, tile=2, window='round')
frieze(TW0 - 0.15, TY0 - 0.15, TW1 + 0.15, TY1 + 0.15, L + 22.8, L + 23.7, 0)
box3(STONE, TW0 - 0.4, TY0 - 0.4, TW1 + 0.4, TY1 + 0.4, L + 23.7, L + 24.0)
for tx in (TW0 + 1.4, TW1 - 1.4):                                         # its two towers
    for ty in ((TY0 + TY1) / 2,):
        box3(BRICK, tx - 1.3, ty - 1.3, tx + 1.3, ty + 1.3, L + 24.0, L + 29.0)
        for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)):
            spec(PANELS[int(tx) % 3], tx + 1.3 * nx, ty + 1.3 * ny, L + 24.4, 2.0, 4.0, nx, ny, 'rect')
            spec(DARK, tx + 1.3 * nx, ty + 1.3 * ny, L + 25.2, 0.7, 2.4, nx, ny, 'pointed')
        box3(STONE, tx - 1.6, ty - 1.6, tx + 1.6, ty + 1.6, L + 29.0, L + 29.3)
        for sx in (-1, 1):                                               # the kiosk: four posts, open between
            for sy in (-1, 1):
                box3(BRICK, tx + sx * 1.25 - 0.25, ty + sy * 1.25 - 0.25, tx + sx * 1.25 + 0.25, ty + sy * 1.25 + 0.25, L + 29.3, L + 31.6)
        box3(STONE, tx - 1.7, ty - 1.7, tx + 1.7, ty + 1.7, L + 31.6, L + 32.0)
        lathe(f'cupola{tx:.0f}', M['gsCupola'], [(1.45 * S, 0.0), (1.55 * S, 0.5 * S), (1.2 * S, 1.6 * S), (0.55 * S, 2.6 * S), (0.15 * S, 3.2 * S), (0.0, 3.4 * S)],
              P(tx, ty, L + 32.0), segs=8)
        lathe(f'cupolaFinial{tx:.0f}', M['gold'], [(0.16 * S, 0.0), (0.24 * S, 0.3 * S), (0.1 * S, 0.6 * S), (0.18 * S, 0.8 * S), (0.0, 1.5 * S)], P(tx, ty, L + 35.3), segs=8)
box3(BRICK, TW0 + 2.7, (TY0 + TY1) / 2 - 1.0, TW1 - 2.7, (TY0 + TY1) / 2 + 1.0, L + 24.0, L + 27.0)
spec(DARK, (TW0 + TW1) / 2, (TY0 + TY1) / 2 - 1.0, L + 24.3, 1.4, 2.3, 0.0, -1.0, 'pointed')
frieze(TW0 + 2.6, (TY0 + TY1) / 2 - 1.1, TW1 - 2.6, (TY0 + TY1) / 2 + 1.1, L + 27.0, L + 27.6, 2)

# ------------------------------------------------------------------ the east range and the Emarat-e Badgir
EX = 26.0                # its front, facing the garden (-x)
box3(BRICK, EX, -1.0, EX + 8.0, SY0 + 2.0, L - 0.2, L + 9.0)
bays('y', EX, -1.0, SY0, -1.0, [(L, 4.4), (L + 4.4, 4.2)], tile=2)
frieze(EX - 0.25, -1.1, EX + 8.1, SY0 + 2.0, L + 8.6, L + 9.6, 1)
box3(STONE, EX - 0.6, -1.3, EX + 8.3, SY0 + 2.0, L + 9.6, L + 9.9)
BY0, BY1 = -19.0, -1.0
box3(BRICK, EX, BY0, EX + 9.0, BY1, L - 0.2, L + 11.0)
bays('y', EX, BY0, -12.5, -1.0, [(L, 5.2), (L + 5.2, 5.4)], tile=0)
bays('y', EX, -7.5, BY1, -1.0, [(L, 5.2), (L + 5.2, 5.4)], tile=1)
spec(PANELS[2], EX, -10.0, L + 0.3, 4.4, 10.0, -1.0, 0.0, 'pointed')     # its tall arched front, the orsi window
spec(DARK, EX, -10.0, L + 0.8, 3.2, 8.6, -1.0, 0.0, 'pointed')
bays('x', BY0, EX, EX + 9.0, -1.0, [(L, 5.2), (L + 5.2, 5.4)], tile=2)
frieze(EX - 0.15, BY0 - 0.15, EX + 9.15, BY1 + 0.15, L + 10.6, L + 11.6, 0)
box3(STONE, EX - 0.5, BY0 - 0.5, EX + 9.5, BY1 + 0.5, L + 11.6, L + 11.9)
for wy in (BY0 + 1.8, BY1 - 1.8):                                         # its four wind towers
    for wx in (EX + 1.8, EX + 7.2):
        k = int(wx + wy) % 2
        box3(TILEBM[k], wx - 1.2, wy - 1.2, wx + 1.2, wy + 1.2, L + 11.9, L + 21.5)
        for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)):
            for off in (-0.45, 0.45):
                spec(DARK, wx + 1.2 * nx + off * abs(ny), wy + 1.2 * ny + off * abs(nx), L + 18.0, 0.32, 2.8, nx, ny, 'pointed')
        box3(STONE, wx - 1.45, wy - 1.45, wx + 1.45, wy + 1.45, L + 21.5, L + 21.9)
        lathe(f'badgirDome{wx:.0f}{wy:.0f}', M['gold'], [(1.05 * S, 0.0), (1.25 * S, 0.5 * S), (1.15 * S, 1.2 * S), (0.6 * S, 2.0 * S), (0.15 * S, 2.5 * S), (0.0, 2.9 * S)],
              P(wx, wy, L + 21.9), segs=24, smooth=True)

# ------------------------------------------------------------------ the garden: the pool, its rim and fountains, trees
for x0, y0, x1, y1 in ((PX - 2.6, PY0 - 0.4, PX + 2.6, PY0), (PX - 2.6, PY1, PX + 2.6, PY1 + 0.4), (PX - 2.6, PY0, PX - 2.2, PY1), (PX + 2.2, PY0, PX + 2.6, PY1)):
    box3(MARBLE, x0, y0, x1, y1, L - 0.5, L + 0.3)
JETS = bmesh.new()
for k in range(11):
    y = PY0 + 2.5 + (PY1 - PY0 - 5.0) * k / 10
    q = P(PX, y, L - 0.3)
    bmesh.ops.create_cone(JETS, cap_ends=True, segments=8, radius1=0.16 * S, radius2=0.03 * S, depth=1.3 * S, matrix=Matrix.Translation((q.x, q.y, q.z + 0.65 * S)))
    lathe(f'jetBasin{k}', M['gsMarble'], [(0.45 * S, 0.0), (0.45 * S, 0.3 * S), (0.0, 0.3 * S)], q, segs=12)
finish('jets', JETS, M['white'], smooth_all=True)
LEAF = []
TRUNKS = bmesh.new()
TREES = [(-26.5, y) for y in (-32.0, -24.0, -16.0, -8.0, 0.0)] + [(x, -39.0) for x in (-19.0, -3.0, 10.0)] + [(23.5, -30.0), (23.5, -20.0), (23.5, -10.0)]
for x, y in TREES:
    if rad(x, y) > RC - 6.0:
        continue
    h = rng.uniform(8.0, 10.0)
    q0, q1 = P(x, y, L - 0.2), P(x, y, L + h * 0.65)
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=8, radius1=0.4 * S, radius2=0.28 * S, depth=q1.z - q0.z, matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    for j in range(6):
        LEAF.append((P(x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.8, 1.8), L + h + rng.uniform(-1.0, 1.2)).to_tuple(), rng.uniform(2.0, 2.7) * S, 0.85))
blob_cloud('planes', M['gsPlane'], LEAF, subdivisions=2)
finish('trunks', TRUNKS, M['trunk'], smooth_sides=False)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-14.5, -13.6), rng.uniform(-34.0, 6.0)) for _ in range(6)] + [(rng.uniform(-8.4, -7.6), rng.uniform(-34.0, 6.0)) for _ in range(5)] + \
        [(rng.uniform(-26.0, 24.0), rng.uniform(-37.0, -35.5)) for _ in range(6)] + [(rng.uniform(-14.0, 6.0), rng.uniform(8.2, 9.8)) for _ in range(6)] + \
        [(rng.uniform(3.0, 5.0), rng.uniform(-32.0, 9.0)) for _ in range(5)] + [(rng.uniform(22.0, 25.0), rng.uniform(-28.0, 10.0)) for _ in range(4)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 5.0:
        continue
    q = P(x, y, L)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

for k, bm in enumerate(TILEBM):
    finish(f'tiles{k}', bm, TILES[k], smooth_sides=False)
for bm, name, mat in ((BRICK, 'brick', 'gsBrick'), (STONE, 'stone', 'gsStone'), (MARBLE, 'marble', 'gsMarble'), (MIRROR, 'mirror', 'gsMirror'),
                      (WOOD, 'wood', 'gsWood'), (GOLD, 'gilding', 'gold')):
    finish(name, bm, M[mat], smooth_sides=False)
for k, specs in enumerate(PANELS):
    windows(f'panels{k}', TILES[k], specs, depth=0.22 * S)
windows('openings', M['shadow'], DARK, depth=0.45 * S)

R = Matrix.Rotation(math.radians(-5.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('golestan')

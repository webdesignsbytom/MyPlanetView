# The Summer Palace in the high-quality look (hq.py, parts.py), laid out in metres (drawn closer
# together, to fit): Beijing's imperial garden from Kunming Lake. On Longevity Hill the Tower of Buddhist
# Incense on its massive battered stone base with its white balustrade and stairs: octagonal, its red
# columns round each storey, painted bracket bands and four tiers of yellow-glazed eaves trimmed in green,
# a gilt finial. Below it the Hall of Dispelling Clouds on its terrace under double yellow roofs with
# turned-up corners and ridge beasts, its side halls, the Paiyun Gate; the painted Long Corridor along
# the shore with its red posts, painted beams, grey tiled roof and octagonal pavilions; the ceremonial
# archway at the water's edge; the white marble embankment and its balustrade; the Marble Boat on the
# lake; pines and cypresses on the hill, boats, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P summer-palace.py -- summer-palace-1024.png 1024 summer-palace.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1750)
PL = Plan(0.018, origin=(0.0, -8.0))
S = PL.S
WL = -0.7                        # the lake's surface
SHORE = -40.0                    # the embankment's edge

M['spRed'] = cavity(material('spRed', '#a8322a', 0.7, vary='#962b24', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.5)
M['spYellow'] = cavity(material('spYellow', '#e2a92e', 0.35, vary='#d29a24', vary_scale=10, bump=0.1, bump_scale=240, metallic=0.1), 0.02, 0.5)
M['spGreen'] = cavity(material('spGreen', '#2f7d5a', 0.4, vary='#286c4e', vary_scale=10), 0.02, 0.5)
M['spPaint'] = cavity(chequer('spPaint', '#2f6f8f', '#3f8f6a', scale=1.0 / (0.6 * S)), 0.02, 0.5)
M['spStone'] = cavity(ashlar('spStone', '#bba98a', '#94866d', '#ae9d80', 1.4, 0.6, S), 0.03, 0.45)
M['spMarble'] = cavity(material('spMarble', '#f1efe9', 0.5, vary='#e6e3dc', vary_scale=16), 0.02, 0.55)
M['spTile'] = cavity(banded(material('spTile', '#6d7175', 0.6, vary='#62666a', vary_scale=10), 'X', 0.314 / (0.35 * S), strength=0.35), 0.02, 0.5)
M['spLattice'] = chequer('spLattice', '#7a2a22', '#c79a52', scale=1.0 / (0.18 * S))
M['spGold'] = material('spGold', '#d4a73c', 0.3, metallic=0.8)
M['spLake'] = material('spLake', '#5b8f8e', 0.06, vary='#669a98', vary_scale=4, coat=0.7, bump=0.06, bump_scale=40)
M['spHill'] = material('spHill', '#5e7f3e', 0.92, vary='#536f37', vary_scale=10, bump=0.3, bump_scale=200)
M['spPave'] = ashlar('spPave', '#cdc5b3', '#aea694', '#c3bba8', 1.0, 0.7, S)
M['spDark'] = material('spDark', '#2f2622', 0.9)
M['spBoat'] = material('spBoat', '#b8452f', 0.6)
M['spCanopy'] = material('spCanopy', '#e7c36a', 0.7)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: Kunming Lake, the embankment, Longevity Hill
def shore_y(x):
    return SHORE + 1.2 * math.sin(x / 23.0)


def gh(x, y):
    if y < shore_y(x):
        return WL
    back = 60.0 * ease((y - 32.0) / 46.0)                                     # the hill's crown behind the tower
    flank = 26.0 * ease((y + 24.0) / 44.0) * ease((abs(x) - 36.0) / 22.0)      # its slopes either side of the halls
    rough = 1.2 * math.sin(x / 7.0 + y / 5.0) * ease((max(back, flank) - 1.0) / 6.0)
    return max(0.0, max(back, flank) + rough)


def tile_xy(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = tile_xy(x, y)
    if Y < shore_y(X) and z < (WL + 0.05) * S:
        return 0
    if Y < -26.0 or (abs(X) < 36.0 and Y < 6.0):
        return 2
    return 1


land = ground_tile(lambda x, y: gh(*tile_xy(x, y)) * S, [M['spLake'], M['spHill'], M['spPave']], pick, rings=400, segs=1100)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def hall(cx, cy, w, d, z0, h, roofs=2, cols=True):
    """A hall: red walls with lattice panels, red columns round its veranda, a painted bracket band, and
    one or two yellow-glazed hipped roofs with green ridges, turned-up corners and ridge beasts."""
    K.box('red', cx - w / 2 + 1.2, cy - d / 2 + 1.2, cx + w / 2 - 1.2, cy + d / 2 - 1.2, z0, z0 + h)
    n = max(2, int(w / 3.2))
    for k in range(n):
        x = cx - w / 2 + 1.2 + (w - 2.4) * (k + 0.5) / n
        K.opening('lattice', x, cy - d / 2 + 1.2, z0 + 0.6, 2.2, h - 1.6, 0.0, -1.0, 'rect', 0.3)
    if cols:
        K.colonnade(cx - w / 2 + 0.4, cy - d / 2 + 0.4, cx + w / 2 - 0.4, cy - d / 2 + 0.4, n + 1, z0, h, 0.32, M['spRed'], name=f'col{cx:.0f}{cy:.0f}')
    K.box('paint', cx - w / 2 + 0.2, cy - d / 2 + 0.2, cx + w / 2 - 0.2, cy + d / 2 - 0.2, z0 + h, z0 + h + 0.9)
    if roofs == 2:
        K.east_roof(f'roofLow{cx:.0f}{cy:.0f}', M['spYellow'], cx, cy, z0 + h + 0.8, w + 3.2, d + 3.2, w - 2.0, 2.2, 0.9, ridge_h=0.6, roll_step=1.2)
        K.box('red', cx - w / 2 + 2.6, cy - d / 2 + 2.6, cx + w / 2 - 2.6, cy + d / 2 - 2.6, z0 + h + 1.2, z0 + h + 4.4)
        for k in range(n - 1):
            x = cx - w / 2 + 2.6 + (w - 5.2) * (k + 0.5) / (n - 1)
            K.opening('lattice', x, cy - d / 2 + 2.6, z0 + h + 3.2, 1.8, 1.0, 0.0, -1.0, 'rect', 0.2)
        K.box('paint', cx - w / 2 + 2.4, cy - d / 2 + 2.4, cx + w / 2 - 2.4, cy + d / 2 - 2.4, z0 + h + 4.4, z0 + h + 5.0)
        K.east_roof(f'roofTop{cx:.0f}{cy:.0f}', M['spYellow'], cx, cy, z0 + h + 4.9, w + 0.4, d + 0.4, w * 0.5, d * 0.42, 1.1, ridge_h=1.3,
                    ends='chiwen', ends_mat=M['spGreen'], roll_step=1.2, gable=0.55, gable_mat=M['spRed'])
    else:
        K.east_roof(f'roof{cx:.0f}{cy:.0f}', M['spYellow'], cx, cy, z0 + h + 0.8, w + 2.6, d + 2.6, w * 0.5, d * 0.45, 1.0, ridge_h=1.0,
                    ends='chiwen', ends_mat=M['spGreen'], roll_step=1.2, gable=0.55, gable_mat=M['spRed'])


def terrace(x0, y0, x1, y1, z1, rail=True):
    K.box('stone', x0, y0, x1, y1, -2.0, z1)
    K.box('marble', x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, z1 - 0.3, z1)
    if rail:
        K.parapet([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z1, closed=True, h=1.0, spacing=0.9, role='marble')


# ------------------------------------------------------------------ the embankment and its balustrade, the archway, the Long Corridor
K.parapet([(x, shore_y(x) + 0.4) for x in range(-74, 75, 4) if PL.r(x, shore_y(x)) < PL.reach - 2.0], 0.0, h=1.0, spacing=0.9, role='marble')
for x in range(-74, 75, 2):
    if PL.r(x, shore_y(x)) < PL.reach - 1.0:
        K.box('marble', x - 1.05, shore_y(x) - 0.3, x + 1.05, shore_y(x) + 0.5, WL - 0.6, 0.05)
CY = -35.0                                                                 # the corridor's middle line
xs = [x for x in range(-72, 73, 3) if PL.r(x, CY) < PL.reach - 4.0 and abs(x) > 5]
for x in xs:
    for sy in (-1.0, 1.0):
        cylinder(f'corridorPost{x}{sy:.0f}', M['spRed'], 0.2 * S, 3.0 * S, PL.p(x, CY + sy * 1.6, 0.0), segs=8)
        K.box('red', x - 1.5, CY + sy * 1.6 - 0.15, x + 1.5, CY + sy * 1.6 + 0.15, 0.4, 0.75)
for xa, xb in ((min(xs), -5.0), (5.0, max(xs))):
    K.box('paint', xa - 0.2, CY - 1.85, xb + 0.2, CY + 1.85, 3.0, 3.6)
    K.prism_x('tile', xa - 0.6, xb + 0.6, coursed_profile(CY - 2.7, CY + 2.7, 3.55, CY, 5.4, 4, lip=0.08))
for px in (-48.0, -24.0, 24.0, 48.0):                                     # its octagonal pavilions
    if PL.r(px, CY) > PL.reach - 8.0:
        continue
    for j in range(8):
        a = 2 * math.pi * j / 8
        cylinder(f'pavPost{px:.0f}{j}', M['spRed'], 0.26 * S, 3.6 * S, PL.p(px + 3.4 * math.cos(a), CY + 3.4 * math.sin(a), 0.0), segs=8)
    lathe(f'pavBand{px:.0f}', M['spPaint'], [(3.8 * S, 0.0), (3.8 * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(px, CY, 3.5), segs=8)
    lathe(f'pavRoofLow{px:.0f}', M['spTile'], [(5.6 * S, 0.0), (5.4 * S, 0.3 * S), (3.0 * S, 1.6 * S), (3.0 * S, 1.8 * S), (0.0, 1.8 * S)], PL.p(px, CY, 4.2), segs=8)
    lathe(f'pavRoofTop{px:.0f}', M['spTile'], [(3.9 * S, 0.0), (3.7 * S, 0.3 * S), (1.0 * S, 2.6 * S), (0.0, 2.9 * S)], PL.p(px, CY, 6.4), segs=8, smooth=True)
    lathe(f'pavFinial{px:.0f}', M['spGold'], [(0.0, 0.0), (0.3 * S, 0.3 * S), (0.0, 1.2 * S)], PL.p(px, CY, 9.2), segs=8, smooth=True)
for x in (-6.5, -2.2, 2.2, 6.5):                                           # the ceremonial archway at the water's edge
    K.box('red', x - 0.4, SHORE + 1.6, x + 0.4, SHORE + 2.4, -0.2, 7.6 if abs(x) < 3 else 6.2)
    K.box('marble', x - 0.7, SHORE + 1.3, x + 0.7, SHORE + 2.7, -0.2, 0.9)
for x0, x1, z in ((-2.2, 2.2, 7.6), (-6.5, -2.2, 6.2), (2.2, 6.5, 6.2)):
    K.box('paint', x0 - 0.3, SHORE + 1.4, x1 + 0.3, SHORE + 2.6, z - 1.3, z)
    K.east_roof(f'archRoof{x0:.0f}', M['spYellow'], (x0 + x1) / 2, SHORE + 2.0, z, x1 - x0 + 2.0, 2.6, x1 - x0, 1.2, 0.5, ridge_h=0.45, roll_step=0.8)

# ------------------------------------------------------------------ the Paiyun Gate, the Hall of Dispelling Clouds and its side halls
def stairs(y0, y1, z0, z1, w=6.0, n=8):
    """A flight up the axis from (y0, z0) to (y1, z1), its marble side walls."""
    for j in range(n):
        K.box('marble', -w / 2, y0 + (y1 - y0) * j / n, w / 2, y1, z0 - 0.4, z0 + (z1 - z0) * (j + 1) / n)
    for sx in (-1.0, 1.0):
        K.box('marble', sx * w / 2 - 0.35, y0, sx * w / 2 + 0.35, y1, z0 - 0.4, z1 + 0.7)


terrace(-15.0, -30.0, 15.0, -20.0, 1.6)
stairs(-33.0, -30.0, 0.0, 1.6, n=4)
hall(0.0, -25.0, 22.0, 8.0, 1.6, 5.2, roofs=1)
stairs(-20.0, -14.0, 1.6, 6.0)
terrace(-32.0, -14.0, 32.0, 4.0, 6.0)
for sx in (-1.0, 1.0):
    hall(sx * 23.0, -6.0, 12.0, 8.0, 6.0, 4.6, roofs=1)
stairs(-14.0, -8.0, 6.0, 9.0, n=5)
terrace(-13.0, -8.0, 13.0, 4.0, 9.0)
hall(0.0, -2.0, 22.0, 9.0, 9.0, 6.0, roofs=2)

# ------------------------------------------------------------------ the Tower of Buddhist Incense on its stone base
TY = 22.0
BZ = 32.0                                                                   # the base's top
K.solid('stone', [(-16.0, TY - 15.0), (16.0, TY - 15.0), (16.0, TY + 15.0), (-16.0, TY + 15.0)], -2.0, BZ - 0.6)
K.box('marble', -16.3, TY - 15.3, 16.3, TY + 15.3, BZ - 0.6, BZ)
for zb in (11.0, 21.5):                                                     # its string courses
    K.box('marble', -16.25, TY - 15.25, 16.25, TY + 15.25, zb, zb + 0.5)
K.parapet([(-16.0, TY - 15.0), (16.0, TY - 15.0), (16.0, TY + 15.0), (-16.0, TY + 15.0)], BZ, closed=True, h=1.1, spacing=1.0, role='marble')
for k in range(5):
    K.opening('dark', -10.0 + 5.0 * k, TY - 15.0, BZ - 9.0, 1.6, 3.0, 0.0, -1.0, 'round', 0.5)
for sx in (-1.0, 1.0):                                                      # the stairs climbing its front
    for j in range(14):
        z = 9.0 + (BZ - 9.0) * (j + 1) / 14
        x = sx * (3.0 + 12.0 * (j + 0.5) / 14)
        K.box('stone', x - 0.5, TY - 17.6, x + 0.5, TY - 15.0, -2.0, z)
        K.box('marble', x - 0.5, TY - 17.9, x + 0.5, TY - 17.5, z, z + 1.0)          # its stepped balustrade
lathe('towerPlinth', M['spMarble'], [(12.0 * S, 0.0), (12.0 * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(0.0, TY, BZ), segs=8)
STOREYS = ((8.2, 10.4, 7.4, 11.8), (7.2, 9.0, 6.4, 10.2), (6.2, 7.8, 5.8, 9.0))       # wall, columns, height, eave
z = BZ + 1.6
for i, (rw, rc, h, re) in enumerate(STOREYS):
    lathe(f'storey{i}', M['spRed'], [(rw * S, 0.0), (rw * S, h * S)], PL.p(0.0, TY, z), segs=8)
    fa = rw * math.cos(math.pi / 8)
    for j in range(8):
        a = 2 * math.pi * (j + 0.5) / 8
        K.opening('lattice', fa * math.cos(a), TY + fa * math.sin(a), z + 0.6, rw * 0.5, h - 1.6, math.cos(a), math.sin(a), 'rect', 0.3)
    for j in range(16):
        a = 2 * math.pi * j / 16
        cylinder(f'col{i}_{j}', M['spRed'], 0.32 * S, h * S, PL.p(rc * math.cos(a), TY + rc * math.sin(a), z), segs=8)
    if i == 0:
        ro = rc + 0.7
        K.parapet([(ro * math.cos(2 * math.pi * j / 8 + math.pi / 8), TY + ro * math.sin(2 * math.pi * j / 8 + math.pi / 8)) for j in range(8)], z, closed=True,
                  h=0.9, spacing=0.8, role='marble')
    lathe(f'brackets{i}', M['spPaint'], [((rc + 0.4) * S, 0.0), ((rc + 0.4) * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(0.0, TY, z + h), segs=8)
    ez = z + h + 0.9
    lathe(f'eave{i}', M['spYellow'], [(re * S, 0.0), ((re + 0.15) * S, 0.35 * S), ((re - 1.2) * S, 0.9 * S), ((re - 2.6) * S, 1.7 * S),
                                      ((rw + 0.4) * S, 2.6 * S), (rw * S, 2.9 * S), (0.0, 2.9 * S)], PL.p(0.0, TY, ez), segs=8, smooth=True)
    lathe(f'eaveTrim{i}', M['spGreen'], [((re + 0.25) * S, 0.0), ((re + 0.25) * S, 0.3 * S), (re * S, 0.3 * S)], PL.p(0.0, TY, ez + 0.3), segs=8)
    z = ez + 2.9
lathe('drumTop', M['spRed'], [(5.0 * S, 0.0), (5.0 * S, 2.4 * S)], PL.p(0.0, TY, z), segs=8)
lathe('drumBand', M['spPaint'], [(5.4 * S, 0.0), (5.4 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(0.0, TY, z + 2.4), segs=8)
lathe('towerTop', M['spYellow'], [(6.8 * S, 0.0), (7.0 * S, 0.4 * S), (4.6 * S, 1.6 * S), (2.4 * S, 3.4 * S), (0.6 * S, 5.6 * S), (0.0, 5.9 * S)],
      PL.p(0.0, TY, z + 3.0), segs=8, smooth=True)
lathe('towerFinial', M['spGold'], [(0.0, 0.0), (0.9 * S, 0.5 * S), (0.5 * S, 1.6 * S), (0.9 * S, 2.4 * S), (0.3 * S, 3.6 * S), (0.0, 4.6 * S)], PL.p(0.0, TY, z + 8.7), segs=12, smooth=True)

# ------------------------------------------------------------------ the Marble Boat, boats on the lake
MBX, MBY = -46.0, -54.0
hull = [(-18.0, -3.0), (12.0, -3.6), (17.0, -2.0), (19.0, 0.0), (17.0, 2.0), (12.0, 3.6), (-18.0, 3.0)]
K.solid('marble', [(MBX + u, MBY + v) for u, v in hull], WL - 0.8, 1.6)
K.solid('stone', [(MBX + u * 0.97, MBY + v * 0.92) for u, v in hull], 1.6, 1.8)
K.box('marble', MBX - 15.0, MBY - 2.6, MBX + 9.0, MBY + 2.6, 1.8, 5.6)
K.box('marble', MBX - 13.0, MBY - 2.2, MBX + 5.0, MBY + 2.2, 5.6, 9.0)
for x in [MBX - 13.5 + 2.4 * k for k in range(10)]:
    K.window(x, MBY - 2.6, 2.6, 1.2, 2.2, 0.0, -1.0, shape='round', frame='marble', glass='glass', sill=False, bars=False)
for x in [MBX - 11.6 + 2.4 * k for k in range(7)]:
    K.window(x, MBY - 2.2, 6.3, 1.1, 2.0, 0.0, -1.0, shape='round', frame='marble', glass='glass', sill=False, bars=False)
K.box('stone', MBX - 15.4, MBY - 3.0, MBX + 9.4, MBY + 3.0, 5.5, 5.8)
K.box('stone', MBX - 13.4, MBY - 2.6, MBX + 5.4, MBY + 2.6, 9.0, 9.3)
K.parapet([(MBX - 13.0, MBY - 2.3), (MBX + 5.0, MBY - 2.3), (MBX + 5.0, MBY + 2.3), (MBX - 13.0, MBY + 2.3)], 9.3, closed=True, h=0.8, spacing=0.7, role='marble')
for k, (bx, by, a) in enumerate(((-10.0, -58.0, 0.2), (14.0, -62.0, -0.3), (34.0, -54.0, 0.1))):
    if PL.r(bx, by) < PL.reach - 6.0:
        K.boat(bx, by, a, length=7.0, hull='boat', cabin='canopy')

# ------------------------------------------------------------------ pines and cypresses on the hill, people
k = 0
for gx in range(-80, 81, 6):
    for gy in range(-24, 80, 6):
        x, y = gx + rng.uniform(-2.5, 2.5), gy + rng.uniform(-2.5, 2.5)
        if PL.r(x, y) > PL.reach - 5.0 or (abs(x) < 34.0 and y < 4.0) or (abs(x) < 20.0 and y < TY + 19.0) or rng.random() < 0.3:
            continue
        c = PL.p(x, y, gh(x, y))
        h = rng.uniform(9.0, 14.0)
        if k % 3 == 0:
            cypress(f'cypress{k}', c.x, c.y, h=h * S, r=1.6 * S, z=c.z)
        else:
            tree(f'pine{k}', c.x, c.y, h=h * S, r=h * 0.34 * S, mat='leafDark' if k % 2 else 'leaf', z=c.z - 0.3 * S)
        k += 1
K.people([(rng.uniform(-60.0, 60.0), rng.uniform(-39.0, -37.5)) for _ in range(12)] + [(rng.choice((-1, 1)) * rng.uniform(6.0, 14.0), rng.uniform(-13.0, -10.0), 6.0) for _ in range(5)]
         + [(rng.uniform(-12.0, 12.0), TY - 13.0, BZ) for _ in range(4)], PL.people_scale(), seed=1750)
K.build({'red': M['spRed'], 'paint': M['spPaint'], 'stone': M['spStone'], 'marble': M['spMarble'], 'tile': M['spTile'], 'lattice': M['spLattice'],
         'glass': M['glass'], 'dark': M['spDark'], 'boat': M['spBoat'], 'canopy': M['spCanopy']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('summer-palace')

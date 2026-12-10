# Budapest's Széchenyi Chain Bridge in the high-quality look (hq.py), laid out in metres: the whole
# bridge across the Danube, its two limestone towers shaped like triumphal arches on their cutwater
# piers, with pilasters, cornices and the footways passing through little arches at the sides; the two
# pairs of iron chains swinging over the towers and down into the abutments on the banks; the deck hung
# beneath on its rods, iron girders and lamps, with a bus, taxis and people on it; the quays of Buda and
# Pest at the ends, with a yellow tram on the lower quay, trees on the upper one, and a river boat.
# The stone lions are sculpture and are left out.
# Run: blender -b --factory-startup -P chain-bridge.py -- chain-bridge-1024.png 1024 chain-bridge.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1849)
M['cbStone'] = material('cbStone', '#d9cfb6', 0.7, vary='#c8bda2', vary_scale=30, bump=0.2, bump_scale=300)
M['cbStoneDark'] = material('cbStoneDark', '#bfb49a', 0.75, vary='#ada287', vary_scale=30, bump=0.25, bump_scale=300)
M['cbIron'] = material('cbIron', '#4b5650', 0.45, vary='#3f4943', vary_scale=40, metallic=0.5)
M['cbRoad'] = material('cbRoad', '#56565b', 0.85, vary='#4c4c51', vary_scale=80, bump=0.2, bump_scale=400)
M['cbWalk'] = material('cbWalk', '#a39d92', 0.85, vary='#948e83', vary_scale=60, bump=0.2, bump_scale=400)
M['cbRiver'] = material('cbRiver', '#3f7e95', 0.1, vary='#4c8ea4', vary_scale=14, bump=0.2, bump_scale=90, coat=0.5)
M['cbBus'] = material('cbBus', '#2f63b0', 0.4)
M['cbTaxi'] = material('cbTaxi', '#f0c43a', 0.4)
M['cbTram'] = material('cbTram', '#f1c232', 0.4)
M['cbCar'] = [material(f'cbCar{i}', c, 0.35) for i, c in enumerate(('#b8322b', '#eeeeea', '#2b2f36', '#7d8a96'))]
M['cbGlass'] = material('cbGlass', '#2d3a44', 0.2, metallic=0.3)
M['cbBoat'] = material('cbBoat', '#f2f1ec', 0.5)
M['cbHull'] = material('cbHull', '#26344a', 0.5)
bpy.data.objects['turf'].data.materials[0] = M['cbRiver']

S = 0.0101              # metres to the tile's units
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S
TX = 70.0               # the towers
AB = 125.0              # where the chains go into the abutments
DECK = 11.0
CY = 5.2                # the plane of the chains and rods


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def yz(bm, pts, x0, x1):
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in pts], [bm.verts.new(P(x1, y, z)) for y, z in pts])


def arc(cy, cz, r, a0, a1, n=14):
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def chord(x, pad=0.8):
    return math.sqrt(max(0.0, (RC - pad) ** 2 - x * x))


BEFORE = set(bpy.data.objects)
stone, dark, iron, road, walk = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

# ------------------------------------------------------------------ the towers on their piers
for s in (-1, 1):
    tx = s * TX
    prism(dark, [(tx - 7.0, -12.0), (tx, -19.0), (tx + 7.0, -12.0), (tx + 7.0, 12.0), (tx, 19.0), (tx - 7.0, 12.0)], -1.0, 9.6)
    prism(stone, [(tx - 6.4, -11.6), (tx, -17.6), (tx + 6.4, -11.6), (tx + 6.4, 11.6), (tx, 17.6), (tx - 6.4, 11.6)], 9.6, 10.6)
    for sy in (-1, 1):
        ys = [5.0, 5.6, 8.6, 11.0]
        y0, y1, y2, y3 = [sy * v for v in ys]
        box(stone, tx - 5.2, sy * 8.6, tx + 5.2, sy * 11.8, 10.6, 11.6)            # the plinth
        box(stone, tx - 4.5, y0, tx + 4.5, y1, 10.6, 30.0)                          # the pillar each side of the arch
        box(stone, tx - 4.5, y2, tx + 4.5, y3, 10.6, 30.0)
        pts = [(sy * y, z) for y, z in arc(7.1, 15.0, 1.5, 180.0, 0.0, 8)]           # over the footway's arch
        yz(stone, pts + [(sy * 8.6, 30.0), (sy * 5.6, 30.0)], tx - 4.5, tx + 4.5)
        for fx in (-1, 1):
            for yy in (5.6, 10.4):                                                  # pilasters
                box(stone, tx + fx * 4.5, sy * (yy - 0.6), tx + fx * 5.1, sy * (yy + 0.6), 11.6, 34.0)
    pts = arc(0.0, 24.0, 5.0, 180.0, 0.0, 18)
    yz(stone, pts + [(5.0, 30.0), (-5.0, 30.0)], tx - 4.5, tx + 4.5)               # over the great arch
    for fx in (-1, 1):
        band = arc(0.0, 24.0, 5.9, 180.0, 0.0, 18) + list(reversed(arc(0.0, 24.0, 5.0, 180.0, 0.0, 18)))
        yz(dark, band, tx + fx * 4.5, tx + fx * 4.95)                                # the archivolt
        box(dark, tx + fx * 4.5, -0.6, tx + fx * 5.05, 0.6, 28.4, 30.2)              # the keystone
        for sy in (-1, 1):
            box(dark, tx + fx * 4.5, sy * 5.0, tx + fx * 4.9, sy * 6.0, 23.4, 24.2)  # the imposts
    box(stone, tx - 4.5, -11.0, tx + 4.5, 11.0, 30.0, 34.0)
    box(dark, tx - 5.3, -11.8, tx + 5.3, 11.8, 34.0, 35.4)                          # the cornice
    box(stone, tx - 4.6, -11.2, tx + 4.6, 11.2, 35.4, 40.5)
    box(dark, tx - 5.0, -11.6, tx + 5.0, 11.6, 40.5, 41.6)
    for sy in (-1, 1):
        box(stone, tx - 3.0, sy * (CY - 0.9), tx + 3.0, sy * (CY + 0.9), 41.6, 43.0)  # the chains' saddles
        box(dark, tx - 1.2, sy * 9.2, tx + 1.2, sy * 10.8, 41.6, 44.2)              # the urn-like finials' bases
        q = P(tx, sy * 10.0, 45.0)
        blob_cloud(f'finial{s}{sy}', M['cbStoneDark'], [((q.x, q.y, q.z), 1.0 * S, 1.2)], subdivisions=2)


# ------------------------------------------------------------------ the chains and the rods
def chain_z(x, lower):
    ax = abs(x)
    if ax <= TX:
        z = 13.4 + (42.6 - 13.4) * (x / TX) ** 2
    else:
        t = (ax - TX) / (AB - TX)
        z = 42.6 + (12.6 - 42.6) * t - 10.0 * t * (1.0 - t)
    return z - (1.3 if lower else 0.0)


for sy in (-1, 1):
    for lower in (False, True):
        xs = [-AB + k * 4.5 for k in range(int(2 * AB / 4.5) + 1)]
        for xa, xb in zip(xs, xs[1:]):
            if abs((xa + xb) / 2) > TX - 4.0 and abs((xa + xb) / 2) < TX + 4.0:
                continue
            bar(f'chain{sy}{int(lower)}_{xa:.0f}', M['cbIron'], P(xa, sy * CY, chain_z(xa, lower)), P(xb, sy * CY, chain_z(xb, lower)), 0.9 * S)
            box(iron, xb - 0.4, sy * CY - 0.55, xb + 0.4, sy * CY + 0.55, chain_z(xb, lower) - 0.7, chain_z(xb, lower) + 0.7)
    x = -AB + 6.0
    while x < AB - 5.0:
        if abs(abs(x) - TX) > 6.0 and chain_z(x, True) - 12.4 > 0.8:
            bar(f'rod{sy}_{x:.0f}', M['cbIron'], P(x, sy * CY, 12.4), P(x, sy * CY, chain_z(x, True)), 0.3 * S)
        x += 3.6

# ------------------------------------------------------------------ the deck: road, girders, footways, railings, lamps
SPANS = [(-AB - 4.0, -TX - 4.5), (-TX + 4.5, TX - 4.5), (TX + 4.5, AB + 4.0)]
for x0, x1 in SPANS:
    box(road, x0, -4.8, x1, 4.8, 9.8, DECK)
    for sy in (-1, 1):
        box(iron, x0, sy * 4.8, x1, sy * 5.6, 9.4, 12.4)
        box(walk, x0, sy * 5.6, x1, sy * 8.4, 10.5, DECK)
        box(iron, x0, sy * 5.6, x1, sy * 8.4, 9.9, 10.5)
        box(iron, x0, sy * 8.2, x1, sy * 8.45, DECK, 12.2)
box(road, -TX - 4.5, -4.8, -TX + 4.5, 4.8, 10.6, DECK)
box(road, TX - 4.5, -4.8, TX + 4.5, 4.8, 10.6, DECK)
for s in (-1, 1):
    for sy in (-1, 1):
        box(walk, s * TX - 4.5, sy * 5.6, s * TX + 4.5, sy * 8.6, 10.6, DECK)
LAMPS = []
for x in [-117.0 + 19.5 * k for k in range(13)]:
    if abs(abs(x) - TX) < 8.0:
        continue
    for sy in (-1, 1):
        bar(f'lamp{sy}_{x:.0f}', M['cbIron'], P(x, sy * 8.33, 12.2), P(x, sy * 8.33, 16.8), 0.28 * S)
        q = P(x, sy * 8.33, 17.2)
        LAMPS.append(((q.x, q.y, q.z), 0.55 * S, 1.3))
blob_cloud('lanterns', M['cbIron'], LAMPS, subdivisions=1)

# ------------------------------------------------------------------ the abutments and the banks
LOW, UP = 5.0, 10.6
for s in (-1, 1):
    for sy in (-1, 1):
        box(stone, s * (AB - 4.0), sy * 4.8, s * (AB + 14.0), sy * 11.0, 4.0, 13.4)
        box(dark, s * (AB - 4.4), sy * 4.6, s * (AB + 14.4), sy * 11.4, 13.4, 14.0)
    box(road, s * (AB - 4.0), -4.8, s * (AB + 14.0), 4.8, 4.0, DECK)
    for xa, xb, z0, z1 in ((99.0, 101.0, -1.0, LOW + 0.9), (111.0, 113.0, LOW - 0.2, UP + 0.9)):
        ym = chord(xb)
        box(stone, s * xa, -ym, s * xb, ym, z0, z1)


def hgt(u, v):
    a = abs(u)
    h = LOW * sst(99.5, 100.5, a) + (UP - LOW) * sst(111.5, 112.5, a)
    return h * (1.0 - sst(RC - 2.6, RC - 0.4, math.hypot(u, v)))


def ground(x, y):
    return hgt(x / S, y / S) * S


def pick(z, nz, x, y):
    u, v = x / S, y / S
    a = abs(u)
    if a < 99.0:
        return 0
    if nz < 0.7:
        return 1
    if a < 112.0:
        return 2 if (102.5 < a < 109.5) else 3
    if abs(v) < 11.0:
        return 2
    return 4


terrain('ground', ground, [M['cbRiver'], M['cbStone'], M['cbRoad'], M['cbWalk'], M['lawn']], pick, rings=260, segs=900)
TREES = []
for k in range(260):
    u = rng.choice((-1, 1)) * rng.uniform(117.0, 146.0)
    v = rng.uniform(-100.0, 100.0)
    if abs(v) < 15.0 or math.hypot(u, v) > RC - 4.0 or (abs(u) < 141.0 and abs(v) < 13.0):
        continue
    q = P(u, v, UP + 4.5)
    TREES.append(((q.x, q.y, q.z), rng.uniform(2.6, 3.6) * S, 0.85))
blob_cloud('trees', M['leaf'], TREES[::2], subdivisions=2)
blob_cloud('treesDark', M['leafDark'], TREES[1::2], subdivisions=2)

# ------------------------------------------------------------------ traffic, the tram and the boat
cars = bmesh.new()


def vehicle(mat, x, y, L, W, H, z, along='x'):
    bm = bmesh.new()
    if along == 'x':
        box(bm, x - L / 2, y - W / 2, x + L / 2, y + W / 2, z + 0.3, z + H)
        box(cars, x - L / 2 + 0.3, y - W / 2 - 0.05, x + L / 2 - 0.3, y + W / 2 + 0.05, z + H * 0.55, z + H * 0.88)
    else:
        box(bm, x - W / 2, y - L / 2, x + W / 2, y + L / 2, z + 0.3, z + H)
        box(cars, x - W / 2 - 0.05, y - L / 2 + 0.3, x + W / 2 + 0.05, y + L / 2 - 0.3, z + H * 0.55, z + H * 0.88)
    finish(f'veh{len(bpy.data.objects)}', bm, mat, smooth_sides=False)


vehicle(M['cbBus'], -20.0, -2.4, 12.0, 2.5, 3.3, DECK)
vehicle(M['cbTaxi'], 18.0, 2.4, 4.6, 1.9, 1.5, DECK)
vehicle(M['cbTaxi'], -96.0, 2.4, 4.6, 1.9, 1.5, DECK)
vehicle(M['cbCar'][0], 44.0, -2.4, 4.4, 1.9, 1.5, DECK)
vehicle(M['cbCar'][1], -52.0, 2.4, 4.4, 1.9, 1.5, DECK)
vehicle(M['cbCar'][2], 96.0, -2.4, 4.4, 1.9, 1.5, DECK)
for k, y in enumerate((-30.0, -15.2)):                                  # the yellow tram on Pest's lower quay
    vehicle(M['cbTram'], 106.0, y, 14.2, 2.4, 3.4, LOW, along='y')
hull, boat = bmesh.new(), bmesh.new()
BX, BY = 30.0, -62.0
prism(hull, [(BX - 4.5, BY - 24.0), (BX + 4.5, BY - 24.0), (BX + 4.5, BY + 18.0), (BX, BY + 26.0), (BX - 4.5, BY + 18.0)], -0.6, 1.4)
prism(boat, [(BX - 4.3, BY - 23.6), (BX + 4.3, BY - 23.6), (BX + 4.3, BY + 17.8), (BX, BY + 25.4), (BX - 4.3, BY + 17.8)], 1.4, 2.0)
box(boat, BX - 3.4, BY - 20.0, BX + 3.4, BY + 14.0, 2.0, 4.6)
box(boat, BX - 3.7, BY - 20.4, BX + 3.7, BY + 14.4, 4.6, 4.9)
box(cars, BX - 3.45, BY - 19.0, BX + 3.45, BY + 13.0, 2.8, 4.0)
box(boat, BX - 2.2, BY + 6.0, BX + 2.2, BY + 11.0, 4.9, 6.6)
finish('hull', hull, M['cbHull'], smooth_sides=False)
finish('boat', boat, M['cbBoat'], smooth_sides=False)
finish('carglass', cars, M['cbGlass'], smooth_sides=False)
WAKE = []
for k in range(34):
    t = k / 34.0
    for side in (-1, 1):
        q = P(BX + side * (3.5 + t * 12.0) + rng.uniform(-0.6, 0.6), BY - 23.0 - t * 34.0, 0.12)
        WAKE.append(((q.x, q.y, q.z), rng.uniform(1.0, 1.7) * (1.0 - 0.5 * t) * S, 0.08))
    if k < 12:
        q = P(BX + rng.uniform(-2.5, 2.5), BY - 25.0 - k * 1.2, 0.12)
        WAKE.append(((q.x, q.y, q.z), rng.uniform(1.3, 2.0) * S, 0.08))
blob_cloud('wake', M['white'], WAKE, subdivisions=1)

SC = 1.75 * S / 0.075 * 1.5
for k in range(10):
    x = rng.uniform(-118.0, 118.0)
    if abs(abs(x) - TX) < 7.0:
        continue
    sy = rng.choice((-1, 1))
    q = P(x, sy * rng.uniform(6.3, 7.8), DECK)
    person(f'walker{k}', q.x, q.y, rng.choice((0.0, math.pi)), rng.choice(('red', 'white', 'blue', 'yellow', 'green')), scale=SC, z=q.z)

finish('stone', stone, M['cbStone'], smooth_sides=False)
finish('stoneDark', dark, M['cbStoneDark'], smooth_sides=False)
finish('ironwork', iron, M['cbIron'], smooth_sides=False)
finish('road', road, M['cbRoad'], smooth_sides=False)
finish('walk', walk, M['cbWalk'], smooth_sides=False)

R = Matrix.Rotation(math.radians(13.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('chain-bridge')

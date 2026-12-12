# The Walls of Ávila in the high-quality look (hq.py), laid out in metres: a corner of the Romanesque
# circuit in its brown granite, the walls running off the base both ways; their semicircular towers (the
# cubos) every twenty metres, the corner's bigger one, the battlements of square merlons with little
# pyramid caps along the walls and round the towers' tops; the Puerta del Alcázar's two great towers
# joined by the arch over the gate; inside, the old town's granite and whitewashed houses under red tiles;
# outside, the Plaza de Santa Teresa's paving before the gate, the dry
# meadow below the walls, and people.
# Run: blender -b --factory-startup -P avila.py -- avila-1024.png 1024 avila.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1090)
S = 0.019               # metres to the tile's units
M['granite'] = cavity(masonry('avilaGranite', '#b19f82', '#6f6352', scale=150, rough=0.85, vary='#a28f72'), 0.02, 0.4)
M['graniteDark'] = cavity(material('avilaGraniteDark', '#8f7f66', 0.85, vary='#7f705a', vary_scale=24, bump=0.2, bump_scale=200), 0.02, 0.45)
M['meadow'] = material('avilaMeadow', '#a4a167', 0.9, vary='#959257', vary_scale=10, bump=0.3, bump_scale=160)
M['plaza'] = cavity(ashlar('avilaPlaza', '#a49c8e', '#7c7569', '#ada597', 1.6, 1.0, S, rough=0.85), 0.02, 0.6)
M['streetA'] = material('avilaStreets', '#8d8578', 0.9, vary='#83796c', vary_scale=30, bump=0.2, bump_scale=200)
M['tileAv'] = cavity(banded(material('avilaTile', '#b25d3c', 0.7, vary='#9f5034', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 380.0, strength=0.3), 0.02, 0.5)
M['gateDark'] = material('avilaGateDark', '#2f2923', 0.9)
HOUSES = [cavity(material(f'avilaHouse{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=200), 0.015, 0.5)
          for k, c in enumerate(('#efe8da', '#c9b796', '#e6dcc7', '#b9a582', '#f2ece0'))]
bpy.data.objects['turf'].data.materials[0] = M['plaza']        # the plaza's paving to the base's edge; the meadow laid on it

Z0 = G + 0.004
WH = 12.0                # the walls' height to the walk
WT = 3.0                 # their thickness
FY, LX = -28.0, -40.0    # the front wall's line (y) and the left wall's (x)
RIM = (PLINTH_R - 0.012) / S


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def to_rim_x(y):
    return math.sqrt(max(0.0, RIM * RIM - y * y))


BEFORE = set(bpy.data.objects)
MER = bmesh.new()           # every merlon, one object
CAP = bmesh.new()           # their little pyramid caps


def merlon(c, a, w=1.3, d=0.9, h=1.6):
    bmesh.ops.create_cube(MER, size=1.0, matrix=Matrix.Translation(c + Vector((0, 0, h / 2 * S))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((w * S, d * S, h * S, 1)))
    bmesh.ops.create_cone(CAP, cap_ends=True, segments=4, radius1=w * 0.72 * S, radius2=0.0, depth=0.8 * S,
                          matrix=Matrix.Translation(c + Vector((0, 0, (h + 0.4) * S))) @ Matrix.Rotation(a + math.pi / 4, 4, 'Z'))


def wall(name, ax, ay, bx, by, out):
    """A stretch of curtain wall from (ax, ay) to (bx, by), its outer face towards `out`, merlons along it."""
    L = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    ux, uy = (bx - ax) / L, (by - ay) / L
    ox, oy = out
    cx, cy = (ax + bx) / 2 - ox * WT / 2, (ay + by) / 2 - oy * WT / 2
    box(name, M['granite'], P(cx, cy, (WH - 1.0) / 2), (L * S, WT * S, (WH + 1.0) * S) if abs(ux) > 0.5 else (WT * S, L * S, (WH + 1.0) * S), bevel=0.0003)
    box(name + 'Batter', M['graniteDark'], P(cx + ox * 0.5, cy + oy * 0.5, 0.6), ((L * S, (WT + 1.0) * S, 2.6 * S) if abs(ux) > 0.5 else ((WT + 1.0) * S, L * S, 2.6 * S)), bevel=0)
    n = int(L / 2.6)
    for k in range(n):
        d = (k + 0.5) * L / n
        merlon(P(ax + ux * d - ox * 0.45, ay + uy * d - oy * 0.45, WH), a)


def tower(name, x, y, r, h, out):
    """A cubo: a round tower on the wall's outer face, its battered foot, its band and merlons."""
    cylinder(name, M['granite'], r * S, (h + 1.0) * S, P(x, y, -1.0), segs=40)
    cylinder(name + 'Foot', M['graniteDark'], (r + 0.6) * S, 3.0 * S, P(x, y, -1.0), segs=40, r2=r * S)
    cylinder(name + 'Band', M['graniteDark'], (r + 0.25) * S, 0.7 * S, P(x, y, h - 1.4), segs=40)
    n = max(6, int(2 * math.pi * r / 2.7))
    for k in range(n):
        t = 2 * math.pi * k / n
        nx, ny = math.cos(t), math.sin(t)
        if nx * out[0] + ny * out[1] < -0.35:
            continue                                  # none on the side inside the town
        merlon(P(x + (r - 0.45) * nx, y + (r - 0.45) * ny, h), t + math.pi / 2)
    # an arrow slit on its face
    c = P(x + out[0] * (r + 0.02), y + out[1] * (r + 0.02), 0)
    TSL.append((c.x, c.y, Z0 + (h - 6.0) * S, 0.5 * S, 2.2 * S, out, 'rect'))


TSL = []
# ------------------------------------------------------------------ the front wall, the corner, the left wall, and their cubos
GX = 18.0                   # the Puerta del Alcázar's middle
xr = to_rim_x(FY)
wall('frontWallA', LX, FY, GX - 9.0, FY, (0, -1))
wall('frontWallB', GX + 9.0, FY, xr, FY, (0, -1))
yr = to_rim_x(LX)
wall('leftWall', LX, FY, LX, yr, (-1, 0))
tower('cornerTower', LX, FY, 7.0, WH + 4.0, (-0.71, -0.71))
for k, x in enumerate([x for x in range(-19, int(xr) - 4, 21) if abs(x - GX) > 16.0]):
    tower(f'frontCubo{k}', x, FY, 4.8, WH + 3.0, (0, -1))
for k, y in enumerate(range(-7, int(yr) - 4, 21)):
    tower(f'leftCubo{k}', LX, y, 4.8, WH + 3.0, (-1, 0))

# ------------------------------------------------------------------ the Puerta del Alcázar: two great towers, the arch and the gate between
for sx in (-1, 1):
    tower(f'gateTower{sx}', GX + sx * 9.0, FY - 1.5, 7.0, 20.0, (0, -1))
box('gateWall', M['granite'], P(GX, FY - 2.2, 11.0), (12.0 * S, 5.0 * S, 22.0 * S), bevel=0.0003)
box('gateBridgeBand', M['graniteDark'], P(GX, FY - 4.9, 13.4), (12.4 * S, 0.8 * S, 0.7 * S), bevel=0)
for k in range(4):
    merlon(P(GX - 4.5 + 3.0 * k, FY - 4.2, 22.0), 0.0)
windows('gatePassage', M['gateDark'], [(P(GX, FY - 4.72, 0).x, P(GX, FY - 4.72, 0).y, Z0, 5.2 * S, 8.4 * S, (0, -1), 'round')], depth=0.4 * S)
VOUS = bmesh.new()
for k in range(15):                                          # the arch's voussoirs round the gateway
    t = math.pi * k / 14
    c = P(GX + 3.3 * math.cos(t), FY - 4.75, 5.8 + 3.3 * math.sin(t))
    bmesh.ops.create_cube(VOUS, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(-t + math.pi / 2, 4, 'Y') @ Matrix.Diagonal((0.9 * S, 0.5 * S, 1.6 * S, 1)))
finish('voussoirs', VOUS, M['graniteDark'], smooth_sides=False)
windows('gateSlits', M['gateDark'], [(P(GX, FY - 4.72, 0).x, P(GX, FY - 4.72, 0).y, Z0 + 15.0 * S, 1.6 * S, 3.0 * S, (0, -1), 'round')], depth=0.4 * S)
windows('towerSlits', M['gateDark'], TSL, depth=0.3 * S)
finish('merlons', MER, M['granite'], smooth_sides=False)
finish('merlonCaps', CAP, M['graniteDark'], smooth_sides=False)

# ------------------------------------------------------------------ outside: the plaza before the gate, the road out; inside: the streets
# the meadow outside the walls, left of the plaza, to the base's edge
slab('meadow', M['meadow'], [(-200.0 * S, -200.0 * S), ((GX - 38.0) * S, -200.0 * S), ((GX - 38.0) * S, FY * S), (LX * S, FY * S), (LX * S, 200.0 * S), (-200.0 * S, 200.0 * S)], G - 0.083, G + 0.0015, margin=-0.0015)          # its cut face covers the base's edge below it
slab('town', M['streetA'], [((LX + 0.5) * S, (FY + 0.5) * S), (200.0 * S, (FY + 0.5) * S), (200.0 * S, 200.0 * S), ((LX + 0.5) * S, 200.0 * S)], Z0 - 0.003, Z0 - 0.0005, margin=0.012)

# ------------------------------------------------------------------ the old town's houses in their streets
HW = []
for gx in range(int(LX) + 11, 120, 14):
    for gy in range(int(FY) + 11, 120, 13):
        x, y = gx + rng.uniform(-2.5, 2.5), gy + rng.uniform(-2.5, 2.5)
        if math.hypot(x, y) > RIM - 9.0:
            continue
        if abs(x - GX) < 9.0 and y < FY + 22.0:
            continue                                      # the street in from the gate
        w, d, h = rng.uniform(10.0, 11.5), rng.uniform(9.0, 10.5), rng.choice((6.0, 7.0, 8.0, 9.0))
        mat = HOUSES[rng.randrange(len(HOUSES))]
        box(f'house{gx}_{gy}', mat, P(x, y, h / 2 - 0.5), (w * S, d * S, (h + 1.0) * S), bevel=0.0003)
        lathe(f'houseRoof{gx}_{gy}', M['tileAv'], [(1.0, 0.0), (0.0, 1.0)], (0, 0, 0), segs=4,
              matrix=Matrix.Translation(P(x, y, h - 0.05)) @ Matrix.Rotation(math.pi / 4, 4, 'Z') @ Matrix.Diagonal(((w * 0.74 + 0.6) * S, (d * 0.74 + 0.6) * S, 2.6 * S, 1)))
        for u in (-w / 4, w / 4):
            for fl in range(int(h / 3.2)):
                c = P(x + u, y - d / 2 - 0.03, 0)
                HW.append((c.x, c.y, Z0 + (1.2 + 3.2 * fl) * S, 1.2 * S, 1.8 * S, (0, -1), 'rect'))
            c = P(x - w / 2 - 0.03, y + u * 0.8, 0)
            HW.append((c.x, c.y, Z0 + 4.4 * S, 1.2 * S, 1.8 * S, (-1, 0), 'rect'))
glazed('houseWindows', HW, M['graniteDark'], depth=0.25 * S)

# ------------------------------------------------------------------ people in the plaza and along the walls
for j in range(16):
    x, y = GX + rng.uniform(-26.0, 40.0), FY - rng.uniform(8.0, 40.0)
    if math.hypot(x, y) > RIM - 6.0:
        continue
    c = P(x, y, 0.0)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[j % 6], z=c.z, scale=0.6)
for j in range(5):
    c = P(LX - rng.uniform(8.0, 22.0), rng.uniform(-20.0, 30.0), 0.0)
    person(f'w{j}', c.x, c.y, rng.random() * 6, ('blue', 'red', 'yellow')[j % 3], z=c.z, scale=0.6)

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('avila')

# The Cosmological Axis of Yogyakarta, in the high-quality look (hq.py, parts.py), laid out in metres and
# drawn together in one tile: at the back the Kraton, the sultan's palace, its great open pendopo on a white
# marble platform with rings of slender green columns on their stone bases and gold collars, under the
# tiered joglo roof, each tier's eave a green fascia with gold triangles, the ridge with its gold finials;
# in front the Kraton's white wall and its gateway under a little joglo roof, then the square with its two
# fenced banyan trees and the axis road running out to the Tugu, the white monument with its inscribed
# base, tapering shaft and golden spiral top, on its island at the crossroads. Merapi and the sea, the
# axis's two ends, are left out. The ground is one piece with the base.
# Run: blender -b --factory-startup -P yogyakarta.py -- yogyakarta-1024.png 1024 yogyakarta.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1756)
PL = Plan(0.062, origin=(0.0, 1.5))
S = PL.S

M['ygWhite'] = cavity(material('ygWhite', '#f1eee6', 0.7, vary='#e9e5dc', vary_scale=12, bump=0.05, bump_scale=220), 0.02, 0.55)
M['ygGreen'] = cavity(material('ygGreen', '#2f6b4a', 0.5, vary='#346f4e', vary_scale=14), 0.02, 0.55)
M['ygGold'] = material('ygGold', '#d4a82c', 0.35, vary='#dcb23a', vary_scale=20, metallic=0.6)
M['ygRoof'] = cavity(banded(material('ygRoof', '#4d5359', 0.7, vary='#465056', vary_scale=12, bump=0.1, bump_scale=200), 'Z',
                            0.314 / (0.32 * S), strength=0.35), 0.02, 0.5)                   # rows of shingles
M['ygMarble'] = ashlar('ygMarble', '#ece9e2', '#dcd8cf', '#e5e1d9', 1.2, 1.2, S)
M['ygUmpak'] = cavity(material('ygUmpak', '#6f706b', 0.6, vary='#676863', vary_scale=14), 0.02, 0.5)
M['ygCoping'] = cavity(material('ygCoping', '#9d9b94', 0.75), 0.02, 0.5)
M['ygPlaque'] = material('ygPlaque', '#3d4447', 0.4)
M['ygLeaf'] = material('ygLeaf', '#3d6e35', 0.8, vary='#477a3e', vary_scale=14, bump=0.3, bump_scale=160)
M['ygTrunk'] = material('ygTrunk', '#6b5a48', 0.9, vary='#5f4f3f', vary_scale=10, bump=0.4, bump_scale=120)
M['ygLamp'] = material('ygLamp', '#f3ead0', 0.3)
M['ygIron'] = material('ygIron', '#2b2f31', 0.45, metallic=0.5)

M['ygSand'] = material('ygSand', '#d9ceb3', 0.95, vary='#cfc3a6', vary_scale=40, bump=0.3, bump_scale=300)
M['ygRoad'] = material('ygRoad', '#5b5e63', 0.85, vary='#55585d', vary_scale=30, bump=0.2, bump_scale=300)
M['ygWalk'] = ashlar('ygWalk', '#c9c3b6', '#bdb7aa', '#c4beb1', 2.0, 1.0, S)
M['ygLawn'] = material('ygLawn', '#76a64b', 0.9, vary='#6a9a44', vary_scale=12, bump=0.3, bump_scale=200)
M['ygSoil'] = material('ygSoil', '#7a5f45', 0.95, vary='#86694d', vary_scale=12, bump=0.4, bump_scale=120)
M['ygSideSand'] = cavity(banded(material('ygSideSand', '#c9ac7d', 0.9, vary='#bc9f70', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['ygClay'] = banded(material('ygClay', '#a8825c', 0.92, vary='#9a7552', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

PC = 10.0                                        # the pendopo's middle, on the axis
FL = 1.2                                         # its floor
WY = -2.5                                        # the Kraton's front wall
WX = 19.5                                        # its side walls
WB = 12.0                                        # where they end
WH = 2.4                                         # their height, low so the pendopo shows over them
TY = -16.0                                       # the Tugu, at the crossroads
ROADW, CROSSW = 3.5, 3.5                         # half the widths of the axis road and the cross street


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the ground: the Kraton's sand, the square, the roads, the Tugu's island
def gh(X, Y):
    return 0.0


NAMES = ['ygSand', 'ygRoad', 'ygWalk', 'ygLawn', 'ygSoil', 'ygSideSand', 'ygClay']
SAND, ROAD, WALK, LAWN, SOIL, SIDESAND, CLAY = range(len(NAMES))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    r = math.hypot(X, Y - TY)
    if r < 4.0:
        return LAWN
    if abs(Y - TY) < CROSSW or abs(X) < ROADW and Y < WY - 1.5:
        return ROAD
    if abs(Y - TY) < CROSSW + 1.6 or abs(X) < ROADW + 2.0 and Y < WY - 1.5:
        return WALK
    return SAND


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SIDESAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
SPOTS = []


def square(cx, cy, hx, hy):
    return [(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)]


def frustum(role, lower, z0, upper, z1):
    """A roof tier between two rings of the same points, one inset from the other."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z1)) for x, y in upper], [bm.verts.new(PL.p(x, y, z0)) for x, y in lower])


def eave(cx, cy, hx, hy, z):
    """A tier's eave: the green fascia with gold triangles standing on it and a gold strip under it."""
    ring = square(cx, cy, hx, hy)
    K.band('green', ring, z - 0.5, z + 0.02, 0.08)
    K.band('gold', ring, z - 0.64, z - 0.48, 0.12)
    for (x, y, nx, ny, half) in ((cx, cy - hy - 0.08, 0.0, -1.0, hx), (cx, cy + hy + 0.08, 0.0, 1.0, hx),
                                 (cx - hx - 0.08, cy, -1.0, 0.0, hy), (cx + hx + 0.08, cy, 1.0, 0.0, hy)):
        n = int(2 * half / 0.9)
        for k in range(n):
            u = -half + (k + 0.5) * 2 * half / n
            K.relief('gold', x, y, nx, ny, -0.02, 0.04, [(u - 0.24, z - 0.44), (u + 0.24, z - 0.44), (u, z - 0.06)])


def finial(x, y, z, size):
    """A gold mustaka on a ridge."""
    lathe(f'finial{x:+.1f}{y:+.1f}', M['ygGold'], [(0.0, 0.0), (0.35 * size * S, 0.0), (0.4 * size * S, 0.3 * size * S), (0.2 * size * S, 0.6 * size * S),
                                                  (0.26 * size * S, 0.9 * size * S), (0.08 * size * S, 1.4 * size * S), (0.0, 1.8 * size * S)], PL.p(x, y, z), segs=16, smooth=True)


def joglo(cx, cy, tiers, ridge, rz):
    """A joglo roof: its tiers as (eave half widths, eave height, top half widths, top height), each a
    little above and over the one below, the ridge and its finials."""
    for (ex, ey, ez, tx, ty, tz) in tiers:
        frustum('roof', square(cx, cy, ex, ey), ez, square(cx, cy, tx, ty), tz)
        eave(cx, cy, ex, ey, ez)
    K.box('roof', cx - ridge - 0.25, cy - 0.22, cx + ridge + 0.25, cy + 0.22, rz - 0.2, rz + 0.22)
    for s in (-1, 1):
        finial(cx + s * (ridge + 0.2), cy, rz + 0.18, 1.0)
    finial(cx, cy, rz + 0.18, 0.7)


# ------------------------------------------------------------------ the pendopo: platform, steps, columns, beams, the joglo roof
K.box('white', -10.0, PC - 10.0, 10.0, PC + 10.0, -0.2, FL - 0.05)
K.box('marble', -9.9, PC - 9.9, 9.9, PC + 9.9, FL - 0.15, FL)
K.band('umpak', square(0.0, PC, 10.0, 10.0), -0.2, 0.25, 0.08)
for k in range(3):
    K.box('marble', -2.8 - 0.3 * k, PC - 10.0 - 0.45 * (k + 1), 2.8 + 0.3 * k, PC - 9.95, -0.2, FL - 0.3 * (k + 1) + 0.02)
RINGS = [(8.4, 6, 4.7), (5.4, 4, 7.0), (2.2, 2, 9.8)]           # the columns: half width of their ring, per side, top
for half, n, top in RINGS:
    pts = sorted({(round(-half + 2 * half * k / (n - 1), 3), round(s * half, 3)) for k in range(n) for s in (-1, 1)} |
                 {(round(s * half, 3), round(-half + 2 * half * k / (n - 1), 3)) for k in range(n) for s in (-1, 1)})
    for u, v in pts:
        x, y = u, PC + v
        K.box('umpak', x - 0.36, y - 0.36, x + 0.36, y + 0.36, FL - 0.05, FL + 0.38)
        K.box('green', x - 0.17, y - 0.17, x + 0.17, y + 0.17, FL + 0.3, top + 0.1)
        K.box('gold', x - 0.21, y - 0.21, x + 0.21, y + 0.21, FL + 0.38, FL + 0.85)
        K.box('gold', x - 0.21, y - 0.21, x + 0.21, y + 0.21, top - 0.75, top - 0.5)
    K.band('green', square(0.0, PC, half - 0.15, half - 0.15), top - 0.3, top + 0.15, 0.3)     # the beams on the ring's tops
K.box('white', -5.6, PC - 5.6, 5.6, PC + 5.6, 5.9, 7.1)                # the boards closing the steps between the tiers
K.box('white', -3.3, PC - 3.3, 3.3, PC + 3.3, 8.5, 9.9)
joglo(0.0, PC, [(9.6, 9.6, 4.6, 6.0, 6.0, 6.6), (7.0, 7.0, 7.0, 3.0, 3.0, 9.6), (4.4, 4.4, 9.8, 1.6, 0.1, 15.3)], 1.6, 15.3)

# ------------------------------------------------------------------ the Kraton's white walls and the gateway under its joglo roof
for x0, y0, x1, y1 in ((-WX, WY - 0.4, WX, WY + 0.4), (-WX - 0.4, WY - 0.4, -WX + 0.4, WB), (WX - 0.4, WY - 0.4, WX + 0.4, WB)):
    K.box('white', x0, y0, x1, y1, -0.2, WH)
    K.box('coping', x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, WH - 0.1, WH + 0.18)
    K.box('umpak', x0 - 0.08, y0 - 0.08, x1 + 0.08, y1 + 0.08, -0.2, 0.35)
for x, y in ((-WX, WY), (WX, WY), (-WX, WB), (WX, WB)):
    K.box('white', x - 0.65, y - 0.65, x + 0.65, y + 0.65, -0.2, WH + 0.7)
    K.box('coping', x - 0.8, y - 0.8, x + 0.8, y + 0.8, WH + 0.7, WH + 0.95)
    finial(x, y, WH + 0.9, 0.7)
for x in (-16.0, -12.5, -9.0, -5.8, 5.8, 9.0, 12.5, 16.0):
    K.relief('white', x, WY - 0.4, 0.0, -1.0, -0.1, 0.16, [(-0.35, 0.35), (0.35, 0.35), (0.35, WH - 0.15), (-0.35, WH - 0.15)])
K.box('white', -3.6, WY - 1.6, 3.6, WY + 1.4, -0.2, 5.0)
K.band('umpak', square(0.0, WY - 0.1, 3.6, 1.5), -0.2, 0.4, 0.08)
K.band('white', square(0.0, WY - 0.1, 3.6, 1.5), 4.4, 4.75, 0.2)
K.pilasters(-3.6, WY - 1.6, 3.6, WY - 1.6, 3, 0.4, 4.4, w=0.6, out=0.18, role='white')
K.opening('gold', 0.0, WY - 1.6, -0.1, 3.0, 3.85, 0.0, -1.0, 'arch', 0.24)
K.opening('green', 0.0, WY - 1.6, -0.1, 2.5, 3.6, 0.0, -1.0, 'arch', 0.32)
K.opening('gold', 0.0, WY - 1.6, 0.4, 0.12, 2.9, 0.0, -1.0, 'rect', 0.4)
for x in (-2.4, 2.4):
    K.opening('green', x, WY - 1.6, 2.6, 0.6, 1.0, 0.0, -1.0, 'arch', 0.3)
K.box('white', -4.25, WY - 2.35, 4.25, WY + 2.15, 4.62, 5.05)          # the soffit under the gateway's eaves
joglo(0.0, WY - 0.1, [(4.3, 2.3, 5.0, 1.7, 0.1, 7.9)], 1.7, 7.9)

# ------------------------------------------------------------------ the square: two banyans in their fences, lamps along the axis road


def banyan(x, y):
    """A banyan in its square white fence: a thick trunk with hanging roots and a broad dome of leaves."""
    cylinder(f'banyan{x:+.0f}', M['ygTrunk'], 0.65 * S, 3.6 * S, PL.p(x, y, -0.1), segs=10, r2=0.5 * S)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.4
        cylinder(f'root{x:+.0f}{k}', M['ygTrunk'], 0.1 * S, 3.8 * S, PL.p(x + 1.3 * math.cos(a), y + 1.3 * math.sin(a), -0.1), segs=6)
    K.blob('leaf', x, y, 5.4, 3.4, 0.6)
    for k in range(7):
        a = 2 * math.pi * k / 7 + rng.uniform(-0.2, 0.2)
        K.blob('leaf', x + 2.2 * math.cos(a), y + 2.2 * math.sin(a), 5.0 + rng.uniform(-0.3, 0.4), 1.7, 0.8)
    K.blob('leaf', x, y, 6.8, 2.0, 0.7)
    for s in (-1, 1):
        K.box('white', x - 2.8, y + s * 2.8 - 0.12, x + 2.8, y + s * 2.8 + 0.12, -0.1, 1.0)
        K.box('white', x + s * 2.8 - 0.12, y - 2.8, x + s * 2.8 + 0.12, y + 2.8, -0.1, 1.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('white', x + sx * 2.8 - 0.25, y + sy * 2.8 - 0.25, x + sx * 2.8 + 0.25, y + sy * 2.8 + 0.25, -0.1, 1.35)


for x in (-9.5, 9.5):
    banyan(x, -6.6)
for y in (-5.5, -10.0):
    for x in (-ROADW - 1.0, ROADW + 1.0):
        K.lamp(x, y, 4.8, 'iron')


def sawo(x, y):
    """A sawo kecik in the Kraton's yard: a short trunk and a round crown."""
    cylinder(f'sawo{x:+.0f}{y:+.0f}', M['ygTrunk'], 0.18 * S, 2.4 * S, PL.p(x, y, -0.1), segs=8)
    K.blob('leaf', x, y, 3.6, 1.9, 0.95)


for x in (-16.0, 16.0):
    for y in (1.2, 5.6, 10.0):
        sawo(x, y)
for x in (-17.5, 17.5):
    sawo(x, -7.5)

# ------------------------------------------------------------------ the Tugu: its island, inscribed base, tapering shaft and golden spiral
lathe('tuguKerb', M['ygWhite'], [(3.9 * S, -0.1 * S), (4.3 * S, -0.1 * S), (4.3 * S, 0.22 * S), (3.9 * S, 0.22 * S)], PL.p(0.0, TY, 0.0), segs=64)
K.box('coping', -2.0, TY - 2.0, 2.0, TY + 2.0, -0.1, 0.45)
K.box('white', -1.6, TY - 1.6, 1.6, TY + 1.6, 0.4, 3.0)
K.box('white', -1.8, TY - 1.8, 1.8, TY + 1.8, 2.95, 3.3)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    K.relief('plaque', nx * 1.6, TY + ny * 1.6, nx, ny, -0.05, 0.06, [(-0.9, 0.9), (0.9, 0.9), (0.9, 2.5), (-0.9, 2.5)])
    K.relief('gold', nx * 1.6, TY + ny * 1.6, nx, ny, -0.05, 0.03, [(-1.05, 0.75), (1.05, 0.75), (1.05, 2.65), (-1.05, 2.65)])
bm = K.bm('white')
add_prism(bm, [bm.verts.new(PL.p(x, y, 10.0)) for x, y in square(0.0, TY, 0.62, 0.62)], [bm.verts.new(PL.p(x, y, 3.25)) for x, y in square(0.0, TY, 1.05, 1.05)])
K.box('white', -1.08, TY - 1.08, 1.08, TY + 1.08, 3.8, 4.1)                 # mouldings round the shaft
K.box('gold', -0.95, TY - 0.95, 0.95, TY + 0.95, 6.3, 6.6)
K.box('white', -0.8, TY - 0.8, 0.8, TY + 0.8, 8.3, 8.55)
K.box('gold', -0.72, TY - 0.72, 0.72, TY + 0.72, 9.9, 10.25)
lathe('tuguSpiral', M['ygGold'], [(0.0, 0.0), (0.66 * S, 0.0), (0.88 * S, 0.4 * S), (0.84 * S, 0.9 * S), (0.58 * S, 1.1 * S), (0.7 * S, 1.5 * S),
                                  (0.46 * S, 1.7 * S), (0.56 * S, 2.1 * S), (0.34 * S, 2.3 * S), (0.42 * S, 2.7 * S), (0.22 * S, 2.9 * S),
                                  (0.28 * S, 3.3 * S), (0.12 * S, 3.5 * S), (0.14 * S, 4.0 * S), (0.0, 4.9 * S)], PL.p(0.0, TY, 10.2), segs=24)

SPOTS += [(-2.0, -7.0), (2.2, -10.0), (-5.0, -4.2), (4.8, -4.5), (-14.0, -6.0), (14.5, -9.0), (-5.0, -12.0), (5.5, -20.6), (-7.0, -20.8),
          (3.5, PC - 6.0, FL), (-4.0, PC - 7.5, FL), (6.5, PC - 2.0, FL), (-1.0, PC - 11.0, 0.3), (-12.8, 3.5), (12.5, 7.5), (9.0, -12.0), (-17.0, -4.8), (-13.0, -12.0)]
K.people(SPOTS, PL.people_scale(), seed=1756)
K.build({'white': M['ygWhite'], 'green': M['ygGreen'], 'gold': M['ygGold'], 'roof': M['ygRoof'], 'marble': M['ygMarble'], 'umpak': M['ygUmpak'],
         'coping': M['ygCoping'], 'plaque': M['ygPlaque'], 'leaf': M['ygLeaf'], 'lampGlass': M['ygLamp'], 'iron': M['ygIron']})
TURN = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('yogyakarta')

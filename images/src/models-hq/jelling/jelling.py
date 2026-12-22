# Jelling, Denmark, in the high-quality look (hq.py, parts.py), laid out in metres: the church between the
# royal mounds standing for the site. The little whitewashed church, its nave and lower chancel under grey
# lead, the west tower with its stepped gables; outside its south door the two rune stones, Harald
# Bluetooth's great three-sided stone and his father Gorm's smaller one; the churchyard's whitewashed wall
# with its tiled coping, gravel paths, lime trees; the slopes of the north and south mounds rising at
# the edges, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P jelling.py -- jelling-1024.png 1024 jelling.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5409)
PL = Plan(0.066, origin=(1.0, 0.0))
S = PL.S
M['jlWhite'] = material('jlWhite', '#f2efe8', 0.85, vary='#e8e4dc', vary_scale=9, bump=0.2, bump_scale=160)
M['jlLead'] = material('jlLead', '#6f7378', 0.6, vary='#666a6f', vary_scale=12, bump=0.2, bump_scale=120, metallic=0.3)
M['jlTile'] = banded(material('jlTile', '#a5523a', 0.75, vary='#954a34', vary_scale=9, bump=0.3, bump_scale=140), 'X', 1.0 / (0.3 * S), strength=0.35)
M['jlGranite'] = material('jlGranite', '#8f8a82', 0.85, vary='#7d7871', vary_scale=14, bump=0.6, bump_scale=150)
M['jlGrass'] = material('jlGrass', '#72a145', 0.9, vary='#679340', vary_scale=8, bump=0.3, bump_scale=240)
M['jlMound'] = material('jlMound', '#6b9a40', 0.9, vary='#62903b', vary_scale=6, bump=0.3, bump_scale=200)
M['jlGravel'] = material('jlGravel', '#c9bfae', 0.93, vary='#bdb3a1', vary_scale=24, bump=0.5, bump_scale=420)
M['jlLeaf'] = material('jlLeaf', '#4f8236', 0.85, vary='#47752f', vary_scale=10, bump=0.3, bump_scale=90)
Z0 = 0.05
RC = (PLINTH_R - 0.01) / S


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def gh(mx, my):
    """The ground in metres: the churchyard flat, the two mounds' slopes rising beyond it to north and south."""
    north = 8.0 * smooth((34.0 - math.hypot(mx - 4.0, my - 44.0)) / 18.0)
    south = 7.0 * smooth((32.0 - math.hypot(mx + 6.0, my + 42.0)) / 16.0)
    fade = smooth((RC - math.hypot(mx - PL.ox, my - PL.oy)) / 4.0)          # down to the churchyard's level at the rim
    return Z0 + (north + south) * fade


def on_path(mx, my):
    return (abs(my + 9.0) < 1.1 and -24.0 < mx < 22.0) or (abs(mx - 2.0) < 1.0 and -9.0 < my < -4.6)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z > (Z0 + 0.3) * S:
        return 1
    if on_path(mx, my):
        return 2
    return 0


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S, [M['jlGrass'], M['jlMound'], M['jlGravel']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the church: the nave, the chancel, the stepped-gable west tower
NX0, NX1, NY = -8.0, 8.0, 4.0
ZN = Z0 + 6.5
K.box('white', NX0, -NY, NX1, NY, Z0 - 0.3, ZN)
K.prism_x('lead', NX0, NX1 + 0.3, [(-NY - 0.45, ZN - 0.2), (NY + 0.45, ZN - 0.2), (0.0, ZN + 5.0)])
CX1, CY = 14.5, 3.2
K.box('white', NX1, -CY, CX1, CY, Z0 - 0.3, Z0 + 5.4)
K.prism_x('lead', NX1, CX1 + 0.3, [(-CY - 0.4, Z0 + 5.2), (CY + 0.4, Z0 + 5.2), (0.0, Z0 + 9.2)])
K.prism_x('white', CX1 - 0.3, CX1, [(-CY, Z0 + 5.4), (CY, Z0 + 5.4), (0.0, Z0 + 9.3)])
K.prism_x('white', NX1 - 0.2, NX1 + 0.1, [(-NY, ZN), (NY, ZN), (0.0, ZN + 5.2)])
for x in (-4.5, 0.5, 4.8):
    K.opening('shade', x, -NY, Z0 + 3.6, 0.8, 1.7, 0.0, -1.0, 'round', 0.4)
K.opening('shade', 11.3, -CY, Z0 + 2.9, 0.7, 1.4, 0.0, -1.0, 'round', 0.4)
K.opening('door', -1.8, -NY, Z0, 1.5, 2.6, 0.0, -1.0, 'round', 0.4)
K.box('white', -3.3, -NY - 2.6, -0.3, -NY, Z0 - 0.3, Z0 + 3.2)                       # the south porch
K.prism_y('lead', -NY - 2.8, -NY + 0.2, [(-3.6, Z0 + 3.0), (0.0, Z0 + 3.0), (-1.8, Z0 + 5.0)])
K.prism_y('white', -NY - 2.6, -NY - 2.4, [(-3.3, Z0 + 3.2), (-0.3, Z0 + 3.2), (-1.8, Z0 + 5.0)])
K.opening('door', -1.8, -NY - 2.6, Z0, 1.2, 2.2, 0.0, -1.0, 'round', 0.3)
TX0, TX1, TY = -14.5, NX0, 3.4
ZT = Z0 + 15.0
K.box('white', TX0, -TY, TX1 + 0.2, TY, Z0 - 0.3, ZT)
K.prism_y('lead', -TY + 0.3, TY - 0.3, [(TX0 + 0.2, ZT), (TX1, ZT), ((TX0 + TX1) / 2, ZT + 4.2)])
for side in (-1, 1):                                      # the stepped gables, to north and south
    y0, y1 = (TY - 0.5, TY + 0.05) if side > 0 else (-TY - 0.05, -TY + 0.5)
    for k in range(6):
        w = (TX1 - TX0) / 2 * (1.0 - k / 6)
        cx = (TX0 + TX1) / 2
        K.box('white', cx - w, y0, cx + w, y1, ZT + 0.75 * k - 0.05, ZT + 0.75 * (k + 1))
        K.box('tile', cx - w - 0.05, y0 - 0.05, cx - w + 0.55, y1 + 0.05, ZT + 0.75 * (k + 1), ZT + 0.75 * (k + 1) + 0.12)
        K.box('tile', cx + w - 0.55, y0 - 0.05, cx + w + 0.05, y1 + 0.05, ZT + 0.75 * (k + 1), ZT + 0.75 * (k + 1) + 0.12)
    K.opening('shade', (TX0 + TX1) / 2 - 0.8, side * TY, ZT - 3.0, 0.6, 1.3, 0.0, side, 'round', 0.4)
    K.opening('shade', (TX0 + TX1) / 2 + 0.8, side * TY, ZT - 3.0, 0.6, 1.3, 0.0, side, 'round', 0.4)
K.opening('shade', TX0, 0.0, ZT - 3.0, 0.6, 1.3, -1.0, 0.0, 'round', 0.4)
K.opening('shade', TX0, 0.0, Z0 + 5.0, 0.5, 1.0, -1.0, 0.0, 'round', 0.3)

# ------------------------------------------------------------------ the rune stones by the south door
lathe('haraldStone', M['jlGranite'], [(1.75 * S, 0.0), (1.68 * S, 1.7 * S), (1.2 * S, 3.1 * S), (0.42 * S, 3.6 * S), (0.0, 3.7 * S)], PL.p(1.8, -10.6, Z0 - 0.2), segs=3, smooth=False)
lathe('gormStone', M['jlGranite'], [(0.8 * S, 0.0), (0.72 * S, 1.3 * S), (0.42 * S, 2.05 * S), (0.0, 2.2 * S)], PL.p(6.8, -10.4, Z0 - 0.2), segs=5, smooth=False)
K.box('gravel', 0.0, -12.2, 8.4, -9.4, Z0 - 0.2, Z0 + 0.06)

# ------------------------------------------------------------------ the churchyard wall, its tiled coping, the gate; lime trees, people
WALL = [(-17.5, -13.0), (18.5, -13.0), (18.5, 10.0), (-17.5, 10.0)]
for (x0, y0), (x1, y1) in zip(WALL, WALL[1:] + WALL[:1]):
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(L / 2.0))
    a = math.atan2(y1 - y0, x1 - x0)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        if abs(y + 13.0) < 0.1 and abs(x - 2.0) < 1.6:
            continue
        z = gh(x, y)
        K.turned_box('white', x, y, L / n + 0.02, 0.6, z - 0.3, z + 1.2, a)
        K.turned_box('tile', x, y, L / n + 0.02, 0.8, z + 1.2, z + 1.42, a)
for k, (x, y) in enumerate(((-15.0, -6.0), (15.8, -6.5), (-14.2, 6.0), (15.0, 6.5))):
    p = PL.p(x, y, Z0)
    tree(f'lime{k}', p.x, p.y, h=0.62, r=0.24, z=p.z, mat='jlLeaf')
K.people([(1.0, -12.6, Z0), (3.4, -9.6, Z0), (5.2, -11.6, Z0), (-6.0, -9.0, Z0), (10.0, -8.8, Z0)], PL.people_scale() * 0.8, seed=5409)
K.build({'white': M['jlWhite'], 'lead': M['jlLead'], 'tile': M['jlTile'], 'gravel': M['jlGravel'], 'door': M['door'], 'shade': M['shadow'],
         'glass': M['shadow'], 'trim': M['jlWhite']})

# turned so the south side, its porch and the rune stones face the camera, the tower to the left
R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('jelling')

# The Church of Peace in Świdnica in the high-quality look (hq.py, parts.py), laid out in metres: the
# Lutheran church of 1656-57, built of timber and clay on a Latin cross; every wall a frame of dark posts,
# rails and braces over pale infill, with rows of small windows on its three storeys; the gables framed
# alike; the steep tiled roofs over the nave and the arms with their dormers; the porches and the sacristy
# leaning against it under their own roofs; the bell tower standing apart, framed alike, its bell roof and
# lantern; the graveyard round it with its paths, gravestones, trees and people.
# Run: blender -b --factory-startup -P churches-of-peace.py -- churches-of-peace-1024.png 1024 churches-of-peace.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1001)
PL = Plan(0.041, origin=(0.0, -2.0))
S = PL.S
M['cpInfill'] = cavity(material('cpInfill', '#efe6d2', 0.8, vary='#e5dbc5', vary_scale=14, bump=0.06, bump_scale=160), 0.02, 0.45)
M['cpTimber'] = cavity(material('cpTimber', '#4a3224', 0.7, vary='#3f2a1e', vary_scale=40, bump=0.15, bump_scale=300), 0.02, 0.45)
M['cpRoof'] = banded(material('cpRoof', '#9c4f35', 0.75, vary='#8c452e', vary_scale=12), 'Z', 150.0, strength=0.3)
M['cpGravel'] = material('cpGravel', '#d8ccb3', 0.95, vary='#ccbfa4', vary_scale=60, bump=0.15, bump_scale=400)
M['cpGrave'] = cavity(material('cpGrave', '#9f9a91', 0.8, vary='#918c83', vary_scale=20, bump=0.2, bump_scale=200), 0.02, 0.5)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

WH, RIDGE = 13.0, 24.0                                                                           # the eaves and the ridge
RAILS = (0.5, 4.6, 8.8, WH)


def frame(x0, y0, x1, y1, z0, z1, rails, spacing=1.6, windows=True):
    """A timber frame on a wall from (x0, y0) to (x1, y1), its outside to the right: posts, rails,
    braces in the end panels and every third, and a small window in the other panels of each storey."""
    length = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / length, -(x1 - x0) / length
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    n = max(1, int(round(length / spacing)))
    us = [-length / 2 + length * k / n for k in range(n + 1)]
    for u in us:
        K.relief('timber', mx, my, nx, ny, -0.2, 0.12, [(u - 0.15, z0), (u + 0.15, z0), (u + 0.15, z1), (u - 0.15, z1)])
    for z in rails:
        K.relief('timber', mx, my, nx, ny, -0.2, 0.14, [(-length / 2, z - 0.14), (length / 2, z - 0.14), (length / 2, z + 0.14), (-length / 2, z + 0.14)])
    for k in range(n):
        ua, ub = us[k], us[k + 1]
        for za, zb in zip(rails, rails[1:]):
            if k in (0, n - 1) or k % 3 == 1:
                zl, zh = (za, zb) if k < n / 2 else (zb, za)
                K.relief('timber', mx, my, nx, ny, -0.2, 0.1, [(ua, zl), (ua + 0.36, zl), (ub, zh), (ub - 0.36, zh)])
            elif windows:
                K.window(mx - ny * (ua + ub) / 2, my + nx * (ua + ub) / 2, za + 1.0, 0.9, min(1.6, zb - za - 1.6), nx, ny,
                         frame='timber', glass='glass', sill=False, bars=True, depth=0.3)


def gable(x0, y0, x1, y1, z, ridge):
    """A framed gable: the infill triangle with its posts and collar."""
    length = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / length, -(x1 - x0) / length
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    K.relief('infill', mx, my, nx, ny, -0.3, 0.06, [(-length / 2, z), (length / 2, z), (0.0, ridge)])
    rise = ridge - z
    for u in (-length / 4, 0.0, length / 4):
        top = ridge - rise * abs(u) / (length / 2)
        K.relief('timber', mx, my, nx, ny, -0.3, 0.16, [(u - 0.15, z), (u + 0.15, z), (u + 0.15, top - 0.2), (u - 0.15, top - 0.2)])
    zc = z + rise * 0.45
    half = length / 2 * (1 - 0.45)
    K.relief('timber', mx, my, nx, ny, -0.3, 0.17, [(-half, zc - 0.14), (half, zc - 0.14), (half, zc + 0.14), (-half, zc + 0.14)])
    for s in (-1, 1):
        K.relief('timber', mx, my, nx, ny, -0.3, 0.18, [(s * length / 2, z), (s * (length / 2 - 0.45), z), (0.0, ridge - 0.45), (0.0, ridge)])
    for u in (-length / 8, length / 8):
        K.window(mx - ny * u, my + nx * u, z + 1.2, 0.8, 1.4, nx, ny, frame='timber', glass='glass', sill=False, depth=0.3)


def wing(x0, y0, x1, y1, h, ridge, along):
    """A framed block under a gabled roof: `along` 'x' or 'y' is its ridge's way."""
    K.box('infill', x0, y0, x1, y1, -0.2, h)
    rails = (0.5, h / 2, h)
    for ax, ay, bx, by in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        frame(ax, ay, bx, by, 0.0, h, rails)
    if along == 'x':
        K.prism_x('roof', x0, x1, [(y0 - 0.5, h - 0.1), (y1 + 0.5, h - 0.1), ((y0 + y1) / 2, ridge)])
        gable(x0, y1, x0, y0, h, ridge)
        gable(x1, y0, x1, y1, h, ridge)
    else:
        K.prism_y('roof', y0, y1, [(x0 - 0.5, h - 0.1), (x1 + 0.5, h - 0.1), ((x0 + x1) / 2, ridge)])
        gable(x0, y0, x1, y0, h, ridge)
        gable(x1, y1, x0, y1, h, ridge)


# ------------------------------------------------------------------ the cross: nave and arms
NX0, NX1, NY = -22.0, 22.0, 9.5
TX0, TX1, TY = 3.0, 17.0, 16.0
K.box('infill', NX0, -NY, NX1, NY, -0.2, WH)
K.box('infill', TX0, -TY, TX1, TY, -0.2, WH)
K.prism_x('roof', NX0, NX1, [(-NY - 0.6, WH - 0.1), (NY + 0.6, WH - 0.1), (0.0, RIDGE)])
K.prism_y('roof', -TY, TY, [(TX0 - 0.6, WH - 0.1), (TX1 + 0.6, WH - 0.1), ((TX0 + TX1) / 2, RIDGE)])
OUTLINE = [(NX0, -NY), (TX0, -NY), (TX0, -TY), (TX1, -TY), (TX1, -NY), (NX1, -NY), (NX1, NY), (TX1, NY), (TX1, TY), (TX0, TY), (TX0, NY), (NX0, NY)]
for (ax, ay), (bx, by) in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]):
    frame(ax, ay, bx, by, 0.0, WH, RAILS)
K.plinth('grave', OUTLINE, h=0.5, out=0.2)
gable(NX0, NY, NX0, -NY, WH, RIDGE)
gable(NX1, -NY, NX1, NY, WH, RIDGE)
gable(TX0, -TY, TX1, -TY, WH, RIDGE)
gable(TX1, TY, TX0, TY, WH, RIDGE)
for x in (-17.0, -11.0, -5.0, 19.5):                                                           # dormers on the nave's and arms' roofs
    K.dormer(x, -NY + 2.6, WH + 3.0, 1.2, 1.4, 0.0, -1.0, wall='infill', roof='roof', glass='glass', out=1.2)
K.dormer(TX0 + 2.6, -11.0, WH + 3.0, 1.2, 1.4, -1.0, 0.0, wall='infill', roof='roof', glass='glass', out=1.2)

# ------------------------------------------------------------------ the porches and the sacristy
wing(NX0 - 5.0, -4.0, NX0, 4.0, 7.0, 11.5, 'x')
wing(TX0 + 2.0, -TY - 5.0, TX1 - 2.0, -TY, 7.0, 11.5, 'y')
wing(-14.0, -NY - 4.5, -6.0, -NY, 6.0, 9.6, 'y')
wing(NX1, -4.5, NX1 + 4.5, 4.5, 6.5, 10.5, 'x')

# ------------------------------------------------------------------ the bell tower, apart
BX, BY, BW, BH = -25.0, 15.0, 3.2, 17.0
K.box('infill', BX - BW, BY - BW, BX + BW, BY + BW, -0.2, BH)
for ax, ay, bx, by in ((BX - BW, BY - BW, BX + BW, BY - BW), (BX + BW, BY - BW, BX + BW, BY + BW), (BX + BW, BY + BW, BX - BW, BY + BW), (BX - BW, BY + BW, BX - BW, BY - BW)):
    frame(ax, ay, bx, by, 0.0, BH, (0.5, 5.8, 11.4, BH), spacing=1.6, windows=False)
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    K.opening('dark', (ax + bx) / 2, (ay + by) / 2, 12.6, 1.2, 2.4, nx, ny, 'round', 0.5)
lathe('bellRoof', M['cpRoof'], [(r * S, z * S) for r, z in ((4.0, 0.0), (3.9, 0.4), (3.0, 1.6), (1.4, 2.8), (1.0, 3.6), (1.2, 4.2), (0.9, 4.6))], PL.p(BX, BY, BH - 0.1), segs=8)
lathe('bellLantern', M['cpInfill'], [(0.9 * S, 0.0), (0.9 * S, 1.6 * S), (1.1 * S, 1.6 * S), (0.0, 1.8 * S)], PL.p(BX, BY, BH + 4.5), segs=8)
lathe('bellSpire', M['cpRoof'], [(1.1 * S, 0.0), (0.5 * S, 0.8 * S), (0.1 * S, 2.6 * S)], PL.p(BX, BY, BH + 6.3), segs=8, smooth=True)
cylinder('bellCross', M['iron'], 0.07 * S, 1.6 * S, PL.p(BX, BY, BH + 8.8), segs=6)

# ------------------------------------------------------------------ the graveyard: paths, gravestones, trees and people
slab('pathWest', M['cpGravel'], [PL.xy(x, y) for x, y in ((-50.0, -2.0), (NX0 - 5.0, -2.0), (NX0 - 5.0, 2.0), (-50.0, 2.0))], G - 0.003, G, margin=0.005)
slab('pathSouth', M['cpGravel'], [PL.xy(x, y) for x, y in ((8.0, -50.0), (12.0, -50.0), (12.0, -TY - 5.0), (8.0, -TY - 5.0))], G - 0.003, G, margin=0.005)
slab('pathRound', M['cpGravel'], [PL.xy(x, y) for x, y in ((-30.0, -NY - 7.5), (25.0, -NY - 7.5), (25.0, -NY - 5.5), (-30.0, -NY - 5.5))], G - 0.003, G, margin=0.005)
def on_the_way(x, y):
    """Whether a gravestone at (x, y) would stand off the base, on the church or a path."""
    near_church = -28.0 < x < 26.0 and -TY - 6.5 < y < TY + 1.5
    on_west_path = abs(y) < 2.5 and x < NX0
    on_south_path = 7.0 < x < 13.0 and y < -TY
    return PL.r(x, y) > PL.reach - 3.0 or near_church or on_west_path or on_south_path


for k in range(46):
    x, y = rng.uniform(-30.0, 28.0), rng.uniform(-30.0, 26.0)
    if on_the_way(x, y):
        continue
    a = rng.uniform(-0.2, 0.2)
    K.turned_box('grave', x, y, 0.9, 0.25, -0.2, rng.uniform(0.8, 1.3), a)
for x, y in ((-30.0, -10.0), (24.0, -20.0), (27.0, 12.0), (-14.0, 24.0), (8.0, 26.0)):
    if PL.r(x, y) < PL.reach - 4.0:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(9.0, 11.0) * S, r=3.4 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-24.0, 20.0), rng.uniform(-NY - 7.2, -NY - 5.8)) for _ in range(8)] + [(rng.uniform(8.5, 11.5), rng.uniform(-30.0, -22.0)) for _ in range(3)],
         PL.people_scale(), seed=1001)

K.build({'infill': M['cpInfill'], 'timber': M['cpTimber'], 'roof': M['cpRoof'], 'grave': M['cpGrave'], 'glass': M['window'], 'dark': M['shadow'],
         'shade': M['shadow'], 'door': M['door'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('churches-of-peace')

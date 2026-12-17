# The Monastery of St Thaddeus, Qara Kelisa, in the high-quality look (hq.py, parts.py), laid out in metres:
# the Black Church, its older eastern church of dark stone with the drum banded black and white under its
# cone, and the pale sandstone church of the 1810s built on to its west: the west front with its portal in
# carved orders, the bands of carved panels, crosses and saints over it, the little open belfry on its gable,
# its own tall twelve-sided drum with a blind arcade and narrow windows under a cone; the side walls with
# pilasters, carved hoods and cross-stones; the fortified enclosure round it, its walls with walkways and
# merlons, the round towers at the corners, the gatehouse, the monks' rooms along its inside; the yard,
# the dry hills' grass outside, a few trees, and people.
# Run: blender -b --factory-startup -P st-thaddeus.py -- st-thaddeus-1024.png 1024 st-thaddeus.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(1811)
PL = Plan(0.0465, origin=(0.0, -1.5))
S = PL.S
M['stBlack'] = cavity(ashlar('stBlack', '#4f4945', '#6a635d', '#45403c', 1.1, 0.5, S), 0.02, 0.5)
M['stPale'] = cavity(ashlar('stPale', '#dcc8a4', '#cbb692', '#d2bd98', 1.1, 0.5, S), 0.02, 0.45)
M['stCarve'] = cavity(material('stCarve', '#e4d3b2', 0.8, vary='#d9c6a2', vary_scale=40, bump=0.25, bump_scale=500), 0.03, 0.4)
M['stStripe'] = striped('stStripe', ('#47423e', '#47423e', '#e3d8c3'), 'Z', 0.314 / (1.2 * S), rough=0.8)
M['stRecess'] = material('stRecess', '#8f7c62', 0.9)
M['stRoof'] = banded(material('stRoof', '#7b736b', 0.8, vary='#6e665e', vary_scale=12), 'Z', 1.0 / (0.4 * S), strength=0.35)
M['stWall'] = cavity(ashlar('stWall', '#b49c7c', '#a68e6f', '#a88f70', 1.0, 0.5, S), 0.02, 0.45)
M['stYard'] = material('stYard', '#cdbb98', 0.95, vary='#c0ad89', vary_scale=40, bump=0.2, bump_scale=400)
M['stHill'] = material('stHill', '#b9ae70', 0.9, vary='#a9a462', vary_scale=7, bump=0.3, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['stHill']
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def window(x, y, z, nx, ny, w=0.6, h=2.2, hood='trim'):
    """A narrow arched window under a carved hood."""
    K.opening('dark', x, y, z, w, h, nx, ny, 'round', 0.4)
    K.relief(hood, x, y, nx, ny, -0.1, 0.25, [(u, z - 0.2 + zz) for u, zz in Kit.arch_band(w + 0.9, h + 0.5, w + 0.3, h + 0.25, 'round')])


def cross(role, x, y, nx, ny, z, size, d=0.12):
    """A carved cross with flared arms, standing out from a wall."""
    a, b = size * 0.16, size * 0.5
    K.relief(role, x, y, nx, ny, -0.05, d, [(-a, z - b), (a, z - b), (a, z - a), (b, z - a), (b, z + a), (a, z + a), (a, z + b * 1.3), (-a, z + b * 1.3),
                                             (-a, z + a), (-b, z + a), (-b, z - a), (-a, z - a)])


def gable_y(y0, y1, x0, x1, h, ridge, wall, over=0.4):
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    K.prism_y(wall, y0, y1, [(x0, h - 0.05), (x1, h - 0.05), (cx, ridge - 0.25)])
    K.prism_y('roof', y0 - over, y1 + over, [(cx - hw - 0.5, h - 0.2), (cx, ridge), (cx + hw + 0.5, h - 0.2), (cx + hw + 0.5, h - 0.45), (cx, ridge - 0.25), (cx - hw - 0.5, h - 0.45)])


def drum(cx, cy, r, z0, z1, n, rise, role, arcade=True):
    """A drum of n sides, a blind arcade on its faces and windows in every other arch, under its cone."""
    pts = [(cx + r * math.cos(math.pi / n + k * 2 * math.pi / n), cy + r * math.sin(math.pi / n + k * 2 * math.pi / n)) for k in range(n)]
    K.solid(role, pts, z0, z1)
    K.band('trim', pts, z1 - 0.4, z1, 0.3)
    K.band('trim', pts, z0, z0 + 0.4, 0.2)
    rin, side = r * math.cos(math.pi / n), 2 * r * math.sin(math.pi / n)
    wh = z1 - z0 - 1.6
    for k in range(n):
        a = k * 2 * math.pi / n
        c, s_ = math.cos(a), math.sin(a)
        x, y = cx + rin * c, cy + rin * s_
        if arcade:
            K.opening('recess', x, y, z0 + 0.7, side - 0.45, wh, c, s_, 'round', 0.08)
            K.relief('trim', x, y, c, s_, -0.1, 0.14, [(u, z0 + 0.7 + zz) for u, zz in Kit.arch_band(side - 0.12, wh + 0.15, side - 0.45, wh, 'round')])
        if k % 2 == 1:
            K.opening('dark', x, y, z0 + 1.5, 0.4, wh * 0.55, c, s_, 'round', 0.3)
    K.polygon_roof('roof', [(cx + (r + 0.45) * math.cos(math.pi / n + k * 2 * math.pi / n), cy + (r + 0.45) * math.sin(math.pi / n + k * 2 * math.pi / n)) for k in range(n)],
                   (cx, cy, z1 + rise), z1 - 0.05)
    K.spire(cx, cy, z1 + rise - 0.1, 0.05, 1.3, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name=f'cross{cx:.0f}{cy:.0f}')


# ------------------------------------------------------------------ the western church, of pale sandstone
WX, WY0, WY1, WH = 8.0, -16.0, 2.0, 11.0
K.box('pale', -WX, WY0, WX, WY1, -0.2, WH)
K.plinth('carve', rect(-WX, WY0, WX, WY1), h=0.9, out=0.3)
K.cornice('carve', rect(-WX, WY0, WX, WY1), WH, out=0.5, h=0.75)
K.string_course('carve', rect(-WX, WY0, WX, WY1), 6.0, out=0.18, h=0.3)
gable_y(WY0, WY1, -WX, WX, WH, WH + 4.6, 'pale')
K.relief('carve', 0.0, WY0, 0.0, -1.0, -0.1, 0.25, [(-WX - 0.3, WH - 0.1), (-WX, WH - 0.4), (0.0, WH + 4.3), (WX, WH - 0.4), (WX + 0.3, WH - 0.1), (0.0, WH + 4.75)])
K.portal(0.0, WY0, 0.0, 2.0, 3.6, 0.0, -1.0, orders=3, shape='round', frame='carve', inner='recess', step=0.35)
K.relief('carve', 0.0, WY0, 0.0, -1.0, -0.1, 1.0, [(-2.6, 5.1), (2.6, 5.1), (2.6, 5.5), (-2.6, 5.5)])
for k in range(7):                                                                                # the carved panels: saints, angels and crosses
    u = -WX + 1.2 + k * (2 * WX - 2.4) / 6
    if abs(u) < 1.5:
        cross('carve', u, WY0, 0.0, -1.0, 8.0, 1.6, 0.3)
        continue
    K.relief('carve', u, WY0, 0.0, -1.0, -0.1, 0.18, [(-0.85, 6.8), (0.85, 6.8), (0.85, 9.4), (-0.85, 9.4)])
    K.opening('recess', u, WY0, 7.0, 1.3, 2.1, 0.0, -1.0, 'round', 0.32)
    K.blob('carve', u, WY0 - 0.25, 7.9, 0.4, 1.8)
    K.blob('carve', u, WY0 - 0.25, 8.75, 0.26, 1.0)
window(0.0, WY0, WH + 0.6, 0.0, -1.0, 0.6, 2.0, hood='carve')
for x in (-5.2, 5.2):
    window(x, WY0, 2.4, 0.0, -1.0, 0.6, 2.0, hood='carve')
K.pilasters(-WX, WY0 + 0.6, -WX, WY1 - 0.6, 4, 0.0, WH - 0.8, w=0.8, out=0.3, role='carve')
K.pilasters(WX, WY1 - 0.6, WX, WY0 + 0.6, 4, 0.0, WH - 0.8, w=0.8, out=0.3, role='carve')
for y in (-12.5, -7.0, -1.5):
    window(-WX, y, 6.8, -1.0, 0.0, 0.6, 2.4, hood='carve')
    window(WX, y, 6.8, 1.0, 0.0, 0.6, 2.4, hood='carve')
    cross('carve', -WX, y, -1.0, 0.0, 3.4, 1.2, 0.2)
K.portal(-WX, -7.0, 0.0, 1.6, 3.0, -1.0, 0.0, orders=2, shape='round', frame='carve', inner='recess', step=0.3)
# the west church's tall drum, and the little belfry on its gable
K.box('pale', -4.2, -11.2, 4.2, -3.0, WH, WH + 2.2)
K.cornice('carve', rect(-4.2, -11.2, 4.2, -3.0), WH + 2.2, out=0.3, h=0.45)
drum(0.0, -7.1, 4.0, WH + 2.0, WH + 9.0, 12, 5.0, 'pale')
BX, BY, BZ = 0.0, WY0 + 1.2, WH + 3.6
lathe('belfryFloor', M['stCarve'], [(1.9 * S, 0.0), (1.9 * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(BX, BY, BZ - 0.3), segs=24)
for k in range(8):
    a = k * math.pi / 4
    column(f'belfryCol{k}', M['stCarve'], *PL.xy(BX + 1.5 * math.cos(a), BY + 1.5 * math.sin(a)), PL.p(0, 0, BZ).z, 2.4 * S, 0.17 * S, cap_mat=M['stCarve'], segs=10)
lathe('belfryRing', M['stCarve'], [(1.95 * S, 0.0), (1.95 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(BX, BY, BZ + 2.4), segs=24)
K.polygon_roof('roof', [(BX + 2.2 * math.cos(math.pi / 8 + k * math.pi / 4), BY + 2.2 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], (BX, BY, BZ + 5.2), BZ + 2.75)
K.spire(BX, BY, BZ + 5.1, 0.05, 1.2, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='belfryCross')

# ------------------------------------------------------------------ the eastern church, of dark stone, and its banded drum
EX, EY0, EY1, EH = 6.0, 2.0, 15.0, 9.0
K.box('black', -EX, EY0 - 0.3, EX, EY1, -0.2, EH)
K.plinth('trim', rect(-EX, EY0, EX, EY1), h=0.8, out=0.3)
K.cornice('trim', rect(-EX, EY0, EX, EY1), EH, out=0.4, h=0.55)
gable_y(EY0 - 0.3, EY1, -EX, EX, EH, EH + 3.6, 'black')
for y in (5.0, 12.0):
    window(-EX, y, 3.6, -1.0, 0.0, 0.5, 2.0)
    window(EX, y, 3.6, 1.0, 0.0, 0.5, 2.0)
window(0.0, EY1, 3.6, 0.0, 1.0, 0.5, 2.2)
K.box('black', -3.4, 5.4, 3.4, 11.6, EH, EH + 3.4)
K.cornice('trim', rect(-3.4, 5.4, 3.4, 11.6), EH + 3.4, out=0.3, h=0.45)
drum(0.0, 8.5, 3.1, EH + 3.2, EH + 8.0, 12, 3.6, 'stripe', arcade=False)

# ------------------------------------------------------------------ the enclosure: its walls, corner towers, gatehouse and monks' rooms
EN = rect(-16.0, -25.0, 16.0, 21.0)
for (ax, ay), (bx, by) in zip(EN, EN[1:] + EN[:1]):
    front = ay == by == -25.0
    h = 3.6 if front else 5.5
    length, a = math.hypot(bx - ax, by - ay), math.atan2(by - ay, bx - ax)
    K.turned_box('wall', (ax + bx) / 2, (ay + by) / 2, length, 1.6, -0.2, h, a)
    K.turned_box('trim', (ax + bx) / 2, (ay + by) / 2, length, 2.0, h - 0.3, h, a)
    if front:
        K.merlons([(ax + 3.0, ay), (4.5, ay)], h, closed=False, w=0.8, h=1.0, step=1.6, depth=0.6, role='wall')
        K.merlons([(11.5, ay), (bx - 3.0, by)], h, closed=False, w=0.8, h=1.0, step=1.6, depth=0.6, role='wall')
    else:
        K.merlons([(ax, ay), (bx, by)], h, closed=False, w=0.8, h=1.0, step=1.6, depth=0.6, role='wall')
for cx, cy in EN:                                                                                 # the round corner towers
    lathe(f'tower{cx:.0f}{cy:.0f}', M['stWall'], [(2.8 * S, 0.0), (2.6 * S, 8.0 * S), (0.0, 8.0 * S)], PL.p(cx, cy, -0.2), segs=24)
    lathe(f'towerBand{cx:.0f}{cy:.0f}', M['stCarve'], [(2.85 * S, 0.0), (2.85 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(cx, cy, 7.7), segs=24)
    K.polygon_roof('roof', [(cx + 3.0 * math.cos(k * math.pi / 6), cy + 3.0 * math.sin(k * math.pi / 6)) for k in range(12)], (cx, cy, 10.6), 8.0)
    for k in range(12):
        a = k * math.pi / 6
        if k % 3 == 0:
            K.opening('dark', cx + 2.68 * math.cos(a), cy + 2.68 * math.sin(a), 4.5, 0.3, 1.2, math.cos(a), math.sin(a), 'rect', 0.3)
K.box('wall', 4.5, -26.4, 11.5, -23.2, -0.2, 6.6)                                                # the gatehouse
K.cornice('carve', rect(4.5, -26.4, 11.5, -23.2), 6.6, out=0.3, h=0.45)
K.merlons(rect(4.5, -26.4, 11.5, -23.2), 6.6, closed=True, w=0.8, h=1.0, step=1.6, depth=0.6, role='wall')
K.portal(8.0, -26.4, 0.0, 2.6, 3.6, 0.0, -1.0, orders=2, shape='round', frame='carve', inner='recess', step=0.35)
cross('carve', 8.0, -26.4, 0.0, -1.0, 5.2, 0.9, 0.4)
K.box('wall', 11.0, -17.0, 15.4, 17.0, -0.2, 4.2)                                                 # the monks' rooms along the far wall
K.cornice('trim', rect(11.0, -17.0, 15.4, 17.0), 4.2, out=0.25, h=0.35)
K.row('recess', 11.0, 16.0, 11.0, -16.0, 8, 0.0, 2.4, 3.0, 'round', 0.3)
slab('yard', M['stYard'], [PL.xy(x, y) for x, y in rect(-15.2, -24.2, 15.2, 20.2)], G - 0.003, G, margin=0.006)
slab('gatePath', M['stYard'], [PL.xy(x, y) for x, y in rect(6.4, -40.0, 9.6, -24.0)], G - 0.003, G, margin=0.006)

# ------------------------------------------------------------------ cross-stones, trees and people
for x in (-4.0, -2.0, 2.0, 4.0):
    y = -20.5
    K.box('carve', x - 0.6, y - 0.35, x + 0.6, y + 0.35, -0.2, 0.4)
    K.box('pale', x - 0.45, y - 0.12, x + 0.45, y + 0.12, 0.4, 2.2)
    cross('carve', x, y - 0.12, 0.0, -1.0, 1.3, 0.7, 0.08)
for x, y in ((-10.0, 16.5), (6.0, 17.0), (-24.0, -14.0), (22.0, 22.0)):
    if PL.r(x, y) + 3.0 < PL.reach - 0.3:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=7.5 * S, r=2.8 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(6.8, 9.2), rng.uniform(-31.0, -27.5)) for _ in range(3)] + [(rng.uniform(-6.0, 6.0), rng.uniform(-22.5, -17.5)) for _ in range(5)]
         + [(rng.uniform(-11.0, -9.0), rng.uniform(-12.0, 0.0)) for _ in range(2)], PL.people_scale(), seed=1811)

K.build({'pale': M['stPale'], 'black': M['stBlack'], 'carve': M['stCarve'], 'trim': M['stCarve'], 'stripe': M['stStripe'], 'recess': M['stRecess'],
         'roof': M['stRoof'], 'dark': M['shadow'], 'door': M['door'], 'shade': M['shadow'], 'wall': M['stWall']})

R = Matrix.Rotation(math.radians(12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('st-thaddeus')

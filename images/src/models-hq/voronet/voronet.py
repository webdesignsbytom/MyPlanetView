# Voroneț Monastery in the high-quality look (hq.py, parts.py), laid out in metres: the little Moldavian
# church of St George, its walls painted all over the outside in Voroneț blue, rows of saints with their
# haloes in registers between red-brown borders and the Last Judgment across the windowless west wall;
# the two tiers of blind arches under the eaves, the stone plinth, the stepped buttresses, the pointed
# windows in their stone frames and the stone doorway; the trefoil of side apses and the altar apse; the
# great shingle roof flaring out over the eaves and bulging over the apses, its ridge cross; the tower on
# its star-set bases with its blind arcades, octagonal drum and bell-shaped cap under a gilt cross; the
# churchyard's masonry wall under its shingle coping, the timber gate, the belfry with its arches and
# cross, the nuns' house with its wooden gallery and chimneys; flower beds, benches, the gravel path, the
# beech trees of Bukovina outside the wall, and people.
# Run: blender -b --factory-startup -P voronet.py -- voronet-1024.png 1024 voronet.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1488)
PL = Plan(0.05)
S = PL.S
M['vrBlue'] = material('vrBlue', '#2b5fa3', 0.78, vary='#3f74b6', vary_scale=24, bump=0.08, bump_scale=220)
M['vrNiche'] = material('vrNiche', '#234f8c', 0.8, vary='#2c5c9c', vary_scale=20)
FRESCO = [material(f'vrFresco{k}', c, 0.8, vary=v, vary_scale=40)
          for k, (c, v) in enumerate((('#c6a66e', '#b4945e'), ('#9c5a3f', '#8a4e36'), ('#d8cdb4', '#c9bda2'), ('#7d9bc2', '#6d8bb4'), ('#4c78ab', '#5784b6')))]
M['vrHalo'] = material('vrHalo', '#d9b25a', 0.5, metallic=0.3)
M['vrBorder'] = material('vrBorder', '#8e3b2a', 0.8)
M['vrStone'] = cavity(ashlar('vrStone', '#bdb5a6', '#8f887b', '#b0a898', 0.9, 0.45, S), 0.02, 0.4)
M['vrWallStone'] = masonry('vrWallStone', '#b9b1a3', '#8e877a', scale=110.0, vary='#aea697')
M['vrPlaster'] = material('vrPlaster', '#ece6d8', 0.85, vary='#dfd8c7', vary_scale=14, bump=0.05)
M['vrShingle'] = banded(material('vrShingle', '#5b4535', 0.82, vary='#6d5544', vary_scale=14), 'Z', 56.0, strength=0.4)
M['vrTimber'] = material('vrTimber', '#6b4a30', 0.7, vary='#5c3f28', vary_scale=20)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def faces(outline):
    """Each face of an outline: its middle, outward normal, length and ends."""
    out = []
    for (xa, ya), (xb, yb) in zip(outline, outline[1:] + outline[:1]):
        length = math.hypot(xb - xa, yb - ya)
        if length > 0.6:
            out.append(((xa + xb) / 2, (ya + yb) / 2, (yb - ya) / length, -(xb - xa) / length, length, (xa, ya), (xb, yb)))
    return out


# ------------------------------------------------------------------ the church
WALL_H = 9.5
APSE_X, NAVE_Y = 1.5, 4.3
SOUTH_APSE = arc(APSE_X, -NAVE_Y, 3.2, math.pi, 2 * math.pi, 5)
ALTAR_APSE = arc(5.0, 0.0, 3.8, -math.pi / 2, math.pi / 2, 5)
NORTH_APSE = arc(APSE_X, NAVE_Y, 3.2, 0.0, math.pi, 5)
CHURCH = ([(-15.0, -5.0), (-8.0, -5.0), (-8.0, -NAVE_Y)] + SOUTH_APSE + [(5.0, -NAVE_Y)] + ALTAR_APSE + [(5.0, NAVE_Y)] + NORTH_APSE +
          [(-8.0, NAVE_Y), (-8.0, 5.0), (-15.0, 5.0)])
K.solid('blue', CHURCH, 1.0, WALL_H)
K.plinth('stone', CHURCH, h=1.0, out=0.3)

for mx, my, nx, ny, length, a, b in faces(CHURCH):
    west = nx < -0.99
    regs, w, h, step = ((1.6, 2.9, 4.2, 5.5), 0.5, 1.0, 0.75) if west else ((1.8, 4.2), 0.62, 1.75, 1.0)
    for z in regs:                                                                             # the registers of saints, each with a halo
        n = max(1, int(length / step))
        for k in range(n):
            t = (k + 0.5) / n
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            K.opening(f'fresco{rng.randrange(len(FRESCO))}', x, y, z, w, h, nx, ny, 'round', 0.08)
            K.opening('halo', x, y, z + h - w * 0.55, w * 0.62, w * 0.62, nx, ny, 'round', 0.11)
    for z in ((1.5, 2.8, 4.1, 5.4, 6.7) if west else (1.6, 4.0, 6.4)):
        K.opening('border', mx, my, z - 0.18, length, 0.15, nx, ny, 'rect', 0.1)
    n = max(1, int(length / 0.95))                                                             # the two tiers of blind arches under the eaves
    for k in range(n):
        t = (k + 0.5) / n
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        K.opening('niche', x, y, 6.9, 0.62, 1.1, nx, ny, 'round', 0.14)
        K.opening('niche', x, y, 8.2, 0.5, 0.85, nx, ny, 'round', 0.14)
K.opening('fresco2', -15.0, 0.0, 5.9, 1.4, 0.95, -1.0, 0.0, 'round', 0.1)                       # Christ in judgment over the west wall's rows
for x, y, ny in ((-5.0, -NAVE_Y, -1.0), (-5.0, NAVE_Y, 1.0), (-13.4, -5.0, -1.0), (-9.6, -5.0, -1.0)):
    K.gothic_window(x, y, 4.4, 0.9, 2.3, 0.0, ny, lights=1, frame='stone')
for pts in (SOUTH_APSE, ALTAR_APSE, NORTH_APSE):                                                 # each apse's middle window
    (xa, ya), (xb, yb) = pts[2], pts[3]
    length = math.hypot(xb - xa, yb - ya)
    K.gothic_window((xa + xb) / 2, (ya + yb) / 2, 4.6, 0.75, 1.8, (yb - ya) / length, -(xb - xa) / length, lights=1, frame='stone')
K.portal(-11.5, -5.0, 1.0, 1.5, 2.9, 0.0, -1.0, orders=3, shape='pointed', frame='stone', inner='stone2', step=0.35)
for sy in (-1, 1):                                                                               # the stepped buttresses
    K.buttress(-15.0, sy * 5.0, -0.7071, sy * 0.7071, 1.6, 2.2, 6.0, steps=3, role='stone')
    K.buttress(-8.0, sy * 5.0, 0.0, float(sy), 1.2, 1.4, 5.0, steps=2, role='stone')

# the great shingle roof: its eave flaring out, bulging over the apses, hipped to its ridge


def roof_ring(z, out, ridge=None, n=72):
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        c, s_ = math.cos(t), math.sin(t)
        fx = math.copysign(abs(c) ** (0.3 if c < 0 else 0.7), c)
        fy = math.copysign(abs(s_) ** 0.3, s_)
        x = -3.1 + (14.2 - out) * fx
        ay = 6.0 + 2.4 * math.exp(-((x - APSE_X) / 4.5) ** 2) - out
        if ridge:
            pts.append(PL.p(min(max(x, ridge[0]), ridge[1]), 0.06 * s_, z))
        else:
            pts.append(PL.p(x, ay * fy, z))
    return pts


loft('roof', M['vrShingle'], [roof_ring(8.85, 0.0), roof_ring(9.25, 0.0), roof_ring(10.9, 1.6), roof_ring(17.8, 0.0, ridge=(-11.0, 4.0))], smooth=False)
tube('ridgeCap', M['vrTimber'], [PL.p(-11.0, 0.0, 17.85), PL.p(-4.0, 0.0, 17.85)], 0.18 * S)
K.spire(-11.0, 0.0, 17.6, 0.25, 1.2, M['iron'], sides=6, finial='cross', finial_mat=M['iron'], name='westCross')

# the tower over the naos
TX = APSE_X
K.box('stone', TX - 2.4, -2.4, TX + 2.4, 2.4, 13.0, 19.6)
K.turned_box('stone', TX, 0.0, 4.4, 4.4, 13.0, 19.2, math.pi / 4)
K.band('stone2', [(TX - 2.4, -2.4), (TX + 2.4, -2.4), (TX + 2.4, 2.4), (TX - 2.4, 2.4)], 19.3, 19.7, 0.15)
lathe('drum', M['vrBlue'], [(2.1 * S, 0.0), (2.1 * S, 5.6 * S)], PL.p(TX, 0.0, 19.5), segs=8)
lathe('drumCornice', M['vrStone'], [(2.35 * S, 0.0), (2.35 * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(TX, 0.0, 24.8), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    rr = 2.1 * math.cos(math.pi / 8)
    c, s_ = math.cos(a), math.sin(a)
    if k % 2:
        K.gothic_window(TX + rr * c, rr * s_, 20.6, 0.5, 2.2, c, s_, lights=1, frame='stone')
    else:
        K.opening('niche', TX + rr * c, rr * s_, 20.4, 0.8, 2.8, c, s_, 'round', 0.16)
    K.opening('niche', TX + rr * c, rr * s_, 23.4, 0.55, 1.0, c, s_, 'round', 0.16)
lathe('towerCap', M['vrShingle'], [(r * S, z * S) for r, z in ((3.0, 0.0), (2.8, 0.5), (2.0, 1.7), (0.95, 3.4), (0.22, 5.0), (0.0, 5.2))], PL.p(TX, 0.0, 25.0), segs=16)
K.spire(TX, 0.0, 30.0, 0.2, 0.6, M['gold'], sides=6, finial='cross', name='towerCross')

# ------------------------------------------------------------------ the churchyard
WX0, WX1, WY0, WY1, WT, WH = -19.0, 16.0, -15.0, 14.5, 1.1, 3.25


def wall_x(x0, x1, y):
    K.box('wallStone', x0, y - WT / 2, x1, y + WT / 2, -0.2, WH)
    K.prism_x('shingleX', x0 - 0.2, x1 + 0.2, [(y - 0.85, 3.2), (y + 0.85, 3.2), (y, 3.9)])


def wall_y(y0, y1, x):
    K.box('wallStone', x - WT / 2, y0, x + WT / 2, y1, -0.2, WH)
    K.prism_y('shingleY', y0 - 0.2, y1 + 0.2, [(x - 0.85, 3.2), (x + 0.85, 3.2), (x, 3.9)])


GATE0, GATE1 = -10.4, -6.6
wall_x(WX0, GATE0 - 1.2, WY0)
wall_x(GATE1 + 1.2, WX1, WY0)
wall_x(-14.5, WX1, WY1)
wall_y(WY0 + WT / 2, 10.0, WX0)
wall_y(WY0 + WT / 2, WY1 - WT / 2, WX1)
for x in (GATE0 - 0.6, GATE1 + 0.6):                                                            # the gate: posts, open timber doors and its roof
    K.box('stone', x - 0.6, WY0 - 0.7, x + 0.6, WY0 + 0.7, -0.2, 4.3)
for x, a in ((GATE0 + 0.9, -0.5), (GATE1 - 0.9, 0.5)):
    K.turned_box('timber', x, WY0 + 0.8, 1.8, 0.15, 0.0, 3.2, a)
K.prism_x('shingleX', GATE0 - 1.6, GATE1 + 1.6, [(WY0 - 1.3, 4.2), (WY0 + 1.3, 4.2), (WY0, 5.6)])
BX, BY = -17.0, 12.5                                                                            # the belfry in the corner
BELFRY = [(BX - 2.5, BY - 2.5), (BX + 2.5, BY - 2.5), (BX + 2.5, BY + 2.5), (BX - 2.5, BY + 2.5)]
K.solid('stone', BELFRY, -0.2, 11.0)
K.plinth('stone2', BELFRY, h=0.8, out=0.2)
K.string_course('stone2', BELFRY, 5.6, out=0.2, h=0.3)
K.cornice('stone2', BELFRY, 11.2, out=0.4, h=0.6)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (-1.0, 0.0), (0.0, 1.0)):
    K.opening('stone2', BX + 2.5 * nx, BY + 2.5 * ny, 6.8, 1.9, 3.3, nx, ny, 'round', 0.3)
    K.opening('dark', BX + 2.5 * nx, BY + 2.5 * ny, 7.0, 1.4, 2.8, nx, ny, 'round', 0.42)
    K.window(BX + 2.5 * nx, BY + 2.5 * ny, 2.8, 0.6, 1.2, nx, ny, shape='round', frame='stone2', bars=False)
K.hip('shingleZ', BX - 2.5, BY - 2.5, BX + 2.5, BY + 2.5, 11.1, 5.0, over=0.6)
K.spire(BX, BY, 16.0, 0.2, 0.6, M['iron'], sides=6, finial='cross', finial_mat=M['iron'], name='belfryCross')

HX0, HX1, HY0, HY1 = 2.5, 14.5, 9.6, 13.8                                                         # the nuns' house and its gallery
K.box('plaster', HX0, HY0, HX1, HY1, -0.2, 6.4)
K.plinth('stone2', [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)], h=0.6, out=0.15)
K.box('timber', HX0 + 0.4, HY0 - 1.3, HX1 - 0.4, HY0, 3.1, 3.35)
K.box('timber', HX0 + 0.4, HY0 - 1.3, HX1 - 0.4, HY0 - 1.15, 3.35, 4.3)
for k in range(7):
    x = HX0 + 0.6 + (HX1 - HX0 - 1.2) * k / 6
    K.box('timber', x - 0.12, HY0 - 1.3, x + 0.12, HY0 - 1.05, -0.2, 6.3)
K.prism_x('shingleX', HX0 - 0.6, HX1 + 0.6, [(HY0 - 1.8, 6.2), (HY1 + 0.7, 6.2), ((HY0 + HY1) / 2 - 0.5, 9.2)])
for k in range(6):
    x = HX0 + 12.0 * (k + 0.5) / 6
    K.window(x, HY0, 1.0, 0.9, 1.3, 0.0, -1.0, frame='timber', depth=0.2)
    K.window(x, HY0, 4.2, 0.9, 1.3, 0.0, -1.0, frame='timber', depth=0.2)
for x in (HX0 + 3.0, HX1 - 3.0):
    K.chimney(x, 12.6, 7.4, 2.6, w=0.8, role='plaster', cap='stone2')

slab('path', M['gravel'], [PL.xy(x, y) for x, y in ((-9.8, -40.0), (-7.2, -40.0), (-7.2, -18.0), (-10.2, -5.4), (-12.8, -5.4), (-9.8, -18.0))],
     G - 0.003, G, margin=0.005)
slab('housePath', M['gravel'], [PL.xy(x, y) for x, y in ((-6.0, 6.4), (14.5, 6.4), (14.5, 7.8), (-6.0, 7.8))], G - 0.003, G)
for k in range(40):                                                                               # flower beds along the church and the path
    x, y = (-14.5 + 13.0 * k / 25, -6.4) if k < 26 else (-6.6, -14.0 + 12.0 * (k - 26) / 13)
    K.blob(rng.choice(('flowerRed', 'flowerYellow', 'flowerPink', 'leafDark')), x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), 0.3, 0.42, 0.7)
for x, y in ((-4.0, -11.0), (-15.0, -10.0)):                                                       # wooden benches
    K.box('timber', x - 1.0, y - 0.25, x + 1.0, y + 0.25, 0.42, 0.52)
    K.box('timber', x - 1.0, y + 0.18, x + 1.0, y + 0.28, 0.52, 1.0)
    for dx in (-0.85, 0.85):
        K.box('timber', x + dx - 0.07, y - 0.2, x + dx + 0.07, y + 0.2, 0.0, 0.42)

# ------------------------------------------------------------------ beech trees outside the wall, fruit trees in the yard, people
for x, y in ((-7.0, 19.5), (1.5, 20.0), (10.0, 18.5), (20.0, 7.0), (20.5, -2.5), (17.0, 13.5)):
    if PL.r(x, y) < PL.reach - 5.0:
        tree(f'beech{x:.0f}{y:.0f}', *PL.xy(x, y), h=15.0 * S, r=4.3 * S, mat=rng.choice(('leaf', 'leafDark')))
for x, y in ((12.5, 1.5), (12.0, -9.0)):
    tree(f'fruit{x:.0f}{y:.0f}', *PL.xy(x, y), h=6.5 * S, r=2.6 * S, mat='leaf')
K.people([(-8.6, -12.5), (-9.6, -9.5), (-10.8, -7.0), (-3.0, -9.0), (-16.8, -8.0), (-8.5, -22.0), (-4.0, 7.0), (6.0, -9.5)], PL.people_scale(), seed=1488)

MATS = {'blue': M['vrBlue'], 'niche': M['vrNiche'], 'halo': M['vrHalo'], 'border': M['vrBorder'], 'stone': M['vrStone'], 'stone2': M['vrStone'],
        'wallStone': M['vrWallStone'], 'plaster': M['vrPlaster'], 'shingleX': M['vrShingle'], 'shingleY': M['vrShingle'], 'shingleZ': M['vrShingle'],
        'timber': M['vrTimber'], 'glass': M['window'], 'door': M['door'], 'dark': M['shadow'], 'flowerRed': M['red'], 'flowerYellow': M['yellow'],
        'flowerPink': M['blossom'], 'leafDark': M['leafDark']}
MATS.update({f'fresco{k}': m for k, m in enumerate(FRESCO)})
K.build(MATS)

R = Matrix.Rotation(math.radians(20.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('voronet')

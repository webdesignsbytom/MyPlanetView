# The Abbey of St Gall in the high-quality look (hq.py, parts.py), laid out in metres: the Baroque
# abbey cathedral of 1755-1766 as seen from the abbey lawn; its long pale walls on a sandstone plinth
# under giant pilasters with capitals, the tall round-arched windows and the oval ones over them, the
# cornice; the rotunda bulging out in the middle with its own pilasters and windows, its portal between
# columns under a pediment and its bell-shaped roof with a lantern; the hipped tiled roofs of nave and
# choir with dormers; the east front's two towers in sandstone and render, each with its pilasters,
# cornices, clock and belfry arches, its octagonal stage, its green copper hood roof and lantern with a
# second hood and a gilt cross, and the convex centre between them with its portal, tall window and
# curved pediment; the abbey lawn, paths, lamps, trees and people.
# Run: blender -b --factory-startup -P st-gall.py -- st-gall-1024.png 1024 st-gall.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1766)
PL = Plan(0.0262, origin=(52.0, 2.0))
S = PL.S
M['sgRender'] = cavity(material('sgRender', '#efe8d7', 0.72, vary='#e6dfcc', vary_scale=14, bump=0.04), 0.02, 0.45)
M['sgStone'] = cavity(material('sgStone', '#b8b498', 0.65, vary='#aaa68a', vary_scale=14, bump=0.07, bump_scale=200), 0.02, 0.45)
M['sgTileX'] = banded(material('sgTileX', '#9b5a45', 0.7, vary='#8c4f3c', vary_scale=12), 'X', 140.0, strength=0.25)
M['sgTile'] = banded(material('sgTile', '#9b5a45', 0.7, vary='#8c4f3c', vary_scale=12), 'Z', 140.0, strength=0.25)
M['sgCopper'] = banded(material('sgCopper', '#5f9e83', 0.5, vary='#54917a', vary_scale=12, metallic=0.2), 'Z', 60.0, strength=0.2)
M['sgPaving'] = masonry('sgPaving', '#cbc3b4', '#a9a192', scale=170.0, vary='#bfb7a8')
BEFORE = set(bpy.data.objects)
K = Kit(PL)

H, Y = 22.0, 13.0                                                                                # the eaves, the half width
RCX, RR = 51.0, 17.0                                                                             # the rotunda's centre and radius
EX = 96.0                                                                                        # the east front


def wall_bays(x0, x1, y, ny, n):
    """A long wall's giant pilasters with the tall round-arched window and the oval one in each bay."""
    a, b = (x0, x1) if ny < 0 else (x1, x0)
    K.pilasters(a, y, b, y, n, 1.2, H - 1.2, w=1.1, out=0.35, role='stone')
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        K.window(x, y, 3.4, 2.3, 8.6, 0.0, ny, shape='round', frame='stone', glass='glass', hood='cornice')
        K.window(x, y, 15.4, 1.6, 2.6, 0.0, ny, shape='round', frame='stone', glass='glass', bars=False)


# ------------------------------------------------------------------ the nave and the choir
for x0, x1, n in ((0.0, RCX - 11.0, 6), (RCX + 11.0, EX, 5)):
    BODY = [(x0, -Y), (x1, -Y), (x1, Y), (x0, Y)]
    K.box('render', x0, -Y, x1, Y, -0.2, H)
    K.plinth('stone', BODY, h=1.2, out=0.3)
    K.cornice('stone', BODY, H + 0.6, out=0.8, h=1.2)
    for ny in (-1.0, 1.0):
        wall_bays(x0, x1, ny * Y, ny, n)
    K.hip('tile', x0, -Y, x1 + 3.0, Y, H + 0.5, 10.0, over=0.7)
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        K.dormer(x, Y - 2.4, H + 3.6, 1.1, 1.4, 0.0, 1.0, wall='render', roof='tile', glass='glass', out=1.1)
for y in (-7.0, 0.0, 7.0):                                                                       # the plain west end
    K.window(0.0, y, 3.4, 2.3, 8.6, -1.0, 0.0, shape='round', frame='stone', glass='glass', hood='cornice')
K.pilasters(0.0, Y, 0.0, -Y, 4, 1.2, H - 1.2, w=1.1, out=0.35, role='stone')

# ------------------------------------------------------------------ the rotunda
lathe('rotunda', M['sgRender'], [(RR * S, 0.0), (RR * S, (H + 0.2) * S)], PL.p(RCX, 0.0, -0.2), segs=48)
lathe('rotundaPlinth', M['sgStone'], [((RR + 0.3) * S, 0.0), ((RR + 0.3) * S, 1.4 * S), (0.0, 1.4 * S)], PL.p(RCX, 0.0, -0.2), segs=48)
for z, out, h in ((H - 1.2, 0.28, 0.4), (H - 0.8, 0.56, 0.35), (H - 0.45, 0.8, 0.45)):
    lathe(f'rotundaCornice{z:.1f}', M['sgStone'], [((RR + out) * S, 0.0), ((RR + out) * S, h * S), (0.0, h * S)], PL.p(RCX, 0.0, z), segs=48)
lathe('rotundaRoof', M['sgTile'], [(r * S, z * S) for r, z in ((RR + 0.9, 0.0), (RR + 0.4, 2.0), (RR - 2.5, 6.0), (RR - 7.0, 9.2), (4.0, 11.0))], PL.p(RCX, 0.0, H), segs=48, smooth=True)
lathe('rotundaLantern', M['sgRender'], [(3.0 * S, 0.0), (3.0 * S, 3.6 * S), (3.5 * S, 3.6 * S), (3.5 * S, 4.2 * S), (0.0, 4.2 * S)], PL.p(RCX, 0.0, H + 10.6), segs=16)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.opening('dark', RCX + 3.0 * math.cos(a), 3.0 * math.sin(a), H + 11.4, 0.9, 2.0, math.cos(a), math.sin(a), 'round', 0.3)
lathe('rotundaLanternHood', M['sgCopper'], [(3.3 * S, 0.0), (2.8 * S, 1.0 * S), (1.2 * S, 2.2 * S), (0.3 * S, 3.0 * S)], PL.p(RCX, 0.0, H + 14.8), segs=16, smooth=True)
cylinder('rotundaCross', M['gold'], 0.1 * S, 2.4 * S, PL.p(RCX, 0.0, H + 17.6), segs=6)
bar('rotundaCrossBar', M['gold'], PL.p(RCX - 0.7, 0.0, H + 19.2), PL.p(RCX + 0.7, 0.0, H + 19.2), 0.16 * S)
for k in range(12):                                                                              # its pilasters and windows round the north and south
    for side in (1.0, -1.0):
        a = side * math.radians(52.0 + 76.0 * k / 11)
        c, s_ = math.cos(a), math.sin(a)
        K.relief('stone', RCX + RR * c, RR * s_, c, s_, -0.2, 0.35, [(-0.55, 1.2), (0.55, 1.2), (0.55, H - 1.2), (-0.55, H - 1.2)])
        K.relief('stone', RCX + RR * c, RR * s_, c, s_, -0.2, 0.55, [(-0.7, H - 1.7), (0.7, H - 1.7), (0.7, H - 1.2), (-0.7, H - 1.2)])
        if k < 11 and k != 5:                                                                     # the portal bay takes the middle
            b = side * math.radians(52.0 + 76.0 * (k + 0.5) / 11)
            cb, sb = math.cos(b), math.sin(b)
            K.window(RCX + RR * cb, RR * sb, 3.4, 2.0, 8.6, cb, sb, shape='round', frame='stone', glass='glass', hood='cornice')
            K.window(RCX + RR * cb, RR * sb, 15.4, 1.4, 2.6, cb, sb, shape='round', frame='stone', glass='glass', bars=False)
for side in (1.0, -1.0):                                                                         # the portal bay on each side
    py = side * RR
    K.portal(RCX, py, 0.0, 2.6, 4.6, 0.0, side, orders=2, shape='round', frame='stone', inner='stone', step=0.45)
    K.colonnade(RCX - 3.4, py + side * 0.9, RCX - 3.4, py + side * 0.9, 1, 0.0, 9.0, 0.45, M['sgStone'], name=f'portalColL{side:.0f}')
    K.colonnade(RCX + 3.4, py + side * 0.9, RCX + 3.4, py + side * 0.9, 1, 0.0, 9.0, 0.45, M['sgStone'], name=f'portalColR{side:.0f}')
    K.relief('stone', RCX, py, 0.0, side, -0.2, 1.4, [(-4.3, 9.0), (4.3, 9.0), (4.3, 9.8), (-4.3, 9.8)])
    xa, xb = (RCX + 4.0, RCX - 4.0) if side > 0 else (RCX - 4.0, RCX + 4.0)                 # drawn so its front faces out
    K.pediment(xa, py, xb, py, 9.8, 2.2, out=1.4, role='stone', fill='render')
    K.window(RCX, py, 13.2, 2.4, 5.0, 0.0, side, shape='round', frame='stone', glass='glass', hood='cornice')

# ------------------------------------------------------------------ the east front: two towers and the convex centre
def tower(cy, name):
    x0, x1, y0, y1 = EX - 2.0, EX + 6.0, cy - 4.0, cy + 4.0
    sq = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('stone', x0, y0, x1, y1, -0.2, 40.0)
    K.plinth('stone', sq, h=1.4, out=0.35)
    for z, out, h in ((H + 0.6, 0.8, 1.2), (31.0, 0.5, 0.6), (40.6, 0.8, 1.1)):
        K.cornice('stone', sq, z, out=out, h=h)
    for (ax, ay), (bx, by) in zip(sq, sq[1:] + sq[:1]):
        length = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / length, -(bx - ax) / length
        mx, my = (ax + bx) / 2, (ay + by) / 2
        K.pilasters(ax, ay, bx, by, 1, 1.4, 39.2, w=1.0, out=0.3, role='render', capitals=False)
        K.window(mx, my, 6.0, 1.8, 6.4, nx, ny, shape='round', frame='render', glass='glass', hood='pediment')
        K.window(mx, my, 15.4, 1.3, 2.4, nx, ny, shape='round', frame='render', glass='glass', bars=False)
        K.opening('render', mx, my, 24.4, 3.0, 4.4, nx, ny, 'round', 0.3)
        K.opening('white', mx, my, 24.7, 2.6, 2.6, nx, ny, 'round', 0.42)                      # the clock
        K.relief('gold', mx, my, nx, ny, 0.2, 0.28, [(-0.07, 26.0), (0.07, 26.0), (0.07, 26.9), (-0.07, 26.9)])
        K.relief('gold', mx, my, nx, ny, 0.2, 0.28, [(0.0, 25.93), (0.6, 25.93), (0.6, 26.07), (0.0, 26.07)])
        K.opening('render', mx, my, 32.0, 3.0, 6.6, nx, ny, 'round', 0.3)
        K.opening('dark', mx, my, 32.3, 2.2, 6.0, nx, ny, 'round', 0.4)
    cx, cyy = (x0 + x1) / 2, cy
    lathe(f'{name}Octagon', M['sgRender'], [(3.4 * S, 0.0), (3.4 * S, 8.4 * S)], PL.p(cx, cyy, 40.4), segs=8)
    lathe(f'{name}OctCornice', M['sgStone'], [(3.9 * S, 0.0), (3.9 * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(cx, cyy, 48.6), segs=8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        c, s_ = math.cos(a), math.sin(a)
        K.opening('dark', cx + 3.2 * c, cyy + 3.2 * s_, 42.6, 1.1, 3.6, c, s_, 'round', 0.3)
        b = a + math.pi / 8
        K.relief('stone', cx + 3.15 * math.cos(b), cyy + 3.15 * math.sin(b), math.cos(b), math.sin(b), -0.2, 0.3, [(-0.35, 40.4), (0.35, 40.4), (0.35, 48.6), (-0.35, 48.6)])
    lathe(f'{name}Hood', M['sgCopper'], [(r * S, z * S) for r, z in ((4.1, 0.0), (4.2, 0.6), (3.9, 1.8), (3.0, 3.4), (1.6, 4.6), (1.0, 5.4))], PL.p(cx, cyy, 49.2), segs=16, smooth=True)
    lathe(f'{name}Lantern', M['sgRender'], [(1.0 * S, 0.0), (1.0 * S, 3.4 * S), (1.3 * S, 3.4 * S), (1.3 * S, 3.8 * S), (0.0, 3.8 * S)], PL.p(cx, cyy, 54.4), segs=8)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        K.opening('dark', cx + 1.0 * math.cos(a), cyy + 1.0 * math.sin(a), 55.0, 0.45, 2.0, math.cos(a), math.sin(a), 'round', 0.2)
    lathe(f'{name}Hood2', M['sgCopper'], [(r * S, z * S) for r, z in ((1.4, 0.0), (1.35, 0.6), (0.9, 1.6), (0.4, 2.4), (0.18, 3.0))], PL.p(cx, cyy, 58.1), segs=12, smooth=True)
    lathe(f'{name}Ball', M['gold'], [(0.0, 0.0), (0.4 * S, 0.25 * S), (0.4 * S, 0.6 * S), (0.0, 0.85 * S)], PL.p(cx, cyy, 61.0), segs=12, smooth=True)
    cylinder(f'{name}Cross', M['gold'], 0.1 * S, 3.0 * S, PL.p(cx, cyy, 61.8), segs=6)
    bar(f'{name}CrossBar', M['gold'], PL.p(cx, cyy - 0.8, 63.8), PL.p(cx, cyy + 0.8, 63.8), 0.18 * S)


tower(-11.0, 'towerS')
tower(11.0, 'towerN')
ARC = [(EX + 0.5 + 6.5 * math.cos(a), 7.0 * math.sin(a)) for a in [math.pi / 2 - math.pi * k / 16 for k in range(17)]]
K.solid('stone', [(EX - 1.0, -7.0)] + list(reversed(ARC)) + [(EX - 1.0, 7.0)], -0.2, 33.0)
K.band('stone', [(EX - 1.0, -7.0)] + list(reversed(ARC)) + [(EX - 1.0, 7.0)], -0.2, 1.4, 0.3)
for z, out in ((H + 0.6, 0.8), (33.4, 0.8)):
    K.band('render', [(EX - 1.0, -7.0)] + list(reversed(ARC)) + [(EX - 1.0, 7.0)], z - 1.0, z, out)
K.portal(EX + 7.0, 0.0, 0.0, 2.8, 5.0, 1.0, 0.0, orders=3, shape='round', frame='render', inner='stone', step=0.45)
K.window(EX + 7.0, 0.0, 9.6, 3.0, 9.0, 1.0, 0.0, shape='round', frame='render', glass='glass', hood='cornice')
K.window(EX + 7.0, 0.0, 26.0, 2.2, 4.4, 1.0, 0.0, shape='round', frame='render', glass='glass', bars=False)
K.relief('stone', EX + 6.4, 0.0, 1.0, 0.0, -2.4, 0.5, [(u, 33.4 + 5.0 * math.cos(u / 7.0 * math.pi / 2) ** 1.4) for u in [-7.0 + 14.0 * k / 16 for k in range(17)]] + [(7.0, 33.4), (-7.0, 33.4)])
K.relief('render', EX + 6.4, 0.0, 1.0, 0.0, -2.5, 0.7, [(u, 33.2 + 5.3 * math.cos(u / 7.4 * math.pi / 2) ** 1.4) for u in [-7.4 + 14.8 * k / 16 for k in range(17)]] +
         [(u, 32.8 + 5.3 * math.cos(u / 7.4 * math.pi / 2) ** 1.4) for u in [7.4 - 14.8 * k / 16 for k in range(17)]])
K.opening('render', EX + 6.6, 0.0, 34.6, 2.4, 2.4, 1.0, 0.0, 'round', 0.4)
K.blob('render', EX + 6.6, 0.0, 39.2, 0.6, 1.4)

# ------------------------------------------------------------------ the abbey lawn, paths, lamps, trees and people
slab('path', M['sgPaving'], [PL.xy(x, y) for x, y in ((-40.0, 16.0), (130.0, 16.0), (130.0, 23.0), (-40.0, 23.0))], G - 0.003, G, margin=0.005)
slab('portalPath', M['sgPaving'], [PL.xy(x, y) for x, y in ((RCX - 3.0, 23.0), (RCX + 3.0, 23.0), (RCX + 3.0, 80.0), (RCX - 3.0, 80.0))], G - 0.003, G, margin=0.005)
slab('eastPath', M['sgPaving'], [PL.xy(x, y) for x, y in ((EX + 9.0, -40.0), (EX + 16.0, -40.0), (EX + 16.0, 16.0), (EX + 9.0, 16.0))], G - 0.003, G, margin=0.005)
for x, y in ((20.0, 24.5), (40.0, 24.5), (66.0, 24.5), (86.0, 24.5)):
    if PL.r(x, y) < PL.reach - 3.0:
        K.lamp(x, y, 4.2)
for x, y in ((14.0, 46.0), (86.0, 44.0), (8.0, -26.0)):
    if PL.r(x, y) < PL.reach - 5.0:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=11.0 * S, r=4.4 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(4.0, 98.0), rng.uniform(17.0, 22.0)) for _ in range(14)] + [(rng.uniform(30.0, 75.0), rng.uniform(28.0, 44.0)) for _ in range(8)],
         PL.people_scale(), seed=1766)

K.build({'render': M['sgRender'], 'stone': M['sgStone'], 'tile': M['sgTile'], 'glass': M['window'], 'dark': M['shadow'], 'door': M['door'],
         'white': M['white'], 'gold': M['gold'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(178.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('st-gall')

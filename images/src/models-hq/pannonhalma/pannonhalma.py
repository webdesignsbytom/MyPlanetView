# Pannonhalma Archabbey in the high-quality look (hq.py, parts.py), laid out in metres: the Benedictine
# archabbey on its hill, its ranges drawn either side of the tower; the classicist tower of the 1830s,
# its rusticated foot with the portal between columns under a pediment, the stage of paired pilasters
# with tall arched windows, the attic with a clock on each face and urns at its corners, the drum ringed
# by columns under an entablature, the dome, lantern and cross; the Gothic basilica behind it in pale
# stone with its buttresses, lancets and steep tiled roof; the abbey's two long baroque ranges in white
# render, on a plinth, with pilaster strips, three storeys of framed windows, a cornice, hipped tiled
# roofs with dormers and chimneys, a pedimented middle bay each, and the library's portico of two pairs
# of Ionic columns under its tympanum; the forecourt, lawns, trees, lamps and people.
# Run: blender -b --factory-startup -P pannonhalma.py -- pannonhalma-1024.png 1024 pannonhalma.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(996)
PL = Plan(0.0345, origin=(0.0, 12.0))
S = PL.S
M['phRender'] = cavity(material('phRender', '#f2ede1', 0.72, vary='#e9e3d5', vary_scale=14, bump=0.04), 0.02, 0.45)
M['phTrim'] = cavity(material('phTrim', '#d6d0c2', 0.65, vary='#ccc5b6', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.45)
M['phStone'] = cavity(ashlar('phStone', '#d9d0bd', '#b8ae99', '#cfc5b0', 1.2, 0.5, S), 0.02, 0.45)
M['phTile'] = banded(material('phTile', '#a9553f', 0.7, vary='#9a4b37', vary_scale=12), 'Z', 130.0, strength=0.3)
M['phTileY'] = banded(material('phTileY', '#a9553f', 0.7, vary='#9a4b37', vary_scale=12), 'Y', 130.0, strength=0.3)
M['phCopper'] = material('phCopper', '#5f8f7c', 0.5, vary='#54826f', vary_scale=12, metallic=0.25)
M['phPaving'] = masonry('phPaving', '#cdc5b5', '#aca393', scale=170.0, vary='#c2b9a9')
BEFORE = set(bpy.data.objects)
K = Kit(PL)

TW, H = 4.6, 15.0                                                                                # the tower's half width, the ranges' eaves

# ------------------------------------------------------------------ the abbey's two ranges and the library portico
def range_wing(x0, x1, y0, y1, middle, library=False):
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('render', x0, y0, x1, y1, -0.2, H)
    K.plinth('trim', out, h=1.2, out=0.3)
    K.string_course('trim', out, 5.0, out=0.2, h=0.35)
    K.cornice('trim', out, H + 0.7, out=0.8, h=1.1)
    n = round((x1 - x0) / 3.6)
    K.pilasters(x0, y0, x1, y0, n, 1.2, H - 0.6, w=0.7, out=0.18, role='trim', capitals=False)
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        for z, h, hood in ((1.8, 2.2, None), (6.2, 2.8, 'cornice'), (10.6, 2.6, None)):
            K.window(x, y0, z, 1.3, h, 0.0, -1.0, frame='trim', glass='glass', hood=hood, depth=0.35)
    for k in range(round((y1 - y0) / 3.6)):
        y = y0 + 1.8 + 3.6 * k
        for z in (1.8, 6.2, 10.6):
            xe = x0 if x0 < 0 else x1
            K.window(xe, y, z, 1.3, 2.4, -1.0 if x0 < 0 else 1.0, 0.0, frame='trim', glass='glass', depth=0.35)
    K.hip('tile', x0, y0, x1, y1, H + 0.6, 6.5, over=0.6)
    for k in range(n // 2):
        x = x0 + (x1 - x0) * (2 * k + 1) / n
        K.dormer(x, y0 + 2.0, H + 2.6, 1.0, 1.3, 0.0, -1.0, wall='render', roof='tile', glass='glass', out=1.0)
    for x in (x0 + 5.0, x1 - 5.0):
        K.chimney(x, (y0 + y1) / 2 + 1.5, H + 4.0, 3.5, w=0.9, role='render', cap='trim')
    mx = middle
    K.box('render', mx - 4.0, y0 - 1.0, mx + 4.0, y0 + 0.4, -0.2, H)                           # the middle bay standing forward
    K.cornice('trim', [(mx - 4.0, y0 - 1.0), (mx + 4.0, y0 - 1.0), (mx + 4.0, y0 + 0.4), (mx - 4.0, y0 + 0.4)], H + 0.7, out=0.8, h=1.1)
    K.pediment(mx - 4.0, y0 - 1.0, mx + 4.0, y0 - 1.0, H + 0.7, 2.6, out=0.8, role='trim', fill='render')
    if library:                                                                                 # the library's bay: one window over the portico's door
        K.window(mx, y0 - 1.0, 6.6, 1.8, 2.8, 0.0, -1.0, shape='round', frame='trim', glass='glass', depth=0.35)
        return
    for z, h in ((6.2, 2.8), (10.6, 2.6)):
        for dx in (-2.2, 2.2):
            K.window(mx + dx, y0 - 1.0, z, 1.3, h, 0.0, -1.0, frame='trim', glass='glass', hood='cornice' if z < 8 else None, depth=0.35)
    K.window(mx, y0 - 1.0, 6.6, 1.6, 2.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', depth=0.35)
    K.portal(mx, y0 - 1.0, 0.0, 2.0, 3.4, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='trim', step=0.4)


range_wing(-38.0, -TW - 0.2, 2.0, 15.0, -22.0)
range_wing(TW + 0.2, 38.0, 2.0, 15.0, 22.0, library=True)
LX = 22.0                                                                                       # the library's portico on the east range's middle bay
for dx in (-3.0, -2.0, 2.0, 3.0):
    K.colonnade(LX + dx, 0.0, LX + dx, 0.0, 1, 1.4, 8.8, 0.38, M['phTrim'], name=f'libCol{dx:.0f}')
K.box('trim', LX - 3.8, -0.7, LX + 3.8, 1.0, -0.2, 1.4)
for k in range(3):
    K.box('trim', LX - 3.8, -0.7 - 0.6 * (k + 1), LX + 3.8, -0.7 - 0.6 * k, -0.2, 1.4 - 0.45 * (k + 1))
K.box('trim', LX - 3.8, -0.7, LX + 3.8, 1.0, 10.2, 11.2)
K.pediment(LX - 3.8, -0.7, LX + 3.8, -0.7, 11.2, 2.4, out=0.3, role='trim', fill='render')
K.portal(LX, 1.0, 1.4, 2.0, 3.6, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='trim', step=0.4)

# ------------------------------------------------------------------ the basilica behind the tower
BY0, BY1, BW = TW, 46.0, 7.5
K.box('stone', -BW, BY0, BW, BY1, -0.2, 17.0)
K.plinth('trim', [(-BW, BY0), (BW, BY0), (BW, BY1), (-BW, BY1)], h=1.0, out=0.3)
K.band('trim', [(-BW, BY0), (BW, BY0), (BW, BY1), (-BW, BY1)], 16.5, 17.0, 0.35)
K.prism_y('tileY', BY0, BY1, [(-BW - 0.6, 16.8), (BW + 0.6, 16.8), (0.0, 29.0)])
lathe('basilicaApse', M['phStone'], [(BW * S, 0.0), (BW * S, 17.2 * S)], PL.p(0.0, BY1, -0.2), segs=10)
lathe('basilicaApseRoof', M['phTile'], [((BW + 0.6) * S, 0.0), ((BW + 0.6) * S, 0.3 * S), (0.0, 12.2 * S)], PL.p(0.0, BY1, 16.8), segs=10)
for sx in (-1, 1):
    for k in range(4):
        y = 18.0 + 7.0 * k
        K.buttress(sx * BW, y, float(sx), 0.0, 1.0, 1.4, 14.0, steps=2, role='stone')
        K.gothic_window(sx * BW, y + 3.5, 6.0, 1.6, 7.4, float(sx), 0.0, lights=2, frame='trim')

# ------------------------------------------------------------------ the tower
TOWER = [(-TW, -TW), (TW, -TW), (TW, TW), (-TW, TW)]
K.box('render', -TW, -TW, TW, TW, -0.2, 39.0)
K.plinth('trim', TOWER, h=1.6, out=0.35)
for z in range(2, 15, 2):                                                                        # the rusticated foot
    K.band('trim', TOWER, z - 0.12, z + 0.12, 0.12)
for z, out, h in ((H + 0.7, 0.8, 1.1), (31.4, 0.8, 1.0), (39.4, 0.7, 0.9)):
    K.cornice('trim', TOWER, z, out=out, h=h)
for (ax, ay), (bx, by) in zip(TOWER, TOWER[1:] + TOWER[:1]):
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    mx, my = (ax + bx) / 2, (ay + by) / 2
    tx, ty = -ny, nx
    for u in (-length / 2 + 0.7, -length / 2 + 1.7, length / 2 - 1.7, length / 2 - 0.7):     # the paired pilasters
        K.relief('trim', mx + tx * u, my + ty * u, nx, ny, -0.2, 0.35, [(-0.4, H + 1.0), (0.4, H + 1.0), (0.4, 30.4), (-0.4, 30.4)])
        K.relief('trim', mx + tx * u, my + ty * u, nx, ny, -0.2, 0.55, [(-0.55, 29.9), (0.55, 29.9), (0.55, 30.4), (-0.55, 30.4)])
    K.window(mx, my, 19.6, 1.9, 7.4, nx, ny, shape='round', frame='trim', glass='glass', hood='cornice')
    if ny > -0.5:                                                                               # the front has the portal there
        K.window(mx, my, 6.8, 1.6, 4.0, nx, ny, shape='round', frame='trim', glass='glass', depth=0.35)
    K.opening('trim', mx, my, 32.6, 3.4, 3.4, nx, ny, 'round', 0.45)                            # the clock
    K.opening('white', mx, my, 32.9, 2.8, 2.8, nx, ny, 'round', 0.55)
    K.relief('gold', mx, my, nx, ny, 0.25, 0.33, [(-0.08, 34.3), (0.08, 34.3), (0.08, 35.3), (-0.08, 35.3)])
    K.relief('gold', mx, my, nx, ny, 0.25, 0.33, [(0.0, 34.22), (0.75, 34.22), (0.75, 34.38), (0.0, 34.38)])
K.portal(0.0, -TW, 0.0, 2.6, 4.6, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='trim', step=0.45)
for dx in (-2.9, 2.9):
    K.colonnade(dx, -TW - 0.7, dx, -TW - 0.7, 1, 0.0, 6.4, 0.4, M['phTrim'], name=f'towerCol{dx:.0f}')
K.relief('trim', 0.0, -TW, 0.0, -1.0, -0.2, 1.2, [(-3.6, 6.4), (3.6, 6.4), (3.6, 7.2), (-3.6, 7.2)])
K.pediment(-3.6, -TW, 3.6, -TW, 7.2, 1.8, out=1.2, role='trim', fill='render')
for cx, cy in TOWER:                                                                              # the urns at the attic's corners
    lathe(f'urn{cx:.0f}{cy:.0f}', M['phTrim'], [(r * S, z * S) for r, z in ((0.5, 0.0), (0.5, 0.3), (0.25, 0.5), (0.55, 1.0), (0.45, 1.5), (0.2, 1.7), (0.0, 2.0))],
          PL.p(cx * 0.88, cy * 0.88, 39.4), segs=12, smooth=True)
lathe('drum', M['phRender'], [(3.0 * S, 0.0), (3.0 * S, 7.6 * S)], PL.p(0.0, 0.0, 39.2), segs=32)
lathe('drumBase', M['phTrim'], [(4.3 * S, 0.0), (4.3 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(0.0, 0.0, 39.3), segs=32)
for k in range(12):
    a = 2 * math.pi * k / 12
    column(f'drumCol{k}', M['phTrim'], *PL.xy(3.8 * math.cos(a), 3.8 * math.sin(a)), PL.p(0, 0, 39.9).z, 6.2 * S, 0.28 * S, cap_mat=M['phTrim'], segs=10)
    b = a + math.pi / 12
    K.opening('dark', 3.0 * math.cos(b), 3.0 * math.sin(b), 41.0, 0.9, 3.6, math.cos(b), math.sin(b), 'round', 0.3)
lathe('drumEntablature', M['phTrim'], [(4.35 * S, 0.0), (4.35 * S, 0.9 * S), (4.6 * S, 0.9 * S), (4.6 * S, 1.3 * S), (0.0, 1.3 * S)], PL.p(0.0, 0.0, 46.1), segs=32)
lathe('dome', M['phCopper'], [(r * S, z * S) for r, z in ((3.7, 0.0), (3.5, 1.2), (2.8, 2.4), (1.6, 3.3), (0.7, 3.6))], PL.p(0.0, 0.0, 47.4), segs=32, smooth=True)
lathe('lantern', M['phRender'], [(0.75 * S, 0.0), (0.75 * S, 2.0 * S), (0.95 * S, 2.0 * S), (0.95 * S, 2.3 * S), (0.0, 2.3 * S)], PL.p(0.0, 0.0, 50.9), segs=8)
lathe('lanternCap', M['phCopper'], [(0.95 * S, 0.0), (0.4 * S, 0.9 * S), (0.1 * S, 1.6 * S)], PL.p(0.0, 0.0, 53.2), segs=12, smooth=True)
lathe('towerBall', M['gold'], [(0.0, 0.0), (0.3 * S, 0.2 * S), (0.3 * S, 0.45 * S), (0.0, 0.65 * S)], PL.p(0.0, 0.0, 54.7), segs=10, smooth=True)
cylinder('towerCross', M['gold'], 0.08 * S, 2.4 * S, PL.p(0.0, 0.0, 55.3), segs=6)
bar('towerCrossBar', M['gold'], PL.p(-0.6, 0.0, 56.9), PL.p(0.6, 0.0, 56.9), 0.14 * S)

# ------------------------------------------------------------------ the forecourt, lawns, trees, lamps and people
slab('forecourt', M['phPaving'], [PL.xy(x, y) for x, y in ((-34.0, -40.0), (34.0, -40.0), (34.0, 1.0), (-34.0, 1.0))], G - 0.003, G, margin=0.005)
for x, y in ((-12.0, -6.0), (12.0, -6.0), (-12.0, -18.0), (12.0, -18.0)):
    if PL.r(x, y) < PL.reach - 3.0:
        K.lamp(x, y, 4.2)
for x, y in ((-30.0, 30.0), (28.0, 34.0), (-16.0, 44.0), (18.0, 46.0), (-40.0, 20.0), (40.0, 22.0)):
    if PL.r(x, y) < PL.reach - 4.0:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=11.0 * S, r=4.0 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-26.0, 26.0), rng.uniform(-26.0, -4.0)) for _ in range(16)], PL.people_scale(), seed=996)

K.build({'render': M['phRender'], 'trim': M['phTrim'], 'stone': M['phStone'], 'tile': M['phTile'], 'tileY': M['phTileY'], 'glass': M['window'],
         'dark': M['shadow'], 'door': M['door'], 'white': M['white'], 'gold': M['gold'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('pannonhalma')

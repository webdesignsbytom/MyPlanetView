# Toruń's Old Town Hall in the high-quality look (hq.py, parts.py), laid out in metres: the Gothic brick
# quadrangle on the market square, rebuilt in 1603 by Anton van Opberghen; its walls of tall pointed
# blind niches, each with its windows in sandstone frames, on a sandstone plinth under a cornice; the
# Mannerist gable in the middle of every front, stepped, coped and topped with little obelisks; the
# hanging corner turrets on their corbels with green copper cupolas; the four wings' steep hipped tile
# roofs with dormers; the doorway in its sandstone arch; the tower of 40 m at the front corner with its
# own niches, clock and belfry openings, its viewing gallery behind a parapet with corner bartizans
# and a low roof; the market square with lamps, a tree and people.
# Run: blender -b --factory-startup -P torun.py -- torun-1024.png 1024 torun.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1603)
PL = Plan(0.0405, origin=(0.0, -2.5))
S = PL.S
M['trCobble'] = masonry('trCobble', '#b4aca0', '#958d81', scale=230.0, vary='#a99f93')
bpy.data.objects['turf'].data.materials[0] = M['trCobble']
M['trBrick'] = cavity(ashlar('trBrick', '#ab4630', '#7a2f20', '#9b3f2b', 0.8, 0.28, S), 0.02, 0.42)
M['trNiche'] = material('trNiche', '#86331f', 0.85, vary='#7a2d1b', vary_scale=14)
M['trStone'] = cavity(material('trStone', '#ddcfae', 0.65, vary='#d1c19d', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.5)
M['trTile'] = banded(material('trTile', '#a8503c', 0.7, vary='#984434', vary_scale=12), 'Z', 130.0, strength=0.3)
M['trCopper'] = material('trCopper', '#63a688', 0.5, vary='#579a7c', vary_scale=12, metallic=0.2)
M['trLead'] = material('trLead', '#6f7377', 0.5, vary='#62666a', vary_scale=12, metallic=0.3)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

X, Y, H = 24.0, 20.0, 16.0                                                                      # half length and width, the eaves
TX0, TX1, TY0, TY1 = 15.0, 24.6, -20.6, -11.0                                                   # the tower at the front right corner
OUT = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]

# ------------------------------------------------------------------ the quadrangle's walls, niches and windows
CY = 10.0                                                                                       # the courtyard's half width (the wings are 10 m deep)
for x0, y0, x1, y1 in ((-X, -Y, X, -CY), (-X, CY, X, Y), (-X, -CY - 0.5, -X + 10.0, CY + 0.5), (X - 10.0, -CY - 0.5, X, CY + 0.5)):
    K.box('brick', x0, y0, x1, y1, -0.2, H)
for k in range(8):                                                                               # the windows round the courtyard the camera sees into
    x = -X + 10.0 + 28.0 * (k + 0.5) / 8
    for z in (2.0, 6.2, 10.6):
        K.window(x, CY, z, 1.3, 2.5, 0.0, -1.0, frame='stone', glass='glass', depth=0.4)
for k in range(4):
    y = -CY + 20.0 * (k + 0.5) / 4
    for z in (2.0, 6.2, 10.6):
        K.window(X - 10.0, y, z, 1.3, 2.5, -1.0, 0.0, frame='stone', glass='glass', depth=0.4)
K.plinth('stone', OUT, h=1.0, out=0.3)
K.cornice('stone', OUT, H + 0.4, out=0.7, h=0.9)
for (ax, ay), (bx, by) in zip(OUT, OUT[1:] + OUT[:1]):
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    n = round(length / 4.8) | 1                                                                  # odd, so a niche stands in the middle
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        if TX0 - 2.0 < x < TX1 + 1.0 and y < TY1 + 1.0:
            continue
        middle = abs(x) < 1.0 and abs(y) > Y - 1 or abs(y) < 1.0 and abs(x) > X - 1
        K.opening('niche', x, y, 1.0, 3.3, 14.4, nx, ny, 'pointed', 0.22)
        for z in (5.4, 10.0):
            K.window(x, y, z, 1.4, 2.7, nx, ny, frame='stone', glass='glass', hood='cornice', depth=0.42)
        if middle and ny < 0:
            K.portal(x, y, 0.0, 2.4, 3.6, nx, ny, orders=2, shape='round', frame='stone', inner='stone', step=0.4)
        else:
            K.window(x, y, 1.6, 1.4, 2.4, nx, ny, frame='stone', glass='glass', depth=0.42)

# the Mannerist gables in the middle of each front, standing out over the eaves: stepped, coped, with obelisks and windows
GW, GR, GS = 5.0, 9.0, 3                                                                        # half width, rise, steps


def step_top(u):
    sw, sh = GW / (GS + 0.5), GR / (GS + 1)
    i = int((GW - abs(u)) / sw)
    return GR if i >= GS else (i + 1) * sh


for x0, y0, x1, y1 in ((-GW, -Y, GW, -Y), (GW, Y, -GW, Y), (-X, GW, -X, -GW), (X, -GW, X, GW)):
    length = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / length, -(x1 - x0) / length
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    K.stepped_gable('brick', x0, y0, x1, y1, H + 0.3, GR, steps=GS, d0=-1.2, d1=0.9, coping='stone')
    K.relief('stone', cx, cy, nx, ny, -0.1, 1.05, [(-GW - 0.3, H + 0.1), (GW + 0.3, H + 0.1), (GW + 0.3, H + 0.6), (-GW - 0.3, H + 0.6)])
    fx, fy = cx + nx * 0.9, cy + ny * 0.9
    for u in (-2.0, 2.0):
        K.window(fx - ny * u, fy + nx * u, H + 1.6, 1.1, 2.2, nx, ny, frame='stone', glass='glass', depth=0.4)
    K.window(fx, fy, H + 5.0, 0.9, 1.8, nx, ny, shape='round', frame='stone', glass='glass', depth=0.4)
    for u in (-4.29, -2.86, 0.0, 2.86, 4.29):
        K.pinnacle(cx - ny * u + nx * 0.3, cy + nx * u + ny * 0.3, H + 0.3 + step_top(u) + 0.25, 2.2 if u == 0.0 else 1.6, 0.45, shaft='stone', top='stone')

# the hanging corner turrets on their corbels
for cx, cy in ((-X, -Y), (-X, Y), (X, Y)):
    lathe(f'turret{cx:.0f}{cy:.0f}', M['trStone'], [(0.3 * S, 0.0), (1.45 * S, 2.2 * S), (1.45 * S, 9.4 * S), (1.75 * S, 9.4 * S), (1.75 * S, 9.9 * S), (0.0, 9.9 * S)],
          PL.p(cx, cy, H - 3.6), segs=8)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        K.opening('glass', cx + 1.4 * math.cos(a), cy + 1.4 * math.sin(a), H + 1.6, 0.55, 1.6, math.cos(a), math.sin(a), 'round', 0.2)
    lathe(f'cupola{cx:.0f}{cy:.0f}', M['trCopper'], [(r * S, z * S) for r, z in ((1.6, 0.0), (1.75, 0.7), (1.4, 1.6), (0.55, 2.3), (0.45, 2.9), (0.75, 3.4), (0.0, 4.6))],
          PL.p(cx, cy, H + 6.3), segs=16, smooth=True)
    lathe(f'cupolaBall{cx:.0f}{cy:.0f}', M['gold'], [(0.0, 0.0), (0.3 * S, 0.2 * S), (0.0, 0.6 * S)], PL.p(cx, cy, H + 10.8), segs=10, smooth=True)

# ------------------------------------------------------------------ the roofs and dormers
RISE = 7.5
for y0, y1 in ((-Y, -Y + 10.0), (Y - 10.0, Y)):
    K.hip('tile', -X, y0, X, y1, H + 0.35, RISE, over=0.8)
for x0, x1 in ((-X, -X + 10.0), (X - 10.0, X)):
    K.hip('tile', x0, -Y + 4.0, x1, Y - 4.0, H + 0.35, RISE, over=0.8)
for x in (-19.0, -13.5, -8.5, 8.5, 12.5):
    K.dormer(x, -Y + 2.0, H + 3.2, 1.2, 1.5, 0.0, -1.0, wall='brick', roof='tile', glass='glass', out=1.2)
for y in (-13.0, 11.0, 15.5):
    K.dormer(-X + 2.0, y, H + 3.2, 1.2, 1.5, -1.0, 0.0, wall='brick', roof='tile', glass='glass', out=1.2)

# ------------------------------------------------------------------ the tower
TOWER = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
TH = 38.0
K.box('brick', TX0, TY0, TX1, TY1, -0.2, TH)
K.plinth('stone', TOWER, h=1.0, out=0.3)
for z in (H + 0.4, 27.0):
    K.string_course('stone', TOWER, z, out=0.3, h=0.45)
for nx, ny, px, py, w in ((0.0, -1.0, (TX0 + TX1) / 2, TY0, TX1 - TX0), (-1.0, 0.0, TX0, (TY0 + TY1) / 2, TY1 - TY0), (1.0, 0.0, TX1, (TY0 + TY1) / 2, TY1 - TY0)):
    tx, ty = -ny, nx
    for u in (-w / 4, w / 4):
        K.opening('niche', px + tx * u, py + ty * u, 1.0, 3.2, 14.6, nx, ny, 'pointed', 0.22)
        K.window(px + tx * u, py + ty * u, 6.0, 1.3, 2.6, nx, ny, frame='stone', glass='glass', depth=0.42)
        K.opening('niche', px + tx * u, py + ty * u, H + 1.6, 3.2, 8.4, nx, ny, 'pointed', 0.22)
        K.window(px + tx * u, py + ty * u, H + 3.2, 1.2, 4.2, nx, ny, shape='pointed', frame='stone', glass='glass', bars=False, depth=0.42)
        K.opening('dark', px + tx * u, py + ty * u, 29.2, 1.6, 5.4, nx, ny, 'pointed', 0.35)
        K.opening('stone', px + tx * u, py + ty * u, 29.2, 0.22, 4.0, nx, ny, 'rect', 0.5)
TCX = (TX0 + TX1) / 2                                                                          # the clock on its front
K.opening('stone', TCX, TY0, 34.4, 3.0, 3.0, 0.0, -1.0, 'round', 0.45)
K.opening('white', TCX, TY0, 34.65, 2.5, 2.5, 0.0, -1.0, 'round', 0.55)
for k in range(12):
    a = 2 * math.pi * k / 12
    K.blob('gold', TCX + 1.05 * math.cos(a), TY0 - 0.3, 35.9 + 1.05 * math.sin(a), 0.1)
K.relief('gold', TCX, TY0, 0.0, -1.0, 0.25, 0.33, [(-0.07, 35.9), (0.07, 35.9), (0.07, 36.9), (-0.07, 36.9)])
K.relief('gold', TCX, TY0, 0.0, -1.0, 0.25, 0.33, [(0.0, 35.83), (0.7, 35.83), (0.7, 35.97), (0.0, 35.97)])
K.cornice('stone', TOWER, TH + 0.6, out=0.8, h=1.0)
GAL = offset_outline(TOWER, 0.5)
K.parapet(GAL, TH + 0.6, closed=True, h=1.2, spacing=0.7, role='stone')
for cx, cy in TOWER:                                                                              # the bartizans and the low roof
    lathe(f'bartizan{cx:.0f}{cy:.0f}', M['trBrick'], [(0.3 * S, 0.0), (1.1 * S, 1.6 * S), (1.1 * S, 4.4 * S)], PL.p(cx, cy, TH - 2.8), segs=10)
    lathe(f'bartizanRing{cx:.0f}{cy:.0f}', M['trStone'], [(1.3 * S, 0.0), (1.3 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(cx, cy, TH + 1.6), segs=10)
    K.spire(cx, cy, TH + 2.0, 1.25, 3.4, M['trCopper'], sides=10, finial='ball', name=f'bartizanCap{cx:.0f}{cy:.0f}')
K.box('brick', TX0 + 2.0, TY0 + 2.0, TX1 - 2.0, TY1 - 2.0, TH, TH + 2.6)
K.hip('lead', TX0 + 2.0, TY0 + 2.0, TX1 - 2.0, TY1 - 2.0, TH + 2.6, 2.6, over=0.4)
lathe('towerFlagpole', M['iron'], [(0.08 * S, 0.0), (0.08 * S, 4.0 * S)], PL.p((TX0 + TX1) / 2, (TY0 + TY1) / 2, TH + 5.1), segs=6)

# ------------------------------------------------------------------ the market square: lamps, a tree, people
for x, y in ((-14.0, -27.0), (8.0, -27.0), (-30.0, -8.0), (29.0, 4.0)):
    if PL.r(x, y) < PL.reach - 3.0:
        K.lamp(x, y, 4.2)
for x, y in ((-30.0, 14.0),):
    if PL.r(x, y) < PL.reach - 4.0:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=9.0 * S, r=3.2 * S, mat='leaf')
K.people([(rng.uniform(-24.0, 24.0), rng.uniform(-34.0, -23.0)) for _ in range(16)] + [(rng.uniform(-33.0, -27.0), rng.uniform(-16.0, 8.0)) for _ in range(4)],
         PL.people_scale(), seed=1603)

K.build({'brick': M['trBrick'], 'niche': M['trNiche'], 'stone': M['trStone'], 'tile': M['trTile'], 'lead': M['trLead'], 'glass': M['window'],
         'dark': M['shadow'], 'door': M['door'], 'white': M['white'], 'gold': M['gold'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('torun')

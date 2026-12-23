# The Palacio de Cristal in Madrid's Retiro Park (Velazquez Bosco, 1887), in the high-quality look (hq.py,
# parts.py), laid out in metres: the glass and iron pavilion on its brick base faced with blue and white
# tiles and capped in stone; its long hall of glass walls between iron mullions and transoms under a glass
# barrel roof on iron ribs and purlins; the taller crossing with the four-sided glass dome on its ribs and
# rings and the little glazed lantern with its finial; the portico of Ionic columns in front, its
# entablature and glass pediment framed in iron, the glazed doorway behind; the wide stone stair going
# down into the lake. The lake in front in its stone coping, with its tall jet and four small ones and the
# two bald cypresses growing in the water; the gravel walks round it, lamps, people; the park's trees kept
# back behind and beside the pavilion. The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P crystal-palace-retiro.py -- crystal-palace-retiro-1024.png 1024 crystal-palace-retiro.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.036, origin=(0.0, -6.0))
S = PL.S

M['crGlass'] = material('crGlass', '#9cc8dc', 0.06, vary='#b6dbe8', vary_scale=6, coat=0.6)
M['crIron'] = material('crIron', '#55636f', 0.45, metallic=0.3)
M['crBrick'] = material('crBrick', '#c98a5e', 0.85, vary='#bd7d52', vary_scale=60, bump=0.3, bump_scale=500)
M['crTiles'] = chequer('crTiles', '#f2efe6', '#2f5fa8', scale=1.0 / (0.3 * S))
M['crStone'] = material('crStone', '#e9e3d4', 0.7, vary='#ddd6c6', vary_scale=40, bump=0.15, bump_scale=200)
M['crDark'] = material('crDark', '#3a4c5c', 0.2, coat=0.5)
M['crWater'] = material('crWater', '#4f8f96', 0.05, vary='#5c9da3', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['crSpray'] = material('crSpray', '#f6fbfd', 0.55, vary='#e2eff3', vary_scale=18, bump=0.35, bump_scale=55, sss=0.3, emission=('#ffffff', 0.3))
M['crLawn'] = material('crLawn', '#6f9c48', 0.95, vary='#7ea852', vary_scale=14, bump=0.3, bump_scale=200)
M['crGravel'] = material('crGravel', '#d8ccb2', 0.9, vary='#cdc0a5', vary_scale=200, bump=0.3, bump_scale=600)
M['crTree'] = material('crTree', '#4a7a37', 0.85, vary='#578a40', vary_scale=14, bump=0.5, bump_scale=120)
M['crCypress'] = material('crCypress', '#5d7f3a', 0.85, vary='#6a8c44', vary_scale=14, bump=0.5, bump_scale=140)
M['crLamp'] = material('crLamp', '#f3e2b0', 0.3)

LX, LY, LA, LB = 0.0, -26.0, 24.0, 11.0      # the lake: its centre and half-axes
WATER = -0.6


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def in_lake(X, Y, grow=0.0):
    return ((X - LX) / (LA + grow)) ** 2 + ((Y - LY) / (LB + grow)) ** 2 < 1.0


def ground(X, Y):
    if in_lake(X, Y, 0.3):
        return WATER
    return 0.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if in_lake(X, Y, 0.3):
        return 0
    if in_lake(X, Y, 4.5) or (abs(X) < 31.0 and -9.0 < Y < 20.0) or abs(X) < 2.5:
        return 1
    return 2


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['crWater'], M['crGravel'], M['crLawn']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ring(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def barrel(y0, y1, z, rise, grow=0.0, n=16):
    """A barrel roof's end profile as (y, z) points: half an ellipse from y0 to y1, rising `rise` from z."""
    yc, hw = (y0 + y1) / 2, (y1 - y0) / 2 + grow
    return [(yc - hw * math.cos(math.pi * t / n), z + (rise + grow) * math.sin(math.pi * t / n)) for t in range(n + 1)]


def mullions(ax, ay, bx, by, nx, ny, z0, z1, step, transoms):
    """Iron glazing bars on a glass wall from (ax, ay) to (bx, by), facing (nx, ny): uprights every `step`
    metres and transoms at the heights given."""
    length = math.hypot(bx - ax, by - ay)
    n = int(length / step)
    for k in range(1, n):
        t = k / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        K.relief('iron', px, py, nx, ny, -0.05, 0.12, [(-0.08, z0), (0.08, z0), (0.08, z1), (-0.08, z1)])
    mx, my = (ax + bx) / 2, (ay + by) / 2
    for z in transoms:
        K.relief('iron', mx, my, nx, ny, -0.05, 0.1, [(-length / 2, z - 0.06), (length / 2, z - 0.06), (length / 2, z + 0.06), (-length / 2, z + 0.06)])


# ------------------------------------------------------------------ the brick base with its tiles and stone coping
HX, HY0, HY1 = 26.0, 0.0, 15.0              # the long hall
CXH, CY0, CY1 = 8.5, -1.0, 16.0             # the crossing
K.box('brick', -HX - 0.4, HY0 - 0.4, HX + 0.4, HY1 + 0.4, -0.5, 1.6)
K.box('brick', -CXH - 0.4, CY0 - 0.4, CXH + 0.4, CY1 + 0.4, -0.5, 1.65)
K.band('stone', ring(-HX - 0.4, HY0 - 0.4, HX + 0.4, HY1 + 0.4), 1.35, 1.6, 0.12)
K.band('stone', ring(-CXH - 0.4, CY0 - 0.4, CXH + 0.4, CY1 + 0.4), 1.4, 1.65, 0.12)
for k in range(8):
    x = 9.9 + 2.0 * k
    for sx in (-1.0, 1.0):
        K.relief('tiles', sx * x, HY0 - 0.4, 0.0, -1.0, -0.05, 0.06, [(-0.7, 0.3), (0.7, 0.3), (0.7, 1.15), (-0.7, 1.15)])
for k in range(7):
    y = HY0 + 1.2 + 2.0 * k
    K.relief('tiles', -HX - 0.4, y, -1.0, 0.0, -0.05, 0.06, [(-0.7, 0.3), (0.7, 0.3), (0.7, 1.15), (-0.7, 1.15)])

# ------------------------------------------------------------------ the long hall: glass walls, iron bars, the barrel roof
K.box('glass', -HX, HY0, HX, HY1, 1.6, 8.6)
K.band('iron', ring(-HX, HY0, HX, HY1), 1.6, 1.9, 0.1)
K.band('iron', ring(-HX, HY0, HX, HY1), 8.3, 8.9, 0.2)
for sx in (-1.0, 1.0):
    xa, xb = sorted((sx * CXH, sx * HX))
    mullions(xa, HY0, xb, HY0, 0.0, -1.0, 1.9, 8.3, 1.7, (4.4, 6.6))
    mullions(sx * HX, HY0, sx * HX, HY1, sx, 0.0, 1.9, 8.3, 1.7, (4.4, 6.6))
K.prism_x('glass', -HX, HX, barrel(HY0, HY1, 8.9, 4.0))
for k in range(21):
    x = -HX + 2.6 * k
    if abs(x) > CXH - 0.5:
        K.prism_x('iron', x - 0.1, x + 0.1, barrel(HY0 - 0.08, HY1 + 0.08, 8.85, 4.0, 0.08))
for t in (2, 4, 6, 8, 10, 12, 14):
    y, z = barrel(HY0, HY1, 8.9, 4.0)[t]
    for sx in (-1.0, 1.0):
        xa, xb = sorted((sx * CXH, sx * HX))
        bar(f'purlin{t}{sx:+.0f}', M['crIron'], PL.p(xa, y, z + 0.05), PL.p(xb, y, z + 0.05), 0.07 * S)
    bar(f'endRib{t}', M['crIron'], PL.p(-HX - 0.05, (HY0 + HY1) / 2, 8.9), PL.p(-HX - 0.05, y, z), 0.06 * S)
    bar(f'endRibE{t}', M['crIron'], PL.p(HX + 0.05, (HY0 + HY1) / 2, 8.9), PL.p(HX + 0.05, y, z), 0.06 * S)

# ------------------------------------------------------------------ the crossing and its dome
DCX, DCY = 0.0, (CY0 + CY1) / 2
K.box('glass', -CXH, CY0, CXH, CY1, 1.65, 14.0)
K.band('iron', ring(-CXH, CY0, CXH, CY1), 1.65, 1.95, 0.1)
K.band('iron', ring(-CXH, CY0, CXH, CY1), 13.4, 14.2, 0.3)
K.band('iron', ring(-CXH, CY0, CXH, CY1), 8.9, 9.2, 0.12)
mullions(-CXH, CY0, CXH, CY0, 0.0, -1.0, 1.95, 13.4, 1.7, (4.4, 6.6, 9.05, 11.4))
for sx in (-1.0, 1.0):
    mullions(sx * CXH, CY0, sx * CXH, HY0, sx, 0.0, 1.95, 13.4, 1.0, (4.4, 6.6, 9.05, 11.4))
    mullions(sx * CXH, HY0, sx * CXH, HY1, sx, 0.0, 9.2, 13.4, 1.7, (11.4,))
    mullions(sx * CXH, HY1, sx * CXH, CY1, sx, 0.0, 1.95, 13.4, 1.0, (4.4, 6.6, 9.05, 11.4))
for sx in (-1.0, 1.0):
    for sy, yy in ((-1.0, CY0), (1.0, CY1)):
        K.box('iron', sx * CXH - 0.25, yy - 0.25, sx * CXH + 0.25, yy + 0.25, 1.65, 14.2)
        K.pinnacle(sx * (CXH - 0.2), yy - sy * 0.2, 14.2, 1.6, 0.45, shaft='iron', top='iron')
DZ, DH, DW = 14.2, 8.0, 8.4                  # the dome: its foot, height and half-width
PROFILE = [(max(1.7, DW * math.sqrt(max(0.0, 1.0 - (k / 12) ** 2))), DH * k / 12) for k in range(12)] + [(1.7, DH)]
DOME_AT = PL.p(DCX, DCY, 0.0)
DOME_M = Matrix.Translation(DOME_AT) @ Matrix.Rotation(math.radians(45.0), 4, 'Z') @ Matrix.Translation(-DOME_AT)
lathe('domeGlass', M['crGlass'], [(hw * math.sqrt(2.0) * S, z * S) for hw, z in PROFILE], PL.p(DCX, DCY, DZ), segs=4, matrix=DOME_M)
for j in range(4):
    a = math.radians(90.0 * j)
    c, s_ = math.cos(a), math.sin(a)
    for u in (-1.0, -0.5, 0.0, 0.5):
        pts = [PL.p(DCX + (hw + 0.08) * c - u * hw * s_, DCY + (hw + 0.08) * s_ + u * hw * c, DZ + z) for hw, z in PROFILE]
        tube(f'domeRib{j}{u:+.1f}', M['crIron'], pts, 0.1 * S)
for k in (3, 6, 9):
    hw, z = PROFILE[k]
    pts = [PL.p(DCX + sx * (hw + 0.1), DCY + sy * (hw + 0.1), DZ + z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
    tube(f'domeRing{k}', M['crIron'], pts, 0.09 * S)
LT = DZ + DH
K.box('glass', DCX - 1.5, DCY - 1.5, DCX + 1.5, DCY + 1.5, LT - 0.2, LT + 1.6)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        K.box('iron', DCX + sx * 1.5 - 0.12, DCY + sy * 1.5 - 0.12, DCX + sx * 1.5 + 0.12, DCY + sy * 1.5 + 0.12, LT - 0.2, LT + 1.6)
K.box('iron', DCX - 1.75, DCY - 1.75, DCX + 1.75, DCY + 1.75, LT + 1.6, LT + 1.85)
K.polygon_roof('iron', [(DCX - 1.75, DCY - 1.75), (DCX + 1.75, DCY - 1.75), (DCX + 1.75, DCY + 1.75), (DCX - 1.75, DCY + 1.75)], (DCX, DCY, LT + 3.0), LT + 1.85)
K.blob('iron', DCX, DCY, LT + 3.1, 0.25, 1.0)
K.box('iron', DCX - 0.05, DCY - 0.05, DCX + 0.05, DCY + 0.05, LT + 3.1, LT + 4.0)

# ------------------------------------------------------------------ the portico, its pediment and the doorway
PY0, PY1 = -6.6, CY0
K.box('brick', -8.0, PY0, 8.0, PY1, -0.5, 1.6)
K.band('stone', ring(-8.0, PY0, 8.0, PY1), 1.35, 1.6, 0.12)
K.relief('tiles', -4.0, PY0, 0.0, -1.0, -0.05, 0.06, [(-2.6, 0.3), (2.6, 0.3), (2.6, 1.15), (-2.6, 1.15)])
K.relief('tiles', 4.0, PY0, 0.0, -1.0, -0.05, 0.06, [(-2.6, 0.3), (2.6, 0.3), (2.6, 1.15), (-2.6, 1.15)])
K.colonnade(-6.4, PY0 + 0.8, 6.4, PY0 + 0.8, 6, 1.6, 7.0, 0.4, M['crStone'], cap_mat=M['crStone'], name='porticoFront')
for sx in (-1.0, 1.0):
    K.colonnade(sx * 6.4, PY0 + 3.0, sx * 6.4, PY0 + 3.0, 1, 1.6, 7.0, 0.4, M['crStone'], cap_mat=M['crStone'], name=f'porticoSide{sx:+.0f}')
for k in range(6):
    x = -6.4 + 2.56 * k
    for su in (-1.0, 1.0):
        K.blob('stone', x + su * 0.45, PY0 + 0.8, 8.4, 0.24, 1.0)
K.box('stone', -7.2, PY0 + 0.2, 7.2, PY1, 8.6, 9.3)
K.box('stone', -7.5, PY0 - 0.1, 7.5, PY1, 9.3, 9.65)
K.prism_y('glass', PY0 + 0.3, PY1, [(-7.1, 9.65), (7.1, 9.65), (0.0, 12.4)])                  # the glass pediment in its iron frame
K.box('iron', -7.5, PY0 - 0.05, 7.5, PY0 + 0.3, 9.65, 9.95)
for sx in (-1.0, 1.0):
    K.prism_y('iron', PY0 - 0.05, PY0 + 0.3, [(sx * 7.5, 9.65), (sx * 6.8, 9.65), (0.0, 12.15), (0.0, 12.75)])
for u in (-3.4, 0.0, 3.4):
    K.relief('iron', u, PY0 + 0.3, 0.0, -1.0, 0.0, 0.12, [(-0.07, 9.95), (0.07, 9.95), (0.07, 12.15 - abs(u) * 0.32), (-0.07, 12.15 - abs(u) * 0.32)])
K.window(0.0, CY0, 1.65, 2.6, 4.2, 0.0, -1.0, shape='round', frame='iron', glass='dark', sill=False, bars=False, depth=0.3)
for sx in (-1.0, 1.0):
    K.window(sx * 4.2, CY0, 1.65, 1.6, 3.4, 0.0, -1.0, shape='round', frame='iron', glass='dark', sill=False, bars=False, depth=0.3)

# the stair down into the lake, between its brick cheek walls
STAIR = [(PY0, -1.5), (PY0, 1.6)]
for k in range(11):
    y = PY0 - 0.85 * k
    STAIR += [(y, 1.6 - 0.2 * k), (y - 0.85, 1.6 - 0.2 * k)]
STAIR += [(PY0 - 0.85 * 11, -0.6), (PY0 - 0.85 * 11, -1.5)]
K.prism_x('stone', -6.8, 6.8, STAIR)
for sx in (-1.0, 1.0):
    xa, xb = sorted((sx * 6.8, sx * 8.0))
    K.prism_x('brick', xa, xb, [(PY0 + 0.2, -1.5), (PY0 - 9.5, -1.5), (PY0 - 9.5, -0.2), (PY0 + 0.2, 2.2)])
    K.prism_x('stone', xa - 0.06, xb + 0.06, [(PY0 - 9.5, -0.2), (PY0 + 0.2, 2.2), (PY0 + 0.2, 2.45), (PY0 - 9.5, 0.05)])

# ------------------------------------------------------------------ the lake: its coping, jets and bald cypresses
N = 96
for k in range(N):
    a0, a1 = 2 * math.pi * k / N, 2 * math.pi * (k + 1) / N
    pts = [(LX + LA * math.cos(a0), LY + LB * math.sin(a0)), (LX + (LA + 1.0) * math.cos(a0), LY + (LB + 1.0) * math.sin(a0)),
           (LX + (LA + 1.0) * math.cos(a1), LY + (LB + 1.0) * math.sin(a1)), (LX + LA * math.cos(a1), LY + LB * math.sin(a1))]
    K.solid('stone', pts, -1.2, 0.2)


def jet(name, x, y, h, r):
    """A fountain jet: a frothy white plume tapering to its tip, and the foam where it lands."""
    base = PL.p(x, y, WATER - 0.05)
    lathe(name, M['crSpray'], [(1.5 * r * S, 0.0), (1.1 * r * S, 0.2 * h * S), (0.7 * r * S, 0.55 * h * S), (0.45 * r * S, 0.8 * h * S),
                               (0.28 * r * S, 0.94 * h * S), (0.0, h * S)], base, segs=20, smooth=True)
    lathe(name + 'Foam', M['crSpray'], [(4.6 * r * S, 0.0), (4.4 * r * S, 0.18 * S), (2.6 * r * S, 0.4 * S), (0.0, 0.5 * S)], base, segs=28, smooth=True)


jet('jetMain', LX, LY - 1.0, 8.0, 0.5)
for j, (dx, dy) in enumerate(((-9.0, -1.0), (9.0, -1.0), (-4.5, 4.0), (4.5, 4.0))):
    jet(f'jet{j}', LX + dx, LY + dy, 3.2, 0.26)
for j, sx in enumerate((-1.0, 1.0)):                                            # the bald cypresses in the water
    x, y = sx * 20.0, -22.0
    lathe(f'cypressTrunk{j}', M['trunk'], [(0.9 * S, 0.0), (0.45 * S, 1.2 * S), (0.35 * S, 4.0 * S), (0.0, 4.2 * S)], PL.p(x, y, WATER - 0.1), segs=10)
    lathe(f'cypress{j}', M['crCypress'], [(0.6 * S, 0.0), (2.6 * S, 1.5 * S), (2.4 * S, 5.0 * S), (1.6 * S, 8.5 * S), (0.6 * S, 11.5 * S), (0.0, 12.5 * S)],
          PL.p(x, y, 1.6), segs=16, smooth=True)
    for k in range(6):
        ang = 2 * math.pi * k / 6 + j
        K.blob('cypress', x + 1.7 * math.cos(ang), y + 1.7 * math.sin(ang), 3.6 + 1.4 * (k % 3), 1.2, 0.8)


# ------------------------------------------------------------------ the park kept back: trees, lamps, people
def tree(j, x, y, h):
    bar(f'treeTrunk{j}', M['trunk'], PL.p(x, y, -0.2), PL.p(x, y, h - 3.0), 0.4 * S)
    K.blob('tree', x, y, h - 2.4, 3.0, 0.8)
    for a in range(6):
        ang = 2 * math.pi * a / 6 + j
        K.blob('tree', x + 2.2 * math.cos(ang), y + 2.2 * math.sin(ang), h - 3.0 + 0.3 * (a % 2), 2.1, 0.75)
    K.blob('tree', x + 0.3, y - 0.2, h - 0.9, 2.1, 0.75)


for j, (x, y, h) in enumerate(((-26.0, 24.0, 11.0), (-15.0, 27.0, 12.0), (-4.0, 29.0, 11.5), (7.0, 28.5, 12.0), (18.0, 26.5, 11.0), (28.0, 22.0, 10.5),
                               (-34.0, 12.0, 10.0), (34.0, 12.0, 10.0), (-35.0, 1.0, 9.5), (35.0, 1.0, 9.5), (-35.0, -10.0, 9.0), (35.0, -10.0, 9.0))):
    if PL.r(x, y) + 4.0 < PL.reach - 0.6:
        tree(j, x, y, h)
for x, y in ((-12.0, -8.5), (12.0, -8.5), (-27.0, -18.0), (27.0, -18.0), (-14.0, -38.5), (14.0, -38.5)):
    K.lamp(x, y, h=3.8, role='iron')
SPOTS = [(-4.0, -9.0, 0.6), (3.0, -11.5, 0.0), (-2.0, -4.0, 1.6), (5.0, -3.5, 1.6), (-16.0, -9.0), (18.0, -9.5), (-24.0, -13.0), (26.0, -14.0),
         (-28.0, -24.0), (28.0, -28.0), (-20.0, -37.0), (-6.0, -39.5), (8.0, -39.0), (20.0, -36.5), (-29.0, 3.0), (29.0, 6.0)]
K.people(SPOTS, PL.people_scale(), seed=1887)
K.build({'glass': M['crGlass'], 'iron': M['crIron'], 'brick': M['crBrick'], 'tiles': M['crTiles'], 'stone': M['crStone'], 'dark': M['crDark'],
         'tree': M['crTree'], 'cypress': M['crCypress'], 'lampGlass': M['crLamp']})

# turned a little so the portico, the stair and the lake face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('crystal-palace-retiro')

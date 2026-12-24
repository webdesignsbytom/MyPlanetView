# The Medina of Marrakesh, Morocco, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and
# kept low, as a museum model: the ochre rammed-earth ramparts across the front with their square towers, pointed
# merlons and rows of putlog holes, and before them, big and front-on, Bab Agnaou, the carved stone gate, its
# horseshoe arch in bands of carving inside the square frame and the inscription band above; behind the walls the
# medina's flat-roofed riads in their alleys, each round its courtyard of zellige with an orange tree, doors and
# small barred windows to the lanes, green-tiled awnings and stair huts on the roof terraces; set back to one side
# the Kasbah Mosque's small minaret with its green tile panels and gilt finial over its green-tiled prayer hall; in
# front the paved square at the gate, the road under the walls, date palms, olive trees and people.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P medina-of-marrakesh.py -- medina-of-marrakesh-1024.png 1024 medina-of-marrakesh.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.042)
S = PL.S
WALL_Y0, WALL_Y1, WALL_H, WALL_X = -6.0, -3.5, 8.5, 31.0   # the ramparts' front and back faces, height and half length
TOWERS = (-27.0, -13.5, 13.5, 27.0)                       # the towers' middles along the wall
GATE_Y, GATE_W, GATE_H = -9.0, 6.5, 11.0                  # Bab Agnaou's face, half width and height
MOSQUE = (9.5, 13.5, 20.0, 23.0)                         # the Kasbah Mosque's prayer hall
MINARET = (20.0, 17.0, 4.0, 12.5)                          # the minaret's corner, width and shaft height

# ------------------------------------------------------------------ materials
OCHRE = material('mmOchre', '#c4825a', 0.9, vary='#b87650', vary_scale=40, bump=0.25, bump_scale=300)
RIAD = material('mmRiad', '#d49a6a', 0.9, vary='#c98f61', vary_scale=40, bump=0.2, bump_scale=300)
RIAD2 = material('mmRiad2', '#c98a5d', 0.9, vary='#bd8054', vary_scale=40, bump=0.2, bump_scale=300)
RIAD3 = material('mmRiad3', '#dcae84', 0.9, vary='#d1a379', vary_scale=40, bump=0.2, bump_scale=300)
GATE = material('mmGate', '#a48d78', 0.85, vary='#97806b', vary_scale=60, bump=0.3, bump_scale=500)
TRIM = material('mmTrim', '#ddd0b8', 0.8, vary='#d3c5ab', vary_scale=60, bump=0.2, bump_scale=500)
CARVE = material('mmCarve', '#6f5e4c', 0.9, vary='#635342', vary_scale=200, bump=0.8, bump_scale=1800)   # the carved spandrels
DARK = material('mmDark', '#2a2624', 0.9)
GREEN = material('mmGreen', '#2f7d5a', 0.35, vary='#2a7050', vary_scale=150)
ZELLIGE = material('mmZellige', '#e8dcc4', 0.4, vary='#d9e0d0', vary_scale=900)
LANE = material('mmLane', '#d2ad86', 0.95, vary='#c9a27a', vary_scale=40, bump=0.15, bump_scale=200)
DOOR = material('mmDoor', '#5a3a22', 0.7)
PALM = material('mmPalm', '#4f8a3a', 0.7, vary='#447a32', vary_scale=60)
FRUIT = material('mmFruit', '#e8901e', 0.5)

# ------------------------------------------------------------------ the ground: dry gardens outside the walls
land = Land(grass=('#7d8f45', '#6f8240'), earth='#b98a5e', cut='#a77a52')
land.build()
K = Kit(PL)
lr = random.Random(11)


def horseshoe(j, zs, r, steps=16):
    """(u, z) points of a horseshoe arch: jambs at +-j from the ground to the springing at zs, then the arc of
    radius r, wider than the jambs, closing in again down to them."""
    a0 = math.acos(min(1.0, j / r))
    zc = zs + r * math.sin(a0)
    return [(-j, 0.0), (j, 0.0)] + [(r * math.cos(-a0 + (math.pi + 2.0 * a0) * k / steps), zc + r * math.sin(-a0 + (math.pi + 2.0 * a0) * k / steps))
                                    for k in range(steps + 1)]


def band_between(outer, inner):
    """The band between two arch outlines, as one (u, z) outline open at the foot."""
    return [outer[1]] + outer[2:] + [outer[0], inner[0]] + list(reversed(inner[2:])) + [inner[1]]


# ------------------------------------------------------------------ the ramparts, their towers, merlons and putlog holes
K.box('ochre', -WALL_X, WALL_Y0, WALL_X, WALL_Y1, -0.3, WALL_H)
K.merlons([(-WALL_X, WALL_Y0 + 0.35), (WALL_X, WALL_Y0 + 0.35)], WALL_H, closed=False, w=0.9, h=1.2, step=1.8, depth=0.6, role='ochre', caps='ochre')
for tx in TOWERS:
    out = [(tx - 3.5, -11.5), (tx + 3.5, -11.5), (tx + 3.5, WALL_Y1), (tx - 3.5, WALL_Y1)]
    K.box('ochre', tx - 3.5, -11.5, tx + 3.5, WALL_Y1, -0.3, 11.0)
    K.merlons([(x, y + (0.35 if y < -7.0 else -0.35)) for x, y in out], 11.0, closed=True, w=0.9, h=1.2, step=1.8, depth=0.6, role='ochre', caps='ochre')
    for z in (3.0, 6.0, 9.0):
        for u in (-1.6, 1.6):
            K.opening('dark', tx + u, -11.5, z, 0.3, 0.3, 0.0, -1.0, 'rect', 0.08)
x = -WALL_X + 1.0
while x < WALL_X - 1.0:
    if abs(x) > GATE_W + 0.4 and all(abs(x - tx) > 3.9 for tx in TOWERS):
        for z in (2.6, 5.6):
            K.opening('dark', x, WALL_Y0, z, 0.3, 0.3, 0.0, -1.0, 'rect', 0.08)
    x += 2.4

# ------------------------------------------------------------------ Bab Agnaou: the carved gate, front-on
K.box('gate', -GATE_W, GATE_Y, GATE_W, WALL_Y0 + 0.2, -0.3, GATE_H)
GO = [(-GATE_W, GATE_Y), (GATE_W, GATE_Y), (GATE_W, WALL_Y0), (-GATE_W, WALL_Y0)]
K.band('trim', GO, GATE_H - 0.5, GATE_H, 0.3)
K.band('gate', GO, -0.3, 0.6, 0.25)
K.relief('carve', 0.0, GATE_Y, 0.0, -1.0, -0.1, 0.06, [(-4.4, 0.0), (4.4, 0.0), (4.4, 8.3), (-4.4, 8.3)])          # the carved spandrels
K.relief('dark', 0.0, GATE_Y, 0.0, -1.0, -0.1, 0.1, horseshoe(1.65, 3.8, 1.9))                                     # the arch's way through
ARCH = [horseshoe(1.65 + t, 3.8, 1.9 + t) for t in (0.0, 0.45, 0.9, 1.3)]
for k in range(3):
    K.relief('trim' if k % 2 == 0 else 'gate', 0.0, GATE_Y, 0.0, -1.0, -0.1, 0.22 + 0.08 * k, band_between(ARCH[k + 1], ARCH[k]))
K.relief('trim', 0.0, GATE_Y, 0.0, -1.0, -0.1, 0.35,
         [(-5.2, 0.0), (-5.2, 9.0), (5.2, 9.0), (5.2, 0.0), (4.6, 0.0), (4.6, 8.4), (-4.6, 8.4), (-4.6, 0.0)])          # the square frame round the arch
K.relief('trim', 0.0, GATE_Y, 0.0, -1.0, -0.1, 0.22, [(-5.2, 9.3), (5.2, 9.3), (5.2, 9.9), (-5.2, 9.9)])               # the inscription band
for u in (-3.4, -1.7, 0.0, 1.7, 3.4):
    K.relief('carve', 0.0, GATE_Y, 0.0, -1.0, -0.1, 0.3, [(u - 0.5, 9.42), (u + 0.5, 9.42), (u + 0.5, 9.78), (u - 0.5, 9.78)])


# ------------------------------------------------------------------ the riads behind the walls, round their courtyards
def riad(x0, y0, x1, y1, h, k):
    """A riad or a plain house from (x0, y0) to (x1, y1), h high: round a courtyard of zellige with an orange tree
    when big enough, its roof terrace walled by a parapet, its door and small barred windows on the lane in front."""
    role = ('riad', 'riad2', 'riad3')[k % 3]
    w, d = x1 - x0, y1 - y0
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if min(w, d) >= 6.5:
        cs = 0.21 * min(w, d)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        K.box(role, x0, y0, x1, cy - cs, -0.2, h)
        K.box(role, x0, cy + cs, x1, y1, -0.2, h)
        K.box(role, x0, cy - cs, cx - cs, cy + cs, -0.2, h)
        K.box(role, cx + cs, cy - cs, x1, cy + cs, -0.2, h)
        K.box('zellige', cx - cs, cy - cs, cx + cs, cy + cs, -0.2, 0.25)
        K.band(role, [(cx - cs, cy - cs), (cx + cs, cy - cs), (cx + cs, cy + cs), (cx - cs, cy + cs)], h - 0.1, h + 0.5, 0.3)
        K.orange_tree(cx, cy, h=h + 0.8, r=1.4, name=f'mmOrange{k}')              # its crown over the roofs
        K.band('green', [(cx - cs, cy - cs), (cx + cs, cy - cs), (cx + cs, cy + cs), (cx - cs, cy + cs)], h - 0.6, h - 0.2, 0.7)   # the green-tiled eaves round the court
    else:
        K.box(role, x0, y0, x1, y1, -0.2, h)
    K.band(role, out, h - 0.1, h + 0.7, -0.3)
    dx = x0 + w * lr.uniform(0.3, 0.7)
    K.opening('door', dx, y0, 0.12, 1.2, 2.3, 0.0, -1.0, 'round', 0.3)
    if k % 2 == 0:
        K.prism_x('green', dx - 1.1, dx + 1.1, [(y0 + 0.1, 3.1), (y0 - 0.8, 2.7), (y0 + 0.1, 2.7)])
    for u in ((0.2, 0.8) if w > 7.0 else (0.5,)):
        wx = x0 + w * u
        if abs(wx - dx) > 1.3:
            K.window(wx, y0, h - 2.6, 0.8, 1.1, 0.0, -1.0, frame='trim', glass='dark', sill=False, bars=True, depth=0.25)
    if k % 3 == 0:
        K.box(role, x1 - 2.8, y1 - 2.8, x1 - 0.4, y1 - 0.4, h - 0.1, h + 2.2)                                         # the roof's stair hut
    elif k % 3 == 1:
        xr = x0 + min(4.0, w - 0.8)
        K.box(role, x0 + 0.4, y1 - 3.0, xr, y1 - 0.4, h - 0.1, h + 2.5)                                                 # a rooftop room
        K.prism_x('green', x0 + 0.2, xr + 0.2, [(y1 - 3.4, h + 2.45), (y1 - 0.2, h + 3.0), (y1 - 0.2, h + 2.45)])
        K.opening('door', (x0 + 0.4 + xr) / 2, y1 - 3.0, h, 0.9, 1.9, 0.0, -1.0, 'round', 0.25)


def clear_of_mosque(x0, y0, x1, y1):
    m = MOSQUE
    return x1 < m[0] - 2.0 or x0 > MINARET[0] + MINARET[2] + 2.0 or y1 < m[1] - 2.0 or y0 > m[3] + 2.0


k = 0
for cx0, cx1 in ((-35.5, -28.5), (-26.5, -19.5), (-17.5, -10.5), (-8.5, -1.5), (1.5, 8.5), (10.5, 17.5), (19.5, 26.5), (28.5, 35.5)):
    for cy0, cy1 in ((-1.5, 5.5), (7.5, 14.5), (16.5, 23.5), (25.5, 32.5)):
        x0, x1, y0, y1 = cx0 + lr.uniform(0.0, 0.8), cx1 - lr.uniform(0.0, 0.8), cy0, cy1 - lr.uniform(0.0, 1.0)
        while max(math.hypot(x, y) for x in (x0, x1) for y in (y0, y1)) > 33.5 and x1 - x0 >= 3.5 and y1 - y0 >= 3.5:
            if y1 - y0 > 4.5:
                y1 -= 1.0
            elif x0 < 0.0:
                x0 += 1.0
            else:
                x1 -= 1.0
        if x1 - x0 >= 3.5 and y1 - y0 >= 3.5 and clear_of_mosque(x0, y0, x1, y1):
            riad(x0, y0, x1, y1, lr.choice((5.5, 6.0, 6.5, 7.5)), k)
            k += 1

# ------------------------------------------------------------------ the Kasbah Mosque: its green-tiled prayer hall and small minaret
mx0, my0, mx1, my1 = MOSQUE
K.box('riad2', mx0, my0, mx1, my1, -0.2, 6.5)
for b in range(3):
    xa, xb = mx0 + (mx1 - mx0) * b / 3, mx0 + (mx1 - mx0) * (b + 1) / 3
    K.prism_y('green', my0 - 0.4, my1 + 0.4, coursed_profile(xa - 0.3, xb + 0.3, 6.4, (xa + xb) / 2, 8.6, 5, lip=0.1))
K.opening('door', (mx0 + mx1) / 2, my0, 0.12, 1.6, 3.0, 0.0, -1.0, 'round', 0.3)
qx, qy, qw, qh = MINARET
K.box('ochre', qx, qy, qx + qw, qy + qw, -0.2, qh)
QO = [(qx, qy), (qx + qw, qy), (qx + qw, qy + qw), (qx, qy + qw)]
for (fx, fy), (nx, ny) in (((qx + qw / 2, qy), (0.0, -1.0)), ((qx + qw, qy + qw / 2), (1.0, 0.0)), ((qx + qw / 2, qy + qw), (0.0, 1.0)), ((qx, qy + qw / 2), (-1.0, 0.0))):
    K.relief('green', fx, fy, nx, ny, -0.1, 0.1, [(-1.5, 6.6), (1.5, 6.6), (1.5, 11.6), (-1.5, 11.6)])               # the green tile panels
    K.opening('dark', fx, fy, 2.6, 0.7, 1.5, nx, ny, 'round', 0.4)
    K.opening('dark', fx, fy, 4.6, 0.7, 1.5, nx, ny, 'round', 0.4)
K.band('trim', QO, qh - 0.4, qh, 0.25)
K.merlons([(qx + 0.3, qy + 0.3), (qx + qw - 0.3, qy + 0.3), (qx + qw - 0.3, qy + qw - 0.3), (qx + 0.3, qy + qw - 0.3)], qh, closed=True, w=0.6, h=0.8,
          step=1.2, depth=0.4, role='ochre', caps='ochre')
lx, ly = qx + qw / 2, qy + qw / 2
K.box('ochre', lx - 0.95, ly - 0.95, lx + 0.95, ly + 0.95, qh - 0.1, qh + 2.7)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    K.relief('green', lx + nx * 0.95, ly + ny * 0.95, nx, ny, -0.1, 0.08, [(-0.6, qh + 0.6), (0.6, qh + 0.6), (0.6, qh + 2.2), (-0.6, qh + 2.2)])
lathe('mmMinaretDome', GREEN, [(0.0, 0.0), (1.05 * S, 0.0), (1.0 * S, 0.35 * S), (0.75 * S, 0.8 * S), (0.35 * S, 1.1 * S), (0.0, 1.2 * S)],
      PL.p(lx, ly, qh + 2.6), segs=24, smooth=True)
lathe('mmJamur', M['gold'], [(0.0, 0.0), (0.08 * S, 0.0), (0.08 * S, 0.35 * S), (0.36 * S, 0.5 * S), (0.36 * S, 0.8 * S), (0.08 * S, 0.95 * S),
                             (0.27 * S, 1.08 * S), (0.27 * S, 1.32 * S), (0.07 * S, 1.45 * S), (0.17 * S, 1.53 * S), (0.17 * S, 1.7 * S), (0.0, 1.82 * S)],
      PL.p(lx, ly, qh + 3.7), segs=16, smooth=True)

# ------------------------------------------------------------------ the medina's lanes, the square at the gate and the road under the walls
RL = 34.5
a0 = math.asin(WALL_Y1 / RL)
K.solid('lane', [(RL * math.cos(a0 + (math.pi - 2.0 * a0) * t / 40), RL * math.sin(a0 + (math.pi - 2.0 * a0) * t / 40)) for t in range(41)], -0.1, 0.12)
paving_strip('mmSquare', 0.0, -22.0 * S, 0.0, GATE_Y * S, 22.0 * S, tile=1.8 * S, gap=0.12 * S)
paving_strip('mmRoad', -30.0 * S, -13.5 * S, 30.0 * S, -13.5 * S, 5.0 * S, tile=1.4 * S, gap=0.1 * S)

# ------------------------------------------------------------------ date palms and olive trees in the gardens outside the walls
for k, (px, py, ph) in enumerate(((-11.5, -21.0, 9.0), (12.0, -21.5, 9.5), (-21.0, -18.5, 10.0), (21.5, -19.0, 10.5), (-15.5, -25.5, 7.5), (16.0, -25.0, 8.0))):
    K.palm(px, py, ph, name=f'mmPalm{k}')
K.build({'ochre': OCHRE, 'riad': RIAD, 'riad2': RIAD2, 'riad3': RIAD3, 'gate': GATE, 'trim': TRIM, 'carve': CARVE, 'dark': DARK, 'green': GREEN,
         'zellige': ZELLIGE, 'lane': LANE, 'door': DOOR, 'palm': PALM, 'fruit': FRUIT}, 'mm')
BUILT = [(-32.0, -16.5, 32.0, 0.0), (-11.5, -22.5, 11.5, -9.0)]


def outside(x, y, bx0, by0, bx1, by1):
    """How far tile point (x, y) is outside a rectangle given in metres, tile units."""
    return max(bx0 * S - x, x - bx1 * S, by0 * S - y, y - by1 * S)


def garden(x, y):
    """Above 0 in the gardens outside the walls, clear of the square, the road and the palms."""
    return min([(PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02, (WALL_Y1 * S - y) / 0.02] + [outside(x, y, *b) / 0.02 for b in BUILT])


for k, (cx, cy, r) in enumerate(((-23.0, -24.0, 4.5), (23.0, -25.0, 4.5), (-5.0, -30.0, 2.8), (5.5, -30.5, 2.8))):
    wood(land, lambda x, y, cx=cx, cy=cy, r=r: min(1.0 - math.hypot(x - cx * S, y - cy * S) / (r * S), garden(x, y)), kind='broadleaf', size=0.055,
         density=1.8, cap=8, gaps=0.05, edge=0.05, seed=60 + k, colours=('#6f7d4f', '#7d8a5a', '#66744a'))      # olive trees
grass_drifts(land, garden, size=0.03, cap=2600, seed=41, density=12.0, colours=('#748a40', '#80963f', '#687d3a'))
grass_drifts(land, lambda x, y: min(garden(x, y), (math.hypot(x, y) - 1.3) / 0.03), size=0.018, cap=1200, seed=43, density=25.0,
             colours=('#748a40', '#80963f', '#687d3a'))                 # short tufts out to the rim

# ------------------------------------------------------------------ people at the gate, on the road and in the lanes
SPOTS = [(-4.0, -14.0, 0.1), (3.0, -17.0, 0.1), (-7.0, -19.5, 0.1), (6.5, -11.5, 0.1), (0.5, -21.0, 0.1), (8.5, -18.5, 0.1), (-20.0, -14.0, 0.1),
         (19.0, -13.0, 0.1), (0.0, -1.0, 0.15), (-12.5, 8.5, 0.15), (12.5, 2.0, 0.15)]
K.people(SPOTS, PL.people_scale(1.5), seed=1985)
R_TURN = Matrix.Rotation(math.radians(-24.0), 4, 'Z')   # the gate and the ramparts front-on to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('medina-of-marrakesh')

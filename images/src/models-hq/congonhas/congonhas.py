# The Sanctuary of Bom Jesus de Matosinhos, Congonhas, Brazil, in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres and kept low, as a museum model: the white baroque church on its hilltop terrace
# at the back, its two square bell towers with soapstone pilasters and cornices, arched belfries and bell-shaped
# caps, the facade's scrolled gable with its soapstone edge, medallion and cross, the carved soapstone doorway and
# the choir windows, the red-tiled nave and chancel with the lower sacristy wings along its sides; the paved
# churchyard in front behind its walled terrace, the stairway climbing to it in the middle; below, the sloping
# garden with the six chapels of the Passion in pairs along the flagged path, palms beside them, colonial houses
# of the town at the sides and woods on the hill behind; pilgrims on the stairs and the path.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P congonhas.py -- congonhas-1024.png 1024 congonhas.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.026)
S = PL.S
Z0 = 4.0                                             # the hilltop terrace's height over the garden, metres
YT = -11.0                                           # the terrace wall's face, metres in front of the facade
WALL_X = 25.0                                        # the terrace wall's half length, metres
STAIR = (4.0, 7.2)                                   # the stairway's half width and its run, metres


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def hill(x, y):
    """The ground, tile units: the garden low in front, the hilltop terrace behind the wall (a sharp step behind
    it, a grassy slope beyond its ends), both falling to the turf top at the rim."""
    yt, wx = YT * S, WALL_X * S
    m = ease((abs(x) - wx) / 0.12)
    front = (1.0 - m) * ease((y - yt) / 0.015) + m * ease((y - yt + 0.05) / 0.3)
    z = Z0 * S * front + 0.002 * math.sin(4.1 * x + 1.7 * y) * (1.0 - front)
    return z * (1.0 - ease((math.hypot(x, y) - 1.25) / 0.2))


# ------------------------------------------------------------------ materials
WHITE = material('cgWhite', '#f1ede3', 0.6, vary='#e8e3d7', vary_scale=40, bump=0.05, bump_scale=300)
SOAP = material('cgSoapstone', '#7f8b7b', 0.55, vary='#727e6f', vary_scale=90, bump=0.25, bump_scale=500)
ROOF = material('cgRoof', '#b8653f', 0.75, vary='#a95a36', vary_scale=120, bump=0.3, bump_scale=600)
DARK = material('cgDark', '#2a2928', 0.9)
STONE = material('cgStone', '#cdc3ae', 0.8, vary='#c1b69f', vary_scale=60, bump=0.2, bump_scale=400)
BLUE = material('cgBlue', '#3a5f96', 0.5)
OCHRE = material('cgOchre', '#d9b25a', 0.7)
PALM = material('cgPalm', '#4f8a3a', 0.7, vary='#447a32', vary_scale=60)

# ------------------------------------------------------------------ the ground: the garden, the hilltop terrace, the woods behind
land = Land(base=hill, grass=('#5a8a36', '#4e7c2f'), earth='#4d6f33', cut='#4a6a31')
land.build()
K = Kit(PL)


def gz(x, y):
    """The ground's height in metres under (x, y) metres."""
    return land.z(x * S, y * S) / S


# ------------------------------------------------------------------ the church, metres, its facade at y = 0, its floor Z0 up
def plinth(outline, h, out):
    """A soapstone plinth round a block of the church, on the terrace."""
    K.band('soap', outline, Z0 - 0.2, Z0 + h, out)
    K.band('soap', outline, Z0 + h - 0.01, Z0 + h + 0.2, out * 0.5)


def tower(sx):
    """A bell tower, sx = -1 left or 1 right: the square shaft with soapstone pilasters, a window, the cornice,
    the belfry stage with an arched opening on each face, its cornice, and the bell-shaped cap with its cross."""
    x0, x1 = sorted((5.0 * sx, 11.0 * sx))
    K.box('white', x0, 0.0, x1, 6.0, Z0 - 0.3, Z0 + 25.4)
    plinth([(x0, 0.0), (x1, 0.0), (x1, 6.0), (x0, 6.0)], 1.0, 0.25)
    K.pilasters(x0, 0.0, x1, 0.0, 1, Z0 + 0.8, Z0 + 19.4, w=0.9, out=0.3, role='soap')
    xo = x1 if sx > 0 else x0
    ya, yb = (6.0, 0.0) if sx < 0 else (0.0, 6.0)                     # along the outer face, its normal outwards
    K.pilasters(xo, ya, xo, yb, 1, Z0 + 0.8, Z0 + 19.4, w=0.9, out=0.3, role='soap')
    K.cornice('soap', [(x0, 0.0), (x1, 0.0), (x1, 6.0), (x0, 6.0)], Z0 + 20.0, out=0.7, h=1.0)
    K.cornice('soap', [(x0, 0.0), (x1, 0.0), (x1, 6.0), (x0, 6.0)], Z0 + 25.8, out=0.6, h=0.9)
    cx = (x0 + x1) / 2
    K.window(cx, 0.0, Z0 + 10.5, 1.2, 2.0, 0.0, -1.0, frame='soap', glass='glass', hood='cornice')
    for (px, py, nx, ny) in ((cx, 0.0, 0.0, -1.0), (cx, 6.0, 0.0, 1.0), (xo, 3.0, sx, 0.0)):
        K.window(px, py, Z0 + 20.9, 2.0, 3.2, nx, ny, shape='round', frame='soap', glass='dark', sill=False, bars=False)
    bell = [(3.4, 0.0), (3.4, 0.35), (3.05, 0.55), (3.1, 1.3), (2.95, 2.1), (2.55, 2.9), (1.95, 3.5), (1.25, 3.95), (0.7, 4.2), (0.55, 4.5),
            (0.75, 4.8), (0.75, 5.3), (0.35, 5.6), (0.0, 5.7)]
    lathe(f'cgBell{sx:+.0f}', SOAP, [(r * S, z * S) for r, z in bell], PL.p(cx, 3.0, Z0 + 25.8), segs=8)
    K.box('soap', cx - 0.12, 2.88, cx + 0.12, 3.12, Z0 + 31.4, Z0 + 33.6)
    K.box('soap', cx - 0.7, 2.88, cx + 0.7, 3.12, Z0 + 32.6, Z0 + 32.85)


for side in (-1.0, 1.0):
    tower(side)

# the nave between and behind the towers, the chancel behind it, the sacristy wings along its sides
K.box('white', -5.0, 0.0, 5.0, 38.0, Z0 - 0.3, Z0 + 15.0)
K.box('white', -4.0, 37.5, 4.0, 47.0, Z0 - 0.3, Z0 + 13.0)
K.cornice('soap', [(-5.0, 0.0), (5.0, 0.0), (5.0, 38.0), (-5.0, 38.0)], Z0 + 15.0, out=0.6, h=0.9)
K.cornice('soap', [(-4.0, 38.0), (4.0, 38.0), (4.0, 47.0), (-4.0, 47.0)], Z0 + 13.0, out=0.5, h=0.8)
K.prism_y('roof', 1.0, 38.5, [(-5.6, Z0 + 14.9), (5.6, Z0 + 14.9), (0.0, Z0 + 20.2)])
K.prism_y('roof', 38.0, 47.6, [(-4.6, Z0 + 12.9), (4.6, Z0 + 12.9), (0.0, Z0 + 17.0)])
for sx in (-1.0, 1.0):
    xa, xb = sorted((5.0 * sx, 9.5 * sx))
    K.box('white', xa, 6.0, xb, 36.0, Z0 - 0.3, Z0 + 8.0)
    plinth([(xa, 6.0), (xb, 6.0), (xb, 36.0), (xa, 36.0)], 0.9, 0.2)
    K.band('soap', [(xa, 6.0), (xb, 6.0), (xb, 36.0), (xa, 36.0)], Z0 + 7.6, Z0 + 8.0, 0.3)
    xo = 9.5 * sx
    K.prism_y('roof', 5.6, 36.4, [(xo + 0.5 * sx, Z0 + 7.9), (5.0 * sx, Z0 + 7.9), (5.0 * sx, Z0 + 10.6)])
    for y in (10.0, 16.0, 22.0, 28.0, 34.0):
        K.window(xo, y, Z0 + 2.6, 1.1, 2.0, sx, 0.0, frame='soap', glass='glass')
        K.window(5.0 * sx, y - 2.0, Z0 + 11.2, 1.2, 2.2, sx, 0.0, frame='soap', glass='glass', hood='cornice')
    K.pilasters(xo, 36.0 if sx < 0 else 6.0, xo, 6.0 if sx < 0 else 36.0, 5, Z0 + 0.8, Z0 + 7.4, w=0.7, out=0.2, role='soap', capitals=False)

# the facade between the towers: the scrolled gable over the cornice, white with a soapstone edge showing round it
GABLE = [(5.0, 0.0), (5.0, 1.0), (4.4, 1.4), (3.9, 2.2), (3.5, 3.0), (2.7, 3.4), (2.1, 4.2), (1.9, 5.2), (1.35, 5.9), (0.65, 6.3), (0.0, 6.4)]
half = [(x, Z0 + 15.0 + z) for x, z in GABLE]
K.prism_y('white', -0.15, 0.6, half + [(-x, z) for x, z in reversed(half[:-1])])
edge = [half[0]] + [(x + 0.35, z + 0.35) for x, z in half[1:-1]] + [(0.0, half[-1][1] + 0.35)]
K.prism_y('soap', 0.6, 1.0, edge + [(-x, z) for x, z in reversed(edge[:-1])])
K.relief('soap', 0.0, -0.15, 0.0, -1.0, -0.05, 0.35, [(1.1 * math.cos(2 * math.pi * k / 16), Z0 + 18.4 + 1.1 * math.sin(2 * math.pi * k / 16)) for k in range(16)])
K.relief('dark', 0.0, -0.15, 0.0, -1.0, -0.05, 0.45, [(0.55 * math.cos(2 * math.pi * k / 12), Z0 + 18.4 + 0.55 * math.sin(2 * math.pi * k / 12)) for k in range(12)])
K.box('soap', -0.14, 0.1, 0.14, 0.45, Z0 + 21.3, Z0 + 23.8)
K.box('soap', -0.8, 0.1, 0.8, 0.45, Z0 + 22.7, Z0 + 22.95)
K.pilasters(-5.0, 0.0, 5.0, 0.0, 1, Z0 + 0.8, Z0 + 14.2, w=0.8, out=0.35, role='soap')
# the carved soapstone doorway and its frontispiece, the choir windows over it
K.portal(0.0, 0.0, Z0, 2.4, 4.4, 0.0, -1.0, orders=2, shape='round', frame='soap', inner='soap', door='door', step=0.35)
K.relief('soap', 0.0, 0.0, 0.0, -1.0, -0.1, 0.45, [(-1.9, Z0 + 5.6), (1.9, Z0 + 5.6), (1.9, Z0 + 7.4), (1.2, Z0 + 8.3), (0.0, Z0 + 8.7), (-1.2, Z0 + 8.3), (-1.9, Z0 + 7.4)])
for x in (-2.7, 2.7):
    K.window(x, 0.0, Z0 + 9.6, 1.3, 2.4, 0.0, -1.0, frame='soap', glass='glass', hood='cornice')

# ------------------------------------------------------------------ the churchyard: its paving, the terrace wall with its parapet and piers, the stairway
K.box('stone', -WALL_X, YT, WALL_X, 0.0, Z0 - 0.3, Z0 + 0.12)
sw, run = STAIR
for x0, x1 in ((-WALL_X, -sw - 1.0), (sw + 1.0, WALL_X)):
    K.box('white', x0, YT - 1.0, x1, YT + 0.8, -0.3, Z0 + 1.1)
    K.box('soap', x0 - 0.15, YT - 1.15, x1 + 0.15, YT + 0.95, Z0 + 1.1, Z0 + 1.35)
    K.box('soap', x0 - 0.15, YT - 1.15, x1 + 0.15, YT - 0.85, -0.3, 0.5)
    n = int((x1 - x0) / 5.0)
    for k in range(n + 1):
        px = x0 + (x1 - x0) * k / n
        K.box('soap', px - 0.45, YT - 1.25, px + 0.45, YT + 0.35, -0.3, Z0 + 1.7)
steps = 20


def stair_z(y):
    """The tread's height in metres at y on the stairway."""
    k = min(steps - 1, max(0, int((y - YT + run) / (run / steps))))
    return Z0 * (k + 1) / steps


for k in range(steps):
    y0 = YT - run + run * k / steps
    K.box('stone', -sw, y0, sw, YT + 0.8, -0.3, Z0 * (k + 1) / steps)
for sx in (-1.0, 1.0):
    K.prism_x('white', sw * sx if sx > 0 else -sw - 1.0, sw + 1.0 if sx > 0 else -sw,
              [(YT - run - 0.4, -0.3), (YT + 0.8, -0.3), (YT + 0.8, Z0 + 1.1), (YT - run - 0.4, 1.1)])
    K.box('soap', sx * (sw + 0.5) - 0.5, YT - run - 0.9, sx * (sw + 0.5) + 0.5, YT - run + 0.1, -0.3, 1.7)
    for t in (0.3, 0.65):                                            # the piers up the cheeks, where the prophets stand
        y = YT - run + run * t
        top = 1.1 + Z0 * (y - YT + run + 0.4) / (run + 1.2)
        K.box('soap', sx * (sw + 0.5) - 0.45, y - 0.45, sx * (sw + 0.5) + 0.45, y + 0.45, -0.3, top + 0.6)

# ------------------------------------------------------------------ the garden: the flagged path, the chapels of the Passion, the palms
paving_strip('cgPath', 0.0, (YT - run - 0.2) * S, 0.0, -56.0 * S, 4.6 * S, tile=1.15 * S, gap=0.1 * S)


def chapel(cx, cy, face):
    """A chapel of the Passion: a white cell with soapstone corners, plinth and cornice, its door towards the
    path (face -1 or 1 along x) under a scrolled soapstone crest, its hipped roof of red tiles."""
    x0, x1, y0, y1 = cx - 3.2, cx + 3.2, cy - 3.6, cy + 3.6
    z = gz(cx, cy)
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('white', x0, y0, x1, y1, z - 0.4, z + 5.0)
    K.plinth('soap', out, h=0.8, out=0.2)
    K.cornice('soap', out, z + 5.0, out=0.45, h=0.6)
    K.hip('roof', x0, y0, x1, y1, z + 4.95, 2.4, over=0.5)
    xf = x1 if face > 0 else x0
    K.portal(xf, cy, z, 1.6, 3.0, face, 0.0, orders=1, shape='round', frame='soap', inner='soap', door='door', step=0.3)
    K.relief('white', xf, cy, face, 0.0, -0.1, 0.35, [(-2.0, z + 4.4), (2.0, z + 4.4), (1.5, z + 5.6), (0.8, z + 6.1), (0.0, z + 6.6), (-0.8, z + 6.1), (-1.5, z + 5.6)])
    K.relief('soap', xf, cy, face, 0.0, -0.1, 0.25, [(-2.2, z + 4.3), (2.2, z + 4.3), (1.7, z + 5.6), (0.9, z + 6.25), (0.0, z + 6.8), (-0.9, z + 6.25), (-1.7, z + 5.6)])


CHAPELS = (-25.5, -36.0, -46.5)
for cy in CHAPELS:
    chapel(-12.0, cy, 1.0)
    chapel(12.0, cy, -1.0)
for k, cy in enumerate((-20.5, -31.0, -40.5)):
    for sx in (-1.0, 1.0):
        K.palm(sx * 19.0, cy, 11.0 + 1.5 * (k % 2), gz(sx * 19.0, cy))      # outside the chapels, clear of the view up the stairway

# ------------------------------------------------------------------ the town at the sides: colonial houses, white with coloured frames and tiled roofs
HOUSES = [(-46.0, -24.0, -36.0, -16.0, 6.5, 'blue'), (-37.0, -38.0, -29.0, -31.0, 6.0, 'ochre'), (-29.0, -45.0, -23.0, -40.0, 5.5, 'blue')]
HOUSES += [(-x1, y0, -x0, y1, h, 'ochre' if frame == 'blue' else 'blue') for x0, y0, x1, y1, h, frame in HOUSES]
for x0, y0, x1, y1, h, frame in HOUSES:
    K.house(x0, y0, x1, y1, h, 'white', roof='roof', trim=frame, front=(0.0, -1.0), roof_kind='hip', door='door')   # fronts to the camera
K.build({'white': WHITE, 'soap': SOAP, 'roof': ROOF, 'dark': DARK, 'stone': STONE, 'glass': M['glass'], 'door': M['door'],
         'blue': BLUE, 'ochre': OCHRE, 'palm': PALM}, 'cg')


# ------------------------------------------------------------------ the woods on the hill behind and beside the church
def woods(x, y):
    """Above 0 on the hilltop and its slopes away from the church, its churchyard and the town's houses."""
    church = max(abs(x) - 0.33, abs(y - 0.62) - 0.68)
    return min(1.0 - math.hypot(x, y) / (PL.reach * S), church / 0.06, (y - 0.05) / 0.1)


def outside(x, y, x0, y0, x1, y1):
    """How far tile point (x, y) is outside a rectangle given in metres, tile units."""
    return max(x0 * S - x, x - x1 * S, y0 * S - y, y - y1 * S)


BUILT = [(-WALL_X - 1.5, YT - 1.6, WALL_X + 1.5, 50.0), (-sw - 1.6, YT - run - 1.2, sw + 1.6, YT), (-3.2, -60.0, 3.2, YT - run)]
BUILT += [(sx * 12.0 - 4.0, cy - 4.4, sx * 12.0 + 4.0, cy + 4.4) for cy in CHAPELS for sx in (-1.0, 1.0)]
BUILT += [(x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0) for x0, y0, x1, y1, *_ in HOUSES]


def lawn(x, y):
    """Above 0 on the open lawns: clear of the churchyard and the church, the stairway, the path, the chapels and the houses."""
    return min([(PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02] + [outside(x, y, *b) / 0.02 for b in BUILT])


wood(land, woods, kind='broadleaf', size=0.07, density=1.3, cap=180, gaps=0.15, edge=0.1, seed=11, colours=('#3f6b2e', '#4a7634', '#365f2a'))
for k, area in enumerate(((-1.1, -0.15, 0.15), (1.1, -0.15, 0.15), (-0.68, -0.7, 0.09), (0.68, -0.7, 0.09))):
    wood(land, area, kind='broadleaf', size=0.06, density=1.0, cap=10, gaps=0.2, edge=0.1, seed=20 + k, colours=('#4a7634', '#55803a', '#3f6b2e'))   # the town's garden trees
grass_drifts(land, lawn, size=0.03, cap=3000, seed=31, density=10.0, colours=('#4f7a30', '#5a8636', '#46702b'))

# ------------------------------------------------------------------ pilgrims on the stairs, the churchyard and the path
SPOTS = [(-1.6, YT - 3.0, stair_z(YT - 3.0)), (2.0, YT - 5.5, stair_z(YT - 5.5)), (-6.0, -4.0, Z0 + 0.12), (7.5, -6.5, Z0 + 0.12),
         (1.2, -24.0, gz(1.2, -24.0)), (-1.0, -36.0, gz(-1.0, -36.0)), (1.5, -48.0, gz(1.5, -48.0)), (-6.0, -30.5, gz(-6.0, -30.5))]
K.people(SPOTS, PL.people_scale(1.5), seed=1757)
R_TURN = Matrix.Rotation(math.radians(-24.0), 4, 'Z')   # the facade and the stairway to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('congonhas')

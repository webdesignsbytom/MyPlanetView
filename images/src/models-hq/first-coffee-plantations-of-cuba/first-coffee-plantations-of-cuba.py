# The First Coffee Plantations of Cuba: Cafetal La Isabelica in the Gran Piedra hills, in the high-quality look
# (hq.py, parts.py, scenery.py), laid out in metres and zoomed in, as a museum model: the planter's two-storey house
# of rubble stone on its terrace, the arcade of the ground floor, the upper floor's shuttered windows, the stone
# stair along its front and the clay-tiled hipped roof; below it the great stone drying floors (secaderos) stepping
# down the hill on their retaining walls, with their kerbs, the dividing sills and the stairs between them; to one
# side the tahona, the coffee mill's ring with its stone wheel and beam, to the other the low walls of the old
# quarters; rows of coffee bushes on the slopes, the mountain forest behind and people on the floors.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P first-coffee-plantations-of-cuba.py -- first-coffee-plantations-of-cuba-1024.png 1024 first-coffee-plantations-of-cuba.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.05)
S = PL.S
RISE = 6.0                                           # the hillside's rise from the front to the back, metres


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def g(y):
    """The hillside's height in metres at y metres, before the fall to the rim."""
    return RISE * ease((y + 18.0) / 40.0)


def hill(x, y):
    """The ground, tile units: the hillside rising to the back, falling to the turf top at the rim."""
    return g(y / S) * S * (1.0 - ease((math.hypot(x, y) - 1.22) / 0.22))


# the terraces: (x0, y0, x1, y1), each level with the hillside at its back edge
HOUSE_T = (-15.0, 4.0, 15.0, 19.5)
FLOORS = [(-13.0, -8.0, 13.0, 1.5), (-11.0, -21.0, 11.0, -10.5)]
LH = g(HOUSE_T[3])

# ------------------------------------------------------------------ materials
RUBBLE = material('ciRubble', '#9b9282', 0.9, vary='#8c8473', vary_scale=90, bump=0.6, bump_scale=900)
SECADERO = material('ciSecadero', '#c4bdb0', 0.85, vary='#b8b1a3', vary_scale=35, bump=0.25, bump_scale=600)
SECADERO2 = material('ciSecadero2', '#b3ac9f', 0.85, vary='#a8a194', vary_scale=35, bump=0.25, bump_scale=600)
JOINT = material('ciJoint', '#6f6a62', 0.9)
TRIM = material('ciTrim', '#d6cfc0', 0.8, vary='#cbc4b4', vary_scale=60)
TILE = material('ciTile', '#9a5a3c', 0.75, vary='#8b5034', vary_scale=150)
SHUTTER = material('ciShutter', '#6b4a30', 0.7, vary='#5f412a', vary_scale=200)
DARK = material('ciDark', '#2a2624', 0.9)
WOOD = material('ciWood', '#5a4330', 0.8)
COFFEE = material('ciCoffee', '#2f5f2a', 0.8, vary='#28542a', vary_scale=40, bump=0.4, bump_scale=120)

# ------------------------------------------------------------------ the ground: the hillside in the Gran Piedra
land = Land(base=hill, grass=('#4f8a32', '#437a2b'), earth='#7d6f5c', cut='#6e604e')
land.build()
K = Kit(PL)


def gz(x, y):
    """The ground's height in metres under (x, y) metres."""
    return land.z(x * S, y * S) / S


def terrace(x0, y0, x1, y1, top, surface):
    """A terrace level at `top`: its retaining walls of rubble down into the hillside, its floor of flagstones in
    two tones on their darker joints, its kerb."""
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('rubble', x0, y0, x1, y1, -0.6, top)
    K.box('joint', x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.4, top - 0.1, top + 0.03)
    ni, nj = max(1, round((x1 - x0 - 0.8) / 1.8)), max(1, round((y1 - y0 - 0.8) / 1.8))
    fw, fd = (x1 - x0 - 0.8) / ni, (y1 - y0 - 0.8) / nj
    for i in range(ni):
        for j in range(nj):
            K.box(surface if (7 * i + 3 * j) % 3 else surface + '2', x0 + 0.46 + fw * i, y0 + 0.46 + fd * j, x0 + 0.34 + fw * (i + 1),
                  y0 + 0.34 + fd * (j + 1), top - 0.1, top + 0.08)
    K.band('trim', out, top, top + 0.5, -0.45)
    K.band('rubble', out, top - 0.45, top - 0.2, 0.12)


def stair(x, y0, y1, z0, z1, w):
    """A stone stair up the hill from (x, y0) at z0 to (x, y1) at z1, w metres wide."""
    n = max(2, int((z1 - z0) / 0.3))
    for k in range(n):
        ya = y0 + (y1 - y0) * k / n
        K.box('trim', x - w / 2, ya, x + w / 2, y1, z0 - 0.1, z0 + (z1 - z0) * (k + 1) / n)
    K.box('rubble', x - w / 2 - 0.5, y0, x - w / 2, y1, z0 - 0.1, z1 + 0.5)
    K.box('rubble', x + w / 2, y0, x + w / 2 + 0.5, y1, z0 - 0.1, z1 + 0.5)


# ------------------------------------------------------------------ the drying floors stepping down the hill, and the house terrace
LEVELS = []
for k, (x0, y0, x1, y1) in enumerate(FLOORS):
    LEVELS.append(g(y1))
    terrace(x0, y0, x1, y1, g(y1), 'secadero')
    for u in (-0.34, 0.34):                                           # the sills dividing each floor in three
        xm = (x0 + x1) / 2 + u * (x1 - x0)
        K.box('trim', xm - 0.18, y0 + 0.35, xm + 0.18, y1 - 0.35, g(y1), g(y1) + 0.22)
terrace(*HOUSE_T, LH, 'secadero')
stair(0.0, FLOORS[1][3], FLOORS[0][1], LEVELS[1], LEVELS[0], 2.6)
stair(0.0, FLOORS[0][3], HOUSE_T[1], LEVELS[0], LH, 2.6)
stair(0.0, FLOORS[1][1] - 2.2, FLOORS[1][1], gz(0.0, FLOORS[1][1] - 2.2), LEVELS[1], 2.6)

# ------------------------------------------------------------------ the planter's house: rubble stone, arcade below, shutters above, tiled hip roof
HS = 1.3                                             # the house drawn 1.3 times, to lead over the drying floors
HX0, HY0, HX1, HY1 = -9.0 * HS, 6.5, 9.0 * HS, 6.5 + 8.0 * HS
F1, H = 3.6 * HS, 7.0 * HS
HO = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
K.box('rubble', HX0, HY0, HX1, HY1, LH - 0.2, LH + H)
K.band('trim', HO, LH + F1 - 0.25, LH + F1 + 0.2, 0.25)
K.band('trim', HO, LH + H - 0.45, LH + H, 0.35)
for k in range(5):
    x = HX0 + (HX1 - HX0) * (k + 0.5) / 5
    if k != 4:
        K.opening('dark', x, HY0, LH, 1.7 * HS, 2.7 * HS, 0.0, -1.0, 'round', 0.35)            # the arcade
    K.window(x - 0.4 if k == 2 else x, HY0, LH + F1 + 0.7, 1.1 * HS, 2.0 * HS, 0.0, -1.0, frame='trim', glass='shutter', sill=True, bars=False, depth=0.3)
for y in (HY0 + 2.0 * HS, HY0 + 6.0 * HS):
    for xs, nx in ((HX0, -1.0), (HX1, 1.0)):
        K.window(xs, y, LH + F1 + 0.7, 1.1 * HS, 2.0 * HS, nx, 0.0, frame='trim', glass='shutter', sill=True, bars=False, depth=0.3)
        K.opening('dark', xs, y, LH + 0.5, 0.9 * HS, 1.4 * HS, nx, 0.0, 'rect', 0.3)
K.opening('door', 7.2 * HS, HY0, LH, 1.4 * HS, 2.5 * HS, 0.0, -1.0, 'rect', 0.3)
K.hip('tile', HX0, HY0, HX1, HY1, LH + H, 3.6 * HS, over=0.8)
K.chimney(5.5 * HS, HY0 + 5.5 * HS, LH + H + 1.5, 3.2, w=1.1, role='rubble', cap='trim')
for k in range(12):                                                   # the stair along the front up to the upper door
    xa = 5.6 * HS - 0.55 * k
    K.box('trim', xa - 0.55, HY0 - 1.6, xa, HY0, LH - 0.1, LH + F1 * (k + 1) / 12)
XL = 5.6 * HS - 0.55 * 12
K.box('trim', XL - 1.6, HY0 - 1.6, XL, HY0, LH - 0.1, LH + F1)                                   # the landing
K.box('rubble', XL - 1.6, HY0 - 1.75, 5.6 * HS + 0.5, HY0 - 1.55, LH + F1 - 0.2, LH + F1 + 0.9)  # its parapet
K.opening('door', XL - 0.8, HY0, LH + F1, 1.2 * HS, 2.3 * HS, 0.0, -1.0, 'rect', 0.3)

# ------------------------------------------------------------------ the tahona (the coffee mill) and the low walls of the old quarters
TX, TY = -19.0, -3.0
TZ = gz(TX, TY)
K.box('rubble', TX - 3.3, TY - 3.3, TX + 3.3, TY + 3.3, TZ - 0.8, TZ + 0.15)
lathe('ciMillRing', RUBBLE, [(2.0 * S, 0.0), (2.7 * S, 0.0), (2.7 * S, 0.9 * S), (2.0 * S, 0.9 * S)], PL.p(TX, TY, TZ + 0.1), segs=40)
lathe('ciMillPost', TRIM, [(0.0, 0.0), (0.4 * S, 0.0), (0.35 * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(TX, TY, TZ + 0.1), segs=12)
cylinder('ciMillWheel', RUBBLE, 1.1 * S, 0.45 * S, (0, 0, 0), segs=28,
         matrix=Matrix.Translation(PL.p(TX + 1.6, TY - 0.2, TZ + 1.25)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
bar('ciMillBeam', WOOD, PL.p(TX, TY, TZ + 1.5), PL.p(TX + 4.2, TY, TZ + 1.4), 0.25 * S)
for k, (x0, y0, x1, y1, h) in enumerate(((15.0, -4.0, 24.0, -3.4, 1.6), (15.0, -4.0, 15.6, 5.0, 1.2), (23.4, -4.0, 24.0, 2.0, 1.8), (15.0, 4.4, 20.0, 5.0, 1.4),
                                         (19.0, -4.0, 19.6, 5.0, 1.0))):
    K.box('rubble', x0, y0, x1, y1, gz((x0 + x1) / 2, (y0 + y1) / 2) - 0.8, max(gz(x0, y0), gz(x1, y1)) + h)

K.build({'rubble': RUBBLE, 'secadero': SECADERO, 'secadero2': SECADERO2, 'joint': JOINT, 'trim': TRIM, 'tile': TILE, 'shutter': SHUTTER, 'dark': DARK, 'door': M['door']}, 'ci')

# ------------------------------------------------------------------ coffee bushes in rows on the slopes, the mountain forest behind, the grass
BUILT = [HOUSE_T, FLOORS[0], FLOORS[1], (-1.8, -23.7, 1.8, 4.5), (TX - 3.8, TY - 3.8, TX + 4.6, TY + 3.8), (14.5, -4.5, 24.5, 5.5)]


def outside(x, y, bx0, by0, bx1, by1):
    """How far tile point (x, y) is outside a rectangle given in metres, tile units."""
    return max(bx0 * S - x, x - bx1 * S, by0 * S - y, y - by1 * S)


def open_ground(x, y):
    """Above 0 on the open hillside, clear of the terraces, the mill and the old walls."""
    return min([(PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02] + [outside(x, y, *b) / 0.02 for b in BUILT])


cb = Kit(PL)
for row in range(8):                                                  # each row one joined hedge
    y = -17.0 + 3.0 * row
    for side in (-1.0, 1.0):
        for k in range(14):
            x = side * (15.0 + 0.9 * k)
            if open_ground(x * S, y * S) > 1.0 and math.hypot(x, y) < PL.reach - 2.5:
                cb.blob('coffee', x, y, gz(x, y) + 0.7, 0.85, 0.8)
cb.build({'coffee': COFFEE}, 'ciCoffee')


def forest(x, y):
    """Above 0 in the forest: the hillside behind the house and round the back corners to the rim."""
    return min(max((y - 20.5 * S) / 0.03, min((math.hypot(x, y) - 1.08) / 0.03, (y - 6.0 * S) / 0.03)), open_ground(x, y))


wood(land, lambda x, y: min((y - 23.0 * S) / 0.03, open_ground(x, y)), kind='conifer', size=0.06, density=0.5, cap=5, gaps=0.3, edge=0.2, seed=73,
     colours=('#2f4f2c', '#365a32', '#2a4728'))                         # a few pines in the forest
wood(land, forest, kind='broadleaf', size=0.12, density=3.0, cap=70, gaps=0.02, edge=0.05, seed=71,
     colours=('#2f6a2c', '#3d7a34', '#2a5d28'))                         # the mountain forest, in joined masses
grass_drifts(land, open_ground, size=0.04, cap=2200, seed=51, density=10.0, colours=('#4a8530', '#55923a', '#41782a'))
grass_drifts(land, lambda x, y: min(open_ground(x, y), (math.hypot(x, y) - 1.3) / 0.03), size=0.02, cap=1200, seed=53, density=25.0,
             colours=('#4a8530', '#55923a', '#41782a'))                 # short tufts out to the rim

# ------------------------------------------------------------------ people on the drying floors and at the house
SPOTS = [(-6.0, -3.0, LEVELS[0] + 0.08), (5.5, -5.0, LEVELS[0] + 0.08), (-4.0, -15.0, LEVELS[1] + 0.08), (6.0, -17.0, LEVELS[1] + 0.08),
         (-8.0, 4.9, LH + 0.06), (-4.5, 4.8, LH + 0.06), (-17.0, -6.5, gz(-17.0, -6.5))]
K.people(SPOTS, PL.people_scale(1.5), seed=1820)
R_TURN = Matrix.Rotation(math.radians(-24.0), 4, 'Z')   # the house front and the drying floors to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('first-coffee-plantations-of-cuba')

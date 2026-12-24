# Monte San Giorgio, Switzerland, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and
# kept low, as a museum model of the mountain above Lake Lugano whose rock holds the world's richest Triassic
# marine fossils: its wooded pyramid rising over the tile, gently ribbed, a long lower ridge to the east, the little
# chapel of San Giorgio in a clearing on the summit; chestnut and beech forest covering the slopes to the top; at the foot the village of Meride, stone houses close together under grey stone and tile roofs round the
# church of San Silvestro and its tall campanile, the fossil museum among them; a vineyard on the slope below the
# woods, meadows round the village.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P monte-san-giorgio.py -- monte-san-giorgio-1024.png 1024 monte-san-giorgio.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.006)
S = PL.S
rng = random.Random(2003)                           # the year it became a World Heritage Site
PEAK = (-0.05, 0.38, 0.95, 0.45)                    # the mountain: summit, foot radius and height, tile units
RIDGE = (0.6, 0.3, 0.5, 0.24)                       # the long ridge to the east, the same
VILLAGE = (0.5, -0.56, 0.36)                        # Meride: middle and radius, tile units
VINES = (-0.62, -0.5, -0.22, -0.28)                 # the vineyard: x0, y0, x1, y1, tile units

# ------------------------------------------------------------------ materials
WALL = cavity(material('msWall', '#e4dac4', 0.85, vary='#d9ceb6', vary_scale=40, bump=0.3, bump_scale=400), 0.02, 0.6)
WALL2 = cavity(material('msWallOchre', '#d8bf8e', 0.85, vary='#ccb382', vary_scale=40, bump=0.3, bump_scale=400), 0.02, 0.6)
STONE = cavity(material('msStone', '#a39b8c', 0.9, vary='#968e80', vary_scale=60, bump=0.5, bump_scale=400), 0.02, 0.6)
PIODE = material('msPiode', '#7b766d', 0.85, vary='#6f6a62', vary_scale=60, bump=0.5, bump_scale=300)
TILE = material('msTile', '#a8714f', 0.8, vary='#9c6647', vary_scale=60, bump=0.4, bump_scale=300)
VINE = material('msVine', '#5d7c33', 0.85, vary='#678738', vary_scale=40, bump=0.6, bump_scale=200)
DOOR = material('msDoor', '#4a3a2c', 0.8)

# ------------------------------------------------------------------ the ground: the meadows, the wooded mountain and its ridge
def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def hill(x, y, cx, cy, r, h, seed):
    """A wooded pyramid: rising to a rounded top, its flanks gently ribbed by spurs and gullies, h high and r round
    at the foot, tile units."""
    a = math.atan2(y - cy, x - cx)
    e = 0.08 * r                                                        # the top rounded over this
    d = math.hypot(math.hypot(x - cx, y - cy), e) - e
    d *= 1.0 + 0.07 * math.sin(5.0 * a + seed) + 0.035 * math.sin(11.0 * a + 2.0 * seed)
    return h * max(0.0, 1.0 - d / r) ** 1.35


def ground(x, y):
    """The ground before anything stands on it: the mountain and its ridge joined smoothly, the meadows a quiet
    swell, all falling to the turf top well inside the rim."""
    a = hill(x, y, *PEAK, 1.0)
    b = hill(x, y, *RIDGE, 2.0)
    m = max(a, b) + 0.25 * min(a, b)
    return (m + 0.006 * math.sin(3.1 * x + 1.0) * math.sin(2.7 * y)) * (1.0 - smooth((math.hypot(x, y) - 1.2) / 0.15))


land = Land(base=ground, grass=('#5e8a3a', '#679240'), earth='#6b5a42')
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    """The ground's height in metres under (x, y) metres, the lowest under a footprint of radius r metres."""
    return land.ground(x * S, y * S, r * S) / S


# ------------------------------------------------------------------ the summit and its chapel
top = max(((PEAK[0] + 0.01 * i, PEAK[1] + 0.01 * j) for i in range(-12, 13) for j in range(-12, 13)), key=lambda p: land.z(*p))
cx, cy = top[0] / S, top[1] / S
cz = gz(cx, cy, 6.0)
land.occupy(top[0], top[1], 0.1)
K.box('wall', cx - 8.0, cy - 4.8, cx + 8.0, cy + 4.8, cz - 2.0, cz + 7.2)                # drawn 1.6 times its size, to show
K.prism_x('piode', cx - 8.6, cx + 8.6, [(cy - 5.6, cz + 7.0), (cy + 5.6, cz + 7.0), (cy, cz + 11.2)])
K.box('wall', cx + 7.0, cy - 1.6, cx + 8.6, cy + 1.6, cz + 7.0, cz + 13.1)               # the bell gable
K.prism_x('piode', cx + 6.7, cx + 9.0, [(cy - 2.1, cz + 13.0), (cy + 2.1, cz + 13.0), (cy, cz + 14.4)])
K.box('door', cx - 8.2, cy - 1.1, cx - 7.8, cy + 1.1, cz, cz + 3.8)


# ------------------------------------------------------------------ Meride: the houses, the church and its campanile
def house(x, y, w, d, h, wall, roof):
    """A stone village house w by d metres and h high to the eaves, its gable across its depth, on the slope."""
    z = gz(x, y, 0.6 * max(w, d))
    K.box(wall, x - w / 2, y - d / 2, x + w / 2, y + d / 2, z - 2.0, z + h)
    K.prism_x(roof, x - w / 2 - 0.4, x + w / 2 + 0.4, [(y - d / 2 - 0.5, z + h - 0.1), (y + d / 2 + 0.5, z + h - 0.1), (y, z + h + 0.42 * d)])
    K.box('door', x - 0.6, y - d / 2 - 0.1, x + 0.6, y - d / 2 + 0.1, z, z + 2.3)


vx, vy, vr = VILLAGE
ch_x, ch_y = (vx - 0.1) / S, (vy + 0.08) / S
chz = gz(ch_x, ch_y, 14.0)
K.box('wall', ch_x - 11.0, ch_y - 5.0, ch_x + 11.0, ch_y + 5.0, chz - 2.0, chz + 10.0)                 # San Silvestro's nave
K.prism_x('tile', ch_x - 11.5, ch_x + 11.5, [(ch_y - 5.6, chz + 9.9), (ch_y + 5.6, chz + 9.9), (ch_y, chz + 14.2)])
K.box('door', ch_x - 11.2, ch_y - 1.0, ch_x - 10.9, ch_y + 1.0, chz, chz + 3.6)
tx, ty = ch_x + 13.5, ch_y + 3.0                                                                     # the campanile
tz = gz(tx, ty, 4.0)
K.box('stone', tx - 2.6, ty - 2.6, tx + 2.6, ty + 2.6, tz - 2.0, tz + 27.0)
for k in range(2):                                                                                   # its belfry openings, two tiers on each face
    z0, z1 = tz + 17.0 + 5.0 * k, tz + 20.0 + 5.0 * k
    for sgn in (-1.0, 1.0):
        K.box('door', tx - 0.7, ty + sgn * 2.6 - 0.12, tx + 0.7, ty + sgn * 2.6 + 0.12, z0, z1)
        K.box('door', tx + sgn * 2.6 - 0.12, ty - 0.7, tx + sgn * 2.6 + 0.12, ty + 0.7, z0, z1)
K.box('wall', tx - 2.9, ty - 2.9, tx + 2.9, ty + 2.9, tz + 27.0, tz + 27.8)
K.hip('piode', tx - 2.9, ty - 2.9, tx + 2.9, ty + 2.9, tz + 27.8, 6.5, over=0.3)
land.occupy(vx - 0.1, vy + 0.08, 0.09)
land.occupy(tx * S, ty * S, 0.03)
SQUARE = []
for i in range(-3, 4):
    for j in range(-3, 3):
        x, y = vx + 0.11 * i + rng.uniform(-0.02, 0.02), vy + 0.1 * j + rng.uniform(-0.02, 0.02)
        if math.hypot((x - vx) / vr, (y - vy) / (0.8 * vr)) > 1.0 or math.hypot(x - vx + 0.1, y - vy - 0.08) < 0.13 or not land.clear(x, y, 0.045):
            continue
        if rng.random() < 0.2:
            SQUARE.append((x, y))
            continue
        w, d = rng.uniform(9.0, 13.0), rng.uniform(7.0, 10.0)
        house(x / S, y / S, w, d, rng.uniform(7.0, 10.5), 'wall' if rng.random() < 0.6 else 'wall2', 'piode' if rng.random() < 0.55 else 'tile')
        land.occupy(x, y, 0.045)

# ------------------------------------------------------------------ the vineyard: rows of vines across the slope
x0v, y0v, x1v, y1v = VINES
for k in range(int((y1v - y0v) / (2.6 * S))):
    y = (y0v + (k + 0.5) * 2.6 * S) / S
    for j in range(int((x1v - x0v) / (2.2 * S))):
        x = (x0v + j * 2.2 * S) / S
        z = gz(x + 1.1, y, 1.2)
        K.box('vine', x, y - 0.45, x + 2.0, y + 0.45, z - 0.3, z + 1.4)


# ------------------------------------------------------------------ the chestnut and beech woods over the slopes, the meadows round the village
def woods(x, y):
    """Above 0 in the woods: the whole tile out to the rim but the village with its meadows and the vineyard."""
    vill = math.hypot((x - vx) / (vr + 0.1), (y - vy) / (0.8 * vr + 0.1)) - 1.0
    vin = max(x0v - 0.05 - x, x - x1v - 0.05, y0v - 0.05 - y, y - y1v - 0.05)
    return min(1.0 - math.hypot(x, y) / (PL.reach * S), vill / 0.2, vin / 0.08)


wood(land, woods, kind='broadleaf', size=0.07, density=0.3, cap=40, gaps=0.5, seed=11, colours=('#55843d', '#4a7a37', '#5f8c44'))
wood(land, woods, kind='broadleaf', size=0.05, density=1.5, cap=650, gaps=0.08, edge=0.15, seed=12, colours=('#3a6a30', '#457536', '#33602b'))
wood(land, woods, kind='broadleaf', size=0.045, density=1.3, cap=300, gaps=0.06, edge=0.15, seed=16, colours=('#3f6f33', '#4a7a38', '#36632d'))   # filling the thin stands
grass_drifts(land, lambda x, y: -woods(x, y), size=0.03, cap=160, seed=15, density=0.6, colours=('#6f9440', '#7d9c46', '#628a39'))

SPOTS = [(x / S, y / S, gz(x / S, y / S)) for x, y in SQUARE] + [(cx - 11.0, cy - 2.0, gz(cx - 11.0, cy - 2.0)), (cx - 11.5, cy + 1.5, gz(cx - 11.5, cy + 1.5))]
K.people(SPOTS, PL.people_scale(1.5), seed=2003)
K.build({'wall': WALL, 'wall2': WALL2, 'stone': STONE, 'piode': PIODE, 'tile': TILE, 'door': DOOR, 'vine': VINE}, 'ms')

R_TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')   # the village to the camera, the summit behind
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('monte-san-giorgio')

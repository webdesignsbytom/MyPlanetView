# The Ombilin Coal Mine heritage of Sawahlunto, West Sumatra, Indonesia, in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres and kept low, as a museum model. In the green valley of the Batang Lunto the three
# great concrete coal silos stand side by side on their loading plinth, a head house across their tops and a conveyor
# gallery running down on steel trestles to the screening house, a black heap of coal beside it. Before them the
# railway: the black steam locomotive Mak Itam, steam rising from its chimney, draws two hopper wagons heaped with coal
# past the colonial station with its platform canopy, and the white mine office stands across the yard under its
# green hipped roof. The old boiler house and its tall chimney stand behind the station, the forested hills close in
# behind the town, and the little river runs along the front under palms.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P ombilin-coal-mine-sawahlunto.py --
#      ombilin-coal-mine-sawahlunto-1024.png 1024 ombilin-coal-mine-sawahlunto.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery as sc

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.06, origin=(0.0, 0.0))
S = PL.S
LEVEL = -0.025                                      # the river's surface, tile units above G
ZW = LEVEL / S
TRACK_Y = -11.0                                     # the railway's line, metres
LX, LY = -3.0, TRACK_Y                              # the locomotive's middle
SILO_Y = 5.0
YARDS = [(-21.0, -7.9, 8.0, 1.4), (-10.6, 1.4, 10.6, 9.2), (8.0, -7.9, 21.0, -5.5), (10.6, 4.5, 18.0, 10.0)]   # gravel, metres


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def height(x, y):
    """The ground (m): the valley floor level under the town and the railway, the hills rising behind and at the sides."""
    z = 3.0 * smooth((y - 7.0) / 9.0) + 0.6 * smooth((y - 7.0) / 6.0) * math.sin(x / 3.5)
    z += 1.5 * smooth((abs(x) - 17.0) / 6.0) * smooth((y + 2.0) / 6.0)
    return z * smooth((PL.reach - 0.8 - math.hypot(x, y)) / 3.0)


def in_yard(x, y, r=0.0):
    return any(a - r < x < c + r and b - r < y < d + r for a, b, c, d in YARDS)


class Yard:
    """The mine's yards of coal-dusted gravel round the silos, the station and the office; kept clear of trees."""
    order = 0

    def __init__(self, land_):
        self.i = land_.mat(material('omYard', '#9b958a', 0.95, vary='#8f897e', vary_scale=40.0, bump=0.3, bump_scale=300.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > sc.RIM_IN or not in_yard(x / S, y / S):
            return None
        return self.i

    def clear(self, x, y, r):
        return not in_yard(x / S, y / S, r / S)

    def dress(self):
        """Nothing to lay: the yard is its colour."""


land = Land(base=lambda x, y: height(x / S, y / S) * S)
land.add(Yard(land))
meander_river(land, [(-1.8, -1.05), (-0.6, -1.15), (0.4, -1.0), (1.8, -1.15)], width=0.22, level=LEVEL, wiggle=0.6, seed=17,
               bar='pebble', reeds=70, riffles=2, colour='#5f7f78')
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    return land.ground(x * S, y * S, r * S) / S


# ------------------------------------------------------------------ materials
CONCRETE = material('omConcrete', '#b3ada2', 0.9, vary='#a7a195', vary_scale=12, bump=0.2, bump_scale=300)
TIN = material('omTin', '#8d9498', 0.6, vary='#848b8f', vary_scale=40)
STEEL = material('omSteel', '#4a4d50', 0.5)
BLACK = material('omLoco', '#1f2022', 0.45, coat=0.3)
WHEEL = material('omWheel', '#2a2a2a', 0.5)
BRASS = material('omBrass', '#c8a24a', 0.35, metallic=0.8)
COAL = material('omCoal', '#242322', 0.8, bump=0.6, bump_scale=600)
STEAM = material('omSteam', '#f1f1ee', 1.0)
BRICK = material('omChimney', '#857869', 0.9, vary='#7a6e60', vary_scale=60, bump=0.3, bump_scale=400)
BLOBS = {}
SPOTS = []
ROT_X, ROT_Y = Matrix.Rotation(math.pi / 2, 4, 'X'), Matrix.Rotation(math.pi / 2, 4, 'Y')


def blob(mat, x, y, z, r, squash=1.0):
    BLOBS.setdefault(mat, []).append((PL.p(x, y, z), r * S, squash))


def outline(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def lying(name, mat, x, y, z, r, length):
    """A cylinder lying along x from (x, y, z): a boiler, a smokebox, a band."""
    lathe(name, mat, [(r * S, 0.0), (r * S, length * S)], (0.0, 0.0, 0.0), segs=32, matrix=Matrix.Translation(PL.p(x, y, z)) @ ROT_Y)


def wheel(name, x, y, z, r):
    """A wheel standing on the rail, its axle across the track."""
    lathe(name, WHEEL, [(r * S, 0.0), (r * S, 0.18 * S)], (0.0, 0.0, -0.09 * S), segs=24, matrix=Matrix.Translation(PL.p(x, y, z)) @ ROT_X)


# ------------------------------------------------------------------ the railway, Mak Itam and its coal wagons
K.railway(-30.0, TRACK_Y, 30.0, TRACK_Y, material('omBallast', '#7d776d', 0.95, vary='#726c63', vary_scale=60, bump=0.4, bump_scale=500),
          gauge=1.6)
K.box('locoBlack', LX - 4.4, LY - 1.1, LX + 4.4, LY + 1.1, 1.0, 1.5)
for k, u in enumerate((-2.4, -1.2, 0.0, 1.2, 2.4)):
    for s in (-1.0, 1.0):
        wheel(f'locoWheel{k}{s:+.0f}', LX + u, LY + s, 1.08, 0.58)
for s in (-1.0, 1.0):                               # the side tanks either side of the boiler
    K.box('locoBlack', LX - 1.6, LY + 0.75 * s, LX + 2.4, LY + 1.15 * s, 1.5, 2.9)
lying('locoBoiler', BLACK, LX - 1.6, LY, 2.25, 0.8, 5.5)
lying('locoSmokebox', BLACK, LX + 3.15, LY, 2.25, 0.86, 0.8)
lying('locoDoor', STEEL, LX + 3.95, LY, 2.25, 0.6, 0.1)
for k, u in enumerate((0.0, 2.4)):
    lying(f'locoBand{k}', BRASS, LX + u, LY, 2.25, 0.83, 0.14)
lathe('locoChimney', BLACK, [(0.32 * S, 0.0), (0.32 * S, 0.9 * S), (0.45 * S, 1.2 * S), (0.45 * S, 1.35 * S)], PL.p(LX + 3.4, LY, 2.9), segs=20)
lathe('locoDome', BRASS, [(0.45 * S, 0.0), (0.45 * S, 0.35 * S), (0.3 * S, 0.6 * S), (0.1 * S, 0.7 * S)], PL.p(LX + 1.2, LY, 2.95), segs=20, smooth=True)
K.box('locoBlack', LX - 4.2, LY - 1.3, LX - 1.6, LY + 1.3, 1.5, 4.1)       # the cab, its roof and windows
K.box('locoRoof', LX - 4.5, LY - 1.45, LX - 1.4, LY + 1.45, 4.1, 4.3)
K.opening('glass', LX - 2.9, LY - 1.3, 2.6, 1.2, 1.0, 0.0, -1.0, 'rect', 0.2)
for s in (-1.0, 1.0):
    K.opening('glass', LX - 1.6, LY + 0.7 * s, 3.0, 0.6, 0.6, 1.0, 0.0, 'round', 0.2)
K.box('locoBlack', LX + 4.3, LY - 1.3, LX + 4.6, LY + 1.3, 1.0, 1.6)
for u, z, r in ((3.4, 4.9, 0.6), (2.6, 5.6, 0.8), (1.5, 6.2, 1.0), (0.1, 6.6, 1.2), (-1.5, 6.9, 1.3)):   # steam drifting back
    blob(STEAM, LX + u, LY + 0.2 * r, z, r, 0.85)

for k in range(2):                                  # the hopper wagons heaped with coal
    cx = LX - 8.0 - 6.8 * k
    K.box('wagonFrame', cx - 3.1, LY - 1.0, cx + 3.1, LY + 1.0, 0.75, 1.15)
    K.box('wagon', cx - 3.0, LY - 1.2, cx + 3.0, LY + 1.2, 1.15, 2.7)
    for u in (-2.0, 2.0):
        for s in (-1.0, 1.0):
            wheel(f'wagon{k}Wheel{u:+.0f}{s:+.0f}', cx + u, LY + s, 0.95, 0.45)
    for u, v, r in ((-1.9, 0.0, 1.0), (-0.6, 0.3, 1.1), (0.7, -0.2, 1.1), (1.9, 0.1, 0.95)):
        blob(COAL, cx + u, LY + v, 2.65, r, 0.5)
SPOTS += [(2.5, TRACK_Y + 3.4, 0.15), (-6.5, TRACK_Y + 3.3, 0.15)]

# ------------------------------------------------------------------ the station, its platform and canopy
K.box('platform', -21.0, -7.9, -7.0, -6.0, -0.2, 0.7)
K.house(-19.0, -6.0, -9.0, -1.0, 4.8, 'colonialWall', roof='roofGreen', trim='trim', front=(0.0, -1.0), roof_kind='hip', door='door',
        storey=3.6, glass='glass')
for x in (-18.5, -14.0, -9.5):
    K.box('iron', x - 0.12, -7.5, x + 0.12, -7.26, 0.7, 3.6)
K.box('roofGreen', -19.6, -8.0, -8.4, -6.0, 3.6, 3.8)
SPOTS += [(-17.0, -7.0, 0.7), (-13.2, -6.6, 0.7), (-10.2, -7.3, 0.7)]

# ------------------------------------------------------------------ the mine office across the yard
K.house(9.0, -5.5, 20.0, 1.0, 7.6, 'colonialWall', roof='roofGreen', trim='trim', front=(0.0, -1.0), roof_kind='hip', door='door', storey=3.4,
        glass='glass')
SPOTS += [(12.5, -6.6, gz(12.5, -6.6)), (16.6, -6.3, gz(16.6, -6.3))]

# ------------------------------------------------------------------ the three silos on their plinth, the head house, the conveyor
K.box('concrete', -10.0, SILO_Y - 3.6, 10.0, SILO_Y + 3.6, -0.5, 2.2)
K.row('dark', -10.0, SILO_Y - 3.6, 10.0, SILO_Y - 3.6, 3, 0.0, 2.6, 1.8, 'rect', 0.4)
for k, x in enumerate((-6.4, 0.0, 6.4)):
    lathe(f'silo{k}', CONCRETE, [(3.0 * S, 0.0), (3.0 * S, 18.3 * S), (3.15 * S, 18.3 * S), (3.15 * S, 18.8 * S), (0.0, 18.8 * S)], PL.p(x, SILO_Y, 2.2),
          segs=48)
K.box('tin', -9.0, SILO_Y - 1.2, 9.0, SILO_Y + 1.2, 20.9, 23.4)
K.prism_x('roofGrey', -9.3, 9.3, [(SILO_Y - 1.4, 23.4), (SILO_Y + 1.4, 23.4), (SILO_Y, 24.4)])
K.row('dark', -9.0, SILO_Y - 1.2, 9.0, SILO_Y - 1.2, 6, 21.7, 0.9, 0.8, 'rect', 0.2)
C0, C1 = (9.0, SILO_Y, 21.6), (14.0, SILO_Y + 2.5, 7.5)
bar('conveyor', TIN, PL.p(*C0), PL.p(*C1), 1.6 * S)
for t in (0.35, 0.7):                               # the trestles under the conveyor
    x, y, z = (C0[i] + (C1[i] - C0[i]) * t for i in range(3))
    K.box('steel', x - 0.3, y - 0.9, x + 0.3, y - 0.6, gz(x, y) - 0.3, z - 0.7)
    K.box('steel', x - 0.3, y + 0.6, x + 0.3, y + 0.9, gz(x, y) - 0.3, z - 0.7)
    K.box('steel', x - 0.3, y - 0.9, x + 0.3, y + 0.9, z - 1.0, z - 0.7)
sz = min(gz(x, y) for x, y in outline(13.0, 5.5, 17.5, 9.5))
K.box('tin', 13.0, 5.5, 17.5, 9.5, sz - 1.0, sz + 8.0)                  # the screening house where the conveyor comes down
K.hip('roofGrey', 13.0, 5.5, 17.5, 9.5, sz + 7.95, 1.5, over=0.35)
K.row('dark', 13.0, 5.5, 17.5, 5.5, 2, sz + 4.5, 1.2, 1.4, 'rect', 0.2)
K.opening('dark', 15.25, 5.5, sz, 2.4, 3.0, 0.0, -1.0, 'rect', 0.3)
for u, v, r in ((0.0, 0.0, 2.6), (-2.0, 0.8, 2.0), (2.1, -0.5, 2.1), (0.6, 2.0, 1.8), (-1.2, -1.6, 1.7)):   # the coal heap
    blob(COAL, 10.5 + u, 11.0 + v, gz(10.5 + u, 11.0 + v) - 0.3, r, 0.42)
SPOTS += [(-3.0, 0.0, gz(-3.0, 0.0)), (4.5, -0.4, gz(4.5, -0.4)), (12.2, 4.6, gz(12.2, 4.6))]

# ------------------------------------------------------------------ the old boiler house and its chimney behind the station
bz = min(gz(x, y) for x, y in outline(-18.0, 3.5, -11.5, 7.0))
K.box('brickWall', -18.0, 3.5, -11.5, 7.0, bz - 1.0, bz + 5.6)
K.prism_x('roofGrey', -18.4, -11.1, [(3.1, bz + 5.6), (7.4, bz + 5.6), (5.25, bz + 7.4)])
K.row('dark', -18.0, 3.5, -11.5, 3.5, 3, bz + 1.4, 1.1, 2.2, 'round', 0.3)
lathe('chimney', BRICK, [(1.5 * S, 0.0), (S, 21.5 * S), (1.2 * S, 21.8 * S), (1.2 * S, 22.6 * S), (1.05 * S, 22.6 * S)],
      PL.p(-14.5, 8.5, gz(-14.5, 8.5, 1.5) - 0.5), segs=24)

# ------------------------------------------------------------------ the forested hills, palms by the river, the meadow
BUILT = [(-21.5, -8.4, 21.0, 10.5), (-19.0, 2.5, -10.5, 10.5)]
TROPIC = ('#3f6e34', '#4b7d3b', '#365f2d')


def built(x, y, r):
    return any(a - r < x < c + r and b - r < y < d + r for a, b, c, d in BUILT)


wood(land, lambda x, y: max((y / S - 11.5) / 4.0, (abs(x / S) - 20.0) / 2.5), kind='broadleaf', size=0.07, cap=200, seed=51, colours=TROPIC,
     avoid=lambda x, y, r: built(x / S, y / S, r / S + 0.8))
wood(land, lambda x, y: (-1.28 - y) / 0.08, kind='broadleaf', size=0.06, cap=30, seed=52, colours=TROPIC)
for k, (px, py, ph) in enumerate(((-8.0, -15.4, 8.0), (-12.5, -16.2, 7.0), (9.5, -15.6, 8.5), (14.0, -15.0, 7.5), (-7.0, -2.0, 8.0))):
    pz = gz(px, py, 0.6)
    if pz > ZW + 0.2:
        K.palm(px, py, ph, pz, name=f'palm{k}')
        land.occupy(px * S, py * S, 1.4 * S)
grass_drifts(land, None, size=0.026, density=0.5, cap=160, seed=53, avoid=lambda x, y, r: built(x / S, y / S, r / S + 0.4))
SPOTS += [(x, y, gz(x, y)) for x, y in ((-3.5, -15.6), (5.5, -15.8)) if gz(x, y) > ZW + 0.2]

for mat, els in BLOBS.items():
    blob_cloud(f'{mat.name}Blobs', mat, els, subdivisions=2)
K.people(SPOTS, PL.people_scale(1.5), seed=1610)
K.build({'concrete': CONCRETE, 'tin': TIN, 'steel': STEEL, 'locoBlack': BLACK, 'locoRoof': material('omLocoRoof', '#2d2f31', 0.5),
         'glass': material('omGlass', '#8aa0a8', 0.2, coat=0.4), 'dark': material('omDark', '#2e2f30', 0.85),
         'wagonFrame': STEEL, 'wagon': material('omWagon', '#5d5047', 0.7, vary='#54483f', vary_scale=60),
         'platform': material('omPlatform', '#a9a397', 0.9, vary='#9f998d', vary_scale=40),
         'colonialWall': material('omWall', '#efe9da', 0.85, vary='#e6dfcf', vary_scale=40),
         'trim': material('omTrim', '#ddd5c2', 0.85), 'door': material('omDoor', '#4a3a2c', 0.85),
         'roofGreen': material('omRoofGreen', '#58705f', 0.7, vary='#4f6656', vary_scale=60),
         'roofGrey': material('omRoofGrey', '#6c7378', 0.6, vary='#636a6f', vary_scale=60), 'iron': STEEL,
         'brickWall': BRICK, 'sleeper': material('omSleeper', '#5a4a3a', 0.9), 'rail': material('omRail', '#8d8f91', 0.4, metallic=0.6),
         'palm': material('omPalm', '#4f7f3a', 0.8, vary='#467535', vary_scale=40)})

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the silos, the train and the station's front to the camera, the hills behind
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('ombilin-coal-mine-sawahlunto')

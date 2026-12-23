# The Tokaj Wine Region, Hungary, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and kept
# low, as a museum model of Tokaj town at the foot of its vineyard hill above the Bodrog. On the main street stands the
# baroque Roman Catholic church in ochre and white, its tower rising from the middle of its front past the clocks and
# belfry to a copper helm, lantern and cross, its curved shoulders either side, its apse to the hill; on the square
# before it the Holy Trinity column and limes, the town hall with its little roof turret beside it, the town's long
# baroque houses either side of the street. Behind the town the hill rises in blocks of vines in rows across the slope,
# with press houses on the tracks between them; at its foot the cellar rows, stone portals with their arched doors
# and little tiled roofs set in the retaining walls, barrels by the doors. In front, the promenade and the river.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P tokaj-wine-region.py -- tokaj-wine-region-1024.png 1024 tokaj-wine-region.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.024, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1737)
ST = -14.0                                          # the main street's line (y)
QY = -33.0                                          # the promenade's line
LIMIT = 56.0                                        # the street and the promenade end inside this radius
WALL_Y = 12.0                                       # the cellar rows' retaining walls
WALLS = [(-50.0, -14.0), (14.0, 44.0)]              # their ends (x)
CELLARS = [-44.0, -36.0, -28.0, -20.0, 20.0, 28.0, 36.0]
NX0, NX1, NY0, NY1, NH = -7.5, 7.5, -2.0, 15.0, 12.5    # the church's nave and its walls' height
TX0, TX1, TY0, TY1, TH = -3.6, 3.6, -5.8, 1.0, 23.0     # its tower
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
VR = 48.0                                           # the vine rows end inside this radius
BLOCKS = [(-52.0, -34.0, 16.0, 27.0), (-52.0, -34.0, 33.0, 46.0), (-30.0, -15.0, 16.0, 27.0), (-30.0, -15.0, 33.0, 46.0),
          (-10.0, 10.0, 33.0, 47.0), (15.0, 30.0, 16.0, 27.0), (15.0, 30.0, 33.0, 46.0), (34.0, 50.0, 16.0, 27.0),
          (34.0, 50.0, 33.0, 44.0)]
PRESSES = [(-41.0, 30.0), (-22.0, 30.0), (24.0, 30.0)]
WAYS = [((-math.sqrt(LIMIT ** 2 - ST ** 2), ST), (math.sqrt(LIMIT ** 2 - ST ** 2), ST), 3.8, 0),
        ((-math.sqrt(LIMIT ** 2 - QY ** 2), QY), (math.sqrt(LIMIT ** 2 - QY ** 2), QY), 2.2, 1)]
# the square and the church's forecourt (2), the cellar lanes (1)
RECTS = [(-24.0, -27.0, 22.0, -9.0, 2), (-8.0, -9.0, 8.0, TY0, 2), (-50.0, 8.0, -14.0, WALL_Y - 0.4, 1), (14.0, 8.0, 44.0, WALL_Y - 0.4, 1)]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def hill(X, Y):
    """The ground's height in metres: the town's level strip, the hill rising behind it to its crest and falling away
    before the rim, the step up behind each cellar row's wall (widening into a grassy ramp past the wall's ends, never a
    cut face), and the church's terrace cut into the foot of the slope."""
    rise = 9.0 * smooth((Y - WALL_Y) / 30.0)
    terrace = smooth((14.0 - abs(X)) / 3.0) * smooth((30.0 - Y) / 4.0)
    step = 0.0
    for x0, x1 in WALLS:
        inside = smooth((X - x0) / 1.0) * smooth((x1 - X) / 1.0)
        fade = smooth((X - x0 + 5.0) / 5.0) * smooth((x1 + 5.0 - X) / 5.0)
        step = max(step, 2.8 * fade * smooth((Y - WALL_Y + 0.4) / (0.8 + 5.0 * (1.0 - inside))))
    fall = 1.0 - smooth((math.hypot(X, Y) - (PL.reach - 20.0)) / 14.0)
    return (rise * (1.0 - terrace) + step) * fall


def seg(x, y, a, b):
    """How far along the segment a to b (metres) the point nearest (x, y) lies, its length, and the distance."""
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (L * L)))
    return t * L, L, math.hypot(x - ax - t * dx, y - ay - t * dy)


class Ways:
    """The main street and the promenade, narrowing away before the rim; the square and the church's forecourt; the
    cellar lanes; and the dark soil between the vine rows in each block."""
    order = 0

    def __init__(self, land_):
        self.mats = [land_.mat(material('tkRoad', '#7b7974', 0.85, vary='#73716c', vary_scale=60.0, bump=0.2, bump_scale=400.0)),
                     land_.mat(material('tkGravel', '#b9ad94', 0.95, vary='#ada18a', vary_scale=80.0, bump=0.3, bump_scale=500.0)),
                     land_.mat(material('tkPaving', '#a89e8c', 0.9, vary='#9c927f', vary_scale=150.0, bump=0.3, bump_scale=900.0)),
                     land_.mat(material('tkSoil', '#6b5a42', 0.95, vary='#625239', vary_scale=40.0, bump=0.4, bump_scale=300.0))]

    @staticmethod
    def kind(x, y, r=0.0):
        """Which surface lies within r metres of (x, y) metres: an index into mats, or None for the grass."""
        for a, b, half, k in WAYS:
            along, L, d = seg(x, y, a, b)
            if d < half * smooth(along / 10.0) * smooth((L - along) / 10.0) + r:
                return k
        for x0, y0, x1, y1, k in RECTS:
            if x0 - r < x < x1 + r and y0 - r < y < y1 + r:
                return k
        for x0, x1, y0, y1 in BLOCKS:
            if x0 - r < x < x1 + r and y0 - r < y < y1 + r and math.hypot(x, y) < VR + 1.0 + r:
                return 3
        return None

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        k = self.kind(x / S, y / S)
        if k is None:
            return None
        return self.mats[k]

    def clear(self, x, y, r):
        return self.kind(x / S, y / S, r / S) is None

    def dress(self):
        """Nothing to lay: each surface is its colour."""


land = Land(base=lambda x, y: hill(x / S, y / S) * S, grass=('#7ea44c', '#88ad53'), earth='#7d6a4c')
meander_river(land, [(-1.6, -1.06), (-0.8, -1.1), (0.0, -1.07), (0.8, -1.12), (1.6, -1.06)], width=0.25, wiggle=0.25, seed=17, reeds=50,
              riffles=0)
land.add(Ways(land))
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    """The ground's height in metres under (x, y) metres, the lowest under a footprint of radius r metres."""
    return land.ground(x * S, y * S, r * S) / S


def keep(x, y, r):
    land.occupy(x * S, y * S, r * S)


def keep_rect(x0, y0, x1, y1):
    """Keeps trees and grass off a rectangle, metres."""
    nx, ny = max(1, int((x1 - x0) / 3.0)), max(1, int((y1 - y0) / 3.0))
    for i in range(nx + 1):
        for j in range(ny + 1):
            keep(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 2.2)


# ------------------------------------------------------------------ materials
OCHRE = material('tkOchre', '#e2c57c', 0.8, vary='#d9bb72', vary_scale=60)
CREAM = material('tkCream', '#ece2c6', 0.8, vary='#e3d8bb', vary_scale=60)
WHITE = material('tkWhite', '#efede6', 0.6)
SAGE = material('tkSage', '#cfd6b6', 0.8, vary='#c6cdac', vary_scale=60)
BLUEGREY = material('tkBlueGrey', '#c6ced3', 0.8, vary='#bdc5ca', vary_scale=60)
GREY = material('tkGrey', '#b9b2a3', 0.85, vary='#afa898', vary_scale=80)
STONE = cavity(material('tkStone', '#c9bea6', 0.9, vary='#bfb39a', vary_scale=90, bump=0.4, bump_scale=700), 0.02, 0.55)
DARKSTONE = material('tkDarkStone', '#9a907e', 0.9, vary='#90866f', vary_scale=90)
TILE_ORANGE = material('tkTileOrange', '#ad6a40', 0.7, vary='#a0613b', vary_scale=200, bump=0.3, bump_scale=900)
TILE_DARK = material('tkTileDark', '#595c62', 0.6, vary='#52555b', vary_scale=200, bump=0.3, bump_scale=900)
COPPER = material('tkCopper', '#5d8b7c', 0.5, vary='#558273', vary_scale=60, metallic=0.3)
GOLD = material('tkGold', '#c9a23a', 0.3, metallic=1.0)
GLASS = material('tkGlass', '#2e3a44', 0.15, coat=0.6)
SHADE = material('tkShade', '#2a2622', 0.8)
DOOR = material('tkDoor', '#5a4230', 0.7, vary='#523b2a', vary_scale=80)
DIAL = material('tkDial', '#2c3440', 0.6)
BARREL = material('tkBarrel', '#7a5636', 0.8, vary='#6e4d30', vary_scale=60)
VINE = material('tkVine', '#557a30', 0.85, vary='#4c6f2b', vary_scale=40, bump=0.5, bump_scale=200)
LIMES = [material('tkLime', '#5d8a3a', 0.85, vary='#53803a', vary_scale=40, bump=0.4, bump_scale=120),
         material('tkLime2', '#6a9645', 0.85, vary='#5f8a3e', vary_scale=40, bump=0.4, bump_scale=120)]
BARK = material('tkBark', '#5e5446', 0.85)
ROLES = {'ochre': OCHRE, 'cream': CREAM, 'white': WHITE, 'sage': SAGE, 'bluegrey': BLUEGREY, 'grey': GREY, 'stone': STONE,
         'darkstone': DARKSTONE, 'tileOrange': TILE_ORANGE, 'tileDark': TILE_DARK, 'glass': GLASS, 'shade': SHADE, 'dark': SHADE,
         'door': DOOR}
CROWNS = {}
TRUNKS = bmesh.new()
VINES = bmesh.new()


def clock(fx, fy, nx, ny, z, tag):
    """A clock's dial on a wall facing (nx, ny): its dark ring, the white face and gilt hands."""
    rot = Vector((0.0, 0.0, 1.0)).rotation_difference(Vector((nx, ny, 0.0))).to_matrix().to_4x4()
    at = Matrix.Translation(PL.p(fx, fy, z)) @ rot
    lathe(f'clockRing{tag}', DIAL, [(1.35 * S, 0.0), (1.35 * S, 0.12 * S)], (0.0, 0.0, 0.0), segs=32, matrix=at)
    lathe(f'clockDial{tag}', WHITE, [(1.1 * S, 0.0), (1.1 * S, 0.22 * S)], (0.0, 0.0, 0.0), segs=32, matrix=at)
    hub = (fx + 0.3 * nx, fy + 0.3 * ny, z)
    bar(f'clockHour{tag}', GOLD, PL.p(*hub), PL.p(hub[0], hub[1], z + 0.6), 0.13 * S)
    bar(f'clockMinute{tag}', GOLD, PL.p(*hub), PL.p(hub[0] + 0.85 * ny, hub[1] - 0.85 * nx, z), 0.09 * S)


# ------------------------------------------------------------------ the church: the nave, its apse to the hill, the front's shoulders
NAVE = [(NX0, NY0), (NX1, NY0), (NX1, NY1), (NX0, NY1)]
K.box('ochre', NX0, NY0, NX1, NY1, -0.2, NH)
K.band('grey', NAVE, -0.2, 0.8, 0.18)
K.cornice('white', NAVE, NH, out=0.5, h=0.8)
K.pilasters(NX1, NY0, NX1, NY1, 4, 0.8, NH - 0.8, w=0.8, out=0.2, role='white', capitals=False)
K.pilasters(NX0, NY1, NX0, NY0, 4, 0.8, NH - 0.8, w=0.8, out=0.2, role='white', capitals=False)
for k in range(4):
    y = NY0 + (NY1 - NY0) * (k + 0.5) / 4
    for x, nx in ((NX1, 1.0), (NX0, -1.0)):
        K.window(x, y, 4.0, 1.8, 4.4, nx, 0.0, shape='round', frame='white', glass='glass', bars=False, depth=0.4)
K.prism_y('ochre', NY0, NY1, [(NX0, NH), (NX1, NH), (0.0, NH + 7.0)])
K.prism_y('tileOrange', NY0 + 0.2, NY1 - 0.2, [(NX0 - 0.6, NH - 0.4), (NX1 + 0.6, NH - 0.4), (0.0, NH + 7.55)])
K.apse(0.0, NY1, 6.0, NH - 1.0, 4.0, 90.0, wall='ochre', roof='tileOrange', trim='white', recess='shade', sides=5, windows=(-36.0, 36.0),
       window_w=1.5, window_h=3.6)
for s in (-1.0, 1.0):
    K.box('white', s * NX1 - 0.45, NY0 - 0.3, s * NX1 + 0.45, NY0 + 0.45, 0.8, NH - 0.8)          # the front's corner pilasters
    K.window(s * 5.55, NY0, 4.6, 1.4, 3.0, 0.0, -1.0, shape='round', frame='white', glass='glass', bars=False, depth=0.4)
    arc = [(s * (3.6 + 3.9 * math.sin(math.pi / 2 * k / 8)), NH + 3.6 * math.cos(math.pi / 2 * k / 8)) for k in range(9)]
    shoulder = [(s * 3.6, NH)] + arc if s > 0 else list(reversed(arc)) + [(s * 3.6, NH)]
    K.relief('ochre', 0.0, NY0, 0.0, -1.0, -0.3, 0.3, shoulder)
keep_rect(NX0, NY0, NX1, NY1 + 6.0)

# ------------------------------------------------------------------ the tower: ochre with white pilasters, the clocks, the belfry, the copper helm
TOWER = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('ochre', TX0, TY0, TX1, TY1, -0.2, TH)
K.band('grey', TOWER, -0.2, 0.8, 0.2)
for z in (NH, 17.4):
    K.string_course('white', TOWER, z, out=0.2, h=0.4)
K.cornice('white', TOWER, TH, out=0.6, h=0.9)
for cx, cy in TOWER:
    K.box('white', cx - 0.4, cy - 0.4, cx + 0.4, cy + 0.4, 0.8, TH - 0.9)
K.box('grey', -4.5, TY0 - 2.4, 4.5, TY0, -0.2, 0.25)               # the steps
K.box('grey', -3.5, TY0 - 1.2, 3.5, TY0, 0.25, 0.5)
K.opening('white', 0.0, TY0, 0.3, 3.2, 5.2, 0.0, -1.0, 'round', 0.45)
K.opening('door', 0.0, TY0, 0.5, 2.2, 4.1, 0.0, -1.0, 'round', 0.6)
K.window(0.0, TY0, 7.6, 1.6, 3.0, 0.0, -1.0, shape='round', frame='white', glass='glass', bars=False, depth=0.4)
for (fx, fy), (nx, ny), tag in (((TCX, TY0), (0.0, -1.0), 'S'), ((TX1, TCY), (1.0, 0.0), 'E'), ((TX0, TCY), (-1.0, 0.0), 'W'),
                                ((TCX, TY1), (0.0, 1.0), 'N')):
    K.opening('white', fx, fy, 18.3, 1.9, 3.8, nx, ny, 'round', 0.4)
    K.opening('shade', fx, fy, 18.5, 1.4, 3.4, nx, ny, 'round', 0.55)
    if tag != 'N':
        clock(fx, fy, nx, ny, 15.0, tag)
lathe('helm', COPPER, [(r * S, h * S) for r, h in ((3.7, 0.0), (3.7, 0.3), (2.8, 0.9), (3.3, 2.1), (3.1, 3.0), (2.1, 3.9), (1.0, 4.5), (0.9, 4.8))],
      PL.p(TCX, TCY, TH), segs=24, smooth=True)
lathe('lantern', WHITE, [(0.95 * S, 0.0), (0.95 * S, 1.8 * S)], PL.p(TCX, TCY, TH + 4.8), segs=8)
for k in range(4):
    a = math.pi / 2 * k
    K.opening('shade', TCX + 0.88 * math.cos(a), TCY + 0.88 * math.sin(a), TH + 5.1, 0.5, 1.1, math.cos(a), math.sin(a), 'round', 0.2)
lathe('onion', COPPER, [(r * S, h * S) for r, h in ((1.15, 0.0), (1.15, 0.2), (0.7, 0.5), (1.0, 1.1), (0.6, 1.8), (0.2, 2.3), (0.12, 2.7))],
      PL.p(TCX, TCY, TH + 6.6), segs=24, smooth=True)
lathe('ball', GOLD, [(0.0, 0.0), (0.35 * S, 0.15 * S), (0.35 * S, 0.5 * S), (0.0, 0.7 * S)], PL.p(TCX, TCY, TH + 9.2), segs=12, smooth=True)
bar('crossUp', GOLD, PL.p(TCX, TCY, TH + 9.8), PL.p(TCX, TCY, TH + 12.0), 0.16 * S)
bar('crossArm', GOLD, PL.p(TCX - 0.6, TCY, TH + 11.2), PL.p(TCX + 0.6, TCY, TH + 11.2), 0.14 * S)
keep_rect(TX0 - 1.0, TY0 - 2.5, TX1 + 1.0, TY1)

# ------------------------------------------------------------------ the Holy Trinity column on the square
CX, CY = -12.0, -23.0
K.box('grey', CX - 2.2, CY - 2.2, CX + 2.2, CY + 2.2, -0.2, 0.5)
K.box('grey', CX - 1.6, CY - 1.6, CX + 1.6, CY + 1.6, 0.5, 1.0)
K.box('white', CX - 0.9, CY - 0.9, CX + 0.9, CY + 0.9, 1.0, 3.4)
lathe('trinityColumn', WHITE, [(0.42 * S, 0.0), (0.36 * S, 5.6 * S)], PL.p(CX, CY, 3.4), segs=16, smooth=True)
for k in range(7):
    a = 2 * math.pi * k / 7
    K.blob('white', CX + 0.7 * math.cos(a), CY + 0.7 * math.sin(a), 8.4 + 0.35 * math.sin(3 * a), 0.55)
K.blob('white', CX, CY, 9.2, 0.7)
lathe('trinityBall', GOLD, [(0.0, 0.0), (0.3 * S, 0.15 * S), (0.3 * S, 0.45 * S), (0.0, 0.6 * S)], PL.p(CX, CY, 9.8), segs=12, smooth=True)
keep(CX, CY, 2.6)


# ------------------------------------------------------------------ the town: the town hall and the long baroque houses either side of the street
def town_house(x0, y0, x1, y1, h, wall, roof, face, kind='hip'):
    """A long baroque house, its eaves to the street on the side `face`, its windows in white frames on that side and
    the other, its door, and its tiled roof hipped or gabled."""
    K.house(x0, y0, x1, y1, h, wall, roof=roof, trim='white', front=face, roof_kind=kind, storey=3.6)
    yb = y0 if face[1] > 0 else y1
    n = max(1, int((x1 - x0) / 2.8))
    for f in range(max(1, int((h - 1.0) / 3.6))):
        for k in range(n):
            K.window(x0 + (x1 - x0) * (k + 0.5) / n, yb, 0.9 + 3.6 * f, 1.0, 1.6, 0.0, -face[1], frame='white', glass='glass', depth=0.2)
    keep_rect(x0, y0, x1, y1)


NORTH = [(-54.0, -45.5, 5.4, 'cream', 'tileOrange', 'hip'), (-44.0, -34.5, 7.8, 'ochre', 'tileDark', 'hip'),
         (-33.0, -24.0, 5.6, 'sage', 'tileOrange', 'gable'), (-22.5, -13.5, 8.2, 'white', 'tileOrange', 'hip'),
         (32.5, 42.0, 5.6, 'bluegrey', 'tileOrange', 'gable'), (43.5, 52.0, 7.6, 'cream', 'tileDark', 'hip')]
for x0, x1, h, wall, roof, kind in NORTH:
    town_house(x0, -8.5, x1, 1.0, h, wall, roof, (0.0, -1.0), kind)
SOUTH = [(-50.0, -40.0, 5.4, 'ochre', 'tileOrange'), (-38.0, -28.5, 7.4, 'cream', 'tileDark'), (27.0, 37.0, 7.4, 'white', 'tileOrange'),
         (39.0, 48.0, 5.4, 'sage', 'tileOrange')]
for x0, x1, h, wall, roof in SOUTH:
    town_house(x0, -28.0, x1, -20.5, h, wall, roof, (0.0, 1.0))
# the town hall: two storeys, its middle standing forward under a pediment, the little turret on its roof
HX0, HX1 = 14.0, 31.0
K.house(HX0, -8.5, HX1, 1.5, 9.4, 'cream', roof='tileOrange', trim='white', front=(0.0, -1.0), roof_kind='hip', storey=4.2)
K.box('cream', 20.0, -9.2, 25.0, -8.4, -0.2, 9.4)
K.band('white', [(20.0, -9.2), (25.0, -9.2), (25.0, -8.4), (20.0, -8.4)], 9.0, 9.4, 0.25)
K.pediment(20.0, -9.2, 25.0, -9.2, 9.4, 2.0, out=0.4, role='white', fill='cream')
K.opening('white', 22.5, -9.2, -0.05, 2.0, 3.2, 0.0, -1.0, 'round', 0.24)
K.opening('door', 22.5, -9.2, 0.0, 1.5, 2.9, 0.0, -1.0, 'round', 0.3)
K.window(22.5, -9.2, 5.0, 1.3, 2.2, 0.0, -1.0, shape='round', frame='white', glass='glass', bars=False, depth=0.3)
lathe('hallTurret', WHITE, [(S, 0.0), (S, 2.6 * S)], PL.p(22.5, -3.5, 12.0), segs=8)
lathe('hallTurretCap', COPPER, [(r * S, h * S) for r, h in ((1.2, 0.0), (1.2, 0.2), (0.8, 0.6), (1.0, 1.2), (0.5, 1.9), (0.1, 2.5))],
      PL.p(22.5, -3.5, 14.6), segs=16, smooth=True)
keep_rect(HX0, -9.2, HX1, 1.5)

# ------------------------------------------------------------------ the cellar rows: retaining walls with stone portals, arched doors, barrels
for x0, x1 in WALLS:
    K.box('stone', x0, WALL_Y - 0.4, x1, WALL_Y + 0.4, -0.3, 3.0)
    K.box('darkstone', x0 - 0.1, WALL_Y - 0.5, x1 + 0.1, WALL_Y + 0.5, 3.0, 3.25)
    keep_rect(x0, WALL_Y - 3.6, x1, WALL_Y + 1.0)
for k, x in enumerate(CELLARS):
    y = WALL_Y - 0.4
    K.box('stone', x - 1.9, y - 0.9, x + 1.9, y + 0.2, -0.2, 3.5)
    K.prism_y('stone', y - 0.9, y + 0.2, [(x - 1.9, 3.5), (x + 1.9, 3.5), (x, 4.6)])
    K.prism_y('tileOrange', y - 1.2, y + 1.2, [(x - 2.25, 3.35), (x + 2.25, 3.35), (x, 4.85)])
    K.opening('darkstone', x, y - 0.9, -0.05, 2.3, 2.85, 0.0, -1.0, 'round', 0.24)
    K.opening('door', x, y - 0.9, 0.0, 1.7, 2.5, 0.0, -1.0, 'round', 0.3)
    if k % 2 == 0:
        for j in range(2):
            lathe(f'barrel{k}{j}', BARREL, [(r * S, h * S) for r, h in ((0.42, 0.0), (0.52, 0.3), (0.52, 0.75), (0.42, 1.05))], (0.0, 0.0, 0.0), segs=16,
                  smooth=True, matrix=Matrix.Translation(PL.p(x + 2.3 + 1.2 * j, y - 1.6, 0.5)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))

# ------------------------------------------------------------------ the vineyard hill: blocks of vines in rows across the slope, press houses on the tracks
for x0, x1, y0, y1 in BLOCKS:
    y = y0 + 0.9
    while y < y1 - 0.5:
        if abs(y) < VR - 2.0:
            half = math.sqrt(VR ** 2 - y * y)
            xa, xb = max(x0 + 0.6, -half), min(x1 - 0.6, half)
            n = int((xb - xa) / 3.0) + 1
            if xb - xa > 3.0:
                pts = [PL.p(xa + (xb - xa) * i / n, y, gz(xa + (xb - xa) * i / n, y) + 0.45) for i in range(n + 1)]
                for p0, p1 in zip(pts, pts[1:]):
                    d = p1 - p0
                    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                    bmesh.ops.create_cube(VINES, size=1.0, matrix=Matrix.Translation((p0 + p1) / 2) @ rot
                                          @ Matrix.Diagonal(Vector((S, S, d.length + 0.3 * S, 1.0))))
        y += 2.2
finish('vineRows', VINES, VINE)
for x, y in PRESSES:
    z = gz(x, y, 3.5)
    K.box('white', x - 3.0, y - 2.3, x + 3.0, y + 2.3, z - 1.0, z + 2.9)
    K.prism_y('white', y - 2.3, y + 2.3, [(x - 3.0, z + 2.9), (x + 3.0, z + 2.9), (x, z + 5.1)])
    K.prism_y('tileOrange', y - 2.1, y + 2.1, [(x - 3.45, z + 2.6), (x + 3.45, z + 2.6), (x, z + 5.45)])
    K.opening('darkstone', x, y - 2.3, z - 0.05, 1.7, 2.35, 0.0, -1.0, 'round', 0.24)
    K.opening('door', x, y - 2.3, z, 1.2, 2.1, 0.0, -1.0, 'round', 0.3)
    K.window(x, y - 2.3, z + 3.4, 0.6, 0.8, 0.0, -1.0, frame='white', glass='glass', depth=0.2)
    keep_rect(x - 3.5, y - 2.8, x + 3.5, y + 2.8)


# ------------------------------------------------------------------ limes in groups on the square, woods on the crest behind
def tree(x, y, h, r, mat, seed):
    """A broadleaf tree: its trunk and a smooth crown of round blobs."""
    z = gz(x, y, 0.5)
    tr = 0.12 * r + 0.06
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, cap_tris=False, segments=8, radius1=tr * S, radius2=0.7 * tr * S, depth=(0.55 * h + 0.3) * S,
                          matrix=Matrix.Translation(PL.p(x, y, z + 0.275 * h - 0.15)))
    rr = random.Random(seed)
    blobs = CROWNS.setdefault(mat, [])
    for j in range(5):
        a = 2 * math.pi * j / 5 + rr.uniform(-0.3, 0.3)
        blobs.append((PL.p(x + 0.45 * r * math.cos(a), y + 0.45 * r * math.sin(a), z + 0.62 * h + rr.uniform(-0.3, 0.3)), 0.62 * r * S, 0.85))
    blobs.append((PL.p(x, y, z + 0.78 * h), 0.7 * r * S, 0.85))
    keep(x, y, r)


for k, (x, y) in enumerate(((15.5, -24.5), (19.0, -22.0), (18.5, -26.0), (-19.5, -25.5), (-22.0, -22.5))):
    tree(x, y, rng.uniform(8.5, 9.5), 2.6, LIMES[k % 2], 80 + k)


def avoid(x, y, r):
    return not land.clear(x, y, r)


def crest(x, y):
    return min((math.hypot(x, y) / S - 47.0) / 5.0, (y / S - 14.0) / 6.0)


wood(land, crest, kind='broadleaf', size=0.07, cap=40, seed=51, edge=0.1, gaps=0.1, avoid=avoid)
grass_drifts(land, None, size=0.024, density=0.6, cap=200, seed=52, colours=('#6f9a42', '#7fa64a', '#5f8a3a'), avoid=avoid)

# ------------------------------------------------------------------ people: on the square, the street, the promenade, at the cellar doors
SPOTS = [(-1.5, TY0 - 3.2), (1.8, TY0 - 4.0), (-9.5, -21.0), (-6.0, -24.5), (3.0, -22.0), (8.0, -12.5), (-30.0, -15.5), (36.0, -12.0),
         (-12.0, QY), (14.0, QY - 0.8), (-36.0, WALL_Y - 3.0), (-27.0, WALL_Y - 2.6), (28.0, WALL_Y - 3.0), (-17.0, 30.0)]
K.people([(x, y, gz(x, y)) for x, y in SPOTS], PL.people_scale(1.5), seed=1737)

K.build(ROLES)
finish('trunks', TRUNKS, BARK)
for mat_, blobs_ in CROWNS.items():
    blob_cloud(f'{mat_.name}Crowns', mat_, blobs_, subdivisions=2)

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the church's front and the street to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('tokaj-wine-region')

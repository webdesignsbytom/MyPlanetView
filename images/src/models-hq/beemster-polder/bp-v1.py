# Beemster Polder, North Holland, the Netherlands, in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres and kept low, as a museum model. The lake drained in 1612 and laid out in square plots: at its heart in
# Middenbeemster, where the tree-lined Middenweg crosses the Rijperweg, stands the Keyserkerk of Hendrick de Keyser,
# a brick hall church with tall round-arched windows under its slate roof, its square tower at the west end rising
# past its clocks to an open octagonal belfry, a lead cap and a spire. Round it: the village's gabled houses along the
# two roads, the roads lined with rows of trees and ditches, two stolp farms under their great thatched pyramids (each
# with its front house, the glazed tile mirror on its roof and a hay barrack), a lane to the farm, an orchard, a wheat
# field, and black and white cows in the green pastures between the ditches. The ditches fade out before the rim.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P beemster-polder.py -- beemster-polder-1024.png 1024 beemster-polder.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import Quaternion

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.02, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1612)
LEVEL_M = -0.45                                     # the ditches' water, metres
MW = -30.0                                          # the Middenweg's line (x)
RW = 30.0                                           # the Rijperweg's line (y)
LIMIT = 66.0                                        # roads end inside this radius, metres
END = math.sqrt(LIMIT ** 2 - MW ** 2)
NX0, NX1, NY0, NY1, NH = -12.0, 20.0, 2.0, 16.0, 11.0    # the church's nave and its walls' height
NYC = (NY0 + NY1) / 2
TX0, TX1, TY0, TY1 = -20.0, -12.0, 5.0, 13.0       # its tower
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
# the ditches: each end fading out (True) or stopping round at a road, a lane or another ditch
DITCHES = [((MW - 10.0, -50.0), (MW - 10.0, -20.0), True, False), ((MW + 10.0, -60.0), (MW + 10.0, -23.0), True, False),
           ((MW + 10.0, -46.0), (46.0, -46.0), False, True), ((6.0, -46.0), (6.0, -64.0), False, True),
           ((26.0, RW - 10.0), (62.0, RW - 10.0), False, True), ((30.0, RW + 10.0), (50.0, RW + 10.0), False, True)]
# the roads (index 0), lanes and paths (1): from, to, half-width, fading at each end
WAYS = [((MW, -END), (MW, END), 3.0, True, True, 0), ((-END, RW), (END, RW), 3.0, True, True, 0),
        ((MW + 2.5, -18.0), (24.0, -18.0), 1.8, False, False, 1), ((MW - 2.5, -14.0), (-45.0, -14.0), 1.8, False, False, 1),
        ((4.0, -17.0), (4.0, NY0 - 0.2), 1.2, False, False, 1)]
# the farmyard (1), the church square (2), the wheat field (3)
RECTS = [(22.0, -30.0, 29.5, -10.0, 1), (MW + 3.0, NY0 + 1.0, TX0, NY1 - 1.0, 2), (-17.0, -62.0, 3.0, -50.0, 3)]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def seg(x, y, a, b):
    """How far along the segment a to b (metres) the point nearest (x, y) lies, the segment's length, and how far
    (x, y) is from it."""
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (L * L)))
    return t * L, L, math.hypot(x - ax - t * dx, y - ay - t * dy)


def taper(along, L, fa, fb, run=10.0):
    """A ditch's or a road's width there, 0 to 1: full, or narrowing to nothing over its last `run` metres at an end
    that fades out."""
    return (smooth(along / run) if fa else 1.0) * (smooth((L - along) / run) if fb else 1.0)


class Water:
    """The polder's ditches: their grassed banks dropping to a muddy floor under still water, shallower and narrower
    towards an end that fades out, kept clear of trees and grass; the water laid at the end."""
    order = 1

    def __init__(self, land_):
        self.bed = land_.mat(material('bmBed', '#5a5040', 0.9, vary='#4c4436', vary_scale=30.0))
        self.water = material('bmWater', '#4a7a78', 0.1, vary='#548684', vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)

    def shape(self, x, y, z):
        X, Y = x / S, y / S
        zm = z / S
        for a, b, fa, fb in DITCHES:
            along, L, d = seg(X, Y, a, b)
            if d < 2.4:
                f = taper(along, L, fa, fb)
                zm = min(zm, zm + (-f - zm) * smooth((2.2 * f + 0.1 - d) / 0.8))
        return zm * S

    def pick(self, z, nzv, x, y):
        if z / S < LEVEL_M + 0.05 and math.hypot(x, y) < PLINTH_R - 0.05:
            return self.bed
        return None

    def clear(self, x, y, r):
        rm = r / S
        return all(seg(x / S, y / S, d[0], d[1])[2] > 2.8 + rm for d in DITCHES)

    def dress(self):
        """Each ditch's water a strip of quads as wide as its bank lets it be, round at an end that stops, each ditch a
        hair lower than the one before so none lies on another where they meet."""
        bm = bmesh.new()
        for k, (a, b, fa, fb) in enumerate(DITCHES):
            (ax, ay), (bx, by) = a, b
            L = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / L, (by - ay) / L
            z = LEVEL_M - 0.03 - 0.025 * k
            n = int(L / 0.8) + 1
            left, right = [], []
            for i in range(n + 1):
                u = L * i / n
                w = max(0.02, 2.05 * taper(u, L, fa, fb))
                left.append(bm.verts.new(PL.p(ax + ux * u - uy * w, ay + uy * u + ux * w, z)))
                right.append(bm.verts.new(PL.p(ax + ux * u + uy * w, ay + uy * u - ux * w, z)))
            for i in range(n):
                bm.faces.new((right[i], right[i + 1], left[i + 1], left[i]))
            for (px, py), sgn, open_, l_, r_ in (((bx, by), 1.0, fb, left[-1], right[-1]), ((ax, ay), -1.0, fa, right[0], left[0])):
                if open_:
                    continue
                hub = bm.verts.new(PL.p(px, py, z))
                head = math.atan2(sgn * uy, sgn * ux)
                rim = [r_] + [bm.verts.new(PL.p(px + 2.05 * math.cos(head - math.pi / 2 + math.pi * j / 10),
                                                 py + 2.05 * math.sin(head - math.pi / 2 + math.pi * j / 10), z)) for j in range(1, 10)] + [l_]
                for j in range(len(rim) - 1):
                    bm.faces.new((hub, rim[j], rim[j + 1]))
        finish('ditchWater', bm, self.water)


class Ways:
    """The roads, the farm lanes and paths, the farmyard, the church square and the wheat field: colours laid on the
    flat ground, the roads narrowing away before the rim."""
    order = 0

    def __init__(self, land_):
        self.mats = [land_.mat(material('bmRoad', '#7b7974', 0.85, vary='#73716c', vary_scale=60.0, bump=0.2, bump_scale=400.0)),
                     land_.mat(material('bmGravel', '#bcb29b', 0.95, vary='#b0a690', vary_scale=80.0, bump=0.3, bump_scale=500.0)),
                     land_.mat(material('bmPaving', '#a59a8a', 0.9, vary='#998e7e', vary_scale=150.0, bump=0.3, bump_scale=900.0)),
                     land_.mat(material('bmWheat', '#cbb262', 0.95, vary='#bea657', vary_scale=25.0, bump=0.4, bump_scale=300.0))]

    @staticmethod
    def kind(x, y, r=0.0):
        """Which surface lies within r metres of (x, y) metres: an index into mats, or None for the meadow."""
        for a, b, half, fa, fb, k in WAYS:
            along, L, d = seg(x, y, a, b)
            if d < half * taper(along, L, fa, fb) + r:
                return k
        for x0, y0, x1, y1, k in RECTS:
            if x0 - r < x < x1 + r and y0 - r < y < y1 + r:
                return k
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


land = Land(grass=('#6ea040', '#78aa46'))
land.add(Water(land))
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
    step = 3.0
    nx, ny = max(1, int((x1 - x0) / step)), max(1, int((y1 - y0) / step))
    for i in range(nx + 1):
        for j in range(ny + 1):
            keep(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 2.2)


# ------------------------------------------------------------------ materials
BRICK = cavity(material('bmBrick', '#8a5a40', 0.9, vary='#7e5139', vary_scale=120, bump=0.4, bump_scale=900), 0.02, 0.5)
DARKBRICK = material('bmDarkBrick', '#5e4033', 0.9, vary='#56392d', vary_scale=120)
STONE = material('bmStone', '#e3dccb', 0.7, vary='#d8d0be', vary_scale=60)
SLATE = material('bmSlate', '#4b525a', 0.6, vary='#454b52', vary_scale=80, bump=0.2, bump_scale=600)
LEAD = material('bmLead', '#6f7a80', 0.45, metallic=0.4)
GOLD = material('bmGold', '#c9a23a', 0.3, metallic=1.0)
GLASS = material('bmGlass', '#2e3a44', 0.15, coat=0.6)
SHADE = material('bmShade', '#2a2622', 0.8)
DOOR = material('bmDoor', '#3d5a44', 0.6)
WHITE = material('bmWhite', '#ecebe4', 0.6)
GREEN = material('bmGreen', '#2f5c48', 0.6, vary='#2b5442', vary_scale=60)
CREAM = material('bmCream', '#e4dcc6', 0.8, vary='#dcd3bc', vary_scale=60)
TILE_DARK = material('bmTileDark', '#3a3d42', 0.45, vary='#34373c', vary_scale=200, bump=0.3, bump_scale=900, coat=0.3)
TILE_ORANGE = material('bmTileOrange', '#a86a44', 0.7, vary='#9c6140', vary_scale=200, bump=0.3, bump_scale=900)
TILE_GREY = material('bmTileGrey', '#62666d', 0.6, vary='#5b5f66', vary_scale=200, bump=0.3, bump_scale=900)
THATCH = cavity(material('bmThatch', '#6e6352', 0.95, vary='#625847', vary_scale=200, bump=0.8, bump_scale=900), 0.02, 0.5)
TIMBER = material('bmTimber', '#6f5a44', 0.85, vary='#63503c', vary_scale=60)
HAY = material('bmHay', '#c9b26a', 0.95, vary='#bda660', vary_scale=60, bump=0.5, bump_scale=300)
DIAL = material('bmDial', '#2c3440', 0.6)
LIMES = [material('bmLime', '#5d8a3a', 0.85, vary='#53803a', vary_scale=40, bump=0.4, bump_scale=120),
         material('bmElm', '#6a9645', 0.85, vary='#5f8a3e', vary_scale=40, bump=0.4, bump_scale=120)]
FRUIT = material('bmFruit', '#7ea24f', 0.85, vary='#729647', vary_scale=40, bump=0.4, bump_scale=120)
BARK = material('bmBark', '#5e5446', 0.85)
COWS = [material('bmCowBlack', '#2b2927', 0.8), material('bmCowWhite', '#e8e4da', 0.8)]
ROLES = {'brick': BRICK, 'darkbrick': DARKBRICK, 'stone': STONE, 'slate': SLATE, 'glass': GLASS, 'shade': SHADE, 'door': DOOR,
         'white': WHITE, 'green': GREEN, 'cream': CREAM, 'tileDark': TILE_DARK, 'tileOrange': TILE_ORANGE, 'tileGrey': TILE_GREY,
         'thatch': THATCH, 'timber': TIMBER, 'hay': HAY}
BODIES = {}
CROWNS = {}
TRUNKS = bmesh.new()

# ------------------------------------------------------------------ the Keyserkerk: the nave
NAVE = [(NX0, NY0), (NX1, NY0), (NX1, NY1), (NX0, NY1)]
K.box('brick', NX0, NY0, NX1, NY1, -0.2, NH)
K.band('stone', NAVE, -0.2, 0.9, 0.18)
K.cornice('stone', NAVE, NH, out=0.55, h=0.8)
for cx, cy in NAVE:
    K.box('stone', cx - 0.45, cy - 0.45, cx + 0.45, cy + 0.45, 0.9, NH - 0.8)
K.prism_x('brick', NX0, NX1, [(NY0, NH), (NY1, NH), (NYC, NH + 8.0)])
K.prism_x('slate', NX0 + 0.25, NX1 - 0.25, [(NY0 - 0.6, NH - 0.4), (NY1 + 0.6, NH - 0.4), (NYC, NH + 8.55)])
BAY = (NX1 - NX0) / 5


def church_window(x, y, nx, ny, z, w, h):
    """A tall round-arched window in its sandstone frame, its mullion and transom."""
    K.window(x, y, z, w, h, nx, ny, shape='round', frame='stone', glass='glass', bars=False, depth=0.4)
    K.opening('stone', x, y, z, 0.2, h - 0.3, nx, ny, 'rect', 0.5)
    K.opening('stone', x, y, z + 0.55 * h, w, 0.2, nx, ny, 'rect', 0.5)


for k in range(5):
    x = NX0 + BAY * (k + 0.5)
    if k == 2:                                      # the south door in the middle bay, a window over it
        K.opening('stone', x, NY0, -0.1, 3.0, 4.4, 0.0, -1.0, 'round', 0.45)
        K.opening('door', x, NY0, 0.0, 2.2, 3.8, 0.0, -1.0, 'round', 0.6)
        church_window(x, NY0, 0.0, -1.0, 5.8, 2.4, 3.8)
    else:
        church_window(x, NY0, 0.0, -1.0, 3.0, 2.6, 6.2)
    church_window(x, NY1, 0.0, 1.0, 3.0, 2.6, 6.2)
for dy in (-3.2, 3.2):
    church_window(NX1, NYC + dy, 1.0, 0.0, 3.0, 2.2, 5.6)
church_window(NX1, NYC, 1.0, 0.0, NH + 1.2, 1.4, 2.6)
keep_rect(NX0, NY0, NX1, NY1)

# ------------------------------------------------------------------ the tower: brick with sandstone quoins and string courses
TOWER = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('brick', TX0, TY0, TX1, TY1, -0.2, 22.0)
K.band('stone', TOWER, -0.2, 1.0, 0.22)
for z in (8.0, 13.0):
    K.string_course('stone', TOWER, z, out=0.2, h=0.35)
K.cornice('stone', TOWER, 22.0, out=0.6, h=0.9)
for cx, cy in TOWER:
    K.box('stone', cx - 0.4, cy - 0.4, cx + 0.4, cy + 0.4, 1.0, 21.2)
K.parapet(TOWER, 22.0, closed=True, h=1.1, spacing=0.8, role='stone')
K.opening('stone', TX0, TCY, -0.1, 3.4, 5.0, -1.0, 0.0, 'round', 0.5)        # the west door to the Middenweg
K.opening('door', TX0, TCY, 0.0, 2.4, 4.2, -1.0, 0.0, 'round', 0.7)
for (fx, fy), (nx, ny) in (((TCX, TY0), (0.0, -1.0)), ((TX0, TCY), (-1.0, 0.0)), ((TCX, TY1), (0.0, 1.0))):
    if nx > -0.5:
        K.window(fx, fy, 3.5, 1.6, 3.0, nx, ny, shape='round', frame='stone', glass='glass', bars=False, depth=0.4)
    K.window(fx, fy, 9.2, 1.4, 2.6, nx, ny, shape='round', frame='stone', glass='glass', bars=False, depth=0.4)
    for off in (-1.4, 1.4):                         # the louvred belfry lights
        K.opening('stone', fx - ny * off, fy + nx * off, 16.6, 1.6, 4.0, nx, ny, 'round', 0.4)
        K.opening('shade', fx - ny * off, fy + nx * off, 16.8, 1.2, 3.6, nx, ny, 'round', 0.55)
    rot = Vector((0.0, 0.0, 1.0)).rotation_difference(Vector((nx, ny, 0.0))).to_matrix().to_4x4()
    at = Matrix.Translation(PL.p(fx, fy, 14.7)) @ rot                       # the clock
    lathe(f'clockRing{nx:+.0f}{ny:+.0f}', DIAL, [(1.45 * S, 0.0), (1.45 * S, 0.12 * S)], (0.0, 0.0, 0.0), segs=32, matrix=at)
    lathe(f'clockDial{nx:+.0f}{ny:+.0f}', WHITE, [(1.2 * S, 0.0), (1.2 * S, 0.22 * S)], (0.0, 0.0, 0.0), segs=32, matrix=at)
    hub = (fx + 0.3 * nx, fy + 0.3 * ny, 14.7)
    bar(f'clockHour{nx:+.0f}{ny:+.0f}', GOLD, PL.p(*hub), PL.p(hub[0], hub[1], 15.35), 0.14 * S)
    bar(f'clockMinute{nx:+.0f}{ny:+.0f}', GOLD, PL.p(*hub), PL.p(hub[0] + 0.95 * ny, hub[1] - 0.95 * nx, 14.7), 0.1 * S)

# the open octagonal belfry, its cornice, the lead cap, the lantern and the spire
TURN8 = Matrix.Rotation(math.radians(22.5), 4, 'Z')


def octagon(name, mat, profile, z):
    lathe(name, mat, [(r * S, h * S) for r, h in profile], (0.0, 0.0, 0.0), segs=8, matrix=Matrix.Translation(PL.p(TCX, TCY, z)) @ TURN8)


octagon('belfry', STONE, [(3.3, 0.0), (3.3, 5.6)], 22.0)
for k in range(8):
    a = math.radians(45.0 * k)
    K.opening('shade', TCX + 3.05 * math.cos(a), TCY + 3.05 * math.sin(a), 23.0, 1.3, 3.4, math.cos(a), math.sin(a), 'round', 0.5)
octagon('belfryCornice', STONE, [(3.6, 0.0), (3.6, 0.5)], 27.6)
octagon('cap', LEAD, [(3.4, 0.0), (3.4, 0.3), (3.0, 0.9), (2.2, 1.8), (1.3, 2.8), (0.9, 3.6), (0.9, 3.9)], 28.1)
octagon('lantern', STONE, [(0.95, 0.0), (0.95, 1.8)], 32.0)
octagon('lanternCap', LEAD, [(1.15, 0.0), (1.15, 0.3)], 33.8)
K.spire(TCX, TCY, 34.1, 1.0, 5.5, LEAD, sides=8, finial='ball', finial_mat=GOLD, name='spire')
keep_rect(TX0, TY0, TX1, TY1)


# ------------------------------------------------------------------ the village: gabled houses along the two roads
def house(x0, y0, x1, y1, h, face, wall, roof):
    """A village house with its gable to the road on the side `face`: brick, cream plaster or green-painted boards,
    white window frames with glazing bars and a white eaves board, the door, and its tiled roof running back from the
    gable."""
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box(wall, x0, y0, x1, y1, -0.2, h)
    K.band('white', out, h - 0.3, h, 0.15)
    if face[1]:
        cx, rise = (x0 + x1) / 2, 0.75 * (x1 - x0)
        K.prism_y(wall, y0, y1, [(x0, h), (x1, h), (cx, h + rise)])
        K.prism_y(roof, y0 + 0.2, y1 - 0.2, [(x0 - 0.45, h - 0.3), (x1 + 0.45, h - 0.3), (cx, h + rise + 0.45)])
    else:
        cy, rise = (y0 + y1) / 2, 0.75 * (y1 - y0)
        K.prism_x(wall, x0, x1, [(y0, h), (y1, h), (cy, h + rise)])
        K.prism_x(roof, x0 + 0.2, x1 - 0.2, [(y0 - 0.45, h - 0.3), (y1 + 0.45, h - 0.3), (cy, h + rise + 0.45)])
    for (ax, ay), (bx, by) in zip(out, out[1:] + out[:1]):
        L = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / L, -(bx - ax) / L
        front = (round(nx), round(ny)) == face
        n = max(1, int(L / (2.2 if front else 2.8)))
        for k in range(n):
            t = (k + 0.5) / n
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            if front and k == n // 2:
                K.opening('white', px, py, -0.05, 1.4, 2.55, nx, ny, 'rect', 0.24)
                K.opening('door', px, py, 0.0, 1.05, 2.35, nx, ny, 'rect', 0.3)
            else:
                K.window(px, py, 0.9, 1.0, 1.6, nx, ny, frame='white', glass='glass', depth=0.22)
            if front and h > 4.6:
                K.window(px, py, 3.4, 0.9, 1.2, nx, ny, frame='white', glass='glass', depth=0.22)
        if front:
            K.window((ax + bx) / 2, (ay + by) / 2, h + 0.8, 0.8, 1.0, nx, ny, frame='white', glass='glass', depth=0.22)
    keep_rect(x0, y0, x1, y1)


WALLS = ['brick', 'cream', 'green', 'brick', 'white', 'darkbrick']
ROOFS = ['tileOrange', 'tileDark', 'tileGrey', 'tileDark', 'tileOrange']
HOUSES = []
for k, y in enumerate((2.0, 10.5, 18.5, 38.0, 46.5)):          # the Middenweg's west side, facing the road
    w = 6.4 + 0.5 * (k % 3)
    HOUSES.append((MW - 5.0 - 9.5, y, MW - 5.0, y + w, (1, 0)))
for k, x in enumerate((-52.0, -43.0, -8.0, 6.0, 18.0)):       # the Rijperweg's north side
    w = 6.6 + 0.4 * (k % 2)
    HOUSES.append((x, RW + 5.0, x + w, RW + 14.0, (0, -1)))
for y in (38.0, 46.5):                                         # the Middenweg's east side past the crossing
    HOUSES.append((MW + 5.0, y, MW + 14.0, y + 6.6, (-1, 0)))
for k, (x0, y0, x1, y1, face) in enumerate(HOUSES):
    house(x0, y0, x1, y1, 4.4 + 0.7 * (k % 3), face, WALLS[k % len(WALLS)], ROOFS[k % len(ROOFS)])


# ------------------------------------------------------------------ the stolp farms
def stolp(cx, cy, half, rise, turn, tag):
    """A stolp farm, built facing -y about the origin then turned by `turn` and set at (cx, cy) metres: the square
    barn's low brick walls under the great thatched pyramid, the glazed tile mirror low on the pyramid's front, the
    green barn doors at the side; before it the front house of two storeys under its own tiled roof, its gable to the
    road with white-framed windows, green shutters and the door; the hay barrack beside it, its thatched roof on four
    tall poles over the hay."""
    before = set(bpy.data.objects)
    KF = Kit(PL)
    vw, vd, vh = 3.4, 6.5, 6.0                     # the front house: half its width, its depth, its walls' height
    KF.box('brick', -half, -half, half, half, -0.2, 3.0)
    KF.band('darkbrick', [(-half, -half), (half, -half), (half, half), (-half, half)], -0.2, 0.6, 0.08)
    KF.hip('thatch', -half, -half, half, half, 2.9, rise, over=0.9)
    H = half + 0.9
    n = Vector((0.0, -rise, H)).normalized()

    def on_roof(u, t, lift):
        return PL.p(u * H * (1.0 - t), -H * (1.0 - t), 2.9 + rise * t) + n * lift * S
    bm = KF.bm('tileDark')
    corners = ((-0.62, 0.0), (0.62, 0.0), (0.62, 0.5), (-0.62, 0.5))
    add_prism(bm, [bm.verts.new(on_roof(u, t, 0.06)) for u, t in corners], [bm.verts.new(on_roof(u, t, 0.24)) for u, t in corners])
    y0, y1 = -half - vd, -half + 0.3
    KF.box('brick', -vw, y0, vw, y1, -0.2, vh)
    KF.band('darkbrick', [(-vw, y0), (vw, y0), (vw, y1), (-vw, y1)], -0.2, 0.6, 0.08)
    KF.band('white', [(-vw, y0), (vw, y0), (vw, y1), (-vw, y1)], vh - 0.35, vh, 0.2)
    KF.prism_y('brick', y0, y1, [(-vw, vh), (vw, vh), (0.0, vh + 4.2)])
    KF.prism_y('tileDark', y0 + 0.2, 0.0, [(-vw - 0.45, vh - 0.3), (vw + 0.45, vh - 0.3), (0.0, vh + 4.65)])
    KF.opening('white', 0.0, y0, -0.05, 1.5, 2.6, 0.0, -1.0, 'rect', 0.24)
    KF.opening('green', 0.0, y0, 0.0, 1.1, 2.4, 0.0, -1.0, 'rect', 0.3)
    for x, z, w, h in ((-2.0, 0.9, 1.1, 1.7), (2.0, 0.9, 1.1, 1.7), (-1.5, 3.6, 1.0, 1.4), (1.5, 3.6, 1.0, 1.4), (0.0, 6.6, 0.8, 1.1)):
        KF.window(x, y0, z, w, h, 0.0, -1.0, frame='white', glass='glass', depth=0.22)
        if z < 4.0:
            for s in (-1.0, 1.0):
                KF.opening('green', x + s * (w / 2 + 0.42), y0, z - 0.05, 0.5, h + 0.1, 0.0, -1.0, 'rect', 0.26)
    for s in (-1.0, 1.0):
        for t in (0.3, 0.72):
            KF.window(s * vw, y0 + vd * t, 0.9, 1.0, 1.6, s, 0.0, frame='white', glass='glass', depth=0.22)
    KF.chimney(1.5, y0 + 3.0, 8.0, 2.6, w=0.8, role='brick', cap='white')
    KF.opening('white', -half, 2.0, -0.05, 4.2, 2.75, -1.0, 0.0, 'rect', 0.24)     # the barn doors
    KF.opening('green', -half, 2.0, 0.0, 3.8, 2.6, -1.0, 0.0, 'rect', 0.3)
    for x, y, nx, ny in ((half, -4.0, 1.0, 0.0), (half, 4.0, 1.0, 0.0), (-4.0, half, 0.0, 1.0), (4.0, half, 0.0, 1.0), (-half, -5.5, -1.0, 0.0)):
        KF.window(x, y, 1.4, 0.9, 0.8, nx, ny, frame='white', glass='glass', depth=0.22)
    hx, hy = half + 6.0, -half + 3.0                # the hay barrack
    for sx in (-2.6, 2.6):
        for sy in (-2.6, 2.6):
            KF.box('timber', hx + sx - 0.17, hy + sy - 0.17, hx + sx + 0.17, hy + sy + 0.17, -0.2, 8.9)
    KF.box('hay', hx - 2.4, hy - 2.4, hx + 2.4, hy + 2.4, -0.1, 4.8)
    KF.hip('hay', hx - 2.4, hy - 2.4, hx + 2.4, hy + 2.4, 4.75, 1.0, over=0.0)
    KF.hip('thatch', hx - 2.9, hy - 2.9, hx + 2.9, hy + 2.9, 6.2, 2.0, over=0.2)
    KF.build(ROLES, name=tag)
    M = Matrix.Translation(Vector((cx * S, cy * S, 0.0))) @ Matrix.Rotation(turn, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = M @ ob.matrix_world
    ca, sa = math.cos(turn), math.sin(turn)
    spans = ((-half - 1.0, -half - 1.0, half + 1.0, half + 1.0), (-vw - 0.5, y0 - 0.5, vw + 0.5, -half), (hx - 3.2, hy - 3.2, hx + 3.2, hy + 3.2))
    for la, lb, lc, ld in spans:
        xa, ya = cx + la * ca - lb * sa, cy + la * sa + lb * ca
        xb, yb = cx + lc * ca - ld * sa, cy + lc * sa + ld * ca
        keep_rect(min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb))


stolp(38.0, -24.0, 9.0, 13.0, 0.0, 'stolpRight')
stolp(-58.0, -14.0, 7.0, 10.5, math.pi / 2, 'stolpLeft')


# ------------------------------------------------------------------ trees: the rows along the roads, the churchyard's limes, the orchard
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


ROW = []
for y in range(-58, 0, 8):
    for x, gap in ((MW - 6.0, -14.0), (MW + 6.0, -18.0)):
        if abs(y - gap) > 4.0:
            ROW.append((x, float(y)))
for x in range(30, 64, 8):
    for y in (RW - 6.0, RW + 6.0):
        ROW.append((float(x), y))
ROW += [(24.5, 4.5), (25.0, 13.0)]
for k, (x, y) in enumerate(ROW):
    if PL.r(x, y) < PL.reach - 12.0:
        tree(x, y, rng.uniform(9.0, 10.5), rng.uniform(2.6, 3.0), LIMES[k % 2], 70 + k)
for i, x in enumerate((52.0, 57.0, 62.0)):
    for j, y in enumerate((-19.0, -14.0, -9.0)):
        if PL.r(x, y) < PL.reach - 8.0:
            tree(x + rng.uniform(-0.4, 0.4), y + rng.uniform(-0.4, 0.4), 4.2, 1.7, FRUIT, 120 + 3 * i + j)


# ------------------------------------------------------------------ cows in the pastures
def cow(x0, y0, a, graze, mat):
    """A cow drawn 1.5 times its size: the deep body, the head down to graze or up, short legs."""
    s = 1.5
    z0 = gz(x0, y0)
    ca, sa = math.cos(a), math.sin(a)

    def b(u, v, w, r, size=(1.0, 1.0, 1.0), pitch=0.0):
        BODIES.setdefault(mat, []).append((PL.p(x0 + s * (u * ca - v * sa), y0 + s * (u * sa + v * ca), z0 + w * s), r * s * S, size,
                                           Quaternion((0.0, 0.0, 1.0), a) @ Quaternion((0.0, 1.0, 0.0), pitch)))
    b(0.0, 0.0, 1.05, 0.48, (1.6, 0.85, 0.9))
    b(0.95, 0.0, 1.15 - 0.6 * graze, 0.24, (1.5, 0.8, 0.85), 0.2 + 0.8 * graze)
    for u in (0.55, -0.55):
        for v in (-0.22, 0.22):
            b(u, v, 0.4, 0.12, (1.0, 1.0, 3.2))
    b(-0.85, 0.0, 0.8, 0.05, (1.0, 1.0, 4.0))


HERD = []
for x0, x1, y0, y1, n in ((10.0, 48.0, -64.0, -51.0, 7), (-14.0, 24.0, -42.0, -23.0, 4), (-66.0, -45.0, -42.0, -26.0, 3)):
    placed, tries = 0, 0
    while placed < n and tries < 400:
        tries += 1
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if PL.r(x, y) < PL.reach - 5.0 and land.clear(x * S, y * S, 2.5 * S) and all(math.hypot(x - hx, y - hy) > 4.5 for hx, hy in HERD):
            HERD.append((x, y))
            keep(x, y, 2.6)
            placed += 1
for k, (x, y) in enumerate(HERD):
    cow(x, y, rng.uniform(0.0, 2 * math.pi), 1.0 if k % 3 else 0.0, COWS[k % 2])


# ------------------------------------------------------------------ woods behind the village and the farms, grass in the meadows
def behind(x, y):
    return (y / S - 50.0) / 8.0


def avoid(x, y, r):
    return not land.clear(x, y, r)


wood(land, behind, kind='broadleaf', size=0.075, cap=50, seed=41, avoid=avoid)
wood(land, (50.0 * S, 3.0 * S, 9.0 * S), kind='broadleaf', size=0.065, cap=14, seed=42, edge=0.1, gaps=0.0, avoid=avoid)
wood(land, (-57.0 * S, 13.0 * S, 7.0 * S), kind='broadleaf', size=0.065, cap=10, seed=43, edge=0.1, gaps=0.0, avoid=avoid)
grass_drifts(land, None, size=0.024, density=0.7, cap=240, seed=44, colours=('#5f8f3a', '#6f9c42', '#4f7f34'), avoid=avoid)

# ------------------------------------------------------------------ people: at the church, on the lane, in the farmyard
SPOTS = [(TX0 - 2.5, TCY - 1.0), (TX0 - 4.0, TCY + 2.0), (4.8, NY0 - 2.2), (2.6, NY0 - 4.0), (4.6, -10.0), (-8.0, -18.6), (12.0, -17.4),
         (25.5, -20.0), (27.0, -15.0), (-44.0, -12.5), (MW + 2.0, -36.0)]
K.people([(x, y, gz(x, y)) for x, y in SPOTS], PL.people_scale(1.5), seed=1612)

K.build(ROLES)
finish('trunks', TRUNKS, BARK)
for mat_, blobs_ in CROWNS.items():
    blob_cloud(f'{mat_.name}Crowns', mat_, blobs_, subdivisions=2)
for mat_, els in BODIES.items():
    mb = bpy.data.metaballs.new(f'{mat_.name}Body')
    mb.resolution = mb.render_resolution = 0.0012
    for c, r, size, q in els:
        el = mb.elements.new(type='ELLIPSOID')
        el.co = c
        el.radius = 1.6 * r
        el.size_x, el.size_y, el.size_z = size
        el.rotation = q
    mb.materials.append(mat_)
    bpy.context.collection.objects.link(bpy.data.objects.new(f'{mat_.name}Body', mb))

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the church's south side and the farm's front to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('beemster-polder')

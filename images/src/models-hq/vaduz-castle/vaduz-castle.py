# Vaduz Castle, Liechtenstein, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres with the town
# to the south and kept low, as a museum model: the princes' castle on its crag above Vaduz. The tall square keep with
# its steep hipped roof of dark tiles; the wings round the courtyard in white render over walls of rough stone, the long
# residential wing towards the town with its red-and-white shutters and its gate; the great round bastion at the front
# corner and the round bastion at the back with their low tiled caps, the slim round tower at the other front corner,
# the chapel's little turret with its onion. Under it the crag of blocky jointed rock in two steps, shrubs and grass in
# its cracks and on the ledge between, the forest of conifer and broadleaf groups climbing both its ends and the
# mountainside behind; on the slope below the castle the Herawingert, its rows of leafy hedges on stakes following the
# contour with the soil between them; the valley road fading out before the rim at both ends, a few of the town's
# houses with their fronts to the camera, a group of trees on the lawn. The crag is
# far lower than the real one; St. Florin's and the Alps are left out.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P vaduz-castle.py -- vaduz-castle-1024.png 1024 vaduz-castle.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.035, origin=(0.0, 0.0))
S = PL.S
CL_A = [(-8.0, -15.0), (6.0, -14.5), (18.0, -12.5), (30.0, -8.0)]  # the crag's lower step (metres): the vineyard's slope west of it
CL_B = [(-28.0, -4.5), (-16.0, -7.5), (-4.0, -8.5), (8.0, -8.0), (19.0, -6.0), (27.0, -2.0)]       # its upper step, the castle above it
ROCKS, TALUS = ('#a39c8f',), '#a39c8f'                 # one warm grey
ROAD_Y = -21.0                                                       # the valley road: its line, half its width, its fading ends
ROADS = [((-27.0, ROAD_Y), (0.0, ROAD_Y)), ((33.0, ROAD_Y), (0.0, ROAD_Y))]
VX0, VX1, VY0 = -30.0, -6.5, -18.3                                  # the Herawingert: its rows' ends and its lowest row
VROWS = [VY0 + 1.7 * k for k in range(5)]
CASTLE = (-15.0, -6.0, 18.0, 20.0)                                   # the castle's main block, the bastions apart


def base(x, y):
    """The valley floor rising gently to the crag's foot and the mountainside rising again behind the castle, its
    outline varied, all coming down to the valley's level inside the rim (tile units in and out)."""
    Y = y / S
    n = scenery._nz(x * 1.3, y * 1.3, 5.1)
    slope = 3.0 * sst(-38.0, -17.0, Y) + 7.5 * sst(-20.5, -10.5, Y) * (1.0 - sst(-7.0, 1.0, x / S))   # the vineyard's slope
    mount = (9.0 + 3.5 * n) * sst(20.0, 36.0, Y + 6.0 * scenery._nz(x * 0.9, 0.3, 7.3))
    return (slope + mount) * S * (1.0 - sst(PLINTH_R - 0.42, PLINTH_R - 0.07, math.hypot(x, y))) + 0.004 * n


def seg(x, y, a, b):
    """How far along the segment a to b (metres) the point nearest (x, y) lies, and how far (x, y) is from it."""
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (L * L)))
    return t * L, math.hypot(x - ax - t * dx, y - ay - t * dy)


class Valley:
    """The valley road in asphalt, fading into the grass at both ends, and the vineyard's soil between its rows."""
    order = 1

    def __init__(self, land_):
        self.mats = [land_.mat(material('vzRoad', '#7a7670', 0.9, vary='#716d67', vary_scale=60.0, bump=0.2, bump_scale=500.0)),
                     land_.mat(material('vzSoil', '#7a6247', 0.95, vary='#6f5840', vary_scale=40.0, bump=0.4, bump_scale=400.0))]

    @staticmethod
    def kind(x, y, r=0.0):
        """Which surface lies within r metres of (x, y) metres: 0 the road, 1 the vineyard's soil, or None."""
        for a, b in ROADS:
            along, off = seg(x, y, a, b)
            if off < 2.0 * sst(0.0, 8.0, along + 1.5 * scenery._nz(x * 0.4, y * 0.4, 9.1)) + r:
                return 0
        if VX0 - 0.5 - r < x < VX1 + 0.5 + r and VY0 - 0.9 - r < y < VROWS[-1] + 0.9 + r and math.hypot(x, y) < 38.5 + r and UPPER.clear(x * S, y * S, 0.0):
            return 1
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


land = Land(base=base, earth='#9d968a')
LOWER = cliff(land, [(x * S, y * S) for x, y in CL_A], height=7.5 * S, seed=13, colours=ROCKS, talus=TALUS, fade=0.22, back=None)
UPPER = cliff(land, [(x * S, y * S) for x, y in CL_B], height=6.5 * S, seed=17, colours=ROCKS, talus=TALUS, fade=0.25, back=None)
for rock_ in (LOWER, UPPER):                        # blocky jointed rock: a few thick hard beds, broad vertical joints, strong relief
    rock_.beds = [(-0.05 * rock_.H + 0.4 * rock_.H * i, 0.4 * rock_.H, True, 0) for i in range(4)]
    rock_.R = 0.09 * rock_.H
    rock_.jw = 0.04
land.add(Valley(land))
land.build()
K = Kit(PL)


def gz(x, y):
    """The ground's height in metres at (x, y) metres."""
    return land.z(x * S, y * S) / S


def zrange(x0, y0, x1, y1):
    zs = [gz(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * j / 4) for i in range(5) for j in range(5)]
    return min(zs), max(zs)


def keep(x, y, r):
    land.occupy(x * S, y * S, r * S)


def keep_rect(x0, y0, x1, y1):
    """Keeps trees and grass off a rectangle, metres."""
    nx, ny = max(1, int((x1 - x0) / 3.0)), max(1, int((y1 - y0) / 3.0))
    for i in range(nx + 1):
        for j in range(ny + 1):
            keep(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 2.2)


def lift(before, z):
    """Sets everything made since `before` up by z metres."""
    M_ = Matrix.Translation(Vector((0.0, 0.0, z * S)))
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = M_ @ ob.matrix_world


def ring(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def window_set(k, x, y, z, nx, ny, w=1.1, h=1.7, leaves=('shutRed', 'shutWhite'), d0=-0.05, d=0.34):
    """A window set in a reveal: its surround standing out d metres round the glass, a deep sill, the glazing bars,
    and its two shutter leaves standing open either side, their chevrons (or louvres, for green ones) in relief."""
    m, hw = 0.2, w / 2
    for prof in ([(-hw - m, z), (-hw, z), (-hw, z + h), (-hw - m, z + h)], [(hw, z), (hw + m, z), (hw + m, z + h), (hw, z + h)],
                 [(-hw - m, z + h), (hw + m, z + h), (hw + m, z + h + m), (-hw - m, z + h + m)]):
        k.relief('frame', x, y, nx, ny, d0, d, prof)
    k.relief('frame', x, y, nx, ny, d0, d + 0.14, [(-hw - m - 0.1, z - 0.2), (hw + m + 0.1, z - 0.2), (hw + m + 0.1, z), (-hw - m - 0.1, z)])
    k.relief('glass', x, y, nx, ny, d0, 0.02, [(-hw, z), (hw, z), (hw, z + h), (-hw, z + h)])
    k.relief('frame', x, y, nx, ny, d0, 0.1, [(-0.035, z), (0.035, z), (0.035, z + h), (-0.035, z + h)])
    k.relief('frame', x, y, nx, ny, d0, 0.1, [(-hw, z + 0.62 * h - 0.035), (hw, z + 0.62 * h - 0.035), (hw, z + 0.62 * h + 0.035), (-hw, z + 0.62 * h + 0.035)])
    if not leaves:
        return
    base, top = leaves
    lw = hw + 0.02
    for sg in (-1.0, 1.0):
        u0, u1 = sorted((sg * (hw + m + 0.02), sg * (hw + m + 0.02 + lw)))
        k.relief(base, x, y, nx, ny, d0, 0.16, [(u0, z - 0.05), (u1, z - 0.05), (u1, z + h + 0.05), (u0, z + h + 0.05)])
        um = (u0 + u1) / 2
        if top == 'shutWhite':                                       # the chevrons, white on red, pointing up
            dv, t = 0.16, 0.13
            for j in range(5):
                zc = z + 0.12 + (h - 0.4) * j / 4
                k.relief(top, x, y, nx, ny, 0.1, 0.22, [(u0, zc), (um, zc + dv), (um, zc + dv + t), (u0, zc + t)])
                k.relief(top, x, y, nx, ny, 0.1, 0.22, [(um, zc + dv), (u1, zc), (u1, zc + t), (um, zc + dv + t)])
        else:                                                        # louvres
            for j in range(7):
                zc = z + 0.08 + (h - 0.2) * j / 6
                k.relief(top, x, y, nx, ny, 0.1, 0.2, [(u0 + 0.04, zc), (u1 - 0.04, zc), (u1 - 0.04, zc + 0.06), (u0 + 0.04, zc + 0.06)])


def loophole(k, x, y, z, nx, ny, w=0.6, h=1.0, d0=-0.3, d=0.5):
    """A gun port set deep in the wall: a round-headed stone surround standing well out round its dark slot."""
    k.relief('trim', x, y, nx, ny, d0, d, [(u, z + v) for u, v in Kit.arch_band(w + 0.5, h + 0.3, w, h, 'round')])
    k.relief('trim', x, y, nx, ny, d0, d + 0.1, [(-w / 2 - 0.35, z - 0.25), (w / 2 + 0.35, z - 0.25), (w / 2 + 0.35, z), (-w / 2 - 0.35, z)])
    k.relief('dark', x, y, nx, ny, d0, 0.0, [(-w / 2, z), (w / 2, z), (w / 2, z + h - w / 2), (0.0, z + h), (-w / 2, z + h - w / 2)])


def hip_rolls(k, x0, y0, x1, y1, z, rise, over=0.6, r=0.14):
    """The ridge and hip rolls of a hipped roof built by Kit.hip with the same figures."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy, half = (xa + xb) / 2, (ya + yb) / 2, abs((xb - xa) - (yb - ya)) / 2
    if xb - xa >= yb - ya:
        t0, t1 = (cx - half, cy), (cx + half, cy)
    else:
        t0, t1 = (cx, cy - half), (cx, cy + half)
    zt = z + rise
    pts = lambda a, b: [tuple(PL.p(a[0], a[1], a[2])), tuple(PL.p(b[0], b[1], b[2]))]
    if half > 0.05:
        tube(f'ridge{x0:.0f}{y0:.0f}', RIDGE, pts((*t0, zt + 0.05), (*t1, zt + 0.05)), r * S)
    for (ex, ey), (tx, ty) in (((xa, ya), t0), ((xb, ya), t1 if xb - xa >= yb - ya else t0), ((xb, yb), t1), ((xa, yb), t0 if xb - xa >= yb - ya else t1)):
        tube(f'hip{x0:.0f}{y0:.0f}{ex:.0f}{ey:.0f}', RIDGE, pts((ex, ey, z + 0.05), (tx, ty, zt + 0.05)), r * S)


def quoins(k, x0, y0, x1, y1, z0, z1, out=0.14, course=0.8):
    """Corner quoins up a block: long and short stones by turns, standing out from both faces."""
    n = int((z1 - z0) / course)
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
        for i in range(n):
            za, zb = z0 + i * course, z0 + i * course + course - 0.14
            la, lb = (1.3, 0.7) if i % 2 else (0.7, 1.3)
            k.box('trim', cx - sx * out, cy - sy * out, cx + sx * la, cy + sy * 0.3, za, zb)
            k.box('trim', cx - sx * out, cy - sy * out, cx + sx * 0.3, cy + sy * lb, za, zb)


# ------------------------------------------------------------------ materials
RENDER = cavity(material('vzRender', '#efebe2', 0.9, vary='#e0dacd', vary_scale=4, bump=0.3, bump_scale=1.0 / (0.12 * S)), 0.02, 0.5)
RUBBLE = rubble('vzRubble', '#8f8778', '#5f584b', 1.4, 0.8, S, vary='#7d7667')
TRIM = cavity(material('vzTrim', '#d2ccbf', 0.7, vary='#c5bfb1', vary_scale=24, bump=0.1, bump_scale=260), 0.015, 0.5)
TILE = cavity(banded(material('vzTile', '#8e4c35', 0.72, vary='#7f4430', vary_scale=14, bump=0.3, bump_scale=300), 'Z', 0.314 / (0.4 * S), strength=0.4), 0.02, 0.5)
KEEP_TILE = cavity(banded(material('vzKeepTile', '#6f4434', 0.72, vary='#62392b', vary_scale=14, bump=0.3, bump_scale=300), 'Z', 0.314 / (0.45 * S), strength=0.4), 0.02, 0.5)
RIDGE = material('vzRidge', '#5f3a2c', 0.7)
ROLES = {'render': RENDER, 'rubble': RUBBLE, 'trim': TRIM, 'tile': TILE, 'keepTile': KEEP_TILE, 'ridge': RIDGE,
         'shutRed': material('vzShutRed', '#b8352c', 0.55), 'shutWhite': material('vzShutWhite', '#f3eee4', 0.5),
         'shutG': material('vzShutG', '#4f6b4a', 0.6), 'shutGL': material('vzShutGL', '#62805b', 0.6),
         'vine2': material('vzVine2', '#4c7a2e', 0.85, vary='#5a8636', vary_scale=30, bump=0.5, bump_scale=300),
         'frame': material('vzFrame', '#f6f2ea', 0.5), 'glass': material('vzGlass', '#3a434b', 0.3), 'door': material('vzDoor', '#5a4636', 0.7),
         'dark': material('vzDark', '#2b2724', 0.9), 'copper': material('vzCopper', '#5e9a83', 0.5, vary='#558d77', vary_scale=20),
         'court': material('vzCourt', '#bdb5a6', 0.85, vary='#b1a999', vary_scale=40, bump=0.2, bump_scale=400),
         'vine': material('vzVine', '#5d8a34', 0.85, vary='#6e9a3e', vary_scale=30, bump=0.5, bump_scale=300),
         'stake': material('vzStake', '#6b5a47', 0.8)}
for k, c in enumerate(('#f2eee5', '#ecdcc0', '#e3e6e0', '#efd7c7')):
    ROLES[f'wall{k}'] = material(f'vzHouse{k}', c, 0.85, vary=c, vary_scale=16, bump=0.06, bump_scale=220)

# ------------------------------------------------------------------ the castle, built about its floor, then set up on the crag
X0, Y0, X1, Y1 = CASTLE
FL = zrange(X0, Y0, X1, Y1)[1] + 0.3                                 # the courtyard's floor (metres)
CB = set(bpy.data.objects)
KC = Kit(PL)


def low(x0, y0, x1, y1):
    """How far below the floor the ground under a footprint falls (metres, negative)."""
    return zrange(x0, y0, x1, y1)[0] - FL


def wing(x0, y0, x1, y1, h, rise, roof='tile'):
    """A wing: walls of rough stone from the ground to the cordon, white render above, the eaves and a hipped roof."""
    KC.box('rubble', x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, low(x0, y0, x1, y1) - 0.6, 2.0)
    KC.box('render', x0, y0, x1, y1, 2.0, h)
    KC.band('trim', ring(x0, y0, x1, y1), 1.8, 2.25, 0.35)
    KC.band('trim', ring(x0, y0, x1, y1), h - 0.45, h, 0.3)
    KC.hip(roof, x0, y0, x1, y1, h - 0.05, rise, over=0.6)
    hip_rolls(KC, x0, y0, x1, y1, h - 0.05, rise)


def shuttered(x, y, z, nx, ny, w=1.1, h=1.7, d0=-0.05):
    """A window in its frame with its red-and-white striped shutters folded back either side."""
    window_set(KC, x, y, z, nx, ny, w, h, d0=d0)


K_GOLD = M['gold']


def round_tower(name, x, y, r, h, cap_rise, cap_over, segs=48):
    """A round bastion or tower: rough stone from the ground to the cordon, white render above, its tiled cap."""
    lo = low(x - r, y - r, x + r, y + r)
    lathe(f'{name}Base', RUBBLE, [((r + 0.4) * S, (lo - 0.6) * S), ((r + 0.4) * S, 2.5 * S)], PL.p(x, y, 0.0), segs=segs)
    lathe(f'{name}', RENDER, [(r * S, 2.5 * S), (r * S, h * S)], PL.p(x, y, 0.0), segs=segs)
    for z0, z1, o in ((2.3, 2.85, 0.6), (h - 0.4, h, 0.3)):
        annulus(f'{name}Band{z0:.0f}', TRIM, (r + o) * S, (r - 0.3) * S, G + z0 * S, G + z1 * S, segs=segs, center=PL.xy(x, y))
    ro = r + cap_over
    lathe(f'{name}Cap', TILE, [(a * S, b * S) for a, b in ((r - 0.2, -0.25), (ro, -0.25), (ro, 0.05), (ro - 0.15, 0.25), (0.78 * ro, 0.3 * cap_rise),
                                                          (0.42 * ro, 0.72 * cap_rise), (0.18, cap_rise), (0.0, cap_rise + 0.05))],
          PL.p(x, y, h - 0.1), segs=segs)
    annulus(f'{name}Eaves', TRIM, (ro + 0.05) * S, (r - 0.1) * S, G + (h - 0.5) * S, G + (h - 0.3) * S, segs=segs, center=PL.xy(x, y))
    lathe(f'{name}Finial', K_GOLD, [(a * S, b * S) for a, b in ((0.22, 0.0), (0.3, 0.2), (0.22, 0.42), (0.06, 0.5), (0.05, 1.6), (0.0, 1.7))],
          PL.p(x, y, h - 0.15 + cap_rise), segs=12, smooth=True)


wing(-9.0, -5.0, 15.0, 2.0, 13.0, 5.0)                               # the residential wing towards the town
wing(11.0, 2.0, 17.0, 18.0, 12.0, 4.5)                               # the east wing with the chapel
wing(-8.0, 14.0, 11.0, 19.0, 11.0, 4.0)                              # the north wing
wing(-14.0, 3.0, -8.0, 19.0, 10.0, 4.0)                              # the west wing
wing(-7.0, 3.0, 4.0, 14.0, 25.0, 8.5, roof='keepTile')               # the keep
KC.cornice('trim', ring(-7.0, 3.0, 4.0, 14.0), 25.0, out=0.75, h=1.1)
quoins(KC, -7.0, 3.0, 4.0, 14.0, 2.4, 23.6)
lathe('keepFinial', M['gold'], [(a * S, b * S) for a, b in ((0.3, 0.0), (0.38, 0.25), (0.28, 0.5), (0.07, 0.6), (0.06, 2.0), (0.0, 2.1))],
      PL.p(-1.5, 8.5, 25.0 - 0.05 + 8.5 + 0.1), segs=12, smooth=True)
KC.box('court', 4.0, 2.0, 11.0, 14.0, low(4.0, 2.0, 11.0, 14.0) - 0.3, 0.15)
for z in (5.0, 9.0):                                                 # the residential wing's windows and the gate
    for x in (-4.5, -1.5, 1.5, 4.5, 9.0, 12.0) + ((6.75,) if z > 6.0 else ()):
        shuttered(x, -5.0, z, 0.0, -1.0)
KC.portal(6.75, -5.0, 0.0, 2.6, 3.6, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='rubble', door='door', step=0.45)
for z in (5.0, 8.8):                                                 # the east wing's windows to the valley
    for y in (4.5, 8.0, 11.5):
        shuttered(17.0, y, z, 1.0, 0.0)
for z in (15.5, 19.0, 22.5):                                         # the keep's small windows
    for x in (-3.0, 0.5):
        window_set(KC, x, 3.0, z, 0.0, -1.0, 0.8, 1.4, leaves=None)
    for y in (6.5, 10.5):
        window_set(KC, 4.0, y, z, 1.0, 0.0, 0.8, 1.4, leaves=None)
round_tower('rondell', -13.0, -4.0, 7.0, 11.0, 5.0, 0.7, segs=56)    # the great round bastion at the front corner
for k in range(7):                                                   # its gun ports, and windows above
    a = math.radians(150 + k * 25)
    c, s_ = math.cos(a), math.sin(a)
    loophole(KC, -13.0 + 7.0 * c, -4.0 + 7.0 * s_, 3.9, c, s_)
    if k % 2:
        shuttered(-13.0 + 7.0 * c, -4.0 + 7.0 * s_, 7.3, c, s_, w=1.0, h=1.5, d0=-0.3)
round_tower('backBastion', 18.0, 18.0, 5.5, 12.0, 4.2, 0.6)          # the round bastion at the back corner
round_tower('cornerTower', 16.5, -5.5, 3.2, 17.0, 7.0, 0.5, segs=36)  # the slim round tower at the other front corner
for z in (8.5, 13.0):
    for a in (math.radians(250), math.radians(310)):
        shuttered(16.5 + 3.2 * math.cos(a), -5.5 + 3.2 * math.sin(a), z, math.cos(a), math.sin(a), w=0.9, h=1.4, d0=-0.35)
for k in range(5):                                                   # the slim tower's loopholes low down
    a = math.radians(200 + k * 35)
    loophole(KC, 16.5 + 3.2 * math.cos(a), -5.5 + 3.2 * math.sin(a), 4.0, math.cos(a), math.sin(a), w=0.4, h=0.9, d0=-0.4)
KC.box('render', 12.9, 7.4, 15.1, 9.6, 12.0, 19.5)                   # the chapel's turret on the east wing's ridge, its onion and cross
KC.band('trim', ring(12.9, 7.4, 15.1, 9.6), 19.1, 19.5, 0.2)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    loophole(KC, 14.0 + 1.1 * nx, 8.5 + 1.1 * ny, 16.4, nx, ny, w=0.7, h=1.8, d0=-0.1, d=0.35)
quoins(KC, 12.9, 7.4, 15.1, 9.6, 13.2, 18.8, out=0.1, course=0.7)
lathe('chapelOnion', ROLES['copper'], [(a * S, b * S) for a, b in ((1.25, 0.0), (1.45, 0.5), (1.3, 1.1), (0.75, 1.75), (0.32, 2.15), (0.3, 2.3))],
      PL.p(14.0, 8.5, 19.5), segs=32, smooth=True)
annulus('chapelLanternFloor', TRIM, 0.62 * S, 0.0, G + (21.8 - 0.0) * S, G + 21.95 * S, segs=24, center=PL.xy(14.0, 8.5))
cylinder('chapelLanternCore', ROLES['dark'], 0.34 * S, 1.1 * S, PL.p(14.0, 8.5, 21.95), segs=16)
for k in range(8):                                                   # the lantern's posts round its dark core
    a = 2 * math.pi * k / 8
    cylinder(f'chapelLanternPost{k}', RENDER, 0.08 * S, 1.1 * S, PL.p(14.0 + 0.52 * math.cos(a), 8.5 + 0.52 * math.sin(a), 21.95), segs=8)
annulus('chapelLanternTop', TRIM, 0.66 * S, 0.0, G + 23.05 * S, G + 23.2 * S, segs=24, center=PL.xy(14.0, 8.5))
lathe('chapelOnion2', ROLES['copper'], [(a * S, b * S) for a, b in ((0.55, 0.0), (0.62, 0.25), (0.42, 0.6), (0.12, 0.9), (0.06, 1.05), (0.0, 1.1))],
      PL.p(14.0, 8.5, 23.2), segs=24, smooth=True)
lathe('chapelBall', K_GOLD, [(a * S, b * S) for a, b in ((0.0, 0.0), (0.16, 0.06), (0.2, 0.2), (0.16, 0.34), (0.0, 0.4))], PL.p(14.0, 8.5, 24.25), segs=16, smooth=True)
box_m('chapelCross', K_GOLD, Matrix.Translation(PL.p(14.0, 8.5, 25.25)), (0.1 * S, 0.1 * S, 1.4 * S))
box_m('chapelCrossArm', K_GOLD, Matrix.Translation(PL.p(14.0, 8.5, 25.5)), (0.7 * S, 0.1 * S, 0.1 * S))
SPOTS_IN = [(6.0, 5.0, 0.15), (9.0, 11.0, 0.15), (7.5, 8.0, 0.15)]
KC.people(SPOTS_IN, PL.people_scale(1.5), seed=1712)
KC.build(ROLES, name='castle')
lift(CB, FL)
keep_rect(X0, Y0, X1, Y1)
for x, y, r in ((-13.0, -4.0, 8.0), (18.0, 18.0, 6.5), (16.5, -5.5, 4.2)):
    keep(x, y, r)


# ------------------------------------------------------------------ the Herawingert on the slope below the castle: vine rows on stone terrace walls
VR = random.Random(1712)


def vine_row(xs, y):
    """One run of a row: its dry-stone terrace wall along the contour, the vines standing in a line above it, each
    on its own stock, with taller posts every few vines."""
    for xa, xb in zip(xs, xs[1:]):
        za, zb = gz((xa + xb) / 2, y - 0.85), gz((xa + xb) / 2, y - 0.3)
        K.box('rubble', xa, y - 0.85, xb + 0.02, y - 0.45, za - 0.4, zb + 0.3)
    for i, x in enumerate(xs):
        z = gz(x, y)
        if i % 4 == 0:
            K.box('stake', x - 0.06, y - 0.06, x + 0.06, y + 0.06, z - 0.2, z + 1.75)
        if VR.random() < 0.12:
            continue
        x1 = x + VR.uniform(-0.1, 0.1) + 0.45
        K.box('stake', x1 - 0.035, y - 0.035, x1 + 0.035, y + 0.035, z - 0.2, z + 0.8)
        role = VR.choice(('vine', 'vine2'))
        K.blob(role, x1, y + VR.uniform(-0.08, 0.08), z + 1.05 + VR.uniform(-0.08, 0.1), VR.uniform(0.3, 0.4), 0.85)
        K.blob(role, x1 + VR.uniform(-0.25, 0.25), y + VR.uniform(-0.12, 0.12), z + 1.35, VR.uniform(0.2, 0.3), 0.8)


for y in VROWS:
    run = []
    for i in range(int((VX1 - VX0) / 0.9) + 2):
        x = min(VX1, VX0 + 0.9 * i)
        if math.hypot(x, y) < 38.0 and UPPER.clear(x * S, y * S, 0.8 * S):
            run.append(x)
            continue
        if len(run) > 3:
            vine_row(run, y)
        run = []
    if len(run) > 3:
        vine_row(run, y)
keep_rect(VX0 - 0.5, VY0 - 0.9, VX1 + 0.5, VROWS[-1] + 0.9)


# ------------------------------------------------------------------ shrubs and grass tufts in the crag's cracks and on its ledges
CRAG_BLOBS, CRAG_V, CRAG_F = [[], []], [], []


def crag_scrub(rock, n, seed):
    """Shrubs and grass tufts rooted in the crag's cracks, in patches along its face: little lumpy crowns hugging the
    rock, and scenery's tussocks."""
    rng = random.Random(seed)
    placed, tries = 0, 0
    while placed < n and tries < n * 60:
        tries += 1
        k = rng.randrange(len(rock.P))
        x, y, nx, ny = rock.F[k][:4]
        if rock.T[k] < 0.01 or scenery._nz(k * rock.ds / 0.06, 0.3, seed) < -0.1:
            continue
        t = rng.uniform(0.1, 0.95)
        bk, wf = rock.bk[k], rock.wf[k]
        zin = land.z_upto(rock, x + nx * (bk - wf), y + ny * (bk - wf))
        z = zin + (land.z_upto(rock, x + nx * bk, y + ny * bk) + rock.T[k] - zin) * t
        r = rng.uniform(0.012, 0.024)
        d = bk - wf * (1.0 - t) ** 1.3 - 0.5 * r - 0.6 * rock.R
        cx, cy = x + nx * d, y + ny * d
        if math.hypot(cx, cy) > PLINTH_R - 0.066:
            continue
        if rng.random() < 0.6:
            tone, a0 = rng.randrange(2), rng.uniform(0.0, 2 * math.pi)
            CRAG_BLOBS[tone].append(((cx, cy, G + z), r, 0.8))
            for da in (0.0, 2.4):
                CRAG_BLOBS[tone].append(((cx + 0.7 * r * math.cos(a0 + da), cy + 0.7 * r * math.sin(a0 + da), G + z - 0.3 * r), 0.65 * r, 0.75))
        else:
            for du, dv in ((-0.5, 0.2), (0.4, -0.3), (0.1, 0.5)):
                scenery._tussock(CRAG_V, CRAG_F, cx + du * r, cy + dv * r, z - 0.005, rng.uniform(0.022, 0.032), rng)
        placed += 1


crag_scrub(LOWER, 80, 51)
crag_scrub(UPPER, 60, 53)
for n, c in enumerate(('#4f7a37', '#5f8a3f')):
    blob_cloud(f'cragShrubs{n}', material(f'vzCragShrub{n}', c, 0.85, bump=0.35, bump_scale=120), CRAG_BLOBS[n], subdivisions=2)
scenery._mesh('cragTufts', CRAG_V, CRAG_F, [material('vzCragTuft', '#86a050', 0.9)], smooth=True)


# ------------------------------------------------------------------ the town's houses below the road, their fronts to the camera
def town_house(n, x0, y0, x1, y1, h):
    """A house of the town: rough stone footing, render walls, a plinth, its windows set in their surrounds with green
    louvred shutters standing open, the door in its surround under a little hood, the eaves and a gabled roof with its
    tile courses and barge boards, and a chimney."""
    lo, hi = zrange(x0, y0, x1, y1)
    before = set(bpy.data.objects)
    KT = Kit(PL)
    out = ring(x0, y0, x1, y1)
    KT.box('rubble', x0 - 0.15, y0 - 0.15, x1 + 0.15, y1 + 0.15, lo - hi - 0.6, 0.0)
    KT.box(f'wall{n % 4}', x0, y0, x1, y1, -0.2, h)
    KT.band('trim', out, -0.2, 0.7, 0.14)
    KT.band('trim', out, h - 0.4, h, 0.35)
    cols = max(2, int((x1 - x0) / 2.2))
    floors = max(1, int((h - 1.0) / 3.0))
    for f in range(floors):
        for k in range(cols):
            px = x0 + (x1 - x0) * (k + 0.5) / cols
            if f == 0 and k == cols // 2:
                KT.relief('trim', px, y0, 0.0, -1.0, -0.05, 0.3, [(u, v) for u, v in Kit.arch_band(1.6, 2.6, 1.1, 2.3, 'rect')])
                KT.relief('door', px, y0, 0.0, -1.0, -0.05, 0.05, [(-0.55, 0.0), (0.55, 0.0), (0.55, 2.3), (-0.55, 2.3)])
                KT.relief('trim', px, y0, 0.0, -1.0, -0.05, 0.75, [(-1.0, 2.6), (1.0, 2.6), (1.0, 2.8), (-1.0, 2.8)])
                continue
            window_set(KT, px, y0, 1.0 + f * 3.0, 0.0, -1.0, 0.85, 1.35, leaves=('shutG', 'shutGL'))
    for f in range(floors):                                          # a window on the west end too
        window_set(KT, x0, (y0 + y1) / 2, 1.0 + f * 3.0, -1.0, 0.0, 0.85, 1.35, leaves=('shutG', 'shutGL'))
    rise = (y1 - y0) * 0.42
    KT.prism_x('tile', x0 - 0.6, x1 + 0.6, [(y0 - 0.7, h - 0.1), (y1 + 0.7, h - 0.1), ((y0 + y1) / 2, h + rise)])
    for xa in (x0 - 0.62, x1 + 0.45):                                # the barge boards
        KT.prism_x('trim', xa, xa + 0.17, [(y0 - 0.75, h - 0.2), (y0 - 0.55, h - 0.25), ((y0 + y1) / 2, h + rise - 0.12),
                                          (y1 + 0.55, h - 0.25), (y1 + 0.75, h - 0.2), ((y0 + y1) / 2, h + rise + 0.12)])
    KT.prism_x('trim', x0 - 0.6, x1 + 0.6, [(y0 - 0.75, h - 0.3), (y0 - 0.55, h - 0.3), (y0 - 0.55, h - 0.05), (y0 - 0.75, h - 0.1)])   # the gutter
    tube(f'house{n}Ridge', RIDGE, [tuple(PL.p(x0 - 0.6, (y0 + y1) / 2, h + rise + 0.03)), tuple(PL.p(x1 + 0.6, (y0 + y1) / 2, h + rise + 0.03))], 0.13 * S)
    KT.chimney(x0 + 1.3, (y0 + y1) / 2 + 0.9, h + 0.4, rise + 1.2, w=0.7, role='rubble', cap='trim')
    KT.build(ROLES, name=f'house{n}')
    lift(before, hi + 0.1)
    keep_rect(x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0)


for n, (x0, y0, x1, y1, h) in enumerate(((1.0, -31.0, 7.5, -25.0, 8.5), (9.0, -32.0, 15.5, -25.0, 9.5), (17.5, -30.5, 23.0, -25.0, 8.0),
                                        (24.5, -27.5, 28.5, -23.5, 7.0))):
    town_house(n, x0, y0, x1, y1, h)


# ------------------------------------------------------------------ the forest on the mountainside, scrub on the crag's ledge, trees in the valley, grass
def line_y(pts, x):
    """The y of a polyline (metres) at x, held flat past its ends."""
    if x <= pts[0][0]:
        return pts[0][1]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if x <= xb:
            return ya + (yb - ya) * (x - xa) / (xb - xa)
    return pts[-1][1]


def forest(x, y):
    X, Y = x / S, y / S
    left = (-22.0 - X) / 4.0 if Y > -11.0 else -1.0
    right = (X - 20.0) / 4.0 if Y > -19.0 else -1.0
    return max((Y - 23.0) / 5.0, left, right)


def ledge(x, y):
    X, Y = x / S, y / S
    if not -6.0 < X < 22.0:
        return -1.0
    return min(Y - line_y(CL_A, X) - 1.6, line_y(CL_B, X) - Y - 1.2) / 2.0


def avoid(x, y, r):
    return not land.clear(x, y, r)


PINES = ((-31.0, -2.0, 4.5), (-27.0, 9.0, 4.0), (-20.0, 24.0, 4.5), (-4.0, 30.0, 5.0), (12.0, 29.0, 4.0), (26.0, 18.0, 4.5),
         (31.0, 3.0, 4.0), (29.0, -11.0, 3.5))
for k, (x, y, r) in enumerate(PINES):                                 # the pines in their groups
    wood(land, lambda px, py, x=x, y=y, r=r: min(1.0 - math.hypot(px / S - x, py / S - y) / r, forest(px, py) + 0.6), kind='conifer', size=0.05,
         density=2.6, cap=16, seed=60 + k, edge=0.1, gaps=0.0, avoid=avoid)
wood(land, forest, kind='broadleaf', size=0.06, density=1.8, cap=150, seed=31, edge=0.3, gaps=0.25, avoid=avoid)
wood(land, ledge, kind='broadleaf', size=0.032, density=2.4, cap=60, seed=37, edge=0.2, gaps=0.35, colours=('#55803a', '#4a7333', '#62893f'), avoid=avoid)
for k, (x, y, r, cap) in enumerate(((-1.5, -35.0, 3.0, 8), (33.0, -13.0, 4.0, 8), (-33.0, -8.0, 4.0, 8), (-16.0, -29.0, 5.0, 12))):
    wood(land, (x * S, y * S, r * S), kind='broadleaf', size=0.06, density=2.0, cap=cap, seed=41 + k, edge=0.05, gaps=0.0, avoid=avoid)
grass_drifts(land, ledge, size=0.026, density=1.6, cap=200, seed=45, avoid=avoid)
grass_drifts(land, None, size=0.028, density=1.2, cap=560, seed=47, avoid=avoid)

# ------------------------------------------------------------------ people on the road, by the houses and in the vineyard
SPOTS = [(-12.0, ROAD_Y + 0.6), (-4.0, ROAD_Y - 0.8), (12.0, ROAD_Y + 0.5), (20.0, ROAD_Y - 0.6), (4.2, -32.4), (12.0, -33.2), (-18.0, -17.45)]
K.people([(x, y, gz(x, y)) for x, y in SPOTS], PL.people_scale(1.5), seed=1713)
K.build(ROLES)

R_TURN = Matrix.Rotation(math.radians(-22.0), 4, 'Z')   # the town front and the east side to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('vaduz-castle')

# Provins in the high-quality look (hq.py, parts.py, scenery.py): the upper town's Tour César, the 12th-century
# keep of the counts of Champagne. On its grassy motte, girdled by the "pâté aux Anglais" (the massive round
# jacket of masonry the English built about its foot, a terrace with a crenellated parapet), the keep rises
# square, then octagonal, four round turrets engaged at its corners; a band of corbels at the top, then the
# tall octagonal roof of brown tiles with its bell-cast flare, the turrets under cones of their own. Round the
# motte's foot a cobbled lane, the square before the stair up, and the half-timbered and stone houses of the
# upper town facing the tower under steep tiled roofs; trees in clumps between. Visitors on the square and
# the terrace.
# Run: blender -b --factory-startup -P provins.py -- provins-1024.png 1024 provins.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN, REACH
from mathutils import noise as mnoise

setup(base=False)
S = 0.028
PV = Plan(S)
TX, TY = 0.0, 4.0                 # the keep's centre, metres
MOTTE_TOP, MOTTE_FOOT, MOTTE_H = 19.0, 27.0, 5.0
LANE0, LANE1 = 27.0, 31.5
SQ_A0, SQ_A1 = math.radians(-125.0), math.radians(-55.0)       # the square before the stair, by angle from the keep


GAPS = [math.radians(72.0), math.radians(168.0)]                 # where lanes leave the ring, between the houses


def ang_in(a, a0, a1):
    return a0 < a < a1


def on_lane_out(d, a, m=0.0):
    return d > LANE1 - 1.0 and any(abs((a - g + math.pi) % (2 * math.pi) - math.pi) * d < 3.2 + m for g in GAPS)


def in_square(d, a):
    return ang_in(a, SQ_A0, SQ_A1) and LANE0 - 2.0 < d < 46.0


def polar(x, y):
    """A tile point as (metres from the keep, angle)."""
    u, v = x / S - TX, y / S - TY
    return math.hypot(u, v), math.atan2(v, u)


def base(x, y):
    d, a = polar(x, y)
    rise = MOTTE_H * (1.0 - sst(MOTTE_TOP, MOTTE_FOOT, d))
    return rise * S + 0.005 * mnoise.noise(Vector((x * 1.6, y * 1.6, 3.7)))


class Site:
    """The lane's cobbles round the motte's foot and the square's paving."""
    order = 0

    def __init__(self, land):
        self.cobble = land.mat(ashlar('pvCobble', '#a39b8c', '#8b8477', '#aea697', 0.35, 0.25, S))
        self.pave = land.mat(ashlar('pvPaving', '#b7ae9c', '#9c9484', '#c0b8a6', 1.2, 0.8, S))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        d, a = polar(x, y)
        if in_square(d, a):
            return self.pave
        if LANE0 < d < LANE1 + 0.8 * mnoise.noise(Vector((x * 12.0, y * 12.0, 1.0))) or on_lane_out(d, a):
            return self.cobble
        return None

    def clear(self, x, y, r):
        d, a = polar(x, y)
        m = r / S + 1.0
        if in_square(d, a) or LANE0 - m < d < LANE1 + m or on_lane_out(d, a, m):
            return False
        return d > 18.0 + m

    def dress(self):
        pass


land = Land(base=base, grass=('#6f9443', '#86a552'), earth='#7d6a4f')
land.add(Site(land))
land.build(rings=330, segs=1050)

# ------------------------------------------------------------------ materials
ASHLAR = ashlar('pvAshlar', '#c8bda5', '#a99e88', '#d2c8b1', 0.9, 0.45, S)
STONE = cavity(material('pvStone', '#c2b79f', 0.88, vary='#b0a58d', vary_scale=1.0 / (1.2 * S), bump=0.35, bump_scale=1.0 / (0.12 * S)), 0.02, 0.5)
TILE = material('pvTile', '#8a4f38', 0.75, vary='#7a4532', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.2 * S))
TILE2 = material('pvTile2', '#7d5240', 0.75, vary='#6f4737', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.2 * S))
RENDER = material('pvRender', '#e5dbc3', 0.9, vary='#d9ceb4', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.3 * S))
TIMBER = material('pvTimber', '#5a3b27', 0.8)
SHADE = material('pvShade', '#2b2622', 0.95)
SLATE = material('pvSlate', '#4f5257', 0.6)
MATS = {'ashlar': ASHLAR, 'stone': STONE, 'tile': TILE, 'tile2': TILE2, 'render': RENDER, 'timber': TIMBER, 'shade': SHADE,
        'dark': SHADE, 'slate': SLATE, 'glass': SHADE, 'trim': STONE}
G0 = MOTTE_H                       # the motte's top, metres above the town


def lathe_m(name, mat, prof, cx, cy, z0=0.0, segs=8, rot=22.5, smooth=False):
    """A solid of revolution from (radius, height) pairs in metres about (cx, cy), an octagon's flats square
    to the axes when segs is 8."""
    m = (Matrix.Translation(PV.p(cx, cy, 0.0)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation(-PV.p(cx, cy, 0.0)))
    lathe(name, mat, [(r * S, (z + z0) * S) for r, z in prof], PV.p(cx, cy, 0.0), segs=segs, matrix=m, smooth=smooth)


def spire(name, cx, cy, z0, z1, R0, flare, course, rot=22.5, lip=0.13):
    """An eight-sided tiled spire: faceted, its tiles laid in courses, each course's foot standing a lip proud of
    the one above so every course throws a line of shadow; a bell-cast flare at its foot."""
    def rad(z):
        t = (z - z0) / (z1 - z0)
        return R0 * (1.0 - t) * (1.0 + flare * (1.0 - t) ** 8) / (1.0 + flare)
    n = max(4, int(round((z1 - z0) / course)))
    prof = []
    for j in range(n):
        za, zb = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
        prof += [(rad(za) + lip * (1.0 - j / n), za), (rad(zb) + 0.02, zb)]
    prof.append((0.0, z1))
    lathe_m(name, TILE, prof, cx, cy, segs=8, rot=rot)


# ------------------------------------------------------------------ the keep and its jacket
K = Kit(PV)
lathe_m('pvJacket', ASHLAR, [(17.2, G0 - 3.0), (17.2, G0 + 5.6), (16.6, G0 + 6.2), (0.0, G0 + 6.2)], TX, TY, segs=20, rot=9.0)
for i in range(40):                                                  # the jacket's crenellated parapet
    a = 2 * math.pi * i / 40
    cx, cy = TX + 16.4 * math.cos(a), TY + 16.4 * math.sin(a)
    K.turned_box('stone', cx, cy, 2.55, 0.7, G0 + 6.0, G0 + 7.0, a + math.pi / 2)
    if i % 2 == 0:
        K.turned_box('stone', cx, cy, 1.25, 0.7, G0 + 7.0, G0 + 7.9, a + math.pi / 2)
for k in range(9):                                                   # the stair up the motte to the jacket's gate
    y = TY - 27.5 + 1.2 * k
    K.box('stone', TX - 2.2, y, TX + 2.2, y + 1.2, -0.5, 0.15 + MOTTE_H * k / 8.5)
K.opening('shade', TX, TY - 17.2, G0 - 0.2, 2.6, 3.6, 0.0, -1.0, 'round', 0.6)

K.box('ashlar', TX - 7.5, TY - 7.5, TX + 7.5, TY + 7.5, G0 + 4.0, G0 + 13.0)        # the square foot
lathe_m('pvOctagon', ASHLAR, [(7.6, G0 + 12.5), (7.6, G0 + 25.0), (0.0, G0 + 25.0)], TX, TY)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):                                           # the turrets, corbelled out at the corners
        cx, cy = TX + 6.3 * sx, TY + 6.3 * sy
        lathe_m(f'pvTurret{int(sx)}{int(sy)}', ASHLAR, [(1.4, G0 + 10.5), (2.4, G0 + 13.0), (2.4, G0 + 25.4), (2.7, G0 + 25.8),
                                                        (2.7, G0 + 26.6), (0.0, G0 + 26.6)], cx, cy, segs=20, rot=0.0)
        spire(f'pvTurretRoof{int(sx)}{int(sy)}', cx, cy, G0 + 26.4, G0 + 33.8, 3.1, 0.35, 0.42)
        lathe_m(f'pvTurretTip{int(sx)}{int(sy)}', SLATE, [(0.12, G0 + 33.4), (0.12, G0 + 34.8), (0.0, G0 + 34.9)], cx, cy, segs=8)
        a = math.atan2(sy, sx)
        for z in (G0 + 15.0, G0 + 20.0):
            K.opening('shade', cx + 2.4 * math.cos(a), cy + 2.4 * math.sin(a), z, 0.35, 1.6, math.cos(a), math.sin(a), 'rect', 0.4)
AP = math.cos(math.radians(22.5))
for f in range(8):                                                   # windows and arrow slits on the octagon's faces
    a = math.radians(45 * f)
    if f % 2:
        continue
    nx, ny = math.cos(a), math.sin(a)
    x, y = TX + 7.6 * AP * nx, TY + 7.6 * AP * ny
    K.opening('shade', x, y, G0 + 18.0, 1.4, 2.8, nx, ny, 'round', 0.5)
    K.opening('shade', x, y, G0 + 13.6, 0.4, 2.0, nx, ny, 'rect', 0.4)
    K.opening('shade', x, y, G0 + 22.2, 0.4, 1.6, nx, ny, 'rect', 0.4)
for side in range(4):                                                # slits on the square foot above the jacket
    a = math.radians(90 * side - 90)
    nx, ny = round(math.cos(a)), round(math.sin(a))
    for o in (-3.0, 3.0):
        K.opening('shade', TX + 7.5 * nx - o * ny, TY + 7.5 * ny + o * nx, G0 + 8.0, 0.4, 2.2, nx, ny, 'rect', 0.4)
lathe_m('pvCorbels', STONE, [(7.6, G0 + 24.6), (8.4, G0 + 25.4), (8.4, G0 + 26.4), (0.0, G0 + 26.4)], TX, TY)
for f in range(16):                                                  # the corbels' shadowed slots
    a = math.radians(22.5 * f + 11.25)
    nx, ny = math.cos(a), math.sin(a)
    K.opening('shade', TX + 8.1 * nx, TY + 8.1 * ny, G0 + 25.5, 0.8, 0.7, nx, ny, 'rect', 0.35)
spire('pvRoof', TX, TY, G0 + 26.2, G0 + 39.6, 9.9, 0.3, 0.5)
lathe_m('pvLantern', SLATE, [(0.9, G0 + 38.6), (0.9, G0 + 40.4), (0.15, G0 + 42.4), (0.0, G0 + 42.5)], TX, TY)
K.build(MATS, 'pvKeep')


# ------------------------------------------------------------------ the upper town's houses round the lane
def house(w, d, h, pitch, kind, gable, seed):
    """A house about its own origin, its front to -y: rendered and timbered, or stone; a steep tiled roof,
    its ridge along the front, or (gable) running back from the lane so a gable faces it; a door and
    windows on the front and the back."""
    K = Kit(Plan(S))
    wall = 'render' if kind == 'timber' else 'stone'
    roof = 'tile' if seed % 3 else 'tile2'
    K.box(wall, -w / 2, -d / 2, w / 2, d / 2, -2.5, h)
    if gable:
        rise = w / 2 * math.tan(math.radians(pitch))
        K.prism_y(wall, -d / 2, d / 2, [(-w / 2, h - 0.1), (w / 2, h - 0.1), (0.0, h + rise - 0.1)])
        K.prism_y(roof, -d / 2 - 0.5, d / 2 + 0.5, [(-w / 2 - 0.5, h - 0.75), (0.0, h + rise - 0.05), (w / 2 + 0.5, h - 0.75),
                                                     (w / 2 + 0.5, h - 0.4), (0.0, h + rise + 0.3), (-w / 2 - 0.5, h - 0.4)])
        K.box('stone', -w * 0.3, d * 0.15, -w * 0.3 + 0.9, d * 0.15 + 0.9, h, h + rise * 0.7 + 1.0)    # the chimney
    else:
        rise = d / 2 * math.tan(math.radians(pitch))
        K.prism_x(roof, -w / 2 - 0.4, w / 2 + 0.4, [(-d / 2 - 0.6, h - 0.35), (d / 2 + 0.6, h - 0.35), (0.0, h + rise)])
        K.box('stone', w * 0.2, -0.6, w * 0.2 + 1.0, 0.6, h, h + rise * 0.8 + 1.0)                  # the chimney
    floors = 2 if h > 6.0 else 1
    cols = max(2, int(w / 2.6))
    for sy in (-1.0, 1.0):                                           # front and back framed, so the side seen shows it
        yf = sy * d / 2
        if kind == 'timber':
            n = max(3, int(w / 1.6))
            for i in range(n + 1):
                x = -w / 2 + 0.15 + (w - 0.3) * i / n
                K.box('timber', x - 0.14, yf, x + 0.14, yf + sy * 0.12, 0.0, h)
            for z in (0.0, h * 0.45, h - 0.3):
                K.box('timber', -w / 2, yf, w / 2, yf + sy * 0.14, z, z + 0.3)
            if gable:                                                # the gable's king post and its two short posts
                K.box('timber', -0.15, yf, 0.15, yf + sy * 0.12, h, h + rise * 0.85)
                for x in (-w / 4, w / 4):
                    K.box('timber', x - 0.14, yf, x + 0.14, yf + sy * 0.12, h, h + rise * 0.42)
        for f in range(floors):
            for c in range(cols):
                x = -w / 2 + w * (c + 0.5) / cols
                if f == 0 and c == cols // 2:
                    K.opening('timber', x, yf, 0.0, 1.3, 2.4, 0.0, sy, 'rect', 0.3)
                else:
                    K.opening('shade', x, yf, 1.0 + 3.2 * f, 0.9, 1.4, 0.0, sy, 'rect', 0.3)
        if gable:
            K.opening('shade', 0.0, yf, h + rise * 0.3, 0.8, 1.2, 0.0, sy, 'rect', 0.3)
    K.build(MATS, f'pvHouse{seed}')


rng = random.Random(28827968)
HOUSES = []
RF = LANE1 + 1.0                                                     # the houses' fronts along the lane
GAP_HALF = 4.2 / RF
a = math.radians(-50.0)
k = 0
while a < math.radians(235.0):
    gable = rng.random() < 0.35
    w = rng.uniform(6.0, 7.6) if gable else rng.uniform(7.0, 10.5)
    d = rng.uniform(9.0, 11.0) if gable else rng.uniform(7.5, 9.0)
    span = (w + 0.6) / RF
    hit = [g for g in GAPS if a < g + GAP_HALF and a + span > g - GAP_HALF]
    if hit:
        a = hit[0] + GAP_HALF
        continue
    back = rng.uniform(2.0, 4.0) if rng.random() < 0.25 else rng.uniform(0.0, 0.8)
    turn = rng.uniform(-0.28, 0.28) if rng.random() < 0.2 else rng.uniform(-0.08, 0.08)
    rr = RF + d / 2 + back
    mid = a + (w / 2 + 0.3) / RF
    x, y = TX + rr * math.cos(mid), TY + rr * math.sin(mid)
    if math.hypot(x, y) * S + math.hypot(w / 2 + 0.6, d / 2 + 0.6) * S > REACH - 0.05:
        a += span
        continue
    before = set(bpy.data.objects)
    h = rng.uniform(6.0, 10.5)
    house(w, d, h, rng.uniform(48.0, 60.0), 'timber' if rng.random() < 0.6 else 'stone', gable, k)
    zg = land.ground(x * S, y * S, 0.6 * max(w, d) * S)
    mw = Matrix.Translation((x * S, y * S, zg)) @ Matrix.Rotation(mid - math.pi / 2 + turn, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world
    land.occupy(x * S, y * S, 0.5 * max(w, d) * S)
    HOUSES.append((x, y, max(w, d) / 2))
    a += span
    k += 1
print('HOUSES', len(HOUSES))


# ------------------------------------------------------------------ trees in clumps on the motte's slopes and behind the houses
def clumps(x, y):
    d, a = polar(x, y)
    if in_square(d, a) or d < MOTTE_FOOT + 1.0:
        return -1.0
    return (mnoise.noise(Vector((x * 1.2, y * 1.2, 2.7))) + 0.1) * 7.0


def avoid(x, y, r):
    return any(math.hypot(x / S - hx, y / S - hy) < hr + r / S + 1.0 for hx, hy, hr in HOUSES)


wood(land, clumps, kind='broadleaf', size=0.07, density=2.4, cap=120, seed=9, colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.1, edge=0.0, avoid=avoid)
grass_drifts(land, None, size=0.026, density=1.4, cap=500, seed=3, colours=('#6a8c3c', '#86a04c', '#5f8236'), avoid=avoid)

KP = Kit(PV)
spots = [(TX - 6.0, TY - 36.0, 0.0), (TX + 4.0, TY - 40.0, 0.0), (TX + 5.0, TY - 38.5, 0.0), (TX - 12.0, TY - 33.0, 0.0),
         (TX + 3.0, TY - 15.0, G0 + 6.2), (TX - 9.0, TY - 12.0, G0 + 6.2)]
spots = [(x, y, z if z else land.z(x * S, y * S) / S) for x, y, z in spots]
KP.people(spots, PV.people_scale(1.5), seed=28827968)
KP.build({'dark': SHADE}, 'pvPeople')

render('provins')

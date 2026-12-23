# Nesvizh Castle in the high-quality look (hq.py, parts.py), laid out in metres: the Radziwiłł palace on
# its island in the moat, its four wings of ochre plaster round the courtyard, white pilasters, string
# courses, cornices and window frames, under red-brown hipped roofs, the taller main wing at the back; a
# round tower at each outer corner under its copper cupola and lantern; the gate tower in the middle of
# the front with the arched gateway, the clock, the octagonal stage and its baroque copper helm, lantern
# and spire; the stone bridge over the moat to it; the island's grassed banks and gravel walks, the water
# round it, the park's trees on the far banks, and people. Turned a little towards the camera.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P nesvizh-castle.py -- nesvizh-castle-1024.png 1024 nesvizh-castle.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(base=False)
rng = random.Random(1583)
PL = Plan(0.028, origin=(0.0, -3.0))
S = PL.S

M['nvOchre'] = cavity(material('nvOchre', '#e0bd72', 0.8, vary='#d5b066', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.55)
M['nvWhite'] = cavity(material('nvWhite', '#f3f0e7', 0.7, vary='#e8e4d8', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.55)
M['nvRoof'] = cavity(banded(material('nvRoof', '#8f4731', 0.7, vary='#7f3e2a', vary_scale=30, bump=0.15, bump_scale=300), 'Z', 0.314 / (0.5 * S), strength=0.9), 0.03, 0.5)
M['nvCopper'] = material('nvCopper', '#42594f', 0.45, vary='#4b6459', vary_scale=20, metallic=0.3)
M['nvGold'] = material('nvGold', '#c9a24a', 0.35, metallic=0.8)
M['nvGlass'] = material('nvGlass', '#3c4651', 0.3)
M['nvShade'] = material('nvShade', '#2e2a26', 0.9)
M['nvStone'] = cavity(material('nvStone', '#b8b1a3', 0.85, vary='#aaa395', vary_scale=20, bump=0.3, bump_scale=200), 0.02, 0.5)
M['nvDoor'] = material('nvDoor', '#5a3b26', 0.7)
M['nvGrass'] = material('nvGrass', '#6b9b42', 0.9, vary='#5e8d3a', vary_scale=10, bump=0.35, bump_scale=300)
M['nvBank'] = material('nvBank', '#5d8c38', 0.9, vary='#689742', vary_scale=8, bump=0.4, bump_scale=300)
M['nvWater'] = material('nvWater', '#46707a', 0.05, vary='#4f7a82', vary_scale=6, coat=0.7, bump=0.03, bump_scale=40)
M['nvCourt'] = cavity(rubble('nvCourt', '#b4ad9f', '#928b7e', 0.9, 0.9, S, vary='#a8a194', joint=0.05), 0.02, 0.6)
M['nvGravel'] = material('nvGravel', '#cbc0a6', 0.95, vary='#bdb298', vary_scale=30, bump=0.4, bump_scale=400)
M['nvSoil'] = material('nvSoil', '#5d4733', 0.95, vary='#6a523c', vary_scale=12, bump=0.4, bump_scale=120)
M['nvSand'] = cavity(banded(material('nvSand', '#bfa375', 0.9, vary='#b39768', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['nvClay'] = banded(material('nvClay', '#9a8060', 0.92, vary='#8c7355', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

Z0 = 1.0                                          # the island's top
ISLAND = (0.0, -1.5, 33.0, 28.5)                  # its middle and half sizes
WATER = -1.6


def island_d(X, Y):
    """How far outside the island a point is (metres; negative on it), its corners rounded."""
    cx, cy, hx, hy = ISLAND
    qx, qy = abs(X - cx) - hx, abs(Y - cy) - hy
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0)


# ------------------------------------------------------------------ the ground: the island, its banks, the moat and the park beyond
def gh(X, Y):
    d = island_d(X, Y)
    if d < -3.0:
        return Z0
    if d < 0.0:
        return Z0 + (WATER - Z0) * (d + 3.0) / 3.0
    if d < 9.0:
        return WATER
    if d < 11.0:
        return WATER * (11.0 - d) / 2.0
    return 0.0


NAMES = ['nvGrass', 'nvBank', 'nvWater', 'nvCourt', 'nvGravel', 'nvSoil', 'nvSand', 'nvClay']
GRASS, BANK, WATER_M, COURT, GRAVEL, SOIL, SAND, CLAY = range(len(NAMES))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    d = island_d(X, Y)
    if 0.1 < d < 8.9:
        return WATER_M
    if -3.0 <= d <= 0.1 or 8.9 <= d < 11.0:
        return BANK
    if d < 0.0:
        if abs(X) < 15.0 and abs(Y) < 9.0:
            return COURT
        if abs(X) < 29.5 and -24.0 < Y < 23.5 or (abs(X) < 7.0 and Y < -24.0):
            return GRAVEL
        return GRASS
    if abs(X) < 4.0 and Y < -38.0:
        return GRAVEL
    return GRASS


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then glacial sands and clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=360, segs=1000, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the palace's four wings
WINGS = {'front': (-26.0, -20.0, 26.0, -9.0, 12.5), 'back': (-26.0, 9.0, 26.0, 20.0, 15.0), 'left': (-26.0, -9.0, -15.0, 9.0, 12.5), 'right': (15.0, -9.0, 26.0, 9.0, 12.5)}
for x0, y0, x1, y1, h in WINGS.values():
    K.box('ochre', x0, y0, x1, y1, Z0 - 0.3, Z0 + h + 0.05)
OUTER, COURT_R = rect(-26.0, -20.0, 26.0, 20.0), rect(-15.0, -9.0, 15.0, 9.0)
for outline, out in ((OUTER, 1.0), (COURT_R, -1.0)):
    K.band('stone', outline, Z0 - 0.3, Z0 + 1.0, 0.2 * out)
    for z in (Z0 + 4.8, Z0 + 8.7):
        K.band('white', outline, z - 0.15, z + 0.15, 0.15 * out)
    K.band('white', outline, Z0 + 11.7, Z0 + 12.2, 0.3 * out)
    K.band('white', outline, Z0 + 12.2, Z0 + 12.55, 0.6 * out)
K.band('white', rect(-26.0, 9.0, 26.0, 20.0), Z0 + 14.2, Z0 + 14.7, 0.3)
K.band('white', rect(-26.0, 9.0, 26.0, 20.0), Z0 + 14.7, Z0 + 15.05, 0.6)
K.hip('roof', -26.0, -20.0, 26.0, -9.0, Z0 + 12.5, 6.0, over=0.7)
K.hip('roof', -26.0, 9.0, 26.0, 20.0, Z0 + 15.0, 7.0, over=0.7)
for x0, x1 in ((-26.0, -15.0), (15.0, 26.0)):
    K.prism_y('roof', -14.5, 14.5, [(x0 - 0.7, Z0 + 12.45), (x1 + 0.7, Z0 + 12.45), ((x0 + x1) / 2, Z0 + 18.5)])


def facade(ax, ay, bx, by, floors, skip=()):
    """Windows in white frames and white pilasters between them along a wall from a to b (the outside to the right)."""
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    n = int(L / 3.6)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        if any(lo < x < hi for lo, hi in skip):
            continue
        K.window(x, y, floors[0], 1.3, 2.1, nx, ny, shape='rect', frame='white', glass='glass', sill=True, hood='cornice', bars=True, depth=0.3)
        for z in floors[1:]:
            K.window(x, y, z, 1.3, 2.1, nx, ny, shape='rect', frame='white', glass='glass', sill=True, bars=True, depth=0.3)
    for k in range(1, n):
        t = k / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        if not any(lo < x < hi for lo, hi in skip):
            K.relief('white', x, y, nx, ny, -0.1, 0.18, [(-0.35, Z0 + 1.0), (0.35, Z0 + 1.0), (0.35, Z0 + 11.7), (-0.35, Z0 + 11.7)])


LOW = (Z0 + 1.6, Z0 + 5.6, Z0 + 9.3)
facade(-21.0, -20.0, 21.0, -20.0, LOW, skip=((-6.5, 6.5),))
facade(-26.0, 15.0, -26.0, -15.0, LOW)
facade(26.0, -15.0, 26.0, 15.0, LOW)
facade(21.0, 20.0, -21.0, 20.0, (Z0 + 1.6, Z0 + 6.0, Z0 + 10.6))
facade(15.0, -9.0, -15.0, -9.0, LOW)
facade(-15.0, 9.0, 15.0, 9.0, (Z0 + 1.6, Z0 + 6.0, Z0 + 10.6))
facade(-15.0, -9.0, -15.0, 9.0, LOW)
facade(15.0, 9.0, 15.0, -9.0, LOW)
for x in (-15.0, -5.0, 5.0, 15.0):                                            # dormers in the roofs
    K.dormer(x, 17.5, Z0 + 16.9, 1.4, 1.8, 0.0, 1.0, wall='white', roof='roof', glass='glass')
for x in (-18.0, -12.0, 12.0, 18.0):
    K.dormer(x, -17.5, Z0 + 14.3, 1.3, 1.6, 0.0, -1.0, wall='white', roof='roof', glass='glass')


# ------------------------------------------------------------------ the corner towers under their copper cupolas
def cupola(name, x, y, z, r, lantern=True):
    lathe(name, M['nvCopper'], [((r + 0.3) * S, 0.0), ((r + 0.05) * S, 0.6 * S), (r * 0.82 * S, 2.4 * S), (r * 0.52 * S, 3.8 * S), (r * 0.26 * S, 4.7 * S),
                                (r * 0.22 * S, 5.3 * S)], PL.p(x, y, z), segs=40, smooth=True)
    if lantern:
        lathe(name + 'Lantern', M['nvWhite'], [(r * 0.24 * S, 0.0), (r * 0.24 * S, 1.8 * S), (r * 0.3 * S, 1.9 * S), (r * 0.3 * S, 2.1 * S)], PL.p(x, y, z + 5.2), segs=16)
        for k in range(6):
            a = 2 * math.pi * k / 6
            K.opening('shade', x + r * 0.24 * math.cos(a), y + r * 0.24 * math.sin(a), z + 5.5, 0.35, 1.1, math.cos(a), math.sin(a), 'round', 0.15)
        lathe(name + 'Bulb', M['nvCopper'], [(r * 0.3 * S, 0.0), (r * 0.32 * S, 0.5 * S), (r * 0.06 * S, 1.6 * S)], PL.p(x, y, z + 7.25), segs=16, smooth=True)
        lathe(name + 'Spire', M['nvGold'], [(0.12 * S, 0.0), (0.06 * S, 1.6 * S), (0.2 * S, 1.8 * S), (0.02 * S, 2.6 * S)], PL.p(x, y, z + 8.7), segs=10)


for k, (sx, sy) in enumerate(((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0))):
    x, y, r = sx * 26.0, sy * 20.0, 5.0
    top = 16.5 if sy > 0 else 15.0
    lathe(f'tower{k}', M['nvOchre'], [(r * S, 0.0), (r * S, (top + 0.3) * S)], PL.p(x, y, Z0 - 0.3), segs=48)
    annulus(f'towerPlinth{k}', M['nvStone'], (r + 0.2) * S, (r - 0.5) * S, PL.p(0, 0, Z0 - 0.3).z, PL.p(0, 0, Z0 + 1.0).z, segs=48, center=PL.xy(x, y))
    for z in (4.8, 8.7):
        annulus(f'towerCourse{k}{z:.0f}', M['nvWhite'], (r + 0.15) * S, (r - 0.5) * S, PL.p(0, 0, Z0 + z - 0.15).z, PL.p(0, 0, Z0 + z + 0.15).z, segs=48, center=PL.xy(x, y))
    annulus(f'towerCornice{k}', M['nvWhite'], (r + 0.55) * S, (r - 0.5) * S, PL.p(0, 0, Z0 + top - 0.8).z, PL.p(0, 0, Z0 + top).z, segs=48, center=PL.xy(x, y))
    face = math.atan2(sy, sx)
    for da in (-1.0, -0.33, 0.33, 1.0):
        a = face + da
        for z in (Z0 + 1.6, Z0 + 5.6, Z0 + 9.3, Z0 + top - 3.6):
            K.window(x + r * math.cos(a), y + r * math.sin(a), z, 1.1, 1.9 if z < Z0 + 12 else 1.4, math.cos(a), math.sin(a), shape='rect' if z < Z0 + 12 else 'round',
                     frame='white', glass='glass', sill=True, bars=z < Z0 + 12, depth=0.3)
    cupola(f'cupola{k}', x, y, Z0 + top - 0.05, r)

# ------------------------------------------------------------------ the gate tower: gateway, clock, octagon, baroque helm
GX0, GX1, GY0, GY1 = -5.0, 5.0, -25.0, -15.0
K.box('ochre', GX0, GY0, GX1, GY1, Z0 - 0.3, Z0 + 21.0)
K.band('stone', rect(GX0, GY0, GX1, GY1), Z0 - 0.3, Z0 + 1.0, 0.25)
for sx in (-1.0, 1.0):                                                        # the white quoins at its corners
    for j in range(9):
        z = Z0 + 1.0 + j * 2.2
        w = 1.4 if j % 2 else 1.0
        K.box('white', sx * (5.0 - w), GY0 - 0.15, sx * 5.15, GY0 + 0.9, z, z + 1.9)
K.relief('shade', 0.0, GY0, 0.0, -1.0, -0.1, 0.25, window_outline(4.0, 5.8, 'round', steps=16))
K.relief('white', 0.0, GY0, 0.0, -1.0, -0.1, 0.4, Kit.arch_band(5.4, 6.6, 4.0, 5.8, 'round'))
K.relief('white', 0.0, GY0, 0.0, -1.0, -0.1, 0.55, [(-3.6, 6.6), (3.6, 6.6), (3.6, 7.3), (-3.6, 7.3)])
for z in (Z0 + 8.6, Z0 + 12.4):
    K.window(0.0, GY0, z, 1.4, 2.3, 0.0, -1.0, shape='round', frame='white', glass='glass', sill=True, bars=False, depth=0.3)
cylinder('clockFace', M['nvWhite'], 1.5 * S, 0.4 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(PL.p(0.0, GY0 - 0.05, Z0 + 17.6)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
annulus('clockRing', M['nvGold'], 1.75 * S, 1.45 * S, 0.0, 0.5 * S, segs=32, matrix=Matrix.Translation(PL.p(0.0, GY0 - 0.08, Z0 + 17.6)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
bar('clockHour', M['nvShade'], PL.p(0.0, GY0 - 0.32, Z0 + 17.6), PL.p(0.55, GY0 - 0.32, Z0 + 18.2), 0.12 * S)
bar('clockMinute', M['nvShade'], PL.p(0.0, GY0 - 0.34, Z0 + 17.6), PL.p(-0.2, GY0 - 0.34, Z0 + 18.75), 0.09 * S)
K.cornice('white', rect(GX0, GY0, GX1, GY1), Z0 + 21.0, out=0.6, h=0.9)
OCT = [(4.1 * math.cos(math.pi / 8 + k * math.pi / 4), -20.0 + 4.1 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('ochre', OCT, Z0 + 20.9, Z0 + 27.0)
for k in range(8):
    a = k * math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    K.opening('shade', 3.79 * c, -20.0 + 3.79 * s_, Z0 + 22.2, 1.3, 3.0, c, s_, 'round', 0.3)
    va = a + math.pi / 8
    K.turned_box('white', 4.15 * math.cos(va), -20.0 + 4.15 * math.sin(va), 0.5, 0.5, Z0 + 20.95, Z0 + 26.6, va)
K.cornice('white', OCT, Z0 + 27.2, out=0.5, h=0.7)
lathe('helm', M['nvCopper'], [(4.55 * S, 0.0), (4.3 * S, 0.6 * S), (3.2 * S, 1.8 * S), (2.2 * S, 2.6 * S), (2.0 * S, 3.0 * S), (2.6 * S, 4.0 * S), (2.4 * S, 5.0 * S),
                              (1.2 * S, 6.0 * S), (0.95 * S, 6.6 * S)], PL.p(0.0, -20.0, Z0 + 27.15), segs=40, smooth=True)
lathe('helmLantern', M['nvWhite'], [(0.95 * S, 0.0), (0.95 * S, 2.0 * S), (1.15 * S, 2.1 * S), (1.15 * S, 2.3 * S)], PL.p(0.0, -20.0, Z0 + 33.7), segs=16)
for k in range(6):
    a = 2 * math.pi * k / 6
    K.opening('shade', 0.95 * math.cos(a), -20.0 + 0.95 * math.sin(a), Z0 + 34.1, 0.4, 1.2, math.cos(a), math.sin(a), 'round', 0.15)
lathe('helmBulb', M['nvCopper'], [(1.15 * S, 0.0), (1.3 * S, 0.5 * S), (0.2 * S, 1.8 * S)], PL.p(0.0, -20.0, Z0 + 35.95), segs=20, smooth=True)
lathe('helmSpire', M['nvGold'], [(0.14 * S, 0.0), (0.07 * S, 2.4 * S), (0.3 * S, 2.6 * S), (0.03 * S, 3.6 * S)], PL.p(0.0, -20.0, Z0 + 37.6), segs=10)

# ------------------------------------------------------------------ the bridge over the moat
K.prism_x('stone', -3.0, 3.0, [(-42.0, -1.8), (-25.2, -1.8), (-25.2, Z0 + 0.05), (-38.0, Z0 + 0.05), (-42.0, 0.05)])
for x in (-3.0, 2.5):
    K.box('stone', x, -38.0, x + 0.5, -26.0, Z0, Z0 + 1.0)
for x, nx in ((-3.0, -1.0), (3.0, 1.0)):
    for y in (-36.6, -33.2, -29.8):
        K.opening('shade', x, y, WATER, 2.6, 1.9, nx, 0.0, 'round', 0.3)

# ------------------------------------------------------------------ the park's trees beyond the moat, people
trees = []
for _ in range(900):
    x, y = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy
    rr = rng.uniform(2.4, 3.6)
    if (PL.r(x, y) < PL.reach - rr - 0.6 and island_d(x, y) > 12.0 + rr * 0.5 and not (abs(x) < 9.0 and y < -38.0)
            and all(math.hypot(x - ox, y - oy) > rr + orr + 0.6 for ox, oy, orr in trees)):
        trees.append((x, y, rr))
for k, (x, y, rr) in enumerate(trees):
    tree(f'tree{k}', *PL.xy(x, y), h=rr * 2.7 * S, r=rr * S, mat='leafDark' if k % 3 else 'leaf', z=PL.p(0, 0, 0).z)
K.people([(rng.uniform(-2.0, 2.0), rng.uniform(-37.0, -27.0), Z0) for _ in range(5)] + [(rng.uniform(-6.0, 6.0), rng.uniform(-28.5, -25.8), Z0) for _ in range(3)]
         + [(rng.uniform(-28.0, 28.0), -22.5, Z0) for _ in range(4)] + [(rng.uniform(-10.0, 10.0), rng.uniform(-6.0, 6.0), Z0) for _ in range(4)]
         + [(rng.uniform(-3.0, 3.0), rng.uniform(-50.0, -43.0)) for _ in range(3)], PL.people_scale(), seed=1583)

K.build({'ochre': M['nvOchre'], 'white': M['nvWhite'], 'roof': M['nvRoof'], 'stone': M['nvStone'], 'glass': M['nvGlass'], 'shade': M['nvShade'], 'door': M['nvDoor']})
R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('nesvizh-castle')

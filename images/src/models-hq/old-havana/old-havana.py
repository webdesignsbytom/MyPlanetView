# Old Havana in the high-quality look (hq.py, parts.py), laid out in metres: the Capitolio across the
# tile in pale limestone. Its rusticated base with arched windows and keystones; the long wings with a
# loggia of Ionic columns over a balustrade, framed windows behind under pediments and cornices, the
# entablature, the balustrade along the roof edge and tiled roof terraces with skylights, each wing round
# its patio and ended by a pavilion of giant pilasters and an attic panel. The central portico of twelve
# columns in two rows under its entablature and attic, the three bronze doors with their panels; the
# grand stair between its sloping cheek walls with the two great bronze statues on granite pedestals at
# its foot. The dome: its square podium, the drum ringed by columns with windows behind, the balustrade,
# the attic of small windows, three steps, the ribbed dome with its oculi, and the lantern of columns
# under its cupola and finial. In front, the gardens with royal palms, flower beds and box hedges; the
# street with kerbs, pavements, lane marks and a zebra crossing, and 1950s American cars with chrome
# bumpers and fins; the Paseo del Prado with its terrazzo walk, flower beds, royal palms, lamps, benches
# and bronze lions; and at the sides two blocks of pastel colonial houses with arcades of round arches,
# shuttered doors on iron balconies, cornices, parapets and water tanks; and people.
# Run: blender -b --factory-startup -P old-havana.py -- old-havana-1024.png 1024 old-havana.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1519)
PL = Plan(0.015, origin=(0.0, -8.0))
S = PL.S
BASE = 7.0               # the main floor: the top of the rusticated base and the portico's floor
TOPW = 24.0              # the wings' cornice
CT = 26.0                # the central block's cornice
DY = 28.0                # the dome's middle

M['ohStone'] = cavity(ashlar('ohStone', '#ece8df', '#d3cdc1', '#e4dfd5', 1.8, 0.75, S), 0.03, 0.6)
M['ohRustic'] = cavity(ashlar('ohRustic', '#e2ddd2', '#a49c8f', '#d9d3c7', 3.0, 0.95, S), 0.03, 0.6)
M['ohDome'] = cavity(ashlar('ohDome', '#eeebe4', '#d5cfc4', '#e6e2da', 2.2, 0.9, S), 0.03, 0.6)
M['ohTrim'] = cavity(material('ohTrim', '#f4f1ea', 0.6, vary='#ece8e0', vary_scale=10, bump=0.1, bump_scale=150), 0.02, 0.6)
M['ohCol'] = cavity(material('ohCol', '#e8e5de', 0.55, vary='#dedad2', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.6)
M['ohShade'] = material('ohShade', '#3b3732', 0.85)
M['ohGlass'] = material('ohGlass', '#34414e', 0.3, vary='#405366', vary_scale=4)
M['ohBronze'] = material('ohBronze', '#5b4a33', 0.45, vary='#4d5c47', vary_scale=5, metallic=0.6)
M['ohBronzeD'] = material('ohBronzeD', '#3f3526', 0.5, metallic=0.5)
M['ohGranite'] = cavity(material('ohGranite', '#9a958d', 0.6, vary='#aaa59c', vary_scale=90, bump=0.2, bump_scale=300), 0.02, 0.6)
M['ohSky'] = material('ohSky', '#a9b9c4', 0.25, vary='#97a9b6', vary_scale=6)
M['ohDeck'] = ashlar('ohDeck', '#c2b7a6', '#a39887', '#b8ad9b', 1.1, 1.1, S)
M['ohHouseDeck'] = ashlar('ohHouseDeck', '#c9a58e', '#a7856f', '#d0b09a', 0.7, 0.7, S)
M['ohStep'] = ashlar('ohStep', '#e6e1d7', '#c9c2b5', '#ddd7cc', 1.6, 0.4, S)
M['ohLawn'] = material('ohLawn', '#6fa548', 0.85, vary='#7cb053', vary_scale=12, bump=0.3, bump_scale=200)
M['ohFlag'] = ashlar('ohFlag', '#d9d2c4', '#b7af9f', '#cfc7b8', 1.5, 1.5, S)
M['ohAsphalt'] = material('ohAsphalt', '#605f5c', 0.9, vary='#696763', vary_scale=60, bump=0.2, bump_scale=400)
M['ohWalk'] = ashlar('ohWalk', '#c3bdb1', '#a29b8e', '#bab3a6', 0.6, 0.6, S)
M['ohTerrazzo'] = ashlar('ohTerrazzo', '#e3d6c4', '#bfae99', '#d6c6b0', 1.2, 1.2, S)
M['ohKerb'] = material('ohKerb', '#d1ccc1', 0.7, vary='#c3bdb1', vary_scale=30)
M['ohMark'] = material('ohMark', '#efede6', 0.6)
M['ohSoil'] = material('ohSoil', '#6e5238', 0.95, vary='#5e4630', vary_scale=40, bump=0.4, bump_scale=300)
M['ohHedge'] = material('ohHedge', '#3f7a35', 0.85, vary='#4c8a3e', vary_scale=20, bump=0.5, bump_scale=250)
M['ohFlowerP'] = material('ohFlowerP', '#e27ab4', 0.7)
M['ohFlowerY'] = material('ohFlowerY', '#f2cf4a', 0.7)
M['ohFlowerW'] = material('ohFlowerW', '#f6f3ec', 0.7)
M['ohFrond'] = material('ohFrond', '#4f8a3a', 0.8, vary='#5c9945', vary_scale=20)
M['ohCrown'] = material('ohCrown', '#7ea24a', 0.7)
M['ohTrunk'] = material('ohTrunk', '#cdc7bb', 0.85, vary='#bfb9ac', vary_scale=40, bump=0.3, bump_scale=200)
M['ohIron'] = material('ohIron', '#2c2e31', 0.5, metallic=0.5)
M['ohLamp'] = material('ohLamp', '#fbf3dc', 0.3)
M['ohWood'] = material('ohWood', '#6a4a30', 0.7)
M['ohMarble'] = material('ohMarble', '#ece9e2', 0.4)
M['ohShutG'] = material('ohShutG', '#3f7a5a', 0.6)
M['ohShutB'] = material('ohShutB', '#3c6e9e', 0.6)
M['ohTank'] = material('ohTank', '#4f6f93', 0.6)
M['ohChrome'] = material('ohChrome', '#d8dde2', 0.15, metallic=1.0)
M['ohTyre'] = material('ohTyre', '#1f1d1c', 0.8)
M['ohCarGlass'] = material('ohCarGlass', '#2e3a46', 0.2)
WALLS = {'hPink': '#f2b6c3', 'hMint': '#a9dcc9', 'hYellow': '#f4d985', 'hBlue': '#a9c6ea', 'hPeach': '#f5c39b', 'hLilac': '#d3b8e3',
         'hAqua': '#92d3d6', 'hLime': '#cfe2a0'}
for role, colour in WALLS.items():
    M[role] = cavity(material(role, colour, 0.8, bump=0.12, bump_scale=160), 0.02, 0.6)
CARS = {'carPink': '#ea8fb0', 'carTeal': '#3fb8b0', 'carYellow': '#f2c94c', 'carSky': '#6fa6e0', 'carMint': '#9fdcbf', 'carCream': '#f2e8cf'}
for role, colour in CARS.items():
    M[role] = material(role, colour, 0.3, coat=0.5)


# ------------------------------------------------------------------ the ground: gardens, flags, the streets and pavements
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def zone(X, Y):
    """0 lawn, 1 stone flags, 2 asphalt, 3 pavement, 4 the Prado's terrazzo."""
    ax = abs(X)
    if -44.3 < Y < -34.3 or -88.0 < Y < -80.0 or 62.0 < Y < 72.0:
        return 2
    if (26.4 < ax < 33.6 and Y < -44.3) or (82.0 < ax < 92.0 and Y > -34.3):
        return 2
    if 24.0 < ax < 80.0 and -30.5 < Y < -3.0:
        return 0
    if 40.0 < ax < 68.0 and 14.0 < Y < 34.0:
        return 0
    if ax < 24.0 and Y < -44.3:
        return 4
    if ax < 24.0:
        return 1
    return 3


land = ground_tile(lambda x, y: 0.0, [M['ohLawn'], M['ohFlag'], M['ohAsphalt'], M['ohWalk'], M['ohTerrazzo']],
                   lambda z, nz, x, y: zone(*plan_of(x, y)), rings=380, segs=1500)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ shared pieces
def rect(x0, y0, x1, y1):
    return [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))]


def flat(role, x0, y0, x1, y1, z0, z1):
    """A flat piece cut to the base's circle."""
    K.clipped(role, rect(x0, y0, x1, y1), z0, z1)


def ring(name, mat, prof, z0, cx=0.0, cy=DY, segs=72, smooth=False):
    """A solid turned about (cx, cy), from (radius, height) pairs in metres above z0."""
    return lathe(name, mat, [(r * S, z * S) for r, z in prof], PL.p(cx, cy, z0), segs=segs, smooth=smooth)


def octagon(x, y, r):
    return [(x + r * math.cos(math.pi * (k + 0.5) / 4), y + r * math.sin(math.pi * (k + 0.5) / 4)) for k in range(8)]


def column(x, y, z0, z1, r, face, role='col', cap='trim'):
    """A column: its fluted shaft narrowing a little, its base, and its Ionic capital with the volutes
    turned along `face` (radians)."""
    bm = K.bm(role)

    def shaft(z, rr):
        return [bm.verts.new(PL.p(x + rr * (1.0 if k % 2 else 0.9) * math.cos(math.pi * k / 10),
                                  y + rr * (1.0 if k % 2 else 0.9) * math.sin(math.pi * k / 10), z)) for k in range(20)]
    add_prism(bm, shaft(z1 - 0.85, r * 0.88), shaft(z0 + 0.6, r))
    K.turned_box(cap, x, y, 2.6 * r, 2.6 * r, z0 - 0.05, z0 + 0.3, face)
    K.solid(cap, octagon(x, y, 1.3 * r), z0 + 0.3, z0 + 0.62)
    K.solid(cap, octagon(x, y, 1.12 * r), z1 - 0.9, z1 - 0.45)
    K.turned_box(cap, x, y, 2.5 * r, 2.2 * r, z1 - 0.4, z1, face)
    for sgn in (-1, 1):
        K.blob(cap, x + sgn * 1.05 * r * math.cos(face), y + sgn * 1.05 * r * math.sin(face), z1 - 0.55, 0.36 * r)


def lined(x0, y0, x1, y1, nx, ny):
    """The line's ends in the order that puts (nx, ny) on its right, as parts' pilasters want."""
    if (y1 - y0) * nx - (x1 - x0) * ny < 0:
        return x1, y1, x0, y0
    return x0, y0, x1, y1


def keystone(x, y, nx, ny, z):
    K.relief('trim', x, y, nx, ny, -0.1, 0.4, [(-0.28, z - 0.1), (0.28, z - 0.1), (0.42, z + 0.75), (-0.42, z + 0.75)])


def arched(x, y, nx, ny, z=1.4):
    """A window of the rusticated base: round-headed in its frame, with a keystone over it."""
    K.window(x, y, z, 1.7, 3.4, nx, ny, shape='round', frame='trim', glass='glass', bars=False)
    keystone(x, y, nx, ny, z + 3.65)


def upper(x, y, nx, ny, hood_low):
    """The two rows of windows of the main floors: the tall one under a pediment or cornice, the one over it."""
    K.window(x, y, BASE + 1.6, 1.5, 3.3, nx, ny, frame='trim', glass='glass', hood=hood_low)
    K.window(x, y, BASE + 8.8, 1.5, 2.7, nx, ny, frame='trim', glass='glass', hood='cornice')


def skylight(x0, y0, x1, y1, z):
    """A roof light: its curb and hipped glass."""
    xa, xb, ya, yb = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
    K.box('trim', xa, ya, xb, yb, z - 0.1, z + 0.45)
    K.hip('sky', xa + 0.15, ya + 0.15, xb - 0.15, yb - 0.15, z + 0.45, 1.2, over=0.0)


# ------------------------------------------------------------------ the wings: loggia, pavilions, patios, roof terraces
COLS = [33.0 + 4.0 * k for k in range(9)]
BAYS = [35.0 + 4.0 * k for k in range(8)]
for s in (-1, 1):
    def bx(role, x0, y0, x1, y1, z0, z1):
        K.box(role, s * x0, y0, s * x1, y1, z0, z1)
    bx('rustic', 30.0, 2.0, 68.0, 14.0, -0.2, BASE)
    bx('rustic', 68.0, -1.0, 80.0, 44.0, -0.2, BASE)
    bx('rustic', 30.0, 14.0, 40.0, 44.0, -0.2, BASE)
    bx('rustic', 40.0, 34.0, 68.0, 44.0, -0.2, BASE)
    bx('stone', 30.0, 4.5, 68.0, 14.0, BASE, TOPW)
    bx('stone', 30.0, 2.0, 31.4, 4.6, BASE, TOPW - 2.4)
    bx('stone', 66.6, 2.0, 68.0, 4.6, BASE, TOPW - 2.4)
    bx('stone', 68.0, -1.0, 80.0, 44.0, BASE, TOPW + 1.6)
    bx('stone', 30.0, 14.0, 40.0, 44.0, BASE, TOPW)
    bx('stone', 40.0, 34.0, 68.0, 44.0, BASE, TOPW)
    # the loggia: its stylobate and balustrade, the columns, the entablature over them
    bx('trim', 30.0, 1.8, 68.0, 3.9, BASE - 0.05, BASE + 0.9)
    bx('trim', 30.0, 1.6, 68.0, 2.3, BASE - 0.6, BASE - 0.12)
    K.parapet([(s * 31.4, 2.9), (s * 66.6, 2.9)], BASE + 0.9, h=1.0, spacing=0.55)
    for x in COLS:
        column(s * x, 2.9, BASE + 0.9, TOPW - 2.4, 0.72, 0.0)
    bx('trim', 30.0, 2.0, 68.0, 4.6, TOPW - 2.4, TOPW - 0.7)
    bx('trim', 30.0, 1.3, 68.0, 4.6, TOPW - 0.7, TOPW)
    for k, x in enumerate(BAYS):
        upper(s * x, 4.5, 0.0, -1.0, ('pediment', 'cornice')[k % 2])
        arched(s * x, 2.0, 0.0, -1.0)
    K.box('trim', min(s * 30.0, s * 68.0), 1.75, max(s * 30.0, s * 68.0), 2.1, -0.2, 0.8)
    # the end pavilion: giant pilasters, its windows, the entablature and attic
    pav = rect(s * 68.0, -1.0, s * 80.0, 44.0)
    K.band('trim', pav, -0.2, 0.8, 0.25)
    K.band('trim', pav, BASE - 0.6, BASE - 0.1, 0.35)
    K.band('trim', pav, TOPW - 2.4, TOPW - 0.7, 0.25)
    K.cornice('trim', pav, TOPW + 1.6, out=0.8, h=1.0)
    K.pilasters(*lined(s * 68.9, -1.0, s * 79.1, -1.0, 0.0, -1.0), 3, BASE + 0.3, TOPW - 2.4, w=1.1, out=0.35)
    for k, x in enumerate((70.6, 74.0, 77.4)):
        upper(s * x, -1.0, 0.0, -1.0, ('pediment', 'cornice', 'pediment')[k])
        arched(s * x, -1.0, 0.0, -1.0)
    K.relief('trim', s * 74.0, -1.0, 0.0, -1.0, -0.1, 0.3, [(-5.0, TOPW - 0.5), (5.0, TOPW - 0.5), (5.0, TOPW + 0.5), (-5.0, TOPW + 0.5)])
    K.relief('col', s * 74.0, -1.0, 0.0, -1.0, -0.1, 0.4, [(-4.4, TOPW - 0.3), (4.4, TOPW - 0.3), (4.4, TOPW + 0.3), (-4.4, TOPW + 0.3)])
    K.pilasters(*lined(s * 80.0, -0.2, s * 80.0, 43.2, s, 0.0), 5, BASE + 0.3, TOPW - 2.4, w=1.1, out=0.35)
    for k in range(9):
        y = 2.2 + 4.4 * k
        upper(s * 80.0, y, s, 0.0, ('pediment', 'cornice')[k % 2])
        arched(s * 80.0, y, s, 0.0)
    # the patio: windows on its four sides, a fountain in its garden
    for k in range(7):
        x = 43.0 + 4.0 * k
        for y, ny in ((14.0, 1.0), (34.0, -1.0)):
            K.window(s * x, y, BASE + 2.0, 1.4, 2.8, 0.0, ny, frame='trim', glass='glass', hood='cornice')
            K.window(s * x, y, BASE + 8.8, 1.4, 2.6, 0.0, ny, frame='trim', glass='glass')
            K.window(s * x, y, 1.6, 1.4, 2.6, 0.0, ny, shape='round', frame='trim', glass='glass', bars=False)
    for k in range(5):
        y = 16.0 + 4.0 * k
        for x, nx in ((40.0, s), (68.0, -s)):
            K.window(s * x, y, BASE + 2.0, 1.4, 2.8, nx, 0.0, frame='trim', glass='glass', hood='cornice')
            K.window(s * x, y, BASE + 8.8, 1.4, 2.6, nx, 0.0, frame='trim', glass='glass')
    ring(f'fountain{s}', M['ohTrim'], [(2.4, 0.0), (2.4, 0.7), (2.0, 0.7), (2.0, 0.35), (0.45, 0.35), (0.45, 1.8), (0.9, 2.0), (0.0, 2.1)],
         0.0, cx=s * 54.0, cy=24.0, segs=32)
    for x0, x1 in ((42.0, 50.0), (58.0, 66.0)):
        bx('hedge', x0, 16.5, x1, 17.4, 0.0, 0.9)
        bx('hedge', x0, 30.6, x1, 31.5, 0.0, 0.9)
    # the roof terraces, their balustrades and skylights
    bx('deck', 30.0, 1.4, 68.0, 14.0, TOPW - 0.1, TOPW + 0.1)
    bx('deck', 30.0, 14.0, 40.0, 44.0, TOPW - 0.1, TOPW + 0.1)
    bx('deck', 40.0, 34.0, 68.0, 44.0, TOPW - 0.1, TOPW + 0.1)
    bx('deck', 68.0, -1.0, 80.0, 44.0, TOPW + 1.5, TOPW + 1.7)
    K.parapet([(s * 30.0, 1.75), (s * 68.0, 1.75)], TOPW + 0.1, h=1.05, spacing=0.8)
    K.parapet([(s * 67.6, -1.4), (s * 80.4, -1.4), (s * 80.4, 44.4)], TOPW + 1.7, h=1.05, spacing=0.8)
    for x0, x1 in ((34.0, 41.0), (45.0, 53.0), (57.0, 64.0)):
        skylight(s * x0, 6.5, s * x1, 11.5, TOPW + 0.1)
    skylight(s * 32.0, 20.0, s * 38.0, 38.0, TOPW + 0.1)
    skylight(s * 71.5, 12.0, s * 76.5, 30.0, TOPW + 1.7)

# ------------------------------------------------------------------ the central block and its portico
K.box('rustic', -30.0, 0.0, 30.0, 58.0, -0.2, BASE)
K.box('stone', -30.0, 0.0, 30.0, 58.0, BASE, CT)
K.band('trim', rect(-30.0, 0.0, 30.0, 58.0), BASE - 0.6, BASE - 0.1, 0.35)
K.band('trim', rect(-30.0, 0.0, 30.0, 58.0), -0.2, 0.8, 0.25)
K.cornice('trim', rect(-30.0, 0.0, 30.0, 58.0), CT, out=0.8, h=1.0)
K.box('deck', -30.0, 0.0, 30.0, 58.0, CT - 0.1, CT + 0.1)
K.parapet([(-29.6, 0.4), (29.6, 0.4), (29.6, 57.6), (-29.6, 57.6)], CT + 0.1, closed=True, h=1.05, spacing=0.8)
for s in (-1, 1):
    K.pilasters(*lined(s * 19.4, 0.0, s * 29.2, 0.0, 0.0, -1.0), 2, BASE + 0.3, CT - 1.0, w=1.1, out=0.35)
    for k, x in enumerate((21.85, 26.75)):
        upper(s * x, 0.0, 0.0, -1.0, ('pediment', 'cornice')[k])
        K.window(s * x, 0.0, BASE + 14.0, 1.4, 2.0, 0.0, -1.0, frame='trim', glass='glass')
        arched(s * x, 0.0, 0.0, -1.0)

K.box('rustic', -18.6, -12.0, 18.6, 0.2, -0.2, BASE)
for s in (-1, 1):
    K.box('trim', s * 18.6, -12.0, s * 18.95, 0.2, BASE - 0.6, BASE - 0.1)
K.box('step', -16.6, -11.9, 16.6, 0.1, BASE - 0.1, BASE + 0.12)
for y in (-10.6, -5.4):
    for x in (-14.5, -8.7, -2.9, 2.9, 8.7, 14.5):
        column(x, y, BASE + 0.12, BASE + 14.2, 0.85, 0.0)
for s in (-1, 1):
    K.relief('trim', s * 16.2, 0.0, 0.0, -1.0, -0.2, 0.5, [(-0.75, BASE), (0.75, BASE), (0.75, BASE + 14.2), (-0.75, BASE + 14.2)])
K.box('trim', -16.4, -11.7, 16.4, 0.1, BASE + 14.2, BASE + 15.2)
K.box('col', -16.2, -11.5, 16.2, 0.1, BASE + 15.2, BASE + 16.4)
K.box('trim', -17.0, -12.3, 17.0, 0.1, BASE + 16.4, BASE + 17.2)
K.box('stone', -15.6, -11.0, 15.6, 0.1, BASE + 17.2, BASE + 21.6)
K.box('trim', -16.0, -11.4, 16.0, 0.1, BASE + 21.6, BASE + 22.3)
K.relief('trim', 0.0, -11.0, 0.0, -1.0, -0.1, 0.22, [(-10.0, BASE + 18.0), (10.0, BASE + 18.0), (10.0, BASE + 20.8), (-10.0, BASE + 20.8)])
K.relief('col', 0.0, -11.0, 0.0, -1.0, -0.1, 0.3, [(-9.4, BASE + 18.4), (9.4, BASE + 18.4), (9.4, BASE + 20.4), (-9.4, BASE + 20.4)])
for x in (-7.2, 0.0, 7.2):
    K.opening('trim', x, 0.0, BASE, 5.0, 10.6, 0.0, -1.0, 'rect', 0.36)
    K.opening('bronze', x, 0.0, BASE, 3.8, 9.6, 0.0, -1.0, 'rect', 0.46)
    for j in range(4):
        for u in (-0.95, 0.95):
            K.opening('bronzeD', x + u, 0.0, BASE + 0.5 + 2.3 * j, 1.4, 1.9, 0.0, -1.0, 'rect', 0.52)
    K.relief('trim', x, 0.0, 0.0, -1.0, -0.1, 0.62, [(-2.9, BASE + 10.7), (2.9, BASE + 10.7), (2.9, BASE + 11.2), (-2.9, BASE + 11.2)])
    K.window(x, 0.0, BASE + 11.8, 1.8, 1.9, 0.0, -1.0, frame='trim', glass='glass')

# ------------------------------------------------------------------ the grand stair, its cheek walls, the two bronze statues
NS, TR, RS = 39, 0.41, BASE / 40
for k in range(1, NS + 1):
    y1 = -12.0 - TR * (k - 1)
    w = 15.4 + 0.01 * (k % 2)
    K.box('step', -w, y1 - TR, w, y1, -0.2, BASE - RS * k)
for s in (-1, 1):
    xa, xb = sorted((s * 15.4, s * 18.6))
    K.prism_x('stone', xa, xb, [(-12.0, -0.2), (-12.0, BASE + 1.1), (-28.6, 1.3), (-29.0, 1.3), (-29.0, -0.2)])
    xa, xb = sorted((s * 15.25, s * 18.75))
    K.prism_x('trim', xa, xb, [(-11.9, BASE + 0.95), (-11.9, BASE + 1.35), (-28.6, 1.55), (-28.6, 1.15)])
    K.box('trim', xa, -29.2, xb, -28.4, 1.15, 1.75)
    px = s * 21.8
    K.box('granite', px - 2.9, -30.0, px + 2.9, -23.0, -0.2, 0.6)
    K.box('granite', px - 2.5, -29.6, px + 2.5, -23.4, 0.6, 3.6)
    K.box('granite', px - 2.8, -29.9, px + 2.8, -23.1, 3.6, 4.1)
    K.relief('bronzeD', px, -29.6, 0.0, -1.0, -0.1, 0.08, [(-1.4, 1.6), (1.4, 1.6), (1.4, 2.6), (-1.4, 2.6)])

ZS0 = 4.1
X0 = -21.8                                                                          # Work: a standing man, one arm raised
tube('workLegL', M['ohBronze'], [PL.p(X0 - 0.5, -26.6, ZS0), PL.p(X0 - 0.42, -26.5, ZS0 + 3.0)], 0.34 * S)
tube('workLegR', M['ohBronze'], [PL.p(X0 + 0.5, -26.0, ZS0), PL.p(X0 + 0.42, -26.4, ZS0 + 3.0)], 0.34 * S)
K.blob('bronze', X0, -26.5, ZS0 + 3.6, 0.85, 1.3)
K.blob('bronze', X0, -26.6, ZS0 + 4.5, 0.95, 1.0)
K.blob('bronze', X0, -26.7, ZS0 + 5.75, 0.45, 1.15)
tube('workArmL', M['ohBronze'], [PL.p(X0 - 0.95, -26.6, ZS0 + 5.0), PL.p(X0 - 1.35, -26.9, ZS0 + 4.1), PL.p(X0 - 1.2, -27.2, ZS0 + 3.3)], 0.24 * S)
tube('workArmR', M['ohBronze'], [PL.p(X0 + 0.95, -26.6, ZS0 + 5.0), PL.p(X0 + 1.45, -26.8, ZS0 + 5.9), PL.p(X0 + 1.55, -26.9, ZS0 + 6.8)], 0.24 * S)
K.box('bronze', X0 + 1.35, -27.05, X0 + 1.75, -26.75, ZS0 + 6.6, ZS0 + 7.6)
X1 = 21.8                                                                           # Tutelary Virtue: a robed woman with two children
ring('virtueRobe', M['ohBronze'], [(1.45, 0.0), (1.25, 1.6), (0.85, 3.4), (0.55, 3.8), (0.0, 3.85)], ZS0, cx=X1, cy=-26.5, segs=24)
K.blob('bronze', X1, -26.5, ZS0 + 4.25, 0.78, 1.35)
K.blob('bronze', X1, -26.6, ZS0 + 5.45, 0.42, 1.15)
for sgn in (-1, 1):
    cx = X1 + sgn * 1.55
    tube(f'childLegs{sgn}', M['ohBronze'], [PL.p(cx, -26.9, ZS0), PL.p(cx, -26.9, ZS0 + 1.3)], 0.3 * S)
    K.blob('bronze', cx, -26.9, ZS0 + 1.75, 0.5, 1.3)
    K.blob('bronze', cx, -27.0, ZS0 + 2.6, 0.33, 1.1)
    tube(f'virtueArm{sgn}', M['ohBronze'], [PL.p(X1 + sgn * 0.75, -26.6, ZS0 + 4.8), PL.p(X1 + sgn * 1.35, -26.9, ZS0 + 3.9), PL.p(cx, -27.0, ZS0 + 3.0)], 0.22 * S)

# ------------------------------------------------------------------ the dome
K.box('stone', -21.5, 6.5, 21.5, 49.5, CT, CT + 3.2)
K.cornice('trim', rect(-21.5, 6.5, 21.5, 49.5), CT + 3.2, out=0.6, h=0.8)
for x in (-14.0, -7.0, 7.0, 14.0):
    K.opening('col', x, 6.5, CT + 0.7, 3.2, 1.6, 0.0, -1.0, 'rect', 0.2)
PZ = CT + 3.2 + 4.6
ring('drumBase', M['ohStone'], [(20.6, 0.0), (20.6, 0.5), (20.2, 0.9), (20.2, 3.8), (20.9, 4.2), (20.9, 4.6), (0.0, 4.6)], CT + 3.2)
ring('drumWall', M['ohStone'], [(16.8, 0.0), (16.8, 14.6), (0.0, 14.6)], PZ)
for k in range(24):
    a = 2 * math.pi * k / 24
    column(19.1 * math.cos(a), DY + 19.1 * math.sin(a), PZ, PZ + 12.4, 0.72, a + math.pi / 2)
for k in range(12):
    a = 2 * math.pi * (k + 0.25) / 12
    c, s_ = math.cos(a), math.sin(a)
    K.window(16.8 * c, DY + 16.8 * s_, PZ + 2.2, 2.0, 7.2, c, s_, shape='round', frame='trim', glass='glass', bars=False, depth=0.4)
ring('drumEntablature', M['ohTrim'], [(16.6, 0.0), (19.95, 0.0), (19.95, 1.0), (19.8, 1.0), (19.8, 2.0), (20.5, 2.0), (20.5, 2.6), (16.6, 2.6)], PZ + 12.4)
K.parapet([(19.9 * math.cos(2 * math.pi * k / 36), DY + 19.9 * math.sin(2 * math.pi * k / 36)) for k in range(36)], PZ + 15.0, closed=True, h=1.1,
          spacing=0.9)
AZ = PZ + 14.6
ring('domeAttic', M['ohStone'], [(16.2, 0.0), (16.2, 5.8), (0.0, 5.8)], AZ)
for k in range(24):
    a = 2 * math.pi * (k + 0.5) / 24
    c, s_ = math.cos(a), math.sin(a)
    K.window(16.2 * c, DY + 16.2 * s_, AZ + 1.9, 1.3, 1.3, c, s_, frame='trim', glass='glass', sill=False, bars=False)
    ca, sa = math.cos(a + math.pi / 24), math.sin(a + math.pi / 24)
    K.relief('trim', 16.2 * ca, DY + 16.2 * sa, ca, sa, -0.2, 0.3, [(-0.4, AZ + 0.4), (0.4, AZ + 0.4), (0.4, AZ + 5.2), (-0.4, AZ + 5.2)])
ring('domeAtticCornice', M['ohTrim'], [(15.9, 0.0), (16.6, 0.0), (17.1, 0.4), (17.1, 0.7), (15.9, 0.7)], AZ + 5.8)
DZ = AZ + 6.5
ring('domeSteps', M['ohDome'], [(16.0, 0.0), (16.0, 1.0), (15.4, 1.0), (15.4, 2.0), (14.8, 2.0), (14.8, 3.0), (0.0, 3.0)], DZ)
DZ += 3.0
TMAX = 0.92
prof = [(14.8 * math.cos(t * math.pi / 2) ** 0.8, 16.5 * math.sin(t * math.pi / 2)) for t in [TMAX * k / 16 for k in range(17)]]
ring('dome', M['ohDome'], prof, DZ, segs=96, smooth=True)
for k in range(16):
    a = 2 * math.pi * k / 16
    c, s_ = math.cos(a), math.sin(a)
    tube(f'domeRib{k}', M['ohTrim'], [PL.p((r + 0.25) * c, DY + (r + 0.25) * s_, DZ + z) for r, z in prof[:-1]], 0.4 * S)
    b = a + math.pi / 16
    K.window(14.66 * math.cos(b), DY + 14.66 * math.sin(b), DZ + 1.3, 1.1, 1.3, math.cos(b), math.sin(b), shape='round', frame='trim', glass='glass',
             sill=False, bars=False, depth=0.8)
LZ = DZ + prof[-1][1]
ring('lanternBase', M['ohStone'], [(3.7, 0.0), (3.7, 1.2), (0.0, 1.2)], LZ - 0.4, segs=32)
ring('lanternCore', M['ohStone'], [(2.3, 0.0), (2.3, 5.0), (0.0, 5.0)], LZ + 0.8, segs=32)
for k in range(8):
    a = 2 * math.pi * k / 8
    column(3.1 * math.cos(a), DY + 3.1 * math.sin(a), LZ + 0.8, LZ + 5.6, 0.32, a + math.pi / 2)
    b = a + math.pi / 8
    K.opening('shade', 2.3 * math.cos(b), DY + 2.3 * math.sin(b), LZ + 1.6, 1.0, 3.0, math.cos(b), math.sin(b), 'round', 0.3)
ring('lanternEntablature', M['ohTrim'], [(2.0, 0.0), (3.6, 0.0), (3.6, 0.5), (3.9, 0.5), (3.9, 0.8), (2.0, 0.8)], LZ + 5.6, segs=32)
ring('lanternDome', M['ohDome'], [(3.3, 0.0), (3.1, 1.0), (2.5, 2.0), (1.5, 2.7), (0.4, 3.0), (0.0, 3.05)], LZ + 6.4, segs=32, smooth=True)
ring('finial', M['ohTrim'], [(0.7, 0.0), (0.7, 0.6), (0.3, 0.9), (0.3, 2.0), (0.55, 2.5), (0.3, 3.0), (0.08, 5.0), (0.0, 5.1)], LZ + 9.3, segs=12)


# ------------------------------------------------------------------ the gardens in front of the wings
def royal_palm(x, y, h, seed):
    """A royal palm: its smooth pale trunk swelling a little, the green crownshaft, the arching fronds."""
    pr = random.Random(seed)
    lathe(f'palmTrunk{seed}', M['ohTrunk'], [(r * S, t * h * S) for r, t in ((0.45, 0.0), (0.38, 0.08), (0.32, 0.3), (0.36, 0.55), (0.29, 0.76), (0.27, 0.8))],
          PL.p(x, y, 0.0), segs=12)
    lathe(f'palmCrown{seed}', M['ohCrown'], [(r * S, (0.8 * h + t) * S) for r, t in ((0.3, 0.0), (0.34, 1.2), (0.28, 2.6), (0.1, 3.2), (0.0, 3.3))],
          PL.p(x, y, 0.0), segs=12)
    bm = K.bm('frond')
    top = 0.8 * h + 2.9
    for j in range(14):
        a = 2 * math.pi * j / 14 + pr.uniform(-0.15, 0.15)
        lift = pr.uniform(-0.2, 0.5)
        for d, dz, tilt, ln in ((1.1, 0.45 + lift, -0.5, 1.2), (2.5, 0.55 + lift * 0.8, 0.05, 1.3), (3.8, 0.1 + lift * 0.4, 0.6, 1.2)):
            c = PL.p(x + d * math.cos(a), y + d * math.sin(a), top + dz)
            mt = Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Diagonal((ln * S, 0.42 * S, 0.1 * S, 1.0))
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mt)


def border(x0, y0, x1, y1, h=0.35, w=0.5, role='kerb'):
    """A stone edge round a rectangle."""
    for a, b, c, d in ((x0, y0, x1, y0 + w), (x0, y1 - w, x1, y1), (x0, y0, x0 + w, y1), (x1 - w, y0, x1, y1)):
        flat(role, a, b, c, d, 0.0, h)


def bed(x0, y0, x1, y1, seed):
    """A raised flower bed: its stone edge, a low box hedge inside it, its soil and flowers."""
    border(x0, y0, x1, y1, 0.45, 0.4)
    flat('soil', x0 + 0.35, y0 + 0.35, x1 - 0.35, y1 - 0.35, 0.0, 0.38)
    border(x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.4, 0.75, 0.5, 'hedge')
    br = random.Random(seed)
    n = int((x1 - x0) * (y1 - y0) / 3.5)
    for k in range(n):
        x, y = br.uniform(x0 + 1.2, x1 - 1.2), br.uniform(y0 + 1.2, y1 - 1.2)
        if PL.r(x, y) < PL.reach - 1.5:
            K.blob(('flowerP', 'flowerY', 'flowerW')[k % 3], x, y, 0.5, br.uniform(0.3, 0.45), 0.7)


def lamp(x, y):
    """A street lamp with three globes."""
    K.lamp(x, y, 4.6, role='iron')
    K.box('iron', x - 0.8, y - 0.05, x + 0.8, y + 0.05, 4.1, 4.2)
    for sgn in (-1, 1):
        K.blob('lampGlass', x + sgn * 0.8, y, 4.45, 0.26, 1.2)


def bench(x, y, a):
    """A bench of the Prado: its marble seat and back on iron legs, facing a."""
    c, s_ = math.cos(a), math.sin(a)
    K.turned_box('marble', x, y, 0.6, 2.2, 0.42, 0.55, a)
    K.turned_box('marble', x - 0.32 * c, y - 0.32 * s_, 0.12, 2.2, 0.55, 1.05, a)
    for sgn in (-1, 1):
        K.turned_box('iron', x - s_ * sgn * 0.85, y + c * sgn * 0.85, 0.55, 0.1, 0.0, 0.42, a)


for s in (-1, 1):
    border(min(s * 24.0, s * 80.0), -30.5, max(s * 24.0, s * 80.0), -3.0)
    flat('flag', s * 49.5, -30.0, s * 52.5, -3.5, 0.0, 0.06)
    flat('flag', s * 24.5, -17.4, s * 79.5, -15.6, 0.0, 0.06)
    for x0, x1 in ((28.0, 46.0), (56.0, 76.0)):
        bed(min(s * x0, s * x1), -25.5, max(s * x0, s * x1), -20.0, int(x0) + (s + 1) * 50)
        bed(min(s * x0, s * x1), -12.5, max(s * x0, s * x1), -7.0, int(x1) + (s + 1) * 50)
    for k, x in enumerate((28.5, 40.0, 61.0, 72.5)):
        royal_palm(s * x, -28.2, 15.0 + 1.2 * (k % 2), 100 + k + (s + 1) * 10)
    for x in (27.0, 38.0, 49.0, 60.0, 71.0):
        lamp(s * x, -32.2)

# ------------------------------------------------------------------ the streets: kerbs, lane marks, a zebra crossing
R_EDGE = 110.0


def kerb_x(y, x0, x1):
    flat('kerb', x0, y - 0.3, x1, y + 0.3, 0.0, 0.2)


def kerb_y(x, y0, y1):
    flat('kerb', x - 0.3, y0, x + 0.3, y1, 0.0, 0.2)


def dashes_x(y, x0, x1, skip=()):
    x = x0
    while x < x1:
        if not any(a < x + 1.5 < b for a, b in skip):
            flat('mark', x, y - 0.15, x + 3.0, y + 0.15, 0.0, 0.03)
        x += 7.0


def dashes_y(x, y0, y1):
    y = y0
    while y < y1:
        flat('mark', x - 0.15, y, x + 0.15, y + 3.0, 0.0, 0.03)
        y += 7.0


for a, b in ((-R_EDGE, -92.0), (-82.0, 82.0), (92.0, R_EDGE)):
    kerb_x(-34.3, a, b)
for y in (-44.3, -80.0, -88.0):
    for a, b in ((-R_EDGE, -33.6), (-26.4, 26.4), (33.6, R_EDGE)):
        kerb_x(y, a, b)
for x in (-33.6, -26.4, 26.4, 33.6):
    kerb_y(x, -80.0, -44.3)
    kerb_y(x, -R_EDGE, -88.0)
for x in (-92.0, -82.0, 82.0, 92.0):
    kerb_y(x, -34.3, 62.0)
    kerb_y(x, 72.0, R_EDGE)
kerb_x(62.0, -82.0, 82.0)
kerb_x(72.0, -R_EDGE, R_EDGE)
dashes_x(-39.3, -R_EDGE, R_EDGE, skip=((-6.0, 6.0),))
dashes_x(-84.0, -R_EDGE, R_EDGE, skip=((-6.0, 6.0), (24.0, 36.0), (-36.0, -24.0)))
for x in (-30.0, 30.0):
    dashes_y(x, -79.0, -45.0)
    dashes_y(x, -R_EDGE, -89.0)
for x in (-87.0, 87.0):
    dashes_y(x, -33.0, 61.0)
for k in range(8):
    y = -43.6 + 1.2 * k
    flat('mark', -3.0, y, 3.0, y + 0.6, 0.0, 0.03)
for k in range(6):
    y = -87.4 + 1.2 * k
    flat('mark', -3.0, y, 3.0, y + 0.6, 0.0, 0.03)


def lprism(role, x, y, a, prof, v0, v1):
    """A shape drawn side-on as (u along the heading a, z) points, from v0 to v1 across it."""
    bm = K.bm(role)
    c, s_ = math.cos(a), math.sin(a)

    def side(v):
        return [bm.verts.new(PL.p(x + u * c - v * s_, y + u * s_ + v * c, z)) for u, z in prof]
    add_prism(bm, side(v1), side(v0))


WHEEL = [(0.36 * math.cos(2 * math.pi * k / 10), 0.36 + 0.36 * math.sin(2 * math.pi * k / 10)) for k in range(10)]


def car(x, y, a, paint, roof):
    """A 1950s American car: its long body with tail fins, the glasshouse under a two-tone roof, chrome
    bumpers and its wheels."""
    if PL.r(x, y) > PL.reach - 4.0:
        return
    lprism(paint, x, y, a, [(-2.9, 0.4), (2.8, 0.4), (2.85, 0.78), (2.55, 0.95), (1.0, 1.0), (-2.2, 1.0), (-2.9, 0.9)], -0.98, 0.98)
    for v0, v1 in ((-0.98, -0.68), (0.68, 0.98)):
        lprism(paint, x, y, a, [(-2.95, 0.85), (-1.5, 0.99), (-2.8, 1.28)], v0, v1)
    lprism('carGlass', x, y, a, [(-1.35, 0.98), (0.95, 0.98), (0.55, 1.48), (-1.0, 1.48)], -0.82, 0.82)
    lprism(roof, x, y, a, [(-1.05, 1.46), (0.6, 1.46), (0.52, 1.6), (-0.98, 1.6)], -0.86, 0.86)
    lprism('chrome', x, y, a, [(2.78, 0.3), (2.98, 0.3), (2.98, 0.62), (2.78, 0.62)], -0.95, 0.95)
    lprism('chrome', x, y, a, [(-3.06, 0.3), (-2.86, 0.3), (-2.86, 0.6), (-3.06, 0.6)], -0.95, 0.95)
    for u in (-1.75, 1.75):
        for v0, v1 in ((-1.0, -0.72), (0.72, 1.0)):
            lprism('tyre', x, y, a, [(u + du, z) for du, z in WHEEL], v0, v1)


for x, y, a, paint, roof in ((-62.0, -36.8, 0.0, 'carPink', 'carCream'), (-22.0, -36.8, 0.0, 'carTeal', 'carCream'), (41.0, -36.8, 0.0, 'carYellow', 'carCream'),
                             (-44.0, -41.8, math.pi, 'carSky', 'carCream'), (17.0, -41.8, math.pi, 'carCream', 'carTeal'),
                             (66.0, -41.8, math.pi, 'carMint', 'carCream'), (-48.0, -82.3, 0.0, 'carYellow', 'carCream'),
                             (12.0, -85.7, math.pi, 'carPink', 'carCream'), (30.0, -60.0, math.pi / 2, 'carSky', 'carCream'),
                             (-87.0, -12.0, math.pi / 2, 'carTeal', 'carCream')):
    car(x, y, a, paint, roof)

# ------------------------------------------------------------------ the Paseo del Prado: beds, palms, lamps, benches, lions
for s in (-1, 1):
    for k, (ya, yb) in enumerate(((-62.0, -51.0), (-77.0, -66.0), (-102.0, -91.0))):
        if PL.r(s * 21.0, ya) < PL.reach - 1.0:
            bed(min(s * 9.0, s * 21.0), ya, max(s * 9.0, s * 21.0), yb, 300 + k + (s + 1) * 20)
            royal_palm(s * 15.0, (ya + yb) / 2, 14.0 + 1.5 * (k % 2), 200 + k + (s + 1) * 10)
    y = -50.0
    while PL.r(s * 7.6, y) < PL.reach - 3.0:
        if not -89.0 < y < -79.0:
            lamp(s * 7.6, y)
            if PL.r(s * 8.2, y - 3.5) < PL.reach - 3.0 and not -89.0 < y - 3.5 < -79.0:
                bench(s * 8.2, y - 3.5, math.pi if s > 0 else 0.0)
        y -= 7.0
    lx = s * 4.2
    K.box('granite', lx - 0.8, -51.2, lx + 0.8, -48.4, 0.0, 1.2)
    K.box('granite', lx - 0.95, -51.35, lx + 0.95, -48.25, 1.2, 1.4)
    K.blob('bronze', lx, -49.4, 2.1, 0.62, 0.95)
    K.blob('bronze', lx, -50.4, 2.1, 0.58, 0.95)
    K.blob('bronze', lx, -48.8, 2.75, 0.62, 1.1)
    K.blob('bronze', lx, -48.5, 3.05, 0.36, 1.0)


# ------------------------------------------------------------------ the pastel colonial houses: arcades, balconies, parapets
def colonial(x0, x1, y0, y1, h, wall, fy, shutter, last):
    """A house of a row: its walls in a pastel, an arcade of round arches along its street front (fy),
    shuttered doors under cornices on iron balconies on the floors above, a cornice, a parapet, a roof
    terrace with a water tank. Each house draws the pier at its low-x end; the row's last its high end too."""
    yf, yb = (y0, y1) if fy < 0 else (y1, y0)
    yi = yf - fy * 3.0
    K.box(wall, x0, y0, x1, y1, 4.6, h)
    K.box(wall, x0, min(yi, yb), x1, max(yi, yb), -0.2, 4.65)
    n = max(1, round((x1 - x0) / 3.4))
    bay = (x1 - x0) / n
    hw = bay / 2 - 0.4
    zs = 4.25 - hw
    for k in range(n + 1):
        if k < n or last:
            px = x0 + bay * k
            K.box('trim', px - 0.4, min(yf, yf - fy * 0.7), px + 0.4, max(yf, yf - fy * 0.7), -0.2, 4.6)
            K.box('trim', px - 0.5, min(yf + fy * 0.1, yf - fy * 0.8), px + 0.5, max(yf + fy * 0.1, yf - fy * 0.8), zs - 0.25, zs)
    for k in range(n):
        xm = x0 + bay * (k + 0.5)
        arch = [(hw * math.cos(math.pi * j / 12), zs + hw * math.sin(math.pi * j / 12)) for j in range(1, 12)]
        K.relief(wall, xm, yf, 0.0, fy, -0.7, 0.0, [(-hw, zs), (-hw, 4.6), (hw, 4.6), (hw, zs)] + arch)
        K.opening('trim', xm, yi, -0.05, 2.0, 3.6, 0.0, fy, 'rect', 0.2)
        K.opening(shutter, xm, yi, 0.0, 1.5, 3.3, 0.0, fy, 'rect', 0.26)
        for f in range(int((h - 5.8) / 3.8)):
            z = 5.3 + 3.8 * f
            K.window(xm, yf, z, 1.2, 2.6, 0.0, fy, frame='trim', glass='glass', sill=False, hood='cornice', depth=0.25)
            for sgn in (-1, 1):
                K.opening(shutter, xm + sgn * 0.98, yf, z, 0.55, 2.6, 0.0, fy, 'rect', 0.3)
            K.balcony(xm, yf, z, 2.8, 0.0, fy, depth=0.8, slab='trim', rail='iron')
    K.box('trim', x0, min(yf + fy * 0.25, yf), x1, max(yf + fy * 0.25, yf), 4.55, 4.85)
    K.box('trim', x0, min(yf + fy * 0.55, yf - fy * 0.2), x1, max(yf + fy * 0.55, yf - fy * 0.2), h - 0.7, h - 0.3)
    K.box(wall, x0, min(yf, yf - fy * 0.4), x1, max(yf, yf - fy * 0.4), h, h + 0.9)
    K.box('trim', x0, min(yf + fy * 0.12, yf - fy * 0.5), x1, max(yf + fy * 0.12, yf - fy * 0.5), h + 0.9, h + 1.1)
    K.box('houseDeck', x0, y0, x1, y1, h - 0.1, h + 0.05)
    tx = (x0 + x1) / 2
    ty = yb + fy * 2.5
    K.box('tank', tx - 0.7, ty - 0.7, tx + 0.7, ty + 0.7, h, h + 1.2)


def row_end(x, y0, y1, h, wall, nx, shutter):
    """The windows and balconies on a row's end wall, and a door on its ground floor."""
    for f in range(int((h - 5.8) / 3.8)):
        z = 5.3 + 3.8 * f
        for y in (y0 + 3.6, y1 - 3.6):
            K.window(x, y, z, 1.2, 2.6, nx, 0.0, frame='trim', glass='glass', sill=False, hood='cornice', depth=0.25)
            K.balcony(x, y, z, 2.8, nx, 0.0, depth=0.8, slab='trim', rail='iron')
    K.opening(shutter, x, (y0 + y1) / 2, 0.0, 1.5, 3.3, nx, 0.0, 'rect', 0.26)


SHUTTERS = ('shutG', 'shutB', 'wood')
walls = list(WALLS)
for s in (-1, 1):
    for ya, yb, fy in ((-64.0, -52.0, 1.0), (-76.0, -64.0, -1.0)):
        houses = []
        x = 36.5
        while True:
            w = rng.uniform(6.6, 9.0)
            if max(PL.r(s * (x + w + 0.8), yy) for yy in (ya - 1.0, yb + 1.0)) > PL.reach - 1.2:
                break
            houses.append((x, x + w, rng.choice((9.6, 13.4, 13.4)), walls[(len(houses) + 3 * (s + 1)) % len(walls)], SHUTTERS[len(houses) % 3]))
            x += w
        for i, (a, b, h, wall, sh) in enumerate(houses):
            colonial(min(s * a, s * b), max(s * a, s * b), ya, yb, h, wall, fy, sh, i == (0 if s < 0 else len(houses) - 1))
        a, b, h, wall, sh = houses[0]
        row_end(s * a, ya, yb, h, wall, -s, sh)
        a, b, h, wall, sh = houses[-1]
        row_end(s * b, ya, yb, h, wall, s, sh)

# ------------------------------------------------------------------ laurels along the far pavements
k = 0
for s in (-1, 1):
    spots_t = [(s * x, -91.2) for x in (38.0, 47.0, 56.0, 65.0)] + [(s * 95.0, y) for y in (-28.0, -18.0, -8.0, 2.0, 12.0, 22.0)]
    for x, y in spots_t:
        if PL.r(x, y) < PL.reach - 4.0:
            tree(f'laurel{k}', *PL.xy(x, y), h=7.5 * S, r=3.0 * S, mat='leaf')
            k += 1

# ------------------------------------------------------------------ people
spots = [(-9.0, -3.0, BASE + 0.12), (4.0, -7.8, BASE + 0.12), (11.0, -2.5, BASE + 0.12), (-5.0, -15.0, BASE - RS * 7), (6.5, -19.5, BASE - RS * 18),
         (-2.0, -23.5, BASE - RS * 28), (10.0, -25.0, BASE - RS * 32), (-12.0, -30.5), (3.0, -31.5), (16.0, -32.5), (-35.0, -32.5), (46.0, -33.0),
         (-58.0, -46.0), (-15.0, -46.2), (52.0, -46.5), (-4.0, -55.0), (3.5, -63.0), (-2.5, -72.0), (5.0, -94.0), (-11.0, -64.0), (11.5, -78.5),
         (-44.0, -78.0), (-58.0, -77.8), (45.0, -78.2), (60.0, -77.5), (-35.0, -60.0), (35.0, -70.0), (-51.0, -10.0), (54.0, -22.0),
         (-81.0, 10.0), (-81.0, -20.0), (25.0, -33.0)]
K.people(spots, PL.people_scale(), seed=1519)

K.build({'stone': M['ohStone'], 'rustic': M['ohRustic'], 'trim': M['ohTrim'], 'col': M['ohCol'], 'shade': M['ohShade'], 'glass': M['ohGlass'],
         'bronze': M['ohBronze'], 'bronzeD': M['ohBronzeD'], 'granite': M['ohGranite'], 'deck': M['ohDeck'], 'houseDeck': M['ohHouseDeck'],
         'step': M['ohStep'], 'flag': M['ohFlag'], 'kerb': M['ohKerb'], 'mark': M['ohMark'], 'soil': M['ohSoil'], 'hedge': M['ohHedge'],
         'flowerP': M['ohFlowerP'], 'flowerY': M['ohFlowerY'], 'flowerW': M['ohFlowerW'], 'frond': M['ohFrond'], 'iron': M['ohIron'],
         'lampGlass': M['ohLamp'], 'sky': M['ohSky'], 'wood': M['ohWood'], 'marble': M['ohMarble'], 'shutG': M['ohShutG'], 'shutB': M['ohShutB'], 'tank': M['ohTank'],
         'chrome': M['ohChrome'], 'tyre': M['ohTyre'], 'carGlass': M['ohCarGlass'], **{r: M[r] for r in WALLS}, **{r: M[r] for r in CARS}})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('old-havana')

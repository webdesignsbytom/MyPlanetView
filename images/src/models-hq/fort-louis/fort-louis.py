# Fort Louis over Marigot, Saint Martin, in the high-quality look (hq.py, parts.py), laid out in metres:
# the French fort of 1789 on its low green hill, its walls of brown rubble stone with the pale cordon and
# quoins, the parapet cut with embrasures and the black cannon in them looking out over the bay; inside,
# the powder magazine under its stone roof, the cistern and the flagstaff with the tricolour; the gate on
# the landward side with the path winding down to the town. Below, a row of Marigot's Creole houses in
# pastel colours with white balconies and fretwork along the waterfront street and the quay, and yachts
# at anchor in the bay. The hill is kept low. The ground is one piece with the base: the sea runs out over the edge.
# Run: blender -b --factory-startup -P fort-louis.py -- fort-louis-1024.png 1024 fort-louis.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1789)
PL = Plan(0.055, origin=(0.0, 3.0))
S = PL.S
M['flStone'] = masonry('flStone', '#7d7064', '#5b5249', scale=70, rough=0.9, vary='#716558')
M['flLime'] = cavity(material('flLime', '#dccfb2', 0.8, vary='#cfc2a3', vary_scale=20, bump=0.2, bump_scale=200), 0.02, 0.5)
M['flRoofStone'] = cavity(material('flRoofStone', '#8e877c', 0.85, vary='#837c71', vary_scale=14, bump=0.2, bump_scale=160), 0.02, 0.5)
M['flWood'] = material('flWood', '#5d4431', 0.8)
M['flIron'] = material('flIron', '#25262a', 0.45, metallic=0.5)
M['flWhite'] = cavity(material('flWhite', '#f4f2ec', 0.6), 0.02, 0.55)
M['flBlue'] = material('flBlue', '#2a4f9e', 0.6)
M['flRed'] = material('flRed', '#d23b3b', 0.6)
M['flHull'] = material('flHull', '#f3f3ef', 0.3, coat=0.6)
M['flDeck'] = material('flDeck', '#c9a77a', 0.6, vary='#bf9c6e', vary_scale=30)
M['flSailCover'] = material('flSailCover', '#2f5f8f', 0.6)
M['flGlass'] = material('flGlass', '#33424f', 0.25)
M['flShade'] = material('flShade', '#3b3732', 0.9)
M['palm'] = material('flPalm', '#4f8a3c', 0.8, vary='#457b34', vary_scale=8)
M['trunk'] = material('flTrunk', '#8a7458', 0.9, vary='#7b664c', vary_scale=10, bump=0.4, bump_scale=150)
M['flScrub'] = material('flScrub', '#4f7d35', 0.85, vary='#45702e', vary_scale=8, bump=0.3, bump_scale=90)
M['flRock'] = cavity(material('flRockB', '#8b8277', 0.9, vary='#7c7369', vary_scale=10, bump=0.6, bump_scale=120), 0.03, 0.5)
HOUSE_WALLS = ['#f2d27a', '#a8d8c4', '#a9c6e8', '#f4c59a', '#cbb9e8', '#f0c2d6']
HOUSE_ROOFS = ['#7d8a8f', '#f0eee8', '#4f8f78', '#7d8a8f', '#4f8f9a', '#f0eee8']
HOUSE_SHUT = ['#3f7d63', '#2f6b9a', '#f4f2ec', '#2f6b9a', '#3f7d63', '#2f6b9a']
for k, (w, r, sh) in enumerate(zip(HOUSE_WALLS, HOUSE_ROOFS, HOUSE_SHUT)):
    M[f'flHouse{k}'] = cavity(boarded(material(f'flHouse{k}', w, 0.75, vary=w, vary_scale=10), 0.25 * S), 0.02, 0.55)
    M[f'flRoof{k}'] = banded(material(f'flRoof{k}', r, 0.5, vary=r, vary_scale=10, metallic=0.2), 'X', 0.314 / (0.3 * S), strength=0.3)
    M[f'flShut{k}'] = material(f'flShut{k}', sh, 0.6)

M['flGrass'] = material('flGrass', '#77a54a', 0.9, vary='#6a9842', vary_scale=7, bump=0.3, bump_scale=200)
M['flDry'] = material('flDry', '#a8a065', 0.92, vary='#9c9459', vary_scale=9, bump=0.3, bump_scale=200)
M['flParade'] = material('flParade', '#b9ad92', 0.92, vary='#ada185', vary_scale=14, bump=0.4, bump_scale=400)
M['flPath'] = material('flPath', '#cdbb94', 0.92, vary='#c2af87', vary_scale=24, bump=0.4, bump_scale=300)
M['flStreet'] = material('flStreet', '#6a6d70', 0.85, vary='#63666a', vary_scale=30, bump=0.2, bump_scale=300)
M['flWalk'] = ashlar('flWalk', '#d3cbbb', '#c5bdac', '#cdc5b4', 2.0, 1.2, S)
M['flSea'] = material('flSea', '#2f8aa0', 0.08, vary='#3a97ac', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)

HILL = 8.0                                       # the hill's top, kept low
HC = (0.0, 10.0)                                 # its middle
R0, R1 = 13.6, 21.0                              # its level top's radius, and where its slope meets the town
SEAZ = -0.6                                      # the sea
QUAY = -16.8                                     # the quay's edge
STREET = (-16.5, -14.0)                          # the waterfront street
HOUSES = (-14.0, -10.4)                          # the houses' fronts and backs
ZG = HILL + 0.3                                  # the fort's ground
ZR = ZG + 3.6                                    # its rampart walk
WALL = 2.0
OUTER = [(1.22 * x, 1.22 * y + HC[1]) for x, y in ((-10.0, -2.5), (-5.0, -6.5), (-0.5, -5.0), (3.5, -10.0), (7.5, -5.5), (10.5, -1.0), (9.0, 7.0),
                                      (0.0, 10.5), (-8.0, 7.5), (-10.5, 2.0))]
INNER = offset_outline(OUTER, -WALL)
GATE = (-11.3, 15.8)                             # the gate, on the landward side
PATH = [(-12.6, 16.4), (-16.5, 15.0), (-18.5, 8.0), (-15.5, 1.0), (-18.0, -5.0), (-17.0, -12.0)]     # the path down to the town


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def inside(poly, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def near_path(x, y, w):
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - ax - t * dx, y - ay - t * dy) < w:
            return True
    return False


def g(x, y):
    """Metres over the base: the hill's level top and slope, the town's flat, the sea past the quay."""
    if y < QUAY:
        return SEAZ - 0.25
    r = math.hypot(x - HC[0], y - HC[1])
    return 0.4 + HILL * smooth((R1 - r) / (R1 - R0)) + 0.4 * math.sin(x * 0.31) * math.sin(y * 0.27) * smooth((r - R0) / 3.0) * smooth((R1 - r) / 3.0)


NAMES = ['flGrass', 'flDry', 'flRock', 'flParade', 'flPath', 'flStreet', 'flWalk', 'flSea']
GRASS, DRY, ROCK, PARADE, PATHM, STREETM, WALK, SEA = range(len(NAMES))


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if my < QUAY:
        return SEA
    if my < STREET[1]:
        return STREETM if my > STREET[0] else WALK
    if inside(INNER, mx, my):
        return PARADE
    if near_path(mx, my, 1.1):
        return PATHM
    if my < HOUSES[1] + 0.6:
        return WALK
    if nz < 0.5:
        return ROCK
    return DRY if math.sin(mx * 0.23 + 0.7) * math.sin(my * 0.19) > 0.45 else GRASS


land = ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=330, segs=920)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the fort: walls, cordon, quoins, the parapet and its cannon
K.band('stone', INNER, ZG - 2.6, ZR, WALL)
K.band('lime', OUTER, ZR - 0.9, ZR - 0.6, 0.25)
K.band('stone', OUTER, ZG - 2.6, ZG - 0.6, 0.6)                          # the battered foot
for ax, ay in OUTER:
    K.box('lime', ax - 0.5, ay - 0.5, ax + 0.5, ay + 0.5, ZG - 2.6, ZR + 1.1)
MER = offset_outline(OUTER, -0.5)
K.merlons(MER, ZR, closed=True, w=2.4, h=1.1, step=3.6, depth=1.0, role='stone')
K.band('lime', INNER, ZR - 0.25, ZR + 0.05, 0.3)
for (ax, ay), (bx, by) in zip(MER, MER[1:] + MER[:1]):
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    if ny > -0.3:                                                      # cannon only on the fronts facing the bay
        continue
    a = math.atan2(by - ay, bx - ax)
    n = max(1, int(length / 3.6))
    for k in range(1, n):                                              # in the embrasures between the merlons
        x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
        cx, cy = x - nx * 1.8, y - ny * 1.8
        K.turned_box('wood', cx, cy, 1.2, 2.0, ZR, ZR + 0.65, a)
        for s in (-1, 1):
            cylinder(f'wheel{x:.0f}{y:.0f}{s}', M['flWood'], 0.42 * S, 0.16 * S, (0, 0, 0), segs=12,
                     matrix=Matrix.Translation(PL.p(cx + s * 0.68 * math.cos(a), cy + s * 0.68 * math.sin(a), ZR + 0.42)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
        bar(f'gun{x:.0f}_{y:.0f}', M['flIron'], PL.p(cx - nx * 1.1, cy - ny * 1.1, ZR + 0.85), PL.p(cx + nx * 1.9, cy + ny * 1.9, ZR + 1.05), 0.5 * S)

# the gate on the landward side: its arch and lime surround
gx, gy = GATE
K.opening('lime', gx, gy, ZG - 0.3, 3.0, 3.3, -0.91, 0.41, 'arch', 0.5)
K.opening('shade', gx, gy, ZG - 0.2, 2.2, 2.8, -0.91, 0.41, 'arch', 0.6)

# ------------------------------------------------------------------ inside: the powder magazine, the cistern, the flagstaff with the tricolour
K.box('stone', -6.0, 14.0, 0.0, 18.0, ZG - 0.3, ZG + 3.0)
K.band('lime', [(-6.0, 14.0), (0.0, 14.0), (0.0, 18.0), (-6.0, 18.0)], ZG - 0.3, ZG + 0.3, 0.12)
K.prism_x('roofstone', -6.3, 0.3, [(13.7, ZG + 2.9), (18.3, ZG + 2.9), (16.0, ZG + 5.0)])
K.opening('lime', -3.0, 14.0, ZG - 0.1, 1.7, 2.5, 0.0, -1.0, 'arch', 0.3)
K.opening('shade', -3.0, 14.0, ZG, 1.2, 2.2, 0.0, -1.0, 'arch', 0.4)
for x in (-5.3, -0.7):
    K.box('lime', x - 0.4, 13.7, x + 0.4, 14.1, ZG - 0.3, ZG + 3.0)       # its buttresses
K.box('stone', 3.0, 13.5, 7.0, 17.0, ZG - 0.3, ZG + 1.2)
K.prism_y('roofstone', 13.5, 17.0, [(3.0, ZG + 1.15), (7.0, ZG + 1.15), (6.2, ZG + 1.8), (5.0, ZG + 2.0), (3.8, ZG + 1.8)])
FX, FY = 1.5, 8.0
K.box('lime', FX - 0.9, FY - 0.9, FX + 0.9, FY + 0.9, ZG - 0.2, ZG + 0.5)
bar('flagstaff', M['flWhite'], PL.p(FX, FY, ZG + 0.5), PL.p(FX, FY, ZG + 12.5), 0.18 * S)
for k, role in enumerate(('blue', 'white', 'red')):
    K.turned_box(role, FX + 0.75 + 0.9 * k, FY, 0.9, 0.06, ZG + 10.4, ZG + 12.3, 0.0)

# ------------------------------------------------------------------ the slope: rocks, scrub and palms
for k in range(26):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(R0 + 1.2, R1 - 0.6)
    x, y = HC[0] + r * math.cos(a), HC[1] + r * math.sin(a)
    if near_path(x, y, 2.6) or y < HOUSES[1] + 1.5 or math.hypot(x, y - PL.oy) > 24.0:
        continue
    K.blob('scrub' if k % 3 else 'rock', x, y, g(x, y) + 0.3, rng.uniform(0.9, 1.6), 0.75)
for k, (x, y) in enumerate(((-19.0, -8.0), (12.0, -7.6), (17.5, -6.0), (-6.5, -8.2), (4.0, -8.4))):
    K.palm(x, y, 7.5 + rng.uniform(0, 2), z=g(x, y) - 0.2, name=f'palm{k}')

# ------------------------------------------------------------------ the waterfront: the quay wall, the street, the Creole houses


def house(k, x0, x1, storeys):
    """A Creole house of boards on the street: louvred shutters in white frames, a white balcony with its
    rail on the upper floor, a hipped roof of painted iron and white fretwork under its front eave."""
    y0, y1 = HOUSES
    wall, roof, shut = f'house{k}', f'roof{k}', f'shut{k}'
    top = 3.4 * storeys
    K.box(wall, x0, y0, x1, y1, -0.3, top)
    K.band('white', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.3, 0.35, 0.06)
    w = x1 - x0
    n = max(2, int(w / 1.8))
    for i in range(n):
        x = x0 + w * (i + 0.5) / n
        K.opening('white', x, y0, 0.25, 1.25, 2.55, 0.0, -1.0, 'rect', 0.14)
        K.opening(shut, x, y0, 0.35, 1.0, 2.3, 0.0, -1.0, 'rect', 0.2)
        if storeys > 1:
            K.opening('white', x, y0, 3.75, 1.2, 2.25, 0.0, -1.0, 'rect', 0.14)
            K.opening(shut, x, y0, 3.85, 0.95, 2.0, 0.0, -1.0, 'rect', 0.2)
    if storeys > 1:
        K.box('white', x0 + 0.1, y0 - 1.3, x1 - 0.1, y0 + 0.1, 3.3, 3.5)                 # the balcony
        K.box('white', x0 + 0.15, y0 - 1.25, x1 - 0.15, y0 - 1.15, 4.4, 4.5)
        for i in range(int((w - 0.3) / 0.4) + 1):
            x = x0 + 0.15 + i * (w - 0.3) / int((w - 0.3) / 0.4)
            K.box('white', x - 0.03, y0 - 1.24, x + 0.03, y0 - 1.16, 3.5, 4.4)
        for x in (x0 + 0.2, x1 - 0.2):
            K.box('white', x - 0.08, y0 - 1.28, x + 0.08, y0 - 1.12, 3.5, top + 0.1)
    K.hip(roof, x0, y0 - (1.4 if storeys > 1 else 0.0), x1, y1, top, 2.0 if storeys > 1 else 2.6, over=0.45)
    ye = y0 - (1.4 if storeys > 1 else 0.0) - 0.45
    m = int((w + 0.9) / 0.45)
    for i in range(m):
        u = x0 - 0.45 + (i + 0.5) * (w + 0.9) / m
        K.relief('white', u, ye, 0.0, -1.0, -0.03, 0.03, [(-0.2, top - 0.02), (0.2, top - 0.02), (0.0, top - 0.32)])


for k, (x0, x1, st) in enumerate(((-15.5, -10.6, 2), (-10.1, -5.7, 1), (-5.2, 0.4, 2), (0.9, 5.4, 2), (5.9, 10.3, 1), (10.8, 15.6, 2))):
    house(k, x0, x1, st)
K.clipped('stone', [(-60.0, QUAY - 0.5), (60.0, QUAY - 0.5), (60.0, QUAY + 0.25), (-60.0, QUAY + 0.25)], SEAZ - 0.6, 0.48)
K.clipped('lime', [(-60.0, QUAY - 0.55), (60.0, QUAY - 0.55), (60.0, QUAY + 0.3), (-60.0, QUAY + 0.3)], 0.46, 0.6)
for x in (-14.0, -7.0, 0.0, 7.0, 14.0):
    cylinder(f'bollard{x:+.0f}', M['flIron'], 0.2 * S, 0.65 * S, PL.p(x, QUAY + 0.6, 0.4), segs=10)

# ------------------------------------------------------------------ yachts at anchor in the bay


def yacht(x, y, a, length):
    """A sailing yacht at anchor: its white hull, teak deck, cabin, the mast and boom with the sail furled."""
    ca, sa = math.cos(a), math.sin(a)

    def T(u, v):
        return x + u * ca - v * sa, y + u * sa + v * ca
    hw = length * 0.17
    deck = [T(-length / 2, -hw * 0.85), T(length * 0.18, -hw), T(length / 2, 0.0), T(length * 0.18, hw), T(-length / 2, hw * 0.85)]
    keel = [T(-length / 2 + 0.5, -hw * 0.5), T(length * 0.16, -hw * 0.6), T(length / 2 - 0.6, 0.0), T(length * 0.16, hw * 0.6), T(-length / 2 + 0.5, hw * 0.5)]
    bm = K.bm('hull')
    add_prism(bm, [bm.verts.new(PL.p(px, py, SEAZ + 0.9)) for px, py in deck], [bm.verts.new(PL.p(px, py, SEAZ - 0.5)) for px, py in keel])
    inner = [T(-length / 2 + 0.3, -hw * 0.7), T(length * 0.17, -hw + 0.3), T(length / 2 - 0.9, 0.0), T(length * 0.17, hw - 0.3), T(-length / 2 + 0.3, hw * 0.7)]
    bm = K.bm('deck')
    add_prism(bm, [bm.verts.new(PL.p(px, py, SEAZ + 0.98)) for px, py in inner], [bm.verts.new(PL.p(px, py, SEAZ + 0.8)) for px, py in inner])
    cx, cy = T(-length * 0.05, 0.0)
    K.turned_box('hull', cx, cy, length * 0.3, hw * 1.1, SEAZ + 0.9, SEAZ + 1.55, a)
    K.turned_box('glass', cx, cy, length * 0.26, hw * 1.14, SEAZ + 1.15, SEAZ + 1.4, a)
    mx, my = T(length * 0.08, 0.0)
    bar(f'mast{x:+.0f}', M['flWhite'], PL.p(mx, my, SEAZ + 0.9), PL.p(mx, my, SEAZ + 0.9 + length * 1.25), 0.16 * S)
    bx, by = T(-length * 0.32, 0.0)
    bar(f'boom{x:+.0f}', M['flWhite'], PL.p(mx, my, SEAZ + 2.4), PL.p(bx, by, SEAZ + 2.4), 0.12 * S)
    K.turned_box('sailCover', (mx + bx) / 2, (my + by) / 2, math.hypot(bx - mx, by - my) - 0.2, 0.36, SEAZ + 2.48, SEAZ + 2.84, a)


yacht(-7.5, -19.6, math.radians(-165.0), 7.0)
yacht(2.0, -20.8, math.radians(-170.0), 7.5)
yacht(9.5, -19.0, math.radians(-170.0), 6.5)

K.people([(rng.uniform(-4.0, 4.0), rng.uniform(8.5, 12.0), ZG) for _ in range(3)] + [(rng.uniform(-14.0, 14.0), rng.uniform(-16.2, -14.4), 0.4) for _ in range(5)] +
         [(-16.0, 2.5, g(-16.0, 2.5)), (-17.2, -4.0, g(-17.2, -4.0))], PL.people_scale(), seed=1789)
K.build({'stone': M['flStone'], 'lime': M['flLime'], 'roofstone': M['flRoofStone'], 'wood': M['flWood'], 'shade': M['flShade'], 'glass': M['flGlass'],
         'scrub': M['flScrub'], 'rock': M['flRock'], 'palm': M['palm'], 'white': M['flWhite'], 'blue': M['flBlue'], 'red': M['flRed'],
         'hull': M['flHull'], 'deck': M['flDeck'], 'sailCover': M['flSailCover'],
         **{f'house{k}': M[f'flHouse{k}'] for k in range(6)}, **{f'roof{k}': M[f'flRoof{k}'] for k in range(6)},
         **{f'shut{k}': M[f'flShut{k}'] for k in range(6)}})

# turned so the bastion's point and the bay lead towards the camera
R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('fort-louis')

# Fort George in St. George's, Grenada, in the high-quality look (hq.py, parts.py), laid out in metres: the
# fort on its headland over the harbour mouth, its bastioned walls of grey volcanic stone with lime
# dressings standing on the cliffs, the rampart walk with its merlons and the cannon in the embrasures
# facing the sea, the gate on the landward side with the road up to it, and inside, on the parade, the
# main building: a stone ground floor of arches under an upper floor of pale plaster with shuttered
# windows and a hipped roof of weathered iron. Below, the rocks at the cliffs' foot, the harbour's quay
# with its moored boats and palms, and the sea round the point. The ground is one piece with the base.
# Run: blender -b --factory-startup -P fort-george.py -- fort-george-1024.png 1024 fort-george.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1705)
PL = Plan(0.056, origin=(-0.5, 1.5))
S = PL.S
M['fgStone'] = masonry('fgStone', '#7e776d', '#68625a', scale=38, rough=0.9, vary='#776f65')
M['fgMerlon'] = cavity(material('fgMerlon', '#8f887d', 0.85, vary='#878074', vary_scale=30, bump=0.1, bump_scale=300), 0.02, 0.5)
M['fgWalk'] = material('fgWalk', '#a59d90', 0.9, vary='#9c9488', vary_scale=20, bump=0.15, bump_scale=300)
M['fgDressed'] = masonry('fgDressed', '#a19a8c', '#857e72', scale=110, rough=0.85, vary='#968f81')
M['fgLime'] = cavity(material('fgLime', '#ddd3bc', 0.8, vary='#d0c6ad', vary_scale=20, bump=0.2, bump_scale=200), 0.02, 0.5)
M['fgPlaster'] = cavity(material('fgPlaster', '#efe2bd', 0.75, vary='#e6d8b2', vary_scale=12, bump=0.05, bump_scale=220), 0.02, 0.55)
M['fgRoof'] = cavity(banded(material('fgRoof', '#9a6c52', 0.55, vary='#8e634b', vary_scale=10, metallic=0.2), 'Z', 0.314 / (0.35 * S), strength=0.3), 0.02, 0.5)
M['fgWood'] = material('fgWood', '#5d4431', 0.8)
M['fgIron'] = material('fgIron', '#25262a', 0.45, metallic=0.5)
M['fgWhite'] = cavity(material('fgWhite', '#f4f2ec', 0.6), 0.02, 0.55)
M['fgShutter'] = material('fgShutter', '#3f6b5a', 0.6)
M['fgGlass'] = material('fgGlass', '#33424f', 0.25)
M['fgShade'] = material('fgShade', '#4a443d', 0.9)
M['fgHull'] = material('fgHull', '#f3f3ef', 0.3, coat=0.6)
M['fgCabin'] = material('fgCabin', '#2f6b8f', 0.5)
M['palm'] = material('fgPalm', '#4f8a3c', 0.8, vary='#457b34', vary_scale=8)
M['trunk'] = material('fgTrunk', '#8a7458', 0.9, vary='#7b664c', vary_scale=10, bump=0.4, bump_scale=150)
M['fgTuft'] = material('fgTuft', '#7fae4e', 0.85, vary='#6f9e44', vary_scale=10, bump=0.4, bump_scale=200)
M['fgTree'] = material('fgTree', '#3f7a38', 0.85, vary='#4a8740', vary_scale=8, bump=0.3, bump_scale=90)
M['fgRockB'] = cavity(material('fgRockB', '#7a7168', 0.9, vary='#6d655c', vary_scale=10, bump=0.6, bump_scale=120), 0.03, 0.5)
HOUSE_WALLS = ['#f2d27a', '#a9c6e8']
for k, w in enumerate(HOUSE_WALLS):
    M[f'fgHouse{k}'] = cavity(material(f'fgHouse{k}', w, 0.75, vary=w, vary_scale=10), 0.02, 0.55)
M['fgHouseRoof'] = banded(material('fgHouseRoof', '#7d8a8f', 0.5, vary='#748186', vary_scale=10, metallic=0.2), 'Z', 0.314 / (0.3 * S), strength=0.3)

M['fgGrass'] = material('fgGrass', '#6f9f45', 0.9, vary='#62923d', vary_scale=7, bump=0.3, bump_scale=200)
M['fgDry'] = material('fgDry', '#9fa062', 0.92, vary='#939457', vary_scale=9, bump=0.3, bump_scale=200)
M['fgCliff'] = cavity(layered('fgCliff', ['#6f675e', '#8a8276', '#7a7268', '#958c80', '#6a635a'], scale=0.314 / (0.7 * S), distortion=1.5, rough=0.9,
                              bump=0.5, bump_scale=120), 0.03, 0.5)
M['fgParade'] = material('fgParade', '#b9ad92', 0.92, vary='#ada185', vary_scale=14, bump=0.4, bump_scale=400)
M['fgPath'] = material('fgPath', '#a9a49a', 0.9, vary='#9f9a90', vary_scale=24, bump=0.2, bump_scale=300)
M['fgQuay'] = ashlar('fgQuay', '#c9c2b2', '#b8b1a1', '#c2bbab', 1.8, 1.0, S)
M['fgSea'] = material('fgSea', '#2f8aa0', 0.08, vary='#3a97ac', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)

HILL = 4.0                                       # the headland's top, kept low
SEAZ = -1.05                                     # the sea
QZ = 0.6                                         # the harbour's quay
MARGIN, SLOPE, QW = 1.2, 2.6, 3.0                # the level ground round the walls, the cliffs, the quay's width
XL, XR, YB = -18.0, 16.0, 3.0                    # the land behind, running back to the town
QX = 14.0                                        # the quay runs along the cliffs' foot past here, on the harbour side
ZG = HILL + 0.3                                  # the fort's parade
ZR = ZG + 3.8                                    # its rampart walk
WALL = 4.0


def bastioned(corners, gorge=5.0, flank=2.4, salient=6.0):
    """A fort's trace: each corner of the curtain turned into a bastion with its two flanks, two faces and point."""
    cx = sum(x for x, _ in corners) / len(corners)
    cy = sum(y for _, y in corners) / len(corners)
    pts = []
    for k, (px, py) in enumerate(corners):
        ax, ay = corners[k - 1]
        bx, by = corners[(k + 1) % len(corners)]
        la, lb = math.hypot(px - ax, py - ay), math.hypot(bx - px, by - py)
        u1, u2 = ((px - ax) / la, (py - ay) / la), ((bx - px) / lb, (by - py) / lb)
        n1, n2 = (u1[1], -u1[0]), (u2[1], -u2[0])
        if n1[0] * (px - cx) + n1[1] * (py - cy) < 0:
            n1, n2 = (-n1[0], -n1[1]), (-n2[0], -n2[1])
        dx, dy = u1[0] - u2[0], u1[1] - u2[1]
        dl = math.hypot(dx, dy)
        p1 = (px - u1[0] * gorge, py - u1[1] * gorge)
        p2 = (px + u2[0] * gorge, py + u2[1] * gorge)
        pts += [p1, (p1[0] + n1[0] * flank, p1[1] + n1[1] * flank), (px + dx / dl * salient, py + dy / dl * salient),
                (p2[0] + n2[0] * flank, p2[1] + n2[1] * flank), p2]
    return pts


CORNERS = [(-14.4, -5.4), (11.7, -8.1), (16.2, 10.8), (-11.7, 13.5)]
OUTER = bastioned(CORNERS)
INNER = offset_outline(CORNERS, -WALL)          # the parade, inside the curtains' rampart
GX, GY = -13.05, 4.05                            # the gate, in the landward curtain
GN = (-0.99, 0.141)
PATH = [(-14.2, 4.2), (-16.0, 6.0), (-16.6, 12.0), (-15.0, 19.0), (-11.0, 30.0)]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def inside(poly, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


SEGS = list(zip(OUTER, OUTER[1:] + OUTER[:1]))


def fort_distance(x, y):
    """Metres from the walls' outer face, less than nothing inside them."""
    best = 1e9
    for (ax, ay), (bx, by) in SEGS:
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return -best if inside(OUTER, x, y) else best


def cliff_distance(x, y):
    """Metres past the headland's level top: round the fort, and the land running back."""
    return min(fort_distance(x, y) - MARGIN, max(XL - x, x - XR, YB - y))


def harbour_side(x, y):
    return x > QX and y > -12.0


def near_path(x, y, w):
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - ax - t * dx, y - ay - t * dy) < w:
            return True
    return False


def g(x, y):
    """Metres over the base: the headland's level top, its cliffs, the quay at their foot, the sea."""
    d = cliff_distance(x, y)
    if d <= 0.0:
        return HILL
    foot = QZ if harbour_side(x, y) else SEAZ
    if d < SLOPE:                                                      # the cliffs: a rock face, a ledge, a lower face
        d += 0.35 * math.sin(0.45 * x + 1.3) * math.sin(0.5 * y) * smooth(d / 0.6) * smooth((SLOPE - d) / 0.6)
        ledge = foot + 0.45 * (HILL - foot)
        if d < 0.9:
            return HILL + (ledge - HILL) * smooth(d / 0.9)
        if d < 1.5:
            return ledge - 0.12 * (d - 0.9) / 0.6
        return ledge - 0.12 + (foot - ledge + 0.12) * smooth((d - 1.5) / (SLOPE - 1.5))
    if harbour_side(x, y) and d < SLOPE + QW:
        return QZ
    return SEAZ


NAMES = ['fgGrass', 'fgDry', 'fgCliff', 'fgParade', 'fgPath', 'fgQuay', 'fgSea']
GRASS, DRY, ROCK, PARADE, PATHM, QUAYM, SEA = range(len(NAMES))


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    zm = z / S
    if zm < SEAZ + 0.05:
        return SEA
    if inside(INNER, mx, my):
        return PARADE
    if near_path(mx, my, 1.3):
        return PATHM
    if harbour_side(mx, my) and zm < QZ + 0.1 and nz > 0.9:
        return QUAYM
    if nz < 0.75:                                                      # the cliffs' faces
        return ROCK
    return DRY if math.sin(mx * 0.23 + 0.7) * math.sin(my * 0.19) > 0.45 else GRASS


land = ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=330, segs=920)
K = Kit(PL)

# ------------------------------------------------------------------ the walls: scarp, cordon, quoins, the parapet and its cannon
K.band('stone', INNER, ZG - 3.0, ZR, WALL)
K.band('walk', INNER, ZR, ZR + 0.08, WALL)
for k in range(0, len(OUTER), 5):                                      # the bastions filled to the rampart walk
    K.solid('stone', OUTER[k:k + 5], ZG - 3.0, ZR - 0.02)
    K.solid('walk', OUTER[k:k + 5], ZR - 0.02, ZR + 0.06)
K.band('lime', OUTER, ZR - 0.9, ZR - 0.6, 0.25)
K.band('stone', OUTER, ZG - 3.0, ZG - 0.6, 0.6)                          # the battered foot
for k, (ax, ay) in enumerate(OUTER):                                   # quoins on the bastions' points and shoulders
    if k % 5 in (1, 2, 3):
        K.box('lime', ax - 0.5, ay - 0.5, ax + 0.5, ay + 0.5, ZG - 3.0, ZR - 0.48)
MER = offset_outline(OUTER, -0.55)
K.band('lime', offset_outline(INNER, -0.04), ZR - 0.25, ZR + 0.16, 0.34)
CAM = (-0.53, -0.85)                                                   # towards the camera
ZW = ZR + 0.06                                                         # the walk's top
for i, ((ax, ay), (bx, by)) in enumerate(zip(MER, MER[1:] + MER[:1])):
    length = math.hypot(bx - ax, by - ay)
    if length < 1.2:
        continue
    a = math.atan2(by - ay, bx - ax)
    n = max(1, round(length / 3.2))
    for k in range(n):                                                 # the merlons, dressed and capped in lime, evenly spaced
        x, y = ax + (bx - ax) * (k + 0.5) / n, ay + (by - ay) * (k + 0.5) / n
        top = ZW + 1.1 + 0.04 * (i % 2)                                # caps meeting at a corner never share a face
        K.turned_box('merlon', x, y, min(1.7, length - 0.3), 1.0, ZW, top, a)
        K.turned_box('lime', x, y, min(1.85, length - 0.1), 1.12, top, top + 0.16, a)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    if not inside(OUTER, (ax + bx) / 2 - nx * 2.0, (ay + by) / 2 - ny * 2.0):
        nx, ny = -nx, -ny
    if nx * CAM[0] + ny * CAM[1] < 0.2:                                # cannon only on the fronts facing the sea
        continue
    for k in range(1, n):                                              # in the embrasures between the merlons
        x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
        if math.hypot(x - GX, y - GY) < 3.0:
            continue
        cx, cy = x - nx * 1.8, y - ny * 1.8
        K.turned_box('wood', cx, cy, 1.2, 2.0, ZW, ZW + 0.65, a)
        for s in (-1, 1):
            cylinder(f'wheel{x:.0f}{y:.0f}{s}', M['fgWood'], 0.42 * S, 0.16 * S, (0, 0, 0), segs=12,
                     matrix=Matrix.Translation(PL.p(cx + s * 0.68 * math.cos(a), cy + s * 0.68 * math.sin(a), ZW + 0.42)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
        bar(f'gun{x:.0f}_{y:.0f}', M['fgIron'], PL.p(cx - nx * 1.1, cy - ny * 1.1, ZW + 0.85), PL.p(cx + nx * 1.9, cy + ny * 1.9, ZW + 1.05), 0.5 * S)

# the gate in the landward curtain: its arch in a lime surround
K.opening('lime', GX, GY, ZG - 0.4, 3.4, 3.6, GN[0], GN[1], 'arch', 0.7)
K.opening('shade', GX, GY, ZG - 0.3, 2.5, 3.0, GN[0], GN[1], 'arch', 0.8)

# ------------------------------------------------------------------ the main building on the parade
BX0, BX1, BY0, BY1 = -7.0, 9.5, 0.0, 6.0
FOOT = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
Z1, Z2 = ZG + 3.6, ZG + 7.0                       # its upper floor and its eaves
K.box('dressed', BX0, BY0, BX1, BY1, ZG - 0.3, Z1)
K.box('plaster', BX0, BY0, BX1, BY1, Z1, Z2)
K.band('lime', FOOT, Z1 - 0.15, Z1 + 0.15, 0.15)
K.band('lime', FOOT, Z2 - 0.3, Z2, 0.22)
for i in range(7):                                                     # the arcade below, the shuttered windows above
    x = BX0 + (BX1 - BX0) * (i + 0.5) / 7
    K.opening('lime', x, BY0, ZG, 1.9, 2.9, 0.0, -1.0, 'arch', 0.3)
    K.opening('shade', x, BY0, ZG, 1.4, 2.6, 0.0, -1.0, 'arch', 0.4)
    K.window(x, BY0, Z1 + 0.7, 1.0, 1.8, 0.0, -1.0, 'rect', frame='white', glass='glass', sill=True, bars=True, depth=0.3)
    for s in (-1, 1):
        K.relief('shutter', x + s * 0.88, BY0, 0.0, -1.0, -0.05, 0.12, [(-0.26, Z1 + 0.7), (0.26, Z1 + 0.7), (0.26, Z1 + 2.5), (-0.26, Z1 + 2.5)])
for y in (1.6, 4.4):                                                   # and on its end towards the gate
    K.opening('lime', BX0, y, ZG, 1.9, 2.9, -1.0, 0.0, 'arch', 0.3)
    K.opening('shade', BX0, y, ZG, 1.4, 2.6, -1.0, 0.0, 'arch', 0.4)
    K.window(BX0, y, Z1 + 0.7, 1.0, 1.8, -1.0, 0.0, 'rect', frame='white', glass='glass', sill=True, bars=True, depth=0.3)
K.hip('roof', BX0, BY0, BX1, BY1, Z2, 2.8, over=0.6)
for x in (-2.5, 5.0):                                                  # its chimneys
    K.box('dressed', x - 0.4, 3.1, x + 0.4, 3.9, Z2 + 1.5, Z2 + 3.6)
    K.box('lime', x - 0.5, 3.0, x + 0.5, 4.0, Z2 + 3.6, Z2 + 3.85)

# ------------------------------------------------------------------ below: rocks at the cliffs' foot, the quay, boats and palms
counts = {'rockB': 0, 'tree': 0, 'tuft': 0}
for _ in range(6000):                                                  # rocks at the foot, scrub on the ledge, tufts along the edge
    x, y = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy
    if PL.r(x, y) > PL.reach - 1.0 or harbour_side(x, y) or near_path(x, y, 1.6):
        continue
    d = cliff_distance(x, y)
    if SLOPE - 0.1 < d < SLOPE + 0.8 and counts['rockB'] < 55:
        counts['rockB'] += 1
        K.blob('rockB', x, y, SEAZ, rng.uniform(0.5, 0.9), 0.6)
    elif 0.95 < d < 1.45 and counts['tree'] < 45:
        counts['tree'] += 1
        K.blob('tree', x, y, g(x, y) + 0.25, rng.uniform(0.4, 0.7), 0.75)
    elif -MARGIN + 0.5 < d < -0.15 and fort_distance(x, y) > 0.6 and counts['tuft'] < 60:
        counts['tuft'] += 1
        K.blob('tuft', x, y, HILL + 0.1, rng.uniform(0.22, 0.34), 0.8)

def boat(x, y, a, length):
    """A fishing boat moored off the quay: its white hull, pointed at the bow, and a little blue cabin."""
    ca, sa = math.cos(a), math.sin(a)
    hw = length * 0.18

    def T(u, v):
        return x + u * ca - v * sa, y + u * sa + v * ca
    bm = K.bm('hull')
    top = [T(-length / 2, -hw), T(length * 0.2, -hw), T(length / 2, 0.0), T(length * 0.2, hw), T(-length / 2, hw)]
    keel = [T(-length / 2 + 0.3, -hw * 0.6), T(length * 0.2, -hw * 0.6), T(length / 2 - 0.4, 0.0), T(length * 0.2, hw * 0.6), T(-length / 2 + 0.3, hw * 0.6)]
    add_prism(bm, [bm.verts.new(PL.p(px, py, SEAZ + 0.8)) for px, py in top], [bm.verts.new(PL.p(px, py, SEAZ - 0.4)) for px, py in keel])
    cx, cy = T(-length * 0.15, 0.0)
    K.turned_box('cabin', cx, cy, length * 0.3, hw * 1.3, SEAZ + 0.75, SEAZ + 1.9, a)


for x, y, a in ((22.6, 0.0, 1.5), (23.4, 7.5, 1.62)):
    boat(x, y, a, 6.0)
for k, (x, y) in enumerate(((19.2, -0.5), (20.0, 6.5))):
    K.palm(x, y, 7.0 + rng.uniform(0, 1.5), z=g(x, y) - 0.2, name=f'palm{k}')


def house(k, x0, y0, x1, y1):
    """A small house on the land behind, of painted boards under a hipped iron roof."""
    z = g((x0 + x1) / 2, (y0 + y1) / 2)
    K.box(f'house{k}', x0, y0, x1, y1, z - 0.5, z + 3.2)
    for x in (x0 + 1.2, x1 - 1.2):
        K.window(x, y0, z + 0.8, 0.9, 1.5, 0.0, -1.0, 'rect', frame='white', glass='glass', sill=False, bars=False, depth=0.2)
    K.hip('houseRoof', x0, y0, x1, y1, z + 3.2, 1.8, over=0.4)


house(0, -8.0, 19.0, -4.0, 22.5)
house(1, 5.0, 18.5, 9.0, 22.0)
for x, y in ((-12.5, 22.0), (0.5, 21.5), (12.0, 19.5), (-2.0, 25.0)):
    if PL.r(x, y) < PL.reach - 2.5:
        K.blob('tree', x, y, g(x, y) + 2.4, 2.2, 0.9)

K.people([(rng.uniform(-5.0, 8.0), rng.uniform(-1.8, -0.8), ZG) for _ in range(4)] + [(-10.0, -2.6, ZW), (8.0, -4.2, ZW)] +
         [(-16.2, 9.0, HILL), (19.8, 2.0, QZ), (20.4, 9.0, QZ)], PL.people_scale(), seed=1705)
K.build({'stone': M['fgStone'], 'dressed': M['fgDressed'], 'lime': M['fgLime'], 'plaster': M['fgPlaster'], 'roof': M['fgRoof'], 'wood': M['fgWood'],
         'shade': M['fgShade'], 'glass': M['fgGlass'], 'white': M['fgWhite'], 'shutter': M['fgShutter'], 'rockB': M['fgRockB'], 'merlon': M['fgMerlon'], 'walk': M['fgWalk'], 'tuft': M['fgTuft'], 'palm': M['palm'],
         'hull': M['fgHull'], 'cabin': M['fgCabin'], 'tree': M['fgTree'], 'house0': M['fgHouse0'], 'house1': M['fgHouse1'], 'houseRoof': M['fgHouseRoof']})
render('fort-george')

# Çatalhöyük in the high-quality look (hq.py, parts.py), laid out in metres: the Neolithic town on top of
# its mound in the Konya plain, its mud-brick houses packed wall to wall with no streets between, each in
# its own shade of mud or white plaster, their flat roofs stepping up and down as each was built on the
# one before; every roof with its hatch and a wooden ladder standing out of it, clay ovens, firewood and
# people up on the roofs, little vents high in the outer walls. At the back left the dig: the rooms laid
# bare in a trench, their broken wall stumps and pale plastered floors, a row of plastered bull's horns on
# a bench, under the long shelter roof of the South Area on its steel columns and trusses, a timber
# walkway with its railing along the trench for visitors. Round the mound the dry plain with its shrubs
# and the paths up to the site. The ground is one piece with the base, cut straight at its edge.
# Run: blender -b --factory-startup -P catalhoyuk.py -- catalhoyuk-1024.png 1024 catalhoyuk.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.046, origin=(-1.0, 2.0))
S = PL.S
rng = random.Random(7400)

M['chMudA'] = material('chMudA', '#c39a6a', 0.9, vary='#b88f60', vary_scale=18, bump=0.35, bump_scale=260)
M['chMudB'] = material('chMudB', '#b0855a', 0.9, vary='#a57a50', vary_scale=18, bump=0.35, bump_scale=260)
M['chMudC'] = material('chMudC', '#cfab7c', 0.9, vary='#c49f70', vary_scale=18, bump=0.35, bump_scale=260)
M['chPlaster'] = material('chPlaster', '#e6dac0', 0.9, vary='#dccfb3', vary_scale=18, bump=0.25, bump_scale=260)
M['chDark'] = material('chDark', '#2e241c', 0.9)
M['chWood'] = material('chWood', '#7a5a3a', 0.8, vary='#6a4c30', vary_scale=40)
M['chSteel'] = material('chSteel', '#6f777e', 0.45, metallic=0.4)
M['chRoof'] = banded(material('chRoof', '#d9dcdf', 0.5, vary='#cfd3d6', vary_scale=10, bump=0.05, bump_scale=100), 'X', 10.3, strength=0.3)
M['chHorn'] = material('chHorn', '#efe6d2', 0.6)
M['chPlain'] = material('chPlain', '#b8ad6e', 0.95, vary='#a89f62', vary_scale=10, bump=0.35, bump_scale=200)
M['chMound'] = material('chMound', '#c4ad80', 0.95, vary='#b9a274', vary_scale=14, bump=0.4, bump_scale=260)
M['chPath'] = material('chPath', '#dccdaa', 0.9, vary='#d2c29e', vary_scale=200, bump=0.3, bump_scale=600)
M['chFloor'] = material('chFloor', '#e2d6bc', 0.9, vary='#d6c9ad', vary_scale=30, bump=0.2, bump_scale=300)
M['chShrub'] = material('chShrub', '#7d8a46', 0.9, vary='#8b9850', vary_scale=12, bump=0.5, bump_scale=140)

HT = 2.2                                                    # the mound's top
XE = [-22.0, -16.5, -11.5, -6.0, -0.8, 4.5, 9.6, 15.0, 20.5]
YE = [-20.0, -14.6, -9.2, -4.0, 1.2, 6.5, 11.8, 17.0, 22.5]
GONE = {(0, 0), (1, 0), (0, 1), (7, 0), (6, 0), (7, 1), (7, 7), (6, 7)}  # the corners, so the town's edge is ragged
DIG = {(i, j) for i in range(5) for j in range(5, 8)}       # the rooms laid bare under the shelter
TX0, TY0, TX1, TY1, FLOOR = -22.5, 6.5, 4.5, 23.0, -1.4     # the trench and its floor below the mound's top
PATHS = ([(6.0, -40.0), (4.0, -28.0), (2.0, -22.0)], [(-30.0, -22.0), (-27.5, -4.0), (-24.5, 6.0), (-23.6, 14.0)])


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def from_rect(X, Y, x0, y0, x1, y1, r=0.0):
    """Signed distance from a rectangle with corners rounded by r (negative inside)."""
    qx, qy = abs(X - (x0 + x1) / 2) - (x1 - x0) / 2 + r, abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


def to_segment(x, y, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)


def ground(X, Y):
    mound = HT * (1.0 - sst(1.0, 10.0, from_rect(X, Y, -24.0, -21.0, 22.0, 24.0, 7.0)))
    trench = -FLOOR * (1.0 - sst(-0.5, 0.0, from_rect(X, Y, TX0, TY0, TX1, TY1)))
    return mound - trench


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if from_rect(X, Y, TX0, TY0, TX1, TY1) < -0.3:
        return 3
    if any(to_segment(X, Y, a, b) < 1.6 for pts in PATHS for a, b in zip(pts, pts[1:])):
        return 2
    if from_rect(X, Y, -24.0, -21.0, 22.0, 24.0, 7.0) < 4.0:
        return 1
    return 0


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['chPlain'], M['chMound'], M['chPath'], M['chFloor']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the houses, on the mound's top (lifted onto it below)
LEVELS = (2.8, 3.1, 3.5, 3.9, 4.4, 5.0)
ROLES = ('mudA', 'mudA', 'mudB', 'mudC', 'plaster')
TOPS = {}
for j in range(8):
    for i in range(8):
        if (i, j) in GONE or (i, j) in DIG:
            continue
        h = rng.choice(LEVELS)
        for near in ((i - 1, j), (i, j - 1)):
            if near in TOPS and abs(TOPS[near] - h) < 0.15:
                h += 0.3
        TOPS[(i, j)] = h


def top_of(cell):
    """A neighbour's roof, the trench's floor for a dug room, 0 (the mound) where there is no house."""
    if cell in TOPS:
        return TOPS[cell]
    if cell in DIG:
        return FLOOR
    return 0.0


SPOTS = []
for (i, j), h in TOPS.items():
    x0, x1, y0, y1 = XE[i], XE[i + 1], YE[j], YE[j + 1]
    K.box(rng.choice(ROLES), x0, y0, x1, y1, -2.5, h)
    hx, hy = x0 + 1.4 + rng.uniform(0.0, 0.8), y0 + 1.4 + rng.uniform(0.0, 0.8)           # the hatch, on the roof's south side
    K.box('dark', hx - 0.45, hy - 0.55, hx + 0.45, hy + 0.55, h - 0.3, h + 0.03)
    K.box('wood', hx - 0.6, hy - 0.7, hx + 0.6, hy - 0.55, h, h + 0.1)
    K.box('wood', hx - 0.6, hy + 0.55, hx + 0.6, hy + 0.7, h, h + 0.1)
    for sx in (-0.26, 0.26):                                                                  # the ladder, leaning out of it
        bar(f'ladder{i}{j}{sx}', M['chWood'], PL.p(hx + sx, hy + 0.25, h - 0.3), PL.p(hx + sx, hy - 0.3, h + 1.9), 0.06 * S)
    for t in (0.3, 0.48, 0.66, 0.84):
        y, z = hy + 0.25 - 0.55 * t, h - 0.3 + 2.2 * t
        K.box('wood', hx - 0.26, y - 0.04, hx + 0.26, y + 0.04, z - 0.04, z + 0.04)
    if rng.random() < 0.45:                                                                   # a clay oven
        ox, oy = x1 - 1.3, y0 + 1.4
        K.blob('mudC', ox, oy, h + 0.15, 0.75, 0.65)
        K.box('dark', ox - 0.22, oy - 0.8, ox + 0.22, oy - 0.6, h + 0.05, h + 0.4)
    if rng.random() < 0.3:                                                                    # a pile of firewood
        K.box('wood', x1 - 2.2, y1 - 1.4, x1 - 0.8, y1 - 0.7, h, h + 0.45)
    if rng.random() < 0.18:
        SPOTS.append((x0 + (x1 - x0) * 0.62, y0 + (y1 - y0) * 0.6, h))
    for (nx, ny), cell, (px, py) in (((0.0, -1.0), (i, j - 1), ((x0 + x1) / 2, y0)), ((-1.0, 0.0), (i - 1, j), (x0, (y0 + y1) / 2)),
                                     ((0.0, 1.0), (i, j + 1), ((x0 + x1) / 2, y1)), ((1.0, 0.0), (i + 1, j), (x1, (y0 + y1) / 2))):
        if h - top_of(cell) > 1.3:                                                            # a little vent high in an outer wall
            K.opening('dark', px, py, h - 0.85, 0.55, 0.32, nx, ny, 'rect', 0.12)

# ------------------------------------------------------------------ the dig: wall stumps, plastered floors, the bull's horns
EDGES = set()
for i, j in DIG:
    EDGES |= {('x', i, j), ('x', i + 1, j), ('y', i, j), ('y', i, j + 1)}
for kind, i, j in sorted(EDGES):
    top = FLOOR + rng.uniform(0.4, 1.7)
    if kind == 'x':
        K.box(rng.choice(ROLES), XE[i] - 0.3, YE[j] + 0.3, XE[i] + 0.3, YE[j + 1] - 0.3, FLOOR - 0.3, top)
    else:
        K.box(rng.choice(ROLES), XE[i] + 0.3, YE[j] - 0.3, XE[i + 1] - 0.3, YE[j] + 0.3, FLOOR - 0.3, top)
for i, j in sorted(DIG):                                                                       # a hearth or a bin in some rooms
    if rng.random() < 0.5:
        K.box('plaster', XE[i] + 1.2, YE[j] + 1.2, XE[i] + 2.6, YE[j] + 2.2, FLOOR - 0.1, FLOOR + 0.35)
K.box('plaster', -16.8, 7.2, -16.2, 11.2, FLOOR - 0.3, FLOOR + 2.3)                             # the plastered wall with the horns
K.box('plaster', -17.25, 7.6, -16.7, 10.8, FLOOR - 0.1, FLOOR + 0.6)                            # the bench below them
for k, y in enumerate((8.0, 9.2, 10.4)):
    K.blob('horn', -17.0, y, FLOOR + 1.25, 0.42, 1.25)
    for side in (-1.0, 1.0):
        tube(f'horn{k}{side}', M['chHorn'], [PL.p(-17.1, y + side * 0.3, FLOOR + 1.45), PL.p(-17.35, y + side * 0.75, FLOOR + 1.75),
                                            PL.p(-17.4, y + side * 0.8, FLOOR + 2.25)], 0.09 * S)

# ------------------------------------------------------------------ the shelter over the dig
COLS_X = (-22.0, -15.5, -9.0, -2.5, 4.0)
for x in COLS_X:
    for y in (7.0, 22.6):
        K.box('steel', x - 0.18, y - 0.18, x + 0.18, y + 0.18, FLOOR - 0.2, 9.35)
    bar(f'trussChord{x}', M['chSteel'], PL.p(x, 6.2, 9.3), PL.p(x, 23.4, 9.3), 0.12 * S)
    for y0, z0, y1, z1 in ((6.2, 9.3, 14.8, 10.85), (23.4, 9.3, 14.8, 10.85), (10.5, 9.3, 10.5, 10.1), (19.1, 9.3, 19.1, 10.1), (14.8, 9.3, 14.8, 10.85),
                           (10.5, 10.1, 14.8, 9.3), (19.1, 10.1, 14.8, 9.3)):
        bar(f'truss{x}{y0}{y1}', M['chSteel'], PL.p(x, y0, z0), PL.p(x, y1, z1), 0.08 * S)
for x in (-22.0, 4.0):
    K.box('steel', x - 0.18, 14.6, x + 0.18, 15.0, FLOOR - 0.2, 9.35)
for y in (7.0, 22.6):
    bar(f'eaveBeam{y}', M['chSteel'], PL.p(-23.6, y, 9.25), PL.p(5.6, y, 9.25), 0.14 * S)
K.prism_x('roof', -23.6, 5.6, [(5.6, 9.45), (14.8, 11.05), (24.0, 9.45), (24.0, 9.7), (14.8, 11.3), (5.6, 9.7)])

# the visitors' walkway along the trench's left side, with its railing
K.box('wood', -24.4, 6.0, -22.6, 22.8, -0.3, 0.15)
for k in range(9):
    y = 6.3 + 2.05 * k
    K.box('steel', -22.75, y - 0.04, -22.67, y + 0.04, 0.15, 1.15)
K.box('steel', -22.77, 6.3, -22.65, 22.7, 1.1, 1.18)
SPOTS += [(-23.5, 9.0, 0.15), (-23.4, 13.5, 0.15), (-23.6, 18.0, 0.15), (-12.0, 12.5, FLOOR), (-4.0, 17.0, FLOOR)]
K.people(SPOTS, PL.people_scale(), seed=7401)
K.build({'mudA': M['chMudA'], 'mudB': M['chMudB'], 'mudC': M['chMudC'], 'plaster': M['chPlaster'], 'dark': M['chDark'], 'wood': M['chWood'],
         'steel': M['chSteel'], 'roof': M['chRoof'], 'horn': M['chHorn']}, name='town')
LIFT = Matrix.Translation((0.0, 0.0, HT * S))
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = LIFT @ ob.matrix_world

# ------------------------------------------------------------------ the plain: shrubs, visitors on the paths
K2 = Kit(PL)
for k in range(40):
    a = 2 * math.pi * k / 40 + rng.uniform(-0.05, 0.05)
    r = rng.uniform(25.0, 30.0)
    x, y = PL.ox + r * math.cos(a), PL.oy + r * math.sin(a)
    clear = from_rect(x, y, -24.6, -21.5, 22.0, 24.5) > 1.2
    if clear and all(to_segment(x, y, p, q) > 3.0 for pts in PATHS for p, q in zip(pts, pts[1:])):
        for b in range(3):
            K2.blob('shrub', x + 0.9 * math.cos(b * 2.1 + k), y + 0.9 * math.sin(b * 2.1 + k), ground(x, y) + 0.3, 0.9, 0.7)
K2.people([(4.4, -28.5, ground(4.4, -28.5)), (2.8, -24.0, ground(2.8, -24.0)), (-28.0, -12.0, ground(-28.0, -12.0))], PL.people_scale(), seed=7402)
K2.build({'shrub': M['chShrub']}, name='plain')

# turned so the town's south and west sides and the open side of the dig face the camera
R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('catalhoyuk')

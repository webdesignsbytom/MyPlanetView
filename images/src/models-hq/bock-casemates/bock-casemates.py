# The Bock Casemates in the high-quality look (hq.py, parts.py), laid out in metres: the Bock promontory
# in Luxembourg City, its sandstone cliff drawn lower than it is. The fortress walls of grey-ochre
# ashlar built against the cliff in stretches between the bare rock, battered at their feet, pierced
# with the casemates' openings in rows, square and arched, in sandstone frames, a cordon and the
# parapet with its embrasures along the top; the Hollow Tooth, the broken corner of the castle's
# tower at the tip; the castle's footings in the grass on top and the casemates' entrance lodge. At the
# town end the Castle Bridge over the cutting of the Montée de Clausen, its two arches one over the
# other, its parapets and lamps, the road climbing beneath it between retaining walls. Below, the
# scree and the meadow, the path along the Alzette, trees by the water, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bock-casemates.py -- bock-casemates-1024.png 1024 bock-casemates.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(963)
PL = Plan(0.028, origin=(0.0, -6.0))
S = PL.S

M['bkWall'] = cavity(ashlar('bkWall', '#b4ab96', '#8e8673', '#a9a08a', 1.1, 0.5, S), 0.025, 0.45)
M['bkTrim'] = cavity(material('bkTrim', '#d6c7a3', 0.7, vary='#cbbb95', vary_scale=14, bump=0.06, bump_scale=220), 0.02, 0.55)
M['bkRock'] = cavity(layered('bkRock', ['#c6a368', '#b38f58', '#d2b07a', '#a4824e', '#bf9a62'], scale=45.0, distortion=1.8, rough=0.9, bump=0.7, bump_scale=60),
                     0.04, 0.4)
M['bkScree'] = material('bkScree', '#8f9a5a', 0.95, vary='#7f8a4e', vary_scale=8, bump=0.5, bump_scale=160)
M['bkGrass'] = material('bkGrass', '#72a44a', 0.9, vary='#649640', vary_scale=12, bump=0.3, bump_scale=200)
M['bkPath'] = material('bkPath', '#d2c6ab', 0.95, vary='#c6b99d', vary_scale=50, bump=0.3, bump_scale=300)
M['bkRoad'] = material('bkRoad', '#69686a', 0.8, vary='#605f62', vary_scale=40)
M['bkWater'] = material('bkWater', '#3f7f95', 0.06, vary='#4a8ca2', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['bkShade'] = material('bkShade', '#2f2a24', 0.9)
M['bkDark'] = material('bkDark', '#26231f', 0.9)
M['bkDoor'] = material('bkDoor', '#5b3b24', 0.7, vary='#4c311e', vary_scale=30)
M['bkSlate'] = cavity(banded(material('bkSlate', '#4d5765', 0.6, vary='#444e5b', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.3 * S), strength=0.3),
                      0.02, 0.5)
M['bkIron'] = material('bkIron', '#2e3134', 0.5, metallic=0.6)
M['bkLampGlass'] = material('bkLampGlass', '#f4e7c4', 0.3)

H = 22.0                                  # the Bock's top, drawn lower than it is
FOOT = 1.2                                # the meadow at its foot
WL = 0.0                                  # the Alzette
CUT0, CUT1 = -36.0, -26.0                 # the cutting of the Montée de Clausen
PROM = [(-90.0, -11.0), (-46.0, -11.6), (-40.0, -12.0), (-15.0, -14.0), (5.0, -13.0), (20.0, -10.0), (30.0, -4.5), (34.5, 2.5), (31.0, 10.0), (20.0, 14.0), (0.0, 15.0),
        (-40.0, 15.0), (-90.0, 14.0)]
RIVER = -33.0                             # the river's near bank, in front


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def inside(poly, x, y):
    c = False
    for k in range(len(poly)):
        (x1, y1), (x2, y2) = poly[k - 1], poly[k]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def edge_distance(poly, x, y):
    best = 1e9
    for k in range(len(poly)):
        (x1, y1), (x2, y2) = poly[k - 1], poly[k]
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - x1 - dx * t, y - y1 - dy * t))
    return best


def cliff(d):
    """The ground d metres out from the Bock's edge: the sheer cliff, then the scree to the meadow."""
    if d < 2.5:
        return H - 13.0 * d / 2.5
    return FOOT + (H - 13.0 - FOOT) * (1.0 - ease((d - 2.5) / 12.0))


def road(y):
    """The Montée de Clausen climbing through the cutting from the valley."""
    return FOOT + (H - 11.0 - FOOT) * ease((y + 26.0) / 40.0)


def rock(x, y):
    return H if inside(PROM, x, y) else cliff(edge_distance(PROM, x, y))


def gh(x, y):
    h = rock(x, y)
    if CUT0 < x < CUT1:
        h = min(h, max(road(y), FOOT))
    if y < RIVER - 2.0 - 0.06 * x:
        h = min(h, FOOT - 2.4 * ease((RIVER - 2.0 - 0.06 * x - y) / 3.0))
    return max(h, WL)


# ------------------------------------------------------------------ the ground: the Bock, its cliff and scree, the meadow, the Alzette
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    zz = z / S
    if zz < WL + 0.03:
        return 4
    if CUT0 + 0.8 < X < CUT1 - 0.8 and zz < H - 2.0:
        return 5
    if zz > H - 0.05:
        return 1 if abs(Y - 1.0 - 0.1 * X) < 1.6 and X > CUT1 else 0
    if nz < 0.6:
        return 2
    if zz < FOOT + 0.3 and RIVER - 1.0 - 0.06 * X < Y < RIVER + 2.2 - 0.06 * X:
        return 1
    return 3 if zz > FOOT + 0.3 else 0


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['bkGrass'], M['bkPath'], M['bkRock'], M['bkScree'], M['bkWater'], M['bkRoad']], pick,
                   rings=380, segs=1100)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the fortress walls against the cliff, with the casemates' openings
def wall_stretch(ax, ay, bx, by, top, rows):
    """A stretch of wall built against the cliff from a to b (the Bock's edge, its outside to the right):
    battered at its foot, its face upright above, openings in rows, a cordon, the parapet and embrasures."""
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    if not inside(PROM, (ax + bx) / 2 - nx, (ay + by) / 2 - ny):
        nx, ny = -nx, -ny
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    K.side_prism('wall', cx, cy, nx, ny, length, [(-0.8, H - 14.0), (3.0, H - 14.0), (1.4, H - 11.6), (1.4, top), (-0.8, top)])
    K.side_prism('trim', cx, cy, nx, ny, length + 0.1, [(1.3, top - 2.8), (1.65, top - 2.65), (1.75, top - 2.4), (1.65, top - 2.15), (1.3, top - 2.0)])
    K.side_prism('wall', cx, cy, nx, ny, length, [(-0.4, top - 0.1), (1.45, top - 0.1), (1.45, top + 1.3), (-0.4, top + 1.3)])
    K.side_prism('trim', cx, cy, nx, ny, length + 0.1, [(-0.5, top + 1.3), (1.55, top + 1.3), (1.55, top + 1.5), (-0.5, top + 1.5)])
    tx, ty = (bx - ax) / length, (by - ay) / length
    n = max(1, int(length / 3.2))
    for k in range(n):
        u = length * (k + 0.5) / n
        px, py = ax + tx * u + nx * 1.4, ay + ty * u + ny * 1.4
        for z in rows:
            if rng.random() < 0.3:
                continue
            arched = rng.random() < 0.35
            K.opening('trim', px, py, z - 0.2, 1.45, 1.9 if arched else 1.6, nx, ny, 'round' if arched else 'rect', 0.3)
            K.opening('shade', px, py, z, 0.95, 1.5 if arched else 1.2, nx, ny, 'round' if arched else 'rect', 0.45)
        if k % 2 == 0:
            K.opening('shade', px, py, top + 0.35, 0.7, 0.7, nx, ny, 'rect', 0.4)


def rock_openings(ax, ay, bx, by, rows):
    """The casemates' openings cut straight into the bare cliff from a to b, each set into the rock's face."""
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    if not inside(PROM, (ax + bx) / 2 - nx, (ay + by) / 2 - ny):
        nx, ny = -nx, -ny
    n = max(1, int(length / 3.4))
    for k in range(n):
        u = (k + 0.5) / n
        for z in rows:
            if rng.random() < 0.25:
                continue
            d = 2.5 * (H - z - 0.65) / 13.0
            K.opening('shade', ax + (bx - ax) * u + nx * d, ay + (by - ay) * u + ny * d, z, 1.0, 1.3, nx, ny, 'round' if rng.random() < 0.4 else 'rect', 0.7)


FRONT = [p for p in PROM if -60.0 < p[0] and p[1] < 9.0]
for k, ((ax, ay), (bx, by)) in enumerate(zip(FRONT, FRONT[1:])):
    length = math.hypot(bx - ax, by - ay)
    pieces = max(1, int(length / 7.5))
    for j in range(pieces):
        t0, t1 = j / pieces, (j + 1) / pieces
        pa = (ax + (bx - ax) * t0, ay + (by - ay) * t0)
        pb = (ax + (bx - ax) * t1, ay + (by - ay) * t1)
        mid_x = (pa[0] + pb[0]) / 2
        if CUT0 - 1.5 < mid_x < CUT1 + 1.5 or PL.r(*pa) > PL.reach - 6.0 or PL.r(*pb) > PL.reach - 6.0:
            continue
        if (k + j) % 5 == 4:
            rock_openings(pa[0], pa[1], pb[0], pb[1], (H - 10.0, H - 6.5, H - 3.0))
            continue
        top = H + rng.choice((0.8, 1.6, 2.4))
        wall_stretch(pa[0], pa[1], pb[0], pb[1], top, (H - 10.4, H - 6.8, H - 3.2))

# ------------------------------------------------------------------ the Hollow Tooth, the castle's footings, the casemates' lodge
TX, TY = 27.0, 2.0
K.solid('wall', [(TX - 2.4, TY - 2.4), (TX + 2.4, TY - 2.4), (TX + 2.4, TY - 1.1), (TX - 1.1, TY - 1.1), (TX - 1.1, TY + 2.4), (TX - 2.4, TY + 2.4)], H - 0.5, H + 14.0)
K.solid('wall', [(TX - 2.4, TY - 2.4), (TX + 0.6, TY - 2.4), (TX + 0.6, TY - 1.1), (TX - 1.1, TY - 1.1), (TX - 1.1, TY + 0.8), (TX - 2.4, TY + 0.8)], H + 13.9, H + 17.5)
K.solid('wall', [(TX - 2.4, TY - 2.4), (TX - 1.4, TY - 2.4), (TX - 1.4, TY - 1.1), (TX - 1.1, TY - 1.1), (TX - 1.1, TY - 0.6), (TX - 2.4, TY - 0.6)], H + 17.4, H + 19.6)
K.band('trim', [(TX - 2.4, TY - 2.4), (TX + 2.4, TY - 2.4), (TX + 2.4, TY - 1.1), (TX - 1.1, TY - 1.1), (TX - 1.1, TY + 2.4), (TX - 2.4, TY + 2.4)], H - 0.5, H + 0.6, 0.25)
for z in (H + 3.5, H + 8.5, H + 13.0):
    K.opening('shade', TX, TY - 2.4, z, 0.35, 1.5, 0.0, -1.0, 'rect', 0.3)
    K.opening('shade', TX - 2.4, TY + 0.8, z + 1.2, 0.35, 1.5, -1.0, 0.0, 'rect', 0.3)
for x0, y0, x1, y1, h in ((-8.0, -6.0, 6.0, -5.0, 1.1), (-8.0, -6.0, -7.0, 6.0, 0.8), (6.0, -6.0, 7.0, 4.0, 1.4), (12.0, 3.0, 22.0, 4.0, 0.9), (12.0, -8.0, 13.0, 3.0, 0.7)):
    K.box('wall', x0, y0, x1, y1, H - 0.4, H + h)
LX, LY = -19.0, 4.0                                                        # the lodge at the casemates' entrance
K.box('wall', LX - 3.5, LY - 2.5, LX + 3.5, LY + 2.5, H - 0.4, H + 3.6)
K.band('trim', [(LX - 3.5, LY - 2.5), (LX + 3.5, LY - 2.5), (LX + 3.5, LY + 2.5), (LX - 3.5, LY + 2.5)], H + 3.3, H + 3.7, 0.25)
K.hip('slate', LX - 3.5, LY - 2.5, LX + 3.5, LY + 2.5, H + 3.6, 2.4, over=0.4)
K.portal(LX, LY - 2.5, H, 1.4, 2.5, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='wall', door='door', step=0.35)
for x in (LX - 2.2, LX + 2.2):
    K.window(x, LY - 2.5, H + 1.0, 0.8, 1.3, 0.0, -1.0, shape='rect', frame='trim', glass='dark', sill=True, bars=True, depth=0.25)

# ------------------------------------------------------------------ the cutting, its retaining walls and the Castle Bridge
for xc in (CUT0, CUT1):                                                    # stepping down with the ground beside them
    for k in range(42):
        y = -27.0 + k
        top = max(rock(xc + dx, yy) for dx in (-0.9, 0.9) for yy in (y, y + 1.0)) + 0.6
        if top - 0.6 > FOOT + 0.2 and y < 15.5:
            K.box('wall', xc - 0.7, y, xc + 0.7, y + 1.02, FOOT - 0.5, top)
            K.box('trim', xc - 0.85, y, xc + 0.85, y + 1.02, top, top + 0.3)
BY0, BY1 = -2.5, 3.5                                                       # the bridge's width
ZB = road((BY0 + BY1) / 2)
K.box('wall', CUT0 + 0.5, BY0, CUT1 - 0.5, BY1, ZB - 0.5, H + 0.4)
for y, ny in ((BY0, -1.0), (BY1, 1.0)):
    K.opening('trim', (CUT0 + CUT1) / 2, y, ZB - 0.2, 7.0, 8.6, 0.0, ny, 'round', 0.3)
    K.opening('shade', (CUT0 + CUT1) / 2, y, ZB - 0.2, 6.0, 8.0, 0.0, ny, 'round', 0.6)
    K.opening('trim', (CUT0 + CUT1) / 2, y, ZB + 9.4, 5.2, 6.0, 0.0, ny, 'round', 0.3)
    K.opening('shade', (CUT0 + CUT1) / 2, y, ZB + 9.6, 4.3, 5.5, 0.0, ny, 'round', 0.6)
    K.side_prism('trim', (CUT0 + CUT1) / 2, y, 0.0, ny, CUT1 - CUT0 - 1.0, [(-0.2, ZB + 8.7), (0.3, ZB + 8.7), (0.3, ZB + 9.1), (-0.2, ZB + 9.1)])
for y in (BY0 + 0.25, BY1 - 0.25):
    K.box('wall', CUT0 - 0.8, y - 0.25, CUT1 + 0.8, y + 0.25, H - 0.2, H + 1.5)
    K.box('trim', CUT0 - 0.9, y - 0.35, CUT1 + 0.9, y + 0.35, H + 1.5, H + 1.7)
for x in (CUT0 + 1.2, CUT1 - 1.2):
    K.lamp(x, BY0 + 0.25, H + 1.7 + 3.4, 'iron')

# ------------------------------------------------------------------ trees by the river and on the town side, people
k = 0
for x in range(-46, 50, 9):
    y = RIVER + 3.2 - 0.06 * x + rng.uniform(-0.5, 0.8)
    if PL.r(x, y) > PL.reach - 4.0 or CUT0 - 3.0 < x < CUT1 + 3.0:
        continue
    c = PL.p(x, y, FOOT - 0.2)
    tree(f'riverTree{k}', c.x, c.y, h=rng.uniform(7.0, 9.0) * S, r=rng.uniform(2.6, 3.2) * S, mat=rng.choice(('leaf', 'leafDark')), z=c.z)
    k += 1
for j, (x, y) in enumerate(((-48.0, 4.0), (-44.0, 10.0), (-50.0, -4.0), (-2.0, 9.0), (8.0, 10.5))):
    if PL.r(x, y) < PL.reach - 4.0:
        c = PL.p(x, y, H)
        tree(f'topTree{j}', c.x, c.y, h=7.0 * S, r=2.8 * S, mat='leaf', z=c.z)
for _ in range(260):                                                        # bushes on the scree under the cliff
    x, y = rng.uniform(-46.0, 36.0), rng.uniform(-28.0, -8.0)
    d = edge_distance(PROM, x, y)
    if inside(PROM, x, y) or not 3.2 < d < 12.0 or CUT0 - 2.0 < x < CUT1 + 2.0 or PL.r(x, y) > PL.reach - 3.0:
        continue
    K.blob('bush', x, y, gh(x, y) + 0.2, rng.uniform(0.7, 1.4), 0.8)
spots = [(rng.uniform(-14.0, 24.0), rng.uniform(-4.0, 6.0), H) for _ in range(10)] + [(rng.uniform(CUT0 + 1.0, CUT1 - 1.0), rng.uniform(BY0 + 0.8, BY1 - 0.8), H + 0.4)
                                                                                      for _ in range(3)] + \
        [(x, RIVER + 1.0 - 0.06 * x, FOOT) for x in (-20.0, -6.0, 3.0, 16.0, 28.0)]
K.people([s for s in spots if math.hypot(s[0] - TX, s[1] - TY) > 3.5 and math.hypot(s[0] - LX, s[1] - LY) > 4.0], PL.people_scale(), seed=963)
K.build({'wall': M['bkWall'], 'trim': M['bkTrim'], 'shade': M['bkShade'], 'dark': M['bkDark'], 'door': M['bkDoor'], 'slate': M['bkSlate'], 'iron': M['bkIron'],
         'lampGlass': M['bkLampGlass'], 'bush': M['leafDark']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('bock-casemates')

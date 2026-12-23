# Choirokoitia, the Neolithic village on its hillside in the south of Cyprus, in the high-quality look
# (hq.py, parts.py), laid out in metres: front and centre, at the foot of the slope, the five round
# houses rebuilt round their little yard, on stone footings and plastered in mud above, with flat roofs
# of mud on beams whose ends stand out, low doorways, small windows, ladders up to the roofs, a hearth,
# grinding stones, jars and firewood. Behind them the village wall of rubble runs across the foot of
# the hill with its buttressed, stepped entrance, and up the slope beyond it the excavated houses stand
# as knee- to waist-high rings of stone, some with the two piers that held their upper floors. Stone
# paths wind up through them; dry grass, bare earth where the digging was, olive and carob trees, visitors.
# Run: blender -b --factory-startup -P choirokoitia.py -- choirokoitia-1024.png 1024 choirokoitia.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(7000)
PL = Plan(0.1, origin=(0.0, 0.0))
S = PL.S

M['chkStone'] = rubble('chkStone', '#b3aa98', '#948a78', 0.45, 0.28, S, vary='#a39985')
M['chkPlaster'] = cavity(material('chkPlaster', '#d2b083', 0.9, vary='#c6a276', vary_scale=6, bump=0.4, bump_scale=60), 0.03, 0.6)
M['chkRoof'] = material('chkRoof', '#9f8461', 0.95, vary='#8f7553', vary_scale=20, bump=0.6, bump_scale=120)
M['chkWood'] = material('chkWood', '#6e5236', 0.8, vary='#5f4630', vary_scale=30)
M['chkDark'] = material('chkDark', '#2f261e', 0.9)
M['chkGrass'] = material('chkGrass', '#9ea15e', 0.92, vary='#8e9354', vary_scale=14, bump=0.4, bump_scale=220)
M['chkEarth'] = material('chkEarth', '#a8835e', 0.95, vary='#9c7955', vary_scale=18, bump=0.4, bump_scale=200)
M['chkPath'] = rubble('chkPath', '#d0c4aa', '#b0a48b', 0.6, 0.5, S, vary='#c4b79c')
M['chkOlive'] = material('chkOlive', '#7f9465', 0.85, vary='#8fa274', vary_scale=16, bump=0.5, bump_scale=200)
M['chkCarob'] = material('chkCarob', '#3f6a37', 0.8, vary='#4c7a41', vary_scale=16, bump=0.5, bump_scale=200)
M['chkJar'] = material('chkJar', '#a86f48', 0.8)


# ------------------------------------------------------------------ the hillside, the paths, the dug ground
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def H(X, Y):
    """The hill: flat where the houses were rebuilt, rising some eight metres up the slope behind the wall."""
    return 8.0 * smooth((Y + 3.0) / 17.0) + 0.2 * math.sin(X / 2.6 + 0.6) * math.sin(Y / 2.3 + 1.3) * smooth((Y + 1.0) / 5.0)


PATHS = [([(0.4, -15.5), (0.2, -11.0), (1.4, -8.6)], 0.9),             # from the front into the yard
         ([(1.4, -8.6), (3.6, -4.6), (5.4, -1.2)], 0.8),                 # on to the foot of the entrance
         ([(5.4, 3.9), (8.2, 6.8), (8.4, 10.4)], 0.7)]                   # and up the side of the ruins


def seg_dist(X, Y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - ax - t * dx, Y - ay - t * dy))
    return best


def path_dist(X, Y):
    """How far a point lies outside the nearest path's edge (below nought: on it)."""
    return min(seg_dist(X, Y, pts) - w for pts, w in PATHS)


def wall_y(X):
    return 0.8 + 0.006 * X * X + 0.35 * math.sin(X / 3.7 + 0.4)


YARD = (0.0, -7.6)                               # the rebuilt houses' yard, open to the front
REBUILT = [(-7.0, -8.4, 2.2), (-5.2, -3.6, 2.3), (-0.2, -2.4, 2.3), (7.4, -5.4, 2.2), (6.2, -10.8, 2.0)]
LADDER_AT = {'house0': -0.9, 'house2': 0.9, 'house4': 0.9}   # which houses have a ladder, and how far round from the door
TREES = ((-11.6, -1.6, 4.5, 0.9, 'olive'), (11.4, -2.2, 4.5, 0.9, 'olive'), (10.2, 6.2, 5.0, 0.8, 'carob'), (0.0, 11.8, 5.5, 0.85, 'carob'))
HOUSES = [(-12.0, 5.0, 1.2), (-8.1, 4.7, 1.3), (-4.2, 4.0, 1.2), (-0.7, 4.0, 1.1), (2.9, 4.5, 1.1), (11.9, 4.7, 1.3),   # the excavated
          (-9.5, 8.0, 1.3), (-5.3, 7.7, 1.6), (-1.0, 7.8, 1.4), (4.2, 7.9, 1.4), (-7.2, 10.9, 1.1), (-4.2, 12.3, 1.2),     # rings up the
          (2.5, 11.6, 1.3)]                                                                                            # slope: (x, y, r)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if path_dist(X, Y) < 0:
        return 2
    if math.hypot(X - YARD[0], Y - YARD[1]) < 4.2 or any(math.hypot(X - a, Y - b) < c + 0.9 + 0.35 * math.sin(3 * math.atan2(Y - b, X - a) + 5 * c) for a, b, c in HOUSES):
        return 1
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['chkGrass'], M['chkEarth'], M['chkPath']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the excavated houses: low rings of stone
def ring(x, y, r, lr, name):
    """A house's footing as excavated: a ring of rubble some 0.7 m thick, its top broken to uneven heights,
    a gap for the doorway, and in some the two piers inside that held the upper floor."""
    n = 44
    t = lr.uniform(0.6, 0.75)
    base = lr.uniform(0.75, 1.15)
    p1, p2 = lr.uniform(0.0, 6.3), lr.uniform(0.0, 6.3)
    gap = lr.randrange(n)
    span = lr.choice((4, 5, 6))
    bm = bmesh.new()
    cols = []
    for k in range(n + 1 - span):
        a = 2 * math.pi * (gap + span + k) / n
        ca, sa = math.cos(a), math.sin(a)
        h = base * (0.8 + 0.2 * math.sin(2 * a + p1) + 0.1 * math.sin(5 * a + p2))
        col = []
        for rr, up in ((r - t / 2, h + lr.uniform(-0.07, 0.03)), (r + t / 2, h + lr.uniform(-0.07, 0.03))):
            px, py = x + rr * ca, y + rr * sa
            col.append((px, py, H(px, py) - 0.6, H(x + r * ca, y + r * sa) + up))
        v = [bm.verts.new(PL.p(px, py, z)) for px, py, z in ((col[0][0], col[0][1], col[0][2]), (col[1][0], col[1][1], col[1][2]),
                                                              (col[1][0], col[1][1], col[1][3]), (col[0][0], col[0][1], col[0][3]))]
        cols.append(v)
    for c0, c1 in zip(cols, cols[1:]):
        for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
            bm.faces.new((c0[i], c1[i], c1[j], c0[j]))
    bm.faces.new(cols[0])
    bm.faces.new(cols[-1])
    finish(name, bm, M['chkStone'], smooth_sides=False)
    if lr.random() < 0.6:
        a = lr.uniform(0.0, math.pi)
        for s in (-1, 1):
            px, py = x + s * 0.45 * r * math.cos(a), y + s * 0.45 * r * math.sin(a)
            K.turned_box('stone', px, py, 0.5, 0.9, H(px, py) - 0.6, H(px, py) + base * 0.95, a)


for k, (x, y, r) in enumerate(HOUSES):
    ring(x, y, r, random.Random(k), f'ring{k}')

# ------------------------------------------------------------------ the village wall and its stepped entrance
gx = 5.4
gy = wall_y(gx)
X = -PL.reach
while X < PL.reach:
    x0, x1 = X, X + 0.8
    X = x1
    xm = (x0 + x1) / 2
    ym = wall_y(xm)
    if math.hypot(xm - PL.ox, ym - PL.oy) > PL.reach - 1.8 or abs(xm - gx) < 1.5:
        continue
    ang = math.atan2(wall_y(x1) - wall_y(x0), x1 - x0)
    nx, ny = -math.sin(ang), math.cos(ang)
    lo = min(H(xm - 1.2 * nx, ym - 1.2 * ny), H(xm + 1.2 * nx, ym + 1.2 * ny)) - 0.4
    top = H(xm + nx, ym + ny) + 1.3 + 0.25 * math.sin(xm * 0.9) + rng.uniform(-0.08, 0.08)
    K.turned_box('stone', xm, ym, math.hypot(x1 - x0, wall_y(x1) - wall_y(x0)) + 0.05, 2.4, lo, top, ang)
for s in (-1, 1):                                 # the entrance's buttresses
    bx = gx + s * 2.3
    K.turned_box('stone', bx, gy - 1.2, 1.4, 2.6, H(bx, gy - 2.5) - 0.3, H(bx, gy + 1.2) + 1.9, 0.0)
for j in range(7):                                # the steps up through it
    yy = gy - 2.2 + 0.65 * j
    K.box('path', gx - 1.5, yy, gx + 1.5, yy + 0.66, H(gx, yy) - 0.4, H(gx, gy - 2.2) + (H(gx, gy + 2.3) - H(gx, gy - 2.2)) * (j + 1) / 7)


# ------------------------------------------------------------------ the rebuilt houses round their yard
def house(x, y, r, door_to, name):
    z = H(x, y)
    top = z + 3.0
    lathe(f'{name}Foot', M['chkStone'], [((r + 0.05) * S, 0.0), (r * S, 1.8 * S), (0.0, 1.8 * S)], PL.p(x, y, z - 0.6), segs=40)
    lathe(name, M['chkPlaster'], [((r - 0.06) * S, 0.0), ((r - 0.22) * S, (top - z - 1.2) * S), (0.0, (top - z - 1.2) * S)], PL.p(x, y, z + 1.2), segs=40, smooth=True)
    lathe(f'{name}Roof', M['chkRoof'], [((r - 0.22) * S, 0.0), ((r - 0.22) * S, 0.4 * S), ((r - 0.45) * S, 0.4 * S), ((r - 0.45) * S, 0.18 * S),
                                        (0.0, 0.26 * S)], PL.p(x, y, top), segs=40)
    for k in range(9):                            # the ends of the roof beams
        a = 2 * math.pi * (k + 0.3) / 9
        tube(f'{name}Beam{k}', M['chkWood'], [PL.p(x + (r - 0.6) * math.cos(a), y + (r - 0.6) * math.sin(a), top - 0.15),
                                              PL.p(x + (r + 0.12) * math.cos(a), y + (r + 0.12) * math.sin(a), top - 0.15)], 0.1 * S)
    a = math.atan2(door_to[1] - y, door_to[0] - x)
    dx, dy = math.cos(a), math.sin(a)
    K.opening('dark', x + (r - 0.06) * dx, y + (r - 0.06) * dy, z, 0.9, 1.4, dx, dy, 'rect', 0.16)
    K.turned_box('wood', x + (r + 0.02) * dx, y + (r + 0.02) * dy, 0.24, 1.3, z + 1.4, z + 1.57, a)
    for b in (a + 2.2, a - 2.0):                  # small square windows
        K.opening('dark', x + (r - 0.25) * math.cos(b), y + (r - 0.25) * math.sin(b), top - 1.0, 0.45, 0.45, math.cos(b), math.sin(b), 'rect', 0.14)
    if name in LADDER_AT:                         # a ladder up to the roof
        b = a + LADDER_AT[name]
        lx, ly = x + (r + 0.9) * math.cos(b), y + (r + 0.9) * math.sin(b)
        tx, ty = -math.sin(b), math.cos(b)
        for s in (-1, 1):
            tube(f'{name}Rail{s + 1}', M['chkWood'], [PL.p(lx + s * 0.28 * tx, ly + s * 0.28 * ty, H(lx, ly) - 0.1),
                                                      PL.p(lx - 0.8 * math.cos(b) + s * 0.28 * tx, ly - 0.8 * math.sin(b) + s * 0.28 * ty, top + 0.9)], 0.05 * S)
        for k in range(1, 7):
            t = k / 7
            cx, cy = lx - 0.8 * t * math.cos(b), ly - 0.8 * t * math.sin(b)
            cz = H(lx, ly) + (top + 0.9 - H(lx, ly)) * t
            tube(f'{name}Rung{k}', M['chkWood'], [PL.p(cx - 0.28 * tx, cy - 0.28 * ty, cz), PL.p(cx + 0.28 * tx, cy + 0.28 * ty, cz)], 0.04 * S)


for k, (x, y, r) in enumerate(REBUILT):
    house(x, y, r, (0.0, -9.0), f'house{k}')
yx, yy = YARD
lathe('hearth', M['chkStone'], [(0.75 * S, 0.0), (0.75 * S, 0.3 * S), (0.5 * S, 0.3 * S), (0.5 * S, 0.12 * S), (0.0, 0.12 * S)], PL.p(yx + 0.3, yy - 0.2, H(yx, yy) - 0.1), segs=16)
for dx, dy in ((-1.3, 0.9), (1.5, 1.1)):                                    # grinding stones
    K.blob('stone', yx + dx, yy + dy, H(yx + dx, yy + dy) + 0.05, 0.45, 0.35)
    K.blob('stone', yx + dx + 0.1, yy + dy, H(yx + dx, yy + dy) + 0.28, 0.22, 0.4)
for k, (dx, dy) in enumerate(((1.4, -1.3), (1.75, -0.9), (-1.6, -1.2))):     # jars
    lathe(f'jar{k}', M['chkJar'], [(0.12 * S, 0.0), (0.3 * S, 0.25 * S), (0.32 * S, 0.45 * S), (0.16 * S, 0.7 * S), (0.18 * S, 0.8 * S), (0.0, 0.8 * S)],
          PL.p(yx + dx, yy + dy, H(yx + dx, yy + dy) - 0.05), segs=16, smooth=True)
for k in range(5):                                # firewood stacked by a house
    tube(f'firewood{k}', M['chkWood'], [PL.p(-2.7 + 0.05 * k, -5.6 + 0.3 * (k % 3), H(-2.7, -5.6) + 0.15 + 0.17 * (k // 3)),
                                        PL.p(-1.4, -5.3 + 0.3 * (k % 3), H(-1.4, -5.3) + 0.15 + 0.17 * (k // 3))], 0.08 * S)


# ------------------------------------------------------------------ olive and carob trees, visitors
def olive(x, y, h, c, seed):
    lr = random.Random(seed)
    z = H(x, y)
    pts = [PL.p(x, y, z - 0.2), PL.p(x + lr.uniform(-0.4, 0.4), y + lr.uniform(-0.4, 0.4), z + h * 0.3),
           PL.p(x + lr.uniform(-0.6, 0.6), y + lr.uniform(-0.6, 0.6), z + h * 0.55)]
    tube(f'oliveTrunk{seed}', M['trunk'], pts, 0.28 * S)
    for j in range(6):
        a = 2 * math.pi * j / 6 + lr.uniform(-0.4, 0.4)
        K.blob('olive', x + 1.4 * c * math.cos(a), y + 1.4 * c * math.sin(a), z + h * lr.uniform(0.6, 0.8), lr.uniform(1.0, 1.4) * c, 0.75)
    K.blob('olive', x, y, z + h * 0.9, 1.4 * c, 0.75)


def carob(x, y, h, c, seed):
    lr = random.Random(seed)
    z = H(x, y)
    tube(f'carobTrunk{seed}', M['trunk'], [PL.p(x, y, z - 0.2), PL.p(x, y, z + h * 0.45)], 0.3 * S)
    for j in range(5):
        a = 2 * math.pi * j / 5 + lr.uniform(-0.4, 0.4)
        K.blob('carob', x + 1.3 * c * math.cos(a), y + 1.3 * c * math.sin(a), z + h * lr.uniform(0.55, 0.72), lr.uniform(1.4, 1.8) * c, 0.8)
    K.blob('carob', x, y, z + h * 0.85, 1.8 * c, 0.8)


for k, (x, y, h, c, kind) in enumerate(TREES):
    (olive if kind == 'olive' else carob)(x, y, h, c, k)

spots = [(0.5, -13.2), (2.6, -10.6), (-2.2, -10.4), (3.2, -5.6), (6.6, 5.2), (8.3, 9.0), (-2.8, 6.0), (1.4, 9.9)]
K.people([(x, y, H(x, y)) for x, y in spots], PL.people_scale(1.0), seed=7000)

K.build({'stone': M['chkStone'], 'path': M['chkPath'], 'dark': M['chkDark'], 'wood': M['chkWood'], 'olive': M['chkOlive'], 'carob': M['chkCarob']})
R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')   # the slope turned to run up away from the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('choirokoitia')

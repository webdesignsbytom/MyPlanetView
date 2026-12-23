# The Ciudad Universitaria de Caracas in the high-quality look (hq.py, parts.py), laid out in metres, a
# small part of Carlos Raúl Villanueva's campus drawn close together: the Aula Magna, its great concrete
# hall fanning out from the stage, its roof sloping down to the stage house, ribbed walls, the long west
# wall carrying a mural of coloured blocks and another over the front, beams across the roof, the glazed
# entrance under the slotted slab of the Plaza Cubierta on its thin columns; the clock tower, two slender concrete blades joined by slats like a ladder,
# its clock box on top, in a paler concrete; the covered walkways winding on thin columns between the buildings, each a thin
# slab with an upturned edge at its own height; free-standing mural walls beside them, two of coloured
# blocks and one of black and white bars; the Central Library, its block of window bands and louvres on
# pilotis over a glazed ground floor. Paved plazas and lawns, royal palms kept to the sides,
# people. Turned so the hall's west wall and the walkways face the camera. The ground is one piece with the base.
# Run: blender -b --factory-startup -P caracas-university.py -- caracas-university-1024.png 1024 caracas-university.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.030, origin=(-2.0, 6.0))
S = PL.S

M['cuConcrete'] = material('cuConcrete', '#dedad0', 0.85, vary='#d2cdc1', vary_scale=30, bump=0.15, bump_scale=300)
M['cuAula'] = material('cuAula', '#cbc5b8', 0.88, vary='#c0baac', vary_scale=30, bump=0.2, bump_scale=300)
M['cuTower'] = material('cuTower', '#f0ede6', 0.8, vary='#e6e2d9', vary_scale=30, bump=0.1, bump_scale=300)
M['cuShade'] = material('cuShade', '#c9c4b8', 0.85, vary='#bfbaae', vary_scale=30, bump=0.15, bump_scale=300)
M['cuGlass'] = material('cuGlass', '#34525e', 0.08, vary='#406371', vary_scale=4, coat=0.6)
M['cuFrame'] = material('cuFrame', '#2c3236', 0.45, metallic=0.3)
M['cuPaving'] = chequer('cuPaving', '#d9d3c4', '#c8c1b0', scale=1.0 / (1.6 * S))
M['cuLawn'] = material('cuLawn', '#6c9e46', 0.95, vary='#7cab50', vary_scale=14, bump=0.3, bump_scale=200)
M['cuPalm'] = material('cuPalm', '#5d8f3a', 0.8, vary='#6c9c44', vary_scale=10, bump=0.3, bump_scale=120)
M['cuBlue'] = material('cuBlue', '#2f5fa8', 0.35, vary='#3a6ab3', vary_scale=8)
M['cuSky'] = material('cuSky', '#6aa8d8', 0.35, vary='#77b2df', vary_scale=8)
M['cuYellow'] = material('cuYellow', '#f0c23a', 0.35, vary='#f4cc52', vary_scale=8)
M['cuOrange'] = material('cuOrange', '#e57b2c', 0.35, vary='#ea8a3e', vary_scale=8)
M['cuGreen'] = material('cuGreen', '#3f8f5a', 0.35, vary='#4a9a64', vary_scale=8)
M['cuBlack'] = material('cuBlack', '#25272a', 0.35)
M['cuWhite'] = material('cuWhite', '#f4f1ea', 0.35)
M['cuClock'] = material('cuClock', '#f7f5ee', 0.3, emission=('#fffdf4', 0.15))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def to_segment(x, y, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)


WALKS = (([(-0.5, -5.5), (-6.0, -8.0), (-16.0, -9.0), (-24.0, -3.0), (-29.0, 0.5)], 3.4),
         ([(18.0, -11.0), (14.0, -20.0), (4.0, -27.0), (-10.0, -29.0)], 3.8),
         ([(-36.0, 1.5), (-38.0, -12.0), (-31.0, -24.0)], 3.2))
TOWER = (-9.0, -16.0)


def paved(X, Y):
    if -4.0 < X < 46.0 and -14.0 < Y < 42.0:                  # round the Aula Magna and under the Plaza Cubierta
        return True
    if -48.0 < X < -22.0 and -3.0 < Y < 22.0:                 # round the library
        return True
    if math.hypot(X - TOWER[0], Y - TOWER[1]) < 7.0:
        return True
    return any(to_segment(X, Y, a, b) < 3.4 for pts, _ in WALKS for a, b in zip(pts, pts[1:]))


def pick(z, nz, x, y):
    if paved(*plan_of(x, y)):
        return 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['cuLawn'], M['cuPaving']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ring(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def sloped(role, outline, bottom, top):
    """A solid on a plan outline between two sloping planes, `bottom(x, y)` and `top(x, y)` giving their heights."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, top(x, y))) for x, y in outline], [bm.verts.new(PL.p(x, y, bottom(x, y))) for x, y in outline])


def along(p0, p1):
    """A wall from p0 to p1: its length and the unit vector along it (the normal on its right is (ty, -tx))."""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    return L, (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L


PALETTE = ('cuBlue', 'cuYellow', 'cuOrange', 'cuBlack', 'cuGreen', 'cuSky', 'cuWhite', 'cuWhite', 'cuYellow', 'cuBlue')


def blocks(p0, p1, h0, h1, seed, d=0.08, gap=0.28, depth=4):
    """A mural of coloured blocks on the wall face from p0 to p1 (seen from its right side), h0 to h1 high:
    the panel cut again and again into two, each last piece a colour, pale joints of the wall between."""
    L, tx, ty = along(p0, p1)
    rng = random.Random(seed)
    pieces = [(0.0, h0, L, h1, 0)]
    while pieces:
        a0, b0, a1, b1, k = pieces.pop()
        w, h = a1 - a0, b1 - b0
        if k < depth and max(w, h) > 2.6:
            if w > h * 1.3 or (w > 2.6 and rng.random() < 0.5):
                c = a0 + w * rng.uniform(0.3, 0.7)
                pieces += [(a0, b0, c, b1, k + 1), (c, b0, a1, b1, k + 1)]
            else:
                c = b0 + h * rng.uniform(0.3, 0.7)
                pieces += [(a0, b0, a1, c, k + 1), (a0, c, a1, b1, k + 1)]
            continue
        role = rng.choice(PALETTE)
        g = gap / 2
        K.relief(role, p0[0], p0[1], ty, -tx, -0.05, d, [(a0 + g, b0 + g), (a1 - g, b0 + g), (a1 - g, b1 - g), (a0 + g, b1 - g)])


def free_wall(p0, p1, h, seed):
    """A free-standing mural wall, 0.4 m thick, its blocks on the side to the right of p0 -> p1."""
    L, tx, ty = along(p0, p1)
    nx, ny = ty, -tx
    K.solid('concrete', [(p0[0], p0[1]), (p1[0], p1[1]), (p1[0] - nx * 0.4, p1[1] - ny * 0.4), (p0[0] - nx * 0.4, p0[1] - ny * 0.4)], -0.2, h)
    K.solid('shade', [(p0[0] - tx * 0.2 + nx * 0.1, p0[1] - ty * 0.2 + ny * 0.1), (p1[0] + tx * 0.2 + nx * 0.1, p1[1] + ty * 0.2 + ny * 0.1),
                      (p1[0] + tx * 0.2 - nx * 0.5, p1[1] + ty * 0.2 - ny * 0.5), (p0[0] - tx * 0.2 - nx * 0.5, p0[1] - ty * 0.2 - ny * 0.5)], h, h + 0.25)
    blocks(p0, p1, 0.5, h - 0.3, seed)


# ------------------------------------------------------------------ the Aula Magna
AULA = [(0.0, 4.0), (40.0, 4.0), (34.0, 38.0), (6.0, 38.0)]


def aula_top(x, y):
    return 17.0 - (y - 4.0) * 5.0 / 34.0


sloped('aula', AULA, lambda x, y: -0.2, aula_top)
sloped('shade', offset_outline(AULA, 0.45), lambda x, y: aula_top(x, y) - 0.6, lambda x, y: aula_top(x, y) + 0.35)
K.box('aula', 13.0, 26.0, 27.0, 36.0, 10.0, 20.0)                                            # the stage house
K.box('shade', 12.6, 25.6, 27.4, 36.4, 20.0, 20.5)
for k in range(8):                                                                            # the beams across the roof
    y = 6.0 + 2.8 * k
    w = (y - 4.0) * 6.0 / 34.0
    K.box('shade', w + 0.2, y - 0.25, 40.0 - w - 0.2, y + 0.25, aula_top(0.0, y) + 0.2, aula_top(0.0, y) + 0.75)
for p0, p1, n in (((6.0, 38.0), (0.0, 4.0), 10), ((40.0, 4.0), (34.0, 38.0), 10), ((34.0, 38.0), (6.0, 38.0), 8)):
    L, tx, ty = along(p0, p1)
    nx, ny = ty, -tx
    for k in range(1, n):                                                                     # the ribs up the walls
        x, y = p0[0] + tx * L * k / n, p0[1] + ty * L * k / n
        K.solid('aula', [(x - tx * 0.35, y - ty * 0.35), (x + tx * 0.35, y + ty * 0.35), (x + tx * 0.35 + nx * 0.9, y + ty * 0.35 + ny * 0.9),
                             (x - tx * 0.35 + nx * 0.9, y - ty * 0.35 + ny * 0.9)], 9.0, aula_top(x, y) - 0.1)
blocks((6.0, 38.0), (0.0, 4.0), 0.6, 8.6, 1954, d=0.1)                                         # the mural along the west wall
K.solid('shade', [(6.0, 38.0), (0.0, 4.0), (-0.49, 4.09), (5.51, 38.09)], 8.6, 9.0)                     # the ledge over it
blocks((1.0, 4.0), (39.0, 4.0), 7.2, 15.6, 1956, d=0.1)                                       # the mural over the Plaza Cubierta
K.box('glass', 5.0, 3.85, 35.0, 4.1, 0.2, 5.4)                                               # the glazed entrance
for k in range(16):
    x = 5.0 + 30.0 * k / 15
    K.box('frame', x - 0.08, 3.65, x + 0.08, 3.9, 0.2, 5.4)
K.box('frame', 5.0, 3.68, 35.0, 3.9, 2.6, 2.75)

# the Plaza Cubierta: its slab in four pieces with slots of sky between, on thin columns
for x0, x1 in ((0.0, 9.0), (11.0, 20.0), (22.0, 31.0), (33.0, 40.0)):
    K.box('concrete', x0, -10.0, x1, 3.9, 6.0, 6.4)
    K.band('shade', ring(x0, -10.0, x1, 3.9), 5.95, 6.55, 0.12)
    for x in (x0 + 1.5, x1 - 1.5):
        for y in (-8.5, -2.5):
            K.box('concrete', x - 0.18, y - 0.18, x + 0.18, y + 0.18, 0.0, 6.0)
free_wall((14.0, -4.0), (24.0, -4.0), 4.2, 5)

# ------------------------------------------------------------------ the clock tower
cx, cy = TOWER
K.box('tower', cx - 2.2, cy - 1.8, cx + 2.2, cy + 1.8, 0.0, 0.6)
for sx in (-1.0, 1.0):
    K.box('tower', cx + sx * 1.0, cy - 1.2, cx + sx * 1.6, cy + 1.2, 0.6, 26.2)
for k in range(10):
    z = 2.8 + 2.4 * k
    K.box('shade', cx - 1.05, cy - 0.45, cx + 1.05, cy + 0.45, z, z + 0.4)
K.box('tower', cx - 1.9, cy - 1.4, cx + 1.9, cy + 1.4, 26.0, 29.6)
K.box('shade', cx - 2.1, cy - 1.6, cx + 2.1, cy + 1.6, 29.6, 30.0)
for px, py, nx, ny in ((cx, cy - 1.4, 0.0, -1.0), (cx - 1.9, cy, -1.0, 0.0), (cx, cy + 1.4, 0.0, 1.0), (cx + 1.9, cy, 1.0, 0.0)):
    K.relief('frame', px, py, nx, ny, -0.05, 0.06, [(1.25 * math.cos(2 * math.pi * k / 32), 27.8 + 1.25 * math.sin(2 * math.pi * k / 32)) for k in range(32)])
    K.relief('clock', px, py, nx, ny, -0.05, 0.1, [(1.08 * math.cos(2 * math.pi * k / 32), 27.8 + 1.08 * math.sin(2 * math.pi * k / 32)) for k in range(32)])
    K.relief('frame', px, py, nx, ny, -0.05, 0.14, [(-0.06, 27.8), (0.06, 27.8), (0.06, 28.65), (-0.06, 28.65)])        # the hands
    K.relief('frame', px, py, nx, ny, -0.05, 0.16, [(0.0, 27.74), (0.6, 27.5), (0.62, 27.58), (0.0, 27.86)])

# ------------------------------------------------------------------ the covered walkways
def strip(pts, half):
    """A walkway's outline: its centre line offset `half` metres to each side, mitred at the bends."""
    left, right = [], []
    n = len(pts)
    for k in range(n):
        dirs = []
        if k > 0:
            dirs.append((pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]))
        if k < n - 1:
            dirs.append((pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]))
        normals = [(-dy / math.hypot(dx, dy), dx / math.hypot(dx, dy)) for dx, dy in dirs]
        mx, my = sum(a for a, _ in normals), sum(b for _, b in normals)
        m = math.hypot(mx, my)
        mx, my = mx / m, my / m
        scale = half / max(0.5, mx * normals[0][0] + my * normals[0][1])
        left.append((pts[k][0] + mx * scale, pts[k][1] + my * scale))
        right.append((pts[k][0] - mx * scale, pts[k][1] - my * scale))
    return left + list(reversed(right))


for pts, z in WALKS:
    outline = strip(pts, 2.2)
    K.solid('concrete', outline, z, z + 0.22)
    K.band('shade', outline, z - 0.06, z + 0.36, 0.14)
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, round(L / 4.5))
        for k in range(n):
            t = (k + 0.5) / n
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            K.box('concrete', x - 0.16, y - 0.16, x + 0.16, y + 0.16, 0.0, z)

# the free-standing mural walls beside them
free_wall((-23.0, -19.5), (-13.0, -19.5), 4.6, 21)
free_wall((30.0, -12.0), (30.0, -21.0), 4.4, 34)
WX0, WX1, WY = 18.0, 27.0, -25.0                                                              # the black and white wall
K.box('concrete', WX0, WY, WX1, WY + 0.4, -0.2, 4.4)
K.box('shade', WX0 - 0.2, WY - 0.1, WX1 + 0.2, WY + 0.5, 4.4, 4.65)
K.relief('cuBlack', 0.0, WY, 0.0, -1.0, -0.05, 0.06, [(WX0 + 0.2, 0.5), (WX1 - 0.2, 0.5), (WX1 - 0.2, 4.1), (WX0 + 0.2, 4.1)])
a = WX0 + 0.5
k = 0
while a < WX1 - 0.6:
    w = 0.18 + 0.32 * (0.5 + 0.5 * math.sin(k * 0.55))
    K.relief('cuWhite', 0.0, WY, 0.0, -1.0, -0.05, 0.1, [(a, 0.8), (a + w, 0.8), (a + w, 3.8), (a, 3.8)])
    a += w + 0.32
    k += 1

# ------------------------------------------------------------------ the Central Library
LX0, LY0, LX1, LY1, LZ0, LZ1 = -44.0, 2.0, -26.0, 18.0, 4.4, 30.0
K.box('glass', LX0 + 1.2, LY0 + 1.2, LX1 - 1.2, LY1 - 1.2, 0.0, LZ0)
for x in (LX0 + 0.4, LX0 + 6.2, LX1 - 6.2, LX1 - 0.4):                                         # the pilotis
    for y in (LY0 + 0.4, LY1 - 0.4):
        K.box('concrete', x - 0.4, y - 0.4, x + 0.4, y + 0.4, 0.0, LZ0)
K.box('concrete', LX0, LY0, LX1, LY1, LZ0, LZ1)
K.box('shade', LX0 - 0.4, LY0 - 0.4, LX1 + 0.4, LY1 + 0.4, LZ1, LZ1 + 0.5)
K.box('concrete', LX0 + 5.0, LY0 + 5.0, LX0 + 11.0, LY1 - 4.0, LZ1, LZ1 + 3.0)
for k in range(8):                                                                            # the window bands and louvres
    z = LZ0 + 0.9 + 3.2 * k
    K.box('glass', LX0 + 0.8, LY0 - 0.1, LX1 - 0.8, LY0 + 0.1, z, z + 1.9)
    K.box('glass', LX0 - 0.1, LY0 + 0.8, LX0 + 0.1, LY1 - 0.8, z, z + 1.9)
for k in range(15):
    x = LX0 + 0.8 + (LX1 - LX0 - 1.6) * k / 14
    K.box('shade', x - 0.1, LY0 - 0.7, x + 0.1, LY0, LZ0 + 0.6, LZ1 - 0.4)
for k in range(13):
    y = LY0 + 0.8 + (LY1 - LY0 - 1.6) * k / 12
    K.box('shade', LX0 - 0.7, y - 0.1, LX0, y + 0.1, LZ0 + 0.6, LZ1 - 0.4)

# ------------------------------------------------------------------ palms and people
for j, (x, y, h) in enumerate(((-40.0, -18.0, 13.0), (-18.0, -34.0, 12.0), (16.0, -32.0, 13.5), (38.0, -14.0, 12.5), (32.0, -24.0, 12.0),
                               (8.0, -38.0, 11.0), (-32.0, -26.0, 12.5))):
    if PL.r(x, y) + 3.6 < PL.reach - 0.6:
        K.palm(x, y, h, name=f'palm{j}')
SPOTS = [(6.0, -6.0), (12.0, -3.0), (26.0, -7.0), (35.5, -5.5), (-4.0, -12.0), (-12.0, -8.5), (-20.0, -6.0), (-6.0, -20.0), (-14.0, -23.0),
         (10.0, -24.0), (2.0, -30.0), (-8.0, -29.5), (24.0, -18.0), (-37.0, -6.0), (-33.0, -20.0), (-30.0, -2.0), (-36.0, 0.0), (40.0, -6.0)]
K.people(SPOTS, PL.people_scale(), seed=1953)
K.build({'concrete': M['cuConcrete'], 'aula': M['cuAula'], 'tower': M['cuTower'], 'shade': M['cuShade'], 'glass': M['cuGlass'], 'frame': M['cuFrame'], 'clock': M['cuClock'],
         'cuBlue': M['cuBlue'], 'cuSky': M['cuSky'], 'cuYellow': M['cuYellow'], 'cuOrange': M['cuOrange'], 'cuGreen': M['cuGreen'],
         'cuBlack': M['cuBlack'], 'cuWhite': M['cuWhite'], 'palm': M['cuPalm']})

# turned so the hall's west wall and the walkways face the camera
R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('caracas-university')

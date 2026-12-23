# Putuo Zongcheng Temple, Chengde, China (the "little Potala"), in the high-quality look (hq.py, parts.py),
# laid out in metres, its terraces drawn smaller and closer. The Great Red Terrace: its dark red-brown
# walls with rows of dark trapezoid Tibetan windows, the middle column of them framed in white under
# glazed gold hoods, the broad dark frieze round its top with its gilt discs, the flat roof; on it the hall of the Ten Thousand Dharmas with its red walls and windows under two
# tiers of gilded roofs and the gilt finial, and gold-roofed pavilions at the front corners. Below it the
# white base with its blind windows, its door, its terrace and parapet, the long stair climbing the slope to it through
# the white five-stupa gate; white Tibetan-style platforms on the slope, some with white stupas or little
# gold-roofed pavilions on top. Grass, gravel paths, pines and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P chengde.py -- chengde-1024.png 1024 chengde.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.045, origin=(0.0, -3.0))
S = PL.S
M['pzRed'] = cavity(material('pzRed', '#7b3b2f', 0.8, vary='#71352a', vary_scale=14, bump=0.15, bump_scale=200), 0.02, 0.4)
M['pzWhite'] = cavity(material('pzWhite', '#eee9de', 0.8, vary='#e4dfd2', vary_scale=12, bump=0.12, bump_scale=200), 0.02, 0.35)
M['pzFrieze'] = cavity(material('pzFrieze', '#4a3f38', 0.85, vary='#41372f', vary_scale=40, bump=0.3, bump_scale=300), 0.02, 0.4)
M['pzRoof'] = material('pzRoof', '#b3aea3', 0.8, vary='#a7a296', vary_scale=14, bump=0.1, bump_scale=200)
M['pzGold'] = material('pzGold', '#e0b14a', 0.28, vary='#cf9c38', vary_scale=20, metallic=1.0)
M['pzStone'] = cavity(material('pzStone', '#c9c3b6', 0.75, vary='#bcb6a9', vary_scale=14, bump=0.2, bump_scale=200), 0.02, 0.45)
M['pzGrass'] = material('pzGrass', '#7a9e4c', 0.9, vary='#6d9044', vary_scale=8, bump=0.4, bump_scale=300)
M['pzBark'] = material('pzBark', '#6d4b36', 0.9, vary='#5b3d2b', vary_scale=30, bump=0.5, bump_scale=300)
M['pzPine'] = material('pzPine', '#355f36', 0.85, vary='#41703f', vary_scale=14, bump=0.3, bump_scale=120)
M['pzGravel'] = material('pzGravel', '#d4cab3', 0.95, vary='#c6bba2', vary_scale=40, bump=0.5, bump_scale=500)
Z0 = 0.05
BX, BY0, BY1, BT = 22.0, -8.0, 18.0, 12.0        # the white base: half-width, front, back, top
RX, RY0, RY1, RT = 18.0, -4.0, 16.0, 30.0        # the Great Red Terrace
SW = 2.6                                          # the stair's half-width


def gh(x, y):
    """The slope the temple climbs: rising from the front to the white base, flat round it."""
    return 4.0 * min(1.0, max(0.0, (y + 32.0) / 24.0)) + 0.6 * min(1.0, max(0.0, (y - BY1) / 10.0))


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if abs(mx) < SW + 1.5 and my < BY0:
        return 1
    if (my < -26.0 and abs(mx) < 14.0) or (abs(mx) < BX + 2.0 and BY0 - 2.5 < my < BY0):
        return 1
    return 0


land = ground_tile(lambda x, y: (Z0 + gh(x / S + PL.ox, y / S + PL.oy)) * S, [M['pzGrass'], M['pzGravel']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def windows(x0, x1, y, nx, ny, zs, step, w=0.9, h=1.5):
    """Rows of dark trapezoid Tibetan windows along a face from x0 to x1 (along x when ny, along y when nx)."""
    n = int((x1 - x0) / step)
    for k in range(n):
        u = x0 + (x1 - x0) * (k + 0.5) / n
        for z in zs:
            if ny:
                K.opening('shadow', u, y, z, w, h, nx, ny, 'trap', 0.3)
            else:
                K.opening('shadow', y, u, z, w, h, nx, ny, 'trap', 0.3)


def gilt_discs(out, z, step=3.2):
    for (ax, ay), (bx, by) in zip(out, out[1:] + out[:1]):
        L = math.hypot(bx - ax, by - ay)
        n = int(L / step)
        nx, ny = (by - ay) / L, -(bx - ax) / L
        for k in range(n):
            t = (k + 0.5) / n
            K.blob('gold', ax + (bx - ax) * t + nx * 0.12, ay + (by - ay) * t + ny * 0.12, z, 0.32, 0.5)


def gold_roof(name, cx, cy, z0, w, h, kick, finial=True):
    K.east_roof(name, M['pzGold'], cx, cy, z0, w, w, 0.0, h, kick, ridge_h=0.4, roll_r=0.09, roll_step=0.6)
    if finial:
        lathe(name + 'Finial', M['pzGold'], [(r * S, z * S) for r, z in ((0.0, 0.0), (0.45, 0.0), (0.55, 0.4), (0.3, 0.9), (0.4, 1.3), (0.15, 1.9), (0.08, 2.6), (0.0, 2.8))],
              PL.p(cx, cy, z0 + h - 0.1), segs=12, smooth=True)


def stupa(name, x, y, z, s=1.0):
    lathe(name, M['pzWhite'], [(r * s * S, h * s * S) for r, h in ((0.0, 0.0), (1.3, 0.0), (1.3, 0.5), (1.0, 0.6), (1.0, 1.0), (1.2, 1.2), (1.15, 1.9),
                                                                  (0.85, 2.5), (0.45, 2.7), (0.35, 3.0), (0.0, 3.0))], PL.p(x, y, z), segs=16, smooth=True)
    lathe(name + 'Spire', M['pzGold'], [(r * s * S, h * s * S) for r, h in ((0.0, 0.0), (0.3, 0.0), (0.12, 1.4), (0.25, 1.5), (0.0, 1.9))],
          PL.p(x, y, z + 3.0 * s), segs=10, smooth=True)


# ------------------------------------------------------------------ the white base, its windows and door
K.box('white', -BX, BY0, BX, BY1, 3.0, BT)
K.band('frieze', rect(-BX, BY0, BX, BY1), BT - 0.9, BT, 0.06)
K.box('roof', -BX + 0.5, BY0 + 0.5, BX - 0.5, BY1 - 0.5, BT - 0.2, BT + 0.05)     # the terrace on top, its low white parapet with a dark coping
for y0, y1 in ((BY0, BY0 + 0.5), (BY1 - 0.5, BY1)):
    K.box('white', -BX, y0, BX, y1, BT, BT + 0.9)
    K.box('frieze', -BX - 0.08, y0 - 0.08, BX + 0.08, y1 + 0.08, BT + 0.9, BT + 1.05)
for x0, x1 in ((-BX, -BX + 0.5), (BX - 0.5, BX)):
    K.box('white', x0, BY0 + 0.5, x1, BY1 - 0.5, BT, BT + 0.9)
    K.box('frieze', x0 - 0.08, BY0 + 0.42, x1 + 0.08, BY1 - 0.42, BT + 0.9, BT + 1.05)
windows(-BX + 1.0, -SW - 2.0, BY0, 0.0, -1.0, (6.0, 8.8), 3.0)
windows(SW + 2.0, BX - 1.0, BY0, 0.0, -1.0, (6.0, 8.8), 3.0)
windows(BY0 + 1.0, BY1 - 1.0, -BX, -1.0, 0.0, (6.0, 8.8), 3.0)
K.opening('frieze', 0.0, BY0, 4.0, 3.4, 4.4, 0.0, -1.0, 'round', 0.35)
K.opening('door', 0.0, BY0, 4.0, 2.6, 3.8, 0.0, -1.0, 'round', 0.45)

# ------------------------------------------------------------------ the Great Red Terrace: walls, window rows, frieze, gilt discs, roof
RED = rect(-RX, RY0, RX, RY1)
K.box('red', -RX, RY0, RX, RY1, BT - 0.1, RT)
windows(-RX + 0.8, RX - 0.8, RY0, 0.0, -1.0, (14.0, 17.4, 20.8, 24.2), 2.6)
windows(RY0 + 0.8, RY1 - 0.8, -RX, -1.0, 0.0, (14.0, 17.4, 20.8, 24.2), 2.6)
K.band('frieze', RED, RT - 2.6, RT - 0.4, 0.08)
K.band('roof', RED, RT - 0.4, RT + 0.25, 0.2)
gilt_discs(RED, RT - 1.5)
for z in (14.0, 17.4, 20.8, 24.2):                                           # the glazed tile hoods over the middle column of windows
    K.prism_x('gold', -1.1, 1.1, [(RY0 + 0.05, z + 1.75), (RY0 - 0.75, z + 1.6), (RY0 + 0.05, z + 2.35)])
    K.box('white', -0.75, RY0 - 0.08, 0.75, RY0 + 0.05, z - 0.25, z + 1.65)
K.box('roof', -RX + 0.3, RY0 + 0.3, RX - 0.3, RY1 - 0.3, RT - 0.2, RT + 0.05)

# ------------------------------------------------------------------ the hall of the Ten Thousand Dharmas and its gilded roofs; the corner pavilions
HC = (0.0, 7.0)
K.box('red', HC[0] - 6.0, HC[1] - 6.0, HC[0] + 6.0, HC[1] + 6.0, RT, RT + 4.2)
for x in (-4.0, -1.3, 1.3, 4.0):
    K.opening('shadow', HC[0] + x, HC[1] - 6.0, RT + 1.2, 1.0, 2.2, 0.0, -1.0, 'trap', 0.3)
    K.opening('shadow', HC[0] - 6.0, HC[1] + x, RT + 1.2, 1.0, 2.2, -1.0, 0.0, 'trap', 0.3)
K.band('frieze', rect(HC[0] - 6.0, HC[1] - 6.0, HC[0] + 6.0, HC[1] + 6.0), RT + 3.4, RT + 4.2, 0.1)
K.east_roof('hallRoofLow', M['pzGold'], HC[0], HC[1], RT + 4.5, 16.0, 16.0, 0.0, 3.0, 0.7, ridge_h=0.4, roll_r=0.1, roll_step=0.6)
K.box('red', HC[0] - 4.5, HC[1] - 4.5, HC[0] + 4.5, HC[1] + 4.5, RT + 4.2, RT + 7.6)
for x in (-2.4, 0.0, 2.4):
    K.opening('shadow', HC[0] + x, HC[1] - 4.5, RT + 5.6, 0.9, 1.3, 0.0, -1.0, 'trap', 0.3)
    K.opening('shadow', HC[0] - 4.5, HC[1] + x, RT + 5.6, 0.9, 1.3, -1.0, 0.0, 'trap', 0.3)
K.band('frieze', rect(HC[0] - 4.5, HC[1] - 4.5, HC[0] + 4.5, HC[1] + 4.5), RT + 7.0, RT + 7.6, 0.1)
gold_roof('hallRoofHigh', HC[0], HC[1], RT + 7.9, 11.5, 4.6, 0.8)
for x in (-RX + 3.0, RX - 3.0):
    K.box('red', x - 1.8, RY0 + 1.2, x + 1.8, RY0 + 4.8, RT, RT + 3.0)
    K.opening('shadow', x, RY0 + 1.2, RT + 0.6, 1.0, 1.8, 0.0, -1.0, 'trap', 0.3)
    gold_roof(f'pavilion{x:+.0f}', x, RY0 + 3.0, RT + 3.2, 5.6, 2.4, 0.5)

# ------------------------------------------------------------------ the long stair and the five-stupa gate
N = 30
for k in range(N):
    y = -32.0 + (BY0 + 32.0) * k / N
    K.box('stone', -SW, y, SW, BY0, Z0 + gh(0.0, y) - 0.5, Z0 + 4.0 * (k + 1) / N)
for x in (-SW - 0.5, SW):
    K.prism_x('white', x, x + 0.5, [(-32.0, Z0 - 0.5), (BY0, Z0 + 3.5), (BY0, Z0 + 4.9), (-32.0, Z0 + 0.9)])
GY = -24.0                                                                   # the gate
gz = Z0 + gh(0.0, GY)
K.box('white', -6.0, GY - 1.6, 6.0, GY + 1.6, gz - 1.0, gz + 6.0)
K.band('frieze', rect(-6.0, GY - 1.6, 6.0, GY + 1.6), gz + 5.2, gz + 6.0, 0.06)
K.opening('frieze', 0.0, GY - 1.6, gz - 0.3, 3.2, 4.6, 0.0, -1.0, 'round', 0.35)
K.opening('shadow', 0.0, GY - 1.6, gz - 0.3, 2.6, 4.2, 0.0, -1.0, 'round', 0.45)
for x in (-4.8, -2.4, 0.0, 2.4, 4.8):
    stupa(f'gateStupa{x:+.1f}', x, GY, gz + 6.0, 0.7 if x == 0.0 else 0.55)

# ------------------------------------------------------------------ the white platforms on the slope
for k, (x0, y0, x1, y1, h, top) in enumerate(((-21.0, -22.0, -13.0, -16.0, 5.0, 'stupa'), (12.0, -24.0, 20.0, -18.0, 5.5, 'pavilion'),
                                              (-26.0, -12.0, -19.0, -7.0, 4.5, ''), (18.5, -14.0, 25.0, -9.0, 4.5, 'stupa'), (-12.0, -30.0, -6.0, -26.5, 3.5, ''))):
    g = Z0 + min(gh(x0, y0), gh(x1, y0))
    K.box('white', x0, y0, x1, y1, g - 1.0, g + h)
    K.band('frieze', rect(x0, y0, x1, y1), g + h - 0.7, g + h, 0.05)
    windows(x0 + 0.6, x1 - 0.6, y0, 0.0, -1.0, (g + 1.6,), 2.2, 0.8, 1.3)
    if x0 < 0:
        windows(y0 + 0.6, y1 - 0.6, x0, -1.0, 0.0, (g + 1.6,), 2.2, 0.8, 1.3)
    if top == 'stupa':
        stupa(f'platformStupa{k}', (x0 + x1) / 2, (y0 + y1) / 2, g + h, 0.8)
    elif top == 'pavilion':
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        K.box('red', cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5, g + h, g + h + 2.4)
        gold_roof(f'platformPavilion{k}', cx, cy, g + h + 2.6, 4.6, 2.0, 0.45)

# ------------------------------------------------------------------ pines, people
def pine(name, x, y, h, spread, seed):
    r = random.Random(seed)
    g = Z0 + gh(x, y)
    lean = r.uniform(-0.6, 0.6)
    top = (x + lean, y + r.uniform(-0.4, 0.4), g + h)
    tube(name + 'Trunk', M['pzBark'], [PL.p(x, y, g - 0.2).to_tuple(), PL.p(x + lean * 0.3, y, g + h * 0.45).to_tuple(), PL.p(*top).to_tuple()], 0.26 * S)
    for j in range(7):
        a = 2 * math.pi * j / 7 + r.uniform(-0.3, 0.3)
        zz = g + h * r.uniform(0.5, 0.9)
        ex, ey = top[0] + math.cos(a) * spread * r.uniform(0.3, 0.55), top[1] + math.sin(a) * spread * r.uniform(0.3, 0.55)
        tube(f'{name}Branch{j}', M['pzBark'], [PL.p(x + lean * (zz - g) / h, y, zz - 0.6).to_tuple(), PL.p(ex, ey, zz).to_tuple()], 0.09 * S)
        K.blob('pine', ex, ey, zz + 0.25, spread * r.uniform(0.42, 0.5), 0.45)
    K.blob('pine', top[0], top[1], top[2], spread * 0.5, 0.48)


for k, (x, y, h) in enumerate(((-27.0, 0.0, 8.5), (26.5, -3.0, 8.0), (-23.0, 13.0, 9.0), (23.5, 11.5, 8.5), (-18.0, -26.0, 7.0),
                               (18.0, -25.0, 6.5), (-6.0, 24.5, 8.5), (9.0, 24.0, 8.5), (-25.0, -17.0, 6.5), (24.0, -19.0, 6.0))):
    pine(f'pine{k}', x, y, h, 2.8, 950 + k)
SPOTS = [(0.8, -20.0), (-1.2, -14.0), (1.0, -11.0), (-4.0, -30.0), (5.0, -31.0), (-8.0, -10.0), (9.0, -9.5)]
SPOTS = [(x, y, Z0 + 4.0 * math.ceil((y + 32.0) / (BY0 + 32.0) * N) / N if abs(x) < SW else Z0 + gh(x, y)) for x, y in SPOTS]
SPOTS += [(-10.0, 0.0, RT + 0.05), (8.0, -1.5, RT + 0.05)]
K.people(SPOTS, PL.people_scale(), seed=950)
K.build({'white': M['pzWhite'], 'red': M['pzRed'], 'frieze': M['pzFrieze'], 'roof': M['pzRoof'], 'gold': M['pzGold'], 'stone': M['pzStone'],
         'shadow': M['shadow'], 'door': M['door'], 'pine': M['pzPine']})

# turned so the terraces and the stair face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('chengde')

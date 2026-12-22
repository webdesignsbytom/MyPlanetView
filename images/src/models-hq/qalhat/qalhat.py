# Qalhat, Oman, in the high-quality look (hq.py, parts.py), laid out in metres: the mausoleum of Bibi
# Maryam standing for the ancient city. The square tomb of rubble stone with its plaster patched and
# worn, a tall pointed arch recessed in each face, the corners stepped back; the dome fallen, its broken
# drum ringing the top and a fragment of its shell still standing at the back; round it the tumbled
# walls of the city on the gravel plain, acacias, the Gulf of Oman behind, people.
# The ground is one piece with the base (ground_tile): the sea runs out over the edge.
# Run: blender -b --factory-startup -P qalhat.py -- qalhat-1024.png 1024 qalhat.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5403)
PL = Plan(0.088, origin=(0.5, 1.5))
S = PL.S
M['qlRubble'] = masonry('qlRubble', '#c5ae8a', '#9e8866', scale=40, rough=0.9, vary='#b8a17c')
M['qlPlaster'] = material('qlPlaster', '#dccbac', 0.88, vary='#cfbd9c', vary_scale=9, bump=0.35, bump_scale=160)
M['qlGravel'] = material('qlGravel', '#b9a481', 0.93, vary='#aa9572', vary_scale=26, bump=0.6, bump_scale=420)
M['qlSand'] = material('qlSand', '#dbc9a2', 0.92, vary='#cfbc93', vary_scale=24, bump=0.4, bump_scale=300)
M['qlSea'] = material('qlSea', '#2f8796', 0.08, vary='#3a94a3', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)
M['qlAcacia'] = material('qlAcacia', '#7a8e48', 0.88, vary='#6d8040', vary_scale=8, bump=0.3, bump_scale=90)
Z0 = 0.4


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def shore(x):
    return 10.5 + 0.8 * math.sin(x * 0.25 + 0.6) + 0.4 * math.sin(x * 0.6)


def g(x, y):
    return Z0 - 0.9 * smooth((y - shore(x) + 1.0) / 2.5)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z < 0.0:
        return 2
    return 1 if my > shore(mx) - 2.5 else 0


land = ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M['qlGravel'], M['qlSand'], M['qlSea']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the tomb: square, a tall pointed arch in each face, the corners stepped
HW = 4.6                                   # its half width
ZW = Z0 + 8.2                              # the walls' top
K.box('rubble', -HW - 0.4, -HW - 0.4, HW + 0.4, HW + 0.4, Z0 - 0.4, Z0 + 0.5)
K.box('rubble', -HW, -HW, HW, HW, Z0 + 0.5, ZW)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    K.opening('plaster', nx * HW, ny * HW, Z0 + 0.5, 5.2, 6.6, nx, ny, 'pointed', 0.5)
    K.opening('shade', nx * HW, ny * HW, Z0 + 0.5, 2.0, 4.0, nx, ny, 'pointed', 1.4)
    K.window(nx * HW, ny * HW, Z0 + 5.0, 1.0, 1.4, nx, ny, shape='pointed', frame='plaster', glass='shade', sill=False, bars=False)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box('rubble', sx * HW - 0.5, sy * HW - 0.5, sx * HW + 0.5, sy * HW + 0.5, Z0 + 0.5, ZW + 0.6 + 0.3 * rng.random())   # the corner piers, standing proud
K.band('plaster', [(-HW, -HW), (HW, -HW), (HW, HW), (-HW, HW)], ZW - 0.6, ZW - 0.3, 0.18)
# the broken drum round the fallen dome, and the fragment of its shell at the back
RD = 3.6
for k in range(24):
    a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
    am = (a0 + a1) / 2
    back = math.sin(am) > 0.2
    h = (1.6 + 0.8 * rng.random()) if back else (0.3 + 1.2 * rng.random())
    K.turned_box('rubble', RD * math.cos(am), RD * math.sin(am), 0.9, RD * (a1 - a0) + 0.12, ZW - 0.2, ZW + h + 0.01 * k, am)
for k in range(7):                                              # the shell's ribs still standing at the back, broken off at different heights
    a = math.radians(55 + k * 12)
    rise = (0.55 + 0.35 * math.sin(math.pi * k / 6)) * math.pi / 2
    pts = [PL.p(RD * math.cos(t) * math.cos(a) * 0.98, RD * math.cos(t) * math.sin(a) * 0.98, ZW + 1.6 + RD * math.sin(t)) for t in [rise * j / 6 for j in range(7)]]
    for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
        bar(f'shell{k}_{j}', M['qlRubble'], p0, p1, 0.85 * S)

# ------------------------------------------------------------------ the city's tumbled walls, acacias, people


def ruin(x0, y0, x1, y1, lo, hi, thick=0.8):
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(length / 1.2))
    a = math.atan2(y1 - y0, x1 - x0)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        K.turned_box('rubble', x, y, length / n, thick, g(x, y) - 0.4, g(x, y) + lo + (hi - lo) * rng.random(), a)


ruin(-14.0, -6.0, -8.0, -6.5, 0.3, 1.2)
ruin(-8.0, -6.5, -8.5, -12.0, 0.3, 1.0)
ruin(8.0, -10.0, 14.0, -8.0, 0.2, 1.1)
ruin(9.0, -3.0, 9.5, 5.0, 0.3, 1.4)
ruin(-13.0, 2.0, -8.0, 4.0, 0.2, 0.9)
for k in range(30):
    x, y = rng.uniform(-15.0, 16.0), rng.uniform(-15.0, 8.0)
    if math.hypot(x - 0.5, y - 1.5) < 15.5 and max(abs(x), abs(y)) > HW + 1.5:
        K.turned_box('rubble', x, y, rng.uniform(0.4, 0.9), rng.uniform(0.3, 0.6), g(x, y) - 0.2, g(x, y) + rng.uniform(0.15, 0.4), rng.uniform(0, 3.1))
for k, (x, y) in enumerate(((-9.2, -9.0), (12.0, -4.0), (-12.5, 6.0))):
    p = PL.p(x, y, Z0)
    tree(f'acacia{k}', p.x, p.y, h=0.32, r=0.17, z=p.z, mat='qlAcacia')
K.people([(-1.5, -7.2, Z0), (0.6, -8.0, Z0), (6.0, -6.0, Z0)], PL.people_scale() * 0.65, seed=5403)
K.build({'rubble': M['qlRubble'], 'plaster': M['qlPlaster'], 'shade': M['shadow'], 'glass': M['shadow'], 'trim': M['qlPlaster']})

# turned so a face and a side both look to the camera, the sea behind
R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('qalhat')

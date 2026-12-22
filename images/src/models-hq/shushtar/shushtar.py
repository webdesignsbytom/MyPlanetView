# The Shushtar Historical Hydraulic System, Iran, in the high-quality look (hq.py, parts.py), laid out in
# metres (drawn much smaller, to fit): the mill basin cut into the sandstone, its cliffs in their layers
# round the pool on three sides; the water led off the Gargar canal along open channels across the top
# and through tunnels in the rock, pouring white down the cliffs into the pool; the old watermills' brick
# fronts built into the back cliff, their arches in two tiers and the dark tailraces at the water, their
# little brick domes on the top; the brick-lined tunnel mouths in the side cliffs; the stone bridge over
# the canal behind; the visitors' walk round the rim with its railing, the ledge walk down the side, the
# paved floor at the pool's foot and the outflow running away; date palms and eucalyptus, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P shushtar.py -- shushtar-1024.png 1024 shushtar.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(4417)
PL = Plan(0.062, origin=(0.0, 1.0))
S = PL.S

M['shRock'] = cavity(banded(material('shRock', '#c9a678', 0.9, vary='#b99668', vary_scale=7, bump=0.5, bump_scale=90), 'Z', 0.314 / (1.3 * S), strength=0.35), 0.03, 0.55)
M['shRockDark'] = cavity(material('shRockDark', '#ad8a5f', 0.92, vary='#9e7c53', vary_scale=7, bump=0.5, bump_scale=90), 0.03, 0.5)
M['shSoil'] = material('shSoil', '#cfb68b', 0.95, vary='#c3a97e', vary_scale=12, bump=0.3, bump_scale=200)
M['shPave'] = ashlar('shPave', '#d9c49e', '#c4ad86', '#d0ba93', 1.3, 0.9, S)
M['shBrick'] = cavity(ashlar('shBrick', '#c48d5c', '#d3b48e', '#b98253', 0.9, 0.32, S, rough=0.85), 0.03, 0.55)
M['shWater'] = material('shWater', '#56877f', 0.06, vary='#62938a', vary_scale=4, coat=0.8)
M['shFall'] = banded(material('shFall', '#e8f1f0', 0.3, vary='#d3e4e4', vary_scale=30, bump=0.3, bump_scale=300), 'X', 0.314 / (0.25 * S), strength=0.25)
M['shFoam'] = material('shFoam', '#f3f7f6', 0.5, vary='#e3eeee', vary_scale=20, bump=0.4, bump_scale=200)
M['shLeaf'] = material('shLeaf', '#5f7f36', 0.8, vary='#6d8c3e', vary_scale=10, bump=0.3, bump_scale=120)
M['shGum'] = material('shGum', '#7d9467', 0.85, vary='#8ea277', vary_scale=10, bump=0.3, bump_scale=120)
M['shIron'] = material('shIron', '#3e3a36', 0.5, metallic=0.5)

W, YB, RC = 9.0, 5.0, 3.5          # the basin: its half-width, its back cliff's line, its corners' radius
WL, CANAL = 0.6, 9.8               # the pool's and the canal's water levels
CH = (-4.6, 0.0, 4.6)              # the open channels running to the back cliff's edge
POOL_FRONT = -5.5                  # the pool's front edge; the paved floor in front of it, the outflow


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ud(X, Y):
    """Signed distance from the basin's U (open to the front): below 0 inside, above 0 out on the rock."""
    qx, qy = abs(X) - (W - RC), Y - (YB - RC)
    if qy <= 0:
        return abs(X) - W
    if qx <= 0:
        return Y - YB
    return math.hypot(qx, qy) - RC


def plateau(Y):
    return 5.0 + 6.0 * ease((Y + 22.0) / 27.0)


def in_channel(X, Y):
    return 5.0 < Y < 15.6 and any(abs(X - c) < 0.75 for c in CH)


def gh(X, Y):
    d = ud(X, Y) + 0.28 * math.sin(0.9 * Y + 0.7 * X) + 0.16 * math.sin(2.1 * X - 1.3 * Y)
    top = plateau(Y) + 0.12 * math.sin(X * 0.5 + Y * 0.3)
    floor = -0.4
    if Y < POOL_FRONT:
        floor = -0.4 + 1.8 * ease((POOL_FRONT - Y) / 0.7) * ease((abs(X) - 2.0) / 0.5)
    h = floor + (top - floor) * ease(d / 1.1)
    # the canal behind, its steep banks; the channels across the top to the cliff's edge
    h -= 2.6 * (1.0 - ease((abs(Y - 17.5) - 2.0) / 0.8)) * ease(d / 1.1)
    for c in CH:
        h -= 1.5 * (1.0 - ease((abs(X - c) - 0.75) / 0.3)) * ease((Y - 5.3) / 0.5) * (1.0 - ease((Y - 15.6) / 0.4))
    if d < 0.5:
        h = max(h, WL)
    if abs(Y - 17.5) < 2.8 or in_channel(X, Y):
        h = max(h, CANAL)
    return h


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    if abs(Z - WL) < 0.03 or abs(Z - CANAL) < 0.03 and (abs(Y - 17.5) < 2.8 or in_channel(X, Y)):
        return 2
    if nz < 0.6:
        return 1
    d = ud(X, Y)
    if d < 0.5:
        return 3
    if 1.2 < d < 3.6 and Y < 7.5:
        return 3
    return 0


def side(z, x, y):
    X, Y = plan_of(x, y)
    if z / S < WL + 0.05 and abs(X) < 2.6:
        return 2
    return 1 if int(z / S / 1.4) % 2 == 0 else 4


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['shSoil'], M['shRock'], M['shWater'], M['shPave'], M['shRockDark']], pick,
                   rings=340, segs=1000, side=side, side_rows=8)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the falls from the channels over the back cliff, the spouts carrying them out
for c in CH:
    K.box('rockDark', c - 0.95, YB - 0.9, c + 0.95, YB + 1.2, CANAL - 0.6, CANAL - 0.25)
    K.box('water', c - 0.75, YB - 0.9, c + 0.75, YB + 1.2, CANAL - 0.25, CANAL - 0.05)
    K.box('fall', c - 0.7, YB - 1.15, c + 0.7, YB - 0.85, WL - 0.1, CANAL - 0.05)
    for k in range(5):
        K.blob('foam', c + rng.uniform(-1.0, 1.0), YB - 1.4 + rng.uniform(-0.6, 0.4), WL, rng.uniform(0.4, 0.75), 2.2)

# ------------------------------------------------------------------ the watermills' brick fronts in the back cliff, between the falls
for x0, x1 in ((-3.65, -0.95), (0.95, 3.65)):
    K.box('brick', x0, YB - 0.75, x1, YB + 1.4, -0.4, CANAL + 0.3)
    K.box('brick', x0 - 0.12, YB - 0.87, x1 + 0.12, YB - 0.6, CANAL + 0.3, CANAL + 0.6)
    xm = (x0 + x1) / 2
    K.opening('shade', xm, YB - 0.75, WL - 0.1, 1.3, 1.6, 0.0, -1.0, 'round', 0.5)
    for z in (3.2, 6.4):
        for u in (-0.75, 0.75):
            K.opening('shade', xm + u, YB - 0.75, z, 0.75, 1.6, 0.0, -1.0, 'round', 0.35)
    for z in (2.7, 5.9, 9.0):
        K.box('brick', x0 - 0.06, YB - 0.85, x1 + 0.06, YB - 0.7, z, z + 0.18)
# the mill houses on the top, their small brick domes
for k, (x0, x1) in enumerate(((-3.65, -0.95), (0.95, 3.65), (-8.4, -6.0), (6.0, 8.4))):
    y0 = YB + 1.6 if k < 2 else YB + 0.4
    z = plateau(y0 + 1.5)
    K.box('brick', x0, y0, x1, y0 + 2.8, z - 0.6, z + 2.4)
    K.box('brick', x0 - 0.1, y0 - 0.1, x1 + 0.1, y0 + 2.9, z + 2.4, z + 2.6)
    K.dome((x0 + x1) / 2, y0 + 1.4, z + 2.6, 1.05, 0.95, M['shBrick'], drum=0.2, drum_mat=M['shBrick'], name=f'millDome{k}')
    K.opening('shade', (x0 + x1) / 2, y0, z, 0.8, 1.6, 0.0, -1.0, 'round', 0.3)

# ------------------------------------------------------------------ the tunnel mouths in the side cliffs and their falls
for s in (-1, 1):
    for k, (y, z) in enumerate(((-3.6, 5.2), (0.2, 3.4), (-0.2, 7.6))):
        mx = s * (W - 0.45)                        # the brick lining's face, standing out from the rock
        a, b = sorted((s * (W + 0.6), mx))
        K.box('brick', a, y - 1.0, b, y + 1.0, z - 0.4, z + 2.0)
        K.opening('shade', mx, y, z, 1.0, 1.4, -s, 0.0, 'round', 0.3)
        if k != 2 or s > 0:
            a, b = sorted((mx, mx - s * 0.3))
            K.box('fall', a, y - 0.45, b, y + 0.45, WL - 0.1, z + 0.15)
            for j in range(3):
                K.blob('foam', mx - s * rng.uniform(0.4, 1.2), y + rng.uniform(-0.7, 0.7), WL, rng.uniform(0.35, 0.6), 2.2)

# ------------------------------------------------------------------ the ledge walk down the left cliff, its railing; the pool's kerb
LX = -W + 0.15
K.box('pave', LX, -14.0, LX + 1.5, -1.5, 2.6, 3.0)
for k in range(9):
    y = -14.0 + k * 12.5 / 8
    K.box('iron', LX + 1.38, y - 0.05, LX + 1.48, y + 0.05, 3.0, 4.0)
bar('ledgeRail', M['shIron'], PL.p(LX + 1.43, -14.0, 4.0), PL.p(LX + 1.43, -1.5, 4.0), 0.08 * S)
for k in range(8):
    y = -14.0 - (k + 1) * 0.42
    K.box('pave', LX, y - 0.42, LX + 1.5, y, 2.6 - (k + 1) * 0.3, 2.6 - k * 0.3)
K.box('pave', -2.4, POOL_FRONT - 0.5, -1.2, POOL_FRONT + 0.1, WL - 0.3, 1.45)
K.box('pave', 1.2, POOL_FRONT - 0.5, 2.4, POOL_FRONT + 0.1, WL - 0.3, 1.45)
for x0, x1 in ((-W + 1.2, -2.4), (2.4, W - 1.2)):
    K.box('pave', x0, POOL_FRONT - 0.2, x1, POOL_FRONT + 0.2, 1.35, 1.65)

# ------------------------------------------------------------------ the railing round the rim


def rim(o, t):
    """A point along the rim's line, o metres back from the cliff's edge; t runs along the left side, the
    back and the right side."""
    L1 = (YB - RC) + 20.0
    arc = math.pi / 2 * (RC + o)
    back = 2 * (W - RC)
    if t < L1:
        return -W - o, -20.0 + t
    t -= L1
    if t < arc:
        a = math.pi - t / (RC + o) * 1.0
        return -(W - RC) + (RC + o) * math.cos(a), (YB - RC) + (RC + o) * math.sin(a)
    t -= arc
    if t < back:
        return -(W - RC) + t, YB + o
    t -= back
    if t < arc:
        a = math.pi / 2 - t / (RC + o)
        return (W - RC) + (RC + o) * math.cos(a), (YB - RC) + (RC + o) * math.sin(a)
    t -= arc
    return W + o, (YB - RC) - t


total = 2 * ((YB - RC) + 20.0) + 2 * (math.pi / 2 * (RC + 1.5)) + 2 * (W - RC)
pts = []
t = 0.0
while t <= total:
    x, y = rim(1.5, t)
    if math.hypot(x, y - 1.0) < 22.8 and not any(abs(x - c) < 1.1 and y > YB for c in CH):
        pts.append((x, y))
    else:
        pts.append(None)
    t += 1.6
for k, (p, q) in enumerate(zip(pts, pts[1:] + [None])):
    if p is None:
        continue
    x, y = p
    z = gh(x, y)
    K.box('iron', x - 0.06, y - 0.06, x + 0.06, y + 0.06, z - 0.2, z + 1.05)
    if q:
        bar(f'rail{k}', M['shIron'], PL.p(x, y, z + 1.0), PL.p(q[0], q[1], gh(*q) + 1.0), 0.07 * S)

# ------------------------------------------------------------------ the stone bridge over the canal behind
BX = 9.5
K.box('pave', BX - 1.6, 14.2, BX + 1.6, 20.8, 8.2, 11.3)
K.box('pave', BX - 1.75, 14.0, BX + 1.75, 21.0, 11.3, 11.55)
for s in (-1, 1):
    K.box('pave', BX + s * 1.5, 14.2, BX + s * 1.7, 20.8, 11.55, 12.45)
    for y in (16.1, 17.5, 18.9):
        K.opening('shade', BX + s * 1.6, y, CANAL - 0.3, 1.0, 1.1, s, 0.0, 'round', 0.3)

# ------------------------------------------------------------------ date palms and eucalyptus on the top, people
palms = [(-15.5, -9.0), (-13.0, -4.5), (-16.0, 0.0), (-12.5, 6.5), (14.0, -8.0), (16.5, -3.5), (13.0, 2.0), (15.0, 8.5), (-6.5, 22.5), (4.0, 22.0)]
for k, (x, y) in enumerate(palms):
    K.palm(x, y, rng.uniform(7.0, 9.5), gh(x, y), name=f'palm{k}')
for k, (x, y) in enumerate(((-12.0, 13.0), (-17.0, 9.0), (16.5, 13.0))):
    p = PL.p(x, y, gh(x, y))
    tree(f'gum{k}', p.x, p.y, h=rng.uniform(9.0, 11.0) * S, r=rng.uniform(2.4, 3.0) * S, z=p.z, mat='shGum')
for k in range(16):
    x, y = rng.choice((-1, 1)) * rng.uniform(11.5, 19.0), rng.uniform(-18.0, 12.0)
    if math.hypot(x, y - 1.0) < 21.5:
        K.blob('palm', x, y, gh(x, y) + 0.3, rng.uniform(0.45, 0.8), 1.5)
spots = [(-11.0, -6.0), (-10.8, 2.5), (-2.0, YB + 2.2 + 3.5), (11.0, -2.0), (LX + 0.7, -9.0), (LX + 0.7, -4.0), (-4.0, -9.5), (4.5, -11.0), (BX, 16.5), (10.8, -12.0)]
K.people([(x, y, 3.0 if x == LX + 0.7 else gh(x, y)) for x, y in spots], PL.people_scale(), seed=4417)
K.build({'brick': M['shBrick'], 'pave': M['shPave'], 'rockDark': M['shRockDark'], 'water': M['shWater'], 'fall': M['shFall'], 'foam': M['shFoam'],
         'iron': M['shIron'], 'palm': M['shLeaf'], 'shade': M['shadow'], 'trim': M['shBrick'], 'door': M['shadow'], 'glass': M['shadow']})

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('shushtar')

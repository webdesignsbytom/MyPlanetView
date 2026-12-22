# The Roman walls of Lugo, Spain, in the high-quality look (hq.py, parts.py), laid out in metres: a stretch
# of the wall's great ring. The wall of dark schist slabs, eleven metres high and four and a half thick,
# curving away to either side; its round towers standing out from it; a gate's round arch through it; the
# walk along the top with its parapet and the people strolling there; the lawn and the ring road outside,
# plane trees, a street and a few tiled roofs of the old town inside.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P lugo-walls.py -- lugo-walls-1024.png 1024 lugo-walls.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5506)
PL = Plan(0.064, origin=(0.0, 2.0))
S = PL.S
M['lgSchist'] = masonry('lgSchist', '#5f5a53', '#46423d', scale=55, rough=0.9, vary='#6b655c')
M['lgGranite'] = material('lgGranite', '#a39d92', 0.8, vary='#968f84', vary_scale=14, bump=0.3, bump_scale=160)
M['lgWalk'] = material('lgWalk', '#b7aa92', 0.9, vary='#aa9d85', vary_scale=20, bump=0.4, bump_scale=300)
M['lgLawn'] = material('lgLawn', '#75a447', 0.9, vary='#699640', vary_scale=8, bump=0.3, bump_scale=240)
M['lgRoad'] = material('lgRoad', '#55545a', 0.85, vary='#4c4b51', vary_scale=40, bump=0.1, bump_scale=300)
M['lgPave'] = masonry('lgPave', '#b2a894', '#8f8572', scale=70, rough=0.85, vary='#a69c88')
M['lgPlaster'] = material('lgPlaster', '#e8e0cf', 0.85, vary='#ded5c3', vary_scale=9)
M['lgTile'] = banded(material('lgTile', '#b0573a', 0.75, vary='#a14f35', vary_scale=9, bump=0.3, bump_scale=140), 'X', 1.0 / (0.3 * S), strength=0.35)
M['lgLeaf'] = material('lgLeaf', '#5a8c3a', 0.85, vary='#4f7d33', vary_scale=10, bump=0.3, bump_scale=90)
Z0 = 0.05
RC, CY = 62.0, 62.0              # the wall's ring: its radius (outer face) and its centre, far behind
T, H = 4.5, 11.0                 # its thickness and height


def ring_d(mx, my):
    """How far outside the wall's outer face a point lies (m): negative inside the ring."""
    return math.hypot(mx, my - CY) - RC


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    d = ring_d(mx, my)
    if d > 13.0 and d < 20.0:
        return 2
    if d > 0.0:
        return 0
    if d < -T - 1.0:
        return 3
    return 1


land = ground_tile(lambda x, y: Z0 * S, [M['lgLawn'], M['lgWalk'], M['lgRoad'], M['lgPave']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def on_ring(a, r):
    return math.sin(a) * r, CY - math.cos(a) * r


# ------------------------------------------------------------------ the wall: built in short lengths round the ring, the gate left open
GATE = 0.0                                    # the gate's angle round the ring (straight ahead)
GW = 2.4                                      # the arch's half width
amax = math.asin(min(1.0, 26.0 / RC))
n = int(2 * amax * RC / 0.9)
for k in range(n):
    a0 = -amax + 2 * amax * k / n
    a1 = -amax + 2 * amax * (k + 1) / n
    am = (a0 + a1) / 2
    x, y = on_ring(am, RC - T / 2)
    if math.hypot(x - PL.ox, y - PL.oy) > 22.6:
        continue
    L = (a1 - a0) * RC + 0.03
    if abs(am - GATE) * RC < GW:
        continue
    K.turned_box('schist', x, y, L, T, Z0 - 0.3, Z0 + H, am)
    xo, yo = on_ring(am, RC - 0.3)
    K.turned_box('granite', xo, yo, L, 0.7, Z0 + H, Z0 + H + 1.0, am)          # the parapet on the outer edge
    xi, yi = on_ring(am, RC - T + 0.2)
    K.turned_box('granite', xi, yi, L, 0.4, Z0 + H, Z0 + H + 0.5, am)          # the kerb on the inner edge
    xw, yw = on_ring(am, RC - T / 2)
    K.turned_box('walk', xw, yw, L, T - 0.6, Z0 + H - 0.05, Z0 + H + 0.08, am)
# the gate: the arch's head in slices, its voussoirs, the walk over it
SPR = Z0 + 4.6
for j in range(14):
    u0, u1 = -GW + 2 * GW * j / 14, -GW + 2 * GW * (j + 1) / 14
    um = (u0 + u1) / 2
    zc = SPR + math.sqrt(max(0.0, GW * GW - um * um))
    x, y = on_ring(um / RC, RC - T / 2)
    K.turned_box('schist', x, y, (u1 - u0) + 0.02, T, zc, Z0 + H, um / RC)
    xo, yo = on_ring(um / RC, RC - 0.3)
    K.turned_box('granite', xo, yo, (u1 - u0) + 0.02, 0.7, Z0 + H, Z0 + H + 1.0, um / RC)
    xw, yw = on_ring(um / RC, RC - T / 2)
    K.turned_box('walk', xw, yw, (u1 - u0) + 0.02, T - 0.6, Z0 + H - 0.05, Z0 + H + 0.08, um / RC)
for face in (RC + 0.05, RC - T - 0.05):
    pts = [PL.p(-GW * math.cos(math.pi * j / 12), CY - face, SPR + GW * math.sin(math.pi * j / 12)) for j in range(13)]
    for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
        bar(f'gateV{int(face)}_{j}', M['lgGranite'], p0, p1, 0.45 * S)
for side in (-1, 1):
    x, y = on_ring(side * (GW + 0.4) / RC, RC - T / 2)
    K.turned_box('granite', x, y, 0.8, T + 0.2, Z0 - 0.3, SPR, side * (GW + 0.4) / RC)
# the round towers standing out from the outer face
for k, a in enumerate((-0.27, -0.1, 0.1, 0.27)):           # a pair flanking the gate, a pair beyond
    x, y = on_ring(a, RC)
    lathe(f'tower{k}', M['lgSchist'], [(3.6 * S, 0.0), (3.4 * S, (H + 0.4) * S), (0.0, (H + 0.4) * S)], PL.p(x, y, Z0 - 0.3), segs=32)
    lathe(f'towerTop{k}', M['lgGranite'], [(3.45 * S, 0.0), (3.45 * S, 0.9 * S), (2.9 * S, 0.9 * S), (2.9 * S, 0.1 * S), (0.0, 0.1 * S)], PL.p(x, y, Z0 + H + 0.1), segs=32)

# ------------------------------------------------------------------ the old town's roofs inside, plane trees outside, people on the walk
for k, (x, y, w, d) in enumerate(((-11.0, 13.5, 7.0, 6.0), (-2.5, 15.0, 6.0, 5.5), (7.0, 14.0, 7.5, 6.0))):
    if math.hypot(x - PL.ox, y - PL.oy) > 18.0:
        continue
    K.box('plaster', x - w / 2, y - d / 2, x + w / 2, y + d / 2, Z0 - 0.3, Z0 + 7.0)
    K.hip('tile', x - w / 2 - 0.3, y - d / 2 - 0.3, x + w / 2 + 0.3, y + d / 2 + 0.3, Z0 + 7.0, 2.4, over=0.0)
    for j in range(int(w / 2.2)):
        K.window(x - w / 2 + 1.2 + j * 2.2, y - d / 2, Z0 + 4.2, 0.8, 1.3, 0.0, -1.0, 'rect', frame='trim', sill=True, bars=True)
for k, x in enumerate((-15.0, -8.0, 7.5, 14.5)):
    y = CY - math.sqrt(max(0.0, (RC + 9.0) ** 2 - x * x))
    p = PL.p(x, y, Z0)
    tree(f'plane{k}', p.x, p.y, h=0.58, r=0.22, z=p.z, mat='lgLeaf')
walkers = []
for a in (-0.3, -0.2, -0.05, 0.16, 0.22):
    x, y = on_ring(a, RC - T / 2 + rng.uniform(-0.8, 0.8))
    walkers.append((x, y, Z0 + H + 0.08))
K.people(walkers + [(-1.0, -1.5, Z0), (1.5, -3.0, Z0), (6.0, -6.0, Z0)], PL.people_scale() * 0.9, seed=5506)
K.build({'schist': M['lgSchist'], 'granite': M['lgGranite'], 'walk': M['lgWalk'], 'plaster': M['lgPlaster'], 'tile': M['lgTile'],
         'trim': M['lgGranite'], 'shade': M['shadow'], 'glass': M['shadow']})

# turned so the wall's outer face, a tower and the gate face the camera
R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('lugo-walls')

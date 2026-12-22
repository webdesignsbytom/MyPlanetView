# The Roman walls of Lugo, Spain, in the high-quality look (hq.py, parts.py), laid out in metres: a stretch
# of the wall's great ring. The wall of dark schist slabs laid in courses, eleven metres high and four and a
# half thick, on its projecting footing, its putlog holes and granite drain spouts, curving away to either
# side; its round towers standing out from it with their granite base and coping rings, one with the two
# arched windows of a later chamber; the gate's round arch dressed in granite, its jambs, imposts, voussoirs
# and keystone, the niche with its relief over it and a lantern hanging in it; the walk along the top paved
# in flags, its parapet and kerb, lamps, the people strolling there; outside, the lawn at the foot, the
# footpath with benches, the ring road with its kerbs, lane marks and the zebra crossing to the gate, the
# pavement; inside, the old town's houses under slate with granite window surrounds and their
# white glazed galleries.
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
M['lgSchist'] = cavity(rubble('lgSchist', '#615b53', '#34312d', 0.75, 0.2, S, vary='#746d63', joint=0.1), 0.02, 0.45)
M['lgGranite'] = cavity(ashlar('lgGranite', '#aaa498', '#7d786f', '#b6b0a4', 0.9, 0.45, S), 0.02, 0.5)
M['lgWalk'] = cavity(ashlar('lgWalk', '#b9ae98', '#8f8572', '#c5baa4', 1.0, 0.6, S), 0.02, 0.5)
M['lgFloor'] = material('lgFloor', '#b9ae98', 0.85, vary='#a89d87', vary_scale=30, bump=0.3, bump_scale=300)     # plain: a lathe's cap may face down
M['lgLawn'] = material('lgLawn', '#75a447', 0.9, vary='#699640', vary_scale=8, bump=0.3, bump_scale=240)
M['lgRoad'] = material('lgRoad', '#55545a', 0.85, vary='#4c4b51', vary_scale=40, bump=0.15, bump_scale=500)
M['lgPave'] = ashlar('lgPave', '#b8ae9b', '#938a78', '#c2b8a6', 0.6, 0.4, S, rough=0.85)
M['lgPath'] = material('lgPath', '#c9bb9c', 0.92, vary='#bcae8f', vary_scale=40, bump=0.5, bump_scale=600)
M['lgPlaster'] = cavity(material('lgPlaster', '#ece5d6', 0.85, vary='#e0d8c7', vary_scale=9, bump=0.15, bump_scale=160), 0.02, 0.45)
M['lgPlaster2'] = cavity(material('lgPlaster2', '#e6d3ad', 0.85, vary='#dac7a1', vary_scale=9, bump=0.15, bump_scale=160), 0.02, 0.45)
M['lgSlate'] = cavity(banded(material('lgSlate', '#45484d', 0.6, vary='#3d4045', vary_scale=12, bump=0.2, bump_scale=200), 'Z', 0.314 / (0.22 * S), strength=0.5), 0.02, 0.5)
M['lgFrame'] = material('lgFrame', '#f3f1ec', 0.55)
M['lgGlass'] = material('lgGlass', '#34414c', 0.25, vary='#41505d', vary_scale=20)
M['lgRelief'] = cavity(material('lgRelief', '#d9d2c2', 0.7, vary='#c9c1af', vary_scale=10, bump=0.4, bump_scale=120), 0.02, 0.5)
Z0 = 0.05
RC, CY = 62.0, 62.0              # the wall's ring: its radius (outer face) and its centre, far behind
T, H = 4.5, 11.0                 # its thickness and height
ZW = Z0 + H                      # the walk's level


def ring_d(mx, my):
    """How far outside the wall's outer face a point lies (m): negative inside the ring."""
    return math.hypot(mx, my - CY) - RC


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    d = ring_d(mx, my)
    if d < -T - 1.0:
        return 3                                  # the town's paving inside
    if d < 0.0:
        return 3 if abs(mx) < 2.6 else 0          # under the gate
    if d < 5.0:
        return 0                                  # the lawn at the wall's foot
    if d < 7.6:
        return 4                                  # the footpath
    if d < 15.4:
        return 2                                  # the ring road
    if d < 18.6:
        return 3                                  # the pavement
    return 0


land = ground_tile(lambda x, y: Z0 * S, [M['lgLawn'], M['lgWalk'], M['lgRoad'], M['lgPave'], M['lgPath']], pick, rings=360, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def on_ring(a, r):
    return math.sin(a) * r, CY - math.cos(a) * r


TOWERS = (-0.27, -0.1, 0.1, 0.27)               # the round towers' angles round the ring


def ring_run(role, a0, a1, r, w, z0, z1, step=0.9, inside=22.2, skip_towers=False):
    """A run of turned boxes round the ring from angle a0 to a1, centred at radius r, w thick radially;
    with skip_towers none inside a tower's round top."""
    n = max(1, int(abs(a1 - a0) * r / step))
    for k in range(n):
        am = a0 + (a1 - a0) * (k + 0.5) / n
        x, y = on_ring(am, r)
        if skip_towers and any(math.hypot(x - tx, y - ty) < 3.4 for tx, ty in (on_ring(t, RC) for t in TOWERS)):
            continue
        if math.hypot(x - PL.ox, y - PL.oy) < inside:
            K.turned_box(role, x, y, abs(a1 - a0) * r / n + 0.03, w, z0, z1, am)


# ------------------------------------------------------------------ the wall: its footing, the schist body, the walk's flags, parapet and kerb, the gate left open
GW = 2.4                                      # the arch's half width
amax = math.asin(min(1.0, 26.0 / RC))
ag = (GW + 0.9) / RC                          # the gate's half-angle, its jambs included
for a0, a1 in ((-amax, -ag), (ag, amax)):
    ring_run('schist', a0, a1, RC - T / 2, T, Z0 - 0.3, ZW)
    ring_run('schist', a0, a1, RC + 0.05, 0.6, Z0 - 0.3, Z0 + 1.1)                     # the footing standing out
    ring_run('granite', a0, a1, RC + 0.05, 0.62, Z0 + 1.05, Z0 + 1.25)
ring_run('walk', -amax, amax, RC - T / 2, T - 1.2, ZW - 0.05, ZW + 0.08)
ring_run('schist', -amax, amax, RC - 0.3, 0.7, ZW, ZW + 1.0, skip_towers=True)           # the parapet on the outer edge
ring_run('granite', -amax, amax, RC - 0.3, 0.8, ZW + 1.0, ZW + 1.15, skip_towers=True)
ring_run('schist', -amax, amax, RC - T + 0.25, 0.5, ZW, ZW + 0.55)                       # the kerb on the inner edge
ring_run('granite', -amax, amax, RC - T + 0.25, 0.55, ZW + 0.55, ZW + 0.65)
for j in range(-30, 31):                                                               # putlog holes and drain spouts on the outer face
    a = j * 0.9 / RC
    if abs(a) < ag + 0.01 or abs(a) > amax:
        continue
    x, y = on_ring(a, RC)
    if math.hypot(x - PL.ox, y - PL.oy) > 22.0:
        continue
    nx, ny = math.sin(a), -math.cos(a)
    if j % 3 == 0:
        for z in (Z0 + 3.4, Z0 + 6.6, Z0 + 9.2):
            K.opening('shade', x, y, z, 0.28, 0.28, nx, ny, 'rect', 0.12)
    if j % 7 == 0:
        bar(f'spout{j}', M['lgGranite'], PL.p(x - nx * 0.2, y - ny * 0.2, ZW - 0.5), PL.p(x + nx * 0.7, y + ny * 0.7, ZW - 0.5), 0.22 * S)

# ------------------------------------------------------------------ the gate: the arch's head in slices, granite jambs, imposts, voussoirs, keystone, niche and relief
SPR = Z0 + 4.6
for j in range(14):
    u0, u1 = -GW + 2 * GW * j / 14, -GW + 2 * GW * (j + 1) / 14
    um = (u0 + u1) / 2
    zc = SPR + math.sqrt(max(0.0, GW * GW - um * um))
    x, y = on_ring(um / RC, RC - T / 2)
    K.turned_box('schist', x, y, (u1 - u0) + 0.02, T, zc, ZW, um / RC)
for side in (-1, 1):
    a = side * (GW + 0.45) / RC
    x, y = on_ring(a, RC - T / 2)
    K.turned_box('granite', x, y, 0.9, T + 0.24, Z0 - 0.3, SPR, a)                          # the jamb
    K.turned_box('granite', x, y, 1.2, T + 0.4, SPR - 0.05, SPR + 0.35, a)                  # the impost
for face in (RC + 0.05, RC - T - 0.05):
    pts = [PL.p(-GW * math.cos(math.pi * j / 12), CY - face, SPR + 0.35 + GW * math.sin(math.pi * j / 12)) for j in range(13)]
    for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
        bar(f'gateV{int(face)}_{j}', M['lgGranite'], p0, p1, 0.55 * S)
    K.box('granite', -0.4, CY - face - 0.35, 0.4, CY - face + 0.35, SPR + 0.35 + GW - 0.1, SPR + 0.35 + GW + 0.85)          # the keystone
NZ = SPR + GW + 2.2
K.opening('shade', 0.0, CY - RC, NZ, 1.6, 2.2, 0.0, -1.0, 'round', 0.3)
K.opening('granite', 0.0, CY - RC, NZ - 0.25, 2.3, 2.75, 0.0, -1.0, 'round', 0.2)
K.blob('relief', 0.0, CY - RC - 0.2, NZ + 0.9, 0.55, 1.6)
K.blob('relief', 0.0, CY - RC - 0.2, NZ + 0.3, 0.6, 0.6)
K.box('granite', -1.5, CY - RC - 0.35, 1.5, CY - RC + 0.1, NZ - 0.6, NZ - 0.35)
bar('lanternChain', M['iron'], PL.p(0.0, CY - RC + 1.0, SPR + GW + 0.2), PL.p(0.0, CY - RC + 1.0, SPR + GW - 0.8), 0.05 * S)
K.box('iron', -0.22, CY - RC + 0.78, 0.22, CY - RC + 1.22, SPR + GW - 1.4, SPR + GW - 0.8)
K.blob('lampGlass', 0.0, CY - RC + 1.0, SPR + GW - 1.1, 0.18, 1.3)

# ------------------------------------------------------------------ the round towers: granite base ring, schist drum, granite coping, parapet; arched windows on one
for k, a in enumerate(TOWERS):
    x, y = on_ring(a, RC)
    lathe(f'tower{k}', M['lgSchist'], [(3.7 * S, 0.0), (3.45 * S, (H + 0.3) * S), (0.0, (H + 0.3) * S)], PL.p(x, y, Z0 - 0.3), segs=40)
    lathe(f'towerBase{k}', M['lgGranite'], [(3.85 * S, 0.0), (3.85 * S, 0.9 * S), (3.7 * S, 1.1 * S), (0.0, 1.1 * S)], PL.p(x, y, Z0 - 0.3), segs=40)
    lathe(f'towerBand{k}', M['lgGranite'], [(3.6 * S, 0.0), (3.6 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(x, y, ZW - 0.35), segs=40)
    c = PL.p(x, y, 0.0)
    annulus(f'towerParapet{k}', M['lgSchist'], 3.5 * S, 2.85 * S, PL.p(x, y, ZW - 0.05).z, PL.p(x, y, ZW + 0.95).z, segs=40, center=(c.x, c.y))
    annulus(f'towerCoping{k}', M['lgGranite'], 3.58 * S, 2.8 * S, PL.p(x, y, ZW + 0.95).z, PL.p(x, y, ZW + 1.1).z, segs=40, center=(c.x, c.y))
    lathe(f'towerFloor{k}', M['lgFloor'], [(2.86 * S, 0.0), (2.86 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(x, y, ZW - 0.05), segs=40)
    if k == 2:                                                   # the later chamber's two arched windows
        for da in (-0.035, 0.035):
            wa = a + da
            wx, wy = on_ring(wa, RC + 3.55)
            nx, ny = math.sin(wa), -math.cos(wa)
            K.opening('granite', wx, wy, Z0 + 6.6, 1.5, 2.6, nx, ny, 'round', 0.3)
            K.opening('shade', wx, wy, Z0 + 6.8, 1.0, 2.2, nx, ny, 'round', 0.38)

# ------------------------------------------------------------------ the lamps and people on the walk
for a in (-0.3, -0.18, -0.06, 0.06, 0.18, 0.3):
    x, y = on_ring(a, RC - T + 0.6)
    if math.hypot(x - PL.ox, y - PL.oy) < 21.0:
        K.box('iron', x - 0.08, y - 0.08, x + 0.08, y + 0.08, ZW, ZW + 3.4)
        K.blob('lampGlass', x, y, ZW + 3.65, 0.28, 1.2)
walkers = []
for a in (-0.3, -0.21, -0.12, -0.02, 0.15, 0.24):
    x, y = on_ring(a, RC - T / 2 + rng.uniform(-0.7, 0.7))
    walkers.append((x, y, ZW + 0.08))


# ------------------------------------------------------------------ the old town's houses inside: plaster, granite surrounds, glazed galleries, slate
def house(x, y, w, d, h, wall, gallery):
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    K.box(wall, x0, y0, x1, y1, Z0 - 0.3, Z0 + h)
    K.band('granite', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], Z0 + h - 0.45, Z0 + h, 0.35)
    K.prism_x('slate', x0 - 0.45, x1 + 0.45, coursed_profile(y0 - 0.55, y1 + 0.55, Z0 + h - 0.1, y, Z0 + h + 3.2, 9, 0.12))
    K.prism_x(wall, x0, x1, [(y0, Z0 + h), (y1, Z0 + h), (y, Z0 + h + 3.0)])
    n = max(2, int(w / 2.3))
    for j in range(n):
        wx = x0 + w * (j + 0.5) / n
        for z in (Z0 + h - 6.2, Z0 + h - 3.4):
            K.window(wx, y0, z, 0.9, 1.6, 0.0, -1.0, 'rect', frame='granite', glass='glass', sill=True, bars=True, depth=0.3)
    if gallery:                                    # the white glazed gallery across the top floor
        K.box('frame', x0 + 0.4, y0 - 1.0, x1 - 0.4, y0, Z0 + h - 3.6, Z0 + h - 3.4)
        K.box('glass', x0 + 0.5, y0 - 0.95, x1 - 0.5, y0 - 0.05, Z0 + h - 3.4, Z0 + h - 0.6)
        K.box('frame', x0 + 0.4, y0 - 1.05, x1 - 0.4, y0, Z0 + h - 0.6, Z0 + h - 0.4)
        for j in range(int((w - 0.8) / 0.7) + 1):
            gx = x0 + 0.4 + j * (w - 0.8) / int((w - 0.8) / 0.7)
            K.box('frame', gx - 0.05, y0 - 1.0, gx + 0.05, y0 - 0.9, Z0 + h - 3.4, Z0 + h - 0.6)
        K.box('frame', x0 + 0.5, y0 - 1.0, x1 - 0.5, y0 - 0.9, Z0 + h - 1.9, Z0 + h - 1.8)
    K.chimney(x + w * 0.25, y + 0.6, Z0 + h + 1.8, 1.8, w=0.8, role=wall, cap='granite')


for x, y, w, d, h, wall, gallery in ((-11.5, 14.0, 7.0, 6.0, 14.5, 'plaster', True), (-3.5, 15.2, 6.4, 5.6, 15.5, 'plaster2', False),
                                     (3.4, 15.0, 6.2, 5.6, 14.0, 'plaster', True), (10.8, 14.2, 7.2, 6.0, 15.0, 'plaster2', True)):
    if math.hypot(x - PL.ox, y - PL.oy) < 17.5:
        house(x, y, w, d, h, wall, gallery)

# ------------------------------------------------------------------ outside: kerbs, lane marks, the zebra crossing, benches, people
amax_o = math.asin(min(1.0, 30.0 / (RC + 12.0)))
for d in (7.6, 15.4):
    ring_run('granite', -amax_o, amax_o, RC + d, 0.3, Z0 - 0.2, Z0 + 0.15, step=1.2, inside=22.5)
for j in range(-12, 13):
    a = j * 5.5 / (RC + 11.5)
    x, y = on_ring(a, RC + 11.5)
    if abs(j) > 0 and math.hypot(x - PL.ox, y - PL.oy) < 22.5:
        K.turned_box('paint', x, y, 3.0, 0.16, Z0 - 0.1, Z0 + 0.015, a)
for k in range(7):
    d = 8.2 + k * 1.0
    x, y = on_ring(0.0, RC + d)
    K.turned_box('paint', x, y, 3.2, 0.5, Z0 - 0.1, Z0 + 0.015, 0.0)
for a in (-0.16, 0.13):
    x, y = on_ring(a, RC + 6.9)
    K.turned_box('wood', x, y, 1.9, 0.45, Z0 + 0.42, Z0 + 0.5, a)
    xb, yb = on_ring(a, RC + 7.15)
    K.turned_box('wood', xb, yb, 1.9, 0.08, Z0 + 0.5, Z0 + 0.95, a)
    for s in (-0.8, 0.8):
        xl, yl = on_ring(a + s / RC, RC + 6.9)
        K.turned_box('iron', xl, yl, 0.08, 0.4, Z0, Z0 + 0.42, a)
K.people(walkers + [(-1.0, -1.5, Z0), (1.5, -3.0, Z0), (6.0, -6.5, Z0), (-0.6, -7.8, Z0), (-7.0, -4.6, Z0), (0.0, 1.5, Z0)],
         PL.people_scale() * 0.9, seed=5506)
K.build({'schist': M['lgSchist'], 'granite': M['lgGranite'], 'walk': M['lgWalk'], 'plaster': M['lgPlaster'], 'plaster2': M['lgPlaster2'],
         'slate': M['lgSlate'], 'frame': M['lgFrame'], 'glass': M['lgGlass'], 'relief': M['lgRelief'], 'paint': M['white'], 'wood': M['wood'],
         'iron': M['iron'], 'lampGlass': M['white'], 'trim': M['lgGranite'], 'shade': M['shadow']})

# turned so the wall's outer face, its towers and the gate face the camera
R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('lugo-walls')

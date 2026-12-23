# Hollókő, the old Palóc village in Hungary's Cserhát hills, in the high-quality look (hq.py, parts.py),
# laid out in metres (fewer houses than the village has): the long white-washed Palóc houses standing
# gable-end to the cobbled street, each on its stone plinth with its painted base, its gable boarded in
# brown wood under the little hip of its steep roof of wooden shingles, its two small windows to the
# street, and its porch of wooden posts on a low white wall down the long side; the plank gates between
# the houses; the little white church of St Martin at the fork of the streets, its wooden tower clad in
# shingles with the open gallery of its belfry and its spire; the side street and the upper street with
# their houses, the gardens and fruit trees, the stone kerb, a well, and people. Turned a little towards
# the camera.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P holloko.py -- holloko-1024.png 1024 holloko.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1310)
PL = Plan(0.048, origin=(0.0, 3.5))
S = PL.S

M['hlWhite'] = cavity(material('hlWhite', '#f2efe7', 0.85, vary='#e9e5db', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.55)
M['hlBase'] = material('hlBase', '#8a949b', 0.8, vary='#828c93', vary_scale=20)
M['hlPlinth'] = cavity(rubble('hlPlinth', '#8f8b82', '#a9a59b', 0.6, 0.4, S, vary='#85817a', joint=0.07), 0.02, 0.6)
M['hlShingle'] = cavity(banded(material('hlShingle', '#7d6c5a', 0.85, vary='#6e5e4d', vary_scale=60, bump=0.35, bump_scale=260), 'Z', 0.314 / (0.24 * S),
                               strength=0.45), 0.03, 0.5)
M['hlTower'] = cavity(banded(material('hlTower', '#6a5b4b', 0.85, vary='#5e5042', vary_scale=60, bump=0.35, bump_scale=260), 'Z', 0.314 / (0.2 * S),
                             strength=0.45), 0.03, 0.5)
M['hlGable'] = banded(material('hlGable', '#70503a', 0.75, vary='#654733', vary_scale=40), 'X', 0.314 / (0.22 * S), strength=0.35)
M['hlTimber'] = material('hlTimber', '#5e4330', 0.75, vary='#553c2b', vary_scale=40)
M['hlDoor'] = material('hlDoor', '#4e3626', 0.75, vary='#463024', vary_scale=40)
M['hlGlass'] = material('hlGlass', '#3c4650', 0.2, vary='#46515c', vary_scale=6, coat=0.6)
M['hlShade'] = material('hlShade', '#2b2621', 0.9)
M['hlIron'] = material('hlIron', '#34322f', 0.5, metallic=0.6)
M['hlCobble'] = cavity(rubble('hlCobble', '#a29d92', '#7e796f', 0.36, 0.3, S, vary='#97928a', joint=0.1), 0.02, 0.6)
M['hlGrass'] = material('hlGrass', '#74a04a', 0.9, vary='#679342', vary_scale=10, bump=0.35, bump_scale=300)
M['hlMeadow'] = material('hlMeadow', '#86ad55', 0.9, vary='#7aa24c', vary_scale=8, bump=0.4, bump_scale=300)
M['hlGarden'] = banded(material('hlGarden', '#6b8f3a', 0.9, vary='#7c9c45', vary_scale=10, bump=0.4, bump_scale=200), 'X', 0.314 / (0.9 * S), strength=0.5)
M['hlPath'] = material('hlPath', '#b99f7a', 0.95, vary='#ad9370', vary_scale=20, bump=0.4, bump_scale=300)
M['hlSoil'] = material('hlSoil', '#6e5640', 0.95, vary='#7a6249', vary_scale=12, bump=0.4, bump_scale=120)
M['hlSideSand'] = cavity(banded(material('hlSideSand', '#c2a67a', 0.9, vary='#b5996c', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['hlClay'] = banded(material('hlClay', '#a07c5a', 0.92, vary='#926f4f', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)


def front_y(x):
    """Where the row of houses meets the main street: a gentle bend."""
    return -9.0 + 0.004 * x * x


def street_deg(x):
    """The turn of a house on the bend (its ridge running back from the street, half square to it)."""
    return math.degrees(math.atan2(1.0, -0.004 * x))


ROW = [(-23.5, 12.5), (-15.0, 11.5), (-6.5, 12.0), (15.5, 12.0), (24.0, 11.0)]   # the houses along the main street: middle, length
CHURCH_X = 3.7
SIDE_X = 9.6                                     # the side street, climbing back from the fork
UPPER_Y = 7.2                                    # the upper street, behind the row
UPPER = [(-17.0, 11.0), (-8.2, 12.0)]            # the houses along the upper street
W, P = 6.4, 1.4                                  # a house: its width with the porch, the porch
MAIN = [(x, front_y(x) - 3.4) for x in range(-34, 36, 4)]
STREETS = [(MAIN, 4.4), ([(SIDE_X, front_y(SIDE_X) - 3.4), (SIDE_X, 34.0)], 2.8), ([(-34.0, UPPER_Y), (-1.7, UPPER_Y)], 3.0),
           ([(-1.7, UPPER_Y), (-1.7, front_y(-1.7) - 3.4)], 1.8)]
GARDENS = [(-22.0, 23.5, -4.0, 32.0), (12.0, 17.5, 26.0, 28.0), (-26.0, -21.5, -12.0, -16.6), (12.0, -21.5, 26.0, -16.6)]
WELL = (-6.0, -18.5)


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def gh(X, Y):
    """The hillside, rising gently to the back and to the right."""
    return max(0.2, 1.3 + 0.045 * (Y + 12.0) + 0.02 * X)


def frame(cx, cy, deg):
    """A house's frame: u from its street gable (u = 0) back along its ridge, v across it, turned by deg."""
    a = math.radians(deg)
    c, s_ = math.cos(a), math.sin(a)
    return lambda u, v: (cx + c * u - s_ * v, cy + s_ * u + c * v)


def quad(f, u0, v0, u1, v1):
    return [f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)]


def in_poly(p, poly, m=0.0):
    """Inside a convex outline (anticlockwise), or within m metres of it."""
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if ((bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)) / math.hypot(bx - ax, by - ay) < -m:
            return False
    return True


def on_street(X, Y, extra=0.0):
    for pts, width in STREETS:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            t = min(1.0, max(0.0, ((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy)))
            if math.hypot(X - x0 - t * dx, Y - y0 - t * dy) < width / 2 + extra:
                return True
    return False


# the houses: name, gable middle on the street, turn; then the footprints (with eaves), checked against the streets and the rim
HOUSES = [(f'row{k}', x, front_y(x), street_deg(x), ln) for k, (x, ln) in enumerate(ROW)]
HOUSES += [(f'upper{k}', x, UPPER_Y + 2.9, 90.0, ln) for k, (x, ln) in enumerate(UPPER)]
HOUSES += [('side', SIDE_X + 2.3, 8.2 + W / 2, 0.0, 11.0)]
FOOT = {name: quad(frame(x, y, deg), -0.4, -W / 2 - 0.6, ln + 0.4, W / 2 + 0.6) for name, x, y, deg, ln in HOUSES}
CHURCH = quad(frame(CHURCH_X, front_y(CHURCH_X) + 0.4, 90.0), -1.0, -4.6, 15.4, 4.6)
FOOT['church'] = CHURCH
names = list(FOOT)
for name in names:
    for x, y in FOOT[name]:
        if PL.r(x, y) > PL.reach - 0.8:
            print(f'  CLASH {name} edge {x:.1f},{y:.1f}')
    for pts, width in STREETS:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0)))
            for k in range(n + 1):
                x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
                if in_poly((x, y), FOOT[name], width / 2 - 0.7):
                    print(f'  CLASH street {name} {x:.1f},{y:.1f}')


# ------------------------------------------------------------------ the ground: the hillside, the streets, the gardens
NAMES = ['hlGrass', 'hlMeadow', 'hlCobble', 'hlGarden', 'hlPath', 'hlSoil', 'hlSideSand', 'hlClay']
GRASS, MEADOW, COBBLE, GARDEN, PATH, SOIL, SIDESAND, CLAY = range(len(NAMES))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if on_street(X, Y):
        return COBBLE
    if on_street(X, Y, 0.6):
        return PATH
    if any(x0 < X < x1 and y0 < Y < y1 for x0, y0, x1, y1 in GARDENS):
        return GARDEN
    if Y < front_y(X) - 6.2:
        return MEADOW
    return GRASS


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SIDESAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=360, segs=1000, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def tbox(f, role, u0, v0, u1, v1, z0, z1):
    """A box in a house's frame (heights absolute)."""
    K.solid(role, quad(f, u0, v0, u1, v1), z0, z1)


def prism_u(role, f, u0, u1, prof):
    """An outline of (v, z) points run along a house's ridge from u0 to u1."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*f(u0, v), z)) for v, z in prof], [bm.verts.new(PL.p(*f(u1, v), z)) for v, z in prof])


def jerkin(role, f, u0, u1, D, z0, H, cut0=0.3, cut1=0.3, eave=0.22):
    """A steep gabled roof whose gables turn into a little hip at the top (the Palóc half-hip): over
    u0..u1 along the ridge and 2D across, its eaves at z0 (eave metres thick), its ridge H above;
    cut0, cut1 the share of the height hipped at each end."""
    bm = K.bm(role)
    z1 = z0 + H

    def vert(u, v, z):
        return bm.verts.new(PL.p(*f(u, v), z))

    ends = []
    for u, cut, sense in ((u0, cut0, 1), (u1, cut1, -1)):
        zk = z0 + H * (1 - cut)
        ends.append({'a': vert(u, -D, z0), 'b': vert(u, D, z0), 'ab': vert(u, -D, z0 - eave), 'bb': vert(u, D, z0 - eave),
                     'c': vert(u, -D * cut, zk), 'e': vert(u, D * cut, zk), 'r': vert(u + sense * D * cut, 0.0, z1)})
    s0, s1 = ends
    bm.faces.new((s0['a'], s1['a'], s1['c'], s1['r'], s0['r'], s0['c']))
    bm.faces.new((s1['b'], s0['b'], s0['e'], s0['r'], s1['r'], s1['e']))
    for e in (s0, s1):
        bm.faces.new((e['ab'], e['bb'], e['b'], e['e'], e['c'], e['a']))
        bm.faces.new((e['c'], e['e'], e['r']))
    bm.faces.new((s0['ab'], s1['ab'], s1['a'], s0['a']))
    bm.faces.new((s1['bb'], s0['bb'], s0['b'], s1['b']))
    bm.faces.new((s0['ab'], s0['bb'], s1['bb'], s1['ab']))
    return z0 + H * (1 - cut0), z0 + H * (1 - cut1)


def gable_boards(f, u, out, D, z0, H, zk, vent=True):
    """The boarded gable under the half-hip, standing a little proud of the roof's end (out: -1 at the
    front, +1 at the back), with its little attic vent."""
    vs = lambda z: D * (1 - (z - z0) / H) - 0.12
    zb, zt = z0 + 0.02, zk - 0.05
    prism_u('gable', f, u + out * 0.06, u - out * 0.05, [(-vs(zb), zb), (vs(zb), zb), (vs(zt), zt), (-vs(zt), zt)])
    if vent:
        tbox(f, 'shade', min(u + out * 0.075, u), -0.28, max(u + out * 0.075, u), 0.28, z0 + 0.8, z0 + 1.35)


def normal(f, du, dv):
    (x0, y0), (x1, y1) = f(0.0, 0.0), f(du, dv)
    return x1 - x0, y1 - y0


def palhouse(name, cx, cy, deg, ln, porch=1, wins=2):
    """A Palóc house: its gable end on the street at (cx, cy), its ridge running back; the porch on the
    side `porch` (+1 or -1 across)."""
    f = frame(cx, cy, deg)
    lo = min(gh(*f(u, v)) for u in (0.0, ln) for v in (-W / 2, W / 2))
    zf = max(gh(*f(u, v)) for u in (0.0, ln) for v in (-W / 2, W / 2)) + 0.3
    wall = 3.0
    tbox(f, 'plinth', -0.12, -W / 2 - 0.12, ln + 0.12, W / 2 + 0.12, lo - 0.3, zf)
    b0, b1 = (-W / 2, W / 2 - P) if porch > 0 else (-W / 2 + P, W / 2)
    tbox(f, 'white', 0.0, b0, ln, b1, zf - 0.05, zf + wall)
    K.band('base', quad(f, 0.0, b0, ln, b1), zf - 0.05, zf + 0.5, 0.03)
    pv = porch * (W / 2 - 0.16)
    gap = ln * 0.42
    for u0, u1 in ((0.0, gap), (gap + 1.2, ln)):
        tbox(f, 'white', u0, pv - 0.16, u1, pv + 0.16, zf - 0.05, zf + 0.85)
        tbox(f, 'timber', u0 - 0.02, pv - 0.19, u1 + 0.02, pv + 0.19, zf + 0.85, zf + 0.93)
    n = round(ln / 2.2)
    for k in range(n + 1):
        u = 0.14 + k * (ln - 0.28) / n
        tbox(f, 'timber', u - 0.1, pv - 0.1, u + 0.1, pv + 0.1, zf + 0.92, zf + wall - 0.03)
    tbox(f, 'timber', -0.02, pv - 0.14, ln + 0.02, pv + 0.14, zf + wall - 0.32, zf + wall - 0.05)
    nx, ny = normal(f, 0.0, porch)
    bv = b1 if porch > 0 else b0
    for u in (ln * 0.3, ln * 0.72):
        K.opening('door', *f(u, bv), zf, 0.95, 2.05, nx, ny, 'rect', 0.2)
    for u in (ln * 0.1, ln * 0.52, ln * 0.9):
        K.window(*f(u, bv), zf + 1.0, 0.7, 0.9, nx, ny, frame='timber', glass='glass', sill=False, depth=0.2)
    fx, fy = normal(f, -1.0, 0.0)
    vc = (b0 + b1) / 2
    for dv in ((-1.05, 1.05) if wins == 2 else (0.0,)):
        K.window(*f(0.0, vc + dv), zf + 1.0, 0.72, 0.95, fx, fy, frame='timber', glass='glass', depth=0.22)
    sx, sy = normal(f, 0.0, -porch)
    K.window(*f(ln * 0.6, b0 if porch > 0 else b1), zf + 1.1, 0.6, 0.8, sx, sy, frame='timber', glass='glass', sill=False, depth=0.2)
    z0, D, H = zf + wall + 0.12, W / 2 + 0.5, 4.4
    zk0, zk1 = jerkin('shingle', f, -0.15, ln + 0.15, D, z0, H)
    gable_boards(f, -0.15, -1, D, z0, H, zk0)
    gable_boards(f, ln + 0.15, 1, D, z0, H, zk1)


for name, x, y, deg, ln in HOUSES[:-1]:
    palhouse(name, x, y, deg, ln, porch=1)
palhouse(*HOUSES[-1], porch=-1)


# ------------------------------------------------------------------ the plank gates between the houses on the main street
for (_, xa, ya, da, _), (_, xb, yb, db, _) in zip(HOUSES[:len(ROW)], HOUSES[1:len(ROW)]):
    if xb - xa > 10.0:
        continue                                                   # the church and the side street are between
    pa, pb = frame(xa, ya, da)(0.6, -W / 2 - 0.05), frame(xb, yb, db)(0.6, W / 2 + 0.05)
    mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
    a = math.atan2(pb[1] - pa[1], pb[0] - pa[0])
    span = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
    g = gh(mx, my)
    K.turned_box('door', mx, my, span, 0.12, g - 0.1, g + 1.95, a)
    for t in (-0.5, 0.5):
        K.turned_box('timber', mx + t * span * math.cos(a), my + t * span * math.sin(a), 0.24, 0.24, g - 0.1, g + 2.35, a)
    K.turned_box('shingle', mx, my, span + 0.5, 0.7, g + 2.3, g + 2.45, a)
    K.turned_box('shingle', mx, my, span + 0.4, 0.36, g + 2.45, g + 2.62, a)


# ------------------------------------------------------------------ the church of St Martin and its wooden tower
cf = frame(CHURCH_X, front_y(CHURCH_X) + 0.4, 90.0)
CW, CL, CWALL = 7.6, 12.0, 5.4
lo = min(gh(*cf(u, v)) for u in (0.0, CL) for v in (-CW / 2, CW / 2))
czf = max(gh(*cf(u, v)) for u in (0.0, CL) for v in (-CW / 2, CW / 2)) + 0.35
tbox(cf, 'plinth', -0.15, -CW / 2 - 0.15, CL + 0.15, CW / 2 + 0.15, lo - 0.3, czf)
for k in range(1, 3):
    tbox(cf, 'plinth', -0.15 - 0.45 * k, -1.4 - 0.05 * k, -0.1, 1.4 + 0.05 * k, lo - 0.3, czf - (czf - lo) * k / 3)
tbox(cf, 'white', 0.0, -CW / 2, CL, CW / 2, czf - 0.05, czf + CWALL)
K.band('base', quad(cf, 0.0, -CW / 2, CL, CW / 2), czf - 0.05, czf + 0.6, 0.03)
APSE = [cf(CL - 0.3, -CW / 2 + 0.3), cf(CL + 2.6, -2.0), cf(CL + 2.6, 2.0), cf(CL - 0.3, CW / 2 - 0.3)]
K.solid('white', APSE, lo - 0.3, czf + CWALL - 0.5)
K.polygon_roof('shingle', [cf(CL - 0.3, -CW / 2 - 0.1), cf(CL + 3.0, -2.2), cf(CL + 3.0, 2.2), cf(CL - 0.3, CW / 2 + 0.1)],
               (*cf(CL - 0.3, 0.0), czf + CWALL + 2.4), czf + CWALL - 0.6)
fx, fy = normal(cf, -1.0, 0.0)
K.opening('door', *cf(0.0, 0.0), czf, 1.6, 2.8, fx, fy, 'round', 0.22)
K.window(*cf(0.0, 0.0), czf + 4.15, 0.7, 0.9, fx, fy, shape='round', frame='timber', glass='glass', sill=False, bars=False, depth=0.22)
for sv in (-1, 1):
    nx, ny = normal(cf, 0.0, sv)
    for u in (3.6, 8.4):
        K.window(*cf(u, sv * CW / 2), czf + 2.2, 0.9, 1.9, nx, ny, shape='round', frame='timber', glass='glass', sill=False, bars=False, depth=0.22)
cz0 = czf + CWALL + 0.12
czk0, czk1 = jerkin('shingle', cf, -0.2, CL + 0.2, CW / 2 + 0.55, cz0, 6.2, cut0=0.22, cut1=0.45)
gable_boards(cf, -0.2, -1, CW / 2 + 0.55, cz0, 6.2, czk0, vent=False)
prism_u('shingle', cf, -1.25, -0.15, [(-1.6, czf + 3.05), (1.6, czf + 3.05), (1.6, czf + 3.2), (0.0, czf + 4.0), (-1.6, czf + 3.2)])  # the door's little roof
TU, TB = 2.2, 1.6                                                  # the tower's middle along the nave, its half width
TOP = czf + 14.0
tbox(cf, 'tower', TU - TB, -TB, TU + TB, TB, cz0, TOP)
tbox(cf, 'tower', TU - TB - 0.12, -TB - 0.12, TU + TB + 0.12, TB + 0.12, TOP - 0.25, TOP)
tbox(cf, 'shade', TU - TB + 0.25, -TB + 0.25, TU + TB - 0.25, TB - 0.25, TOP - 0.05, TOP + 1.9)  # the belfry
for su in (-1, 1):
    for sv in (-1, 1):
        tbox(cf, 'timber', TU + su * (TB - 0.05) - 0.11, sv * (TB - 0.05) - 0.11, TU + su * (TB - 0.05) + 0.11, sv * (TB - 0.05) + 0.11, TOP - 0.02, TOP + 1.95)
    for k in (-1, 1):
        u = TU + k * 0.55
        tbox(cf, 'timber', u - 0.07, su * (TB - 0.05) - 0.07, u + 0.07, su * (TB - 0.05) + 0.07, TOP - 0.02, TOP + 1.95)
        v = k * 0.55
        tbox(cf, 'timber', TU + su * (TB - 0.05) - 0.07, v - 0.07, TU + su * (TB - 0.05) + 0.07, v + 0.07, TOP - 0.02, TOP + 1.95)
K.band('timber', quad(cf, TU - TB, -TB, TU + TB, TB), TOP + 0.55, TOP + 0.68, 0.1)
K.band('timber', quad(cf, TU - TB, -TB, TU + TB, TB), TOP + 1.9, TOP + 2.1, 0.12)
K.spire(*cf(TU, 0.0), TOP + 2.05, 2.45, 6.8, M['hlTower'], sides=8, finial='cross', finial_mat=M['hlIron'], name='spire')


# ------------------------------------------------------------------ the kerb, the well, fruit trees, people
kerb = [(x, front_y(x) - 5.75) for x in range(-30, 31, 2) if PL.r(x, front_y(x) - 5.75) < PL.reach - 1.5]
for (x0, y0), (x1, y1) in zip(kerb, kerb[1:]):
    g = min(gh(x0, y0), gh(x1, y1))
    K.turned_box('plinth', (x0 + x1) / 2, (y0 + y1) / 2, math.hypot(x1 - x0, y1 - y0) + 0.05, 0.55, g - 0.3, g + 0.35, math.atan2(y1 - y0, x1 - x0))
g = gh(*WELL)
K.solid('plinth', [(WELL[0] + 0.9 * math.cos(2 * math.pi * k / 12), WELL[1] + 0.9 * math.sin(2 * math.pi * k / 12)) for k in range(12)], g - 0.2, g + 0.8)
for dx in (-0.75, 0.75):
    K.box('timber', WELL[0] + dx - 0.09, WELL[1] - 0.09, WELL[0] + dx + 0.09, WELL[1] + 0.09, g + 0.7, g + 2.2)
K.prism_x('shingle', WELL[0] - 1.25, WELL[1] + 1.25 - 2.5, [(WELL[1] - 1.0, g + 2.1), (WELL[1] + 1.0, g + 2.1), (WELL[1], g + 2.85)])
for x, y in ((-26.5, -19.5), (26.0, -19.0), (-14.0, 28.5), (-2.5, 27.0), (18.0, 24.0), (24.0, 17.0)):
    if PL.r(x, y) < PL.reach - 3.0:
        tree(f'fruit{x:.0f}{y:.0f}', *PL.xy(x, y), h=4.6 * S, r=1.9 * S, mat='leaf', z=PL.p(0, 0, gh(x, y)).z)
spots = []
for pts, width in STREETS:
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = rng.random()
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        if PL.r(x, y) < PL.reach - 3.0:
            spots.append((x, y, gh(x, y)))
spots += [(rng.uniform(-24.0, 24.0), rng.uniform(-20.5, -17.0)) for _ in range(5)]
K.people([(s[0], s[1], s[2] if len(s) > 2 else gh(s[0], s[1])) for s in spots], PL.people_scale(), seed=1310)

K.build({'white': M['hlWhite'], 'base': M['hlBase'], 'plinth': M['hlPlinth'], 'shingle': M['hlShingle'], 'tower': M['hlTower'], 'gable': M['hlGable'],
         'timber': M['hlTimber'], 'door': M['hlDoor'], 'glass': M['hlGlass'], 'shade': M['hlShade']})
TURN = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('holloko')

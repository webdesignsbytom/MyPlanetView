# Edinburgh Castle in the high-quality look (hq.py, parts.py), laid out in metres and seen from the north, from
# Princes Street: the castle filling the tile on a low, tight Castle Rock, its dark basalt cliffs ribbed and ledged
# under the walls. Along the summit, the battlemented walls on the cliff tops, lower along the Argyle Battery with
# its cannon. At the east end the great curve of the Half Moon Battery with its cordon, merlons and guns, and in
# front of it the gatehouse with its round turrets, conical caps and arched gate, onto the short Esplanade. The
# Royal Palace and its tower with the lead ogee cap and the saltire, Crown Square with the Great Hall and the
# Scottish National War Memorial and its shrine, the Queen Anne Building, little St Margaret's Chapel with its
# apse and Mons Meg beside it, the Military Hospital, the Ordnance building at the west end, the New Barracks
# above the south cliff and the Governor's House: real windows in their frames with sills and glazing bars, string
# courses, crow-stepped gables, slate roofs in courses, chimneys. A little grass and a few trees at the rock's
# foot, and people.
# The ground is one piece with the base (ground_tile): the grass wraps the rim.
# Run: blender -b --factory-startup -P edinburgh-castle.py -- edinburgh-castle-1024.png 1024 edinburgh-castle.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1093)
PL = Plan(0.0115, origin=(10.0, -22.0))
S = PL.S
CR = 48.0               # the summit's height above the ground at the rock's foot, metres

M['basalt'] = layered('castleRock', ['#4a4642', '#56514b', '#3f3c39', '#5d574f', '#4d4a43'], scale=34.0, distortion=3.0, rough=0.9, bump=0.7, bump_scale=60)
M['ledge'] = material('ledgeRock', '#6f6a63', 0.9, vary='#605b55', vary_scale=30, bump=0.5, bump_scale=200)
M['scrub'] = material('cragScrub', '#4c6b34', 0.9, vary='#5d7a3c', vary_scale=40, bump=0.4, bump_scale=300)
M['sandstoneE'] = cavity(material('edinSandstone', '#b7aa93', 0.75, vary='#a89a82', vary_scale=22, bump=0.2, bump_scale=140), 0.01, 0.5)
M['sandstoneDark'] = cavity(material('edinSandstoneDark', '#9c8f79', 0.8, vary='#8d806b', vary_scale=22, bump=0.25, bump_scale=140), 0.01, 0.5)
M['edTrim'] = material('edinTrim', '#cfc4ad', 0.7, vary='#c2b69e', vary_scale=22, bump=0.15, bump_scale=140)
M['slateE'] = cavity(material('edinSlate', '#4f5862', 0.55, vary='#454e58', vary_scale=14, bump=0.12, bump_scale=200), 0.01, 0.5)
M['cannon'] = material('cannonBlack', '#26272a', 0.4, metallic=0.6)
M['summitGround'] = material('summitGround', '#8f877b', 0.85, vary='#827a6e', vary_scale=40, bump=0.3, bump_scale=300)
M['carriage'] = material('gunCarriage', '#5a4636', 0.8)


# ------------------------------------------------------------------ Castle Rock: the summit's outline, its cliffs, the Esplanade
SUMMIT = [(100, 18), (84, 24), (74, 34), (56, 42), (30, 46), (0, 46), (-19, 44), (-40, 40), (-59, 36), (-77, 26), (-85, 10),
          (-86, -10), (-80, -30), (-67, -52), (-48, -56), (-24, -56), (0, -52), (30, -40), (56, -34), (74, -24), (86, -14), (100, -10)]
SEGS = []
_c = 0.0
for (ax, ay), (bx, by) in zip(SUMMIT, SUMMIT[1:] + SUMMIT[:1]):
    _L = math.hypot(bx - ax, by - ay)
    SEGS.append((ax, ay, bx - ax, by - ay, _L * _L, _c, _L))
    _c += _L


def inside(X, Y, poly):
    c, j = False, len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > Y) != (yj > Y) and X < (xj - xi) * (Y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def sdf(X, Y):
    """The distance from the summit's edge (negative inside) and how far along the edge the nearest point is."""
    best, s = 1e9, 0.0
    for ax, ay, dx, dy, LL, c0, L in SEGS:
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / LL))
        d = math.hypot(X - ax - t * dx, Y - ay - t * dy)
        if d < best:
            best, s = d, c0 + t * L
    return (-best if inside(X, Y, SUMMIT) else best), s


WE = 11.0               # how far the cliffs reach out from the Esplanade's edge
FACE_KNOTS = ((0.0, 1.0), (0.1, 0.8), (0.25, 0.77), (0.42, 0.55), (0.58, 0.52), (0.8, 0.28), (1.0, 0.2))
PERIM = SEGS[-1][5] + SEGS[-1][6]
REACH_M = 1.27 / S                  # how far from the tile's middle the rock's foot may come, metres


def edge_at(s):
    """The summit's edge s metres along it, and the way out from it."""
    s %= PERIM
    for ax, ay, dx, dy, LL, c0, L in SEGS:
        if s <= c0 + L:
            t = (s - c0) / L
            return ax + dx * t, ay + dy * t, dy / L, -dx / L
    return SEGS[0][0], SEGS[0][1], 0.0, 1.0


def _reach(s):
    """The cliff's reach here: wide and buttressed along the long north and south faces, tight at the ends,
    and never so far that its foot leaves the tile."""
    ex, ey, nx, ny = edge_at(s)
    north = sum(abs(edge_at(s + k)[3]) for k in (-12.0, -6.0, 0.0, 6.0, 12.0)) / 5.0
    px, py = ex - PL.ox, ey - PL.oy
    b = px * nx + py * ny
    dmax = -b + math.sqrt(max(0.0, b * b - (px * px + py * py) + REACH_M * REACH_M))
    return 13.0 + 11.0 * max(0.0, (north - 0.55) / 0.45), dmax


REACH_TAB = [_reach(0.5 * i) for i in range(int(PERIM / 0.5) + 2)]


def face(u):
    """The sheer face's height (a share of the top) a share u of the way out: steep drops with ledges between."""
    u = max(0.0, min(1.0, u))
    for (u0, h0), (u1, h1) in zip(FACE_KNOTS, FACE_KNOTS[1:]):
        if u <= u1:
            return h0 + (h1 - h0) * (u - u0) / (u1 - u0)
    return FACE_KNOTS[-1][1]


def tri(x):
    """A triangle wave, 0 to 1 and back, period 1."""
    return 2.0 * abs(x - math.floor(x + 0.5))


def cliff_z(d, s, top, w0=None):
    """A basalt cliff d metres out from its top edge, s metres along it: ribbed and fluted from top to foot,
    its ledges wandering, a steep apron of scree at the foot."""
    dmax = 1e9
    if w0 is None:
        w0, dmax = REACH_TAB[int((s % PERIM) / 0.5)]
    shift = 1.5 * tri(s / 7.0) + 2.0 * tri(s / 19.0 + 0.3)              # the face standing out in faceted columns, a rock shelf above them
    d -= shift
    if d <= 0.0:
        return top
    gully = max(0.0, math.sin(s / 9.0 + 0.8 * math.sin(s / 23.0))) ** 6
    spur = max(0.0, math.sin(s / 13.0 + 1.1)) ** 3
    w = w0 * (1.08 + 0.3 * spur - 0.4 * gully - 0.05 * (1.0 + math.sin(s / 2.3)) - 0.025 * (1.0 + math.sin(s / 5.3 + 1.0)) - 0.02 * (1.0 + math.sin(s / 0.45)))
    w = min(w, dmax - shift)
    t = d / w
    if t >= 1.0:
        return 0.0
    if t < 0.6:
        bend = math.sin(math.pi * t / 0.6)
        u = t / 0.6 + (0.14 * math.sin(s / 6.5) + 0.08 * math.sin(s / 2.9)) * bend
        k = max(0.0, min(1.0, 0.5 + 0.9 * math.sin(s / 11.0 + 0.5)))       # the ledges come and go along the face
        return top * (k * face(u) + (1.0 - k) * (1.0 - 0.8 * max(0.0, min(1.0, u))))
    return top * 0.2 * (1.0 - (t - 0.6) / 0.4) ** 1.5


def crag(X, Y):
    if X < -125.0 or X > 135.0 or Y < -80.0 or Y > 70.0:
        return 0.0
    d, s = sdf(X, Y)
    return CR if d <= 0.0 else cliff_z(d, s, CR)


def esplanade(X, Y):
    """The Esplanade: a short paved approach falling a little east from the gate, its sides and end the crag's cliffs."""
    if X < 92.0 or X > 135.0 or Y < -35.0 or Y > 45.0:
        return 0.0
    top = CR - 6.0 * min(1.0, max(0.0, X - 100.0) / 10.0)
    dx, dy = max(0.0, X - 110.0), max(0.0, Y - 22.0, -14.0 - Y)
    dd = math.hypot(dx, dy)
    return top if dd <= 0.0 else cliff_z(dd, 1.3 * Y + 1.7 * X, top, WE)


def to_plan(x, y):
    return x / S + PL.ox, y / S + PL.oy


def Hm(X, Y):
    z = max(crag(X, Y), esplanade(X, Y))
    return z + 0.3 * mnoise.noise(Vector((X * 0.04, Y * 0.04, 0.7))) * max(0.0, 1.0 - z / 2.0)


def H(x, y):
    return max(0.0, Hm(*to_plan(x, y)) * S)


ROCK, LEDGE, LAWN, TOP, PAVE = range(5)


def pick(zu, nz, x, y):
    X, Y = to_plan(x, y)
    z = zu / S
    if z > CR - 0.08 and nz > 0.9:
        if sdf(X, Y)[0] > 0.4:
            return LEDGE                                                              # the rock's shelves outside the walls
        return PAVE if 4.0 < X < 34.0 and -16.0 < Y < 8.0 else TOP                    # Crown Square paved
    if X > 99.0 and -14.0 < Y < 22.0 and nz > 0.85 and z > CR - 7.0:
        return TOP                                                                    # the Esplanade
    if z > 0.8 or nz < 0.62:
        return ROCK if nz < 0.72 else LEDGE                                           # the cliffs, the ledges and the scree
    return LAWN


ground_tile(H, [M['basalt'], M['ledge'], M['lawn'], M['summitGround'], M['paving']], pick, rings=340, segs=1100)
# scrub and tufts on the cliffs' ledges, in 3D
TUFTS = []
srng = random.Random(77)
for i in range(9000):
    if len(TUFTS) > 1400:
        break
    s0 = srng.uniform(0.0, PERIM)
    ex, ey, nx, ny = edge_at(s0)
    w0, dmax = REACH_TAB[int(s0 / 0.5)]
    dd = srng.uniform(1.0, min(1.3 * w0, dmax))
    X, Y = ex + nx * dd, ey + ny * dd
    z = Hm(X, Y)
    if not 1.0 < z < CR - 4.0:
        continue
    e = 0.7
    sl = math.hypot(Hm(X + e, Y) - Hm(X - e, Y), Hm(X, Y + e) - Hm(X, Y - e)) / (2 * e)
    if sl > (1.1 if z > 9.0 else 2.2):
        continue
    for q in range(srng.randint(2, 4)):
        r = srng.uniform(0.9, 1.8)
        TUFTS.append((PL.p(X + srng.uniform(-1.0, 1.0), Y + srng.uniform(-1.0, 1.0), z + 0.3 * r), r * S, 0.75))
blob_cloud('cragScrub', M['scrub'], TUFTS, subdivisions=1)

K = Kit(PL)


# ------------------------------------------------------------------ the walls along the cliff tops, battlemented
def offset_line(pts, d):
    """An open line moved d metres to its left (into the castle), its corners mitred."""
    nrm = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        nrm.append((-(by - ay) / L, (bx - ax) / L))
    out = []
    for k, (px, py) in enumerate(pts):
        a = nrm[max(0, k - 1)]
        b = nrm[min(k, len(nrm) - 1)]
        dot = a[0] * b[0] + a[1] * b[1]
        out.append((px + d * (a[0] + b[0]) / (1.0 + dot), py + d * (a[1] + b[1]) / (1.0 + dot)))
    return out


WALL = [(88.0, 14.0)] + SUMMIT[1:-1] + [(88.0, -4.0)]
OUT, INN, MID, FACE = offset_line(WALL, -0.3), offset_line(WALL, 1.5), offset_line(WALL, 0.25), offset_line(WALL, -0.55)
LOW = {3}                                                              # the Argyle Battery's stretch, its parapet low for the guns
for k in range(len(WALL) - 1):
    wh = 1.6 if k in LOW else 3.6
    K.solid('dark', [OUT[k], OUT[k + 1], INN[k + 1], INN[k]], CR - 8.0, CR + wh)
    if k in LOW:
        K.solid('trim', [OUT[k], OUT[k + 1], INN[k + 1], INN[k]], CR + wh, CR + wh + 0.2)
    else:
        K.merlons([MID[k], MID[k + 1]], CR + wh, closed=False, w=1.4, h=1.5, step=2.7, depth=1.0, role='dark')
    if k not in LOW:                                                   # a string course along the wall's face
        K.solid('trim', [FACE[k], FACE[k + 1], OUT[k + 1], OUT[k]], CR + 0.4, CR + 0.85)


def cannon(X, Y, z, a, length=3.4, r=0.36):
    """A gun on its carriage, its barrel along angle a."""
    ca, sa = math.cos(a), math.sin(a)
    K.turned_box('carriage', X, Y, 2.2, 1.4, z, z + 0.9, a)
    for s in (-1, 1):
        cylinder(f'gunWheel{len(GUNS)}{s}', M['carriage'], 0.55 * S, 0.22 * S, (0, 0, 0), segs=14,
                 matrix=Matrix.Translation(PL.p(X - sa * s * 0.8, Y + ca * s * 0.8, z + 0.55)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((0, 0, -0.11 * S)))
    cylinder(f'gunBarrel{len(GUNS)}', M['cannon'], r * S, length * S, (0, 0, 0), segs=14, r2=r * 0.75 * S,
             matrix=Matrix.Translation(PL.p(X - ca * 0.6, Y - sa * 0.6, z + 1.2)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2 - 0.06, 4, 'Y'))
    GUNS.append((X, Y))


GUNS = []
for X in (34.0, 41.0, 48.0):                                           # the Argyle Battery's guns over the low parapet
    cannon(X, 40.6 + 0.15 * (48.0 - X) / 7.0, CR + 0.9, math.pi / 2 - 0.15)

# ------------------------------------------------------------------ the Half Moon Battery
HC, HR = (62.0, 2.0), 18.0
ARC = [(HC[0] + HR * math.cos(math.radians(t)), HC[1] + HR * math.sin(math.radians(t))) for t in range(-85, 86, 5)]
K.solid('dark', ARC, CR - 6.0, CR + 9.0)
for r0, r1, z0, z1 in ((HR, HR + 0.5, CR + 6.3, CR + 6.9), (HR, HR + 0.25, CR + 8.6, CR + 9.0)):       # the cordon and the coping
    ring_o = [(HC[0] + r1 * math.cos(math.radians(t)), HC[1] + r1 * math.sin(math.radians(t))) for t in range(-85, 86, 5)]
    ring_i = [(HC[0] + (r0 - 0.3) * math.cos(math.radians(t)), HC[1] + (r0 - 0.3) * math.sin(math.radians(t))) for t in range(85, -86, -5)]
    K.solid('trim', ring_o + ring_i, z0, z1)
for k in range(17):                                                    # merlons round the curve, guns in the embrasures
    t = math.radians(-76 + 9.5 * k)
    K.turned_box('dark', HC[0] + (HR - 0.6) * math.cos(t), HC[1] + (HR - 0.6) * math.sin(t), 2.6, 1.2, CR + 8.9, CR + 10.7, t + math.pi / 2)
for t in (-33.25, -4.75, 23.75):
    a = math.radians(t)
    cannon(HC[0] + (HR - 3.0) * math.cos(a), HC[1] + (HR - 3.0) * math.sin(a), CR + 9.0, a)

# ------------------------------------------------------------------ the gatehouse and its turrets, onto the Esplanade
K.box('stone', 88.0, -4.0, 98.0, 14.0, CR - 3.0, CR + 14.0)
K.band('trim', [(88.0, -4.0), (98.0, -4.0), (98.0, 14.0), (88.0, 14.0)], CR + 13.0, CR + 13.8, 0.5)
K.merlons([(88.0, -4.0), (98.0, -4.0), (98.0, 14.0), (88.0, 14.0)], CR + 13.8, closed=True, w=1.2, h=1.4, step=2.3, depth=0.9, role='stone')
K.hip('roof', 89.0, -3.0, 97.0, 13.0, CR + 13.5, 3.4, over=0.0)
K.portal(98.0, 5.0, CR, 4.2, 6.0, 1.0, 0.0, orders=2, shape='round', frame='trim', inner='dark', door='door')
for y in (1.5, 8.5):
    K.window(98.0, y, CR + 8.6, 1.3, 2.4, 1.0, 0.0, frame='trim', glass='glass', depth=0.6)
K.relief('trim', 98.0, 5.0, 1.0, 0.0, -0.1, 0.45, [(-1.4, CR + 8.4), (1.4, CR + 8.4), (1.4, CR + 11.3), (0.0, CR + 12.0), (-1.4, CR + 11.3)])
for k, y in enumerate((-3.6, 13.6)):
    base = PL.p(98.6, y, CR - 3.0)
    lathe(f'gateTurret{k}', M['sandstoneE'], [(2.3 * S, 0.0), (2.3 * S, 17.0 * S), (2.8 * S, 17.7 * S), (2.8 * S, 18.2 * S), (0.0, 18.2 * S)], base, segs=24)
    lathe(f'gateTurretCap{k}', M['slateE'], [(3.0 * S, 0.0), (1.2 * S, 3.5 * S), (0.0, 6.4 * S)], PL.p(98.6, y, CR + 15.2), segs=24)
    for z in (CR + 4.0, CR + 9.5):
        K.window(98.6 + 2.3 * math.cos(-0.5), y + 2.3 * math.sin(-0.5), z, 0.6, 1.3, math.cos(-0.5), math.sin(-0.5), frame='trim', glass='glass', bars=False, depth=0.5)


# ------------------------------------------------------------------ the buildings round Crown Square and along the summit
def building(x0, x1, y0, y1, h, ridge='x', rise=None, wall='stone', crow=True, hip=False, floors=None, bay=3.3, faces=('n', 'e'),
             win=(1.3, 2.2), shape='rect', chim=(), courses=10):
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    ze = CR + h
    K.box(wall, x0, y0, x1, y1, CR - 1.0, ze)
    K.band('trim', outline, CR - 1.0, CR + 0.9, 0.3)                                    # the plinth
    K.band('trim', outline, ze - 0.6, ze, 0.4)                                          # the eaves course
    floors = floors or max(1, int((h - 1.5) / 3.6))
    storey = (h - 1.5) / floors
    for f in range(1, floors):
        K.string_course('trim', outline, CR + 0.7 + f * storey, out=0.2, h=0.3)
    for face in faces:
        ax, ay, bx, by, nx, ny = {'n': (x0, y1, x1, y1, 0.0, 1.0), 'e': (x1, y0, x1, y1, 1.0, 0.0),
                                  's': (x0, y0, x1, y0, 0.0, -1.0), 'w': (x0, y0, x0, y1, -1.0, 0.0)}[face]
        n = max(1, int((math.hypot(bx - ax, by - ay) - 1.5) / bay))
        for k in range(n):
            t = (k + 0.5) / n
            for f in range(floors):
                K.window(ax + (bx - ax) * t, ay + (by - ay) * t, CR + 1.3 + f * storey, win[0], win[1], nx, ny, shape=shape, frame='trim', glass='glass', depth=0.6)
    if hip:
        K.hip('roof', x0, y0, x1, y1, ze - 0.2, rise or 0.3 * min(x1 - x0, y1 - y0), over=0.5)
    else:
        across = (y0, y1) if ridge == 'x' else (x0, x1)
        rise = rise or 0.62 * (across[1] - across[0])
        prof = coursed_profile(across[0] - 0.5, across[1] + 0.5, ze - 0.3, (across[0] + across[1]) / 2, ze + rise, courses, 0.2)
        over = 0.0 if crow else 0.5
        if ridge == 'x':
            K.prism_x('roof', x0 - over, x1 + over, prof)
            ends = ((x1, y0, x1, y1), (x0, y1, x0, y0))
        else:
            K.prism_y('roof', y0 - over, y1 + over, prof)
            ends = ((x1, y1, x0, y1), (x0, y0, x1, y0))
        if crow:
            for e in ends:
                K.stepped_gable(wall, *e, ze - 0.3, rise + 1.6, steps=5, d0=-0.45, d1=0.45, coping='trim')
    for cx, cy in chim:
        K.chimney(cx, cy, ze - 0.5, (rise or 4.0) + 2.8, w=1.5, role=wall, cap='trim')


building(36.0, 54.0, -24.0, 10.0, 18.5, ridge='y', rise=9.5, floors=4, chim=((40.0, -14.0), (50.0, -2.0)))          # the Royal Palace
building(4.0, 34.0, -30.0, -18.0, 12.5, ridge='x', floors=1, bay=4.2, faces=('n',), win=(1.9, 6.6), shape='round')   # the Great Hall
building(4.0, 34.0, 8.0, 20.0, 14.0, ridge='x', wall='dark', floors=1, bay=4.6, win=(1.8, 7.2), shape='round')          # the War Memorial
building(15.0, 23.0, 19.0, 27.0, 15.0, ridge='y', wall='dark', floors=1, faces=('n',), win=(2.6, 8.6), shape='round')    # its shrine
building(-10.0, 0.0, -24.0, 4.0, 12.5, ridge='y', crow=False, floors=3, chim=((-5.0, -16.0), (-5.0, -4.0)))          # the Queen Anne Building
building(-16.0, 2.0, -46.0, -36.0, 12.5, ridge='x', floors=3, chim=((-13.0, -41.0), (-1.0, -41.0)))                    # the Governor's House
building(-64.0, -18.0, -50.0, -36.0, 22.0, hip=True, rise=5.5, floors=6, bay=3.0, chim=((-52.0, -43.0), (-41.0, -43.0), (-30.0, -43.0)))   # the New Barracks
building(-52.0, -24.0, 20.0, 30.0, 12.5, ridge='x', crow=False, floors=3, chim=((-45.0, 25.0), (-31.0, 25.0)))       # the Military Hospital
building(-80.0, -67.0, -8.0, 14.0, 11.5, hip=True, rise=4.5, floors=3, chim=((-73.5, -2.0), (-73.5, 8.0)))           # the Ordnance building

# the palace's tower: its corbelled parapet, the lead ogee cap, the flagpole and the saltire
K.box('stone', 50.0, 4.0, 58.0, 12.0, CR - 1.0, CR + 30.0)
K.string_course('trim', [(50.0, 4.0), (58.0, 4.0), (58.0, 12.0), (50.0, 12.0)], CR + 19.2, out=0.25, h=0.35)
K.band('trim', [(50.0, 4.0), (58.0, 4.0), (58.0, 12.0), (50.0, 12.0)], CR + 29.0, CR + 30.0, 0.6)
for z in (CR + 21.0, CR + 25.5):
    K.window(54.0, 12.0, z, 1.1, 2.0, 0.0, 1.0, frame='trim', glass='glass', depth=0.6)
    K.window(58.0, 8.0, z, 1.1, 2.0, 1.0, 0.0, frame='trim', glass='glass', depth=0.6)
lathe('palaceTowerCap', M['lead'], [(v[0] * S, v[1] * S) for v in ((4.9, 0.0), (4.9, 0.5), (4.3, 1.6), (2.6, 3.6), (1.6, 5.0), (0.7, 6.6), (0.35, 7.4), (0.0, 7.6))],
      PL.p(54.0, 8.0, CR + 30.0), segs=8)
cylinder('flagpole', M['white'], 0.14 * S, 9.0 * S, PL.p(54.0, 8.0, CR + 37.4), segs=8)
K.prism_y('blue', 7.9, 8.1, [(54.15, CR + 43.0), (58.9, CR + 43.0), (58.9, CR + 46.1), (54.15, CR + 46.1)])
for (xa, za), (xb, zb) in (((54.15, 43.0), (58.9, 46.1)), ((54.15, 46.1), (58.9, 43.0))):        # the saltire's two bars
    K.prism_y('white', 7.85, 8.15, [(xa, CR + za - 0.32), (xb, CR + zb - 0.32), (xb, CR + zb + 0.32), (xa, CR + za + 0.32)])

# St Margaret's Chapel, its apse to the east, and Mons Meg beside it
building(-20.0, -11.0, 30.0, 35.5, 6.0, ridge='x', crow=False, floors=1, bay=3.0, faces=('n',), win=(0.7, 1.5), shape='round', rise=3.4)
lathe('chapelApse', M['sandstoneE'], [(2.75 * S, 0.0), (2.75 * S, 6.7 * S), (0.0, 6.7 * S)], PL.p(-11.0, 32.75, CR - 1.0), segs=24)
lathe('chapelApseRoof', M['slateE'], [(3.1 * S, 0.0), (0.0, 2.8 * S)], PL.p(-11.0, 32.75, CR + 5.5), segs=24)
cannon(-4.0, 38.6, CR, math.pi / 2 + 0.1, length=5.2, r=0.9)

for y0, y1 in ((-14.0, -12.6), (20.6, 22.0)):                         # the Esplanade's low walls
    for X0 in range(100, 110, 2):
        X1 = X0 + 2.0
        K.solid('dark', [(X0, y0), (X1, y0), (X1, y1), (X0, y1)], esplanade(X0, 4.0) - 2.0, max(esplanade(X0, 4.0), esplanade(X1, 4.0)) + 1.1)
K.build({'stone': M['sandstoneE'], 'dark': M['sandstoneDark'], 'trim': M['edTrim'], 'roof': M['slateE'], 'glass': M['window'],
         'door': M['door'], 'carriage': M['carriage'], 'blue': M['blue'], 'white': M['white']}, name='edin')

# ------------------------------------------------------------------ a few trees at the rock's foot, and people
FOOT = []
for s0, n in ((22.0, 3), (58.0, 4), (110.0, 3), (165.0, 4), (205.0, 3), (260.0, 3), (320.0, 4), (390.0, 3)):      # clumps of trees hugging the rock's foot
    ex, ey, nx, ny = edge_at(s0)
    for q in range(n):
        w0, dmax = REACH_TAB[int((s0 % PERIM) / 0.5)]
        dd = min(1.1 * w0, dmax) + srng.uniform(1.0, 5.0)
        u = srng.uniform(-6.0, 6.0)
        FOOT.append((ex + nx * dd - ny * u, ey + ny * dd + nx * u, srng.uniform(8.5, 12.0)))
for k, (X, Y, h) in enumerate(FOOT):
    x, y = PL.xy(X, Y)
    if math.hypot(x, y) + 0.45 * h * S > 1.3:
        continue
    tree(f'foot{k}', x, y, h=h * S, r=0.45 * h * S, z=G + H(x, y))
SHIRTS = ('red', 'blue', 'yellow', 'green', 'white')
for k, (X, Y) in enumerate(((102.0, 2.0), (104.0, 10.0), (106.0, -4.0), (108.0, 14.0), (101.0, 16.0), (14.0, -4.0), (24.0, 2.0), (28.0, -10.0), (-24.0, 0.0))):
    x, y = PL.xy(X, Y)
    person(f'p{k}', x, y, rng.random() * 6, SHIRTS[k % 5], z=G + H(x, y), scale=PL.people_scale(2.0))

TURN = Matrix.Rotation(math.radians(160.0), 4, 'Z')
for ob in bpy.data.objects:
    if ob not in BEFORE:
        ob.matrix_world = TURN @ ob.matrix_world
render('edinburgh-castle')

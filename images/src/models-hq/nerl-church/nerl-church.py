# The Church of the Intercession on the Nerl in the high-quality look (hq.py, parts.py), laid out in
# metres: the small white limestone church of 1165 on its grassy mound in the water meadows. Its walls
# in fine courses on a moulded plinth, each side divided into three bays by pilasters with attached
# half-columns and capitals; the band of blind arches on little columns and corbels round its middle;
# perspective portals in four orders on the west, south and north; slit windows with splayed frames;
# a round-arched zakomara crowning each bay with its moulded rim and carvings in it (King David
# enthroned between lions and birds, griffins, masks); the metal roof following the arches; the three
# round apses with half-columns, blind arches, windows and conch roofs; the drum with its windows,
# half-columns and arched frieze, the grey onion dome and the gold cross. Round it a stone apron, the
# mound, a path climbing it from the meadow, the oxbow pond in front with reeds, weeping willows, people.
# Run: blender -b --factory-startup -P nerl-church.py -- nerl-church-1024.png 1024 nerl-church.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1165)
FD = (0.451, -0.8925)                                       # towards the camera once the tile is turned
PL = Plan(0.085, origin=(4.0 * FD[0], 4.0 * FD[1]))
S = PL.S
HW = 5.0                 # half the church's width
ZS = 11.6                # where the zakomaras spring
MOUND = 2.6              # the mound's top above the meadow
BAYS = [(-3.45, 1.5), (0.0, 1.95), (3.45, 1.5)]                # each bay's middle along a side, and its zakomara's radius

M['neStone'] = cavity(ashlar('neStone', '#f0ebe1', '#dbd4c6', '#e8e2d6', 1.3, 0.5, S), 0.03, 0.6)
M['neTrim'] = cavity(material('neTrim', '#f6f2ea', 0.65, vary='#eee9df', vary_scale=10, bump=0.1, bump_scale=160), 0.02, 0.6)
M['neCarve'] = cavity(material('neCarve', '#e6dfd0', 0.7, vary='#ddd5c4', vary_scale=14, bump=0.3, bump_scale=200), 0.03, 0.5)
M['neRecess'] = material('neRecess', '#d2cbbd', 0.8)
M['neShade'] = material('neShade', '#3a3631', 0.85)
M['neGlass'] = material('neGlass', '#3a4552', 0.3, vary='#465466', vary_scale=4)
M['neDoor'] = material('neDoor', '#5d3f29', 0.7)
for ax in ('X', 'Y', 'Z'):
    M['neRoof' + ax] = cavity(banded(material('neRoof' + ax, '#7d8786', 0.4, vary='#737d7c', vary_scale=8, metallic=0.4), ax, 0.314 / (0.55 * S), strength=0.4),
                              0.02, 0.6)
M['neDome'] = material('neDome', '#6d7578', 0.35, vary='#646c6f', vary_scale=6, metallic=0.5)
M['neGrass'] = material('neGrass', '#6da447', 0.88, vary='#7cb153', vary_scale=12, bump=0.35, bump_scale=200)
M['neMeadow'] = material('neMeadow', '#86ad4f', 0.9, vary='#9dbb5e', vary_scale=16, bump=0.4, bump_scale=220)
M['neApron'] = ashlar('neApron', '#dcd5c7', '#bcb3a3', '#d2cabb', 1.1, 1.1, S)
M['nePath'] = material('nePath', '#cbbd9f', 0.95, vary='#bdae8f', vary_scale=60, bump=0.35, bump_scale=300)
M['neBank'] = material('neBank', '#7d7354', 0.95, vary='#6d6448', vary_scale=40, bump=0.4, bump_scale=260)
M['neWater'] = material('neWater', '#5b8ca6', 0.08, vary='#6b9bb3', vary_scale=3)
M['neReed'] = material('neReed', '#7f9a4a', 0.8, vary='#a3a560', vary_scale=20)
M['neWillow'] = material('neWillow', '#8fb35a', 0.8, vary='#a4c26c', vary_scale=18, bump=0.5, bump_scale=200)


# ------------------------------------------------------------------ the ground: the mound, the meadow, the pond, the path
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def fl(X, Y):
    """Distance towards the camera and across."""
    return X * FD[0] + Y * FD[1], -X * FD[1] + Y * FD[0]


def to_xy(f, l):
    return f * FD[0] - l * FD[1], f * FD[1] + l * FD[0]


def pond_edge(l):
    """The pond's middle line (distance towards the camera) and half its width, `l` across."""
    return 13.0 + 0.03 * l * l, 2.3 * math.sqrt(max(0.0, 1.0 - (l / 8.0) ** 2))


PATH = [(-12.5, -11.5), (-7.5, -9.6), (-3.0, -7.9), (0.0, -6.6)]


def path_dist(X, Y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - ax - dx * t, Y - ay - dy * t))
    return best


def H(X, Y):
    f, l = fl(X, Y)
    mid, half = pond_edge(l)
    inside = half - abs(f - mid)
    z = MOUND * smooth((11.0 - math.hypot(X - 0.8, Y)) / 3.6)
    z += 0.15 * math.sin(X / 4.0 + 0.7) * math.sin(Y / 5.0 + 0.2)
    return z - 1.1 * smooth(inside / 1.3) if half > 0 else z


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    f, l = fl(X, Y)
    mid, half = pond_edge(l)
    if half > 0 and abs(f - mid) < half + 0.5:
        return 4
    if max(abs(X), abs(Y)) < HW + 1.6 or (0 < X < HW + 4.3 and abs(Y) < HW + 1.6):
        return 2
    if path_dist(X, Y) < 0.85:
        return 3
    return 0 if math.hypot(X - 0.8, Y) < 11.0 else 1


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['neGrass'], M['neMeadow'], M['neApron'], M['nePath'], M['neBank']], pick, rings=300, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
Z0 = MOUND                                                         # the church's floor


# ------------------------------------------------------------------ shared pieces
def circle(x, y, r, n=10):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def ring(name, mat, prof, z0, cx, cy, segs=48, smooth_=False):
    return lathe(name, mat, [(r * S, z * S) for r, z in prof], PL.p(cx, cy, z0), segs=segs, smooth=smooth_)


def half_column(x, y, z0, z1, r=0.16):
    """An attached half-column: its shaft, base and capital."""
    K.solid('trim', circle(x, y, r), z0, z1)
    K.solid('trim', circle(x, y, r * 1.6, 8), z0 - 0.25, z0)
    K.solid('trim', circle(x, y, r * 1.8, 8), z1, z1 + 0.3)


def side_frame(nx, ny):
    """A side's face: a function from (u along it, d out from it) to a plan point."""
    tx, ty = -ny, nx

    def at(u, d=0.0):
        return HW * nx + tx * u + nx * d, HW * ny + ty * u + ny * d
    return at


# ------------------------------------------------------------------ the walls, bays and their ornament
K.box('stone', -HW, -HW, HW, HW, Z0 - 0.5, Z0 + ZS - 0.15)
K.band('trim', [(-HW, -HW), (HW, -HW), (HW, HW), (-HW, HW)], Z0 - 0.3, Z0 + 0.7, 0.3)
K.band('trim', [(-HW, -HW), (HW, -HW), (HW, HW), (-HW, HW)], Z0 + 0.69, Z0 + 0.9, 0.15)
SIDES = [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)]
for nx, ny in SIDES:
    at = side_frame(nx, ny)
    east = nx > 0
    for u in (-HW + 0.5, -1.95, 1.95, HW - 0.5):
        x, y = at(u)
        K.relief('stone', x, y, nx, ny, -0.2, 0.25, [(-0.5, Z0 + 0.7), (0.5, Z0 + 0.7), (0.5, Z0 + ZS), (-0.5, Z0 + ZS)])
        hx, hy = at(u, 0.38)
        half_column(hx, hy, Z0 + 0.95, Z0 + ZS - 0.35)
    for k, (bu, r) in enumerate(BAYS):
        # the zakomara: the wall's arched top, its moulded rim, the roof following it
        x, y = at(bu)
        arch = [(r * math.cos(math.pi * j / 16), Z0 + ZS + r * math.sin(math.pi * j / 16)) for j in range(17)]
        K.relief('stone', x, y, nx, ny, -0.9, 0.0, [(-r, Z0 + ZS - 0.2), (r, Z0 + ZS - 0.2)] + arch[1:-1])
        K.relief('trim', x, y, nx, ny, -0.1, 0.3, [(u, Z0 + ZS - 0.15 + z) for u, z in K.arch_band(2 * r + 0.5, r + 0.25, 2 * r - 0.05, r - 0.02, 'round')])
        ro = r + 0.12
        prof = [(-ro, Z0 + ZS - 0.45)] + [(ro * math.cos(math.pi * (1 - j / 16)), Z0 + ZS - 0.15 + ro * math.sin(math.pi * (1 - j / 16))) for j in range(17)] + \
               [(ro, Z0 + ZS - 0.45)]
        reach = 2 * HW + 0.3 if k == 1 else 3.5
        d0, d1 = HW + 0.15, HW + 0.15 - reach
        if nx:
            K.prism_x('roofX', min(nx * d0, nx * d1), max(nx * d0, nx * d1), [(nx * bu + u, z) for u, z in prof])
        else:
            K.prism_y('roofY', min(ny * d0, ny * d1), max(ny * d0, ny * d1), [(-ny * bu + u, z) for u, z in prof])
        # the carvings in the zakomara
        cx, cy = at(bu, 0.05)
        if k == 1:
            K.blob('carve', cx, cy, Z0 + ZS + 0.75, 0.42, 1.45)
            K.blob('carve', cx, cy, Z0 + ZS + 1.45, 0.2, 1.1)
            for sgn in (-1, 1):
                lx, ly = at(bu + sgn * 1.05, 0.05)
                K.blob('carve', lx, ly, Z0 + ZS + 0.4, 0.3, 0.8)
                K.blob('carve', lx, ly, Z0 + ZS + 0.72, 0.18, 1.0)
        else:
            for sgn in (-1, 1):
                lx, ly = at(bu + sgn * 0.6, 0.05)
                K.blob('carve', lx, ly, Z0 + ZS + 0.45, 0.32, 0.85)
                K.blob('carve', lx, ly, Z0 + ZS + 0.85, 0.16, 1.0)
        mx, my = at(bu, 0.25)
        K.blob('carve', mx, my, Z0 + ZS + r + 0.05, 0.16, 1.0)
        # the band of blind arches on little columns round the middle
        ua, ub = bu - (r - 0.35 if k != 1 else 1.5), bu + (r - 0.35 if k != 1 else 1.5)
        if not east:
            n = 5 if k == 1 else 4
            for j in range(n):
                ox, oy = at(ua + (ub - ua) * (j + 0.5) / n)
                K.opening('recess', ox, oy, Z0 + 5.45, (ub - ua) / n - 0.2, 1.3, nx, ny, 'round', 0.18)
            for j in range(n + 1):
                ox, oy = at(ua + (ub - ua) * j / n, 0.06)
                K.solid('trim', circle(ox, oy, 0.07, 6), Z0 + 5.35, Z0 + 6.55)
                K.blob('carve', *at(ua + (ub - ua) * j / n, 0.12), Z0 + 5.25, 0.12, 1.0)
        # windows: a slit in each bay over the band, the lower ones in the side bays, the portal in the middle
        if not east:
            wx, wy = at(bu)
            K.opening('trim', wx, wy, Z0 + 7.45, 1.0, 2.55, nx, ny, 'round', 0.3)
            K.opening('recess', wx, wy, Z0 + 7.55, 0.75, 2.35, nx, ny, 'round', 0.38)
            K.opening('glass', wx, wy, Z0 + 7.7, 0.45, 2.0, nx, ny, 'round', 0.46)
        if k != 1 and not east:
            wx, wy = at(bu)
            K.opening('recess', wx, wy, Z0 + 2.55, 0.7, 2.0, nx, ny, 'round', 0.3)
            K.opening('glass', wx, wy, Z0 + 2.7, 0.4, 1.7, nx, ny, 'round', 0.38)
        elif not east:
            px, py = at(0.0)
            K.portal(px, py, Z0 + 0.5, 1.5, 3.0, nx, ny, orders=4, shape='round', frame='trim', inner='recess', door='door', step=0.33)
    ax_, ay_ = at(-HW - 0.05)
    bx_, by_ = at(HW + 0.05)
    K.relief('trim', (ax_ + bx_) / 2, (ay_ + by_) / 2, nx, ny, -0.1, 0.3, [(-HW - 0.3, Z0 + 5.05), (HW + 0.3, Z0 + 5.05), (HW + 0.3, Z0 + 5.3), (-HW - 0.3, Z0 + 5.3)])
    K.relief('trim', (ax_ + bx_) / 2, (ay_ + by_) / 2, nx, ny, -0.1, 0.28, [(-HW - 0.3, Z0 + 6.85), (HW + 0.3, Z0 + 6.85), (HW + 0.3, Z0 + 7.05), (-HW - 0.3, Z0 + 7.05)])

# ------------------------------------------------------------------ the three apses
for ay, r, h in ((0.0, 2.2, 10.4), (-3.45, 1.35, 9.4), (3.45, 1.35, 9.4)):
    ring(f'apse{ay:.0f}', M['neStone'], [(r, -0.5), (r, h), (0.0, h)], Z0, HW, ay)
    ring(f'apsePlinth{ay:.0f}', M['neTrim'], [(r + 0.3, -0.5), (r + 0.3, 0.7), (r + 0.15, 0.85), (0.0, 0.85)], Z0, HW, ay)
    for z0, z1, out in ((5.05, 5.3, 0.25), (6.85, 7.05, 0.22), (h - 0.35, h, 0.3)):
        ring(f'apseBand{ay:.0f}{z0:.0f}', M['neTrim'], [(r + out, 0.0), (r + out, z1 - z0), (0.0, z1 - z0)], Z0 + z0, HW, ay)
    ring(f'apseRoof{ay:.0f}', M['neRoofZ'], [((r + 0.25) * math.cos(math.pi / 2 * j / 10), (r + 0.25) * 0.85 * math.sin(math.pi / 2 * j / 10)) for j in range(11)],
         Z0 + h, HW, ay, smooth_=True)
    for a in (-60.0, -20.0, 20.0, 60.0):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        half_column(HW + (r + 0.08) * c, ay + (r + 0.08) * s_, Z0 + 0.95, Z0 + h - 0.45, 0.14)
    for a in (-40.0, 0.0, 40.0) if r > 2 else (-30.0, 30.0):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        K.opening('recess', HW + r * c, ay + r * s_, Z0 + 5.45, 0.55, 1.3, c, s_, 'round', 0.18)
    K.opening('trim', HW + r, ay, Z0 + 7.4, 0.9, 2.3, 1.0, 0.0, 'round', 0.3)
    K.opening('glass', HW + r, ay, Z0 + 7.6, 0.4, 1.9, 1.0, 0.0, 'round', 0.42)

# ------------------------------------------------------------------ the drum, the dome, the cross
K.box('stone', -2.6, -2.6, 2.6, 2.6, Z0 + ZS + 1.0, Z0 + ZS + 2.8)
K.band('trim', [(-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6)], Z0 + ZS + 2.55, Z0 + ZS + 2.8, 0.2)
DZ0, DZ1 = Z0 + ZS + 2.8, Z0 + ZS + 9.4
ring('drum', M['neStone'], [(2.15, -0.2), (2.15, DZ1 - DZ0), (0.0, DZ1 - DZ0)], DZ0, 0.0, 0.0)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    c, s_ = math.cos(a), math.sin(a)
    K.opening('trim', 2.15 * c, 2.15 * s_, DZ0 + 1.5, 0.8, 2.9, c, s_, 'round', 0.3)
    K.opening('glass', 2.15 * c, 2.15 * s_, DZ0 + 1.65, 0.4, 2.55, c, s_, 'round', 0.42)
    b = 2 * math.pi * k / 8
    half_column(2.27 * math.cos(b), 2.27 * math.sin(b), DZ0 + 0.6, DZ1 - 1.2, 0.12)
for k in range(24):
    a = 2 * math.pi * (k + 0.5) / 24
    K.opening('recess', 2.15 * math.cos(a), 2.15 * math.sin(a), DZ1 - 0.95, 0.4, 0.6, math.cos(a), math.sin(a), 'round', 0.16)
ring('drumCornice', M['neTrim'], [(2.15, 0.0), (2.38, 0.0), (2.55, 0.25), (2.55, 0.45), (0.0, 0.45)], DZ1 - 0.25, 0.0, 0.0)
ring('dome', M['neDome'], [(2.3, 0.0), (2.5, 0.55), (2.48, 1.25), (2.1, 2.05), (1.35, 2.7), (0.55, 3.1), (0.18, 3.4), (0.0, 3.5)], DZ1 + 0.15, 0.0, 0.0,
     segs=48, smooth_=True)
CZ = DZ1 + 3.55
K.box('gold', -0.08, -0.08, 0.08, 0.08, CZ, CZ + 2.8)
K.box('gold', -0.75, -0.07, 0.75, 0.07, CZ + 1.85, CZ + 2.02)
K.box('gold', -0.4, -0.07, 0.4, 0.07, CZ + 2.35, CZ + 2.48)
K.box('gold', -0.5, -0.07, 0.5, 0.07, CZ + 0.85, CZ + 0.98)
K.blob('gold', 0.0, 0.0, CZ + 0.1, 0.22, 1.0)

# ------------------------------------------------------------------ reeds round the pond, weeping willows, people
bm = K.bm('reed')
for k in range(130):
    l = rng.uniform(-7.6, 7.6)
    mid, half = pond_edge(l)
    if half < 0.4:
        continue
    f = mid + rng.choice((-1, 1)) * (half - rng.uniform(-0.2, 0.6))
    X, Y = to_xy(f, l)
    if PL.r(X, Y) > PL.reach - 1.0:
        continue
    z = max(H(X, Y), -0.35)
    for j in range(3):
        a, tilt = rng.uniform(0, 2 * math.pi), rng.uniform(-0.25, 0.25)
        ht = rng.uniform(0.7, 1.3)
        mt = Matrix.Translation(PL.p(X + rng.uniform(-0.2, 0.2), Y + rng.uniform(-0.2, 0.2), z + ht * 0.45)) @ Matrix.Rotation(a, 4, 'Z') @ \
             Matrix.Rotation(tilt, 4, 'X') @ Matrix.Diagonal((0.05 * S, 0.05 * S, ht * 0.5 * S, 1.0))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mt)


def willow(x, y, h, seed):
    """A weeping willow: its leaning trunk and its crown falling in curtains."""
    wr = random.Random(seed)
    z = H(x, y)
    tube(f'willowTrunk{seed}', M['trunk'], [PL.p(x, y, z), PL.p(x + 0.3, y + 0.2, z + h * 0.45), PL.p(x + 0.5, y + 0.1, z + h * 0.7)], 0.35 * S)
    for j in range(16):
        a = 2 * math.pi * j / 16 + wr.uniform(-0.2, 0.2)
        rr = wr.uniform(1.3, 2.6)
        K.blob('willow', x + 0.4 + rr * math.cos(a), y + 0.1 + rr * math.sin(a), z + h * wr.uniform(0.5, 0.75), wr.uniform(0.9, 1.2), 1.9)
    for j in range(5):
        K.blob('willow', x + 0.4 + wr.uniform(-1.2, 1.2), y + 0.1 + wr.uniform(-1.2, 1.2), z + h * 0.88, 1.5, 1.0)


for f, l, h, seed in ((11.0, -11.0, 8.5, 1), (11.0, 11.0, 9.0, 2), (-3.0, -9.5, 9.5, 3), (-3.5, 9.5, 8.0, 4)):
    X, Y = to_xy(f, l)
    if PL.r(X, Y) < PL.reach - 4.2:
        willow(X, Y, h, seed)

spots = [(-9.5, -10.4, H(-9.5, -10.4)), (-5.5, -8.9, H(-5.5, -8.9)), (2.6, -6.2, Z0), (-6.0, -3.0, Z0), (7.2, -5.2, Z0)]
K.people(spots, PL.people_scale(1.0), seed=1165)
LS = [-8.0 + 16.0 * j / 40 for j in range(41)]
water = [to_xy(pond_edge(l)[0] - 0.97 * pond_edge(l)[1], l) for l in LS] + [to_xy(pond_edge(l)[0] + 0.97 * pond_edge(l)[1], l) for l in reversed(LS)]
K.clipped('water', water, -1.2, -0.35)

K.build({'stone': M['neStone'], 'trim': M['neTrim'], 'carve': M['neCarve'], 'recess': M['neRecess'], 'shade': M['neShade'], 'glass': M['neGlass'],
         'door': M['neDoor'], 'roofX': M['neRoofX'], 'roofY': M['neRoofY'], 'gold': M['gold'], 'reed': M['neReed'], 'willow': M['neWillow'],
         'water': M['neWater']})

R = Matrix.Rotation(math.radians(-58.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('nerl-church')

# Mycenae in the high-quality look (hq.py, parts.py, scenery.py), the Lion Gate the hero: its two great
# monolith jambs and lintel of dressed conglomerate, the relieving triangle above them filled by the grey
# relief slab, the two lions rearing at the column on its altars carved standing out from it; before it the
# approach court between the ashlar wall on its left and the bastion on its right. From the gate the
# Cyclopean walls run back round the rocky hill, huge irregular blocks stacked dry, their tops broken, dying
# into the slope; inside, Grave Circle A's double ring of upright slabs and its shaft graves, and on the summit
# the palace's foundations, the megaron's hearth. Dry grass, scrub, olives in groups, a few cypresses; the hill
# comes down inside the rim. The gate drawn half as large again as it is, so it leads.
# Run: blender -b --factory-startup -P mycenae.py -- mycenae-1024.png 1024 mycenae.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.05
PK = Plan(S)
TH = math.radians(-10.0)
CT, ST = math.cos(TH), math.sin(TH)
OX, OY = 0.0, 0.0
GATE = (0.0, -4.0)                            # the threshold's middle, the gate's face to -v
GS = 1.5                                      # the gate drawn half as large again
LEFT = [(-18.0, 18.0), (-19.5, 10.0), (-14.5, 4.0), (-7.6, 1.2)]      # the walls' lines, the inside on their left
RIGHT = [(7.0, -1.0), (13.5, -3.0), (18.5, 5.0), (19.5, 14.0)]
GC = (7.0, 8.0)                               # Grave Circle A
PALACE = (-4.0, 16.0)
COURT = (-4.7, 4.7, -21.0, -4.0)
INSIDE_PATH = [(0.0, -1.0), (2.0, 4.0), (0.0, 10.0), (-3.0, 12.5)]
OUT_PATH = ((0.0, -20.0), (-7.0, -26.5))
CYPRESSES = [(-22.0, -3.0, 11.0), (-20.6, -5.6, 9.0), (22.5, -7.5, 10.5), (23.6, -4.6, 8.5), (21.4, -10.0, 9.0)]


def to_tile(u, v):
    return (OX + (u * CT - v * ST) * S, OY + (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = (x - OX) / S, (y - OY) / S
    return (u * CT + v * ST, -u * ST + v * CT)


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[1] + m and r[2] - m < v < r[3] + m


def seg_d(u, v, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(u - a[0] - t * dx, v - a[1] - t * dy)


def poly_d(u, v, pts):
    return min(seg_d(u, v, a, b) for a, b in zip(pts, pts[1:]))


def hill(x, y):
    """The citadel's rocky hill rising to its summit behind the gate, coming down inside the rim."""
    u, v = to_local(x, y)
    z = 3.0 * sst(-30.0, -6.0, v) + 9.0 * sst(-2.0, 21.0, v + 3.0 * mnoise.noise(Vector((x * 2.0, y * 2.0, 1.3))))
    return S * z * (1.0 - sst(1.12, 1.42, math.hypot(x, y))) + 0.006 * mnoise.noise(Vector((x * 1.6, y * 1.6, 3.7)))


def zg(u, v):
    """The ground's height in metres."""
    return land.z(*to_tile(u, v)) / S


class Site:
    """The court's beaten floor, the ramp up inside, the path out down the slope."""
    order = 0

    def __init__(self, land):
        self.floor = land.mat(material('myFloor', '#c4b394', 0.95, vary='#b5a486', vary_scale=1.0 / (0.8 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if in_rect(u, v, COURT) or poly_d(u, v, INSIDE_PATH) < 1.8:
            return self.floor
        a, b = OUT_PATH
        t = max(0.0, min(1.0, ((u - a[0]) * (b[0] - a[0]) + (v - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)))
        if seg_d(u, v, a, b) < 2.2 * (1.0 - t):
            return self.floor
        return 0                                                         # dry grass even where steep: never a brown cut face

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 1.0
        if in_rect(u, v, (-8.0, 15.0, -22.0, 3.0), m) or poly_d(u, v, LEFT) < 3.5 + m or poly_d(u, v, RIGHT) < 3.5 + m:
            return False
        if math.hypot(u - GC[0], v - GC[1]) < 6.0 + m or in_rect(u, v, (PALACE[0] - 9.0, PALACE[0] + 9.0, PALACE[1] - 6.0, PALACE[1] + 6.0), m):
            return False
        if poly_d(u, v, INSIDE_PATH) < 2.0 + m or seg_d(u, v, *OUT_PATH) < 2.5 + m:
            return False
        return all(math.hypot(u - cu, v - cv) > 2.2 + m for cu, cv, _ in CYPRESSES)

    def dress(self):
        pass


land = Land(base=hill, grass=('#a8a364', '#b8b173'), earth='#9c8766')
site = land.add(Site(land))
land.build(rings=340, segs=1080)

# ------------------------------------------------------------------ materials
CONG = ashlar('myCong', '#bfae90', '#a39477', '#c8b89a', 1.3, 0.65, S)
RELIEF = cavity(material('myRelief', '#b9b3a7', 0.8, vary='#aea89c', vary_scale=1.0 / (0.5 * S), bump=0.3, bump_scale=1.0 / (0.06 * S)), 0.03, 0.55)


def boulder_mat(name, hexa, hexb):
    return cavity(material(name, hexa, 0.9, vary=hexb, vary_scale=1.0 / (0.7 * S), bump=0.6, bump_scale=1.0 / (0.12 * S)), 0.03, 0.6)


CYC1 = boulder_mat('myCyc1', '#b8aa90', '#a99b82')
CYC2 = boulder_mat('myCyc2', '#a99c85', '#9a8e78')
CYC3 = boulder_mat('myCyc3', '#c3b59b', '#b3a68d')
CORE = boulder_mat('myCore', '#8d8371', '#7f7666')
SLAB = boulder_mat('mySlab', '#d0c6b0', '#c2b8a2')
ROCK = scenery_rock('myRock', '#aea392', '#998f7f', scale=0.06, bump=0.6)
CYPRESS = material('myCypress', '#2f4c2c', 0.85, vary='#29432a', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.1 * S))
SHADE = material('myShade', '#2b2724', 0.95)
MATS = {'cong': CONG, 'relief': RELIEF, 'cyc1': CYC1, 'cyc2': CYC2, 'cyc3': CYC3, 'core': CORE, 'slab': SLAB, 'rock': ROCK,
        'shade': SHADE, 'dark': SHADE, 'trim': CONG, 'glass': SHADE}


def lathe_m(name, mat, prof, cx, cy, z0, segs=8, rot=22.5):
    base = PK.p(cx, cy, z0)
    m = Matrix.Translation(base) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation(-base)
    lathe(name, mat, [(r * S, z * S) for r, z in prof], base, segs=segs, matrix=m, smooth=False)


def place(build, u, v, a=0.0, z=0.0):
    """Builds a piece round its own origin, turns it by a in the scene's frame and sets it at (u, v), z (tile units) up."""
    before = set(bpy.data.objects)
    build()
    x, y = to_tile(u, v)
    mw = Matrix.Translation((x, y, z)) @ Matrix.Rotation(TH + a, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


# ------------------------------------------------------------------ the Lion Gate and its court
LION = [(-1.62, 0.02), (-1.12, 0.02), (-1.02, 0.42), (-0.86, 0.66), (-0.58, 0.86), (-0.52, 0.95), (-0.40, 0.66), (-0.30, 0.66),
        (-0.34, 1.25), (-0.36, 1.95), (-0.58, 2.02), (-0.78, 1.70), (-1.02, 1.20), (-1.22, 0.86), (-1.42, 0.55)]
ALTAR = [(-0.36, 0.0), (0.36, 0.0), (0.36, 0.56), (0.4, 0.56), (0.4, 0.66), (-0.4, 0.66), (-0.4, 0.56), (-0.36, 0.56)]
COLUMN = [(-0.12, 0.66), (0.12, 0.66), (0.17, 2.5), (0.26, 2.66), (0.25, 2.8), (-0.25, 2.8), (-0.26, 2.66), (-0.17, 2.5)]


def gate():
    K = Kit(PK)
    zl = -4.0
    H, ZL, ZT, ZA = 4.65, 6.15, 6.15, 11.05                              # the opening's top, the lintel's top, the triangle's foot and apex
    K.prism_y('cong', 0.0, 3.0, [(-5.3, zl), (-2.33, zl), (-2.1, H), (-5.3, H)])      # the two jambs, leaning in
    K.prism_y('cong', 0.0, 3.0, [(2.33, zl), (5.3, zl), (5.3, H), (2.1, H)])
    K.box('cong', -3.4, -0.12, 3.4, 3.0, H, ZL)                          # the lintel
    K.box('cong', -5.3, 0.0, -3.4, 3.0, H, ZL)
    K.box('cong', 3.4, 0.0, 5.3, 3.0, H, ZL)
    K.box('cong', -7.6, 0.0, -5.3, 3.0, zl, 12.4)
    K.box('cong', 5.3, 0.0, 7.6, 3.0, zl, 12.4)
    K.prism_y('cong', 0.0, 3.0, [(-5.3, ZT), (-2.7, ZT), (-0.05, ZA), (-0.05, 12.4), (-5.3, 12.4)])
    K.prism_y('cong', 0.0, 3.0, [(0.05, ZA), (2.7, ZT), (5.3, ZT), (5.3, 12.4), (0.05, 12.4)])
    K.box('cong', -0.05, 0.0, 0.05, 3.0, ZA, 12.4)
    K.box('cong', -2.6, 0.0, 2.6, 3.0, -0.4, 0.06)                       # the threshold
    K.box('shade', -2.4, 2.8, 2.4, 3.0, 0.0, H)                           # the dark of the passage beyond
    # the relief slab set back in the triangle, the lions and the column standing out from it
    K.prism_y('relief', 0.45, 1.4, [(-2.62, ZT), (2.62, ZT), (0.0, ZA - 0.05)])
    for sx in (-1.0, 1.0):
        pts = [(sx * u * GS, ZT + v * GS) for u, v in LION]
        if sx > 0:
            pts.reverse()
        K.prism_y('relief', 0.1, 0.45, pts)
    for prof in (ALTAR, COLUMN):
        K.prism_y('relief', 0.1, 0.45, [(u * GS, ZT + v * GS) for u, v in prof])
    # the court: the ashlar wall on its left, the bastion on its right, their tops a little broken
    K.box('cong', -7.6, -15.0, -4.7, 0.0, zl, 10.0)
    K.box('cong', 4.7, -17.0, 14.0, 0.0, zl, 11.0)
    rng = random.Random(5)
    for x0, x1, y0, y1, z in ((-7.6, -4.7, -15.0, 0.0, 10.0), (4.7, 14.0, -17.0, 0.0, 11.0)):
        y = y0
        while y < y1 - 0.5:
            w = rng.uniform(1.4, 2.6)
            K.box('cong', x0 + 0.1, y, x1 - 0.1, min(y + w, y1), z, z + rng.uniform(0.0, 0.7))
            y += w
    K.build(MATS, 'myGate')


# ------------------------------------------------------------------ the Cyclopean walls: huge irregular blocks, stacked dry
def cyclopean(pts, thick, h_near, h_far, seed):
    """Blocks along both faces of the walls' line (its first point the far end), each column of them set on the
    ground under it, their courses at random so no joint runs on; the rubble core between; the top broken and
    falling away to nothing at the far end."""
    def build():
        K = Kit(PK)
        rng = random.Random(seed)
        lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
        total = sum(lens)
        s0 = 0.0
        for (a, b), L in zip(zip(pts, pts[1:]), lens):
            dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            nx, ny = dy, -dx                                             # outward
            ang = math.atan2(dy, dx)
            tops = []
            for face in (1.0, -1.0):
                t = rng.uniform(-0.6, 0.0)
                while t < L:
                    w = rng.uniform(1.2, 2.5)
                    c = min(max(t + w / 2, 0.3), L - 0.3)
                    f = (s0 + c) / total
                    px, py = a[0] + dx * c, a[1] + dy * c
                    zo = zg(px + nx * (thick / 2 + 1.0), py + ny * (thick / 2 + 1.0))
                    zi = zg(px - nx * (thick / 2 + 1.0), py - ny * (thick / 2 + 1.0))
                    top = max(zo + h_far + (h_near - h_far) * f ** 1.4, zi + 0.4 + 1.2 * f) + rng.uniform(-0.5, 0.4)
                    tops.append(top)
                    z = min(zo, zi) - 1.0 if face > 0 else zi - 1.0
                    zbase = zo if face > 0 else zi
                    if top - zbase < 0.5:
                        t += w
                        continue
                    while z < top - 0.25:
                        h = min(rng.uniform(0.8, 1.6), top - z)
                        dep = rng.uniform(1.0, 1.6)
                        off = face * (thick / 2 - dep / 2 + rng.uniform(-0.05, 0.2))
                        K.turned_box(rng.choice(('cyc1', 'cyc1', 'cyc2', 'cyc3')), px + nx * off, py + ny * off, w * 0.95, dep,
                                     z, z + h * 0.95, ang + rng.uniform(-0.07, 0.07))
                        z += h
                    t += w
            mid = (a[0] + dx * L / 2, a[1] + dy * L / 2)
            zc = min(zg(a[0], a[1]), zg(b[0], b[1])) - 1.5
            K.turned_box('core', mid[0], mid[1], L + 0.6, thick - 0.9, zc, max(sum(tops) / len(tops) - 0.6, zc + 0.5), ang)
            s0 += L
        K.build(MATS, f'myCyc{seed}')
    return build


# ------------------------------------------------------------------ Grave Circle A, the palace's foundations, rocks, cypresses
def grave_circle():
    K = Kit(PK)
    rng = random.Random(11)
    for R in (4.0, 4.7):
        n = int(2 * math.pi * R / 0.85)
        for k in range(n):
            t = 2 * math.pi * k / n
            if abs(((t - math.radians(215.0)) + math.pi) % (2 * math.pi) - math.pi) < 0.25:
                continue                                                 # its entrance, towards the gate
            x, y = GC[0] + R * math.cos(t), GC[1] + R * math.sin(t)
            z = zg(x, y)
            K.turned_box('slab', x, y, 0.78, 0.26, z - 0.5, z + 1.1 + rng.uniform(-0.1, 0.1), t + math.pi / 2)
    zc = zg(*GC)
    for dx, dy, w, d, a in ((-1.6, 1.0, 1.6, 2.2, 0.3), (1.4, 1.4, 1.3, 2.0, -0.2), (-0.6, -1.8, 1.7, 1.8, 0.1), (1.8, -1.0, 1.2, 1.6, 0.5)):
        x, y = GC[0] + dx, GC[1] + dy
        K.turned_box('slab', x, y, w, d, zc - 0.3, zc + 0.25, a)
        K.turned_box('shade', x, y, w - 0.45, d - 0.45, zc + 0.2, zc + 0.27, a)
    K.build(MATS, 'myGraveCircle')


def palace():
    """The palace's footings on the summit: the megaron, its porch and hearth, rooms round a court."""
    K = Kit(PK)
    cx, cy = PALACE
    z = zg(cx, cy)
    walls = [((-7.0, -4.0), (7.0, -4.0)), ((7.0, -4.0), (7.0, 4.0)), ((7.0, 4.0), (-7.0, 4.0)), ((-7.0, 4.0), (-7.0, -4.0)),
             ((-2.0, -4.0), (-2.0, 4.0)), ((2.5, -4.0), (2.5, 1.0)), ((-7.0, 0.5), (-2.0, 0.5)), ((-1.0, -4.0), (-1.0, -6.5)),
             ((-6.0, -4.0), (-6.0, -6.5))]
    for (ax, ay), (bx, by) in walls:
        L = math.hypot(bx - ax, by - ay)
        K.turned_box('core', cx + (ax + bx) / 2, cy + (ay + by) / 2, L + 0.7, 0.7, z - 1.0, z + 0.9, math.atan2(by - ay, bx - ax))
    lathe_m('myHearth', CYC3, [(1.3, -0.6), (1.3, 0.35), (0.0, 0.35)], cx + 4.6, cy, z, segs=12, rot=0.0)
    K.build(MATS, 'myPalace')


def rocks():
    """Outcrops of the hill's rock in groups, never dots: a few big boulders each, half sunk."""
    K = Kit(PK)
    rng = random.Random(23)
    for gu, gv, n in ((-15.0, -12.0, 5), (17.5, -17.0, 4), (-21.0, 20.0, 4), (11.0, 22.0, 5)):
        for k in range(n):
            u, v = gu + rng.uniform(-2.5, 2.5), gv + rng.uniform(-2.0, 2.0)
            r = rng.uniform(0.9, 1.8)
            K.blob('rock', u, v, zg(u, v) - 0.25 * r, r, rng.uniform(0.55, 0.8))
    K.build(MATS, 'myRocks')


def cypresses():
    for k, (u, v, h) in enumerate(CYPRESSES):
        z = zg(u, v) - 0.5
        lathe_m(f'myCypress{k}', CYPRESS, [(0.5, 0.0), (1.3, 0.12 * h), (1.45, 0.3 * h), (1.2, 0.55 * h), (0.75, 0.8 * h), (0.25, 0.97 * h), (0.0, h)],
                u, v, z, segs=8, rot=22.5 * k)


place(gate, *GATE, 0.0, z=land.z(*to_tile(*GATE)))
place(cyclopean(LEFT, 4.5, 8.5, 0.6, 1), 0.0, 0.0)
place(cyclopean(RIGHT[::-1], 4.5, 8.0, 0.6, 2), 0.0, 0.0)
place(grave_circle, 0.0, 0.0)
place(palace, 0.0, 0.0)
place(rocks, 0.0, 0.0)
place(cypresses, 0.0, 0.0)


# ------------------------------------------------------------------ olives in groups round the hill, scrub, dry grass, visitors
GROUPS = [100.0, 155.0, 205.0, 330.0, 30.0]


def olives(x, y):
    a = math.degrees(math.atan2(y, x)) % 360.0
    if not any(abs((a - g + 180.0) % 360.0 - 180.0) < 12.0 for g in GROUPS) or math.hypot(x, y) < 0.95:
        return -1.0
    return (mnoise.noise(Vector((x * 1.4, y * 1.4, 6.6))) + 0.5) * 7.0


wood(land, olives, kind='broadleaf', size=0.065, density=3.0, cap=200, seed=71, colours=('#7d8a5a', '#8a9563', '#6f7d50'), gaps=0.05, edge=0.0)
grass_drifts(land, None, size=0.034, density=1.6, cap=700, seed=29, colours=('#7d7a45', '#8c8a50', '#6e6d3d'))
grass_drifts(land, None, size=0.024, density=1.8, cap=800, seed=73, colours=('#b3a865', '#c2b674', '#a39a5b'))

KP = Kit(PK)
spots = []
for u, v in ((-1.5, -10.0), (0.5, -11.5), (2.0, -16.0), (-3.5, -21.5), (1.5, 3.0), (3.0, 8.5), (-2.0, 12.0)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PK.people_scale(1.5), seed=16945635)
KP.build({'dark': SHADE}, 'myPeople')

render('mycenae')

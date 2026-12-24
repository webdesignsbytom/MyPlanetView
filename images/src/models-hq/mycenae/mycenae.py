# Mycenae in the high-quality look (hq.py, parts.py, scenery.py), the Lion Gate the hero, front and centre and
# facing the camera: its two great monolith jambs and lintel, the relieving triangle above them filled by the grey
# relief slab, the two lions rearing at the column on its altars standing out from it; before it the approach
# court, the ashlar wall on its left and the bastion on its right, the floor ramping up to the threshold. From
# the gate the Cyclopean walls run back round the rocky hill, huge irregular blocks stacked dry, their tops
# broken, dying into the slope at the back; inside, Grave Circle A's double ring of upright slabs and its shaft
# graves on their terrace, and on the summit the palace's footings round the megaron's hearth. Dry grass,
# scrub, olives in groups, a few cypresses; the hill comes down inside the rim. The gate is drawn half as
# large again as it is, so it leads.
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
S = 0.058
PK = Plan(S)
TH = math.radians(-24.0)                      # the gate's face turned to the camera
CT, ST = math.cos(TH), math.sin(TH)
GATE = (0.0, -4.0)                            # the threshold's middle; the gate's face looks to -v
HC, HZ = (-3.0, 11.0), 13.0                   # the summit and its height over the plain
GC = (10.0, 5.5)                              # Grave Circle A, on its terrace
PALACE = (-4.0, 11.0)
PAL_RECT = (-10.5, 2.5, 4.5, 15.0)
COURT = (-4.7, 4.7, -19.0, -1.0)
LEFT = [(-12.0, 15.5), (-15.5, 8.0), (-12.5, 2.0), (-7.0, 0.0)]                    # far end first
RIGHT = [(11.5, 16.0), (17.0, 10.0), (17.5, 2.0), (13.0, -3.5), (7.0, -2.5)]        # far end first
INSIDE_PATH = [(0.0, -1.0), (2.5, 2.5), (0.5, 5.0)]
OUT_PATH = ((0.0, -19.0), (-4.5, -23.0))
CYPRESSES = [(-19.5, -6.0, 10.5), (-18.2, -8.4, 8.5), (18.5, -8.0, 10.0), (19.8, -5.6, 8.0), (17.2, -10.6, 8.5)]
ROCKS = [(-10.0, -19.0, 4), (15.5, -13.0, 4), (-8.5, 4.0, 4), (2.5, 16.5, 4), (9.5, 12.5, 3)]
OLIVES = [(-13.0, -13.5, 4.5), (-21.0, 2.0, 3.0), (20.0, 6.0, 3.0), (-6.0, 20.5, 3.5), (5.0, 19.0, 3.0)]


def to_tile(u, v):
    return ((u * CT - v * ST) * S, (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = x / S, y / S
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
    """The citadel's rocky hill, its summit behind the gate, falling to the plain in front and coming down
    inside the rim all round."""
    u, v = to_local(x, y)
    d = math.hypot((u - HC[0]) / 1.3, v - HC[1])
    z = HZ * (1.0 - sst(2.0, 20.0, d)) + 0.5 * mnoise.noise(Vector((x * 3.2, y * 3.2, 1.3)))
    return S * z * (1.0 - sst(0.8, 1.38, math.hypot(x, y))) + 0.006 * mnoise.noise(Vector((x * 1.6, y * 1.6, 3.7)))


ZGT = hill(*to_tile(*GATE))
ZGC = hill(*to_tile(*GC))
ZPAL = hill(*to_tile(*PALACE))


class Site:
    """The gate's passage cut level, Grave Circle A's terrace, the palace's levelled summit; the court's beaten
    floor, the ramp up inside, the palace's floors, the path out down the slope."""
    order = 0

    def __init__(self, land):
        self.floor = land.mat(material('myFloor', '#c6b596', 0.95, vary='#b7a688', vary_scale=1.0 / (0.8 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)))

    def shape(self, x, y, z):
        u, v = to_local(x, y)
        if abs(u) < 2.9 and -4.7 < v < -0.85:
            z = min(z, ZGT)
        d = math.hypot(u - GC[0], v - GC[1])
        if d < 6.4:
            z += (ZGC - z) * (1.0 - sst(4.9, 6.4, d))
        dp = math.hypot(max(PAL_RECT[0] - u, u - PAL_RECT[1], 0.0), max(PAL_RECT[2] - v, v - PAL_RECT[3], 0.0))
        if dp < 2.2:
            z += (ZPAL - z) * (1.0 - sst(0.3, 2.2, dp))
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if in_rect(u, v, COURT) or in_rect(u, v, PAL_RECT) or poly_d(u, v, INSIDE_PATH) < 1.6:
            return self.floor
        a, b = OUT_PATH
        t = max(0.0, min(1.0, ((u - a[0]) * (b[0] - a[0]) + (v - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)))
        if seg_d(u, v, a, b) < 2.0 * (1.0 - t):
            return self.floor
        return 0                                                         # dry grass even where steep: never a brown cut face

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 0.8
        if in_rect(u, v, (-8.6, 14.0, -20.5, 1.0), m) or in_rect(u, v, PAL_RECT, m):
            return False
        if poly_d(u, v, LEFT) < 3.0 + m or poly_d(u, v, RIGHT) < 3.0 + m or math.hypot(u - GC[0], v - GC[1]) < 5.4 + m:
            return False
        if poly_d(u, v, INSIDE_PATH) < 1.8 + m or seg_d(u, v, *OUT_PATH) < 2.2 + m:
            return False
        if any(math.hypot(u - cu, v - cv) < 2.0 + m for cu, cv, _ in CYPRESSES):
            return False
        return all(math.hypot(u - cu, v - cv) > 3.6 + m for cu, cv, _ in ROCKS)

    def dress(self):
        pass


land = Land(base=hill, grass=('#a8a364', '#b8b173'), earth='#9c8766')
site = land.add(Site(land))
land.build(rings=340, segs=1080)


def zg(u, v):
    """The finished ground's height in metres."""
    return land.z(*to_tile(u, v)) / S


ZG = zg(*GATE)


def gz(x, y):
    """The ground's height in the gate's own frame, over its threshold."""
    return zg(GATE[0] + x, GATE[1] + y) - ZG


# ------------------------------------------------------------------ materials
CONG = ashlar('myCong', '#bcac8f', '#857862', '#c6b79b', 1.9, 0.95, S)
MONO = cavity(material('myMono', '#c4b496', 0.85, vary='#b4a487', vary_scale=1.0 / (0.6 * S), bump=0.35, bump_scale=1.0 / (0.07 * S)), 0.03, 0.6)
SLABR = cavity(material('mySlabR', '#9f9a90', 0.85, vary='#959086', vary_scale=1.0 / (0.5 * S), bump=0.3, bump_scale=1.0 / (0.06 * S)), 0.03, 0.55)
RELIEF = cavity(material('myRelief', '#c8c3b8', 0.8, vary='#bcb7ac', vary_scale=1.0 / (0.4 * S), bump=0.25, bump_scale=1.0 / (0.05 * S)), 0.03, 0.5)


def stone(name, hexa, hexb, rough=0.9, bump=0.6):
    return cavity(material(name, hexa, rough, vary=hexb, vary_scale=1.0 / (0.7 * S), bump=bump, bump_scale=1.0 / (0.12 * S)), 0.03, 0.6)


CYC1 = stone('myCyc1', '#ada493', '#a09787')
CYC2 = stone('myCyc2', '#9b9384', '#8f8778')
CYC3 = stone('myCyc3', '#b9b19f', '#aca492')
ASH1 = stone('myAsh1', '#bcac8f', '#b1a185', bump=0.4)
ASH2 = stone('myAsh2', '#b0a084', '#a59579', bump=0.4)
ASH3 = stone('myAsh3', '#c6b79a', '#baab8f', bump=0.4)
JOINT = stone('myJoint', '#6e6556', '#645b4d')
CORE = stone('myCore', '#7b746a', '#6f695f')
FOOT = stone('myFoot', '#9d9486', '#90887b')
GSLAB = stone('myGSlab', '#d3cbb7', '#c6bea9')
ROCK = scenery_rock('myRock', '#aea697', '#9a9284', scale=0.06, bump=0.6)
CYPRESS = material('myCypress', '#2f4c2c', 0.85, vary='#29432a', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.1 * S))
SHADE = material('myShade', '#2b2724', 0.95)
MATS = {'ash1': ASH1, 'ash2': ASH2, 'ash3': ASH3, 'joint': JOINT, 'cong': CONG, 'mono': MONO, 'slabr': SLABR, 'relief': RELIEF, 'cyc1': CYC1, 'cyc2': CYC2, 'cyc3': CYC3, 'core': CORE,
        'foot': FOOT, 'gslab': GSLAB, 'rock': ROCK, 'shade': SHADE}


def lathe_m(name, mat, prof, cx, cy, z0, segs=8, rot=22.5):
    base = PK.p(cx, cy, z0)
    m = Matrix.Translation(base) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation(-base)
    lathe(name, mat, [(r * S, z * S) for r, z in prof], base, segs=segs, matrix=m, smooth=False)


def place(build, u, v, z=0.0, sc=1.0):
    """Builds a piece round its own origin, turns it into the scene's frame, scales it by sc and sets it at (u, v), z (tile units) up."""
    before = set(bpy.data.objects)
    build()
    x, y = to_tile(u, v)
    mw = Matrix.Translation((x, y, z)) @ Matrix.Rotation(TH, 4, 'Z') @ Matrix.Translation((0, 0, G)) @ Matrix.Scale(sc, 4) @ Matrix.Translation((0, 0, -G))
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


# ------------------------------------------------------------------ the Lion Gate and its court
LION = [(-1.62, 0.02), (-1.12, 0.02), (-1.02, 0.42), (-0.86, 0.66), (-0.58, 0.86), (-0.52, 0.95), (-0.40, 0.66), (-0.30, 0.66),
        (-0.34, 1.25), (-0.36, 1.95), (-0.58, 2.02), (-0.78, 1.70), (-1.02, 1.20), (-1.22, 0.86), (-1.42, 0.55)]
ALTAR = [(-0.36, 0.0), (0.36, 0.0), (0.36, 0.56), (0.4, 0.56), (0.4, 0.66), (-0.4, 0.66), (-0.4, 0.56), (-0.36, 0.56)]
COLUMN = [(-0.12, 0.66), (0.12, 0.66), (0.17, 2.5), (0.26, 2.66), (0.25, 2.8), (-0.25, 2.8), (-0.26, 2.66), (-0.17, 2.5)]
GS = 1.5


def coursed(K, x0, x1, y0, y1, h_front, h_gate, seed):
    """A court wall or the bastion as real blocks of dressed conglomerate in courses, each a little proud or
    sunk and of its own tone, the joints dark; laid on the ground under it, its top level at h_gate over the
    threshold, broken course by course, falling to h_front at its front corner."""
    rng = random.Random(seed)
    zb = min(gz(x, y) for x in (x0, x1) for y in (y0, (y0 + y1) / 2, y1)) - 1.0

    def top(x, y):
        return h_gate - (h_gate - h_front) * max(0.0, 1.0 - (y - y0) / 3.0) + 0.6 * mnoise.noise(Vector((x * 0.45, y * 0.45, 4.1)))

    y = y0 + 0.3
    while y < y1 - 0.3:
        w = min(2.0, y1 - 0.3 - y)
        K.box('joint', x0 + 0.3, y, x1 - 0.3, y + w, zb, min(top(x, yy) for x in (x0, x1) for yy in (y, y + w)) - 0.5)
        y += w
    courses, z = [], zb
    while z < max(top(x, y) for x in (x0, x1) for y in (y0, y1)) + 1.0:
        h = rng.uniform(0.8, 1.1)
        courses.append((z, z + h))
        z += h
    dep = 0.75
    faces = [((x0, y0), (1.0, 0.0), x1 - x0, (0.0, -1.0)), ((x0, y0), (0.0, 1.0), y1 - y0, (-1.0, 0.0)),
             ((x1, y0), (0.0, 1.0), y1 - y0, (1.0, 0.0))]
    for (sx, sy), (dx, dy), L, (nx, ny) in faces:
        a0, a1 = (dep, L - dep) if dy == 0.0 else (0.0, L)
        for za, zz in courses:
            t = a0 - rng.uniform(0.0, 1.2)
            while t < a1 - 0.05:
                bl = rng.uniform(1.3, 2.4)
                b0, b1 = max(t, a0), min(t + bl, a1)
                t += bl
                if b1 - b0 < 0.35:
                    continue
                c = (b0 + b1) / 2
                px, py = sx + dx * c, sy + dy * c
                if za >= top(px, py) - 0.45 or zz < gz(px + nx * 0.8, py + ny * 0.8) - 0.3:
                    continue
                out = rng.uniform(-0.05, 0.06)
                cx, cy = px - nx * (dep / 2 - out), py - ny * (dep / 2 - out)
                hw, hd = (b1 - b0) / 2 - 0.035, dep / 2
                ex, ey = (hw, hd) if dy == 0.0 else (hd, hw)
                K.box(rng.choice(('ash1', 'ash1', 'ash2', 'ash3')), cx - ex, cy - ey, cx + ex, cy + ey, za + 0.03, zz - 0.03)


def court():
    K = Kit(PK)
    coursed(K, -7.6, -4.7, -15.0, 0.0, 3.5, 5.5, 5)                       # the wall on the court's left
    coursed(K, 4.7, 13.0, -15.0, 0.0, 4.5, 6.2, 6)                        # the bastion on its right
    K.build(MATS, 'myCourt')


def gate():
    K = Kit(PK)
    zl = min(gz(x, y) for x in (-6.0, 0.0, 6.0) for y in (0.0, 3.0)) - 1.5
    H, ZL, ZA, TOP = 4.65, 6.15, 11.05, 11.5                             # the opening's top, the lintel's top, the triangle's apex, the wall's top
    K.prism_y('mono', 0.0, 3.0, [(-5.3, zl), (-2.33, zl), (-2.1, H), (-5.3, H)])      # the two monolith jambs, leaning in
    K.prism_y('mono', 0.0, 3.0, [(2.33, zl), (5.3, zl), (5.3, H), (2.1, H)])
    K.box('mono', -3.4, -0.12, 3.4, 3.0, H, ZL)                          # the lintel
    K.box('mono', -2.6, 0.0, 2.6, 3.0, -0.4, 0.06)                       # the threshold
    K.box('cong', -5.3, 0.0, -3.4, 3.0, H, ZL)
    K.box('cong', 3.4, 0.0, 5.3, 3.0, H, ZL)
    K.box('cong', -6.0, 0.0, -5.3, 3.0, zl, TOP)
    K.box('cong', 5.3, 0.0, 6.0, 3.0, zl, TOP)
    K.prism_y('cong', 0.0, 3.0, [(-5.3, ZL), (-2.7, ZL), (-0.05, ZA), (-0.05, TOP), (-5.3, TOP)])
    K.prism_y('cong', 0.0, 3.0, [(0.05, ZA), (2.7, ZL), (5.3, ZL), (5.3, TOP), (0.05, TOP)])
    K.box('cong', -0.05, 0.0, 0.05, 3.0, ZA, TOP)
    K.box('shade', -2.4, 2.7, 2.4, 3.0, 0.0, H)                           # the dark of the passage beyond
    # the relief slab in the triangle, the lions and the column on its altars standing out from it
    K.prism_y('slabr', 0.35, 1.4, [(-2.62, ZL), (2.62, ZL), (0.0, ZA - 0.05)])
    for mirror in (False, True):
        pts = [((-u if mirror else u) * GS, ZL + v * GS) for u, v in LION]
        K.prism_y('relief', 0.02, 0.35, pts[::-1] if mirror else pts)
    for prof in (ALTAR, COLUMN):
        K.prism_y('relief', 0.02, 0.35, [(u * GS, ZL + v * GS) for u, v in prof])
    K.build(MATS, 'myGate')


# ------------------------------------------------------------------ the Cyclopean walls: huge irregular blocks, stacked dry
def boulder(K, role, cx, cy, w, d, z0, z1, a, rng):
    """One rough block: its top drawn in, its corners pushed about, both long faces swelling out to a point."""
    bm = K.bm(role)
    ca, sa = math.cos(a), math.sin(a)
    h = z1 - z0

    def vert(lx, ly, z):
        return bm.verts.new(PK.p(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z))

    s = rng.uniform(0.78, 0.92)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    b = [vert(i * w / 2 + rng.uniform(-0.06, 0.06) * w, j * d / 2, z0) for i, j in corners]
    t = [vert(i * w / 2 * s + rng.uniform(-0.07, 0.07) * w, j * d / 2 * s, z1 + rng.uniform(-0.14, 0.08) * h) for i, j in corners]
    zm = z0 + h * rng.uniform(0.4, 0.6)
    f0 = vert(rng.uniform(-0.12, 0.12) * w, -d / 2 - rng.uniform(0.08, 0.2) * d, zm)
    f1 = vert(rng.uniform(-0.12, 0.12) * w, d / 2 + rng.uniform(0.08, 0.2) * d, zm)
    for face in ((b[0], b[3], b[2], b[1]), (t[0], t[1], t[2], t[3]), (b[1], b[2], t[2], t[1]), (b[3], b[0], t[0], t[3]),
                 (b[0], b[1], f0), (b[1], t[1], f0), (t[1], t[0], f0), (t[0], b[0], f0),
                 (b[2], b[3], f1), (b[3], t[3], f1), (t[3], t[2], f1), (t[2], b[2], f1)):
        bm.faces.new(face)


def cyclopean(pts, side, thick, h_near, h_far, seed):
    """Blocks along both faces of the wall's line (its first point the far end; `side` 1 when the outside is on
    the line's right), each column of them set on the ground under it, its courses at random so no joint runs
    on, a dark rubble core between; the top broken, falling away to nothing at the far end."""
    def build():
        K = Kit(PK)
        rng = random.Random(seed)
        lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
        total = sum(lens)
        s0 = 0.0
        for (a, b), L in zip(zip(pts, pts[1:]), lens):
            dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            nx, ny = side * dy, -side * dx                               # outward
            ang = math.atan2(dy, dx)
            for face in (1.0, -1.0):
                t = rng.uniform(-0.6, 0.0)
                while t < L:
                    w = rng.uniform(1.3, 2.6)
                    c = min(max(t + w / 2, 0.4), L - 0.4)
                    f = (s0 + c) / total
                    px, py = a[0] + dx * c, a[1] + dy * c
                    zo = zg(px + nx * (thick / 2 + 1.0), py + ny * (thick / 2 + 1.0))
                    zi = zg(px - nx * (thick / 2 + 1.0), py - ny * (thick / 2 + 1.0))
                    h = h_far + (h_near - h_far) * sst(0.0, 0.45, f) + 0.9 * mnoise.noise(Vector((px * 0.3, py * 0.3, 2.2)))
                    top = max(zo + h, zi + 0.4 + 1.0 * sst(0.0, 0.45, f)) + rng.uniform(-0.45, 0.35)
                    zbase = zo if face > 0 else zi
                    z = min(zo, zi) - 1.0 if face > 0 else zi - 1.0
                    if top - zbase > 0.5:
                        if face > 0:
                            K.turned_box('core', px, py, w, thick - 1.4, z, top - 0.5, ang)
                        while z < top - 0.3:
                            hb = min(rng.uniform(0.85, 1.6), top - z)
                            dep = rng.uniform(1.1, 1.6)
                            off = face * (thick / 2 - dep / 2 + rng.uniform(-0.05, 0.2))
                            boulder(K, rng.choice(('cyc1', 'cyc1', 'cyc2', 'cyc3')), px + nx * off, py + ny * off, w * 0.96, dep,
                                    z, z + hb * 0.97, ang + rng.uniform(-0.07, 0.07), rng)
                            z += hb
                    t += w
            s0 += L
        K.build(MATS, f'myCyclopean{seed}')
    return build


# ------------------------------------------------------------------ Grave Circle A, the palace, rocks, cypresses
def grave_circle():
    K = Kit(PK)
    rng = random.Random(11)
    door = math.atan2(GATE[1] - GC[1], GATE[0] - GC[0])
    for R in (3.1, 3.65):
        n = int(2 * math.pi * R / 0.8)
        for k in range(n):
            t = 2 * math.pi * k / n
            if abs((t - door + math.pi) % (2 * math.pi) - math.pi) < 0.3:
                continue                                                 # its entrance, towards the gate
            x, y = GC[0] + R * math.cos(t), GC[1] + R * math.sin(t)
            z = zg(x, y)
            K.turned_box('gslab', x, y, 0.72, 0.26, z - 0.5, z + 1.05 + rng.uniform(-0.1, 0.1), t + math.pi / 2)
    for dx, dy, w, d, a in ((-1.4, 0.9, 1.4, 2.0, 0.3), (1.2, 1.2, 1.2, 1.8, -0.2), (-0.5, -1.5, 1.5, 1.6, 0.1), (1.5, -0.9, 1.1, 1.4, 0.5)):
        x, y = GC[0] + dx, GC[1] + dy
        z = zg(x, y)
        K.turned_box('gslab', x, y, w, d, z - 0.3, z + 0.25, a)
        K.turned_box('shade', x, y, w - 0.45, d - 0.45, z + 0.2, z + 0.27, a)
    K.build(MATS, 'myGraveCircle')


def palace():
    """The palace's footings on the summit: the megaron with its porch, vestibule and hearth, rooms beside it."""
    K = Kit(PK)
    cx, cy = PALACE
    z = zg(cx, cy)
    walls = [((-6.0, -3.5), (6.0, -3.5)), ((6.0, -3.5), (6.0, 3.5)), ((6.0, 3.5), (-6.0, 3.5)), ((-6.0, 3.5), (-6.0, -3.5)),
             ((-1.5, -3.5), (-1.5, 3.5)), ((-6.0, 0.5), (-1.5, 0.5)), ((-1.5, -1.6), (1.4, -1.6)), ((3.2, -1.6), (6.0, -1.6)),
             ((-1.5, -3.5), (-1.5, -5.8)), ((6.0, -3.5), (6.0, -5.8)), ((-4.0, 0.5), (-4.0, 3.5))]
    for (ax, ay), (bx, by) in walls:
        L = math.hypot(bx - ax, by - ay)
        K.turned_box('foot', cx + (ax + bx) / 2, cy + (ay + by) / 2, L + 0.7, 0.7, z - 1.0, z + 1.1, math.atan2(by - ay, bx - ax))
    hx, hy = cx + 2.3, cy + 1.0
    for ex, ey in ((-1.7, -1.1), (1.7, -1.1), (1.7, 1.1), (-1.7, 1.1)):
        K.box('foot', hx + ex - 0.35, hy + ey - 0.35, hx + ex + 0.35, hy + ey + 0.35, z - 0.3, z + 0.35)
    K.build(MATS, 'myPalace')
    lathe_m('myHearth', CYC3, [(1.1, -0.5), (1.1, 0.35), (0.75, 0.35), (0.75, 0.15), (0.0, 0.15)], hx, hy, z, segs=12, rot=0.0)


def rocks():
    """Outcrops of the hill's rock in groups, never dots: a few big boulders each, half sunk."""
    K = Kit(PK)
    rng = random.Random(23)
    for gu, gv, n in ROCKS:
        for k in range(n):
            u, v = gu + rng.uniform(-1.7, 1.7), gv + rng.uniform(-1.4, 1.4)
            r = rng.uniform(1.2, 2.1)
            K.blob('rock', u, v, zg(u, v) - 0.3 * r, r, rng.uniform(0.55, 0.8))
    K.build(MATS, 'myRocks')


def cypresses():
    for k, (u, v, h) in enumerate(CYPRESSES):
        lathe_m(f'myCypress{k}', CYPRESS, [(0.45, 0.0), (1.25, 0.12 * h), (1.4, 0.3 * h), (1.15, 0.55 * h), (0.7, 0.8 * h), (0.22, 0.97 * h), (0.0, h)],
                u, v, zg(u, v) - 0.5, segs=8, rot=22.5 * k)


place(gate, *GATE, z=land.z(*to_tile(*GATE)), sc=1.15)
place(court, *GATE, z=land.z(*to_tile(*GATE)))
place(cyclopean(LEFT, 1.0, 4.5, 6.5, 0.5, 1), 0.0, 0.0)
place(cyclopean(RIGHT, -1.0, 4.5, 6.0, 0.5, 2), 0.0, 0.0)
place(grave_circle, 0.0, 0.0)
place(palace, 0.0, 0.0)
place(rocks, 0.0, 0.0)
place(cypresses, 0.0, 0.0)


# ------------------------------------------------------------------ olives in groups round the hill, scrub, dry grass, visitors
def olives(x, y):
    u, v = to_local(x, y)
    return max(1.0 - math.hypot(u - cu, v - cv) / r for cu, cv, r in OLIVES) + 0.25 * mnoise.noise(Vector((x * 2.4, y * 2.4, 6.6)))


wood(land, olives, kind='broadleaf', size=0.048, density=2.6, cap=170, seed=71, colours=('#7d8a5a', '#8a9563', '#6f7d50'), gaps=0.05, edge=0.0)
grass_drifts(land, None, size=0.034, density=1.5, cap=650, seed=29, colours=('#7a7744', '#88864e', '#6c6a3c'))
grass_drifts(land, None, size=0.024, density=1.7, cap=750, seed=73, colours=('#b3a865', '#c2b674', '#a39a5b'))

KP = Kit(PK)
spots = []
for u, v in ((-1.2, -8.0), (1.0, -11.0), (0.4, -15.5), (-2.4, -20.2), (2.0, 1.5), (4.0, 1.4), (-1.0, 4.5)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PK.people_scale(1.5), seed=16945635)

render('mycenae')

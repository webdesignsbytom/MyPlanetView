# Aflaj of Oman (Falaj Daris), in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the
# falaj at Nizwa coming out of its tunnel under an arched headwall, its access shaft behind; the open
# plastered channel running down past the old mosque (its ablution room on the water, the mihrab, the
# square minaret) to the stone basin where it splits three ways into the walled date gardens; the round
# mud-brick watchtower guarding it; the flat-roofed mud houses of the quarter; date palms in their hundreds
# in clumps, lime bushes under them, people at the water.
# Run: blender -b --factory-startup -P aflaj-of-oman-falaj-daris.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, grass_drifts, scenery_rock, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1700)
PL = Plan(0.028, origin=(0.0, -2.0))
S = PL.S
REACH_M = PL.reach
M['fjMud'] = cavity(material('fjMud', '#b98e5f', 0.93, vary='#ad8355', vary_scale=12, bump=0.35, bump_scale=160), 0.04, 0.5)
M['fjMud2'] = cavity(material('fjMud2', '#c79f70', 0.93, vary='#bb9365', vary_scale=12, bump=0.35, bump_scale=160), 0.04, 0.5)
M['fjLime'] = cavity(material('fjLime', '#ebe5d8', 0.88, vary='#e0d9ca', vary_scale=10, bump=0.2, bump_scale=160), 0.03, 0.5)
M['fjSarooj'] = cavity(material('fjSarooj', '#cbbfa6', 0.9, vary='#bfb398', vary_scale=14, bump=0.3, bump_scale=200), 0.04, 0.5)
M['fjWater'] = material('fjWater', '#5aa7b0', 0.1)
M['fjStone'] = scenery_rock('fjStone', '#8f8270')
M['fjWood'] = material('fjWood', '#6b4a2e', 0.8)
M['fjDark'] = material('fjDark', '#2b241d', 0.95)
M['fjPalm'] = material('fjPalm', '#5d7d34', 0.75, vary='#506e2d', vary_scale=20)
M['fjBush'] = material('fjBush', '#4f7a34', 0.85, vary='#456c2e', vary_scale=30, bump=0.3, bump_scale=120)
M['fjSoil'] = material('fjSoil', '#7c6a48', 0.96, vary='#736242', vary_scale=90, bump=0.3, bump_scale=600)
M['fjPath'] = material('fjPath', '#c6b18c', 0.95, vary='#bba683', vary_scale=40, bump=0.25, bump_scale=600)

GW = (-40.0, -30.0, -12.0, 2.0)                       # the west garden (x0, y0, x1, y1)
GE = (10.0, -34.0, 36.0, -10.0)                       # the east garden
MAIN = [(-1.0, 36.0), (-3.0, 30.0), (-8.0, 24.0), (-8.0, 18.0), (-6.0, 12.0), (-2.0, 5.0), (0.0, 1.5), (0.0, -0.5)]
B1 = [(-1.5, -2.0), (-4.0, -2.0), (-9.0, -5.0), (-16.0, -5.0)]
B2 = [(0.0, -3.5), (0.0, -10.0), (1.5, -18.0), (2.0, -25.0)]
B3 = [(1.5, -2.0), (5.0, -2.0), (11.0, -5.0), (16.0, -7.0), (16.0, -13.0)]
TX, TY = 16.0, 26.0                                   # the watchtower


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def seg_d(px, py, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(px - ax - t * dx, py - ay - t * dy))
    return best


def in_box(x, y, b, m=0.0):
    return b[0] - m < x < b[2] + m and b[1] - m < y < b[3] + m


# ------------------------------------------------------------------ the ground: gravel, the gardens' soil, the paths
class Oasis(Land):
    def pick(self, z, nzv, x, y):
        xm, ym = to_m(x, y)
        if math.hypot(x, y) < RIM_IN:
            if in_box(xm, ym, GW) or in_box(xm, ym, GE):
                return ISO
            if seg_d(xm, ym, MAIN) < 3.2 or seg_d(xm, ym, B2) < 2.6 or math.hypot(xm, ym + 2.0) < 4.5:
                return IPA
        return Land.pick(self, z, nzv, x, y)


land = Oasis(base=lambda x, y: 0.003 * mnoise.noise(Vector((x * 1.4, y * 1.4, 0.6))), grass=('#a38c69', '#ab9472'), earth='#9c8564', cut='#80705a')
ISO = land.mat(M['fjSoil'])
IPA = land.mat(M['fjPath'])
land.build()
K = Kit(PL)


def column(role, x, y, r, z0, z1, segs=18):
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, segments=segs, radius1=r * S, radius2=r * S, depth=(z1 - z0) * S,
                          matrix=Matrix.Translation(PL.p(x, y, (z0 + z1) / 2.0)))


def merlons_on(ax, ay, bx, by, nx, ny, z, size=0.6, role='mud', skip=()):
    """Pointed merlons along a parapet from a to b (outward normal n)."""
    L = math.hypot(bx - ax, by - ay)
    n = max(1, round(L / (2.4 * size)))
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        if any(math.hypot(x - cx, y - cy) < r for cx, cy, r in skip):
            continue
        K.relief(role, x, y, nx, ny, -0.45, 0.02, [(-size, z - 0.05), (size, z - 0.05), (0.0, z + 1.6 * size)])


def box_merlons(x0, y0, x1, y1, z, size=0.6, role='mud'):
    for (ax, ay), (bx, by), (nx, ny) in (((x0, y0), (x1, y0), (0.0, -1.0)), ((x1, y0), (x1, y1), (1.0, 0.0)),
                                         ((x1, y1), (x0, y1), (0.0, 1.0)), ((x0, y1), (x0, y0), (-1.0, 0.0))):
        merlons_on(ax, ay, bx, by, nx, ny, z, size, role)


# ------------------------------------------------------------------ the falaj: headwall, shaft, channels, the basin
W, T, TOP, WL = 1.4, 0.35, 0.75, 0.6                 # channel width, wall thickness, wall top, water level


def channel(pts, cap_end=True):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        a = math.atan2(by - ay, bx - ax)
        nx, ny = -(by - ay) / L, (bx - ax) / L
        cx, cy = (ax + bx) / 2, (ay + by) / 2
        for s in (-1, 1):
            K.turned_box('sarooj', cx + s * nx * (W + T) / 2, cy + s * ny * (W + T) / 2, L + T, T, -0.3, TOP, a)
        K.turned_box('sarooj', cx, cy, L + 0.05, W + 0.05, -0.3, WL - 0.3, a)
        K.turned_box('water', cx, cy, L + 0.05, W, WL - 0.3, WL, a)
    if cap_end:
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        L = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        K.turned_box('sarooj', bx + ux * T / 2, by + uy * T / 2, T, W + 2 * T, -0.3, TOP, math.atan2(uy, ux))


channel(MAIN, cap_end=False)
for b in (B1, B2, B3):
    channel(b)
# the basin where the falaj splits three ways: a gap in each side for the channels
K.box('sarooj', -1.5, -3.5, 1.5, -0.5, -0.3, WL - 0.3)
K.box('water', -1.5, -3.5, 1.5, -0.5, WL - 0.3, WL)
G2 = W / 2.0                                          # half a gap: the channels' width
for x0, y0, x1, y1 in ((-1.5 - T, -0.5, -G2, -0.5 + T), (G2, -0.5, 1.5 + T, -0.5 + T), (-1.5 - T, -3.5 - T, -G2, -3.5), (G2, -3.5 - T, 1.5 + T, -3.5),
                       (-1.5 - T, -0.5, -1.5, -2.0 + G2), (-1.5 - T, -2.0 - G2, -1.5, -3.5), (1.5, -0.5, 1.5 + T, -2.0 + G2), (1.5, -2.0 - G2, 1.5 + T, -3.5)):
    K.box('sarooj', x0, y0, x1, y1, -0.3, TOP)
# the headwall where the falaj leaves its tunnel, and the access shaft behind it
K.box('mud', -5.0, 36.0, 3.0, 39.0, -0.4, 3.0)
K.box('sarooj', -5.3, 35.7, 3.3, 39.3, 2.7, 3.2)
K.opening('dark', -1.0, 36.0, WL - 0.1, 1.5, 1.8, 0.0, -1.0, 'round', 0.3)
lathe('fjShaft', M['fjMud'], [(2.6 * S, -0.2 * S), (2.1 * S, 0.9 * S), (0.9 * S, 1.0 * S), (0.9 * S, 0.4 * S)], PL.p(-1.0, 44.0, 0.0), segs=32)
cylinder('fjShaftHole', M['fjDark'], 0.88 * S, 0.02 * S, PL.p(-1.0, 44.0, 0.55), segs=32)
for k, (x0, x1) in enumerate(((-7.2, -6.2), (-6.2, -5.4), (-5.4, -4.6))):   # washing steps down beside the channel
    K.box('sarooj', x0 + 0.2, 18.5, x1 + 0.2, 21.5, -0.3, 0.55 - k * 0.2)

# ------------------------------------------------------------------ the mosque: prayer hall, ablution room on the falaj, mihrab, minaret
MX0, MY0, MX1, MY1, MH = -26.0, 14.0, -14.0, 23.0, 5.2
K.box('lime', MX0, MY0, MX1, MY1, -0.3, MH)
K.band('sarooj', [(MX0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1)], MH - 0.5, MH - 0.2, 0.12)
box_merlons(MX0, MY0, MX1, MY1, MH, 0.45, 'lime')
for x in (-23.5, -17.0):
    K.window(x, MY0, 1.4, 1.1, 1.9, 0.0, -1.0, shape='pointed', frame='sarooj', glass='dark', sill=False, bars=False, depth=0.2)
K.opening('wood', -20.2, MY0, 0.0, 1.3, 2.4, 0.0, -1.0, 'pointed', 0.25)
for y in (16.5, 20.5):
    K.window(MX1, y, 1.4, 1.0, 1.8, 1.0, 0.0, shape='pointed', frame='sarooj', glass='dark', sill=False, bars=False, depth=0.2)
column('lime', MX0, 18.5, 1.3, -0.3, MH - 0.6)
K.box('lime', -14.0, 16.0, -9.4, 20.5, -0.3, 3.1)     # the ablution room, its wall on the channel
box_merlons(-14.0, 16.0, -9.4, 20.5, 3.1, 0.4, 'lime')
K.opening('dark', -9.4, 18.2, 0.4, 1.0, 1.6, 1.0, 0.0, 'rect', 0.2)
K.box('lime', -16.8, 20.2, -14.2, 22.8, -0.3, 8.2)    # the minaret
K.box('lime', -16.4, 20.6, -14.6, 22.4, 8.2, 10.4)
K.band('sarooj', [(-16.8, 20.2), (-14.2, 20.2), (-14.2, 22.8), (-16.8, 22.8)], 8.0, 8.35, 0.12)
box_merlons(-16.4, 20.6, -14.6, 22.4, 10.4, 0.32, 'lime')
for nx, ny, x, y in ((0.0, -1.0, -15.5, 20.6), (1.0, 0.0, -14.6, 21.5)):
    K.opening('dark', x, y, 8.9, 0.5, 1.0, nx, ny, 'pointed', 0.2)

# ------------------------------------------------------------------ the watchtower (burj)
R0, R1, TH = 3.9, 3.0, 15.0


def tower_r(z):
    return R0 + (R1 - R0) * (z + 0.5) / (TH + 0.5)


lathe('fjBurj', M['fjMud'], [(R0 * S, -0.5 * S), (R1 * S, TH * S), (0.0, TH * S)], PL.p(TX, TY, 0.0), segs=44)
lathe('fjBurjBand', M['fjMud2'], [((R1 + 0.25) * S, (TH - 1.3) * S), ((R1 + 0.25) * S, (TH - 0.9) * S), (0.0, (TH - 0.9) * S)], PL.p(TX, TY, 0.0), segs=44)
lathe('fjBurjPlinth', M['fjSarooj'], [((R0 + 0.7) * S, -0.4 * S), ((R0 + 0.55) * S, 1.0 * S), (0.0, 1.0 * S)], PL.p(TX, TY, 0.0), segs=44)
nm = round(2 * math.pi * R1 / 1.5)
for k in range(nm):
    a = 2 * math.pi * (k + 0.5) / nm
    c, s_ = math.cos(a), math.sin(a)
    K.relief('mud', TX + R1 * c, TY + R1 * s_, c, s_, -0.5, 0.05, [(-0.5, TH - 0.05), (0.5, TH - 0.05), (0.0, TH + 1.0)])
for z, angs in ((5.0, (-100.0, -40.0, -160.0)), (10.0, (-70.0, -130.0, 20.0))):
    for ad in angs:
        a = math.radians(ad)
        c, s_ = math.cos(a), math.sin(a)
        r = tower_r(z) - 0.1
        K.opening('dark', TX + r * c, TY + r * s_, z, 0.35, 1.3, c, s_, 'rect', 0.3)
rd = tower_r(2.0)
K.opening('wood', TX, TY - rd + 0.05, 1.0, 1.2, 2.2, 0.0, -1.0, 'rect', 0.3)
rm = tower_r(8.0)
K.box('mud2', TX - 0.9, TY - rm - 0.8, TX + 0.9, TY - rm + 0.4, 7.4, 8.8)
K.box('wood', TX - 0.12, TY - rm - 0.78, TX + 0.12, TY - rm - 0.6, 6.9, 7.4)

# ------------------------------------------------------------------ the quarter: flat-roofed mud houses
HOUSES = [(24.0, 4.0, 9.0, 7.0, 6.5, 'mud'), (34.5, 3.0, 8.0, 7.0, 5.4, 'mud2'), (27.0, 14.5, 8.0, 8.0, 7.2, 'mud2'),
          (37.0, 13.5, 7.0, 6.0, 5.6, 'mud'), (26.5, -4.5, 7.5, 5.5, 4.8, 'mud')]
for k, (cx, cy, w, d, h, role) in enumerate(HOUSES):
    x0, y0, x1, y1 = cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2
    K.box(role, x0, y0, x1, y1, -0.3, h)
    box_merlons(x0, y0, x1, y1, h, 0.4, role)
    K.opening('wood', cx - w * 0.22, y0, 0.0, 1.1, 2.1, 0.0, -1.0, 'rect', 0.25)
    for fl in ((1.0, 3.6) if h > 5.5 else (1.0,)):
        for t in (0.15, 0.62, 0.85):
            if fl == 1.0 and t == 0.15:
                continue
            K.opening('dark', x0 + w * t, y0, fl + 0.2, 0.7, 1.0, 0.0, -1.0, 'rect', 0.25)
        K.opening('dark', x0, cy, fl + 0.2, 0.7, 1.0, -1.0, 0.0, 'rect', 0.25)
    for t in (0.3, 0.7):                              # rain spouts
        K.box('wood', x0 + w * t - 0.1, y0 - 0.7, x0 + w * t + 0.1, y0 + 0.1, h - 0.6, h - 0.4)

# ------------------------------------------------------------------ the gardens' mud walls, gaps for the channels and gates
GH = 1.6


def wall(x0, y0, x1, y1, gaps=()):
    """A garden wall along x or y from (x0, y0) to (x1, y1), with gaps (centre, width) along it."""
    horiz = abs(y1 - y0) < 1e-6
    a0, a1 = (min(x0, x1), max(x0, x1)) if horiz else (min(y0, y1), max(y0, y1))
    cuts = sorted([(c - w / 2, c + w / 2) for c, w in gaps])
    spans, s0 = [], a0
    for c0, c1 in cuts:
        spans.append((s0, c0))
        s0 = c1
    spans.append((s0, a1))
    for p, q in spans:
        if q - p > 0.2:
            if horiz:
                K.box('mud2', p, y0 - 0.3, q, y0 + 0.3, -0.3, GH)
            else:
                K.box('mud2', x0 - 0.3, p, x0 + 0.3, q, -0.3, GH)


wall(GW[0], GW[1], GW[2], GW[1], ((-26.0, 2.4),))
wall(GW[0], GW[3], GW[2], GW[3], ((-30.0, 2.0),))
wall(GW[0], GW[1], GW[0], GW[3])
wall(GW[2], GW[1], GW[2], GW[3], ((-5.0, W + 2 * T + 0.1), (-20.0, 2.2)))
wall(GE[0], GE[1], GE[2], GE[1], ((24.0, 2.4),))
wall(GE[0], GE[3], GE[2], GE[3], ((16.0, W + 2 * T + 0.1), (28.0, 2.0)))
wall(GE[0], GE[1], GE[0], GE[3], ((-22.0, 2.2),))
wall(GE[2], GE[1], GE[2], GE[3])

# ------------------------------------------------------------------ date palms in clumps, lime bushes under them
BUILT = [(MX0 - 2.0, MY0 - 2.5, -8.8, MY1 + 1.5), (-6.0, 34.5, 4.0, 40.5), (TX - 6.5, TY - 7.0, TX + 6.5, TY + 6.5),
         (18.5, -9.0, 43.0, 19.5), (-4.0, 41.0, 2.0, 47.0)]


def free(x, y, r):
    if PL.r(x, y) > REACH_M - r - 3.0:
        return False
    if any(p - r < x < q + r and s - r < y < t + r for p, s, q, t in BUILT):
        return False
    if min(seg_d(x, y, MAIN), seg_d(x, y, B1), seg_d(x, y, B2), seg_d(x, y, B3)) < r + 3.2 or min(seg_d(x, y, B2), seg_d(x, y, MAIN)) < r + 4.6 or math.hypot(x, y + 2.0) < r + 6.5:
        return False
    for g in (GW, GE):                                # not astride a garden wall
        if in_box(x, y, g, 1.7) and not in_box(x, y, g, -1.7):
            return False
    return True


def date_palm(x, y, h, lx, ly, name):
    """A date palm: its trunk leaning (lx, ly) metres at the top, a full crown of drooping fronds round a
    tuft of rising ones (the role 'palm')."""
    bx, by = PL.xy(x, y)
    z0 = PL.p(0.0, 0.0, 0.0).z
    tube(name + 'Trunk', M['trunk'], [(bx, by, z0), (bx + 0.4 * lx * S, by + 0.4 * ly * S, z0 + h * 0.5 * S), (bx + lx * S, by + ly * S, z0 + h * S)], 0.3 * S)
    bm = K.bm('palm')
    top = Vector((bx + lx * S, by + ly * S, z0 + h * S))
    for j in range(16):
        a = 2 * math.pi * (j + 0.3 * (j % 2)) / 16
        droop = (0.55 + 0.35 * (j % 3) / 2) * S
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation(top + Vector((1.5 * S * math.cos(a), 1.5 * S * math.sin(a), -droop)))
                                   @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(0.25, 4, 'Y') @ Matrix.Diagonal((2.0 * S, 0.55 * S, 0.32 * S, 1)))
    for j in range(7):
        a = 2 * math.pi * (j + 0.5) / 7
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation(top + Vector((0.7 * S * math.cos(a), 0.7 * S * math.sin(a), 0.45 * S)))
                                   @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-0.55, 4, 'Y') @ Matrix.Diagonal((1.25 * S, 0.45 * S, 0.3 * S, 1)))


def grove(x, y):
    """Where the palms grow: thick in the gardens, along the channel and behind the mosque, none out front."""
    if in_box(x, y, GW) or in_box(x, y, GE):
        return 1.0
    if y < -30.0:
        return 0.3
    return 0.72


k = 0
for i in range(-10, 11):
    for j in range(-10, 11):
        cx = i * 5.8 + (j % 2) * 2.9 + rng.uniform(-1.2, 1.2)
        cy = j * 5.4 + rng.uniform(-1.1, 1.1)
        if rng.random() > grove(cx, cy) or not free(cx, cy, 2.2) or (seg_d(cx, cy, MAIN) < 12.0 and rng.random() < 0.6):
            continue
        n = rng.choice((2, 2, 3))
        a0 = rng.uniform(0.0, 2 * math.pi)
        for q in range(n):
            a = a0 + 2 * math.pi * q / n
            px, py = cx + 1.2 * math.cos(a), cy + 1.2 * math.sin(a)
            lean = rng.uniform(0.5, 1.0)
            date_palm(px, py, rng.uniform(4.8, 7.0), lean * math.cos(a), lean * math.sin(a), f'fjPalm{k}')
            k += 1
        if rng.random() < 0.7:
            a = a0 + math.pi / max(n, 2)
            K.blob('bush', cx + 2.6 * math.cos(a), cy + 2.6 * math.sin(a), 0.6, rng.uniform(1.0, 1.4), 0.8)


def drift_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.4
    return not free(xm, ym, m) or in_box(xm, ym, GW, m) or in_box(xm, ym, GE, m) or seg_d(xm, ym, MAIN) < 3.4 + m


grass_drifts(land, area=None, size=0.022, density=2.4, cap=900, seed=43, colours=('#9a9460', '#aba06c', '#868454'), avoid=drift_clear)


def alfalfa(x, y):
    xm, ym = to_m(x, y)
    return 1.0 if in_box(xm, ym, GW, -0.9) or in_box(xm, ym, GE, -0.9) else -1.0


def alfalfa_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.3
    return min(seg_d(xm, ym, B1), seg_d(xm, ym, B3)) < 1.2 + m


grass_drifts(land, area=alfalfa, size=0.02, density=2.4, cap=600, seed=47, colours=('#6b8a3a', '#7b9844', '#5e7a34'), avoid=alfalfa_clear)
srng = random.Random(77)                              # stones scattered on the open gravel
placed = 0
while placed < 70:
    x, y = srng.uniform(-50.0, 50.0), srng.uniform(-52.0, 50.0)
    if PL.r(x, y) > REACH_M - 2.0 or grove(x, y) > 0.9 or not free(x, y, 1.0) or srng.random() < 0.4:
        continue
    K.blob('stone', x, y, 0.0, srng.uniform(0.25, 0.55), 0.55)
    placed += 1
spots = [(-6.0, 20.0), (-5.2, 22.4), (-20.2, 12.4), (TX + 0.5, TY - 5.4), (30.0, 8.6), (2.6, 0.8), (-2.6, -7.0), (22.0, -9.0)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1700)

K.build({'mud': M['fjMud'], 'mud2': M['fjMud2'], 'lime': M['fjLime'], 'sarooj': M['fjSarooj'], 'water': M['fjWater'], 'wood': M['fjWood'],
         'dark': M['fjDark'], 'palm': M['fjPalm'], 'bush': M['fjBush'], 'stone': M['fjStone']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('aflaj-of-oman-falaj-daris')

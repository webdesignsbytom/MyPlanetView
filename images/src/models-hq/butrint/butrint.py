# Butrint, Albania, in the high-quality look (hq.py, parts.py), laid out in metres (the site drawn closer
# together, to fit): the Greek theatre at the foot of the wooded acropolis hill, its fan of limestone
# seats in fourteen rows parted by five stairways, the sloping retaining walls at its ends and the
# walkway wall along its top; its round orchestra standing in water, as it does, in a stone kerb; the
# Roman stage in front: the raised pulpitum with its niches, the scaenae frons ruined in steps round
# its three doorways, the column stumps on their pedestals and the pair still carrying its architrave,
# the stage rooms' low walls behind. On the left the Hellenistic city wall of great battered blocks,
# following the ground, with the Lion Gate: the low doorway under its huge lintel carved with a lion
# biting a bull's head. On the right the Venetian tower by the Vivari channel: its battered foot and
# rounded cordon, quoins, small framed windows and loops, the doorway in its stone surround, the
# corbels carrying the crenellated parapet. In front the baptistery's ruined circle: its low wall, the
# two rings of granite columns on their stylobates, the mosaic floor of medallions and a wave band,
# the cross-shaped font. Gravel paths, the channel with its reeds and a boat, trees, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P butrint.py -- butrint-1024.png 1024 butrint.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(2391)
PL = Plan(0.044, origin=(0.0, 0.0))
S = PL.S

M['btStone'] = cavity(ashlar('btStone', '#d2c6a9', '#b3a689', '#c6b899', 1.5, 0.55, S), 0.03, 0.45)
M['btSeat'] = material('btSeat', '#d6cdb6', 0.85, vary='#beb498', vary_scale=18, bump=0.3, bump_scale=400)
M['btRiser'] = cavity(material('btRiser', '#ada38a', 0.9, vary='#9a9078', vary_scale=14, bump=0.3, bump_scale=300), 0.02, 0.5)
M['btStair'] = material('btStair', '#c2b89f', 0.85, vary='#b0a68c', vary_scale=18, bump=0.3, bump_scale=400)
M['btWall'] = cavity(ashlar('btWall', '#c8bb9d', '#a5987b', '#b9ac8d', 2.2, 1.0, S), 0.03, 0.45)
M['btRubble'] = cavity(rubble('btRubble', '#bba98a', '#8a7e69', 0.7, 0.35, S, vary='#a7967a'), 0.03, 0.45)
M['btQuoin'] = cavity(ashlar('btQuoin', '#ddd2b8', '#b0a387', '#d2c6aa', 1.0, 0.5, S), 0.02, 0.5)
M['btLintel'] = cavity(material('btLintel', '#ddd3ba', 0.8, vary='#cfc4a8', vary_scale=14, bump=0.15, bump_scale=200), 0.05, 0.35)
M['btGranite'] = material('btGranite', '#8e8b88', 0.55, vary='#77746f', vary_scale=60, bump=0.12, bump_scale=400)
M['btMarble'] = material('btMarble', '#ece6d8', 0.45, vary='#dcd4c2', vary_scale=20, bump=0.05, bump_scale=200)
M['btGrass'] = material('btGrass', '#7a9f4c', 0.9, vary='#6a9045', vary_scale=12, bump=0.25, bump_scale=200)
M['btGravel'] = material('btGravel', '#d6c9a8', 0.95, vary='#c8b996', vary_scale=14, bump=0.2, bump_scale=220)
M['btWater'] = material('btWater', '#3f8088', 0.06, vary='#4a8e92', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['btPool'] = material('btPool', '#5a7552', 0.08, vary='#66805a', vary_scale=5, coat=0.8, bump=0.04, bump_scale=40)
M['btBank'] = material('btBank', '#8b8259', 0.95, vary='#7b744f', vary_scale=10)
M['btPave'] = ashlar('btPave', '#cdc2a8', '#a99d84', '#c1b59a', 1.1, 0.8, S)
M['btMosaic'] = mosaic('btMosaic', ((0.55, '#ece0c4'), (0.2, '#d9a95a'), (0.15, '#c98a5a'), (0.1, '#9a9088')), scale=260.0, mortar='#e2d8c2')
M['btBorder'] = material('btBorder', '#4a4f57', 0.5, vary='#565b63', vary_scale=60)
M['btOchre'] = material('btOchre', '#d29a4c', 0.5, vary='#c58c40', vary_scale=60)
M['btReed'] = material('btReed', '#7c8c45', 0.8, vary='#a39a58', vary_scale=8)

TX, TY = -3.0, 5.0                          # the theatre's middle
R0, R1, D, H, N = 5.4, 6.3, 0.72, 0.42, 14  # the orchestra, the first row, a row's depth and rise, the rows
RT, ZT = R1 + N * D, N * H                  # the top row's back and height
A0, A1 = math.radians(-8.0), math.radians(188.0)
AXES = [math.radians(a) for a in (24.0, 57.0, 90.0, 123.0, 156.0)]
HW, GAP = 0.42, 0.03                        # a stairway's half width, the joint beside it
WL, CHL = -0.35, -1.4                       # the orchestra's water, the channel's
BX, BY, BR_IN, BR_OUT, BFL = 6.0, -19.5, 6.6, 7.3, -0.3     # the baptistery: middle, wall, floor
VX, VY = 19.5, 1.5                          # the Venetian tower
CITY = [(-12.5, -26.5), (-24.5, -17.5), (-28.5, 0.0), (-27.5, 11.0)]
PATHS = [([(-2.0, -36.0), (-3.5, -27.0), (-3.0, -15.0), (-3.0, -8.6)], 2.6),
         ([(-3.0, -15.0), (8.0, -10.5), (14.0, -6.0), (VX, -3.2)], 2.4),
         ([(-28.0, -34.5), (-18.5, -22.0), (-14.5, -17.0), (-3.0, -15.0)], 2.4),
         ([(-3.0, -19.5), (BX - BR_OUT, BY)], 1.8)]


# ------------------------------------------------------------------ the ground: grass, the hill, the channel, the orchestra's water, the baptistery's floor
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def chx(Y):
    return 25.0 + 0.12 * Y


def hill(X, Y):
    return 7.4 * ease((Y - TY - 2.0) / 20.0) * ease((chx(Y) - 3.0 - X) / 12.0)


def polar(X, Y):
    return math.hypot(X - TX, Y - TY), math.atan2(Y - TY, X - TX)


def in_fan(a):
    return a >= A0 or a <= A1 - 2 * math.pi


def gh(X, Y):
    cx = chx(Y)
    if X >= cx:
        return CHL
    r, a = polar(X, Y)
    if r < R0 + 0.25:
        return WL
    if r < RT - 0.2 and in_fan(a):
        return 0.0 if r < R1 - 0.05 else -0.5
    h = hill(X, Y)
    if r >= RT - 0.2:
        h = max(h, (ZT - 0.12) * (1.0 - ease((r - RT - 1.5) / 8.0)) * ease((Y - TY + 5.0) / 3.0))
    if r < RT:
        h = min(h, ZT - 0.12)
    if math.hypot(X - BX, Y - BY) < BR_IN + 0.1:
        return BFL
    if X > cx - 3.0:
        h = CHL + (h - CHL) * ease((cx - X) / 3.0)
    return h


def seg_dist(X, Y, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(X - ax - t * dx, Y - ay - t * dy)


def on_path(X, Y):
    return any(seg_dist(X, Y, *a, *b) < w / 2 for pts, w in PATHS for a, b in zip(pts, pts[1:]))


def floor_pick(d, b):
    """The baptistery's mosaic: a dark border, medallions in the outer field, a wave band, dark rings."""
    if d > 6.3:
        return 5
    if d > 5.0:
        k = round(b / (math.pi / 12))
        mx, my = 5.65 * math.cos(k * math.pi / 12), 5.65 * math.sin(k * math.pi / 12)
        dm = math.hypot(d * math.cos(b) - mx, d * math.sin(b) - my)
        return 8 if dm < 0.3 else 5 if dm < 0.44 else 4
    if d > 4.9 or 3.12 < d < 3.25 or 1.85 < d < 2.0:
        return 5
    if 3.3 < d < 4.3 and abs(d - 3.8 - 0.22 * math.sin(12 * b)) < 0.09:
        return 5
    if d < 1.85:
        return 7
    return 4


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    cx = chx(Y)
    if X >= cx - 0.02:
        return 2
    r, a = polar(X, Y)
    if r < R0 + 0.25:
        return 3
    d = math.hypot(X - BX, Y - BY)
    if d < BR_IN + 0.1:
        return floor_pick(d, math.atan2(Y - BY, X - BX))
    if X > cx - 3.0:
        return 6
    if on_path(X, Y):
        return 1
    if abs(X - TX) < 13.5 and TY - 13.8 < Y < TY + 1.0 or r < R1 and in_fan(a):
        return 7
    return 0


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S,
                   [M['btGrass'], M['btGravel'], M['btWater'], M['btPool'], M['btMosaic'], M['btBorder'], M['btBank'], M['btPave'], M['btOchre']],
                   pick, rings=340, segs=1100)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ring_solid(role, cx, cy, r0, r1, z0, z1, n=48):
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        K.solid(role, [(cx + r * math.cos(a), cy + r * math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))], z0, z1)


def ruin_line(role, ax, ay, bx, by, t, hfun, z0=-0.4, step=1.1, q=0.3):
    """A ruined wall from a to b, t thick, in blocks about `step` long, each topped at hfun(fraction along) cut to whole courses."""
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    cuts = [0.0]
    while cuts[-1] < L - 1.4 * step:
        cuts.append(cuts[-1] + step * rng.uniform(0.6, 1.4))
    cuts.append(L)
    for ta, tb in zip(cuts, cuts[1:]):
        top = max(q, round((hfun((ta + tb) / 2 / L) + rng.uniform(-0.35, 0.35)) / q) * q)
        K.solid(role, [(ax + ux * s + uy * o, ay + uy * s - ux * o) for s, o in ((ta, -t / 2), (tb, -t / 2), (tb, t / 2), (ta, t / 2))], z0, top)


# ------------------------------------------------------------------ the theatre's seats and stairways
def fan_piece(bm, prof, lo, hi, n):
    """A profile of (radius, height) swept round the theatre's middle between angle functions lo(r) and hi(r)."""
    rings = []
    for k in range(n + 1):
        t = k / n
        rings.append([bm.verts.new(PL.p(TX + r * math.cos(lo(r) + (hi(r) - lo(r)) * t), TY + r * math.sin(lo(r) + (hi(r) - lo(r)) * t), z)) for r, z in prof])
    m = len(prof)
    for A, B in zip(rings, rings[1:]):
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new((A[i], A[j], B[j], B[i]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


def stepped(r0, d, h, n, base):
    prof = [(r0, base)]
    for i in range(n):
        prof += [(r0 + i * d, (i + 1) * h), (r0 + (i + 1) * d, (i + 1) * h)]
    prof.append((r0 + n * d, base))
    return prof


seats, stairs = bmesh.new(), bmesh.new()
bounds = [A0] + AXES + [A1]
for k in range(len(bounds) - 1):
    a_lo, a_hi = bounds[k], bounds[k + 1]
    lo = (lambda r, a=a_lo, st=k > 0: a + (math.asin((HW + GAP) / r) if st else 0.0))
    hi = (lambda r, a=a_hi, st=k + 1 < len(bounds) - 1: a - (math.asin((HW + GAP) / r) if st else 0.0))
    fan_piece(seats, stepped(R1, D, H, N, -0.6), lo, hi, max(2, int((hi(RT) - lo(RT)) * 40)))
for a in AXES:
    c, s_ = math.cos(a), math.sin(a)
    prof = stepped(R1, D / 2, H / 2, 2 * N, -0.6)
    sides = [[stairs.verts.new(PL.p(TX + r * c - l * s_, TY + r * s_ + l * c, z)) for r, z in prof] for l in (-HW, HW)]
    add_prism(stairs, sides[0], sides[1])
bmesh.ops.recalc_face_normals(seats, faces=seats.faces)
for f in seats.faces:
    f.normal_update()
    f.material_index = 0 if f.normal.z > 0.5 else 1
multi('theatreSeats', seats, [M['btSeat'], M['btRiser']], smooth=False)
finish('theatreStairs', stairs, M['btStair'], smooth_sides=False)

# the walkway wall along the top, the sloping retaining walls at the fan's ends, the orchestra's kerb
fan_piece(K.bm('stone'), [(RT - 0.05, ZT - 0.6), (RT + 0.7, ZT - 0.6), (RT + 0.7, ZT + 0.5), (RT - 0.05, ZT + 0.5)], lambda r: A0, lambda r: A1, 120)
for a, sd in ((A0, 1.0), (A1, -1.0)):
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = sd * uy, -sd * ux
    prof = [(R1 - 0.5, -0.6), (RT + 0.7, -0.6), (RT + 0.7, ZT + 0.6), (R1 - 0.5, 1.2)]
    bm = K.bm('stone')
    add_prism(bm, [bm.verts.new(PL.p(TX + r * ux - 0.1 * nx, TY + r * uy - 0.1 * ny, z)) for r, z in prof],
              [bm.verts.new(PL.p(TX + r * ux + 1.0 * nx, TY + r * uy + 1.0 * ny, z)) for r, z in prof])
    add_prism(bm, [bm.verts.new(PL.p(TX + r * ux - 0.2 * nx, TY + r * uy - 0.2 * ny, z)) for r, z in ((R1 - 0.6, 1.1), (RT + 0.8, ZT + 0.5), (RT + 0.8, ZT + 0.8), (R1 - 0.6, 1.4))],
              [bm.verts.new(PL.p(TX + r * ux + 1.1 * nx, TY + r * uy + 1.1 * ny, z)) for r, z in ((R1 - 0.6, 1.1), (RT + 0.8, ZT + 0.5), (RT + 0.8, ZT + 0.8), (R1 - 0.6, 1.4))])
ring_solid('stone', TX, TY, R0, R0 + 0.5, WL - 0.2, 0.12, 64)

# ------------------------------------------------------------------ the stage: the pulpitum, the scaenae frons, the columns, the rooms behind
YP0, YP1, YF, YB = TY - 6.2, TY - 8.0, TY - 9.2, TY - 13.2
K.box('stone', TX - 11.0, YP1, TX + 11.0, YP0, -0.3, 1.1)
K.box('stone', TX - 11.15, YP0 - 0.15, TX + 11.15, YP0 + 0.2, 0.95, 1.3)
for k in range(9):
    K.opening('shade', TX + (k - 4) * 2.3, YP0, 0.05, 1.0 if k % 2 else 0.8, 0.75, 0.0, 1.0, 'rect' if k % 2 else 'round', 0.25)
for x0, x1, hf in ((TX - 12.5, TX - 6.4, lambda t: 2.6 + 1.0 * t), (TX - 4.8, TX - 1.3, lambda t: 3.2 - 0.6 * t),
                   (TX + 1.3, TX + 4.8, lambda t: 2.4 + 0.6 * math.sin(3.0 * t)), (TX + 6.4, TX + 12.5, lambda t: 2.4 - 1.4 * t)):
    ruin_line('stone', x0, (YF + YP1) / 2 + 0.03, x1, (YF + YP1) / 2 + 0.03, YP1 - YF + 0.06, hf, -0.3, 1.15, 0.45)
for xc, w in ((TX - 5.6, 1.6), (TX, 2.6), (TX + 5.6, 1.6)):
    K.box('stone', xc - w / 2 - 0.02, YF - 0.05, xc + w / 2 + 0.02, YP1 + 0.08, -0.3, 1.15)
K.box('stone', TX - 6.7, YF - 0.1, TX - 4.5, YP1 + 0.12, 3.1, 3.65)
for k, (dx, hc) in enumerate(((-9.6, 3.3), (-7.2, 3.3), (-2.1, 1.2), (2.1, 3.3), (7.2, 2.0), (9.6, 0.9))):
    x, y = TX + dx, YP1 + 0.75
    K.box('stone', x - 0.48, y - 0.48, x + 0.48, y + 0.48, 1.0, 1.9)
    K.box('stone', x - 0.56, y - 0.56, x + 0.56, y + 0.56, 1.75, 1.95)
    if hc > 3.0:
        column(f'stageCol{k}', M['btMarble'], *PL.xy(x, y), PL.p(0, 0, 1.95).z, hc * S, 0.27 * S, cap_mat=M['btMarble'], segs=16)
    else:
        cylinder(f'stageStump{k}', M['btMarble'], 0.27 * S, hc * S, PL.p(x, y, 1.95), segs=16, r2=0.26 * S)
K.box('stone', TX - 10.15, YP1 + 0.4, TX - 6.65, YP1 + 1.1, 5.2, 5.75)
K.box('stone', TX - 10.25, YP1 + 0.33, TX - 6.55, YP1 + 1.17, 5.7, 5.95)
ruin_line('stone', TX - 12.5, YB + 0.4, TX + 12.5, YB + 0.4, 0.8, lambda t: 1.3 + 0.7 * math.sin(7.0 * t) + 0.5 * math.sin(17.0 * t + 1.0), -0.3)
for sx in (-1, 1):
    ruin_line('stone', TX + sx * 12.1, YB + 0.8, TX + sx * 12.1, YF, 0.8, lambda t: 1.6 + 1.1 * t + 0.4 * math.sin(9.0 * t), -0.3)
    ruin_line('stone', TX + sx * 4.3, YB + 0.8, TX + sx * 4.3, YF, 0.6, lambda t: 0.9 + 0.5 * t, -0.3)
for x in (TX - 8.5, TX, TX + 8.5):
    K.opening('shade', x, YB, -0.05, 1.2, 1.0, 0.0, -1.0, 'rect', 0.2)

# ------------------------------------------------------------------ the city wall of great battered blocks, the Lion Gate
WT, BAT, ZREF = 2.6, 0.035, -2.0


def half(z):
    return WT / 2 - BAT * (z - ZREF)


def wall_run(ax, ay, bx, by, hfun, f0=0.0, f1=1.0, step=1.7, q=0.9):
    """The wall from a to b between fractions f0 and f1 along it, in blocks each topped at whole courses above the ground."""
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    s0, s1 = f0 * L, f1 * L
    n = max(1, round((s1 - s0) / step))
    bm = K.bm('wall')
    for i in range(n):
        ta, tb = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
        ga, gb = gh(ax + ux * ta, ay + uy * ta), gh(ax + ux * tb, ay + uy * tb)
        z0 = min(ga, gb) - 0.8
        top = round((max(ga, gb) + hfun((ta + tb) / 2 / L)) / q) * q
        rings = [[bm.verts.new(PL.p(ax + ux * s + uy * o * half(z), ay + uy * s - ux * o * half(z), z)) for o, z in ((-1, z0), (1, z0), (1, top), (-1, top))]
                 for s in (ta, tb)]
        add_prism(bm, rings[0], rings[1])


(ax, ay), (bx, by) = CITY[0], CITY[1]
L0 = math.hypot(bx - ax, by - ay)
ux, uy = (bx - ax) / L0, (by - ay) / L0
onx, ony = -uy, ux                      # the wall's outer face, towards the camera
GS, GW = L0 / 2, 1.1                   # the gate's place along the wall, its half width
gx, gy = ax + ux * GS, ay + uy * GS
GZ = gh(gx, gy)
wall_run(ax, ay, bx, by, lambda t: 2.4 + 9.0 * t if t < 0.25 else 4.6 + 0.4 * math.sin(9.0 * t), 0.0, (GS - GW) / L0)
wall_run(ax, ay, bx, by, lambda t: 4.8 - 0.6 * math.sin(6.0 * t), (GS + GW) / L0)
wall_run(*CITY[1], *CITY[2], lambda t: 4.3 + 0.5 * math.sin(8.0 * t + 0.5))
wall_run(*CITY[2], *CITY[3], lambda t: 3.8 - 2.4 * t + 0.4 * math.sin(10.0 * t))
LZ0, LZ1 = GZ + 2.7, GZ + 3.8           # the lintel
WTOP = round((GZ + 5.2) / 0.9) * 0.9
for role, z0, z1, s0, s1, o in (('lintel', LZ0, LZ1, GS - 2.2, GS + 2.2, 0.14), ('wall', LZ1 - 0.05, WTOP, GS - GW - 0.02, GS + GW + 0.02, 0.0)):
    bm = K.bm(role)
    rings = [[bm.verts.new(PL.p(ax + ux * s + uy * sg * (half(z) + o), ay + uy * s - ux * sg * (half(z) + o), z)) for sg, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))]
             for s in (s0, s1)]
    add_prism(bm, rings[0], rings[1])
K.box('gravel', gx - 1.0, gy - 1.0, gx + 1.0, gy + 1.0, GZ - 0.4, GZ + 0.04)
LION = [(-1.05, 0.35), (-1.0, 0.62), (-0.92, 0.66), (-0.94, 0.5), (-0.82, 0.42), (-0.55, 0.52), (-0.1, 0.5), (0.1, 0.62), (0.3, 0.74), (0.5, 0.7),
        (0.66, 0.56), (0.7, 0.42), (0.55, 0.36), (0.45, 0.22), (0.5, 0.02), (0.36, 0.02), (0.28, 0.2), (-0.4, 0.2), (-0.5, 0.02), (-0.64, 0.02), (-0.7, 0.28)]
BULL = [(0.6, 0.05), (0.86, 0.05), (0.92, 0.25), (1.05, 0.42), (0.9, 0.36), (0.74, 0.38), (0.6, 0.48), (0.62, 0.34), (0.55, 0.22)]
FACE = half(LZ0 + 0.55) + 0.14
K.relief('lintel', gx, gy, onx, ony, FACE - 0.05, FACE + 0.32, [(1.4 * u, LZ0 + 0.08 + 1.3 * v) for u, v in LION])
K.relief('lintel', gx, gy, onx, ony, FACE - 0.05, FACE + 0.24, [(1.4 * u, LZ0 + 0.08 + 1.3 * v) for u, v in BULL])
K.opening('shade', gx, gy, GZ, 2 * GW - 0.04, 2.7, onx, ony, 'rect', 0.2)

# ------------------------------------------------------------------ the Venetian tower by the channel
B0, B1, BZ, TOP = 3.8, 3.35, 3.2, 13.0
bm = K.bm('rubble')
add_prism(bm, [bm.verts.new(PL.p(VX + sx * B0, VY + sy * B0, -1.2)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
          [bm.verts.new(PL.p(VX + sx * B1, VY + sy * B1, BZ)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
K.box('rubble', VX - B1, VY - B1, VX + B1, VY + B1, BZ - 0.1, TOP)
tout = [(VX - B1, VY - B1), (VX + B1, VY - B1), (VX + B1, VY + B1), (VX - B1, VY + B1)]
K.band('quoin', tout, BZ - 0.15, BZ + 0.3, 0.2)
K.band('quoin', tout, BZ - 0.05, BZ + 0.2, 0.32)
for k in range(17):
    z0 = BZ + 0.35 + k * 0.55
    lng = 1.0 if k % 2 else 0.55
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        cx, cy = VX + sx * B1, VY + sy * B1
        K.box('quoin', cx - sx * (lng if k % 2 else 0.55), cy + sy * 0.05, cx + sx * 0.05, cy - sy * (0.55 if k % 2 else lng), z0, z0 + 0.5)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    for k in range(6):
        u = -2.75 + 1.1 * k
        K.side_prism('quoin', VX + nx * B1 - ny * u, VY + ny * B1 + nx * u, nx, ny, 0.4, [(-0.1, TOP - 0.8), (0.12, TOP - 0.8), (0.5, TOP - 0.1), (0.5, TOP + 0.05), (-0.1, TOP + 0.05)])
K.band('rubble', tout, TOP - 0.05, TOP + 1.2, 0.5)
K.band('quoin', tout, TOP + 1.1, TOP + 1.3, 0.56)
K.merlons([(VX - B1 - 0.25, VY - B1 - 0.25), (VX + B1 + 0.25, VY - B1 - 0.25), (VX + B1 + 0.25, VY + B1 + 0.25), (VX - B1 - 0.25, VY + B1 + 0.25)],
          TOP + 1.3, w=0.95, h=1.0, step=1.75, depth=0.5, role='rubble')
for x, z in ((VX - 1.3, 7.2), (VX + 1.4, 10.2)):
    K.window(x, VY - B1, z, 0.75, 1.15, 0.0, -1.0, frame='quoin', glass='shade', bars=False)
K.window(VX, VY - B1, 4.4, 0.24, 1.2, 0.0, -1.0, frame='quoin', glass='shade', sill=False, bars=False)
for y, z in ((VY + 1.0, 9.2), (VY - 1.4, 5.0)):
    K.window(VX - B1, y, z, 0.75 if z > 8.0 else 0.24, 1.15, -1.0, 0.0, frame='quoin', glass='shade', bars=False, sill=z > 8.0)
K.box('quoin', VX - 1.25, VY - B0 - 0.45, VX + 1.25, VY - B1, -1.0, 3.0)
K.portal(VX, VY - B0 - 0.45, -0.05, 1.1, 2.2, 0.0, -1.0, orders=1, shape='round', frame='quoin', inner='shade', door='door')

# ------------------------------------------------------------------ the baptistery: the ruined circle, the two rings of granite columns, the font
for k in range(56):
    a0, a1 = 2 * math.pi * k / 56, 2 * math.pi * (k + 1) / 56
    am = (a0 + a1) / 2
    if abs(math.atan2(math.sin(am - math.pi), math.cos(am - math.pi))) < 0.11:
        continue
    top = max(0.25, round((0.6 + 0.35 * math.sin(2 * am + 1.0) + 0.25 * math.sin(5 * am + 0.4) + rng.uniform(-0.15, 0.15)) / 0.25) * 0.25)
    K.solid('rubble', [(BX + r * math.cos(a), BY + r * math.sin(a)) for r, a in ((BR_IN, a0), (BR_OUT, a0), (BR_OUT, a1), (BR_IN, a1))], BFL - 0.3, top)
ring_solid('stone', BX, BY, 4.3, 4.9, BFL - 0.1, BFL + 0.22, 48)
ring_solid('stone', BX, BY, 2.7, 3.3, BFL - 0.1, BFL + 0.22, 40)
BROKEN = {3: 1.1, 7: 1.7, 12: 0.8, 18: 1.3, 21: 0.9}
for k in range(24):
    inner = k >= 16
    r, n, j = (3.0, 8, k - 16) if inner else (4.6, 16, k)
    a = 2 * math.pi * (j + 0.5) / n
    x, y = BX + r * math.cos(a), BY + r * math.sin(a)
    if k in BROKEN:
        cylinder(f'bapStump{k}', M['btGranite'], 0.21 * S, BROKEN[k] * S, PL.p(x, y, BFL + 0.2), segs=14, r2=0.2 * S)
    else:
        column(f'bapCol{k}', M['btGranite'], *PL.xy(x, y), PL.p(0, 0, BFL + 0.2).z, 2.8 * S, 0.22 * S, cap_mat=M['btMarble'], segs=14)
CROSS = [(-0.45, -1.3), (0.45, -1.3), (0.45, -0.45), (1.3, -0.45), (1.3, 0.45), (0.45, 0.45), (0.45, 1.3), (-0.45, 1.3), (-0.45, 0.45), (-1.3, 0.45), (-1.3, -0.45),
         (-0.45, -0.45)]
K.solid('marble', [(BX + 1.25 * x, BY + 1.25 * y) for x, y in CROSS], BFL - 0.1, BFL + 0.3)
K.solid('shade', [(BX + 0.9 * x, BY + 0.9 * y) for x, y in CROSS], BFL - 0.05, BFL + 0.32)

# ------------------------------------------------------------------ the channel's reeds and boat, trees, people
for k in range(26):
    Y = -28.0 + 2.4 * k
    if abs(Y - VY) < 6.0:
        continue
    X = chx(Y) - 0.3 + rng.uniform(-0.4, 0.4)
    if PL.r(X, Y) > PL.reach - 2.0:
        continue
    for j in range(5):
        a = rng.uniform(0.0, 2 * math.pi)
        bx_, by_ = X + 0.35 * math.cos(a), Y + 0.35 * math.sin(a)
        bar(f'reed{k}_{j}', M['btReed'], PL.p(bx_, by_, CHL - 0.1), PL.p(bx_ + 0.3 * math.cos(a), by_ + 0.3 * math.sin(a), CHL + rng.uniform(1.4, 2.3)), 0.09 * S)
for k, (x, y, h, r, m) in enumerate(((-17.0, 21.5, 9.0, 3.3, 'leaf'), (-10.5, 25.5, 9.5, 3.4, 'leafDark'), (-2.0, 26.8, 8.0, 3.0, 'leaf'), (6.5, 24.5, 9.5, 3.4, 'leafDark'),
                                     (13.5, 20.0, 8.0, 3.0, 'leaf'), (-22.5, 14.5, 8.5, 3.1, 'leafDark'), (-23.5, 4.0, 7.0, 2.7, 'leaf'), (19.5, 12.5, 7.5, 2.9, 'leafDark'),
                                     (-6.0, 24.0, 6.0, 2.4, 'leafDark'), (2.5, 23.5, 6.5, 2.5, 'leaf'), (10.5, 23.0, 6.0, 2.3, 'leaf'), (16.0, -15.0, 5.5, 2.4, 'leaf'),
                                     (-10.0, -24.5, 4.5, 2.0, 'leafDark'), (-19.0, 10.0, 5.0, 2.2, 'leaf'))):
    p = PL.p(x, y, gh(x, y))
    tree(f'tree{k}', p.x, p.y, h=h * S, r=r * S, z=p.z, mat=m)
K.people([(-3.2, -29.0), (-2.6, -23.0), (-3.4, -12.0), (5.0, -11.5), (12.0, -7.0), (-16.5, -19.0), (-11.0, -16.0), (1.8, -18.5, BFL), (8.5, -22.5, BFL),
          (-6.0, 13.0, 1.68), (1.0, 15.5, 2.94), (-9.0, 2.0, 0.0), (17.5, -4.0)], PL.people_scale(), seed=2391)
K.build({'stone': M['btStone'], 'wall': M['btWall'], 'rubble': M['btRubble'], 'quoin': M['btQuoin'], 'marble': M['btMarble'], 'gravel': M['btGravel'], 'lintel': M['btLintel'],
         'shade': M['shadow'], 'door': M['door']})

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('butrint')

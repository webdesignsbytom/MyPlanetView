# Sukur's Cultural Landscape in the high-quality look (hq.py, parts.py), laid out in metres, its hill drawn far
# smaller and lower than it is: the low hilltop ringed by terraces, each held up by its battered dry-stone wall
# of rough granite fieldstones, their fields in contour rows of green sorghum, stubble and fallow grass. On the
# top, the Hidi's palace inside its high dry-stone wall with the paved walk round it; its gateway between two
# rounded piers, with granite jambs and a lintel slab; the paved way running straight down the hill from it
# between its own walls, in flights of stone steps through each terrace wall, and paved paths along the
# terraces to two homesteads. Inside the palace: the Hidi's compound raised on its walled platform, its round
# houses of stone and mud under steep thatched roofs laid in courses, each with a pot on its top, joined by
# walls round a paved court with its granaries; the walls dividing the yards; the wives' houses; the sunken
# bull pen under its thatch; the round granaries on their stone footings in their yard; the threshing floor;
# the gatekeeper's hut; the granite boulders and a big shade tree. Shade trees, bushes and boulders on the
# terraces; people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P sukur.py -- sukur-1024.png 1024 sukur.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.031)
S = PL.S
rng = random.Random(1123)

HX, HY = 0.0, -1.0                 # the hilltop's middle
AY = 0.94                          # the contours' squash: q metres out along x is q * AY along y
R = 1.6                            # each terrace's rise
WALLS = [29.5, 33.5, 37.5, 41.5]   # the terrace walls' feet, at these q
ZT = R * len(WALLS)                # the hilltop
PQ = 27.0                          # the palace wall's outer face
PWT, PWH = 1.3, 2.6                # its thickness and height
TH = math.radians(-115.4)          # the gate and the paved way down, from the middle (toward the camera)
PW = 2.4                           # the paved way's width
FT = 0.7                           # the thickness of the walls each side of it
STAIR, NSTEP = 2.4, 6              # each flight's length and its treads
RC, RR = (3.0, 6.0), 8.5           # the Hidi's compound: its court's middle and the ring its houses stand on
RP, PH2 = 12.1, 1.0                # its platform's radius and height
TF = (6.5, -13.0, 3.6)             # the threshing floor

M['skDry'] = cavity(rubble('skDry', '#a39b8c', '#37332d', 0.55, 0.38, S, vary='#7d766a', joint=0.13), 0.03, 0.5)
M['skDryOld'] = cavity(rubble('skDryOld', '#979183', '#34302a', 0.5, 0.35, S, vary='#736d62', joint=0.13), 0.03, 0.5)
M['skSlab'] = cavity(rubble('skSlab', '#aca393', '#5e584f', 0.9, 0.9, S, vary='#998f80', joint=0.05), 0.02, 0.5)
M['skGranite'] = cavity(material('skGranite', '#988f81', 0.8, vary='#787166', vary_scale=14, bump=0.8, bump_scale=120), 0.05, 0.5)
M['skMud'] = material('skMud', '#a98b63', 0.9, vary='#9b7e58', vary_scale=14, bump=0.3, bump_scale=180)
M['skThatch'] = thatch('skThatch', '#c8aa6c', '#8b6d40')
M['skThatchOld'] = thatch('skThatchOld', '#a99a7b', '#6d6251')
M['skShade'] = material('skShade', '#2a241e', 0.9)
M['skWood'] = material('skWood', '#5c4733', 0.8, vary='#4f3d2b', vary_scale=40)
M['skPot'] = material('skPot', '#7d6048', 0.75, vary='#6e5440', vary_scale=30)
M['skTrunk'] = material('skTrunk', '#5f4b3a', 0.85, vary='#524133', vary_scale=40, bump=0.4, bump_scale=200)
M['skLeaf'] = material('skLeaf', '#4d7535', 0.85, vary='#5b843d', vary_scale=60, bump=0.6, bump_scale=300)
M['skLeaf2'] = material('skLeaf2', '#68893a', 0.85, vary='#759644', vary_scale=60, bump=0.6, bump_scale=300)
M['skYard'] = material('skYard', '#bba882', 0.95, vary='#a38f69', vary_scale=9, bump=0.4, bump_scale=500)
M['skPave'] = rubble('skPave', '#b1a896', '#6c655a', 0.75, 0.75, S, vary='#9e9584', joint=0.06)
M['skFloor'] = material('skFloor', '#a88f66', 0.85, vary='#9c845d', vary_scale=10, bump=0.2, bump_scale=300)
M['skCrop'] = material('skCrop', '#6f9440', 0.95, vary='#7ea24a', vary_scale=40, bump=0.6, bump_scale=700)
M['skCrop2'] = material('skCrop2', '#5b8036', 0.95, vary='#668a3c', vary_scale=40, bump=0.6, bump_scale=700)
M['skFurrow'] = material('skFurrow', '#a69a6c', 0.95, vary='#988d62', vary_scale=40, bump=0.5, bump_scale=600)
M['skStubble'] = material('skStubble', '#c2ac76', 0.95, vary='#b19c68', vary_scale=40, bump=0.5, bump_scale=600)
M['skGrass'] = material('skGrass', '#8aa152', 0.95, vary='#7c9549', vary_scale=18, bump=0.4, bump_scale=500)
M['skSide1'] = material('skSide1', '#7d6a50', 0.95, vary='#715f47', vary_scale=20, bump=0.4, bump_scale=300)
M['skSide2'] = material('skSide2', '#6c5b44', 0.95, vary='#62523d', vary_scale=20, bump=0.4, bump_scale=300)


# ------------------------------------------------------------------ the hill's contours and the paved way
def unit(x, y):
    n = math.hypot(x, y)
    return x / n, y / n


UX, UY = unit(math.cos(TH), AY * math.sin(TH))    # down the way
NX, NY = -UY, UX                                  # across it


def wob(t, rho):
    """How far the contour at angle t and distance rho swells out or pulls in, so the terraces wander."""
    return 0.03 * math.sin(3 * t + 0.7 + 0.04 * rho) + 0.018 * math.sin(5 * t + 2.1 - 0.07 * rho) + 0.01 * math.sin(9 * t + 0.25 * rho)


def angle(x, y):
    return math.atan2((y - HY) / AY, x - HX)


def q(x, y):
    """How far out a point is, on the hill's contours (metres along x)."""
    dx, dy = x - HX, (y - HY) / AY
    rho = math.hypot(dx, dy)
    return rho * (1 + wob(math.atan2(dy, dx), rho))


def contour(Q, t):
    rho = Q
    for _ in range(8):
        rho = Q / (1 + wob(t, rho))
    return HX + rho * math.cos(t), HY + AY * rho * math.sin(t)


def along(x, y):
    return (x - HX) * UX + (y - HY) * UY


def across(x, y):
    return (x - HX) * NX + (y - HY) * NY


def way_at(a, d):
    return HX + a * UX + d * NX, HY + a * UY + d * NY


def on_way(x, y, half):
    return along(x, y) > 0 and abs(across(x, y)) < half


def foot(Q):
    """How far down the way its middle line meets the terrace wall whose foot is at Q."""
    return along(*contour(Q + 0.25, TH))


FLIGHTS = [(foot(Q) - STAIR, foot(Q), ZT - k * R) for k, Q in enumerate(WALLS)]    # (top, bottom, the level above)
A_GATE = along(*contour(PQ, TH))


def terrace_z(qq):
    z = ZT
    for Q in WALLS:
        z -= R * min(1.0, max(0.0, (qq - Q) / 0.2))
    return z


def height(x, y):
    if on_way(x, y, PW / 2):
        a = along(x, y)
        for a0, a1, top in FLIGHTS:
            if a0 < a < a1:
                return top - R - 0.15
    rp = math.hypot(x - RC[0], y - RC[1])
    return terrace_z(q(x, y)) + PH2 * (1.0 - sst(RP - 0.6, RP - 0.3, rp))


def wrap(t):
    return (t + math.pi) % (2 * math.pi) - math.pi


# the homesteads on the terraces, each at the end of a paved path along its terrace: (q, angle from the way)
HOMES = [(39.3, math.radians(77.4)), (35.3, math.radians(-79.0))]
BRANCHES = [(qc, sorted((0.03, t - math.copysign(0.09, t)))) for qc, t in HOMES]


def segment_d(x, y, a, b):
    """Distance from (x, y) to the segment a-b."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)


GATE_IN = way_at(A_GATE - PWT - 0.6, 0.0)
INNER = [(GATE_IN, (3.0, -8.2), 1.1), ((-2.7, -14.0), (TF[0] - 3.0, TF[1]), 0.9), ((-5.6, -16.9), (-15.2, -7.6), 0.9),
         ((3.0, -6.0), (3.0, -1.0), 1.2), ((-10.0, 0.0), (-13.5, 4.4), 0.8), ((14.0, -2.0), (19.5, 4.8), 0.8)]


def pick(z, nz, x, y):
    mx, my = x / S, y / S
    qq = q(mx, my)
    if on_way(mx, my, PW / 2 + 0.1) and qq > PQ - 1.5:
        return 1
    if qq < PQ:
        if math.hypot(mx - TF[0], my - TF[1]) < TF[2]:
            return 6
        if qq > PQ - 2.4 + 0.8 * math.sin(angle(mx, my) * 13):
            return 5                                                       # grass along the foot of the palace wall
        if math.hypot(mx - RC[0], my - RC[1]) < RR - 2.2 or any(segment_d(mx, my, a, b) < w for a, b, w in INNER):
            return 1
        return 0
    if qq < WALLS[0]:
        return 1
    t = angle(mx, my)
    d = wrap(t - TH)
    if any(abs(qq - qc) < 0.75 and lo < d < hi for qc, (lo, hi) in BRANCHES):
        return 1
    if any(-1.1 < qq - Q < -0.55 or 0.25 < qq - Q < 0.9 for Q in WALLS):
        return 5                                                           # the grassy verges along the walls
    k = sum(qq > Q for Q in WALLS)
    f = (t + math.pi) / (2 * math.pi) * 11 + 0.37 * k
    if f % 1.0 < 0.035 or f % 1.0 > 0.965:
        return 5                                                           # the grass between the plots
    kind = (int(f) * 5 + k * 3) % 4
    row = int(qq / 0.85) % 2
    return ((2, 7), (4, 3), (7, 2), (5, 3))[kind][row]


def side(z, x, y):
    return 8 if int(z / S / 0.8) % 2 == 0 else 9


ground_tile(lambda x, y: height(x / S, y / S) * S, [M['skYard'], M['skPave'], M['skCrop'], M['skFurrow'], M['skStubble'], M['skGrass'], M['skFloor'],
                                                    M['skCrop2'], M['skSide1'], M['skSide2']], pick, rings=300, segs=900, side=side, side_rows=12)
K = Kit(PL)


# ------------------------------------------------------------------ dry-stone walls
def wall_mesh(name, mat, line, thick, zb, zt, lean=0.15, rough=0.05, ragged=0.08, rows=4, seed=1):
    """A dry-stone wall along `line` ((x, y, nx, ny): its outer face's foot and outward normal), `thick` metres
    in toward -n, from zb to zt (a value for each point), its outer face leaning in by `lean` at the top, its
    stones' faces uneven by `rough` and its top by `ragged`."""
    wr = random.Random(seed)
    bm = bmesh.new()
    cols = []
    for (x, y, nx, ny), b, t in zip(line, zb, zt):
        t += ragged * (wr.random() - 0.5)
        col = []
        for j in range(rows + 1):
            f = j / rows
            d = -lean * f + rough * (wr.random() - 0.5)
            col.append(bm.verts.new(PL.p(x + nx * d, y + ny * d, b + (t - b) * f)))
        d = -lean - thick
        col.append(bm.verts.new(PL.p(x + nx * d, y + ny * d, t + ragged * 0.5 * (wr.random() - 0.5))))
        col.append(bm.verts.new(PL.p(x + nx * d, y + ny * d, b)))
        cols.append(col)
    for c0, c1 in zip(cols, cols[1:]):
        for j in range(len(c0) - 1):
            bm.faces.new((c0[j], c1[j], c1[j + 1], c0[j + 1]))
    for c in (cols[0], cols[-1]):
        bm.faces.new(c)
    return finish(name, bm, mat, smooth_sides=False)


def with_normals(pts):
    """A closed loop of (x, y) points, counter-clockwise, with their outward normals."""
    n = len(pts)
    out = []
    for i, (x, y) in enumerate(pts):
        tx, ty = unit(pts[(i + 1) % n][0] - pts[i - 1][0], pts[(i + 1) % n][1] - pts[i - 1][1])
        out.append((x, y, ty, -tx))
    return out


def runs(line, keep):
    """The stretches of a closed loop where keep(x, y) holds (the loop is cut at least once)."""
    flags = [keep(p[0], p[1]) for p in line]
    start = flags.index(False)
    out, cur = [], []
    for i in range(1, len(line) + 1):
        k = (start + i) % len(line)
        if flags[k]:
            cur.append(line[k])
        elif cur:
            out.append(cur)
            cur = []
    return out


def ring_walls(name, mat, Q, half, zb, zt, thick, **kw):
    """A wall round the hill on the contour Q, cut where the paved way passes."""
    n = int(2 * math.pi * Q / 0.3)
    line = with_normals([contour(Q, 2 * math.pi * i / n) for i in range(n)])
    for k, run in enumerate(runs(line, lambda x, y: not on_way(x, y, half))):
        wall_mesh(f'{name}{k}', mat, run, thick, [zb] * len(run), [zt] * len(run), seed=hash(name) % 1000 + k, **kw)


def free_wall(name, pts, h, thick=0.8, mat='skDry', seed=3):
    """A free-standing wall along a polyline, h metres over the ground."""
    line = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 0.35))
        tx, ty = unit(x1 - x0, y1 - y0)
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            line.append((x - ty * thick / 2, y + tx * thick / 2, -ty, tx))
    zs = [height(x + ty_ * thick / 2, y - tx_ * thick / 2) for x, y, ty_, tx_ in line]
    wall_mesh(name, M[mat], line, thick, [z - 0.3 for z in zs], [z + h for z in zs], lean=0.08, seed=seed)


# the terrace walls, each a little above the field it holds up
for k, Q in enumerate(WALLS):
    top = ZT - k * R
    ring_walls(f'skTerrace{k}', M['skDryOld'], Q + 0.25, PW / 2 + 0.35, top - R - 0.5, top + 0.2, 0.75, lean=0.15)

# the palace wall, its gate in the front
ring_walls('skPalaceWall', M['skDry'], PQ, PW / 2, ZT - 0.4, ZT + PWH, PWT, lean=0.22, rough=0.06, ragged=0.22, rows=6)

# the Hidi's platform, its steps in the front
n = 160
line = with_normals([(RC[0] + RP * math.cos(2 * math.pi * i / n), RC[1] + RP * math.sin(2 * math.pi * i / n)) for i in range(n)])
for k, run in enumerate(runs(line, lambda x, y: not (abs(x - RC[0]) < 1.7 and y < RC[1]))):
    wall_mesh(f'skPlatform{k}', M['skDry'], run, 0.8, [ZT - 0.3] * len(run), [ZT + PH2 + 0.25] * len(run), lean=0.12, seed=40 + k)
for j in range(4):
    K.box('step', RC[0] - 1.6, -8.0 + 0.5 * j, RC[0] + 1.6, -5.3, ZT - 0.3, ZT + 0.25 * (j + 1))

# ------------------------------------------------------------------ the gateway
WA = math.atan2(UY, UX)
for s in (-1, 1):
    px, py = way_at(A_GATE - PWT / 2, s * (PW / 2 + 0.9))
    cylinder(f'skGatePier{s}', M['skDry'], 1.05 * S, (PWH + 0.9) * S, PL.p(px, py, ZT - 0.3), segs=28)
    cylinder(f'skGatePierCap{s}', M['skGranite'], 0.85 * S, 0.3 * S, PL.p(px, py, ZT + PWH + 0.6), segs=20)
    jx, jy = way_at(A_GATE - 0.3, s * (PW / 2 + 0.05))
    K.turned_box('granite', jx, jy, 0.9, 0.42, ZT - 0.2, ZT + 2.75, WA)
K.turned_box('granite', *way_at(A_GATE - 0.3, 0.0), 1.05, PW + 1.3, ZT + 2.75, ZT + 3.2, WA)
K.turned_box('step', *way_at(A_GATE - 0.6, 0.0), 1.6, PW - 0.1, ZT - 0.3, ZT + 0.12, WA)

# ------------------------------------------------------------------ the paved way down: its flights of steps and its walls
for a0, a1, top in FLIGHTS:
    t = (a1 - a0) / NSTEP
    for j in range(NSTEP):
        K.turned_box('step', *way_at(a0 + (j + 0.5) * t, 0.0), t + 0.02, PW + 0.2, top - R - 0.5, top - (j + 1) * R / (NSTEP + 1), WA)

A_END = FLIGHTS[0][0]
while PL.r(*way_at(A_END, PW / 2 + FT)) < PL.reach - 1.0:
    A_END += 0.1
for s in (-1, 1):
    spans = [(FLIGHTS[0][0] - 0.3, A_END)]
    for qc, t in HOMES:
        if across(*contour(qc, TH + math.copysign(0.05, t))) * s > 0:                  # the path to this homestead leaves on this side
            g = along(*contour(qc, TH))
            cut = []
            for a, b in spans:
                cut += [(a, g - 0.9), (g + 0.9, b)] if a < g < b else [(a, b)]
            spans = cut
    for k, (a, b) in enumerate(spans):
        m = int((b - a) / 0.25)
        line = [(*way_at(a + (b - a) * i / m, s * (PW / 2 + FT)), s * NX, s * NY) for i in range(m + 1)]
        zt = [terrace_z(q(x, y)) + 0.75 for x, y, _, _ in line]
        zb = [min(z - 0.75, height(*way_at(along(x, y), 0.0))) - 0.5 for (x, y, _, _), z in zip(line, zt)]
        wall_mesh(f'skWayWall{s}{k}', M['skDry'], line, FT, zb, zt, lean=0.08, seed=60 + k + s)


# ------------------------------------------------------------------ round houses and granaries
def lath(name, mat, prof, x, y, z, segs=32):
    """A turned piece from (radius, height) pairs in metres."""
    lathe(name, mat, [(r * S, h * S) for r, h in prof], PL.p(x, y, z), segs=segs, smooth=True)


def roof(name, x, y, z, r, rise, over=0.5, courses=4, mat='skThatch', pot=True):
    """A steep conical thatched roof over a wall of radius r, laid in courses, each stepping out over the one
    below, with a clay pot on its top."""
    eave = r + over
    prof = [(r * 0.85, 0.35), (eave, -0.1), (eave + 0.03, 0.12)]
    for i in range(1, courses + 1):
        h = rise * i / (courses + 1)
        prof += [(eave * (1 - h / rise) + 0.02, h - 0.04), (eave * (1 - h / rise) + 0.14, h + 0.06)]
    prof += [(0.22, rise - 0.2), (0.0, rise - 0.05)]
    lath(name, M[mat], prof, x, y, z, 40)
    if pot:
        lath(name + 'Pot', M['skPot'], ((0.0, 0.0), (0.12, 0.0), (0.27, 0.12), (0.29, 0.26), (0.18, 0.42), (0.12, 0.46), (0.16, 0.52), (0.0, 0.52)),
             x, y, z + rise - 0.25, 16)


def doorway(x, y, z, r, nx, ny, w=0.72, h=1.32):
    K.opening('wood', x + nx * r, y + ny * r, z, w + 0.24, h + 0.18, nx, ny, 'round', 0.3)
    K.opening('shade', x + nx * r, y + ny * r, z + 0.05, w, h, nx, ny, 'round', 0.42)


def hut(name, x, y, r, door, wall_h=2.2, steep=1.2, courses=4, mat='skThatch'):
    """A round house: its stone footing course, its mud-plastered wall, its doorway and its thatch."""
    z = height(x, y)
    cylinder(name + 'Stone', M['skDry'], (r + 0.06) * S, 1.3 * S, PL.p(x, y, z - 0.3), segs=36)
    cylinder(name + 'Wall', M['skMud'], r * S, (wall_h + 0.3) * S, PL.p(x, y, z - 0.3), segs=36)
    roof(name + 'Roof', x, y, z + wall_h - 0.15, r, steep * (r + 0.5), 0.5, courses, mat)
    doorway(x, y, z, r, *door)


def granary(name, x, y, r, door=(-0.45, -0.89)):
    """A round granary: its stone footing, its bellied mud body, its hatch and its thatched cap."""
    z = height(x, y)
    cylinder(name + 'Foot', M['skDry'], (r + 0.2) * S, 0.8 * S, PL.p(x, y, z - 0.3), segs=24)
    lath(name, M['skMud'], ((0.0, 0.0), (r * 0.8, 0.0), (r, 0.35), (r * 1.06, 0.9), (r * 0.98, 1.45), (r * 0.7, 1.8), (r * 0.45, 1.95), (0.0, 1.97)),
         x, y, z + 0.5, 28)
    roof(name + 'Cap', x, y, z + 2.2, r * 0.62, 1.35 * r, 0.3, 2)
    K.opening('shade', x + door[0] * r * 1.03, y + door[1] * r * 1.03, z + 1.45, 0.42, 0.45, door[0], door[1], 'round', 0.3)


def arc(c, r, a0, a1):
    n = max(2, int(abs(a1 - a0) / 4))
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# the Hidi's compound on its platform: the houses round the court, the largest at the back, joined by walls
COMPOUND = [(30, 2.3), (70, 2.6), (112, 3.1), (152, 2.5), (192, 2.3), (345, 2.2)]
for k, (a, r) in enumerate(COMPOUND):
    x, y = RC[0] + RR * math.cos(math.radians(a)), RC[1] + RR * math.sin(math.radians(a))
    big = r > 3.0
    hut(f'skHidi{k}', x, y, r, unit(RC[0] - x, RC[1] - y), 2.7 if big else 2.2, 1.25 if big else 1.2, 5 if big else 4)
for k, ((a, ra), (b, rb)) in enumerate(zip(COMPOUND, COMPOUND[1:] + COMPOUND[:1])):
    a1 = a + math.degrees(math.asin(ra / RR)) * 0.8
    b1 = (b if b > a else b + 360) - math.degrees(math.asin(rb / RR)) * 0.8
    spans = [(a1, 259.0), (281.0, b1)] if a1 < 270 < b1 else [(a1, b1)]
    for j, (s0, s1) in enumerate(spans):
        free_wall(f'skRing{k}{j}', arc(RC, RR, s0, s1), 1.9, 0.7, seed=k * 3 + j)
granary('skCourtGranary0', 5.5, 8.6, 0.95)
granary('skCourtGranary1', 0.4, 7.8, 0.9)

# the walls dividing the yards
for k, pts in enumerate(([(-9.0, 4.9), (-12.4, 4.55)], [(-14.6, 4.3), contour(PQ - 0.6, angle(-26.0, 2.6))], [(15.0, 5.6), (17.9, 5.3)],
                         [(20.1, 5.0), contour(PQ - 0.6, angle(25.0, 4.3))])):
    free_wall(f'skYardWall{k}', pts, 1.7, 0.8, seed=20 + k)

# the wives' houses behind, and their granary
for k, (x, y, r) in enumerate(((-19.5, 9.0, 2.1), (-14.0, 11.5, 2.3), (-9.5, 15.5, 2.0))):
    hut(f'skWife{k}', x, y, r, unit(0.25, -0.97), mat=('skThatch', 'skThatchOld')[k % 2])
granary('skWifeGranary', -11.0, 9.3, 0.95)

# the sunken bull pen, the gatekeeper's hut, the granaries' yard and the threshing floor
BX, BY = -17.0, -6.0
bz = height(BX, BY)
cylinder('skBullPen', M['skDry'], 2.4 * S, 1.4 * S, PL.p(BX, BY, bz - 0.3), segs=40)
roof('skBullRoof', BX, BY, bz + 0.95, 2.3, 2.1, 0.45, 3, 'skThatchOld', pot=False)
doorway(BX, BY, bz - 0.1, 2.4, *unit(11.4, -10.9), 0.8, 0.8)
hut('skGatekeeper', -16.5, -15.5, 1.8, unit(0.67, -0.74), mat='skThatchOld')
hut('skGuest0', -22.0, -4.0, 2.0, unit(0.6, -0.8))
hut('skGuest1', -20.5, -11.5, 1.9, unit(0.75, -0.66), mat='skThatchOld')

# the walled passage from the gate to the Hidi's steps, opening where the paths to the bull pen and the floor leave it
P0, P1 = way_at(A_GATE - PWT + 0.2, 0.0), (3.0, -8.2)
PU = unit(P1[0] - P0[0], P1[1] - P0[1])
PN = (-PU[1], PU[0])
PL_LEN = math.hypot(P1[0] - P0[0], P1[1] - P0[1]) - 1.0
for s in (-1, 1):
    spans = [(0.0, PL_LEN)]
    for (ax, ay), (bx, by), w in INNER[1:3]:
        if ((bx - ax) * PN[0] + (by - ay) * PN[1]) * s > 0:
            g = (ax - P0[0]) * PU[0] + (ay - P0[1]) * PU[1]
            cut = []
            for a, b in spans:
                cut += [(a, g - w - 0.3), (g + w + 0.3, b)] if a < g < b else [(a, b)]
            spans = cut
    for k, (a, b) in enumerate(spans):
        off = s * 1.5
        free_wall(f'skPassage{s}{k}', [(P0[0] + PU[0] * a + PN[0] * off, P0[1] + PU[1] * a + PN[1] * off),
                                      (P0[0] + PU[0] * b + PN[0] * off, P0[1] + PU[1] * b + PN[1] * off)], 1.4, 0.7, seed=70 + k + s)
for k, (x, y, r) in enumerate(((12.5, -9.0, 1.1), (16.0, -11.5, 1.2), (19.5, -9.0, 1.05), (14.5, -5.0, 1.15), (18.5, -4.5, 1.0), (21.5, -6.0, 0.95))):
    granary(f'skGranary{k}', x, y, r)
annulus('skFloorRim', M['skDry'], (TF[2] + 0.35) * S, TF[2] * S, PL.p(0, 0, ZT - 0.2).z, PL.p(0, 0, ZT + 0.2).z, segs=64, center=PL.xy(TF[0], TF[1]))

# ------------------------------------------------------------------ the homesteads on the terraces
for k, (qc, t) in enumerate(HOMES):
    sgn = math.copysign(1, t)
    hut(f'skHome{k}a', *contour(qc, TH + t), 1.4, (-0.45, -0.89))
    hut(f'skHome{k}b', *contour(qc, TH + t + sgn * 0.12), 1.2, (-0.45, -0.89), mat='skThatchOld')
    granary(f'skHome{k}Granary', *contour(qc + 0.2, TH + t + sgn * 0.21), 0.75)

# ------------------------------------------------------------------ boulders, trees and bushes
LEAVES = {'skLeaf': [], 'skLeaf2': []}
ROCKS = [(PL.p(x, y, ZT + r * 0.25), r * S, 0.72) for x, y, r in ((15.0, 15.5, 2.8), (18.5, 12.8, 2.0), (12.4, 18.8, 2.1), (16.8, 10.2, 1.0))]


def shade_tree(name, x, y, h, r, seed):
    """A spreading shade tree: its trunk, three boughs and a broad crown."""
    tr = random.Random(seed)
    z = height(x, y)
    lx, ly = tr.uniform(-0.4, 0.4), tr.uniform(-0.4, 0.4)
    fork = (x + lx, y + ly, z + h * 0.58)
    tube(name + 'Trunk', M['skTrunk'], [PL.p(x, y, z - 0.3), PL.p(x + lx * 0.4, y + ly * 0.4, z + h * 0.3), PL.p(*fork)], 0.11 * r * S)
    for j in range(3):
        a = 2 * math.pi * j / 3 + tr.uniform(-0.4, 0.4)
        tube(f'{name}Bough{j}', M['skTrunk'], [PL.p(*fork), PL.p(fork[0] + r * 0.55 * math.cos(a), fork[1] + r * 0.55 * math.sin(a), z + h * 0.74)], 0.05 * r * S)
    for j in range(10):
        a, e = tr.uniform(0, 2 * math.pi), tr.uniform(0.0, 1.0)
        LEAVES[('skLeaf', 'skLeaf2')[j % 2]].append((PL.p(fork[0] + r * 0.65 * e * math.cos(a), fork[1] + r * 0.65 * e * math.sin(a),
                                                          z + h * 0.74 + tr.uniform(-0.1, 0.2) * h * (1 - e)), r * tr.uniform(0.38, 0.55) * S, 0.72))


def inward(x, y, margin):
    """The point pulled in toward the middle, if need be, to stay `margin` metres inside the rim."""
    k = min(1.0, (PL.reach - margin) / PL.r(x, y))
    return x * k, y * k


shade_tree('skFig', -17.5, 16.0, 8.5, 3.8, 7)
for k, (a, qq, h, r) in enumerate(((12, 44.5, 6.0, 2.2), (62, 45.0, 6.0, 2.2), (128, 45.0, 6.5, 2.3), (-158, 44.5, 5.5, 2.1), (-62, 44.5, 5.0, 2.0),
                                   (150, 31.5, 5.5, 2.2), (40, 35.5, 5.5, 2.1))):
    shade_tree(f'skTree{k}', *inward(*contour(qq, math.radians(a)), r + 1.2), h, r, 30 + k)


def clear(t, qq):
    """Whether a spot on the terraces is clear of the paved way and the homesteads."""
    if abs(wrap(t - TH)) < 0.12:
        return False
    return all(abs(wrap(t - TH - ht)) > 0.32 or abs(qq - qc) > 3.0 for qc, ht in HOMES)


placed = 0
while placed < 40:
    k, t = rng.randrange(len(WALLS)), rng.uniform(-math.pi, math.pi)
    qq = WALLS[k] + rng.choice((0.65, -1.0))
    if not clear(t, qq) or PL.r(*contour(qq, t)) > PL.reach - 2.0:
        continue
    x, y = contour(qq, t)
    LEAVES[rng.choice(('skLeaf', 'skLeaf2'))].append((PL.p(x, y, height(x, y) + 0.3), rng.uniform(0.5, 0.85) * S, 0.8))
    placed += 1
placed = 0
while placed < 14:
    k, t = rng.randrange(len(WALLS)), rng.uniform(-math.pi, math.pi)
    qq = WALLS[k] + rng.uniform(1.4, 3.6)
    if not clear(t, qq) or PL.r(*contour(qq, t)) > PL.reach - 2.0:
        continue
    x, y = contour(qq, t)
    r = rng.uniform(0.5, 1.1)
    ROCKS.append((PL.p(x, y, height(x, y) + r * 0.25), r * S, 0.7))
    placed += 1
blob_cloud('skBoulders', M['skGranite'], ROCKS, subdivisions=3)
for mat, blobs in LEAVES.items():
    blob_cloud(mat + 'Crowns', M[mat], blobs, subdivisions=2)

# ------------------------------------------------------------------ people
spots = [way_at(A_GATE + 0.9, 0.5), way_at(FLIGHTS[0][1] + 1.0, 0.4), way_at(FLIGHTS[2][1] + 1.2, -0.5), way_at(FLIGHTS[3][1] + 2.5, 0.3),
         contour(28.5, TH + 0.25), contour(28.5, TH - 0.35), (-6.0, -17.0), (-2.0, -13.5), (5.0, -11.0), (8.0, -14.5), (2.0, 3.0), (5.0, 4.5),
         (3.0, -9.5), (17.5, -8.0), (-15.5, 7.0), (-13.5, -8.5), contour(31.5, 0.3), contour(35.5, -0.9), contour(39.5, 2.6), contour(44.0, -2.2),
         contour(39.3, TH + 1.2), contour(35.3, TH - 1.2)]
K.people([(x, y, height(x, y)) for x, y in spots], PL.people_scale(), seed=1123)
K.build({'step': M['skSlab'], 'granite': M['skGranite'], 'shade': M['skShade'], 'wood': M['skWood']})
render('sukur')

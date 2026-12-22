# Avdat (Oboda), Israel, in the high-quality look (hq.py, parts.py), laid out in metres (the hill drawn
# lower and the ruins nearer together): the Nabataean, Roman and Byzantine city on the Incense Route,
# on its hilltop above the Negev. The acropolis on the hill's flat top: to the west the sacred area in its
# ruined enclosure, the North Church and the South Church (St Theodore), their apses standing high, the
# walls broken off at uneven heights, the floors of flagstones, the raised bema before each apse, the
# columns of the naves raised again on their bases with their capitals and the round arches carried
# between some of them, the stumps of the others, the atria with their porticoes and cisterns; to the
# east the Byzantine fortress, its thick walls and square corner towers broken off, its gate with the
# arch over it, the casemate rooms along its walls, its cisterns, tumbled blocks in its yard. The Roman tower, restored, on its
# spur to the south-west: its dressed stone, string courses, windows, doorway and battlements, the
# Roman houses beside it. The monumental stair climbing the gentler south-west slope to the arched
# gate; tumbled blocks below the walls; the cliffs of layered limestone round the hilltop with the
# burial caves cut in them, the scree below. At the hill's foot the Byzantine bathhouse with its
# vaulted room and its well; the wadi below with the ancient farm's terraced fields behind their
# stone dams, furrowed and sown, an orchard in two of them, acacias; the dark stony desert with its shrubs, the visitors'
# path and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P avdat.py -- avdat-1024.png 1024 avdat.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(477578)
PL = Plan(0.0205, origin=(-4.0, -9.0))
S = PL.S

M['avStone'] = cavity(ashlar('avStone', '#e3d5b5', '#d3c4a2', '#d9caa8', 1.1, 0.5, S), 0.03, 0.45)
M['avRubble'] = cavity(masonry('avRubble', '#dbcaa6', '#b6a37f', scale=95.0, rough=0.9, vary='#cdbb96'), 0.03, 0.45)
M['avTrim'] = cavity(material('avTrim', '#ece1c7', 0.75, vary='#dfd2b5', vary_scale=14, bump=0.12, bump_scale=200), 0.02, 0.45)
M['avPave'] = ashlar('avPave', '#d6c7a6', '#b8a785', '#ccbc9a', 0.9, 0.7, S)
M['avHamada'] = material('avHamada', '#806b55', 0.92, vary='#6b5846', vary_scale=60, bump=0.4, bump_scale=420)
M['avSand'] = material('avSand', '#bba380', 0.9, vary='#ad9572', vary_scale=8, bump=0.2, bump_scale=300)
M['avTop'] = material('avTop', '#8c7356', 0.9, vary='#7a6349', vary_scale=24, bump=0.35, bump_scale=300)
M['avRock'] = layered('avRock', ['#c9ad86', '#9c8063', '#bb9d77', '#86694f', '#b09270'], scale=0.314 / (1.4 * S), distortion=1.2, rough=0.9, bump=0.5,
                      bump_scale=70, detail=2.0)
M['avScree'] = material('avScree', '#97806a', 0.92, vary='#836d57', vary_scale=30, bump=0.45, bump_scale=200)
M['avField'] = banded(material('avField', '#8d7250', 0.92, vary='#7b6243', vary_scale=40, bump=0.3, bump_scale=260), 'X', 0.314 / (1.6 * S), 0.35, 'SIN')
M['avCrop'] = banded(material('avCrop', '#7e8f44', 0.9, vary='#6b7c38', vary_scale=40, bump=0.35, bump_scale=200), 'X', 0.314 / (1.6 * S), 0.4, 'SIN')
M['avShade'] = material('avShade', '#3a2f26', 0.9)
M['avShrub'] = material('avShrub', '#7d8550', 0.9, vary='#6b7342', vary_scale=14, bump=0.4, bump_scale=90)
M['avAcacia'] = material('avAcacia', '#7b974a', 0.85, vary='#6c8840', vary_scale=14, bump=0.35, bump_scale=90)
M['avOlive'] = material('avOlive', '#7f8d5a', 0.85, vary='#6e7c4c', vary_scale=14, bump=0.35, bump_scale=90)

H = 16.0                                   # the hilltop's height
PCX, PCY, PA, PB = -4.0, 0.0, 58.0, 30.0   # the hilltop's middle and half-axes
SX = -24.0                                 # the stair up the south-west slope
FARM0, FW, NF = -44.0, 10.0, 7             # the farm's fields along the wadi
BX0, BY0, BX1, BY1, BZ = -61.0, -54.0, -49.0, -46.0, 0.7    # the bathhouse and the level ground under it


# ------------------------------------------------------------------ the ground: the hill and its cliffs, the stony desert, the wadi and its farm, the path
def spur(x, y):
    return math.exp(-((x + 46.0) ** 2 / 220.0 + (y + 31.0) ** 2 / 140.0))


def gentle(x, y):
    return math.exp(-((x - SX) ** 2 / 250.0 + (y + 42.0) ** 2 / 300.0))


def tval(x, y):
    """Under 1 on the hilltop, 1 at its edge, the Roman tower's spur pushed out to the south-west."""
    a = math.atan2(y - PCY, x - PCX)
    t = ((abs(x - PCX) / PA) ** 5 + (abs(y - PCY) / PB) ** 5) ** 0.2 + 0.018 * math.sin(5 * a + 0.7) + 0.01 * math.sin(13 * a) + 0.006 * math.sin(29 * a + 2.0)
    return t - 0.42 * spur(x, y)


def sval(x, y):
    """0 at the hilltop's edge, 1 at the foot of its slopes: cliffs all round, a gentler slope to the south-west."""
    return (tval(x, y) - 1.0) / (0.26 + 0.9 * gentle(x, y))


SY1 = next(-20.0 - 0.1 * k for k in range(400) if sval(SX, -20.0 - 0.1 * k) > 0.0)
SY0 = next(SY1 - 0.1 * k for k in range(400) if sval(SX, SY1 - 0.1 * k) >= 1.0)


def stair_z(y):
    return H * (y - SY0) / (SY1 - SY0)


CLIFF = [(0.0, 1.0), (0.04, 0.97), (0.17, 0.6), (0.22, 0.575), (0.3, 0.56), (0.4, 0.4), (0.46, 0.36)]


def cliff(s):
    """The cliffs' profile, height over the hilltop's: a lip, a sheer face, a ledge, a lower face, the scree."""
    if s >= 0.46:
        return 0.36 * (1.0 - (s - 0.46) / 0.54) ** 1.7
    for (s0, f0), (s1, f1) in zip(CLIFF, CLIFF[1:]):
        if s <= s1:
            return f0 + (f1 - f0) * (s - s0) / (s1 - s0)


def wadi(x):
    return -64.0 + 4.0 * math.sin(x / 16.0)


def field(x):
    return min(NF - 1, max(0, math.floor((x - FARM0) / FW)))


def field_level(k):
    return -0.7 - 0.012 * (FARM0 + FW * (k + 0.5))


PATH = [(-64.0, -88.0), (-52.0, -68.0), (-42.0, -60.0), (SX, SY0)]


def path_dist(x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - dx * t, y - ay - dy * t))
    return best


def gh(x, y):
    s = sval(x, y)
    if s <= 0.0:
        return H + 0.05 * math.sin(x * 0.3) * math.sin(y * 0.27)
    g = gentle(x, y)
    s1 = min(s, 1.0)
    plain = 0.4 * math.sin(x * 0.21 + y * 0.13) + 0.3 * math.sin(x * 0.07 - y * 0.19) - 0.012 * x
    h = H * ((1.0 - g) * cliff(s1) + g * (1.0 - s1) ** 1.15) + plain * sst(0.6, 1.0, s)
    w = (1.0 - sst(5.5, 8.0, abs(y - wadi(x)))) * sst(0.9, 1.0, s)        # the wadi's floor: the farm's level fields, or its bed
    if FARM0 <= x < FARM0 + NF * FW:
        floor = field_level(field(x))
    else:
        floor = -0.9 - 0.012 * x
    h = h * (1.0 - w) + floor * w
    pad = 1.0 - sst(0.0, 3.0, max(BX0 - x, x - BX1, BY0 - y, y - BY1, 0.0))
    h = h * (1.0 - pad) + BZ * pad
    if abs(x - SX) < 2.9 and SY0 - 1.0 < y < SY1 + 0.5:
        h = min(h, stair_z(y) - 0.25)                                   # the stair's cut
    return h


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    s = sval(X, Y)
    if s <= 0.0:
        return 1
    if path_dist(X, Y) < 1.3:
        return 4
    if abs(Y - wadi(X)) < 5.5 and s > 0.9:
        if FARM0 <= X < FARM0 + NF * FW:
            return 6 if field(X) % 3 == 1 else 5
        return 4
    if s < 1.0:
        return 2 if nz < 0.75 else 3
    return 0


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['avHamada'], M['avTop'], M['avRock'], M['avScree'], M['avSand'], M['avField'], M['avCrop']], pick)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
Z0 = H - 0.7                               # the ruins' feet, sunk into the hilltop


def klathe(role, x, y, z0, prof, segs=12):
    """A solid of revolution in a role's mesh, from (radius, height) pairs in metres, bottom to top."""
    bm = K.bm(role)
    rings = []
    for r, z in prof:
        if r < 1e-4:
            rings.append([bm.verts.new(PL.p(x, y, z0 + z))] * segs)
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z0 + z)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            face = []
            for v in (a[k], a[j], b[j], b[k]):
                if v not in face:
                    face.append(v)
            if len(face) > 2:
                bm.faces.new(face)
    if prof[0][0] >= 1e-4:
        bm.faces.new(list(reversed(rings[0])))
    if prof[-1][0] >= 1e-4:
        bm.faces.new(rings[-1])


def ruin(x0, y0, x1, y1, t, h, jag=0.7, role='rubble', gaps=(), base=H):
    """A wall broken off at uneven heights: stretches about 1.4 m long, each its own height, now and then
    one fallen nearly to its footing; `gaps` (fractions along it) leave doorways."""
    L = math.hypot(x1 - x0, y1 - y0)
    a = math.atan2(y1 - y0, x1 - x0)
    n = max(1, round(L / 1.4))
    for i in range(n):
        f0, f1 = i / n, (i + 1) / n
        if any(f0 < g < f1 or abs(f0 - g) < 0.5 / n for g in gaps):
            hh = 0.35
        elif rng.random() < 0.12:
            hh = rng.uniform(0.5, 1.2)
        else:
            hh = max(0.6, h + rng.uniform(-jag, jag))
        fm = (f0 + f1) / 2
        K.turned_box(role, x0 + (x1 - x0) * fm, y0 + (y1 - y0) * fm, L / n + 0.02, t, base - 0.7, base + hh, a)
        if rng.random() < 0.3:
            blocks(x0 + (x1 - x0) * fm, y0 + (y1 - y0) * fm, a, t, 2, base)


def blocks(x, y, a, t, n, base=H):
    """Tumbled blocks at the foot of a wall."""
    for _ in range(n):
        s_ = rng.choice((-1, 1))
        d = t / 2 + rng.uniform(0.4, 1.6)
        bx, by = x - math.sin(a) * d * s_ + math.cos(a) * rng.uniform(-0.6, 0.6), y + math.cos(a) * d * s_ + math.sin(a) * rng.uniform(-0.6, 0.6)
        w = rng.uniform(0.45, 0.85)
        K.turned_box('stone', bx, by, w, w * rng.uniform(0.6, 0.9), base - 0.3, base + rng.uniform(0.2, 0.5), rng.uniform(0, math.pi))


def rect_ruin(x0, y0, x1, y1, t, h, jag=0.7, role='rubble', gaps=None, base=H):
    gaps = gaps or {}
    for k, (a, b) in enumerate((((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))):
        ruin(*a, *b, t, h, jag, role, gaps.get(k, ()), base)


def column(x, y, h, r=0.32, capital=True):
    """A column raised again: its square base, its shaft in drums, and its capital and abacus."""
    K.box('trim', x - r * 1.45, y - r * 1.45, x + r * 1.45, y + r * 1.45, Z0, H + 0.35)
    klathe('trim', x, y, H + 0.3, [(r * 1.3, 0.0), (r * 1.3, 0.14), (r * 1.08, 0.26)])
    z = H + 0.5
    top = H + 0.5 + h
    while z < top - 0.05:
        dz = min(0.9, top - z)
        klathe('stone', x, y, z - 0.02, [(r * 0.96, 0.0), (r, 0.06), (r, dz - 0.04), (r * 0.96, dz + 0.02)])
        z += dz
    if capital:
        klathe('trim', x, y, top, [(r * 1.02, 0.0), (r * 1.35, 0.45), (r * 1.4, 0.5)], segs=4)
        K.box('trim', x - r * 1.55, y - r * 1.55, x + r * 1.55, y + r * 1.55, top + 0.5, top + 0.72)


def arch(ax, ay, bx, by, z, r=0.32):
    """A round arch springing from two capitals at height z."""
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    wi, wo = L - 0.8, L + 0.4
    K.relief('stone', (ax + bx) / 2, (ay + by) / 2, nx, ny, -r * 1.1, r * 1.1, [(u, z + v) for u, v in K.arch_band(wi, wi / 2, wo, wo / 2, 'round')])


def gate(x, y, nx, ny, r, spring, d):
    """A gateway: two piers and the wall over them with a round arch cut up from the springing, its
    voussoirs standing proud."""
    z0 = H + spring
    for s in (-1, 1):
        u0, u1 = sorted((s * r, s * (r + 1.8)))
        K.relief('stone', x, y, nx, ny, -d, d, [(u0, Z0), (u1, Z0), (u1, z0), (u0, z0)])
    semi = [(r * math.cos(math.pi * k / 12), z0 + r * math.sin(math.pi * k / 12)) for k in range(13)]
    K.relief('stone', x, y, nx, ny, -d, d, [(-r - 1.8, z0), (-r - 1.8, z0 + r + 1.2), (r + 1.8, z0 + r + 1.2), (r + 1.8, z0)] + semi)
    K.relief('trim', x, y, nx, ny, -d - 0.05, d + 0.12, [(u, z0 + v) for u, v in K.arch_band(2 * r - 0.06, r - 0.03, 2 * r + 0.8, r + 0.4, 'round')])


def church(x0, x1, y0, y1, atrium):
    """A Byzantine basilica in ruins: its walls broken off, the apse standing high with the bema before
    it, the nave's columns raised again with arches between some, the stumps of the rest, the floor of
    flagstones; the atrium to the west with its porticoes and cistern."""
    cy, w = (y0 + y1) / 2, y1 - y0
    K.box('pave', atrium, y0, x1, y1, H - 0.4, H + 0.12)
    ruin(x0, y0, x1, y0, 0.9, 3.2)
    ruin(x1, y1, x0, y1, 0.9, 3.4)
    ruin(x0, y1, x0, y0, 0.9, 2.8, gaps=(0.5,))
    ar = w * 0.3
    ruin(x1, y0, x1, cy - ar, 0.9, 4.2)
    ruin(x1, cy + ar, x1, y1, 0.9, 4.4)
    n = 10
    for k in range(n):                                                          # the apse, standing high
        a0, a1 = -math.pi / 2 + math.pi * k / n, -math.pi / 2 + math.pi * (k + 1) / n
        am = (a0 + a1) / 2
        K.turned_box('stone', x1 + ar * math.cos(am), cy + ar * math.sin(am), 0.9, ar * math.pi / n + 0.1, Z0, H + 5.4 + 0.8 * math.cos(am) + rng.uniform(-0.4, 0.3), am)
    K.box('trim', x1 - 4.0, cy - ar + 0.5, x1 + 0.2, cy + ar - 0.5, H - 0.3, H + 0.45)         # the bema
    for k in range(4):
        K.box('trim', x1 - 4.1, cy - ar + 0.6 + (2 * ar - 1.2) * k / 3 - 0.12, x1 - 3.85, cy - ar + 0.6 + (2 * ar - 1.2) * k / 3 + 0.12, H + 0.4, H + 1.3)
    K.box('trim', x1 - 4.1, cy - ar + 0.5, x1 - 3.85, cy + ar - 0.5, H + 1.3, H + 1.45)
    xs = [x0 + 2.4 + (x1 - x0 - 6.0) * k / 4 for k in range(5)]
    for s, yy in ((-1, cy - w * 0.2), (1, cy + w * 0.2)):
        tall = [0, 1, 2] if s < 0 else [1, 2, 4]
        for k, x in enumerate(xs):
            if k in tall:
                column(x, yy, 4.0)
            else:
                column(x, yy, rng.uniform(0.6, 1.8), capital=False)
        for k in range(4):
            if k in tall and k + 1 in tall:
                arch(xs[k], yy, xs[k + 1], yy, H + 0.5 + 4.0 + 0.72)
    ruin(atrium, y0, x0, y0, 0.8, 2.2)                                          # the atrium
    ruin(x0, y1, atrium, y1, 0.8, 2.4)
    ruin(atrium, y1, atrium, y0, 0.8, 2.0, gaps=(0.5,))
    for k in range(4):
        x = atrium + 2.0 + (x0 - atrium - 4.0) * k / 3
        for yy in (y0 + 2.4, y1 - 2.4):
            column(x, yy, 3.4 if (k + (yy > cy)) % 2 else rng.uniform(0.5, 1.4), capital=(k + (yy > cy)) % 2 == 1)
    mx = (atrium + x0) / 2
    K.box('trim', mx - 1.4, cy - 1.4, mx + 1.4, cy + 1.4, H - 0.3, H + 0.55)    # the cistern's mouth
    K.box('shade', mx - 0.7, cy - 0.7, mx + 0.7, cy + 0.7, H + 0.2, H + 0.58)


# ------------------------------------------------------------------ the sacred area and its two churches
rect_ruin(-50.0, -21.0, -6.0, 21.0, 1.2, 2.6, gaps={0: tuple((SX + d + 50.0) / 44.0 for d in (-1.3, 0.0, 1.3)), 1: (0.5,)})
church(-30.0, -13.0, 4.0, 18.0, -45.0)
church(-28.0, -13.0, -17.0, -4.0, -41.0)
K.box('pave', -45.0, -3.0, -8.0, 3.0, H - 0.4, H + 0.1)                         # the paved court between them
for x in (-38.0, -32.0, -26.0, -20.0):
    column(x, 0.0, rng.uniform(0.5, 1.4), capital=False)

# ------------------------------------------------------------------ the fortress
FX0, FX1, FY0, FY1 = -4.0, 44.0, -18.0, 18.0
GX = 20.0
rect_ruin(FX0, FY0, FX1, FY1, 2.0, 4.2, jag=0.8, role='stone', gaps={0: tuple((GX + d - FX0) / (FX1 - FX0) for d in (-1.4, 0.0, 1.4)), 3: (0.5,)})
for cx, cy in ((FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1)):                 # its corner towers
    K.box('stone', cx - 3.4, cy - 3.4, cx + 3.4, cy + 3.4, Z0, H + 5.8 + rng.uniform(-0.6, 0.6))
    K.box('stone', cx - 3.35, cy - 3.35, cx + 0.2, cy + 0.2, H + 5.0, H + 6.6 + rng.uniform(0.0, 0.6))
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
        K.opening('shade', cx + nx * 3.4, cy + ny * 3.4, H + 2.6, 0.35, 1.4, nx, ny, 'rect', 0.3)
gate(GX, FY0, 0.0, -1.0, 1.5, 3.4, 1.6)                                          # its gate in the south wall
for k in range(9):                                                                # the casemate rooms along its walls
    x = FX0 + 4.0 + (FX1 - FX0 - 8.0) * k / 8
    ruin(x, FY1 - 1.0, x, FY1 - 6.0, 0.8, 1.8)
    if abs(x - GX) > 4.0:
        ruin(x, FY0 + 1.0, x, FY0 + 6.0, 0.8, 1.6)
ruin(FX0 + 4.0, FY1 - 6.0, FX1 - 4.0, FY1 - 6.0, 0.8, 1.6, gaps=(0.3, 0.7))
for k in range(5):
    y = FY0 + 4.0 + (FY1 - FY0 - 8.0) * k / 4
    ruin(FX1 - 1.0, y, FX1 - 6.0, y, 0.8, 1.7)
for y in (-13.0, -6.0, 6.0, 13.0):                                               # and along the west wall, the gate's lane left open
    ruin(FX0 + 1.0, y, FX0 + 6.0, y, 0.8, 1.5)
ruin(FX0 + 6.0, -16.5, FX0 + 6.0, -3.0, 0.8, 1.3, gaps=(0.5,))
ruin(FX0 + 6.0, 3.0, FX0 + 6.0, 16.5, 0.8, 1.3, gaps=(0.5,))
for x, y in ((14.0, -6.0), (27.0, 7.0), (36.0, -9.0)):                          # tumbled blocks in the yard
    blocks(x, y, rng.uniform(0, math.pi), 0.8, 5)
for x, y in ((12.0, 2.0), (30.0, -4.0)):
    K.box('trim', x - 1.5, y - 1.5, x + 1.5, y + 1.5, H - 0.3, H + 0.5)
    K.box('shade', x - 0.8, y - 0.8, x + 0.8, y + 0.8, H + 0.15, H + 0.53)
K.box('pave', -6.0, -3.0, FX0 + 1.0, 3.0, H - 0.4, H + 0.04)

# ------------------------------------------------------------------ the Roman tower on its spur, the Roman houses beside it
TX, TY, TH = -48.0, -30.0, 11.5
TWR = [(TX - 4.0, TY - 4.0), (TX + 4.0, TY - 4.0), (TX + 4.0, TY + 4.0), (TX - 4.0, TY + 4.0)]
K.solid('stone', TWR, H - 2.0, H + TH)
K.band('trim', TWR, H - 0.4, H + 0.8, 0.3)
for z in (H + 3.9, H + 7.7):
    K.string_course('trim', TWR, z, out=0.2, h=0.3)
K.cornice('trim', TWR, H + TH, out=0.35, h=0.5)
K.merlons(offset_outline(TWR, -0.35), H + TH, closed=True, w=0.8, h=1.0, step=1.5, depth=0.6, role='stone')
for nx, ny, cx, cy in ((0.0, -1.0, TX, TY - 4.0), (-1.0, 0.0, TX - 4.0, TY), (1.0, 0.0, TX + 4.0, TY), (0.0, 1.0, TX, TY + 4.0)):
    for z in (H + 5.2, H + 9.0):
        K.window(cx, cy, z, 0.55, 1.1, nx, ny, shape='rect', frame='trim', glass='shade', sill=True, bars=False, depth=0.4)
K.opening('door', TX, TY - 4.0, H - 0.1, 1.2, 2.2, 0.0, -1.0, 'rect', 0.3)
K.relief('trim', TX, TY - 4.0, 0.0, -1.0, -0.1, 0.35, [(-1.1, H + 2.1), (1.1, H + 2.1), (1.1, H + 2.6), (-1.1, H + 2.6)])
for u in (-0.85, 0.85):
    K.relief('trim', TX + u, TY - 4.0, 0.0, -1.0, -0.1, 0.3, [(-0.2, H - 0.1), (0.2, H - 0.1), (0.2, H + 2.1), (-0.2, H + 2.1)])
ruin(-41.0, -23.0, -41.0, -29.0, 0.8, 1.7, jag=0.6)
ruin(-41.0, -29.0, -29.0, -29.0, 0.8, 1.5, jag=0.6, gaps=(0.25,))
ruin(-35.0, -23.0, -35.0, -29.0, 0.8, 1.3, jag=0.6)
ruin(-29.0, -23.0, -29.0, -29.0, 0.8, 1.6, jag=0.6, gaps=(0.5,))

# ------------------------------------------------------------------ the stair up the slope and the gate
NST = 40
for k in range(NST):
    y = SY0 + (SY1 - SY0) * k / NST
    K.box('trim' if k % 4 == 0 else 'stone', SX - 2.4, y, SX + 2.4, SY1 + 0.6, stair_z(y) - 2.0, H * (k + 1) / NST - 0.15)
for s in (-1, 1):
    for k in range(8):
        y0, y1 = SY0 + (SY1 - SY0) * k / 8, SY0 + (SY1 - SY0) * (k + 1) / 8
        K.box('rubble', SX + s * 2.4 - 0.45, y0, SX + s * 2.4 + 0.45, y1 + 0.1, stair_z(y0) - 2.0, stair_z(y1) + 0.4)
K.box('pave', SX - 3.0, SY1, SX + 3.0, -21.6, H - 0.4, H + 0.11)
gate(SX, -21.0, 0.0, -1.0, 1.3, 2.9, 0.9)                                        # the arched gate at its head


# ------------------------------------------------------------------ burial caves in the cliffs
def cave(x, y, dx, dy):
    """A tomb's dark doorway in the cliff, found along (dx, dy) from (x, y) where the face is sheer."""
    while sval(x, y) < 0.1:
        x, y = x + dx * 0.1, y + dy * 0.1
    t0 = tval(x, y)
    gx, gy = (tval(x + 0.3, y) - t0) / 0.3, (tval(x, y + 0.3) - t0) / 0.3
    L = math.hypot(gx, gy)
    nx, ny = gx / L, gy / L
    K.opening('shade', x - nx * 0.7, y - ny * 0.7, gh(x, y) - 1.1, 1.5, 1.8, nx, ny, 'round', 1.6)


for x in (-4.0, 4.0, 14.0, 26.0, 36.0):
    cave(x, 0.0, 0.0, -1.0)
for y in (-6.0, 6.0):
    cave(-30.0, y, -1.0, 0.0)

# ------------------------------------------------------------------ the Byzantine bathhouse at the hill's foot, its well
bz = BZ
rect_ruin(BX0, BY0, BX1, BY1, 0.8, 3.0, jag=0.3, role='stone', gaps={0: (0.75,)}, base=bz)
ruin(-57.0, BY0, -57.0, BY1, 0.7, 2.6, jag=0.3, role='stone', gaps=(0.5,), base=bz)
ruin(-53.0, BY0, -53.0, BY1, 0.7, 2.6, jag=0.3, role='stone', gaps=(0.5,), base=bz)
vault = [(-3.6 + 3.6 * (1.0 - math.cos(math.pi * k / 12)), bz + 3.0 + 1.9 * math.sin(math.pi * k / 12)) for k in range(13)]
K.relief('stone', -59.0, (BY0 + BY1) / 2, 1.0, 0.0, -1.75, 1.75, vault + [(3.8, bz + 2.6), (-3.8, bz + 2.6)])
K.box('pave', BX0 + 0.3, BY0 + 0.3, BX1 - 0.3, BY1 - 0.3, bz - 0.4, bz + 0.12)
WX, WY = -45.0, -56.0
wz = gh(WX, WY)
klathe('stone', WX, WY, wz - 0.4, [(1.3, 0.0), (1.3, 1.25), (0.9, 1.25), (0.9, 0.5), (0.0, 0.5)], segs=16)
klathe('shade', WX, WY, wz + 0.45, [(0.92, 0.0), (0.92, 0.07)], segs=16)

# ------------------------------------------------------------------ the farm: its dams across the wadi, its orchard
for k in range(1, NF):
    x = FARM0 + FW * k
    y = wadi(x)
    K.box('rubble', x - 0.35, y - 5.5, x + 0.35, y + 5.5, field_level(k) - 0.4, field_level(k - 1) + 0.5)
for k in (1, 4):
    for i in range(4):
        for j in (-1, 1):
            x = FARM0 + FW * k + 1.6 + 2.2 * i
            y = wadi(x) + j * 2.4 + rng.uniform(-0.3, 0.3)
            z = field_level(k)
            K.box('trunk', x - 0.12, y - 0.12, x + 0.12, y + 0.12, z - 0.2, z + 1.2)
            K.blob('olive', x, y, z + 1.6, rng.uniform(0.8, 1.0), 0.75)

# ------------------------------------------------------------------ the desert: shrubs, acacias, people
for _ in range(340):
    x, y = rng.uniform(-82.0, 78.0), rng.uniform(-90.0, 70.0)
    if PL.r(x, y) > PL.reach - 2.5 or sval(x, y) < 0.95 or path_dist(x, y) < 2.2 or abs(y - wadi(x)) < 7.0:
        continue
    K.blob('shrub', x, y, gh(x, y) + 0.2, rng.uniform(0.55, 1.0), 0.6)


def acacia(name, x, y, r):
    g = gh(x, y)
    cylinder(name + 'Trunk', M['trunk'], 0.3 * S, 3.2 * S, PL.p(x, y, g - 0.2), segs=8, r2=0.2 * S)
    blob_cloud(name, M['avAcacia'], [(PL.p(x + dx, y + dy, g + 3.4), r * k * S, 0.32) for dx, dy, k in ((0.0, 0.0, 1.0), (r * 0.5, r * 0.2, 0.7), (-r * 0.45, -r * 0.3, 0.7))])


for k, x in enumerate((30.0, 40.0, 52.0)):
    y = wadi(x) + rng.uniform(-1.5, 1.5)
    if PL.r(x, y) < PL.reach - 6.0:
        acacia(f'acacia{k}', x, y, rng.uniform(3.0, 4.0))
SPOTS = [(rng.uniform(-44.0, -10.0), rng.uniform(-2.5, 2.5), H + 0.1) for _ in range(5)] + [(rng.uniform(4.0, 40.0), rng.uniform(-10.0, 10.0), H) for _ in range(4)] + \
        [(SX + rng.uniform(-1.5, 1.5), SY0 + (SY1 - SY0) * (k + 0.5) / NST, H * (k + 1) / NST - 0.15) for k in (12, 27)] + \
        [(x, y, gh(x, y)) for x, y in ((-34.0, -57.0), (-47.0, -64.0), (-51.0, -56.5))] + [(-38.0, -25.0, H)]
K.people(SPOTS, PL.people_scale(), seed=477)
K.build({'stone': M['avStone'], 'rubble': M['avRubble'], 'trim': M['avTrim'], 'pave': M['avPave'], 'shade': M['avShade'], 'door': M['door'], 'shrub': M['avShrub'],
         'olive': M['avOlive'], 'trunk': M['trunk']})

render('avdat')

# Tyre, Lebanon, in the high-quality look (hq.py, parts.py), laid out in metres: the Roman remains at
# Al-Bass. The monumental arch of golden limestone ashlar astride the Roman road, its tall round central
# arch and the lower side arches in their rings of voussoirs and keystones, the pilasters with their
# capitals, the imposts, the broken cornice and the ruined top of its attic; the road's great paving
# slabs running under it between its kerbs, lined both sides by the colonnades' cipollino shafts on
# their bases, some still crowned with their capitals, some broken short, some fallen; the necropolis's
# carved sarcophagi with their gabled lids and corner acroteria, one lid slid aside; the hippodrome's
# stands, their stone tiers rising from the podium with its vaulted entrances and broken off at both
# ends, the sand of the track before them; palms, dry grass, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P tyre.py -- tyre-1024.png 1024 tyre.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1990)
PL = Plan(0.064, origin=(0.0, -1.0))
S = PL.S

M['tyStone'] = cavity(ashlar('tyStone', '#d6c29c', '#ad9a76', '#cbb690', 2.1, 0.9, S), 0.03, 0.5)
M['tyDressed'] = cavity(ashlar('tyDressed', '#e2d2b0', '#b9a785', '#d9c8a4', 1.4, 0.6, S), 0.02, 0.55)
M['tyCipollino'] = cavity(banded(material('tyCipollino', '#8d9a88', 0.45, vary='#a7b29d', vary_scale=6), 'Z', 0.314 / (0.25 * S), strength=0.3), 0.02, 0.5)
M['tyGranite'] = cavity(material('tyGranite', '#8a7f7a', 0.5, vary='#9a8d86', vary_scale=60, bump=0.2, bump_scale=400), 0.02, 0.5)
M['tyLime'] = cavity(material('tyLime', '#e6dcc6', 0.8, vary='#d5c9ae', vary_scale=18, bump=0.25, bump_scale=200), 0.03, 0.45)
M['tySeat'] = cavity(ashlar('tySeat', '#cdbb98', '#9e8d6d', '#c2b08b', 1.6, 0.5, S), 0.03, 0.45)
M['tyShade'] = material('tyShade', '#3a3026', 0.9)
M['tyRoad'] = ashlar('tyRoad', '#d9cdb3', '#a59779', '#cfc2a6', 1.8, 1.1, S)
M['tyWalk'] = ashlar('tyWalk', '#c9b998', '#a29274', '#bfae8c', 0.9, 0.9, S)
M['tySand'] = material('tySand', '#d9c39c', 0.95, vary='#cdb58b', vary_scale=14, bump=0.3, bump_scale=200)
M['tyGrass'] = material('tyGrass', '#a7a464', 0.95, vary='#8e9550', vary_scale=10, bump=0.4, bump_scale=200)

RW = 4.0                                     # the road's half-width
CX = 6.0                                     # the colonnades' line, either side
AY0, AY1 = 2.0, 7.0                          # the arch's front and back faces
CW, CS = 4.4, 9.8                            # the central arch's half-span and springing
SW, SS, SX = 1.3, 5.0, 8.4                   # the side arches' half-span, springing and middle
STX = 12.6                                   # the hippodrome's podium wall


# ------------------------------------------------------------------ the ground: the road's slabs, the colonnades' walks, the track, dry grass
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X = plan_of(x, y)[0]
    if abs(X) < RW:
        return 0
    if abs(X) < CX + 1.6:
        return 1
    if 9.2 < X < STX + 0.5:
        return 2
    return 3


land = ground_tile(lambda x, y: 0.0, [M['tyRoad'], M['tyWalk'], M['tySand'], M['tyGrass']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
for s in (-1, 1):                                                           # the kerbs along the road
    lim = math.sqrt(PL.reach ** 2 - (RW + 0.4) ** 2) - 0.6
    K.box('dressed', s * RW - 0.3, PL.oy - lim, s * RW + 0.3, PL.oy + lim, -0.2, 0.25)


# ------------------------------------------------------------------ the monumental arch
def top(x):
    """The ruined top of the arch: the attic whole in the middle, broken down towards both ends."""
    return 19.2 + 0.35 * math.sin(0.9 * x) + 0.25 * math.sin(1.7 * x + 1.0) - 3.2 * sst(6.5, 11.5, x) - 5.0 * sst(6.0, 11.5, -x)


def soffit(x, cx, half, spring):
    d = min(abs(x - cx), half)
    return spring + math.sqrt(half * half - d * d)


def cuts(x0, x1, step):
    n = max(1, round((x1 - x0) / step))
    return [x0 + (x1 - x0) * k / n for k in range(n + 1)]


SPANS = [(-11.5, -SX - SW, None), (-SX - SW, -SX + SW, (-SX, SW, SS)), (-SX + SW, -CW, None), (-CW, CW, (0.0, CW, CS)),
         (CW, SX - SW, None), (SX - SW, SX + SW, (SX, SW, SS)), (SX + SW, 11.5, None)]
for x0, x1, arch in SPANS:
    if arch:
        cx, half, spring = arch
        xs = [cx - half * math.cos(math.pi * k / 24) for k in range(25)]
    else:
        xs = cuts(x0, x1, 0.4)
    for xa, xb in zip(xs, xs[1:]):
        za = soffit(xa, *arch) if arch else -0.3
        zb = soffit(xb, *arch) if arch else -0.3
        K.prism_y('stone', AY0, AY1, [(xa, za), (xb, zb), (xb, top(xb)), (xa, top(xa))])


def voussoirs(cx, half, spring, n, depth, key):
    """The ring of voussoirs round an arch on both faces, each block apart, the keystone standing proud."""
    for y, ny in ((AY0, -1.0), (AY1, 1.0)):
        for k in range(n):
            a0, a1 = math.pi * k / n + 0.012, math.pi * (k + 1) / n - 0.012
            ring = [(cx - r * math.cos(a), spring + r * math.sin(a)) for r, a in ((half, a0), (half + depth, a0), (half + depth, a1), (half, a1))]
            mid = k == n // 2
            K.relief('dressed', 0.0, y, 0.0, ny, -0.1, key if mid else 0.3, [(-ny * u, z) for u, z in ring])
        for s in (-1, 1):
            K.relief('dressed', 0.0, y, 0.0, ny, -0.1, 0.45, [(-ny * u, z) for u, z in ((cx + s * (half - 0.3), spring - 0.55), (cx + s * (half + depth + 0.4), spring - 0.55),
                                                                                        (cx + s * (half + depth + 0.4), spring), (cx + s * (half - 0.3), spring))])


voussoirs(0.0, CW, CS, 15, 1.0, 0.55)
for sx in (-SX, SX):
    voussoirs(sx, SW, SS, 7, 0.55, 0.42)
for x in (-CW, CW):                                                         # the imposts inside the central arch
    s = 1.0 if x > 0 else -1.0
    K.box('dressed', x - s * 0.25, AY0 - 0.1, x, AY1 + 0.1, CS - 0.55, CS)
for y, ny in ((AY0, -1.0), (AY1, 1.0)):                                     # the pilasters, their capitals and bases
    for x in (-10.95, -6.2, 6.2, 10.95):
        h = min(15.5, top(x) - 0.5)
        K.relief('dressed', x, y, 0.0, ny, -0.1, 0.4, [(-0.6, 0.0), (0.6, 0.0), (0.6, h - 0.06), (-0.6, h - 0.06)])
        K.relief('dressed', x, y, 0.0, ny, -0.1, 0.6, [(-0.8, -0.2), (0.8, -0.2), (0.8, 0.8), (-0.8, 0.8)])
        if h > 15.0:
            K.relief('dressed', x, y, 0.0, ny, -0.1, 0.65, [(-0.6, h - 1.1), (0.6, h - 1.1), (0.85, h - 0.2), (0.85, h), (-0.85, h), (-0.6, h - 0.2)])
    K.relief('dressed', 0.0, y, 0.0, ny, -0.1, 0.3, [(-ny * u, z) for u, z in ((-7.6, 15.5), (8.4, 15.5), (8.4, 16.2), (-7.6, 16.2))])
    K.relief('dressed', 0.0, y, 0.0, ny, -0.1, 0.55, [(-ny * u, z) for u, z in ((-7.6, 16.2), (8.0, 16.2), (8.6, 16.7), (8.3, 17.2), (-7.9, 17.2), (-7.9, 16.7))])
    for x0, x1, arch in SPANS:                                              # the base course along the piers
        if not arch:
            K.relief('dressed', 0.0, y, 0.0, ny, -0.1, 0.35, [(-ny * u, z) for u, z in ((x0 - 0.05, -0.3), (x1 + 0.05, -0.3), (x1 + 0.05, 1.0), (x0 - 0.05, 1.0))])
K.box('stone', -9.6, AY0 - 3.6, -8.2, AY0 - 2.8, -0.1, 0.8)                  # blocks fallen at its foot
K.box('stone', -11.0, AY0 - 2.4, -9.8, AY0 - 1.5, -0.1, 0.6)
K.box('stone', -9.0, AY0 - 3.4, -8.0, AY0 - 2.4, 0.78, 1.3)
K.box('dressed', 8.2, AY1 + 2.2, 9.8, AY1 + 3.0, -0.1, 0.7)


# ------------------------------------------------------------------ the colonnades along the road
def shaft(name, x, y, h, capital):
    p = PL.p(x, y, 0.0)
    K.box('lime', x - 0.75, y - 0.75, x + 0.75, y + 0.75, -0.1, 0.45)
    lathe(name + 'Base', M['tyLime'], [(0.62 * S, 0.0), (0.62 * S, 0.18 * S), (0.5 * S, 0.32 * S), (0.5 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(x, y, 0.44), segs=20)
    lathe(name, M['tyCipollino'], [(0.45 * S, 0.0), (0.42 * S, h * 0.6 * S), (0.38 * S, h * S), (0.0, h * S)], PL.p(x, y, 0.82), segs=20)
    if capital:
        lathe(name + 'Cap', M['tyLime'], [(0.42 * S, 0.0), (0.5 * S, 0.3 * S), (0.75 * S, 0.9 * S), (0.0, 0.9 * S)], (p.x, p.y, PL.p(0, 0, 0.82 + h).z), segs=16)
        K.box('lime', x - 0.85, y - 0.85, x + 0.85, y + 0.85, 0.82 + h + 0.88, 0.82 + h + 1.2)
        for a in range(4):
            c, s_ = math.cos(math.pi / 2 * a), math.sin(math.pi / 2 * a)
            K.blob('lime', x + 0.62 * c, y + 0.62 * s_, 0.82 + h + 0.7, 0.2)


k = 0
for side in (-1, 1):
    for y in [-25.5 + 4.6 * i for i in range(12)]:
        if AY0 - 1.5 < y < AY1 + 1.5 or PL.r(side * CX, y) > PL.reach - 1.8:
            continue
        roll = rng.random()
        if roll < 0.15:
            k += 1
            continue
        h = rng.uniform(6.0, 6.8) if roll < 0.7 else rng.uniform(1.6, 4.0)
        shaft(f'col{k}', side * CX, y, h, roll < 0.55)
        k += 1
for k, (x, y, a, h) in enumerate(((-9.0, -12.5, 0.35, 5.5), (9.3, 16.0, -0.2, 4.0), (-7.4, -17.5, 1.2, 3.5))):   # fallen shafts
    cylinder(f'fallen{k}', M['tyCipollino'], 0.42 * S, h * S, (0, 0, 0), segs=20,
             matrix=Matrix.Translation(PL.p(x, y, 0.4)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -h * S / 2)))


# ------------------------------------------------------------------ the necropolis's sarcophagi
def sarcophagus(x, y, along_y, slid=0.0):
    w, l = 1.25, 2.6
    hx, hy = (w / 2, l / 2) if along_y else (l / 2, w / 2)
    K.box('stone', x - hx - 0.25, y - hy - 0.25, x + hx + 0.25, y + hy + 0.25, -0.1, 0.5)
    K.box('lime', x - hx, y - hy, x + hx, y + hy, 0.48, 1.55)
    K.band('lime', [(x - hx, y - hy), (x + hx, y - hy), (x + hx, y + hy), (x - hx, y + hy)], 0.48, 0.68, 0.08)
    K.band('lime', [(x - hx, y - hy), (x + hx, y - hy), (x + hx, y + hy), (x - hx, y + hy)], 1.4, 1.55, 0.06)
    for k in range(3):                                                       # the carved panels on its long sides
        t = (k - 1) * 0.62
        if along_y:
            for s in (-1, 1):
                K.opening('dressed', x + s * hx, y + t * l / 2, 0.8, l * 0.24, 0.55, s, 0.0, 'round', 0.12)
        else:
            for s in (-1, 1):
                K.opening('dressed', x + t * l / 2, y + s * hy, 0.8, l * 0.24, 0.55, 0.0, s, 'round', 0.12)
    ox, oy = (slid * 0.8, slid) if along_y else (slid, slid * 0.8)
    lx, ly, z = x + ox, y + oy, 1.55
    if along_y:
        K.prism_y('lime', ly - hy - 0.08, ly + hy + 0.08, [(lx - hx - 0.08, z), (lx + hx + 0.08, z), (lx + hx + 0.08, z + 0.25), (lx, z + 0.75), (lx - hx - 0.08, z + 0.25)])
    else:
        K.prism_x('lime', lx - hx - 0.08, lx + hx + 0.08, [(ly - hy - 0.08, z), (ly + hy + 0.08, z), (ly + hy + 0.08, z + 0.25), (ly, z + 0.75), (ly - hy - 0.08, z + 0.25)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('lime', lx + sx * hx - 0.22, ly + sy * hy - 0.22, lx + sx * hx + 0.22, ly + sy * hy + 0.22, z + 0.2, z + 0.7)


for x, y, along, slid in ((-9.8, -5.5, True, 0.0), (-13.0, -8.5, True, 0.0), (-10.0, -14.5, False, 0.0), (-16.0, -2.0, True, 0.6), (-14.5, 10.5, True, 0.0),
                          (-10.5, 12.5, False, 0.0), (-18.5, 4.0, True, 0.0), (-16.5, -11.0, False, 0.0), (10.0, -14.0, True, 0.0), (-9.6, 18.0, False, 0.0)):
    sarcophagus(x, y, along, slid)

# ------------------------------------------------------------------ the hippodrome's stands: the podium, its vaulted entrances, the tiers
TD, TR, NT = 0.85, 0.5, 14                                                  # a tier's depth and rise, and how many
TIERS = []
K.box('seat', STX, -13.0, STX + 1.0, 15.5, -0.3, 2.8)
for y in (-9.5, -3.5, 2.5, 8.5, 13.5):
    K.portal(STX, y, 0.0, 1.6, 2.3, -1.0, 0.0, orders=1, shape='round', frame='dressed', inner='seat', door='shade')
K.box('dressed', STX - 0.25, -13.0, STX + 1.0, 15.5, 2.8, 3.1)
for t in range(NT):
    x0 = STX + 1.0 + TD * t
    x1 = x0 + TD
    if x1 > PL.reach - 1.5:
        break
    lim = math.sqrt((PL.reach - 0.8) ** 2 - x1 ** 2)
    y0 = max(PL.oy - lim, -14.0 + 0.55 * t + 1.2 * math.sin(1.7 * t))
    y1 = min(PL.oy + lim, 17.0 - 0.45 * t - 1.0 * math.sin(2.3 * t + 1.0))
    if y1 - y0 > 1.0:
        TIERS.append((x0, y0, y1))
        K.box('seat', x0, y0, x1, y1, -0.3, 3.1 + TR * (t + 1))
        K.box('dressed', x0 - 0.12, y0, x0 + 0.2, y1, 3.0 + TR * (t + 1), 3.18 + TR * (t + 1))
for y in (-3.0, 9.0):                                                       # the stairs up the stands, as far as their tiers stand
    for t, (x0, y0, y1) in enumerate(TIERS):
        if y0 + 0.8 < y < y1 - 0.8:
            K.box('dressed', x0 - 0.05, y - 0.6, x0 + TD * 0.5, y + 0.6, 3.0 + TR * t, 3.1 + TR * t + TR * 0.5)

# ------------------------------------------------------------------ palms, people
for k, (x, y, h) in enumerate(((-17.0, 7.5, 9.0), (-12.0, 13.0, 10.0), (-8.5, 16.0, 8.5))):
    K.palm(x, y, h, 0.0, name=f'palm{k}')
K.people([(1.5, -14.0), (-2.0, -16.0), (2.5, -6.0), (-1.0, -3.0), (0.5, 12.0), (-2.0, 17.0), (2.5, -19.5), (-8.0, -1.5), (10.5, -3.0), (-12.5, -12.0),
          (STX + 1.0 + TD * 4.5, 0.5, 3.1 + TR * 5), (STX + 1.0 + TD * 7.5, 6.0, 3.1 + TR * 8)], PL.people_scale(), seed=1990)
K.build({'stone': M['tyStone'], 'dressed': M['tyDressed'], 'lime': M['tyLime'], 'seat': M['tySeat'], 'shade': M['tyShade'], 'palm': M['leaf']})

R = Matrix.Rotation(math.radians(8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('tyre')

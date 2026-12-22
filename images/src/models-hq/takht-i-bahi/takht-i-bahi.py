# Takht-i-Bahi, Pakistan, in the high-quality look (hq.py, parts.py), laid out in metres: the ruins of the
# Buddhist monastery on its hilltop, all in grey-brown Gandhara diaper masonry. At the front the Court
# of Many Stupas, rows of votive stupas on their square bases, each with its moulded plinth, pilasters
# and cornice, some still carrying the drum and a stump of the dome, one with its plaster; to the back
# left on its high terrace the Main Stupa Court, the great stupa's square base with its stair, its
# pilasters and cornice and the ruined drum on it, ringed on three sides by the tall chapels with their
# deep arched niches; to the right on its own terrace the monastery's quadrangle, the monks' cells round
# the courtyard, their walls broken off at every height, their doorways and trapezoid windows, the
# water tank in the middle; the stairs and retaining walls between the terraces; the hilltop's dry
# grass and rocks falling away at the edge, a few acacias, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P takht-i-bahi.py -- takht-i-bahi-1024.png 1024 takht-i-bahi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(46)
PL = Plan(0.058, origin=(0.0, 0.0))
S = PL.S

M['tkStone'] = cavity(rubble('tkStone', '#9d927f', '#71685a', 0.55, 0.28, S, vary='#8a7f6c'), 0.03, 0.45)
M['tkDressed'] = cavity(ashlar('tkDressed', '#bcb19b', '#8d8371', '#b2a791', 0.9, 0.4, S), 0.03, 0.5)
M['tkPlaster'] = cavity(material('tkPlaster', '#d2c8b3', 0.8, vary='#c4b9a2', vary_scale=14, bump=0.2, bump_scale=200), 0.02, 0.5)
M['tkFloor'] = ashlar('tkFloor', '#b9ae98', '#8f8571', '#ada28b', 1.0, 0.8, S)
M['tkShade'] = material('tkShade', '#3a3129', 0.9)
M['tkWater'] = material('tkWater', '#617f6e', 0.1, vary='#6e8c78', vary_scale=4, coat=0.7)
M['tkGrass'] = material('tkGrass', '#a6a160', 0.95, vary='#8f9150', vary_scale=10, bump=0.4, bump_scale=200)
M['tkEarth'] = material('tkEarth', '#b09f7d', 0.95, vary='#a08f6d', vary_scale=14, bump=0.4, bump_scale=200)
M['tkRock'] = cavity(material('tkRock', '#8e8676', 0.9, vary='#7b7466', vary_scale=6, bump=0.7, bump_scale=60), 0.04, 0.4)

MON = (4.5, 20.5, -4.0, 12.0)               # the monastery's quadrangle
MON_Z = 1.6
STU = (-17.0, -0.5, 4.0, 18.0)              # the Main Stupa Court
STU_Z = 3.0
MANY = (-15.5, 2.5, -17.0, 1.0)             # the Court of Many Stupas
BUSHES = [(14.0, -14.0), (19.5, -8.5), (-20.0, -10.0), (8.0, -20.0)]


# ------------------------------------------------------------------ the ground: the hilltop, its courts' floors, grass and rocks falling away
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def gh(X, Y):
    d = max(0.0, math.hypot(X - 1.0, (Y - 1.0) * 1.15) - 21.0)
    return -1.1 * sst(0.0, 4.5, d) + 0.15 * math.sin(0.7 * X + 0.4 * Y) * sst(0.0, 3.0, d)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    x0, x1, y0, y1 = MANY
    if x0 < X < x1 and y0 < Y < y1:
        return 0
    if nz < 0.9:
        return 3
    trodden = -20.5 < X < 22.0 and -18.5 < Y < 19.0                         # the trodden earth round the ruins, the path up to them
    path = abs(X - 3.2 - 0.25 * (Y + 18.0)) < 1.1 and Y < -18.0
    return 1 if trodden or path else 2


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['tkFloor'], M['tkEarth'], M['tkGrass'], M['tkRock']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def quad(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def wall(ax, ay, bx, by, t, z0, hfun, doors=(), door_h=2.3):
    """A ruined wall from a to b, t thick, standing from z0, its top broken at hfun(s) metres up; over
    each door (s0, s1) only what stands above the lintel."""
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    bm = K.bm('stone')
    n = max(1, round(L * 2))
    for i in range(n):
        sa, sb = L * i / n, L * (i + 1) / n
        mid = (sa + sb) / 2
        za = z0 - 0.3
        if any(d0 < mid < d1 for d0, d1 in doors):
            za = z0 + door_h
        rings = []
        h = max(za + 0.4, z0 + 0.4 * round(hfun(mid) / 0.4))                # broken off course by course
        for s in (sa, sb):
            px, py = ax + ux * s, ay + uy * s
            rings.append([bm.verts.new(PL.p(px + uy * off, py - ux * off, z)) for off, z in ((-t / 2, za), (t / 2, za), (t / 2, h), (-t / 2, h))])
        add_prism(bm, rings[0], rings[1])


def ruin_box(x0, y0, x1, y1, z0, top, along='x'):
    """A solid block of masonry whose top is broken: sliced along x (or y), each slice's top at top(s)."""
    if along == 'x':
        xs = [x0 + (x1 - x0) * k / 6 for k in range(7)]
        for a, b in zip(xs, xs[1:]):
            t = 0.4 * round(top((a + b) / 2 - x0) / 0.4)
            K.prism_y('stone', y0, y1, [(a, z0), (b, z0), (b, t), (a, t)])
    else:
        ys = [y0 + (y1 - y0) * k / 6 for k in range(7)]
        for a, b in zip(ys, ys[1:]):
            t = 0.4 * round(top((a + b) / 2 - y0) / 0.4)
            K.prism_x('stone', x0, x1, [(a, z0), (b, z0), (b, t), (a, t)])


def ragged(base, amp, seed):
    """A broken top: heights drawn at random every metre and a half, run smoothly between, plus a
    stone's worth of jitter, so no two stretches break alike."""
    r = random.Random(seed)
    knots = [r.uniform(-1.0, 1.0) for _ in range(40)]
    jitter = [r.uniform(-0.25, 0.25) for _ in range(120)]

    def top(s):
        i, t = int(s / 1.5), (s / 1.5) % 1.0
        t = t * t * (3 - 2 * t)
        return base + amp * (knots[i] * (1 - t) + knots[i + 1] * t) + jitter[int(s * 2) % 120]
    return top


# ------------------------------------------------------------------ the Court of Many Stupas: votive stupas in rows
def votive(x, y, w, h, top, plaster=False):
    """A votive stupa: its moulded square plinth, the base with pilasters and a cornice; `top` 0 for
    the base alone, 1 with its drum, 2 with a stump of its dome too."""
    role = 'plaster' if plaster else 'dressed'
    out = quad(x - w / 2, y - w / 2, x + w / 2, y + w / 2)
    K.box('stone', x - w / 2, y - w / 2, x + w / 2, y + w / 2, -0.3, h)
    K.band(role, out, -0.3, 0.35, 0.22)
    K.band(role, out, 0.33, 0.5, 0.1)
    K.cornice(role, out, h, out=0.35, h=0.45)
    for (x0, y0), (x1, y1) in zip(out, out[1:] + out[:1]):
        K.pilasters(x0, y0, x1, y1, 3 if w > 2.5 else 2, 0.5, h - 0.45, w=0.28, out=0.12, role=role)
    if top:
        k = len(STUPAS)
        lathe(f'votiveDrum{k}', M['tkPlaster'] if plaster else M['tkStone'], [(w * 0.38 * S, 0.0), (w * 0.38 * S, w * 0.3 * S), (0.0, w * 0.3 * S)], PL.p(x, y, h - 0.05), segs=24)
        lathe(f'votiveDrumBand{k}', M['tkDressed'], [(w * 0.41 * S, 0.0), (w * 0.41 * S, 0.12 * S), (0.0, 0.12 * S)], PL.p(x, y, h + w * 0.3 - 0.12), segs=24)
        if top > 1:
            lathe(f'votiveDome{k}', M['tkPlaster'] if plaster else M['tkStone'], [(w * 0.36 * S, 0.0), (w * 0.33 * S, w * 0.14 * S), (w * 0.22 * S, w * 0.24 * S), (0.0, w * 0.27 * S)],
                  PL.p(x, y, h + w * 0.3 - 0.02), segs=24, smooth=True)
    STUPAS.append((x, y))


STUPAS = []
mx0, mx1, my0, my1 = MANY
K.box('floor', mx0 - 0.6, my0 - 0.6, mx1 + 0.6, my1 + 0.6, -0.4, 0.12)
K.band('dressed', quad(mx0 - 0.6, my0 - 0.6, mx1 + 0.6, my1 + 0.6), -0.4, 0.3, 0.2)
for i, y in enumerate((-14.0, -9.8, -5.6, -1.6)):
    for j, x in enumerate((-12.5, -8.6, -4.7, -0.8)):
        if (i, j) in ((1, 1), (1, 2), (2, 1), (2, 2)):
            continue
        w = 2.0 + 0.5 * ((i + 2 * j) % 3)
        votive(x, y, w, 1.5 + 0.45 * ((i * 3 + j) % 4), (i + j) % 3, plaster=(i, j) == (0, 2))
votive(-6.65, -7.7, 4.4, 3.0, 2)
for k in range(5):                                                          # the chapels along the court's left side
    y = my0 + 3.0 + 3.3 * k
    x = mx0 - 0.4
    ruin_box(x - 3.0, y - 1.5, x, y + 1.5, -0.3, ragged(2.6, 0.6, 50 + k), along='y')
    K.opening('shade', x, y, 0.2, 1.4, 2.6, 1.0, 0.0, 'round', 0.3)
    K.relief('dressed', x, y, 1.0, 0.0, -0.1, 0.15, [(u, z + 0.2) for u, z in Kit.arch_band(1.9, 2.85, 1.4, 2.6, 'round')])

# ------------------------------------------------------------------ the Main Stupa Court on its terrace: the great stupa, the chapels round it
sx0, sx1, sy0, sy1 = STU
K.box('stone', sx0, sy0, sx1, sy1, -0.5, STU_Z)
K.band('dressed', quad(sx0, sy0, sx1, sy1), STU_Z - 0.25, STU_Z, 0.12)
K.box('floor', sx0 + 0.3, sy0 + 0.3, sx1 - 0.3, sy1 - 0.3, STU_Z - 0.05, STU_Z + 0.03)
for k in range(5):                                                          # the stair up from the Court of Many Stupas
    K.box('dressed', -10.2, sy0 - 2.6 + 0.52 * k, -7.2, sy0 + 0.1, -0.3, STU_Z * (k + 1) / 5 - 0.02)
SC = ((sx0 + sx1) / 2, (sy0 + sy1) / 2 + 0.5)
B = 3.6
out = quad(SC[0] - B, SC[1] - B, SC[0] + B, SC[1] + B)
K.box('plaster', SC[0] - B, SC[1] - B, SC[0] + B, SC[1] + B, STU_Z - 0.1, STU_Z + 3.6)
K.band('dressed', out, STU_Z - 0.1, STU_Z + 0.6, 0.3)
K.band('dressed', out, STU_Z + 0.58, STU_Z + 0.8, 0.15)
K.cornice('dressed', out, STU_Z + 3.6, out=0.5, h=0.6)
for (x0, y0), (x1, y1) in zip(out, out[1:] + out[:1]):
    K.pilasters(x0, y0, x1, y1, 6, STU_Z + 0.8, STU_Z + 3.0, w=0.35, out=0.15, role='dressed')
for k in range(7):                                                          # the great stupa's own stair
    K.box('dressed', SC[0] - 1.1, SC[1] - B - 2.4 + 0.34 * k, SC[0] + 1.1, SC[1] - B + 0.1, STU_Z - 0.1, STU_Z + 3.6 * (k + 1) / 7 - 0.02)
lathe('mainDrum', M['tkPlaster'], [(2.9 * S, 0.0), (2.9 * S, 1.8 * S), (0.0, 1.8 * S)], PL.p(*SC, STU_Z + 3.55), segs=32)
lathe('mainDrumBand', M['tkDressed'], [(3.05 * S, 0.0), (3.05 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(*SC, STU_Z + 3.55), segs=32)
lathe('mainDrum2', M['tkPlaster'], [(2.6 * S, 0.0), (2.6 * S, 0.9 * S), (2.2 * S, 1.3 * S), (0.0, 1.3 * S)], PL.p(*SC, STU_Z + 5.3), segs=32)
for k in range(16):                                                         # the drum's pilasters
    a = 2 * math.pi * k / 16
    c, s_ = math.cos(a), math.sin(a)
    K.relief('dressed', SC[0] + 2.9 * c, SC[1] + 2.9 * s_, c, s_, -0.15, 0.15, [(-0.18, STU_Z + 3.85), (0.18, STU_Z + 3.85), (0.18, STU_Z + 5.2), (-0.18, STU_Z + 5.2)])
CH = []                                                                     # the chapels on three sides, their niches turned to the stupa
for k in range(4):
    CH.append((sx0 + 2.4 + 3.9 * k, sy1 - 1.6, 0.0, -1.0))
for k in range(3):
    CH.append((sx0 + 1.6, sy0 + 3.0 + 3.6 * k, 1.0, 0.0))
    CH.append((sx1 - 1.6, sy0 + 3.0 + 3.6 * k, -1.0, 0.0))
for k, (x, y, nx, ny) in enumerate(CH):
    h = 4.6 + 1.2 * math.sin(1.3 * k + 0.5) + 0.6 * math.sin(3.1 * k)
    ruin_box(x - 1.6, y - 1.6, x + 1.6, y + 1.6, STU_Z - 0.1, ragged(STU_Z + h, 0.55, 60 + k), along='x' if ny else 'y')
    K.band('dressed', quad(x - 1.6, y - 1.6, x + 1.6, y + 1.6), STU_Z - 0.1, STU_Z + 0.5, 0.12)
    K.relief('dressed', x + nx * 1.6, y + ny * 1.6, nx, ny, -0.1, 0.18, [(u, z + STU_Z + 0.4) for u, z in Kit.arch_band(2.2, 3.7, 1.6, 3.35, 'round')])
    K.opening('shade', x + nx * 1.6, y + ny * 1.6, STU_Z + 0.4, 1.6, 3.35, nx, ny, 'round', 0.3)

# ------------------------------------------------------------------ the monastery on its terrace: the cells round the courtyard, the tank
qx0, qx1, qy0, qy1 = MON
K.box('stone', qx0, qy0, qx1, qy1, -0.5, MON_Z)
K.band('dressed', quad(qx0, qy0, qx1, qy1), MON_Z - 0.25, MON_Z, 0.12)
K.box('floor', qx0 + 0.3, qy0 + 0.3, qx1 - 0.3, qy1 - 0.3, MON_Z - 0.05, MON_Z + 0.03)
for k in range(4):                                                          # the stair up to it
    K.box('dressed', 10.5, qy0 - 2.2 + 0.55 * k, 13.0, qy0 + 0.1, -0.3, MON_Z * (k + 1) / 4 - 0.02)
C = 3.6                                                                     # the cells' depth
ix0, ix1, iy0, iy1 = qx0 + 0.6 + C, qx1 - 0.6 - C, qy0 + 0.6 + C, qy1 - 0.6 - C
ox0, ox1, oy0, oy1 = qx0 + 0.6, qx1 - 0.6, qy0 + 0.6, qy1 - 0.6
cells_x = [ox0 + (ox1 - ox0) * k / 5 for k in range(6)]
cells_y = [oy0 + (oy1 - oy0) * k / 5 for k in range(6)]
door_x = [((a + b) / 2 - 0.5 - ix0, (a + b) / 2 + 0.5 - ix0) for a, b in zip(cells_x, cells_x[1:]) if ix0 < (a + b) / 2 < ix1]
door_y = [((a + b) / 2 - 0.5 - iy0, (a + b) / 2 + 0.5 - iy0) for a, b in zip(cells_y, cells_y[1:]) if iy0 < (a + b) / 2 < iy1]
wall(ox0, oy0, ox1, oy0, 0.8, MON_Z, ragged(2.6, 1.2, 1), doors=[(ix1 - ox0 + 0.4, ix1 - ox0 + 1.4)])
wall(ox1, oy0, ox1, oy1, 0.8, MON_Z, ragged(3.6, 1.0, 2))
wall(ox1, oy1, ox0, oy1, 0.8, MON_Z, ragged(4.2, 0.9, 3))
wall(ox0, oy1, ox0, oy0, 0.8, MON_Z, ragged(3.2, 1.2, 4))
wall(ix0, iy0, ix1, iy0, 0.7, MON_Z, ragged(2.0, 0.9, 5), doors=door_x)
wall(ix1, iy0, ix1, iy1, 0.7, MON_Z, ragged(2.8, 0.9, 6), doors=door_y)
wall(ix1, iy1, ix0, iy1, 0.7, MON_Z, ragged(3.0, 0.9, 7), doors=[(ix1 - b, ix1 - a) for a, b in [(d0 + ix0, d1 + ix0) for d0, d1 in door_x]])
wall(ix0, iy1, ix0, iy0, 0.7, MON_Z, ragged(2.5, 0.9, 8), doors=[(iy1 - b, iy1 - a) for a, b in [(d0 + iy0, d1 + iy0) for d0, d1 in door_y]])
for k, x in enumerate(cells_x[1:-1]):                                       # the partitions between the cells
    wall(x, oy0, x, iy0, 0.5, MON_Z, ragged(2.2, 0.7, 10 + k))
    wall(x, iy1, x, oy1, 0.5, MON_Z, ragged(3.4, 0.7, 20 + k))
for k, y in enumerate(cells_y[1:-1]):
    wall(ox0, y, ix0, y, 0.5, MON_Z, ragged(2.8, 0.7, 30 + k))
    wall(ix1, y, ox1, y, 0.5, MON_Z, ragged(3.0, 0.7, 40 + k))
for k in range(5):                                                          # the trapezoid windows in the outer walls
    x = (cells_x[k] + cells_x[k + 1]) / 2
    K.opening('shade', x, oy0 - 0.4, MON_Z + 1.1, 0.6, 1.0, 0.0, -1.0, 'trap', 0.3)
    y = (cells_y[k] + cells_y[k + 1]) / 2
    K.opening('shade', ox0 - 0.4, y, MON_Z + 1.5, 0.6, 1.0, -1.0, 0.0, 'trap', 0.3)
TC = ((ix0 + ix1) / 2, (iy0 + iy1) / 2)
K.box('dressed', TC[0] - 1.6, TC[1] - 1.6, TC[0] + 1.6, TC[1] + 1.6, MON_Z - 0.2, MON_Z + 0.35)
K.box('water', TC[0] - 1.25, TC[1] - 1.25, TC[0] + 1.25, TC[1] + 1.25, MON_Z - 0.2, MON_Z + 0.2)

# ------------------------------------------------------------------ acacias, people
for k, (x, y) in enumerate(BUSHES):
    p = PL.p(x, y, gh(x, y))
    tree(f'acacia{k}', p.x, p.y, h=4.5 * S, r=2.2 * S, z=p.z, mat='leafDark')
K.people([(-6.6, -11.5), (-10.5, -6.0), (-2.6, -3.6), (1.5, -12.0), (-12.5, 7.0, STU_Z), (-4.0, 8.0, STU_Z), (TC[0] + 2.5, TC[1] - 0.5, MON_Z),
          (11.5, -7.5), (7.0, -11.0), (13.5, -10.0)], PL.people_scale(), seed=46)
K.build({'stone': M['tkStone'], 'dressed': M['tkDressed'], 'plaster': M['tkPlaster'], 'floor': M['tkFloor'], 'shade': M['tkShade'], 'water': M['tkWater'],
         'glass': M['tkShade']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('takht-i-bahi')

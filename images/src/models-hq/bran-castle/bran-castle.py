# Bran Castle in the high-quality look (hq.py, parts.py), laid out in metres: the castle filling the
# tile on its crag above the Bran pass. Its irregular ring of towers and wings round the little
# courtyard, walls of white render with the rubble stone showing where the render has fallen, on
# battered rubble feet, quoins at the towers' corners: the tall square keep with its timber top storey
# on brackets under a steep pyramid roof; the gate tower with its arched portal, the covered wooden
# balcony over it and its pyramid roof; the great round tower under its flared conical roof with
# dormers, and the six-sided north tower; the wings between them under steep red-orange tiled roofs in
# courses, with dormers and chimneys, the front wing's covered timber gallery on brackets under its
# long eaves, the wooden balconies of the west wing; small framed windows at many levels, iron finials.
# The crag of grey layered rock in craggy strata and ledges, scree and boulders at its foot; the stone
# stairs with their parapet climbing its face to the gate, the gravel path up through the meadow; a
# fringe of Carpathian firs round the tile's edge, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bran-castle.py -- bran-castle-1024.png 1024 bran-castle.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1377)
PL = Plan(0.031, origin=(0.0, -4.0))
S = PL.S
ROCK = 15.0              # the crag's top above the meadow
BASE = ROCK - 6.0        # the walls' feet, down in the rock
FOOT = ROCK + 2.6        # the top of the battered rubble feet
TALUS = 1.6              # the scree's top at the cliffs' foot

M['brRender'] = cavity(material('brRender', '#f2ede3', 0.85, vary='#e6dfd1', vary_scale=5, bump=0.12, bump_scale=140), 0.03, 0.55)
M['brPatch'] = cavity(rubble('brPatch', '#a69b88', '#6c6457', 0.55, 0.3, S, vary='#8e8473'), 0.02, 0.6)
M['brBase'] = cavity(rubble('brBase', '#9c9483', '#625b4e', 0.8, 0.45, S, vary='#857d6d'), 0.03, 0.5)
M['brStone'] = cavity(material('brStone', '#cbc0aa', 0.8, vary='#b9ae97', vary_scale=10, bump=0.2, bump_scale=150), 0.02, 0.6)
M['brQuoin'] = cavity(material('brQuoin', '#b5aa95', 0.85, vary='#a39985', vary_scale=14, bump=0.25, bump_scale=150), 0.02, 0.6)
M['brStep'] = cavity(ashlar('brStep', '#b7ad9a', '#857d6e', '#aca28f', 0.9, 0.42, S), 0.03, 0.5)
M['brRoof'] = cavity(banded(material('brRoof', '#c55a37', 0.72, vary='#ae4b2e', vary_scale=7, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.26 * S), strength=0.3), 0.03, 0.5)
M['brWood'] = cavity(material('brWood', '#7a5434', 0.75, vary='#694629', vary_scale=30, bump=0.1, bump_scale=200), 0.02, 0.5)
M['brTimber'] = material('brTimber', '#4e3420', 0.75, vary='#432c1b', vary_scale=30)
M['brDoor'] = material('brDoor', '#5a3a22', 0.7)
M['brShade'] = material('brShade', '#2c2926', 0.85)
M['brGlass'] = material('brGlass', '#3d4b58', 0.3, vary='#485868', vary_scale=4)
M['brIron'] = material('brIron', '#2e3134', 0.5, metallic=0.6)
M['brRock'] = cavity(layered('brRock', ['#7b766d', '#928c81', '#68645d', '#9e988c', '#80796f'], scale=7.0, distortion=2.2, rough=0.9, bump=0.8, bump_scale=55), 0.05, 0.4)
M['brShrub'] = material('brShrub', '#3f6236', 0.85, vary='#4d7040', vary_scale=14, bump=0.4, bump_scale=120)
M['brGrass'] = material('brGrass', '#6e9945', 0.9, vary='#5e893b', vary_scale=12, bump=0.25, bump_scale=200)
M['brLedge'] = material('brLedge', '#7f9c4c', 0.9, vary='#6d8d41', vary_scale=18, bump=0.3, bump_scale=200)
M['brPath'] = material('brPath', '#c4b79c', 0.95, vary='#b3a588', vary_scale=60, bump=0.35, bump_scale=300)
M['brScree'] = material('brScree', '#a59e91', 0.92, vary='#938c80', vary_scale=40, bump=0.5, bump_scale=250)
M['brFir'] = material('brFir', '#2f5434', 0.85, vary='#3b6340', vary_scale=16, bump=0.3, bump_scale=90)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the crag: its top's outline, its cliffs in strata, the stairs' cut
CT = [(-29.5, -23.0), (-12.0, -24.5), (4.0, -24.0), (11.0, -25.8), (19.0, -25.8), (25.5, -20.0), (27.5, -8.0), (28.0, 6.0), (29.0, 19.0),
      (25.0, 24.5), (12.0, 23.0), (-4.0, 23.0), (-17.0, 22.5), (-27.5, 22.0), (-30.0, 10.0), (-30.0, -8.0)]
EDGES = [(ax, ay, bx - ax, by - ay, 1.0 / ((bx - ax) ** 2 + (by - ay) ** 2)) for (ax, ay), (bx, by) in zip(CT, CT[1:] + CT[:1])]


def sdist(X, Y):
    """How far a point lies outside the crag's top (negative inside)."""
    best, inside = 1e9, False
    for ax, ay, ex, ey, inv in EDGES:
        if (ay > Y) != (ay + ey > Y) and X < ax + (Y - ay) * ex / ey:
            inside = not inside
        t = min(1.0, max(0.0, ((X - ax) * ex + (Y - ay) * ey) * inv))
        dx, dy = X - ax - ex * t, Y - ay - ey * t
        best = min(best, dx * dx + dy * dy)
    return -math.sqrt(best) if inside else math.sqrt(best)


def out_of_top(X, Y):
    """sdist with the cliff's edge wandering in and out, and gullies and flutes cut back into it."""
    a = math.atan2(Y, X)
    wob = 0.9 * math.sin(0.31 * X + 0.17 * Y) + 0.6 * math.sin(0.53 * X - 0.41 * Y + 1.3) + 0.35 * math.sin(1.13 * X + 0.87 * Y)
    return sdist(X, Y) + wob + 1.2 * max(0.0, math.sin(9 * a + 0.7)) ** 6 + 0.5 * max(0.0, math.sin(23 * a + 0.3 * X)) ** 4


def cliff_width(X, Y):
    a = math.atan2(Y, X)
    return 8.0 + 1.5 * math.sin(3 * a + 0.5) + 0.8 * math.sin(7 * a + 1.0)


STRATA = 3


def crag(X, Y):
    d = out_of_top(X, Y)
    if d <= 0.0:
        return ROCK
    W = cliff_width(X, Y)
    u = d / W
    if u >= 1.0:
        return max(0.0, TALUS * (1.0 - (d - W) / 4.5))
    a = math.atan2(Y, X)
    wander = 0.55 * math.sin(5 * a + 0.11 * X) + 0.35 * math.sin(13 * a + 0.07 * Y + 2.0) + 0.25 * math.sin(0.37 * X - 0.29 * Y)
    v = min(float(STRATA), max(0.0, u * STRATA + wander * math.sin(math.pi * u)))
    k = math.floor(v)
    f = v - k
    sharp = 1.3 + 0.9 * (0.5 + 0.5 * math.sin(3.7 * a + 1.9 * k + 0.13 * X))       # how much of each stratum is cliff, how much ledge
    step = k + 0.92 * ease(f * sharp) + 0.08 * f
    rough = 0.45 * math.sin(0.9 * X + 0.7 * Y) * math.sin(1.3 * X - 1.1 * Y) * ease(u * 5.0) * ease((1.0 - u) * 5.0)
    return ROCK - (ROCK - TALUS) * step / STRATA + rough


SA, SB = (-5.0, -38.5), (-20.0, -23.5)           # the stairs' foot and head
SZ0 = 0.4
SL = math.hypot(SB[0] - SA[0], SB[1] - SA[1])
SU = ((SB[0] - SA[0]) / SL, (SB[1] - SA[1]) / SL)
SQ = (SU[1], -SU[0])     # across the stairs, towards the crag


def stair_at(X, Y):
    """(t from foot to head, q across the stairs towards the crag) of a point."""
    dx, dy = X - SA[0], Y - SA[1]
    return (dx * SU[0] + dy * SU[1]) / SL, dx * SQ[0] + dy * SQ[1]


def stair_z(t):
    return SZ0 + (ROCK - SZ0) * t


PATH = [SA, (-1.5, -42.0), (3.5, -45.5), (9.0, -48.5), (15.0, -51.0)]


def path_dist(X, Y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        ex, ey = bx - ax, by - ay
        t = min(1.0, max(0.0, ((X - ax) * ex + (Y - ay) * ey) / (ex * ex + ey * ey)))
        best = min(best, math.hypot(X - ax - ex * t, Y - ay - ey * t))
    return best


def H(X, Y):
    z = max(crag(X, Y), 0.25 * math.sin(0.09 * X + 0.4) * math.sin(0.11 * Y + 1.0) + 0.2)
    t, q = stair_at(X, Y)
    if -0.02 < t < 1.04 and abs(q) < 2.0:
        z = min(z, stair_z(min(1.0, t)) - 0.12)
    if path_dist(X, Y) < 1.9:
        z = min(z, 0.35)
    return z


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    zz = z / S
    if path_dist(X, Y) < 1.7 and zz < 0.6:
        return 3
    if zz > ROCK - 0.05 or nz < 0.8:
        return 0
    if zz > TALUS + 0.3:
        return 2 if math.sin(0.4 * X + 1.0) + math.sin(0.47 * Y) > 0.4 else 0
    d = out_of_top(X, Y)
    if d < cliff_width(X, Y) + 3.5:
        return 4
    return 1


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['brRock'], M['brGrass'], M['brLedge'], M['brPath'], M['brScree']], pick, rings=440, segs=1200)
K = Kit(PL)
OPEN = []                # each window's middle, so the bare-stone patches keep clear of them


# ------------------------------------------------------------------ the castle's parts
def loft(role, rings):
    """Rings of (outline, z), bottom to top, joined into one solid."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y in pts] for pts, z in rings]
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def rect(x0, y0, x1, y1, i=0.0):
    return [(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + i, y1 - i)]


def rubble_foot(outline):
    """The battered rubble foot: 1.4 m out at the bottom, in the rock, to just proud of the wall."""
    loft('base', [(offset_outline(outline, 1.4), BASE), (offset_outline(outline, 0.12), FOOT)])


def eaves(outline, z):
    """The plastered cove under the eaves, in two steps."""
    K.band('render', outline, z - 0.75, z - 0.35, 0.18)
    K.band('render', outline, z - 0.35, z - 0.02, 0.4)


def block(x0, y0, x1, y1, h, k):
    """A wing or a square tower's walls from the rock up to h above it, on its rubble foot, the cove
    tucked under the eaves of a roof rising k a metre over 0.9 m eaves."""
    K.box('render', x0, y0, x1, y1, BASE, ROCK + h)
    rubble_foot(rect(x0, y0, x1, y1))
    eaves(rect(x0, y0, x1, y1), ROCK + h - 0.9 * k - 0.05)


def slope(a, za, ridge, zr, courses, lip=0.18):
    pts = [(a, za)]
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        pts.append((a + (ridge - a) * t0, za + (zr - za) * t0 + lip))
        pts.append((a + (ridge - a) * t1, za + (zr - za) * t1))
    return pts


def shell(a0, a1, z, rise, over0=0.9, over1=0.9, thick=0.4):
    """A gable roof's end profile (across, z) as a tiled shell `thick` deep, each slope in courses:
    walls at a0 and a1 (z their top), eaves over0 and over1 beyond them on the roof's slope."""
    mid = (a0 + a1) / 2
    k = rise / (mid - a0)
    lo, hi = a0 - over0, a1 + over1
    zl, zh, zr = z - over0 * k, z - over1 * k, z + rise
    top = slope(lo, zl, mid, zr, max(4, round((mid - lo) / 0.55))) + list(reversed(slope(hi, zh, mid, zr, max(4, round((hi - mid) / 0.55)))))[1:]
    return top + [(hi - 0.05, zh - thick), (mid, zr - thick * 2.2), (lo + 0.05, zl - thick)]


def gable_x(x0, x1, y0, y1, z, rise, over0=0.9, over1=0.9, ends=0.45, walls=()):
    """A gabled roof along x over walls y0..y1 from x0 to x1, its gable walls rendered at the ends in `walls`."""
    K.prism_x('roof', x0 - ends, x1 + ends, shell(y0, y1, z, rise, over0, over1))
    ym = (y0 + y1) / 2
    K.prism_x('roof', x0 - ends, x1 + ends, [(ym - 0.4, z + rise - 0.15), (ym + 0.4, z + rise - 0.15), (ym + 0.22, z + rise + 0.3), (ym - 0.22, z + rise + 0.3)])
    for x in walls:
        K.prism_x('render', x - 0.3, x, [(y0, z - 0.1), (y1, z - 0.1), (ym, z + rise - 1.1)])


def gable_y(y0, y1, x0, x1, z, rise, over0=0.9, over1=0.9, ends=0.45):
    """A gabled roof along y over walls x0..x1 from y0 to y1 (its ends in towers)."""
    K.prism_y('roof', y0 - ends, y1 + ends, shell(x0, x1, z, rise, over0, over1))
    xm = (x0 + x1) / 2
    K.prism_y('roof', y0 - ends, y1 + ends, [(xm - 0.4, z + rise - 0.15), (xm + 0.4, z + rise - 0.15), (xm + 0.22, z + rise + 0.3), (xm - 0.22, z + rise + 0.3)])


def coursed_hip(x0, y0, x1, y1, z, rise, over=0.9, lip=0.18):
    """A hipped roof (a pyramid when square) in courses, each course's foot standing proud of the one below."""
    half = min(x1 - x0, y1 - y0) / 2
    k = rise / half
    xa, ya, xb, yb = x0 - over, y0 - over, x1 + over, y1 + over
    D = half + over - 0.04
    ze = z - over * k
    n = max(5, round(D / 0.55))
    rings = []
    for c in range(n):
        i = D * c / n
        rings += [(rect(xa, ya, xb, yb, i), ze + i * k), (rect(xa, ya, xb, yb, i), ze + i * k + lip)]
    rings.append((rect(xa, ya, xb, yb, D), ze + D * k))
    loft('roof', rings)
    return ze + D * k


def coursed_cone(name, x, y, z, R, h, segs=56, lip=0.2):
    """A conical roof flaring at its eaves, in courses, R its eaves' radius; segs=6 for a six-sided one."""
    n = max(8, round(R / 0.5))
    prof = [(0.0, 0.0)]
    for c in range(n):
        t0, t1 = c / n, (c + 1) / n
        prof += [(R * (1 - t0) ** 1.25, h * t0), (R * (1 - t0) ** 1.25, h * t0 + lip), (R * (1 - t1) ** 1.25 if c < n - 1 else 0.0, h * t1)]
    lathe(name, M['brRoof'], [(r * S, zz * S) for r, zz in prof], PL.p(x, y, z), segs=segs)


def finial(name, x, y, z, h=2.8):
    """An iron spike with its knob and a little banner vane."""
    cylinder(name, M['brIron'], 0.11 * S, h * S, PL.p(x, y, z - 0.6), segs=6)
    lathe(name + 'Knob', M['brIron'], [(0.0, 0.0), (0.34 * S, 0.3 * S), (0.0, 0.66 * S)], PL.p(x, y, z + h * 0.35), segs=10, smooth=True)
    K.relief('iron', x, y, 0.0, -1.0, -0.04, 0.04, [(0.05, z + h - 1.25), (1.2, z + h - 1.1), (0.9, z + h - 0.85), (1.2, z + h - 0.6), (0.05, z + h - 0.45)])


def win(x, y, z, nx, ny, w=0.85, h=1.2):
    K.window(x, y, z, w, h, nx, ny, 'rect', frame='stone', glass='glass', sill=True, bars=True, depth=0.32)
    OPEN.append((x, y, z + h / 2))


def wall_windows(ax, ay, bx, by, nx, ny, levels, step=4.0, skip=0.3):
    """Small framed windows along a wall, few and irregular, as an old castle's are."""
    L = math.hypot(bx - ax, by - ay)
    n = max(1, int(L / step))
    for k in range(n):
        for z in levels:
            if rng.random() >= skip:
                t = (k + 0.5 + rng.uniform(-0.22, 0.22)) / n
                win(ax + (bx - ax) * t, ay + (by - ay) * t, z + rng.uniform(-0.3, 0.3), nx, ny, rng.uniform(0.7, 0.95), rng.uniform(1.0, 1.35))


def patch_shape(rx, rz, z):
    pts = []
    for j in range(9):
        a = 2 * math.pi * j / 9 + rng.uniform(-0.2, 0.2)
        s = rng.uniform(0.72, 1.15)
        pts.append((rx * s * math.cos(a), z + rz * s * math.sin(a)))
    return pts


def clear_of_windows(x, y, z, rx, rz):
    return all(math.hypot(x - ox, y - oy) > rx + 0.9 or abs(z - oz) > rz + 1.1 for ox, oy, oz in OPEN)


def patches(ax, ay, bx, by, nx, ny, z0, z1, n):
    """Patches of the rubble walling where the render has fallen away."""
    placed = 0
    for _ in range(n * 6):
        if placed >= n:
            break
        t, z = rng.uniform(0.08, 0.92), rng.uniform(z0, z1)
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        rx, rz = rng.uniform(0.6, 1.5), rng.uniform(0.45, 1.0)
        if clear_of_windows(x, y, z, rx, rz):
            K.relief('patch', x, y, nx, ny, -0.1, 0.04, patch_shape(rx, rz, z))
            placed += 1


def ring_patches(x, y, r, a0, a1, z0, z1, n):
    placed = 0
    for _ in range(n * 6):
        if placed >= n:
            break
        a, z = rng.uniform(a0, a1), rng.uniform(z0, z1)
        ca, sa = math.cos(a), math.sin(a)
        rx, rz = rng.uniform(0.5, 1.05), rng.uniform(0.4, 0.9)
        if clear_of_windows(x + r * ca, y + r * sa, z, rx, rz):
            K.relief('patch', x + r * ca, y + r * sa, ca, sa, -0.15, 0.09, patch_shape(rx, rz, z))
            placed += 1


def quoins(x, y, sx, sy, z0, z1):
    """Long and short stones in turn up a corner (sx, sy: the corner's outward signs)."""
    k, z = 0, z0
    while z + 0.6 <= z1:
        a, b = (1.25, 0.65) if k % 2 == 0 else (0.65, 1.25)
        K.box('quoin', x + sx * 0.07, y + sy * 0.07, x - sx * a, y - sy * b, z, z + 0.58)
        z += 0.66
        k += 1


def roof_dormer(x, y, nx, ny, z_wall, k, s_front, w=1.2, h=1.3, out=1.0):
    """A dormer on a roof slope above the wall point (x, y) (its outward normal nx, ny; the roof
    rising k a metre inwards from z_wall), its front s_front metres in from the wall."""
    zf = z_wall + s_front * k
    K.dormer(x - nx * (s_front + out), y - ny * (s_front + out), zf + 0.3, w, h, nx, ny, wall='render', roof='roof', glass='glass', out=out)


# ------------------------------------------------------------------ the gate tower: its portal, the covered balcony over it, its pyramid roof
GX0, GY0, GX1, GY1, GH = -25.5, -19.5, -16.5, -10.5, 24.0
block(GX0, GY0, GX1, GY1, GH, 10.0 / 4.5)
K.string_course('stone', rect(GX0, GY0, GX1, GY1), ROCK + 12.0)
quoins(GX0, GY0, -1, -1, FOOT, ROCK + GH - 0.8)
quoins(GX0, GY1, -1, 1, FOOT, ROCK + GH - 0.8)
quoins(GX1, GY0, 1, -1, ROCK + 13.0, ROCK + GH - 0.8)
top = coursed_hip(GX0, GY0, GX1, GY1, ROCK + GH, 10.0)
finial('gateFinial', -21.0, -15.0, top)
K.portal(-21.0, GY0, ROCK + 0.12, 2.4, 3.5, 0.0, -1.0, orders=2, shape='round', frame='stone', inner='quoin', door='door')
BZ = ROCK + 6.6                                                                    # the covered balcony over the gate
K.balcony(-21.0, GY0, BZ, 3.6, 0.0, -1.0, depth=1.3, slab='wood', rail='wood')
for u in (-1.7, 1.7):
    K.box('timber', -21.0 + u - 0.1, GY0 - 1.3, -21.0 + u + 0.1, GY0 - 1.1, BZ, BZ + 2.7)
K.side_prism('roof', -21.0, GY0, 0.0, -1.0, 4.2, [(-0.3, BZ + 3.6), (1.75, BZ + 2.55), (1.75, BZ + 2.3), (-0.3, BZ + 3.35)])
K.opening('door', -21.0, GY0, BZ, 1.0, 2.1, 0.0, -1.0, 'rect', 0.3)
wall_windows(GX0, GY0, GX1, GY0, 0.0, -1.0, (ROCK + 14.0, ROCK + 19.0), step=3.2, skip=0.15)
wall_windows(GX0, GY1, GX0, GY0, -1.0, 0.0, (ROCK + 4.5, ROCK + 9.5, ROCK + 14.5, ROCK + 19.5), step=3.4, skip=0.35)
for a in ((-1.0, 0.0), (0.0, -1.0)):
    roof_dormer(-21.0 + a[0] * 4.5, -15.0 + a[1] * 4.5, a[0], a[1], ROCK + GH, 10.0 / 4.5, 1.2, w=1.0, h=1.1)

# ------------------------------------------------------------------ the front wing: a low part with its covered timber gallery, a taller part
FY0, FY1 = -19.2, -8.0
block(-16.8, FY0, -2.8, FY1, 13.5, 7.5 / 5.6)
K.box('render', -2.8, FY0, 10.0, FY1, BASE, ROCK + 17.0)
rubble_foot(rect(-2.8, FY0, 10.0, FY1))
eaves([(-2.8, FY0), (10.0, FY0), (10.0, FY1), (-2.8, FY1)], ROCK + 17.0 - 0.9 * 8.0 / 5.6 - 0.05)
gable_x(-16.8, -2.6, FY0, FY1, ROCK + 13.5, 7.5, over0=2.4, ends=0.0)
gable_x(-3.0, 10.0, FY0, FY1, ROCK + 17.0, 8.0, ends=0.45, walls=(-3.0,))
quoins(-2.8, FY0, -1, -1, ROCK + 13.8, ROCK + 16.4)
GZ, GD = ROCK + 7.6, 1.7                                                          # the gallery: floor, depth
gx0, gx1 = -16.2, -3.4
L = gx1 - gx0
xm = (gx0 + gx1) / 2
K.side_prism('wood', xm, FY0, 0.0, -1.0, L, [(-0.1, GZ - 0.35), (GD, GZ - 0.35), (GD, GZ), (-0.1, GZ)])
K.side_prism('wood', xm, FY0, 0.0, -1.0, L, [(GD - 0.12, GZ), (GD, GZ), (GD, GZ + 1.0), (GD - 0.12, GZ + 1.0)])
K.side_prism('timber', xm, FY0, 0.0, -1.0, L + 0.2, [(GD - 0.2, GZ + 1.0), (GD + 0.05, GZ + 1.0), (GD + 0.05, GZ + 1.14), (GD - 0.2, GZ + 1.14)])
for x in (gx0, gx1):
    K.box('wood', x - 0.06, FY0 - GD, x + 0.06, FY0, GZ, GZ + 1.0)
n = int(L / 1.6)
for k in range(n + 1):
    x = gx0 + L * k / n
    K.side_prism('timber', x, FY0, 0.0, -1.0, 0.26, [(-0.1, GZ - 2.0), (0.3, GZ - 2.0), (GD - 0.1, GZ - 0.35), (-0.1, GZ - 0.35)])
    K.box('timber', x - 0.12, FY0 - GD + 0.02, x + 0.12, FY0 - GD + 0.26, GZ, GZ + 3.6)
    if k < n:
        for j in range(4):
            K.opening('shade', x + 1.6 * (j + 0.5) / 4 * L / n / 1.6, FY0 - GD, GZ + 0.18, 0.13, 0.66, 0.0, -1.0, 'rect', 0.16)
        if k % 2:
            K.opening('door', x + L / n / 2, FY0, GZ, 1.0, 2.2, 0.0, -1.0, 'rect', 0.3)
        else:
            win(x + L / n / 2, FY0, GZ + 0.9, 0.0, -1.0)
wall_windows(-16.2, FY0, -3.4, FY0, 0.0, -1.0, (ROCK + 3.8,), step=3.6, skip=0.25)
wall_windows(-2.2, FY0, 8.6, FY0, 0.0, -1.0, (ROCK + 4.0, ROCK + 8.5, ROCK + 13.0), step=3.6)
for y in (-16.8, -10.6):
    win(-3.0, y, ROCK + 18.4, -1.0, 0.0, w=0.8, h=1.1)
for x in (0.5, 6.0):
    roof_dormer(x, FY0, 0.0, -1.0, ROCK + 17.0, 8.0 / 5.6, 1.3)
roof_dormer(-9.5, FY1, 0.0, 1.0, ROCK + 13.5, 7.5 / 5.6, 1.2)
K.chimney(3.0, -11.0, ROCK + 20.0, 6.2, w=1.0, role='render', cap='stone')

# ------------------------------------------------------------------ the west wing: its wooden balconies, between the gate tower and the keep
LX0, LX1 = -25.0, -15.0
block(LX0, -10.8, LX1, 7.8, 14.0, 7.0 / 5.0)
gable_y(-10.8, 7.8, LX0, LX1, ROCK + 14.0, 7.0, ends=0.0)
wall_windows(LX0, 7.0, LX0, -10.0, -1.0, 0.0, (ROCK + 4.0, ROCK + 10.5), step=3.6, skip=0.35)
for y in (-5.5, 3.0):
    K.balcony(LX0, y, ROCK + 7.0, 2.6, -1.0, 0.0, depth=1.2, slab='wood', rail='wood')
    K.opening('door', LX0, y, ROCK + 7.0, 1.0, 2.1, -1.0, 0.0, 'rect', 0.3)
    K.side_prism('roof', LX0, y, -1.0, 0.0, 3.2, [(-0.3, ROCK + 10.4), (1.5, ROCK + 9.5), (1.5, ROCK + 9.3), (-0.3, ROCK + 10.2)])
roof_dormer(LX0, -1.0, -1.0, 0.0, ROCK + 14.0, 7.0 / 5.0, 1.2)
K.chimney(-20.0, 4.5, ROCK + 17.0, 6.0, w=1.0, role='render', cap='stone')

# ------------------------------------------------------------------ the keep: its timber top storey on brackets, its pyramid roof
KX0, KY0, KX1, KY1, KH = -24.5, 7.5, -13.5, 18.5, 27.0
K.box('render', KX0, KY0, KX1, KY1, BASE, ROCK + KH + 0.3)
rubble_foot(rect(KX0, KY0, KX1, KY1))
K.string_course('stone', rect(KX0, KY0, KX1, KY1), ROCK + 14.5)
for (x, y, sx, sy) in ((KX0, KY0, -1, -1), (KX0, KY1, -1, 1), (KX1, KY0, 1, -1)):
    quoins(x, y, sx, sy, FOOT if sx < 0 else ROCK + 21.0, ROCK + KH - 1.6)
wall_windows(KX0, KY1, KX0, KY0, -1.0, 0.0, (ROCK + 5.0, ROCK + 10.0, ROCK + 17.0, ROCK + 22.0), step=3.8, skip=0.35)
wall_windows(KX0, KY0, KX1, KY0, 0.0, -1.0, (ROCK + 22.0,), step=3.6, skip=0.2)
TZ0, TZ1, TO = ROCK + KH, ROCK + KH + 3.4, 0.9                                # the timber storey: foot, top, how far it stands out
K.box('wood', KX0 - TO, KY0 - TO, KX1 + TO, KY1 + TO, TZ0, TZ1)
for (ax, ay, bx, by, nx, ny) in ((KX0 - TO, KY1 + TO, KX0 - TO, KY0 - TO, -1.0, 0.0), (KX0 - TO, KY0 - TO, KX1 + TO, KY0 - TO, 0.0, -1.0)):
    L = math.hypot(bx - ax, by - ay)
    n = int(L / 1.6)
    for k in range(n + 1):
        t = k / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        K.relief('timber', x, y, nx, ny, -0.1, 0.08, [(-0.13, TZ0), (0.13, TZ0), (0.13, TZ1), (-0.13, TZ1)])
        K.side_prism('timber', x - nx * TO, y - ny * TO, nx, ny, 0.3, [(-0.1, TZ0 - 1.6), (0.2, TZ0 - 1.6), (TO, TZ0 - 0.02), (-0.1, TZ0 - 0.02)])
        if k < n:
            u = (t + 0.5 / n)
            px, py = ax + (bx - ax) * u, ay + (by - ay) * u
            K.opening('shade', px, py, TZ0 + 1.2, 0.7, 0.95, nx, ny, 'rect', 0.2)
            K.relief('timber', px, py, nx, ny, -0.1, 0.06, [(-0.75, TZ0 + 0.95), (0.75, TZ0 + 0.95), (0.75, TZ0 + 1.08), (-0.75, TZ0 + 1.08)])
            K.relief('timber', px, py, nx, ny, -0.1, 0.05, [(-0.7, TZ0 + 0.1), (-0.5, TZ0 + 0.1), (0.7, TZ0 + 0.85), (0.5, TZ0 + 0.85)])
    K.relief('timber', (ax + bx) / 2, (ay + by) / 2, nx, ny, -0.1, 0.07, [(-L / 2, TZ0 - 0.02), (L / 2, TZ0 - 0.02), (L / 2, TZ0 + 0.2), (-L / 2, TZ0 + 0.2)])
top = coursed_hip(KX0 - TO, KY0 - TO, KX1 + TO, KY1 + TO, TZ1, 12.0, over=0.7)
finial('keepFinial', (KX0 + KX1) / 2, (KY0 + KY1) / 2, top)
for a in ((-1.0, 0.0), (0.0, -1.0)):
    roof_dormer((KX0 + KX1) / 2 + a[0] * (6.4), (KY0 + KY1) / 2 + a[1] * 6.4, a[0], a[1], TZ1, 12.0 / 6.4, 1.4, w=1.1, h=1.2)

# ------------------------------------------------------------------ the great round tower
RX, RY, RR, RH = 15.0, -15.0, 7.5, 22.0
lathe('roundTower', M['brRender'], [(RR * S, 0.0), (RR * S, (ROCK + RH - 0.1 - BASE) * S)], PL.p(RX, RY, BASE), segs=72)
lathe('roundTowerFoot', M['brBase'], [((RR + 1.5) * S, 0.0), ((RR + 0.12) * S, (FOOT - BASE) * S), (0.0, (FOOT - BASE) * S)], PL.p(RX, RY, BASE), segs=72)
lathe('roundTowerCourse', M['brStone'], [((RR + 0.22) * S, 0.0), ((RR + 0.22) * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(RX, RY, ROCK + 12.0), segs=72)
lathe('roundTowerEaves', M['brRender'], [((RR + 0.12) * S, 0.0), ((RR + 0.25) * S, 0.4 * S), ((RR + 0.5) * S, 0.4 * S), ((RR + 0.5) * S, 0.75 * S), (0.0, 0.75 * S)],
      PL.p(RX, RY, ROCK + RH - 0.75), segs=72)
RC = 13.5
coursed_cone('roundTowerRoof', RX, RY, ROCK + RH - 0.05, RR + 1.3, RC, segs=72)
finial('roundFinial', RX, RY, ROCK + RH + RC - 0.3)
for j, z in enumerate((ROCK + 3.8, ROCK + 7.6, ROCK + 13.6, ROCK + 17.4)):
    for a in range(4):
        ang = math.radians(165 + 48 * a + 22 * (j % 2))
        if math.radians(150) < ang < math.radians(330) and rng.random() > 0.3:
            win(RX + RR * math.cos(ang), RY + RR * math.sin(ang), z, math.cos(ang), math.sin(ang), w=0.9, h=1.3)
for a in (200, 255, 310):
    ang = math.radians(a)
    K.opening('shade', RX + RR * math.cos(ang), RY + RR * math.sin(ang), ROCK + 10.2, 0.3, 1.4, math.cos(ang), math.sin(ang), 'rect', 0.3)
for a in (215, 290):
    ang = math.radians(a)
    rf = (RR + 1.3) * 0.8
    zf = ROCK + RH + RC * (1 - 0.8 ** 0.8)
    K.dormer(RX + (rf - 1.0) * math.cos(ang), RY + (rf - 1.0) * math.sin(ang), zf + 0.3, 1.1, 1.2, math.cos(ang), math.sin(ang),
             wall='render', roof='roof', glass='glass', out=1.0)

# ------------------------------------------------------------------ the east wing, the north wing and the six-sided north tower
block(12.0, -8.0, 24.0, 11.0, 16.0, 7.5 / 6.0)
coursed_hip(12.0, -8.0, 24.0, 11.0, ROCK + 16.0, 7.5)
roof_dormer(12.0, 2.0, -1.0, 0.0, ROCK + 16.0, 7.5 / 6.0, 1.3)
K.chimney(18.0, 6.0, ROCK + 19.0, 6.5, w=1.0, role='render', cap='stone')
block(-13.8, 8.0, 15.5, 19.0, 18.0, 8.0 / 5.5)
gable_x(-13.8, 15.5, 8.0, 19.0, ROCK + 18.0, 8.0, ends=0.0)
wall_windows(-12.0, 8.0, 11.0, 8.0, 0.0, -1.0, (ROCK + 14.8,), step=4.0)
for x in (-7.0, 1.0, 8.0):
    roof_dormer(x, 8.0, 0.0, -1.0, ROCK + 18.0, 8.0 / 5.5, 1.3)
for x in (-3.0, 5.0):
    K.chimney(x, 15.5, ROCK + 22.0, 7.0, w=1.0, role='render', cap='stone')
NX, NY, NR, NH = 20.5, 16.5, 5.8, 21.5
hexo = [(NX + NR * math.cos(math.pi * k / 3), NY + NR * math.sin(math.pi * k / 3)) for k in range(6)]
K.solid('render', hexo, BASE, ROCK + NH - 0.1)
rubble_foot(hexo)
eaves(hexo, ROCK + NH)
lathe('northTowerRoof', M['brRoof'], [(0.0, 0.0)] + [p for c in range(10) for p in (((NR + 1.1) * (1 - c / 10) * S, 9.5 * c / 10 * S), ((NR + 1.1) * (1 - c / 10) * S, (9.5 * c / 10 + 0.2) * S))]
      + [(0.0, 9.5 * S)], PL.p(NX, NY, ROCK + NH - 0.05), segs=6)
finial('northFinial', NX, NY, ROCK + NH + 9.2)
for j in (2, 3, 4, 5):
    a = math.pi * (j + 0.5) / 3
    ca, sa = math.cos(a), math.sin(a)
    ap = NR * math.cos(math.pi / 6)
    for z in (ROCK + 15.4, ROCK + 18.6):
        win(NX + ap * ca, NY + ap * sa, z, ca, sa, w=0.85, h=1.2)

# ------------------------------------------------------------------ the bare stone where the render has fallen
patches(GX0, GY0, GX1, GY0, 0.0, -1.0, FOOT + 0.5, ROCK + 22.0, 5)
patches(GX0, GY1, GX0, GY0, -1.0, 0.0, FOOT + 0.5, ROCK + 22.0, 5)
patches(-16.2, FY0, -3.4, FY0, 0.0, -1.0, FOOT + 0.3, ROCK + 6.0, 3)
patches(-2.4, FY0, 9.0, FY0, 0.0, -1.0, FOOT + 0.5, ROCK + 15.5, 5)
patches(LX0, 7.4, LX0, -10.4, -1.0, 0.0, FOOT + 0.5, ROCK + 12.5, 5)
patches(KX0, KY1, KX0, KY0, -1.0, 0.0, FOOT + 0.5, ROCK + 25.5, 7)
patches(KX0, KY0, KX1, KY0, 0.0, -1.0, ROCK + 15.5, ROCK + 25.5, 3)
ring_patches(RX, RY, RR, math.radians(160), math.radians(320), FOOT + 0.5, ROCK + 20.5, 8)

# ------------------------------------------------------------------ the stairs up the crag to the gate, their parapet, the landing
NSTEP = 34
for k in range(NSTEP):
    t0, t1 = k / NSTEP, (k + 1) / NSTEP
    cx, cy = SA[0] + SU[0] * SL * (t0 + t1) / 2, SA[1] + SU[1] * SL * (t0 + t1) / 2
    K.turned_box('step', cx, cy, SL / NSTEP + 0.02, 3.2 + 0.02 * (k % 2), -1.0, stair_z(t1), math.atan2(SU[1], SU[0]))


def along_stairs(q, prof, role):
    """A solid following the stairs' slope on their downhill side: prof as (t, z), q across them."""
    bm = K.bm(role)
    rings = [[bm.verts.new(PL.p(SA[0] + SU[0] * SL * t + SQ[0] * qq, SA[1] + SU[1] * SL * t + SQ[1] * qq, z)) for t, z in prof] for qq in q]
    add_prism(bm, rings[0], rings[1])


along_stairs((-1.55, -1.95), [(0.0, -1.0), (1.02, -1.0), (1.02, ROCK + 1.0), (0.0, SZ0 + 1.0)], 'base')            # the parapet
along_stairs((-1.47, -2.05), [(0.0, SZ0 + 0.98), (1.02, ROCK + 0.98), (1.02, ROCK + 1.2), (0.0, SZ0 + 1.2)], 'stone')  # its coping
K.box('step', -23.2, -24.4, -17.8, GY0 - 0.15, BASE, ROCK + 0.12)
K.box('base', -23.6, -24.8, -23.2, GY0 - 0.15, BASE, ROCK + 1.1)                 # the landing's parapets and their coping
K.box('base', -23.4, -24.75, -21.3, -24.35, BASE, ROCK + 1.1)
K.box('stone', -23.75, -24.95, -23.05, GY0 - 0.15, ROCK + 1.08, ROCK + 1.3)
K.box('stone', -23.2, -24.9, -21.2, -24.2, ROCK + 1.06, ROCK + 1.28)

# ------------------------------------------------------------------ the scree's boulders, crags, shrubs and firs on the side ledges, the firs round the edge, broadleaf trees by the path
boulders = []
for _ in range(900):
    X, Y = rng.uniform(-48.0, 48.0), rng.uniform(-52.0, 44.0)
    if PL.r(X, Y) > PL.reach - 3.0 or path_dist(X, Y) < 3.0:
        continue
    t, q = stair_at(X, Y)
    if -0.1 < t < 1.1 and abs(q) < 3.5:
        continue
    e = out_of_top(X, Y) - cliff_width(X, Y)
    if -0.5 < e < 4.5 and len(boulders) < 80:
        r = rng.uniform(0.45, 1.3)
        boulders.append((PL.p(X, Y, H(X, Y) + r * 0.25), r * S, rng.uniform(0.55, 0.8)))
blob_cloud('boulders', M['brRock'], boulders, subdivisions=1)


def lean(X, Y):
    """How steep the ground is at a point (metres of rise a metre)."""
    return max(abs(H(X + 0.5, Y) - H(X - 0.5, Y)), abs(H(X, Y + 0.5) - H(X, Y - 0.5)))


def on_cliffs(X, Y):
    """Whether a point lies on the crag's cliffs, between its top edge and its foot."""
    return 0.06 < out_of_top(X, Y) / cliff_width(X, Y) < 0.95


def off_stairs(X, Y, margin):
    t, q = stair_at(X, Y)
    return not (-0.15 < t < 1.15 and abs(q) < margin) and not (-25.5 < X < -16.0 and -26.5 < Y < -19.0)


rocks = bmesh.new()                                                               # crags of rock standing out of the cliffs
placed = 0
for _ in range(4000):
    if placed >= 70:
        break
    X, Y = rng.uniform(-42.0, 42.0), rng.uniform(-40.0, 38.0)
    if not on_cliffs(X, Y) or lean(X, Y) < 0.8 or not off_stairs(X, Y, 4.5) or PL.r(X, Y) > PL.reach - 4.0:
        continue
    rx, ry, rz = rng.uniform(1.2, 2.6), rng.uniform(1.0, 2.0), rng.uniform(0.9, 2.0)
    turn = Matrix.Rotation(rng.uniform(0.0, 2 * math.pi), 3, 'Z')
    z = H(X, Y) - rz * 0.25
    geom = bmesh.ops.create_icosphere(rocks, subdivisions=1, radius=1.0)
    for v in geom['verts']:
        j = rng.uniform(0.78, 1.18)
        q = turn @ Vector((v.co.x * rx * j, v.co.y * ry * j, v.co.z * rz * j))
        v.co = PL.p(X + q.x, Y + q.y, z + q.z)
    placed += 1
finish('outcrops', rocks, M['brRock'], smooth_sides=False)


def at_side(X, Y):
    """Away from the crag's face towards the camera, so nothing grown there hides the castle."""
    along, lateral = X * 0.53 + Y * 0.848, X * 0.848 - Y * 0.53
    return along > 4.0 or lateral < -21.0 or lateral > 23.0


shrubs = []
for _ in range(5000):
    if len(shrubs) >= 110:
        break
    X, Y = rng.uniform(-42.0, 42.0), rng.uniform(-40.0, 38.0)
    if not on_cliffs(X, Y) or lean(X, Y) > 0.45 or not at_side(X, Y) or PL.r(X, Y) > PL.reach - 3.0:
        continue
    r = rng.uniform(0.6, 1.3)
    shrubs.append((PL.p(X, Y, H(X, Y) + r * 0.45), r * S, rng.uniform(0.7, 0.9)))
blob_cloud('ledgeShrubs', M['brShrub'], shrubs, subdivisions=1)

firs = []
for _ in range(3000):                                                              # small firs on the side ledges
    X, Y = rng.uniform(-42.0, 42.0), rng.uniform(-40.0, 38.0)
    h = rng.uniform(5.0, 8.0)
    r = h * rng.uniform(0.25, 0.3)
    if not on_cliffs(X, Y) or lean(X, Y) > 0.4 or not at_side(X, Y) or PL.r(X, Y) > PL.reach - r - 1.0:
        continue
    if any(math.hypot(X - fx, Y - fy) < 0.9 * (r + fr) for fx, fy, _, _, fr in firs):
        continue
    if len(firs) < 26:
        firs.append((X, Y, H(X, Y), h, r))
for _ in range(6000):
    X, Y = rng.uniform(-48.0, 48.0), rng.uniform(-52.0, 44.0)
    h = rng.uniform(8.0, 13.0)
    r = h * rng.uniform(0.24, 0.29)
    if PL.r(X, Y) > PL.reach - r - 1.0 or path_dist(X, Y) < r + 1.5:
        continue
    if out_of_top(X, Y) < cliff_width(X, Y) + 3.0 + r or not off_stairs(X, Y, 5.0):
        continue
    along, lateral = X * 0.53 + Y * 0.848, X * 0.848 - Y * 0.53
    if along < -24.0 and -30.0 < lateral < 28.0:
        continue
    if any(math.hypot(X - fx, Y - fy) < 0.85 * (r + fr) for fx, fy, _, _, fr in firs):
        continue
    firs.append((X, Y, H(X, Y), h, r))
cones, trunks = bmesh.new(), bmesh.new()
for X, Y, z, h, r in firs:
    c = PL.p(X, Y, z)
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=7, radius1=0.045 * h * S, radius2=0.03 * h * S, depth=0.3 * h * S,
                          matrix=Matrix.Translation(c + Vector((0.0, 0.0, 0.15 * h * S))))
    for z0, rr, hh in ((0.14, 1.0, 0.4), (0.34, 0.8, 0.36), (0.53, 0.6, 0.32), (0.7, 0.4, 0.3)):
        bmesh.ops.create_cone(cones, cap_ends=True, cap_tris=False, segments=10, radius1=r * rr * S, radius2=0.0, depth=h * hh * S,
                              matrix=Matrix.Translation(c + Vector((0.0, 0.0, (z0 + hh / 2) * h * S))))
finish('firs', cones, M['brFir'], smooth_all=True)
finish('firTrunks', trunks, M['trunk'], smooth_sides=False)
for k, (X, Y) in enumerate(((-12.0, -45.0), (4.0, -51.5), (-3.0, -49.5), (14.0, -44.5))):
    if PL.r(X, Y) < PL.reach - 4.0:
        c = PL.p(X, Y, H(X, Y))
        tree(f'broadleaf{k}', c.x, c.y, h=6.5 * S, r=2.8 * S, mat='leaf', z=c.z)

# ------------------------------------------------------------------ people: on the path, the stairs, the landing and the gallery
spots = [(x, y, H(x, y)) for x, y in ((-2.6, -40.8), (2.2, -44.6), (6.8, -47.1), (-4.0, -39.6))]
for t, q in ((0.28, 0.4), (0.55, -0.5), (0.8, 0.3)):
    spots.append((SA[0] + SU[0] * SL * t + SQ[0] * q, SA[1] + SU[1] * SL * t + SQ[1] * q, stair_z(t)))
spots += [(-21.8, -22.6, ROCK + 0.12), (-19.6, -21.4, ROCK + 0.12), (-10.5, FY0 - 0.9, GZ), (-6.0, FY0 - 0.8, GZ)]
K.people(spots, PL.people_scale(), seed=1377)
K.build({'render': M['brRender'], 'patch': M['brPatch'], 'base': M['brBase'], 'stone': M['brStone'], 'quoin': M['brQuoin'], 'step': M['brStep'],
         'roof': M['brRoof'], 'wood': M['brWood'], 'timber': M['brTimber'], 'door': M['brDoor'], 'shade': M['brShade'], 'glass': M['brGlass'],
         'iron': M['brIron']})
render('bran-castle')

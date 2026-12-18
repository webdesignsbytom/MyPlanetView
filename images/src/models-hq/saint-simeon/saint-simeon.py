# The Church of Saint Simeon Stylites (Qal'at Sim'an) in the high-quality look (hq.py, parts.py), laid out in
# metres: the great church of the 480s in the Dead Cities of northern Syria, roofless, of pale grey limestone.
# In the middle the octagon of tall round arches round the stump of the saint's pillar on its stepped base,
# the four arches to the basilicas and the four small apses between them; four basilicas in a cross, each
# with its nave between two arcades of columns and its aisles, the outer walls with their windows broken off
# unevenly; the south front's three arched doorways under their gable; the east basilica's three apses, the
# middle one ringed outside by two tiers of little columns. The arms are drawn shorter than they are. The
# rocky hilltop, fallen blocks, olive trees and visitors.
# Run: blender -b --factory-startup -P saint-simeon.py -- saint-simeon-1024.png 1024 saint-simeon.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(top='grass')
rng = random.Random(475)
PL = Plan(0.0365, origin=(2.5, 0.0))
S = PL.S
M['ssStone'] = cavity(ashlar('ssStone', '#d8d1c0', '#e3ddcf', '#c9c1ae', 1.5, 0.6, S, rough=0.86), 0.03, 0.45)
M['ssStone2'] = cavity(ashlar('ssStone2', '#cdc5b2', '#dad3c3', '#bdb4a0', 1.3, 0.55, S, rough=0.86), 0.03, 0.45)
M['ssTrim'] = cavity(material('ssTrim', '#e4dece', 0.82, vary='#d6cfbd', vary_scale=18, bump=0.25, bump_scale=200), 0.03, 0.45)
M['ssFloor'] = cavity(ashlar('ssFloor', '#c9c1ad', '#d6cfbe', '#bbb29d', 1.6, 1.6, S, rough=0.85), 0.03, 0.45)
M['ssRock'] = material('ssRock', '#b5ad9c', 0.9, vary='#a29a89', vary_scale=8, bump=0.5, bump_scale=80)
M['ssGrass'] = material('ssGrass', '#a8a873', 0.9, vary='#989a66', vary_scale=6, bump=0.2, bump_scale=420)
M['ssOlive'] = material('ssOlive', '#7d8c5e', 0.85, vary='#6c7b50', vary_scale=14, bump=0.4, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['ssGrass']
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def sector(cx, cy, r0, r1, a0, a1, n=24):
    outer = [(cx + r1 * math.cos(a0 + (a1 - a0) * k / n), cy + r1 * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inner = [(cx + r0 * math.cos(a1 - (a1 - a0) * k / n), cy + r0 * math.sin(a1 - (a1 - a0) * k / n)) for k in range(n + 1)]
    return outer + inner


def spandrel(x, y, nx, ny, w, spring, top, thick):
    """The wall over a round arch w wide, on a line through (x, y) whose normal is (nx, ny)."""
    arc = [(-w / 2 * math.cos(math.pi * k / 16), spring + w / 2 * math.sin(math.pi * k / 16)) for k in range(17)]
    K.relief('stone', x, y, nx, ny, -thick / 2, thick / 2, arc + [(w / 2, top), (-w / 2, top)])
    K.relief('trim', x, y, nx, ny, -thick / 2 - 0.15, thick / 2 + 0.15, [(u, spring - w / 2 + v) for u, v in Kit.arch_band(w + 0.9, w + 0.45, w, w, 'round')])


def broken_wall(ax, ay, bx, by, t, z0, lo, hi, role='stone', step=3.0):
    """A wall from a to b, t thick, its top broken into stretches of different heights."""
    length = math.hypot(bx - ax, by - ay)
    n = max(1, int(length / step))
    a = math.atan2(by - ay, bx - ax)
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        cx, cy = ax + (bx - ax) * (t0 + t1) / 2, ay + (by - ay) * (t0 + t1) / 2
        K.turned_box(role, cx, cy, length / n + 0.02, t, z0, rng.uniform(lo, hi) + 0.011 * (k % 2), a)


# ------------------------------------------------------------------ the octagon round the pillar
RI = 12.0                                         # to the middle of its faces
RV = RI / math.cos(math.pi / 8)                   # to its corners
OH = 14.5
SIDE = 2 * RI * math.tan(math.pi / 8)
for k in range(8):
    a = k * math.pi / 4                                                                           # the faces' normals: 0 east, 90 north ...
    c, s_ = math.cos(a), math.sin(a)
    av = a + math.pi / 8
    px, py = RV * math.cos(av), RV * math.sin(av)
    K.turned_box('stone2', px, py, 2.6, 2.6, -0.2, OH + rng.uniform(-0.6, 0.6), av)               # the corner piers
    K.turned_box('trim', px, py, 3.0, 3.0, 7.6, 8.1, av)
    fx, fy = RI * c, RI * s_
    spandrel(fx, fy, c, s_, SIDE - 2.6, 8.1, OH - rng.uniform(0.0, 1.4), 1.6)
    if k % 2:                                                                                     # the small apses on the diagonal faces
        K.solid('stone', sector(fx + c * 0.6, fy + s_ * 0.6, 3.0, 3.9, a - math.pi / 2, a + math.pi / 2), -0.2, 9.0 + rng.uniform(-1.0, 0.5))
        for j in (-1, 1):
            b = a + j * 0.6
            K.opening('dark', fx + c * 0.6 + 3.9 * math.cos(b), fy + s_ * 0.6 + 3.9 * math.sin(b), 3.0, 0.8, 2.2, math.cos(b), math.sin(b), 'round', 0.3)
K.solid('floor', [(RV * math.cos(math.pi / 8 + k * math.pi / 4), RV * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], -0.1, 0.06)
K.box('trim', -3.6, -3.6, 3.6, 3.6, 0.0, 0.6)                                                      # the pillar's stepped base and its stump
K.box('trim', -2.7, -2.7, 2.7, 2.7, 0.55, 1.15)
K.box('stone2', -1.6, -1.6, 1.6, 1.6, 1.1, 2.3)
for k, (x, y, z, r) in enumerate(((0.0, 0.0, 2.6, 1.05), (0.15, -0.1, 3.5, 0.9), (-0.1, 0.1, 4.2, 0.65))):
    K.blob('stone2', x, y, z, r, 1.15)

# ------------------------------------------------------------------ the four basilicas
NAVE, AISLE, L = 4.9, 6.3, 21.0                   # half the nave's width, the aisles' width, the arms' length
for k in range(4):
    a = k * math.pi / 2
    c, s_ = math.cos(a), math.sin(a)
    tx, ty = -s_, c

    def at(along, across):
        return RI * c + c * along + tx * across, RI * s_ + s_ * along + ty * across
    W = NAVE + AISLE
    # the floor
    K.solid('floor', [at(0.0, -W), at(L, -W), at(L, W), at(0.0, W)], -0.1, 0.06)
    # the outer walls, broken off unevenly, with their windows
    for side in (-1, 1):
        (ax, ay), (bx, by) = at(-0.5, side * W), at(L, side * W)
        broken_wall(ax, ay, bx, by, 1.1, -0.2, 6.5, 9.5)
        for j in range(5):
            x, y = at(2.5 + j * 4.0, side * (W + 0.55))
            K.opening('dark', x, y, 4.2, 1.0, 2.2, tx * side, ty * side, 'round', 0.4)
            if j % 2:
                K.opening('dark', x, y, 1.2, 0.8, 1.6, tx * side, ty * side, 'round', 0.4)
    # the arcades between nave and aisles: columns, arches and the wall broken over them
    for side in (-1, 1):
        n = 5
        for j in range(n + 1):
            x, y = at(1.6 + j * (L - 3.2) / n, side * NAVE)
            column(f'col{k}{side}{j}', M['ssTrim'], *PL.xy(x, y), PL.p(0, 0, 0.0).z, 5.2 * S, 0.38 * S, cap_mat=M['ssTrim'], segs=14)
        for j in range(n):
            if (k + j + (side > 0)) % 4 == 3:
                continue
            x, y = at(1.6 + (j + 0.5) * (L - 3.2) / n, side * NAVE)
            w = (L - 3.2) / n - 0.8
            spandrel(x, y, tx, ty, w, 5.4, 5.4 + w / 2 + rng.uniform(0.8, 2.4), 0.7)
    # the end wall
    if k == 0:                                                                                    # the east basilica's three apses
        ex, ey = at(L, 0.0)
        K.solid('stone', sector(ex, ey, 3.9, 4.8, a - math.pi / 2, a + math.pi / 2, 28), -0.2, 10.2)
        K.solid('trim', sector(ex, ey, 4.75, 5.2, a - math.pi / 2, a + math.pi / 2, 28), 5.0, 5.4)
        K.solid('trim', sector(ex, ey, 4.75, 5.2, a - math.pi / 2, a + math.pi / 2, 28), 9.7, 10.2)
        K.solid('trim', sector(ex, ey, 4.75, 5.3, a - math.pi / 2, a + math.pi / 2, 28), -0.2, 0.9)
        for j in range(9):                                                                        # the two tiers of little columns round it
            b = a - math.pi / 2 + math.pi * (j + 0.5) / 9
            px, py = ex + 5.05 * math.cos(b), ey + 5.05 * math.sin(b)
            column(f'apseColLow{j}', M['ssTrim'], *PL.xy(px, py), PL.p(0, 0, 0.9).z, 4.1 * S, 0.16 * S, segs=10)
            column(f'apseColHigh{j}', M['ssTrim'], *PL.xy(px, py), PL.p(0, 0, 5.4).z, 4.3 * S, 0.14 * S, segs=10)
            if j % 2 == 0:
                K.opening('dark', ex + 4.8 * math.cos(b + 0.17), ey + 4.8 * math.sin(b + 0.17), 6.4, 0.8, 2.0, math.cos(b + 0.17), math.sin(b + 0.17), 'round', 0.3)
        for side in (-1, 1):
            sx, sy = at(L, side * (NAVE + AISLE / 2))
            K.solid('stone', sector(sx, sy, 1.9, 2.6, a - math.pi / 2, a + math.pi / 2, 16), -0.2, 7.4 + side * 0.4)
        for (u0, u1) in ((-W, -NAVE - AISLE / 2 - 2.6), (-NAVE - AISLE / 2 + 2.6, -4.8), (4.8, NAVE + AISLE / 2 - 2.6), (NAVE + AISLE / 2 + 2.6, W)):
            (ax, ay), (bx, by) = at(L, u0), at(L, u1)
            broken_wall(ax, ay, bx, by, 1.1, -0.2, 7.0, 9.5, step=2.0)
    elif k == 3:                                                                                  # the south front: three arched doorways under a gable
        (ax, ay), (bx, by) = at(L, -W), at(L, W)
        K.turned_box('stone', (ax + bx) / 2, (ay + by) / 2, 1.2, 2 * W + 1.35, -0.2, 9.5, a)
        fx, fy = at(L + 0.6, 0.0)
        for u, w, h in ((-6.4, 3.6, 6.2), (0.0, 4.6, 7.4), (6.4, 3.6, 6.2)):
            x, y = at(L + 0.6, u)
            K.opening('dark', x, y, 0.0, w, h, c, s_, 'round', 0.5)
            K.relief('trim', x, y, c, s_, -0.2, 0.35, [(uu, v) for uu, v in Kit.arch_band(w + 1.0, h + 0.5, w, h, 'round')])
            for j in (-1, 1):
                px, py = at(L + 1.0, u + j * (w / 2 + 0.7))
                column(f'portalCol{u:.0f}{j}', M['ssTrim'], *PL.xy(px, py), PL.p(0, 0, 0.0).z, (h - w / 2) * S, 0.3 * S, segs=12)
        K.relief('trim', fx, fy, c, s_, -0.2, 0.5, [(-W - 0.6, 9.3), (W + 0.6, 9.3), (W + 0.6, 9.9), (-W - 0.6, 9.9)])
        K.relief('stone', fx, fy, c, s_, -0.3, 0.3, [(-NAVE - 0.5, 9.8), (NAVE + 0.5, 9.8), (0.0, 13.6)])
        K.relief('trim', fx, fy, c, s_, -0.3, 0.45, [(-NAVE - 0.9, 9.8), (NAVE + 0.9, 9.8), (NAVE + 0.9, 10.1), (0.0, 14.0), (-NAVE - 0.9, 10.1)])
        K.relief('dark', fx, fy, c, s_, -0.1, 0.33, [(-0.9, 10.6), (0.9, 10.6), (0.9, 11.9), (-0.9, 11.9)])
    else:
        (ax, ay), (bx, by) = at(L, -W), at(L, W)
        broken_wall(ax, ay, bx, by, 1.1, -0.2, 6.0, 10.5, step=3.5)
        x, y = at(L + 0.55, 0.0)
        K.opening('dark', x, y, 0.0, 2.4, 4.2, c, s_, 'round', 0.4)

# ------------------------------------------------------------------ the hilltop: rock, fallen blocks, olive trees, people
for k in range(60):
    x, y = rng.uniform(-40.0, 44.0), rng.uniform(-40.0, 40.0)
    if PL.r(x, y) > PL.reach - 2.0:
        continue
    inside = (abs(y) < NAVE + AISLE + 1.5 and -35.0 < x < 39.0) or (abs(x) < NAVE + AISLE + 1.5 and abs(y) < 35.0) or math.hypot(x, y) < RV + 2.5
    if inside and k % 3:
        continue
    if inside:
        K.turned_box('stone2', x, y, rng.uniform(0.8, 1.5), rng.uniform(0.5, 0.9), -0.2, rng.uniform(0.35, 0.7), rng.uniform(0, math.pi))
    else:
        K.blob('rock', x, y, 0.0, rng.uniform(0.5, 1.4), 0.5)
for k, (x, y, h, r) in enumerate(((-26.0, -20.0, 4.5, 2.2), (-27.0, 18.0, 4.5, 2.2), (26.0, 24.0, 4.2, 2.0), (-20.0, 27.0, 4.0, 2.0))):
    if PL.r(x, y) + r < PL.reach - 1.0:
        tree(f'olive{k}', *PL.xy(x, y), h=h * S, r=r * S, mat='ssOlive')
K.people([(rng.uniform(-6.0, 6.0), rng.uniform(-6.0, 6.0)) for _ in range(3)] + [(rng.uniform(15.0, 30.0), rng.uniform(-3.0, 3.0)) for _ in range(2)]
         + [(rng.uniform(-3.0, 3.0), rng.uniform(-36.0, -34.5)) for _ in range(3)], PL.people_scale(), seed=475)

K.build({'stone': M['ssStone'], 'stone2': M['ssStone2'], 'trim': M['ssTrim'], 'floor': M['ssFloor'], 'dark': M['shadow'], 'rock': M['ssRock']})

TURN = Matrix.Rotation(math.radians(-90.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('saint-simeon')

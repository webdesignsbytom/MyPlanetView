# Jodensavanne, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the ruin of the
# Beracha VeShalom synagogue (1685) in its savanna clearing, its brick walls standing at uneven heights with a
# few taller fragments, the west doorway and its steps, the stubs of the gallery's pillars, the bimah's
# platform and the ark's recess at the east end, fallen brick along the walls; in front the cemetery's tombs,
# marble slabs on brick bases and a few headstones, in grouped rows; white-sand paths; the rainforest round
# the clearing in joined masses, savanna palms at its edge; visitors.
# Run: blender -b --factory-startup -P jodensavanne.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1685)
PL = Plan(0.05, origin=(-2.0, -4.0))
S = PL.S
REACH_M = PL.reach
M['jsBrick'] = cavity(material('jsBrick', '#a5714f', 0.93, vary='#8f6a52', vary_scale=9, bump=0.45, bump_scale=150), 0.05, 0.45)
M['jsBrick2'] = cavity(material('jsBrick2', '#966449', 0.94, vary='#82604c', vary_scale=9, bump=0.5, bump_scale=150), 0.05, 0.45)
M['jsMarble'] = cavity(material('jsMarble', '#dcd9d2', 0.6, vary='#cfcbc3', vary_scale=14, bump=0.1, bump_scale=200), 0.03, 0.5)
M['jsPalm'] = material('jsPalm', '#4f7a33', 0.8, vary='#456c2e', vary_scale=20)
M['jsSand'] = material('jsSand', '#ddd5c1', 0.95, vary='#d1c8b2', vary_scale=60, bump=0.2, bump_scale=700)

SX0, SX1, SY0, SY1, WT = -17.0, 11.0, -2.0, 10.5, 0.9   # the synagogue's outer walls and their thickness
SYC = (SY0 + SY1) / 2.0


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def seg_d(px, py, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(px - ax - t * dx, py - ay - t * dy))
    return best


PATHS = [[(-26.0, -28.0), (-22.0, -14.0), (-22.0, SYC), (SX0 - 2.6, SYC)], [(-22.0, -12.0), (-4.0, -8.0), (8.0, -9.5), (14.0, -15.0)]]


# ------------------------------------------------------------------ the ground: savanna grass, white-sand paths
class Savanna(Land):
    def pick(self, z, nzv, x, y):
        xm, ym = to_m(x, y)
        if math.hypot(x, y) < RIM_IN and min(seg_d(xm, ym, p) for p in PATHS) < 1.4 + 0.3 * math.sin(xm * 0.7 + ym * 0.4):
            return ISAND
        return Land.pick(self, z, nzv, x, y)


land = Savanna(base=lambda x, y: 0.004 * mnoise.noise(Vector((x * 1.3, y * 1.3, 0.3))), grass=('#8d9b46', '#9ea653'), earth='#8a7a52', cut='#6e5f44')
ISAND = land.mat(M['jsSand'])
land.build()
K = Kit(PL)


# ------------------------------------------------------------------ the synagogue's ruined walls
def ruin_wall(x0, y0, x1, y1, lo, hi, seed, gaps=(), tall=()):
    """A brick wall from (x0, y0) to (x1, y1), its top crumbling between lo and hi metres along it in short
    blocks; gaps (t along it, width in metres) are doorways or breaches; tall (t, h) are standing fragments."""
    rr = random.Random(seed)
    L = math.hypot(x1 - x0, y1 - y0)
    a = math.atan2(y1 - y0, x1 - x0)
    n = max(2, round(L / 1.1))
    walk = rr.uniform(0.0, 1.0)
    for k in range(n):
        t = (k + 0.5) / n
        walk = max(0.0, min(1.0, walk + rr.uniform(-0.28, 0.28)))
        if any(abs(t - c) * L < w / 2 for c, w in gaps):
            continue
        h = lo + (hi - lo) * walk
        for c, th in tall:
            h = max(h, th * max(0.0, 1.0 - abs(t - c) * L / 1.8))
        K.turned_box(rr.choice(('brick', 'brick', 'brick2')), x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, L / n + 0.03, WT, -0.4, h, a)


ruin_wall(SX0, SY0 + WT / 2, SX1, SY0 + WT / 2, 1.2, 3.2, 1, gaps=((0.62, 2.6),), tall=((0.0, 5.2), (0.35, 4.4)))
ruin_wall(SX0, SY1 - WT / 2, SX1, SY1 - WT / 2, 1.4, 3.4, 2, tall=((0.55, 4.8),))
ruin_wall(SX0 + WT / 2, SY0, SX0 + WT / 2, SY1, 1.4, 3.4, 3, gaps=((0.5, 2.4),), tall=((0.1, 5.0), (0.9, 4.6)))
ruin_wall(SX1 - WT / 2, SY0, SX1 - WT / 2, SY1, 1.2, 3.0, 4, gaps=((0.5, 3.0),), tall=((1.0, 4.8),))
AY0, AY1 = SYC - 1.9, SYC + 1.9                        # the ark's recess, a squared apse on the east wall
ruin_wall(SX1 - 0.2, AY0, SX1 + 2.4, AY0, 1.0, 2.2, 5)
ruin_wall(SX1 - 0.2, AY1, SX1 + 2.4, AY1, 1.0, 2.2, 6)
ruin_wall(SX1 + 2.4 - WT / 2, AY0 - WT / 2, SX1 + 2.4 - WT / 2, AY1 + WT / 2, 1.0, 2.0, 7)
for k in range(3):                                    # the west doorway's steps
    K.box('brick2', SX0 - 0.6 - 0.75 * k, SYC - 1.6, SX0 + 0.2, SYC + 1.6, -0.4, 0.55 - 0.18 * k)
K.box('brick2', -4.6, SYC - 1.6, -0.6, SYC + 1.6, -0.4, 0.6)   # the bimah's platform
K.box('brick', -4.0, SYC - 1.0, -1.2, SYC + 1.0, 0.6, 0.85)
for x in (-11.0, -5.5, 0.0, 5.5):                     # the gallery pillars' stubs
    for y in (SY0 + 3.0, SY1 - 3.0):
        K.box(rng.choice(('brick', 'brick2')), x - 0.45, y - 0.45, x + 0.45, y + 0.45, -0.4, rng.uniform(0.6, 1.7))
for k in range(26):                                   # fallen brick along the walls' feet
    side = rng.choice(('s', 'n', 'w', 'e'))
    if side in ('s', 'n'):
        x, y = rng.uniform(SX0 + 1.0, SX1 - 1.0), (SY0 - 0.9 if side == 's' else SY1 + 0.9) + rng.uniform(-0.3, 0.3)
    else:
        x, y = (SX0 - 0.9 if side == 'w' else SX1 + 0.9) + rng.uniform(-0.3, 0.3), rng.uniform(SY0 + 1.0, SY1 - 1.0)
    if abs(x - (SX0 + (SX1 - SX0) * 0.62)) < 2.0 and side == 's' or abs(y - SYC) < 2.4 and side == 'w':
        continue
    K.blob(rng.choice(('brick', 'brick2')), x, y, 0.0, rng.uniform(0.45, 0.8), 0.45)

# ------------------------------------------------------------------ the cemetery: tombs in grouped rows
GROUPS = [(-14.0, -11.5, 2, 4), (-3.0, -16.5, 3, 4), (9.0, -19.5, 2, 3), (3.0, -26.0, 2, 4), (-12.0, -22.5, 2, 3)]
for gx, gy, rows, cols in GROUPS:
    for r in range(rows):
        for c in range(cols):
            if rng.random() < 0.12:
                continue
            x = gx + (c - (cols - 1) / 2) * 1.9 + rng.uniform(-0.15, 0.15)
            y = gy + (r - (rows - 1) / 2) * 3.0 + rng.uniform(-0.15, 0.15)
            if PL.r(x, y) > REACH_M - 2.5:
                continue
            hb = rng.uniform(0.25, 0.55)
            K.box(rng.choice(('brick', 'brick2')), x - 0.55, y - 1.05, x + 0.55, y + 1.05, -0.3, hb)
            K.box('marble', x - 0.62, y - 1.12, x + 0.62, y + 1.12, hb, hb + 0.12)
            if rng.random() < 0.25:
                K.box('marble', x - 0.5, y + 1.0, x + 0.5, y + 1.2, hb, hb + 1.0)

# ------------------------------------------------------------------ the rainforest in joined masses, savanna palms, visitors


def jungle(x, y):
    xm, ym = to_m(x, y)
    for cx, cy, r in ((-25.0, 17.0, 11.5), (13.0, 25.0, 10.0), (25.0, 4.0, 8.5)):   # three masses, savanna between
        if math.hypot(xm - cx, ym - cy) < r:
            return 1.0
    return -1.0


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.8
    return (SX0 - 3.0 - m < xm < SX1 + 4.0 + m and SY0 - 3.0 - m < ym < SY1 + 3.0 + m) or min(seg_d(xm, ym, p) for p in PATHS) < 1.8 + m


wood(land, area=jungle, kind='broadleaf', size=0.09, density=2.2, cap=260, seed=31, gaps=0.04, edge=0.18,
     colours=('#3d6a2c', '#4a7a33', '#2f5a29'), avoid=keep_clear)
for x, y, h in ((-25.0, -6.0, 9.0), (-6.0, -30.0, 8.0), (17.0, -4.0, 9.5), (20.0, -12.0, 8.5)):
    if PL.r(x, y) < REACH_M - 4.0:
        K.palm(x, y, h, name=f'jsPalm{int(x)}{int(y)}')


def drift_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.3
    return (SX0 - 1.5 - m < xm < SX1 + 3.0 + m and SY0 - 1.5 - m < ym < SY1 + 1.5 + m) or min(seg_d(xm, ym, p) for p in PATHS) < 1.6 + m


grass_drifts(land, area=None, size=0.02, density=1.6, cap=520, seed=33, colours=('#7f8e3e', '#93a04a', '#6f7f36'), avoid=drift_clear)
spots = [(-21.5, -4.0), (-21.0, -9.0), (-5.0, -6.6), (1.5, 4.0), (6.0, -12.0), (-9.0, -15.0)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1685)

K.build({'brick': M['jsBrick'], 'brick2': M['jsBrick2'], 'marble': M['jsMarble'], 'palm': M['jsPalm']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('jodensavanne')

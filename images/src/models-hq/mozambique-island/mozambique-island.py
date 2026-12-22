# Island of Mozambique in the high-quality look (hq.py, parts.py), laid out in metres (the fort drawn
# smaller than it is): the Fort of São Sebastião standing for the island, on the coral rock at its
# northern tip in the turquoise shallows of the Indian Ocean. Its square trace of weathered coral-stone
# curtains and four arrowhead bastions: the battered talus at their foot, the rounded cordon, the thick
# parapet cut with embrasures, the round sentry boxes corbelled out at the bastions' points under their
# little domes; the gate in the landward curtain in its frontispiece of pilasters, entablature, royal
# arms and pediment, the ramp up to the wall walk inside. Within: the parade ground, the great cistern
# with its well house, the fort's white church with its bell gable, the long arcaded quarters under
# tiled roofs; on the north-east bastion the little white Chapel of Nossa Senhora do Baluarte under its
# vault. The landward shore with its sand, palms and the path to the gate; two dhows under their lateen
# sails, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P mozambique-island.py -- mozambique-island-1024.png 1024 mozambique-island.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1558)
PL = Plan(0.0275, origin=(0.0, 0.0))
S = PL.S
H, G_, F, T, WT = 23.0, 7.5, 5.0, 12.0, 6.0   # the curtains' half side, where the flanks meet them, the flanks' and the points' reach, the walls' thickness
WK, PT = 8.0, 9.6                            # the wall walk and the parapet's top
FL = 0.8                                     # the rock the fort stands on, and its parade ground
WL = 0.0


def rot(p, k):
    x, y = p
    for _ in range(k % 4):
        x, y = -y, x
    return (x, y)


TEMPLATE = [(H, H - G_), (H + F, H - G_), (H + T, H + T), (H - G_, H + F), (H - G_, H)]
OUTER = [rot(p, k) for k in range(4) for p in TEMPLATE]

M['mzCoral'] = cavity(rubble('mzCoral', '#bea681', '#97856a', 0.7, 0.42, S, vary='#ae9672'), 0.03, 0.45)
M['mzPlaster'] = cavity(material('mzPlaster', '#dccdab', 0.85, vary='#c9b892', vary_scale=6, bump=0.2, bump_scale=120), 0.03, 0.45)
M['mzTrim'] = cavity(material('mzTrim', '#ece2c9', 0.7, vary='#e0d4b7', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.5)
M['mzWhite'] = cavity(material('mzWhite', '#f5f2ea', 0.7, vary='#ebe7dc', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.5)
M['mzOchre'] = cavity(material('mzOchre', '#d9a35a', 0.75, vary='#cc9550', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.5)
M['mzRoof'] = cavity(banded(material('mzRoof', '#b8603c', 0.75, vary='#a8532f', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['mzShade'] = material('mzShade', '#332b24', 0.85)
M['mzDoor'] = material('mzDoor', '#5f3b22', 0.7, vary='#50321d', vary_scale=30)
M['mzGlass'] = material('mzGlass', '#43505a', 0.3, vary='#4f5d68', vary_scale=4)
M['mzIron'] = material('mzIron', '#2e3134', 0.5, metallic=0.6)
M['mzRock'] = cavity(material('mzRock', '#9a8d78', 0.9, vary='#7f735f', vary_scale=5, bump=0.6, bump_scale=50), 0.04, 0.4)
M['mzSea'] = material('mzSea', '#1f8fae', 0.06, vary='#2a9bbb', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['mzShallow'] = material('mzShallow', '#45c3c4', 0.08, vary='#58cfcb', vary_scale=5, coat=0.8, bump=0.04, bump_scale=40)
M['mzSand'] = material('mzSand', '#eadbb4', 0.95, vary='#e0cfa4', vary_scale=40, bump=0.2, bump_scale=300)
M['mzParade'] = material('mzParade', '#c9b98e', 0.95, vary='#a9ad6a', vary_scale=14, bump=0.3, bump_scale=200)
M['mzPave'] = ashlar('mzPave', '#cfc2a3', '#ab9e81', '#c4b697', 1.0, 0.7, S)
M['mzGrass'] = material('mzGrass', '#8aa856', 0.9, vary='#7b9a4b', vary_scale=12, bump=0.3, bump_scale=200)
M['mzHull'] = cavity(material('mzHull', '#7a5434', 0.75, vary='#6a482c', vary_scale=30), 0.02, 0.5)
M['mzSail'] = material('mzSail', '#f2ebdb', 0.7, sss=0.05)


# ------------------------------------------------------------------ the ground: the sea and its shallows, the coral rock under the fort, the landward shore
def inside(x, y, poly):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def edge_dist(x, y, poly):
    best = 1e9
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - dx * t, y - ay - dy * t))
    return best


def shore(x):
    return -12.0 + 1.6 * math.sin(x / 9.0) + 0.8 * math.sin(x / 3.7 + 1.0)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def fort_d(x, y):
    """How far outside the fort's walls (0 inside)."""
    return 0.0 if inside(x, y, OUTER) else edge_dist(x, y, OUTER)


def gh(x, y):
    d = fort_d(x, y)
    rough = 0.25 * math.sin(x * 1.3 + y * 0.7) + 0.2 * math.sin(x * 0.6 - y * 1.7)
    rock = FL if d < 1.5 else FL + rough - (1.6 + rough) * min(1.0, (d - 1.5) / 3.5)
    land = 1.1 if y < shore(x) - 5.0 else 1.1 - 1.7 * (y - shore(x) + 5.0) / 5.0
    return max(rock, land, -0.6)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    h = z / S
    d = fort_d(X, Y)
    if h < WL + 0.02:
        return 1 if d < 9.0 or Y < shore(X) + 6.0 else 0
    if d == 0.0:
        return 6 if abs(X - 6.0) < 9.0 and abs(Y + 3.0) < 7.0 else 5
    if Y < shore(X) - 1.0:
        if abs(X) < 2.6 and Y > -38.0 or Y < shore(X) - 9.0 and abs(X) > 8.0:
            return 6 if abs(X) < 2.6 else 7
        return 3
    return 2 if d < 4.0 else 3


land = ground_tile(lambda x, y: max(gh(*plan_of(x, y)), WL) * S, [M['mzSea'], M['mzShallow'], M['mzRock'], M['mzSand'], M['mzCoral'], M['mzParade'], M['mzPave'],
                                                                  M['mzGrass']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the bastions and curtains: talus, cordon, parapet with embrasures
for k in range(4):
    K.solid('coral', [rot(p, k) for p in ((H - WT, H - G_), (H + F, H - G_), (H + T, H + T), (H - G_, H + F), (H - G_, H - WT), (H - WT, H - WT))], -1.0, WK)
    xs, ys = zip(*[rot(p, k) for p in ((-(H - G_), H - WT), (H - G_, H))])
    K.box('coral', min(xs), min(ys), max(xs), max(ys), -1.0, WK)
bm = K.bm('plaster')
foot = [bm.verts.new(PL.p(x, y, -1.0)) for x, y in offset_outline(OUTER, 1.5)]
top = [bm.verts.new(PL.p(x, y, 3.2)) for x, y in OUTER]
for k in range(len(OUTER)):
    j = (k + 1) % len(OUTER)
    bm.faces.new((foot[k], foot[j], top[j], top[k]))
bm.faces.new(list(reversed(foot)))
K.band('trim', OUTER, 5.9, 6.4, 0.3)                                      # the rounded cordon
K.band('trim', OUTER, 6.4, 6.55, 0.15)


def parapet_run(a, b, embrasures, dz):
    """The thick parapet along the outline from a to b (anticlockwise), cut by `embrasures` evenly spread; dz
    lifts it a hair, so where two runs cross at a corner no two faces lie on each other."""
    (ax, ay), (bx, by) = a, b
    length = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / length, (by - ay) / length
    ix, iy = -uy, ux
    ang = math.atan2(uy, ux)
    cuts = [length * (j + 0.5) / embrasures for j in range(embrasures)]
    stops = [-0.8] + [c for cut in cuts for c in (cut - 0.7, cut + 0.7)] + [length + 0.8]
    for s0, s1 in zip(stops[::2], stops[1::2]):
        m = (s0 + s1) / 2
        K.turned_box('coral', ax + ux * m + ix * 0.72, ay + uy * m + iy * 0.72, s1 - s0, 1.6, WK - 0.1, PT + dz, ang)
        K.turned_box('trim', ax + ux * m + ix * 0.72, ay + uy * m + iy * 0.72, s1 - s0 + 0.1, 1.75, PT + dz, PT + 0.22 + dz, ang)
    for cut in cuts:
        K.turned_box('trim', ax + ux * cut + ix * 0.72, ay + uy * cut + iy * 0.72, 1.4, 1.7, WK - 0.1, WK + 0.55 + dz, ang)


for k in range(len(OUTER)):
    a, b = OUTER[k], OUTER[(k + 1) % len(OUTER)]
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    parapet_run(a, b, 0 if length < 6.0 else max(1, int(length / 7.0)), 0.04 * (k % 2))

# ------------------------------------------------------------------ the sentry boxes at the bastions' points
for k in range(4):
    tx, ty = rot((H + T, H + T), k)
    d = math.hypot(tx, ty)
    cx, cy = tx * (d - 0.9) / d, ty * (d - 0.9) / d
    lathe(f'sentryCorbel{k}', M['mzTrim'], [(0.0, 0.0), (0.4 * S, 0.0), (1.1 * S, 1.2 * S), (1.55 * S, 2.0 * S), (1.55 * S, 2.3 * S), (0.0, 2.3 * S)],
          PL.p(cx, cy, WK - 2.2), segs=24)
    lathe(f'sentry{k}', M['mzPlaster'], [(1.35 * S, 0.0), (1.35 * S, 2.8 * S), (0.0, 2.8 * S)], PL.p(cx, cy, WK), segs=24)
    lathe(f'sentryCornice{k}', M['mzTrim'], [(1.6 * S, 0.0), (1.6 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(cx, cy, WK + 2.75), segs=24)
    lathe(f'sentryDome{k}', M['mzTrim'], [(1.45 * S, 0.0), (1.3 * S, 0.5 * S), (0.75 * S, 1.2 * S), (0.18 * S, 1.6 * S), (0.0, 1.65 * S)], PL.p(cx, cy, WK + 3.05),
          segs=24, smooth=True)
    lathe(f'sentryFinial{k}', M['mzTrim'], [(0.0, 0.0), (0.25 * S, 0.2 * S), (0.0, 0.7 * S)], PL.p(cx, cy, WK + 4.6), segs=12, smooth=True)
    for j in range(3):
        a = math.atan2(ty, tx) + (j - 1) * 0.9
        K.opening('shade', cx + 1.35 * math.cos(a), cy + 1.35 * math.sin(a), WK + 1.0, 0.25, 1.1, math.cos(a), math.sin(a), 'rect', 0.2)

# ------------------------------------------------------------------ the gate in the landward curtain, its frontispiece; the ramp inside
GY, GZ = -H - 1.8, 1.1                                                   # the frontispiece stands out over the talus
K.box('plaster', -4.8, GY, 4.8, -H + 0.5, -1.0, PT - 0.2)
K.portal(0.0, GY, GZ, 3.2, 4.6, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='coral', door='door', step=0.4)
for x in (-3.6, 3.6):
    K.relief('trim', x, GY, 0.0, -1.0, -0.2, 0.45, [(-0.5, GZ), (0.5, GZ), (0.5, GZ + 6.2), (-0.5, GZ + 6.2)])
K.relief('trim', 0.0, GY, 0.0, -1.0, -0.2, 0.55, [(-4.5, GZ + 6.2), (4.5, GZ + 6.2), (4.5, GZ + 6.9), (-4.5, GZ + 6.9)])
K.relief('trim', 0.0, GY, 0.0, -1.0, -0.2, 0.4, [(-1.0, GZ + 6.9), (1.0, GZ + 6.9), (1.0, GZ + 8.0), (0.0, GZ + 8.5), (-1.0, GZ + 8.0)])   # the royal arms
K.relief('plaster', 0.0, GY, 0.0, -1.0, -0.2, 0.5, [(-0.55, GZ + 7.1), (0.55, GZ + 7.1), (0.55, GZ + 7.9), (0.0, GZ + 8.2), (-0.55, GZ + 7.9)])
K.relief('trim', 0.0, GY, 0.0, -1.0, -0.2, 0.45, [(-5.0, PT - 0.25), (5.0, PT - 0.25), (5.0, PT + 0.1), (0.0, PT + 1.7), (-5.0, PT + 0.1)])
K.prism_y('coral', -H + WT - 0.1, -H + WT + 3.5, [(-15.0, FL - 0.2), (-4.0, FL - 0.2), (-4.0, WK - 0.15)])
K.prism_y('coral', -H + WT + 3.3, -H + WT + 3.6, [(-15.0, FL - 0.2), (-4.0, WK - 0.15), (-4.0, WK + 0.8), (-15.0, FL + 0.9)])

# ------------------------------------------------------------------ within: the cistern and its well house, the church, the quarters
K.box('plaster', -1.0, -8.0, 13.0, 2.0, FL - 0.2, FL + 1.3)               # the great cistern
K.box('trim', -1.3, -8.3, 13.3, 2.3, FL + 1.3, FL + 1.55)
for x, y in ((1.5, -5.5), (10.5, -0.5)):
    K.box('plaster', x - 1.2, y - 1.2, x + 1.2, y + 1.2, FL + 1.5, FL + 2.4)
    K.opening('shade', x, y - 1.2, FL + 1.6, 0.9, 0.6, 0.0, -1.0, 'round', 0.2)
WX, WY = 6.0, -3.0
for dx, dy in ((-1.6, -1.6), (1.6, -1.6), (1.6, 1.6), (-1.6, 1.6)):
    K.box('white', WX + dx - 0.25, WY + dy - 0.25, WX + dx + 0.25, WY + dy + 0.25, FL + 1.5, FL + 4.4)
K.hip('roof', WX - 1.9, WY - 1.9, WX + 1.9, WY + 1.9, FL + 4.4, 1.6, over=0.5)

CX0, CX1, CY0, CY1 = -14.0, -3.0, 3.0, 13.0                               # the church, its front to the south
K.box('white', CX0, CY0, CX1, CY1, FL - 0.2, FL + 7.5)
CH_OUT = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
K.band('ochre', CH_OUT, FL - 0.2, FL + 0.8, 0.2)
K.cornice('ochre', CH_OUT, FL + 7.5, out=0.4, h=0.5)
K.prism_y('roof', CY0 - 0.4, CY1 + 0.4, coursed_profile(CX0 - 0.7, CX1 + 0.7, FL + 7.4, (CX0 + CX1) / 2, FL + 10.5, 7))
K.relief('white', (CX0 + CX1) / 2, CY0, 0.0, -1.0, -0.3, 0.35, [(-5.6, FL + 7.4), (5.6, FL + 7.4), (0.0, FL + 10.6)])
K.relief('ochre', (CX0 + CX1) / 2, CY0, 0.0, -1.0, -0.3, 0.5, [(-6.0, FL + 7.3), (6.0, FL + 7.3), (6.0, FL + 7.6), (0.0, FL + 10.9), (-6.0, FL + 7.6)])
for x in (CX0 + 0.3, CX1 - 0.3):
    K.relief('ochre', x, CY0, 0.0, -1.0, -0.2, 0.3, [(-0.4, FL), (0.4, FL), (0.4, FL + 7.4), (-0.4, FL + 7.4)])
K.portal((CX0 + CX1) / 2, CY0, FL, 2.0, 3.6, 0.0, -1.0, orders=1, shape='round', frame='ochre', inner='white', door='door', step=0.4)
K.window((CX0 + CX1) / 2, CY0, FL + 5.0, 1.2, 1.2, 0.0, -1.0, shape='round', frame='ochre', glass='glass', sill=False, bars=False)
BG = (CX0 + CX1) / 2
K.box('white', BG - 1.6, CY0 - 0.1, BG + 1.6, CY0 + 0.7, FL + 10.2, FL + 13.4)     # the bell gable
K.opening('shade', BG, CY0 - 0.1, FL + 10.8, 1.3, 2.0, 0.0, -1.0, 'round', 0.3)
K.relief('ochre', BG, CY0 - 0.1, 0.0, -1.0, -0.3, 0.3, [(-1.9, FL + 13.3), (1.9, FL + 13.3), (0.0, FL + 14.6)])
for y in (5.5, 8.0, 10.5):
    K.window(CX0, y, FL + 2.2, 1.1, 2.4, -1.0, 0.0, shape='round', frame='ochre', glass='glass', sill=True, bars=False)

QY0, QY1 = 11.0, 16.6                                                     # the quarters along the north curtain
K.box('white', -1.0, QY0, 15.5, QY1, FL - 0.2, FL + 4.4)
K.band('ochre', [(-1.0, QY0), (15.5, QY0), (15.5, QY1), (-1.0, QY1)], FL + 4.1, FL + 4.4, 0.2)
K.prism_x('roof', -1.4, 15.9, coursed_profile(QY0 - 2.4, QY1 + 0.5, FL + 4.3, (QY0 + QY1) / 2 - 1.0, FL + 6.9, 6))
for k in range(7):
    x = -0.2 + 15.0 * (k + 0.5) / 7
    K.opening('shade', x, QY0 - 1.8, FL, 1.4, 2.6, 0.0, -1.0, 'round', 0.3)
for k in range(8):
    x = -0.4 + 15.3 * k / 7
    K.box('white', x - 0.3, QY0 - 2.2, x + 0.3, QY0 - 1.6, FL - 0.2, FL + 4.4)
K.box('white', -1.0, QY0 - 2.2, 15.5, QY0 - 1.6, FL + 3.0, FL + 4.4)

# ------------------------------------------------------------------ the Chapel of Nossa Senhora do Baluarte on the north-east bastion
PX, PY = 22.5, 22.5
PA = math.radians(45.0)
cos_, sin_ = math.cos(PA), math.sin(PA)


def chapel_pt(u, v):
    return (PX + u * cos_ - v * sin_, PY + u * sin_ + v * cos_)


CL = [chapel_pt(u, v) for u, v in ((-5.0, -2.4), (5.0, -2.4), (5.0, 2.4), (-5.0, 2.4))]
K.solid('white', CL, WK - 0.2, WK + 4.2)
K.band('ochre', CL, WK - 0.2, WK + 0.5, 0.15)
K.band('ochre', CL, WK + 3.9, WK + 4.2, 0.2)
bm = K.bm('white')
ring = []
for u in (-5.3, 5.3):
    ring.append([bm.verts.new(PL.p(*chapel_pt(u, 2.7 * math.cos(math.pi * j / 10)), WK + 4.1 + 1.7 * math.sin(math.pi * j / 10))) for j in range(11)])
add_prism(bm, ring[0], ring[1])
for s in (-1, 1):
    for u in (-2.6, 0.0, 2.6):
        x, y = chapel_pt(u, s * 2.4)
        K.buttress(x, y, -sin_ * s, cos_ * s, 0.8, 0.7, WK + 3.8, steps=2, role='white', z0=WK - 0.2)
fx, fy = chapel_pt(-5.0, 0.0)
K.portal(fx, fy, WK, 1.4, 2.6, -cos_, -sin_, orders=2, shape='pointed', frame='ochre', inner='white', door='door', step=0.3)
bx, by = chapel_pt(-5.2, 0.0)
K.side_prism('white', bx, by, -cos_, -sin_, 2.0, [(-0.5, WK + 5.6), (0.3, WK + 5.6), (0.3, WK + 8.0), (-0.5, WK + 8.0)])
K.opening('shade', bx, by, WK + 6.1, 1.0, 1.5, -cos_, -sin_, 'round', 0.9)
K.side_prism('ochre', bx, by, -cos_, -sin_, 2.4, [(-0.6, WK + 8.0), (0.4, WK + 8.0), (0.4, WK + 8.25), (-0.6, WK + 8.25)])

# ------------------------------------------------------------------ the shore: palms, dhows, people
for k, (x, y) in enumerate(((-44.0, -18.0), (-40.0, -30.0), (-24.0, -44.0), (-12.0, -48.0), (12.0, -48.0), (24.0, -44.0), (40.0, -30.0), (44.0, -18.0))):
    if PL.r(x, y) < PL.reach - 4.0:
        K.palm(x, y, rng.uniform(11.0, 13.0), z=1.1, name=f'palm{k}')


def dhow(name, x, y, heading, size):
    m = Matrix.Translation(PL.p(x, y, WL)) @ Matrix.Rotation(heading, 4, 'Z')
    hull = [(-1.0, 0.0), (-0.75, -0.24), (0.6, -0.24), (1.0, 0.0), (0.6, 0.24), (-0.75, 0.24)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(m @ Vector((u * size * S, v * size * S * 0.7, -0.3 * S))) for u, v in hull],
              [bm.verts.new(m @ Vector((u * size * S, v * size * S, 1.0 * S))) for u, v in hull])
    finish(name + 'Hull', bm, M['mzHull'], smooth_sides=False)
    cylinder(name + 'Mast', M['mzHull'], 0.1 * S, size * 0.8 * S, m @ Vector((0.15 * size * S, 0.0, 1.0 * S)), segs=6)
    tri = [(-0.85 * size, 1.4), (0.75 * size, size * 1.05), (0.25 * size, 1.4)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(m @ Vector((u * S, -0.04 * S, z * S))) for u, z in tri], [bm.verts.new(m @ Vector((u * S, 0.04 * S, z * S))) for u, z in tri])
    finish(name + 'Sail', bm, M['mzSail'], smooth_sides=False)


dhow('dhowA', -40.0, 12.0, math.radians(110.0), 7.0)
dhow('dhowB', 42.0, 6.0, math.radians(250.0), 6.0)
spots = [(rng.uniform(-2.0, 2.0), rng.uniform(-38.0, -27.0), 1.1) for _ in range(4)] + [(rng.uniform(-22.0, 22.0), rng.uniform(-44.0, -38.0), 1.1) for _ in range(8)]
spots += [(x, y, FL) for x, y in ((-2.0, -12.0), (3.0, 6.0), (-8.0, -1.0), (14.0, 6.0))] + [(x, y, WK) for x, y in ((-20.0, -10.0), (10.0, -20.0), (26.0, 24.0))]
K.people(spots, PL.people_scale(), seed=1558)
K.build({'coral': M['mzCoral'], 'plaster': M['mzPlaster'], 'trim': M['mzTrim'], 'white': M['mzWhite'], 'ochre': M['mzOchre'], 'roof': M['mzRoof'],
         'shade': M['mzShade'], 'dark': M['mzShade'], 'door': M['mzDoor'], 'glass': M['mzGlass'], 'iron': M['mzIron'], 'palm': M['leaf']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('mozambique-island')

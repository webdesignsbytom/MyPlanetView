# Umm er-Rasas (Kastron Mefa'a), Jordan, in the high-quality look (hq.py, parts.py), laid out in metres:
# the stylite tower standing for the site. The slender square tower of pale limestone ashlar, some fifteen
# metres high with no stair inside: its plinth, the string courses dividing its stages, the slit windows,
# the little chamber at the top where the stylite lived with a round-headed window to each side, the cross
# carved on its south face; at its foot the ruins of the small church and the courtyard beside it, the
# broken walls of rubble, two of the church's transverse arches still standing, its apse, the cistern's
# mouth, fallen blocks; the stony desert round about, dry scrub, people. The walled camp and its
# churches to the south, with the mosaics under their modern roof, are left out.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P umm-er-rasas.py -- umm-er-rasas-1024.png 1024 umm-er-rasas.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5308)
PL = Plan(0.075, origin=(3.0, 1.0))
S = PL.S
M['urAshlar'] = masonry('urAshlar', '#dccaa4', '#b9a682', scale=48, rough=0.85, vary='#d1bd95')
M['urRubble'] = masonry('urRubble', '#cdb990', '#a89670', scale=70, rough=0.9, vary='#c0ab80')
M['urTrim'] = material('urTrim', '#e6d6b4', 0.8, vary='#dccaa6', vary_scale=20, bump=0.2, bump_scale=200)
M['urDesert'] = material('urDesert', '#d6be92', 0.93, vary='#c9af82', vary_scale=14, bump=0.45, bump_scale=260)
M['urStony'] = material('urStony', '#c2ab80', 0.93, vary='#b39c72', vary_scale=30, bump=0.7, bump_scale=420)
M['urFloor'] = material('urFloor', '#d8c7a2', 0.9, vary='#cdbb94', vary_scale=10, bump=0.3, bump_scale=300)
M['urScrub'] = material('urScrub', '#8a9060', 0.9, vary='#7c8354', vary_scale=8, bump=0.4, bump_scale=90)
Z0 = 0.1

CX0, CX1, CY0, CY1 = -11.0, 11.0, -8.0, 10.0     # the courtyard and church's enclosure


def g(x, y):
    """Metres over the base: the desert's gentle swell, level inside the enclosure."""
    if CX0 - 1.0 < x < CX1 + 1.0 and CY0 - 1.0 < y < CY1 + 1.0:
        return Z0
    return Z0 + 0.35 * math.sin(x * 0.11 + 0.7) * math.sin(y * 0.09 - 0.3) + 0.2 * math.sin(x * 0.27 + y * 0.19)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if CX0 < mx < CX1 and CY0 < my < CY1:
        return 2
    return 0


land = ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M['urDesert'], M['urStony'], M['urFloor']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the tower: plinth, stages, slit windows, the chamber at the top, the cross
TX, TY, TW = -4.0, -3.0, 3.2               # its middle, its width
H2 = TW / 2
ZC, ZT = Z0 + 13.8, Z0 + 16.6              # the chamber's floor, the top
K.box('ashlar', TX - H2 - 0.5, TY - H2 - 0.5, TX + H2 + 0.5, TY + H2 + 0.5, Z0 - 0.3, Z0 + 0.6)
K.box('ashlar', TX - H2 - 0.25, TY - H2 - 0.25, TX + H2 + 0.25, TY + H2 + 0.25, Z0 + 0.6, Z0 + 1.1)
K.box('ashlar', TX - H2, TY - H2, TX + H2, TY + H2, Z0 + 1.1, ZT)
SQ = [(TX - H2, TY - H2), (TX + H2, TY - H2), (TX + H2, TY + H2), (TX - H2, TY + H2)]
for z in (Z0 + 5.2, Z0 + 9.6, ZC):
    K.string_course('trim', SQ, z, out=0.2, h=0.32)
K.cornice('trim', SQ, ZT, out=0.45, h=0.6)
K.box('trim', TX - H2 - 0.2, TY - H2 - 0.2, TX + H2 + 0.2, TY + H2 + 0.2, ZT, ZT + 0.25)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    fx, fy = TX + nx * H2, TY + ny * H2
    K.window(fx, fy, ZC + 0.6, 0.9, 1.5, nx, ny, shape='round', frame='trim', glass='shade', sill=True, bars=False)
    for z in (Z0 + 3.2, Z0 + 7.4, Z0 + 11.6):
        K.opening('shade', fx + (0.5 if ny else 0.0), fy + (0.5 if nx else 0.0), z, 0.32, 0.9, nx, ny, 'rect', 0.4)
# the cross carved on the south face, under the chamber
K.box('trim', TX - 0.12, TY - H2 - 0.1, TX + 0.12, TY - H2 + 0.02, ZC - 2.6, ZC - 0.7)
K.box('trim', TX - 0.6, TY - H2 - 0.1, TX + 0.6, TY - H2 + 0.02, ZC - 1.9, ZC - 1.65)

# ------------------------------------------------------------------ the enclosure and the church: broken rubble walls, the apse, two arches


def ruin(x0, y0, x1, y1, lo, hi, thick=0.9, role='rubble'):
    """A ruined wall from (x0, y0) to (x1, y1): short lengths standing to uneven broken heights."""
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(length / 1.3))
    a = math.atan2(y1 - y0, x1 - x0)
    for k in range(n):
        t = (k + 0.5) / n
        h = lo + (hi - lo) * rng.random()
        K.turned_box(role, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, length / n, thick, Z0 - 0.3, Z0 + h, a)


ruin(CX0, CY0, TX - H2 - 0.6, CY0, 0.6, 1.6)
ruin(TX + H2 + 0.6, CY0, 2.0, CY0, 0.6, 1.4)
ruin(4.5, CY0, CX1, CY0, 0.8, 2.2)
ruin(CX0, CY0, CX0, CY1, 0.5, 1.8)
ruin(CX0, CY1, CX1, CY1, 0.8, 2.6)
ruin(CX1, CY0, CX1, CY1, 1.0, 3.2)
# the church: its nave walls running east to the apse
NY0, NY1, NX0, NX1 = 1.0, 9.1, -1.0, 9.0
ruin(NX0, NY0, NX1, NY0, 1.2, 3.4, thick=1.0)
ruin(NX0, NY0, NX0, NY1, 0.8, 2.4, thick=1.0)
for k in range(9):                                              # the apse's half round, broken off
    a0, a1 = -math.pi / 2 + math.pi * k / 9, -math.pi / 2 + math.pi * (k + 1) / 9
    am = (a0 + a1) / 2
    r = (NY1 - NY0) / 2
    cx, cy = NX1 + r * 0.55 * math.cos(am), (NY0 + NY1) / 2 + r * math.sin(am)
    K.turned_box('rubble', cx, cy, 1.0, r * (a1 - a0) + 0.1, Z0 - 0.3, Z0 + 1.6 + 1.6 * rng.random(), am)
ARCH_X = (2.4, 5.8)
for k, ax in enumerate(ARCH_X):                                 # two transverse arches across the nave, on their piers
    for py in (NY0 + 0.5, NY1 - 0.5):
        K.box('ashlar', ax - 0.45, py - 0.45, ax + 0.45, py + 0.45, Z0 - 0.3, Z0 + 3.2)
        K.box('trim', ax - 0.55, py - 0.55, ax + 0.55, py + 0.55, Z0 + 3.2, Z0 + 3.5)
    r = (NY1 - NY0 - 1.0) / 2
    cy = (NY0 + NY1) / 2
    pts = [PL.p(ax, cy - r * math.cos(math.pi * j / 10), Z0 + 3.5 + r * math.sin(math.pi * j / 10)) for j in range(11)]
    for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
        bar(f'arch{k}_{j}', M['urAshlar'], p0, p1, 0.8 * S)
# the cistern's mouth in the courtyard, its well-head
K.box('trim', -9.2, 4.0, -7.4, 5.8, Z0 - 0.2, Z0 + 0.5)
K.box('shade', -8.75, 4.45, -7.85, 5.35, Z0 + 0.45, Z0 + 0.52)
# fallen blocks round the ruins, dry scrub over the desert
for k in range(26):
    while True:
        x, y = rng.uniform(-15.0, 20.0), rng.uniform(-16.0, 18.0)
        if not (CX0 - 0.5 < x < CX1 + 0.5 and CY0 - 0.5 < y < CY1 + 0.5) and math.hypot(x - 3.0, y - 1.0) < 17.0:
            break
    K.turned_box('ashlar', x, y, rng.uniform(0.6, 1.1), rng.uniform(0.4, 0.7), g(x, y) - 0.2, g(x, y) + rng.uniform(0.3, 0.55), rng.uniform(0, math.pi))
for k in range(40):
    x, y = rng.uniform(-16.0, 21.0), rng.uniform(-17.0, 19.0)
    if math.hypot(x - 3.0, y - 1.0) < 17.5 and not (CX0 - 1.0 < x < CX1 + 1.0 and CY0 - 1.0 < y < CY1 + 1.0):
        K.blob('scrub', x, y, g(x, y) + 0.15, rng.uniform(0.35, 0.6), 0.6)
K.people([(rng.uniform(-9.0, 9.0), rng.uniform(-6.5, -0.5), Z0) for _ in range(4)] + [(rng.uniform(-10.0, -6.0), rng.uniform(-13.0, -10.0), Z0) for _ in range(2)],
         PL.people_scale() * 0.72, seed=5308)
K.build({'ashlar': M['urAshlar'], 'rubble': M['urRubble'], 'trim': M['urTrim'], 'shade': M['shadow'], 'scrub': M['urScrub'], 'glass': M['shadow']})

# turned so the tower's south face, with its cross, looks to the camera
R = Matrix.Rotation(math.radians(-27.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('umm-er-rasas')

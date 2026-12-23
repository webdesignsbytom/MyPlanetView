# The Diquís stone spheres in the high-quality look (hq.py, parts.py), laid out in metres: the
# perfectly round granite and gabbro balls of Costa Rica's pre-Columbian chiefdoms as they lie at
# Finca 6, big and small. The two greatest stand on the low excavated platform with its cobbled top
# and kerb of larger river stones, another on a round cobbled pad, the rest in the grass. A path of
# flat stones leads up from the front; the thatched visitor shelter on its log posts at the front
# right with a bench under it; a toucan on a dead branch at the front left; a few coconut palms and
# banana plants round the edge of the lawn, which rises a little at the back. Visitors about.
# The ground is one piece with the base, cut straight at its edge.
# Run: blender -b --factory-startup -P stone-spheres.py -- stone-spheres-1024.png 1024 stone-spheres.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.14, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1940)

M['ssGrass'] = material('ssGrass', '#69a647', 0.95, vary='#78b452', vary_scale=4, bump=0.3, bump_scale=90)
M['ssSoil'] = material('ssSoil', '#9a7b57', 0.95, vary='#8b6d4b', vary_scale=8, bump=0.4, bump_scale=120)
M['ssGraniteA'] = material('ssGraniteA', '#8b857b', 0.55, vary='#7a746b', vary_scale=60, bump=0.15, bump_scale=600)
M['ssGraniteB'] = material('ssGraniteB', '#9d958a', 0.55, vary='#8b8378', vary_scale=60, bump=0.15, bump_scale=600)
M['ssGraniteC'] = material('ssGraniteC', '#756f67', 0.55, vary='#68625b', vary_scale=60, bump=0.15, bump_scale=600)
M['ssCobble'] = masonry('ssCobble', '#a59b8a', '#6c6457', scale=1.0 / (0.3 * S), vary='#b4ab9b')
M['ssKerb'] = material('ssKerb', '#8f877a', 0.85, vary='#7e766a', vary_scale=20, bump=0.4, bump_scale=200)
M['ssFlag'] = material('ssFlag', '#b5ad9e', 0.85, vary='#a69e8f', vary_scale=20, bump=0.3, bump_scale=200)
M['ssThatch'] = banded(material('ssThatch', '#b99b5f', 0.95, vary='#a88a50', vary_scale=30, bump=0.8, bump_scale=200), 'Z', 9.0, 0.35)
M['ssLog'] = material('ssLog', '#6e5136', 0.85, vary='#5e4430', vary_scale=30)
M['ssPalm'] = material('ssPalm', '#5f9a3c', 0.8, vary='#6ea846', vary_scale=10, bump=0.3, bump_scale=120)
M['ssBanana'] = material('ssBanana', '#7cb342', 0.7, vary='#8cc152', vary_scale=10)
M['ssBlack'] = material('ssBlack', '#1f1f22', 0.5)
M['ssBib'] = material('ssBib', '#f5d33c', 0.5)
M['ssBeak'] = material('ssBeak', '#f2a43a', 0.4)

PX0, PY0, PX1, PY1, PZ = -4.6, 0.4, 4.2, 5.0, 0.45            # the excavated platform
PAD = (-5.0, -1.6)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ground(X, Y):
    return 0.7 * sst(6.0, 11.0, Y) + 0.15 * math.sin(X / 2.5) * sst(7.0, 10.0, math.hypot(X, Y))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if PX0 - 1.0 < X < PX1 + 1.0 and PY0 - 1.0 < Y < PY1 + 1.0:
        return 1
    if math.hypot(X - PAD[0], Y - PAD[1]) < 2.0:
        return 1
    return 0


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['ssGrass'], M['ssSoil']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sphere(name, mat, x, y, z, r):
    """A stone ball, sat a little into what it rests on."""
    prof = [(r * math.sin(math.pi * k / 24) * S, (r - r * math.cos(math.pi * k / 24)) * S) for k in range(25)]
    lathe(name, mat, prof, PL.p(x, y, z - 0.04 * r), segs=56, smooth=True)


# ------------------------------------------------------------------ the platform, its kerb, the pad and the path
K.box('cobble', PX0, PY0, PX1, PY1, -0.3, PZ)
for (x0, y0, x1, y1, ux, uy) in ((PX0, PY0, PX1, PY0, 1.0, 0.0), (PX0, PY1, PX1, PY1, 1.0, 0.0), (PX0, PY0, PX0, PY1, 0.0, 1.0), (PX1, PY0, PX1, PY1, 0.0, 1.0)):
    t = 0.0
    length = math.hypot(x1 - x0, y1 - y0)
    while t < length - 0.2:
        w = min(rng.uniform(0.5, 0.9), length - t)
        cx, cy = x0 + ux * (t + w / 2), y0 + uy * (t + w / 2)
        K.turned_box('kerb', cx, cy, w - 0.06, rng.uniform(0.4, 0.55), -0.3, PZ + rng.uniform(0.02, 0.12), math.atan2(uy, ux) + rng.uniform(-0.08, 0.08))
        t += w
cylinder('pad', M['ssCobble'], 1.6 * S, 0.5 * S, PL.p(PAD[0], PAD[1], -0.3), segs=40)
for k in range(7):                                                                          # the flat stones of the path
    y = -9.4 + 1.17 * k
    x = -0.6 + 0.3 * math.sin(k * 0.9)
    K.turned_box('flag', x, y, rng.uniform(1.2, 1.5), rng.uniform(0.85, 1.0), -0.2, 0.08, rng.uniform(-0.2, 0.2))

# ------------------------------------------------------------------ the spheres
sphere('sphereGreat', M['ssGraniteA'], -2.0, 2.7, PZ, 1.3)
sphere('sphereSecond', M['ssGraniteB'], 2.0, 2.8, PZ, 0.95)
sphere('spherePad', M['ssGraniteC'], PAD[0], PAD[1], 0.2, 0.8)
sphere('sphereLawnA', M['ssGraniteB'], 2.4, -2.8, 0.0, 0.6)
sphere('sphereLawnB', M['ssGraniteA'], 5.0, -0.2, 0.0, 0.45)
sphere('sphereLawnC', M['ssGraniteC'], -2.8, -4.6, 0.0, 0.4)
sphere('sphereLawnD', M['ssGraniteA'], -5.8, 4.6, ground(-5.8, 4.6) - 0.15, 0.55)
sphere('sphereSmall', M['ssGraniteB'], 1.0, -1.0, 0.0, 0.3)

# ------------------------------------------------------------------ the visitor shelter
RX, RY = 5.8, -4.4
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        cylinder(f'post{sx}{sy}', M['ssLog'], 0.13 * S, 2.5 * S, PL.p(RX + 1.5 * sx, RY + 1.2 * sy, -0.2), segs=10)
K.box('log', RX - 1.7, RY - 1.35, RX + 1.7, RY + 1.35, 2.2, 2.4)                              # the wall plate
K.hip('thatch', RX - 1.7, RY - 1.35, RX + 1.7, RY + 1.35, 2.3, 1.9, over=0.5)
K.box('log', RX - 1.0, RY + 0.2, RX + 1.0, RY + 0.55, 0.4, 0.5)                               # the bench
for sx in (-1.0, 1.0):
    K.box('log', RX + 0.8 * sx - 0.1, RY + 0.25, RX + 0.8 * sx + 0.1, RY + 0.5, -0.1, 0.4)

# ------------------------------------------------------------------ the toucan on its branch
TX, TY = -7.0, -4.0
bar('perch', M['ssLog'], PL.p(TX - 0.3, TY + 0.2, -0.2), PL.p(TX, TY, 2.2), 0.16 * S)
bar('perchTwig', M['ssLog'], PL.p(TX, TY, 1.9), PL.p(TX + 0.9, TY - 0.2, 2.3), 0.09 * S)
TZ = 2.3
K.blob('black', TX + 0.6, TY - 0.15, TZ + 0.32, 0.24, 1.35)
K.blob('bib', TX + 0.6, TY - 0.33, TZ + 0.45, 0.14, 1.2)
K.blob('black', TX + 0.6, TY - 0.2, TZ + 0.68, 0.16, 1.0)
lathe('toucanBeak', M['ssBeak'], [(0.09 * S, 0.0), (0.06 * S, 0.25 * S), (0.0, 0.45 * S)], (0.0, 0.0, 0.0), segs=12,
      matrix=Matrix.Translation(PL.p(TX + 0.6, TY - 0.33, TZ + 0.7)) @ Matrix.Rotation(math.radians(100.0), 4, 'X'))
bar('toucanTail', M['ssBlack'], PL.p(TX + 0.6, TY - 0.05, TZ + 0.15), PL.p(TX + 0.6, TY + 0.05, TZ - 0.35), 0.12 * S)

# ------------------------------------------------------------------ palms and banana plants round the lawn, people


def banana(x, y, h, seed):
    """A banana plant: its soft stem and a crown of long arching leaves."""
    z = ground(x, y)
    cylinder(f'bananaStem{seed}', M['ssBanana'], 0.16 * S, h * S, PL.p(x, y, z - 0.1), segs=10, r2=0.12 * S)
    bm = K.bm('banana')
    br = random.Random(seed)
    for j in range(7):
        a = 2 * math.pi * j / 7 + br.uniform(-0.3, 0.3)
        top = PL.p(x + 0.9 * math.cos(a), y + 0.9 * math.sin(a), z + h + 0.3 - 0.3 * (j % 2))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(top) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(0.45, 4, 'Y')
                                   @ Matrix.Diagonal((1.1 * S, 0.32 * S, 0.06 * S, 1)))


for k, (x, y, h) in enumerate(((-3.8, 5.0, 5.5), (4.4, 4.6, 6.0))):
    K.palm(x, y, h, z=ground(x, y), name=f'palm{k}')
for k, (x, y, h) in enumerate(((-8.0, -1.0, 1.8), (8.0, 1.6, 2.0), (-2.0, 7.8, 1.9), (7.6, -0.8, 1.6), (1.6, 7.6, 1.8))):
    banana(x, y, h, 40 + k)
SPOTS = [(-0.4, -7.0, 0.08), (1.2, -5.0, 0.0), (-1.8, -3.0, 0.0), (5.6, -4.6, 0.0), (5.0, 1.6, 0.0), (-6.6, 1.4, 0.0)]
K.people(SPOTS, PL.people_scale(1.0), seed=1940)
K.build({'cobble': M['ssCobble'], 'kerb': M['ssKerb'], 'flag': M['ssFlag'], 'thatch': M['ssThatch'], 'log': M['ssLog'], 'palm': M['ssPalm'],
         'banana': M['ssBanana'], 'black': M['ssBlack'], 'bib': M['ssBib']})

# turned so the platform's long front faces the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('stone-spheres')

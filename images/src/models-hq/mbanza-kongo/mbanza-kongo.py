# Mbanza Kongo, Angola, in the high-quality look (hq.py, parts.py), laid out in metres: the ruins of
# Kulumbimbi, the cathedral of São Salvador do Congo raised in the sixteenth century, standing for the old
# royal town. Its roofless walls of red ironstone laid in pale lime mortar, broken to ragged tops; the west
# front with its round-arched door, the tall windows of the nave, the narrower chancel at the east end; the
# grass inside and round it, the path to the door, the great tree beside it, palms, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P mbanza-kongo.py -- mbanza-kongo-1024.png 1024 mbanza-kongo.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5407)
PL = Plan(0.073, origin=(1.5, 1.0))
S = PL.S
M['mkStone'] = masonry('mkStone', '#8c5238', '#c9b797', scale=34, rough=0.9, vary='#7d4830')
M['mkArch'] = material('mkArch', '#b98563', 0.88, vary='#aa7756', vary_scale=9, bump=0.35, bump_scale=150)
M['mkGrass'] = material('mkGrass', '#7c9a48', 0.9, vary='#6f8c40', vary_scale=9, bump=0.35, bump_scale=240)
M['mkPath'] = material('mkPath', '#b58e6c', 0.93, vary='#a8815f', vary_scale=18, bump=0.45, bump_scale=320)
M['mkLeaf'] = material('mkLeaf', '#4f7f34', 0.85, vary='#46722e', vary_scale=10, bump=0.3, bump_scale=90)
M['mkBark'] = material('mkBark', '#6d5a48', 0.9, vary='#614f3f', vary_scale=12, bump=0.4, bump_scale=140)
M['trunk'] = material('mkTrunk', '#7d6a55', 0.9)
Z0 = 0.05
NX0, NX1, NY = -15.0, 11.0, 6.0          # the nave, outside faces
CX1, CY = 18.0, 4.0                      # the chancel
T = 1.0                                  # the walls' thickness


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if -26.0 < mx < NX0 + 0.5 and abs(my) < 1.6:
        return 1
    return 0


land = ground_tile(lambda x, y: Z0 * S, [M['mkGrass'], M['mkPath']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ragged(x0, y0, x1, y1, lo, hi, windows=(), sill=2.2, head=6.0, seed=0, step=0.55):
    """A ruined wall from (x0, y0) to (x1, y1): built in short lengths whose tops wander between lo and hi,
    with real openings at the distances along it given in `windows` (centre, width)."""
    r = random.Random(seed)
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(length / step))
    a = math.atan2(y1 - y0, x1 - x0)
    top = (lo + hi) / 2
    for k in range(n):
        t = (k + 0.5) / n
        d = length * t
        top = min(hi, max(lo, top + r.uniform(-0.35, 0.35) + (r.uniform(-1.2, 1.2) if r.random() < 0.12 else 0.0)))
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        L = length / n + 0.02
        hole = next(((c, w) for c, w in windows if abs(d - c) < w / 2), None)
        if hole is None:
            K.turned_box('stone', x, y, L, T, Z0 - 0.3, Z0 + top, a)
        else:
            K.turned_box('stone', x, y, L, T, Z0 - 0.3, Z0 + sill, a)
            if top > head + 0.5:
                K.turned_box('stone', x, y, L, T, Z0 + head, Z0 + top, a)


# ------------------------------------------------------------------ the nave's long walls with their windows, the chancel, the east end
WIN = [(4.0, 1.6), (9.5, 1.6), (15.0, 1.6), (20.5, 1.6)]
ragged(NX0 + T, -NY + T / 2, NX1, -NY + T / 2, 3.2, 7.2, WIN, seed=1)
ragged(NX0 + T, NY - T / 2, NX1, NY - T / 2, 2.4, 6.6, WIN, seed=2)
ragged(NX1 - T / 2, -NY, NX1 - T / 2, -CY, 4.5, 7.0, seed=3, step=0.7)
ragged(NX1 - T / 2, CY, NX1 - T / 2, NY, 4.0, 6.8, seed=4, step=0.7)
ragged(NX1, -CY + T / 2, CX1, -CY + T / 2, 2.6, 5.4, [(3.5, 1.3)], sill=1.8, head=4.6, seed=5)
ragged(NX1, CY - T / 2, CX1, CY - T / 2, 2.0, 4.8, [(3.5, 1.3)], sill=1.8, head=4.6, seed=6)
ragged(CX1 - T / 2, -CY, CX1 - T / 2, CY, 2.8, 5.0, seed=7, step=0.7)
# the chancel arch, still spanning the opening between nave and chancel
SPR, RA = Z0 + 4.2, CY - T
for j in range(16):
    u0, u1 = -RA + 2 * RA * j / 16, -RA + 2 * RA * (j + 1) / 16
    um = (u0 + u1) / 2
    zc = SPR + math.sqrt(max(0.0, RA * RA - um * um))
    K.box('stone', NX1 - T, u0, NX1, u1, zc, Z0 + 7.2)
pts = [PL.p(NX1 - T - 0.05, -RA * math.cos(math.pi * j / 12), SPR + RA * math.sin(math.pi * j / 12)) for j in range(13)]
for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
    bar(f'chancelV{j}', M['mkArch'], p0, p1, 0.36 * S)

# ------------------------------------------------------------------ the west front: its round-arched door, the broken gable
DW, DS = 1.7, Z0 + 3.2                    # the door's half width, its arch's springing
for side in (-1, 1):
    ragged(NX0 + T / 2, side * NY, NX0 + T / 2, side * (DW + 0.02), 6.2 if side < 0 else 5.0, 8.6 if side < 0 else 7.4, seed=8 + side, step=0.7)
for j in range(16):
    u0, u1 = -DW + 2 * DW * j / 16, -DW + 2 * DW * (j + 1) / 16
    um = (u0 + u1) / 2
    zc = DS + math.sqrt(max(0.0, DW * DW - um * um))
    K.box('stone', NX0, u0, NX0 + T, u1, zc, Z0 + 7.6 - 0.9 * (um + DW) / (2 * DW))
for face in (NX0 - 0.05, NX0 + T + 0.05):
    pts = [PL.p(face, -DW * math.cos(math.pi * j / 12), DS + DW * math.sin(math.pi * j / 12)) for j in range(13)]
    for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
        bar(f'doorV{face}{j}', M['mkArch'], p0, p1, 0.4 * S)
for side in (-1, 1):
    K.box('arch', NX0 - 0.1, side * DW - 0.25, NX0 + T + 0.1, side * DW + 0.25, Z0, DS)

# ------------------------------------------------------------------ fallen stones, the great tree, palms, people
for k in range(26):
    x, y = rng.uniform(-14.0, 17.0), rng.uniform(-9.0, 9.0)
    inside = NX0 + 1.5 < x < NX1 - 1.5 and abs(y) < NY - 1.5
    if inside or (abs(y) > NY + 0.6 and math.hypot(x - 1.5, y - 1.0) < 19.0):
        K.turned_box('stone', x, y, rng.uniform(0.5, 1.1), rng.uniform(0.4, 0.7), Z0 - 0.2, Z0 + rng.uniform(0.2, 0.5), rng.uniform(0, 3.1))
TX, TY = 4.0, 14.0
lathe('bigTrunk', M['mkBark'], [(1.4 * S, 0.0), (1.0 * S, 1.0 * S), (0.8 * S, 4.5 * S), (0.0, 4.6 * S)], PL.p(TX, TY, Z0 - 0.2), segs=16, smooth=True)
crown = []
for k in range(7):
    a = 2 * math.pi * k / 7 + 0.2
    p1 = PL.p(TX + 3.2 * math.cos(a), TY + 2.4 * math.sin(a), Z0 + 6.6 + rng.uniform(-0.4, 0.6))
    bar(f'bough{k}', M['mkBark'], PL.p(TX, TY, Z0 + 4.2), p1, 0.45 * S)
    crown.append((p1 + Vector((0, 0, 0.6 * S)), 2.4 * S, 0.62))
crown.append((PL.p(TX, TY, Z0 + 8.0), 2.8 * S, 0.62))
blob_cloud('bigCrown', M['mkLeaf'], crown, subdivisions=2)
for k, (x, y, h) in enumerate(((16.0, 8.5, 8.0), (13.5, -9.0, 9.0), (-8.0, 11.0, 8.5))):
    K.palm(x, y, h, Z0, name=f'palm{k}')
K.people([(-19.0, -0.6, Z0), (-17.5, 0.8, Z0), (-4.0, -1.5, Z0), (2.0, 2.0, Z0), (-10.0, -8.5, Z0)], PL.people_scale() * 0.8, seed=5407)
K.build({'stone': M['mkStone'], 'arch': M['mkArch'], 'palm': M['mkLeaf'], 'shade': M['shadow'], 'glass': M['shadow'], 'trim': M['mkArch']})

# turned so the west front and its door, and the long south wall, both face the camera
R = Matrix.Rotation(math.radians(28.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('mbanza-kongo')

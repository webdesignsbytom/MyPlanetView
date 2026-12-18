# Mireuksa in the high-quality look (hq.py, parts.py), laid out in metres: the great temple of the Baekje
# kingdom at Iksan, Korea. Its west stone pagoda, the oldest and largest in Korea, granite built as a timber
# pagoda is: six storeys on a low base with stairs, the first storey's pillars, beams and stone panels, a
# doorway in the middle of each side, each storey's corbelled steps under a thin wide roof slab turned up at
# the corners, its old stones darker among the new. Its east twin rebuilt in nine storeys of new granite
# with the bronze finial, drawn nearer than it stands; a pair of the stone flagpole supports, the pond before
# them with its stone kerb and lotus leaves, the gravel walks, red pines and people.
# Run: blender -b --factory-startup -P mireuksa.py -- mireuksa-1024.png 1024 mireuksa.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(639)
PL = Plan(0.068, origin=(0.0, 0.0))
S = PL.S
M['mrOld'] = cavity(ashlar('mrOld', '#8c8478', '#6f685e', '#aaa498', 1.3, 0.55, S, rough=0.9), 0.03, 0.4)
M['mrOldSlab'] = cavity(material('mrOldSlab', '#887f73', 0.9, vary='#aaa498', vary_scale=6, bump=0.35, bump_scale=160), 0.03, 0.4)
M['mrNew'] = cavity(ashlar('mrNew', '#d2cec4', '#bab6ac', '#c6c2b8', 1.4, 0.6, S, rough=0.8), 0.03, 0.5)
M['mrNewSlab'] = cavity(material('mrNewSlab', '#cbc7bc', 0.8, vary='#bfbbb0', vary_scale=10, bump=0.15, bump_scale=160), 0.03, 0.5)
M['mrBronze'] = material('mrBronze', '#a8823e', 0.35, vary='#8f6d32', vary_scale=20, metallic=0.9)
M['mrGravel'] = material('mrGravel', '#d8d1bf', 0.9, vary='#c9c1ae', vary_scale=60, bump=0.4, bump_scale=600)
M['mrKerb'] = cavity(material('mrKerb', '#a6a196', 0.85, vary='#96918a', vary_scale=14, bump=0.3, bump_scale=200), 0.03, 0.45)
M['mrLotus'] = material('mrLotus', '#4f8a3a', 0.6, vary='#44792f', vary_scale=10)
M['mrPine'] = material('mrPine', '#2f5e34', 0.85, vary='#28512c', vary_scale=14, bump=0.4, bump_scale=90)
M['mrPineBark'] = material('mrPineBark', '#8a4f33', 0.8, vary='#6f3e28', vary_scale=30, bump=0.3, bump_scale=120)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def faces(cx, cy, hw):
    """The middle of each side of a square, with its outward normal."""
    return ((cx, cy - hw, 0.0, -1.0), (cx + hw, cy, 1.0, 0.0), (cx, cy + hw, 0.0, 1.0), (cx - hw, cy, -1.0, 0.0))


def face_box(role, x, y, nx, ny, o_in, o_out, half, z0, z1):
    """A box standing out from a side's middle (x, y), facing (nx, ny): o_in to o_out outwards, half wide each way."""
    ax, ay, bx, by = x + nx * o_in, y + ny * o_in, x + nx * o_out, y + ny * o_out
    K.box(role, min(ax, bx) - abs(ny) * half, min(ay, by) - abs(nx) * half, max(ax, bx) + abs(ny) * half, max(ay, by) + abs(nx) * half, z0, z1)


def pagoda(name, cx, cy, storeys, body, wall, slab, roof_mat, first=3.4, upper=1.05, shrink=0.42, finial=None):
    """A Baekje stone pagoda about (cx, cy): its base and stairs, the first storey with pillars, panels and doorways,
    then storey on storey, each a body with corner and middle pillars, corbel steps and a thin slab roof."""
    hb = body / 2 + 1.4
    K.box(slab, cx - hb, cy - hb, cx + hb, cy + hb, -0.2, 0.45)                                        # the base
    for (x, y, nx, ny) in faces(cx, cy, hb):                                                          # a stair in the middle of each side
        for j in range(2):
            face_box(slab, x, y, nx, ny, -0.1, (2 - j) * 0.45, 1.3, -0.2, 0.45 - (j + 1) * 0.15)
    z = 0.45
    hw = body / 2
    # the first storey: plinth course, pillars and panels, doorways, beams and corbels
    K.box(slab, cx - hw - 0.25, cy - hw - 0.25, cx + hw + 0.25, cy + hw + 0.25, z - 0.1, z + 0.3)
    K.box(wall, cx - hw, cy - hw, cx + hw, cy + hw, z + 0.25, z + first)
    for (x, y, nx, ny) in faces(cx, cy, hw):
        tx, ty = -ny, nx
        for u in (-1 / 3, 1 / 3):                                                                     # the middle pillars
            px, py = x + tx * u * hw, y + ty * u * hw
            K.box(slab, px - 0.32, py - 0.32, px + 0.32, py + 0.32, z + 0.28, z + first - 0.35)
        K.opening('dark', x, y, z + 0.3, 1.3, 2.3, nx, ny, 'rect', 0.9)                                # the doorway through to the middle
        K.opening(slab, x, y, z + 2.6, 2.2, 0.28, nx, ny, 'rect', 0.12)                                # its lintel
    for sx in (-1, 1):                                                                                 # the corner pillars
        for sy in (-1, 1):
            K.box(slab, cx + sx * hw - 0.36, cy + sy * hw - 0.36, cx + sx * hw + 0.36, cy + sy * hw + 0.36, z + 0.28, z + first - 0.35)
    K.band(slab, rect(cx - hw, cy - hw, cx + hw, cy + hw), z + first - 0.4, z + first, 0.22)          # the beam round the top
    z += first
    for j in range(3):                                                                                 # the corbel steps
        o = 0.22 + j * 0.22
        K.box(slab, cx - hw - o, cy - hw - o, cx + hw + o, cy + hw + o, z + j * 0.17 - 0.02, z + (j + 1) * 0.17 + (0.05 if j == 2 else 0.0))
    z += 0.51 + 0.3
    K.east_roof(f'{name}Roof1', roof_mat, cx, cy, z, body + 2.9, body + 2.9, 0.0, 0.55, 0.5, rolls=False, curve=1.0, ridge_h=0.3, hips=False)
    for k in range(1, storeys):
        hw = (body - shrink * 2 * k) / 2 - 0.5
        z0 = z + 0.08
        K.box(wall, cx - hw, cy - hw, cx + hw, cy + hw, z0, z0 + upper)
        for (x, y, nx, ny) in faces(cx, cy, hw):                                                       # its pillars in relief, the middle one
            K.box(slab, x - 0.22, y - 0.22, x + 0.22, y + 0.22, z0 + 0.05, z0 + upper - 0.12)
        for sx in (-1, 1):                                                                             # and the corners
            for sy in (-1, 1):
                K.box(slab, cx + sx * hw - 0.26, cy + sy * hw - 0.26, cx + sx * hw + 0.26, cy + sy * hw + 0.26, z0 + 0.05, z0 + upper - 0.12)
        z = z0 + upper
        for j in range(3):
            o = 0.15 + j * 0.2
            K.box(slab, cx - hw - o, cy - hw - o, cx + hw + o, cy + hw + o, z + j * 0.14 - 0.02, z + (j + 1) * 0.14 + (0.05 if j == 2 else 0.0))
        z += 0.42 + 0.3
        K.east_roof(f'{name}Roof{k + 1}', roof_mat, cx, cy, z, 2 * hw + 2.5, 2 * hw + 2.5, 0.0, 0.45, 0.42, rolls=False, curve=1.0, ridge_h=0.25, hips=False)
    if finial:                                                                                         # the finial: its base, bowl, rings and jewel
        top = z + 0.3
        K.box(slab, cx - 0.9, cy - 0.9, cx + 0.9, cy + 0.9, top - 0.25, top + 0.5)
        lathe(f'{name}Finial', finial, [(0.85 * S, 0.0), (0.8 * S, 0.45 * S), (0.4 * S, 0.8 * S), (0.65 * S, 0.95 * S), (0.2 * S, 1.2 * S), (0.16 * S, 1.3 * S),
                                         (0.16 * S, 4.6 * S), (0.4 * S, 4.9 * S), (0.3 * S, 5.3 * S), (0.0, 5.6 * S)], PL.p(cx, cy, top + 0.5), segs=16, smooth=True)
        for j in range(5):
            cylinder(f'{name}Ring{j}', finial, 0.55 * S, 0.14 * S, PL.p(cx, cy, top + 0.5 + 1.6 + j * 0.6), segs=16, r2=0.5 * S)
    return z


# ------------------------------------------------------------------ the walks, the two pagodas
for poly in (rect(-17.5, -6.5, 17.0, 14.5), rect(-3.0, -19.0, 2.5, -6.5)):
    slab('walk', M['mrGravel'], [PL.xy(x, y) for x, y in poly], G - 0.003, G + 0.0006, margin=0.006, ground=False)
pagoda('west', -8.5, 0.5, 6, 10.0, 'old', 'oldSlab', M['mrOldSlab'])
pagoda('east', 8.0, 6.5, 9, 9.4, 'new', 'newSlab', M['mrNewSlab'], first=3.0, upper=0.95, shrink=0.26, finial=M['mrBronze'])

# ------------------------------------------------------------------ the pond and its lotus, the flagpole supports
PX0, PY0, PX1, PY1 = -13.0, -14.5, -4.0, -9.5
slab('pond', M['water'], [PL.xy(x, y) for x, y in rect(PX0, PY0, PX1, PY1)], G - 0.003, G + 0.0015, margin=0.006, ground=False)
for (x0, y0, x1, y1) in ((PX0 - 0.7, PY0 - 0.7, PX1 + 0.7, PY0), (PX0 - 0.7, PY1, PX1 + 0.7, PY1 + 0.7), (PX0 - 0.7, PY0, PX0, PY1), (PX1, PY0, PX1 + 0.7, PY1)):
    K.box('kerb', x0, y0, x1, y1, -0.1, 0.35)
for k in range(14):
    x, y = rng.uniform(PX0 + 0.8, PX1 - 0.8), rng.uniform(PY0 + 0.8, PY1 - 0.8)
    cylinder(f'lotus{k}', M['mrLotus'], rng.uniform(0.45, 0.8) * S, 0.06 * S, PL.p(x, y, 0.1), segs=14)
for (fx, fy) in ((10.5, -10.5), (12.4, -10.5)):                                                        # the flagpole supports, a pair of stone posts
    K.solid('kerb', [(fx - 0.45, fy - 0.3), (fx + 0.45, fy - 0.3), (fx + 0.45, fy + 0.3), (fx - 0.45, fy + 0.3)], 0.0, 3.4)
    K.prism_y('kerb', fy - 0.3, fy + 0.3, [(fx - 0.45, 3.39), (fx + 0.45, 3.39), (fx + 0.45, 3.6), (fx + 0.1, 3.95), (fx - 0.45, 3.95)])
    for hz in (1.2, 2.6):
        K.opening('dark', fx, fy - 0.3, hz, 0.25, 0.3, 0.0, -1.0, 'round', 0.1)
K.box('kerb', 9.6, -11.2, 13.3, -9.8, -0.2, 0.25)

# ------------------------------------------------------------------ red pines behind, people
PINES = []
for k, (x, y) in enumerate(((-18.0, 9.0), (-14.0, 13.5), (-4.0, 16.5), (1.0, 17.5), (15.0, -2.0), (16.5, -6.5))):
    if PL.r(x, y) + 2.5 < PL.reach - 0.6:
        h = rng.uniform(9.0, 11.5)
        lean = rng.uniform(-0.8, 0.8)
        tube(f'pineTrunk{k}', M['mrPineBark'], [PL.p(x, y, 0.0), PL.p(x + lean * 0.5, y, h * 0.5), PL.p(x + lean, y + 0.3, h * 0.85)], 0.3 * S)
        for j in range(9):                                                                             # its crown in wide flat clumps, as a red pine's
            f = rng.uniform(0.72, 0.98)
            a = j * 2.4 + rng.uniform(-0.4, 0.4)
            d = rng.uniform(0.6, 2.6)
            PINES.append((PL.p(x + lean * 0.9 + d * math.cos(a), y + 0.3 + d * math.sin(a), h * f).to_tuple(), rng.uniform(1.1, 1.6) * S, 0.38))
blob_cloud('pines', M['mrPine'], PINES, subdivisions=3)
K.people([(rng.uniform(-4.0, 3.0), rng.uniform(-15.0, -8.0)) for _ in range(3)] + [(rng.uniform(0.0, 4.0), rng.uniform(-3.0, 1.0)) for _ in range(2)],
         PL.people_scale(), seed=639)

K.build({'old': M['mrOld'], 'oldSlab': M['mrOldSlab'], 'new': M['mrNew'], 'newSlab': M['mrNewSlab'], 'kerb': M['mrKerb'], 'pine': M['mrPine'],
         'dark': M['shadow']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('mireuksa')

# Kaesong, North Korea, in the high-quality look (hq.py, parts.py), laid out in metres: Namdaemun, the old
# city's South Gate of 1393, standing for the historic monuments. Its platform of granite blocks laid in
# courses, the round-headed arch through it in its ring of voussoirs, the red doors folded back inside;
# the parapet of stone round its top, its gun loops and little tiled caps; on the platform the gate
# pavilion of three bays by two on its stone floor: the red columns, the beams painted green, the bracket
# clusters under the eaves in green, blue and red, the low red railing between the columns, and hanging
# in the middle the great bronze bell of Yeonbok Temple from its beam; over it the hip-and-gable roof of
# grey tiles, its eaves curving up at the corners, the tile rolls down its slopes, the white-plastered
# ridge with its dragon-tail ends. The road through the arch, the paved square round the gate, lawns
# with old pines, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P kaesong.py -- kaesong-1024.png 1024 kaesong.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1393)
PL = Plan(0.1, origin=(0.0, 0.0))
S = PL.S
M['ksGranite'] = cavity(ashlar('ksGranite', '#bdb8ad', '#8f8b83', '#aca79c', 1.3, 0.55, S, rough=0.85), 0.03, 0.4)
M['ksStone'] = cavity(material('ksStone', '#c6c1b6', 0.75, vary='#b6b1a6', vary_scale=12, bump=0.2, bump_scale=200), 0.02, 0.45)
M['ksRed'] = cavity(material('ksRed', '#8e3224', 0.6, vary='#7d2b1f', vary_scale=20, bump=0.05), 0.02, 0.5)
M['ksGreen'] = cavity(material('ksGreen', '#3f7f68', 0.6, vary='#367260', vary_scale=20), 0.02, 0.5)
M['ksBlue'] = material('ksBlue', '#2f5b8c', 0.6)
M['ksOchre'] = material('ksOchre', '#d6a648', 0.6)
M['ksTile'] = cavity(banded(material('ksTile', '#5d5f60', 0.6, vary='#4f5152', vary_scale=10, bump=0.15, bump_scale=200), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.03, 0.5)
M['ksRidge'] = material('ksRidge', '#e9e5dc', 0.8)
M['ksBronze'] = material('ksBronze', '#6b5434', 0.4, vary='#5c4a30', vary_scale=30, metallic=0.75)
M['ksDoor'] = cavity(material('ksDoor', '#7a2a1f', 0.6, vary='#6b251b', vary_scale=40), 0.02, 0.5)
M['ksSquare'] = masonry('ksSquare', '#b9b3a6', '#938d80', scale=60.0, vary='#aaa497')
M['ksRoad'] = masonry('ksRoad', '#8d8a84', '#6c6964', scale=90.0, vary='#7f7c76')
M['ksLawn'] = material('ksLawn', '#6f9a49', 0.9, vary='#5f8a3e', vary_scale=8, bump=0.4, bump_scale=300)
M['ksBark'] = material('ksBark', '#6d4b36', 0.9, vary='#5b3d2b', vary_scale=30, bump=0.5, bump_scale=300)
M['ksPine'] = material('ksPine', '#3f6b3a', 0.85, vary='#4a7a42', vary_scale=14, bump=0.3, bump_scale=120)
Z0 = 0.05
HX, HY, ZB = 10.0, 6.0, 6.0                  # the platform's half length, half depth and height
AW, AH = 4.6, 5.0                            # the arch's span and height
RW = 2.6                                     # the road's half width


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if abs(mx) < RW:
        return 2
    if abs(mx) < HX + 3.5 and abs(my) < HY + 3.5 or PL.r(mx, my) < 9.0:
        return 1
    return 0


land = ground_tile(lambda x, y: Z0 * S, [M['ksLawn'], M['ksSquare'], M['ksRoad']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def intrados(cx, w, h, n=18):
    return [(cx + w / 2 * math.cos(math.pi * k / n), Z0 + h - w / 2 + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]


def stroke_pts(u, v, a, length, w):
    """A short bar centred at (u, v) on a wall, turned to the angle a."""
    ca, sa = math.cos(a), math.sin(a)
    return [(u - ca * length / 2 - sa * w / 2, v - sa * length / 2 + ca * w / 2), (u + ca * length / 2 - sa * w / 2, v + sa * length / 2 + ca * w / 2),
            (u + ca * length / 2 + sa * w / 2, v + sa * length / 2 - ca * w / 2), (u - ca * length / 2 + sa * w / 2, v - sa * length / 2 - ca * w / 2)]


# ------------------------------------------------------------------ the platform of granite and the arch through it
K.box('granite', -HX, -HY, -AW / 2, HY, Z0 - 0.3, ZB)
K.box('granite', AW / 2, -HY, HX, HY, Z0 - 0.3, ZB)
K.prism_y('granite', -HY, HY, intrados(0.0, AW, AH)[::-1] + [(AW / 2, ZB), (-AW / 2, ZB)])
OUT = [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)]
K.plinth('stone', OUT, h=0.7, out=0.3)
K.band('stone', OUT, ZB - 0.35, ZB, 0.25)                                       # the coping course
for ny in (-1.0, 1.0):
    yf = ny * HY
    K.relief('stone', 0.0, yf, 0.0, ny, -0.1, 0.22, Kit.arch_band(AW + 1.3, AH + 0.65, AW, AH, 'round'))
    for k in range(13):                                                         # the voussoirs' joints
        a = math.pi * (k + 0.5) / 13
        u, v = (AW / 2 + 0.33) * math.cos(a), Z0 + AH - AW / 2 + (AW / 2 + 0.33) * math.sin(a)
        K.relief('dark', 0.0, yf, 0.0, ny, -0.1, 0.24, stroke_pts(u, v, a, 0.62, 0.05))
    for s in (-1, 1):                                                           # the springing stones
        K.relief('stone', s * (AW / 2 + 0.33), yf, 0.0, ny, -0.1, 0.24, [(-0.45, AH - AW / 2 - 0.35), (0.45, AH - AW / 2 - 0.35), (0.45, AH - AW / 2), (-0.45, AH - AW / 2)])
for s in (-1, 1):                                                               # the doors folded back in the passage
    K.box('door', s * (AW / 2 - 0.18), -HY + 1.2, s * AW / 2, -HY + 1.2 + AW / 2 - 0.1, Z0, Z0 + AH - AW / 2 + 0.6)
    for z in (Z0 + 0.8, Z0 + 1.9, Z0 + 3.0):
        K.box('iron', s * (AW / 2 - 0.22), -HY + 1.25, s * (AW / 2 - 0.17), -HY + 1.2 + AW / 2 - 0.15, z, z + 0.12)
K.box('shade', -AW / 2 + 0.05, -HY + 3.0, AW / 2 - 0.05, HY - 3.0, Z0 + AH - AW / 2 + 1.0, Z0 + AH - 0.05)
# the parapet round the top: stone with gun loops, tiled caps
EDGE = [(-HX + 0.35, -HY + 0.35), (HX - 0.35, -HY + 0.35), (HX - 0.35, HY - 0.35), (-HX + 0.35, HY - 0.35)]
K.merlons(EDGE, ZB, closed=True, w=1.5, h=0.95, step=1.75, depth=0.55, role='stone')
for (ax, ay), (bx, by) in zip(EDGE, EDGE[1:] + EDGE[:1]):
    L = math.hypot(bx - ax, by - ay)
    n = max(1, int(L / 1.75))
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        a = math.atan2(by - ay, bx - ax)
        K.turned_box('tile', x, y, 1.7, 0.75, ZB + 0.85, ZB + 1.0, a)
        K.turned_box('dark', x, y, 0.16, 0.6, ZB + 0.25, ZB + 0.6, a)
K.box('stone', -HX + 0.7, -HY + 0.7, HX - 0.7, HY - 0.7, ZB - 0.1, ZB + 0.12)


# ------------------------------------------------------------------ the pavilion: floor, columns, painted beams, brackets, railing
PX, PY = 7.0, 3.9
ZF = ZB + 0.12
Z1 = ZF + 0.55                                                                  # its floor's top
K.box('stone', -PX - 0.9, -PY - 0.9, PX + 0.9, PY + 0.9, ZF, Z1)
K.band('stone', [(-PX - 0.9, -PY - 0.9), (PX + 0.9, -PY - 0.9), (PX + 0.9, PY + 0.9), (-PX - 0.9, PY + 0.9)], Z1 - 0.15, Z1, 0.1)
COLX = [-PX, -PX / 3, PX / 3, PX]
COLY = [-PY, 0.0, PY]
CH = 4.2
for x in COLX:
    for y in COLY:
        if abs(y) < 0.1 and abs(x) < PX - 0.1:
            continue
        cylinder(f'col{x:.1f}_{y:.1f}', M['ksRed'], 0.24 * S, CH * S, PL.p(x, y, Z1), segs=14)
        lathe(f'colBase{x:.1f}_{y:.1f}', M['ksStone'], [(0.42 * S, 0.0), (0.42 * S, 0.18 * S), (0.3 * S, 0.24 * S), (0.0, 0.24 * S)], PL.p(x, y, Z1), segs=14)
RING = [(-PX, -PY), (PX, -PY), (PX, PY), (-PX, PY)]
K.band('green', offset_outline(RING, -0.2), Z1 + CH - 0.75, Z1 + CH - 0.35, 0.38)          # the lower beam
K.band('green', offset_outline(RING, -0.2), Z1 + CH - 0.3, Z1 + CH + 0.05, 0.45)           # the upper beam
K.band('ochre', offset_outline(RING, -0.2), Z1 + CH - 0.35, Z1 + CH - 0.3, 0.42)
for (ax, ay), (bx, by) in zip(RING, RING[1:] + RING[:1]):                    # the bracket clusters over the beams
    L = math.hypot(bx - ax, by - ay)
    n = int(L / 1.05)
    a = math.atan2(by - ay, bx - ax)
    for k in range(n + 1):
        t = k / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        K.turned_box('green', x, y, 0.42, 0.95, Z1 + CH + 0.05, Z1 + CH + 0.3, a)
        K.turned_box('blue', x, y, 0.55, 1.35, Z1 + CH + 0.3, Z1 + CH + 0.52, a)
        K.turned_box('red', x, y, 0.68, 1.75, Z1 + CH + 0.52, Z1 + CH + 0.74, a)
        K.turned_box('green', x, y, 0.8, 2.1, Z1 + CH + 0.74, Z1 + CH + 0.95, a)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        K.turned_box('ochre', x, y, 0.5, 0.62, Z1 + CH + 0.08, Z1 + CH + 0.28, a)
K.box('green', -PX - 0.6, -PY - 0.6, PX + 0.6, PY + 0.6, Z1 + CH + 0.95, Z1 + CH + 1.15)
for (ax, ay), (bx, by) in zip(RING, RING[1:] + RING[:1]):                    # the red railing between the columns
    bays = 3 if abs(ay - by) < 0.1 else 2
    for k in range(bays):
        t0, t1 = k / bays, (k + 1) / bays
        x0, y0 = ax + (bx - ax) * t0, ay + (by - ay) * t0
        x1, y1 = ax + (bx - ax) * t1, ay + (by - ay) * t1
        if abs(x0 + x1) < 0.1 and abs(y0) > PY - 0.1 and y0 < 0:
            continue
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        a = math.atan2(y1 - y0, x1 - x0)
        L = math.hypot(x1 - x0, y1 - y0) - 0.5
        K.turned_box('red', mx, my, L, 0.12, Z1 + 0.62, Z1 + 0.74, a)
        K.turned_box('red', mx, my, L, 0.1, Z1 + 0.05, Z1 + 0.15, a)
        for j in range(1, 6):
            px, py = x0 + (x1 - x0) * (0.06 + 0.88 * j / 6), y0 + (y1 - y0) * (0.06 + 0.88 * j / 6)
            K.box('red', px - 0.05, py - 0.05, px + 0.05, py + 0.05, Z1 + 0.1, Z1 + 0.66)
# the bell of Yeonbok Temple hanging from its beam
K.box('green', -PX / 3 - 0.2, -0.25, PX / 3 + 0.2, 0.25, Z1 + CH - 0.75, Z1 + CH - 0.35)
BZ, BK = Z1 + 0.35, 0.85 * S                                                    # the bell's foot, its scale
lathe('bell', M['ksBronze'], [(0.0, 0.0), (0.95 * BK, 0.0), (1.02 * BK, 0.12 * BK), (0.98 * BK, 0.3 * BK), (0.86 * BK, 1.0 * BK), (0.8 * BK, 1.8 * BK),
                              (0.74 * BK, 2.2 * BK), (0.5 * BK, 2.42 * BK), (0.0, 2.48 * BK)], PL.p(0.0, 0.0, BZ), segs=32, smooth=True)
for z, r_ in ((0.25, 0.99), (0.4, 0.97), (1.95, 0.79), (2.1, 0.77)):
    annulus(f'bellBand{z}', M['ksBronze'], r_ * BK, 0.4 * BK, PL.p(0, 0, BZ).z + z * BK, PL.p(0, 0, BZ).z + (z + 0.06) * BK, segs=32, center=PL.xy(0.0, 0.0))
LOOP = 2.48 * BK / S
tube('bellLoop', M['ksBronze'], [PL.p(-0.25, 0.0, BZ + LOOP - 0.05).to_tuple(), PL.p(-0.2, 0.0, BZ + LOOP + 0.35).to_tuple(), PL.p(0.2, 0.0, BZ + LOOP + 0.35).to_tuple(),
                                 PL.p(0.25, 0.0, BZ + LOOP - 0.05).to_tuple()], 0.08 * S)
cylinder('bellHanger', M['iron'], 0.05 * S, (Z1 + CH - 0.75 - BZ - LOOP - 0.3) * S, PL.p(0.0, 0.0, BZ + LOOP + 0.3), segs=8)
# the roof: hip-and-gable, grey tiles, its corners turned up
K.east_roof('roof', M['ksTile'], 0.0, 0.0, Z1 + CH + 1.15, 2 * PX + 5.2, 2 * PY + 5.0, 2 * PX - 1.0, 4.2, 0.95, ridge_h=0.9, roll_r=0.12, roll_step=0.75,
            ends='chiwen', ends_mat=M['ksRidge'], gable=0.5, gable_mat=M['ksGreen'])


# ------------------------------------------------------------------ old pines on the lawns, people
def pine(name, x, y, h, spread, seed):
    r = random.Random(seed)
    lean = r.uniform(-0.6, 0.6)
    top = (x + lean, y + r.uniform(-0.4, 0.4), Z0 + h)
    tube(name + 'Trunk', M['ksBark'], [PL.p(x, y, Z0 - 0.2).to_tuple(), PL.p(x + lean * 0.3, y, Z0 + h * 0.45).to_tuple(), PL.p(*top).to_tuple()], 0.26 * S)
    for j in range(7):
        a = 2 * math.pi * j / 7 + r.uniform(-0.3, 0.3)
        zz = Z0 + h * r.uniform(0.55, 0.95)
        ex, ey = top[0] + math.cos(a) * spread * r.uniform(0.3, 0.6), top[1] + math.sin(a) * spread * r.uniform(0.3, 0.6)
        tube(f'{name}Branch{j}', M['ksBark'], [PL.p(x + lean * (zz - Z0) / h, y, zz - 0.6).to_tuple(), PL.p(ex, ey, zz).to_tuple()], 0.09 * S)
        K.blob('pine', ex, ey, zz + 0.25, spread * r.uniform(0.36, 0.46), 0.42)
    K.blob('pine', top[0], top[1], top[2], spread * 0.42, 0.45)


for k, (x, y, h, sp) in enumerate(((-11.0, -4.0, 7.5, 2.4), (11.2, -3.0, 7.0, 2.3), (-9.5, 8.0, 8.5, 2.4), (9.6, 7.8, 8.0, 2.4))):
    pine(f'pine{k}', x, y, h, sp, 1393 + k)
SPOTS = [(-1.2, -9.5), (1.0, -11.0), (0.4, -8.0), (-5.5, -9.0), (5.0, -9.6), (7.5, -8.0), (-8.0, -8.6), (-1.0, 8.4), (3.5, 9.5)]
SPOTS += [(rng.uniform(-PX, PX), -PY - 0.3, Z1) for _ in range(2)] + [(-8.2, -4.8, ZB + 0.12), (8.4, 4.6, ZB + 0.12)]
K.people(SPOTS, PL.people_scale() * 0.85, seed=1393)
K.build({'granite': M['ksGranite'], 'stone': M['ksStone'], 'dark': M['shadow'], 'shade': M['shadow'], 'door': M['ksDoor'], 'iron': M['iron'],
         'tile': M['ksTile'], 'green': M['ksGreen'], 'blue': M['ksBlue'], 'red': M['ksRed'], 'ochre': M['ksOchre'], 'pine': M['ksPine']})

# turned so the gate's front and its arch face the camera
R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('kaesong')

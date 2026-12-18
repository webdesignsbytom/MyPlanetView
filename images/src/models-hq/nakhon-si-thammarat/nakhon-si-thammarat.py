# Wat Phra Mahathat Woramahawihan in the high-quality look (hq.py, parts.py), laid out in metres: the great
# temple of Nakhon Si Thammarat in southern Thailand. The Phra Borommathat Chedi, 55.8 metres high in the Sri
# Lankan style: its square white terraces with the stair up the front and the little chedis on their corners,
# the three round mouldings, the great white bell, the square box above it with its railing, the tall ringed
# spire and its top sheathed in gold; the small white chedis with golden tips standing round it in the court;
# the cloister closing the court, its white back walls, the pillars along its front, the row of gilded Buddhas
# sitting inside and its red-tiled roofs; the paving, palms outside and people.
# Run: blender -b --factory-startup -P nakhon-si-thammarat.py -- nakhon-si-thammarat-1024.png 1024 nakhon-si-thammarat.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1176)
PL = Plan(0.0366, origin=(0.0, 0.0))
S = PL.S
M['ntWhite'] = cavity(material('ntWhite', '#f4f2ec', 0.55, vary='#e7e3da', vary_scale=10, bump=0.05, bump_scale=120), 0.03, 0.55)
M['ntWhiteShade'] = cavity(material('ntWhiteShade', '#e3dfd5', 0.6, vary='#d6d1c5', vary_scale=10, bump=0.05, bump_scale=120), 0.03, 0.5)
M['ntGold'] = material('ntGold', '#e2b24a', 0.22, vary='#cf9f3a', vary_scale=20, metallic=1.0)
M['ntTile'] = banded(material('ntTile', '#b2452e', 0.45, vary='#9c3b27', vary_scale=10, coat=0.3), 'Z', 160.0, strength=0.4)
M['ntTileEdge'] = material('ntTileEdge', '#2f7d5a', 0.4)
M['ntPaving'] = masonry('ntPaving', '#d9d3c6', '#b8b1a3', scale=55, rough=0.8, vary='#cfc8ba')
M['ntPalm'] = material('ntPalm', '#3f7d34', 0.75, vary='#356d2b', vary_scale=14, bump=0.3, bump_scale=120)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sq(c, h):
    return [(c[0] - h, c[1] - h), (c[0] + h, c[1] - h), (c[0] + h, c[1] + h), (c[0] - h, c[1] + h)]


def small_chedi(name, x, y, z, s=1.0):
    """A small white bell chedi with its golden tip."""
    K.box('white', x - 1.3 * s, y - 1.3 * s, x + 1.3 * s, y + 1.3 * s, z - 0.05, z + 0.8 * s)
    lathe(name, M['ntWhite'], [(r * s * S, h * s * S) for r, h in ((1.05, 0.0), (1.05, 0.25), (0.9, 0.3), (0.9, 0.5), (1.0, 0.8), (0.95, 1.4), (0.7, 1.9),
                                                                  (0.4, 2.15), (0.4, 2.5), (0.3, 2.6), (0.28, 3.0), (0.0, 3.0))], PL.p(x, y, z + 0.75), segs=20, smooth=True)
    lathe(name + 'Tip', M['ntGold'], [(0.26 * s * S, 0.0), (0.12 * s * S, 1.6 * s * S), (0.0, 2.0 * s * S)], PL.p(x, y, z + 0.75 + 2.95 * s), segs=12, smooth=True)


# ------------------------------------------------------------------ the chedi: terraces, stair, corner chedis
C = (0.0, 2.0)
K.box('white', C[0] - 13.0, C[1] - 13.0, C[0] + 13.0, C[1] + 13.0, -0.2, 3.0)
K.cornice('whiteShade', sq(C, 13.0), 3.0, out=0.4, h=0.6)
K.plinth('whiteShade', sq(C, 13.0), h=0.6, out=0.3)
K.box('white', C[0] - 10.5, C[1] - 10.5, C[0] + 10.5, C[1] + 10.5, 2.95, 5.4)
K.cornice('whiteShade', sq(C, 10.5), 5.4, out=0.35, h=0.5)
K.band('white', offset_outline(sq(C, 13.0), -0.5), 2.95, 3.9, 0.35)                                 # the terrace's low wall
for (x, y, nx, ny) in ((C[0], C[1] - 10.5, 0.0, -1.0), (C[0] - 10.5, C[1], -1.0, 0.0)):              # niches round the upper terrace
    for u in (-7.0, -3.5, 3.5, 7.0):
        K.opening('dark', x - ny * u, y + nx * u, 3.4, 0.9, 1.5, nx, ny, 'round', 0.15)
prof = [(C[1] - 13.0 - 6.0, -0.2)]                                                                  # the stair up the front
for j in range(10):
    prof += [(C[1] - 19.0 + 0.6 * j, 3.0 * j / 10), (C[1] - 19.0 + 0.6 * (j + 1), 3.0 * j / 10)]
prof += [(C[1] - 12.8, 3.0), (C[1] - 12.8, -0.2)]
prof = [p for k, p in enumerate(prof) if k == 0 or p != prof[k - 1]]
K.prism_x('whiteShade', C[0] - 2.4, C[0] + 2.4, prof)
for sx in (-1, 1):
    x0, x1 = sorted((C[0] + sx * 2.35, C[0] + sx * 3.0))
    K.prism_x('white', x0, x1, [(C[1] - 19.3, -0.2), (C[1] - 12.8, -0.2), (C[1] - 12.8, 3.9), (C[1] - 19.3, 0.8)])
for sx in (-1, 1):
    for sy in (-1, 1):
        small_chedi(f'cornerChedi{sx}{sy}', C[0] + sx * 11.8, C[1] + sy * 11.8, 2.95, 0.9)

# ------------------------------------------------------------------ the bell, the box, the ringed spire and its golden top
Z0 = 5.35
BELL = [(9.4, 0.0), (9.4, 0.7), (9.0, 1.1), (8.7, 1.1), (8.7, 1.8), (8.3, 2.2), (8.0, 2.2), (8.0, 2.9), (7.6, 3.2), (7.4, 3.3)]
for k in range(13):
    t = k / 12
    BELL.append((7.4 + 0.6 * math.sin(t * math.pi * 0.55) - 4.6 * t ** 2.2, 3.3 + 13.2 * t))
BELL.append((0.0, BELL[-1][1]))
lathe('bell', M['ntWhite'], [(r * S, h * S) for r, h in BELL], PL.p(C[0], C[1], Z0), segs=72, smooth=True)
ZB = Z0 + BELL[-1][1]
K.box('white', C[0] - 3.0, C[1] - 3.0, C[0] + 3.0, C[1] + 3.0, ZB - 0.6, ZB + 2.6)                 # the box on top of the bell
K.cornice('whiteShade', sq(C, 3.0), ZB + 3.1, out=0.4, h=0.6)
K.band('white', offset_outline(sq(C, 3.0), -0.2), ZB + 3.05, ZB + 3.7, 0.2)
for (x, y, nx, ny) in ((C[0], C[1] - 3.0, 0.0, -1.0), (C[0] - 3.0, C[1], -1.0, 0.0)):
    for u in (-1.6, -0.55, 0.55, 1.6):
        K.opening('whiteShade', x - ny * u, y + nx * u, ZB + 0.4, 0.5, 1.8, nx, ny, 'rect', 0.12)
ZS = ZB + 3.0
SPH = 22.0
lathe('spire', M['ntWhite'], [(2.3 * S, 0.0), (0.65 * S, SPH * S), (0.0, SPH * S)], PL.p(C[0], C[1], ZS), segs=40, smooth=True)
for j in range(16):                                                                                # its rings
    t = (j + 0.5) / 16 * 0.62
    r = 2.3 - 1.65 * t
    annulus(f'spireRing{j}', M['ntWhiteShade'], (r + 0.22) * S, (r - 0.5) * S, PL.p(0, 0, ZS + SPH * t - 0.22).z, PL.p(0, 0, ZS + SPH * t + 0.22).z,
            segs=40, center=PL.xy(*C))
ZG = ZS + SPH * 0.62
lathe('goldTop', M['ntGold'], [((2.3 - 1.65 * 0.62 + 0.08) * S, 0.0), ((0.72) * S, SPH * 0.38 * S), (0.32 * S, SPH * 0.38 * S), (0.18 * S, (SPH * 0.38 + 2.2) * S),
                                (0.0, (SPH * 0.38 + 2.6) * S)], PL.p(C[0], C[1], ZG), segs=40, smooth=True)
for j in range(6):
    t = (j + 0.5) / 6
    r = 1.22 - 0.5 * t
    annulus(f'goldRing{j}', M['ntGold'], (r + 0.18) * S, (r - 0.4) * S, PL.p(0, 0, ZG + SPH * 0.38 * t - 0.18).z, PL.p(0, 0, ZG + SPH * 0.38 * t + 0.18).z,
            segs=40, center=PL.xy(*C))

# ------------------------------------------------------------------ the small chedis round it in the court
for k in range(28):
    a = 2 * math.pi * k / 28 + 0.11
    d = 17.5 / max(abs(math.cos(a)), abs(math.sin(a)))
    x, y = C[0] + d * math.cos(a), C[1] + d * math.sin(a)
    if abs(x - C[0]) < 4.5 and y < C[1]:
        continue
    small_chedi(f'chedi{k}', x, y, 0.0, 1.0)

# ------------------------------------------------------------------ the cloister: walls, pillars, Buddhas, roofs
Q, QD = 26.0, 4.2                                                                                   # its outer half width, its depth
for e, (nx, ny) in enumerate(((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))):
    tx, ty = -ny, nx
    pts = lambda d0, d1, u0, u1: [(C[0] + nx * d + tx * u, C[1] + ny * d + ty * u) for d, u in ((d0, u0), (d1, u0), (d1, u1), (d0, u1))]
    fu = Q + 0.2 if ny else Q - QD - 0.3                                                           # the front and back take the corners
    wu = Q if ny else Q - 0.6
    K.solid('whiteShade', pts(Q - QD - 0.3, Q + 0.2, -fu, fu), -0.2, 0.6)                            # its floor
    K.solid('white', pts(Q - 0.6, Q, -wu, wu), 0.55, 4.0)                                            # its back wall
    gap = e == 0
    n = 16
    for k in range(n + 1):
        u = -Q + QD + (2 * Q - 2 * QD) * k / n
        if gap and abs(u) < 3.0:
            continue
        x, y = C[0] + nx * (Q - QD) + tx * u, C[1] + ny * (Q - QD) + ty * u
        K.box('white', x - 0.3, y - 0.3, x + 0.3, y + 0.3, 0.55, 3.6)
    for k in range(18):                                                                            # the gilded Buddhas sitting along it
        u = -Q + 2.0 + (2 * Q - 4.0) * (k + 0.5) / 18
        if gap and abs(u) < 3.5:
            continue
        x, y = C[0] + nx * (Q - 1.2) + tx * u, C[1] + ny * (Q - 1.2) + ty * u
        K.blob('gold', x, y, 1.05, 0.55, 0.8)
        K.blob('gold', x - nx * 0.1, y - ny * 0.1, 1.8, 0.32, 1.1)
    prof = [(Q - QD - 1.0, 3.4), (Q - QD / 2, 5.6), (Q + 0.8, 3.4), (Q + 0.8, 3.15), (Q - QD / 2, 5.3), (Q - QD - 1.0, 3.15)]
    if ny:
        x0, x1 = C[0] - Q - 0.8, C[0] + Q + 0.8
        K.prism_x('tile', x0, x1, [(C[1] + ny * d, z) for d, z in prof])
    else:
        y0, y1 = C[1] - Q - 0.8, C[1] + Q + 0.8
        K.prism_y('tile', y0, y1, [(C[0] + nx * d, z) for d, z in prof])
K.box('white', C[0] - 3.2, C[1] - Q - 0.6, C[0] - 2.6, C[1] - Q + 0.05, 0.55, 5.4)                   # the gate through the front
K.box('white', C[0] + 2.6, C[1] - Q - 0.6, C[0] + 3.2, C[1] - Q + 0.05, 0.55, 5.4)
K.prism_x('tile', C[0] - 3.8, C[0] + 3.8, [(C[1] - Q - 1.6, 5.2), (C[1] - Q + 1.0, 7.4), (C[1] - Q + 3.6, 5.2), (C[1] - Q + 3.6, 4.95), (C[1] - Q + 1.0, 7.1),
                                            (C[1] - Q - 1.6, 4.95)])

# ------------------------------------------------------------------ palms outside, people
for k, (x, y) in enumerate(((-33.0, -12.0), (-32.0, 4.0), (32.0, -14.0), (31.0, 6.0), (-12.0, -32.0), (14.0, -32.0))):
    if PL.r(x, y) + 3.5 < PL.reach - 0.6:
        K.palm(x, y, rng.uniform(10.0, 13.0), name=f'palm{k}')
K.people([(rng.uniform(-3.0, 3.0), rng.uniform(-22.0, -17.5)) for _ in range(3)] + [(rng.uniform(-14.0, 14.0), rng.uniform(-15.0, -13.5)) for _ in range(3)] +
         [(rng.uniform(-2.0, 2.0), rng.uniform(-34.0, -28.0)) for _ in range(2)], PL.people_scale(), seed=1176)

K.build({'white': M['ntWhite'], 'whiteShade': M['ntWhiteShade'], 'gold': M['ntGold'], 'tile': M['ntTile'], 'dark': M['shadow'], 'palm': M['ntPalm']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('nakhon-si-thammarat')

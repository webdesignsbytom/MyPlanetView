# Ischigualasto / Talampaya in the high-quality look (hq.py, scenery.py): the two parks' sights in one canyon.
# Sheer red sandstone walls of Talampaya curve round a bend (scenery cliffs, one rock colour so only the ledges'
# shading shows, buttresses and gullies, talus and fallen blocks at the foot), facing the viewer; in the middle
# of the sandy floor Ischigualasto's El Hongo, the mushroom rock: a pale fluted stem worn thin under a broad,
# darker cap of harder sandstone, drawn far bigger than life so it reads on the map. Algarrobo trees in clumps
# and desert scrub in drifts on the floor, visitors on the sand. Drawn in tile units.
# Run: blender -b --factory-startup -P ischigualasto-talampaya.py -- ischigualasto-talampaya-1024.png 1024 ischigualasto-talampaya.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise
import math
import scenery as SC

setup(base=False)
S = 0.02
PW = Plan(S)
KW = Kit(PW)

# the canyon's wall: an arc from the front left round the back to the front right, high ground outside it
WALL = [(-1.32, -0.55), (-1.12, 0.1), (-0.72, 0.58), (-0.1, 0.8), (0.55, 0.66), (1.02, 0.25), (1.3, -0.35)]
land = Land(grass=('#c7a07a', '#bd956f'), earth='#c4a07a', cut='#a67d5a')
ROCK = '#ab4f31'
wall = cliff(land, WALL, height=0.62, seed=41, colours=(ROCK,) * 4, talus=ROCK, fade=0.16, back=None)
land.build(rings=340, segs=1100)

# El Hongo: a revolved profile (tile units: radius, height above the ground), oval in plan. The stem rough
# weathered buff-grey rock, worn thin by noise stretched upright; the cap a flat, tilted slab of darker
# grey-red sandstone, its edge ragged and eroded by noise at three scales, its top lumpy. Never a smooth
# turned shape.
HX, HY = 0.0, 0.02
HZ = land.z(HX, HY) - 0.03
STEM = [(0.17, 0.0), (0.13, 0.04), (0.095, 0.09), (0.075, 0.15), (0.066, 0.21), (0.07, 0.26), (0.085, 0.3),
        (0.12, 0.33)]
CAP = [(0.2, 0.35), (0.245, 0.368), (0.258, 0.392), (0.25, 0.418), (0.215, 0.436), (0.165, 0.447),
       (0.105, 0.455), (0.045, 0.459)]
TOP = 0.461
CAP_Z = 0.33
PROF = []
for P0, P1 in zip(STEM + CAP[:-1], STEM[1:] + CAP):
    for t in (0.0, 1.0 / 3.0, 2.0 / 3.0):
        PROF.append((P0[0] + (P1[0] - P0[0]) * t, P0[1] + (P1[1] - P0[1]) * t))
PROF.append(CAP[-1])
NA = 160


def hn(x, y, z):
    return mnoise.noise(Vector((x, y, z)))


V, F, MI = [], [], []
rows = []
for j, (r, z) in enumerate(PROF):
    row = []
    for i in range(NA):
        a = 2 * math.pi * i / NA
        ca, sa = math.cos(a), math.sin(a)
        if z < CAP_Z:
            w = 1.0 + 0.18 * hn(ca * 3.0, sa * 3.0, z * 2.5 + 1.3) + 0.09 * hn(ca * 9.0, sa * 9.0, z * 5.0 + 7.1) \
                + 0.04 * hn(ca * 20.0, sa * 20.0, z * 14.0 + 3.3)
            ox = oy = 0.0
            zz = z + 0.004 * hn(ca * 12.0, sa * 12.0, z * 20.0)
        else:
            w = 1.0 + 0.16 * hn(ca * 2.2, sa * 2.2, 4.4) + 0.09 * hn(ca * 6.0, sa * 6.0, 2.2) \
                + 0.05 * hn(ca * 15.0, sa * 15.0, z * 30.0 + 6.0)
            ox, oy = 0.02, -0.01
            zz = z + 0.03 * ca * min(1.0, (z - CAP_Z) / 0.04) + 0.011 * hn(ca * 8.0 * r / 0.25, sa * 8.0 * r / 0.25, z * 20.0 + 3.0)
        rx, ry = r * w * (1.25 if z >= CAP_Z - 0.02 else 1.08), r * w * (0.92 if z >= CAP_Z - 0.02 else 1.0)
        row.append(len(V))
        V.append((HX + ox + rx * ca, HY + oy + ry * sa, G + HZ + zz))
    rows.append(row)
for j in range(len(rows) - 1):
    cap = PROF[j][1] >= CAP_Z + 0.004
    for i in range(NA):
        k = (i + 1) % NA
        F.append((rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]))
        MI.append(1 if cap else 0)
V.append((HX + 0.02, HY - 0.01, G + HZ + TOP))
for i in range(NA):
    F.append((rows[-1][i], rows[-1][(i + 1) % NA], len(V) - 1))
    MI.append(1)
hongo = SC._mesh('itHongo', V, F, [scenery_rock('itStem', '#b5a088', dark='#9c8670', scale=0.03, bump=0.9),
                                   scenery_rock('itCap', '#7d5a4c', dark='#694a3e', scale=0.03, bump=0.9)], MI, smooth=True)

# fallen cap blocks and stones round its foot
import random
rng = random.Random(5)
BV, BF = [], []
nb = 0
while nb < 26:
    a = rng.uniform(0, 2 * math.pi)
    d = rng.uniform(0.2, 0.42)
    x, y = HX + d * math.cos(a), HY + d * math.sin(a)
    r = rng.uniform(0.012, 0.03) * (1.6 if nb < 4 else 1.0)
    SC._block(BV, BF, x, y, land.ground(x, y, 0.6 * r) - r * 0.3, r, rng)
    nb += 1
SC._mesh('itBlocks', BV, BF, [scenery_rock('itBlock', '#9a6a4c', dark='#86593e', scale=0.05)], None, smooth=False)


def inside(x, y):
    """How far inside the canyon's floor a point lies (tile units; below 0 under or behind the wall)."""
    k, d, _ = wall.frame(x, y)
    return wall.bk[k] - wall.wf[k] - wall.tw[k] - d


def clumps(x, y):
    off = (math.hypot(x - HX, y - HY) - 0.48) / 0.1
    return min((mnoise.noise(Vector((x * 2.2, y * 2.2, 5.5))) + 0.1) * 7.0, (inside(x, y) - 0.05) / 0.2, off)


def behind(x, y):
    """How far behind the wall's brink a point lies, on the plateau (tile units; below 0 in front of it)."""
    k, d, _ = wall.frame(x, y)
    return d - wall.bk[k]


def scrub(x, y):
    return min((mnoise.noise(Vector((x * 2.6, y * 2.6, 8.5))) + 0.15) * 7.0, (behind(x, y) - 0.06) / 0.12)


wood(land, clumps, kind='broadleaf', size=0.05, density=2.0, cap=90, seed=3, colours=('#6f7a45', '#7c8550', '#626c3c'), gaps=0.1, edge=0.0)
wood(land, scrub, kind='broadleaf', size=0.034, density=1.8, cap=140, seed=13, colours=('#76794a', '#6b7044', '#818453'), gaps=0.1, edge=0.0)
grass_drifts(land, lambda x, y: (behind(x, y) - 0.04) / 0.08, size=0.03, density=1.6, cap=520, seed=19,
             colours=('#9a9256', '#8f8a55', '#a59d62'))
grass_drifts(land, lambda x, y: (math.hypot(x - HX, y - HY) - 0.3) / 0.1, size=0.026, cap=420, seed=8,
             colours=('#9a9256', '#8a8a52', '#a8a066'))

spots = []
for x, y in ((-0.62, -0.12), (-0.56, -0.18), (0.6, -0.3), (0.12, -0.72)):
    spots.append((x / S, y / S, land.z(x, y) / S))
KW.people(spots, PW.people_scale(1.5), seed=17132555)
KW.build({'dark': material('itShade', '#2d2621', 0.95)}, 'itPeople')

render('ischigualasto-talampaya')

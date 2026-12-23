# Si Thep (Thailand) in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: Khao
# Khlang Nok, the great laterite stupa of the Dvaravati city, 64 metres a side and about 20 high. Its
# terraces step up in six tiers, each square with its corners stepped in; round the lowest run the false
# niches, little shrines in relief between pilasters; a steep stair climbs the middle of every face
# between its low side walls to the top, where the ruined brick base of the stupa's dome still stands.
# Round it the mown lawn, two low ruined laterite foundations of the lesser monuments, the gravel path
# to the stair, groups of trees behind and at the sides, visitors on the path, the stairs and the top.
# Run: blender -b --factory-startup -P si-thep.py -- si-thep-1024.png 1024 si-thep.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(1500)
PL = Plan(0.028, origin=(0.0, -3.0))
S = PL.S
M['stGrass'] = material('stGrass', '#86ad55', 0.9, vary='#77a04b', vary_scale=6, bump=0.3, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['stGrass']
M['stLaterite'] = cavity(ashlar('stLaterite', '#a86c4a', '#8a553a', '#8f5a3e', 1.7, 0.6, S, rough=0.92), 0.04, 0.45)   # big rough laterite blocks, never brick-like
M['stOld'] = cavity(ashlar('stOld', '#8f644b', '#735039', '#7a5640', 1.4, 0.55, S, rough=0.92), 0.04, 0.4)
M['stBrick'] = cavity(banded(material('stBrick', '#b0613f', 0.88, vary='#984f33', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.3 * S)), 'Z', 0.628 / (0.09 * S), 0.3), 0.03, 0.45)
M['stDark'] = material('stDark', '#3a2419', 0.95)
M['stPath'] = material('stPath', '#c49a72', 0.9, vary='#b58b63', vary_scale=60, bump=0.3, bump_scale=600)
K = Kit(PL)


def rot(k, x, y):
    """(x, y) on the south face (normal -y), turned to face k: 0 south, 1 east, 2 north, 3 west."""
    for _ in range(k % 4):
        x, y = -y, x
    return x, y


# ------------------------------------------------------------------ the terraces: six square tiers, their corners stepped in, a slot for each stair
TIERS = [(32.0, 3.6), (27.5, 7.0), (23.0, 10.2), (18.5, 13.2), (14.0, 16.0), (10.0, 18.2)]   # half-size, top
W = 3.85                                               # the stair's half-width with its side walls
U_FOOT, Z_TOP = -37.0, TIERS[-1][1]
U_TOP = -TIERS[-1][0] + 0.5
SLOPE = Z_TOP / (U_TOP - U_FOOT)


def stair_u(z):
    """Where the stair's surface reaches height z, along its face's axis."""
    return U_FOOT + z / SLOPE


z0 = -0.2
for i, (a, top) in enumerate(TIERS):
    e = 0.13 * a
    dep = max(0.0, stair_u(top) + a)                  # how deep the stair's slot runs into this tier
    face = [(-a + e, -a), (-W, -a), (-W, -a + dep), (W, -a + dep), (W, -a), (a - e, -a), (a - e, -a + e)]
    outline = [rot(k, x, y) for k in range(4) for x, y in face]
    K.solid('lat', outline, z0, top)
    K.band('lat', outline, top - 0.25, top, 0.12)     # the coping round each terrace
    z0 = top - 0.3

# ------------------------------------------------------------------ the false niches round the lowest tier: little shrines in relief between pilasters
A0, E0 = TIERS[0][0], 0.13 * TIERS[0][0]
for k in range(4):
    nx, ny = rot(k, 0.0, -1.0)
    u = -A0 + E0 + 1.6
    while u < A0 - E0 - 1.4:
        if abs(u) > W + 1.6:
            x, y = rot(k, u, -A0)
            K.opening('dark', x, y, 0.7, 1.25, 1.9, nx, ny, 'rect', 0.35)
            K.relief('lat', x, y, nx, ny, -0.05, 0.22, [(-1.05, 2.7), (1.05, 2.7), (0.0, 3.35)])    # its little roof
            pu = u + 1.7
            if abs(pu) > W + 0.8 and pu < A0 - E0 - 0.4:
                px, py = rot(k, pu, -A0)
                K.relief('lat', px, py, nx, ny, -0.05, 0.18, [(-0.28, 0.0), (0.28, 0.0), (0.28, 3.3), (-0.28, 3.3)])   # a pilaster
        u += 3.4

# ------------------------------------------------------------------ the stairs: one up the middle of every face, between low side walls
STEP = 0.42
prof = [(U_FOOT, -0.2), (U_FOOT, 0.0)]
for j in range(int(Z_TOP / STEP)):
    u1 = U_FOOT + (j + 1) * STEP / SLOPE
    prof += [(u1, j * STEP), (u1, (j + 1) * STEP)]
prof += [(U_TOP + 1.0, Z_TOP), (U_TOP + 1.0, -0.2)]
side = [(U_FOOT - 0.3, -0.2), (U_FOOT - 0.3, 0.95), (U_TOP, Z_TOP + 0.95), (U_TOP + 1.0, Z_TOP + 0.95), (U_TOP + 1.0, -0.2)]
for k in range(4):
    bm = K.bm('lat')
    add_prism(bm, [bm.verts.new(PL.p(*rot(k, -3.2, u), z)) for u, z in prof], [bm.verts.new(PL.p(*rot(k, 3.2, u), z)) for u, z in prof])
    for x0, x1 in ((-W, -3.2), (3.2, W)):
        bm = K.bm('lat')
        add_prism(bm, [bm.verts.new(PL.p(*rot(k, x0, u), z)) for u, z in side], [bm.verts.new(PL.p(*rot(k, x1, u), z)) for u, z in side])

# ------------------------------------------------------------------ the top: the ruined brick base of the stupa's dome
lathe('stDomeBase', M['stBrick'], [(pr * S, pz * S) for pr, pz in ((6.8, 0.0), (6.8, 1.1), (6.3, 1.3), (5.6, 1.4), (5.6, 2.3), (5.0, 2.55), (4.2, 2.6), (0.0, 2.6))],
      PL.p(0.0, 0.0, Z_TOP - 0.1), segs=48)
for t in range(9):                                     # broken courses of the dome's start, uneven round its rim
    a = 2 * math.pi * t / 9 + rng.uniform(-0.15, 0.15)
    K.turned_box('brick', 4.6 * math.cos(a), 4.6 * math.sin(a), rng.uniform(1.6, 2.6), 0.9, Z_TOP + 2.4, Z_TOP + 2.4 + rng.uniform(0.4, 1.3), a + math.pi / 2)


# ------------------------------------------------------------------ the lesser monuments' low ruined foundations in the lawn
def ruin(cx, cy, half, h, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    sq = [(-half, -half), (half, -half), (half, half), (-half, half)]
    K.solid('old', [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in sq], -0.2, h)
    K.solid('old', [(cx + 0.62 * (x * ca - y * sa), cy + 0.62 * (x * sa + y * ca)) for x, y in sq], h - 0.1, h + 0.7)
    for _ in range(4):                                  # a few fallen blocks
        bx, by = cx + rng.uniform(-half - 1.5, half + 1.5), cy + rng.uniform(-half - 1.5, half + 1.5)
        if max(abs((bx - cx) * ca + (by - cy) * sa), abs(-(bx - cx) * sa + (by - cy) * ca)) > half + 0.4:
            K.turned_box('old', bx, by, 0.9, 0.5, -0.1, 0.35, rng.uniform(0.0, math.pi))


ruin(-41.0, -19.0, 3.6, 1.3, 0.12)
ruin(29.0, -40.0, 3.0, 1.1, -0.2)

# ------------------------------------------------------------------ the path to the south stair, groups of trees behind and at the sides, visitors
slab('stPathMain', M['stPath'], [PL.xy(x, y) for x, y in ((-2.8, -52.0), (2.8, -52.0), (2.8, U_FOOT - 0.2), (-2.8, U_FOOT - 0.2))], G - 0.002, G + 0.002, margin=0.006, ground=False)


def keep_clear(x, y, r):
    """True where a tree must not stand: on or near the stupa, in front of its two faces to the camera, on the path, on the ruins."""
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S + 1.0
    if abs(xm) < 36.0 + m and abs(ym) < 36.0 + m:
        return True
    if ym < 6.0 and xm < 6.0:                            # the open lawn in front
        return True
    if math.hypot(xm - 29.0, ym + 40.0) < 5.0 + m:
        return True
    return abs(xm) < 5.0 + m and ym < 0.0


wood(area=None, kind='broadleaf', size=0.1, cap=70, seed=9, avoid=keep_clear, colours=('#4f7d34', '#5d8a3a', '#46702e'))


def on_stair(u):
    return (u - U_FOOT) * SLOPE - 0.25


K.people([(-0.8, -48.0), (0.9, -45.5), (-1.2, -41.0), (1.4, -39.0), (3.5, -38.5),
          (-0.9, -32.0, on_stair(-32.0)), (1.1, -27.0, on_stair(-27.0)), (-0.6, -19.0, on_stair(-19.0)),
          (-7.5, -8.0, Z_TOP), (8.0, -5.0, Z_TOP), (6.5, 7.5, Z_TOP),
          (-34.5, -10.0, TIERS[0][1]), (-33.0, -36.0), (-38.0, -26.0), (22.0, -41.0)],
         PL.people_scale(1.5), seed=1500)

K.build({'lat': M['stLaterite'], 'old': M['stOld'], 'brick': M['stBrick'], 'dark': M['stDark']})
render('si-thep')

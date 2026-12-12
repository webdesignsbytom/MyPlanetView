# Palmyra in the high-quality look (hq.py), laid out in metres (drawn closer together, to fit): the
# oasis city's ruins in golden limestone on the pale desert floor; the Monumental Arch with its three
# arched passages, pilasters and niches; the Great Colonnade running back from it, its two rows of
# columns with their brackets for statues and lengths of entablature still on top, the shops' broken
# walls behind; the Tetrapylon's four groups of pink granite columns on their pedestals; the theatre's
# seats; the Temple of Bel on its stepped platform, the cella crowned with stepped merlons round its
# great doorway, among the columns of its peristyle; the tower tombs, and the Arab castle on its peak
# behind; fallen drums in the sand, the palms of the oasis, camels and people. (The arch, the temple
# and the tower tombs are shown as they stood before 2015.)
# Run: blender -b --factory-startup -P palmyra.py -- palmyra-1024.png 1024 palmyra.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='sand')
rng = random.Random(273)
M['pal'] = material('palStone', '#d4a46a', 0.75, vary='#c6955c', vary_scale=14, bump=0.12, bump_scale=200)
M['palLight'] = material('palLight', '#e3bd88', 0.72, vary='#d7af78', vary_scale=14, bump=0.1, bump_scale=200)
M['palShade'] = material('palShade', '#c08b55', 0.8, vary='#b27e4b', vary_scale=14, bump=0.14, bump_scale=200)
M['tomb'] = material('palTomb', '#c9a173', 0.82, vary='#bb9366', vary_scale=12, bump=0.16, bump_scale=180)
M['castle'] = material('palCastle', '#bfa27a', 0.85, vary='#b0936c', vary_scale=10, bump=0.2, bump_scale=160)
M['granitePink'] = material('palGranite', '#b9837a', 0.5, vary='#a9736b', vary_scale=40, bump=0.06, bump_scale=300)
M['recess'] = material('palRecess', '#5f4431', 0.85)
M['desert'] = material('palDesert', '#ddd1b8', 0.9, vary='#d0c3a6', vary_scale=5, bump=0.2, bump_scale=300)
M['hill'] = material('palRock', '#a08561', 0.9, vary='#86704f', vary_scale=3, bump=0.6, bump_scale=40)
M['boulder'] = material('palBoulder', '#9a8160', 0.9, vary='#8a7254', vary_scale=6, bump=0.5, bump_scale=90)
M['hillFlat'] = material('palHillFlat', '#c9b38d', 0.9, vary='#bca57f', vary_scale=4, bump=0.3, bump_scale=60)
M['orchestra'] = masonry('palOrchestra', '#e0cfae', '#c4b18e', scale=140, rough=0.8, vary='#d6c4a2')
M['palmTrunk'] = material('palmTrunk', '#7a5a3a', 0.85, vary='#6a4c30', vary_scale=30, bump=0.3, bump_scale=200)
M['frond'] = material('palmFrond', '#4f8a3a', 0.8, vary='#5d9a45', vary_scale=14)
M['scrub'] = material('palScrub', '#98a068', 0.9, vary='#8a9060', vary_scale=10, bump=0.3, bump_scale=90)
M['camel'] = material('camel', '#b98a55', 0.85, vary='#a97b48', vary_scale=30)
M['rug'] = material('camelRug', '#b23a30', 0.8)

S = 0.0155             # metres to the tile's units
YO = -14.0
Z0 = G + 0.004
R_MAX = (PLINTH_R - 0.05) / S


def P(x, y, z):
    return Vector((x * S, (y + YO) * S, Z0 + z * S))


def smooth(e0, e1, v):
    t = min(1.0, max(0.0, (v - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# the Great Colonnade's line: s along it from the arch, o across it
PH = math.radians(117.0)
D = Vector((math.cos(PH), math.sin(PH), 0.0))
T = Vector((D.y, -D.x, 0.0))
A0 = Vector((8.0, -34.0, 0.0))
ANG = math.atan2(T.y, T.x)


def Q(s, o, origin=A0):
    v = origin + D * s + T * o
    return v.x, v.y


CX, CY, CZ = -50.0, 52.0, 36.0    # the castle's hilltop


def ground(x, y):
    """The desert's height in metres: flat, with the castle's peak and low rises at the back."""
    dx, dy = (x - CX) / 1.1, y - CY
    a = math.atan2(dy, dx)
    d = math.hypot(dx, dy) * (1.0 + 0.13 * math.sin(5.0 * a + 1.0) + 0.08 * math.sin(11.0 * a + 2.0))
    h = CZ * (1.0 - smooth(8.0, 23.0, d)) ** 1.5
    h += 8.0 * math.exp(-((x - 4.0) / 26.0) ** 2 - ((y - 84.0) / 9.0) ** 2)
    h += 1.6 * math.sin(x / 4.0 + y / 9.0) * math.cos(y / 5.0 - x / 11.0) * smooth(2.0, 10.0, h) * smooth(36.0, 30.0, h)
    r = math.hypot(x, y + YO)
    return h * smooth(R_MAX - 1.0, R_MAX - 22.0, r)


BEFORE = set(bpy.data.objects)


def H(x, y):
    return (Z0 - G) + ground(x / S, y / S - YO) * S


def pick(z, nz, x, y):
    if z < 0.004:
        return 0
    return 2 if nz < 0.86 else 1


terrain('desert', H, [M['desert'], M['hillFlat'], M['hill']], pick, rings=140, segs=400)

GLASS, DARK, NICHE = [], [], []


def win(x, y, z, w, h, nrm, shape='rect', kind='dark'):
    c = P(x, y, 0)
    {'dark': DARK, 'glass': GLASS, 'niche': NICHE}[kind].append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))


def cone(bm, x, y, z0, z1, r0, r1, segs=12):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)))


def obox(bm, x, y, z0, z1, wu, wv, ang=ANG):
    """A box at (x, y) from z0 to z1, wu along the angle `ang`, wv across it."""
    m = Matrix.Translation(P(x, y, (z0 + z1) / 2)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((wu * S, wv * S, (z1 - z0) * S, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def blk(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


SHAFT, CAPS, GRAN, LIGHT = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()


def col(x, y, z0, h, r, shaft=None, ang=ANG, console=None):
    """A Corinthian column: square plinth, base, tapering shaft, flaring capital and abacus; a bracket
    for a statue two thirds up, pointing `console` (a unit vector) when given."""
    shaft = SHAFT if shaft is None else shaft
    obox(CAPS, x, y, z0, z0 + 0.05 * h, 2.7 * r, 2.7 * r, ang)
    cone(CAPS, x, y, z0 + 0.05 * h, z0 + 0.09 * h, 1.25 * r, 1.05 * r)
    cone(shaft, x, y, z0 + 0.09 * h, z0 + 0.86 * h, r, 0.88 * r)
    cone(CAPS, x, y, z0 + 0.86 * h, z0 + 0.96 * h, 0.9 * r, 1.42 * r)
    obox(CAPS, x, y, z0 + 0.96 * h, z0 + h, 3.0 * r, 3.0 * r, ang)
    if console is not None:
        cx, cy = x + console.x * (r + 0.35), y + console.y * (r + 0.35)
        obox(CAPS, cx, cy, z0 + 0.6 * h, z0 + 0.6 * h + 0.45, 0.5, 0.7, math.atan2(console.y, console.x) + math.pi / 2)
        obox(CAPS, cx, cy, z0 + 0.6 * h + 0.45, z0 + 0.6 * h + 0.6, 0.7, 0.9, math.atan2(console.y, console.x) + math.pi / 2)


def stump(x, y, z0, hs, r, ang=ANG):
    obox(CAPS, x, y, z0, z0 + 0.45, 2.7 * r, 2.7 * r, ang)
    cone(SHAFT, x, y, z0 + 0.45, z0 + hs, r, r * 0.97)


DRUMS = bmesh.new()


def drum(x, y, r, length, rot):
    m = Matrix.Translation(P(x, y, r * 0.85)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    bmesh.ops.create_cone(DRUMS, cap_ends=True, segments=12, radius1=r * S, radius2=r * S, depth=length * S, matrix=m)


FOOT = []


def free(x, y, room=2.0):
    return all(not (x0 - room < x < x1 + room and y0 - room < y < y1 + room) for x0, x1, y0, y1 in FOOT)


# ------------------------------------------------------------------ the Monumental Arch (drawn 1.15 times its size)
ARCH_BEFORE = set(bpy.data.objects)
NICHE_BEFORE = len(NICHE)
def PT(u, v, z):
    c = A0 + T * u + D * v
    return P(c.x, c.y, z)


def bay(bm, u0, u1, uc, a, zs, top, v0, v1, steps=16):
    pts = [(u0, -0.1), (uc - a, -0.1), (uc - a, zs)]
    for k in range(1, steps):
        th = math.pi - math.pi * k / steps
        pts.append((uc + a * math.cos(th), zs + a * math.sin(th)))
    pts += [(uc + a, zs), (uc + a, -0.1), (u1, -0.1), (u1, top), (u0, top)]
    add_prism(bm, [bm.verts.new(PT(u, v0, z)) for u, z in pts], [bm.verts.new(PT(u, v1, z)) for u, z in pts])


OPEN = ((-8.85, 1.75, 4.8), (0.0, 3.3, 7.4), (8.85, 1.75, 4.8))     # each passage's middle, half-width and spring
AV = 2.8                                                            # half the arch's depth
bm = bmesh.new()
bay(bm, -12.5, -5.2, -8.85, 1.75, 4.8, 13.0, -AV, AV)
bay(bm, -5.2, 5.2, 0.0, 3.3, 7.4, 13.0, -AV, AV)
bay(bm, 5.2, 12.5, 8.85, 1.75, 4.8, 13.0, -AV, AV)
finish('arch', bm, M['pal'], smooth_sides=False)
FOOT.append((A0.x - 16, A0.x + 16, A0.y - 16, A0.y + 16))

bm = bmesh.new()
for u0, u1 in ((-12.5, -10.6), (-7.1, -3.3), (3.3, 7.1), (10.6, 12.5)):        # the piers' base course
    x, y = Q(0, (u0 + u1) / 2)
    obox(bm, x, y, -0.1, 0.9, u1 - u0, 6.4)
for u in (-11.55, -5.2, 5.2, 11.55):
    for v in (-1, 1):
        x, y = Q(v * (AV + 0.2), u)
        obox(bm, x, y, 0.9, 12.4, 1.0, 0.4)                                 # pilasters
        x, y = Q(v * (AV + 0.3), u)
        obox(bm, x, y, 12.4, 13.0, 1.5, 0.6)                                # their capitals
for u0, u1, zs in ((-12.5, -10.6, 4.8), (-7.1, -3.3, 4.8), (3.3, 7.1, 4.8), (10.6, 12.5, 4.8), (-7.1, -3.3, 7.4), (3.3, 7.1, 7.4)):
    x, y = Q(0, (u0 + u1) / 2)
    obox(bm, x, y, zs - 0.35, zs, u1 - u0, 6.0)                              # the imposts
x, y = Q(0, 0)
obox(bm, x, y, 13.0, 14.0, 25.4, 6.1)                                         # architrave and frieze
obox(bm, x, y, 14.0, 14.7, 26.4, 7.0)                                         # cornice
finish('archTrim', bm, M['palLight'], smooth_sides=False)
bm = bmesh.new()
x, y = Q(0, 0)
obox(bm, x, y, 14.7, 16.0, 12.0, 5.2)                                         # the attic over the middle
for u in (-4.6, -2.2, 2.6, 5.0):
    xx, yy = Q(0, u)
    obox(bm, xx, yy, 16.0, 16.0 + rng.uniform(0.3, 0.9), 1.6, 5.0)
finish('archAttic', bm, M['palShade'], smooth_sides=False)
for k, (uc, a, zs) in enumerate(OPEN):
    for v in (-1, 1):
        tube(f'archivolt{k}{v}', M['palLight'], [PT(uc + (a + 0.45) * math.cos(th), v * (AV + 0.12), zs + (a + 0.45) * math.sin(th)) for th in (math.pi * j / 20 for j in range(21))], 0.32 * S)
for uc in (-8.85, 8.85):
    for v in (-1, 1):
        x, y = Q(v * (AV + 0.06), uc)
        win(x, y, 7.0, 1.5, 3.6, (v * D.x, v * D.y), shape='round', kind='niche')

AK = 1.15
AC = P(A0.x, A0.y, 0.0)
SCALE = Matrix.Translation(AC) @ Matrix.Scale(AK, 4) @ Matrix.Translation(-AC)
for ob in set(bpy.data.objects) - ARCH_BEFORE:
    ob.matrix_world = SCALE @ ob.matrix_world
for i in range(NICHE_BEFORE, len(NICHE)):
    x, y, z, w, h, nrm, shape = NICHE[i]
    q = SCALE @ Vector((x, y, z))
    NICHE[i] = (q.x, q.y, q.z, w * AK, h * AK, nrm, shape)

# ------------------------------------------------------------------ the Great Colonnade, its shops, the Tetrapylon
STAND = {
    -1: 'SSSSSSSsSSSSgsSS',
    1: 'SSSSgSSSSSsSSSsS',
}
ENT = {-1: ((0, 5), (8, 11)), 1: ((0, 3), (5, 9))}
SPACING, START = 3.7, 5.0
for side in (-1, 1):
    inward = -T * side
    for i, c in enumerate(STAND[side]):
        s = START + SPACING * i
        x, y = Q(s, side * 5.6)
        if c == 'S':
            col(x, y, 0.0, 9.6, 0.52, console=inward)
        elif c == 's':
            stump(x, y, 0.0, rng.uniform(1.0, 3.2), 0.47)
            drum(x + inward.x * 2.5 + rng.uniform(-1, 1), y + inward.y * 2.5 + rng.uniform(-1, 1), 0.47, rng.uniform(1.0, 1.6), rng.uniform(0, math.pi))
        elif c == 'g':
            drum(x - inward.x * 2.6, y - inward.y * 2.6, 0.47, 1.4, rng.uniform(0, math.pi))
    bm = bmesh.new()
    for i0, i1 in ENT[side]:
        s0, s1 = START + SPACING * i0 - 0.8, START + SPACING * i1 + 0.8
        x, y = Q((s0 + s1) / 2, side * 5.6)
        a = math.atan2(D.y, D.x)
        obox(bm, x, y, 9.6, 10.6, s1 - s0, 1.3, a)
        obox(bm, x, y, 10.6, 11.15, s1 - s0, 1.15, a)
        obox(bm, x, y, 11.15, 11.6, s1 - s0 + 0.4, 1.7, a)
    finish(f'entablature{side}', bm, M['palLight'], smooth_sides=False)
for s in (75.0, 78.7):
    for side in (-1, 1):
        x, y = Q(s, side * 5.6)
        if (s, side) == (78.7, 1):
            stump(x, y, 0.0, 2.2, 0.47)
        else:
            col(x, y, 0.0, 9.6, 0.52, console=-T * side)
# the shops' broken walls behind the porticoes, and their cross walls
bm = bmesh.new()
a = math.atan2(D.y, D.x)
for side in (-1, 1):
    for s0, s1 in ((4.0, 55.0), (73.0, 80.0)):
        s = s0
        while s < s1:
            ln = min(s1 - s, rng.uniform(5.0, 11.0))
            if rng.random() < 0.82:
                x, y = Q(s + ln / 2, side * 12.0)
                obox(bm, x, y, -0.1, rng.uniform(1.2, 3.6), ln, 0.9, a)
            s += ln + rng.uniform(0.0, 1.5)
        for s in [s0 + 6.0 * k for k in range(int((s1 - s0) / 6.0))]:
            if rng.random() < 0.6:
                x, y = Q(s, side * 9.6)
                obox(bm, x, y, -0.1, rng.uniform(0.8, 2.0), 0.7, 4.0, a)
finish('shopWalls', bm, M['palShade'], smooth_sides=False)
for side in (-1, 1):
    for k in range(9):
        s = rng.uniform(6.0, 54.0)
        x, y = Q(s, side * rng.uniform(7.0, 10.5))
        drum(x, y, 0.47, rng.uniform(0.9, 1.7), rng.uniform(0, math.pi))
for k in range(18):                 # the colonnade's footprint, for placing things round it
    x, y = Q(4.0 + 4.6 * k, 0.0)
    FOOT.append((x - 13.0, x + 13.0, y - 13.0, y + 13.0))

TC = Vector(Q(62.0, 0.0)) .to_3d()
bm = bmesh.new()
obox(bm, TC.x, TC.y, -0.1, 0.6, 24.0, 24.0)
obox(bm, TC.x, TC.y, 0.6, 1.2, 22.6, 22.6)
finish('tetraPlatform', bm, M['palLight'], smooth_sides=False)
bm = bmesh.new()
for ps in (-1, 1):
    for po in (-1, 1):
        px, py = Q(62.0 + ps * 6.2, po * 6.2)
        obox(bm, px, py, 1.2, 4.4, 4.8, 4.8)
        obox(bm, px, py, 4.4, 4.8, 5.3, 5.3)
        for cs in (-1, 1):
            for co in (-1, 1):
                cx, cy = Q(62.0 + ps * 6.2 + cs * 1.65, po * 6.2 + co * 1.65)
                col(cx, cy, 4.8, 8.4, 0.42, shaft=GRAN)
        obox(bm, px, py, 13.2, 14.4, 5.0, 5.0)
        obox(bm, px, py, 14.4, 14.9, 5.6, 5.6)
finish('tetraPedestals', bm, M['palLight'], smooth_sides=False)
FOOT.append((TC.x - 16, TC.x + 16, TC.y - 16, TC.y + 16))

# ------------------------------------------------------------------ the theatre
TX, TY = -44.0, -30.0


def half_ring(bm, r0, r1, z0, z1, n=36):
    inner = [(TX + r0 * math.cos(math.pi * k / n), TY + r0 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    outer = [(TX + r1 * math.cos(math.pi * k / n), TY + r1 * math.sin(math.pi * k / n)) for k in range(n, -1, -1)]
    pts = inner + outer
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


bm = bmesh.new()
for k in range(10):
    half_ring(bm, 6.0 + 1.0 * k, 6.0 + 1.0 * (k + 1), -0.1, 0.6 + 0.55 * k)
finish('cavea', bm, M['palLight'], smooth_sides=False)
bm = bmesh.new()
half_ring(bm, 16.0, 17.2, -0.1, 7.0)
for k in range(1, 5):           # the stairs up the seats
    a = math.pi * k / 5
    for j in range(10):
        r = 6.5 + 1.0 * j
        obox(bm, TX + r * math.cos(a), TY + r * math.sin(a), -0.1, 0.66 + 0.55 * j, 1.0, 0.8, a)
finish('caveaWall', bm, M['palShade'], smooth_sides=False)
slab('orchestra', M['orchestra'], [tuple(P(TX + 6.0 * math.cos(math.pi * k / 24), TY + 6.0 * math.sin(math.pi * k / 24), 0).xy) for k in range(25)], G - 0.002, Z0 + 0.1 * S)
blk('stage', M['pal'], TX - 12.0, TX + 12.0, TY - 5.0, TY - 0.2, -0.1, 1.3)
blk('stageWall', M['palShade'], TX - 13.0, TX + 13.0, TY - 7.0, TY - 5.6, -0.1, 3.2)
for k in range(7):
    x = TX - 10.5 + 3.5 * k
    if k in (2, 5):
        stump(x, TY - 4.4, 1.3, 1.6, 0.38, ang=0.0)
    else:
        col(x, TY - 4.4, 1.3, 6.2, 0.38, ang=0.0)
for dx in (-7.0, 0.0, 7.0):
    win(TX + dx, TY - 7.06, 0.0, 2.0 if dx else 2.8, 2.8 if dx else 3.2, (0, -1), shape='rect', kind='dark')
FOOT.append((TX - 19, TX + 19, TY - 9, TY + 19))

# ------------------------------------------------------------------ the Temple of Bel
BX, BY = 40.0, 30.0
blk('belStep0', M['palLight'], BX - 28.6, BX + 28.6, BY - 17.0, BY + 17.0, -0.1, 0.8)
blk('belStep1', M['palLight'], BX - 27.8, BX + 27.8, BY - 16.2, BY + 16.2, 0.8, 1.6)
blk('belStep2', M['palLight'], BX - 27.0, BX + 27.0, BY - 15.5, BY + 15.5, 1.6, 2.4)
blk('cella', M['pal'], BX - 19.5, BX + 19.5, BY - 7.0, BY + 7.0, 2.3, 16.2)
blk('cellaFrieze', M['palLight'], BX - 19.9, BX + 19.9, BY - 7.4, BY + 7.4, 15.4, 16.6)
blk('cellaCornice', M['palLight'], BX - 20.3, BX + 20.3, BY - 7.8, BY + 7.8, 16.6, 17.1)
bm = bmesh.new()
for k in range(10):             # pilasters on the long walls
    x = BX - 17.5 + 35.0 * k / 9
    for sy in (-1, 1):
        obox(bm, x, BY + sy * 7.15, 2.4, 15.4, 0.9, 0.3, 0.0)
for k in range(4):
    y = BY - 5.0 + 10.0 * k / 3
    for sx in (-1, 1):
        obox(bm, BX + sx * 19.65, y, 2.4, 15.4, 0.3, 0.9, 0.0)
finish('cellaPilasters', bm, M['palLight'], smooth_sides=False)
bm = bmesh.new()


def merlon(x, y, ang):
    for j, (w, z0) in enumerate(((1.6, 17.1), (1.1, 17.65), (0.6, 18.2))):
        obox(bm, x, y, z0, z0 + 0.55, w, 0.6, ang)


for k in range(20):
    x = BX - 19.0 + 38.0 * k / 19
    merlon(x, BY - 7.5, 0.0)
    merlon(x, BY + 7.5, 0.0)
for k in range(1, 7):
    y = BY - 7.5 + 15.0 * k / 7
    merlon(BX - 19.9, y, math.pi / 2)
    merlon(BX + 19.9, y, math.pi / 2)
finish('merlons', bm, M['palLight'], smooth_sides=False)
DX = BX + 5.0                                   # the great doorway, off-centre on the long side
blk('doorFrame', M['palLight'], DX - 3.4, DX + 3.4, BY - 7.55, BY - 6.9, 2.4, 12.2)
blk('doorLintel', M['palLight'], DX - 4.3, DX + 4.3, BY - 8.0, BY - 6.9, 12.2, 13.4)
blk('doorCornice', M['palLight'], DX - 4.8, DX + 4.8, BY - 8.4, BY - 6.9, 13.4, 13.9)
win(DX, BY - 7.6, 2.4, 3.8, 9.2, (0, -1), kind='dark')
for x in (BX - 11.65, BX - 3.85, BX + 15.55):
    win(x, BY - 7.06, 10.2, 1.8, 2.8, (0, -1), kind='niche')
for x in (BX - 11.65, BX, BX + 11.65):
    win(x, BY + 7.06, 10.2, 1.8, 2.8, (0, 1), kind='niche')
BELCOLS = {
    'front': 'SSSSsgsSSSSssSS',
    'back': 'SSSsggsssgsgsSS',
    'left': 'SSsSsSSS',
    'right': 'SSssgsSS',
}
xs = [BX - 25.5 + 51.0 * k / 14 for k in range(15)]
ys = [BY - 14.0 + 28.0 * k / 7 for k in range(8)]
spots = [(x, ys[0], BELCOLS['front'][k]) for k, x in enumerate(xs)] + [(x, ys[-1], BELCOLS['back'][k]) for k, x in enumerate(xs)]
spots += [(xs[0], y, BELCOLS['left'][k]) for k, y in enumerate(ys) if 0 < k < 7] + [(xs[-1], y, BELCOLS['right'][k]) for k, y in enumerate(ys) if 0 < k < 7]
for x, y, c in spots:
    if c == 'S':
        col(x, y, 2.4, 15.2, 0.74, ang=0.0)
    elif c == 's':
        stump(x, y, 2.4, rng.uniform(1.5, 4.5), 0.74, ang=0.0)
    if c in 'sg':
        ox, oy = (0.0, -1.0) if y < BY - 13 else (0.0, 1.0) if y > BY + 13 else (-1.0, 0.0) if x < BX else (1.0, 0.0)
        out = rng.uniform(4.5, 7.0)
        drum(x + ox * out + oy * rng.uniform(-2, 2), y + oy * out + ox * rng.uniform(-2, 2), 0.74, rng.uniform(1.2, 2.0), rng.uniform(0, math.pi))
bm = bmesh.new()
for k0, k1 in ((0, 3), (7, 10)):
    x0, x1 = xs[k0] - 1.2, xs[k1] + 1.2
    obox(bm, (x0 + x1) / 2, ys[0], 17.6, 18.8, x1 - x0, 2.0, 0.0)
    obox(bm, (x0 + x1) / 2, ys[0], 18.8, 19.4, x1 - x0 + 0.5, 2.6, 0.0)
finish('belEntablature', bm, M['palLight'], smooth_sides=False)
FOOT.append((BX - 32, BX + 32, BY - 21, BY + 21))
# the Temple of Nabu's podium by the colonnade, with the stumps of its columns
NX, NY = 28.0, -8.0
blk('nabu', M['palShade'], NX - 9.0, NX + 9.0, NY - 5.5, NY + 5.5, -0.1, 1.8)
blk('nabuCella', M['pal'], NX - 4.5, NX + 4.5, NY - 2.5, NY + 3.5, 1.8, 3.8)
for k in range(6):
    for sy in (-1, 1):
        stump(NX - 7.5 + 3.0 * k, NY + sy * 4.3, 1.8, rng.uniform(1.0, 3.0), 0.45, ang=0.0)
FOOT.append((NX - 10, NX + 10, NY - 7, NY + 7))

# the Agora: the low broken walls of its court, the stumps of its porticoes inside
GX, GY, GW, GD = -15.0, -59.0, 24.0, 14.0
bm = bmesh.new()
for (x0, y0, x1, y1) in ((GX - GW / 2, GY - GD / 2, GX + GW / 2, GY - GD / 2), (GX - GW / 2, GY + GD / 2, GX - 2.0, GY + GD / 2), (GX + 2.0, GY + GD / 2, GX + GW / 2, GY + GD / 2),
                         (GX - GW / 2, GY - GD / 2, GX - GW / 2, GY + GD / 2), (GX + GW / 2, GY - GD / 2, GX + GW / 2, GY + GD / 2)):
    ln = math.hypot(x1 - x0, y1 - y0)
    a = math.atan2(y1 - y0, x1 - x0)
    t = 0.0
    while t < ln:
        piece = min(ln - t, rng.uniform(3.0, 7.0))
        if rng.random() < 0.85:
            u = (t + piece / 2) / ln
            obox(bm, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, -0.1, rng.uniform(0.9, 3.2), piece, 1.0, a)
        t += piece + rng.uniform(0.0, 1.2)
for sx in (-1, 1):
    obox(bm, GX + sx * 2.4, GY + GD / 2, -0.1, 5.2, 0.9, 1.3, 0.0)
finish('agora', bm, M['palShade'], smooth_sides=False)
for k in range(7):
    for sy in (-1, 1):
        if rng.random() < 0.75:
            stump(GX - 9.0 + 3.0 * k, GY + sy * (GD / 2 - 2.6), 0.0, rng.uniform(0.8, 2.6), 0.4, ang=0.0)
FOOT.append((GX - GW / 2 - 1, GX + GW / 2 + 1, GY - GD / 2 - 1, GY + GD / 2 + 1))

# ------------------------------------------------------------------ tower tombs and the castle on its peak


def tower_tomb(name, x, y, h=21.0, w=7.0, rot=0.0):
    z = min(ground(x + dx, y + dy) for dx in (-w, 0, w) for dy in (-w, 0, w))
    bm = bmesh.new()
    for k, ww in enumerate((w + 2.4, w + 1.6, w + 0.8)):
        obox(bm, x, y, z - 3.0, z + 0.8 * (k + 1), ww, ww, rot)
    obox(bm, x, y, z + 2.4, z + h, w, w, rot)
    obox(bm, x, y, z + h, z + h + 0.7, w + 0.8, w + 0.8, rot)
    obox(bm, x, y, z + 0.62 * h - 0.4, z + 0.62 * h, w + 0.5, w + 0.5, rot)
    finish(name, bm, M['tomb'], smooth_sides=False)
    nx, ny = math.sin(rot), -math.cos(rot)
    win(x + nx * (w / 2 + 0.05), y + ny * (w / 2 + 0.05), z + 2.4, 1.3, 2.6, (nx, ny), kind='dark')
    win(x + nx * (w / 2 + 0.05), y + ny * (w / 2 + 0.05), z + 0.62 * h + 0.6, 2.0, 3.4, (nx, ny), kind='niche')
    for f in (0.3, 0.82):
        win(x + nx * (w / 2 + 0.05), y + ny * (w / 2 + 0.05), z + f * h, 0.5, 1.2, (nx, ny), kind='dark')
    FOOT.append((x - w, x + w, y - w, y + w))


tower_tomb('tombHill', -32.0, 66.0, 22.0, 7.0, 0.2)
tower_tomb('tombRise', 0.0, 72.0, 19.0, 6.5, -0.15)
tower_tomb('tombBack', -16.0, 60.0, 17.0, 6.0, 0.1)
tower_tomb('tombLeft', -80.0, 14.0, 20.0, 7.0, 0.35)
tower_tomb('tombFar', -74.0, -6.0, 18.0, 6.5, 0.5)

bm = bmesh.new()
obox(bm, CX, CY, CZ - 5.0, CZ + 8.0, 20.0, 9.0, 0.0)
obox(bm, CX + 5.0, CY + 2.5, CZ - 5.0, CZ + 10.5, 8.0, 7.0, 0.0)
for x, y, h in ((CX - 10.0, CY - 4.5, 12.0), (CX + 10.0, CY - 4.5, 11.0), (CX - 10.0, CY + 4.5, 12.5), (CX + 10.0, CY + 4.5, 12.0), (CX - 2.0, CY - 5.1, 10.0)):
    obox(bm, x, y, CZ - 5.0, CZ + h, 4.6, 4.6, 0.0)
finish('castle', bm, M['castle'], smooth_sides=False)
bm = bmesh.new()
for k in range(9):
    x = CX - 8.0 + 2.0 * k
    for sy in (-1, 1):
        obox(bm, x, CY + sy * 4.25, CZ + 8.0, CZ + 8.9, 1.0, 0.5, 0.0)
for x, y, h in ((CX - 10.0, CY - 4.5, 12.0), (CX + 10.0, CY - 4.5, 11.0), (CX - 10.0, CY + 4.5, 12.5), (CX + 10.0, CY + 4.5, 12.0)):
    for dx, dy in ((-1.9, -1.9), (1.9, -1.9), (-1.9, 1.9), (1.9, 1.9)):
        obox(bm, x + dx, y + dy, CZ + h, CZ + h + 0.9, 0.9, 0.9, 0.0)
finish('castleCrenels', bm, M['castle'], smooth_sides=False)
for x in (CX - 6.0, CX + 2.0, CX + 6.0):
    win(x, CY - 4.56, CZ + 3.0, 0.6, 1.6, (0, -1), kind='dark')
win(CX - 2.0, CY - 7.46, CZ + 0.5, 1.2, 2.2, (0, -1), kind='dark')

# ------------------------------------------------------------------ the oasis, the scrub, camels and people


def palm(name, x, y, h=10.0):
    z = ground(x, y)
    lathe(name, M['palmTrunk'], [(0.45 * S, 0.0), (0.33 * S, h * 0.5 * S), (0.3 * S, h * S), (0.0, h * S)], P(x, y, z - 0.1), segs=10, smooth=True)
    for f in range(9):
        b = 2 * math.pi * f / 9 + x
        tube(f'{name}Frond{f}', M['frond'], [P(x, y, z + h), P(x + 2.0 * math.cos(b), y + 2.0 * math.sin(b), z + h + 0.9), P(x + 3.8 * math.cos(b), y + 3.8 * math.sin(b), z + h - 0.8)], 0.3 * S)


PALMS = ((46.0, -30.0), (54.0, -38.0), (60.0, -26.0), (66.0, -36.0), (72.0, -20.0), (62.0, -12.0), (78.0, -6.0), (76.0, 8.0), (50.0, -48.0),
         (42.0, -56.0), (32.0, -62.0), (84.0, 20.0), (78.0, 40.0), (74.0, 54.0), (44.0, -16.0), (52.0, -2.0), (40.0, -40.0), (24.0, -58.0),
         (-38.0, -50.0), (-46.0, -44.0), (-34.0, -62.0), (64.0, 2.0))
for k, (x, y) in enumerate(PALMS):
    if math.hypot(x, y + YO) + 4.0 < R_MAX and free(x, y, 0.0):
        palm(f'palm{k}', x, y, 8.5 + 3.5 * rng.random())
        FOOT.append((x - 2, x + 2, y - 2, y + 2))
blobs = []
for k in range(260):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(10.0, R_MAX - 4.0)
    x, y = r * math.cos(a), r * math.sin(a) - YO
    if free(x, y, 1.0) and ground(x, y) < 6.0:
        rr = rng.uniform(0.5, 1.1)
        blobs.append((P(x, y, ground(x, y) + rr * 0.3), rr * S, 0.55))
blob_cloud('scrub', M['scrub'], blobs)
rocks = []
for k in range(900):
    x, y = CX + rng.uniform(-30.0, 30.0), CY + rng.uniform(-26.0, 26.0)
    g = ground(x, y)
    if 3.0 < g < CZ - 1.0 and free(x, y, 0.5) and math.hypot(x, y + YO) < R_MAX - 6.0:
        rr = rng.uniform(0.4, 1.2)
        rocks.append((P(x, y, g + rr * 0.05), rr * S, 0.45))
blob_cloud('rocks', M['boulder'], rocks)


def camel(name, x, y, rot, rug=False):
    m = Matrix.Translation(P(x, y, 0.0)) @ Matrix.Rotation(rot, 4, 'Z')
    bm = bmesh.new()

    def ell(c, r):
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=m @ Matrix.Translation((c[0] * S, c[1] * S, c[2] * S)) @ Matrix.Diagonal((r[0] * S, r[1] * S, r[2] * S, 1)))
    ell((0.0, 0.0, 1.75), (1.1, 0.45, 0.42))
    ell((-0.1, 0.0, 2.15), (0.5, 0.36, 0.45))
    ell((1.2, 0.0, 1.95), (0.32, 0.22, 0.32))
    ell((1.45, 0.0, 2.3), (0.22, 0.18, 0.36))
    ell((1.6, 0.0, 2.62), (0.2, 0.16, 0.24))
    ell((1.92, 0.0, 2.72), (0.38, 0.15, 0.16))
    for lx in (-0.75, 0.75):
        for ly in (-0.22, 0.22):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.1 * S, radius2=0.13 * S, depth=1.6 * S, matrix=m @ Matrix.Translation((lx * S, ly * S, 0.8 * S)))
    finish(name, bm, M['camel'], smooth_all=True)
    if rug:
        box_m(name + 'Rug', M['rug'], m @ Matrix.Translation((-0.1 * S, 0, 2.05 * S)), (1.2 * S, 1.0 * S, 0.4 * S), bevel=0.1 * S)


camel('camel0', 16.0, -52.0, 0.4, rug=True)
camel('camel1', 24.0, -48.0, 2.2)
camel('camel2', 8.0, -60.0, -0.3, rug=True)
for k, (x, y, shirt) in enumerate(((13.0, -50.0, 'white'), (2.0, -46.0, 'red'), (8.0, -50.0, 'blue'), (Q(20, 1.5)[0], Q(20, 1.5)[1], 'yellow'), (Q(32, -1.5)[0], Q(32, -1.5)[1], 'green'),
                                  (Q(55, 0.5)[0], Q(55, 0.5)[1], 'red'), (DX - 2.0, BY - 21.0, 'blue'), (DX + 3.0, BY - 22.0, 'white'), (TX + 2.0, TY + 3.0, 'yellow'), (TX - 7.0, TY + 11.0, 'red'),
                                  (Q(62, 0)[0] + 1.0, Q(62, 0)[1] - 2.0, 'blue'))):
    z = ground(x, y)
    if (TX - 17 < x < TX + 17 and TY < y < TY + 17):
        rr = math.hypot(x - TX, y - TY)
        z = 0.6 + 0.55 * max(0, int((rr - 6.0) / 1.0)) if rr > 6.0 else 0.15
    if (BX - 27 < x < BX + 27 and BY - 15.5 < y < BY + 15.5):
        z = 2.4
    c = P(x, y, 0)
    person(f'p{k}', c.x, c.y, rng.random() * 6, shirt, z=Z0 + z * S, scale=0.42)

finish('shafts', SHAFT, M['pal'], smooth_sides=True)
finish('capitals', CAPS, M['palLight'], smooth_sides=False)
finish('granite', GRAN, M['granitePink'], smooth_sides=True)
finish('drums', DRUMS, M['palShade'], smooth_sides=True)
glazed('niches', NICHE, M['palLight'], glass=M['recess'], depth=0.35 * S)
windows('openings', M['recess'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('palmyra')

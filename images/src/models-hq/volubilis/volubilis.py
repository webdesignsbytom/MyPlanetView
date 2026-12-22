# Volubilis in the high-quality look (hq.py, parts.py), laid out in metres (the Capitol and the basilica
# drawn closer to the arch than they stand, the basilica beside the forum to the arch's right): the Roman town on the plain below the Zerhoun. Caracalla's
# triumphal arch of 217 across the Decumanus Maximus, its one passage under a moulded archivolt springing
# from its imposts, four columns a face on tall pedestals with the entablature breaking forward over
# each, the fountain niches and their basins between them, the medallions over the arch, the cornice and
# the attic with its inscription panel; the street's big paving stones running through it between the
# bases of its porticoes, a few shafts still standing, the low walls of the houses either side and their
# mosaic floors; behind, the Capitol's Corinthian columns and their architrave on the podium up its
# flight of steps, the basilica's arcade of tall columns and arches with storks' nests on top; olive
# trees on the green plain with its yellow flowers, the ground rising at the back, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P volubilis.py -- volubilis-1024.png 1024 volubilis.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(217)
PL = Plan(0.05, origin=(2.0, 2.5))
S = PL.S
W2, D2 = 9.6, 2.3                  # the arch's half width and half depth
P2, SPRING = 2.8, 5.9              # the passage's half width, and where its arch springs
ZE, ZC, ZA = 11.4, 12.4, 15.0      # the entablature's top, the cornice's, the attic's
COLX = (-8.5, -3.9, 3.9, 8.5)      # the columns before each face
CF = D2 + 0.9                      # their distance out from the arch's middle
CX0, CX1, CY0, CY1, CH = -22.0, -13.0, 6.0, 17.0, 3.0     # the Capitol's podium
BY = 9.5                           # the basilica's arcade
BXS = [12.5 + 3.3 * k for k in range(6)]
SW = 4.2                           # the street's half width
FX0, FX1, FY0, FY1 = 8.5, 30.0, 4.0, 18.0                   # the forum's paving
SY1 = 22.0                         # where the street runs off the forum's corner
INSULAE = ((-19.0, -16.0, -7.0, -7.0), (7.0, -15.0, 18.0, -7.0))

M['vbStone'] = cavity(ashlar('vbStone', '#dccca6', '#c9b994', '#d3c39c', 1.6, 0.8, S), 0.03, 0.5)
M['vbTrim'] = cavity(material('vbTrim', '#e6d9b8', 0.6, vary='#dccfac', vary_scale=18, bump=0.1, bump_scale=150), 0.02, 0.5)
M['vbMarble'] = cavity(material('vbMarble', '#ece6da', 0.45, vary='#e0d8c8', vary_scale=16, bump=0.08, bump_scale=120), 0.02, 0.5)
M['vbRuin'] = cavity(rubble('vbRuin', '#cbb893', '#a8977a', 0.7, 0.35, S, vary='#bba680'), 0.03, 0.45)
M['vbShade'] = material('vbShade', '#3d342b', 0.85)
M['vbMosaic'] = mosaic('vbMosaic', ((0.35, '#ece1c6'), (0.25, '#c99a4e'), (0.15, '#a8683e'), (0.1, '#55636e'), (0.15, '#2f2b28')), scale=260.0, mortar='#ddd2bb')
M['vbLetters'] = material('vbLetters', '#a8977a', 0.8)
M['vbGrass'] = material('vbGrass', '#8fa64e', 0.95, vary='#7f9645', vary_scale=12, bump=0.35, bump_scale=200)
M['vbFlowers'] = material('vbFlowers', '#b9b44a', 0.95, vary='#cfc254', vary_scale=40, bump=0.4, bump_scale=260)
M['vbRoad'] = ashlar('vbRoad', '#a69d8c', '#8f8777', '#9c9382', 1.3, 1.0, S)
M['vbForum'] = ashlar('vbForum', '#ddd3bd', '#c6bca6', '#d4c9b2', 1.4, 1.0, S)
M['vbFloor'] = material('vbFloor', '#c8b58f', 0.95, vary='#bba882', vary_scale=50, bump=0.3, bump_scale=300)
M['vbOlive'] = material('vbOlive', '#71825a', 0.8, vary='#86956c', vary_scale=30, bump=0.4, bump_scale=200)
M['vbNest'] = material('vbNest', '#6b5236', 0.95, vary='#5a4430', vary_scale=60, bump=0.6, bump_scale=300)
M['vbStork'] = material('vbStork', '#f4f2ec', 0.6)


# ------------------------------------------------------------------ the ground: the plain, the street, the forum, the houses' floors
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def height_m(X, Y):
    """Flat, rising gently behind the forum towards the hills."""
    return 2.0 * sst(27.0, 34.0, Y)


def in_insula(X, Y):
    return any(x0 - 0.6 < X < x1 + 0.6 and y0 - 0.6 < Y < y1 + 0.6 for x0, y0, x1, y1 in INSULAE)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if abs(X) < SW and Y < SY1 + 0.5:
        return 2
    if FX0 < X < FX1 and FY0 < Y < FY1 or CX0 - 2.5 < X < CX1 + 2.5 and CY0 - 6.0 < Y < CY1 + 1.5:
        return 3
    if abs(X) < SW + 3.6 and (Y < -6.0 or 7.5 < Y < SY1) or in_insula(X, Y):
        return 4
    return 1 if math.sin(X * 0.21 + 1.0) + math.sin(Y * 0.17 - X * 0.08) > 1.1 else 0


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S, [M['vbGrass'], M['vbFlowers'], M['vbRoad'], M['vbForum'], M['vbFloor']],
                   pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def column(x, y, z0, h, r, leaves=8, role='marble'):
    """A Corinthian column standing at z0, h metres to its abacus' top: its moulded base, its tapering
    shaft, the bell of its capital with a ring of acanthus leaves, the abacus."""
    bm = K.bm(role)
    for zc, depth, r1, r2 in ((z0 + 0.12, 0.24, r * 1.45, r * 1.45), (z0 + 0.36, 0.24, r * 1.3, r * 1.12)):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r1 * S, radius2=r2 * S, depth=depth * S, matrix=Matrix.Translation(PL.p(x, y, zc)))
    shaft = h - 0.48 - 1.15
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r * S, radius2=r * 0.88 * S, depth=shaft * S, matrix=Matrix.Translation(PL.p(x, y, z0 + 0.48 + shaft / 2)))
    zb = z0 + 0.48 + shaft
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r * 0.9 * S, radius2=r * 1.4 * S, depth=0.9 * S, matrix=Matrix.Translation(PL.p(x, y, zb + 0.45)))
    K.box(role, x - r * 1.55, y - r * 1.55, x + r * 1.55, y + r * 1.55, zb + 0.88, zb + 1.15)
    for k in range(leaves):
        a = 2 * math.pi * (k + 0.5) / leaves
        K.blob(role, x + r * 1.02 * math.cos(a), y + r * 1.02 * math.sin(a), zb + 0.32, r * 0.36, 1.3)
    return zb + 1.15


def ruin(ax, ay, bx, by, thick, low, high, gaps=()):
    """A ruined wall from a to b, its top broken to a ragged line between low and high; open at each
    gap (from, to metres along it)."""
    length = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / length, (by - ay) / length
    n = max(2, round(length / 0.8))
    phase = rng.uniform(0.0, 6.0)
    tops = [(length * k / n, low + (high - low) * (0.5 + 0.35 * math.sin(phase + k * 0.5) + 0.15 * math.sin(phase * 2.0 + k * 1.3)))
            for k in range(n + 1)]

    def top_at(u):
        k = min(n - 1, int(u / length * n))
        (u0, h0), (u1, h1) = tops[k], tops[k + 1]
        return h0 + (h1 - h0) * (u - u0) / (u1 - u0)

    cuts = [0.0] + [g for gap in gaps for g in gap] + [length]
    for u0, u1 in zip(cuts[::2], cuts[1::2]):
        top = [(u0, top_at(u0))]
        for u, h in tops:
            if u0 < u < u1:
                top += [(max(u0, u - 0.2), top[-1][1]), (u, h)]
        top.append((u1, top_at(u1)))
        K.relief('ruin', ax, ay, dy, -dx, -thick / 2, thick / 2, [(u0, -0.3), (u1, -0.3)] + top[::-1])


def arc_profile(cx, cz, r, a0, a1, n=16):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


# ------------------------------------------------------------------ Caracalla's arch: its body with the passage, the archivolts, the imposts and the plinths
body = [(-W2, -0.3), (-P2, -0.3)] + arc_profile(0.0, SPRING, P2, 180.0, 0.0) + [(P2, -0.3), (W2, -0.3), (W2, ZC - 0.05), (-W2, ZC - 0.05)]
K.relief('stone', 0.0, 0.0, 0.0, -1.0, -D2, D2, body)
for s in (-1, 1):
    ring = arc_profile(0.0, SPRING, P2 + 0.75, 0.0, 180.0) + arc_profile(0.0, SPRING, P2 - 0.02, 180.0, 0.0)
    K.relief('trim', 0.0, s * D2, 0.0, s, -0.1, 0.18, ring)                                  # the archivolt
    K.relief('trim', 0.0, s * D2, 0.0, s, -0.1, 0.3, arc_profile(0.0, SPRING, P2 + 0.95, 0.0, 180.0) + arc_profile(0.0, SPRING, P2 + 0.72, 180.0, 0.0))
    K.side_prism('trim', 0.0, s * D2, 0.0, s, 1.0, [(-0.1, SPRING + P2 - 0.02), (0.35, SPRING + P2 - 0.02), (0.35, SPRING + P2 + 1.0), (-0.1, SPRING + P2 + 1.1)])   # the keystone
for sx in (-1, 1):
    pier = [(sx * P2, -D2), (sx * W2, -D2), (sx * W2, D2), (sx * P2, D2)]
    K.plinth('trim', pier, h=1.0, out=0.25)
    K.band('trim', pier, SPRING - 0.45, SPRING - 0.15, 0.12)                                 # the impost
    K.band('trim', pier, SPRING - 0.15, SPRING + 0.02, 0.24)
# the columns on their pedestals, the entablature breaking forward over each, the cornice round it all
for s in (-1, 1):
    for x in COLX:
        y = s * CF
        K.box('stone', x - 0.75, y - 0.75, x + 0.75, y + 0.75, -0.3, 2.5)
        ped = [(x - 0.75, y - 0.75), (x + 0.75, y - 0.75), (x + 0.75, y + 0.75), (x - 0.75, y + 0.75)]
        K.band('trim', ped, -0.3, 0.35, 0.14)
        K.band('trim', ped, 2.2, 2.5, 0.14)
        column(x, y, 2.5, 8.9 - 2.5 + 1.15, 0.42)
        K.box('stone', x - 0.9, s * (D2 - 0.2), x + 0.9, s * (CF + 0.95), 10.05, ZC - 0.05)       # the entablature over it
outline = []
for x in COLX:
    outline += [(x - 0.9, -D2), (x - 0.9, -CF - 0.95), (x + 0.9, -CF - 0.95), (x + 0.9, -D2)]
outline = [(-W2, -D2)] + outline + [(W2, -D2), (W2, D2)] + [(x, -y) for x, y in reversed(outline)] + [(-W2, D2)]
K.band('trim', outline, 10.05, 10.35, 0.12)                                                   # the architrave's top
K.cornice('trim', outline, ZC, out=0.7, h=ZC - ZE + 0.02)
# the attic with its inscription panel and its own cornice; the medallions over the arch; the niches and their fountain basins
AT = [(-8.2, -D2 + 0.25), (8.2, -D2 + 0.25), (8.2, D2 - 0.25), (-8.2, D2 - 0.25)]
K.solid('stone', AT, ZC - 0.05, ZA - 0.03)
K.band('trim', AT, ZC - 0.05, ZC + 0.35, 0.15)
K.cornice('trim', AT, ZA, out=0.45, h=0.5)
for s in (-1, 1):
    K.relief('trim', 0.0, s * (D2 - 0.25), 0.0, s, -0.05, 0.12, [(-5.2, ZC + 0.6), (5.2, ZC + 0.6), (5.2, ZA - 0.75), (-5.2, ZA - 0.75)])
    K.relief('stone', 0.0, s * (D2 - 0.25), 0.0, s, 0.0, 0.2, [(-4.8, ZC + 0.85), (4.8, ZC + 0.85), (4.8, ZA - 1.0), (-4.8, ZA - 1.0)])
    for k in range(3):                                                                         # its lines of lettering, worn
        K.relief('letters', 0.0, s * (D2 - 0.25), 0.0, s, 0.0, 0.24, [(-4.2 + 0.3 * k, ZC + 1.05 + 0.42 * k), (4.2 - 0.3 * k, ZC + 1.05 + 0.42 * k),
                                                                   (4.2 - 0.3 * k, ZC + 1.2 + 0.42 * k), (-4.2 + 0.3 * k, ZC + 1.2 + 0.42 * k)])
    for mx in (-2.95, 2.95):                                                                  # a bust in each
        K.relief('trim', 0.0, s * D2, 0.0, s, -0.1, 0.2, arc_profile(mx, 9.35, 0.58, 0.0, 360.0, 20)[:-1])
        K.blob('marble', mx, s * (D2 + 0.25), 9.52, 0.22, 1.2)
        K.blob('marble', mx, s * (D2 + 0.2), 9.12, 0.34, 0.5)
    for nx_ in (-6.2, 6.2):
        K.opening('shade', nx_, s * D2, 1.3, 1.5, 3.4, 0.0, s, 'round', 0.3)
        K.relief('trim', nx_, s * D2, 0.0, s, -0.1, 0.12, arc_profile(0.0, 3.95, 1.1, 0.0, 180.0) + arc_profile(0.0, 3.95, 0.78, 180.0, 0.0))
        K.box('trim', nx_ - 0.95, s * (D2 - 0.1), nx_ + 0.95, s * (D2 + 1.25), -0.3, 0.75)       # the fountain's basin
        K.box('shade', nx_ - 0.75, s * (D2 + 0.1), nx_ + 0.75, s * (D2 + 1.05), 0.5, 0.78)

# ------------------------------------------------------------------ the street: its porticoes' bases and a few shafts; the houses either side, their mosaics
STAND = {(-1, 2): 4.6, (1, 1): 3.2, (1, 4): 5.4, (-1, 5): 2.4, (1, 7): 6.2}
for s in (-1, 1):
    for k in range(9):
        y = -8.0 - 3.6 * k
        if PL.r(s * 6.2, y) > PL.reach - 3.0:
            continue
        K.box('stone', s * 6.2 - 0.6, y - 0.6, s * 6.2 + 0.6, y + 0.6, -0.3, 0.5)
        if (s, k) in STAND:
            h = STAND[(s, k)]
            bmesh.ops.create_cone(K.bm('marble'), cap_ends=True, segments=16, radius1=0.36 * S, radius2=0.33 * S, depth=h * S, matrix=Matrix.Translation(PL.p(s * 6.2, y, 0.5 + h / 2)))
    for k in range(5):
        y = 8.0 + 3.0 * k
        K.box('stone', s * 6.2 - 0.6, y - 0.6, s * 6.2 + 0.6, y + 0.6, -0.3, 0.5)
    xk = s * SW
    yk = PL.oy - math.sqrt((PL.reach - 0.8) ** 2 - (xk - PL.ox) ** 2)
    K.box('stone', xk - 0.25, yk, xk + 0.25, -CF - 1.6, -0.3, 0.22)                           # the kerbs
    K.box('stone', xk - 0.25, CF + 1.6, xk + 0.25, SY1, -0.3, 0.22)
for ix, (x0, y0, x1, y1) in enumerate(INSULAE):
    xm, ym = (x0 + x1) / 2 + rng.uniform(-1.0, 1.0), (y0 + y1) / 2 + rng.uniform(-1.0, 1.0)
    ruin(x0, y0, x1, y0, 0.6, 0.5, 1.6, gaps=((3.0, 4.4),))
    ruin(x1, y0, x1, y1, 0.6, 0.5, 1.4, gaps=((5.0, 6.4),))
    ruin(x1, y1, x0, y1, 0.6, 0.6, 1.8, gaps=((4.0, 5.6),))
    ruin(x0, y1, x0, y0, 0.6, 0.5, 1.5)
    ruin(xm, y0 + 0.3, xm, y1 - 0.3, 0.5, 0.4, 1.3, gaps=((3.5, 4.5),))
    ruin(x0 + 0.3, ym, x1 - 0.3, ym, 0.5, 0.4, 1.2, gaps=((2.0, 3.0), (9.0, 10.0)))
    mx0, mx1 = (xm + 0.8, x1 - 0.8) if ix == 0 else (x0 + 0.8, xm - 0.8)
    K.box('mosaic', mx0, ym + 0.8, mx1, y1 - 0.8, -0.2, 0.08)                                   # the mosaic floor
    K.band('shade', [(mx0, ym + 0.8), (mx1, ym + 0.8), (mx1, y1 - 0.8), (mx0, y1 - 0.8)], -0.2, 0.09, 0.3)
    for j in range(5):                                                                         # fallen stones
        x, y = rng.uniform(x0 + 1.0, x1 - 1.0), rng.uniform(y0 + 1.0, y1 - 1.0)
        if abs(y - ym) > 1.2 and abs(x - xm) > 1.2 and not (min(mx0, mx1) - 0.5 < x < max(mx0, mx1) + 0.5 and y > ym):
            K.turned_box('ruin', x, y, rng.uniform(0.6, 1.2), rng.uniform(0.5, 0.8), -0.1, rng.uniform(0.35, 0.6), rng.uniform(0.0, math.pi))

# ------------------------------------------------------------------ the Capitol: its podium, its steps, its columns and architrave, the cella's walls
POD = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
K.solid('stone', POD, -0.3, CH)
K.plinth('trim', POD, h=0.6, out=0.25)
K.cornice('trim', POD, CH + 0.05, out=0.35, h=0.55)
prof = [(CY0 + 0.1, -0.3), (CY0 - 4.4, -0.3)]
for j in range(8):
    prof += [(CY0 - 4.4 + 0.55 * j, 0.375 * (j + 1) - 0.05), (CY0 - 4.4 + 0.55 * (j + 1), 0.375 * (j + 1) - 0.05)]
K.prism_x('stone', CX0 + 1.6, CX1 - 1.6, prof[:-1] + [(CY0 + 0.1, CH - 0.05)])
for sx, xs in ((-1, CX0 + 1.0), (1, CX1 - 1.0)):                                             # the stair's cheeks
    K.prism_x('trim', xs - 0.6, xs + 0.6, [(CY0 + 0.1, -0.3), (CY0 - 4.6, -0.3), (CY0 - 4.6, 0.9), (CY0 + 0.1, CH + 0.3)])
CAPX = [CX0 + 1.3 + (CX1 - CX0 - 2.6) * k / 3 for k in range(4)]
tops = []
for x in CAPX:
    tops.append(column(x, CY0 + 1.3, CH, 8.6, 0.45))
for x in (CAPX[0], CAPX[-1]):
    for y in (CY0 + 3.6, CY0 + 5.9):
        column(x, y, CH, 8.6, 0.45)
ZT = tops[0]
K.box('marble', CAPX[0] - 0.75, CY0 + 0.55, CAPX[-1] + 0.75, CY0 + 2.05, ZT, ZT + 0.9)            # the architrave on the front columns
K.box('marble', CAPX[0] - 0.9, CY0 + 0.4, CAPX[-1] + 0.9, CY0 + 2.2, ZT + 0.85, ZT + 1.1)
for x in (CAPX[0], CAPX[-1]):
    K.box('marble', x - 0.75, CY0 + 2.05, x + 0.75, CY0 + 4.3, ZT, ZT + 0.9)
ruin(CX0 + 1.4, CY0 + 7.8, CX1 - 1.4, CY0 + 7.8, 0.9, CH + 0.6, CH + 2.6, gaps=((2.1, 4.1),))   # the cella's walls, its door
for (ax, ay, bx, by) in ((CX0 + 1.4, CY0 + 7.8, CX0 + 1.4, CY1 - 0.8), (CX1 - 1.4, CY0 + 7.8, CX1 - 1.4, CY1 - 0.8), (CX0 + 1.4, CY1 - 0.8, CX1 - 1.4, CY1 - 0.8)):
    ruin(ax, ay, bx, by, 0.9, CH + 0.6, CH + 2.6)

# ------------------------------------------------------------------ the basilica's arcade, the storks' nests on its ends; its back wall's footing
ZB = 0.0
for k, x in enumerate(BXS):
    K.box('stone', x - 0.75, BY - 0.75, x + 0.75, BY + 0.75, -0.3, 1.4)
    K.band('trim', [(x - 0.75, BY - 0.75), (x + 0.75, BY - 0.75), (x + 0.75, BY + 0.75), (x - 0.75, BY + 0.75)], 1.15, 1.4, 0.12)
    top = column(x, BY, 1.4, 8.0, 0.48)
    K.box('stone', x - 0.8, BY - 0.8, x + 0.8, BY + 0.8, top, top + 0.5)                         # the impost block
    ZB = top + 0.5
    if k in (0, 5):                                                                            # a stork's nest
        K.solid('nest', [(x + 0.95 * math.cos(a), BY + 0.95 * math.sin(a)) for a in [2 * math.pi * j / 12 for j in range(12)]], ZB - 0.05, ZB + 0.55)
        K.blob('stork', x + 0.1, BY - 0.1, ZB + 0.95, 0.42, 0.85)
        K.blob('stork', x + 0.42, BY - 0.25, ZB + 1.55, 0.18, 1.6)
        K.blob('shade', x - 0.32, BY + 0.12, ZB + 0.95, 0.3, 0.6)
wall = [(BXS[1] - 0.8, ZB + 2.65), (BXS[1] - 0.8, ZB)]                                        # the arches still standing between them, and their wall
for x0, x1 in zip(BXS[1:4], BXS[2:5]):
    xm, half = (x0 + x1) / 2, (x1 - x0) / 2 - 0.8
    wall += arc_profile(xm, ZB, half, 180.0, 0.0)
    K.relief('trim', 0.0, BY, 0.0, -1.0, 0.6, 0.75, arc_profile(xm, ZB, half + 0.95, 0.0, 180.0) + arc_profile(xm, ZB, half + 0.75, 180.0, 0.0))
K.relief('stone', 0.0, BY, 0.0, -1.0, -0.65, 0.65, wall + [(BXS[4] + 0.8, ZB), (BXS[4] + 0.8, ZB + 2.65)])
K.box('trim', BXS[1] - 0.95, BY - 0.85, BXS[4] + 0.95, BY + 0.85, ZB + 2.6, ZB + 3.1)             # the course over them
ruin(BXS[0] - 1.0, BY + 5.5, BXS[-1] - 1.0, BY + 5.5, 0.9, 0.4, 1.6, gaps=((7.0, 10.0),))
ruin(BXS[0] - 1.0, BY + 1.5, BXS[0] - 1.0, BY + 5.5, 0.9, 0.3, 1.2)
for x, y, a in ((-5.0, 15.0, 0.4), (4.0, 14.5, 1.2), (10.0, 23.0, 0.7), (-12.5, -4.0, 0.2), (14.0, 4.0, 1.0)):
    K.turned_box('marble', x, y, 1.1, 1.1, 0.0, 0.8, a)                                       # capitals lying about
    K.turned_box('marble', x, y, 1.4, 1.4, 0.75, 1.0, a)
for x, y, a in ((-7.5, 11.5, 0.3), (5.0, 22.5, 1.4), (-23.0, -2.0, 0.9)):                     # fallen shafts
    bmesh.ops.create_cone(K.bm('marble'), cap_ends=True, segments=14, radius1=0.4 * S, radius2=0.36 * S, depth=4.6 * S,
                          matrix=Matrix.Translation(PL.p(x, y, 0.37)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))

# ------------------------------------------------------------------ olive trees, visitors
for k, (x, y) in enumerate(((-22.0, -6.0), (-14.0, 23.0), (22.0, -10.0), (20.0, 21.0), (-9.0, -21.0), (10.0, -20.0))):
    if PL.r(x, y) < PL.reach - 3.5:
        c = PL.p(x, y, height_m(x, y))
        tree(f'olive{k}', c.x, c.y, h=5.5 * S, r=3.0 * S, mat='vbOlive', z=c.z)
spots = [(rng.uniform(-3.0, 3.0), rng.uniform(-20.0, -6.0)) for _ in range(7)] + [(rng.uniform(-3.0, 3.0), rng.uniform(6.0, 12.0)) for _ in range(3)]
spots += [(-18.0, 0.8), (-16.5, 0.2), (-17.5, CY0 + 2.6, CH), (14.0, 6.0), (21.0, 5.0), (1.5, 16.5), (-11.0, -6.0), (11.5, -5.5)]
K.people(spots, PL.people_scale(), seed=218)
K.build({'stone': M['vbStone'], 'trim': M['vbTrim'], 'marble': M['vbMarble'], 'ruin': M['vbRuin'], 'shade': M['vbShade'],
         'mosaic': M['vbMosaic'], 'nest': M['vbNest'], 'stork': M['vbStork'], 'letters': M['vbLetters']})

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('volubilis')

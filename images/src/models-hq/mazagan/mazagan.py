# The Portuguese City of Mazagan (El Jadida) in the high-quality look (hq.py, parts.py), laid out in metres:
# one bastion of the Portuguese fortress of 1541 pointing out into the sea that fills its moat, with the
# curtain walls running back from it on both sides. Their battered scarp of honey-coloured stone rising
# out of the water to the rounded cordon, the parapet on top with its embrasures and coping, the wide
# rampart walk, the round sentry boxes with their stone domes on the bastion's point and shoulders, old
# cannons on their carriages at the embrasures; in the right curtain the Sea Gate in its stone frame with
# the landing stage before it and the blue fishing boats. Behind the walls the town: the Church of the
# Assumption with its square bell tower, the five-sided minaret of the Grand Mosque (the old Torre de
# Rebate) with its lantern, the mosque's hall, white flat-roofed houses with blue doors, palms, people on
# the walls and in the streets.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P mazagan.py -- mazagan-1024.png 1024 mazagan.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1541)
PL = Plan(0.04, origin=(0.0, -2.0))
S = PL.S
WL, G = 0.0, 1.2                                       # the sea's level and the town's
WK, SILL, PT = 8.6, 9.3, 10.4                          # the rampart walk, the embrasures' sills, the parapet's top
T, BAT = 8.0, 1.8                                      # the rampart's thickness, the scarp's batter
CURTAIN = 27.5                                         # how far each curtain runs back from its bastion

M['mjWall'] = cavity(ashlar('mjWall', '#c8a773', '#bf9e6d', '#be9b68', 2.6, 0.95, S, rough=0.88), 0.04, 0.42)     # big weathered ashlar courses
M['mjTrim'] = cavity(material('mjTrim', '#dcc597', 0.75, vary='#d0b888', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.5)
M['mjWhite'] = cavity(material('mjWhite', '#f4f0e6', 0.75, vary='#ebe6d9', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.5)
M['mjCream'] = cavity(material('mjCream', '#eadcbc', 0.8, vary='#e0d0ac', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.5)
M['mjSand'] = cavity(material('mjSand', '#e2c597', 0.8, vary='#d8b98a', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.5)
M['mjRoof'] = cavity(banded(material('mjRoof', '#b9643f', 0.75, vary='#a95733', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['mjGreen'] = cavity(banded(material('mjGreen', '#2f7a58', 0.45, vary='#3a8a66', vary_scale=9, bump=0.1, bump_scale=160), 'Z', 0.314 / (0.25 * S), strength=0.3), 0.02, 0.5)
M['mjBlue'] = material('mjBlue', '#2d6fa8', 0.6, vary='#28639a', vary_scale=20)
M['mjDoor'] = material('mjDoor', '#2a5f8f', 0.65)
M['mjGlass'] = material('mjGlass', '#3d4a53', 0.3, vary='#4a5862', vary_scale=4)
M['mjShade'] = material('mjShade', '#30281f', 0.85)
M['mjRecess'] = cavity(material('mjRecess', '#b99d70', 0.8), 0.02, 0.5)
M['mjWood'] = cavity(material('mjWood', '#6b4a2c', 0.75, vary='#5c3f25', vary_scale=30), 0.02, 0.5)
M['mjIron'] = material('mjIron', '#34373a', 0.45, metallic=0.6)
M['mjBoat'] = material('mjBoat', '#2f74b5', 0.5)
M['mjSea'] = material('mjSea', '#1f86a6', 0.06, vary='#2a93b2', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['mjShallow'] = material('mjShallow', '#3fa9b0', 0.08, vary='#4db4b8', vary_scale=5, coat=0.8, bump=0.04, bump_scale=40)
M['mjStreet'] = material('mjStreet', '#d8c7a2', 0.95, vary='#ccb993', vary_scale=40, bump=0.2, bump_scale=300)
M['mjPave'] = ashlar('mjPave', '#d3c3a2', '#ad9d7f', '#c9b897', 1.0, 0.7, S)


# ------------------------------------------------------------------ the walls' outline: the curtains and the bastion between them
def unit(a, b):
    l = math.hypot(b[0] - a[0], b[1] - a[1])
    return (b[0] - a[0]) / l, (b[1] - a[1]) / l


DL = (-math.cos(math.radians(28.6)), math.sin(math.radians(28.6)))        # the left curtain running back from the bastion
DR = (-DL[0], DL[1])                                                       # and the right one
J1, J2 = (-11.0, -8.0), (11.0, -8.0)                                       # where the bastion's flanks meet the curtains
A = (J1[0] - 5.0 * DL[1], J1[1] + 5.0 * DL[0])                            # its shoulders, 5 m out
B = (J2[0] + 5.0 * DR[1], J2[1] - 5.0 * DR[0])
P = (0.0, -32.0)                                                           # its point
L_END = (J1[0] + CURTAIN * DL[0], J1[1] + CURTAIN * DL[1])
R_END = (J2[0] + CURTAIN * DR[0], J2[1] + CURTAIN * DR[1])
OUT = [L_END, J1, A, P, B, J2, R_END]                                      # the scarp's top, left to right, the sea on its right hand


def normal(a, b):
    dx, dy = unit(a, b)
    return dy, -dx


def miters(poly):
    """Each point's outward offset for one metre, the corners mitred (the open ends square)."""
    out = []
    for i in range(len(poly)):
        ns = ([normal(poly[i - 1], poly[i])] if i > 0 else []) + ([normal(poly[i], poly[i + 1])] if i < len(poly) - 1 else [])
        if len(ns) == 1:
            out.append(ns[0])
        else:
            (ax, ay), (bx, by) = ns
            d = 1.0 + ax * bx + ay * by
            out.append(((ax + bx) / d, (ay + by) / d))
    return out


MIT = miters(OUT)
L_IN = (L_END[0] - T * MIT[0][0], L_END[1] - T * MIT[0][1])
R_IN = (R_END[0] - T * MIT[-1][0], R_END[1] - T * MIT[-1][1])
APEX = (0.0, L_IN[1] - L_IN[0] * DL[1] / DL[0])                            # where the curtains' inner faces meet behind the bastion
RAMPART = OUT + [R_IN, APEX, L_IN]


def inside(x, y, poly):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def line_dist(x, y, poly):
    best = 1e9
    for (ax, ay), (bx, by) in zip(poly, poly[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - dx * t, y - ay - dy * t))
    return best


LAND = [(L_END[0] + 60.0 * DL[0], L_END[1] + 60.0 * DL[1])] + OUT + [(R_END[0] + 60.0 * DR[0], R_END[1] + 60.0 * DR[1]), (100.0, 120.0), (-100.0, 120.0)]


# ------------------------------------------------------------------ the ground: the sea in the moat, the town's streets and its square
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def height_m(X, Y):
    return G if inside(X, Y, LAND) else -2.5


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if z / S < WL + 0.05:
        return 1 if line_dist(X, Y, OUT) < 7.0 else 0
    if -23.0 < X < 2.0 and 4.0 < Y < 11.0 or 13.0 < X < 26.0 and 9.0 < Y < 13.0:
        return 3
    return 2


land = ground_tile(lambda x, y: max(height_m(*plan_of(x, y)), WL) * S, [M['mjSea'], M['mjShallow'], M['mjStreet'], M['mjPave']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def skin(role, poly, profile):
    """A moulding or a battered face along the open outline poly: the closed (out, z) profile swept along
    it, its corners mitred."""
    bm, ms = K.bm(role), miters(poly)
    rings = [[bm.verts.new(PL.p(x + o * mx, y + o * my, z)) for o, z in profile] for (x, y), (mx, my) in zip(poly, ms)]
    n = len(profile)
    for a, b in zip(rings, rings[1:]):
        for j in range(n):
            bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])


def along(k, u, off):
    """The point u metres along OUT's k-th stretch, `off` metres out from it (mitred at its two ends)."""
    (ax, ay), (bx, by) = OUT[k], OUT[k + 1]
    length = math.hypot(bx - ax, by - ay)
    if u <= 0.0:
        return ax + off * MIT[k][0], ay + off * MIT[k][1]
    if u >= length:
        return bx + off * MIT[k + 1][0], by + off * MIT[k + 1][1]
    dx, dy = unit(OUT[k], OUT[k + 1])
    nx, ny = normal(OUT[k], OUT[k + 1])
    return ax + u * dx + off * nx, ay + u * dy + off * ny


# ------------------------------------------------------------------ the rampart: its core and walk, the battered scarp, the cordon, the parapet
K.solid('wall', RAMPART, -1.5, WK)
skin('wall', OUT, [(-0.05, -1.5), (BAT, -1.5), (-0.05, 7.4)])
skin('trim', OUT, [(-0.05, 7.25), (0.3, 7.3), (0.45, 7.5), (0.45, 7.7), (0.3, 7.9), (-0.05, 7.95)])
skin('trim', OUT, [(0.12, WK), (0.12, WK + 0.18), (-1.45, WK + 0.18), (-1.45, WK)])
skin('wall', OUT, [(0.05, WK + 0.18), (0.05, SILL), (-1.4, SILL), (-1.4, WK + 0.18)])
EMBRASURES = []
for k in range(len(OUT) - 1):
    length = math.hypot(OUT[k + 1][0] - OUT[k][0], OUT[k + 1][1] - OUT[k][1])
    n = int(length / 6.0)
    cuts = [length * (j + 0.5) / n for j in range(n)] if n else []
    if k == 5:
        cuts = [c for c in cuts if abs(c - 12.0) > 3.5]                   # none over the Sea Gate
    EMBRASURES += [(k, c) for c in cuts]
    stops = [0.0] + [c for cut in cuts for c in (cut - 0.6, cut + 0.6)] + [length]
    for u0, u1 in zip(stops[::2], stops[1::2]):
        K.solid('wall', [along(k, u0, 0.05), along(k, u1, 0.05), along(k, u1, -1.4), along(k, u0, -1.4)], SILL - 0.02, PT)
        K.solid('trim', [along(k, u0, 0.15), along(k, u1, 0.15), along(k, u1, -1.5), along(k, u0, -1.5)], PT, PT + 0.22)

# ------------------------------------------------------------------ the sentry boxes on the bastion's point and shoulders
for k, (i, inward) in enumerate(((3, 1.2), (2, 0.9), (4, 0.9))):
    (vx, vy), (mx, my) = OUT[i], MIT[i]
    ml = math.hypot(mx, my)
    cx, cy = vx - mx / ml * inward, vy - my / ml * inward
    lathe(f'sentryCorbel{k}', M['mjTrim'], [(0.0, 0.0), (0.4 * S, 0.0), (1.1 * S, 1.2 * S), (1.55 * S, 2.0 * S), (1.55 * S, 2.3 * S), (0.0, 2.3 * S)],
          PL.p(cx, cy, WK - 2.0), segs=24)
    lathe(f'sentry{k}', M['mjWall'], [(1.35 * S, 0.0), (1.35 * S, 2.7 * S), (0.0, 2.7 * S)], PL.p(cx, cy, WK + 0.3), segs=24)
    lathe(f'sentryCornice{k}', M['mjTrim'], [(1.6 * S, 0.0), (1.6 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(cx, cy, WK + 2.95), segs=24)
    lathe(f'sentryDome{k}', M['mjTrim'], [(1.45 * S, 0.0), (1.3 * S, 0.5 * S), (0.75 * S, 1.2 * S), (0.18 * S, 1.6 * S), (0.0, 1.65 * S)], PL.p(cx, cy, WK + 3.25),
          segs=24, smooth=True)
    lathe(f'sentryFinial{k}', M['mjTrim'], [(0.0, 0.0), (0.25 * S, 0.2 * S), (0.0, 0.7 * S)], PL.p(cx, cy, WK + 4.8), segs=12, smooth=True)
    for j in range(3):
        a = math.atan2(my, mx) + (j - 1) * 0.9
        K.opening('shade', cx + 1.35 * math.cos(a), cy + 1.35 * math.sin(a), WK + 1.2, 0.25, 1.1, math.cos(a), math.sin(a), 'rect', 0.2)

# ------------------------------------------------------------------ cannons at the bastion's embrasures
for k, u in EMBRASURES:
    if k in (2, 3):
        nx, ny = normal(OUT[k], OUT[k + 1])
        cx, cy = along(k, u, -2.6)
        ang = math.atan2(ny, nx)
        K.turned_box('wood', cx, cy, 1.9, 1.0, WK, WK + 0.55, ang)
        for side in (-1, 1):
            K.turned_box('wood', cx - ny * side * 0.55, cy + nx * side * 0.55, 0.9, 0.16, WK, WK + 0.9, ang)
        lathe(f'cannon{k}_{u:.0f}', M['mjIron'], [(0.0, -1.2 * S), (0.2 * S, -1.15 * S), (0.3 * S, -0.95 * S), (0.3 * S, -0.6 * S), (0.26 * S, 0.5 * S),
                                                  (0.2 * S, 1.5 * S), (0.24 * S, 1.6 * S), (0.24 * S, 1.75 * S), (0.0, 1.75 * S)], (0.0, 0.0, 0.0), segs=16,
              matrix=Matrix.Translation(PL.p(cx, cy, WK + 1.05)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'), smooth=True)

# ------------------------------------------------------------------ the Sea Gate in the right curtain, its frame, the landing stage before it
GU = 12.0
GX, GY = along(5, GU, 0.0)
NX, NY = normal(OUT[5], OUT[6])
GD = 2.2                                                                  # how far its frontispiece stands out from the wall
K.relief('wall', GX, GY, NX, NY, -0.6, GD, [(-4.8, -1.5), (4.8, -1.5), (4.8, SILL + 0.05), (-4.8, SILL + 0.05)])
fx, fy = GX + NX * GD, GY + NY * GD
for u in (-2.9, 2.9):                                                      # its pilasters, the entablature and the tablet over the arch
    K.relief('trim', fx, fy, NX, NY, -0.1, 0.35, [(u - 0.5, WL + 0.9), (u + 0.5, WL + 0.9), (u + 0.5, 6.6), (u - 0.5, 6.6)])
K.relief('trim', fx, fy, NX, NY, -0.1, 0.5, [(-3.7, 6.6), (3.7, 6.6), (3.7, 7.3), (-3.7, 7.3)])
K.relief('trim', fx, fy, NX, NY, -0.1, 0.25, [(-1.2, 7.3), (1.2, 7.3), (1.2, 8.6), (-1.2, 8.6)])
K.relief('trim', fx, fy, NX, NY, -0.1, 0.4, [(-1.5, 8.6), (1.5, 8.6), (0.0, 9.25)])
K.opening('trim', fx, fy, WL + 0.75, 4.1, 5.3, NX, NY, 'round', 0.4)
K.opening('shade', fx, fy, WL + 0.9, 3.2, 4.8, NX, NY, 'round', 0.5)
qx, qy = GX + NX * (GD + 3.0), GY + NY * (GD + 3.0)                         # the landing stage and its steps down into the water
ang = math.atan2(NY, NX)
for length, width, top in ((6.0, 7.0, 0.9), (6.6, 8.2, 0.6), (7.2, 9.4, 0.3)):
    K.turned_box('quay', qx + NX * (length - 6.0) / 2, qy + NY * (length - 6.0) / 2, length, width, -1.5, top, ang)
for u in (-3.0, 3.0):                                                      # its bollards
    K.box('iron', qx + NX * 2.5 - NY * u - 0.18, qy + NY * 2.5 + NX * u - 0.18, qx + NX * 2.5 - NY * u + 0.18, qy + NY * 2.5 + NX * u + 0.18, 0.85, 1.5)


def boat(x, y, a, length):
    """A blue fishing boat: its hull, the white strakes along its gunwales, its pointed bow, a thwart."""
    c, s_ = math.cos(a), math.sin(a)
    K.turned_box('boat', x, y, length, length * 0.33, -0.25, 0.55, a)
    for side in (-1, 1):
        off = side * length * 0.165
        K.turned_box('white', x - s_ * off, y + c * off, length + 0.04, 0.12, 0.38, 0.62, a)
    K.turned_box('boat', x + c * length * 0.5, y + s_ * length * 0.5, length * 0.23, length * 0.23, -0.2, 0.7, a + math.pi / 4)
    K.turned_box('wood', x - c * length * 0.1, y - s_ * length * 0.1, 0.25, length * 0.3, 0.55, 0.7, a)


for x, y, a, length in ((qx + NX * 7.5 + NY * 4.0, qy + NY * 7.5 - NX * 4.0, ang + 1.4, 5.2), (qx + NX * 6.0 - NY * 6.5, qy + NY * 6.0 + NX * 6.5, ang - 1.2, 4.8),
                        (qx + NX * 11.0 - NY * 1.0, qy + NY * 11.0 + NX * 1.0, ang + 0.3, 5.5), (-16.0, -24.0, 0.9, 5.0)):
    if PL.r(x, y) < PL.reach - 4.0:
        boat(x, y, a, length)

# ------------------------------------------------------------------ the Church of the Assumption: its bell tower, the nave, its side portal
TX0, TX1, TY0, TY1 = -22.0, -16.5, 12.25, 17.75
NX0, NX1, NY0, NY1 = -16.5, -3.0, 11.0, 19.0
K.box('white', TX0, TY0, TX1, TY1, G - 0.3, G + 19.0)
for x, sx in ((TX0, 1.0), (TX1, -1.0)):                                   # stone quoins
    for y, sy in ((TY0, 1.0), (TY1, -1.0)):
        K.box('trim', x - 0.06 * sx, y - 0.06 * sy, x + 0.36 * sx, y + 0.36 * sy, G - 0.3, G + 18.5)
tower = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.band('trim', tower, G + 12.6, G + 13.0, 0.2)
K.band('trim', tower, G + 18.5, G + 19.0, 0.35)
K.hip('roof', TX0, TY0, TX1, TY1, G + 19.0, 3.6, over=0.5)
lathe('churchCross', M['mjIron'], [(0.0, 0.0), (0.12 * S, 0.0), (0.12 * S, 1.8 * S), (0.0, 1.8 * S)], PL.p((TX0 + TX1) / 2, (TY0 + TY1) / 2, G + 22.5), segs=6)
bar('churchCrossBar', M['mjIron'], PL.p((TX0 + TX1) / 2 - 0.55, (TY0 + TY1) / 2, G + 23.7), PL.p((TX0 + TX1) / 2 + 0.55, (TY0 + TY1) / 2, G + 23.7), 0.14 * S)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):          # the belfry's arches, a slit below
    x = (TX0 + TX1) / 2 + nx * (TX1 - TX0) / 2
    y = (TY0 + TY1) / 2 + ny * (TY1 - TY0) / 2
    K.opening('trim', x, y, G + 13.8, 2.4, 3.9, nx, ny, 'round', 0.3)
    K.opening('shade', x, y, G + 14.1, 1.7, 3.3, nx, ny, 'round', 0.4)
    K.opening('shade', x, y, G + 7.5, 0.5, 1.4, nx, ny, 'rect', 0.3)
K.box('white', NX0, NY0, NX1, NY1, G - 0.3, G + 9.0)
nave = [(NX0, NY0), (NX1, NY0), (NX1, NY1), (NX0, NY1)]
K.band('trim', nave, G + 8.6, G + 9.0, 0.3)
K.band('trim', nave, G - 0.3, G + 0.7, 0.2)
K.prism_x('roof', NX0, NX1 + 0.5, [(NY0 - 0.5, G + 9.0), (NY1 + 0.5, G + 9.0), ((NY0 + NY1) / 2, G + 12.4)])
for x in (-13.6, -4.2):                                                    # the nave's windows and its buttresses
    K.opening('trim', x, NY0, G + 4.8, 1.5, 2.6, 0.0, -1.0, 'round', 0.25)
    K.opening('glass', x, NY0, G + 5.0, 1.1, 2.2, 0.0, -1.0, 'round', 0.3)
for x in (-15.2, -12.0, -9.8, -5.5):
    K.box('trim', x - 0.5, NY0 - 1.0, x + 0.5, NY0 + 0.1, G - 0.3, G + 6.2)
    K.prism_x('trim', x - 0.5, x + 0.5, [(NY0 - 1.0, G + 6.2), (NY0 + 0.1, G + 6.2), (NY0 + 0.1, G + 7.4)])
K.opening('trim', -7.65, NY0, G - 0.1, 3.0, 4.8, 0.0, -1.0, 'pointed', 0.35)  # the side portal in its Manueline frame
K.opening('dark', -7.65, NY0, G + 0.1, 2.3, 4.2, 0.0, -1.0, 'pointed', 0.45)
K.opening('door', -7.65, NY0, G - 0.1, 1.8, 3.1, 0.0, -1.0, 'round', 0.5)

# ------------------------------------------------------------------ the Grand Mosque: its five-sided minaret with the lantern, the prayer hall
MX, MY, MR = 12.0, 15.5, 2.4
lathe('minaret', M['mjWhite'], [(MR * S, -0.3 * S), (MR * S, 19.0 * S), (0.0, 19.0 * S)], PL.p(MX, MY, G), segs=5)
lathe('minaretPlinth', M['mjTrim'], [(MR * 1.06 * S, -0.3 * S), (MR * 1.06 * S, 1.2 * S), (0.0, 1.2 * S)], PL.p(MX, MY, G), segs=5)
lathe('minaretTiles', M['mjGreen'], [(MR * 1.03 * S, 16.6 * S), (MR * 1.03 * S, 17.5 * S), (0.0, 17.5 * S)], PL.p(MX, MY, G), segs=5)
lathe('minaretCornice', M['mjTrim'], [(MR * 1.12 * S, 18.7 * S), (MR * 1.12 * S, 19.1 * S), (0.0, 19.1 * S)], PL.p(MX, MY, G), segs=5)
pent = [(MX + MR * math.cos(2 * math.pi * i / 5), MY + MR * math.sin(2 * math.pi * i / 5)) for i in range(5)]
K.merlons(pent, G + 19.1, closed=True, w=0.55, h=0.85, step=1.2, depth=0.4, role='white')
lathe('lantern', M['mjWhite'], [(1.25 * S, 0.0), (1.25 * S, 3.4 * S), (0.0, 3.4 * S)], PL.p(MX, MY, G + 19.0), segs=5)
lathe('lanternCornice', M['mjTrim'], [(1.45 * S, 3.3 * S), (1.45 * S, 3.6 * S), (0.0, 3.6 * S)], PL.p(MX, MY, G + 19.0), segs=5)
lathe('lanternDome', M['mjGreen'], [(1.2 * S, 3.6 * S), (1.05 * S, 4.1 * S), (0.6 * S, 4.6 * S), (0.0, 4.8 * S)], PL.p(MX, MY, G + 19.0), segs=20, smooth=True)
for k, (r, z) in enumerate(((0.32, 5.0), (0.25, 5.55), (0.18, 6.0))):     # the finial's three gilt balls
    lathe(f'jamour{k}', M['gold'], [(0.0, -r * S), (r * 0.7 * S, -r * 0.7 * S), (r * S, 0.0), (r * 0.7 * S, r * 0.7 * S), (0.0, r * S)], PL.p(MX, MY, G + 19.0 + z),
          segs=12, smooth=True)
cylinder('jamourRod', M['gold'], 0.05 * S, 1.6 * S, PL.p(MX, MY, G + 23.7), segs=6)
for i in range(5):                                                         # on each face: two slits, a panel of blind arches, the lantern's arch
    a = 2 * math.pi * (i + 0.5) / 5
    c, s_ = math.cos(a), math.sin(a)
    ap = MR * math.cos(math.pi / 5)
    for z in (5.0, 10.0):
        K.opening('shade', MX + ap * c, MY + ap * s_, G + z, 0.35, 1.2, c, s_, 'round', 0.2)
    K.opening('trim', MX + ap * c, MY + ap * s_, G + 12.9, 2.0, 3.0, c, s_, 'rect', 0.12)
    for u in (-0.45, 0.45):
        K.opening('recess', MX + ap * c - s_ * u, MY + ap * s_ + c * u, G + 13.3, 0.62, 2.2, c, s_, 'pointed', 0.18)
    al = 1.25 * math.cos(math.pi / 5)
    K.opening('shade', MX + al * c, MY + al * s_, G + 20.0, 0.6, 1.7, c, s_, 'round', 0.2)
QX0, QX1, QY0, QY1 = 15.0, 25.0, 13.5, 21.0                                 # the prayer hall
K.box('white', QX0, QY0, QX1, QY1, G - 0.3, G + 6.2)
hall = [(QX0, QY0), (QX1, QY0), (QX1, QY1), (QX0, QY1)]
K.band('green', hall, G + 6.2, G + 6.9, -0.3)
K.band('trim', hall, G - 0.3, G + 0.5, 0.15)
for x in (17.0, 20.0, 23.0):
    K.opening('green', x, QY0, G + 2.6, 1.5, 2.4, 0.0, -1.0, 'pointed', 0.25)
    K.opening('glass', x, QY0, G + 2.8, 1.0, 2.0, 0.0, -1.0, 'pointed', 0.3)

# ------------------------------------------------------------------ the town's white houses, palms
HOUSES = [(-4.5, 0.5, 3.5, 6.5, 6.5), (5.5, 3.5, 11.0, 9.0, 7.5), (-13.0, 4.0, -7.0, 9.5, 7.0), (-2.0, 8.5, 5.0, 13.5, 9.5), (16.0, 7.5, 21.0, 12.0, 6.5),
          (-1.0, 15.0, 8.5, 20.0, 7.0), (-12.0, 21.0, -2.0, 26.0, 7.5), (2.0, 22.0, 10.0, 27.0, 6.5), (12.5, 22.5, 19.5, 27.0, 9.0), (-21.0, 20.0, -14.0, 24.5, 6.0)]
for k, (x0, y0, x1, y1, h) in enumerate(HOUSES):
    role = ('white', 'cream', 'white', 'sand')[k % 4]
    K.box(role, x0, y0, x1, y1, G - 0.3, G + h)
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band(role, outline, G + h, G + h + 0.8, -0.25)                     # the parapet round its roof terrace
    K.band('trim', outline, G + h - 0.3, G + h, 0.12)                     # the drip moulding under it
    K.band('trim', outline, G - 0.3, G + 0.4, 0.1)
    arched = role in ('cream', 'sand')
    for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):     # windows with blue shutters on every face, a row to each storey
        length = math.hypot(bx - ax, by - ay)
        dx, dy = (bx - ax) / length, (by - ay) / length
        nx, ny = dy, -dx
        n = max(1, int(length / 2.4))
        for st in range(int((h - 1.6) / 3.0) + 1):
            z = G + 1.0 + 3.0 * st
            for j in range(n):
                u = length * (j + 0.5) / n
                if st == 0 and j == 0 and ny < -0.5:
                    K.opening('trim', ax + dx * u, ay + dy * u, G - 0.15, 1.5, 2.75, nx, ny, 'round', 0.18)      # the street door
                    K.opening('door', ax + dx * u, ay + dy * u, G - 0.1, 1.05, 2.4, nx, ny, 'round', 0.25)
                    continue
                K.opening('blue', ax + dx * u, ay + dy * u, z, 0.95, 1.25, nx, ny, 'round' if arched else 'rect', 0.2)
                K.opening('glass', ax + dx * u, ay + dy * u, z + 0.1, 0.65, 1.0, nx, ny, 'round' if arched else 'rect', 0.26)
    if k % 3 != 1:                                                        # a little room on the roof, its door onto the terrace
        hx0, hy0 = x1 - 3.2, y1 - 3.0
        K.box(role, hx0, hy0, x1 - 0.5, y1 - 0.5, G + h - 0.1, G + h + 2.5)
        K.band('trim', [(hx0, hy0), (x1 - 0.5, hy0), (x1 - 0.5, y1 - 0.5), (hx0, y1 - 0.5)], G + h + 2.3, G + h + 2.55, 0.1)
        K.opening('door', hx0, hy0 + 1.25, G + h, 0.8, 1.9, -1.0, 0.0, 'rect', 0.2)
        K.opening('blue', (hx0 + x1 - 0.5) / 2, hy0, G + h + 1.0, 0.7, 0.8, 0.0, -1.0, 'rect', 0.2)
for k, (x, y, h) in enumerate(((-6.5, 9.5, 11.0), (-19.0, 8.0, 12.5), (12.5, 10.5, 10.0), (27.0, 14.0, 11.5))):
    if PL.r(x, y) < PL.reach - 4.0:
        K.palm(x, y, h, z=G, name=f'palm{k}')

# ------------------------------------------------------------------ people on the walls, the landing stage and in the streets
spots = []
for k in range(12):
    seg = rng.choice((0, 2, 3, 5))
    length = math.hypot(OUT[seg + 1][0] - OUT[seg][0], OUT[seg + 1][1] - OUT[seg][1])
    x, y = along(seg, rng.uniform(2.0, length - 2.0), -rng.uniform(2.5, 5.0))
    spots.append((x, y, WK))
spots += [(qx + NX * rng.uniform(-1.5, 2.0) - NY * rng.uniform(-2.5, 2.5), qy + NY * rng.uniform(-1.5, 2.0) + NX * rng.uniform(-2.5, 2.5), 0.9) for _ in range(4)]
spots += [(rng.uniform(-20.0, 0.0), rng.uniform(5.0, 10.0), G) for _ in range(6)] + [(rng.uniform(13.0, 25.0), rng.uniform(9.5, 12.5), G) for _ in range(3)]
K.people(spots, PL.people_scale(), seed=1542)
K.build({'wall': M['mjWall'], 'trim': M['mjTrim'], 'white': M['mjWhite'], 'cream': M['mjCream'], 'sand': M['mjSand'], 'roof': M['mjRoof'], 'green': M['mjGreen'], 'blue': M['mjBlue'],
         'door': M['mjDoor'], 'glass': M['mjGlass'], 'shade': M['mjShade'], 'dark': M['mjShade'], 'recess': M['mjRecess'], 'wood': M['mjWood'], 'iron': M['mjIron'],
         'boat': M['mjBoat'], 'quay': M['mjWall'], 'palm': M['leaf']})

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('mazagan')

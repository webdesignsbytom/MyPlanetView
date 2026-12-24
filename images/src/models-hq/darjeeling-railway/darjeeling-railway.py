# The Darjeeling Himalayan Railway in the high-quality look (hq.py, parts.py), laid out in metres, its
# loop drawn smaller than it is. The Batasia Loop: the narrow-gauge line winds round a garden on a low
# hill top and crosses over itself, the upper line on its bank above the stone-faced arch the lower one
# runs through; one of the little blue B-class tank engines, its tall black chimney puffing, pulling
# two blue carriages with cream window bands round the loop on its ballast and sleepers; in the garden
# inside the loop the war memorial, a grey granite obelisk on its stepped pedestal, among beds of
# marigolds and other flowers, gravel paths, clipped cones and a round hedge; beside the line a hill
# station: cream walls on a stone base, green windows, a green iron roof and the fretted canopy over
# the platform on its posts, the yellow name board and lamps; rows of tea bushes on the low hills
# round, a few shade trees and tall Japanese cedars, and travellers.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P darjeeling-railway.py -- darjeeling-railway-1024.png 1024 darjeeling-railway.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.06, origin=(0.0, 0.0))
S = PL.S
M['drGrass'] = material('drGrass', '#8fb35a', 0.92, vary='#82a651', vary_scale=18, bump=0.5, bump_scale=400)
M['drLawn'] = material('drLawn', '#74b04a', 0.9, vary='#69a343', vary_scale=14, bump=0.4, bump_scale=420)
M['drBank'] = material('drBank', '#8f7a5b', 0.95, vary='#7d6a4f', vary_scale=20, bump=0.6, bump_scale=260)
M['drPave'] = cavity(rubble('drPave', '#d3ccbe', '#a39b8c', 3.0, 3.0, S, vary='#c4bcab'), 0.02, 0.6)
M['drGravel'] = material('drGravel', '#ddd0af', 0.92, vary='#cdbf9c', vary_scale=60, bump=0.4, bump_scale=700)
M['drOrange'] = material('drOrange', '#ec8a20', 0.85, vary='#d77417', vary_scale=90, bump=0.8, bump_scale=900)
M['drYellow'] = material('drYellow', '#f2c92f', 0.85, vary='#deb222', vary_scale=90, bump=0.8, bump_scale=900)
M['drPink'] = material('drPink', '#dd679e', 0.85, vary='#c8558a', vary_scale=90, bump=0.8, bump_scale=900)
M['drPurple'] = material('drPurple', '#8a66c4', 0.85, vary='#7655b0', vary_scale=90, bump=0.8, bump_scale=900)
M['drWhite'] = material('drWhite', '#f2f0e6', 0.85, vary='#e2dfd0', vary_scale=90, bump=0.8, bump_scale=900)
M['drTea'] = material('drTea', '#7a6e4b', 0.95, vary='#6b6242', vary_scale=30, bump=0.5, bump_scale=300)
M['drBed'] = material('drBed', '#77706a', 0.95, vary='#6a635c', vary_scale=60, bump=0.5, bump_scale=600)
M['drBallast'] = material('drBallast', '#99938a', 0.95, vary='#7f7970', vary_scale=120, bump=0.9, bump_scale=1400)
M['drSleeper'] = material('drSleeper', '#5b4a3a', 0.9, vary='#4c3d30', vary_scale=40)
M['drRail'] = material('drRail', '#7a7671', 0.4, metallic=0.7)
M['drBlue'] = material('drBlue', '#2d67b8', 0.42, coat=0.3)
M['drBlack'] = material('drBlack', '#2a2b2e', 0.55)
M['drCream'] = material('drCream', '#efe6cb', 0.6)
M['drDark'] = material('drDark', '#27313b', 0.5)
M['drRoofLight'] = material('drRoofLight', '#d4d7d8', 0.6)
M['drRoofDark'] = material('drRoofDark', '#3b3d41', 0.6)
M['drSteam'] = material('drSteam', '#eef0f1', 0.95)
M['drGranite'] = cavity(material('drGranite', '#bdb7ac', 0.7, vary='#aba599', vary_scale=40, bump=0.3, bump_scale=300), 0.03, 0.55)
M['drObelisk'] = material('drObelisk', '#8f8b85', 0.55, vary='#827e78', vary_scale=40, bump=0.2, bump_scale=300)
M['drHedge'] = material('drHedge', '#3f7a35', 0.85, vary='#4a8a3e', vary_scale=12, bump=0.6, bump_scale=200)
M['drAzalea'] = material('drAzalea', '#e286b0', 0.8, vary='#d06f9c', vary_scale=40, bump=0.7, bump_scale=500)
M['drWhiteShrub'] = material('drWhiteShrub', '#f1eee4', 0.8, vary='#dcd8c8', vary_scale=40, bump=0.7, bump_scale=500)
M['drTopiary'] = material('drTopiary', '#2f6a33', 0.85, vary='#387639', vary_scale=12, bump=0.5, bump_scale=200)
M['drTeaBush'] = material('drTeaBush', '#3c7630', 0.85, vary='#4b873a', vary_scale=14, bump=0.8, bump_scale=320)
M['drCedar'] = material('drCedar', '#2d5636', 0.85, vary='#37643e', vary_scale=12, bump=0.6, bump_scale=160)
M['drShade'] = material('drShade', '#6b9a45', 0.85, vary='#5d8b3c', vary_scale=12, bump=0.5, bump_scale=140)
M['drWall'] = cavity(material('drWall', '#eee5cd', 0.8, vary='#e2d8bd', vary_scale=20, bump=0.2, bump_scale=300), 0.03, 0.6)
M['drStone'] = cavity(rubble('drStone', '#9d927f', '#6f665a', 2.0, 1.4, S, vary='#8c826f'), 0.03, 0.5)
M['drIronRoof'] = cavity(banded(material('drIronRoof', '#5d7f58', 0.6, vary='#557650', vary_scale=14, metallic=0.2), 'Y', 0.314 / (0.35 * S),
                                strength=0.5), 0.02, 0.6)
M['drTrim'] = material('drTrim', '#3d6247', 0.6)
M['drPlat'] = material('drPlat', '#a8a196', 0.85, vary='#9a9388', vary_scale=40, bump=0.3, bump_scale=500)
M['drCoping'] = material('drCoping', '#d6d1c6', 0.8)
M['drSign'] = material('drSign', '#ebc53a', 0.6)
M['drLamp'] = material('drLamp', '#f6f0d6', 0.4)

CX, CY, R = 0.0, -4.0, 12.0                        # the loop: its middle and the radius of its line
DP = 18.0                                          # from the loop's middle to where the line crosses itself
PX, PY = CX, CY + DP
BETA = math.acos(R / DP)
TH_L, TH_R = math.pi / 2 + BETA, 2.5 * math.pi - BETA   # where the loop meets the straight in and the straight out
TLX, TLY = CX + R * math.cos(TH_L), CY + R * math.sin(TH_L)
TRX, TRY = CX + R * math.cos(TH_R), CY + R * math.sin(TH_R)
LT = math.hypot(TLX - PX, TLY - PY)
UA = ((TLX - PX) / LT, (TLY - PY) / LT)            # the straight the line climbs in by, under the arch, to the loop
UB = ((PX - TRX) / LT, (PY - TRY) / LT)            # the straight it leaves the loop by, over the arch
ZLOW, DZ = 0.5, 4.6                                # the line's height where it runs under the arch, and its climb to the top
ZG, TILT = 2.8, 0.07                               # the garden's middle, and its rise towards the line's higher side
BED, FALL, DECK = 1.6, 3.5, 2.4                    # the rails' bed (half its width), its banks, the bank over the arch


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def to_rim(ux, uy):
    """How far a straight runs from the crossing, along (ux, uy), to just past the base's edge."""
    b = PX * ux + PY * uy
    return -b + math.sqrt(b * b - PX * PX - PY * PY + (PL.reach + 1.0) ** 2)


TA, TB = to_rim(-UA[0], -UA[1]), to_rim(*UB)
S_PU = TA                                          # distances along the line: under the arch,
S_TL = TA + LT                                     # the loop's start and end,
S_TR = S_TL + R * (TH_R - TH_L)
S_PL = S_TR + LT                                   # over the arch, and the far end
S_END = S_PL + TB
S_MID = (S_TL + S_TR) / 2
HALF_ARC = (TH_R - TH_L) / 2
MIDX, MIDY = CX + R * math.cos(TH_L + HALF_ARC), CY + R * math.sin(TH_L + HALF_ARC)
GRAD = DZ / (S_PL - S_PU)


def zline(s):
    """The height of the rails' bed at a distance s along the line."""
    return ZLOW + GRAD * min(S_PL - S_PU, max(0.0, s - S_PU))


def along(s):
    """A point of the line at a distance s along it, and its heading."""
    if s < S_TL:
        return PX + UA[0] * (s - TA), PY + UA[1] * (s - TA), UA[0], UA[1]
    if s < S_TR:
        th = TH_L + (s - S_TL) / R
        return CX + R * math.cos(th), CY + R * math.sin(th), -math.sin(th), math.cos(th)
    return TRX + UB[0] * (s - S_TR), TRY + UB[1] * (s - S_TR), UB[0], UB[1]


def near_halves(mx, my):
    """The line's two halves (the straight in with the loop's first half; the loop's second half with
    the straight out): how far each is from a point, and its bed's height there."""
    t = min(S_TL, max(0.0, (mx - PX) * UA[0] + (my - PY) * UA[1] + TA))
    d1, s1 = math.hypot(mx - PX - UA[0] * (t - TA), my - PY - UA[1] * (t - TA)), t
    t = min(S_END - S_TR, max(0.0, (mx - TRX) * UB[0] + (my - TRY) * UB[1]))
    d2, s2 = math.hypot(mx - TRX - UB[0] * t, my - TRY - UB[1] * t), S_TR + t
    a = (math.atan2(my - CY, mx - CX) - TH_L) % (2 * math.pi)
    on_arc, at_mid = abs(math.hypot(mx - CX, my - CY) - R), math.hypot(mx - MIDX, my - MIDY)
    d, s = (on_arc, S_TL + a * R) if a <= HALF_ARC else (at_mid, S_MID)
    if d < d1:
        d1, s1 = d, s
    d, s = (on_arc, S_TL + a * R) if HALF_ARC <= a <= 2 * HALF_ARC else (at_mid, S_MID)
    if d < d2:
        d2, s2 = d, s
    return d1, zline(s1), d2, zline(s2)


def base(mx, my, d1, z1, d2, z2):
    """The low hill without the line: the garden on top, the slopes round about between the heights of
    the line's two halves (nearer, more), falling away gently and a little rolling, but level by the station."""
    rho = math.hypot(mx - CX, my - CY)
    th = math.atan2(my - CY, mx - CX)
    keep = smooth((abs(th) - 0.55) / 0.3)
    out = (z1 * d2 * d2 + z2 * d1 * d1) / (d1 * d1 + d2 * d2 + 1e-6)
    out += keep * (0.4 * math.sin(0.19 * mx + 0.7) * math.sin(0.23 * my + 1.9) - 0.16 * max(0.0, rho - 15.5))
    garden = ZG + TILT * (mx - CX) * smooth((rho - 2.8) / 2.0)
    return out + (garden - out) * smooth((R - 0.5 - rho) / 2.0)


def ground(mx, my):
    """The hill with the line's bed cut and banked into it; where the line crosses itself its upper bed
    (the second half's) runs on over the first half's cutting."""
    d1, z1, d2, z2 = near_halves(mx, my)
    bed2 = BED + (DECK - BED) * smooth((7.0 - math.hypot(mx - PX, my - PY)) / 2.0)
    w1 = smooth((BED + FALL - d1) / FALL)
    w2 = smooth((bed2 + FALL - d2) / FALL)
    if d2 < bed2 and w1 > 0.0 and bed2 > BED:
        return z2
    g = base(mx, my, d1, z1, d2, z2)
    g += (z2 - g) * w2
    return g + (z1 - g) * w1


TEA_A0, TEA_A1 = math.radians(128.0), math.radians(318.0)     # the tea on the slopes in front, and behind the station
BACK_A0, BACK_A1 = math.radians(38.0), math.radians(70.0)


def in_tea(rho, th):
    a = th % (2 * math.pi)
    return rho > 15.0 and (TEA_A0 < a < TEA_A1 or BACK_A0 < a < BACK_A1)


def garden_pick(rho, th):
    """The garden: the paved round under the memorial, the gravel paths, the flower beds, the lawn."""
    if rho < 2.9:
        return 3
    k = (th - math.pi / 4) % (math.pi / 2)
    off = rho * math.sin(min(k, math.pi / 2 - k))
    if off < 0.55 or 4.2 < rho < 4.85:
        return 4
    quarter = int(((th - math.pi / 4) % (2 * math.pi)) / (math.pi / 2)) % 4
    if 3.1 < rho < 4.05 and off > 0.8:
        band = 0 if rho < 3.42 else (1 if rho < 3.74 else 2)
        return ((5, 6, 5), (7, 9, 7), (6, 5, 6), (8, 9, 8))[quarter][band]
    if abs(rho - 5.5) < 0.42 and off > 0.95:
        return (5, 8, 6, 7)[int(math.degrees(th % (2 * math.pi)) / 12.0) % 4]
    return 1


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if min(near_halves(mx, my)[0::2]) < BED + 0.1:
        return 11
    if nz < 0.62:
        return 2
    rho = math.hypot(mx - CX, my - CY)
    th = math.atan2(my - CY, mx - CX)
    if rho < 6.3:
        return garden_pick(rho, th)
    if rho < R:
        return 1
    return 10 if in_tea(rho, th) else 0


NAMES = ['drGrass', 'drLawn', 'drBank', 'drPave', 'drGravel', 'drOrange', 'drYellow', 'drPink', 'drPurple', 'drWhite', 'drTea', 'drBed']
land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=2)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
rnd = random.Random(1881)


# ------------------------------------------------------------------ the line: ballast, sleepers, rails
def strip(a, b, o0, o1):
    """The piece of a band along the line between two of its points, o0 to o1 metres to its left."""
    (ax, ay, ahx, ahy), (bx, by, bhx, bhy) = a, b
    return [(ax - ahy * o0, ay + ahx * o0), (bx - bhy * o0, by + bhx * o0), (bx - bhy * o1, by + bhx * o1), (ax - ahy * o1, ay + ahx * o1)]


N_SEG = int(S_END / 0.5)
for k in range(N_SEG):
    a, b = along(S_END * k / N_SEG), along(S_END * (k + 1) / N_SEG)
    z = zline(S_END * (k + 0.5) / N_SEG)
    K.clipped('ballast', strip(a, b, -1.1, 1.1), z - 0.3, z + 0.22)
    for off in (-0.5, 0.5):
        K.clipped('rail', strip(a, b, off - 0.06, off + 0.06), z + 0.3, z + 0.46)
s = 0.3
while s < S_END:
    x, y, hx, hy = along(s)
    z = zline(s)
    K.clipped('sleeper', [(x + hx * du - hy * dv, y + hy * du + hx * dv) for du, dv in ((-0.12, -0.85), (0.12, -0.85), (0.12, 0.85), (-0.12, 0.85))],
              z + 0.14, z + 0.3)
    s += 0.6

# ------------------------------------------------------------------ the arch where the lower line runs under the upper
NB = (UB[1], -UB[0])
NA_DOT = UA[0] * NB[0] + UA[1] * NB[1]
for sgn in (-1.0, 1.0):
    k = sgn * DECK / NA_DOT
    qx, qy = PX + UA[0] * k, PY + UA[1] * k                       # where the lower line meets the bank's face
    nx, ny = sgn * NB[0], sgn * NB[1]
    ux, uy = -ny, nx
    zb = zline(S_PU + k)
    us = [-5.0 + 0.5 * j for j in range(21)]
    face = [(u, ground(qx + ux * u + nx * 0.3, qy + uy * u + ny * 0.3) - 0.3) for u in us]
    top = [(u, near_halves(qx + ux * u - nx * 0.5, qy + uy * u - ny * 0.5)[3] + 0.75) for u in reversed(us)]
    K.relief('stone', qx, qy, nx, ny, -0.25, 0.35, face + top)
    arch = [(-1.35, zb - 0.05), (1.35, zb - 0.05)] + [(1.35 * math.cos(math.pi * t / 12), zb + 2.5 + 1.35 * math.sin(math.pi * t / 12)) for t in range(13)]
    K.relief('dark', qx, qy, nx, ny, 0.34, 0.37, arch)
    ring = ([(1.35, zb - 0.05), (1.8, zb - 0.05)] + [(1.8 * math.cos(math.pi * t / 12), zb + 2.5 + 1.8 * math.sin(math.pi * t / 12)) for t in range(13)] +
            [(-1.8, zb - 0.05), (-1.35, zb - 0.05)] + [(-1.35 * math.cos(math.pi * t / 12), zb + 2.5 + 1.35 * math.sin(math.pi * t / 12)) for t in range(13)])
    K.relief('coping', qx, qy, nx, ny, 0.3, 0.42, ring)

# ------------------------------------------------------------------ the train: a B-class tank engine and two carriages
TURN_U = Matrix.Rotation(math.pi / 2, 4, 'Y')        # a cylinder's axis turned to run along a vehicle
TURN_V = Matrix.Rotation(-math.pi / 2, 4, 'X')       # and across it
TANK = [(-0.82, 0.95), (0.82, 0.95), (0.82, 1.7), (0.7, 1.92), (0.42, 2.03), (0.0, 2.07), (-0.42, 2.03), (-0.7, 1.92), (-0.82, 1.7)]
CAB_ROOF = [(-1.05, 2.45), (1.05, 2.45), (1.05, 2.52), (0.6, 2.68), (0.0, 2.74), (-0.6, 2.68), (-1.05, 2.52)]
COACH_ROOF = [(-1.08, 2.42), (1.08, 2.42), (1.08, 2.5), (0.7, 2.7), (0.0, 2.78), (-0.7, 2.7), (-1.08, 2.5)]


def vehicle_matrix(th, half):
    """From a vehicle's own metres (u ahead, v to its left, z up from the rails' tops) to the scene: its
    middle at angle th on the loop, heading up the line, its wheels `half` metres either side on the rails."""
    rc = R * math.cos(math.asin(half / R))
    return (Matrix.Translation(PL.p(CX + rc * math.cos(th), CY + rc * math.sin(th), zline(S_TL + (th - TH_L) * R) + 0.46)) @
            Matrix.Rotation(th + math.pi / 2, 4, 'Z') @ Matrix.Rotation(-math.atan(GRAD), 4, 'Y') @ Matrix.Scale(S, 4))


def lbox(role, m, u0, u1, v0, v1, z0, z1):
    """A box in a vehicle's own metres."""
    bm = K.bm(role)
    corners = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
    add_prism(bm, [bm.verts.new(m @ Vector((u, v, z1))) for u, v in corners], [bm.verts.new(m @ Vector((u, v, z0))) for u, v in corners])


def lprism(role, m, u0, u1, prof):
    """A shape drawn across a vehicle as (v, z) points, running from u0 to u1."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(m @ Vector((u1, v, z))) for v, z in prof], [bm.verts.new(m @ Vector((u0, v, z))) for v, z in prof])


def engine(m):
    """The tank engine, chimney first up the line: footplate and frames, four wheels, the outside
    cylinders, the boiler under its saddle tank, the smokebox and the tall chimney, the cab."""
    lbox('black', m, -2.7, 2.6, -0.98, 0.98, 0.62, 0.74)
    lbox('black', m, -2.6, 2.5, -0.62, 0.62, 0.3, 0.62)
    lbox('black', m, 2.55, 2.75, -0.95, 0.95, 0.35, 0.8)
    lbox('black', m, -2.9, -2.65, -0.95, 0.95, 0.35, 0.8)
    for v0, v1 in ((-0.92, -0.3), (0.3, 0.92)):
        lbox('blue', m, 2.12, 2.58, v0, v1, 0.74, 1.22)
    for j, (u, v) in enumerate(((-0.85, -0.62), (-0.85, 0.5), (0.65, -0.62), (0.65, 0.5))):
        cylinder(f'engineWheel{j}', M['drBlack'], 0.34, 0.12, (0, 0, 0), segs=20, matrix=m @ Matrix.Translation((u, v, 0.34)) @ TURN_V)
    for j, v in enumerate((-0.88, 0.88)):
        cylinder(f'engineCylinder{j}', M['drBlack'], 0.2, 0.75, (0, 0, 0), segs=16, matrix=m @ Matrix.Translation((1.3, v, 0.52)) @ TURN_U)
    cylinder('engineBoiler', M['drBlue'], 0.52, 2.6, (0, 0, 0), segs=32, matrix=m @ Matrix.Translation((-1.0, 0.0, 1.3)) @ TURN_U)
    cylinder('engineSmokebox', M['drBlack'], 0.57, 0.85, (0, 0, 0), segs=32, matrix=m @ Matrix.Translation((1.55, 0.0, 1.3)) @ TURN_U)
    cylinder('engineDoor', M['drBlack'], 0.47, 0.1, (0, 0, 0), segs=32, matrix=m @ Matrix.Translation((2.4, 0.0, 1.3)) @ TURN_U)
    cylinder('engineLamp', M['drLamp'], 0.13, 0.25, (0, 0, 0), segs=16, matrix=m @ Matrix.Translation((2.2, 0.0, 2.0)) @ TURN_U)
    lprism('blue', m, -0.95, 1.5, TANK)
    lathe('engineChimney', M['drBlack'], [(0.17, 0.0), (0.155, 1.0), (0.2, 1.12), (0.24, 1.32), (0.0, 1.32)], (2.0, 0.0, 1.7), segs=20, matrix=m)
    lathe('engineDome', M['drBlue'], [(0.25, 0.0), (0.24, 0.2), (0.18, 0.32), (0.0, 0.37)], (0.3, 0.0, 1.95), segs=20, matrix=m, smooth=True)
    lbox('blue', m, -2.6, -0.95, -0.95, 0.95, 0.74, 2.45)
    lbox('dark', m, -2.15, -1.35, -0.97, 0.97, 1.35, 2.25)
    for v0, v1 in ((-0.78, -0.35), (0.35, 0.78)):
        lbox('dark', m, -0.97, -0.92, v0, v1, 1.9, 2.3)
    lbox('dark', m, -2.62, -2.55, -0.6, 0.6, 1.7, 2.25)
    lprism('roofDark', m, -2.75, -0.8, CAB_ROOF)


def carriage(m):
    """A carriage: underframe and bogies, the blue body with its cream band of windows, the roof."""
    lbox('black', m, -3.25, 3.25, -0.7, 0.7, 0.42, 0.68)
    for u in (-2.2, 2.2):
        lbox('black', m, u - 0.7, u + 0.7, -0.66, 0.66, 0.08, 0.45)
    for u0, u1 in ((-3.5, -3.25), (3.25, 3.5)):
        lbox('black', m, u0, u1, -0.14, 0.14, 0.45, 0.65)
    lbox('blue', m, -3.3, 3.3, -1.0, 1.0, 0.68, 2.45)
    lbox('cream', m, -3.27, 3.27, -1.03, 1.03, 1.42, 2.22)
    for j in range(6):
        u = -2.5 + j
        lbox('dark', m, u - 0.33, u + 0.33, -1.05, 1.05, 1.52, 2.12)
    lbox('dark', m, -3.33, 3.33, -0.42, 0.42, 1.52, 2.12)
    lprism('roofLight', m, -3.4, 3.4, COACH_ROOF)


TH_ENGINE = math.radians(252.0)
M_ENGINE = vehicle_matrix(TH_ENGINE, 0.75)
engine(M_ENGINE)
th = TH_ENGINE - 6.6 / R
for j in range(2):
    carriage(vehicle_matrix(th, 2.2))
    th -= 7.1 / R
STEAM = [(M_ENGINE @ Vector((2.0 - 0.55 * j, 0.08 * j, 3.25 + 0.3 * j - 0.02 * j * j)), (0.32 + 0.09 * j) * S, 0.8) for j in range(6)]
blob_cloud('steam', M['drSteam'], STEAM, subdivisions=2)

# ------------------------------------------------------------------ the garden: the war memorial, hedge and clipped cones
K.box('granite', CX - 1.6, CY - 1.6, CX + 1.6, CY + 1.6, ZG - 0.4, ZG + 0.22)
K.box('granite', CX - 1.3, CY - 1.3, CX + 1.3, CY + 1.3, ZG + 0.22, ZG + 0.44)
K.box('granite', CX - 1.0, CY - 1.0, CX + 1.0, CY + 1.0, ZG + 0.44, ZG + 0.66)
K.box('granite', CX - 0.7, CY - 0.7, CX + 0.7, CY + 0.7, ZG + 0.66, ZG + 2.55)
K.box('granite', CX - 0.82, CY - 0.82, CX + 0.82, CY + 0.82, ZG + 2.55, ZG + 2.78)
K.box('plaque', CX - 0.74, CY - 0.4, CX - 0.68, CY + 0.4, ZG + 1.3, ZG + 2.0)
lathe('obelisk', M['drObelisk'], [(0.8, 0.0), (0.55, 5.4), (0.0, 6.1)], (0, 0, 0), segs=4,
      matrix=Matrix.Translation(PL.p(CX, CY, ZG + 2.78)) @ Matrix.Rotation(math.pi / 4, 4, 'Z') @ Matrix.Scale(S, 4))
HEDGE = []
for j in range(118):
    a = 2 * math.pi * j / 118
    gap = (a - math.pi / 4) % (math.pi / 2)
    if min(gap, math.pi / 2 - gap) * 6.5 > 0.75:
        x, y = CX + 6.5 * math.cos(a), CY + 6.5 * math.sin(a)
        HEDGE.append((PL.p(x, y, ground(x, y) + 0.28), 0.42 * S, 0.95))
blob_cloud('hedge', M['drHedge'], HEDGE, subdivisions=2)
SHRUBS = {'drAzalea': [], 'drWhiteShrub': []}
for j in range(28):
    a = 2 * math.pi * (j + 0.5) / 28
    gap = (a - math.pi / 4) % (math.pi / 2)
    if min(gap, math.pi / 2 - gap) * 8.7 > 1.2:
        x, y = CX + 8.7 * math.cos(a), CY + 8.7 * math.sin(a)
        z = ground(x, y)
        for i in range(5):
            b = 2 * math.pi * i / 5 + j
            SHRUBS['drAzalea' if j % 2 else 'drWhiteShrub'].append((PL.p(x + 0.3 * math.cos(b), y + 0.3 * math.sin(b), z + 0.28), 0.32 * S, 0.8))
for name, blobs in SHRUBS.items():
    blob_cloud(name, M[name], blobs, subdivisions=2)
for j in range(8):
    a = math.pi / 4 + math.pi / 2 * (j // 2) + (0.33 if j % 2 else -0.33)
    x, y = CX + 2.7 * math.cos(a), CY + 2.7 * math.sin(a)
    lathe(f'cone{j}', M['drTopiary'], [(0.45 * S, 0.0), (0.38 * S, 0.4 * S), (0.0, 1.55 * S)], PL.p(x, y, ground(x, y) - 0.05).to_tuple(), segs=16, smooth=True)

# ------------------------------------------------------------------ the station beside the loop
SX0, SX1, SY0, SY1 = 16.4, 20.6, CY - 4.8, CY + 4.8
ZS = zline(S_TL + (2 * math.pi - TH_L) * R) + 0.75       # the platform's top and the station's floor
ZW = ZS + 3.6                                            # the walls' top
XM = (SX0 + SX1) / 2
for j in range(20):
    a0, a1 = math.radians(-30.0 + 3.0 * j), math.radians(-27.0 + 3.0 * j)
    zt = zline(S_TL + (2 * math.pi + (a0 + a1) / 2 - TH_L) * R) + 0.75
    i0, i1 = (CX + 13.15 * math.cos(a0), CY + 13.15 * math.sin(a0)), (CX + 13.15 * math.cos(a1), CY + 13.15 * math.sin(a1))
    K.solid('plat', [i0, i1, (SX0 + 0.05, i1[1]), (SX0 + 0.05, i0[1])], zt - 1.2, zt)
    K.solid('coping', [(CX + 13.1 * math.cos(a), CY + 13.1 * math.sin(a)) for a in (a0, a1)] +
            [(CX + 13.6 * math.cos(a), CY + 13.6 * math.sin(a)) for a in (a1, a0)], zt - 0.3, zt + 0.04)
K.box('stone', SX0 - 0.1, SY0 - 0.1, SX1 + 0.1, SY1 + 0.1, ZS - 1.4, ZS + 0.55)
K.box('wall', SX0, SY0, SX1, SY1, ZS + 0.55, ZW)
K.prism_y('wall', SY0, SY1, [(SX0, ZW), (SX1, ZW), (XM, ZW + 1.45)])
K.prism_y('roof', SY0 - 0.6, SY1 + 0.6, [(SX0 - 0.55, ZW - 0.365), (XM, ZW + 1.49), (SX1 + 0.55, ZW - 0.365),
                                          (SX1 + 0.55, ZW - 0.165), (XM, ZW + 1.69), (SX0 - 0.55, ZW - 0.165)])
for y0 in (SY0 - 0.62, SY1 + 0.42):
    K.prism_y('trim', y0, y0 + 0.2, [(SX0 - 0.6, ZW - 0.45), (XM, ZW + 1.42), (SX1 + 0.6, ZW - 0.45), (SX1 + 0.6, ZW - 0.3), (XM, ZW + 1.57),
                                      (SX0 - 0.6, ZW - 0.3)])
for cy in (CY - 2.3, CY + 2.3):
    K.box('stone', 19.2, cy - 0.3, 19.8, cy + 0.3, ZW + 0.4, ZW + 2.25)
    K.box('coping', 19.1, cy - 0.4, 19.9, cy + 0.4, ZW + 2.25, ZW + 2.4)
K.prism_y('canopy', SY0 + 0.4, SY1 - 0.4, [(13.85, ZW - 0.8), (SX0 + 0.05, ZW - 0.2), (SX0 + 0.05, ZW - 0.02), (13.85, ZW - 0.62)])
for y in (SY0 + 0.75, CY - 1.5, CY + 1.5, SY1 - 0.75):
    K.box('trim', 14.0, y - 0.08, 14.16, y + 0.08, ZS, ZW - 0.72)
HALF = SY1 - 0.4 - CY
TEETH = [(HALF - 2 * HALF * j / 29, ZW - (1.05 if j % 2 else 0.9)) for j in range(30)]
K.relief('cream', 13.83, CY, -1.0, 0.0, 0.0, 0.05, [(-HALF, ZW - 0.6), (HALF, ZW - 0.6)] + TEETH)
for y in (CY - 3.6, CY - 1.8, CY + 1.8):
    K.window(SX0, y, ZS + 0.9, 0.95, 1.55, -1.0, 0.0, frame='trim', glass='glass')
for y in (CY, CY + 3.6):
    K.opening('trim', SX0, y, ZS, 1.6, 2.6, -1.0, 0.0, depth=0.26)
    K.opening('door', SX0, y, ZS, 1.2, 2.4, -1.0, 0.0, depth=0.32)
for y in (CY - 2.5, CY + 2.5):
    K.window(SX1, y, ZS + 0.9, 0.95, 1.55, 1.0, 0.0, frame='trim', glass='glass')
for y, ny in ((SY0, -1.0), (SY1, 1.0)):
    K.window(XM, y, ZS + 0.9, 0.95, 1.55, 0.0, ny, frame='trim', glass='glass')
for y in (CY - 2.7, CY + 2.7):
    K.box('wood', SX0 - 0.6, y - 0.7, SX0 - 0.2, y + 0.7, ZS + 0.4, ZS + 0.5)
    K.box('wood', SX0 - 0.25, y - 0.7, SX0 - 0.15, y + 0.7, ZS + 0.5, ZS + 0.95)
ZT_SIGN = zline(S_TL + (2 * math.pi + math.radians(24.0) - TH_L) * R) + 0.75
for y in (CY + 5.0, CY + 6.4):
    K.box('trim', 15.55, y - 0.06, 15.67, y + 0.06, ZT_SIGN - 0.2, ZT_SIGN + 2.3)
K.box('sign', 15.5, CY + 4.7, 15.62, CY + 6.7, ZT_SIGN + 1.55, ZT_SIGN + 2.25)
for j in range(5):
    y = CY + 5.0 + 0.35 * j
    K.box('black', 15.46, y - 0.1, 15.5, y + 0.1, ZT_SIGN + 1.72, ZT_SIGN + 2.08)
for y in (CY - 5.9, CY + 5.6):
    zt = zline(S_TL + (2 * math.pi + math.atan2(y - CY, 13.5) - TH_L) * R) + 0.75
    K.box('black', 14.0, y - 0.07, 14.14, y + 0.07, zt, zt + 3.1)
    K.blob('lamp', 14.07, y, zt + 3.3, 0.25, 1.2)

# ------------------------------------------------------------------ tea on the slopes, shade trees, Japanese cedars
TEA = []
for row in range(8):
    rho = 15.8 + 1.15 * row
    n = int(rho * (TEA_A1 - TEA_A0) / 0.5)
    m = int(rho * (BACK_A1 - BACK_A0) / 0.5)
    for a in [TEA_A0 + (TEA_A1 - TEA_A0) * j / n for j in range(n + 1)] + [BACK_A0 + (BACK_A1 - BACK_A0) * j / m for j in range(m + 1)]:
        x, y = CX + rho * math.cos(a), CY + rho * math.sin(a)
        if PL.r(x, y) < PL.reach - 0.9 and min(near_halves(x, y)[0::2]) > BED + 1.5:
            TEA.append((PL.p(x, y, ground(x, y) + 0.22), rnd.uniform(0.42, 0.5) * S, 0.7))
blob_cloud('teaBushes', M['drTeaBush'], TEA, subdivisions=2)
CROWNS = []
for j, (a, rho, h) in enumerate(((62.0, 23.0, 7.5), (300.0, 17.5, 7.0))):
    x, y = CX + rho * math.cos(math.radians(a)), CY + rho * math.sin(math.radians(a))
    z = ground(x, y)
    cylinder(f'shadeTrunk{j}', M['trunk'], 0.18 * S, (h - 0.6) * S, PL.p(x, y, z - 0.1).to_tuple(), segs=10, r2=0.1 * S)
    for i in range(7):
        b = 2 * math.pi * i / 7 + rnd.uniform(-0.3, 0.3)
        CROWNS.append((PL.p(x + 1.3 * math.cos(b), y + 1.3 * math.sin(b), z + h - rnd.uniform(0.0, 0.5)), rnd.uniform(0.9, 1.15) * S, 0.5))
    CROWNS.append((PL.p(x, y, z + h + 0.2), 1.3 * S, 0.55))
blob_cloud('shadeCrowns', M['drShade'], CROWNS, subdivisions=2)
for j, (x, y, h) in enumerate(((0.0, 21.5, 10.5), (13.0, 11.0, 9.5), (17.5, 7.5, 10.0), (-11.0, 18.5, 9.0))):
    prof = ((0.0, 0.0), (1.3, 0.08), (1.6, 0.25), (1.35, 0.5), (0.85, 0.74), (0.3, 0.93), (0.0, 1.0))
    lathe(f'cedar{j}', M['drCedar'], [(r * S, z * h * S) for r, z in prof], PL.p(x, y, ground(x, y) - 0.1).to_tuple(), segs=16, smooth=True)

SPOTS = [(CX - 2.3, CY - 0.6, ZG), (CX + 0.6, CY - 2.3, ZG), (CX - 4.23, CY + 1.54, ground(CX - 4.23, CY + 1.54)),
         (14.8, CY - 3.0, ZS), (15.1, CY + 0.9, ZS), (14.6, CY + 2.3, ZS)]
for x, y in ((CX - 17.5, CY - 6.0), (CX - 8.5, CY - 16.2)):
    SPOTS.append((x, y, ground(x, y)))
K.people(SPOTS, PL.people_scale(1.0), seed=1881)
K.build({'ballast': M['drBallast'], 'rail': M['drRail'], 'sleeper': M['drSleeper'], 'stone': M['drStone'], 'dark': M['drDark'], 'coping': M['drCoping'],
         'black': M['drBlack'], 'blue': M['drBlue'], 'cream': M['drCream'], 'roofDark': M['drRoofDark'], 'roofLight': M['drRoofLight'],
         'granite': M['drGranite'], 'plaque': M['bronze'], 'plat': M['drPlat'], 'wall': M['drWall'], 'roof': M['drIronRoof'], 'trim': M['drTrim'],
         'canopy': M['drIronRoof'], 'glass': M['window'], 'door': M['door'], 'wood': M['wood'], 'sign': M['drSign'], 'lamp': M['drLamp']})

# turned so the arch looks at the camera and the station across the loop, the train in front
R_TURN = Matrix.Rotation(math.radians(30.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('darjeeling-railway')

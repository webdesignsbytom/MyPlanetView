# The Basilica of San Vitale, Ravenna, in the high-quality look (hq.py, parts.py), laid out in metres (u east,
# v north). In the middle the brick octagon: its ambulatory wall on two storeys of round-arched windows between
# flat buttresses and pilaster strips, under a lean-to roof of red tiles, and the octagonal drum rising out of
# it with a great three-light window on every side under its low tiled roof. On the west the narthex set askew
# to the octagon, its round-arched doorway and windows, the two round stair towers at its ends, the northern
# one raised as the bell tower; on the east the presbytery and its polygonal apse between two round chapels.
# Brick laid in long Roman courses, its tone varying from wall to wall and patch to patch. To the north the
# little cross of the Mausoleum of Galla Placidia with its square tower and blind arches; to the south the
# Benedictine cloister of the National Museum round its garden court. Gravel paths, a paved forecourt with
# box-hedged lawns, umbrella pines and ragged cypresses, and visitors everywhere.
# Run: blender -b --factory-startup -P ravenna.py -- ravenna-1024.png 1024 ravenna.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(547)
PL = Plan(0.038, origin=(0.0, 0.0))
S = PL.S
K = Kit(PL)


def xy(s, d):
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


A = math.radians(60.0)                                                # east points back and to the right, the narthex faces the camera
CA, SA = math.cos(A), math.sin(A)


def P2(u, v):
    return xy(u * CA - v * SA, u * SA + v * CA)


def N2(nu, nv):
    return xy(nu * CA - nv * SA, nu * SA + nv * CA)


def local(x, y):
    s, d = x * 0.848 - y * 0.53, x * 0.53 + y * 0.848
    return s * CA + d * SA, -s * SA + d * CA


def sd(s, d):
    """A point given straight in the camera's frame (s across, d away), as (u, v)."""
    return s * CA + d * SA, -s * SA + d * CA


def inside(u, v, margin):
    return math.hypot(*P2(u, v)) < PL.reach - margin


FRAME = math.atan2(N2(1.0, 0.0)[1], N2(1.0, 0.0)[0])                 # the u axis's angle on the tile

# ------------------------------------------------------------------ materials: brick in long courses, a different batch on each part
def brick(name, base, vary):
    """Brick in long low Roman courses: the courses' shadow lines, and the tone drifting from patch to patch."""
    return cavity(banded(material(name, base, 0.86, vary=vary, vary_scale=1.0 / (2.2 * S)), 'Z', 0.628 / (0.42 * S), strength=0.38), 0.02, 0.45)


M['rvBrick'] = brick('rvBrick', '#ad7752', '#85513a')
M['rvBrick2'] = brick('rvBrick2', '#b8835e', '#935f3e')
M['rvBrick3'] = brick('rvBrick3', '#9c664b', '#774832')
M['rvTrim'] = cavity(material('rvTrim', '#8a573d', 0.85, vary='#7b4d36', vary_scale=1.0 / (1.5 * S), bump=0.2, bump_scale=1.0 / (0.1 * S)), 0.02, 0.5)
M['rvTile'] = material('rvTile', '#b55e3a', 0.8, vary='#9e5133', vary_scale=1.0 / (1.8 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['rvTile2'] = material('rvTile2', '#a65639', 0.8, vary='#bf6a44', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['rvStone'] = material('rvStone', '#ddd4c4', 0.7, vary='#cfc5b3', vary_scale=1.0 / (0.8 * S))
M['rvGlass'] = material('rvGlass', '#3b3e42', 0.35)
M['rvAlab'] = material('rvAlab', '#d4ab6c', 0.45, vary='#c49758', vary_scale=1.0 / (0.3 * S))
M['rvDark'] = material('rvDark', '#2c2826', 0.9)
M['rvDoor'] = material('rvDoor', '#5a3b26', 0.7, vary='#4b311f', vary_scale=1.0 / (0.3 * S))
M['rvPlaster'] = material('rvPlaster', '#e0c48f', 0.85, vary='#d5b67f', vary_scale=1.0 / (2.5 * S), bump=0.12, bump_scale=1.0 / (0.25 * S))
M['rvGrass'] = material('rvGrass', '#6e9a44', 0.9, vary='#5d8a3a', vary_scale=1.0 / (2.5 * S), bump=0.6, bump_scale=1.0 / (0.08 * S))
M['rvCourt'] = material('rvCourt', '#79a64b', 0.9, vary='#6a963f', vary_scale=1.0 / (1.5 * S), bump=0.6, bump_scale=1.0 / (0.08 * S))
M['rvGravel'] = material('rvGravel', '#d6c7a6', 0.95, vary='#c8b796', vary_scale=1.0 / (1.2 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))
M['rvPave'] = rubble('rvPave', '#c9bca4', '#a89a82', 1.1, 0.8, S, vary='#bdb097')
M['rvCut'] = material('rvCut', '#8a7258', 0.95, vary='#7c654d', vary_scale=1.0 / (1.0 * S))
M['rvPine'] = material('rvPine', '#4b7537', 0.85, vary='#3f6630', vary_scale=1.0 / (2.0 * S), bump=0.5, bump_scale=1.0 / (0.3 * S))
M['rvCypress'] = material('rvCypress', '#2f5530', 0.9, vary='#284a29', vary_scale=1.0 / (1.0 * S), bump=0.6, bump_scale=1.0 / (0.2 * S))
M['rvHedge'] = material('rvHedge', '#3d6b30', 0.9, vary='#355f2a', vary_scale=1.0 / (0.8 * S), bump=0.5, bump_scale=1.0 / (0.15 * S))
M['rvTrunk'] = material('rvTrunk', '#6e4b38', 0.85, vary='#5d3f2f', vary_scale=1.0 / (0.4 * S))
M['rvIron'] = material('rvIron', '#2c2c2a', 0.5, metallic=0.6)
M['rvLampGlass'] = material('rvLampGlass', '#f1e8c8', 0.4)

# ------------------------------------------------------------------ the plan
RO, RD = 18.5, 9.6                                                    # the octagon's and the drum's corners from the middle
FLAT = RO * math.cos(math.pi / 8)
NA = math.radians(202.5)                                              # the narthex stands off the octagon's west-south-west corner
NB_U, NB_V = math.cos(NA), math.sin(NA)                               # its outward normal
NA_U, NA_V = -NB_V, NB_U                                              # along it, to the south
NC = (21.6 * NB_U, 21.6 * NB_V)
NL, NW = 15.0, 3.25
GP = (-6.0, 28.0)                                                     # the Mausoleum of Galla Placidia
CL = (-2.0, 15.0, -34.0, -21.0)                                       # the cloister
CD = 4.0


def nf(a, b):
    """A point in the narthex's frame: a along it (south), b out from it."""
    return NC[0] + a * NA_U + b * NB_U, NC[1] + a * NA_V + b * NB_V


def nloc(u, v):
    du, dv = u - NC[0], v - NC[1]
    return du * NA_U + dv * NA_V, du * NB_U + dv * NB_V


def seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / (ax * ax + ay * ay)))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


PATHS = [[nf(0.0, 9.0), nf(0.0, 40.0)],                               # from the forecourt out to the street
         [nf(-19.0, 6.0), (-20.0, 19.0), (-8.0, 23.0)],               # to Galla Placidia
         [(-8.0, 23.0), (6.0, 24.0), (18.0, 18.5), (27.0, 12.5)],      # round the north side
         [nf(17.0, 4.0), (-4.0, -19.3), (24.0, -19.3), (31.0, -14.0)]]  # along the south side past the cloister


def on_path(u, v, w=1.7):
    return any(seg_dist((u, v), a, b) < w for line in PATHS for a, b in zip(line, line[1:]))


def forecourt(u, v):
    a, b = nloc(u, v)
    return abs(a) < 19.5 and -NW < b < 9.5


def in_cloister(u, v, grow=0.0):
    return CL[0] - grow < u < CL[1] + grow and CL[2] - grow < v < CL[3] + grow


def court(u, v):
    return CL[0] + CD < u < CL[1] - CD and CL[2] + CD < v < CL[3] - CD


def kind(u, v):
    if court(u, v):
        cu, cv = 0.5 * (CL[0] + CL[1]), 0.5 * (CL[2] + CL[3])
        return 'gravel' if abs(u - cu) < 0.9 or abs(v - cv) < 0.9 or math.hypot(u - cu, v - cv) < 2.2 else 'court'
    if math.hypot(u, v) < 21.5 or forecourt(u, v) or (14.0 < u < 32.0 and abs(v) < 13.5) or in_cloister(u, v, 1.5):
        return 'pave'
    if abs(u - GP[0]) < 8.0 and abs(v - GP[1]) < 9.0:
        return 'pave'
    if on_path(u, v):
        return 'gravel'
    return 'grass'


KINDS = ['grass', 'gravel', 'pave', 'court', 'cut']
MATS = [M['rvGrass'], M['rvGravel'], M['rvPave'], M['rvCourt'], M['rvCut']]
ground_tile(lambda x, y: 0.0, MATS, lambda z, nzv, x, y: KINDS.index(kind(*local(x / S, y / S))),
            rings=180, segs=640, side=lambda z, x, y: KINDS.index('cut'), side_rows=4)


# ------------------------------------------------------------------ helpers
def oct_pts(r, cu=0.0, cv=0.0):
    return [P2(cu + r * math.cos(math.pi / 8 + k * math.pi / 4), cv + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def steps(r0, z0, r1, z1, n, lip=0.1):
    """A roof's slope from (r0, z0) to (r1, z1) in n courses of tiles, each course's foot standing proud."""
    pts = []
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        pts += [(r0 + (r1 - r0) * t0, z0 + (z1 - z0) * t0 + lip), (r0 + (r1 - r0) * t1, z0 + (z1 - z0) * t1)]
    return pts


def ring_roof(name, mat, cu, cv, prof, segs, turn):
    """A tiled roof turned round (cu, cv): segs sides, its corners turned by `turn` from the u axis."""
    lathe(name, mat, [(r * S, z * S) for r, z in prof], (0.0, 0.0, 0.0), segs=segs,
          matrix=Matrix.Translation(PL.p(*P2(cu, cv), 0.0)) @ Matrix.Rotation(FRAME + turn, 4, 'Z'))


def gable(role, p, a0, a1, b0, b1, z0, rise, courses, over=0.45):
    """A tiled gable roof over a box in a frame p(a, b), its ridge along a."""
    bm = K.bm(role)
    prof = coursed_profile(b0 - over, b1 + over, z0 - 0.15, 0.5 * (b0 + b1), z0 + rise, courses, lip=0.09)
    add_prism(bm, [bm.verts.new(PL.p(*P2(*p(a0 - over, b)), z)) for b, z in prof], [bm.verts.new(PL.p(*P2(*p(a1 + over, b)), z)) for b, z in prof])


def uv(a, b):
    return a, b


def vu(a, b):
    return b, a


def strip(role, x, y, nx, ny, w, z0, z1, d=0.25):
    K.relief(role, x, y, nx, ny, -0.1, d, [(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)])


def round_tower(name, cu, cv, r, h, mat, openings=0):
    """A round brick stair tower: string courses, slit windows on the camera's side, a belfry stage of
    arched openings if asked, a low conical roof of tiles in courses."""
    lathe(f'{name}Body', mat, [(r * S, -0.3 * S), (r * S, h * S)], PL.p(*P2(cu, cv), 0.0), segs=40)
    for z in [h * t for t in (0.33, 0.62)] + [h - 0.6]:
        lathe(f'{name}Band{z:.0f}', M['rvTrim'], [((r + 0.18) * S, z * S), ((r + 0.18) * S, (z + 0.45) * S)], PL.p(*P2(cu, cv), 0.0), segs=40)
    for k in range(7):
        ang = math.radians(150.0 + k * 20.0)                          # spread across the side turned to the camera
        nu, nv = math.cos(ang), math.sin(ang)
        x, y = P2(cu + r * nu, cv + r * nv)
        nx, ny = N2(nu, nv)
        for z in (h * 0.2, h * 0.47):
            if k % 3 == 1:
                K.opening('dark', x, y, z, 0.5, 1.3, nx, ny, 'round', 0.3)
        if openings and k % 2 == 0:
            K.opening('dark', x, y, h - 4.6, 1.3, 3.0, nx, ny, 'round', 0.5)
    ring_roof(f'{name}Roof', M['rvTile'], cu, cv, [(r + 0.4, h - 0.1), (r + 0.4, h + 0.15)] + steps(r + 0.4, h + 0.15, 0.0, h + 3.4, 6, 0.09), 24, 0.0)


# ------------------------------------------------------------------ San Vitale: the ambulatory
K.solid('brick', oct_pts(RO), -0.3, 15.5)
K.band('trim', oct_pts(RO), -0.3, 0.7, 0.18)
K.band('trim', oct_pts(RO), 7.6, 8.0, 0.2)                            # the string course between the storeys
K.band('trim', oct_pts(RO), 14.9, 15.5, 0.35)
for k in range(8):
    ang = math.pi / 8 + k * math.pi / 4
    x, y = P2(RO * math.cos(ang), RO * math.sin(ang))
    K.buttress(x, y, *N2(math.cos(ang), math.sin(ang)), 1.8, 1.0, 15.3, steps=1, role='trim2', z0=-0.3)
    side = k * math.pi / 4                                            # the flat sides face east, north-east, north...
    if k == 0:
        continue                                                      # the presbytery stands against the east side
    nu, nv = math.cos(side), math.sin(side)
    nx, ny = N2(nu, nv)
    tu, tv = -nv, nu
    for off in (-3.6, 3.6):                                           # pilaster strips dividing the side in three
        strip('trim2', *P2(FLAT * nu + off * tu, FLAT * nv + off * tv), nx, ny, 0.9, 0.7, 14.9, 0.3)
    x, y = P2(FLAT * nu, FLAT * nv)
    K.window(x, y, 2.6, 2.6, 4.6, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.45)
    for off in (-1.55, 0.0, 1.55):
        K.window(*P2(FLAT * nu + off * tu, FLAT * nv + off * tv), 9.4, 1.15, 3.6, nx, ny, shape='round', frame='trim', glass='glass', sill=False,
                 bars=False, depth=0.4)
    K.relief('trim', x, y, nx, ny, -0.1, 0.22, [(u, z + 9.2) for u, z in K.arch_band(5.4, 4.6, 4.7, 4.25, 'round')])
ring_roof('ambulatoryRoof', M['rvTile2'], 0.0, 0.0, [(RD, 15.1), (RO + 0.6, 15.1), (RO + 0.6, 15.35)] + steps(RO + 0.6, 15.35, RD, 19.3, 8, 0.1), 8, math.pi / 8)

# the drum
K.solid('brick2', oct_pts(RD), 15.0, 27.5)
K.band('trim', oct_pts(RD), 26.8, 27.5, 0.35)
K.band('trim', oct_pts(RD), 19.2, 19.6, 0.15)
FD = RD * math.cos(math.pi / 8)
for k in range(8):
    ang = math.pi / 8 + k * math.pi / 4
    K.buttress(*P2(RD * math.cos(ang), RD * math.sin(ang)), *N2(math.cos(ang), math.sin(ang)), 1.0, 0.5, 27.2, steps=1, role='trim2', z0=19.4)
    side = k * math.pi / 4
    nu, nv = math.cos(side), math.sin(side)
    nx, ny = N2(nu, nv)
    tu, tv = -nv, nu
    x, y = P2(FD * nu, FD * nv)
    K.window(x, y, 20.6, 3.6, 5.0, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.45)
    for off in (-0.6, 0.6):                                           # the two mullions of its three lights
        strip('stone', *P2(FD * nu + off * tu, FD * nv + off * tv), nx, ny, 0.22, 20.6, 24.4, 0.1)
ring_roof('drumRoof', M['rvTile'], 0.0, 0.0, [(RD, 27.1), (RD + 0.6, 27.1), (RD + 0.6, 27.35)] + steps(RD + 0.6, 27.35, 0.0, 31.2, 9, 0.1), 8, math.pi / 8)

# the presbytery, its apse and the round chapels either side
K.solid('brick', [P2(15.0, -5.5), P2(26.0, -5.5), P2(26.0, 5.5), P2(15.0, 5.5)], -0.3, 17.5)
K.band('trim', [P2(15.0, -5.5), P2(26.0, -5.5), P2(26.0, 5.5), P2(15.0, 5.5)], 16.9, 17.5, 0.3)
gable('tile', uv, 15.0, 26.0, -5.5, 5.5, 17.5, 3.0, 8)
sx, sy = N2(0.0, -1.0)
for u in (19.0, 23.5):
    K.window(*P2(u, -5.5), 11.2, 1.6, 3.4, sx, sy, shape='round', frame='trim', glass='glass', sill=True, bars=False)
APSE = [(26.0, -5.5), (28.8, -3.6), (30.2, 0.0), (28.8, 3.6), (26.0, 5.5)]
K.solid('brick3', [P2(u, v) for u, v in APSE], -0.3, 14.0)
K.band('trim', [P2(u, v) for u, v in APSE], 13.4, 14.0, 0.3)
bm = K.bm('tile2')
rim_v = [bm.verts.new(PL.p(*P2(u + 0.4 * (u - 26.0) / 4.0, v * 1.07), 13.9)) for u, v in APSE]
apex = bm.verts.new(PL.p(*P2(26.0, 0.0), 16.6))
for a, b in zip(rim_v, rim_v[1:]):
    bm.faces.new((a, b, apex))
for cv in (-9.3, 9.3):
    K.solid('brick3', [P2(17.0, cv - 2.0), P2(25.0, cv - 2.0), P2(25.0, cv + 2.0), P2(17.0, cv + 2.0)], -0.3, 9.0)
    gable('tile2', uv, 17.0, 25.0, cv - 2.0, cv + 2.0, 9.0, 1.4, 4, over=0.3)
    round_tower(f'chapel{cv:.0f}', 22.0, cv + 1.6 * (1 if cv > 0 else -1), 3.0, 10.5, M['rvBrick3'])

# ------------------------------------------------------------------ the narthex, askew to the octagon, and its two round towers
NO = [nf(-NL, -NW), nf(NL, -NW), nf(NL, NW), nf(-NL, NW)]
K.solid('brick3', NO, -0.3, 11.0)
K.band('trim', NO, -0.3, 0.6, 0.15)
K.band('trim', NO, 10.4, 11.0, 0.3)
gable('tile', nf, -NL, NL, -NW, NW, 11.0, 2.7, 7)
fx, fy = N2(NB_U, NB_V)
K.portal(*P2(*nf(0.0, NW)), 0.0, 2.6, 4.8, fx, fy, orders=2, shape='round', frame='stone', inner='shade', door='door', step=0.4)
for a in (-12.0, -8.0, -4.0, 4.0, 8.0, 12.0):
    K.window(*P2(*nf(a, NW)), 1.6, 1.8, 3.2, fx, fy, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(*P2(*nf(a, NW)), 7.0, 1.0, 1.9, fx, fy, shape='round', frame='trim', glass='glass', sill=True, bars=False)
for a in (-14.2, -10.0, -6.0, -2.0, 2.0, 6.0, 10.0, 14.2):
    strip('trim2', *P2(*nf(a, NW)), fx, fy, 0.8, 0.6, 10.4, 0.25)
round_tower('belltower', *nf(-NL - 1.2, 0.0), 3.3, 27.5, M['rvBrick3'], openings=1)
round_tower('stairtower', *nf(NL + 1.2, 0.0), 3.3, 19.5, M['rvBrick'])

# ------------------------------------------------------------------ the Mausoleum of Galla Placidia: a brick cross, its square tower, blind arches
gu, gv = GP
CROSS = [(-2.3, -6.4), (2.3, -6.4), (2.3, -2.3), (5.1, -2.3), (5.1, 2.3), (2.3, 2.3), (2.3, 6.4), (-2.3, 6.4), (-2.3, 2.3), (-5.1, 2.3), (-5.1, -2.3), (-2.3, -2.3)]
K.solid('brick3', [P2(gu + a, gv + b) for a, b in CROSS], -0.3, 7.0)
K.band('trim', [P2(gu + a, gv + b) for a, b in CROSS], 6.5, 7.0, 0.22)
gable('tile2', vu, gv - 6.4, gv + 6.4, gu - 2.3, gu + 2.3, 7.0, 2.0, 5, over=0.35)
gable('tile2', uv, gu - 5.1, gu + 5.1, gv - 2.3, gv + 2.3, 7.0, 2.0, 5, over=0.35)
K.solid('brick3', [P2(gu - 2.9, gv - 2.9), P2(gu + 2.9, gv - 2.9), P2(gu + 2.9, gv + 2.9), P2(gu - 2.9, gv + 2.9)], 7.0, 11.4)
K.band('trim', [P2(gu - 2.9, gv - 2.9), P2(gu + 2.9, gv - 2.9), P2(gu + 2.9, gv + 2.9), P2(gu - 2.9, gv + 2.9)], 10.9, 11.4, 0.25)
ring_roof('gpRoof', M['rvTile'], gu, gv, [(4.1, 11.25), (4.6, 11.25), (4.6, 11.45)] + steps(4.6, 11.45, 0.0, 13.0, 5, 0.08), 4, math.pi / 4)
for (a, b), (nu, nv) in (((0.0, -6.4), (0.0, -1.0)), ((-5.1, 0.0), (-1.0, 0.0)), ((0.0, 6.4), (0.0, 1.0)), ((5.1, 0.0), (1.0, 0.0))):
    x, y = P2(gu + a, gv + b)
    nx, ny = N2(nu, nv)
    K.relief('trim2', x, y, nx, ny, -0.1, 0.3, [(u, z + 0.6) for u, z in K.arch_band(3.9, 5.6, 3.0, 5.1, 'round')])
    K.window(x, y, 3.2, 0.7, 1.4, nx, ny, shape='round', frame='trim', glass='alab', sill=False, bars=False)
for (a, b), (nu, nv) in (((-2.3, -4.35), (-1.0, 0.0)), ((2.3, -4.35), (1.0, 0.0)), ((-3.7, -2.3), (0.0, -1.0)), ((3.7, -2.3), (0.0, -1.0))):
    x, y = P2(gu + a, gv + b)
    nx, ny = N2(nu, nv)
    K.relief('trim2', x, y, nx, ny, -0.1, 0.25, [(u, z + 0.6) for u, z in K.arch_band(2.8, 5.2, 2.0, 4.7, 'round')])
for (nu, nv) in ((0.0, -1.0), (-1.0, 0.0)):
    x, y = P2(gu + 2.9 * nu, gv + 2.9 * nv)
    K.window(x, y, 8.4, 0.7, 1.4, *N2(nu, nv), shape='round', frame='trim', glass='alab', sill=False, bars=False)

# ------------------------------------------------------------------ the cloister of the National Museum
u0, u1, v0, v1 = CL
RANGES = [(u0, u1, v0, v0 + CD, 'u', (0.0, -1.0)), (u0, u1, v1 - CD, v1, 'u', (0.0, 1.0)),
          (u0, u0 + CD, v0 + CD, v1 - CD, 'v', (-1.0, 0.0)), (u1 - CD, u1, v0 + CD, v1 - CD, 'v', (1.0, 0.0))]
for a0, a1, b0, b1, axis, (onu, onv) in RANGES:
    K.solid('plaster', [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)], -0.3, 9.6)
    K.band('trim', [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)], 9.1, 9.6, 0.25)
    if axis == 'u':
        gable('tile2', uv, a0, a1, b0, b1, 9.6, 1.8, 5, over=0.35)
    else:
        gable('tile', vu, b0, b1, a0, a1, 9.6, 1.8, 5, over=0.35)
    inu, inv = -onu, -onv                                             # the court side: an arcade below, windows above
    if axis == 'u':
        b_in = b1 if onv < 0 else b0
        p0, p1 = P2(a0 + CD, b_in), P2(a1 - CD, b_in)
        b_out = b0 if onv < 0 else b1
        o0, o1 = P2(a0, b_out), P2(a1, b_out)
    else:
        a_in = a1 if onu < 0 else a0
        p0, p1 = P2(a_in, b0), P2(a_in, b1)
        a_out = a0 if onu < 0 else a1
        o0, o1 = P2(a_out, b0), P2(a_out, b1)
    nx, ny = N2(inu, inv)
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(2, int(L / 2.8))
    for k in range(n):
        t = (k + 0.5) / n
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        K.opening('shade', x, y, 0.0, 2.0, 3.4, nx, ny, 'round', 0.8)
        K.window(x, y, 5.6, 0.9, 1.7, nx, ny, shape='rect', frame='trim', glass='glass', sill=True, bars=False)
    if onu < 0 or onv < 0:                                            # the outer faces turned to the camera
        ox, oy = N2(onu, onv)
        L = math.hypot(o1[0] - o0[0], o1[1] - o0[1])
        n = max(2, int(L / 3.4))
        for k in range(n):
            t = (k + 0.5) / n
            x, y = o0[0] + (o1[0] - o0[0]) * t, o0[1] + (o1[1] - o0[1]) * t
            for z in (1.4, 5.6):
                K.window(x, y, z, 1.0, 1.9, ox, oy, shape='rect', frame='trim', glass='glass', sill=True, bars=False)
cu_, cv_ = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
lathe('cloisterWell', M['rvStone'], [(p * S, q * S) for p, q in ((0.0, 0.0), (1.0, 0.0), (1.0, 0.95), (0.8, 0.95), (0.8, 0.2), (0.0, 0.2))],
      PL.p(*P2(cu_, cv_), 0.0), segs=20)
for su in (-1, 1):
    for sv in (-1, 1):
        for j in range(3):
            K.blob('hedge', *P2(cu_ + su * (2.8 + rng.uniform(-0.6, 0.6)), cv_ + sv * (1.8 + rng.uniform(-0.4, 0.4))), 0.5, rng.uniform(0.6, 0.9), 0.8)


# ------------------------------------------------------------------ gardens: box hedges round the forecourt's lawns, umbrella pines, cypresses
def blocked(u, v, gap):
    if math.hypot(u, v) < RO + gap or (14.0 - gap < u < 30.5 + gap and abs(v) < 11.5 + gap):
        return True
    a, b = nloc(u, v)
    if abs(a) < NL + 4.6 + gap and -NW - gap < b < NW + 3.4 + gap:
        return True
    if abs(u - GP[0]) < 5.1 + gap and abs(v - GP[1]) < 6.4 + gap or in_cloister(u, v, gap):
        return True
    return forecourt(u, v) or on_path(u, v, 1.7 + gap)


for sgn in (-1, 1):                                                   # two lawns either side of the forecourt's walk, hedged round
    a0, a1 = sorted((sgn * 3.0, sgn * 16.0))
    for (pa, pb), (qa, qb) in (((a0, 10.5), (a1, 10.5)), ((a0, 10.5), (a0, 22.0)), ((a1, 10.5), (a1, 22.0))):
        n = int(math.hypot(qa - pa, qb - pb) / 0.9)
        for k in range(n + 1):
            a, b = pa + (qa - pa) * k / n, pb + (qb - pb) * k / n
            if inside(*nf(a, b), 2.0):
                K.blob('hedge', *P2(*nf(a, b)), 0.35, 0.7, 0.85)
    for a in [a0 + 2.0 + 2.6 * k for k in range(int((a1 - a0 - 2.0) / 2.6))]:   # clipped box balls in rows across the lawn
        for b in (13.0, 15.8, 18.6):
            if inside(*nf(a, b), 2.0):
                K.blob('hedge', *P2(*nf(a, b)), 0.65, 0.75, 1.0)


def umbrella_pine(k, u, v, h, r):
    """An umbrella pine: a bare leaning trunk forking under a broad flat crown."""
    x, y = P2(u, v)
    lean = rng.uniform(0, 2 * math.pi)
    lx, ly = math.cos(lean) * 1.2, math.sin(lean) * 1.2
    tube(f'pineTrunk{k}', M['rvTrunk'], [PL.p(x, y, 0.0), PL.p(x + lx * 0.4, y + ly * 0.4, h * 0.4), PL.p(x + lx, y + ly, h * 0.72)], 0.38 * S)
    for j in range(3):
        a = lean + 2 * math.pi * j / 3
        tube(f'pineBranch{k}{j}', M['rvTrunk'], [PL.p(x + lx, y + ly, h * 0.7), PL.p(x + lx + r * 0.45 * math.cos(a), y + ly + r * 0.45 * math.sin(a), h * 0.86)], 0.2 * S)
    CROWNS.append((PL.p(x + lx, y + ly, h * 0.93), r * 0.62 * S, 0.5))
    for j in range(10):
        a, rr = 2 * math.pi * j / 10 + rng.uniform(-0.25, 0.25), r * rng.uniform(0.45, 0.62)
        CROWNS.append((PL.p(x + lx + rr * math.cos(a), y + ly + rr * math.sin(a), h * 0.88 + rng.uniform(-0.3, 0.3)), r * rng.uniform(0.42, 0.52) * S, 0.55))


def cypress(u, v, h, r):
    """A cypress: a narrow ragged column of foliage, rounded at the top."""
    x, y = P2(u, v)
    n = 7
    for j in range(n):
        t = j / (n - 1)
        rr = r * (1.0 - 0.45 * t * t) * rng.uniform(0.85, 1.1)
        CYPRESS.append((PL.p(x + rng.uniform(-0.25, 0.25), y + rng.uniform(-0.25, 0.25), 1.2 + t * (h - 2.6)), rr * S, 1.9))


CROWNS, CYPRESS = [], []
PINES = [(-24.0, 22.0), (-13.0, 29.0), (-1.0, 32.0), (12.0, 31.0), (22.0, 24.0), (28.0, 14.0)]                 # a backdrop of pines behind
for k, (s, d) in enumerate(PINES):
    u, v = sd(s, d)
    r = rng.uniform(4.8, 5.8)
    if inside(u, v, r + 1.0) and not blocked(u, v, 1.0):
        umbrella_pine(k, u, v, rng.uniform(13.0, 16.0), r)
CYPRESSES = [nf(-23.0, 6.0), nf(23.0, 6.0), (-1.0, 35.0), (3.0, 32.0), (26.0, 17.5), (30.0, 13.5), (21.0, -27.0), (23.5, -24.0)]
for u, v in CYPRESSES:
    if inside(u, v, 3.0) and not blocked(u, v, -1.0):
        cypress(u, v, rng.uniform(11.0, 14.5), rng.uniform(1.2, 1.6))
for gu in range(-40, 41, 6):                                         # clumps of shrubs about the lawns
    for gv in range(-40, 41, 6):
        u, v = gu + rng.uniform(-2.0, 2.0), gv + rng.uniform(-2.0, 2.0)
        if rng.random() < 0.5 and inside(u, v, 3.0) and kind(u, v) == 'grass' and not blocked(u, v, 1.5):
            for _ in range(3):
                CROWNS.append((PL.p(*P2(u + rng.uniform(-1.2, 1.2), v + rng.uniform(-1.2, 1.2)), 0.7), rng.uniform(0.9, 1.4) * S, 0.85))
blob_cloud('pineCrowns', M['rvPine'], CROWNS, subdivisions=2)
blob_cloud('cypresses', M['rvCypress'], CYPRESS, subdivisions=2)

# benches and lamps along the walks
for line in PATHS:
    for a, b in zip(line, line[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        tu, tv = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for t in [x / L for x in range(6, int(L) - 3, 12)]:
            u, v = a[0] + (b[0] - a[0]) * t + 2.2 * tv, a[1] + (b[1] - a[1]) * t - 2.2 * tu
            if inside(u, v, 3.0) and not blocked(u, v, -2.0):
                K.lamp(*P2(u, v), h=3.6, role='iron')

# ------------------------------------------------------------------ visitors
SPOTS = []
for _ in range(1600):
    if len(SPOTS) >= 50:
        break
    u, v = rng.uniform(-40.0, 40.0), rng.uniform(-40.0, 40.0)
    if not inside(u, v, 3.0):
        continue
    a, b = nloc(u, v)
    walk = forecourt(u, v) and b > NW + 0.8 or on_path(u, v, 1.2) or court(u, v) and kind(u, v) == 'gravel' or RO + 0.8 < math.hypot(u, v) < 21.0
    if not walk or 14.0 < u < 31.0 and abs(v) < 14.0 or abs(a) < NL + 4.6 and -NW - 0.8 < b < NW + 0.8:
        continue
    if any(math.hypot(u - p, v - q) < 1.4 for p, q in SPOTS):
        continue
    SPOTS.append((u, v))
K.people([(*P2(u, v), 0.0) for u, v in SPOTS], PL.people_scale(1.5), seed=547)

K.build({'brick': M['rvBrick'], 'brick2': M['rvBrick2'], 'brick3': M['rvBrick3'], 'trim': M['rvTrim'], 'trim2': M['rvBrick3'], 'tile': M['rvTile'],
         'tile2': M['rvTile2'], 'stone': M['rvStone'], 'glass': M['rvGlass'], 'alab': M['rvAlab'], 'dark': M['rvDark'], 'shade': M['rvDark'],
         'door': M['rvDoor'], 'plaster': M['rvPlaster'], 'hedge': M['rvHedge'], 'pine': M['rvPine'], 'cypress': M['rvCypress'],
         'iron': M['rvIron'], 'lampGlass': M['rvLampGlass']})
render('ravenna')

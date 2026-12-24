# Syracuse in the high-quality look (hq.py, parts.py), laid out in metres: the Greek theatre of the
# Neapolis cut into the limestone of the Temenite hill. Its fan of seats rising from the orchestra,
# the rows in nine wedges between stairways, the walkway of the diazoma half way up and above it
# twice as many stairways, the ends of the rows running into the rock; the round orchestra with the
# drain at the foot of the seats, and before it the foundations of the stage buildings, low block
# walls, fallen drums and the trenches cut in the rock. Over the top rows the rock-cut terrace and
# the rock face behind it with the Nymphaeum's grotto and its basin, the votive niches and the
# sockets of the portico's beams. Beside it the Latomia del Paradiso, the old quarry: its sheer cliff
# streaked by the weather, the Ear of Dionysius opening in it, the tall cave narrowing to a point
# like an ear, and on the quarry floor its garden of lemon and orange trees with the path to the
# cave. Umbrella pines, cypresses and olives on the hill, shrubs along the cliff tops, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P syracuse.py -- syracuse-1024.png 1024 syracuse.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.035)
S = PL.S

CA, SA = math.cos(math.radians(32)), math.sin(math.radians(32))   # the camera's turn: u to the right, w away
OU, OW, AX = -2.5, -11.0, math.radians(96)                         # the orchestra's middle (u, w), the theatre's axis
HS = math.radians(90)                                               # half the fan's spread
R0, RIN = 6.0, 6.7                                                  # the orchestra; the drain round it
D, H = 0.7, 0.37                                                    # a row's depth and rise
NL, NU = 15, 10                                                     # the rows below and above the diazoma
RL, ZL = RIN + NL * D, NL * H
RD = RL + 1.5                                                       # the diazoma's walkway
ZW = ZL - 0.04
ZU0 = ZW + 1.1                                                      # the first row above it
RO = RD + NU * D
ZTOP = ZU0 + (NU - 1) * H
ZT, RT = ZTOP - 0.05, RO + 3.2                                      # the terrace, the rock face behind it
ZH = 16.0                                                           # the hill's top
CLIFF = [(27.8, -5.5), (29.3, -6.6), (30.3, -7.3), (36.3, -7.0), (39.0, -7.9), (41.8, -7.6)]   # the quarry's cliff (u, w)
EU = 33.3                                                           # the Ear along it

M['sySeat'] = cavity(material('sySeat', '#e2d5b2', 0.86, vary='#d8caa4', vary_scale=12, bump=0.3, bump_scale=300), 0.03, 0.5)
M['syStair'] = cavity(material('syStair', '#cdbf9a', 0.88, vary='#c4b590', vary_scale=12, bump=0.3, bump_scale=300), 0.03, 0.5)
M['syRock'] = cavity(material('syRock', '#d3c39d', 0.93, vary='#c6b58f', vary_scale=8, bump=0.6, bump_scale=160), 0.05, 0.45)
M['syBlock'] = cavity(material('syBlock', '#dccfab', 0.88, vary='#d1c39e', vary_scale=10, bump=0.35, bump_scale=260), 0.03, 0.5)


def weather(mat, pale, tops):
    """Gives a plain material its life, no lines drawn: a broad drift of tone, some stretches darker
    and browner and some paler; the damp darkening the foot of the walls; the undersides of ledges
    darker; and with `tops` the worn tops paler."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    pos = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Position'], pos.inputs['Vector'])
    nor = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], nor.inputs['Vector'])

    def mix(kind, fac, a, b):
        m = n.new('ShaderNodeMix')
        m.data_type, m.blend_type = 'RGBA', kind
        if isinstance(fac, float):
            m.inputs['Factor'].default_value = fac
        else:
            l.new(fac, m.inputs['Factor'])
        for idx, v in ((6, a), (7, b)):
            if isinstance(v, tuple):
                m.inputs[idx].default_value = v
            else:
                l.new(v, m.inputs[idx])
        return m.outputs[2]

    def ranged(sock, a, b, lo, hi):
        r = n.new('ShaderNodeMapRange')
        r.clamp = True
        l.new(sock, r.inputs['Value'])
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = a, b
        r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = lo, hi
        return r.outputs['Result']

    drift = n.new('ShaderNodeTexNoise')
    l.new(geo.outputs['Position'], drift.inputs['Vector'])
    drift.inputs['Scale'].default_value = 1.0 / (6.0 * S)
    drift.inputs['Detail'].default_value = 2.0
    tone = mix('MIX', ranged(drift.outputs['Fac'], 0.36, 0.64, 0.0, 1.0), mix('MULTIPLY', 1.0, src, (0.82, 0.77, 0.72, 1.0)), mix('MIX', 0.24, src, lin(pale)))
    tone = mix('MULTIPLY', ranged(pos.outputs['Z'], G, G + 1.0 * S, 1.0, 0.0), tone, (0.6, 0.55, 0.52, 1.0))
    tone = mix('MULTIPLY', ranged(nor.outputs['Z'], -0.1, -0.8, 0.0, 1.0), tone, (0.66, 0.62, 0.58, 1.0))
    if tops:
        tone = mix('MIX', ranged(nor.outputs['Z'], 0.6, 0.95, 0.0, 0.28), tone, lin(pale))
    l.new(tone, base)


def streaks(mat, dark, amount):
    """Long upright streaks where the rain has run down a rock face, darker and greyer."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (1.3 * S), 1.0 / (1.3 * S), 1.0 / (9.0 * S))
    l.new(geo.outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nz.inputs['Detail'].default_value = 3.0
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(nz.outputs['Fac'], r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = 0.5, 0.68
    r.inputs['To Max'].default_value = amount
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(r.outputs['Result'], m.inputs['Factor'])
    l.new(src, m.inputs[6])
    m.inputs[7].default_value = lin(dark)
    l.new(m.outputs[2], base)


weather(M['sySeat'], '#f4ecd6', True)
weather(M['syStair'], '#e4d9bf', True)
weather(M['syRock'], '#ece2c8', True)
streaks(M['syRock'], '#8c8574', 0.45)
weather(M['syBlock'], '#efe5cc', True)
M['syCave'] = material('syCave', '#2a221c', 0.95)
M['syCaveLit'] = material('syCaveLit', '#665340', 0.95)
M['syNiche'] = material('syNiche', '#9a8664', 0.95)
M['syPine'] = material('syPine', '#4a7a3a', 0.8, vary='#3f6d31', vary_scale=14, bump=0.4, bump_scale=90)
M['syShrub'] = material('syShrub', '#5b8540', 0.85, vary='#4f7a37', vary_scale=14, bump=0.4, bump_scale=90)
M['syOlive'] = material('syOlive', '#7f9468', 0.85, vary='#73885d', vary_scale=14, bump=0.4, bump_scale=90)
M['syLemon'] = material('syLemon', '#f2d63c', 0.5)
M['syOrange'] = material('syOrange', '#f08a22', 0.5)
M['syGrass'] = material('syGrass', '#aaa56b', 0.95, vary='#9f9a60', vary_scale=30, bump=0.35, bump_scale=500)
M['syRockG'] = material('syRockG', '#a99b79', 0.95, vary='#9d8f6e', vary_scale=14, bump=0.5, bump_scale=300)
M['syFloor'] = material('syFloor', '#d6c9a6', 0.92, vary='#ccbf9b', vary_scale=20, bump=0.3, bump_scale=400)
M['syOrch'] = material('syOrch', '#ccb68c', 0.95, vary='#c3ac82', vary_scale=24, bump=0.3, bump_scale=500)
M['syPath'] = material('syPath', '#e3d8be', 0.95, vary='#dacdb1', vary_scale=40, bump=0.3, bump_scale=400)
M['syEarth'] = material('syEarth', '#a58d68', 0.95)
M['syGarden'] = material('syGarden', '#7e9b54', 0.9, vary='#739049', vary_scale=24, bump=0.4, bump_scale=400)
M['syTrench'] = material('syTrench', '#9c8c6e', 0.95)
M['syScrub'] = material('syScrub', '#7d7a4b', 0.95, vary='#737043', vary_scale=16, bump=0.5, bump_scale=300)


# ------------------------------------------------------------------ where things are
def plan(u, w):
    """The plan's (x, y) of a point given across the picture (u) and into it (w)."""
    return CA * u + SA * w, -SA * u + CA * w


def view(x, y):
    return CA * x - SA * y, SA * x + CA * y


def vec(nu, nw):
    return CA * nu + SA * nw, -SA * nu + CA * nw


def at(d, th):
    """d metres from the orchestra's middle, th from the theatre's axis (to the left)."""
    a = AX + th
    return plan(OU + d * math.cos(a), OW + d * math.sin(a))


def st(s, t):
    """s metres along the axis (towards the seats), t across it (to the right)."""
    return plan(OU + s * math.cos(AX) + t * math.sin(AX), OW + s * math.sin(AX) - t * math.cos(AX))


def inward(th):
    return vec(-math.cos(AX + th), -math.sin(AX + th))


def polar(u, w):
    du, dw = u - OU, w - OW
    return math.hypot(du, dw), (math.atan2(dw, du) - AX + math.pi) % (2 * math.pi) - math.pi


def outside(d, th):
    """How far a point lies beyond the fan's end rays, sideways (negative inside the fan)."""
    return d * math.sin(max(-math.pi / 2, min(math.pi / 2, abs(th) - HS)))


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the hill, the hollow of the theatre, the quarry
def seat_top(d):
    """A height over every row of seats at d metres out."""
    if d <= RL:
        return min(ZL, H * (d - RIN) / D + H)
    if d < RD:
        return ZW
    if d <= RO:
        return min(ZTOP, ZU0 + H * (d - RD) / D)
    return ZT


def under(d):
    """The ground hidden under the seats and stairways."""
    if d < RL - 0.3:
        return (ZL - 0.1) * (d - RIN - 0.05) / (RL - RIN - 0.01) - 0.35
    if d < RD:
        return ZW - 0.4
    return ZW + (ZTOP - 0.1 - ZW) * (d - RD) / (RO + 0.5 - RD) - 0.35


def shoulder(d):
    return ZT * (1 - smooth((d - RT) / 6.0))


def hill(u, w):
    """The Temenite hill: its crest just behind the theatre's rock face, which runs on into the
    quarry's cliff, falling away behind; it dies away round the theatre's left end."""
    d, th = polar(u, w)
    q = d - RT - 0.1
    a = (1 - smooth((math.degrees(th) - 25.0) / 35.0)) * (1 - smooth((-HS - th) / math.radians(6)))
    behind = ZH * a * smooth(q / 0.3) * (1 - 0.5 * smooth((q - 7.0) / 14.0))
    c = w - cliff_w(u)
    return max(behind, ZH * smooth((u - 26.8) / 1.0) * smooth(c / 0.6) * (1 - 0.5 * smooth((c - 8.0) / 14.0)))


def cliff_w(u):
    if u <= CLIFF[0][0]:
        return CLIFF[0][1]
    for (u0, w0), (u1, w1) in zip(CLIFF, CLIFF[1:]):
        if u <= u1:
            return w0 + (w1 - w0) * (u - u0) / (u1 - u0)
    return CLIFF[-1][1]


# the trenches of the stage's foundations, (s0, s1, t0, t1)
CUTS = [(-9.0, -8.2, -12.0, 12.0), (-10.8, -9.6, -2.5, 2.5), (-12.8, -12.0, -13.2, 13.2), (-15.4, -14.6, -15.0, 15.0),
        (-15.4, -8.2, 15.4, 16.1), (-15.4, -8.2, -16.1, -15.4), (-12.8, -8.2, 5.6, 6.3), (-12.8, -8.2, -6.3, -5.6),
        (-15.4, -12.0, -0.35, 0.35)]


def trench(s, t):
    return any(s0 < s < s1 and t0 < t < t1 for s0, s1, t0, t1 in CUTS)


def height_m(x, y):
    u, w = view(x, y)
    d, th = polar(u, w)
    e = outside(d, th)
    if e < 0.2 and d < RT + 0.15:
        if d < R0:
            return 0.0
        if d < RIN:
            return -0.4
        return under(d) if d < RO + 0.15 else ZT
    if e < 0.2:
        z = max(hill(u, w), shoulder(d))
    elif d < RIN:
        z = hill(u, w)
    else:
        top = shoulder(d) if d > RT else seat_top(d) + 0.15
        z = max(hill(u, w), top * (1 - smooth((e - 0.2) / (0.9 * top + 0.3))))
    if w < cliff_w(u) + 0.3:
        z *= 1 - smooth((u - 27.5) / 1.5)
    # the hill comes down to the turf's top well inside the rim (24 Dec 2026, the user's base fix: it made a tall
    # side at the edge); the slope starts past the Ear, so the cliff over the cave keeps its height
    z *= smooth((PL.reach - 0.8 - PL.r(x, y)) / 8.0)
    if trench(d * math.cos(th), -d * math.sin(th)):
        z -= 0.7
    return z


PATHS = [((1.0, -43.0), (-1.5, -30.5)), ((-1.5, -30.5), (-18.5, -30.0)), ((-18.5, -30.0), (-12.6, -17.2)),
         ((-1.5, -30.5), (14.5, -28.0)), ((14.5, -28.0), (7.8, -15.6)), ((EU, -34.0), (EU, -8.6)), ((16.0, -24.0), (EU, -24.0))]


def on_path(u, w):
    for (au, aw), (bu, bw) in PATHS:
        t = max(0.0, min(1.0, ((u - au) * (bu - au) + (w - aw) * (bw - aw)) / ((bu - au) ** 2 + (bw - aw) ** 2)))
        if math.hypot(u - au - t * (bu - au), w - aw - t * (bw - aw)) < 1.15:
            return True
    return False


def pick(z, nz, x, y):
    u, w = view(x / S, y / S)
    d, th = polar(u, w)
    e = outside(d, th)
    if e < 0.2 and d < RT + 0.15:
        if d < R0:
            return 3
        if d < RIN:
            return 7
        return 1 if d < RO + 0.15 else 2
    if d < R0:
        return 3
    s, t = d * math.cos(th), -d * math.sin(th)
    if -17.2 < s < -6.0 and abs(t) < 16.5:
        return 7 if trench(s, t) else 2
    if on_path(u, w):
        return 4
    X, Y = x / S, y / S
    if math.hypot(height_m(X + 0.8, Y) - height_m(X - 0.8, Y), height_m(X, Y + 0.8) - height_m(X, Y - 0.8)) > 0.75:
        return 8
    if w < cliff_w(u) and (u > 28.0 or u > 15.0 and w < -20.0 - 0.6 * (u - 15.0) and z < 0.3 * S):
        return 6
    return 0


land = ground_tile(lambda x, y: height_m(x / S, y / S) * S,
                   [M['syGrass'], M['syRockG'], M['syFloor'], M['syOrch'], M['syPath'], M['syEarth'], M['syGarden'], M['syTrench'], M['syScrub']],
                   pick, rings=340, segs=1000, side=5)
K = Kit(PL)


def loft(role, sections):
    """A solid through a run of cross-sections, each a closed ring of (x, y, z) points."""
    bm = K.bm(role)
    rings = [[bm.verts.new(PL.p(x, y, z)) for x, y, z in sec] for sec in sections]
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    for ra, rb in zip(rings, rings[1:]):
        for k in range(len(ra)):
            j = (k + 1) % len(ra)
            bm.faces.new((ra[k], ra[j], rb[j], rb[k]))


# ------------------------------------------------------------------ the seats
def wedge(role, prof, lo, off_lo, hi, off_hi, m):
    """A wedge of seats between two rays, its sides off_lo and off_hi metres in from them (out past
    the fan's ends), the (d, z) profile swept round between."""
    secs = []
    for j in range(m + 1):
        sec = []
        for d, z in prof:
            a0, a1 = lo + math.asin(off_lo / d), hi - math.asin(off_hi / d)
            sec.append((*at(d, a0 + (a1 - a0) * j / m), z))
        secs.append(sec)
    loft(role, secs)


def aisle(th, width, d0, d1, z0, z1, n, zb0, zb1):
    """A stairway down the ray at th: n steps from d0 to d1 rising evenly from z0 to z1, its sides
    sunk in the wedges each side."""
    prof = [(d0, zb0)]
    for j in range(n):
        zz = z0 + (z1 - z0) * (j + 1) / n
        prof += [(d0 + (d1 - d0) * j / n, zz), (d0 + (d1 - d0) * (j + 1) / n, zz)]
    prof.append((d1, zb1))
    cu, cw = math.cos(AX + th), math.sin(AX + th)
    bm = K.bm('stair')
    sides = []
    for sg in (1, -1):
        pu, pw = -cw * sg * width / 2, cu * sg * width / 2
        sides.append([bm.verts.new(PL.p(*plan(OU + dd * cu + pu, OW + dd * cw + pw), zz)) for dd, zz in prof])
    add_prism(bm, sides[0], sides[1])


low_prof = [(RIN, -0.9), (RIN, H)]
for i in range(1, NL):
    low_prof += [(RIN + i * D, i * H), (RIN + i * D, (i + 1) * H)]
low_prof += [(RL, ZL), (RL, ZL - 0.9)]
up_prof = [(RD, ZW - 0.7), (RD, ZU0)]
for k in range(1, NU):
    up_prof += [(RD + k * D, ZU0 + (k - 1) * H), (RD + k * D, ZU0 + k * H)]
up_prof += [(RO + 0.5, ZTOP), (RO + 0.5, ZTOP - 1.4)]

low_rays = [-HS + 2 * HS * k / 9 for k in range(10)]
up_rays = [-HS + 2 * HS * k / 18 for k in range(19)]
for k in range(9):
    wedge('seat', low_prof, low_rays[k], 0.45 if k else -0.6, low_rays[k + 1], 0.45 if k < 8 else -0.6, 8)
    if k:
        aisle(low_rays[k], 1.1, RIN + 0.05, RL + 0.04, 0.0, ZL - 0.1, 2 * NL, -0.9, ZL - 0.9)
for k in range(18):
    wedge('seat', up_prof, up_rays[k], 0.375 if k else -0.6, up_rays[k + 1], 0.375 if k < 17 else -0.6, 5)
    if k:
        aisle(up_rays[k], 0.95, RD, RO + 0.5, ZW, ZTOP - 0.1, 2 * NU, ZW - 0.7, ZTOP - 1.4)
wedge('seat', [(RL - 0.05, ZW - 1.0), (RL - 0.05, ZW), (RD + 0.05, ZW), (RD + 0.05, ZW - 1.0)], -HS, -0.6, HS, -0.6, 64)

# ------------------------------------------------------------------ the rock face over the terrace: the Nymphaeum, niches, beam sockets
runs, cur = [], []
for k in range(-91, 61):
    th = math.radians(k)
    top = min(height_m(*at(RT + 0.45, th)), height_m(*at(RT + 2.6, th))) - 0.06
    if top > ZT + 0.3:
        cur.append((th, top))
    elif cur:
        runs.append(cur)
        cur = []
if cur:
    runs.append(cur)
face = {}
for run in runs:
    if len(run) > 1:
        loft('rock', [[(*at(RT, th), ZT - 0.5), (*at(RT, th), top), (*at(RT + 2.6, th), top), (*at(RT + 2.6, th), ZT - 0.5)] for th, top in run])
        face.update({round(math.degrees(th)): top for th, top in run})

nx, ny = inward(0.0)
K.opening('caveLit', *at(RT, 0.0), ZT - 0.1, 5.4, 4.5, nx, ny, 'round', 0.3)
K.opening('cave', *at(RT, 0.0), ZT - 0.1, 4.2, 3.8, nx, ny, 'round', 0.5)
for s0, s1, t0, t1 in ((RT - 2.3, RT - 1.95, -2.1, 2.1), (RT - 1.0, RT - 0.65, -2.1, 2.1), (RT - 1.95, RT - 1.0, -2.1, -1.75), (RT - 1.95, RT - 1.0, 1.75, 2.1)):
    K.solid('block', [st(s0, t0), st(s1, t0), st(s1, t1), st(s0, t1)], ZT - 0.2, ZT + 0.45)
K.solid('water', [st(RT - 2.0, -1.8), st(RT - 0.95, -1.8), st(RT - 0.95, 1.8), st(RT - 2.0, 1.8)], ZT - 0.2, ZT + 0.32)
rng = random.Random(7)
for k in range(-84, 37, 5):
    if abs(k) < 8 or face.get(k, 0.0) < ZT + 3.0:
        continue
    th = math.radians(k + rng.uniform(-1.5, 1.5))
    big = rng.random() < 0.3
    K.opening('niche', *at(RT, th), ZT + rng.uniform(1.0, 2.6), 1.0 if big else 0.65, 1.3 if big else 0.9, *inward(th), 'rect', 0.2)
for k in range(-14, 15):
    if abs(k) > 3:
        th = math.radians(1.7 * k)
        K.opening('niche', *at(RT, th), ZT + 4.3, 0.36, 0.36, *inward(th), 'rect', 0.2)

# ------------------------------------------------------------------ the stage's foundations
def sbox(s0, s1, t0, t1, z1):
    K.solid('block', [st(s0, t0), st(s1, t0), st(s1, t1), st(s0, t1)], -0.1, z1)


for t0, t1 in ((-11.0, -7.2), (-5.2, -1.0), (1.6, 4.6), (7.2, 11.0)):           # the stylobate of the proskenion
    sbox(-11.6, -11.0, t0, t1, 0.55)
for sg in (1, -1):                                                               # the side wings, broken down
    sbox(-14.2, -13.0, min(sg * 10.0, sg * 14.6), max(sg * 10.0, sg * 14.6), 1.1 if sg > 0 else 0.8)
    sbox(-13.0, -9.6, min(sg * 13.6, sg * 14.8), max(sg * 13.6, sg * 14.8), 0.85 if sg > 0 else 1.15)
for t0, t1, h in ((-15.5, -8.0, 0.75), (-6.0, 2.5, 1.0), (4.5, 15.5, 0.7)):     # the back wall of the stage building
    sbox(-16.9, -16.1, t0, t1, h)
for s0, t0, h in ((-13.9, -3.4, 0.5), (-10.4, 8.6, 0.4), (-16.0, 3.0, 0.45), (-7.6, -9.0, 0.5)):   # loose blocks
    sbox(s0, s0 + 0.9, t0, t0 + 1.6, h)
for k, (s, t, h) in enumerate(((-13.6, -1.6, 0.7), (-13.5, 8.4, 0.6), (-16.0, -10.8, 0.65), (-10.1, -12.6, 0.55))):   # column drums
    lathe(f'syDrum{k}', M['syBlock'], [(0.48 * S, 0.0), (0.48 * S, h * S)], PL.p(*st(s, t), -0.05), segs=20)

# ------------------------------------------------------------------ the Latomia del Paradiso: the cliff and the Ear of Dionysius
us = sorted({u for u, _ in CLIFF} | {28.0 + k for k in range(14)})
secs = []
for u in us:
    w = cliff_w(u)
    top = min(height_m(*plan(u, w + 0.45)), height_m(*plan(u, w + 2.6))) - 0.06
    secs.append([(*plan(u, w), -0.4), (*plan(u, w), top), (*plan(u, w + 2.6), top), (*plan(u, w + 2.6), -0.4)])
loft('rock', secs)
fu, fw = 36.3 - 30.3, -7.0 + 7.3
fl = math.hypot(fu, fw)
nx, ny = vec(fw / fl, -fu / fl)
ex, ey = plan(EU, cliff_w(EU))
for role, inset, top, out in (('caveLit', 0.0, 14.0, 0.06), ('cave', 1.0, 13.2, 0.1)):
    left, right = [], []
    for i in range(25):
        t = i / 24
        z = -0.3 + (top + 0.3) * t
        left.append((-2.7 * (1 - t) ** 0.8 + 0.7 * math.sin(math.pi * t) + inset * 0.55 * (1 - t), z))
        right.append((2.4 * (1 - t) ** 0.65 + 0.9 * math.sin(math.pi * t) - inset * (1 - t), z))
    K.relief(role, ex, ey, nx, ny, -0.35, out, left + right[-2::-1])
for u, w, r in ((29.2, -8.4, 0.9), (37.5, -8.8, 1.1), (38.6, -9.6, 0.6), (40.2, -9.3, 0.8)):   # fallen blocks at the foot
    K.blob('rock', *plan(u, w), r * 0.5, r, 0.7)

# ------------------------------------------------------------------ trees, shrubs
def pine(k, u, w, h, r):
    x, y = plan(u, w)
    z = height_m(x, y)
    cylinder(f'syPineTrunk{k}', M['trunk'], 0.3 * S, (h + 0.3) * S, PL.p(x, y, z - 0.3), segs=10, r2=0.18 * S)
    lr = random.Random(k)
    for j in range(6):
        a = 2 * math.pi * j / 6 + lr.random()
        K.blob('pine', x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a), z + h + lr.uniform(-0.4, 0.3), r * 0.55, 0.45)
    K.blob('pine', x, y, z + h + 0.5, r * 0.6, 0.5)


def citrus(name, u, w, fruit):
    x, y = plan(u, w)
    tree(name, *PL.xy(x, y), h=4.4 * S, r=1.8 * S, mat='leafDark', z=PL.p(x, y, 0.0).z)
    lr = random.Random(name)
    for k in range(11):
        a, e = lr.uniform(0, 2 * math.pi), lr.uniform(0.7, 1.05)
        K.blob(fruit, x + 1.8 * math.cos(a) * e, y + 1.8 * math.sin(a) * e, 4.4 * 0.68 + 0.9 * (1.0 - e) + lr.uniform(-0.4, 0.6), 0.22)


for k, (u, w, h, r) in enumerate(((-18.0, 16.0, 9.0, 4.2), (-2.0, 23.0, 10.0, 4.5), (12.0, 19.0, 8.5, 4.0), (32.0, 2.0, 9.0, 4.2),
                                  (37.0, 9.0, 8.0, 3.8), (-32.0, 6.0, 8.5, 3.8))):
    pine(k, u, w, h, r)
for k, (u, w, h) in enumerate(((-9.0, 20.5, 10.0), (-6.5, 22.0, 8.5), (21.0, -27.0, 8.0), (-29.0, -22.0, 7.5))):
    x, y = plan(u, w)
    cypress(f'syCypress{k}', *PL.xy(x, y), h=h * S, r=1.2 * S, z=PL.p(x, y, height_m(x, y)).z)
for k, (u, w) in enumerate(((-22.0, -30.0), (16.0, -33.0), (-34.0, -8.0))):
    x, y = plan(u, w)
    tree(f'syOlive{k}', *PL.xy(x, y), h=5.0 * S, r=2.6 * S, mat='syOlive', z=PL.p(x, y, height_m(x, y)).z)
for k, (u, w, fruit) in enumerate(((27.8, -15.0, 'lemon'), (28.0, -26.5, 'orange'), (23.5, -31.0, 'lemon'), (18.5, -28.0, 'orange'),
                                   (38.5, -12.0, 'orange'), (22.5, -20.5, 'lemon'))):
    citrus(f'syCitrus{k}', u, w, fruit)
for u in (29.0, 31.5, 35.5, 38.0, 40.5):                                          # shrubs along the cliff's top
    x, y = plan(u, cliff_w(u) + 1.0)
    K.blob('shrub', x, y, height_m(x, y) + 0.2, 1.2, 0.7)
for k in (-70, -52, -36, 18, 30):                                                 # and along the rock face's
    x, y = at(RT + 1.3, math.radians(k))
    K.blob('shrub', x, y, height_m(x, y) + 0.2, 1.1, 0.7)

# ------------------------------------------------------------------ visitors
K.people([(*at(3.0, 0.5), 0.0), (*at(4.2, -1.3), 0.0), (*at(RIN + 5.5 * D, -0.07), 6 * H), (*at(RIN + 9.5 * D, 0.42), 10 * H),
          (*at(RIN + 12.5 * D, -0.75), 13 * H), (*at(RD + 3.5 * D, 0.1), ZU0 + 3 * H), (*at(RD + 7.5 * D, -0.46), ZU0 + 7 * H),
          (*at((RL + RD) / 2, -0.3), ZW), (*at(RT - 1.5, -0.8), ZT), (*at(RT - 3.0, 0.3), ZT), (*st(-10.2, 8.0), 0.0),
          (*plan(EU, -20.0), 0.0), (*plan(33.8, -10.2), 0.0), (*plan(32.4, -11.0), 0.0), (*plan(0.5, -38.0), 0.0), (*plan(-10.0, -30.3), 0.0)],
         PL.people_scale(), seed=1953)
K.build({'seat': M['sySeat'], 'stair': M['syStair'], 'rock': M['syRock'], 'block': M['syBlock'], 'cave': M['syCave'], 'caveLit': M['syCaveLit'],
         'niche': M['syNiche'], 'water': M['water'], 'pine': M['syPine'], 'shrub': M['syShrub'], 'lemon': M['syLemon'], 'orange': M['syOrange']})
render('syracuse')

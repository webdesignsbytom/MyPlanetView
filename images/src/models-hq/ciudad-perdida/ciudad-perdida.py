# Ciudad Perdida (Teyuna, the Lost City of the Tairona) in the high-quality look (hq.py, parts.py), laid out
# in metres: the round terraces stepping up a low forested ridge in the Sierra Nevada de Santa Marta, each
# a lawn ringed by its wall of rounded river stones, mossy and stained, the higher terraces standing on
# the lower ones; on their lawns the rings of flat stones where the houses stood. The stone stairways
# of slabs climbing from terrace to terrace up the middle and to the terraces either side, the slab
# paths across the lawns and the stepping-stone trail up from the forest. Two round huts on the upper
# terraces, their walls of cane and mud and their tall conical thatch with its top-knot. The jungle
# round the edge: broad-crowned trees and palms, ferns at the foot of the slope, mossy boulders; visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P ciudad-perdida.py -- ciudad-perdida-1024.png 1024 ciudad-perdida.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.052)
S = PL.S

CA, SA = math.cos(math.radians(32)), math.sin(math.radians(32))   # the camera's turn: u to the right, w away
CT, ST = math.cos(math.radians(10)), math.sin(math.radians(10))   # the site's own frame, turned from the picture's

# the terraces from the lowest up: (a, b) of the middle, radius; their levels follow from the slope
TERR = [(-8.5, -15.0, 6.5), (8.0, -13.5, 6.0), (-0.5, -6.0, 7.5), (-14.0, -3.0, 5.5), (13.0, -2.0, 5.5), (1.5, 4.5, 7.0),
        (-11.5, 10.5, 5.5), (13.0, 11.0, 5.0), (1.5, 15.5, 6.0)]


# ------------------------------------------------------------------ where things are
def plan(u, w):
    return CA * u + SA * w, -SA * u + CA * w


def view(x, y):
    return CA * x - SA * y, SA * x + CA * y


def vec(nu, nw):
    return CA * nu + SA * nw, -SA * nu + CA * nw


def site(a, b):
    """The plan's (x, y) of a point in the site's own frame: a across the ridge, b up it."""
    return plan(CT * a - ST * b, ST * a + CT * b)


def to_site(u, w):
    return CT * u + ST * w, -ST * u + CT * w


def sdir(na, nb):
    return vec(CT * na - ST * nb, ST * na + CT * nb)


SANG = math.atan2(sdir(1, 0)[1], sdir(1, 0)[0])                     # the site frame's turn in the plan


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ materials
def weather(mat, pale, tops):
    """A broad drift of tone, some stretches darker and some paler; undersides darker; with `tops`
    the tops paler."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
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
    drift.inputs['Scale'].default_value = 1.0 / (5.0 * S)
    drift.inputs['Detail'].default_value = 2.0
    tone_ = mix('MIX', ranged(drift.outputs['Fac'], 0.36, 0.64, 0.0, 1.0), mix('MULTIPLY', 1.0, src, (0.8, 0.82, 0.74, 1.0)), mix('MIX', 0.22, src, lin(pale)))
    tone_ = mix('MULTIPLY', ranged(nor.outputs['Z'], -0.1, -0.8, 0.0, 1.0), tone_, (0.66, 0.65, 0.6, 1.0))
    if tops:
        tone_ = mix('MIX', ranged(nor.outputs['Z'], 0.6, 0.95, 0.0, 0.3), tone_, lin(pale))
    l.new(tone_, base)


def streaks(mat, dark, amount):
    """Long upright streaks of damp and moss down a wall's face."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (1.1 * S), 1.0 / (1.1 * S), 1.0 / (5.0 * S))
    l.new(geo.outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nz.inputs['Detail'].default_value = 3.0
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(nz.outputs['Fac'], r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = 0.48, 0.68
    r.inputs['To Max'].default_value = amount
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(r.outputs['Result'], m.inputs['Factor'])
    l.new(src, m.inputs[6])
    m.inputs[7].default_value = lin(dark)
    l.new(m.outputs[2], base)


M['cpStone'] = cavity(rubble('cpStone', '#8f8c7f', '#a09d90', 4.0, 2.4, S, vary='#7e816c', joint=0.06), 0.04, 0.42)   # rounded river stones about 0.8 x 0.5 m
weather(M['cpStone'], '#aaa797', True)
streaks(M['cpStone'], '#59614a', 0.4)
M['cpFlag'] = cavity(rubble('cpFlag', '#a5a193', '#8f8c80', 6.0, 4.0, S, vary='#979385', joint=0.07), 0.03, 0.5)        # the flat slabs of the stairs and rings
weather(M['cpFlag'], '#b8b4a6', True)
M['cpLawn'] = material('cpLawn', '#79a94a', 0.95, vary='#6c9b41', vary_scale=24, bump=0.35, bump_scale=500)
M['cpForest'] = material('cpForest', '#53732f', 0.95, vary='#49672a', vary_scale=14, bump=0.5, bump_scale=300)
M['cpBanks'] = material('cpBanks', '#5c8536', 0.95, vary='#537a30', vary_scale=18, bump=0.45, bump_scale=400)
M['cpBank'] = material('cpBank', '#6b5a41', 0.95, vary='#5f4f38', vary_scale=12, bump=0.5, bump_scale=300)
M['cpHut'] = material('cpHut', '#a3865f', 0.9, vary='#917550', vary_scale=18, bump=0.5, bump_scale=160)
M['cpThatch'] = thatch('cpThatch', '#b49863', '#86693f')
M['cpShade'] = material('cpShade', '#2f2a24', 0.9)
M['cpPole'] = material('cpPole', '#6e5538', 0.8)
M['cpTree'] = material('cpTree', '#3d6a2a', 0.9, vary='#356026', vary_scale=8)
M['cpTree2'] = material('cpTree2', '#4c7b30', 0.9, vary='#43712b', vary_scale=8)
M['cpTree3'] = material('cpTree3', '#5b8a37', 0.9, vary='#517f31', vary_scale=8)
M['cpPalm'] = material('cpPalm', '#4f7f33', 0.85, vary='#46742d', vary_scale=10)
M['cpFern'] = material('cpFern', '#46702b', 0.9, vary='#3d6526', vary_scale=10, bump=0.4, bump_scale=200)


# ------------------------------------------------------------------ the ridge and the terraces' levels
def h0(a, b):
    """The ridge before the terraces: low, highest towards the back, falling away either side."""
    return 0.3 + 6.5 * math.exp(-((a / 17.0) ** 2 + ((b - 13.0) / 22.0) ** 2))


LEV = []
for i, (ta, tb, R) in enumerate(TERR):
    top = 0.0
    for k in range(72):
        t = 2 * math.pi * k / 72
        pa, pb = ta + R * math.cos(t), tb + R * math.sin(t)
        if not any(math.hypot(pa - a2, pb - b2) < R2 - 0.6 for a2, b2, R2 in TERR[i + 1:]):
            top = max(top, h0(pa, pb))
    lev = top + 0.6
    for j in range(i):
        a2, b2, R2 = TERR[j]
        if math.hypot(ta - a2, tb - b2) < R + R2 - 1.0:
            lev = max(lev, LEV[j] + 0.9)
    LEV.append(lev)


def skirt(a, b):
    """The grassy banks the terraces stand in: from a little under each one's lawn they fall to the
    ridge, but never rise to within 0.4 m of a lower terrace's lawn beside its wall."""
    h = h0(a, b)
    for (ta, tb, R), lev in zip(TERR, LEV):
        h = max(h, lev - 1.3 - 0.45 * max(0.0, math.hypot(a - ta, b - tb) - R))
    for (ta, tb, R), lev in zip(TERR, LEV):
        d = math.hypot(a - ta, b - tb)
        if d < R + 2.5:
            h = min(h, lev - 0.4 + 0.45 * max(0.0, d - R))
    return h


def ground_z(a, b):
    """The banks, and each terrace's lawn level within its wall (the step hidden in the wall)."""
    h = skirt(a, b)
    for (ta, tb, R), lev in zip(TERR, LEV):
        h += (lev - h) * smooth((R - 0.2 - math.hypot(a - ta, b - tb)) / 0.3)
    return h


def lawn_of(a, b):
    """The terrace whose lawn a point is on, or None."""
    found = None
    for i, (ta, tb, R) in enumerate(TERR):
        if math.hypot(a - ta, b - tb) < R - 0.55:
            found = i
    return found


def height_m(x, y):
    return ground_z(*to_site(*view(x, y))) * smooth((PL.reach - 0.3 - PL.r(x, y)) / 2.5)


def pick(z, nz, x, y):
    a, b = to_site(*view(x / S, y / S))
    if lawn_of(a, b) is not None and nz > 0.95:
        return 0
    if nz < 0.8:
        return 2
    return 3 if skirt(a, b) > h0(a, b) + 0.25 else 1


land = ground_tile(lambda x, y: height_m(x / S, y / S) * S, [M['cpLawn'], M['cpForest'], M['cpBank'], M['cpBanks']], pick, rings=320, segs=960, side=2)
K = Kit(PL)
rng = random.Random(1094367)


# ------------------------------------------------------------------ the builders
def arc(role, ta, tb, r0, r1, th0, th1, z0, z1):
    """A piece of a ring from angle th0 to th1 (radians, round (ta, tb)), r0 to r1 out, z0 to z1."""
    n = max(3, int((th1 - th0) * r1 / 0.45))
    ths = [th0 + (th1 - th0) * k / n for k in range(n + 1)]
    pts = [site(ta + r1 * math.cos(t), tb + r1 * math.sin(t)) for t in ths] + [site(ta + r0 * math.cos(t), tb + r0 * math.sin(t)) for t in reversed(ths)]
    K.solid(role, pts, z0, z1)


def ring(role, ta, tb, r0, r1, z0, z1, gaps=()):
    """A whole ring, broken by gaps (angle, half width in radians), in pieces of at most 120 degrees."""
    cuts = sorted((t - h, t + h) for t, h in gaps) or [(0.0, 0.0)]
    free = [(cuts[k][1], cuts[k + 1][0]) for k in range(len(cuts) - 1)] + [(cuts[-1][1], cuts[0][0] + 2 * math.pi)]
    for f0, f1 in free:
        n = max(1, math.ceil((f1 - f0) / math.radians(120)))
        for k in range(n):
            arc(role, ta, tb, r0, r1, f0 + (f1 - f0) * k / n, f0 + (f1 - f0) * (k + 1) / n, z0, z1)


GAPS = {i: [] for i in range(len(TERR))}
FEET = []


def steps(a0, b0, a1, b1, z0, z1, width):
    """Slab steps from (a0, b0) at z0 up to (a1, b1) at z1, none below the ground."""
    n = max(2, math.ceil((z1 - z0) / 0.22))
    x0, y0 = site(a0, b0)
    x1, y1 = site(a1, b1)
    ang = math.atan2(y1 - y0, x1 - x0)
    run = math.hypot(a1 - a0, b1 - b0)
    for k in range(n):
        t = (k + 0.5) / n
        am, bm = a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
        g = ground_z(am, bm)
        top = min(z1, max(z0 + (z1 - z0) * (k + 1) / n, g + 0.12))
        K.turned_box('flag', *site(am, bm), run / n, width, min(z0, g) - 0.6, top, ang)


def climb(j, deg, width=1.4):
    """A stairway climbing terrace j's wall at `deg` (0 along a, -90 facing the camera), from the
    ground or lawn below up onto its lawn; the wall is left open for it."""
    ta, tb, R = TERR[j]
    th = math.radians(deg)
    ca, sa = math.cos(th), math.sin(th)
    run = 3.0
    for _ in range(3):
        z0 = ground_z(ta + (R + run) * ca, tb + (R + run) * sa)
        run = math.ceil((LEV[j] + 0.03 - z0) / 0.22) * 0.33
    steps(ta + (R + run) * ca, tb + (R + run) * sa, ta + (R - 0.8) * ca, tb + (R - 0.8) * sa, z0, LEV[j] + 0.03, width)
    GAPS[j].append((th, (width / 2 - 0.05) / R))
    FEET.append((ta + (R + run) * ca, tb + (R + run) * sa, ta + R * ca, tb + R * sa))
    return FEET[-1][:2]


def path(pts, lev, width=1.0):
    """A path of slabs across a lawn, its top a little proud of the grass, each length a touch
    higher and narrower than the last where they overlap at the bends."""
    for k, ((a0, b0), (a1, b1)) in enumerate(zip(pts, pts[1:])):
        x0, y0 = site(a0, b0)
        x1, y1 = site(a1, b1)
        K.turned_box('flag', *site((a0 + a1) / 2, (b0 + b1) / 2), math.hypot(a1 - a0, b1 - b0) + width * 0.4, width - 0.04 * k, lev - 0.2,
                     lev + 0.06 + 0.02 * k, math.atan2(y1 - y0, x1 - x0))


def hut(i, da, db):
    """A round house on terrace i: its ring of foundation stones, walls of cane and mud with a dark
    door, a tall conical thatch and its top-knot."""
    ta, tb, R = TERR[i]
    a, b, z = ta + da, tb + db, LEV[i]
    ring('flag', a, b, 2.4, 3.1, z - 0.2, z + 0.16)
    x, y = site(a, b)
    cylinder(f'cpHutWall{i}', M['cpHut'], 2.45 * S, 2.1 * S, PL.p(x, y, z + 0.1), segs=40)
    lathe(f'cpHutRoof{i}', M['cpThatch'], [(3.35 * S, 0.0), (2.9 * S, 0.9 * S), (1.9 * S, 2.6 * S), (0.9 * S, 4.0 * S), (0.3 * S, 4.8 * S), (0.12 * S, 5.1 * S)],
          PL.p(x, y, z + 1.85), segs=40)
    lathe(f'cpHutKnot{i}', M['cpThatch'], [(0.45 * S, 0.0), (0.38 * S, 0.5 * S), (0.05 * S, 1.2 * S)], PL.p(x, y, z + 6.85), segs=16)
    cylinder(f'cpHutPole{i}', M['cpPole'], 0.08 * S, 1.9 * S, PL.p(x, y, z + 6.75), segs=8)
    dx, dy = site(a, b - 2.45)
    K.opening('shade', dx, dy, z + 0.1, 0.95, 1.7, *sdir(0, -1), 'rect', 0.3)
    K.opening('pole', dx, dy, z + 0.05, 1.3, 1.9, *sdir(0, -1), 'rect', 0.24)


# ------------------------------------------------------------------ the stairways (each opens its wall), the trail and the paths
foot = climb(2, -94)
for j, deg in ((0, -100), (1, -78), (3, -62), (4, -118), (6, -66), (7, -114)):
    climb(j, deg, 1.2)
head5 = climb(5, -88)
head8 = climb(8, -90)
trail = [(0.9, -26.5), (0.6, -24.0), (foot[0], foot[1] - 0.3)]
for (a0, b0), (a1, b1) in zip(trail, trail[1:]):
    n = max(1, round(math.hypot(a1 - a0, b1 - b0) / 0.75))
    for k in range(n):
        t = (k + 0.5) / n
        am, bm = a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
        g = ground_z(am, bm)
        K.turned_box('flag', *site(am + rng.uniform(-0.1, 0.1), bm), 1.4, 0.55, g - 0.4, g + 0.12, SANG + rng.uniform(-0.08, 0.08))
ta, tb, R = TERR[2]
path([(0.4, tb - R + 0.9), (0.9, -9.0), (head5[0], head5[1] - 0.2)], LEV[2])
ta, tb, R = TERR[5]
path([(head5[0] + 0.1, tb - R + 0.9), (1.3, 3.0), (head8[0], head8[1] - 0.2)], LEV[5])

# ------------------------------------------------------------------ the terraces' walls and the rings of the houses on their lawns
for i, (ta, tb, R) in enumerate(TERR):
    low = min(h0(ta + (R + 0.3) * math.cos(t), tb + (R + 0.3) * math.sin(t)) for t in (2 * math.pi * k / 36 for k in range(36)))
    ring('stone', ta, tb, R - 0.7, R + 0.1, low - 0.6, LEV[i] + 0.1, GAPS[i])
for i, da, db, r in ((0, -1.6, -0.6, 2.8), (1, 1.2, 0.2, 2.6), (2, -4.0, -1.2, 2.8), (2, 4.5, -1.2, 2.0), (3, -0.4, 0.4, 2.8), (4, 0.4, 0.4, 2.8),
                     (5, -3.4, 1.0, 2.6), (5, 3.9, 0.4, 2.3), (7, 0.2, 0.3, 2.6)):
    ta, tb, R = TERR[i]
    ring('flag', ta + da, tb + db, r - 0.6, r, LEV[i] - 0.2, LEV[i] + 0.16)
hut(6, 0.3, 0.6)
hut(8, -2.2, 1.0)

# ------------------------------------------------------------------ the jungle round the edge, ferns at the slope's foot
spots = []
for k in range(40):
    t = 2 * math.pi * k / 40 + rng.uniform(-0.04, 0.04)
    for r in (23.6, 20.0):
        a, b = r * math.cos(t), r * math.sin(t)
        if b < -12.0 and abs(a) < 19.0 or r < 21 and b < 4.0:
            continue
        if all(math.hypot(a - ta, b - tb) > R + 2.6 for ta, tb, R in TERR):
            spots.append((a, b))
for k, (a, b) in enumerate(spots):
    x, y = site(a, b)
    z = PL.p(x, y, height_m(x, y)).z
    if k % 6 == 2:
        K.palm(x, y, rng.uniform(8.5, 11.0), height_m(x, y), name=f'cpPalm{k}')
    else:
        tree(f'cpTree{k}', *PL.xy(x, y), h=rng.uniform(7.0, 10.0) * S, r=rng.uniform(2.6, 3.4) * S, mat=('cpTree', 'cpTree2', 'cpTree3')[k % 3], z=z)
for k in range(16):
    t = math.radians(-160 + 140 * k / 15)
    a, b = 25.0 * math.cos(t), 25.0 * math.sin(t) + rng.uniform(-0.8, 0.8)
    if abs(a) < 2.2 or any(math.hypot(a - fa - (ha - fa) * q / 4, b - fb - (hb - fb) * q / 4) < 2.4 for fa, fb, ha, hb in FEET for q in range(5)):
        continue
    x, y = site(a, b)
    tree(f'cpFern{k}', *PL.xy(x, y), h=rng.uniform(1.3, 1.9) * S, r=rng.uniform(0.9, 1.3) * S, mat='cpFern', z=PL.p(x, y, height_m(x, y) - 0.2).z)
boulders = []
for a, b, r in ((-17.5, -11.0, 1.1), (17.8, -9.0, 0.9), (-6.5, -22.5, 0.8), (6.5, -21.5, 1.0), (-19.0, 4.0, 1.2), (19.5, 5.0, 0.9), (-4.6, 10.0, 0.8)):
    x, y = site(a, b)
    boulders.append((PL.p(x, y, ground_z(a, b) + 0.15 * r), r * S, 0.65))
blob_cloud('cpBoulders', M['cpStone'], boulders, subdivisions=3)

# ------------------------------------------------------------------ visitors
people = [(0.7, -25.0), (-0.2, -17.0), (-2.5, -9.0), (2.6, -11.5), (1.1, -0.5), (-6.5, -16.0), (8.6, -12.0), (-13.5, -2.0), (4.5, 6.5),
          (-9.5, 9.0), (1.0, 13.0)]
K.people([(*site(a, b), ground_z(a, b)) for a, b in people], PL.people_scale(), seed=1094367)
K.build({'stone': M['cpStone'], 'flag': M['cpFlag'], 'shade': M['cpShade'], 'pole': M['cpPole'], 'palm': M['cpPalm']})
render('ciudad-perdida')

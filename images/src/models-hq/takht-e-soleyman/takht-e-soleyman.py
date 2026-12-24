# Takht-e Soleyman in the high-quality look (hq.py, parts.py), laid out in metres: the Sasanian royal
# sanctuary on its travertine mound in the hills of West Azerbaijan. The oval ring of stone walls in
# big weathered blocks, their tops broken to uneven heights, with round towers all the way round and
# the gateway on the south between two of them. Inside, the turquoise lake in its crater, its banks
# of pale travertine; north of it the brick ruins of the fire temple of Adur Gushnasp: the four
# piers of the domed hall and the arches between them, broken where the dome fell, inside the low
# walls of the corridor round it, and rooms beside; on the lake's west the Ilkhanid iwan, its tall
# pointed arch in a frame of turquoise tiles, with the palace walls each side. Low foundations of
# other halls, paths, visitors; the grassy plateau round the mound.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P takht-e-soleyman.py -- takht-e-soleyman-1024.png 1024 takht-e-soleyman.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.034)
S = PL.S

CA, SA = math.cos(math.radians(32)), math.sin(math.radians(32))   # the camera's turn: u to the right, w away
A, B = 39.0, 29.0                                                   # the ring wall's half axes (its middle line)
WT = 3.0                                                            # its thickness
ZI = 2.5                                                            # the mound's top inside the walls
LU, LW, LA, LB = -2.0, 0.0, 16.0, 10.5                              # the lake: its middle and half axes
ZL = ZI - 0.9                                                       # its water
TU, TW = -1.0, 19.5                                                 # the fire temple's middle
NT = 22                                                             # the towers

M['tsStone'] = cavity(rubble('tsStone', '#c9b893', '#e8e2d6', 10.0, 4.8, S, vary='#b4a27f', joint=0.05), 0.04, 0.45)          # stones about 2 x 1 m (the Voronoi's own scale is 5)
M['tsBrick'] = cavity(material('tsBrick', '#c8a273', 0.9, vary='#bd976a', vary_scale=9, bump=0.35, bump_scale=260), 0.04, 0.42)
M['tsBrickI'] = cavity(material('tsBrickI', '#bf9468', 0.9, vary='#b4895f', vary_scale=9, bump=0.35, bump_scale=260), 0.04, 0.42)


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


weather(M['tsStone'], '#e2d7bb', True)
weather(M['tsBrick'], '#e4cca6', True)
weather(M['tsBrickI'], '#ddc19c', True)
M['tsTile'] = cavity(material('tsTile', '#2c9aa8', 0.45, vary='#278d9b', vary_scale=14, bump=0.15, bump_scale=500), 0.02, 0.55)
M['tsShade'] = material('tsShade', '#3a2f28', 0.9)
M['tsCobalt'] = cavity(material('tsCobalt', '#2a4a94', 0.4, vary='#223f82', vary_scale=14, bump=0.15, bump_scale=500), 0.02, 0.55)
M['tsGlaze'] = material('tsGlaze', '#ece6d4', 0.45)
M['tsDado'] = cavity(material('tsDado', '#ddd4c0', 0.75, vary='#d2c8b2', vary_scale=10, bump=0.3, bump_scale=300), 0.03, 0.5)
weather(M['tsDado'], '#ece6d8', True)
M['tsRubble'] = material('tsRubble', '#c2b18c', 0.92, vary='#b5a47f', vary_scale=6, bump=0.6, bump_scale=200)
weather(M['tsRubble'], '#ddd1b4', True)
M['tsLake'] = material('tsLake', '#178797', 0.06, vary='#1f97a6', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['tsSteppe'] = material('tsSteppe', '#b0ae70', 0.95, vary='#a5a366', vary_scale=24, bump=0.4, bump_scale=500)
M['tsPlain'] = material('tsPlain', '#9faa65', 0.95, vary='#94a05c', vary_scale=30, bump=0.35, bump_scale=500)
M['tsTrav'] = material('tsTrav', '#e3d9bd', 0.9, vary='#d9cfb2', vary_scale=14, bump=0.5, bump_scale=300)
M['tsPath'] = material('tsPath', '#d8ccae', 0.95, vary='#cfc2a3', vary_scale=40, bump=0.3, bump_scale=400)
M['tsEarth'] = material('tsEarth', '#a58d68', 0.95)
M['tsBed'] = material('tsBed', '#7d8f7a', 0.95)


# ------------------------------------------------------------------ where things are
def plan(u, w):
    """The plan's (x, y) of a point given across the picture (u) and into it (w)."""
    return CA * u + SA * w, -SA * u + CA * w


def view(x, y):
    return CA * x - SA * y, SA * x + CA * y


def vec(nu, nw):
    return CA * nu + SA * nw, -SA * nu + CA * nw


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ring(phi, off):
    """The point `off` metres out from the ring wall's middle line at the angle phi."""
    c, s = math.cos(phi), math.sin(phi)
    nu, nw = B * c, A * s
    n = math.hypot(nu, nw)
    return A * c + off * nu / n, B * s + off * nw / n


def out_of_ring(u, w):
    """Roughly how far a point lies outside the ring wall's middle line (negative inside)."""
    r = math.hypot(u, w)
    if r < 1e-6:
        return -B
    return r - 1.0 / math.hypot(u / r / A, w / r / B)


def lake_q(u, w):
    """The lake's size measure: 1 at its water's edge, its shore wavering."""
    du, dw = (u - LU) / LA, (w - LW) / LB
    t = math.atan2(dw, du)
    return math.hypot(du, dw) / (1 + 0.05 * math.sin(3 * t + 1.0) + 0.03 * math.sin(5 * t + 2.0))


def height_m(x, y):
    u, w = view(x, y)
    o = out_of_ring(u, w)
    if o > WT / 2:
        z = ZI * (1 - smooth((o - WT / 2) / 9.0)) + 0.3 * math.sin(u / 7.0) * math.sin(w / 9.0) * smooth((o - 9.0) / 4.0)
        return z * smooth((PL.reach - 0.3 - PL.r(x, y)) / 2.5)
    q = lake_q(u, w)
    return ZI - 1.8 * (1 - smooth((q - 0.9) / 0.22))


PATHS = [((0.0, -26.5), (-1.0, -13.5)), ((-1.0, -13.5), (-15.0, -9.0)), ((-15.0, -9.0), (-19.5, 4.5)), ((-1.0, -13.5), (14.0, -9.5)),
         ((14.0, -9.5), (15.5, 7.0)), ((15.5, 7.0), (-1.0, 10.8)), ((0.0, -31.5), (2.5, -46.0))]


def on_path(u, w):
    for (au, aw), (bu, bw) in PATHS:
        t = max(0.0, min(1.0, ((u - au) * (bu - au) + (w - aw) * (bw - aw)) / ((bu - au) ** 2 + (bw - aw) ** 2)))
        if math.hypot(u - au - t * (bu - au), w - aw - t * (bw - aw)) < 1.2:
            return True
    return False


def pick(z, nz, x, y):
    u, w = view(x / S, y / S)
    o = out_of_ring(u, w)
    if o < WT / 2:
        q = lake_q(u, w)
        if q < 0.98:
            return 5
        if q < 1.3 + 0.12 * math.sin(u / 2.3) * math.sin(w / 1.9):
            return 2
    if on_path(u, w):
        return 3
    return 0 if o < 10.5 else 1


land = ground_tile(lambda x, y: height_m(x / S, y / S) * S,
                   [M['tsSteppe'], M['tsPlain'], M['tsTrav'], M['tsPath'], M['tsEarth'], M['tsBed']],
                   pick, rings=320, segs=960, side=4)
K = Kit(PL)
rng = random.Random(115253)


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


def rbox(role, u0, w0, u1, w1, z0, z1):
    """A box square to the picture."""
    K.solid(role, [plan(u0, w0), plan(u1, w0), plan(u1, w1), plan(u0, w1)], z0, z1)


# ------------------------------------------------------------------ the ring wall and its towers
steps = 2400
arc = [0.0]
for k in range(steps):
    a0, a1 = 2 * math.pi * k / steps - math.pi / 2, 2 * math.pi * (k + 1) / steps - math.pi / 2
    arc.append(arc[-1] + math.dist(ring(a0, 0.0), ring(a1, 0.0)))
P = arc[-1]


def phi_at(s):
    """The angle at s metres round the wall from the gateway's middle (going anticlockwise)."""
    s %= P
    lo, hi = 0, steps
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if arc[mid] <= s:
            lo = mid
        else:
            hi = mid
    return -math.pi / 2 + 2 * math.pi * (lo + (s - arc[lo]) / (arc[lo + 1] - arc[lo])) / steps


def wall_h(phi):
    return 6.3 + 1.4 * math.sin(phi) + 0.5 * math.sin(4 * phi + 1.0) + 0.35 * math.sin(11 * phi + 2.0)


def fallen(s):
    """How far the wall's top has fallen at s metres round: a ragged line, some stretches slumped lower."""
    return 0.55 * math.sin(s / 3.3 + 1.0) * math.sin(s / 1.7) + 0.25 * math.sin(s / 0.9 + 0.4) - 2.3 * smooth((math.sin(s / 7.3 + 2.0) - 0.85) / 0.1)


secs = []
s = 3.2
while s < P - 3.2:
    phi = phi_at(s)
    top = ZI + wall_h(phi) + fallen(s)
    if 0.95 < phi % (2 * math.pi) < 1.2:                              # a breach in the north-east
        top = ZI + 1.4 + 0.3 * math.sin(s * 2.1)
    secs.append([(*plan(*ring(phi, -WT / 2)), -1.0), (*plan(*ring(phi, -WT / 2)), top), (*plan(*ring(phi, WT / 2)), top), (*plan(*ring(phi, WT / 2)), -1.0)])
    if fallen(s) < -1.4 and rng.random() < 0.35:                    # the fallen stones at its foot
        for side in (-1, 1):
            off = side * (WT / 2 + rng.uniform(0.6, 2.2))
            x, y = plan(*ring(phi, off))
            K.blob('rubble', x, y, height_m(x, y) + 0.1, rng.uniform(0.7, 1.3), 0.55)
    s += 0.5
loft('stone', secs)
for k in range(NT):
    sk = 4.6 + (P - 9.2) * k / (NT - 1)
    phi = phi_at(sk)
    x, y = plan(*ring(phi, WT / 2))
    h = ZI + wall_h(phi) + 0.5 * fallen(sk) + rng.uniform(0.4, 1.8)
    if k % 6 == 3 or 0.9 < phi % (2 * math.pi) < 1.25:
        h = ZI + wall_h(phi) - 2.6
    lathe(f'tsTower{k}', M['tsStone'], [(2.5 * S, 0.0), (2.3 * S, (h - 0.9) * S), (2.05 * S, h * S)], PL.p(x, y, 0.0), segs=28)
# the south gateway between the first and last towers
rbox('stone', -3.6, -B - 2.0, 3.6, -B + 2.0, -1.0, ZI + 8.6)
for nw_, ww in ((-1, -B - 2.0), (1, -B + 2.0)):
    gx, gy = plan(0.0, ww)
    nx, ny = vec(0.0, nw_)
    K.opening('stone', gx, gy, ZI + 7.4, 7.6, 0.6, nx, ny, 'rect', 0.3)
    K.opening('shade', gx, gy, ZI - 0.2, 3.4, 5.6, nx, ny, 'round', 0.3)

# ------------------------------------------------------------------ the lake
outline = []
for k in range(96):
    t = 2 * math.pi * k / 96
    c, s_ = math.cos(t), math.sin(t)
    r = 1.06 * (1 + 0.05 * math.sin(3 * t + 1.0) + 0.03 * math.sin(5 * t + 2.0)) / math.hypot(c / LA, s_ / LB)
    outline.append(plan(LU + r * c, LW + r * s_))
K.solid('lake', outline, ZI - 2.2, ZL)

# ------------------------------------------------------------------ helpers for the ruins
def parc(a, zs, H, off=0.0, n=10):
    """A pointed arch of half span a rising H from its springing at zs, both arcs' centres on the
    springing line, offset `off` out from it: its points from the left foot over the point to the right."""
    R = (a * a + H * H) / (2 * a)
    c = R - a
    ro = R + off
    te = math.acos(-c / ro)
    left = [(c + ro * math.cos(math.pi - (math.pi - te) * j / n), zs + ro * math.sin(math.pi - (math.pi - te) * j / n)) for j in range(n + 1)]
    return left + [(-u, z) for u, z in reversed(left[:-1])]


def above(pts, zc):
    """The part of an arch's points above the height zc, cut there."""
    out = []
    for (u0, z0), (u1, z1) in zip(pts, pts[1:]):
        if (z0 - zc) * (z1 - zc) < 0:
            out.append((u0 + (zc - z0) / (z1 - z0) * (u1 - u0), zc))
        if z1 > zc:
            out.append((u1, z1))
    return out


def upto(pts, zc):
    """An arch's points from its first foot up to the height zc, cut there."""
    out = [pts[0]]
    for (u0, z0), (u1, z1) in zip(pts, pts[1:]):
        if z1 >= zc:
            out.append((u0 + (zc - z0) / (z1 - z0) * (u1 - u0), zc))
            return out
        out.append((u1, z1))
    return out


def jag(h0, h1, amp):
    """A broken wall top running from h0 to h1 along the wall, ragged by up to amp."""
    k = rng.uniform(0.0, 9.0)
    return lambda t: h0 + (h1 - h0) * t + amp * (0.6 * math.sin(13 * t + k) + 0.4 * math.sin(31 * t + 2 * k))


def ruin_wall(role, u0, w0, u1, w1, z0, top, arch=None):
    """A wall from (u0, w0) to (u1, w1), square to the picture, its broken top at top(t) along it (t 0 to
    1); arch: the half span and springing of a round arch through its middle."""
    along_u = u1 - u0 >= w1 - w0
    span, th = (u1 - u0, w1 - w0) if along_u else (w1 - w0, u1 - u0)
    prof = [(-span / 2, z0)]
    if arch:
        half, spring = arch
        prof += [(-half, z0)] + [(-half * math.cos(math.pi * j / 16), spring + half * math.sin(math.pi * j / 16)) for j in range(17)] + [(half, z0)]
    prof.append((span / 2, z0))
    n = max(2, round(span / 0.7))
    prof += [(-span / 2 + span * j / n, top(j / n)) for j in range(n, -1, -1)]
    K.relief(role, *plan((u0 + u1) / 2, (w0 + w1) / 2), *(vec(0, -1) if along_u else vec(1, 0)), -th / 2, th / 2, prof)


def voussoirs(u, w, nu, nw, half, spring, th, n=13):
    """A round arch's voussoirs, each its own wedge a little proud of both faces, in two tones of brick."""
    x, y = plan(u, w)
    nx, ny = vec(nu, nw)
    for j in range(n):
        a0, a1 = math.pi * j / n + 0.02, math.pi * (j + 1) / n - 0.02
        pts = [(-r * math.cos(a), spring + r * math.sin(a)) for r, a in ((half - 0.06, a0), (half + 0.7, a0), (half + 0.7, a1), (half - 0.06, a1))]
        K.relief('brick' if j % 2 else 'brickI', x, y, nx, ny, -th / 2 - 0.1, th / 2 + 0.1, pts)


def column(u, w, h):
    """A column's square plinth and round base, and the stump of its shaft h metres tall (none if 0)."""
    x, y = plan(u, w)
    K.turned_box('stone', x, y, 1.3, 1.3, ZI - 0.3, ZI + 0.35, math.radians(-32))
    lathe(f'tsBase{u:.0f}_{w:.0f}', M['tsDado'], [(0.6 * S, 0.0), (0.6 * S, 0.16 * S), (0.5 * S, 0.28 * S), (0.44 * S, 0.34 * S)], PL.p(x, y, ZI + 0.34), segs=20)
    if h:
        cylinder(f'tsCol{u:.0f}_{w:.0f}', M['tsDado'], 0.42 * S, h * S, PL.p(x, y, ZI + 0.6), segs=20)


def drum(u, w, ang, r=0.42, length=1.1):
    """A fallen column drum lying on the ground."""
    bm = K.bm('dado')
    du, dw = math.cos(ang), math.sin(ang)
    ends = []
    for e in (-0.5, 0.5):
        ring = []
        for j in range(14):
            a = 2 * math.pi * j / 14
            pu, pw = u + e * length * du - math.cos(a) * r * dw, w + e * length * dw + math.cos(a) * r * du
            ring.append(bm.verts.new(PL.p(*plan(pu, pw), ZI + r - 0.06 + math.sin(a) * r)))
        ends.append(ring)
    bm.faces.new(ends[0])
    bm.faces.new(list(reversed(ends[1])))
    for k in range(14):
        j = (k + 1) % 14
        bm.faces.new((ends[0][k], ends[0][j], ends[1][j], ends[1][k]))


# ------------------------------------------------------------------ the fire temple of Adur Gushnasp
CH, CI = 4.6, 2.3                                                     # the domed hall's half width outside and inside
SP = ZI + 4.4                                                         # its arches' springing
ruin_wall('brick', TU - CH, TW - CH, TU + CH, TW - CI, ZI - 0.5, lambda t: ZI + 8.3 - 0.6 * t - 2.6 * smooth((t - 0.8) / 0.18) + 0.2 * math.sin(23 * t), (CI, SP))
ruin_wall('brick', TU - CH, TW + CI, TU + CH, TW + CH, ZI - 0.5, lambda t: ZI + 8.75 + 0.12 * math.sin(17 * t), (CI, SP))
ruin_wall('brick', TU - CH + 0.05, TW - CI - 0.1, TU - CI, TW + CI + 0.1, ZI - 0.5, lambda t: ZI + 7.4 + 1.35 * smooth(t / 0.5) + 0.15 * math.sin(19 * t), (CI - 0.25, SP))
ruin_wall('brick', TU + CI, TW - CI - 0.1, TU + CH - 0.05, TW + CI + 0.1, ZI - 0.5, lambda t: ZI + 5.9 + 2.85 * smooth((t - 0.1) / 0.5) + 0.12 * math.sin(21 * t), (CI - 0.25, SP))
for w, nw in ((TW - (CH + CI) / 2, -1), (TW + (CH + CI) / 2, -1)):
    voussoirs(TU, w, 0, nw, CI, SP, CH - CI)
for u in (TU - (CH + CI) / 2, TU + (CH + CI) / 2):
    voussoirs(u, TW, 1, 0, CI - 0.25, SP, CH - CI)
for u0, u1 in ((TU - CH - 0.1, TU - CI - 0.2), (TU + CI + 0.2, TU + CH + 0.1)):     # the imposts on the front piers
    rbox('stone', u0, TW - CH - 0.15, u1, TW - CH + 0.3, SP - 0.4, SP)
# the stump of its dome: the back of the shell still standing, its broken edge ragged
DZ = ZI + 8.4
secs = []
for j in range(29):
    t = 0.12 + (math.pi - 0.24) * j / 28
    top = min(2.5, 0.7 + 1.6 * math.sin(t) + 0.35 * math.sin(5 * t + 1.0) + rng.uniform(-0.15, 0.15))
    sec = []
    for k in list(range(4)) + list(range(3, -1, -1)):
        h = 0.8 + top * k / 3
        r = math.sqrt((3.4 if len(sec) < 4 else 4.4) ** 2 - h * h)
        sec.append((*plan(TU + r * math.cos(t), TW + r * math.sin(t)), DZ - 0.8 + h))
    secs.append(sec)
loft('brick', secs)
# the corridor round it, its walls broken down, doorways on the lake's side
AU, AW = 7.6, 6.9
for u0, w0, u1, w1, h in ((TU - AU, TW - AW, TU - 4.0, TW - AW + 1.2, 3.6), (TU - 2.2, TW - AW, TU + 2.0, TW - AW + 1.2, 2.6),
                          (TU + 3.8, TW - AW, TU + AU, TW - AW + 1.2, 4.2), (TU - AU, TW - AW + 1.2, TU - AU + 1.2, TW + 1.5, 3.1),
                          (TU - AU, TW + 3.4, TU - AU + 1.2, TW + AW - 1.2, 4.0), (TU + AU - 1.2, TW - AW + 1.2, TU + AU, TW + AW - 1.2, 2.8),
                          (TU - AU, TW + AW - 1.2, TU + AU, TW + AW, 3.4)):
    ruin_wall('brick', u0, w0, u1, w1, ZI - 0.5, jag(ZI + h, ZI + h - 0.7, 0.4))
# rooms beside it, low walls, a doorway
ruin_wall('brick', 8.0, 14.0, 15.5, 15.0, ZI - 0.5, jag(ZI + 2.8, ZI + 2.2, 0.3), (0.9, ZI + 1.1))
for u0, w0, u1, w1, h in ((8.0, 15.0, 9.0, 22.0, 2.2), (14.5, 15.0, 15.5, 20.5, 1.3), (9.0, 18.0, 14.5, 18.9, 1.0)):
    ruin_wall('brick', u0, w0, u1, w1, ZI - 0.5, jag(ZI + h, ZI + h - 0.5, 0.3))

# ------------------------------------------------------------------ the Ilkhanid iwan and the palace wings each side
IU, IW = -19.0, 9.0                                                   # the pishtaq's front middle
PH, IA, IR = 6.0, 3.6, 4.4                                            # its half width; its arch's half span and rise
fx, fy = plan(IU, IW)
nx, ny = vec(0, -1)


def pish(role, d0, d1, pts):
    """A shape on the pishtaq's face, (u from its middle, z above the mound), standing from d0 to d1."""
    K.relief(role, fx, fy, nx, ny, d0, d1, [(u, ZI + z) for u, z in pts])


# the pishtaq, its top broken away on the right
pish('brickI', -1.8, 0.0, [(-PH, -0.5), (-IA, -0.5)] + parc(IA, 6.4, IR) + [(IA, -0.5), (PH, -0.5), (6.0, 11.2), (5.2, 11.8), (4.4, 11.5), (4.0, 12.4),
                                                                          (3.3, 13.0), (2.4, 13.5), (1.6, 14.6), (0.8, 14.4), (0.0, 15.0), (-PH, 15.0)])
# the vaulted hall behind it: the front of the vault standing, then only its haunches, then the low walls at the back
A2, H2 = IA - 0.25, IR - 0.2
vault = parc(A2, 6.4, H2)
hx, hy = plan(IU, IW + 1.8)
K.relief('brickI', hx, hy, nx, ny, -5.6, 0.3, [(u, ZI + z) for u, z in [(-5.7, -0.5), (-A2, -0.5)] + vault + [(A2, -0.5), (5.7, -0.5), (5.7, 9.4), (3.4, 11.4),
                                                                                                      (1.6, 12.0), (0.0, 12.2), (-1.6, 12.0), (-3.4, 11.4), (-5.7, 9.4)]])
haunch = parc(A2 + 0.05, 6.4, H2 + 0.05)
left = upto(haunch, 9.0)
right = upto([(-u, z) for u, z in haunch], 8.0)
hx, hy = plan(IU, IW + 7.4)
K.relief('brickI', hx, hy, nx, ny, -1.8, 0.05, [(u, ZI + z) for u, z in [(-5.65, -0.5), (-A2 - 0.05, -0.5)] + left + [(left[-1][0] - 0.45, 9.7), (-4.0, 9.9), (-5.65, 9.0)]])
K.relief('brickI', hx, hy, nx, ny, -1.8, 0.05, [(u, ZI + z) for u, z in [(5.65, -0.5), (A2 + 0.05, -0.5)] + right + [(right[-1][0] + 0.45, 8.6), (4.4, 8.9), (5.65, 8.4)]])
ruin_wall('brickI', IU - 5.6, IW + 9.1, IU - A2 - 0.1, IW + 10.3, ZI - 0.5, jag(ZI + 8.6, ZI + 7.0, 0.4))
ruin_wall('brickI', IU + A2 + 0.1, IW + 9.1, IU + 5.6, IW + 10.3, ZI - 0.5, jag(ZI + 7.6, ZI + 6.2, 0.4))
ruin_wall('brickI', IU - 5.65, IW + 10.2, IU + 5.65, IW + 11.4, ZI - 0.5, jag(ZI + 7.2, ZI + 6.1, 0.4))
rbox('dado', IU - A2 + 0.02, IW - 0.3, IU + A2 - 0.02, IW + 10.15, ZI - 0.3, ZI + 0.1)            # its paved floor
bx, by = plan(IU, IW + 10.2)
K.opening('shade', bx, by, ZI - 0.2, 2.0, 3.6, nx, ny, 'pointed', 0.3)
for u0, u1 in ((-A2 + 0.05, -1.15), (1.15, A2 - 0.05)):
    K.relief('dado', bx, by, nx, ny, -0.05, 0.12, [(u0, ZI - 0.3), (u1, ZI - 0.3), (u1, ZI + 1.6), (u0, ZI + 1.6)])
K.relief('tile', bx, by, nx, ny, -0.05, 0.1, [(-A2 + 0.05, ZI + 4.3), (A2 - 0.05, ZI + 4.3), (A2 - 0.05, ZI + 4.8), (-A2 + 0.05, ZI + 4.8)])
# the muqarnas at the head of the vault: tiers of cells stepping in
for k, zc in enumerate((8.3, 8.7, 9.0)):
    outer = above(parc(A2, 6.4, H2, 0.12, 16), zc)
    inner = above(parc(A2, 6.4, H2, -0.4 * (k + 1), 16), zc)
    tx, ty = plan(IU, IW + 1.6 + 0.55 * k)
    K.relief('brickI', tx, ty, nx, ny, -0.6, 0.0, [(u, ZI + z) for u, z in outer + inner[::-1]])
    mid = above(parc(A2, 6.4, H2, -0.4 * k - 0.2, 24), zc + 0.25)
    for i in range(5 - k):
        u, z = mid[round(i * (len(mid) - 1) / (4 - k))]
        K.opening('shade', *plan(IU + u, IW + 1.6 + 0.55 * k), ZI + z - 0.2, 0.3, 0.4, nx, ny, 'pointed', 0.06)
# the tilework: a dado of pale stone, the arch's cobalt archivolt, the turquoise spandrels with their rosettes,
# the cobalt frame round them, and the inscription band above, the tiles gone where the brick is broken
pish('dado', -0.05, 0.14, [(-PH - 0.1, -0.3), (-IA - 0.05, -0.3), (-IA - 0.05, 1.95), (-PH - 0.1, 1.95)])
pish('dado', -0.05, 0.14, [(IA + 0.05, -0.3), (PH + 0.1, -0.3), (PH + 0.1, 1.95), (IA + 0.05, 1.95)])
pish('cobalt', -0.05, 0.12, [(-IA - 0.6, 1.95)] + parc(IA, 6.4, IR, 0.6) + [(IA + 0.6, 1.95), (IA + 0.05, 1.95)] + parc(IA, 6.4, IR, 0.05)[::-1] + [(-IA - 0.05, 1.95)])
pish('tile', -0.05, 0.1, [(-4.15, 3.1), (-4.5, 3.6), (-5.0, 4.4), (-5.0, 11.95), (2.0, 11.95), (2.6, 11.2), (3.3, 11.5), (4.0, 10.4), (5.0, 10.0), (5.0, 1.95),
                          (4.15, 1.95)] + parc(IA, 6.4, IR, 0.55)[::-1])
pish('cobalt', -0.05, 0.14, [(-5.65, 1.95), (-4.95, 1.95), (-4.95, 11.9), (-5.65, 11.9)])
pish('cobalt', -0.05, 0.14, [(4.95, 1.95), (5.65, 1.95), (5.65, 10.1), (5.3, 10.5), (4.95, 10.2)])
pish('cobalt', -0.05, 0.14, [(-5.65, 11.9), (2.2, 11.9), (2.0, 12.25), (2.3, 12.6), (-5.65, 12.6)])
pish('cobalt', -0.05, 0.14, [(-5.65, 12.75), (1.75, 12.75), (1.6, 13.4), (1.85, 13.95), (-5.65, 13.95)])


def lozenge(role, u, z, r, d0, d1):
    pish(role, d0, d1, [(u, z - r), (u + r, z), (u, z + r), (u - r, z)])


for k in range(10):
    lozenge('tile', -5.3, 2.5 + 0.95 * k, 0.2, 0.08, 0.2)
for k in range(8):
    lozenge('tile', 5.3, 2.5 + 0.95 * k, 0.2, 0.08, 0.2)
for k in range(7):
    lozenge('tile', -4.35 + 0.95 * k, 12.25, 0.2, 0.08, 0.2)
for k in range(5):
    for s_ in (-1, 1):
        lozenge('tile', s_ * (IA + 0.325), 2.5 + 0.95 * k, 0.17, 0.06, 0.18)
for u, z in parc(IA, 6.4, IR, 0.325, 12)[2:-2:3]:
    lozenge('tile', u, z, 0.17, 0.06, 0.18)
for u, z in ((-3.7, 10.3), (3.7, 9.4)):
    pish('cobalt', 0.04, 0.16, [(u + 0.5 * math.cos(math.pi * (j + 0.5) / 4), z + 0.5 * math.sin(math.pi * (j + 0.5) / 4)) for j in range(8)])
    lozenge('tile', u, z, 0.22, 0.12, 0.2)
u = -5.4
while u < 1.4:                                                        # the inscription's letters, pale on the cobalt
    hgt = rng.choice((0.35, 0.5, 0.6, 0.85, 0.85))
    pish('glaze', 0.1, 0.19, [(u, 12.92), (u + 0.16, 12.92), (u + 0.16, 12.92 + hgt), (u, 12.92 + hgt)])
    if rng.random() < 0.4:
        pish('glaze', 0.1, 0.19, [(u + 0.16, 12.92), (u + 0.4, 12.92), (u + 0.4, 13.04), (u + 0.16, 13.04)])
    u += 0.42


def wing(u0, u1, niches, top):
    """A palace wing beside the iwan: a row of deep pointed niches between piers, on a low sill, its top
    broken (top(t) along it), a strip of turquoise left on it."""
    w0 = IW + 1.6
    uc = (u0 + u1) / 2
    prof = [(u0 - uc, ZI + 0.5)]
    for c in niches:
        prof += [(c - uc - 0.85, ZI + 0.5)] + [(c - uc + u, ZI + z) for u, z in parc(0.85, 2.6, 1.0)] + [(c - uc + 0.85, ZI + 0.5)]
    prof.append((u1 - uc, ZI + 0.5))
    n = round((u1 - u0) / 0.7)
    prof += [(u0 - uc + (u1 - u0) * j / n, top(j / n)) for j in range(n, -1, -1)]
    K.relief('brickI', *plan(uc, w0 + 0.4), nx, ny, -0.45, 0.4, prof)
    ruin_wall('brickI', u0 + 0.05, w0 + 0.7, u1 - 0.05, w0 + 1.9, ZI - 0.5, lambda t: top(t) - 0.3)
    rbox('brickI', u0 + 0.05, w0 - 0.05, u1 - 0.05, w0 + 0.75, ZI - 0.5, ZI + 0.6)
    K.relief('tile', *plan(uc, w0), nx, ny, -0.05, 0.1, [(u0 - uc + 1.0, ZI + 3.7), (u1 - uc - 1.6, ZI + 3.7), (u1 - uc - 1.9, ZI + 3.92), (u0 - uc + 1.0, ZI + 3.92)])


wing(IU - 12.5, IU - 5.5, (IU - 11.2, IU - 9.2, IU - 7.2), jag(ZI + 5.4, ZI + 4.7, 0.4))
wing(IU + 5.5, IU + 10.5, (IU + 7.2, IU + 9.2), jag(ZI + 4.9, ZI + 4.3, 0.35))

# ------------------------------------------------------------------ foundations of other halls, their columns, fallen stones
for u0, w0, u1, w1, h in ((17.0, -5.0, 29.0, -4.0, 1.2), (17.0, -4.0, 18.0, 5.0, 1.5), (28.0, -4.0, 29.0, 2.0, 0.9), (17.0, 5.0, 24.0, 6.0, 1.1),
                          (21.5, -4.0, 22.5, 1.5, 0.7), (-29.0, -18.0, -19.0, -17.0, 1.0), (-29.0, -17.0, -28.0, -10.0, 1.4),
                          (-23.0, -17.0, -22.0, -12.0, 0.8), (-28.0, -11.0, -20.0, -10.0, 1.2)):
    ruin_wall('stone', u0, w0, u1, w1, ZI - 0.5, jag(ZI + h, ZI + h - 0.4, 0.3))
for u, w, h in ((19.8, -2.0, 2.6), (19.8, 3.0, 0.0), (25.5, -2.0, 1.4), (25.5, 3.0, 3.4), (-26.0, -14.5, 1.8), (-20.5, -14.5, 0.0),
                (-30.0, -2.0, 2.2), (-30.0, 1.6, 0.0), (-30.0, 5.2, 1.1), (-26.5, 5.2, 0.0)):
    column(u, w, h)
for u, w, a in ((23.6, 0.2, 0.4), (26.9, 4.3, 2.0), (-24.4, -13.0, 1.1), (-28.0, -0.3, 0.2), (-27.8, 2.9, 2.6), (12.0, 8.0, 0.9)):
    drum(u, w, a)


def open_ground(u, w):
    """Whether a fallen stone may lie here: inside the walls, off the lake, clear of the standing buildings,
    near the temple, the iwan or the halls."""
    if out_of_ring(u, w) > -3.0 or lake_q(u, w) < 1.2:
        return False
    for u0, w0, u1, w1 in ((TU - AU - 0.5, TW - AW - 0.5, TU + AU + 0.5, TW + AW + 0.5), (IU - 12.8, IW - 0.5, IU + 10.8, IW + 11.8), (7.5, 13.5, 16.0, 22.5)):
        if u0 < u < u1 and w0 < w < w1:
            return False
    return abs(u - TU) < 14 and abs(w - TW) < 11 or abs(u - IU) < 13 and abs(w - IW) < 9 or u > 15 or u < -18


blocks = 0
while blocks < 34:
    u, w = rng.uniform(-34.0, 32.0), rng.uniform(-22.0, 26.0)
    if not open_ground(u, w):
        continue
    x, y = plan(u, w)
    if blocks % 3:
        K.turned_box('rubble', x, y, rng.uniform(0.8, 1.7), rng.uniform(0.6, 1.0), ZI - 0.2, ZI + rng.uniform(0.4, 0.85), rng.uniform(0.0, math.pi))
    else:
        K.blob('rubble', x, y, ZI + 0.1, rng.uniform(0.5, 0.9), 0.6)
    blocks += 1

# ------------------------------------------------------------------ visitors
K.people([(*plan(-4.0, -12.8), ZI), (*plan(3.0, -12.3), ZI), (*plan(0.4, -20.0), ZI), (*plan(-2.5, 11.4), ZI), (*plan(-19.5, 5.0), ZI),
          (*plan(-16.8, 3.6), ZI), (*plan(1.2, -36.0), height_m(*plan(1.2, -36.0))), (*plan(20.0, -1.5), ZI), (*plan(-24.0, -14.0), ZI),
          (*plan(14.3, 0.0), ZI), (*plan(9.5, -11.6), ZI)], PL.people_scale(), seed=1259)
K.build({'stone': M['tsStone'], 'brick': M['tsBrick'], 'brickI': M['tsBrickI'], 'tile': M['tsTile'], 'cobalt': M['tsCobalt'], 'glaze': M['tsGlaze'],
         'dado': M['tsDado'], 'shade': M['tsShade'], 'lake': M['tsLake'], 'rubble': M['tsRubble']})
render('takht-e-soleyman')

# San Ignacio Miní in the high-quality look (hq.py, parts.py), laid out in metres: the ruins of the
# Jesuit mission among the Guaraní in Misiones, all in the warm ochre-brown sandstone. The church's
# front still standing, its top broken: the great round-arched portal in its carved frame of
# voussoirs and keystone, the paired pilasters with carved panels, their bases and capitals, the
# entablature with its dentils, rosettes in the spandrels, shell-headed niches each side, the two
# side doors in their own frames, the niche of the upper storey; behind it the nave's side walls
# broken down to stumps, their round-arched windows and the carved side portal, the stone bases and
# stumps of the nave's columns. Before it the square, its lawn crossed by paths of red earth, framed
# on three sides by the rows of the Guaraní houses: their rooms' low broken walls, doorways onto the
# square and the stone bases of their galleries. The walled cemetery and the courtyard of the
# Jesuits' college either side of the church, the trees and palms of the forest round it, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P san-ignacio-mini.py -- san-ignacio-mini-1024.png 1024 san-ignacio-mini.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05)
S = PL.S

CA, SA = math.cos(math.radians(32)), math.sin(math.radians(32))   # the camera's turn: u to the right, w away
CT, ST = math.cos(math.radians(14)), math.sin(math.radians(14))   # the site's own frame, turned from the picture's
U0, W0 = 0.0, 3.0                                                   # its origin in the picture's frame
ZG = 0.3                                                            # the ground
FB, FT, HW = 3.0, 1.8, 12.5                                         # the church front's face (b), its thickness, its half width
NB = FB + FT                                                        # the nave's start

M['siStone'] = cavity(ashlar('siStone', '#ad774f', '#f4eee6', '#a06d49', 2.2, 0.95, S, rough=0.9), 0.04, 0.45)
M['siCarve'] = cavity(material('siCarve', '#b98459', 0.85, vary='#ad7a52', vary_scale=10, bump=0.45, bump_scale=300), 0.03, 0.42)
M['siHouse'] = cavity(rubble('siHouse', '#a8714d', '#e6dbcf', 5.0, 2.6, S, vary='#986644', joint=0.06), 0.04, 0.5)          # stones about 1 x 0.5 m (the Voronoi's own scale is 5)
M['siNiche'] = material('siNiche', '#7a5139', 0.9)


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


weather(M['siStone'], '#c99a74', True)
streaks(M['siStone'], '#6f5643', 0.4)
weather(M['siCarve'], '#d0a37c', True)
streaks(M['siCarve'], '#6f5643', 0.3)
weather(M['siHouse'], '#c49470', True)
M['siLawn'] = material('siLawn', '#7d9f4c', 0.95, vary='#729346', vary_scale=26, bump=0.35, bump_scale=500)
M['siRough'] = material('siRough', '#6d9043', 0.95, vary='#628439', vary_scale=20, bump=0.45, bump_scale=500)
M['siPath'] = material('siPath', '#bf8a5e', 0.95, vary='#b47f55', vary_scale=40, bump=0.3, bump_scale=400)
M['siEarth'] = material('siEarth', '#8d5c3c', 0.95)
M['siTree'] = material('siTree', '#4d7a33', 0.9, vary='#44702d', vary_scale=8)
M['siTree2'] = material('siTree2', '#5f8a3b', 0.9, vary='#557e34', vary_scale=8)
M['siPalm'] = material('siPalm', '#5d8a3a', 0.85, vary='#527d33', vary_scale=10)


# ------------------------------------------------------------------ where things are
def plan(u, w):
    """The plan's (x, y) of a point given across the picture (u) and into it (w)."""
    return CA * u + SA * w, -SA * u + CA * w


def view(x, y):
    return CA * x - SA * y, SA * x + CA * y


def vec(nu, nw):
    return CA * nu + SA * nw, -SA * nu + CA * nw


def site(a, b):
    """The plan's (x, y) of a point in the site's own frame: a along the church's front, b into it."""
    return plan(U0 + CT * a - ST * b, W0 + ST * a + CT * b)


def to_site(u, w):
    du, dw = u - U0, w - W0
    return CT * du + ST * dw, -ST * du + CT * dw


def sdir(na, nb):
    return vec(CT * na - ST * nb, ST * na + CT * nb)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def height_m(x, y):
    u, w = view(x, y)
    a, b = to_site(u, w)
    rough = smooth((max(abs(a) - 22.5, -23.5 - b) + 1.0) / 3.0)
    z = ZG + 0.25 * math.sin(u / 5.3 + 1.0) * math.sin(w / 6.7 + 0.4) * rough
    return z * smooth((PL.reach - 0.3 - PL.r(x, y)) / 2.5)


PATHS = [((0.0, -28.0), (0.0, 2.6), 1.1), ((-14.0, -7.5), (14.0, -7.5), 0.8), ((-14.0, -7.5), (-14.0, 8.7), 0.8), ((14.0, -7.5), (13.3, 5.0), 0.8)]


def on_path(a, b):
    for (a0, b0), (a1, b1), half in PATHS:
        t = max(0.0, min(1.0, ((a - a0) * (a1 - a0) + (b - b0) * (b1 - b0)) / ((a1 - a0) ** 2 + (b1 - b0) ** 2)))
        if math.hypot(a - a0 - t * (a1 - a0), b - b0 - t * (b1 - b0)) < half:
            return True
    return False


def pick(z, nz, x, y):
    a, b = to_site(*view(x / S, y / S))
    if on_path(a, b):
        return 1
    if abs(a) < 22.5 and -23.5 < b < 3.0 or abs(a) < HW and b >= 3.0:
        return 0
    return 2


land = ground_tile(lambda x, y: height_m(x / S, y / S) * S, [M['siLawn'], M['siPath'], M['siRough'], M['siEarth']], pick, rings=320, segs=960, side=3)
K = Kit(PL)
rng = random.Random(868799)
SANG = math.atan2(sdir(1, 0)[1], sdir(1, 0)[0])                     # the site frame's turn in the plan


def jag(h0, h1, amp):
    """A broken wall top running from h0 to h1 along the wall, ragged by up to amp."""
    k = rng.uniform(0.0, 9.0)
    return lambda t: h0 + (h1 - h0) * t + amp * (0.6 * math.sin(13 * t + k) + 0.4 * math.sin(31 * t + 2 * k))


def arch(c, half, spring, n=12):
    """A round arch's points from its left foot over to its right, about c."""
    return [(c - half * math.cos(math.pi * j / n), spring + half * math.sin(math.pi * j / n)) for j in range(n + 1)]


def swall(role, a0, b0, a1, b1, z0, top, notches=()):
    """A wall from (a0, b0) to (a1, b1), square to the site's frame, its broken top at top(t) along it (t 0
    to 1), with round-arched openings rising from its foot: (s metres along it, half span, springing)."""
    along_a = a1 - a0 >= b1 - b0
    span, th = (a1 - a0, b1 - b0) if along_a else (b1 - b0, a1 - a0)
    prof = [(-span / 2, z0)]
    for s, half, spring in sorted(notches):
        prof += [(s - span / 2 - half, z0)] + arch(s - span / 2, half, spring) + [(s - span / 2 + half, z0)]
    prof.append((span / 2, z0))
    n = max(2, round(span / 0.6))
    prof += [(-span / 2 + span * j / n, top(j / n)) for j in range(n, -1, -1)]
    K.relief(role, *site((a0 + a1) / 2, (b0 + b1) / 2), *(sdir(0, -1) if along_a else sdir(1, 0)), -th / 2, th / 2, prof)


def column(a, b, h, size=1.2):
    """A column's square stone base and the stump of its shaft, h metres tall (none if 0)."""
    x, y = site(a, b)
    K.turned_box('carve', x, y, size, size, ZG - 0.3, ZG + 0.45, SANG)
    if h:
        cylinder(f'siCol{a:.0f}_{b:.0f}', M['siCarve'], 0.42 * size * S, h * S, PL.p(x, y, ZG + 0.4), segs=8)


# ------------------------------------------------------------------ the church's front
fx, fy = site(0.0, FB)
fnx, fny = sdir(0, -1)


def facade(role, pts, d0, d1):
    """A shape on the church's front, (a from its middle, z above the ground), standing from d0 to d1."""
    K.relief(role, fx, fy, fnx, fny, d0, d1, [(a, ZG + z) for a, z in pts])


TOP = [(12.5, 6.4), (11.6, 7.0), (10.4, 7.2), (9.2, 8.1), (8.0, 8.6), (6.8, 9.6), (5.8, 9.5), (5.4, 10.4), (4.2, 11.4), (2.6, 12.4), (1.3, 13.0),
       (0.1, 12.6), (-1.4, 13.1), (-2.4, 12.0), (-3.6, 11.8), (-4.8, 10.6), (-5.8, 9.8), (-7.0, 9.4), (-8.2, 8.4), (-9.6, 8.6), (-10.8, 7.4), (-HW, 7.0)]
facade('stone', [(-HW, -0.5), (-9.8, -0.5)] + arch(-8.8, 1.0, 3.0) + [(-7.8, -0.5), (-2.1, -0.5)] + arch(0.0, 2.1, 5.0) + [(2.1, -0.5), (7.8, -0.5)]
       + arch(8.8, 1.0, 3.0) + [(9.8, -0.5), (HW, -0.5)] + TOP, -FT, 0.0)
for a0, a1 in ((-12.6, -9.85), (-7.75, -2.15), (2.15, 7.75), (9.85, 12.6)):                 # the plinth
    facade('carve', [(a0, -0.3), (a1, -0.3), (a1, 0.7), (a0, 0.7)], -0.05, 0.25)
for c in (-4.65, -3.25, 3.25, 4.65):                                                         # the paired pilasters
    facade('carve', [(c - 0.5, 0.7), (c + 0.5, 0.7), (c + 0.5, 1.3), (c - 0.5, 1.3)], -0.05, 0.42)
    facade('carve', [(c - 0.4, 1.3), (c + 0.4, 1.3), (c + 0.4, 7.6), (c - 0.4, 7.6)], -0.05, 0.3)
    for z in (1.8, 3.8, 5.8):
        facade('carve', [(c - 0.22, z), (c + 0.22, z), (c + 0.22, z + 1.4), (c - 0.22, z + 1.4)], 0.2, 0.38)
    facade('carve', [(c - 0.55, 7.6), (c + 0.55, 7.6), (c + 0.55, 8.0), (c - 0.55, 8.0)], -0.05, 0.45)
    facade('carve', [(c - 0.65, 8.0), (c + 0.65, 8.0), (c + 0.65, 8.35), (c - 0.65, 8.35)], -0.05, 0.55)
for j in range(15):                                                                          # the portal's voussoirs, its keystone and jambs
    if j != 7:
        t0, t1 = math.pi * j / 15 + 0.012, math.pi * (j + 1) / 15 - 0.012
        facade('carve', [(-r * math.cos(t), 5.0 + r * math.sin(t)) for r, t in ((2.15, t0), (2.75, t0), (2.75, t1), (2.15, t1))], -0.05, 0.22)
facade('carve', [(-0.3, 7.12), (0.3, 7.12), (0.45, 8.2), (-0.45, 8.2)], -0.05, 0.36)
for s_ in (-1, 1):
    facade('carve', [(s_ * 2.15, 0.7), (s_ * 2.7, 0.7), (s_ * 2.7, 5.0), (s_ * 2.15, 5.0)], -0.05, 0.18)
    facade('carve', [(s_ * 2.2 + 0.42 * math.cos(math.pi * j / 4 + math.pi / 8), 7.55 + 0.42 * math.sin(math.pi * j / 4 + math.pi / 8)) for j in range(8)], -0.05, 0.2)
    facade('carve', [(s_ * 2.2 + 0.18 * math.cos(math.pi * j / 4), 7.55 + 0.18 * math.sin(math.pi * j / 4)) for j in range(8)], 0.1, 0.3)
facade('carve', [(-5.4, 8.35), (5.4, 8.35), (5.4, 8.9), (-5.4, 8.9)], -0.05, 0.4)              # the entablature, its dentils, the cornice
for k in range(21):
    facade('carve', [(-5.11 + 0.5 * k, 8.48), (-4.89 + 0.5 * k, 8.48), (-4.89 + 0.5 * k, 8.74), (-5.11 + 0.5 * k, 8.74)], 0.3, 0.48)
facade('carve', [(-5.65, 8.9), (5.65, 8.9), (5.65, 9.25), (-5.65, 9.25)], -0.05, 0.62)
for s_ in (-1, 1):                                                                           # the upper storey's niche
    facade('carve', [(s_ * 1.3 - 0.2, 9.25), (s_ * 1.3 + 0.2, 9.25), (s_ * 1.3 + 0.2, 11.7), (s_ * 1.3 - 0.2, 11.7)], -0.05, 0.25)
facade('carve', [(-1.6, 11.7), (1.6, 11.7), (1.6, 12.0), (-1.6, 12.0)], -0.05, 0.3)
K.opening('niche', fx, fy, ZG + 9.45, 1.8, 2.0, fnx, fny, 'round', 0.14)
for s_ in (-1, 1):                                                                           # the shell-headed niches, the side doors' frames
    c = s_ * 6.4
    facade('carve', [(c - 0.5, 2.85), (c + 0.5, 2.85), (c + 0.4, 3.2), (c - 0.4, 3.2)], -0.05, 0.32)
    K.opening('niche', *site(c, FB), ZG + 3.2, 1.1, 2.5, fnx, fny, 'round', 0.12)
    facade('carve', [(c + 0.78 * math.cos(math.pi * j / 10), 5.75 + 0.78 * math.sin(math.pi * j / 10)) for j in range(11)], -0.05, 0.2)
    c = s_ * 8.8
    for j0, j1 in ((c - 1.45, c - 1.05), (c + 1.05, c + 1.45)):
        facade('carve', [(j0, 0.7), (j1, 0.7), (j1, 3.0), (j0, 3.0)], -0.05, 0.15)
    facade('carve', [(c - 1.45, 3.0)] + arch(c, 1.45, 3.0)[1:-1] + [(c + 1.45, 3.0), (c + 1.05, 3.0)] + arch(c, 1.05, 3.0)[::-1][1:-1] + [(c - 1.05, 3.0)], -0.05, 0.15)
for a0, a1 in ((-11.2, -5.35), (5.35, 10.6)):                                                # a string course, broken off on the right
    facade('carve', [(a0, 6.6), (a1, 6.6), (a1, 6.85), (a0, 6.85)], -0.05, 0.22)

# ------------------------------------------------------------------ the nave: its side walls broken down, the side portal, the columns' bases
swall('stone', -HW, NB, -HW + 1.5, 20.0, ZG - 0.5,
      lambda t: ZG + 4.6 - 3.3 * smooth((NB + 15.2 * t - 15.2) / 0.8) + 1.6 * smooth((NB + 15.2 * t - 17.4) / 0.8) - 0.6 * smooth((NB + 15.2 * t - 19.0) / 1.0)
      + 0.15 * math.sin(40 * t), [(10.2 - NB, 1.3, ZG + 3.2)])
swall('stone', -HW, NB, -HW + 1.5, 15.2, ZG + 4.6, lambda t: ZG + 8.0 - 1.0 * t - 2.0 * smooth((t - 0.88) / 0.12) + 0.15 * math.sin(23 * t),
      [(7.4 - NB, 0.7, ZG + 5.6), (13.0 - NB, 0.7, ZG + 5.6)])
swall('stone', HW - 1.5, NB, HW, 20.0, ZG - 0.5,
      lambda t: ZG + 4.6 - 2.8 * smooth((NB + 15.2 * t - 12.5) / 0.8) + 1.2 * smooth((NB + 15.2 * t - 15.5) / 1.0) - 1.0 * smooth((NB + 15.2 * t - 18.2) / 0.8)
      + 0.15 * math.sin(37 * t))
swall('stone', HW - 1.5, NB, HW, 12.5, ZG + 4.6, lambda t: ZG + 7.6 - 0.8 * t - 2.2 * smooth((t - 0.8) / 0.2) + 0.15 * math.sin(19 * t), [(7.4 - NB, 0.7, ZG + 5.6)])
sx, sy = site(-HW, 10.2)
snx, sny = sdir(-1, 0)


def side_portal(pts, d0, d1):
    """A shape on the outer face of the nave's left wall, (b along it, z above the ground)."""
    K.relief('carve', sx, sy, snx, sny, d0, d1, [(10.2 - b, ZG + z) for b, z in pts])


for b0, b1 in ((NB - 0.1, 8.85), (11.55, 20.05)):
    side_portal([(b0, -0.3), (b1, -0.3), (b1, 0.7), (b0, 0.7)], -0.05, 0.25)
for b0 in (8.2, 11.7):
    side_portal([(b0, 0.7), (b0 + 0.5, 0.7), (b0 + 0.5, 4.6), (b0, 4.6)], -0.05, 0.25)
side_portal([(8.85, 3.2)] + arch(10.2, 1.35, 3.2)[1:-1] + [(11.55, 3.2), (12.0, 3.2)] + arch(10.2, 1.8, 3.2)[::-1][1:-1] + [(8.4, 3.2)], -0.05, 0.2)
side_portal([(8.2, 5.0), (12.2, 5.0), (12.2, 5.4), (8.2, 5.4)], -0.05, 0.35)
side_portal([(9.5, 5.4), (10.9, 5.4), (10.9, 6.4), (9.5, 6.4)], -0.05, 0.25)
for a, b, h in ((-5.0, 8.0, 2.4), (5.0, 8.0, 0.0), (-5.0, 11.0, 1.2), (5.0, 11.0, 3.0), (-5.0, 14.0, 0.0), (5.0, 14.0, 1.6), (-5.0, 17.0, 2.0), (5.0, 17.0, 0.0)):
    column(a, b, h)

# ------------------------------------------------------------------ the rows of the Guaraní houses round the square
def row_wall(side, a0, b0, a1, b1, top):
    """A wall of the house rows along the square's sides, given for the right-hand row; side -1 mirrors it."""
    swall('house', min(side * a0, side * a1), b0, max(side * a0, side * a1), b1, ZG - 0.4, top)


for s_, stumps in ((1, (1.6, 0.0, 0.0, 2.2, 0.0, 0.9, 0.0)), (-1, (0.0, 1.2, 0.0, 0.0, 1.9, 0.0, 0.6))):
    row_wall(s_, 20.7, -15.0, 21.5, 0.0, jag(ZG + 2.4, ZG + 1.8, 0.35))
    for b0, b1 in ((-15.0, -13.45), (-12.15, -8.95), (-7.65, -4.0), (-2.7, 0.0)):
        row_wall(s_, 16.0, b0, 16.8, b1, jag(ZG + 2.1, ZG + 1.6, 0.3))
    for b0 in (-15.0, -10.65, -6.0, -0.7):
        row_wall(s_, 16.8, b0, 20.7, b0 + 0.7, jag(ZG + 2.2, ZG + 1.4, 0.3))
    for k, h in enumerate(stumps):
        column(s_ * 14.8, -14.4 + 2.4 * k, h, 0.85)
for a0, a1 in ((-15.0, -2.5), (2.5, 15.0)):
    swall('house', a0, -21.5, a1, -20.8, ZG - 0.4, jag(ZG + 1.5, ZG + 1.1, 0.25))
for a0, a1 in ((-15.0, -10.65), (-9.35, -5.65), (-4.35, -2.5), (2.5, 4.35), (5.65, 9.35), (10.65, 15.0)):
    swall('house', a0, -17.2, a1, -16.5, ZG - 0.4, jag(ZG + 1.7, ZG + 1.3, 0.25))
for a0 in (-15.0, -12.9, -7.9, -3.2, 2.5, 7.2, 12.2, 14.3):
    swall('house', a0, -20.8, a0 + 0.7, -17.2, ZG - 0.4, jag(ZG + 1.6, ZG + 1.2, 0.2))
for a, h in ((-12.5, 1.4), (-10.0, 0.0), (-7.5, 0.0), (-5.0, 0.0), (5.0, 0.0), (7.5, 1.4), (10.0, 0.0), (12.5, 0.0)):
    column(a, -15.5, h, 0.85)

# ------------------------------------------------------------------ the cemetery and the college's courtyard either side of the church
for a0, b0, a1, b1 in ((-20.0, 5.0, -15.0, 5.6), (-20.0, 12.4, -15.0, 13.0), (-20.0, 5.6, -19.4, 12.4), (-15.6, 5.6, -15.0, 8.0), (-15.6, 9.4, -15.0, 12.4)):
    swall('house', a0, b0, a1, b1, ZG - 0.4, jag(ZG + 1.3, ZG + 1.1, 0.15))
for a0, b0, a1, b1, h in ((18.7, 3.5, 19.5, 12.0, 2.4), (14.0, 11.2, 18.7, 12.0, 2.2), (14.0, 8.6, 15.8, 9.3, 1.8), (17.0, 8.6, 18.7, 9.3, 2.0),
                          (17.6, 9.3, 18.2, 11.2, 1.6)):
    swall('house', a0, b0, a1, b1, ZG - 0.4, jag(ZG + h, ZG + h - 0.5, 0.3))
for a, b in ((14.6, 7.6), (16.4, 7.6), (18.0, 6.4), (18.0, 4.6)):
    column(a, b, 0.0, 0.85)

# ------------------------------------------------------------------ the forest's trees and palms, visitors
for k, (a, b, h, r, leaf) in enumerate(((-17.5, 7.5, 6.5, 2.7, 'siTree'), (-17.8, 11.0, 5.6, 2.3, 'siTree2'), (-24.5, -8.0, 7.0, 2.9, 'siTree'),
                                        (-24.5, 0.0, 6.2, 2.6, 'siTree2'), (24.5, -8.0, 6.6, 2.6, 'siTree2'), (24.5, -1.0, 7.0, 2.8, 'siTree'),
                                        (16.8, 6.0, 5.6, 2.3, 'siTree2'))):
    x, y = site(a, b)
    tree(f'siTree{k}', *PL.xy(x, y), h=h * S, r=r * S, mat=leaf, z=PL.p(x, y, height_m(x, y)).z)
for k, (a, b, h) in enumerate(((-13.8, 14.5, 9.0), (13.5, 13.5, 8.5), (-18.0, -19.5, 8.0), (18.0, -19.5, 9.5))):
    x, y = site(a, b)
    K.palm(x, y, h, height_m(x, y), name=f'siPalm{k}')
K.people([(*site(0.6, 1.0), ZG), (*site(-4.0, -6.0), ZG), (*site(6.0, -10.0), ZG), (*site(0.5, -19.0), ZG), (*site(-2.0, 11.0), ZG), (*site(14.0, -5.0), ZG),
          (*site(-14.6, -11.0), ZG), (*site(-14.0, 7.6), ZG), (*site(16.0, 5.5), ZG), (*site(-8.0, -13.5), ZG)], PL.people_scale(), seed=1696)
K.build({'stone': M['siStone'], 'carve': M['siCarve'], 'house': M['siHouse'], 'niche': M['siNiche'], 'palm': M['siPalm']})
render('san-ignacio-mini')

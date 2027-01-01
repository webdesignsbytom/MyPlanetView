# Xochicalco in the high-quality look (hq.py, parts.py), laid out in metres: the hilltop city in
# Morelos, its terraces stepping down the hill. On the main plaza the Pyramid of the Feathered Serpent:
# its sloping talud carved all round with the great plumed serpent, its body a raised band rising and
# falling in waves, its head and plumes at the corner, raised panels in the loops of its body; above
# it the upright tablero with its row of carved panels and glyphs, the flared cornice, the stair up
# its front between sloping balustrades, and on top the low walls of the temple with their panels.
# Beside it Structure A, a smaller stepped platform with its stair, and a low platform on the
# plaza's far side. Below the plaza's retaining wall and its stair, on the terrace beneath: the ball
# court, its I-shaped alley between two long banks with sloping benches and upright walls, a stone
# ring set in each wall, the end courts closed by low walls; and the foundations of a house of rooms
# round a patio. The terraces' stone walls, the lawns and paths, trees of the dry forest, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P xochicalco.py -- xochicalco-1024.png 1024 xochicalco.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05)
S = PL.S

CA, SA = math.cos(math.radians(32)), math.sin(math.radians(32))   # the camera's turn: u to the right, w away
CT, ST = math.cos(math.radians(28)), math.sin(math.radians(28))   # the site's own frame, turned from the picture's
U0, W0 = 2.0, 4.0                                                   # its origin in the picture's frame
ZP, ZB, ZL = 4.0, 1.8, 0.3                                          # the main plaza, the terrace below it, the slope below that
PA, PB, W, D = 3.0, 6.0, 21.0, 19.0                                 # the pyramid's middle (site frame), its width and depth
TH, TI = 2.6, 0.9                                                   # its talud's height and batter
LT = math.hypot(TH, TI)
BA, BB = -11.5, -16.5                                               # the ball court's middle

M['xcStone'] = cavity(rubble('xcStone', '#b2a792', '#e4ded2', 7.0, 3.4, S, vary='#a0957f', joint=0.05), 0.04, 0.45)   # fitted slabs about 1.4 x 0.7 m (the Voronoi's own scale is 5)
M['xcCarve'] = cavity(material('xcCarve', '#c4baa5', 0.85, vary='#b8ad97', vary_scale=10, bump=0.4, bump_scale=300), 0.03, 0.45)
M['xcWall'] = cavity(rubble('xcWall', '#a89e8a', '#ddd6c8', 5.0, 2.4, S, vary='#968c78', joint=0.06), 0.04, 0.5)          # rough stones about 1 x 0.5 m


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


weather(M['xcStone'], '#d6cdb8', True)
weather(M['xcCarve'], '#ddd5c2', True)
weather(M['xcWall'], '#cfc6b2', True)
M['xcLawn'] = material('xcLawn', '#8ba552', 0.95, vary='#80994b', vary_scale=26, bump=0.35, bump_scale=500)
M['xcTerrace'] = material('xcTerrace', '#9cab5d', 0.95, vary='#90a055', vary_scale=28, bump=0.35, bump_scale=500)
M['xcDry'] = material('xcDry', '#aaa66b', 0.95, vary='#9e9a60', vary_scale=24, bump=0.4, bump_scale=500)
M['xcPath'] = material('xcPath', '#d6c9a8', 0.95, vary='#ccbe9c', vary_scale=40, bump=0.3, bump_scale=400)
M['xcCourt'] = material('xcCourt', '#cfb68f', 0.95, vary='#c4aa82', vary_scale=30, bump=0.3, bump_scale=400)
M['xcEarth'] = material('xcEarth', '#9b8160', 0.95)
for _m in ('xcLawn', 'xcTerrace', 'xcDry'):     # each ground wraps down the base's side in its own colour (28 Dec 2026: the
    M[_m]['own_cut'] = True                     # pale dry slope at the front wore the terrace's green down its side)
M['xcTree'] = material('xcTree', '#5f8a3a', 0.9, vary='#557d33', vary_scale=8)
M['xcTreeDry'] = material('xcTreeDry', '#7f9447', 0.9, vary='#74883f', vary_scale=8)


# ------------------------------------------------------------------ where things are
def plan(u, w):
    """The plan's (x, y) of a point given across the picture (u) and into it (w)."""
    return CA * u + SA * w, -SA * u + CA * w


def view(x, y):
    return CA * x - SA * y, SA * x + CA * y


def vec(nu, nw):
    return CA * nu + SA * nw, -SA * nu + CA * nw


def site(a, b):
    """The plan's (x, y) of a point in the site's own frame: a along the pyramid's front, b into it."""
    return plan(U0 + CT * a - ST * b, W0 + ST * a + CT * b)


def to_site(u, w):
    du, dw = u - U0, w - W0
    return CT * du + ST * dw, -ST * du + CT * dw


def sdir(na, nb):
    return vec(CT * na - ST * nb, ST * na + CT * nb)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def level(a, b):
    """The terraces: the main plaza, the terrace below it, the slope below that, each edge falling over
    1.2 m under its retaining wall."""
    e0 = max(-22.0 - a, -10.0 - b)
    e1 = -23.0 - b
    return ZL + (ZB - ZL) * (1 - smooth((e1 + 0.6) / 1.2)) + (ZP - ZB) * (1 - smooth((e0 + 0.6) / 1.2))


def height_m(x, y):
    return level(*to_site(*view(x, y))) * smooth((PL.reach - 0.3 - PL.r(x, y)) / 2.5)


PATHS = [((2.2, -9.6), (3.0, -8.9)), ((3.0, -8.9), (-9.5, -5.0)), ((-9.5, -5.0), (-15.0, 6.8)), ((3.0, -8.9), (17.0, -6.0)),
         ((2.2, -13.0), (-1.6, -16.5)), ((2.2, -13.0), (6.6, -16.4))]


def on_path(a, b):
    for (a0, b0), (a1, b1) in PATHS:
        t = max(0.0, min(1.0, ((a - a0) * (a1 - a0) + (b - b0) * (b1 - b0)) / ((a1 - a0) ** 2 + (b1 - b0) ** 2)))
        if math.hypot(a - a0 - t * (a1 - a0), b - b0 - t * (b1 - b0)) < 1.1:
            return True
    return False


def pick(z, nz, x, y):
    a, b = to_site(*view(x / S, y / S))
    if abs(a - BA) < 8.5 and abs(b - BB) < 4.6:
        return 4
    if on_path(a, b):
        return 3
    if max(-22.0 - a, -10.0 - b) < -0.6:
        return 0
    return 1 if b > -23.6 else 2


land = ground_tile(lambda x, y: height_m(x / S, y / S) * S,
                   [M['xcLawn'], M['xcTerrace'], M['xcDry'], M['xcPath'], M['xcCourt'], M['xcEarth']],
                   pick, rings=320, segs=960, side=5)
K = Kit(PL)
rng = random.Random(797120)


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


def lbox(role, a0, b0, a1, b1, z0, z1):
    """A box square to the site's frame."""
    a0, a1 = sorted((a0, a1))
    b0, b1 = sorted((b0, b1))
    K.solid(role, [site(a0, b0), site(a1, b0), site(a1, b1), site(a0, b1)], z0, z1)


def jag(h0, h1, amp):
    """A worn wall top running from h0 to h1 along the wall, uneven by up to amp."""
    k = rng.uniform(0.0, 9.0)
    return lambda t: h0 + (h1 - h0) * t + amp * (0.6 * math.sin(11 * t + k) + 0.4 * math.sin(27 * t + 2 * k))


def lwall(role, a0, b0, a1, b1, z0, top):
    """A wall from (a0, b0) to (a1, b1), square to the site's frame, its top at top(t) along it."""
    along_a = a1 - a0 >= b1 - b0
    span, th = (a1 - a0, b1 - b0) if along_a else (b1 - b0, a1 - a0)
    n = max(2, round(span / 0.7))
    prof = [(-span / 2, z0), (span / 2, z0)] + [(-span / 2 + span * j / n, top(j / n)) for j in range(n, -1, -1)]
    K.relief(role, *site((a0 + a1) / 2, (b0 + b1) / 2), *(sdir(0, -1) if along_a else sdir(1, 0)), -th / 2, th / 2, prof)


def rect(ca, cb, hw, hd, ins, z):
    """A platform's outline about (ca, cb), half width hw and half depth hd, set in by `ins`, at the height z."""
    return [(*site(ca + sa * (hw - ins), cb + sb * (hd - ins)), z) for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def stair(ca, half, b_foot, b_top, b_back, z0, z1, n, role='carve'):
    """A straight stair up the front (towards -b) of a platform: n steps from z0 at b_foot to z1 at b_top,
    between a = ca +- half, each running back to b_back."""
    tread = (b_top - b_foot) / n
    for i in range(1, n + 1):
        lbox(role, ca - half, b_foot + (i - 1) * tread, ca + half, b_back, z0 - 0.3, z0 + (z1 - z0) * i / n)


def alfardas(ca, half, w, b_foot, b_top, b_back, z0, z1):
    """The sloping balustrades each side of a stair."""
    prof = [(b_foot - 0.15, z0 - 0.3), (b_foot - 0.15, z0 + 0.5), (b_top, z1), (b_back, z1), (b_back, z0 - 0.3)]
    for a0 in (ca - half - w, ca + half):
        loft('stone', [[(*site(a, b), z) for b, z in prof] for a in (a0, a0 + w)])


def panel(face_a, face_b, na, nb, z0, z1, wide, d=0.1, role='carve'):
    """A raised carved panel on an upright face, its middle at (face_a, face_b)."""
    K.relief(role, *site(face_a, face_b), *sdir(na, nb), -0.05, d, [(-wide / 2, z0), (wide / 2, z0), (wide / 2, z1), (-wide / 2, z1)])


# ------------------------------------------------------------------ the terraces' retaining walls and the stair down
def wall_prof(zu, zl):
    """A retaining wall's section, (out from the terrace's edge, height): a kerb on the upper terrace, a
    battered face down to the lower."""
    return [(-1.0, zl - 0.4), (-1.0, zu + 0.05), (0.0, zu + 0.05), (1.0, zl - 0.4)]


corner = [(*site(-22.0 - n, -10.0 - n), z) for n, z in wall_prof(ZP, ZB)]
loft('wall', [corner, [(*site(21.5, -10.0 - n), z) for n, z in wall_prof(ZP, ZB)]])
loft('wall', [[(*site(-22.0 - n, 15.6), z) for n, z in wall_prof(ZP, ZB)], corner])
loft('wall', [[(*site(-19.4, -23.0 - n), z) for n, z in wall_prof(ZB, ZL)], [(*site(12.1, -23.0 - n), z) for n, z in wall_prof(ZB, ZL)]])
for i in range(1, 8):
    lbox('carve', 0.0, -10.0 - 2.6 + (i - 1) * 0.4, 4.5, -9.6, ZB - 0.3, ZB + (ZP + 0.08 - ZB) * i / 7)
for a0 in (-0.7, 4.45):
    loft('wall', [[(*site(a, -10.0 - n), z) for n, z in ((2.75, ZB - 0.3), (2.75, ZB + 0.4), (0.2, ZP + 0.35), (-0.5, ZP + 0.35), (-0.5, ZB - 0.3))]
                  for a in (a0, a0 + 0.75)])

# ------------------------------------------------------------------ the Pyramid of the Feathered Serpent
loft('stone', [rect(PA, PB, W / 2, D / 2, -TI * 0.3 / TH, ZP - 0.3), rect(PA, PB, W / 2, D / 2, TI, ZP + TH)])            # the talud
loft('stone', [rect(PA, PB, W / 2, D / 2, TI + 0.15, ZP + TH - 0.05), rect(PA, PB, W / 2, D / 2, TI + 0.15, ZP + 3.9)])    # the tablero
loft('stone', [rect(PA, PB, W / 2, D / 2, 1.0, ZP + 3.85), rect(PA, PB, W / 2, D / 2, 0.6, ZP + 4.2), rect(PA, PB, W / 2, D / 2, 0.6, ZP + 4.45)])   # the cornice
BF = PB - D / 2 - 4.95                                                # the stair's foot
stair(PA, 3.75, BF, PB - D / 2 + 0.6, PB - D / 2 + 1.6, ZP, ZP + 4.4, 15)
alfardas(PA, 3.7, 1.0, BF, PB - D / 2 + 0.45, PB - D / 2 + 1.6, ZP, ZP + 4.75)


def talud_pt(face, s, h, d):
    """A point on the pyramid's talud, s along the face, h up it, d out from it."""
    k = TI * h / TH - d * TH / LT
    z = ZP + h + d * TI / LT
    if face == 'front':
        return (*site(PA + s, PB - D / 2 + k), z)
    return (*site(PA - W / 2 + k, PB + s), z)


def talud_box(face, s0, s1, h0, h1, d):
    loft('carve', [[talud_pt(face, s, h0, -0.05), talud_pt(face, s, h1, -0.05), talud_pt(face, s, h1, d), talud_pt(face, s, h0, d)] for s in (s0, s1)])


def serpent(face, s0, s1, head_first, waves):
    """The feathered serpent on a stretch of talud: its plumed head a raised block at the corner end,
    its body a raised band rising and falling in waves, raised panels in the loops of its body."""
    hs = s0 if head_first else s1 - 1.25
    talud_box(face, hs, hs + 1.25, 0.55, 1.95, 0.24)
    talud_box(face, hs - 0.1, hs + 1.35, 1.95, 2.42, 0.16)
    b0, b1 = (s0 + 1.1, s1) if head_first else (s0, s1 - 1.1)
    k = 2 * math.pi * waves / (b1 - b0)
    phase = 0.0 if head_first else math.pi
    n = round((b1 - b0) / 0.22)
    secs = []
    for j in range(n + 1):
        s = b0 + (b1 - b0) * j / n
        hc = 1.3 + 0.68 * math.sin(k * (s - b0) + phase)
        hw = 0.3 * math.sqrt(1 + (0.68 * k * math.cos(k * (s - b0) + phase)) ** 2)
        secs.append([talud_pt(face, s, hc - hw, -0.05), talud_pt(face, s, hc + hw, -0.05), talud_pt(face, s, hc + hw, 0.17), talud_pt(face, s, hc - hw, 0.17)])
    loft('carve', secs)
    for m in range(2 * waves + 1):
        s = b0 + (math.pi / 2 + math.pi * m - phase) / k
        if b0 + 0.6 < s < b1 - 0.6:
            crest = math.sin(k * (s - b0) + phase) > 0
            talud_box(face, s - 0.5, s + 0.5, 0.18 if crest else 1.72, 0.86 if crest else 2.4, 0.12)


serpent('front', -9.35, -4.95, True, 1)
serpent('front', 4.95, 9.35, False, 1)
serpent('left', -8.35, 8.4, True, 3)
# the tablero's carved panels and glyphs
FB, TL = PB - D / 2 + TI + 0.15, PA - W / 2 + TI + 0.15
for sgn in (-1, 1):
    for a in (8.4, 6.3):
        panel(PA + sgn * a, FB, 0, -1, ZP + 2.85, ZP + 3.6, 0.9)
    for a in (7.35, 5.35):
        panel(PA + sgn * a, FB, 0, -1, ZP + 3.05, ZP + 3.41, 0.36)
for k in range(7):
    panel(TL, PB - 7.4 + 2.2 * k, -1, 0, ZP + 2.85, ZP + 3.6, 0.9)
    panel(TL, PB - 6.3 + 2.2 * k, -1, 0, ZP + 3.05, ZP + 3.41, 0.36)
# the temple on top: its low walls, the doorway wide open to the stair, panels on their faces
ZT = ZP + 4.45
for a0, b0, a1, b1, h in ((-7.6, -6.4, -2.6, -5.4, 1.5), (2.6, -6.4, 7.6, -5.4, 1.6), (-7.6, 6.6, 7.6, 7.6, 2.0),
                          (-7.6, -5.4, -6.6, 6.6, 1.85), (6.6, -5.4, 7.6, 6.6, 1.7)):
    lwall('stone', PA + a0, PB + b0, PA + a1, PB + b1, ZT - 0.3, jag(ZT + h, ZT + h - 0.15, 0.08))
for a in (-6.4, -4.0, 4.0, 6.4):
    panel(PA + a, PB - 6.4, 0, -1, ZT + 0.35, ZT + 1.15, 0.85)
for b in (-3.6, -1.0, 1.6, 4.2):
    panel(PA - 7.6, PB + b, -1, 0, ZT + 0.35, ZT + 1.15, 0.85)

# ------------------------------------------------------------------ Structure A and the low platform across the plaza
QA, QB = -15.0, 13.5                                                # its middle
loft('stone', [rect(QA, QB, 4.0, 3.5, -0.1, ZP - 0.3), rect(QA, QB, 4.0, 3.5, 0.5, ZP + 1.4)])
loft('stone', [rect(QA, QB, 4.0, 3.5, 0.6, ZP + 1.35), rect(QA, QB, 4.0, 3.5, 0.6, ZP + 2.1)])
loft('stone', [rect(QA, QB, 4.0, 3.5, 0.5, ZP + 2.05), rect(QA, QB, 4.0, 3.5, 0.45, ZP + 2.3)])
loft('stone', [rect(QA, QB, 4.0, 3.5, 1.5, ZP + 2.25), rect(QA, QB, 4.0, 3.5, 1.9, ZP + 3.4)])
loft('stone', [rect(QA, QB, 4.0, 3.5, 2.0, ZP + 3.35), rect(QA, QB, 4.0, 3.5, 2.0, ZP + 3.9)])
loft('stone', [rect(QA, QB, 4.0, 3.5, 1.9, ZP + 3.85), rect(QA, QB, 4.0, 3.5, 1.85, ZP + 4.1)])
stair(QA, 1.45, QB - 3.5 - 3.0, QB - 3.5 + 1.85, QB - 3.5 + 2.6, ZP, ZP + 4.05, 12)
alfardas(QA, 1.4, 0.55, QB - 3.5 - 3.0, QB - 3.5 + 1.95, QB - 3.5 + 2.6, ZP, ZP + 4.3)
EA, EB = 17.0, -2.0
loft('stone', [rect(EA, EB, 3.0, 2.6, -0.1, ZP - 0.3), rect(EA, EB, 3.0, 2.6, 0.4, ZP + 1.3)])
loft('stone', [rect(EA, EB, 3.0, 2.6, 0.5, ZP + 1.25), rect(EA, EB, 3.0, 2.6, 0.5, ZP + 1.7)])
stair(EA, 1.2, EB - 2.6 - 1.4, EB - 2.6 + 0.5, EB - 2.6 + 1.0, ZP, ZP + 1.65, 5)

# ------------------------------------------------------------------ the ball court
def court(x, y):
    return site(BA + x, BB + y)


for s_ in (-1, 1):
    prof = [(2.15, ZB - 0.3), (2.2, ZB + 0.1), (2.95, ZB + 0.95), (3.05, ZB + 1.0), (3.05, ZB + 2.3), (4.6, ZB + 2.3), (5.1, ZB - 0.3)]
    loft('stone', [[(*court(x, s_ * q), z) for q, z in prof] for x in (-6.0, 6.0)])
    # its stone ring, standing out from the upright wall over the middle of the alley
    bm = K.bm('carve')
    (bo, bi), (fo, fi) = [[[bm.verts.new(PL.p(*court(r * math.cos(2 * math.pi * j / 20), s_ * q), ZB + 1.65 + r * math.sin(2 * math.pi * j / 20)))
                            for j in range(20)] for r in (0.45, 0.19)] for q in (3.1, 2.78)]
    for j in range(20):
        i = (j + 1) % 20
        bm.faces.new((bo[j], bo[i], fo[i], fo[j]))
        bm.faces.new((bi[i], bi[j], fi[j], fi[i]))
        bm.faces.new((bo[i], bo[j], bi[j], bi[i]))
        bm.faces.new((fo[j], fo[i], fi[i], fi[j]))
for sx in (-1, 1):
    lbox('stone', BA + sx * 8.5, BB - 5.2, BA + sx * 9.3, BB + 5.2, ZB - 0.3, ZB + 1.3)
    for sy in (-1, 1):
        lbox('stone', BA + sx * 6.0, BB + sy * 4.6, BA + sx * 8.5, BB + sy * 5.2, ZB - 0.3, ZB + 1.3)
stair(BA, 1.3, BB - 6.0, BB - 4.6, BB - 4.0, ZB, ZB + 2.25, 7)
lathe('xcMarker', M['xcCarve'], [(0.45 * S, 0.0), (0.45 * S, 0.12 * S)], PL.p(*court(0.0, 0.0), ZB), segs=24)

# ------------------------------------------------------------------ the house of rooms on the terrace below
for a0, b0, a1, b1, h in ((6.5, -21.5, 15.0, -20.8, 0.9), (6.5, -20.8, 7.2, -17.0, 1.0), (6.5, -15.8, 7.2, -13.7, 0.95), (14.3, -20.8, 15.0, -13.7, 0.7),
                          (6.5, -13.7, 15.0, -13.0, 1.1), (7.2, -18.4, 10.3, -17.8, 0.75), (11.5, -18.4, 14.3, -17.8, 0.8),
                          (7.2, -15.9, 8.8, -15.3, 0.9), (10.0, -15.9, 14.3, -15.3, 0.85), (9.6, -20.8, 10.2, -18.4, 0.7), (12.3, -15.3, 12.9, -13.7, 0.8)):
    lwall('wall', a0, b0, a1, b1, ZB - 0.4, jag(ZB + h, ZB + h - 0.15, 0.12))
lbox('carve', 10.4, -17.5, 11.4, -16.5, ZB - 0.3, ZB + 0.45)

# ------------------------------------------------------------------ trees of the dry forest, visitors
for k, (a, b, h, r, leaf) in enumerate(((-25.0, -8.0, 6.2, 2.6, 'xcTree'), (-26.0, 4.0, 6.8, 2.8, 'xcTreeDry'), (-23.5, 11.0, 5.8, 2.5, 'xcTree'),
                                        (17.0, 9.0, 6.6, 2.8, 'xcTreeDry'), (-4.0, 20.0, 7.0, 2.9, 'xcTree'), (7.0, 20.0, 6.2, 2.6, 'xcTreeDry'),
                                        (19.0, -11.0, 5.8, 2.5, 'xcTree'))):
    x, y = site(a, b)
    tree(f'xcTree{k}', *PL.xy(x, y), h=h * S, r=r * S, mat=leaf, z=PL.p(x, y, height_m(x, y)).z)
K.people([(*site(5.6, -9.3), ZP), (*site(PA + 1.5, BF + 2.0), ZP + 6 * 4.4 / 15), (*site(PA - 1.2, BF + 4.2), ZP + 12 * 4.4 / 15), (*site(-4.0, -7.6), ZP),
          (*site(12.0, -8.0), ZP), (*site(-13.6, 6.8), ZP), (*site(BA + 2.5, BB + 0.6), ZB), (*site(BA - 3.5, BB - 0.8), ZB), (*site(4.8, -14.8), ZB),
          (*site(0.6, -14.6), ZB), (*site(PA + 2.0, PB - 2.0), ZT)], PL.people_scale(), seed=797)
K.build({'stone': M['xcStone'], 'carve': M['xcCarve'], 'wall': M['xcWall']})
render('xochicalco')

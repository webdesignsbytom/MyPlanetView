# Mount Kinabalu in the high-quality look (hq.py, parts.py), laid out in metres: the summit plateau only,
# cut like a museum model: its bare granite slabs, warm grey and beige, rising towards the peaks in the
# curving ledges of their exfoliation sheets, swelling into polished domes, dark and wet below each ledge
# and streaked where the rain runs, pale where dry, patched with yellow-green lichen; a step of cliff across
# the front; the jagged granite peaks, cut short, each built of blocks split by vertical and horizontal
# joints, with broken and notched tops and blocks jutting out: Low's Peak, the summit, a craggy knob in a
# mass of columns, with its signboard and the climbers who have reached it; the Donkey's Ears, two thin
# upright slabs side by side; South Peak's sharp fin, its crest sloping up to its point; the jagged masses
# of St John's Peak and the Ugly Sister, and lesser pinnacles; the white summit rope laid across the slabs
# on its pegs, with climbers in jackets following it up; the via ferrata's steel cable and rungs climbing
# the cliff with three climbers on it; and stunted shrubs and pitcher plants crowding the cracks at the
# sheets' edges and the foot of the peaks; rain pools in the hollows.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P kinabalu.py -- kinabalu-1024.png 1024 kinabalu.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.0325)
S = PL.S
rng = random.Random(4108)


def mix_in(mat, fac, colour):
    """Mixes `colour` (a hex colour or a colour socket) into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    if isinstance(colour, str):
        m.inputs[7].default_value = lin(colour)
    else:
        l.new(colour, m.inputs[7])
    l.new(m.outputs[2], base_)


def ranged(mat, src, lo, hi, amount):
    """The socket `src` mapped from lo..hi onto 0..amount."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def noise(mat, size, stretch=1.0, detail=3.0):
    """Noise over the model, its features about `size` metres across and `stretch` times as tall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    return nz.outputs['Fac']


def granite(name, base, light, streaks=False):
    """Kinabalu's granite: warm grey, crusted dark and yellow-green with lichen in patches; on the peaks
    (streaks=True) streaked dark down their joints where the water runs."""
    mat = cavity(material(name, base, 0.8, vary=light, vary_scale=10, bump=0.4, bump_scale=500), 0.025, 0.4)
    if streaks:
        mix_in(mat, ranged(mat, noise(mat, 2.5, 4.0), 0.58, 0.7, 0.6), '#544d45')
        mix_in(mat, ranged(mat, noise(mat, 6.0, 1.0), 0.6, 0.72, 0.5), '#b3a58a')
    mix_in(mat, ranged(mat, noise(mat, 1.6, 1.0, 4.0), 0.64, 0.74, 0.5), '#8f9150')
    return mat


def toned(mat):
    """Lets the mesh's 'tone' attribute paint the slabs: its red the dark wet streaks where the rain runs
    down them, its green the yellow-green lichen, its blue the pale dry rock, its alpha the beige."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'tone'
    sep = n.new('ShaderNodeSeparateColor')
    l.new(att.outputs['Color'], sep.inputs['Color'])
    mix_in(mat, att.outputs['Alpha'], '#b8a688')
    mix_in(mat, sep.outputs['Blue'], '#c9c2b4')
    mix_in(mat, sep.outputs['Red'], '#5c554c')
    mix_in(mat, sep.outputs['Green'], '#9a9a52')
    return mat


M['kbSlab'] = toned(granite('kbSlab', '#9a9285', '#a59d90'))
M['kbFace'] = toned(granite('kbFace', '#6e665c', '#786f64'))
M['kbSpire'] = granite('kbSpire', '#81796e', '#8b8378', streaks=True)
M['kbRope'] = material('kbRope', '#f4f2ea', 0.6)
M['kbSteel'] = material('kbSteel', '#c4cad0', 0.25, metallic=0.85)
M['kbPeg'] = material('kbPeg', '#5d6064', 0.4, metallic=0.6)
M['kbShrub'] = material('kbShrub', '#3f5a30', 0.7, vary='#4a6836', vary_scale=40, bump=0.6, bump_scale=300)
M['kbShrubOlive'] = material('kbShrubOlive', '#66703a', 0.85, vary='#737d42', vary_scale=40, bump=0.6, bump_scale=300)
M['kbShrubBright'] = material('kbShrubBright', '#6f8a3c', 0.8, vary='#7c9844', vary_scale=40, bump=0.6, bump_scale=300)
M['kbPitcher'] = material('kbPitcher', '#b0aa4a', 0.6, vary='#9aa042', vary_scale=20)
M['kbWood'] = material('kbWood', '#7a5f44', 0.8)
M['kbBoard'] = material('kbBoard', '#e9e2cf', 0.6)
M['kbPool'] = material('kbPool', '#5e6f7c', 0.05, coat=0.5)


# ------------------------------------------------------------------ the plan: u across, v away from the camera
def xy(u, v):
    return 0.7071 * (u + v), 0.7071 * (v - u)


def uv(x, y):
    return 0.7071 * (x - y), 0.7071 * (x + y)


def P(u, v, z):
    return PL.p(*xy(u, v), z)


def nz2(u, v, f, seed):
    return mnoise.noise(Vector((u * f, v * f, seed)))


LOWS = (3.0, 15.0)
DOMES = [(-16.0, -14.0, 9.0, 4.0), (10.0, -4.0, 8.0, 3.5), (-30.0, -20.0, 8.0, 3.0), (-3.0, -27.0, 7.0, 2.5), (-30.0, 2.0, 7.0, 3.0),
         (LOWS[0], LOWS[1], 16.0, 4.0), (-19.0, 12.0, 9.0, 3.0), (24.0, 10.0, 11.0, 3.0), (-33.0, 17.0, 7.0, 2.5), (22.0, 30.0, 8.0, 2.5)]
POOLS = [(-24.0, -30.0, 2.6), (2.0, -36.0, 2.2), (-14.0, 0.0, 2.2), (14.0, -14.0, 2.6), (-38.0, -8.0, 2.0)]


def dome(u, v, cu, cv, R, H):
    """A polished dome of granite (and the humps the peaks rise from)."""
    t = math.hypot(u - cu, v - cv) / R
    if t >= 1.0:
        return 0.0
    return H * (1 - t * t) ** 1.6


def cliff_v(u):
    """The step of cliff across the front-right, which the via ferrata climbs, its face cut back in
    vertical joints."""
    return -23.0 + 0.008 * (u - 18.0) ** 2 + 1.4 * sst(0.75, 0.97, math.cos(u * 0.9 + 1.5 * mnoise.noise(Vector((u * 0.1, 3.0, 3.0)))))


def base_z(u, v):
    """The slabs without their sheets: rising towards the peaks at the back, swelling into domes."""
    z = 11.0 + 0.08 * v + 1.4 * nz2(u, v, 0.04, 1.0) + 0.4 * nz2(u, v, 0.12, 2.0)
    z += max(dome(u, v, *d) for d in DOMES)
    z -= sum(1.2 * (1 - sst(0.5 * r, r + 0.6, math.hypot(u - a, v - b))) for a, b, r in POOLS)     # the rain pools' hollows
    return z - 8.0 * sst(4.0, 10.0, u) * sst(-0.4, 0.4, cliff_v(u) - v)


def sheet_g(u, v):
    """Which sheet of granite a point is on, counting back from the front: the sheets curve round the
    domes like the skins of an onion."""
    return 0.085 * v + 1.8 * nz2(u, v, 0.04, 5.0) + 0.6 * nz2(u, v, 0.1, 6.0) + 0.3 * max(dome(u, v, *d) for d in DOMES[:5])


def slab_z(u, v):
    """The slabs with their exfoliation sheets: each sheet's edge a ledge a metre or more high."""
    g = sheet_g(u, v)
    fr = g - math.floor(g)
    return base_z(u, v) + (1.2 + 0.35 * nz2(u, v, 0.07, 7.0)) * (sst(0.0, 0.1, fr) - fr)


def world_h(x, y):
    return slab_z(*uv(x / S, y / S)) * S


def pick(z, nz, x, y):
    u, v = uv(x / S, y / S)
    return 1 if nz < 0.4 and u > 3.0 and abs(cliff_v(u) - v) < 2.0 else 0          # the cliff's face darker; the sheets' edges shaded by their shape


land = ground_tile(world_h, [M['kbSlab'], M['kbFace']], pick, rings=420, segs=1300, side=lambda z, x, y: 1, side_rows=24)
tone = land.data.color_attributes.new('tone', 'FLOAT_COLOR', 'POINT')
for vert, c in zip(land.data.vertices, tone.data):
    u, v = uv(vert.co.x / S, vert.co.y / S)
    g = sheet_g(u, v)
    below = sst(0.75, 1.0, g - math.floor(g))                         # wet and dark at the foot of each sheet's edge
    streak = 0.65 * max(sst(0.3, 0.5, mnoise.noise(Vector((u * 0.6, v * 0.04, 11.0))) + 0.15 * nz2(u, v, 0.05, 12.0)), 0.6 * below)
    lichen = 0.6 * sst(0.35, 0.55, nz2(u, v, 0.16, 13.0))
    dry = 0.55 * sst(0.1, 0.4, nz2(u, v, 0.05, 14.0))
    beige = 0.6 * sst(0.0, 0.35, nz2(u, v, 0.03, 15.0))
    c.color = (streak, lichen, dry, beige)
K = Kit(PL)


# ------------------------------------------------------------------ the peaks: granite blocks split by joints
def outline(cu, cv, rx, ry, turn, sr, sides=5):
    """An irregular outline of `sides` straight faces round (cu, cv), rx by ry, turned by `turn`."""
    ca, sa = math.cos(turn), math.sin(turn)
    out = []
    for a in sorted(2 * math.pi * (k + sr.uniform(-0.22, 0.22)) / sides for k in range(sides)):
        px, py = rx * math.cos(a), ry * math.sin(a)
        out.append((cu + ca * px - sa * py, cv + sa * px + ca * py))
    return out


def block(bm, pts, z0, z1, tilt, narrow=0.9):
    """A block of granite with flat faces: the outline `pts` from z0 up to z1 at its middle, narrowing
    a little as it rises, its top sloping by `tilt` (metres per metre along u and v)."""
    cu, cv = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    bot = [bm.verts.new(P(u, v, z0)) for u, v in pts]
    top = [bm.verts.new(P(cu + narrow * (u - cu), cv + narrow * (v - cv), z1 + narrow * (tilt[0] * (u - cu) + tilt[1] * (v - cv)))) for u, v in pts]
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    n = len(pts)
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((bot[k], bot[j], top[j], top[k]))


def column(bm, cu, cv, rx, ry, h, sr, turn=0.0, top='broken'):
    """A column of granite stacked from blocks: each a little offset and turned at its joint, now and
    then jutting out over the one below; its top broken at a slant ('broken'), notched with a block
    perched on it ('notched'), nearly flat to stand on ('flat'), or rising to a blunt tip ('ear').
    Returns the height of its top and where its top block stands."""
    lean = sr.choice((-1, 1))
    z = min(slab_z(cu + rx * math.cos(a), cv + ry * math.sin(a)) for a in (k * math.pi / 4 for k in range(8))) - 1.0
    top_z = z + h
    n = max(2, round(h / sr.uniform(4.0, 6.0)))
    sizes = [sr.uniform(0.7, 1.3) for _ in range(n)]
    du = dv = 0.0
    scale = 1.0
    for i in range(n):
        last = i == n - 1
        dh = h * sizes[i] / sum(sizes)
        scale = scale * sr.uniform(0.82, 0.97) if sr.random() > 0.25 else scale * sr.uniform(1.03, 1.1)
        du += sr.uniform(-0.12, 0.12) * rx
        dv += sr.uniform(-0.12, 0.12) * ry
        turn += sr.uniform(-0.12, 0.12)
        pts = outline(cu + du, cv + dv, rx * scale, ry * scale, turn, sr, sr.choice((4, 5, 5, 6)))
        if last and top == 'broken':
            tilt = (sr.uniform(-0.7, 0.7), sr.uniform(-0.7, 0.7))
        elif last and top == 'ear':
            tilt = (lean * sr.uniform(0.5, 0.8), 0.0)
        else:
            tilt = (sr.uniform(-0.14, 0.14), sr.uniform(-0.14, 0.14))
        block(bm, pts, z - 0.4, z + dh, tilt)
        z += dh
    if top == 'notched':                                                  # a block perched on the top, off to one side
        a = sr.uniform(0.0, 2 * math.pi)
        pu, pv = cu + du + 0.4 * rx * scale * math.cos(a), cv + dv + 0.4 * ry * scale * math.sin(a)
        block(bm, outline(pu, pv, 0.45 * rx * scale, 0.45 * ry * scale, turn + 0.5, sr, 4), z - 0.4, z + sr.uniform(2.0, 3.5),
              (sr.uniform(-0.5, 0.5), sr.uniform(-0.5, 0.5)))
    if top == 'ear':                                                      # the ear's tip: a narrower block leaning the other way
        pts = outline(cu + du, cv + dv, 0.55 * rx * scale, 0.8 * ry * scale, turn, sr, 5)
        block(bm, pts, z - 1.0, z + sr.uniform(2.5, 3.5), (-lean * sr.uniform(0.5, 0.9), 0.0))
    return top_z, cu + du, cv + dv


def peak(name, cu, cv, cols, seed):
    """A peak: columns of granite side by side, split by vertical joints, each its own height."""
    sr = random.Random(seed)
    bm = bmesh.new()
    tops = [column(bm, cu + du, cv + dv, rx, ry, h, sr, turn, top) for du, dv, rx, ry, h, turn, top in cols]
    finish(name, bm, M['kbSpire'], smooth_sides=False)
    return tops[0]


summit, SU, SV = peak('kbLowsPeak', *LOWS, ((0.0, 0.0, 4.5, 4.0, 18.0, 0.2, 'flat'),                       # Low's Peak: a craggy knob in a mass of columns
                                    (-5.5, 1.5, 3.2, 3.0, 15.5, 0.6, 'notched'), (5.0, 2.5, 3.0, 2.8, 16.5, 1.1, 'broken'),
                                    (-1.0, 6.0, 3.6, 3.0, 17.0, 0.3, 'notched'), (4.5, -4.5, 3.2, 2.8, 10.0, 0.8, 'broken'),
                                    (-4.0, -5.0, 3.4, 3.0, 8.5, 1.4, 'broken'), (9.5, -1.0, 2.8, 2.6, 11.5, 0.4, 'notched'),
                                    (-10.0, -1.0, 3.0, 2.8, 10.5, 0.9, 'broken'), (8.0, 6.5, 2.8, 2.6, 13.0, 0.1, 'broken'),
                                    (-8.0, 6.0, 2.6, 2.4, 12.0, 0.7, 'notched')), 101)
peak('kbDonkeysEars', -19.0, 12.0, ((-2.4, 0.0, 3.2, 1.1, 20.0, 0.1, 'ear'), (2.4, 0.6, 3.0, 1.0, 18.0, -0.08, 'ear'),     # the Donkey's Ears: two thin slabs side by side
                                    (0.0, -2.6, 3.2, 1.6, 4.5, 0.05, 'broken')), 102)
SOUTH = (25.0, 9.0)
sr_ = random.Random(103)
fin = bmesh.new()                                                         # South Peak: a sharp fin, its crest sloping up to its point
zb = slab_z(*SOUTH) - 1.0
for z0, z1, rx, ry, du, tilt in ((0.0, 7.0, 8.0, 2.6, 0.0, 0.05), (6.0, 13.0, 6.5, 1.7, 1.0, 1.0), (12.0, 19.0, 3.0, 1.2, 4.0, 1.4)):
    block(fin, outline(SOUTH[0] + du, SOUTH[1], rx, ry, 0.25, sr_, 6), zb + z0, zb + z1, (tilt * math.cos(0.25), tilt * math.sin(0.25)))
for du, dv, rx, ry, h, turn, top in ((-7.0, -3.0, 2.6, 2.2, 7.0, 0.4, 'broken'), (5.5, -3.5, 2.4, 2.0, 6.0, 1.0, 'notched')):
    column(fin, SOUTH[0] + du, SOUTH[1] + dv, rx, ry, h, sr_, turn, top)
finish('kbSouthPeak', fin, M['kbSpire'], smooth_sides=False)
peak('kbStJohns', -33.0, 17.0, ((0.0, 0.0, 3.2, 2.8, 13.0, 0.5, 'broken'), (-3.5, -2.0, 2.4, 2.2, 9.0, 1.2, 'notched'),     # St John's: a jagged mass
                                (3.0, 2.0, 2.6, 2.2, 11.0, 0.2, 'broken'), (1.5, -3.5, 2.2, 2.0, 6.5, 0.8, 'broken')), 104)
peak('kbUglySister', 22.0, 30.0, ((0.0, 0.0, 3.6, 3.2, 13.0, 0.9, 'notched'), (4.0, -2.0, 2.6, 2.4, 9.0, 0.2, 'broken'),     # the Ugly Sister: a lumpy mass
                                  (-3.5, -2.5, 2.8, 2.4, 7.5, 1.4, 'broken'), (-2.0, 3.5, 2.6, 2.2, 10.5, 0.5, 'broken')), 105)
for k, (u, v, h) in enumerate(((-38.0, -4.0, 6.0), (38.0, 14.0, 6.5), (8.0, 35.0, 9.0), (-14.0, 33.0, 8.0))):
    peak(f'kbPinnacle{k}', u, v, ((0.0, 0.0, 2.6, 2.2, h, 0.4 * k, 'broken'), (2.4, -2.2, 2.0, 1.8, h * 0.6, 0.9 + 0.4 * k, 'notched')), 110 + k)

# the signboard on the summit
cylinder('kbSignPost', M['kbWood'], 0.1 * S, 1.6 * S, P(SU + 1.0, SV - 0.8, summit - 0.3), segs=8)
K.turned_box('board', *xy(SU + 1.0, SV - 0.8), 1.6, 0.12, summit + 0.9, summit + 1.7, math.radians(-45))


# ------------------------------------------------------------------ the summit rope, the via ferrata
ROUTE = [(-7.0, -46.0), (-5.0, -38.0), (-9.0, -29.0), (-5.0, -20.0), (-1.0, -12.0), (-4.0, -4.0), (-2.0, 2.0)]


def along(pts, step):
    """Points every `step` metres along a polyline."""
    out = []
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        L = math.hypot(u1 - u0, v1 - v0)
        k = max(1, int(L / step))
        for i in range(k):
            t = i / k
            out.append((u0 + (u1 - u0) * t, v0 + (v1 - v0) * t))
    out.append(pts[-1])
    return out


rope = [(u, v) for u, v in along(ROUTE, 0.4) if PL.r(*xy(u, v)) < PL.reach - 0.8]
tube('kbRope', M['kbRope'], [P(u, v, slab_z(u, v) + 0.4) for u, v in rope], 0.22 * S)
for k, (u, v) in enumerate(rope[::10]):
    cylinder(f'kbPeg{k}', M['kbPeg'], 0.08 * S, 0.7 * S, P(u, v, slab_z(u, v) - 0.1), segs=6)


def face_at(u, up, out=0.45):
    """A point `out` metres in front of the cliff's face, `up` metres above its foot (found by halving)."""
    foot = slab_z(u, cliff_v(u) - 2.0)
    lo, hi = cliff_v(u) - 2.0, cliff_v(u) + 2.0
    for _ in range(22):
        mid = (lo + hi) / 2
        if slab_z(u, mid) < foot + up:
            lo = mid
        else:
            hi = mid
    return u, lo - out, foot + up


FERRATA = [(36.0, 0.8), (31.0, 2.2), (26.0, 3.6), (21.0, 5.0), (16.0, 6.4), (12.0, 7.4)]   # (u, height above the foot of the cliff)


def ferrata_at(t):
    seg = min(int(t * (len(FERRATA) - 1)), len(FERRATA) - 2)
    f = t * (len(FERRATA) - 1) - seg
    (u0, h0), (u1, h1) = FERRATA[seg], FERRATA[seg + 1]
    return u0 + (u1 - u0) * f, h0 + (h1 - h0) * f


cable = []
for i in range(61):
    u, up = ferrata_at(i / 60)
    cable.append(P(*face_at(u, up + 1.2, 0.4)))
tube('kbCable', M['kbSteel'], cable, 0.16 * S)
for k in range(21):
    u, up = ferrata_at(k / 20)
    a, b = face_at(u - 0.45, up, 0.05), face_at(u + 0.45, up, 0.05)
    tube(f'kbRung{k}', M['kbSteel'], [P(*a), P(a[0], a[1] - 0.5, a[2]), P(b[0], b[1] - 0.5, b[2]), P(*b)], 0.1 * S)


# ------------------------------------------------------------------ stunted shrubs and pitcher plants in the cracks
SHRUBS = {'kbShrub': [], 'kbShrubOlive': [], 'kbShrubBright': []}
placed = 0
tries = 0
while placed < 300 and tries < 90000:                                  # at the foot of the sheets' edges, where grit collects
    tries += 1
    u, v = rng.uniform(-46.0, 46.0), rng.uniform(-46.0, 46.0)
    g = sheet_g(u, v)
    if PL.r(*xy(u, v)) > PL.reach - 1.5 or g - math.floor(g) < 0.88 or abs(cliff_v(u) - v) < 1.5:
        continue
    if min(math.hypot(u - a, v - b) for a, b in rope[::4]) < 1.4 or math.hypot(u - LOWS[0], v - LOWS[1]) < 11.0:
        continue
    for j in range(rng.randint(2, 5)):
        r = rng.uniform(0.35, 0.85)
        su, sv = u + rng.uniform(-1.4, 1.4), v + rng.uniform(-0.4, 0.4)
        SHRUBS[rng.choice(('kbShrub', 'kbShrub', 'kbShrubOlive', 'kbShrubBright'))].append((P(su, sv, slab_z(su, sv) + r * 0.15), r * S, 0.5))
    if placed % 4 == 0:                                                 # pitcher plants beside every fourth clump
        for j in range(4):
            pu, pv = u + 1.4 + 0.35 * j, v + rng.uniform(-0.3, 0.3)
            lathe(f'kbPitcher{placed}_{j}', M['kbPitcher'], [(0.0, 0.0), (0.15, 0.05), (0.22, 0.25), (0.16, 0.5), (0.2, 0.6), (0.12, 0.6)],
                  P(pu, pv, slab_z(pu, pv) - 0.05), segs=10, matrix=Matrix.Scale(1.8 * S, 4))
    placed += 1
for k in range(80):                                                    # and in the cracks along the foot of the peaks
    a = rng.uniform(0.0, 2 * math.pi)
    cu, cv, rr = rng.choice(((LOWS[0], LOWS[1], 14.0), (-19.0, 12.0, 7.0), (SOUTH[0], SOUTH[1], 10.0), (-33.0, 17.0, 6.5), (22.0, 30.0, 7.0)))
    u, v = cu + rr * rng.uniform(1.0, 1.3) * math.cos(a), cv + rr * rng.uniform(1.0, 1.3) * math.sin(a)
    if PL.r(*xy(u, v)) > PL.reach - 1.5:
        continue
    r = rng.uniform(0.4, 0.9)
    SHRUBS[rng.choice(('kbShrub', 'kbShrubOlive', 'kbShrubBright'))].append((P(u, v, slab_z(u, v) + r * 0.15), r * S, 0.5))
for mat, blobs in SHRUBS.items():
    blob_cloud(mat + 'Shrubs', M[mat], blobs, subdivisions=2)

# ------------------------------------------------------------------ the rain pools in the hollows
for k, (a, b, r) in enumerate(POOLS):
    level = min(slab_z(a + (r + 0.2) * math.cos(t), b + (r + 0.2) * math.sin(t)) for t in (j * math.pi / 8 for j in range(16))) - 0.1
    cylinder(f'kbPool{k}', M['kbPool'], (r + 0.2) * S, 0.05 * S, P(a, b, level), segs=32)                # brimming just under its lowest lip

# ------------------------------------------------------------------ the climbers
spots = [(u, v, slab_z(u, v)) for u, v in ((-6.0, -38.0), (-8.0, -31.0), (-6.5, -24.0), (-3.5, -16.0), (-2.0, -8.0), (-3.0, -1.0))]
spots += [(SU + du, SV + dv, summit) for du, dv in ((-1.0, -0.4), (0.4, 0.6), (-0.2, -1.3))]
spots += [face_at(*ferrata_at(t), 0.6) for t in (0.22, 0.5, 0.78)]
K.people([(*xy(u, v), z) for u, v, z in spots], PL.people_scale(), seed=4108)
K.build({'board': M['kbBoard']})
render('kinabalu')

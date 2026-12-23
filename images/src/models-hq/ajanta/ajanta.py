# The Ajanta Caves in the high-quality look (hq.py, parts.py), laid out in metres: the horseshoe of the
# dark basalt cliff round the bend of the Waghora, one rock face curving smoothly round the bend, its
# lava flows laid in level beds with ledges between them, a rough overhanging brow over the carved
# fronts and a broken edge at the top, about three cave storeys high over the middle caves and falling
# toward the bend's two ends, a band of trees on the plateau, which falls away to the tile's edge.
# Cut into the face along the curve, four caves' fronts: the monasteries' pillared verandas, their carved
# pillars on square bases with bracket capitals under a carved beam and a frieze of little horseshoe
# arches, the dark doorways and windows of the halls behind; one of them two storeys, veranda over
# veranda; and the prayer hall's facade in its forecourt, its great horseshoe window in a carved frame
# over a pillared porch, carved panels and niches each side. Along the caves the
# walkway behind its parapet wall, its stairs running down the bank beside the wall to the river, which
# curls round the foot of the cliff between sloping banks of gravel, boulders and scrub; the low
# scrubby spur inside the bend, bushes at the cliff's ends, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P ajanta.py -- ajanta-1024.png 1024 ajanta.blend [samples]
import os, sys, math, random, itertools
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.0715)
S = PL.S

CA, SA = math.cos(math.radians(32)), math.sin(math.radians(32))   # the camera's turn: u to the right, w away
CT, ST = math.cos(math.radians(4)), math.sin(math.radians(4))     # the site's own frame, turned from the picture's
CB = -10.5                                                          # the horseshoe's middle (a 0, b CB)
R = 16.0                                                            # the cliff face's radius
DR = 7.6                                                            # the river's middle line round the bend
ZV, ZW, ZT = 0.4, 4.2, 19.7                                         # the spur inside the bend, the walkway, the plateau
ZB = ZV - 0.5                                                       # the cliff face's foot, under the ground everywhere
TH0, TH1 = 37.0, 143.0                                              # the caves' ends (degrees round the middle)
TAPER, FALL = 27.0, 48.0                                            # how far round beyond them the cliff runs; over how much it rises to full height
WR = (PLINTH_R - 0.011) / S                                         # the ground's edge, where the river runs off the tile
rng = random.Random(184427)


# ------------------------------------------------------------------ where things are
def plan(u, w):
    return CA * u + SA * w, -SA * u + CA * w


def view(x, y):
    return CA * x - SA * y, SA * x + CA * y


def vec(nu, nw):
    return CA * nu + SA * nw, -SA * nu + CA * nw


def site(a, b):
    return plan(CT * a - ST * b, ST * a + CT * b)


def to_site(u, w):
    return CT * u + ST * w, -ST * u + CT * w


def sdir(na, nb):
    return vec(CT * na - ST * nb, ST * na + CT * nb)


def polar(a, b):
    """Distance from the horseshoe's middle and the angle round it, in degrees (0 to the right)."""
    th = math.degrees(math.atan2(b - CB, a))
    return math.hypot(a, b - CB), th + 360.0 if th < -90.0 else th


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ materials
def weather(mat, pale, tops):
    """A broad drift of tone, darker and paler; undersides darker; with `tops` the tops paler."""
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
    drift.inputs['Scale'].default_value = 1.0 / (6.0 * S)
    drift.inputs['Detail'].default_value = 2.0
    tone_ = mix('MIX', ranged(drift.outputs['Fac'], 0.36, 0.64, 0.0, 1.0), mix('MULTIPLY', 1.0, src, (0.8, 0.77, 0.74, 1.0)), mix('MIX', 0.22, src, lin(pale)))
    tone_ = mix('MULTIPLY', ranged(nor.outputs['Z'], -0.1, -0.8, 0.0, 1.0), tone_, (0.62, 0.6, 0.58, 1.0))
    if tops:
        tone_ = mix('MIX', ranged(nor.outputs['Z'], 0.6, 0.95, 0.0, 0.3), tone_, lin(pale))
    l.new(tone_, base)


def darken(mat, fac, lo, hi, dark, amount):
    """Mixes `dark` into the colour as `fac` runs from lo to hi, at most `amount` of it."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(fac, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(r.outputs['Result'], m.inputs['Factor'])
    l.new(src, m.inputs[6])
    m.inputs[7].default_value = lin(dark)
    l.new(m.outputs[2], base)


def streaks(mat, dark, amount):
    """Long upright streaks where the monsoon rain has run down the carving, darker."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (1.4 * S), 1.0 / (1.4 * S), 1.0 / (10.0 * S))
    l.new(geo.outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nz.inputs['Detail'].default_value = 3.0
    darken(mat, nz.outputs['Fac'], 0.48, 0.66, dark, amount)


def stains(mat, dark, amount):
    """Faint broad patches where the rain has darkened the rock: soft, with no grain."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (3.0 * S), 1.0 / (3.0 * S), 1.0 / (5.0 * S))
    l.new(geo.outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nz.inputs['Detail'].default_value = 2.0
    darken(mat, nz.outputs['Fac'], 0.52, 0.68, dark, amount)


def bands(mat, period, dark, amount):
    """Level bands of darker rock, one lava flow over another, in colour."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    wave = n.new('ShaderNodeTexWave')
    wave.bands_direction = 'Z'
    wave.inputs['Scale'].default_value = math.pi / 10.0 / (period * S)
    wave.inputs['Distortion'].default_value = 2.0
    wave.inputs['Detail'].default_value = 2.0
    l.new(geo.outputs['Position'], wave.inputs['Vector'])
    darken(mat, wave.outputs['Fac'], 0.35, 0.8, dark, amount)


def layers(mat, period, strength):
    """The lava's thin layers: level bands pressed into the rock, no lines drawn."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    geo = n.new('ShaderNodeNewGeometry')
    wave = n.new('ShaderNodeTexWave')
    wave.bands_direction = 'Z'
    wave.inputs['Scale'].default_value = math.pi / 10.0 / (period * S)
    wave.inputs['Distortion'].default_value = 1.5
    l.new(geo.outputs['Position'], wave.inputs['Vector'])
    bn = n.new('ShaderNodeBump')
    bn.inputs['Strength'].default_value = strength
    bn.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bn.inputs['Height'])
    if bsdf.inputs['Normal'].links:
        l.new(bsdf.inputs['Normal'].links[0].from_socket, bn.inputs['Normal'])
    l.new(bn.outputs['Normal'], bsdf.inputs['Normal'])


M['ajRock'] = cavity(material('ajRock', '#5e554c', 0.93, vary='#51483f', vary_scale=6, bump=0.55, bump_scale=110), 0.05, 0.45)
layers(M['ajRock'], 0.8, 0.25)
bands(M['ajRock'], 2.3, '#3f3832', 0.4)
weather(M['ajRock'], '#82766a', True)
stains(M['ajRock'], '#3a332d', 0.15)
M['ajCut'] = cavity(material('ajCut', '#6e6359', 0.9, vary='#63584f', vary_scale=8, bump=0.35, bump_scale=170), 0.05, 0.42)
weather(M['ajCut'], '#8a7e72', True)
stains(M['ajCut'], '#433b34', 0.12)
M['ajCarve'] = cavity(material('ajCarve', '#9f8970', 0.85, vary='#927c65', vary_scale=9, bump=0.35, bump_scale=260), 0.04, 0.42)
weather(M['ajCarve'], '#b6a089', True)
streaks(M['ajCarve'], '#5b5047', 0.3)
M['ajShade'] = material('ajShade', '#2a231e', 0.95)
M['ajPave'] = material('ajPave', '#b2a898', 0.9, vary='#a59a8a', vary_scale=30, bump=0.3, bump_scale=400)
M['ajWall'] = cavity(rubble('ajWall', '#998b77', '#b0a492', 8.0, 4.0, S, vary='#8a7d6a', joint=0.06), 0.04, 0.5)   # stones about 1.6 x 0.8 m
weather(M['ajWall'], '#b3a693', True)
M['ajWater'] = material('ajWater', '#4d7f86', 0.08, vary='#5a8c90', vary_scale=4, bump=0.05, bump_scale=40, coat=0.8)
M['ajShore'] = material('ajShore', '#8d806b', 0.95, vary='#7b6f5c', vary_scale=18, bump=0.6, bump_scale=420)
M['ajBoulder'] = cavity(material('ajBoulder', '#5c544b', 0.9, vary='#6b6258', vary_scale=10, bump=0.5, bump_scale=200), 0.04, 0.5)
M['ajGrass'] = material('ajGrass', '#86a04d', 0.95, vary='#7a9445', vary_scale=22, bump=0.4, bump_scale=500)
M['ajScrub'] = material('ajScrub', '#6d8a3f', 0.95, vary='#637e39', vary_scale=14, bump=0.5, bump_scale=300)
M['ajSlope'] = material('ajSlope', '#5e7b37', 0.95, vary='#557031', vary_scale=12, bump=0.6, bump_scale=250)
M['ajTree'] = material('ajTree', '#4a7832', 0.9, vary='#42702d', vary_scale=8)
M['ajTree2'] = material('ajTree2', '#5d8a3a', 0.9, vary='#537f34', vary_scale=8)
M['ajBush'] = material('ajBush', '#557630', 0.9, vary='#4c6b2a', vary_scale=10)

# ------------------------------------------------------------------ the caves along the curve: (kind, width) from the cliff's right end
SLOTS = [('rock', 0.6), ('vihara', 5.5), ('rock', 0.6), ('chaitya', 8.5), ('rock', 0.6), ('double', 7.0), ('rock', 0.6), ('vihara', 5.5), ('rock', 0.6)]
HOLES = {'vihara': [(ZB, ZW + 4.6, 3.0)], 'double': [(ZB, ZW + 4.4, 3.0), (ZW + 5.9, ZW + 9.8, 2.4)], 'chaitya': [(ZB, ZW + 12.3, 2.2)]}
DRESS = {'vihara': ZW + 6.9, 'double': ZW + 12.7, 'chaitya': ZW + 12.7}   # how high each front's rock is cut back smooth
SPAN = math.radians(TH1 - TH0) / sum(w for _, w in SLOTS)
th = math.radians(TH0)
CUTS = []                                                           # (kind, start, end in radians)
for kind, w in SLOTS:
    if kind != 'rock':
        CUTS.append((kind, th, th + w * SPAN))
    th += w * SPAN


def cliff_h(deg):
    """The cliff's top: full height over the prayer hall and the two-storey cave, falling toward its ends."""
    return ZW + 0.6 + (ZT - ZW - 0.6) * smooth((deg - TH0 + TAPER) / FALL) * smooth((TH1 + TAPER - deg) / FALL)


def plateau(a, b, deg):
    """The plateau's level behind the cliff, falling away to the tile's edge."""
    return ZW + 0.3 + (cliff_h(deg) - 0.6 - ZW) * smooth((PL.reach - 0.3 - math.hypot(a, b)) / 4.0)


def edge(a, b, z):
    """The ground above the spur's level brought down to it at the tile's edge (the river's bed left as it is)."""
    return min(z, ZV + (z - ZV) * smooth((PL.reach - 0.3 - math.hypot(a, b)) / 3.5))


def cave_at(t):
    """The cave cut into the cliff at angle t (radians): (kind, start, end), or None."""
    for cut in CUTS:
        if cut[1] <= t <= cut[2]:
            return cut
    return None


def recess(deg, pad=0.3):
    """How far behind the face the ground may rise: past the back of the deepest cave within `pad` metres of here."""
    t = math.radians(deg)
    return max([1.05 * max(dv for _, _, dv in HOLES[kind]) + 0.2 for kind, t0, t1 in CUTS if t0 - pad / R <= t <= t1 + pad / R], default=0.0)


def dress(t):
    """Up to what height the rock is cut back smooth at angle t, or None where it's all natural rock."""
    cut = cave_at(t)
    if cut is not None:
        return DRESS[cut[0]]
    if math.radians(TH0 - 0.5) <= t <= math.radians(TH1 + 0.5):
        return ZW + 6.9
    return None


# ------------------------------------------------------------------ the river: round the bend and out to the tile's front on both sides
def leg(b):
    """The river's middle line along its two legs, a little wider apart toward the front."""
    return DR + 0.08 * (CB - b)


def across(a, b):
    """How far from the river's middle line: out toward the cliff (+) or in onto the spur (-)."""
    if b < CB:
        return abs(a) - leg(b)
    return math.hypot(a, b - CB) - DR


LINE = [(leg(CB - 1.5 * k), CB - 1.5 * k) for k in range(9, 0, -1)]
LINE += [(DR * math.cos(math.pi * k / 24), CB + DR * math.sin(math.pi * k / 24)) for k in range(25)]
LINE += [(-leg(CB - 1.5 * k), CB - 1.5 * k) for k in range(1, 10)]


def normals():
    """Each river point's sideways direction, out toward the cliff's side."""
    out = []
    for k in range(len(LINE)):
        pa, pb = LINE[max(0, k - 1)]
        na, nb = LINE[min(len(LINE) - 1, k + 1)]
        ln = math.hypot(na - pa, nb - pb)
        out.append(((nb - pb) / ln, -(na - pa) / ln))
    return out


NORM = normals()


def ground_z(a, b):
    d, deg = polar(a, b)
    q = across(a, b)
    z = ZV + 0.12 * math.sin(a * 0.45) * math.sin(b * 0.5)
    if q < 0.0:
        z += 1.2 * smooth((-q - 2.6) / 3.0)                                                             # the spur's low back
    else:
        t = min(1.0, max(0.0, (q - 1.2) / 3.6))
        z += (ZW - 2.3 - ZV) * (0.75 * t + 0.25 * smooth(t)) + 0.45 * max(0.0, q - 4.8)              # the bank, rising on past the walkway's ends
    z -= 1.2 * smooth((2.9 - abs(q)) / 2.3)                                                          # the river's bed between sloping banks
    walk = smooth((deg - TH0 + 2.1) / 1.2) * smooth((TH1 + 2.1 - deg) / 1.2)
    z += (ZW - z) * walk * smooth((d - R + 3.55) / 0.3)                                               # the walkway behind its wall
    start = R + 0.5 + recess(deg)
    wide = 0.6 + 2.4 * (smooth((TH0 - TAPER - deg) / 3.0) + smooth((deg - TH1 - TAPER) / 3.0))
    z += (plateau(a, b, deg) - z) * smooth((d - start) / wide)                                        # up behind the cliff's face onto the plateau
    return edge(a, b, z)


def height_m(x, y):
    return ground_z(*to_site(*view(x, y)))


def pick(z, nz, x, y):
    a, b = to_site(*view(x / S, y / S))
    d, deg = polar(a, b)
    zm = z / S
    if TH0 - 2.0 < deg < TH1 + 2.0 and R - 3.5 < d < R + 0.6 + recess(deg) and zm < ZW + 0.3:
        return 3
    if abs(across(a, b)) < 2.4 + 0.5 * math.sin(1.3 * a + 0.7) * math.sin(1.1 * b) and zm < ZV + 0.25:
        return 4
    if nz < 0.7:
        return 2
    return 0 if zm > ZW + 1.5 and d > R else 1


def side(z, x, y):
    return 5 if int(z / S / 1.5) % 2 == 0 else 6


ground_tile(lambda x, y: height_m(x / S, y / S) * S, [M['ajGrass'], M['ajScrub'], M['ajSlope'], M['ajPave'], M['ajShore'], M['ajRock'], M['ajCut']], pick,
            rings=320, segs=960, side=side, side_rows=40)
K = Kit(PL)


# ------------------------------------------------------------------ the cliff: one rock face round the bend, the caves cut into it
def at_r(t, r, z):
    return PL.p(*site(r * math.cos(t), CB + r * math.sin(t)), z)


def bulge(s):
    """How far the natural rock stands out from the cut face, wandering along the cliff (s metres along it)."""
    return max(0.0, 0.2 + 0.16 * math.sin(s / 3.1 + 0.8) + 0.08 * math.sin(s / 1.3 + 2.1))


def bed(s, z):
    """The lava flows: each flow's hard face stands out, its weathered top a recess with a ledge under it."""
    u = (z - ZW - 0.3 + 0.18 * math.sin(s / 2.2 + 0.5) + 0.1 * math.sin(s / 0.9 + 1.7)) / 2.3
    k = math.floor(u)
    f = u - k

    def proud(k):
        return 0.12 + 0.3 * (0.5 + 0.5 * math.sin(s / (1.6 + 0.35 * (k % 4)) + 1.9 * k))

    if f < 0.72:
        return proud(k)
    if f < 0.94:
        return proud(k) * (1.0 - smooth((f - 0.72) / 0.08))
    return proud(k + 1) * smooth((f - 0.94) / 0.06)


def out(t, z, top, dz):
    """How far the face stands out toward the bend's middle from the cliff's radius, at angle t, height z:
    the cut face below `dz`, then the overhanging brow over it, the beds above, the top rounding back."""
    if dz is not None and z <= dz + 1e-6:
        return 0.0
    s = t * R
    p = bulge(s) + bed(s, z) + 0.05 * math.sin(s * 3.7 + z * 2.9)
    if dz is not None and z < dz + 0.95:
        lip = 0.55 * smooth((z - dz) / 0.12)
        p = lip + (p - lip) * smooth((z - dz - 0.75) / 0.2)
    return p - smooth((z - top + 1.0) / 1.0)


NOTCHES = [rng.uniform(TH0, TH1) for _ in range(6)]


def brow(deg):
    """How far the cliff's broken top edge rises above or dips below the plateau's level."""
    s = math.radians(deg) * R
    lift = 0.35 + 0.28 * math.sin(s / 1.7 + 0.4) + 0.18 * math.sin(s / 0.7 + 2.3)
    lift -= 0.9 * sum(math.exp(-(math.radians(deg - n) * R / 0.9) ** 2) for n in NOTCHES)
    return max(-0.45, min(0.8, lift))


def cliff_columns():
    """The angles the face is drawn at: every 0.3 m, exactly at each cave's edges and where the cut face
    starts, and again 5 cm outside each so the natural rock's edge there is crisp."""
    eps = 0.05 / R
    keys = [math.radians(TH0 - 0.5), math.radians(TH0 - 0.5) - eps, math.radians(TH1 + 0.5), math.radians(TH1 + 0.5) + eps]
    for _, t0, t1 in CUTS:
        keys += [t0, t0 - eps, t1, t1 + eps]
    t_lo, t_hi = math.radians(TH0 - TAPER), math.radians(TH1 + TAPER)
    n = int((t_hi - t_lo) * R / 0.3)
    grid = [t_lo + (t_hi - t_lo) * k / n for k in range(n + 1)]
    return sorted(keys + [t for t in grid if min(abs(t - k) for k in keys) > 0.12 / R])


def cliff_rows():
    """The heights the face is drawn at: every 0.2 m, and exactly at the caves' edges and the brow's."""
    keys = [ZW + 4.4, ZW + 4.6, ZW + 5.9, ZW + 9.8, ZW + 12.3]
    for dz in (ZW + 6.9, ZW + 12.7):
        keys += [dz, dz + 0.12, dz + 0.75, dz + 0.95]
    grid = [ZB + 0.2 * k for k in range(round((ZT - ZB) / 0.2) + 1)]
    return sorted(keys + [z for z in grid if min(abs(z - k) for k in keys) > 0.07])


COLS, ROWS = cliff_columns(), cliff_rows()
bm = bmesh.new()
V, BROW, REAR, BACK, FOOT, DRESSED = [], [], [], [], [], []
for t in COLS:
    deg = math.degrees(t)
    dz = dress(t)
    a, b = (R + 1.1) * math.cos(t), CB + (R + 1.1) * math.sin(t)
    high = min(cliff_h(deg), edge(a, b, plateau(a, b, deg)) + 0.3)  # no higher than the plateau behind
    top = high + brow(deg) * (high - ZB) / (ZT - ZB)
    hold = ZB if dz is None else dz + 1.1                           # rows up to here stay put (the caves' edges, the brow over them)
    col = []
    for z0 in ROWS:
        z = z0 if z0 <= hold else hold + (z0 - hold) * (top - hold) / (ZT - hold)
        col.append(bm.verts.new(at_r(t, R - out(t, z, top, dz), z)))
    V.append(col)
    DRESSED.append(dz)
    rr = max(R + 1.6, R + 1.2 + recess(deg, 0.9))                        # the top runs back level with the plateau's grass, over any cave, then under it
    for r_, sink, ends in ((R + 1.4, 0.02, BROW), (rr, 0.02, REAR), (rr + 0.5, 0.6, BACK)):
        a, b = r_ * math.cos(t), CB + r_ * math.sin(t)
        ends.append(bm.verts.new(at_r(t, r_, edge(a, b, plateau(a, b, deg)) - sink)))
    FOOT.append(bm.verts.new(at_r(t, rr + 0.5, ZB)))


def rock_face(vs, want, mat):
    """A face of the cliff, turned to face `want`, smooth (its sharp edges are found by angle)."""
    fc = bm.faces.new(vs)
    fc.normal_update()
    if fc.normal.dot(want) < 0:
        fc.normal_flip()
    fc.material_index = mat
    fc.smooth = True
    return fc


def hole_at(j, k):
    for kind, t0, t1 in CUTS:
        if t0 - 1e-9 <= COLS[j] and COLS[j + 1] <= t1 + 1e-9:
            return any(zlo - 1e-6 <= ROWS[k] and ROWS[k + 1] <= zhi + 1e-6 for zlo, zhi, _ in HOLES[kind])
    return False


UP = Vector((0.0, 0.0, 1.0))
for j in range(len(COLS) - 1):
    tm = (COLS[j] + COLS[j + 1]) / 2
    want = Vector((*sdir(-math.cos(tm), -math.sin(tm)), 0.0))
    cut_top = min(DRESSED[j], DRESSED[j + 1]) if DRESSED[j] is not None and DRESSED[j + 1] is not None else ZB
    for k in range(len(ROWS) - 1):
        if not hole_at(j, k):
            rock_face([V[j][k], V[j + 1][k], V[j + 1][k + 1], V[j][k + 1]], want, int(ROWS[k + 1] <= cut_top + 1e-6))
    rock_face([V[j][-1], V[j + 1][-1], BROW[j + 1], BROW[j]], UP, 0)
    for quad in ([BROW[j], BROW[j + 1], REAR[j + 1], REAR[j]], [REAR[j], REAR[j + 1], BACK[j + 1], BACK[j]]):
        fc = rock_face(quad, UP, 2)
        if fc.normal.z < 0.6:                                       # where the plateau falls away steeply it's rock, as the ground is
            fc.material_index = 0
for j, way in ((0, -1), (len(COLS) - 1, 1)):
    rock_face(V[j] + [BROW[j], REAR[j], BACK[j], FOOT[j]], Vector((*sdir(-way * math.sin(COLS[j]), way * math.cos(COLS[j])), 0.0)), 0).smooth = False


class Face:
    """The chord across a cave's mouth: u runs along it (to the right as you face the cliff), d' into the
    rock from it."""

    def __init__(self, t0, t1):
        self.tc, self.half = (t0 + t1) / 2, (t1 - t0) / 2
        self.width = 2 * R * math.sin(self.half)
        self.oa, self.ob = R * math.cos(self.half) * math.cos(self.tc), CB + R * math.cos(self.half) * math.sin(self.tc)
        self.ua, self.ub = math.sin(self.tc), -math.cos(self.tc)
        self.n = sdir(-math.cos(self.tc), -math.sin(self.tc))
        self.ang = math.atan2(sdir(self.ua, self.ub)[1], sdir(self.ua, self.ub)[0])

    def at(self, u, dd):
        return site(self.oa + u * self.ua + dd * math.cos(self.tc), self.ob + u * self.ub + dd * math.sin(self.tc))

    def block(self, role, u0, u1, d0, d1, z0, z1):
        K.turned_box(role, *self.at((u0 + u1) / 2, (d0 + d1) / 2), u1 - u0, d1 - d0, z0, z1, self.ang)

    def relief(self, role, dd, out_, prof, back=0.1):
        """A shape on the face d' back from the chord, standing `out_` metres proud, `back` into the rock."""
        K.relief(role, *self.at(0.0, dd), *self.n, -back, out_, prof)


for kind, t0, t1 in CUTS:                                           # each cave's mouth: its sides, roof, floor and back wall
    f = Face(t0, t1)
    J = [j for j, t in enumerate(COLS) if t0 - 1e-9 <= t <= t1 + 1e-9]
    for zlo, zhi, dv in HOLES[kind]:
        Ks = [k for k, z in enumerate(ROWS) if zlo - 1e-6 <= z <= zhi + 1e-6]
        B = {(j, k): bm.verts.new(PL.p(*f.at(R * math.sin(f.tc - COLS[j]), dv), ROWS[k])) for j in J for k in Ks}
        mid = PL.p(*f.at(0.0, dv / 2), (zlo + zhi) / 2)
        quads = [(V[j][k], V[j][k + 1], B[j, k + 1], B[j, k]) for j in (J[0], J[-1]) for k in Ks[:-1]]
        quads += [(V[j][Ks[-1]], V[j + 1][Ks[-1]], B[j + 1, Ks[-1]], B[j, Ks[-1]]) for j in J[:-1]]
        if zlo > ZB:
            quads += [(V[j][Ks[0]], V[j + 1][Ks[0]], B[j + 1, Ks[0]], B[j, Ks[0]]) for j in J[:-1]]
        quads += [(B[j, k], B[j + 1, k], B[j + 1, k + 1], B[j, k + 1]) for j in J[:-1] for k in Ks[:-1]]
        for quad in quads:
            rock_face(list(quad), mid - sum((v.co for v in quad), Vector()) / 4, 1)

me = bpy.data.meshes.new('ajCliff')
bm.to_mesh(me)
bm.free()
me.materials.append(M['ajRock'])
me.materials.append(M['ajCut'])
me.materials.append(M['ajGrass'])
me.set_sharp_from_angle(angle=math.radians(35))
bpy.context.scene.collection.objects.link(bpy.data.objects.new('ajCliff', me))


# ------------------------------------------------------------------ the caves' fronts
def horseshoe(w, h, out_=0.0, n=16):
    """The prayer hall's window: a horseshoe arch with a keeled top on short upright legs, its foot at 0
    (grown by `out_` all round)."""
    r = w / 2 + out_
    yc = h - 1.15 * w / 2
    pts = [(0.643 * r, -out_)]
    for k in range(n + 1):
        t = math.radians(-50 + 280 * k / n)
        keel = 0.18 * r * max(0.0, math.sin(t)) ** 6
        pts.append((r * math.cos(t), yc + r * math.sin(t) + keel))
    return pts + [(-0.643 * r, -out_)]


def frame_band(w, h, band):
    """The carved band round a horseshoe window, as one outline open at the foot."""
    outer = horseshoe(w, h, band)
    inner = horseshoe(w, h)
    return outer[1:-1] + list(reversed(inner[1:-1]))


NAMES = itertools.count()


def pillars(f, u0, u1, n, dd, z0, z1, size=0.75):
    """A row of carved pillars: square base, shaft, cushion and bracket capital."""
    arm = min(size * 0.9, (u1 - u0) / n / 2 - 0.06)
    for k in range(n):
        u = u0 + (u1 - u0) * (k + 0.5) / n
        x, y = f.at(u, dd)
        f.block('carve', u - size / 2, u + size / 2, dd - size / 2, dd + size / 2, z0 - 0.2, z0 + 1.1)
        j = next(NAMES)
        cylinder(f'ajShaft{j}', M['ajCarve'], 0.3 * size * S, (z1 - z0 - 2.0) * S, PL.p(x, y, z0 + 1.05), segs=8)
        lathe(f'ajCushion{j}', M['ajCarve'], [(0.3 * size * S, 0.0), (0.5 * size * S, 0.25 * S), (0.42 * size * S, 0.55 * S)], PL.p(x, y, z1 - 0.95), segs=16)
        f.block('carve', u - size * 0.55, u + size * 0.55, dd - size * 0.45, dd + size * 0.45, z1 - 0.45, z1 + 0.05)
        f.block('carve', u - arm, u + arm, dd - size * 0.28, dd + size * 0.28, z1 - 0.22, z1 + 0.02)


def veranda(f, hw, z0, hc, dv):
    """A monastery's veranda: the hall's dark doorway and windows in its back wall, pillars across its
    mouth, the carved beam and the frieze of little horseshoe arches over it."""
    f.block('carve', -hw + 0.2, hw - 0.2, -0.05, dv + 0.1, z0 - 0.15, z0 + 0.25)
    f.relief('shade', dv, 0.12, [(-0.85, z0), (0.85, z0), (0.85, z0 + 2.7), (-0.85, z0 + 2.7)])
    f.relief('carve', dv, 0.08, [(-1.25, z0), (1.25, z0), (1.25, z0 + 3.1), (-1.25, z0 + 3.1)])
    for s in (-1, 1):
        f.relief('shade', dv, 0.12, [(s * hw * 0.55 - 0.5, z0 + 1.0), (s * hw * 0.55 + 0.5, z0 + 1.0), (s * hw * 0.55 + 0.5, z0 + 2.4), (s * hw * 0.55 - 0.5, z0 + 2.4)])
        f.relief('carve', dv, 0.08, [(s * hw * 0.55 - 0.75, z0 + 0.8), (s * hw * 0.55 + 0.75, z0 + 0.8), (s * hw * 0.55 + 0.75, z0 + 2.65), (s * hw * 0.55 - 0.75, z0 + 2.65)])
    n = max(4, round(2 * hw / 1.45))
    pillars(f, -hw + 0.35, hw - 0.35, n, 0.55, z0 + 0.25, z0 + hc)
    f.relief('carve', 0.0, 0.2, [(-hw, z0 + hc - 0.05), (hw, z0 + hc - 0.05), (hw, z0 + hc + 0.7), (-hw, z0 + hc + 0.7)], 0.45)
    f.relief('carve', 0.0, 0.32, [(-hw - 0.2, z0 + hc + 0.7), (hw + 0.2, z0 + hc + 0.7), (hw + 0.2, z0 + hc + 0.95), (-hw - 0.2, z0 + hc + 0.95)], 0.45)
    m = max(3, round(2 * hw / 1.2))
    for k in range(m):
        u = -hw + 2 * hw * (k + 0.5) / m
        f.relief('carve', 0.0, 0.24, [(u + x, z0 + hc + 1.0 + y) for x, y in horseshoe(0.75, 0.95, 0.12)], 0.45)
        f.relief('shade', 0.0, 0.27, [(u + x, z0 + hc + 1.05 + y) for x, y in horseshoe(0.5, 0.75)], 0.45)


def chaitya(f, z0, dv):
    """A prayer hall's facade in its forecourt: the great horseshoe window in its carved frame, the
    pillared porch before the door, carved panels and niches each side."""
    hw = f.width / 2
    f.block('carve', -hw + 0.2, hw - 0.2, -0.05, dv + 0.1, z0 - 0.15, z0 + 0.25)
    zw = z0 + 5.3
    f.relief('shade', dv, 0.12, [(x, zw + y) for x, y in horseshoe(3.6, 4.6)])
    f.relief('carve', dv, 0.35, [(x, zw + y) for x, y in frame_band(3.6, 4.6, 0.45)])
    f.relief('carve', dv, 0.2, [(x, zw + y) for x, y in frame_band(3.6, 4.6, 0.85)])
    for k in range(1, 6):
        u = -1.8 + 3.6 * k / 6
        f.relief('carve', dv, 0.2, [(u - 0.06, zw), (u + 0.06, zw), (u + 0.06, zw + 3.2 - 0.6 * abs(u)), (u - 0.06, zw + 3.2 - 0.6 * abs(u))])
    f.relief('shade', dv, 0.12, [(-0.8, z0 + 0.25), (0.8, z0 + 0.25), (0.8, z0 + 3.2), (-0.8, z0 + 3.2)])
    f.relief('carve', dv, 0.08, [(-1.2, z0 + 0.25), (1.2, z0 + 0.25), (1.2, z0 + 3.6), (-1.2, z0 + 3.6)])
    pillars(f, -2.0, 2.0, 4, dv - 1.6, z0 + 0.25, z0 + 4.3, 0.65)
    f.block('carve', -2.4, 2.4, dv - 2.2, dv + 0.05, z0 + 4.3, z0 + 4.95)
    f.block('carve', -2.6, 2.6, dv - 2.4, dv + 0.05, z0 + 4.95, z0 + 5.15)
    for s in (-1, 1):
        f.relief('carve', dv, 0.25, [(s * 2.75, z0 + 0.25), (s * 3.1, z0 + 0.25), (s * 3.1, z0 + 11.3), (s * 2.75, z0 + 11.3)])
        uc = s * 3.6
        for zc in (z0 + 1.2, z0 + 4.6, z0 + 7.9):
            f.relief('carve', dv, 0.1, [(uc - 0.4, zc), (uc + 0.4, zc), (uc + 0.4, zc + 2.3), (uc - 0.4, zc + 2.3)])
            f.relief('shade', dv, 0.14, [(uc - 0.25, zc + 0.2), (uc + 0.25, zc + 0.2), (uc + 0.25, zc + 1.7), (uc - 0.25, zc + 1.7)])
            f.relief('carve', dv, 0.18, [(uc + x, zc + 1.75 + y) for x, y in horseshoe(0.6, 0.45, 0.07, 10)])
    f.relief('carve', dv, 0.3, [(-hw + 0.2, z0 + 11.3), (hw - 0.2, z0 + 11.3), (hw - 0.2, z0 + 11.85), (-hw + 0.2, z0 + 11.85)])


for kind, t0, t1 in CUTS:
    f = Face(t0, t1)
    for zlo, zhi, dv in HOLES[kind]:
        z0 = max(zlo, ZW)
        if kind == 'chaitya':
            chaitya(f, z0, dv)
        else:
            veranda(f, f.width / 2 - 0.45, z0, zhi - z0, dv)

# ------------------------------------------------------------------ the walkway's wall and parapet, its end walls, and its stairs down the bank beside the wall
STAIRS = ((47.0, -1), (133.0, 1))                                   # where each flight leaves the walkway, and which way round it runs down
DS = R - 4.45                                                       # the flights' middle line, on the bank in front of the wall
cuts = sorted((math.radians(t) - 0.8 / (R - 3.4), math.radians(t) + 0.8 / (R - 3.4)) for t, _ in STAIRS)
edges = [math.radians(TH0 - 1.5)] + [e for c in cuts for e in c] + [math.radians(TH1 + 1.5)]
for t0, t1 in zip(edges[::2], edges[1::2]):
    n = max(3, int((t1 - t0) * R / 0.5))
    ths = [t0 + (t1 - t0) * k / n for k in range(n + 1)]
    pts = [site((R - 3.15) * math.cos(t), CB + (R - 3.15) * math.sin(t)) for t in ths]
    pts += [site((R - 3.65) * math.cos(t), CB + (R - 3.65) * math.sin(t)) for t in reversed(ths)]
    K.solid('wall', pts, ZW - 2.6, ZW + 0.85)
for t in (TH0 - 1.5, TH1 + 1.5):
    f = Face(math.radians(t) - 0.25 / R, math.radians(t) + 0.25 / R)
    K.turned_box('wall', *site((R - 1.6) * math.cos(math.radians(t)), CB + (R - 1.6) * math.sin(math.radians(t))), 0.5, 4.2, ZW - 2.6, ZW + 0.9, f.ang)
for t, way in STAIRS:
    tr = math.radians(t)
    rx, ry = sdir(math.cos(tr), math.sin(tr))
    mid = (DS - 0.7 + R - 3.0) / 2
    front = ground_z((DS - 0.7) * math.cos(tr), CB + (DS - 0.7) * math.sin(tr))
    K.turned_box('pave', *site(mid * math.cos(tr), CB + mid * math.sin(tr)), R - 3.0 - DS + 0.7, 1.5, front - 0.6, ZW + 0.02, math.atan2(ry, rx))
    k = 0
    while True:
        tk = tr + way * (0.75 + 0.28 * (k + 0.5)) / DS
        top = ZW + 0.02 - 0.25 * (k + 1)
        a, b = DS * math.cos(tk), CB + DS * math.sin(tk)
        g = ground_z(a, b)
        if top < g + 0.12:
            break
        tx, ty = sdir(-math.sin(tk), math.cos(tk))
        K.turned_box('pave', *site(a, b), 0.28, 1.4, g - 0.6, top, math.atan2(ty, tx))
        ao, bo = (DS - 0.8) * math.cos(tk), CB + (DS - 0.8) * math.sin(tk)
        K.turned_box('wall', *site(ao, bo), 0.28, 0.2, ground_z(ao, bo) - 0.5, top + 0.55, math.atan2(ty, tx))
        k += 1


def near_stairs(a, b):
    d, deg = polar(a, b)
    return abs(d - DS) < 1.6 and any(min(t, t + way * 20.0) - 2.0 < deg < max(t, t + way * 20.0) + 2.0 for t, way in STAIRS)


# ------------------------------------------------------------------ the river's water, running off the tile at its edge
def inside(line):
    """The part of a line within the ground's edge, from where it crosses in to where it crosses out."""
    def cross(p, q):
        lo, hi = 0.0, 1.0
        for _ in range(30):
            mid_ = (lo + hi) / 2
            m = (p[0] + (q[0] - p[0]) * mid_, p[1] + (q[1] - p[1]) * mid_)
            if math.hypot(*m) > WR:
                lo = mid_
            else:
                hi = mid_
        return m

    idx = [k for k, p in enumerate(line) if math.hypot(*p) < WR]
    i, j = idx[0], idx[-1]
    return [cross(line[i - 1], line[i])] + line[i:j + 1] + [cross(line[j + 1], line[j])]


def rim_arc(p, q):
    """Points along the ground's edge between p and q (both on it), leaving them out."""
    f0 = math.atan2(p[1], p[0])
    df = (math.atan2(q[1], q[0]) - f0 + math.pi) % (2 * math.pi) - math.pi
    n = max(2, int(abs(df) * WR / 0.4))
    return [(WR * math.cos(f0 + df * k / n), WR * math.sin(f0 + df * k / n)) for k in range(1, n)]


outer = inside([(a + 2.3 * na, b + 2.3 * nb) for (a, b), (na, nb) in zip(LINE, NORM)])
inner = inside([(a - 2.3 * na, b - 2.3 * nb) for (a, b), (na, nb) in zip(LINE, NORM)])
K.solid('water', [site(a, b) for a, b in outer + rim_arc(outer[-1], inner[-1]) + inner[::-1] + rim_arc(inner[0], outer[0])], ZV - 1.3, ZV - 0.5)

# ------------------------------------------------------------------ boulders and scrub along the river, the spur, trees on the plateau, visitors
rocks = []
for (a, b), (na, nb) in zip(LINE[::2], NORM[::2]):
    q = rng.choice((-1.0, 1.0)) * rng.uniform(1.3, 2.8)
    slide = rng.uniform(-0.6, 0.6)
    pa, pb = a + q * na - slide * nb, b + q * nb + slide * na
    r = rng.uniform(0.35, 0.9)
    if math.hypot(pa, pb) < WR - 1.0 and not near_stairs(pa, pb) and rng.random() < 0.6:
        rocks.append((PL.p(*site(pa, pb), max(ground_z(pa, pb) + 0.2 * r, ZV - 0.5 - 0.25 * r)), r * S, 0.7))
for a, b, r in ((-4.2, -8.0, 0.9), (3.6, -12.0, 0.8), (-1.6, -18.8, 1.0), (14.6, -11.6, 1.1), (-14.8, -11.2, 1.2), (11.6, -15.6, 0.9), (-11.8, -15.4, 0.8),
                (13.8, -7.6, 0.8), (-13.6, -7.9, 0.9)):
    rocks.append((PL.p(*site(a, b), ground_z(a, b) + 0.2 * r), r * S, 0.65))
blob_cloud('ajBoulders', M['ajBoulder'], rocks, subdivisions=2)


def plant(name, a, b, h, r, mat):
    """A tree or bush, made a little smaller to keep its crown inside the tile, or left out."""
    fit = (PL.reach - 0.2 - math.hypot(a, b)) / 1.25
    if fit < 0.75 * r:
        return
    x, y = site(a, b)
    tree(name, *PL.xy(x, y), h=h * S, r=min(r, fit) * S, mat=mat, z=PL.p(x, y, height_m(x, y)).z)


for k, ((a, b), (na, nb)) in enumerate(zip(LINE[1::3], NORM[1::3])):
    q = rng.choice((-1.0, 1.0)) * rng.uniform(3.0, 3.7)
    pa, pb = a + q * na, b + q * nb
    if math.hypot(pa, pb) < WR - 1.6 and not near_stairs(pa, pb) and rng.random() < 0.7:
        plant(f'ajBush{k}', pa, pb, rng.uniform(1.2, 1.7), rng.uniform(0.8, 1.1), 'ajBush')
for k, (a, b, h, r) in enumerate(((13.4, -13.6, 2.4, 1.2), (15.2, -9.6, 2.8, 1.3), (-13.6, -13.2, 2.6, 1.3), (-15.4, -9.4, 2.8, 1.3), (1.8, -9.2, 1.8, 1.0),
                                  (-4.4, -17.2, 2.0, 1.1))):
    plant(f'ajScrub{k}', a, b, h, r, 'ajBush')
plant('ajSpur0', -2.5, -13.5, 4.6, 1.9, 'ajTree2')
plant('ajSpur1', 3.0, -16.4, 4.2, 1.7, 'ajTree')
for k in range(18):                                                 # the band of trees along the plateau above the caves
    deg = 42.0 + 96.0 * k / 17 + rng.uniform(-2.0, 2.0)
    dd = R + 2.4 + recess(deg) + rng.uniform(0.4, 2.0)
    a, b = dd * math.cos(math.radians(deg)), CB + dd * math.sin(math.radians(deg))
    if rng.random() > 0.15 and math.hypot(a, b) < PL.reach - 4.5:
        plant(f'ajTree{k}', a, b, rng.uniform(5.0, 6.5), rng.uniform(1.9, 2.3), ('ajTree', 'ajTree2')[k % 2])
walk = []
for t in (41.0, 55.0, 67.0, 79.0, 95.0, 108.0, 121.0, 139.0):
    dd = R - 1.6 + rng.uniform(-0.5, 0.5)
    walk.append((*site(dd * math.cos(math.radians(t)), CB + dd * math.sin(math.radians(t))), ZW))
walk += [(*site(a, b), ground_z(a, b)) for a, b in ((-1.0, -11.6), (2.2, -14.8))]
K.people(walk, PL.people_scale(), seed=184427)
K.build({'carve': M['ajCarve'], 'shade': M['ajShade'], 'pave': M['ajPave'], 'wall': M['ajWall'], 'water': M['ajWater']})
render('ajanta')

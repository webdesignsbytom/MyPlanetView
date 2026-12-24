# The Dazu Rock Carvings in the high-quality look (hq.py, parts.py), laid out in metres: a short, low
# stretch of Baodingshan's Great Buddha Bend, the sandstone cliff curving round like a bowl and cut square
# at both ends like a museum model: warm grey-buff stone in faint wavering beds, damp low down, moss
# streaking from the top, an overhang along the top sheltering the carvings, scrub and trees above. Along
# its face, right to left: the Wheel of Rebirth in faded paint, gripped in the hands and teeth of the demon
# of impermanence, carved in high relief in the same stone, on a flat panel cut in the rock; the great
# reclining Buddha in weathered stone, his face softly tinted, only his head and the upper part of his body
# showing, the rest passing into the rock, his disciples rising half-length from the ground before him
# and heavenly beings on clouds above; the thousand-armed Guanyin, gilded, her fan of hands filling the
# back of a pavilion with turned-up eaves, an incense burner before its steps. A paved walk with a
# balustrade before the carvings rings a lawn and a lotus pool, the path in from the front. Visitors at
# real size. The bend is far shorter than its 500 m and the carvings closer together; the robes' red is
# left out.
# Run: blender -b --factory-startup -P dazu.py -- dazu-1024.png 1024 dazu.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(651278)
PL = Plan(0.062, origin=(0.0, 0.0))
S = PL.S


# ------------------------------------------------------------------ the plan
CX, CY = 0.0, -8.0                               # the bend's middle
RI, RO, ZC = 15.5, 20.5, 12.5                     # the cliff face's radius, its back's, its height
A0, A1 = -8.0, 178.0                              # the cliff runs from A0 to A1 degrees round
RP, RL, RW = 4.6, 6.4, 9.6                        # the pool's radius, the lawn's, the walk's
CAM = (-0.21, -0.98)                              # towards the viewer, before the turn at the end


def sandstone(name, shades, moss=True, bed=0.9):
    """Dazu's sandstone: warm grey-buff in wavering horizontal beds, darker where damp (low down and in
    patches) and, with moss, green streaks running down from the top edge."""
    mat = material(name, shades[0], 0.95)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(obj, sep.inputs['Vector'])

    def noise(scale, squash, detail=6.0):
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1.0, 1.0, squash)
        l.new(obj, mp.inputs['Vector'])
        tex = n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = scale
        tex.inputs['Detail'].default_value = detail
        l.new(mp.outputs['Vector'], tex.inputs['Vector'])
        return tex.outputs['Fac']

    def span(value, a, b):
        mr = n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = a, b
        l.new(value, mr.inputs['Value'])
        return mr.outputs['Result']

    def mix(fac, a, b):
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        l.new(fac, mx.inputs['Factor'])
        for sock, v in ((mx.inputs[6], a), (mx.inputs[7], b)):
            if isinstance(v, str):
                sock.default_value = lin(v)
            else:
                l.new(v, sock)
        return mx.outputs[2]

    wave = n.new('ShaderNodeTexWave')
    wave.wave_type, wave.bands_direction = 'BANDS', 'Z'
    wave.inputs['Scale'].default_value = 2 * math.pi / (20 * bed * S)
    wave.inputs['Distortion'].default_value = 1.4
    wave.inputs['Detail'].default_value = 2.0
    wave.inputs['Detail Scale'].default_value = 0.6
    l.new(obj, wave.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.15, lin(shades[1])
    els[1].position, els[1].color = 0.85, lin(shades[2])
    els.new(0.5).color = lin(shades[0])
    l.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    col = mix(span(noise(1.0 / (6.0 * S), 1.0), 0.35, 0.65), ramp.outputs['Color'], shades[0])   # the beds fade in and out
    col = mix(span(noise(1.0 / (3.0 * S), 1.0), 0.45, 0.75), col, shades[3])
    low = span(sep.outputs['Z'], G + 3.5 * S, G)                       # damp near the ground
    blot = span(noise(1.0 / (2.2 * S), 0.6), 0.58, 0.78)
    damp = n.new('ShaderNodeMath')
    damp.operation = 'MAXIMUM'
    l.new(low, damp.inputs[0])
    l.new(blot, damp.inputs[1])
    weak = n.new('ShaderNodeMath')
    weak.operation = 'MULTIPLY'
    weak.inputs[1].default_value = 0.55
    l.new(damp.outputs[0], weak.inputs[0])
    col = mix(weak.outputs[0], col, '#706452')
    if moss:
        top = span(sep.outputs['Z'], G + (ZC - 6.0) * S, G + ZC * S)
        streak = noise(1.0 / (0.9 * S), 0.12, 3.0)
        both = n.new('ShaderNodeMath')
        both.operation = 'MULTIPLY'
        l.new(top, both.inputs[0])
        l.new(streak, both.inputs[1])
        col = mix(span(both.outputs[0], 0.35, 0.6), col, '#5f7440')
    l.new(col, bsdf.inputs['Base Color'])
    height = n.new('ShaderNodeMath')
    height.operation = 'ADD'
    l.new(wave.outputs['Fac'], height.inputs[0])
    l.new(noise(600.0, 1.0, 10.0), height.inputs[1])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.45
    bump.inputs['Distance'].default_value = 0.002
    l.new(height.outputs[0], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


MATS = {
    'cliff': sandstone('dzCliff', ['#9f8b70', '#98846a', '#a79378', '#8e7b63']),
    'soil': material('dzSoil', '#6f8a45', 0.95, vary='#7a8a52', vary_scale=40, bump=0.5, bump_scale=300),
    'scrub': material('dzScrub', '#4f7a3a', 0.9, vary='#5b8644', vary_scale=14),
    'stone': material('dzStone', '#c4b69b', 0.9, vary='#b8aa8f', vary_scale=60, bump=0.4, bump_scale=400),
    'relief': sandstone('dzRelief', ['#c0b298', '#bbad93', '#c4b69c', '#b1a38a'], moss=False),
    'face': sandstone('dzFace', ['#c0ab8e', '#bba68a', '#c4af92', '#b19e84'], moss=False),
    'groove': material('dzGroove', '#76695a', 0.95),
    'carve': material('dzCarve', '#d2bb95', 0.9, vary='#c6ae89', vary_scale=60, bump=0.4, bump_scale=400),
    'ochre': material('dzOchre', '#c39a50', 0.85, vary='#b68e49', vary_scale=60),
    'sage': material('dzSage', '#7f9a70', 0.85, vary='#768f68', vary_scale=60),
    'slate': material('dzSlate', '#62809e', 0.85, vary='#5b7794', vary_scale=60),
    'umber': material('dzUmber', '#7b5f47', 0.85, vary='#735842', vary_scale=60),
    'cream': material('dzCream', '#ddd2b6', 0.85, vary='#d2c6a9', vary_scale=60),
    'hair': material('dzHair', '#636b70', 0.9, vary='#6f736f', vary_scale=60),
    'gold': material('dzGold', '#dcae4a', 0.35, vary='#cc9e3e', vary_scale=80, metallic=0.7),
    'goldDark': material('dzGoldDark', '#a9822f', 0.5, metallic=0.5),
    'bronze': material('dzBronze', '#5d5a4c', 0.5, metallic=0.6),
    'demon': sandstone('dzDemon', ['#b0a68e', '#aba189', '#b5ab93', '#a1977f'], moss=False),
    'fOchre': material('dzFadedOchre', '#b7a27a', 0.9, vary='#ad9873', vary_scale=60),
    'fSlate': material('dzFadedSlate', '#8a96a0', 0.9, vary='#828e98', vary_scale=60),
    'fSage': material('dzFadedSage', '#9ca58e', 0.9, vary='#949d86', vary_scale=60),
    'fCream': material('dzFadedCream', '#cdc3ac', 0.9, vary='#c4baa3', vary_scale=60),
    'fGold': material('dzFadedGold', '#bba06a', 0.7),
    'wood': material('dzWood', '#5f4636', 0.8, vary='#553e30', vary_scale=60),
    'roof': material('dzRoof', '#56605a', 0.7, vary='#4e5853', vary_scale=90),
    'pave': material('dzPave', '#b9ad96', 0.9, vary='#ada18a', vary_scale=60, bump=0.3, bump_scale=400),
    'rail': material('dzRail', '#cfc4ad', 0.7),
    'water': material('dzWater', '#557f7a', 0.06, vary='#5f8a84', vary_scale=5, coat=0.7),
    'leaf': material('dzLeaf', '#5f8a45', 0.6, vary='#6a9450', vary_scale=40),
    'flower': material('dzFlower', '#efe8da', 0.6),
    'hedge': material('dzHedge', '#56803f', 0.9, vary='#62894a', vary_scale=14),
}
M['dzGrass'] = material('dzGrass', '#7d9a50', 0.95, vary='#86a157', vary_scale=40, bump=0.4, bump_scale=300)
M['dzPath'] = material('dzPath', '#c2b498', 0.9, vary='#b7a98d', vary_scale=60, bump=0.3, bump_scale=400)
M['dzGravel'] = material('dzGravel', '#ab9c80', 0.95, vary='#a09276', vary_scale=90, bump=0.6, bump_scale=800)
M['dzPond'] = material('dzPond', '#5f604c', 0.95)

def at(r, a):
    """The point r metres from the bend's middle at a degrees."""
    return CX + r * math.cos(math.radians(a)), CY + r * math.sin(math.radians(a))


def inward(a):
    return -math.cos(math.radians(a)), -math.sin(math.radians(a))


def toward(a):
    """Halfway between facing the bend's middle from a degrees and facing the viewer."""
    x, y = inward(a)
    x, y = x + CAM[0], y + CAM[1]
    return x / math.hypot(x, y), y / math.hypot(x, y)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def polar(X, Y):
    return math.hypot(X - CX, Y - CY), math.degrees(math.atan2(Y - CY, X - CX)) % 360.0


def H(X, Y):
    return min(0.0, max(-1.0, (math.hypot(X - CX, Y - CY) - RP - 0.3) / 0.5))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    rc, a = polar(X, Y)
    if rc < RP:
        return 3
    if rc < RL:
        return 0
    if rc < RW or (abs(X - CX) < 1.8 and Y < CY):
        return 1
    if rc < RI + 0.6 and (a - A0 + 2.0) % 360.0 < A1 - A0 + 4.0:
        return 2
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['dzGrass'], M['dzPath'], M['dzGravel'], M['dzPond']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def placed(x, y, n, build, press=None):
    """Builds build(kit) in a frame at the origin facing -y, then sets it at (x, y) facing n. press is
    (build, depth): more parts, their depth out from the face squeezed to `depth` of it, a low relief."""
    m = Matrix.Translation(Vector((*PL.xy(x, y), 0.0))) @ Matrix.Rotation(math.atan2(n[1], n[0]) + math.pi / 2, 4, 'Z')
    for fn, depth in [(build, 1.0)] + ([press] if press else []):
        before = set(bpy.data.objects)
        kit = Kit(PL)
        fn(kit)
        kit.build(MATS)
        squeeze = m @ Matrix.Diagonal((1.0, depth, 1.0, 1.0))
        for ob in set(bpy.data.objects) - before:
            ob.matrix_world = squeeze @ ob.matrix_world


def panel(k, w, depth, ledge=True):
    """A flat face cut back into the rock, w metres either side, its back `depth` into the cliff, with
    its share of the overhang along the top unless a roof shelters it."""
    k.box('cliff', -w, 0.0, w, depth, -0.5, ZC)
    if ledge:
        k.box('cliff', -w, -1.0, w, 0.3, ZC - 0.95, ZC + 0.25)
    k.box('soil', 0.25 - w, 0.25, w - 0.25, depth - 0.25, ZC - 0.1, ZC + 0.3)
    for s in (-1, 1):
        k.blob('scrub', s * (w - 1.2), 1.4, ZC + 0.5, 0.9, 0.6)


def turned(x, y, z, a):
    """A frame at (x, y, z) whose x axis points away from the bend's middle at a degrees."""
    return Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z')


def face_r(a):
    """The cliff face's radius at a degrees: a little uneven."""
    return RI + 0.16 * math.sin(math.radians(a) * 11.0) + 0.1 * math.sin(math.radians(a) * 37.0 + 1.3)


def arc(r, a0, a1, step=2.0):
    n = max(2, int(abs(a1 - a0) / step))
    return [at(r, a0 + (a1 - a0) * k / n) for k in range(n + 1)]


# ------------------------------------------------------------------ the cliff, cut square; soil, scrub and trees on top
n_face = int((A1 - A0) / 1.5)
FACE = [at(face_r(A1 + (A0 - A1) * k / n_face), A1 + (A0 - A1) * k / n_face) for k in range(n_face + 1)]
CLIFF = arc(RO, A0, A1) + FACE
K.solid('cliff', CLIFF, -0.5, ZC)
K.solid('soil', offset_outline(CLIFF, -0.25), ZC - 0.1, ZC + 0.35)
for _ in range(70):
    r, a = rng.uniform(RI + 0.6, RO - 0.7), rng.uniform(A0 + 1.5, A1 - 1.5)
    K.blob('scrub', *at(r, a), ZC + 0.5, rng.uniform(0.6, 1.2), 0.6)
GAP = (117.0, 159.0)                               # where the pavilion's own roof shelters the face
for b0, b1 in ((A0, GAP[0]), (GAP[1], A1)):        # the overhang sheltering the carvings
    m = int((b1 - b0) / 1.5)
    over = [at(face_r(a) - 1.0 - 0.2 * math.sin(math.radians(a) * 23.0), a) for a in [b1 + (b0 - b1) * k / m for k in range(m + 1)]]
    K.solid('cliff', arc(RI + 0.4, b0, b1) + over, ZC - 1.0, ZC + 0.2)
    K.solid('soil', arc(RI + 0.25, b0 + 0.3, b1 - 0.3) + offset_outline(over, -0.25)[1:-1], ZC + 0.1, ZC + 0.42)
for k in range(46):                               # moss and ferns along its lip
    a = A0 + 2.0 + (A1 - A0 - 4.0) * (k + rng.uniform(0.2, 0.8)) / 46
    if GAP[0] < a < GAP[1]:
        continue
    x, y = at(face_r(a) - 0.95, a)
    K.blob('scrub', x, y, ZC + 0.35, rng.uniform(0.35, 0.55), 0.7)


def leafy(x, y, z, h, r):
    """A broad tree: a trunk and a crown of four lumps."""
    lathe(f'dzTrunk{x:.0f}{y:.0f}', MATS['wood'], [(0.0, 0.0), (0.3 * S, 0.0), (0.2 * S, (h - r) * S), (0.0, (h - r) * S)], PL.p(x, y, z - 0.2), segs=8)
    blob_cloud(f'dzCrown{x:.0f}{y:.0f}', MATS['scrub'], [(PL.p(x + dx * r, y + dy * r, z + h - r * (0.5 - dz)), rr * r * S, 0.75)
                                                         for dx, dy, dz, rr in ((0.0, 0.0, 0.2, 0.8), (0.45, 0.2, 0.0, 0.62), (-0.4, 0.25, 0.05, 0.6), (0.1, -0.35, 0.0, 0.55))],
               subdivisions=3)


for a, h, rr in ((18.0, 5.0, 2.0), (48.0, 6.0, 2.3), (82.0, 6.5, 2.4), (114.0, 5.5, 2.2), (146.0, 5.0, 2.0)):
    leafy(*at(18.2, a), ZC + 0.35, h, rr)
HEDGE = []
for x, y in ((-12.0, -15.5), (-8.5, -19.5), (12.0, -15.5), (8.5, -19.5)):    # low shrubs before the walk
    for _ in range(6):
        HEDGE.append((PL.p(x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.0, 1.0), 0.3), rng.uniform(0.6, 0.9) * S, 0.65))
    for _ in range(4):
        K.blob('flower', x + rng.uniform(-1.5, 1.5), y + rng.uniform(-0.9, 0.9), 0.75, 0.22, 0.8)

# ------------------------------------------------------------------ the walk's balustrade, the lotus pool, the hedges, the lanterns
for k in range(27):                               # the balustrade between the walk and the carvings
    (xa, ya), (xb, yb) = at(RW, 12.0 + 4.0 * k), at(RW, 16.0 + 4.0 * k)
    K.box('rail', xa - 0.16, ya - 0.16, xa + 0.16, ya + 0.16, -0.2, 1.1)
    K.blob('rail', xa, ya, 1.2, 0.17, 1.0)
    K.turned_box('rail', (xa + xb) / 2, (ya + yb) / 2, math.hypot(xb - xa, yb - ya), 0.16, 0.8, 0.98, math.atan2(yb - ya, xb - xa))
    K.turned_box('rail', (xa + xb) / 2, (ya + yb) / 2, math.hypot(xb - xa, yb - ya), 0.12, 0.15, 0.3, math.atan2(yb - ya, xb - xa))
K.band('pave', arc(RP, 0.0, 360.0, 6.0)[:-1], -1.2, 0.18, 0.45)
K.solid('water', arc(RP + 0.1, 0.0, 360.0, 6.0)[:-1], -1.2, -0.2)
for i, (r, a) in enumerate([(0.8, 40.0), (1.0, 200.0)] + [(2.1, 25.0 + 45.0 * k) for k in range(8)] + [(3.4, 10.0 + 30.0 * k) for k in range(12)]):
    if rng.random() < 0.75:                       # the lotus leaves, apart, each at its own height
        x, y = at(r + rng.uniform(-0.25, 0.25), a + rng.uniform(-6.0, 6.0))
        rr = rng.uniform(0.35, 0.5)
        K.solid('leaf', [(x + rr * math.cos(t * math.pi / 4), y + rr * math.sin(t * math.pi / 4)) for t in range(8)], -0.22, -0.16 + 0.004 * i)
        if rng.random() < 0.35:
            K.blob('flower', x + 0.05, y, 0.0, 0.2, 0.8)
for a0, a1 in ((168.0, 262.0), (278.0, 372.0)):    # low hedges round the front of the walk
    for k in range(int((a1 - a0) / 3.0)):
        HEDGE.append((PL.p(*at(RW + 0.7, a0 + 3.0 * k + rng.uniform(-0.6, 0.6)), 0.35), rng.uniform(0.55, 0.7) * S, 0.7))
blob_cloud('dzHedges', MATS['hedge'], HEDGE)
for r, a in ((RL - 0.5, 225.0), (RL - 0.5, 315.0), (RW + 0.9, 4.0), (RW + 0.9, 164.0)):    # stone lanterns
    x, y = at(r, a)
    K.box('stone', x - 0.35, y - 0.35, x + 0.35, y + 0.35, -0.2, 1.3)
    K.box('stone', x - 0.45, y - 0.45, x + 0.45, y + 0.45, 1.3, 1.5)
    K.box('stone', x - 0.3, y - 0.3, x + 0.3, y + 0.3, 1.5, 2.0)
    K.hip('roof', x - 0.4, y - 0.4, x + 0.4, y + 0.4, 2.0, 0.5, over=0.15)

# ------------------------------------------------------------------ the reclining Buddha
BA0, BA1 = 36.0, 100.0                            # where his body runs, from in the rock to his shoulder


def body_at(a):
    """His body's cross-section at a degrees: the radius of its middle, its half depth, its height."""
    rb = 13.4 + 3.6 * max(0.0, (48.0 - a) / 10.0) ** 1.5
    t = max(0.0, min(1.0, (a - 50.0) / 42.0))
    w, h = 2.2 + 0.5 * t, 4.0 + 1.4 * t * t
    if a > 92.0:
        e = (1.0 - min(0.97, (a - 92.0) / 8.0) ** 2) ** 0.5
        return rb, w * e, h * e
    return rb, w, h


def body_pt(a, t, lift=0.0):
    """A point on his body at a degrees, t round its section (0 at the back, pi at the front)."""
    rb, w, h = body_at(a)
    return PL.p(*at(rb + (w + lift) * math.cos(t), a), (h + lift) * math.sin(t))


SECTION = [-0.12 + (math.pi + 0.24) * k / 18 for k in range(19)]
loft('dzBody', MATS['relief'], [[body_pt(BA0 + (BA1 - BA0) * j / 40, t) for t in SECTION] for j in range(41)])
for k in range(4):                                # his robe's folds, sweeping down from the shoulder
    a1 = 92.0 - 7.0 * k
    pts = [(a1 - (a1 - 44.0 + 3.0 * k) * u, 2.75 - 1.5 * u + 0.25 * math.sin(u * math.pi)) for u in [j / 12 for j in range(13)]]
    tube(f'dzFold{k}', MATS['relief'], [body_pt(a, t, 0.03) for a, t in pts if a > 44.0], (0.16 - 0.02 * k) * S)
tube('dzHem', MATS['relief'], [body_pt(a, 2.95 - 0.004 * (a - 50.0), 0.06) for a in range(48, 95, 3)], 0.22 * S)

HA, HL, HW, HD = 107.0, 5.6, 2.5, 2.2              # his head: where it lies, crown to chin, half width, depth
hx, hy = at(13.4, HA)
nx, ny = inward(HA)
HM = Matrix.Translation(PL.p(hx, hy, 2.6)) @ Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(-math.pi / 2, 4, 'Y')


def head_r(z):
    """The head's radius (before stretching) at z along it, crown at HL."""
    return max(0.0, 1.0 - (z / HL * 2.0 - 1.0) ** 2) ** 0.5


def head_pt(x, y, z):
    return HM @ Vector((x * S, y * S, (z - HL / 2) * S))


def face_y(x, z, out=0.04):
    """The face's surface at (x across it, z along it), a little proud."""
    r = max(0.05, head_r(z))
    return -HD * r * max(0.0, 1.0 - (x / (HW * r)) ** 2) ** 0.5 - out


def oval(z0, z1, grow=0.0, n=14):
    return [((head_r(z0 + (z1 - z0) * k / n) + grow) * S, (z0 + (z1 - z0) * k / n) * S) for k in range(n + 1)]


lathe('dzHead', MATS['face'], oval(0.0, HL), (0.0, 0.0, -HL / 2 * S), segs=32, matrix=HM, sx=HW, sy=HD, smooth=True)
lathe('dzHair', MATS['hair'], oval(0.73 * HL, HL, 0.05, 8), (0.0, 0.0, -HL / 2 * S), segs=32, matrix=HM, sx=HW, sy=HD, smooth=True)
lathe('dzTopknot', MATS['hair'], [(0.0, 0.0), (1.0 * S, 0.0), (0.95 * S, 0.45 * S), (0.5 * S, 0.8 * S), (0.0, 0.85 * S)], (0.0, 0.0, (HL / 2 - 0.15) * S), segs=20,
      matrix=HM, smooth=True)
curls = []                                        # the snail-shell curls of his hair
for j in range(4):
    z = 0.77 * HL + 0.055 * HL * j
    r = head_r(z) + 0.05
    for k in range(14 - 2 * j):
        f = math.pi * (1.05 + 0.9 * (k + 0.5 * (j % 2)) / (14 - 2 * j))
        curls.append((head_pt(HW * r * math.cos(f), HD * r * math.sin(f), z), 0.24 * S, 0.9))
blob_cloud('dzCurls', MATS['hair'], curls)
EX, EU = 0.36 * HW, 0.2 * HW                        # his eyes: how far from the middle, half their length
for s in (-1, 1):                                 # his closed eyes, lids and brows
    for name, mat, zf, dip, half, rad in (('Eye', 'groove', 0.57, 0.1, EU, 0.08), ('Lid', 'face', 0.6, 0.05, EU * 1.05, 0.12), ('Brow', 'face', 0.68, -0.14, EU * 1.25, 0.11)):
        z = zf * HL
        tube(f'dz{name}{s}', MATS[mat], [head_pt(s * EX + u * half, face_y(s * EX + u * half, z), z - dip * (1 - u * u)) for u in (-1.0, -0.5, 0.0, 0.5, 1.0)], rad * S)
tube('dzMouth', MATS['groove'], [head_pt(u * 0.2 * HW, face_y(u * 0.2 * HW, 0.28 * HL), 0.28 * HL + 0.06 * abs(u)) for u in (-1.0, -0.5, 0.0, 0.5, 1.0)], 0.07 * S)
tube('dzLip', MATS['face'], [head_pt(u * 0.16 * HW, face_y(u * 0.16 * HW, 0.25 * HL), 0.25 * HL) for u in (-1.0, 0.0, 1.0)], 0.1 * S)
blob_cloud('dzNose', MATS['face'], [(head_pt(0.0, face_y(0.0, 0.43 * HL, 0.0) - 0.14, 0.43 * HL), 0.42 * S, 1.6)], subdivisions=2)
blob_cloud('dzUrna', MATS['face'], [(head_pt(0.0, face_y(0.0, 0.69 * HL, 0.0), 0.69 * HL), 0.15 * S, 1.0)], subdivisions=2)
tube('dzEar', MATS['face'], [head_pt(HW - 0.05, -0.2, 0.67 * HL), head_pt(HW + 0.15, -0.35, 0.5 * HL), head_pt(HW + 0.12, -0.35, 0.3 * HL), head_pt(HW - 0.05, -0.3, 0.17 * HL)],
     0.34 * S)
tube('dzNeck', MATS['relief'], [head_pt(u, -0.3, -0.3) for u in (-2.0, 0.0, 2.0)], 1.1 * S)


# ------------------------------------------------------------------ his disciples rising before him, heavenly beings on clouds above
def bust(name, mat, x, y, z, a, h, sx=0.75):
    """A half-length figure h metres tall from z, facing the bend's middle: robe, hands, head."""
    m = turned(x, y, z, a)
    lathe(f'{name}Robe', MATS[mat], [(r * h * S, q * h * S) for r, q in ((0.0, 0.0), (0.3, 0.0), (0.31, 0.3), (0.28, 0.58), (0.26, 0.68), (0.11, 0.73), (0.0, 0.74))],
          (0.0, 0.0, 0.0), segs=20, matrix=m, sx=sx, smooth=True)
    lathe(f'{name}Head', MATS['carve'], [(r * h * S, q * h * S) for r, q in ((0.0, 0.0), (0.11, 0.01), (0.15, 0.11), (0.14, 0.22), (0.08, 0.3), (0.0, 0.32))],
          (0.0, 0.0, 0.68 * h * S), segs=16, matrix=m, smooth=True)
    blob_cloud(f'{name}Hands', MATS['carve'], [(m @ Vector((-0.24 * h * sx * S, 0.0, 0.47 * h * S)), 0.09 * h * S, 1.3)], subdivisions=2)
    tube(f'{name}Collar', MATS['cream'], [m @ Vector((-0.27 * h * sx * S * c, 0.15 * h * S * u, q * h * S)) for u, c, q in ((-1, 0.75, 0.7), (0, 1.0, 0.52), (1, 0.75, 0.7))],
         0.018 * h * S)


for k in range(6):
    a = 50.0 + 8.2 * k
    bust(f'dzDisciple{k}', ('ochre', 'slate', 'sage', 'umber', 'cream', 'slate')[k], *at(10.3, a), -0.3, a, 2.9)
    if k % 2:
        blob_cloud(f'dzOffer{k}', MATS['goldDark'], [(PL.p(*at(9.7, a), 1.2), 0.22 * S, 0.6)], subdivisions=2)
for k in range(8):
    a = 46.0 + 7.6 * k
    clouds = [(PL.p(*at(face_r(a + d) - 0.25, a + d), 8.1 + 0.3 * (j % 2)), rng.uniform(0.7, 0.9) * S, 0.6) for j, d in enumerate((-2.6, -0.9, 0.9, 2.6))]
    blob_cloud(f'dzCloud{k}', MATS['cream'], clouds, subdivisions=2)
    bust(f'dzBeing{k}', ('slate', 'ochre', 'sage', 'umber')[k % 4], *at(face_r(a) - 0.25, a), 8.3, a, 1.7, 0.55)


# ------------------------------------------------------------------ the Wheel of Rebirth in the demon's grip
def wheel(k):
    panel(k, 4.9, 6.0)
    zc = 5.2
    for r, d, role in ((3.5, 0.55, 'fOchre'), (3.1, 0.65, 'fSlate'), (2.1, 0.75, 'fSage'), (1.15, 0.85, 'fCream'), (0.55, 1.0, 'fGold')):
        k.relief(role, 0.0, 0.0, 0.0, -1.0, -0.4, d, [(r * math.cos(2 * math.pi * t / 36), zc + r * math.sin(2 * math.pi * t / 36)) for t in range(36)])
    for t in range(6):                            # the spokes between the six realms, a figure or two in each
        c, s = math.cos(math.pi * t / 3 + 0.3), math.sin(math.pi * t / 3 + 0.3)
        k.relief('relief', 0.0, 0.0, 0.0, -1.0, -0.4, 0.82, [(1.15 * c - 0.13 * s, zc + 1.15 * s + 0.13 * c), (3.1 * c - 0.13 * s, zc + 3.1 * s + 0.13 * c),
                                                         (3.1 * c + 0.13 * s, zc + 3.1 * s - 0.13 * c), (1.15 * c + 0.13 * s, zc + 1.15 * s - 0.13 * c)])
        c2, s2 = math.cos(math.pi * t / 3 + 0.82), math.sin(math.pi * t / 3 + 0.82)
        for rr, yy in ((1.65, -0.85), (2.6, -0.75)):
            k.blob('relief', rr * c2, yy, zc + rr * s2, 0.24, 1.3)
    for t in range(12):                           # the beads round the rim
        k.blob('relief', 3.3 * math.cos(math.pi * t / 6), -0.66, zc + 3.3 * math.sin(math.pi * t / 6), 0.13, 1.0)


def demon(k):
    """The demon of impermanence carved round the wheel: head biting the rim, arms gripping it, legs below."""
    zc = 5.2
    flames = [((2.05 if i % 2 else 1.55) * math.sin(math.radians(-120.0 + 15.0 * i)), zc + 4.0 + (2.05 if i % 2 else 1.55) * math.cos(math.radians(-120.0 + 15.0 * i)))
              for i in range(17)]
    k.relief('demon', 0.0, 0.0, 0.0, -1.0, -0.3, 0.45, flames + [(0.0, zc + 3.0)])   # the flames of his mane
    k.blob('demon', 0.0, -0.6, zc + 3.95, 1.4, 0.85)                      # his head biting the rim
    k.blob('demon', 0.0, -1.45, zc + 4.4, 0.95, 0.3)                       # his brow
    k.blob('groove', 0.0, -1.6, zc + 3.35, 0.55, 0.4)                      # his open mouth
    for f in (-0.3, -0.1, 0.1, 0.3):
        k.blob('relief', f, -1.85, zc + 3.55, 0.11, 1.2)                   # his teeth
    for s in (-1, 1):
        k.blob('relief', s * 0.52, -1.65, zc + 4.05, 0.26, 0.75)           # his eyes, carved
        k.blob('groove', s * 0.52, -1.88, zc + 4.05, 0.1, 1.0)
        k.blob('demon', s * 0.8, -0.9, zc + 5.05, 0.28, 1.5)               # his stubby horns
        k.blob('demon', s * 1.4, -0.4, zc + 3.1, 0.75, 1.0)                # his shoulders
        k.blob('demon', s * 3.65, -0.7, zc + 2.4, 0.62, 1.0)               # his elbows
        k.blob('demon', s * 3.8, -0.95, zc - 0.45, 0.5, 1.1)               # his hands gripping the rim
        for j in range(3):
            k.blob('demon', s * 3.5, -1.2, zc - 0.75 + 0.3 * j, 0.14, 1.0)  # his fingers
        tube(f'dzDemonArm{s}', MATS['demon'], [PL.p(*p) for p in ((s * 1.4, -0.4, zc + 3.1), (s * 3.65, -0.7, zc + 2.4), (s * 4.0, -0.85, zc + 1.0),
                                                                    (s * 3.8, -0.95, zc - 0.45))], 0.45 * S)
        tube(f'dzDemonLeg{s}', MATS['demon'], [PL.p(*p) for p in ((s * 1.5, -0.3, 2.4), (s * 2.7, -0.8, 1.5), (s * 1.9, -0.9, 0.35))], 0.5 * S)
        k.blob('demon', s * 2.7, -0.8, 1.5, 0.6, 1.0)                      # his knees
        k.blob('demon', s * 1.8, -1.1, 0.3, 0.55, 0.6)                     # his feet


WA = 22.0
placed(*at(RI - 1.4, WA), toward(WA), wheel, (demon, 0.5))


# ------------------------------------------------------------------ the thousand-armed Guanyin in her pavilion
def pavilion(k):
    panel(k, 4.6, 6.0, ledge=False)
    k.box('pave', -3.9, -2.4, 3.9, 0.4, -0.3, 0.6)
    for y0, y1, z1 in ((-3.0, -2.4, 0.38), (-3.5, -3.0, 0.16)):
        k.box('pave', -1.6, y0, 1.6, y1, -0.3, z1)
    for x in (-3.6, -1.25, 1.25, 3.6):
        k.box('wood', x - 0.22, -2.52, x + 0.22, -2.08, 0.5, 9.4)
        k.box('stone', x - 0.32, -2.62, x + 0.32, -1.98, 0.5, 0.9)
    for s in (-1, 1):
        k.box('wood', s * 3.6 - 0.2, -2.5, s * 3.6 + 0.2, 0.4, 8.8, 9.4)        # the beams back into the rock
        k.box('wood', s * 3.82 - 0.06, -2.3, s * 3.82 + 0.06, 0.2, 0.5, 1.5)   # the side railings
        x0, x1 = sorted((s * 1.25, s * 3.6))
        k.box('wood', x0, -2.36, x1, -2.24, 1.3, 1.45)
    k.box('wood', -3.9, -2.55, 3.9, -2.05, 8.7, 9.4)
    k.box('goldDark', -1.0, -2.65, 1.0, -2.5, 8.75, 9.35)                      # the name board
    k.east_roof('dzPavRoof', MATS['roof'], 0.0, -1.2, 9.4, 9.4, 4.6, 3.4, 2.4, 0.7, ridge_h=0.5, roll_r=0.1, roll_step=0.6)
    fan = [(3.75 * math.cos(math.radians(t)), 3.7 + 3.75 * math.sin(math.radians(t))) for t in range(-14, 195, 8)]
    k.relief('goldDark', 0.0, 0.0, 0.0, -1.0, -0.4, 0.12, [(u, min(z, 7.4)) for u, z in fan])
    for j in range(7):                            # her fan of hands
        r = 1.45 + 0.37 * j
        n = int(math.pi * 1.12 * r / 0.4)
        for t in range(n + 1):
            a = math.radians(-14.0 + 208.0 * t / n)
            x, z = r * math.cos(a), 3.7 + r * math.sin(a)
            if z < 7.2 and abs(x) < 3.4:
                k.blob('gold', x, -0.2, z, 0.18, 1.35)
    lathe('dzGuanyinLotus', MATS['gold'], [(0.0, 0.0), (1.3 * S, 0.0), (1.45 * S, 0.35 * S), (1.15 * S, 0.65 * S), (1.4 * S, 0.95 * S), (0.0, 0.95 * S)],
          PL.p(0.0, -0.9, 0.6), segs=24, sy=0.8)
    lathe('dzGuanyin', MATS['gold'], [(r * S, z * S) for r, z in ((0.0, 0.0), (1.2, 0.0), (1.15, 0.55), (0.72, 0.95), (0.8, 1.7), (0.85, 2.35), (0.32, 2.75), (0.0, 2.8))],
          PL.p(0.0, -0.9, 1.5), segs=24, sy=0.7, smooth=True)
    lathe('dzGuanyinHead', MATS['gold'], [(r * S, z * S) for r, z in ((0.0, 0.0), (0.3, 0.02), (0.4, 0.28), (0.37, 0.56), (0.45, 0.7), (0.42, 1.05), (0.0, 1.15))],
          PL.p(0.0, -0.9, 4.2), segs=16, smooth=True)
    for s in (-1, 1):                             # her front hands joined, two more raised
        tube(f'dzGuanyinArm{s}', MATS['gold'], [PL.p(*p) for p in ((s * 0.75, -1.0, 3.7), (s * 0.85, -1.35, 2.9), (s * 0.15, -1.65, 3.0))], 0.16 * S)
        tube(f'dzGuanyinRaised{s}', MATS['gold'], [PL.p(*p) for p in ((s * 0.8, -0.95, 3.8), (s * 1.3, -1.1, 4.4), (s * 1.25, -1.2, 5.2))], 0.14 * S)
    lathe('dzBurner', MATS['bronze'], [(0.0, 0.0), (0.5 * S, 0.0), (0.35 * S, 0.5 * S), (0.75 * S, 0.8 * S), (0.8 * S, 1.3 * S), (0.65 * S, 1.45 * S), (0.0, 1.45 * S)],
          PL.p(0.0, -4.6, -0.1), segs=20)
    for s in (-1, 1):
        k.blob('bronze', s * 0.85, -4.6, 1.45, 0.16, 1.4)


PA = 137.0
placed(*at(RI - 1.4, PA), toward(PA), pavilion)

# ------------------------------------------------------------------ visitors
spots = [at(8.0, a) for a in (-5.0, 30.0, 62.0, 96.0, 128.0, 190.0, 238.0)] + [at(10.6, 118.0), (0.6, -19.5), (-0.7, -21.5)]
K.people([(x, y, 0.0) for x, y in spots], PL.people_scale(1.0), seed=651278)

K.build(MATS)
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the bend turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('dazu')

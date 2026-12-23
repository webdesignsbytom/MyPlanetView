# The Puerto Princesa Underground River in the high-quality look (hq.py, parts.py), laid out in metres and
# cut out of the karst like a museum model: the low grey limestone cliff curving round its green lagoon,
# its face fluted by the rain, stepped back bed by bed on mossy ledges and streaked dark, the jungle thick
# on its top and hanging over its edge, and at the back of the cove the great dark mouth of the cave where
# the river comes out from under the hill, stalactites hanging from its lip. Outrigger bangkas and their
# visitors: a paddle boat going into the cave, one waiting at the wooden landing, one coming out, and a
# roofed motor bangka crossing the lagoon; the small beach beside the landing with its palms; visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P underground-river.py -- underground-river-1024.png 1024 underground-river.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.075, origin=(0.0, 0.0))
S = PL.S


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------ the limestone's weathering
def darken(mat, fac, lo, hi, dark, amount):
    """Mixes `dark` into the colour as `fac` runs from lo to hi, at most `amount` of it."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    src = base_.links[0].from_socket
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
    l.new(m.outputs[2], base_)


def stains(mat, dark, amount, size, long_):
    """Soft patches where the rain running down has darkened the rock, `long_` times taller than wide."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * long_ * S))
    l.new(geo.outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nz.inputs['Detail'].default_value = 2.0
    darken(mat, nz.outputs['Fac'], 0.5, 0.68, dark, amount)


def beds(mat, period, dark, amount):
    """Broad level beds of darker and paler rock, one over another, in colour only."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    wave = n.new('ShaderNodeTexWave')
    wave.bands_direction = 'Z'
    wave.inputs['Scale'].default_value = math.pi / 10.0 / (period * S)
    wave.inputs['Distortion'].default_value = 1.2
    wave.inputs['Detail'].default_value = 2.0
    l.new(geo.outputs['Position'], wave.inputs['Vector'])
    darken(mat, wave.outputs['Fac'], 0.4, 0.85, dark, amount)


def undersides(mat, dark, amount):
    """The rock darker where it faces down: under the ledges and the cave's lip."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    nor = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], nor.inputs['Vector'])
    darken(mat, nor.outputs['Z'], -0.1, -0.7, dark, amount)


ROCK_ = cavity(material('urRock', '#9a968b', 0.9, vary='#878379', vary_scale=9, bump=0.8, bump_scale=140), 0.05, 0.45)
beds(ROCK_, 0.7, '#848177', 0.22)
stains(ROCK_, '#57554f', 0.55, 2.2, 5.0)
stains(ROCK_, '#66714f', 0.35, 4.0, 2.0)                    # green-grey where the damp keeps algae on it
undersides(ROCK_, '#55524c', 0.45)
M['urRock'] = ROCK_
M['urCave'] = material('urCave', '#302e2a', 0.95, vary='#26241f', vary_scale=10, bump=0.6, bump_scale=120)
M['urLedge'] = material('urLedge', '#5a7a37', 0.95, vary='#4b6a2f', vary_scale=18, bump=0.8, bump_scale=200)
M['urJungle'] = material('urJungle', '#3b5a29', 0.95, vary='#324e23', vary_scale=14, bump=0.7, bump_scale=200)
M['urSand'] = material('urSand', '#dccca2', 0.9, vary='#cdbd92', vary_scale=40, bump=0.4, bump_scale=300)
M['urBed'] = material('urBed', '#8a8b70', 0.9, vary='#7a7c64', vary_scale=30, bump=0.5, bump_scale=200)
CUT1 = cavity(material('urCut1', '#aba79a', 0.9, vary='#9d998d', vary_scale=12, bump=0.6, bump_scale=140), 0.04, 0.5)
stains(CUT1, '#77746b', 0.35, 2.5, 1.0)
M['urCut1'] = CUT1
CUT2 = cavity(material('urCut2', '#96928a', 0.9, vary='#88857c', vary_scale=12, bump=0.6, bump_scale=140), 0.04, 0.5)
stains(CUT2, '#6c6961', 0.35, 2.5, 1.0)
M['urCut2'] = CUT2
M['urSoil'] = material('urSoil', '#5c4733', 0.95, vary='#4e3b2a', vary_scale=30, bump=0.6, bump_scale=200)
M['urWater'] = material('urWater', '#2c7762', 0.06, vary='#378671', vary_scale=4, bump=0.08, bump_scale=60, coat=0.6)
M['urDeck'] = cavity(material('urDeck', '#8a6c4b', 0.85, vary='#795d3f', vary_scale=60, bump=0.5, bump_scale=200), 0.02, 0.6)
M['urHull'] = material('urHull', '#efebe1', 0.5, vary='#e2ddd0', vary_scale=20, bump=0.2, bump_scale=80)
M['urTrim'] = material('urTrim', '#2a63a2', 0.5)
M['urRoof'] = material('urRoof', '#3a76ad', 0.7, vary='#346c9f', vary_scale=20)
M['urBamboo'] = material('urBamboo', '#c8b37a', 0.7, vary='#b6a06a', vary_scale=30)
M['urFrond'] = material('urFrond', '#4f8a35', 0.85, vary='#43792d', vary_scale=14, bump=0.4, bump_scale=120)
LEAVES = [material(f'urLeaf{k}', c, 0.9, vary=v, vary_scale=10, bump=0.8, bump_scale=150)
          for k, (c, v) in enumerate((('#2b5225', '#25471f'), ('#34602b', '#2d5425'), ('#406c32', '#38602b')))]

# ------------------------------------------------------------------ the lay of the land
ZW, BED = -0.3, -1.0                     # the lagoon's water level and its bed
K_L, K_R = 0.026, 0.036                  # how fast the cliff's foot curves forward on the left and on the right
CX, HW, CH, CD = 0.6, 5.8, 6.6, 6.8      # the cave's mouth: its middle, half its width at the water, its height over it, how deep it shows
HS = HW - 0.45                           # half the width of the cave's floor, cut down into the ground
JOINTS = (-17.4, -15.2, -11.8, -8.3, 8.9, 12.1, 15.6)   # where the rock is split top to bottom along its joints


def foot(x):
    """How far back (y) the cliff's foot stands at x: curving forward on both sides round the lagoon,
    fluted by the rain."""
    k = K_L if x < 0 else K_R
    clefts = sum(0.5 * math.exp(-((x - j) / 0.35) ** 2) for j in JOINTS)
    return 4.6 - k * x * x + 0.34 * math.sin(1.7 * x + 0.4) + 0.1 * math.sin(4.3 * x + 1.1) + 0.04 * math.sin(9.7 * x + 0.3) + clefts


def stretch(x):
    k = K_L if x < 0 else K_R
    return math.sqrt(1.0 + (2.0 * k * x) ** 2)


def depth(x, y):
    """How far behind the cliff's foot (x, y) lies, square to the face."""
    return (y - foot(x)) / stretch(x)


def wid(x):
    return 1.0 + 0.25 * math.sin(0.41 * x + 0.7)


def cliff(x, d):
    """The cliff's height d metres behind its foot: its beds of rock one over another, thick and thin,
    each set back from the one under it, two of them on wide ledges, then the forest-covered top rising
    gently away."""
    l1 = 3.0 + 0.5 * math.sin(0.31 * x + 1.0)
    l2 = 6.1 + 0.55 * math.sin(0.23 * x - 0.5)
    top = 8.4 + 0.35 * math.sin(0.17 * x + 2.0)
    w = wid(x)
    pts = ((-1.4, BED), (0.0, ZW - 0.2), (0.3 * w, 1.4), (0.42 * w, 1.5), (0.75 * w, l1), (1.25 * w, l1 + 0.2), (1.6 * w, l1 + 1.5), (1.72 * w, l1 + 1.6),
           (2.05 * w, l2), (2.55 * w, l2 + 0.2), (2.9 * w, l2 + 1.2), (3.0 * w, l2 + 1.3), (3.3 * w, top), (6.0 * w, top + 0.4), (30.0, top + 1.0))
    if d <= pts[0][0]:
        return BED
    for (da, za), (db, zb) in zip(pts, pts[1:]):
        if d <= db:
            return za + (zb - za) * smooth((d - da) / (db - da))
    return pts[-1][1]


def beach(x, y):
    """The small beach on the left, from under the cliff out into the lagoon."""
    b = 1.0 - ((x + 13.5) / 5.5) ** 2 - ((y + 2.8) / 4.0) ** 2
    return BED + (0.55 - BED) * smooth(b / 0.45)


def slot(x, y):
    """How much of the cave's floor, cut down to the bed, is at (x, y): 1 inside, 0 outside."""
    d = depth(x, y)
    return smooth((HS - abs(x - CX)) / 0.3) * smooth((CD + 0.3 - d) / 0.3) * smooth((d + 1.0) / 0.3)


def hill(x, y):
    """The cliff and the beach, the cave not cut yet."""
    d = depth(x, y)
    lumps = 0.25 * smooth((d - 3.4 * wid(x)) / 1.5) * math.sin(0.8 * x + 0.3) * math.sin(0.7 * y)
    return max(cliff(x, d) + lumps, beach(x, y))


def ground(x, y):
    z = hill(x, y)
    return z + (BED - z) * slot(x, y)


def arch(u):
    """The underside of the cave's roof over the water, u metres from the mouth's middle."""
    t = min(1.0, abs(u) / HW)
    return ZW + CH * (1.0 - t ** 2.4) ** 0.5 + 0.35 * math.sin(1.9 * u + 0.6) * (1.0 - t * t)


def roof(u, d):
    """The cave's roof d metres in, sinking a little as it goes."""
    return arch(u) - 0.1 * d * (1.0 - (u / HW) ** 2)


def lip(u):
    """How far behind the foot the cave's lip stands at u: where the face has climbed past the roof."""
    d = 0.0
    while cliff(CX + u, d) < arch(u) + 0.4:
        d += 0.02
    return d


def in_cave(x, y, z):
    u = x - CX
    return abs(u) < HW + 0.2 and 0.0 < depth(x, y) < CD + 1.0 and z < arch(min(abs(u), HW)) + 0.1


SAND, ROCK, LEDGE, JUNGLE, BEDM, CAVE, CUTA, CUTB, SOIL = range(9)
NAMES = ['urSand', 'urRock', 'urLedge', 'urJungle', 'urBed', 'urCave', 'urCut1', 'urCut2', 'urSoil']
BEDS = (1.2, 3.0, 3.7, 4.9, 6.1, 7.3)


def pick(z, nz, x, y):
    mx, my, zm = x / S + PL.ox, y / S + PL.oy, z / S
    if in_cave(mx, my, zm) and zm > ZW - 0.05:
        return CAVE
    if zm < ZW + 0.1:
        return BEDM
    if zm < 1.0 and beach(mx, my) > ZW:
        return SAND
    if nz < 0.6:
        return ROCK
    if depth(mx, my) > 3.2 * wid(mx):
        return JUNGLE
    return LEDGE if nz > 0.8 else ROCK


def side(z, x, y):
    """The cut round the rim: the beds of rock in section under the forest's soil, sand or the lagoon's bed."""
    mx, my, zm = x / S + PL.ox, y / S + PL.oy, z / S
    top = ground(mx, my)
    if top < 1.2:
        return SAND if beach(mx, my) > ZW else BEDM
    if zm > top - 0.5 and depth(mx, my) > 3.2 * wid(mx):
        return SOIL
    k = sum(1 for b in BEDS if zm + 0.3 * math.sin(0.6 * mx + 0.4 * my) > b)
    return CUTA if k % 2 == 0 else CUTB


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=360, segs=1100, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
K.clipped('water', [(-40.0, -40.0), (40.0, -40.0), (40.0, 40.0), (-40.0, 40.0)], ZW - 0.06, ZW)

# ------------------------------------------------------------------ the rock over the cave's mouth: the face carried on over it, the roof under it
NU, ND = 116, 90
vb = bmesh.new()
tops, lows = [], []
for i in range(NU + 1):
    u = -HW + 2.0 * HW * i / NU
    x, d0 = CX + u, lip(u)
    tr, lr = [], []
    for j in range(ND + 1):
        d = d0 + (CD + 0.8 - d0) * (j / ND) ** 1.4
        y = foot(x) + d * stretch(x)
        tr.append(vb.verts.new(PL.p(x, y, hill(x, y) - 0.04)))
        lr.append(vb.verts.new(PL.p(x, y, roof(u, d))))
    tops.append(tr)
    lows.append(lr)
for i in range(NU):
    for j in range(ND):
        ft = vb.faces.new((tops[i][j], tops[i + 1][j], tops[i + 1][j + 1], tops[i][j + 1]))
        ft.normal_update()
        c = ft.calc_center_median()
        ft.material_index = pick(c.z - G, abs(ft.normal.z), c.x, c.y)
        vb.faces.new((lows[i][j], lows[i][j + 1], lows[i + 1][j + 1], lows[i + 1][j])).material_index = CAVE
    vb.faces.new((tops[i][0], lows[i][0], lows[i + 1][0], tops[i + 1][0])).material_index = ROCK
    vb.faces.new((tops[i][ND], tops[i + 1][ND], lows[i + 1][ND], lows[i][ND])).material_index = ROCK
for i in (0, NU):
    for j in range(ND):
        f = vb.faces.new((tops[i][j], tops[i][j + 1], lows[i][j + 1], lows[i][j]))
        f.material_index = ROCK
multi('caveRock', vb, [M[n] for n in NAMES])
for k, (u, ln) in enumerate(((-4.1, 0.6), (-3.0, 1.0), (-1.9, 0.7), (-0.6, 1.2), (0.5, 0.8), (1.7, 1.1), (2.9, 0.6), (3.9, 0.9))):
    d = lip(u) + 0.3
    x = CX + u
    lathe(f'stalactite{k}', M['urRock'], [(0.0, -ln * S), (0.1 * S, -0.55 * ln * S), (0.24 * S, -0.1 * S), (0.3 * S, 0.25 * S), (0.0, 0.3 * S)],
          PL.p(x, foot(x) + d * stretch(x), roof(u, d)).to_tuple(), segs=10, smooth=True)

# ------------------------------------------------------------------ the jungle on the top, over the edge and on the ledges
rng = random.Random(1210)
CROWNS = ([], [], [])
for gx in range(-14, 15):
    for gy in range(-5, 15):
        x, y = gx * 1.5 + rng.uniform(-0.5, 0.5), gy * 1.5 + rng.uniform(-0.5, 0.5)
        r = rng.uniform(0.8, 1.4)
        if depth(x, y) > 2.9 * wid(x) and PL.r(x, y) < PL.reach - r - 0.4:
            CROWNS[rng.randrange(3)].append((PL.p(x, y, hill(x, y) + 0.35 * r + rng.uniform(0.0, 0.4)), r * S, 0.7))
for k in range(44):                                  # bushes rooted on the two wide ledges
    x = -19.0 + 0.9 * k
    for dl, lo in ((1.0, 0.0), (2.3, 0.6)):
        y = foot(x) + dl * wid(x) * stretch(x)
        zl = cliff(x, dl * wid(x))
        if rng.random() < 0.22 and PL.r(x, y) < PL.reach - 1.4 and (abs(x - CX) > HW + 0.6 or zl > arch(min(abs(x - CX), HW)) + lo + 0.6):
            for du, r in ((-0.35, 0.45), (0.15, 0.6), (0.6, 0.4)):
                CROWNS[0].append((PL.p(x + du, y + 0.1, zl + 0.15), r * S, 0.8))
for k in range(3):
    blob_cloud(f'jungle{k}', LEAVES[k], CROWNS[k], subdivisions=2)

ROCKS = []
for x, y, r in ((9.4, 0.8, 0.9), (10.4, 0.0, 0.6), (12.6, -1.9, 0.8), (-6.4, 2.9, 0.7), (7.6, 1.9, 0.5), (-16.2, -3.6, 0.6)):
    ROCKS.append((PL.p(x, y, ZW + 0.1 * r), r * S, 0.7))
blob_cloud('fallenRocks', M['urRock'], ROCKS, subdivisions=2)


# ------------------------------------------------------------------ the bangkas
def along(cx, cy, a, s, t=0.0):
    return cx + math.cos(a) * s - math.sin(a) * t, cy + math.sin(a) * s + math.cos(a) * t


def banca(name, cx, cy, a, L, W, covered):
    """An outrigger bangka L metres long heading a: its white hull swept up at both ends, the blue trim
    along its gunwales, its plank floor, the bamboo floats on their cross-booms either side and, if
    `covered`, the canopy on posts over its middle. Returns how high its floor is at s along it."""
    def at(s, t, z):
        return PL.p(*along(cx, cy, a, s, t), z)

    def gunwale(f):
        return ZW + 0.5 + 0.7 * (2.0 * f - 1.0) ** 6

    def floor(f):
        return max(ZW + 0.12, gunwale(f) - 0.4) + 0.05

    hull, plank, rails = [], [], ([], [])
    for i in range(25):
        f = i / 24
        s, w, zt = (f - 0.5) * L, 0.5 * W * max(0.06, math.sin(math.pi * f) ** 0.55), gunwale(f)
        zb, zi = ZW - 0.28 * max(0.2, math.sin(math.pi * f) ** 0.5), floor(f) - 0.05
        zs = 0.5 * (zt + zb)
        hull.append([at(s, t, z) for t, z in ((-w, zt), (-0.95 * w, zs), (-0.55 * w, zb + 0.06), (0.0, zb), (0.55 * w, zb + 0.06), (0.95 * w, zs),
                                               (w, zt), (0.8 * w, zt - 0.02), (0.72 * w, zi), (-0.72 * w, zi), (-0.8 * w, zt - 0.02))])
        plank.append([at(s, t, z) for t, z in ((-0.7 * w, zi), (0.7 * w, zi), (0.7 * w, zi + 0.04), (-0.7 * w, zi + 0.04))])
        rails[0].append(at(s, -w, zt + 0.03))
        rails[1].append(at(s, w, zt + 0.03))
    loft(name + 'Hull', M['urHull'], hull)
    loft(name + 'Floor', M['urDeck'], plank[2:-2])
    for k, rail in enumerate(rails):
        tube(f'{name}Trim{k}', M['urTrim'], rail, 0.08 * S)
    zm = gunwale(0.5)
    for sgn in (-1.0, 1.0):
        t = sgn * (0.5 * W + 1.7)
        tube(f'{name}Float{sgn}', M['urBamboo'], [at(s, t, ZW + 0.06) for s in (-0.42 * L, -0.2 * L, 0.0, 0.2 * L, 0.42 * L)], 0.12 * S)
        for s in (-0.26 * L, 0.24 * L):
            tube(f'{name}Boom{sgn}{s}', M['urBamboo'], [at(s, sgn * 0.3 * W, zm + 0.04), at(s, sgn * (0.5 * W + 0.6), zm + 0.42),
                                                         at(s, sgn * (0.5 * W + 1.3), ZW + 0.5), at(s, t, ZW + 0.14)], 0.07 * S)
    if covered:
        z0 = floor(0.5)
        for s in (-0.3 * L, -0.04 * L, 0.2 * L):
            for t in (-0.5 * W, 0.5 * W):
                cylinder(f'{name}Post{s}{t}', M['urDeck'], 0.05 * S, 1.95 * S, at(s, t, z0).to_tuple(), segs=8)
        K.solid('roof', [along(cx, cy, a, s, t) for s, t in ((-0.33 * L, -0.64 * W), (0.23 * L, -0.64 * W), (0.23 * L, 0.64 * W), (-0.33 * L, 0.64 * W))],
                z0 + 1.95, z0 + 2.05)
    return lambda s: floor(s / L + 0.5)


SPOTS = []
for k, (cx, cy, a, L, W, covered) in enumerate(((CX + 0.3, 4.6, math.pi / 2, 6.4, 1.1, False),        # going into the cave
                                                 (-6.4, -4.6, 0.12, 6.4, 1.1, False),                 # waiting at the landing
                                                 (6.8, -5.0, math.radians(-112.0), 6.4, 1.1, False),  # coming out
                                                 (3.5, -13.0, math.radians(150.0), 10.0, 1.5, True))):  # the motor bangka crossing the lagoon
    fl = banca(f'banca{k}', cx, cy, a, L, W, covered)
    rows = (-0.26, -0.12, 0.02, 0.16) if covered else (-0.2, -0.05, 0.1, 0.25)
    for f in rows:
        for t in ((-0.27, 0.27) if covered else (0.0,)):
            SPOTS.append((*along(cx, cy, a, f * L, t), fl(f * L) - 0.45))     # sitting: only their tops show over the gunwale
    SPOTS.append((*along(cx, cy, a, -0.38 * L), fl(-0.38 * L)))              # the boatman standing at the stern

# ------------------------------------------------------------------ the wooden landing and the beach's palms
ZD = 0.65
for k in range(11):
    x0 = -9.6 + 0.31 * k
    K.box('deck', x0, -3.2, x0 + 0.27, -0.6, ZD - 0.1, ZD)
for y in (-3.1, -0.7):
    K.box('deck', -9.7, y - 0.1, -6.1, y + 0.1, ZD - 0.28, ZD - 0.1)
    for x in (-9.2, -7.8, -6.4):
        K.box('deck', x - 0.1, y - 0.1, x + 0.1, y + 0.1, BED, ZD - 0.1)
K.palm(-14.8, -3.0, 7.0, hill(-14.8, -3.0))
K.palm(-11.8, -1.8, 8.0, hill(-11.8, -1.8))
for x, y in ((-15.0, -4.6), (-12.4, -3.8), (-10.8, -2.2), (-13.6, -1.4)):
    SPOTS.append((x, y, ground(x, y)))
for x, y in ((-8.9, -1.7), (-7.5, -1.2), (-6.7, -2.5)):
    SPOTS.append((x, y, ZD))
K.people(SPOTS, PL.people_scale(1.0), seed=1210)
K.build({'deck': M['urDeck'], 'roof': M['urRoof'], 'palm': M['urFrond'], 'water': M['urWater']})

# turned so the cave's mouth faces the camera
R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('underground-river')

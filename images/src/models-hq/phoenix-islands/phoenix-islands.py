# The Phoenix Islands Protected Area in the high-quality look (hq.py, parts.py), laid out in metres,
# after the toon: one of Kiribati's atolls alone in the open Pacific, filling the tile. A ring of low
# coral islets round a turquoise lagoon, unbroken along the far side, broken on the near side into
# islets with sand spits and shallow gaps over the reef flat.
# The islets white coral sand, their beaches on both sides, grown over with mounds of beach naupaka
# and heliotrope bushes, groves of coconut palms, and a few broad pisonia trees on the far side. In
# the lagoon patch reefs of coral heads in mauve, ochre, olive and pink just under the water, a
# blacktip reef shark cruising the shallows. Round the outside the pale reef flat, the surf breaking
# along its edge in a rolling lip with torn lace of foam behind it, and beyond it a strip of deep blue
# ocean where a pod of dolphins leaps. Frigatebirds and boobies wheel over the lagoon. The animals are
# drawn larger than life so they read. The ocean is cut clean at the tile's edge, its surface level
# to the rim over a matte section.
# Run: blender -b --factory-startup -P phoenix-islands.py -- phoenix-islands-1024.png 1024 phoenix-islands.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.06, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(8803)
R_EDGE = 1.495
BED = -1.25                                                       # the ocean's floor (m), above the wood
LAG = -1.1                                                        # the lagoon's floor
SQ = 0.9                                                          # the atoll a little oval, its long way across the tile


# ------------------------------------------------------------------ materials
def water():
    """The Pacific: clear at the surface, blue-turquoise with depth; shadows pass through it."""
    mat = material('phWater', '#d0eef0', 0.06, bump=0.08, bump_scale=0.6 / S, transmission=1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf, out = n['Principled BSDF'], n['Material Output']
    bsdf.inputs['IOR'].default_value = 1.12
    clear = n.new('ShaderNodeBsdfTransparent')
    path = n.new('ShaderNodeLightPath')
    mix = n.new('ShaderNodeMixShader')
    l.new(path.outputs['Is Shadow Ray'], mix.inputs['Fac'])
    l.new(bsdf.outputs['BSDF'], mix.inputs[1])
    l.new(clear.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], out.inputs['Surface'])
    vol = n.new('ShaderNodeVolumeAbsorption')
    vol.inputs['Color'].default_value = lin('#16a8c6')
    vol.inputs['Density'].default_value = 18.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The ocean in section at the tile's edge: matte deep blue, darkening down; no shadow cast."""
    mat = material('phWaterCut', '#1b4f86', 0.7)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + BED * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#0e2c52')
    ramp.color_ramp.elements[1].color = lin('#1d5a92')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#0e2c52')
    face = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Backfacing'], face.inputs[0])
    l.new(bsdf.outputs[0], face.inputs[1])
    l.new(beyond.outputs[0], face.inputs[2])
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], top.inputs[0])
    l.new(face.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def sand_bed(name, light, deep, ripple=1.0):
    """Sand under the water, rippled, its colour going from `light` in the shallows to `deep` at the bottom."""
    mat = material(name, light, 0.9)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord, sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + BED * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin(deep)
    ramp.color_ramp.elements[1].color = lin(light)
    ramp.color_ramp.elements[1].position = 0.85
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    wave = n.new('ShaderNodeTexWave')
    wave.inputs['Scale'].default_value = 1.0 / (ripple * S)
    wave.inputs['Distortion'].default_value = 4.0
    wave.inputs['Detail Scale'].default_value = 1.5
    l.new(coord, wave.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def foam():
    """Whitewater: bright where it heaps up, its thin films a little turquoise with the water under them."""
    mat = material('phFoam', '#f4f8f8', 0.6, bump=0.35, bump_scale=1.0 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + 0.04 * S
    span.inputs['From Max'].default_value = G + 0.25 * S
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#bfdfe2')
    ramp.color_ramp.elements[1].color = lin('#f6fafa')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


def leafy(name, colour, vary, glow=0.22):
    """A green with a little light through it, so no black hollows show under the crowns."""
    mat = material(name, colour, 0.85, vary=vary, vary_scale=0.8 / S, bump=0.25, bump_scale=1.5 / S)
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = glow
    return mat


M['phWater'] = water()
M['phWaterCut'] = water_cut()
M['phLagoonBed'] = sand_bed('phLagoonBed', '#f2ead2', '#d6e2d2')
M['phDeep'] = sand_bed('phDeep', '#3d6f9c', '#16375e', ripple=2.0)
M['phFoam'] = foam()
M['phSand'] = material('phSand', '#f5eedb', 0.9, vary='#ece2c8', vary_scale=0.5 / S, bump=0.2, bump_scale=2.0 / S)
M['phWet'] = material('phWet', '#dccfae', 0.55, vary='#d3c4a2', vary_scale=0.4 / S, coat=0.2)
M['phFlat'] = material('phFlat', '#d7c4a4', 0.9, vary='#c4ad92', vary_scale=0.35 / S, bump=0.6, bump_scale=4.0 / S)
M['phLitter'] = material('phLitter', '#c9c08e', 0.95, vary='#b5ae7c', vary_scale=0.5 / S, bump=0.3, bump_scale=3.0 / S)
M['phCoralBed'] = material('phCoralBed', '#b49a86', 0.9, vary='#9c8a78', vary_scale=0.3 / S, bump=0.8, bump_scale=5.0 / S)
CORALS = [material('phCoralMauve', '#a27c9e', 0.8, bump=0.8, bump_scale=10.0 / S), material('phCoralOchre', '#cfa75a', 0.8, bump=0.8, bump_scale=10.0 / S),
          material('phCoralOlive', '#8a9a5c', 0.8, bump=0.8, bump_scale=10.0 / S), material('phCoralPink', '#d99a92', 0.8, bump=0.8, bump_scale=10.0 / S)]
M['phTrunk'] = material('phTrunk', '#8a7a62', 0.9, bump=0.5, bump_scale=6.0 / S)
M['phFrond'] = material('phFrond', '#5c8c34', 0.75, vary='#68983a', vary_scale=0.5 / S, emission=('#5c8c34', 0.2))
M['phDry'] = material('phDry', '#a3925a', 0.9)
M['phNut'] = material('phNut', '#6b5a2a', 0.8)
M['phNaupaka'] = leafy('phNaupaka', '#7fa04e', '#8aab58')
M['phHelio'] = leafy('phHelio', '#9aae7a', '#a6b886')
M['phPisonia'] = leafy('phPisonia', '#4f7a36', '#5a863d')
M['phBark'] = material('phBark', '#9a907e', 0.85, emission=('#9a907e', 0.12))
M['phDolphin'] = material('phDolphin', '#7d8a96', 0.35, coat=0.4)
M['phBelly'] = material('phBelly', '#d9dee2', 0.4, coat=0.3)
M['phShark'] = material('phShark', '#8c949a', 0.4)
M['phTip'] = material('phTip', '#33383d', 0.5)
M['phFrigate'] = material('phFrigate', '#2f3236', 0.7)
M['phWhite'] = material('phWhite', '#f4f3ee', 0.6)
M['phBeak'] = material('phBeak', '#b9c4c8', 0.5)


# ------------------------------------------------------------------ the plan: the ring of the reef, its islets, the pass, the lagoon and its patch reefs
def ring(X, Y):
    """How far out from the ring's middle line (m along x), and the angle round the atoll."""
    phi = math.atan2(Y / SQ, X)
    r = math.hypot(X, Y / SQ)
    return r - mid(phi), phi


def mid(phi):
    return 15.2 + 0.8 * noise.noise((1.3 * math.cos(phi), 1.3 * math.sin(phi), 1.0))


def at_ring(phi, u):
    """The point u out from the ring's middle line at angle phi."""
    R = mid(phi) + u
    return R * math.cos(phi), SQ * R * math.sin(phi)


def width(phi):
    """The islets' half width: wider along the far side."""
    return 2.0 + 0.7 * noise.noise((2.0 * math.cos(phi), 2.0 * math.sin(phi), 2.0)) + 0.9 * sst(-0.2, 0.8, math.sin(phi))


def dang(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


GAPS = ((math.radians(-72.0), 0.11), (math.radians(-152.0), 0.1), (math.radians(18.0), 0.08), (math.radians(-35.0), 0.07), (math.radians(-112.0), 0.14),
        (math.radians(150.0), 0.06))


def presence(phi):
    """1 where an islet stands on the reef, falling to 0 in the gaps."""
    p = 1.0
    for a, w in GAPS:
        p *= sst(0.55 * w, 1.0 * w, dang(phi, a))
    return p


def outer(phi):
    """The reef's outer edge, u."""
    return 5.6 + 0.6 * noise.noise((2.5 * math.cos(phi), 2.5 * math.sin(phi), 4.0))


def inner(phi):
    """The reef flat's edge on the lagoon side, u."""
    return -(width(phi) + 1.8 + 0.6 * noise.noise((2.5 * math.cos(phi), 2.5 * math.sin(phi), 5.0)))


KNOLLS = []
for _ in range(3000):                                             # the patch reefs, scattered through the lagoon in two loose groups
    X, Y = rng.uniform(-13.0, 13.0), rng.uniform(-12.0, 12.0)
    u, phi = ring(X, Y)
    rk = rng.uniform(1.3, 2.2)
    if len(KNOLLS) < 8 and u < inner(phi) - rk - 1.5 and noise.noise((X / 7.0, Y / 7.0, 6.0)) > -0.15 \
            and all(math.hypot(X - kx, Y - ky) > rk + kr + 1.2 for kx, ky, kr in KNOLLS):
        KNOLLS.append((X, Y, rk))
LOBES = []
for kx, ky, kr in KNOLLS:                                         # each patch reef an irregular cluster of lobes, never a round disc
    LOBES.append((kx, ky, 0.8 * kr))
    for _ in range(2):
        a = rng.uniform(0.0, 2.0 * math.pi)
        LOBES.append((kx + 0.7 * kr * math.cos(a), ky + 0.7 * kr * math.sin(a), kr * rng.uniform(0.5, 0.7)))


def knoll(X, Y):
    return max((math.exp(-(math.hypot(X - kx, Y - ky) / kr) ** 2) for kx, ky, kr in LOBES), default=0.0)


def H(X, Y):
    u, phi = ring(X, Y)
    ue, ui = outer(phi), inner(phi)
    flat = -0.22 + 0.06 * noise.noise((X / 2.0, Y / 2.0, 7.0))
    if u > ue:
        h = max(BED, flat - 1.4 * (u - ue))                       # the reef front falling away into the deep
    elif u < ui:
        k = knoll(X, Y)
        h = max(LAG, flat + 0.4 * (u - ui))                       # down into the lagoon
        h = h + (-0.25 - h) * k
    else:
        h = flat
    hw = width(phi)
    land = sst(-hw - 0.6, -hw + 1.6, u) * sst(hw + 0.6, hw - 1.4, u)
    h = max(h, -0.25 + (1.25 + 0.15 * noise.noise((X / 3.0, Y / 3.0, 8.0))) * land * presence(phi))
    return h


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    Z = z / S
    u, phi = ring(X, Y)
    if Z < -0.05:
        if u > outer(phi) + 0.4:
            return 6
        if knoll(X, Y) > 0.35:
            return 5
        if inner(phi) < u < outer(phi) + 0.4 and Z > -0.5:
            return 3
        return 0
    if Z < 0.12:
        return 2
    if Z < 0.55:
        return 1
    return 4


ground = ground_tile(lambda x, y: H(x / S, y / S) * S,
                     [M['phLagoonBed'], M['phSand'], M['phWet'], M['phFlat'], M['phLitter'], M['phCoralBed'], M['phDeep'], M['phWaterCut']],
                     pick, rings=280, segs=880, side_as={0: 7, 3: 7, 5: 7, 6: 7})   # under water the edge wears the water's colour
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sea():
    """The water: its surface level right to the tile's edge, and there its section down to the bottom."""
    NS = 720
    Rm = R_EDGE / S
    bm = bmesh.new()
    rings = [[bm.verts.new(PL.p(rr * math.cos(2 * math.pi * k / NS), rr * math.sin(2 * math.pi * k / NS), 0.0)) for k in range(NS)]
             for rr in (Rm * 0.25, Rm * 0.5, Rm * 0.75, Rm)]
    centre = bm.verts.new(PL.p(0.0, 0.0, 0.0))
    for k in range(NS):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % NS]))
    for a, b in zip(rings, rings[1:]):
        for k in range(NS):
            bm.faces.new((a[k], b[k], b[(k + 1) % NS], a[(k + 1) % NS]))
    foot = [bm.verts.new(PL.p(Rm * math.cos(2 * math.pi * k / NS), Rm * math.sin(2 * math.pi * k / NS), BED - 0.1)) for k in range(NS)]
    for k in range(NS):
        bm.faces.new((rings[-1][k], foot[k], foot[(k + 1) % NS], rings[-1][(k + 1) % NS])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('sea', bm, [M['phWater'], M['phWaterCut']], smooth=False)


sea()


# ------------------------------------------------------------------ the surf breaking all round the reef's edge
def surf():
    """A rolling lip of white along the reef's edge, lacy sheets of broken foam torn with holes spreading
    in over the reef flat behind it; none in the pass, where the ocean runs in deep."""
    NP, ND = 700, 30
    ds = [-0.9 + 0.15 * j for j in range(ND)]
    phis = [2 * math.pi * i / NP for i in range(NP)]

    def broken(phi):
        return sst(-0.3, 0.2, noise.noise((3.0 * math.cos(phi), 3.0 * math.sin(phi), 40.0)))

    def height(phi, d):
        w = 0.45 if d < 0.0 else 0.8
        lip = (0.42 + 0.15 * noise.noise((6.0 * math.cos(phi), 6.0 * math.sin(phi), 41.0))) * broken(phi) * math.exp(-(d / w) ** 2)
        return lip + 0.16 * math.exp(-max(d, 0.0) / 1.8) * sst(-0.3, 0.6, d)

    def cover(phi, d):
        c, s_ = math.cos(phi), math.sin(phi)
        lace = 0.35 - 0.12 * d + 1.3 * noise.noise((7.0 * c, 7.0 * s_, d / 1.0 + 43.0)) + 0.5 * noise.noise((20.0 * c, 20.0 * s_, d / 0.5 + 44.0)) \
            + 0.9 * broken(phi) * math.exp(-(d / 0.8) ** 2)
        front = 3.0 * (d + 0.6 - 0.9 * (1.0 - broken(phi)))
        return min(lace, front)
    cov = {(i, j): cover(p, d) for i, p in enumerate(phis) for j, d in enumerate(ds)}
    bm = bmesh.new()
    verts = {}

    def vert(q):
        q = (q[0] % NP, q[1])
        if q not in verts:
            phi, d = phis[q[0]], ds[q[1]]
            x, y = at_ring(phi, outer(phi) - 0.3 - d)
            verts[q] = bm.verts.new(PL.p(x, y, 0.03 + height(phi, d) * sst(0.0, 0.35, cov[q])))
        return verts[q]
    for i in range(NP):
        for j in range(ND - 1):
            quad = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            if sum(cov[(a % NP, b)] for a, b in quad) > 0.0:
                bm.faces.new([vert(q) for q in quad])
    finish('surf', bm, M['phFoam'], smooth_all=True)


surf()


# ------------------------------------------------------------------ the patch reefs: coral heads crowding each knoll
heads = [[] for _ in CORALS]
for kx, ky, kr in LOBES:
    for _ in range(7):
        a, d = rng.uniform(0.0, 2.0 * math.pi), kr * math.sqrt(rng.uniform(0.0, 0.8))
        X, Y = kx + d * math.cos(a), ky + d * math.sin(a)
        r = rng.uniform(0.4, 0.75)
        heads[rng.randrange(len(CORALS))].append((PL.p(X, Y, min(H(X, Y) + 0.3 * r, -0.12 - 0.6 * r)), r * S, 0.7))
for k, (mat_, hs) in enumerate(zip(CORALS, heads)):
    blob_cloud(f'coral{k}', mat_, hs, subdivisions=2)


# ------------------------------------------------------------------ the islets' plants: naupaka and heliotrope in mounds, coconut groves, pisonia
def near_side(phi):
    """On the side of the ring nearest the camera, where tall trees would hide the lagoon."""
    return dang(phi, math.radians(-118.0)) < math.radians(62.0)


def frond(bm, base, a, L, lift, droop):
    """A coconut frond: its midrib arching out and down, leaflets along both sides hanging in a V."""
    ca, sa = math.cos(a), math.sin(a)
    prev = None
    for i in range(11):
        t = i / 10
        p = base + Vector((ca * L * t, sa * L * t, L * (lift * t - droop * t * t)))
        w = 0.5 * math.sin(math.pi * min(1.0, t * 1.15)) + 0.05
        left, right = p + Vector((-sa * w, ca * w, -0.35 * w)), p + Vector((sa * w, -ca * w, -0.35 * w))
        cur = [bm.verts.new(PL.p(*q)) for q in (left, p, right)]
        if prev:
            bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            bm.faces.new((prev[1], prev[2], cur[2], cur[1]))
        prev = cur


FRONDS, DRY = bmesh.new(), bmesh.new()
NUTS = []
TRUNKS = []
PALMS = []
for _ in range(20000):
    X, Y = rng.uniform(-24.0, 24.0), rng.uniform(-24.0, 24.0)
    u, phi = ring(X, Y)
    if len(PALMS) > 30 or H(X, Y) < 0.55 or PL.r(X, Y) > PL.reach - 5.2 or noise.noise((X / 6.0, Y / 6.0, 9.0)) < 0.05 \
            or (near_side(phi) and rng.random() < 0.8) or any(math.hypot(X - px, Y - py) < 2.6 for px, py in PALMS):
        continue
    PALMS.append((X, Y))
for k, (X, Y) in enumerate(PALMS):
    u, phi = ring(X, Y)
    pr = random.Random(400 + k)
    h = pr.uniform(4.0, 5.5) if near_side(phi) else pr.uniform(5.0, 8.5)
    lean = pr.uniform(0.6, 1.8)
    la = phi + (0.0 if u > 0 else math.pi) + pr.uniform(-0.5, 0.5)   # leaning out over the nearer beach
    z = H(X, Y)
    pts = [Vector((X + math.cos(la) * lean * t * t, Y + math.sin(la) * lean * t * t, z - 0.3 + h * t)) for t in (0.0, 0.33, 0.66, 1.0)]
    TRUNKS.append(pts)
    top = pts[-1]
    for j in range(13):
        frond(FRONDS, top, 2 * math.pi * j / 13 + pr.uniform(-0.15, 0.15), pr.uniform(2.6, 3.3), pr.uniform(0.25, 0.75), pr.uniform(0.75, 1.0))
    for _ in range(2):
        frond(DRY, top - Vector((0, 0, 0.3)), pr.uniform(0, 2 * math.pi), 2.2, -0.6, 0.3)
    for j in range(5):
        a = 2 * math.pi * j / 5
        NUTS.append((PL.p(top.x + 0.22 * math.cos(a), top.y + 0.22 * math.sin(a), top.z - 0.32), 0.14 * S, 1.0))
for k, pts in enumerate(TRUNKS):
    bmT = bmesh.new()
    rings_ = []
    for p, r in zip(pts, (0.26, 0.23, 0.2, 0.19)):
        rings_.append([bmT.verts.new(PL.p(p.x + r * math.cos(2 * math.pi * j / 8), p.y + r * math.sin(2 * math.pi * j / 8), p.z)) for j in range(8)])
    for a, b in zip(rings_, rings_[1:]):
        for j in range(8):
            bmT.faces.new((a[j], a[(j + 1) % 8], b[(j + 1) % 8], b[j]))
    finish(f'palm{k}', bmT, M['phTrunk'], smooth_all=True)
finish('fronds', FRONDS, M['phFrond'], smooth_all=True)
finish('dryFronds', DRY, M['phDry'], smooth_all=True)
blob_cloud('nuts', M['phNut'], NUTS, subdivisions=2)

WOOD = bmesh.new()
PISONIA = []
for _ in range(6000):                                             # a few broad pisonia trees on the far side
    X, Y = rng.uniform(-22.0, 22.0), rng.uniform(0.0, 24.0)
    u, phi = ring(X, Y)
    r = rng.uniform(2.4, 3.0)
    if len(PISONIA) > 6 or H(X, Y) < 0.8 or near_side(phi) or PL.r(X, Y) + 1.15 * r > PL.reach - 0.4 \
            or any(math.hypot(X - px, Y - py) < r + 1.0 for px, py in PALMS) or any(math.hypot(X - px, Y - py) < 2.0 * r for px, py, _ in PISONIA):
        continue
    PISONIA.append((X, Y, r))
crowns = []
for X, Y, r in PISONIA:
    z0 = H(X, Y)
    top = z0 + rng.uniform(5.5, 6.5)
    rings_ = [[WOOD.verts.new(PL.p(X + rr * math.cos(2 * math.pi * j / 7), Y + rr * math.sin(2 * math.pi * j / 7), z)) for j in range(7)]
              for rr, z in ((0.45, z0 - 0.3), (0.35, top - 1.6 * r))]
    for j in range(7):
        WOOD.faces.new((rings_[0][j], rings_[0][(j + 1) % 7], rings_[1][(j + 1) % 7], rings_[1][j]))
    crowns.append((PL.p(X, Y, top - 0.62 * r * 0.65), 0.9 * r * S, 0.65))
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    for j in range(3):
        a = a0 + 2.0 * math.pi * j / 3
        crowns.append((PL.p(X + 0.42 * r * math.cos(a), Y + 0.42 * r * math.sin(a), top - 0.95 * r * 0.65), 0.68 * r * S, 0.65))
finish('pisoniaTrunks', WOOD, M['phBark'], smooth_all=True)
blob_cloud('pisonia', M['phPisonia'], crowns, subdivisions=3)

bush = [[], []]
placed = []
for _ in range(30000):                                            # naupaka and heliotrope in mounds over the islets, thick along their crests
    X, Y = rng.uniform(-24.0, 24.0), rng.uniform(-24.0, 24.0)
    r = rng.uniform(1.0, 1.6)
    z = H(X, Y)
    if len(placed) > 300 or z < 0.6 or PL.r(X, Y) + r > PL.reach - 0.3 or noise.noise((X / 4.0, Y / 4.0, 10.0)) < -0.1 \
            or any(math.hypot(X - px, Y - py) < 0.75 for px, py in PALMS) or any(math.hypot(X - px, Y - py) < 0.8 * pr_ for px, py, pr_ in PISONIA) \
            or any(math.hypot(X - bx, Y - by) < 0.6 * (r + br) for bx, by, br in placed):
        continue
    placed.append((X, Y, r))
    kind = 0 if noise.noise((X / 5.0, Y / 5.0, 11.0)) > -0.05 else 1
    bush[kind].append((PL.p(X, Y, z + 0.35 * r), r * S, 0.7))
blob_cloud('naupaka', M['phNaupaka'], bush[0], subdivisions=3)
blob_cloud('heliotrope', M['phHelio'], bush[1], subdivisions=3)


# ------------------------------------------------------------------ the dolphins leaping in the deep blue off the near side
def limb(name, mat, pts, radii, segs=12):
    """A round limb through pts (world points), its radius running through radii (m)."""
    rings = []
    for k, (p, r) in enumerate(zip(pts, radii)):
        d = (pts[min(len(pts) - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
        side_ = d.cross(Vector((0.0, 0.0, 1.0)))
        if side_.length < 1e-4:
            side_ = Vector((1.0, 0.0, 0.0))
        side_.normalize()
        up = side_.cross(d).normalized()
        rings.append([p + (side_ * math.cos(2 * math.pi * j / segs) + up * math.sin(2 * math.pi * j / segs)) * r * S for j in range(segs)])
    return loft(name, mat, rings)


def fin(bm, pts):
    """A thin fin through (x, y, z) points in metres, as a slab a few centimetres thick."""
    add_prism(bm, [bm.verts.new(PL.p(x, y, z)) for x, y, z in pts], [bm.verts.new(PL.p(x + 0.04, y + 0.04, z)) for x, y, z in pts])


FINS = bmesh.new()


def dolphin(name, phi, u, lift, sc):
    """A bottlenose dolphin arcing out of the water along the reef, its back curved, its beak, dorsal
    fin, flippers and flukes; sc times life size."""
    x0, y0 = at_ring(phi, u)
    x1, y1 = at_ring(phi + 0.012, u)
    hx, hy = x1 - x0, y1 - y0
    n = math.hypot(hx, hy)
    hx, hy = hx / n, hy / n
    L = 2.6 * sc
    prof = (0.03, 0.16, 0.3, 0.38, 0.4, 0.36, 0.27, 0.16, 0.1, 0.08)
    pts = []
    for k in range(len(prof)):
        t = k / (len(prof) - 1)
        s = (0.5 - t) * L                                         # nose first
        z = lift - 1.6 * sc * (s / L) ** 2 * 1.6
        pts.append((x0 + hx * s, y0 + hy * s, z))
    limb(name, M['phDolphin'], [PL.p(*p) for p in pts], [r * sc for r in prof], segs=12)
    bx, by, bz = pts[4]
    blob_cloud(name + 'Belly', M['phBelly'], [(PL.p(bx, by, bz - 0.22 * sc), 0.3 * sc * S, 0.45)], subdivisions=2)
    fin(FINS, [(bx + hx * 0.3 * sc, by + hy * 0.3 * sc, bz + 0.3 * sc), (bx - hx * 0.35 * sc, by - hy * 0.35 * sc, bz + 0.3 * sc),
               (bx - hx * 0.45 * sc, by - hy * 0.45 * sc, bz + 0.8 * sc), (bx - hx * 0.2 * sc, by - hy * 0.2 * sc, bz + 0.62 * sc)])
    tx, ty, tz = pts[-1]
    for s in (-1.0, 1.0):                                         # the flukes, spread level
        fin(FINS, [(tx, ty, tz), (tx - hx * 0.25 * sc - hy * s * 0.55 * sc, ty - hy * 0.25 * sc + hx * s * 0.55 * sc, tz - 0.05),
                   (tx - hx * 0.4 * sc - hy * s * 0.45 * sc, ty - hy * 0.4 * sc + hx * s * 0.45 * sc, tz - 0.05), (tx - hx * 0.2 * sc, ty - hy * 0.2 * sc, tz)])
        fx, fy, fz = pts[3]
        fin(FINS, [(fx - hy * s * 0.3 * sc, fy + hx * s * 0.3 * sc, fz - 0.15 * sc), (fx - hx * 0.4 * sc - hy * s * 0.65 * sc, fy - hy * 0.4 * sc + hx * s * 0.65 * sc, fz - 0.4 * sc),
                   (fx - hx * 0.2 * sc - hy * s * 0.3 * sc, fy - hy * 0.2 * sc + hx * s * 0.3 * sc, fz - 0.2 * sc)])
    return pts


SPLASH = []
for k, (phi, u, lift, sc) in enumerate(((math.radians(-98.0), 8.0, 0.55, 1.7), (math.radians(-104.0), 8.6, 0.25, 1.6), (math.radians(-91.0), 8.8, -0.05, 1.5))):
    pts = dolphin(f'dolphin{k}', phi, u, lift, sc)
    for p in (pts[0], pts[-1]):                                   # the splash where it leaves and enters the water, heaped
        for j in range(6):
            a, d = rng.uniform(0.0, 2.0 * math.pi), rng.uniform(0.0, 0.3)
            SPLASH.append((PL.p(p[0] + d * math.cos(a), p[1] + d * math.sin(a), 0.03), rng.uniform(0.22, 0.38) * S, 0.6))


# ------------------------------------------------------------------ a blacktip reef shark cruising the lagoon's shallows
phi_s = math.radians(-58.0)
sx, sy = at_ring(phi_s, inner(phi_s) - 2.2)
sx1, sy1 = at_ring(phi_s + 0.02, inner(phi_s) - 2.2)
hx, hy = sx1 - sx, sy1 - sy
n = math.hypot(hx, hy)
hx, hy = hx / n, hy / n
sc = 1.8
prof = (0.04, 0.16, 0.24, 0.26, 0.22, 0.15, 0.08, 0.05)
spine = [(sx + hx * (0.5 - k / 7) * 1.7 * sc, sy + hy * (0.5 - k / 7) * 1.7 * sc, -0.55) for k in range(8)]
limb('shark', M['phShark'], [PL.p(*p) for p in spine], [r * sc for r in prof], segs=10)
mx, my, _ = spine[3]
fin(FINS, [(mx + hx * 0.15 * sc, my + hy * 0.15 * sc, -0.2), (mx - hx * 0.3 * sc, my - hy * 0.3 * sc, -0.2), (mx - hx * 0.3 * sc, my - hy * 0.3 * sc, 0.42 * sc)])
TIPS = bmesh.new()                                                # its fin's black tip, wrapping the fin a hair proud of it
tip = [(mx - hx * 0.21 * sc, my - hy * 0.21 * sc, 0.3 * sc), (mx - hx * 0.31 * sc, my - hy * 0.31 * sc, 0.3 * sc), (mx - hx * 0.31 * sc, my - hy * 0.31 * sc, 0.44 * sc)]
add_prism(TIPS, [TIPS.verts.new(PL.p(x - 0.015, y - 0.015, z)) for x, y, z in tip], [TIPS.verts.new(PL.p(x + 0.055, y + 0.055, z)) for x, y, z in tip])
tx, ty, _ = spine[-1]
fin(FINS, [(tx, ty, -0.55), (tx - hx * 0.35 * sc, ty - hy * 0.35 * sc, -0.21), (tx - hx * 0.2 * sc, ty - hy * 0.2 * sc, -0.55), (tx - hx * 0.3 * sc, ty - hy * 0.3 * sc, -0.88)])
for j in range(6):                                                # the ripple where its fin cuts the surface
    SPLASH.append((PL.p(mx - hx * (0.2 + 0.25 * j) * sc + (j % 2 - 0.5) * 0.3 * hy, my - hy * (0.2 + 0.25 * j) * sc - (j % 2 - 0.5) * 0.3 * hx, 0.02),
                   0.2 * S, 0.3))
finish('fins', FINS, M['phDolphin'])
finish('finTip', TIPS, M['phTip'])
blob_cloud('splash', M['phFoam'], SPLASH, subdivisions=2)


# ------------------------------------------------------------------ frigatebirds and boobies wheeling over the lagoon
def bird(name, x, y, z, h, span, kind, bank):
    """A seabird gliding: its body, its long wings bent at the wrist (a frigatebird's sharply, an M; a
    booby's straighter), banked a little in its turn; a frigatebird's forked tail."""
    c, s_ = math.cos(h), math.sin(h)
    loc = lambda f, l, up: (x + c * f - s_ * l, y + s_ * f + c * l, z + up + bank * l)
    dark = kind == 'frigate'
    body_mat = M['phFrigate'] if dark else M['phWhite']
    limb(name, body_mat, [PL.p(*loc(f, 0.0, 0.0)) for f in (0.55 * span / 2.2, 0.25 * span / 2.2, -0.1, -0.45 * span / 2.2)],
         [0.05 * span, 0.08 * span, 0.075 * span, 0.03 * span], segs=8)
    bm = bmesh.new()
    tips = bmesh.new()
    for sd in (-1.0, 1.0):
        half = span / 2
        if dark:
            pts = [(0.12, 0.0, 0.0), (0.2, 0.42 * half, 0.12 * half), (-0.05, 0.6 * half, 0.1 * half), (-0.45 * half, 1.0 * half, 0.02),
                   (-0.12, 0.55 * half, 0.06 * half), (-0.15, 0.0, 0.0)]
        else:
            pts = [(0.12, 0.0, 0.0), (0.12, 0.5 * half, 0.06 * half), (-0.08, 1.0 * half, 0.02), (-0.18, 0.5 * half, 0.04 * half), (-0.15, 0.0, 0.0)]
        add_prism(bm, [bm.verts.new(PL.p(*loc(f, sd * l, up))) for f, l, up in pts], [bm.verts.new(PL.p(*loc(f, sd * l, up - 0.03))) for f, l, up in pts])
        if not dark:                                              # a booby's dark wingtips
            tp = [(0.0, 0.82 * half, 0.025), (-0.08, 1.0 * half, 0.02), (-0.14, 0.8 * half, 0.026)]
            add_prism(tips, [tips.verts.new(PL.p(*loc(f, sd * l, up + 0.012))) for f, l, up in tp],
                      [tips.verts.new(PL.p(*loc(f, sd * l, up - 0.042))) for f, l, up in tp])
    finish(name + 'Wings', bm, body_mat)
    if dark:                                                      # the forked tail
        tail = bmesh.new()
        add_prism(tail, [tail.verts.new(PL.p(*loc(f, l, 0.0))) for f, l in ((-0.4 * span / 2.2, 0.0), (-0.95 * span / 2.2, 0.12 * span), (-0.7 * span / 2.2, 0.0),
                                                                             (-0.95 * span / 2.2, -0.12 * span))],
                     [tail.verts.new(PL.p(*loc(f, l, -0.03))) for f, l in ((-0.4 * span / 2.2, 0.0), (-0.95 * span / 2.2, 0.12 * span), (-0.7 * span / 2.2, 0.0),
                                                                            (-0.95 * span / 2.2, -0.12 * span))])
        finish(name + 'Tail', tail, body_mat)
    else:
        finish(name + 'Tips', tips, M['phFrigate'])
        blob_cloud(name + 'Beak', M['phBeak'], [(PL.p(*loc(0.7 * span / 2.2, 0.0, 0.0)), 0.035 * span * S, 0.8)], subdivisions=1)


for k, (x, y, z, h, span, kind, bank) in enumerate(((-4.0, 3.0, 10.5, 0.6, 3.6, 'frigate', 0.12), (3.5, 6.0, 11.5, 2.4, 3.8, 'frigate', -0.15),
                                                    (6.0, -2.5, 9.0, 3.6, 3.4, 'frigate', 0.1), (-1.0, -4.0, 8.0, 5.0, 2.6, 'booby', -0.1),
                                                    (-7.5, -1.0, 9.0, 1.2, 2.5, 'booby', 0.12), (1.5, 1.0, 7.5, 4.2, 2.4, 'booby', 0.08))):
    bird(f'bird{k}', x, y, z, h, span, kind, bank)

K.build({})

# turned a little, so the pass and the leaping dolphins face the camera
R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('phoenix-islands')

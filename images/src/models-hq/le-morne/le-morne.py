# Le Morne Brabant in the high-quality look (hq.py, parts.py), laid out in metres but the mountain drawn at a
# tenth of its height and cut like a museum model at the back: the massive basalt block, its one great sheer
# cliff facing the lagoon, bare and dark in the bands of its lava flows, cut by deep gullies, its columnar
# jointing showing at its foot, its ledges jutting out with grass and shrubs on them and in its gullies; its
# summit a broad crest tilted up to the right and falling away behind, scrub at the brink and forest behind;
# a lower forested shoulder to the left; the forested slopes below the cliff, dense and dark in their gullies,
# tall trees standing out of the canopy; the white beach curving round its foot under a line of casuarinas;
# the turquoise lagoon, palest over the sand, the surf breaking white on the reef, broken at the passes, and
# beyond it the deep blue where plumes of sand fan down off the shelf in the "underwater waterfall";
# kitesurfers on the lagoon, each on a board with its wake, its lines running up to an arched kite; a
# catamaran at anchor; on the lawn at the mountain's foot the Slave Route memorial, an open ring of standing
# basalt stones facing the sea; and people on the beach.
# The ground is one piece with the base (ground_tile): the sea runs out over the edge.
# Run: blender -b --factory-startup -P le-morne.py -- le-morne-1024.png 1024 le-morne.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.02)
S = PL.S
rng = random.Random(2046)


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


def basalt(name, base, light):
    """Le Morne's basalt: dark grey-brown in the bands of its lava flows, each a few metres thick and
    its own shade, darker in patches where the water runs, rusty in places and green with moss in the
    damp."""
    mat = cavity(material(name, base, 0.85, vary=light, vary_scale=12, bump=0.7, bump_scale=400), 0.03, 0.4)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    bed = n.new('ShaderNodeMath')
    bed.operation = 'MULTIPLY_ADD'
    l.new(sep.outputs['Z'], bed.inputs[0])
    bed.inputs[1].default_value = 1.0 / (3.5 * S)
    l.new(ranged(mat, noise(mat, 10.0, 0.3), 0.3, 0.7, 0.8), bed.inputs[2])
    fl = n.new('ShaderNodeMath')
    fl.operation = 'FLOOR'
    l.new(bed.outputs[0], fl.inputs[0])
    wn = n.new('ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '1D'
    l.new(fl.outputs[0], wn.inputs['W'])
    mix_in(mat, ranged(mat, wn.outputs['Value'], 0.3, 1.0, 0.5), '#433d37')
    mix_in(mat, ranged(mat, noise(mat, 4.0, 2.0), 0.6, 0.72, 0.5), '#34302c')
    mix_in(mat, ranged(mat, noise(mat, 5.0, 1.0), 0.6, 0.7, 0.4), '#7a6450')
    mix_in(mat, ranged(mat, noise(mat, 2.0, 1.0, 4.0), 0.6, 0.72, 0.6), '#4d6436')
    return mat


def sea(name):
    """The sea, its colour following the mesh's 'depth' attribute: its red the depth (0 at the beach,
    about 0.4 at the reef, 1 far out), palest over the sand and deepening through turquoise to blue; its
    green the white surf; its blue the pale streaks of sand pouring off the shelf."""
    mat = material(name, '#5fd6d2', 0.15, bump=0.06, bump_scale=60, coat=0.25)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'depth'
    sep = n.new('ShaderNodeSeparateColor')
    l.new(att.outputs['Color'], sep.inputs['Color'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    stops = ((0.0, '#d4f4ec'), (0.04, '#9fe9df'), (0.14, '#5ed6d2'), (0.32, '#34bfcf'), (0.45, '#2aa6c8'), (0.6, '#1e78b6'), (1.0, '#13428c'))
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, col in stops[1:-1]:
        els.new(pos).color = lin(col)
    l.new(sep.outputs['Red'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    mix_in(mat, sep.outputs['Blue'], '#58b9d2')
    mix_in(mat, sep.outputs['Green'], '#f6fcfa')
    return mat


M['lmSea'] = sea('lmSea')
M['lmSand'] = material('lmSand', '#f2ecdd', 0.9, vary='#e9e1cd', vary_scale=5, bump=0.3, bump_scale=500)
M['lmSandWet'] = material('lmSandWet', '#d8cfb9', 0.55, vary='#cfc6ae', vary_scale=10, bump=0.2, bump_scale=500)
M['lmFloor'] = material('lmFloor', '#5a6238', 0.95, vary='#4f5832', vary_scale=16, bump=0.6, bump_scale=400)
M['lmBasalt'] = basalt('lmBasalt', '#5d554d', '#675e55')
M['lmBasaltDark'] = basalt('lmBasaltDark', '#4c4640', '#554e47')
M['lmLawn'] = material('lmLawn', '#86a24e', 0.9, vary='#7a9646', vary_scale=20, bump=0.3, bump_scale=400)
M['lmSide1'] = material('lmSide1', '#b3a688', 0.95, vary='#a6997c', vary_scale=20, bump=0.4, bump_scale=300)
M['lmSide2'] = material('lmSide2', '#9d9074', 0.95, vary='#908468', vary_scale=20, bump=0.4, bump_scale=300)
M['lmSeaCut'] = material('lmSeaCut', '#1d8fb3', 0.3, vary='#2296b8', vary_scale=8, coat=0.2)
M['lmFoam'] = material('lmFoam', '#f4fbf9', 0.4)
M['lmStone'] = cavity(material('lmStone', '#55504a', 0.8, vary='#4a4540', vary_scale=20, bump=0.6, bump_scale=300), 0.02, 0.5)
M['lmBoard'] = material('lmBoard', '#2b3540', 0.4)
M['lmLine'] = material('lmLine', '#3b3f44', 0.5)
M['lmHull'] = material('lmHull', '#f3f4f1', 0.35, vary='#e9eae6', vary_scale=10)
M['lmNet'] = material('lmNet', '#3a424c', 0.8)
M['lmSail'] = material('lmSail', '#f7f6f0', 0.6, sss=0.05)
M['lmSteel'] = material('lmSteel', '#c4c9ce', 0.3, metallic=0.8)
M['lmBark'] = material('lmBark', '#6e5f50', 0.9, vary='#5f5245', vary_scale=40, bump=0.6, bump_scale=200)
M['lmCasuarina'] = material('lmCasuarina', '#55694a', 0.85, vary='#61755a', vary_scale=30, bump=0.7, bump_scale=300)
M['lmCasuarina2'] = material('lmCasuarina2', '#4a5e42', 0.85, vary='#566a4c', vary_scale=30, bump=0.7, bump_scale=300)
M['lmShrub'] = material('lmShrub', '#45683a', 0.85, vary='#517544', vary_scale=40, bump=0.6, bump_scale=300)
M['lmShrubOlive'] = material('lmShrubOlive', '#6b7a44', 0.85, vary='#77864c', vary_scale=40, bump=0.6, bump_scale=300)
KITES = [material(f'lmKite{k}', c, 0.5) for k, c in enumerate(('#f4c430', '#2d7fd3', '#33b07a', '#f08a24', '#7a55c8'))]
KITE_EDGES = [material(f'lmKiteEdge{k}', c, 0.5) for k, c in enumerate(('#2b3440', '#f4f2ea', '#2b3440', '#2b3440', '#f4f2ea'))]
LEAVES = [material(f'lmLeaf{k}', c, 0.9, vary=v, vary_scale=8, bump=0.8, bump_scale=150)
          for k, (c, v) in enumerate((('#2f5a2a', '#28502a'), ('#3d6a2e', '#335f29'), ('#4a7432', '#3f692d'), ('#5a7c34', '#4d6f2e')))]


# ------------------------------------------------------------------ the plan: u across, v away from the camera
def xy(u, v):
    return 0.7071 * (u + v), 0.7071 * (v - u)


def uv(x, y):
    return 0.7071 * (x - y), 0.7071 * (x + y)


def P(u, v, z):
    return PL.p(*xy(u, v), z)


def nz2(u, v, f, seed):
    return mnoise.noise(Vector((u * f, v * f, seed)))


MEM = (-44.0, -2.0)               # the Slave Route memorial
BEACH = 7.0
SH = (-52.0, 32.0)                # the lower shoulder to the left


def shore_v(u):
    return -14.0 + 0.0045 * u * u - 1.8 * math.sin(u / 11.0) + 0.8 * mnoise.noise(Vector((u * 0.05, 0.0, 4.0)))


def sea_d(u, v):
    """How far out to sea a point is (negative on land)."""
    return shore_v(u) - v


def reef_v(u):
    return -50.0 + 0.004 * u * u + 2.2 * math.sin(u / 13.0)


GULLIES = ((-27.0, 3.0, 3.5), (-6.0, 4.5, 5.0), (9.0, 2.0, 2.5))   # the great cliff's gullies: (u, half its width, depth)


def gully(u):
    """How far back the great cliff is cut at u by its gullies, in metres: three, V-shaped, each its own
    width and depth."""
    return max(dp * (1 - sst(0.0, hw, abs(u - cu + 0.6 * math.sin(u * 0.7)))) for cu, hw, dp in GULLIES)


def cliff_v(u):
    """The foot of the great cliff facing the lagoon: bowed a little, stepping out in buttresses and cut
    back in its gullies."""
    return (15.0 + 0.008 * (u + 4.0) ** 2 + 2.5 * mnoise.noise(Vector((u * 0.09, 2.0, 2.0))) + 1.0 * mnoise.noise(Vector((u * 0.3, 3.0, 3.0)))
            + gully(u))


def block_d(u, v):
    """How far inside the monolith's block a point is (negative outside): the great cliff in front, steep
    flanks to the sides, narrowing to the left towards the shoulder."""
    return min(v - cliff_v(u), 0.5 * (u + 36.0 + 0.25 * (v - 15.0)), 0.5 * (28.0 - 0.15 * (v - 15.0) - u))


def crest(u, v):
    """The summit: highest just behind the cliff's brink, tilted up to the right and falling away behind,
    its skyline ragged."""
    back = max(0.0, v - cliff_v(u) - 3.0)
    return 54.0 + 0.06 * u - 0.5 * back + 2.0 * nz2(u, v, 0.07, 3.0) + 1.0 * nz2(u, v, 0.22, 4.0)


def slope_gully(u):
    """The gullies running down the forested slopes below."""
    return sst(0.55, 0.95, math.cos(u * 0.32 + 1.5 * mnoise.noise(Vector((u * 0.04, 5.0, 5.0)))))


def mountain(u, v):
    bd = block_d(u, v)
    out = max(0.0, -bd)
    low = 2.0 + 20.0 * (1 - sst(0.0, 30.0, out)) ** 1.5 - 1.8 * slope_gully(u) * sst(1.0, 6.0, out) + 0.8 * nz2(u, v, 0.12, 6.0) * sst(1.0, 4.0, out)
    top = crest(u, v)
    block = low + (top - low) * sst(-1.0, 0.4, bd)
    d = math.hypot((u - SH[0]) / 1.4, v - SH[1]) + 1.5 * nz2(u, v, 0.1, 7.0)
    shoulder = (30.0 + 1.5 * nz2(u, v, 0.15, 8.0) - 0.2 * (v - SH[1])) * (1 - sst(8.0, 16.0, d))
    return max(block, shoulder, low)


def height(u, v):
    s = sea_d(u, v)
    if s > 0.0:
        return 0.0
    low = 0.9 * sst(0.0, -BEACH, s) + 0.4 * sst(-BEACH, -BEACH - 4.0, s) + 0.25 * nz2(u, v, 0.15, 5.0) * sst(-BEACH, -BEACH - 3.0, s)
    return max(low, mountain(u, v) * sst(-3.0, -10.0, s) * sst(9.0, 16.0, math.hypot(u - MEM[0], v - MEM[1])))   # the memorial's lawn kept level


def world_h(x, y):
    return height(*uv(x / S, y / S)) * S


def pick(z, nz, x, y):
    u, v = uv(x / S, y / S)
    s = sea_d(u, v)
    if s > 0.0:
        return 0
    if s > -0.8:
        return 2
    if s > -BEACH + 1.0 * nz2(u, v, 0.3, 6.0):
        return 1
    if math.hypot(u - MEM[0], v - MEM[1]) < 10.0 + nz2(u, v, 0.3, 7.0):
        return 5
    if nz < 0.55 and z / S > 6.0:
        return 4
    return 3


def side(z, x, y):
    u, v = uv(x / S, y / S)
    if sea_d(u, v) > 0.0 and z > -1.1 * S:
        return 8
    if z / S > 3.0:
        return 4 if int(z / S / 5.0) % 2 == 0 else 9
    return 6 if int(z / S / 0.6) % 2 == 0 else 7


land = ground_tile(world_h, [M['lmSea'], M['lmSand'], M['lmSandWet'], M['lmFloor'], M['lmBasalt'], M['lmLawn'], M['lmSide1'], M['lmSide2'],
                             M['lmSeaCut'], M['lmBasaltDark']], pick, rings=360, segs=1100, side=side, side_rows=30)
FALL = (34.0, -112.0)             # where the plumes of sand pouring off the shelf seem to fall to
depth = land.data.color_attributes.new('depth', 'FLOAT_COLOR', 'POINT')
for vert, c in zip(land.data.vertices, depth.data):
    u, v = uv(vert.co.x / S, vert.co.y / S)
    s = sea_d(u, v)
    if s > 0.0:                                                        # the rest stay 0: dry land
        rd = v - reef_v(u)
        k = 0.05 + 0.35 * sst(0.0, 16.0, s) if rd > 0.0 else 0.5 + 0.5 * sst(0.0, 16.0, -rd)
        surf = (1 - sst(0.5, 2.2, abs(rd + 0.6) + 0.6 * nz2(u, v, 0.2, 30.0))) * sst(-0.3, 0.05, nz2(u, v, 0.06, 31.0))
        surf = max(surf, 0.6 * (1 - sst(0.15, 0.8, s)))
        a = math.atan2(v - FALL[1], u - FALL[0])
        dist = math.hypot(u - FALL[0], v - FALL[1])
        plume = (sst(0.1, 0.95, math.cos(a * 9.0 + 1.2 * nz2(u, v, 0.03, 32.0)) + 0.3 * nz2(u, v, 0.12, 33.0)) * sst(-2.0, -8.0, rd)
                 * sst(25.0, 58.0, dist) * sst(2.0, 18.0, u))                    # broad plumes of sand fanning down into the deep
        c.color = (k, surf, 0.55 * plume, 1.0)
K = Kit(PL)


# ------------------------------------------------------------------ the surf on the reef
SURF = []
for i in range(220):
    u = -74.0 + i * 0.68
    v = reef_v(u) - 0.6
    if PL.r(*xy(u, v)) > PL.reach - 1.5 or nz2(u, v, 0.06, 31.0) < -0.1:
        continue
    SURF.append((P(u + rng.uniform(-0.2, 0.2), v + rng.uniform(-0.4, 0.4), 0.0), rng.uniform(0.7, 1.2) * S, 0.35))
blob_cloud('lmSurf', M['lmFoam'], SURF, subdivisions=2)


# ------------------------------------------------------------------ the great cliff's ledges and its columns of basalt
def face_v(u, z):
    """Where the great cliff's face stands at u, z metres up (halving)."""
    lo, hi = cliff_v(u) - 4.0, cliff_v(u) + 2.0
    for _ in range(18):
        mid = (lo + hi) / 2
        if height(u, mid) < z:
            lo = mid
        else:
            hi = mid
    return lo


ledges, GREEN = bmesh.new(), []
for zl in (30.0, 38.0, 46.0):                                          # broken ledges, sloping as the flows do
    prev = None
    for i in range(110):
        u = -34.0 + 0.55 * i
        if gully(u) > 0.5 or nz2(u, zl, 0.07, 20.0) < -0.05 or crest(u, cliff_v(u) + 1.0) < zl + 3.0:
            prev = None
            continue
        vf = face_v(u, zl)
        out = 1.9 + 0.5 * nz2(u, zl, 0.3, 21.0)
        dz = 1.5 * nz2(u, zl, 0.06, 22.0)
        quad = [ledges.verts.new(P(u, vf + 0.8, zl + dz)), ledges.verts.new(P(u, vf - out, zl + dz)),
                ledges.verts.new(P(u, vf - out, zl + dz - 1.0)), ledges.verts.new(P(u, vf + 0.8, zl + dz - 1.0))]
        if prev:
            for k in range(3):
                ledges.faces.new((prev[k], quad[k], quad[k + 1], prev[k + 1]))
        prev = quad
        if nz2(u, zl, 0.2, 23.0) > -0.1:                               # grass and shrubs only on the ledges
            GREEN.append((P(u, vf - rng.uniform(0.2, out), zl + dz + 0.1), rng.uniform(0.6, 1.1) * S, 0.5))
finish('lmLedges', ledges, M['lmBasaltDark'], smooth_sides=False)
for i in range(500):                                                   # and in the gullies, thickest low down
    u = rng.uniform(-34.0, 26.0)
    if gully(u) < 1.0:
        continue
    z = 22.0 + 30.0 * rng.random() ** 1.6
    if z > crest(u, cliff_v(u) + 1.0) - 1.0:
        continue
    GREEN.append((P(u, face_v(u, z) - 0.5, z), rng.uniform(0.7, 1.4) * S, 0.7))
blob_cloud('lmCliffGreen', M['lmShrub'], GREEN, subdivisions=2)
cols = bmesh.new()
for row in range(4):                                                   # columnar jointing showing at the cliff's foot: packed columns, stepping down
    for k in range(12 - 2 * row):
        u = 2.0 + row * 0.95 + k * 1.9
        vf = face_v(u, 24.0) - 0.9 - 1.65 * row
        z0 = height(u, vf) - 1.0
        top = 29.5 - 2.2 * row + 1.4 * math.sin(k * 1.9 + row) + rng.uniform(-0.6, 0.6)
        ring0 = [cols.verts.new(P(u + 1.1 * math.cos(j * math.pi / 3), vf + 1.1 * math.sin(j * math.pi / 3), z0)) for j in range(6)]
        ring1 = [cols.verts.new(P(u + 1.1 * math.cos(j * math.pi / 3), vf + 1.1 * math.sin(j * math.pi / 3), top + 0.3 * math.cos(j))) for j in range(6)]
        for j in range(6):
            cols.faces.new((ring0[j], ring0[(j + 1) % 6], ring1[(j + 1) % 6], ring1[j]))
        cols.faces.new(ring1)
finish('lmColumns', cols, M['lmBasaltDark'], smooth_sides=False)


# ------------------------------------------------------------------ the forest: dense and dark in the gullies, scrub at the cliff's brink, emergents
CROWNS = ([], [], [], [])
SCRUB, EMERGENT = [], []
TRUNKS = bmesh.new()
for gu in range(-21, 22):
    for gv in range(-6, 22):
        u, v = gu * 3.5 + rng.uniform(-1.3, 1.3), gv * 3.5 + rng.uniform(-1.3, 1.3)
        if PL.r(*xy(u, v)) > PL.reach - 6.5 or sea_d(u, v) > -BEACH - 2.5 or math.hypot(u - MEM[0], v - MEM[1]) < 12.0:
            continue
        z = height(u, v)
        if math.hypot(height(u + 0.8, v) - height(u - 0.8, v), height(u, v + 0.8) - height(u, v - 0.8)) > 4.0 or z < 1.5:
            continue                                                   # nothing on the cliffs' faces
        bd = block_d(u, v)
        if bd > -0.5 and v - cliff_v(u) < 9.0:                          # thin, low scrub near the brink
            if rng.random() < 0.5:
                SCRUB.append((P(u, v, z + 0.4), rng.uniform(0.8, 1.6) * S, 0.6))
            continue
        g = slope_gully(u) * sst(-1.0, -4.0, bd)
        if rng.random() < 0.35 * (1 - g) and bd < 0.0:                   # the ridges between the gullies thinner
            continue
        r = rng.uniform(2.0, 3.2) + 0.6 * g
        if rng.random() < 0.07 and bd < -2.0:                          # a tall emergent tree standing out of the canopy on the slopes
            r = rng.uniform(4.2, 5.2)
            EMERGENT.append((P(u, v, z + r + 4.0), r * S, 0.6))
            ring0 = [TRUNKS.verts.new(P(u + 0.5 * math.cos(j * math.pi / 3), v + 0.5 * math.sin(j * math.pi / 3), z)) for j in range(6)]
            ring1 = [TRUNKS.verts.new(P(u + 0.3 * math.cos(j * math.pi / 3), v + 0.3 * math.sin(j * math.pi / 3), z + r + 3.0)) for j in range(6)]
            for j in range(6):
                TRUNKS.faces.new((ring0[j], ring0[(j + 1) % 6], ring1[(j + 1) % 6], ring1[j]))
            continue
        shade = 0 if g > 0.5 else rng.randrange(1, 4)                  # darkest in the gullies
        CROWNS[shade].append((P(u, v, z + r * 0.9), r * S, 0.75))
        a = rng.uniform(0.0, 2 * math.pi)
        CROWNS[shade].append((P(u + 0.6 * r * math.cos(a), v + 0.6 * r * math.sin(a), z + r * 0.5), r * 0.7 * S, 0.7))
finish('lmEmergentTrunks', TRUNKS, M['lmBark'], smooth_sides=True)
blob_cloud('lmEmergents', LEAVES[2], EMERGENT, subdivisions=2)
blob_cloud('lmScrub', M['lmShrubOlive'], SCRUB, subdivisions=2)
for k, blobs in enumerate(CROWNS):
    blob_cloud(f'lmCrowns{k}', LEAVES[k], blobs, subdivisions=2)


# ------------------------------------------------------------------ the casuarinas along the beach
CAS = {'lmCasuarina': [], 'lmCasuarina2': []}
TRUNKS = bmesh.new()
u = -74.0
while u < 74.0:
    u += rng.uniform(3.5, 6.0)
    v = shore_v(u) + BEACH - 1.0 + rng.uniform(0.0, 3.0)
    if PL.r(*xy(u, v)) > PL.reach - 3.0 or math.hypot(u - MEM[0], v - MEM[1]) < 11.0:
        continue
    h = rng.uniform(9.0, 13.0)
    lean = rng.uniform(0.3, 1.2)
    z0 = height(u, v) - 0.3
    top = (u + rng.uniform(-0.5, 0.5), v - lean, z0 + h)
    ring0 = [TRUNKS.verts.new(P(u + 0.22 * math.cos(2 * math.pi * j / 6), v + 0.22 * math.sin(2 * math.pi * j / 6), z0)) for j in range(6)]
    ring1 = [TRUNKS.verts.new(P(top[0] + 0.1 * math.cos(2 * math.pi * j / 6), top[1] + 0.1 * math.sin(2 * math.pi * j / 6), top[2] - 1.0)) for j in range(6)]
    for j in range(6):
        TRUNKS.faces.new((ring0[j], ring0[(j + 1) % 6], ring1[(j + 1) % 6], ring1[j]))
    mat = rng.choice(tuple(CAS))
    for j in range(rng.randint(4, 6)):                                 # a tall, loose, drooping crown
        f = rng.uniform(0.45, 1.0)
        CAS[mat].append((P(u + (top[0] - u) * f + rng.uniform(-1.0, 1.0), v + (top[1] - v) * f + rng.uniform(-1.0, 1.0), z0 + h * f - 0.5),
                         rng.uniform(1.3, 2.1) * S, 1.25))
finish('lmCasTrunks', TRUNKS, M['lmBark'], smooth_sides=True)
for mat, blobs in CAS.items():
    blob_cloud(mat + 'Crowns', M[mat], blobs, subdivisions=2)


# ------------------------------------------------------------------ the Slave Route memorial: a ring of standing stones facing the sea
for k in range(11):
    a = math.radians(-10.0 + 200.0 * k / 10)                           # an open ring, its gap towards the sea
    su, sv = MEM[0] + 6.0 * math.cos(a), MEM[1] + 6.0 * math.sin(a)
    h = 2.2 + 0.8 * (0.5 + 0.5 * math.sin(a))
    x, y = xy(su, sv)
    K.turned_box('stone', x, y, 1.3, 0.5, height(su, sv) - 0.2, height(su, sv) + h, a + math.radians(45.0))     # broadside to the ring's middle


# ------------------------------------------------------------------ the kitesurfers
WIND = (0.92, 0.38)               # the trade wind, blowing along the shore
LAT = (-WIND[1], WIND[0])
BOARD_A = math.atan2(xy(*LAT)[1], xy(*LAT)[0])                         # the boards point across the wind


def kite(k, ru, rv, ride):
    """A kitesurfer's kite flying downwind of the rider at (ru, rv): an arched wing with its inflated
    leading edge, and the two lines running down to the bar; the board under the rider and the wake
    trailing behind as they ride across the wind (ride = 1 or -1)."""
    cu, cv, cz = ru + WIND[0] * 10.0, rv + WIND[1] * 10.0, 10.5
    bm = bmesh.new()
    edge, prev = [], None
    for i in range(15):
        t = -1.15 + 2.3 * i / 14
        lu, lv, lz = cu + LAT[0] * 4.0 * math.sin(t), cv + LAT[1] * 4.0 * math.sin(t), cz + 4.0 * math.cos(t) - 4.0
        c = 1.9 * (1 - 0.55 * (t / 1.15) ** 2)
        pair = [bm.verts.new(P(lu, lv, lz)), bm.verts.new(P(lu + WIND[0] * c, lv + WIND[1] * c, lz - 0.35 * c))]
        if prev:
            bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
        prev = pair
        edge.append(P(lu, lv, lz + 0.05))
    finish(f'lmKite{k}', bm, KITES[k], smooth_sides=True)
    tube(f'lmKiteEdge{k}', KITE_EDGES[k], edge, 0.16 * S)
    bar = (ru + WIND[0] * 0.4, rv + WIND[1] * 0.4, 1.15)
    for j, tip in enumerate((edge[0], edge[-1])):
        tube(f'lmKiteLine{k}_{j}', M['lmLine'], [P(*bar), tip], 0.05 * S)
    K.turned_box('kiteboard', *xy(ru, rv), 1.4, 0.42, 0.0, 0.08, BOARD_A)
    return [(P(ru - ride * LAT[0] * (1.2 + 1.1 * j), rv - ride * LAT[1] * (1.2 + 1.1 * j), 0.0), (0.55 - 0.06 * j) * S, 0.3) for j in range(6)]


RIDERS = ((-30.0, -30.0, 1), (-13.0, -40.0, -1), (6.0, -29.0, 1), (24.0, -40.0, -1), (-2.0, -46.0, 1))
WAKES = []
for k, (ru, rv, ride) in enumerate(RIDERS):
    WAKES += kite(k, ru, rv, ride)
blob_cloud('lmWakes', M['lmFoam'], WAKES, subdivisions=2)


# ------------------------------------------------------------------ the catamaran at anchor
CAT = (34.0, -24.0)
CA = math.radians(-20.0)


def cat_point(du, dv, z):
    return P(CAT[0] + math.cos(CA) * du - math.sin(CA) * dv, CAT[1] + math.sin(CA) * du + math.cos(CA) * dv, z)


for side_ in (-1, 1):                                                  # two slender hulls, pointed at the bow
    bm = bmesh.new()
    secs = []
    for i in range(13):
        s = i / 12
        du = (s - 0.5) * 8.5
        half = 0.4 * math.sin(math.pi * min(1.0, 0.15 + 0.9 * s)) ** 0.6 + 0.02
        secs.append([bm.verts.new(cat_point(du, side_ * 1.7 + half * w, z)) for w, z in ((-1.0, 0.75), (-0.9, 0.1), (0.0, -0.25), (0.9, 0.1), (1.0, 0.75))])
    for s0, s1 in zip(secs, secs[1:]):
        for j in range(4):
            bm.faces.new((s0[j], s1[j], s1[j + 1], s0[j + 1]))
    bm.faces.new(list(reversed(secs[0])))
    bm.faces.new(secs[-1])
    finish(f'lmCatHull{side_ + 1}', bm, M['lmHull'], smooth_sides=True)
net = bmesh.new()
quad = [net.verts.new(cat_point(du, dv, 0.8)) for du, dv in ((-1.0, -1.6), (2.6, -1.6), (2.6, 1.6), (-1.0, 1.6))]
net.faces.new(quad)
finish('lmCatNet', net, M['lmNet'], smooth_sides=False)
for du in (-1.2, 2.8):
    tube(f'lmCatBeam{du}', M['lmHull'], [cat_point(du, -1.8, 0.8), cat_point(du, 1.8, 0.8)], 0.12 * S)
tube('lmCatMast', M['lmSteel'], [cat_point(1.0, 0.0, 0.8), cat_point(1.0, 0.0, 11.0)], 0.08 * S)
sail = bmesh.new()
sail.faces.new([sail.verts.new(cat_point(*q)) for q in ((0.9, 0.0, 1.6), (0.9, 0.0, 10.6), (-3.2, 0.3, 1.7))])
sail.faces.new([sail.verts.new(cat_point(*q)) for q in ((1.2, 0.0, 9.6), (4.0, 0.0, 1.0), (1.2, -0.1, 1.2))])
finish('lmCatSails', sail, M['lmSail'], smooth_sides=False)


# ------------------------------------------------------------------ people: on the beach, at the memorial, riding the kites
spots = []
for u in (-24.0, -20.5, -4.0, 9.0, 12.0, 28.0):
    v = shore_v(u) + rng.uniform(1.5, 4.5)
    spots.append((u, v, height(u, v)))
for du, dv in ((0.0, -2.0), (1.5, 0.5), (-2.0, 1.0)):
    spots.append((MEM[0] + du, MEM[1] + dv, height(MEM[0] + du, MEM[1] + dv)))
spots += [(ru, rv, 0.08) for ru, rv, _ in RIDERS]
K.people([(*xy(u, v), z) for u, v, z in spots], PL.people_scale(), seed=2046)
K.build({'stone': M['lmStone'], 'kiteboard': M['lmBoard']})
render('le-morne')

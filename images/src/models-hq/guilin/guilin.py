# Guilin and the Li River in the high-quality look (hq.py, parts.py), laid out in metres: the Li River
# winding across the tile between karst hills, steep sugarloaves broad at the foot and rounded at the
# summit, some leaning, standing in receding rows along the river; clothed in forest, a velvety shell of
# small crowns following the rock, bare grey limestone showing on their steepest faces toward the river
# in patches and bands, softly streaked by the rain. Near the front Elephant Trunk Hill, the city's
# emblem: the elephant's wooded back, its head, its trunk a thick column of bare rock dropping into the
# river, the big round Water Moon Cave between trunk and leg with the river running through it, the
# Puxian Pagoda on its back. On the near bank a double-eaved hexagonal pavilion on its stone platform,
# its columns, painted brackets and up-curled eaves, steps and a flagged path down to a landing; on the
# river bamboo rafts with their upturned bows, poled by their raftsmen, one with visitors under a
# parasol, the fisherman's with his cormorants; water buffalo in the shallows; bamboo clumps along the
# banks and groves between the hills.
# Run: blender -b --factory-startup -P guilin.py -- guilin-1024.png 1024 guilin.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise, kdtree
from mathutils.bvhtree import BVHTree

setup(base=False)
PL = Plan(0.012, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(250022)


def cliff_rock():
    """Grey karst limestone, mottled, with soft lighter streaks and a few ochre stains where the rain
    runs down it."""
    mat = material('gnRock', '#8f8c84', 0.9, vary='#9a978e', vary_scale=0.25 / S, bump=0.6, bump_scale=0.8 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    src = col.links[0].from_socket
    coord = n.new('ShaderNodeTexCoord')
    for colour, across, down, lo, hi, amount in (('#cbc8bf', 2.5, 28.0, 0.5, 0.72, 0.65), ('#b39a74', 8.0, 22.0, 0.58, 0.74, 0.4)):
        stretch = n.new('ShaderNodeVectorMath')
        stretch.operation = 'MULTIPLY'
        stretch.inputs[1].default_value = (1.0 / (across * S), 1.0 / (across * S), 1.0 / (down * S))
        l.new(coord.outputs['Object'], stretch.inputs[0])
        tex = n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0
        tex.inputs['Detail'].default_value = 4.0
        l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
        ramp = n.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = lo, (0.0, 0.0, 0.0, 1.0)
        ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = hi, (amount, amount, amount, 1.0)
        l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'MIX'
        l.new(ramp.outputs['Color'], mix.inputs['Factor'])
        l.new(src, mix.inputs[6])
        mix.inputs[7].default_value = lin(colour)
        src = mix.outputs[2]
    l.new(src, col)
    return cavity(mat, 2.0 * S, 0.7)


def hill_material():
    """A karst hill's one material: its forest, a velvety green in grouped tones, and where the hill's
    'forest' attribute falls away its bare limestone; the attribute runs smoothly between the mesh's
    points, so the forest's edge is a smooth line and not the mesh's grid."""
    mat = cliff_rock()
    n, l = mat.node_tree.nodes, mat.node_tree.links
    rock = n['Principled BSDF']
    wood = n.new('ShaderNodeBsdfPrincipled')
    wood.inputs['Roughness'].default_value = 0.92
    coord = n.new('ShaderNodeTexCoord')
    tone = n.new('ShaderNodeTexNoise')
    tone.inputs['Scale'].default_value = 0.06 / S
    tone.inputs['Detail'].default_value = 6.0
    l.new(coord.outputs['Object'], tone.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.38, lin('#3f6a33')
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.72, lin('#577f3f')
    l.new(tone.outputs['Fac'], ramp.inputs['Fac'])
    ao = n.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = 2.0 * S
    shade = n.new('ShaderNodeValToRGB')
    shade.color_ramp.elements[0].color = (0.62, 0.62, 0.62, 1.0)
    l.new(ao.outputs['AO'], shade.inputs['Fac'])
    dark = n.new('ShaderNodeMix')
    dark.data_type = 'RGBA'
    dark.blend_type = 'MULTIPLY'
    dark.inputs['Factor'].default_value = 1.0
    l.new(ramp.outputs['Color'], dark.inputs[6])
    l.new(shade.outputs['Color'], dark.inputs[7])
    l.new(dark.outputs[2], wood.inputs['Base Color'])
    btex = n.new('ShaderNodeTexNoise')
    btex.inputs['Scale'].default_value = 0.7 / S
    btex.inputs['Detail'].default_value = 10.0
    l.new(coord.outputs['Object'], btex.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.7
    bump.inputs['Distance'].default_value = 0.002
    l.new(btex.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], wood.inputs['Normal'])
    attr = n.new('ShaderNodeAttribute')
    attr.attribute_name = 'forest'
    edge = n.new('ShaderNodeMapRange')
    edge.inputs['From Min'].default_value, edge.inputs['From Max'].default_value = 0.45, 0.55
    l.new(attr.outputs['Fac'], edge.inputs['Value'])
    mix = n.new('ShaderNodeMixShader')
    l.new(edge.outputs['Result'], mix.inputs['Fac'])
    l.new(rock.outputs['BSDF'], mix.inputs[1])
    l.new(wood.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], n['Material Output'].inputs['Surface'])
    return mat


def ground_and_river():
    """The ground's one material: the grass, and where the ground's 'water' attribute says so the Li
    River's jade-green water, matte, paler by the banks and deeper green in the stream (its 'deep'
    attribute); the attributes run smoothly between the ground's points, so the waterline is a smooth
    curve and not the ground's grid."""
    mat = material('gnGround', '#86a35a', 0.9, vary='#7d9b53', vary_scale=0.05 / S, bump=0.3, bump_scale=0.8 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    water = n.new('ShaderNodeBsdfPrincipled')
    water.inputs['Roughness'].default_value = 0.5
    deep = n.new('ShaderNodeAttribute')
    deep.attribute_name = 'deep'
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#6a9686')
    ramp.color_ramp.elements[1].color = lin('#456f61')
    l.new(deep.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], water.inputs['Base Color'])
    wetness = n.new('ShaderNodeAttribute')
    wetness.attribute_name = 'water'
    edge = n.new('ShaderNodeMapRange')
    edge.inputs['From Min'].default_value, edge.inputs['From Max'].default_value = 0.46, 0.54
    l.new(wetness.outputs['Fac'], edge.inputs['Value'])
    mix = n.new('ShaderNodeMixShader')
    l.new(edge.outputs['Result'], mix.inputs['Fac'])
    l.new(n['Principled BSDF'].outputs['BSDF'], mix.inputs[1])
    l.new(water.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], n['Material Output'].inputs['Surface'])
    return mat


M['gnHill'] = hill_material()
CROWN = [material(f'gnCrown{k}', c, 0.85, vary=v, vary_scale=0.12 / S, bump=0.45, bump_scale=0.45 / S)
         for k, (c, v) in enumerate((('#3a632f', '#426c36'), ('#477337', '#4f7c3d'), ('#5a8240', '#628a46')))]
BAMBOO = [material('gnBamboo', '#6f9a43', 0.85, vary='#7aa54b', vary_scale=0.15 / S, bump=0.5, bump_scale=0.4 / S),
          material('gnBamboo2', '#5d873a', 0.85, vary='#679242', vary_scale=0.15 / S, bump=0.5, bump_scale=0.4 / S)]
M['gnGround'] = ground_and_river()
M['gnStone'] = cavity(material('gnStone', '#bdb6a6', 0.85, vary='#b1aa9a', vary_scale=0.3 / S, bump=0.3, bump_scale=2.0 / S), 0.6 * S, 0.6)
M['gnPagoda'] = cavity(material('gnPagoda', '#d3ccbc', 0.85, vary='#c6bfaf', vary_scale=0.3 / S), 0.5 * S, 0.55)
M['gnTimber'] = material('gnTimber', '#5b4434', 0.7)
M['gnPaint'] = material('gnPaint', '#3f706b', 0.6)
M['gnGold'] = material('gnGold', '#c3a45c', 0.5)
M['gnTile'] = cavity(material('gnTile', '#5f6668', 0.75, vary='#575e60', vary_scale=0.5 / S), 0.4 * S, 0.55)
M['gnRidge'] = material('gnRidge', '#8e9394', 0.7)
M['gnPlaster'] = material('gnPlaster', '#e6e0d2', 0.85)
M['gnRaft'] = material('gnRaft', '#c8b27a', 0.75, vary='#b9a36c', vary_scale=0.6 / S)
M['gnCanopy'] = material('gnCanopy', '#3f6e9e', 0.7)
M['gnBuffalo'] = material('gnBuffalo', '#3f3b39', 0.75, vary='#4a4542', vary_scale=0.5 / S)
M['gnHorn'] = material('gnHorn', '#9a9284', 0.6)
M['gnBird'] = material('gnBird', '#26292b', 0.6)
ROLES = {'stone': M['gnStone'], 'pagoda': M['gnPagoda'], 'timber': M['gnTimber'], 'paint': M['gnPaint'], 'gold': M['gnGold'],
         'tile': M['gnTile'], 'ridge': M['gnRidge'], 'plaster': M['gnPlaster'], 'raft': M['gnRaft'], 'canopy': M['gnCanopy'],
         'bird': M['gnBird'], 'trunk': M['trunk']}


# ------------------------------------------------------------------ the river
def catmull(ctrl, step=0.5):
    """Points every `step` metres or so along a Catmull-Rom curve through ctrl."""
    P = [Vector(ctrl[0])] + [Vector(c) for c in ctrl] + [Vector(ctrl[-1])]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1].copy())
    return out


LINE = catmull([(-150.0, -58.0), (-112.0, -62.0), (-76.0, -70.0), (-38.0, -77.0), (0.0, -78.0), (32.0, -70.0), (55.0, -52.0),
                (68.0, -20.0), (70.0, 16.0), (63.0, 46.0), (66.0, 78.0), (78.0, 108.0), (92.0, 140.0)])
FLOW = kdtree.KDTree(len(LINE))
for i, q in enumerate(LINE):
    FLOW.insert((q.x, q.y, 0.0), i)
FLOW.balance()
EY = -20.0                                                             # Elephant Trunk Hill's offset south from its first place
COVE = (31.0, -20.0 + EY, 14.0, 20.0)                               # the water through the Water Moon Cave: x, y, half-widths


def wet(X, Y):
    """How far (X, Y) stands from the water, in metres; below 0 in the river or the cove."""
    co, i, d = FLOW.find((X, Y, 0.0))
    cx, cy, rx, ry = COVE
    cove = (math.hypot((X - cx) / rx, (Y - cy) / ry) - 1.0) * min(rx, ry)
    return min(d - 19.0 - 2.5 * math.sin(i / 74.0), cove)


def heading(X, Y):
    """The river's direction at (X, Y)."""
    i = FLOW.find((X, Y, 0.0))[1]
    a, b = LINE[max(0, i - 6)], LINE[min(len(LINE) - 1, i + 6)]
    return math.atan2(b.y - a.y, b.x - a.x)


def H(X, Y):
    """The ground: the water level, the green banks rising a little from it, the plain gently rolling."""
    w = wet(X, Y)
    if w <= 0.0:
        return 0.0
    return 1.8 * sst(0.0, 3.5, w) + 0.9 * sst(10.0, 45.0, w) + 0.45 * math.sin(X / 21.0) * math.cos(Y / 17.0) * sst(5.0, 18.0, w)


land = ground_tile(lambda x, y: H(x / S, y / S) * S, [M['gnGround']], lambda z, nz, x, y: 0, rings=300, segs=900)
WETS = [wet(v.co.x / S, v.co.y / S) for v in land.data.vertices]
for key, values in (('deep', [sst(0.0, 14.0, -w) for w in WETS]), ('water', [min(1.0, max(0.0, 0.5 - w)) for w in WETS])):
    land.data.attributes.new(key, 'FLOAT', 'POINT').data.foreach_set('value', values)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ shared pieces
def rod(role, a, b, w, h=None):
    """A beam w by h metres from a to b (points in metres)."""
    h = w if h is None else h
    A, B = Vector(a), Vector(b)
    d = (B - A).normalized()
    side = d.cross(Vector((0.0, 0.0, 1.0)))
    if side.length < 1e-3:
        side = d.cross(Vector((1.0, 0.0, 0.0)))
    side.normalize()
    up = side.cross(d).normalized()
    bm = K.bm(role)
    rim = [side * sx * w / 2 + up * sz * h / 2 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    add_prism(bm, [bm.verts.new(PL.p(*(A + c))) for c in rim], [bm.verts.new(PL.p(*(B + c))) for c in rim])


def polygon(cx, cy, r, n, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def poly_ring(role, cx, cy, a0, r_in, r_out, z0, z1, n=6):
    """A closed ring beam n-sided, between circumradii r_in and r_out, z0 to z1."""
    bm = K.bm(role)

    def at(r, z):
        return [bm.verts.new(PL.p(x, y, z)) for x, y in polygon(cx, cy, r, n, a0)]
    ib, ob, it, ot = at(r_in, z0), at(r_out, z0), at(r_in, z1), at(r_out, z1)
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((ot[k], ot[j], it[j], it[k]))
        bm.faces.new((ib[k], ib[j], ob[j], ob[k]))
        bm.faces.new((ob[k], ob[j], ot[j], ot[k]))
        bm.faces.new((it[k], it[j], ib[j], ib[k]))


def turn(name, mat, prof, x, y, z, segs=24, smooth=True):
    """A turned solid from (radius, height) pairs in metres, standing at (x, y, z)."""
    return lathe(name, mat, [(r * S, h * S) for r, h in prof], PL.p(x, y, z), segs=segs, smooth=smooth)


CROWNS = ([], [], [])


def crown(c, nrm, r, rnd, tone=None):
    """A tree crown r metres across its middle on ground or rock facing nrm: a big soft blob with a few
    smaller ones round it, grouped with its neighbours in a tone by a slow noise."""
    side = nrm.cross(Vector((0.0, 0.0, 1.0)))
    if side.length < 0.1:
        side = Vector((1.0, 0.0, 0.0))
    side.normalize()
    up = nrm.cross(side)
    centre = c + nrm * 0.3 * r
    if tone is None:
        k = noise.noise(Vector((c.x / 34.0, c.y / 34.0, c.z / 34.0))) + rnd.uniform(-0.15, 0.15)
        tone = 0 if k > 0.12 else (2 if k < -0.18 else 1)
    out = CROWNS[tone]
    out.append((PL.p(*centre), 0.78 * r * S, 0.82))
    for _ in range(rnd.randint(2, 4)):
        a, o = rnd.uniform(0.0, 2 * math.pi), rnd.uniform(0.45, 0.7) * r
        q = centre + (side * math.cos(a) + up * math.sin(a)) * o - nrm * rnd.uniform(0.1, 0.35) * r
        out.append((PL.p(*q), rnd.uniform(0.45, 0.65) * r * S, rnd.uniform(0.75, 0.9)))


def grooves(X, Y, Z, off, across, down):
    """1 along the vertical flutes the rain has cut in the rock, falling to 0 between them."""
    v = abs(noise.noise(Vector((X / across, Y / across, Z / down)) + off))
    return (1.0 - min(1.0, v / 0.3)) ** 2


def angdiff(a, b):
    return (a - b + math.pi) % (2 * math.pi) - math.pi


# ------------------------------------------------------------------ the karst hills
HILLS = ((-88.0, -22.0, 22.0, 58.0, (0.0, 0.0)), (-62.0, 30.0, 28.0, 92.0, (0.07, 0.0)), (-84.0, 52.0, 17.0, 48.0, (0.0, 0.0)),
         (-25.0, 62.0, 25.0, 88.0, (0.0, -0.04)), (10.0, 92.0, 19.0, 66.0, (0.0, 0.0)), (35.0, 48.0, 20.0, 72.0, (-0.06, 0.0)),
         (-32.0, 94.0, 15.0, 52.0, (0.0, 0.0)), (40.0, 92.0, 14.0, 46.0, (0.0, 0.0)), (97.0, 20.0, 15.0, 58.0, (-0.12, 0.05)),
         (84.0, 58.0, 13.0, 42.0, (0.0, 0.0)), (76.0, -64.0, 15.0, 50.0, (-0.1, 0.06)))   # x, y, foot radius, height, lean
TOWERS = [(x, y, R, h) for x, y, R, h, lean in HILLS]


def dome(X, Y, Z, cell, off):
    """A soft bump in each cell of a Voronoi grid `cell` metres across: one tree crown in the forest."""
    d = noise.voronoi(Vector((X / cell, Y / cell, Z / cell)) + off, distance_metric='DISTANCE')[0][0]
    return math.sqrt(max(0.0, 1.0 - (d / 0.8) ** 2))


def clothe(bm, off, cliff_of):
    """Clothes a hill's mesh in forest: a velvety shell of small crowns following the rock's form, and
    cliffs of bare limestone, fluted by the rain, where cliff_of(X, Y, Z, normal) says so (0 to 1)."""
    bm.normal_update()
    moves = []
    lay = bm.verts.layers.float.new('forest')
    for v in bm.verts:
        X, Y, Z = v.co.x / S, v.co.y / S, (v.co.z - G) / S
        c = cliff_of(X, Y, Z, v.normal)
        forest, thick = 1.0 - sst(0.4, 0.6, c), 1.0 - sst(0.15, 0.85, c)
        crowns = 0.65 * dome(X, Y, Z, 3.2, off) + 0.35 * dome(X, Y, Z, 1.6, off * 1.7)
        rock = -0.9 * grooves(X, Y, Z, off, 3.5, 35.0) - 1.4 * grooves(X, Y, Z, off * 0.6, 9.0, 50.0)
        moves.append(v.normal * (thick * (0.35 + 1.2 * crowns) + (1.0 - thick) * rock) * S)
        v[lay] = forest
    for v, m in zip(bm.verts, moves):
        v.co += m


def sugarloaf(name, cx, cy, R, h, lean, seed):
    """A karst hill R metres across its foot and h high, a sugarloaf: broad at the foot, tapering steeply
    to a rounded summit, lobed in plan, leaning a little or not; clothed in forest, its cliffs bare where
    it is steepest, most of all where it faces the river."""
    tr = random.Random(seed)
    off = Vector((tr.uniform(0, 60), tr.uniform(0, 60), tr.uniform(0, 60)))
    ea, eb, taper = tr.uniform(3.0, 4.5), tr.uniform(0.6, 0.75), tr.uniform(0.25, 0.4)
    lobes = [(tr.uniform(0.04, 0.08), n, tr.uniform(0, 6.3)) for n in (2, 3)] + [(tr.uniform(0.02, 0.035), 5, tr.uniform(0, 6.3))]

    def prof(t):
        t = min(1.0, max(0.0, t))
        return (1.0 - t ** ea) ** eb * (1.0 - taper * t) * (1.0 + 0.1 * (1.0 - sst(0.0, 0.07, t)))
    samples = [(-3.0, R * prof(0.0))] + [(h * k / 2000, R * prof(k / 2000)) for k in range(2001)]
    rows, acc = [samples[0]], 0.0
    for p, q in zip(samples, samples[1:]):
        acc += math.hypot(q[0] - p[0], q[1] - p[1])
        if acc >= 0.6 and q[1] > 0.4:
            rows.append(q)
            acc = 0.0
    na = 288
    bm = bmesh.new()
    V = []
    for z, r in rows:
        t = max(0.0, z / h)
        ox, oy = cx + lean[0] * h * t ** 1.5, cy + lean[1] * h * t ** 1.5
        ring = []
        for j in range(na):
            a = 2 * math.pi * j / na
            f = 1.0 + sum(am * math.sin(n * a + ph + 0.12 * math.sin(z / 19.0)) for am, n, ph in lobes)
            f += 0.025 * noise.noise(Vector((math.cos(a) * R / 9.0, math.sin(a) * R / 9.0, z / 12.0)) + off)
            f += 0.09 * noise.noise(Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, z / 16.0)) + off * 0.5)       # shoulders
            ring.append(bm.verts.new(PL.p(ox + r * f * math.cos(a), oy + r * f * math.sin(a), z)))
        V.append(ring)
    top = bm.verts.new(PL.p(cx + lean[0] * h, cy + lean[1] * h, h))
    for k in range(len(V)):
        for j in range(na):
            jj = (j + 1) % na
            bm.faces.new((V[k][j], V[k][jj], V[k + 1][jj], V[k + 1][j]) if k + 1 < len(V) else (V[k][j], V[k][jj], top))
    q = LINE[FLOW.find((cx, cy, 0.0))[1]]
    tx, ty = q.x - cx, q.y - cy
    tl = math.hypot(tx, ty) or 1.0
    tx, ty = tx / tl, ty / tl
    wet_foot = wet(cx, cy) < R * 1.15

    def cliff_of(X, Y, Z, n):
        hz = math.hypot(n.x, n.y) or 1.0
        facing = (n.x * tx + n.y * ty) / hz
        scar = noise.noise(Vector((X / 9.0, Y / 9.0, Z / 60.0)) + off)            # the cliffs' ragged tops, in tall streaks
        c = sst(0.35, 0.12, n.z) * (0.75 * sst(0.0, 0.7, facing) + 0.4 * sst(0.0, 0.45, scar)) * sst(0.78 + 0.12 * scar, 0.4, Z / h)
        if wet_foot:
            c += sst(4.0, 1.0, Z) * sst(0.0, 0.5, facing)
        return c
    clothe(bm, off, cliff_of)
    multi(name, bm, [M['gnHill']], smooth=True)


for k, (x, y, R, h, lean) in enumerate(HILLS):
    sugarloaf(f'hill{k}', x, y, R, h, lean, 7311 + 97 * k)


# ------------------------------------------------------------------ Elephant Trunk Hill
def superblob(bm, c, radii, p=2.0, u=40, v=28):
    """A rounded, box-like blob (a superellipsoid of power p) about c, its radii in metres."""
    res = bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    for vt in res['verts']:
        d = vt.co.normalized()
        s = sum(abs(d[i] / radii[i]) ** p for i in range(3)) ** (-1.0 / p)
        vt.co = PL.p(c[0] + s * d.x, c[1] + s * d.y, c[2] + s * d.z)


EL = bmesh.new()
superblob(EL, (-12.0, -18.0 + EY, 8.0), (27.0, 20.0, 38.0), 2.2)      # the elephant's body, its back 46 m up
superblob(EL, (-30.0, -16.0 + EY, 2.0), (20.0, 18.0, 30.0), 2.2)      # its haunch, lower toward the tail
superblob(EL, (26.0, -22.0 + EY, 31.0), (13.0, 12.0, 11.0), 2.0)      # its head, lower than its back, a saddle between
superblob(EL, (27.5, -22.0 + EY, 12.0), (15.0, 9.5, 17.0), 3.0)       # the rock round the cave, between leg and trunk
P0, P1, P2 = Vector((36.0, -22.0 + EY, 32.0)), Vector((48.0, -22.0 + EY, 31.0)), Vector((48.0, -22.0 + EY, -4.0))
for k in range(26):                                                    # its trunk, a thick column dropping into the river
    t = k / 25
    q = (1 - t) ** 2 * P0 + 2 * (1 - t) * t * P1 + t * t * P2
    superblob(EL, q, (7.0 - 0.8 * t, 9.0 - 1.5 * t, 7.0 - 0.8 * t), 2.0, 20, 14)
raw = multi('elephantRaw', EL, [M['gnHill']])
cut = bmesh.new()                                                      # the Water Moon Cave, a big round hole through it at the water
bmesh.ops.create_cone(cut, cap_ends=True, segments=72, radius1=11.0 * S, radius2=11.0 * S, depth=50.0 * S,
                      matrix=Matrix.Translation(PL.p(28.5, -22.0 + EY, 9.0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
cutter = multi('caveCutter', cut, [M['gnHill']])
for kind in ('REMESH', 'BOOLEAN', 'REMESH'):
    mod = raw.modifiers.new(kind.lower(), kind)
    if kind == 'REMESH':
        mod.mode = 'VOXEL'
        mod.voxel_size = 0.6 * S
        mod.adaptivity = 0.0
    else:
        mod.operation = 'DIFFERENCE'
        mod.solver = 'EXACT'
        mod.object = cutter
me = bpy.data.meshes.new_from_object(raw.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bpy.data.objects.remove(raw, do_unlink=True)
bpy.data.objects.remove(cutter, do_unlink=True)
EL = bmesh.new()
EL.from_mesh(me)
bpy.data.meshes.remove(me)
for _ in range(4):
    bmesh.ops.smooth_vert(EL, verts=EL.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
EOFF = Vector((13.0, 47.0, 5.0))


def elephant_cliffs(X, Y, Z, n):
    """Bare rock on the elephant's head and trunk, round the cave, along its foot at the water and in
    bands on its steepest flanks; forest over its back and the top of its head."""
    if X > 15.0:
        return 1.0 - sst(0.45, 0.7, n.z)
    band = noise.noise(Vector((X / 16.0, Y / 16.0, Z / 5.0)) + EOFF)
    return sst(5.0, 2.0, Z) + sst(0.3, 0.1, n.z) * 0.4 * sst(0.1, 0.6, band)


clothe(EL, EOFF, elephant_cliffs)
EL.normal_update()
PX, PY = -12.0, -18.0 + EY                                             # the Puxian Pagoda on the elephant's back
hit = BVHTree.FromBMesh(EL).ray_cast(PL.p(PX, PY, 90.0), Vector((0.0, 0.0, -1.0)))
PZ = (hit[0].z - G) / S
multi('elephantHill', EL, [M['gnHill']], smooth=True)

# the Puxian Pagoda: a terrace, the two-tiered octagonal base, the bottle-shaped body, the stack of rings, the canopy, the finial
K.solid('stone', polygon(PX, PY, 5.6, 8, math.pi / 8), PZ - 3.0, PZ + 0.5)
for r, z0, z1 in ((5.0, 0.5, 1.4), (5.3, 1.4, 1.7), (4.1, 1.7, 3.2), (4.4, 3.2, 3.5)):
    K.solid('pagoda', polygon(PX, PY, r, 8, math.pi / 8), PZ + z0, PZ + z1)
turn('pagodaVase', M['gnPagoda'], [(3.4, 0.0), (3.65, 0.8), (3.6, 2.0), (3.1, 3.3), (2.1, 4.2), (1.1, 4.6), (0.0, 4.7)], PX, PY, PZ + 3.45)
K.solid('pagoda', polygon(PX, PY, 1.5, 8, math.pi / 8), PZ + 7.9, PZ + 8.6)
prof, z = [], 0.0
for k in range(7):
    r = 1.2 - 0.08 * k
    prof += [(r, z), (r, z + 0.42), (r - 0.18, z + 0.5)]
    z += 0.55
turn('pagodaRings', M['gnPagoda'], prof + [(0.0, z)], PX, PY, PZ + 8.55, smooth=False)
turn('pagodaCanopy', M['gnPagoda'], [(0.3, 0.0), (1.6, 0.25), (1.55, 0.45), (0.3, 0.7)], PX, PY, PZ + 8.5 + z, smooth=False)
turn('pagodaFinial', M['gnGold'], [(0.25, 0.0), (0.45, 0.35), (0.25, 0.7), (0.12, 1.1), (0.0, 1.4)], PX, PY, PZ + 9.15 + z)


# ------------------------------------------------------------------ the pavilion on the near bank
VX, VY = -12.0, -107.0
FACE = math.atan2(-18.0 + EY - VY, 10.0 - VX)                              # it looks across the river to the elephant
A0 = FACE - math.pi / 6                                                # its corners, so one side faces the river
Z0 = H(VX, VY)
PT = Z0 + 1.4                                                          # the platform's floor
CR = 4.6                                                               # the columns' circle
CT = PT + 4.6                                                          # the columns' tops
ZE = CT + 2.15                                                         # the lower eaves
ZT = ZE + 2.0
ZU = ZT + 1.8                                                          # the upper storey's top
ZE2 = ZU + 1.15


def corners(r):
    return polygon(VX, VY, r, 6, A0)


def roof(role, re, rt, ze, zt, lift, ext, rolls, thick=0.4, ns=54, nu=12):
    """A hexagonal roof: concave slopes, flatter at the eaves, corners curling up and out, tile rolls
    running down it, thick at the eaves."""
    bm = K.bm(role)
    unit = [(math.cos(A0 + k * math.pi / 3), math.sin(A0 + k * math.pi / 3)) for k in range(7)]
    top, low = [], []
    for side in range(6):
        (x0, y0), (x1, y1) = unit[side], unit[side + 1]
        for i in range(ns):
            s = i / ns
            ux, uy = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
            m = abs(2 * s - 1) ** 5
            ct, cl = [], []
            for k in range(nu + 1):
                u = k / nu
                rr = (re + ext * m) * (1 - u) + rt * u
                zz = ze + (zt - ze) * u ** 1.6 + lift * m * (1 - u) ** 3
                ct.append(bm.verts.new(PL.p(VX + rr * ux, VY + rr * uy, zz + 0.18 * abs(math.sin(math.pi * s * rolls)))))
                cl.append(bm.verts.new(PL.p(VX + rr * ux, VY + rr * uy, zz - thick)))
            top.append(ct)
            low.append(cl)
    for i in range(len(top)):
        j = (i + 1) % len(top)
        for k in range(nu):
            bm.faces.new((top[i][k], top[j][k], top[j][k + 1], top[i][k + 1]))
            bm.faces.new((low[i][k + 1], low[j][k + 1], low[j][k], low[i][k]))
        bm.faces.new((low[i][0], low[j][0], top[j][0], top[i][0]))
        bm.faces.new((top[i][nu], top[j][nu], low[j][nu], low[i][nu]))
    for x, y in unit[:6]:                                              # the hip ridges, their ends curled up
        path = []
        for k in range(9):
            u = k / 8
            rr = (re + ext) * (1 - u) + rt * u
            path.append(Vector((VX + rr * x, VY + rr * y, ze + (zt - ze) * u ** 1.6 + lift * (1 - u) ** 3 + 0.3)))
        tip = path[0] + Vector((x * 0.6, y * 0.6, 0.75))
        for a, b in zip([tip] + path[:-1], path):
            rod('ridge', a, b, 0.36, 0.32)


# the platform with its moulded edge, its steps down toward the river
K.solid('stone', corners(6.7), Z0 - 1.0, Z0 + 0.35)
K.solid('stone', corners(6.3), Z0 + 0.35, PT - 0.25)
K.solid('stone', corners(6.55), PT - 0.25, PT)
fx, fy = math.cos(FACE), math.sin(FACE)
AP = 6.3 * math.cos(math.pi / 6)
for k in range(4):
    d = AP + 0.25 + 0.5 * k
    K.turned_box('stone', VX + fx * d, VY + fy * d, 0.5, 3.4, Z0 - 0.5, PT - 0.35 * (k + 1), FACE)
# the columns on their stone bases, the benches with their leaning backs on five sides
for k, (x, y) in enumerate(corners(CR)):
    turn(f'columnBase{k}', M['gnStone'], [(0.65, 0.0), (0.65, 0.18), (0.55, 0.38), (0.0, 0.4)], x, y, PT, segs=16)
    K.solid('timber', polygon(x, y, 0.42, 12), PT + 0.3, CT - 0.05)
cols = corners(CR)
for k in range(6):
    (x0, y0), (x1, y1) = cols[k], cols[(k + 1) % 6]
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    a = math.atan2(y1 - y0, x1 - x0)
    nx, ny = (mx - VX) / math.hypot(mx - VX, my - VY), (my - VY) / math.hypot(mx - VX, my - VY)
    if nx * fx + ny * fy > 0.9:
        continue
    K.turned_box('timber', mx, my, CR - 0.9, 0.5, PT + 0.42, PT + 0.56, a)
    K.turned_box('plaster', mx - nx * 0.06, my - ny * 0.06, CR - 0.9, 0.3, PT, PT + 0.42, a)
    for u in (-0.36, -0.12, 0.12, 0.36):
        bx, by = mx + (x1 - x0) * u, my + (y1 - y0) * u
        rod('timber', (bx + nx * 0.15, by + ny * 0.15, PT + 0.5), (bx + nx * 0.45, by + ny * 0.45, PT + 1.05), 0.12)
    rod('timber', (x0 + nx * 0.45 + (x1 - x0) * 0.08, y0 + ny * 0.45 + (y1 - y0) * 0.08, PT + 1.05),
        (x1 + nx * 0.45 - (x1 - x0) * 0.08, y1 + ny * 0.45 - (y1 - y0) * 0.08, PT + 1.05), 0.16)
# the beams, painted blue-green, a fretwork frieze between
poly_ring('paint', VX, VY, A0, CR - 0.24, CR + 0.24, CT - 0.6, CT)
poly_ring('paint', VX, VY, A0, CR - 0.16, CR + 0.16, CT - 1.45, CT - 1.15)
poly_ring('plaster', VX, VY, A0, CR - 0.1, CR + 0.06, CT - 1.15, CT - 0.6)
for k in range(6):
    (x0, y0), (x1, y1) = cols[k], cols[(k + 1) % 6]
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = (mx - VX) / math.hypot(mx - VX, my - VY), (my - VY) / math.hypot(mx - VX, my - VY)
    for u in (0.2, 0.4, 0.6, 0.8):
        bx, by = x0 + (x1 - x0) * u + nx * 0.12, y0 + (y1 - y0) * u + ny * 0.12
        rod('timber', (bx, by, CT - 1.13), (bx, by, CT - 0.62), 0.1)


# the brackets: at every column and mid-span, a block, an arm out and across, a block, a longer arm out under the eave purlin
def bracket(x, y, nx, ny):
    tx, ty = -ny, nx
    K.turned_box('gold', x, y, 0.8, 0.8, CT, CT + 0.35, math.atan2(ny, nx))
    rod('paint', (x - nx * 0.6, y - ny * 0.6, CT + 0.52), (x + nx * 1.1, y + ny * 1.1, CT + 0.52), 0.34, 0.34)
    rod('paint', (x - tx * 0.8, y - ty * 0.8, CT + 0.5), (x + tx * 0.8, y + ty * 0.8, CT + 0.5), 0.3, 0.32)
    K.turned_box('gold', x + nx * 0.85, y + ny * 0.85, 0.5, 0.5, CT + 0.69, CT + 0.95, math.atan2(ny, nx))
    rod('paint', (x - nx * 0.4, y - ny * 0.4, CT + 1.12), (x + nx * 1.9, y + ny * 1.9, CT + 1.12), 0.32, 0.34)
    K.turned_box('gold', x + nx * 1.65, y + ny * 1.65, 0.46, 0.46, CT + 1.29, CT + 1.5, math.atan2(ny, nx))


for k in range(6):
    (x0, y0), (x1, y1) = cols[k], cols[(k + 1) % 6]
    bracket(x0, y0, (x0 - VX) / CR, (y0 - VY) / CR)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    d = math.hypot(mx - VX, my - VY)
    bracket(mx, my, (mx - VX) / d, (my - VY) / d)
poly_ring('timber', VX, VY, A0, CR + 1.45, CR + 1.85, CT + 1.5, ZE - 0.2)
roof('tile', CR + 2.6, 3.0, ZE, ZT, 0.9, 0.7, 9)
# the upper storey: short columns, lattice panels set back between them, a beam, small brackets, the upper roof, the finial
for k, (x, y) in enumerate(corners(3.2)):
    K.solid('timber', polygon(x, y, 0.28, 10), ZT - 0.6, ZU - 0.05)
poly_ring('plaster', VX, VY, A0, 2.75, 2.95, ZT - 0.6, ZU - 0.35)
inner = corners(2.96)
for k in range(6):
    (x0, y0), (x1, y1) = inner[k], inner[(k + 1) % 6]
    for u in (0.25, 0.5, 0.75):
        rod('timber', (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, ZT - 0.1), (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, ZU - 0.4), 0.1)
    for zz in (ZT + 0.45, ZT + 1.0):
        rod('timber', (x0 + (x1 - x0) * 0.08, y0 + (y1 - y0) * 0.08, zz), (x1 - (x1 - x0) * 0.08, y1 - (y1 - y0) * 0.08, zz), 0.1)
poly_ring('paint', VX, VY, A0, 3.0, 3.4, ZU - 0.35, ZU)
for k, (x, y) in enumerate(corners(3.2)):
    nx, ny = (x - VX) / 3.2, (y - VY) / 3.2
    K.turned_box('gold', x, y, 0.6, 0.6, ZU, ZU + 0.3, math.atan2(ny, nx))
    rod('paint', (x - nx * 0.4, y - ny * 0.4, ZU + 0.47), (x + nx * 1.3, y + ny * 1.3, ZU + 0.47), 0.3, 0.34)
poly_ring('timber', VX, VY, A0, 4.0, 4.35, ZU + 0.64, ZU + 1.0)
roof('tile', 5.3, 0.35, ZE2, ZE2 + 3.0, 0.75, 0.55, 7)
turn('pavilionFinial', M['gnGold'], [(0.6, 0.0), (0.6, 0.3), (0.3, 0.4), (0.55, 0.7), (0.5, 1.0), (0.2, 1.15), (0.4, 1.4), (0.3, 1.65), (0.0, 1.85)],
     VX, VY, ZE2 + 2.85)
# a flagged path from the steps down the bank, a landing of steps into the water
for k in range(9):
    d = AP + 2.6 + 1.35 * k
    x, y = VX + fx * d, VY + fy * d
    if wet(x, y) < 1.0:
        break
    zg = H(x, y)
    K.turned_box('stone', x, y, 1.05, 2.4, zg - 0.4, zg + 0.16, FACE)
for k, (zt, dd) in enumerate(((1.3, 0.0), (0.85, 1.0), (0.42, 2.0), (0.12, 3.0))):
    wx, wy = VX + fx * (AP + 2.0), VY + fy * (AP + 2.0)
    while wet(wx, wy) > 0.6:
        wx, wy = wx + fx * 0.5, wy + fy * 0.5
    K.turned_box('stone', wx + fx * (dd - 2.0), wy + fy * (dd - 2.0), 1.05, 4.2, -0.8, zt, FACE)


# ------------------------------------------------------------------ the rafts on the river
def tube(role, path, r, sides=6):
    """A pole of radius r along a path of points in metres."""
    bm = K.bm(role)
    rings = []
    for k, p in enumerate(path):
        d = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
        side = d.cross(Vector((0.0, 0.0, 1.0))).normalized()
        up = side.cross(d)
        rings.append([bm.verts.new(PL.p(*(p + (side * math.cos(2 * math.pi * j / sides) + up * math.sin(2 * math.pi * j / sides)) * r)))
                      for j in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for j in range(sides):
            jj = (j + 1) % sides
            bm.faces.new((a[j], a[jj], b[jj], b[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def raft(x, y, a, L, W, n, kind):
    """A bamboo raft L by W metres of n poles lashed side by side, their bows turned up, cross poles
    over them; heading a. kind: 'visit' (two bamboo chairs, a parasol), 'fisher' (his basket, two
    cormorants) or 'poled' (two chairs). Returns where its people stand."""
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v, z):
        return Vector((x + u * ca - v * sa, y + u * sa + v * ca, z))

    def lift(u):
        return 0.06 + 1.35 * sst(L / 2 - 3.0, L / 2, u) ** 1.5 + 0.35 * sst(-L / 2 + 1.0, -L / 2, u)
    r = W / (2 * n)
    for i in range(n):
        v = -W / 2 + r + 2 * r * i
        tube('raft', [at(-L / 2 + L * k / 22, v, lift(-L / 2 + L * k / 22)) for k in range(23)], r * 1.05)
    for u in (-L / 2 + 0.7, -L / 6, L / 6, L / 2 - 3.4):
        rod('raft', at(u, -W / 2 - 0.12, lift(u) + 2 * r), at(u, W / 2 + 0.12, lift(u) + 2 * r), 0.16)
    deck = 0.06 + 2 * r
    if kind in ('visit', 'poled'):
        for u in (-1.3, 0.2):
            p = at(u, 0.0, deck)
            K.turned_box('raft', p.x, p.y, 0.8, 1.1, deck, deck + 0.5, a)
            q = at(u - 0.45, 0.0, deck)
            K.turned_box('raft', q.x, q.y, 0.12, 1.1, deck + 0.5, deck + 1.25, a)
    if kind == 'visit':
        p = at(-0.55, 0.0, deck)
        rod('raft', (p.x, p.y, deck), (p.x, p.y, deck + 3.1), 0.1)
        turn(f'parasol{x:.0f}', M['gnCanopy'], [(0.0, 0.62), (2.2, 0.0), (2.2, -0.08), (0.0, 0.5)], p.x, p.y, deck + 2.9, segs=8, smooth=False)
    if kind == 'fisher':
        p = at(-1.6, 0.0, deck)
        turn(f'basket{x:.0f}', M['gnRaft'], [(0.0, 0.0), (0.45, 0.0), (0.55, 0.5), (0.4, 0.7), (0.0, 0.7)], p.x, p.y, deck, segs=10)
        for u in (2.0, 2.9):
            b = at(u, 0.0, deck)
            K.blob('bird', b.x, b.y, deck + 0.45, 0.3, 1.4)
            K.blob('bird', b.x + 0.12 * ca, b.y + 0.12 * sa, deck + 0.95, 0.15, 1.0)
    stand = at(L / 2 - 3.1, 0.0, deck)
    hand = at(L / 2 - 2.8, 0.45, deck + 2.5)
    rod('raft', hand, at(L / 2 + 0.6, 1.4, -1.6), 0.15)                # the raftsman's pole, into the river ahead
    folk = [(stand.x, stand.y, deck)]
    if kind == 'visit':
        for u, v in ((-1.0, 0.5), (0.5, -0.45)):
            p = at(u, v, deck)
            folk.append((p.x, p.y, deck))
    return folk


SPOTS = []
for (x, y), L, W, n, kind in (((-24.0, -81.0), 11.0, 2.3, 9, 'visit'), ((16.0, -76.0), 11.0, 2.3, 9, 'poled'), ((-76.0, -72.0), 8.0, 1.3, 5, 'fisher'),
                              ((70.0, 4.0), 11.0, 2.3, 9, 'visit')):
    SPOTS += raft(x, y, heading(x, y) + (math.pi if x > 0 else 0.0), L, W, n, kind)


# ------------------------------------------------------------------ water buffalo wallowing in the shallows
def ell(bm, x, y, z, rx, ry, rz, yaw, pitch):
    """An ellipsoid with its radii in metres, turned by yaw and tipped by pitch."""
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0, matrix=m)


def along(x, y, a, u, v=0.0):
    return x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)


def buffalo(name, x, y, z, a):
    """A water buffalo up to its back in the water, heading a: its broad body, the head held low, the
    horns swept back in a crescent (scaled up a little, as the people are)."""
    bm, hb = bmesh.new(), bmesh.new()
    for u, w, rx, ry, rz in ((0.0, 0.55, 1.6, 0.8, 0.7), (1.75, 0.6, 0.6, 0.43, 0.44), (2.35, 0.45, 0.32, 0.26, 0.26)):
        ell(bm, *along(x, y, a, u), z + w, rx, ry, rz, a, 0.0)
    for v in (-1, 1):
        ell(hb, *along(x, y, a, 1.55, 0.55 * v), z + 1.2, 0.55, 0.11, 0.11, a + 1.9 * v, -0.3)
    finish(name, bm, M['gnBuffalo'], smooth_all=True)
    finish(name + 'Horns', hb, M['gnHorn'], smooth_all=True)


for k, (x, y, a) in enumerate(((-82.0, -84.0, 0.5), (-74.0, -86.5, 2.6))):
    buffalo(f'buffalo{k}', x, y, -0.3, a)


# ------------------------------------------------------------------ bamboo clumps along the banks, groves between the towers
def clear_of_hills(X, Y, r):
    if any(math.hypot(X - tx, Y - ty) < 1.2 * tR + 0.6 * r for tx, ty, tR, th in TOWERS):
        return False
    if ((X + 8.0) / 36.0) ** 2 + ((Y + 18.0 - EY) / 23.0) ** 2 < 1.0 or ((X + 30.0) / 23.0) ** 2 + ((Y + 16.0 - EY) / 21.0) ** 2 < 1.0 \
            or ((X - 32.0) / 26.0) ** 2 + ((Y + 22.0 - EY) / 15.0) ** 2 < 1.0:
        return False
    if -54.0 < X < 62.0 and -85.0 < Y < -18.0 + EY:                   # the bank in front of the elephant kept open
        return False
    return math.hypot(X - VX, Y - VY) > 11.0 + r


BB = ([], [])
br = random.Random(808)


def bamboo(x, y):
    """A clump of bamboo: culms fanning out of the ground and arching over, feathery with leaves."""
    z = H(x, y)
    n = br.randint(9, 13)
    for k in range(n):
        a = 2 * math.pi * k / n + br.uniform(-0.25, 0.25)
        lean, top = br.uniform(2.2, 4.0), br.uniform(7.0, 10.0)
        out = BB[br.random() < 0.45]
        for t in (0.35, 0.55, 0.72, 0.86, 1.0):
            d = 0.4 + lean * t ** 2.2
            out.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), z + top * (t - 0.18 * t ** 4)), (1.15 - 0.45 * t) * S, 1.25))


for k in range(0, len(LINE), 22):
    q = LINE[k]
    i2 = min(len(LINE) - 1, k + 4)
    dx, dy = LINE[i2].x - q.x, LINE[i2].y - q.y
    dl = math.hypot(dx, dy) or 1.0
    for sgn in (-1, 1):
        x, y = q.x - sgn * dy / dl * 25.5, q.y + sgn * dx / dl * 25.5
        if br.random() < 0.55 and PL.r(x, y) < PL.reach - 8.0 and wet(x, y) > 3.5 and clear_of_hills(x, y, 4.0) and noise.noise(Vector((x / 30.0, y / 30.0, 2.2))) > -0.2:
            bamboo(x, y)

gr = random.Random(4242)
TRUNKS = []
placed = []
for _ in range(9000):
    x, y = gr.uniform(-125.0, 125.0), gr.uniform(-125.0, 125.0)
    r = gr.uniform(3.0, 5.4)
    if PL.r(x, y) + 1.2 * r > PL.reach - 2.5 or wet(x, y) < 3.5 + 0.5 * r or not clear_of_hills(x, y, r):
        continue
    near_bank = y < -80.0 or (y < -50.0 and x > 40.0)
    m = noise.noise(Vector((x / 26.0, y / 26.0, 0.7))) + (0.1 if near_bank else 0.15)
    if 0.21 * (x - VX) + 0.98 * (y - VY) < 8.0 and abs(0.98 * (x - VX) - 0.21 * (y - VY)) < 13.0 + r:
        continue                                                       # nothing in front of the pavilion
    if m < 0.0 or any(math.hypot(x - px, y - py) < 0.62 * (r + pr) for px, py, pr in placed):
        continue
    placed.append((x, y, r))
    z = H(x, y)
    crown(Vector((x, y, z + 1.05 * r)), Vector((0.0, 0.0, 1.0)), r, gr)
    TRUNKS.append((x, y, z, r))
for x, y, z, r in TRUNKS:
    K.solid('trunk', polygon(x, y, 0.13 * r, 6), z - 0.3, z + 1.2 * r)
for k, mat in enumerate(CROWN):
    blob_cloud(f'gnCrowns{k}', mat, CROWNS[k], subdivisions=2)
for k, mat in enumerate(BAMBOO):
    blob_cloud(f'gnBamboo{k}', mat, BB[k], subdivisions=2)

# visitors at the pavilion and on its path
for d, v in ((1.2, 1.2), (-1.6, -0.8)):
    SPOTS.append((VX + fx * d - fy * v, VY + fy * d + fx * v, PT))
for d in (AP + 4.0, AP + 6.5):
    x, y = VX + fx * d + fy * 0.6, VY + fy * d - fx * 0.6
    SPOTS.append((x, y, H(x, y) + 0.16))
K.people(SPOTS, PL.people_scale(1.5), seed=250022)
K.build(ROLES)

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('guilin')

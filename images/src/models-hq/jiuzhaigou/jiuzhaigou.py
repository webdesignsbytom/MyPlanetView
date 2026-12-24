# Jiuzhaigou in the high-quality look (hq.py, parts.py), laid out in metres: a close patch of the
# valley's lakes. Behind, an upper lake of crystal-clear water whose floor shows through it, pale
# travertine in the shallows deepening to turquoise and blue, with drowned tree trunks lying on it; in
# front of it a wide, low travertine barrier grown with moss, shrubs and a few small trees, the water
# spilling over its whole width in many white streams (Nuorilang style) into a lower pool, shallow
# travertine shoals with white rimstone ridges on its left, deep turquoise on its right; wooden
# boardwalks with railings along the foot of the falls and along their top, with a stair between;
# autumn trees in gold, orange and yellow with dark spruces round the shores, and visitors.
# Run: blender -b --factory-startup -P jiuzhaigou.py -- jiuzhaigou-1024.png 1024 jiuzhaigou.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(2251)
PL = Plan(0.075, origin=(0.0, 0.0))
S = PL.S
LU, LL = 3.0, 1.0                                                      # the upper lake's and the lower pool's water


def leafy(name, base, light, cell):
    """Dense leaves: small clusters (Voronoi cells, cell metres wide) lit at their centres and darker
    between, over a finer leafy roughness."""
    mat = material(name, base, 0.8, vary=light, vary_scale=0.4 / S, bump=0.6, bump_scale=1.0 / (0.05 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    fine = [x for x in n if x.bl_idname == 'ShaderNodeBump'][0]
    bsdf = n['Principled BSDF']
    vor = n.new('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = 1.0 / (cell * S)
    l.new(coord.outputs['Object'], vor.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].color = (0.6, 0.6, 0.58, 1.0)
    l.new(vor.outputs['Distance'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(bsdf.inputs['Base Color'].links[0].from_socket, mix.inputs['A'])
    l.new(ramp.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.9
    bump.inputs['Distance'].default_value = 0.003
    l.new(vor.outputs['Distance'], bump.inputs['Height'])
    l.new(fine.outputs['Normal'], bump.inputs['Normal'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def depth_colour(name, level, deepest, stops, mottle):
    """A lake floor coloured by its depth below the water at level, as clear water shows it (stops: a
    depth in metres and its colour): pale travertine in the shallows, then turquoise, then blue;
    mottled in patches."""
    mat = material(name, stops[0][1], 0.5, bump=0.5, bump_scale=1.0 / (0.15 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + (level - deepest) * S
    span.inputs['From Max'].default_value = G + level * S
    span.inputs['To Min'].default_value = 1.0
    span.inputs['To Max'].default_value = 0.0
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(stops[0][1])
    els[1].position, els[1].color = 1.0, lin(stops[-1][1])
    for depth, colour in stops[1:-1]:
        els.new(depth / deepest).color = lin(colour)
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0 / (1.5 * S)
    tex.inputs['Detail'].default_value = 6.0
    l.new(coord.outputs['Object'], tex.inputs['Vector'])
    patches = n.new('ShaderNodeValToRGB')
    patches.color_ramp.elements[0].position, patches.color_ramp.elements[0].color = 0.35, lin(mottle)
    patches.color_ramp.elements[1].position = 0.65
    l.new(tex.outputs['Fac'], patches.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(ramp.outputs['Color'], mix.inputs['A'])
    l.new(patches.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


def clear_water(name, tint, haze, opacity):
    """Crystal-clear water: see-through with a faint tint, a little turquoise haze and the sky's sheen
    growing at a glancing view, rippled; shadows pass straight through, so the floor below stays lit."""
    mat = material(name, haze, 0.04, bump=0.15, bump_scale=1.0 / (0.6 * S), coat=0.5)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    clear = n.new('ShaderNodeBsdfTransparent')
    clear.inputs['Color'].default_value = lin(tint)
    weight = n.new('ShaderNodeLayerWeight')
    weight.inputs['Blend'].default_value = 0.3
    fac = n.new('ShaderNodeMath')
    fac.operation = 'MULTIPLY_ADD'
    fac.inputs[1].default_value = 0.5
    fac.inputs[2].default_value = opacity
    l.new(weight.outputs['Fresnel'], fac.inputs[0])
    mix = n.new('ShaderNodeMixShader')
    l.new(fac.outputs[0], mix.inputs[0])
    l.new(clear.outputs[0], mix.inputs[1])
    l.new(bsdf.outputs[0], mix.inputs[2])
    path = n.new('ShaderNodeLightPath')
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(path.outputs['Is Shadow Ray'], top.inputs[0])
    l.new(mix.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


M['jzBedU'] = depth_colour('jzBedU', LU, 2.5, [(0.0, '#d2d8ae'), (0.25, '#a3d6b6'), (0.7, '#55c3b8'), (1.4, '#25a6c4'), (2.5, '#196ea8')], '#c9c39c')
M['jzBedL'] = depth_colour('jzBedL', LL, 2.0, [(0.0, '#d6d9ae'), (0.25, '#a8d8b4'), (0.6, '#62c8b8'), (1.2, '#2eaec2'), (2.0, '#1f7fae')], '#cbc59e')
M['jzLip'] = material('jzLip', '#bdeee6', 0.1, vary='#d4f5ef', vary_scale=0.3 / S, coat=0.5)
M['jzFall'] = thatch('jzFall', '#f7fcfc', '#c4ecec', scale=1.0 / (0.12 * S), streak=12.0, rough=0.3, bump=0.3)
M['jzFoam'] = material('jzFoam', '#f3f9f8', 0.4, vary='#e3f3f1', vary_scale=20, bump=0.3, bump_scale=200)
M['jzTrav'] = cavity(material('jzTrav', '#c8bb8c', 0.85, vary='#aea777', vary_scale=0.8 / S, bump=0.6, bump_scale=260), 0.04, 0.8)   # yellowish travertine
M['jzMoss'] = material('jzMoss', '#7c9844', 0.9, vary='#93a252', vary_scale=0.6 / S, bump=0.4, bump_scale=300)
M['jzRidge'] = material('jzRidge', '#eef3e6', 0.35, vary='#dfe9da', vary_scale=0.3 / S, bump=0.3, bump_scale=200)
M['jzMeadow'] = material('jzMeadow', '#97904a', 0.95, vary='#8b8d47', vary_scale=0.35 / S, bump=0.35, bump_scale=300)   # autumn grass
M['jzEarth'] = cavity(material('jzEarth', '#7d6c52', 0.95, vary='#6f604a', vary_scale=0.5 / S, bump=0.5, bump_scale=300), 0.04, 0.8)
M['jzCut'] = layered('jzCut', ['#7d6c52', '#8e7c5d', '#6f5f48', '#9c8a67', '#837157'], scale=0.314 / (0.5 * S), distortion=1.5, rough=0.9,
                     bump=0.4, bump_scale=200)
M['jzWaterU'] = clear_water('jzWaterU', '#e2f8f3', '#3cb5bd', 0.1)
M['jzWaterL'] = clear_water('jzWaterL', '#e4f8f2', '#3fb8b6', 0.1)
M['jzTrunk'] = material('jzTrunk', '#a39272', 0.8, vary='#8e7f62', vary_scale=0.5 / S, bump=0.4, bump_scale=200)   # drowned trunks, crusted pale
M['jzPlank'] = material('jzPlank', '#9b7a54', 0.8, vary='#8a6b48', vary_scale=14)
M['jzPost'] = material('jzPost', '#80664a', 0.85)
M['jzBark'] = material('jzBark', '#857b6e', 0.85, vary='#918677', vary_scale=10)
M['jzGold'] = leafy('jzGold', '#d6a12a', '#e2b43a', 0.3)
M['jzOrange'] = leafy('jzOrange', '#d57a2a', '#df8c34', 0.3)
M['jzYellow'] = leafy('jzYellow', '#d4bb3c', '#dfc84c', 0.3)
M['jzOlive'] = leafy('jzOlive', '#9a9a3e', '#a8a647', 0.3)
M['jzSpruce'] = leafy('jzSpruce', '#2e5634', '#386240', 0.18)
M['jzShrubO'] = leafy('jzShrubO', '#c2852e', '#cf953a', 0.2)
M['jzShrubG'] = leafy('jzShrubG', '#8a923e', '#98a046', 0.2)
M['jzShrubY'] = leafy('jzShrubY', '#c7a63a', '#d2b347', 0.2)
M['jzMound'] = cavity(material('jzMound', '#6a8a3e', 0.9, vary='#8a9a58', vary_scale=0.9 / S, bump=0.6, bump_scale=200), 0.04, 0.8)   # moss over travertine
M['jzSpray'] = material('jzSpray', '#f5fbfb', 0.5, vary='#e6f4f3', vary_scale=20)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the lakes' floors, the barrier and its falls, the banks
# Measured across the lakes (c, to the right on the tile) and down them (d, towards the camera).
CX, CY = math.cos(math.radians(32.0)), -math.sin(math.radians(32.0))
DX, DY = -math.sin(math.radians(32.0)), -math.cos(math.radians(32.0))


def cd(x, y):
    return x * CX + y * CY, x * DX + y * DY


def xy(c, d):
    return c * CX + d * DX, c * CY + d * DY


def lip(c):
    """Where the barrier's lip runs, in bulges and bays: the upper lake ends there and the falls drop
    towards the camera."""
    return 1.5 + 1.0 * math.sin(0.22 * c + 0.8) + 0.45 * math.sin(0.7 * c + 1.3) + 0.2 * math.sin(1.6 * c)


def crest(c):
    return 1.4 + 0.4 * math.sin(0.9 * c + 0.3)


def face(c):
    return 2.6 + 0.4 * math.sin(1.1 * c + 2.0) + 0.2 * math.sin(2.9 * c)


def width(d, c):
    sd = 1.0 if c >= 0.0 else -1.0
    return 12.5 + 1.2 * math.sin(0.2 * d + 1.0) + 0.8 * math.sin(0.5 * d + sd) + 0.3 * math.sin(1.7 * d + 2.0 * sd)


def back(c):
    return -14.0 + 0.8 * math.sin(0.3 * c + 0.4)


def front(c):
    return 15.5 - 0.8 * math.sin(0.35 * c + 1.0)


def stepped(q, c):
    """How far down the barrier's face has dropped (0 to 1) at q across it: two rounded steps, their
    widths and heights varying along it."""
    q1 = 0.45 + 0.12 * math.sin(2.1 * c)
    h1 = 0.5 + 0.12 * math.sin(1.3 * c + 1.0)
    for qa, qb, ha, hb in ((0.0, q1, 0.0, h1), (q1, 1.0, h1, 1.0)):
        if q < qb:
            u = (q - qa) / (qb - qa)
            return ha + (hb - ha) * smooth(u / 0.7), u > 0.7          # a rounded drop over most of the step, then its shelf
    return 1.0, True


FALLS = []                                                             # the streams over the barrier: many narrow, some wide sheets
fc = -15.0 + rng.uniform(0.0, 1.0)
while fc < 15.0:
    hw = rng.uniform(0.2, 0.5) if rng.random() < 0.65 else rng.uniform(0.6, 1.4)
    FALLS.append((fc + hw, hw))
    fc += 2 * hw + rng.uniform(0.4, 1.4)


def is_fall(c, q=0.0):
    """Whether a stream runs at c, q of the way down the barrier's face: the streams wander and widen
    as they fall."""
    return any(abs(c + 0.3 * q * math.sin(2.3 * c + 4.0 * q) - f) < hw * (1.0 + 0.4 * q) for f, hw in FALLS)


def bank_level(c, d):
    return LU + (LL - LU) * smooth((d - lip(c)) / (face(c) + 1.0))


def shore(c, d):
    """How far (c, d) lies outside the lakes in metres (negative inside them): the banks at the sides,
    behind and in front, and a ring of bank round the rim."""
    x, y = xy(c, d)
    return max(abs(c) - width(d, c), back(c) - d, d - front(c), PL.r(x, y) - (PL.reach - 2.0))


def cell(c, d):
    """The ground's height at (c, d) and what it is."""
    e = shore(c, d)
    if e > 0.0:
        return bank_level(c, d) + 0.02 + min(1.2, 0.3 * e) + 0.3 * smooth(e / 2.0) * noise.noise(Vector((c * 0.25, d * 0.25, 4.0))), 'bank'
    b, cw, fw = lip(c), crest(c), face(c)
    f = is_fall(c)
    if b - cw <= d < b + fw:
        top = LU + (0.03 if f else 0.3 + 0.35 * max(0.0, noise.noise(Vector((c * 0.6, 1.0, 0.5)))))
        if d < b:
            z = LU - 0.05 + (top - LU + 0.05) * smooth((d - b + cw) / 0.6)
            if -e < 0.5:
                return z, 'end'
            return z, 'lip' if f else 'crest'
        q = (d - b) / fw
        f = is_fall(c, q)
        drop, shelf = stepped(q, c)
        z = top + (LL - top) * drop + 0.1 * (1.0 - q) * noise.noise(Vector((c * 1.5, q * 4.0, 5.0)))
        side = smooth(-e / 1.2)                                        # the barrier's ends blend into the banks
        z = bank_level(c, d) + 0.02 + (z - bank_level(c, d) - 0.02) * side
        if side < 0.5:
            return z, 'end'
        if f:
            return z, 'lip' if shelf else 'fall'
        return z, 'moss' if shelf else 'face'
    if d < b:                                                          # the upper lake, deepest in its middle
        dist = min(-e, b - cw - d) + 0.5 * noise.noise(Vector((c * 0.3, d * 0.3, 8.0))) * smooth(-e / 1.5)
        return LU - 0.02 - 0.08 * smooth(-e / 0.6) - 2.3 * smooth((dist - 0.2) / 5.0) * (1.0 + 0.15 * noise.noise(Vector((c * 0.2, d * 0.2, 9.0)))), 'bedU'
    if is_fall(c, 1.0) and d - b - fw < 0.9 + 0.3 * noise.noise(Vector((c * 0.8, d * 0.8, 7.0))):
        return LL + 0.02, 'foam'
    dist = min(-e, d - b - fw) + 0.5 * noise.noise(Vector((c * 0.3, d * 0.3, 8.0))) * smooth(-e / 1.5)
    pool = smooth((c + 2.0) / 7.0)                                     # deep on the right, a rimstone shoal on the left
    z = LL - 0.02 - 0.08 * smooth(-e / 0.6) - (0.2 + 1.6 * pool) * smooth((dist - 0.2) / 3.5)
    if pool < 0.6 and dist > 0.5:
        q = (d - b - fw) / 1.8 + 0.35 * math.sin(0.6 * c) + 0.15 * math.sin(1.7 * c + 1.0)
        fr = q - math.floor(q)
        v = max(0.0, 1.0 - min(fr, 1.0 - fr) / 0.14) * (1.0 - pool / 0.6)
        z += (LL + 0.03 - z) * smooth(1.6 * v)
        if z > LL - 0.01:
            return z, 'ridge'
    return z, 'bedL'


def g(x, y):
    return cell(*cd(x, y))[0]


KINDS = ['bedU', 'bedL', 'lip', 'fall', 'foam', 'trav', 'moss', 'ridge', 'meadow', 'earth', 'cut']
MATS = ['jzBedU', 'jzBedL', 'jzLip', 'jzFall', 'jzFoam', 'jzTrav', 'jzMoss', 'jzRidge', 'jzMeadow', 'jzEarth', 'jzCut']


def pick(z, nz, x, y):
    kind = cell(*cd(x / S + PL.ox, y / S + PL.oy))[1]
    if kind == 'bank':
        kind = 'meadow' if nz > 0.62 else 'earth'
    elif kind == 'crest':
        kind = 'moss' if nz > 0.7 else 'trav'
    elif kind == 'end':                                                # where the barrier meets the banks
        kind = 'moss' if nz > 0.5 else 'earth'
    elif kind == 'face':                                               # the dry face mostly grown over with moss
        kind = 'moss' if noise.noise(Vector((x / S * 0.9, y / S * 0.9, z / S * 1.5))) > -0.25 else 'trav'
    return KINDS.index(kind)


ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in MATS], pick, rings=320, segs=940,
            side=KINDS.index('cut'), side_rows=20)
K = Kit(PL)


# ------------------------------------------------------------------ the water: clear surfaces over the floors
def water(name, mat, level, region):
    """The water's surface at level, in 0.3 m squares wherever region(c, d) holds and the floor lies
    below the bank's foot at all four corners; its ragged edge sinks under the banks."""
    step = 0.3
    n = int(PL.reach / step) + 1
    good, index, bm = {}, {}, bmesh.new()
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = i * step, j * step
            c, d = cd(x, y)
            good[(i, j)] = PL.r(x, y) < PL.reach - 0.8 and region(c, d) and g(x, y) < level + 0.45
    for i in range(-n, n):
        for j in range(-n, n):
            corners = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            if all(good[k] for k in corners):
                for k in corners:
                    if k not in index:
                        index[k] = bm.verts.new(PL.p(k[0] * step, k[1] * step, level))
                bm.faces.new([index[k] for k in corners])
    finish(name, bm, mat, smooth_sides=False)


water('jzLakeUpper', M['jzWaterU'], LU, lambda c, d: d < lip(c) - 0.05)
water('jzLakeLower', M['jzWaterL'], LL, lambda c, d: d > lip(c) + 0.7 * face(c))


# ------------------------------------------------------------------ drowned trunks on the floors
def drowned(level, kind, count, area, seed):
    """count tree trunks lying on the floor (kind) under the water at level, criss-crossing, some
    with a broken branch."""
    made = 0
    for _ in range(8000):
        if made >= count:
            break
        c, d = rng.uniform(*area[0]), rng.uniform(*area[1])
        a, L, r = rng.uniform(0.0, math.pi), rng.uniform(4.0, 8.0), rng.uniform(0.12, 0.2)
        pts = [(c + s * L * math.cos(a), d + s * L * math.sin(a)) for s in (-0.5, -0.17, 0.17, 0.5)]
        cells = [cell(pc, pd) for pc, pd in pts]
        if any(k != kind or z + 2 * r > level - 0.35 for z, k in cells):
            continue
        made += 1
        tube(f'trunk{seed}{made}', M['jzTrunk'], [PL.p(*xy(pc, pd), z + 0.7 * r) for (pc, pd), (z, _) in zip(pts, cells)], r * S).data.use_fill_caps = True
        for k in range(rng.choice((0, 1, 2))):
            s = rng.uniform(-0.3, 0.3)
            bc, bd = c + s * L * math.cos(a), d + s * L * math.sin(a)
            bb = a + rng.choice((-1.0, 1.0)) * rng.uniform(0.5, 1.0)
            bl = rng.uniform(0.8, 1.8)
            ec, ed = bc + bl * math.cos(bb), bd + bl * math.sin(bb)
            z0, z1 = cell(bc, bd)[0], cell(ec, ed)[0]
            if z1 + r < level - 0.3:
                tube(f'trunk{seed}{made}b{k}', M['jzTrunk'], [PL.p(*xy(bc, bd), z0 + 0.7 * r), PL.p(*xy(ec, ed), z1 + 0.4 * r)], 0.55 * r * S).data.use_fill_caps = True


drowned(LU, 'bedU', 12, ((-11.0, 11.0), (-13.0, -1.0)), 'U')
drowned(LL, 'bedL', 4, ((0.0, 11.0), (4.0, 13.0)), 'L')

# ------------------------------------------------------------------ the boardwalks: planks on stringers and posts, railings, a stair
WOOD, POSTS = bmesh.new(), bmesh.new()


def beam(bm, a, b, w, h):
    a, b = Vector(a), Vector(b)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((a + b) / 2) @ rot @ Matrix.Diagonal((w * S, h * S, d.length, 1.0)))


def boardwalk(points, lift=0.0):
    """A boardwalk 1.6 m wide through points (c, d, z of its deck): planks across it every 0.4 m (in
    steps where it climbs), two stringers under them, posts down to the water's floor or the bank, and
    a railing each side. Every other leg sits a little higher, and a branch by lift, so no planks lie
    flush where they meet."""
    for j, ((c0, d0, z0), (c1, d1, z1)) in enumerate(zip(points, points[1:])):
        z0, z1 = z0 + lift + 0.03 * (j % 2), z1 + lift + 0.03 * (j % 2)
        (x0, y0), (x1, y1) = xy(c0, d0), xy(c1, d1)
        L, a = math.hypot(x1 - x0, y1 - y0), math.atan2(y1 - y0, x1 - x0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        n = max(1, int(L / 0.4))
        for k in range(n):
            t = (k + 0.5) / n
            z = z0 + (z1 - z0) * (k + 1) / n if z1 < z0 else z0 + (z1 - z0) * k / n
            K.turned_box('plank', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, L / n - 0.06, 1.6, z - 0.08, z, a)
        for side in (-0.6, 0.6):
            beam(WOOD, PL.p(x0 - uy * side, y0 + ux * side, z0 - 0.17), PL.p(x1 - uy * side, y1 + ux * side, z1 - 0.17), 0.1, 0.16)
        nr = max(1, round(L / 1.5))
        for side in (-0.76, 0.76):
            beam(WOOD, PL.p(x0 - uy * side, y0 + ux * side, z0 + 0.9), PL.p(x1 - uy * side, y1 + ux * side, z1 + 0.9), 0.07, 0.07)
            for k in range(nr + (1 if j == len(points) - 2 else 0)):
                t = k / nr
                px, py, z = x0 + (x1 - x0) * t - uy * side, y0 + (y1 - y0) * t + ux * side, z0 + (z1 - z0) * t
                beam(POSTS, PL.p(px, py, z - 0.1), PL.p(px, py, z + 0.93), 0.07, 0.07)
        for k in range(int(L / 2.0) + 1):
            t = k * 2.0 / L
            for side in (-0.65, 0.65):
                px, py = x0 + (x1 - x0) * t - uy * side, y0 + (y1 - y0) * t + ux * side
                z = z0 + (z1 - z0) * t
                ground = g(px, py)
                if z - 0.25 > ground:
                    beam(POSTS, PL.p(px, py, ground - 0.3), PL.p(px, py, z - 0.25), 0.12, 0.12)


DL, DU = LL + 0.55, LU + 0.5
LOW = [(c, lip(c) + face(c) + 3.0 + 0.5 * math.sin(0.45 * c), DL) for c in [-13.0 + 1.3 * k for k in range(21)]]
c_end, d_end = LOW[-1][0], LOW[-1][1]
d_top = lip(12.0) - crest(12.0) - 1.0
STAIR = [(c_end, d_end, DL)]
for k in range(1, 7):                                                  # up the right bank beside the falls, kept on the bank
    dd = d_end + (d_top - d_end) * k / 6
    cc = width(dd, 1.0) + 0.7
    STAIR.append((cc, dd, max(g(*xy(cc, dd)) + 0.35, DL)))
UP = [STAIR[-1]] + [(c, lip(c) - crest(c) - 1.0, DU) for c in [11.0 - 1.2 * k for k in range(8)]]
boardwalk(LOW)
boardwalk(STAIR, lift=-0.05)
boardwalk(UP)
finish('boardwalkWood', WOOD, M['jzPlank'])
finish('boardwalkPosts', POSTS, M['jzPost'])

# ------------------------------------------------------------------ autumn trees and spruces round the shores, shrubs and moss on the barrier
ROUND = {}
SPRUCE = bmesh.new()
TREES = []


def round_blob(role, x, y, z, r, squat=1.0):
    ROUND.setdefault(role, []).append((PL.p(x, y, z), r * S, squat))


def broadleaf(x, y, h, r, role):
    """A broadleaf in autumn colour: a trunk under a rounded crown of leaf clusters."""
    z0 = g(x, y)
    tube(f'trunkTree{len(TREES)}', M['jzBark'], [PL.p(x, y, z0 - 0.2), PL.p(x, y, z0 + h * 0.62)], 0.05 * h * S).data.use_fill_caps = True
    round_blob(role, x, y, z0 + h * 0.76, r * 0.62, 0.85)
    for j in range(7):
        a = 2 * math.pi * j / 7 + rng.uniform(0.0, 0.5)
        round_blob(role, x + r * 0.58 * math.cos(a), y + r * 0.58 * math.sin(a), z0 + h * rng.uniform(0.6, 0.72), r * 0.45, 0.8)
    for j in range(3):
        a = 2 * math.pi * j / 3 + rng.uniform(0.0, 1.0)
        round_blob(role, x + r * 0.3 * math.cos(a), y + r * 0.3 * math.sin(a), z0 + h * 0.86, r * 0.42, 0.85)


def spruce(x, y, h, r):
    """A spruce: tiers of drooping cones narrowing up a straight trunk."""
    z0 = g(x, y)
    tube(f'trunkTree{len(TREES)}', M['jzBark'], [PL.p(x, y, z0 - 0.2), PL.p(x, y, z0 + h * 0.3)], 0.035 * h * S).data.use_fill_caps = True
    for k in range(6):
        rk, zk = r * (1.0 - 0.15 * k), z0 + h * (0.14 + 0.13 * k)
        depth = h * 0.3
        bmesh.ops.create_cone(SPRUCE, cap_ends=True, segments=14, radius1=rk * S, radius2=0.06 * rk * S, depth=depth * S,
                              matrix=Matrix.Translation(PL.p(x, y, zk + depth / 2)) @ Matrix.Rotation(rng.uniform(0, 1), 4, 'Z'))


COLOURS = ['gold'] * 7 + ['orange'] * 6 + ['yellow'] * 4 + ['olive'] * 3
placed = 0
for _ in range(9000):
    if placed >= 46:
        break
    c, d = rng.uniform(-20.0, 20.0), rng.uniform(-20.0, 20.0)
    x, y = xy(c, d)
    if shore(c, d) < 0.9:
        continue
    near = d > 7.0                                                     # the near bank keeps to its corners and low, so the pool and falls show
    if near and abs(c) < 9.5:
        continue
    conifer = rng.random() < (0.12 if near else 0.4)
    if near:
        h = rng.uniform(3.4, 4.8)
    else:
        h = rng.uniform(7.0, 9.5) if conifer else rng.uniform(5.0, 7.0)
    r = 0.22 * h if conifer else 0.36 * h
    if PL.r(x, y) + r > PL.reach - 0.4 or any(math.hypot(x - tx, y - ty) < 0.75 * (r + tr) for tx, ty, tr in TREES):
        continue
    if any(math.hypot(x - sx, y - sy) < r + 1.0 for sx, sy in [xy(sc, sd) for sc, sd, _ in STAIR + UP[:2]]):
        continue
    if conifer:
        spruce(x, y, h, r)
    else:
        broadleaf(x, y, h, r, rng.choice(COLOURS))
    TREES.append((x, y, r))
    placed += 1
finish('spruces', SPRUCE, M['jzSpruce'])

for c in (-9.5, -3.5, 4.5):                                            # a few small trees rooted on the dry barrier
    while is_fall(c):
        c += 0.3
    x, y = xy(c, lip(c) - crest(c) * 0.4)
    h = rng.uniform(2.4, 3.0)
    broadleaf(x, y, h, 0.4 * h, rng.choice(('gold', 'orange')))
    TREES.append((x, y, 0.4 * h))
for k in range(-58, 59):                                               # shrubs along the barrier's dry stretches
    c = k / 4.0
    if is_fall(c) or rng.random() < 0.45 or shore(c, lip(c)) > -0.3:
        continue
    x, y = xy(c, lip(c) - crest(c) * rng.uniform(0.15, 0.7))
    r = rng.uniform(0.35, 0.7)
    round_blob(rng.choice(('shrubO', 'shrubG', 'shrubY')), x, y, g(x, y) + r * 0.4, r, 0.8)
for k in range(-62, 63):                                               # mossy travertine mounds on the dry face, spray at the falls' feet
    c = k * 0.24 + rng.uniform(-0.05, 0.05)
    b, fw = lip(c), face(c)
    if shore(c, b + fw) > -0.3:
        continue
    if not is_fall(c):
        if rng.random() < 0.3:
            continue
        r, u = rng.uniform(0.3, 0.8), rng.uniform(-0.05, 0.4)
        x, y = xy(c, b + fw * u)
        round_blob('mound', x, y, g(x, y) + r * 0.05, r, 0.55)
        u = rng.uniform(0.55, 0.85)
        if rng.random() < 0.3 and not is_fall(c, u):
            x, y = xy(c, b + fw * u)
            round_blob('mound', x, y, g(x, y) + 0.1, r * 0.6, 0.6)
    elif rng.random() < 0.45:
        x, y = xy(c, b + fw + 0.2)
        round_blob('spray', x, y, LL + 0.05, rng.uniform(0.25, 0.5), 0.5)
shrubs = 0
for _ in range(4000):                                                  # shrubs along the shores
    if shrubs >= 70:
        break
    c, d = rng.uniform(-20.0, 20.0), rng.uniform(-20.0, 20.0)
    x, y = xy(c, d)
    e = shore(c, d)
    r = rng.uniform(0.4, 0.8)
    if not 0.4 < e < 3.0 or PL.r(x, y) + r > PL.reach - 0.4 or any(math.hypot(x - tx, y - ty) < tr * 0.6 for tx, ty, tr in TREES):
        continue
    if any(math.hypot(x - sx, y - sy) < r + 1.0 for sx, sy in [xy(sc, sd) for sc, sd, _ in LOW[:2] + LOW[-2:] + STAIR + UP[:2]]):
        continue
    shrubs += 1
    round_blob(rng.choice(('shrubO', 'shrubG', 'shrubY')), x, y, g(x, y) + r * 0.35, r, 0.75)

PEOPLE = [(LOW[k][0], LOW[k][1], DL + 0.03 * (k % 2)) for k in (2, 5, 9, 12, 16)]
PEOPLE += [(UP[k][0], UP[k][1], DU) for k in (2, 7)] + [(STAIR[3][0], STAIR[3][1], STAIR[3][2] - 0.05)]
K.people([(*xy(c, d), z) for c, d, z in PEOPLE], PL.people_scale(1.0), seed=2251)
K.build({'plank': M['jzPlank']})
ROUND_MATS = {'gold': M['jzGold'], 'orange': M['jzOrange'], 'yellow': M['jzYellow'], 'olive': M['jzOlive'], 'shrubO': M['jzShrubO'],
              'shrubG': M['jzShrubG'], 'shrubY': M['jzShrubY'], 'mound': M['jzMound'], 'spray': M['jzSpray']}
for role, blobs in ROUND.items():
    blob_cloud(f'jz{role}Round', ROUND_MATS[role], blobs, subdivisions=3)
render('jiuzhaigou')

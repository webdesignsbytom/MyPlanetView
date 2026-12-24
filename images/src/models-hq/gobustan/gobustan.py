# Gobustan in the high-quality look (hq.py, parts.py), laid out in metres and drawn close, after the
# toon: the boulder field of Boyukdash on the dry, low semi-desert by the Caspian. Great blocks of
# weathered limestone, worn round and streaked dark with desert varnish, lie piled and stacked over the
# left of the tile, some resting on others. Two of them turn flat faces to the front, their ancient
# carvings cut as pale engraved lines: on the big one a row of dancing figures, a horned goat and a reed
# boat full of rowers, on the other a wild bull and two hunters with bows. The museum's gravel path winds
# in from the front right to a little viewing ground before the big face, with two signboards and
# visitors. The ground is cracked dry earth, gravel at the rocks' feet, stones and dry scrub strewn over
# it. On the right two mud volcanoes, small grey cones with crater rims and bubbling pools, dark wet mud
# running down their sides in tongues to an apron of cracked dried mud, little gryphons about them; the
# Caspian along the back.
# The ground is one piece with the base, the land and the sea cut straight at its edge.
# Run: blender -b --factory-startup -P gobustan.py -- gobustan-1024.png 1024 gobustan.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.085, origin=(0.0, 2.0))
S = PL.S
rng = random.Random(359)

M['gbSea'] = material('gbSea', '#3a8fbf', 0.05, vary='#4a9ec8', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['gbSand'] = material('gbSand', '#ddcfa8', 0.95, vary='#d2c39b', vary_scale=60, bump=0.2, bump_scale=500)
M['gbPath'] = material('gbPath', '#e2d7bd', 0.95, vary='#d6cab0', vary_scale=60, bump=0.3, bump_scale=600)
M['gbFace'] = material('gbFace', '#584e45', 0.9, vary='#665a50', vary_scale=22, bump=0.5, bump_scale=140)
M['gbCarve'] = material('gbCarve', '#d4c6a8', 0.95, vary='#c8b999', vary_scale=40, bump=0.3, bump_scale=200)
M['gbWet'] = material('gbWet', '#2a2724', 0.4, vary='#3d3833', vary_scale=20, coat=0.2, bump=0.3, bump_scale=200)
M['gbScrub'] = material('gbScrub', '#8d9566', 0.9, vary='#9aa070', vary_scale=10, bump=0.5, bump_scale=120)
M['gbDry'] = material('gbDry', '#a99d6c', 0.9, vary='#988c5e', vary_scale=10, bump=0.5, bump_scale=120)
M['gbSign'] = material('gbSign', '#6b4a30', 0.8, vary='#5e412a', vary_scale=30, bump=0.3, bump_scale=200)
M['gbBoard'] = material('gbBoard', '#efe6cf', 0.7)


def varnished(mat, dark, across, down):
    """Desert varnish: dark streaks running down the rock, a noise drawn out upright (`across` and `down`
    its scales in the tile's units) multiplied over the rock's own colour."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    src = bsdf.inputs['Base Color'].links[0].from_socket
    coord = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (across, across, down)
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Detail'].default_value = 3.0
    l.new(mp.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.5, (1, 1, 1, 1)
    els[1].position, els[1].color = 0.68, lin(dark)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(src, mix.inputs['A'])
    l.new(ramp.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


def cracked(name, base, vary, crack, scale, width, bump):
    """Dry ground cracked into plates: Voronoi cells (`scale` to the tile's unit), only their edges drawn,
    `width` of a cell wide, darkened by `crack` and pressed in; the plates stay flat."""
    mat = material(name, base, 0.95, vary=vary, vary_scale=scale * 0.4)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    src = bsdf.inputs['Base Color'].links[0].from_socket
    coord = n.new('ShaderNodeTexCoord')
    vor = n.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = scale
    l.new(coord.outputs['Object'], vor.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(crack)
    els[1].position, els[1].color = width, (1, 1, 1, 1)
    l.new(vor.outputs['Distance'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(src, mix.inputs['A'])
    l.new(ramp.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bnode = n.new('ShaderNodeBump')
    bnode.inputs['Strength'].default_value = bump
    bnode.inputs['Distance'].default_value = 0.002
    l.new(ramp.outputs['Color'], bnode.inputs['Height'])
    l.new(bnode.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def pebbled(name, light, dark, scale):
    """Gravel: Voronoi cells (`scale` to the tile's unit) for the pebbles, each its own shade between
    light and dark, each rounded."""
    mat = material(name, light, 0.95)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord')
    vor = n.new('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = scale
    l.new(coord.outputs['Object'], vor.inputs['Vector'])
    sep = n.new('ShaderNodeSeparateColor')
    l.new(vor.outputs['Color'], sep.inputs['Color'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = lin(light)
    mix.inputs['B'].default_value = lin(dark)
    l.new(sep.outputs['Red'], mix.inputs['Factor'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bnode = n.new('ShaderNodeBump')
    bnode.invert = True
    bnode.inputs['Strength'].default_value = 0.5
    bnode.inputs['Distance'].default_value = 0.002
    l.new(vor.outputs['Distance'], bnode.inputs['Height'])
    l.new(bnode.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['gbRock'] = varnished(material('gbRock', '#6e6152', 0.9, vary='#807262', vary_scale=14, bump=1.0, bump_scale=80), '#a39e99', 4.0, 0.5)
M['gbGround'] = cracked('gbGround', '#c9b48a', '#bba57b', '#b3a388', 17.0, 0.035, 0.3)      # dry earth
M['gbMud'] = material('gbMud', '#6b6761', 0.85, vary='#55514c', vary_scale=5, bump=0.7, bump_scale=90)
M['gbApron'] = cracked('gbApron', '#8b867e', '#77726b', '#5e5953', 22.0, 0.05, 0.5)         # dried mud
M['gbGravel'] = pebbled('gbGravel', '#b9a98b', '#8f806a', 47.0)

WATER = -0.8
VOLCANOES = ((9.5, 6.5, 5.0), (11.4, -2.6, 3.8))                     # centre and base radius
VOLC_H = (3.8, 2.9)                                                  # and height to the crater's rim
GRYPHONS = ((15.6, 2.2, 0.8), (5.4, 12.6, 0.7), (12.8, -7.9, 0.9), (9.2, -8.0, 0.7))   # little mud cones
PATH = ((12.6, -12.0), (8.8, -11.4), (5.0, -11.0), (1.5, -10.6), (-2.0, -9.6))
PLAZA = (-2.0, -9.6, 5.6, 1.5)                                       # the viewing ground before the big face
FACE1 = (-2.0, -7.2, 1.3)                    # a carved face: the x of its middle, the y of its face, metres to its unit
FACE2 = (-11.8, -1.3, 1.3)
FIELD = ((-6.0, 1.6, 3.2, 2.7, 3.0), (2.6, -0.5, 2.5, 2.2, 2.6), (-1.5, 1.8, 2.8, 2.4, 2.8), (5.6, -4.1, 1.8, 1.6, 1.7),     # the boulders
         (-3.4, 7.0, 2.6, 2.3, 2.6), (-10.4, 7.6, 2.6, 2.3, 2.6), (2.0, 8.0, 1.9, 1.7, 1.8), (4.2, 2.6, 1.9, 1.7, 1.7),     # on the ground:
         (-7.0, 10.8, 2.0, 1.8, 1.8), (-13.4, 5.2, 2.0, 1.8, 1.9), (-7.0, 5.4, 2.2, 2.0, 2.3), (0.8, 4.8, 2.0, 1.8, 2.0),  # x, y and
         (-1.0, 11.2, 1.7, 1.5, 1.5), (3.6, 10.6, 1.4, 1.3, 1.2), (-12.0, 10.0, 1.6, 1.4, 1.4), (-10.2, 4.4, 2.0, 1.8, 2.0),  # half sizes
         (-13.2, -4.6, 1.9, 1.6, 1.4), (-10.6, -9.0, 1.3, 1.1, 1.2), (-12.0, -7.6, 1.3, 1.1, 1.1), (-9.8, -5.6, 1.2, 1.0, 1.0),
         (7.4, -6.6, 1.3, 1.1, 1.1))
PILED = ((0, 0.4, 0.2, 2.0, 1.8, 1.9), (2, 0.4, 0.3, 1.9, 1.7, 1.7), (1, 0.2, 0.4, 1.5, 1.4, 1.4), (4, 0.3, 0.2, 1.8, 1.6, 1.7),
         (5, 0.4, 0.2, 1.8, 1.6, 1.6), (10, 0.2, 0.2, 1.6, 1.5, 1.5), (17, 0.2, 0.2, 0.9, 0.8, 0.8), (9, -0.2, 0.3, 1.3, 1.2, 1.2),
         (8, 0.3, 0.0, 1.2, 1.1, 1.1))       # boulders lying on others: the one under it, offset and half sizes
SIGNS = ((5.0, -8.4), (-8.6, -7.6))
SPOTS_XY = ((-7.0, -11.8), (-3.4, -12.9), (0.9, -12.5), (5.6, -11.6), (9.4, -10.2), (6.6, -9.4))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def coast(X):
    return 15.0 + 0.015 * X * X + 0.4 * math.sin(X / 2.2)


def path_dist(X, Y):
    best = 99.0
    for k in range(len(PATH) - 1):
        (xa, ya), (xb, yb) = PATH[k], PATH[k + 1]
        dx, dy = xb - xa, yb - ya
        t = min(1.0, max(0.0, ((X - xa) * dx + (Y - ya) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - xa - t * dx, Y - ya - t * dy))
    return best


def on_plaza(X, Y):
    return ((X - PLAZA[0]) / PLAZA[2]) ** 2 + ((Y - PLAZA[1]) / PLAZA[3]) ** 2 < 1.0


def by_faces(X, Y, m):
    """Whether (X, Y) is on a carved block or within m metres of it."""
    return (-7.6 - m < X < 3.6 + m and FACE1[1] - m < Y < -2.0) or (-15.5 - m < X < -8.0 + m and FACE2[1] - m < Y < 3.4)


def ground(X, Y):
    roll = 0.35 * math.sin(X / 6.3) * math.cos(Y / 5.1) + 0.2 * math.sin(X / 3.1 + Y / 4.0)
    return WATER + (0.8 + roll) * (1.0 - sst(-1.5, 0.5, Y - coast(X)))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > coast(X) + 0.3:
        return 0
    if Y > coast(X) - 1.5:
        return 1
    if path_dist(X, Y) < 1.1 or on_plaza(X, Y):
        return 3
    for vx, vy, r in VOLCANOES:
        if math.hypot(X - vx, Y - vy) < r + 1.4 + 0.4 * math.sin(3.0 * math.atan2(Y - vy, X - vx)):
            return 4
    for gx, gy, r in GRYPHONS:
        if math.hypot(X - gx, Y - gy) < r + 0.9:
            return 4
    if by_faces(X, Y, 1.2) or math.sin(X / 2.1 + 0.4) * math.cos(Y / 1.7) + 0.6 * math.sin(X / 0.9 - Y / 1.1) > 0.8:
        return 5
    for bd in FIELD:                                                    # gravel at the boulders' feet
        if math.hypot((X - bd[0]) / (bd[2] + 1.2), (Y - bd[1]) / (bd[3] + 1.2)) < 1.0 + 0.12 * math.sin(1.7 * X + 1.3 * Y):
            return 5
    return 2


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['gbSea'], M['gbSand'], M['gbGround'], M['gbPath'], M['gbApron'], M['gbGravel']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def boulder(name, x, y, z, sx, sy, sz, k, blend=0.75, yaw=0.0, tilt=0.0):
    """A boulder of weathered limestone: a block worn round at every edge and corner, its faces swelling
    and dimpled, turned and tilted. Gives back the height of its top."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=8, use_grid_fill=True)
    turn = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(tilt, 3, 'X')
    top = z
    for v in bm.verts:
        q = v.co.lerp(v.co.normalized(), blend)
        f = (1.0 + 0.13 * math.sin(2.1 * q.x + k) * math.cos(1.7 * q.y + 2 * k) + 0.07 * math.sin(3.7 * q.z + q.x + k)
             + 0.035 * math.sin(7.3 * q.x + 5.1 * q.y + k) + 0.02 * math.sin(13.0 * q.y - 11.0 * q.z))
        o = turn @ Vector((sx * q.x * f, sy * q.y * f, sz * q.z * f))
        v.co = PL.p(x + o.x, y + o.y, z + o.z)
        top = max(top, z + o.z)
    finish(name, bm, M['gbRock'], smooth_all=True)
    return top


def carved_block(name, face, w, h, d, k):
    """A great block with one flat face to the front, its outline rugged, narrowing to the back, w wide, h
    high and d deep in the face's units. Gives back the height of the top of the boulder behind it."""
    cx, fy, s = face
    front, back = [], []
    bm = bmesh.new()
    for j in range(28):
        t = 2 * math.pi * j / 28
        c, sn = math.cos(t), math.sin(t)
        n = 1.0 + 0.05 * math.sin(3 * t + k) + 0.03 * math.sin(7 * t + 2 * k)
        u = 0.5 * w * n * math.copysign(abs(c) ** 0.6, c)
        z = 0.5 * h - 0.3 + 0.5 * (h + 0.6) * n * math.copysign(abs(sn) ** 0.6, sn)
        front.append(bm.verts.new(PL.p(cx + s * u, fy, s * z)))
        back.append(bm.verts.new(PL.p(cx + 0.8 * s * u, fy + s * d, 0.75 * s * z)))
    add_prism(bm, front, back)
    finish(name, bm, M['gbFace'])
    return boulder(name + 'Back', cx, fy + 0.62 * s * d, 0.45 * s * h, 0.44 * s * w, 0.42 * s * d, 0.5 * s * h, k + 5)


def engrave(face, outline):
    """A shape cut into a carved face, its outline (u, z) in the face's units, u across from its middle."""
    cx, fy, s = face
    K.relief('carve', 0.0, fy - 0.01, 0.0, -1.0, -0.03, 0.025, [(cx + s * u, s * z) for u, z in outline])


def stroke(face, pts, w=0.15):
    """One engraved line on a carved face: a polyline of (u, z) points, w wide."""
    left, right = [], []
    for i, (u, z) in enumerate(pts):
        if i == 0:
            du, dz = pts[1][0] - u, pts[1][1] - z
        elif i == len(pts) - 1:
            du, dz = u - pts[i - 1][0], z - pts[i - 1][1]
        else:
            du, dz = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(du, dz)
        nu, nz = -dz / L * 0.5 * w, du / L * 0.5 * w
        left.append((u + nu, z + nz))
        right.append((u - nu, z - nz))
    engrave(face, left + list(reversed(right)))


def dot(face, u, z, r):
    engrave(face, [(u + r * math.cos(math.pi * j / 6), z + r * math.sin(math.pi * j / 6)) for j in range(12)])


def dancer(face, x, z, s):
    dot(face, x, z + 0.93 * s, 0.11 * s)
    stroke(face, [(x, z + 0.8 * s), (x, z + 0.45 * s)])
    stroke(face, [(x - 0.3 * s, z + 0.98 * s), (x - 0.17 * s, z + 0.72 * s), (x, z + 0.74 * s), (x + 0.17 * s, z + 0.72 * s), (x + 0.3 * s, z + 0.98 * s)])
    stroke(face, [(x - 0.24 * s, z), (x - 0.11 * s, z + 0.25 * s), (x, z + 0.46 * s), (x + 0.11 * s, z + 0.25 * s), (x + 0.24 * s, z)])


def beast(face, x, z, s, horns):
    """A four-legged beast facing right: back, belly, legs, head; horns 'goat' (swept back) or 'bull' (forward)."""
    stroke(face, [(x - 0.55 * s, z + 0.5 * s), (x - 0.3 * s, z + 0.6 * s), (x + 0.25 * s, z + 0.6 * s), (x + 0.5 * s, z + 0.65 * s), (x + 0.68 * s, z + 0.78 * s)])
    stroke(face, [(x - 0.55 * s, z + 0.5 * s), (x - 0.45 * s, z + 0.32 * s), (x + 0.4 * s, z + 0.32 * s), (x + 0.5 * s, z + 0.5 * s)])
    for lx, kx in ((-0.42, -0.02), (-0.28, 0.03), (0.25, -0.02), (0.38, 0.04)):
        stroke(face, [(x + lx * s, z + 0.34 * s), (x + (lx + kx) * s, z)])
    stroke(face, [(x + 0.68 * s, z + 0.78 * s), (x + 0.82 * s, z + 0.62 * s)])
    if horns == 'goat':
        stroke(face, [(x + 0.66 * s, z + 0.8 * s), (x + 0.6 * s, z + 1.05 * s), (x + 0.45 * s, z + 1.2 * s), (x + 0.28 * s, z + 1.18 * s), (x + 0.2 * s, z + 1.05 * s)])
    else:
        stroke(face, [(x + 0.66 * s, z + 0.8 * s), (x + 0.78 * s, z + 0.98 * s), (x + 0.95 * s, z + 1.02 * s)])
        stroke(face, [(x + 0.6 * s, z + 0.8 * s), (x + 0.6 * s, z + 1.0 * s), (x + 0.72 * s, z + 1.12 * s)])
    stroke(face, [(x - 0.55 * s, z + 0.5 * s), (x - 0.72 * s, z + 0.3 * s)])


def boat(face, x0, x1, z, rowers):
    """A reed boat: its crescent hull drawn twice, the prow and stern swept up, the rowers standing in it."""
    stroke(face, [(x0, z + 0.75), (x0 + 0.35, z + 0.18), (x0 + 0.9, z), (x1 - 0.9, z), (x1 - 0.35, z + 0.18), (x1, z + 0.75)])
    stroke(face, [(x0 + 0.55, z + 0.3), (x0 + 1.0, z + 0.25), (x1 - 1.0, z + 0.25), (x1 - 0.55, z + 0.3)], 0.11)
    for j in range(rowers):
        u = x0 + 1.1 + (x1 - x0 - 2.2) * j / (rowers - 1)
        stroke(face, [(u, z + 0.32), (u + 0.08, z + 0.85)], 0.12)
        dot(face, u + 0.1, z + 0.98, 0.09)


# ------------------------------------------------------------------ the two carved blocks and their engravings
top1 = carved_block('carvedBlock', FACE1, 8.5, 4.4, 3.8, 1)
for u in (-3.0, -2.0, -1.0, 0.0):
    dancer(FACE1, u, 2.3, 1.4)
beast(FACE1, 2.2, 2.0, 1.5, 'goat')
boat(FACE1, -3.2, 3.2, 0.75, 6)
boulder('carvedBlockCap', -3.2, -4.0, top1 + 0.8, 2.0, 1.6, 1.5, 9, yaw=0.5, tilt=0.12)       # a boulder lying on the big block
carved_block('carvedBlock2', FACE2, 5.6, 3.8, 3.4, 4)
beast(FACE2, -1.0, 1.4, 1.7, 'bull')
for u in (1.4, 2.1):
    dancer(FACE2, u, 0.8, 1.2)
    stroke(FACE2, [(u + 0.2, 1.7), (u + 0.35, 1.95), (u + 0.2, 2.2)], 0.1)              # their bows

# ------------------------------------------------------------------ the boulder field, piled and stacked
TOPS = []
for k, (x, y, sx, sy, sz) in enumerate(FIELD):
    TOPS.append(boulder(f'boulder{k}', x, y, ground(x, y) + 0.45 * sz, sx, sy, sz, k + 11, yaw=rng.uniform(-0.6, 0.6), tilt=rng.uniform(-0.12, 0.12)))
for k, (j, dx, dy, sx, sy, sz) in enumerate(PILED):
    boulder(f'piled{k}', FIELD[j][0] + dx, FIELD[j][1] + dy, TOPS[j] + 0.55 * sz, sx, sy, sz, k + 31, yaw=rng.uniform(-1.0, 1.0), tilt=rng.uniform(-0.2, 0.2))

# ------------------------------------------------------------------ the mud volcanoes: cones with crater rims and pools, wet mud running down


def cone_z(h, rr):
    """The height of a mud volcano's side rr of its radius out: h at the rim (rr 0.2), nothing at the foot."""
    return h * ((1.0 - rr) / 0.8) ** 1.2


def lumps(a, z, k):
    """How far a mud volcano's side swells out at the angle a and height z: its ribs and gullies."""
    return 1.0 + 0.04 * math.sin(5 * a + k + z) + 0.02 * math.sin(11 * a + 2 * z) + 0.012 * math.sin(17 * a + k)


def tongue(name, mat, vx, vy, gz, R, h, k, a, r0, wide):
    """A tongue of mud down a volcano's side at the angle a, from r0 of its radius out to its foot, swelling
    and widening as it runs down. Gives back the angle at which it reaches the foot."""
    flow = bmesh.new()
    rows = []
    for m in range(19):
        rr = r0 + (1.0 - r0) * m / 18
        half = wide * (0.15 + 0.13 * rr * R + 0.06 * math.sin(7.0 * rr + 3 * a))
        bulge = wide * (0.08 + 0.04 * rr * R)
        b = a + 0.15 * math.sin(4.0 * rr + 3 * a)
        zc = cone_z(h, rr)
        row = []
        for s, up in ((-1.0, 0.0), (-0.5, 0.8), (0.0, 1.0), (0.5, 0.8), (1.0, 0.0)):
            c = b + s * half / (rr * R)
            rad = rr * R * lumps(c, zc, k)
            row.append(flow.verts.new(PL.p(vx + rad * math.cos(c), vy + rad * math.sin(c), gz + zc - 0.04 + up * bulge)))
        rows.append(row)
    for m in range(18):
        for i in range(4):
            flow.faces.new((rows[m][i], rows[m + 1][i], rows[m + 1][i + 1], rows[m][i + 1]))
    finish(name, flow, mat, smooth_all=True)
    return b


RING = [2 * math.pi * j / 128 for j in range(128)]
for k, ((vx, vy, R), h) in enumerate(zip(VOLCANOES, VOLC_H)):
    gz = ground(vx, vy)
    prof = [(1.05, -0.3)] + [(1.0 - 0.05 * j, cone_z(h, 1.0 - 0.05 * j)) for j in range(17)] + [(0.17, h + 0.12), (0.14, h - 0.1), (0.1, h - 0.35), (0.04, h - 0.45)]
    loft(f'volcano{k}', M['gbMud'], [[PL.p(vx + rr * R * lumps(a, z, k) * math.cos(a), vy + rr * R * lumps(a, z, k) * math.sin(a), gz + z) for a in RING] for rr, z in prof])
    cylinder(f'pool{k}', M['gbWet'], 0.11 * R * S, 0.05 * S, PL.p(vx, vy, gz + h - 0.42), segs=32)
    for j in range(3):
        a = 2 * math.pi * j / 3 + k
        K.blob('bubble', vx + 0.05 * R * math.cos(a), vy + 0.05 * R * math.sin(a), gz + h - 0.36, 0.1 + 0.04 * j, 1.0)
    for j, a in enumerate((-1.75, -0.7, -2.6)):                                       # fresh wet mud from the crater
        b = tongue(f'flow{k}_{j}', M['gbWet'], vx, vy, gz, R, h, k, a, 0.19, 1.0)
        lobes = []
        for rr, side, r in ((1.02, 0.0, 0.5 + 0.12 * R), (1.12, 0.12, 0.35 + 0.08 * R)):           # spread out in lobes at the foot
            lx, ly = vx + rr * R * math.cos(b + side), vy + rr * R * math.sin(b + side)
            lobes.append((PL.p(lx, ly, ground(lx, ly)), r * S, 0.25))
        blob_cloud(f'lobe{k}_{j}', M['gbWet'], lobes, subdivisions=3)
for k, (x, y, r) in enumerate(GRYPHONS):                                              # little gryphons, each with its pool
    z = ground(x, y)
    lathe(f'gryphon{k}', M['gbMud'], [(r * S, -0.2 * S), (0.75 * r * S, 0.45 * r * S), (0.45 * r * S, 1.05 * r * S), (0.24 * r * S, 1.4 * r * S),
                                      (0.17 * r * S, 1.48 * r * S), (0.11 * r * S, 1.3 * r * S), (0.0, 1.26 * r * S)], PL.p(x, y, z), segs=24, smooth=True)
    cylinder(f'gryphonPool{k}', M['gbWet'], 0.12 * r * S, 0.03 * S, PL.p(x, y, z + 1.28 * r), segs=16)
    K.blob('bubble', x + 0.8 * r, y - 0.5 * r, z, 0.45 * r, 0.3)

# ------------------------------------------------------------------ the signboards, the scrub, the stones, the visitors
for k, (x, y) in enumerate(SIGNS):
    z = ground(x, y)
    for dx in (-0.5, 0.5):
        bar(f'signPost{k}{dx}', M['gbSign'], PL.p(x + dx, y, z - 0.2), PL.p(x + dx, y, z + 1.0), 0.1 * S)
    K.box('sign', x - 0.7, y - 0.06, x + 0.7, y + 0.06, z + 0.75, z + 1.55)
    K.box('board', x - 0.6, y - 0.08, x + 0.6, y - 0.06, z + 0.85, z + 1.45)


def open_ground(X, Y, m):
    """Whether (X, Y) is bare desert, m metres clear of the path, the rocks, the mud, the signs, the
    visitors and the edge."""
    clear = PL.r(X, Y) < PL.reach - 1.2 and Y < coast(X) - 2.0 and path_dist(X, Y) > 1.0 + m and not on_plaza(X, Y) and not by_faces(X, Y, m)
    for vx, vy, r in VOLCANOES:
        clear = clear and math.hypot(X - vx, Y - vy) > r + 1.0 + m
    for gx, gy, r in GRYPHONS:
        clear = clear and math.hypot(X - gx, Y - gy) > r + 0.3 + m
    for bd in FIELD:
        clear = clear and math.hypot((X - bd[0]) / (bd[2] + m), (Y - bd[1]) / (bd[3] + m)) > 1.0
    for sx, sy in SIGNS:
        clear = clear and math.hypot(X - sx, Y - sy) > 0.8 + m
    for px, py in SPOTS_XY:
        clear = clear and math.hypot(X - px, Y - py) > 0.6 + m
    return clear


def scatter(n, m):
    """n spots on open ground, m metres clear."""
    spots = []
    while len(spots) < n:
        X, Y = rng.uniform(-17.0, 17.0), rng.uniform(-16.0, 18.0)
        if open_ground(X, Y, m):
            spots.append((X, Y))
    return spots


for X, Y in scatter(60, 0.4):                                                         # grey-green saltbush
    r = rng.uniform(0.3, 0.7)
    K.blob('scrub', X, Y, ground(X, Y) + 0.5 * r, r, 0.65)
    K.blob('scrub', X + 0.6 * r, Y + 0.3 * r, ground(X, Y) + 0.35 * r, 0.7 * r, 0.65)
for X, Y in scatter(40, 0.4):                                                         # and straw-dry tufts
    r = rng.uniform(0.25, 0.55)
    K.blob('dry', X, Y, ground(X, Y) + 0.45 * r, r, 0.6)
    K.blob('dry', X - 0.5 * r, Y + 0.4 * r, ground(X, Y) + 0.3 * r, 0.65 * r, 0.6)
for k, (X, Y) in enumerate(scatter(46, 0.1)):                                        # stones strewn over the desert
    r = rng.uniform(0.15, 0.45)
    boulder(f'stone{k}', X, Y, ground(X, Y) + 0.2 * r, r, 0.85 * r, 0.6 * r, k + 60, blend=0.7, yaw=rng.uniform(0.0, 3.0))
SPOTS = [(x, y, ground(x, y)) for x, y in SPOTS_XY]
K.people(SPOTS, PL.people_scale(), seed=359)
K.build({'carve': M['gbCarve'], 'bubble': M['gbWet'], 'sign': M['gbSign'], 'board': M['gbBoard'], 'scrub': M['gbScrub'], 'dry': M['gbDry']})

# turned a little so the carved faces look to the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('gobustan')

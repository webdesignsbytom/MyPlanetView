# Hampi in the high-quality look (hq.py), laid out in metres (the courtyard drawn smaller, to fit): the
# Vittala temple's granite courtyard: the stone chariot in front, on its moulded base and four stone
# wheels, the steps up to its doorway and its tiered top (its elephants, being sculpture, left out);
# the great pillared hall behind on its moulded plinth, its rows of clustered pillars under the roof's
# deep curving eaves; the shrine behind it under its stepped tower; the pillared cloister round the
# courtyard; outside, the great rounded granite boulders heaped over the land, coconut palms, banana
# plants and scrub on the red earth, and the Tungabhadra behind with a round coracle; visitors.
# Run: blender -b --factory-startup -P hampi.py -- hampi-1024.png 1024 hampi.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1509)
S = 0.036                       # scene units per metre


def ashlar(name, base, mortar, vary, w, h, rough=0.82):
    """Coursed ashlar on every face: blocks w x h metres, laid on x and z on the faces turned to y, on
    y and z on those turned to x, and as paving on the tops."""
    mat = material(name, base, rough, vary=vary, vary_scale=12)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    cols, facs = [], []
    for a, b in (('X', 'Z'), ('Y', 'Z'), ('X', 'Y')):
        comb = n.new('ShaderNodeCombineXYZ')
        l.new(sep.outputs[a], comb.inputs['X'])
        l.new(sep.outputs[b], comb.inputs['Y'])
        br = n.new('ShaderNodeTexBrick')
        br.inputs['Color1'].default_value = (1, 1, 1, 1)
        br.inputs['Color2'].default_value = (0.86, 0.85, 0.83, 1)
        br.inputs['Mortar'].default_value = lin(mortar)
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = 0.07 * S
        br.inputs['Brick Width'].default_value = w * S
        br.inputs['Row Height'].default_value = h * S
        l.new(comb.outputs['Vector'], br.inputs['Vector'])
        cols.append(br.outputs['Color'])
        facs.append(br.outputs['Fac'])
    nsep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Normal'], nsep.inputs['Vector'])           # the object's own normal, as the blocks are laid in its space
    pick = []
    for axis in ('X', 'Z'):
        ab = n.new('ShaderNodeMath')
        ab.operation = 'ABSOLUTE'
        l.new(nsep.outputs[axis], ab.inputs[0])
        gt = n.new('ShaderNodeMath')
        gt.operation = 'GREATER_THAN'
        gt.inputs[1].default_value = 0.5
        l.new(ab.outputs[0], gt.inputs[0])
        pick.append(gt.outputs[0])

    def choose(kind, outs):
        m1 = n.new('ShaderNodeMix')
        m1.data_type = kind
        l.new(pick[0], m1.inputs['Factor'])
        key = 'A' if kind == 'RGBA' else 2
        sa, sb = (m1.inputs['A'], m1.inputs['B']) if kind == 'RGBA' else (m1.inputs[2], m1.inputs[3])
        l.new(outs[0], sa)
        l.new(outs[1], sb)
        m2 = n.new('ShaderNodeMix')
        m2.data_type = kind
        l.new(pick[1], m2.inputs['Factor'])
        ta, tb = (m2.inputs['A'], m2.inputs['B']) if kind == 'RGBA' else (m2.inputs[2], m2.inputs[3])
        l.new(m1.outputs['Result'] if kind == 'RGBA' else m1.outputs[0], ta)
        l.new(outs[2], tb)
        return m2.outputs['Result'] if kind == 'RGBA' else m2.outputs[0]

    colour = choose('RGBA', cols)
    fac = choose('FLOAT', facs)
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    src = bsdf.inputs['Base Color'].links[0].from_socket
    l.new(src, mul.inputs['A'])
    l.new(colour, mul.inputs['B'])
    l.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.55
    bump.inputs['Distance'].default_value = 0.0015
    l.new(fac, bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['granite'] = ashlar('templeGranite', '#bba68b', '#988670', '#ad9a80', 1.2, 0.6)
M['flags'] = ashlar('courtFlags', '#c2b39d', '#9e907c', '#b5a690', 1.8, 1.2)
M['carved'] = material('carvedGranite', '#b29d82', 0.85, vary='#a38f75', vary_scale=40, bump=0.8, bump_scale=700)
M['boulder'] = material('hampiBoulder', '#ad8a6c', 0.88, vary='#937159', vary_scale=5, bump=0.45, bump_scale=70)
M['earth'] = material('redEarth', '#b8875f', 0.95, vary='#a97a54', vary_scale=7, bump=0.25, bump_scale=300)
M['scrub'] = material('scrub', '#6f8a45', 0.9, vary='#5f7a3a', vary_scale=9, bump=0.4, bump_scale=120)
M['palmTrunk'] = material('palmTrunk', '#7a5f45', 0.85, vary='#6a5038', vary_scale=30, bump=0.35, bump_scale=220)
M['frond'] = material('palmFrond', '#4f8a3a', 0.8, vary='#5f9a45', vary_scale=14)
M['banana'] = material('bananaLeaf', '#6aa543', 0.7, vary='#7bb54f', vary_scale=10)
M['wicker'] = material('coracleWicker', '#7d6240', 0.9, vary='#6b5336', vary_scale=60, bump=0.6, bump_scale=500)
M['dark'] = material('doorwayDark', '#2e2620', 0.8)
bpy.data.objects['turf'].data.materials[0] = M['earth']           # the red earth to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, -2.0                # the plan's middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y):
    q = P(x, y, 0.0)
    return (q.x, q.y)


def W(x, y, z, w, h, normal, shape):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def plinth(bm, x0, x1, y0, y1, z0, h):
    """A moulded base: a footing, a recessed band, a projecting roll and a top course."""
    for d, a, b in ((0.0, 0.0, 0.3), (0.35, 0.3, 0.55), (0.12, 0.55, 0.75), (0.4, 0.75, 0.88), (0.08, 0.88, 1.0)):
        mbox(bm, x0 + d, x1 - d, y0 + d, y1 - d, z0 + a * h, z0 + b * h)


def eaves(name, x0, x1, y0, y1, z, out=1.4, drop=0.9, t=0.35):
    """The deep curving eave (kapota) round a flat roof."""
    rings = []
    for o, dz in ((0.0, 0.0), (out * 0.45, -drop * 0.2), (out * 0.8, -drop * 0.6), (out, -drop)):
        rings.append([P(x, y, z + dz) for x, y in ((x0 - o, y0 - o), (x1 + o, y0 - o), (x1 + o, y1 + o), (x0 - o, y1 + o))])
    rings.append([P(x, y, z - drop - t) for x, y in ((x0 - out, y0 - out), (x1 + out, y0 - out), (x1 + out, y1 + out), (x0 - out, y1 + out))])
    loft(name, M['granite'], rings, cap=False, smooth=False)


granite, carved = bmesh.new(), bmesh.new()

# ------------------------------------------------------------------ the courtyard and the cloister round it
slab('courtyard', M['flags'], [Q(-18.0, -60.0), Q(18.0, -60.0), Q(18.0, 18.0), Q(-18.0, 18.0)], Z0, Z0 + 0.2 * S, margin=0.01)
for s in (-1, 1):
    xa, xb = sorted((s * 18.0, s * 21.5))
    mbox(granite, xa, xb, -4.0, 21.5, 0.0, 0.6)
    mbox(granite, (xb - 0.6) if s > 0 else xa, (xb) if s > 0 else (xa + 0.6), -4.0, 21.5, 0.6, 3.7)     # the outer wall
    mbox(granite, xa - 0.3, xb + 0.3, -4.3, 21.8, 3.7, 4.2)
    for y in [-3.0 + 3.0 * i for i in range(8)]:
        mbox(carved, s * 18.4 - 0.25, s * 18.4 + 0.25, y - 0.25, y + 0.25, 0.6, 3.7)
mbox(granite, -18.0, 18.0, 18.0, 21.5, 0.0, 0.6)
mbox(granite, -18.0, 18.0, 20.9, 21.5, 0.6, 3.7)
mbox(granite, -17.7, 17.7, 17.7, 21.8, 3.7, 4.2)                      # meeting the side roofs, never overlapping them
for x in [-15.6 + 3.12 * i for i in range(11)]:
    mbox(carved, x - 0.25, x + 0.25, 18.15, 18.65, 0.6, 3.7)

# ------------------------------------------------------------------ the great pillared hall
HX, HY0, HY1 = 9.5, -3.0, 9.0
HP = 1.8                                                              # the plinth's height
plinth(granite, -HX, HX, HY0, HY1, 0.0, HP)
for i in range(5):                                                    # the steps up its front
    mbox(granite, -2.4, 2.4, HY0 - 2.2 + 0.44 * i, HY0 + 0.4, 0.0, HP * (i + 1) / 5)
for s in (-1, 1):
    mbox(carved, s * 2.4 - 0.3, s * 2.4 + 0.3, HY0 - 2.4, HY0 + 0.4, 0.0, HP + 0.5)
XS = [-8.0 + 3.2 * i for i in range(6)]
YS = [HY0 + 1.2 + 3.3 * j for j in range(4)]
for i, x in enumerate(XS):
    for j, y in enumerate(YS):
        mbox(carved, x - 0.42, x + 0.42, y - 0.42, y + 0.42, HP, HP + 4.2)
        mbox(carved, x - 0.55, x + 0.55, y - 0.55, y + 0.55, HP + 1.6, HP + 2.0)          # the band round its middle
        mbox(carved, x - 0.8, x + 0.8, y - 0.28, y + 0.28, HP + 4.2, HP + 4.6)            # the bracket capital
        mbox(carved, x - 0.28, x + 0.28, y - 0.8, y + 0.8, HP + 4.2, HP + 4.6)
        if i in (0, 5) or j in (0, 3):                                                   # the outer ones clustered with colonettes
            for dx, dy in ((-0.6, -0.6), (0.6, -0.6), (-0.6, 0.6), (0.6, 0.6)):
                bmesh.ops.create_cone(carved, cap_ends=True, cap_tris=False, segments=8, radius1=0.16 * S, radius2=0.16 * S, depth=4.2 * S,
                                      matrix=Matrix.Translation(P(x + dx, y + dy, HP + 2.1)))
RZ = HP + 4.6
mbox(granite, -HX - 0.4, HX + 0.4, HY0 - 0.4, HY1 + 0.4, RZ, RZ + 0.5)
eaves('hallEaves', -HX - 0.4, HX + 0.4, HY0 - 0.4, HY1 + 0.4, RZ + 0.5)
mbox(granite, -HX, HX, HY0, HY1, RZ + 0.5, RZ + 1.3)                  # the parapet course
mbox(granite, -HX + 1.2, HX - 1.2, HY0 + 1.2, HY1 - 1.2, RZ + 1.3, RZ + 1.7)

# ------------------------------------------------------------------ the shrine and its stepped tower
VX, VY0, VY1 = 6.0, HY1, 16.5
plinth(granite, -VX, VX, VY0, VY1, 0.0, HP)
mbox(granite, -VX + 0.6, VX - 0.6, VY0 + 0.3, VY1 - 0.6, HP, 7.6)
for k, (half, d, z0, z1) in enumerate(((VX - 0.2, 0.0, 7.6, 8.1), (VX - 1.0, 0.8, 8.1, 10.0), (VX - 1.3, 1.1, 10.0, 10.4), (VX - 2.4, 2.2, 10.4, 12.0), (VX - 2.7, 2.5, 12.0, 12.4), (VX - 3.7, 3.5, 12.4, 13.8))):
    mbox(granite, -half, half, VY0 + 0.3 + d, VY1 - 0.6 - d, z0, z1)
vc = P(0.0, (VY0 + VY1) / 2 - 0.15, 13.8)
lathe('shrineDome', M['granite'], [(r * S, q * S) for r, q in ((0.0, 0.0), (2.6, 0.0), (2.9, 0.6), (2.8, 1.4), (2.2, 2.2), (1.0, 2.7), (0.35, 2.8), (0.5, 3.1), (0.2, 3.7), (0.0, 4.1))], vc, segs=8, smooth=False)

# ------------------------------------------------------------------ the stone chariot
CY = -13.5
plinth(carved, -2.7, 2.7, CY - 3.2, CY + 3.2, 0.0, 1.7)
mbox(carved, -2.2, 2.2, CY - 2.7, CY + 2.7, 1.7, 4.9)                       # the shrine
for dx in (-2.2, 2.2):
    for dy in (-2.7, 2.7):
        mbox(carved, dx - 0.3, dx + 0.3, CY + dy - 0.3, CY + dy + 0.3, 1.7, 4.9)  # its corner pilasters
mbox(carved, -2.8, 2.8, CY - 3.3, CY + 3.3, 4.9, 5.35)                        # the cornice
mbox(carved, -2.0, 2.0, CY - 2.5, CY + 2.5, 5.35, 6.1)
mbox(carved, -2.3, 2.3, CY - 2.8, CY + 2.8, 6.1, 6.4)
mbox(carved, -1.4, 1.4, CY - 1.8, CY + 1.8, 6.4, 7.1)
lathe('chariotTop', M['carved'], [(r * S, q * S) for r, q in ((0.0, 0.0), (1.5, 0.0), (1.6, 0.4), (1.2, 1.0), (0.5, 1.3), (0.3, 1.5), (0.35, 1.8), (0.0, 2.2))], P(0.0, CY, 7.1), segs=8)
for i in range(6):                                                    # the narrow steps up to its door
    mbox(carved, -0.75, 0.75, CY - 3.2 - 2.4 + 0.4 * i, CY - 3.2, 0.0, 1.7 * (i + 1) / 6)
windows('chariotDoor', M['dark'], [W(0.0, CY - 2.7, 1.8, 1.0, 1.9, (0, -1), 'rect')], depth=0.008)
for s in (-1, 1):                                                     # the four stone wheels
    for dy in (-1.75, 1.75):
        x = s * 2.95
        m = Matrix.Translation(P(x, CY + dy, 1.25)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
        bmesh.ops.create_cone(carved, cap_ends=True, cap_tris=False, segments=32, radius1=1.32 * S, radius2=1.32 * S, depth=0.34 * S, matrix=m)       # the rim
        bmesh.ops.create_cone(carved, cap_ends=True, cap_tris=False, segments=16, radius1=0.42 * S, radius2=0.42 * S, depth=0.8 * S, matrix=m)        # the hub
        for sp in range(8):                                                                                                                         # the spokes
            a = math.pi * sp / 8
            ms = Matrix.Translation(P(x + s * 0.2, CY + dy, 1.25)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Diagonal((0.12 * S, 2.3 * S, 0.16 * S, 1))
            bmesh.ops.create_cube(carved, size=1.0, matrix=ms)
        annulus('wheelRim%d%d' % (s + 1, int(dy > 0)), M['carved'], 1.32 * S, 1.02 * S, -0.09 * S, 0.09 * S, segs=32,             # the raised rim in relief
                matrix=Matrix.Translation(P(x + s * 0.2, CY + dy, 1.25)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
finish('temple', granite, M['granite'], smooth_sides=False)
finish('carving', carved, M['carved'], smooth_sides=False)

# ------------------------------------------------------------------ the river behind, the boulders, palms, banana plants
BY = 25.0
slab('tungabhadra', M['water'], [Q(-99, BY), Q(99, BY), Q(99, 99), Q(-99, 99)], Z0 - 0.4 * S, Z0 + 0.25 * S, margin=0.01)
cc = P(8.0, 31.0, 0.0)
lathe('coracle', M['wicker'], [(r * S, q * S) for r, q in ((0.0, 0.0), (1.1, 0.0), (1.5, 0.3), (1.6, 0.75), (1.45, 0.75), (1.35, 0.35), (0.0, 0.2))], cc, segs=32, smooth=True)
person('boatman', cc.x, cc.y, 0.8, 'white', scale=1.75 * S / 0.075, z=cc.z + 0.2 * S)
tube('paddle', M['wood'], [tuple(P(8.5, 31.3, 0.2)), tuple(P(9.6, 31.8, 2.0))], 0.06 * S)
boulders = []
for hx, hy, n in ((-29.0, -8.0, 7), (29.0, -10.0, 7), (-28.0, 12.0, 6), (28.0, 11.0, 6), (-23.0, 24.0, 3), (22.0, 23.0, 3)):
    for k in range(n):
        r = rng.uniform(2.2, 4.2)
        x, y = hx + rng.uniform(-3.8, 3.8), hy + rng.uniform(-3.8, 3.8)
        if math.hypot(x + XO, y + YO) + r > RC - 1.0:
            continue
        z = r * 0.75 if k < n - 2 else r * 0.75 + rng.uniform(3.0, 4.6)
        boulders.append((P(x, y, z - r * 0.35), r * S, rng.uniform(0.78, 0.92)))
for k in range(16):                                                   # lone boulders
    a = rng.uniform(0, 2 * math.pi)
    rr = rng.uniform(24.0, RC - 3.0)
    x, y = rr * math.cos(a) - XO, rr * math.sin(a) - YO
    if abs(x) < 23 and y < 23 or y > BY - 2:
        continue
    r = rng.uniform(1.0, 2.2)
    boulders.append((P(x, y, r * 0.5), r * S, 0.85))
blob_cloud('boulders', M['boulder'], boulders)


def palm(name, x, y, h):
    lathe(name, M['palmTrunk'], [(0.42 * S, 0.0), (0.32 * S, h * 0.5 * S), (0.28 * S, h * S), (0.0, h * S)], P(x, y, 0.0), segs=10, smooth=True)
    bm = bmesh.new()
    for f in range(11):
        b = 2 * math.pi * f / 11 + x
        m = Matrix.Translation(P(x + 1.9 * math.cos(b), y + 1.9 * math.sin(b), h - 0.5)) @ Matrix.Rotation(b, 4, 'Z') @ Matrix.Rotation(0.42, 4, 'Y') @ Matrix.Diagonal((2.3 * S, 0.5 * S, 0.12 * S, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=m)
    finish(name + 'Fronds', bm, M['frond'], smooth_all=True)


def banana(name, x, y):
    cylinder(name + 'Stem', M['scrub'], 0.25 * S, 1.6 * S, P(x, y, 0.0), segs=8)
    bm = bmesh.new()
    for f in range(6):
        b = 2 * math.pi * f / 6 + y
        m = Matrix.Translation(P(x + 0.9 * math.cos(b), y + 0.9 * math.sin(b), 2.4)) @ Matrix.Rotation(b, 4, 'Z') @ Matrix.Rotation(-0.75, 4, 'Y') @ Matrix.Diagonal((1.5 * S, 0.45 * S, 0.06 * S, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=m)
    finish(name + 'Leaves', bm, M['banana'], smooth_all=True)


for k, (x, y) in enumerate(((-24.0, -22.0), (24.0, -24.0), (-34.0, 2.0), (34.0, 0.0), (-16.0, 24.0), (-8.0, 23.5), (13.0, 23.5), (-29.0, -17.0), (29.0, -18.0), (31.0, 19.0))):
    if math.hypot(x + XO, y + YO) < RC - 4.0:
        palm(f'palm{k}', x, y, rng.uniform(9.0, 12.0))
for k, (x, y) in enumerate(((-21.0, -15.0), (21.0, -16.0), (-3.0, 23.0), (4.5, 23.5), (-23.0, 17.0), (23.5, 17.0))):
    banana(f'banana{k}', x, y)
scrub = []
for k in range(160):
    a = rng.uniform(0, 2 * math.pi)
    rr = rng.uniform(20.0, RC - 2.0)
    x, y = rr * math.cos(a) - XO, rr * math.sin(a) - YO
    if abs(x) < 22.5 and y < 22.5 or y > BY - 1:
        continue
    s_ = rng.uniform(0.5, 1.1)
    scrub.append((P(x, y, s_ * 0.3), s_ * S, 0.6))
blob_cloud('scrub', M['scrub'], scrub)
for k, (x, y, rot, shirt) in enumerate(((-3.5, -20.5, 0.3, 'red'), (-2.0, -21.5, 2.6, 'yellow'), (5.0, -11.0, 1.4, 'white'), (6.5, -10.0, 2.0, 'blue'),
                                        (-7.0, -7.0, 0.5, 'green'), (-0.5, -5.8, 3.1, 'red'), (13.0, 2.0, 1.6, 'yellow'), (-13.5, 5.0, 0.1, 'white'),
                                        (2.0, -27.0, 0.0, 'denim'))):
    q = P(x, y, 0.2)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(5.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('hampi')

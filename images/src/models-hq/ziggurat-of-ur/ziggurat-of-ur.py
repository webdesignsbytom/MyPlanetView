# The Ziggurat of Ur in the high-quality look (hq.py), laid out in metres: the great stepped temple
# mound of baked brick over a mud-brick core in the desert of southern Iraq; its first stage restored,
# the walls leaning inwards and ribbed with buttresses; the three stairways of a hundred steps on the
# front, the middle one straight up and the two side ones climbing along the wall, meeting on the
# landing at the top of the first stage; the short flight on to the eroded second stage and the stump
# of the third; the low brick walls of the excavated temple courts round it, and visitors climbing.
# Run: blender -b --factory-startup -P ziggurat-of-ur.py -- ziggurat-of-ur-1024.png 1024 ziggurat-of-ur.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2100)
S = 0.031                       # scene units per metre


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


M['brick'] = ashlar('urBrick', '#b48d64', '#a5805a', '#c09a70', 0.9, 0.36)
M['core'] = material('urCore', '#a8865f', 0.95, vary='#987654', vary_scale=14, bump=0.8, bump_scale=160)
M['steps'] = material('urSteps', '#c29767', 0.85, vary='#b08659', vary_scale=30, bump=0.3, bump_scale=400)
M['desert'] = material('urDesert', '#d2b88c', 0.95, vary='#c4a97d', vary_scale=18, bump=0.35, bump_scale=700)
M['rubble'] = material('urRubble', '#ad8d66', 0.95, vary='#9a7c58', vary_scale=40, bump=0.6, bump_scale=300)
M['shrub'] = material('camelthorn', '#8d9156', 0.9, vary='#7c8049', vary_scale=40)
bpy.data.objects['turf'].data.materials[0] = M['desert']
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, 7.0               # the plan's middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def hexa(bm, lo, hi, z0, z1):
    """A solid between a footprint lo at z0 and a top hi at z1 (each four (x, y), in the same order)."""
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in lo], [bm.verts.new(P(x, y, z1)) for x, y in hi])


def stage(bm, x0, x1, y0, y1, z0, z1, lean, buttress=4.2, bz=None):
    """A stage of the ziggurat, its four walls leaning in by `lean` over its height, with buttresses."""
    hexa(bm, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x0 + lean, y0 + lean), (x1 - lean, y0 + lean), (x1 - lean, y1 - lean), (x0 + lean, y1 - lean)], z0, z1)
    bt = z1 - 0.15 if bz is None else bz
    h = z1 - z0
    for side in range(4):
        if side in (0, 2):
            L, a0, a1 = x1 - x0, x0, x1
        else:
            L, a0, a1 = y1 - y0, y0, y1
        n = max(1, int(L / buttress))
        for i in range(n + 1):
            edge = 1.2 if side in (0, 2) else 2.8
            c = a0 + edge + (a1 - a0 - 2 * edge) * i / n
            w = 0.9
            f = (bt - z0) / h
            if side == 0:       # the front, y0
                lo = [(c - w, y0 - 0.7), (c + w, y0 - 0.7), (c + w, y0 + 0.3), (c - w, y0 + 0.3)]
                hi = [(c - w, y0 + lean * f - 0.7), (c + w, y0 + lean * f - 0.7), (c + w, y0 + lean * f + 0.3), (c - w, y0 + lean * f + 0.3)]
            elif side == 2:     # the back, y1
                lo = [(c - w, y1 - 0.3), (c + w, y1 - 0.3), (c + w, y1 + 0.7), (c - w, y1 + 0.7)]
                hi = [(c - w, y1 - lean * f - 0.3), (c + w, y1 - lean * f - 0.3), (c + w, y1 - lean * f + 0.7), (c - w, y1 - lean * f + 0.7)]
            elif side == 1:     # x1
                lo = [(x1 - 0.3, c - w), (x1 + 0.7, c - w), (x1 + 0.7, c + w), (x1 - 0.3, c + w)]
                hi = [(x1 - lean * f - 0.3, c - w), (x1 - lean * f + 0.7, c - w), (x1 - lean * f + 0.7, c + w), (x1 - lean * f - 0.3, c + w)]
            else:               # x0
                lo = [(x0 - 0.7, c - w), (x0 + 0.3, c - w), (x0 + 0.3, c + w), (x0 - 0.7, c + w)]
                hi = [(x0 + lean * f - 0.7, c - w), (x0 + lean * f + 0.3, c - w), (x0 + lean * f + 0.3, c + w), (x0 + lean * f - 0.7, c + w)]
            hexa(bm, lo, hi, z0, bt if side in (0, 2) else bt - 0.06)


# ------------------------------------------------------------------ the stages
X0, X1, Y0, Y1, H1, LEAN = -31.25, 31.25, -21.5, 21.5, 11.0, 1.6
walls = bmesh.new()
stage(walls, X0, X1, Y0, Y1, -0.3, H1, LEAN)
stage(walls, -18.5, 18.5, -10.0, 13.0, H1 - 0.2, H1 + 5.3, 1.0, buttress=3.6)
finish('stages', walls, M['brick'], smooth_sides=False)
# the third stage, worn to a stump of mud brick
mound = []
for k in range(34):
    a = rng.uniform(0, 2 * math.pi)
    d = math.sqrt(rng.uniform(0.0, 1.0))
    x, y = 11.0 * d * math.cos(a), 3.5 + 6.5 * d * math.sin(a)
    r = rng.uniform(2.6, 4.6) * (1.25 - 0.6 * d)
    q = P(x, y, H1 + 5.3 + (1.0 - d) * 1.8 - r * 0.25)
    mound.append(((q.x, q.y, q.z), r * S, rng.uniform(0.32, 0.45)))
blob_cloud('thirdStage', M['core'], mound, subdivisions=2)

# ------------------------------------------------------------------ the three stairways and the landing
st = bmesh.new()
par = bmesh.new()
LZ = H1 + 0.25                                   # the landing
hexa(par, [(-5.5, -28.0), (5.5, -28.0), (5.5, -19.0), (-5.5, -19.0)], [(-5.2, -27.7), (5.2, -27.7), (5.2, -19.0), (-5.2, -19.0)], -0.3, LZ)
YS = -41.0
N = 44
for k in range(N):                                # the middle stair
    y0_, y1_ = YS + (-28.0 - YS) * k / N, YS + (-28.0 - YS) * (k + 1) / N
    mbox(st, -3.0, 3.0, y0_, y1_, -0.3, LZ * (k + 1) / N)
for s_ in (1, -1):
    lo = [(s_ * 3.0, YS - 0.4), (s_ * 3.85, YS - 0.4), (s_ * 3.85, -28.0), (s_ * 3.0, -28.0)]
    top = [par.verts.new(P(x, y, 0.9 + LZ * (y - YS + 0.4) / (-28.0 - YS + 0.4))) for x, y in lo]
    add_prism(par, [par.verts.new(P(x, y, -0.3)) for x, y in lo], top)
    # the side stair along the wall, climbing towards the middle
    XA, XB = s_ * 27.0, s_ * 5.5
    for k in range(N):
        xa, xb = XA + (XB - XA) * k / N, XA + (XB - XA) * (k + 1) / N
        z = H1 * (k + 1) / N
        back = Y0 + LEAN * z / H1 + 0.3
        mbox(st, min(xa, xb), max(xa, xb), Y0 - 4.6, back, -0.3, z)
    XE = XA + s_ * 0.4
    lo = [(XE, Y0 - 4.6), (XB, Y0 - 4.6), (XB, Y0 - 5.45), (XE, Y0 - 5.45)]
    top = [par.verts.new(P(x, y, 0.9 + H1 * abs(x - XE) / abs(XB - XE))) for x, y in lo]
    add_prism(par, [par.verts.new(P(x, y, -0.3)) for x, y in lo], top)
N2 = 20                                           # the flight on to the second stage
for k in range(N2):
    y0_, y1_ = -19.0 + (-9.9 + 19.0) * k / N2, -19.0 + (-9.9 + 19.0) * (k + 1) / N2
    mbox(st, -2.2, 2.2, y0_, y1_, H1 - 0.2, LZ + (H1 + 5.3 - LZ) * (k + 1) / N2)
finish('stairs', st, M['steps'], smooth_sides=False)
finish('parapets', par, M['brick'], smooth_sides=False)

# ------------------------------------------------------------------ the excavated courts, rubble, scrub
low = bmesh.new()
for x0, x1, y0, y1 in ((-41.0, -35.0, -32.0, -31.0), (-41.0, -40.0, -32.0, -6.0), (-41.0, -36.0, -7.0, -6.0), (-37.0, -36.0, -26.0, -14.0),
                       (-40.0, -37.0, -19.0, -18.0), (35.0, 41.0, -32.0, -31.0), (40.0, 41.0, -32.0, -6.0), (35.0, 36.0, -32.0, -22.0),
                       (36.0, 40.0, -22.5, -21.5), (37.5, 38.5, -16.0, -6.0), (-24.0, -14.0, -46.0, -45.0), (14.0, 24.0, -46.0, -45.0),
                       (23.0, 24.0, -46.0, -38.0), (-24.0, -23.0, -46.0, -38.0)):
    if max(math.hypot(x + XO, y + YO) for x in (x0, x1) for y in (y0, y1)) > RC - 1.5:
        continue
    L = max(x1 - x0, y1 - y0)
    n = max(1, int(L / 3.0))
    for i in range(n):
        h = rng.uniform(0.5, 1.3)
        if x1 - x0 > y1 - y0:
            mbox(low, x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, y0, y1, -0.3, h)
        else:
            mbox(low, x0, x1, y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n, -0.3, h)
finish('courtWalls', low, M['brick'], smooth_sides=False)
lumps, scrub = [], []
for n in range(1500):
    x, y = rng.uniform(-60.0, 60.0), rng.uniform(-60.0, 60.0)
    if math.hypot(x + XO, y + YO) > RC - 2.0:
        continue
    if X0 - 3.0 < x < X1 + 3.0 and Y0 - 22.0 < y < Y1 + 3.0:
        continue
    if rng.random() < 0.35:
        r = rng.uniform(0.6, 2.0)
        q = P(x, y, r * 0.1)
        lumps.append(((q.x, q.y, q.z), r * S, 0.4))
    elif rng.random() < 0.25:
        r = rng.uniform(0.4, 0.8)
        q = P(x, y, r * 0.3)
        scrub.append(((q.x, q.y, q.z), r * S, 0.7))
blob_cloud('rubble', M['rubble'], lumps, subdivisions=2)
blob_cloud('camelthorn', M['shrub'], scrub, subdivisions=1)

for i, (x, y, z, rot, shirt) in enumerate(((0.8, -36.0, LZ * 5.0 / 13.0, 1.6, 'red'), (-1.2, -32.0, LZ * 9.0 / 13.0, 1.5, 'white'), (2.0, -24.0, LZ, 4.4, 'blue'),
                                           (-3.0, -23.0, LZ, 0.6, 'yellow'), (0.0, -14.0, 14.0, 1.6, 'green'), (-16.0, -24.5, 5.75, 0.1, 'denim'),
                                           (-8.0, -16.0, H1, 2.2, 'white'), (12.0, -48.0, 0.0, 1.0, 'red'), (14.5, -49.0, 0.0, 2.3, 'blue'), (-30.0, -36.0, 0.0, 0.8, 'yellow'))):
    q = P(x, y, z)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('ziggurat-of-ur')

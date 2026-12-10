# The Fujian Tulou in the high-quality look (hq.py), laid out in metres (drawn closer together, to fit):
# the Tianluokeng cluster on its terraced hillside, "four dishes and a soup": the square Buyun Lou in
# the middle and the round and oval earth houses round it, each a ring of rooms behind its thick
# rammed-earth wall on a stone footing, small windows high up, its single gateway, wooden galleries
# round the courtyard on every floor, the great ring of dark tiled roof with its wide eaves, the
# ancestral hall in the courtyard; the tea terraces and their stone retaining walls, the stream below,
# the wooded slope above, and visitors.
# Run: blender -b --factory-startup -P fujian-tulou.py -- fujian-tulou-1024.png 1024 fujian-tulou.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1796)
S = 0.021                       # scene units per metre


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


M['earth'] = material('rammedEarth', '#c89d64', 0.95, vary='#b78c55', vary_scale=40, bump=0.5, bump_scale=300)
M['footing'] = ashlar('footingStone', '#8e8a80', '#6d695f', '#a19c90', 1.0, 0.55)
M['plaster'] = material('roomWalls', '#a9845b', 0.85, vary='#9a7650', vary_scale=60)
M['timber'] = material('galleryTimber', '#6e4a2e', 0.7, vary='#5f3f26', vary_scale=80, bump=0.3, bump_scale=900)
M['roofTiles'] = material('greyTiles', '#58585a', 0.7, vary='#4c4c4f', vary_scale=50, bump=0.6, bump_scale=600)
M['cobbles'] = material('courtCobbles', '#a39d90', 0.9, vary='#8f8a7e', vary_scale=200, bump=0.6, bump_scale=900)
M['terrace'] = material('terraceGrass', '#7c9c4b', 0.9, vary='#8aa857', vary_scale=30, bump=0.3, bump_scale=600)
M['wallStone'] = ashlar('retainingStone', '#8b867b', '#69655b', '#9c978b', 0.9, 0.5)
M['tea'] = material('teaBushes', '#47752f', 0.8, vary='#55853a', vary_scale=80, bump=0.4, bump_scale=900)
M['stream'] = material('stream', '#5b8c8e', 0.08, vary='#679a9b', vary_scale=6, coat=0.6)
M['dark'] = material('windowDark', '#2a2622', 0.8)
M['canopy'] = material('hillCanopy', '#3f6b2e', 0.85, vary='#4d7a36', vary_scale=60, bump=0.5, bump_scale=900)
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


def revolve(bm, cx, cy, prof, segs, phase=0.0, k=1.0, sx=1.0, sy=1.0):
    """A closed (radius, height) section turned all the way round: a ring, round, oval, or square
    (segs 4, phase pi/4, k root 2: the radii then measured to the sides)."""
    rings = [[bm.verts.new(P(cx + sx * k * r * math.cos(phase + 2 * math.pi * i / segs), cy + sy * k * r * math.sin(phase + 2 * math.pi * i / segs), z))
              for i in range(segs)] for r, z in prof]
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))


def hip(bm, x0, x1, y0, y1, z, rise):
    b = [bm.verts.new(P(x, y, z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    h = (y1 - y0) / 2
    a, c = bm.verts.new(P(x0 + h, (y0 + y1) / 2, z + rise)), bm.verts.new(P(x1 - h, (y0 + y1) / 2, z + rise))
    for f in ((b[0], b[1], c, a), (b[2], b[3], a, c), (b[3], b[0], a), (b[1], b[2], c), tuple(reversed(b))):
        bm.faces.new(f)


earth, foot, rooms, timber, roof, cob = (bmesh.new() for _ in range(6))
WINS = []


def tulou(cx, cy, z0, R, D, h, floors, square=False, sx=1.0, sy=1.0, gate=-110.0):
    segs, phase, k = (4, math.pi / 4, math.sqrt(2.0)) if square else (64, 0.0, 1.0)
    Ri = R - D
    kw = dict(segs=segs, phase=phase, k=k, sx=sx, sy=sy)
    revolve(foot, cx, cy, [(R + 0.2, z0), (R + 0.2, z0 + 1.5), (R - 1.8, z0 + 1.5), (R - 1.8, z0)], **kw)
    revolve(earth, cx, cy, [(R, z0 + 1.5), (R - 0.15, z0 + h), (R - 1.7, z0 + h), (R - 1.7, z0 + 1.5)], **kw)
    revolve(rooms, cx, cy, [(R - 1.7, z0), (R - 1.7, z0 + h), (Ri + 1.3, z0 + h), (Ri + 1.3, z0)], **kw)
    for f in range(1, floors):
        zf = z0 + h * f / floors
        revolve(timber, cx, cy, [(Ri + 1.3, zf - 0.3), (Ri + 1.3, zf), (Ri, zf), (Ri, zf - 0.3)], **kw)
        revolve(timber, cx, cy, [(Ri + 0.15, zf), (Ri + 0.15, zf + 1.0), (Ri, zf + 1.0), (Ri, zf)], **kw)
    rm, rise = (R + Ri) / 2, D * 0.4
    revolve(roof, cx, cy, [(R + 2.0, z0 + h - 0.6), (rm, z0 + h + rise), (Ri - 1.1, z0 + h - 0.5), (Ri - 1.1, z0 + h - 0.8), (rm, z0 + h + rise - 0.4), (R + 2.0, z0 + h - 0.9)], **kw)
    n = 4 if square else 36
    for i in range(n * (4 if square else 1)):
        if square:
            side, t = divmod(i, 4)
            ang = [-math.pi / 2, 0.0, math.pi / 2, math.pi][side]
            u = (t + 0.5) / 4 * 2 - 1
            px = cx + math.cos(ang) * R + -math.sin(ang) * u * (R - 3.0)
            py = cy + math.sin(ang) * R + math.cos(ang) * u * (R - 3.0)
            nrm = (math.cos(ang), math.sin(ang))
        else:
            ang = 2 * math.pi * (i + 0.5) / n
            px, py = cx + sx * R * math.cos(ang), cy + sy * R * math.sin(ang)
            nrm = (math.cos(ang) / sx, math.sin(ang) / sy)
        if nrm[0] * 0.53 + nrm[1] * 0.85 > 0.25:
            continue
        for zz in (0.58, 0.8):
            WINS.append(W(px, py, z0 + h * zz, 0.7, 1.0, nrm, 'rect'))
    ga = math.radians(gate)
    gx, gy = cx + sx * R * math.cos(ga), cy + sy * R * math.sin(ga)
    if square:
        gx, gy = cx + R * math.cos(ga) / max(abs(math.cos(ga)), abs(math.sin(ga))), cy + R * math.sin(ga) / max(abs(math.cos(ga)), abs(math.sin(ga)))
    gn = (math.cos(ga), math.sin(ga))
    WINS.append(W(gx, gy, z0, 2.4, 3.4, gn, 'rect'))
    FRAMES.append(W(gx + gn[0] * 0.08, gy + gn[1] * 0.08, z0 - 0.2, 3.4, 4.1, gn, 'rect'))
    if square:
        a = Ri - 0.2
        court = [Q(cx - a, cy - a), Q(cx + a, cy - a), Q(cx + a, cy + a), Q(cx - a, cy + a)]
    else:
        court = [Q(cx + sx * (Ri - 0.2) * math.cos(2 * math.pi * i / 48), cy + sy * (Ri - 0.2) * math.sin(2 * math.pi * i / 48)) for i in range(48)]
    slab(f'court{len(FRAMES)}', M['cobbles'], court, Z0 + z0 * S, Z0 + (z0 + 0.12) * S, margin=0.01)
    hw, hd = min(Ri * 0.42, 6.0), min(Ri * 0.3, 4.2)                   # the ancestral hall
    mbox(foot, cx - hw - 0.5, cx + hw + 0.5, cy - hd - 0.5, cy + hd + 0.5, z0, z0 + 0.6)
    mbox(rooms, cx - hw, cx + hw, cy - hd, cy + hd, z0 + 0.6, z0 + 4.6)
    hip(roof, cx - hw - 1.2, cx + hw + 1.2, cy - hd - 1.2, cy + hd + 1.2, z0 + 4.6, hd * 0.75)
    WINS.append(W(cx, cy - hd, z0 + 0.6, 2.0, 2.8, (0, -1), 'rect'))


FRAMES = []
# ------------------------------------------------------------------ the terraced hillside, the stream
LEVELS = [(-300.0, 0.0), (-40.0, 2.4), (-14.0, 4.8), (16.0, 7.2), (46.0, 9.6)]
bpy.data.objects['turf'].data.materials[0] = M['terrace']
for k, (y0, z) in enumerate(LEVELS[1:]):
    slab(f'terraceWall{k}', M['wallStone'], [Q(-300.0, y0), Q(300.0, y0), Q(300.0, 300.0), Q(-300.0, 300.0)], Z0, Z0 + (z - 0.35) * S, margin=0.01)
    slab(f'terrace{k}', M['terrace'], [Q(-300.0, y0 + 0.3), Q(300.0, y0 + 0.3), Q(300.0, 300.0), Q(-300.0, 300.0)], Z0 + (z - 0.35) * S, Z0 + z * S, margin=0.01)
slab('stream', M['stream'], [Q(-300.0, -64.0), Q(300.0, -54.0), Q(300.0, -45.0), Q(-300.0, -55.0)], Z0, Z0 + 0.12 * S, margin=0.01)


def level(y):
    z = 0.0
    for y0, zz in LEVELS:
        if y >= y0:
            z = zz
    return z


# ------------------------------------------------------------------ the five earth houses
SITES = [(0.0, 4.0, 17.0, 7.5, 11.5, 3, dict(square=True, gate=-90.0)),                 # Buyun Lou, square
         (-38.0, 30.0, 17.5, 7.5, 12.8, 4, dict(gate=-115.0)),                            # Hechang Lou
         (-31.0, -29.0, 16.5, 7.0, 12.4, 4, dict(gate=-120.0)),                           # Zhenchang Lou
         (30.0, -29.0, 15.5, 6.8, 12.0, 4, dict(gate=-100.0)),                            # Ruiyun Lou
         (36.0, 32.0, 17.0, 7.5, 12.4, 4, dict(sx=1.18, sy=0.88, gate=-100.0))]           # Wenchang Lou, oval
for cx, cy, R, D, h, fl, kw in SITES:
    z0 = level(cy) + 0.6
    pr = R + 2.2
    sx, sy = kw.get('sx', 1.0), kw.get('sy', 1.0)
    if kw.get('square'):
        mbox(foot, cx - pr, cx + pr, cy - pr, cy + pr, 0.0, z0)
    else:
        revolve(foot, cx, cy, [(pr, 0.0), (pr, z0), (0.01, z0), (0.01, 0.0)], segs=64, sx=sx, sy=sy)
    tulou(cx, cy, z0, R, D, h, fl, **kw)
finish('earthWalls', earth, M['earth'], smooth_sides=True)
finish('footings', foot, M['footing'], smooth_sides=True)
finish('rooms', rooms, M['plaster'], smooth_sides=True)
finish('galleries', timber, M['timber'], smooth_sides=True)
finish('roofs', roof, M['roofTiles'], smooth_sides=True)
windows('gateFrames', M['footing'], FRAMES, depth=0.008)
windows('windows', M['dark'], WINS, depth=0.006)

# ------------------------------------------------------------------ tea rows, trees, the wooded slope, visitors


def free(x, y, m=4.0):
    for cx, cy, R, D, h, fl, kw in SITES:
        if math.hypot((x - cx) / kw.get('sx', 1.0), (y - cy) / kw.get('sy', 1.0)) < R + 2.2 + m:
            return False
    return math.hypot(x + XO, y + YO) < RC - 3.0


tea, crowns = [], []
for y0, z in LEVELS[:-1]:
    for row in range(5):
        y = max(y0, -44.0) + 3.0 + row * 2.6
        for k in range(60):
            x = -80.0 + k * 2.7 + rng.uniform(-0.3, 0.3)
            if free(x, y, 2.0) and y < 44.0 and not (-56.0 < y < -44.0):
                q = P(x, y, level(y) + 0.6)
                tea.append(((q.x, q.y, q.z), 1.1 * S, 0.7))
blob_cloud('teaRows', M['tea'], tea)
for k in range(2600):
    x, y = rng.uniform(-90.0, 90.0), rng.uniform(46.0, 90.0)
    r = rng.uniform(2.4, 3.8)
    if math.hypot(x + XO, y + YO) < RC - r - 1.2 and free(x, y, 3.0):
        q = P(x, y, 9.6 + rng.uniform(4.5, 8.0) + (y - 46.0) * 0.12)
        crowns.append(((q.x, q.y, q.z), r * S, 0.75))
blob_cloud('wood', M['canopy'], crowns)
for k, (x, y) in enumerate(((-6.0, -36.0), (8.0, -38.0), (-60.0, -6.0), (60.0, 0.0), (-2.0, 34.0), (-56.0, 54.0))):
    if free(x, y, 2.0):
        q = P(x, y, level(y))
        tree(f'camphor{k}', q.x, q.y, 11.0 * S, 4.6 * S, 'leaf' if k % 2 else 'leafDark', z=q.z)
for k, (x, y, rot, shirt) in enumerate(((0.0, -12.0, 1.6, 'red'), (3.0, -13.5, 4.4, 'white'), (-34.0, -48.0, 0.6, 'blue'), (-28.0, -47.0, 3.2, 'yellow'),
                                        (24.0, -48.0, 1.2, 'green'), (0.0, 4.0, 2.0, 'denim'), (-36.0, 28.0, 0.4, 'white'), (12.0, -40.0, 5.0, 'red'))):
    zz = level(y) + (0.72 if not free(x, y, -3.0) else 0.0)
    q = P(x, y, zz)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('fujian-tulou')

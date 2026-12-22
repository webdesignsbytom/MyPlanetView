# The Imperial City of Huế in the high-quality look (hq.py), laid out in metres (drawn closer together,
# to fit): the Meridian Gate, its massive U-shaped base of weathered stone and brick with its three
# gateways in front and one in each wing, the Five Phoenix Pavilion along its top, red lacquered columns
# under two tiers of upturned roofs, the middle one in the emperor's yellow tiles and the rest in green;
# the moat before it full of lotus, the bridge over it; the Imperial City's walls running off both
# ways; the Flag Tower's three stepped terraces with its flag; inside, the lotus lakes either side of the
# way in, and the Hall of Supreme Harmony on its terrace under its double yellow roof; and visitors.
# Run: blender -b --factory-startup -P hue.py -- hue-1024.png 1024 hue.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1833)
S = 0.0185                      # scene units per metre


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


M['gateStone'] = ashlar('gateStone', '#8f897d', '#6c675d', '#a09888', 1.0, 0.5)
M['wallBrick'] = ashlar('citadelBrick', '#857c6d', '#655e52', '#958b7b', 0.9, 0.4)
M['flags'] = ashlar('courtFlags', '#cfc6b4', '#aca391', '#c4bba9', 1.3, 1.3)
M['carved'] = material('stoneMoulding', '#a29b8e', 0.85, vary='#948d80', vary_scale=40, bump=0.5, bump_scale=600)
M['lacquer'] = material('redLacquer', '#a3291f', 0.35, vary='#8f2219', vary_scale=40)
M['panels'] = material('woodPanels', '#6a2a1d', 0.6, vary='#5a2318', vary_scale=60, bump=0.3, bump_scale=800)
M['yellowTiles'] = material('yellowTiles', '#dda22e', 0.4, vary='#c88d20', vary_scale=60, bump=0.5, bump_scale=500)
M['greenTiles'] = material('greenTiles', '#3e7a5b', 0.4, vary='#356c50', vary_scale=60, bump=0.5, bump_scale=500)
M['ridge'] = material('ridgeTiles', '#b98322', 0.4)
M['moat'] = material('lotusMoat', '#5e8c72', 0.08, vary='#6a9a7e', vary_scale=6, coat=0.6)
M['lotusLeaf'] = material('lotusLeaf', '#4f8a3c', 0.6, vary='#5c9946', vary_scale=200)
M['lotusFlower'] = material('lotusFlower', '#e88cab', 0.5)
M['dark'] = material('gatewayDark', '#2b2420', 0.8)
M['flagRed'] = material('flagRed', '#d42a20', 0.6)
M['flagStar'] = material('flagStar', '#ffd42a', 0.5)
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, 4.0                 # the plan's middle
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


def merlons(bm, x0, y0, x1, y1, z, h=0.9, t=0.6, step=2.0, w=1.0):
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) // step))
    for i in range(n):
        f = (i + 0.5) / n
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        if y0 == y1:
            mbox(bm, x - w / 2, x + w / 2, y - t / 2, y + t / 2, z, z + h)
        else:
            mbox(bm, x - t / 2, x + t / 2, y - w / 2, y + w / 2, z, z + h)


def parapet(bm, x0, x1, y0, y1, z, sides='nsew'):
    i = 0.3
    if 's' in sides:
        mbox(bm, x0, x1, y0, y0 + 0.6, z, z + 0.5)
        merlons(bm, x0 + 0.5, y0 + i, x1 - 0.5, y0 + i, z + 0.5)
    if 'n' in sides:
        mbox(bm, x0, x1, y1 - 0.6, y1, z, z + 0.5)
        merlons(bm, x0 + 0.5, y1 - i, x1 - 0.5, y1 - i, z + 0.5)
    if 'w' in sides:
        mbox(bm, x0, x0 + 0.6, y0, y1, z, z + 0.5)
        merlons(bm, x0 + i, y0 + 0.5, x0 + i, y1 - 0.5, z + 0.5)
    if 'e' in sides:
        mbox(bm, x1 - 0.6, x1, y0, y1, z, z + 0.5)
        merlons(bm, x1 - i, y0 + 0.5, x1 - i, y1 - 0.5, z + 0.5)


def hip(bm, x0, x1, y0, y1, z, rise, lift=0.7):
    """A hipped roof with upturned corners, its eaves on the rectangle given."""
    b = [bm.verts.new(P(x, y, z + lift)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    mids = [bm.verts.new(P(x, y, z)) for x, y in (((x0 + x1) / 2, y0), (x1, (y0 + y1) / 2), ((x0 + x1) / 2, y1), (x0, (y0 + y1) / 2))]
    if x1 - x0 >= y1 - y0:
        h = (y1 - y0) / 2 * 0.8
        a, c = bm.verts.new(P(x0 + h, (y0 + y1) / 2, z + rise)), bm.verts.new(P(x1 - h, (y0 + y1) / 2, z + rise))
        faces = [(b[0], mids[0], c, a), (mids[0], b[1], c), (b[1], mids[1], c), (mids[1], b[2], c), (b[2], mids[2], a, c), (mids[2], b[3], a), (b[3], mids[3], a), (mids[3], b[0], a)]
    else:
        h = (x1 - x0) / 2 * 0.8
        a, c = bm.verts.new(P((x0 + x1) / 2, y0 + h, z + rise)), bm.verts.new(P((x0 + x1) / 2, y1 - h, z + rise))
        faces = [(b[0], mids[0], a), (mids[0], b[1], a), (b[1], mids[1], c, a), (mids[1], b[2], c), (b[2], mids[2], c), (mids[2], b[3], c), (b[3], mids[3], a, c), (mids[3], b[0], a)]
    for f in faces:
        bm.faces.new(f)
    bm.faces.new(list(reversed(b[:1] + [mids[0]] + b[1:2] + [mids[1]] + b[2:3] + [mids[2]] + b[3:4] + [mids[3]])))
    return a, c


def skirt(bm, x0, x1, y0, y1, zi, ze, over, lift=0.6):
    """The lower tier of a double roof: a sloping ring from the wall at zi out to the eaves at ze."""
    inner = [bm.verts.new(P(x, y, zi)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    outer = [bm.verts.new(P(x, y, ze + lift)) for x, y in ((x0 - over, y0 - over), (x1 + over, y0 - over), (x1 + over, y1 + over), (x0 - over, y1 + over))]
    mids = [bm.verts.new(P(x, y, ze)) for x, y in (((x0 + x1) / 2, y0 - over), (x1 + over, (y0 + y1) / 2), ((x0 + x1) / 2, y1 + over), (x0 - over, (y0 + y1) / 2))]
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((outer[k], mids[k], inner[k]))
        bm.faces.new((mids[k], outer[j], inner[j], inner[k]))


def pavilion(x0, x1, y0, y1, z, h, tiles, double=True, step=3.0):
    """Red lacquered columns round wooden walls, under one tier of upturned roof or two."""
    nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step))
    for i in range(nx + 1):
        for y in (y0, y1):
            COLS.append((x0 + (x1 - x0) * i / nx, y, z, h))
    for j in range(1, ny):
        for x in (x0, x1):
            COLS.append((x, y0 + (y1 - y0) * j / ny, z, h))
    mbox(panel, x0 + 1.2, x1 - 1.2, y0 + 1.2, y1 - 1.2, z, z + h + (2.4 if double else 0.4))
    mbox(stone, x0 - 0.6, x1 + 0.6, y0 - 0.6, y1 + 0.6, z, z + 0.4)
    if double:
        skirt(tiles, x0 + 1.2, x1 - 1.2, y0 + 1.2, y1 - 1.2, z + h + 1.0, z + h - 0.1, 2.6)
        a, c = hip(tiles, x0 + 0.4, x1 - 0.4, y0 + 0.4, y1 - 0.4, z + h + 2.4, min(x1 - x0, y1 - y0) * 0.36, lift=0.6)
    else:
        a, c = hip(tiles, x0 - 1.6, x1 + 1.6, y0 - 1.6, y1 + 1.6, z + h - 0.1, min(x1 - x0, y1 - y0) * 0.4, lift=0.7)
    RIDGES.append((a.co.copy(), c.co.copy()))


stone, panel, wall = bmesh.new(), bmesh.new(), bmesh.new()
ytiles, gtiles = bmesh.new(), bmesh.new()
COLS, RIDGES, DARK = [], [], []

# ------------------------------------------------------------------ the ground: the esplanade, the moat and its lotus, the lawns
M['grass'] = material('citadelGrass', '#6f9a48', 0.9, vary='#7ea655', vary_scale=30, bump=0.3, bump_scale=600)


def hue_ground(x, y):
    """What lies at the tile's (x, y): 1 the esplanade's flags, 2 the moat, 0 the lawns; and its height above the turf."""
    py = y / S - YO
    if py < -36.0:
        return 1, Z0 - G + 0.12 * S
    if -34.0 < py < -21.0:
        return 2, Z0 - G + 0.1 * S
    return 0, 0.0


# the esplanade, the moat and the lawns out to the rim, one piece with the base
ground_tile(lambda x, y: hue_ground(x, y)[1], [M['grass'], M['flags'], M['moat']], lambda z, nz, x, y: hue_ground(x, y)[0], rings=360, segs=1000)
slab('approach', M['flags'], [Q(-7.0, -21.0), Q(7.0, -21.0), Q(7.0, -3.0), Q(-7.0, -3.0)], Z0, Z0 + 0.12 * S, margin=0.01)
slab('wayIn', M['flags'], [Q(-5.0, 13.0), Q(5.0, 13.0), Q(5.0, 40.0), Q(-5.0, 40.0)], Z0, Z0 + 0.5 * S, margin=0.01)
slab('greatCourt', M['flags'], [Q(-26.0, 34.0), Q(26.0, 34.0), Q(26.0, 66.0), Q(-26.0, 66.0)], Z0, Z0 + 0.12 * S, margin=0.01)
for s in (-1, 1):
    xa, xb = sorted((s * 8.0, s * 40.0))
    slab(f'lake{s}', M['moat'], [Q(xa, 16.0), Q(xb, 16.0), Q(xb, 31.0), Q(xa, 31.0)], Z0, Z0 + 0.1 * S, margin=0.01)
    mbox(stone, xa - 0.6, xb + 0.6, 15.4, 16.0, 0.0, 0.5)
    mbox(stone, xa - 0.6, xb + 0.6, 31.0, 31.6, 0.0, 0.5)
lotus, flowers = [], bmesh.new()
for k in range(900):
    x = rng.uniform(-120.0, 120.0)
    if rng.random() < 0.55:
        y = rng.uniform(-33.2, -21.8)
        if abs(x) < 5.5:
            continue
    else:
        x = rng.choice((-1, 1)) * rng.uniform(9.0, 39.0)
        y = rng.uniform(16.8, 30.2)
    if math.hypot(x + XO, y + YO) > RC - 3.0:
        continue
    r = rng.uniform(0.45, 0.95)
    q = P(x, y, 0.12 + rng.uniform(0.0, 0.08))
    lotus.append(((q.x, q.y, q.z), r * S, 0.08))
    if rng.random() < 0.18:
        bmesh.ops.create_icosphere(flowers, subdivisions=1, radius=0.32 * S, matrix=Matrix.Translation(q + Vector((0.2 * S, 0.1 * S, 0.45 * S))))
blob_cloud('lotusLeaves', M['lotusLeaf'], lotus, subdivisions=1)
finish('lotusFlowers', flowers, M['lotusFlower'], smooth_all=True)
mbox(stone, -5.0, 5.0, -34.6, -20.4, 0.0, 1.3)                          # the bridge over the moat
for s in (-1, 1):
    mbox(stone, s * 4.6 - 0.3, s * 4.6 + 0.3, -34.6, -20.4, 1.3, 2.1)

# ------------------------------------------------------------------ the Meridian Gate's base and gateways
GZ = 7.5
gate = bmesh.new()
for x0, x1, y0, y1 in ((-16.0, 16.0, -3.0, 13.5), (-29.0, -16.0, -13.5, 13.5), (16.0, 29.0, -13.5, 13.5)):
    mbox(gate, x0, x1, y0, y1, 0.0, GZ)
    mbox(stone, x0 - 0.4 if x0 < -16 else x0, x1 + 0.4 if x1 > 16 else x1, y0 - 0.4, y1 + 0.4, 0.0, 0.9)
    mbox(stone, x0 - 0.3 if x0 < -16 else x0, x1 + 0.3 if x1 > 16 else x1, y0 - 0.3, y1 + 0.3, GZ - 0.5, GZ)
parapet(stone, -16.0, 16.0, -3.0, 13.5, GZ, 'sn')
parapet(stone, -29.0, -16.0, -13.5, 13.5, GZ, 'snwe')
parapet(stone, 16.0, 29.0, -13.5, 13.5, GZ, 'snwe')
for x, w, h in ((0.0, 4.2, 5.8), (-7.0, 3.2, 5.0), (7.0, 3.2, 5.0)):
    DARK.append(W(x, -3.0, 0.0, w, h, (0, -1), 'round'))
DARK.append(W(-16.0, -8.0, 0.0, 3.2, 5.0, (1, 0), 'round'))
DARK.append(W(16.0, -8.0, 0.0, 3.2, 5.0, (-1, 0), 'round'))
for s in (-1, 1):                                                          # the stairs and ramps up the arms' sides
    x0, x1 = sorted((s * 29.0, s * 33.0))
    for i in range(10):
        xa, xb = (x0, x1 - 0.4 * i) if s > 0 else (x0 + 0.4 * i, x1)
        mbox(gate, xa, xb, 2.0, 11.0, GZ * i / 10, GZ * (i + 1) / 10)
finish('gateBase', gate, M['gateStone'], smooth_sides=False)

# ------------------------------------------------------------------ the Five Phoenix Pavilion
pavilion(-10.0, 10.0, -1.0, 11.0, GZ, 4.2, ytiles, double=True)
for s in (-1, 1):
    xa, xb = sorted((s * 10.4, s * 16.8))
    pavilion(xa, xb, 0.5, 9.5, GZ, 3.6, gtiles, double=False)
    xa, xb = sorted((s * 18.2, s * 26.8))
    pavilion(xa, xb, -1.0, 11.5, GZ, 3.6, gtiles, double=False)
    pavilion(xa, xb, -12.0, -3.4, GZ, 3.6, gtiles, double=True)

# ------------------------------------------------------------------ the Imperial City's walls, the Flag Tower
for s in (-1, 1):
    xa, xb = sorted((s * 33.0, s * (math.sqrt((RC - 1.2) ** 2 - (4.0 + YO) ** 2) - s * XO)))
    mbox(wall, xa, xb, -4.0, 4.0, 0.0, 6.0)
    parapet(stone, xa, xb, -4.0, 4.0, 6.0, 'sn')
FX, FY = 40.0, -50.0
for k, (hw, z0, z1) in enumerate(((11.0, 0.0, 6.0), (8.5, 6.0, 10.5), (6.0, 10.5, 15.0))):
    mbox(wall, FX - hw, FX + hw, FY - hw, FY + hw, z0, z1)
    parapet(stone, FX - hw, FX + hw, FY - hw, FY + hw, z1, 'nsew')
cylinder('flagpole', M['white'], 0.35 * S, 27.0 * S, P(FX, FY, 15.0), segs=12, r2=0.22 * S)
fl = bmesh.new()
FL, FH, FT = 10.5, 7.0, 41.5
cols = 12
top = [fl.verts.new(P(FX + 0.3 + FL * i / cols, FY + 0.6 * math.sin(i / cols * 5.5), FT)) for i in range(cols + 1)]
bot = [fl.verts.new(P(FX + 0.3 + FL * i / cols, FY + 0.6 * math.sin(i / cols * 5.5), FT - FH)) for i in range(cols + 1)]
for i in range(cols):
    fl.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
finish('flag', fl, M['flagRed'], smooth_all=True)
st = bmesh.new()
sx, sz = FX + 0.3 + FL * 0.5, FT - FH / 2
pts = [(sx + (2.4 if k % 2 == 0 else 0.95) * math.sin(math.pi * k / 5), sz + (2.4 if k % 2 == 0 else 0.95) * math.cos(math.pi * k / 5)) for k in range(10)]
ys = FY + 0.6 * math.sin(0.5 * 5.5) - 0.12
add_prism(st, [st.verts.new(P(x, ys, z)) for x, z in pts], [st.verts.new(P(x, ys + 0.05, z)) for x, z in pts])
finish('flagStar', st, M['flagStar'], smooth_sides=False)

# ------------------------------------------------------------------ the Hall of Supreme Harmony
mbox(stone, -24.0, 24.0, 40.0, 63.0, 0.0, 1.2)
mbox(stone, -22.5, 22.5, 41.5, 61.5, 1.2, 2.2)
for i in range(9):                                                          # its steps
    mbox(stone, -6.0, 6.0, 40.0 - 0.45 * (i + 1), 40.0 - 0.45 * i, 0.0, 1.2 - 0.12 * i)
pavilion(-19.0, 19.0, 44.0, 59.0, 2.2, 5.6, ytiles, double=True, step=3.2)

# ------------------------------------------------------------------ the columns, the ridges, the doorways
cb = bmesh.new()
for x, y, z, h in COLS:
    bmesh.ops.create_cone(cb, cap_ends=True, segments=10, radius1=0.28 * S, radius2=0.26 * S, depth=h * S, matrix=Matrix.Translation(P(x, y, z + h / 2)))
finish('columns', cb, M['lacquer'], smooth_sides=True)
rb = bmesh.new()
for a, c in RIDGES:
    d = c - a
    L = d.length
    m = Matrix.Translation((a + c) / 2 + Vector((0, 0, 0.25 * S))) @ (d.to_track_quat('X', 'Z').to_matrix().to_4x4() if L > 1e-6 else Matrix()) @ Matrix.Diagonal((max(L, 0.6 * S) + 1.6 * S, 0.5 * S, 0.6 * S, 1))
    bmesh.ops.create_cube(rb, size=1.0, matrix=m)
    for e in (a, c):
        bmesh.ops.create_cube(rb, size=1.0, matrix=Matrix.Translation(e + Vector((0, 0, 0.7 * S))) @ Matrix.Diagonal((0.7 * S, 0.5 * S, 1.2 * S, 1)))
finish('ridges', rb, M['ridge'], smooth_sides=False)
finish('stonework', stone, M['carved'], smooth_sides=False)
finish('panels', panel, M['panels'], smooth_sides=False)
finish('walls', wall, M['wallBrick'], smooth_sides=False)
finish('yellowRoofs', ytiles, M['yellowTiles'], smooth_sides=False)
finish('greenRoofs', gtiles, M['greenTiles'], smooth_sides=False)
windows('gateways', M['dark'], DARK, depth=0.006)

# ------------------------------------------------------------------ trees, visitors
for k, (x, y) in enumerate(((-50.0, 18.0), (-62.0, 30.0), (52.0, 20.0), (64.0, 34.0), (-40.0, 48.0), (40.0, 50.0), (-50.0, -46.0), (-28.0, -54.0), (14.0, -56.0), (-48.0, 62.0), (48.0, 64.0))):
    if math.hypot(x + XO, y + YO) < RC - 6.0:
        q = P(x, y, 0.0)
        tree(f'tree{k}', q.x, q.y, rng.uniform(9.0, 12.0) * S, rng.uniform(4.0, 5.0) * S, 'leaf' if k % 2 else 'leafDark', z=Z0)
for k, (x, y, z, rot, shirt) in enumerate(((0.0, -28.0, 1.3, 1.6, 'red'), (2.0, -24.0, 1.3, 4.6, 'white'), (-3.0, -40.0, 0.12, 0.6, 'blue'), (6.0, -44.0, 0.12, 2.0, 'yellow'),
                                           (-12.0, -8.0, 0.0, 1.2, 'green'), (10.0, -10.0, 0.0, 3.6, 'white'), (0.0, -12.0, 0.12, 1.5, 'denim'), (0.0, 30.0, 0.5, 1.6, 'red'),
                                           (-10.0, 37.0, 0.12, 0.8, 'yellow'), (12.0, 36.0, 0.12, 2.4, 'blue'), (40.0, -44.0, 0.12, 2.2, 'white'), (-20.0, -48.0, 0.12, 0.4, 'red'))):
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('hue')

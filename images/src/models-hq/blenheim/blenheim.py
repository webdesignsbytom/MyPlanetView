# Blenheim Palace in the high-quality look (hq.py): Vanbrugh's English baroque north front in honey
# limestone, seen across the Great Court: the giant Corinthian portico and its pediment, the Great
# Hall's clerestory rising behind, the four corner towers of the main block crowned with open stone
# belvederes, coronets and gilded balls, the arcaded chimney stacks, the curved colonnades and the two
# long ranges of the kitchen and stable courts ending in their gate towers (the east one with its
# clock), the gravel of the Great Court, and the lawns and great trees of Capability Brown's park.
# Run: blender -b --factory-startup -P blenheim.py -- blenheim-1024.png 1024 blenheim.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1705)
S = 0.0112                      # scene units per metre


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


M['stone'] = ashlar('blenStone', '#d6bf8e', '#ad9768', '#c9b07c', 2.0, 0.9)
M['trim'] = material('blenTrim', '#e3d1a2', 0.65, vary='#d6c290', vary_scale=12, bump=0.08, bump_scale=200)
M['shade'] = material('blenOpening', '#3b342b', 0.7)
M['court'] = material('courtGravel', '#cbb894', 0.9, vary='#bba783', vary_scale=60, bump=0.3, bump_scale=600)
M['lead'] = banded(material('blenLead', '#a2a7ab', 0.45, vary='#969b9f', vary_scale=10, metallic=0.25), 'X', 9.0)
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
YO = 18.0                       # the plan's middle is 18 m in front of the main block's north face
R_MAX = PLINTH_R / S - 3.0


def P(x, y, z):
    return Vector((x * S, (y + YO) * S, Z0 + z * S))


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def col_bm(bm, x, y, z0, h, r, segs=12):
    """A column into a bmesh: plinth, tapering shaft, capital block."""
    mbox(bm, x - r * 1.3, x + r * 1.3, y - r * 1.3, y + r * 1.3, z0, z0 + h * 0.05)
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r * S, radius2=r * 0.86 * S, depth=h * 0.86 * S,
                          matrix=Matrix.Translation(P(x, y, z0 + h * 0.05 + h * 0.43)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r * 0.9 * S, radius2=r * 1.25 * S, depth=h * 0.06 * S,
                          matrix=Matrix.Translation(P(x, y, z0 + h * 0.91 + h * 0.03)))
    mbox(bm, x - r * 1.35, x + r * 1.35, y - r * 1.35, y + r * 1.35, z0 + h * 0.94, z0 + h)


def sector(bm, cx, cy, r0, r1, a0, a1, z0, z1, n=16):
    """A curved slab: the ring between radii r0 and r1 from angle a0 to a1 about (cx, cy)."""
    pts = [(cx + r1 * math.cos(a0 + (a1 - a0) * k / n), cy + r1 * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    pts += [(cx + r0 * math.cos(a1 - (a1 - a0) * k / n), cy + r0 * math.sin(a1 - (a1 - a0) * k / n)) for k in range(n + 1)]
    lo = [bm.verts.new(P(x, y, z0)) for x, y in pts]
    hi = [bm.verts.new(P(x, y, z1)) for x, y in pts]
    add_prism(bm, lo, hi)


SPECS = []


def facade(nrm, plane, us, zs, w, h, shape='rect', out=0.08):
    for u in us:
        for z in zs:
            if nrm[1]:
                x, y = u, plane + nrm[1] * out
            else:
                x, y = plane + nrm[0] * out, u
            SPECS.append((x * S, (y + YO) * S, Z0 + z * S, w * S, h * S, nrm, shape))


# ------------------------------------------------------------------ the Great Court, the approach and the lawns
slab('greatCourt', M['court'], rect(0.0, (-48.0 + YO) * S, 140.0 * S, 72.0 * S), G - 0.002, Z0 - 0.0015)
slab('approach', M['court'], rect(0.0, (-124.0 + YO) * S, 16.0 * S, 80.0 * S), G - 0.002, Z0 - 0.0015)
bm = bmesh.new()
for x0, x1 in ((-62.0, -8.0), (8.0, 62.0)):                    # cobbled margins and the stone path across the court
    mbox(bm, x0, x1, -66.0, -64.0, -0.25, 0.06)
mbox(bm, -4.0, 4.0, -84.0, -16.0, -0.25, 0.07)
finish('courtStones', bm, M['paving'], smooth_sides=False)

# ------------------------------------------------------------------ the main block
bm = bmesh.new()
mbox(bm, -48.0, 48.0, 0.0, 52.0, -0.3, 20.0)
finish('mainBlock', bm, M['stone'], bevel=0.0015, smooth_sides=False)
bm = bmesh.new()
mbox(bm, -48.6, 48.6, -0.6, 52.6, 20.0, 21.2)                   # cornice
for x0, x1, y0, y1 in ((-48.4, 48.4, -0.4, 0.4), (-48.4, 48.4, 51.6, 52.4), (-48.4, -47.6, 0.0, 52.0), (47.6, 48.4, 0.0, 52.0)):
    mbox(bm, x0, x1, y0, y1, 21.2, 22.8)                         # the balustrade
for k in range(13):                                             # urns on its piers
    x = -36.0 + k * 6.0
    if abs(x) < 13:
        continue
    mbox(bm, x - 0.5, x + 0.5, -0.5, 0.5, 22.8, 23.4)
mbox(bm, -49.0, 49.0, -1.0, 53.0, -0.3, 1.4)                     # the plinth course
mbox(bm, -48.3, 48.3, -0.3, 52.3, 8.6, 9.2)                      # the string course
finish('mainTrim', bm, M['trim'], bevel=0.001, smooth_sides=False)
for k in range(13):
    x = -36.0 + k * 6.0
    if abs(x) < 13:
        continue
    lathe(f'urn{k}', M['trim'], [(0.0, 0.0), (0.45 * S, 0.0), (0.25 * S, 0.4 * S), (0.55 * S, 1.0 * S), (0.2 * S, 1.6 * S), (0.0, 1.9 * S)], P(x, 0.0, 23.4), segs=10, smooth=True)
hip_roof('mainRoof', M['lead'], 0.0, (26.0 + YO) * S, Z0 + 21.2 * S, 92.0 * S, 48.0 * S, 6.0 * S, over=0.0)
bm = bmesh.new()                                                # Vanbrugh's arcaded chimney stacks
for sx in (-1, 1):
    for x, y in ((24.0, 14.0), (24.0, 38.0), (36.0, 26.0)):
        mbox(bm, sx * x - 1.4, sx * x + 1.4, y - 3.0, y + 3.0, 21.0, 30.5)
        mbox(bm, sx * x - 1.8, sx * x + 1.8, y - 3.4, y + 3.4, 30.5, 31.4)
finish('chimneys', bm, M['stone'], smooth_sides=False)
facade((0, -1), 0.0, [-40.0, -36.0, -32.0, -28.0, -24.0, -20.0, 20.0, 24.0, 28.0, 32.0, 36.0, 40.0], [3.0], 1.7, 4.4)
facade((0, -1), 0.0, [-40.0, -36.0, -32.0, -28.0, -24.0, -20.0, 20.0, 24.0, 28.0, 32.0, 36.0, 40.0], [10.6], 1.8, 5.6, 'round')
facade((0, -1), 0.0, [-40.0, -36.0, -32.0, -28.0, -24.0, -20.0, 20.0, 24.0, 28.0, 32.0, 36.0, 40.0], [17.3], 1.4, 1.6)
facade((-1, 0), -48.0, [14.0, 20.0, 26.0, 32.0, 38.0], [3.0], 1.7, 4.4)
facade((-1, 0), -48.0, [14.0, 20.0, 26.0, 32.0, 38.0], [10.6], 1.8, 5.6, 'round')

# the Great Hall's clerestory behind the portico
bm = bmesh.new()
mbox(bm, -12.0, 12.0, -2.0, 24.0, 0.0, 32.0)
finish('hall', bm, M['stone'], bevel=0.0015, smooth_sides=False)
bm = bmesh.new()
mbox(bm, -12.6, 12.6, -2.6, 24.6, 32.0, 33.2)
for x0, x1, y0, y1 in ((-12.4, 12.4, -2.4, -1.6), (-12.4, -11.6, -2.0, 24.0), (11.6, 12.4, -2.0, 24.0)):
    mbox(bm, x0, x1, y0, y1, 33.2, 34.6)
finish('hallCornice', bm, M['trim'], smooth_sides=False)
hip_roof('hallRoof', M['lead'], 0.0, (11.0 + YO) * S, Z0 + 33.2 * S, 23.0 * S, 25.0 * S, 4.0 * S, over=0.0)
facade((0, -1), -2.0, [-7.0, 0.0, 7.0], [26.8], 2.6, 4.4, 'round')
facade((-1, 0), -12.0, [4.0, 11.0, 18.0], [22.5], 2.6, 6.0, 'round')
for sx in (-1, 1):
    lathe(f'hallUrn{sx}', M['trim'], [(0.0, 0.0), (0.6 * S, 0.0), (0.35 * S, 0.5 * S), (0.8 * S, 1.4 * S), (0.3 * S, 2.3 * S), (0.0, 2.8 * S)], P(sx * 11.0, -2.0, 34.6), segs=10, smooth=True)

# the portico: steps, six giant Corinthian columns and two behind, entablature and pediment
bm = bmesh.new()
for k, (dy, z) in enumerate(((-18.0, 0.5), (-17.0, 1.0), (-16.0, 1.5))):
    mbox(bm, -19.0 + k, 19.0 - k, dy, 0.0, -0.3, z)
for x in (-15.0, -9.0, -3.0, 3.0, 9.0, 15.0):
    col_bm(bm, x, -13.0, 1.5, 17.0, 0.85)
for x in (-15.0, 15.0):
    col_bm(bm, x, -6.5, 1.5, 17.0, 0.85)
mbox(bm, -17.0, 17.0, -14.2, 0.0, 18.5, 21.2)                   # entablature
finish('portico', bm, M['trim'], bevel=0.001, smooth_sides=False)
bm = bmesh.new()
front = [bm.verts.new(P(x, -14.4, z)) for x, z in ((-17.6, 21.2), (17.6, 21.2), (0.0, 27.4))]
back = [bm.verts.new(P(x, -1.0, z)) for x, z in ((-17.6, 21.2), (17.6, 21.2), (0.0, 27.4))]
add_prism(bm, front, back)
finish('pediment', bm, M['trim'], smooth_sides=False)
bm = bmesh.new()
front = [bm.verts.new(P(x, -14.5, z)) for x, z in ((-14.6, 22.0), (14.6, 22.0), (0.0, 26.2))]
back = [bm.verts.new(P(x, -14.0, z)) for x, z in ((-14.6, 22.0), (14.6, 22.0), (0.0, 26.2))]
add_prism(bm, front, back)
finish('tympanum', bm, M['stone'], smooth_sides=False)
lathe('pedimentFinial', M['trim'], [(0.0, 0.0), (0.7 * S, 0.0), (0.4 * S, 0.6 * S), (0.9 * S, 1.6 * S), (0.0, 3.0 * S)], P(0.0, -14.0, 27.2), segs=12, smooth=True)
facade((0, -1), -0.0, [-9.0, 0.0, 9.0], [2.2], 2.4, 7.0, 'round')     # the doors in the portico's shade

# the four corner towers, their open belvederes, coronets and gilded balls
for tx in (-48.0, 48.0):
    for ty in (0.0, 52.0):
        bm = bmesh.new()
        mbox(bm, tx - 7.0, tx + 7.0, ty - 7.0, ty + 7.0, -0.3, 30.0)
        finish(f'tower{tx:+.0f}{ty:+.0f}', bm, M['stone'], bevel=0.0015, smooth_sides=False)
        bm = bmesh.new()
        mbox(bm, tx - 7.6, tx + 7.6, ty - 7.6, ty + 7.6, 30.0, 31.2)
        for x0, x1, y0, y1 in ((-7.3, 7.3, -7.3, -6.5), (-7.3, 7.3, 6.5, 7.3), (-7.3, -6.5, -6.5, 6.5), (6.5, 7.3, -6.5, 6.5)):
            mbox(bm, tx + x0, tx + x1, ty + y0, ty + y1, 31.2, 32.4)
        for sx in (-1, 1):
            for sy in (-1, 1):
                mbox(bm, tx + sx * 6.2 - 0.9, tx + sx * 6.2 + 0.9, ty + sy * 6.2 - 0.9, ty + sy * 6.2 + 0.9, 31.2, 34.2)
                mbox(bm, tx + sx * 3.0 - 0.8, tx + sx * 3.0 + 0.8, ty + sy * 3.0 - 0.8, ty + sy * 3.0 + 0.8, 31.2, 37.6)   # the belvedere's piers
        mbox(bm, tx - 3.8, tx + 3.8, ty - 3.8, ty + 3.8, 37.6, 38.6)
        mbox(bm, tx - 4.2, tx + 4.2, ty - 4.2, ty + 4.2, 38.6, 39.3)
        mbox(bm, tx - 2.2, tx + 2.2, ty - 2.2, ty + 2.2, 31.2, 31.8)
        finish(f'towerTop{tx:+.0f}{ty:+.0f}', bm, M['trim'], bevel=0.001, smooth_sides=False)
        for sx in (-1, 1):
            for sy in (-1, 1):
                lathe(f'towerFinial{tx:+.0f}{ty:+.0f}{sx}{sy}', M['trim'], [(0.0, 0.0), (0.8 * S, 0.0), (0.5 * S, 0.8 * S), (1.0 * S, 2.0 * S), (0.35 * S, 3.4 * S), (0.0, 4.6 * S)],
                      P(tx + sx * 6.2, ty + sy * 6.2, 34.2), segs=10, smooth=True)
        lathe(f'coronet{tx:+.0f}{ty:+.0f}', M['trim'], [(0.0, 0.0), (3.4 * S, 0.0), (3.4 * S, 0.9 * S), (2.6 * S, 1.6 * S), (2.9 * S, 2.6 * S), (1.6 * S, 3.6 * S), (0.6 * S, 4.2 * S), (0.0, 4.4 * S)],
              P(tx, ty, 39.3), segs=16, smooth=True)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0 * S, matrix=Matrix.Translation(P(tx, ty, 44.5)))
        finish(f'towerBall{tx:+.0f}{ty:+.0f}', bm, M['gold'], smooth_all=True)
        cylinder(f'towerSpike{tx:+.0f}{ty:+.0f}', M['gold'], 0.15 * S, 2.2 * S, P(tx, ty, 45.3), segs=8, r2=0.0)
        if ty == 0.0:
            facade((0, -1), ty - 7.0, [tx - 3.0, tx + 3.0], [3.0], 1.7, 4.4)
            facade((0, -1), ty - 7.0, [tx], [10.6], 2.4, 5.6, 'round')
            facade((0, -1), ty - 7.0, [tx], [22.0], 2.6, 4.8, 'round')
        if tx < 0:
            facade((-1, 0), tx - 7.0, [ty - 3.0, ty + 3.0], [3.0], 1.7, 4.4)
            facade((-1, 0), tx - 7.0, [ty], [10.6, 22.0], 2.4, 5.2, 'round')

# ------------------------------------------------------------------ the curved colonnades and the two court ranges
for sx in (-1, 1):
    cx, cy = sx * 48.0, -16.0
    a0, a1 = (math.pi / 2, 0.0) if sx > 0 else (math.pi / 2, math.pi)
    bm = bmesh.new()
    sector(bm, cx, cy, 25.5, 27.5, min(a0, a1), max(a0, a1), -0.3, 9.0)            # the back wall
    finish(f'colonnadeWall{sx:+d}', bm, M['stone'], smooth_sides=False)
    bm = bmesh.new()
    sector(bm, cx, cy, 20.0, 27.8, min(a0, a1), max(a0, a1), 8.0, 9.4)             # entablature and roof
    sector(bm, cx, cy, 20.4, 27.4, min(a0, a1), max(a0, a1), -0.3, 0.5)            # the floor
    for k in range(7):
        a = a0 + (a1 - a0) * (k + 0.5) / 7
        col_bm(bm, cx + 21.6 * math.cos(a), cy + 21.6 * math.sin(a), 0.5, 7.5, 0.55, segs=10)
    finish(f'colonnade{sx:+d}', bm, M['trim'], bevel=0.0008, smooth_sides=False)
    bm = bmesh.new()
    sector(bm, cx, cy, 20.2, 27.6, min(a0, a1), max(a0, a1), 9.4, 10.0)
    finish(f'colonnadeRoof{sx:+d}', bm, M['lead'], smooth_sides=False)

    # the long range of the kitchen court (east) or the stable court (west)
    x0, x1 = (70.0, 84.0) if sx > 0 else (-84.0, -70.0)
    bm = bmesh.new()
    mbox(bm, x0, x1, -68.0, -14.0, -0.3, 13.0)
    finish(f'range{sx:+d}', bm, M['stone'], bevel=0.0015, smooth_sides=False)
    bm = bmesh.new()
    mbox(bm, x0 - 0.5, x1 + 0.5, -68.5, -13.5, 13.0, 14.0)
    mbox(bm, x0 - 0.6, x1 + 0.6, -68.6, -13.4, -0.3, 1.2)
    finish(f'rangeTrim{sx:+d}', bm, M['trim'], smooth_sides=False)
    hip_roof(f'rangeRoof{sx:+d}', M['lead'], sx * 77.0 * S, (-41.0 + YO) * S, Z0 + 14.0 * S, 15.0 * S, 55.0 * S, 5.0 * S, over=0.0)
    inner = x0 if sx > 0 else x1
    facade((-sx, 0), inner, [-60.0, -54.0, -48.0, -42.0, -36.0, -30.0, -24.0], [2.4], 1.5, 3.8)
    facade((-sx, 0), inner, [-60.0, -54.0, -48.0, -42.0, -36.0, -30.0, -24.0], [8.0], 1.5, 3.8, 'round')
    if sx < 0:
        facade((-1, 0), x0, [-60.0, -52.0, -44.0, -36.0, -28.0, -20.0], [3.0, 8.5], 1.4, 3.4)

    # its gate tower at the court's north corner
    gx0, gx1 = (66.0, 88.0) if sx > 0 else (-88.0, -66.0)
    gc = (gx0 + gx1) / 2
    bm = bmesh.new()
    mbox(bm, gx0, gx1, -86.0, -66.0, -0.3, 17.0)
    mbox(bm, gc - 6.5, gc + 6.5, -82.5, -69.5, 17.0, 29.0)
    finish(f'gate{sx:+d}', bm, M['stone'], bevel=0.0015, smooth_sides=False)
    bm = bmesh.new()
    mbox(bm, gx0 - 0.6, gx1 + 0.6, -86.6, -65.4, 17.0, 18.2)
    mbox(bm, gc - 7.1, gc + 7.1, -83.1, -68.9, 29.0, 30.2)
    for ddx in (-1, 1):
        for ddy in (-1, 1):
            mbox(bm, gx0 + 1.2 if ddx < 0 else gx1 - 2.6, gx0 + 2.6 if ddx < 0 else gx1 - 1.2,
                 -85.0 if ddy < 0 else -68.4, -83.6 if ddy < 0 else -67.0, 18.2, 21.0)
            mbox(bm, gc + ddx * 5.6 - 0.8, gc + ddx * 5.6 + 0.8, -76.0 + ddy * 5.6 - 0.8, -76.0 + ddy * 5.6 + 0.8, 30.2, 35.0)
    mbox(bm, gc - 6.2, gc + 6.2, -82.2, -69.8, 35.0, 36.0)
    finish(f'gateTrim{sx:+d}', bm, M['trim'], smooth_sides=False)
    lathe(f'gateDome{sx:+d}', M['trim'], [(0.0, 0.0), (5.4 * S, 0.0), (5.0 * S, 1.8 * S), (3.6 * S, 3.6 * S), (1.2 * S, 4.8 * S), (0.0, 5.0 * S)], P(gc, -76.0, 36.0), segs=24, smooth=True)
    lathe(f'gateLantern{sx:+d}', M['trim'], [(0.0, 0.0), (0.9 * S, 0.0), (0.9 * S, 1.8 * S), (1.2 * S, 2.1 * S), (0.0, 3.0 * S)], P(gc, -76.0, 40.8), segs=10)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.7 * S, matrix=Matrix.Translation(P(gc, -76.0, 44.4)))
    finish(f'gateBall{sx:+d}', bm, M['gold'], smooth_all=True)
    inner_g = gx0 if sx > 0 else gx1
    windows(f'gateArch{sx:+d}', M['shade'], [((inner_g - sx * 0.1) * S, (-76.0 + YO) * S, Z0 + 0.0, 8.0 * S, 12.5 * S, (-sx, 0), 'round')], depth=0.4 * S)
    facade((0, -1), -86.0, [gc - 6.0, gc + 6.0], [3.0, 10.0], 1.6, 4.0)
    facade((0, -1), -82.5, [gc - 3.0, gc + 3.0], [19.5], 1.6, 6.0, 'round')
    facade((-sx, 0), gc - sx * 6.5, [-79.0, -73.0], [19.5], 1.6, 6.0, 'round')
    if sx > 0:                                                  # the clock of the east gate
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=2.4 * S, radius2=2.4 * S, depth=0.3 * S,
                              matrix=Matrix.Translation(P(gc, -82.7, 25.0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        finish('clockFace', bm, M['white'], smooth_sides=False)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=2.6 * S, radius2=2.6 * S, depth=0.2 * S,
                              matrix=Matrix.Translation(P(gc, -82.6, 25.0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        for a, ln in ((math.radians(70), 1.5), (math.radians(-20), 2.0)):
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(gc + math.cos(a) * ln / 2, -82.95, 25.0 + math.sin(a) * ln / 2)) @ Matrix.Rotation(-a, 4, 'Y') @ Matrix.Diagonal((ln * S, 0.15 * S, 0.22 * S, 1)))
        finish('clockGold', bm, M['gold'], smooth_sides=False)
glazed('palaceWindows', SPECS, M['trim'], depth=0.12 * S)

# ------------------------------------------------------------------ the park's trees and a few visitors
placed = []
tries = 0
while len(placed) < 22 and tries < 6000:
    tries += 1
    a = rng.uniform(0, 2 * math.pi)
    r = R_MAX - 14.0 - rng.random() * 20.0
    x, y = r * math.cos(a), r * math.sin(a) - YO                 # in the plan's metres
    if -92 < x < 92 and -90 < y < 62:
        continue
    if y < -20 and not (abs(x) > 104 and y > -50):              # nothing in front, to hide the court and its gate towers
        continue
    if any(math.hypot(x - px, y - py) < 15.0 for px, py in placed):
        continue
    placed.append((x, y))
for k, (x, y) in enumerate(placed):
    h = rng.uniform(18.0, 26.0)
    tree(f'tree{k}', x * S, (y + YO) * S, h=h * S, r=h * 0.42 * S, mat='leafDark' if k % 3 else 'leaf')
for k, (x, y, rot, shirt) in enumerate(((-6.0, -40.0, 1.6, 'red'), (-4.6, -41.2, 1.4, 'blue'), (12.0, -55.0, 2.0, 'white'), (26.0, -30.0, 2.6, 'yellow'),
                                         (-22.0, -60.0, 0.6, 'green'), (2.0, -24.0, 1.5, 'denim'), (3.2, -24.6, 1.7, 'white'), (40.0, -50.0, 3.0, 'red'))):
    person(f'p{k}', x * S, (y + YO) * S, rot, shirt, scale=1.75 * S / 0.075)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('blenheim')

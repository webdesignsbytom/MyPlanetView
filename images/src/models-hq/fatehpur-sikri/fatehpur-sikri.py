# Fatehpur Sikri in the high-quality look (hq.py): the heart of Akbar's palace, all red sandstone,
# paved to the tile's edge: the Panch Mahal's five storeys of open columned halls stepping back to a
# domed kiosk on top, each with its eave and pierced stone parapet; the Anup Talao, the square pool
# with its island platform and four causeways; the Pachisi board laid in the court's paving in buff
# and red, Akbar's seat in its middle; and the Diwan-i-Khas, its doors and eave all round and a domed
# kiosk on each corner of its roof. A few visitors; two trees.
# Run: blender -b --factory-startup -P fatehpur-sikri.py -- fatehpur-sikri-1024.png 1024 fatehpur-sikri.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1571)
S = 0.028                       # scene units per metre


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


M['stone'] = ashlar('sikriStone', '#b5603f', '#8a4630', '#a85a3c', 1.8, 0.9)
M['trim'] = material('sikriTrim', '#c06a48', 0.6, vary='#b06040', vary_scale=12, bump=0.08, bump_scale=200)
M['paving'] = ashlar('sikriPaving', '#c4836a', '#a06450', '#b97a60', 1.8, 1.2)
M['buff'] = material('buffStone', '#e2c79e', 0.6, vary='#d6b98c', vary_scale=20)
M['darkInlay'] = material('darkStone', '#8a3e2a', 0.6, vary='#7d3726', vary_scale=20)
M['jali'] = chequer('jali', '#c4714f', '#5c2b1e', scale=110.0, rough=0.6)
M['recess'] = material('sikriRecess', '#3a2219', 0.7)
M['tank'] = material('tankWater', '#3e7d86', 0.06, vary='#4a8c93', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
bpy.data.objects['turf'].data.materials[0] = M['paving']        # the palace's sandstone paving runs to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
ZP = 1.2                        # the court's paving, raised round the sunken pool
XO, YO = 2.0, -20.0             # the plan's middle


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def rail(bm, x0, y0, x1, y1, z, h=0.75, t=0.16):
    """A low pierced stone railing from (x0, y0) to (x1, y1)."""
    mbox(bm, min(x0, x1) - t / 2, max(x0, x1) + t / 2, min(y0, y1) - t / 2, max(y0, y1) + t / 2, z, z + h)


def chhatri(name, x, y, z, w, h, dome_r):
    """A domed kiosk: four slim columns, an eave, a dome and its finial."""
    bm = bmesh.new()
    for sx in (-1, 1):
        for sy in (-1, 1):
            mbox(bm, x + sx * w / 2 - 0.16, x + sx * w / 2 + 0.16, y + sy * w / 2 - 0.16, y + sy * w / 2 + 0.16, z, z + h)
    mbox(bm, x - w / 2 - 0.3, x + w / 2 + 0.3, y - w / 2 - 0.3, y + w / 2 + 0.3, z - 0.25, z)
    mbox(bm, x - w / 2 - 0.2, x + w / 2 + 0.2, y - w / 2 - 0.2, y + w / 2 + 0.2, z + h, z + h + 0.3)
    mbox(bm, x - w / 2 - 0.55, x + w / 2 + 0.55, y - w / 2 - 0.55, y + w / 2 + 0.55, z + h - 0.05, z + h + 0.08)
    finish(name, bm, M['trim'], smooth_sides=False)
    zd = z + h + 0.3
    lathe(name + 'Dome', M['trim'], [(0.0, 0.0), (dome_r * S, 0.0), (dome_r * 1.04 * S, dome_r * 0.35 * S), (dome_r * 0.85 * S, dome_r * 0.8 * S),
                                     (dome_r * 0.45 * S, dome_r * 1.08 * S), (0.12 * S, dome_r * 1.2 * S), (0.0, dome_r * 1.22 * S)], P(x, y, zd), segs=24, smooth=True)
    lathe(name + 'Finial', M['trim'], [(0.0, 0.0), (0.14 * S, 0.0), (0.22 * S, 0.25 * S), (0.08 * S, 0.5 * S), (0.15 * S, 0.7 * S), (0.0, 1.1 * S)],
          P(x, y, zd + dome_r * 1.18), segs=10, smooth=True)


# ------------------------------------------------------------------ the court's paving and the Anup Talao
HALF = 14.5                     # the pool's half width
REACH = 2.0 * PLINTH_R / S
for name, (x0, x1, y0, y1) in (('pavingS', (-REACH, REACH, -REACH, -HALF)), ('pavingN', (-REACH, REACH, HALF, REACH)),
                                ('pavingW', (-REACH, -HALF, -HALF, HALF)), ('pavingE', (HALF, REACH, -HALF, HALF))):
    poly = [((x0 + XO) * S, (y0 + YO) * S), ((x1 + XO) * S, (y0 + YO) * S), ((x1 + XO) * S, (y1 + YO) * S), ((x0 + XO) * S, (y1 + YO) * S)]
    slab(name, M["paving"], poly, G - 0.002, Z0 + ZP * S, margin=0.005)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(0.0, 0.0, 0.42)) @ Matrix.Diagonal((2 * HALF * S, 2 * HALF * S, 0.02 * S, 1)))
finish('tank', bm, M['tank'], smooth_sides=False)
bm = bmesh.new()
mbox(bm, -4.25, 4.25, -4.25, 4.25, -0.2, ZP)                    # the island platform
for k in range(4):                                              # the four causeways
    a = k * math.pi / 2
    c, s = round(math.cos(a)), round(math.sin(a))
    if c:
        mbox(bm, min(c * 4.25, c * HALF), max(c * 4.25, c * HALF), -0.7, 0.7, -0.2, ZP)
    else:
        mbox(bm, -0.7, 0.7, min(s * 4.25, s * HALF), max(s * 4.25, s * HALF), -0.2, ZP)
finish('island', bm, M['paving'], smooth_sides=False)
bm = bmesh.new()
for sgn in (-1, 1):                                             # railings round the island and along the causeways
    rail(bm, -4.1, sgn * 4.1, -0.85, sgn * 4.1, ZP)
    rail(bm, 0.85, sgn * 4.1, 4.1, sgn * 4.1, ZP)
    rail(bm, sgn * 4.1, -4.1, sgn * 4.1, -0.85, ZP)
    rail(bm, sgn * 4.1, 0.85, sgn * 4.1, 4.1, ZP)
    for side in (-0.62, 0.62):
        rail(bm, sgn * 4.25, side, sgn * (HALF - 0.1), side, ZP, h=0.6, t=0.12)
        rail(bm, side, sgn * 4.25, side, sgn * (HALF - 0.1), ZP, h=0.6, t=0.12)
    rail(bm, -HALF, sgn * (HALF + 0.1), -0.85, sgn * (HALF + 0.1), ZP)   # and round the pool's edge
    rail(bm, 0.85, sgn * (HALF + 0.1), HALF, sgn * (HALF + 0.1), ZP)
    rail(bm, sgn * (HALF + 0.1), -HALF, sgn * (HALF + 0.1), -0.85, ZP)
    rail(bm, sgn * (HALF + 0.1), 0.85, sgn * (HALF + 0.1), HALF, ZP)
finish('railings', bm, M['jali'], smooth_sides=False)
bm = bmesh.new()
for x in (-HALF - 0.1, -0.85, 0.85, HALF + 0.1):                 # their end posts
    for y in (-HALF - 0.1, HALF + 0.1):
        mbox(bm, x - 0.2, x + 0.2, y - 0.2, y + 0.2, ZP, ZP + 0.95)
        mbox(bm, y - 0.2, y + 0.2, x - 0.2, x + 0.2, ZP, ZP + 0.95)
for x in (-4.1, -0.85, 0.85, 4.1):
    for y in (-4.1, 4.1):
        mbox(bm, x - 0.18, x + 0.18, y - 0.18, y + 0.18, ZP, ZP + 0.9)
        mbox(bm, y - 0.18, y + 0.18, x - 0.18, x + 0.18, ZP, ZP + 0.9)
finish('railPosts', bm, M['trim'], smooth_sides=False)

# ------------------------------------------------------------------ the Panch Mahal
PX1, PY1 = -19.0, 28.0          # its north-east corner: each storey steps back towards it
LEVELS = [(10, 8, 2.7, 4.4), (8, 7, 2.7, 3.8), (5, 4, 2.7, 3.4), (4, 3, 2.6, 3.2)]
z = ZP
bm, sl, ja = bmesh.new(), bmesh.new(), bmesh.new()
mbox(bm, PX1 - 9 * 2.7 - 1.6, PX1 + 0.4, PY1 - 7 * 2.7 - 1.6, PY1 + 0.4, ZP - 0.3, ZP + 0.45)     # its plinth
z = ZP + 0.45
for nx, ny, bay, h in LEVELS:
    xc1, yc1 = PX1 - 0.6, PY1 - 0.6
    xc0, yc0 = xc1 - (nx - 1) * bay, yc1 - (ny - 1) * bay
    for i in range(nx):
        for j in range(ny):
            x, y = xc0 + i * bay, yc0 + j * bay
            mbox(bm, x - 0.26, x + 0.26, y - 0.26, y + 0.26, z, z + 0.25)
            mbox(bm, x - 0.17, x + 0.17, y - 0.17, y + 0.17, z + 0.25, z + h - 0.55)
            mbox(bm, x - 0.4, x + 0.4, y - 0.4, y + 0.4, z + h - 0.55, z + h - 0.3)
    m = 0.6
    mbox(sl, xc0 - m, xc1 + m, yc0 - m, yc1 + m, z + h - 0.3, z + h + 0.12)
    mbox(sl, xc0 - m - 0.85, xc1 + m + 0.85, yc0 - m - 0.85, yc1 + m + 0.85, z + h - 0.48, z + h - 0.34)     # the eave
    for x0, x1, y0, y1 in ((xc0 - m, xc1 + m, yc0 - m, yc0 - m + 0.16), (xc0 - m, xc1 + m, yc1 + m - 0.16, yc1 + m),
                           (xc0 - m, xc0 - m + 0.16, yc0 - m, yc1 + m), (xc1 + m - 0.16, xc1 + m, yc0 - m, yc1 + m)):
        mbox(ja, x0, x1, y0, y1, z + h + 0.12, z + h + 1.0)
    z += h + 0.12
finish('panchColumns', bm, M['trim'], bevel=0.0006, smooth_sides=False)
finish('panchSlabs', sl, M['trim'], smooth_sides=False)
finish('panchParapets', ja, M['jali'], smooth_sides=False)
chhatri('panchKiosk', PX1 - 2.2, PY1 - 2.2, z, 2.8, 2.8, 1.75)

# ------------------------------------------------------------------ the Diwan-i-Khas
DX, DY, DH = 26.0, 34.0, 6.75
bm = bmesh.new()
mbox(bm, DX - DH, DX + DH, DY - DH, DY + DH, ZP - 0.3, ZP + 10.8)
finish('diwan', bm, M['stone'], bevel=0.001, smooth_sides=False)
bm = bmesh.new()
mbox(bm, DX - DH - 0.4, DX + DH + 0.4, DY - DH - 0.4, DY + DH + 0.4, ZP - 0.3, ZP + 0.6)          # plinth
mbox(bm, DX - DH - 1.1, DX + DH + 1.1, DY - DH - 1.1, DY + DH + 1.1, ZP + 5.5, ZP + 5.7)          # the eave round its middle
mbox(bm, DX - DH - 0.3, DX + DH + 0.3, DY - DH - 0.3, DY + DH + 0.3, ZP + 10.8, ZP + 11.2)         # cornice
for x0, x1, y0, y1 in ((-DH, DH, -DH, -DH + 0.35), (-DH, DH, DH - 0.35, DH), (-DH, -DH + 0.35, -DH, DH), (DH - 0.35, DH, -DH, DH)):
    mbox(bm, DX + x0, DX + x1, DY + y0, DY + y1, ZP + 11.2, ZP + 12.1)                                  # parapet
for k in range(9):                                                                                    # brackets under the eave
    u = -DH + 0.75 + k * (2 * DH - 1.5) / 8
    mbox(bm, DX + u - 0.15, DX + u + 0.15, DY - DH - 0.8, DY - DH, ZP + 4.9, ZP + 5.5)
    mbox(bm, DX - DH - 0.8, DX - DH, DY + u - 0.15, DY + u + 0.15, ZP + 4.9, ZP + 5.5)
finish('diwanTrim', bm, M['trim'], smooth_sides=False)
dspecs = []
for nrm in ((0, -1), (-1, 0)):
    for u, z0, w, h in ((0.0, 0.6, 2.4, 4.2), (-3.8, 1.3, 1.1, 2.6), (3.8, 1.3, 1.1, 2.6), (0.0, 6.6, 1.8, 3.2), (-3.8, 7.0, 1.0, 2.3), (3.8, 7.0, 1.0, 2.3)):
        if nrm[1]:
            x, y = DX + u, DY - DH - 0.05
        else:
            x, y = DX - DH - 0.05, DY + u
        dspecs.append(((x + XO) * S, (y + YO) * S, Z0 + (ZP + z0) * S, w * S, h * S, nrm, 'pointed'))
windows('diwanOpenings', M['recess'], dspecs, depth=0.12 * S)
for sx in (-1, 1):
    for sy in (-1, 1):
        chhatri(f'diwanKiosk{sx:+d}{sy:+d}', DX + sx * (DH - 1.4), DY + sy * (DH - 1.4), ZP + 11.2, 2.2, 2.6, 1.45)

# ------------------------------------------------------------------ the Pachisi board and Akbar's seat
BX, BY, SQ = 5.0, 30.0, 1.25
light, dark = bmesh.new(), bmesh.new()
for i in range(-10, 11):
    for j in range(-10, 11):
        if not ((-1 <= i <= 1 and -9 <= j <= 9) or (-1 <= j <= 1 and -9 <= i <= 9)):
            continue
        if -1 <= i <= 1 and -1 <= j <= 1:
            continue
        x, y = BX + i * SQ, BY + j * SQ
        mbox(light if (i + j) % 2 == 0 else dark, x - SQ / 2 + 0.04, x + SQ / 2 - 0.04, y - SQ / 2 + 0.04, y + SQ / 2 - 0.04, ZP - 0.05, ZP + 0.04)
finish('pachisiLight', light, M['buff'], smooth_sides=False)
finish('pachisiDark', dark, M['darkInlay'], smooth_sides=False)
bm = bmesh.new()
mbox(bm, BX - 1.45, BX + 1.45, BY - 1.45, BY + 1.45, ZP - 0.05, ZP + 0.35)
mbox(bm, BX - 1.1, BX + 1.1, BY - 1.1, BY + 1.1, ZP + 0.35, ZP + 0.85)
finish('akbarSeat', bm, M['buff'], bevel=0.0008, smooth_sides=False)

# ------------------------------------------------------------------ visitors and two trees
for k, (x, y, rot, shirt) in enumerate(((-6.0, -18.5, 1.3, 'red'), (-4.8, -19.2, 1.6, 'yellow'), (18.0, -9.0, 2.4, 'white'), (-3.0, 19.0, 0.5, 'blue'),
                                         (14.0, 24.0, 2.6, 'green'), (-17.0, 2.0, 0.2, 'white'), (19.0, 26.0, 1.0, 'red'), (-1.0, 0.6, 1.9, 'denim'), (-24.0, 2.5, 0.8, 'yellow'), (-12.0, 9.0, 2.2, 'red'),
                                         (33.0, 22.0, 2.9, 'white'), (8.0, -20.0, 1.2, 'blue'))):
    zz = ZP if abs(x) > HALF + 0.5 or abs(y) > HALF + 0.5 or (abs(x) < 4.2 and abs(y) < 4.2) else ZP
    person(f'p{k}', (x + XO) * S, (y + YO) * S, rot, shirt, scale=1.75 * S / 0.075, z=Z0 + zz * S)
for k, (x, y) in enumerate(((24.0, -12.0), (-14.0, -24.0))):
    bm = bmesh.new()
    mbox(bm, x - 1.6, x + 1.6, y - 1.6, y + 1.6, ZP, ZP + 0.6)
    finish(f'planter{k}', bm, M['trim'], smooth_sides=False)
    tree(f'neem{k}', (x + XO) * S, (y + YO) * S, h=9.0 * S, r=4.2 * S, mat='leaf', z=Z0 + (ZP + 0.5) * S)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('fatehpur-sikri')

# Bath in the high-quality look (hq.py), laid out in metres (drawn closer together, to fit), seen as
# the classic view has it, across the Great Bath to the Abbey: the Roman Baths' green pool, its
# ambulatory's piers and the Victorian terrace with its balustrade above it (the statues along it,
# being sculpture, left out), the Pump Room beside it; Bath Abbey beyond the Abbey Churchyard, its
# great windows, flying buttresses and pinnacles, the west front's turrets (its angels' ladders,
# being sculpture, left out) and the oblong crossing tower; the Royal Crescent's curve of Georgian
# houses and giant Ionic columns behind, on its lawn; Georgian terraces of honey-coloured Bath stone
# under grey slate, and visitors.
# Run: blender -b --factory-startup -P bath.py -- bath-1024.png 1024 bath.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1559)
S = 0.017                       # scene units per metre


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


M['bath'] = ashlar('bathStone', '#e2c992', '#bfa672', '#d8bd84', 1.4, 0.6)
M['flags'] = ashlar('bathFlags', '#d8cbad', '#b5a88a', '#cec1a3', 1.3, 1.3)
M['carved'] = material('bathCarved', '#dcc28a', 0.85, vary='#cdb27a', vary_scale=40, bump=0.6, bump_scale=600)
M['shade'] = material('archShade', '#9d855a', 0.9, vary='#927a50', vary_scale=30)
M['dark'] = material('doorwayDark', '#2b2722', 0.8)
M['abbeyGlass'] = material('abbeyGlass', '#3d4656', 0.3, coat=0.4)
M['lead'] = material('leadRoof', '#8c9196', 0.6, vary='#7f858b', vary_scale=20)
M['spa'] = material('greatBath', '#5f9b6b', 0.06, vary='#6ba777', vary_scale=6, coat=0.6)
for k, (c, v) in enumerate((('#e6cf9c', '#dac390'), ('#ddc48e', '#d0b781'), ('#ead7aa', '#dccb9e'))):
    M[f'georgian{k}'] = ashlar(f'georgianStone{k}', c, '#bda57a', v, 1.4, 0.6)
bpy.data.objects['turf'].data.materials[0] = M['flags']           # the city's paving to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 6.0, -2.0                # the plan's middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y):
    q = P(x, y, 0.0)
    return (q.x, q.y)


def W(x, y, z, w, h, normal, shape):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def inside(x, y, m=0.0):
    return math.hypot(x + XO, y + YO) < RC - m


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def roof_x(bm, x0, x1, y0, y1, z, rise):
    ym = (y0 + y1) / 2
    lo = [bm.verts.new(P(x0, y, z0)) for y, z0 in ((y0, z), (y1, z), (ym, z + rise))]
    hi = [bm.verts.new(P(x1, y, z0)) for y, z0 in ((y0, z), (y1, z), (ym, z + rise))]
    add_prism(bm, lo, hi)


def roof_y(bm, x0, x1, y0, y1, z, rise):
    xm = (x0 + x1) / 2
    lo = [bm.verts.new(P(x, y0, z0)) for x, z0 in ((x0, z), (x1, z), (xm, z + rise))]
    hi = [bm.verts.new(P(x, y1, z0)) for x, z0 in ((x0, z), (x1, z), (xm, z + rise))]
    add_prism(bm, lo, hi)


def pin(bm, x, y, z, w, h):
    """A pinnacle: a square shaft and its spirelet."""
    mbox(bm, x - w / 2, x + w / 2, y - w / 2, y + w / 2, z, z + h * 0.4)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=w * 0.72 * S, radius2=0.0, depth=h * 0.6 * S,
                          matrix=Matrix.Translation(P(x, y, z + h * 0.7)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))


def merlons(bm, x0, y0, x1, y1, z, h=0.9, t=0.45, step=1.4, w=0.7):
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) // step))
    for i in range(n):
        f = (i + 0.5) / n
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        if y0 == y1:
            mbox(bm, x - w / 2, x + w / 2, y - t / 2, y + t / 2, z, z + h)
        else:
            mbox(bm, x - t / 2, x + t / 2, y - w / 2, y + w / 2, z, z + h)


def parapet(bm, x0, x1, y0, y1, z):
    i = 0.25
    merlons(bm, x0 + 0.4, y0 + i, x1 - 0.4, y0 + i, z)
    merlons(bm, x0 + 0.4, y1 - i, x1 - 0.4, y1 - i, z)
    merlons(bm, x0 + i, y0 + 0.4, x0 + i, y1 - 0.4, z)
    merlons(bm, x1 - i, y0 + 0.4, x1 - i, y1 - 0.4, z)


def octagon(bm, x, y, r, z0, z1):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r * S, radius2=r * S, depth=(z1 - z0) * S,
                          matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))


def turret(bm, x, y, r, z1, h):
    octagon(bm, x, y, r, 0.0, z1)
    octagon(bm, x, y, r * 1.18, z1 - 1.0, z1 - 0.6)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r * S, radius2=0.0, depth=h * S,
                          matrix=Matrix.Translation(P(x, y, z1 + h / 2)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))


def balustrade(bm, x0, y0, x1, y1, z, h=1.0):
    """A plinth, a rail and the balusters between."""
    L = math.hypot(x1 - x0, y1 - y0)
    if y0 == y1:
        mbox(bm, x0, x1, y0 - 0.25, y0 + 0.25, z, z + 0.2)
        mbox(bm, x0, x1, y0 - 0.25, y0 + 0.25, z + h - 0.22, z + h)
    else:
        mbox(bm, x0 - 0.25, x0 + 0.25, y0, y1, z, z + 0.2)
        mbox(bm, x0 - 0.25, x0 + 0.25, y0, y1, z + h - 0.22, z + h)
    for i in range(int(L / 0.55)):
        f = (i + 0.5) / int(L / 0.55)
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        mbox(bm, x - 0.12, x + 0.12, y - 0.12, y + 0.12, z + 0.2, z + h - 0.22)


bath, carved, lead, slate = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WINS, GLASS, ARCH, SASH = [], [], [], []

# ------------------------------------------------------------------ the Great Bath, its ambulatory and terrace
CX0, CX1, CY0, CY1 = -44.0, -8.0, -56.0, -26.0         # the court
PX0, PX1, PY0, PY1 = -37.0, -15.0, -47.0, -35.0          # the pool
LX0, LX1, LY0, LY1 = PX0 - 3.5, PX1 + 3.5, PY0 - 3.5, PY1 + 3.5   # the piers' line
TZ = 4.9                                                  # the terrace's walk
floor = bmesh.new()
for x0, x1, y0, y1 in ((CX0, CX1, CY0, PY0), (CX0, CX1, PY1, CY1), (CX0, PX0, PY0, PY1), (PX1, CX1, PY0, PY1)):
    mbox(floor, x0, x1, y0, y1, 0.0, 0.55)
for x0, x1, y0, y1 in ((PX0, PX1, PY0, PY0 + 0.8), (PX0, PX1, PY1 - 0.8, PY1), (PX0, PX0 + 0.8, PY0, PY1), (PX1 - 0.8, PX1, PY0, PY1)):
    mbox(floor, x0, x1, y0, y1, 0.0, 0.3)                    # the step down into the water
finish('courtFloor', floor, M['flags'], smooth_sides=False)
slab('greatBath', M['spa'], [Q(PX0, PY0), Q(PX1, PY0), Q(PX1, PY1), Q(PX0, PY1)], Z0, Z0 + 0.18 * S, margin=0.01)
piers = []
for i in range(9):
    piers += [(LX0 + (LX1 - LX0) * i / 8, LY0), (LX0 + (LX1 - LX0) * i / 8, LY1)]
for i in range(1, 5):
    piers += [(LX0, LY0 + (LY1 - LY0) * i / 5), (LX1, LY0 + (LY1 - LY0) * i / 5)]
for x, y in piers:
    mbox(bath, x - 0.55, x + 0.55, y - 0.55, y + 0.55, 0.55, TZ - 0.85)
    mbox(carved, x - 0.75, x + 0.75, y - 0.75, y + 0.75, TZ - 0.85, TZ - 0.55)
    mbox(carved, x - 0.42, x + 0.42, y - 0.42, y + 0.42, TZ, TZ + 1.55)   # the balustrade's pedestals
for x0, x1, y0, y1 in ((CX0 - 1.2, CX1, CY0 - 1.2, LY0 + 0.6), (CX0 - 1.2, CX1, LY1 - 0.6, CY1), (CX0 - 1.2, LX0 + 0.6, LY0, LY1), (LX1 - 0.6, CX1, LY0, LY1)):
    mbox(bath, x0, x1, y0, y1, TZ - 0.55, TZ)                 # the terrace's walk, over the ambulatory
balustrade(carved, LX0, LY0, LX1, LY0, TZ)
balustrade(carved, LX0, LY1, LX1, LY1, TZ)
balustrade(carved, LX0, LY0, LX0, LY1, TZ)
balustrade(carved, LX1, LY0, LX1, LY1, TZ)
mbox(bath, CX0 - 1.2, CX0, CY0 - 1.2, CY1, 0.0, TZ - 0.55)       # the outer walls, west and south
mbox(bath, CX0, CX1, CY0 - 1.2, CY0, 0.0, TZ - 0.55)
balustrade(carved, CX0 - 0.95, CY0 - 0.95, CX1, CY0 - 0.95, TZ)
balustrade(carved, CX0 - 0.95, CY0 - 0.95, CX0 - 0.95, CY1, TZ)
for i in range(7):                                         # the ambulatory's arches in the outer walls
    ARCH.append(W(CX0 + 2.5 + 5.0 * i, CY0, 0.6, 2.6, 3.0, (0, 1), 'round'))
    ARCH.append(W(CX0 - 1.2, CY0 + 2.0 + 4.0 * i, 0.6, 2.4, 3.0, (-1, 0), 'round')) if i < 7 else None
for i in range(7):
    WINS.append(W(CX0 + 2.5 + 5.0 * i, CY0 - 1.2, 1.2, 1.4, 2.2, (0, -1), 'round'))

# the Pump Room on the north side, the bath's east range
RX0, RX1, RY0, RY1 = CX0 - 2.0, CX1 + 7.0, CY1, CY1 + 13.0
mbox(bath, RX0, RX1, RY0, RY1, 0.0, 12.0)
mbox(carved, RX0 - 0.3, RX1 + 0.3, RY0 - 0.3, RY1 + 0.3, 11.2, 12.0)
balustrade(carved, RX0, RY0 - 0.05, RX1, RY0 - 0.05, 12.0)
balustrade(carved, RX0 + 0.05, RY0, RX0 + 0.05, RY1, 12.0)
roof_x(lead, RX0 + 1.0, RX1 - 1.0, RY0 + 1.0, RY1 - 1.0, 12.0, 2.4)
for i in range(8):
    x = RX0 + 3.0 + (RX1 - RX0 - 6.0) * i / 7
    SASH.append(W(x, RY0, TZ + 1.4, 2.0, 4.6, (0, -1), 'round'))
    ARCH.append(W(x, RY0, 0.7, 2.4, 3.2, (0, -1), 'round'))
    mbox(carved, x + 1.7, x + 2.3, RY0 - 0.5, RY0, TZ, 11.2) if i < 7 else None   # its pilasters
for y in (RY0 + 3.5, RY0 + 9.5):
    SASH.append(W(RX0, y, TZ + 1.4, 2.0, 4.6, (-1, 0), 'round'))
EX0, EX1 = CX1, CX1 + 7.0                                  # the east range, the churchyard's side
mbox(bath, EX0, EX1, CY0 - 1.2, CY1, 0.0, 9.0)
mbox(carved, EX0 - 0.3, EX1 + 0.3, CY0 - 1.5, CY1, 8.4, 9.0)
balustrade(carved, EX0, CY0 - 1.45, EX1, CY0 - 1.45, 9.0)
balustrade(carved, EX0 + 0.05, CY0 - 1.2, EX0 + 0.05, CY1, 9.0)
roof_y(lead, EX0 + 0.8, EX1 - 0.8, CY0 - 0.4, CY1, 9.0, 1.6)
for i in range(6):
    ARCH.append(W(EX0, CY0 + 3.0 + 4.6 * i, 0.7, 2.4, 3.2, (-1, 0), 'round'))
for x in (EX0 + 1.8, EX0 + 5.2):
    SASH.append(W(x, CY0 - 1.2, 1.2, 1.4, 2.4, (0, -1), 'rect'))
    SASH.append(W(x, CY0 - 1.2, 5.2, 1.4, 2.4, (0, -1), 'rect'))

# ------------------------------------------------------------------ Bath Abbey
AX0, AX1 = 14.0, 66.0              # the west front, the east end
NW, AW = 5.0, 11.0                 # the nave's half-width, the aisles' outer face
NH, AH = 23.0, 12.5
TX0, TX1 = 33.0, 42.0              # the crossing
TRW = 17.0
ab = bmesh.new()
mbox(ab, AX0, AX1, -NW, NW, 0.0, NH)
for s in (-1, 1):
    y0, y1 = sorted((s * NW, s * AW))
    mbox(ab, AX0, AX1, y0, y1, 0.0, AH)
    mbox(lead, AX0 + 0.3, AX1 - 0.3, y0 + 0.2, y1 - 0.2, AH, AH + 0.5)
    merlons(carved, AX0 + 0.4, s * (AW - 0.25), AX1 - 0.4, s * (AW - 0.25), AH)
    merlons(carved, AX0 + 0.4, s * (NW - 0.25), TX0 - 0.4, s * (NW - 0.25), NH)
    merlons(carved, TX1 + 0.4, s * (NW - 0.25), AX1 - 0.4, s * (NW - 0.25), NH)
mbox(ab, TX0, TX1, -TRW, TRW, 0.0, NH)
roof_x(lead, AX0 + 0.3, AX1 - 0.3, -NW + 0.3, NW - 0.3, NH, 2.2)
roof_y(lead, TX0 + 0.3, TX1 - 0.3, -TRW + 0.3, TRW - 0.3, NH, 2.2)
for s in (-1, 1):
    merlons(carved, TX0 + 0.25, s * (TRW - 0.4), TX0 + 0.25, s * (NW + 0.4), NH)
    merlons(carved, TX1 - 0.25, s * (TRW - 0.4), TX1 - 0.25, s * (NW + 0.4), NH)
    merlons(carved, TX0 + 0.4, s * (TRW - 0.25), TX1 - 0.4, s * (TRW - 0.25), NH)
    for x in (TX0, TX1):
        pin(carved, x, s * TRW, NH, 1.1, 4.0)
# the crossing tower: oblong, its belfry windows, string courses, corner turrets and pierced parapet
TY = NW + 0.4
mbox(ab, TX0 + 0.5, TX1 - 0.5, -TY, TY, NH, 45.0)
for z in (NH + 0.6, 31.0, 38.5):
    mbox(carved, TX0 + 0.3, TX1 - 0.3, -TY - 0.2, TY + 0.2, z, z + 0.5)
mbox(carved, TX0 + 0.2, TX1 - 0.2, -TY - 0.3, TY + 0.3, 44.4, 45.0)
parapet(carved, TX0 + 0.2, TX1 - 0.2, -TY - 0.3, TY + 0.3, 45.0)
for x in (TX0 + 0.5, TX1 - 0.5):
    for y in (-TY, TY):
        turret(carved, x, y, 0.9, 47.5, 4.0)
for x in (TX0 + 2.7, TX1 - 2.7):
    GLASS.append(W(x, -TY, 32.0, 1.9, 6.0, (0, -1), 'pointed'))
    GLASS.append(W(x, -TY, 25.0, 1.6, 4.6, (0, -1), 'pointed'))
for y in (-2.4, 2.4):
    GLASS.append(W(TX0 + 0.5, y, 32.0, 1.9, 6.0, (-1, 0), 'pointed'))
    GLASS.append(W(TX0 + 0.5, y, 25.0, 1.6, 4.6, (-1, 0), 'pointed'))
# buttresses, their pinnacles and flying buttresses; the windows between
BX = [AX0 + 3.2 + 6.0 * i for i in range(9)]
BX = [x for x in BX if not (TX0 - 1.0 < x < TX1 + 1.0)]
for s in (-1, 1):
    for x in BX + [AX1 - 0.6]:
        y0, y1 = sorted((s * AW, s * (AW + 1.4)))
        mbox(ab, x - 0.6, x + 0.6, y0, y1, 0.0, AH + 0.8)
        pin(carved, x, s * (AW + 0.7), AH + 0.8, 1.0, 3.4)
        sec = [(s * (AW + 0.2), AH + 0.5), (s * NW, NH - 4.6), (s * NW, NH - 2.9), (s * (AW + 0.2), AH + 2.4)]
        add_prism(ab, [ab.verts.new(P(x - 0.35, y, z)) for y, z in sec], [ab.verts.new(P(x + 0.35, y, z)) for y, z in sec])
        pin(carved, x, s * (NW + 0.3), NH, 0.8, 3.0)
for a, b in zip(BX, BX[1:]):
    if b - a > 7.0:
        continue
    xm = (a + b) / 2
    GLASS.append(W(xm, -AW - 0.02, 2.4, 3.6, 8.2, (0, -1), 'pointed'))
    GLASS.append(W(xm, -NW - 0.02, AH + 1.6, 3.8, 7.6, (0, -1), 'pointed'))
GLASS.append(W((TX0 + TX1) / 2, -TRW, 4.0, 5.6, 15.0, (0, -1), 'pointed'))   # the south transept's window
for z in (2.4, AH + 1.6):
    GLASS.append(W(TX0, -14.0, z, 2.6, 7.6 if z > 5 else 8.2, (-1, 0), 'pointed'))
# the west front: its great window, door, gable and turrets
gab = [(-NW, NH), (NW, NH), (0.0, NH + 4.6)]
add_prism(ab, [ab.verts.new(P(AX0 - 0.3, y, z)) for y, z in gab], [ab.verts.new(P(AX0 + 0.8, y, z)) for y, z in gab])
merlons(carved, AX0 + 0.1, -AW + 0.4, AX0 + 0.1, -NW - 0.4, AH)
merlons(carved, AX0 + 0.1, NW + 0.4, AX0 + 0.1, AW - 0.4, AH)
for s in (-1, 1):
    turret(carved, AX0 + 0.2, s * (NW + 0.7), 1.3, 30.0, 5.5)
    turret(carved, AX0 + 0.2, s * (AW - 0.2), 0.9, AH + 3.0, 3.2)
    turret(carved, AX1, s * (NW + 0.3), 1.0, NH + 3.0, 3.4)
    GLASS.append(W(AX0, s * 8.0, 3.0, 3.0, 7.4, (-1, 0), 'pointed'))
GLASS.append(W(AX0 - 0.3, 0.0, 7.6, 7.2, 13.8, (-1, 0), 'pointed'))
WINS.append(W(AX0 - 0.3, 0.0, 0.0, 2.8, 5.0, (-1, 0), 'pointed'))
finish('abbey', ab, M['bath'], smooth_sides=False)

# ------------------------------------------------------------------ the Royal Crescent on its lawn
CCX, CCY, CR, DEP, CH = -46.0, 22.0, 30.0, 10.0, 14.6
A0, A1, NSEG = math.radians(34.0), math.radians(146.0), 30
lawn = [Q(CCX + 28.0 * math.cos(a), CCY + 28.0 * math.sin(a)) for a in [math.radians(14 + 152 * i / 30) for i in range(31)]]
lawn += [Q(CCX - 33.0, CCY - 16.0), Q(CCX + 33.0, CCY - 16.0)]
slab('crescentLawn', M['lawn'], lawn, Z0, Z0 + 0.12 * S, margin=0.01)
cres, ccarv, croof = bmesh.new(), bmesh.new(), bmesh.new()


def arcp(r, a, z):
    return P(CCX + r * math.cos(a), CCY + r * math.sin(a), z)


def sector(bm, r0, r1, a0, a1, z0, z1):
    sec = [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]
    add_prism(bm, [bm.verts.new(arcp(r, a0, z)) for r, z in sec], [bm.verts.new(arcp(r, a1, z)) for r, z in sec])


for i in range(NSEG):
    a0, a1 = A0 + (A1 - A0) * i / NSEG, A0 + (A1 - A0) * (i + 1) / NSEG
    sector(cres, CR, CR + DEP, a0, a1, 0.0, CH)
    sector(ccarv, CR - 0.3, CR + 0.05, a0, a1, 0.0, 4.0)                 # the rusticated ground floor
    sector(ccarv, CR - 0.7, CR + 0.05, a0, a1, 13.2, 14.4)               # the entablature
    sector(ccarv, CR - 0.45, CR - 0.15, a0, a1, 14.4, 15.4)              # the balustrade
    rf = [(CR + 0.4, CH), (CR + DEP - 0.4, CH), (CR + DEP * 0.5, CH + 3.8)]
    add_prism(croof, [croof.verts.new(arcp(r, a0, z)) for r, z in rf], [croof.verts.new(arcp(r, a1, z)) for r, z in rf])
    if i % 2 == 0:                                                       # the party walls' chimneys
        bmesh.ops.create_cube(croof, size=1.0, matrix=Matrix.Translation(arcp(CR + DEP * 0.5, a0, CH + 4.4)) @ Matrix.Rotation(a0, 4, 'Z') @ Matrix.Diagonal((3.2 * S, 1.0 * S, 3.2 * S, 1)))
NCOL = 40
for i in range(NCOL + 1):
    a = A0 + (A1 - A0) * (i + 0.5) / (NCOL + 1)
    bmesh.ops.create_cone(ccarv, cap_ends=True, segments=10, radius1=0.38 * S, radius2=0.34 * S, depth=9.2 * S, matrix=Matrix.Translation(arcp(CR - 0.4, a, 4.0 + 4.6)))
    bmesh.ops.create_cube(ccarv, size=1.0, matrix=Matrix.Translation(arcp(CR - 0.4, a, 13.0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((1.0 * S, 1.0 * S, 0.4 * S, 1)))
    if i < NCOL:
        b = A0 + (A1 - A0) * (i + 1.0) / (NCOL + 1)
        q = arcp(CR - 0.02, b, 0.0)
        nrm = (-math.cos(b), -math.sin(b))
        for z, h in ((1.0, 2.2), (5.0, 2.8), (9.6, 2.2)):
            SASH.append((q.x, q.y, Z0 + z * S, 1.15 * S, h * S, nrm, 'rect'))
finish('crescent', cres, M['georgian0'], smooth_sides=False)
finish('crescentCarving', ccarv, M['carved'], smooth_sides=False)
finish('crescentRoofs', croof, M['slate'], smooth_sides=False)

# ------------------------------------------------------------------ Georgian terraces round about
houses = [bmesh.new() for _ in range(3)]


def terrace(x0, x1, y0, y1, along_x):
    L = (x1 - x0) if along_x else (y1 - y0)
    n = max(1, round(L / 6.4))
    h = rng.choice((11.5, 12.5, 13.5))
    for i in range(n):
        a = (x0 if along_x else y0) + L * i / n
        b = a + L / n
        k = rng.randrange(3)
        if along_x:
            mbox(houses[k], a, b, y0, y1, 0.0, h)
        else:
            mbox(houses[k], x0, x1, a, b, 0.0, h)
        m = (a + b) / 2
        for z, wh in ((0.9, 2.2), (4.6, 2.4), (8.3, 2.0)):
            for d in (-1.4, 1.4):
                if along_x:
                    SASH.append(W(m + d, y0, z, 1.0, wh, (0, -1), 'rect'))
                else:
                    SASH.append(W(x0, m + d, z, 1.0, wh, (-1, 0), 'rect'))
        if i > 0:
            if along_x:
                mbox(slate, a - 0.6, a + 0.6, (y0 + y1) / 2 - 1.6, (y0 + y1) / 2 + 1.6, h, h + 5.0)
            else:
                mbox(slate, (x0 + x1) / 2 - 1.6, (x0 + x1) / 2 + 1.6, a - 0.6, a + 0.6, h, h + 5.0)
    (roof_x if along_x else roof_y)(slate, x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, h, 3.4)


def rows_x(x0, x1, ys):
    for y0 in ys:
        a, b = x0, x1
        while b - a > 12.0 and not all(inside(x, y, 3.0) for x in (a, b) for y in (y0, y0 + 13.0)):
            if not all(inside(a, y, 3.0) for y in (y0, y0 + 13.0)):
                a += 3.2
            if not all(inside(b, y, 3.0) for y in (y0, y0 + 13.0)):
                b -= 3.2
        if b - a > 12.0:
            terrace(a, b, y0, y0 + 13.0, True)


def rows_y(y0, y1, xs):
    for x0 in xs:
        a, b = y0, y1
        while b - a > 12.0 and not all(inside(x, y, 3.0) for y in (a, b) for x in (x0, x0 + 13.0)):
            if not all(inside(x, a, 3.0) for x in (x0, x0 + 13.0)):
                a += 3.2
            if not all(inside(x, b, 3.0) for x in (x0, x0 + 13.0)):
                b -= 3.2
        if b - a > 12.0:
            terrace(x0, x0 + 13.0, a, b, False)


rows_x(22.0, 92.0, (-96.0, -74.0))          # south of the Abbey
rows_y(-50.0, 40.0, (76.0, 94.0))           # east of it
rows_y(-74.0, -12.0, (-74.0,))              # west of the Baths
rows_x(0.0, 70.0, (24.0, 46.0, 68.0))       # north of it
for k in range(3):
    finish(f'terraces{k}', houses[k], M[f'georgian{k}'], smooth_sides=False)

finish('bathStone', bath, M['bath'], smooth_sides=False)
finish('carving', carved, M['carved'], smooth_sides=False)
finish('leadRoofs', lead, M['lead'], smooth_sides=False)
finish('slateRoofs', slate, M['slate'], smooth_sides=False)
windows('openings', M['dark'], WINS, depth=0.005)
windows('abbeyWindows', M['abbeyGlass'], GLASS, depth=0.005)
windows('arches', M['shade'], ARCH, depth=0.005)
glazed('sashes', SASH, M['white'], depth=0.004, bars=False)

# ------------------------------------------------------------------ trees, visitors
for k, (x, y) in enumerate(((-72.0, 8.0), (-63.0, 6.0), (-29.0, 6.0), (-20.0, 9.0), (-6.0, -66.0), (6.0, -62.0), (-52.0, -66.0), (2.0, 6.0), (-34.0, -72.0), (-20.0, -74.0))):
    if inside(x, y, 6.0):
        q = P(x, y, 0.0)
        tree(f'tree{k}', q.x, q.y, rng.uniform(9.0, 12.0) * S, 4.4 * S, 'leaf' if k % 2 else 'leafDark', z=Z0)
for k, (x, y, z, rot, shirt) in enumerate(((-35.0, -51.5, 0.55, 0.4, 'red'), (-30.0, -51.0, 0.55, 2.4, 'white'), (-20.0, -32.0, 0.55, 1.6, 'blue'),
                                           (-41.5, -40.0, 0.55, 4.6, 'yellow'), (-26.0, -54.6, TZ, 1.2, 'green'), (-43.5, -30.0, TZ, 3.0, 'denim'),
                                           (4.0, -10.0, 0.0, 0.5, 'red'), (7.0, -4.0, 0.0, 2.8, 'white'), (2.0, 4.0, 0.0, 4.0, 'blue'), (9.0, -18.0, 0.0, 1.0, 'yellow'),
                                           (-50.0, 16.0, 0.12, 1.4, 'red'), (-40.0, 20.0, 0.12, 3.6, 'white'), (-14.0, -64.0, 0.0, 0.3, 'green'), (20.0, -30.0, 0.0, 2.2, 'denim'))):
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('bath')

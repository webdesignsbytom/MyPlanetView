# The Dancing House in the high-quality look (hq.py), laid out in metres: Gehry and Milunić's "Fred and
# Ginger" on Prague's Rašín embankment, at the corner of Resslova street: Ginger, the glass tower
# pinched at the waist and flaring out above, leaning on Fred and standing on her curved concrete
# legs; Fred, the round plastered tower beside her, his square windows set in rows that wave up and
# down between wavy mouldings, and the twisted steel "Medusa" on his roof; the building's flat front
# going on with its wavy windows, and the nineteenth-century houses on either side; the pavements, the
# road with its tram tracks and a red and cream tram, the granite quay with trees along it, and the
# Vltava below; visitors.
# Run: blender -b --factory-startup -P dancing-house.py -- dancing-house-1024.png 1024 dancing-house.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1996)
S = 0.032                       # scene units per metre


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


M['quay'] = ashlar('quayGranite', '#b8b2a7', '#938d82', '#aca69b', 1.4, 0.7)
M['plaster'] = material('dancingPlaster', '#d8d0bf', 0.8, vary='#cdc4b3', vary_scale=10, bump=0.08, bump_scale=200)
M['concrete'] = material('legConcrete', '#bdb7ad', 0.85, vary='#b2aca2', vary_scale=10, bump=0.2, bump_scale=300)
M['trim'] = material('frameWhite', '#efeae0', 0.6)
M['asphalt'] = material('asphalt', '#5b5e62', 0.9, vary='#53565a', vary_scale=8, bump=0.15, bump_scale=400)
M['cream'] = material('houseCream', '#e6d4a8', 0.8, vary='#dccb9f', vary_scale=10, bump=0.05, bump_scale=200)
M['rose'] = material('houseRose', '#d9b4a0', 0.8, vary='#cfaa96', vary_scale=10, bump=0.05, bump_scale=200)
M['tramRed'] = material('tramRed', '#c0322a', 0.45, coat=0.4)
M['tramCream'] = material('tramCream', '#efe4c8', 0.5, coat=0.3)
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 5.0, -4.0                # the plan's middle
RC = (PLINTH_R - 0.006) / S
ZL = 3.0                          # the street's height above the river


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


# ------------------------------------------------------------------ the river, the quay and the streets: one piece with the base, out to the rim
QY = -24.0


def street(px, py):
    """What lies at the plan's (px, py): 0 the Vltava, 2 paving, 3 asphalt; and its height (metres)."""
    if py < QY:
        return 0, 0.6
    if py < -21.0:
        return 2, ZL + 0.15                         # the walk along the quay
    if py < -7.0 or -26.0 < px < -17.0:
        return 3, ZL + 0.08                         # the embankment road and Resslova
    return 2, ZL + 0.15                             # the pavements


def street_pick(z, nz, x, y):
    if nz < 0.5:
        return 1                                    # the quay's wall
    return street(x / S - XO, y / S - YO)[0]


ground_tile(lambda x, y: Z0 - G + street(x / S - XO, y / S - YO)[1] * S, [M['water'], M['quay'], M['paving'], M['asphalt']], street_pick, rings=420, segs=1100)
rails = bmesh.new()
for yc in (-16.5, -11.5):
    for d in (-0.72, 0.72):
        half = math.sqrt((RC - 0.8) ** 2 - (yc + d + YO) ** 2)
        mbox(rails, -half - XO, half - XO, yc + d - 0.05, yc + d + 0.05, ZL + 0.08, ZL + 0.14)
finish('tramRails', rails, M['steel'], smooth_sides=False)
parapet = bmesh.new()
half = math.sqrt((RC - 0.8) ** 2 - (QY + 0.3 + YO) ** 2)
mbox(parapet, -half - XO, half - XO, QY, QY + 0.6, ZL, ZL + 0.95)
finish('quayParapet', parapet, M['quay'], smooth_sides=False)
wall = bmesh.new()                                  # the quay's granite face down into the river, over the ground's step
half = math.sqrt((RC - 0.3) ** 2 - (QY - 0.35 + YO) ** 2)
mbox(wall, -half - XO, half - XO, QY - 0.35, QY + 0.1, 0.35, ZL + 0.18)
finish('quayWall', wall, M['quay'], smooth_sides=False)

# ------------------------------------------------------------------ Ginger: the glass tower
GX, GY, GRX, GRY = -8.5, 6.8, 6.6, 6.0
LEGS = 3.6
SHAPE = ((LEGS, 1.0), (6.5, 0.9), (9.5, 0.8), (12.0, 0.74), (14.5, 0.8), (17.5, 0.93), (20.5, 1.03), (23.5, 1.08), (24.5, 1.08))
SEG = 40


def ginger_ring(z, f, grow=0.0):
    lean = 1.9 * (z - LEGS) / (24.5 - LEGS)
    return [P(GX + lean + (GRX * f + grow) * math.cos(2 * math.pi * k / SEG), GY + (GRY * f + grow) * math.sin(2 * math.pi * k / SEG), ZL + z) for k in range(SEG)]


loft('ginger', M['glass'], [ginger_ring(z, f) for z, f in SHAPE], smooth=True)
for z in [LEGS + 0.05] + [LEGS + 2.95 * k for k in range(1, 8)] + [24.45]:       # the floors' frames
    f = next(f0 + (f1 - f0) * (z - z0) / (z1 - z0) for (z0, f0), (z1, f1) in zip(SHAPE, SHAPE[1:]) if z0 <= z <= z1)
    ring = ginger_ring(z, f, 0.08)
    tube(f'gingerFloor{int(z * 10)}', M['steel'], [tuple(p) for p in ring + ring[:1]], 0.13 * S)
for k in range(0, SEG, 3):                                            # the mullions
    pts = []
    for z, f in SHAPE:
        lean = 1.9 * (z - LEGS) / (24.5 - LEGS)
        a = 2 * math.pi * k / SEG
        pts.append(tuple(P(GX + lean + (GRX * f + 0.06) * math.cos(a), GY + (GRY * f + 0.06) * math.sin(a), ZL + z)))
    tube(f'gingerMullion{k}', M['steel'], pts, 0.07 * S)
cylinder('gingerLobby', M['glass'], 3.8 * S, LEGS * S, P(GX + 0.6, GY + 1.0, ZL), segs=32)
cylinder('gingerRoof', M['concrete'], 4.0 * S, 0.5 * S, P(GX + 1.9, GY, ZL + 24.5), segs=32)
for k, (a, bend) in enumerate(((-2.2, 0.8), (-1.4, -0.6), (-0.5, 0.5), (2.6, -0.5))):     # her curved concrete legs
    x0, y0 = GX + 5.4 * math.cos(a), GY + 4.9 * math.sin(a)
    pts = [tuple(P(x0 + bend * math.sin(math.pi * t) + 0.6 * t * math.cos(a), y0 + 0.6 * t * math.sin(a), ZL + LEGS * t)) for t in [i / 8 for i in range(9)]]
    tube(f'gingerLeg{k}', M['concrete'], pts, 0.42 * S, resolution=3)

# ------------------------------------------------------------------ Fred: the round tower, its wavy windows and the Medusa
FX, FY, FR = 3.0, 6.6, 6.0
lathe('fred', M['plaster'], [(r * S, q * S) for r, q in ((0.0, 0.0), (FR - 0.4, 0.0), (FR - 0.4, 3.4), (FR, 3.8), (FR, 19.0), (FR + 0.3, 21.5), (FR + 0.5, 23.2), (FR + 0.8, 23.4), (FR + 0.8, 24.0), (0.0, 24.0))], P(FX, FY, ZL), segs=48)
glass = []
WAVE = lambda u, k: 0.55 * math.sin(u * 1.9 + k * 1.3)
for k in range(7):
    zb = 4.4 + 2.75 * k
    for i in range(9):
        a = math.radians(-172 + 21.5 * i)
        glass.append(W(FX + FR * math.cos(a), FY + FR * math.sin(a), ZL + zb + WAVE(a * 1.6, k), 1.25, 1.35, (math.cos(a), math.sin(a)), 'rect'))
    pts = []
    for i in range(37):
        a = math.radians(-182 + 5.0 * i)
        pts.append(tuple(P(FX + (FR + 0.15) * math.cos(a), FY + (FR + 0.15) * math.sin(a), ZL + zb - 0.55 + WAVE(a * 1.6, k) * 0.8)))
    tube(f'fredMoulding{k}', M['trim'], pts, 0.16 * S)
mc = P(FX, FY, ZL + 24.0)
tube('medusaRing', M['steel'], [tuple(mc + Vector((4.6 * S * math.cos(2 * math.pi * k / 48), 4.6 * S * math.sin(2 * math.pi * k / 48), 0.2 * S))) for k in range(49)], 0.14 * S)
for j in range(22):                                                   # the Medusa: twisted steel tubes in a dome
    a0 = 2 * math.pi * j / 22
    pts = []
    for i in range(15):
        t = i / 14
        r = (4.6 * (1 + 0.35 * math.sin(math.pi * t)) * (1 - t) + 0.25)
        a = a0 + 1.7 * t
        pts.append(tuple(mc + Vector((r * S * math.cos(a), r * S * math.sin(a), (0.2 + 6.2 * t ** 0.85) * S))))
    tube(f'medusa{j}', M['steel'], pts, 0.12 * S)

# ------------------------------------------------------------------ the rest of the building: its flat front and the block behind
body = bmesh.new()
mbox(body, FX + 3.0, 19.0, 0.0, 14.0, ZL, ZL + 22.6)
mbox(body, FX + 3.0, 19.3, -0.3, 14.0, ZL + 22.6, ZL + 23.2)
mbox(body, -15.0, 19.0, 12.0, 21.0, ZL, ZL + 22.0)
mbox(body, -15.3, 19.3, 11.7, 21.3, ZL + 22.0, ZL + 22.6)
finish('dancingBlock', body, M['plaster'], smooth_sides=False)
for k in range(7):
    zb = 4.4 + 2.75 * k
    for x in (10.6, 13.4, 16.2):
        glass.append(W(x, 0.0, ZL + zb + WAVE(x * 0.35, k + 2), 1.3, 1.35, (0, -1), 'rect'))
    tube(f'frontMoulding{k}', M['trim'], [tuple(P(x, -0.15, ZL + zb - 0.55 + WAVE(x * 0.35, k + 2) * 0.8)) for x in [FX + 4.0 + 0.5 * i for i in range(30)]], 0.16 * S)
    for y in (14.0, 17.0, 19.6):
        glass.append(W(-15.0, y, ZL + zb, 1.2, 1.4, (-1, 0), 'rect'))
glazed('dancingWindows', glass, M['trim'], bars=False)
windows('dancingDoors', M['glass'], [W(12.0, 0.0, ZL, 5.0, 3.0, (0, -1), 'rect')], depth=0.008)

# ------------------------------------------------------------------ the nineteenth-century neighbours
for name, mat, x0, x1, h in (('rightHouse', M['cream'], 19.2, 31.0, 21.0), ('leftHouse', M['rose'], -40.0, -28.0, 20.0)):
    bm = bmesh.new()
    mbox(bm, x0, x1, 0.0, 14.0, ZL, ZL + h)
    mbox(bm, x0 - 0.3, x1 + 0.3, -0.5, 14.3, ZL + h - 0.6, ZL + h)     # the cornice
    mbox(bm, x0, x1, -0.25, 0.0, ZL, ZL + 3.8)                         # the ground floor's rusticated base
    finish(name, bm, mat, smooth_sides=False)
    rf = bmesh.new()
    prof = [(-0.5, ZL + h), (14.3, ZL + h), (11.0, ZL + h + 5.0), (2.8, ZL + h + 5.0)]
    add_prism(rf, [rf.verts.new(P(x0 - 0.3, y, z)) for y, z in prof], [rf.verts.new(P(x1 + 0.3, y, z)) for y, z in prof])
    finish(name + 'Roof', rf, M['slate'], smooth_sides=False)
    specs = [W(x, 0.0, ZL + z, 1.3, 2.2, (0, -1), 'rect') for x in [x0 + 1.8 + (x1 - x0 - 3.6) * i / 3 for i in range(4)] for z in (4.8, 8.4, 12.0, 15.6)]
    specs += [W((x0 + x1) / 2 + d, 1.3, ZL + h + 1.2, 1.1, 1.6, (0, -1), 'rect') for d in (-3.0, 3.0)]
    glazed(name + 'Windows', specs, M['trim'])
    windows(name + 'Door', M['door'], [W((x0 + x1) / 2, 0.0, ZL, 1.8, 3.0, (0, -1), 'round')], depth=0.008)
lw = [W(-28.0, y, ZL + z, 1.2, 2.2, (1, 0), 'rect') for y in (3.0, 7.0, 11.0) for z in (4.8, 8.4, 12.0, 15.6)]
glazed('leftHouseSide', lw, M['trim'])

# ------------------------------------------------------------------ a tram, trees along the quay, visitors
TX0, TX1, TYC = 9.0, 24.0, -16.5
tram = bmesh.new()
mbox(tram, TX0, TX1, TYC - 1.25, TYC + 1.25, ZL + 0.5, ZL + 2.0)
finish('tramLower', tram, M['tramRed'], smooth_sides=False)
tram = bmesh.new()
mbox(tram, TX0, TX1, TYC - 1.25, TYC + 1.25, ZL + 2.0, ZL + 3.3)
finish('tramUpper', tram, M['tramCream'], smooth_sides=False)
tram = bmesh.new()
mbox(tram, TX0 + 0.3, TX1 - 0.3, TYC - 1.1, TYC + 1.1, ZL + 3.3, ZL + 3.6)
mbox(tram, TX0 + 5.5, TX0 + 7.5, TYC - 0.4, TYC + 0.4, ZL + 3.6, ZL + 4.6)
finish('tramRoof', tram, M['tramRed'], smooth_sides=False)
windows('tramWindows', M['glass'], [W(x, TYC - 1.25, ZL + 2.1, 1.3, 1.0, (0, -1), 'rect') for x in [TX0 + 1.4 + 1.6 * i for i in range(8)]], depth=0.006)
tube('tramPole', M['iron'], [tuple(P(TX0 + 6.5, TYC, ZL + 4.6)), tuple(P(TX0 + 11.0, TYC, ZL + 6.6))], 0.06 * S)
for k, x in enumerate((-36.0, -27.0, 26.0, 33.0)):
    if math.hypot(x + XO, -22.5 + YO) < RC - 4.0:
        q = P(x, -22.5, ZL + 0.15)
        tree(f'quayTree{k}', q.x, q.y, h=8.5 * S, r=3.0 * S, z=q.z)
for k, (x, y, rot, shirt) in enumerate(((-12.0, -3.0, 0.2, 'red'), (-10.5, -4.5, 2.6, 'blue'), (-3.0, -2.5, 1.0, 'white'), (6.0, -4.0, 0.3, 'yellow'),
                                        (-18.0, -22.5, 1.4, 'green'), (-7.0, -22.0, 1.7, 'white'), (2.0, -22.8, 0.0, 'denim'), (-16.0, 4.0, 1.6, 'red'),
                                        (-27.0, 8.0, 3.0, 'yellow'), (22.0, -3.0, 0.8, 'blue'))):
    q = P(x, y, ZL + 0.15)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(13.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('dancing-house')

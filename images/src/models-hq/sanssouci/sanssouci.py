# Sanssouci in the high-quality look (hq.py), laid out in metres (drawn a little closer together, to
# fit): Frederick the Great's summer palace on its vineyard hill at Potsdam: the six terraces, each
# wall curving gently round towards the garden, glazed niches for the figs and vines trained between
# them, little clipped yews along the lawns; the great stairway climbing the middle in six flights; on
# top, the long single storey in yellow, its tall windows between pilasters, the balustrade set with
# vases, the oval hall in the middle under its green copper dome and lantern, and the green trellis
# pavilions at the ends; at the foot the Great Fountain's round basin and its jet, the gravel walks,
# lawns and the park's trees, and visitors.
# Run: blender -b --factory-startup -P sanssouci.py -- sanssouci-1024.png 1024 sanssouci.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1747)
S = 0.018                       # scene units per metre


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


M['wallStone'] = ashlar('terraceWall', '#e6dcc6', '#c9bda4', '#dcd1b8', 1.4, 0.6)
M['yellow'] = material('sanssouciYellow', '#e8c065', 0.75, vary='#deb55c', vary_scale=10, bump=0.05, bump_scale=160)
M['trim'] = material('trimWhite', '#f1ece0', 0.7, vary='#e6e0d2', vary_scale=10)
M['herm'] = material('pilasterSandstone', '#dbc49c', 0.8, vary='#cfb890', vary_scale=12, bump=0.3, bump_scale=300)
M['trellis'] = material('trellisGreen', '#5e8e5c', 0.7, vary='#527f50', vary_scale=20, bump=0.6, bump_scale=600)
M['vine'] = material('trainedVine', '#4f7f3a', 0.85, vary='#5f8f45', vary_scale=60, bump=0.8, bump_scale=500)
M['yew'] = material('clippedYew', '#2f5a33', 0.85, vary='#2a5230', vary_scale=20, bump=0.4, bump_scale=200)
M['spray'] = material('fountainSpray', '#eef5f8', 0.25)
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, -4.0                # the plan's middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def W(x, y, z, w, h, normal, shape):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def solid(bm, poly, z0, z1):
    """A solid from a plan outline (x, y in metres) between two heights."""
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in poly], [bm.verts.new(P(x, y, z1)) for x, y in poly])


def cone(bm, x, y, z, r, h, segs=10):
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r * S, radius2=0.0, depth=h * S, matrix=Matrix.Translation(P(x, y, z + h / 2)))


# ------------------------------------------------------------------ the six terraces
N, H, T = 6, 3.3, 7.5            # terraces, each wall's height and each lawn's depth
HALF, BOW = 58.0, 5.0            # half their width, and how far their ends come forward
XS = [-HALF + 2 * HALF * i / 48 for i in range(49)]


def front(k, x):
    """Where terrace k's wall stands: its middle furthest back, its ends curving forward."""
    return T * k - BOW * (x / HALF) ** 2


def slope(x):
    return -2 * BOW * x / HALF ** 2


YP0 = front(N - 1, 0.0) + 10.0                                       # the palace's garden front
ZT = N * H                                                            # the hilltop
lawns, walls = bmesh.new(), bmesh.new()
for k in range(N):
    if k < N - 1:
        back = [(x, front(k + 1, x)) for x in reversed(XS)]
    else:
        back = [(HALF, YP0 + 4.0), (52.0, YP0 + 19.0), (-52.0, YP0 + 19.0), (-HALF, YP0 + 4.0)]
    solid(lawns, [(x, front(k, x)) for x in XS] + back, 0.0, (k + 1) * H)
    for xa, xb in ((-HALF, -4.6), (4.6, HALF)):                       # the wall, parted for the stairs
        xs = [x for x in XS if xa <= x <= xb]
        xs = sorted(set([xa, xb] + xs))
        solid(walls, [(x, front(k, x) - 0.4) for x in xs] + [(x, front(k, x) + 0.4) for x in reversed(xs)], k * H - 0.5, (k + 1) * H + 0.35)
finish('terraceLawns', lawns, M['lawn'], smooth_sides=False)
finish('terraceWalls', walls, M['wallStone'], smooth_sides=False)
niches, vines = [], []
yews = bmesh.new()
for k in range(N):
    x = -HALF + 2.2
    while x < HALF - 2.0:
        if abs(x) > 6.5:
            y = front(k, x) - 0.4
            nrm = Vector((slope(x), -1.0, 0.0)).normalized()
            niches.append(W(x, y, k * H + 0.35, 1.5, 2.5, (nrm.x, nrm.y), 'round'))
            if x + 1.65 < HALF - 1.0 and abs(x + 1.65) > 6.5:
                vines.append(W(x + 1.65, y, k * H + 0.2, 1.3, 2.8, (nrm.x, nrm.y), 'rect'))
        x += 3.3
    for x in [-HALF + 4.0 + 6.6 * i for i in range(18)]:
        if abs(x) > 7.0:
            cone(yews, x, front(k, x) + 1.6, (k + 1) * H, 0.75, 2.6)
glazed('niches', niches, M['trim'])
windows('vines', M['vine'], vines, depth=0.008)
finish('yews', yews, M['yew'], smooth_sides=False)

# ------------------------------------------------------------------ the great stairway
L, NS = 5.4, 11
steps, cheeks = bmesh.new(), bmesh.new()
for k in range(N):
    y1 = front(k, 0.0)
    y0 = y1 - L
    for i in range(NS):
        mbox(steps, -4.0, 4.0, y0 + i * L / NS, y1, k * H, k * H + (i + 1) * H / NS)
    for s in (-1, 1):
        a, b = sorted((s * 4.0, s * 4.6))
        add_prism(cheeks, [cheeks.verts.new(P(a, y, z)) for y, z in ((y0 - 0.4, k * H), (y1, k * H), (y1, (k + 1) * H + 0.9), (y0 - 0.4, k * H + 0.9))],
                  [cheeks.verts.new(P(b, y, z)) for y, z in ((y0 - 0.4, k * H), (y1, k * H), (y1, (k + 1) * H + 0.9), (y0 - 0.4, k * H + 0.9))])
finish('stairs', steps, M['trim'], smooth_sides=False)
finish('stairCheeks', cheeks, M['wallStone'], smooth_sides=False)

# ------------------------------------------------------------------ the palace
PX, PD, PH = 48.0, 14.0, 8.6
body, trim, herms, roof = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
mbox(body, -PX, PX, YP0, YP0 + PD, ZT, ZT + PH)
mbox(trim, -PX - 0.35, PX + 0.35, YP0 - 0.35, YP0 + PD + 0.35, ZT + PH, ZT + PH + 0.7)            # the cornice
mbox(trim, -PX, PX, YP0 - 0.2, YP0 + 0.5, ZT + PH + 0.7, ZT + PH + 1.7)                            # the balustrade
mbox(trim, -PX - 0.2, PX + 0.2, YP0 - 0.4, YP0 + PD + 0.4, ZT - 0.6, ZT + 0.5)                    # the plinth
v0 = [roof.verts.new(P(x, y, ZT + PH + 0.7)) for x, y in ((-PX + 0.6, YP0 + 0.9), (PX - 0.6, YP0 + 0.9), (PX - 0.6, YP0 + PD - 0.2), (-PX + 0.6, YP0 + PD - 0.2))]
v1 = [roof.verts.new(P(x, y, ZT + PH + 4.6)) for x, y in ((-PX + 5.0, YP0 + 6.0), (PX - 5.0, YP0 + 6.0), (PX - 5.0, YP0 + 6.6), (-PX + 5.0, YP0 + 6.6))]
add_prism(roof, v0, v1)
finish('palaceRoof', roof, M['slate'], smooth_sides=False)
glass = []
for i in range(22):
    x = -PX + 2.3 + i * (2 * PX - 4.6) / 21
    if abs(x) < 9.8:
        continue
    glass.append(W(x, YP0, ZT + 0.7, 2.2, 5.8, (0, -1), 'round'))
    for xh in (x - 2.15, x + 2.15):
        if abs(xh) > 9.6 and abs(xh) < PX - 0.3:
            mbox(herms, xh - 0.45, xh + 0.45, YP0 - 0.45, YP0, ZT + 0.5, ZT + PH)
finish('palace', body, M['yellow'], smooth_sides=False)
finish('palaceTrim', trim, M['trim'], smooth_sides=False)
finish('pilasters', herms, M['herm'], smooth_sides=False)
oc = P(0.0, YP0 + 1.5, ZT)
RX, RY = 8.6, 7.4
lathe('ovalHall', M['yellow'], [(0.0, 0.0), (RX * S, 0.0), (RX * S, PH * S), (0.0, PH * S)], oc, segs=48, sy=RY / RX)
lathe('ovalCornice', M['trim'], [(0.0, PH * S), ((RX + 0.4) * S, PH * S), ((RX + 0.4) * S, (PH + 0.8) * S), ((RX - 0.3) * S, (PH + 2.2) * S), (0.0, (PH + 2.2) * S)], oc, segs=48, sy=RY / RX)
lathe('dome', M['copperGreen'], [(r * S, q * S) for r, q in ((RX - 0.4, PH + 2.2), (RX - 0.8, PH + 3.6), (RX - 2.2, PH + 5.6), (RX - 4.6, PH + 7.2), (1.6, PH + 7.8), (0.0, PH + 7.9))], oc, segs=48, smooth=True, sy=RY / RX)
lathe('lantern', M['copperGreen'], [(r * S, q * S) for r, q in ((0.0, PH + 7.7), (1.2, PH + 7.7), (1.2, PH + 9.4), (1.5, PH + 9.6), (0.9, PH + 10.6), (0.25, PH + 11.0), (0.0, PH + 11.6))], oc, segs=16, smooth=True)
for a in (-0.95, -0.55, -0.2, 0.2, 0.55, 0.95):
    th = -math.pi / 2 + a
    glass.append(W(RX * math.cos(th), YP0 + 1.5 + RY * math.sin(th), ZT + 0.7, 2.2, 5.8, (math.cos(th) * RY, math.sin(th) * RX), 'round'))
glazed('palaceWindows', glass, M['trim'])
for i in range(25):                                                   # the vases on the balustrade
    x = -PX + 1.0 + i * (2 * PX - 2.0) / 24
    if abs(x) < 9.5:
        continue
    lathe(f'vase{i}', M['trim'], [(r * S, q * S) for r, q in ((0.0, 0.0), (0.35, 0.0), (0.2, 0.25), (0.45, 0.7), (0.4, 1.05), (0.22, 1.2), (0.3, 1.35), (0.0, 1.35))], P(x, YP0 + 0.15, ZT + PH + 1.7), segs=12, smooth=True)
for s in (-1, 1):                                                     # the trellis pavilions at the ends
    pc = P(s * 53.5, YP0 + 7.0, ZT)
    lathe(f'trellisPavilion{s}', M['trellis'], [(r * S, q * S) for r, q in ((0.0, 0.0), (5.2, 0.0), (5.2, 6.4), (5.6, 6.6), (5.0, 8.2), (3.6, 10.0), (1.6, 11.2), (0.0, 11.4))], pc, segs=32, smooth=True)
    lathe(f'trellisSun{s}', M['gold'], [(0.0, 0.0), (0.5 * S, 0.0), (0.7 * S, 0.6 * S), (0.0, 1.4 * S)], pc + Vector((0, 0, 11.3 * S)), segs=12, smooth=True)

# ------------------------------------------------------------------ the Great Fountain, the walks and the park
FY, FR = -38.0, 12.5
fc = P(0.0, FY, 0.0)
walks = bmesh.new()
mbox(walks, -4.0, 4.0, FY + FR + 4.0, -L, 0.0, 0.11)                   # higher than the walks it crosses, never level with them
for y0, y1 in ((FY - 2.5, FY + 2.5),):
    half = math.sqrt((RC - 2.0) ** 2 - (max(abs(y0 + YO), abs(y1 + YO))) ** 2)
    mbox(walks, -half - XO, -FR - 4.0, y0, y1, 0.0, 0.11)
    mbox(walks, FR + 4.0, half - XO, y0, y1, 0.0, 0.11)
mbox(walks, -4.0, 4.0, -RC - YO + 3.0, FY - FR - 4.0, 0.0, 0.11)
mbox(walks, -HALF, HALF, -BOW - 6.0, -BOW - 2.0, 0.0, 0.08)               # the walk along the terraces' foot
finish('walks', walks, M['gravel'], smooth_sides=False)
annulus('fountainWalk', M['gravel'], (FR + 5.0) * S, (FR + 0.6) * S, Z0, Z0 + 0.08 * S, segs=96, center=(fc.x, fc.y))
lathe('fountainRim', M['trim'], [(r * S, q * S) for r, q in ((0.0, 0.0), (FR + 0.7, 0.0), (FR + 0.7, 0.7), (FR, 0.7), (FR, 0.2), (0.0, 0.2))], fc, segs=96)
cylinder('fountainWater', M['water'], FR * S, 0.5 * S, fc, segs=96)
lathe('fountainJet', M['spray'], [(r * S, q * S) for r, q in ((0.0, 0.0), (1.6, 0.0), (0.9, 1.5), (0.45, 6.0), (0.3, 11.0), (0.6, 12.4), (0.0, 13.2))], fc, segs=16, smooth=True)
spots = []
KEEP = ((-HALF - 3.0, HALF + 3.0, FY - FR - 6.0, YP0 + 20.0), (-FR - 6.0, FR + 6.0, FY - FR - 6.0, FY + FR + 6.0), (-FR - 14.0, FR + 14.0, -RC, 0.0), (-RC, RC, FY - 3.5, FY + 3.5))
for _ in range(6000):
    if len(spots) >= 30:
        break
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if math.hypot(x + XO, y + YO) > RC - 7.0 or any(x0 < x < x1 and y0 < y < y1 for x0, x1, y0, y1 in KEEP):
        continue
    if all(math.hypot(x - a, y - b) > 9.0 for a, b in spots):
        spots.append((x, y))
for k, (x, y) in enumerate(spots):
    q = P(x, y, 0.0)
    tree(f'tree{k}', q.x, q.y, h=rng.uniform(13.0, 17.0) * S, r=rng.uniform(4.0, 5.2) * S, mat='leafDark' if k % 3 == 0 else 'leaf')
for k, (x, y, z, rot, shirt) in enumerate(((0.0, -20.0, 0.0, 0.0, 'red'), (2.0, -24.0, 0.0, 0.3, 'blue'), (-2.5, -4.0, 0.3, 0.1, 'white'), (1.5, T * 2 - 2.0, 2 * H, 2.9, 'yellow'),
                                          (-1.0, T * 4 - 1.5, 4 * H, 0.2, 'green'), (20.0, T * 5 + 4.0, 6 * H, 1.4, 'white'), (-14.0, T * 5 + 5.0, 6 * H, 2.0, 'red'),
                                          (16.0, FY - 15.0, 0.0, 1.0, 'denim'), (-17.0, FY + 15.0, 0.0, 2.2, 'blue'), (-30.0, -8.0, 0.0, 0.6, 'yellow'), (30.0, -9.0, 0.0, 2.6, 'white'))):
    q = P(x, y, z + 0.08)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(-17.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('sanssouci')

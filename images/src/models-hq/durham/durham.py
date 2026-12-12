# Durham in the high-quality look (hq.py), laid out in metres: the Norman cathedral on its wooded
# peninsula above the River Wear, its great central tower with its corner turrets, the two west towers
# over the Galilee Chapel on the gorge's edge, the long nave and choir with their aisles, clerestory and
# lead roofs, the south transept and the Chapel of the Nine Altars at the east end; the castle's
# octagonal keep on its mound behind; the wooded banks of the gorge, the river looping below, the
# three arches of Prebends Bridge, rowing boats, and walkers.
# Run: blender -b --factory-startup -P durham.py -- durham-1024.png 1024 durham.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2341)
S = 0.0145                      # scene units per metre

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

M['stone'] = ashlar('durhamStone', '#b8a47f', '#a5916e', '#c4b18c', 1.3, 0.55)
M['keepStone'] = ashlar('keepStone', '#bdae8c', '#aa9a7a', '#c8ba98', 1.3, 0.55)
M['bridgeStone'] = ashlar('prebendsStone', '#c1ad88', '#a8946f', '#ccb995', 1.4, 0.6)
M['leadRoof'] = banded(material('durhamLeadX', '#8e9598', 0.5, vary='#848b8e', vary_scale=10, metallic=0.25), 'X', 18.0)
M['leadRoofY'] = banded(material('durhamLeadY', '#8e9598', 0.5, vary='#848b8e', vary_scale=10, metallic=0.25), 'Y', 18.0)
M['leadFlat'] = material('durhamLeadFlat', '#8a9194', 0.55, vary='#80878a', vary_scale=10, metallic=0.2)
M['dark'] = material('openingDark', '#2c2a2a', 0.85)
M['lawn2'] = material('closeLawn', '#76a64b', 0.9, vary='#6a9a43', vary_scale=30, bump=0.3, bump_scale=600)
M['meadow'] = material('wearMeadow', '#82ad52', 0.92, vary='#76a149', vary_scale=25, bump=0.35, bump_scale=600)
M['bank'] = material('gorgeEarth', '#6e7a3e', 0.95, vary='#5f6b35', vary_scale=40, bump=0.4, bump_scale=500)
M['wear'] = material('riverWear', '#45706d', 0.08, vary='#4e7b76', vary_scale=6, bump=0.05, bump_scale=60, coat=0.8)
M['path'] = material('riversidePath', '#cdbd9c', 0.95, vary='#bfae8c', vary_scale=60, bump=0.3, bump_scale=700)
M['wood2'] = material('gorgeWood', '#3f6b31', 0.8, vary='#4c7a39', vary_scale=40, bump=0.45, bump_scale=300)
M['wood3'] = material('gorgeWoodLight', '#577f38', 0.8, vary='#638b40', vary_scale=40, bump=0.45, bump_scale=300)
M['hull'] = material('boatHull', '#e9e4d6', 0.4)
M['hull2'] = material('boatHullBlue', '#2f5d8a', 0.45)
bpy.data.objects['turf'].data.materials[0] = M['meadow']
BEFORE = set(bpy.data.objects)
ZB = 22.0                                       # the peninsula's top, above the river
Z0 = G + 0.004
XO, YO = 0.0, 0.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y, z):
    """A point on the peninsula's top."""
    return P(x, y, ZB + z)


def qbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Q((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def qprism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(Q(x, y, z0)) for x, y in pts], [bm.verts.new(Q(x, y, z1)) for x, y in pts])


def gable(bm, x0, x1, y0, y1, z0, rise, along, over=0.35):
    """A pitched roof over the rectangle, its ridge `rise` above z0, running along x or y."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    if along == 'x':
        ym = (y0 + y1) / 2
        f = [Q(xa, ya, z0), Q(xa, yb, z0), Q(xa, ym, z0 + rise)]
        b = [Q(xb, ya, z0), Q(xb, yb, z0), Q(xb, ym, z0 + rise)]
    else:
        xm = (x0 + x1) / 2
        f = [Q(xa, ya, z0), Q(xb, ya, z0), Q(xm, ya, z0 + rise)]
        b = [Q(xa, yb, z0), Q(xb, yb, z0), Q(xm, yb, z0 + rise)]
    add_prism(bm, [bm.verts.new(p) for p in f], [bm.verts.new(p) for p in b])


def lean_to(bm, x0, x1, y_out, y_in, z_out, z_in, over=0.35):
    """An aisle's roof, sloping from the main wall (y_in) down to the aisle's outer wall (y_out)."""
    s = 1 if y_out > y_in else -1
    yo = y_out + s * over
    f = [Q(x0 - 0.05, yo, z_out - 0.25), Q(x0 - 0.05, y_in, z_out - 0.25), Q(x0 - 0.05, y_in, z_in), Q(x0 - 0.05, yo, z_out)]
    b = [Q(x1 + 0.05, yo, z_out - 0.25), Q(x1 + 0.05, y_in, z_out - 0.25), Q(x1 + 0.05, y_in, z_in), Q(x1 + 0.05, yo, z_out)]
    add_prism(bm, [bm.verts.new(p) for p in f], [bm.verts.new(p) for p in b])


def crenels(bm, x0, y0, x1, y1, z, t=0.6, h=1.15, w=1.0, gap=0.85):
    """A battlemented parapet's merlons along a line (already set just inside the wall's face)."""
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int((L + gap) // (w + gap)))
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    for i in range(n):
        c = (L - (n * w + (n - 1) * gap)) / 2 + w / 2 + i * (w + gap)
        mx, my = x0 + ux * c, y0 + uy * c
        pts = [(mx - ux * w / 2 - nx * t / 2, my - uy * w / 2 - ny * t / 2), (mx + ux * w / 2 - nx * t / 2, my + uy * w / 2 - ny * t / 2),
               (mx + ux * w / 2 + nx * t / 2, my + uy * w / 2 + ny * t / 2), (mx - ux * w / 2 + nx * t / 2, my - uy * w / 2 + ny * t / 2)]
        qprism(bm, pts, z, z + h)


def octagon(cx, cy, r, phase=math.pi / 8):
    return [(cx + r * math.cos(phase + math.pi / 4 * k), cy + r * math.sin(phase + math.pi / 4 * k)) for k in range(8)]


def turret(bm, caps, cx, cy, r, z0, z1, cap):
    """An octagonal corner turret with its little spirelet."""
    qprism(bm, octagon(cx, cy, r), z0, z1)
    qprism(bm, octagon(cx, cy, r * 1.12), z1, z1 + 0.5)
    bmesh.ops.create_cone(caps, cap_ends=True, cap_tris=False, segments=8, radius1=r * 1.05 * S, radius2=0.0, depth=cap * S,
                          matrix=Matrix.Translation(Q(cx, cy, z1 + 0.5 + cap / 2)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))


SPEC = []


def win(x, y, z, w, h, n, shape='round'):
    q = Q(x, y, z)
    SPEC.append((q.x, q.y, q.z, w * S, h * S, n, shape))


# ------------------------------------------------------------------ the cathedral
body = bmesh.new()
roofs_x, roofs_y, flat, caps = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
HN, HA = 22.0, 12.0                             # the main walls' and the aisles' height
# the Galilee Chapel on the gorge's edge
qbox(body, -70.0, -61.8, -14.0, 14.0, -0.3, 9.0)
qbox(flat, -69.9, -61.9, -13.9, 13.9, 9.0, 9.35)
crenels(body, -69.7, -13.7, -69.7, 13.7, 9.0)
crenels(body, -69.7, -13.7, -62.2, -13.7, 9.0)
for y in (-9.5, -3.5, 3.5, 9.5):
    win(-70.0, y, 2.2, 1.5, 4.2, (-1, 0))
for x in (-67.5, -64.5):
    win(x, -14.0, 2.2, 1.5, 4.2, (0, -1))
# the two west towers
for y0, y1 in ((-16.0, -5.0), (5.0, 16.0)):
    qbox(body, -62.0, -51.0, y0, y1, -0.3, 44.0)
    for z in (22.0, 31.0):
        qbox(body, -62.3, -50.7, y0 - 0.3, y1 + 0.3, z, z + 0.6)
    qbox(flat, -61.6, -51.4, y0 + 0.4, y1 - 0.4, 44.0, 44.4)
    for (cx, cy) in ((-62.0, y0), (-51.0, y0), (-62.0, y1), (-51.0, y1)):
        turret(body, caps, cx, cy, 1.05, 34.0, 46.5, 3.2)
    crenels(body, -61.7, y0 + 1.4, -61.7, y1 - 1.4, 44.0)
    crenels(body, -60.6, y0 + 0.3, -52.4, y0 + 0.3, 44.0)
    crenels(body, -60.6, y1 - 0.3, -52.4, y1 - 0.3, 44.0)
    ym = (y0 + y1) / 2
    for dy in (-2.0, 2.0):                      # the belfry's paired lancets, and the blind arcade under them
        win(-62.0, ym + dy, 33.0, 1.4, 8.5, (-1, 0), 'pointed')
        win(-62.0, ym + dy, 24.0, 1.2, 5.0, (-1, 0), 'round')
    for dx in (-2.0, 2.0):
        if y0 < 0:
            win(-56.5 + dx, -16.0, 33.0, 1.4, 8.5, (0, -1), 'pointed')
            win(-56.5 + dx, -16.0, 24.0, 1.2, 5.0, (0, -1), 'round')
    for z in (12.5,):
        if y0 < 0:
            win(-56.5, -16.0, z, 1.5, 4.5, (0, -1), 'round')
        win(-62.0, ym, z, 1.5, 4.5, (-1, 0), 'round')
# the nave and choir: the main vessel, its aisles, their roofs
for x0, x1 in ((-61.6, -4.6), (7.6, 50.4)):
    qbox(body, x0, x1, -7.5, 7.5, -0.3, HN)
    gable(roofs_x, x0, x1, -7.5, 7.5, HN, 7.0, 'x', over=0.1)
for x0, x1 in ((-51.0, -4.6), (7.6, 50.4)):
    qbox(body, x0, x1, -15.0, -7.4, -0.3, HA)
    qbox(body, x0, x1, 7.4, 15.0, -0.3, HA)
    lean_to(flat, x0, x1, -15.0, -7.45, HA, HA + 3.2)
    lean_to(flat, x0, x1, 15.0, 7.45, HA, HA + 3.2)
    crenels(body, x0 + 0.4, -14.7, x1 - 0.4, -14.7, HA)
    crenels(body, x0 + 0.4, -7.2, x1 - 0.4, -7.2, HN)
    n = round((x1 - x0) / 6.6)
    bay = (x1 - x0) / n
    for k in range(n + 1):                      # the flat Norman buttresses
        xb = x0 + k * bay
        xb = min(max(xb, x0 + 0.8), x1 - 0.8)
        qbox(body, xb - 0.7, xb + 0.7, -15.6, -14.9, -0.3, HA - 0.6)
    for k in range(n):
        xc = x0 + (k + 0.5) * bay
        win(xc, -15.0, 3.8, 1.9, 5.8, (0, -1))
        win(xc, -7.5, 15.8, 1.7, 4.8, (0, -1))
# the west front between the towers: its great window over the Galilee
win(-61.6, 0.0, 10.5, 4.8, 10.5, (-1, 0), 'pointed')
# the transepts
qbox(body, -5.0, 8.0, -30.0, 30.0, -0.3, HN + 0.6)
gable(roofs_y, -5.0, 8.0, -30.0, 30.0, HN + 0.6, 7.0, 'y', over=0.1)
crenels(body, -4.7, -29.4, -4.7, -15.6, HN + 0.6)
crenels(body, 7.7, -29.4, 7.7, -15.6, HN + 0.6)
for cx in (-5.0, 8.0):
    turret(body, caps, cx, -30.0, 1.3, -0.3, HN + 4.5, 3.5)
win(1.5, -30.0, 6.0, 4.6, 13.5, (0, -1), 'pointed')
for x in (-2.0, 5.0):
    win(x, -30.0, 1.2, 1.3, 3.6, (0, -1))
for y in (-26.0, -20.0):
    win(-5.0, y, 4.0, 1.6, 5.0, (-1, 0))
    win(-5.0, y, 14.0, 1.6, 5.0, (-1, 0))
# the crossing tower
TZ = 64.5
qbox(body, -5.5, 8.5, -7.0, 7.0, -0.3, TZ)
qbox(body, -5.8, 8.8, -7.3, 7.3, 43.6, 44.5)
qbox(body, -5.8, 8.8, -7.3, 7.3, 29.0, 29.6)
qbox(flat, -5.2, 8.2, -6.7, 6.7, TZ, TZ + 0.4)
for cx, cy in ((-5.5, -7.0), (8.5, -7.0), (-5.5, 7.0), (8.5, 7.0)):
    turret(body, caps, cx, cy, 1.35, HN + 0.6, TZ + 2.0, 3.6)
crenels(body, -3.9, -6.7, 6.9, -6.7, TZ, h=1.3)
crenels(body, -5.2, -5.4, -5.2, 5.4, TZ, h=1.3)
for d in (-2.3, 2.3):
    win(1.5 + d, -7.0, 31.5, 1.9, 11.0, (0, -1), 'pointed')
    win(-5.5, d, 31.5, 1.9, 11.0, (-1, 0), 'pointed')
    for e in (-0.95, 0.95):
        win(1.5 + d + e, -7.0, 47.5, 1.25, 14.0, (0, -1), 'pointed')
        win(-5.5, d + e, 47.5, 1.25, 14.0, (-1, 0), 'pointed')
# the Chapel of the Nine Altars at the east end
qbox(body, 50.0, 58.0, -25.0, 25.0, -0.3, 24.0)
gable(roofs_y, 50.0, 58.0, -25.0, 25.0, 24.0, 6.5, 'y', over=0.1)
for cx in (50.0, 58.0):
    turret(body, caps, cx, -25.0, 1.25, -0.3, 28.5, 3.4)
for x in (52.2, 54.0, 55.8):
    win(x, -25.0, 4.0, 1.3, 13.0, (0, -1), 'pointed')
for y in (-21.0, -18.0):
    win(50.0, y, 4.0, 1.3, 13.0, (-1, 0), 'pointed')
finish('cathedral', body, M['stone'], smooth_sides=False)
finish('roofsX', roofs_x, M['leadRoof'], smooth_sides=False)
finish('roofsY', roofs_y, M['leadRoofY'], smooth_sides=False)
finish('leadFlats', flat, M['leadFlat'], smooth_sides=False)
finish('pinnacles', caps, M['leadFlat'], smooth_sides=False)

# ------------------------------------------------------------------ the castle keep on its mound
KX, KY = -60.0, 50.0
lathe('motte', M['lawn2'], [(15.0 * S, 0.0), (12.0 * S, 3.5 * S), (9.2 * S, 6.6 * S), (0.0, 7.0 * S)], Q(KX, KY, -0.5), segs=40, smooth=True)
keep = bmesh.new()
qprism(keep, octagon(KX, KY, 8.2), 6.0, 22.5)
qprism(keep, octagon(KX, KY, 8.5), 22.5, 23.1)
for k in range(8):
    a0 = math.pi / 8 + math.pi / 4 * k
    a1 = a0 + math.pi / 4
    p0 = (KX + 8.0 * math.cos(a0), KY + 8.0 * math.sin(a0))
    p1 = (KX + 8.0 * math.cos(a1), KY + 8.0 * math.sin(a1))
    crenels(keep, p0[0], p0[1], p1[0], p1[1], 23.1, t=0.6, h=1.2, w=0.9, gap=0.8)
    mx, my = (p0[0] + p1[0]) / 2 * 1.0, (p0[1] + p1[1]) / 2
    nrm = (math.cos(a0 + math.pi / 8), math.sin(a0 + math.pi / 8))
    if nrm[0] * -0.375 + nrm[1] * -0.927 > -0.2:
        for z in (11.0, 17.0):
            win(KX + 7.6 * nrm[0], KY + 7.6 * nrm[1], z, 1.2, 2.4, nrm, 'round')
qprism(keep, octagon(KX + 5.8, KY - 5.8, 2.0), 6.0, 26.0)
finish('keep', keep, M['keepStone'], smooth_sides=False)
kc = bmesh.new()
qprism(kc, octagon(KX, KY, 7.6), 22.6, 22.9)
bmesh.ops.create_cone(kc, cap_ends=True, cap_tris=False, segments=8, radius1=2.2 * S, radius2=0.0, depth=2.8 * S,
                      matrix=Matrix.Translation(Q(KX + 5.8, KY - 5.8, 27.4)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
finish('keepRoof', kc, M['leadFlat'], smooth_sides=False)

# ------------------------------------------------------------------ the ground: peninsula, gorge, river, banks
FX0, FX1, FY0 = -70.0, 62.0, -30.0              # the peninsula's top runs round this, 10 metres out
D_TOP, D_FOOT, D_FAR, D_BANK = 10.0, 24.0, 46.0, 55.0
BANK = 8.0


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def dist(u, v):
    dx = max(FX0 - u, 0.0, u - FX1)
    dy = max(FY0 - v, 0.0)
    return math.hypot(dx, dy)


def wobble(u, v):
    return 1.2 * math.sin(u * 0.11 + v * 0.07) + 0.8 * math.sin(u * 0.05 - v * 0.13 + 1.3)


def ground_m(u, v):
    d = dist(u, v) + wobble(u, v) * 0.5
    if d < D_TOP:
        h = ZB
    elif d < D_FOOT:
        t = (d - D_TOP) / (D_FOOT - D_TOP)
        h = 0.4 + (ZB - 0.4) * (1.0 - t ** 1.35) * (1.0 - 0.15 * math.sin(t * math.pi))
    elif d < D_FAR:
        h = 0.4
    else:
        h = 0.4 + BANK * sst(D_FAR, D_BANK, d)
    r = math.hypot(u, v)
    return 0.4 + (h - 0.4) * (1.0 - sst(RC - 9.0, RC - 0.6, r))


def ground(x, y):
    return ground_m(x / S - XO, y / S - YO) * S


def pick(z, nz, x, y):
    u, v = x / S - XO, y / S - YO
    d = dist(u, v) + wobble(u, v) * 0.5
    if z / S < 0.55 and D_FOOT - 1.0 < d < D_FAR + 1.0:
        return 2
    if d < D_TOP + 0.3 and z / S > ZB - 0.3:
        return 0
    if D_FAR + 2.0 < d < D_FAR + 4.6 and math.hypot(u, v) < RC - 6:
        return 3
    if d < D_FAR:
        return 1
    return 4


terrain('ground', ground, [M['lawn2'], M['bank'], M['wear'], M['path'], M['meadow']], pick, rings=150, segs=360)
# paths on the peninsula's top, round the cathedral
slab('closePath', M['path'], [((x + XO) * S, (y + YO) * S) for x, y in ((-72.0, -36.0), (64.0, -36.0), (64.0, -33.0), (-72.0, -33.0))], G + ZB * S + 0.0005, G + ZB * S + 0.0035, margin=0.04)

# ------------------------------------------------------------------ Prebends Bridge
BX0, BX1 = -43.0, -37.0
BY_IN, BY_OUT, DECK = -47.0, -86.5, 9.5
br = bmesh.new()


def bbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


HC, AR, SPR = 3.7, 2.9, 1.4
centres = [-58.0, -65.4, -72.8]
for yc in centres:
    pts = arch_outline(HC, AR, SPR, DECK - SPR)
    add_prism(br, [br.verts.new(P(BX0, yc + u, z)) for u, z in pts], [br.verts.new(P(BX1, yc + u, z)) for u, z in pts])
for yp in (-61.7, -69.1):                       # the piers and their cutwaters
    bbox(br, BX0, BX1, yp - 0.8, yp + 0.8, -0.2, SPR)
    for xs, xe in ((BX0, BX0 - 1.6), (BX1, BX1 + 1.6)):
        add_prism(br, [br.verts.new(P(xs, yp - 0.8, -0.2)), br.verts.new(P(xs, yp + 0.8, -0.2)), br.verts.new(P(xe, yp, -0.2))],
                  [br.verts.new(P(xs, yp - 0.8, 4.6)), br.verts.new(P(xs, yp + 0.8, 4.6)), br.verts.new(P(xe + (xs - xe) * 0.6, yp, 4.6))])
bbox(br, BX0, BX1, centres[0] + HC, BY_IN, 0.0, DECK)
bbox(br, BX0, BX1, BY_OUT, centres[-1] - HC, 0.0, DECK)
for x0, x1 in ((BX0 - 0.15, BX0 + 0.45), (BX1 - 0.45, BX1 + 0.15)):
    bbox(br, x0, x1, BY_OUT, BY_IN, DECK, DECK + 1.1)
bbox(br, BX0 - 0.25, BX1 + 0.25, BY_OUT, BY_IN, DECK - 0.6, DECK - 0.05)
finish('prebendsBridge', br, M['bridgeStone'], smooth_sides=False)
dk = bmesh.new()
bbox(dk, BX0 + 0.45, BX1 - 0.45, BY_OUT, BY_IN, DECK, DECK + 0.08)
finish('bridgeDeck', dk, M['path'], smooth_sides=False)

# ------------------------------------------------------------------ the woods on the gorge, the trees on the banks
crowns, crowns2 = [], []
tries = 0
while len(crowns) < 230 and tries < 20000:
    tries += 1
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, 40.0)
    d = dist(u, v)
    if not (D_TOP + 0.5 < d < D_FOOT - 1.5):
        continue
    rad = rng.uniform(3.2, 4.6)
    if math.hypot(u, v) + rad > RC - 2.0:
        continue
    if BX0 - 5.0 < u < BX1 + 5.0 and v < -43.0:
        continue
    z = ground_m(u, v) + rad * 0.9 + rng.uniform(1.0, 3.0)
    q = P(u, v, z)
    (crowns if rng.random() < 0.7 else crowns2).append(((q.x, q.y, q.z), rad * S, rng.uniform(0.78, 0.95)))
for k in range(26):                             # along the plateau's edge, by the cathedral close
    u = rng.uniform(-72.0, 64.0)
    v = rng.uniform(-40.0, -37.0)
    if -50.0 < u < -30.0:
        continue
    rad = rng.uniform(3.0, 4.0)
    q = P(u, v, ZB + 4.0 + rad * 0.8)
    crowns2.append(((q.x, q.y, q.z), rad * S, 0.85))
tries = 0
n_far = 0
while n_far < 60 and tries < 20000:            # the far bank, only at the sides, to keep the river in view
    tries += 1
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, 20.0)
    d = dist(u, v)
    if d < D_BANK - 1.0:
        continue
    if -48.0 < u < 30.0:
        continue
    rad = rng.uniform(3.2, 4.4)
    if math.hypot(u, v) + rad > RC - 2.5:
        continue
    q = P(u, v, ground_m(u, v) + rad * 0.9 + rng.uniform(1.5, 3.0))
    crowns.append(((q.x, q.y, q.z), rad * S, rng.uniform(0.8, 0.95)))
    n_far += 1
blob_cloud('gorgeWoods', M['wood2'], crowns, subdivisions=2)
blob_cloud('gorgeWoodsLight', M['wood3'], crowns2, subdivisions=2)
for i, (u, v) in enumerate(((-26.0, -92.0), (-6.0, -94.0), (14.0, -93.0), (-62.0, 10.0))):
    if math.hypot(u, v) > RC - 6:
        continue
    q = P(u, v, ground_m(u, v))
    tree(f'bankTree{i}', q.x, q.y, h=8.0 * S, r=3.2 * S, z=q.z - 0.004)
back = []
for k in range(40):                             # Palace Green's and the Bailey's trees, behind
    u, v = rng.uniform(-40.0, 66.0), rng.uniform(32.0, 90.0)
    rad = rng.uniform(3.2, 4.4)
    if math.hypot(u, v) + rad > RC - 9.5 or (u < 0 and v < 45) or (18.0 < u < 64.0 and 40.0 < v < 54.0):
        continue
    q = P(u, v, ZB + 3.5 + rad * 0.8)
    back.append(((q.x, q.y, q.z), rad * S, 0.85))
blob_cloud('backTrees', M['wood3'], back, subdivisions=2)
# the Bailey's houses, behind the choir
houses, hroofs = bmesh.new(), bmesh.new()
HW_ = [material(f'baileyHouse{i}', c, 0.85, vary=v, vary_scale=20, bump=0.15, bump_scale=300) for i, (c, v) in
       enumerate((('#e6dcc6', '#dcd0b8'), ('#b5654a', '#a65a41'), ('#d9c9a4', '#cdbc95')))]
hb = [bmesh.new() for _ in HW_]
hspec = []
x = 20.0
k = 0
while x < 62.0:
    w = rng.uniform(6.0, 8.5)
    h = rng.uniform(9.0, 12.5)
    qbox(hb[k % 3], x, x + w - 0.15, 42.0, 51.0, -0.3, h)
    gable(hroofs, x, x + w - 0.15, 42.0, 51.0, h, 4.0, 'x', over=0.25)
    for fl in (1.5, 5.0, 8.4):
        if fl + 2.0 < h:
            for t in (0.3, 0.7):
                q = Q(x + w * t, 42.0, fl)
                hspec.append((q.x, q.y, q.z, 1.1 * S, 1.8 * S, (0, -1), 'rect'))
    x += w
    k += 1
for i, bm_ in enumerate(hb):
    finish(f'baileyHouses{i}', bm_, HW_[i], smooth_sides=False)
finish('baileyRoofs', hroofs, material('baileySlate', '#5e6064', 0.6, vary='#56585c', vary_scale=20, bump=0.2, bump_scale=300), smooth_sides=False)
windows('baileyWindows', M['dark'], hspec, depth=0.005)

# ------------------------------------------------------------------ boats and walkers
for i, (u, v, a, mat) in enumerate(((-12.0, -63.0, 0.05, 'hull'), (22.0, -68.0, -0.06, 'hull2'), (-60.0, -66.0, 0.3, 'hull'))):
    q = P(u, v, 0.4)
    m = Matrix.Translation(q) @ Matrix.Rotation(a, 4, 'Z')
    lathe(f'boat{i}', M[mat], [(0.0, 0.0), (0.6 * S, 0.1 * S), (0.75 * S, 0.45 * S), (0.0, 0.5 * S)], (0, 0, 0), segs=16, sx=8.0, sy=1.0, matrix=m)
    for k in (-3.0, -1.0, 1.0, 3.0):
        qq = m @ Vector((k * S, 0.0, 0.45 * S))
        person(f'rower{i}{k}', qq.x, qq.y, a, rng.choice(['red', 'white', 'blue', 'yellow']), scale=1.4 * S / 0.075, z=qq.z)
for i, (u, v, z, rot, shirt) in enumerate(((-40.5, -55.0, DECK + 0.1, 1.6, 'red'), (-39.0, -76.0, DECK + 0.1, 4.7, 'blue'), (-20.0, -96.0 + 47.0, None, 0.4, 'white'),
                                           (10.0, -79.0, None, 3.1, 'yellow'), (14.0, -79.5, None, 0.2, 'green'), (-62.0, -79.0, None, 1.9, 'denim'),
                                           (-30.0, -34.5, ZB + 0.2, 0.1, 'blue'), (20.0, -34.5, ZB + 0.2, 3.2, 'red'))):
    zz = z if z is not None else ground_m(u, v)
    if zz < 0.5:
        continue
    q = P(u, v, zz)
    person(f'walker{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

windows('openings', M['dark'], SPEC, depth=0.005)

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('durham')

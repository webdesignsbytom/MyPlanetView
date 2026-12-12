# The Porta Nigra in the high-quality look (hq.py), laid out in metres: Trier's Roman city gate of great
# sandstone blocks laid without mortar, blackened almost black with age; its two gateways on either
# side opening into the courtyard between the towers; the storeys of arched windows between engaged
# half-columns, each storey ringed by its cornice; the towers' half-round fronts on the field side; the
# west tower standing four storeys high and the east one stopping at three, with the Romanesque apse
# the gate kept from its centuries as a church; on its paved square with plane trees, and visitors.
# Run: blender -b --factory-startup -P porta-nigra.py -- porta-nigra-1024.png 1024 porta-nigra.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(180)
S = 0.048                       # scene units per metre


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


M['nigra'] = ashlar('nigraBlocks', '#655a51', '#52483f', '#4f4640', 1.6, 0.62)
M['top'] = material('nigraTop', '#5a524b', 0.9, vary='#6b6158', vary_scale=30, bump=0.5, bump_scale=300)
M['band'] = material('nigraBand', '#6b6159', 0.85, vary='#564d47', vary_scale=40, bump=0.4, bump_scale=300)
M['gallery'] = material('galleryDark', '#2e2723', 0.9)
M['apseRoof'] = material('apseSlate', '#4d535a', 0.6, vary='#41474d', vary_scale=40, bump=0.2, bump_scale=200)
M['setts'] = masonry('trierSetts', '#b9ad9a', '#8e8270', scale=240, rough=0.85, vary='#aa9d89')
M['plane'] = material('planeTree', '#5f8a3c', 0.7, vary='#6f9a46', vary_scale=60, bump=0.4, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['setts']
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, -2.0              # the plan's middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def disc_sector(bm, cx, cy, r, z0, z1, a0, a1, n, smooth=True):
    """A solid slice of a cylinder from angle a0 to a1, closed along its chord; its round face smooth."""
    pts = [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    lo = [bm.verts.new(P(x, y, z0)) for x, y in pts]
    hi = [bm.verts.new(P(x, y, z1)) for x, y in pts]
    bm.faces.new(lo)
    bm.faces.new(list(reversed(hi)))
    m = len(pts)
    for k in range(m):
        j = (k + 1) % m
        f = bm.faces.new((lo[j], lo[k], hi[k], hi[j]))
        f.smooth = smooth and k < m - 1


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(1, n + 1)]


def loop_band(bm, pts, z0, z1, out, inn):
    """A cornice round a closed outline (anticlockwise), standing out `out` and sunk `inn` into the wall."""
    n = len(pts)
    rows = []
    for i in range(n):
        (ax, ay), (bx, by), (cx_, cy_) = pts[i - 1], pts[i], pts[(i + 1) % n]
        e1 = Vector((bx - ax, by - ay)).normalized()
        e2 = Vector((cx_ - bx, cy_ - by)).normalized()
        n1, n2 = Vector((e1.y, -e1.x)), Vector((e2.y, -e2.x))
        m = (n1 + n2).normalized()
        m = m / max(0.35, m.dot(n1))
        rows.append([bm.verts.new(P(bx - m.x * inn, by - m.y * inn, z0)), bm.verts.new(P(bx + m.x * out, by + m.y * out, z0)),
                     bm.verts.new(P(bx + m.x * out, by + m.y * out, z1)), bm.verts.new(P(bx - m.x * inn, by - m.y * inn, z1))])
    for i in range(n):
        j = (i + 1) % n
        for k in range(4):
            l = (k + 1) % 4
            bm.faces.new((rows[i][k], rows[j][k], rows[j][l], rows[i][l]))


# ------------------------------------------------------------------ the gate's mass
Z1, Z2, Z3, Z4 = 9.5, 15.9, 22.3, 28.7          # the storey lines; the west tower's top
TR = 5.75                                       # the towers' half-round fronts
WX, EX = -12.25, 12.25
mass = bmesh.new()
mbox(mass, -18.0, -6.5, -7.0, 7.0, -0.3, Z4)
mbox(mass, 6.5, 18.0, -7.0, 7.0, -0.3, Z3)
for yw0, yw1 in ((-7.0, -4.5), (4.5, 7.0)):     # the city and field walls, each with its two gateways
    for xa, xb in ((-6.5, -4.5), (-0.7, 0.7), (4.5, 6.5)):
        mbox(mass, xa, xb, yw0, yw1, -0.3, 7.5)
    mbox(mass, -6.5, 6.5, yw0, yw1, 7.5, Z3)
    for xc in (-2.6, 2.6):
        pts = arch_outline(1.9, 1.88, 5.6, 1.9)
        add_prism(mass, [mass.verts.new(P(xc + u, yw0, z)) for u, z in pts], [mass.verts.new(P(xc + u, yw1, z)) for u, z in pts])
bmesh.ops.recalc_face_normals(mass, faces=mass.faces)
for f in mass.faces:
    f.normal_update()
    f.material_index = 1 if f.normal.z > 0.9 and f.calc_center_median().z > Z0 + 20.0 * S else 0
multi('gate', mass, [M['nigra'], M['top']], smooth=False)
fronts = bmesh.new()
disc_sector(fronts, WX, 7.0, TR, -0.3, Z4, 0.0, math.pi, 72)
disc_sector(fronts, EX, 7.0, TR, -0.3, Z3, 0.0, math.pi, 72)
bmesh.ops.recalc_face_normals(fronts, faces=fronts.faces)
for f in fronts.faces:
    f.normal_update()
    f.material_index = 1 if f.normal.z > 0.9 and f.calc_center_median().z > Z0 + 20.0 * S else 0
ob = finish('towerFronts', fronts, M['nigra'], smooth_sides=False)
ob.data.materials.append(M['top'])

# the apse, its slate half-cone roof
apse = bmesh.new()
disc_sector(apse, 18.0, 0.0, 4.2, -0.3, 11.6, -math.pi / 2, math.pi / 2, 48)
finish('apse', apse, M['nigra'], smooth_sides=False)
roof = bmesh.new()
rim = [roof.verts.new(P(18.0 + 4.6 * math.cos(a), 4.6 * math.sin(a), 11.4)) for a in [-math.pi / 2 + math.pi * k / 48 for k in range(49)]]
apex = roof.verts.new(P(18.0, 0.0, 15.2))
for a, b in zip(rim, rim[1:]):
    f = roof.faces.new((a, b, apex))
    f.smooth = True
roof.faces.new(list(reversed(rim)))
roof.faces.new((rim[-1], rim[0], apex))
finish('apseRoof', roof, M['apseRoof'], smooth_sides=False)
loop = bmesh.new()
loop_band(loop, [(18.0 + 4.2 * math.cos(a), 4.2 * math.sin(a)) for a in [-math.pi / 2 + math.pi * k / 48 for k in range(49)]] + [(17.0, 4.2), (17.0, -4.2)], 6.0, 6.5, 0.25, 0.2)
finish('apseBand', loop, M['band'], smooth_sides=False)

# ------------------------------------------------------------------ cornices
ALL = [(-18.0, -7.0), (18.0, -7.0), (18.0, 7.0)] + arc(EX, 7.0, TR, 0.0, math.pi, 36) + [(-6.5, 7.0)] + arc(WX, 7.0, TR, 0.0, math.pi, 36)
WEST = [(-18.0, -7.0), (-6.5, -7.0), (-6.5, 7.0)] + arc(WX, 7.0, TR, 0.0, math.pi, 36)
bands = bmesh.new()
loop_band(bands, ALL, -0.3, 0.7, 0.35, 0.3)                       # the plinth course
for z in (Z1, Z2):
    loop_band(bands, ALL, z - 0.35, z + 0.25, 0.35, 0.3)
loop_band(bands, ALL, Z3 - 0.4, Z3 + 0.45, 0.5, 0.3)              # the top of the middle and the east tower
loop_band(bands, WEST, Z4 - 0.35, Z4 + 0.6, 0.5, 0.3)
finish('cornices', bands, M['band'], smooth_sides=False)

# ------------------------------------------------------------------ windows and half-columns
specs, cols = [], bmesh.new()


def face(x0, y0, x1, y1, n, storeys, normal, columns=True):
    """Arched windows in n bays along a straight face, with half-columns between them."""
    for zb, zt in storeys:
        for i in range(n):
            f = (i + 0.5) / n
            x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            if zb > 1.0:
                q = P(x, y, zb + 1.1)
                w = min(1.5, math.hypot(x1 - x0, y1 - y0) / n * 0.62)
                specs.append((q.x, q.y, q.z, w * S, (zt - zb - 2.2) * S, normal, 'round'))
        if columns:
            for i in range(1, n):
                f = i / n
                x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
                h = zt - zb - 0.75
                bmesh.ops.create_cone(cols, cap_ends=True, cap_tris=False, segments=14, radius1=0.3 * S, radius2=0.27 * S, depth=h * S,
                                      matrix=Matrix.Translation(P(x, y, zb + 0.35 + h / 2)))


def round_front(cx, storeys, n=7):
    for zb, zt in storeys:
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            if zb > 1.0:
                q = P(cx + TR * math.cos(a), 7.0 + TR * math.sin(a), zb + 1.1)
                specs.append((q.x, q.y, q.z, 1.5 * S, (zt - zb - 2.2) * S, (math.cos(a), math.sin(a)), 'round'))
        for i in range(1, n):
            a = math.pi * i / n
            h = zt - zb - 0.75
            bmesh.ops.create_cone(cols, cap_ends=True, cap_tris=False, segments=14, radius1=0.3 * S, radius2=0.27 * S, depth=h * S,
                                  matrix=Matrix.Translation(P(cx + TR * math.cos(a), 7.0 + TR * math.sin(a), zb + 0.35 + h / 2)))


LOW, MID, TOP, FOURTH = (0.7, Z1), (Z1, Z2), (Z2, Z3), (Z3, Z4)
face(-18.0, -7.0, -6.5, -7.0, 5, (LOW, MID, TOP, FOURTH), (0, -1))     # the city side
face(-6.5, -7.0, 6.5, -7.0, 6, (MID, TOP), (0, -1))
face(6.5, -7.0, 18.0, -7.0, 5, (LOW, MID, TOP), (0, -1))
face(-18.0, 7.0, -18.0, -7.0, 6, (LOW, MID, TOP, FOURTH), (-1, 0))     # the west side
face(18.0, -7.0, 18.0, -4.6, 1, (MID,), (1, 0), columns=False)         # the east side, round the apse
face(18.0, 4.6, 18.0, 7.0, 1, (MID,), (1, 0), columns=False)
face(18.0, -7.0, 18.0, 7.0, 6, (TOP,), (1, 0))
face(6.5, 7.0, -6.5, 7.0, 6, (MID, TOP), (0, 1))                       # the field side between the towers
face(-6.5, -7.0, -6.5, 7.0, 6, (FOURTH,), (1, 0))                      # the west tower's top storey, inside
face(-6.5, -4.5, 6.5, -4.5, 6, (MID, TOP), (0, 1), columns=False)       # round the courtyard
face(6.5, 4.5, -6.5, 4.5, 6, (MID, TOP), (0, -1), columns=False)
face(-6.5, 4.5, -6.5, -4.5, 4, (MID, TOP), (1, 0), columns=False)
face(6.5, -4.5, 6.5, 4.5, 4, (MID, TOP), (-1, 0), columns=False)
round_front(WX, (LOW, MID, TOP, FOURTH))
round_front(EX, (LOW, MID, TOP))
for k in range(5):                                                      # the apse's windows
    a = math.radians(-60.0 + 30.0 * k)
    q = P(18.0 + 4.2 * math.cos(a), 4.2 * math.sin(a), 7.4)
    specs.append((q.x, q.y, q.z, 0.9 * S, 2.6 * S, (math.cos(a), math.sin(a)), 'round'))
windows('galleries', M['gallery'], specs, depth=0.012)
finish('halfColumns', cols, M['band'])

# ------------------------------------------------------------------ plane trees and visitors
for i, (x, y, h) in enumerate(((20.0, -12.0, 13.0), (-4.0, 25.0, 12.0), (-20.0, 16.0, 12.5), (-25.0, 2.0, 11.0), (-14.0, -18.0, 12.0), (6.0, -22.0, 12.5))):
    q = P(x, y, 0.0)
    if math.hypot(q.x, q.y) < (RC - 4.0) * S:
        tree(f'plane{i}', q.x, q.y, h * S, 4.2 * S, 'plane', z=Z0)
for i, (x, y, rot, shirt) in enumerate(((-1.5, 11.0, 1.4, 'red'), (2.6, 13.5, 1.9, 'white'), (0.5, 17.0, 4.6, 'blue'), (8.0, 20.0, 0.9, 'yellow'),
                                        (24.0, 6.0, 2.2, 'green'), (22.0, -4.0, 0.3, 'denim'), (-14.0, 19.0, 3.5, 'white'), (2.6, -2.0, 4.0, 'red'))):
    q = P(x, y, 0.0)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=Z0)

R = Matrix.Rotation(math.radians(192.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('porta-nigra')

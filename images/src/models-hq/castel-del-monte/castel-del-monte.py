# Castel del Monte in the high-quality look (hq.py), laid out in metres: Frederick II's castle on its
# hilltop in Apulia, a perfect octagon of pale limestone with an octagonal tower at each of its eight
# corners, round the octagonal courtyard; the sloping plinth and the string course between its two
# floors; a lancet window on each side below and a Gothic two-light window with its little oculus above,
# framed in white marble; the portal of pink breccia with its fluted pilasters and pediment, reached
# by its double stair; the gravel terrace and path, the grassy slopes with their stone pines, and
# visitors.
# Run: blender -b --factory-startup -P castel-del-monte.py -- castel-del-monte-1024.png 1024 castel-del-monte.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1240)
S = 0.0415                      # scene units per metre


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


M['stone'] = ashlar('castelAshlar', '#dccba4', '#cdba93', '#e4d4b0', 1.35, 0.55)
M['roof'] = material('castelRoof', '#cdbb95', 0.9, vary='#bfad87', vary_scale=30, bump=0.3, bump_scale=300)
M['breccia'] = material('breccia', '#c99b85', 0.55, vary='#b5806c', vary_scale=90, bump=0.15, bump_scale=300)
M['frame'] = material('frameMarble', '#efe9dc', 0.4, vary='#e2dbcb', vary_scale=40)
M['dark'] = material('openingDark', '#2b2520', 0.9)
M['hill'] = material('murgeGrass', '#8ea255', 0.95, vary='#7f9449', vary_scale=35, bump=0.4, bump_scale=600)
M['gravel2'] = material('terraceGravel', '#d6c7a6', 0.95, vary='#c7b693', vary_scale=60, bump=0.3, bump_scale=700)
M['pine'] = material('stonePine', '#4e6c33', 0.75, vary='#5b7a3b', vary_scale=60, bump=0.45, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['hill']
BEFORE = set(bpy.data.objects)
ZB = 3.0                                        # the hilltop, above the base's edge
Z0 = G + 0.004 + ZB * S
XO, YO = 0.0, 0.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def ring_prism(bm, outer, inner, z0, z1):
    """A solid ring between two outlines of the same number of points (an octagon round a courtyard)."""
    ob_ = [bm.verts.new(P(x, y, z0)) for x, y in outer]
    ot = [bm.verts.new(P(x, y, z1)) for x, y in outer]
    ib = [bm.verts.new(P(x, y, z0)) for x, y in inner]
    it = [bm.verts.new(P(x, y, z1)) for x, y in inner]
    n = len(outer)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ob_[i], ob_[j], ot[j], ot[i]))
        bm.faces.new((ib[j], ib[i], it[i], it[j]))
        bm.faces.new((ot[i], ot[j], it[j], it[i]))
        bm.faces.new((ob_[j], ob_[i], ib[i], ib[j]))


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def loop_band(bm, pts, z0, z1, out, inn, out_top=None):
    """A course round a closed outline (anticlockwise), standing out `out` (at its top `out_top`)."""
    out_top = out if out_top is None else out_top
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
                     bm.verts.new(P(bx + m.x * out_top, by + m.y * out_top, z1)), bm.verts.new(P(bx - m.x * inn, by - m.y * inn, z1))])
    for i in range(n):
        j = (i + 1) % n
        for k in range(4):
            l = (k + 1) % 4
            bm.faces.new((rows[i][k], rows[j][k], rows[j][l], rows[i][l]))


def octagon(cx, cy, r, phase):
    return [(cx + r * math.cos(phase + math.pi / 4 * k), cy + r * math.sin(phase + math.pi / 4 * k)) for k in range(8)]


# ------------------------------------------------------------------ the castle
RO = 21.56                                      # the octagon's corners, where the towers stand
RI = RO * math.cos(math.pi / 8)                 # its sides
RT = 4.28                                       # the towers
CY = 9.666                                      # the courtyard's corners
HW, HT = 20.5, 24.5                             # the walls' and the towers' heights
PH = math.pi / 8
OUT = octagon(0.0, 0.0, RO, PH)
mass = bmesh.new()
ring_prism(mass, OUT, octagon(0.0, 0.0, CY, PH), -0.3, HW)
TOWERS = []
for k in range(8):
    a = PH + math.pi / 4 * k
    cx, cy = RO * math.cos(a), RO * math.sin(a)
    t = octagon(cx, cy, RT, a + PH)
    TOWERS.append((a, cx, cy, t))
    prism(mass, t, -0.3, HT)
finish('castle', mass, M['stone'], smooth_sides=False)
caps = bmesh.new()
ring_prism(caps, octagon(0.0, 0.0, RO + 0.05, PH), octagon(0.0, 0.0, RO - 0.55, PH), HW - 0.05, HW + 0.75)
ring_prism(caps, octagon(0.0, 0.0, CY + 0.55, PH), octagon(0.0, 0.0, CY - 0.05, PH), HW - 0.05, HW + 0.75)
for a, cx, cy, t in TOWERS:
    ring_prism(caps, octagon(cx, cy, RT + 0.06, a + PH), octagon(cx, cy, RT - 0.55, a + PH), HT - 0.05, HT + 0.8)
bands = bmesh.new()
loop_band(bands, OUT, -0.3, 1.5, 0.75, 0.3, out_top=0.05)               # the sloping plinth
loop_band(bands, OUT, 10.0, 10.55, 0.3, 0.3)                           # the string course
for a, cx, cy, t in TOWERS:
    loop_band(bands, t, -0.3, 1.6, 0.75, 0.3, out_top=0.05)
    loop_band(bands, t, 9.95, 10.6, 0.3, 0.3)
    loop_band(bands, t, HT - 0.6, HT - 0.05, 0.25, 0.3)
finish('courses', bands, M['stone'], smooth_sides=False)
finish('parapets', caps, M['roof'], smooth_sides=False)
court = bmesh.new()
prism(court, octagon(0.0, 0.0, CY - 0.02, PH), -0.3, 0.06)
finish('courtyard', court, M['roof'], smooth_sides=False)

# ------------------------------------------------------------------ windows and doors
frames, lights = [], []


def on_wall(psi, r, along, z):
    c, s_ = math.cos(psi), math.sin(psi)
    q = P(r * c - along * s_, r * s_ + along * c, z)
    return q.x, q.y, q.z


for k in range(8):
    psi = math.pi / 4 * k
    n = (math.cos(psi), math.sin(psi))
    # the two-light window above, in its marble frame, with the oculus
    frames.append((*on_wall(psi, RI, 0.0, 12.6), 2.9 * S, 4.7 * S, n, 'pointed'))
    for d in (-0.62, 0.62):
        lights.append((*on_wall(psi, RI, d, 13.0), 0.95 * S, 3.0 * S, n, 'pointed'))
    lights.append((*on_wall(psi, RI, 0.0, 16.15), 0.62 * S, 0.62 * S, n, 'round'))
    if k == 0:
        continue
    if k == 4:                                  # the courtyard's back door
        frames.append((*on_wall(psi, RI, 0.0, 0.0), 2.3 * S, 4.2 * S, n, 'pointed'))
        lights.append((*on_wall(psi, RI, 0.0, 0.05), 1.7 * S, 3.7 * S, n, 'pointed'))
    else:
        frames.append((*on_wall(psi, RI, 0.0, 4.6), 1.4 * S, 2.8 * S, n, 'pointed'))
        lights.append((*on_wall(psi, RI, 0.0, 4.9), 0.75 * S, 2.2 * S, n, 'pointed'))
    # round the courtyard
    m = (-n[0], -n[1])
    ri = CY * math.cos(math.pi / 8)
    frames.append((*on_wall(psi, ri, 0.0, 0.05), 2.0 * S, 3.6 * S, m, 'pointed'))
    lights.append((*on_wall(psi, ri, 0.0, 0.1), 1.4 * S, 3.1 * S, m, 'pointed'))
    frames.append((*on_wall(psi, ri, 0.0, 12.4), 1.7 * S, 3.4 * S, m, 'pointed'))
    lights.append((*on_wall(psi, ri, 0.0, 12.7), 1.1 * S, 2.8 * S, m, 'pointed'))
frames.append((*on_wall(0.0, CY * math.cos(math.pi / 8), 0.0, 0.05), 2.0 * S, 3.6 * S, (-1, 0), 'pointed'))
lights.append((*on_wall(0.0, CY * math.cos(math.pi / 8), 0.0, 0.1), 1.4 * S, 3.1 * S, (-1, 0), 'pointed'))
for a, cx, cy, t in TOWERS:                     # the towers' slits
    for da in (-math.pi / 4, 0.0, math.pi / 4):
        b = a + da
        r_in = RT * math.cos(math.pi / 8)
        for z in (5.5, 14.0, 20.5):
            q = P(cx + r_in * math.cos(b), cy + r_in * math.sin(b), z)
            lights.append((q.x, q.y, q.z, 0.32 * S, 1.3 * S, (math.cos(b), math.sin(b)), 'rect'))
windows('frames', M['frame'], frames, depth=0.008)
windows('openings', M['dark'], lights, depth=0.013)

# ------------------------------------------------------------------ the portal and its double stair
por = bmesh.new()
X1 = RI
prism(por, [(X1 - 0.2, -3.2), (X1 + 0.7, -3.2), (X1 + 0.7, 3.2), (X1 - 0.2, 3.2)], 1.8, 7.6)
for y in (-2.65, 2.65):
    prism(por, [(X1 + 0.7, y - 0.4), (X1 + 0.95, y - 0.4), (X1 + 0.95, y + 0.4), (X1 + 0.7, y + 0.4)], 2.0, 7.0)
    prism(por, [(X1 + 0.7, y - 0.55), (X1 + 1.1, y - 0.55), (X1 + 1.1, y + 0.55), (X1 + 0.7, y + 0.55)], 7.0, 7.6)
prism(por, [(X1 - 0.2, -3.55), (X1 + 1.15, -3.55), (X1 + 1.15, 3.55), (X1 - 0.2, 3.55)], 7.6, 8.05)
ped = [(-3.55, 8.05), (3.55, 8.05), (0.0, 9.75)]
add_prism(por, [por.verts.new(P(X1 - 0.2, y, z)) for y, z in ped], [por.verts.new(P(X1 + 1.1, y, z)) for y, z in ped])
finish('portal', por, M['breccia'], smooth_sides=False)
windows('portalDoor', M['dark'], [(*on_wall(0.0, X1 + 0.7, 0.0, 2.0), 2.3 * S, 4.4 * S, (1, 0), 'pointed')], depth=0.008)
stair = bmesh.new()
prism(stair, [(X1 - 0.1, -1.3), (X1 + 2.1, -1.3), (X1 + 2.1, 1.3), (X1 - 0.1, 1.3)], -0.3, 1.85)
for s_ in (1, -1):
    for k in range(8):
        ya, yb = s_ * (1.3 + 2.9 * k / 8), s_ * (1.3 + 2.9 * (k + 1) / 8)
        prism(stair, [(X1 - 0.1, min(ya, yb)), (X1 + 2.1, min(ya, yb)), (X1 + 2.1, max(ya, yb)), (X1 - 0.1, max(ya, yb))], -0.3, 1.85 * (8 - k) / 9)
finish('stair', stair, M['stone'], smooth_sides=False)

# ------------------------------------------------------------------ the hill, the terrace, pines, visitors
TOP = 28.5


def hill(x, y):
    u, v = x / S - XO, y / S - YO
    r = math.hypot(u, v)
    h = ZB * (1.0 - sst(TOP, RC - 0.4, r)) if r > TOP else ZB
    return h * S


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def pick(z, nz, x, y):
    u, v = x / S - XO, y / S - YO
    if math.hypot(u, v) < TOP - 0.5 or (u > 20.0 and abs(v) < 2.4):
        return 1
    return 0


terrain('hill', hill, [M['hill'], M['gravel2']], pick, rings=120, segs=320)
crowns, trunks = [], bmesh.new()
for a_deg, r, h in ((70, 31.0, 11.0), (100, 31.0, 12.5), (140, 31.0, 10.5), (165, 31.0, 12.0), (200, 31.0, 11.5), (235, 31.0, 12.0),
                    (265, 31.0, 10.0), (292, 31.0, 11.5), (48, 31.0, 9.5)):
    a = math.radians(a_deg)
    u, v = r * math.cos(a), r * math.sin(a)
    z = hill(P(u, v, 0).x, P(u, v, 0).y) / S - ZB
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=8, radius1=0.35 * S, radius2=0.2 * S, depth=h * 0.8 * S,
                          matrix=Matrix.Translation(P(u, v, z - 0.3 + h * 0.4)))
    for j in range(7):
        b = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.0, 1.6)
        q = P(u + d * math.cos(b), v + d * math.sin(b), z + h * 0.86 + rng.uniform(-0.4, 0.4))
        crowns.append(((q.x, q.y, q.z), rng.uniform(2.2, 2.8) * S, 0.42))
finish('pineTrunks', trunks, M['trunk'])
blob_cloud('pineCrowns', M['pine'], crowns, subdivisions=2)
for i, (x, y, z, rot, shirt) in enumerate(((X1 + 1.0, 0.4, 1.85, 3.1, 'red'), (X1 + 1.0, 2.6, 0.95, 4.6, 'white'), (27.0, -1.0, 0.0, 2.9, 'blue'),
                                           (30.5, 0.8, -0.6, 3.3, 'yellow'), (16.0, -20.0, 0.0, 1.4, 'green'), (-3.0, 2.0, 0.06, 0.3, 'denim'),
                                           (2.5, -1.5, 0.06, 2.5, 'white'), (24.0, 14.0, 0.0, 4.0, 'red'))):
    zz = z if z >= 0 else hill(P(x, y, 0).x, P(x, y, 0).y) / S - ZB
    q = P(x, y, zz)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(-110.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('castel-del-monte')

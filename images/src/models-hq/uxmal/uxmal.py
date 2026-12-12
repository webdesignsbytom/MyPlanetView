# Uxmal in the high-quality look (hq.py), laid out in metres (drawn closer together, to fit): the Maya
# city in the Puuc hills of Yucatán, in its clearing in the low green forest. The Pyramid of the
# Magician rising steep in its terraces on its rounded oval plan, the western stair climbing it to the
# Chenes temple's dark doorway, the long temple on the summit with its frieze; beside it the
# Governor's Palace on its broad terraces, its plain lower walls with their doorways, the two tall
# corbel-vaulted passages and the stone mosaic frieze of lattices and stepped frets along its upper
# half (its masks of Chaac, being sculpture, left out); the little House of the Turtles on the
# terrace's corner; and visitors.
# Run: blender -b --factory-startup -P uxmal.py -- uxmal-1024.png 1024 uxmal.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1840)
S = 0.0175                      # scene units per metre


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


M['puuc'] = ashlar('puucStone', '#d4cab3', '#b0a58d', '#c6bba2', 0.8, 0.45)
M['rubble'] = ashlar('magicianStone', '#c6b99c', '#978c76', '#ab9f87', 0.7, 0.4)
M['lattice'] = chequer('puucLattice', '#cdc3ab', '#a39983', scale=115.0, rough=0.85)
M['carved'] = material('puucCarved', '#d6ccb5', 0.85, vary='#c8bea6', vary_scale=40, bump=0.6, bump_scale=600)
M['dark'] = material('doorwayDark', '#2a2620', 0.8)
M['canopy'] = material('forestCanopy', '#4a6f31', 0.85, vary='#5b7f39', vary_scale=60, bump=0.5, bump_scale=900)
M['canopyDark'] = material('forestCanopyDark', '#3a5c29', 0.85, vary='#476a2f', vary_scale=60, bump=0.5, bump_scale=900)
M['canopyDry'] = material('forestCanopyDry', '#6b7a3a', 0.85, vary='#7c8846', vary_scale=60, bump=0.5, bump_scale=900)
M['clearing'] = material('clearingGrass', '#7f9a4e', 0.9, vary='#8fa65a', vary_scale=30, bump=0.3, bump_scale=600)
bpy.data.objects['turf'].data.materials[0] = M['clearing']
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = -14.0, -8.0              # the plan's middle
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


def prism_x(bm, x0, x1, sec):
    """A prism of a (y, z) section between x0 and x1."""
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in sec], [bm.verts.new(P(x1, y, z)) for y, z in sec])


def frets(bm, x0, x1, y, z0, z1, step=4.2, out=-1):
    """The frieze's stepped frets: little stepped pyramids of stone in relief, pointing up and down by turns."""
    n = max(1, int((x1 - x0) // step))
    h = (z1 - z0) / 4.0
    for i in range(n):
        xm = x0 + (x1 - x0) * (i + 0.5) / n
        for k, w in enumerate((1.6, 1.1, 0.6)):
            za = z0 + h * (0.5 + k) if i % 2 == 0 else z1 - h * (1.5 + k)
            ya, yb = sorted((y, y + out * 0.25))
            mbox(bm, xm - w, xm + w, ya, yb, za, za + h)


def frieze(x0, x1, y0, y1, z0, z1, front=True):
    """A Puuc building's upper half: the lattice frieze between its mouldings, frets on its front."""
    mbox(lat, x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, z0, z1)
    mbox(carv, x0 - 0.55, x1 + 0.55, y0 - 0.55, y1 + 0.55, z0 - 0.45, z0)
    mbox(carv, x0 - 0.65, x1 + 0.65, y0 - 0.65, y1 + 0.65, z1, z1 + 0.5)
    mbox(carv, x0 - 0.4, x1 + 0.4, y0 - 0.4, y1 + 0.4, z0 + (z1 - z0) * 0.48, z0 + (z1 - z0) * 0.54)
    if front:
        frets(carv, x0 + 1.0, x1 - 1.0, y0 - 0.3, z0 + 0.1, z0 + (z1 - z0) * 0.46)


stone, carv, lat, rub = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
DARK = []

# ------------------------------------------------------------------ the Pyramid of the Magician
MX, MY, ML = -22.0, -6.0, 10.0              # its middle, the half-length of its straight sides


def stadium(r, z, n=20):
    pts = []
    for k in range(n + 1):                                         # the east end, round
        a = -math.pi / 2 + math.pi * k / n
        pts.append(P(MX + ML + r * math.cos(a), MY + r * math.sin(a), z))
    for k in range(n + 1):                                         # the west end
        a = math.pi / 2 + math.pi * k / n
        pts.append(P(MX - ML + r * math.cos(a), MY + r * math.sin(a), z))
    return pts


TIERS = [(24.5, 0.0), (21.4, 6.0), (20.2, 6.0), (17.1, 12.0), (15.9, 12.0), (12.8, 18.0), (11.6, 18.0), (8.5, 24.0), (7.3, 24.0), (5.2, 29.4), (5.2, 30.0)]
rings = [stadium(r, z) for r, z in TIERS]
vs = [[rub.verts.new(p) for p in ring] for ring in rings]
for a, b in zip(vs, vs[1:]):
    for k in range(len(a)):
        j = (k + 1) % len(a)
        rub.faces.new((a[k], a[j], b[j], b[k]))
rub.faces.new(list(reversed(vs[0])))
rub.faces.new(vs[-1])
for r, z in ((21.4, 6.0), (17.1, 12.0), (12.8, 18.0), (8.5, 24.0)):                 # the tiers' rounded mouldings
    ring_lo, ring_hi = stadium(r + 0.35, z - 0.7), stadium(r + 0.35, z - 0.05)
    a = [carv.verts.new(p) for p in ring_lo]
    b = [carv.verts.new(p) for p in ring_hi]
    for k in range(len(a)):
        j = (k + 1) % len(a)
        carv.faces.new((a[k], a[j], b[j], b[k]))
    carv.faces.new(list(reversed(a)))
    carv.faces.new(b)
# the western stair, steep, up to the Chenes temple; its sloping side walls
SY0, SZ1 = MY - 24.5 - 8.0, 22.0
run = SZ1 / math.tan(math.radians(60.0))
NST = 34
sec = [(MY - 4.0, 0.0), (SY0, 0.0)]
for i in range(NST):
    ya = SY0 + run * i / NST
    sec += [(ya, SZ1 * (i + 1) / NST), (SY0 + run * (i + 1) / NST, SZ1 * (i + 1) / NST)]
sec += [(MY - 4.0, SZ1)]
prism_x(stone, MX - 4.6, MX + 4.6, sec)
for s in (-1, 1):
    side = [(SY0 - 0.3, 0.0), (SY0 - 0.3, 1.2), (SY0 + run, SZ1 + 1.2), (MY - 4.0, SZ1 + 1.2), (MY - 4.0, 0.0)]
    x0, x1 = sorted((MX + s * 4.6, MX + s * 5.8))
    prism_x(stone, x0, x1, side)
# the Chenes temple at the stair's head: its front all a frieze round the dark doorway
TY0, TY1 = SY0 + run - 0.2, MY - 4.0
mbox(stone, MX - 6.5, MX + 6.5, TY0 + 0.6, TY1, SZ1, SZ1 + 7.4)
mbox(lat, MX - 6.7, MX + 6.7, TY0 + 0.3, TY0 + 1.0, SZ1, SZ1 + 7.4)
mbox(carv, MX - 7.0, MX + 7.0, TY0, TY1 + 0.3, SZ1 + 7.4, SZ1 + 8.0)
for z in (SZ1 + 2.6, SZ1 + 5.2):
    mbox(carv, MX - 6.9, MX + 6.9, TY0 + 0.1, TY0 + 0.4, z, z + 0.35)
mbox(carv, MX - 2.6, MX + 2.6, TY0 - 0.05, TY0 + 0.3, SZ1, SZ1 + 4.4)
DARK.append(W(MX, TY0 - 0.05, SZ1, 2.4, 3.4, (0, -1), 'rect'))
# the summit's temple: long, its plain lower wall with three doorways, its frieze above
mbox(stone, MX - 11.0, MX + 11.0, MY - 3.4, MY + 3.4, 30.0, 33.2)
frieze(MX - 11.0, MX + 11.0, MY - 3.4, MY + 3.4, 33.6, 36.6)
for x in (MX - 6.0, MX, MX + 6.0):
    DARK.append(W(x, MY - 3.4, 30.0, 1.5, 2.6, (0, -1), 'rect'))
# the broad stair at the back, to the summit
prism_x(stone, MX - 6.0, MX + 6.0, [(MY + 4.0, 30.0), (MY + 4.0, 0.0), (MY + 32.0, 0.0), (MY + 32.0, 0.8)])

# ------------------------------------------------------------------ the Governor's Palace on its terraces
mbox(stone, 20.0, 88.0, -8.0, 40.0, 0.0, 3.4)                          # the great lower terrace
mbox(stone, 27.0, 81.0, 2.0, 32.0, 3.4, 7.4)                             # the upper one
for x0, x1, ya, yb, za, zb in ((44.0, 64.0, -8.0, -15.0, 3.4, 0.0), (48.0, 60.0, 2.0, -2.5, 7.4, 3.4)):   # their stairs
    n = 9
    steps = []
    for i in range(n):
        z = za - (za - zb) * i / n
        steps += [(ya + (yb - ya) * i / n, z), (ya + (yb - ya) * (i + 1) / n, z)]
    prism_x(stone, x0, x1, [(ya, 0.0)] + steps + [(yb, 0.0)])
GX0, GX1, GY0, GY1, GZ = 31.0, 77.0, 12.0, 23.0, 7.4
mbox(stone, GX0, GX1, GY0, GY1, GZ, GZ + 4.4)
frieze(GX0, GX1, GY0, GY1, GZ + 4.8, GZ + 8.6)
for i in range(11):
    x = GX0 + 2.6 + (GX1 - GX0 - 5.2) * i / 10
    if min(abs(x - 38.5), abs(x - 69.5)) > 2.6:
        DARK.append(W(x, GY0 - 0.02, GZ, 1.6, 2.8, (0, -1), 'rect'))
for x in (38.5, 69.5):                                                  # the corbel-vaulted passages
    DARK.append(W(x, GY0 - 0.35, GZ, 3.4, 8.2, (0, -1), 'trap'))
    DARK.append(W(GX0, (GY0 + GY1) / 2, GZ, 1.6, 2.8, (-1, 0), 'rect')) if x < 40 else None
# the House of the Turtles, on the terrace's corner
HX0, HX1, HY0, HY1 = 22.5, 34.5, 32.5, 38.5
mbox(stone, HX0, HX1, HY0, HY1, 3.4, 7.6)
mbox(carv, HX0 - 0.3, HX1 + 0.3, HY0 - 0.3, HY1 + 0.3, 7.6, 8.1)
for i in range(30):                                                   # its band of colonnettes
    x = HX0 + 0.2 + (HX1 - HX0 - 0.4) * (i + 0.5) / 30
    mbox(carv, x - 0.13, x + 0.13, HY0 - 0.35, HY0, 8.1, 9.5)
mbox(carv, HX0 - 0.4, HX1 + 0.4, HY0 - 0.5, HY1 + 0.4, 9.5, 10.0)
mbox(stone, HX0, HX1, HY0, HY1, 8.1, 9.5)
for x in (HX0 + 3.0, (HX0 + HX1) / 2, HX1 - 3.0):
    DARK.append(W(x, HY0, 3.4, 1.3, 2.4, (0, -1), 'rect'))

finish('puucMasonry', stone, M['puuc'], smooth_sides=False)
finish('pyramid', rub, M['rubble'], smooth_sides=True)
finish('mouldings', carv, M['carved'], smooth_sides=False)
finish('frieze', lat, M['lattice'], smooth_sides=False)
windows('doorways', M['dark'], DARK, depth=0.006)

# ------------------------------------------------------------------ the forest round the clearing, visitors


def clear(x, y):
    d = math.hypot(max(0.0, abs(x - MX) - ML), y - MY)
    if d < 24.5 + 14.0 or (MX - 8.0 < x < MX + 8.0 and MY - 58.0 < y < MY):
        return True
    if 12.0 < x < 96.0 and -20.0 < y < 48.0:
        return True
    return 6.0 < x < 24.0 and -30.0 < y < 20.0


blobs = ([], [], [])
for k in range(9000):
    x, y = rng.uniform(-RC - XO, RC - XO), rng.uniform(-RC - YO, RC - YO)
    r = rng.uniform(1.9, 3.4)
    if math.hypot(x + XO, y + YO) > RC - r - 1.2 or clear(x, y):
        continue
    z = rng.uniform(3.8, 7.2)
    q = P(x, y, z)
    blobs[0 if k % 5 < 2 else (1 if k % 5 < 4 else 2)].append(((q.x, q.y, q.z), r * S, 0.7))
blob_cloud('forest', M['canopy'], blobs[0])
blob_cloud('forestDark', M['canopyDark'], blobs[1])
blob_cloud('forestDry', M['canopyDry'], blobs[2])
for k, (x, y, z, rot, shirt) in enumerate(((MX - 9.0, SY0 - 6.0, 0.0, 0.4, 'red'), (MX - 7.0, SY0 - 7.5, 0.0, 2.6, 'white'), (MX + 8.0, SY0 - 4.0, 0.0, 1.6, 'blue'),
                                           (MX + 2.0, SY0 - 14.0, 0.0, 4.4, 'yellow'), (50.0, -12.0, 0.0, 0.8, 'green'), (53.0, -13.5, 0.0, 3.0, 'white'),
                                           (40.0, 6.0, 7.4, 1.4, 'denim'), (66.0, 8.0, 7.4, 4.0, 'red'), (8.0, -2.0, 0.0, 2.2, 'yellow'), (14.0, -10.0, 0.0, 0.2, 'blue'))):
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('uxmal')

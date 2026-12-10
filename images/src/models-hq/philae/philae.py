# Philae in the high-quality look (hq.py), laid out in metres (drawn smaller than it is, to fit): the
# Temple of Isis on its island in the Nile: the great first pylon, its two battered towers with their
# rolled edges and flaring cornices either side of the gateway (their carved reliefs, being sculpture,
# left out); the outer court before it between its two colonnades of flowered capitals; the smaller
# second pylon behind, and the hall and sanctuary beyond; the birth house and the priests' rooms either
# side of the forecourt; Trajan's Kiosk on its quay at the water's edge, its fourteen columns joined by
# screen walls; the island's sand, date palms and scrub, the dark granite rocks of the cataract in the
# river, a felucca with its white sail, and visitors.
# Run: blender -b --factory-startup -P philae.py -- philae-1024.png 1024 philae.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1520)
S = 0.029                       # scene units per metre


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


M['sand'] = ashlar('philaeSandstone', '#d9c094', '#b39d74', '#cfb487', 1.4, 0.7)
M['court'] = ashlar('philaeFlags', '#d8c7a4', '#b2a07e', '#ccba96', 2.0, 1.4)
M['carved'] = material('philaeCarved', '#d4b98c', 0.85, vary='#c4a87a', vary_scale=40, bump=0.7, bump_scale=600)
M['capital'] = material('philaeCapital', '#d2b68a', 0.8, vary='#aab39b', vary_scale=90, bump=0.5, bump_scale=500)
M['island'] = material('islandSand', '#dfcb9f', 0.95, vary='#d1bb8e', vary_scale=8, bump=0.25, bump_scale=300)
M['rock'] = material('cataractGranite', '#5b4d47', 0.5, vary='#7a6356', vary_scale=6, bump=0.3, bump_scale=60)
M['scrub'] = material('scrub', '#6f8a45', 0.9, vary='#5f7a3a', vary_scale=9, bump=0.4, bump_scale=120)
M['palmTrunk'] = material('palmTrunk', '#7a5f45', 0.85, vary='#6a5038', vary_scale=30, bump=0.35, bump_scale=220)
M['frond'] = material('palmFrond', '#4f8a3a', 0.8, vary='#5f9a45', vary_scale=14)
M['groove'] = material('grooveShade', '#9a8160', 0.9)
M['dark'] = material('doorwayDark', '#2e2620', 0.8)
M['hull'] = material('feluccaHull', '#ece5d6', 0.6)
M['trim'] = material('feluccaTrim', '#2f6f9a', 0.5)
M['sail'] = material('feluccaSail', '#f5f1e8', 0.8)
bpy.data.objects['turf'].data.materials[0] = M['water']           # the Nile to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = -2.0, -4.0               # the plan's middle
RC = (PLINTH_R - 0.006) / S
ZI = 1.2                          # the island's top above the river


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


def rect(x0, x1, y0, y1, z, o=0.0):
    return [P(x0 - o, y0 - o, z), P(x1 + o, y0 - o, z), P(x1 + o, y1 + o, z), P(x0 - o, y1 + o, z)]


def cornice(name, x0, x1, y0, y1, z, k=1.0, roll=True):
    """The Egyptian cornice: a torus roll, then the cavetto flaring out, then the flat top."""
    rings = [rect(x0, x1, y0, y1, z + dz, o) for o, dz in ((-0.05, -0.1), (0.0, 0.0), (0.25 * k, 0.45 * k), (0.65 * k, 0.85 * k), (1.0 * k, 1.15 * k), (1.0 * k, 1.45 * k))]
    loft(name, M['carved'], rings, cap=True, smooth=False)
    if roll:
        r = rect(x0, x1, y0, y1, z - 0.22, 0.04)
        tube(name + 'Roll', M['carved'], [tuple(v) for v in r + r[:1]], 0.22 * S)


def tower(name, x0, x1, y0, y1, h, lean, ly):
    """A pylon tower: battered on its outer end and its faces, upright where it meets the gateway, its
    edges rolled, and its cornice."""
    outer_left = abs(x0) > abs(x1)
    tx0, tx1 = (x0 + lean, x1) if outer_left else (x0, x1 - lean)
    bot = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    top = [(tx0, y0 + ly), (tx1, y0 + ly), (tx1, y1 - ly), (tx0, y1 - ly)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(x, y, ZI)) for x, y in bot], [bm.verts.new(P(x, y, ZI + h)) for x, y in top])
    finish(name, bm, M['sand'], smooth_sides=False)
    for k, ((xb, yb), (xt, yt)) in enumerate(zip(bot, top)):
        tube(f'{name}Edge{k}', M['carved'], [tuple(P(xb, yb, ZI)), tuple(P(xt, yt, ZI + h - 0.3))], 0.3 * S)
    cornice(name + 'Cornice', tx0, tx1, y0 + ly, y1 - ly, ZI + h, k=1.3)
    return tx0, tx1


def face_strip(name, mat, x0, x1, y0, ly, h, z0, z1, d=0.06):
    """A strip lying on a pylon's battered front: a flagstaff groove, a little window."""
    def yf(z):
        return y0 + ly * (z - ZI) / h
    bm = bmesh.new()
    front = [bm.verts.new(P(x, yf(z) - d, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    back = [bm.verts.new(P(x, yf(z) + 0.1, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    add_prism(bm, front, back)
    finish(name, bm, mat, smooth_sides=False)


def pylon(name, y0, y1, half, gate, h, gh, lean, ly, grooves, wins):
    for s in (-1, 1):
        tower(f'{name}{s}', *sorted((s * gate, s * half)), y0, y1, h, lean, ly)
        for k, gx in enumerate(grooves):
            face_strip(f'{name}Groove{s}{k}', M['groove'], s * gx - 0.4, s * gx + 0.4, y0, ly, h, ZI + 0.3, ZI + h * 0.82)
        for k, (wx, wz) in enumerate(wins):
            face_strip(f'{name}Win{s}{k}', M['dark'], s * wx - 0.45, s * wx + 0.45, y0, ly, h, ZI + wz, ZI + wz + 0.9)
    mbox(sand, -gate - 0.1, gate + 0.1, y0 + 0.5, y1 - 0.5, ZI, ZI + gh)
    cornice(name + 'GateCornice', -gate - 0.1, gate + 0.1, y0 + 0.5, y1 - 0.5, ZI + gh, k=0.9)
    windows(name + 'Door', M['dark'], [W(0.0, y0 + 0.5, ZI, gate * 0.9, gh * 0.68, (0, -1), 'rect')], depth=0.008)


def rev(bm, cx, cy, z0, prof, segs=24, lobes=0):
    """A turned solid from (radius, height, lobe depth) rings, the lobes as a flower's petals."""
    rings = []
    for r, dz, a in prof:
        rings.append([bm.verts.new(P(cx + r * (1 + a * math.cos(lobes * t)) * math.cos(t), cy + r * (1 + a * math.cos(lobes * t)) * math.sin(t), z0 + dz))
                      for t in (2 * math.pi * k / segs for k in range(segs))])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a_[k], a_[(k + 1) % segs], b_[(k + 1) % segs], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


CAPS = {
    'bell': (8, ((0.96, 0.0, 0.0), (1.1, 0.18, 0.05), (1.45, 0.5, 0.09), (1.8, 0.82, 0.1), (1.95, 1.0, 0.08), (1.3, 1.0, 0.0))),
    'palm': (10, ((0.96, 0.0, 0.0), (1.0, 0.25, 0.12), (1.35, 0.6, 0.16), (1.75, 0.92, 0.18), (1.85, 1.0, 0.14), (1.2, 1.0, 0.0))),
    'lotus': (8, ((0.96, 0.0, 0.0), (1.25, 0.2, 0.06), (1.55, 0.45, 0.08), (1.5, 0.7, 0.08), (1.7, 0.9, 0.1), (1.8, 1.0, 0.06), (1.2, 1.0, 0.0))),
}


def column(x, y, z, r, shaft, cap, dado, kind):
    """A column on its round base: the shaft with its bands, a flowered capital, the tall dado block."""
    rev(stones, x, y, z, ((r * 1.35, 0.0, 0), (r * 1.35, 0.45, 0), (r * 1.1, 0.6, 0)), segs=20)
    zs = z + 0.6
    rev(shafts, x, y, zs, ((r * 1.08, 0.0, 0), (r, shaft * 0.5, 0), (r * 0.96, shaft, 0)), segs=20)
    for b in (0.62, 0.42, 0.22):
        rev(shafts, x, y, zs + shaft - b - 0.14, ((r * 1.0, 0.0, 0), (r * 1.05, 0.04, 0), (r * 1.05, 0.12, 0), (r * 1.0, 0.16, 0)), segs=20)
    lobes, prof = CAPS[kind]
    rev(caps, x, y, zs + shaft, [(r * a, cap * b, c) for a, b, c in prof], segs=lobes * 4, lobes=lobes)
    zt = zs + shaft + cap
    mbox(stones, x - r * 1.2, x + r * 1.2, y - r * 1.2, y + r * 1.2, zt, zt + dado)
    return zt + dado


sand, stones, shafts, caps = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
KINDS = ('bell', 'palm', 'lotus')

# ------------------------------------------------------------------ the island
def chaikin(pts, n=3):
    for _ in range(n):
        out = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = out
    return pts


ISLE = chaikin([(-10.0, -38.0), (8.0, -37.0), (18.0, -33.0), (33.0, -30.0), (37.0, -18.0), (36.5, -4.0), (31.0, 8.0), (26.0, 26.0),
                (16.0, 40.0), (2.0, 44.5), (-12.0, 42.0), (-22.0, 34.0), (-27.0, 20.0), (-28.0, 2.0), (-27.0, -16.0), (-23.0, -31.0)])


def inside(x, y, poly=ISLE):
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


slab('island', M['island'], [Q(x, y) for x, y in ISLE], Z0 - 0.3 * S, Z0 + ZI * S, margin=0.01)

# ------------------------------------------------------------------ the outer court and its colonnades
slab('court', M['court'], [Q(-16.6, -31.0), Q(15.1, -31.0), Q(15.1, -3.0), Q(-16.6, -3.0)], Z0 + ZI * S, Z0 + (ZI + 0.15) * S, margin=0.01)
ZC = ZI + 0.15
top = ZC + 0.6 + 3.4 + 1.3 + 0.6                                     # the columns' tops
mbox(sand, -17.6, -16.6, -31.0, -2.5, ZI, top + 0.7)                  # the west colonnade's back wall
for k, y in enumerate([-29.4 + 2.95 * i for i in range(10)]):
    column(-13.0, y, ZC, 0.45, 3.4, 1.3, 0.6, KINDS[k % 3])
mbox(sand, -13.7, -12.3, -30.2, -2.5, top, top + 0.7)                  # the architrave
cornice('westColonnadeRoof', -17.6, -12.3, -31.0, -2.5, top + 0.7, k=0.7)
windows('westWindows', M['dark'], [W(-17.6, y, 3.6, 0.7, 0.9, (-1, 0), 'rect') for y in (-27.0, -21.0, -15.0, -9.0)], depth=0.008)
mbox(sand, 15.1, 16.1, -23.5, -2.5, ZI, top + 0.7)                      # the east colonnade, shorter, unfinished
for k, y in enumerate([-22.2 + 2.95 * i for i in range(7)]):
    column(12.2, y, ZC, 0.45, 3.4, 1.3, 0.6, KINDS[(k + 1) % 3])
mbox(sand, 11.5, 12.9, -23.0, -2.5, top, top + 0.7)
cornice('eastColonnadeRoof', 11.5, 16.1, -23.5, -2.5, top + 0.7, k=0.7)

# ------------------------------------------------------------------ the first pylon, the forecourt, the second pylon
pylon('firstPylon', -3.0, 4.0, 21.0, 4.0, 18.0, 12.0, 2.0, 0.7, (8.5, 16.0), ((12.3, 11.0), (12.3, 14.4)))
slab('forecourt', M['court'], [Q(-14.0, 3.5), Q(14.0, 3.5), Q(14.0, 15.5), Q(-14.0, 15.5)], Z0 + ZI * S, Z0 + (ZI + 0.15) * S, margin=0.01)
mbox(sand, -14.5, -7.5, 5.0, 14.5, ZI, ZI + 5.0)                       # the birth house
for k, y in enumerate((6.0, 8.7, 11.4, 14.0)):
    column(-6.6, y, ZC, 0.38, 2.75, 1.1, 0.4, KINDS[k % 3])
cornice('birthHouseRoof', -14.5, -5.9, 5.0, 14.5, ZI + 5.0, k=0.6)
mbox(sand, 7.5, 14.5, 5.0, 14.5, ZI, ZI + 5.0)                         # the priests' rooms
for k, y in enumerate((6.0, 8.7, 11.4, 14.0)):
    column(6.6, y, ZC, 0.38, 2.75, 1.1, 0.4, KINDS[(k + 2) % 3])
cornice('priestsRoof', 5.9, 14.5, 5.0, 14.5, ZI + 5.0, k=0.6)
pylon('secondPylon', 15.0, 19.5, 14.0, 3.4, 12.0, 8.5, 1.2, 0.5, (6.5,), ((10.0, 8.0),))

# ------------------------------------------------------------------ the hall and the sanctuary
mbox(sand, -9.0, 9.0, 19.0, 27.0, ZI, ZI + 10.5)
cornice('hallCornice', -9.0, 9.0, 19.0, 27.0, ZI + 10.5, k=0.9)
mbox(sand, -8.0, 8.0, 27.0, 37.0, ZI, ZI + 8.5)
cornice('sanctuaryCornice', -8.0, 8.0, 27.0, 37.0, ZI + 8.5, k=0.8)
windows('hallWindows', M['dark'], [W(-9.0, y, 6.5, 0.8, 1.0, (-1, 0), 'rect') for y in (21.5, 24.5)] + [W(-8.0, y, 5.0, 0.7, 0.9, (-1, 0), 'rect') for y in (30.0, 34.0)], depth=0.008)

# ------------------------------------------------------------------ Trajan's Kiosk on its quay
slab('quay', M['court'], [Q(18.5, -29.0), Q(36.0, -29.0), Q(36.0, -4.0), Q(18.5, -4.0)], Z0 - 0.3 * S, Z0 + (ZI + 0.3) * S, margin=0.01)
for k in range(4):                                                    # the steps down to the river
    mbox(sand, 36.0 + 0.8 * k, 36.8 + 0.8 * k, -20.0, -13.0, -0.3, ZI + 0.3 - 0.38 * (k + 1))
KX0, KX1, KY0, KY1 = 22.0, 32.0, -24.0, -9.5
ZK = ZI + 0.3 + 0.6
mbox(sand, KX0 - 1.3, KX1 + 1.3, KY0 - 1.3, KY1 + 1.3, ZI + 0.3, ZK)
mbox(sand, KX0 - 1.6, KX1 + 1.6, KY0 - 1.6, KY1 + 1.6, ZI + 0.3, ZI + 0.55)
spots = {}
for i in range(4):
    for y in (KY0, KY1):
        spots[(round(KX0 + (KX1 - KX0) * i / 3, 2), y)] = 1
for j in range(5):
    for x in (KX0, KX1):
        spots[(x, round(KY0 + (KY1 - KY0) * j / 4, 2))] = 1
ktop = 0.0
for k, (x, y) in enumerate(sorted(spots)):
    ktop = column(x, y, ZK, 0.72, 7.2, 2.6, 2.3, KINDS[k % 3])
assert len(spots) == 14
WALL, WH = 0.35, 5.0                                                  # the screen walls between the columns
xs = [KX0 + (KX1 - KX0) * i / 3 for i in range(4)]
ys = [KY0 + (KY1 - KY0) * j / 4 for j in range(5)]
for y in (KY0, KY1):
    for a, b in zip(xs, xs[1:]):
        if abs((a + b) / 2 - (KX0 + KX1) / 2) < 1.0:                  # the doorway
            continue
        mbox(sand, a, b, y - WALL, y + WALL, ZK, ZK + WH)
        mbox(stones, a, b, y - 0.55, y + 0.55, ZK + WH, ZK + WH + 0.5)
for x in (KX0, KX1):
    for a, b in zip(ys, ys[1:]):
        mbox(sand, x - WALL, x + WALL, a, b, ZK, ZK + WH)
        mbox(stones, x - 0.55, x + 0.55, a, b, ZK + WH, ZK + WH + 0.5)
for y in (KY0, KY1):                                                  # the architrave on the dados
    mbox(sand, KX0 - 0.85, KX1 + 0.85, y - 0.85, y + 0.85, ktop, ktop + 1.3)
for x in (KX0, KX1):
    mbox(sand, x - 0.85, x + 0.85, KY0 + 0.85, KY1 - 0.85, ktop, ktop + 1.3)
r_in = rect(KX0 + 0.85, KX1 - 0.85, KY0 + 0.85, KY1 - 0.85, 0)
bm = bmesh.new()                                                      # the cornice round its top, open in the middle
outer = []
for o, dz in ((-0.05, -0.1), (0.0, 0.0), (0.3, 0.5), (0.75, 0.95), (1.1, 1.25), (1.1, 1.6)):
    outer.append([bm.verts.new(v) for v in rect(KX0 - 0.85, KX1 + 0.85, KY0 - 0.85, KY1 + 0.85, ktop + 1.3 + dz, o)])
inner_top = [bm.verts.new(P(v.x / S - XO, v.y / S - YO, ktop + 1.3 + 1.6)) for v in r_in]
inner_bot = [bm.verts.new(P(v.x / S - XO, v.y / S - YO, ktop + 1.2)) for v in r_in]
for a_, b_ in zip(outer, outer[1:]):
    for k in range(4):
        bm.faces.new((a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k]))
for a_, b_ in ((outer[-1], inner_top), (inner_top, inner_bot), (inner_bot, outer[0])):
    for k in range(4):
        bm.faces.new((a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k]))
finish('kioskCornice', bm, M['carved'], smooth_sides=False)

finish('temple', sand, M['sand'], smooth_sides=False)
finish('stones', stones, M['carved'], smooth_sides=False)
finish('shafts', shafts, M['carved'], smooth_sides=True)
finish('capitals', caps, M['capital'], smooth_sides=True)

# ------------------------------------------------------------------ the landing, the cataract rocks
slab('landing', M['court'], [Q(-15.0, -31.0), Q(-9.0, -31.0), Q(-19.0, -40.5), Q(-24.5, -38.0)], Z0 + 0.2 * S, Z0 + (ZI + 0.08) * S, margin=0.01)
rocks = []
for k, (x, y) in enumerate(ISLE[::3]):
    if 17.0 < x and -31.0 < y < -2.0 or -26.0 < x < -14.0 and y < -33.0:
        continue
    r = rng.uniform(1.0, 2.4)
    rocks.append((P(x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8), 0.35), r * S, rng.uniform(0.6, 0.8)))
for cx, cy, n in ((40.0, 22.0, 5), (-36.0, 30.0, 4), (8.0, 47.0, 4), (24.0, -37.0, 3), (-34.0, 8.0, 3)):
    for k in range(n):
        r = rng.uniform(1.4, 3.0)
        x, y = cx + rng.uniform(-3.0, 3.0), cy + rng.uniform(-3.0, 3.0)
        if math.hypot(x + XO, y + YO) + r > RC - 1.2:
            continue
        rocks.append((P(x, y, r * 0.25), r * S, rng.uniform(0.6, 0.85)))
blob_cloud('rocks', M['rock'], rocks)

# ------------------------------------------------------------------ palms, scrub
def palm(name, x, y, h):
    lathe(name, M['palmTrunk'], [(0.42 * S, 0.0), (0.32 * S, h * 0.5 * S), (0.28 * S, h * S), (0.0, h * S)], P(x, y, ZI), segs=10, smooth=True)
    bm = bmesh.new()
    for f in range(11):
        b = 2 * math.pi * f / 11 + x
        m = Matrix.Translation(P(x + 1.9 * math.cos(b), y + 1.9 * math.sin(b), ZI + h - 0.5)) @ Matrix.Rotation(b, 4, 'Z') @ Matrix.Rotation(0.42, 4, 'Y') @ Matrix.Diagonal((2.3 * S, 0.5 * S, 0.12 * S, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=m)
    finish(name + 'Fronds', bm, M['frond'], smooth_all=True)


for k, (x, y) in enumerate(((-22.5, -22.0), (-23.5, -8.0), (-22.0, 6.0), (-24.0, 20.0), (-16.0, 31.0), (-10.0, 40.0), (12.0, 36.0),
                            (21.0, 22.0), (27.0, 6.0), (19.0, 2.0), (16.5, -32.0), (-20.0, -29.0), (5.0, 41.0))):
    palm(f'palm{k}', x, y, rng.uniform(9.0, 12.0))
TEMPLE = ((-18.5, 17.0, -32.0, 38.0), (17.5, 37.0, -30.0, -3.0), (-25.5, -8.0, -42.0, -30.0))
scrub = []
for k in range(220):
    x, y = rng.uniform(-30.0, 38.0), rng.uniform(-40.0, 46.0)
    if not inside(x, y) or any(a < x < b and c < y < d for a, b, c, d in TEMPLE):
        continue
    s_ = rng.uniform(0.6, 1.3)
    scrub.append((P(x, y, ZI + s_ * 0.3), s_ * S, 0.6))
blob_cloud('scrub', M['scrub'], scrub)

# ------------------------------------------------------------------ the felucca, moored off the island
def felucca(cx, cy, ang):
    ca, sa = math.cos(ang), math.sin(ang)

    def B(u, v, z):
        return P(cx + u * ca - v * sa, cy + u * sa + v * ca, z)
    L, BM, D = 9.0, 2.6, 1.0
    rings = []
    for i in range(15):
        t = -1.0 + 2.0 * i / 14
        b = BM / 2 * max(0.0, 1 - abs(t) ** 2.2) ** 0.6 + 0.04
        zt = D + 0.35 * t * t
        rings.append([B(t * L / 2, -b, zt), B(t * L / 2, -0.85 * b, 0.15), B(t * L / 2, 0.0, -0.3), B(t * L / 2, 0.85 * b, 0.15), B(t * L / 2, b, zt)])
    loft('feluccaHull', M['hull'], rings, cap=True, smooth=True)
    for s in (-1, 1):
        pts = []
        for i in range(15):
            t = -1.0 + 2.0 * i / 14
            b = BM / 2 * max(0.0, 1 - abs(t) ** 2.2) ** 0.6 + 0.04
            pts.append(tuple(B(t * L / 2, s * b, D + 0.35 * t * t - 0.05)))
        tube(f'feluccaGunwale{s}', M['trim'], pts, 0.09 * S)
    cylinder('feluccaMast', M['wood'], 0.12 * S, 4.6 * S, B(1.6, 0.0, D), segs=10)
    A, Bt, C = (4.2, D + 0.9), (-4.0, D + 10.5), (-3.4, D + 1.2)
    tube('feluccaYard', M['wood'], [tuple(B(A[0] + 0.3, 0.0, A[1] - 0.4)), tuple(B(Bt[0] - 0.2, 0.0, Bt[1] + 0.3))], 0.1 * S)
    tube('feluccaBoom', M['wood'], [tuple(B(A[0], 0.0, A[1])), tuple(B(C[0] - 0.2, 0.0, C[1]))], 0.08 * S)
    bm = bmesh.new()
    n = 10
    idx = {}
    for i in range(n + 1):
        for j in range(n + 1 - i):
            u, v = i / n, j / n
            w = 1 - u - v
            x = A[0] * w + Bt[0] * u + C[0] * v
            z = A[1] * w + Bt[1] * u + C[1] * v
            idx[(i, j)] = bm.verts.new(B(x, 0.9 * 27 * u * v * w + 0.05, z))
    for i in range(n):
        for j in range(n - i):
            bm.faces.new((idx[(i, j)], idx[(i + 1, j)], idx[(i, j + 1)]))
            if j + 1 <= n - i - 1:
                bm.faces.new((idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]))
    finish('feluccaSail', bm, M['sail'], smooth_all=True)
    q = B(-3.4, 0.0, D - 0.2)
    person('boatman', q.x, q.y, ang + 1.4, 'white', scale=1.75 * S / 0.075, z=q.z)


felucca(-32.5, -23.5, math.radians(-51.0))

# ------------------------------------------------------------------ visitors
for k, (x, y, rot, shirt) in enumerate(((-4.0, -18.0, 0.3, 'red'), (2.5, -22.0, 2.6, 'yellow'), (6.0, -12.0, 1.4, 'white'), (-7.0, -8.0, 2.0, 'blue'),
                                        (0.5, -27.5, 3.1, 'green'), (-1.5, -6.0, 0.4, 'denim'), (25.0, -6.5, 1.6, 'red'), (27.5, -27.0, 0.1, 'white'),
                                        (-17.5, -35.0, 2.2, 'yellow'), (19.5, -20.0, 1.0, 'blue'))):
    zz = ZI + 0.3 if x > 18.0 else (ZC if -17.0 < x < 15.0 and y > -31.0 else ZI + 0.08)
    q = P(x, y, zz)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('philae')

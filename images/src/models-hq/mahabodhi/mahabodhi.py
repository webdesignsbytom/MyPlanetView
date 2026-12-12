# The Mahabodhi Temple in the high-quality look (hq.py), laid out in metres: the temple at Bodh Gaya
# where the Buddha became enlightened: its tall straight-sided tower rising in tiers of arched niches,
# a projecting band up the middle of each face, crowned by its ribbed amalaka, the little stupa and the
# gilded finial; the four small towers on the corners of its terrace; the lower storey with its
# entrance porch (the images in the niches, being sculpture, left out); the old stone railing round it;
# behind, the great Bodhi tree inside its gilded fence, hung with strings of prayer flags; the lotus
# pond; votive stupas over the paving and the lawns, trees, monks in maroon and saffron, and pilgrims.
# Run: blender -b --factory-startup -P mahabodhi.py -- mahabodhi-1024.png 1024 mahabodhi.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1531)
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


M['plaster'] = material('templePlaster', '#b39a78', 0.85, vary='#9d8666', vary_scale=30, bump=0.6, bump_scale=500)
M['podium'] = ashlar('templeStone', '#b49c7c', '#8f7c63', '#a8916f', 1.2, 0.6)
M['niche'] = material('nicheShade', '#5a4c3f', 0.85)
M['dark'] = material('doorwayDark', '#2e2620', 0.8)
M['railing'] = material('oldRailing', '#a79581', 0.85, vary='#968470', vary_scale=40, bump=0.6, bump_scale=400)
M['flags'] = ashlar('compoundFlags', '#d3cbbd', '#aea594', '#c8c0b1', 1.6, 1.6)
M['bark'] = material('bodhiBark', '#7d6a58', 0.85, vary='#6a5848', vary_scale=40, bump=0.6, bump_scale=200)
M['bodhi'] = material('bodhiLeaves', '#3f7a32', 0.75, vary='#4f8c3a', vary_scale=18)
M['bodhiDark'] = material('bodhiLeavesDark', '#2f6428', 0.75, vary='#3a7030', vary_scale=18)
M['pad'] = material('lotusPad', '#4e8c3c', 0.6, vary='#5e9c46', vary_scale=40)
M['lotus'] = material('lotusFlower', '#e7a2b6', 0.6)
M['robe'] = material('monkRobe', '#7e2a22', 0.85)
M['saffron'] = material('saffronRobe', '#d9822b', 0.85)
for k, c in enumerate(('#2f5fb3', '#f2f1ec', '#c8352e', '#3e9a4a', '#e8c235')):
    M[f'flag{k}'] = material(f'prayerFlag{k}', c, 0.8)
bpy.data.objects['turf'].data.materials[0] = M['flags']           # the compound's paving to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, -4.0                # the plan's middle
RC = (PLINTH_R - 0.006) / S
ZC = 0.15                         # the courtyard's paving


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


def frustum(bm, cx, cy, hx0, hy0, hx1, hy1, z0, z1):
    lo = [bm.verts.new(P(cx + sx * hx0, cy + sy * hy0, z0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hi = [bm.verts.new(P(cx + sx * hx1, cy + sy * hy1, z1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    add_prism(bm, lo, hi)


def rev(bm, cx, cy, z0, prof, segs=24, lobes=0):
    """A turned solid from (radius, height, lobe depth) rings: an amalaka's ribs."""
    rings = []
    for r, dz, a in prof:
        rings.append([bm.verts.new(P(cx + r * (1 + a * math.cos(lobes * t)) * math.cos(t), cy + r * (1 + a * math.cos(lobes * t)) * math.sin(t), z0 + dz))
                      for t in (2 * math.pi * k / segs for k in range(segs))])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a_[k], a_[(k + 1) % segs], b_[(k + 1) % segs], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def to_xy(cx, cy, face, u, off):
    return [(cx + u, cy - off), (cx + off, cy + u), (cx - u, cy + off), (cx - off, cy - u)][face]


def niche(bm, cx, cy, face, uc, w, z0, z1, off, d=0.05):
    """An arched niche lying on a battered face: `off(z)` is the face's distance from the middle."""
    r = w / 2
    zs = z1 - r
    outline = [(uc - r, z0), (uc + r, z0)] + [(uc + r * math.cos(math.pi * k / 8), zs + r * math.sin(math.pi * k / 8)) for k in range(9)]
    front = [bm.verts.new(P(*to_xy(cx, cy, face, u, off(z) + d), z)) for u, z in outline]
    back = [bm.verts.new(P(*to_xy(cx, cy, face, u, off(z) - 0.2), z)) for u, z in outline]
    add_prism(bm, front, back)


def shikhara(cx, cy, hw0, hw1, z0, z1, tiers, arm=0.38, depth=0.6, band=0.3):
    """The tower: tiers of arched niches on a square that narrows straight up, a projecting band up
    the middle of each face, a moulding at the foot of every tier."""
    def hw(z):
        return hw0 + (hw1 - hw0) * (z - z0) / (z1 - z0)
    th = (z1 - z0) / tiers
    for k in range(tiers):
        a, b = z0 + k * th, z0 + (k + 1) * th
        bh = min(0.5, th * 0.12)
        mbox(tw, cx - hw(a) - band, cx + hw(a) + band, cy - hw(a) - band, cy + hw(a) + band, a, a + bh)
        for sx, sy in ((arm, 1.0), (1.0, arm)):
            ex, ey = (hw(a) * sx + band, hw(a) + depth + band) if sx < 1 else (hw(a) + depth + band, hw(a) * sy + band)
            mbox(tw, cx - ex, cx + ex, cy - ey, cy + ey, a, a + bh * 1.25)
        frustum(tw, cx, cy, hw(a), hw(a), hw(b), hw(b), a + bh * 0.9, b)
        frustum(tw, cx, cy, hw(a) * arm, hw(a) + depth, hw(b) * arm, hw(b) + depth, a + bh * 0.9, b)
        frustum(tw, cx, cy, hw(a) + depth, hw(a) * arm, hw(b) + depth, hw(b) * arm, a + bh * 0.9, b)
        nz0, nz1 = a + bh * 1.25 + th * 0.14, b - th * 0.12
        h_ = hw((nz0 + nz1) / 2)
        for face in range(4):
            niche(nich, cx, cy, face, 0.0, min(1.5, h_ * arm * 1.2), nz0, nz1, lambda z: hw(z) + depth)
            for s in (-1, 1):
                niche(nich, cx, cy, face, s * h_ * (arm + 1) / 2, min(1.3, h_ * (1 - arm) * 0.6), nz0 + th * 0.06, nz1 - th * 0.06, hw)
    mbox(tw, cx - hw(z1) - band, cx + hw(z1) + band, cy - hw(z1) - band, cy + hw(z1) + band, z1, z1 + 0.5)
    return hw(z1)


def crown(cx, cy, a, z, k=1.0):
    """The ribbed amalaka, the little stupa on it and the gilded finial."""
    rev(tw, cx, cy, z, ((0.55 * a, 0.0, 0), (0.55 * a, 0.3 * k, 0)), segs=24)
    rev(amal, cx, cy, z + 0.3 * k, ((0.85 * a, 0.0, 0.0), (1.05 * a, 0.35 * k, 0.07), (1.12 * a, 0.75 * k, 0.09), (1.05 * a, 1.15 * k, 0.07), (0.8 * a, 1.45 * k, 0.0)), segs=96, lobes=24)
    zt = z + 1.75 * k
    lathe('stupa%d%d' % (int(cx), int(cy)), M['plaster'], [(r * S, q * S) for r, q in ((0.55 * a, 0.0), (0.6 * a, 0.25 * k), (0.62 * a, 0.7 * k), (0.5 * a, 1.25 * k), (0.25 * a, 1.6 * k), (0.0, 1.7 * k))], P(cx, cy, zt), segs=32, smooth=True)
    zg = zt + 1.65 * k
    lathe('finial%d%d' % (int(cx), int(cy)), M['gold'], [(r * S, q * S) for r, q in ((0.2 * a, 0.0), (0.42 * a, 0.25 * k), (0.42 * a, 0.35 * k), (0.12 * a, 0.45 * k), (0.32 * a, 0.75 * k), (0.32 * a, 0.85 * k), (0.1 * a, 0.95 * k),
                                                                                    (0.24 * a, 1.25 * k), (0.24 * a, 1.33 * k), (0.07 * a, 1.43 * k), (0.12 * a, 1.8 * k), (0.0, 2.6 * k))], P(cx, cy, zg), segs=24, smooth=False)


tw, nich, amal = bmesh.new(), bmesh.new(), bmesh.new()

# ------------------------------------------------------------------ the courtyard, the lower storey and its porch
slab('court', M['flags'], [Q(-19.5, -21.5), Q(19.5, -21.5), Q(19.5, 19.5), Q(-19.5, 19.5)], Z0, Z0 + ZC * S, margin=0.01)
PH = 12.0                                                             # the lower storey's half-width
for d, a, b in ((0.0, 0.0, 0.5), (0.35, 0.5, 0.9), (0.15, 0.9, 1.2)):
    mbox(tw, -PH - 0.6 + d, PH + 0.6 - d, -PH - 0.6 + d, PH + 0.6 - d, ZC + a, ZC + b)
mbox(tw, -PH, PH, -PH, PH, ZC + 1.2, ZC + 5.6)
mbox(tw, -PH - 0.35, PH + 0.35, -PH - 0.35, PH + 0.35, ZC + 5.6, ZC + 6.1)       # its cornice
ZT = ZC + 6.1                                                          # the terrace
for s in (-1, 1):                                                     # the parapet round the terrace
    mbox(tw, -PH, PH, s * PH - 0.25, s * PH + 0.25, ZT, ZT + 0.9)
    mbox(tw, s * PH - 0.25, s * PH + 0.25, -PH + 0.25, PH - 0.25, ZT, ZT + 0.95)
for face in range(4):
    for u in (-8.4, -4.2, 4.2, 8.4):
        niche(nich, 0.0, 0.0, face, u, 1.6, ZC + 1.8, ZC + 4.9, lambda z: PH)
mbox(tw, -4.8, 4.8, -PH - 3.6, -PH + 0.5, ZC + 1.2, ZC + 9.0)              # the porch
mbox(tw, -4.2, 4.2, -PH - 3.2, -PH + 0.5, ZC + 9.0, ZC + 9.9)
mbox(tw, -3.4, 3.4, -PH - 2.8, -PH + 0.5, ZC + 9.9, ZC + 10.7)
mbox(tw, -5.2, 5.2, -PH - 4.0, -PH + 0.5, ZC, ZC + 1.2)
for i in range(4):                                                    # the steps up to it
    mbox(tw, -2.2, 2.2, -PH - 4.0 - 0.5 * (4 - i), -PH - 4.0 + 0.05, ZC, ZC + 1.2 * (i + 1) / 4)
for s in (-1, 1):                                                     # the door's frame
    mbox(tw, s * 2.25 - 0.4, s * 2.25 + 0.4, -PH - 3.85, -PH - 3.5, ZC + 1.2, ZC + 7.4)
mbox(tw, -2.65, 2.65, -PH - 3.85, -PH - 3.5, ZC + 7.4, ZC + 8.1)
windows('porchDoor', M['dark'], [W(0.0, -PH - 3.6, ZC + 1.2, 3.0, 5.8, (0, -1), 'pointed')], depth=0.008)

# ------------------------------------------------------------------ the tower, its crown, the corner towers
top_hw = shikhara(0.0, 0.0, 6.6, 2.5, ZT, ZT + 39.0, 10)
crown(0.0, 0.0, top_hw * 1.25, ZT + 39.5, k=2.0)
for sx in (-1, 1):
    for sy in (-1, 1):
        cx, cy = sx * (PH - 2.2), sy * (PH - 2.2)
        hwc = shikhara(cx, cy, 1.7, 0.7, ZT, ZT + 11.0, 4, depth=0.25, band=0.15)
        crown(cx, cy, hwc * 1.3, ZT + 11.5, k=0.7)
finish('temple', tw, M['plaster'], smooth_sides=False)
finish('niches', nich, M['niche'], smooth_sides=False)
finish('amalakas', amal, M['plaster'], smooth_sides=True)

# ------------------------------------------------------------------ the old stone railing
rail = bmesh.new()
RH = 17.0


def railing_run(x0, y0, x1, y1):
    n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 1.7))
    for i in range(n + 1):
        x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
        mbox(rail, x - 0.17, x + 0.17, y - 0.17, y + 0.17, ZC, ZC + 2.0)
    for z in (0.55, 1.05, 1.55):
        if x0 == x1:
            mbox(rail, x0 - 0.07, x0 + 0.07, min(y0, y1), max(y0, y1), ZC + z, ZC + z + 0.28)
        else:
            mbox(rail, min(x0, x1), max(x0, x1), y0 - 0.07, y0 + 0.07, ZC + z, ZC + z + 0.28)
    if x0 == x1:
        mbox(rail, x0 - 0.22, x0 + 0.22, min(y0, y1) - 0.2, max(y0, y1) + 0.2, ZC + 2.0, ZC + 2.25)
    else:
        mbox(rail, min(x0, x1) - 0.2, max(x0, x1) + 0.2, y0 - 0.22, y0 + 0.22, ZC + 2.0, ZC + 2.25)
    tube('coping%d%d%d%d' % (int(x0), int(y0), int(x1), int(y1)), M['railing'], [tuple(P(x0, y0, 2.4)), tuple(P(x1, y1, 2.4))], 0.2 * S)


railing_run(-RH, -RH, -3.2, -RH)
railing_run(3.2, -RH, RH, -RH)
railing_run(RH, -RH, RH, RH)
railing_run(RH, RH, -RH, RH)
railing_run(-RH, RH, -RH, -RH)
for s in (-1, 1):                                                     # the gateway's posts
    mbox(rail, s * 3.2 - 0.35, s * 3.2 + 0.35, -RH - 0.35, -RH + 0.35, ZC, ZC + 3.0)
finish('railing', rail, M['railing'], smooth_sides=False)

# ------------------------------------------------------------------ the Bodhi tree, its gilded fence, the prayer flags
TX, TY = -5.0, 28.0
slab('bodhiPlatform', M['podium'], [Q(TX - 5.5, TY - 5.5), Q(TX + 5.5, TY - 5.5), Q(TX + 5.5, TY + 5.5), Q(TX - 5.5, TY + 5.5)], Z0, Z0 + 0.7 * S, margin=0.01)
fence = bmesh.new()
for k in range(36):
    a = 2 * math.pi * k / 36
    x, y = TX + 4.6 * math.cos(a), TY + 4.6 * math.sin(a)
    mbox(fence, x - 0.07, x + 0.07, y - 0.07, y + 0.07, 0.7, 2.0)
finish('bodhiFencePosts', fence, M['gold'], smooth_sides=False)
for z in (1.2, 1.95):
    tube('bodhiFence%d' % int(z * 10), M['gold'], [tuple(P(TX + 4.6 * math.cos(2 * math.pi * k / 48), TY + 4.6 * math.sin(2 * math.pi * k / 48), z)) for k in range(49)], 0.06 * S)
lathe('bodhiTrunk', M['bark'], [(r * S, q * S) for r, q in ((1.9, 0.0), (1.3, 0.8), (1.05, 2.5), (0.95, 5.5), (0.0, 6.0))], P(TX, TY, 0.7), segs=16, smooth=True)
crowns = []
for k, (a, up, out) in enumerate(((0.3, 0.7, 6.5), (1.9, 0.6, 7.0), (3.4, 0.75, 6.0), (4.6, 0.55, 7.5), (5.6, 0.7, 6.5))):
    end = (TX + out * math.cos(a), TY + out * math.sin(a), 6.0 + out * up)
    tube(f'bodhiBranch{k}', M['bark'], [tuple(P(TX, TY, 5.0)), tuple(P(TX + out * 0.45 * math.cos(a), TY + out * 0.45 * math.sin(a), 7.0 + out * up * 0.4)), tuple(P(*end))], 0.5 * S)
for k in range(70):
    a = rng.uniform(0, 2 * math.pi)
    rr = 11.0 * math.sqrt(rng.random())
    x, y = TX + rr * math.cos(a), TY + rr * math.sin(a) * 0.9
    z = 13.5 - 0.035 * rr * rr + rng.uniform(-1.5, 2.0)
    crowns.append((P(x, y, z), rng.uniform(2.4, 3.6) * S, rng.uniform(0.7, 0.85)))
blob_cloud('bodhiCrown', M['bodhi'], crowns[::2])
blob_cloud('bodhiCrownDark', M['bodhiDark'], crowns[1::2])
flags = [bmesh.new() for _ in range(5)]
nf = 0
for k, a in enumerate((-2.2, -1.5, -0.8, 0.0, 0.7, 2.4, 3.1)):
    A = Vector((TX + 3.0 * math.cos(a), TY + 3.0 * math.sin(a), 7.5))
    Bp = Vector((TX + 13.0 * math.cos(a), TY + 13.0 * math.sin(a) * 0.9, 3.2))
    pts = []
    for i in range(21):
        t = i / 20
        p = A.lerp(Bp, t) - Vector((0, 0, 1.6 * 4 * t * (1 - t)))
        pts.append(p)
    tube(f'flagString{k}', M['white'], [tuple(P(*p)) for p in pts], 0.03 * S)
    cylinder(f'flagPole{k}', M['wood'], 0.08 * S, 3.4 * S, P(Bp.x, Bp.y, 0.0), segs=8)
    for i in range(1, 20):
        p = pts[i]
        d = (pts[i + 1] - pts[i - 1]).normalized()
        ang = math.atan2(d.y, d.x)
        m = Matrix.Translation(P(p.x, p.y, p.z - 0.42)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((0.55 * S, 0.03 * S, 0.75 * S, 1))
        bmesh.ops.create_cube(flags[nf % 5], size=1.0, matrix=m)
        nf += 1
for k in range(5):
    finish(f'prayerFlags{k}', flags[k], M[f'flag{k}'], smooth_sides=False)

# ------------------------------------------------------------------ the lotus pond
LX0, LX1, LY0, LY1 = 21.0, 32.0, -28.0, -19.0
edge = bmesh.new()
mbox(edge, LX0 - 1.0, LX1 + 1.0, LY0 - 1.0, LY0, 0.0, 0.6)
mbox(edge, LX0 - 1.0, LX1 + 1.0, LY1, LY1 + 1.0, 0.0, 0.6)
mbox(edge, LX0 - 1.0, LX0, LY0, LY1, 0.0, 0.62)
mbox(edge, LX1, LX1 + 1.0, LY0, LY1, 0.0, 0.62)
finish('pondEdge', edge, M['podium'], smooth_sides=False)
slab('pond', M['water'], [Q(LX0, LY0), Q(LX1, LY0), Q(LX1, LY1), Q(LX0, LY1)], Z0 - 0.2 * S, Z0 + 0.25 * S, margin=0.01)
pads = bmesh.new()
for k in range(26):
    x, y = rng.uniform(LX0 + 0.8, LX1 - 0.8), rng.uniform(LY0 + 0.8, LY1 - 0.8)
    r = rng.uniform(0.45, 0.9)
    bmesh.ops.create_cone(pads, cap_ends=True, cap_tris=False, segments=16, radius1=r * S, radius2=r * S, depth=0.05 * S, matrix=Matrix.Translation(P(x, y, 0.28)))
    if k % 3 == 0:
        lathe(f'lotus{k}', M['lotus'], [(0.0, 0.0), (0.22 * S, 0.12 * S), (0.3 * S, 0.3 * S), (0.12 * S, 0.42 * S), (0.0, 0.38 * S)], P(x + r * 0.3, y, 0.3), segs=10, smooth=True)
finish('lotusPads', pads, M['pad'], smooth_sides=False)

# ------------------------------------------------------------------ lawns, votive stupas, trees
for k, poly in enumerate(([(-40, -26), (-22, -26), (-22, -6), (-40, -6)], [(22, -6), (42, -6), (42, 14), (22, 14)], [(14, 24), (34, 24), (34, 40), (14, 40)],
                          [(-40, 0), (-22, 0), (-22, 18), (-40, 18)], [(16, -38), (38, -38), (38, -12), (16, -12)])):
    slab(f'lawn{k}', M['lawn'], [Q(x, y) for x, y in poly], Z0, Z0 + 0.12 * S, margin=0.01)
vot = bmesh.new()
for k, (x, y, s_) in enumerate(((-24.0, -14.0, 1.0), (-27.0, -20.0, 0.8), (-30.0, 9.0, 1.2), (-25.5, 14.0, 0.9), (26.0, 2.0, 1.1), (30.0, 8.0, 0.8),
                                (24.0, 30.0, 1.0), (28.0, 34.0, 0.8), (-20.0, 24.0, 0.9), (12.0, 26.0, 0.8), (-34.5, -2.0, 0.9), (34.0, -2.0, 0.9),
                                (18.5, -32.0, 0.9), (35.0, -24.0, 0.8))):
    mbox(vot, x - 1.0 * s_, x + 1.0 * s_, y - 1.0 * s_, y + 1.0 * s_, 0.0, 0.8 * s_)
    rev(vot, x, y, 0.8 * s_, ((0.85 * s_, 0.0, 0), (0.85 * s_, 0.5 * s_, 0), (0.95 * s_, 0.55 * s_, 0), (0.95 * s_, 0.75 * s_, 0), (0.9 * s_, 1.1 * s_, 0),
                               (0.65 * s_, 1.5 * s_, 0), (0.3 * s_, 1.7 * s_, 0), (0.25 * s_, 1.75 * s_, 0), (0.25 * s_, 2.0 * s_, 0), (0.05 * s_, 2.8 * s_, 0)), segs=20)
finish('votiveStupas', vot, M['plaster'], smooth_sides=True)
for k, (x, y, h) in enumerate(((-36.0, -12.0, 11.0), (36.0, 18.0, 12.0), (-32.0, 28.0, 10.0), (30.0, 40.0, 11.0), (-14.0, 44.0, 9.0), (8.0, 46.0, 10.0), (40.0, 4.0, 9.0))):
    if math.hypot(x + XO, y + YO) < RC - 6.0:
        q = P(x, y, 0.0)
        tree(f'tree{k}', q.x, q.y, h * S, 4.6 * S, 'leaf' if k % 2 else 'leafDark', z=Z0)

# ------------------------------------------------------------------ monks and pilgrims
for k, (x, y, rot, shirt) in enumerate(((-6.0, -24.0, 0.3, 'robe'), (-4.5, -25.0, 0.1, 'robe'), (5.0, -27.0, 2.8, 'saffron'), (9.0, -20.0, 1.6, 'red'),
                                        (-14.5, -10.0, 1.5, 'robe'), (-15.0, 3.0, 1.6, 'robe'), (14.8, -6.0, 4.7, 'saffron'), (15.0, 8.0, 4.6, 'white'),
                                        (-12.0, 20.0, 0.2, 'yellow'), (2.0, 22.0, 3.0, 'robe'), (4.0, 21.5, 2.9, 'robe'), (-12.0, -26.0, 0.8, 'blue'),
                                        (20.0, -14.0, 2.2, 'white'), (-1.0, 33.5, 3.2, 'saffron'), (2.5, -34.0, 0.2, 'robe'), (3.6, -35.2, 0.4, 'robe'),
                                        (-18.0, -30.0, 1.0, 'green'), (11.0, -32.0, 2.5, 'yellow'), (26.0, -15.0, 3.6, 'saffron'))):
    q = P(x, y, ZC if abs(x) < 19.5 and -21.5 < y < 19.5 else 0.0)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('mahabodhi')

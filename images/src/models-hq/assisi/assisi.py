# Assisi in the high-quality look (hq.py), laid out in metres: the Basilica of St Francis at the end of
# its hill, the upper church's facade of pink-and-white Subasio stone with its great rose window and twin
# Gothic portal, its round buttresses and lancets, the transept and apse, and the Romanesque bell tower;
# the Sacro Convento raised on its great arcaded substructure over the slope; the lawn of the upper
# piazza; the stone town climbing behind to the Rocca Maggiore on its knoll; olive groves and cypresses
# on the slope and the plain below, and visitors.
# Run: blender -b --factory-startup -P assisi.py -- assisi-1024.png 1024 assisi.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2297)
S = 0.0155                      # scene units per metre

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

M['stone'] = ashlar('subasio', '#ead8cb', '#d8c2b2', '#f2e4d9', 1.3, 0.55)
M['pink'] = ashlar('subasioPink', '#e2bfae', '#cfa996', '#ebcbbb', 1.3, 0.55)
M['convent'] = ashlar('conventStone', '#e6cdbd', '#d2b6a4', '#eed8ca', 1.4, 0.6)
M['frame'] = material('portalMarble', '#f4ede4', 0.4, vary='#e9e0d4', vary_scale=40)
M['dark'] = material('openingDark', '#2d2522', 0.88)
M['roofTile'] = material('coppiUmbri', '#b86e4c', 0.75, vary='#a95f40', vary_scale=60, bump=0.4, bump_scale=500)
M['lawn'] = material('piazzaLawn', '#7fae4b', 0.9, vary='#73a243', vary_scale=30, bump=0.3, bump_scale=600)
M['slope'] = material('oliveSlope', '#9aa860', 0.95, vary='#8b9a53', vary_scale=30, bump=0.4, bump_scale=600)
M['field'] = material('umbrianField', '#a6b46a', 0.95, vary='#b3b977', vary_scale=8, bump=0.35, bump_scale=500)
M['sagrato'] = masonry('sagrato', '#d9cbb8', '#bfb09b', scale=170, rough=0.85, vary='#cfc0ab')
M['olive'] = material('olive', '#8a9a62', 0.85, vary='#7c8d58', vary_scale=40, bump=0.45, bump_scale=300)
M['cypress2'] = material('cypressDark', '#2f5130', 0.8, vary='#3a5e37', vary_scale=40, bump=0.4, bump_scale=300)
M['hedge'] = material('boxHedge', '#3f6b33', 0.8, vary='#4a7a3a', vary_scale=40, bump=0.4, bump_scale=300)
HOUSE = [ashlar(f'house{i}', c, m, v, 1.1, 0.5) for i, (c, m, v) in
         enumerate((('#e8d6c8', '#d2bdad', '#f0e2d6'), ('#ddb9a6', '#c8a28e', '#e6c6b5'), ('#e3cfb7', '#ccb69d', '#ecdcc7')))]
bpy.data.objects['turf'].data.materials[0] = M['field']
BEFORE = set(bpy.data.objects)
UP = 34.0                                       # the upper piazza and the upper church's floor, above the plain
Z0 = G + 0.004
XO, YO = 0.0, 0.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y, z):
    return P(x, y, UP + z)


def qbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Q((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def qprism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(Q(x, y, z0)) for x, y in pts], [bm.verts.new(Q(x, y, z1)) for x, y in pts])


def gable(bm, x0, x1, y0, y1, z0, rise, along, over=0.5):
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


def hip(name, mat, x0, x1, y0, y1, z0, rise, over=0.6):
    c = Q((x0 + x1) / 2, (y0 + y1) / 2, z0)
    return hip_roof(name, mat, c.x, c.y, c.z, (x1 - x0) * S, (y1 - y0) * S, rise * S, over=over * S)


def disc_x(bm, xa, xb, yc, zc, r_out, r_in=0.0, segs=40):
    """A disc or ring standing on a wall turned to x, from xa to xb."""
    ring = [(yc + math.cos(2 * math.pi * k / segs), zc + math.sin(2 * math.pi * k / segs)) for k in range(segs)]
    if r_in <= 0:
        add_prism(bm, [bm.verts.new(Q(xa, yc + r_out * (y - yc), zc + r_out * (z - zc))) for y, z in ring],
                  [bm.verts.new(Q(xb, yc + r_out * (y - yc), zc + r_out * (z - zc))) for y, z in ring])
        return
    vo = [[bm.verts.new(Q(x, yc + r_out * (y - yc), zc + r_out * (z - zc))) for y, z in ring] for x in (xa, xb)]
    vi = [[bm.verts.new(Q(x, yc + r_in * (y - yc), zc + r_in * (z - zc))) for y, z in ring] for x in (xa, xb)]
    for k in range(segs):
        j = (k + 1) % segs
        bm.faces.new((vo[0][k], vo[0][j], vo[1][j], vo[1][k]))
        bm.faces.new((vi[0][j], vi[0][k], vi[1][k], vi[1][j]))
        bm.faces.new((vo[0][k], vi[0][k], vi[0][j], vo[0][j]))
        bm.faces.new((vo[1][j], vi[1][j], vi[1][k], vo[1][k]))


SPEC, FRAMES = [], []


def win(x, y, z, w, h, n, shape='round', frame=False):
    q = Q(x, y, z)
    (FRAMES if frame else SPEC).append((q.x, q.y, q.z, w * S, h * S, n, shape))


# ------------------------------------------------------------------ the basilica's upper church
XF = -55.0                                      # the facade
HN = 19.0                                       # the nave's walls
ch = bmesh.new()
roofs = bmesh.new()
qbox(ch, XF + 1.0, 0.5, -10.0, 10.0, -12.0, HN)                       # the nave, over the lower church
qbox(ch, 0.0, 13.0, -17.0, 17.0, -12.0, HN + 0.6)                     # the transept
apse = [(13.0, -9.0), (18.5, -6.4), (21.0, 0.0), (18.5, 6.4), (13.0, 9.0)]
qprism(ch, [(12.6, -9.0)] + apse[1:4] + [(12.6, 9.0)], -12.0, HN)
gable(roofs, XF + 1.0, 0.2, -10.0, 10.0, HN, 7.5, 'x')
gable(roofs, 0.0, 13.0, -17.0, 17.0, HN + 0.6, 7.5, 'y')
ar = bmesh.new()
top = [Q(x, y, HN) for x, y in [(12.6, -9.5), (18.9, -6.8), (21.5, 0.0), (18.9, 6.8), (12.6, 9.5)]]
peak = Q(13.2, 0.0, HN + 7.0)
vs = [ar.verts.new(p) for p in top]
pk = ar.verts.new(peak)
for a, b in zip(vs, vs[1:]):
    ar.faces.new((a, b, pk))
ar.faces.new(list(reversed(vs)) + [pk])
finish('apseRoof', ar, M['roofTile'], smooth_sides=False)
# the facade: a screen of stone with its gable, cornices, rose window and portal
fc = bmesh.new()
qbox(fc, XF, XF + 1.6, -11.6, 11.6, -0.3, 22.0)
add_prism(fc, [fc.verts.new(Q(XF, y, z)) for y, z in ((-11.6, 22.0), (11.6, 22.0), (0.0, 31.5))],
          [fc.verts.new(Q(XF + 1.6, y, z)) for y, z in ((-11.6, 22.0), (11.6, 22.0), (0.0, 31.5))])
for z in (9.2, 21.6):
    qbox(fc, XF - 0.35, XF + 1.0, -11.9, 11.9, z, z + 0.5)
for y in (-11.6, 11.6):                         # the corner pilasters
    qbox(fc, XF - 0.3, XF + 1.2, y - 0.6, y + 0.6, -0.3, 21.6)
finish('facade', fc, M['stone'], smooth_sides=False)
rose = bmesh.new()
RZ, RR = 15.2, 3.6
disc_x(rose, XF - 0.45, XF + 0.3, 0.0, RZ, RR + 0.8, RR)
disc_x(rose, XF - 0.4, XF + 0.3, 0.0, RZ, 0.85)
for k in range(12):
    a = 2 * math.pi * k / 12
    c, s_ = math.cos(a), math.sin(a)
    m = Matrix.Translation(Q(XF - 0.25, (RR * 0.5 + 0.35) * c, RZ + (RR * 0.5 + 0.35) * s_)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Diagonal((0.3 * S, (RR - 0.8) * S, 0.28 * S, 1))
    bmesh.ops.create_cube(rose, size=1.0, matrix=m)
disc_x(rose, XF - 0.32, XF + 0.3, 0.0, RZ, 2.15, 1.9)
disc_x(rose, XF - 0.45, XF + 0.3, 0.0, 26.0, 1.5, 1.0)            # the oculus in the gable
finish('roseWindow', rose, M['frame'], smooth_sides=False)
dk = bmesh.new()
disc_x(dk, XF - 0.15, XF + 0.3, 0.0, RZ, RR + 0.05)
disc_x(dk, XF - 0.15, XF + 0.3, 0.0, 26.0, 1.05)
finish('roseDark', dk, M['dark'], smooth_sides=False)
win(XF, 0.0, 0.0, 7.0, 9.4, (-1, 0), 'pointed', frame=True)
for y in (-1.5, 1.5):
    win(XF - 0.15, y, 0.0, 2.3, 6.6, (-1, 0), 'pointed')
win(XF - 0.15, 0.0, 6.9, 1.4, 1.6, (-1, 0), 'pointed')
# the round buttresses along the nave and their little flying arches
bt = bmesh.new()
for x in (-43.0, -29.0, -15.0):
    for sy in (-1, 1):
        bmesh.ops.create_cone(bt, cap_ends=True, cap_tris=False, segments=20, radius1=1.9 * S, radius2=1.9 * S, depth=(HN - 2.0 + 12.0) * S,
                              matrix=Matrix.Translation(Q(x, sy * 12.2, (HN - 2.0 - 12.0) / 2)))
        bmesh.ops.create_cone(bt, cap_ends=True, cap_tris=False, segments=20, radius1=2.05 * S, radius2=0.0, depth=2.8 * S,
                              matrix=Matrix.Translation(Q(x, sy * 12.2, HN - 2.0 + 1.4)))
        pts = arch_outline(1.15, 1.0, HN - 6.0, 3.4)
        add_prism(bt, [bt.verts.new(Q(x - 0.6, sy * 11.1 + u, z)) for u, z in pts], [bt.verts.new(Q(x + 0.6, sy * 11.1 + u, z)) for u, z in pts])
finish('buttresses', bt, M['pink'], smooth_sides=True)
for x in (-50.0, -36.0, -22.0, -8.0):
    win(x, -10.0, 6.5, 2.6, 10.0, (0, -1), 'pointed', frame=True)
    win(x, -10.0, 6.9, 1.9, 9.2, (0, -1), 'pointed')
for y in (-13.5, 13.5):
    win(0.0, y, 6.5, 2.4, 9.0, (-1, 0), 'pointed', frame=True)
    win(0.0, y, 6.9, 1.7, 8.2, (-1, 0), 'pointed')
win(6.5, -17.0, 5.0, 3.4, 11.0, (0, -1), 'pointed', frame=True)
win(6.5, -17.0, 5.4, 2.6, 10.2, (0, -1), 'pointed')
qbox(ch, 0.0, 13.0, -17.4, -17.0, HN + 0.6, HN + 1.0)
finish('upperChurch', ch, M['stone'], smooth_sides=False)
finish('churchRoofs', roofs, M['roofTile'], smooth_sides=False)

# ------------------------------------------------------------------ the bell tower
TX0, TX1, TY0, TY1, TH = 3.0, 12.0, -29.0, -20.0, 47.0
tw = bmesh.new()
qbox(tw, TX0, TX1, TY0, TY1, -14.0, TH)
for z in (12.0, 24.0, 35.0, TH - 1.0):
    qbox(tw, TX0 - 0.3, TX1 + 0.3, TY0 - 0.3, TY1 + 0.3, z, z + 0.55)
for cx, cy in ((TX0, TY0), (TX1, TY0), (TX0, TY1), (TX1, TY1)):          # the corner pilaster strips
    qbox(tw, cx - 0.7, cx + 0.7, cy - 0.7, cy + 0.7, -14.0, TH - 1.0)
finish('bellTower', tw, M['stone'], smooth_sides=False)
tr = bmesh.new()
bmesh.ops.create_cone(tr, cap_ends=True, cap_tris=False, segments=4, radius1=(9.0 + 2.0) / math.sqrt(2) * S, radius2=0.0, depth=4.5 * S,
                      matrix=Matrix.Translation(Q((TX0 + TX1) / 2, (TY0 + TY1) / 2, TH + 2.25)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
finish('bellTowerRoof', tr, M['roofTile'], smooth_sides=False)
for d in (-2.4, 0.0, 2.4):
    win((TX0 + TX1) / 2 + d, TY0, 37.0, 1.6, 7.0, (0, -1))
    win(TX0, (TY0 + TY1) / 2 + d, 37.0, 1.6, 7.0, (-1, 0))
for d in (-1.5, 1.5):
    win((TX0 + TX1) / 2 + d, TY0, 27.0, 1.3, 5.5, (0, -1))
    win(TX0, (TY0 + TY1) / 2 + d, 27.0, 1.3, 5.5, (-1, 0))
win((TX0 + TX1) / 2, TY0, 16.0, 1.0, 3.0, (0, -1))
win(TX0, (TY0 + TY1) / 2, 16.0, 1.0, 3.0, (-1, 0))

# ------------------------------------------------------------------ the Sacro Convento on its arcades
CX0, CX1, CY0, CY1 = 22.0, 70.0, -55.0, -39.0
cv = bmesh.new()
bmesh.ops.create_cube(cv, size=1.0, matrix=Matrix.Translation(P((CX0 + CX1) / 2, (CY0 + CY1) / 2, (UP + 12.0) / 2)) @ Matrix.Diagonal(((CX1 - CX0) * S, (CY1 - CY0) * S, (UP + 12.0) * S, 1)))
qbox(cv, 50.0, CX1, CY1 - 0.5, -14.0, -0.3, 12.0)                  # the wing running back
qbox(cv, CX0 - 0.4, CX1 + 0.4, CY0 - 0.4, CY1 + 0.4, -0.6, 0.0)    # the cornice over the arcades
n_arch = 7
bay = (CX1 - CX0) / n_arch
for k in range(n_arch + 1):                                           # the substructure's buttress piers
    xb = min(max(CX0 + k * bay, CX0 + 1.0), CX1 - 1.0)
    bmesh.ops.create_cube(cv, size=1.0, matrix=Matrix.Translation(P(xb, CY0 - 0.9, (UP - 1.0) / 2)) @ Matrix.Diagonal((2.0 * S, 1.8 * S, (UP - 1.0) * S, 1)))
for k in range(n_arch):
    xc = CX0 + (k + 0.5) * bay
    for z0, w, h in ((1.0, bay - 2.6, 17.0), (20.0, bay - 2.6, 11.0)):
        q = P(xc, CY0, z0)
        SPEC.append((q.x, q.y, q.z, w * S, h * S, (0, -1), 'round'))
    for z in (2.5, 7.0):
        win(xc - 1.5, CY0, z, 1.0, 1.8, (0, -1), 'rect')
        win(xc + 1.5, CY0, z, 1.0, 1.8, (0, -1), 'rect')
for z in (-22.0, -14.0, 2.5, 7.0):                                   # the west end's windows
    for y in (-51.0, -47.0, -43.0):
        if UP + z > 6.0:
            win(CX0, y, z, 1.1, 2.0, (-1, 0), 'rect')
finish('convent', cv, M['convent'], smooth_sides=False)
hip('conventRoof', M['roofTile'], CX0, CX1, CY0, CY1, 12.0, 4.8)
hip('conventWingRoof', M['roofTile'], 50.0, CX1, CY1 + 0.5, -14.0, 12.0, 4.6)

# ------------------------------------------------------------------ the town and the Rocca Maggiore
def ground_m(u, v):
    if v < -66.0:
        h = 0.4
    elif v < -36.0:
        t = (v + 66.0) / 30.0
        h = 0.4 + (UP - 0.4) * t * t * (3.0 - 2.0 * t)
    else:
        h = UP + 14.0 * sst(22.0, 85.0, v)
    d = math.hypot(u - RKX, v - RKY)
    h += 13.0 * (1.0 - sst(7.0, 26.0, d))
    r = math.hypot(u, v)
    return 0.4 + (h - 0.4) * (1.0 - sst(RC - 13.0, RC - 0.6, r))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


RKX, RKY = -40.0, 64.0
houses = [bmesh.new() for _ in HOUSE]
hroofs = []
spots = []
for tries in range(2000):
    if len(spots) >= 40:
        break
    u, v = rng.uniform(-84.0, 50.0), rng.uniform(20.0, 92.0)
    w, d = rng.uniform(6.0, 9.5), rng.uniform(6.0, 9.0)
    if math.hypot(u, v) + 7.0 > RC - 9.0 or math.hypot(u - RKX, v - RKY) < 21.0:
        continue
    if any(abs(u - a) < (w + c) / 2 + 1.5 and abs(v - b) < (d + e) / 2 + 1.5 for a, b, c, e in spots):
        continue
    spots.append((u, v, w, d))
hspec = []
for i, (u, v, w, d) in enumerate(spots):
    z0 = min(ground_m(u + sx * w / 2, v + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1)) - 1.0
    z1 = max(ground_m(u + sx * w / 2, v + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1)) + rng.choice((7.0, 8.5, 10.0, 11.5))
    bm_ = houses[i % len(houses)]
    bmesh.ops.create_cube(bm_, size=1.0, matrix=Matrix.Translation(P(u, v, (z0 + z1) / 2)) @ Matrix.Diagonal((w * S, d * S, (z1 - z0) * S, 1)))
    hroofs.append((u, v, w, d, z1))
    for fz in (z1 - 3.4, z1 - 6.6):
        for t in (-0.25, 0.25):
            q = P(u + w * t, v - d / 2, fz)
            hspec.append((q.x, q.y, q.z, 1.0 * S, 1.6 * S, (0, -1), 'rect'))
        q = P(u - w / 2, v, fz)
        hspec.append((q.x, q.y, q.z, 1.0 * S, 1.6 * S, (-1, 0), 'rect'))
for i, bm_ in enumerate(houses):
    finish(f'townHouses{i}', bm_, HOUSE[i], smooth_sides=False)
for i, (u, v, w, d, z1) in enumerate(hroofs):
    c = P(u, v, z1)
    if i % 3 == 0:
        hip_roof(f'houseRoof{i}', M['roofTile'], c.x, c.y, c.z, w * S, d * S, min(w, d) * 0.3 * S, over=0.5 * S)
    else:
        gable_roof(f'houseRoof{i}', M['roofTile'], c.x - w * S / 2, c.x + w * S / 2, c.y - d * S / 2, c.y + d * S / 2, c.z, min(w, d) * 0.32 * S,
                   over=0.5 * S, along='x' if (w > d) == (i % 2 == 0) else 'y')
rk = bmesh.new()
RKZ = ground_m(RKX, RKY) - 1.0
poly = [(RKX - 16.0, RKY - 9.0), (RKX + 13.0, RKY - 12.0), (RKX + 16.0, RKY + 6.0), (RKX - 6.0, RKY + 13.0), (RKX - 18.0, RKY + 4.0)]
for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
    L = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / L, (bx - ax) / L
    add_prism(rk, [rk.verts.new(P(x, y, RKZ)) for x, y in ((ax, ay), (bx, by), (bx - nx * 1.6, by - ny * 1.6), (ax - nx * 1.6, ay - ny * 1.6))],
              [rk.verts.new(P(x, y, RKZ + 10.0)) for x, y in ((ax, ay), (bx, by), (bx - nx * 1.6, by - ny * 1.6), (ax - nx * 1.6, ay - ny * 1.6))])
    n = max(1, int(L / 2.2))
    for k in range(n):
        t = (k + 0.5) / n
        mx, my = ax + (bx - ax) * t - nx * 0.8, ay + (by - ay) * t - ny * 0.8
        bmesh.ops.create_cube(rk, size=1.0, matrix=Matrix.Translation(P(mx, my, RKZ + 10.6)) @ Matrix.Rotation(math.atan2(by - ay, bx - ax), 4, 'Z') @ Matrix.Diagonal((1.1 * S, 1.6 * S, 1.2 * S, 1)))
for (x, y) in poly[:2] + poly[3:4]:
    bmesh.ops.create_cone(rk, cap_ends=True, cap_tris=False, segments=16, radius1=3.0 * S, radius2=2.8 * S, depth=14.0 * S, matrix=Matrix.Translation(P(x, y, RKZ + 7.0)))
bmesh.ops.create_cube(rk, size=1.0, matrix=Matrix.Translation(P(RKX + 2.0, RKY + 1.0, RKZ + 12.0)) @ Matrix.Diagonal((11.0 * S, 11.0 * S, 24.0 * S, 1)))
for j in range(4):                              # the keep's merlons
    t = -3.9 + 2.6 * j
    for mx, my in ((RKX + 2.0 + t, RKY + 1.0 - 4.9), (RKX + 2.0 + t, RKY + 1.0 + 4.9), (RKX + 2.0 - 4.9, RKY + 1.0 + t), (RKX + 2.0 + 4.9, RKY + 1.0 + t)):
        bmesh.ops.create_cube(rk, size=1.0, matrix=Matrix.Translation(P(mx, my, RKZ + 24.6)) @ Matrix.Diagonal((1.2 * S, 1.2 * S, 1.2 * S, 1)))
finish('rocca', rk, M['pink'], smooth_sides=False)
q = P(RKX + 2.0, RKY - 4.5, RKZ + 17.0)
hspec.append((q.x, q.y, q.z, 1.2 * S, 2.4 * S, (0, -1), 'rect'))
windows('townWindows', M['dark'], hspec, depth=0.005)

# ------------------------------------------------------------------ the ground
def ground(x, y):
    return ground_m(x / S - XO, y / S - YO) * S


def pick(z, nz, x, y):
    u, v = x / S - XO, y / S - YO
    if XF - 32.0 < u < XF - 2.0 and -24.0 < v < 24.0 and abs(z / S - UP) < 0.6:
        return 0 if (abs(v) < 17.0 and u < XF - 7.0 and u > XF - 28.0) else 2
    if -24.0 <= v < 22.0 and XF - 2.0 <= u < 24.0 and abs(z / S - UP) < 0.6:
        return 2
    if -36.0 <= v < 22.0 and abs(z / S - UP) < 0.6:
        return 0
    if v < -66.0:
        return 3
    return 1


terrain('ground', ground, [M['lawn'], M['slope'], M['sagrato'], M['field']], pick, rings=150, segs=360)
hd = bmesh.new()                                # the box hedges round the piazza's lawn
for x0, x1, y0, y1 in ((XF - 28.0, XF - 7.0, -17.4, -16.6), (XF - 28.0, XF - 7.0, 16.6, 17.4), (XF - 28.4, XF - 27.6, -17.4, 17.4)):
    bmesh.ops.create_cube(hd, size=1.0, matrix=Matrix.Translation(Q((x0 + x1) / 2, (y0 + y1) / 2, 0.45)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, 0.9 * S, 1)))
for k in range(3):                              # PAX, in box, as three little blocks
    x = XF - 22.5 + k * 5.5
    bmesh.ops.create_cube(hd, size=1.0, matrix=Matrix.Translation(Q(x, 0.0, 0.35)) @ Matrix.Diagonal((3.6 * S, 4.4 * S, 0.7 * S, 1)))
finish('hedges', hd, M['hedge'], smooth_sides=False)

# ------------------------------------------------------------------ olives, cypresses, visitors
olives = []
for tries in range(20000):
    if len(olives) >= 1800:
        break
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, 40.0)
    r = math.hypot(u, v)
    if r > RC - 5.0:
        continue
    if v > -36.0 and ground_m(u, v) > UP - 4.0:
        continue
    if CX0 - 3.0 < u < CX1 + 3.0 and CY0 - 4.0 < v:
        continue
    if v > -38.0 and u > XF - 32.0:
        continue
    if v < -66.0 and int((u + 200) / 9.0) % 3 == 0:
        continue
    z = ground_m(u, v)
    for k in range(3):
        rad = rng.uniform(1.6, 2.4)
        q = P(u + rng.uniform(-1.2, 1.2), v + rng.uniform(-1.2, 1.2), z + 2.8 + rng.uniform(0.0, 1.2))
        olives.append(((q.x, q.y, q.z), rad * S, 0.75))
blob_cloud('olives', M['olive'], olives, subdivisions=2)
for i, (u, v) in enumerate(((XF - 30.0, -21.0), (XF - 30.0, 21.0), (XF - 22.0, -21.0), (XF - 22.0, 21.0), (XF - 14.0, -21.0), (XF - 14.0, 21.0),
                            (-30.0, -34.0), (-15.0, -34.0), (5.0, -34.0), (14.0, -50.0), (-10.0, -62.0), (-50.0, -55.0), (-72.0, -40.0),
                            (78.0, -42.0), (-40.0, -70.0), (30.0, -70.0))):
    if math.hypot(u, v) > RC - 6.0:
        continue
    z = ground_m(u, v)
    lathe(f'cypress{i}', M['cypress2'], [(0.0, 0.0), (1.1 * S, 0.8 * S), (1.35 * S, 4.0 * S), (1.1 * S, 8.5 * S), (0.45 * S, 12.0 * S), (0.0, 13.5 * S)],
          P(u, v, z - 0.3), segs=14, smooth=True)
for i, (u, v, rot, shirt) in enumerate(((XF - 4.0, -3.0, 0.1, 'red'), (XF - 5.0, 2.5, 3.0, 'white'), (XF - 12.0, -12.0, 1.2, 'blue'),
                                        (XF - 30.0, 6.0, 4.0, 'yellow'), (-20.0, -26.0, 0.4, 'green'), (-8.0, -30.0, 2.6, 'denim'),
                                        (-40.0, -20.0, 1.8, 'white'), (XF - 9.0, 19.5, 0.9, 'red'))):
    z = ground_m(u, v)
    q = P(u, v, z)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

windows('portalFrames', M['frame'], FRAMES, depth=0.004)
windows('openings', M['dark'], SPEC, depth=0.006)

R = Matrix.Rotation(math.radians(8.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('assisi')

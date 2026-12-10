# The Iron Bridge in the high-quality look (hq.py), laid out in metres: the world's first cast-iron
# bridge, 1779, leaping the River Severn in one semicircular arch of 30 metres, its five ribs each of
# three concentric arcs tied by radial straps, the rings in the spandrels, the standards at its ends,
# the humped deck with its iron railings, in the oxide red it was first painted; the stone abutments,
# the toll house at the south end, the brick and slate houses of Ironbridge climbing the north bank,
# the wooded sides of the gorge, a coracle on the river, and people crossing.
# Run: blender -b --factory-startup -P ironbridge.py -- ironbridge-1024.png 1024 ironbridge.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1779)
S = 0.031                      # scene units per metre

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

M['castIron'] = material('castIronRed', '#6e3326', 0.42, vary='#5f2b20', vary_scale=20, metallic=0.55, bump=0.05)
M['abutment'] = ashlar('severnSandstone', '#b49a78', '#9c8262', '#c0a684', 1.2, 0.5)
M['brick'] = ashlar('shropshireBrick', '#9b4a36', '#b7a690', '#a6553f', 0.45, 0.2)
M['render'] = material('tollRender', '#ece5d6', 0.8, vary='#e2dac9', vary_scale=20, bump=0.1, bump_scale=300)
M['slateRoof'] = material('welshSlate', '#4f5560', 0.55, vary='#474c56', vary_scale=20, bump=0.25, bump_scale=500)
M['dark'] = material('openingDark', '#2a2a2d', 0.85)
M['severn'] = material('riverSevern', '#557061', 0.3, vary='#5f7a68', vary_scale=6, bump=0.08, bump_scale=60, coat=0.25)
M['bankGrass'] = material('gorgeGrass', '#6f9c46', 0.92, vary='#62903f', vary_scale=25, bump=0.35, bump_scale=600)
M['mud'] = material('riverBank', '#7a6a4c', 0.95, vary='#6b5c41', vary_scale=30, bump=0.4, bump_scale=500)
M['road'] = material('wharfageRoad', '#5f5e5c', 0.9, vary='#555452', vary_scale=40, bump=0.2, bump_scale=600)
M['wood4'] = material('gorgeWoods', '#3d6a33', 0.8, vary='#487839', vary_scale=40, bump=0.45, bump_scale=300)
M['wood5'] = material('gorgeWoodsLight', '#5a8640', 0.8, vary='#669248', vary_scale=40, bump=0.45, bump_scale=300)
M['coracle'] = material('coracleHide', '#3a2c22', 0.6)
bpy.data.objects['turf'].data.materials[0] = M['bankGrass']
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, 4.0
RC = (PLINTH_R - 0.006) / S
WL = 0.6                                        # the river's surface


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------ the iron arch
SPAN2 = 15.3                                    # half the span
CZ = WL + 0.8                                   # the arcs' centre: they spring a little above the water
ARCS = ((SPAN2 - 0.55, SPAN2), (16.25, 16.6), (17.15, 17.45))
RIBS = (-3.0, -1.5, 0.0, 1.5, 3.0)
T = 0.16                                        # half a rib's thickness


def deck_z(x):
    return CZ + 17.75 - 0.0036 * x * x


def arc_band(bm, r_in, r_out, y0, y1, a0, a1, n=56):
    rows = []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        c, s_ = math.cos(a), math.sin(a)
        rows.append([bm.verts.new(P(ri * c, y, CZ + ri * s_)) for ri, y in ((r_in, y0), (r_out, y0), (r_out, y1), (r_in, y1))])
    for k in range(n):
        for j in range(4):
            bm.faces.new((rows[k][j], rows[k][(j + 1) % 4], rows[k + 1][(j + 1) % 4], rows[k + 1][j]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))


def ring_y(bm, cx, cz, r_out, r_in, y0, y1, segs=28):
    pts = [(math.cos(2 * math.pi * k / segs), math.sin(2 * math.pi * k / segs)) for k in range(segs)]
    vo = [[bm.verts.new(P(cx + r_out * c, y, cz + r_out * s_)) for c, s_ in pts] for y in (y0, y1)]
    vi = [[bm.verts.new(P(cx + r_in * c, y, cz + r_in * s_)) for c, s_ in pts] for y in (y0, y1)]
    for k in range(segs):
        j = (k + 1) % segs
        bm.faces.new((vo[0][k], vo[0][j], vo[1][j], vo[1][k]))
        bm.faces.new((vi[0][j], vi[0][k], vi[1][k], vi[1][j]))
        bm.faces.new((vo[0][j], vo[0][k], vi[0][k], vi[0][j]))
        bm.faces.new((vo[1][k], vo[1][j], vi[1][j], vi[1][k]))


def rod(bm, a, b, w, t):
    a, b = Vector(a), Vector(b)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(*((a + b) / 2))) @ rot @ Matrix.Diagonal((w * S, t * S, d.length * S, 1)))


ir = bmesh.new()
for y in RIBS:
    y0, y1 = y - T, y + T
    for k, (ri, ro) in enumerate(ARCS):
        a0 = 0.0 if k == 0 else math.acos(SPAN2 / ro)
        arc_band(ir, ri, ro, y0, y1, a0, math.pi - a0)
    for sx in (-1, 1):                          # the standards at each end, up to the deck
        rod(ir, (sx * (SPAN2 - 0.25), y, CZ - 0.6), (sx * (SPAN2 - 0.25), y, deck_z(SPAN2) - 0.3), 0.5, 2 * T)
        rod(ir, (sx * (SPAN2 + 1.6), y, CZ + 4.0), (sx * (SPAN2 + 1.6), y, deck_z(SPAN2 + 1.6) - 0.3), 0.4, 2 * T)
    for k in range(1, 18):                      # the radial straps between the arcs
        a = math.pi * k / 18
        if abs(math.cos(a)) * ARCS[2][0] > SPAN2 - 0.3:
            continue
        c, s_ = math.cos(a), math.sin(a)
        rod(ir, (ARCS[0][1] * c, y, CZ + ARCS[0][1] * s_), (ARCS[2][0] * c, y, CZ + ARCS[2][0] * s_), 0.22, 2 * T * 0.9)
    for sx in (-1, 1):                          # the rings and the ogee bars in the spandrels
        cx = sx * 12.2
        top = deck_z(cx) - 0.45
        low = CZ + math.sqrt(ARCS[2][1] ** 2 - cx * cx)
        rr = (top - low) / 2 - 0.1
        ring_y(ir, cx, (top + low) / 2, rr, rr - 0.28, y - T * 0.9, y + T * 0.9)
        for xx in (sx * 9.6, sx * 7.4):
            lo = CZ + math.sqrt(ARCS[2][1] ** 2 - xx * xx)
            rod(ir, (xx, y, lo), (xx, y, deck_z(xx) - 0.3), 0.2, 2 * T * 0.9)
    for k in range(-14, 15):                    # the deck bearers along the rib's top
        xa, xb = k * 1.1, (k + 1) * 1.1
        rod(ir, (xa, y, deck_z(xa) - 0.45), (xb, y, deck_z(xb) - 0.45), 0.3, 2 * T)
for x in (-SPAN2 + 0.2, -9.0, -3.0, 3.0, 9.0, SPAN2 - 0.2):    # the cross ties between the ribs
    z = CZ + math.sqrt(max(0.0, ARCS[0][0] ** 2 - x * x)) - 0.25
    rod(ir, (x, RIBS[0], z), (x, RIBS[-1], z), 0.18, 0.18)
finish('ironArch', ir, M['castIron'], smooth_sides=False)
# the deck, its footways and the railings
dk, rl = bmesh.new(), bmesh.new()
XE = 21.5
N = 44
for k in range(N):
    xa, xb = -XE + 2 * XE * k / N, -XE + 2 * XE * (k + 1) / N
    za, zb = deck_z(xa), deck_z(xb)
    add_prism(dk, [dk.verts.new(P(xa, y, z)) for y, z in ((-3.75, za - 0.3), (3.75, za - 0.3), (3.75, za), (-3.75, za))],
              [dk.verts.new(P(xb, y, z)) for y, z in ((-3.75, zb - 0.3), (3.75, zb - 0.3), (3.75, zb), (-3.75, zb))])
finish('deck', dk, M['road'], smooth_sides=False)
for sy in (-1, 1):
    y = sy * 3.55
    for k in range(N):
        xa, xb = -XE + 2 * XE * k / N, -XE + 2 * XE * (k + 1) / N
        for dz in (0.15, 1.05):
            rod(rl, (xa, y, deck_z(xa) + dz), (xb, y, deck_z(xb) + dz), 0.08, 0.12)
        for j in range(3):
            x = xa + (xb - xa) * j / 3
            rod(rl, (x, y, deck_z(x)), (x, y, deck_z(x) + 1.1), 0.06, 0.06)
    for x in (-SPAN2 - 0.2, SPAN2 + 0.2):       # the pedestals where the railings meet the abutments
        rod(rl, (x, y, deck_z(x)), (x, y, deck_z(x) + 1.5), 0.45, 0.45)
finish('railings', rl, M['castIron'], smooth_sides=False)

# ------------------------------------------------------------------ the stone abutments, the toll house
ab = bmesh.new()
for sx in (-1, 1):
    x0, x1 = sorted((sx * (SPAN2 - 0.6), sx * (XE + 0.5)))
    zt = deck_z(XE) - 0.3
    bmesh.ops.create_cube(ab, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, 0.0, (zt - 1.5) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, 9.6 * S, (zt + 1.5) * S, 1)))
    bmesh.ops.create_cube(ab, size=1.0, matrix=Matrix.Translation(P(sx * (SPAN2 - 0.2), 0.0, CZ - 0.4)) @ Matrix.Diagonal((1.6 * S, 9.0 * S, 1.6 * S, 1)))
finish('abutments', ab, M['abutment'], smooth_sides=False)
SPEC = []


def win(x, y, z, w, h, n, shape='rect'):
    q = P(x, y, z)
    SPEC.append((q.x, q.y, q.z, w * S, h * S, n, shape))


TX0, TX1, TY0, TY1 = -32.0, -25.5, 5.0, 11.0
TZ = deck_z(XE) - 0.3
tl = bmesh.new()
bmesh.ops.create_cube(tl, size=1.0, matrix=Matrix.Translation(P((TX0 + TX1) / 2, (TY0 + TY1) / 2, TZ + 2.7)) @ Matrix.Diagonal(((TX1 - TX0) * S, (TY1 - TY0) * S, 6.6 * S, 1)))
finish('tollHouse', tl, M['render'], smooth_sides=False)
c = P((TX0 + TX1) / 2, (TY0 + TY1) / 2, TZ + 6.0)
hip_roof('tollRoof', M['slateRoof'], c.x, c.y, c.z, (TX1 - TX0) * S, (TY1 - TY0) * S, 2.6 * S, over=0.4 * S)
for x in (TX0 + 1.8, TX1 - 1.8):
    win(x, TY0, TZ + 0.8, 1.0, 1.7, (0, -1))
    win(x, TY0, TZ + 3.7, 1.0, 1.5, (0, -1))
win(TX1, (TY0 + TY1) / 2, TZ + 0.1, 1.1, 2.2, (1, 0))
win(TX0, (TY0 + TY1) / 2, TZ + 3.7, 1.0, 1.5, (-1, 0))

# ------------------------------------------------------------------ the gorge
def bank_x(v):
    return 14.0 + 1.2 * math.sin(v * 0.07 + 0.5)


ROAD = deck_z(XE) - 0.3


def ground_m(u, v):
    a = abs(u)
    b = bank_x(v)
    if a < b:
        h = WL
    elif a < b + 6.0:
        h = WL + (ROAD - WL) * sst(b, b + 6.0, a)
    elif a < 29.0:
        h = ROAD
    else:
        h = ROAD + 9.0 * sst(29.0, 44.0, a) + 2.0 * math.sin(v * 0.09) * sst(29.0, 40.0, a)
    r = math.hypot(u + XO, v + YO)
    return WL + (h - WL) * (1.0 - sst(RC - 6.0, RC - 0.4, r))


def ground(x, y):
    return ground_m(x / S - XO, y / S - YO) * S


def pick(z, nz, x, y):
    u, v = x / S - XO, y / S - YO
    a = abs(u)
    b = bank_x(v)
    if a < b - 0.3 and z / S < WL + 0.2:
        return 1
    if a < b + 1.6:
        return 2
    if a < 29.0 and abs(v) < 4.4:
        return 3
    if 20.0 < u < 29.0 and nz > 0.9 and abs(v) < 34.0:
        return 3
    return 0


terrain('gorge', ground, [M['bankGrass'], M['severn'], M['mud'], M['road']], pick, rings=140, segs=360)

# ------------------------------------------------------------------ Ironbridge's houses on the north bank
HOUSE = [ashlar(f'ironbridgeHouse{i}', c, m, v, 0.45, 0.2) for i, (c, m, v) in
         enumerate((('#9b4a36', '#b7a690', '#a6553f'), ('#a65a40', '#bba993', '#b2654a'), ('#8e4433', '#b0a08a', '#99503d')))]
HOUSE.append(material('ironbridgeRendered', '#ebe3d2', 0.8, vary='#e0d8c6', vary_scale=20, bump=0.1, bump_scale=300))
hb = [bmesh.new() for _ in HOUSE]
roofs = []
rows_ = ((24.0, -36.0, 30.0, 0.0), (32.5, -34.0, 30.0, 1.0))
k = 0
for (x0, ya, yb, off) in rows_:
    y = ya
    while y < yb:
        w = rng.uniform(5.0, 7.0)
        if abs(y + w / 2) < 7.0 and x0 < 30:
            y += w
            continue
        d = rng.uniform(5.5, 6.5)
        lo = min(ground_m(x0 + dd, y + ww) for dd in (0.0, d) for ww in (0.0, w))
        g = lo - 2.0
        h = lo + rng.choice((6.0, 7.0, 8.5))
        if math.hypot(x0 + d + XO, y + w + YO) > RC - 3.5 or math.hypot(x0 + d + XO, y + YO) > RC - 3.5:
            y += w
            continue
        bm_ = hb[k % len(hb)]
        bmesh.ops.create_cube(bm_, size=1.0, matrix=Matrix.Translation(P(x0 + d / 2, y + w / 2 - 0.1, (g + h) / 2)) @ Matrix.Diagonal((d * S, (w - 0.2) * S, (h - g) * S, 1)))
        roofs.append((x0, x0 + d, y, y + w - 0.2, h))
        for z in (h - 2.6, h - 5.4):
            if z > lo + 0.4:
                for t in (0.3, 0.7):
                    win(x0, y + w * t, z, 0.9, 1.5, (-1, 0))
        k += 1
        y += w
for i, bm_ in enumerate(hb):
    finish(f'houses{i}', bm_, HOUSE[i], smooth_sides=False)
rb = bmesh.new()
for (xa, xb, ya, yb, h) in roofs:
    ym = (ya + yb) / 2
    add_prism(rb, [rb.verts.new(P(x, y, z)) for x, y, z in ((xa - 0.4, ya, h), (xb + 0.4, ya, h), ((xa + xb) / 2, ya, h + 2.6))],
              [rb.verts.new(P(x, y, z)) for x, y, z in ((xa - 0.4, yb, h), (xb + 0.4, yb, h), ((xa + xb) / 2, yb, h + 2.6))])
finish('houseRoofs', rb, M['slateRoof'], smooth_sides=False)

# ------------------------------------------------------------------ the woods, a coracle, people
crowns, crowns2 = [], []
for tries in range(30000):
    if len(crowns) + len(crowns2) >= 240:
        break
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if math.hypot(u + XO, v + YO) > RC - 4.0:
        continue
    a = abs(u)
    if a < bank_x(v) + 1.5:
        continue
    if a < 29.0 and abs(v) < 10.0:
        continue
    if -34.0 < u < 26.0 and v < 12.0:            # keep the arch in view
        continue
    if 20.0 < u < 40.0:
        continue
    if -36.0 < u < -20.0 and 0.0 < v < 16.0:
        continue
    if a < 29.0 and rng.random() < 0.6:
        continue
    rad = rng.uniform(3.0, 4.4)
    q = P(u, v, ground_m(u, v) + rad * 0.85 + rng.uniform(1.0, 3.0))
    (crowns if rng.random() < 0.65 else crowns2).append(((q.x, q.y, q.z), rad * S, rng.uniform(0.8, 0.95)))
for tries in range(4000):                       # low shrubs on the banks in front of the arch
    if len(crowns2) >= 120 + 0 and tries > 3000:
        break
    u, v = rng.uniform(-30.0, 22.0), rng.uniform(-RC, -12.0)
    a = abs(u)
    if a < bank_x(v) + 1.0 or math.hypot(u + XO, v + YO) > RC - 3.0 or rng.random() < 0.7:
        continue
    rad = rng.uniform(1.2, 2.0)
    q = P(u, v, ground_m(u, v) + rad * 0.6)
    crowns2.append(((q.x, q.y, q.z), rad * S, 0.8))
blob_cloud('woods', M['wood4'], crowns, subdivisions=2)
blob_cloud('woodsLight', M['wood5'], crowns2, subdivisions=2)
q = P(-4.0, -20.0, WL)
lathe('coracle', M['coracle'], [(0.0, 0.0), (0.75 * S, 0.08 * S), (0.85 * S, 0.35 * S), (0.8 * S, 0.45 * S)], q, segs=20, sx=1.0, sy=0.85)
person('coracleMan', q.x, q.y + 0.0, 1.2, 'white', scale=1.3 * S / 0.075, z=q.z + 0.1 * S)
for i, (x, y, rot, shirt) in enumerate(((-6.0, -1.5, 0.0, 'red'), (2.5, 1.2, 3.1, 'blue'), (8.0, -1.0, 0.1, 'yellow'), (-11.0, 1.8, 3.2, 'white'),
                                        (-27.0, 2.0, 1.2, 'green'), (26.0, -2.0, 2.0, 'denim'), (28.0, 2.5, 4.0, 'red'))):
    person(f'walker{i}', P(x, y, 0).x, P(x, y, 0).y, rot, shirt, scale=1.75 * S / 0.075, z=P(0, 0, deck_z(min(abs(x), XE)) if abs(x) < XE else ROAD).z)

windows('openings', M['dark'], SPEC, depth=0.005)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('ironbridge')

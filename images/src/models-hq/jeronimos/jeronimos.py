# The Jerónimos Monastery in the high-quality look (hq.py), laid out in metres (its long front drawn
# shorter, to fit): Lisbon's Manueline monastery at Belém in pale lioz limestone: the church of Santa
# Maria at the east end, its tall south wall between buttresses crowned with pinnacles, its great
# windows and the carved south portal climbing in tiers of niches to a pinnacle over its twin doors;
# the bell tower at the church's west end under its dome and lantern; the long two-storey wing with
# its rows of arched windows between little pinnacled buttresses, and the western pavilion's tower and
# spire; the two-storey cloister behind; the pavement and the road along the front, and the gardens
# of the Praça do Império in front, their lawns and hedges round the great round fountain; trees, and
# visitors.
# Run: blender -b --factory-startup -P jeronimos.py -- jeronimos-1024.png 1024 jeronimos.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1502)
S = 0.016                       # scene units per metre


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


M['lioz'] = ashlar('liozStone', '#ede4cf', '#d2c5a8', '#e3d8bf', 1.3, 0.6)
M['carved'] = material('carvedLioz', '#e6dbc2', 0.8, vary='#d8cbad', vary_scale=40, bump=0.9, bump_scale=900)
M['road'] = material('roadAsphalt', '#5d6064', 0.9, vary='#55585c', vary_scale=8, bump=0.15, bump_scale=400)
M['hedge'] = material('boxHedge', '#3f6b35', 0.85, vary='#365f2e', vary_scale=20, bump=0.5, bump_scale=200)
M['dark'] = material('recessDark', '#3a332c', 0.7)
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = -17.0, -8.0              # the plan's middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def W(x, y, z, w, h, normal, shape):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def prism_x(bm, x0, x1, prof):
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in prof], [bm.verts.new(P(x1, y, z)) for y, z in prof])


def roof_x(bm, x0, x1, ya, yb, ze, zr, t=0.3, over=0.5):
    """A low pitched roof along x over ya..yb."""
    ym = (ya + yb) / 2
    slope = (zr - ze) / (ym - ya)
    for ye in (ya - over, yb + over):
        prism_x(bm, x0, x1, [(ye, ze - slope * over), (ym, zr), (ym, zr + t), (ye, ze - slope * over + t)])


def roof_y(bm, y0, y1, xa, xb, ze, zr, t=0.3, over=0.5):
    """A low pitched roof along y over xa..xb."""
    xm = (xa + xb) / 2
    slope = (zr - ze) / (xm - xa)
    for xe in (xa - over, xb + over):
        prof = [(xe, ze - slope * over), (xm, zr), (xm, zr + t), (xe, ze - slope * over + t)]
        add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in prof], [bm.verts.new(P(x, y1, z)) for x, z in prof])


def strip(bm, x0, x1, y0, y1, z0, z1, margin=1.0):
    """A box along x, cut where the base's rim would cut it."""
    yy = max(abs(y0 + YO), abs(y1 + YO))
    half = math.sqrt(max(0.0, (RC - margin) ** 2 - yy ** 2))
    a, b = max(x0, -half - XO), min(x1, half - XO)
    if b > a:
        mbox(bm, a, b, y0, y1, z0, z1)


def pinnacle(bm, x, y, z, r, h):
    """A pinnacle: a little square shaft and its spire."""
    mbox(bm, x - r, x + r, y - r, y + r, z, z + h * 0.35)
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=r * 1.05 * S, radius2=0.0, depth=h * 0.65 * S,
                          matrix=Matrix.Translation(P(x, y, z + h * 0.35 + h * 0.325)))


SOUTH = (0.0, -1.0)
walls, carved, roofs = bmesh.new(), bmesh.new(), bmesh.new()
specs, dark = [], []

# ------------------------------------------------------------------ the church
CX0, CX1, CY1 = 40.0, 92.0, 38.0
CH = 26.0
mbox(walls, CX0, CX1, 0.0, CY1, 0.0, CH)
mbox(walls, CX0 - 0.3, CX1 + 0.3, -0.3, CY1 + 0.3, CH, CH + 1.2)       # the cornice and balustrade
roof_x(roofs, CX0, CX1, 0.0, CY1, CH + 1.2, CH + 4.2)
mbox(walls, CX1, 106.0, 6.0, 32.0, 0.0, 23.0)                           # the chancel
mbox(walls, CX1, 106.3, 5.7, 32.3, 23.0, 24.0)
roof_x(roofs, CX1, 106.3, 6.0, 32.0, 24.0, 28.0)
for x in (41.2, 48.0, 54.8, 75.2, 82.0, 88.8, 104.8):                   # the buttresses and their pinnacles
    y0 = 6.0 if x > CX1 else 0.0
    mbox(carved, x - 0.9, x + 0.9, y0 - 2.2, y0, 0.0, CH - 1.0 if x < CX1 else 21.5)
    pinnacle(carved, x, y0 - 1.1, CH - 1.0 if x < CX1 else 21.5, 0.75, 6.5)
for x in (44.6, 51.4, 78.6, 85.4):
    specs.append(W(x, 0.0, 9.5, 3.4, 11.5, SOUTH, 'round'))
for x in (97.0, 101.5):
    specs.append(W(x, 6.0, 9.0, 2.6, 9.0, SOUTH, 'round'))
for x in range(int(CX0) + 2, int(CX1) - 1, 4):                          # pinnacles along the balustrade
    pinnacle(carved, float(x), 0.4, CH + 1.2, 0.35, 2.8)
# the south portal, rising in tiers of niches to its pinnacle
PX0, PX1 = 60.0, 70.0
mbox(carved, PX0 + 0.5, PX1 - 0.5, -1.4, 0.0, 0.0, 27.0)
add_prism(carved, [carved.verts.new(P(x, -1.4, z)) for x, z in ((PX0 + 0.5, 27.0), (PX1 - 0.5, 27.0), ((PX0 + PX1) / 2, 31.0))],
          [carved.verts.new(P(x, 0.0, z)) for x, z in ((PX0 + 0.5, 27.0), (PX1 - 0.5, 27.0), ((PX0 + PX1) / 2, 31.0))])
for x in (PX0 - 0.2, PX1 + 0.2):
    mbox(carved, x - 0.8, x + 0.8, -2.2, 0.0, 0.0, 29.0)
    pinnacle(carved, x, -1.1, 29.0, 0.7, 6.0)
mbox(carved, (PX0 + PX1) / 2 - 1.0, (PX0 + PX1) / 2 + 1.0, -1.9, -0.6, 27.0, 33.0)
pinnacle(carved, (PX0 + PX1) / 2, -1.25, 33.0, 0.9, 7.0)
mbox(carved, (PX0 + PX1) / 2 - 0.45, (PX0 + PX1) / 2 + 0.45, -2.0, -1.4, 0.0, 7.6)     # the pillar between the doors
dark.append(W((PX0 + PX1) / 2, -1.4, 0.0, 6.0, 7.2, SOUTH, 'round'))
for z in (9.5, 15.0, 20.5):
    for dx in (-3.0, 0.0, 3.0):
        dark.append(W((PX0 + PX1) / 2 + dx, -1.4, z, 1.3, 3.4, SOUTH, 'round'))
dark.append(W((PX0 + PX1) / 2, -1.4, 26.0, 1.4, 3.2, SOUTH, 'pointed'))

# ------------------------------------------------------------------ the bell tower at the church's west end
TX0, TX1, TY0, TY1 = 32.0, 40.0, -1.0, 7.0
mbox(walls, TX0, TX1, TY0, TY1, 0.0, 33.0)
mbox(walls, TX0 - 0.4, TX1 + 0.4, TY0 - 0.4, TY1 + 0.4, 33.0, 34.0)
for (nx, ny) in ((0, -1), (-1, 0)):
    for z, h in ((27.0, 5.0), (17.0, 3.0)):
        dark.append(W((TX0 + TX1) / 2 + nx * 4.0, (TY0 + TY1) / 2 + ny * 4.0, z, 2.0, h, (nx, ny), 'round'))
tc = P((TX0 + TX1) / 2, (TY0 + TY1) / 2, 34.0)
lathe('towerDome', M['lioz'], [(r * S, q * S) for r, q in ((0.0, 0.0), (3.6, 0.0), (3.6, 3.2), (3.9, 3.4), (3.9, 3.8), (3.4, 4.0), (3.2, 5.6), (2.6, 7.4), (1.6, 8.6), (0.9, 9.0), (0.9, 10.6), (0.5, 10.8), (0.0, 13.0))], tc, segs=8, smooth=False)

# ------------------------------------------------------------------ the long wing and the western pavilion
WX0, WX1, WD, WH = -70.0, 32.0, 14.0, 15.0
mbox(walls, WX0, WX1, 0.0, WD, 0.0, WH)
mbox(walls, WX0 - 0.3, WX1, -0.3, WD + 0.3, WH, WH + 0.9)
roof_x(roofs, WX0, WX1, 0.0, WD, WH + 0.9, WH + 4.0)
for k in range(19):
    x = WX0 + 3.0 + k * 5.4
    if -39.5 < x < -20.5:
        continue
    for z in (2.4, 8.6):
        specs.append(W(x, 0.0, z, 2.0, 3.6, SOUTH, 'round'))
    xb = x + 2.7
    if xb < WX1 - 1 and not (-39.5 < xb < -20.5):
        mbox(carved, xb - 0.4, xb + 0.4, -0.8, 0.0, 0.0, WH + 0.9)
        pinnacle(carved, xb, -0.4, WH + 0.9, 0.38, 2.6)
QX0, QX1 = -39.0, -21.0                                                  # the western pavilion
mbox(walls, QX0, QX1, -3.0, WD + 1.0, 0.0, 19.0)
mbox(walls, QX0 - 0.3, QX1 + 0.3, -3.3, WD + 1.3, 19.0, 20.0)
for x in (QX0 + 0.2, QX1 - 0.2):
    mbox(carved, x - 0.9, x + 0.9, -4.0, -2.0, 0.0, 20.0)
    pinnacle(carved, x, -3.0, 20.0, 0.75, 5.0)
mbox(walls, -34.5, -25.5, 0.5, 9.5, 20.0, 31.0)                          # its tower
mbox(walls, -34.8, -25.2, 0.2, 9.8, 31.0, 32.0)
bmesh.ops.create_cone(roofs, cap_ends=True, cap_tris=False, segments=4, radius1=6.6 * S, radius2=0.0, depth=10.0 * S,
                      matrix=Matrix.Translation(P(-30.0, 5.0, 37.0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
for x in (QX0 + 4.0, (QX0 + QX1) / 2, QX1 - 4.0):
    dark.append(W(x, -3.0, 0.0, 2.6, 5.0, SOUTH, 'round') if x == (QX0 + QX1) / 2 else W(x, -3.0, 2.4, 2.0, 3.6, SOUTH, 'round'))
    specs.append(W(x, -3.0, 9.0, 2.2, 4.2, SOUTH, 'round'))
    specs.append(W(x, -3.0, 14.4, 1.6, 2.8, SOUTH, 'round'))
specs.append(W(-30.0, 0.5, 23.5, 2.4, 4.5, SOUTH, 'round'))
specs.append(W(WX0, 7.0, 8.6, 2.0, 3.6, (-1, 0), 'round'))
specs.append(W(WX0, 7.0, 2.4, 2.0, 3.6, (-1, 0), 'round'))

# ------------------------------------------------------------------ the cloister behind
KX0, KX1, KY0, KY1 = -2.0, 38.0, 14.0, 54.0
for x0, x1, y0, y1 in ((KX0, KX1, KY0, KY0 + 8.0), (KX0, KX1, KY1 - 8.0, KY1), (KX0, KX0 + 8.0, KY0, KY1), (KX1 - 8.0, KX1, KY0, KY1)):
    mbox(walls, x0, x1, y0, y1, 0.0, 13.0)
    mbox(walls, x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, 13.0, 13.8)
for k in range(6):                                                       # the arcades round the court
    x = KX0 + 10.5 + k * 3.8
    for z in (1.0, 7.4):
        dark.append(W(x, KY1 - 8.0, z, 2.6, 4.2, (0, -1), 'round'))
    y = KY0 + 10.5 + k * 3.8
    for z in (1.0, 7.4):
        dark.append(W(KX1 - 8.0, y, z, 2.6, 4.2, (-1, 0), 'round'))
for y0, y1 in ((KY0, KY0 + 8.0), (KY1 - 8.0, KY1)):
    roof_x(roofs, KX0, KX1, y0, y1, 13.8, 16.0)
for x0, x1 in ((KX0, KX0 + 8.0), (KX1 - 8.0, KX1)):
    roof_y(roofs, KY0 + 8.0, KY1 - 8.0, x0, x1, 13.8, 16.0)

finish('monastery', walls, M['lioz'], smooth_sides=False)
finish('carving', carved, M['carved'], smooth_sides=False)
finish('roofs', roofs, M['terracotta'], smooth_sides=False)
glazed('windows', specs, M['carved'])
windows('recesses', M['dark'], dark, depth=0.008)

# ------------------------------------------------------------------ the pavement, the road and the gardens of the Praça do Império
pave, road, hedges = bmesh.new(), bmesh.new(), bmesh.new()
strip(pave, -200, 200, -7.0, 0.0, 0.0, 0.15)
strip(road, -200, 200, -17.0, -7.0, 0.0, 0.08)
strip(pave, -200, 200, -21.0, -17.0, 0.0, 0.15)
GX = 0.0                                                                  # the garden's axis
FY = -52.0                                                                # the fountain
mbox(pave, GX - 4.0, GX + 4.0, -79.0, -21.0, 0.0, 0.1)
strip(pave, -200, 200, FY - 3.0, FY + 3.0, 0.0, 0.1)
annulus('fountainWalk', M['paving'], 19.0 * S, 13.0 * S, Z0, Z0 + 0.12 * S, segs=96, center=((GX + XO) * S, (FY + YO) * S))
for sx in (-1, 1):                                                        # the parterres' box hedges
    for y0, y1 in ((-46.0, -24.0), (-80.0, -58.0)):
        x_in, x_out = GX + sx * 6.0, GX + sx * 46.0
        a, b = sorted((x_in, x_out))
        for yy in (y0, y1):
            strip(hedges, a, b, yy - 0.5, yy + 0.5, 0.0, 1.0, margin=3.0)
        for xx in (a, b):
            if math.hypot(xx + XO, max(abs(y0 + YO), abs(y1 + YO))) < RC - 3.0:
                mbox(hedges, xx - 0.5, xx + 0.5, y0, y1, 0.0, 1.0)
finish('pavement', pave, M['paving'], smooth_sides=False)
finish('road', road, M['road'], smooth_sides=False)
finish('hedges', hedges, M['hedge'], smooth_sides=False)
fc = P(GX, FY, 0.0)
lathe('fountainBasin', M['lioz'], [(r * S, q * S) for r, q in ((0.0, 0.0), (11.0, 0.0), (11.0, 0.9), (10.2, 0.9), (10.2, 0.3), (0.0, 0.3))], fc, segs=96)
cylinder('fountainWater', M['water'], 10.2 * S, 0.45 * S, fc, segs=96)
lathe('fountainTiers', M['carved'], [(r * S, q * S) for r, q in ((0.0, 0.0), (2.2, 0.0), (1.4, 0.8), (0.9, 2.6), (3.8, 3.2), (3.8, 3.6), (0.7, 3.8), (0.6, 5.6), (2.0, 6.0), (2.0, 6.3), (0.4, 6.5), (0.35, 7.6), (0.7, 8.0), (0.0, 8.6))], fc, segs=32, smooth=True)
spots = [(float(x), -26.0) for x in range(-66, 100, 13) if abs(x - GX) > 9.0]     # a row along the road
spots += [(sx * 38.0, -35.0) for sx in (-1, 1)] + [(sx * xx, -69.0) for sx in (-1, 1) for xx in (22.0, 38.0)]   # in the parterres
for x0, x1 in ((-70.0, -50.0), (50.0, 70.0)):                             # and a few at the gardens' sides
    for _ in range(400):
        if sum(1 for a, b in spots if x0 - 6 < a < x1 + 6 and b < -30) >= 4:
            break
        x, y = rng.uniform(x0, x1), rng.uniform(-80.0, -34.0)
        if all(math.hypot(x - a, y - b) > 11.0 for a, b in spots):
            spots.append((x, y))
spots = [(x, y) for x, y in spots if math.hypot(x + XO, y + YO) < RC - 6.0]
for k, (x, y) in enumerate(spots):
    q = P(x, y, 0.0)
    tree(f'tree{k}', q.x, q.y, h=rng.uniform(9.0, 12.0) * S, r=rng.uniform(3.2, 4.2) * S, mat='leaf' if k % 3 else 'leafDark')
for k, (x, y, rot, shirt) in enumerate(((-10.0, -3.0, 0.3, 'red'), (-6.0, -4.5, 2.8, 'blue'), (20.0, -2.5, 1.2, 'white'), (55.0, -4.0, 0.0, 'yellow'),
                                        (63.0, -5.0, 0.4, 'green'), (66.5, -4.0, 2.6, 'red'), (-45.0, -4.0, 1.6, 'denim'), (2.0, -30.0, 0.2, 'white'),
                                        (-1.5, -40.0, 3.0, 'blue'), (14.0, -52.0, 1.5, 'red'), (-15.0, -53.0, 1.8, 'yellow'), (1.5, -70.0, 0.1, 'white'))):
    q = P(x, y, 0.15)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('jeronimos')

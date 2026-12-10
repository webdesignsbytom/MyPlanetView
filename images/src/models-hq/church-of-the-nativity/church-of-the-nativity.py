# The Church of the Nativity in the high-quality look (hq.py), laid out in metres (the convents drawn
# closer, to fit): Bethlehem's basilica over the grotto where Jesus was born, in pale limestone on
# Manger Square's flagstones, paved to the edge: the narthex's plain, fortress-like west front with its
# buttresses, the tiny Door of Humility in the outline of the blocked Crusader arch and, round that, of
# Justinian's great doorway; the long nave behind under its grey lead roof, its clerestory's arched
# windows over the aisles' lower roofs; the transept and the rounded apses of the east end, each under
# its half-cone of lead; the Franciscans' bell tower with its cross, their convent and St Catherine's
# church to the north; the Armenian and Greek convents' walls to the south; the town's stone houses
# behind; olive trees in planters on the square, lamps, and visitors.
# Run: blender -b --factory-startup -P church-of-the-nativity.py -- church-of-the-nativity-1024.png 1024 church-of-the-nativity.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(326)
S = 0.027                       # scene units per metre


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


M['stone'] = ashlar('nativityStone', '#ddcfae', '#bfb090', '#d0c19e', 1.1, 0.5)
M['front'] = ashlar('nativityFront', '#d5c5a2', '#b4a484', '#c8b893', 0.85, 0.42)      # the west front's older, smaller blocks
M['square'] = ashlar('mangerSquare', '#e3dbc9', '#b9ad97', '#d6ccb7', 1.5, 1.5)
M['voussoir'] = material('voussoirs', '#c2b08b', 0.85, vary='#b6a480', vary_scale=10, bump=0.2, bump_scale=200)
M['infill'] = material('infillStone', '#d9cba9', 0.88, vary='#cdbe9b', vary_scale=10, bump=0.25, bump_scale=220)
M['leadRoof'] = material('leadRoof', '#8f979d', 0.5, vary='#838b91', vary_scale=12, bump=0.08, bump_scale=200, metallic=0.25)
M['dark'] = material('doorDark', '#2a221c', 0.6)
M['olive'] = material('oliveLeaf', '#7f9160', 0.85, vary='#6f8254', vary_scale=14, bump=0.4, bump_scale=90)
M['planter'] = material('planterStone', '#cdbf9f', 0.85, vary='#c1b393', vary_scale=10, bump=0.2, bump_scale=200)
M['tank'] = material('waterTank', '#2d2f33', 0.5)
bpy.data.objects['turf'].data.materials[0] = M['paving']          # the square's stone to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = -1.5, 0.0                # the buildings' middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def W(x, y, z, w, h, normal, shape):
    """A window spec for windows() and glazed(), in metres."""
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def prism_x(bm, x0, x1, prof):
    """A solid along x from a (y, z) outline."""
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in prof], [bm.verts.new(P(x1, y, z)) for y, z in prof])


def prism_y(bm, y0, y1, prof):
    """A solid along y from an (x, z) outline."""
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in prof], [bm.verts.new(P(x, y1, z)) for x, z in prof])


def roof_x(bm, x0, x1, ya, yb, ze, zr, t=0.35, over=0.6):
    """A pitched roof along x over ya..yb: eaves at ze, the ridge at zr."""
    ym = (ya + yb) / 2
    slope = (zr - ze) / (ym - ya)
    for ye in (ya - over, yb + over):
        ze2 = ze - slope * over
        prism_x(bm, x0, x1, [(ye, ze2), (ym, zr), (ym, zr + t), (ye, ze2 + t)])


def roof_y(bm, y0, y1, xa, xb, ze, zr, t=0.35, over=0.6):
    """A pitched roof along y over xa..xb."""
    xm = (xa + xb) / 2
    slope = (zr - ze) / (xm - xa)
    for xe in (xa - over, xb + over):
        ze2 = ze - slope * over
        prism_y(bm, y0, y1, [(xe, ze2), (xm, zr), (xm, zr + t), (xe, ze2 + t)])


def apse(name, cx, cy, out, r=5.0, h=11.0, rise=3.8):
    """A rounded apse on a wall, bulging towards `out` (a direction), under its half-cone of lead."""
    a0 = math.atan2(out[1], out[0])
    ring = [(cx + r * math.cos(a0 + math.pi * (k / 16 - 0.5)), cy + r * math.sin(a0 + math.pi * (k / 16 - 0.5))) for k in range(17)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(x, y, 0.0)) for x, y in ring], [bm.verts.new(P(x, y, h)) for x, y in ring])
    finish(name, bm, M['stone'], smooth_sides=False)
    ro = r + 0.5
    bm = bmesh.new()
    apex = bm.verts.new(P(cx, cy, h + rise))
    rim = [bm.verts.new(P(cx + ro * math.cos(a0 + math.pi * (k / 16 - 0.5)), cy + ro * math.sin(a0 + math.pi * (k / 16 - 0.5)), h - 0.4)) for k in range(17)]
    for a, b in zip(rim, rim[1:]):
        bm.faces.new((a, b, apex))
    finish(name + 'Roof', bm, M['leadRoof'], smooth_sides=False)
    glazed(name + 'Windows', [W(cx + r * math.cos(a0 + d), cy + r * math.sin(a0 + d), 5.0, 1.0, 2.0, (math.cos(a0 + d), math.sin(a0 + d)), 'round') for d in (-0.7, 0.0, 0.7)], M['front'])


# the flagstones of Manger Square and the courtyards, laid with the church
cylinder('mangerSquare', M['square'], PLINTH_R - 0.006, 0.003, (0, 0, G + 0.0006), segs=128)

# ------------------------------------------------------------------ the narthex and its west front
NX0, NX1, NY = -30.0, -24.0, 14.0
NH = 11.5
bm = bmesh.new()
mbox(bm, NX0, NX1, -NY, NY, 0.0, NH)
mbox(bm, NX0 - 0.15, NX1, -NY - 0.15, NY + 0.15, NH, NH + 0.5)         # the coping
finish('narthex', bm, M['front'], smooth_sides=False)
bm = bmesh.new()
for yb in (-9.5, 6.0, 12.4):                                          # the great sloping buttresses
    prism_y(bm, yb - 1.1, yb + 1.1, [(NX0 + 0.1, 0.0), (NX0 - 2.6, 0.0), (NX0 - 0.6, 9.0), (NX0 + 0.1, 9.0)])
finish('buttresses', bm, M['front'], smooth_sides=False)
FW = (-1.0, 0.0)                                                      # the west front's outward normal
windows('justinianDoor', M['voussoir'], [W(NX0, 0.0, 6.0, 5.6, 0.8, FW, 'rect'), W(NX0, -2.5, 0.0, 0.6, 6.0, FW, 'rect'), W(NX0, 2.5, 0.0, 0.6, 6.0, FW, 'rect')], depth=0.012)
windows('crusaderArch', M['voussoir'], [W(NX0, 0.0, 0.0, 3.2, 5.6, FW, 'pointed')], depth=0.01)
windows('crusaderInfill', M['infill'], [W(NX0, 0.0, 0.0, 2.4, 4.9, FW, 'pointed')], depth=0.016)
windows('doorOfHumility', M['dark'], [W(NX0, 0.0, 0.0, 0.85, 1.25, FW, 'rect')], depth=0.022)
windows('frontSlits', M['dark'], [W(NX0, y, 8.6, 0.8, 1.5, FW, 'round') for y in (-4.6, 4.2)], depth=0.012)

# ------------------------------------------------------------------ the nave, the aisles and the east end
BX0, BX1 = NX1, 18.0                     # the nave's length
NW, AW = 6.5, 13.0                       # the nave's and the aisles' half-widths
ZN, ZR, ZA_IN, ZA_OUT = 15.0, 19.3, 12.0, 9.5
bm = bmesh.new()
prism_x(bm, BX0, BX1, [(-NW, 0.0), (NW, 0.0), (NW, ZN), (0.0, ZR), (-NW, ZN)])
for s in (-1, 1):
    prism_x(bm, BX0, BX1, [(s * NW, 0.0), (s * AW, 0.0), (s * AW, ZA_OUT), (s * NW, ZA_IN)])
finish('basilica', bm, M['stone'], smooth_sides=False)
TX0, TX1, TY = BX1, 30.0, 19.0           # the transept
bm = bmesh.new()
prism_y(bm, -TY, TY, [(TX0, 0.0), (TX1, 0.0), (TX1, ZN), ((TX0 + TX1) / 2, ZR), (TX0, ZN)])
finish('transept', bm, M['stone'], smooth_sides=False)
bm = bmesh.new()
roof_x(bm, BX0 - 0.6, BX1, -NW, NW, ZN, ZR)
for s in (-1, 1):                                                     # the aisles' lean-to roofs
    zb = ZA_OUT - 0.6 * (ZA_IN - ZA_OUT) / (AW - NW)
    prism_x(bm, BX0 - 0.4, BX1, [(s * NW, ZA_IN), (s * (AW + 0.6), zb), (s * (AW + 0.6), zb + 0.35), (s * NW, ZA_IN + 0.35)])
roof_y(bm, -TY - 0.6, TY + 0.6, TX0, TX1, ZN, ZR)
finish('leadRoofs', bm, M['leadRoof'], smooth_sides=False)
apse('eastApse', TX1, 0.0, (1, 0))
apse('southApse', (TX0 + TX1) / 2, -TY, (0, -1))
apse('northApse', (TX0 + TX1) / 2, TY, (0, 1))
glazed('clerestory', [W(x, -NW, 12.7, 1.2, 1.9, (0, -1), 'round') for x in [-21.0 + 3.6 * k for k in range(11)]], M['front'])
glazed('aisleWindows', [W(x, -AW, 4.2, 1.0, 1.9, (0, -1), 'round') for x in (-4.0, 1.5, 7.0, 12.5)], M['front'])

# ------------------------------------------------------------------ the Franciscans' bell tower and convent
KX, KY, KW = -19.5, 18.5, 5.0
bm = bmesh.new()
mbox(bm, KX - KW / 2, KX + KW / 2, KY - KW / 2, KY + KW / 2, 0.0, 24.0)
mbox(bm, KX - KW / 2 - 0.35, KX + KW / 2 + 0.35, KY - KW / 2 - 0.35, KY + KW / 2 + 0.35, 24.0, 24.6)
mbox(bm, KX - KW / 2, KX + KW / 2, KY - KW / 2, KY + KW / 2, 24.6, 29.2)
mbox(bm, KX - KW / 2 - 0.35, KX + KW / 2 + 0.35, KY - KW / 2 - 0.35, KY + KW / 2 + 0.35, 29.2, 29.8)
finish('bellTower', bm, M['stone'], smooth_sides=False)
pyramid('bellTowerCap', M['stone'], *P(KX, KY, 29.8)[:2], P(0, 0, 29.8).z, KW * S, 3.4 * S)
belfry = []
for nx, ny in ((-1, 0), (0, -1), (1, 0), (0, 1)):
    belfry.append(W(KX + nx * KW / 2, KY + ny * KW / 2, 25.3, 1.6, 3.1, (nx, ny), 'round'))
    belfry.append(W(KX + nx * KW / 2, KY + ny * KW / 2, 15.0, 0.6, 1.4, (nx, ny), 'round'))
windows('belfry', M['dark'], belfry, depth=0.01)
bm = bmesh.new()
mbox(bm, KX - 0.12, KX + 0.12, KY - 0.12, KY + 0.12, 32.8, 36.0)
mbox(bm, KX - 0.12, KX + 0.12, KY - 0.9, KY + 0.9, 34.7, 35.0)
finish('towerCross', bm, M['iron'], smooth_sides=False)
bm = bmesh.new()
mbox(bm, -15.0, 16.0, 15.0, 21.5, 0.0, 8.0)                           # the convent's range beside the basilica
mbox(bm, -15.2, 16.2, 14.8, 21.7, 8.0, 8.5)
mbox(bm, -25.0, -11.0, 23.0, 34.0, 0.0, 9.5)                          # and its west range
mbox(bm, -25.2, -10.8, 22.8, 34.2, 9.5, 10.0)
finish('franciscanConvent', bm, M['stone'], smooth_sides=False)
bm = bmesh.new()                                                      # St Catherine's church
prism_x(bm, -8.0, 20.0, [(24.0, 0.0), (33.0, 0.0), (33.0, 12.0), (28.5, 15.5), (24.0, 12.0)])
finish('stCatherine', bm, M['stone'], smooth_sides=False)
bm = bmesh.new()
roof_x(bm, -8.5, 20.5, 24.0, 33.0, 12.0, 15.5)
finish('stCatherineRoof', bm, M['leadRoof'], smooth_sides=False)
glazed('franciscanWindows', [W(x, 15.0, z, 1.0, 1.6, (0, -1), 'rect') for x in (-11.0, -6.0, -1.0, 4.0, 9.0, 14.0) for z in (1.8, 5.2) if z > 2 or x < 0] +
       [W(-25.0, y, z, 1.0, 1.6, (-1, 0), 'rect') for y in (25.5, 29.0, 32.0) for z in (1.8, 5.8)], M['front'])
windows('stCatherineRose', M['dark'], [W(-8.0, 28.5, 7.0, 2.4, 2.4, (-1, 0), 'round')], depth=0.01)

# ------------------------------------------------------------------ the Armenian and Greek convents to the south
bm = bmesh.new()
for x0, x1, y0, y1, h in ((-30.0, -6.0, -33.0, -26.0, 8.5), (-30.0, -23.0, -26.0, -14.0, 10.0), (0.0, 26.0, -31.0, -24.0, 7.5), (20.0, 26.0, -24.0, -21.0, 6.0)):
    mbox(bm, x0, x1, y0, y1, 0.0, h)
    mbox(bm, x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, h, h + 0.6)        # the parapets
finish('southConvents', bm, M['stone'], smooth_sides=False)
specs = [W(-30.0, y, z, 0.9, 1.5, (-1, 0), 'rect') for y in (-31.0, -28.0, -24.0, -21.0, -18.5) for z in (1.8, 5.4) if not (y > -19 and z < 2)]
specs += [W(x, -33.0, z, 0.9, 1.5, (0, -1), 'rect') for x in (-27.0, -23.0, -19.0, -15.0, -11.0, -8.0) for z in (1.8, 5.4)]
specs += [W(x, -31.0, z, 0.9, 1.5, (0, -1), 'rect') for x in (3.0, 7.0, 11.0, 15.0, 19.0, 23.0) for z in (1.8, 4.9)]
glazed('conventWindows', specs, M['front'])
windows('armenianGate', M['door'], [W(-30.0, -16.0, 0.0, 1.6, 3.0, (-1, 0), 'round')], depth=0.012)

# ------------------------------------------------------------------ the town's stone houses behind
KEEP = [(-33.0, 36.0, -35.0, 35.0)]
houses = bmesh.new()
tanks = bmesh.new()
house_windows = []
tries = 0
placed = []
while len(placed) < 11 and tries < 4000:
    tries += 1
    w, d = rng.uniform(6.0, 9.0), rng.uniform(6.0, 9.0)
    x, y = rng.uniform(-60.0, 50.0), rng.uniform(-60.0, 60.0)
    corners = [(x + sx * w / 2 + XO, y + sy * d / 2 + YO) for sx in (-1, 1) for sy in (-1, 1)]
    if any(math.hypot(cx, cy) > RC - 1.5 for cx, cy in corners):
        continue
    ang = math.degrees(math.atan2(y + YO, x + XO))
    if not (-40.0 < ang < 80.0):                                     # behind the church only, never in front or beside it
        continue
    if any(x0 - 2.0 < x + w / 2 and x - w / 2 < x1 + 2.0 and y0 - 2.0 < y + d / 2 and y - d / 2 < y1 + 2.0 for x0, x1, y0, y1 in KEEP + placed):
        continue
    placed.append((x - w / 2, x + w / 2, y - d / 2, y + d / 2))
    h = rng.choice((6.0, 6.5, 9.5, 10.0, 12.5))
    mbox(houses, x - w / 2, x + w / 2, y - d / 2, y + d / 2, 0.0, h)
    mbox(houses, x - w / 2 - 0.15, x + w / 2 + 0.15, y - d / 2 - 0.15, y + d / 2 + 0.15, h, h + 0.5)
    if rng.random() < 0.6:
        cylinder(f'tank{len(placed)}', M['tank'], 0.6 * S, 1.3 * S, P(x + rng.uniform(-1.5, 1.5), y + rng.uniform(-1.5, 1.5), h), segs=14)
    for z in [1.6 + 3.2 * k for k in range(int(h // 3.2))]:
        house_windows.append(W(x - w / 2, y + rng.uniform(-d / 4, d / 4), z, 0.8, 1.3, (-1, 0), 'rect'))
        house_windows.append(W(x + rng.uniform(-w / 4, w / 4), y - d / 2, z, 0.8, 1.3, (0, -1), 'rect'))
finish('houses', houses, M['stone'], smooth_sides=False)
glazed('houseWindows', house_windows, M['front'])

# ------------------------------------------------------------------ Manger Square: olive trees in planters, lamps, visitors
for k, (x, y) in enumerate(((-37.0, -19.0), (-44.0, -12.0), (-37.0, 19.0), (-44.0, 12.0), (-8.0, -38.0), (6.0, -38.0), (20.0, -36.0))):
    lathe(f'planter{k}', M['planter'], [(0.0, 0.0), (2.1 * S, 0.0), (2.1 * S, 0.7 * S), (1.85 * S, 0.7 * S), (1.85 * S, 0.55 * S), (0.0, 0.55 * S)], P(x, y, 0.0), segs=32)
    h = rng.uniform(5.0, 6.5)
    cylinder(f'oliveTrunk{k}', M['trunk'], 0.35 * S, h * 0.6 * S, P(x, y, 0.55), segs=8, r2=0.22 * S)
    blob_cloud(f'olive{k}', M['olive'], [(P(x + rng.uniform(-1.4, 1.4), y + rng.uniform(-1.4, 1.4), h * rng.uniform(0.7, 0.95)), rng.uniform(1.5, 2.2) * S, 0.65) for _ in range(6)])
lamps = bmesh.new()
for x, y in ((-33.0, -15.0), (-33.0, 15.0), (-40.0, 0.0), (-49.0, -6.0), (-49.0, 6.0)):
    mbox(lamps, x - 0.1, x + 0.1, y - 0.1, y + 0.1, 0.0, 4.2)
    mbox(lamps, x - 0.28, x + 0.28, y - 0.28, y + 0.28, 4.2, 4.9)
finish('lamps', lamps, M['iron'], smooth_sides=False)
for k, (x, y, rot, shirt) in enumerate(((-34.0, -2.0, 0.2, 'red'), (-35.0, 1.5, -0.3, 'blue'), (-40.0, -6.0, 1.0, 'white'), (-41.5, 7.0, 2.0, 'yellow'),
                                        (-45.0, -12.0, 0.6, 'green'), (-49.0, 2.0, 1.5, 'white'), (-36.0, 10.0, 2.6, 'denim'), (-50.0, -3.0, 0.4, 'red'),
                                        (-44.0, 14.0, 1.2, 'blue'), (-38.0, -12.0, 2.2, 'yellow'), (-14.0, -38.0, 1.0, 'white'), (12.0, -41.0, 2.0, 'red'))):
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(28.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('church-of-the-nativity')

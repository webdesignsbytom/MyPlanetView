# El Escorial in the high-quality look (hq.py), laid out in metres: Philip II's monastery and palace
# below the Guadarrama, the gridiron of grey granite ranges round its courtyards under steep blue-grey
# slate roofs, its endless rows of small windows; the four corner towers with their slate spires,
# lanterns, gilt balls and crosses; the main gate on the west front with its columns and pediment; the
# Patio de los Reyes and the basilica's front with its half-columns and pediment between two bell
# towers, the great dome with its drum, ribs and lantern over the crossing; the cloisters; the king's
# rooms in the "handle" to the east; the granite Lonja round it and the friars' box garden below the
# south front.
# Run: blender -b --factory-startup -P el-escorial.py -- el-escorial-1024.png 1024 el-escorial.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1563)
S = 0.0099             # metres to the tile's units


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



M['granite'] = ashlar('escGranite', '#a9a499', '#7b766c', '#9a958a', 2.2, 1.0)
M['graniteTrim'] = material('escTrim', '#b9b4a9', 0.7, vary='#aba69b', vary_scale=12, bump=0.1, bump_scale=200)
M['lonja'] = ashlar('escLonja', '#d8d0c0', '#b0a797', '#cdc4b3', 3.2, 1.6)
M['slate'] = banded(material('escSlate', '#4d5560', 0.5, vary='#454c56', vary_scale=14, metallic=0.2), 'Z', 900.0, strength=0.25)
M['slateDark'] = material('escSlateDark', '#3d444d', 0.45, metallic=0.3)
M['recess'] = material('escWindow', '#2f3338', 0.6)
M['hedge'] = material('boxHedge', '#3f6f2e', 0.85, vary='#4a7d36', vary_scale=20, bump=0.4, bump_scale=120)
M['parterre'] = material('parterreLawn', '#6aa947', 0.85, vary='#5f9c40', vary_scale=8)
M['iron'] = material('crossIron', '#2b2a28', 0.5, metallic=0.7)
bpy.data.objects['turf'].data.materials[0] = M['lonja']          # the Lonja's granite paving runs to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO = -10.0              # the plan's middle (the palace's "handle" pushes it east)
R_MAX = (PLINTH_R - 0.05) / S


def P(x, y, z):
    return Vector(((x + XO) * S, y * S, Z0 + z * S))


def T(x, y):
    return ((x + XO) * S, y * S)


def xbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


WIN = []


def win(x, y, z0, w, h, nrm, shape='rect'):
    c = P(x, y, z0)
    WIN.append((c.x, c.y, c.z, w * S, h * S, nrm, shape))


# ------------------------------------------------------------------ the ranges round the courtyards (x east, y north, metres)
OUT, IN = 22.0, 19.0            # the outer and inner ranges' cornice heights
RANGES = [  # x0, x1, y0, y1, wall top, ridge along
    (-80, -68, -103, 103, OUT, 'y'), (68, 80, -103, 103, OUT, 'y'), (-68, 68, -103, -91, OUT, 'x'), (-68, 68, 91, 103, OUT, 'x'),
    (-68, -22, -27, -14, IN, 'x'), (-68, -22, 14, 27, IN, 'x'),                         # the Patio de los Reyes' sides
    (-50, -41, -91, -27, IN, 'y'), (-50, -41, 27, 91, IN, 'y'),                         # between the small cloisters
    (-68, -50, -62, -53, IN, 'x'), (-41, -22, -62, -53, IN, 'x'), (-68, -50, 53, 62, IN, 'x'), (-41, -22, 53, 62, IN, 'x'),
    (-22, -13, -91, -27, IN, 'y'), (-22, -13, 27, 91, IN, 'y'),                         # the great cloisters' west sides
    (-13, 45, -36, -27, IN, 'x'), (-13, 45, 27, 36, IN, 'x'),                           # and their sides by the basilica
    (45, 54, -91, -27, IN, 'y'), (45, 54, 27, 91, IN, 'y'),                             # and east sides
    (40, 68, -27, -18, IN, 'x'), (40, 68, 18, 27, IN, 'x'),                             # the palace round the chapel
    (80, 118, -22, -12, 18.0, 'x'), (80, 118, 12, 22, 18.0, 'x'), (106, 118, -12, 12, 18.0, 'y'),   # the "handle", the king's rooms
]
bm = bmesh.new()
for x0, x1, y0, y1, h, _ in RANGES:
    xbox(bm, x0, x1, y0, y1, 0.0, h)
finish('ranges', bm, M['granite'], smooth_sides=False)
for k, (x0, x1, y0, y1, h, along) in enumerate(RANGES):
    a, b = T(x0, y0), T(x1, y1)
    gable_roof(f'roof{k}', M['slate'], a[0], b[0], a[1], b[1], Z0 + h * S, (7.5 if h >= OUT else 6.0) * S, over=0.7 * S, along=along)
bm = bmesh.new()                # the cornice along the outer walls
xbox(bm, -80.7, -79.4, -103.7, 103.7, OUT - 1.1, OUT)
xbox(bm, -79.4, 79.4, -103.7, -102.4, OUT - 1.1, OUT)
xbox(bm, 79.4, 80.7, -103.7, -22.0, OUT - 1.1, OUT)
xbox(bm, 79.4, 80.7, 22.0, 103.7, OUT - 1.1, OUT)
xbox(bm, -79.4, 79.4, 102.4, 103.7, OUT - 1.1, OUT)
xbox(bm, -80.5, -79.5, -103.5, 103.5, 0.0, 1.6)  # and the plinth course
xbox(bm, -79.5, 79.5, -103.5, -102.5, -1.0, 1.6)
finish('cornice', bm, M['graniteTrim'], smooth_sides=False)

# the endless rows of small windows on the west, south and east fronts, and the dormers above
for y in [-88.0 + 4.4 * k for k in range(41)]:
    if abs(y) < 14.0:
        continue
    for z in (3.0, 7.6, 12.2, 16.8):
        win(-80.0, y, z, 1.5, 2.4, (-1, 0))
for x in [-64.0 + 4.4 * k for k in range(30)]:
    for z in (2.2, 6.2, 10.2, 14.2, 18.0):
        win(x, -103.0, z, 1.4, 2.2, (0, -1))
for y in [-88.0 + 4.4 * k for k in range(41)]:
    if abs(y) < 23.0:
        continue
    for z in (3.0, 7.6, 12.2, 16.8):
        win(80.0, y, z, 1.5, 2.4, (1, 0))
for x in [84.0 + 4.6 * k for k in range(7)]:
    for z in (3.0, 8.0, 13.0):
        win(x, -22.0, z, 1.5, 2.6, (0, -1))
for x0, x1, y0, y1, h, along in ((-68, -22, -27, -14, IN, 'x'), (-68, -22, 14, 27, IN, 'x')):   # the Patio de los Reyes
    yy = y1 if y0 < 0 else y0
    for x in [x0 + 3.0 + 4.0 * k for k in range(11)]:
        for z in (3.0, 7.5, 12.0, 16.0):
            win(x, yy, z, 1.4, 2.3, (0, 1 if y0 < 0 else -1))
bm = bmesh.new()                # dormers on the outer roofs
for y in [-84.0 + 12.0 * k for k in range(15)]:
    if abs(y) < 14.0:
        continue
    xbox(bm, -77.6, -75.0, y - 1.0, y + 1.0, OUT + 0.8, OUT + 3.6)
for x in [-60.0 + 12.0 * k for k in range(11)]:
    xbox(bm, x - 1.0, x + 1.0, -100.6, -98.0, OUT + 0.8, OUT + 3.6)
finish('dormers', bm, M['slateDark'], smooth_sides=False)
for y in [-84.0 + 12.0 * k for k in range(15)]:
    if abs(y) < 14.0:
        continue
    win(-77.62, y, OUT + 1.2, 1.2, 1.8, (-1, 0))
for x in [-60.0 + 12.0 * k for k in range(11)]:
    win(x, -100.62, OUT + 1.2, 1.2, 1.8, (0, -1))

# ------------------------------------------------------------------ the four corner towers and their slate spires
for cx, cy in ((-76.0, -99.0), (76.0, -99.0), (-76.0, 99.0), (76.0, 99.0)):
    bm = bmesh.new()
    xbox(bm, cx - 8.0, cx + 8.0, cy - 8.0, cy + 8.0, 0.0, 36.0)
    finish(f'tower{cx:+.0f}{cy:+.0f}', bm, M['granite'], smooth_sides=False)
    bm = bmesh.new()
    xbox(bm, cx - 8.6, cx + 8.6, cy - 8.6, cy + 8.6, 35.0, 36.6)
    xbox(bm, cx - 8.4, cx + 8.4, cy - 8.4, cy + 8.4, 0.0, 1.6)
    finish(f'towerTrim{cx:+.0f}{cy:+.0f}', bm, M['graniteTrim'], smooth_sides=False)
    c = P(cx, cy, 36.6)
    m = Matrix.Translation(c) @ Matrix.Rotation(math.pi / 4, 4, 'Z')
    cylinder(f'chapitel{cx:+.0f}{cy:+.0f}', M['slate'], 8.0 * math.sqrt(2) * S, 10.5 * S, (0, 0, 0), segs=4, r2=2.4 * math.sqrt(2) * S, matrix=m)
    bm = bmesh.new()
    xbox(bm, cx - 2.2, cx + 2.2, cy - 2.2, cy + 2.2, 47.1, 51.0)
    finish(f'lantern{cx:+.0f}{cy:+.0f}', bm, M['slateDark'], smooth_sides=False)
    m = Matrix.Translation(P(cx, cy, 51.0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z')
    cylinder(f'needle{cx:+.0f}{cy:+.0f}', M['slate'], 2.6 * math.sqrt(2) * S, 9.0 * S, (0, 0, 0), segs=4, r2=0.0, matrix=m)
    lathe(f'ball{cx:+.0f}{cy:+.0f}', M['gold'], [(0.0, 0.0), (0.7 * S, 0.7 * S), (0.0, 1.4 * S)], P(cx, cy, 59.6), segs=16, smooth=True)
    tube(f'cross{cx:+.0f}{cy:+.0f}', M['iron'], [P(cx, cy, 60.8), P(cx, cy, 63.4)], 0.18 * S)
    tube(f'crossBar{cx:+.0f}{cy:+.0f}', M['iron'], [P(cx - 0.9, cy, 62.5), P(cx + 0.9, cy, 62.5)], 0.18 * S)
    for nx, ny in ((-1, 0), (0, -1), (1, 0), (0, 1)):
        for z in (24.0, 29.5):
            for d in (-3.5, 3.5):
                win(cx + nx * 8.0 + (d if nx == 0 else 0), cy + ny * 8.0 + (d if ny == 0 else 0), z, 1.6, 2.6, (nx, ny))
        win(cx + nx * 2.2, cy + ny * 2.2, 48.0, 1.4, 2.2, (nx, ny), 'round')

# ------------------------------------------------------------------ the main gate on the west front
bm = bmesh.new()
xbox(bm, -82.4, -79.0, -12.0, 12.0, 0.0, OUT + 4.5)
xbox(bm, -83.0, -79.0, -12.6, 12.6, OUT + 4.5, OUT + 5.4)
finish('gateFront', bm, M['graniteTrim'], smooth_sides=False)
bm = bmesh.new()
for y in (-10.0, -6.5, 6.5, 10.0):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.75 * S, radius2=0.68 * S, depth=12.0 * S, matrix=Matrix.Translation(P(-82.6, y, 7.0)))
for y in (-5.0, 5.0):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.6 * S, radius2=0.55 * S, depth=9.0 * S, matrix=Matrix.Translation(P(-82.6, y, 18.5)))
finish('gateColumns', bm, M['graniteTrim'], smooth_sides=True)
bm = bmesh.new()
xbox(bm, -83.4, -82.0, -12.2, 12.2, 13.0, 14.0)
pts = [(-7.0, OUT + 5.4), (7.0, OUT + 5.4), (0.0, OUT + 8.6)]
add_prism(bm, [bm.verts.new(P(-83.2, y, z)) for y, z in pts], [bm.verts.new(P(-80.0, y, z)) for y, z in pts])
finish('gatePediment', bm, M['graniteTrim'], smooth_sides=False)
win(-82.45, 0.0, 0.0, 4.0, 8.0, (-1, 0), 'round')
win(-82.45, 0.0, 15.5, 2.6, 5.0, (-1, 0), 'round')

# ------------------------------------------------------------------ the basilica: its front and bell towers, the crossing's dome, the chapel
bm = bmesh.new()
xbox(bm, -22.0, -13.0, -16.0, 16.0, 0.0, 30.0)                  # the front between the towers
xbox(bm, -13.0, 40.0, -27.0, 27.0, 0.0, 30.0)                   # the church
xbox(bm, 40.0, 52.0, -18.0, 18.0, 0.0, 26.0)                    # the main chapel
xbox(bm, -22.0, -11.0, -27.0, -16.0, 0.0, 44.0)                  # the bell towers
xbox(bm, -22.0, -11.0, 16.0, 27.0, 0.0, 44.0)
finish('basilica', bm, M['granite'], smooth_sides=False)
a, b = T(-13.0, -13.0), T(40.0, 13.0)
gable_roof('nave', M['slate'], a[0], b[0], a[1], b[1], Z0 + 30.0 * S, 7.0 * S, over=0.6 * S, along='x')
a, b = T(0.0, -27.0), T(27.0, 27.0)
gable_roof('transept', M['slate'], a[0], b[0], a[1], b[1], Z0 + 30.0 * S, 7.0 * S, over=0.6 * S, along='y')
a, b = T(40.0, -18.0), T(52.0, 18.0)
gable_roof('chapelRoof', M['slate'], a[0], b[0], a[1], b[1], Z0 + 26.0 * S, 5.0 * S, over=0.6 * S, along='x')
a, b = T(-22.0, -16.0), T(-13.0, 16.0)
gable_roof('frontRoof', M['slate'], a[0], b[0], a[1], b[1], Z0 + 30.0 * S, 5.0 * S, over=0.4 * S, along='y')
bm = bmesh.new()                # the front's pediment and half-columns, facing the Patio de los Reyes
pts = [(-16.5, 30.0), (16.5, 30.0), (0.0, 36.5)]
add_prism(bm, [bm.verts.new(P(-23.0, y, z)) for y, z in pts], [bm.verts.new(P(-21.6, y, z)) for y, z in pts])
xbox(bm, -23.2, -21.8, -16.6, 16.6, 28.6, 30.0)
xbox(bm, -23.0, -21.8, -16.4, 16.4, 13.0, 14.0)
finish('frontPediment', bm, M['graniteTrim'], smooth_sides=False)
bm = bmesh.new()
for y in (-13.0, -8.0, -3.0, 3.0, 8.0, 13.0):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.85 * S, radius2=0.78 * S, depth=13.0 * S, matrix=Matrix.Translation(P(-22.4, y, 6.5)))
for y in (-11.0, -6.0, 6.0, 11.0):
    xbox(bm, -23.0, -22.0, y - 0.9, y + 0.9, 14.0, 28.6)
finish('frontColumns', bm, M['graniteTrim'], smooth_sides=True)
for y in (-10.5, 0.0, 10.5):
    win(-22.05, y, 1.0, 3.0, 7.0 if y else 8.0, (-1, 0), 'round')
for y in (-8.5, 0.0, 8.5):
    win(-22.05, y, 16.5, 2.2, 6.0, (-1, 0), 'round')
for sy in (-1, 1):              # the bell towers' belfries, domes and spires
    cy = sy * 21.5
    bm = bmesh.new()
    xbox(bm, -22.6, -10.4, cy - 6.1, cy + 6.1, 43.0, 44.6)
    xbox(bm, -21.4, -11.6, cy - 4.9, cy + 4.9, 44.6, 53.0)
    xbox(bm, -22.0, -11.0, cy - 5.5, cy + 5.5, 53.0, 54.4)
    finish(f'belfry{sy}', bm, M['graniteTrim'], smooth_sides=False)
    for nx, ny in ((-1, 0), (0, -1), (1, 0), (0, 1)):
        win(-16.5 + nx * 4.9, cy + ny * 4.9, 45.6, 3.2, 6.4, (nx, ny), 'round')
        for z in (31.0, 37.0):
            win(-16.5 + nx * 5.5, cy + ny * 5.5, z, 1.6, 2.8, (nx, ny))
    lathe(f'towerDome{sy}', M['slate'], [(4.6 * S, 0.0), (4.4 * S, 1.4 * S), (3.4 * S, 3.6 * S), (1.6 * S, 5.0 * S), (0.0, 5.4 * S)], P(-16.5, cy, 54.4), segs=32, smooth=True)
    cylinder(f'towerLantern{sy}', M['graniteTrim'], 1.2 * S, 3.4 * S, P(-16.5, cy, 59.4), segs=12)
    lathe(f'towerSpire{sy}', M['slate'], [(1.5 * S, 0.0), (0.4 * S, 3.0 * S), (0.0, 6.5 * S)], P(-16.5, cy, 62.8), segs=12, smooth=False)
    lathe(f'towerBall{sy}', M['gold'], [(0.0, 0.0), (0.55 * S, 0.55 * S), (0.0, 1.1 * S)], P(-16.5, cy, 69.2), segs=12, smooth=True)
    tube(f'towerCross{sy}', M['iron'], [P(-16.5, cy, 70.2), P(-16.5, cy, 72.4)], 0.16 * S)
    tube(f'towerCrossBar{sy}', M['iron'], [P(-16.5, cy - 0.8, 71.6), P(-16.5, cy + 0.8, 71.6)], 0.16 * S)

DX, DY = 13.5, 0.0              # the dome over the crossing: its drum, ribbed dome and lantern
RD, ZD = 12.2, 57.0             # the drum's radius, the dome's foot
cylinder('drum', M['granite'], RD * S, (ZD - 1.6 - 30.0) * S, P(DX, DY, 30.0), segs=48)
bm = bmesh.new()
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    for da in (-0.045, 0.045):
        c = P(DX + RD * math.cos(a + da), DY + RD * math.sin(a + da), 30.0 + (ZD - 31.6) / 2)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(a + da, 4, 'Z') @ Matrix.Diagonal((1.0 * S, 1.0 * S, (ZD - 31.6) * S, 1)))
finish('drumPilasters', bm, M['graniteTrim'], smooth_sides=False)
cylinder('drumCornice', M['graniteTrim'], (RD + 1.0) * S, 1.6 * S, P(DX, DY, ZD - 1.6), segs=48)
cylinder('drumBase', M['graniteTrim'], (RD + 0.6) * S, 2.5 * S, P(DX, DY, 29.0), segs=48)
for k in range(8):
    a = 2 * math.pi * k / 8
    win(DX + RD * math.cos(a), DY + RD * math.sin(a), 38.0, 2.8, 9.5, (math.cos(a), math.sin(a)), 'round')
DOME = [(r * 1.1, z * 1.18) for r, z in [(11.2, 0.0), (11.1, 1.5), (10.6, 4.0), (9.6, 6.4), (8.0, 8.6), (5.8, 10.4), (3.2, 11.6), (2.4, 11.8)]]
lathe('dome', M['slate'], [(r * S, z * S) for r, z in DOME], P(DX, DY, ZD), segs=64, smooth=True)
for k in range(8):              # its ribs
    a = 2 * math.pi * (k + 0.5) / 8
    tube(f'rib{k}', M['graniteTrim'], [P(DX + (r + 0.25) * math.cos(a), DY + (r + 0.25) * math.sin(a), ZD + z) for r, z in DOME[1:]], 0.45 * S)
ZL = ZD + DOME[-1][1] - 0.3
cylinder('domeLantern', M['graniteTrim'], 2.7 * S, 7.5 * S, P(DX, DY, ZL), segs=16)
for k in range(8):
    a = 2 * math.pi * k / 8
    win(DX + 2.7 * math.cos(a), DY + 2.7 * math.sin(a), ZL + 1.4, 1.1, 3.9, (math.cos(a), math.sin(a)), 'round')
lathe('lanternCap', M['slate'], [(3.2 * S, 0.0), (2.9 * S, 1.0 * S), (1.3 * S, 2.8 * S), (0.0, 3.2 * S)], P(DX, DY, ZL + 7.5), segs=24, smooth=True)
lathe('domeSpire', M['slate'], [(1.0 * S, 0.0), (0.3 * S, 3.2 * S), (0.0, 6.4 * S)], P(DX, DY, ZL + 10.4), segs=12)
lathe('domeBall', M['gold'], [(0.0, 0.0), (0.9 * S, 0.9 * S), (0.0, 1.8 * S)], P(DX, DY, ZL + 16.4), segs=16, smooth=True)
tube('domeCross', M['iron'], [P(DX, DY, ZL + 18.0), P(DX, DY, ZL + 22.4)], 0.22 * S)
tube('domeCrossBar', M['iron'], [P(DX, DY - 1.3, ZL + 21.0), P(DX, DY + 1.3, ZL + 21.0)], 0.22 * S)

# ------------------------------------------------------------------ the friars' garden below the south front: box parterres and fountains
slab('gardenTerrace', M['graniteTrim'], [T(-84.0, -108.0), T(84.0, -108.0), T(84.0, -109.2), T(-84.0, -109.2)], Z0 - 0.002, Z0 + 1.1 * S, margin=0.012)
for k, xc in enumerate([-66.0 + 22.0 * j for j in range(7)]):
    for yc in (-122.0, -142.0):
        x0, x1, y0, y1 = xc - 9.0, xc + 9.0, yc - 8.0, yc + 8.0
        pts = clip_to_plinth([T(x0, y0), T(x1, y0), T(x1, y1), T(x0, y1)], 0.03)
        if len(pts) < 3 or math.hypot(*T(xc, yc)) > PLINTH_R - 0.16:
            continue
        slab(f'bed{k}{yc:.0f}', M['parterre'], [T(x0, y0), T(x1, y0), T(x1, y1), T(x0, y1)], Z0 - 0.002, Z0 + 0.25 * S, margin=0.03)
        bm = bmesh.new()
        xbox(bm, x0, x1, y0, y0 + 0.9, 0.0, 1.1)
        xbox(bm, x0, x1, y1 - 0.9, y1, 0.0, 1.1)
        xbox(bm, x0, x0 + 0.9, y0 + 0.9, y1 - 0.9, 0.0, 1.1)
        xbox(bm, x1 - 0.9, x1, y0 + 0.9, y1 - 0.9, 0.0, 1.1)
        for j in range(4):      # the box knots inside
            a = math.pi / 4 + j * math.pi / 2
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(xc + 4.0 * math.cos(a), yc + 4.0 * math.sin(a), 0.55)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Diagonal((5.0 * S, 0.9 * S, 1.1 * S, 1)))
        finish(f'hedge{k}{yc:.0f}', bm, M['hedge'], bevel=0.2 * S, smooth_sides=False)
        c = T(xc, yc)
        lathe(f'fountain{k}{yc:.0f}', M['graniteTrim'], [(1.6 * S, 0.0), (1.6 * S, 0.8 * S), (1.3 * S, 0.8 * S), (1.3 * S, 0.4 * S), (0.0, 0.4 * S)], (c[0], c[1], Z0), segs=24)
        lathe(f'fountainWater{k}{yc:.0f}', M['water'], [(1.32 * S, 0.0), (0.0, 0.0)], (c[0], c[1], Z0 + 0.65 * S), segs=24)

glazed('windows', WIN, M['graniteTrim'], glass=M['recess'], depth=0.4 * S)
for k, (x, y, shirt) in enumerate(((-96.0, -30.0, 'red'), (-100.0, 8.0, 'blue'), (-92.0, 22.0, 'white'), (-110.0, -50.0, 'yellow'), (-88.0, 2.0, 'green'), (-104.0, 40.0, 'red'), (-30.0, -115.0, 'blue'))):
    c = P(x, y, 0)
    person(f'p{k}', c.x, c.y, rng.random() * 6, shirt, z=Z0, scale=0.25)

R = Matrix.Rotation(math.radians(35.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('el-escorial')

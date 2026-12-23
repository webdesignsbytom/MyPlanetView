# Hosios Loukas in the high-quality look (hq.py, parts.py), laid out in metres: the Byzantine monastery
# above the valley near Distomo. The two churches joined side by side, their walls of stone blocks
# framed in brick (cloisonné) with brick dentil courses under the eaves: the Katholikon of 1011 on the
# south, its cross of tiled gables over corner bays with hipped roofs, the broad octagonal drum with
# paired windows, its eaves rising in an arch over each face and its tiled dome; its narthex on the
# west; the three-sided apse with corner colonnettes and the two side apses; arched windows of two and
# three lights parted by marble colonnettes in brick-framed recesses. The smaller church of the
# Theotokos on the north with its own cross of gables, its slender octagonal drum with marble
# colonnettes on the corners, its narthex and its three apses. The square bell tower with its belfry
# and pyramid roof; the monks' cells round the court, two storeys of rubble stone with arcades, wooden
# galleries, chimneys and tiled roofs. The paved court, a garden edge with cypresses and olive trees
# inside a low parapet, people.
# Run: blender -b --factory-startup -P hosios-loukas.py -- hosios-loukas-1024.png 1024 hosios-loukas.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1011)
PL = Plan(0.064, origin=(0.0, -3.0))
S = PL.S
KX0, KX1, KY0, KY1 = -6.0, 10.0, -17.0, -2.0     # the Katholikon's naos
KN, ZN = -12.0, 9.5                              # its narthex's west face and eaves
ZK = 11.0                                        # its eaves
KCX, KCY = 2.0, -9.5                             # its crossing
TX0, TX1, TY0, TY1 = -1.0, 9.0, -2.0, 8.4        # the Theotokos; TY0 is the Katholikon's north wall
TN, ZTN = -5.0, 7.6                              # its narthex's west face and eaves
ZT = 8.5                                         # its eaves
TCX, TCY = 4.0, 3.2                              # its crossing



def cloisonne(name, base, alt, joint, course, w, h, unit):
    """Rough squared stones in courses about w x h metres (`unit`: metres to the tile's units), each a
    little lighter or darker, their joints only a shade darker than the stone and their edges a little
    uneven; a thin darker course runs between the bands of stone, the brick course of the cloisonné."""
    mat = material(name, base, 0.85)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord')
    wob = n.new('ShaderNodeTexNoise')
    wob.inputs['Scale'].default_value = 1.5 / (h * unit)
    wob.inputs['Detail'].default_value = 3.0
    l.new(coord.outputs['Object'], wob.inputs['Vector'])
    cen = n.new('ShaderNodeVectorMath')
    cen.operation = 'SUBTRACT'
    cen.inputs[1].default_value = (0.5, 0.5, 0.5)
    l.new(wob.outputs['Color'], cen.inputs[0])
    amp = n.new('ShaderNodeVectorMath')
    amp.operation = 'SCALE'
    amp.inputs['Scale'].default_value = 0.14 * h * unit
    l.new(cen.outputs['Vector'], amp.inputs[0])
    add = n.new('ShaderNodeVectorMath')
    add.operation = 'ADD'
    l.new(coord.outputs['Object'], add.inputs[0])
    l.new(amp.outputs['Vector'], add.inputs[1])
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(add.outputs['Vector'], sep.inputs['Vector'])
    cols, facs = [], []
    for a in ('X', 'Y'):
        comb = n.new('ShaderNodeCombineXYZ')
        l.new(sep.outputs[a], comb.inputs['X'])
        l.new(sep.outputs['Z'], comb.inputs['Y'])
        br = n.new('ShaderNodeTexBrick')
        br.offset, br.offset_frequency, br.squash, br.squash_frequency = 0.5, 2, 0.7, 3
        br.inputs['Color1'].default_value = lin(base)
        br.inputs['Color2'].default_value = lin(alt)
        br.inputs['Mortar'].default_value = lin(joint)
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = 0.05 * unit
        br.inputs['Mortar Smooth'].default_value = 0.3
        br.inputs['Bias'].default_value = 0.0
        br.inputs['Brick Width'].default_value = w * unit
        br.inputs['Row Height'].default_value = h * unit
        l.new(comb.outputs['Vector'], br.inputs['Vector'])
        cols.append(br.outputs['Color'])
        facs.append(br.outputs['Fac'])
    nsep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Normal'], nsep.inputs['Vector'])
    ab = n.new('ShaderNodeMath')
    ab.operation = 'ABSOLUTE'
    l.new(nsep.outputs['X'], ab.inputs[0])
    on_x = n.new('ShaderNodeMath')
    on_x.operation = 'GREATER_THAN'
    on_x.inputs[1].default_value = 0.5
    l.new(ab.outputs[0], on_x.inputs[0])
    colour = n.new('ShaderNodeMix')
    colour.data_type = 'RGBA'
    l.new(on_x.outputs[0], colour.inputs['Factor'])
    l.new(cols[0], colour.inputs['A'])
    l.new(cols[1], colour.inputs['B'])
    fac = n.new('ShaderNodeMix')
    fac.data_type = 'FLOAT'
    l.new(on_x.outputs[0], fac.inputs[0])
    l.new(facs[0], fac.inputs[2])
    l.new(facs[1], fac.inputs[3])
    zsep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], zsep.inputs['Vector'])
    rows = n.new('ShaderNodeMath')
    rows.operation = 'MULTIPLY'
    rows.inputs[1].default_value = 1.0 / (h * unit)
    l.new(zsep.outputs['Z'], rows.inputs[0])
    frac = n.new('ShaderNodeMath')
    frac.operation = 'FRACT'
    l.new(rows.outputs[0], frac.inputs[0])
    band = n.new('ShaderNodeMath')
    band.operation = 'LESS_THAN'
    band.inputs[1].default_value = 0.1 / h
    l.new(frac.outputs[0], band.inputs[0])
    lined = n.new('ShaderNodeMix')
    lined.data_type = 'RGBA'
    l.new(band.outputs[0], lined.inputs['Factor'])
    l.new(colour.outputs['Result'], lined.inputs['A'])
    lined.inputs['B'].default_value = lin(course)
    tone = n.new('ShaderNodeTexNoise')
    tone.inputs['Scale'].default_value = 0.6 / (h * unit)
    tone.inputs['Detail'].default_value = 4.0
    l.new(coord.outputs['Object'], tone.inputs['Vector'])
    toneramp = n.new('ShaderNodeValToRGB')
    toneramp.color_ramp.elements[0].position, toneramp.color_ramp.elements[0].color = 0.35, (0.93, 0.93, 0.93, 1.0)
    toneramp.color_ramp.elements[1].position, toneramp.color_ramp.elements[1].color = 0.7, (1.0, 1.0, 1.0, 1.0)
    l.new(tone.outputs['Fac'], toneramp.inputs['Fac'])
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    l.new(lined.outputs['Result'], mul.inputs['A'])
    l.new(toneramp.outputs['Color'], mul.inputs['B'])
    l.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.4
    bump.inputs['Distance'].default_value = 0.0015
    l.new(fac.outputs[0], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['hlStone'] = cavity(cloisonne('hlStone', '#d9c49a', '#d0ba8e', '#c6ae84', '#b79b70', 2.3, 1.0, S), 0.03, 0.6)
M['hlTrim'] = cavity(material('hlTrim', '#efe9de', 0.6, vary='#e6dfd2', vary_scale=10, bump=0.1, bump_scale=120), 0.02, 0.6)
M['hlBrick'] = cavity(material('hlBrick', '#c49a72', 0.85, vary='#b98d66', vary_scale=40, bump=0.25, bump_scale=200), 0.02, 0.6)
M['hlRecess'] = material('hlRecess', '#9b8669', 0.85)
M['hlGlass'] = material('hlGlass', '#363b41', 0.35, vary='#424950', vary_scale=4)
M['hlDoor'] = material('hlDoor', '#5a3e2a', 0.7)
for ax in ('X', 'Y', 'Z'):
    M['hlTile' + ax] = cavity(banded(material('hlTile' + ax, '#b4653f', 0.7, vary='#a5583a', vary_scale=10, bump=0.2, bump_scale=160), ax, 0.314 / (0.32 * S),
                                     strength=0.5), 0.03, 0.6)
M['hlCell'] = cavity(rubble('hlCell', '#cdb894', '#a99779', 0.7, 0.42, S), 0.03, 0.6)
M['hlCellShade'] = material('hlCellShade', '#4a4035', 0.85)
M['hlWood'] = material('hlWood', '#6b4b33', 0.8, vary='#5e412c', vary_scale=20)
M['hlIron'] = material('hlIron', '#2f2f30', 0.5, metallic=0.5)
M['hlPave'] = ashlar('hlPave', '#cdc2ab', '#ada28b', '#c4b8a0', 1.2, 0.9, S)
M['hlGrass'] = material('hlGrass', '#87a24f', 0.9, vary='#97ad5c', vary_scale=14, bump=0.4, bump_scale=220)
M['hlEarth'] = material('hlEarth', '#a8916c', 0.95, vary='#998360', vary_scale=40, bump=0.4, bump_scale=260)
M['hlCypress'] = material('hlCypress', '#2f5631', 0.85, vary='#3b6538', vary_scale=18, bump=0.5, bump_scale=220)
M['hlOlive'] = material('hlOlive', '#7f9159', 0.85, vary='#909f68', vary_scale=16, bump=0.5, bump_scale=200)


# ------------------------------------------------------------------ the ground: the paved court, the garden edge
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def H(X, Y):
    return 0.06 * math.sin(X / 4.0 + 0.3) * math.sin(Y / 5.0 + 0.8)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    r = PL.r(X, Y)
    if r > PL.reach - 3.4:
        return 1
    if r > PL.reach - 3.9:
        return 2
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['hlPave'], M['hlGrass'], M['hlEarth']], pick, rings=300, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ shared pieces
def circle(x, y, r, n=10):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def ring(name, mat, prof, z0, cx, cy, segs=48, smooth_=False):
    return lathe(name, mat, [(r * S, z * S) for r, z in prof], PL.p(cx, cy, z0), segs=segs, smooth=smooth_)


def gable(axis, c, h, a0, a1, z, rise, over=0.45, wall='stone'):
    """A gabled arm along an axis: the gable walls' triangle (c the middle of its width, h half of it)
    from a0 to a1, and its tiled roof overhanging by `over` at the eaves and the gable ends."""
    tri = [(c - h, z), (c + h, z), (c, z + rise)]
    shell = [(c - h - over, z - 0.25), (c, z + rise + 0.3), (c + h + over, z - 0.25), (c + h + over, z - 0.5), (c, z + rise + 0.05), (c - h - over, z - 0.5)]
    if axis == 'x':
        K.prism_x(wall, a0, a1, tri)
        K.prism_x('roofX', a0 - over, a1 + over, shell)
    else:
        K.prism_y(wall, a0, a1, tri)
        K.prism_y('roofY', a0 - over, a1 + over, shell)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def lights(x, y, z, n, w, h, nx, ny):
    """An arched window of n lights parted by marble colonnettes, in a recess framed by a brick arch."""
    W = n * w + (n - 1) * 0.22
    hh = h + 0.15 + 0.22 * n
    K.relief('brick', x, y, nx, ny, -0.1, 0.12, [(u, z - 0.12 + v) for u, v in K.arch_band(W + 0.6, hh + 0.42, W + 0.24, hh + 0.12, 'round')])
    K.opening('recess', x, y, z - 0.12, W + 0.24, hh + 0.12, nx, ny, 'round', 0.3)
    for i in range(n):
        u = -W / 2 + w / 2 + i * (w + 0.22)
        K.opening('glass', x - ny * u, y + nx * u, z, w, h, nx, ny, 'round', 0.4)
    for i in range(n - 1):
        u = -W / 2 + w + 0.11 + i * (w + 0.22)
        K.relief('trim', x - ny * u, y + nx * u, nx, ny, 0.0, 0.2, [(-0.08, z), (0.08, z), (0.08, z + h - w / 2), (-0.08, z + h - w / 2)])


def ell_band(a_in, r_in, a_out, r_out, z, n=14):
    """A band over an elliptical arch springing at z: out along the outer ellipse, back along the inner."""
    return [(a_out * math.cos(math.pi * j / n), z + r_out * math.sin(math.pi * j / n)) for j in range(n + 1)] + \
           [(a_in * math.cos(math.pi * (n - j) / n), z + r_in * math.sin(math.pi * (n - j) / n)) for j in range(n + 1)]


def iron_cross(x, y, z, h):
    t = 0.04 * h
    K.blob('iron', x, y, z + 0.05 * h, 0.08 * h, 1.0)
    K.box('iron', x - t, y - t, x + t, y + t, z, z + h)
    K.box('iron', x - 0.3 * h, y - t, x + 0.3 * h, y + t, z + 0.62 * h, z + 0.62 * h + 2 * t)


def oct_drum(name, cx, cy, z0, z1, R, w, h, colonnettes, cross_h):
    """An octagonal drum: a window of two lights on each face, the eaves rising in an arch over each
    face with tiles over the arch, marble colonnettes on the corners if asked, the tiled dome, the cross."""
    A, a = R * math.cos(math.pi / 8), R * math.sin(math.pi / 8)
    rise = 0.5 * a
    K.solid('stone', circle(cx, cy, R, 8), z0, z1)
    for k in range(8):
        phi = 2 * math.pi * (k + 0.5) / 8
        nx, ny = math.cos(phi), math.sin(phi)
        fx, fy = cx + A * nx, cy + A * ny
        lights(fx, fy, z1 - h - 0.95, 2, w, h, nx, ny)
        arch = [(a * math.cos(math.pi * j / 14), z1 + rise * math.sin(math.pi * j / 14)) for j in range(15)]
        K.relief('stone', fx, fy, nx, ny, -0.8, 0.0, [(-a, z1 - 0.2), (a, z1 - 0.2)] + arch[1:-1])
        K.relief('brick', fx, fy, nx, ny, -0.1, 0.12, ell_band(a - 0.22, rise - 0.18, a, rise, z1))
        K.relief('roofZ', fx, fy, nx, ny, -0.9, 0.3, ell_band(a, rise, a + 0.05, rise + 0.28, z1))
        if colonnettes:
            b = 2 * math.pi * k / 8
            K.solid('trim', circle(cx + (R + 0.05) * math.cos(b), cy + (R + 0.05) * math.sin(b), 0.17, 8), z0, z1 + 0.05)
    K.band('brick', circle(cx, cy, R, 8), z1 - h - 1.35, z1 - h - 1.1, 0.12)
    rd = A - 0.4
    prof = [(A - 0.2, 0.0), (A - 0.3, rise + 0.15)] + [(rd * math.cos(math.pi / 2 * j / 10), rise + 0.15 + 0.55 * rd * math.sin(math.pi / 2 * j / 10))
                                                      for j in range(11)]
    ring(name + 'Dome', M['hlTileZ'], prof, z1, cx, cy, segs=48, smooth_=True)
    iron_cross(cx, cy, z1 + rise + 0.1 + 0.55 * rd, cross_h)


# ------------------------------------------------------------------ the Katholikon
K.box('stone', KX0, KY0, KX1, KY1, -0.5, ZK)
K.box('stone', KN, KY0, KX0, KY1, -0.5, ZN)
gable('x', KCY, 4.5, KX0, KX1, ZK, 3.0)
gable('y', KCX, 4.5, KY0, KY1, ZK, 3.0)
for x0, x1 in ((KX0, KCX - 4.5), (KCX + 4.5, KX1)):
    for y0, y1 in ((KY0, KCY - 4.5), (KCY + 4.5, KY1)):
        K.hip('roofZ', x0, y0, x1, y1, ZK - 0.1, 1.1, 0.4)
gable('y', (KN + KX0) / 2, 3.0, KY0, KY1, ZN, 2.0)
K.band('trim', rect(KN, KY0, KX1, KY1), -0.3, 0.6, 0.2)
K.band('brick', rect(KX0, KY0, KX1, KY1), ZK - 0.5, ZK - 0.12, 0.14)
K.band('brick', rect(KN, KY0, KX0, KY1), ZN - 0.5, ZN - 0.12, 0.14)
K.band('brick', rect(KN, KY0, KX1, KY1), 5.45, 5.7, 0.1)
oct_drum('drumK', KCX, KCY, ZK, ZK + 7.0, 5.0, 0.62, 2.3, False, 1.8)

# its windows on the south (two and three lights), on the east over the apses, in the gables
for x, n, w, h1, z2, w2, h2 in ((KCX, 3, 0.75, 2.4, 6.0, 0.85, 3.0), (KX0 + 1.75, 2, 0.6, 2.0, 6.2, 0.6, 2.4), (KX1 - 1.75, 2, 0.6, 2.0, 6.2, 0.6, 2.4),
                                ((KN + KX0) / 2, 2, 0.6, 2.0, 5.9, 0.6, 2.0)):
    lights(x, KY0, 1.6, n, w, h1, 0.0, -1.0)
    lights(x, KY0, z2, n, w2, h2, 0.0, -1.0)
lights(KCX, KY0, ZK + 0.2, 2, 0.45, 1.2, 0.0, -1.0)
lights(KX1, KCY, ZK + 0.2, 2, 0.45, 1.2, 1.0, 0.0)
for y in (KY0 + 1.5, KY1 - 1.5):
    lights(KX1, y, 7.6, 2, 0.5, 1.8, 1.0, 0.0)
K.portal(KN, KCY, 0.0, 2.0, 3.2, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='brick', door='door', step=0.3)
K.apse(KX1, KCY, 3.4, 8.0, 1.6, 0.0, wall='stone', roof='roofZ', trim='trim', recess='recess', sides=3, windows=(-60.0, 0.0, 60.0), window_w=0.7,
       window_h=2.6, plinth=0.6)
for y in (KY0 + 1.5, KY1 - 1.5):
    K.apse(KX1, y, 1.3, 6.2, 1.0, 0.0, wall='stone', roof='roofZ', trim='trim', recess='recess', sides=3, windows=(0.0,), window_w=0.4, window_h=1.6,
           plinth=0.6)

# ------------------------------------------------------------------ the church of the Theotokos
K.box('stone', TX0, TY0, TX1, TY1, -0.5, ZT)
K.box('stone', TN, TY0, TX0, TY1, -0.5, ZTN)
gable('x', TCY, 2.4, TX0, TX1, ZT, 2.2)
gable('y', TCX, 2.4, TY0, TY1, ZT, 2.2)
for x0, x1 in ((TX0, TCX - 2.4), (TCX + 2.4, TX1)):
    for y0, y1 in ((TY0, TCY - 2.4), (TCY + 2.4, TY1)):
        K.hip('roofZ', x0, y0, x1, y1, ZT - 0.1, 0.9, 0.4)
gable('y', (TN + TX0) / 2, 2.0, TY0, TY1, ZTN, 1.4)
K.band('trim', rect(TN, TY0, TX1, TY1), -0.3, 0.6, 0.2)
K.band('brick', rect(TX0, TY0, TX1, TY1), ZT - 0.5, ZT - 0.12, 0.14)
K.band('brick', rect(TN, TY0, TX0, TY1), ZTN - 0.5, ZTN - 0.12, 0.14)
oct_drum('drumT', TCX, TCY, ZT, ZT + 6.5, 2.8, 0.4, 2.2, True, 1.3)
for y in (TY0 + 1.3, TY1 - 1.4):
    lights(TX1, y, 5.4, 2, 0.4, 1.5, 1.0, 0.0)
for x in (TX0 + 1.3, TX1 - 1.3):
    lights(x, TY1, 4.6, 2, 0.45, 1.8, 0.0, 1.0)
K.apse(TX1, TCY, 2.2, 6.0, 1.3, 0.0, wall='stone', roof='roofZ', trim='trim', recess='recess', sides=3, windows=(-60.0, 0.0, 60.0), window_w=0.45,
       window_h=1.8, plinth=0.6)
for y in (TY0 + 1.3, TY1 - 1.4):
    K.apse(TX1, y, 0.9, 4.6, 0.8, 0.0, wall='stone', roof='roofZ', trim='trim', recess='recess', sides=3, windows=(0.0,), window_w=0.3, window_h=1.2,
           plinth=0.6)

# ------------------------------------------------------------------ the bell tower
BX0, BY0, BX1, BY1 = -13.4, 6.7, -9.0, 11.1
K.box('stone', BX0, BY0, BX1, BY1, -0.5, 17.0)
K.band('trim', rect(BX0, BY0, BX1, BY1), -0.3, 0.6, 0.2)
for z in (6.0, 13.4):
    K.band('brick', rect(BX0, BY0, BX1, BY1), z, z + 0.3, 0.12)
K.band('brick', rect(BX0, BY0, BX1, BY1), 16.6, 17.0, 0.18)
K.hip('roofZ', BX0, BY0, BX1, BY1, 16.95, 2.6, 0.45)
BCX, BCY = (BX0 + BX1) / 2, (BY0 + BY1) / 2
for nx, ny, d in ((1.0, 0.0, (BX1 - BX0) / 2), (-1.0, 0.0, (BX1 - BX0) / 2), (0.0, 1.0, (BY1 - BY0) / 2), (0.0, -1.0, (BY1 - BY0) / 2)):
    fx, fy = BCX + nx * d, BCY + ny * d
    for u in (-0.85, 0.85):
        K.opening('recess', fx - ny * u, fy + nx * u, 13.9, 1.2, 2.3, nx, ny, 'round', 0.3)
        K.opening('glass', fx - ny * u, fy + nx * u, 14.0, 0.95, 2.1, nx, ny, 'round', 0.5)
    K.relief('trim', fx, fy, nx, ny, 0.0, 0.2, [(-0.1, 13.9), (0.1, 13.9), (0.1, 15.4), (-0.1, 15.4)])
    K.opening('recess', fx, fy, 8.0, 0.6, 1.6, nx, ny, 'round', 0.3)
    K.opening('glass', fx, fy, 8.1, 0.36, 1.35, nx, ny, 'round', 0.4)

# ------------------------------------------------------------------ the monks' cells round the court
def cells(axis, u0, u1, c0, c1, face):
    """A two-storey range of cells: rubble walls, a tiled gable roof, an arcade below and windows with a
    wooden gallery above on its face to the court (face: the court's side, -1 or 1, across the range)."""
    if axis == 'x':
        K.box('cell', u0, c0, u1, c1, -0.5, 7.0)
        gable('x', (c0 + c1) / 2, (c1 - c0) / 2, u0, u1, 7.0, 1.6, wall='cell')
        nx, ny, fc = 0.0, float(face), (c1 if face > 0 else c0)
    else:
        K.box('cell', c0, u0, c1, u1, -0.5, 7.0)
        gable('y', (c0 + c1) / 2, (c1 - c0) / 2, u0, u1, 7.0, 1.6, wall='cell')
        nx, ny, fc = float(face), 0.0, (c1 if face > 0 else c0)

    def at(u, d=0.0):
        return (u, fc + ny * d) if axis == 'x' else (fc + nx * d, u)
    n = int((u1 - u0 - 1.0) / 3.0)
    for k in range(n):
        u = u0 + (u1 - u0) * (k + 0.5) / n
        K.opening('cellShade', *at(u), 0.0, 1.9, 2.7, nx, ny, 'round', 0.4)
        K.opening('glass', *at(u), 4.4, 0.8, 1.2, nx, ny, 'rect', 0.4)
        for s in (-1, 1):
            K.opening('wood', *at(u + s * 0.68), 4.35, 0.5, 1.3, nx, ny, 'rect', 0.36)
    for k in range(1, n):
        K.chimney(*at(u0 + (u1 - u0) * k / n, -1.2), 7.5, 2.0, 0.7, role='cell', cap='roofZ')
    gx0, gy0 = at(u0 + 0.5, 0.0)
    gx1, gy1 = at(u1 - 0.5, 1.2)
    K.box('wood', gx0, gy0, gx1, gy1, 3.5, 3.7)
    rx0, ry0 = at(u0 + 0.5, 1.08)
    K.box('wood', rx0, ry0, gx1, gy1, 4.55, 4.68)
    m = int((u1 - u0 - 1.0) / 1.2)
    for k in range(m + 1):
        px, py = at(u0 + 0.5 + (u1 - u0 - 1.0) * k / m, 1.14)
        K.box('wood', px - 0.06, py - 0.06, px + 0.06, py + 0.06, 3.7, 4.6)


cells('x', -11.0, 8.0, 12.5, 16.5, -1)
cells('y', -15.0, 4.0, -19.0, -15.5, 1)

# ------------------------------------------------------------------ the parapet, cypresses, olive trees, people
def sweep(role, prof, a0, a1, step=1.0):
    """A closed (r, z) profile swept round the tile's middle from angle a0 to a1 (degrees)."""
    bm = K.bm(role)
    n = max(2, int(abs(a1 - a0) / step))
    rings = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        c, s_ = math.cos(a), math.sin(a)
        rings.append([bm.verts.new(PL.p(PL.ox + r * c, PL.oy + r * s_, z)) for r, z in prof])
    m = len(prof)
    for ra, rb in zip(rings, rings[1:]):
        for j in range(m):
            bm.faces.new((ra[j], ra[(j + 1) % m], rb[(j + 1) % m], rb[j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


R0 = PL.reach - 1.0
sweep('cell', [(R0, -0.5), (R0 + 0.55, -0.5), (R0 + 0.55, 1.0), (R0, 1.0)], -140.0, 60.0)
sweep('trim', [(R0 - 0.08, 1.0), (R0 + 0.63, 1.0), (R0 + 0.63, 1.18), (R0 - 0.08, 1.18)], -140.0, 60.0)


def cypress(x, y, h, r, seed):
    z = H(x, y)
    ring(f'cypress{seed}', M['hlCypress'], [(0.0, 0.0), (r * 0.8, 0.08 * h), (r, 0.3 * h), (r * 0.82, 0.62 * h), (r * 0.4, 0.88 * h), (0.0, h)], z, x, y,
         segs=16, smooth_=True)


def olive(x, y, h, seed):
    lr = random.Random(seed)
    z = H(x, y)
    tube(f'oliveTrunk{seed}', M['trunk'], [PL.p(x, y, z - 0.2), PL.p(x + 0.3, y + 0.2, z + h * 0.35), PL.p(x + 0.1, y + 0.4, z + h * 0.55)], 0.28 * S)
    for j in range(7):
        a = 2 * math.pi * j / 7 + lr.uniform(-0.3, 0.3)
        K.blob('olive', x + 1.4 * math.cos(a), y + 1.4 * math.sin(a), z + h * lr.uniform(0.6, 0.78), lr.uniform(1.0, 1.4), 0.75)
    K.blob('olive', x, y, z + h * 0.85, 1.5, 0.7)


for k, (ang, h) in enumerate(((-135.0, 11.0), (-115.0, 9.0), (40.0, 10.0), (55.0, 12.0), (130.0, 12.0), (145.0, 10.5))):
    x, y = PL.ox + (PL.reach - 2.6) * math.cos(math.radians(ang)), PL.oy + (PL.reach - 2.6) * math.sin(math.radians(ang))
    cypress(x, y, h, 1.15, k)
for k, ang in enumerate((-90.0, -10.0, 20.0)):
    x, y = PL.ox + (PL.reach - 4.5) * math.cos(math.radians(ang)), PL.oy + (PL.reach - 4.5) * math.sin(math.radians(ang))
    olive(x, y, 5.0, k)

spots = [(14.5, -12.0), (16.0, -4.0), (5.0, -20.0), (-3.0, -21.0), (12.5, 5.5), (-8.0, -20.5), (-6.0, 6.0), (2.0, 10.5)]
K.people([(x, y, H(x, y)) for x, y in spots], PL.people_scale(1.3), seed=1011)

K.build({'stone': M['hlStone'], 'trim': M['hlTrim'], 'brick': M['hlBrick'], 'recess': M['hlRecess'], 'glass': M['hlGlass'], 'dark': M['hlGlass'],
         'door': M['hlDoor'], 'roofX': M['hlTileX'], 'roofY': M['hlTileY'], 'roofZ': M['hlTileZ'], 'cell': M['hlCell'], 'cellShade': M['hlCellShade'],
         'wood': M['hlWood'], 'iron': M['hlIron'], 'olive': M['hlOlive']})

R = Matrix.Rotation(math.radians(-85.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('hosios-loukas')

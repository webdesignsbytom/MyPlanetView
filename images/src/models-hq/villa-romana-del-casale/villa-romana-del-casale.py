# Villa Romana del Casale near Piazza Armerina, Sicily, the late Roman country palace famous for its floor
# mosaics, in the high-quality look (hq.py, parts.py), laid out in metres and seen from the west, the way
# visitors come in. In the middle the great peristyle: its garden of lawn and gravel walks round a
# four-lobed fountain, ringed by marble columns with bases and capitals, the walks paved in mosaic
# (medallions in wreaths), covered on three sides by lean-to copper roofs on an architrave, open at the
# front. Round it the rooms under their modern covers, as the site shows them today: the Roman walls'
# rubble footings, rendered walls above, clerestory windows under the eaves, copper hipped roofs with
# standing seams, doors and downpipes. Behind, the long corridor of the Great Hunt with an apse at each end
# and its clerestory over the peristyle's roof, the basilica rising behind it with its apse, and the private
# apartments either side. In front, the triple-arched entrance gate and the horseshoe atrium with its
# columns, mosaic walk and fountain; the Room of the Ten Maidens open to the sky with its mosaic floor; the
# baths: the calidaria's broken walls over their hypocaust pillars, and the octagonal frigidarium with its
# apses under a copper roof. Umbrella pines, cypresses and olives round the edge, visitors on the walks.
# Run: blender -b --factory-startup -P villa-romana-del-casale.py -- villa-romana-del-casale-1024.png 1024 villa-romana-del-casale.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(320)
PL = Plan(0.042, origin=(0.0, 0.0))
S = PL.S


def node_math(nt, op, a, b=None):
    """A Math node doing `op` on a and b (each a socket or a number)."""
    nd = nt.nodes.new('ShaderNodeMath')
    nd.operation = op
    for k, v in enumerate((a, b)):
        if isinstance(v, (int, float)):
            nd.inputs[k].default_value = v
        elif v is not None:
            nt.links.new(v, nd.inputs[k])
    return nd.outputs[0]


def copper(name):
    """Pre-weathered copper sheet, its standing seams running down each slope: seams spaced along x on
    the slopes facing +-y, along y on the slopes facing +-x."""
    mat = material(name, '#86604a', 0.45, vary='#7a5a46', vary_scale=9, metallic=0.4)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Normal'], sep.inputs[0])
    faces_y = node_math(nt, 'GREATER_THAN', node_math(nt, 'ABSOLUTE', sep.outputs['Y']), node_math(nt, 'ABSOLUTE', sep.outputs['X']))
    seams = []
    for axis in ('X', 'Y'):
        wave = n.new('ShaderNodeTexWave')
        wave.wave_type = 'BANDS'
        wave.bands_direction = axis
        wave.inputs['Scale'].default_value = 2 * math.pi / (20.0 * 0.8 * S)
        l.new(tc.outputs['Object'], wave.inputs['Vector'])
        seams.append(node_math(nt, 'POWER', wave.outputs['Fac'], 4.0))
    height = node_math(nt, 'ADD', seams[1], node_math(nt, 'MULTIPLY', faces_y, node_math(nt, 'SUBTRACT', seams[0], seams[1])))
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.8
    l.new(height, bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def mosaic(name, ground, band, figures, period):
    """A Roman geometric floor mosaic: a dark lattice of squares `period` metres across on a pale ground,
    a diamond in each square in tesserae of the colours given."""
    mat = material(name, ground, 0.6)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs[0])
    uv = [node_math(nt, 'ABSOLUTE', node_math(nt, 'SUBTRACT', node_math(nt, 'FRACT', node_math(nt, 'MULTIPLY', sep.outputs[axis], 1.0 / (period * S))), 0.5))
          for axis in ('X', 'Y')]
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.0 / (0.25 * S)
    noise.inputs['Detail'].default_value = 4.0
    l.new(tc.outputs['Object'], noise.inputs['Vector'])
    lattice = node_math(nt, 'GREATER_THAN', node_math(nt, 'MAXIMUM', uv[0], uv[1]), 0.43)
    diamond = node_math(nt, 'LESS_THAN', node_math(nt, 'ADD', uv[0], uv[1]), 0.3)
    figure = node_math(nt, 'MULTIPLY', diamond, node_math(nt, 'SUBTRACT', 0.75, node_math(nt, 'MULTIPLY', noise.outputs['Fac'], 0.5)))
    t = node_math(nt, 'SUBTRACT', node_math(nt, 'SUBTRACT', 0.95, node_math(nt, 'MULTIPLY', lattice, 0.2)), figure)
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    stops = [(0.0, figures[0]), (0.2, figures[1]), (0.245, figures[2]), (0.3, figures[3]), (0.6, band), (0.85, ground)]
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[1][0], lin(stops[1][1])
    for pos, col in stops[2:]:
        el = els.new(pos)
        el.color = lin(col)
    l.new(t, ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['vrGrass'] = material('vrGrass', '#8a9a4e', 0.9, vary='#99a659', vary_scale=10, bump=0.3, bump_scale=200)
M['vrLawn'] = material('vrLawn', '#76a047', 0.88, vary='#83aa50', vary_scale=14, bump=0.3, bump_scale=220)
M['vrGravel'] = material('vrGravel', '#cdbb99', 0.95, vary='#bfac89', vary_scale=40, bump=0.35, bump_scale=300)
M['vrEarth'] = material('vrEarth', '#b39271', 0.95, vary='#a5855f', vary_scale=25, bump=0.3, bump_scale=200)
M['vrRender'] = material('vrRender', '#dcbc93', 0.85, vary='#d2b086', vary_scale=6, bump=0.12, bump_scale=160)
M['vrRoman'] = rubble('vrRoman', '#a8916f', '#cdbfa2', 0.36, 0.24, S, vary='#97805f', joint=0.07)
M['vrStone'] = ashlar('vrStone', '#cdbb9a', '#ece4d4', '#c4b190', 1.4, 0.6, S)
for nd in M['vrStone'].node_tree.nodes:           # big blocks, their joints only just pressed in
    if nd.bl_idname == 'ShaderNodeBump':
        nd.inputs['Strength'].default_value = 0.2
M['vrMarble'] = material('vrMarble', '#e8e2d6', 0.45, vary='#ddd6c8', vary_scale=20)
M['vrCopper'] = copper('vrCopper')
M['vrFascia'] = material('vrFascia', '#6f5241', 0.5, metallic=0.3)
M['vrTrim'] = material('vrTrim', '#ebe3d2', 0.6)
M['vrGlass'] = material('vrGlass', '#2e383c', 0.12, coat=0.6)
M['vrDark'] = material('vrDark', '#2b2520', 0.9)
M['vrMosaic'] = mosaic('vrMosaic', '#e3d3b0', '#5f604f', ('#3d3a35', '#c08a4a', '#a8653f', '#6f8a8a'), 1.3)
M['vrMosaicB'] = mosaic('vrMosaicB', '#dccaa6', '#4f5a63', ('#3a3835', '#c79552', '#8f6a4c', '#5f7f8a'), 1.0)
M['vrBrick'] = material('vrBrick', '#a3795c', 0.85, vary='#946b50', vary_scale=40)
M['vrWater'] = material('vrWater', '#3f8ea4', 0.06, vary='#4a9bb0', vary_scale=4, bump=0.05, bump_scale=40, coat=0.8)
M['vrPine'] = material('vrPine', '#46672f', 0.8, vary='#557838', vary_scale=14)
M['vrCypress'] = material('vrCypress', '#3c5a30', 0.85, vary='#47663a', vary_scale=20)
M['vrOlive'] = material('vrOlive', '#7d8f5c', 0.8, vary='#8c9c68', vary_scale=14)
M['vrShrub'] = material('vrShrub', '#567a3a', 0.85, vary='#638743', vary_scale=16)


# ------------------------------------------------------------------ the ground
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


AX, AY = -11.0, -16.5                             # the atrium's centre
CAL = [(5.0, 8.0), (8.0, 11.0), (11.0, 14.0)]     # the three calidaria, side by side
CY0, CY1 = -25.5, -20.5


def in_pit(X, Y):
    return CY0 + 0.3 < Y < CY1 - 0.3 and any(a + 0.3 < X < b - 0.3 for a, b in CAL)


def H(X, Y):
    if in_pit(X, Y):
        return -0.9                               # the calidaria's floors are gone, down to the hypocaust
    return 0.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if z < -0.3 * S or nz < 0.6:
        return 2
    if abs(X) < 11.6 and abs(Y) < 3.6:
        return 1 if abs(X) < 0.8 or abs(Y) < 0.8 else 3
    if -20.0 < X < 23.0 and -11.0 < Y < -8.0:
        return 1
    if 1.0 < X < 24.5 and -27.0 < Y < -11.0:
        return 2
    if (Y > AY and math.hypot(X - AX, Y - AY) < 7.8) or (abs(X - AX) < 7.8 and -24.5 < Y <= AY) or (abs(X - AX) < 2.0 and Y < -24.0):
        return 1
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['vrGrass'], M['vrGravel'], M['vrEarth'], M['vrLawn']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sheet(role, corners, thick=0.22):
    """A sloping roof sheet through the corners (x, y, z), `thick` metres deep."""
    bm = K.bm(role)
    top = [bm.verts.new(PL.p(*c)) for c in corners]
    bot = [bm.verts.new(PL.p(x, y, z - thick)) for x, y, z in corners]
    bm.faces.new(top)
    bm.faces.new(bot[::-1])
    for k in range(len(corners)):
        j = (k + 1) % len(corners)
        bm.faces.new((bot[k], bot[j], top[j], top[k]))


def window_row(x0, y0, x1, y1, z, n, w=1.5, h=1.0):
    """n clerestory windows spread along a wall from (x0, y0) to (x1, y1), facing right of that line."""
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    for k in range(n):
        t = (k + 0.5) / n
        K.window(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, w, h, nx, ny, frame='trim', glass='glass', sill=False, depth=0.3)


def door(x, y, nx, ny):
    """A visitors' glazed door through the footing, a little copper canopy over it."""
    K.opening('trim', x, y, 0.0, 2.3, 2.9, nx, ny, 'rect', 0.62)
    K.opening('glass', x, y, 0.0, 1.8, 2.6, nx, ny, 'rect', 0.7)
    K.side_prism('fascia', x, y, nx, ny, 3.0, [(0.0, 3.05), (1.3, 3.05), (1.3, 3.2), (0.0, 3.35)])


def pavilion(x0, y0, x1, y1, h, rise, k, rows=(), doors=()):
    """A modern cover over Roman rooms: the old walls' rubble footing, the rendered walls on it, the copper
    fascia, clerestory windows under the eaves on the sides in rows ('front', 'left', 'right', 'back'),
    doors at (side, along), a downpipe at the front corners and the hipped copper roof."""
    K.box('roman', x0 - 0.15, y0 - 0.15, x1 + 0.15, y1 + 0.15, -0.2, 1.4 + 0.012 * k)
    K.box('render', x0, y0, x1, y1, 1.3, h)
    K.band('fascia', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h - 0.45, h, 0.12)
    K.hip('cu', x0, y0, x1, y1, h - 0.03, rise, over=0.75)
    sides = {'front': (x0, y0, x1, y0), 'right': (x1, y0, x1, y1), 'back': (x1, y1, x0, y1), 'left': (x0, y1, x0, y0)}
    for side in rows:
        ax, ay, bx, by = sides[side]
        window_row(ax, ay, bx, by, h - 2.0, max(1, int(math.hypot(bx - ax, by - ay) / 2.8)))
    for side, u in doors:
        ax, ay, bx, by = sides[side]
        L = math.hypot(bx - ax, by - ay)
        door(ax + (bx - ax) * u, ay + (by - ay) * u, (by - ay) / L, -(bx - ax) / L)
    for px in (x0 - 0.32, x1 + 0.17):
        K.box('fascia', px, y0 - 0.32, px + 0.15, y0 - 0.17, 0.0, h - 0.45)


def footing_arc(cx, cy, r, facing, z1):
    """The rubble footing round an apse at (cx, cy) facing `facing` degrees."""
    f = math.radians(facing)
    arc = [(cx + r * math.cos(f - math.pi / 2 + math.pi * j / 24), cy + r * math.sin(f - math.pi / 2 + math.pi * j / 24)) for j in range(25)]
    bx, by = -0.4 * math.cos(f), -0.4 * math.sin(f)
    K.band('roman', arc + [(arc[-1][0] + bx, arc[-1][1] + by), (arc[0][0] + bx, arc[0][1] + by)], -0.2, z1, 0.15)


def ruin_wall(x0, y0, x1, y1, lo, hi, gaps, lr, z0=-0.2, thick=0.6):
    """A broken Roman wall from (x0, y0) to (x1, y1), its top ragged between lo and hi, with gaps
    (fractions along it) for doorways."""
    L = math.hypot(x1 - x0, y1 - y0)
    a = math.atan2(y1 - y0, x1 - x0)
    n = max(2, int(L / 0.8))
    for k in range(n):
        t = (k + 0.5) / n
        if any(abs(t - g) < 0.7 / L for g in gaps):
            continue
        top = lo + (hi - lo) * (0.5 + 0.5 * math.sin(5.3 * t + lo * 7)) + lr.uniform(-0.12, 0.12)
        K.turned_box('roman', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, L / n + 0.03, thick, z0, max(0.25, top) + 0.004 * k, a)


def ruin_arc(cx, cy, r, a0, a1, lo, hi, lr):
    """A broken Roman wall round an arc of radius r about (cx, cy), from a0 to a1 degrees."""
    n = max(3, int(r * math.radians(abs(a1 - a0)) / 0.7))
    for k in range(n):
        a = math.radians(a0 + (a1 - a0) * (k + 0.5) / n)
        top = lo + (hi - lo) * (0.5 + 0.5 * math.sin(3.1 * k + lo * 5)) + lr.uniform(-0.1, 0.1)
        K.turned_box('roman', cx + r * math.cos(a), cy + r * math.sin(a), r * math.radians(abs(a1 - a0)) / n + 0.06, 0.6, -0.2, max(0.25, top) + 0.004 * k, a + math.pi / 2)


# ------------------------------------------------------------------ the peristyle: mosaic walks, columns, lean-to roofs, garden
PX, PY = 16.0, 8.0                                # the walks' outer walls
IX, IY = 12.0, 4.0                                # the column lines
FL = 0.45                                         # the walks' floor
for x0, y0, x1, y1 in ((-PX, -PY, PX, -IY - 0.4), (-PX, IY + 0.4, PX, PY), (-PX, -IY - 0.4, -IX - 0.4, IY + 0.4), (IX + 0.4, -IY - 0.4, PX, IY + 0.4)):
    K.box('mosaic', x0, y0, x1, y1, -0.1, FL)
for x0, y0, x1, y1 in ((-IX - 0.4, -IY - 0.4, IX + 0.4, -IY + 0.4), (-IX - 0.4, IY - 0.4, IX + 0.4, IY + 0.4),
                       (-IX - 0.4, -IY + 0.4, -IX + 0.4, IY - 0.4), (IX - 0.4, -IY + 0.4, IX + 0.4, IY - 0.4)):
    K.box('marble', x0, y0, x1, y1, -0.1, FL + 0.12)
ZC, CH = FL + 0.12, 3.35                          # the columns' foot and height
K.colonnade(-IX, -IY, IX, -IY, 11, ZC, CH, 0.28, M['vrMarble'], name='colFront')
K.colonnade(-IX, IY, IX, IY, 11, ZC, CH, 0.28, M['vrMarble'], name='colBack')
for s in (-1, 1):
    K.colonnade(s * IX, -2.0, s * IX, 2.0, 3, ZC, CH, 0.28, M['vrMarble'], name=f'colSide{s + 1}')
ZA = ZC + CH                                      # the architrave on the back and side columns
K.box('marble', -IX - 0.3, IY - 0.3, IX + 0.3, IY + 0.3, ZA, ZA + 0.3)
for s in (-1, 1):
    K.box('marble', s * IX - 0.3, -IY - 0.3, s * IX + 0.3, IY - 0.3, ZA, ZA + 0.3)
ZO, DROP = 5.6, 0.3                               # the lean-to roofs: 5.6 m at the wall, falling 0.3 m a metre
ZI = ZO - DROP * (PX - IX + 0.4)
sheet('cu', [(-PX, -IY - 0.3, ZO), (-IX + 0.4, -IY - 0.3, ZI), (-IX + 0.4, IY - 0.4, ZI), (-PX, PY, ZO)])
sheet('cu', [(PX, -IY - 0.3, ZO), (PX, PY, ZO), (IX - 0.4, IY - 0.4, ZI), (IX - 0.4, -IY - 0.3, ZI)])
sheet('cu', [(-PX, PY, ZO), (-IX + 0.4, IY - 0.4, ZI), (IX - 0.4, IY - 0.4, ZI), (PX, PY, ZO)])
lr = random.Random(4)
ruin_wall(-PX, -PY - 0.1, -12.6, -PY - 0.1, 0.8, 1.1, (), lr)          # the front walk's low outer wall, a way through from the atrium
ruin_wall(-9.4, -PY - 0.1, PX, -PY - 0.1, 0.8, 1.15, (), lr)
QF = [(2.7 * (0.8 + 0.2 * math.cos(4 * t)) * math.cos(t), 2.7 * (0.8 + 0.2 * math.cos(4 * t)) * math.sin(t)) for t in [2 * math.pi * j / 64 for j in range(64)]]
K.band('marble', QF, -0.1, 0.6, 0.35)             # the four-lobed fountain in the garden
K.solid('water', QF, -0.1, 0.42)
K.box('marble', -0.4, -0.4, 0.4, 0.4, 0.3, 1.0)
lathe('fountainBowl', M['vrMarble'], [(0.0, 0.0), (0.25 * S, 0.0), (0.7 * S, 0.3 * S), (0.75 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(0, 0, 1.0), segs=24, smooth=True)
for sx in (-1, 1):                                # clipped shrubs in the garden's corners
    for sy in (-1, 1):
        for X in (4.0, 8.0, 10.6):
            K.blob('shrub', sx * X, sy * 2.6, 0.45, 0.75, 0.8)

# ------------------------------------------------------------------ the covered rooms round the peristyle
pavilion(-25.0, -8.0, -PX, 0.5, 6.4, 2.3, 0, rows=('front', 'left'), doors=(('front', 0.45),))
pavilion(-25.0, 0.5, -PX, 8.0, 7.2, 2.5, 1, rows=('left',))
pavilion(PX, -8.0, 25.0, 1.0, 7.0, 2.4, 2, rows=('front',), doors=(('front', 0.6),))
pavilion(PX, 1.0, 25.0, 8.0, 6.4, 2.2, 3, rows=('right',))

# the corridor of the Great Hunt across the back, an apse at each end
CX, CY0R, CY1R, CHt = 22.0, PY, 13.5, 7.6
K.box('roman', -CX, CY0R - 0.15, CX, CY1R + 0.15, -0.2, 1.43)
K.box('render', -CX, CY0R, CX, CY1R, 1.3, CHt)
K.band('fascia', [(-CX, CY0R), (CX, CY0R), (CX, CY1R), (-CX, CY1R)], CHt - 0.45, CHt, 0.12)
sheet('cu', [(-CX, CY0R - 0.75, CHt - 0.25), (CX, CY0R - 0.75, CHt - 0.25), (CX, (CY0R + CY1R) / 2, CHt + 1.9), (-CX, (CY0R + CY1R) / 2, CHt + 1.9)], 0.3)
sheet('cu', [(CX, CY1R + 0.75, CHt - 0.25), (-CX, CY1R + 0.75, CHt - 0.25), (-CX, (CY0R + CY1R) / 2, CHt + 1.9), (CX, (CY0R + CY1R) / 2, CHt + 1.9)], 0.3)
K.prism_x('render', -CX, CX, [(CY0R, CHt - 0.02), (CY1R, CHt - 0.02), ((CY0R + CY1R) / 2, CHt + 1.55)])
window_row(-15.0, CY0R, 15.0, CY0R, 6.05, 11, w=1.6, h=0.85)
for s in (-1, 1):
    K.apse(s * CX, (CY0R + CY1R) / 2, 2.75, CHt - 0.6, 1.6, 0 if s > 0 else 180, wall='render', roof='cu', trim='fascia', recess='dark', plinth=0)
    footing_arc(s * CX, (CY0R + CY1R) / 2, 2.75, 0 if s > 0 else 180, 1.43)

# the basilica behind it, its apse to the east
BX, BY0, BY1, BH = 6.5, CY1R, 27.0, 11.5
K.box('roman', -BX - 0.15, BY0, BX + 0.15, BY1 + 0.15, -0.2, 1.46)
K.box('render', -BX, BY0, BX, BY1, 1.3, BH)
K.band('fascia', [(-BX, BY0), (BX, BY0), (BX, BY1), (-BX, BY1)], BH - 0.45, BH, 0.12)
K.prism_y('render', BY0, BY1, [(-BX, BH - 0.02), (BX, BH - 0.02), (0.0, BH + 2.6)])
sheet('cu', [(-BX - 0.75, BY0 - 0.6, BH - 0.3), (0.0, BY0 - 0.6, BH + 2.95), (0.0, BY1 + 0.6, BH + 2.95), (-BX - 0.75, BY1 + 0.6, BH - 0.3)], 0.3)
sheet('cu', [(BX + 0.75, BY1 + 0.6, BH - 0.3), (0.0, BY1 + 0.6, BH + 2.95), (0.0, BY0 - 0.6, BH + 2.95), (BX + 0.75, BY0 - 0.6, BH - 0.3)], 0.3)
window_row(-BX, BY1 - 1.0, -BX, BY0 + 1.0, BH - 2.4, 5, w=1.4, h=1.5)
window_row(BX, BY0 + 1.0, BX, BY1 - 1.0, BH - 2.4, 5, w=1.4, h=1.5)
for x, z in ((-2.4, BH + 0.1), (0.0, BH + 0.6), (2.4, BH + 0.1)):
    K.window(x, BY0, z, 1.0, 1.1, 0.0, -1.0, frame='trim', glass='glass', sill=False, depth=0.3)
K.apse(0.0, BY1, 5.5, BH - 2.0, 2.4, 90, wall='render', roof='cu', trim='fascia', recess='dark', plinth=0, windows=(-50, 0, 50), window_w=1.2, window_h=2.0)
footing_arc(0.0, BY1, 5.5, 90, 1.46)

# the private apartments either side of the basilica
pavilion(-20.0, CY1R, -13.0, 21.5, 6.6, 2.2, 4, rows=('left',))
pavilion(-12.5, CY1R, -BX, 23.5, 7.6, 2.3, 5, rows=('left',))
pavilion(BX, CY1R, 12.5, 24.0, 7.2, 2.3, 6)
pavilion(13.0, CY1R, 20.0, 21.0, 6.4, 2.1, 7, rows=('right',))


# ------------------------------------------------------------------ the entrance: the triple-arched gate and the horseshoe atrium
def horseshoe(r):
    """The atrium's outline at radius r: up the left side from the gate's end, round the back, down the right."""
    side = [-24.0, -22.0, -20.0]
    return ([(AX - r, y) for y in side] + [(AX + r * math.cos(math.pi - math.pi * j / 14), AY + r * math.sin(math.pi - math.pi * j / 14)) for j in range(15)]
            + [(AX + r, y) for y in reversed(side)])


def ring(role, r0, r1, z0, z1):
    a, b = horseshoe(r0), horseshoe(r1)
    for k in range(len(a) - 1):
        K.solid(role, [a[k], a[k + 1], b[k + 1], b[k]], z0, z1)


ring('marble', 5.1, 5.9, -0.1, 0.4)               # the stylobate
ring('mosaicB', 5.9, 7.2, -0.1, 0.32)             # the walk round it, paved in mosaic
ring('roman', 7.2, 7.8, -0.2, 1.3)                # its back wall, broken down low
for k, (x, y) in enumerate([(AX - 5.5, -23.2), (AX - 5.5, -20.6)] + [(AX + 5.5 * math.cos(math.pi - math.pi * j / 6), AY + 5.5 * math.sin(math.pi - math.pi * j / 6)) for j in range(7)]
                           + [(AX + 5.5, -20.6), (AX + 5.5, -23.2)]):
    column(f'atriumCol{k}', M['vrMarble'], *PL.xy(x, y), PL.p(0, 0, 0.4).z, 3.4 * S, 0.25 * S, segs=14)
BASIN = [(AX - 1.9, AY - 3.6), (AX + 1.9, AY - 3.6), (AX + 1.9, AY - 1.4), (AX - 1.9, AY - 1.4)]
K.band('marble', BASIN, -0.1, 0.55, 0.3)
K.solid('water', BASIN, -0.1, 0.4)

GX0, GX1, GY0, GY1, GH = AX - 6.0, AX + 6.0, -29.4, -27.6, 5.0
K.box('stone', GX0, GY0, GX1, GY1, -0.2, GH)
K.cornice('stone', [(GX0, GY0), (GX1, GY0), (GX1, GY1), (GX0, GY1)], GH, out=0.4, h=0.6)
K.box('stone', GX0 + 0.4, GY0 + 0.3, GX1 - 0.4, GY1 - 0.3, GH, GH + 0.8)
GM = (GY0 + GY1) / 2
for x, w, h in ((AX, 3.0, 3.6), (AX - 3.9, 1.5, 2.4), (AX + 3.9, 1.5, 2.4)):
    K.opening('stone', x, GM, 0.0, w + 0.7, h + 0.4, 0.0, -1.0, 'arch', 1.95)
    K.opening('dark', x, GM, 0.0, w, h, 0.0, -1.0, 'arch', 2.02)
for a, b in ((AX - 5.5, AX - 2.33), (AX + 2.33, AX + 5.5)):
    K.pilasters(a, GY0, b, GY0, 1, 0.0, GH - 0.65, w=0.55, out=0.25, role='stone')

# ------------------------------------------------------------------ the Room of the Ten Maidens, open to the sky
lr = random.Random(10)
K.box('mosaicB', 1.8, -15.7, 8.7, -11.3, -0.1, 0.15)
ruin_wall(1.5, -16.0, 9.0, -16.0, 0.4, 0.8, (0.5,), lr)
ruin_wall(9.0, -16.0, 9.0, -11.0, 0.9, 1.5, (), lr)
ruin_wall(9.0, -11.0, 1.5, -11.0, 1.4, 2.0, (), lr)
ruin_wall(1.5, -11.0, 1.5, -16.0, 0.9, 1.4, (0.6,), lr)

# ------------------------------------------------------------------ the baths: the palaestra, the calidaria over their hypocausts, the frigidarium
QX0, QX1, QY0, QY1 = -2.2, 4.2, -27.0, -20.0      # the palaestra, open to the sky, its mosaic floor showing, an apse at each end
QC, QR = (QX0 + QX1) / 2, (QX1 - QX0) / 2
K.solid('mosaic', [(QX1, QY0), (QX1, QY1)] + [(QC + QR * math.cos(math.pi * j / 16), QY1 + QR * math.sin(math.pi * j / 16)) for j in range(1, 16)]
        + [(QX0, QY1), (QX0, QY0)] + [(QC + QR * math.cos(math.pi + math.pi * j / 16), QY0 + QR * math.sin(math.pi + math.pi * j / 16)) for j in range(1, 16)], -0.1, 0.15)
ruin_wall(QX0 - 0.3, QY0, QX0 - 0.3, QY1, 0.7, 1.3, (0.4,), lr)
ruin_wall(QX1 + 0.3, QY1, QX1 + 0.3, QY0, 0.6, 1.1, (0.6,), lr)
ruin_arc(QC, QY1, QR + 0.3, 0.0, 180.0, 1.0, 1.6, lr)
ruin_arc(QC, QY0, QR + 0.3, 180.0, 360.0, 0.3, 0.6, lr)
for a, b in CAL:
    for i in range(4):
        for j in range(7):
            x, y = a + 0.75 + 0.5 * i, CY0 + 0.9 + 0.55 * j
            K.box('brick', x - 0.14, y - 0.14, x + 0.14, y + 0.14, -1.0, -0.12)
            K.box('brick', x - 0.21, y - 0.21, x + 0.21, y + 0.21, -0.12, -0.06)
ruin_wall(CAL[0][0], CY0, CAL[-1][1], CY0, 0.3, 0.7, (), lr, z0=-1.1)
ruin_wall(CAL[-1][1], CY1, CAL[0][0], CY1, 1.8, 2.5, (0.5,), lr, z0=-1.1)
for x in [a for a, b in CAL] + [CAL[-1][1]]:
    ruin_wall(x, CY0, x, CY1, 0.6, 2.2, (), lr, z0=-1.1)

FX, FY, FR, FH = 19.5, -18.5, 4.2, 5.8
OCT = [(FX + FR / math.cos(math.pi / 8) * math.cos(math.pi / 8 + math.pi / 4 * j), FY + FR / math.cos(math.pi / 8) * math.sin(math.pi / 8 + math.pi / 4 * j)) for j in range(8)]
K.band('roman', OCT, -0.2, 1.4, 0.15)
K.solid('render', OCT, -0.2, FH)
K.band('fascia', OCT, FH - 0.45, FH, 0.12)
K.polygon_roof('cu', offset_outline(OCT, 0.7), (FX, FY, FH + 2.6), FH - 0.03)
for a in (180, 225, 270, 315):
    t = math.radians(a)
    K.apse(FX + FR * math.cos(t), FY + FR * math.sin(t), 1.6, 3.4, 1.0, a, wall='render', roof='cu', trim='fascia', recess='dark', plinth=0)
    footing_arc(FX + FR * math.cos(t), FY + FR * math.sin(t), 1.6, a, 1.4)
for a in (135, 180, 225, 270, 315):              # a clerestory window over each apse
    t = math.radians(a)
    K.window(FX + FR * math.cos(t), FY + FR * math.sin(t), FH - 1.05, 1.3, 0.6, math.cos(t), math.sin(t), frame='trim', glass='glass', sill=False, depth=0.3)


# ------------------------------------------------------------------ trees round the edge, visitors
def pine(x, y, h, r, seed):
    """An umbrella pine: a bare trunk leaning a little under a broad, flat crown."""
    lr = random.Random(seed)
    a = lr.uniform(0.0, 2 * math.pi)
    tx, ty = x + 1.0 * math.cos(a), y + 1.0 * math.sin(a)
    tube(f'pineTrunk{seed}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), h * 0.45), PL.p(tx, ty, h - 1.0)], 0.3 * S)
    for k in range(11):
        b = 2 * math.pi * k / 11 + lr.uniform(-0.2, 0.2)
        d = r * (0.25 + 0.5 * (k % 3) / 2)
        K.blob('pine', tx + d * math.cos(b), ty + d * math.sin(b), h - 0.4 + lr.uniform(-0.3, 0.5) - 0.25 * d, lr.uniform(1.4, 2.0), 0.42)


def cypress(x, y, h, r, seed):
    lathe(f'cypress{seed}', M['vrCypress'], [(0.0, 0.0), (r * 0.75 * S, 0.4 * S), (r * S, h * 0.3 * S), (r * 0.7 * S, h * 0.7 * S), (0.0, h * S)], PL.p(x, y, -0.1), segs=16, smooth=True)


def olive(x, y, h, r, seed):
    lr = random.Random(seed)
    tube(f'oliveTrunk{seed}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.3, y - 0.2, h * 0.4), PL.p(x + 0.1, y + 0.2, h * 0.65)], 0.22 * S)
    for k in range(8):
        b = 2 * math.pi * k / 8
        K.blob('olive', x + r * 0.5 * math.cos(b), y + r * 0.5 * math.sin(b), h * 0.75 + lr.uniform(-0.3, 0.4), lr.uniform(1.0, 1.4), 0.7)


for k, (x, y, h, r) in enumerate([(-28.0, -5.0, 9.5, 3.0), (-26.0, 13.0, 10.0, 3.0), (25.5, 14.0, 9.5, 3.0), (29.0, -2.0, 9.0, 2.8)]):
    pine(x, y, h, r, k)
for k, (x, y, h) in enumerate([(-11.0, 30.0, 9.0), (12.0, 30.0, 8.5), (-15.5, 27.0, 8.0)]):
    cypress(x, y, h, 1.1, k)
for k, (x, y) in enumerate([(-25.0, -18.0), (28.0, -14.0)]):
    olive(x, y, 4.5, 2.4, k)

spots = [(0.4, -2.4), (-0.3, 2.6), (-4.0, -9.5), (6.0, -9.8), (12.0, -9.4), (-12.0, -20.0), (-9.8, -13.6), (-10.6, -31.0), (16.0, -12.5),
         (4.8, -17.8), (-7.0, -6.0, FL), (3.0, -5.8, FL), (-19.0, -10.0), (1.0, -23.5, 0.15)]
K.people(spots, PL.people_scale(1.0), seed=320)

K.build({'roman': M['vrRoman'], 'render': M['vrRender'], 'fascia': M['vrFascia'], 'cu': M['vrCopper'], 'trim': M['vrTrim'], 'glass': M['vrGlass'],
         'dark': M['vrDark'], 'mosaic': M['vrMosaic'], 'mosaicB': M['vrMosaicB'], 'marble': M['vrMarble'], 'stone': M['vrStone'],
         'water': M['vrWater'], 'brick': M['vrBrick'], 'shrub': M['vrShrub'], 'pine': M['vrPine'], 'olive': M['vrOlive']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the west front turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('villa-romana-del-casale')

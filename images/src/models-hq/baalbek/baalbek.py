# Baalbek in the high-quality look (hq.py), laid out in metres (drawn closer together, to fit): the
# Roman sanctuary of Heliopolis in the Bekaa valley, in warm limestone on its great platform; the six
# columns of the Temple of Jupiter still standing on the podium's south side under their entablature,
# the tallest columns of the Roman world, the trilithon's three giant blocks in the podium's west face,
# the stumps of the rest of the colonnade and the stair up from the Great Court, its altar, basins and
# exedrae behind; fallen capitals, drums and cornice blocks; and in front, on its own lower ground, the
# Temple of Bacchus, the best preserved of all: its peristyle and stone ceiling along the north and
# west, a few columns standing on the south and one leaning on the cella wall, the roofless cella with
# its half-columns and two tiers of niches, the great doorway with its slipped keystone and the stair
# up to the vanished porch; cypresses and poplars, people.
# Run: blender -b --factory-startup -P baalbek.py -- baalbek-1024.png 1024 baalbek.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(311)
S = 0.019              # metres to the tile's units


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


M['lime'] = material('bbkStone', '#dcc59c', 0.75, vary='#ceb68c', vary_scale=14, bump=0.12, bump_scale=200)
M['limeLight'] = material('bbkLight', '#e9d8b4', 0.72, vary='#ddcba6', vary_scale=14, bump=0.1, bump_scale=200)
M['limeShade'] = material('bbkShade', '#c6aa7f', 0.8, vary='#b79b71', vary_scale=14, bump=0.14, bump_scale=200)
M['podium'] = ashlar('bbkPodium', '#d2b98d', '#a08a64', '#c3a77b', 3.4, 1.25)
M['wall'] = ashlar('bbkWall', '#dcc49a', '#ad956f', '#cdb48b', 2.6, 1.0)
M['court'] = material('bbkCourt', '#cdbb96', 0.9, vary='#bda983', vary_scale=6, bump=0.25, bump_scale=160)
M['gravel'] = material('bbkGravel', '#ddd0b4', 0.9, vary='#cdbfa1', vary_scale=8, bump=0.2, bump_scale=300)
M['granitePink'] = material('bbkGranite', '#b58479', 0.5, vary='#a47469', vary_scale=40, bump=0.06, bump_scale=300)
M['recess'] = material('bbkRecess', '#6e5339', 0.85)
M['basin'] = material('bbkBasin', '#a38f6f', 0.9, vary='#937f61', vary_scale=10)
M['poplar'] = material('poplar', '#5f9440', 0.8, vary='#6ca249', vary_scale=14, bump=0.3, bump_scale=90)
BEFORE = set(bpy.data.objects)

XO, YO = -5.0, 27.0    # the plan's middle
Z0 = G + 0.004
R_MAX = (PLINTH_R - 0.05) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x + XO, y + YO)


def pslab(name, mat, pts, z0, z1, bevel=0.0):
    return slab(name, mat, [tuple(P(x, y, 0).xy) for x, y in pts], Z0 + z0 * S, Z0 + z1 * S, bevel=bevel, margin=0.012)


def box_pts(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def cone(bm, x, y, z0, z1, r0, r1, segs=14):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)))


def obox(bm, x, y, z0, z1, wu, wv, ang=0.0):
    """A box at (x, y) from z0 to z1, wu along the angle `ang`, wv across it."""
    m = Matrix.Translation(P(x, y, (z0 + z1) / 2)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((wu * S, wv * S, (z1 - z0) * S, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def xbox(bm, x0, x1, y0, y1, z0, z1):
    obox(bm, (x0 + x1) / 2, (y0 + y1) / 2, z0, z1, x1 - x0, y1 - y0)


def stair(bm, f, u_bot, u_top, z0, z1, v0, v1, n):
    """n steps rising from u_bot (at z0) to u_top (at z1), v0..v1 across; f maps (u, v, z) to the world."""
    du, dz = (u_top - u_bot) / n, (z1 - z0) / n
    pts = [(u_top, z0), (u_bot, z0)]
    for i in range(n):
        a = u_bot + i * du
        pts += [(a, z0 + (i + 1) * dz), (a + du, z0 + (i + 1) * dz)]
    add_prism(bm, [bm.verts.new(f(u, v0, z)) for u, z in pts], [bm.verts.new(f(u, v1, z)) for u, z in pts])


SHAFT, CAPS, DRUMS, GRAN, STONE, LIGHT = (bmesh.new() for _ in range(6))
FOOT = []          # the plan's busy rectangles, kept clear of trees and scattered stones


def free(x, y, room=2.0):
    return all(not (x0 - room < x < x1 + room and y0 - room < y < y1 + room) for x0, x1, y0, y1 in FOOT)


def col(x, y, z0, h, r, shaft=None, caps=None):
    """A Corinthian column: square plinth, base, tapering shaft, the bell of its capital with a crown of
    leaves, and the abacus."""
    shaft = SHAFT if shaft is None else shaft
    caps = CAPS if caps is None else caps
    obox(caps, x, y, z0, z0 + 0.04 * h, 2.6 * r, 2.6 * r)
    cone(caps, x, y, z0 + 0.04 * h, z0 + 0.075 * h, 1.28 * r, 1.04 * r)
    cone(shaft, x, y, z0 + 0.075 * h, z0 + 0.875 * h, r, 0.86 * r, segs=18)
    cone(caps, x, y, z0 + 0.875 * h, z0 + 0.965 * h, 0.9 * r, 1.42 * r, segs=18)
    cone(caps, x, y, z0 + 0.875 * h, z0 + 0.915 * h, 1.02 * r, 1.12 * r, segs=12)
    obox(caps, x, y, z0 + 0.965 * h, z0 + h, 3.0 * r, 3.0 * r)


def stump(x, y, z0, hs, r, shaft=None, caps=None):
    shaft = SHAFT if shaft is None else shaft
    caps = CAPS if caps is None else caps
    obox(caps, x, y, z0, z0 + 0.8, 2.6 * r, 2.6 * r)
    cone(caps, x, y, z0 + 0.8, z0 + 1.4, 1.28 * r, 1.04 * r)
    if hs > 1.4:
        cone(shaft, x, y, z0 + 1.4, z0 + hs, r, r * 0.98, segs=18)


def drum(x, y, z, r, length, rot):
    m = Matrix.Translation(P(x, y, z + r * 0.9)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    bmesh.ops.create_cone(DRUMS, cap_ends=True, segments=16, radius1=r * S, radius2=r * S, depth=length * S, matrix=m)


def capital(x, y, z, r, rot):
    """A fallen capital lying on its side."""
    m = Matrix.Translation(P(x, y, z + 1.3 * r)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(math.pi / 2 + 0.25, 4, 'Y')
    bmesh.ops.create_cone(CAPS, cap_ends=True, segments=14, radius1=0.9 * r * S, radius2=1.42 * r * S, depth=1.7 * r * S, matrix=m)


def cornice_block(x, y, z, w, ang):
    """A fallen block of the entablature: architrave and frieze with the cornice's overhang."""
    obox(STONE, x, y, z, z + 2.2, w, 2.6, ang)
    off = Vector((-math.sin(ang), math.cos(ang))) * 0.5
    obox(LIGHT, x + off.x, y + off.y, z + 2.2, z + 3.1, w, 3.6, ang)


# ------------------------------------------------------------------ the great platform and the Great Court
PLAT = [(-43.5, -32.0), (44.0, -32.0), (44.0, -36.0), (140.0, -36.0), (140.0, 80.0), (-43.5, 80.0)]
pslab('platform', M['wall'], PLAT, 0.0, 7.0)
pslab('courtFloor', M['court'], [(-42.7, -31.2), (44.8, -31.2), (44.8, -35.2), (140.0, -35.2), (140.0, 80.0), (-42.7, 80.0)], 6.95, 7.1)
FOOT.append((-44.0, 140.0, -36.0, 80.0))

# ------------------------------------------------------------------ the Temple of Jupiter
JX = [-40.0 + 80.0 * k / 18 for k in range(19)]
JY = [-20.0 + 40.0 * k / 9 for k in range(10)]
JZ, JH, JR = 14.8, 19.9, 1.1          # the stylobate's top, a column's height and radius
pslab('jupPodium', M['podium'], box_pts(-44.0, 44.0, -24.0, 24.0), 0.0, 14.0)
pslab('jupMoulding', M['limeShade'], box_pts(-44.4, 44.4, -24.4, 24.4), 13.2, 13.9)

bm = bmesh.new()                       # the west face in its courses: the trilithon's three blocks above
for z0, z1, n in ((0.0, 3.2, 8), (3.2, 7.0, 5), (7.0, 11.4, 3), (11.4, 13.2, 10)):
    y0, w = -24.0, 48.0 / n
    for k in range(n):
        xbox(bm, -44.3, -43.8, y0 + k * w + 0.12, y0 + (k + 1) * w - 0.12, z0 + 0.1, z1 - 0.1)
for z0, z1, n in ((7.0, 11.4, 8), (11.4, 13.2, 16)):                 # and the south face above the court
    x0, w = -44.0, 88.0 / n
    for k in range(n):
        xbox(bm, x0 + k * w + 0.12, x0 + (k + 1) * w - 0.12, -24.3, -23.8, z0 + 0.1, z1 - 0.1)
finish('jupCourses', bm, M['limeShade'], bevel=0.12 * S, smooth_sides=False)

bm = bmesh.new()                       # the stylobate under the colonnade, broken in places
for x0, x1, y0, y1 in ((-42.8, 12.0, -22.8, -17.2), (-42.8, -37.2, -17.2, 17.2), (-42.8, -18.0, 17.2, 22.8), (30.0, 42.8, 17.2, 22.8), (37.2, 42.8, -10.0, 17.2), (20.0, 42.8, -22.8, -17.2)):
    xbox(bm, x0, x1, y0, y1, 13.95, JZ)
finish('jupStylobate', bm, M['lime'], bevel=0.1 * S, smooth_sides=False)

for k in range(1, 7):                  # the six columns
    col(JX[k], JY[0], JZ, JH, JR)
ZE = JZ + JH
bm = bmesh.new()
x0, x1 = JX[1] - 1.7, JX[6] + 1.7
xbox(bm, x0, x1, -21.6, -18.4, ZE, ZE + 1.9)                     # the architrave
xbox(bm, x0 + 0.1, x1 - 0.1, -21.5, -18.5, ZE + 1.9, ZE + 3.5)     # the frieze
finish('jupEntablature', bm, M['lime'], bevel=0.1 * S, smooth_sides=False)
bm = bmesh.new()
xbox(bm, x0 - 0.6, x1 - 1.4, -22.4, -17.6, ZE + 3.5, ZE + 4.2)     # the cornice, its east end broken off
xbox(bm, x0 - 0.9, x1 - 2.6, -22.8, -17.3, ZE + 4.2, ZE + 5.0)
finish('jupCornice', bm, M['limeLight'], bevel=0.1 * S, smooth_sides=False)
bm = bmesh.new()
x = x0 + 0.5
while x < x1 - 2.0:                    # the modillions under the cornice and the lions' and bulls' heads on the frieze
    xbox(bm, x - 0.25, x + 0.25, -22.3, -21.5, ZE + 3.15, ZE + 3.5)
    x += 1.15
for k in range(1, 7):
    for dx in (-1.1, 1.1):
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.42 * S, matrix=Matrix.Translation(P(JX[k] + dx, -21.55, ZE + 2.7)))
finish('jupCarving', bm, M['limeLight'], smooth_sides=False)
FOOT.append((-44.0, 44.0, -24.0, 24.0))

for i, x in enumerate(JX):             # the rest of the colonnade: bases and a drum or two
    for j, y in enumerate(JY):
        if 0 < i < 18 and 0 < j < 9:
            continue
        if j == 0 and 1 <= i <= 6:
            continue
        r = rng.random()
        if r < 0.3:
            continue
        on_stylobate = (y < -17 and (x < 12.0 or x > 20.0)) or (x < -37 and abs(y) < 17.2) or (y > 17 and (x < -18 or x > 30)) or (x > 37 and -10 < y < 17.2)
        stump(x, y, JZ if on_stylobate else 14.0, 1.4 + (rng.random() * 3.5 if r > 0.75 else 0.0), JR)
bm = bmesh.new()                        # the cella's footings, and the podium's later wall where the cella stood
for x0_, x1_, y0_, y1_ in ((-30.0, 26.0, -12.0, -10.4), (-30.0, 10.0, 10.4, 12.0), (-30.0, -28.4, -10.4, 10.4), (18.0, 26.0, 10.4, 12.0)):
    xbox(bm, x0_, x1_, y0_, y1_, 13.9, 15.1)
finish('jupFootings', bm, M['limeShade'], bevel=0.1 * S, smooth_sides=False)

bm = bmesh.new()                        # the stair up from the Great Court
stair(bm, lambda u, v, z: P(u, v, z), 53.0, 44.0, 7.0, 14.0, -14.0, 14.0, 14)
finish('jupStair', bm, M['lime'], bevel=0.05 * S, smooth_sides=False)
bm = bmesh.new()
for s in (-1, 1):
    pts = [(44.0, 7.0), (53.6, 7.0), (53.6, 8.0), (44.0, 14.6)]
    add_prism(bm, [bm.verts.new(P(u, s * 14.0, z)) for u, z in pts], [bm.verts.new(P(u, s * 15.8, z)) for u, z in pts])
finish('jupStairCheeks', bm, M['limeShade'], bevel=0.05 * S, smooth_sides=False)

for x, y, z, w, a in ((-30.0, -27.8, 7.1, 4.6, 0.05), (-22.0, -28.6, 7.1, 4.2, -0.12), (-12.5, -27.6, 7.1, 4.8, 0.2), (-4.0, -28.8, 7.1, 4.0, 1.4),
                      (6.0, -27.9, 7.1, 4.4, -0.3), (26.0, 3.0, 14.0, 4.4, 0.9), (16.0, -6.0, 14.0, 4.0, -0.5)):
    cornice_block(x, y, z, w, a)
for x, y, z, a in ((-38.0, -27.6, 7.1, 0.4), (14.0, -28.2, 7.1, 2.2), (2.0, 8.0, 14.0, 1.0), (-16.0, 4.0, 14.0, 2.6), (30.0, -12.0, 14.0, 0.3)):
    capital(x, y, z, JR, a)
for x, y, z, a, l in ((-26.0, -29.6, 7.1, 0.1, 3.4), (20.0, -29.0, 7.1, 1.7, 3.0), (-6.0, 0.0, 14.0, 0.6, 3.6), (8.0, -12.0, 14.0, 2.0, 3.0), (-22.0, 12.0, 14.0, 1.2, 3.2), (34.0, 8.0, 14.0, 0.2, 2.8)):
    drum(x, y, z, JR, l, a)

# ------------------------------------------------------------------ the Great Court: altar, basins, exedrae
def xmax(y, room):
    """The furthest east the plan reaches at y, `room` metres inside the base's edge."""
    return math.sqrt(max(0.0, (R_MAX - room) ** 2 - (y + YO) ** 2)) - XO


bm = bmesh.new()
xbox(bm, 55.0, 68.0, -6.5, 6.5, 7.0, 10.0)                           # the great altar's ruined base
xbox(bm, 57.0, 66.0, -4.5, 4.5, 10.0, 12.6)
xbox(bm, 59.0, 64.0, -2.5, 1.0, 12.6, 14.6)
finish('altar', bm, M['wall'], bevel=0.1 * S, smooth_sides=False)
bm = bmesh.new()                                                     # a basin with its carved sides
xbox(bm, 52.0, 70.0, -21.0, -20.0, 7.0, 8.2)
xbox(bm, 52.0, 70.0, -14.0, -13.0, 7.0, 8.2)
xbox(bm, 52.0, 53.0, -20.0, -14.0, 7.0, 8.2)
xbox(bm, 69.0, 70.0, -20.0, -14.0, 7.0, 8.2)
finish('basin', bm, M['limeLight'], bevel=0.08 * S, smooth_sides=False)
pslab('basinFloor', M['basin'], box_pts(53.0, 69.0, -20.0, -14.0), 6.9, 7.3)

NICHES, DARK = [], []


def niche(x, y, z0, w, h, nrm, shape='round'):
    c = P(x, y, z0)
    NICHES.append((c.x, c.y, c.z, w * S, h * S, nrm, shape))


bm = bmesh.new()                       # the south portico's back wall and its exedrae, cut where the plan ends
yb = -34.4
xb = xmax(yb, 3.0)
xbox(bm, 46.0, xb, yb - 0.75, yb + 0.75, 7.0, 16.0)
xe = 48.0
while xe + 1.0 < xb:
    xbox(bm, xe - 0.6, xe + 0.6, yb, yb + 8.0, 7.0, 15.0)
    if xe + 10.0 < xb:
        for dx in (3.0, 6.0, 9.0):
            niche(xe + dx, yb + 0.76, 9.0, 1.6, 3.6, (0, 1))
            niche(xe + dx, yb + 0.76, 13.2, 1.2, 1.8, (0, 1), 'rect')
    for dx in (2.5, 9.5):                                            # pink granite columns in front
        if xe + dx < xmax(yb + 10.5, 4.0) and rng.random() < 0.7:
            col(xe + dx, yb + 10.5, 7.1, 7.6, 0.5, shaft=GRAN)
    xe += 12.0
finish('exedrae', bm, M['wall'], bevel=0.08 * S, smooth_sides=False)

# ------------------------------------------------------------------ the Temple of Bacchus
BXc, BYc = 12.0, -62.0


def B(u, v, z):
    return P(BXc + u, BYc + v, z)


def bx(bm, u0, u1, v0, v1, z0, z1):
    xbox(bm, BXc + u0, BXc + u1, BYc + v0, BYc + v1, z0, z1)


BZ, BH, BR = 5.0, 19.0, 0.95
BU = [-30.0 + 60.0 * k / 14 for k in range(15)]
BV = [-15.0 + 30.0 * k / 7 for k in range(8)]
pslab('bacPodium', M['podium'], [(BXc + u, BYc + v) for u, v in box_pts(-33.0, 33.0, -17.5, 17.5)], 0.0, BZ)
pslab('bacFoot', M['limeShade'], [(BXc + u, BYc + v) for u, v in box_pts(-33.4, 33.4, -17.9, 17.9)], -0.2, 0.7)
pslab('bacMoulding', M['limeShade'], [(BXc + u, BYc + v) for u, v in box_pts(-33.45, 33.45, -17.95, 17.95)], 4.2, 4.9)
FOOT.append((BXc - 34.0, BXc + 47.0, BYc - 18.5, BYc + 18.5))

bm = bmesh.new()
stair(bm, lambda u, v, z: B(u, v, z), 46.0, 33.0, 0.0, BZ, -11.05, 11.05, 18)
finish('bacStair', bm, M['lime'], bevel=0.04 * S, smooth_sides=False)
bm = bmesh.new()
for s in (-1, 1):
    pts = [(33.0, 0.0), (46.6, 0.0), (46.6, 1.1), (33.0, 5.7)]
    add_prism(bm, [bm.verts.new(B(u, s * 11.0, z)) for u, z in pts], [bm.verts.new(B(u, s * 12.7, z)) for u, z in pts])
finish('bacStairCheeks', bm, M['limeShade'], bevel=0.04 * S, smooth_sides=False)

STAND = set()
for k in range(14):
    STAND.add((BU[k], BV[-1]))
for j in range(8):
    STAND.add((BU[0], BV[j]))
for k in range(5):
    STAND.add((BU[k], BV[0]))
for u, v in sorted(STAND):
    col(BXc + u, BYc + v, BZ, BH, BR)
for k in range(5, 15):                                          # the south's and the east's stumps
    if k != 6 and rng.random() < 0.8:
        stump(BXc + BU[k], BYc + BV[0], BZ, 1.4 + rng.random() * 2.5, BR)
stump(BXc + BU[14], BYc + BV[-1], BZ, 3.0, BR)
for j in range(1, 7):
    if rng.random() < 0.7:
        stump(BXc + BU[14], BYc + BV[j], BZ, 1.4 + rng.random() * 1.5, BR)
for v in (-6.0, 6.0):
    stump(BXc + 26.0, BYc + v, BZ, 1.4, BR)

lean_shaft, lean_caps = bmesh.new(), bmesh.new()               # the column leaning on the cella wall
col(BXc + BU[6], BYc + BV[0], BZ, BH, BR, shaft=lean_shaft, caps=lean_caps)
pivot = B(BU[6], BV[0], BZ)
for b_ in (lean_shaft, lean_caps):
    bmesh.ops.rotate(b_, verts=b_.verts, cent=pivot, matrix=Matrix.Rotation(math.radians(-10.5), 3, 'X'))
finish('leaningShaft', lean_shaft, M['lime'], smooth_sides=True)
finish('leaningCapital', lean_caps, M['limeLight'], smooth_sides=False)

ZB = BZ + BH                                                    # the entablature over the standing peristyle
bm = bmesh.new()
bx(bm, -31.9, BU[13] + 1.6, 13.7, 16.3, ZB, ZB + 2.2)
bx(bm, -31.3, -28.7, -13.7, 13.7, ZB, ZB + 2.2)
bx(bm, -31.9, BU[4] + 1.6, -16.3, -13.7, ZB, ZB + 2.2)
finish('bacEntablature', bm, M['lime'], bevel=0.08 * S, smooth_sides=False)
bm = bmesh.new()
bx(bm, -32.5, BU[13] + 1.8, 13.4, 17.0, ZB + 2.2, ZB + 3.4)
bx(bm, -32.5, -28.5, -13.4, 13.4, ZB + 2.2, ZB + 3.4)
bx(bm, -32.5, BU[4] + 1.8, -17.0, -13.4, ZB + 2.2, ZB + 3.4)
finish('bacCornice', bm, M['limeLight'], bevel=0.08 * S, smooth_sides=False)
bm = bmesh.new()                                                # the ceiling between the colonnade and the cella
bx(bm, -28.7, BU[13] + 1.6, 11.0, 13.7, ZB + 1.1, ZB + 1.9)
bx(bm, -28.7, -24.0, -11.0, 11.0, ZB + 1.1, ZB + 1.9)
bx(bm, -28.7, BU[4] + 1.6, -13.7, -11.0, ZB + 1.1, ZB + 1.9)
finish('bacCeiling', bm, M['limeShade'], bevel=0.05 * S, smooth_sides=False)
bm = bmesh.new()                                                # its coffers' ribs on top
u = -28.0
while u < BU[13]:
    bx(bm, u, u + 0.35, 11.2, 13.5, ZB + 1.9, ZB + 2.05)
    if u < BU[4]:
        bx(bm, u, u + 0.35, -13.5, -11.2, ZB + 1.9, ZB + 2.05)
    u += 2.15
finish('bacRibs', bm, M['lime'], smooth_sides=False)

ZC = 27.0                                                       # the cella: walls, doorway, half-columns, niches
bm = bmesh.new()
bx(bm, -24.0, 19.0, 8.8, 11.0, BZ, ZC)
bx(bm, -24.0, 19.0, -11.0, -8.8, BZ, ZC)
bx(bm, -24.0, -21.8, -8.8, 8.8, BZ, ZC)
bx(bm, 16.8, 19.0, -8.8, -3.3, BZ, ZC)
bx(bm, 16.8, 19.0, 3.3, 8.8, BZ, ZC)
bx(bm, 16.8, 19.0, -3.3, 3.3, BZ + 13.6, ZC)
bx(bm, 19.0, 26.0, 8.8, 11.0, BZ, ZB + 1.9)                     # the porch's side walls
bx(bm, 19.0, 26.0, -11.0, -8.8, BZ, ZB + 1.9)
finish('bacCella', bm, M['wall'], bevel=0.06 * S, smooth_sides=False)
bm = bmesh.new()
bx(bm, -24.3, 19.3, 8.5, 11.3, ZC, ZC + 0.7)                    # the walls' top course
bx(bm, -24.3, 19.3, -11.3, -8.5, ZC, ZC + 0.7)
bx(bm, -24.3, -21.5, -8.5, 8.5, ZC, ZC + 0.7)
bx(bm, 16.5, 19.3, -8.5, 8.5, ZC, ZC + 0.7)
bx(bm, 19.0, 19.5, -4.5, -3.3, BZ + 0.6, BZ + 14.4)             # the doorway's carved frame
bx(bm, 19.0, 19.5, 3.3, 4.5, BZ + 0.6, BZ + 14.4)
bx(bm, 19.0, 19.6, -4.5, -1.0, BZ + 13.6, BZ + 14.9)
bx(bm, 19.0, 19.6, 1.0, 4.5, BZ + 13.6, BZ + 14.9)
bx(bm, 19.05, 19.65, -1.0, 1.0, BZ + 12.9, BZ + 14.2)          # the keystone that slipped
bx(bm, 16.8, 19.4, -3.3, 3.3, BZ, BZ + 0.6)                     # the threshold
finish('bacTrim', bm, M['limeLight'], bevel=0.06 * S, smooth_sides=False)
bm = bmesh.new()                                                # the adyton and its stair
bx(bm, -21.8, -13.0, -8.8, 8.8, BZ - 0.1, BZ + 3.6)
stair(bm, lambda u, v, z: B(u, v, z), -9.8, -13.0, BZ - 0.1, BZ + 3.6, -5.0, 5.0, 8)
finish('adyton', bm, M['lime'], bevel=0.05 * S, smooth_sides=False)
inner_shaft, inner_caps = bmesh.new(), bmesh.new()
bm = bmesh.new()
for s in (-1, 1):
    bx(bm, -21.8, 16.8, s * 8.8 - (0.7 if s > 0 else -0.7), s * 8.8, BZ, BZ + 1.2)      # the dado
    bx(bm, -21.8, 16.8, s * 8.8 - (0.9 if s > 0 else -0.9), s * 8.8, ZC - 5.0, ZC - 3.8)  # the inner entablature
    for u in (-17.5, -11.0, -4.5, 2.0, 8.5, 15.0):
        cone(inner_shaft, BXc + u, BYc + s * 8.8, BZ + 1.2, ZC - 6.0, 0.62, 0.55, segs=14)
        cone(inner_caps, BXc + u, BYc + s * 8.8, ZC - 6.0, ZC - 5.0, 0.6, 0.85, segs=14)
    for u in (-14.25, -7.75, -1.25, 5.25, 11.75):
        niche(BXc + u, BYc + s * 8.79, BZ + 2.4, 2.0, 5.2, (0, -s))
        niche(BXc + u, BYc + s * 8.79, BZ + 9.6, 1.8, 4.2, (0, -s), 'rect')
for s in (-1, 1):
    for u in (-14.25, -7.75, -1.25, 5.25, 11.75):                # the upper niches' little pediments
        bx(bm, u - 1.3, u + 1.3, s * 8.8 - (0.45 if s > 0 else -0.45), s * 8.8, BZ + 14.0, BZ + 14.5)
finish('cellaDado', bm, M['limeShade'], smooth_sides=False)
finish('cellaShafts', inner_shaft, M['lime'], smooth_sides=True)
finish('cellaCapitals', inner_caps, M['limeLight'], smooth_sides=False)
for x, y, a, l in ((BXc + 6.0, BYc - 22.0, 0.3, 3.2), (BXc + 13.0, BYc - 23.5, 1.9, 2.8), (BXc - 2.0, BYc - 21.5, 2.6, 3.0), (BXc + 20.0, BYc - 21.0, 0.9, 2.6)):
    drum(x, y, 0.0, BR, l, a)
capital(BXc + 9.0, BYc - 25.0, 0.0, BR, 1.1)
cornice_block(BXc + 28.0, BYc - 24.0, 0.0, 3.6, 0.4)

# ------------------------------------------------------------------ the grounds: gravel, paths, trees, people
pslab('apron', M['gravel'], [(BXc + u, BYc + v) for u, v in box_pts(-39.0, 56.0, -25.0, 24.0)], -0.3, 0.05)
pslab('pathSouth', M['gravel'], [(BXc + 50.0, BYc - 25.0), (BXc + 56.0, BYc - 25.0), (BXc + 50.0, BYc - 60.0), (BXc + 44.0, BYc - 60.0)], -0.3, 0.04)
pslab('pathWest', M['gravel'], [(-60.0, -50.0), (BXc - 39.0, BYc + 8.0), (BXc - 39.0, BYc + 14.0), (-60.0, -44.0)], -0.3, 0.04)

n = 0
for _ in range(500):
    a = rng.random() * 2 * math.pi
    r = R_MAX - 5.0 - rng.random() * 9.0
    x, y = r * math.cos(a) - XO, r * math.sin(a) - YO
    if not free(x, y, 8.0) or (BXc + 40 < x < BXc + 60 and y < BYc - 20) or (x < -30.0 and y > -75.0):
        continue
    if y < -95.0 and -30.0 < x < 60.0:
        continue                                                # nothing tall right in front of Bacchus
    c = P(x, y, 0)
    tree(f'tree{n}', c.x, c.y, h=0.09 + 0.05 * rng.random(), r=0.05 + 0.025 * rng.random(), z=Z0)
    n += 1
    if rng.random() < 0.35:
        cypress(f'cypress{n}', c.x + 0.05, c.y + 0.02, h=0.16, r=0.03, z=Z0)
    if n >= 18:
        break

for k, deg in enumerate((152.0, 163.0, 174.0)):                 # a few trees on the far left, beside the podium
    rr = R_MAX - 6.0
    x, y = rr * math.cos(math.radians(deg)) - XO, rr * math.sin(math.radians(deg)) - YO
    c = P(x, y, 0)
    tree(f'treeW{k}', c.x, c.y, h=0.1, r=0.055, z=Z0)
    if k == 1:
        cypress('cypressW', c.x + 0.06, c.y - 0.05, h=0.16, r=0.03, z=Z0)

for k, (x, y, z, shirt) in enumerate(((JX[2] + 1.0, -16.0, JZ, 'red'), (JX[4] - 1.5, -15.0, JZ, 'blue'), (JX[5] + 2.0, -18.5, JZ, 'white'), (-20.0, 6.0, 14.0, 'yellow'),
                                       (BXc + 40.0, BYc + 3.0, 2.2, 'green'), (BXc + 38.0, BYc - 4.0, 3.0, 'red'), (BXc + 22.0, BYc + 1.0, BZ, 'white'), (BXc - 2.0, BYc + 3.0, BZ, 'blue'),
                                       (BXc + 34.0, BYc - 21.0, 0.0, 'yellow'), (BXc - 36.0, BYc + 6.0, 0.0, 'red'), (60.0, -20.0, 7.1, 'blue'), (56.0, 14.0, 7.1, 'white'))):
    c = P(x, y, 0)
    person(f'p{k}', c.x, c.y, rng.random() * 6, shirt, z=Z0 + z * S, scale=0.4)

finish('shafts', SHAFT, M['lime'], smooth_sides=True)
finish('capitals', CAPS, M['limeLight'], smooth_sides=False)
finish('granite', GRAN, M['granitePink'], smooth_sides=True)
finish('drums', DRUMS, M['limeShade'], smooth_sides=True)
finish('blocks', STONE, M['limeShade'], bevel=0.08 * S, smooth_sides=False)
finish('blockTops', LIGHT, M['lime'], bevel=0.08 * S, smooth_sides=False)
glazed('niches', NICHES, M['limeLight'], glass=M['recess'], depth=0.35 * S)

R = Matrix.Rotation(math.radians(13.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('baalbek')

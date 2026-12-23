# Dholavira in the high-quality look (hq.py, parts.py), laid out in metres: the Harappan city on Khadir
# island in the Rann of Kutch, four and a half thousand years old. At the back, the raised citadel: its
# battered walls of coursed stone in two stages, bastions at the corners, a broken parapet, the North
# Gate cut into its front with a stair climbing between its flanking bastions to the gate chamber and its
# polished pillar bases; on top, the ragged walls of its rooms and a well; the Bailey's lower walled
# platform beside it; fallen stones at their feet. In front, the great reservoir cut into the rock, lined
# with coursed stone in two stages, flights of cut steps down from its corners, a little water in its
# bottom; the lower town's grid of streets and the broken walls of its houses. Dry ground in patches of
# gravel and grass, paths between the digs, scrub clumps, visitors.
# Run: blender -b --factory-startup -P dholavira.py -- dholavira-1024.png 1024 dholavira.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(2600)
PL = Plan(0.0470, origin=(0.0, 0.0))
S = PL.S


def masonry(name, shades, mortar, w, h, joint=0.07, rough=0.9):
    """Coursed stone: courses about h metres high of stones about w metres long, each stone one of `shades`,
    the joints `mortar` (a little darker than the stone) and pressed in, the face weathered in patches."""
    mat = material(name, shades[0], rough)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links

    def op(kind, *ins):
        m = n.new('ShaderNodeMath')
        m.operation = kind
        for i, v in enumerate(ins):
            if isinstance(v, float):
                m.inputs[i].default_value = v
            else:
                l.new(v, m.inputs[i])
        return m.outputs[0]

    coord = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    def voronoi(dims, socket, src, feature='F1'):
        v = n.new('ShaderNodeTexVoronoi')
        v.voronoi_dimensions, v.feature = dims, feature
        v.inputs['Scale'].default_value = 1.0
        l.new(src, v.inputs[socket])
        return v

    def red(v):
        c = n.new('ShaderNodeSeparateColor')
        l.new(v.outputs['Color'], c.inputs['Color'])
        return c.outputs['Red']

    def blend(a, b, f):
        return op('ADD', a, op('MULTIPLY', op('SUBTRACT', b, a), f))

    zh = op('DIVIDE', sep.outputs['Z'], h * S)
    course = op('ADD', zh, op('MULTIPLY', op('SINE', op('MULTIPLY', zh, 2.3)), 0.18))     # courses of uneven heights
    # on the walls (all run along x or y): stones are lengths along x + y, a fresh run in each course
    run = op('ADD', op('DIVIDE', op('ADD', sep.outputs['X'], sep.outputs['Y']), w * S), op('MULTIPLY', op('FLOOR', course), 13.1))
    stones, stone_ends = voronoi('1D', 'W', run), voronoi('1D', 'W', run, 'DISTANCE_TO_EDGE')
    # on the tops: flags
    vec = n.new('ShaderNodeCombineXYZ')
    l.new(op('DIVIDE', sep.outputs['X'], w * S), vec.inputs['X'])
    l.new(op('DIVIDE', sep.outputs['Y'], w * S), vec.inputs['Y'])
    flags, flag_edges = voronoi('2D', 'Vector', vec.outputs['Vector']), voronoi('2D', 'Vector', vec.outputs['Vector'], 'DISTANCE_TO_EDGE')
    up = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], up.inputs['Vector'])
    flat = n.new('ShaderNodeMapRange')               # 0 on a wall, 1 on a top
    flat.inputs['From Min'].default_value, flat.inputs['From Max'].default_value = 0.6, 0.8
    l.new(op('ABSOLUTE', up.outputs['Z']), flat.inputs['Value'])
    flat = flat.outputs['Result']
    shade = n.new('ShaderNodeValToRGB')
    shade.color_ramp.interpolation = 'CONSTANT'
    els = shade.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(shades[0])
    els[1].position, els[1].color = 1.0 / len(shades), lin(shades[1])
    for i, c in enumerate(shades[2:], 2):
        els.new(i / len(shades)).color = lin(c)
    l.new(blend(red(stones), red(flags), flat), shade.inputs['Fac'])
    gap = blend(op('MINIMUM', op('MULTIPLY', stone_ends.outputs['Distance'], w), op('MULTIPLY', op('PINGPONG', course, 0.5), h)),
                op('MULTIPLY', flag_edges.outputs['Distance'], w), flat)
    face = n.new('ShaderNodeMapRange')               # 0 in a joint, 1 on a stone's face
    face.inputs['From Min'].default_value = joint * 0.3
    face.inputs['From Max'].default_value = joint
    l.new(gap, face.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = lin(mortar)
    l.new(shade.outputs['Color'], mix.inputs['B'])
    l.new(face.outputs['Result'], mix.inputs['Factor'])
    grime = n.new('ShaderNodeTexNoise')
    grime.inputs['Scale'].default_value = 1.0 / (4.0 * S)
    grime.inputs['Detail'].default_value = 4.0
    l.new(coord.outputs['Object'], grime.inputs['Vector'])
    dim = n.new('ShaderNodeValToRGB')
    dim.color_ramp.elements[0].position, dim.color_ramp.elements[0].color = 0.35, lin('#d8d2c8')
    dim.color_ramp.elements[1].position, dim.color_ramp.elements[1].color = 0.65, (1, 1, 1, 1)
    l.new(grime.outputs['Fac'], dim.inputs['Fac'])
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    l.new(mix.outputs['Result'], mul.inputs['A'])
    l.new(dim.outputs['Color'], mul.inputs['B'])
    l.new(mul.outputs['Result'], n['Principled BSDF'].inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.8
    bump.inputs['Distance'].default_value = 0.003
    l.new(face.outputs['Result'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def mottled(name, colours, patch, rough=0.95, bump=0.5):
    """Ground in soft patches of several colours, patch metres across."""
    mat = material(name, colours[0], rough, bump=bump, bump_scale=700)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.0 / (patch * S)
    noise.inputs['Detail'].default_value = 6.0
    noise.inputs['Roughness'].default_value = 0.62
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.36, lin(colours[0])
    els[1].position, els[1].color = 0.64, lin(colours[-1])
    for i, c in enumerate(colours[1:-1], 1):
        els.new(0.36 + 0.28 * i / (len(colours) - 1)).color = lin(c)
    l.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['dhGround'] = mottled('dhGround', ['#8a7a5c', '#94866a', '#7f7756', '#9a8b6b', '#857c5a'], 2.5)
M['dhFloor'] = material('dhFloor', '#9b8366', 0.95, vary='#8f785c', vary_scale=40, bump=0.4, bump_scale=300)
M['dhPit'] = material('dhPit', '#7c6c55', 0.95, vary='#6f604b', vary_scale=40, bump=0.4, bump_scale=300)
M['dhPath'] = material('dhPath', '#ad9c7c', 0.95, vary='#a39274', vary_scale=50, bump=0.3, bump_scale=300)
M['dhGravel'] = material('dhGravel', '#a39b87', 0.95, vary='#938a76', vary_scale=90, bump=0.7, bump_scale=900)
M['dhGrass'] = material('dhGrass', '#7f7f4e', 0.95, vary='#8b8a57', vary_scale=60, bump=0.5, bump_scale=500)
M['dhStone'] = masonry('dhStone', ['#c7b28c', '#b49e7b', '#a59686', '#d2c09a', '#ad9576'], '#8f8068', 0.75, 0.38)
M['dhDressed'] = masonry('dhDressed', ['#d0bd97', '#c0aa86', '#ae9f8c', '#dac9a4', '#b9a082'], '#968670', 1.0, 0.5)
M['dhPillar'] = material('dhPillar', '#6f6a60', 0.35, vary='#7b766b', vary_scale=60)
M['dhWater'] = material('dhWater', '#5f8273', 0.06, vary='#6c8f7c', vary_scale=4, coat=0.7)
M['dhBush'] = material('dhBush', '#66703f', 0.9, vary='#737c47', vary_scale=14)
M['dhBushDry'] = material('dhBushDry', '#8a8656', 0.9, vary='#7c7a4e', vary_scale=14)
M['dhShrub'] = material('dhShrub', '#56653a', 0.9, vary='#617043', vary_scale=10)


# ------------------------------------------------------------------ the plan
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


ZG = 1.5                                          # the island's ground, so the reservoir can be cut below it
CX0, CX1, CY0, CY1, ZC = -14.0, 14.0, 2.0, 21.0, 7.5     # the citadel and its top
GW, GD = 3.2, 8.0                                 # the North Gate's half-width and its cut into the citadel
BX0, BX1, BY0, BY1, ZB = -25.0, -14.0, 4.0, 15.0, 4.6    # the Bailey
RX0, RX1, RY0, RY1, ZR = 6.0, 22.0, -20.0, -6.5, -2.1     # the great reservoir and its floor
ZM = ZR + 1.6                                     # the ledge where its lining steps back
TX0, TX1, TY0, TY1 = -31.0, 2.5, -31.0, -7.5      # the lower town
XS, YS = (-21.2, -8.8), (-18.8,)                  # its streets
PATHS = [((-26.0, -4.0), (22.0, -3.2)), ((3.9, -4.0), (4.2, -28.5)), ((4.2, -22.0), (20.0, -23.5)), ((22.0, -3.2), (28.0, 6.0)),
         ((-26.0, -4.0), (-29.0, -1.0))]
PH = [rng.uniform(0.0, 6.28) for _ in range(6)]


def in_res(X, Y, m=0.0):
    """Inside the reservoir, or `m` metres past its edge (where the ground drops, hidden in the lining)."""
    return RX0 - m < X < RX1 + m and RY0 - m < Y < RY1 + m


def in_town(X, Y, m=0.0):
    return TX0 - m < X < TX1 + m and TY0 - m < Y < TY1 + m and PL.r(X, Y) < PL.reach - 1.8 + m


def on_path(X, Y, half=1.1):
    for (ax, ay), (bx, by) in PATHS:
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(X - ax - dx * t, Y - ay - dy * t) < half + 0.25 * math.sin(X * 0.7 + Y * 0.5):
            return True
    return False


def street(X, Y):
    return in_town(X, Y) and (any(abs(Y - y) < 1.8 for y in YS) or any(abs(X - x) < 1.8 for x in XS))


def patchy(X, Y, k):
    """Soft blobs a few metres across: patch k of the open ground where this is over a threshold."""
    return math.sin(X / 3.3 + PH[k]) * math.cos(Y / 2.9 + PH[k + 1]) + 0.55 * math.sin((X - Y) / 2.1 + PH[k + 2])


def H(X, Y):
    if in_res(X, Y, 0.45):
        return ZR
    return ZG + 0.1 * math.sin(X / 6.0) * math.cos(Y / 7.0)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if in_res(X, Y):
        return 2
    if street(X, Y) or on_path(X, Y) or (abs(X) < GW + 1.0 and CY0 - 8.0 < Y < CY0):
        return 3
    if in_town(X, Y):
        return 0
    if PL.r(X, Y) > PL.reach - 1.2:
        return 1
    if patchy(X, Y, 0) > 0.85:
        return 4
    if patchy(X, Y, 3) > 0.7:
        return 5
    return 1


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['dhFloor'], M['dhGround'], M['dhPit'], M['dhPath'], M['dhGravel'], M['dhGrass']], pick,
                   rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def battered(role, outline, z0, z1, inset):
    """A platform whose walls lean in, `inset` metres from foot to top."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z0)) for x, y in outline], [bm.verts.new(PL.p(x, y, z1)) for x, y in offset_outline(outline, -inset)])


def wall(x0, y0, x1, y1, t, h, z, role='stone', seg=1.3):
    """A ruined wall from (x0, y0) to (x1, y1) on ground at z, its top broken: pieces of different
    heights, a few fallen low, odd stones left lying on top."""
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, round(L / seg))
    a = math.atan2(y1 - y0, x1 - x0)
    for j in range(n):
        u = (j + 0.5) / n
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        if PL.r(x, y) > PL.reach - 2.3:
            continue
        top = z + h * (rng.uniform(0.15, 0.35) if rng.random() < 0.1 else rng.uniform(0.5, 1.0))
        K.turned_box(role, x, y, L / n, t, z - 0.4, top, a)
        if rng.random() < 0.45:
            v = rng.uniform(-0.25, 0.25) * L / n
            K.turned_box(role, x + math.cos(a) * v, y + math.sin(a) * v, L / n * rng.uniform(0.35, 0.6), t * 0.8, top, top + rng.uniform(0.2, 0.4),
                         a + rng.uniform(-0.08, 0.08))


def ring_wall(outline, t, h, z):
    """A broken parapet just inside an outline."""
    inner = offset_outline(outline, -t / 2)
    for k in range(len(inner)):
        (x0, y0), (x1, y1) = inner[k], inner[(k + 1) % len(inner)]
        wall(x0, y0, x1, y1, t, h, z)


def fallen(x0, y0, x1, y1, n):
    """Stones fallen from the walls, lying about at their feet."""
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if PL.r(x, y) < PL.reach - 1.5:
            z = H(x, y)
            K.turned_box('stone', x, y, rng.uniform(0.5, 1.1), rng.uniform(0.4, 0.8), z - 0.2, z + rng.uniform(0.25, 0.55), rng.uniform(0.0, math.pi))


# ------------------------------------------------------------------ the citadel, its North Gate, bastions, parapet, rooms and well
CIT = [(CX0, CY0), (-GW, CY0), (-GW, CY0 + GD), (GW, CY0 + GD), (GW, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
battered('dressed', CIT, ZG - 0.5, ZC - 3.2, 0.9)                      # the lower stage
MID = offset_outline(CIT, -1.4)
battered('dressed', MID, ZC - 3.2, ZC, 0.6)                            # the upper, set back
TOP = offset_outline(MID, -0.6)
K.solid('top', offset_outline(TOP, -0.05), ZC - 0.05, ZC + 0.06)
ring_wall(TOP, 0.9, 1.5, ZC)
for x0, y0, x1, y1, h in ((CX0 - 2.5, CY0 - 2.5, CX0 + 3.5, CY0 + 3.5, 1.2), (CX1 - 3.5, CY0 - 2.5, CX1 + 2.5, CY0 + 3.5, 1.2), (CX0 - 2.5, CY1 - 3.5, CX0 + 3.5, CY1 + 2.5, 1.2),
                          (CX1 - 3.5, CY1 - 3.5, CX1 + 2.5, CY1 + 2.5, 1.2), (-GW - 5.0, CY0 - 3.0, -GW, CY0 + 2.0, 1.8), (GW, CY0 - 3.0, GW + 5.0, CY0 + 2.0, 1.8),
                          (CX0 - 2.0, 9.5, CX0 + 2.0, 14.5, 0.8), (CX1 - 2.0, 9.5, CX1 + 2.0, 14.5, 0.8)):     # bastions
    B = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    battered('dressed', B, ZG - 0.5, ZC + h, 1.2)
    BT = offset_outline(B, -1.2)
    K.solid('top', offset_outline(BT, -0.05), ZC + h - 0.05, ZC + h + 0.06)
    ring_wall(BT, 0.8, 1.1, ZC + h)
NS = 22                                           # the stair up through the gate
SY0 = CY0 - 6.0
for j in range(NS):
    y0, y1 = SY0 + (CY0 + GD - SY0) * j / NS, SY0 + (CY0 + GD - SY0) * (j + 1) / NS
    K.box('dressed', -GW + 0.2, y0, GW - 0.2, y1, ZG - 0.5, ZG + (ZC - ZG) * (j + 1) / NS)
for sx in (-1, 1):                                # the stair's side walls
    wall(sx * GW, SY0, sx * GW, CY0, 0.9, 1.3, ZG)
K.box('dressed', -GW - 1.0, CY0 + GD, GW + 1.0, CY0 + GD + 5.0, ZC - 0.6, ZC + 0.12)
for x in (-2.0, 2.0):                             # the polished pillar bases in the gate chamber
    for y in (CY0 + GD + 1.4, CY0 + GD + 3.6):
        lathe(f'dhPillar{x:.0f}{y:.0f}', M['dhPillar'], [(0.0, 0.0), (0.55 * S, 0.0), (0.6 * S, 0.25 * S), (0.42 * S, 0.55 * S), (0.3 * S, 0.62 * S), (0.0, 0.62 * S)],
              PL.p(x, y, ZC + 0.12), segs=24, smooth=True)
for x0, x1 in ((-GW - 1.0, -GW + 0.2), (GW - 0.2, GW + 1.0)):
    wall((x0 + x1) / 2, CY0 + GD, (x0 + x1) / 2, CY0 + GD + 5.0, 1.2, 1.6, ZC)
wall(-11.0, 16.0, 11.0, 16.0, 0.6, 1.4, ZC)       # the rooms on top
for x in (-11.0, -6.0, 6.0, 11.0):
    wall(x, 13.5, x, 18.6, 0.6, 1.2, ZC)
for x0 in (-11.5, 6.5):
    wall(x0, CY0 + 2.6, x0, 13.0, 0.6, 1.3, ZC)
    wall(x0, CY0 + 2.6, x0 + 5.0, CY0 + 2.6, 0.6, 1.1, ZC)
lathe('dhWell', M['dhStone'], [(0.9 * S, 0.0), (1.5 * S, 0.0), (1.5 * S, 0.8 * S), (0.9 * S, 0.8 * S)], PL.p(9.5, 9.0, ZC), segs=24)

# the Bailey, lower, beside the citadel
BAI = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
battered('dressed', BAI, ZG - 0.5, ZB, 1.0)
BAT = offset_outline(BAI, -1.0)
K.solid('top', offset_outline(BAT, -0.05), ZB - 0.05, ZB + 0.06)
ring_wall(BAT, 0.8, 1.1, ZB)
for y in (8.0, 11.5):
    wall(BX0 + 1.8, y, BX1 - 0.5, y, 0.55, 1.1, ZB)
for x in (-21.0, -17.5):
    wall(x, BY0 + 1.8, x, BY1 - 1.8, 0.55, 1.0, ZB)
fallen(CX0 - 3.0, CY0 - 4.5, -GW - 5.5, CY0 - 2.6, 14)    # fallen stones at the walls' feet
fallen(GW + 5.5, CY0 - 4.5, CX1 + 3.0, CY0 - 2.6, 14)
fallen(BX0 - 1.0, BY0 - 3.0, BX1 - 2.5, BY0 - 0.6, 10)
fallen(CX1 + 0.8, CY0 + 4.0, CX1 + 3.5, CY1 - 4.0, 8)

# ------------------------------------------------------------------ the great reservoir: lined in two stages, cut steps down from its corners, water in its bottom
RES = [(RX0, RY0), (RX1, RY0), (RX1, RY1), (RX0, RY1)]
K.band('dressed', RES, ZR - 0.2, ZG + 0.3, 0.9)
K.band('dressed', offset_outline(RES, -1.0), ZR - 0.2, ZM, 1.0)
NR, TR, WR = 12, 0.7, 2.4                         # steps in a flight, their tread and width


def step_top(j):
    return ZR + (ZG + 0.3 - ZR) * (NR - j) / (NR + 1)


for j in range(NR):
    K.box('dressed', RX0 + 1.0 + TR * j, RY1 - WR, RX0 + 1.0 + TR * (j + 1), RY1, ZR - 0.2, step_top(j))      # down the far wall
    K.box('dressed', RX1 - WR, RY1 - 1.0 - TR * (j + 1), RX1, RY1 - 1.0 - TR * j, ZR - 0.2, step_top(j))      # down the east wall
    K.box('dressed', RX1 - 1.0 - TR * (j + 1), RY0, RX1 - 1.0 - TR * j, RY0 + WR, ZR - 0.2, step_top(j))      # down the near wall
K.solid('water', [(RX0 + 1.3, RY0 + WR + 0.3), (RX1 - WR - 0.3, RY0 + WR + 0.3), (RX1 - WR - 0.3, RY1 - WR - 0.3), (RX0 + 1.3, RY1 - WR - 0.3)], ZR - 0.2, ZR + 0.3)

# ------------------------------------------------------------------ the lower town: streets between blocks of houses, their broken walls
for bx0, bx1 in ((TX0, XS[0] - 1.8), (XS[0] + 1.8, XS[1] - 1.8), (XS[1] + 1.8, TX1)):
    for by0, by1 in ((TY0, YS[0] - 1.8), (YS[0] + 1.8, TY1)):
        for x0, y0, x1, y1 in ((bx0, by0, bx1, by0), (bx0, by1, bx1, by1), (bx0, by0, bx0, by1), (bx1, by0, bx1, by1)):
            wall(x0, y0, x1, y1, 0.6, 1.4, ZG)
        nx = max(1, int((bx1 - bx0) / 4.2))
        for k in range(1, nx):
            x = bx0 + (bx1 - bx0) * k / nx
            wall(x, by0, x, by1, 0.45, 1.0, ZG)
        wall(bx0, (by0 + by1) / 2, bx1, (by0 + by1) / 2, 0.45, 0.9, ZG)
        fallen(bx0 + 0.6, by0 + 0.6, bx1 - 0.6, by1 - 0.6, 4)

# ------------------------------------------------------------------ scrub, visitors


def open_ground(x, y, m):
    """Away from the digs, the paths and the rim by about m metres."""
    if PL.r(x, y) > PL.reach - 1.2 - m or on_path(x, y, 1.4 + m) or in_res(x, y, 1.5 + m) or in_town(x, y, 0.8 + m):
        return False
    return not ((CX0 - 3.5 - m < x < CX1 + 3.5 + m and CY0 - 4.5 - m < y < CY1 + 3.5 + m) or (BX0 - 1.5 - m < x < BX1 and BY0 - 1.5 - m < y < BY1 + 1.5 + m) or
                (abs(x) < GW + 1.5 + m and SY0 - 2.0 - m < y < CY0))


for _ in range(170):                              # scrub clumps
    x, y = rng.uniform(-31.0, 31.0), rng.uniform(-31.0, 31.0)
    if not open_ground(x, y, 1.0):
        continue
    role = 'bush' if rng.random() < 0.6 else 'bushDry'
    for _ in range(rng.randint(2, 5)):
        bx, by = x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2)
        r = rng.uniform(0.45, 0.85)
        K.blob(role, bx, by, H(bx, by) + r * 0.45, r, 0.65)
for _ in range(240):                              # grass tufts
    x, y = rng.uniform(-31.0, 31.0), rng.uniform(-31.0, 31.0)
    if open_ground(x, y, 0.0):
        K.blob('bushDry', x, y, H(x, y) + 0.1, rng.uniform(0.3, 0.5), 0.55)
for x, y, r in ((-28.0, 4.0, 1.9), (-22.0, 21.0, 2.1), (19.5, 20.0, 2.0), (27.0, 9.5, 1.8), (-29.0, -6.5, 1.6), (25.5, -2.0, 1.5)):    # the bigger thorn bushes
    if PL.r(x, y) < PL.reach - r - 1.0:
        blob_cloud(f'dhShrub{x:.0f}{y:.0f}', M['dhShrub'], [(PL.p(x + dx, y + dy, H(x, y) + r * 0.6 + dz), rr * S, 0.7)
                                                           for dx, dy, dz, rr in ((0.0, 0.0, 0.2, r), (r * 0.6, 0.3, 0.0, r * 0.7), (-r * 0.5, -0.4, 0.0, r * 0.75))], subdivisions=3)


def stair_z(y):
    return ZG + (ZC - ZG) * (int((y - SY0) / (CY0 + GD - SY0) * NS) + 1) / NS


spots = [(0.8, CY0 - 3.0, stair_z(CY0 - 3.0)), (-0.8, CY0 + 2.5, stair_z(CY0 + 2.5)), (1.5, CY0 + GD + 2.4, ZC + 0.12), (-8.5, 17.4, ZC + 0.06),
         (13.0, RY1 + 1.8, ZG), (17.0, RY1 + 1.5, ZG), (RX1 - 1.2, RY1 - 1.0 - TR * 5.5, step_top(5)), (-8.8, -12.5, ZG), (-15.0, -18.8, ZG),
         (3.9, -24.0, ZG), (9.0, -3.4, ZG), (-18.0, -4.0, ZG)]
K.people(spots, PL.people_scale(1.0), seed=2600)

K.build({'stone': M['dhStone'], 'dressed': M['dhDressed'], 'top': M['dhFloor'], 'water': M['dhWater'], 'bush': M['dhBush'], 'bushDry': M['dhBushDry']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the gate turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('dholavira')

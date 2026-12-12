# The Mosque of Muhammad Ali in the high-quality look (hq.py), laid out in metres (drawn closer
# together, to fit), crowning Cairo's Citadel: the Ottoman-style prayer hall in pale alabaster, its
# great central dome on its drum of windows over the four half-domes, the weight turrets at its
# corners and the small domes at the hall's, the two pencil-thin minarets with their two balconies
# and lead cones; the courtyard's arcades under their rows of little domes, the ablution fountain's
# kiosk under its broad eaves, the clock tower over the west arcade; the Citadel's walls and round
# towers on the limestone scarp, Cairo's flat roofs below, and visitors.
# Run: blender -b --factory-startup -P muhammad-ali-mosque.py -- muhammad-ali-mosque-1024.png 1024 muhammad-ali-mosque.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1848)
S = 0.017                       # scene units per metre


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


M['alabaster'] = ashlar('alabaster', '#ebe3d2', '#cdc3af', '#e2d8c4', 1.2, 0.6)
M['citadel'] = ashlar('citadelStone', '#cfb98f', '#a99670', '#c2ab80', 1.2, 0.6)
M['rock'] = material('mokattamRock', '#c8b089', 0.95, vary='#ad9670', vary_scale=40, bump=1.0, bump_scale=300)
M['flags'] = ashlar('citadelFlags', '#d9ccb0', '#b6a98d', '#cfc2a6', 1.4, 1.4)
M['domeLead'] = material('domeLead', '#8f9a9b', 0.55, vary='#808c8e', vary_scale=30, bump=0.3, bump_scale=500, metallic=0.3)
M['carved'] = material('alabasterCarved', '#e4dccb', 0.7, vary='#d8cfbd', vary_scale=40, bump=0.5, bump_scale=600)
M['dark'] = material('windowDark', '#2c2a28', 0.7)
M['shade'] = material('arcadeShade', '#a69d8c', 0.9)
M['eaves'] = material('fountainEaves', '#5d6f62', 0.7, vary='#536558', vary_scale=40)
for k, (c, v) in enumerate((('#c9b088', '#bba27c'), ('#b39672', '#a68966'), ('#d4c3a3', '#c6b596'), ('#a98a6c', '#9c7e61'))):
    M[f'cairo{k}'] = material(f'cairoHouse{k}', c, 0.9, vary=v, vary_scale=20, bump=0.3, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['flags']           # the town's streets to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 10.0, 16.0               # the plan's middle
RC = (PLINTH_R - 0.006) / S
PZ = 10.0                         # the Citadel's top over the town
U = (math.cos(math.radians(-122.0)), math.sin(math.radians(-122.0)))      # towards the camera
V = (-U[1], U[0])
DEDGE = 42.0                      # the scarp's distance from the middle, towards the camera


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y):
    q = P(x, y, 0.0)
    return (q.x, q.y)


def W(x, y, z, w, h, normal, shape):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def toward(x, y):
    """How far a point of the plan lies from the middle towards the camera."""
    return (x + XO) * U[0] + (y + YO) * U[1]


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def seg(bm, x0, y0, x1, y1, t, z0, z1):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    c = [(x0 - nx * t / 2, y0 - ny * t / 2), (x0 + nx * t / 2, y0 + ny * t / 2), (x1 + nx * t / 2, y1 + ny * t / 2), (x1 - nx * t / 2, y1 - ny * t / 2)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in c], [bm.verts.new(P(x, y, z1)) for x, y in c])


def dome(bm, cx, cy, z, r, rise=1.0, segs=32, rings=10, start=0.0, span=None):
    """A dome; with a span (pi) a half-dome, its open side closed by a flat wall."""
    full = span is None
    angles = [start + (2 * math.pi if full else span) * k / segs for k in range(segs if full else segs + 1)]
    grid = []
    for i in range(rings):
        phi = math.pi / 2 * i / rings
        grid.append([bm.verts.new(P(cx + r * math.cos(phi) * math.cos(a), cy + r * math.cos(phi) * math.sin(a), z + r * rise * math.sin(phi))) for a in angles])
    apex = bm.verts.new(P(cx, cy, z + r * rise))
    m = len(angles)
    for a, b in zip(grid, grid[1:]):
        for k in range(m if full else m - 1):
            j = (k + 1) % m
            bm.faces.new((a[k], a[j], b[j], b[k]))
    last = grid[-1]
    for k in range(m if full else m - 1):
        bm.faces.new((last[k], last[(k + 1) % m], apex))
    bm.faces.new(list(reversed(grid[0])))
    if not full:
        bm.faces.new([row[0] for row in grid] + [apex] + [row[-1] for row in reversed(grid)])


def drum(bm, cx, cy, z0, z1, r, segs=32):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r * S, radius2=r * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(cx, cy, (z0 + z1) / 2)))


def finial(name, cx, cy, z, h):
    lathe(name, M['gold'], [(0.0, 0.0), (0.35 * S, 0.0), (0.12 * S, h * 0.3 * S), (0.45 * S, h * 0.45 * S), (0.1 * S, h * 0.62 * S), (0.05 * S, h * S), (0.0, h * S)], P(cx, cy, z), segs=12)


wall, carv, lead, shade = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WINS, ARCH = [], []

# ------------------------------------------------------------------ the Citadel's scarp and walls, the town below
edge = []
for i in range(-7, 8):
    t = 20.0 * i
    d = DEDGE + rng.uniform(-3.0, 3.0)
    edge.append((U[0] * d + V[0] * t - XO, U[1] * d + V[1] * t - YO))
far = [(-U[0] * 300.0 + V[0] * 300.0 - XO, -U[1] * 300.0 + V[1] * 300.0 - YO), (-U[0] * 300.0 - V[0] * 300.0 - XO, -U[1] * 300.0 - V[1] * 300.0 - YO)]
plateau = list(reversed(edge)) + far[::-1]
slab('scarp', M['rock'], [Q(x, y) for x, y in plateau], Z0, Z0 + PZ * S, margin=0.01)
inset = [(x - U[0] * 1.2, y - U[1] * 1.2) for x, y in reversed(edge)] + far[::-1]
slab('citadelGround', M['flags'], [Q(x, y) for x, y in inset], Z0 + PZ * S, Z0 + (PZ + 0.15) * S, margin=0.01)
cit = bmesh.new()
for (x0, y0), (x1, y1) in zip(edge, edge[1:]):
    if all(math.hypot(x + XO, y + YO) < RC - 4.0 for x, y in ((x0, y0), (x1, y1))):
        a0 = (x0 - U[0] * 2.0, y0 - U[1] * 2.0)
        a1 = (x1 - U[0] * 2.0, y1 - U[1] * 2.0)
        seg(cit, a0[0], a0[1], a1[0], a1[1], 2.4, PZ - 0.5, PZ + 5.0)
        L = math.hypot(a1[0] - a0[0], a1[1] - a0[1])
        for k in range(int(L // 2.4)):
            f = (k + 0.5) / int(L // 2.4)
            x, y = a0[0] + (a1[0] - a0[0]) * f - U[0] * 0.6, a0[1] + (a1[1] - a0[1]) * f - U[1] * 0.6
            seg(cit, x - V[0] * 0.6, y - V[1] * 0.6, x + V[0] * 0.6, y + V[1] * 0.6, 0.9, PZ + 5.0, PZ + 6.4)
for i, (x, y) in enumerate(edge):
    if i % 2 == 1 and math.hypot(x + XO, y + YO) < RC - 8.0:
        drum(cit, x - U[0] * 1.0, y - U[1] * 1.0, 0.0, PZ + 8.0, 5.0)
        drum(cit, x - U[0] * 1.0, y - U[1] * 1.0, PZ + 8.0, PZ + 9.2, 5.6)
        for k in range(12):
            a = 2 * math.pi * k / 12
            cx, cy = x - U[0] * 1.0 + 5.0 * math.cos(a), y - U[1] * 1.0 + 5.0 * math.sin(a)
            mbox(cit, cx - 0.5, cx + 0.5, cy - 0.5, cy + 0.5, PZ + 9.2, PZ + 10.6)
finish('citadelWalls', cit, M['citadel'], smooth_sides=True)
houses = [bmesh.new() for _ in range(4)]
HW, TANKS = [], []
for i in range(-22, 22):
    for j in range(-22, 22):
        x0, y0 = i * 7.0, j * 7.0
        x1, y1 = x0 + 7.0 - rng.uniform(0.8, 1.8), y0 + 7.0 - rng.uniform(0.8, 1.8)
        if min(toward(x, y) for x in (x0, x1) for y in (y0, y1)) < DEDGE + 6.0:
            continue
        if max(math.hypot(x + XO, y + YO) for x in (x0, x1) for y in (y0, y1)) > RC - 2.5 or rng.random() < 0.12:
            continue
        h = rng.uniform(6.0, 15.0)
        k = rng.randrange(4)
        mbox(houses[k], x0, x1, y0, y1, 0.0, h)
        mbox(houses[k], x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, h, h + 0.7)
        if rng.random() < 0.35:
            mbox(houses[(k + 1) % 4], x0 + 1.0, x0 + 3.0, y0 + 1.0, y0 + 3.2, h + 0.7, h + 3.0)
        if rng.random() < 0.4:
            TANKS.append(P(x1 - 1.6, y1 - 1.6, h + 0.7))
        if rng.random() < 0.3:
            mbox(houses[k], x0 + 0.6, x1 - 0.6, y0 - 1.0, y0, 3.6 + 3.6 * rng.randrange(2), 3.9 + 3.6 * rng.randrange(2))
        for z in [3.0 + 3.6 * n for n in range(int((h - 2.0) // 3.6))]:
            HW.append(W((x0 + x1) / 2, y0, z, 1.0, 1.5, (0, -1), 'rect'))
            HW.append(W(x0, (y0 + y1) / 2, z, 1.0, 1.5, (-1, 0), 'rect'))
for k in range(4):
    finish(f'cairo{k}', houses[k], M[f'cairo{k}'], smooth_sides=False)
windows('cairoWindows', M['dark'], HW, depth=0.004)
tk = bmesh.new()
for q in TANKS:
    bmesh.ops.create_cone(tk, cap_ends=True, segments=10, radius1=0.7 * S, radius2=0.7 * S, depth=1.4 * S, matrix=Matrix.Translation(q + Vector((0, 0, 0.7 * S))))
finish('waterTanks', tk, M['iron'], smooth_sides=True)

# ------------------------------------------------------------------ the prayer hall
HX0, HX1, HW2, HH = 0.0, 41.0, 20.5, 22.0
CX, CY = (HX0 + HX1) / 2, 0.0
mbox(wall, HX0, HX1, -HW2, HW2, PZ, PZ + HH)
mbox(carv, HX0 - 0.4, HX1 + 0.4, -HW2 - 0.4, HW2 + 0.4, PZ + HH - 0.9, PZ + HH + 0.12)
mbox(carv, HX0 - 0.3, HX1 + 0.3, -HW2 - 0.3, HW2 + 0.3, PZ + 10.6, PZ + 11.2)
for k in range(5):
    for z, h in ((PZ + 3.0, 5.0), (PZ + 13.0, 5.0)):
        WINS.append(W(HX0 + 4.5 + (HX1 - HX0 - 9.0) * k / 4, -HW2, z, 2.0, h, (0, -1), 'round'))
for k in range(5):
    t = -HW2 + 4.5 + (2 * HW2 - 9.0) * k / 4
    if abs(t) > 4.0:
        WINS.append(W(HX0, t, PZ + 13.0, 2.0, 5.0, (-1, 0), 'round'))
# the central square, its weight turrets, the drum and the great dome
Rc = 10.5
mbox(wall, CX - Rc, CX + Rc, CY - Rc, CY + Rc, PZ + HH, PZ + 31.0)
mbox(carv, CX - Rc - 0.4, CX + Rc + 0.4, CY - Rc - 0.4, CY + Rc + 0.4, PZ + 30.4, PZ + 31.12)
drum(wall, CX, CY, PZ + 31.0, PZ + 37.0, Rc + 0.6)
drum(carv, CX, CY, PZ + 36.8, PZ + 37.6, Rc + 1.0)
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    if math.cos(a) * U[0] + math.sin(a) * U[1] > -0.2:
        WINS.append(W(CX + (Rc + 0.6) * math.cos(a), CY + (Rc + 0.6) * math.sin(a), PZ + 32.0, 1.4, 3.6, (math.cos(a), math.sin(a)), 'round'))
dome(lead, CX, CY, PZ + 37.6, Rc + 0.6, rise=1.05, segs=48, rings=14)
finial('mainFinial', CX, CY, PZ + 37.6 + (Rc + 0.6) * 1.05 - 0.3, 5.5)
for s, (dx, dy) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):           # the four half-domes
    hx, hy = CX + dx * Rc, CY + dy * Rc
    a0 = math.atan2(dy, dx) - math.pi / 2
    if dx:
        bx0, bx1 = sorted((hx, hx + dx * (Rc - 0.5)))
        mbox(wall, bx0, bx1, hy - Rc + 0.5, hy + Rc - 0.5, PZ + HH, PZ + 24.0)
    else:
        by0, by1 = sorted((hy, hy + dy * (Rc - 0.5)))
        mbox(wall, hx - Rc + 0.5, hx + Rc - 0.5, by0, by1, PZ + HH, PZ + 24.0)
    dome(lead, hx, hy, PZ + 24.0, Rc - 0.5, rise=1.0, segs=24, rings=10, start=a0, span=math.pi)
    finial(f'halfFinial{s}', hx + dx * 2.0, hy + dy * 2.0, PZ + 24.0 + (Rc - 0.5) * 0.92, 2.6)
for dx in (-1, 1):                                                          # the weight turrets
    for dy in (-1, 1):
        tx, ty = CX + dx * Rc, CY + dy * Rc
        drum(wall, tx, ty, PZ + HH, PZ + 34.0, 1.6, segs=8)
        dome(lead, tx, ty, PZ + 34.0, 1.8, rise=1.3, segs=12, rings=6)
        finial(f'turretFinial{dx}{dy}', tx, ty, PZ + 34.0 + 2.2, 1.6)
for dx, dy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):                          # the hall's corner domes
    tx, ty = CX + dx * (HX1 - HX0) * 0.36, CY + dy * HW2 * 0.72
    drum(wall, tx, ty, PZ + HH, PZ + HH + 2.4, 4.6, segs=24)
    dome(lead, tx, ty, PZ + HH + 2.4, 4.6, rise=0.95, segs=24, rings=8)
    finial(f'cornerFinial{dx}{dy}', tx, ty, PZ + HH + 2.4 + 4.2, 1.8)

# ------------------------------------------------------------------ the minarets
for s in (-1, 1):
    mx, my = HX0 - 2.2, s * (HW2 + 2.4)
    mbox(wall, mx - 2.4, mx + 2.4, my - 2.4, my + 2.4, PZ, PZ + HH + 2.0)
    prof = [(2.0, 0.0), (1.9, 26.0), (2.6, 26.5), (2.6, 27.4), (1.75, 27.9), (1.65, 44.0), (2.35, 44.5), (2.35, 45.3), (1.5, 45.8), (1.45, 54.0), (1.75, 54.4), (1.75, 55.0), (0.0, 55.0)]
    lathe(f'minaret{s}', M['alabaster'], [(r * S, z * S) for r, z in prof], P(mx, my, PZ + HH + 2.0), segs=16)
    for zb in (26.5, 44.5):
        for k in range(16):
            a = 2 * math.pi * k / 16
            bx, by = mx + 2.5 * math.cos(a), my + 2.5 * math.sin(a)
            mbox(carv, bx - 0.12, bx + 0.12, by - 0.12, by + 0.12, PZ + HH + 2.0 + zb + 0.9, PZ + HH + 2.0 + zb + 1.9)
        drum(carv, mx, my, PZ + HH + 2.0 + zb + 1.9, PZ + HH + 2.0 + zb + 2.1, 2.62, segs=16)
    lathe(f'minaretCone{s}', M['domeLead'], [(0.0, 0.0), (1.8 * S, 0.0), (1.8 * S, 0.3 * S), (0.0, 11.0 * S)], P(mx, my, PZ + HH + 2.0 + 55.0), segs=16)
    finial(f'minaretFinial{s}', mx, my, PZ + HH + 2.0 + 66.0, 2.4)

# ------------------------------------------------------------------ the courtyard: its arcades and little domes, the fountain, the clock tower
KX0, KX1, KW, KD, KH = -54.0, HX0, 26.5, 6.0, 9.0
for x0, x1, y0, y1 in ((KX0, KX1, -KW, -KW + KD), (KX0, KX1, KW - KD, KW), (KX0, KX0 + KD, -KW + KD, KW - KD)):
    mbox(wall, x0, x1, y0, y1, PZ, PZ + KH)
    mbox(carv, x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, PZ + KH - 0.6, PZ + KH + 0.12)
mbox(wall, KX1 - KD, KX1, -KW + KD, KW - KD, PZ, PZ + 6.0)
for i in range(9):                                                          # the bays' little domes
    x = KX0 + KD / 2 + (KX1 - KX0 - KD) * i / 8
    for y in (-KW + KD / 2, KW - KD / 2):
        dome(lead, x, y, PZ + KH + 0.12, 2.5, rise=0.95, segs=16, rings=5)
for i in range(1, 8):
    y = -KW + KD / 2 + (2 * KW - KD) * i / 8
    if abs(y) > 2.5:
        dome(lead, KX0 + KD / 2, y, PZ + KH + 0.12, 2.5, rise=0.95, segs=16, rings=5)
for i in range(6):                                                          # the east arcade, before the hall
    y = -KW + KD + 2.6 + (2 * KW - 2 * KD - 5.2) * i / 5
    ARCH.append(W(KX1 - KD, y, PZ + 0.2, 2.8, 4.6, (-1, 0), 'round'))
for i in range(8):                                                          # the arcades' arches, on the court
    x = KX0 + KD + 1.8 + (KX1 - KX0 - 2 * KD - 3.6) * i / 7
    ARCH.append(W(x, -KW + KD, PZ + 0.2, 3.0, 5.6, (0, 1), 'round'))
for i in range(8):
    x = KX0 + 3.0 + (KX1 - KX0 - 6.0) * i / 7
    WINS.append(W(x, -KW, PZ + 2.4, 1.4, 3.0, (0, -1), 'round'))
for i in range(8):
    y = -KW + 3.5 + (2 * KW - 7.0) * i / 7
    if abs(y) > 3.0:
        WINS.append(W(KX0, y, PZ + 2.4, 1.4, 3.0, (-1, 0), 'round'))
WINS.append(W(KX0, 0.0, PZ, 3.2, 6.0, (-1, 0), 'round'))
slab('courtyard', M['carved'], [Q(KX0 + KD, -KW + KD), Q(KX1 - KD, -KW + KD), Q(KX1 - KD, KW - KD), Q(KX0 + KD, KW - KD)], Z0 + PZ * S, Z0 + (PZ + 0.35) * S, margin=0.01)
FX, FY = (KX0 + KX1) / 2, 0.0
drum(carv, FX, FY, PZ, PZ + 1.2, 6.2, segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    cylinder(f'fountainColumn{k}', M['carved'], 0.35 * S, 5.0 * S, P(FX + 5.2 * math.cos(a), FY + 5.2 * math.sin(a), PZ + 1.2), segs=10)
drum(carv, FX, FY, PZ + 1.2, PZ + 4.6, 2.6, segs=8)
lathe('fountainEaves', M['eaves'], [(0.0, 7.2 * S), (7.6 * S, 5.9 * S), (7.6 * S, 5.6 * S), (5.2 * S, 6.0 * S), (0.0, 6.3 * S)], P(FX, FY, PZ), segs=8)
drum(wall, FX, FY, PZ + 6.8, PZ + 8.4, 3.2, segs=16)
dome(lead, FX, FY, PZ + 8.4, 3.4, rise=1.1, segs=24, rings=8)
finial('fountainFinial', FX, FY, PZ + 8.4 + 3.6, 1.6)
TX = KX0 + KD / 2                                                          # the clock tower
mbox(wall, TX - 2.0, TX + 2.0, -2.0, 2.0, PZ + KH, PZ + KH + 8.0)
mbox(carv, TX - 2.3, TX + 2.3, -2.3, 2.3, PZ + KH + 7.9, PZ + KH + 8.5)
for dx in (-1.6, 1.6):
    for dy in (-1.6, 1.6):
        mbox(carv, TX + dx - 0.2, TX + dx + 0.2, dy - 0.2, dy + 0.2, PZ + KH + 8.5, PZ + KH + 11.0)
lathe('clockCap', M['domeLead'], [(0.0, 0.0), (2.5 * S, 0.0), (2.5 * S, 0.3 * S), (1.2 * S, 1.6 * S), (0.0, 3.4 * S)], P(TX, 0.0, PZ + KH + 11.0), segs=8)
cylinder('clockRim', M['iron'], 1.35 * S, 0.25 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(P(TX - 2.05, 0.0, PZ + KH + 5.0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
cylinder('clockFace', M['white'], 1.1 * S, 0.3 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(P(TX - 2.12, 0.0, PZ + KH + 5.0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))

finish('mosqueWalls', wall, M['alabaster'], smooth_sides=True)
finish('mosqueCarving', carv, M['carved'], smooth_sides=True)
finish('domes', lead, M['domeLead'], smooth_all=True)
windows('mosqueWindows', M['dark'], WINS, depth=0.005)
windows('arcades', M['shade'], ARCH, depth=0.005)

# ------------------------------------------------------------------ trees, visitors
for k, (x, y) in enumerate(((-66.0, -20.0), (-68.0, 14.0), (50.0, -30.0), (54.0, 28.0), (20.0, -36.0))):
    q = P(x, y, PZ)
    if toward(x, y) < DEDGE - 6.0 and math.hypot(x + XO, y + YO) < RC - 6.0:
        tree(f'tree{k}', q.x, q.y, 9.0 * S, 3.8 * S, 'leaf' if k % 2 else 'leafDark', z=q.z)
for k, (x, y, rot, shirt) in enumerate(((-30.0, -10.0, 0.4, 'red'), (-24.0, 8.0, 2.6, 'white'), (-36.0, 4.0, 1.4, 'blue'), (-18.0, -14.0, 4.0, 'yellow'),
                                        (-62.0, -8.0, 1.0, 'green'), (-60.0, 6.0, 3.6, 'white'), (10.0, -28.0, 0.2, 'denim'), (30.0, -26.0, 2.8, 'red'))):
    zz = PZ + 0.35 if KX0 + KD < x < KX1 - KD and abs(y) < KW - KD else PZ + 0.15
    q = P(x, y, zz)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('muhammad-ali-mosque')

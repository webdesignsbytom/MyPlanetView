# Santiniketan in the high-quality look (hq.py, parts.py), laid out in metres: Tagore's university town,
# Visva-Bharati, in West Bengal. In front, the Upasana Griha of 1891, the prayer hall of multicoloured
# Belgian glass in its white cast-iron frame, doors on all four sides, under a tiled roof with its raised
# lantern, on a sandstone terrace with marble steps all round. Behind, the houses of Uttarayan: Udayan,
# cream with its verandah of columns and roof terraces; Shyamali, the house of mud with its roof of buried
# clay pots and panels pressed into its walls; Udichi raised on its pillars. Old mango and chatim trees
# with platforms round their trunks where the open-air classes sit in rings; paths of laterite gravel.
# Run: blender -b --factory-startup -P santiniketan.py -- santiniketan-1024.png 1024 santiniketan.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1901)
PL = Plan(0.0450, origin=(0.0, 0.0))
S = PL.S


def stained(name, pane, colours):
    """Coloured glass in small panes: each pane takes one of the colours, as the Belgian glass does."""
    mat = material(name, colours[0], 0.08, coat=0.7)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    coord = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs[0])
    comb = n.new('ShaderNodeCombineXYZ')
    for i, axis in enumerate('XYZ'):
        mul = n.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY'
        mul.inputs[1].default_value = 1.0 / (pane * S)
        l.new(sep.outputs[axis], mul.inputs[0])
        fl = n.new('ShaderNodeMath')
        fl.operation = 'FLOOR'
        l.new(mul.outputs[0], fl.inputs[0])
        l.new(fl.outputs[0], comb.inputs[i])
    noise = n.new('ShaderNodeTexWhiteNoise')
    noise.noise_dimensions = '3D'
    l.new(comb.outputs[0], noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(colours[0])
    els[1].position, els[1].color = 1.0 - 1.0 / len(colours), lin(colours[-1])
    for i, c in enumerate(colours[1:-1], 1):
        e = els.new(i / len(colours))
        e.color = lin(c)
    l.new(noise.outputs['Value'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['snGrass'] = material('snGrass', '#7e9a4c', 0.95, vary='#8ea657', vary_scale=14, bump=0.4, bump_scale=260)
M['snLaterite'] = material('snLaterite', '#b5865f', 0.95, vary='#a87a55', vary_scale=40, bump=0.4, bump_scale=300)
M['snEarth'] = material('snEarth', '#a88a68', 0.95, vary='#9c8060', vary_scale=30, bump=0.3, bump_scale=260)
M['snSand'] = ashlar('snSand', '#cdb48a', '#b99f76', '#d3bb92', 1.4, 0.7, S)
M['snMarble'] = material('snMarble', '#eeebe4', 0.35, vary='#e4e0d8', vary_scale=30)
M['snIron'] = material('snIron', '#f2f1ec', 0.45, metallic=0.3)
M['snGlass'] = stained('snGlass', 0.55, ['#2d5d93', '#3f8a5b', '#d39a35', '#a9c6c9', '#5b5592', '#e0c25a', '#3a7c96'])
M['snTiles'] = banded(material('snTiles', '#a5674a', 0.6, vary='#99603f', vary_scale=14), 'Z', 2 * math.pi / (20.0 * 0.28 * S), strength=0.5)
M['snCream'] = material('snCream', '#eadfc4', 0.85, vary='#e2d6b9', vary_scale=8, bump=0.08, bump_scale=160)
M['snWhite'] = material('snWhite', '#f4f2ec', 0.7)
M['snShutter'] = material('snShutter', '#4f6b4a', 0.6)
M['snWin'] = material('snWin', '#2e3438', 0.15, coat=0.5)
M['snMud'] = material('snMud', '#8f6e4f', 0.95, vary='#836345', vary_scale=12, bump=0.4, bump_scale=200)
M['snMudDark'] = material('snMudDark', '#6f533b', 0.95, vary='#674c35', vary_scale=12, bump=0.4, bump_scale=200)
M['snPot'] = material('snPot', '#a9744f', 0.8)
M['snPlatform'] = material('snPlatform', '#cbbfab', 0.85, vary='#c0b39d', vary_scale=40, bump=0.2, bump_scale=200)
M['snBark'] = material('snBark', '#5c4b3c', 0.9)
M['snMango'] = material('snMango', '#3d6230', 0.85, vary='#47703a', vary_scale=14)
M['snChatim'] = material('snChatim', '#5b8139', 0.85, vary='#678c42', vary_scale=14)
M['snShrub'] = material('snShrub', '#5c7a3a', 0.9, vary='#68863f', vary_scale=14)


# ------------------------------------------------------------------ the ground: grass, laterite paths, bare earth under the trees
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def seg_dist(X, Y, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(X - ax - t * dx, Y - ay - t * dy)


GX, GY = -3.0, -9.0                               # the Upasana Griha's middle
TW, TD, TZ = 13.0, 9.0, 1.2                       # its terrace's half-width, half-depth and height
PATHS = [((GX, -45.0), (GX, GY - TD - 2.5)), ((GX + TW + 2.0, GY), (12.0, 2.0)), ((GX - TW - 2.0, GY), (-21.0, 2.0)), ((GX, GY + TD + 2.0), (-5.5, 18.5)),
         ((12.0, 2.0), (-21.0, 2.0))]
TREES = [(-21.0, -15.0, 'mango', True), (17.0, -18.0, 'chatim', True), (-14.0, 20.0, 'mango', True), (10.0, 23.0, 'chatim', False)]


def on_path(X, Y):
    if abs(X - GX) < TW + 2.6 and abs(Y - GY) < TD + 2.6 and not (abs(X - GX) < TW + 0.4 and abs(Y - GY) < TD + 0.4):
        return True
    return any(seg_dist(X, Y, a, b) < 1.3 for a, b in PATHS)


def H(X, Y):
    return 0.15 * math.sin(X / 13.0 + 0.4) * math.cos(Y / 11.0 - 0.2)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if on_path(X, Y):
        return 1
    if any(math.hypot(X - t[0], Y - t[1]) < (6.0 if t[3] else 3.2) for t in TREES):
        return 2
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['snGrass'], M['snLaterite'], M['snEarth']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the Upasana Griha: its terrace, marble steps, glass walls in their iron frame, tiled roof and lantern
K.box('sand', GX - TW, GY - TD, GX + TW, GY + TD, -0.4, TZ)
K.band('marble', [(GX - TW, GY - TD), (GX + TW, GY - TD), (GX + TW, GY + TD), (GX - TW, GY + TD)], TZ - 0.15, TZ + 0.05, 0.12)
for j in range(3):                                # marble steps on all four sides
    o = 0.45 * (3 - j)
    z = TZ * j / 3
    K.box('marble', GX - 3.5, GY - TD - o, GX + 3.5, GY - TD, z - 0.4, z + TZ / 3)
    K.box('marble', GX - 3.5, GY + TD, GX + 3.5, GY + TD + o, z - 0.4, z + TZ / 3)
    K.box('marble', GX - TW - o, GY - 2.5, GX - TW, GY + 2.5, z - 0.4, z + TZ / 3)
    K.box('marble', GX + TW, GY - 2.5, GX + TW + o, GY + 2.5, z - 0.4, z + TZ / 3)
HX, HY, WH = 9.0, 5.0, 5.4                        # the hall's half-width, half-depth, the walls' height
Z0 = TZ + 0.05
K.box('marble', GX - HX - 0.3, GY - HY - 0.3, GX + HX + 0.3, GY + HY + 0.3, TZ, Z0 + 0.45)
K.box('glass', GX - HX, GY - HY, GX + HX, GY + HY, Z0 + 0.45, Z0 + WH)
HALL = [(GX - HX, GY - HY), (GX + HX, GY - HY), (GX + HX, GY + HY), (GX - HX, GY + HY)]
K.band('iron', HALL, Z0 + 0.45, Z0 + 0.65, 0.1)
K.band('iron', HALL, Z0 + WH - 0.75, Z0 + WH, 0.14)
for z in (Z0 + 2.0, Z0 + 3.5):
    K.band('iron', HALL, z - 0.05, z + 0.05, 0.08)
for (ax, ay), (bx, by) in zip(HALL, HALL[1:] + HALL[:1]):
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    n = int(round(L / 1.5))
    for j in range(n + 1):                        # the cast-iron mullions, thicker at the bays
        t = j / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        w = 0.24 if j % 2 == 0 else 0.1
        K.opening('iron', x, y, Z0 + 0.45, w, WH - 0.9, nx, ny, 'rect', 0.3 if j % 2 == 0 else 0.2)
    mx, my = (ax + bx) / 2, (ay + by) / 2          # the doors, arched, in each side
    K.opening('iron', mx, my, Z0 + 0.45, 2.7, 3.7, nx, ny, 'round', 0.36)
    K.opening('glass', mx, my, Z0 + 0.45, 2.2, 3.4, nx, ny, 'round', 0.42)
    K.opening('iron', mx, my, Z0 + 0.45, 0.1, 3.4, nx, ny, 'rect', 0.48)
    for k in range(int(L / 0.9)):                 # the frieze of little arches under the eaves
        t = (k + 0.5) / int(L / 0.9)
        K.opening('glass', ax + (bx - ax) * t, ay + (by - ay) * t, Z0 + WH - 0.62, 0.5, 0.42, nx, ny, 'round', 0.32)
ZR = Z0 + WH
K.hip('tiles', GX - HX, GY - HY, GX + HX, GY + HY, ZR - 0.05, 2.5, over=0.8)
LX, LY = 5.0, 1.3                                 # the raised lantern along the ridge
K.box('iron', GX - LX, GY - LY, GX + LX, GY + LY, ZR + 1.6, ZR + 2.0)
K.box('glass', GX - LX + 0.1, GY - LY + 0.1, GX + LX - 0.1, GY + LY - 0.1, ZR + 2.0, ZR + 3.0)
for j in range(11):
    x = GX - LX + 0.1 + (2 * LX - 0.2) * j / 10
    for yy in (GY - LY + 0.1, GY + LY - 0.1):
        K.box('iron', x - 0.06, yy - 0.06, x + 0.06, yy + 0.06, ZR + 2.0, ZR + 3.0)
K.hip('tiles', GX - LX, GY - LY, GX + LX, GY + LY, ZR + 3.0, 1.1, over=0.4)
for x in (GX - LX + 0.9, GX + LX - 0.9):           # finials on the lantern's ridge
    lathe(f'snFinial{x:.0f}', M['snIron'], [(0.12 * S, 0.0), (0.18 * S, 0.25 * S), (0.06 * S, 0.5 * S), (0.1 * S, 0.7 * S), (0.0, 1.1 * S)], PL.p(x, GY, ZR + 4.0), segs=10)
for sx in (-1, 1):                                # lamp posts at the steps
    x = GX + sx * 5.0
    K.box('iron', x - 0.08, GY - TD - 2.0, x + 0.08, GY - TD - 1.84, -0.2, 3.2)
    K.blob('white', x, GY - TD - 1.92, 3.4, 0.28, 1.2)

# ------------------------------------------------------------------ Uttarayan: Udayan, Shyamali, Udichi
def windows_row(x0, x1, y, z, n, h=1.6, ny=-1.0):
    for j in range(n):
        x = x0 + (x1 - x0) * (j + 0.5) / n
        K.window(x, y, z, 1.1, h, 0.0, ny, 'rect', frame='white', glass='win', sill=True, bars=False, depth=0.24)
        for s in (-1, 1):
            K.opening('shutter', x + s * 0.85, y, z - 0.05, 0.55, h + 0.1, 0.0, ny, 'rect', 0.26)


UA = [(6.0, 6.0), (18.0, 6.0), (18.0, 16.0), (6.0, 16.0)]
K.box('cream', 6.0, 6.0, 18.0, 16.0, -0.4, 8.0)
UB = [(18.0, 4.0), (25.0, 4.0), (25.0, 17.0), (18.0, 17.0)]
K.box('cream', 18.0, 4.0, 25.0, 17.0, -0.4, 11.4)
for out, top in ((UA, 8.0), (UB, 11.4)):
    K.band('white', out, -0.4, 0.5, 0.12)
    K.band('white', out, top - 0.5, top, 0.25)
    K.band('cream', out, top, top + 0.9, 0.08)
    K.band('white', out, top + 0.85, top + 1.0, 0.14)
K.string_course('white', UA, 4.0, 0.2, 0.3)
K.string_course('white', UB, 4.0, 0.2, 0.3)
K.string_course('white', UB, 7.7, 0.2, 0.3)
windows_row(6.0, 18.0, 6.0, 4.8, 4)
windows_row(18.0, 25.0, 4.0, 1.0, 2)
windows_row(18.0, 25.0, 4.0, 4.8, 2)
windows_row(18.0, 25.0, 4.0, 8.4, 2, 1.5)
K.box('white', 6.0, 3.0, 18.0, 6.0, 3.7, 4.0)    # the verandah on its columns, a terrace above
K.band('white', [(6.0, 3.0), (18.0, 3.0), (18.0, 6.0), (6.0, 6.0)], 4.0, 4.9, 0.05)
for j in range(6):
    x = 6.4 + 11.2 * j / 5
    column(f'snCol{j}', M['snWhite'], *PL.xy(x, 3.4), PL.p(0, 0, 0.0).z, 3.7 * S, 0.22 * S, segs=12)
for j in range(4):
    x = 6.0 + 12.0 * (j + 0.5) / 4
    K.opening('win', x, 6.0, 0.0, 1.4, 2.6, 0.0, -1.0, 'round', 0.24)
K.box('cream', 9.0, 9.0, 15.0, 14.0, 8.0, 10.8)   # the little room on Udayan's roof
K.hip('tiles', 9.0, 9.0, 15.0, 14.0, 10.75, 1.4, over=0.5)
K.window(12.0, 9.0, 8.7, 1.2, 1.4, 0.0, -1.0, 'rect', frame='white', glass='win', sill=True, bars=False, depth=0.22)

SX0, SX1, SY0, SY1, SH = -26.0, -16.0, 5.0, 13.0, 3.6     # Shyamali, of mud
SO = [(SX0, SY0), (SX1, SY0), (SX1, SY1), (SX0, SY1)]
K.box('mud', SX0, SY0, SX1, SY1, -0.4, SH)
K.band('muddark', SO, -0.4, 0.45, 0.2)
K.band('mud', SO, SH - 0.1, SH + 0.7, 0.35)
for j in range(5):                                # panels pressed into the front, a door and windows between
    x = SX0 + (SX1 - SX0) * (j + 0.5) / 5
    if j == 2:
        K.opening('muddark', x, SY0, 0.0, 1.3, 2.4, 0.0, -1.0, 'round', 0.3)
    elif j % 2 == 0:
        K.opening('muddark', x, SY0, 0.8, 1.3, 2.0, 0.0, -1.0, 'rect', 0.22)
        K.relief('mud', x, SY0, 0.0, -1.0, 0.0, 0.16, [(-0.4, 1.2), (0.4, 1.2), (0.0, 2.4)])
    else:
        K.window(x, SY0, 1.0, 1.0, 1.4, 0.0, -1.0, 'rect', frame='muddark', glass='win', sill=False, bars=False, depth=0.3)
for j in range(9):
    for k in range(5):
        x = SX0 + 0.9 + (SX1 - SX0 - 1.8) * j / 8
        y = SY0 + 0.9 + (SY1 - SY0 - 1.8) * k / 4
        K.blob('pot', x, y, SH + 0.05, 0.42, 0.55)
for x in (SX0 + 0.6, SX1 - 0.6):                  # its verandah on wooden posts
    K.box('muddark', x - 0.15, SY0 - 2.4, x + 0.15, SY0 - 2.1, -0.2, 2.6)
K.box('muddark', SX0 + 0.3, SY0 - 2.6, SX1 - 0.3, SY0, 2.6, 2.85)

UX0, UX1, UY0, UY1 = -9.0, -2.0, 20.0, 26.0       # Udichi, raised on its pillars
for x in (UX0 + 0.3, (UX0 + UX1) / 2, UX1 - 0.3):
    for y in (UY0 + 0.3, UY1 - 0.3):
        K.box('cream', x - 0.3, y - 0.3, x + 0.3, y + 0.3, -0.3, 3.6)
K.box('cream', UX0, UY0, UX1, UY1, 3.6, 7.6)
UO = [(UX0, UY0), (UX1, UY0), (UX1, UY1), (UX0, UY1)]
K.band('white', UO, 3.5, 3.9, 0.15)
K.band('white', UO, 7.3, 7.7, 0.25)
windows_row(UX0, UX1, UY0, 4.6, 2, 1.8)
K.box('cream', UX0 + 1.5, UY0 + 1.5, UX1 - 1.5, UY1 - 1.0, 7.6, 10.2)
K.hip('tiles', UX0 + 1.5, UY0 + 1.5, UX1 - 1.5, UY1 - 1.0, 10.15, 1.2, over=0.5)
K.window((UX0 + UX1) / 2, UY0 + 1.5, 8.2, 1.0, 1.3, 0.0, -1.0, 'rect', frame='white', glass='win', sill=True, bars=False, depth=0.22)


# ------------------------------------------------------------------ the old trees, their platforms, the open-air classes
CROWNS = {'mango': [], 'chatim': []}


def tree(x, y, kind, seed):
    lr = random.Random(seed)
    z = H(x, y)
    tube(f'snTrunk{seed}', M['snBark'], [PL.p(x, y, z - 0.3), PL.p(x + 0.3, y - 0.2, z + 3.0), PL.p(x - 0.2, y + 0.3, z + 5.5)], 0.45 * S)
    if kind == 'mango':
        for k in range(9):
            a = 2 * math.pi * k / 9 + lr.uniform(-0.3, 0.3)
            CROWNS['mango'].append((PL.p(x + 2.8 * math.cos(a), y + 2.8 * math.sin(a), z + 7.2 + lr.uniform(-0.6, 0.6)), lr.uniform(2.3, 2.9) * S, 0.8))
        CROWNS['mango'].append((PL.p(x, y, z + 9.0), 3.0 * S, 0.8))
    else:
        for tier, (r, h) in enumerate(((4.2, 5.8), (3.4, 8.0), (2.4, 10.0), (1.3, 11.6))):
            for k in range(7):
                a = 2 * math.pi * k / 7 + tier * 0.4 + lr.uniform(-0.2, 0.2)
                CROWNS['chatim'].append((PL.p(x + r * math.cos(a), y + r * math.sin(a), z + h), lr.uniform(1.3, 1.7) * S, 0.45))


spots = [(GX - 1.0, GY - TD - 3.4, H(GX - 1.0, GY - TD - 3.4)), (GX + 1.2, GY - TD - 4.0, H(GX + 1.2, GY - TD - 4.0)), (GX + 6.0, GY - TD + 1.0, TZ),
         (GX - 7.5, GY + 2.0, TZ), (13.0, 1.5, H(13.0, 1.5)), (-19.0, 1.0, H(-19.0, 1.0))]
for k, (tx, ty, kind, cls) in enumerate(TREES):
    if PL.r(tx, ty) > PL.reach - 6.2:
        continue
    tree(tx, ty, kind, 70 + k)
    if cls:                                       # the platform round the trunk, a class sitting round it
        lathe(f'snBedi{k}', M['snPlatform'], [(0.0, 0.0), (2.0 * S, 0.0), (2.0 * S, 0.5 * S), (1.85 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(tx, ty, H(tx, ty) - 0.1), segs=32)
        spots.append((tx + 1.2, ty - 0.9, H(tx, ty) + 0.5))
        for j in range(7):
            a = 2 * math.pi * j / 7 + 0.4
            spots.append((tx + 3.4 * math.cos(a), ty + 3.4 * math.sin(a), H(tx + 3.4 * math.cos(a), ty + 3.4 * math.sin(a))))
for key, blobs in CROWNS.items():
    blob_cloud('snCrown' + key, M['snMango' if key == 'mango' else 'snChatim'], blobs, subdivisions=3)
for k in range(40):                               # shrubs along the paths and the buildings
    x, y = rng.uniform(-38.0, 38.0), rng.uniform(-38.0, 38.0)
    if PL.r(x, y) > PL.reach - 1.5 or on_path(x, y) or (abs(x - GX) < TW + 3.5 and abs(y - GY) < TD + 3.5):
        continue
    if (4.0 < x < 27.0 and 1.0 < y < 19.0) or (-28.0 < x < -14.0 and 1.0 < y < 15.0) or (-11.0 < x < 0.0 and 18.0 < y < 28.0):
        continue
    if any(math.hypot(x - t[0], y - t[1]) < 6.5 for t in TREES):
        continue
    K.blob('shrub', x, y, H(x, y) + 0.5, rng.uniform(0.7, 1.2), 0.75)
K.people(spots, PL.people_scale(1.0), seed=1901)

K.build({'sand': M['snSand'], 'marble': M['snMarble'], 'iron': M['snIron'], 'glass': M['snGlass'], 'tiles': M['snTiles'], 'cream': M['snCream'],
         'white': M['snWhite'], 'shutter': M['snShutter'], 'win': M['snWin'], 'mud': M['snMud'], 'muddark': M['snMudDark'], 'pot': M['snPot'],
         'shrub': M['snShrub']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the prayer hall's long side turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('santiniketan')

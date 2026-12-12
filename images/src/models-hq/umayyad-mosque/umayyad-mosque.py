# The Umayyad Mosque in the high-quality look (hq.py), laid out in metres (drawn smaller than it is, to
# fit): the Great Mosque of Damascus: its wide courtyard of polished marble ringed by arcades of
# arches with the little arches of the gallery above; the prayer hall along the far side under its
# three long lead roofs, crossed in the middle by the transept, its high front under the gable
# glittering with golden mosaics of trees (drawn as a gold and green field, the pictures themselves
# left out); the Dome of the Eagle over the crossing; in the courtyard the Dome of the Treasury on its
# eight columns, the fountain's kiosk and the Dome of the Clocks; the three minarets: the Bride's on
# the north wall, Jesus' tall one and Qaitbay's octagonal one at the far corners; the Roman columns
# of the old temple's gateway by the west gate, and the old city's flat roofs round it all; visitors.
# Run: blender -b --factory-startup -P umayyad-mosque.py -- umayyad-mosque-1024.png 1024 umayyad-mosque.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1546)
S = 0.0174                      # scene units per metre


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


M['stone'] = ashlar('mosqueStone', '#ddd3bf', '#b9ae98', '#d2c8b3', 1.2, 0.6)
M['marble'] = ashlar('courtMarble', '#ebe7df', '#c9c3b8', '#e0dbd2', 2.4, 2.4, rough=0.25)
M['street'] = ashlar('streetStone', '#c9c0b0', '#a59c8c', '#bdb4a4', 1.0, 1.0)
M['carved'] = material('mosqueCarved', '#d8cdb6', 0.8, vary='#c8bca4', vary_scale=40, bump=0.6, bump_scale=600)
M['mosaic'] = material('goldMosaic', '#d2ad4c', 0.35, vary='#5e8f4e', vary_scale=16, bump=0.4, bump_scale=900, metallic=0.45)
M['lead'] = material('leadRoof', '#8a9097', 0.45, vary='#7c838a', vary_scale=20, metallic=0.35)
M['dark'] = material('archShade', '#3a332c', 0.85)
M['roman'] = material('romanStone', '#cdbf9f', 0.85, vary='#b9aa8a', vary_scale=30, bump=0.7, bump_scale=500)
HOUSE_COLOURS = (('#e8dcc6', '#d9ccb4'), ('#d2b892', '#c3a982'), ('#c8c2b6', '#b8b2a6'), ('#dcc7a6', '#cdb897'), ('#e3cdbd', '#d3bdad'))
for k, (c, v) in enumerate(HOUSE_COLOURS):
    M[f'house{k}'] = material(f'oldHouse{k}', c, 0.9, vary=v, vary_scale=20, bump=0.3, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['street']          # the old city's streets to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, 0.0                 # the plan's middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y):
    q = P(x, y, 0.0)
    return (q.x, q.y)


def W(x, y, z, w, h, normal, shape):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def roof_x(bm, x0, x1, y0, y1, z, rise):
    """A gabled roof whose ridge runs along x."""
    ym = (y0 + y1) / 2
    lo = [bm.verts.new(P(x0, y, z0)) for y, z0 in ((y0, z), (y1, z), (ym, z + rise))]
    hi = [bm.verts.new(P(x1, y, z0)) for y, z0 in ((y0, z), (y1, z), (ym, z + rise))]
    add_prism(bm, lo, hi)


def roof_y(bm, x0, x1, y0, y1, z, rise):
    """A gabled roof whose ridge runs along y."""
    xm = (x0 + x1) / 2
    lo = [bm.verts.new(P(x, y0, z0)) for x, z0 in ((x0, z), (x1, z), (xm, z + rise))]
    hi = [bm.verts.new(P(x, y1, z0)) for x, z0 in ((x0, z), (x1, z), (xm, z + rise))]
    add_prism(bm, lo, hi)


def octagon(bm, cx, cy, r, z0, z1, r2=None):
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=r * S, radius2=(r if r2 is None else r2) * S, depth=(z1 - z0) * S,
                          matrix=Matrix.Translation(P(cx, cy, (z0 + z1) / 2)))


def arches(name, x0, y0, x1, y1, normal, z0, h_low, h_up, bay):
    """The courtyard's arcade drawn on a face: big arches below, two little ones over each above."""
    n = max(1, round(math.hypot(x1 - x0, y1 - y0) / bay))
    specs = []
    for i in range(n):
        t = (i + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        specs.append(W(x, y, z0, bay * 0.66, h_low * 0.8, normal, 'round'))
        if h_up > 0:
            for s in (-0.25, 0.25):
                ux, uy = (x + s * bay, y) if y0 == y1 else (x, y + s * bay)
                specs.append(W(ux, uy, z0 + h_low + h_up * 0.15, bay * 0.3, h_up * 0.65, normal, 'round'))
    windows(name, M['dark'], specs, depth=0.008)


stone, carved, lead, mosaic = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
EX, EY0, EY1 = 62.0, -40.0, 40.0          # the enclosure
HY = 10.0                                 # where the prayer hall meets the courtyard
CX, CY0 = 56.0, -34.0                     # the courtyard inside the arcades
ZC = 0.25

# ------------------------------------------------------------------ the courtyard and its arcades
slab('courtyard', M['marble'], [Q(-CX, CY0), Q(CX, CY0), Q(CX, HY), Q(-CX, HY)], Z0, Z0 + ZC * S, margin=0.01)
RH, RUP = 7.5, 3.0                                                    # the arcade's height, the gallery over it
mbox(stone, -EX, EX, EY0, CY0, 0.0, RH + RUP)                         # the north arcade
roof_x(lead, -EX - 0.3, EX + 0.3, EY0 - 0.3, CY0 + 0.3, RH + RUP, 2.6)
for s in (-1, 1):                                                     # the west and east arcades
    x0, x1 = sorted((s * CX, s * EX))
    mbox(stone, x0, x1, CY0, HY, 0.0, RH + RUP - 0.05)
    roof_y(lead, x0 - 0.3, x1 + 0.3, CY0 + 0.3, HY, RH + RUP - 0.05, 2.55)
arches('northArcade', -CX, CY0, CX, CY0, (0, 1), ZC, RH, RUP, 5.2)
arches('westArcade', -CX, CY0, -CX, HY, (1, 0), ZC, RH, RUP, 5.2)
arches('eastArcade', CX, CY0, CX, HY, (-1, 0), ZC, RH, RUP, 5.2)
for k in range(24):                                                   # the old walls' pilasters, outside
    x = -EX + 2.6 + (2 * EX - 5.2) * k / 23
    mbox(carved, x - 0.6, x + 0.6, EY0 - 0.5, EY0, 0.0, RH + RUP - 0.4)
for s in (-1, 1):
    for k in range(14):
        y = EY0 + 2.6 + (EY1 - EY0 - 5.2) * k / 13
        mbox(carved, s * EX + (0.0 if s > 0 else -0.5), s * EX + (0.5 if s > 0 else 0.0), y - 0.6, y + 0.6, 0.0, RH + RUP - 0.4)
PIL = [-EX + 2.6 + (2 * EX - 5.2) * (k + 0.5) / 23 for k in (1, 3, 5, 17, 19, 21)]
windows('gates', M['dark'], [W(0.0, EY0, 0.0, 4.0, 7.0, (0, -1), 'round'), W(-EX, -11.5, 0.0, 4.0, 7.0, (-1, 0), 'round'), W(EX, -11.5, 0.0, 4.0, 7.0, (1, 0), 'round')]
        + [W(x, EY0, 6.8, 1.0, 1.6, (0, -1), 'round') for x in PIL], depth=0.008)
mbox(carved, -2.8, 2.8, EY0 - 0.9, EY0 - 0.5, 7.2, 8.0)               # the north gate's frame
for g in (-1, 1):
    mbox(carved, g * 2.4 - 0.4, g * 2.4 + 0.4, EY0 - 0.9, EY0 - 0.5, 0.0, 7.2)

# ------------------------------------------------------------------ the prayer hall: its arcaded front, three long roofs, the transept, the dome
PH = 13.0
mbox(stone, -EX, EX, HY, EY1, 0.0, PH)
for k, (a, b) in enumerate(((HY, HY + 10.0), (HY + 10.0, HY + 20.0), (HY + 20.0, EY1))):
    for s in (-1, 1):
        x0, x1 = sorted((s * 9.6, s * (EX + 0.3)))
        roof_x(lead, x0, x1, a - (0.3 if k == 0 else 0.0), b + (0.3 if k == 2 else 0.0), PH, 4.2)
arches('hallArcade', -CX, HY, -9.0, HY, (0, -1), ZC, 9.0, 3.6, 5.2)
arches('hallArcadeE', 9.0, HY, CX, HY, (0, -1), ZC, 9.0, 3.6, 5.2)
TH, TR = 21.0, 7.5                                                    # the transept's eaves and its gable's rise
mbox(stone, -9.6, 9.6, HY, EY1, 0.0, TH)
roof_y(lead, -10.0, 10.0, HY + 1.0, EY1 + 0.3, TH, TR)
mbox(stone, -10.4, 10.4, HY - 1.2, HY + 1.0, 0.0, 12.5)               # the golden front: its foot in stone
mbox(mosaic, -10.4, 10.4, HY - 1.2, HY + 1.0, 12.5, TH)                # its mosaics
roof_y(mosaic, -10.4, 10.4, HY - 1.2, HY + 1.0, TH, TR)
mbox(carved, -10.9, 10.9, HY - 1.6, HY + 1.0, 12.3, 12.9)              # the cornice between
for s in (-1, 1):                                                     # the gable's coping
    tube(f'gableCoping{s}', M['carved'], [tuple(P(s * 10.9, HY - 1.3, TH + 0.2)), tuple(P(0.0, HY - 1.3, TH + TR + 0.45))], 0.38 * S)
windows('frontOpenings', M['dark'], [W(0.0, HY - 1.2, ZC, 5.6, 10.8, (0, -1), 'round'), W(-6.6, HY - 1.2, ZC, 2.8, 8.0, (0, -1), 'round'), W(6.6, HY - 1.2, ZC, 2.8, 8.0, (0, -1), 'round'),
                                     W(-4.6, HY - 1.2, 15.0, 2.0, 4.4, (0, -1), 'round'), W(0.0, HY - 1.2, 15.0, 2.0, 4.4, (0, -1), 'round'), W(4.6, HY - 1.2, 15.0, 2.0, 4.4, (0, -1), 'round'),
                                     W(0.0, HY - 1.2, 22.6, 1.6, 2.4, (0, -1), 'round')], depth=0.008)
DX, DY = 0.0, 25.0                                                    # the Dome of the Eagle
octagon(stone, DX, DY, 8.2, TH - 1.0, TH + 8.5)
octagon(carved, DX, DY, 8.6, TH + 8.5, TH + 9.3)
windows('drumWindows', M['dark'], [W(DX + 7.6 * math.cos(math.pi / 8 + math.pi / 4 * k), DY + 7.6 * math.sin(math.pi / 8 + math.pi / 4 * k), TH + 3.4, 1.4, 3.2,
                                     (math.cos(math.pi / 8 + math.pi / 4 * k), math.sin(math.pi / 8 + math.pi / 4 * k)), 'round') for k in range(8)], depth=0.008)
lathe('eagleDome', M['lead'], [(r * S, q * S) for r, q in ((7.9, 0.0), (7.8, 1.6), (7.2, 3.8), (6.0, 6.0), (4.2, 7.8), (2.2, 8.9), (0.0, 9.3))], P(DX, DY, TH + 9.3), segs=64, smooth=True)
lathe('eagleFinial', M['gold'], [(r * S, q * S) for r, q in ((0.35, 0.0), (0.5, 0.4), (0.15, 0.9), (0.4, 1.3), (0.12, 1.8), (0.0, 2.6))], P(DX, DY, TH + 18.5), segs=16, smooth=True)

# ------------------------------------------------------------------ the three domes in the courtyard
def kiosk(name, cx, cy, r, colh, wall_h, wall_mat, dome_mat, dome_r, cols=8):
    for k in range(cols):
        a = math.pi / 8 + 2 * math.pi * k / cols
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        cylinder(f'{name}Col{k}', M['carved'], 0.3 * S, colh * S, P(x, y, ZC), segs=12)
        octagon(carved, x, y, 0.55, colh + ZC - 0.6, colh + ZC)
    zb = ZC + colh
    octagon(carved, cx, cy, r + 0.7, zb, zb + 0.6)
    octagon(wall_mat, cx, cy, r + 0.3, zb + 0.6, zb + 0.6 + wall_h)
    octagon(carved, cx, cy, r + 0.7, zb + 0.6 + wall_h, zb + 1.1 + wall_h)
    zd = zb + 1.1 + wall_h
    lathe(name + 'Dome', dome_mat, [(rr * S, q * S) for rr, q in ((dome_r, 0.0), (dome_r * 0.97, dome_r * 0.3), (dome_r * 0.78, dome_r * 0.72), (dome_r * 0.42, dome_r * 0.98), (0.0, dome_r * 1.08))],
          P(cx, cy, zd), segs=40, smooth=True)
    return zd + dome_r * 1.08


top = kiosk('treasury', -34.0, -14.0, 3.0, 5.2, 4.2, mosaic, M['lead'], 2.6)       # the Treasury, its walls in mosaic
lathe('treasuryFinial', M['gold'], [(0.2 * S, 0.0), (0.06 * S, 1.2 * S), (0.0, 1.4 * S)], P(-34.0, -14.0, top), segs=8)
kiosk('clocks', 34.0, -14.0, 2.8, 4.6, 2.4, stone, M['lead'], 3.0)               # the Dome of the Clocks
for k in range(8):                                                    # the fountain's kiosk and its basin
    a = math.pi / 8 + math.pi / 4 * k
    cylinder(f'fountainCol{k}', M['carved'], 0.22 * S, 4.2 * S, P(2.6 * math.cos(a), -14.0 + 2.6 * math.sin(a), ZC), segs=10)
octagon(carved, 0.0, -14.0, 3.2, ZC + 4.2, ZC + 5.0)
lathe('fountainDome', M['carved'], [(r * S, q * S) for r, q in ((2.9, 0.0), (2.7, 0.9), (1.9, 2.0), (0.0, 2.4))], P(0.0, -14.0, ZC + 5.0), segs=32, smooth=True)
lathe('fountainBasin', M['marble'], [(r * S, q * S) for r, q in ((0.0, 0.0), (2.2, 0.0), (2.2, 0.7), (1.9, 0.7), (1.9, 0.3), (0.0, 0.3))], P(0.0, -14.0, ZC), segs=8)
cylinder('fountainWater', M['water'], 1.9 * S, 0.5 * S, P(0.0, -14.0, ZC + 0.1), segs=24)

# ------------------------------------------------------------------ the minarets
def gallery(cx, cy, r, z):
    lathe('corbel%d%d%d' % (int(cx), int(cy), int(z)), M['carved'], [(r * S, 0.0), ((r + 0.4) * S, 0.5 * S), ((r + 1.0) * S, 1.0 * S), ((r + 1.0) * S, 1.3 * S), (0.0, 1.3 * S)], P(cx, cy, z - 1.3), segs=8)
    annulus('rail%d%d%d' % (int(cx), int(cy), int(z)), M['carved'], (r + 1.0) * S, (r + 0.8) * S, P(0, 0, z).z, P(0, 0, z + 1.1).z, segs=8, center=Q(cx, cy))


def bands(bm, cx, cy, half, z0, z1, every):
    z = z0 + every
    while z < z1 - 0.5:
        mbox(bm, cx - half - 0.25, cx + half + 0.25, cy - half - 0.25, cy + half + 0.25, z, z + 0.45)
        z += every


BX, BY = 0.0, EY0 + 3.0                                               # the Bride's, over the north gate
mbox(stone, BX - 2.6, BX + 2.6, BY - 2.6, BY + 2.6, 0.0, 24.0)
bands(carved, BX, BY, 2.6, 0.0, 24.0, 6.0)
mbox(carved, BX - 3.0, BX + 3.0, BY - 3.0, BY + 3.0, 24.0, 25.0)
gallery(BX, BY, 2.2, 26.2)
octagon(stone, BX, BY, 2.0, 25.0, 33.0)
gallery(BX, BY, 1.7, 33.6)
octagon(carved, BX, BY, 1.6, 33.0, 36.0)
lathe('brideCap', M['lead'], [(r * S, q * S) for r, q in ((1.9, 0.0), (1.2, 2.5), (0.5, 5.5), (0.0, 7.0))], P(BX, BY, 36.0), segs=8)
lathe('brideFinial', M['gold'], [(0.15 * S, 0.0), (0.3 * S, 0.5 * S), (0.05 * S, 1.6 * S), (0.0, 1.8 * S)], P(BX, BY, 43.0), segs=8)
windows('brideWindows', M['dark'], [W(BX, BY - 2.6, z, 0.9, 2.0, (0, -1), 'round') for z in (8.5, 14.5, 20.5)] + [W(BX - 2.6, BY, z, 0.9, 2.0, (-1, 0), 'round') for z in (8.5, 14.5, 20.5)], depth=0.008)
JX, JY = 57.5, EY1 - 3.0                                              # Jesus', the tallest
mbox(stone, JX - 3.2, JX + 3.2, JY - 3.2, JY + 3.2, 0.0, 38.0)
bands(carved, JX, JY, 3.2, 0.0, 38.0, 7.5)
mbox(carved, JX - 3.7, JX + 3.7, JY - 3.7, JY + 3.7, 38.0, 39.2)
gallery(JX, JY, 2.7, 40.4)
octagon(stone, JX, JY, 2.5, 39.2, 52.0)
gallery(JX, JY, 2.1, 52.6)
octagon(stone, JX, JY, 1.9, 52.0, 59.0)
lathe('jesusSpire', M['lead'], [(r * S, q * S) for r, q in ((2.0, 0.0), (1.4, 3.0), (0.6, 12.0), (0.0, 16.0))], P(JX, JY, 59.0), segs=8)
lathe('jesusFinial', M['gold'], [(0.15 * S, 0.0), (0.3 * S, 0.5 * S), (0.05 * S, 1.8 * S), (0.0, 2.0 * S)], P(JX, JY, 75.0), segs=8)
windows('jesusWindows', M['dark'], [W(JX, JY - 3.2, z, 1.0, 2.4, (0, -1), 'round') for z in (16.0, 23.5, 31.0)] + [W(JX - 3.2, JY, z, 1.0, 2.4, (-1, 0), 'round') for z in (16.0, 23.5, 31.0)], depth=0.008)
KX_, KY_ = -57.5, EY1 - 3.0                                           # Qaitbay's, octagonal from its foot
octagon(stone, KX_, KY_, 3.6, 0.0, 28.0)
for z in (7.0, 14.0, 21.0):
    octagon(carved, KX_, KY_, 3.9, z, z + 0.5)
gallery(KX_, KY_, 3.2, 29.2)
octagon(stone, KX_, KY_, 2.7, 28.0, 41.0)
gallery(KX_, KY_, 2.4, 42.0)
octagon(stone, KX_, KY_, 2.0, 41.0, 49.0)
gallery(KX_, KY_, 1.7, 49.8)
for k in range(8):                                                    # the little open lantern at its top
    a = math.pi / 8 + math.pi / 4 * k
    cylinder(f'lanternCol{k}', M['carved'], 0.15 * S, 3.0 * S, P(KX_ + 1.3 * math.cos(a), KY_ + 1.3 * math.sin(a), 49.0), segs=8)
octagon(carved, KX_, KY_, 1.6, 52.0, 52.6)
lathe('qaitbayBulb', M['lead'], [(r * S, q * S) for r, q in ((1.5, 0.0), (1.8, 0.8), (1.5, 2.0), (0.6, 3.2), (0.0, 4.0))], P(KX_, KY_, 52.6), segs=16, smooth=True)
lathe('qaitbayFinial', M['gold'], [(0.12 * S, 0.0), (0.25 * S, 0.4 * S), (0.04 * S, 1.6 * S), (0.0, 1.8 * S)], P(KX_, KY_, 56.6), segs=8)
QA = [math.pi / 8 + math.pi / 4 * k for k in range(8)]
windows('qaitbayWindows', M['dark'], [W(KX_ + 3.33 * math.cos(a), KY_ + 3.33 * math.sin(a), z, 0.8, 1.8, (math.cos(a), math.sin(a)), 'round') for a in QA for z in (10.0, 17.5)], depth=0.008)

finish('mosque', stone, M['stone'], smooth_sides=False)
finish('carving', carved, M['carved'], smooth_sides=False)
finish('roofs', lead, M['lead'], smooth_sides=False)
finish('mosaics', mosaic, M['mosaic'], smooth_sides=False)

# ------------------------------------------------------------------ the Roman gateway's columns by the west gate
romans = bmesh.new()
RX = -EX - 10.0
for k in range(6):
    y = -22.0 + 4.0 * k
    lathe(f'romanShaft{k}', M['roman'], [(r * S, q * S) for r, q in ((0.75, 0.0), (0.7, 6.0), (0.62, 12.0), (0.0, 12.0))], P(RX, y, 1.2), segs=20, smooth=True)
    mbox(romans, RX - 1.0, RX + 1.0, y - 1.0, y + 1.0, 0.0, 1.2)
    lathe(f'romanCap{k}', M['roman'], [(r * S, q * S) for r, q in ((0.62, 0.0), (0.8, 0.6), (1.05, 1.3), (1.2, 1.6), (0.0, 1.6))], P(RX, y, 13.2), segs=20)
mbox(romans, RX - 1.3, RX + 1.3, -23.3, -0.7, 14.8, 16.6)
mbox(romans, RX - 1.5, RX + 1.5, -23.5, -0.5, 16.6, 17.2)
finish('romanColumns', romans, M['roman'], smooth_sides=False)

# ------------------------------------------------------------------ the old city's flat roofs
houses = [bmesh.new() for _ in range(len(HOUSE_COLOURS))]
free = ((-EX - 6.0, EX + 6.0, EY0 - 6.0, EY1 + 6.0), (RX - 6.0, -EX, -30.0, 6.0))
hw_specs, yards = [], []
for i in range(-15, 16):
    for j in range(-15, 16):
        x0, y0 = i * 6.0 - 3.0, j * 6.0 - 3.0
        x1, y1 = x0 + 6.0 - rng.uniform(0.5, 1.2), y0 + 6.0 - rng.uniform(0.5, 1.2)
        if any(a < x1 and x0 < b and c < y1 and y0 < d for a, b, c, d in free):
            continue
        if max(math.hypot(x, y) for x in (x0, x1) for y in (y0, y1)) > RC - 2.0:
            continue
        if rng.random() < 0.12:                                       # a courtyard with its tree
            yards.append(((x0 + x1) / 2, (y0 + y1) / 2))
            continue
        near = y1 < EY0 or x1 < -EX
        h = rng.uniform(3.5, 6.5) if near else rng.uniform(5.0, 10.0)
        bm = houses[rng.randrange(len(houses))]
        mbox(bm, x0, x1, y0, y1, 0.0, h)
        if rng.random() < 0.35:                                       # a room on the roof
            mbox(bm, x0 + 0.6, x0 + 2.6, y0 + 0.6, y0 + 2.4, h, h + 2.2)
        for z in [1.2 + 3.0 * f for f in range(int((h - 0.8) // 3.0))]:
            hw_specs.append(W(x0 + (x1 - x0) * rng.choice((0.3, 0.5, 0.7)), y0, z, 0.8, 1.2, (0, -1), rng.choice(('rect', 'round'))))
            hw_specs.append(W(x0, y0 + (y1 - y0) * rng.choice((0.3, 0.6)), z, 0.8, 1.2, (-1, 0), 'rect'))
for k in range(len(houses)):
    finish(f'houses{k}', houses[k], M[f'house{k}'], smooth_sides=False)
windows('houseWindows', M['dark'], hw_specs, depth=0.006)
for k, (x, y) in enumerate(yards):
    q = P(x, y, 0.0)
    tree(f'yardTree{k}', q.x, q.y, 6.5 * S, 2.6 * S, 'leaf' if k % 2 else 'leafDark', z=Z0)
for k, (x, y) in enumerate(((-67.0, -27.0), (-66.5, 3.0), (-76.5, 4.0))):
    if math.hypot(x, y) < RC - 6.0:
        q = P(x, y, 0.0)
        tree(f'tree{k}', q.x, q.y, 9.0 * S, 4.0 * S, 'leaf' if k % 2 else 'leafDark', z=Z0)

# ------------------------------------------------------------------ visitors
for k, (x, y, rot, shirt) in enumerate(((-20.0, -20.0, 0.3, 'red'), (-18.5, -21.0, 2.6, 'white'), (12.0, -6.0, 1.4, 'blue'), (25.0, -24.0, 2.0, 'yellow'),
                                        (-6.0, -2.0, 0.5, 'green'), (4.0, -26.0, 3.1, 'white'), (-40.0, -4.0, 1.6, 'denim'), (44.0, 2.0, 4.5, 'red'),
                                        (-2.0, 4.0, 3.0, 'yellow'), (18.0, -16.0, 0.9, 'white'), (-46.0, -26.0, 0.2, 'blue'), (40.0, -28.0, 2.4, 'green'),
                                        (RX + 3.0, -8.0, 1.2, 'white'), (RX + 4.0, -14.0, 1.7, 'red'), (-6.0, EY0 - 4.0, 0.3, 'blue'), (8.0, EY0 - 5.0, 2.9, 'yellow'))):
    q = P(x, y, ZC if abs(x) < CX and CY0 < y < HY else 0.0)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('umayyad-mosque')

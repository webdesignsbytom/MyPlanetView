# Fisherman's Bastion in the high-quality look (hq.py), laid out in metres (drawn shorter and lower, to
# fit): Budapest's white terraces along the edge of Castle Hill. The lower wall rising from the green
# slope with its blind arches, corbel table and battlements, the grand stair up the middle; the lower walk
# behind it, and over it the upper gallery, an open arcade of round arches on slender columns under its
# crenellated walk; the seven towers, the great one in the middle, each with its ring of arched windows,
# its corbels and its steep pointed stone roof. Behind, on the cobbled top of the hill held up by its grey
# retaining walls, the Matthias Church: its buttressed walls and pinnacles, tall traceried windows, the
# many-sided apse towards the bastion, the steep roof of Zsolnay tiles in coloured diamonds, the little
# Béla tower with its tiled spire, and the great Matthias tower, square, then octagonal with its gallery,
# under its openwork spire with crockets and pinnacles; trees on the slope, people on the walks.
# Run: blender -b --factory-startup -P fishermans-bastion.py -- fishermans-bastion-1024.png 1024 fishermans-bastion.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1902)
S = 0.034               # metres to the tile's units
RC = (PLINTH_R - 0.04) / S
Z0 = G

M['fbStone'] = cavity(material('fbStone', '#eee8da', 0.7, vary='#e2dccc', vary_scale=18, bump=0.15, bump_scale=220), 0.02, 0.45)
M['fbShade'] = cavity(material('fbShade', '#d6cebd', 0.75, vary='#cbc2b0', vary_scale=18), 0.02, 0.5)
M['fbDark'] = material('fbDark', '#433d36', 0.9)
M['fbCone'] = cavity(masonry('fbCone', '#d3c8b2', '#9a8f7c', scale=150.0, rough=0.7, vary='#cabea7'), 0.02, 0.5)
M['fbRetain'] = cavity(masonry('fbRetain', '#a39a89', '#7b7364', scale=60.0, rough=0.9, vary='#968d7c'), 0.02, 0.5)
M['fbCobbles'] = cavity(masonry('fbCobbles', '#6e6a64', '#56524d', scale=260.0, rough=0.85, vary='#66625c'), 0.02, 0.6)
M['fbWalk'] = cavity(ashlar('fbWalk', '#b9b1a3', '#a49c8e', '#c2baac', 1.2, 1.2, S, rough=0.8), 0.02, 0.6)
M['fbChurch'] = cavity(masonry('fbChurch', '#d6cdbb', '#aea592', scale=70.0, rough=0.8, vary='#cdc4b1'), 0.02, 0.45)
M['fbGlass'] = material('fbGlass', '#26324a', 0.3, vary='#3a2e48', vary_scale=40)
M['fbSpire'] = cavity(material('fbSpire', '#cbc2b1', 0.75, vary='#bfb6a4', vary_scale=20, bump=0.2, bump_scale=200), 0.02, 0.45)
M['fbSlope'] = material('fbSlope', '#5d8c3c', 0.9, vary='#689847', vary_scale=14)


def zsolnay(name, colours, scale):
    """Roof tiles laid in coloured diamonds (the Zsolnay roofs): a checker turned 45 degrees on the roof's
    long axis (y) and height, a third colour in every other diamond of one colour."""
    mat = material(name, colours[0], 0.35)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs['Vector'])
    add = n.new('ShaderNodeMath')
    add.operation = 'ADD'
    l.new(sep.outputs['Y'], add.inputs[0])
    l.new(sep.outputs['Z'], add.inputs[1])
    sub = n.new('ShaderNodeMath')
    sub.operation = 'SUBTRACT'
    l.new(sep.outputs['Y'], sub.inputs[0])
    l.new(sep.outputs['Z'], sub.inputs[1])
    comb = n.new('ShaderNodeCombineXYZ')
    l.new(add.outputs[0], comb.inputs['X'])
    l.new(sub.outputs[0], comb.inputs['Y'])
    ch1 = n.new('ShaderNodeTexChecker')
    ch1.inputs['Scale'].default_value = scale
    ch1.inputs['Color1'].default_value = lin(colours[0])
    ch1.inputs['Color2'].default_value = lin(colours[1])
    l.new(comb.outputs['Vector'], ch1.inputs['Vector'])
    ch2 = n.new('ShaderNodeTexChecker')
    ch2.inputs['Scale'].default_value = scale * 0.5
    l.new(comb.outputs['Vector'], ch2.inputs['Vector'])
    both = n.new('ShaderNodeMath')
    both.operation = 'MULTIPLY'
    l.new(ch1.outputs['Fac'], both.inputs[0])
    l.new(ch2.outputs['Fac'], both.inputs[1])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(both.outputs[0], mix.inputs['Factor'])
    l.new(ch1.outputs['Color'], mix.inputs[6])
    mix.inputs[7].default_value = lin(colours[2])
    l.new(mix.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['fbTiles'] = cavity(zsolnay('fbTiles', ('#d99a2e', '#2d6b55', '#8a3a22'), 22.0), 0.02, 0.6)


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x, y)


def half_chord(y, m=0.4):
    return math.sqrt(max(0.0, (RC - m) ** 2 - y * y))


def blk(bm, x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    c = P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def one(name, mat, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    blk(bm, x0, x1, y0, y1, z0, z1)
    return finish(name, bm, mat, smooth_sides=False)


def plan(pts):
    return [(x * S, y * S) for x, y in pts]


EDGE = -13.0            # the bastion's front line
ZL = 7.0                # the lower walk
ZG = 12.4               # the upper gallery's roof (the upper walk)
TOP = ZG + 0.35         # the top of the hill, level with the upper walk
YW = EDGE + 5.0         # the upper gallery's arcade
YB = EDGE + 8.6         # its back wall, and the hill behind
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the ground: the slope in front, the hill held up by its walls
# One piece with the base: the slope in front, and under the walls' blocks the ground stands just inside
# them (its steps hidden in them), so out at the edge the rim carries the walk, the hill's cobbles and
# their stone straight down to the wood.
def H(xt, yt):
    y = yt / S
    if y >= YB + 0.7:
        return (TOP - 0.065) * S
    if y >= EDGE + 0.5:
        return (ZL - 0.08) * S
    rim = sst(0.0, 0.12, 1.48 - math.hypot(xt, yt))
    return 0.8 * S * sst(EDGE - 30.0, EDGE - 1.0, y) * rim + 0.001


def fb_zone(y):
    return 2 if y >= YB + 0.7 else (1 if y >= EDGE + 0.5 else 0)


ground_tile(H, [M['fbSlope'], M['fbWalk'], M['fbCobbles'], M['fbStone'], M['fbRetain']],
            lambda z, nz, x, y: fb_zone(y / S), rings=340, segs=960,
            side=lambda z, x, y: (0, 3, 4)[fb_zone(y / S)])
slab('hill', M['fbRetain'], plan(((-60.0, YB + 0.2), (60.0, YB + 0.2), (60.0, 60.0), (-60.0, 60.0))), G, G + (TOP - 0.06) * S, margin=0.006)
slab('hillTop', M['fbCobbles'], plan(((-60.0, YB + 0.2), (60.0, YB + 0.2), (60.0, 60.0), (-60.0, 60.0))), G + (TOP - 0.07) * S, G + TOP * S, margin=0.01)

# ------------------------------------------------------------------ the lower wall, its arches, corbels and battlements, and the lower walk
LX = half_chord(EDGE, 0.6)
slab('lowerBlock', M['fbStone'], plan(((-60.0, EDGE), (60.0, EDGE), (60.0, YB), (-60.0, YB))), G, G + (ZL - 0.05) * S, margin=0.006)
slab('lowerWalk', M['fbWalk'], plan(((-60.0, EDGE + 0.9), (60.0, EDGE + 0.9), (60.0, YB), (-60.0, YB))), G + (ZL - 0.06) * S, G + ZL * S, margin=0.01)
REL, DRK = bmesh.new(), bmesh.new()
blk(REL, -LX, LX, EDGE - 0.35, EDGE, 0.0, 1.4)                                        # the plinth course
blk(REL, -LX, LX, EDGE - 0.3, EDGE, ZL - 1.6, ZL - 1.2)                               # the corbel table's band
k = 0
x = -LX + 0.8
while x < LX - 0.4:
    blk(REL, x - 0.22, x + 0.22, EDGE - 0.55, EDGE, ZL - 1.2, ZL - 0.7)
    x += 1.2
blk(REL, -LX, -3.6, EDGE - 0.5, EDGE + 0.9, ZL - 0.7, ZL)
blk(REL, 3.6, LX, EDGE - 0.5, EDGE + 0.9, ZL - 0.7, ZL)
ARCH, FRAME = [], []
for j in range(-12, 13):
    x = j * 3.3
    if abs(x) > LX - 2.0 or abs(x) < 5.5:
        continue
    c = P(x, EDGE, 1.4)
    FRAME.append((c.x, c.y, c.z, 2.5 * S, 3.9 * S, (0, -1), 'round'))
    ARCH.append((c.x, c.y, c.z + 0.05 * S, 1.8 * S, 3.5 * S, (0, -1), 'round'))
    if abs(x + 1.65) > 5.5:
        blk(REL, x - 1.65 - 0.3, x - 1.65 + 0.3, EDGE - 0.4, EDGE, 1.4, ZL - 1.6)          # the pilaster strips
windows('lowerArchFrames', M['fbShade'], FRAME, depth=0.5 * S)
windows('lowerArches', M['fbDark'], ARCH, depth=0.62 * S)
x = -LX + 0.7
while x < LX - 0.5:                                                                    # the battlements
    if abs(x) > 4.8:
        blk(REL, x - 0.45, x + 0.45, EDGE - 0.45, EDGE + 0.05, ZL, ZL + 1.3)
    x += 1.7
blk(REL, -LX, -4.8, EDGE - 0.5, EDGE + 0.1, ZL, ZL + 0.5)
blk(REL, 4.8, LX, EDGE - 0.5, EDGE + 0.1, ZL, ZL + 0.5)
finish('lowerRelief', REL, M['fbStone'], smooth_sides=False)

# the grand stair up the middle, between its parapets
bm = bmesh.new()
NSTEP = 16
for j in range(NSTEP):
    y0 = EDGE - 12.0 + 12.0 * j / NSTEP
    blk(bm, -3.6, 3.6, y0, EDGE + 0.9, 0.0, ZL * (j + 1) / NSTEP)
finish('stair', bm, M['fbWalk'], smooth_sides=False)
for s in (-1, 1):
    bm = bmesh.new()
    fr = [bm.verts.new(P(s * 3.6, y, z)) for y, z in ((EDGE - 12.6, 0.0), (EDGE - 12.6, 1.4), (EDGE + 0.9, ZL + 1.3), (EDGE + 0.9, 0.0))]
    bk = [bm.verts.new(P(s * 4.6, y, z)) for y, z in ((EDGE - 12.6, 0.0), (EDGE - 12.6, 1.4), (EDGE + 0.9, ZL + 1.3), (EDGE + 0.9, 0.0))]
    add_prism(bm, fr, bk)
    finish(f'stairParapet{s}', bm, M['fbStone'], smooth_sides=False)
    cylinder(f'stairNewel{s}', M['fbStone'], 0.8 * S, 2.2 * S, P(s * 4.1, EDGE - 12.6, 0.0), segs=12)
    lathe(f'stairNewelCap{s}', M['fbCone'], [(0.9 * S, 0.0), (0.0, 1.6 * S)], P(s * 4.1, EDGE - 12.6, 2.2), segs=12)

# ------------------------------------------------------------------ the upper gallery: an open arcade on columns, its walk and battlements above
GX = half_chord(YW, 0.6)
NB = int(2 * GX / 3.0)
pts = [(-GX + 2 * GX * i / NB, YW) for i in range(NB + 1)]
arcade_path('galleryArches', M['fbStone'], [(x * S, y * S) for x, y in pts], 0.9 * S, Z0 + (ZL + 3.2) * S, 1.9 * S, 1.15 * S, normal_side=1)
bm = bmesh.new()
for x, y in pts[1:-1]:
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=0.3 * S, radius2=0.26 * S, depth=3.0 * S, matrix=Matrix.Translation(P(x, YW + 0.45, ZL + 1.5)))
finish('galleryColumns', bm, M['fbShade'])
bm = bmesh.new()
for x, y in pts[1:-1]:
    blk(bm, x - 0.55, x + 0.55, YW - 0.1, YW + 1.0, ZL + 2.95, ZL + 3.25)
    blk(bm, x - 0.5, x + 0.5, YW - 0.05, YW + 0.95, ZL, ZL + 0.3)
for x in (pts[0][0], pts[-1][0]):
    blk(bm, x - 0.6, x + 0.6, YW, YW + 0.9, ZL, ZL + 3.2)
finish('galleryCapitals', bm, M['fbStone'], smooth_sides=False)
GBX = half_chord(YB, 0.6)
one('galleryBack', M['fbShade'], -GBX, GBX, YB - 0.6, YB + 0.2, ZL - 0.1, ZG)
slab('galleryRoof', M['fbWalk'], plan(((-60.0, YW - 0.3), (60.0, YW - 0.3), (60.0, YB + 0.2), (-60.0, YB + 0.2))), G + ZG * S - 0.0005, G + (ZG + 0.35) * S, margin=0.012)
bm = bmesh.new()
x = -GX + 0.8
while x < GX - 0.5:
    blk(bm, x - 0.45, x + 0.45, YW - 0.3, YW + 0.2, ZG + 0.35, ZG + 1.6)
    x += 1.7
blk(bm, -GX, GX, YW - 0.35, YW + 0.25, ZG + 0.35, ZG + 0.85)
blk(bm, -GX, GX, YW - 0.45, YW + 0.9, ZL + 5.1, ZL + 5.4)
finish('galleryBattlements', bm, M['fbStone'], smooth_sides=False)

# ------------------------------------------------------------------ the seven towers
def tower(name, x, y, r, top, roof):
    cylinder(name, M['fbStone'], r * S, top * S, P(x, y, 0.0), segs=32)
    cylinder(name + 'Plinth', M['fbShade'], (r + 0.3) * S, 1.6 * S, P(x, y, 0.0), segs=32)
    bm = bmesh.new()
    nc = int(2 * math.pi * r / 0.9)
    for k in range(nc):
        a = 2 * math.pi * k / nc
        q = P(x + (r + 0.2) * math.cos(a), y + (r + 0.2) * math.sin(a), top - 2.6)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(q) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.55 * S, 0.3 * S, 0.5 * S, 1)))
    finish(name + 'Corbels', bm, M['fbStone'], smooth_sides=False)
    cylinder(name + 'Band', M['fbStone'], (r + 0.45) * S, 0.4 * S, P(x, y, top - 2.35), segs=32)
    cylinder(name + 'Drum', M['fbStone'], (r + 0.35) * S, 2.0 * S, P(x, y, top - 1.95), segs=32)
    wins = []
    nw = max(6, int(2 * math.pi * r / 2.0))
    for k in range(nw):
        a = 2 * math.pi * (k + 0.5) / nw
        q = P(x + (r + 0.35) * math.cos(a), y + (r + 0.35) * math.sin(a), top - 1.7)
        wins.append((q.x, q.y, q.z, 0.75 * S, 1.45 * S, (math.cos(a), math.sin(a)), 'round'))
    windows(name + 'Windows', M['fbDark'], wins, depth=0.5 * S)
    lathe(name + 'Roof', M['fbCone'], [((r + 0.7) * S, 0.0), ((r + 0.3) * S, 0.35 * S), (r * 0.78 * S, roof * 0.3 * S), (r * 0.42 * S, roof * 0.68 * S), (r * 0.08 * S, roof * 0.96 * S), (0.0, roof * S)], P(x, y, top + 0.05), segs=32, smooth=True)
    lathe(name + 'Finial', M['fbShade'], [(0.22 * S, 0.0), (0.35 * S, 0.4 * S), (0.1 * S, 0.9 * S), (0.0, 1.6 * S)], P(x, y, top + roof - 0.1), segs=10, smooth=True)


TOWERS = ((0.0, YW + 0.8, 4.4, 19.0, 11.0), (-11.5, YW + 0.4, 2.7, 16.0, 7.0), (11.5, YW + 0.4, 2.7, 16.0, 7.0),
          (-22.5, EDGE + 1.0, 3.2, 11.0, 7.6), (22.5, EDGE + 1.0, 3.2, 11.0, 7.6), (-32.5, EDGE + 3.4, 3.5, 13.0, 8.4), (32.5, EDGE + 3.4, 3.5, 13.0, 8.4))
for k, (x, y, r, top, roof) in enumerate(TOWERS):
    tower(f'tower{k}', x, y, r, top, roof)

# ------------------------------------------------------------------ the Matthias Church on the hilltop
CX, CY = 4.0, 20.0
NW, NL, NH = 7.0, 12.0, 11.0           # the nave's half-width and half-length, its walls' height
ZC = TOP
one('nave', M['fbChurch'], CX - NW, CX + NW, CY - NL, CY + NL, ZC - 0.1, ZC + NH)
one('naveCornice', M['fbSpire'], CX - NW - 0.4, CX + NW + 0.4, CY - NL, CY + NL, ZC + NH - 0.5, ZC + NH)
gable_roof('naveRoof', M['fbTiles'], (CX - NW - 0.6) * S, (CX + NW + 0.6) * S, (CY - NL) * S, (CY + NL) * S, Z0 + (ZC + NH) * S, 9.5 * S, over=0.0, along='y')
tube('naveRidge', M['fbSpire'], [P(CX, CY - NL, ZC + NH + 9.6), P(CX, CY + NL, ZC + NH + 9.6)], 0.25 * S)
# the many-sided apse towards the bastion
AY = CY - NL
lathe('apse', M['fbChurch'], [(NW * S, 0.0), (NW * S, NH * S)], (0.0, 0.0, 0.0), segs=10, matrix=Matrix.Translation(P(CX, AY, ZC - 0.1)) @ Matrix.Rotation(math.pi / 10, 4, 'Z'))
lathe('apseRoof', M['fbTiles'], [((NW + 0.6) * S, 0.0), (0.0, 8.5 * S)], (0.0, 0.0, 0.0), segs=10, matrix=Matrix.Translation(P(CX, AY, ZC + NH)) @ Matrix.Rotation(math.pi / 10, 4, 'Z'))
# buttresses with their pinnacles, and the tall windows between them
BUT, WIN, BARS = bmesh.new(), [], []
for k in range(6):
    y = CY - NL + 2.2 + k * (2 * NL - 2.2) / 5
    for s in (-1, 1):
        blk(BUT, CX + s * NW, CX + s * (NW + 1.4), y - 0.6, y + 0.6, ZC - 0.1, ZC + NH - 2.0)
        blk(BUT, CX + s * NW, CX + s * (NW + 0.9), y - 0.5, y + 0.5, ZC + NH - 2.0, ZC + NH + 0.6)
        if k < 5:
            yw = y + (2 * NL - 2.2) / 10
            q = P(CX + s * NW, yw, ZC + 2.2)
            WIN.append((q.x, q.y, q.z, 2.4 * S, 6.8 * S, (s, 0), 'pointed'))
            BARS.append((q.x, q.y, q.z, 0.18 * S, 6.2 * S, (s, 0), 'rect'))
            BARS.append((q.x, q.y, q.z + 3.6 * S, 2.4 * S, 0.16 * S, (s, 0), 'rect'))
for k in range(10):
    a = math.pi / 10 + 2 * math.pi * k / 10
    if math.sin(a) > 0.15:
        continue
    ax, ay = CX + (NW + 0.2) * math.cos(a), AY + (NW + 0.2) * math.sin(a)
    bmesh.ops.create_cube(BUT, size=1.0, matrix=Matrix.Translation(P(ax, ay, ZC + (NH - 2.0) / 2)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((1.6 * S, 1.0 * S, (NH - 1.9) * S, 1)))
    a2 = a + math.pi / 10
    q = P(CX + NW * math.cos(a2) * 0.951, AY + NW * math.sin(a2) * 0.951, ZC + 2.2)
    WIN.append((q.x, q.y, q.z, 2.0 * S, 6.6 * S, (math.cos(a2), math.sin(a2)), 'pointed'))
    BARS.append((q.x, q.y, q.z, 0.16 * S, 6.0 * S, (math.cos(a2), math.sin(a2)), 'rect'))
finish('buttresses', BUT, M['fbChurch'], smooth_sides=False)
for k in range(6):
    y = CY - NL + 2.2 + k * (2 * NL - 2.2) / 5
    for s in (-1, 1):
        lathe(f'pinnacle{k}{s}', M['fbSpire'], [(0.5 * S, 0.0), (0.0, 3.2 * S)], (0.0, 0.0, 0.0), segs=4, matrix=Matrix.Translation(P(CX + s * (NW + 0.45), y, ZC + NH + 0.6)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
windows('churchWindowFrames', M['fbSpire'], [(x, y, z - 0.25 * S, w + 0.7 * S, h + 0.5 * S, f, s) for x, y, z, w, h, f, s in WIN], depth=0.5 * S)
windows('churchWindows', M['fbGlass'], WIN, depth=0.6 * S)
windows('churchTracery', M['fbSpire'], BARS, depth=0.66 * S)

# the little Béla tower at the back right, its tiled spire
BX, BY = CX + NW + 1.0, CY + NL - 2.0
lathe('belaTower', M['fbChurch'], [(2.8 * S, 0.0), (2.8 * S, (NH + 6.0) * S)], (0.0, 0.0, 0.0), segs=8, matrix=Matrix.Translation(P(BX, BY, ZC - 0.1)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
lathe('belaSpire', M['fbTiles'], [(3.2 * S, 0.0), (1.4 * S, 4.0 * S), (0.0, 9.0 * S)], (0.0, 0.0, 0.0), segs=8, matrix=Matrix.Translation(P(BX, BY, ZC + NH + 5.9)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))

# the great Matthias tower at the back left: square, then octagonal with its gallery, then the openwork spire
TX, TY = CX - NW - 2.5, CY + NL - 3.0
TW = 4.6
one('mtTower', M['fbChurch'], TX - TW, TX + TW, TY - TW, TY + TW, ZC - 0.1, ZC + 18.0)
bm = bmesh.new()
for cx in (TX - TW, TX + TW):
    for cy in (TY - TW, TY + TW):
        blk(bm, cx - 0.8, cx + 0.8, cy - 0.8, cy + 0.8, ZC - 0.1, ZC + 16.5)
for zb in (ZC + 6.0, ZC + 12.0, ZC + 17.5):
    blk(bm, TX - TW - 0.3, TX + TW + 0.3, TY - TW - 0.3, TY + TW + 0.3, zb, zb + 0.5)
finish('mtTowerTrim', bm, M['fbSpire'], smooth_sides=False)
TWIN, TBAR = [], []
for f in ((0, -1), (-1, 0), (1, 0), (0, 1)):
    nx, ny = f
    for zw, hw in ((ZC + 7.0, 4.0), (ZC + 12.8, 4.2)):
        q = P(TX + nx * TW, TY + ny * TW, zw)
        TWIN.append((q.x, q.y, q.z, 2.2 * S, hw * S, f, 'pointed'))
        TBAR.append((q.x, q.y, q.z, 0.16 * S, hw * S * 0.9, f, 'rect'))
OZ = ZC + 18.0
lathe('mtOctagon', M['fbChurch'], [(4.4 * S, 0.0), (4.4 * S, 6.5 * S)], (0.0, 0.0, 0.0), segs=8, matrix=Matrix.Translation(P(TX, TY, OZ)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
for k in range(8):
    a = 2 * math.pi * k / 8
    q = P(TX + 4.07 * math.cos(a), TY + 4.07 * math.sin(a), OZ + 1.0)
    TWIN.append((q.x, q.y, q.z, 1.6 * S, 4.4 * S, (math.cos(a), math.sin(a)), 'pointed'))
    TBAR.append((q.x, q.y, q.z, 0.14 * S, 4.0 * S, (math.cos(a), math.sin(a)), 'rect'))
for k in range(4):
    a = math.pi / 4 + math.pi / 2 * k
    px, py = TX + 5.6 * math.cos(a), TY + 5.6 * math.sin(a)
    lathe(f'mtCornerPinnacle{k}', M['fbSpire'], [(0.7 * S, 0.0), (0.7 * S, 2.4 * S), (0.0, 5.5 * S)], (0.0, 0.0, 0.0), segs=4, matrix=Matrix.Translation(P(px, py, OZ)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
windows('mtWindowFrames', M['fbSpire'], [(x, y, z - 0.2 * S, w + 0.6 * S, h + 0.4 * S, f, s) for x, y, z, w, h, f, s in TWIN], depth=0.45 * S)
windows('mtWindows', M['fbDark'], TWIN, depth=0.55 * S)
windows('mtTracery', M['fbSpire'], TBAR, depth=0.6 * S)
lathe('mtGallery', M['fbSpire'], [(5.0 * S, 0.0), (5.0 * S, 1.2 * S)], (0.0, 0.0, 0.0), segs=8, matrix=Matrix.Translation(P(TX, TY, OZ + 6.5)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
SZ = OZ + 7.7
SH = 13.0
lathe('mtSpire', M['fbSpire'], [(4.0 * S, 0.0), (2.6 * S, SH * 0.4 * S), (1.2 * S, SH * 0.78 * S), (0.0, SH * S)], (0.0, 0.0, 0.0), segs=8, matrix=Matrix.Translation(P(TX, TY, SZ)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
bm = bmesh.new()
for k in range(8):
    a = math.pi / 8 + 2 * math.pi * k / 8
    for j in range(7):
        t = (j + 0.6) / 8.0
        rr = 4.0 * (1.0 - t) + 0.3
        q = P(TX + rr * math.cos(a) * 0.924, TY + rr * math.sin(a) * 0.924, SZ + SH * t)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(q) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.6 * S, 0.35 * S, 0.5 * S, 1)))
finish('mtCrockets', bm, M['fbSpire'], smooth_sides=False)
SL = []
for k in range(8):
    a = 2 * math.pi * k / 8
    for j, (t, hh) in enumerate(((0.12, 3.0), (0.42, 2.4))):
        rr = 4.0 - (4.0 - 2.6) * (t / 0.4) if t < 0.4 else 2.6 - (2.6 - 1.2) * ((t - 0.4) / 0.38)
        q = P(TX + rr * math.cos(a) * 0.9, TY + rr * math.sin(a) * 0.9, SZ + SH * t)
        SL.append((q.x, q.y, q.z, 0.6 * S, hh * S, (math.cos(a), math.sin(a)), 'pointed'))
windows('mtSpireOpenings', M['fbDark'], SL, depth=0.35 * S)
lathe('mtFinial', M['fbSpire'], [(0.3 * S, 0.0), (0.5 * S, 0.6 * S), (0.15 * S, 1.2 * S), (0.0, 2.6 * S)], P(TX, TY, SZ + SH - 0.2), segs=10, smooth=True)
bar('mtCross', M['fbSpire'], P(TX, TY, SZ + SH + 2.2), P(TX, TY, SZ + SH + 4.0), 0.18 * S)
bar('mtCrossArm', M['fbSpire'], P(TX - 0.6, TY, SZ + SH + 3.4), P(TX + 0.6, TY, SZ + SH + 3.4), 0.16 * S)

# ------------------------------------------------------------------ trees on the slope below, people on the walks and the square
TREES = []
for k in range(3000):
    x, y = rng.uniform(-42.0, 42.0), rng.uniform(-43.0, EDGE - 3.0)
    if rad(x, y) > RC - 4.0 or abs(x) < 7.5 or y > EDGE - 7.0:
        continue
    if any(math.hypot(x - tx, y - ty) < 4.8 for tx, ty in TREES):
        continue
    TREES.append((x, y))
    if len(TREES) >= 20:
        break
for k, (x, y) in enumerate(TREES):
    h = rng.uniform(5.0, 7.0)
    c = P(x, y, H(x * S, y * S) / S - 0.1)
    tree(f'slopeTree{k}', c.x, c.y, h=h * S, r=rng.uniform(2.2, 2.9) * S, mat=rng.choice(('leaf', 'leafDark')), z=c.z + 0.001)
HILLTREES = []
for k in range(4000):
    x, y = rng.uniform(-40.0, 40.0), rng.uniform(YB + 6.0, 40.0)
    if not (RC - 9.0 < rad(x, y) < RC - 2.5) or x < -30.0 and y < 10.0:
        continue
    if abs(x - CX) < NW + 4.0 and y < CY + NL + 3.0 or math.hypot(x - (CX - NW - 2.5), y - (CY + NL - 3.0)) < 9.0:
        continue
    if any(math.hypot(x - tx, y - ty) < 5.0 for tx, ty in HILLTREES):
        continue
    HILLTREES.append((x, y))
    if len(HILLTREES) >= 9:
        break
for k, (x, y) in enumerate(HILLTREES):
    c = P(x, y, TOP)
    tree(f'squareTree{k}', c.x, c.y, h=rng.uniform(6.0, 7.5) * S, r=rng.uniform(2.4, 3.0) * S, mat=rng.choice(('leaf', 'leafDark')), z=c.z)
SC = 1.75 * S / 0.075 * 1.5
k = 0
for t in range(900):
    zone = t % 3
    if zone == 0:
        x, y, z = rng.uniform(-36.0, 36.0), rng.uniform(EDGE + 1.4, YW - 0.6), ZL
    elif zone == 1:
        x, y, z = rng.uniform(-36.0, 36.0), rng.uniform(YW + 0.5, YB - 0.4), ZG + 0.35
    else:
        x, y, z = rng.uniform(-30.0, 30.0), rng.uniform(YB + 1.0, 30.0), TOP
        if abs(x - CX) < NW + 2.5 and y > CY - NL - NW - 1.0 or any(math.hypot(x - tx, y - ty) < 3.0 for tx, ty in HILLTREES):
            continue
    if rad(x, y) > RC - 3.0 or any(math.hypot(x - tx, y - ty) < r + 0.8 for tx, ty, r, a, b in TOWERS):
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0005)
    k += 1
    if k >= 24:
        break

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('fishermans-bastion')

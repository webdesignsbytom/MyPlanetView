# Grytviken, South Georgia, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the
# Norwegian whalers' church of 1913, white weatherboard on a concrete footing, its steep dark roof, Gothic windows
# set in their frames down both sides, corner boards and barge boards, the tower rising from its west gable with
# the porch and doors at its foot, the belfry with its louvres, the slender spire and its cross; the little
# chancel behind. Beyond it what is left of the whaling station: rusted oil tanks with their rivet bands and
# ladders, a long shed of corrugated iron with its broken windows. The old whale-catcher Petrel lies beached and
# listing by the shore, her harpoon gun on the bow, her wheelhouse, funnel and mast. Elephant seals sprawled on
# the shingle, king penguins standing in a crowd, visitors; King Edward Cove dark and cold in front, tussock and
# shingle on the shore, and snowy mountains behind, all inside the rim.
# The ground is one piece with the base (ground_tile): the cove runs out over the edge, matte there.
# Run: blender -b --factory-startup -P south-georgia.py -- south-georgia-1024.png 1024 south-georgia.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1904)
PL = Plan(0.026, origin=(0.0, 2.0))
S = PL.S
LAND = 1.2 * S

M['sgBoard'] = cavity(banded(material('sgBoard', '#f2efe8', 0.6, vary='#e7e3da', vary_scale=20, bump=0.1, bump_scale=300), 'Z', 0.314 / (0.22 * S), strength=0.45), 0.02, 0.5)
M['sgTrim'] = material('sgTrim', '#fbfaf6', 0.5)
M['sgRoof'] = cavity(banded(material('sgRoof', '#3b3d40', 0.7, vary='#34363a', vary_scale=20, bump=0.2, bump_scale=300), 'Z', 0.314 / (0.35 * S), strength=0.4), 0.02, 0.5)
M['sgFooting'] = material('sgFooting', '#a6a39c', 0.85, vary='#9a978f', vary_scale=20, bump=0.3, bump_scale=300)
M['sgRust'] = cavity(material('sgRust', '#8e4a2b', 0.9, vary='#6f3820', vary_scale=8, bump=0.5, bump_scale=1.0 / (0.1 * S)), 0.02, 0.4)
M['sgRust2'] = cavity(material('sgRust2', '#a05a33', 0.9, vary='#7c4325', vary_scale=8, bump=0.5, bump_scale=1.0 / (0.1 * S)), 0.02, 0.4)
M['sgCorr'] = cavity(banded(material('sgCorr', '#94553a', 0.85, vary='#7a4430', vary_scale=6, bump=0.3, bump_scale=300), 'X', 0.314 / (0.15 * S), strength=0.5), 0.02, 0.4)
M['sgHull'] = cavity(material('sgHull', '#5b3a2a', 0.85, vary='#7a4a30', vary_scale=6, bump=0.4, bump_scale=1.0 / (0.12 * S)), 0.02, 0.4)
M['sgUpper'] = cavity(material('sgUpper', '#c9bfae', 0.8, vary='#a88b6c', vary_scale=6, bump=0.3, bump_scale=300), 0.02, 0.4)
M['sgShingle'] = material('sgShingle', '#8d8a83', 0.9, vary='#7c7972', vary_scale=60, bump=0.5, bump_scale=500)
M['sgTussock'] = material('sgTussock', '#7f8a4b', 0.92, vary='#717d42', vary_scale=6, bump=0.2, bump_scale=300)
M['sgSeal'] = material('sgSeal', '#7d6f62', 0.6, vary='#6c5f53', vary_scale=30)
M['sgBlack'] = material('sgBlack', '#24272b', 0.5)
M['sgWhite'] = material('sgWhite', '#f4f2ec', 0.5)
M['sgOrange'] = material('sgOrange', '#e89a2c', 0.5)
M['sgWood'] = material('sgWood', '#6d5844', 0.8, vary='#5e4b39', vary_scale=40)


def cove(name):
    """The cove, its colour following the mesh's 'depth' attribute (0 at the shore, 1 far out)."""
    mat = material(name, '#2b5a72', 0.25, bump=0.05, bump_scale=70, coat=0.15)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'depth'
    sep = n.new('ShaderNodeSeparateColor')
    l.new(att.outputs['Color'], sep.inputs['Color'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    stops = ((0.0, '#7fa7a8'), (0.1, '#4f8590'), (0.35, '#336a7f'), (0.7, '#24546d'), (1.0, '#1d4760'))
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, col in stops[1:-1]:
        els.new(pos).color = lin(col)
    l.new(sep.outputs['Red'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['sgCove'] = cove('sgCove')


# ------------------------------------------------------------------ the plan, in metres (x along the shore, y from the cove inland)
def shore(X):
    return -22.0 + 3.0 * math.sin(X / 14.0 + 0.4) + 1.2 * math.sin(X / 5.0)


def sea_d(X, Y):
    return shore(X) - Y + 0.6 * mnoise.noise(Vector((X * 0.08, Y * 0.08, 3.0)))


def to_plan(x, y):
    return x / S + PL.ox, y / S + PL.oy


def H(x, y):
    X, Y = to_plan(x, y)
    s = sea_d(X, Y)
    return 0.0 if s > 0.0 else LAND * sst(0.0, 8.0, -s) + 0.004 * mnoise.noise(Vector((X * 0.05, Y * 0.05, 1.0)))


land = Land(base=H, grass=('#7f8a4b', '#87925a'))
mountain(land, (-0.62, 0.95), radius=0.5, height=0.7, seed=5, snowline=0.25)
mountain(land, (0.45, 1.0), radius=0.45, height=0.6, seed=9, snowline=0.3)
SEA, SHINGLE, TUSSOCK = land.mat(M['sgCove']), land.mat(M['sgShingle']), land.mat(M['sgTussock'])


def pick(z, nzv, x, y):
    for f in reversed(land.feats):
        i = f.pick(z, nzv, x, y)
        if i is not None:
            return i
    X, Y = to_plan(x, y)
    s = sea_d(X, Y)
    if s > 0.0:
        return SEA
    if s > -6.0 or (-6.0 < X < 34.0 and Y < 30.0 and mnoise.noise(Vector((X * 0.1, Y * 0.1, 7.0))) > 0.15):
        return SHINGLE
    return TUSSOCK


land.pick = pick
land.build(rings=340, segs=1100)
depth = land.ob.data.color_attributes.new('depth', 'FLOAT_COLOR', 'POINT')
for vert, c in zip(land.ob.data.vertices, depth.data):
    s = sea_d(*to_plan(vert.co.x, vert.co.y))
    c.color = (sst(0.0, 20.0, s) if s > 0.0 else 0.0, 0.0, 0.0, 1.0)


def gz(X, Y):
    return land.z(*PL.xy(X, Y)) / S


# ------------------------------------------------------------------ the church, built about its floor, then set on the ground
CX, CY = -9.0, 2.0                       # the nave's west front's middle; the nave runs north (+y)
NW, NL, EAVE, RIDGE = 4.6, 15.0, 5.6, 11.2
TW, TH, SPIRE = 2.4, 15.5, 25.0          # the tower's half width, its belfry's top, the spire's tip
FL = max(gz(CX + dx, CY + dy) for dx in (-NW, NW) for dy in (-3.0, NL + 4.0)) + 0.5
CB = set(bpy.data.objects)
K = Kit(PL)
X0, X1, Y0, Y1 = CX - NW, CX + NW, CY, CY + NL
K.box('footing', X0 - 0.2, Y0 - 0.2, X1 + 0.2, Y1 + 0.2, -3.0, 0.0)
K.box('board', X0, Y0, X1, Y1, 0.0, EAVE)
K.prism_y('board', Y0, Y1, [(X0, EAVE - 0.05), (X1, EAVE - 0.05), (CX, RIDGE - 0.3)])
K.prism_y('roof', Y0 - 0.5, Y1 + 0.5, [(X0 - 0.7, EAVE - 0.35), (X0 - 0.5, EAVE - 0.4), (CX, RIDGE - 0.15), (X1 + 0.5, EAVE - 0.4), (X1 + 0.7, EAVE - 0.35), (CX, RIDGE + 0.2)])
for yy in (Y0 - 0.5, Y1 + 0.38):                                     # the barge boards
    K.prism_y('trim', yy, yy + 0.12, [(X0 - 0.75, EAVE - 0.55), (X0 - 0.55, EAVE - 0.55), (CX, RIDGE - 0.05), (X1 + 0.55, EAVE - 0.55), (X1 + 0.75, EAVE - 0.55), (CX, RIDGE + 0.32)])
for xx, yy in ((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1)):              # the corner boards
    K.box('trim', xx - 0.14, yy - 0.14, xx + 0.14, yy + 0.14, 0.0, EAVE)
K.box('trim', X0 - 0.1, Y0, X0 + 0.02, Y1, EAVE - 0.45, EAVE - 0.05)  # the eaves boards
K.box('trim', X1 - 0.02, Y0, X1 + 0.1, Y1, EAVE - 0.45, EAVE - 0.05)
for k in range(4):                                                   # the Gothic windows down both sides
    yy = Y0 + 2.6 + (NL - 4.2) * k / 3
    for xx, nx in ((X0, -1.0), (X1, 1.0)):
        K.window(xx, yy, 1.6, 1.2, 2.8, nx, 0.0, shape='pointed', frame='trim', glass='glass', depth=0.45)
# the chancel behind
K.box('footing', CX - 2.8, Y1, CX + 2.8, Y1 + 4.2, -3.0, 0.0)
K.box('board', CX - 2.6, Y1, CX + 2.6, Y1 + 4.0, 0.0, 3.8)
K.prism_y('roof', Y1, Y1 + 4.5, [(CX - 3.2, 3.5), (CX + 3.2, 3.5), (CX, 6.6)])
K.prism_y('board', Y1, Y1 + 4.0, [(CX - 2.6, 3.75), (CX + 2.6, 3.75), (CX, 6.2)])
for xx, nx in ((CX - 2.6, -1.0), (CX + 2.6, 1.0)):
    K.window(xx, Y1 + 2.0, 1.4, 0.9, 1.8, nx, 0.0, shape='pointed', frame='trim', glass='glass', depth=0.4)
# the tower in the west gable: the porch at its foot, the belfry, the spire
TY0, TY1 = Y0 - 2.6, Y0 + 1.6
K.box('footing', CX - TW - 0.2, TY0 - 0.2, CX + TW + 0.2, TY1, -3.0, 0.0)
K.box('board', CX - TW, TY0, CX + TW, TY1, 0.0, TH)
for xx in (CX - TW, CX + TW):
    for yy in (TY0,):
        K.box('trim', xx - 0.14, yy - 0.14, xx + 0.14, yy + 0.14, 0.0, TH)
K.string_course('trim', [(CX - TW, TY0), (CX + TW, TY0), (CX + TW, TY1), (CX - TW, TY1)], RIDGE - 0.6, out=0.18, h=0.3)
K.cornice('trim', [(CX - TW, TY0), (CX + TW, TY0), (CX + TW, TY1), (CX - TW, TY1)], TH, out=0.4, h=0.6)
for nx, ny, x, y in ((0.0, -1.0, CX, TY0), (-1.0, 0.0, CX - TW, (TY0 + TY1) / 2), (1.0, 0.0, CX + TW, (TY0 + TY1) / 2)):
    K.opening('shade', x, y, TH - 3.6, 1.5, 2.6, nx, ny, 'pointed', 0.3)        # the belfry's openings, louvres in them
    K.relief('trim', x, y, nx, ny, -0.05, 0.3, [(u, TH - 3.8 + v) for u, v in Kit.arch_band(2.1, 3.0, 1.5, 2.65, 'pointed')])
    for j in range(5):
        z = TH - 3.4 + 0.42 * j
        K.relief('trim', x, y, nx, ny, 0.0, 0.32, [(-0.72, z), (0.72, z), (0.72, z + 0.1), (-0.72, z + 0.1)])
K.window(CX, TY0, 7.2, 1.0, 2.0, 0.0, -1.0, shape='pointed', frame='trim', glass='glass', depth=0.4)
K.opening('trim', CX, TY0, 10.6, 1.0, 1.0, 0.0, -1.0, 'round', 0.35)               # the clock's round
K.opening('shade', CX, TY0, 10.75, 0.7, 0.7, 0.0, -1.0, 'round', 0.4)
K.window(CX - 2.9, Y0, 3.0, 0.8, 1.6, 0.0, -1.0, shape='pointed', frame='trim', glass='glass', depth=0.4)   # the west front's windows by the tower
K.window(CX + 2.9, Y0, 3.0, 0.8, 1.6, 0.0, -1.0, shape='pointed', frame='trim', glass='glass', depth=0.4)
PY0 = TY0 - 2.2                                                      # the porch: its gable, its doors, its steps
K.box('board', CX - 1.5, PY0, CX + 1.5, TY0, 0.0, 3.0)
K.prism_x('roof', CX - 1.9, CX + 1.9, [(PY0 - 0.4, 2.8), (TY0, 2.8), (TY0, 4.3)]) if False else None

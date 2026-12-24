# The Euphrasian Basilica, Poreč, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres:
# the 6th-century episcopal complex from west to east on the shore of the Adriatic. The bell tower with its
# quoins, string courses, paired belfry windows round their colonnettes and its pyramid roof; the octagonal
# baptistery with its corner pilasters, cornice and tiled roof; the atrium, its outer walls round four
# porticoes of arches on marble columns with their lean-to roofs, the court with its well-head; the
# basilica, its west front over the atrium with the gold mosaics, their figures round three windows and in
# the gable, the nave with its clerestory and the arched frieze under its eaves, the aisles with their
# windows between pilaster strips and their lean-to roofs, the polygonal main apse with its tall windows and
# pilasters; walls of rough-coursed pale Istrian limestone under roofs of terracotta tiles. Round it the
# lawns and the paving, the stone riva along the shore and the rocks at its end, the sea pale over the
# shallows and deepening offshore, two boats at the quay, Poreč's umbrella pines in groups, holm oaks,
# tufts of grass and people.
# The ground is one piece with the base (ground_tile): the sea runs out over the edge, matte there.
# Run: blender -b --factory-startup -P euphrasian.py -- euphrasian-1024.png 1024 euphrasian.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
import hq
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(809)
PL = Plan(0.037, origin=(-4.6, 6.0))
S = PL.S
LAND = 0.016                    # the old town's ground above the sea
M['euStone'] = cavity(rubble('euStone', '#d9d0bf', '#a69c8a', 1.1, 0.42, S, rough=0.88, vary='#c9bfad', joint=0.07), 0.02, 0.45)
M['euTrim'] = cavity(material('euTrim', '#ebe5d8', 0.6, vary='#e0d9cb', vary_scale=14, bump=0.12, bump_scale=200), 0.02, 0.45)
M['euMarble'] = material('euMarble', '#eee9df', 0.4, vary='#e2dccf', vary_scale=30)
M['euRoof'] = cavity(banded(material('euRoof', '#b8683f', 0.72, vary='#a55a35', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.3 * S)), 'Z',
                            0.314 / (0.3 * S), strength=0.35), 0.02, 0.55)
M['euRidge'] = material('euRidge', '#a85e39', 0.7)
M['euGold'] = material('euGold', '#dcae3e', 0.3, vary='#c99a30', vary_scale=80, metallic=0.6)
M['euBlue'] = material('euBlue', '#3a5d95', 0.5)
M['euRed'] = material('euRed', '#9a3b2f', 0.5)
M['euWhiteRobe'] = material('euWhiteRobe', '#f1ede4', 0.5)
M['euPave'] = masonry('euPave', '#d8d0c1', '#b2aa9b', scale=1.0 / (1.2 * S), rough=0.8, vary='#cec6b6')
M['euRiva'] = masonry('euRiva', '#e2dccf', '#bdb5a6', scale=1.0 / (1.6 * S), rough=0.75, vary='#d8d1c3')
M['euQuay'] = cavity(material('euQuay', '#cfc7b6', 0.85, vary='#bfb7a6', vary_scale=40, bump=0.5, bump_scale=300), 0.01, 0.5)
M['euLawn'] = material('euLawn', '#7f9a4c', 0.92, vary='#738f45', vary_scale=6, bump=0.15, bump_scale=320)
M['euRock'] = cavity(material('euRock', '#d4cdbd', 0.85, vary='#c2baa8', vary_scale=20, bump=0.8, bump_scale=150), 0.02, 0.5)
M['euPine'] = material('euPine', '#3e5a2f', 0.85, vary='#365229', vary_scale=60, bump=0.6, bump_scale=200)
M['euPine2'] = material('euPine2', '#4a6635', 0.85, vary='#405c2e', vary_scale=60, bump=0.6, bump_scale=200)
M['euBark'] = material('euBark', '#6b5847', 0.9, vary='#5c4b3d', vary_scale=40, bump=0.6, bump_scale=200)
M['euHull'] = material('euHull', '#f0eee8', 0.55)
M['euHullBand'] = material('euHullBand', '#2f6aa8', 0.5)
M['euCabin'] = material('euCabin', '#8a6a4a', 0.6)


def sea(name):
    """The sea, its colour following the mesh's 'depth' attribute (0 at the shore, 1 far out)."""
    mat = material(name, '#2e7fae', 0.22, bump=0.05, bump_scale=70, coat=0.15)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'depth'
    sep = n.new('ShaderNodeSeparateColor')
    l.new(att.outputs['Color'], sep.inputs['Color'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    stops = ((0.0, '#a6dcd2'), (0.06, '#6cc4c3'), (0.2, '#3fa2bf'), (0.45, '#2c80b0'), (0.75, '#216497'), (1.0, '#1d5588'))
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, col in stops[1:-1]:
        els.new(pos).color = lin(col)
    l.new(sep.outputs['Red'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['euSea'] = sea('euSea')

# ------------------------------------------------------------------ the plan, in metres (x west to east, y south to north)
BX0, BX1, NW, AW, NH, AH = -6.0, 24.0, 5.0, 10.0, 15.0, 9.0          # the basilica
AX0, AX1, AY = -22.0, BX0, 9.0                                         # the atrium
CX0, CX1, CY = AX0 + 3.0, AX1 - 3.0, AY - 3.0                          # its court
BPC = (-27.5, 0.0)                                                     # the baptistery
TX0, TX1, TY0, TY1, TH = -38.6, -33.0, -2.8, 2.8, 26.0                 # the bell tower
APSE = [(BX1, -5.0)] + [(BX1 + 5.2 * math.cos(a), 5.2 * math.sin(a)) for a in (-math.pi / 2 + math.pi * k / 5 for k in range(1, 5))] + [(BX1, 5.0)]


def to_plan(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smax(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return max(a, b) + h * h * k * 0.25


def sea_d(X, Y):
    """How far out to sea a point is, in metres (negative on land): the north shore and the east."""
    north = Y - (21.0 + 2.0 * math.sin(X / 9.0 + 1.0) + 0.8 * math.sin(X / 3.3))
    east = X - (37.0 + 2.0 * math.sin(Y / 6.0))
    return smax(north, east, 4.0) + 0.4 * mnoise.noise(Vector((X * 0.2, Y * 0.2, 3.0)))


def box_d(X, Y, x0, y0, x1, y1):
    dx, dy = max(x0 - X, 0.0, X - x1), max(y0 - Y, 0.0, Y - y1)
    return math.hypot(dx, dy) if dx or dy else -min(X - x0, x1 - X, Y - y0, y1 - Y)


def complex_d(X, Y):
    """How far a point is from the complex's walls, in metres (negative inside)."""
    return min(box_d(X, Y, BX0, -AW, BX1, AW), math.hypot(X - BX1, Y) - 5.2, box_d(X, Y, AX0, -AY, AX1, AY),
               math.hypot(X - BPC[0], Y - BPC[1]) - 5.0, box_d(X, Y, TX0, TY0, TX1, TY1))


def H(x, y):
    s = sea_d(*to_plan(x, y))
    return 0.0 if s > 0.0 else LAND * sst(0.0, 0.6, -s)


SEA, QUAY, RIVA, PAVE, LAWN = range(5)


def pick(z, nzv, x, y):
    X, Y = to_plan(x, y)
    s = sea_d(X, Y)
    if s > 0.0:
        return SEA
    if s > -0.7:
        return QUAY
    if s > -4.8:
        return RIVA
    if complex_d(X, Y) < 2.6 or -15.0 < Y < -11.5:
        return PAVE
    return LAWN


land = Land(base=H)
land.mats = [M['euSea'], M['euQuay'], M['euRiva'], M['euPave'], M['euLawn']]
land.pick = pick
land.build(rings=360, segs=1200)
depth = land.ob.data.color_attributes.new('depth', 'FLOAT_COLOR', 'POINT')
for vert, c in zip(land.ob.data.vertices, depth.data):
    s = sea_d(*to_plan(vert.co.x, vert.co.y))
    c.color = (sst(0.0, 16.0, s) if s > 0.0 else 0.0, 0.0, 0.0, 1.0)

BUILDINGS = set(bpy.data.objects)
K = Kit(PL)


def polygon_roof(role, pts, apex, z):
    """A roof from a polygon's edge at z up to one apex."""
    bm, pl = K.bm(role), K.pl
    base = [bm.verts.new(pl.p(x, y, z)) for x, y in pts]
    tip = bm.verts.new(pl.p(*apex))
    for k in range(len(pts)):
        bm.faces.new((base[k], base[(k + 1) % len(pts)], tip))
    bm.faces.new(list(reversed(base)))


def ridge(name, p0, p1, r=0.2):
    tube(name, M['euRidge'], [tuple(PL.p(*p0)), tuple(PL.p(*p1))], r * S)


def hips(name, pts, apex, z, r=0.16):
    for k, (x, y) in enumerate(pts):
        ridge(f'{name}{k}', (x, y, z + 0.1), apex, r)


# ------------------------------------------------------------------ the basilica
K.box('stone', BX0, -NW, BX1, NW, -0.2, NH)
K.box('stone', BX0, -AW, BX1, -NW + 0.2, -0.2, AH)                                              # the aisles
K.box('stone', BX0, NW - 0.2, BX1, AW, -0.2, AH)
K.plinth('trim', [(BX0, -AW), (BX1, -AW), (BX1, AW), (BX0, AW)], h=0.8, out=0.25)
K.prism_x('roof', BX0 + 0.35, BX1 + 0.3, [(-NW - 0.5, NH - 0.2), (NW + 0.5, NH - 0.2), (0.0, 18.6)])
K.prism_x('stone', BX0, BX0 + 0.7, [(-NW, NH - 0.1), (NW, NH - 0.1), (0.0, 18.45)])                                # the west gable's wall
K.prism_x('trim', BX0 - 0.15, BX0 + 0.75, [(-NW - 0.2, NH - 0.15), (-NW + 0.25, NH - 0.15), (0.0, 18.3), (0.0, 18.75)])   # its coping
K.prism_x('trim', BX0 - 0.15, BX0 + 0.75, [(NW - 0.25, NH - 0.15), (NW + 0.2, NH - 0.15), (0.0, 18.75), (0.0, 18.3)])
K.prism_x('roof', BX0 - 0.3, BX1 + 0.3, [(-AW - 0.5, AH - 0.2), (-NW + 0.3, AH - 0.2), (-NW + 0.3, AH + 2.6)])
K.prism_x('roof', BX0 - 0.3, BX1 + 0.3, [(NW - 0.3, AH - 0.2), (AW + 0.5, AH - 0.2), (NW - 0.3, AH + 2.6)])
ridge('euNaveRidge', (BX0 + 0.35, 0.0, 18.6), (BX1 + 0.3, 0.0, 18.6))
for k in range(9):
    x = -3.0 + 3.0 * k
    K.window(x, -NW, 12.0, 1.1, 2.4, 0.0, -1.0, shape='round', frame='trim', glass='glass', depth=0.35)
    K.window(x, -AW, 4.4, 1.2, 2.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', depth=0.35)
K.pilasters(BX0, -AW, BX1, -AW, 10, 0.8, AH - 0.4, w=0.7, out=0.28, role='stone', capitals=False)          # pilaster strips between the bays
K.pilasters(BX0, -NW, BX1, -NW, 10, AH + 2.7, NH - 0.4, w=0.6, out=0.25, role='stone', capitals=False)
K.row('trim', BX0 + 0.5, -NW, BX1 - 0.5, -NW, 30, NH - 1.2, 0.55, 0.7, shape='round', depth=0.2)            # the arched frieze under the eaves
K.cornice('trim', [(BX0, -NW), (BX1, -NW), (BX1, NW), (BX0, NW)], NH, out=0.4, h=0.5)
K.cornice('trim', [(BX0, -AW), (BX1, -AW), (BX1, AW), (BX0, AW)], AH, out=0.35, h=0.45)
for yy in (-AW, AW):
    for xx in (BX0, BX1):
        K.box('trim', xx - 0.35, yy - 0.35, xx + 0.35, yy + 0.35, -0.2, AH - 0.3)                           # the corner quoins
# the west front over the atrium: its mosaics in their frames, the three windows, the figures
FRONT = BX0
K.relief('trim', FRONT, 0.0, -1.0, 0.0, -0.2, 0.12, [(-4.9, 9.6), (4.9, 9.6), (4.9, 15.0), (-4.9, 15.0)])
K.relief('gold', FRONT, 0.0, -1.0, 0.0, -0.2, 0.18, [(-4.5, 10.0), (4.5, 10.0), (4.5, 14.6), (-4.5, 14.6)])
K.relief('trim', FRONT, 0.0, -1.0, 0.0, -0.2, 0.12, [(-5.1, 14.9), (5.1, 14.9), (0.0, 18.3)])
K.relief('gold', FRONT, 0.0, -1.0, 0.0, -0.2, 0.18, [(-4.4, 15.25), (4.4, 15.25), (0.0, 17.85)])
for u in (-3.75, -2.55, 2.55, 3.75):                                                                 # the apostles
    K.relief('white', FRONT, 0.0, -1.0, 0.0, -0.2, 0.24, [(u - 0.38, 10.4), (u + 0.38, 10.4), (u + 0.38, 13.0), (u, 13.4), (u - 0.38, 13.0)])
    K.relief('blue' if u < 0 else 'red', FRONT, 0.0, -1.0, 0.0, -0.2, 0.28, [(u - 0.22, 10.4), (u + 0.22, 10.4), (u + 0.22, 12.5), (u - 0.22, 12.5)])
    K.relief('white', FRONT, 0.0, -1.0, 0.0, -0.2, 0.26, [(u - 0.2, 13.45), (u + 0.2, 13.45), (u + 0.2, 13.9), (u - 0.2, 13.9)])
K.relief('blue', FRONT, 0.0, -1.0, 0.0, -0.2, 0.24, [(-1.0, 15.5), (1.0, 15.5), (1.0, 16.9), (0.0, 17.4), (-1.0, 16.9)])     # Christ in the gable
K.relief('white', FRONT, 0.0, -1.0, 0.0, -0.2, 0.27, [(-0.5, 15.5), (0.5, 15.5), (0.5, 16.6), (-0.5, 16.6)])
for u in (-2.4, 2.4):
    K.relief('red', FRONT, 0.0, -1.0, 0.0, -0.2, 0.24, [(u - 0.4, 15.4), (u + 0.4, 15.4), (u + 0.3, 16.1), (u - 0.3, 16.1)])
for u in (-1.2, 0.0, 1.2):
    K.window(FRONT, u, 10.9, 0.8, 2.6, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=False, depth=0.4)
# the main apse, polygonal outside, with its pilasters at the corners, tall windows and cornice
K.solid('stone', APSE, -0.2, 12.0)
K.cornice('trim', APSE, 12.0, out=0.35, h=0.45)
K.band('trim', APSE, -0.2, 0.8, 0.25)
for (ax, ay), (bx, by) in zip(APSE[1:-2], APSE[2:-1]):
    length = math.hypot(bx - ax, by - ay)
    K.window((ax + bx) / 2, (ay + by) / 2, 4.6, 1.2, 3.4, (by - ay) / length, -(bx - ax) / length, shape='round', frame='trim', glass='glass', depth=0.35)
for x, y in APSE[1:-1]:
    a = math.atan2(y, x - BX1)
    K.relief('stone', x, y, math.cos(a), math.sin(a), -0.3, 0.3, [(-0.45, 0.8), (0.45, 0.8), (0.45, 11.5), (-0.45, 11.5)])
APSE_ROOF = [(BX1 + (x - BX1) * 1.07, y * 1.07) for x, y in APSE]
polygon_roof('roof', APSE_ROOF, (BX1, 0.0, 15.0), 11.9)
hips('euApseHip', APSE_ROOF[1:-1], (BX1, 0.0, 15.0), 11.9)

# ------------------------------------------------------------------ the atrium: its outer walls, the four porticoes round the court
for x0, y0, x1, y1 in ((AX0, -AY, AX1, -AY + 1.0), (AX0, AY - 1.0, AX1, AY), (AX0, -AY, AX0 + 1.0, AY)):
    K.box('stone', x0, y0, x1, y1, -0.2, 6.2)
K.band('trim', [(AX0, -AY), (AX1, -AY), (AX1, AY), (AX0, AY)], -0.2, 0.7, 0.2)
K.portal(AX0, 0.0, 0.0, 2.2, 3.8, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='shade', step=0.3)
for x in (-19.0, -14.0, -9.0):
    K.window(x, -AY, 3.6, 0.9, 1.6, 0.0, -1.0, shape='round', frame='trim', glass='dark', depth=0.3)
COL_H, SPRING = 2.9, 3.0
for (x0, y0), (x1, y1), n in (((CX0, -CY), (CX1, -CY), 4), ((CX1, CY), (CX0, CY), 4), ((CX0, CY), (CX0, -CY), 5), ((CX1, -CY), (CX1, CY), 5)):
    pts = [PL.xy(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n + 1)]
    arcade_path(f'euArcade{x0:.0f}{y0:.0f}', M['euTrim'], pts, 0.45 * S, PL.p(0, 0, SPRING).z, 1.75 * S, 1.0 * S, inward=True,
                closed_center=PL.xy((CX0 + CX1) / 2, 0.0))
    K.colonnade(x0, y0, x1, y1, n + 1, 0.0, COL_H, 0.24, M['euMarble'], cap_mat=M['euTrim'], name=f'euCol{x0:.0f}{y0:.0f}')
K.prism_x('roof', AX0 - 0.3, AX1, [(-AY - 0.3, 6.3), (-CY + 0.25, 4.8), (-AY - 0.3, 6.9)])
K.prism_x('roof', AX0 - 0.3, AX1, [(CY - 0.25, 4.8), (AY + 0.3, 6.3), (AY + 0.3, 6.9)])
K.prism_y('roof', -CY, CY, [(AX0 - 0.3, 6.3), (CX0 + 0.25, 4.8), (AX0 - 0.3, 6.9)])
K.prism_y('roof', -CY, CY, [(CX1 - 0.25, 4.8), (AX1, 6.3), (AX1, 6.9)])
lathe('euWellHead', M['euTrim'], [(r * S, z * S) for r, z in ((0.9, 0.0), (0.9, 0.9), (1.0, 1.0), (0.7, 1.05), (0.0, 1.05))], PL.p((CX0 + CX1) / 2, 0.0, -0.1), segs=16)

# ------------------------------------------------------------------ the baptistery and the bell tower
OCT = [(BPC[0] + 5.0 * math.cos(math.pi / 8 + k * math.pi / 4), BPC[1] + 5.0 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('stone', OCT, -0.2, 7.6)
K.band('trim', OCT, -0.2, 0.7, 0.2)
K.cornice('trim', OCT, 7.6, out=0.35, h=0.45)
for x, y in OCT:
    a = math.atan2(y - BPC[1], x - BPC[0])
    K.relief('stone', x, y, math.cos(a), math.sin(a), -0.3, 0.25, [(-0.4, 0.7), (0.4, 0.7), (0.4, 7.2), (-0.4, 7.2)])
OCT_ROOF = offset_outline(OCT, 0.4)
polygon_roof('roof', OCT_ROOF, (BPC[0], BPC[1], 11.0), 7.5)
hips('euBaptHip', OCT_ROOF, (BPC[0], BPC[1], 11.0), 7.5)
for k in range(8):
    a = (k + 1) * math.pi / 4
    K.window(BPC[0] + 4.62 * math.cos(a), BPC[1] + 4.62 * math.sin(a), 4.0, 0.8, 1.8, math.cos(a), math.sin(a), shape='round', frame='trim', glass='glass', depth=0.3)
TOWER = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
K.box('stone', TX0, TY0, TX1, TY1, -0.2, TH)
K.plinth('trim', TOWER, h=1.0, out=0.3)
for x, y in TOWER:
    for z in range(0, 25, 2):
        dz = 1.0 if (z // 2) % 2 else 0.6
        K.box('trim', x - 0.45, y - 0.45, x + 0.45, y + 0.45, z + 0.6, z + 0.6 + dz)                         # the quoins
for z in (7.0, 13.0, 19.0):
    K.string_course('trim', TOWER, z, out=0.25, h=0.35)
K.cornice('trim', TOWER, TH, out=0.45, h=0.6)
for mx, my, nx, ny in ((TCX, TY0, 0.0, -1.0), (TX0, TCY, -1.0, 0.0), (TX1, TCY, 1.0, 0.0), (TCX, TY1, 0.0, 1.0)):
    tx, ty = -ny, nx
    K.relief('trim', mx, my, nx, ny, -0.2, 0.18, [(-1.9, 20.0), (1.9, 20.0), (1.9, 24.6), (-1.9, 24.6)])
    for u in (-0.8, 0.8):
        K.opening('dark', mx + tx * u, my + ty * u, 20.4, 1.1, 3.4, nx, ny, 'round', 0.55)
    K.relief('marble', mx, my, nx, ny, -0.2, 0.32, [(-0.14, 20.4), (0.14, 20.4), (0.14, 23.2), (-0.14, 23.2)])     # the colonnette
    K.relief('trim', mx, my, nx, ny, -0.2, 0.36, [(-0.3, 23.2), (0.3, 23.2), (0.3, 23.5), (-0.3, 23.5)])
    K.opening('dark', mx, my, 14.6, 0.55, 1.8, nx, ny, 'round', 0.45)
    K.opening('dark', mx, my, 8.6, 0.45, 1.4, nx, ny, 'round', 0.45)
TOWER_ROOF = offset_outline(TOWER, 0.35)
polygon_roof('roof', TOWER_ROOF, (TCX, TCY, TH + 5.6), TH - 0.05)
hips('euTowerHip', TOWER_ROOF, (TCX, TCY, TH + 5.6), TH - 0.05)
cylinder('euTowerCross', M['iron'], 0.07 * S, 2.2 * S, PL.p(TCX, TCY, TH + 5.4), segs=6)
bar('euTowerCrossBar', M['iron'], PL.p(TCX - 0.55, TCY, TH + 6.9), PL.p(TCX + 0.55, TCY, TH + 6.9), 0.1 * S)
cylinder('euTowerBall', M['iron'], 0.2 * S, 0.3 * S, PL.p(TCX, TCY, TH + 5.45), segs=10)

K.build({'stone': M['euStone'], 'trim': M['euTrim'], 'marble': M['euMarble'], 'roof': M['euRoof'], 'gold': M['euGold'], 'blue': M['euBlue'],
         'red': M['euRed'], 'white': M['euWhiteRobe'], 'glass': M['window'], 'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door']})
LIFT = Matrix.Translation((0.0, 0.0, LAND))
for ob in bpy.data.objects:
    if ob not in BUILDINGS:
        ob.matrix_world = LIFT @ ob.matrix_world


# ------------------------------------------------------------------ the shore: rocks off the riva's end, two boats at the quay
def xy_of(X, Y):
    return PL.xy(X, Y)


blobs = []
for _ in range(20000):
    if len(blobs) >= 80:
        break
    X, Y = rng.uniform(5.0, 40.0), rng.uniform(5.0, 40.0)
    x, y = xy_of(X, Y)
    s = sea_d(X, Y)
    if not -0.6 < s < 1.6 or math.hypot(x, y) > 1.42 or X < 14.0 + 6.0 * mnoise.noise(Vector((Y * 0.1, 1.0, 1.0))):
        continue
    r = rng.uniform(0.4, 1.0) * S
    blobs.append(((x, y, G + max(0.0, land.z(x, y)) + 0.1 * r), r, rng.uniform(0.45, 0.7)))
blob_cloud('euRocks', M['euRock'], blobs)


def boat(name, X, Y, a, L=6.5):
    x, y = xy_of(X, Y)
    m = Matrix.Translation((x, y, G)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(S, 4)
    rings = []
    for j in range(9):
        u = -1.0 + 2.0 * j / 8
        w = 1.2 * (1.0 - max(0.0, u) ** 2.2) ** 0.5 * (1.0 - 0.2 * max(0.0, -u) ** 6) + 0.05
        rings.append([m @ Vector((u * L / 2, w * math.cos(t), 0.55 + 0.75 * math.sin(t) + 0.25 * max(0.0, u) ** 2)) for t in [math.pi + math.pi * k / 10 for k in range(11)]])
    loft(name, M['euHull'], rings)
    for s_ in (-1, 1):
        tube(name + f'Band{s_}', M['euHullBand'], [tuple(m @ Vector((u * L / 2, s_ * (1.2 * (1.0 - max(0.0, u) ** 2.2) ** 0.5 + 0.06), 0.45 + 0.25 * max(0.0, u) ** 2)))
                                                  for u in (-0.92, -0.5, 0.0, 0.5, 0.85)], 0.09 * S)
    box_m(name + 'Cabin', M['euCabin'], m @ Matrix.Translation((-0.4, 0.0, 1.0)), (1.6, 1.4, 0.9), bevel=0.002)


QX = -8.0
boat('euBoat1', QX, 21.0 + 2.0 * math.sin(QX / 9.0 + 1.0) + 2.6, 0.08)
boat('euBoat2', QX + 9.0, 21.0 + 2.0 * math.sin((QX + 9.0) / 9.0 + 1.0) + 2.4, -0.06, L=5.5)


# ------------------------------------------------------------------ Poreč's umbrella pines in groups, holm oaks, tufts of grass
def pine(name, X, Y, h, r, seed):
    pr = random.Random(seed)
    x, y = xy_of(X, Y)
    z0 = G + land.ground(x, y, 0.4 * S)
    a = pr.uniform(0, 2 * math.pi)
    lean = pr.uniform(0.08, 0.16) * h
    top = Vector((x + lean * math.cos(a) * S, y + lean * math.sin(a) * S, z0 + 0.78 * h * S))
    mid = Vector((x + 0.3 * lean * math.cos(a) * S, y + 0.3 * lean * math.sin(a) * S, z0 + 0.45 * h * S))
    tube(name + 'Trunk', M['euBark'], [(x, y, z0 - 0.004), tuple(mid), tuple(top)], 0.34 * S)
    crown = []
    for k in range(3):
        b = a + 2.1 * k + pr.uniform(-0.3, 0.3)
        end = top + Vector((0.45 * r * math.cos(b) * S, 0.45 * r * math.sin(b) * S, 0.1 * h * S))
        tube(name + f'Branch{k}', M['euBark'], [tuple(top), tuple(end)], 0.18 * S)
        crown.append((end + Vector((0, 0, 0.035 * h * S)), 0.55 * r * S, 0.42))
    for k in range(7):
        b = 2 * math.pi * k / 7 + pr.uniform(-0.2, 0.2)
        d = pr.uniform(0.45, 0.7) * r
        crown.append((top + Vector((d * math.cos(b) * S, d * math.sin(b) * S, (0.1 + pr.uniform(0.0, 0.06)) * h * S)), pr.uniform(0.42, 0.55) * r * S, pr.uniform(0.36, 0.46)))
    crown.append((top + Vector((0, 0, 0.17 * h * S)), 0.6 * r * S, 0.4))
    land.occupy(x, y, r * S)
    return crown


PINES = ((-31.0, 14.5, 13.0, 4.6), (-25.5, 17.0, 14.0, 5.0), (-19.0, 14.6, 12.5, 4.4), (-13.0, 16.8, 13.5, 4.8),
         (6.0, 14.6, 12.5, 4.4), (12.5, 16.8, 13.5, 4.8), (19.0, 14.8, 12.0, 4.2))
crowns = [[], []]
for k, (X, Y, h, r) in enumerate(PINES):
    crowns[k % 2] += pine(f'euPine{k}', X, Y, h, r, 30 + k)
blob_cloud('euPineCrowns', M['euPine'], crowns[0])
blob_cloud('euPineCrowns2', M['euPine2'], crowns[1])


def lawn(x, y):
    X, Y = to_plan(x, y)
    if sea_d(X, Y) > -5.5 or complex_d(X, Y) < 3.2 or -15.5 < Y < -11.0:
        return -1.0
    return 0.5


def keep_clear(x, y, r):
    X, Y = to_plan(x, y)
    return complex_d(X, Y) < 3.0 + r / S


for k, (X, Y, R) in enumerate(((26.0, -16.0, 7.0), (10.0, -25.0, 6.0), (-6.0, -27.0, 5.0), (-40.0, -9.0, 5.0), (30.0, 12.0, 4.0))):
    x, y = xy_of(X, Y)
    wood(land, lambda px, py, x=x, y=y, R=R: min(1.0 - math.hypot(px - x, py - y) / (R * S), lawn(px, py)), size=0.03, cap=14, seed=50 + k,
         gaps=0.1, edge=0.25, colours=('#3f5a33', '#4a6438', '#56703e'), avoid=keep_clear)
grass_drifts(land, lawn, size=0.02, cap=420, seed=61, colours=('#7a9141', '#8c9a4c', '#6b8a3b'), avoid=keep_clear)

# ------------------------------------------------------------------ people on the street, in the court, on the riva
SHIRTS = ('red', 'blue', 'yellow', 'green', 'white')
SPOTS = [(rng.uniform(-36.0, 30.0), rng.uniform(-14.5, -12.0)) for _ in range(14)]
SPOTS += [(rng.uniform(CX0 + 1.5, CX1 - 1.5), rng.uniform(-4.0, 4.0)) for _ in range(4)]
SPOTS += [(X, 21.0 + 2.0 * math.sin(X / 9.0 + 1.0) - rng.uniform(1.5, 3.5)) for X in [rng.uniform(-30.0, 10.0) for _ in range(6)]]
for k, (X, Y) in enumerate(SPOTS):
    x, y = xy_of(X, Y)
    if math.hypot(x, y) < 1.4 and sea_d(X, Y) < -1.0:
        person(f'euPerson{k}', x, y, rng.uniform(0, 6), SHIRTS[k % 5], z=G + land.z(x, y), scale=PL.people_scale())

TURN = Matrix.Rotation(math.radians(18.0), 4, 'Z')
for ob in bpy.data.objects:
    if ob not in BEFORE:
        ob.matrix_world = TURN @ ob.matrix_world
render('euphrasian')

# The Fagus Factory in the high-quality look (hq.py), laid out in metres: Walter Gropius's shoe-last
# factory at Alfeld; the main building's curtain walls of glass hung between the yellow brick piers and
# wrapping round its corner with no pillar, the dark spandrels at each floor and the thin steel frames,
# the yellow brick plinth and the band along its top, its door; the workshop hall behind with its rows
# of glazed roof lights; the tall warehouse with its few small windows; the boiler house and its tall
# brick chimney; the lawns and paths, the railway the factory faces, trees and people.
# Run: blender -b --factory-startup -P fagus-factory.py -- fagus-factory-1024.png 1024 fagus-factory.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1911)
M['fgBrick'] = cavity(ashlar('fgBrick', '#d9b45e', '#b3934c', '#cfa953', 0.8, 0.3, 0.031), 0.02, 0.35)
M['fgBrickDark'] = material('fgBrickDark', '#b89348', 0.82, vary='#aa8740', vary_scale=16, bump=0.12, bump_scale=260)
M['fgSteel'] = material('fgSteel', '#2b2f35', 0.45, metallic=0.5)
M['fgGlass'] = material('fgGlass', '#7fa2b8', 0.08, vary='#6d90a8', vary_scale=6, coat=0.6)
M['fgRoof'] = material('fgRoof', '#6f6a63', 0.85, vary='#66615a', vary_scale=20)
M['fgYard'] = masonry('fgYard', '#b9b2a6', '#9a9387', scale=160.0, vary='#b0a99d')
M['fgBallast'] = material('fgBallast', '#8c8378', 0.95, vary='#7c746a', vary_scale=60, bump=0.4, bump_scale=500)

PL = Plan(0.031, origin=(6.0, 6.0))
BEFORE = set(bpy.data.objects)
K = Kit(PL)
BRICK, DARKB, STEEL, GLASS, ROOF = (bmesh.new() for _ in range(5))
SMALL, DOORS = [], []

# ------------------------------------------------------------------ the main building: glass between brick piers, round the corner
MX0, MX1, MY1, MZ = -22.0, 18.0, 12.0, 13.0
PL.box(BRICK, MX0, 0.0, MX1, MY1, -0.2, MZ)                                            # the core behind the glass
PL.box(DARKB, MX0 - 0.15, -0.15, MX1 + 0.15, MY1 + 0.15, -0.2, 1.4)                    # the plinth
K.band('brick', [(MX0, 0.0), (MX1, 0.0), (MX1, MY1), (MX0, MY1)], 11.9, MZ + 0.3, 0.1)   # the band along the top
PL.box(ROOF, MX0 + 0.4, 0.4, MX1 - 0.4, MY1 - 0.4, MZ - 0.1, MZ + 0.15)              # the flat roof inside it
BAY, PIER = 4.3, 0.7
FLOORS = (1.4, 5.0, 8.6, 11.9)


def curtain(x0, y0, x1, y1, piers_at):
    """A glass curtain wall from (x0, y0) to (x1, y1), its brick piers at the given fractions."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    a = math.atan2(uy, ux)
    PL.turned_box(GLASS, (x0 + x1) / 2 + nx * 0.05, (y0 + y1) / 2 + ny * 0.05, length, 0.1, FLOORS[0], FLOORS[-1], a)
    for z in FLOORS[1:-1]:                                                                # the dark spandrel at each floor
        PL.turned_box(STEEL, (x0 + x1) / 2 + nx * 0.12, (y0 + y1) / 2 + ny * 0.12, length, 0.12, z - 0.75, z, a)
    for z in (3.2, 6.8, 10.3):
        PL.turned_box(STEEL, (x0 + x1) / 2 + nx * 0.14, (y0 + y1) / 2 + ny * 0.14, length, 0.08, z - 0.06, z + 0.06, a)
    n = int(length / 1.1)
    for k in range(1, n):
        u = length * k / n
        PL.turned_box(STEEL, x0 + ux * u + nx * 0.14, y0 + uy * u + ny * 0.14, 0.08, 0.08, FLOORS[0], FLOORS[-1], a)
    for t in piers_at:
        PL.turned_box(BRICK, x0 + ux * length * t + nx * 0.08, y0 + uy * length * t + ny * 0.08, PIER, 0.3, FLOORS[0], FLOORS[-1], a)


nbays = int((MX1 - MX0) / BAY)
curtain(MX0, 0.0, MX1, 0.0, [k / nbays for k in range(2, nbays + 1)])                   # the front, its west corner left open
curtain(MX0, MY1, MX0, 0.0, [k / 3 for k in range(0, 2)])                              # round the corner along the west end
PL.opening(DOORS, 12.0, 0.0, 0.0, 2.4, 3.4, 0.0, -1.0)
PL.box(DARKB, 10.4, -1.6, 13.6, 0.2, 3.4, 3.7)                                          # the canopy over the door, its rods and the clock over it
K.box('steel', 10.5, -1.55, 10.65, -1.4, 3.7, 5.4)
K.box('steel', 13.35, -1.55, 13.5, -1.4, 3.7, 5.4)
FACE_SOUTH = Matrix.Rotation(math.pi / 2, 4, 'X')                                         # a disc's axis turned to face -y
cylinder('clockFace', M['white'], 0.75 * PL.S, 0.15 * PL.S, (0, 0, 0), segs=24, matrix=Matrix.Translation(PL.p(12.0, -0.12, 4.6)) @ FACE_SOUTH)
annulus('clockRim', M['fgSteel'], 0.85 * PL.S, 0.75 * PL.S, 0.0, 0.2 * PL.S, segs=24, matrix=Matrix.Translation(PL.p(12.0, -0.12, 4.6)) @ FACE_SOUTH)
bar('clockHand0', M['fgSteel'], PL.p(12.0, -0.3, 4.6), PL.p(12.0, -0.3, 5.2), 0.06 * PL.S)
bar('clockHand1', M['fgSteel'], PL.p(12.0, -0.3, 4.6), PL.p(12.4, -0.3, 4.6), 0.06 * PL.S)
for x in (MX0 + 0.4, MX1 - 0.4):                                                       # the downpipes
    K.box('steel', x - 0.1, MY1 + 0.05, x + 0.1, MY1 + 0.25, 0.0, MZ + 0.2)
for x in (-14.0, -4.0, 6.0):                                                            # the roof's vents
    K.box('steel', x - 0.5, 5.0, x + 0.5, 6.0, MZ, MZ + 1.2)
    K.box('steel', x - 0.7, 4.8, x + 0.7, 6.2, MZ + 1.2, MZ + 1.4)

# ------------------------------------------------------------------ the workshop hall, its roof lights
WX0, WX1, WY0, WY1, WZ = -24.0, 16.0, 15.0, 34.0, 9.0
PL.box(BRICK, WX0, WY0, WX1, WY1, -0.2, WZ)
PL.box(DARKB, WX0 - 0.15, WY0 - 0.15, WX1 + 0.15, WY1 + 0.15, -0.2, 1.2)
K.band('brick', [(WX0, WY0), (WX1, WY0), (WX1, WY1), (WX0, WY1)], WZ - 0.6, WZ + 0.3, 0.2)
K.box('roof', WX0 + 0.3, WY0 + 0.3, WX1 - 0.3, WY1 - 0.3, WZ - 0.1, WZ + 0.1)
PL.row(SMALL, WX0, WY0, WX1, WY0, 7, 2.4, 3.6, 4.4, 0.0, -1.0)
PL.row(SMALL, WX0, WY0, WX0, WY1, 4, 2.4, 3.6, 4.4, -1.0, 0.0)
for k in range(4):                                                                     # the roof lights, glazed on their north slopes
    y0 = WY0 + 1.0 + 4.3 * k
    PL.prism_x(ROOF, WX0 + 1.0, WX1 - 1.0, [(y0, WZ), (y0 + 3.0, WZ), (y0 + 3.0, WZ + 2.4)])
    PL.prism_x(GLASS, WX0 + 1.0, WX1 - 1.0, [(y0 + 3.0, WZ), (y0 + 3.9, WZ), (y0 + 3.0, WZ + 2.4)])
    for x in (WX0 + 6.0, WX0 + 20.0, WX0 + 34.0):                                       # its ventilators
        lathe(f'vent{k}{x:.0f}', M['fgSteel'], [(0.5 * PL.S, 0.0), (0.5 * PL.S, 1.6 * PL.S), (0.8 * PL.S, 1.6 * PL.S), (0.0, 2.3 * PL.S)], PL.p(x, y0 + 1.5, WZ + 1.2), segs=10)

# ------------------------------------------------------------------ the warehouse, the boiler house and its chimney
HX0, HX1, HY0, HY1, HZ = 26.0, 38.0, 14.0, 34.0, 19.0
PL.box(BRICK, HX0, HY0, HX1, HY1, -0.2, HZ)
PL.box(DARKB, HX0 - 0.15, HY0 - 0.15, HX1 + 0.15, HY1 + 0.15, -0.2, 1.2)
K.band('darkb', [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)], HZ - 0.8, HZ + 0.3, 0.2)
K.box('roof', HX0 + 0.3, HY0 + 0.3, HX1 - 0.3, HY1 - 0.3, HZ - 0.1, HZ + 0.1)
for z in (3.0, 7.5, 12.0):
    PL.row(SMALL, HX0, HY0, HX1, HY0, 3, z, 1.2, 1.6, 0.0, -1.0)
    PL.row(SMALL, HX0, HY0, HX0, HY1, 4, z, 1.2, 1.6, -1.0, 0.0)
BX0, BX1, BY0, BY1 = 24.0, 34.0, -4.0, 9.0
PL.box(BRICK, BX0, BY0, BX1, BY1, -0.2, 8.0)
PL.box(DARKB, BX0 - 0.15, BY0 - 0.15, BX1 + 0.15, BY1 + 0.15, -0.2, 1.2)
K.band('brick', [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)], 7.4, 8.5, 0.2)
K.box('roof', BX0 + 0.3, BY0 + 0.3, BX1 - 0.3, BY1 - 0.3, 7.9, 8.1)
PL.row(SMALL, BX0, BY0, BX1, BY0, 3, 2.4, 2.2, 3.6, 0.0, -1.0)
PL.row(SMALL, BX0, BY0, BX0, BY1, 3, 2.4, 2.2, 3.6, -1.0, 0.0)
lathe('chimney', M['fgBrick'], [(2.0 * PL.S, 0.0), (1.9 * PL.S, 2.0 * PL.S), (1.3 * PL.S, 40.0 * PL.S), (1.55 * PL.S, 40.0 * PL.S), (1.55 * PL.S, 41.6 * PL.S),
                                (1.15 * PL.S, 41.6 * PL.S), (1.15 * PL.S, 41.3 * PL.S)], PL.p(30.0, 2.0, 8.0), segs=24)
lathe('chimneyBand', M['fgBrickDark'], [(1.95 * PL.S, 0.0), (1.95 * PL.S, 1.2 * PL.S), (0.0, 1.2 * PL.S)], PL.p(30.0, 2.0, 8.0), segs=24)
for z in (20.0, 33.0, 46.5):                                                            # the chimney's dark bands, and the pale band its letters run down
    lathe(f'chimneyRing{z:.0f}', M['fgBrickDark'], [(1.75 * PL.S, 0.0), (1.75 * PL.S, 0.6 * PL.S), (0.0, 0.6 * PL.S)], PL.p(30.0, 2.0, z), segs=24)
K.box('white', 29.4, 0.15, 30.6, 0.4, 21.5, 32.0)

# ------------------------------------------------------------------ the yard, paths, the railway, trees and people
slab('yard', M['fgYard'], [PL.xy(x, y) for x, y in ((MX0 - 4.0, MY1), (WX1 + 2.0, MY1), (WX1 + 2.0, -6.0), (BX1 + 4.0, -6.0), (BX1 + 4.0, WY0),
                                                     (MX0 - 4.0, WY0))], G - 0.003, G)
slab('path', M['fgYard'], [PL.xy(x, y) for x, y in ((10.6, -16.0), (13.4, -16.0), (13.4, -4.0), (10.6, -4.0))], G - 0.003, G)
slab('frontPath', M['fgYard'], [PL.xy(x, y) for x, y in ((MX0 - 2.0, -4.0), (WX1 + 2.0, -4.0), (WX1 + 2.0, -1.0), (MX0 - 2.0, -1.0))], G - 0.003, G)
K.railway(-80.0, -24.0, 80.0, -24.0, M['fgBallast'])
as_ground(bpy.data.objects['ballast'])                                                 # the rim rises to the ballast at the edge: the railway cut on one line there
for ob in (bpy.data.objects['ballast'], bpy.data.objects['yard'], bpy.data.objects['path'], bpy.data.objects['frontPath']):
    bm = bmesh.new()                                                                    # their clipped tops in even triangles: thin slivers left pinholes showing the lawn
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    bm.to_mesh(ob.data)
    bm.free()
for x, y in ((-6.0, -5.0), (8.0, -5.0), (22.0, -7.0), (-20.0, -5.0)):
    K.lamp(x, y, 4.6)
for x, y in ((0.0, -6.2), (-12.0, -6.2)):                                                # benches along the front path
    K.box('wood', x - 1.0, y - 0.25, x + 1.0, y + 0.25, 0.42, 0.52)
    K.box('wood', x - 1.0, y + 0.18, x + 1.0, y + 0.28, 0.52, 1.0)
    for dx in (-0.85, 0.85):
        K.box('steel', x + dx - 0.06, y - 0.2, x + dx + 0.06, y + 0.2, 0.0, 0.42)
for x, y in ((-34.0, -8.0), (-32.0, 22.0), (40.0, -10.0), (-4.0, 42.0), (14.0, 42.0)):
    if PL.r(x, y) < PL.reach - 5.0:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=12.0 * PL.S, r=4.2 * PL.S, mat=rng.choice(('leaf', 'leafDark')))
SC = PL.people_scale()
for k, (x, y) in enumerate(((11.5, -10.0), (12.6, -5.0), (-4.0, -2.4), (2.0, -2.6), (-14.0, -2.2), (20.0, 13.4))):
    person(f'worker{k}', *PL.xy(x, y), rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC)

for bm, name, mat in ((BRICK, 'brick', 'fgBrick'), (DARKB, 'brickBands', 'fgBrickDark'), (STEEL, 'steel', 'fgSteel'), (GLASS, 'glass', 'fgGlass'),
                      (ROOF, 'roofs', 'fgRoof')):
    finish(name, bm, M[mat], smooth_sides=False)
glazed('windows', SMALL, M['fgSteel'], glass=M['fgGlass'], depth=0.25 * PL.S)
glazed('doors', DOORS, M['fgSteel'], glass=M['door'], depth=0.4 * PL.S)
K.build({'brick': M['fgBrick'], 'darkb': M['fgBrickDark'], 'roof': M['fgRoof'], 'steel': M['fgSteel'], 'white': M['white'], 'sleeper': M['wood'], 'rail': M['steel'], 'iron': M['iron'], 'lampGlass': M['white'], 'wood': M['wood']})

R = Matrix.Rotation(math.radians(15.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('fagus-factory')

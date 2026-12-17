# The Rietveld Schröder House in the high-quality look (hq.py), laid out in metres: Gerrit Rietveld's
# De Stijl house in Utrecht, a play of white and grey planes sliding past each other and past its
# corners; the windows in black frames, the corner window on the upper floor with no post at its
# corner, the balcony on its yellow post with its white parapet and red beam, the blue post, the black
# lines, the thin flat roof plate overhanging; the plain brick terrace it ends, its houses' tiled roofs
# and white window frames, its chimney and gutter, the little gardens, hedges and paths, a bicycle by
# the door, the street with its lamp and letterbox, and people.
# Run: blender -b --factory-startup -P rietveld-schroder.py -- rietveld-schroder-1024.png 1024 rietveld-schroder.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1924)
M['rsWhite'] = material('rsWhite', '#f4f3ee', 0.65, vary='#ecebe5', vary_scale=14)
M['rsGreyLight'] = material('rsGreyLight', '#cdcdc9', 0.65)
M['rsGrey'] = material('rsGrey', '#8f9295', 0.6)
M['rsBlack'] = material('rsBlack', '#1d1d1f', 0.45)
M['rsRed'] = material('rsRed', '#c8302a', 0.45)
M['rsYellow'] = material('rsYellow', '#efc11a', 0.45)
M['rsBlue'] = material('rsBlue', '#2a4ea3', 0.45)
M['rsGlass'] = material('rsGlass', '#6f8ea3', 0.06, vary='#5f7f96', vary_scale=6, coat=0.7)
M['rsBrick'] = cavity(ashlar('rsBrick', '#8b4a34', '#6a3826', '#7e4230', 0.5, 0.22, 0.1), 0.02, 0.4)
M['rsTile'] = banded(material('rsTile', '#5d4439', 0.7, vary='#523c32', vary_scale=12), 'Z', 120.0, strength=0.3)
M['rsRoad'] = material('rsRoad', '#5e6064', 0.85, vary='#56585c', vary_scale=40)
M['rsPave'] = masonry('rsPave', '#b7b0a6', '#99928a', scale=260.0, vary='#aea79d')

PL = Plan(0.1, origin=(6.0, 2.0))
BEFORE = set(bpy.data.objects)
K = Kit(PL)
WHITE, LIGHT, GREY, BLACK, RED, YELLOW, BLUE, GLASS, BRICK = (bmesh.new() for _ in range(9))
DOORS = []

# ------------------------------------------------------------------ the house: planes sliding past each other
PL.box(WHITE, 0.3, 0.6, 8.7, 7.2, -0.2, 2.95)                                             # the ground floor's core
PL.box(LIGHT, 0.0, 1.5, 9.0, 7.5, 2.95, 5.9)                                              # the upper floor's core
PL.box(WHITE, -0.6, 0.0, 9.3, 8.2, 5.9, 6.15)                                             # the roof plate
PL.box(GREY, 8.7, 0.0, 9.0, 4.0, -0.2, 2.95)                                              # planes standing past the corners
PL.box(WHITE, 5.8, 0.3, 8.8, 0.6, -0.2, 2.6)
PL.box(GREY, -0.3, 4.6, 0.3, 7.6, 2.95, 5.9)
PL.box(WHITE, 0.0, 7.5, 6.0, 7.8, -0.2, 6.0)
PL.box(GREY, 3.2, 1.2, 9.4, 1.5, 3.1, 5.9)                                                # the upper floor's south plane

# the windows in black frames
PL.box(GLASS, 0.6, 0.55, 5.6, 0.65, 0.2, 2.6)                                             # the ground floor's south windows
for x in (0.6, 2.2, 3.9, 5.6):
    PL.box(BLACK, x - 0.07, 0.5, x + 0.07, 0.7, 0.2, 2.6)
PL.box(BLACK, 0.6, 0.5, 5.6, 0.7, 2.55, 2.68)
PL.box(BLACK, 0.6, 0.5, 5.6, 0.7, 0.14, 0.24)
PL.box(GLASS, 0.25, 0.8, 0.35, 4.4, 0.2, 2.6)                                             # and its west windows
PL.box(BLACK, 0.2, 0.8, 0.4, 4.4, 1.75, 1.85)
PL.box(GLASS, -0.05, 1.3, 0.05, 4.5, 3.2, 5.6)                                            # the corner window: no post at its corner
PL.box(GLASS, -0.05, 1.25, 3.2, 1.35, 3.2, 5.6)
for x0, y0, x1, y1 in ((-0.1, 1.2, 3.2, 1.25), (-0.12, 1.25, 0.0, 4.5)):
    PL.box(BLACK, x0, y0, x1, y1, 3.15, 3.25)
    PL.box(BLACK, x0, y0, x1, y1, 5.55, 5.65)
    PL.box(BLACK, x0, y0, x1, y1, 4.35, 4.42)
PL.box(BLACK, 3.15, 1.15, 3.3, 1.45, 3.15, 5.65)
PL.box(BLACK, -0.12, 4.45, 0.02, 4.6, 3.15, 5.65)
PL.box(GLASS, 3.3, 1.1, 7.0, 1.2, 3.4, 5.4)                                               # the upper floor's south windows, behind the balcony
for x in (3.3, 5.1, 7.0):
    PL.box(BLACK, x - 0.06, 1.05, x + 0.06, 1.25, 3.4, 5.4)
PL.box(BLACK, 3.3, 1.05, 7.0, 1.25, 5.35, 5.45)
PL.box(BLACK, 6.6, 0.15, 7.6, 0.32, 0.0, 2.3)                                             # the door

# the balcony, its posts and beams
PL.box(WHITE, 3.0, -1.4, 8.2, 1.3, 2.95, 3.15)
PL.box(WHITE, 3.0, -1.45, 8.2, -1.3, 3.15, 3.95)
PL.box(RED, 2.8, -1.6, 8.4, -1.42, 3.95, 4.12)
PL.box(BLACK, 2.95, -1.6, 3.1, 1.2, 3.15, 3.95)
PL.box(YELLOW, 7.6, -1.25, 7.8, -1.05, -0.2, 2.95)
PL.box(BLUE, -0.6, 0.05, -0.4, 0.25, 2.95, 5.9)
PL.box(RED, -0.9, -0.2, 3.0, 0.05, 2.85, 3.0)
PL.box(BLACK, 8.6, -0.2, 9.6, 0.0, 2.6, 2.75)
PL.box(GREY, 9.0, 0.0, 9.6, 1.2, 5.85, 6.1)

# ------------------------------------------------------------------ the brick terrace the house ends
TILE = bmesh.new()
TX0, TX1 = 9.3, 15.3
PL.box(BRICK, TX0, 1.0, TX1, 9.5, -0.2, 6.0)
PL.prism_x(TILE, TX0 - 0.1, TX1, [(0.6, 5.9), (9.9, 5.9), (5.25, 8.6)])
PL.prism_x(BRICK, TX0, TX0 + 0.3, [(1.0, 5.9), (9.5, 5.9), (5.25, 8.2)])                 # its gable end over the house's roof
PL.opening(DOORS, TX0 + 1.4, 1.0, 0.0, 1.1, 2.3, 0.0, -1.0)
K.window(TX0 + 4.0, 1.0, 0.7, 2.2, 1.8, 0.0, -1.0, frame='frame', glass='glass', depth=0.2)
K.window(TX0 + 1.6, 1.0, 3.6, 1.4, 1.6, 0.0, -1.0, frame='frame', glass='glass', depth=0.2)
K.window(TX0 + 4.2, 1.0, 3.6, 1.4, 1.6, 0.0, -1.0, frame='frame', glass='glass', depth=0.2)
K.chimney(TX1 - 1.2, 6.5, 7.6, 2.4, w=0.8, role='brick', cap='frame')
tube('gutter', M['rsGrey'], [PL.p(TX0, 0.55, 5.95), PL.p(TX1, 0.55, 5.95)], 0.1 * PL.S)
K.box('grey', TX1 - 0.25, 0.45, TX1 - 0.1, 0.6, 0.0, 5.95)

# ------------------------------------------------------------------ the gardens, hedges, the street, people
slab('pavement', M['rsPave'], [PL.xy(x, y) for x, y in ((-40.0, -8.4), (40.0, -8.4), (40.0, -5.0), (-40.0, -5.0))], G - 0.003, G, margin=0.005)
slab('street', M['rsRoad'], [PL.xy(x, y) for x, y in ((-40.0, -40.0), (40.0, -40.0), (40.0, -8.4), (-40.0, -8.4))], G - 0.003, G, margin=0.005)
slab('path', M['rsPave'], [PL.xy(x, y) for x, y in ((6.4, -5.0), (7.8, -5.0), (7.8, 0.3), (6.4, 0.3))], G - 0.0025, G + 0.0004)
slab('sideStreet', M['rsPave'], [PL.xy(x, y) for x, y in ((-7.0, -5.0), (-4.8, -5.0), (-4.8, 40.0), (-7.0, 40.0))], G - 0.0025, G + 0.0004, margin=0.005)
HEDGES = [((-4.6, -4.6), (6.2, -4.6)), ((8.0, -4.6), (21.5, -4.6)), ((-4.6, -4.6), (-4.6, 12.0))]
blob_cloud('hedges', M['leafDark'], [(PL.p(xa + (xb - xa) * t / 14, ya + (yb - ya) * t / 14, 0.55), 0.55 * PL.S, 0.8) for (xa, ya), (xb, yb) in HEDGES
                                     for t in range(15) if PL.r(xa + (xb - xa) * t / 14, ya + (yb - ya) * t / 14) < PL.reach - 1.0])
for x, y in ((12.0, 12.5), (4.0, 12.0)):
    if PL.r(x, y) < PL.reach - 4.0:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=8.0 * PL.S, r=2.8 * PL.S, mat='leaf')
BKX, BKY = 8.6, -3.6                                                                    # a bicycle by the door
for dx in (-0.55, 0.55):
    annulus(f'wheel{dx:.1f}', M['rsBlack'], 0.35 * PL.S, 0.3 * PL.S, -0.03 * PL.S, 0.03 * PL.S, segs=20,
            matrix=Matrix.Translation(PL.p(BKX + dx, BKY, 0.35)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
for (xa, za), (xb, zb) in (((-0.55, 0.35), (0.0, 0.35)), ((0.0, 0.35), (0.45, 0.75)), ((-0.55, 0.35), (-0.1, 0.75)), ((-0.1, 0.75), (0.45, 0.75)),
                           ((0.45, 0.75), (0.55, 0.35)), ((-0.1, 0.75), (-0.15, 0.9)), ((0.45, 0.75), (0.5, 0.95))):
    bar(f'frame{xa:.2f}{za:.2f}{xb:.2f}', M['rsRed'], PL.p(BKX + xa, BKY, za), PL.p(BKX + xb, BKY, zb), 0.04 * PL.S)
K.lamp(-3.0, -6.0, 4.6)
K.box('frame', 2.0, -4.9, 2.4, -4.7, 0.0, 1.1)                                             # the letterbox by the path
K.box('black', 1.95, -4.95, 2.45, -4.65, 1.1, 1.45)
SC = PL.people_scale(1.2)
for k, (x, y) in enumerate(((2.0, -6.5), (10.0, -7.0), (5.5, -2.0))):
    person(f'visitor{k}', *PL.xy(x, y), rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC)

for bm, name, mat in ((WHITE, 'white', 'rsWhite'), (LIGHT, 'lightGrey', 'rsGreyLight'), (GREY, 'grey', 'rsGrey'), (BLACK, 'black', 'rsBlack'),
                      (RED, 'red', 'rsRed'), (YELLOW, 'yellow', 'rsYellow'), (BLUE, 'blue', 'rsBlue'), (GLASS, 'glass', 'rsGlass'),
                      (BRICK, 'brick', 'rsBrick'), (TILE, 'tiles', 'rsTile')):
    finish(name, bm, M[mat], smooth_sides=False)
glazed('doors', DOORS, M['white'], glass=M['door'], depth=0.25 * PL.S)
K.build({'frame': M['white'], 'glass': M['rsGlass'], 'brick': M['rsBrick'], 'grey': M['rsGrey'], 'black': M['rsBlack'], 'iron': M['iron'],
         'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('rietveld-schroder')

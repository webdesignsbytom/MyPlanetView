# The Palau de la Música Catalana in the high-quality look (hq.py), laid out in metres, its corner
# turned to the camera: Domènech i Montaner's red-brick concert hall on its corner of two narrow streets;
# on the main front the two great entrance arches, the first-floor loggia behind its paired columns
# clad in trencadís mosaic, the great mosaic panel over it under the stone cornice and the parapet's
# pinnacles; on the side front tall windows between more mosaic columns; on the corner the round
# tower with its mosaic dome and lantern; the streets, pavements and people. (The busts over the
# loggia and the sculpture group on the corner are left out.)
# Run: blender -b --factory-startup -P palau-de-la-musica.py -- palau-de-la-musica-1024.png 1024 palau-de-la-musica.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2315)
M['pmBrick'] = material('palauBrick', '#a6452f', 0.82, vary='#93392a', vary_scale=60, bump=0.4, bump_scale=420)
M['pmStone'] = material('palauStone', '#e4dccb', 0.7, vary='#d9d0bd', vary_scale=30, bump=0.2, bump_scale=200)
M['pmMosaic'] = mosaic('palauMosaic', ((0.24, '#d8a43a'), (0.22, '#3f8a5a'), (0.18, '#c85a3a'), (0.2, '#e8d8a0'), (0.16, '#4a6fa8')), scale=55.0)
M['pmPanel'] = mosaic('palauPanel', ((0.3, '#e9c46a'), (0.2, '#e0a24a'), (0.2, '#5b8fb0'), (0.15, '#b04a3a'), (0.15, '#f2e6c4')), scale=45.0)
M['pmDome'] = mosaic('palauDome', ((0.45, '#d9a52e'), (0.35, '#2f7a5c'), (0.2, '#c9b878')), scale=60.0)
M['pmRoof'] = material('palauRoof', '#8f8a82', 0.85, vary='#857f77', vary_scale=30, bump=0.2, bump_scale=200)
M['pmPavement'] = material('palauPavement', '#aeb0a8', 0.85, vary='#a2a49b', vary_scale=40, bump=0.2, bump_scale=220)
M['pmRoad'] = material('palauRoad', '#56585d', 0.8, vary='#4d4f54', vary_scale=40, bump=0.1, bump_scale=300)
M['pmDark'] = material('palauDark', '#2a2220', 0.8)
bpy.data.objects['turf'].data.materials[0] = M['pmPavement']

S = 0.045               # metres to the tile's units
XO, YO = -16.0, -14.0   # the building's middle on the tile's
Z0 = G + 0.004
RC = (PLINTH_R - 0.006) / S
BX, BY = 34.0, 30.0     # the building: from the corner (0, 0) along the main front (u) and the side front (v)
GF, FF, TOP = 7.5, 15.0, 22.0


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y):
    q = P(x, y, 0.0)
    return (q.x, q.y)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def column(bm, x, y, z0, z1, r):
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=r * S, radius2=r * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)))


def opening(lst, x, y, z0, w, h, normal, shape='rect'):
    q = P(x, y, z0)
    lst.append((q.x, q.y, q.z, w * S, h * S, normal, shape))


bk, sn, mo, pn, rf, tr, gl = (bmesh.new() for _ in range(7))
GLASS, DARK = [], []
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the streets: pavements on the tile, two roads meeting at the corner
for x0, x1, y0, y1 in ((-40.0, 60.0, -11.0, -2.6), (-11.0, -2.6, -40.0, 60.0)):
    slab(f'road{x0:.0f}', M['pmRoad'], [Q(x0, y0), Q(x1, y0), Q(x1, y1), Q(x0, y1)], G - 0.002, G + 0.001, margin=0.03)
for k in range(6):                                                    # the zebra crossings
    for x0, x1, y0, y1 in ((-2.0 + 1.3 * k - 9.0, -2.0 + 1.3 * k - 8.3, -10.6, -3.0), (-10.6, -3.0, -11.0 + 1.3 * k + 9.0, -11.0 + 1.3 * k + 9.7)):
        slab(f'zebra{k}_{x0:.0f}', M['white'], [Q(x0, y0), Q(x1, y0), Q(x1, y1), Q(x0, y1)], G + 0.0005, G + 0.0016, margin=0.03)

# ------------------------------------------------------------------ the brick body: ground floor, the loggia's floor, the upper storey
mbox(bk, 0.0, BX, 0.0, BY, -0.2, GF)
mbox(bk, 0.0, BX, 2.4, BY, GF - 0.05, FF + 0.05)                     # the first floor, set back behind the loggia
mbox(bk, 0.0, 2.0, 0.0, 2.4, GF - 0.05, FF + 0.05)                   # the loggia's end piers
mbox(bk, BX - 2.0, BX, 0.0, 2.4, GF - 0.05, FF + 0.05)
mbox(bk, 0.0, BX, 0.0, BY, FF, TOP)
mbox(sn, -0.15, BX + 0.15, -0.15, BY + 0.15, -0.2, 0.8)               # the stone plinth
for z0, z1, d in ((GF - 0.4, GF, 0.35), (FF - 0.1, FF + 0.5, 0.3), (TOP, TOP + 0.8, 0.6)):   # the stone string courses and cornice
    mbox(sn, -d, BX + d, -d, BY + d, z0, z1)
for x0, x1, y0, y1 in ((-0.3, BX + 0.3, -0.3, 0.4), (-0.3, BX + 0.3, BY - 0.4, BY + 0.3), (-0.3, 0.4, 0.4, BY - 0.4), (BX - 0.4, BX + 0.3, 0.4, BY - 0.4)):
    mbox(bk, x0, x1, y0, y1, TOP + 0.8, TOP + 2.0)                    # the parapet
mbox(rf, 0.35, BX - 0.35, 0.35, BY - 0.35, TOP + 0.7, TOP + 1.0)        # the roof terraces
add_prism(tr, [tr.verts.new(P(x, y, TOP + 0.95)) for x, y in ((7.0, 6.5), (BX - 2.5, 6.5), (BX - 2.5, BY - 2.5), (7.0, BY - 2.5))],
          [tr.verts.new(P(x, y, TOP + 4.6)) for x, y in ((12.0, 11.5), (BX - 7.5, 11.5), (BX - 7.5, BY - 7.5), (12.0, BY - 7.5))])   # the hall's roof
mbox(gl, 12.5, BX - 8.0, 12.0, BY - 8.0, TOP + 4.5, TOP + 5.6)         # and its skylight
PIN = []
for i in range(12):
    PIN.append((1.2 + (BX - 2.4) * i / 11, -0.3))
for i in range(1, 10):
    PIN.append((-0.3, 1.2 + (BY - 2.4) * i / 9))
for x, y in PIN:                                                      # its pinnacles
    q = P(x, y, TOP + 2.0)
    lathe(f'pinnacle{x:.0f}_{y:.0f}', M['pmStone'], [(r * S, h * S) for r, h in ((0.35, 0.0), (0.35, 0.5), (0.22, 0.7), (0.3, 1.0), (0.08, 1.9), (0.0, 2.1))], q, segs=12)

# ------------------------------------------------------------------ the main front: the two great arches, the loggia's columns and windows, the mosaic panel
for u in (6.0, 12.6):
    opening(DARK, u, 0.0, 0.8, 5.2, 6.3, (0, -1), 'arch')
    for s in (-1, 1):                                                 # the arches' stone frames
        mbox(sn, u + s * 2.9 - 0.3, u + s * 2.9 + 0.3, -0.25, 0.1, 0.8, 4.6)
for u in (17.5, 21.5, 25.5, 29.5):
    opening(DARK if u == 21.5 else GLASS, u, 0.0, 0.8, 2.2, 4.2, (0, -1), 'arch')
mbox(sn, 2.0, BX - 2.0, -0.05, 0.35, GF, GF + 0.95)                  # the loggia's balustrade
for i in range(8):
    uc = 4.0 + (BX - 8.0) * i / 7
    for s in (-1, 1):
        x = uc + s * 0.5
        mbox(sn, x - 0.45, x + 0.45, 0.25, 1.15, GF + 0.95, GF + 1.4)
        column(mo, x, 0.7, GF + 1.4, FF - 1.4, 0.36)
        lathe(f'capital{i}{s}', M['pmStone'], [(r * S, h * S) for r, h in ((0.36, 0.0), (0.5, 0.35), (0.72, 0.9), (0.72, 1.0))], P(x, 0.7, FF - 1.4), segs=20)
    mbox(sn, uc - 1.25, uc + 1.25, 0.0, 1.4, FF - 0.4, FF - 0.1)
    if i < 7:
        opening(GLASS, uc + (BX - 8.0) / 14, 2.4, GF + 0.9, 2.4, 5.3, (0, -1), 'arch')
mbox(pn, 4.5, BX - 4.5, -0.15, 0.2, FF + 1.2, TOP - 1.4)              # the great mosaic panel
mbox(sn, 4.1, BX - 4.1, -0.25, 0.25, FF + 0.9, FF + 1.2)
mbox(sn, 4.1, BX - 4.1, -0.25, 0.25, TOP - 1.4, TOP - 1.1)

# ------------------------------------------------------------------ the side front: tall windows between mosaic columns
for v in (6.0, 11.0, 16.0, 21.0, 26.0):
    opening(GLASS, 0.0, v, 1.2, 2.2, 4.4, (-1, 0), 'arch')
    opening(GLASS, 0.0, v, GF + 0.9, 2.4, 5.4, (-1, 0), 'arch')
    opening(GLASS, 0.0, v, FF + 1.6, 1.8, 3.4, (-1, 0), 'rect')
for v in (8.5, 13.5, 18.5, 23.5):
    column(mo, -0.25, v, GF + 0.6, FF - 0.9, 0.4)
    lathe(f'sideCapital{v:.0f}', M['pmStone'], [(r * S, h * S) for r, h in ((0.4, 0.0), (0.55, 0.3), (0.75, 0.8), (0.75, 0.9))], P(-0.25, v, FF - 0.9), segs=20)
mbox(pn, -0.15, 0.2, 5.0, BY - 2.0, TOP - 2.6, TOP - 1.2)            # a mosaic frieze up there
for u in (6.0, 12.0, 18.0, 24.0, 30.0):                               # the back fronts' windows
    for z0 in (1.2, GF + 1.2, FF + 1.6):
        opening(GLASS, u, BY, z0, 1.8, 3.6, (0, 1), 'rect')

# ------------------------------------------------------------------ the corner tower and its mosaic dome
TC = (2.2, 2.2)
TR = 3.0
lathe('tower', M['pmBrick'], [(TR * S, 0.0), (TR * S, (TOP + 4.0 - GF) * S)], P(TC[0], TC[1], GF), segs=48)
lathe('towerBands', M['pmStone'], [((TR + 0.25) * S, 0.0), ((TR + 0.25) * S, 0.6 * S)], P(TC[0], TC[1], FF - 0.1), segs=48)
lathe('towerCornice', M['pmStone'], [((TR + 0.1) * S, 0.0), ((TR + 0.55) * S, 0.5 * S), ((TR + 0.55) * S, 0.9 * S), ((TR - 0.1) * S, 0.9 * S)], P(TC[0], TC[1], TOP + 4.0), segs=48)
for deg in (193.0, 238.0, 283.0):                                    # the tower's windows, on its outer side
    a = math.radians(deg)
    for z0, h in ((FF + 1.0, 4.0), (TOP + 0.6, 2.6)):
        opening(GLASS, TC[0] + TR * math.cos(a), TC[1] + TR * math.sin(a), z0, 1.2, h, (math.cos(a), math.sin(a)), 'arch')
lathe('dome', M['pmDome'], [(r * S, h * S) for r, h in ((2.9, 0.0), (2.85, 0.6), (2.55, 1.6), (2.0, 2.5), (1.2, 3.2), (0.6, 3.5))], P(TC[0], TC[1], TOP + 4.9), segs=48, smooth=True)
lathe('lantern', M['pmStone'], [(r * S, h * S) for r, h in ((0.65, 0.0), (0.65, 1.2), (0.85, 1.4), (0.5, 1.9), (0.12, 2.8), (0.0, 3.3))], P(TC[0], TC[1], TOP + 8.3), segs=24)

finish('brick', bk, M['pmBrick'], smooth_sides=False)
finish('stone', sn, M['pmStone'], smooth_sides=False)
finish('mosaic', mo, M['pmMosaic'], smooth_sides=True)
finish('roofTerrace', rf, M['pmRoof'], smooth_sides=False)
finish('mosaicPanels', pn, M['pmPanel'], smooth_sides=False)
finish('hallRoof', tr, M['terracotta'], smooth_sides=False)
finish('skylight', gl, M['glass'], smooth_sides=False)
windows('glass', M['window'], GLASS, depth=0.3 * S)
windows('doorways', M['pmDark'], DARK, depth=0.4 * S)

# ------------------------------------------------------------------ people on the pavements
for i, (u, v, rot, shirt) in enumerate(((4.0, -1.4, 0.2, 'red'), (9.5, -1.6, 3.4, 'yellow'), (14.0, -1.2, 1.6, 'white'), (22.0, -1.8, 4.4, 'blue'),
                                        (-1.6, 9.0, 1.0, 'green'), (-1.4, 18.0, 5.0, 'denim'), (6.0, -14.5, 2.2, 'red'), (-14.0, 4.0, 0.8, 'yellow'))):
    q = P(u, v, 0.0)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('palau-de-la-musica')

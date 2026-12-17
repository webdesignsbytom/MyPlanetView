# The Palace of Mafra in the high-quality look (hq.py, parts.py), laid out in metres (its front drawn
# about 20 m shorter, to fit): the long pale limestone front of the baroque palace-convent, its three
# storeys of windows in their frames with sills, cornices and pediments, the iron balconies of the main
# floor, the pilasters with their capitals between the bays, the plinth and the great cornice, the
# terracotta roofs with dormers and chimneys; the basilica in the middle, its portico of six columns
# under the entablature and balustrade over the steps, the upper front with its pilasters, window and
# pediment under a cross, the two bell towers stage on stage with their cornices, framed belfry arches,
# clock faces and ribbed cupolas with lanterns, and the dome on its windowed drum with its ribs and
# lantern; the corner pavilions under their bulbous dark roofs with lanterns; the ranges round the
# courtyards behind and the rear range, the park's trees beyond, and the paved square in front with its
# lamps, road and people. The statues of the portico are sculpture and are left out.
# Run: blender -b --factory-startup -P mafra.py -- mafra-1024.png 1024 mafra.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1717)
PL = Plan(0.0135, origin=(0.0, 18.0))
S = PL.S
M['mfSquare'] = masonry('mfSquare', '#d6d0c4', '#b3ab9d', scale=260.0, vary='#cdc6b9')
bpy.data.objects['turf'].data.materials[0] = M['mfSquare']
M['mfWall'] = cavity(ashlar('mfWall', '#efe7d4', '#cfc4ab', '#e6dcc6', 1.6, 0.7, S), 0.02, 0.3)
M['mfStone'] = material('mfStone', '#cbbd9c', 0.62, vary='#bdae8c', vary_scale=12, bump=0.1, bump_scale=200)
M['mfTile'] = banded(material('mfTile', '#b4604a', 0.7, vary='#a5543f', vary_scale=12), 'Z', 90.0, strength=0.3)
M['mfSlate'] = banded(material('mfSlate', '#55595f', 0.5, vary='#4a4e54', vary_scale=14), 'Z', 70.0, strength=0.25)
M['mfRoad'] = material('mfRoad', '#5e6064', 0.85, vary='#56585c', vary_scale=40)
M['mfLawn'] = material('mfLawn', '#6aae45', 0.85, vary='#79bb52', vary_scale=10, bump=0.2, bump_scale=300)
M['mfBand'] = masonry('mfBand', '#b9b2a4', '#9a9285', scale=260.0, vary='#b0a99b')
BEFORE = set(bpy.data.objects)
K = Kit(PL)
SQ2 = math.sqrt(2.0)


def square_lathe(name, mat, profile, cx, cy, z0):
    """A square solid of revolution (its half-widths up the profile), its sides along x and y."""
    return lathe(name, mat, [(a * SQ2 * S, z * S) for a, z in profile], (0.0, 0.0, 0.0), segs=4,
                 matrix=Matrix.Translation(PL.p(cx, cy, z0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))


def range_(x0, x1, y0, y1, h, bays=0):
    """A range of the palace: walls, plinth, cornice and a tiled roof with dormers and chimneys; with
    `bays` its front at y0 gets pilasters and three storeys of framed windows."""
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.solid('wall', outline, -0.2, h - 0.9)
    K.plinth('stone', outline, h=1.4, out=0.35)
    K.string_course('stone', outline, 7.6, out=0.25, h=0.4)
    K.cornice('stone', outline, h, out=0.9, h=1.2)
    K.hip('tile', x0, y0, x1, y1, h - 0.05, 5.0, over=0.7)
    for k in range(int((x1 - x0) / 14.0)):
        K.chimney(x0 + 7.0 + 14.0 * k, (y0 + y1) / 2 + 3.0, h + 2.0, 3.2, w=1.2, role='wall', cap='stone')
    if not bays:
        return
    K.pilasters(x0, y0, x1, y0, bays, 1.4, h - 1.2, w=1.1, out=0.4, role='stone')
    for k in range(bays):
        xm = x0 + (x1 - x0) * (k + 0.5) / bays
        for dx in (-2.1, 2.1):
            x = xm + dx
            K.window(x, y0, 3.0, 1.5, 2.4, 0.0, -1.0, frame='stone', hood='cornice')
            K.window(x, y0, 9.0, 1.5, 3.0, 0.0, -1.0, frame='stone', hood='pediment' if k % 2 else 'cornice')
            K.balcony(x, y0, 8.8, 2.4, 0.0, -1.0, depth=0.8, slab='stone', rail='iron')
            K.window(x, y0, 15.6, 1.4, 2.2, 0.0, -1.0, frame='stone')
        K.dormer(xm, y0 + 1.6, h + 0.3, 1.4, 1.8, 0.0, -1.0, wall='wall', roof='tile', glass='glass', out=1.2)


# ------------------------------------------------------------------ the front ranges and the corner pavilions
HW, PX = 106.0, 84.0
for s in (-1, 1):
    xa, xb = sorted((s * 25.0, s * PX))
    range_(xa, xb, 0.0, 22.0, 24.0, bays=6)
    xa, xb = sorted((s * PX, s * HW))
    PAV = [(xa, -4.0), (xb, -4.0), (xb, 26.0), (xa, 26.0)]
    K.solid('wall', PAV, -0.2, 29.0)
    K.plinth('stone', PAV, h=1.4, out=0.35)
    K.string_course('stone', PAV, 7.6, out=0.25, h=0.4)
    K.string_course('stone', PAV, 19.8, out=0.25, h=0.4)
    K.cornice('stone', PAV, 30.0, out=1.0, h=1.4)
    K.pilasters(xa, -4.0, xb, -4.0, 3, 1.4, 28.6, w=1.6, out=0.5, role='stone')
    side = xa if s < 0 else xb
    K.pilasters(side, 26.0 if s < 0 else -4.0, side, -4.0 if s < 0 else 26.0, 3, 1.4, 28.6, w=1.6, out=0.5, role='stone')
    for dx in (-7.3, 0.0, 7.3):
        cx = (xa + xb) / 2 + dx
        K.window(cx, -4.0, 3.0, 1.6, 2.6, 0.0, -1.0, frame='stone', hood='cornice')
        K.window(cx, -4.0, 9.0, 1.6, 3.2, 0.0, -1.0, frame='stone', hood='pediment')
        K.balcony(cx, -4.0, 8.8, 2.6, 0.0, -1.0, depth=0.8, slab='stone', rail='iron')
        K.window(cx, -4.0, 15.4, 1.5, 2.6, 0.0, -1.0, frame='stone', hood='cornice')
        K.window(cx, -4.0, 21.8, 1.4, 2.4, 0.0, -1.0, frame='stone')
    for k in range(4):
        y = -4.0 + 30.0 * (k + 0.5) / 4
        for z in (3.0, 9.0, 15.4, 21.8):
            K.window(side, y, z, 1.5, 2.6, float(s), 0.0, frame='stone')
    pcx = (xa + xb) / 2
    square_lathe(f'pavilionRoof{s}', M['mfSlate'], ((12.0, 0.0), (12.4, 1.5), (11.0, 4.5), (8.0, 8.5), (5.5, 10.5), (3.2, 12.0), (2.6, 13.0)), pcx, 11.0, 30.0)
    square_lathe(f'pavilionLantern{s}', M['mfStone'], ((2.2, 0.0), (2.2, 3.5), (2.6, 3.5), (2.6, 4.0)), pcx, 11.0, 43.0)
    square_lathe(f'pavilionCap{s}', M['mfSlate'], ((2.4, 0.0), (1.2, 2.2), (0.25, 4.4), (0.0, 4.6)), pcx, 11.0, 47.0)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
        K.opening('dark', pcx + 2.2 * nx, 11.0 + 2.2 * ny, 43.6, 1.0, 2.2, nx, ny, 'round', 0.2)
        K.dormer(pcx + 9.0 * nx, 11.0 + 9.0 * ny, 32.0, 1.6, 2.2, nx, ny, wall='stone', roof='slate', glass='glass', out=1.6)
    K.spire(pcx, 11.0, 51.4, 0.3, 1.4, M['gold'], sides=6, finial='ball', name=f'pavilionFinial{s}')
    # the ranges round the courtyards behind
    xa, xb = sorted((s * 86.0, s * 98.0))
    range_(xa, xb, 26.0, 60.0, 22.0)
    xa, xb = sorted((s * 34.0, s * 44.0))
    range_(xa, xb, 22.0, 60.0, 22.0)
    xa, xb = sorted((s * 44.0, s * 86.0))
    slab(f'court{s}', M['mfLawn'], [PL.xy(x, y) for x, y in ((xa, 22.5), (xb, 22.5), (xb, 60.0), (xa, 60.0))], G - 0.003, G)
range_(-86.0, 86.0, 60.0, 76.0, 22.0)

# ------------------------------------------------------------------ the basilica: towers, portico, front, nave and dome
for s in (-1, 1):
    cx = s * 19.0
    for z0, z1, half in ((-0.2, 24.0, 6.0), (24.0, 40.0, 5.6), (40.0, 52.0, 5.6)):
        TW = [(cx - half, -7.0), (cx + half, -7.0), (cx + half, 5.0), (cx - half, 5.0)]
        K.solid('stone2', TW, z0, z1)
        K.cornice('stone', TW, z1 + 0.8, out=0.7, h=1.0)
        K.pilasters(cx - half, -7.0, cx + half, -7.0, 1, max(z0, 1.4), z1 - 0.2, w=1.1, out=0.4, role='stone')
        sx = cx + s * half                                                                       # the outer side, its pilasters facing out
        K.pilasters(sx, -7.0 if s > 0 else 5.0, sx, 5.0 if s > 0 else -7.0, 1, max(z0, 1.4), z1 - 0.2, w=1.1, out=0.4, role='stone')
    K.plinth('stone', [(cx - 6.0, -7.0), (cx + 6.0, -7.0), (cx + 6.0, 5.0), (cx - 6.0, 5.0)], h=1.4, out=0.35)
    for z, hh in ((5.0, 3.6), (14.0, 4.0)):
        K.window(cx, -7.0, z, 1.8, hh, 0.0, -1.0, frame='stone', hood='pediment')
    for nx, ny, px, py in ((0.0, -1.0, cx, -7.0), (float(s), 0.0, cx + s * 5.6, -1.0)):           # the clock faces, then the belfry's framed arches
        rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
        cylinder(f'clock{s}{nx:.0f}', M['white'], 2.0 * S, 0.4 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(PL.p(px, py, 31.0)) @ rot)
        annulus(f'clockRim{s}{nx:.0f}', M['gold'], 2.3 * S, 2.0 * S, 0.0, 0.5 * S, segs=32, matrix=Matrix.Translation(PL.p(px, py, 31.0)) @ rot)
        for a, ln in ((math.pi / 2, 1.5), (0.4, 1.1)):
            tip = PL.p(px + nx * 0.5 - ny * math.cos(a) * ln, py + ny * 0.5 + nx * math.cos(a) * ln, 31.0 + math.sin(a) * ln)
            bar(f'hand{s}{nx:.0f}{a:.1f}', M['iron'], PL.p(px + nx * 0.5, py + ny * 0.5, 31.0), tip, 0.18 * S)
        K.opening('stone', px, py, 41.4, 4.4, 8.6, nx, ny, 'round', 0.5)
        K.opening('dark', px, py, 41.8, 3.4, 7.8, nx, ny, 'round', 0.7)
    K.dome(cx, -1.0, 52.8, 5.0, 5.8, M['mfStone'], ribs=8, rib_mat=M['mfWall'], lantern_mat=M['mfStone'], finial='ball', name=f'towerCupola{s}')

FRONT = [(-13.0, -6.0), (13.0, -6.0), (13.0, 44.0), (-13.0, 44.0)]                                # the front and the nave
K.solid('wall', FRONT, -0.2, 32.6)
K.cornice('stone', FRONT, 34.0, out=0.8, h=1.4)
K.pilasters(-13.0, -6.0, 13.0, -6.0, 4, 17.0, 32.4, w=1.0, out=0.4, role='stone')
K.pediment(-13.0, -6.0, 13.0, -6.0, 34.0, 6.0, out=0.9, role='stone', fill='wall')
K.spire(0.0, -6.6, 40.6, 0.3, 1.0, M['gold'], sides=6, finial='cross', name='frontCross')
K.prism_y('tile', -5.6, 44.0, [(-13.8, 33.9), (13.8, 33.9), (0.0, 40.0)])
K.window(0.0, -6.0, 20.0, 4.0, 7.0, 0.0, -1.0, shape='round', frame='stone', hood='pediment')
for x in (-7.5, 7.5):
    K.window(x, -6.0, 21.0, 1.8, 4.0, 0.0, -1.0, frame='stone', hood='cornice')
K.box('stone', -11.5, -13.0, 11.5, -6.0, -0.2, 2.2)                                                # the portico's floor, columns, entablature and balustrade
K.colonnade(-9.5, -11.8, 9.5, -11.8, 6, 2.2, 11.0, 0.75, M['mfStone'], name='portico')
PORT = [(-11.8, -13.0), (11.8, -13.0), (11.8, -6.0), (-11.8, -6.0)]
K.solid('stone', PORT, 13.2, 14.6)
K.cornice('stone', PORT, 15.4, out=0.5, h=0.8)
K.parapet([(-11.6, -12.8), (11.6, -12.8)], 15.4, h=1.2, spacing=0.9, role='stone')
for k in range(5):
    K.portal(-8.0 + 4.0 * k, -6.0, 2.2, 2.0 if k != 2 else 2.8, 5.4 if k != 2 else 7.4, 0.0, -1.0, orders=2, shape='round', frame='stone', inner='wall',
             step=0.4)
for k in range(9):                                                                                 # the steps up from the square
    K.box('stone', -12.5 - 0.6 * (9 - k), -13.0 - 1.0 * (9 - k), 12.5 + 0.6 * (9 - k), -12.6, -0.2, 0.25 * (k + 1))
K.dome(0.0, 30.0, 33.5, 9.0, 11.6, M['mfStone'], ribs=12, rib_mat=M['mfWall'], drum=15.0, drum_mat=M['mfWall'], cornice_mat=M['mfStone'], drum_windows=8,
       frame='stone', glass='glass', lantern_mat=M['mfStone'], finial='cross', name='dome')

# ------------------------------------------------------------------ the square, its road and lamps, the park's trees and people
for k in range(4):                                                                                 # bands of darker stone across the square
    y = -20.0 - 9.0 * k
    slab(f'band{k}', M['mfBand'], [PL.xy(x, yy) for x, yy in ((-70.0, y - 0.8), (70.0, y - 0.8), (70.0, y + 0.8), (-70.0, y + 0.8))], G - 0.002, G + 0.0004, margin=0.006)
K.road(-140.0, -60.0, 140.0, -60.0, 12.0, M['mfRoad'])
for x in (-60.0, -40.0, -20.0, 20.0, 40.0, 60.0):
    K.lamp(x, -50.0, 5.0)
for x, y in ((-60.0, 92.0), (-42.0, 96.0), (-24.0, 99.0), (-6.0, 100.0), (12.0, 99.0), (30.0, 97.0), (48.0, 93.0), (64.0, 88.0), (-74.0, 86.0), (78.0, 82.0)):
    if PL.r(x, y) < PL.reach - 12.0:
        tree(f'park{x:.0f}{y:.0f}', *PL.xy(x, y), h=14.0 * S * 1.6, r=7.0 * S * 1.4, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-60.0, 60.0), rng.uniform(-48.0, -16.0)) for _ in range(28)], PL.people_scale(2.2), seed=1717)

K.build({'wall': M['mfWall'], 'stone': M['mfStone'], 'stone2': M['mfWall'], 'tile': M['mfTile'], 'slate': M['mfSlate'], 'glass': M['window'],
         'door': M['door'], 'dark': M['shadow'], 'iron': M['iron'], 'white': M['white'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-6.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('mafra')

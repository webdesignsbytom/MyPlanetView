# The Residence of the Bukovinian and Dalmatian Metropolitans at Chernivtsi in the high-quality look
# (hq.py, parts.py), laid out in metres: Josef Hlávka's palace of 1864 to 1882 in red brick with cream
# stone dressings and roofs of glazed tiles in patterns; round the garden court, the Metropolitans'
# residence at the back, its centre raised under a crow-stepped gable between octagonal turrets over a
# triple-arched entrance and a rose window, its end pavilions under hipped roofs; on the east the
# seminary church of the Three Holy Hierarchs, its front between two towers with spires, its dome on a
# drum; on the west the seminary; arched windows paired between lesenes, arched friezes under every
# eave; the railings and gate on the street, the court's lawns and trees, people.
# Run: blender -b --factory-startup -P chernivtsi.py -- chernivtsi-1024.png 1024 chernivtsi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(434)
PL = Plan(0.0345, origin=(0.0, 2.0))
S = PL.S
M['chBrick'] = cavity(ashlar('chBrick', '#b5533a', '#9c4733', '#ab4d36', 0.25, 0.09, S), 0.02, 0.45)
M['chTrim'] = cavity(material('chTrim', '#e3d5b4', 0.7, vary='#d8c9a6', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.45)
M['chRecess'] = material('chRecess', '#94402f', 0.9)
M['chTiles'] = banded(striped('chTiles', ('#2f6b4d', '#2f6b4d', '#c9a64a', '#8b3a2b', '#c9a64a', '#2f6b4d', '#2f6b4d', '#2a3b4f'), 'Z', 1.0 / (4.8 * S), rough=0.35), 'Z', 1.0 / (0.3 * S), strength=0.25)
M['chGreen'] = material('chGreen', '#2f6b4d', 0.35, vary='#2a6045', vary_scale=20)
M['chPave'] = material('chPave', '#cfc6b4', 0.9, vary='#c4baa6', vary_scale=40, bump=0.08, bump_scale=300)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def block(x0, y0, x1, y1, h, frieze=True):
    """A brick block: plinth, a string course between the floors, a frieze of little arches under its
    cornice."""
    K.box('brick', x0, y0, x1, y1, -0.2, h)
    K.plinth('trim', rect(x0, y0, x1, y1), h=0.9, out=0.25)
    K.string_course('trim', rect(x0, y0, x1, y1), 6.2, out=0.2, h=0.35)
    if frieze:
        K.lombard(rect(x0, y0, x1, y1), h - 0.6, size=1.1, h=0.55, course=False)
    K.cornice('trim', rect(x0, y0, x1, y1), h, out=0.6, h=0.8)


def gable_roof(x0, y0, x1, y1, h, ridge, along_x):
    if along_x:
        cy, hw = (y0 + y1) / 2, (y1 - y0) / 2
        K.prism_x('brick', x0, x1, [(y0, h - 0.05), (y1, h - 0.05), (cy, ridge - 0.3)])
        K.prism_x('tiles', x0 - 0.5, x1 + 0.5, [(cy - hw - 0.7, h - 0.2), (cy, ridge), (cy + hw + 0.7, h - 0.2), (cy + hw + 0.7, h - 0.5), (cy, ridge - 0.3), (cy - hw - 0.7, h - 0.5)])
    else:
        cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
        K.prism_y('brick', y0, y1, [(x0, h - 0.05), (x1, h - 0.05), (cx, ridge - 0.3)])
        K.prism_y('tiles', y0 - 0.5, y1 + 0.5, [(cx - hw - 0.7, h - 0.2), (cx, ridge), (cx + hw + 0.7, h - 0.2), (cx + hw + 0.7, h - 0.5), (cx, ridge - 0.3), (cx - hw - 0.7, h - 0.5)])


def windows(x0, y0, x1, y1, n, floors=(2.0, 7.4), w=1.0, h=2.4, pair=False):
    """Arched windows along a wall from (x0, y0) to (x1, y1) (its normal to the right), paired when
    asked, with lesenes between the bays."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    for k in range(n):
        u = length * (k + 0.5) / n
        for z in floors:
            if pair:
                for d in (-0.6, 0.6):
                    K.window(x0 + ux * (u + d), y0 + uy * (u + d), z, 0.8, h, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
                K.opening('trim', x0 + ux * u, y0 + uy * u, z - 0.3, 2.7, 0.3, nx, ny, 'rect', 0.35)
            else:
                K.window(x0 + ux * u, y0 + uy * u, z, w, h, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
    K.pilasters(x0, y0, x1, y1, n, 0.9, 11.0, w=0.55, out=0.18, role='brick', capitals=False)


# ------------------------------------------------------------------ the Metropolitans' residence
RY0, RY1, RH = 14.0, 27.0, 13.0
block(-26.0, RY0, 26.0, RY1, RH)
gable_roof(-26.0, RY0, 26.0, RY1, RH, 18.5, True)
for xa, xb in ((-26.0, -9.0), (9.0, 26.0)):
    windows(xa, RY0, xb, RY0, 5, pair=True)
for sx in (-1.0, 1.0):                                                                            # the end pavilions
    xa, xb = sorted((sx * 26.0, sx * 31.0))
    block(xa, 12.5, xb, 28.5, 15.0)
    K.hip('tiles', xa, 12.5, xb, 28.5, 15.0, 4.2, over=0.6)
    windows(xa, 12.5, xb, 12.5, 1, pair=True)
windows(-31.0, 28.5, -31.0, 12.5, 4)
CX0, CX1, CY0, CY1, CH = -8.0, 8.0, 11.5, 29.5, 19.0                                              # the raised centre
block(CX0, CY0, CX1, CY1, CH)
K.prism_y('brick', CY0 + 1.0, CY1, [(CX0, CH - 0.05), (CX1, CH - 0.05), (0.0, CH + 7.5)])
K.prism_y('tiles', CY0 + 1.2, CY1 + 0.5, [(CX0 - 0.7, CH - 0.2), (0.0, CH + 7.8), (CX1 + 0.7, CH - 0.2), (CX1 + 0.7, CH - 0.5), (0.0, CH + 7.5), (CX0 - 0.7, CH - 0.5)])
K.stepped_gable('brick', CX0, CY0, CX1, CY0, CH, 9.5, steps=5, d0=-1.4, d1=0.5, coping='trim')
K.rose(0.0, CY0, 12.2, 2.1, 0.0, -1.0, M['chTrim'], M['window'], spokes=12, name='rose')
for x in (-3.4, 0.0, 3.4):                                                                        # the triple-arched entrance
    K.opening('trim', x, CY0, 0.0, 3.0, 5.6, 0.0, -1.0, 'round', 0.35)
    K.opening('dark', x, CY0, 0.0, 2.3, 5.1, 0.0, -1.0, 'round', 0.45)
for x in (-5.0, -1.7, 1.7, 5.0):
    K.relief('trim', x, CY0, 0.0, -1.0, -0.2, 0.35, [(-0.3, 0.0), (0.3, 0.0), (0.3, 4.6), (-0.3, 4.6)])
for x in (-4.5, 4.5):
    K.window(x, CY0, 15.0, 0.9, 2.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
    K.window(x, CY0, 8.2, 1.0, 2.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
K.window(0.0, CY0, 21.5, 0.9, 2.2, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
for x in (CX0, CX1):                                                                              # the octagonal turrets
    oct_ = [(x + 1.6 * math.cos(math.pi / 8 + k * math.pi / 4), CY0 + 1.6 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    K.solid('brick', oct_, -0.2, 25.0)
    K.band('trim', oct_, 24.2, 25.0, 0.3)
    K.band('trim', oct_, 13.0, 13.4, 0.2)
    for k in range(4):                                                                            # slits on alternate faces
        a = math.pi / 4 + k * math.pi / 2
        K.opening('dark', x + 1.48 * math.cos(a), CY0 + 1.48 * math.sin(a), 21.0, 0.5, 2.0, math.cos(a), math.sin(a), 'round', 0.3)
    K.spire(x, CY0, 25.0, 1.9, 6.0, M['chGreen'], sides=8, finial='ball', finial_mat=M['gold'], name=f'turret{x:+.0f}')

# ------------------------------------------------------------------ the seminary (west)
WX0, WX1 = -30.0, -19.0
block(WX0, -20.0, WX1, RY0, 12.0)
gable_roof(WX0, -19.0, WX1, RY0, 12.0, 17.0, False)
K.stepped_gable('brick', WX0, -20.0, WX1, -20.0, 12.0, 5.6, steps=4, d0=-1.2, d1=0.5, coping='trim')
windows(WX0, RY0, WX0, -20.0, 8)
windows(WX0, -20.0, WX1, -20.0, 2)
K.portal((WX0 + WX1) / 2, -20.0, 0.0, 2.2, 3.8, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='shade', step=0.3)

# ------------------------------------------------------------------ the seminary church (east) and its range
EX0, EX1 = 19.0, 30.0
block(EX0, -8.0, EX1, RY0, 12.0)
gable_roof(EX0, -8.0, EX1, RY0, 12.0, 17.0, False)
windows(EX0, RY0, EX0, -8.0, 5)
CHX0, CHX1, CHY0, CHY1 = 19.0, 31.0, -21.0, -8.0
block(CHX0, CHY0, CHX1, CHY1, 14.0)
gable_roof(CHX0, CHY0, CHX1, CHY1, 14.0, 20.0, False)
K.spire(25.0, CHY0 - 0.4, 19.6, 0.08, 1.6, M['gold'], sides=4, finial='cross', finial_mat=M['gold'], name='gableCross')
for y in (-18.0, -13.0):
    K.window(CHX0, y, 4.5, 1.3, 5.0, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.35)
K.portal(25.0, CHY0, 0.0, 2.6, 4.6, 0.0, -1.0, orders=3, shape='round', frame='trim', inner='shade', step=0.3)
K.rose(25.0, CHY0, 9.6, 1.7, 0.0, -1.0, M['chTrim'], M['window'], spokes=10, name='churchRose')
for tx0 in (CHX0 - 0.5, CHX1 - 3.5):                                                               # the two towers
    tx1, ty0, ty1 = tx0 + 4.0, CHY0 - 1.0, CHY0 + 3.0
    K.box('brick', tx0, ty0, tx1, ty1, -0.2, 23.0)
    K.plinth('trim', rect(tx0, ty0, tx1, ty1), h=0.9, out=0.25)
    for z in (6.2, 14.0):
        K.string_course('trim', rect(tx0, ty0, tx1, ty1), z, out=0.2, h=0.35)
    K.lombard(rect(tx0, ty0, tx1, ty1), 22.4, size=0.95, h=0.5, course=False)
    K.cornice('trim', rect(tx0, ty0, tx1, ty1), 23.0, out=0.45, h=0.7)
    cx = (tx0 + tx1) / 2
    for nx, ny, x, y in ((0.0, -1.0, cx, ty0), (-1.0, 0.0, tx0, (ty0 + ty1) / 2), (1.0, 0.0, tx1, (ty0 + ty1) / 2), (0.0, 1.0, cx, ty1)):
        K.opening('trim', x, y, 16.4, 1.9, 3.6, nx, ny, 'round', 0.3)
        K.opening('dark', x, y, 16.6, 1.3, 3.2, nx, ny, 'round', 0.4)
        K.window(x, y, 9.0, 0.7, 2.0, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
    K.spire(cx, (ty0 + ty1) / 2, 23.0, 2.4, 8.5, M['chGreen'], sides=8, finial='cross', finial_mat=M['gold'], name=f'tower{tx0:+.0f}')
K.dome(25.0, -12.0, 20.6, 3.0, 3.6, M['chGreen'], drum=3.2, drum_mat=M['chBrick'], cornice_mat=M['chTrim'], drum_windows=8, frame='trim', glass='glass',
       lantern_mat=M['chGreen'], finial='cross', finial_mat=M['gold'], name='dome')
K.box('brick', 21.5, -15.5, 28.5, -8.5, 14.0, 20.8)                                                # the drum's square base through the roof

# ------------------------------------------------------------------ the street front, the court, trees and people
K.box('brick', WX1, -20.6, EX0, -19.6, -0.2, 0.9)                                                  # the railings between the wings
K.parapet([(WX1, -20.1), (-3.0, -20.1)], 0.9, h=1.5, spacing=0.45, role='iron')
K.parapet([(3.0, -20.1), (CHX0, -20.1)], 0.9, h=1.5, spacing=0.45, role='iron')
for x in (-3.0, 3.0):
    K.box('brick', x - 0.8, -20.9, x + 0.8, -19.3, -0.2, 4.2)
    K.box('trim', x - 0.95, -21.05, x + 0.95, -19.15, 4.2, 4.6)
    K.spire(x, -20.1, 4.6, 0.7, 1.2, M['chTrim'], sides=4, finial='ball', finial_mat=M['chTrim'], name=f'gatePier{x:+.0f}')
slab('street', M['chPave'], [PL.xy(x, y) for x, y in ((-60.0, -29.0), (60.0, -29.0), (60.0, -21.0), (-60.0, -21.0))], G - 0.003, G, margin=0.005)
slab('courtPath', M['chPave'], [PL.xy(x, y) for x, y in ((-2.5, -19.6), (2.5, -19.6), (2.5, CY0 - 0.2), (-2.5, CY0 - 0.2))], G - 0.003, G, margin=0.005)
for x, y in ((-13.0, -14.0), (13.0, -14.0), (-14.0, 2.0), (14.0, 2.0), (-36.0, -12.0), (-36.0, 4.0), (36.0, 4.0), (37.0, -12.0), (-12.0, 36.0), (12.0, 36.0)):
    if PL.r(x, y) + 3.0 < PL.reach - 0.4:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(8.0, 10.0) * S, r=3.0 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-2.0, 2.0), rng.uniform(-18.0, 8.0)) for _ in range(5)] + [(rng.uniform(-30.0, 30.0), rng.uniform(-28.0, -22.0)) for _ in range(9)],
         PL.people_scale(), seed=434)

K.build({'brick': M['chBrick'], 'trim': M['chTrim'], 'recess': M['chRecess'], 'tiles': M['chTiles'], 'glass': M['window'], 'dark': M['shadow'],
         'shade': M['shadow'], 'door': M['door'], 'iron': M['iron']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('chernivtsi')

# The Convent of St John at Müstair in the high-quality look (hq.py, parts.py), laid out in metres: the
# Carolingian church of about 800, whitewashed, its three apses at the east with lesenes, little arches
# under their eaves and narrow windows, its broad nave under a steep roof of stone slabs and the late
# Gothic windows of the hall church of 1492 in its south wall; the Romanesque bell tower on the north,
# with stone quoins, paired arched openings and its steep pyramid roof; the Planta tower of the 10th
# century, the abbess's fortified residence, and the convent's two-storey ranges round the court; the
# forecourt, the orchard's trees and people.
# Run: blender -b --factory-startup -P mustair.py -- mustair-1024.png 1024 mustair.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(432)
PL = Plan(0.061, origin=(9.7, 4.5))
S = PL.S
M['msRender'] = cavity(material('msRender', '#eee8dc', 0.85, vary='#e4ddcf', vary_scale=10, bump=0.05, bump_scale=220), 0.02, 0.45)
M['msTrim'] = cavity(ashlar('msTrim', '#c9c0ae', '#bab09d', '#c2b9a6', 0.5, 0.22, S), 0.02, 0.45)
M['msRecess'] = material('msRecess', '#d3cbbb', 0.9, vary='#cbc3b2', vary_scale=20)
M['msSlab'] = banded(material('msSlab', '#6f6d69', 0.8, vary='#64625e', vary_scale=12), 'Z', 45.0, strength=0.4)
M['msGravel'] = material('msGravel', '#d2c8b2', 0.95, vary='#c6bba3', vary_scale=60, bump=0.15, bump_scale=400)
M['msShutter'] = material('msShutter', '#5d7a52', 0.6)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def quoins(outline, z0, z1, w=0.7):
    """Stone quoins up each corner of a rendered block, both faces."""
    for k in range(len(outline)):
        (x0, y0), (x1, y1) = outline[k], outline[(k + 1) % len(outline)]
        length = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        for u in (w / 2, length - w / 2):
            K.relief('trim', x0 + ux * u, y0 + uy * u, uy, -ux, -0.2, 0.08, [(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)])


def range_block(x0, y0, x1, y1, h, ridge, along_x, fronts, floors=2):
    """A convent range: rendered walls, a gable roof of stone slabs, windows with shutters on the fronts
    given as (nx, ny)."""
    K.box('render', x0, y0, x1, y1, -0.2, h)
    K.plinth('trim', rect(x0, y0, x1, y1), h=0.6, out=0.2)
    if along_x:
        hw = (y1 - y0) / 2
        cy = (y0 + y1) / 2
        K.prism_x('render', x0, x1, [(y0, h - 0.05), (y1, h - 0.05), (cy, ridge - 0.25)])
        K.prism_x('slab', x0 - 0.4, x1 + 0.4, [(cy - hw - 0.6, h - 0.25), (cy, ridge), (cy + hw + 0.6, h - 0.25), (cy + hw + 0.6, h - 0.55), (cy, ridge - 0.3), (cy - hw - 0.6, h - 0.55)])
    else:
        hw = (x1 - x0) / 2
        cx = (x0 + x1) / 2
        K.prism_y('render', y0, y1, [(x0, h - 0.05), (x1, h - 0.05), (cx, ridge - 0.25)])
        K.prism_y('slab', y0 - 0.4, y1 + 0.4, [(cx - hw - 0.6, h - 0.25), (cx, ridge), (cx + hw + 0.6, h - 0.25), (cx + hw + 0.6, h - 0.55), (cx, ridge - 0.3), (cx - hw - 0.6, h - 0.55)])
    for nx, ny in fronts:
        if ny:
            y = y1 if ny > 0 else y0
            n = int((x1 - x0) // 3.2)
            xs = [x0 + (x1 - x0) * (k + 0.5) / n for k in range(n)]
            spots = [(x, y) for x in xs]
        else:
            x = x1 if nx > 0 else x0
            n = int((y1 - y0) // 3.2)
            spots = [(x, y0 + (y1 - y0) * (k + 0.5) / n) for k in range(n)]
        for x, y in spots:
            for f in range(floors):
                z = 1.6 + f * (h - 1.0) / floors
                K.window(x, y, z, 1.0, 1.5, nx, ny, shape='rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
                for side in (-1.0, 1.0):
                    K.opening('shutter', x - ny * side * 0.85, y + nx * side * 0.85, z - 0.05, 0.5, 1.6, nx, ny, 'rect', 0.3)


# ------------------------------------------------------------------ the church of St John
EX, WX, NW, WALL, RIDGE = -3.0, 17.0, 6.8, 10.5, 17.5
K.box('render', EX, -NW, WX, NW, -0.2, WALL)
K.prism_x('render', EX, WX, [(-NW, WALL - 0.05), (NW, WALL - 0.05), (0.0, RIDGE - 0.3)])
K.prism_x('slab', EX - 0.45, WX + 0.45, [(-NW - 0.7, WALL - 0.3), (0.0, RIDGE), (NW + 0.7, WALL - 0.3), (NW + 0.7, WALL - 0.65), (0.0, RIDGE - 0.35), (-NW - 0.7, WALL - 0.65)])
K.plinth('trim', rect(EX, -NW, WX, NW), h=0.7, out=0.25)
quoins(rect(EX, -NW, WX, NW), 0.7, WALL)
K.apse(EX, 0.0, 2.6, 8.6, 2.2, 180.0, wall='render', roof='slab', bays=3, frieze=2, windows=(-40.0, 0.0, 40.0), window_w=0.45, window_h=1.7)
for sy in (-1.0, 1.0):
    K.apse(EX, sy * 4.75, 1.95, 7.6, 1.8, 180.0, wall='render', roof='slab', bays=2, frieze=2, windows=(0.0,), window_w=0.4, window_h=1.5)
K.opening('trim', EX, 0.0, 12.2, 1.3, 1.3, -1.0, 0.0, 'round', 0.3)                               # the east gable's window
K.opening('dark', EX, 0.0, 12.35, 0.9, 1.0, -1.0, 0.0, 'round', 0.4)
for x in (2.0, 7.5, 13.0):                                                                        # the late Gothic windows of the hall church
    K.gothic_window(x, -NW, 4.0, 2.0, 5.2, 0.0, -1.0, lights=2, frame='trim', glass='glass', depth=0.35)
K.portal(10.3, -NW, 0.0, 2.2, 3.6, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='shade', step=0.3)
for x in (-0.5, 4.5, 9.5):                                                                        # small Carolingian windows high in the wall
    K.opening('dark', x + 2.5, -NW, 9.0, 0.5, 1.0, 0.0, -1.0, 'round', 0.3)
K.portal(WX, 0.0, 0.0, 2.4, 4.0, 1.0, 0.0, orders=2, shape='round', frame='trim', inner='shade', step=0.3)

# ------------------------------------------------------------------ the bell tower
TX0, TX1, TY0, TY1, TH = 0.0, 6.0, NW, NW + 6.0, 24.0
TOWER = rect(TX0, TY0, TX1, TY1)
K.box('render', TX0, TY0, TX1, TY1, -0.2, TH)
K.plinth('trim', TOWER, h=0.7, out=0.25)
quoins(TOWER, 0.7, TH, w=0.8)
for z in (13.5, 18.5, TH):
    K.string_course('trim', TOWER, z - 0.2, out=0.22, h=0.35)
for k in range(4):
    (x0, y0), (x1, y1) = TOWER[k], TOWER[(k + 1) % 4]
    ux, uy = (x1 - x0) / 6.0, (y1 - y0) / 6.0
    nx, ny = uy, -ux
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    K.opening('dark', mx, my, 9.0, 0.35, 1.2, nx, ny, 'round', 0.3)
    for z in (14.2, 19.2):                                                                        # paired arches on two storeys
        K.opening('trim', mx, my, z, 2.9, 2.7, nx, ny, 'round', 0.3)
        for u in (-0.68, 0.68):
            K.opening('dark', mx + ux * u, my + uy * u, z + 0.1, 1.05, 2.35, nx, ny, 'round', 0.4)
        K.relief('trim', mx, my, nx, ny, -0.2, 0.22, [(-0.14, z + 0.1), (0.14, z + 0.1), (0.14, z + 1.75), (-0.14, z + 1.75)])
        K.relief('trim', mx, my, nx, ny, -0.2, 0.26, [(-0.28, z + 1.75), (0.28, z + 1.75), (0.28, z + 1.95), (-0.28, z + 1.95)])
K.hip('slab', TX0, TY0, TX1, TY1, TH, 7.0, over=0.4)
K.spire((TX0 + TX1) / 2, (TY0 + TY1) / 2, TH + 6.9, 0.06, 1.4, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='towerCross')

# ------------------------------------------------------------------ the Planta tower and the convent's ranges
PX0, PX1, PY0, PY1, PH = 19.0, 26.0, -11.0, -4.0, 20.0
K.box('render', PX0, PY0, PX1, PY1, -0.2, PH)
K.plinth('trim', rect(PX0, PY0, PX1, PY1), h=0.8, out=0.25)
quoins(rect(PX0, PY0, PX1, PY1), 0.8, PH, w=0.8)
K.cornice('trim', rect(PX0, PY0, PX1, PY1), PH, out=0.4, h=0.6)
K.hip('slab', PX0, PY0, PX1, PY1, PH, 3.2, over=0.6)
for z in (3.5, 7.5, 11.5, 15.5):
    for x in (20.9, 24.1):                                                                        # the south face
        K.window(x, PY0, z, 0.8, 1.3, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
    K.window(PX0, PY0 + 3.5, z, 0.8, 1.3, -1.0, 0.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.3)   # the east face
K.opening('dark', 22.5, PY0, 0.0, 1.4, 2.6, 0.0, -1.0, 'round', 0.4)
range_block(19.0, -4.0, 25.0, 20.0, 9.5, 13.5, False, ((-1.0, 0.0),))                            # the west range
range_block(1.0, 14.5, 19.0, 20.0, 9.5, 13.5, True, ())                                           # the north range

# ------------------------------------------------------------------ the forecourt, the orchard and people
slab('forecourt', M['msGravel'], [PL.xy(x, y) for x, y in ((EX - 1.0, -12.5), (PX0, -12.5), (PX0, -NW - 0.3), (EX - 1.0, -NW - 0.3))], G - 0.003, G, margin=0.005)
for x, y in ((-12.0, -6.0), (-13.0, 2.0), (-10.5, 9.5), (-9.0, 15.5), (3.5, 23.0), (30.0, 10.0), (30.5, -2.0)):
    if PL.r(x, y) + 2.8 < PL.reach - 0.3:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(6.5, 8.0) * S, r=2.6 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(EX, PX0 - 1.0), rng.uniform(-12.0, -8.0)) for _ in range(9)], PL.people_scale(), seed=432)

K.build({'render': M['msRender'], 'trim': M['msTrim'], 'recess': M['msRecess'], 'slab': M['msSlab'], 'dark': M['shadow'], 'shade': M['shadow'],
         'door': M['door'], 'glass': M['window'], 'iron': M['iron'], 'shutter': M['msShutter']})

R = Matrix.Rotation(math.radians(12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('mustair')

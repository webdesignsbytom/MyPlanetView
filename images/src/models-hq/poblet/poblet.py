# Poblet Monastery in the high-quality look (hq.py, parts.py), laid out in metres: the Royal Gate of the
# 1380s between its two octagonal towers, each on a battered foot with arrow slits, a string course,
# machicolations on stepped corbels and merlons, the pointed gate recessed between them under the arms of
# Aragon and a machicolated gallery; the crenellated walls either side with a square tower at the corner
# and one where the side wall ends; the church beside the gate, its baroque front of the 1670s flush with
# the wall line (pilasters, a pair of columns and their entablature round the door, the niche and statue,
# the oculus, the cornice and pediment), its nave, aisles with buttresses and round-headed windows, the
# clerestory, the transept with its rose, the chancel and apse; the Gothic lantern (cimbori) over the
# crossing in two octagonal stages of tracery windows with pinnacles, a balustrade and a low roof; the
# baroque bell tower beside it, its belfry, octagon, dome and lantern; all in golden stone under tiled
# roofs; the paved square before the gate with its plane trees and people.
# Run: blender -b --factory-startup -P poblet.py -- poblet-1024.png 1024 poblet.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(518)
PL = Plan(0.0405, origin=(1.0, 14.0))
S = PL.S
M['pbStone'] = cavity(ashlar('pbStone', '#c9ab7b', '#b0946a', '#bfa172', 0.9, 0.36, S), 0.02, 0.45)
M['pbTrim'] = cavity(material('pbTrim', '#dbc08f', 0.65, vary='#cfb27f', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.45)
M['pbRoof'] = banded(material('pbRoof', '#b0623c', 0.7, vary='#a05634', vary_scale=12), 'Z', 130.0, strength=0.3)
M['pbRed'] = material('pbRed', '#b3302a', 0.5)
M['pbPaving'] = masonry('pbPaving', '#d3c3a3', '#ae9d7f', scale=170.0, vary='#c8b796')
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def octagon(cx, cy, rv):
    return [(cx + rv * math.cos(math.pi / 8 + k * math.pi / 4), cy + rv * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def oct_faces(cx, cy, rv):
    """Each face of an octagon: its middle and its outward normal."""
    rf = rv * math.cos(math.pi / 8)
    for k in range(8):
        a = (k + 1) * math.pi / 4
        yield cx + rf * math.cos(a), cy + rf * math.sin(a), math.cos(a), math.sin(a)


def oct_roof(role, cx, cy, rv, z, rise):
    bm, pl = K.bm(role), K.pl
    base = [bm.verts.new(pl.p(x, y, z)) for x, y in octagon(cx, cy, rv)]
    tip = bm.verts.new(pl.p(cx, cy, z + rise))
    for k in range(8):
        bm.faces.new((base[k], base[(k + 1) % 8], tip))
    bm.faces.new(list(reversed(base)))


def square_tower(x0, y0, x1, y1, h):
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('stone', x0, y0, x1, y1, -0.2, h)
    K.plinth('stone', out, h=1.6, out=0.4)
    K.string_course('trim', out, h - 3.0, out=0.15, h=0.3)
    for (ax, ay), (bx, by) in zip(out, out[1:] + out[:1]):
        length = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / length, -(bx - ax) / length
        K.opening('dark', (ax + bx) / 2, (ay + by) / 2, h - 7.5, 0.35, 2.0, nx, ny, 'rect', 0.4)
    K.merlons([(x0 + 0.35, y0 + 0.35), (x1 - 0.35, y0 + 0.35), (x1 - 0.35, y1 - 0.35), (x0 + 0.35, y1 - 0.35)], h, w=1.0, h=1.4, step=1.8)


# ------------------------------------------------------------------ the Royal Gate
GX, WH = 8.0, 11.0                                                                                # the gate's middle, the walls' height
for sx in (-1, 1):
    cx, cy = GX + sx * 7.5, -0.5
    O = octagon(cx, cy, 5.2)
    K.solid('stone', O, -0.2, 19.0)
    K.plinth('stone', O, h=2.4, out=0.6)
    K.string_course('trim', O, 9.0, out=0.15, h=0.3)
    for mx, my, nx, ny in oct_faces(cx, cy, 5.2):
        if ny < 0.3:
            for z in (5.5, 12.5):
                K.opening('dark', mx, my, z, 0.35, 2.2, nx, ny, 'rect', 0.4)
        tx, ty = -ny, nx
        a = math.atan2(ty, tx)
        for u in (-1.3, 0.0, 1.3):
            K.turned_box('trim', mx + tx * u, my + ty * u, 0.5, 1.2, 16.4, 17.5, a)
            K.turned_box('trim', mx + tx * u, my + ty * u, 0.5, 1.8, 17.5, 19.0, a)
    K.solid('stone', offset_outline(O, 0.9), 19.0, 21.4)
    K.band('trim', offset_outline(O, 0.9), 19.0, 19.3, 0.12)
    K.merlons(offset_outline(O, 0.55), 21.4, w=1.1, h=1.6, step=2.0, depth=0.7)
K.box('stone', GX - 3.2, -1.0, GX + 3.2, 2.5, -0.2, 16.0)                                       # the curtain between the towers
K.portal(GX, -1.0, 0.0, 3.4, 5.6, 0.0, -1.0, orders=2, shape='pointed', frame='trim', inner='shade', step=0.35)
K.relief('gold', GX, -1.0, 0.0, -1.0, -0.2, 0.25, [(-1.0, 9.4), (1.0, 9.4), (1.0, 7.9), (0.0, 6.9), (-1.0, 7.9)])
for u in (-0.6, -0.2, 0.2, 0.6):                                                                 # the arms of Aragon
    K.relief('red', GX + u, -1.0, 0.0, -1.0, -0.2, 0.32, [(-0.09, 9.25), (0.09, 9.25), (0.09, 7.6 - abs(u) * 0.5), (-0.09, 7.6 - abs(u) * 0.5)])
K.relief('trim', GX, -1.0, 0.0, -1.0, -0.2, 0.2, [(-1.3, 9.4), (1.3, 9.4), (1.3, 9.75), (-1.3, 9.75)])
for x in (-2.3, -1.15, 0.0, 1.15, 2.3):                                                          # the gallery on its corbels
    K.box('trim', GX + x - 0.25, -2.0, GX + x + 0.25, -0.8, 13.2, 14.4)
K.box('stone', GX - 2.9, -2.1, GX + 2.9, -0.8, 14.4, 16.6)
K.merlons([(GX - 2.6, -1.7), (GX + 2.6, -1.7)], 16.6, closed=False, w=1.0, h=1.5, step=1.75)

# ------------------------------------------------------------------ the walls and their towers
for x0, x1 in ((-9.0, GX - 11.0), (GX + 11.0, 27.0)):
    K.box('stone', x0, 0.0, x1, 2.5, -0.2, WH)
    K.plinth('stone', [(x0, 0.0), (x1, 0.0), (x1, 2.5), (x0, 2.5)], h=1.2, out=0.3)
    K.merlons([(x0 + 0.4, 0.35), (x1 - 0.6, 0.35)], WH, closed=False, w=1.0, h=1.4, step=1.8)
    for k in range(int((x1 - x0) / 5.0)):
        K.opening('dark', x0 + 2.5 + 5.0 * k, 0.0, 6.0, 0.3, 1.8, 0.0, -1.0, 'rect', 0.4)
square_tower(25.0, -2.0, 31.0, 4.0, 15.0)
K.box('stone', 27.0, 3.5, 29.4, 11.0, -0.2, WH)
K.merlons([(27.35, 4.5), (27.35, 10.5)], WH, closed=False, w=1.0, h=1.4, step=1.8)
square_tower(25.5, 10.0, 30.5, 15.0, 13.0)

# ------------------------------------------------------------------ the church: nave, aisles, transept, chancel and apse
NX0, NX1, NH = -22.0, -10.0, 20.0
K.box('stone', NX0, 1.5, NX1, 24.0, -0.2, NH)
K.box('stone', -26.0, 2.5, -21.8, 22.0, -0.2, 12.0)
K.box('stone', -10.2, 2.5, -6.0, 22.0, -0.2, 12.0)
for x0, x1 in ((-26.0, -21.8), (-10.2, -6.0)):
    K.plinth('stone', [(x0, 2.5), (x1, 2.5), (x1, 22.0), (x0, 22.0)], h=1.0, out=0.3)
K.prism_y('roof', 2.2, 22.3, [(-26.4, 11.8), (-21.7, 11.8), (-21.7, 15.5)])
K.prism_y('roof', 2.2, 22.3, [(-10.3, 11.8), (-5.6, 11.8), (-10.3, 15.5)])
K.prism_y('roof', 1.5, 24.0, [(NX0 - 0.4, NH - 0.2), (NX1 + 0.4, NH - 0.2), (-16.0, 25.0)])
for y in (6.5, 11.5, 16.5):
    K.buttress(-26.0, y - 2.5, -1.0, 0.0, 1.0, 1.4, 10.0, steps=2, role='stone')
    K.window(-26.0, y, 4.0, 1.3, 3.8, -1.0, 0.0, shape='round', frame='trim', glass='glass', depth=0.35)
    K.window(NX0, y, 16.2, 1.1, 2.6, -1.0, 0.0, shape='round', frame='trim', glass='glass', depth=0.3)
K.buttress(-26.0, 21.0, -1.0, 0.0, 1.0, 1.4, 10.0, steps=2, role='stone')
K.window(-24.0, 2.5, 4.0, 1.3, 3.8, 0.0, -1.0, shape='round', frame='trim', glass='glass', depth=0.35)
K.box('stone', -30.0, 22.0, -2.0, 30.0, -0.2, NH)                                              # the transept
K.plinth('stone', [(-30.0, 22.0), (-2.0, 22.0), (-2.0, 30.0), (-30.0, 30.0)], h=1.0, out=0.3)
K.prism_x('roof', -30.3, -1.7, [(21.6, NH - 0.2), (30.4, NH - 0.2), (26.0, 24.5)])
K.rose(-30.0, 26.0, 13.5, 2.4, -1.0, 0.0, M['pbTrim'], M['window'], spokes=12, name='transeptRose')
K.portal(-30.0, 26.0, 0.0, 2.6, 4.4, -1.0, 0.0, orders=2, shape='pointed', frame='trim', inner='shade', step=0.35)
for y in (22.0, 30.0):
    K.buttress(-30.0, y, -1.0, 0.0, 1.2, 1.6, 16.0, steps=2, role='stone')
K.window(-28.0, 22.0, 8.0, 1.4, 5.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', depth=0.35)
K.box('stone', NX0, 30.0, NX1, 34.0, -0.2, 18.0)                                               # the chancel and apse
K.prism_y('roof', 29.8, 34.0, [(NX0 - 0.4, 17.8), (NX1 + 0.4, 17.8), (-16.0, 22.5)])
lathe('apse', M['pbStone'], [(6.0 * S, 0.0), (6.0 * S, 18.2 * S)], PL.p(-16.0, 34.0, -0.2), segs=16)
lathe('apseRoof', M['pbRoof'], [(6.5 * S, 0.0), (6.5 * S, 0.3 * S), (0.0, 4.6 * S)], PL.p(-16.0, 34.0, 17.8), segs=16)
for k in (1, 2, 3):                                                                               # the apse's windows on the side in view
    a = math.pi / 2 + k * math.pi / 8
    K.window(-16.0 + 6.0 * math.cos(a), 34.0 + 6.0 * math.sin(a), 6.0, 1.2, 5.0, math.cos(a), math.sin(a), shape='round', frame='trim', glass='glass', depth=0.35)

# ------------------------------------------------------------------ the baroque front, flush with the wall line
FX0, FX1, FY, FH = -23.0, -9.0, 0.4, 21.0
K.box('stone', FX0, FY, FX1, 1.6, -0.2, FH)
K.plinth('trim', [(FX0, FY), (FX1, FY), (FX1, 1.6), (FX0, 1.6)], h=1.2, out=0.3)
K.cornice('trim', [(FX0, FY), (FX1, FY), (FX1, 1.6), (FX0, 1.6)], FH, out=0.6, h=1.0)
K.pediment(FX0, FY, FX1, FY, FH, 4.5, out=0.6, role='trim', fill='stone')
K.pilasters(FX0 + 0.6, FY, FX1 - 0.6, FY, 1, 1.4, FH - 1.0, w=1.0, out=0.35, role='trim', capitals=True)
K.string_course('trim', [(FX0, FY), (FX1, FY), (FX1, 1.6), (FX0, 1.6)], 11.6, out=0.3, h=0.4)
for x in (-19.0, -13.0):
    K.box('trim', x - 0.7, FY - 1.3, x + 0.7, FY, -0.2, 0.9)
    K.colonnade(x, FY - 0.6, x, FY - 0.6, 1, 0.9, 8.9, 0.42, M['pbTrim'], name=f'frontCol{x:.0f}')
K.box('trim', -20.0, FY - 1.35, -12.0, FY, 9.8, 10.8)
K.pediment(-20.0, FY - 1.35, -12.0, FY - 1.35, 10.8, 1.5, out=0.3, role='trim', fill='stone')
K.portal(-16.0, FY, 0.0, 3.0, 5.6, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='shade', step=0.35)
K.opening('trim', -16.0, FY, 12.6, 2.4, 4.0, 0.0, -1.0, 'round', 0.45)                         # the niche and its Virgin
K.opening('shade', -16.0, FY, 12.8, 1.8, 3.6, 0.0, -1.0, 'round', 0.55)
K.blob('trim', -16.0, FY - 0.35, 13.9, 0.48, squat=2.4)
K.blob('trim', -16.0, FY - 0.35, 15.5, 0.3)
K.rose(-16.0, FY, 18.0, 1.3, 0.0, -1.0, M['pbTrim'], M['window'], spokes=8, name='frontOculus')
for x in (-20.4, -11.6):
    K.window(x, FY, 13.0, 1.3, 3.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', depth=0.35)
    K.opening('trim', x, FY, 4.0, 1.4, 3.0, 0.0, -1.0, 'round', 0.45)
    K.opening('shade', x, FY, 4.2, 1.0, 2.6, 0.0, -1.0, 'round', 0.55)
for x in (FX0 + 0.6, FX1 - 0.6, -16.0):                                                          # urns on the cornice and pediment
    z = FH + (4.5 if x == -16.0 else 0.0)
    lathe(f'frontUrn{x:.0f}', M['pbTrim'], [(r * S, h * S) for r, h in ((0.45, 0.0), (0.45, 0.3), (0.22, 0.5), (0.5, 1.0), (0.4, 1.5), (0.15, 1.7), (0.0, 2.0))],
          PL.p(x, FY + 0.2, z), segs=12, smooth=True)
K.box('stone', -9.0, 0.0, -3.5, 2.5, -0.2, WH)                                                 # the wall from the church to the gate
K.merlons([(-8.6, 0.35), (-4.0, 0.35)], WH, closed=False, w=1.0, h=1.4, step=1.8)

# ------------------------------------------------------------------ the cimbori over the crossing
CX, CY = -16.0, 26.0
L1 = octagon(CX, CY, 4.9)
K.solid('stone', L1, NH - 1.0, 30.0)
K.cornice('trim', L1, 30.0, out=0.5, h=0.8)
for mx, my, nx, ny in oct_faces(CX, CY, 4.9):
    K.gothic_window(mx, my, 22.4, 1.7, 6.2, nx, ny, lights=2, frame='trim')
for x, y in L1:
    K.pinnacle(x, y, 28.0, 5.4, 0.8, shaft='stone', top='trim')
L2 = octagon(CX, CY, 4.0)
K.solid('stone', L2, 29.8, 35.4)
K.cornice('trim', L2, 35.4, out=0.45, h=0.7)
for mx, my, nx, ny in oct_faces(CX, CY, 4.0):
    K.gothic_window(mx, my, 31.0, 1.2, 3.6, nx, ny, lights=1, frame='trim')
K.parapet(offset_outline(L2, 0.15), 35.4, closed=True, h=1.0, spacing=0.8, role='trim')
oct_roof('roof', CX, CY, 3.9, 35.4, 2.8)
cylinder('cimboriCross', M['iron'], 0.08 * S, 2.4 * S, PL.p(CX, CY, 38.0), segs=6)
bar('cimboriCrossBar', M['iron'], PL.p(CX - 0.55, CY, 39.6), PL.p(CX + 0.55, CY, 39.6), 0.12 * S)

# ------------------------------------------------------------------ the baroque bell tower
BX0, BX1, BY0, BY1 = -6.0, 0.0, 14.0, 20.0
BT = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
K.box('stone', BX0, BY0, BX1, BY1, -0.2, 31.0)
K.string_course('trim', BT, 12.0, out=0.2, h=0.35)
K.cornice('trim', BT, 24.0, out=0.4, h=0.6)
K.cornice('trim', BT, 31.0, out=0.6, h=1.0)
for (ax, ay), (bx, by) in zip(BT, BT[1:] + BT[:1]):
    nx, ny = (by - ay) / 6.0, -(bx - ax) / 6.0
    mx, my = (ax + bx) / 2, (ay + by) / 2
    K.window(mx, my, 17.0, 1.0, 3.0, nx, ny, shape='round', frame='trim', glass='glass', depth=0.3)
    K.pilasters(ax, ay, bx, by, 1, 24.0, 30.0, w=0.8, out=0.25, role='trim', capitals=True)
    K.opening('trim', mx, my, 24.6, 2.8, 4.8, nx, ny, 'round', 0.45)
    K.opening('dark', mx, my, 24.8, 2.2, 4.4, nx, ny, 'round', 0.55)
K.parapet(offset_outline(BT, 0.2), 31.0, closed=True, h=1.0, spacing=0.8, role='trim')
L3 = octagon(-3.0, 17.0, 2.9)
K.solid('stone', L3, 30.8, 36.0)
K.cornice('trim', L3, 36.0, out=0.4, h=0.6)
for mx, my, nx, ny in oct_faces(-3.0, 17.0, 2.9):
    K.opening('dark', mx, my, 32.2, 0.9, 2.4, nx, ny, 'round', 0.4)
lathe('bellDome', M['pbTrim'], [(r * S, z * S) for r, z in ((2.7, 0.0), (2.5, 1.0), (1.9, 2.0), (1.0, 2.7), (0.5, 2.9))], PL.p(-3.0, 17.0, 36.0), segs=16, smooth=True)
lathe('bellLantern', M['pbStone'], [(0.55 * S, 0.0), (0.55 * S, 1.4 * S), (0.75 * S, 1.4 * S), (0.75 * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(-3.0, 17.0, 38.8), segs=8)
lathe('bellCap', M['pbTrim'], [(0.75 * S, 0.0), (0.3 * S, 0.7 * S), (0.08 * S, 1.2 * S)], PL.p(-3.0, 17.0, 40.4), segs=12, smooth=True)
cylinder('bellCross', M['iron'], 0.07 * S, 2.0 * S, PL.p(-3.0, 17.0, 41.5), segs=6)
bar('bellCrossBar', M['iron'], PL.p(-3.5, 17.0, 42.8), PL.p(-2.5, 17.0, 42.8), 0.1 * S)
for x, y in BT:
    lathe(f'bellUrn{x:.0f}{y:.0f}', M['pbTrim'], [(r * S, h * S) for r, h in ((0.35, 0.0), (0.35, 0.25), (0.18, 0.4), (0.4, 0.8), (0.3, 1.2), (0.0, 1.5))],
          PL.p(x - 0.3 * math.copysign(1.0, x + 3.0), y - 0.3 * math.copysign(1.0, y - 17.0), 32.0), segs=10, smooth=True)

# ------------------------------------------------------------------ the square, the courtyard, trees and people
slab('square', M['pbPaving'], [PL.xy(x, y) for x, y in ((-30.0, -16.0), (32.0, -16.0), (32.0, 0.3), (-30.0, 0.3))], G - 0.003, G, margin=0.005)
slab('courtyard', M['pbPaving'], [PL.xy(x, y) for x, y in ((-6.0, 2.0), (27.0, 2.0), (27.0, 30.0), (-6.0, 30.0))], G - 0.003, G, margin=0.005)
for x, y in ((-28.5, 3.0), (23.0, -9.0)):
    if PL.r(x, y) < PL.reach - 4.5:
        tree(f'plane{x:.0f}{y:.0f}', *PL.xy(x, y), h=10.0 * S, r=3.6 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-22.0, 24.0), rng.uniform(-12.0, -2.5)) for _ in range(16)], PL.people_scale(), seed=518)

K.build({'stone': M['pbStone'], 'trim': M['pbTrim'], 'roof': M['pbRoof'], 'glass': M['window'], 'dark': M['shadow'], 'shade': M['shadow'],
         'door': M['door'], 'gold': M['gold'], 'red': M['pbRed'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('poblet')

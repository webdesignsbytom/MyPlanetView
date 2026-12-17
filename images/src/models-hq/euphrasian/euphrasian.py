# The Euphrasian Basilica, Poreč, in the high-quality look (hq.py, parts.py), laid out in metres: the 6th-
# century episcopal complex from west to east; the bell tower with its string courses, paired windows and
# pyramid roof; the octagonal baptistery under its tiled roof; the atrium, its four porticoes of arches
# round the court with its well-head; the basilica, its west front with the gold mosaics and their figures
# round three windows and in the gable, the nave with its clerestory, the aisles with their windows and
# lean-to roofs, the polygonal main apse and the two small ones, all in pale Istrian stone under tiles;
# the paved streets round it, the quay and the sea behind, pines and people.
# Run: blender -b --factory-startup -P euphrasian.py -- euphrasian-1024.png 1024 euphrasian.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(809)
PL = Plan(0.0445, origin=(-2.0, 2.5))
S = PL.S
M['euStone'] = cavity(ashlar('euStone', '#dcd4c4', '#c8bfad', '#d3cab8', 0.5, 0.22, S), 0.02, 0.45)
M['euTrim'] = cavity(material('euTrim', '#ece6da', 0.6, vary='#e3dccf', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.45)
M['euRoof'] = banded(material('euRoof', '#b5683f', 0.7, vary='#a55d37', vary_scale=12), 'Z', 130.0, strength=0.3)
M['euGold'] = material('euGold', '#d6a93c', 0.35, vary='#c99a30', vary_scale=60, metallic=0.5)
M['euBlue'] = material('euBlue', '#3e5f93', 0.5)
M['euPaving'] = masonry('euPaving', '#d4cdc0', '#b3ac9f', scale=170.0, vary='#cac3b5')
bpy.data.objects['turf'].data.materials[0] = M['euPaving']
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def polygon_roof(role, pts, apex, z):
    """A roof from a polygon's edge at z up to one apex."""
    bm, pl = K.bm(role), K.pl
    base = [bm.verts.new(pl.p(x, y, z)) for x, y in pts]
    tip = bm.verts.new(pl.p(*apex))
    for k in range(len(pts)):
        bm.faces.new((base[k], base[(k + 1) % len(pts)], tip))
    bm.faces.new(list(reversed(base)))


# ------------------------------------------------------------------ the basilica
BX0, BX1, NW, AW, NH, AH = -6.0, 24.0, 5.0, 10.0, 15.0, 9.0
K.box('stone', BX0, -NW, BX1, NW, -0.2, NH)
K.box('stone', BX0, -AW, BX1, -NW + 0.2, -0.2, AH)                                              # the aisles
K.box('stone', BX0, NW - 0.2, BX1, AW, -0.2, AH)
K.prism_x('roof', BX0 - 0.3, BX1 + 0.3, [(-NW - 0.5, NH - 0.2), (NW + 0.5, NH - 0.2), (0.0, 18.6)])
K.prism_x('roof', BX0 - 0.3, BX1 + 0.3, [(-AW - 0.5, AH - 0.2), (-NW + 0.3, AH - 0.2), (-NW + 0.3, AH + 2.6)])
K.prism_x('roof', BX0 - 0.3, BX1 + 0.3, [(NW - 0.3, AH - 0.2), (AW + 0.5, AH - 0.2), (NW - 0.3, AH + 2.6)])
for k in range(9):
    x = -3.0 + 3.0 * k
    K.window(x, -NW, 12.2, 1.1, 2.3, 0.0, -1.0, shape='round', frame='trim', glass='glass', depth=0.3)
    K.window(x, -AW, 4.6, 1.2, 2.5, 0.0, -1.0, shape='round', frame='trim', glass='glass', depth=0.3)
K.cornice('trim', [(BX0, -NW), (BX1, -NW), (BX1, NW), (BX0, NW)], NH, out=0.3, h=0.4)
K.cornice('trim', [(BX0, -AW), (BX1, -AW), (BX1, AW), (BX0, AW)], AH, out=0.3, h=0.4)
FRONT = BX0                                                                                     # the west front's mosaics
K.relief('gold', FRONT, 0.0, -1.0, 0.0, -0.2, 0.14, [(-4.4, 10.0), (4.4, 10.0), (4.4, 14.6), (-4.4, 14.6)])
K.relief('gold', FRONT, 0.0, -1.0, 0.0, -0.2, 0.14, [(-4.4, 15.2), (4.4, 15.2), (0.0, 18.0)])
for u in (-3.8, -2.4, 2.4, 3.8):                                                                  # its figures
    K.relief('white', FRONT, 0.0, -1.0, 0.0, -0.2, 0.2, [(u - 0.35, 10.5), (u + 0.35, 10.5), (u + 0.35, 13.2), (u, 13.6), (u - 0.35, 13.2)])
    K.relief('blue', FRONT, 0.0, -1.0, 0.0, -0.2, 0.24, [(u - 0.2, 10.5), (u + 0.2, 10.5), (u + 0.2, 12.6), (u - 0.2, 12.6)])
K.relief('blue', FRONT, 0.0, -1.0, 0.0, -0.2, 0.2, [(-0.9, 15.6), (0.9, 15.6), (0.9, 17.0), (0.0, 17.4), (-0.9, 17.0)])
for u in (-1.2, 0.0, 1.2):
    K.window(FRONT, u, 11.2, 0.8, 2.4, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=False, depth=0.35)
APSE = [(BX1, -5.0)] + [(BX1 + 5.2 * math.cos(a), 5.2 * math.sin(a)) for a in (-math.pi / 2 + math.pi * k / 5 for k in range(1, 5))] + [(BX1, 5.0)]
K.solid('stone', APSE, -0.2, 12.0)
polygon_roof('roof', [(x + (0.3 if x > BX1 else 0.0), y) for x, y in APSE], (BX1, 0.0, 15.2), 11.9)
for (ax, ay), (bx, by) in zip(APSE[1:-2], APSE[2:-1]):
    length = math.hypot(bx - ax, by - ay)
    K.window((ax + bx) / 2, (ay + by) / 2, 5.0, 1.1, 3.0, (by - ay) / length, -(bx - ax) / length, shape='round', frame='trim', glass='glass', depth=0.3)
for sy in (-1, 1):
    lathe(f'sideApse{sy}', M['euStone'], [(2.6 * S, 0.0), (2.6 * S, 7.2 * S)], PL.p(BX1, sy * 7.4, -0.2), segs=16)
    lathe(f'sideApseRoof{sy}', M['euRoof'], [(2.9 * S, 0.0), (2.9 * S, 0.2 * S), (0.0, 1.8 * S)], PL.p(BX1, sy * 7.4, 7.0), segs=16)

# ------------------------------------------------------------------ the atrium and its four porticoes
AX0, AX1, AY = -22.0, BX0, 9.0
CX0, CX1, CY = AX0 + 3.0, AX1 - 3.0, AY - 3.0
for x0, y0, x1, y1 in ((AX0, -AY, AX1, -AY + 1.0), (AX0, AY - 1.0, AX1, AY), (AX0, -AY, AX0 + 1.0, AY)):
    K.box('stone', x0, y0, x1, y1, -0.2, 6.2)
K.portal(AX0, 0.0, 0.0, 2.2, 3.8, -1.0, 0.0, orders=1, shape='round', frame='trim', inner='shade', step=0.3)
for x in (-18.0, -14.0, -10.0):
    K.window(x, -AY, 3.4, 0.9, 1.8, 0.0, -1.0, shape='round', frame='trim', glass='dark', depth=0.3)
SCREENS = ((CX0, -CY, CX1, -CY), (CX1, CY, CX0, CY), (CX0, CY, CX0, -CY), (CX1, -CY, CX1, CY))
for x0, y0, x1, y1 in SCREENS:                                                                   # the arcades, opening on to the court
    K.box('trim', min(x0, x1) - 0.35, min(y0, y1) - 0.35, max(x0, x1) + 0.35, max(y0, y1) + 0.35, -0.2, 4.8)
    n = int(round(math.hypot(x1 - x0, y1 - y0) / 2.0))
    K.row('dark', x1, y1, x0, y0, n, 0.0, 1.4, 3.4, shape='round', depth=0.9)
K.prism_x('roof', AX0, AX1, [(-AY, 6.0), (-CY + 0.6, 4.6), (-AY, 6.8)])
K.prism_x('roof', AX0, AX1, [(CY - 0.6, 4.6), (AY, 6.0), (AY, 6.8)])
K.prism_y('roof', -CY + 0.6, CY - 0.6, [(AX0, 6.0), (CX0 + 0.6, 4.6), (AX0, 6.8)])
K.prism_y('roof', -CY + 0.6, CY - 0.6, [(CX1 - 0.6, 4.6), (AX1, 6.0), (AX1, 6.8)])
lathe('wellHead', M['euTrim'], [(r * S, z * S) for r, z in ((0.9, 0.0), (0.9, 0.9), (1.0, 1.0), (0.0, 1.0))], PL.p((CX0 + CX1) / 2, 0.0, -0.1), segs=16)

# ------------------------------------------------------------------ the baptistery and the bell tower
BPC = (-27.5, 0.0)
OCT = [(BPC[0] + 5.0 * math.cos(math.pi / 8 + k * math.pi / 4), BPC[1] + 5.0 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('stone', OCT, -0.2, 7.6)
K.cornice('trim', OCT, 7.6, out=0.3, h=0.4)
polygon_roof('roof', offset_outline(OCT, 0.35), (BPC[0], BPC[1], 11.0), 7.5)
for k in range(8):
    a = (k + 1) * math.pi / 4
    K.window(BPC[0] + 4.62 * math.cos(a), BPC[1] + 4.62 * math.sin(a), 4.2, 0.8, 1.7, math.cos(a), math.sin(a), shape='round', frame='trim', glass='glass', depth=0.3)
TX0, TX1, TY0, TY1, TH = BPC[0] - 2.8, BPC[0] + 2.8, 5.4, 11.0, 26.0                           # the bell tower, north of it
TOWER = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
TCY = (TY0 + TY1) / 2
K.box('stone', TX0, TY0, TX1, TY1, -0.2, TH)
for z in (7.0, 13.0, 19.0):
    K.string_course('trim', TOWER, z, out=0.2, h=0.3)
K.cornice('trim', TOWER, TH, out=0.4, h=0.6)
for mx, my, nx, ny in (((TX0 + TX1) / 2, TY0, 0.0, -1.0), (TX0, TCY, -1.0, 0.0), (TX1, TCY, 1.0, 0.0), ((TX0 + TX1) / 2, TY1, 0.0, 1.0)):
    tx, ty = -ny, nx
    for u in (-0.75, 0.75):
        K.opening('dark', mx + tx * u, my + ty * u, 20.4, 1.0, 3.2, nx, ny, 'round', 0.5)
    K.relief('trim', mx, my, nx, ny, -0.2, 0.3, [(-0.12, 20.4), (0.12, 20.4), (0.12, 23.0), (-0.12, 23.0)])
    K.opening('dark', mx, my, 14.6, 0.5, 1.6, nx, ny, 'round', 0.4)
polygon_roof('roof', offset_outline(TOWER, 0.3), (BPC[0], TCY, TH + 5.4), TH - 0.05)
cylinder('towerCross', M['iron'], 0.07 * S, 2.0 * S, PL.p(BPC[0], TCY, TH + 5.2), segs=6)
bar('towerCrossBar', M['iron'], PL.p(BPC[0] - 0.5, TCY, TH + 6.6), PL.p(BPC[0] + 0.5, TCY, TH + 6.6), 0.1 * S)

# ------------------------------------------------------------------ the quay, the sea, pines and people
QY = 16.0
slab('sea', M['water'], [PL.xy(x, y) for x, y in ((-60.0, QY), (60.0, QY), (60.0, 80.0), (-60.0, 80.0))], G - 0.003, G, margin=0.005)
K.clipped('trim', [(-60.0, QY - 0.6), (60.0, QY - 0.6), (60.0, QY + 0.2), (-60.0, QY + 0.2)], -0.2, 0.4)
for x, y in ((-31.0, -10.0), (8.0, -17.0), (20.0, -15.0)):
    if PL.r(x, y) < PL.reach - 4.0:
        tree(f'pine{x:.0f}{y:.0f}', *PL.xy(x, y), h=9.0 * S, r=3.2 * S, mat='leafDark')
K.people([(rng.uniform(-28.0, 24.0), rng.uniform(-20.0, -12.5)) for _ in range(14)] + [(rng.uniform(CX0 + 1.0, CX1 - 1.0), rng.uniform(-4.0, 4.0)) for _ in range(3)]
         + [(rng.uniform(-20.0, 20.0), rng.uniform(11.5, 14.8)) for _ in range(4)], PL.people_scale(), seed=809)

K.build({'stone': M['euStone'], 'trim': M['euTrim'], 'roof': M['euRoof'], 'gold': M['euGold'], 'blue': M['euBlue'], 'white': M['euTrim'], 'glass': M['window'],
         'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door'], 'pine': M['leafDark'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('euphrasian')

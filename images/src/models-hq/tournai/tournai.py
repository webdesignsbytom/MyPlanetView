# Tournai Cathedral in the high-quality look (hq.py, parts.py), laid out in metres (the choir drawn
# shorter): Notre-Dame of Tournai in its blue-grey Tournai stone; the Romanesque nave with its round-
# arched aisle and clerestory windows between pilaster strips, the arched friezes under its eaves; the
# trefoil transept, each arm ending in its round apse with three storeys of windows and a dwarf gallery
# under a conical roof; the five towers round the crossing, the four at its corners with their tiers of
# blind arcades and open belfry arches between string courses under tall slate pyramids, the central
# lantern tower with its own arcades and spire, each with a ball and cross; the high Gothic choir with
# its tall traceried windows, buttresses with pinnacles and flying buttresses, its ambulatory and its
# polygonal apse under a steep slate roof; the west front's Gothic porch of three arches with its
# parapet, the rose window in the gable over it, and the stair turrets either side with their spirelets;
# the cobbled square with lamps, lime trees and people.
# Run: blender -b --factory-startup -P tournai.py -- tournai-1024.png 1024 tournai.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1171)
PL = Plan(0.0236, origin=(52.0, 0.0))
S = PL.S
M['tnCobble'] = masonry('tnCobble', '#b3ada3', '#938d83', scale=170.0, vary='#a8a298')
bpy.data.objects['turf'].data.materials[0] = M['tnCobble']
M['tnStone'] = cavity(ashlar('tnStone', '#8f9496', '#6d7274', '#848a8c', 1.4, 0.55, S), 0.02, 0.4)
M['tnTrim'] = material('tnTrim', '#a8acab', 0.65, vary='#9ca09f', vary_scale=14, bump=0.06, bump_scale=200)
M['tnShade'] = material('tnShade', '#6c7173', 0.8, vary='#62676a', vary_scale=14)
M['tnSlateX'] = banded(material('tnSlateX', '#4b5462', 0.55, vary='#424a57', vary_scale=14, bump=0.12, bump_scale=220), 'X', 160.0, strength=0.2)
M['tnSlateY'] = banded(material('tnSlateY', '#4b5462', 0.55, vary='#424a57', vary_scale=14, bump=0.12, bump_scale=220), 'Y', 160.0, strength=0.2)
M['tnSlate'] = banded(material('tnSlate', '#4b5462', 0.55, vary='#424a57', vary_scale=14, bump=0.12, bump_scale=220), 'Z', 160.0, strength=0.2)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def outward(pts):
    """Each side of a polygon (counter-clockwise) with its outward normal."""
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        length = math.hypot(bx - ax, by - ay)
        yield (ax, ay), (bx, by), (by - ay) / length, -(bx - ax) / length, length


def cross_finial(x, y, z, name):
    lathe(f'{name}Ball', M['gold'], [(0.0, 0.0), (0.5 * S, 0.3 * S), (0.5 * S, 0.7 * S), (0.0, 1.0 * S)], PL.p(x, y, z), segs=12, smooth=True)
    cylinder(f'{name}Cross', M['gold'], 0.1 * S, 3.0 * S, PL.p(x, y, z + 0.9), segs=6)
    bar(f'{name}CrossBar', M['gold'], PL.p(x - 0.8, y, z + 3.0), PL.p(x + 0.8, y, z + 3.0), 0.18 * S)


def tower(x0, y0, x1, y1, z0, top, tiers, rise, name):
    """A Romanesque tower from z0 to `top`: blind arcades then open belfry arches in tiers between
    string courses, a cornice with its arched frieze, and a slate pyramid with its ball and cross."""
    sq = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('stone', x0, y0, x1, y1, z0, top)
    for z in tiers:
        K.string_course('trim', sq, z, out=0.3, h=0.4)
    for (ax, ay), (bx, by), nx, ny, length in outward(sq):
        n = max(2, round(length / 2.4))
        for z0_, z1_ in zip(tiers, tiers[1:] + [top - 1.2]):
            h = z1_ - z0_ - 1.6
            if z0_ < 30.0:
                K.row('shade', ax, ay, bx, by, n + 1, z0_ + 0.8, length / (n + 1) - 0.7, h, 'round', 0.24)
            else:
                K.row('trim', ax, ay, bx, by, n, z0_ + 0.6, length / n - 0.5, h + 0.2, 'round', 0.3)
                K.row('dark', ax, ay, bx, by, n, z0_ + 0.8, length / n - 1.1, h - 0.2, 'round', 0.38)
        K.row('shade', ax, ay, bx, by, round(length / 1.2), top - 1.0, 0.8, 0.7, 'round', 0.22)
    K.cornice('trim', sq, top + 0.5, out=0.6, h=0.8)
    K.hip('slate', x0, y0, x1, y1, top + 0.4, rise, over=0.25)
    cross_finial((x0 + x1) / 2, (y0 + y1) / 2, top + 0.4 + rise - 0.3, name)


# ------------------------------------------------------------------ the Romanesque nave and aisles
NX1 = 48.0
NAVE = [(0.0, -5.5), (NX1, -5.5), (NX1, 5.5), (0.0, 5.5)]
AISLES = [(0.0, -11.5), (NX1, -11.5), (NX1, 11.5), (0.0, 11.5)]
K.solid('stone', NAVE, -0.2, 24.0)
K.solid('stone', AISLES, -0.2, 13.0)
K.plinth('trim', AISLES, h=1.0, out=0.3)
K.band('trim', AISLES, 12.4, 13.0, 0.4)
K.band('trim', NAVE, 23.4, 24.0, 0.4)
K.prism_x('slateX', -0.6, NX1, [(-6.4, 23.8), (6.4, 23.8), (0.0, 33.0)])
for s in (-1, 1):
    K.prism_x('slateX', -0.4, NX1, [(s * 12.2, 12.8), (s * 5.4, 12.8), (s * 5.4, 18.4)])
    a, b = ((0.0, -11.5), (40.0, -11.5)) if s < 0 else ((40.0, 11.5), (0.0, 11.5))
    K.row('shade', *a, *b, 26, 11.6, 0.9, 0.7, 'round', 0.22)
    a, b = ((0.0, -5.5), (NX1, -5.5)) if s < 0 else ((NX1, 5.5), (0.0, 5.5))
    K.row('shade', *a, *b, 32, 22.6, 0.9, 0.7, 'round', 0.22)
    K.pilasters(*((0.0, -11.5, 40.0, -11.5) if s < 0 else (40.0, 11.5, 0.0, 11.5)), 8, 1.0, 12.4, w=0.9, out=0.35, role='trim', capitals=False)
    for k in range(8):
        x = 40.0 * (k + 0.5) / 8
        K.window(x, s * 11.5, 3.6, 1.6, 4.4, 0.0, float(s), shape='round', frame='trim', glass='glass', bars=False)
        K.window(x, s * 11.5, 9.0, 1.0, 1.9, 0.0, float(s), shape='round', frame='trim', glass='glass', bars=False, sill=False)
    for k in range(9):
        K.window(NX1 * (k + 0.5) / 9, s * 5.5, 19.2, 1.4, 3.0, 0.0, float(s), shape='round', frame='trim', glass='glass', bars=False)

# ------------------------------------------------------------------ the trefoil transept and its apses
TX0, TX1, TY = 48.0, 62.0, 30.0
K.solid('stone', [(TX0, -TY), (TX1, -TY), (TX1, TY), (TX0, TY)], -0.2, 24.0)
K.prism_y('slateY', -TY, TY, [(TX0 - 0.6, 23.8), (TX1 + 0.6, 23.8), ((TX0 + TX1) / 2, 33.0)])
for s in (-1, 1):
    K.band('trim', [(TX0, s * 5.5), (TX0, s * TY), (TX1, s * TY), (TX1, s * 5.5)], 23.4, 24.0, 0.4)
    K.plinth('trim', [(TX0, s * 14.0), (TX0, s * TY), (TX1, s * TY), (TX1, s * 14.0)], h=1.0, out=0.3)
    for y in (s * 18.5, s * 25.0):
        for z, h in ((3.6, 4.4), (11.0, 4.2), (18.0, 3.6)):
            K.window(TX0, y, z, 1.6, h, -1.0, 0.0, shape='round', frame='trim', glass='glass', bars=False)
    acx, acy = (TX0 + TX1) / 2, s * TY
    lathe(f'transeptApse{s}', M['tnStone'], [(7.0 * S, 0.0), (7.0 * S, 24.2 * S)], PL.p(acx, acy, -0.2), segs=40)
    lathe(f'transeptApsePlinth{s}', M['tnTrim'], [(7.4 * S, 0.0), (7.4 * S, 1.2 * S), (0.0, 1.2 * S)], PL.p(acx, acy, -0.2), segs=40)
    for z in (8.8, 16.4, 23.4):
        lathe(f'transeptApseBand{s}{z:.0f}', M['tnTrim'], [(7.4 * S, 0.0), (7.4 * S, 0.55 * S), (0.0, 0.55 * S)], PL.p(acx, acy, z), segs=40)
    lathe(f'transeptApseRoof{s}', M['tnSlate'], [(7.7 * S, 0.0), (7.7 * S, 0.3 * S), (0.0, 9.2 * S)], PL.p(acx, acy, 23.9), segs=40)
    for k in range(7):
        a = s * (math.pi * (k + 0.5) / 7)
        c, s_ = math.cos(a), math.sin(a)
        K.window(acx + 7.0 * c, acy + 7.0 * s_, 3.4, 1.5, 4.2, c, s_, shape='round', frame='trim', glass='glass', bars=False)
        K.window(acx + 7.0 * c, acy + 7.0 * s_, 10.8, 1.5, 4.0, c, s_, shape='round', frame='trim', glass='glass', bars=False)
        b = s * (math.pi * k / 7)
        K.turned_box('trim', acx + 7.15 * math.cos(b), acy + 7.15 * math.sin(b), 0.8, 0.8, -0.2, 16.4, b)
    for k in range(16):
        a = s * (math.pi * (k + 0.5) / 16)
        K.opening('dark', acx + 7.0 * math.cos(a), acy + 7.0 * math.sin(a), 18.2, 0.85, 3.4, math.cos(a), math.sin(a), 'round', 0.4)
        K.opening('trim', acx + 7.0 * math.cos(a + s * math.pi / 32), acy + 7.0 * math.sin(a + s * math.pi / 32), 17.0, 0.35, 5.0, math.cos(a), math.sin(a), 'rect', 0.5)

# ------------------------------------------------------------------ the five towers
for s in (-1, 1):
    for x0 in (40.5, 62.5):
        y0, y1 = sorted((s * 7.0, s * 14.0))
        tower(x0, y0, x0 + 7.0, y1, -0.2, 52.0, [13.0, 20.0, 27.0, 34.5, 42.0], 30.0, f'tower{x0:.0f}{s}')
tower(49.0, -6.0, 61.0, 6.0, 23.0, 47.0, [24.0, 31.0, 39.0], 31.0, 'crossing')

# ------------------------------------------------------------------ the Gothic choir: walls, windows, buttresses, apse, roofs
CX0, CX1 = 62.0, 100.0
K.solid('stone', [(CX0, -6.5), (CX1, -6.5), (CX1, 6.5), (CX0, 6.5)], -0.2, 33.0)
K.solid('stone', [(CX0, -13.0), (CX1, -13.0), (CX1, 13.0), (CX0, 13.0)], -0.2, 15.0)
K.prism_x('slateX', CX0, CX1, [(-7.3, 32.8), (7.3, 32.8), (0.0, 45.0)])
lathe('ambulatory', M['tnStone'], [(13.0 * S, 0.0), (13.0 * S, 15.2 * S)], PL.p(CX1, 0.0, -0.2), segs=24)
lathe('ambulatoryRoof', M['tnSlate'], [(13.8 * S, 0.0), (13.8 * S, 0.3 * S), (6.4 * S, 5.4 * S)], PL.p(CX1, 0.0, 14.8), segs=24)
lathe('apse', M['tnStone'], [(6.5 * S, 0.0), (6.5 * S, 18.4 * S)], PL.p(CX1, 0.0, 14.8), segs=12)
lathe('apseBand', M['tnTrim'], [(6.95 * S, 0.0), (6.95 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(CX1, 0.0, 32.6), segs=12)
lathe('apseRoof', M['tnSlate'], [(7.3 * S, 0.0), (7.3 * S, 0.3 * S), (0.0, 12.2 * S)], PL.p(CX1, 0.0, 32.9), segs=12)
cross_finial(CX1, 0.0, 44.8, 'apseCross')
for k in range(5):
    a = -math.radians(60.0) + math.radians(30.0) * k
    c, s_ = math.cos(a), math.sin(a)
    K.gothic_window(CX1 + 6.3 * c, 6.3 * s_, 18.8, 2.0, 11.0, c, s_, lights=2, frame='trim')
    K.gothic_window(CX1 + 12.8 * c, 12.8 * s_, 3.2, 2.2, 8.4, c, s_, lights=2, frame='trim')
    K.buttress(CX1 + 13.0 * math.cos(a + math.radians(15)), 13.0 * math.sin(a + math.radians(15)), math.cos(a + math.radians(15)), math.sin(a + math.radians(15)),
               1.2, 1.9, 14.0, steps=2, role='stone')
for s in (-1, 1):
    K.relief('trim', (CX0 + CX1) / 2, s * 13.0, 0.0, float(s), -0.1, 0.4, [(-(CX1 - CX0) / 2, 14.4), ((CX1 - CX0) / 2, 14.4), ((CX1 - CX0) / 2, 15.0), (-(CX1 - CX0) / 2, 15.0)])
    K.prism_x('slateX', CX0, CX1, [(s * 13.8, 14.8), (s * 6.4, 14.8), (s * 6.4, 20.2)])
    for k in range(6):
        x = CX0 + 3.2 + 6.2 * k
        K.gothic_window(x + 3.1, s * 13.0, 3.2, 2.4, 8.6, 0.0, float(s), lights=2, frame='trim')
        K.gothic_window(x + 3.1, s * 6.5, 21.0, 2.8, 10.0, 0.0, float(s), lights=2, frame='trim')
        K.buttress(x, s * 13.0, 0.0, float(s), 1.4, 2.0, 14.6, steps=2, role='stone')
        K.pinnacle(x, s * 14.0, 14.6, 6.4, 1.3, shaft='stone', top='trim', crockets='trim')
        K.flying_buttress(x, s * 14.0, 18.4, x, s * 6.7, 28.5, w=0.8, thick=1.0, drop=3.0, role='stone')
    K.row('shade', *((CX0, -6.5, CX1, -6.5) if s < 0 else (CX1, 6.5, CX0, 6.5)), 34, 31.6, 0.9, 0.7, 'round', 0.22)

# ------------------------------------------------------------------ the west front: porch, gable, rose, stair turrets
PX0 = -6.0
K.box('stone', PX0, -11.5, 0.0, 11.5, -0.2, 9.0)
K.plinth('trim', [(PX0, -11.5), (0.0, -11.5), (0.0, 11.5), (PX0, 11.5)], h=1.0, out=0.3)
K.cornice('trim', [(PX0, -11.5), (0.0, -11.5), (0.0, 11.5), (PX0, 11.5)], 9.4, out=0.5, h=0.8)
K.box('lead', PX0 + 0.3, -11.2, -0.3, 11.2, 9.0, 9.25)
K.parapet([(PX0 + 0.2, -11.3), (PX0 + 0.2, 11.3)], 9.4, h=1.1, spacing=0.8, role='trim')
for y in (-7.0, 0.0, 7.0):
    K.opening('trim', PX0, y, -0.1, 5.4, 7.6, -1.0, 0.0, 'pointed', 0.55)
    K.opening('dark', PX0, y, 0.0, 4.4, 7.0, -1.0, 0.0, 'pointed', 0.8)
    K.relief('trim', PX0, y, -1.0, 0.0, -0.2, 0.7, [(-3.0, 7.4), (3.0, 7.4), (0.0, 9.0)])
K.relief('stone', 0.0, 0.0, -1.0, 0.0, -0.5, 0.4, [(-5.9, 23.8), (5.9, 23.8), (0.0, 33.2)])
K.relief('trim', 0.0, 0.0, -1.0, 0.0, -0.6, 0.55, [(-6.4, 23.5), (6.4, 23.5), (6.4, 24.1), (-6.4, 24.1)])
K.rose(0.0, 0.0, 17.0, 3.2, -1.0, 0.0, M['tnTrim'], M['window'], spokes=16)
for s in (-1, 1):
    K.window(0.0, s * 8.5, 9.9, 1.4, 2.3, -1.0, 0.0, shape='round', frame='trim', glass='glass', bars=False)
    lathe(f'stairTurret{s}', M['tnStone'], [(1.5 * S, 0.0), (1.5 * S, 30.2 * S)], PL.p(-0.4, s * 11.3, -0.2), segs=8)
    for z in (13.0, 24.0):
        lathe(f'stairTurretBand{s}{z:.0f}', M['tnTrim'], [(1.75 * S, 0.0), (1.75 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(-0.4, s * 11.3, z - 0.2), segs=8)
    K.spire(-0.4, s * 11.3, 30.0, 1.7, 7.0, M['tnSlate'], sides=8, finial='ball', name=f'stairSpire{s}')

# ------------------------------------------------------------------ the square: lamps, lime trees, people
for x, y in ((-12.0, -16.0), (-12.0, 16.0), (20.0, -20.0), (76.0, -22.0)):
    if PL.r(x, y) < PL.reach - 3.0:
        K.lamp(x, y, 4.5)
for x, y in ((14.0, 26.0), (86.0, 24.0)):
    if PL.r(x, y) < PL.reach - 5.0:
        tree(f'lime{x:.0f}{y:.0f}', *PL.xy(x, y), h=12.0 * S, r=4.2 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-16.0, -8.0), rng.uniform(-14.0, 14.0)) for _ in range(10)] + [(rng.uniform(4.0, 90.0), rng.uniform(-26.0, -17.0)) for _ in range(12)],
         PL.people_scale(), seed=1171)

K.build({'stone': M['tnStone'], 'trim': M['tnTrim'], 'shade': M['tnShade'], 'slate': M['tnSlate'], 'slateX': M['tnSlateX'], 'slateY': M['tnSlateY'],
         'lead': M['lead'], 'glass': M['window'], 'dark': M['shadow'], 'door': M['door'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(25.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('tournai')

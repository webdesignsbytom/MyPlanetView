# Bolgar, Russia, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and kept low, as a
# museum model: the White Mosque in the middle, on its marble podium with the arcaded galleries round its courtyard
# and the fountain basin, the prayer hall with its pointed portal and tall windows, the small corner cupolas and the
# great silver-blue dome on its drum with the gilt finial and crescent, and the four slim minarets at the podium's
# corners with their balconies and silver-blue caps; beside it the medieval stone ruins of old Bolgar: the low walls
# and pier stubs of the cathedral mosque, the stump of the Great Minaret at its corner, and behind them the North
# Mausoleum, square below and octagonal above under its tent roof; the paths between them, grouped clumps of oak and
# birch, the meadow, and visitors.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P bolgar.py -- bolgar-1024.png 1024 bolgar.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.027)
S = PL.S
PX0, PY0, PX1, PY1, PZ = -37.0, -19.0, 9.0, 27.0, 1.5      # the White Mosque's podium and its height
HX0, HY0, HX1, HY1, HH = -24.0, 2.0, -4.0, 22.0, 11.0      # the prayer hall, over the podium
RX0, RY0, RX1, RY1 = 18.0, -6.0, 46.0, 18.0                # the cathedral mosque's ruined walls
MAUS = (33.0, 30.0)                                       # the North Mausoleum's middle

# ------------------------------------------------------------------ materials
WHITE = material('blWhite', '#f4f3ef', 0.55, vary='#ebe9e3', vary_scale=60, bump=0.04, bump_scale=400)
TRIM = material('blTrim', '#dedbd2', 0.6, vary='#d5d1c7', vary_scale=60)
DOME = material('blDome', '#9fb8c8', 0.3, vary='#93adbe', vary_scale=40, metallic=0.5)
MARBLE = material('blMarble', '#e9e6de', 0.5, vary='#e2dfd6', vary_scale=60)
MARBLE2 = material('blMarble2', '#d9d5cb', 0.5, vary='#d1cdc2', vary_scale=60)
JOINT = material('blJoint', '#aaa59b', 0.8)
WATER = material('blWater', '#6aa8c0', 0.1, vary='#78b3c9', vary_scale=8, coat=0.5)
RUBBLE = material('blRubble', '#cbbf9f', 0.9, vary='#bfb293', vary_scale=80, bump=0.6, bump_scale=900)
RUIN = material('blRuin', '#c9ae82', 0.9, vary='#b89d73', vary_scale=80, bump=0.6, bump_scale=900)
STUMP = material('blStump', '#a38c6f', 0.9, vary='#957f63', vary_scale=80, bump=0.6, bump_scale=900)
PAVE = material('blPave', '#9b9081', 0.9, vary='#8f8576', vary_scale=60)
PAVE2 = material('blPave2', '#8a8073', 0.9, vary='#7f7669', vary_scale=60)
PJOINT = material('blPaveJoint', '#5f584f', 0.95)
SHADE = material('blShade', '#c3bfb4', 0.8)
TENT = material('blTent', '#7f878d', 0.45, vary='#767e84', vary_scale=120)
DARK = material('blDark', '#2b2d31', 0.9)
RECESS = material('blRecess', '#cfccc3', 0.8)

# ------------------------------------------------------------------ the ground: the meadow on the bluff
land = Land(grass=('#5f9440', '#54873a'), earth='#5c9140', cut='#5a8c3e')
land.build()
K = Kit(PL)


def gz(x, y):
    """The ground's height in metres under (x, y) metres."""
    return land.z(x * S, y * S) / S


def finial(name, x, y, z, k):
    """A gilt finial k metres tall: a stem, three balls and the crescent at its tip, facing the camera's side."""
    lathe(name, M['gold'], [(a * k * S, b * k * S) for a, b in ((0.0, 0.0), (0.06, 0.0), (0.06, 0.2), (0.2, 0.28), (0.2, 0.42), (0.06, 0.5), (0.15, 0.56),
                                                                  (0.15, 0.68), (0.05, 0.74), (0.05, 0.8))], PL.p(x, y, z), segs=16, smooth=True)
    pts = [(math.sin(a) * 0.22 * k, 0.98 * k - math.cos(a) * 0.18 * k) for a in [math.radians(v) for v in range(-120, 121, 40)]]
    for k2, ((u0, z0), (u1, z1)) in enumerate(zip(pts, pts[1:])):
        bar(f'{name}Crescent{k2}', M['gold'], PL.p(x + u0, y, z + z0), PL.p(x + u1, y, z + z1), 0.06 * k * S)


def flagstones(x0, y0, x1, y1, z, size, light, dark, joint='joint'):
    """A floor of flagstones in two tones on their darker joints, its top at z."""
    K.box(joint, x0, y0, x1, y1, z - 0.15, z - 0.02)
    ni, nj = max(1, round((x1 - x0) / size)), max(1, round((y1 - y0) / size))
    fw, fd = (x1 - x0) / ni, (y1 - y0) / nj
    for i in range(ni):
        for j in range(nj):
            K.box(light if (7 * i + 3 * j) % 3 else dark, x0 + fw * i + 0.06, y0 + fd * j + 0.06, x0 + fw * (i + 1) - 0.06, y0 + fd * (j + 1) - 0.06,
                  z - 0.15, z + 0.04)


# ------------------------------------------------------------------ the White Mosque's podium, its courtyard, galleries and fountain
PO = [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)]
K.box('white', PX0, PY0, PX1, PY1, -0.3, PZ - 0.15)
K.band('trim', PO, PZ - 0.35, PZ + 0.05, 0.2)
K.box('trim', PX0 - 0.7, PY0 - 0.7, PX1 + 0.7, PY1 + 0.7, -0.3, 0.3)                                       # the step round the podium's foot
K.row('shade', PX0 + 1.5, PY0, -20.0, PY0, 6, 0.5, 2.0, 0.6, 'rect', 0.1)                                # the sunk panels along its front
K.row('shade', -8.0, PY0, PX1 - 1.5, PY0, 5, 0.5, 2.0, 0.6, 'rect', 0.1)
flagstones(PX0 + 0.3, PY0 + 0.3, PX1 - 0.3, PY1 - 0.3, PZ, 2.4, 'marble', 'marble2')
for k in range(5):                                                    # the steps up from the path
    K.box('white', -19.0, PY0 - 2.5 + 0.5 * k, -9.0, PY0, -0.3, PZ * (k + 1) / 5)
for gx0, gy0, gx1, gy1 in ((PX0, PY0 + 4.0, PX0 + 4.0, PY1), (PX1 - 4.0, PY0 + 4.0, PX1, PY1), (PX0 + 4.0, PY1 - 4.0, PX1 - 4.0, PY1)):
    K.box('white', gx0, gy0, gx1, gy1, PZ - 0.1, PZ + 6.0)
    K.band('trim', [(gx0, gy0), (gx1, gy0), (gx1, gy1), (gx0, gy1)], PZ + 5.6, PZ + 6.0, 0.3)
    K.band('white', [(gx0, gy0), (gx1, gy0), (gx1, gy1), (gx0, gy1)], PZ + 6.0, PZ + 6.7, -0.3)
K.row('recess', PX0 + 4.0, PY0 + 4.0, PX0 + 4.0, PY1 - 4.0, 9, PZ, 2.6, 4.4, 'pointed', 0.4)             # the galleries' arches to the courtyard
K.row('recess', PX1 - 4.0, PY1 - 4.0, PX1 - 4.0, PY0 + 4.0, 9, PZ, 2.6, 4.4, 'pointed', 0.4)
K.row('recess', PX0 + 4.0, PY1 - 4.0, PX1 - 4.0, PY1 - 4.0, 9, PZ, 2.6, 4.4, 'pointed', 0.4)
K.row('shade', PX0, PY1 - 4.0, PX0, PY0 + 4.0, 8, PZ + 0.9, 2.4, 3.8, 'pointed', 0.35)                   # and their blind arches outside
K.row('shade', PX1, PY0 + 4.0, PX1, PY1 - 4.0, 8, PZ + 0.9, 2.4, 3.8, 'pointed', 0.35)
for gx0, gx1 in ((PX0, PX0 + 4.0), (PX1 - 4.0, PX1)):
    K.portal((gx0 + gx1) / 2, PY0 + 4.0, PZ, 2.2, 4.2, 0.0, -1.0, orders=1, shape='pointed', frame='trim', inner='recess', door='dark', step=0.35)
K.box('trim', -19.5, -14.5, -8.5, -5.5, PZ - 0.1, PZ + 0.55)                                              # the fountain basin
K.box('water', -19.0, -14.0, -9.0, -6.0, PZ - 0.1, PZ + 0.45)
lathe('blFountain', TRIM, [(0.0, 0.0), (1.0 * S, 0.0), (0.9 * S, 0.4 * S), (0.3 * S, 0.6 * S), (0.25 * S, 1.5 * S), (0.7 * S, 1.7 * S), (0.0, 1.9 * S)],
      PL.p(-14.0, -10.0, PZ + 0.45), segs=20, smooth=True)

# ------------------------------------------------------------------ the prayer hall: portal, windows, corner cupolas, drum and the great dome
HO = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
K.box('white', HX0, HY0, HX1, HY1, PZ - 0.1, PZ + HH)
K.band('trim', HO, PZ + HH - 0.8, PZ + HH, 0.4)
K.band('white', HO, PZ + HH, PZ + HH + 0.9, -0.4)
for (ax, ay), (bx, by) in zip(HO, HO[1:] + HO[:1]):
    nx, ny = (by - ay) / 20.0, (ax - bx) / 20.0
    for u in ((0.17, 0.83) if ny < 0.0 else (0.17, 0.5, 0.83)):
        K.gothic_window(ax + (bx - ax) * u, ay + (by - ay) * u, PZ + 2.5, 2.2, 6.0, nx, ny, lights=2, frame='trim', glass='glass', depth=0.4)
K.box('white', -18.5, HY0 - 1.2, -9.5, HY0 + 0.2, PZ - 0.1, PZ + HH + 2.5)                               # the portal's frame, standing proud
K.portal(-14.0, HY0 - 1.2, PZ, 4.4, 7.4, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='recess', door='door', step=0.35)
DX, DY = (HX0 + HX1) / 2, (HY0 + HY1) / 2
lathe('blDrum', WHITE, [(0.0, 0.0), (7.2 * S, 0.0), (7.2 * S, 4.6 * S), (0.0, 4.6 * S)], PL.p(DX, DY, PZ + HH - 0.5), segs=16)
lathe('blDrumCornice', TRIM, [(0.0, 0.0), (7.7 * S, 0.0), (7.7 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(DX, DY, PZ + HH + 4.0), segs=16)
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    r = 7.2 * math.cos(math.pi / 16)
    K.window(DX + r * math.cos(a), DY + r * math.sin(a), PZ + HH + 0.9, 0.9, 2.4, math.cos(a), math.sin(a), shape='pointed', frame='trim', glass='glass',
             sill=False, bars=False, depth=0.3)
GREAT = [(0.0, 0.0), (7.4, 0.0), (7.9, 2.0), (7.8, 4.2), (7.0, 6.6), (5.4, 9.0), (3.2, 11.2), (1.2, 12.8), (0.3, 13.6), (0.0, 13.8)]
lathe('blDome', DOME, [(a * S, b * S) for a, b in GREAT], PL.p(DX, DY, PZ + HH + 4.5), segs=48, smooth=True)
finial('blDomeFinial', DX, DY, PZ + HH + 18.1, 3.6)
for cx, cy in ((HX0 + 2.2, HY0 + 2.2), (HX1 - 2.2, HY0 + 2.2), (HX0 + 2.2, HY1 - 2.2), (HX1 - 2.2, HY1 - 2.2)):
    lathe(f'blCupolaDrum{cx:+.0f}{cy:+.0f}', WHITE, [(0.0, 0.0), (1.6 * S, 0.0), (1.6 * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(cx, cy, PZ + HH + 0.8), segs=16)
    lathe(f'blCupola{cx:+.0f}{cy:+.0f}', DOME, [(a * S, b * S) for a, b in ((0.0, 0.0), (1.8, 0.0), (1.7, 1.0), (1.1, 2.0), (0.3, 2.7), (0.0, 2.8))],
          PL.p(cx, cy, PZ + HH + 2.4), segs=24, smooth=True)
    finial(f'blCupolaFinial{cx:+.0f}{cy:+.0f}', cx, cy, PZ + HH + 5.1, 1.4)

# ------------------------------------------------------------------ the four minarets at the podium's corners
for mx, my in ((PX0 + 2.0, PY0 + 2.0), (PX1 - 2.0, PY0 + 2.0), (PX0 + 2.0, PY1 - 2.0), (PX1 - 2.0, PY1 - 2.0)):
    tag = f'{mx:+.0f}{my:+.0f}'
    K.box('white', mx - 2.0, my - 2.0, mx + 2.0, my + 2.0, PZ - 0.1, PZ + 7.5)
    K.band('trim', [(mx - 2.0, my - 2.0), (mx + 2.0, my - 2.0), (mx + 2.0, my + 2.0), (mx - 2.0, my + 2.0)], PZ + 7.1, PZ + 7.6, 0.25)
    lathe(f'blMinaret{tag}', WHITE, [(0.0, 0.0), (1.55 * S, 0.0), (1.4 * S, 26.0 * S), (1.15 * S, 26.0 * S), (1.15 * S, 31.0 * S), (0.0, 31.0 * S)],
          PL.p(mx, my, PZ + 7.5), segs=16)
    for zb in (18.5, 27.0):                                           # the balconies, each on its corbel ring with its railing
        lathe(f'blBalcony{tag}{zb:.0f}', TRIM, [(0.0, 0.0), (1.5 * S, 0.0), (2.3 * S, 0.7 * S), (2.3 * S, 1.0 * S), (2.15 * S, 1.0 * S), (2.15 * S, 1.9 * S),
                                                 (2.3 * S, 1.9 * S), (2.3 * S, 2.1 * S), (0.0, 2.1 * S)], PL.p(mx, my, PZ + 7.5 + zb), segs=16)
    lathe(f'blMinaretCap{tag}', DOME, [(a * S, b * S) for a, b in ((0.0, 0.0), (1.45, 0.0), (1.4, 1.2), (0.9, 3.2), (0.3, 4.6), (0.0, 5.0))],
          PL.p(mx, my, PZ + 38.5), segs=16, smooth=True)
    finial(f'blMinaretFinial{tag}', mx, my, PZ + 43.3, 1.6)

# ------------------------------------------------------------------ the ruins: the cathedral mosque's low walls and piers, the Great Minaret's stump
flagstones(RX0 + 1.2, RY0 + 1.2, RX1 - 1.2, RY1 - 1.2, 0.08, 2.0, 'pave', 'pave2', joint='pjoint')     # the worn floor of the roofless hall
for x0, y0, x1, y1 in ((RX0, RY0, 29.0, RY0 + 1.4), (33.0, RY0, RX1, RY0 + 1.4), (RX0, RY1 - 1.4, RX1, RY1), (RX0, RY0, RX0 + 1.4, 3.0),
                       (RX0, 7.0, RX0 + 1.4, RY1), (RX1 - 1.4, RY0, RX1, RY1)):
    K.box('ruin', x0, y0, x1, y1, -0.3, 2.2)
for x0, y0, x1, y1, z1 in ((26.8, RY0 - 0.2, 29.0, RY0 + 1.7, 3.1), (33.0, RY0 - 0.2, 35.2, RY0 + 1.7, 2.9), (RX0 - 0.2, 0.8, RX0 + 1.7, 3.0, 3.0),
                           (RX0 - 0.2, 7.0, RX0 + 1.7, 9.2, 2.8), (21.5, RY1 - 1.4, 25.0, RY1, 2.8), (36.5, RY1 - 1.4, 39.0, RY1, 2.6),
                           (RX1 - 1.4, -2.0, RX1, 1.0, 2.7), (RX1 - 1.4, 10.0, RX1, 13.0, 2.9)):   # the broken ends at the gaps, the higher stretches
    K.box('ruin', x0, y0, x1, y1, -0.3, z1)
for i in range(3):                                                    # the piers that held the roof
    for j in range(3):
        px, py = RX0 + 7.0 + 7.0 * i, RY0 + 6.0 + 6.0 * j
        K.box('ruin', px - 1.2, py - 1.2, px + 1.2, py + 1.2, -0.3, 0.45)
        K.box('ruin', px - 0.9, py - 0.9, px + 0.9, py + 0.9, 0.4, 1.3 + 0.35 * ((2 * i + j) % 3))
for k, (bx, by, a) in enumerate(((23.0, -9.5, 0.4), (40.0, -8.8, 1.1), (48.5, 6.0, 0.2), (27.5, 3.5, 0.9), (41.0, 14.0, 1.6))):   # fallen blocks
    K.turned_box('ruin', bx, by, 1.4, 0.9, -0.2, 0.55, a)
SX, SY = RX0 - 2.5, RY0 - 2.5
lathe('blGreatMinaretPlinth', STUMP, [(0.0, 0.0), (4.3 * S, 0.0), (4.3 * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(SX, SY, -0.3), segs=8)
lathe('blGreatMinaretBase', STUMP, [(0.0, 0.0), (3.6 * S, 0.0), (3.6 * S, 4.8 * S), (3.2 * S, 5.2 * S), (0.0, 5.2 * S)], PL.p(SX, SY, -0.3), segs=8)
lathe('blGreatMinaretStump', STUMP, [(0.0, 0.0), (2.6 * S, 0.0), (2.5 * S, 7.0 * S), (0.0, 7.0 * S)], PL.p(SX, SY, 4.8), segs=24)
for zb in (7.4, 9.9):                                                 # its string courses
    lathe(f'blGreatMinaretBand{zb:.0f}', STUMP, [(0.0, 0.0), (2.85 * S, 0.0), (2.85 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(SX, SY, zb), segs=24)
lathe('blGreatMinaretHollow', DARK, [(0.0, 0.0), (1.75 * S, 0.0), (1.75 * S, 0.04 * S), (0.0, 0.04 * S)], PL.p(SX, SY, 11.8), segs=24)
for k, (a, h) in enumerate(((0.3, 1.9), (1.0, 0.7), (1.7, 1.3), (2.4, 0.4), (3.1, 1.6), (3.8, 0.9), (4.5, 2.2), (5.3, 0.6))):   # its broken top
    K.turned_box('stump', SX + 2.05 * math.cos(a), SY + 2.05 * math.sin(a), 1.2, 0.9, 11.6, 11.8 + h, a)
DA = math.radians(292.5)                                              # the door on the base's face towards the camera
K.opening('dark', SX + 3.33 * math.cos(DA), SY + 3.33 * math.sin(DA), 0.6, 1.1, 2.2, math.cos(DA), math.sin(DA), 'pointed', 0.3)

# ------------------------------------------------------------------ the North Mausoleum: square below, octagonal above, its tent roof
mx, my = MAUS
MO = [(mx - 5.4, my - 5.4), (mx + 5.4, my - 5.4), (mx + 5.4, my + 5.4), (mx - 5.4, my + 5.4)]
K.box('rubble', mx - 5.4, my - 5.4, mx + 5.4, my + 5.4, -0.3, 8.4)
K.band('rubble', MO, -0.3, 1.0, 0.35)
K.band('rubble', MO, 7.9, 8.6, 0.35)
K.portal(mx, my - 5.4, 0.0, 2.2, 4.3, 0.0, -1.0, orders=2, shape='pointed', frame='rubble', inner='recess', door='dark', step=0.4)
K.opening('dark', mx - 5.4, my, 2.4, 1.2, 2.6, -1.0, 0.0, 'pointed', 0.35)
lathe('blMausoleumOct', RUBBLE, [(0.0, 0.0), (5.2 * S, 0.0), (5.2 * S, 3.8 * S), (0.0, 3.8 * S)], PL.p(mx, my, 8.3), segs=8)
K.spire(mx, my, 12.0, 5.8, 7.8, TENT, sides=8, finial='ball', finial_mat=TENT, name='blMausoleumTent')
K.build({'white': WHITE, 'trim': TRIM, 'marble': MARBLE, 'marble2': MARBLE2, 'joint': JOINT, 'water': WATER, 'rubble': RUBBLE, 'dark': DARK,
         'recess': RECESS, 'ruin': RUIN, 'stump': STUMP, 'pave': PAVE, 'pave2': PAVE2, 'pjoint': PJOINT, 'shade': SHADE, 'glass': M['glass'], 'door': M['door']}, 'bl')

# ------------------------------------------------------------------ the paths, the clumps of oak and birch, the meadow
paving_strip('blAxis', -14.0 * S, (PY0 - 2.5) * S, -14.0 * S, -41.0 * S, 7.0 * S, tile=1.6 * S, gap=0.12 * S)
for k, (fx, fy) in enumerate(((-16.6, -42.0), (-14.8, -42.2), (-13.0, -41.9), (-11.4, -42.3), (-15.9, -43.9), (-12.5, -44.1), (-14.3, -45.8),
                              (-11.8, -46.4), (-16.2, -47.6))):          # its last stones, loose in the grass
    paving_strip(f'blAxisFray{k}', fx * S, fy * S, fx * S, (fy - 1.4) * S, 1.4 * S, tile=1.6 * S, gap=0.12 * S)
paving_strip('blCross', -10.5 * S, -32.0 * S, 31.0 * S, -32.0 * S, 3.5 * S, tile=1.4 * S, gap=0.1 * S)
paving_strip('blRuinWalk', 31.0 * S, -33.5 * S, 31.0 * S, (RY0 - 0.5) * S, 3.5 * S, tile=1.4 * S, gap=0.1 * S)
BUILT = [(PX0 - 1.0, PY0 - 3.5, PX1 + 1.0, PY1 + 1.0), (RX0 - 7.0, RY0 - 7.0, RX1 + 3.5, RY1 + 1.0), (mx - 7.0, my - 7.0, mx + 7.0, my + 7.0),
         (-18.0, -49.5, -10.0, PY0 - 2.0), (-11.0, -34.5, 33.5, -29.5), (29.0, -34.0, 33.0, RY0)]


def outside(x, y, bx0, by0, bx1, by1):
    """How far tile point (x, y) is outside a rectangle given in metres, tile units."""
    return max(bx0 * S - x, x - bx1 * S, by0 * S - y, y - by1 * S)


def meadow(x, y):
    """Above 0 on the open meadow, clear of the mosque, the ruins, the mausoleum and the paths."""
    return min([(PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02] + [outside(x, y, *b) / 0.02 for b in BUILT])


for k, (cx, cy, r) in enumerate(((-40.0, 31.0, 9.5), (-9.0, 42.0, 9.0), (14.0, 39.0, 8.0), (-46.0, 2.0, 7.5), (47.0, -20.0, 7.0), (50.0, 17.0, 5.5))):
    wood(land, lambda x, y, cx=cx, cy=cy, r=r: min(1.0 - math.hypot(x - cx * S, y - cy * S) / (r * S), meadow(x, y)), kind='broadleaf', size=0.09,
         density=3.0, cap=16, gaps=0.02, edge=0.02, seed=110 + k, colours=('#4a7634', '#55803a', '#5e8a3e'))
grass_drifts(land, meadow, size=0.03, cap=3200, seed=71, density=12.0, colours=('#57893a', '#629640', '#4d7d33'))
grass_drifts(land, lambda x, y: min(meadow(x, y), (math.hypot(x, y) - 1.3) / 0.03), size=0.018, cap=1200, seed=73, density=25.0,
             colours=('#57893a', '#629640', '#4d7d33'))                 # short tufts out to the rim

# ------------------------------------------------------------------ visitors in the courtyard, on the paths and at the ruins
SPOTS = [(-22.0, -12.0, PZ + 0.05), (-6.0, -8.0, PZ + 0.05), (-14.0, -17.0, PZ + 0.05), (-15.0, -28.0, 0.1), (-13.0, -38.0, 0.1), (8.0, -32.0, 0.1),
         (31.0, -20.0, 0.1), (25.0, 2.0, 0.1), (38.0, 9.0, 0.1), (33.0, 24.0, 0.1)]
K.people(SPOTS, PL.people_scale(1.5), seed=922)
R_TURN = Matrix.Rotation(math.radians(-24.0), 4, 'Z')   # the mosque's front and the ruins to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('bolgar')

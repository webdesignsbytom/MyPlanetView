# Paraty, Brazil, in the high-quality look (hq.py, parts.py), laid out in metres: the corner of the colonial
# town where it meets the bay. The church of Santa Rita (1722), white with grey stone pilasters, cornice and
# frames: its front with the round-headed portal, the two choir windows on their iron balconies, the curved
# Baroque gable with its stone edge, oculus, corner pinnacles and cross; the bell tower beside it with its
# arched bell openings, pinnacles and curved white cap; the nave's tiled roof and round-headed side windows,
# the sacristy; its paved forecourt (adro) with steps and low walls, its lawn. White houses with walls painted
# in colour along the bottom (barra), coloured corner pilasters, doors, shutters and window frames, the
# sobrados with door-windows on iron balconies, wide white eaves under hipped terracotta roofs, along the
# waterfront and a street going inland. The streets in big uneven stones (pe-de-moleque). The stone quay with
# its steps and bollards; a saveiro moored there, white with a blue band and a yellow rubbing strake, its
# wheelhouse, canopy, benches and mast, and a little green canoe; palms, almond trees, lamps and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P paraty.py -- paraty-1024.png 1024 paraty.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05, origin=(-4.0, 2.0))
S = PL.S

M['ptWhite'] = material('ptWhite', '#f4f2ec', 0.75, vary='#e9e6dd', vary_scale=40, bump=0.08, bump_scale=200)
M['ptStone'] = material('ptStone', '#a59e8f', 0.85, vary='#958e7f', vary_scale=60, bump=0.3, bump_scale=300)
M['ptRoof'] = banded(material('ptRoof', '#b8693c', 0.75, vary='#a65a31', vary_scale=25, bump=0.3, bump_scale=250), 'Z', 1.0 / (0.4 * S), strength=0.35)
M['ptRoofY'] = banded(material('ptRoofY', '#b8693c', 0.75, vary='#a65a31', vary_scale=25), 'Y', 1.0 / (0.3 * S), strength=0.45)
M['ptIron'] = material('ptIron', '#2a2a2d', 0.5)
M['ptGlass'] = material('ptGlass', '#2f3d4f', 0.3)
M['ptDoor'] = material('ptDoor', '#5b3d27', 0.6)
M['ptDark'] = material('ptDark', '#26272b', 0.85)
COLOURS = {'blue': ('#2f6fb3', '#245a95'), 'yellow': ('#e6b93c', '#c99b24'), 'green': ('#2e8b57', '#226b42'),
           'turq': ('#26a19c', '#1b7f7b'), 'ochre': ('#d58f2f', '#b57422')}
for key, (lite, deep) in COLOURS.items():
    M['pt' + key] = material('pt' + key, lite, 0.6)
    M['pt' + key + 'D'] = material('pt' + key + 'D', deep, 0.6)
M['ptWater'] = material('ptWater', '#2f6d78', 0.05, vary='#3b7d86', vary_scale=3, coat=0.7, bump=0.1, bump_scale=40)
M['ptCobble'] = masonry('ptCobble', '#8f877b', '#4f4a43', scale=1 / (0.8 * S), rough=0.9, vary='#a49d90')
M['ptPave'] = masonry('ptPave', '#c4bcae', '#8d8577', scale=1 / (1.4 * S), rough=0.85, vary='#b8b0a2')
M['ptLawn'] = material('ptLawn', '#6f9c48', 0.95, vary='#7ea852', vary_scale=14, bump=0.3, bump_scale=200)
M['ptPalm'] = material('ptPalm', '#4f8a3a', 0.8, vary='#5d9a44', vary_scale=10)
M['ptLeaf'] = material('ptLeaf', '#4b7a37', 0.85, vary='#578a40', vary_scale=14, bump=0.4, bump_scale=140)
M['ptLamp'] = material('ptLamp', '#f3e2b0', 0.3)
M['ptHullWhite'] = material('ptHullWhite', '#f2f1ec', 0.45, coat=0.3)
M['ptHullBlue'] = material('ptHullBlue', '#2a62b8', 0.45, coat=0.3)
M['ptHullYellow'] = material('ptHullYellow', '#f2c230', 0.45, coat=0.3)
M['ptCanoe'] = material('ptCanoe', '#3f8f5a', 0.5, coat=0.2)
M['ptDeck'] = banded(material('ptDeck', '#9a7550', 0.7), 'X', 1.0 / (0.25 * S), strength=0.25)
M['ptRope'] = material('ptRope', '#d8c9a0', 0.8)
M['ptTyre'] = material('ptTyre', '#232323', 0.8)

G = 1.0                                     # the town's ground above the water
SHORE = -13.0                               # the quay's edge


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ground(X, Y):
    """The bay at 0, the town at G, cut straight at the rim."""
    if Y < SHORE:
        return 0.0
    return G


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < SHORE:
        return 0
    if -21.0 < X < 1.8 and -2.8 < Y < 20.0:
        return 2
    return 1


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['ptWater'], M['ptCobble'], M['ptLawn']], pick, rings=360, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
# The town is drawn with its ground at 0 and lifted by G at the end; the boats are drawn after, on the water at 0.


def roof_y(roof, wall, y0, y1, xa, xb, eave, rise, over=0.4):
    """A gabled roof with its ridge along y: a slab of tiles over the eaves, the gables walled."""
    mid, top = (xa + xb) / 2, eave + rise
    K.prism_y(roof, y0 - over, y1 + over, [(xa - 0.6, eave - 0.2), (mid, top), (xb + 0.6, eave - 0.2), (xb + 0.6, eave - 0.5), (mid, top - 0.3), (xa - 0.6, eave - 0.5)])
    K.prism_y(wall, y0, y1, [(xa, eave), (xb, eave), (mid, top - 0.4)])


def corners(role, x0, y0, x1, y1, z0, z1, w=0.9, out=0.12):
    """Pilasters at a block's four corners, standing out `out` metres from both faces."""
    for cx, sx in ((x0, 1.0), (x1, -1.0)):
        for cy, sy in ((y0, 1.0), (y1, -1.0)):
            K.box(role, cx - sx * out, cy - sy * out, cx + sx * (w - out), cy + sy * (w - out), z0, z1)


# ------------------------------------------------------------------ Santa Rita
CX, NW, FY, BY1, EAVE = -8.5, 5.5, -3.0, 17.0, 10.0
K.box('white', CX - NW, FY, CX + NW, BY1, -1.0, EAVE)
K.band('white', [(CX - NW, FY), (CX + NW, FY), (CX + NW, BY1), (CX - NW, BY1)], EAVE - 0.6, EAVE - 0.25, 0.25)
K.band('white', [(CX - NW, FY), (CX + NW, FY), (CX + NW, BY1), (CX - NW, BY1)], EAVE - 0.3, EAVE, 0.45)
roof_y('roofY', 'white', FY + 0.2, BY1, CX - NW, CX + NW, EAVE, 4.6, over=0.6)
K.band('stone', [(CX - NW, FY), (CX + NW, FY), (CX + NW, BY1), (CX - NW, BY1)], -1.0, 0.7, 0.1)
corners('stone', CX - NW, FY + 0.6, CX + NW, BY1, 0.7, EAVE - 0.6)
for y in (4.5, 9.5, 14.0):                                                       # the nave's side windows, high and low
    K.window(CX - NW, y, 5.0, 1.2, 2.3, -1.0, 0.0, shape='round', frame='stone', glass='glass', sill=True, bars=False, depth=0.3)
    K.window(CX - NW, y, 1.4, 0.9, 1.3, -1.0, 0.0, frame='stone', glass='door', sill=True, bars=False, depth=0.3)

# the front: its slab, plinth, pilasters, entablature, the curved gable and its stone edge
K.box('white', CX - NW - 0.4, FY - 0.5, CX + NW + 0.4, FY, -1.0, 9.8)
K.box('stone', CX - NW - 0.5, FY - 0.6, CX + NW + 0.5, FY - 0.2, -1.0, 0.7)
for sx in (-1.0, 1.0):
    x0, x1 = sorted((CX + sx * (NW + 0.5), CX + sx * (NW - 0.5)))
    K.box('stone', x0, FY - 0.7, x1, FY - 0.2, 0.7, 9.8)
K.box('stone', CX - NW - 0.7, FY - 0.9, CX + NW + 0.7, FY - 0.1, 9.8, 10.2)
K.box('stone', CX - NW - 0.9, FY - 1.1, CX + NW + 0.9, FY - 0.1, 10.2, 10.6)
HALF = [(-5.6, 10.6), (-5.6, 11.2), (-4.8, 11.4), (-4.2, 11.9), (-3.9, 12.6), (-3.2, 13.1), (-2.4, 13.2), (-1.8, 13.9), (-1.2, 14.7), (-0.6, 15.1)]
PED = HALF + [(0.0, 15.25)] + [(-u, z) for u, z in reversed(HALF)]
RIM = [(u * 1.06, z + 0.3 * min(1.0, (z - 10.6) / 0.3)) for u, z in PED]
K.relief('white', CX, FY, 0.0, -1.0, -0.3, 0.5, PED)
K.relief('stone', CX, FY, 0.0, -1.0, -0.2, 0.42, RIM)
K.rose(CX, FY - 0.5, 12.6, 0.65, 0.0, -1.0, M['ptStone'], M['ptGlass'], spokes=6, name='ritaOculus')
K.box('stone', CX - 0.15, FY - 0.25, CX + 0.15, FY + 0.05, 15.2, 17.2)          # the cross
K.box('stone', CX - 0.6, FY - 0.25, CX + 0.6, FY + 0.05, 16.3, 16.6)
for sx in (-1.0, 1.0):
    K.pinnacle(CX + sx * (NW + 0.2), FY - 0.5, 10.6, 1.8, 0.65, shaft='stone', top='stone')
K.portal(CX, FY - 0.5, 0.4, 2.4, 4.0, 0.0, -1.0, orders=1, shape='round', frame='stone', inner='stone', door='door')
K.relief('stone', CX, FY - 0.5, 0.0, -1.0, -0.1, 0.55, [(-2.2, 5.0), (2.2, 5.0), (2.2, 5.4), (-2.2, 5.4)])   # the portal's cornice
for sx in (-1.0, 1.0):                                                           # the choir windows on their balconies
    K.window(CX + sx * 2.9, FY - 0.5, 5.9, 1.2, 2.4, 0.0, -1.0, shape='round', frame='stone', glass='glass', sill=False, bars=False, depth=0.3)
    K.balcony(CX + sx * 2.9, FY - 0.5, 5.9, 2.0, 0.0, -1.0, depth=0.7, slab='stone', rail='iron')

# the bell tower beside the front
TX0, TX1, TY0, TY1 = CX - NW - 4.6, CX - NW - 0.4, FY - 0.5, FY + 3.7
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
K.box('white', TX0, TY0, TX1, TY1, -1.0, 17.4)
K.band('stone', [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)], -1.0, 0.7, 0.12)
corners('stone', TX0, TY0, TX1, TY1, 0.7, 13.4, w=0.8)
corners('stone', TX0, TY0, TX1, TY1, 14.2, 17.0, w=0.7)
K.band('stone', [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)], 13.4, 14.2, 0.3)
K.band('stone', [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)], 17.0, 17.8, 0.4)
for fx, fy, nx, ny in ((TCX, TY0, 0.0, -1.0), (TX0, TCY, -1.0, 0.0), (TCX, TY1, 0.0, 1.0), (TX1, TCY, 1.0, 0.0)):
    K.opening('stone', fx, fy, 14.5, 1.8, 2.5, nx, ny, 'round', 0.3)
    K.opening('dark', fx, fy, 14.65, 1.35, 2.2, nx, ny, 'round', 0.36)
for fx, fy, nx, ny in ((TCX, TY0, 0.0, -1.0), (TX0, TCY, -1.0, 0.0)):
    K.window(fx, fy, 7.2, 0.8, 1.4, nx, ny, shape='round', frame='stone', glass='glass', sill=True, bars=False, depth=0.3)
for px in (TX0 + 0.3, TX1 - 0.3):
    for py in (TY0 + 0.3, TY1 - 0.3):
        K.pinnacle(px, py, 17.8, 1.4, 0.5, shaft='stone', top='stone')
CAP_AT = PL.p(TCX, TCY, 0.0)
CAPM = Matrix.Translation(CAP_AT) @ Matrix.Rotation(math.radians(45.0), 4, 'Z') @ Matrix.Translation(-CAP_AT)
R0 = 1.75 * math.sqrt(2.0)
lathe('ritaCap', M['ptWhite'], [(R0 * (1 - t) ** 1.7 * S, 4.4 * t * S) for t in [k / 10 for k in range(11)]], PL.p(TCX, TCY, 17.8), segs=4, matrix=CAPM)
K.blob('stone', TCX, TCY, 22.3, 0.22, 1.0)
K.box('iron', TCX - 0.06, TCY - 0.06, TCX + 0.06, TCY + 0.06, 22.3, 23.6)
K.box('iron', TCX - 0.45, TCY - 0.06, TCX + 0.45, TCY + 0.06, 23.0, 23.15)

# the sacristy on the east side
K.box('white', CX + NW, 4.0, CX + NW + 4.0, 15.0, -1.0, 6.0)
K.band('white', [(CX + NW, 4.0), (CX + NW + 4.0, 4.0), (CX + NW + 4.0, 15.0), (CX + NW, 15.0)], 5.6, 6.0, 0.35)
K.hip('roof', CX + NW - 0.6, 4.0, CX + NW + 4.0, 15.0, 6.0, 1.7, over=0.6)
corners('stone', CX + NW, 4.0, CX + NW + 4.0, 15.0, -1.0, 5.6, w=0.7)
K.window(CX + NW + 2.0, 4.0, 1.3, 1.0, 1.6, 0.0, -1.0, frame='stone', glass='glass', sill=True, bars=True, depth=0.3)

# the forecourt: paving, the steps, low white walls with stone copings
K.box('pave', CX - NW - 5.5, FY - 5.5, CX + NW + 3.5, FY + 0.3, -0.6, 0.4)
K.box('stone', CX - 3.0, FY - 6.3, CX + 3.0, FY - 5.4, -0.6, 0.2)
for x0, x1 in ((CX - NW - 5.5, CX - 3.0), (CX + 3.0, CX + NW + 3.5)):
    K.box('white', x0, FY - 5.5, x1, FY - 5.1, 0.4, 1.0)
    K.box('stone', x0 - 0.08, FY - 5.58, x1 + 0.08, FY - 5.02, 1.0, 1.15)


# ------------------------------------------------------------------ the houses
def casa(x0, y0, x1, y1, h, col, fronts):
    """A colonial house: white walls, its barra and corner pilasters in colour, doors, shuttered windows
    and frames in colour on its fronts (door-windows on iron balconies upstairs on a sobrado), wide white
    eaves under a hipped tile roof."""
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('white', x0, y0, x1, y1, -1.0, h)
    K.band(col, outline, -1.0, 0.8, 0.06)
    corners(col, x0, y0, x1, y1, 0.75, h - 0.55, w=0.6, out=0.1)
    K.band('white', outline, h - 0.6, h - 0.2, 0.22)
    K.band('white', outline, h - 0.25, h, 0.45)
    K.hip('roof', x0, y0, x1, y1, h, min(x1 - x0, y1 - y0) * 0.33, over=0.8)
    for nx, ny in fronts:
        if ny < 0:
            ends = ((x0, y0), (x1, y0))
        elif ny > 0:
            ends = ((x0, y1), (x1, y1))
        elif nx < 0:
            ends = ((x0, y0), (x0, y1))
        else:
            ends = ((x1, y0), (x1, y1))
        (ax, ay), (bx, by) = ends
        n = max(2, int(math.hypot(bx - ax, by - ay) / 2.5))
        for k in range(n):
            t = (k + 0.5) / n
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            if k % 2 == 0:
                K.window(px, py, 0.0, 1.1, 2.5, nx, ny, frame=col, glass=col + 'D', sill=False, bars=False, depth=0.25)
            else:
                K.window(px, py, 1.0, 1.0, 1.5, nx, ny, frame=col, glass=col + 'D', sill=True, bars=False, depth=0.25)
            if h > 6.0:
                K.window(px, py, 4.3, 1.0, 2.2, nx, ny, frame=col, glass='glass', sill=False, bars=True, depth=0.25)
                K.balcony(px, py, 4.3, 1.7, nx, ny, depth=0.7, slab='white', rail='iron')


S_, W_ = (0.0, -1.0), (-1.0, 0.0)
casa(7.0, -8.0, 15.5, 1.0, 8.2, 'blue', (S_, W_))                              # the sobrado on the corner
casa(15.5, -8.0, 21.0, 0.0, 5.2, 'yellow', (S_,))
casa(7.0, 1.0, 14.0, 8.0, 5.2, 'turq', (W_,))
casa(7.0, 8.0, 14.5, 15.5, 8.2, 'green', (W_,))
casa(7.0, 15.5, 13.5, 22.0, 5.2, 'ochre', (W_,))
casa(-27.0, -8.0, -20.6, 0.0, 8.2, 'turq', (S_,))
casa(-29.0, 3.0, -21.5, 11.0, 5.2, 'ochre', (S_, W_))
casa(14.5, 9.0, 20.0, 15.0, 5.2, 'yellow', (S_,))
casa(-18.0, 21.0, -11.0, 26.0, 8.2, 'yellow', (S_,))
casa(-11.0, 21.0, -4.0, 26.0, 5.2, 'blue', (S_,))
casa(-4.0, 21.0, 2.0, 26.0, 8.2, 'green', (S_,))

# ------------------------------------------------------------------ the quay, its steps and bollards
K.clipped('stone', [(-40.0, -13.9), (40.0, -13.9), (40.0, -12.6), (-40.0, -12.6)], -1.6, 0.2)
K.prism_x('stone', -1.6, 1.6, [(-13.9, -1.6), (-16.0, -1.6), (-16.0, -0.8), (-15.5, -0.8), (-15.5, -0.55), (-15.0, -0.55),
                                (-15.0, -0.3), (-14.5, -0.3), (-14.5, -0.05), (-13.9, -0.05)])
for j, x in enumerate((-7.6, 5.3, -18.0, 12.0)):
    cylinder(f'bollard{j}', M['ptIron'], 0.2 * S, 0.7 * S, PL.p(x, -13.3, 0.2), segs=10, r2=0.16 * S)


# ------------------------------------------------------------------ palms, almond trees, lamps, people
def almond(j, x, y, h):
    """A tropical almond (amendoeira): its trunk and flat, tiered crown."""
    bar(f'almondTrunk{j}', M['trunk'], PL.p(x, y, -0.2), PL.p(x + 0.3, y, h * 0.75), 0.35 * S)
    for f, r in ((0.55, 3.0), (0.78, 2.5), (0.97, 1.7)):
        for a in range(5):
            ang = 2 * math.pi * a / 5 + j
            K.blob('leaf', x + 0.3 + 0.55 * r * math.cos(ang), y + 0.55 * r * math.sin(ang), h * f, r * 0.55, 0.45)
        K.blob('leaf', x + 0.3, y, h * f + 0.2, r * 0.6, 0.5)


almond(0, -25.0, 15.5, 8.0)
almond(1, -20.5, 15.0, 7.5)
almond(2, 18.5, 4.5, 8.0)
for j, (x, y, h) in enumerate(((1.6, -10.6, 9.0), (-24.5, -10.4, 8.5), (2.0, 1.0, 10.0))):
    K.palm(x, y, h, 0.0, name=f'palm{j}')
for x in (-19.0, -1.0, 6.0, 19.0):
    K.lamp(x, -9.0, h=3.8, role='iron')
SPOTS = [(-10.0, -11.0), (-6.0, -10.5), (3.5, -11.5), (10.0, -10.5), (-16.5, -11.8), (4.5, -3.0), (5.5, 6.0), (4.0, 13.0),
         (-11.5, -6.0, 0.4), (-6.0, -5.6, 0.4), (-24.0, -10.0), (15.0, -10.0), (-13.0, 19.5)]
K.people(SPOTS, PL.people_scale(), seed=1722)
ROLES = {'white': M['ptWhite'], 'stone': M['ptStone'], 'roof': M['ptRoof'], 'roofY': M['ptRoofY'], 'iron': M['ptIron'], 'glass': M['ptGlass'],
         'door': M['ptDoor'], 'dark': M['ptDark'], 'pave': M['ptPave'], 'leaf': M['ptLeaf'], 'palm': M['ptPalm'], 'lampGlass': M['ptLamp']}
for key in COLOURS:
    ROLES[key] = M['pt' + key]
    ROLES[key + 'D'] = M['pt' + key + 'D']
K.build(ROLES)
LIFT = Matrix.Translation((0.0, 0.0, G * S))
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = LIFT @ ob.matrix_world


# ------------------------------------------------------------------ the boats, on the water at 0
def half_beam(s, beam):
    if s < 0.35:
        return beam / 2 * (0.82 + 0.18 * math.sin(s / 0.35 * math.pi / 2))
    return beam / 2 * max(0.04, math.sqrt(max(0.0, 1.0 - ((s - 0.35) / 0.65) ** 2)))


def sheer(s, top):
    return top + top / 1.4 * (0.9 * max(0.0, s - 0.55) ** 2 / 0.2 + 0.25 * (1 - s) ** 3)


def fullness(z, top):
    return 0.45 + 0.55 * smooth((z + 0.6) / (top + 0.2))


def shell(name, mat, x0, length, yc, beam, top, rows, grow, closed):
    """A hull's skin from stern (x0) to bow, through the heights `rows(s)`, `grow` metres proud of the
    hull's own lines: closed (bottom, transom and stem) for the hull, open for a painted band."""
    bm = bmesh.new()
    rings = []
    for k in range(41):
        s = k / 40
        x, hb = x0 + length * s, half_beam(s, beam)
        side = [(hb * fullness(z, top) + grow, z) for z in rows(s)]
        pts = [(-u, z) for u, z in reversed(side)] + side
        rings.append([bm.verts.new(PL.p(x, yc + u, z)) for u, z in pts])
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n - 1):
            if closed or i != n // 2 - 1:
                bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    if closed:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    finish(name, bm, mat)


def deck(name, x0, length, yc, beam, top, z):
    bm = bmesh.new()
    rings = []
    for k in range(41):
        s = k / 40
        u = half_beam(s, beam) * fullness(z, top)
        rings.append([bm.verts.new(PL.p(x0 + length * s, yc + v, z)) for v in (-u, u)])
    for a, b in zip(rings, rings[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    finish(name, bm, M['ptDeck'])


B = Kit(PL)
BX0, BL, BYC, BB, BTOP = -7.0, 12.0, -18.0, 3.8, 1.4                            # the saveiro
shell('saveiroHull', M['ptHullWhite'], BX0, BL, BYC, BB, BTOP, lambda s: [-0.6, -0.2, 0.3, 0.8, sheer(s, BTOP) - 0.3, sheer(s, BTOP)], 0.0, True)
shell('saveiroBand', M['ptHullBlue'], BX0, BL, BYC, BB, BTOP, lambda s: [0.55, sheer(s, BTOP) - 0.3], 0.03, False)
shell('saveiroStrake', M['ptHullYellow'], BX0, BL, BYC, BB, BTOP, lambda s: [sheer(s, BTOP) - 0.32, sheer(s, BTOP) + 0.06], 0.06, False)
deck('saveiroDeck', BX0, BL, BYC, BB, BTOP, 1.05)
B.box('white', BX0 + 0.8, BYC - 1.25, BX0 + 3.8, BYC + 1.25, 1.0, 2.75)          # the wheelhouse
B.box('blue', BX0 + 0.75, BYC - 1.3, BX0 + 3.85, BYC + 1.3, 2.75, 3.0)
B.box('yellow', BX0 + 0.5, BYC - 1.55, BX0 + 4.1, BYC + 1.55, 3.0, 3.2)
for x in (BX0 + 1.6, BX0 + 3.0):
    B.opening('glass', x, BYC - 1.25, 1.85, 0.85, 0.75, 0.0, -1.0, 'rect', 0.1)
for y in (BYC - 0.55, BYC + 0.55):
    B.opening('glass', BX0 + 3.8, y, 1.85, 0.8, 0.75, 1.0, 0.0, 'rect', 0.1)
for px in (BX0 + 4.6, BX0 + 6.6, BX0 + 8.6):                                     # the canopy on its posts, the benches
    for py in (BYC - 1.4, BYC + 1.4):
        B.box('white', px - 0.06, py - 0.06, px + 0.06, py + 0.06, 1.05, 2.9)
B.box('blue', BX0 + 4.2, BYC - 1.7, BX0 + 9.0, BYC + 1.7, 2.9, 3.02)
B.box('white', BX0 + 4.3, BYC - 1.6, BX0 + 8.9, BYC + 1.6, 3.02, 3.12)
for sy in (-1.0, 1.0):
    y0, y1 = sorted((BYC + sy * 1.3, BYC + sy * 0.9))
    B.box('wood', BX0 + 4.4, y0, BX0 + 8.8, y1, 1.05, 1.5)
bar('saveiroMast', M['ptDeck'], PL.p(BX0 + 10.0, BYC, 1.2), PL.p(BX0 + 10.0, BYC, 6.0), 0.14 * S)
bar('saveiroStay', M['ptRope'], PL.p(BX0 + 10.0, BYC, 6.0), PL.p(BX0 + 4.1, BYC, 3.2), 0.04 * S)
bar('saveiroForestay', M['ptRope'], PL.p(BX0 + 10.0, BYC, 6.0), PL.p(BX0 + 11.9, BYC, 2.2), 0.04 * S)
for f in (0.25, 0.5, 0.7):
    B.blob('tyre', BX0 + BL * f, BYC + half_beam(f, BB) + 0.2, 0.8, 0.3, 1.0)
bar('mooringBow', M['ptRope'], PL.p(BX0 + 11.2, BYC + 0.3, 2.0), PL.p(BX0 + 12.3, -13.3, 1.9), 0.05 * S)
bar('mooringStern', M['ptRope'], PL.p(BX0 + 0.4, BYC + 1.2, 1.7), PL.p(BX0 - 0.6, -13.3, 1.9), 0.05 * S)
CX0, CL, CYC, CB, CTOP = -18.0, 6.0, -19.8, 1.3, 0.6                            # the canoe
shell('canoeHull', M['ptCanoe'], CX0, CL, CYC, CB, CTOP, lambda s: [-0.35, 0.0, sheer(s, CTOP)], 0.0, True)
shell('canoeStrake', M['ptHullYellow'], CX0, CL, CYC, CB, CTOP, lambda s: [sheer(s, CTOP) - 0.12, sheer(s, CTOP) + 0.04], 0.04, False)
deck('canoeFloor', CX0, CL, CYC, CB, CTOP, 0.2)
B.box('wood', CX0 + 2.4, CYC - 0.5, CX0 + 2.8, CYC + 0.5, 0.2, 0.55)
B.people([(BX0 + 6.0, BYC + 0.3, 1.05), (BX0 + 2.2, BYC, 1.0)], PL.people_scale(), seed=7)
B.build({'white': M['ptHullWhite'], 'blue': M['ptHullBlue'], 'yellow': M['ptHullYellow'], 'glass': M['ptGlass'], 'wood': M['ptDeck'],
         'tyre': M['ptTyre']}, name='boat')

# turned a little so the church's front, the houses' fronts and the saveiro face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('paraty')

# The Historic City of Trogir in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres:
# the walled town on its islet, seen from the south across the channel to Čiovo. At the front the Riva,
# its pale limestone promenade along the quay lined with palms, yachts moored stern-to along it; behind
# it the town packed tight, stone houses in limestone tones with green shutters under shallow terracotta
# roofs, lanes between them. In the middle the Cathedral of St Lawrence: its nave and aisles under tiled
# roofs, Lombard bands under the eaves, three apses at the east, the rose window over the narthex, and its
# bell tower rising over everything in four storeys (Romanesque, Gothic biforas, Venetian Gothic lights
# behind a balustrade, the Renaissance top with its arched loggia) to a pyramid spire with corner
# pinnacles. Beside it the main square, the city loggia and the clock tower with its cupola. At the west
# tip the Kamerlengo fortress, crenellated curtain walls round its court, its octagonal sea tower and the
# tall Veneranda tower; at the north-west St Mark's round tower, a green of pines between them; at the
# back the north quay, the Land Gate and its bridge over the narrow channel to the mainland.
# The town between the fortress and the cathedral is drawn shorter than it is, so both fit.
# Run: blender -b --factory-startup -P trogir.py -- trogir-1024.png 1024 trogir.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1997)
PL = Plan(0.013, origin=(0.0, 0.0))
S = PL.S
K = Kit(PL)
SEA = -1.6            # the sea's level under the island's top

ISLE = [(-94, -50), (-88, -55.5), (-62, -56.5), (140, -56.5), (140, 72), (-60, 72), (-80, 64), (-95, 48), (-99, 20), (-97, -20)]


def inside(poly, x, y):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def mainland(x, y):
    return y > 90.0 + 2.0 * math.sin(x / 17.0)


def nz(x, y, f=1.0):
    return mnoise.noise(Vector((x * f, y * f, 0.71)))


def ground(x, y):
    if inside(ISLE, x, y) or mainland(x, y):
        return 0.0
    return SEA


GREEN = [(-92, -17), (-58, -17), (-58, 40), (-80, 44), (-93, 40)]
SQUARE = (-24.0, 0.0, 0.0, 36.0)


def region(x, y):
    if -56.5 < y < -41.0 and inside(ISLE, x, y):
        return 'riva'
    if inside(GREEN, x, y):
        return 'green'
    if mainland(x, y) and y > 99.0 + 2.0 * math.sin(x / 17.0):
        return 'green'
    if SQUARE[0] < x < SQUARE[2] and SQUARE[1] < y < SQUARE[3]:
        return 'riva'
    if 60.0 < y < 72.0 or mainland(x, y):
        return 'riva'
    return 'lane'


M['trSea'] = material('trSea', '#3a8ea3', 0.12, vary='#4a9db0', vary_scale=5.0, bump=0.04, bump_scale=40.0, coat=0.5)
M['trQuay'] = cavity(ashlar('trQuay', '#c9bfa8', '#8f8775', '#bdb39b', 1.4, 0.6, S), 0.02, 0.5)
M['trPave'] = material('trPave', '#ddd5c3', 0.75, vary='#d0c7b3', vary_scale=1.0 / (1.2 * S), bump=0.2, bump_scale=1.0 / (0.3 * S))
M['trLane'] = material('trLane', '#c6bba4', 0.85, vary='#b8ad96', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.25 * S))
M['trGrass'] = material('trGrass', '#7a9c47', 0.92, vary='#6e9142', vary_scale=4.0, bump=0.15, bump_scale=320.0)
KINDS = {'riva': 2, 'lane': 3, 'green': 4}


def pick(z, nzv, x, y):
    X, Y = x / S, y / S
    if z < SEA * S * 0.6:
        return 0
    if nzv < 0.6:
        return 1
    return KINDS[region(X, Y)]


ground_tile(lambda x, y: ground(x / S, y / S) * S, [M['trSea'], M['trQuay'], M['trPave'], M['trLane'], M['trGrass']], pick, rings=300, segs=900)


# ------------------------------------------------------------------ the bell tower of St Lawrence
TX0, TY0, TW = 0.0, 4.0, 9.0                    # its south-west corner and side
TX1, TY1 = TX0 + TW, TY0 + TW
tcx, tcy = TX0 + TW / 2, TY0 + TW / 2
tower = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('tStone', TX0, TY0, TX1, TY1, -0.2, 33.0)
K.plinth('tTrim', tower, 1.2, 0.35)
for z in (13.6, 23.6):
    K.string_course('tTrim', tower, z, 0.3, 0.45)
K.cornice('tTrim', tower, 33.0, 0.6, 0.9)
FACES = ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0))


def face_pt(nx, ny, half, u):
    """A point on a face of a square about the tower's axis, u along it."""
    return tcx + nx * half - ny * u, tcy + ny * half + nx * u


for nx, ny in FACES:
    x, y = face_pt(nx, ny, TW / 2, 0.0)
    if (nx, ny) in ((0.0, -1.0), (-1.0, 0.0)):
        K.portal(x, y, 0.0, 3.4, 6.2, nx, ny, orders=3, shape='round', frame='tTrim', inner='tShade', door='tShade')
    else:
        K.window(x, y, 7.0, 1.1, 2.4, nx, ny, shape='round', frame='tTrim', glass='tGlass', depth=0.3)
    K.gothic_window(x, y, 16.0, 3.2, 5.6, nx, ny, lights=2, frame='tTrim', glass='tGlass')
    K.gothic_window(x, y, 25.6, 3.8, 6.4, nx, ny, lights=3, frame='tTrim', glass='tGlass')
    for u in (-3.8, 3.8):                       # corner lesenes
        px, py = face_pt(nx, ny, TW / 2, u)
        K.relief('tTrim', px, py, nx, ny, -0.05, 0.25, [(-0.35, 1.2), (0.35, 1.2), (0.35, 33.0), (-0.35, 33.0)])
K.parapet([(TX0 - 0.3, TY0 - 0.3), (TX1 + 0.3, TY0 - 0.3), (TX1 + 0.3, TY1 + 0.3), (TX0 - 0.3, TY1 + 0.3)], 33.0, closed=True, h=1.2, spacing=0.7, role='tTrim')
# the Renaissance top: a loggia of arches on columns, its cornice, the pyramid spire, pinnacles at the corners
R4 = 3.6
top = [(tcx - R4, tcy - R4), (tcx + R4, tcy - R4), (tcx + R4, tcy + R4), (tcx - R4, tcy + R4)]
K.box('tStone', tcx - R4, tcy - R4, tcx + R4, tcy + R4, 32.8, 34.0)
for nx, ny in FACES:
    for u in (-R4 + 0.4, 0.0, R4 - 0.4):
        px, py = face_pt(nx, ny, R4 - 0.4, u)
        K.box('tStone', px - 0.4, py - 0.4, px + 0.4, py + 0.4, 34.0, 39.2)
    for u in (-1.6, 1.6):
        px, py = face_pt(nx, ny, R4 - 0.4, u)
        K.relief('tTrim', px, py, nx, ny, 0.0, 0.5, [(u_, zz) for u_, zz in K.arch_band(3.6, 4.6, 2.6, 4.1, 'round')])
        for z_ in (34.0,):
            K.relief('tTrim', px, py, nx, ny, -0.1, 0.1, [(u_, z_ + zz) for u_, zz in K.arch_band(3.6, 4.6, 2.6, 4.1, 'round')])
K.box('tShade', tcx - R4 + 0.9, tcy - R4 + 0.9, tcx + R4 - 0.9, tcy + R4 - 0.9, 34.0, 39.0)
K.box('tStone', tcx - R4 + 0.4, tcy - R4 + 0.4, tcx + R4 - 0.4, tcy + R4 - 0.4, 38.6, 39.6)
K.cornice('tTrim', top, 40.4, 0.7, 1.0)
K.polygon_roof('tRoofStone', offset_outline(top, 0.4), (tcx, tcy, 47.0), 40.35)
lathe('tFinial', M['gold'], [(0.0, 0.0), (0.4 * S, 0.2 * S), (0.4 * S, 0.6 * S), (0.0, 0.85 * S)], PL.p(tcx, tcy, 46.8), segs=12, smooth=True)
cylinder('tCross', M['gold'], 0.09 * S, 2.2 * S, PL.p(tcx, tcy, 47.5), segs=6)
bar('tCrossBar', M['gold'], PL.p(tcx - 0.6, tcy, 49.0), PL.p(tcx + 0.6, tcy, 49.0), 0.15 * S)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.pinnacle(tcx + sx * (R4 + 0.6), tcy + sy * (R4 + 0.6), 34.2, 5.0, 0.8, shaft='tStone', top='tTrim', crockets='tTrim')
        K.pinnacle(tcx + sx * (TW / 2 - 0.1), tcy + sy * (TW / 2 - 0.1), 33.0, 3.4, 0.7, shaft='tStone', top='tTrim', crockets='tTrim')


# ------------------------------------------------------------------ the cathedral: narthex, nave and aisles, three apses
NX0, NX1 = TX1, 52.0
AY0, AY1 = 4.0, 26.0
NY0, NY1 = 10.5, 19.5
K.box('cStone', TX0, TY1, NX0 + 0.3, AY1, -0.2, 12.0)                  # the narthex beside the tower
K.plinth('cTrim', [(TX0, TY1), (NX0, TY1), (NX0, AY1), (TX0, AY1)], 1.0, 0.3)
K.portal(TX0, (TY1 + AY1) / 2, 0.0, 3.6, 6.8, -1.0, 0.0, orders=4, shape='round', frame='cTrim', inner='tShade', door='cDoor', gable=0.0)
K.prism_y('roof1', TY1 - 0.2, AY1 + 0.4, [(TX0 - 0.6, 11.9), (NX0 + 0.3, 11.9), (NX0 + 0.3, 14.6)])
K.box('cStone', NX0, NY0, NX1, NY1, -0.2, 20.0)                        # the nave
for y0, y1 in ((AY0, NY0 + 0.2), (NY1 - 0.2, AY1)):                     # the aisles
    K.box('cStone', NX0, y0, NX1, y1, -0.2, 12.5)
nave = [(NX0, NY0), (NX1, NY0), (NX1, NY1), (NX0, NY1)]
K.plinth('cTrim', [(NX0, AY0), (NX1, AY0), (NX1, AY1), (NX0, AY1)], 1.0, 0.3)
K.lombard([(NX0, AY0), (NX1, AY0), (NX1, NY0), (NX0, NY0)], 12.5, size=1.6, h=0.9, skip=(1, 2, 3), role='cTrim', recess='tShade')
K.lombard([(NX1, AY1), (NX0, AY1), (NX0, NY1), (NX1, NY1)], 12.5, size=1.6, h=0.9, skip=(1, 2, 3), role='cTrim', recess='tShade')
K.lombard([(NX0, NY0), (NX1, NY0), (NX1, NY1), (NX0, NY1)], 20.0, size=1.6, h=0.9, skip=(1, 3), role='cTrim', recess='tShade')
K.prism_x('roof1', NX0 - 0.3, NX1 + 0.6, [(NY0 - 0.6, 19.9), (NY1 + 0.6, 19.9), ((NY0 + NY1) / 2, 23.4)])
K.prism_x('roof1', NX0 + 0.3, NX1 + 0.4, [(AY0 - 0.6, 12.4), (NY0 + 0.1, 12.4), (NY0 + 0.1, 15.0)])
K.prism_x('roof1', NX0 + 0.3, NX1 + 0.4, [(NY1 - 0.1, 12.4), (AY1 + 0.6, 12.4), (NY1 - 0.1, 15.0)])
for k in range(6):                                                      # the aisles' and clerestory's round-arched windows, lesenes between bays
    x = NX0 + 4.0 + k * 7.0
    K.window(x, AY0, 5.0, 1.1, 3.0, 0.0, -1.0, shape='round', frame='cTrim', glass='tGlass', sill=False, depth=0.3)
    K.window(x, NY0, 14.6, 1.0, 2.6, 0.0, -1.0, shape='round', frame='cTrim', glass='tGlass', sill=False, depth=0.3)
    K.relief('cTrim', x + 3.5, AY0, 0.0, -1.0, -0.05, 0.3, [(-0.4, 1.0), (0.4, 1.0), (0.4, 11.6), (-0.4, 11.6)])
K.rose(NX0, (NY0 + NY1) / 2, 16.6, 2.0, -1.0, 0.0, M['ivory'] if 'ivory' in M else M['whiteStone'], M['glass'], spokes=12, name='cRose')
K.prism_y('cTrim', NY0 - 0.6, NY1 + 0.6, [(NX0 - 0.35, 19.9), (NX0 + 0.3, 19.9), (NX0 + 0.3, 23.7), (NX0 - 0.35, 23.7)])
K.apse(NX1, (NY0 + NY1) / 2, 4.4, 15.0, 3.4, 0.0, wall='cStone', roof='roof1', trim='cTrim', recess='tShade', bays=4, windows=(-30, 0, 30), frieze=10)
K.apse(NX1, (AY0 + NY0) / 2, 2.6, 9.5, 2.2, 0.0, wall='cStone', roof='roof1', trim='cTrim', recess='tShade', bays=2, windows=(0,), frieze=6)
K.apse(NX1, (NY1 + AY1) / 2, 2.6, 9.5, 2.2, 0.0, wall='cStone', roof='roof1', trim='cTrim', recess='tShade', bays=2, windows=(0,), frieze=6)


# ------------------------------------------------------------------ the square: the loggia, the clock tower, the town hall
LX0, LX1, LY0, LY1 = -22.0, -8.0, 0.5, 7.5
K.box('cStone', LX0, LY0, LX1, LY0 + 1.2, -0.2, 7.0)                  # its back wall
for k in range(4):
    for x in (LX0 + 0.6 + k * (LX1 - LX0 - 1.2) / 3,):
        column(f'logCol{k}', M['whiteStone'], *PL.xy(x, LY1 - 0.5), G, 5.6 * S, 0.35 * S)
for x in (LX0 + 0.6, LX1 - 0.6):
    column(f'logColS{x:.0f}', M['whiteStone'], *PL.xy(x, (LY0 + LY1) / 2), G, 5.6 * S, 0.35 * S)
K.box('cTrim', LX0, LY0, LX1, LY1, 5.6, 6.4)
K.hip('roof2', LX0, LY0, LX1, LY1, 6.35, 2.2, over=0.6)
K.box('cStone', -7.4, 0.5, -1.0, 6.9, -0.2, 16.0)                       # the clock tower
K.cornice('cTrim', [(-7.4, 0.5), (-1.0, 0.5), (-1.0, 6.9), (-7.4, 6.9)], 16.0, 0.5, 0.8)
K.portal(-4.2, 6.9, 0.0, 2.6, 4.6, 0.0, 1.0, orders=2, shape='round', frame='cTrim', inner='tShade', door='cDoor')
for nx, ny, x, y in ((0.0, 1.0, -4.2, 6.9), (0.0, -1.0, -4.2, 0.5), (-1.0, 0.0, -7.4, 3.7)):
    K.opening('clockFace', x, y, 11.0, 2.4, 2.4, nx, ny, 'round', 0.35)
K.dome(-4.2, 3.7, 16.0, 2.4, 2.8, M['lead'], drum=2.2, drum_mat=M['whiteStone'], cornice_mat=M['whiteStone'], drum_windows=4, frame='cTrim', glass='tGlass', finial='ball', name='clockDome')
HALL = (-22.0, 38.0, -2.0, 48.0)
K.box('wall1', HALL[0], HALL[1], HALL[2], HALL[3], -0.2, 13.0)
for k in range(5):
    x = HALL[0] + 2.0 + k * 4.0
    K.window(x, HALL[1], 2.0, 1.4, 2.8, 0.0, -1.0, shape='round', frame='cTrim', glass='tGlass', depth=0.3)
    K.gothic_window(x, HALL[1], 7.0, 1.8, 3.6, 0.0, -1.0, lights=2, frame='cTrim', glass='tGlass')
K.cornice('cTrim', [(HALL[0], HALL[1]), (HALL[2], HALL[1]), (HALL[2], HALL[3]), (HALL[0], HALL[3])], 13.0, 0.5, 0.8)
K.merlons([(HALL[0], HALL[1]), (HALL[2], HALL[1]), (HALL[2], HALL[3]), (HALL[0], HALL[3])], 13.0, w=1.0, h=1.1, step=2.0, depth=0.6, role='cStone')


# ------------------------------------------------------------------ the Kamerlengo fortress and St Mark's tower
KC = [(-92.0, -52.0), (-62.0, -50.0), (-64.0, -22.0), (-90.0, -24.0)]
KH = 11.0
inner_c = offset_outline(KC, -2.6)
for k in range(4):
    a, b = KC[k], KC[(k + 1) % 4]
    ia, ib = inner_c[k], inner_c[(k + 1) % 4]
    K.solid('kStone', [a, b, ib, ia], SEA - 0.2, KH)
K.band('kTrim', KC, KH - 1.6, KH - 1.1, 0.35)
K.merlons(KC, KH, closed=True, w=1.1, h=1.5, step=2.2, depth=0.8, role='kStone')
K.portal(-63.0, -36.0, 0.0, 3.0, 5.0, 1.0, 0.0, orders=2, shape='round', frame='kTrim', inner='tShade', door='cDoor')
oct_ = [(-91.0 + 7.6 * math.cos(math.pi / 8 + k * math.pi / 4), -51.0 + 7.6 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('kStone', oct_, SEA - 0.2, 16.0)
K.band('kTrim', oct_, 13.4, 14.0, 0.45)
K.merlons(oct_, 16.0, closed=True, w=1.1, h=1.5, step=2.2, depth=0.8, role='kStone')
for k in range(0, 8, 2):
    a = math.pi / 8 + (k + 0.5) * math.pi / 4
    K.opening('tShade', -91.0 + 7.2 * math.cos(a) + 0.0, -51.0 + 7.2 * math.sin(a), 8.0, 0.5, 1.8, math.cos(a), math.sin(a), 'rect', 0.5)
VT = (-68.5, -27.0, -59.5, -18.0)                                       # the Veneranda tower
K.box('kStone', VT[0], VT[1], VT[2], VT[3], -0.2, 21.0)
vt = [(VT[0], VT[1]), (VT[2], VT[1]), (VT[2], VT[3]), (VT[0], VT[3])]
K.band('kTrim', vt, 18.3, 18.9, 0.45)
K.merlons(vt, 21.0, closed=True, w=1.1, h=1.5, step=2.1, depth=0.8, role='kStone')
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0)):
    for zz in (7.0, 13.0):
        x = (VT[0] + VT[2]) / 2 + nx * 4.5
        y = (VT[1] + VT[3]) / 2 + ny * 4.5
        K.window(x, y, zz, 0.7, 1.6, nx, ny, shape='round', frame='kTrim', glass='tShade', sill=False, depth=0.3)
for cx, cy, r, h in ((-89.5, -25.0, 3.6, 13.5), (-63.0, -50.5, 3.4, 13.0)):
    ring = [(cx + r * math.cos(2 * math.pi * k / 16), cy + r * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    K.solid('kStone', ring, SEA - 0.2, h)
    K.band('kTrim', ring, h - 2.4, h - 1.9, 0.35)
    K.merlons(ring, h, closed=True, w=1.0, h=1.3, step=2.0, depth=0.7, role='kStone')
MC = (-84.0, 48.0, 7.0)                                                  # St Mark's tower
ring = [(MC[0] + MC[2] * math.cos(2 * math.pi * k / 24), MC[1] + MC[2] * math.sin(2 * math.pi * k / 24)) for k in range(24)]
K.solid('kStone', ring, SEA - 0.2, 14.0)
K.band('kTrim', ring, 11.2, 11.8, 0.5)
K.band('kTrim', ring, SEA - 0.2, 1.0, 0.7)
K.merlons(ring, 14.0, closed=True, w=1.1, h=1.4, step=2.3, depth=0.8, role='kStone')
for k in range(5):
    a = math.radians(200 + k * 36)
    K.opening('tShade', MC[0] + MC[2] * math.cos(a), MC[1] + MC[2] * math.sin(a), 6.0, 0.5, 1.6, math.cos(a), math.sin(a), 'rect', 0.5)


# ------------------------------------------------------------------ the town: rows of houses along the lanes
BLOCKS = [(-40.0, -27.0, [(-56, -30), (-25, -3), (2, 22), (27, 50), (55, 78), (83, 100)], 1),
          (-22.0, -2.0, [(-56, -32), (-27, -6), (-1, 22), (27, 52), (57, 80), (85, 104)], 2),
          (3.0, 37.0, [(-56, -30), (63, 84), (89, 100)], 2),
          (42.0, 60.0, [(-54, -30), (-25, -2), (3, 30), (35, 60), (65, 88)], 2),
          (-1.0, 37.0, [(-24.5, -23.0)], 0)]
GATE = (12.0, 56.0, 24.0, 66.0)
HOUSES = []
for y0, y1, spans, rows_ in BLOCKS:
    for xa, xb in spans:
        for r_ in range(rows_):
            ya, yb = (y0, y1) if rows_ == 1 else ((y0, (y0 + y1) / 2) if r_ == 0 else ((y0 + y1) / 2, y1))
            x = xa
            while x < xb - 4.0:
                w = rng.uniform(8.0, 13.0)
                x1 = min(xb, x + w) if xb - (x + w) > 6.0 else xb
                if not (x1 > GATE[0] - 1 and x < GATE[2] + 1 and yb > GATE[1]):
                    if all(math.hypot(px, py) < PL.reach - 6.0 for px in (x, x1) for py in (ya, yb)):
                        HOUSES.append((x, ya, x1, yb, r_))
                x = x1
for k, (x0, y0, x1, y1, r_) in enumerate(HOUSES):
    h = rng.uniform(10.0, 14.0) if y0 > -35 else rng.uniform(12.0, 15.0)
    wall = f'wall{rng.randrange(4)}'
    roof = f'roof{rng.randrange(3)}'
    front = (0.0, -1.0) if r_ == 0 else (0.0, 1.0)
    if front[1] < 0:
        K.house(x0 + 0.05, y0, x1 - 0.05, y1, h, wall, roof=roof, trim='hTrim', front=front, roof_kind='hip' if k % 3 == 0 else 'gable',
                shutters='shutter', door='cDoor', glass='tGlass')
    else:
        K.house(x0 + 0.05, y0, x1 - 0.05, y1, h, wall, roof=roof, trim='hTrim', front=front, roof_kind='hip',
                shutters='shutter', door='cDoor', glass='tGlass')
    floors = max(1, int((h - 1.0) / 3.3))
    for f in range(1, floors):                                          # windows on the west wall too, where lanes open
        K.window(x0 + 0.05, (y0 + y1) / 2, 0.9 + f * 3.3, 0.9, 1.5, -1.0, 0.0, frame='hTrim', glass='tGlass', depth=0.2)
        K.opening('shutter', x0 + 0.05, (y0 + y1) / 2 - 0.8, 0.85 + f * 3.3, 0.45, 1.6, -1.0, 0.0, 'rect', 0.22)
        K.opening('shutter', x0 + 0.05, (y0 + y1) / 2 + 0.8, 0.85 + f * 3.3, 0.45, 1.6, -1.0, 0.0, 'rect', 0.22)
    if k % 3 == 1:
        K.chimney(x0 + (x1 - x0) * 0.3, (y0 + y1) / 2 + 1.5, h, 3.6, w=0.8, role='hChimney', cap='hTrim')

# the Land Gate on the north quay, and its bridge over the channel
K.box('kStone', GATE[0], GATE[1], GATE[2], GATE[3], -0.2, 12.0)
K.portal((GATE[0] + GATE[2]) / 2, GATE[3], 0.0, 3.2, 5.4, 0.0, 1.0, orders=3, shape='round', frame='kTrim', inner='tShade', door='tShade')
K.cornice('kTrim', [(GATE[0], GATE[1]), (GATE[2], GATE[1]), (GATE[2], GATE[3]), (GATE[0], GATE[3])], 12.0, 0.5, 0.8)
K.box('kStone', (GATE[0] + GATE[2]) / 2 - 1.2, (GATE[1] + GATE[3]) / 2 - 1.2, (GATE[0] + GATE[2]) / 2 + 1.2, (GATE[1] + GATE[3]) / 2 + 1.2, 12.0, 15.5)
K.hip('roof0', (GATE[0] + GATE[2]) / 2 - 1.6, (GATE[1] + GATE[3]) / 2 - 1.6, (GATE[0] + GATE[2]) / 2 + 1.6, (GATE[1] + GATE[3]) / 2 + 1.6, 15.4, 2.4, over=0.3)
GX = (GATE[0] + GATE[2]) / 2
K.box('kStone', GX - 3.2, 71.0, GX + 3.2, 91.0, 0.0, 0.4)
arc = [(GX, 0.0)]
bridge = [(71.0, 0.4), (91.0, 0.4), (91.0, SEA - 0.3), (88.5, SEA - 0.3)]
bridge += [(81.0 + 7.5 * math.cos(math.pi * k / 12), SEA - 0.3 + 1.5 * math.sin(math.pi * k / 12)) for k in range(13)]
bridge += [(73.5, SEA - 0.3), (71.0, SEA - 0.3)]
bridge = [(y, z) for y, z in bridge]
K.prism_x('kStone', GX - 3.0, GX + 3.0, [(y, z) for y, z in bridge])
for s in (-1, 1):
    K.box('kTrim', GX + s * 3.0 - 0.4, 72.0, GX + s * 3.0 + 0.4, 90.0, 0.4, 1.4)


# ------------------------------------------------------------------ the Riva: palms, lamps, yachts moored stern-to
for k in range(19):
    x = -54.0 + k * 8.4
    if math.hypot(x, -46.5) < PL.reach - 6.0:
        K.palm(x + rng.uniform(-0.5, 0.5), -46.5, rng.uniform(8.5, 10.5), 0.0, name=f'palm{k}')
        K.lamp(x + 4.2, -53.5, 4.0, role='hIron')
for k in range(7):
    x = -40.0 + k * 10.0
    if math.hypot(x, 96.0) < PL.reach - 6.0:
        K.palm(x, 95.5 + 2.0 * math.sin(x / 17.0), rng.uniform(7.0, 9.0), 0.0, name=f'npalm{k}')


def hull(name, x, y, head, L, B, D, paint, deck):
    """A yacht's hull: a transom stern, full in the middle, a sharp raked bow sheering up; decked."""
    c, s_ = math.cos(head), math.sin(head)
    rings = []
    for i in range(15):
        t = i / 14
        b = max(0.03, 0.5 * B * (0.8 + 0.2 * sst(0.0, 0.4, t)) * math.sqrt(max(0.0, 1.0 - (max(0.0, t - 0.45) / 0.55) ** 2)))
        sh = D * (1.0 + 0.3 * t ** 2)
        kz = -0.5 * D * (1.0 - 0.7 * t)
        ring_ = [(-b, sh), (-0.96 * b, 0.45 * sh), (-0.6 * b, 0.25 * kz), (0.0, kz), (0.6 * b, 0.25 * kz), (0.96 * b, 0.45 * sh), (b, sh)]
        along = -L / 2 + L * t
        rings.append([PL.p(x + c * along - s_ * a, y + s_ * along + c * a, SEA + z) for a, z in ring_])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a_, b_ in zip(vs, vs[1:]):
        for j in range(n):
            f = bm.faces.new((a_[j], a_[(j + 1) % n], b_[(j + 1) % n], b_[j]))
            f.material_index = 0 if j < 6 else 1
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    multi(name, bm, [M[paint], M[deck]], smooth=True)


M['trHullWhite'] = material('trHullWhite', '#f2f2ee', 0.35, coat=0.4)
M['trHullBlue'] = material('trHullBlue', '#2f4f7a', 0.35, coat=0.4)
M['trTeak'] = material('trTeak', '#b98d5c', 0.7, vary='#a87d50', vary_scale=200)
M['trSpar'] = material('trSpar', '#dadcdc', 0.4, metallic=0.5)
spots_boat = []
for k in range(12):
    x = -48.0 + k * 9.0 + rng.uniform(-0.6, 0.6)
    L = rng.uniform(11.0, 14.0)
    y = -57.0 - L / 2 - 0.4
    if math.hypot(x, y - L / 2) > PL.reach - 4.0 or k in (4, 9):
        continue
    head = -math.pi / 2 + rng.uniform(-0.05, 0.05)
    paint = 'trHullBlue' if k % 4 == 2 else 'trHullWhite'
    hull(f'yacht{k}', x, y, head, L, L * 0.3, 1.3, paint, 'trTeak')
    K.box('hCabin', x - 1.2, y - 1.0, x + 1.2, y + 2.6, SEA + 1.3, SEA + 2.4)
    if k % 3 != 1:
        cylinder(f'mast{k}', M['trSpar'], 0.1 * S, 15.0 * S, PL.p(x, y - 0.8, SEA + 1.2), segs=8, r2=0.06 * S)
        bar(f'boom{k}', M['trSpar'], PL.p(x, y - 0.6, SEA + 3.2), PL.p(x, y + 4.0, SEA + 3.0), 0.22 * S)
        bar(f'sail{k}', M['white'], PL.p(x, y - 0.5, SEA + 3.45), PL.p(x, y + 3.6, SEA + 3.3), 0.45 * S)
for k, (x, y, hd, L) in enumerate(((-30.0, -92.0, 0.35, 9.0), (34.0, -96.0, 3.0, 8.0), (-70.0, -72.0, 0.9, 7.0))):
    hull(f'boat{k}', x, y, hd, L, L * 0.34, 1.0, 'trHullWhite' if k != 1 else 'trHullBlue', 'trTeak')
    K.turned_box('hCabin', x, y, L * 0.3, L * 0.22, SEA + 1.0, SEA + 2.0, hd)


# ------------------------------------------------------------------ the pines on the green, trees on the mainland, people
land = Land(base=lambda x, y: ground(x / S, y / S) * S, flat=True)


def clear_of(X, Y, r):
    if not (inside(GREEN, X, Y) or (mainland(X, Y) and Y > 99.0)):
        return False
    if math.hypot(X - MC[0], Y - MC[1]) < MC[2] + 3.0 + r:
        return False
    return abs(X + 75.0) > 3.0 + r or not (-16.0 < Y < 40.0)


wood(land, lambda x, y: 1.0 if clear_of(x / S, y / S, 0.0) else -1.0, kind='broadleaf', size=0.06, density=0.7, cap=40, seed=4,
     colours=('#3f6a2e', '#4b7634', '#355c2a'), avoid=lambda x, y, r: not clear_of(x / S, y / S, r / S), gaps=0.35)

SC = PL.people_scale(exaggerate=1.5)
spots = [(rng.uniform(-55, 98), rng.uniform(-55, -42), 0.0) for k in range(22)]
spots += [(rng.uniform(-22, -2), rng.uniform(10, 34), 0.0) for k in range(10)]
spots += [(rng.uniform(-40, 60), rng.uniform(62, 70), 0.0) for k in range(6)]
spots += [(GX + rng.uniform(-2, 2), rng.uniform(73, 89), 0.4) for k in range(3)]
spots = [p for p in spots if not any(x0 - 0.5 < p[0] < x1 + 0.5 and y0 - 0.5 < p[1] < y1 + 0.5 for x0, y0, x1, y1, r_ in HOUSES)]
K.people(spots, SC, seed=9)

K.build({'tStone': cavity(ashlar('trTowerStone', '#e2d8c2', '#a89e88', '#d6cbb3', 1.2, 0.5, S), 0.02, 0.5),
         'tTrim': material('trTowerTrim', '#f1ebdd', 0.75, vary='#e6dfcf', vary_scale=40.0),
         'tShade': material('trShade', '#3b3733', 0.9),
         'tGlass': material('trGlass', '#3b4248', 0.35),
         'tRoofStone': cavity(material('trRoofStone', '#cfc5ae', 0.8, vary='#bfb59d', vary_scale=40.0, bump=0.3, bump_scale=300.0), 0.02, 0.5),
         'cStone': cavity(ashlar('trChurchStone', '#ddd1b6', '#a09680', '#d0c3a6', 1.2, 0.5, S), 0.02, 0.5),
         'cTrim': material('trChurchTrim', '#efe7d6', 0.75, vary='#e3dac7', vary_scale=40.0),
         'cDoor': material('trDoor', '#5b3f28', 0.7),
         'kStone': cavity(rubble('trFortStone', '#cfc3a6', '#8e8572', 0.9, 0.5, S, vary='#bdb194'), 0.025, 0.5),
         'kTrim': material('trFortTrim', '#e3dac6', 0.8),
         'wall0': material('trWall0', '#e3d6bb', 0.85, vary='#d8caad', vary_scale=30.0, bump=0.15, bump_scale=300.0),
         'wall1': material('trWall1', '#d6c4a0', 0.85, vary='#cab795', vary_scale=30.0, bump=0.15, bump_scale=300.0),
         'wall2': material('trWall2', '#ebe1cc', 0.85, vary='#e0d5bd', vary_scale=30.0, bump=0.15, bump_scale=300.0),
         'wall3': material('trWall3', '#cdb68e', 0.85, vary='#c1aa82', vary_scale=30.0, bump=0.15, bump_scale=300.0),
         'roof0': material('trRoof0', '#c4653d', 0.85, vary='#b35a36', vary_scale=60.0, bump=0.4, bump_scale=500.0),
         'roof1': material('trRoof1', '#b75b39', 0.85, vary='#a65133', vary_scale=60.0, bump=0.4, bump_scale=500.0),
         'roof2': material('trRoof2', '#cf7a4b', 0.85, vary='#bf6e42', vary_scale=60.0, bump=0.4, bump_scale=500.0),
         'hTrim': material('trHouseTrim', '#f3eee2', 0.8),
         'shutter': material('trShutter', '#4d6b4a', 0.75),
         'hChimney': material('trChimney', '#cfc3aa', 0.85),
         'hIron': material('trIron', '#2e2e2c', 0.5, metallic=0.6),
         'hCabin': material('trCabin', '#eeeeea', 0.4),
         'clockFace': material('trClock', '#f4f0e2', 0.6),
         'palm': material('trFrond', '#4f8a36', 0.75, vary='#5e9a3e', vary_scale=60.0),
         'lampGlass': material('trLampGlass', '#f1e8c8', 0.4)})
render('trogir')

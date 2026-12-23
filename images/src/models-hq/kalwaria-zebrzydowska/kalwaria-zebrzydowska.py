# Kalwaria Zebrzydowska, Poland, the Mannerist and baroque pilgrimage park, in the high-quality look (hq.py,
# parts.py, scenery.py), laid out in metres: the Bernardine basilica of Our Lady of the Angels, its
# cream front between two towers under tall baroque helmets with lanterns, its curved gable, portal and
# great window, the nave with pilasters and arched windows under its red roof, the chancel with its
# three-sided end; the domed chapel of the miraculous image on its south side; the monastery's white
# ranges round their cloister garden; the paved forecourt behind its balustrade with its corner chapels;
# chapels of the Calvary out among the woods, sandy paths, lamps, people.
# Run: blender -b --factory-startup -P kalwaria-zebrzydowska.py -- kalwaria-zebrzydowska-1024.png 1024 kalwaria-zebrzydowska.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(1602)
PL = Plan(0.0275, origin=(20.0, 10.5))
S = PL.S
M['kzGrass'] = material('kzGrass', '#76a04a', 0.9, vary='#699343', vary_scale=6, bump=0.3, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['kzGrass']   # hq.py paints the rim as the ground meeting it


def tiled(name, colour, dark, period=0.4):
    return cavity(banded(material(name, colour, 0.8, vary=dark, vary_scale=30, bump=0.5, bump_scale=300), 'Z', 1.0 / (period * S), 0.6), 0.02, 0.45)


M['kzRoof'] = tiled('kzRoof', '#9e4c30', '#8c432b')
M['kzCream'] = cavity(material('kzCream', '#efe2c2', 0.85, vary='#e6d8b6', vary_scale=15), 0.04, 0.5)
M['kzTrim'] = cavity(material('kzTrim', '#f7f2e6', 0.8, vary='#efe9db', vary_scale=20), 0.03, 0.5)
M['kzWhite'] = cavity(material('kzWhite', '#f1ece1', 0.85, vary='#e8e2d5', vary_scale=15), 0.04, 0.5)
M['kzCopper'] = material('kzCopper', '#56756b', 0.45, vary='#4b685f', vary_scale=10, metallic=0.3)
M['kzShade'] = material('kzShade', '#b3a68b', 0.9)
M['kzDark'] = material('kzDark', '#2f2a26', 0.95)
M['kzDoor'] = material('kzDoor', '#5a3f2c', 0.7)
M['kzPave'] = material('kzPave', '#c4bba9', 0.9, vary='#b8ae9b', vary_scale=40, bump=0.3, bump_scale=800)
M['kzSand'] = material('kzSand', '#d4c49f', 0.9, vary='#c8b892', vary_scale=60, bump=0.3, bump_scale=700)
M['kzLamp'] = material('kzLamp', '#fff2c8', 0.3)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
BUILT = []


def cross(x, y, z, h=1.8):
    K.box('gold', x - 0.08, y - 0.08, x + 0.08, y + 0.08, z, z + h)
    K.box('gold', x - 0.08, y - 0.5, x + 0.08, y + 0.5, z + h * 0.6, z + h * 0.7)


def helmet(name, x, y, z, r):
    """A baroque tower helmet: its bell, the neck, the open lantern, the little bulb and spike."""
    prof = [(r, 0.0), (r, 0.4), (r * 0.88, 0.6), (r, 2.0), (r * 0.82, 3.4), (r * 0.42, 4.7), (r * 0.27, 5.5), (r * 0.27, 5.6)]
    lathe(name, M['kzCopper'], [(a * S, b * S) for a, b in prof], PL.p(x, y, z), segs=8, smooth=False)
    lathe(f'{name}Lantern', M['kzTrim'], [(r * 0.32 * S, 0.0), (r * 0.32 * S, 2.3 * S), (0.0, 2.3 * S)], PL.p(x, y, z + 5.55), segs=8)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        c = r * 0.32 * math.cos(math.pi / 8)
        K.opening('dark', x + c * math.cos(a), y + c * math.sin(a), z + 6.0, 0.45, 1.3, math.cos(a), math.sin(a), 'round', 0.2)
    top = [(r * 0.38, 0.0), (r * 0.38, 0.25), (r * 0.45, 0.9), (r * 0.2, 1.8), (r * 0.06, 2.8), (0.0, 2.9)]
    lathe(f'{name}Cap', M['kzCopper'], [(a * S, b * S) for a, b in top], PL.p(x, y, z + 7.8), segs=8)
    cross(x, y, z + 10.6, 1.6)


def win(x, y, z, nx, ny, w=1.1, h=1.7, shape='rect'):
    K.window(x, y, z, w, h, nx, ny, shape=shape, frame='trim', glass='glass', sill=True, bars=(shape == 'rect'), depth=0.2)


# ------------------------------------------------------------------ the basilica: nave, front, towers
NX0, NX1, NW, HN = 0.0, 48.0, 7.5, 17.0
K.box('cream', NX0, -NW, NX1, NW, -0.2, HN)
NO = [(NX0, -NW), (NX1, -NW), (NX1, NW), (NX0, NW)]
K.plinth('trim', NO, 1.0, 0.25)
K.cornice('trim', NO, HN, 0.6, 0.9)
K.pilasters(6.0, -NW, NX1, -NW, 6, 1.0, HN - 1.0, w=1.0, out=0.3, role='trim')
for k in range(6):
    win(6.0 + 7.0 * (k + 0.5), -NW, 6.5, 0.0, -1.0, 2.0, 4.6, 'round')
K.prism_x('cream', NX0, NX1, [(-NW, HN - 0.05), (NW, HN - 0.05), (0.0, HN + 7.25)])
K.prism_x('roof', NX0 - 0.5, NX1 + 0.4, [(-NW - 0.5, HN - 0.25), (0.0, HN + 7.5), (NW + 0.5, HN - 0.25), (NW + 0.5, HN + 0.15), (0.0, HN + 7.9), (-NW - 0.5, HN + 0.15)])

FX = -1.0                                            # the front between the towers
K.box('cream', FX, -NW, NX0 + 0.2, NW, -0.2, 21.2)
K.pilasters(FX, NW - 0.6, FX, -NW + 0.6, 4, 1.0, 20.2, w=1.1, out=0.35, role='trim')
K.relief('trim', FX, 0.0, -1.0, 0.0, -0.1, 0.55, [(-NW, 20.2), (NW, 20.2), (NW, 21.2), (-NW, 21.2)])
K.relief('cream', FX, 0.0, -1.0, 0.0, -0.5, 0.3, [(-NW, 21.1), (NW, 21.1), (NW, 22.0), (5.0, 22.6), (3.6, 25.0), (0.0, 26.5), (-3.6, 25.0), (-5.0, 22.6), (-NW, 22.0)])
K.relief('trim', FX, 0.0, -1.0, 0.0, -0.4, 0.45, [(-0.9, 21.6), (0.9, 21.6), (0.9, 23.8), (-0.9, 23.8)])
cross(FX - 0.2, 0.0, 26.4, 2.0)
K.portal(FX, 0.0, 0.0, 2.6, 4.6, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='shade', door='door', step=0.45)
win(FX, 0.0, 9.5, -1.0, 0.0, 2.2, 4.4, 'round')
for u in (-4.6, 4.6):
    K.opening('shade', FX, u, 3.0, 1.4, 3.2, -1.0, 0.0, 'round', 0.3)
    K.opening('shade', FX, u, 12.0, 1.3, 2.6, -1.0, 0.0, 'round', 0.3)

TX0, TX1, HT = -1.5, 5.0, 30.0
for sy in (-1.0, 1.0):
    y0, y1 = sorted((NW * sy, (NW + 6.5) * sy))
    K.box('cream', TX0, y0, TX1, y1, -0.2, HT)
    TO = [(TX0, y0), (TX1, y0), (TX1, y1), (TX0, y1)]
    K.plinth('trim', TO, 1.0, 0.25)
    for z in (10.5, 21.0):
        K.string_course('trim', TO, z, 0.3, 0.5)
    K.cornice('trim', TO, HT, 0.6, 0.9)
    ym = (y0 + y1) / 2
    for nx, ny, fx, fy in ((-1.0, 0.0, TX0, ym), (0.0, sy, (TX0 + TX1) / 2, y1 if sy > 0 else y0)):
        for u in (-3.05, 3.05):
            K.relief('trim', fx, fy, nx, ny, -0.1, 0.25, [(u - 0.45, 1.0), (u + 0.45, 1.0), (u + 0.45, HT - 0.9), (u - 0.45, HT - 0.9)])
        win(fx, fy, 5.0, nx, ny, 1.3, 2.4, 'round')
        win(fx, fy, 14.0, nx, ny, 1.2, 2.2, 'round')
        K.opening('dark', fx, fy, 23.0, 1.7, 4.4, nx, ny, 'round', 0.4)
        K.relief('trim', fx, fy, nx, ny, -0.1, 0.2, [(-1.3, 22.6), (1.3, 22.6), (1.3, 27.8), (-1.3, 27.8)])
    helmet(f'kzHelmet{int(sy)}', (TX0 + TX1) / 2, ym, HT - 0.05, 3.7)

# the chancel and its three-sided end
CX1, CW, HC = 60.0, 6.0, 15.0
K.box('cream', NX1 - 0.1, -CW, CX1, CW, -0.2, HC)
CO = [(NX1, -CW), (CX1, -CW), (CX1, CW), (NX1, CW)]
K.cornice('trim', CO, HC, 0.5, 0.8)
K.prism_x('cream', NX1, CX1, [(-CW, HC - 0.05), (CW, HC - 0.05), (0.0, HC + 5.6)])
K.prism_x('roof', NX1, CX1 + 0.3, [(-CW - 0.5, HC - 0.25), (0.0, HC + 6.0), (CW + 0.5, HC - 0.25), (CW + 0.5, HC + 0.15), (0.0, HC + 6.4), (-CW - 0.5, HC + 0.15)])
K.apse(CX1, 0.0, CW, HC, 3.4, 0.0, wall='cream', roof='roof', trim='trim', recess='shade', sides=3, windows=(-60, 0, 60), window_w=1.4, window_h=4.2)
for x in (51.0, 57.0):
    win(x, -CW, 6.0, 0.0, -1.0, 1.8, 4.2, 'round')

# the domed chapel of the miraculous image on the south side
DX0, DX1, DY0, DY1, HD = 16.0, 28.0, -19.0, -NW + 0.1, 14.0
DCX, DCY = (DX0 + DX1) / 2, (DY0 + DY1) / 2
K.box('cream', DX0, DY0, DX1, DY1, -0.2, HD)
DO = [(DX0, DY0), (DX1, DY0), (DX1, DY1), (DX0, DY1)]
K.plinth('trim', DO, 1.0, 0.25)
K.cornice('trim', DO, HD, 0.6, 0.9)
K.pilasters(DX0, DY0, DX1, DY0, 3, 1.0, HD - 1.0, w=1.0, out=0.3, role='trim')
K.pilasters(DX0, DY1, DX0, DY0, 2, 1.0, HD - 1.0, w=1.0, out=0.3, role='trim')
for x in (DCX - 2.0, DCX + 2.0):
    win(x, DY0, 6.0, 0.0, -1.0, 1.6, 4.0, 'round')
win(DX0, DCY, 6.0, -1.0, 0.0, 1.6, 4.0, 'round')
lathe('kzDrum', M['kzCream'], [(4.5 * S, 0.0), (4.5 * S, 4.2 * S), (0.0, 4.2 * S)], PL.p(DCX, DCY, HD - 0.1), segs=8)
lathe('kzDrumCornice', M['kzTrim'], [(4.95 * S, 0.0), (4.95 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(DCX, DCY, HD + 3.9), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    c = 4.5 * math.cos(math.pi / 8)
    win(DCX + c * math.cos(a), DCY + c * math.sin(a), HD + 1.0, math.cos(a), math.sin(a), 1.0, 2.0, 'round')
prof = [(4.8, 0.0), (4.6, 1.6), (4.0, 3.0), (3.0, 4.2), (1.6, 5.0), (0.9, 5.3)]
lathe('kzDome', M['kzCopper'], [(a * S, b * S) for a, b in prof], PL.p(DCX, DCY, HD + 4.35), segs=32, smooth=True)
lathe('kzDomeLantern', M['kzTrim'], [(0.9 * S, 0.0), (0.9 * S, 2.0 * S), (1.1 * S, 2.0 * S), (1.1 * S, 2.3 * S), (0.0, 2.3 * S)], PL.p(DCX, DCY, HD + 9.6), segs=8)
lathe('kzDomeCap', M['kzCopper'], [(1.0 * S, 0.0), (0.9 * S, 0.6 * S), (0.3 * S, 1.4 * S), (0.0, 1.6 * S)], PL.p(DCX, DCY, HD + 11.85), segs=16, smooth=True)
cross(DCX, DCY, HD + 13.4, 1.4)

# ------------------------------------------------------------------ the monastery round its cloister garth
WINGS = [(6.0, NW, 16.0, 40.0), (42.0, NW, 52.0, 40.0), (16.0, 30.0, 42.0, 40.0)]
HM = 13.0
for k, (x0, y0, x1, y1) in enumerate(WINGS):
    K.box('white', x0, y0 - 0.1, x1, y1, -0.2, HM)
    K.band('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], HM - 0.45, HM, 0.3)
    K.hip('roof', x0, y0 - 0.1, x1, y1, HM - 0.05, 4.2, 0.45)
    BUILT.append((x0, y0, x1, y1))
for f in range(3):
    for y in [10.5 + 2.9 * j for j in range(10)]:
        win(6.0, y, 1.4 + 3.9 * f, -1.0, 0.0, 1.0, 1.6)
    for y in [10.5 + 2.9 * j for j in range(7)]:
        win(16.0, y, 1.4 + 3.9 * f, 1.0, 0.0, 1.0, 1.6)
    for x in [18.5 + 2.9 * j for j in range(8)]:
        win(x, 30.0, 1.4 + 3.9 * f, 0.0, -1.0, 1.0, 1.6)
K.chimney(11.0, 22.0, HM + 1.6, 3.2, role='white', cap='trim')
K.chimney(29.0, 35.0, HM + 1.6, 3.2, role='white', cap='trim')
slab('kzGarth1', M['kzSand'], [PL.xy(x, y) for x, y in ((28.2, NW + 0.3), (29.8, NW + 0.3), (29.8, 29.8), (28.2, 29.8))], G - 0.002, G + 0.0015, margin=0.006, ground=False)
slab('kzGarth2', M['kzSand'], [PL.xy(x, y) for x, y in ((16.2, 18.2), (41.8, 18.2), (41.8, 19.8), (16.2, 19.8))], G - 0.0021, G + 0.0014, margin=0.006, ground=False)

# ------------------------------------------------------------------ the forecourt, its balustrade and corner chapels
QX0, QX1, QY = -24.0, -3.0, 15.0
slab('kzCourt', M['kzPave'], [PL.xy(x, y) for x, y in ((QX0, -QY), (QX1, -QY), (QX1, QY), (QX0, QY))], G - 0.002, G + 0.0015, margin=0.006, ground=False)
K.parapet([(QX1, -QY), (QX0, -QY), (QX0, -2.5)], 0.0, h=1.1, spacing=0.6, role='trim')
K.parapet([(QX0, 2.5), (QX0, QY), (QX1, QY)], 0.0, h=1.1, spacing=0.6, role='trim')
for k, sy in enumerate((-1.0, 1.0)):
    cx, cy = QX0 + 2.0, sy * (QY - 2.0)
    K.box('white', cx - 2.0, cy - 2.0, cx + 2.0, cy + 2.0, -0.2, 5.0)
    K.cornice('trim', [(cx - 2.0, cy - 2.0), (cx + 2.0, cy - 2.0), (cx + 2.0, cy + 2.0), (cx - 2.0, cy + 2.0)], 5.0, 0.4, 0.6)
    K.opening('dark', cx - 2.0, cy, 0.0, 1.2, 2.6, -1.0, 0.0, 'round', 0.3)
    K.opening('dark', cx, cy - 2.0, 0.0, 1.2, 2.6, 0.0, -1.0, 'round', 0.3)
    lathe(f'kzGateDome{k}', M['kzCopper'], [(2.1 * S, 0.0), (1.9 * S, 0.9 * S), (1.2 * S, 1.9 * S), (0.45 * S, 2.6 * S), (0.0, 3.4 * S)], PL.p(cx, cy, 4.95), segs=8)
    BUILT.append((cx - 2.0, cy - 2.0, cx + 2.0, cy + 2.0))
for x, y in ((-20.0, -9.0), (-20.0, 9.0), (-8.0, -11.0), (-8.0, 11.0)):
    K.lamp(x, y, 4.2, role='iron')


# ------------------------------------------------------------------ chapels of the Calvary out in the woods, paths
def chapel(name, x, y, kind):
    if kind == 'oct':
        K.solid('white', [(x + 3.2 * math.cos(math.pi / 8 + k * math.pi / 4), y + 3.2 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], -0.2, 6.0)
        lathe(f'{name}Eave', M['kzTrim'], [(3.4 * S, 0.0), (3.4 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(x, y, 5.8), segs=8)
        lathe(f'{name}Dome', M['kzRoof'], [(3.3 * S, 0.0), (2.9 * S, 1.4 * S), (1.8 * S, 2.6 * S), (0.5 * S, 3.4 * S), (0.0, 3.5 * S)], PL.p(x, y, 6.15), segs=8)
        K.opening('dark', x, y - 2.96, 0.0, 1.2, 2.6, 0.0, -1.0, 'round', 0.3)
        K.opening('dark', x - 2.96, y, 1.6, 0.8, 1.6, -1.0, 0.0, 'round', 0.3)
        cross(x, y, 9.6, 1.3)
    else:
        K.box('white', x - 3.0, y - 3.5, x + 3.0, y + 3.5, -0.2, 6.0)
        K.cornice('trim', [(x - 3.0, y - 3.5), (x + 3.0, y - 3.5), (x + 3.0, y + 3.5), (x - 3.0, y + 3.5)], 6.0, 0.4, 0.6)
        K.prism_y('roof', y - 3.9, y + 3.9, [(x - 3.5, 5.8), (x + 3.5, 5.8), (x, 9.2)])
        K.pediment(x - 3.0, y - 3.5, x + 3.0, y - 3.5, 6.0, 2.6, out=0.4, role='trim', fill='white')
        K.opening('dark', x, y - 3.5, 0.0, 1.4, 2.8, 0.0, -1.0, 'round', 0.3)
        K.opening('dark', x - 3.0, y, 1.6, 0.9, 1.7, -1.0, 0.0, 'round', 0.3)
        K.box('white', x - 0.7, y + 1.2, x + 0.7, y + 2.6, 8.0, 10.2)
        lathe(f'{name}Bulb', M['kzCopper'], [(1.0 * S, 0.0), (0.9 * S, 0.7 * S), (0.3 * S, 1.6 * S), (0.0, 2.0 * S)], PL.p(x, y + 1.9, 10.15), segs=8)
        cross(x, y + 1.9, 12.0, 1.0)
    BUILT.append((x - 3.6, y - 3.6, x + 3.6, y + 3.6))


CHAPELS = [(45.0, -25.0, 'gable'), (-8.0, -30.0, 'oct'), (-20.0, 34.0, 'gable'), (63.0, 30.0, 'oct')]
for k, (x, y, kind) in enumerate(CHAPELS):
    chapel(f'kzChapel{k}', x, y, kind)


def path(name, pts, w=1.6):
    for k, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
        L = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / L * w / 2, (bx - ax) / L * w / 2
        ex, ey = (bx - ax) / L * w / 2, (by - ay) / L * w / 2
        slab(f'{name}{k}', M['kzSand'], [PL.xy(*p) for p in ((ax + nx - ex, ay + ny - ey), (ax - nx - ex, ay - ny - ey), (bx - nx + ex, by - ny + ey), (bx + nx + ex, by + ny + ey))],
             G - 0.002 - 0.0001 * k, G + 0.0015 - 0.0001 * k, margin=0.006, ground=False)


path('kzPathSE', [(10.0, -17.0), (24.0, -24.0), (36.0, -27.0), (41.5, -25.5)])
path('kzPathSW', [(-12.0, -15.5), (-9.5, -22.0), (-8.5, -26.5)])
path('kzPathNW', [(-22.0, 15.5), (-24.0, 22.0), (-21.5, 30.0)])
path('kzPathNE', [(52.5, 34.0), (57.0, 33.0), (59.5, 30.5)])
path('kzPathW', [(-24.5, 0.0), (-40.0, 0.0)], 3.0)

# ------------------------------------------------------------------ the woods, the garth's trees, people
BUILT += [(NX0 - 2.0, -NW - 1.0, CX1 + 7.0, NW + 1.0), (TX0 - 1.0, -15.0, TX1 + 1.0, 15.0), (DX0 - 1.0, DY0 - 1.0, DX1 + 1.0, DY1),
          (QX0 - 1.0, -QY - 1.0, QX1 + 1.0, QY + 1.0)]


def keep_clear(x, y, r):
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S + 0.8
    if any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in BUILT):
        return True
    return (16.0 - m < xm < 42.0 + m and NW - m < ym < 30.0 + m) or (abs(ym) < 3.5 + m and xm < QX0) or (-3.0 - m < xm < 62.0 + m and -26.0 - m < ym < -NW + m)


wood(area=None, kind='mixed', size=0.06, cap=150, seed=41, avoid=keep_clear, gaps=0.3, density=1.1)
for k, (x, y) in enumerate(((22.0, 24.0), (36.0, 13.0))):
    tx, ty = PL.xy(x, y)
    wood(area=(tx, ty, 2.5 * S), kind='broadleaf', size=0.06, cap=3, seed=50 + k)
spots = [(-18.0, -6.0), (-14.0, 4.0), (-10.0, -2.0), (-6.0, 8.0), (-5.0, -4.5), (-21.0, 12.0), (8.0, -12.0), (14.0, -17.0), (30.0, -24.0), (-9.0, -25.0), (26.0, 16.0)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1602)

K.build({'cream': M['kzCream'], 'trim': M['kzTrim'], 'white': M['kzWhite'], 'roof': M['kzRoof'], 'shade': M['kzShade'], 'dark': M['kzDark'],
         'door': M['kzDoor'], 'glass': M['glass'], 'gold': M['gold'], 'iron': M['iron'], 'lampGlass': M['kzLamp']})

R = Matrix.Rotation(math.radians(20.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('kalwaria-zebrzydowska')

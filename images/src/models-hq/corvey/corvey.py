# Corvey Abbey in the high-quality look (hq.py, parts.py), laid out in metres, drawn smaller and closer
# together than it is. The Carolingian westwork of 885: its massive front of coursed rubble stone with
# dressed quoins, the three round entrance arches and the door, the three round-arched windows over
# them, the inscribed stone tablet, the string course; the two square towers with their slit windows,
# their belfries of paired arches on colonnettes, cornices and slate pyramid spires with gilt balls and
# crosses; the gabled middle between them with its dwarf gallery and oculus. Behind it the abbey church
# with its buttresses, tall pointed windows, slate roof and polygonal apse; beside it part of the white
# Baroque abbey ranges with their framed windows, middle bay with a pediment and portal, cornice and
# hipped slate roofs with dormers. The gravel forecourt with its path, lawns, trees and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P corvey.py -- corvey-1024.png 1024 corvey.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.055, origin=(4.0, 6.0))
S = PL.S
M['cvRubble'] = cavity(rubble('cvRubble', '#c8bda4', '#8a7f6c', 0.8, 0.38, S, vary='#b3a78e'), 0.03, 0.5)
M['cvDress'] = cavity(ashlar('cvDress', '#ddd4c0', '#efeae0', '#d3c9b3', 1.0, 0.5, S), 0.03, 0.45)
M['cvAshlar'] = cavity(ashlar('cvAshlar', '#cfc3aa', '#ece6db', '#c5b99f', 1.6, 0.6, S), 0.03, 0.5)
M['cvPlaster'] = cavity(material('cvPlaster', '#efe8d8', 0.8, vary='#e7dfcd', vary_scale=14, bump=0.05, bump_scale=200), 0.03, 0.4)
M['cvSlate'] = cavity(banded(material('cvSlate', '#5b6168', 0.5, vary='#535960', vary_scale=20, bump=0.15, bump_scale=250), 'Z', 0.314 / (0.4 * S),
                             strength=0.3), 0.02, 0.5)
M['cvSpire'] = cavity(banded(material('cvSpire', '#454c55', 0.45, vary='#3e454e', vary_scale=20, bump=0.15, bump_scale=250), 'Z', 0.314 / (0.4 * S),
                             strength=0.3), 0.02, 0.5)
M['cvTablet'] = material('cvTablet', '#e6dfcf', 0.6)
M['cvLetters'] = material('cvLetters', '#5b5348', 0.7)
Z0 = 0.05
WW = (-10.5, -8.0, 10.5, 4.0)                      # the westwork's lower block
LB, TT = 14.5, 24.5                                # its top, the towers' cornice
TOWERS = ((-10.5, -5.0), (5.0, 10.5))              # the towers' x, from the front back to TY
TY = -1.5
CH = (-7.5, 4.0, 7.5, 22.0)                        # the church's nave
AB = (13.0, -4.0, 27.0, 9.0)                       # the abbey's front range
AW = (13.0, 9.0, 24.0, 20.0)                       # its return wing


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def height(x, y):
    """Flat round the abbey, the lawn rolling a little out to the left."""
    mx, my = x / S + PL.ox, y / S + PL.oy
    return (Z0 + 0.35 * smooth((-12.0 - mx) / 4.0) * (1.0 + math.sin(my * 0.35))) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if abs(mx) < 1.3 and my < WW[1]:
        return 2
    if -12.0 < mx < 29.0 and my < WW[1] + 0.5 and my > -24.0:
        return 1
    if 10.0 < mx < 30.0 and my < AB[3] and my > AB[1] - 1.0:
        return 1
    return 0


land = ground_tile(height, [M['lawn'], M['gravel'], M['paving']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def quoins(cx, cy, sx, sy, z0, z1):
    """Dressed corner stones up a corner, long and short in turn on its two faces."""
    k = 0
    z = z0
    while z < z1 - 0.3:
        la, lb = (0.95, 0.5) if k % 2 else (0.5, 0.95)
        zt = min(z1, z + 0.5)
        K.box('dress', cx - 0.06 * sx, cy - 0.06 * sy, cx + la * sx, cy + 0.32 * sy, z, zt - 0.04)
        K.box('dress', cx - 0.06 * sx, cy - 0.06 * sy, cx + 0.32 * sx, cy + lb * sy, z, zt - 0.04)
        z = zt
        k += 1


def biforium(x, y, nx, ny, z):
    """A belfry opening: two round arches on a colonnette under one arch, in its dressed frame."""
    K.opening('dress', x, y, z - 0.2, 2.9, 3.4, nx, ny, 'round', 0.3)
    K.opening('dark', x, y, z, 2.4, 3.0, nx, ny, 'round', 0.36)
    for s in (-1, 1):
        u = s * 0.62
        K.opening('dress', x - ny * u, y + nx * u, z, 1.05, 2.3, nx, ny, 'round', 0.42)
        K.opening('dark', x - ny * u, y + nx * u, z, 0.8, 2.15, nx, ny, 'round', 0.5)
    cylinder(f'colonnette{x:.0f}{y:.0f}', M['cvDress'], 0.14 * S, 2.2 * S, PL.p(x + nx * 0.1, y + ny * 0.1, z), segs=10)


# ------------------------------------------------------------------ the westwork: its lower block
K.box('rubble', *WW, -0.4, LB)
K.band('dress', rect(*WW), -0.4, 0.8, 0.2)
K.string_course('dress', rect(*WW), LB, out=0.3, h=0.45)
for cx, cy, sx, sy in ((WW[0], WW[1], 1, 1), (WW[2], WW[1], -1, 1), (WW[0], WW[3], 1, -1), (WW[2], WW[3], -1, -1)):
    quoins(cx, cy, sx, sy, 0.8, LB - 0.25)
K.row('dress', -4.0, WW[1], 4.0, WW[1], 3, -0.15, 2.3, 4.75, 'round', 0.35)
K.row('dark', -4.0, WW[1], 4.0, WW[1], 3, 0.0, 1.8, 4.35, 'round', 0.45)
K.opening('door', 0.0, WW[1], 0.0, 1.5, 3.3, 0.0, -1.0, 'round', 0.55)
K.row('dress', -4.0, WW[1], 4.0, WW[1], 3, 7.3, 1.7, 3.4, 'round', 0.3)
K.row('dark', -4.0, WW[1], 4.0, WW[1], 3, 7.5, 1.25, 3.0, 'round', 0.38)
K.relief('tablet', 0.0, WW[1], 0.0, -1.0, -0.1, 0.14, [(-2.6, 11.9), (2.6, 11.9), (2.6, 13.8), (-2.6, 13.8)])
rnd = random.Random(885)
for zl in (12.25, 12.95):
    u = -2.3
    while u < 2.2:
        w = rnd.uniform(0.08, 0.22)
        K.relief('letters', 0.0, WW[1], 0.0, -1.0, -0.1, 0.18, [(u, zl), (u + w, zl), (u + w, zl + 0.45), (u, zl + 0.45)])
        u += w + rnd.uniform(0.06, 0.16)
for x0, x1 in TOWERS:
    xm = (x0 + x1) / 2
    for z in (4.5, 9.5):
        K.opening('dress', xm, WW[1], z - 0.2, 0.95, 2.2, 0.0, -1.0, 'round', 0.3)
        K.opening('dark', xm, WW[1], z, 0.55, 1.8, 0.0, -1.0, 'round', 0.38)
for y in (-4.5, 0.5):
    for z in (4.5, 9.5):
        K.opening('dress', WW[0], y, z - 0.2, 0.95, 2.2, -1.0, 0.0, 'round', 0.3)
        K.opening('dark', WW[0], y, z, 0.55, 1.8, -1.0, 0.0, 'round', 0.38)

# ------------------------------------------------------------------ the two towers
for x0, x1 in TOWERS:
    xm, ym = (x0 + x1) / 2, (WW[1] + TY) / 2
    K.box('rubble', x0, WW[1], x1, TY, LB, TT)
    K.string_course('dress', rect(x0, WW[1], x1, TY), 19.9, out=0.25, h=0.35)
    K.cornice('dress', rect(x0, WW[1], x1, TY), TT + 0.6, out=0.6, h=0.8)
    for cx, cy, sx, sy in ((x0, WW[1], 1, 1), (x1, WW[1], -1, 1), (x0, TY, 1, -1), (x1, TY, -1, -1)):
        quoins(cx, cy, sx, sy, LB + 0.25, TT)
    outer = -1.0 if x0 < 0 else 1.0
    for fx, fy, nx, ny in ((xm, WW[1], 0.0, -1.0), (x0 if x0 < 0 else x1, ym, outer, 0.0)):
        K.opening('dress', fx, fy, 16.0, 0.95, 2.4, nx, ny, 'round', 0.3)
        K.opening('dark', fx, fy, 16.2, 0.55, 2.0, nx, ny, 'round', 0.38)
        biforium(fx, fy, nx, ny, 20.6)
    eave = [(x0 - 0.45, WW[1] - 0.45), (x1 + 0.45, WW[1] - 0.45), (x1 + 0.45, TY + 0.45), (x0 - 0.45, TY + 0.45)]
    K.polygon_roof('spire', eave, (xm, ym, TT + 11.0), TT + 0.55)
    for ex, ey in eave:
        bar(f'spireHip{x0:.0f}{ex:.0f}{ey:.0f}', M['lead'], PL.p(ex, ey, TT + 0.6), PL.p(xm, ym, TT + 11.0), 0.2 * S)
    cylinder(f'spireRod{x0:.0f}', M['gold'], 0.08 * S, 2.6 * S, PL.p(xm, ym, TT + 10.9), segs=6)
    K.blob('gold', xm, ym, TT + 11.6, 0.42, 1.0)
    bar(f'spireCross{x0:.0f}', M['gold'], PL.p(xm - 0.6, ym, TT + 12.7), PL.p(xm + 0.6, ym, TT + 12.7), 0.14 * S)

# ------------------------------------------------------------------ the gabled middle between the towers
K.box('rubble', -5.0, WW[1], 5.0, WW[3], LB, 21.5)
K.prism_y('rubble', WW[1], WW[3], [(-5.0, 21.4), (5.0, 21.4), (0.0, 25.4)])
K.prism_y('slate', WW[1] - 0.5, WW[3] + 0.5, [(-5.5, 21.3), (5.5, 21.3), (5.5, 21.6), (0.0, 26.0), (-5.5, 21.6)])
K.opening('dress', 0.0, WW[1], 23.2, 1.5, 1.5, 0.0, -1.0, 'round', 0.3)
K.opening('dark', 0.0, WW[1], 23.4, 1.1, 1.1, 0.0, -1.0, 'round', 0.38)
K.row('dress', -4.0, WW[1], 4.0, WW[1], 5, 16.4, 1.25, 2.7, 'round', 0.3)
K.row('dark', -4.0, WW[1], 4.0, WW[1], 5, 16.6, 0.9, 2.3, 'round', 0.38)
for k in range(4):
    x = -4.0 + 8.0 * (k + 1) / 5
    cylinder(f'galleryCol{k}', M['cvDress'], 0.13 * S, 2.3 * S, PL.p(x, WW[1] - 0.1, 16.6), segs=10)
K.row('dress', -4.0, WW[1], 4.0, WW[1], 2, 19.6, 1.2, 2.2, 'round', 0.3)
K.row('dark', -4.0, WW[1], 4.0, WW[1], 2, 19.8, 0.8, 1.8, 'round', 0.38)
for x0, x1 in TOWERS:
    K.prism_x('slate', x0 - 0.4, x1 + 0.4, [(TY, 20.0), (TY, 20.3), (WW[3] + 0.5, LB - 0.2), (WW[3] + 0.5, LB - 0.5)])

# ------------------------------------------------------------------ the abbey church behind
x0, y0, x1, y1 = CH
K.box('ashlar', x0, y0, x1, y1, -0.3, 15.0)
K.band('dress', rect(*CH), -0.3, 0.9, 0.2)
K.cornice('dress', rect(*CH), 15.0, out=0.5, h=0.7)
K.prism_y('slate', y0 - 0.3, y1 + 0.5, [(x0 - 0.7, 14.8), (x1 + 0.7, 14.8), (x1 + 0.7, 15.1), (0.0, 24.0), (x0 - 0.7, 15.1)])
for x, nx in ((x0, -1.0), (x1, 1.0)):
    for k in range(5):
        y = y0 + 1.6 + k * 4.0
        K.buttress(x, y, nx, 0.0, 1.1, 1.6, 13.5, steps=2, role='dress')
        if k < 4:
            K.gothic_window(x, y + 2.0, 4.6, 2.0, 7.2, nx, 0.0, lights=2, frame='dress', glass='glass')
K.apse(0.0, y1, 6.6, 14.0, 5.5, 90.0, wall='ashlar', roof='slate', trim='dress', recess='dark', sides=5, windows=(-36.0, 0.0, 36.0),
       window_w=1.6, window_h=6.0)

# ------------------------------------------------------------------ the Baroque abbey ranges
x0, y0, x1, y1 = AB
K.box('plaster', x0, y0, x1, y1, -0.3, 13.5)
K.band('dress', rect(*AB), -0.3, 1.0, 0.15)
K.cornice('dress', rect(*AB), 13.5, out=0.6, h=0.8)
for cx in (x0 + 0.3, x1 - 0.3):
    K.relief('dress', cx, y0, 0.0, -1.0, -0.1, 0.12, [(-0.3, 1.0), (0.3, 1.0), (0.3, 12.7), (-0.3, 12.7)])
BAYS = [x0 + 1.4 + k * (x1 - x0 - 2.8) / 6 for k in range(7)]
MID = BAYS[3]
K.box('plaster', MID - 1.25, y0 - 0.5, MID + 1.25, y0, -0.3, 13.5)
K.pediment(MID - 1.45, y0 - 0.5, MID + 1.45, y0 - 0.5, 13.5, 1.9, out=0.4, role='dress', fill='plaster')
for k, x in enumerate(BAYS):
    yf = y0 - 0.5 if k == 3 else y0
    if k == 3:
        K.portal(x, yf, 0.0, 1.5, 3.0, 0.0, -1.0, orders=1, shape='round', frame='dress', inner='dress', door='door')
    else:
        K.window(x, yf, 1.7, 1.15, 2.2, 0.0, -1.0, 'rect', frame='dress', glass='glass', hood='cornice')
    for z in (5.9, 10.1):
        K.window(x, yf, z, 1.15, 2.2, 0.0, -1.0, 'rect', frame='dress', glass='glass')
for y in (-1.6, 1.4, 4.4, 7.2):
    for z in (1.7, 5.9, 10.1):
        K.window(x0, y, z, 1.15, 2.2, -1.0, 0.0, 'rect', frame='dress', glass='glass')
K.hip('slate', x0, y0, x1, y1, 13.4, 5.0, over=0.5)
K.box('plaster', AW[0], AW[1], AW[2], AW[3], -0.3, 13.5)
K.cornice('dress', rect(*AW), 13.5, out=0.6, h=0.8)
K.hip('slate', *AW, 13.4, 4.6, over=0.5)
for x in BAYS[::2]:
    K.dormer(x, y0 + 1.3, 14.7, 1.3, 1.5, 0.0, -1.0, wall='plaster', roof='slate', glass='glass', out=0.9)
for y in (-0.5, 4.5):
    K.dormer(x0 + 1.3, y, 14.7, 1.3, 1.5, -1.0, 0.0, wall='plaster', roof='slate', glass='glass', out=0.9)
# the wall and gateway between the westwork and the abbey
K.box('plaster', WW[2], 0.5, x0, 1.2, -0.3, 4.6)
K.opening('dress', (WW[2] + x0) / 2, 0.5, 0.0, 1.8, 3.4, 0.0, -1.0, 'round', 0.3)
K.opening('dark', (WW[2] + x0) / 2, 0.5, 0.0, 1.4, 3.1, 0.0, -1.0, 'round', 0.4)

# ------------------------------------------------------------------ trees, lamps and people
for k, (x, y) in enumerate(((-15.0, 10.0), (-13.5, 18.0), (-17.0, 2.0), (17.0, 22.5), (6.0, 27.5))):
    tree(f'lime{k}', *PL.xy(x, y), h=rnd.uniform(8.0, 9.5) * S, r=rnd.uniform(2.3, 2.7) * S, mat=('leaf', 'leafDark')[k % 2], z=PL.p(0, 0, Z0).z)
for x in (-2.2, 2.2):
    for y in (-13.0, -18.5):
        K.lamp(x, y, h=4.0, role='iron')
SPOTS = [(-0.8, -11.0, Z0), (1.0, -15.5, Z0), (-5.5, -10.5, Z0), (5.5, -12.0, Z0), (-8.0, -14.0, Z0), (14.0, -7.0, Z0), (20.5, -6.5, Z0),
         (9.5, -17.0, Z0)]
K.people(SPOTS, PL.people_scale(), seed=885)
K.build({'rubble': M['cvRubble'], 'dress': M['cvDress'], 'ashlar': M['cvAshlar'], 'plaster': M['cvPlaster'], 'slate': M['cvSlate'], 'spire': M['cvSpire'],
         'tablet': M['cvTablet'], 'letters': M['cvLetters'], 'dark': M['shadow'], 'door': M['door'], 'glass': M['window'], 'gold': M['gold'],
         'iron': M['iron'], 'lampGlass': M['glass']})

# turned so the westwork's front and the abbey's face look towards the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('corvey')

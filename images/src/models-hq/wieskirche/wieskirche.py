# The Wieskirche in the high-quality look (hq.py, parts.py), laid out in metres, drawn a little smaller and
# closer together than it is. The white rococo pilgrimage church alone in its meadow: the oval nave with
# its pale yellow pilasters, tall round-headed windows and the little windows over them, its cornice,
# the steep oval roof with its little dormers and its lantern with an onion cap; the curved front
# with its portal, paired pilasters, window and swung gable; the long choir with its pilasters,
# windows and hipped roof; the slender bell tower beside it, its belfry openings, clock and cornice,
# the octagon and the copper onion cap; the priests' house across the east end, three storeys of
# framed windows under a hipped roof. The forecourt and the gravel path, the meadow with its
# flowers, firs and trees, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P wieskirche.py -- wieskirche-1024.png 1024 wieskirche.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05, origin=(1.0, 14.0))
S = PL.S
M['wkWhite'] = cavity(material('wkWhite', '#f3f0e8', 0.75, vary='#ebe7dd', vary_scale=14, bump=0.05, bump_scale=200), 0.03, 0.4)
M['wkTrim'] = cavity(material('wkTrim', '#eadba8', 0.7, vary='#e2d29d', vary_scale=14, bump=0.05, bump_scale=200), 0.03, 0.45)
M['wkRoof'] = cavity(material('wkRoof', '#7d5f4c', 0.65, vary='#755946', vary_scale=24, bump=0.15, bump_scale=300), 0.02, 0.5)
M['wkCopper'] = material('wkCopper', '#5f8f7a', 0.45, vary='#6a9a84', vary_scale=20, bump=0.1, bump_scale=200)
M['wkMeadow'] = material('wkMeadow', '#79a84d', 0.9, vary='#8cb65a', vary_scale=10, bump=0.4, bump_scale=300)
M['wkPave'] = material('wkPave', '#d6ccb9', 0.85, vary='#cbc0ab', vary_scale=30, bump=0.2, bump_scale=300)
M['wkFir'] = material('wkFir', '#2f5a35', 0.85, vary='#3a6740', vary_scale=14, bump=0.3, bump_scale=150)
M['wkFlower'] = material('wkFlower', '#f2e27a', 0.7, vary='#f6f2e4', vary_scale=40)
Z0 = 0.05
NC, NA, NB = (0.0, 4.0), 10.5, 13.0                   # the oval nave: its centre and half axes
TX, TY = 9.25, 25.75                                  # the bell tower


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if -15.5 < my < -10.0 and abs(mx) < 7.0:
        return 1
    if my < -15.0 and abs(mx) < 1.6:
        return 2
    return 0


land = ground_tile(lambda x, y: Z0 * S, [M['wkMeadow'], M['wkPave'], M['gravel']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def on_oval(t, grow=0.0):
    """A point on the nave's wall at angle t, and its outward normal."""
    nx, ny = math.cos(t) / NA, math.sin(t) / NB
    d = math.hypot(nx, ny)
    return NC[0] + (NA + grow) * math.cos(t), NC[1] + (NB + grow) * math.sin(t), nx / d, ny / d


def pilaster(x, y, nx, ny, z0, z1, w=0.9):
    K.relief('trim', x, y, nx, ny, -0.2, 0.3, [(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)])
    K.relief('trim', x, y, nx, ny, -0.2, 0.45, [(-w / 2 - 0.15, z1 - 0.5), (w / 2 + 0.15, z1 - 0.5), (w / 2 + 0.15, z1), (-w / 2 - 0.15, z1)])


def onion(name, x, y, z, r, h):
    lathe(name, M['wkCopper'], [(a * S, b * S) for a, b in ((0.0, 0.0), (r * 0.8, 0.0), (r, h * 0.18), (r * 0.95, h * 0.34), (r * 0.55, h * 0.55),
                                                         (r * 0.22, h * 0.68), (r * 0.3, h * 0.78), (r * 0.12, h * 0.88), (0.0, h))], PL.p(x, y, z), segs=24)
    K.blob('trim', x, y, z + h + 0.2, r * 0.12)


# ------------------------------------------------------------------ the oval nave and its roof
OVAL = [on_oval(2 * math.pi * k / 72)[:2] for k in range(72)]
K.solid('white', OVAL, -0.3, 12.5)
K.band('trim', OVAL, -0.3, 0.8, 0.15)
K.cornice('trim', OVAL, 12.5, out=0.6, h=0.8)
for k in range(16):
    t = 2 * math.pi * k / 16
    x, y, nx, ny = on_oval(t)
    pilaster(x, y, nx, ny, 0.8, 12.0)
    tw = t + math.pi / 16
    deg = math.degrees(tw) % 360.0
    if 60.0 < deg < 120.0 or 245.0 < deg < 295.0:
        continue
    x, y, nx, ny = on_oval(tw)
    K.window(x, y, 2.6, 1.6, 5.4, nx, ny, 'round', frame='trim', glass='glass', sill=False, depth=0.3)
    K.window(x, y, 9.4, 1.3, 1.5, nx, ny, 'round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
r0 = NB + 0.9
lathe('naveRoof', M['wkRoof'], [(a * S, b * S) for a, b in ((0.0, 0.0), (r0, 0.0), (r0 * 0.95, 1.4), (r0 * 0.8, 4.4), (r0 * 0.58, 6.9), (r0 * 0.3, 8.5),
                                                          (0.0, 8.9))], PL.p(*NC, 12.9), segs=72, sx=(NA + 0.9) / r0)
for k in range(12):                                                              # little dormers round the roof
    t = 2 * math.pi * (k + 0.5) / 12
    deg = math.degrees(t) % 360.0
    if 60.0 < deg < 120.0 or 250.0 < deg < 290.0:
        continue
    x, y, nx, ny = on_oval(t)
    K.dormer(NC[0] + (x - NC[0]) * 0.86, NC[1] + (y - NC[1]) * 0.86, 15.4, 1.1, 1.3, nx, ny, wall='white', roof='roof', glass='glass', out=1.3)
cylinder('lantern', M['wkWhite'], 1.25 * S, 2.6 * S, PL.p(*NC, 21.2), segs=8)
cylinder('lanternCornice', M['wkTrim'], 1.45 * S, 0.35 * S, PL.p(*NC, 23.8), segs=8)
onion('lanternCap', NC[0], NC[1], 24.1, 1.4, 3.0)

# ------------------------------------------------------------------ the curved front
FRONT = [(x, -10.0 - 1.5 * (1.0 - (x / 6.0) ** 2)) for x in (-6.0 + k for k in range(13))]
PORCH = FRONT + [(6.0, -6.0), (-6.0, -6.0)]
K.solid('white', PORCH, -0.3, 13.2)
K.band('trim', PORCH, -0.3, 0.8, 0.15)
K.cornice('trim', PORCH, 12.8, out=0.5, h=0.7)
K.relief('white', 0.0, -11.5, 0.0, -1.0, -1.6, 0.3, [(-3.8, 13.2), (3.8, 13.2), (3.6, 14.2), (2.6, 14.7), (2.0, 15.9), (1.0, 16.8), (0.0, 17.1),
                                                    (-1.0, 16.8), (-2.0, 15.9), (-2.6, 14.7), (-3.6, 14.2)])
K.relief('trim', 0.0, -11.5, 0.0, -1.0, -1.6, 0.45, [(-3.9, 13.1), (3.9, 13.1), (3.9, 13.4), (-3.9, 13.4)])
K.blob('trim', 0.0, -11.7, 17.4, 0.4)
K.window(0.0, -11.8, 14.3, 1.1, 1.3, 0.0, -1.0, 'round', frame='trim', glass='glass', sill=False, bars=False, depth=0.4)
K.prism_y('roof', -10.4, -6.0, [(-6.4, 12.9), (6.4, 12.9), (0.0, 16.4)])
K.portal(0.0, -11.5, 0.3, 2.4, 4.6, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='white', door='door')
K.window(0.0, -11.5, 7.4, 1.7, 3.2, 0.0, -1.0, 'round', frame='trim', glass='glass', sill=False, hood='cornice', depth=0.3)
for x in (-5.0, -3.2, -2.0, 2.0, 3.2, 5.0):
    y = -10.0 - 1.5 * (1.0 - (x / 6.0) ** 2)
    d = math.hypot(x / 12.0, 1.0)
    pilaster(x, y, (x / 12.0) / d, -1.0 / d, 0.8, 12.6, 0.8)
for x in (-4.1, 4.1):
    y = -10.0 - 1.5 * (1.0 - (x / 6.0) ** 2)
    d = math.hypot(x / 12.0, 1.0)
    K.window(x, y, 3.2, 1.0, 3.2, (x / 12.0) / d, -1.0 / d, 'round', frame='trim', glass='glass', sill=False, depth=0.3)
    K.window(x, y, 8.6, 0.9, 1.0, (x / 12.0) / d, -1.0 / d, 'round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)

# ------------------------------------------------------------------ the choir
CHOIR = [(-5.5, 15.0), (5.5, 15.0), (5.5, 29.5), (4.0, 31.0), (-4.0, 31.0), (-5.5, 29.5)]
K.solid('white', CHOIR, -0.3, 12.0)
K.band('trim', CHOIR, -0.3, 0.8, 0.15)
K.cornice('trim', CHOIR, 12.0, out=0.5, h=0.7)
K.hip('roof', -5.5, 15.0, 5.5, 31.0, 12.4, 4.6, over=0.5)
for y in (18.5, 22.0, 25.5, 29.0):
    pilaster(-5.5, y, -1.0, 0.0, 0.8, 11.6)
for y in (20.25, 23.75, 27.25):
    K.window(-5.5, y, 2.8, 1.4, 4.8, -1.0, 0.0, 'round', frame='trim', glass='glass', sill=False, depth=0.3)
    K.window(-5.5, y, 8.9, 1.1, 1.3, -1.0, 0.0, 'round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)

# ------------------------------------------------------------------ the bell tower
x0, y0, x1, y1 = TX - 1.9, TY - 1.9, TX + 1.9, TY + 1.9
K.box('white', x0, y0, x1, y1, -0.3, 24.0)
K.band('trim', rect(x0, y0, x1, y1), -0.3, 0.8, 0.15)
for z in (12.0, 18.0):
    K.string_course('trim', rect(x0, y0, x1, y1), z, out=0.2, h=0.35)
K.cornice('trim', rect(x0, y0, x1, y1), 24.0, out=0.45, h=0.6)
for x, y in rect(x0, y0, x1, y1):
    K.box('trim', x - 0.3, y - 0.3, x + 0.3, y + 0.3, 0.8, 24.0)
for x, y, nx, ny in ((TX, y0, 0.0, -1.0), (x0, TY, -1.0, 0.0), (x1, TY, 1.0, 0.0)):
    K.window(x, y, 19.0, 1.3, 3.4, nx, ny, 'round', frame='trim', glass='shade', sill=False, bars=False, depth=0.3)
    K.window(x, y, 13.4, 0.6, 1.4, nx, ny, 'round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
    K.opening('trim', x, y, 15.6, 1.6, 1.6, nx, ny, 'round', 0.32)
    K.opening('white', x, y, 15.75, 1.3, 1.3, nx, ny, 'round', 0.38)
    K.opening('door', x, y, 16.35, 0.12, 0.5, nx, ny, 'rect', 0.44)
cylinder('octagon', M['wkWhite'], 1.6 * S, 3.0 * S, PL.p(TX, TY, 24.6), segs=8)
cylinder('octagonCornice', M['wkTrim'], 1.8 * S, 0.35 * S, PL.p(TX, TY, 27.6), segs=8)
onion('towerCap', TX, TY, 27.95, 1.9, 5.0)

# ------------------------------------------------------------------ the priests' house across the east end
PH = (-11.0, 31.5, 12.0, 38.5)
K.box('white', PH[0], PH[1], PH[2], PH[3], -0.3, 11.0)
K.band('trim', rect(*PH), -0.3, 0.8, 0.15)
K.cornice('trim', rect(*PH), 11.0, out=0.45, h=0.6)
for x in (PH[0] + 0.25, PH[2] - 0.25):
    K.box('trim', x - 0.3, PH[1] - 0.3, x + 0.3, PH[1] + 0.3, 0.8, 11.0)
for k in range(7):
    x = PH[0] + 1.6 + 2.6 * k
    if x > -6.5:
        continue
    for z in (1.6, 5.0, 8.3):
        K.window(x, PH[1], z, 1.0, 1.7, 0.0, -1.0, frame='trim', glass='glass', depth=0.25)
for y in (33.5, 36.5):
    for z in (1.6, 5.0, 8.3):
        K.window(PH[0], y, z, 1.0, 1.7, -1.0, 0.0, frame='trim', glass='glass', depth=0.25)
K.hip('roof', *PH, 11.4, 4.2, over=0.5)
for x in (-7.0, 6.5):
    K.chimney(x, 35.0, 13.0, 3.0, w=0.7, role='white', cap='trim')

# ------------------------------------------------------------------ the meadow: firs, trees, flowers, people
def fir(name, x, y, h, r):
    cylinder(name + 'Trunk', M['trunk'], 0.25 * S, h * 0.3 * S, PL.p(x, y, Z0), segs=8)
    for k in range(3):
        rr = r * (1.0 - 0.27 * k)
        lathe(f'{name}{k}', M['wkFir'], [(a * S, b * S) for a, b in ((0.0, 0.0), (rr, 0.0), (rr * 0.25, h * 0.42), (0.0, h * 0.46))],
              PL.p(x, y, h * (0.18 + 0.22 * k)), segs=10)


for k, (x, y, h, r) in enumerate(((-17.0, 27.0, 11.0, 2.6), (-19.5, 20.0, 9.0, 2.2), (17.5, 8.0, 10.0, 2.4), (19.0, 15.0, 8.5, 2.1), (15.0, 30.0, 9.5, 2.3))):
    fir(f'fir{k}', x, y, h, r)
for k, (x, y) in enumerate(((-17.5, -2.0), (15.0, -7.0))):
    tree(f'lime{k}', *PL.xy(x, y), h=7.5 * S, r=2.6 * S, mat='leaf' if k else 'leafDark', z=PL.p(0, 0, Z0).z)
rnd = random.Random(1754)
for k in range(140):
    a, rr = rnd.uniform(0.0, 2 * math.pi), rnd.uniform(14.0, 27.0)
    x, y = PL.ox + rr * math.cos(a), PL.oy + rr * math.sin(a)
    if abs(x) < 13.0 and -17.0 < y < 40.0:
        continue
    K.blob('flower', x, y, Z0 + 0.1, 0.22, 0.6)
SPOTS = [(-1.2, -13.0, Z0), (1.8, -14.6, Z0), (-4.6, -12.0, Z0), (0.4, -19.0, Z0), (-12.0, 6.0, Z0), (6.5, -11.4, Z0)]
K.people(SPOTS, PL.people_scale(), seed=1754)
K.build({'white': M['wkWhite'], 'trim': M['wkTrim'], 'roof': M['wkRoof'], 'shade': M['shadow'], 'door': M['door'], 'glass': M['glass'],
         'flower': M['wkFlower']})

# turned so the curved front and the nave's west side face the camera, the tower showing beyond the choir
R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('wieskirche')

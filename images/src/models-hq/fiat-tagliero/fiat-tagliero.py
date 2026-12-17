# The Fiat Tagliero service station in Asmara in the high-quality look (hq.py, parts.py), laid out in
# metres: Giuseppe Pettazzi's Futurist filling station of 1938, built like an aeroplane: the rounded
# white office with its glazed band, its two concrete wings cantilevered 15 metres either side without a
# support, thick at the root and thin at the tip; the tower rising over the middle like a cockpit, with
# its fins, its band of windows and its vertical sign; the pumps under the wings, the paved
# forecourt, the road with a car of the day, palms and people.
# Run: blender -b --factory-startup -P fiat-tagliero.py -- fiat-tagliero-1024.png 1024 fiat-tagliero.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(450)
PL = Plan(0.068, origin=(0.0, -2.0))
S = PL.S
M['ftWhite'] = cavity(material('ftWhite', '#f2efe8', 0.75, vary='#eae6dd', vary_scale=12, bump=0.04, bump_scale=220), 0.02, 0.45)
M['ftGrey'] = cavity(material('ftGrey', '#a9adaf', 0.7, vary='#a0a4a6', vary_scale=12), 0.02, 0.45)
M['ftRed'] = material('ftRed', '#b8322a', 0.55)
M['ftPave'] = cavity(ashlar('ftPave', '#d8d0c0', '#c1b9a8', '#cfc7b6', 1.0, 1.0, S), 0.02, 0.45)
M['ftRoad'] = material('ftRoad', '#4b4a48', 0.85, vary='#434240', vary_scale=40, bump=0.08, bump_scale=300)
M['ftLine'] = material('ftLine', '#ece8dc', 0.7)
M['ftCar'] = material('ftCar', '#6b1f24', 0.35)
M['ftTyre'] = material('ftTyre', '#1e1e1e', 0.8)
M['ftGlobe'] = material('ftGlobe', '#f6f1e2', 0.3)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def stadium(x0, x1, y0, y1, n=12):
    """A rectangle x0..x1, y0..y1 with a half circle on its front (the -y side), anticlockwise."""
    r, cx = (x1 - x0) / 2, (x0 + x1) / 2
    front = [(cx + r * math.cos(math.pi + math.pi * k / n), y0 + r * math.sin(math.pi + math.pi * k / n)) for k in range(n + 1)]
    return front + [(x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the office, its glazed band and roof slab
BODY = stadium(-4.5, 4.5, -2.0, 4.5)
K.solid('white', BODY, -0.2, 4.8)
K.band('grey', BODY, -0.2, 0.5, 0.15)
for k in range(12):
    (xa, ya), (xb, yb) = BODY[k], BODY[k + 1]
    length = math.hypot(xb - xa, yb - ya)
    K.opening('glass', (xa + xb) / 2, (ya + yb) / 2, 1.0, length * 0.86, 2.6, (yb - ya) / length, (xa - xb) / length, 'rect', 0.3)
K.solid('white', offset_outline(BODY, 0.35), 4.8, 5.3)
K.opening('door', 4.5, 2.5, 0.0, 1.6, 2.6, 1.0, 0.0, 'rect', 0.3)
K.opening('door', -4.5, 2.5, 0.0, 1.6, 2.6, -1.0, 0.0, 'rect', 0.3)


# ------------------------------------------------------------------ the two cantilevered wings
def wing(side):
    """A wing on one side (-1 west, 1 east): its outline from the root at the office to the rounded tip,
    its top falling from 5.3 to 5.2 m and its underside rising from 4.6 to 4.95 m."""
    plan = [(4.2, -3.6), (11.0, -2.6), (17.5, -1.2), (19.2, -0.4), (19.6, 0.4), (19.1, 1.2), (17.5, 1.8), (11.0, 3.2), (4.2, 4.6)]
    if side < 0:
        plan = [(-x, y) for x, y in reversed(plan)]
    bm = K.bm('white')
    t = [(abs(x) - 4.2) / 15.4 for x, y in plan]
    add_prism(bm, [bm.verts.new(PL.p(x, y, 4.6 + 0.35 * f)) for (x, y), f in zip(plan, t)], [bm.verts.new(PL.p(x, y, 5.3 - 0.1 * f)) for (x, y), f in zip(plan, t)])


wing(1)
wing(-1)
for side in (-1, 1):                                                                            # a grey edge band along each wing's leading edge
    K.turned_box('grey', side * 10.85, -2.45, 13.4, 0.25, 4.85, 5.2, side * math.atan2(2.4, 13.3))

# ------------------------------------------------------------------ the tower: cockpit and tail over the middle
TOWER = stadium(-2.2, 2.2, 0.0, 4.0, 10)
K.solid('white', TOWER, 5.3, 14.6)
K.band('grey', TOWER, 12.4, 12.7, 0.1)
for k in range(10):
    (xa, ya), (xb, yb) = TOWER[k], TOWER[k + 1]
    length = math.hypot(xb - xa, yb - ya)
    K.opening('glass', (xa + xb) / 2, (ya + yb) / 2, 13.0, length * 0.8, 1.2, (yb - ya) / length, (xa - xb) / length, 'rect', 0.3)
K.solid('white', offset_outline(TOWER, 0.3), 14.6, 15.0)
for x in (-1.3, 1.3):                                                                           # the fins on its front
    K.box('white', x - 0.15, -2.9, x + 0.15, -1.0, 5.3, 12.2)
K.box('white', -0.55, -2.6, 0.55, -1.6, 5.3, 12.2)                                              # the vertical sign
K.opening('red', 0.0, -2.6, 6.0, 0.8, 5.8, 0.0, -1.0, 'rect', 0.2)
for k in range(4):
    K.opening('white', 0.0, -2.6, 6.6 + 1.35 * k, 0.5, 0.8, 0.0, -1.0, 'rect', 0.25)

# ------------------------------------------------------------------ the pumps under the wings
for x in (-13.0, -8.5, 8.5, 13.0):
    K.box('white', x - 0.35, -1.25, x + 0.35, -0.75, 0.0, 1.8)
    K.box('red', x - 0.38, -1.28, x + 0.38, -0.72, 1.3, 1.8)
    K.box('grey', x - 0.6, -1.6, x + 0.6, -0.4, 0.0, 0.15)
    K.blob('globe', x, -1.0, 2.1, 0.28, 1.1)

# ------------------------------------------------------------------ the forecourt, the road, a car, palms and people
slab('forecourt', M['ftPave'], [PL.xy(x, y) for x, y in ((-40.0, -9.0), (40.0, -9.0), (40.0, 9.0), (-40.0, 9.0))], G - 0.003, G + 0.0015, margin=0.02)
slab('road', M['ftRoad'], [PL.xy(x, y) for x, y in ((-40.0, -40.0), (40.0, -40.0), (40.0, -9.2), (-40.0, -9.2))], G - 0.003, G + 0.001, margin=0.02)
for k in range(-6, 7):
    x = 4.0 * k
    if PL.r(abs(x) + 1.2, -15.2) > PL.reach - 1.0:
        continue
    slab(f'dash{k}', M['ftLine'], [PL.xy(x + dx, y) for dx, y in ((-1.2, -15.2), (1.2, -15.2), (1.2, -14.9), (-1.2, -14.9))], G - 0.002, G + 0.0016, margin=0.03)
CX, CY = -6.5, -5.0                                                                             # a car of the day at the pumps
K.box('car', CX - 2.0, CY - 0.8, CX + 2.0, CY + 0.8, 0.35, 1.05)
K.box('car', CX - 1.1, CY - 0.75, CX + 0.9, CY + 0.75, 1.05, 1.65)
K.box('glass', CX - 1.0, CY - 0.78, CX + 0.8, CY + 0.78, 1.12, 1.55)
for wx in (CX - 1.35, CX + 1.35):
    for wy in (CY - 0.75, CY + 0.75):
        K.box('tyre', wx - 0.35, wy - 0.12, wx + 0.35, wy + 0.12, 0.0, 0.7)
for x, y in ((-14.0, 8.5), (-9.0, 11.0), (10.0, 11.0), (15.0, 8.0)):
    if PL.r(x, y) + 2.5 < PL.reach - 0.3:
        K.palm(x, y, rng.uniform(8.5, 10.0), name=f'palm{x:.0f}')
K.people([(rng.uniform(-3.0, 3.0), rng.uniform(-7.5, -5.0)) for _ in range(3)] + [(11.0, -2.0), (-4.2, -4.0), (rng.uniform(-12.0, 12.0), -11.0)], PL.people_scale(), seed=450)

K.build({'white': M['ftWhite'], 'grey': M['ftGrey'], 'red': M['ftRed'], 'glass': M['window'], 'door': M['door'], 'globe': M['ftGlobe'], 'car': M['ftCar'],
         'tyre': M['ftTyre'], 'palm': M['leaf'], 'dark': M['shadow'], 'shade': M['shadow']})

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('fiat-tagliero')

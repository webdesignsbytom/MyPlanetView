# The Royal Palaces of Abomey, Benin, in the high-quality look (hq.py, parts.py), laid out in metres: a
# palace hall of the kings of Dahomey standing for the site. The long hall of red earth under its great
# thatched roof coming down low over the veranda's posts, its front set with a row of painted bas-relief
# panels in their niches; a round royal tomb hut under a cone of thatch beside it; the courtyard of beaten
# red earth, the high earthen wall of the palace enclosure round it, laid in layers, with more bas-relief panels
# set in its front either side of its thatched gate; shade trees, people.
# The bas-reliefs are drawn as coloured emblems in their panels, not copied.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P abomey.py -- abomey-1024.png 1024 abomey.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5509)
PL = Plan(0.068, origin=(0.0, 2.0))
S = PL.S
M['abEarth'] = cavity(material('abEarth', '#a5582f', 0.92, vary='#94502b', vary_scale=8, bump=0.35, bump_scale=140), 0.02, 0.5)
M['abWall'] = cavity(banded(material('abWall', '#b5683b', 0.92, vary='#a45e35', vary_scale=8, bump=0.35, bump_scale=140), 'Z', 0.314 / (0.55 * S), strength=0.25), 0.03, 0.45)
M['abThatch'] = cavity(banded(material('abThatch', '#a88d5a', 0.95, vary='#987e4e', vary_scale=10, bump=0.6, bump_scale=120), 'Z', 0.314 / (0.22 * S), strength=0.3), 0.02, 0.5)
M['abYard'] = material('abYard', '#b97a4f', 0.93, vary='#ab6e46', vary_scale=16, bump=0.45, bump_scale=320)
M['abGrass'] = material('abGrass', '#8a9a4c', 0.92, vary='#7d8d45', vary_scale=8, bump=0.4, bump_scale=240)
M['abWood'] = material('abWood', '#5e4430', 0.85)
M['abLeaf'] = material('abLeaf', '#4f7f34', 0.85, vary='#46722e', vary_scale=10, bump=0.3, bump_scale=90)
PAINT = [material(f'abPaint{k}', c, 0.7) for k, c in enumerate(('#c23b2a', '#e8c13a', '#2f5d9b', '#f1ece2', '#2b2623'))]
Z0 = 0.05
EX0, EX1, EY0, EY1 = -19.0, 19.0, -15.0, 15.0        # the enclosure wall


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    return 1 if (EX0 < mx < EX1 and EY0 < my < EY1) else 0


land = ground_tile(lambda x, y: Z0 * S, [M['abGrass'], M['abYard']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the hall: its earthen walls, the veranda's posts, the great thatched roof
HX0, HX1, HY0, HY1 = -11.0, 11.0, 0.0, 7.0
ZW = Z0 + 2.8
K.box('wall', HX0, HY0, HX1, HY1, Z0 - 0.3, ZW)
K.box('earth', HX0 - 0.1, HY0 - 0.1, HX1 + 0.1, HY1 + 0.1, Z0 - 0.3, Z0 + 0.5)
K.hip('thatch', HX0 - 1.2, HY0 - 3.0, HX1 + 1.2, HY1 + 1.2, ZW, 6.0, over=0.0)
for x in [HX0 - 0.6 + k * (HX1 - HX0 + 1.2) / 11 for k in range(12)]:
    cylinder(f'post{x:.1f}', M['abWood'], 0.14 * S, (ZW - Z0 - 0.4) * S, PL.p(x, HY0 - 2.6, Z0), segs=8)
K.box('earth', HX0 - 1.0, HY0 - 2.9, HX1 + 1.0, HY0, Z0 - 0.3, Z0 + 0.25)                 # the veranda's raised floor
for k in range(10):                                    # the bas-relief panels in their niches along the front
    x = HX0 + 1.4 + k * (HX1 - HX0 - 2.8) / 9
    K.box('shade', x - 0.62, HY0 - 0.06, x + 0.62, HY0, Z0 + 0.9, Z0 + 2.2)
    K.box('earth', x - 0.55, HY0 - 0.1, x + 0.55, HY0 - 0.04, Z0 + 0.97, Z0 + 2.13)
    K.box(f'abPaint{k % 5}', x - 0.35, HY0 - 0.2, x + 0.2, HY0 - 0.08, Z0 + 1.25, Z0 + 1.6)
    K.box(f'abPaint{(k * 2 + 1) % 5}', x - 0.05, HY0 - 0.22, x + 0.35, HY0 - 0.08, Z0 + 1.55, Z0 + 1.95)
    K.box(f'abPaint{(k + 3) % 5}', x - 0.3, HY0 - 0.18, x + 0.3, HY0 - 0.08, Z0 + 1.08, Z0 + 1.2)
K.opening('door', -2.0, HY0, Z0, 1.2, 2.0, 0.0, -1.0, 'rect', 0.3)
K.opening('door', 3.5, HY0, Z0, 1.2, 2.0, 0.0, -1.0, 'rect', 0.3)

# ------------------------------------------------------------------ the round tomb hut and its cone of thatch
TX, TY = 13.0, -6.0
lathe('tombWall', M['abWall'], [(3.0 * S, 0.0), (3.0 * S, 2.8 * S), (0.0, 2.8 * S)], PL.p(TX, TY, Z0 - 0.3), segs=32)
lathe('tombRoof', M['abThatch'], [(3.9 * S, 0.0), (3.4 * S, 0.5 * S), (0.0, 5.0 * S)], PL.p(TX, TY, Z0 + 2.3), segs=32, smooth=True)
K.opening('door', TX - 3.0 * math.cos(math.radians(30)), TY - 3.0 * math.sin(math.radians(30)), Z0, 0.9, 1.6, -math.cos(math.radians(30)), -math.sin(math.radians(30)), 'rect', 0.3)

# ------------------------------------------------------------------ the enclosure's high earthen wall and its gate, shade trees, people
OUTL = [(EX0, EY0), (EX1, EY0), (EX1, EY1), (EX0, EY1)]
for (x0, y0), (x1, y1) in zip(OUTL, OUTL[1:] + OUTL[:1]):
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(L / 1.5))
    a = math.atan2(y1 - y0, x1 - x0)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        if math.hypot(x - PL.ox, y - PL.oy) > 20.3 or (abs(y - EY0) < 0.1 and abs(x + 4.0) < 1.6):
            continue
        K.turned_box('wall', x, y, L / n + 0.02, 0.8, Z0 - 0.3, Z0 + 4.0, a)
        K.turned_box('earth', x, y, L / n + 0.02, 1.0, Z0 + 4.0, Z0 + 4.25, a)
for k in range(14):                                    # bas-relief panels set in the enclosure's front, either side of the gate
    x = EX0 + 2.0 + k * (EX1 - EX0 - 4.0) / 13
    if abs(x + 4.0) < 3.0 or math.hypot(x - PL.ox, EY0 - PL.oy) > 18.6:
        continue
    yf = EY0 - 0.4
    K.box('shade', x - 0.66, yf - 0.06, x + 0.66, yf + 0.02, Z0 + 1.5, Z0 + 2.9)
    K.box('earth', x - 0.58, yf - 0.1, x + 0.58, yf - 0.04, Z0 + 1.58, Z0 + 2.82)
    K.box(f'abPaint{k % 5}', x - 0.4, yf - 0.24, x + 0.15, yf - 0.1, Z0 + 1.9, Z0 + 2.3)
    K.box(f'abPaint{(k * 2 + 1) % 5}', x - 0.05, yf - 0.26, x + 0.38, yf - 0.1, Z0 + 2.2, Z0 + 2.6)
    K.box(f'abPaint{(k + 3) % 5}', x - 0.34, yf - 0.2, x + 0.34, yf - 0.1, Z0 + 1.7, Z0 + 1.82)
for side in (-1, 1):
    K.box('wall', -4.0 + side * 1.6 - 0.5, EY0 - 0.7, -4.0 + side * 1.6 + 0.5, EY0 + 0.7, Z0 - 0.3, Z0 + 4.8)
K.hip('thatch', -6.4, EY0 - 1.4, -1.6, EY0 + 1.4, Z0 + 4.8, 1.6, over=0.0)
for k, (x, y) in enumerate(((-14.4, -8.6), (-14.5, 10.5), (6.0, 12.0))):
    p = PL.p(x, y, Z0)
    tree(f'shade{k}', p.x, p.y, h=0.55, r=0.24, z=p.z, mat='abLeaf')
K.people([(-4.0, -6.5, Z0), (-1.0, -4.5, Z0), (2.5, -5.5, Z0), (8.0, -8.0, Z0), (-4.0, -17.0, Z0)], PL.people_scale() * 0.85, seed=5509)
K.build({'wall': M['abWall'], 'earth': M['abEarth'], 'thatch': M['abThatch'], 'door': M['door'], 'shade': M['shadow'], 'glass': M['shadow'],
         'trim': M['abEarth'], **{f'abPaint{k}': PAINT[k] for k in range(5)}})

# turned so the hall's front and its panels face the camera
R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('abomey')

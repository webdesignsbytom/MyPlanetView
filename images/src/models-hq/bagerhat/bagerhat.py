# The Sixty Dome Mosque of Bagerhat in the high-quality look (hq.py, parts.py), laid out in metres: Khan
# Jahan's great mosque of the fifteenth century, 49 by 33 metres of red brick. Its roof of seventy-seven bays,
# eleven across and seven deep: low domes over seventy of them and, down the middle, the seven curved hut
# roofs of Bengal over the nave; the walls' cornice curving down to the corners as a thatched roof's eave
# does; the round corner towers with their bands, cornices and little domes; the eleven pointed doorways of
# its front, the middle one the largest, and seven down each side, each in its framed panel; the brick path
# up to it, the lawn, a tank before it with its stepped landing, coconut palms and people.
# Run: blender -b --factory-startup -P bagerhat.py -- bagerhat-1024.png 1024 bagerhat.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(1459)
PL = Plan(0.041, origin=(0.0, 0.0))
S = PL.S
M['bgBrick'] = cavity(masonry('bgBrick', '#b5583a', '#9a8a7c', scale=260, rough=0.85, vary='#a24c32'), 0.03, 0.45)
M['bgBrickDark'] = cavity(masonry('bgBrickDark', '#97462e', '#857568', scale=260, rough=0.85, vary='#8a3e28'), 0.03, 0.45)
M['bgDome'] = cavity(material('bgDome', '#a9533a', 0.85, vary='#7d4a3a', vary_scale=8, bump=0.3, bump_scale=200), 0.03, 0.45)
M['bgRoof'] = material('bgRoof', '#a8826a', 0.9, vary='#94735d', vary_scale=10, bump=0.2, bump_scale=200)
M['bgPalm'] = material('bgPalm', '#3f7d34', 0.75, vary='#356d2b', vary_scale=14, bump=0.3, bump_scale=120)
M['bgPath'] = masonry('bgPath', '#b86a4c', '#9d8f80', scale=120, rough=0.9, vary='#a85f43')
BEFORE = set(bpy.data.objects)
K = Kit(PL)

MX, MY = 0.0, 2.5                                                                                  # the mosque's middle
HX, HY = 24.4, 16.45                                                                               # its half length and half depth
WT = 2.4                                                                                           # its walls' thickness
ZW = 7.6                                                                                           # the cornice's height in the middle of a side
ZR = ZW - 1.15                                                                                     # the flat roof's top
NXB, NYB = 11, 7                                                                                   # the bays


def cornice_top(u, half):
    """The wall's top along a side, curving down towards the corners as Bengal's eaves do."""
    return ZW - 0.9 * (u / half) ** 2


# ------------------------------------------------------------------ the walls with their curved cornice, the flat roof
CURVE = [k / 24 * 2 - 1 for k in range(25)]
for ny in (-1.0, 1.0):                                                                             # the long walls, front and back
    y0, y1 = sorted((MY + ny * HY, MY + ny * (HY - WT)))
    K.prism_y('brick', y0, y1, [(MX - HX, -0.2)] + [(MX + c * HX, cornice_top(c * HX, HX)) for c in CURVE] + [(MX + HX, -0.2)])
    K.prism_y('brickDark', y0 - 0.25, y1 + 0.25, [(MX + c * HX * 1.01, cornice_top(c * HX, HX) - 0.45) for c in CURVE] +
              [(MX + c * HX * 1.01, cornice_top(c * HX, HX) - 0.9) for c in reversed(CURVE)])
for nx in (-1.0, 1.0):                                                                             # the short walls, between them
    x0, x1 = sorted((MX + nx * HX, MX + nx * (HX - WT)))
    inner = HY - WT - 0.02
    K.prism_x('brick', x0, x1, [(MY - inner, -0.2)] + [(MY + c * inner, cornice_top(c * inner, HY)) for c in CURVE] + [(MY + inner, -0.2)])
    K.prism_x('brickDark', x0 - 0.25, x1 + 0.25, [(MY + c * inner, cornice_top(c * inner, HY) - 0.45) for c in CURVE] +
              [(MY + c * inner, cornice_top(c * inner, HY) - 0.9) for c in reversed(CURVE)])
K.box('roof', MX - HX + WT - 0.05, MY - HY + WT - 0.05, MX + HX - WT + 0.05, MY + HY - WT + 0.05, ZR - 0.6, ZR)

# ------------------------------------------------------------------ the doorways: eleven in front, seven down each side, each in its panel
BX = (2 * (HX - WT)) / NXB
BY = (2 * (HY - WT)) / NYB
for i in range(NXB):
    x = MX - HX + WT + BX * (i + 0.5)
    w, h = (2.3, 4.3) if i == NXB // 2 else (1.7, 3.4)
    K.opening('brickDark', x, MY - HY, 0.4, w + 1.3, h + 1.3, 0.0, -1.0, 'rect', 0.12)
    K.opening('dark', x, MY - HY, 0.7, w, h, 0.0, -1.0, 'pointed', 0.2)
for nx in (-1.0, 1.0):
    for j in range(NYB):
        y = MY - HY + WT + BY * (j + 0.5)
        K.opening('brickDark', MX + nx * HX, y, 0.4, 3.0, 4.7, nx, 0.0, 'rect', 0.12)
        K.opening('dark', MX + nx * HX, y, 0.7, 1.7, 3.4, nx, 0.0, 'pointed', 0.2)

# ------------------------------------------------------------------ the seventy domes and the seven hut roofs down the nave
for i in range(NXB):
    for j in range(NYB):
        x = MX - HX + WT + BX * (i + 0.5)
        y = MY - HY + WT + BY * (j + 0.5)
        if i == NXB // 2:
            K.box('brick', x - BX / 2 + 0.15, y - BY / 2 + 0.15, x + BX / 2 - 0.15, y + BY / 2 - 0.15, ZR - 0.05, ZR + 0.55)
            K.east_roof(f'chala{j}', M['bgDome'], x, y, ZR + 0.85, BX - 0.1, BY - 0.1, 0.9, 2.4, -0.25, rolls=False, curve=0.5, ridge_h=0.35, hips=False)
            continue
        prof = [(1.85, 0.0), (1.85, 0.32)] + [(1.75 * math.cos(a), 0.32 + 1.55 * math.sin(a)) for a in (math.pi / 2 * k / 10 for k in range(1, 10))] + \
               [(0.22, 1.9), (0.16, 2.2), (0.0, 2.25)]
        lathe(f'dome{i}{j}', M['bgDome'], [(r * S, z * S) for r, z in prof], PL.p(x, y, ZR - 0.05), segs=24, smooth=True)

# ------------------------------------------------------------------ the corner towers
TOWER = [(2.75, -0.2), (2.75, 0.7), (2.5, 0.9), (2.45, 3.4), (2.7, 3.5), (2.7, 3.9), (2.42, 4.0), (2.35, 6.4), (2.8, 6.6), (2.8, 7.4), (2.3, 7.6),
         (2.2, 9.3), (2.45, 9.4), (2.45, 9.8), (1.95, 9.85)] + [(1.95 * math.cos(a), 9.85 + 1.7 * math.sin(a)) for a in (math.pi / 2 * k / 8 for k in range(1, 8))] + \
        [(0.2, 11.6), (0.14, 12.1), (0.0, 12.2)]
for sx in (-1, 1):
    for sy in (-1, 1):
        lathe(f'tower{sx}{sy}', M['bgBrick'], [(r * S, z * S) for r, z in TOWER], PL.p(MX + sx * HX, MY + sy * HY, 0.0), segs=40, smooth=True)

# ------------------------------------------------------------------ the path, the tank and its landing, palms, people
slab('path', M['bgPath'], [PL.xy(x, y) for x, y in ((-2.2, -34.0), (2.2, -34.0), (2.2, MY - HY), (-2.2, MY - HY))], G - 0.003, G + 0.0008,
     margin=0.006, ground=False)
TX0, TY0, TX1, TY1 = -17.0, -29.0, -5.0, -20.0
slab('tank', M['water'], [PL.xy(x, y) for x, y in ((TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1))], G - 0.003, G + 0.0015, margin=0.006, ground=False)
for (x0, y0, x1, y1) in ((TX0 - 0.8, TY0 - 0.8, TX1 + 0.8, TY0), (TX0 - 0.8, TY1, TX1 + 0.8, TY1 + 0.8), (TX0 - 0.8, TY0, TX0, TY1), (TX1, TY0, TX1 + 0.8, TY1)):
    K.box('brickDark', x0, y0, x1, y1, -0.1, 0.5)
for j in range(4):                                                                                 # the stepped landing down into the water
    K.box('brick', -13.0, TY1 - (j + 1) * 0.7, -9.0, TY1 + 0.05 - j * 0.7, -0.1, 0.45 - j * 0.12)
for k, (x, y) in enumerate(((-30.0, -12.0), (-29.0, 2.0), (-27.0, 14.0), (-22.0, -27.0), (8.0, -30.0), (19.0, -24.0), (28.0, -10.0))):
    if PL.r(x, y) + 3.5 < PL.reach - 0.6:
        K.palm(x, y, rng.uniform(10.0, 13.0), name=f'palm{k}')
K.people([(rng.uniform(-1.8, 1.8), rng.uniform(-32.0, -16.0)) for _ in range(4)] + [(rng.uniform(-14.0, -6.0), rng.uniform(-19.0, -17.0)) for _ in range(2)],
         PL.people_scale(), seed=1459)

K.build({'brick': M['bgBrick'], 'brickDark': M['bgBrickDark'], 'roof': M['bgRoof'], 'dark': M['shadow'], 'palm': M['bgPalm']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('bagerhat')

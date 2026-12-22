# The Tomb of Cyrus, Pasargadae, Iran, in the high-quality look (hq.py, parts.py), laid out in metres
# (drawn much smaller, to fit): the tomb of Cyrus the Great alone on the plain of the Morghab, its six
# great stepped tiers of pale limestone blocks, the lowest the tallest; on top the little burial chamber
# of huge ashlar under its double cornice and steep gabled stone roof, the narrow low doorway in its
# gable end; round it the stumps and bases of the columns the later mosque and caravanserai took from
# the palaces, the worn flagstones and the gravel; the lone tall column of the palace standing on its
# dark stone base off to one side; the dry grass of Fars, a few shrubs, the path, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P pasargadae.py -- pasargadae-1024.png 1024 pasargadae.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(530)
PL = Plan(0.098, origin=(0.0, 1.0))
S = PL.S

M['paStone'] = cavity(ashlar('paStone', '#dcd3c0', '#cdc3ae', '#d3c9b4', 2.9, 0.55, S, rough=0.86), 0.03, 0.6)
M['paBlock'] = cavity(material('paBlock', '#d8cfbb', 0.85, vary='#cbc1ab', vary_scale=8, bump=0.4, bump_scale=120), 0.03, 0.5)
M['paDark'] = cavity(material('paDark', '#57524b', 0.7, vary='#4b4741', vary_scale=10, bump=0.3, bump_scale=140), 0.03, 0.5)
M['paFlag'] = ashlar('paFlag', '#cdc3ae', '#ada28c', '#c4b9a2', 1.6, 1.2, S)
M['paGravel'] = material('paGravel', '#cbbd9f', 0.95, vary='#bfb092', vary_scale=40, bump=0.4, bump_scale=420)
M['paGrass'] = material('paGrass', '#c2b072', 0.95, vary='#b0a062', vary_scale=10, bump=0.4, bump_scale=200)
M['paPath'] = material('paPath', '#c9b48e', 0.95, vary='#bea983', vary_scale=14, bump=0.3, bump_scale=200)
M['paScrub'] = material('paScrub', '#7d8a4e', 0.95, vary='#6d7a43', vary_scale=8, bump=0.5, bump_scale=120)

TIERS = [(12.3, 13.35, 1.65), (10.9, 11.95, 1.05), (9.6, 10.65, 1.05), (8.4, 9.45, 0.57), (7.4, 8.45, 0.57), (6.5, 7.55, 0.57)]
CW, CD = 5.35, 6.4                     # the chamber: its width across the gable end, its depth
CZ = -0.25                             # the plinth's foot


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def gh(X, Y):
    return 0.18 * math.sin(X * 0.33 + Y * 0.21) + 0.12 * math.sin(X * 0.7 - Y * 0.5) + 0.5 * max(0.0, (Y - 8.0) / 10.0)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if abs(X) < 7.9 and abs(Y) < 8.4:
        return 1
    if abs(X) < 1.4 and Y < 0.0:
        return 3
    if abs(X) < 11.0 and abs(Y) < 11.4:
        return 2
    return 0


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['paGrass'], M['paFlag'], M['paGravel'], M['paPath']], pick, rings=280, segs=840)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the six tiers, each block course with its worn edges
z = CZ
for k, (w, d, h) in enumerate(TIERS):
    K.box('stone', -w / 2, -d / 2, w / 2, d / 2, z - (0.4 if k == 0 else 0.0), z + h)
    # the worn lip along each tier's edge: a slightly smaller top course, so the step reads rounded
    K.box('stone', -w / 2 + 0.06, -d / 2 + 0.06, w / 2 - 0.06, d / 2 - 0.06, z + h, z + h + 0.04)
    z += h + 0.04
TOP = z

# some blocks lying at the foot
for x, y, a in ((-8.6, -3.0, 0.3), (8.9, 2.5, -0.5), (-7.2, 6.8, 1.1)):
    K.turned_box('block', x, y, 1.8, 0.9, gh(x, y) - 0.1, gh(x, y) + 0.6, a)

# ------------------------------------------------------------------ the chamber: its walls, the double cornice, the gabled stone roof
x0, x1, y0, y1 = -CW / 2, CW / 2, -CD / 2, CD / 2
K.box('stone', x0 - 0.15, y0 - 0.15, x1 + 0.15, y1 + 0.15, TOP, TOP + 0.35)
K.box('stone', x0, y0, x1, y1, TOP + 0.35, TOP + 2.9)
K.box('block', x0 - 0.22, y0 - 0.22, x1 + 0.22, y1 + 0.22, TOP + 2.9, TOP + 3.12)
K.box('block', x0 - 0.42, y0 - 0.42, x1 + 0.42, y1 + 0.42, TOP + 3.12, TOP + 3.35)
RZ = TOP + 3.35
K.prism_y('block', y0 - 0.42, y1 + 0.42, [(x0 - 0.42, RZ), (x1 + 0.42, RZ), (0.0, RZ + 2.15)])
# the roof's stone slabs: their joints as low ribs down the slopes
for k in range(1, 5):
    y = y0 - 0.42 + (CD + 0.84) * k / 5
    for s in (-1, 1):
        K.prism_y('stone', y - 0.06, y + 0.06, [(0.0, RZ + 2.15 + 0.06), (s * (CW / 2 + 0.42), RZ + 0.06), (s * (CW / 2 + 0.42) - s * 0.01, RZ + 0.0)])
# the raking cornices framing both gable ends, and the inner triangle set back
for yy, sgn in ((y0 - 0.42, -1), (y1 + 0.42, 1)):
    for s in (-1, 1):
        p0, p1 = PL.p(s * (CW / 2 + 0.5), yy + sgn * 0.05, RZ - 0.02), PL.p(0.0, yy + sgn * 0.05, RZ + 2.25)
        bar(f'rake{sgn:+d}{s:+d}', M['paBlock'], p0, p1, 0.3 * S)
# the low narrow doorway in the front gable end, its frame and the stone over it
K.opening('shade', 0.0, y0, TOP + 0.35, 0.8, 1.4, 0.0, -1.0, 'rect', 0.5)
for xx in (-0.62, 0.42):
    K.box('block', xx, y0 - 0.12, xx + 0.2, y0 + 0.02, TOP + 0.35, TOP + 1.95)
K.box('block', -0.75, y0 - 0.14, 0.75, y0 + 0.02, TOP + 1.75, TOP + 2.05)

# ------------------------------------------------------------------ the column stumps round the tomb, from the later mosque and caravanserai


def column(x, y, h, name, r=0.42, dark=False):
    g = gh(x, y)
    K.box('dark' if dark else 'block', x - 0.75, y - 0.75, x + 0.75, y + 0.75, g - 0.2, g + 0.35)
    lathe(name + 'Base', M['paDark'] if dark else M['paBlock'], [(0.0, 0.0), (0.66 * S, 0.0), (0.7 * S, 0.12 * S), (0.62 * S, 0.3 * S), (0.5 * S, 0.36 * S), (0.0, 0.36 * S)],
          PL.p(x, y, g + 0.35), segs=32)
    cylinder(name + 'Shaft', M['paBlock'], r * S, h * S, PL.p(x, y, g + 0.71), segs=32, r2=r * 0.92 * S)


k = 0
for x in (-10.0, -6.5, -3.0, 3.0, 6.5, 10.0):
    for y in (-10.4, 10.4):
        if y < 0 and (abs(x) < 4.0 or abs(x) > 9.0):
            continue
        column(x, y, rng.choice([0.3, 0.9, 1.6, 2.4, 3.2]), f'col{k}')
        k += 1
for y in (-6.5, -3.0, 0.5, 4.0, 7.5):
    for x in (-10.0, 10.0):
        column(x, y, rng.choice([0.3, 0.9, 1.6, 2.4]), f'col{k}')
        k += 1

# ------------------------------------------------------------------ the palace's lone standing column on its dark base
LX, LY = -11.0, 6.0
lg = gh(LX, LY)
K.box('dark', LX - 1.4, LY - 1.4, LX + 1.4, LY + 1.4, lg - 0.3, lg + 0.35)
K.box('dark', LX - 1.05, LY - 1.05, LX + 1.05, LY + 1.05, lg + 0.35, lg + 0.75)
lathe('loneBase', M['paDark'], [(0.0, 0.0), (0.95 * S, 0.0), (1.0 * S, 0.2 * S), (0.85 * S, 0.5 * S), (0.62 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(LX, LY, lg + 0.75), segs=40)
lathe('loneShaft', M['paBlock'], [(0.0, 0.0), (0.58 * S, 0.0), (0.56 * S, 5.0 * S), (0.52 * S, 9.6 * S), (0.45 * S, 9.9 * S), (0.3 * S, 10.05 * S), (0.0, 10.1 * S)],
      PL.p(LX, LY, lg + 1.35), segs=40)

# ------------------------------------------------------------------ shrubs on the dry plain, visitors
for k in range(26):
    a, r = rng.uniform(0, 2 * math.pi), rng.uniform(11.6, 13.6)
    x, y = r * math.cos(a), 1.0 + r * math.sin(a)
    if abs(x) < 2.0 and y < 0 or math.hypot(x - LX, y - LY) < 2.5:
        continue
    K.blob('scrub', x, y, gh(x, y) + 0.2, rng.uniform(0.35, 0.7), 1.6)
spots = [(-0.8, -10.0), (0.6, -11.6), (-6.0, -8.8), (7.2, -7.5), (-8.6, 8.6), (8.4, 9.0), (-9.4, 3.2)]
K.people([(x, y, gh(x, y)) for x, y in spots], PL.people_scale(), seed=530)
K.build({'stone': M['paStone'], 'block': M['paBlock'], 'dark': M['paDark'], 'shade': M['shadow'], 'scrub': M['paScrub'],
         'trim': M['paBlock'], 'door': M['shadow'], 'glass': M['shadow']})

R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('pasargadae')

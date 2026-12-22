# The Semmering Railway, Austria, in the high-quality look (hq.py, parts.py), laid out in metres: the first
# railway over the Alps, of 1854, and its best-known work, the viaduct over the Kalte Rinne. Two storeys
# of round arches in grey stone striding over the gorge, the upper of ten arches carrying the line, the
# lower of five standing in the gorge's depths beneath it, the piers broad and battered, a moulded course
# between the storeys and a parapet along the top; the line's ballast and rails over it, a red train
# crossing, the tunnel mouths in the hillsides at both ends; the gorge's stream, its meadows and its
# slopes dark with firs, grey limestone breaking through. The viaduct is drawn shorter than it is; the
# landscape is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P semmering.py -- semmering-1024.png 1024 semmering.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1854)
PL = Plan(0.0144, origin=(0.0, 2.0))
S = PL.S
M['smMeadow'] = material('smMeadow', '#8db159', 0.92, vary='#7ea24f', vary_scale=5, bump=0.3, bump_scale=400)
M['smForest'] = material('smForest', '#5f8443', 0.92, vary='#557a3c', vary_scale=7, bump=0.35, bump_scale=300)
M['smRock'] = layered('smRock', ['#b7b2a6', '#a39e92', '#c2bdb1', '#97928a'], scale=30.0, distortion=1.3, rough=0.9, bump=0.6, bump_scale=60, axis='Z')
M['smStream'] = material('smStream', '#5d8f97', 0.08, vary='#6a9ca3', vary_scale=6, bump=0.05, bump_scale=30, coat=0.5)
M['smStone'] = cavity(ashlar('smStone', '#b9b3a6', '#8a857a', '#aca698', 1.3, 0.6, S, rough=0.86), 0.02, 0.45)
M['smTrim'] = cavity(material('smTrim', '#cbc5b8', 0.8, vary='#bfb9ac', vary_scale=14, bump=0.12, bump_scale=200), 0.015, 0.45)
M['smBallast'] = material('smBallast', '#8a8379', 0.95, vary='#7b746b', vary_scale=60, bump=0.5, bump_scale=500)
M['smRail'] = material('smRail', '#5e5751', 0.4, vary='#544d47', vary_scale=40, metallic=0.6)
M['smTrain'] = material('smTrain', '#b8262f', 0.45, vary='#a8222a', vary_scale=20)
M['smTrainRoof'] = material('smTrainRoof', '#8c8f92', 0.5, vary='#7f8285', vary_scale=20, metallic=0.3)
M['smWindow'] = material('smWindow', '#2c3740', 0.15, metallic=0.3, coat=0.5)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


ZD = 34.0                     # the line's level over the gorge (drawn lower than its 46 m)
XP = 86.0                     # the tunnel mouths


def gorge_x(y):
    return 8.0 + 4.0 * math.sin(y * 0.032 + 0.4)


def g(x, y):
    """Metres above the gorge's stream: its floor, the slopes up to the line's level, the hills the line
    tunnels into, all brought a little lower towards the base's edge."""
    d = abs(x - gorge_x(y))
    n = 1.2 * math.sin(x * 0.11 + 1.0) * math.cos(y * 0.09) + 0.8 * math.sin(x * 0.27 - y * 0.21)
    slope = ZD * smooth((d - 12.0) / 58.0) + n * smooth((d - 14.0) / 20.0)
    hill = 15.0 * smooth((abs(x) - 84.0) / 7.0) * (0.75 + 0.25 * math.cos(y * 0.05))
    h = slope + hill
    if abs(y) < 7.0 and 70.0 < abs(x) < XP + 1.0:                         # the line's bed up to the tunnels
        h = min(h, ZD - 0.9) if abs(x) > 74.0 else h
    r = math.hypot(x - PL.ox, y - PL.oy)
    return h * (1.0 - 0.65 * smooth((r - 82.0) / 22.0))


def H(x, y):
    return g(x / S + PL.ox, y / S + PL.oy) * S


NAMES = ['smMeadow', 'smForest', 'smRock', 'smStream']


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    d = abs(mx - gorge_x(my))
    if d < 3.2 and z < 0.6 * S:
        return 3
    if nz < 0.5:
        return 2
    if d < 13.0 or (abs(my) < 9.0 and abs(mx) > 66.0):
        return 0
    return 1 if math.sin(mx * 0.07 + 1.0) * math.cos(my * 0.06) > -0.45 else 0


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=360, segs=960, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the viaduct: piers, the two storeys of arches, the parapet
YW = 4.2                                     # half the upper storey's width
SPAN = 15.0
PIERS_UP = [-75.0 + SPAN * k for k in range(11)]
ZS_UP, R_UP = 26.0, (SPAN - 3.6) / 2         # the upper arches' springing and radius
ZMID = 18.5                                   # the course between the storeys
LOW = [-30.0, -15.0, 0.0, 15.0, 30.0, 45.0]   # the lower storey's piers, standing in the gorge
ZS_LO = 11.8


def ground_at(x):
    return min(g(x + dx, dy) for dx in (-1.8, 1.8) for dy in (-YW, YW))


for k, x in enumerate(PIERS_UP):                                            # the upper piers, down to the ground or the lower storey
    base = ZMID if LOW[0] <= x <= LOW[-1] else ground_at(x) - 1.0
    w = 3.6 if 0 < k < 10 else 6.0
    K.box('stone', x - w / 2, -YW, x + w / 2, YW, base, ZD - 0.8)
for x0, x1 in zip(PIERS_UP, PIERS_UP[1:]):                                  # the upper arches
    a, b = x0 + (1.8 if x0 > PIERS_UP[0] else 3.0), x1 - (1.8 if x1 < PIERS_UP[-1] else 3.0)
    cx, r = (a + b) / 2, (b - a) / 2
    arc = [(cx - r * math.cos(math.pi * j / 14), ZS_UP + r * math.sin(math.pi * j / 14)) for j in range(15)]
    K.prism_y('stone', -YW, YW, [(a - 0.05, ZD - 0.8), (a - 0.05, ZS_UP)] + arc + [(b + 0.05, ZS_UP), (b + 0.05, ZD - 0.8)])
    for ny in (-1, 1):                                                      # the arch rings, a little proud
        K.relief('trim', cx, ny * YW, 0.0, float(ny), -0.05, 0.12,
                 [(u, ZS_UP + v) for u, v in Kit.arch_band(2 * r + 1.4, r + 0.7, 2 * r, r, 'round')])
for k, x in enumerate(LOW):                                                 # the lower piers, battered, in the gorge
    zg = ground_at(x) - 1.0
    w0, w1 = 5.2, 3.8
    loft(f'lowPier{k}', M['smStone'], [[PL.p(x + sx * w0 / 2, sy * (YW + 1.2), zg).to_tuple() for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                                        [PL.p(x + sx * w1 / 2, sy * (YW + 0.4), ZS_LO).to_tuple() for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], smooth=False)
    K.box('stone', x - w1 / 2, -YW - 0.4, x + w1 / 2, YW + 0.4, ZS_LO - 0.05, ZMID)
for x0, x1 in zip(LOW, LOW[1:]):                                            # the lower arches
    a, b = x0 + 1.9, x1 - 1.9
    cx, r = (a + b) / 2, (b - a) / 2
    arc = [(cx - r * math.cos(math.pi * j / 14), ZS_LO + r * math.sin(math.pi * j / 14)) for j in range(15)]
    K.prism_y('stone', -YW - 0.4, YW + 0.4, [(a - 0.05, ZMID), (a - 0.05, ZS_LO)] + arc + [(b + 0.05, ZS_LO), (b + 0.05, ZMID)])
    for ny in (-1, 1):
        K.relief('trim', cx, ny * (YW + 0.4), 0.0, float(ny), -0.05, 0.12,
                 [(u, ZS_LO + v) for u, v in Kit.arch_band(2 * r + 1.4, r + 0.7, 2 * r, r, 'round')])
K.box('trim', LOW[0] - 2.2, -YW - 0.7, LOW[-1] + 2.2, YW + 0.7, ZMID - 0.05, ZMID + 0.6)      # the course between the storeys
K.box('trim', PIERS_UP[0] - 3.0, -YW - 0.5, PIERS_UP[-1] + 3.0, YW + 0.5, ZD - 1.2, ZD - 0.75)  # the cornice under the parapet
for ny in (-1, 1):
    K.box('stone', PIERS_UP[0] - 3.0, ny * YW - 0.35, PIERS_UP[-1] + 3.0, ny * YW + 0.35, ZD - 0.8, ZD + 0.9)

# ------------------------------------------------------------------ the line: ballast and rails, the tunnel mouths, a red train
K.box('ballast', -XP, -2.6, XP, 2.6, ZD - 0.85, ZD - 0.35)
for y in (-0.75, 0.75):
    K.box('rail', -XP, y - 0.06, XP, y + 0.06, ZD - 0.35, ZD - 0.15)
for sx in (-1, 1):
    x = sx * XP
    K.box('stone', x - 1.2, -7.5, x + 1.2, 7.5, ZD - 2.0, ZD + 8.5)
    K.relief('shade', x - sx * 1.2, 0.0, -float(sx), 0.0, -0.6, 0.03,
             [(-3.0, ZD - 0.9), (3.0, ZD - 0.9), (3.0, ZD + 3.4)] + [(3.0 * math.cos(math.pi * j / 10), ZD + 3.4 + 3.0 * math.sin(math.pi * j / 10)) for j in range(1, 10)] + [(-3.0, ZD + 3.4)])
    K.relief('trim', x - sx * 1.2, 0.0, -float(sx), 0.0, -0.05, 0.2,
             [(u, ZD + 3.4 + v) for u, v in Kit.arch_band(7.6, 3.8, 6.0, 3.0, 'round')])
    K.box('trim', x - 1.4, -7.7, x + 1.4, 7.7, ZD + 8.5, ZD + 9.1)


def car(x0, x1, nose=False):
    K.box('train', x0, -1.45, x1, 1.45, ZD - 0.1, ZD + 3.4)
    K.prism_x('trainRoof', x0, x1, [(-1.5, ZD + 3.35), (1.5, ZD + 3.35), (1.1, ZD + 3.95), (-1.1, ZD + 3.95)])
    for ny in (-1, 1):
        n = max(1, int((x1 - x0 - 2.0) / 2.2))
        for k in range(n):
            u = x0 + 1.4 + (x1 - x0 - 2.8) * (k + 0.5) / n
            K.relief('window', u, ny * 1.45, 0.0, float(ny), -0.05, 0.03, [(-0.7, ZD + 1.6), (0.7, ZD + 1.6), (0.7, ZD + 2.7), (-0.7, ZD + 2.7)])
    if nose:
        K.relief('window', x1, 0.0, 1.0, 0.0, -0.05, 0.03, [(-1.1, ZD + 1.8), (1.1, ZD + 1.8), (1.1, ZD + 2.9), (-1.1, ZD + 2.9)])


car(-12.0, 4.0, nose=True)
car(-29.0, -12.6)
car(-46.0, -29.6)

# ------------------------------------------------------------------ firs on the slopes
for k in range(150):
    x, y = rng.uniform(-112.0, 112.0), rng.uniform(-110.0, 112.0)
    r = PL.r(x, y)
    d = abs(x - gorge_x(y))
    if r > PL.reach - 6.0 or d < 15.0 or (abs(x) < 82.0 and -40.0 < y < 12.0) or (abs(x) > 82.0 and abs(y) < 14.0):
        continue
    if math.sin(x * 0.07 + 1.0) * math.cos(y * 0.06) <= -0.45:
        continue
    bx, by = PL.xy(x, y)
    h = rng.uniform(14.0, 22.0)
    fir(f'fir{k}', bx, by, h=h * S, r=h * 0.27 * S, z=G + (g(x, y) - 0.4) * S)

K.build({'stone': M['smStone'], 'trim': M['smTrim'], 'ballast': M['smBallast'], 'rail': M['smRail'], 'shade': M['shadow'],
         'train': M['smTrain'], 'trainRoof': M['smTrainRoof'], 'window': M['smWindow']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('semmering')

# Centennial Hall in the high-quality look (hq.py, parts.py), laid out in metres: Max Berg's reinforced
# concrete hall of 1913 in Wrocław; the great round hall on its ring of piers with two storeys of tall
# windows between them, its plinth and roof ring; the four tiers of ribbon windows stepping back up the
# dome, each a band of glass between concrete fins with a transom across it under its ring of roof, and
# the glazed lantern at the top; three apses round it, each on its own piers and windows with two tiers
# of ribbon windows; the entrance hall's front of tall piers and glazing with its doors and cornice;
# the paved forecourt with its lamps and people, the lawn, and the pond in its kerb with the concrete
# pergola round it, its beams grown over, benches and trees.
# Run: blender -b --factory-startup -P centennial-hall.py -- centennial-hall-1024.png 1024 centennial-hall.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1913)
PL = Plan(0.0245, origin=(-6.0, -10.0))
S = PL.S
M['chConcrete'] = banded(material('chConcrete', '#cdc7ba', 0.8, vary='#bdb6a8', vary_scale=14, bump=0.08, bump_scale=220), 'Z', 120.0, strength=0.12)
M['chTrim'] = material('chTrim', '#dcd6ca', 0.7, vary='#d0c9bc', vary_scale=14, bump=0.05, bump_scale=200)
M['chGlass'] = material('chGlass', '#4a5f70', 0.2, vary='#587083', vary_scale=6, coat=0.4)
M['chPaving'] = masonry('chPaving', '#c9c2b5', '#aaa294', scale=150.0, vary='#bdb6a9')
M['chVine'] = material('chVine', '#5b9a42', 0.8, vary='#4b8a36', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def disc(name, cx, cy, r, z0, z1, mat):
    cylinder(name, mat, r * S, (z1 - z0) * S, PL.p(cx, cy, z0), segs=96)


def ring(name, cx, cy, r_out, r_in, z0, z1, mat):
    annulus(name, mat, r_out * S, r_in * S, PL.p(0, 0, z0).z, PL.p(0, 0, z1).z, segs=96, center=PL.xy(cx, cy))


def tier(name, cx, cy, r, z0, z1):
    """A band of glass between concrete fins, a transom across it, under its ring of roof."""
    lathe(name, M['chGlass'], [(r * S, 0.0), (r * S, (z1 - z0 + 0.3) * S)], PL.p(cx, cy, z0), segs=96)
    n = int(2 * math.pi * r / 2.2)
    for k in range(n):
        a = 2 * math.pi * k / n
        K.turned_box('conc', cx + (r + 0.5) * math.cos(a), cy + (r + 0.5) * math.sin(a), 1.6, 0.55, z0, z1, a)
    zt = z0 + (z1 - z0) * 0.55
    ring(name + 'Transom', cx, cy, r + 0.35, r - 0.3, zt, zt + 0.3, M['chTrim'])
    disc(name + 'Roof', cx, cy, r + 1.5, z1, z1 + 0.8, M['chTrim'])


APSES = [(32.0 * math.cos(math.radians(a)), 32.0 * math.sin(math.radians(a))) for a in (0.0, 90.0, 180.0)]
EX0, EX1, EY0, EY1 = -17.0, 17.0, -44.0, -27.0


def hidden(x, y, pad=1.0):
    """True inside an apse or the entrance hall: the hall's own piers and windows stop there."""
    return any(math.hypot(x - ax, y - ay) < 17.0 + pad for ax, ay in APSES) or (EX0 - pad < x < EX1 + pad and y < EY1 + pad)


def piers_and_windows(cx, cy, r, h, n, a0=0.0, a1=2 * math.pi, skip=None):
    """Concrete piers round a drum, two storeys of tall windows between them."""
    for k in range(n):
        a = a0 + (a1 - a0) * k / n
        px, py = cx + (r + 0.6) * math.cos(a), cy + (r + 0.6) * math.sin(a)
        if not (skip and skip(px, py)):
            K.turned_box('conc', px, py, 2.2, 1.3, -0.2, h - 0.4, a)
        b = a + (a1 - a0) / n / 2
        c, s_ = math.cos(b), math.sin(b)
        wx, wy = cx + r * c, cy + r * s_
        if skip and skip(wx + c * 0.5, wy + s_ * 0.5):
            continue
        width = min(3.0, 2 * math.pi * r * (a1 - a0) / (2 * math.pi) / n - 2.2)
        K.window(wx, wy, 1.8, width, 4.2, c, s_, frame='trim', glass='glass', depth=0.4)
        K.window(wx, wy, 7.4, width, h - 9.6, c, s_, frame='trim', glass='glass', depth=0.4)


# ------------------------------------------------------------------ the great hall: its drum, tiers and lantern
R0 = 35.0
lathe('hallWall', M['chConcrete'], [(R0 * S, 0.0), (R0 * S, 14.4 * S)], PL.p(0.0, 0.0, -0.2), segs=96)
ring('hallPlinth', 0.0, 0.0, R0 + 0.7, R0 - 0.5, -0.2, 1.0, M['chTrim'])
disc('hallRoof', 0.0, 0.0, R0 + 1.4, 14.0, 14.9, M['chTrim'])
piers_and_windows(0.0, 0.0, R0, 14.0, 40, skip=hidden)
for name, r, z0, z1 in (('tier1', 31.0, 14.5, 21.0), ('tier2', 27.0, 21.4, 26.8), ('tier3', 22.5, 27.2, 32.2), ('tier4', 17.5, 32.6, 36.8)):
    tier(name, 0.0, 0.0, r, z0, z1)
lathe('domeCap', M['chConcrete'], [(r * S, z * S) for r, z in ((17.8, 0.0), (15.5, 1.1), (12.0, 2.0), (8.0, 2.5))], PL.p(0.0, 0.0, 37.3), segs=96, smooth=True)
tier('lantern', 0.0, 0.0, 6.0, 39.4, 42.0)
lathe('lanternTop', M['chTrim'], [(4.2 * S, 0.0), (4.2 * S, 0.8 * S), (2.6 * S, 1.6 * S), (0.0, 1.8 * S)], PL.p(0.0, 0.0, 42.6), segs=32)

# ------------------------------------------------------------------ the three apses
for k, (cx, cy) in enumerate(APSES):
    lathe(f'apse{k}', M['chConcrete'], [(17.0 * S, 0.0), (17.0 * S, 12.4 * S)], PL.p(cx, cy, -0.2), segs=72)
    ring(f'apsePlinth{k}', cx, cy, 17.7, 16.5, -0.2, 1.0, M['chTrim'])
    disc(f'apseRoof{k}', cx, cy, 18.3, 11.9, 12.7, M['chTrim'])
    a = math.atan2(cy, cx)
    piers_and_windows(cx, cy, 17.0, 11.9, 24, a - math.radians(105), a + math.radians(105))
    tier(f'apseTier{k}a', cx, cy, 15.0, 12.3, 16.4)
    tier(f'apseTier{k}b', cx, cy, 11.5, 16.8, 19.6)

# ------------------------------------------------------------------ the entrance hall
ENT = [(EX0, EY0), (EX1, EY0), (EX1, EY1), (EX0, EY1)]
K.box('conc', EX0, EY0, EX1, EY1, -0.2, 19.0)
K.plinth('trim', ENT, h=1.0, out=0.3)
K.cornice('trim', ENT, 20.2, out=0.9, h=1.4)
K.pilasters(EX0, EY0, EX1, EY0, 5, -0.2, 18.8, w=1.8, out=0.9, role='trim', capitals=False)
for k in range(5):
    x = EX0 + 34.0 * (k + 0.5) / 5
    K.window(x, EY0, 1.2, 4.2, 15.2, 0.0, -1.0, frame='trim', glass='glass', sill=False, depth=0.5)
    K.opening('door', x, EY0, 0.0, 2.8, 3.4, 0.0, -1.0, 'rect', 0.7)
    K.relief('trim', x, EY0, 0.0, -1.0, -0.1, 0.8, [(-2.0, 3.4), (2.0, 3.4), (2.0, 3.8), (-2.0, 3.8)])
for sx in (-1, 1):
    xa = EX0 if sx < 0 else EX1
    for k in range(3):
        y = EY0 + 2.5 + 5.0 * k
        if y < EY1 - 1.0:
            K.window(xa, y, 2.0, 2.4, 5.0, float(sx), 0.0, frame='trim', glass='glass', depth=0.4)
            K.window(xa, y, 9.0, 2.4, 7.0, float(sx), 0.0, frame='trim', glass='glass', depth=0.4)
K.box('trim', -9.0, EY0 - 0.4, 9.0, EY0 + 0.2, 16.8, 18.2)                                   # the band over the doors

# ------------------------------------------------------------------ the forecourt, the pond and its pergola, trees and people
slab('forecourt', M['chPaving'], [PL.xy(x, y) for x, y in ((-26.0, -90.0), (26.0, -90.0), (26.0, -43.0), (-26.0, -43.0))], G - 0.003, G, margin=0.005)
PCX, PCY = -38.0, -38.0
POND = [(PCX + 11.0 * math.cos(2 * math.pi * k / 40), PCY + 7.5 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
slab('pond', M['water'], [PL.xy(x, y) for x, y in POND], G - 0.003, G + 0.25 * S, margin=0.02)
K.band('trim', POND, -0.2, 0.6, 0.9)
for k in range(15):                                                                              # the pergola: paired posts, beams, vines
    a = math.radians(115.0 + 150.0 * k / 14)
    c, s_ = math.cos(a), math.sin(a)
    for rr in (14.5, 17.6):
        x, y = PCX + rr * c, PCY + rr * s_ * 0.8
        K.box('conc', x - 0.35, y - 0.35, x + 0.35, y + 0.35, -0.2, 4.6)
    xa, ya, xb, yb = PCX + 13.8 * c, PCY + 13.8 * s_ * 0.8, PCX + 18.3 * c, PCY + 18.3 * s_ * 0.8
    K.turned_box('trim', (xa + xb) / 2, (ya + yb) / 2, math.hypot(xb - xa, yb - ya), 0.4, 4.6, 5.2, math.atan2(yb - ya, xb - xa))
    for j in range(3):
        t = j / 2
        K.blob('vine', xa + (xb - xa) * t, ya + (yb - ya) * t, 5.4, 1.1, 0.6)
for rr in (14.5, 17.6):
    pts = [(PCX + rr * math.cos(math.radians(115.0 + 150.0 * k / 14)), PCY + rr * math.sin(math.radians(115.0 + 150.0 * k / 14)) * 0.8) for k in range(15)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        K.turned_box('trim', (xa + xb) / 2, (ya + yb) / 2, math.hypot(xb - xa, yb - ya) + 0.4, 0.45, 5.2, 5.7, math.atan2(yb - ya, xb - xa))
for k in range(4):                                                                               # benches by the pond
    a = math.radians(20.0 + 40.0 * k)
    x, y = PCX + 13.0 * math.cos(a), PCY + 9.5 * math.sin(a)
    K.turned_box('wood', x, y, 2.0, 0.6, 0.4, 0.6, a + math.pi / 2)
    K.turned_box('iron', x, y, 1.8, 0.4, 0.0, 0.4, a + math.pi / 2)
for x, y in ((-24.0, -48.0), (24.0, -48.0), (-22.0, -58.0), (22.0, -58.0), (-12.0, -64.0), (12.0, -64.0)):
    if PL.r(x, y) < PL.reach - 3.0:
        K.lamp(x, y, 4.5)
for x, y in ((-28.0, 28.0), (28.0, 28.0), (-46.0, 22.0)):
    if PL.r(x, y) < PL.reach - 6.0:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=13.0 * S, r=5.0 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-22.0, 22.0), rng.uniform(-70.0, -47.0)) for _ in range(16)] + [(rng.uniform(-50.0, -26.0), rng.uniform(-50.0, -28.0)) for _ in range(6)],
         PL.people_scale(), seed=1913)

K.build({'conc': M['chConcrete'], 'trim': M['chTrim'], 'glass': M['chGlass'], 'door': M['door'], 'vine': M['chVine'], 'wood': M['wood'],
         'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('centennial-hall')

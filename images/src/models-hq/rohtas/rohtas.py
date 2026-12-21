# The Sohail Gate of Rohtas Fort, Punjab, Pakistan, in the high-quality look (hq.py, parts.py), laid out in
# metres: the great gate of the fort Sher Shah Suri built from 1541, of grey sandstone ashlar. Its tall pointed
# arch set deep in the rectangular frame of its face, the smaller doorway at the back of the arch, the
# arched panels and the sun discs carved round it; the two round bastions rising either side, banded at each
# storey, their arrow slits; over the arch the balconies on their brackets, each under its little dome;
# the merlons along the top with their loopholes; the fort's walls running away either side, the walk
# along their top and their own round bastions; the road through the gate, the dry grass and acacias, people.
# Run: blender -b --factory-startup -P rohtas.py -- rohtas-1024.png 1024 rohtas.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1541)
PL = Plan(0.066, origin=(0.0, 2.0))
S = PL.S
M['rhGround'] = material('rhGround', '#b9ad74', 0.92, vary='#a0a15e', vary_scale=6, bump=0.3, bump_scale=360)
bpy.data.objects['turf'].data.materials[0] = M['rhGround']   # hq.py paints the rim as the ground meeting it
M['rhStone'] = cavity(ashlar('rhStone', '#b9ad94', '#a3977f', '#ada188', 0.9, 0.45, S, rough=0.88), 0.025, 0.42)
M['rhTrim'] = cavity(material('rhTrim', '#c9bea6', 0.8, vary='#bbb097', vary_scale=14, bump=0.15, bump_scale=200), 0.02, 0.45)
M['rhWall'] = cavity(masonry('rhWall', '#a39780', '#7b715f', scale=70.0, rough=0.9, vary='#968a73'), 0.025, 0.42)
M['rhDark'] = material('rhDark', '#2a241d', 0.9)
M['rhRoad'] = material('rhRoad', '#c7b48c', 0.92, vary='#b7a47c', vary_scale=10, bump=0.3, bump_scale=300)
M['rhAcacia'] = material('rhAcacia', '#7e9947', 0.85, vary='#6b8a3d', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

GX, GY0, GY1, ZG = 9.0, -6.0, 6.0, 21.0         # the gate block's half width, front and back, its top
BR, BX = 4.6, 10.6                               # the bastions' radius and middles

# ------------------------------------------------------------------ the road through the gate
slab('road', M['rhRoad'], [PL.xy(x, y) for x, y in ((-3.2, -40.0), (3.2, -40.0), (3.2, 40.0), (-3.2, 40.0))], G - 0.002, G + 0.0008, margin=0.006)

# ------------------------------------------------------------------ the gate block and its great arch
AW, AH, AD = 7.6, 15.6, 3.2                      # the arch's width, height and depth into the block
for s in (-1, 1):
    K.box('stone', min(s * AW / 2, s * GX), GY0, max(s * AW / 2, s * GX), GY1, -0.2, ZG)
K.box('stone', -AW / 2, GY0 + AD, AW / 2, GY1, -0.2, ZG)                            # the back of the arch's recess
K.prism_y('stone', GY0, GY0 + AD, [(AW / 2, AH - 4.0), (AW * 0.3, AH - 1.2), (0.0, AH), (-AW * 0.3, AH - 1.2), (-AW / 2, AH - 4.0), (-AW / 2, ZG), (AW / 2, ZG)])
K.opening('dark', 0.0, GY0 + AD, -0.2, 3.6, 6.6, 0.0, -1.0, 'pointed', 0.5)          # the doorway at the back of the arch
K.opening('trim', 0.0, GY0 + AD, -0.2, 4.4, 7.2, 0.0, -1.0, 'pointed', 0.3)
for sx in (-1, 1):                                                                  # the arched panels inside the recess
    for z, h in ((1.5, 4.6), (7.6, 4.2)):
        K.opening('trim', sx * AW / 2, GY0 + AD / 2, z, 1.6, h, -float(sx), 0.0, 'pointed', 0.2)
        K.opening('dark', sx * AW / 2, GY0 + AD / 2, z + 0.2, 1.1, h - 0.4, -float(sx), 0.0, 'pointed', 0.3)
OUT = [(-GX, GY0), (GX, GY0), (GX, GY1), (-GX, GY1)]
K.plinth('trim', OUT, h=1.2, out=0.3)
K.band('trim', OUT, ZG - 0.6, ZG, 0.4)
# the frame round the arch and the carving on the face
K.relief('trim', 0.0, GY0, 0.0, -1.0, -0.1, 0.35, [(-AW / 2 - 1.1, -0.2), (-AW / 2, -0.2), (-AW / 2, AH - 4.0), (-AW * 0.3, AH - 1.2), (0.0, AH), (AW * 0.3, AH - 1.2),
                                                   (AW / 2, AH - 4.0), (AW / 2, -0.2), (AW / 2 + 1.1, -0.2), (AW / 2 + 1.1, AH + 1.4), (-AW / 2 - 1.1, AH + 1.4)])
K.relief('stone', 0.0, GY0, 0.0, -1.0, -0.1, 0.42, [(-AW / 2 - 0.6, -0.2), (-AW / 2 - 0.1, -0.2), (-AW / 2 - 0.1, AH + 0.9), (-AW / 2 - 0.6, AH + 0.9)])
K.relief('stone', 0.0, GY0, 0.0, -1.0, -0.1, 0.42, [(AW / 2 + 0.1, -0.2), (AW / 2 + 0.6, -0.2), (AW / 2 + 0.6, AH + 0.9), (AW / 2 + 0.1, AH + 0.9)])
rot = Matrix.Rotation(math.pi / 2, 4, 'X')
for s in (-1, 1):                                                                   # the sun discs over the arch's shoulders
    x = s * (AW / 2 - 0.9)
    annulus(f'sun{s}', M['rhTrim'], 0.95 * S, 0.55 * S, 0.0, 0.4 * S, segs=24, matrix=Matrix.Translation(PL.p(x, GY0 - 0.05, AH - 0.6)) @ rot)
    cylinder(f'sunHeart{s}', M['rhStone'], 0.5 * S, 0.3 * S, (0, 0, 0), segs=20, matrix=Matrix.Translation(PL.p(x, GY0 - 0.02, AH - 0.6)) @ rot)
    for k in range(12):
        a = 2 * math.pi * k / 12
        K.blob('trim', x + 1.15 * math.cos(a), GY0 - 0.2, AH - 0.6 + 1.15 * math.sin(a), 0.15, 1.0)
    for z in (3.0, 9.0):                                                            # the face's arched panels beside the frame
        K.opening('trim', s * (AW / 2 + 2.6), GY0, z, 1.8, 4.6, 0.0, -1.0, 'pointed', 0.2)
        K.opening('dark', s * (AW / 2 + 2.6), GY0, z + 0.25, 1.2, 4.0, 0.0, -1.0, 'pointed', 0.3)

# ------------------------------------------------------------------ the balconies over the arch under their little domes
for k, x in enumerate((-2.6, 0.0, 2.6)):
    z = AH + 1.9
    K.box('trim', x - 1.0, GY0 - 1.3, x + 1.0, GY0 + 0.1, z, z + 0.35)
    for u in (-0.75, 0.75):
        K.side_prism('trim', x + u, GY0, 0.0, -1.0, 0.3, [(-0.2, z - 1.4), (0.2, z - 1.4), (1.3, z), (-0.2, z)])
        cylinder(f'balPost{k}{u}', M['rhTrim'], 0.12 * S, 1.5 * S, PL.p(x + u, GY0 - 1.0, z + 0.35), segs=8)
    K.opening('dark', x, GY0, z + 0.35, 1.1, 1.4, 0.0, -1.0, 'round', 0.3)
    K.box('trim', x - 1.05, GY0 - 1.35, x + 1.05, GY0 + 0.1, z + 1.85, z + 2.1)
    lathe(f'balDome{k}', M['rhTrim'], [(0.95 * math.cos(t * math.pi / 2) * S, 0.9 * math.sin(t * math.pi / 2) * S) for t in (j / 8 for j in range(9))],
          PL.p(x, GY0 - 0.6, z + 2.1), segs=16, smooth=True)
    lathe(f'balFinial{k}', M['rhTrim'], [(0.12 * S, 0.0), (0.18 * S, 0.2 * S), (0.0, 0.6 * S)], PL.p(x, GY0 - 0.6, z + 2.95), segs=8)

# ------------------------------------------------------------------ the merlons along the top, their loopholes
def rohtas_merlons(pts, z, closed=False):
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if closed else [])
    for (ax, ay), (bx, by) in segs:
        length = math.hypot(bx - ax, by - ay)
        a = math.atan2(by - ay, bx - ax)
        n = max(1, int(length / 1.8))
        for k in range(n):
            t = (k + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            K.turned_box('stone', x, y, 1.1, 0.7, z - 0.1, z + 1.4, a)
            K.blob('trim', x, y, z + 1.4, 0.56, 0.6)


rohtas_merlons([(-GX + 0.35, GY0 + 0.35), (GX - 0.35, GY0 + 0.35), (GX - 0.35, GY1 - 0.35), (-GX + 0.35, GY1 - 0.35)], ZG, closed=True)
K.box('stone', -GX + 0.7, GY0 + 0.7, GX - 0.7, GY1 - 0.7, ZG - 0.3, ZG + 0.1)

# ------------------------------------------------------------------ the round bastions either side
for s in (-1, 1):
    cx, cy = s * BX, -1.0
    lathe(f'bastion{s}', M['rhStone'], [((BR + 0.6) * S, 0.0), (BR * S, 6.0 * S), (BR * S, (ZG + 1.0) * S)], PL.p(cx, cy, -0.2), segs=40)
    for z in (6.0, 12.0, ZG + 0.6):
        lathe(f'bastionBand{s}{z:.0f}', M['rhTrim'], [((BR + 0.3) * S, 0.0), ((BR + 0.3) * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(cx, cy, z - 0.25), segs=40)
    ring = [(cx + (BR - 0.35) * math.cos(a), cy + (BR - 0.35) * math.sin(a)) for a in (2 * math.pi * k / 12 for k in range(12))]
    rohtas_merlons(ring, ZG + 0.8, closed=True)
    lathe(f'bastionTop{s}', M['rhStone'], [((BR - 0.7) * S, 0.0), ((BR - 0.7) * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(cx, cy, ZG + 0.6), segs=32)
    for k in range(5):
        a = math.radians(-90 + s * (25 + 30 * k))
        for z in (3.2, 9.0, 15.0):
            K.opening('dark', cx + BR * math.cos(a), cy + BR * math.sin(a), z, 0.35, 1.4, math.cos(a), math.sin(a), 'rect', 0.3)

# ------------------------------------------------------------------ the fort's walls running away, their walk and bastions
ZW = 13.0
for s in (-1, 1):
    x0, x1 = s * (BX + BR - 0.5), s * 17.0
    xa, xb = min(x0, x1), max(x0, x1)
    K.box('wall', xa, -1.5, xb, 4.5, -0.2, ZW)
    K.band('trim', [(xa, -1.5), (xb, -1.5), (xb, 4.5), (xa, 4.5)], ZW - 0.4, ZW, 0.25)
    rohtas_merlons([(xa, -1.15), (xb, -1.15)], ZW)
    for k in range(int((xb - xa) / 3.0)):
        K.opening('dark', xa + 1.5 + 3.0 * k, -1.5, 5.0, 0.3, 1.2, 0.0, -1.0, 'rect', 0.3)
    ex = s * 17.6
    lathe(f'endBastion{s}', M['rhWall'], [(3.3 * S, 0.0), (3.0 * S, 5.0 * S), (3.0 * S, (ZW + 1.0) * S)], PL.p(ex, 1.5, -0.2), segs=36)
    lathe(f'endBand{s}', M['rhTrim'], [(3.25 * S, 0.0), (3.25 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(ex, 1.5, ZW + 0.6), segs=36)
    rohtas_merlons([(ex + 2.7 * math.cos(a), 1.5 + 2.7 * math.sin(a)) for a in (2 * math.pi * k / 9 for k in range(9))], ZW + 1.0, closed=True)

# ------------------------------------------------------------------ acacias and people
LEAVES = []
for k, (x, y) in enumerate(((-13.0, -14.0), (14.0, -13.0), (-12.0, 14.0), (13.0, 15.0))):
    if PL.r(x, y) + 3.5 < PL.reach - 0.6:
        tube(f'acacia{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.3, y, 2.8), PL.p(x + 1.2, y + 0.5, 4.6)], 0.28 * S)
        tube(f'acaciaB{k}', M['trunk'], [PL.p(x + 0.3, y, 2.8), PL.p(x - 1.1, y - 0.4, 4.8)], 0.2 * S)
        for j in range(16):
            a = rng.uniform(0.0, 6.283)
            dd = rng.uniform(0.0, 3.0)
            LEAVES.append((PL.p(x + dd * math.cos(a), y + dd * math.sin(a), 5.2 + rng.uniform(-0.3, 0.6)).to_tuple(), rng.uniform(1.1, 1.5) * S, 0.4))
blob_cloud('acacias', M['rhAcacia'], LEAVES, subdivisions=2)
K.people([(rng.uniform(-2.5, 2.5), rng.uniform(-18.0, -7.5)) for _ in range(8)], PL.people_scale(), seed=1541)

K.build({'stone': M['rhStone'], 'trim': M['rhTrim'], 'wall': M['rhWall'], 'dark': M['rhDark']})

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('rohtas')

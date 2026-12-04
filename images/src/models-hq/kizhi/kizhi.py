# Kizhi Pogost in the high-quality look (hq.py), laid out in metres on Kizhi island in Lake Onega: the
# Church of the Transfiguration, all of logs, its octagons stepping up from the four arms and its
# twenty-two silver aspen-shingled onion domes on their barrel gables; the smaller Church of the
# Intercession with its crown of nine domes and its refectory; the bell tower between them under its
# tall tented roof; the log fence round them with its roofed gate; the grassy island with its boulders
# and birches, the jetty and the lake round it.
# Run: blender -b --factory-startup -P kizhi.py -- kizhi-1024.png 1024 kizhi.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1714)
M['logs'] = banded(material('kizhiLogs', '#8c7257', 0.85, vary='#7c644c', vary_scale=14, bump=0.2, bump_scale=160), 'Z', 230.0, strength=0.4)
M['shingle'] = banded(material('aspenShingle', '#c4c1b6', 0.6, vary='#b3b0a5', vary_scale=9, bump=0.15, bump_scale=300), 'Z', 520.0, strength=0.22)
M['planks'] = banded(material('kizhiPlanks', '#6f6554', 0.85, vary='#625949', vary_scale=12, bump=0.1, bump_scale=200), 'X', 300.0, strength=0.25)
M['planksY'] = banded(material('kizhiPlanksY', '#6f6554', 0.85, vary='#625949', vary_scale=12, bump=0.1, bump_scale=200), 'Y', 300.0, strength=0.25)
M['footing'] = masonry('kizhiFooting', '#8d8a83', '#6c6a65', scale=110, rough=0.9, vary='#7f7c75')
M['onega'] = material('onega', '#3a6f96', 0.06, vary='#467ca3', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['shoreSand'] = material('kizhiShore', '#b4a98f', 0.9, vary='#a59a80', vary_scale=30, bump=0.2, bump_scale=200)
M['meadow'] = material('kizhiMeadow', '#76a04a', 0.85, vary='#6a9443', vary_scale=14, bump=0.2, bump_scale=200)
M['boulder'] = material('kizhiBoulder', '#8b8882', 0.85, vary='#77746e', vary_scale=10, bump=0.3, bump_scale=80)
M['birch'] = material('birchBark', '#e9e6dd', 0.7)
M['kShadow'] = material('kizhiShadow', '#2b2622', 0.85)
bpy.data.objects['turf'].data.materials[0] = M['onega']

S = 0.030               # metres to the tile's units
YO = 2.0                # the pogost stands this far behind the tile's middle
Z0 = G + 0.012          # the meadow's level


def P(x, y, z):
    return Vector((x * S, (y + YO) * S, Z0 + z * S))


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the island: a low meadow, a stony shore, the lake round it
def H(x, y):
    a = math.atan2(y, x)
    reach = 1.39 + 0.04 * math.sin(3 * a + 0.4) + 0.025 * math.sin(7 * a + 1.1)
    return 0.016 * smooth((reach - math.hypot(x, y)) / 0.07) - 0.004


def pick(z, nz, x, y):
    return 1 if z > 0.0105 else 0


island = terrain('island', H, [M['shoreSand'], M['meadow']], pick, rings=150, segs=420, r_max=PLINTH_R * 0.99)
BEFORE = set(bpy.data.objects)


def oct_prism(name, mat, cx, cy, R, z0, z1, R1=None):
    """An octagonal log frame (or a frustum, its top radius R1), a face square to each compass point."""
    return cylinder(name, mat, R * S, (z1 - z0) * S, (0, 0, 0), segs=8, r2=(R if R1 is None else R1) * S,
                    matrix=Matrix.Translation(P(cx, cy, z0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))


def bochka(name, cx, cy, ang, r0, r1, z0, w, h):
    """A barrel gable: an ogee-shaped roof run out from (cx, cy) along ang, from r0 to r1, w its half-width."""
    d = Vector((math.cos(ang), math.sin(ang), 0))
    t = Vector((-d.y, d.x, 0))
    prof = [(-w, 0.0), (w, 0.0), (w * 1.06, 0.22), (w * 0.92, 0.5), (w * 0.58, 0.74), (w * 0.22, 0.92), (0.0, 1.0),
            (-w * 0.22, 0.92), (-w * 0.58, 0.74), (-w * 0.92, 0.5), (-w * 1.06, 0.22)]
    bm = bmesh.new()
    loops = []
    for r in (r1, r0):
        c = P(cx, cy, z0) + d * r * S
        loops.append([bm.verts.new(c + t * u * S + Vector((0, 0, v * h * S))) for u, v in prof])
    add_prism(bm, loops[0], loops[1])
    return finish(name, bm, M['shingle'], smooth_sides=False)


CROSSES = bmesh.new()


def onion(name, x, y, z, rd, hd, ro, H):
    """An onion dome on its drum, shingled, with an Orthodox cross on top."""
    c = P(x, y, z)
    cylinder(name + 'Drum', M['logs'], rd * S, hd * S, c, segs=16)
    prof = [(0.0, 0.0), (rd * 0.95, 0.0), (rd * 1.05, 0.06 * H), (ro, 0.3 * H), (ro * 0.93, 0.48 * H), (ro * 0.62, 0.7 * H), (ro * 0.28, 0.86 * H), (ro * 0.1, 0.95 * H), (0.0, H)]
    lathe(name, M['shingle'], [(a * S, b * S) for a, b in prof], c + Vector((0, 0, hd * S)), segs=24, smooth=True)
    top = z + hd + H
    k = max(0.6, ro / 1.4)
    for cz, w, h, tilt in ((1.0, 0.1, 2.4, 0.0), (1.45, 1.1, 0.1, 0.0), (0.8, 0.7, 0.1, 0.35)):
        m = Matrix.Translation(P(x, y, top + cz * k)) @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Diagonal((w * k * S, 0.1 * k * S, h * k * S, 1))
        bmesh.ops.create_cube(CROSSES, size=1.0, matrix=m)


DARK = []

# ------------------------------------------------------------------ the Church of the Transfiguration
TX, TY = -16.0, 4.0
oct_prism('tFooting', M['footing'], TX, TY, 6.4, -0.3, 0.9)
oct_prism('tOct1', M['logs'], TX, TY, 6.2, 0.8, 13.0)
oct_prism('tRoof1', M['planks'], TX, TY, 6.9, 12.8, 14.8, R1=4.2)
oct_prism('tOct2', M['logs'], TX, TY, 4.3, 14.0, 23.0)
oct_prism('tRoof2', M['planks'], TX, TY, 4.8, 22.8, 24.3, R1=2.6)
oct_prism('tOct3', M['logs'], TX, TY, 2.75, 23.5, 30.0)
oct_prism('tRoof3', M['planks'], TX, TY, 3.1, 29.8, 30.9, R1=1.5)
onion('tTop', TX, TY, 30.7, 1.5, 1.6, 2.6, 5.6)
AP = 6.2 * math.cos(math.pi / 8)      # the octagon's flat face
for k in range(4):
    a = k * math.pi / 2
    d, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    # the arm: a log block out from the octagon's face, its two barrel gables stepping up, a dome on each
    c0 = P(TX, TY, 0.8) + d * (AP + 2.6) * S
    box(f'tArm{k}', M['logs'], c0 + Vector((0, 0, 4.45 * S)), (5.4 * S if k % 2 == 0 else 7.0 * S, 7.0 * S if k % 2 == 0 else 5.4 * S, 8.9 * S), bevel=0.0003)
    box(f'tArmFoot{k}', M['footing'], c0 + Vector((0, 0, -0.1 * S)), (5.8 * S if k % 2 == 0 else 7.4 * S, 7.4 * S if k % 2 == 0 else 5.8 * S, 1.2 * S), bevel=0)
    bochka(f'tBochkaLow{k}', TX, TY, a, AP - 0.4, AP + 5.4, 9.6, 3.7, 3.9)
    onion(f'tDomeLow{k}', TX + d.x * (AP + 4.2), TY + d.y * (AP + 4.2), 12.9, 0.66, 0.9, 1.2, 2.8)
    bochka(f'tBochkaHigh{k}', TX, TY, a, AP - 1.6, AP + 2.2, 13.2, 3.0, 3.9)
    onion(f'tDomeHigh{k}', TX + d.x * (AP + 1.3), TY + d.y * (AP + 1.3), 16.6, 0.7, 1.0, 1.3, 3.0)
    # the diagonal gables on the first octagon, and the eight on the second
    b = a + math.pi / 4
    bochka(f'tBochkaDiag{k}', TX, TY, b, 3.2, 6.1, 13.4, 2.3, 3.6)
    onion(f'tDomeDiag{k}', TX + math.cos(b) * 5.3, TY + math.sin(b) * 5.3, 16.6, 0.64, 0.9, 1.2, 2.8)
    for j, ang in enumerate((a, b)):
        bochka(f'tBochkaTop{k}{j}', TX, TY, ang, 2.2, 4.35, 22.9, 1.65, 3.1)
        onion(f'tDomeTop{k}{j}', TX + math.cos(ang) * 3.75, TY + math.sin(ang) * 3.75, 25.6, 0.52, 0.8, 1.0, 2.4)
    # small windows on the arms' sides
    for s_ in (-1, 1):
        for r in (AP + 1.4, AP + 3.8):
            c = P(TX, TY, 4.0) + d * r * S + t * s_ * 3.53 * S
            DARK.append((c.x, c.y, c.z, 0.8 * S, 1.2 * S, (t.x * s_, t.y * s_), 'rect'))
    c = P(TX, TY, 4.0) + d * (AP + 5.33) * S
    DARK.append((c.x, c.y, c.z, 0.9 * S, 1.3 * S, (d.x, d.y), 'rect'))
# the altar's apse on the east arm, with the twenty-second dome
oct_prism('tApse', M['logs'], TX + AP + 5.8, TY, 2.6, 0.8, 8.0)
oct_prism('tApseRoof', M['shingle'], TX + AP + 5.8, TY, 3.0, 7.9, 10.0, R1=0.6)
onion('tDomeApse', TX + AP + 5.8, TY, 9.7, 0.42, 0.6, 0.75, 1.8)
# the west porch: a low log vestibule with its plank roof and steps
box('tPorch', M['logs'], P(TX - AP - 7.4, TY, 3.0), (3.8 * S, 8.4 * S, 4.4 * S), bevel=0.0003)
gable_roof('tPorchRoof', M['planksY'], (TX - AP - 9.5) * S, (TX - AP - 5.3) * S, (TY - 4.6 + YO) * S, (TY + 4.6 + YO) * S, Z0 + 5.1 * S, 2.2 * S, over=0.0, along='x')
for k in range(4):
    box(f'tStep{k}', M['planks'], P(TX - AP - 9.8 - 0.5 * k, TY, 0.4 + 0.45 * (3 - k) / 2), (0.6 * S, 3.0 * S, (0.45 * (4 - k)) * S), bevel=0)
for z in (4.6, 10.0):
    for k in range(8):
        a = math.pi / 4 * k
        if k % 2 == 0:
            continue
        c = P(TX + (AP + 0.02) * math.cos(a), TY + (AP + 0.02) * math.sin(a), z)
        DARK.append((c.x, c.y, c.z, 0.9 * S, 1.3 * S, (math.cos(a), math.sin(a)), 'rect'))

# ------------------------------------------------------------------ the Church of the Intercession: its crown of nine domes, the refectory
IX, IY = 21.0, 2.0
oct_prism('iFooting', M['footing'], IX, IY, 5.2, -0.3, 0.9)
oct_prism('iOct', M['logs'], IX, IY, 5.0, 0.8, 15.6)
IAP = 5.0 * math.cos(math.pi / 8)
oct_prism('iRoof', M['planks'], IX, IY, 5.5, 15.3, 16.7, R1=3.4)
oct_prism('iCrownBase', M['logs'], IX, IY, 3.6, 15.4, 17.0)
for k in range(8):
    a = k * math.pi / 4
    bochka(f'iBochka{k}', IX, IY, a, 1.6, IAP + 0.3, 15.4, 1.75, 3.0)
    onion(f'iDome{k}', IX + math.cos(a) * 3.6, IY + math.sin(a) * 3.6, 17.6, 0.5, 1.2, 0.95, 2.3)
    c = P(IX + (IAP + 0.02) * math.cos(a), IY + (IAP + 0.02) * math.sin(a), 9.5)
    DARK.append((c.x, c.y, c.z, 0.9 * S, 1.3 * S, (math.cos(a), math.sin(a)), 'rect'))
onion('iTop', IX, IY, 17.0, 1.25, 3.4, 1.85, 4.4)
box('iRefectory', M['logs'], P(IX - IAP - 5.2, IY, 3.9), (10.6 * S, 9.0 * S, 6.2 * S), bevel=0.0003)
box('iRefectoryFoot', M['footing'], P(IX - IAP - 5.2, IY, 0.3), (11.0 * S, 9.4 * S, 1.2 * S), bevel=0)
gable_roof('iRefectoryRoof', M['planks'], (IX - IAP - 10.5) * S, (IX - IAP + 0.2) * S, (IY - 4.9 + YO) * S, (IY + 4.9 + YO) * S, Z0 + 6.9 * S, 3.4 * S, over=0.0, along='x')
for x in (IX - IAP - 8.5, IX - IAP - 5.2, IX - IAP - 1.9):
    for s_ in (-1, 1):
        c = P(x, IY + s_ * 4.52, 3.6)
        DARK.append((c.x, c.y, c.z, 0.9 * S, 1.3 * S, (0, s_), 'rect'))
box('iPorch', M['logs'], P(IX - IAP - 12.0, IY, 2.6), (3.0 * S, 5.0 * S, 3.6 * S), bevel=0.0003)
gable_roof('iPorchRoof', M['planksY'], (IX - IAP - 13.7) * S, (IX - IAP - 10.3) * S, (IY - 3.0 + YO) * S, (IY + 3.0 + YO) * S, Z0 + 4.3 * S, 1.8 * S, over=0.0, along='x')
oct_prism('iApse', M['logs'], IX + IAP + 1.6, IY, 2.4, 0.8, 7.5)
oct_prism('iApseRoof', M['shingle'], IX + IAP + 1.6, IY, 2.8, 7.4, 9.4, R1=0.3)

# ------------------------------------------------------------------ the bell tower between them
BX, BY = 3.0, 12.0
box('bFooting', M['footing'], P(BX, BY, 0.3), (7.0 * S, 7.0 * S, 1.2 * S), bevel=0)
box('bBase', M['logs'], P(BX, BY, 4.4), (6.6 * S, 6.6 * S, 7.6 * S), bevel=0.0003)
oct_prism('bOct', M['logs'], BX, BY, 3.4, 8.0, 14.0)
oct_prism('bSkirt', M['planks'], BX, BY, 4.3, 8.0, 9.2, R1=3.2)
oct_prism('bFloor', M['planks'], BX, BY, 3.7, 13.8, 14.4)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    cylinder(f'bPost{k}', M['logs'], 0.28 * S, 4.2 * S, P(BX + 3.2 * math.cos(a), BY + 3.2 * math.sin(a), 14.3), segs=8)
cylinder('bInside', M['kShadow'], 2.6 * S, 4.2 * S, P(BX, BY, 14.3), segs=16)
oct_prism('bEave', M['planks'], BX, BY, 4.4, 18.4, 19.4, R1=3.4)
oct_prism('bTent', M['shingle'], BX, BY, 3.4, 19.3, 28.6, R1=0.45)
onion('bDome', BX, BY, 28.4, 0.45, 0.6, 0.95, 2.2)
for k in range(4):
    a = k * math.pi / 2
    c = P(BX + 3.32 * math.cos(a), BY + 3.32 * math.sin(a), 4.0)
    DARK.append((c.x, c.y, c.z, 0.9 * S, 1.4 * S, (math.cos(a), math.sin(a)), 'rect'))
finish('crosses', CROSSES, M['iron'], smooth_sides=False)
windows('openings', M['kShadow'], DARK, depth=0.3 * S)

# ------------------------------------------------------------------ the log fence and its roofed gate
FX0, FX1, FY0, FY1 = -37.0, 35.0, -16.0, 20.0
GATE = 4.0
FENCE = [((FX0, FY0), (-GATE, FY0)), ((GATE, FY0), (FX1, FY0)), ((FX1, FY0), (FX1, FY1)), ((FX1, FY1), (FX0, FY1)), ((FX0, FY1), (FX0, FY0))]
for k, ((ax, ay), (bx, by)) in enumerate(FENCE):
    L = math.hypot(bx - ax, by - ay)
    ang = math.atan2(by - ay, bx - ax)
    c = P((ax + bx) / 2, (ay + by) / 2, 1.2)
    box(f'fence{k}', M['logs'], c, (L * S, 0.5 * S, 2.4 * S), rot_z=ang, bevel=0.0002)
    bm = bmesh.new()
    d = Vector((math.cos(ang), math.sin(ang), 0))
    n = Vector((-d.y, d.x, 0))
    sec = [(-0.6, 0.0), (0.6, 0.0), (0.0, 0.6)]
    loops = [[bm.verts.new(P(ax, ay, 2.35) + d * e * S + n * u * S + Vector((0, 0, v * S))) for u, v in sec] for e in (-0.3, L + 0.3)]
    add_prism(bm, loops[0], loops[1])
    finish(f'fenceRoof{k}', bm, M['planks'], smooth_sides=False)
for s_ in (-1, 1):
    box(f'gatePost{s_}', M['logs'], P(s_ * (GATE + 0.4), FY0, 2.05), (1.4 * S, 1.4 * S, 4.1 * S), bevel=0.0002)
gable_roof('gateRoof', M['planksY'], -(GATE + 1.6) * S, (GATE + 1.6) * S, (FY0 - 1.6 + YO) * S, (FY0 + 1.6 + YO) * S, Z0 + 4.0 * S, 2.0 * S, over=0.0, along='x')
# gravel paths: from the gate to the churches, and down to the jetty
slab('pathIn', M['gravel'], rect(0.0, (FY0 + 4.25 + YO) * S, 3.4 * S, 8.5 * S), Z0 - 0.0006, Z0 + 0.0008, margin=0.04)
slab('pathCross', M['gravel'], rect(2.5 * S, (TY - 11.5 + YO) * S, 38.0 * S, 3.0 * S), Z0 - 0.0006, Z0 + 0.0008, margin=0.04)
G0, G1 = Vector((0.0, (FY0 + YO) * S)), Vector((0.26, -1.2))
gd = (G1 - G0).normalized()
gn = Vector((-gd.y, gd.x))
slab('pathOut', M['gravel'], [tuple(G0 - gn * 1.7 * S), tuple(G0 + gn * 1.7 * S), tuple(G1 + gn * 1.7 * S), tuple(G1 - gn * 1.7 * S)], Z0 - 0.0006, Z0 + 0.0008, margin=0.1)
J = G1 + gd * 0.09
box('jetty', M['planks'], Vector((J.x, J.y, G + 0.007)), (0.18, 3.0 * S, 0.004), rot_z=math.atan2(gd.y, gd.x), bevel=0)
for k in range(3):
    c = G1 + gd * (0.03 + 0.07 * k)
    for s_ in (-1, 1):
        cylinder(f'jettyPost{k}{s_}', M['trunk'], 0.18 * S, 0.012, (c.x + gn.x * s_ * 1.3 * S, c.y + gn.y * s_ * 1.3 * S, G - 0.003), segs=6)

# ------------------------------------------------------------------ boulders, birches, people
blobs = []
for k in range(70):
    a = rng.uniform(0, 2 * math.pi)
    reach = 1.39 + 0.04 * math.sin(3 * a + 0.4) + 0.025 * math.sin(7 * a + 1.1)
    r = reach + rng.uniform(-0.04, 0.03)
    if r > PLINTH_R - 0.07:
        continue
    blobs.append((Vector((r * math.cos(a), r * math.sin(a), G + max(0.0, H(r * math.cos(a), r * math.sin(a))) + 0.004)), rng.uniform(0.012, 0.03), 0.55))
blob_cloud('boulders', M['boulder'], blobs)
for k, (x, y) in enumerate(((-30.0, 25.0), (-18.0, 29.0), (-5.0, 30.0), (16.0, 29.0), (28.0, 25.0), (-40.0, 16.0), (39.0, 14.0))):
    c = P(x, y, 0.0)
    if math.hypot(c.x, c.y) > 1.22:
        continue
    cylinder(f'birchTrunk{k}', M['birch'], 0.22 * S, 7.5 * S, c, segs=8, r2=0.14 * S)
    blob_cloud(f'birch{k}', M['leaf'], [(c + Vector((rng.uniform(-1.4, 1.4) * S, rng.uniform(-1.4, 1.4) * S, rng.uniform(5.5, 9.0) * S)), rng.uniform(1.6, 2.3) * S, 1.2) for _ in range(6)])
for k, (x, y) in enumerate(((0.5, -22.0), (-1.0, -19.0), (5.0, -30.0), (-6.0, -8.0), (8.0, -6.0), (-2.0, -12.0), (14.0, -10.0), (-30.0, -10.0))):
    c = P(x, y, 0.0)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green')[k % 4], z=c.z, scale=1.15)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('kizhi')

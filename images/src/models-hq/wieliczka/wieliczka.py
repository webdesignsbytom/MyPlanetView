# The Wieliczka Salt Mine near Kraków, in the high-quality look (hq.py, parts.py), laid out in metres: a
# block of the ground cut open like a mine's section drawing. On its front face the Chapel of Saint Kinga,
# its floor carved in salt tiles laid on the diagonal, its walls of grey salt blocks with plain carved
# panels and the altar (no statues), and three salt-crystal chandeliers hanging down the hall; beside it a
# timbered gallery with its rails and a cart, and the shaft above it with the cage on its ropes. On the
# left face a chamber held up by timber cribbing, logs laid crosswise and filled with rock. On top, the
# mine yard: the timber headframe over the shaft, its sheaves and ropes running to the shaft house, and a
# long mine building behind. The ground is one piece with the base.
# Run: blender -b --factory-startup -P wieliczka.py -- wieliczka-1024.png 1024 wieliczka.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1044)
PL = Plan(0.08, origin=(0.0, -2.0))
S = PL.S


def checker(name, light, dark, size, rough):
    """A floor of square tiles `size` metres laid on the diagonal, in two colours, a little polished."""
    mat = material(name, light, rough, coat=0.3)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0.0, 0.0, math.radians(45.0))
    mp.inputs['Scale'].default_value = (1.0 / (size * S),) * 3
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    ck = n.new('ShaderNodeTexChecker')
    ck.inputs['Scale'].default_value = 1.0
    ck.inputs['Color1'].default_value = lin(light)
    ck.inputs['Color2'].default_value = lin(dark)
    l.new(mp.outputs['Vector'], ck.inputs['Vector'])
    l.new(ck.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['wkRock'] = cavity(layered('wkRock', ['#b4b2a2', '#9a998a', '#aca999', '#878676'], scale=0.314 / (2.6 * S), distortion=0.8, rough=0.85,
                             bump=0.35, bump_scale=160), 0.03, 0.5)
M['wkSoil'] = cavity(material('wkSoil', '#7a6048', 0.95, vary='#86694d', vary_scale=12, bump=0.4, bump_scale=120), 0.03, 0.5)
M['wkSetts'] = cavity(ashlar('wkSetts', '#aaa497', '#8f897d', '#a29c8f', 0.5, 0.5, S, rough=0.85), 0.02, 0.5)
M['wkGrass'] = material('wkGrass', '#77a64a', 0.92, vary='#6c9b43', vary_scale=2.5, bump=0.2, bump_scale=420)
M['wkBed'] = material('wkBed', '#6f9d44', 0.9, vary='#64913d', vary_scale=8, bump=0.3, bump_scale=200)
M['wkGravel'] = material('wkGravel', '#cfc6b1', 0.92, vary='#c4bba6', vary_scale=24, bump=0.4, bump_scale=400)
M['wkSalt'] = cavity(ashlar('wkSalt', '#b5b4a6', '#949386', '#aeada0', 1.4, 0.7, S, rough=0.6), 0.03, 0.5)
M['wkSaltLight'] = cavity(material('wkSaltLight', '#d0cec2', 0.5, vary='#c6c4b7', vary_scale=20, bump=0.2, bump_scale=200), 0.03, 0.5)
M['wkSaltDark'] = material('wkSaltDark', '#908f84', 0.6, vary='#87867b', vary_scale=20, bump=0.2, bump_scale=200)
M['wkFloor'] = checker('wkFloor', '#d8d5ca', '#a2a096', 1.0, 0.3)
M['wkTFloor'] = material('wkTFloor', '#8f8b80', 0.9, vary='#85817a', vary_scale=20, bump=0.4, bump_scale=200)
M['wkRubble'] = cavity(masonry('wkRubble', '#9c988c', '#827e73', scale=1.0 / (0.3 * S), rough=0.9, vary='#858175'), 0.02, 0.5)
M['wkLog'] = material('wkLog', '#8f6c48', 0.85, vary='#82623f', vary_scale=14, bump=0.3, bump_scale=200)
M['wkTimber'] = material('wkTimber', '#5e4632', 0.85, vary='#54402d', vary_scale=14)
M['wkIron'] = material('wkIron', '#34383b', 0.45, metallic=0.5)
M['wkCage'] = material('wkCage', '#8a8f93', 0.5, metallic=0.3)
M['wkCrystal'] = material('wkCrystal', '#f6f3ea', 0.15, emission=('#fff1d0', 0.8))
M['wkBulb'] = material('wkBulb', '#fff4d8', 0.3, emission=('#ffe4a8', 6.0))
M['wkBrass'] = material('wkBrass', '#b89a5a', 0.35, metallic=0.6)
M['wkPlaster'] = cavity(material('wkPlaster', '#e4d3a6', 0.75, vary='#dccb9e', vary_scale=12, bump=0.05, bump_scale=220), 0.02, 0.55)
M['wkTrim'] = cavity(material('wkTrim', '#f1ede2', 0.55), 0.02, 0.55)
M['wkStone'] = cavity(material('wkStone', '#b3ada1', 0.8, vary='#aaa498', vary_scale=14), 0.02, 0.5)
M['wkRoof'] = cavity(banded(material('wkRoof', '#5a524b', 0.6, vary='#524a43', vary_scale=10, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['wkGlass'] = material('wkGlass', '#36434f', 0.2, vary='#405060', vary_scale=4)
M['wkDoor'] = material('wkDoor', '#5a4030', 0.6)
M['wkLouvre'] = banded(material('wkLouvre', '#6a5038', 0.8), 'Z', 0.314 / (0.18 * S), strength=0.6)
M['wkTree'] = material('wkTree', '#3f7a36', 0.85, vary='#4a8540', vary_scale=8, bump=0.3, bump_scale=90)
M['wkTreeLight'] = material('wkTreeLight', '#4d8d3e', 0.85, vary='#589847', vary_scale=8, bump=0.3, bump_scale=90)
M['wkTrunk'] = material('wkTrunk', '#6e5e4c', 0.9, vary='#64554a', vary_scale=10)
M['wkShrub'] = material('wkShrub', '#557f38', 0.85, vary='#4a7231', vary_scale=10, bump=0.4, bump_scale=120)

# ------------------------------------------------------------------ the layout (metres; y runs back from the cut face)
X0, X1, Y0, Y1 = -15.0, 15.0, -10.0, 6.0                             # the block of ground
FZ, CZ, TZ, KZ = 1.5, 9.5, 5.5, 7.0                                    # floors; the chapel's, the gallery's, the crib chamber's roofs
ZS, ZT, ZG = 11.3, 12.5, 12.75                                         # the soil, the yard's setts, the yard
CHAPEL = (-10.0, Y0, 6.0, -1.5)
GALLERY = (8.0, Y0, 12.0, 0.0)
SHAFT = (8.5, Y0, 11.5, -7.0)
CRIB = (X0, Y0, -11.0, -5.0)
ADIT, AZ = (X0, 0.5, -12.0, 3.5), 4.7
VOIDS = [(CHAPEL, FZ, CZ), (GALLERY, FZ, TZ), (SHAFT, TZ, ZG), (CRIB, FZ, KZ), (ADIT, FZ, AZ)]
FLOORS = [(CHAPEL, 'floor'), (GALLERY, 'tfloor'), (CRIB, 'tfloor'), (ADIT, 'tfloor')]


def inside(rect, x, y):
    return rect[0] <= x <= rect[2] and rect[1] <= y <= rect[3]


ground_tile(lambda x, y: 0.0, [M['wkGrass']], lambda z, nz, x, y: 0, rings=300, segs=900)
K = Kit(PL)

# ------------------------------------------------------------------ the block: cells of rock, soil and setts round the openings
xs = sorted({X0, X1, CHAPEL[0], CHAPEL[2], GALLERY[0], GALLERY[2], SHAFT[0], SHAFT[2], CRIB[2], ADIT[2]})
ys = sorted({Y0, Y1, CHAPEL[3], GALLERY[3], SHAFT[3], CRIB[3], ADIT[1], ADIT[3]})
zs = [0.0, FZ - 0.06, FZ, AZ, TZ, KZ, CZ, ZS, ZT, ZG]
for x0, x1 in zip(xs, xs[1:]):
    for y0, y1 in zip(ys, ys[1:]):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for z0, z1 in zip(zs, zs[1:]):
            cz = (z0 + z1) / 2
            if any(inside(rect, cx, cy) and a < cz < b for rect, a, b in VOIDS):
                continue
            role = 'rock' if z1 <= ZS else 'soil' if z1 <= ZT else 'setts'
            if z0 == FZ - 0.06:
                role = next((r for rect, r in FLOORS if inside(rect, cx, cy)), role)
            K.box(role, x0, y0, x1, y1, z0, z1)

# ------------------------------------------------------------------ the Chapel of Saint Kinga
cx0, cy0, cx1, cy1 = CHAPEL
K.box('salt', cx0, cy1 - 0.2, cx1, cy1, FZ, CZ)                        # its walls of salt blocks: the back and the right
K.box('salt', cx1 - 0.2, cy0, cx1, cy1 - 0.2, FZ, CZ)
K.box('saltLight', cx0, cy1 - 0.4, cx1 - 0.2, cy1 - 0.2, FZ, FZ + 0.55)  # the dado along their foot
K.box('saltLight', cx1 - 0.4, cy0, cx1 - 0.2, cy1 - 0.4, FZ, FZ + 0.55)


def panel(x, y, nx, ny, w, h):
    """A carved panel: a raised frame of pale salt round a darker round-headed recess, a lozenge in it."""
    K.opening('saltLight', x, y, FZ + 0.9, w + 0.5, h + 0.4, nx, ny, 'round', 0.3)
    K.opening('saltDark', x, y, FZ + 1.1, w, h, nx, ny, 'round', 0.36)
    lz = FZ + 1.1 + h * 0.4
    K.relief('saltLight', x, y, nx, ny, 0.16, 0.26, [(0.0, lz - 0.55), (0.38, lz), (0.0, lz + 0.55), (-0.38, lz)])


for x in (-8.2, -6.0, 2.0, 4.2):
    panel(x, cy1 - 0.2, 0.0, -1.0, 1.6, 2.5)
for y in (-8.2, -4.6):
    panel(cx1 - 0.2, y, -1.0, 0.0, 1.6, 2.5)

AX = -2.0                                                              # the altar: steps, the table, the retable round an empty niche
for k, (w, d) in enumerate(((3.2, 1.3), (2.7, 1.0), (2.2, 0.75))):
    K.box('saltLight', AX - w, cy1 - 0.2 - d, AX + w, cy1 - 0.2, FZ + 0.2 * k, FZ + 0.2 * (k + 1))
K.box('saltLight', AX - 1.3, cy1 - 0.95, AX + 1.3, cy1 - 0.2, FZ + 0.6, FZ + 1.55)
K.relief('saltDark', AX, cy1 - 0.95, 0.0, -1.0, -0.02, 0.04, [(-1.05, FZ + 0.75), (1.05, FZ + 0.75), (1.05, FZ + 1.4), (-1.05, FZ + 1.4)])
for sx in (-1, 1):
    K.box('saltLight', AX + sx * 1.6 - 0.22, cy1 - 0.55, AX + sx * 1.6 + 0.22, cy1 - 0.2, FZ + 0.6, FZ + 3.6)
    K.box('saltLight', AX + sx * 1.6 - 0.3, cy1 - 0.62, AX + sx * 1.6 + 0.3, cy1 - 0.2, FZ + 3.6, FZ + 3.75)
K.box('saltLight', AX - 2.0, cy1 - 0.6, AX + 2.0, cy1 - 0.2, FZ + 3.75, FZ + 4.05)
K.opening('saltDark', AX, cy1 - 0.2, FZ + 1.7, 1.9, 1.85, 0.0, -1.0, 'round', 0.3)
for sx in (-1, 1):                                                     # two candlesticks on the altar
    cylinder(f'candle{sx:+d}', M['wkBrass'], 0.05 * S, 0.55 * S, PL.p(AX + sx * 0.8, cy1 - 0.6, FZ + 1.55), segs=10)

ROUND = {}


def round_blob(role, x, y, z, r, squat=1.0):
    """A smooth round blob (a crown, a bush, a crystal drop, a bulb), drawn at the end as one smooth cloud."""
    ROUND.setdefault(role, []).append((PL.p(x, y, z), r * S, squat))


for sx in (-1, 1):
    round_blob('bulb', AX + sx * 0.8, cy1 - 0.6, FZ + 2.18, 0.07, 1.6)

CY = (cy0 + cy1) / 2


def chandelier(x, top):
    """A salt-crystal chandelier on its chain: a brass stem, three tiers of crystal rings hung with drops,
    their lamps, and a drop at the foot."""
    cylinder(f'chain{x:+.0f}', M['wkIron'], 0.035 * S, (CZ - top) * S, PL.p(x, CY, top), segs=8)
    cylinder(f'stem{x:+.0f}', M['wkBrass'], 0.07 * S, 2.0 * S, PL.p(x, CY, top - 2.0), segs=12)
    for k, (dz, r, n) in enumerate(((0.3, 0.45, 8), (0.85, 0.8, 12), (1.4, 1.1, 16))):
        z = top - dz
        p = PL.p(x, CY, z)
        annulus(f'ring{x:+.0f}{k}', M['wkCrystal'], r * S, (r - 0.08) * S, p.z - 0.04 * S, p.z + 0.04 * S, segs=40, center=(p.x, p.y))
        for j in range(n):
            a = 2 * math.pi * (j + 0.5 * (k % 2)) / n
            round_blob('crystal', x + r * math.cos(a), CY + r * math.sin(a), z - 0.22, 0.075, 2.2)
            if j % 2 == 0:
                round_blob('bulb', x + (r - 0.04) * math.cos(a), CY + (r - 0.04) * math.sin(a), z + 0.1, 0.06, 1.4)
    lathe(f'drop{x:+.0f}', M['wkCrystal'], [(r * S, z * S) for r, z in ((0.0, -0.45), (0.14, -0.15), (0.18, 0.0), (0.1, 0.12), (0.0, 0.18))],
          PL.p(x, CY, top - 2.0), segs=16, smooth=True)


for x in (-6.5, -2.0, 2.5):
    chandelier(x, 7.2)

# ------------------------------------------------------------------ the gallery, its timber sets, rails and cart; the shaft and its cage
gx0, gy0, gx1, gy1 = GALLERY
sx0, sy0, sx1, sy1 = SHAFT
y = sy1 + 0.4
while y < gy1 - 0.3:
    for px in (gx0 + 0.3, gx1 - 0.3):
        K.box('timber', px - 0.13, y - 0.13, px + 0.13, y + 0.13, FZ, TZ - 0.3)
    K.box('timber', gx0, y - 0.15, gx1, y + 0.15, TZ - 0.3, TZ)
    y += 1.25
for rx in (9.5, 10.5):
    K.box('iron', rx - 0.05, gy0, rx + 0.05, gy1, FZ + 0.12, FZ + 0.22)
y = gy0 + 0.3
while y < gy1:
    K.box('timber', 9.1, y - 0.12, 10.9, y + 0.12, FZ, FZ + 0.12)
    y += 0.8
K.box('log', 9.25, -5.8, 10.75, -4.2, FZ + 0.4, FZ + 1.3)              # the cart, its iron bands
for by in (-5.75, -4.25):
    K.box('iron', 9.22, by - 0.06, 10.78, by + 0.06, FZ + 0.4, FZ + 1.33)
z = TZ + 0.6
while z < ZS - 0.3:                                                    # the shaft's timber sets round its walls
    K.box('timber', sx0, sy1 - 0.2, sx1, sy1, z, z + 0.25)
    K.box('timber', sx1 - 0.2, sy0, sx1, sy1 - 0.2, z, z + 0.25)
    K.box('timber', sx0, sy0, sx0 + 0.2, sy1 - 0.2, z, z + 0.25)
    z += 1.0
CAGE0, CAGE1 = 7.6, 10.0
for qx in (9.1, 10.9):                                                 # the cage: its frame, floor and roof
    for qy in (-9.4, -7.6):
        K.box('cage', qx - 0.06, qy - 0.06, qx + 0.06, qy + 0.06, CAGE0, CAGE1)
K.box('cage', 9.04, -9.46, 10.96, -7.54, CAGE0, CAGE0 + 0.1)
K.box('cage', 9.04, -9.46, 10.96, -7.54, CAGE1 - 0.08, CAGE1)
for z0 in (CAGE0 + 0.9, CAGE0 + 1.6):                                   # its side rails
    K.box('cage', 9.04, -9.46, 9.16, -7.54, z0, z0 + 0.06)
    K.box('cage', 9.04, -9.46, 10.96, -9.34, z0, z0 + 0.06)

ax0, ay0, ax1, ay1 = ADIT                                               # the adit on the left face, its timber sets
for x in (ax0 + 0.35, ax0 + 1.6, ax1 - 0.35):
    for py in (ay0 + 0.25, ay1 - 0.25):
        K.box('timber', x - 0.13, py - 0.13, x + 0.13, py + 0.13, FZ, AZ - 0.3)
    K.box('timber', x - 0.15, ay0, x + 0.15, ay1, AZ - 0.3, AZ)
round_blob('bulb', ax0 + 1.6, ay0 + 0.45, AZ - 0.9, 0.1, 1.3)

# ------------------------------------------------------------------ the crib chamber on the left face: logs laid crosswise, filled with rock
LOGS, BEAMS, IRONS = bmesh.new(), bmesh.new(), bmesh.new()


def rod(bm, p0, p1, r, segs=10):
    a, b = Vector(PL.p(*p0)), Vector(PL.p(*p1))
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r * S, radius2=r * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


def beam(bm, p0, p1, t):
    a, b = Vector(PL.p(*p0)), Vector(PL.p(*p1))
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((a + b) / 2) @ rot @ Matrix.Diagonal((t * S, t * S, d.length, 1.0)))


kx0, ky0, kx1, ky1 = CRIB
K.box('rubble', kx0 + 0.45, ky0 + 0.45, kx1, ky1, FZ, KZ - 0.5)
for k in range(int((KZ - FZ - 0.2) / 0.4)):
    z = FZ + 0.2 + 0.4 * k
    if k % 2 == 0:
        for lx in (kx0 + 0.25, (kx0 + kx1) / 2, kx1 - 0.25):
            rod(LOGS, (lx, ky0 + 0.05, z), (lx, ky1 + 0.15, z), 0.2 + 0.02 * rng.random(), 12)
    else:
        for ly in (ky0 + 0.3, (ky0 + ky1) / 2, ky1 - 0.3):
            rod(LOGS, (kx0 + 0.05, ly, z), (kx1 + 0.15, ly, z), 0.2 + 0.02 * rng.random(), 12)

for wx0, wx1 in ((9.06, 9.2), (10.8, 10.94)):                          # the cart's wheels
    for wy in (-5.45, -4.55):
        rod(IRONS, (wx0, wy, FZ + 0.42), (wx1, wy, FZ + 0.42), 0.22, 14)

# ------------------------------------------------------------------ the yard: the headframe, its sheaves and ropes, the shaft house, the long building
LEGS = [((8.2, -9.85), (9.0, -9.2)), ((11.8, -9.85), (11.0, -9.2)), ((11.8, -7.15), (11.0, -7.8)), ((8.2, -7.15), (9.0, -7.8))]
HF = ZG + 9.0


def leg_at(k, t):
    (ax, ay), (bx, by) = LEGS[k]
    return (ax + (bx - ax) * t, ay + (by - ay) * t, ZG + (HF - ZG) * t)


for k in range(4):
    beam(BEAMS, leg_at(k, 0.0), leg_at(k, 1.0), 0.35)
levels = (0.04, 0.34, 0.67, 1.0)
for t in levels:
    for k in range(4):
        beam(BEAMS, leg_at(k, t), leg_at((k + 1) % 4, t), 0.22)
for t0, t1 in zip(levels, levels[1:]):                                 # the cross braces on every face
    for k in range(4):
        beam(BEAMS, leg_at(k, t0), leg_at((k + 1) % 4, t1), 0.14)
        beam(BEAMS, leg_at((k + 1) % 4, t0), leg_at(k, t1), 0.14)
for ly, fy in ((-9.2, -9.6), (-7.8, -7.4)):                             # the back struts, leaning towards the shaft house
    beam(BEAMS, (9.0, ly, HF), (5.6, fy, ZG), 0.3)
K.box('timber', 8.7, -9.5, 11.3, -7.5, HF, HF + 0.3)
SR, SZ, SX = 1.05, HF + 1.55, 8.95                                      # the two sheaves, turning in the x-z plane
for wy in (-9.0, -8.0):
    rot = Matrix.Translation(PL.p(SX, wy, SZ)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    annulus(f'sheave{wy:+.0f}', M['wkIron'], SR * S, (SR - 0.12) * S, -0.06 * S, 0.06 * S, segs=48, matrix=rot)
    for j in range(8):
        a = 2 * math.pi * j / 8
        beam(IRONS, (SX, wy, SZ), (SX + (SR - 0.08) * math.cos(a), wy, SZ + (SR - 0.08) * math.sin(a)), 0.06)
    rod(IRONS, (SX, wy - 0.15, SZ), (SX, wy + 0.15, SZ), 0.12)
    for side in (-0.3, 0.3):
        K.box('timber', SX - 0.18, wy + side - 0.08, SX + 0.18, wy + side + 0.08, HF + 0.3, SZ)
    rod(IRONS, (SX + SR, wy, CAGE1), (SX + SR, wy, SZ), 0.035, 6)       # the rope: up from the cage, over the sheave, to the winder
    rod(IRONS, (SX - 0.4, wy, SZ + SR - 0.05), (3.0, wy + 5.6, ZG + 3.4), 0.035, 6)

HX0, HY0, HX1, HY1, HW = -4.5, -4.5, 3.0, 1.5, 4.4                     # the shaft house
K.box('plaster', HX0, HY0, HX1, HY1, ZG - 0.05, ZG + HW)
K.box('stone', HX0 - 0.12, HY0 - 0.12, HX1 + 0.12, HY1 + 0.12, ZG - 0.05, ZG + 0.7)
K.box('trim', HX0 - 0.15, HY0 - 0.15, HX1 + 0.15, HY1 + 0.15, ZG + HW - 0.25, ZG + HW)
hy = (HY0 + HY1) / 2
K.prism_x('plaster', HX0, HX1, [(HY0, ZG + HW), (HY1, ZG + HW), (hy, ZG + HW + 3.0)])
K.prism_x('roof', HX0 - 0.5, HX1 + 0.5, [(HY0 - 0.6, ZG + HW - 0.08), (HY1 + 0.6, ZG + HW - 0.08), (hy, ZG + HW + 3.35)])
DOOR = -0.75
for x in (-3.2, 1.7):
    K.window(x, HY0, ZG + 1.3, 1.0, 1.8, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
K.opening('trim', DOOR, HY0, ZG, 1.8, 2.9, 0.0, -1.0, 'round', 0.3)
K.opening('door', DOOR, HY0, ZG, 1.3, 2.6, 0.0, -1.0, 'round', 0.36)
for y in (-3.0, 0.0):
    K.window(HX0, y, ZG + 1.3, 0.9, 1.8, -1.0, 0.0, 'rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
K.window(HX0, hy, ZG + HW + 0.7, 0.9, 0.9, -1.0, 0.0, 'round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
K.box('louvre', DOOR - 0.7, hy - 0.7, DOOR + 0.7, hy + 0.7, ZG + HW + 2.0, ZG + HW + 4.6)  # the louvred turret on the ridge
K.box('trim', DOOR - 0.8, hy - 0.8, DOOR + 0.8, hy + 0.8, ZG + HW + 4.5, ZG + HW + 4.7)
K.hip('roof', DOOR - 0.7, hy - 0.7, DOOR + 0.7, hy + 0.7, ZG + HW + 4.7, 1.4, over=0.25)
round_blob('brass', DOOR, hy, ZG + HW + 6.25, 0.16, 1.0)

K.box('gravel', -14.6, -9.0, 7.6, -7.4, ZG, ZG + 0.03)                  # the yard's walk and its lawn beds with trees
K.box('gravel', DOOR - 0.7, -7.4, DOOR + 0.7, HY0, ZG, ZG + 0.03)
for x0, y0, x1, y1 in ((-14.6, -5.6, -6.0, 5.6), (5.0, -5.6, 14.6, 5.6), (-6.0, 2.6, 5.0, 5.6)):
    K.box('bed', x0, y0, x1, y1, ZG, ZG + 0.06)
for x, y, r in ((-12.2, -2.4, 2.0), (-11.6, 3.0, 1.9), (-6.8, 4.0, 1.6), (7.4, 3.4, 1.8), (12.4, 2.6, 1.9), (12.6, -3.0, 1.6)):
    cylinder(f'trunk{x:+.0f}{y:+.0f}', M['wkTrunk'], 0.28 * S, 3.8 * S, PL.p(x, y, ZG), segs=10)
    round_blob('tree', x, y, ZG + 4.0 + r * 0.4, r, 0.85)
    for k in range(6):
        a = 2 * math.pi * k / 6 + rng.uniform(0.0, 0.5)
        round_blob('tree', x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a), ZG + 3.7 + rng.uniform(0.0, 0.4), r * rng.uniform(0.6, 0.72), 0.85)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.8
        round_blob('treeLight', x + r * 0.38 * math.cos(a), y + r * 0.38 * math.sin(a), ZG + 4.6 + r * 0.3, r * 0.52, 0.85)
for x, y in ((-8.6, -4.8), (-8.4, 0.8), (6.0, -4.8), (9.0, -1.0)):
    round_blob('shrub', x, y, ZG + 0.3, 0.6, 0.7)
for x in (-11.5, -6.0):                                                 # benches by the walk
    K.box('timber', x - 0.9, -7.25, x + 0.9, -6.85, ZG + 0.42, ZG + 0.5)
    K.box('timber', x - 0.9, -6.9, x + 0.9, -6.8, ZG + 0.5, ZG + 0.9)

# ------------------------------------------------------------------ around the block: shrubs at its foot; the lights; people
shrubs = 0
for _ in range(600):
    if shrubs >= 14:
        break
    x, y = PL.ox + rng.uniform(-PL.reach, PL.reach), PL.oy + rng.uniform(-PL.reach, PL.reach)
    if PL.r(x, y) > PL.reach - 1.5 or (X0 - 0.8 < x < X1 + 0.8 and Y0 - 0.8 < y < Y1 + 0.8) or (y < Y0 and -14.0 < x < 13.0):
        continue
    shrubs += 1
    round_blob('shrub', x, y, 0.25, rng.uniform(0.45, 0.8), 0.7)


def point_light(name, x, y, z, watts):
    lamp = bpy.data.lights.new(name, 'POINT')
    lamp.energy = watts
    lamp.color = (1.0, 0.86, 0.62)
    lamp.shadow_soft_size = 0.4 * S
    ob = bpy.data.objects.new(name, lamp)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = PL.p(x, y, z)


for k, x in enumerate((-6.5, -2.0, 2.5)):
    point_light(f'chandelierLight{k}', x, CY, 6.2, 3.0)
point_light('galleryLight', 10.0, -3.0, 4.6, 1.5)
point_light('galleryMouthLight', 10.0, -6.5, 4.0, 1.2)
point_light('shaftLight', 10.0, -7.6, 6.6, 1.0)
point_light('cageLight', 10.0, -8.5, CAGE0 + 1.3, 0.4)
point_light('cribLight', -16.2, -11.2, 4.0, 1.2)
point_light('aditLight', ax0 + 2.0, (ay0 + ay1) / 2, AZ - 1.0, 0.6)

K.people([(-7.5, -4.0, FZ), (-4.5, -6.6, FZ), (0.5, -4.2, FZ), (3.6, -7.6, FZ), (-2.8, -3.5, FZ),
          (-9.5, -8.3, ZG), (-4.0, -8.6, ZG), (2.0, -8.0, ZG), (DOOR, -5.6, ZG), (4.6, -1.5, ZG),
          (-2.5, -13.0), (6.5, -12.5)], PL.people_scale(1.2), seed=1044)

for name, bm, mat in (('wkLogs', LOGS, M['wkLog']), ('wkBeams', BEAMS, M['wkTimber']), ('wkIrons', IRONS, M['wkIron'])):
    finish(name, bm, mat)
K.build({'rock': M['wkRock'], 'soil': M['wkSoil'], 'setts': M['wkSetts'], 'floor': M['wkFloor'], 'tfloor': M['wkTFloor'], 'salt': M['wkSalt'],
         'saltLight': M['wkSaltLight'], 'saltDark': M['wkSaltDark'], 'timber': M['wkTimber'], 'iron': M['wkIron'], 'cage': M['wkCage'], 'log': M['wkLog'],
         'rubble': M['wkRubble'], 'plaster': M['wkPlaster'], 'stone': M['wkStone'], 'trim': M['wkTrim'], 'roof': M['wkRoof'], 'glass': M['wkGlass'],
         'door': M['wkDoor'], 'louvre': M['wkLouvre'], 'gravel': M['wkGravel'], 'bed': M['wkBed']})
ROUND_MATS = {'tree': M['wkTree'], 'treeLight': M['wkTreeLight'], 'shrub': M['wkShrub'], 'crystal': M['wkCrystal'], 'bulb': M['wkBulb'], 'brass': M['wkBrass']}
for role, blobs in ROUND.items():
    blob_cloud(f'wk{role}Round', ROUND_MATS[role], blobs, subdivisions=3)
render('wieliczka')

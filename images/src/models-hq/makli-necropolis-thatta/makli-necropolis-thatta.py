# The Makli Necropolis, Thatta, Pakistan, in the high-quality look (hq.py, parts.py, scenery.py), laid
# out in metres on its dry plateau: the tomb of Isa Khan Tarkhan II in yellow sandstone, its core under
# a great dome with two storeys of pillared galleries round it, little domed kiosks on its upper roof, on
# its platform inside a walled court with corner turrets and a tall arched gateway; the roofless square
# tomb of Jam Nizamuddin II with its bands of carving and its balcony window; an octagonal brick tomb
# with blue glazed tiles under its dome, after those of the Tarkhan and Mughal governors; carved stone
# graves on their platforms, domed kiosks over the ground, sandy paths, thorn trees, people.
# Run: blender -b --factory-startup -P makli-necropolis-thatta.py -- makli-necropolis-thatta-1024.png 1024 makli-necropolis-thatta.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(1644)
PL = Plan(0.035, origin=(0.0, -1.5))
S = PL.S
M['mkGround'] = material('mkGround', '#9c8562', 0.95, vary='#8f7a59', vary_scale=8, bump=0.35, bump_scale=500)
bpy.data.objects['turf'].data.materials[0] = M['mkGround']   # hq.py paints the rim as the ground meeting it
M['mkStone'] = cavity(ashlar('mkStone', '#e0c897', '#cbb183', '#e8d4a9', 1.2, 0.5, S), 0.03, 0.5)
M['mkDomeStone'] = cavity(ashlar('mkDomeStone', '#e0c897', '#d8bf8e', '#e6d1a5', 1.2, 0.5, S), 0.03, 0.5)
M['mkCarve'] = cavity(material('mkCarve', '#cfb27f', 0.85, vary='#c3a674', vary_scale=60, bump=0.6, bump_scale=900), 0.03, 0.45)
M['mkShade'] = material('mkShade', '#9c8462', 0.9)
M['mkDark'] = material('mkDark', '#3a2e24', 0.95)
M['mkBrick'] = cavity(material('mkBrick', '#b0704b', 0.85, vary='#a1623f', vary_scale=60, bump=0.4, bump_scale=900), 0.03, 0.45)
M['mkBlue'] = material('mkBlue', '#2f74a8', 0.3, vary='#2a679a', vary_scale=40)
M['mkTeal'] = material('mkTeal', '#3c9aa6', 0.3)
M['mkSand'] = material('mkSand', '#cdb995', 0.9, vary='#c2ad88', vary_scale=60, bump=0.3, bump_scale=700)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def dome(name, mat, x, y, z, r, rise, segs=32):
    prof = [(r * math.cos(t * math.pi / 2) ** 0.8 * S, rise * math.sin(t * math.pi / 2) * S) for t in [k / 10 for k in range(10)]] + [(0.0, rise * S)]
    lathe(name, mat, prof, PL.p(x, y, z), segs=segs, smooth=True)


def finial(name, mat, x, y, z, h=1.2):
    lathe(name, mat, [(0.18 * S, 0.0), (0.3 * S, 0.25 * h * S), (0.12 * S, 0.45 * h * S), (0.22 * S, 0.65 * h * S), (0.0, h * S)], PL.p(x, y, z), segs=12, smooth=True)


def octagon(cx, cy, apothem):
    rr = apothem / math.cos(math.pi / 8)
    return [(cx + rr * math.cos(math.pi / 8 + k * math.pi / 4), cy + rr * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def chhatri(name, x, y, z, a=1.4, h=2.6, base=True):
    if base:
        K.box('stone', x - a - 0.6, y - a - 0.6, x + a + 0.6, y + a + 0.6, -0.2, z)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            K.box('stone', x + sx * a - 0.2, y + sy * a - 0.2, x + sx * a + 0.2, y + sy * a + 0.2, z - 0.05, z + h)
    K.box('carve', x - a - 0.45, y - a - 0.45, x + a + 0.45, y + a + 0.45, z + h, z + h + 0.35)
    K.box('stone', x - a + 0.1, y - a + 0.1, x + a - 0.1, y + a - 0.1, z + h + 0.3, z + h + 0.65)
    dome(name, M['mkDomeStone'], x, y, z + h + 0.6, a * 0.9, a * 0.95, segs=24)
    finial(f'{name}Finial', M['mkStone'], x, y, z + h + 0.55 + a * 0.95, 0.9)


# ------------------------------------------------------------------ Isa Khan Tarkhan II's court: its walls, turrets, gateway
WX, WY0, WY1, WT, WH = 17.4, -8.0, 24.0, 0.9, 4.5
K.box('stone', -WX - 0.05, WY0 - WT / 2, -5.0, WY0 + WT / 2, -0.2, WH)
K.box('stone', 5.0, WY0 - WT / 2, WX + 0.05, WY0 + WT / 2, -0.2, WH)
K.box('stone', -WX - 0.05, WY1 - WT / 2, WX + 0.05, WY1 + WT / 2, -0.2, WH)
for sx in (-1.0, 1.0):
    K.box('stone', sx * WX - WT / 2, WY0, sx * WX + WT / 2, WY1, -0.2, WH - 0.05)
    K.merlons([(sx * WX, WY0 + 1.0), (sx * WX, WY1 - 1.0)], WH, closed=False, w=0.6, h=0.6, step=1.1, depth=0.5, role='stone')
K.merlons([(-WX + 1.0, WY0), (-5.6, WY0)], WH, closed=False, w=0.6, h=0.6, step=1.1, depth=0.5, role='stone')
K.merlons([(5.6, WY0), (WX - 1.0, WY0)], WH, closed=False, w=0.6, h=0.6, step=1.1, depth=0.5, role='stone')
K.merlons([(-WX + 1.0, WY1), (WX - 1.0, WY1)], WH, closed=False, w=0.6, h=0.6, step=1.1, depth=0.5, role='stone')
for k, (cx, cy) in enumerate(((-WX, WY0), (WX, WY0), (WX, WY1), (-WX, WY1))):
    lathe(f'mkTurret{k}', M['mkStone'], [(1.3 * S, 0.0), (1.3 * S, 6.2 * S), (1.55 * S, 6.2 * S), (1.55 * S, 6.6 * S), (0.0, 6.6 * S)], PL.p(cx, cy, -0.2), segs=8)
    dome(f'mkTurretDome{k}', M['mkStone'], cx, cy, 6.35, 1.25, 1.3, segs=16)
    finial(f'mkTurretFinial{k}', M['mkStone'], cx, cy, 7.6, 0.8)

GY0, GY1 = -10.0, -6.5                               # the gateway
K.box('stone', -5.0, GY0, 5.0, GY1, -0.2, 9.5)
K.relief('carve', 0.0, GY0, 0.0, -1.0, -0.1, 0.25, [(-3.1, 0.0), (3.1, 0.0), (3.1, 8.4), (-3.1, 8.4)])
K.opening('shade', 0.0, GY0, 0.0, 4.6, 7.2, 0.0, -1.0, 'pointed', 0.8)
K.opening('dark', 0.0, GY0, 0.0, 2.0, 3.8, 0.0, -1.0, 'pointed', 0.9)
K.opening('dark', 0.0, GY1, 0.0, 2.6, 4.4, 0.0, 1.0, 'pointed', 0.4)
K.band('carve', [(-5.0, GY0), (5.0, GY0), (5.0, GY1), (-5.0, GY1)], 9.1, 9.5, 0.3)
K.merlons([(-4.2, GY0 + 0.35), (4.2, GY0 + 0.35)], 9.5, closed=False, w=0.6, h=0.7, step=1.0, depth=0.5, role='stone')
for sx in (-1.0, 1.0):
    lathe(f'mkGateTurret{int(sx)}', M['mkStone'], [(0.7 * S, 0.0), (0.7 * S, 11.0 * S), (0.9 * S, 11.0 * S), (0.9 * S, 11.3 * S), (0.0, 11.3 * S)], PL.p(sx * 4.6, GY0 + 0.4, -0.2), segs=8)
    chhatri(f'mkGateKiosk{int(sx)}', sx * 4.6, GY0 + 0.4, 11.1, a=0.55, h=1.4, base=False)

# ------------------------------------------------------------------ the tomb: platform, galleries, core, dome
TC = (0.0, 9.5)
cx, cy = TC
K.box('stone', cx - 12.5, cy - 12.5, cx + 12.5, cy + 12.5, -0.2, 1.5)
K.band('carve', [(cx - 12.5, cy - 12.5), (cx + 12.5, cy - 12.5), (cx + 12.5, cy + 12.5), (cx - 12.5, cy + 12.5)], 1.15, 1.5, 0.15)
for k in range(3):                                   # steps up from the court
    K.box('stone', cx - 3.0, cy - 12.5 - 1.6 + 0.5 * k, cx + 3.0, cy - 12.5 + 0.05, -0.2, 0.5 * (k + 1))
CORE = 5.5
K.box('stone', cx - CORE, cy - CORE, cx + CORE, cy + CORE, 1.4, 15.0)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)):
    for u in (-3.3, 0.0, 3.3):
        fx, fy = cx + nx * CORE - ny * u, cy + ny * CORE + nx * u
        if u == 0.0:
            K.opening('dark', fx, fy, 1.5, 1.6, 3.4, nx, ny, 'pointed', 0.3)
        else:
            K.opening('shade', fx, fy, 2.0, 1.4, 3.0, nx, ny, 'pointed', 0.25)
        K.opening('shade', fx, fy, 8.2, 1.2, 2.4, nx, ny, 'pointed', 0.25)
    for u in (-4.4, -2.2, 0.0, 2.2, 4.4):
        K.opening('shade', cx + nx * CORE - ny * u, cy + ny * CORE + nx * u, 12.6, 1.0, 1.6, nx, ny, 'pointed', 0.25)


def gallery(half, z0, z1, n, slab_out):
    for side in range(4):
        for k in range(n):
            t = -half + 2 * half * k / n
            x, y = ((t, -half), (half, t), (-t, half), (-half, -t))[side]
            K.box('stone', cx + x - 0.32, cy + y - 0.32, cx + x + 0.32, cy + y + 0.32, z0 - 0.05, z1 - 0.4)
            K.box('carve', cx + x - 0.5, cy + y - 0.5, cx + x + 0.5, cy + y + 0.5, z1 - 0.45, z1)
    core = [(cx - CORE, cy - CORE), (cx + CORE, cy - CORE), (cx + CORE, cy + CORE), (cx - CORE, cy + CORE)]
    K.band('stone', core, z1 - 0.02, z1 + 0.6, half - CORE + slab_out)
    edge = half + slab_out
    K.band('carve', [(cx - edge, cy - edge), (cx + edge, cy - edge), (cx + edge, cy + edge), (cx - edge, cy + edge)], z1 - 0.1, z1 + 0.35, 0.35)
    p = half + slab_out - 0.35
    K.merlons([(cx - p, cy - p), (cx + p, cy - p), (cx + p, cy + p), (cx - p, cy + p)], z1 + 0.6, closed=True, w=0.5, h=0.55, step=0.95, depth=0.35, role='stone')


gallery(10.0, 1.5, 6.6, 8, 0.6)
gallery(8.2, 7.2, 11.6, 7, 0.5)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        chhatri(f'mkRoofKiosk{int(sx)}{int(sy)}', cx + sx * 7.0, cy + sy * 7.0, 12.2, a=0.75, h=1.9, base=False)
K.band('carve', [(cx - CORE, cy - CORE), (cx + CORE, cy - CORE), (cx + CORE, cy + CORE), (cx - CORE, cy + CORE)], 14.6, 15.0, 0.35)
lathe('mkDrum', M['mkStone'], [(4.7 * S, 0.0), (4.7 * S, 1.5 * S), (0.0, 1.5 * S)], PL.p(cx, cy, 14.95), segs=32)
lathe('mkDrumRing', M['mkCarve'], [(5.0 * S, 0.0), (5.0 * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(cx, cy, 16.3), segs=32)
dome('mkDome', M['mkDomeStone'], cx, cy, 16.6, 4.75, 4.6, segs=48)
finial('mkDomeFinial', M['mkStone'], cx, cy, 21.1, 1.6)

# ------------------------------------------------------------------ Jam Nizamuddin II's tomb, roofless, banded with carving
JX, JY, JH, JT = -24.0, -18.0, 9.5, 1.4
K.box('stone', JX - 7.5, JY - 7.5, JX + 7.5, JY + 7.5, -0.2, 0.6)
K.box('stone', JX - 6.8, JY - 6.8, JX + 6.8, JY + 6.8, 0.5, 1.2)
K.box('carve', JX - 5.5, JY - 5.5, JX + 5.5, JY - 5.5 + JT, 1.1, JH)
K.box('carve', JX - 5.5, JY + 5.5 - JT, JX + 5.5, JY + 5.5, 1.1, JH)
K.box('carve', JX - 5.5, JY - 5.5 + JT, JX - 5.5 + JT, JY + 5.5 - JT, 1.1, JH - 0.05)
K.box('carve', JX + 5.5 - JT, JY - 5.5 + JT, JX + 5.5, JY + 5.5 - JT, 1.1, JH - 0.05)
JO = [(JX - 5.5, JY - 5.5), (JX + 5.5, JY - 5.5), (JX + 5.5, JY + 5.5), (JX - 5.5, JY + 5.5)]
for z in (2.6, 4.2, 6.0, 7.7):
    K.string_course('stone', JO, z, 0.22, 0.4)
K.cornice('stone', JO, JH + 0.1, 0.45, 0.7)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)):
    for u in (-3.6, -1.8, 1.8, 3.6):
        K.opening('shade', JX + nx * 5.5 - ny * u, JY + ny * 5.5 + nx * u, 4.6, 0.8, 1.2, nx, ny, 'pointed', 0.2)
K.opening('dark', JX, JY - 5.5, 1.2, 1.6, 3.0, 0.0, -1.0, 'pointed', 0.4)
K.opening('dark', JX + 5.5, JY, 1.2, 1.6, 3.0, 1.0, 0.0, 'pointed', 0.4)
K.box('stone', JX - 7.0, JY - 1.6, JX - 5.4, JY + 1.6, 4.6, 6.9)                  # the balcony window on the west
K.prism_y('carve', JY - 1.9, JY + 1.9, [(JX - 7.4, 6.85), (JX - 5.4, 6.85), (JX - 5.4, 7.6)])
K.box('carve', JX - 7.2, JY - 1.8, JX - 5.4, JY + 1.8, 4.3, 4.65)
K.opening('dark', JX - 7.0, JY, 5.0, 1.6, 1.5, -1.0, 0.0, 'pointed', 0.3)
K.box('stone', JX - 1.0, JY - 2.0, JX + 1.0, JY + 2.0, 1.1, 2.0)                  # the grave inside
K.prism_y('stone', JY - 1.8, JY + 1.8, [(JX - 0.6, 1.95), (JX + 0.6, 1.95), (JX, 2.5)])

# ------------------------------------------------------------------ the octagonal brick tomb with its blue tiles
BX, BY, BA, BH = 22.0, -18.0, 6.0, 8.6
K.solid('stone', octagon(BX, BY, 8.6), -0.2, 1.0)
K.solid('brick', octagon(BX, BY, BA), 0.9, BH)
OCT = octagon(BX, BY, BA)
K.band('blue', OCT, BH - 1.1, BH - 0.4, 0.06)
K.band('teal', OCT, 1.6, 1.9, 0.06)
K.band('brick', OCT, BH - 0.4, BH, 0.25)
K.merlons(octagon(BX, BY, BA - 0.1), BH, closed=True, w=0.5, h=0.55, step=1.0, depth=0.35, role='brick')
for k in range(8):
    a = math.pi / 4 * k
    nx, ny = math.cos(a), math.sin(a)
    fx, fy = BX + BA * nx, BY + BA * ny
    K.opening('blue', fx, fy, 2.3, 3.4, 4.9, nx, ny, 'pointed', 0.14)
    K.opening('shade', fx, fy, 2.6, 2.8, 4.3, nx, ny, 'pointed', 0.3)
    if k in (6, 0):
        K.opening('dark', fx, fy, 1.0, 1.4, 2.8, nx, ny, 'pointed', 0.4)
    else:
        K.opening('teal', fx, fy, 4.0, 0.9, 1.6, nx, ny, 'pointed', 0.36)
lathe('mkBrickDrum', M['mkBrick'], [(4.4 * S, 0.0), (4.4 * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(BX, BY, BH - 0.1), segs=8)
lathe('mkBrickDrumTiles', M['mkBlue'], [(4.46 * S, 0.0), (4.46 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(BX, BY, BH + 0.7), segs=8)
dome('mkBrickDome', M['mkBrick'], BX, BY, BH + 1.45, 4.5, 4.0, segs=40)
finial('mkBrickFinial', M['mkStone'], BX, BY, BH + 5.4, 1.3)

# ------------------------------------------------------------------ carved graves on their platforms, kiosks, paths
GRAVES = [(-6.0, -22.0, 8.0, 5.0), (6.0, -27.0, 6.0, 4.0), (-12.0, -32.0, 7.0, 4.5), (4.0, -36.0, 5.0, 4.0), (-36.0, 2.0, 5.0, 9.0),
          (34.0, 4.0, 5.0, 8.0), (-30.0, 16.0, 6.0, 5.0), (30.0, 17.0, 5.0, 5.0)]
for gx, gy, w, d in GRAVES:
    h = rng.uniform(0.6, 1.0)
    K.box('stone', gx - w / 2, gy - d / 2, gx + w / 2, gy + d / 2, -0.2, h)
    K.band('carve', [(gx - w / 2, gy - d / 2), (gx + w / 2, gy - d / 2), (gx + w / 2, gy + d / 2), (gx - w / 2, gy + d / 2)], h - 0.25, h, 0.1)
    n = max(1, int((w - 0.6) / 1.4))
    for k in range(n):
        x = gx - w / 2 + 0.3 + (w - 0.6) * (k + 0.5) / n
        L = min(2.2, d - 0.8) / 2
        K.box('stone', x - 0.45, gy - L, x + 0.45, gy + L, h - 0.05, h + 0.35)
        K.box('carve', x - 0.35, gy - L + 0.1, x + 0.35, gy + L - 0.1, h + 0.3, h + 0.65)
        K.prism_y('stone', gy - L + 0.15, gy + L - 0.15, [(x - 0.25, h + 0.6), (x + 0.25, h + 0.6), (x, h + 0.95)])
KIOSKS = ((-21.0, 3.0), (22.0, 3.0), (-6.0, -30.0))
for k, (x, y) in enumerate(KIOSKS):
    chhatri(f'mkKiosk{k}', x, y, 0.8)
slab('mkPath', M['mkSand'], [PL.xy(x, y) for x, y in ((-1.3, -46.0), (1.3, -46.0), (1.3, GY0 - 0.05), (-1.3, GY0 - 0.05))], G - 0.002, G + 0.0015, margin=0.006, ground=False)
slab('mkPath2', M['mkSand'], [PL.xy(x, y) for x, y in ((-16.4, -15.0), (-1.3, -15.0), (-1.3, -13.2), (-16.4, -13.2))], G - 0.002, G + 0.0015, margin=0.006, ground=False)
slab('mkPath3', M['mkSand'], [PL.xy(x, y) for x, y in ((1.3, -15.0), (13.4, -15.0), (13.4, -13.2), (1.3, -13.2))], G - 0.002, G + 0.0015, margin=0.006, ground=False)

# ------------------------------------------------------------------ thorn trees, people
KEEP = [(-WX - 2.5, GY0 - 1.0, WX + 2.5, WY1 + 2.5), (JX - 8.5, JY - 8.5, JX + 8.5, JY + 8.5), (BX - 9.5, BY - 9.5, BX + 9.5, BY + 9.5)]
KEEP += [(gx - w / 2 - 0.8, gy - d / 2 - 0.8, gx + w / 2 + 0.8, gy + d / 2 + 0.8) for gx, gy, w, d in GRAVES]
KEEP += [(x - 3.0, y - 3.0, x + 3.0, y + 3.0) for x, y in KIOSKS] + [(-2.5, -48.0, 2.5, GY0)]


def keep_clear(x, y, r):
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S
    return any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in KEEP)


THORN = ('#78804c', '#6a7344', '#868d57')
for k, (x, y, r) in enumerate(((-26.0, 29.0, 6.0), (26.0, 29.0, 6.0), (37.0, -8.0, 4.0), (-37.0, -7.0, 3.5), (14.0, -36.0, 4.5), (-22.0, -34.0, 4.0))):
    tx, ty = PL.xy(x, y)
    wood(area=(tx, ty, r * S), kind='broadleaf', size=0.06, cap=7, seed=70 + k, colours=THORN, avoid=keep_clear, gaps=0.3)
K.people([(-0.8, -14.0), (1.2, -19.0), (-0.5, -27.0), (-9.0, -16.0), (10.0, -14.5), (-16.0, -14.0), (16.0, -10.0), (-30.0, 6.0), (0.0, -3.0)],
         PL.people_scale(exaggerate=1.5), seed=1644)

K.build({'stone': M['mkStone'], 'carve': M['mkCarve'], 'shade': M['mkShade'], 'dark': M['mkDark'], 'brick': M['mkBrick'], 'blue': M['mkBlue'],
         'teal': M['mkTeal']})

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('makli-necropolis-thatta')

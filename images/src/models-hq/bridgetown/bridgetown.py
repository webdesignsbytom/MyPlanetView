# Bridgetown, Barbados, in the high-quality look (hq.py, parts.py), laid out in metres: the Parliament
# Buildings standing for the old town and its garrison. The West Wing of grey coral limestone, neo-Gothic,
# two storeys of pointed windows over an arcade, its parapet and corner pinnacles, the hipped roofs; the
# clock tower at its end with a clock on each face, the steep pyramid roof and the flag above; National
# Heroes Square's paving and palms in front, the Careenage's water along one edge with its boats, people.
# The ground is one piece with the base (ground_tile): the water runs out over the edge.
# Run: blender -b --factory-startup -P bridgetown.py -- bridgetown-1024.png 1024 bridgetown.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5410)
PL = Plan(0.06, origin=(2.0, 1.0))
S = PL.S
M['btCoral'] = masonry('btCoral', '#c9c3b6', '#a7a092', scale=36, rough=0.85, vary='#bdb7a9')
M['btTrim'] = material('btTrim', '#e4e0d6', 0.75, vary='#d9d4c9', vary_scale=9)
M['btRoof'] = banded(material('btRoof', '#9c3b30', 0.6, vary='#8c352b', vary_scale=10, bump=0.2, bump_scale=120, metallic=0.2), 'X', 1.0 / (0.45 * S), strength=0.3)
M['btPaving'] = masonry('btPaving', '#d3cbbb', '#b3aa98', scale=60, rough=0.75, vary='#c8bfae')
M['btQuay'] = material('btQuay', '#b8b1a3', 0.85, vary='#aaa395', vary_scale=14, bump=0.3, bump_scale=200)
M['btLawn'] = material('btLawn', '#74a84a', 0.9, vary='#699a43', vary_scale=8, bump=0.3, bump_scale=240)
M['btWater'] = material('btWater', '#2c7f8e', 0.08, vary='#378c9b', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)
M['btLeaf'] = material('btLeaf', '#4f8c37', 0.8, vary='#5d9a40', vary_scale=14)
M['btFlagBlue'] = material('btFlagBlue', '#1f3f8f', 0.7)
M['btFlagGold'] = material('btFlagGold', '#f1c232', 0.7)
M['trunk'] = material('btTrunk', '#8a6a48', 0.9)
Z0 = 0.06
WATER_Y = -15.0                 # the Careenage's quay edge
WATER = Z0 - 1.2                # its water, below the quay


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if my < WATER_Y:
        return 3
    if my < WATER_Y + 2.5:
        return 2
    if -16.0 < mx < 6.0 and WATER_Y + 4.0 < my < -9.5:
        return 1
    return 0


land = ground_tile(lambda x, y: (WATER if y / S + PL.oy < WATER_Y else Z0) * S, [M['btPaving'], M['btLawn'], M['btQuay'], M['btWater']], pick,
                   rings=340, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the West Wing: the arcade, the pointed windows, the parapet, the roofs
WX0, WX1, WY0, WY1 = -18.0, 14.0, -4.0, 7.0
Z1, Z2 = Z0 + 4.8, Z0 + 9.8
FRONT = [(WX0, WY0), (WX1, WY0), (WX1, WY1), (WX0, WY1)]
K.box('coral', WX0, WY0 + 2.6, WX1, WY1, Z0 - 0.3, Z2)
K.box('coral', WX0, WY0, WX1, WY0 + 2.6, Z1, Z2)
K.string_course('trim', FRONT, Z1, out=0.2, h=0.3)
K.string_course('trim', FRONT, Z2, out=0.3, h=0.4)
AW = (WX1 - WX0) / 10
for k in range(11):                                       # the arcade's piers
    x = WX0 + k * AW
    K.box('coral', x - 0.45, WY0, x + 0.45, WY0 + 0.9, Z0 - 0.3, Z1)
for k in range(10):
    cx = WX0 + (k + 0.5) * AW
    r = AW / 2 - 0.45
    for j in range(10):
        u0, u1 = cx - r + 2 * r * j / 10, cx - r + 2 * r * (j + 1) / 10
        um = (u0 + u1) / 2
        t = abs(um - cx) / r
        zc = Z0 + 3.0 + 1.3 * math.sqrt(max(0.0, 1.0 - t)) if t < 1.0 else Z0 + 3.0
        K.box('coral', u0, WY0, u1, WY0 + 0.9, zc, Z1)
    K.window(cx, WY0, Z1 + 1.0, 1.1, 2.4, 0.0, -1.0, 'pointed', frame='trim', sill=True)
for x in [WX0 + 2.0 + k * 3.2 for k in range(10)]:
    K.window(x, WY1, Z0 + 1.2, 1.0, 2.2, 0.0, 1.0, 'pointed', frame='trim', sill=True)
    K.window(x, WY1, Z1 + 1.0, 1.0, 2.4, 0.0, 1.0, 'pointed', frame='trim', sill=True)
for y in (WY0 + 3.5, WY1 - 2.0):
    K.window(WX0, y, Z1 + 1.0, 1.0, 2.4, -1.0, 0.0, 'pointed', frame='trim', sill=True)
K.merlons(FRONT, Z2 + 0.4, closed=True, w=0.6, h=0.6, step=1.4, depth=0.4, role='trim')
for x, y in FRONT:
    K.pinnacle(x, y, Z2 + 0.4, 2.6, 0.8, shaft='trim', top='trim', crockets=False)
K.hip('roof', WX0 + 0.6, WY0 + 0.6, WX1 - 0.6, WY1 - 0.6, Z2 + 0.4, 4.2, over=0.0)

# ------------------------------------------------------------------ the clock tower at the east end: four clocks, the pyramid roof, the flag
TX, TY, TW = WX1 + 2.6, -0.8, 5.4
ZT = Z0 + 21.0
K.box('coral', TX - TW / 2, TY - TW / 2, TX + TW / 2, TY + TW / 2, Z0 - 0.3, ZT)
for z in (Z1, Z2, ZT - 5.2):
    K.string_course('trim', [(TX - TW / 2, TY - TW / 2), (TX + TW / 2, TY - TW / 2), (TX + TW / 2, TY + TW / 2), (TX - TW / 2, TY + TW / 2)], z, out=0.2, h=0.3)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    fx, fy = TX + nx * TW / 2, TY + ny * TW / 2
    K.window(fx, fy, Z0 + 11.0, 0.9, 2.6, nx, ny, 'pointed', frame='trim', sill=True)
    K.opening('shade', fx, fy, ZT - 4.4, 1.2, 2.6, nx, ny, 'pointed', 0.5)
    c = PL.p(fx + nx * 0.08, fy + ny * 0.08, ZT - 7.2)
    face = cylinder(f'clock{nx}{ny}', M['btTrim'], 1.6 * S, 0.12 * S, Vector((0, 0, 0)), segs=32)
    face.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.atan2(ny, nx), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    ring = cylinder(f'clockRim{nx}{ny}', M['bronze'], 1.75 * S, 0.06 * S, Vector((0, 0, 0)), segs=32)
    ring.matrix_world = Matrix.Translation(c - Vector((nx, ny, 0)) * 0.03 * S) @ Matrix.Rotation(math.atan2(ny, nx), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    bar(f'hand{nx}{ny}a', M['shadow'], PL.p(fx + nx * 0.25, fy + ny * 0.25, ZT - 7.2), PL.p(fx + nx * 0.25, fy + ny * 0.25, ZT - 6.1), 0.12 * S)
    bar(f'hand{nx}{ny}b', M['shadow'], PL.p(fx + nx * 0.25, fy + ny * 0.25, ZT - 7.2), PL.p(fx + nx * 0.25 + ny * 0.8, fy + ny * 0.25 - nx * 0.8, ZT - 7.2), 0.12 * S)
K.merlons([(TX - TW / 2, TY - TW / 2), (TX + TW / 2, TY - TW / 2), (TX + TW / 2, TY + TW / 2), (TX - TW / 2, TY + TW / 2)], ZT, closed=True, w=0.5, h=0.5, step=1.1, depth=0.35, role='trim')
for sx in (-1, 1):
    for sy in (-1, 1):
        K.pinnacle(TX + sx * TW / 2, TY + sy * TW / 2, ZT, 2.4, 0.7, shaft='trim', top='trim', crockets=False)
K.hip('roof', TX - TW / 2 + 0.4, TY - TW / 2 + 0.4, TX + TW / 2 - 0.4, TY + TW / 2 - 0.4, ZT, 7.0, over=0.0)
p0 = PL.p(TX, TY, ZT + 7.0)
cylinder('flagPole', M['btTrim'], 0.07 * S, 4.0 * S, p0, segs=8)
for k, mat in enumerate(('btFlagBlue', 'btFlagGold', 'btFlagBlue')):
    K.box(mat, TX + 0.1 + k * 0.8, TY - 0.03, TX + 0.1 + (k + 1) * 0.8, TY + 0.03, ZT + 9.4, ZT + 10.9)

# ------------------------------------------------------------------ the quay wall, the square's palms, boats in the Careenage, people
QX = math.sqrt(max(0.0, ((PLINTH_R - 0.03) / S) ** 2 - (WATER_Y - PL.oy) ** 2))
K.box('quay', PL.ox - QX, WATER_Y - 0.45, PL.ox + QX, WATER_Y + 0.35, WATER - 0.5, Z0 + 0.03)
for k, (x, y, h) in enumerate(((-15.0, -8.0, 9.0), (-9.0, -12.0, 8.5), (2.0, -11.5, 9.5), (8.0, -9.0, 8.0), (-17.0, 9.0, 9.0))):
    K.palm(x, y, h, Z0, name=f'palm{k}')
for k, (bx, c) in enumerate(((-10.0, 'boatA'), (-1.0, 'boatB'), (9.0, 'boatA'))):
    hull = [(-3.0, 0.0), (-2.0, -1.0), (2.4, -1.0), (3.4, 0.0), (2.4, 1.0), (-2.0, 1.0)]
    by = WATER_Y - 2.4 - (k % 2) * 1.5
    K.solid(c, [(bx + x, by + y) for x, y in hull], WATER - 0.2, WATER + 0.9)
    K.box('trim', bx - 1.0, by - 0.6, bx + 1.2, by + 0.6, WATER + 0.9, WATER + 1.8)
K.people([(-6.0, -6.6, Z0), (-3.0, -7.5, Z0), (4.0, -6.0, Z0), (10.0, -12.0, Z0), (-12.0, -13.5, Z0), (13.0, -6.2, Z0)], PL.people_scale() * 0.8, seed=5410)
K.build({'coral': M['btCoral'], 'trim': M['btTrim'], 'roof': M['btRoof'], 'btFlagBlue': M['btFlagBlue'], 'btFlagGold': M['btFlagGold'],
         'quay': M['btQuay'], 'boatA': M['btTrim'], 'boatB': M['btFlagBlue'], 'palm': M['btLeaf'], 'shade': M['shadow'], 'glass': M['shadow']})

# turned so the arcaded front and the clock tower face the camera
R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('bridgetown')

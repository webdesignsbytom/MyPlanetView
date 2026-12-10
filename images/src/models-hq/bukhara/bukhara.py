# Bukhara's Po-i-Kalyan in the high-quality look (hq.py), laid out in metres: the Kalyan Minaret, the
# 46 m tower of baked brick tapering up in bands of patterned courses to its rotunda of sixteen arches
# under the stalactite cornice, joined by a bridge to the Kalyan Mosque: the great courtyard mosque
# with its galleries roofed in rows of little domes, the tall entrance portal on the square, and the
# turquoise dome over the mihrab beyond the courtyard; across the square the Mir-i-Arab Madrasa, its
# portal between two storeys of arched cells and its two blue domes; the brick-paved square, mulberry
# trees, the low houses of the old town round about, and people.
# Run: blender -b --factory-startup -P bukhara.py -- bukhara-1024.png 1024 bukhara.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1127)
M['bkBrick'] = banded(material('bkBrick', '#c9a06a', 0.85, vary='#bb915c', vary_scale=24, bump=0.2, bump_scale=260), 'Z', 380.0, 0.2)
M['bkBrick2'] = banded(material('bkBrick2', '#b88b55', 0.85, vary='#aa7e4b', vary_scale=24, bump=0.25, bump_scale=260), 'Z', 380.0, 0.25)
M['bkBand'] = banded(material('bkBand', '#ead1a0', 0.8, vary='#dcc391', vary_scale=40, bump=0.4, bump_scale=600), 'Z', 900.0, 0.4)
M['bkTurq'] = material('bkTurq', '#2ea6b8', 0.3, vary='#279aac', vary_scale=30, coat=0.4)
M['bkBlue'] = material('bkBlue', '#2b56a3', 0.3, vary='#264c92', vary_scale=30, coat=0.4)
M['bkTile'] = mosaic('bkTile', ((0.45, '#2b56a3'), (0.35, '#2ea6b8'), (0.12, '#f0ead8'), (0.08, '#e4b54a')), scale=160.0, mortar='#d8cdb6')
M['bkDark'] = material('bkDark', '#3a2b20', 0.75)
M['bkSquare'] = banded(material('bkSquare', '#d3c6ae', 0.85, vary='#c6b8a0', vary_scale=40, bump=0.15, bump_scale=300), 'X', 60.0, 0.12)
M['bkCourt'] = banded(material('bkCourt', '#ddd0b8', 0.8, vary='#d0c2a9', vary_scale=40, bump=0.15, bump_scale=300), 'X', 60.0, 0.12)
M['bkHouse'] = material('bkHouse', '#d8bf94', 0.95, vary='#cbb187', vary_scale=10, bump=0.3, bump_scale=140)
M['bkMulberry'] = material('bkMulberry', '#5d8f3a', 0.8, vary='#4f7f31', vary_scale=14, bump=0.4, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['bkSquare']

S = 0.0153              # metres to the tile's units
Z0 = G + 0.002
CX0, CY0 = -14.0, 0.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


BEFORE = set(bpy.data.objects)
brick, brick2, tile, turq = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN = []
DOMES = []


def cornice(x0, y0, x1, y1, z, t=1.2, out=0.3):
    """A moulded band round the top of a block's outer walls only (never across a courtyard)."""
    box(brick2, x0 - out, y0 - out, x1 + out, y0 + t, z - 0.6, z + 0.6)
    box(brick2, x0 - out, y1 - t, x1 + out, y1 + out, z - 0.6, z + 0.6)
    box(brick2, x0 - out, y0 + t - 0.05, x0 + t, y1 - t + 0.05, z - 0.6, z + 0.6)
    box(brick2, x1 - t, y0 + t - 0.05, x1 + out, y1 - t + 0.05, z - 0.6, z + 0.6)


def window(x, y, z, w, h, n, shape='pointed'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def little_dome(x, y, z, r, mat='bkBrick2'):
    DOMES.append((x, y, z, r, mat))


def dome(name, x, y, z, r, h, mat, drum=0.0, drum_mat=None):
    if drum:
        cylinder(name + 'Drum', drum_mat or M['bkBrick'], r * 1.02 * S, drum * S, P(x, y, z), segs=48)
        for k in range(16):
            a = 2 * math.pi * (k + 0.5) / 16
            window(x + r * 1.02 * math.cos(a), y + r * 1.02 * math.sin(a), z + drum * 0.2, 1.0, drum * 0.55, (math.cos(a), math.sin(a)))
        z += drum
    prof = [(r * math.cos(math.radians(a)) * S, h * math.sin(math.radians(a)) * S) for a in range(0, 91, 6)]
    prof[-1] = (0.0, h * S)
    lathe(name, mat, prof, P(x, y, z), segs=48, smooth=True)
    cylinder(name + 'Tip', M['gold'], 0.18 * S, 2.6 * S, P(x, y, z + h - 0.2), segs=8)


def pishtaq(cx, cy, n, width, depth, height, arch_w, arch_h, turrets=True):
    """A portal: a tall block whose face carries a pointed niche framed in tiles, corner turrets."""
    tx, ty = -n[1], n[0]
    hw, hd = width / 2, depth / 2
    pts = [(cx + tx * u + n[0] * v, cy + ty * u + n[1] * v) for u, v in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))]
    prism(brick, pts, 0.0, height)
    fx, fy = cx + n[0] * hd, cy + n[1] * hd
    frame = [(fx + tx * u + n[0] * 0.12, fy + ty * u + n[1] * 0.12) for u in (-arch_w / 2 - 1.6, arch_w / 2 + 1.6)]
    pts2 = [(frame[0][0] - n[0] * 0.3, frame[0][1] - n[1] * 0.3), (frame[1][0] - n[0] * 0.3, frame[1][1] - n[1] * 0.3), frame[1], frame[0]]
    prism(tile, pts2, 0.0, arch_h + 3.4)
    window(fx + n[0] * 0.25, fy + n[1] * 0.25, 0.0, arch_w, arch_h, n, 'pointed')
    window(fx + n[0] * 0.3, fy + n[1] * 0.3, 0.0, arch_w * 0.38, arch_h * 0.38, n, 'pointed')
    box_band = [(fx + tx * u + n[0] * 0.15, fy + ty * u + n[1] * 0.15) for u in (-hw, hw)]
    prism(tile, [(box_band[0][0] - n[0] * 0.3, box_band[0][1] - n[1] * 0.3), (box_band[1][0] - n[0] * 0.3, box_band[1][1] - n[1] * 0.3), box_band[1], box_band[0]], height - 2.6, height - 0.6)
    if turrets:
        for s_ in (-1, 1):
            x, y = fx + tx * s_ * (hw - 0.6), fy + ty * s_ * (hw - 0.6)
            cylinder(f'guldasta{cx:.0f}{cy:.0f}{s_}', M['bkBrick'], 1.1 * S, (height + 2.4) * S, P(x, y, 0.0), segs=16)
            lathe(f'guldastaTop{cx:.0f}{cy:.0f}{s_}', M['bkTurq'], [(1.3 * S, 0.0), (1.3 * S, 0.6 * S), (0.0, 2.2 * S)], P(x, y, height + 2.4), segs=16, smooth=True)


# ------------------------------------------------------------------ the Kalyan Mosque
MX0, MX1, MY0, MY1 = -96.0, -26.0, -46.0, 46.0
CXa, CXb, CYa, CYb = -78.0, -40.0, -31.0, 31.0          # the courtyard
WH = 10.5
box(brick, MX0, MY0, MX1, CYa, 0.0, WH)                  # the south galleries
box(brick, MX0, CYb, MX1, MY1, 0.0, WH)                  # north
box(brick, MX0, CYa - 0.2, CXa, CYb + 0.2, 0.0, WH)      # west
box(brick, CXb, CYa - 0.2, MX1, CYb + 0.2, 0.0, WH)      # east
cornice(MX0, MY0, MX1, MY1, WH)
for x in range(int(MX0) + 5, int(MX1) - 2, 6):           # the galleries' little domes
    for y in list(range(int(MY0) + 4, int(CYa), 6)) + list(range(int(CYb) + 4, int(MY1) - 1, 6)):
        little_dome(x, y, WH + 0.6, 2.2)
for y in range(int(CYa) + 3, int(CYb), 6):
    for x in list(range(int(MX0) + 5, int(CXa) - 1, 6)) + list(range(int(CXb) + 4, int(MX1) - 1, 6)):
        if not (abs(y) < 14 and (x < CXa or x > MX1 - 14)):
            little_dome(x, y, WH + 0.6, 2.2)
for y in [CYa + 2.6 + 4.2 * k for k in range(int((CYb - CYa - 3.0) / 4.2) + 1)]:       # the arcades facing the courtyard
    window(CXb, y, 0.0, 2.6, 6.2, (-1, 0))
    if abs(y) > 11:
        window(CXa, y, 0.0, 2.6, 6.2, (1, 0))
for x in [CXa + 2.6 + 4.2 * k for k in range(9)]:
    window(x, CYa, 0.0, 2.6, 6.2, (0, 1))
    window(x, CYb, 0.0, 2.6, 6.2, (0, -1))
for y in range(int(MY0) + 6, int(MY1) - 4, 8):           # blind niches on the outer walls
    if abs(y) > 14:
        window(MX1, y, 2.0, 2.2, 5.0, (1, 0))
    window(MX0, y, 2.0, 2.2, 5.0, (-1, 0))
for x in range(int(MX0) + 6, int(MX1) - 2, 8):
    window(x, MY0, 2.0, 2.2, 5.0, (0, -1))
    window(x, MY1, 2.0, 2.2, 5.0, (0, 1))
pishtaq(MX1 + 4.0, 0.0, (1, 0), 26.0, 9.0, 27.0, 12.0, 19.0)              # the entrance portal on the square
pishtaq(CXa + 4.5, 0.0, (1, 0), 22.0, 9.0, 23.0, 10.0, 16.0)              # the maqsura's portal facing the court
box(brick, CXa - 14.0, -11.0, CXa, 11.0, 0.0, 17.0)                       # the maqsura and its dome
dome('maqsura', CXa - 7.0, 0.0, 17.0, 9.2, 10.5, M['bkTurq'], drum=5.5)
slab('court', M['bkCourt'], [P(CXa, CYa, 0).to_2d(), P(CXb, CYa, 0).to_2d(), P(CXb, CYb, 0).to_2d(), P(CXa, CYb, 0).to_2d()], Z0 - 0.0015, Z0 + 0.0008)
for k, (x, y) in enumerate(((-59.0, 2.0),)):                              # the little octagonal kiosk in the court
    cylinder('kiosk', M['bkBrick'], 2.6 * S, 4.0 * S, P(x, y, 0.0), segs=8)
    lathe('kioskTop', M['bkTurq'], [(2.9 * S, 0.0), (2.6 * S, 1.0 * S), (0.0, 3.0 * S)], P(x, y, 4.0), segs=24, smooth=True)

# ------------------------------------------------------------------ the Kalyan Minaret and its bridge
KX, KY = -14.0, 41.0
lathe('minaret', M['bkBrick'], [(4.6 * S, 0.0), (4.3 * S, 8.0 * S), (3.9 * S, 18.0 * S), (3.5 * S, 28.0 * S), (3.25 * S, 34.0 * S)], P(KX, KY, 0.0), segs=48)
for k, z in enumerate((5.0, 9.5, 14.0, 18.5, 23.0, 27.5)):                 # the bands of patterned courses
    r = 4.6 - 1.35 * z / 34.0
    cylinder(f'band{k}', M['bkBand'], (r + 0.06) * S, 2.2 * S, P(KX, KY, z), segs=48, r2=(r + 0.02) * S)
cylinder('turqBand', M['bkTurq'], 3.36 * S, 1.2 * S, P(KX, KY, 31.6), segs=48, r2=3.3 * S)
cylinder('rotunda', M['bkBrick'], 3.25 * S, 4.6 * S, P(KX, KY, 34.0), segs=48)
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    window(KX + 3.25 * math.cos(a), KY + 3.25 * math.sin(a), 34.6, 1.0, 3.4, (math.cos(a), math.sin(a)), 'round')
lathe('cornice', M['bkBand'], [(3.25 * S, 0.0), (3.6 * S, 0.5 * S), (3.7 * S, 0.9 * S), (4.1 * S, 1.4 * S), (4.25 * S, 2.0 * S)], P(KX, KY, 38.6), segs=48)
cylinder('crown', M['bkBrick2'], 4.1 * S, 1.6 * S, P(KX, KY, 40.6), segs=48, r2=3.8 * S)
lathe('cap', M['bkBrick'], [(2.6 * S, 0.0), (2.4 * S, 1.2 * S), (1.4 * S, 2.6 * S), (0.0, 3.2 * S)], P(KX, KY, 42.2), segs=32, smooth=True)
bmesh_bridge = bmesh.new()
add_prism(bmesh_bridge, [bmesh_bridge.verts.new(P(x, y, 11.5)) for x, y in ((MX1 - 1.0, KY - 1.3), (KX - 3.0, KY - 1.3), (KX - 3.0, KY + 1.3), (MX1 - 1.0, KY + 1.3))],
          [bmesh_bridge.verts.new(P(x, y, 14.5)) for x, y in ((MX1 - 1.0, KY - 1.3), (KX - 3.0, KY - 1.3), (KX - 3.0, KY + 1.3), (MX1 - 1.0, KY + 1.3))])
finish('bridge', bmesh_bridge, M['bkBrick2'], smooth_sides=False)
window((MX1 + KX) / 2 - 1.5, KY - 1.3, 11.5, 2.6, 2.4, (0, -1), 'round')

# ------------------------------------------------------------------ the Mir-i-Arab Madrasa
AX0, AX1, AY0, AY1 = 10.0, 68.0, -38.0, 38.0
ax0, ax1, ay0, ay1 = 26.0, 54.0, -24.0, 24.0            # its courtyard
AH = 12.5
box(brick, AX0, AY0, AX1, ay0, 0.0, AH)
box(brick, AX0, ay1, AX1, AY1, 0.0, AH)
box(brick, AX0, ay0 - 0.2, ax0, ay1 + 0.2, 0.0, AH)
box(brick, ax1, ay0 - 0.2, AX1, ay1 + 0.2, 0.0, AH)
cornice(AX0, AY0, AX1, AY1, AH)
for y in [-34.0 + 4.0 * k for k in range(18)]:           # the front's two storeys of arched niches
    if abs(y) > 12.0:
        for z in (0.8, 6.8):
            window(AX0, y, z, 2.4, 4.6, (-1, 0))
for y in [ay0 + 2.5 + 4.0 * k for k in range(12)]:       # the cells round the courtyard
    for z in (0.5, 6.5):
        window(ax0, y, z, 2.2, 4.4, (1, 0))
        window(ax1, y, z, 2.2, 4.4, (-1, 0))
for x in [ax0 + 2.6 + 4.0 * k for k in range(7)]:
    for z in (0.5, 6.5):
        window(x, ay0, z, 2.2, 4.4, (0, 1))
        window(x, ay1, z, 2.2, 4.4, (0, -1))
for x in range(int(AX0) + 4, int(AX1), 6):
    window(x, AY0, 1.5, 1.8, 4.0, (0, -1))
    window(x, AY1, 1.5, 1.8, 4.0, (0, 1))
pishtaq(AX0 - 3.5, 0.0, (-1, 0), 24.0, 8.0, 25.0, 11.0, 17.5)
pishtaq(ax1 - 4.0, 0.0, (-1, 0), 16.0, 7.0, 17.0, 8.0, 12.0, turrets=False)
for s_ in (-1, 1):
    dome(f'madrasaDome{s_}', 18.5, s_ * 21.0, AH + 0.5, 6.4, 8.2, M['bkTurq'], drum=5.0)
    cylinder(f'cornerTower{s_}', M['bkBrick'], 2.2 * S, (AH + 4.0) * S, P(AX0 - 0.2, s_ * (AY1 - 0.2), 0.0), segs=20)
    lathe(f'cornerTop{s_}', M['bkTurq'], [(2.5 * S, 0.0), (2.3 * S, 0.8 * S), (0.0, 3.0 * S)], P(AX0 - 0.2, s_ * (AY1 - 0.2), AH + 4.0), segs=20, smooth=True)
slab('mcourt', M['bkCourt'], [P(ax0, ay0, 0).to_2d(), P(ax1, ay0, 0).to_2d(), P(ax1, ay1, 0).to_2d(), P(ax0, ay1, 0).to_2d()], Z0 - 0.0015, Z0 + 0.0008)

# ------------------------------------------------------------------ the little domes, all as one mesh
for x, y, z, r, mat in DOMES:
    q = P(x, y, z)
    bmesh.ops.create_cone(brick2, cap_ends=True, cap_tris=False, segments=14, radius1=r * S, radius2=r * S, depth=0.8 * S, matrix=Matrix.Translation(q + Vector((0, 0, 0.4 * S))))
    for j in range(4):
        a0, a1 = math.radians(j * 22.5), math.radians((j + 1) * 22.5)
        bmesh.ops.create_cone(brick2, cap_ends=True, cap_tris=False, segments=14, radius1=r * math.cos(a0) * S, radius2=r * math.cos(a1) * S,
                              depth=r * 0.8 * (math.sin(a1) - math.sin(a0)) * S,
                              matrix=Matrix.Translation(q + Vector((0, 0, (0.8 + r * 0.8 * (math.sin(a0) + math.sin(a1)) / 2) * S))))

finish('brick', brick, M['bkBrick'], smooth_sides=False)
finish('brick2', brick2, M['bkBrick2'], smooth_sides=False)
finish('tiles', tile, M['bkTile'], smooth_sides=False)
windows('openings', M['bkDark'], WIN, depth=0.4 * S)

# ------------------------------------------------------------------ the old town round about, trees, people
hb = bmesh.new()
PLACED = []
for k in range(160):
    x, y = rng.uniform(-110.0, 100.0), rng.uniform(-110.0, 110.0)
    w, d = rng.uniform(8.0, 14.0), rng.uniform(8.0, 14.0)
    corners = [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)]
    if max(rad(cx, cy) for cx, cy in corners) > RC - 2.0:
        continue
    if (MX0 - 8 < x + w / 2 and x - w / 2 < AX1 + 8 and min(MY0, AY0) - 8 < y + d / 2 and y - d / 2 < max(MY1, AY1) + 8):
        continue
    if MX1 - 12 < x + w / 2 and x - w / 2 < AX0 + 14 and y < 0:      # the square runs on south, open
        continue
    if any(abs(x - hx) < (w + hw_) / 2 + 3 and abs(y - hy) < (d + hd_) / 2 + 3 for hx, hy, hw_, hd_ in PLACED):
        continue
    PLACED.append((x, y, w, d))
    h = rng.uniform(4.0, 7.5)
    box(hb, x - w / 2, y - d / 2, x + w / 2, y + d / 2, 0.0, h)
    box(hb, x - w / 2, y - d / 2, x + w / 2, y - d / 2 + 0.5, h - 0.1, h + 0.7)
finish('houses', hb, M['bkHouse'], bevel=0.1 * S, smooth_sides=False)
LEAF = []
for k, (x, y) in enumerate(((-12.0, -30.0), (-4.0, -44.0), (-16.0, -52.0), (-2.0, -64.0), (-60.0, 20.0), (-55.0, -18.0), (40.0, 14.0), (36.0, -12.0))):
    cylinder(f'trunk{k}', M['trunk'], 0.4 * S, 3.5 * S, P(x, y, 0.0), segs=8)
    for j in range(5):
        q = P(x + rng.uniform(-2.0, 2.0), y + rng.uniform(-2.0, 2.0), 5.0 + rng.uniform(0.0, 1.6))
        LEAF.append(((q.x, q.y, q.z), rng.uniform(1.9, 2.6) * S, 0.85))
blob_cloud('mulberries', M['bkMulberry'], LEAF, subdivisions=2)
SC = 1.75 * S / 0.075 * 1.5
for k in range(26):
    x, y = rng.uniform(-22.0, 6.0), rng.uniform(-70.0, 32.0)
    if abs(x - KX) < 6 and abs(y - KY) < 6:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(-40.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('bukhara')

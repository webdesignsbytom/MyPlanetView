# Koutammakou, Togo, in the high-quality look (hq.py, parts.py), laid out in metres: a takienta, the
# two-storey tower house of the Batammariba, standing for the land. Its round towers of red laterite earth
# joined by the walls of the rooms below, the flat earthen terrace over them where the family works and
# sleeps, the granary towers capped with conical thatch, the little doorway, the forked log for a ladder;
# the swept yard round it, a millet field, the savanna's dry grass, shea trees and a baobab, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P koutammakou.py -- koutammakou-1024.png 1024 koutammakou.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5406)
PL = Plan(0.118, origin=(0.5, 0.5))
S = PL.S
M['ktMud'] = material('ktMud', '#a9683e', 0.9, vary='#9a5c35', vary_scale=8, bump=0.35, bump_scale=140)
M['ktMudLight'] = material('ktMudLight', '#bb7c4f', 0.9, vary='#ad7045', vary_scale=8, bump=0.3, bump_scale=140)
M['ktThatch'] = banded(material('ktThatch', '#b99a5c', 0.95, vary='#a98a4f', vary_scale=10, bump=0.6, bump_scale=120), 'Z', 1.0 / (0.25 * S), strength=0.3)
M['ktYard'] = material('ktYard', '#b7835a', 0.93, vary='#a97650', vary_scale=14, bump=0.4, bump_scale=300)
M['ktGrass'] = material('ktGrass', '#b5aa62', 0.92, vary='#a49a55', vary_scale=7, bump=0.4, bump_scale=220)
M['ktMillet'] = material('ktMillet', '#8f9a48', 0.9, vary='#828c3f', vary_scale=8, bump=0.4, bump_scale=90)
M['ktWood'] = material('ktWood', '#6b5139', 0.85)
M['ktBark'] = material('ktBark', '#8d7f6d', 0.9, vary='#7e705f', vary_scale=14, bump=0.5, bump_scale=150)
M['ktLeaf'] = material('ktLeaf', '#5f8a3a', 0.85, vary='#547c33', vary_scale=10, bump=0.3, bump_scale=90)
Z0 = 0.05


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if math.hypot(mx / 1.15, my) < 7.6:
        return 1
    if 5.6 < mx < 12.0 and 3.6 < my < 10.4:
        return 2
    return 0


land = ground_tile(lambda x, y: Z0 * S, [M['ktGrass'], M['ktYard'], M['ktMillet']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the house: the towers round the rooms, the terrace, the granaries' thatch
TOWERS = [(-3.4, -2.2, 1.45, 5.0, True), (0.6, -3.6, 1.2, 4.4, False), (3.8, -1.4, 1.5, 5.4, True), (3.0, 2.8, 1.3, 4.6, False), (-1.2, 3.6, 1.35, 5.2, True), (-4.0, 1.2, 1.1, 4.2, False)]
RING = [(x, y) for x, y, *_ in TOWERS]
ZT = Z0 + 3.0                                   # the terrace
K.solid('mud', RING, Z0 - 0.3, ZT)
K.solid('light', offset_outline(RING, -0.2), ZT, ZT + 0.12)
K.band('mud', RING, ZT, ZT + 0.55, 0.25)
for k, (x, y, r, h, granary) in enumerate(TOWERS):
    lathe(f'tower{k}', M['ktMud'], [(r * S, 0.0), (r * 0.97 * S, h * 0.55 * S), (r * 0.88 * S, h * S), (0.0, h * S)], PL.p(x, y, Z0 - 0.3), segs=28, smooth=True)
    lathe(f'towerLip{k}', M['ktMudLight'], [(r * 0.92 * S, 0.0), (r * 0.92 * S, 0.18 * S), (0.0, 0.18 * S)], PL.p(x, y, Z0 - 0.3 + h), segs=28)
    if granary:
        lathe(f'thatch{k}', M['ktThatch'], [(r * 1.18 * S, 0.0), (r * 1.1 * S, 0.25 * S), (0.0, 2.6 * S)], PL.p(x, y, Z0 - 0.3 + h - 0.1), segs=24, smooth=True)
        lathe(f'thatchKnob{k}', M['ktThatch'], [(0.18 * S, 0.0), (0.16 * S, 0.5 * S), (0.0, 0.7 * S)], PL.p(x, y, Z0 - 0.3 + h + 2.4), segs=10)
    else:
        lathe(f'towerTop{k}', M['ktMudLight'], [(r * 0.86 * S, 0.0), (r * 0.6 * S, 0.5 * S), (0.0, 0.6 * S)], PL.p(x, y, Z0 - 0.3 + h + 0.18), segs=24, smooth=True)
# the doorway between the two front towers, the little windows, the forked-log ladder to the terrace
(ax, ay), (bx, by) = RING[0], RING[1]
mx, my = (ax + bx) / 2, (ay + by) / 2
L = math.hypot(bx - ax, by - ay)
nx, ny = (by - ay) / L, -(bx - ax) / L
if nx * mx + ny * my < 0:
    nx, ny = -nx, -ny
K.opening('shade', mx, my, Z0, 0.9, 1.5, nx, ny, 'round', 0.5)
for k, (x, y, r, h, granary) in enumerate(TOWERS):
    a = math.atan2(y - 0.0, x - 0.0)
    K.opening('shade', x + r * math.cos(a), y + r * math.sin(a), Z0 + 3.6, 0.3, 0.35, math.cos(a), math.sin(a), 'rect', 0.3)
lx, ly = mx + nx * 2.6, my + ny * 2.6
bar('ladder', M['ktWood'], PL.p(lx, ly, Z0), PL.p(mx + nx * 0.5 + 1.2, my + ny * 0.5, ZT + 0.6), 0.28 * S)
for k in range(5):
    t = (k + 1) / 6
    px, py = lx + (mx + nx * 0.5 + 1.2 - lx) * t, ly + (my + ny * 0.5 - ly) * t
    K.box('wood', px - 0.18, py - 0.18, px + 0.18, py + 0.18, Z0 + (ZT + 0.6 - Z0) * t - 0.08, Z0 + (ZT + 0.6 - Z0) * t + 0.05)

# ------------------------------------------------------------------ the millet in its rows, shea trees and a baobab, people
for i in range(8):
    for j in range(8):
        x, y = 6.1 + i * 0.8 + rng.uniform(-0.12, 0.12), 4.1 + j * 0.8 + rng.uniform(-0.12, 0.12)
        if math.hypot(x - 0.5, y - 0.5) < 11.6:
            K.blob('millet', x, y, Z0 + 0.6, 0.26, 2.6)
for k, (x, y) in enumerate(((1.0, 10.4), (-5.6, 8.4), (9.4, -5.6))):
    p = PL.p(x, y, Z0)
    tree(f'shea{k}', p.x, p.y, h=0.56, r=0.2, z=p.z, mat='ktLeaf')
TX, TY = -8.6, 2.4
lathe('baobab', M['ktBark'], [(1.3 * S, 0.0), (1.2 * S, 1.6 * S), (0.85 * S, 4.4 * S), (0.5 * S, 5.6 * S), (0.0, 5.7 * S)], PL.p(TX, TY, Z0 - 0.2), segs=18, smooth=True)
crown = []
for k in range(6):
    a = 2 * math.pi * k / 6 + 0.3
    p0 = PL.p(TX, TY, Z0 + 5.0)
    p1 = PL.p(TX + 1.9 * math.cos(a), TY + 1.9 * math.sin(a), Z0 + 6.4)
    bar(f'baobabBranch{k}', M['ktBark'], p0, p1, 0.4 * S)
    crown.append((p1 + Vector((0, 0, 0.4 * S)), 1.05 * S, 0.6))
blob_cloud('baobabCrown', M['ktLeaf'], crown, subdivisions=2)
K.people([(mx + nx * 1.6 - 0.8, my + ny * 1.6, Z0), (-6.5, -4.5, Z0), (1.0, 1.0, ZT + 0.1)], PL.people_scale() * 0.6, seed=5406)
K.build({'mud': M['ktMud'], 'light': M['ktMudLight'], 'wood': M['ktWood'], 'millet': M['ktMillet'], 'shade': M['shadow'], 'trim': M['ktMudLight'], 'glass': M['shadow']})

# turned so the doorway and the ladder look to the camera
R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('koutammakou')

# Edinburgh's Scott Monument in the high-quality look (hq.py), laid out in metres: the Victorian Gothic
# spire of blackened sandstone, 61 m tall, on its stepped plinth in East Princes Street Gardens: the open
# canopy of four great pointed arches between clustered corner piers, crocketed gables over the arches,
# flying buttresses from the diagonal corner piers, then four stages narrowing upwards, each with its
# pointed openings, gallery, gables and a crowd of pinnacles, to the spire and its finial; the paved
# terrace with its railing, lawns, paths and trees round it, and a tram on Princes Street behind.
# The marble statue of Scott and his dog under the canopy is sculpture and is left out.
# Run: blender -b --factory-startup -P scott-monument.py -- scott-monument-1024.png 1024 scott-monument.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1840)
M['smStone'] = material('smStone', '#4d4741', 0.85, vary='#3c3732', vary_scale=22, bump=0.35, bump_scale=260)
M['smStoneLight'] = material('smStoneLight', '#665d54', 0.85, vary='#544c44', vary_scale=22, bump=0.35, bump_scale=260)
M['smDark'] = material('smDark', '#1c1a19', 0.9)
M['smFlags'] = material('smFlags', '#b9ad98', 0.8, vary='#a89c86', vary_scale=40, bump=0.25, bump_scale=300)
M['smRoad'] = material('smRoad', '#58585d', 0.85, vary='#4d4d52', vary_scale=70, bump=0.2, bump_scale=400)
M['smIron'] = material('smIron', '#23262a', 0.5, metallic=0.4)
M['smTram'] = material('smTram', '#f2f2ef', 0.35)
M['smTramRed'] = material('smTramRed', '#a8232a', 0.4)
bpy.data.objects['turf'].data.materials[0] = M['lawn']

S = 0.031               # metres to the tile's units
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S
FACES = ((0, -1), (1, 0), (0, 1), (-1, 0))


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def at(n, u, d, z):
    return P(u, n[1] * d, z) if n[0] == 0 else P(n[0] * d, u, z)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def sq(bm, h, z0, z1, cx=0.0, cy=0.0):
    box(bm, cx - h, cy - h, cx + h, cy + h, z0, z1)


def face_prism(bm, n, pts, d0, d1):
    add_prism(bm, [bm.verts.new(at(n, u, d0, z)) for u, z in pts], [bm.verts.new(at(n, u, d1, z)) for u, z in pts])


def pointed(a, zs, n=10):
    left = [(a - 2 * a * math.cos(math.radians(60.0 * k / n)), zs + 2 * a * math.sin(math.radians(60.0 * k / n))) for k in range(n + 1)]
    right = [(-a + 2 * a * math.cos(math.radians(60.0 - 60.0 * k / n)), zs + 2 * a * math.sin(math.radians(60.0 - 60.0 * k / n))) for k in range(1, n + 1)]
    return left + right


BEFORE = set(bpy.data.objects)
stone, light, spires, iron = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN, FIN, CROCK = [], [], []


def spire(cx, cy, z0, w, h):
    hw = w / 2
    base = [spires.verts.new(P(cx + dx, cy + dy, z0)) for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw))]
    top = spires.verts.new(P(cx, cy, z0 + h))
    for k in range(4):
        spires.faces.new((base[k], base[(k + 1) % 4], top))
    spires.faces.new(list(reversed(base)))
    for k in range(4):                                              # crockets up the spire's edges
        for f in (0.3, 0.55, 0.8):
            q = P(cx + (base[k].co.x / S - cx) * (1 - f), cy + (base[k].co.y / S - cy) * (1 - f), z0 + h * f)
            CROCK.append(((q.x, q.y, q.z), w * 0.16 * S, 1.0))
    q = P(cx, cy, z0 + h + w * 0.18)
    FIN.append(((q.x, q.y, q.z), w * 0.22 * S, 1.2))


def pinnacle(cx, cy, z0, h, w):
    sq(light, w / 2, z0, z0 + 0.5 * h, cx, cy)
    sq(stone, w * 0.62, z0 + 0.5 * h, z0 + 0.5 * h + 0.3, cx, cy)
    spire(cx, cy, z0 + 0.5 * h + 0.3, w * 1.05, 0.5 * h - 0.3)


def gable(n, d, hw, z0, z1, th=0.7, rose=None):
    pts = [(-hw, z0), (hw, z0), (0.0, z1)]
    face_prism(stone, n, pts, d, d + th)
    for f in [k / 7.0 for k in range(1, 7)]:
        for s in (-1, 1):
            q = at(n, s * hw * (1 - f), d + th * 0.5, z0 + (z1 - z0) * f + 0.3)
            CROCK.append(((q.x, q.y, q.z), 0.32 * S * (hw / 4.0) ** 0.5, 1.0))
    q = at(n, 0.0, d + th * 0.5, z1 + 0.5)
    FIN.append(((q.x, q.y, q.z), 0.5 * S * (hw / 4.0) ** 0.5, 1.3))
    if rose:
        q = at(n, 0.0, d + th, rose[0])
        WIN.append((q.x, q.y, q.z, rose[1] * S, rose[1] * S, n, 'round'))


def opening(n, d, u, z, w, h, shape='pointed'):
    q = at(n, u, d, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


# ------------------------------------------------------------------ the plinth and its railing
for h, z0, z1 in ((14.0, 0.0, 0.8), (13.2, 0.8, 1.6), (12.4, 1.6, 2.4)):
    sq(light, h, z0, z1)
for n in FACES:
    face_prism(iron, n, [(-15.6, 0.0), (15.6, 0.0), (15.6, 1.1), (-15.6, 1.1)], 15.45, 15.6)
    for k in range(-7, 8):
        q0, q1 = at(n, k * 2.2, 15.52, 0.0), at(n, k * 2.2, 15.52, 1.45)
        bar(f'rail{n}{k}', M['smIron'], q0, q1, 0.16 * S)

# ------------------------------------------------------------------ the canopy: four corner piers, four pointed arches
for sx in (-1, 1):
    for sy in (-1, 1):
        box(stone, sx * 4.5, sy * 4.5, sx * 8.0, sy * 8.0, 2.4, 18.0)
        box(light, sx * 4.2, sy * 4.2, sx * 8.3, sy * 8.3, 2.4, 3.6)
        box(stone, sx * 10.0, sy * 10.0, sx * 12.2, sy * 12.2, 2.4, 13.4)       # the diagonal buttress piers
        box(light, sx * 9.8, sy * 9.8, sx * 12.4, sy * 12.4, 13.4, 13.9)
        pinnacle(sx * 11.1, sy * 11.1, 13.9, 7.5, 1.8)
        bar(f'flyer{sx}{sy}', M['smStone'], P(sx * 10.4, sy * 10.4, 12.6), P(sx * 7.6, sy * 7.6, 16.8), 1.0 * S)
        bar(f'flyerlow{sx}{sy}', M['smStone'], P(sx * 10.2, sy * 10.2, 7.0), P(sx * 7.9, sy * 7.9, 9.0), 0.8 * S)
        pinnacle(sx * 6.25, sy * 6.25, 19.0, 13.0, 2.6)                          # the corner clusters
        pinnacle(sx * 7.7, sy * 4.6, 19.0, 7.5, 1.2)
        pinnacle(sx * 4.6, sy * 7.7, 19.0, 7.5, 1.2)
for n in FACES:
    face_prism(stone, n, pointed(4.5, 8.5) + [(4.5, 18.0), (-4.5, 18.0)], 5.5, 8.0)
    face_prism(light, n, [(u, z) for u, z in pointed(5.2, 8.0)] + list(reversed([(u, z) for u, z in pointed(4.5, 8.5)])), 8.0, 8.35)
    gable(n, 8.35, 4.3, 17.6, 26.5, rose=(20.2, 2.4))
    for u in (-6.25, 6.25):
        opening(n, 8.0, u, 6.0, 1.2, 6.0)
sq(stone, 5.6, 16.5, 18.0)
sq(light, 8.7, 18.0, 19.0)

# ------------------------------------------------------------------ the stages above
STAGES = [  # half-width, z0, z1, window (w, h, z), side windows?, pinnacle (h, w), gable (hw, z0, z1)
    (5.0, 19.0, 30.5, (2.8, 7.4, 20.6), True, (6.5, 1.3), (3.0, 27.6, 34.0)),
    (3.9, 31.2, 40.5, (2.0, 5.8, 32.8), False, (5.0, 1.0), (2.3, 38.4, 43.6)),
    (2.9, 41.2, 48.5, (1.5, 4.4, 42.6), False, (4.0, 0.8), (1.7, 46.8, 50.8)),
    (2.0, 49.2, 54.0, (1.0, 3.0, 50.2), False, (2.8, 0.6), None),
]
for hw, z0, z1, (ww, wh, wz), side, (ph, pw), gab in STAGES:
    sq(stone, hw, z0, z1)
    sq(light, hw + 0.55, z1, z1 + 0.7)
    for n in FACES:
        face_prism(light, n, [(-hw - 0.3, z1 + 0.7), (hw + 0.3, z1 + 0.7), (hw + 0.3, z1 + 1.5), (-hw - 0.3, z1 + 1.5)], hw + 0.25, hw + 0.55)
        opening(n, hw, 0.0, wz, ww, wh)
        if side:
            for u in (-3.3, 3.3):
                opening(n, hw, u, wz + 0.6, 0.9, wh - 1.2)
        if gab:
            gable(n, hw, gab[0], gab[1], gab[2], th=0.5, rose=(gab[1] + (gab[2] - gab[1]) * 0.33, gab[0] * 0.5))
    for sx in (-1, 1):
        for sy in (-1, 1):
            pinnacle(sx * hw, sy * hw, z1 + 0.7, ph, pw)
sq(light, 1.7, 54.7, 55.2)
spire(0.0, 0.0, 55.2, 3.4, 6.0)

finish('stone', stone, M['smStone'], smooth_sides=False)
finish('stoneLight', light, M['smStoneLight'], smooth_sides=False)
finish('spires', spires, M['smStone'], smooth_sides=False)
finish('railing', iron, M['smIron'], smooth_sides=False)
windows('openings', M['smDark'], WIN, depth=0.5 * S)
blob_cloud('crockets', M['smStoneLight'], CROCK, subdivisions=1)
blob_cloud('finials', M['smStoneLight'], FIN, subdivisions=2)


# ------------------------------------------------------------------ the gardens and Princes Street
def ground(x, y):
    return 0.0


def pick(z, nz, x, y):
    u, v = x / S, y / S
    if v > 27.5:
        return 3 if 30.0 < v < 40.0 else 1
    if abs(u) < 18.5 and abs(v) < 18.5:
        return 1
    if (abs(u) < 2.6 and v < 0.0) or abs(v - 1.0) < 2.4 or abs(v - 23.0) < 1.8:
        return 2
    return 0


terrain('ground', ground, [M['lawn'], M['smFlags'], M['gravel'], M['smRoad']], pick, rings=150, segs=520)
rails = bmesh.new()
for yy in (32.0, 33.6, 35.4, 37.0):
    xm = math.sqrt(max(0.0, (RC - 0.8) ** 2 - (yy + 0.1) ** 2))
    box(rails, -xm, yy - 0.08, xm, yy + 0.08, 0.0, 0.08)
finish('tramrails', rails, M['steel'], smooth_sides=False)
tram, tred, tglass = bmesh.new(), bmesh.new(), bmesh.new()
for x0, x1 in ((-24.0, -8.4), (-7.8, 7.8), (8.4, 24.0)):
    box(tram, x0, 32.4, x1, 35.2, 0.6, 3.7)
    box(tred, x0 - 0.02, 32.38, x1 + 0.02, 35.22, 0.6, 1.3)
    box(tglass, x0 + 0.5, 32.35, x1 - 0.5, 35.25, 1.8, 3.0)
for x0 in (-8.4, 7.8):
    box(tram, x0, 32.6, x0 + 0.6, 35.0, 0.6, 3.5)
box(tram, -24.0, 32.4, -25.4, 35.2, 0.6, 3.2)
box(tram, 24.0, 32.4, 25.4, 35.2, 0.6, 3.2)
finish('tram', tram, M['smTram'], smooth_sides=False)
finish('tramred', tred, M['smTramRed'], smooth_sides=False)
finish('tramglass', tglass, M['glass'], smooth_sides=False)
for x in (-24.0, -12.0, 0.0, 12.0, 24.0):
    bar(f'lamp{x:.0f}', M['smIron'], P(x, 28.8, 0.0), P(x, 28.8, 5.5), 0.2 * S)
    q = P(x, 28.8, 5.8)
    blob_cloud(f'lampglobe{x:.0f}', M['white'], [((q.x, q.y, q.z), 0.4 * S, 1.2)], subdivisions=1)

TREES = [(-33.0, -12.0), (-26.0, -27.0), (32.0, -14.0), (25.0, -29.0), (-35.0, 9.0), (35.0, 11.0), (-23.0, 17.0), (23.0, 17.0)]
LEAF, LEAFD = [], []
for k, (x, y) in enumerate(TREES):
    if math.hypot(x, y) > RC - 6.0:
        continue
    h = rng.uniform(7.0, 9.5)
    cylinder(f'trunk{k}', M['trunk'], 0.45 * S, h * 0.55 * S, P(x, y, 0.0), segs=10, r2=0.32 * S)
    for j in range(7):
        q = P(x + rng.uniform(-2.6, 2.6), y + rng.uniform(-2.6, 2.6), h * 0.62 + rng.uniform(0.0, 3.0))
        (LEAF if j % 3 else LEAFD).append(((q.x, q.y, q.z), rng.uniform(2.0, 3.0) * S, 0.85))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
blob_cloud('leavesDark', M['leafDark'], LEAFD, subdivisions=2)
benches = bmesh.new()
for x, y in ((-5.0, -26.0), (5.0, -26.0), (-26.0, 4.0), (26.0, 4.0)):
    box(benches, x - 1.0, y - 0.3, x + 1.0, y + 0.3, 0.4, 0.55)
    box(benches, x - 1.0, y + 0.2, x + 1.0, y + 0.3, 0.55, 1.0)
finish('benches', benches, M['door'], smooth_sides=False)

SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(-12.0, -16.0), (-6.0, -21.0), (9.0, -16.5), (15.0, -10.0), (-16.0, 6.0), (1.5, -24.0), (-1.0, -33.0), (13.0, 28.5),
         (-20.0, 28.8), (6.0, 41.0), (-15.0, 16.0), (-30.0, 1.0), (31.0, 0.0)]
for k, (x, y) in enumerate(SPOTS):
    q = P(x, y, 2.4 if max(abs(x), abs(y)) < 12.4 else 0.0)
    person(f'person{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('scott-monument')

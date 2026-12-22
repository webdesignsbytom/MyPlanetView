# The Holy Trinity Column in Olomouc in the high-quality look (hq.py, parts.py), laid out in metres on
# the Upper Square: the hexagonal pedestal rising in three tiers over its steps, the little chapel in
# the lowest with its arched doorway, oval windows and gilded cartouches between corner pilasters, its
# plinth, string course and cornice; the eighteen stone saints, six on each tier, on their pedestals at
# the corners; the twelve apostles' gilded cartouches round the second tier and the virtues round the
# third; the column on its pedestal, its moulded base, gilded garlands and capital; the gilded copper
# Assumption of the Virgin on her clouds against the shaft, and on top the gilded Holy Trinity on its
# globe among clouds under a gilded sunburst, the archangel before them; round it the stone posts and
# iron railing, the square's paving and setts, lamps, benches and people.
# Sourced stand-ins (the real sculptures have no open scan), as in the set's other Baroque models: the
# saints, the scanned St John of Nepomuk (_sources/nepomuk/, CC0) and St Cyril (_sources/st-cyril/,
# matousekfoto, CC BY 4.0), St Anne the scanned Madonnina (_sources/madonnina/, UBICA.srl, CC BY 4.0),
# all in stone; in gilt, God the Father and Christ the St Cyril and Nepomuk scans, the Virgin the
# Madonnina and the archangel the scanned St Michael (_sources/st-michael/, CUNO jiannibang, CC BY 4.0).
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P holy-trinity-column.py -- holy-trinity-column-1024.png 1024 holy-trinity-column.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1716)
PL = Plan(0.081, origin=(0.0, -2.5))
S = PL.S

M['htStone'] = cavity(ashlar('htStone', '#e4ddcc', '#bfb6a2', '#dad2bf', 1.1, 0.55, S), 0.02, 0.5)
M['htTrim'] = cavity(material('htTrim', '#efe9dc', 0.6, vary='#e4ddcd', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.5)
M['htSaint'] = material('htSaint', '#958e80', 0.75, vary='#878072', vary_scale=40, bump=0.1, bump_scale=200)
M['htGold'] = material('htGold', '#e2ae3c', 0.32, vary='#f0c25a', vary_scale=30, metallic=0.85)
M['htDoor'] = material('htDoor', '#4a3426', 0.7, vary='#3e2b1f', vary_scale=30)
M['htGlass'] = material('htGlass', '#3c4650', 0.3, vary='#46525d', vary_scale=4)
M['htIron'] = material('htIron', '#2e3134', 0.5, metallic=0.6)
M['htLampGlass'] = material('htLampGlass', '#f4e7c4', 0.3)
M['htWood'] = cavity(material('htWood', '#6e5137', 0.8, vary='#5f4530', vary_scale=20), 0.02, 0.5)
M['htSlab'] = ashlar('htSlab', '#b3aa9b', '#8e8576', '#a59c8c', 0.8, 0.55, S)
M['htSett'] = ashlar('htSett', '#8f877b', '#6c665c', '#857d71', 0.45, 0.35, S)
M['htKerb'] = material('htKerb', '#a29a8c', 0.85, vary='#968e80', vary_scale=20, bump=0.2, bump_scale=200)


def hexagon(r, rot=0.0):
    """A hexagon's corners, counter-clockwise from `rot` degrees: a flat side faces -y when rot is 0."""
    return [(r * math.cos(math.radians(rot + 60 * k)), r * math.sin(math.radians(rot + 60 * k))) for k in range(6)]


def faces(r):
    """Each side of the hexagon of radius r: its middle and outward normal, its two corners."""
    out = []
    pts = hexagon(r)
    for k in range(6):
        a = math.radians(60 * k + 30)
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % 6]
        out.append(((ax + bx) / 2, (ay + by) / 2, math.cos(a), math.sin(a), (ax, ay), (bx, by)))
    return out


def inside_hex(x, y, r):
    a = r * math.cos(math.pi / 6)
    return all(x * math.cos(math.radians(60 * k + 30)) + y * math.sin(math.radians(60 * k + 30)) <= a for k in range(6))


FENCE = 10.4


# ------------------------------------------------------------------ the ground: the square's slabs, the setts inside the railing, the kerb
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if inside_hex(X, Y, FENCE + 0.2):
        return 1
    if inside_hex(X, Y, FENCE + 1.0):
        return 2
    return 0


land = ground_tile(lambda x, y: 0.0, [M['htSlab'], M['htSett'], M['htKerb']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ellipse(w, h, zc, n=20):
    return [(w / 2 * math.cos(2 * math.pi * k / n), zc + h / 2 * math.sin(2 * math.pi * k / n)) for k in range(n)]


def cartouche(x, y, nx, ny, zc, w, h, out=0.0):
    """A gilded oval relief in its moulded stone frame, a little gilded crest over it."""
    x, y = x + nx * out, y + ny * out
    K.relief('trim', x, y, nx, ny, -0.1, 0.2, ellipse(w + 0.45, h + 0.45, zc))
    K.relief('gold', x, y, nx, ny, -0.1, 0.3, ellipse(w, h, zc))
    K.relief('gold', x, y, nx, ny, -0.1, 0.26, [(-w * 0.32, zc + h / 2 + 0.05), (w * 0.32, zc + h / 2 + 0.05), (w * 0.12, zc + h / 2 + 0.5), (0.0, zc + h / 2 + 0.7),
                                                (-w * 0.12, zc + h / 2 + 0.5)])


# ------------------------------------------------------------------ the steps and the chapel in the lowest tier
for r, z0, z1 in ((8.8, -0.2, 0.3), (8.2, 0.29, 0.6), (7.6, 0.59, 0.9)):
    K.solid('trim', hexagon(r), z0, z1)
R1, Z1, T1 = 6.4, 0.89, 7.6
K.solid('stone', hexagon(R1), Z1, T1)
K.plinth('trim', hexagon(R1), h=Z1 + 0.9, out=0.3)
K.string_course('trim', hexagon(R1), 4.6, out=0.3, h=0.35)
K.cornice('trim', hexagon(R1), T1, out=0.8, h=1.0)
for k, (cx, cy, nx, ny, a, b) in enumerate(faces(R1)):
    K.pilasters(a[0], a[1], b[0], b[1], 1, Z1 + 1.1, T1 - 1.0, w=0.8, out=0.25, role='trim')
    if k == 4:                                                       # the doorway, facing the square's front
        K.portal(cx, cy, Z1, 1.9, 3.3, nx, ny, orders=2, shape='round', frame='trim', inner='stone', door='door')
        cartouche(cx, cy, nx, ny, 6.0, 1.8, 1.3)
    else:
        K.window(cx, cy, 2.2, 1.0, 1.7, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False)
        cartouche(cx, cy, nx, ny, 6.0, 1.3, 1.5)
STATUES = []


def scan_mesh(folder, cut, turn, mat):
    """A scanned figure cut from its base, stood 1 metre tall at the origin, its face to -y, as mesh copies share."""
    src = import_model(folder, folder + 'Scan')
    stand_sourced(src, cut=cut, turn=turn, height=S, z=0.0, mat=mat, report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


FIG = {'nepomuk': scan_mesh('nepomuk', 0.2, 0.0, M['htSaint']), 'cyril': scan_mesh('st-cyril', 0.2, 180.0, M['htSaint']),
       'anne': scan_mesh('madonnina', 0.34, 0.0, M['htSaint']), 'michael': scan_mesh('st-michael', 0.33, 0.0, M['htGold'])}
for name in ('nepomuk', 'cyril', 'anne'):
    FIG[name + 'Gold'] = FIG[name].copy()
    FIG[name + 'Gold'].materials[0] = M['htGold']


def statue(figure, x, y, z, height, facing):
    """A statue `height` metres tall standing at (x, y, z), facing `facing` radians (0 east)."""
    ob = bpy.data.objects.new(f'statue{len(STATUES)}', FIG[figure])
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(height, 4)
    STATUES.append(ob)


def saint(k, r, z, size, height, figure):
    """A saint on its pedestal at a tier's corner k, facing out."""
    a = math.radians(60 * k)
    x, y = r * math.cos(a), r * math.sin(a)
    K.turned_box('stone', x, y, size, size, z - 0.2, z + 0.9, a)
    K.turned_box('trim', x, y, size + 0.3, size + 0.3, z + 0.8, z + 1.1, a)
    K.turned_box('trim', x, y, size + 0.25, size + 0.25, z - 0.2, z + 0.15, a)
    statue(figure, x, y, z + 1.1, height, a)


TIER1 = ('cyril', 'nepomuk', 'cyril', 'nepomuk', 'cyril', 'nepomuk')
for k in range(6):                                                   # the lowest tier's saints stand forward of its corners
    a = math.radians(60 * k)
    x, y = (R1 + 0.5) * math.cos(a), (R1 + 0.5) * math.sin(a)
    K.turned_box('stone', x, y, 1.7, 1.6, Z1 - 0.1, 3.6, a)
    K.band('trim', [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in ((-0.85, -0.8), (0.85, -0.8), (0.85, 0.8), (-0.85, 0.8))],
           Z1 - 0.1, Z1 + 0.5, 0.2)
    K.turned_box('trim', x, y, 2.1, 2.0, 3.5, 3.9, a)
    statue(TIER1[k], x, y, 3.9, 2.6, a)

# ------------------------------------------------------------------ the second tier: the apostles' cartouches, its saints on the ledge
R2, T2 = 4.4, 11.4
K.solid('stone', hexagon(R2), T1 - 0.05, T2)
K.band('trim', hexagon(R2), T1 - 0.05, T1 + 0.5, 0.2)
K.cornice('trim', hexagon(R2), T2, out=0.6, h=0.8)
for cx, cy, nx, ny, a, b in faces(R2):
    K.pilasters(a[0], a[1], b[0], b[1], 1, T1 + 0.5, T2 - 0.8, w=0.55, out=0.2, role='trim')
    tx, ty = -ny, nx
    for u in (-0.95, 0.95):                                          # two apostles on each side: the twelve
        cartouche(cx + tx * u, cy + ty * u, nx, ny, 9.4, 1.0, 1.5)
for k in range(6):
    saint(k, 5.6, T1 - 0.1, 1.0, 2.4, ('nepomuk', 'anne', 'cyril', 'nepomuk', 'cyril', 'anne')[k])

# ------------------------------------------------------------------ the third tier: the virtues' cartouches, its saints
R3, T3 = 2.9, 14.8
K.solid('stone', hexagon(R3), T2 - 0.05, T3)
K.band('trim', hexagon(R3), T2 - 0.05, T2 + 0.45, 0.18)
K.cornice('trim', hexagon(R3), T3, out=0.5, h=0.7)
for cx, cy, nx, ny, a, b in faces(R3):
    K.pilasters(a[0], a[1], b[0], b[1], 1, T2 + 0.45, T3 - 0.7, w=0.45, out=0.18, role='trim')
    cartouche(cx, cy, nx, ny, 12.9, 1.1, 1.6)
for k in range(6):
    saint(k, 3.9, T2 - 0.1, 0.85, 2.1, ('cyril', 'nepomuk', 'anne', 'cyril', 'nepomuk', 'cyril')[k])

# ------------------------------------------------------------------ the column: its pedestal, moulded base, shaft, garlands and capital
R4, T4 = 1.75, 16.8
K.solid('stone', hexagon(R4), T3 - 0.05, T4)
K.band('trim', hexagon(R4), T3 - 0.05, T3 + 0.4, 0.15)
K.cornice('trim', hexagon(R4), T4, out=0.4, h=0.55)
for cx, cy, nx, ny, a, b in faces(R4):
    K.relief('gold', cx, cy, nx, ny, -0.1, 0.15, ellipse(0.7, 0.9, 15.8))
for k, (x, y) in enumerate(hexagon(R4 + 0.1)):                     # stone urns with gilded flames on the pedestal's corners
    lathe(f'urn{k}', M['htTrim'], [(0.0, 0.0), (0.3 * S, 0.0), (0.3 * S, 0.2 * S), (0.45 * S, 0.6 * S), (0.25 * S, 1.0 * S), (0.35 * S, 1.1 * S), (0.0, 1.15 * S)],
          PL.p(x, y, T4), segs=12, smooth=True)
    K.blob('gold', x, y, T4 + 1.45, 0.25, 1.6)
SHAFT = 12.8
lathe('columnShaft', M['htStone'], [(1.2 * S, 0.0), (1.2 * S, 0.3 * S), (1.05 * S, 0.45 * S), (1.12 * S, 0.7 * S), (0.98 * S, 0.9 * S), (0.98 * S, 1.1 * S),
                                    (0.93 * S, 4.0 * S), (0.85 * S, SHAFT * S), (0.0, SHAFT * S)], PL.p(0.0, 0.0, T4 - 0.05), segs=40, smooth=True)
TOP = T4 + SHAFT
lathe('columnCapital', M['htTrim'], [(0.92 * S, 0.0), (0.92 * S, 0.3 * S), (0.86 * S, 0.4 * S), (1.05 * S, 0.9 * S), (1.3 * S, 1.3 * S), (1.45 * S, 1.35 * S),
                                     (1.45 * S, 1.7 * S), (0.0, 1.7 * S)], PL.p(0.0, 0.0, TOP - 0.15), segs=40)
for k, (z, r) in enumerate(((T4 + 1.4, 0.99), (T4 + 5.4, 0.95), (T4 + 8.6, 0.91))):
    lathe(f'garlandRing{k}', M['htGold'], [(r * S, -0.12 * S), (r * S + 0.12 * S, 0.0), (r * S, 0.12 * S)], PL.p(0.0, 0.0, z), segs=40)
    for j in range(8):                                               # the gilded festoons hanging from each ring
        a0, a1 = 2 * math.pi * j / 8, 2 * math.pi * (j + 1) / 8
        pts = []
        for i in range(9):
            t = i / 8
            a = a0 + (a1 - a0) * t
            rr = r + 0.12 + 0.1 * math.sin(math.pi * t)
            pts.append(PL.p(rr * math.cos(a), rr * math.sin(a), z - 0.15 - 0.75 * math.sin(math.pi * t)))
        tube(f'festoon{k}{j}', M['htGold'], pts, 0.1 * S)
        K.blob('gold', (r + 0.1) * math.cos(a0), (r + 0.1) * math.sin(a0), z - 0.25, 0.2)
for z, phase in ((T4 + 2.6, math.pi / 4), (T4 + 6.6, math.pi / 2)):
    for k in range(4):
        a = phase + k * math.pi / 2
        K.relief('gold', 0.9 * math.cos(a), 0.9 * math.sin(a), math.cos(a), math.sin(a), -0.15, 0.16, ellipse(0.6, 0.95, z + 0.9))

# ------------------------------------------------------------------ the Assumption: the gilded Virgin on her clouds against the shaft
AZ = T4 + 9.6
for k in range(30):
    a = math.radians(-90 + rng.uniform(-80, 80))
    r = rng.uniform(0.75, 1.25)
    K.blob('gold', r * math.cos(a), r * math.sin(a), AZ - 0.9 + rng.uniform(-0.45, 0.35) + 0.25 * abs(math.cos(a)), rng.uniform(0.38, 0.55), 0.7)
statue('anneGold', 0.0, -1.2, AZ - 0.55, 2.9, -math.pi / 2)

# ------------------------------------------------------------------ the Holy Trinity on its globe among clouds, the sunburst, the archangel
CZ = TOP + 1.55
for k in range(34):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(0.3, 1.55)
    K.blob('gold', r * math.cos(a), r * math.sin(a), CZ + rng.uniform(0.0, 0.9), rng.uniform(0.4, 0.65), 0.7)
lathe('globe', M['htGold'], [(0.0, -0.75 * S)] + [(0.75 * S * math.sin(math.pi * k / 12), -0.75 * S * math.cos(math.pi * k / 12)) for k in range(1, 12)] + [(0.0, 0.75 * S)],
      PL.p(0.0, -0.35, CZ + 1.45), segs=24, smooth=True)
for k in range(24):                                                  # the sunburst behind them
    a = math.pi * k / 23
    length = 2.2 if k % 2 else 1.6
    c = PL.p(0.0, 0.55, CZ + 3.4)
    d = Vector((math.cos(a), 0.0, math.sin(a)))
    bar(f'ray{k}', M['htGold'], c + d * 0.7 * S, c + d * length * S, 0.16 * S)
for k in range(10):
    a = math.pi + math.pi * (k + 0.5) / 10
    c = PL.p(0.0, 0.55, CZ + 3.4)
    bar(f'rayLow{k}', M['htGold'], c + Vector((math.cos(a), 0.0, math.sin(a))) * 0.7 * S, c + Vector((math.cos(a), 0.0, math.sin(a) * 0.5)) * 1.6 * S, 0.14 * S)
K.blob('gold', 0.0, 0.45, CZ + 3.4, 0.45, 0.6)                       # the dove at its heart
statue('cyrilGold', -0.85, 0.05, CZ + 0.4, 2.7, -math.pi / 2 + 0.25)
statue('nepomukGold', 0.85, 0.05, CZ + 0.4, 2.7, -math.pi / 2 - 0.25)
statue('michael', 0.0, -1.15, CZ - 0.15, 2.1, -math.pi / 2)
lathe('crossFoot', M['htGold'], [(0.0, 0.0), (0.2 * S, 0.0), (0.0, 0.3 * S)], PL.p(0.0, -0.35, CZ + 2.15), segs=8)
bar('crossUpright', M['htGold'], PL.p(0.0, -0.35, CZ + 2.2), PL.p(0.0, -0.35, CZ + 3.4), 0.12 * S)
bar('crossArm', M['htGold'], PL.p(-0.35, -0.35, CZ + 3.0), PL.p(0.35, -0.35, CZ + 3.0), 0.12 * S)

# ------------------------------------------------------------------ the railing: stone posts with ball tops, iron rails, open at the front
POSTS = []
for k, ((ax, ay), (bx, by)) in enumerate(zip(hexagon(FENCE), hexagon(FENCE)[1:] + hexagon(FENCE)[:1])):
    n = 5
    for j in range(n):
        t = j / n
        POSTS.append((ax + (bx - ax) * t, ay + (by - ay) * t, k, j))
for x, y, k, j in POSTS:
    a = math.atan2(y, x)
    K.turned_box('trim', x, y, 0.45, 0.45, -0.1, 1.15, a)
    K.turned_box('trim', x, y, 0.6, 0.6, 1.1, 1.3, a)
    K.blob('trim', x, y, 1.55, 0.26)
for (x0, y0, k0, j0), (x1, y1, k1, j1) in zip(POSTS, POSTS[1:] + POSTS[:1]):
    if k0 == 4 and j0 in (1, 2, 3):
        continue
    for z in (0.35, 0.95):
        bar(f'rail{k0}{j0}{z:.1f}', M['htIron'], PL.p(x0, y0, z), PL.p(x1, y1, z), 0.07 * S)
    for t in (0.2, 0.4, 0.6, 0.8):
        bar(f'bar{k0}{j0}{t:.1f}', M['htIron'], PL.p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.0), PL.p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 1.05), 0.05 * S)

# ------------------------------------------------------------------ the square: lamps, benches, people
for x, y in ((-11.5, -9.5), (11.5, -9.5), (-14.5, 4.0), (14.5, 4.0)):
    K.lamp(x, y, 4.6, 'iron')
for x, y, a in ((-6.5, -14.0, 0.0), (6.5, -14.0, 0.0), (-14.5, -3.5, math.pi / 2)):
    K.turned_box('wood', x, y, 2.0, 0.5, 0.4, 0.5, a)
    K.turned_box('wood', x - 0.2 * math.sin(a), y + 0.2 * math.cos(a), 2.0, 0.1, 0.5, 1.0, a)
    for u in (-0.8, 0.8):
        K.turned_box('iron', x + u * math.cos(a), y + u * math.sin(a), 0.1, 0.4, 0.0, 0.4, a)
spots = [(-3.0, -12.5), (2.5, -11.8), (0.6, -13.5), (-9.0, -12.0), (9.5, -12.5), (-13.0, -6.5), (12.5, -2.0), (14.0, -7.5), (-15.0, 1.0),
         (5.5, -16.5), (-4.5, -17.0), (-11.0, 9.5), (11.5, 9.0), (1.0, -9.0), (-1.2, -9.4)]
K.people(spots, PL.people_scale(), seed=1716)
K.build({'stone': M['htStone'], 'trim': M['htTrim'], 'gold': M['htGold'], 'door': M['htDoor'], 'glass': M['htGlass'], 'iron': M['htIron'],
         'lampGlass': M['htLampGlass'], 'wood': M['htWood']})

R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('holy-trinity-column')

# Plitvice Lakes in the high-quality look (hq.py, parts.py), laid out in metres: a close section of the
# lakes, four turquoise lakes stepping down towards the camera, each held up by a pale travertine
# barrier, mossy and grown with shrubs where it stands dry, and spilling over it elsewhere in white
# two-tier cascades; the wooden boardwalks on their posts running along the lips of the falls,
# zigzagging across the lake below and stepping down over a barrier; beech forest on the banks at the
# sides and behind, and visitors on the boardwalks.
# Run: blender -b --factory-startup -P plitvice.py -- plitvice-1024.png 1024 plitvice.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1949)
PL = Plan(0.075, origin=(0.0, 0.0))
S = PL.S

M['plFloor'] = material('plFloor', '#c2e6d0', 0.12, vary='#b6e0c8', vary_scale=0.6 / S, bump=0.04, bump_scale=40, coat=0.6)   # the pale travertine floor through the shallows
M['plShelf'] = material('plShelf', '#8fdac4', 0.1, vary='#9ae0ca', vary_scale=4, bump=0.04, bump_scale=40, coat=0.6)
M['plLake'] = material('plLake', '#33c0bb', 0.06, vary='#3fc6c0', vary_scale=4, bump=0.04, bump_scale=40, coat=0.6)
M['plDeep'] = material('plDeep', '#1b9cab', 0.06, vary='#23a3b1', vary_scale=4, bump=0.04, bump_scale=40, coat=0.6)
M['plLip'] = material('plLip', '#9fe2da', 0.1, coat=0.5)
M['plFall'] = thatch('plFall', '#f7fcfc', '#c4ecec', scale=1.0 / (0.12 * S), streak=12.0, rough=0.3, bump=0.3)
M['plFoam'] = material('plFoam', '#f3f9f8', 0.4, vary='#e3f3f1', vary_scale=20, bump=0.3, bump_scale=200)
M['plTrav'] = cavity(material('plTrav', '#a9a77a', 0.85, vary='#8c9758', vary_scale=0.8 / S, bump=0.6, bump_scale=260), 0.04, 0.8)   # travertine furred with moss
M['plMoss'] = material('plMoss', '#6f9b45', 0.9, vary='#80a852', vary_scale=0.6 / S, bump=0.4, bump_scale=300)
M['plForest'] = material('plForest', '#5f7c3a', 0.95, vary='#77703f', vary_scale=0.35 / S, bump=0.35, bump_scale=300)
M['plEarth'] = cavity(material('plEarth', '#7d6c52', 0.95, vary='#6f604a', vary_scale=0.5 / S, bump=0.5, bump_scale=300), 0.04, 0.8)
M['plPlank'] = material('plPlank', '#a07d55', 0.8, vary='#8f6e4a', vary_scale=14)
M['plPost'] = material('plPost', '#6e5438', 0.85)
M['plBark'] = material('plBark', '#8e8a80', 0.8, vary='#7f7b72', vary_scale=10)
M['plBeech'] = material('plBeech', '#4f8a38', 0.85, vary='#5a943f', vary_scale=8, bump=0.3, bump_scale=120)
M['plBeechB'] = material('plBeechB', '#5f9a40', 0.85, vary='#6aa347', vary_scale=8, bump=0.3, bump_scale=120)
M['plBeechC'] = material('plBeechC', '#447d33', 0.85, vary='#4f873a', vary_scale=8, bump=0.3, bump_scale=120)
M['plShrub'] = material('plShrub', '#557f34', 0.85, vary='#61893b', vary_scale=8, bump=0.3, bump_scale=120)
M['plMound'] = cavity(material('plMound', '#6f9446', 0.9, vary='#9ea56c', vary_scale=0.9 / S, bump=0.6, bump_scale=200), 0.04, 0.8)   # moss-covered travertine
M['plSpray'] = material('plSpray', '#f5fbfb', 0.5, vary='#e6f4f3', vary_scale=20)
M['plLog'] = material('plLog', '#8b8571', 0.85, vary='#7d7764', vary_scale=12)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: lakes, barriers, falls, banks
# Measured across the lakes (c, to the right on the tile) and down them (d, towards the camera).
CX, CY = math.cos(math.radians(32.0)), -math.sin(math.radians(32.0))
DX, DY = -math.sin(math.radians(32.0)), -math.cos(math.radians(32.0))
LEVELS = [5.0, 3.0, 1.0, -0.4]


def cd(x, y):
    return x * CX + y * CY, x * DX + y * DY


def xy(c, d):
    return c * CX + d * DX, c * CY + d * DY


def barrier(i, c):
    """Where barrier i's lip runs, in bulges and bays: the lake above it ends there and its falls drop
    towards the camera."""
    shape = (-7.0 + 1.6 * math.sin(0.25 * c + 0.5) + 0.06 * c, 1.5 + 0.15 * c + 1.2 * math.sin(0.3 * c + 2.0), 9.5 - 0.1 * c + 1.5 * math.sin(0.22 * c + 4.0))
    return shape[i] + 0.6 * math.sin(1.1 * c + 1.7 * i) + 0.3 * math.sin(2.3 * c + i) + 0.15 * math.sin(4.1 * c + 2 * i)


def crest(i, c):
    return 0.6 + 0.25 * math.sin(0.9 * c + i)


def face(i, c):
    return 1.0 + 0.3 * math.sin(1.3 * c + 2.0 * i) + 0.15 * math.sin(3.1 * c + i)


def stepped(q, c, i):
    """How far down a barrier's face has dropped (0 to 1) at q across it: three rounded steps, their
    widths and heights varying along the barrier."""
    q1 = 0.32 + 0.1 * math.sin(2.1 * c + i)
    q2 = 0.66 + 0.08 * math.sin(1.7 * c + 2 * i)
    h1 = 0.38 + 0.1 * math.sin(1.3 * c + 3 * i)
    h2 = h1 + 0.3 + 0.08 * math.sin(2.7 * c + i)
    for qa, qb, ha, hb in ((0.0, q1, 0.0, h1), (q1, q2, h1, h2), (q2, 1.0, h2, 1.0)):
        if q < qb:
            u = (q - qa) / (qb - qa)
            return ha + (hb - ha) * smooth(u / 0.7), u > 0.7          # a rounded drop over most of the step, then its shelf
    return 1.0, True


def width(d, c):
    sd = 1.0 if c >= 0.0 else -1.0
    return 11.0 + 1.5 * math.sin(0.22 * d + 1.0) + 1.0 * math.sin(0.5 * d) + 0.8 * math.sin(0.9 * d + 2.0 * sd) + 0.35 * math.sin(1.9 * d + sd)


def back(c):
    return -14.0 + 0.8 * math.sin(0.3 * c + 0.4)


FALLS = []
for i in range(3):                                                     # each barrier's falls, dry mossy stretches between them
    spots, c = [], -11.5 + rng.uniform(0.0, 1.0)
    while c < 11.5:                                                    # many narrow streams, some wider sheets
        hw = rng.uniform(0.15, 0.4) if rng.random() < 0.6 else rng.uniform(0.8, 1.8)
        spots.append((c + hw, hw))
        c += 2 * hw + rng.uniform(0.4, 1.4)
    FALLS.append(spots)


def is_fall(i, c):
    return any(abs(c - fc) < hw for fc, hw in FALLS[i])


def bank_level(c, d):
    lb = LEVELS[0]
    for i in range(3):
        lb += (LEVELS[i + 1] - LEVELS[i]) * smooth((d - barrier(i, c) - face(i, c)) / 2.5)
    return lb


def cell(c, d):
    """The ground's height at (c, d) and what it is."""
    e = max(abs(c) - width(d, c), back(c) - d)
    if e > 0.0:
        return bank_level(c, d) + 0.12 + min(1.6, 0.5 * e) + 0.3 * smooth(e / 2.0) * noise.noise(Vector((c * 0.25, d * 0.25, 4.0))), 'bank'
    for i in range(3):
        b = barrier(i, c)
        fw = face(i, c)
        if b - crest(i, c) <= d < b + fw:
            lu, ld = LEVELS[i], LEVELS[i + 1]
            f = is_fall(i, c)
            top = lu + (0.03 if f else 0.25 + 0.35 * max(0.0, noise.noise(Vector((c * 0.6, i * 3.0, 0.5)))))
            if d < b:
                return top, 'lip' if f else 'crest'
            q = (d - b) / fw
            drop, shelf = stepped(q, c, i)
            bumps = 0.1 * (1.0 - q) * noise.noise(Vector((c * 1.5, q * 4.0, i * 5.0)))
            if f:
                return top + (ld - top) * drop + bumps, 'lip' if shelf else 'fall'
            return top + (ld - top) * drop + bumps, 'moss' if shelf else 'face'
    k = sum(1 for i in range(3) if d > barrier(i, c))
    up = barrier(k - 1, c) + face(k - 1, c) if k > 0 else back(c)
    down = barrier(k, c) - crest(k, c) if k < 3 else 99.0
    if k > 0 and d - up < 0.9 + 0.3 * noise.noise(Vector((c * 0.8, d * 0.8, 7.0))) and is_fall(k - 1, c):
        return LEVELS[k], 'foam'
    dist = min(d - up, down - d, -e) + 0.4 * noise.noise(Vector((c * 0.3, d * 0.3, 8.0)))
    return LEVELS[k], ('floor', 'shelf', 'lake', 'deep')[sum(1 for lim in (0.6, 1.6, 3.2) if dist > lim)]


def g(x, y):
    return cell(*cd(x, y))[0]


KINDS = ['floor', 'shelf', 'lake', 'deep', 'lip', 'fall', 'foam', 'trav', 'moss', 'forest', 'earth']
MATS = ['plFloor', 'plShelf', 'plLake', 'plDeep', 'plLip', 'plFall', 'plFoam', 'plTrav', 'plMoss', 'plForest', 'plEarth']


def pick(z, nz, x, y):
    kind = cell(*cd(x / S + PL.ox, y / S + PL.oy))[1]
    if kind == 'bank':
        kind = 'forest' if nz > 0.75 else 'earth'
    elif kind == 'crest':
        kind = 'moss' if nz > 0.7 else 'trav'
    elif kind == 'face':
        kind = 'trav'
    return KINDS.index(kind)


ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in MATS], pick, rings=320, segs=940,
            side=lambda z, x, y: KINDS.index('earth') if z / S > -0.3 else KINDS.index('deep'), side_rows=20)
K = Kit(PL)

# ------------------------------------------------------------------ the boardwalks: planks on stringers and posts, stepping down over a barrier
WOOD, POSTS = bmesh.new(), bmesh.new()


def beam(bm, a, b, w, h):
    a, b = Vector(a), Vector(b)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((a + b) / 2) @ rot @ Matrix.Diagonal((w * S, h * S, d.length, 1.0)))


def boardwalk(points, lift=0.0):
    """A boardwalk 1.6 m wide through points (c, d, z of its deck): planks across it every 0.4 m (in
    steps where it climbs), two stringers under them, posts down to the water or the travertine. Every
    other leg sits a little higher, and a branch by lift, so no planks lie flush where they cross."""
    for j, ((c0, d0, z0), (c1, d1, z1)) in enumerate(zip(points, points[1:])):
        z0, z1 = z0 + lift + 0.03 * (j % 2), z1 + lift + 0.03 * (j % 2)
        (x0, y0), (x1, y1) = xy(c0, d0), xy(c1, d1)
        L, a = math.hypot(x1 - x0, y1 - y0), math.atan2(y1 - y0, x1 - x0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        n = max(1, int(L / 0.4))
        for k in range(n):
            t = (k + 0.5) / n
            z = z0 + (z1 - z0) * (k + 1) / n if z1 < z0 else z0 + (z1 - z0) * k / n
            K.turned_box('plank', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, L / n - 0.06, 1.6, z - 0.08, z, a)
        for side in (-0.6, 0.6):
            beam(WOOD, PL.p(x0 - uy * side, y0 + ux * side, z0 - 0.17), PL.p(x1 - uy * side, y1 + ux * side, z1 - 0.17), 0.1, 0.16)
        for k in range(int(L / 2.0) + 1):
            t = k * 2.0 / L
            for side in (-0.65, 0.65):
                px, py = x0 + (x1 - x0) * t - uy * side, y0 + (y1 - y0) * t + ux * side
                z = z0 + (z1 - z0) * t
                ground = g(px, py)
                if z - 0.25 > ground:
                    beam(POSTS, PL.p(px, py, ground - 0.3), PL.p(px, py, z - 0.25), 0.12, 0.12)


LB, LC, LA = LEVELS[1] + 0.35, LEVELS[2] + 0.35, LEVELS[0] + 0.35
b1 = barrier(1, -1.0)
boardwalk([(-11.8, 6.2, LC), (-7.0, 8.0, LC), (-1.0, 5.8, LC), (5.0, 6.8, LC), (11.6, 6.4, LC)])     # zigzag across the third lake
boardwalk([(c, barrier(1, c) - crest(1, c) - 1.3, LB) for c in [-11.6 + 1.15 * k for k in range(21)]])  # along the lips of the falls
boardwalk([(-1.0, b1 - crest(1, -1.0) - 1.3, LB), (-1.0, b1 + 0.2, LB), (-1.0, b1 + face(1, -1.0) + 1.8, LC), (-1.0, 5.8, LC)], lift=-0.05)  # stepping down over the barrier
boardwalk([(c, barrier(0, c) - crest(0, c) - 1.3, LA) for c in [-11.4 + 1.1 * k for k in range(9)]])                   # along the top lake's lip
finish('boardwalkWood', WOOD, M['plPlank'])
finish('boardwalkPosts', POSTS, M['plPost'])

# ------------------------------------------------------------------ beech forest on the banks, shrubs on the dry barriers
ROUND = {}


def round_blob(role, x, y, z, r, squat=1.0):
    ROUND.setdefault(role, []).append((PL.p(x, y, z), r * S, squat))


placed = 0
for _ in range(5000):
    if placed >= 52:
        break
    c, d = rng.uniform(-20.0, 20.0), rng.uniform(-20.0, 20.0)
    x, y = xy(c, d)
    if PL.r(x, y) > PL.reach - 3.0 or max(abs(c) - width(d, c), back(c) - d) < 0.8:
        continue
    placed += 1
    z0 = g(x, y)
    h, r = rng.uniform(5.5, 7.0), rng.uniform(2.0, 2.7)
    tube(f'beech{placed}', M['plBark'], [PL.p(x, y, z0 - 0.2), PL.p(x, y, z0 + h * 0.62)], 0.2 * S).data.use_fill_caps = True
    role = rng.choice(('beech', 'beechB', 'beechC'))
    round_blob(role, x, y, z0 + h * 0.8, r * 0.7, 0.85)
    for j in range(6):
        a = 2 * math.pi * j / 6 + rng.uniform(0.0, 0.5)
        round_blob(role, x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a), z0 + h * rng.uniform(0.66, 0.76), r * 0.5, 0.8)
for i, c in ((0, 4.0), (1, -6.5), (1, 9.0), (2, -3.0), (2, 6.0)):      # small trees rooted on the dry barriers
    while is_fall(i, c):
        c += 0.3
    x, y = xy(c, barrier(i, c) - crest(i, c) * 0.5)
    z0, h, r = g(x, y), rng.uniform(3.4, 4.4), rng.uniform(1.2, 1.6)
    tube(f'barrierTree{i}{c:+.0f}', M['plBark'], [PL.p(x, y, z0 - 0.2), PL.p(x, y, z0 + h * 0.6)], 0.12 * S).data.use_fill_caps = True
    round_blob('beechB', x, y, z0 + h * 0.8, r * 0.75, 0.85)
    for j in range(5):
        a = 2 * math.pi * j / 5 + rng.uniform(0.0, 0.6)
        round_blob('beechB', x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a), z0 + h * 0.7, r * 0.5, 0.8)
for i in range(3):                                                     # shrubs on the dry stretches of each barrier
    for k in range(-22, 23):
        c = k / 2.0
        if is_fall(i, c) or rng.random() < 0.55:
            continue
        x, y = xy(c, barrier(i, c) - crest(i, c) * 0.5)
        r = rng.uniform(0.35, 0.65)
        round_blob('shrub', x, y, g(x, y) + r * 0.4, r, 0.8)

for i in range(3):                                                     # rounded mossy travertine mounds along the dry stretches, knobs in the wide falls, spray below
    for k in range(-27, 28):
        c = k * 0.44 + rng.uniform(-0.1, 0.1)
        b, fw = barrier(i, c), face(i, c)
        if not is_fall(i, c):
            if rng.random() < 0.25:
                continue
            r = rng.uniform(0.35, 0.95)
            x, y = xy(c, b + fw * rng.uniform(-0.1, 0.35))
            round_blob('mound', x, y, g(x, y) + r * 0.05, r, 0.7)
            if rng.random() < 0.3:
                x, y = xy(c, b + fw * rng.uniform(0.5, 0.8))
                round_blob('mound', x, y, g(x, y) + 0.1, r * 0.6, 0.75)
        elif rng.random() < 0.5:
            x, y = xy(c, b + fw + 0.2)
            round_blob('spray', x, y, LEVELS[i + 1] + 0.05, rng.uniform(0.25, 0.5), 0.5)
            if any(abs(c - fc) < hw and hw > 0.8 for fc, hw in FALLS[i]) and rng.random() < 0.35:
                x, y = xy(c, b + fw * rng.uniform(0.25, 0.6))
                round_blob('mound', x, y, g(x, y), rng.uniform(0.22, 0.4), 0.8)
logs = 0
for _ in range(4000):                                                  # logs lying in the shallows
    if logs >= 6:
        break
    c, d, a = rng.uniform(-13.0, 13.0), rng.uniform(-14.0, 18.0), rng.uniform(0, math.pi)
    ends = [(c + s * 1.7 * math.cos(a), d + s * 1.7 * math.sin(a)) for s in (-1, 0, 1)]
    cells = [cell(ec, ed) for ec, ed in ends]
    if PL.r(*xy(c, d)) > PL.reach - 3.0 or any(kind not in ('floor', 'shelf') or z != cells[0][0] for z, kind in cells):
        continue
    logs += 1
    tube(f'log{logs}', M['plLog'], [PL.p(*xy(ec, ed), cells[0][0] - 0.06) for ec, ed in (ends[0], ends[2])], 0.17 * S).data.use_fill_caps = True

PEOPLE = [(-9.4, 7.1, LC), (-4.0, 6.9, LC), (2.0, 6.3, LC), (8.0, 6.6, LC), (-1.0, 4.9, (LB + LC) / 2), (-7.5, barrier(1, -7.5) - crest(1, -7.5) - 1.3, LB),
          (3.5, barrier(1, 3.5) - crest(1, 3.5) - 1.3, LB), (6.5, barrier(1, 6.5) - crest(1, 6.5) - 1.3, LB), (-7.0, barrier(0, -7.0) - crest(0, -7.0) - 1.3, LA)]
K.people([(*xy(c, d), z) for c, d, z in PEOPLE], PL.people_scale(1.0), seed=1949)
K.build({'plank': M['plPlank']})
ROUND_MATS = {'beech': M['plBeech'], 'beechB': M['plBeechB'], 'beechC': M['plBeechC'], 'shrub': M['plShrub'], 'mound': M['plMound'], 'spray': M['plSpray']}
for role, blobs in ROUND.items():
    blob_cloud(f'pl{role}Round', ROUND_MATS[role], blobs, subdivisions=3)
render('plitvice')

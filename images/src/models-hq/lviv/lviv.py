# Lviv's Rynok Square in the high-quality look (hq.py), laid out in metres with north up: the Town
# Hall in the middle of the square, its four classical storeys, the rusticated ground floor, the low
# metal roof, and its tower: the shaft with its corner pilasters, the clock stage with a dial on every
# side, the gallery's balustrade, the octagonal belfry, the green copper dome and lantern, the flag on
# top; the four corner fountains with their gods on pedestals in octagonal basins (Neptune and Adonis
# the scanned St John of Nepomuk in _sources/nepomuk/, CC0; Diana and Amphitrite the scanned Madonnina
# in _sources/madonnina/, UBICA.srl, CC BY 4.0, all in grey stone); the tall narrow townhouses in every
# colour round the square, the Black House's dark front among them, their red and grey roofs and
# Renaissance attics; the streets leaving at the corners, the old town round about, and people.
# Run: blender -b --factory-startup -P lviv.py -- lviv-1024.png 1024 lviv.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1356)
S = 0.0115              # metres to the tile's units
TURN = -12.0            # seen from the south-south-west, the Town Hall's south front across the square
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale
SX, SY = 71.0, 64.0     # the square's half-width and half-depth
ROW = 22.0              # the townhouses' depth

M['hall'] = cavity(material('ratushaStone', '#e8dfca', 0.6, vary='#ddd2ba', vary_scale=22, bump=0.08, bump_scale=160), 0.02, 0.45)
M['relief'] = cavity(material('ratushaRelief', '#f3ecdc', 0.55, vary='#e8e0cc', vary_scale=22, bump=0.06, bump_scale=160), 0.015, 0.5)
M['rustic'] = cavity(banded(material('ratushaRustic', '#ddd2b9', 0.66, vary='#d2c6ab', vary_scale=22, bump=0.1, bump_scale=160), 'Z', 0.314 / (0.8 * S), strength=0.6), 0.02, 0.45)
M['frame'] = material('lvivFrame', '#f5f1e8', 0.5)
M['glass'] = material('lvivGlass', '#2c3540', 0.22, vary='#38434f', vary_scale=30)
M['dark'] = material('lvivOpening', '#24221f', 0.85)
M['copper'] = material('ratushaCopper', '#4f9a7f', 0.45, vary='#5aa88b', vary_scale=18, bump=0.05, bump_scale=200, metallic=0.2)
M['tin'] = cavity(banded(material('lvivTin', '#6f7a78', 0.45, vary='#66706e', vary_scale=14, metallic=0.3), 'Z', 0.314 / (0.5 * S), strength=0.3), 0.02, 0.6)
M['tiles'] = banded(material('lvivTiles', '#a5523a', 0.7, vary='#b8634a', vary_scale=24, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.35 * S), strength=0.45)
M['gold'] = material('lvivGold', '#e3ae36', 0.3, metallic=0.9)
M['dial'] = material('clockDial', '#f6f3ea', 0.4)
M['blue'] = material('flagBlueUA', '#1f5fbf', 0.6)
M['yellow'] = material('flagYellowUA', '#f4cf1f', 0.6)
M['statueStone'] = material('fountainStone', '#b9b3a6', 0.7, vary='#a9a396', vary_scale=20, bump=0.1, bump_scale=200)
M['basin'] = cavity(material('basinStone', '#cfc8b8', 0.7, vary='#c2bbab', vary_scale=20, bump=0.1, bump_scale=200), 0.02, 0.5)
M['square'] = ashlar('rynokPaving', '#b8ada0', '#a39889', '#c3b9ad', 0.9, 0.9, S, rough=0.85)
M['cobbles'] = ashlar('lvivCobbles', '#8f877c', '#7c756b', '#9a9287', 0.5, 0.5, S, rough=0.9)
FRONTS = ['#e7b65a', '#e3a19a', '#a8c49a', '#9fbad4', '#f0e2bf', '#cd7a4f', '#efe9dc', '#f1d27a', '#c9a6cf', '#93b8a6', '#e8c9a0', '#d98b6a']
FRONT_MATS = [cavity(material(f'lvivFront{k}', c, 0.75, vary=c, vary_scale=30, bump=0.06, bump_scale=300), 0.02, 0.5) for k, c in enumerate(FRONTS)]
FRONT_MATS.append(cavity(material('blackHouse', '#3d3a36', 0.8, vary='#4a4641', vary_scale=20, bump=0.3, bump_scale=200), 0.02, 0.5))
BLACK = len(FRONT_MATS) - 1


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def plan(pts):
    return [(x * S, y * S) for x, y in pts]


def spec(x, y, z, w, h, normal, shape='rect'):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def corners(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def solid(name, mat, pts, z0, z1):
    bm = bmesh.new()
    prism(bm, pts, z0, z1)
    return finish(name, bm, mat, smooth_sides=False)


def turned(bm, profile, base, segs=10):
    """A small solid of revolution from (radius, height) metres, into bm."""
    rings = [[bm.verts.new(base + Vector((r * S * math.cos(2 * math.pi * k / segs), r * S * math.sin(2 * math.pi * k / segs), z * S))) for k in range(segs)] for r, z in profile]
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


class Front:
    """A façade's line from a to b (metres): u along it, v out of it on its right-hand side, z up."""

    def __init__(self, a, b):
        self.a = a
        self.length = math.hypot(b[0] - a[0], b[1] - a[1])
        self.t = ((b[0] - a[0]) / self.length, (b[1] - a[1]) / self.length)
        self.n = (self.t[1], -self.t[0])

    def at(self, u, v):
        return (self.a[0] + self.t[0] * u + self.n[0] * v, self.a[1] + self.t[1] * u + self.n[1] * v)

    def piece(self, bm, u0, u1, v0, v1, z0, z1):
        prism(bm, [self.at(u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], z0, z1)


BEFORE = set(bpy.data.objects)
HALL, REL, RUS, BAL, GOLD = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN, ARCHED, DARK = [], [], []

# ------------------------------------------------------------------ the ground: the old town's cobbles, the square's paving
slab('town', M['cobbles'], plan(corners(-140.0, 140.0, -140.0, 140.0)), G - 0.001, G + 0.0012, margin=0.006)
slab('rynok', M['square'], plan(corners(-SX, SX, -SY, SY)), G - 0.001, G + 0.0018, margin=0.01)


# ------------------------------------------------------------------ the Town Hall
def balusters(f, u0, u1, v, z, h=1.0):
    n = max(1, int((u1 - u0) / 0.6))
    for k in range(n):
        q = f.at(u0 + (u1 - u0) * (k + 0.5) / n, v)
        bmesh.ops.create_cone(BAL, cap_ends=True, segments=6, radius1=0.19 * S, radius2=0.12 * S, depth=h * S, matrix=Matrix.Translation(P(q[0], q[1], z + h / 2)))
    f.piece(REL, u0, u1, v - 0.4, v + 0.4, z + h, z + h + 0.25)


HX, HY, HZ = 30.0, 24.0, 20.5       # the hall's half-width, half-depth and height
WINGS = [(-HX, HX, -HY, -12.0, 'x'), (-HX, HX, 12.0, HY, 'x'), (-HX, -22.0, -12.0, 12.0, 'y'), (22.0, HX, -12.0, 12.0, 'y'), (-7.0, 7.0, -12.0, 12.0, 'y')]
for k, (x0, x1, y0, y1, along) in enumerate(WINGS):
    solid(f'hallWing{k}', M['hall'], corners(x0, x1, y0, y1), 0.0, HZ)
    rise = min(x1 - x0, y1 - y0) * 0.28
    gable_roof(f'hallRoof{k}', M['tin'], x0 * S, x1 * S, y0 * S, y1 * S, G + (HZ + 0.2) * S, rise * S, over=0.002, along=along)
for x0, x1 in ((-22.0, -7.0), (7.0, 22.0)):                    # the two courtyards' walls, round either side of the tower's wing
    yard = [(x0, -12.0), (x0, 12.0), (x1, 12.0), (x1, -12.0)]
    for a, b in zip(yard, yard[1:] + yard[:1]):
        f = Front(a, b)
        n = max(2, int(f.length / 3.6))
        for k in range(n):
            q = f.at(f.length * (k + 0.5) / n, 0.0)
            for z, h in ((1.2, 3.0), (7.2, 3.0), (11.4, 2.8), (15.2, 2.0)):
                WIN.append(spec(q[0], q[1], z, 1.3, h, f.n))
for a, b in (((-HX, -HY), (HX, -HY)), ((HX, -HY), (HX, HY)), ((HX, HY), (-HX, HY)), ((-HX, HY), (-HX, -HY))):
    f = Front(a, b)
    L = f.length
    f.piece(RUS, -0.3, L + 0.3, -0.01, 0.3, 0.0, 5.6)
    f.piece(REL, -0.3, L + 0.3, 0.0, 0.5, 5.6, 6.1)
    f.piece(REL, 0.0, L, 0.0, 0.35, 17.8, 19.0)
    f.piece(REL, -0.5, L + 0.5, -0.2, 0.9, 19.0, 19.7)
    f.piece(HALL, 0.0, L, 0.0, 0.4, 19.7, HZ + 0.6)
    mid = L / 2
    n = 2 * int(L / 7.2) + 1                    # an odd number of bays, one in the middle
    sp = L / n
    half = 2.5 * sp                             # the middle five bays, stepped forward
    f.piece(HALL, mid - half - 0.6, mid + half + 0.6, -0.01, 0.7, 0.0, 19.0)
    for u in (mid - half, mid - 1.5 * sp, mid + 1.5 * sp, mid + half):
        f.piece(REL, u - 0.5, u + 0.5, 0.7, 1.05, 6.1, 17.8)                           # its pilasters
        f.piece(REL, u - 0.65, u + 0.65, 0.7, 1.15, 17.2, 17.8)
    for k in range(n):
        u = sp * (k + 0.5)
        v = 0.7 if abs(u - mid) < half else 0.0
        q = f.at(u, v + 0.3)
        if k == n // 2 and a[1] == -HY:
            DARK.append(spec(q[0], q[1], 0.0, 2.6, 4.6, f.n, 'round'))                  # the south door
        else:
            ARCHED.append(spec(q[0], q[1], 0.9, 1.6, 3.6, f.n, 'round'))
        q = f.at(u, v)
        for z, h in ((7.2, 3.0), (11.4, 2.8), (15.2, 2.0)):
            WIN.append(spec(q[0], q[1], z, 1.4, h, f.n))
        f.piece(REL, u - 1.0, u + 1.0, v, v + 0.3, 10.3, 10.55)
    balusters(Front(f.at(mid - half, 1.2), f.at(mid + half, 1.2)), 0.0, 2 * half, 0.0, 6.1, 0.9)  # the balcony over the door
    f.piece(REL, mid - half - 0.2, mid + half + 0.2, 0.7, 1.6, 5.9, 6.1)

# the tower: the shaft, the clock stage, the gallery, the octagonal belfry, the dome, the lantern and the flag
T = 6.0
solid('towerShaft', M['hall'], corners(-T, T, -T, T), HZ, 50.5)
for a, b in (((-T, -T), (T, -T)), ((T, -T), (T, T)), ((T, T), (-T, T)), ((-T, T), (-T, -T))):
    f = Front(a, b)
    for u in (0.0, 2 * T):
        f.piece(REL, u - 0.9, u + 0.9, -0.9, 0.35, HZ, 50.5)                           # the corner pilasters
    for z in (31.0, 43.5):
        f.piece(REL, -0.9, 2 * T + 0.9, 0.0, 0.5, z, z + 0.6)                           # string courses
    q = f.at(T, 0.0)
    for z, h in ((25.0, 4.2), (34.0, 5.6)):
        ARCHED.append(spec(q[0], q[1], z, 1.7, h, f.n, 'round'))
    q = f.at(T, 0.25)
    cylinder(f'clockFace{a}', M['dial'], 2.3 * S, 0.3 * S, (0, 0, 0), segs=40, matrix=Matrix.Translation(P(q[0], q[1], 47.0)) @ Matrix.Rotation(math.atan2(f.n[1], f.n[0]), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    annulus(f'clockRim{a}', M['gold'], 2.5 * S, 2.25 * S, -0.2 * S, 0.2 * S, segs=40, matrix=Matrix.Translation(P(*f.at(T, 0.45), 47.0)) @ Matrix.Rotation(math.atan2(f.n[1], f.n[0]), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    hand = f.at(T, 0.62)
    box_m(f'clockHour{a}', M['gold'], Matrix.Translation(P(hand[0], hand[1], 47.5)) @ Matrix.Rotation(math.atan2(f.n[1], f.n[0]), 4, 'Z'), (0.12 * S, 0.25 * S, 1.1 * S))
    box_m(f'clockMinute{a}', M['gold'], Matrix.Translation(P(*f.at(T + 0.8, 0.62), 47.0)) @ Matrix.Rotation(math.atan2(f.n[1], f.n[0]), 4, 'Z'), (0.12 * S, 1.6 * S, 0.2 * S))
    f.piece(REL, -1.2, 2 * T + 1.2, -0.3, 0.9, 50.5, 51.5)                              # the cornice
    balusters(f, -1.0, 2 * T + 1.0, 0.6, 51.5)
OCT_R = 4.8
OCT = [(OCT_R * math.cos(math.pi / 8 + k * math.pi / 4), OCT_R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
solid('belfry', M['hall'], OCT, 51.5, 59.0)
solid('belfryCornice', M['relief'], [(x * 1.12, y * 1.12) for x, y in OCT], 58.6, 59.4)
for k, ((x0, y0), (x1, y1)) in enumerate(zip(OCT, OCT[1:] + OCT[:1])):
    f = Front((x0, y0), (x1, y1))
    q = f.at(f.length / 2, 0.0)
    DARK.append(spec(q[0], q[1], 52.6, 1.8, 4.8, f.n, 'round'))
    cylinder(f'belfryColumn{k}', M['relief'], 0.32 * S, 7.0 * S, P(x0 * 1.04, y0 * 1.04, 51.6), segs=10)
lathe('dome', M['copper'], [(r * S, z * S) for r, z in ((OCT_R * 1.08, 0.0), (OCT_R * 1.04, 1.0), (OCT_R * 0.86, 2.8), (OCT_R * 0.5, 4.4), (1.3, 5.1), (1.1, 5.3))], P(0, 0, 59.4), segs=48, smooth=True)
cylinder('lantern', M['hall'], 1.3 * S, 2.6 * S, P(0, 0, 64.6), segs=8)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    DARK.append(spec(1.22 * math.cos(a), 1.22 * math.sin(a), 65.0, 0.45, 1.6, (math.cos(a), math.sin(a)), 'round'))
lathe('lanternDome', M['copper'], [(r * S, z * S) for r, z in ((1.5, 0.0), (1.35, 0.5), (0.8, 1.1), (0.25, 1.5), (0.1, 1.9))], P(0, 0, 67.2), segs=24, smooth=True)
cylinder('ball', M['gold'], 0.35 * S, 0.6 * S, P(0, 0, 69.0), segs=12)
cylinder('flagpole', M['gold'], 0.16 * S, 5.0 * S, P(0, 0, 69.5), segs=8)
box_m('flagBlue', M['blue'], Matrix.Translation(P(1.9, 0.0, 73.6)), (3.6 * S, 0.12 * S, 1.2 * S))
box_m('flagYellow', M['yellow'], Matrix.Translation(P(1.9, 0.0, 72.4)), (3.6 * S, 0.12 * S, 1.2 * S))

# ------------------------------------------------------------------ the corner fountains and their gods
def scan_mesh(folder, cut, height):
    """A scanned figure cut from its base, stood `height` metres tall at the origin, as a mesh copies share."""
    src = import_model(folder, folder + 'Figure')
    stand_sourced(src, cut=cut, turn=0.0, height=height * S, z=0.0, mat=M['statueStone'], report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


GODS = {'nepomuk': scan_mesh('nepomuk', 0.2, 2.8), 'madonnina': scan_mesh('madonnina', 0.34, 2.8)}
BASIN = [(4.2 * math.cos(math.pi / 8 + k * math.pi / 4), 4.2 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
for k, (sx, sy, god) in enumerate(((-1, -1, 'madonnina'), (1, -1, 'nepomuk'), (1, 1, 'madonnina'), (-1, 1, 'nepomuk'))):
    cx, cy = sx * (HX + 11.0), sy * (HY + 9.0)
    outer = [(cx + x, cy + y) for x, y in BASIN]
    inner = [(cx + x * 0.86, cy + y * 0.86) for x, y in BASIN]
    bm = bmesh.new()
    for (a0, a1), (b0, b1) in zip(zip(outer, outer[1:] + outer[:1]), zip(inner, inner[1:] + inner[:1])):
        prism(bm, [a0, a1, b1, b0], 0.0, 0.9)
    finish(f'basin{k}', bm, M['basin'], smooth_sides=False)
    solid(f'basinWater{k}', M['water'], inner, -0.2, 0.6)
    solid(f'godPedestal{k}', M['basin'], corners(cx - 0.9, cx + 0.9, cy - 0.9, cy + 0.9), 0.0, 3.2)
    solid(f'godCornice{k}', M['basin'], corners(cx - 1.1, cx + 1.1, cy - 1.1, cy + 1.1), 3.0, 3.4)
    ob = bpy.data.objects.new(f'god{k}', GODS[god])
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(P(cx, cy, 3.4)) @ Matrix.Rotation(math.atan2(-cy, -cx) + math.pi / 2, 4, 'Z')    # facing the Town Hall
    for j in range(4):
        a = math.pi / 4 + j * math.pi / 2
        cylinder(f'spout{k}{j}', M['water'], 0.12 * S, 1.0 * S, P(cx + 1.6 * math.cos(a), cy + 1.6 * math.sin(a), 0.5), segs=8, r2=0.04 * S)

# ------------------------------------------------------------------ the townhouses round the square
BODIES = [bmesh.new() for _ in FRONT_MATS]
TILES, TIN = bmesh.new(), bmesh.new()


def townhouse(f, u0, u1, depth, floors, k, roof):
    """A townhouse on front f from u0 to u1, `depth` metres back from it, `floors` storeys, front colour
    k, under a pitched roof of tiles or tin or behind a Renaissance attic with its little merlons."""
    w = u1 - u0
    H = 5.0 + 3.8 * (floors - 1) + 1.0
    f.piece(BODIES[k], u0, u1, -depth, 0.0, 0.0, H)
    f.piece(REL, u0, u1, 0.0, 0.45, H - 0.7, H - 0.2)
    f.piece(REL, u0, u1, 0.0, 0.25, 4.6, 4.85)
    back = Front(f.at(u1, -depth), f.at(u0, -depth))
    n = max(2, int(w / 3.0))
    for face, start in ((f, u0), (back, 0.0)):
        for j in range(n):
            q = face.at(start + w * (j + 0.5) / n, 0.0)
            ARCHED.append(spec(q[0], q[1], 0.8, 1.5, 3.2, face.n, 'round'))
            for s in range(1, floors):
                WIN.append(spec(q[0], q[1], 5.6 + 3.8 * (s - 1), 1.2, 2.3, face.n))
    if roof == 'attic':
        f.piece(BODIES[k], u0, u1, -0.4, 0.0, H, H + 2.2)
        for j in range(int(w / 1.2)):
            u = u0 + w * (j + 0.5) / int(w / 1.2)
            f.piece(REL, u - 0.3, u + 0.3, -0.4, 0.0, H + 2.2, H + 2.8)
        f.piece(TIN, u0, u1, -depth, -0.4, H - 0.1, H + 0.2)
    else:
        bm = TILES if roof == 'tiles' else TIN
        dd = min(depth, 12.0)                   # the pitched roof covers the front range, at most 12 metres deep
        tri = [(-dd, H), (0.3, H), (0.15 - dd / 2, H + 5.5 * dd / 12.0)]
        add_prism(bm, [bm.verts.new(P(*f.at(u0, v), z)) for v, z in tri], [bm.verts.new(P(*f.at(u1, v), z)) for v, z in tri])
        if depth > 12.5:
            f.piece(TIN, u0, u1, -depth, -12.0, H - 0.1, H + 0.2)


def row(a, b, length, black=None):
    """A row of townhouses along the square's side from a to b, its fronts facing the square; the
    house over `black` metres along it the Black House."""
    f = Front(a, b)
    u = 0.0
    while u < length - 4.0:
        w = min(rng.uniform(8.5, 13.0), length - u)
        k = rng.randrange(len(FRONT_MATS) - 1)
        roof = rng.choice(('tiles', 'tiles', 'tin', 'attic'))
        if black is not None and u <= black < u + w:
            k, roof = BLACK, 'tiles'
        for depth in (ROW, 12.0):
            if all(math.hypot(*f.at(uu, vv)) < RC - 1.0 for uu in (u, u + w) for vv in (0.0, -depth)):
                townhouse(f, u, u + w, depth, rng.choice((3, 4, 4, 4, 5)), k, roof)
                break
        u += w


row((-SX, SY), (SX, SY), 2 * SX)                        # the north side, facing south
row((SX, -SY), (-SX, -SY), 2 * SX)                      # the south side, facing north
row((SX, SY), (SX, -SY), 2 * SY, black=38.0)            # the east side, facing west, the Black House near its north end
row((-SX, -SY), (-SX, SY), 2 * SY)                      # the west side, facing east
# a house on each corner's block, an 8-metre street left either way between it and the rows
for sx in (-1, 1):
    for sy in (-1, 1):
        x0, x1 = sorted((sx * (SX + 8.0), sx * (SX + 22.0)))
        y = sy * (SY + 8.0)
        f = Front((x0, y), (x1, y)) if sy > 0 else Front((x1, y), (x0, y))
        if all(math.hypot(x, yy) < RC - 1.0 for x in (x0, x1) for yy in (y, y + sy * 14.0)):
            townhouse(f, 0.0, 14.0, 14.0, 4, rng.randrange(len(FRONT_MATS) - 1), 'tiles')

# the old town beyond the rows, out to the rim
KEEP_OUT = [(-SX - ROW, SX + ROW, -SY - ROW, SY + ROW), (SX, SX + 8.0, -200.0, 200.0), (-SX - 8.0, -SX, -200.0, 200.0),
            (-200.0, 200.0, SY, SY + 8.0), (-200.0, 200.0, -SY - 8.0, -SY)]


def fits(x, y, w, d):
    for u in (-w / 2, 0.0, w / 2):
        for v in (-d / 2, 0.0, d / 2):
            if math.hypot(x + u, y + v) > RC - 1.2:
                return False
            if any(r[0] < x + u < r[1] and r[2] < y + v < r[3] for r in KEEP_OUT):
                return False
    return True


for gx in range(-150, 151, 12):
    for gy in range(-150, 151, 11):
        for w, d in ((11.0, 10.0), (9.0, 8.5), (7.0, 7.0)):
            if fits(gx, gy, w, d):
                face = Front((gx - w / 2, gy - d / 2), (gx + w / 2, gy - d / 2))
                townhouse(face, 0.0, w, min(d, 12.0), rng.choice((3, 3, 4)), rng.randrange(len(FRONT_MATS) - 1), rng.choice(('tiles', 'tiles', 'tin')))
                break
for k, bm in enumerate(BODIES):
    finish(f'townhouses{k}', bm, FRONT_MATS[k], smooth_sides=False)
finish('tileRoofs', TILES, M['tiles'], smooth_sides=False)
finish('tinRoofs', TIN, M['tin'], smooth_sides=False)

# ------------------------------------------------------------------ the pieces gathered by material, the windows
finish('hallWork', HALL, M['hall'], smooth_sides=False)
finish('reliefWork', REL, M['relief'], smooth_sides=False)
finish('rustication', RUS, M['rustic'], smooth_sides=False)
finish('balusters', BAL, M['relief'], smooth_all=True)
finish('gilding', GOLD, M['gold'], smooth_sides=False)
glazed('windows', WIN, M['frame'], glass=M['glass'], depth=0.25 * S)
glazed('arches', ARCHED, M['frame'], glass=M['glass'], depth=0.25 * S, bars=False)
windows('openings', M['dark'], DARK, depth=0.5 * S)

# ------------------------------------------------------------------ people on the square
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
k = 0
while k < 40:
    x, y = rng.uniform(-SX + 3.0, SX - 3.0), rng.uniform(-SY + 3.0, SY - 3.0)
    if abs(x) < HX + 2.0 and abs(y) < HY + 2.0:
        continue
    person(f'p{k}', x * S, y * S, rng.random() * 6.28, SHIRTS[k % 5], scale=PS, z=G + 0.0018)
    k += 1

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('lviv')

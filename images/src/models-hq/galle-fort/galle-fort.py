# Galle Fort in the high-quality look (hq.py), laid out in metres (a corner of the fort, its streets drawn
# closer together than they are): the Dutch ramparts of granite and coral on the Indian Ocean, their
# grassy walk with its low parapet, Flag Rock bastion with its flagpole and the Point Utrecht bastion
# with the white lighthouse on it, cannons on the bastions, boulders and surf at the walls' feet and a
# beach of sand; across Rampart Street the white Meeran mosque with its baroque gable and two domed
# towers, the old town's single- and two-storey houses with their verandas, shutters and red tiled
# roofs, the Dutch Reformed Church with its curved gable and bell turret, All Saints' grey stone church
# and spire, the clock tower; coconut palms and a great banyan, tuk-tuks in the streets, people on the
# ramparts, and two stilt fishermen on their poles in the sea.
# Run: blender -b --factory-startup -P galle-fort.py -- galle-fort-1024.png 1024 galle-fort.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='water')
rng = random.Random(6021)
S = 0.032
TURN = math.radians(-26.0)
SEA = 0.6                                             # the sea's surface over the turf, in metres
RAMP, TOWN = 7.0, 3.2                                 # the rampart walk and the town's streets, over the sea

M['ocean'] = material('galleSea', '#1d8797', 0.08, vary='#27a0ad', vary_scale=6, bump=0.06, bump_scale=30, coat=0.6)
M['foam'] = material('galleFoam', '#f1f6f5', 0.6, vary='#e1ecec', vary_scale=40)
M['rampart'] = cavity(masonry('galleRampart', '#87816f', '#4b473f', scale=1 / (0.55 * S), rough=0.9, vary='#9c9684'), 0.02, 0.55)
M['gGrass'] = material('galleGrass', '#6c9a3c', 0.85, vary='#7cab48', vary_scale=10, bump=0.35, bump_scale=220)
M['gPath'] = material('rampartPath', '#b9a685', 0.9, vary='#ab987a', vary_scale=20, bump=0.2, bump_scale=300)
M['gRock'] = material('galleGranite', '#45413c', 0.8, vary='#57524b', vary_scale=8, bump=0.5, bump_scale=120)
M['gSand'] = material('galleSand', '#e6d3a6', 0.9, vary='#dcc898', vary_scale=12, bump=0.2, bump_scale=300)
M['asphalt'] = material('galleStreets', '#6c6a66', 0.85, vary='#615f5b', vary_scale=30, bump=0.15, bump_scale=300)
M['tilesX'] = banded(material('galleTilesX', '#b4553a', 0.7, vary='#a24a32', vary_scale=40, bump=0.2, bump_scale=300), 'X', 1 / (0.28 * S), 0.3)
M['tilesY'] = banded(material('galleTilesY', '#b4553a', 0.7, vary='#a24a32', vary_scale=40, bump=0.2, bump_scale=300), 'Y', 1 / (0.28 * S), 0.3)
M['mosque'] = cavity(material('meeranWhite', '#f6f4ee', 0.55, vary='#eeebe3', vary_scale=40), 0.02, 0.65)
M['mGreen'] = material('meeranGreen', '#2f7a55', 0.5)
M['shutter'] = material('shutterGreen', '#3e6f52', 0.6, vary='#36634a', vary_scale=60)
M['shutterBlue'] = material('shutterBlue', '#3f6c8f', 0.6)
M['lhWhite'] = material('galleLighthouse', '#f5f4ef', 0.5, vary='#ecebe5', vary_scale=40)
M['lantern'] = material('lanternGlass', '#3a5260', 0.15, metallic=0.3, coat=0.6)
M['lhBlack'] = material('lanternBlack', '#28292b', 0.45, metallic=0.4)
M['allSaints'] = cavity(masonry('allSaintsStone', '#8e8b84', '#5f5c56', scale=1 / (0.45 * S), rough=0.9, vary='#7f7c75'), 0.02, 0.6)
M['spire'] = material('allSaintsSpire', '#6e6c68', 0.7, vary='#62605c', vary_scale=60)
M['clockFace'] = material('clockFace', '#f4efe0', 0.5)
M['iron'] = material('cannonIron', '#2a2a2b', 0.5, metallic=0.5)
M['tukGreen'] = material('tukGreen', '#2f7d46', 0.45, coat=0.4)
M['tukRed'] = material('tukRed', '#b8322b', 0.45, coat=0.4)
M['tukTop'] = material('tukCanopy', '#1f1f21', 0.7)
M['palm'] = material('palmTrunk', '#8a7458', 0.85, vary='#7a6448', vary_scale=30, bump=0.4, bump_scale=200)
M['frond'] = material('palmFrond', '#4f8a32', 0.7, vary='#5f9a3a', vary_scale=20, sss=0.1)
M['pole'] = material('stiltPole', '#7b6448', 0.85)
M['flagRed'] = material('flagMaroon', '#8d1c2b', 0.7)
M['recessG'] = material('galleRecess', '#2a2624', 0.9)
PLASTER = {name: cavity(material(f'galle{name}', base, 0.75, vary=vary, vary_scale=40), 0.02, 0.7) for name, base, vary in (
    ('White', '#f2eee4', '#e9e4d8'), ('Cream', '#eee0bc', '#e5d5ae'), ('Yellow', '#ebcf84', '#e2c474'), ('Blue', '#b3cfd8', '#a6c3cc'),
    ('Mint', '#bfdac4', '#b1cfb7'), ('Ochre', '#d9a35e', '#cf9652'), ('Pink', '#e9c2b6', '#e0b4a7'))}


def P(x, y, z):
    return Vector((x * S, y * S, G + (z + SEA) * S))


def Z(z):
    return G + (z + SEA) * S


def xy(x, y):
    return (x * S, y * S)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def box3(bm, x0, y0, x1, y1, z0, z1):
    cube(bm, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0)


def hip(bm, x0, y0, x1, y1, z0, rise):
    """A hipped roof on a rectangle, into a mesh."""
    cx, cy, w2, d2 = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    r = max(0.1, abs(w2 - d2))
    top = [(cx - r, cy - 0.1), (cx + r, cy - 0.1), (cx + r, cy + 0.1), (cx - r, cy + 0.1)] if w2 >= d2 else \
          [(cx - 0.1, cy - r), (cx + 0.1, cy - r), (cx + 0.1, cy + r), (cx - 0.1, cy + r)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [bm.verts.new(P(x, y, z0 + rise)) for x, y in top])


def gable_y(bm, x0, x1, y0, y1, z0, rise):
    """A pitched roof with its ridge running along y, into a mesh."""
    xm = (x0 + x1) / 2
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in ((x0, z0), (x1, z0), (xm, z0 + rise))], [bm.verts.new(P(x, y1, z)) for x, z in ((x0, z0), (x1, z0), (xm, z0 + rise))])


def front_prism(bm, outline, y0, y1, cx=0.0):
    """A solid from an outline in the (x, z) plane, from y0 back to y1: a gable or a facade."""
    add_prism(bm, [bm.verts.new(P(cx + x, y0, z)) for x, z in outline], [bm.verts.new(P(cx + x, y1, z)) for x, z in outline])


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lattice(i, j):
    v = math.sin(i * 127.1 + j * 311.7) * 43758.5453
    return v - math.floor(v)


def vnoise(x, y):
    """Smooth value noise in -1..1."""
    i, j = math.floor(x), math.floor(y)
    fx, fy = x - i, y - j
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = lattice(i, j) + (lattice(i + 1, j) - lattice(i, j)) * sx
    b = lattice(i, j + 1) + (lattice(i + 1, j + 1) - lattice(i, j + 1)) * sx
    return 2.0 * (a + (b - a) * sy) - 1.0


# ------------------------------------------------------------------ the ramparts' line, and the ground in and out of them
WALL = [(-44.8, 8.8), (-38.0, 2.0), (-31.0, -1.0), (-27.0, -12.0), (-19.0, -8.0), (-11.0, -12.0), (-3.0, -15.0), (8.0, -30.0), (19.0, -17.0),
        (27.0, -13.0), (37.0, -3.0), (45.5, 3.5)]  # the walls' sea face, Flag Rock's and Point Utrecht's bastions on it
LHX, LHY = 8.0, -21.5                                 # the lighthouse
MX, MY0, MY1 = 1.0, 6.0, 17.0                         # the mosque: its middle, its front, its back
LANES_X = ((-17.0, -13.0), (17.5, 21.5))              # the streets up from the ramparts to Church Street, behind


def wall_y(x):
    for (ax, ay), (bx, by) in zip(WALL, WALL[1:]):
        if ax <= x <= bx:
            return ay + (by - ay) * (x - ax) / (bx - ax)
    return WALL[0][1] if x < WALL[0][0] else WALL[-1][1]


def wall_d(x, y):
    """How far inland of the walls' sea face (negative out to sea)."""
    best = 1e9
    for (ax, ay), (bx, by) in zip(WALL, WALL[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best if y > wall_y(x) else -best


def height(x, y):
    d = wall_d(x, y)
    if d < 0.0:
        shore = 0.8 if x > -31.0 else 0.4
        return -2.0 + (2.0 + shore) * smooth((d + 8.0) / 8.0) + 0.3 * vnoise(x / 3.0, y / 3.0) * smooth((d + 8.0) / 4.0)
    if d < 8.0:
        return 0.8 + (RAMP - 0.8) * smooth(d / 0.8)
    return RAMP + (TOWN - RAMP) * smooth((d - 8.0) / 3.0)


def on_street(x, y):
    d = wall_d(x, y)
    return 11.0 < d < 15.0 or 30.0 < d < 33.5 or (11.0 < d < 33.5 and any(a < x < b for a, b in LANES_X))


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    d = wall_d(xm, ym)
    if d < 0.0:
        return 3 if xm < -31.0 else 2
    if d < 11.0:
        if d > 0.8 and nz > 0.9 and 2.8 < d < 4.6:
            return 1
        return 0
    return 4 if on_street(xm, ym) else 0


land = terrain('fort', lambda x, y: max(-0.004, (height(x / S, y / S) + SEA) * S), [M['gGrass'], M['gPath'], M['gRock'], M['gSand'], M['asphalt']],
               pick, rings=220, segs=660)
slab('sea', M['ocean'], [(-2.0, -2.0), (2.0, -2.0), (2.0, 2.0), (-2.0, 2.0)], G - 0.003, G + SEA * S, margin=0.015)
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the rampart walls: a battered sea face, a low parapet on top
NORMALS = []
for (ax, ay), (bx, by) in zip(WALL, WALL[1:]):
    L = math.hypot(bx - ax, by - ay)
    NORMALS.append((-(by - ay) / L, (bx - ax) / L))


def offset(i, d):
    """The walls' line at vertex i moved d inland, mitred at the corners."""
    x, y = WALL[i]
    if i == 0 or i == len(WALL) - 1:
        n = NORMALS[0] if i == 0 else NORMALS[-1]
        return x + n[0] * d, y + n[1] * d
    n1, n2 = NORMALS[i - 1], NORMALS[i]
    mx, my = n1[0] + n2[0], n1[1] + n2[1]
    ml = math.hypot(mx, my)
    mx, my = mx / ml, my / ml
    k = d / (mx * n1[0] + my * n1[1])
    return x + mx * k, y + my * k


PROFILE = [(-1.4, -1.6), (0.0, RAMP + 0.65), (0.75, RAMP + 0.65), (0.75, RAMP - 0.4), (-0.2, RAMP - 0.4), (-0.2, -1.6)]
RW = bmesh.new()
rows = [[RW.verts.new(P(*offset(i, d), z)) for d, z in PROFILE] for i in range(len(WALL))]
for ra, rb in zip(rows, rows[1:]):
    for k in range(len(PROFILE)):
        j = (k + 1) % len(PROFILE)
        RW.faces.new((ra[k], ra[j], rb[j], rb[k]))
RW.faces.new(rows[0])
RW.faces.new(list(reversed(rows[-1])))
finish('ramparts', RW, M['rampart'], smooth_sides=False)
# a string course along the parapet's foot, the sentry box on Flag Rock
SC = bmesh.new()
rows = [[SC.verts.new(P(*offset(i, d), z)) for d, z in ((-0.3, RAMP - 0.6), (0.0, RAMP - 0.6), (0.0, RAMP - 0.2), (-0.3, RAMP - 0.2))] for i in range(len(WALL))]
for ra, rb in zip(rows, rows[1:]):
    for k in range(4):
        j = (k + 1) % 4
        SC.faces.new((ra[k], ra[j], rb[j], rb[k]))
lathe('sentryBox', M['rampart'], [(1.6 * S, 0.0), (1.6 * S, 2.6 * S), (1.9 * S, 2.8 * S), (1.9 * S, 3.0 * S), (1.0 * S, 3.9 * S), (0.0, 4.2 * S)],
      P(-26.4, -9.6, RAMP - 0.2), segs=16)
finish('stringCourse', SC, M['lhWhite'], smooth_sides=False)
DARK, WIN, SHUT, SHUT_B = [], [], [], []
DARK.append((*xy(-26.4, -11.25), Z(RAMP + 0.4), 0.9 * S, 1.6 * S, (0, -1), 'round'))

# ------------------------------------------------------------------ the lighthouse on Point Utrecht
LZ = RAMP
lathe('lighthouseBase', M['lhWhite'], [(4.2 * S, 0.0), (4.2 * S, 1.0 * S), (3.9 * S, 1.2 * S), (0.0, 1.2 * S)], P(LHX, LHY, LZ - 0.2), segs=40)
lathe('lighthouse', M['lhWhite'], [(3.0 * S, 0.0), (3.0 * S, 1.4 * S), (2.6 * S, 1.6 * S), (2.45 * S, 6.0 * S), (2.2 * S, 20.0 * S), (2.15 * S, 21.6 * S),
                                    (2.7 * S, 21.9 * S), (3.1 * S, 22.3 * S), (3.1 * S, 22.7 * S), (0.0, 22.7 * S)], P(LHX, LHY, LZ + 0.9), segs=48, smooth=True)
cylinder('lanternRoom', M['lantern'], 1.6 * S, 2.7 * S, P(LHX, LHY, LZ + 23.6), segs=32)
LB = bmesh.new()
for k in range(12):
    a = 2 * math.pi * k / 12
    cube(LB, LHX + 1.62 * math.cos(a), LHY + 1.62 * math.sin(a), LZ + 24.95, 0.12, 0.12, 2.7, rot=a)
    cube(LB, LHX + 3.0 * math.cos(a), LHY + 3.0 * math.sin(a), LZ + 24.1, 0.08, 0.08, 1.0, rot=a)
finish('lanternBars', LB, M['lhBlack'], smooth_sides=False)
annulus('galleryRail', M['lhBlack'], 3.05 * S, 2.95 * S, Z(LZ + 24.5), Z(LZ + 24.65), segs=48, center=xy(LHX, LHY))
lathe('lanternDome', M['lhBlack'], [(1.95 * S, 0.0), (1.95 * S, 0.25 * S), (1.6 * S, 0.9 * S), (1.0 * S, 1.5 * S), (0.35 * S, 1.85 * S), (0.0, 1.9 * S)],
      P(LHX, LHY, LZ + 26.3), segs=32, smooth=True)
blob_cloud('ventBall', M['lhBlack'], [(P(LHX, LHY, LZ + 28.6).to_tuple(), 0.35 * S, 1.0)])
cylinder('lightningRod', M['lhBlack'], 0.06 * S, 1.6 * S, P(LHX, LHY, LZ + 28.8), segs=8)
for k, z in enumerate((5.0, 10.0, 15.0)):
    a = math.radians(-90.0 + 35.0 * k)
    DARK.append((*xy(LHX + 2.45 * math.cos(a) - 0.1 * math.cos(a), LHY + 2.45 * math.sin(a)), Z(LZ + 0.9 + z), 0.55 * S, 1.2 * S, (math.cos(a), math.sin(a)), 'round'))
SHUT.append((*xy(LHX + 0.0, LHY - 3.0), Z(LZ + 0.9), 1.1 * S, 2.2 * S, (0, -1), 'round'))

# ------------------------------------------------------------------ the Meeran mosque
MB, MT, MD = bmesh.new(), bmesh.new(), bmesh.new()
HW = 6.6                                              # the hall's half width
box3(MB, MX - HW, MY0 + 1.6, MX + HW, MY1, TOWN - 0.3, TOWN + 9.2)
FACADE = [(-7.2, 0.0), (7.2, 0.0), (7.2, 10.4), (6.0, 10.4), (5.5, 11.6), (4.2, 11.9), (3.6, 13.2), (2.2, 13.6), (1.2, 15.0), (0.0, 15.4),
          (-1.2, 15.0), (-2.2, 13.6), (-3.6, 13.2), (-4.2, 11.9), (-5.5, 11.6), (-6.0, 10.4), (-7.2, 10.4)]
front_prism(MB, [(x, TOWN - 0.3 + z) for x, z in FACADE], MY0, MY0 + 1.8, cx=MX)
for z in (4.8, 10.2):                                 # cornices across the front
    box3(MB, MX - 7.4, MY0 - 0.35, MX + 7.4, MY0 + 0.2, TOWN + z, TOWN + z + 0.45)
for x in (-4.6, -2.2, 2.2, 4.6):                       # pilasters
    box3(MB, MX + x - 0.35, MY0 - 0.25, MX + x + 0.35, MY0 + 0.2, TOWN, TOWN + 10.2)
gable_y(MT, MX - HW - 0.3, MX + HW + 0.3, MY0 + 1.6, MY1 + 0.4, TOWN + 9.2, 3.6)
for s in (-1, 1):                                     # the two towers at the front corners
    tx = MX + s * 6.4
    box3(MB, tx - 1.7, MY0 - 0.6, tx + 1.7, MY0 + 2.8, TOWN - 0.3, TOWN + 13.8)
    box3(MB, tx - 1.95, MY0 - 0.85, tx + 1.95, MY0 + 3.05, TOWN + 13.4, TOWN + 14.0)
    lathe(f'towerDrum{s}', M['mosque'], [(1.5 * S, 0.0), (1.5 * S, 2.4 * S), (1.75 * S, 2.6 * S), (1.75 * S, 2.9 * S), (0.0, 2.9 * S)], P(tx, MY0 + 1.1, TOWN + 14.0), segs=8)
    lathe(f'towerDome{s}', M['mGreen'], [(1.6 * S, 0.0), (1.85 * S, 0.6 * S), (1.7 * S, 1.4 * S), (1.1 * S, 2.3 * S), (0.4 * S, 3.0 * S), (0.12 * S, 3.5 * S),
                                         (0.0, 3.9 * S)], P(tx, MY0 + 1.1, TOWN + 16.9), segs=24, smooth=True)
    cylinder(f'towerFinial{s}', M['lhBlack'], 0.07 * S, 1.2 * S, P(tx, MY0 + 1.1, TOWN + 20.7), segs=6)
    for z in (2.4, 7.6):
        SHUT.append((*xy(tx, MY0 - 0.62), Z(TOWN + z), 1.0 * S, 2.6 * S, (0, -1), 'round'))
    DARK.append((*xy(tx, MY0 - 0.62), Z(TOWN + 11.2), 1.0 * S, 1.6 * S, (0, -1), 'round'))
    for z in (2.0, 6.0):                              # the hall's side windows
        for yy in (MY0 + 5.0, MY0 + 8.5, MY0 + 12.0):
            SHUT.append((*xy(MX + s * (HW + 0.02), yy), Z(TOWN + z), 1.1 * S, 2.4 * S, (s, 0), 'round'))
lathe('gableDrum', M['mosque'], [(1.1 * S, 0.0), (1.1 * S, 1.2 * S), (1.3 * S, 1.35 * S), (0.0, 1.35 * S)], P(MX, MY0 + 0.9, TOWN + 15.0), segs=8)
lathe('gableDome', M['mGreen'], [(1.15 * S, 0.0), (1.3 * S, 0.5 * S), (1.0 * S, 1.2 * S), (0.4 * S, 1.8 * S), (0.0, 2.3 * S)], P(MX, MY0 + 0.9, TOWN + 16.35),
      segs=24, smooth=True)
SHUT.append((*xy(MX, MY0 - 0.36), Z(TOWN), 2.2 * S, 4.0 * S, (0, -1), 'round'))
for x in (-3.4, 3.4):
    SHUT.append((*xy(MX + x, MY0 - 0.36), Z(TOWN + 1.0), 1.3 * S, 2.8 * S, (0, -1), 'round'))
for x in (-3.4, 0.0, 3.4):
    SHUT.append((*xy(MX + x, MY0 - 0.36), Z(TOWN + 6.2), 1.2 * S, 2.6 * S, (0, -1), 'round'))
lathe('gableRose', M['mGreen'], [(0.0, 0.0), (0.9 * S, 0.0), (0.9 * S, 0.12 * S), (0.0, 0.12 * S)], (0, 0, 0), segs=16,
      matrix=Matrix.Translation(P(MX, MY0 - 0.05, TOWN + 12.5)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
finish('mosque', MB, M['mosque'], smooth_sides=False)
finish('mosqueRoof', MT, M['tilesY'], smooth_sides=False)

# ------------------------------------------------------------------ the Dutch Reformed Church, All Saints', the clock tower
DRX, DRY0, DRY1 = -9.0, 27.5, 38.0
DR = bmesh.new()
box3(DR, DRX - 6.0, DRY0 + 0.6, DRX + 6.0, DRY1, TOWN - 0.3, TOWN + 8.5)
DUTCH = [(-6.4, 0.0), (6.4, 0.0), (6.4, 8.5), (5.2, 8.5), (5.2, 9.4), (4.0, 9.8), (3.6, 11.4), (2.4, 11.8), (2.0, 13.4), (1.0, 13.6), (1.0, 14.4),
         (-1.0, 14.4), (-1.0, 13.6), (-2.0, 13.4), (-2.4, 11.8), (-3.6, 11.4), (-4.0, 9.8), (-5.2, 9.4), (-5.2, 8.5), (-6.4, 8.5)]
front_prism(DR, [(x, TOWN - 0.3 + z) for x, z in DUTCH], DRY0, DRY0 + 1.0, cx=DRX)
finish('dutchChurch', DR, PLASTER['White'], smooth_sides=False)
DRR = bmesh.new()
gable_y(DRR, DRX - 6.4, DRX + 6.4, DRY0 + 1.0, DRY1 + 0.4, TOWN + 8.2, 5.4)
finish('dutchChurchRoof', DRR, M['tilesY'], smooth_sides=False)
lathe('dutchBellTurret', M['lhWhite'], [(0.9 * S, 0.0), (0.9 * S, 1.8 * S), (1.1 * S, 2.0 * S), (0.6 * S, 2.9 * S), (0.0, 3.4 * S)], P(DRX, DRY1 - 2.0, TOWN + 13.3), segs=8)
SHUT.append((*xy(DRX, DRY0 - 0.02), Z(TOWN), 1.8 * S, 3.6 * S, (0, -1), 'round'))
for x in (-3.6, 3.6):
    SHUT.append((*xy(DRX + x, DRY0 - 0.02), Z(TOWN + 1.2), 1.2 * S, 3.6 * S, (0, -1), 'round'))
DARK.append((*xy(DRX, DRY0 - 0.02), Z(TOWN + 9.4), 1.0 * S, 1.8 * S, (0, -1), 'round'))
for yy in (DRY0 + 4.0, DRY0 + 8.0, DRY0 + 12.0):
    SHUT.append((*xy(DRX - 6.02, yy), Z(TOWN + 1.2), 1.2 * S, 4.4 * S, (-1, 0), 'round'))
    SHUT.append((*xy(DRX + 6.02, yy), Z(TOWN + 1.2), 1.2 * S, 4.4 * S, (1, 0), 'round'))

ASX, ASY0, ASY1 = 21.0, 28.0, 37.5
AS = bmesh.new()
box3(AS, ASX - 4.8, ASY0, ASX + 4.8, ASY1, TOWN - 0.3, TOWN + 8.0)
front_prism(AS, [(-5.0, TOWN + 8.0), (5.0, TOWN + 8.0), (0.0, TOWN + 13.6)], ASY0 - 0.3, ASY0 + 0.4, cx=ASX)
box3(AS, ASX - 9.6, ASY0 - 1.5, ASX - 4.6, ASY0 + 3.5, TOWN - 0.3, TOWN + 15.5)
for k in range(2):
    box3(AS, ASX - 9.8, ASY0 - 1.7, ASX - 4.4, ASY0 + 3.7, TOWN + 5.0 + 6.0 * k, TOWN + 5.4 + 6.0 * k)
finish('allSaints', AS, M['allSaints'], smooth_sides=False)
ASR = bmesh.new()
gable_y(ASR, ASX - 5.2, ASX + 5.2, ASY0 + 0.4, ASY1 + 0.4, TOWN + 7.8, 5.6)
finish('allSaintsRoof', ASR, M['spire'], smooth_sides=False)
pyramid('allSaintsSpire', M['spire'], (ASX - 7.1) * S, (ASY0 + 1.0) * S, Z(TOWN + 15.5), 5.4 * S, 9.0 * S, rot=math.pi / 4)
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    cylinder(f'pinnacle{k}', M['spire'], 0.25 * S, 2.2 * S, P(ASX - 7.1 + 2.9 * math.cos(a), ASY0 + 1.0 + 2.9 * math.sin(a), TOWN + 15.5), segs=8, r2=0.02 * S)
for z, h in ((1.0, 4.6), (9.0, 3.2)):
    DARK.append((*xy(ASX - 7.1, ASY0 - 1.52), Z(TOWN + z), 1.2 * S, h * S, (0, -1), 'pointed'))
DARK.append((*xy(ASX, ASY0 - 0.32), Z(TOWN + 1.5), 2.4 * S, 6.0 * S, (0, -1), 'pointed'))
for yy in (ASY0 + 3.5, ASY0 + 7.0):
    DARK.append((*xy(ASX + 4.82, yy), Z(TOWN + 1.5), 1.2 * S, 4.2 * S, (1, 0), 'pointed'))

CTX, CTY = 2.0, 41.0
CT = bmesh.new()
box3(CT, CTX - 2.3, CTY - 2.3, CTX + 2.3, CTY + 2.3, TOWN - 0.3, TOWN + 15.0)
box3(CT, CTX - 2.6, CTY - 2.6, CTX + 2.6, CTY + 2.6, TOWN + 15.0, TOWN + 19.0)
box3(CT, CTX - 2.9, CTY - 2.9, CTX + 2.9, CTY + 2.9, TOWN + 18.8, TOWN + 19.4)
box3(CT, CTX - 2.6, CTY - 2.6, CTX + 2.6, CTY + 2.6, TOWN + 4.0, TOWN + 4.4)
finish('clockTower', CT, PLASTER['Cream'], smooth_sides=False)
lathe('clockDrum', PLASTER['Cream'], [(1.8 * S, 0.0), (1.8 * S, 2.0 * S), (2.0 * S, 2.2 * S), (0.0, 2.2 * S)], P(CTX, CTY, TOWN + 19.4), segs=8)
lathe('clockDome', M['spire'], [(1.9 * S, 0.0), (1.6 * S, 1.0 * S), (0.9 * S, 1.8 * S), (0.0, 2.3 * S)], P(CTX, CTY, TOWN + 21.6), segs=24, smooth=True)
CF = []
for nx, ny in ((0, -1), (1, 0), (-1, 0)):
    lathe(f'clockFace{nx}{ny}', M['clockFace'], [(0.0, 0.0), (1.4 * S, 0.0), (1.4 * S, 0.12 * S), (0.0, 0.12 * S)], (0, 0, 0), segs=24,
          matrix=Matrix.Translation(P(CTX + nx * 2.62, CTY + ny * 2.62, TOWN + 17.0)) @ Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    CF.append((*xy(CTX + nx * 2.68, CTY + ny * 2.68), Z(TOWN + 16.95), 0.12 * S, 1.1 * S, (nx, ny), 'rect'))
    CF.append((*xy(CTX + nx * 2.68 + 0.3 * ny, CTY + ny * 2.68 - 0.3 * nx), Z(TOWN + 16.95), 0.7 * S, 0.12 * S, (nx, ny), 'rect'))
    for z in (6.0, 10.5):
        DARK.append((*xy(CTX + nx * 2.32, CTY + ny * 2.32), Z(TOWN + z), 0.8 * S, 2.0 * S, (nx, ny), 'round'))
windows('clockHands', M['lhBlack'], CF, depth=0.15 * S)

# ------------------------------------------------------------------ the old town's houses
RESERVED = [(MX - 9.0, MY0 - 1.5, MX + 9.0, MY1 + 1.0), (DRX - 7.5, DRY0 - 1.5, DRX + 7.5, DRY1 + 1.0), (ASX - 11.0, ASY0 - 2.5, ASX + 6.5, ASY1 + 1.0),
            (CTX - 3.5, CTY - 3.5, CTX + 3.5, CTY + 3.5), (-31.0, 27.4, -22.0, 35.0)]   # the last, the banyan's square


def lot_free(x0, y0, x1, y1):
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1), ((x0 + x1) / 2, y0)):
        if wall_d(x, y) < 15.4 or math.hypot(x, y) > 45.5 or on_street(x, y):
            return False
    return not any(x0 < b0 and x1 > a0 and y0 < b1 and y1 > a1 for a0, a1, b0, b1 in RESERVED)


HOUSES = {name: bmesh.new() for name in PLASTER}
ROOFS_X, ROOFS_Y, TRIM, POSTS = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
COLOURS = list(PLASTER)
BLOCKS = [(-30.5, 16.8, -17.6, 25.4), (-12.6, 6.6, -8.6, 15.0), (10.6, 0.5, 17.0, 11.0), (10.6, 11.8, 17.0, 24.8), (22.2, 9.6, 27.6, 17.6),
          (28.2, 16.6, 35.6, 23.0), (-1.0, 21.6, 9.6, 30.0), (-1.0, 30.8, 9.6, 36.6), (22.2, 18.4, 27.6, 23.2), (-21.5, 36.0, -16.8, 40.0)]
LOTS = []
for bx0, by0, bx1, by1 in BLOCKS:                     # each block cut into houses side by side
    n = max(1, round((bx1 - bx0) / 7.0))
    for k in range(n):
        lot = (bx0 + (bx1 - bx0) * k / n, by0, bx0 + (bx1 - bx0) * (k + 1) / n - 0.6, by1)
        if lot_free(*lot):
            LOTS.append(lot)
for x0, y0, x1, y1 in LOTS:
    w = x1 - x0
    storeys = 2 if rng.random() < 0.35 else 1
    h = 4.6 if storeys == 1 else 8.2
    colour = COLOURS[rng.randrange(len(COLOURS))]
    verandah = storeys == 1 and rng.random() < 0.7
    front = y0 + (2.0 if verandah else 0.0)
    box3(HOUSES[colour], x0 + 0.2, front, x1 - 0.2, y1, TOWN - 0.3, TOWN + h)
    hip(ROOFS_X if w > y1 - front else ROOFS_Y, x0 - 0.3, y0 - 0.4 if verandah else front - 0.6, x1 + 0.3, y1 + 0.6, TOWN + h, 0.36 * min(w, y1 - y0))
    box3(TRIM, x0 + 0.1, front - 0.15, x1 - 0.1, front + 0.1, TOWN + h - 0.5, TOWN + h - 0.1)
    if verandah:
        for k in range(round(w / 2.4) + 1):
            cx = x0 + 0.6 + (w - 1.2) * k / round(w / 2.4)
            bmesh.ops.create_cone(POSTS, cap_ends=True, cap_tris=False, segments=10, radius1=0.16 * S, radius2=0.16 * S, depth=(h - 0.5) * S,
                                  matrix=Matrix.Translation(P(cx, y0 + 0.3, TOWN + (h - 0.5) / 2)))
        box3(TRIM, x0 + 0.2, y0, x1 - 0.2, front, TOWN - 0.3, TOWN + 0.35)
    n = max(1, round((x1 - x0) / 2.6))
    for k in range(n):
        cx = x0 + (x1 - x0) * (k + 0.5) / n
        for s_ in range(storeys):
            spec = (*xy(cx, front - 0.02), Z(TOWN + 1.0 + 3.7 * s_), 1.0 * S, 1.9 * S, (0, -1), 'rect')
            (SHUT if colour in ('White', 'Cream', 'Pink') else SHUT_B).append(spec)
for name, bm in HOUSES.items():
    finish(f'houses{name}', bm, PLASTER[name], smooth_sides=False)
finish('housesTrim', TRIM, PLASTER['White'], smooth_sides=False)
finish('verandahPosts', POSTS, PLASTER['White'], smooth_sides=True)
finish('roofsX', ROOFS_X, M['tilesX'], smooth_sides=False)
finish('roofsY', ROOFS_Y, M['tilesY'], smooth_sides=False)

# ------------------------------------------------------------------ the banyan in its square, coconut palms on the ramparts and in the town
tree('banyan', *xy(-24.5, 31.0), h=12.0 * S, r=6.0 * S, mat='leafDark', z=Z(TOWN - 0.2))


def palm(name, x, y, z, h, lean):
    pts = [P(x, y, z), P(x + lean * 0.3, y, z + h * 0.35), P(x + lean * 0.75, y + lean * 0.1, z + h * 0.7), P(x + lean, y + lean * 0.15, z + h)]
    tube(name + 'Trunk', M['palm'], pts, 0.24 * S)
    top = pts[-1]
    bm = bmesh.new()
    for kk in range(9):
        a = 2 * math.pi * kk / 9 + 0.2
        ca, sa = math.cos(a), math.sin(a)
        prev = None
        for q in range(5):
            t = q / 4
            c = Vector((top.x + ca * 3.6 * t * S, top.y + sa * 3.6 * t * S, top.z + (0.9 * t - 2.4 * t * t) * S))
            side = Vector((-sa, ca, 0)) * 0.62 * math.sin(math.pi * min(0.95, t * 0.85 + 0.12)) * S
            pair = (bm.verts.new(c - side), bm.verts.new(c + side))
            if prev:
                bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair
    finish(name + 'Fronds', bm, M['frond'], smooth_all=True)


PALM_SPOTS = []
CLEAR = [(MX - 11.0, -30.0, MX + 13.0, MY1), (DRX - 8.0, 14.0, DRX + 8.0, DRY0), (ASX - 12.0, 14.0, ASX + 6.0, ASY0)]   # nothing in front of the landmarks
for _ in range(900):
    x, y = rng.uniform(-46, 46), rng.uniform(-30, 46)
    d = wall_d(x, y)
    if (math.hypot(x, y) > 41.5 or any(a0 < x < b0 and a1 < y < b1 for a0, a1, b0, b1 in CLEAR)
            or any(math.hypot(x - px, y - py) < 4.5 for px, py, _ in PALM_SPOTS)):
        continue
    if 8.6 < d < 10.6 or (d > 15.5 and not on_street(x, y) and not any(a0 - 1 < x < b0 + 1 and a1 - 1 < y < b1 + 1 for a0, a1, b0, b1 in RESERVED)
                          and rng.random() < 0.05):
        PALM_SPOTS.append((x, y, height(x, y)))
    if len(PALM_SPOTS) >= 22:
        break
for k, (x, y, z) in enumerate(PALM_SPOTS):
    palm(f'palm{k}', x, y, z - 0.2, rng.uniform(10.0, 14.0), rng.uniform(-1.4, 1.4))

# ------------------------------------------------------------------ cannons on the bastions, Flag Rock's flagpole
def cannon(x, y, ang, k):
    c = P(x, y, RAMP + 0.55)
    cube(GUNS, x, y, RAMP + 0.3, 1.6, 1.0, 0.5, rot=ang)
    m = Matrix.Translation(c) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(math.radians(84.0), 4, 'Y')
    cylinder(f'cannon{k}', M['iron'], 0.28 * S, 2.6 * S, (0, 0, -0.9 * S), segs=16, r2=0.2 * S, matrix=m)


GUNS = bmesh.new()
for k, (x, y, a) in enumerate(((-26.0, -8.6, -90.0), (-23.5, -7.4, -80.0), (3.5, -21.0, -60.0), (12.6, -21.4, -120.0), (30.0, -7.6, -60.0))):
    cannon(x, y, math.radians(a), k)
finish('gunBlocks', GUNS, M['trunk'], smooth_sides=False)
cylinder('flagpole', M['white'], 0.1 * S, 9.0 * S, P(-29.0, -6.2, RAMP), segs=8)
FL = bmesh.new()
cube(FL, -29.0 + 1.1, -6.2, RAMP + 8.2, 2.2, 0.05, 1.3)
finish('flag', FL, M['flagRed'], smooth_sides=False)

# ------------------------------------------------------------------ boulders and surf at the walls' feet, an outrigger on the beach
BOULDERS, FOAM = [], []
for _ in range(2600):
    x, y = rng.uniform(-47, 47), rng.uniform(-47, 20)
    d = wall_d(x, y)
    if -6.5 < d < -0.8 and x > -32.0 and math.hypot(x, y) < 45.5:
        z = height(x, y)
        BOULDERS.append((P(x, y, max(z, -0.6)).to_tuple(), rng.uniform(0.7, 1.7) * S, 0.65))
for i in range(len(WALL) - 1):
    (ax, ay), (bx, by) = offset(i, -7.5 if WALL[i][0] < -31.0 else -6.0), offset(i + 1, -7.5 if WALL[i + 1][0] < -31.0 else -6.0)
    n = round(math.hypot(bx - ax, by - ay) / 0.9)
    for k in range(n):
        t = k / n
        x, y = ax + (bx - ax) * t + rng.uniform(-0.6, 0.6), ay + (by - ay) * t + rng.uniform(-0.6, 0.6)
        if math.hypot(x, y) < 45.5:
            FOAM.append((P(x, y, 0.0).to_tuple(), rng.uniform(0.9, 1.6) * S, 0.22))
blob_cloud('boulders', M['gRock'], BOULDERS, subdivisions=1)
blob_cloud('surf', M['foam'], FOAM, subdivisions=1)
OX, OY = -40.0, -2.0
loft('outrigger', M['tukGreen'], [[P(OX + x, OY + y * w, 0.4 + z * w) for y, z in ((-1, 0.0), (1, 0.0), (1, 1.0), (-1, 1.0))]
                                  for x, w in ((-3.2, 0.05), (-2.4, 0.4), (0.0, 0.5), (2.4, 0.4), (3.2, 0.05))])
OB = bmesh.new()
for x in (-1.2, 1.2):
    cube(OB, OX + x, OY - 1.3, 0.9, 0.15, 2.6, 0.15)
cube(OB, OX, OY - 2.6, 0.6, 4.2, 0.35, 0.35)
finish('outriggerFloat', OB, M['trunk'], smooth_sides=False)

# ------------------------------------------------------------------ stilt fishermen in the sea
for k, (x, y) in enumerate(((-30.0, -28.0), (-22.0, -32.0))):
    tube(f'stilt{k}', M['pole'], [P(x, y, -2.0), P(x + 0.2, y, 2.6)], 0.09 * S)
    tube(f'stiltBar{k}', M['pole'], [P(x - 0.6, y, 1.4), P(x + 0.7, y, 1.45)], 0.06 * S)
    person(f'fisher{k}', *xy(x + 0.1, y), 0.3, 'white', scale=0.85, z=Z(1.0))
    tube(f'rod{k}', M['pole'], [P(x + 0.2, y - 0.2, 2.2), P(x + 1.6, y - 2.6, 3.4)], 0.03 * S)

# ------------------------------------------------------------------ tuk-tuks in the streets, people on the ramparts
def tuktuk(k, x, y, ang, mat):
    m = Matrix.Translation(P(x, y, TOWN)) @ Matrix.Rotation(ang, 4, 'Z')
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Translation((0.0, 0.0, 0.75 * S)) @ Matrix.Diagonal((2.6 * S, 1.3 * S, 0.9 * S, 1)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Translation((1.25 * S, 0.0, 0.9 * S)) @ Matrix.Diagonal((0.5 * S, 0.9 * S, 1.2 * S, 1)))
    finish(f'tuk{k}', bm, M[mat], smooth_sides=False)
    top = bmesh.new()
    bmesh.ops.create_cube(top, size=1.0, matrix=m @ Matrix.Translation((-0.2 * S, 0.0, 1.75 * S)) @ Matrix.Diagonal((2.2 * S, 1.4 * S, 0.12 * S, 1)))
    for sx in (-1.1, 0.9):
        for sy in (-0.6, 0.6):
            bmesh.ops.create_cube(top, size=1.0, matrix=m @ Matrix.Translation((sx * S, sy * S, 1.45 * S)) @ Matrix.Diagonal((0.07 * S, 0.07 * S, 0.6 * S, 1)))
    finish(f'tukTop{k}', top, M['tukTop'], smooth_sides=False)
    for wx, wy in ((-0.8, -0.62), (-0.8, 0.62), (1.3, 0.0)):
        cylinder(f'tukWheel{k}{wx}{wy}', M['tukTop'], 0.3 * S, 0.18 * S, (0, 0, -0.09 * S), segs=12,
                 matrix=m @ Matrix.Translation((wx * S, wy * S, 0.3 * S)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))


for k, (x, y, a, mat) in enumerate(((-24.0, 5.6, 0.35, 'tukGreen'), (14.5, -0.6, 0.9, 'tukRed'), (-36.0, 24.0, 0.0, 'tukGreen'), (19.5, 16.0, 1.57, 'tukRed'))):
    tuktuk(k, x, y, a, mat)
SPOTS = [(-33.0, 4.2), (-25.0, -5.2), (-16.0, -3.6), (-6.0, -8.2), (4.0, -17.0), (13.5, -15.0), (24.0, -8.8), (33.0, -0.4), (MX - 3.0, MY0 - 2.0),
         (2.0, MY0 - 3.0), (-30.0, 24.0), (26.0, 24.0)]
for k, (x, y) in enumerate(SPOTS):
    person(f'p{k}', *xy(x, y), rng.random() * 6, ('red', 'yellow', 'blue', 'green', 'white', 'denim')[k % 6], scale=0.9, z=Z(height(x, y)) + 0.0005)

windows('openings', M['recessG'], DARK, depth=0.15 * S)
glazed('shutters', SHUT, PLASTER['White'], glass=M['shutter'], depth=0.12 * S)
glazed('shuttersBlue', SHUT_B, PLASTER['White'], glass=M['shutterBlue'], depth=0.12 * S)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
land.matrix_world = R @ land.matrix_world
render('galle-fort')

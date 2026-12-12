# Vilnius Cathedral in the high-quality look (hq.py), laid out in metres with north up: the white
# neoclassical cathedral on Cathedral Square, its west portico of six Doric columns under the pediment,
# St Helena with her gilded cross on the top and St Stanislaus and St Casimir on the corners, saints in
# the niches; the Doric colonnades down both long sides with statues in the wall behind them, the low
# grey roof behind the attic, St Casimir's chapel at the south-east corner under its green copper dome,
# lantern and gilded crown; the bell tower standing apart in the square, its round lower part, the
# octagonal belfry and clock stages with their skirts of roof, the spire and cross; the Palace of the
# Grand Dukes behind, white round its courtyard under red tiles, the Old Arsenal to the north; Gediminas
# Hill rising behind them with the path up it, the trees on its slopes, the Upper Castle's ruined walls
# and Gediminas Tower in red brick with the flag on top; the old town's houses along the square's south
# side, the street to the north, the park, lamps and people. The statues are the scanned St John of
# Nepomuk in _sources/nepomuk/ (CC0) and the scanned Madonnina in _sources/madonnina/ (UBICA.srl,
# CC BY 4.0), in white stone. The hill is drawn lower than the real one (30 metres, not 48) and nearer.
# Run: blender -b --factory-startup -P vilnius.py -- vilnius-1024.png 1024 vilnius.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup()
rng = random.Random(1387)
S = 0.0135              # metres to the tile's units
TURN = 45.0             # seen from the west-south-west, across the square to the portico, the hill behind
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale

M['white'] = cavity(material('cathedralPlaster', '#f1eee6', 0.65, vary='#e6e2d8', vary_scale=22, bump=0.06, bump_scale=160), 0.02, 0.45)
M['relief'] = cavity(material('cathedralRelief', '#f8f6f0', 0.55, vary='#eeebe2', vary_scale=22, bump=0.05, bump_scale=160), 0.015, 0.5)
M['steps'] = banded(material('cathedralSteps', '#cdc7ba', 0.75, vary='#c1bbad', vary_scale=20, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.4 * S), strength=0.4)
M['statueStone'] = material('vilniusStatue', '#e6e1d4', 0.7, vary='#d8d2c3', vary_scale=20, bump=0.1, bump_scale=200)
M['tin'] = cavity(banded(material('vilniusTin', '#7d8487', 0.45, vary='#737a7d', vary_scale=14, metallic=0.3), 'Z', 0.314 / (0.5 * S), strength=0.3), 0.02, 0.6)
M['slate'] = cavity(banded(material('bellSpire', '#4a5056', 0.45, vary='#535a60', vary_scale=14, metallic=0.3), 'Z', 0.314 / (0.5 * S), strength=0.3), 0.02, 0.6)
M['copper'] = material('casimirCopper', '#4f9a7f', 0.45, vary='#5aa88b', vary_scale=18, bump=0.05, bump_scale=200, metallic=0.2)
M['gold'] = material('vilniusGold', '#e3ae36', 0.3, metallic=0.9)
M['dial'] = material('bellDial', '#2b2d31', 0.4)
M['palace'] = cavity(material('palacePlaster', '#efe8d8', 0.7, vary='#e4dcca', vary_scale=22, bump=0.06, bump_scale=160), 0.02, 0.45)
M['tiles'] = banded(material('vilniusTiles', '#ab543a', 0.7, vary='#bd664b', vary_scale=24, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.35 * S), strength=0.45)
M['brick'] = cavity(ashlar('gediminasBrick', '#a8503a', '#c4ad98', '#b9604a', 0.8, 0.4, S, rough=0.85), 0.02, 0.5)
M['brickDark'] = material('gediminasBrickDark', '#8c4232', 0.85, vary='#7f3a2b', vary_scale=20, bump=0.2, bump_scale=200)
M['frame'] = material('vilniusFrame', '#f5f1e8', 0.5)
M['glass'] = material('vilniusGlass', '#2c3540', 0.22, vary='#38434f', vary_scale=30)
M['dark'] = material('vilniusOpening', '#24221f', 0.85)
M['yellow'] = material('flagYellowLT', '#f2bf1b', 0.6)
M['green'] = material('flagGreenLT', '#1f7a3e', 0.6)
M['red'] = material('flagRedLT', '#c1272d', 0.6)
M['square'] = ashlar('cathedralSquare', '#cbc4b7', '#b3ab9d', '#d4cec2', 1.0, 1.0, S, rough=0.85)
M['cobbles'] = ashlar('vilniusCobbles', '#8f877c', '#7c756b', '#9a9287', 0.5, 0.5, S, rough=0.9)
M['road'] = material('vilniusRoad', '#5d5e60', 0.85, vary='#56575a', vary_scale=30, bump=0.1, bump_scale=300)
M['path'] = material('hillPath', '#c9b98f', 0.9, vary='#bcab80', vary_scale=20, bump=0.2, bump_scale=300)
M['earth'] = material('hillEarth', '#8a6f4d', 0.9, vary='#7b6142', vary_scale=14, bump=0.4, bump_scale=120)
M['river'] = material('neris', '#2f6f8c', 0.06, vary='#3a7f9c', vary_scale=3, coat=0.7, bump=0.1, bump_scale=40)
M['quay'] = ashlar('nerisQuay', '#b3aa9a', '#9a917f', '#bdb5a5', 1.2, 0.6, S, rough=0.85)
M['strata'] = banded(material('hillStrata', '#8f7350', 0.9, vary='#7e6444', vary_scale=10, bump=0.4, bump_scale=100), 'Z', 0.314 / (1.2 * S), strength=0.5)
M['pole'] = material('lampIron', '#2d2f30', 0.5, metallic=0.6)
M['lamp'] = material('lampGlass', '#f4ecd0', 0.3)
HOUSE_COLOURS = ['#e7b65a', '#e3a19a', '#a8c49a', '#9fbad4', '#f0e2bf', '#cd7a4f', '#efe9dc', '#f1d27a', '#c9a6cf', '#e8c9a0']
HOUSE_MATS = [cavity(material(f'vilniusHouse{k}', c, 0.75, vary=c, vary_scale=30, bump=0.06, bump_scale=300), 0.02, 0.5) for k, c in enumerate(HOUSE_COLOURS)]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the square, and Gediminas Hill behind
HC = (50.0, 46.0)       # the hill's middle
HILL_TOP = 30.0         # its plateau over the square
PALACE = (2.0, 48.0, -38.0, 6.0)               # the palace's ground, cut level into the hill's foot
PATH = [(20.0, 12.0), (34.0, 20.0), (28.0, 30.0), (36.0, 36.0), (38.5, 41.0)]


def hill(x, y):
    dx, dy = x - HC[0], (y - HC[1]) / 1.15
    d = math.hypot(dx, dy) * (1.0 + 0.05 * math.sin(3.0 * math.atan2(dy, dx) + 0.7))
    return HILL_TOP * smooth((42.0 - d) / 30.0)


RA, RB = (-117.1, 41.0), (-7.9, 90.8)         # the Neris' middle line, past the park and round behind the hill
RIVER = 13.0                                    # its half-width to the embankment's wall


def across(x, y):
    """How far (x, y) is from the river's middle line, in metres."""
    tx, ty = RB[0] - RA[0], RB[1] - RA[1]
    return abs(tx * (y - RA[1]) - ty * (x - RA[0])) / math.hypot(tx, ty)


def ground(x, y):
    x0, x1, y0, y1 = PALACE
    out = max(x0 - x, x - x1, y0 - y, y - y1)
    s = across(x, y)
    bank = 1.4 * smooth((s - RIVER + 0.2) / 1.0) * smooth((RIVER + 9.0 - s) / 4.0)    # the embankment, its wall to the water
    return hill(x, y) * (1.0 - smooth(1.0 - out / 6.0)) + bank - 3.0 * smooth((RIVER - s) / 1.0)


def seg_dist(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)


def on_path(x, y):
    return min(seg_dist(x, y, a, b) for a, b in zip(PATH, PATH[1:])) < 1.8


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    s = across(X, Y)
    if s < RIVER + 2.0 and nz < 0.8:
        return 3
    if RIVER + 1.2 < s < RIVER + 4.2:
        return 2
    if z > 0.004 and on_path(X, Y):
        return 2
    if nz < 0.55:
        return 1
    return 0


land = terrain('ground', lambda x, y: ground(x / S, y / S) * S + 0.0006, [M['lawn'], M['earth'], M['path'], M['quay']], pick, rings=300, segs=1200)
river = [(RA[0] + (RB[0] - RA[0]) * t, RA[1] + (RB[1] - RA[1]) * t) for t in (-0.6, 1.6)]
tx, ty = (RB[0] - RA[0]) / math.dist(RA, RB), (RB[1] - RA[1]) / math.dist(RA, RB)
half = RIVER + 0.6
water = [(river[0][0] + ty * half, river[0][1] - tx * half), (river[1][0] + ty * half, river[1][1] - tx * half),
         (river[1][0] - ty * half, river[1][1] + tx * half), (river[0][0] - ty * half, river[0][1] + tx * half)]
neris = slab('neris', M['river'], [(x * S, y * S) for x, y in water], G - 0.002, G + 0.3 * S, margin=0.006)
# the turf again, the river's colour where it meets the rim
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['lawn'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)], (0, 0, G - TURF), segs=720)
turf.data.materials.append(M['river'])
for poly in turf.data.polygons:
    c = sum((turf.data.vertices[i].co for i in poly.vertices), Vector()) / len(poly.vertices)
    poly.material_index = 1 if across(c.x / S, c.y / S) < RIVER and c.z > G - TURF + 0.001 else 0
# the cut down the base's rim where the hill stands above it
RIM = PLINTH_R * 0.995
bm = bmesh.new()
ring = []
for k in range(721):
    a = 2 * math.pi * k / 720
    x, y = RIM * math.cos(a), RIM * math.sin(a)
    ring.append((x, y, max(0.0, ground(x / S, y / S) * S + 0.0006)))
for (x0, y0, h0), (x1, y1, h1) in zip(ring, ring[1:]):
    if h0 > 0.001 or h1 > 0.001:
        bm.faces.new((bm.verts.new((x0, y0, G)), bm.verts.new((x1, y1, G)), bm.verts.new((x1, y1, G + h1)), bm.verts.new((x0, y0, G + h0))))
rim_cut = finish('rimCut', bm, M['strata'], smooth_sides=False)

BEFORE = set(bpy.data.objects)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def plan(pts):
    return [(x * S, y * S) for x, y in pts]


def spec(x, y, z, w, h, normal, shape='rect'):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def yz_prism(bm, pts, x0, x1):
    """A prism of an outline in the y-z plane (metres), from x0 to x1."""
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in pts], [bm.verts.new(P(x1, y, z)) for y, z in pts])


def corners(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def octagon(cx, cy, r):
    return [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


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


def sides(pts):
    return [Front(a, b) for a, b in zip(pts, pts[1:] + pts[:1])]


WHITE, REL, STEPS, PAL, BRICK, BRICKD = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
TILES = bmesh.new()
WIN, ARCHED, DARK, NICHES = [], [], [], []

# ------------------------------------------------------------------ the paving: the square, the street to the north, the old town's lanes
slab('square', M['square'], plan(corners(-140.0, 2.0, -76.0, 10.0)), G - 0.001, G + 0.0018, margin=0.006)
slab('street', M['road'], plan(corners(-140.0, 6.0, 10.0, 19.0)), G - 0.001, G + 0.0016, margin=0.006)
slab('pavement', M['cobbles'], plan(corners(-140.0, 140.0, -140.0, -76.0)), G - 0.001, G + 0.0012, margin=0.006)
slab('palaceLane', M['cobbles'], plan(corners(2.0, 70.0, -46.0, -38.0)), G - 0.001, G + 0.0012, margin=0.006)


# ------------------------------------------------------------------ the statues: two scans, their meshes shared
def scan_mesh(folder, cut, height):
    src = import_model(folder, folder + 'Figure')
    stand_sourced(src, cut=cut, turn=0.0, height=height * S, z=0.0, mat=M['statueStone'], report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


FIGURES = {'nepomuk': scan_mesh('nepomuk', 0.2, 1.0), 'madonnina': scan_mesh('madonnina', 0.34, 1.0)}
STATUES = []


def statue(figure, x, y, z, height, facing):
    """A statue `height` metres tall standing at (x, y, z), facing `facing` radians (0 east)."""
    ob = bpy.data.objects.new(f'statue{len(STATUES)}', FIGURES[figure])
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(height, 4)
    STATUES.append(ob)


# ------------------------------------------------------------------ the cathedral
CW, CE, CS, CN = -58.0, -6.0, -34.0, 0.0      # its walls: west, east, south, north
CY = (CS + CN) / 2
CH = 20.4                                       # the cornice's top
BODY = corners(CW, CE, CS, CN)
prism(WHITE, BODY, 0.0, CH)
for f in sides(BODY):
    L = f.length
    f.piece(REL, -0.4, L + 0.4, -0.01, 0.4, 0.0, 1.2)                               # the base course
    for u in (0.0, L - 1.8):
        f.piece(REL, u - 0.4, u + 2.2, -0.01, 0.5, 1.2, CH - 1.6)                     # the corner pilasters
    f.piece(REL, -0.6, L + 0.6, -0.01, 0.6, CH - 1.6, CH - 0.8)                      # the cornice
    f.piece(REL, -1.0, L + 1.0, -0.01, 1.0, CH - 0.8, CH)
    f.piece(WHITE, 0.0, L, -0.6, 0.0, CH, CH + 1.8)                                  # the attic
    f.piece(REL, -0.2, L + 0.2, -0.8, 0.2, CH + 1.8, CH + 2.1)
hip_roof('cathedralRoof', M['tin'], (CW + CE) / 2 * S, CY * S, G + CH * S, (CE - CW - 1.6) * S, (CN - CS - 1.6) * S, 5.0 * S, over=0.004)

# the west portico: steps, six Doric columns, the entablature, the pediment and its three saints
for x0, y0, y1, z in ((-69.6, CS + 3.4, CN - 3.4, 0.4), (-68.8, CS + 3.9, CN - 3.9, 0.8), (-68.0, CS + 4.4, CN - 4.4, 1.2)):
    prism(STEPS, corners(x0, CW, y0, y1), 0.0, z)
PX = -65.0
for k in range(6):
    y = CY + (k - 2.5) * 4.2
    cylinder(f'porticoColumn{k}', M['relief'], 0.92 * S, 15.4 * S, P(PX, y, 1.5), segs=20, r2=0.78 * S)
    prism(REL, corners(PX - 1.0, PX + 1.0, y - 1.0, y + 1.0), 1.2, 1.5)
    cylinder(f'porticoEchinus{k}', M['relief'], 0.82 * S, 0.6 * S, P(PX, y, 16.9), segs=20, r2=1.1 * S)
    prism(REL, corners(PX - 1.2, PX + 1.2, y - 1.2, y + 1.2), 17.5, 17.9)
prism(REL, corners(-66.3, CW, CY - 12.0, CY + 12.0), 17.9, 19.3)                  # the architrave and frieze
prism(REL, corners(-66.9, CW, CY - 12.6, CY + 12.6), 19.3, 20.4)                  # the cornice
for k in range(12):                                                                 # the triglyphs
    y = CY - 11.0 + k * 2.0
    prism(WHITE, corners(-66.45, -66.25, y - 0.35, y + 0.35), 18.6, 19.25)
APEX = 26.2
yz_prism(WHITE, [(CY - 12.0, 20.4), (CY + 12.0, 20.4), (CY, APEX)], -65.9, CW + 1.0)   # the tympanum
for s in (-1, 1):                                                                   # the raking cornices
    yz_prism(REL, [(CY + s * 12.8, 20.3), (CY, APEX + 0.8), (CY, APEX - 0.1), (CY + s * 11.2, 20.3)], -66.9, -65.4)
for dy, h, figure in ((0.0, 4.2, 'nepomuk'), (-4.4, 3.2, 'madonnina'), (4.4, 3.2, 'madonnina'), (-8.2, 1.6, 'nepomuk'), (8.2, 1.6, 'nepomuk')):
    statue(figure, -66.15, CY + dy, 20.4, h, math.pi)                              # the tympanum's group, Noah's sacrifice
prism(REL, corners(-67.0, -65.4, CY - 0.7, CY + 0.7), APEX - 0.2, APEX + 1.1)       # the saints' pedestals
statue('nepomuk', -66.2, CY, APEX + 1.1, 4.4, math.pi)                              # St Helena
box_m('helenaCross', M['gold'], Matrix.Translation(P(-66.2, CY + 1.3, APEX + 3.8)), (0.3 * S, 0.3 * S, 5.6 * S))
box_m('helenaCrossBar', M['gold'], Matrix.Translation(P(-66.2, CY + 1.3, APEX + 5.3)), (0.3 * S, 2.2 * S, 0.3 * S))
for y, figure in ((CY - 11.6, 'madonnina'), (CY + 11.6, 'nepomuk')):           # St Casimir to the south, St Stanislaus to the north
    prism(REL, corners(-67.0, -65.2, y - 0.9, y + 0.9), 20.4, 21.6)
    statue(figure, -66.1, y, 21.6, 4.0, math.pi)
# the west wall in the portico: the great door, the side doors, the saints in their niches; and the corners outside it
DARK.append(spec(CW, CY, 1.2, 3.8, 7.6, (-1.0, 0.0), 'round'))
prism(REL, corners(CW - 0.4, CW, CY - 2.8, CY + 2.8), 9.0, 9.8)
for s in (-1, 1):
    DARK.append(spec(CW, CY + s * 8.4, 1.2, 2.2, 5.0, (-1.0, 0.0), 'round'))
    for y, figure in ((CY + s * 4.2, 'nepomuk'), (CY + s * 13.8, 'madonnina')):
        NICHES.append(spec(CW, y, 3.0, 1.9, 4.8, (-1.0, 0.0), 'round'))
        prism(REL, corners(CW - 0.7, CW, y - 1.1, y + 1.1), 2.6, 3.0)
        statue(figure, CW - 0.45, y, 3.0, 3.4, math.pi)
    WIN.append(spec(CW, CY + s * 8.4, 9.6, 1.8, 3.0, (-1.0, 0.0)))

# the colonnades down both long sides, the saints in the wall behind them, the windows above
for side, wall in ((-1, CS), (1, CN)):
    yo = wall + side * 3.8
    prism(STEPS, corners(-54.0, -22.0, min(wall, wall + side * 5.0), max(wall, wall + side * 5.0)), 0.0, 0.6)
    for k in range(8):
        x = -52.0 + 4.0 * k
        cylinder(f'colonnade{side}{k}', M['relief'], 0.68 * S, 11.0 * S, P(x, yo, 0.6), segs=16, r2=0.58 * S)
        cylinder(f'colonnadeEchinus{side}{k}', M['relief'], 0.62 * S, 0.4 * S, P(x, yo, 11.6), segs=16, r2=0.82 * S)
        prism(REL, corners(x - 0.9, x + 0.9, yo - 0.9, yo + 0.9), 12.0, 12.3)
    prism(REL, corners(-54.0, -22.0, min(wall, yo + side * 0.9), max(wall, yo + side * 0.9)), 12.3, 13.5)
    prism(REL, corners(-54.4, -21.6, min(wall, wall + side * 5.4), max(wall, wall + side * 5.4)), 13.5, 14.3)
    for k in range(7):
        x = -50.0 + 4.0 * k
        NICHES.append(spec(x, wall, 1.8, 1.7, 4.4, (0.0, side), 'round'))
        statue(('nepomuk', 'madonnina')[k % 2], x, wall + side * 0.4, 1.8, 3.0, side * math.pi / 2)
        WIN.append(spec(x, wall, 15.2, 1.7, 3.2, (0.0, side)))
for y in (CY - 9.0, CY, CY + 9.0):                                                  # the east end
    ARCHED.append(spec(CE, y, 7.0, 2.2, 6.0, (1.0, 0.0), 'round'))

# St Casimir's chapel at the south-east corner: its drum, green copper dome, lantern and gilded crown
KX0, KX1, KY0 = -20.0, -6.0, -46.0
KC = ((KX0 + KX1) / 2, (KY0 + CS) / 2)
prism(WHITE, corners(KX0, KX1, KY0, CS + 0.5), 0.0, 17.0)
for f in sides(corners(KX0, KX1, KY0, CS + 0.5)):
    L = f.length
    f.piece(REL, -0.4, L + 0.4, -0.01, 0.4, 0.0, 1.2)
    for u in (0.0, L - 1.6):
        f.piece(REL, u - 0.3, u + 1.9, -0.01, 0.45, 1.2, 15.6)
    f.piece(REL, -0.8, L + 0.8, -0.01, 0.8, 15.6, 17.0)
for x in (KX0 + 4.0, KX1 - 4.0):
    ARCHED.append(spec(x, KY0, 5.5, 2.0, 6.5, (0.0, -1.0), 'round'))
ARCHED.append(spec(KX1, KC[1], 5.5, 2.0, 6.5, (1.0, 0.0), 'round'))
cylinder('casimirDrum', M['white'], 5.0 * S, 6.0 * S, P(KC[0], KC[1], 17.0), segs=48)
annulus('casimirDrumBase', M['relief'], 5.5 * S, 4.6 * S, G + 17.0 * S, G + 17.8 * S, segs=48, center=(KC[0] * S, KC[1] * S))
annulus('casimirDrumCornice', M['relief'], 5.6 * S, 4.6 * S, G + 22.6 * S, G + 23.4 * S, segs=48, center=(KC[0] * S, KC[1] * S))
for k in range(8):
    a = k * math.pi / 4 + math.pi / 8
    ARCHED.append(spec(KC[0] + 5.0 * math.cos(a), KC[1] + 5.0 * math.sin(a), 18.6, 1.3, 3.0, (math.cos(a), math.sin(a)), 'round'))
lathe('casimirDome', M['copper'], [(r * S, z * S) for r, z in ((5.4, 0.0), (5.25, 1.2), (4.6, 3.0), (3.4, 4.6), (1.9, 5.7), (1.1, 6.1))], P(KC[0], KC[1], 23.4), segs=48, smooth=True)
cylinder('casimirLantern', M['white'], 1.1 * S, 2.4 * S, P(KC[0], KC[1], 29.4), segs=12)
for k in range(6):
    a = k * math.pi / 3
    DARK.append(spec(KC[0] + 1.05 * math.cos(a), KC[1] + 1.05 * math.sin(a), 29.8, 0.4, 1.4, (math.cos(a), math.sin(a)), 'round'))
lathe('casimirLanternDome', M['copper'], [(r * S, z * S) for r, z in ((1.4, 0.0), (1.2, 0.5), (0.6, 1.0), (0.2, 1.3))], P(KC[0], KC[1], 31.8), segs=24, smooth=True)
annulus('casimirCrown', M['gold'], 0.75 * S, 0.55 * S, G + 33.0 * S, G + 33.5 * S, segs=24, center=(KC[0] * S, KC[1] * S))
for k in range(8):
    a = k * math.pi / 4
    cylinder(f'crownPoint{k}', M['gold'], 0.13 * S, 0.55 * S, P(KC[0] + 0.65 * math.cos(a), KC[1] + 0.65 * math.sin(a), 33.5), segs=6, r2=0.02 * S)
cylinder('crownBall', M['gold'], 0.3 * S, 0.6 * S, P(KC[0], KC[1], 33.5), segs=12)
box_m('crownCross', M['gold'], Matrix.Translation(P(KC[0], KC[1], 34.9)), (0.18 * S, 0.18 * S, 1.8 * S))
box_m('crownCrossBar', M['gold'], Matrix.Translation(P(KC[0], KC[1], 35.3)), (1.0 * S, 0.18 * S, 0.18 * S))
# the Valavičiai chapel at the north-east corner
prism(WHITE, corners(KX0, KX1, CN - 0.5, CN + 9.0), 0.0, 15.0)
for f in sides(corners(KX0, KX1, CN - 0.5, CN + 9.0)):
    f.piece(REL, -0.6, f.length + 0.6, -0.01, 0.6, 14.0, 15.0)
hip_roof('valaviciaiRoof', M['tin'], (KX0 + KX1) / 2 * S, (CN + 4.25) * S, G + 15.0 * S, 14.6 * S, 10.1 * S, 4.0 * S, over=0.002)
ARCHED.append(spec(KX1, CN + 4.25, 5.0, 2.0, 5.5, (1.0, 0.0), 'round'))

# ------------------------------------------------------------------ the bell tower, standing apart in the square
BX, BY = -80.0, -50.0
cylinder('bellBase', M['white'], 6.2 * S, 20.0 * S, P(BX, BY, 0.0), segs=48)
for z0, z1, r in ((0.0, 1.0, 6.6), (9.6, 10.2, 6.5), (19.2, 20.2, 7.0)):
    annulus(f'bellBand{z0}', M['relief'], r * S, 5.6 * S, G + z0 * S, G + z1 * S, segs=48, center=(BX * S, BY * S))
for k in range(6):
    a = k * math.pi / 3 + 0.3
    for z in (3.6, 13.0):
        DARK.append(spec(BX + 6.2 * math.cos(a), BY + 6.2 * math.sin(a), z, 0.6, 2.6, (math.cos(a), math.sin(a)), 'round'))
DARK.append(spec(BX + 6.2 * math.cos(1.2), BY + 6.2 * math.sin(1.2), 1.0, 2.2, 4.0, (math.cos(1.2), math.sin(1.2)), 'round'))
TIERS = [(20.2, 31.0, 5.0, 'openings'), (32.4, 40.4, 4.0, 'clocks'), (41.6, 45.6, 2.9, 'little')]
SKIRTS = [(20.2, 6.8, 4.6, 1.6, 48, 0.0), (31.4, 5.6, 3.7, 1.2, 8, math.pi / 8), (40.8, 4.6, 2.6, 1.0, 8, math.pi / 8)]
for k, (z, r0, r1, rise, segs, phase) in enumerate(SKIRTS):
    lathe(f'bellSkirt{k}', M['slate'], [(r0 * S, 0.0), (r1 * S, rise * S)], (0, 0, 0), segs=segs, matrix=Matrix.Translation(P(BX, BY, z)) @ Matrix.Rotation(phase, 4, 'Z'))
for k, (z0, z1, r, kind) in enumerate(TIERS):
    prism(WHITE, octagon(BX, BY, r), z0, z1)
    prism(REL, octagon(BX, BY, r * 1.12), z1 - 0.6, z1 + 0.4)
    apothem = r * math.cos(math.pi / 8)
    for j in range(8):
        a = j * math.pi / 4
        n = (math.cos(a), math.sin(a))
        cx, cy = BX + apothem * n[0], BY + apothem * n[1]
        c = octagon(BX, BY, r)[j]
        cylinder(f'bellPilaster{k}{j}', M['relief'], 0.28 * S, (z1 - z0 - 0.6) * S, P(c[0], c[1], z0), segs=8)
        if kind == 'openings':
            DARK.append(spec(cx, cy, z0 + 2.6, 1.7, 5.4, n, 'round'))
        elif kind == 'clocks' and j % 2 == 0:
            m = Matrix.Translation(P(cx + 0.15 * n[0], cy + 0.15 * n[1], z0 + 4.2)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
            cylinder(f'bellDial{j}', M['dial'], 1.25 * S, 0.3 * S, (0, 0, 0), segs=40, matrix=m)
            annulus(f'bellDialRim{j}', M['gold'], 1.38 * S, 1.2 * S, -0.1 * S, 0.45 * S, segs=40, matrix=m)
            hand = (cx + 0.5 * n[0], cy + 0.5 * n[1])
            box_m(f'bellHour{j}', M['gold'], Matrix.Translation(P(hand[0], hand[1], z0 + 4.6)) @ Matrix.Rotation(a, 4, 'Z'), (0.1 * S, 0.16 * S, 0.8 * S))
            box_m(f'bellMinute{j}', M['gold'], Matrix.Translation(P(hand[0] - 0.5 * n[1], hand[1] + 0.5 * n[0], z0 + 4.2)) @ Matrix.Rotation(a, 4, 'Z'), (0.1 * S, 1.0 * S, 0.14 * S))
        elif kind == 'clocks':
            DARK.append(spec(cx, cy, z0 + 3.0, 0.9, 2.6, n, 'round'))
        else:
            DARK.append(spec(cx, cy, z0 + 1.0, 0.8, 2.2, n, 'round'))
lathe('bellSpire', M['slate'], [(r * S, z * S) for r, z in ((3.2, 0.0), (2.5, 1.0), (1.3, 3.8), (0.35, 8.6), (0.08, 9.8))], (0, 0, 0), segs=8,
      matrix=Matrix.Translation(P(BX, BY, 46.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
cylinder('bellBall', M['gold'], 0.35 * S, 0.7 * S, P(BX, BY, 55.6), segs=12)
box_m('bellCross', M['gold'], Matrix.Translation(P(BX, BY, 57.2)), (0.16 * S, 0.16 * S, 2.4 * S))
box_m('bellCrossBar', M['gold'], Matrix.Translation(P(BX, BY, 57.7)), (1.2 * S, 0.16 * S, 0.16 * S))

# ------------------------------------------------------------------ the Palace of the Grand Dukes round its courtyard
QX0, QX1, QY0, QY1, QD, QH = 4.0, 46.0, -36.0, 2.0, 12.0, 17.0
QWINGS = [(QX0, QX1, QY0, QY0 + QD, 'x'), (QX0, QX1, QY1 - QD, QY1, 'x'), (QX0, QX0 + QD, QY0 + QD, QY1 - QD, 'y'), (QX1 - QD, QX1, QY0 + QD, QY1 - QD, 'y')]
for k, (x0, x1, y0, y1, along) in enumerate(QWINGS):
    prism(PAL, corners(x0, x1, y0, y1), 0.0, QH)
    gable_roof(f'palaceRoof{k}', M['tiles'], x0 * S, x1 * S, y0 * S, y1 * S, G + (QH + 0.2) * S, min(x1 - x0, y1 - y0) * 0.42 * S, over=0.004, along=along)
for outline in (corners(QX0, QX1, QY0, QY1), list(reversed(corners(QX0 + QD, QX1 - QD, QY0 + QD, QY1 - QD)))):
    for f in sides(outline):
        L = f.length
        f.piece(REL, -0.3, L + 0.3, -0.01, 0.35, 0.0, 1.0)
        f.piece(REL, -0.5, L + 0.5, -0.01, 0.6, QH - 0.8, QH + 0.2)
        f.piece(REL, -0.3, L + 0.3, -0.01, 0.3, 5.0, 5.4)
        n = max(2, int(L / 4.2))
        for j in range(n):
            q = f.at(L * (j + 0.5) / n, 0.0)
            ARCHED.append(spec(q[0], q[1], 1.4, 1.6, 2.8, f.n, 'round'))
            for z in (6.4, 11.2):
                WIN.append(spec(q[0], q[1], z, 1.4, 2.6, f.n))
f = Front((QX0, QY1), (QX0, QY0))                                                   # the west front's portal, facing the cathedral
f.piece(REL, f.length / 2 - 2.6, f.length / 2 + 2.6, -0.01, 0.6, 0.0, 6.0)
DARK.append(spec(*f.at(f.length / 2, 0.6), 0.0, 2.6, 4.6, f.n, 'round'))

# the Old Arsenal to the north, under the hill
AX0, AX1, AY0, AY1 = -36.0, -4.0, 22.0, 34.0
prism(PAL, corners(AX0, AX1, AY0, AY1), 0.0, 11.0)
gable_roof('arsenalRoof', M['tiles'], AX0 * S, AX1 * S, AY0 * S, AY1 * S, G + 11.2 * S, 5.2 * S, over=0.004, along='x')
for f in sides(corners(AX0, AX1, AY0, AY1)):
    L = f.length
    f.piece(REL, -0.3, L + 0.3, -0.01, 0.3, 0.0, 0.8)
    f.piece(REL, -0.4, L + 0.4, -0.01, 0.5, 10.4, 11.2)
    n = max(2, int(L / 4.0))
    for j in range(n):
        q = f.at(L * (j + 0.5) / n, 0.0)
        ARCHED.append(spec(q[0], q[1], 1.4, 1.4, 2.6, f.n, 'round'))
        WIN.append(spec(q[0], q[1], 6.4, 1.3, 2.4, f.n))

# ------------------------------------------------------------------ the Upper Castle on the hill: Gediminas Tower and the ruined walls
TX, TY = 44.0, 47.0
TZ = ground(TX, TY)
prism(BRICK, corners(TX - 4.6, TX + 4.6, TY - 4.6, TY + 4.6), TZ - 2.0, TZ + 7.0)    # the square lower storey
for f in sides(corners(TX - 4.6, TX + 4.6, TY - 4.6, TY + 4.6)):
    f.piece(BRICKD, -0.3, f.length + 0.3, -0.01, 0.3, TZ + 6.4, TZ + 7.0)
    q = f.at(f.length / 2, 0.0)
    ARCHED.append(spec(q[0], q[1], TZ + 2.6, 1.0, 2.2, f.n, 'round'))
prism(BRICK, octagon(TX, TY, 5.2), TZ + 7.0, TZ + 19.0)                              # the two octagonal storeys
for z0, z1 in ((7.0, 13.2), (13.2, 19.0)):
    for f in sides(octagon(TX, TY, 5.2)):
        f.piece(BRICKD, -0.2, f.length + 0.2, -0.01, 0.25, TZ + z1 - 0.6, TZ + z1)
        q = f.at(f.length / 2, 0.0)
        ARCHED.append(spec(q[0], q[1], TZ + z0 + 1.6, 1.0, 2.6, f.n, 'round'))
for f in sides(octagon(TX, TY, 5.4)):                                                # the parapet round the lookout
    f.piece(BRICK, 0.0, f.length, -0.6, 0.0, TZ + 19.0, TZ + 20.4)
    f.piece(BRICKD, -0.15, f.length + 0.15, -0.75, 0.15, TZ + 20.4, TZ + 20.7)
cylinder('flagpole', M['pole'], 0.12 * S, 9.0 * S, P(TX, TY, TZ + 19.0), segs=8)
for k, c in enumerate(('yellow', 'green', 'red')):
    box_m(f'flag{k}', M[c], Matrix.Translation(P(TX, TY - 2.2, TZ + 27.3 - k * 1.0)), (0.1 * S, 4.0 * S, 1.0 * S))
for x0, x1, y0, y1 in ((52.0, 64.0, 40.0, 41.6), (62.4, 64.0, 41.6, 54.0), (54.0, 62.4, 52.4, 54.0), (50.0, 51.6, 46.0, 52.0)):   # the palace's ruined walls
    z = min(ground(x, y) for x in (x0, x1) for y in (y0, y1))
    prism(BRICK, corners(x0, x1, y0, y1), z - 1.0, z + rng.uniform(2.5, 4.0))

# ------------------------------------------------------------------ the old town's houses along the square's south side
BODIES = [bmesh.new() for _ in HOUSE_MATS]


def house(x, y, w, d, storeys, k):
    """A house w wide (along x) and d deep, its fronts north and south, under a red tiled gable."""
    H = 4.6 + 3.4 * (storeys - 1) + 0.8
    prism(BODIES[k], corners(x - w / 2, x + w / 2, y - d / 2, y + d / 2), 0.0, H)
    for f in sides(corners(x - w / 2, x + w / 2, y - d / 2, y + d / 2)):
        f.piece(REL, -0.2, f.length + 0.2, -0.01, 0.35, H - 0.6, H - 0.1)
    for face in (Front((x - w / 2, y - d / 2), (x + w / 2, y - d / 2)), Front((x + w / 2, y + d / 2), (x - w / 2, y + d / 2))):
        n = max(2, int(w / 3.0))
        for j in range(n):
            q = face.at(w * (j + 0.5) / n, 0.0)
            ARCHED.append(spec(q[0], q[1], 0.8, 1.4, 3.0, face.n, 'round'))
            for s in range(1, storeys):
                WIN.append(spec(q[0], q[1], 5.2 + 3.4 * (s - 1), 1.2, 2.1, face.n))
    yz_prism(TILES, [(y - d / 2 - 0.3, H), (y + d / 2 + 0.3, H), (y, H + d * 0.42)], x - w / 2 - 0.2, x + w / 2 + 0.2)


def fits(x, y, w, d):
    for u in (-w / 2, 0.0, w / 2):
        for v in (-d / 2, 0.0, d / 2):
            if math.hypot(x + u, y + v) > RC - 1.2 or y + v > -80.0:
                return False
    return True


for gy in range(-90, -130, -13):
    gx = -120.0
    while gx < 120.0:
        w = rng.uniform(8.5, 13.0)
        if fits(gx + w / 2, gy, w, 11.0):
            house(gx + w / 2, gy, w - 0.4, 11.0, rng.choice((3, 3, 4)), rng.randrange(len(HOUSE_MATS)))
        gx += w
for k, bm in enumerate(BODIES):
    finish(f'houses{k}', bm, HOUSE_MATS[k], smooth_sides=False)

# ------------------------------------------------------------------ everything gathered by material, the windows
finish('cathedralWalls', WHITE, M['white'], smooth_sides=False)
finish('reliefWork', REL, M['relief'], smooth_sides=False)
finish('steps', STEPS, M['steps'], smooth_sides=False)
finish('palaceWalls', PAL, M['palace'], smooth_sides=False)
finish('gediminasBrick', BRICK, M['brick'], smooth_sides=False)
finish('gediminasBands', BRICKD, M['brickDark'], smooth_sides=False)
finish('tileRoofs', TILES, M['tiles'], smooth_sides=False)
glazed('windows', WIN, M['frame'], glass=M['glass'], depth=0.25 * S)
glazed('arches', ARCHED, M['frame'], glass=M['glass'], depth=0.25 * S, bars=False)
windows('openings', M['dark'], DARK, depth=0.5 * S)
windows('niches', M['dark'], NICHES, depth=0.5 * S)

# ------------------------------------------------------------------ trees on the hill and in the park, lamps and people on the square
for k in range(26):
    a = rng.uniform(-1.4, 2.8) if k < 22 else rng.uniform(3.5, 4.4)
    r = rng.uniform(22.0, 38.0)
    x, y = HC[0] + r * math.cos(a), HC[1] + 1.15 * r * math.sin(a)
    if math.hypot(x, y) < RC - 5.0 and not on_path(x, y) and ground(x, y) > 1.0 and math.hypot(x - TX, y - TY) > 14.0:
        tree(f'hillTree{k}', x * S, y * S, rng.uniform(9.0, 12.0) * S, rng.uniform(3.4, 4.4) * S, mat=('leaf', 'leafDark')[k % 2], z=P(x, y, ground(x, y)).z - 0.3 * S)
for k, (x, y) in enumerate(((-72.0, 26.0), (-90.0, 24.0), (-56.0, 32.0), (-46.0, 44.0), (-26.0, 46.0), (-12.0, 58.0), (2.0, 64.0), (-40.0, 96.0), (-62.0, 88.0), (-8.0, 104.0),
                            (20.0, -58.0), (36.0, -64.0), (52.0, -56.0), (64.0, -66.0), (28.0, -72.0))):
    if math.hypot(x, y) < RC - 6.0 and across(x, y) > RIVER + 5.0:
        tree(f'parkTree{k}', x * S, y * S, 10.0 * S, 4.0 * S, mat=('leaf', 'leafDark')[k % 2], z=P(x, y, ground(x, y)).z - 0.2 * S)
for k, (x, y) in enumerate(((-90.0, -20.0), (-90.0, -2.0), (-50.0, -64.0), (-28.0, -64.0), (-6.0, -64.0), (-96.0, -40.0))):
    cylinder(f'lampPost{k}', M['pole'], 0.12 * S, 4.2 * S, P(x, y, 0.0), segs=8)
    cylinder(f'lampHead{k}', M['lamp'], 0.32 * S, 0.7 * S, P(x, y, 4.2), segs=8, r2=0.42 * S)
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
k = 0
while k < 40:
    x, y = rng.uniform(-110.0, 0.0), rng.uniform(-74.0, 4.0)
    if math.hypot(x, y) > RC - 4.0 or (-70.0 < x < -4.0 and -48.0 < y < 10.0) or math.hypot(x - BX, y - BY) < 8.0:
        continue
    person(f'p{k}', x * S, y * S, rng.random() * 6.28, SHIRTS[k % 5], scale=PS, z=G + 0.0018)
    k += 1

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land, turf, rim_cut, neris] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('vilnius')

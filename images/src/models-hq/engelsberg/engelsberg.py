# Engelsberg ironworks, Sweden, in the high-quality look (hq.py, parts.py), laid out in metres, drawn
# smaller and closer together than it is. The blast furnace house: its battered tower of rough granite
# with the dressed-stone casting arch, the timber charging house on top in dark brown-ochre boards with
# white corner boards and windows, its steep roof, gable and roof lantern; the water wheel at its side
# turning in its stone race, fed by the timber flume on its trestles; the covered charcoal bridge on its
# trestles running across to the charcoal barn on the rising ground, its stone footing, doors and roof.
# By the lake the ironmaster's wooden manor house, pale yellow with white corners, two storeys of
# windows, its door and steps, hipped roof and chimneys, and its jetty out into the water. The workers'
# cottages in the same dark brown-ochre boards with white trim, their steep roofs and chimneys. The
# gravel yard and the shore road, the pebbly shore and the lake, pines, a lime, a birch and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P engelsberg.py -- engelsberg-1024.png 1024 engelsberg.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.065, origin=(0.0, 0.0))
S = PL.S
M['enGranite'] = cavity(rubble('enGranite', '#8f8a80', '#6a655d', 1.7, 1.0, S, vary='#aaa498'), 0.04, 0.55)
M['enDressed'] = cavity(ashlar('enDressed', '#bdb6a8', '#b2ab9d', '#b4ad9f', 1.6, 0.8, S), 0.03, 0.45)
M['enOchre'] = cavity(banded(material('enOchre', '#7b5428', 0.75, vary='#6e4a23', vary_scale=30, bump=0.15, bump_scale=200), 'Z', 0.314 / (0.3 * S), strength=0.3), 0.02, 0.5)
M['enYellow'] = cavity(banded(material('enYellow', '#e6cd86', 0.7, vary='#dcc27a', vary_scale=30, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.25 * S), strength=0.2), 0.02, 0.45)
M['enWhite'] = cavity(material('enWhite', '#f1ede3', 0.6, vary='#e8e3d8', vary_scale=20), 0.02, 0.35)
M['enRoof'] = cavity(banded(material('enRoof', '#3c3f43', 0.6, vary='#45484c', vary_scale=20, bump=0.15, bump_scale=250), 'Z', 0.314 / (0.45 * S), strength=0.35), 0.02, 0.5)
M['enSlate'] = cavity(banded(material('enSlate', '#535a62', 0.5, vary='#4a5159', vary_scale=20, bump=0.15, bump_scale=250), 'Z', 0.314 / (0.4 * S), strength=0.3), 0.02, 0.5)
M['enTimber'] = cavity(material('enTimber', '#7a6c5b', 0.85, vary='#6b5e4f', vary_scale=30, bump=0.3, bump_scale=200), 0.02, 0.5)
M['enLake'] = material('enLake', '#3d7f97', 0.08, vary='#4a8ca2', vary_scale=6, bump=0.2, bump_scale=40)
M['enShore'] = material('enShore', '#9a8f7c', 0.9, vary='#857a68', vary_scale=40, bump=0.6, bump_scale=400)
M['enLawn'] = material('enLawn', '#6f9a47', 0.9, vary='#7fa652', vary_scale=8, bump=0.4, bump_scale=300)
M['enPine'] = material('enPine', '#335c34', 0.85, vary='#3f6b3d', vary_scale=14, bump=0.3, bump_scale=120)
M['enBark'] = material('enBark', '#6e4c36', 0.9, vary='#573b2a', vary_scale=30, bump=0.5, bump_scale=300)
M['enBirch'] = material('enBirch', '#e6e1d6', 0.7, vary='#cfc9bd', vary_scale=40)
Z0 = 0.05
SHORE = -14.5                                        # the lake's edge, give or take its wobble
HILL = 3.2                                           # the rise the charcoal barn stands on
WX, WY, WZ, WR = -6.3, 0.0, 3.8, 2.9                 # the water wheel: its centre and radius


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def shore(mx):
    return SHORE + 0.8 * math.sin(mx * 0.25)


def gh(mx, my):
    sh = shore(mx)
    if my < sh:
        return max(-1.4, Z0 - 1.45 * (sh - my) / 1.4)
    return Z0 + HILL * smooth((mx - 5.0) / 6.0) * smooth((my + 7.0) / 4.0)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    sh = shore(mx)
    if my < sh + 0.6:
        return 2
    if sh + 1.6 < my < sh + 3.4:
        return 1
    if abs(mx) < 6.0 and my < -4.5:
        return 1
    return 0


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S, [M['enLawn'], M['gravel'], M['enShore']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def gable_x(x0, y0, x1, y1, z, rise, over, roof='roof', fill='ochre'):
    """A gabled roof with its ridge along x over walls topped at z, and the gables' boarded triangles."""
    yc, hd, t = (y0 + y1) / 2, (y1 - y0) / 2, 0.22
    ze = z - over * rise / hd
    K.prism_x(roof, x0 - over, x1 + over, [(y0 - over, ze), (y0 - over, ze + t), (yc, z + rise + t), (y1 + over, ze + t), (y1 + over, ze), (yc, z + rise)])
    K.prism_x(fill, x0, x1, [(y0, z - 0.1), (y1, z - 0.1), (yc, z + rise - 0.03)])
    for x in (x0 - over + 0.05, x1 + over - 0.05):                     # white barge boards along the gables
        for ya, za in ((y0 - over, ze), (y1 + over, ze)):
            bar('barge', M['enWhite'], PL.p(x, ya, za + 0.1), PL.p(x, yc, z + rise + 0.12), 0.2 * S)


def corners(x0, y0, x1, y1, z0, z1):
    for x, y in rect(x0, y0, x1, y1):
        K.box('white', x - 0.16, y - 0.16, x + 0.16, y + 0.16, z0, z1)


def frustum(role, x0, y0, x1, y1, z0, z1, d):
    """A block whose sides lean in by d metres from z0 to z1 (the furnace's battered tower)."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z1)) for x, y in rect(x0 + d, y0 + d, x1 - d, y1 - d)],
              [bm.verts.new(PL.p(x, y, z0)) for x, y in rect(x0, y0, x1, y1)])


# ------------------------------------------------------------------ the blast furnace house
K.box('granite', -5.0, -5.0, 5.0, 5.0, -0.5, 1.0)
frustum('granite', -4.85, -4.85, 4.85, 4.85, 1.0, 9.0, 0.35)
K.opening('dressed', 0.0, -4.85, -0.1, 4.4, 5.4, 0.0, -1.0, 'round', 0.8)       # the casting arch
K.opening('shade', 0.0, -4.85, 0.0, 3.3, 4.7, 0.0, -1.0, 'round', 0.86)
K.opening('door', 0.0, -4.85, 0.0, 1.4, 2.2, 0.0, -1.0, 'round', 0.92)
K.box('timber', -5.15, -5.15, 5.15, 5.15, 8.75, 9.15)
K.box('ochre', -5.0, -5.0, 5.0, 5.0, 9.0, 15.0)
corners(-5.0, -5.0, 5.0, 5.0, 9.15, 15.0)
K.band('white', rect(-5.0, -5.0, 5.0, 5.0), 14.7, 15.0, 0.1)
for x in (-2.9, 0.0, 2.9):
    K.window(x, -5.0, 11.4, 0.9, 1.2, 0.0, -1.0, frame='white', glass='glass', sill=False, depth=0.2)
for y in (-2.4, 2.4):
    K.window(-5.0, y, 11.4, 0.9, 1.2, -1.0, 0.0, frame='white', glass='glass', sill=False, depth=0.2)
K.window(-5.0, 0.0, 16.0, 0.8, 1.0, -1.0, 0.0, frame='white', glass='glass', sill=False, depth=0.2)
gable_x(-5.0, -5.0, 5.0, 5.0, 15.0, 4.5, 0.6)
K.box('ochre', -1.2, -1.2, 1.2, 1.2, 18.0, 20.6)                                  # the roof lantern
corners(-1.2, -1.2, 1.2, 1.2, 18.4, 20.6)
K.opening('shade', 0.0, -1.2, 18.9, 1.4, 1.1, 0.0, -1.0, 'rect', 0.2)
K.opening('shade', -1.2, 0.0, 18.9, 1.4, 1.1, -1.0, 0.0, 'rect', 0.2)
gable_x(-1.2, -1.2, 1.2, 1.2, 20.6, 1.3, 0.35)

# ------------------------------------------------------------------ the water wheel, its race and flume
K.box('granite', -7.9, -3.7, -5.0, 3.7, -0.5, 0.75)
K.box('water', -7.6, -3.4, -5.3, 3.4, -0.5, 0.82)
for k, x in enumerate((WX - 0.55, WX + 0.55)):
    tube(f'rim{k}', M['enTimber'], [PL.p(x, WY + WR * math.cos(a), WZ + WR * math.sin(a)).to_tuple()
                                    for a in (2 * math.pi * j / 40 for j in range(41))], 0.13 * S)
    for j in range(8):
        a = 2 * math.pi * j / 8
        bar(f'spoke{k}{j}', M['enTimber'], PL.p(x, WY, WZ), PL.p(x, WY + WR * math.cos(a), WZ + WR * math.sin(a)), 0.16 * S)
for j in range(16):
    a = 2 * math.pi * (j + 0.5) / 16
    y, z = WY + (WR - 0.15) * math.cos(a), WZ + (WR - 0.15) * math.sin(a)
    bar(f'paddle{j}', M['enTimber'], PL.p(WX - 0.62, y, z), PL.p(WX + 0.62, y, z), 0.3 * S)
bar('hub', M['enTimber'], PL.p(WX - 0.7, WY, WZ), PL.p(WX + 0.7, WY, WZ), 0.9 * S)
bar('axle', M['iron'], PL.p(-7.4, WY, WZ), PL.p(-4.6, WY, WZ), 0.35 * S)
K.box('timber', WX - 0.55, 0.3, WX + 0.55, 17.0, 6.9, 7.5)                           # the flume
K.box('water', WX - 0.4, 0.3, WX + 0.4, 17.0, 7.42, 7.52)
for y in (4.0, 8.0, 12.0, 15.8):
    for dx in (-0.5, 0.5):
        K.box('timber', WX + dx - 0.15, y - 0.15, WX + dx + 0.15, y + 0.15, -0.3, 6.9)
    K.box('timber', WX - 0.75, y - 0.12, WX + 0.75, y + 0.12, 6.6, 6.9)
    bar(f'brace{y:.0f}', M['enTimber'], PL.p(WX - 0.5, y, 0.6), PL.p(WX + 0.5, y, 6.4), 0.12 * S)
K.box('granite', WX - 1.1, 16.6, WX + 1.1, 18.4, -0.5, 7.0)                        # the sluice on its stone pier
K.box('timber', WX - 0.9, 16.8, WX + 0.9, 18.2, 7.0, 8.6)
gable_x(WX - 0.9, 16.8, WX + 0.9, 18.2, 8.6, 0.8, 0.25)

# ------------------------------------------------------------------ the charcoal bridge and the charcoal barn
BX0, BX1, BY0, BY1 = 13.0, 20.0, -1.0, 6.0                                     # the charcoal barn
CY0, CY1 = 1.1, 3.9                                                              # the covered bridge
K.box('timber', 5.0, CY0 - 0.15, BX0, CY1 + 0.15, 8.6, 9.0)
K.box('timber', 5.0, CY0, BX0, CY1, 9.0, 11.4)
for x in (6.4, 8.0, 9.6, 11.2):
    K.opening('shade', x, CY0, 10.0, 0.7, 0.55, 0.0, -1.0, 'rect', 0.12)
    K.opening('white', x - 0.8, CY0, 9.0, 0.16, 2.4, 0.0, -1.0, 'rect', 0.1)
gable_x(5.0, CY0, BX0, CY1, 11.4, 1.4, 0.4, fill='timber')
for x in (6.8, 9.0, 11.2):
    for y in (CY0 + 0.25, CY1 - 0.25):
        K.box('timber', x - 0.18, y - 0.18, x + 0.18, y + 0.18, -0.3, 8.6)
    bar(f'trestle{x:.0f}', M['enTimber'], PL.p(x, CY0 + 0.1, 1.6), PL.p(x, CY1 - 0.1, 8.2), 0.14 * S)
for xa, xb in ((6.8, 9.0), (9.0, 11.2)):
    bar(f'brace{xa:.0f}', M['enTimber'], PL.p(xa, CY0 + 0.05, gh(xa, CY0) + 0.6), PL.p(xb, CY0 + 0.05, 8.3), 0.14 * S)
BZ = Z0 + HILL
K.box('granite', BX0 - 0.2, BY0 - 0.2, BX1 + 0.2, BY1 + 0.2, BZ - 1.2, BZ + 0.6)
K.box('ochre', BX0, BY0, BX1, BY1, BZ + 0.6, 10.2)
corners(BX0, BY0, BX1, BY1, BZ + 0.6, 10.2)
K.band('white', rect(BX0, BY0, BX1, BY1), 9.95, 10.2, 0.08)
for x in (BX0 + 2.0, BX1 - 2.0):
    K.opening('white', x, BY0, BZ + 0.5, 2.3, 3.2, 0.0, -1.0, 'rect', 0.22)
    K.opening('door', x, BY0, BZ + 0.6, 2.0, 2.9, 0.0, -1.0, 'rect', 0.3)
    K.window(x, BY0, BZ + 4.3, 0.8, 0.8, 0.0, -1.0, frame='white', glass='shade', sill=False, bars=False, depth=0.2)
gable_x(BX0, BY0, BX1, BY1, 10.2, 3.6, 0.5)

# ------------------------------------------------------------------ the manor house by the lake
MX0, MY0, MX1, MY1 = 4.0, -11.0, 13.5, -5.5
K.box('granite', MX0 - 0.2, MY0 - 0.2, MX1 + 0.2, MY1 + 0.2, -0.5, 0.6)
K.box('yellow', MX0, MY0, MX1, MY1, 0.6, 7.0)
corners(MX0, MY0, MX1, MY1, 0.6, 7.0)
K.band('white', rect(MX0, MY0, MX1, MY1), 3.6, 3.85, 0.08)
K.band('white', rect(MX0, MY0, MX1, MY1), 6.6, 7.0, 0.15)
for k in range(5):
    x = MX0 + (MX1 - MX0) * (k + 0.5) / 5
    K.window(x, MY0, 4.4, 1.0, 1.5, 0.0, -1.0, frame='white', glass='glass', hood='cornice', depth=0.2)
    if k == 2:
        K.opening('white', x, MY0, 0.55, 1.9, 2.9, 0.0, -1.0, 'rect', 0.3)
        K.opening('door', x, MY0, 0.6, 1.3, 2.5, 0.0, -1.0, 'rect', 0.36)
        K.relief('white', x, MY0, 0.0, -1.0, -0.1, 0.45, [(-1.4, 3.5), (1.4, 3.5), (0.0, 4.1)])
        for j in range(3):
            K.box('granite', x - 1.5 + 0.2 * j, MY0 - 1.5 + 0.4 * j, x + 1.5 - 0.2 * j, MY0, -0.3, 0.2 + 0.2 * j)
        continue
    K.window(x, MY0, 1.4, 1.0, 1.5, 0.0, -1.0, frame='white', glass='glass', depth=0.2)
for y in (-9.4, -7.1):
    for z in (1.4, 4.4):
        K.window(MX0, y, z, 1.0, 1.5, -1.0, 0.0, frame='white', glass='glass', depth=0.2)
K.hip('slate', MX0, MY0, MX1, MY1, 7.0, 3.0, over=0.5)
for x in (6.4, 11.1):
    K.chimney(x, (MY0 + MY1) / 2, 8.0, 3.0, w=0.8, role='white', cap='roof')
for x, y in ((MX0 - 1.4, -10.4), (MX0 - 1.6, -8.0), (MX0 - 1.3, -6.0)):
    K.blob('bush', x, y, 0.7, 0.85, 0.8)
K.box('timber', 8.2, -19.0, 9.6, shore(8.9) + 0.6, 0.1, 0.3)                         # the jetty
for y in (-14.6, -16.6, -18.6):
    for x in (8.35, 9.45):
        K.box('timber', x - 0.12, y - 0.12, x + 0.12, y + 0.12, -1.4, 0.15)

# ------------------------------------------------------------------ the workers' cottages
for x0, y0, x1, y1 in ((-19.0, -8.0, -12.5, -3.5), (-18.5, 2.0, -12.0, 6.5), (-14.0, 10.0, -8.0, 14.5)):
    K.box('granite', x0 - 0.15, y0 - 0.15, x1 + 0.15, y1 + 0.15, -0.5, 0.5)
    K.box('ochre', x0, y0, x1, y1, 0.5, 3.4)
    corners(x0, y0, x1, y1, 0.5, 3.4)
    K.band('white', rect(x0, y0, x1, y1), 3.2, 3.4, 0.06)
    xc = (x0 + x1) / 2
    K.opening('white', xc, y0, 0.45, 1.3, 2.3, 0.0, -1.0, 'rect', 0.22)
    K.opening('door', xc, y0, 0.5, 1.0, 2.1, 0.0, -1.0, 'rect', 0.28)
    for x in (x0 + 1.3, x1 - 1.3):
        K.window(x, y0, 1.3, 0.9, 1.1, 0.0, -1.0, frame='white', glass='glass', sill=False, depth=0.2)
    K.window(x0, (y0 + y1) / 2, 1.3, 0.9, 1.1, -1.0, 0.0, frame='white', glass='glass', sill=False, depth=0.2)
    K.window(x0, (y0 + y1) / 2, 4.0, 0.6, 0.7, -1.0, 0.0, frame='white', glass='glass', sill=False, bars=False, depth=0.2)
    gable_x(x0, y0, x1, y1, 3.4, 2.5, 0.45)
    K.chimney(xc + 1.0, (y0 + y1) / 2, 4.6, 2.0, w=0.7, role='white', cap='roof')


# ------------------------------------------------------------------ the lake, trees and people
def pine(name, x, y, h, spread, seed):
    r = random.Random(seed)
    g = gh(x, y)
    lean = r.uniform(-0.5, 0.5)
    top = (x + lean, y + r.uniform(-0.4, 0.4), g + h)
    tube(name + 'Trunk', M['enBark'], [PL.p(x, y, g - 0.2).to_tuple(), PL.p(x + lean * 0.3, y, g + h * 0.45).to_tuple(), PL.p(*top).to_tuple()], 0.24 * S)
    for j in range(7):
        a = 2 * math.pi * j / 7 + r.uniform(-0.3, 0.3)
        zz = g + h * r.uniform(0.45, 0.9)
        ex, ey = top[0] + math.cos(a) * spread * r.uniform(0.3, 0.55), top[1] + math.sin(a) * spread * r.uniform(0.3, 0.55)
        tube(f'{name}Branch{j}', M['enBark'], [PL.p(x + lean * (zz - g) / h, y, zz - 0.6).to_tuple(), PL.p(ex, ey, zz).to_tuple()], 0.08 * S)
        K.blob('pine', ex, ey, zz + 0.25, spread * r.uniform(0.42, 0.5), 0.45)
    K.blob('pine', top[0], top[1], top[2], spread * 0.5, 0.48)


reach = PL.reach - 0.25
lo = math.asin(-(SHORE + 1.5) / reach)
arc = [(reach * math.cos(a), reach * math.sin(a)) for a in (math.pi + lo + (math.pi - 2 * lo) * k / 40 for k in range(41))]
K.solid('water', arc, -1.5, -0.45)
for k, (x, y, h, spread) in enumerate(((-1.0, 16.5, 11.0, 4.0), (5.5, 17.5, 10.0, 3.8), (-4.0, 19.0, 9.5, 3.6))):
    pine(f'pine{k}', x, y, h, spread, 40 + k)
tree('lime', *PL.xy(9.0, 15.0), h=8.5 * S, r=2.6 * S, mat='leaf', z=PL.p(0, 0, gh(9.0, 15.0)).z)
tree('birch', *PL.xy(16.0, -10.5), h=8.0 * S, r=2.0 * S, mat='leaf', z=PL.p(0, 0, gh(16.0, -10.5)).z)
bpy.data.objects['birchTrunk'].data.materials[0] = M['enBirch']
SPOTS = [(-1.0, -8.0, Z0), (2.5, -6.5, Z0), (-8.0, -12.0, Z0), (6.0, -12.2, Z0), (-14.5, -1.5, Z0), (9.0, -17.5, 0.3), (8.7, -12.6, Z0),
         (-9.5, 8.0, Z0)]
K.people(SPOTS, PL.people_scale(), seed=911)
K.build({'granite': M['enGranite'], 'dressed': M['enDressed'], 'ochre': M['enOchre'], 'yellow': M['enYellow'], 'white': M['enWhite'], 'roof': M['enRoof'],
         'slate': M['enSlate'], 'timber': M['enTimber'], 'water': M['enLake'], 'shade': M['shadow'], 'door': M['door'], 'glass': M['glass'],
         'bush': M['leafDark'], 'pine': M['enPine']})

# turned so the furnace's arch and its wheel side both face the camera, the lake in front
R = Matrix.Rotation(math.radians(-4.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('engelsberg')

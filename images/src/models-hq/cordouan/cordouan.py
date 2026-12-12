# The Cordouan Lighthouse in the high-quality look (hq.py), laid out in metres: "the king of lighthouses"
# on its reef at the mouth of the Gironde, the pale limestone tower rising from the round courtyard of
# the circle, the ring of the keepers' lodgings with its battered sea wall, windows and parapet; the
# Renaissance storeys of 1611, the ground floor with its portal of columns and pediment under a gallery,
# the King's apartment with its paired pilasters, pedimented windows and balustraded gallery, the chapel
# storey with its arched windows; Teulère's tall tapering tower of 1788 on top with its string courses,
# the watch gallery with its iron railing, and the lantern with its glazing, dark dome and gilded ball;
# around it the rocky plateau of the reef with its weed, a sandbank, the surf breaking on the rocks,
# the Atlantic, and a visitors' boat drawn up on the sand.
# Run: blender -b --factory-startup -P cordouan.py -- cordouan-1024.png 1024 cordouan.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1611)
S = 0.0235
TURN = math.radians(-12.0)
R_EDGE = PLINTH_R - 0.05

M['sea'] = material('gironde', '#2d6f8f', 0.1, vary='#3a809f', vary_scale=3, bump=0.05, bump_scale=40, coat=0.7)
M['shallows'] = material('shallows', '#4e98a6', 0.1, vary='#5aa8b0', vary_scale=4, bump=0.04, bump_scale=60, coat=0.7)
M['foam'] = material('cordouanFoam', '#eef6f6', 0.6, vary='#dcebec', vary_scale=40)
M['reef'] = cavity(masonry('cordouanReef', '#776b5c', '#4f463c', scale=1.0 / (1.6 * S), rough=0.92, vary='#857868'), 0.03, 0.4)
M['weed'] = material('reefWeed', '#5a5a32', 0.9, vary='#4a4c2a', vary_scale=8, bump=0.3, bump_scale=300)
M['sand'] = material('cordouanSand', '#ddc999', 0.95, vary='#d2bd8b', vary_scale=10, bump=0.2, bump_scale=500)
M['lime'] = cavity(ashlar('cordouanStone', '#ebe4d2', '#cfc6b0', '#e2dac6', 1.1, 0.5, S, rough=0.8), 0.02, 0.5)
M['limeTrim'] = cavity(material('cordouanTrim', '#f4efe2', 0.7, vary='#e8e1d0', vary_scale=20), 0.015, 0.55)
M['wallStone'] = cavity(ashlar('circleStone', '#cfc5ae', '#aca38c', '#c4b9a0', 1.3, 0.6, S, rough=0.85), 0.02, 0.45)
M['court'] = masonry('cordouanCourt', '#c9c0ab', '#a69d88', scale=1.0 / (0.8 * S), rough=0.85, vary='#bdb39d')
M['lanternMetal'] = material('lanternMetal', '#2e3d3c', 0.4, vary='#263332', vary_scale=40, metallic=0.6)
M['lanternGlass'] = material('lanternGlass', '#8fb3bd', 0.08, vary='#a7c6cc', vary_scale=10, coat=0.9)
M['lamp'] = material('lamp', '#ffd36a', 0.3, sss=0.4)
M['hull'] = material('boatHull', '#e9ecee', 0.4)
M['hullBand'] = material('boatBand', '#2a5a8a', 0.4)
bpy.data.objects['turf'].data.materials[0] = M['sea']


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def ring_lathe(name, mat, prof, z0, segs=64, smooth=True):
    return lathe(name, mat, [(r * S, z * S) for r, z in prof], P(0.0, 0.0, z0), segs=segs, smooth=smooth)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the reef, the sandbank, the shallows and the surf
REEF = []
for k in range(72):
    a = 2 * math.pi * k / 72
    r = 44.0 + 6.0 * math.sin(3 * a + 0.4) + 3.5 * math.sin(7 * a + 1.3) + rng.uniform(-1.5, 1.5)
    REEF.append((r * math.cos(a), 6.0 + r * math.sin(a) * 0.9))
slab('shallows', M['shallows'], [(x * 1.18 * S, y * 1.15 * S) for x, y in REEF], G - 0.002, G + 0.05 * S, margin=0.004)
slab('reef', M['reef'], [(x * S, y * S) for x, y in REEF], G - 0.002, G + 0.9 * S, margin=0.006)
WEED = []
for k in range(160):
    a, r = rng.uniform(0, 2 * math.pi), rng.uniform(24.0, 48.0)
    x, y = r * math.cos(a), 6.0 + r * math.sin(a) * 0.9
    if math.hypot(x, y) * S > R_EDGE - 0.05:
        continue
    WEED.append(((x * S, y * S, G + 0.85 * S), rng.uniform(1.4, 3.0) * S, 0.18))
blob_cloud('weed', M['weed'], WEED, subdivisions=2)
ROCK = []
for k in range(70):
    a, r = rng.uniform(0, 2 * math.pi), rng.uniform(26.0, 46.0)
    x, y = r * math.cos(a), 6.0 + r * math.sin(a) * 0.9
    if math.hypot(x, y) * S > R_EDGE - 0.05:
        continue
    ROCK.append(((x * S, y * S, G + 1.0 * S), rng.uniform(0.8, 1.8) * S, 0.6))
blob_cloud('rocks', M['reef'], ROCK, subdivisions=1)
SAND = [(x, y) for x, y in ((-30.0, -24.0), (-12.0, -34.0), (6.0, -38.0), (20.0, -34.0), (26.0, -26.0), (10.0, -27.0), (-8.0, -27.0), (-24.0, -21.0))]
slab('sandbank', M['sand'], [(x * S, y * S) for x, y in SAND], G + 0.85 * S, G + 1.2 * S, bevel=0.4 * S, margin=0.06)
FOAM = []
for k in range(140):                                     # the surf on the reef's edge
    a = 2 * math.pi * k / 140 + rng.uniform(-0.02, 0.02)
    j = int(a / (2 * math.pi) * 72) % 72
    x, y = REEF[j]
    d = math.hypot(x, y - 6.0)
    ux, uy = x / d, (y - 6.0) / d
    off = rng.uniform(0.4, 2.8)
    px, py = x + ux * off, y + uy * off
    if math.hypot(px, py) * S > PLINTH_R - 0.06:
        continue
    FOAM.append(((px * S, py * S, G + 0.25 * S), rng.uniform(0.7, 1.5) * S, 0.25))
blob_cloud('surf', M['foam'], FOAM, subdivisions=2)

# ------------------------------------------------------------------ the circle: the keepers' lodgings in a ring, their sea wall battered, the parapet over
RO, RI = 20.5, 16.6
ZC = 1.6                       # the courtyard
ring_lathe('circleWall', M['wallStone'], [(RO + 1.6, 0.6), (RO + 0.1, 8.4), (RO + 0.5, 8.6), (RO + 0.5, 9.3), (RO + 0.2, 9.3), (RO + 0.2, 10.4), (RO - 0.4, 10.4),
                                           (RO - 0.4, 9.3), (RI, 9.3), (RI, 0.6)], 0.0, segs=96, smooth=False)
annulus('circleBase', M['wallStone'], (RO + 1.9) * S, (RO + 1.2) * S, G + 0.6 * S, G + 1.2 * S, segs=96)
slab('courtyard', M['court'], [(RI * math.cos(2 * math.pi * k / 64) * S, RI * math.sin(2 * math.pi * k / 64) * S) for k in range(64)], G + 0.6 * S, G + ZC * S, margin=0.0)
CW = []
for k in range(20):                                       # the lodgings' windows, looking out to sea
    a = 2 * math.pi * (k + 0.5) / 20
    for z0, h in ((3.4, 1.8), (6.4, 1.4)):
        r_at = RO + 1.6 - (1.5 * (z0 + h / 2 - 0.6) / 7.8) + 0.05
        c = P(r_at * math.cos(a), r_at * math.sin(a), 0)
        CW.append((c.x, c.y, G + z0 * S, 1.2 * S, h * S, (math.cos(a), math.sin(a)), 'rect'))
glazed('circleWindows', CW, M['limeTrim'], glass=M['shadow'], depth=0.25 * S, bars=True)
IW = []                                                   # the inner face's doors and windows
for k in range(20):
    a = 2 * math.pi * (k + 0.5) / 20
    c = P((RI - 0.02) * math.cos(a), (RI - 0.02) * math.sin(a), 0)
    IW.append((c.x, c.y, G + (ZC + (0.0 if k % 3 == 0 else 1.2)) * S, 1.1 * S, (2.2 if k % 3 == 0 else 1.4) * S, (-math.cos(a), -math.sin(a)), 'rect'))
glazed('circleInnerWindows', IW, M['limeTrim'], glass=M['door'], depth=0.2 * S, bars=False)
c = P(0.0, -(RO + 0.4), 0)                               # the sea gate
glazed('seaGate', [(c.x, c.y, G + 1.2 * S, 2.6 * S, 3.6 * S, (0, -1), 'round')], M['limeTrim'], glass=M['door'], depth=0.4 * S, bars=False)

# ------------------------------------------------------------------ the tower: the Renaissance storeys
Z1 = ZC                        # the ground floor
R1, H1 = 8.6, 9.4
ring_lathe('groundFloor', M['lime'], [(R1 + 0.6, 0.0), (R1 + 0.6, 1.0), (R1, 1.2), (R1, H1)], Z1, segs=64, smooth=False)
PIL = bmesh.new()


def pilasters(r, z0, h, n, w=0.9, d=0.5, pair=0.0, phase=0.0):
    for i in range(n):
        a = 2 * math.pi * i / n + phase
        for dp in ((-pair, pair) if pair else (0.0,)):
            aa = a + dp / r
            cube(PIL, (r + d / 2) * math.cos(aa), (r + d / 2) * math.sin(aa), z0 + h / 2, d, w, h, rot=aa)


def balustrade(name, r, z, n=72, h=1.1):
    bm = bmesh.new()
    for i in range(n):
        a = 2 * math.pi * i / n
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.16 * S, radius2=0.11 * S, depth=h * 0.8 * S,
                              matrix=Matrix.Translation(P(r * math.cos(a), r * math.sin(a), z + h * 0.45)))
    finish(name, bm, M['limeTrim'], smooth_all=True)
    annulus(name + 'Rail', M['limeTrim'], (r + 0.25) * S, (r - 0.25) * S, G + (z + h * 0.85) * S, G + (z + h) * S, segs=64)
    annulus(name + 'Plinth', M['limeTrim'], (r + 0.25) * S, (r - 0.25) * S, G + z * S, G + (z + 0.12) * S, segs=64)


pilasters(R1, Z1 + 1.2, H1 - 1.2, 12, w=1.0, d=0.5)
W1 = []
for i in range(12):
    a = 2 * math.pi * (i + 0.5) / 12
    if abs(math.sin(a) + 1.0) < 0.05:
        continue
    c = P((R1 + 0.02) * math.cos(a), (R1 + 0.02) * math.sin(a), 0)
    W1.append((c.x, c.y, G + (Z1 + 3.6) * S, 1.4 * S, 3.0 * S, (math.cos(a), math.sin(a)), 'round'))
# the portal facing the sea: columns either side, the entablature and pediment over the door
c = P(0.0, -(R1 + 0.02), 0)
glazed('portalDoor', [(c.x, c.y, G + (Z1 + 1.2) * S, 2.6 * S, 4.6 * S, (0, -1), 'round')], M['limeTrim'], glass=M['door'], depth=0.4 * S, bars=False)
for dx in (-2.6, -1.8, 1.8, 2.6):
    column(f'portalCol{dx}', M['limeTrim'], *P(dx, -(R1 + 0.9), 0).xy, G + (Z1 + 1.2) * S, 5.6 * S, 0.32 * S, segs=12)
box('portalEntablature', M['limeTrim'], P(0.0, -(R1 + 0.7), Z1 + 7.2), (6.4 * S, 1.6 * S, 0.8 * S), bevel=0)
bm = bmesh.new()
prof = [(-3.4, Z1 + 7.6), (3.4, Z1 + 7.6), (0.0, Z1 + 9.0)]
add_prism(bm, [bm.verts.new(P(x, -(R1 + 1.5), z)) for x, z in prof], [bm.verts.new(P(x, -(R1 - 0.5), z)) for x, z in prof])
finish('portalPediment', bm, M['limeTrim'], smooth_sides=False)
G1 = Z1 + H1                   # the first gallery
ring_lathe('gallery1', M['limeTrim'], [(R1 - 0.2, -0.9), (R1 + 0.8, -0.5), (R1 + 1.4, 0.0), (R1 + 1.4, 0.4), (R1 - 0.2, 0.4)], G1, segs=64, smooth=False)
balustrade('balustrade1', R1 + 1.05, G1 + 0.4)

Z2 = G1 + 0.4                  # the King's apartment
R2, H2 = 7.1, 8.6
ring_lathe('kingsFloor', M['lime'], [(R2, 0.0), (R2, H2)], Z2, segs=64, smooth=False)
pilasters(R2, Z2, H2 - 0.6, 8, w=0.7, d=0.45, pair=0.75, phase=math.pi / 8)
W2 = []
CORN = bmesh.new()
for i in range(8):
    a = 2 * math.pi * i / 8
    c = P((R2 + 0.02) * math.cos(a), (R2 + 0.02) * math.sin(a), 0)
    W2.append((c.x, c.y, G + (Z2 + 1.6) * S, 1.5 * S, 3.4 * S, (math.cos(a), math.sin(a)), 'rect'))
    cube(CORN, (R2 + 0.35) * math.cos(a), (R2 + 0.35) * math.sin(a), Z2 + 5.4, 0.7, 2.4, 0.35, rot=a)
    bmp = bmesh.new()                                     # the little pediment over the window
    prof = [(-1.25, 0.0), (1.25, 0.0), (0.0, 0.9)]
    m = Matrix.Translation(P((R2 + 0.3) * math.cos(a), (R2 + 0.3) * math.sin(a), Z2 + 5.55)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z')
    front = [bmp.verts.new(m @ Vector((u * S, -0.3 * S, v * S))) for u, v in prof]
    back = [bmp.verts.new(m @ Vector((u * S, 0.3 * S, v * S))) for u, v in prof]
    add_prism(bmp, front, back)
    finish(f'windowPediment{i}', bmp, M['limeTrim'], smooth_sides=False)
finish('windowCornices', CORN, M['limeTrim'], smooth_sides=False)
G2 = Z2 + H2
ring_lathe('gallery2', M['limeTrim'], [(R2 - 0.2, -0.8), (R2 + 0.7, -0.4), (R2 + 1.2, 0.0), (R2 + 1.2, 0.35), (R2 - 0.2, 0.35)], G2, segs=64, smooth=False)
balustrade('balustrade2', R2 + 0.9, G2 + 0.35, n=60)

Z3 = G2 + 0.35                 # the chapel storey
R3, H3 = 5.9, 7.2
ring_lathe('chapelFloor', M['lime'], [(R3, 0.0), (R3, H3), (R3 + 0.6, H3 + 0.3), (R3 + 0.6, H3 + 0.9), (R3 - 0.1, H3 + 1.1)], Z3, segs=64, smooth=False)
pilasters(R3, Z3, H3, 16, w=0.55, d=0.4)
W3 = []
for i in range(8):
    a = 2 * math.pi * (i + 0.5) / 8
    c = P((R3 + 0.02) * math.cos(a), (R3 + 0.02) * math.sin(a), 0)
    W3.append((c.x, c.y, G + (Z3 + 1.6) * S, 1.3 * S, 3.6 * S, (math.cos(a), math.sin(a)), 'round'))
finish('pilasters', PIL, M['limeTrim'], smooth_sides=False)

# ------------------------------------------------------------------ Teulère's tapering tower, the watch gallery and the lantern
Z4 = Z3 + H3 + 1.1
H4 = 27.0
RB, RT = 5.0, 3.3
ring_lathe('upperTower', M['lime'], [(RB, 0.0), (RB - (RB - RT) * 0.5, H4 * 0.5), (RT, H4)], Z4, segs=64, smooth=True)
for k in range(1, 5):                                     # string courses
    t = k / 5
    r = RB - (RB - RT) * t
    annulus(f'stringCourse{k}', M['limeTrim'], (r + 0.25) * S, (r - 0.4) * S, G + (Z4 + H4 * t - 0.2) * S, G + (Z4 + H4 * t + 0.2) * S, segs=64)
W4 = []
for k in range(5):
    t = (k + 0.5) / 5
    r = RB - (RB - RT) * t
    for a in (-math.pi / 2 + (k % 2) * 0.5, math.pi / 2 + 0.4, math.pi + 0.2 * k):
        c = P((r + 0.02) * math.cos(a), (r + 0.02) * math.sin(a), 0)
        W4.append((c.x, c.y, G + (Z4 + H4 * t - 1.0) * S, 0.8 * S, 1.6 * S, (math.cos(a), math.sin(a)), 'rect'))
glazed('towerWindows', W1 + W2 + W3 + W4, M['limeTrim'], glass=M['shadow'], depth=0.25 * S, bars=True)
G4 = Z4 + H4
ring_lathe('watchGallery', M['limeTrim'], [(RT - 0.2, -1.2), (RT + 0.6, -0.6), (RT + 1.3, 0.0), (RT + 1.3, 0.45), (RT - 0.2, 0.45)], G4, segs=48, smooth=False)
RAIL = bmesh.new()
for i in range(40):
    a = 2 * math.pi * i / 40
    bmesh.ops.create_cone(RAIL, cap_ends=True, segments=6, radius1=0.07 * S, radius2=0.07 * S, depth=1.1 * S, matrix=Matrix.Translation(P((RT + 1.1) * math.cos(a), (RT + 1.1) * math.sin(a), G4 + 1.0)))
finish('watchRailPosts', RAIL, M['lanternMetal'], smooth_all=True)
annulus('watchRail', M['lanternMetal'], (RT + 1.18) * S, (RT + 1.02) * S, G + (G4 + 1.5) * S, G + (G4 + 1.62) * S, segs=48)
ZL = G4 + 0.45
cylinder('lanternBase', M['lime'], 2.6 * S, 1.2 * S, P(0.0, 0.0, ZL), segs=16)
cylinder('lanternGlass', M['lanternGlass'], 2.3 * S, 4.2 * S, P(0.0, 0.0, ZL + 1.2), segs=16)
lathe('lamp', M['lamp'], [(r * S, z * S) for r, z in ((0.0, 0.0), (0.9, 0.4), (1.1, 1.4), (0.9, 2.4), (0.0, 2.8))], P(0.0, 0.0, ZL + 1.9), segs=16, smooth=True)
AST = bmesh.new()
for i in range(16):                                       # the glazing bars
    a = 2 * math.pi * (i + 0.5) / 16
    cube(AST, 2.32 * math.cos(a), 2.32 * math.sin(a), ZL + 3.3, 0.14, 0.14, 4.2, rot=a)
finish('lanternBars', AST, M['lanternMetal'], smooth_sides=False)
annulus('lanternBand', M['lanternMetal'], 2.36 * S, 2.2 * S, G + (ZL + 2.75) * S, G + (ZL + 2.9) * S, segs=16)
lathe('lanternDome', M['lanternMetal'], [(r * S, z * S) for r, z in ((2.7, 0.0), (2.6, 0.4), (2.0, 1.3), (1.0, 2.0), (0.4, 2.3), (0.0, 2.35))], P(0.0, 0.0, ZL + 5.4), segs=32, smooth=True)
lathe('lanternBall', M['gold'], [(r * S, z * S) for r, z in ((0.0, 0.0), (0.45, 0.2), (0.55, 0.6), (0.45, 1.0), (0.0, 1.2))], P(0.0, 0.0, ZL + 7.7), segs=16, smooth=True)
cylinder('lightningRod', M['lanternMetal'], 0.06 * S, 2.4 * S, P(0.0, 0.0, ZL + 8.9), segs=6)

# ------------------------------------------------------------------ a visitors' boat drawn up on the sand, and visitors on the reef and in the courtyard
def boat(name, x, y, heading, L):
    parts = []
    bm = bmesh.new()
    hull = [(-L / 2, 0.0), (-L * 0.42, -1.0), (L * 0.3, -1.0), (L / 2, 0.0), (L * 0.3, 1.0), (-L * 0.42, 1.0)]
    add_prism(bm, [bm.verts.new(Vector((u * S, v * L * 0.12 * S, -0.3 * S))) for u, v in hull], [bm.verts.new(Vector((u * S, v * L * 0.16 * S, 1.2 * S))) for u, v in hull])
    parts.append(finish(name + 'Hull', bm, M['hull'], smooth_sides=False))
    parts.append(box(name + 'Band', M['hullBand'], (0, 0, 0.9 * S), (L * 0.82 * S, L * 0.33 * S, 0.3 * S), bevel=0))
    parts.append(box(name + 'Cabin', M['hull'], (-L * 0.08 * S, 0, 2.0 * S), (L * 0.35 * S, L * 0.2 * S, 1.6 * S), bevel=0.002))
    parts.append(box(name + 'CabinGlass', M['glass'], (-L * 0.08 * S, 0, 2.3 * S), (L * 0.36 * S, L * 0.21 * S, 0.5 * S), bevel=0))
    for ob in parts:
        ob.matrix_world = Matrix.Translation(P(x, y, 1.1)) @ Matrix.Rotation(heading, 4, 'Z') @ ob.matrix_world


boat('boat', -16.0, -31.0, math.radians(20), 11.0)
for k, (x, y, z) in enumerate(((-6.0, -29.0, 1.2), (-4.0, -26.5, 1.2), (2.0, -30.0, 1.2), (-10.0, -25.0, 1.2), (12.0, -24.0, 0.9), (4.0, -23.0, 0.9),
                               (-11.0, -6.0, ZC), (10.0, -9.0, ZC), (12.0, 4.0, ZC), (0.0, -(RO - 1.4), 9.3), (-6.0, -(RO - 1.6), 9.3))):
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.55)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('cordouan')

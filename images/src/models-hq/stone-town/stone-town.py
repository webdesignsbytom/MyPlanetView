# Stone Town of Zanzibar in the high-quality look (hq.py), laid out in metres and seen from the sea: the
# House of Wonders (Beit al-Ajaib), the Sultan's great white palace of 1883, its four storeys wrapped all
# round in deep balconies on slender iron pillars with white railings, the tall green doors behind them,
# the great carved door at the front between two old bronze cannon, and the square clock tower over the
# front; the Forodhani Gardens before it on the seafront, with palms, lawns and the evening food stalls;
# the Old Fort to the right, its coral-stone walls and round towers under stepped Omani battlements; the
# Palace Museum to the left, white under its crenellations, with its green-shuttered verandahs; behind,
# the lanes of coral-stone houses, whitewashed and weathered, with carved doors, coloured shutters and
# wooden balconies, some under rusty iron roofs; the turquoise sea in front, with dhows under their
# lateen sails, and people on the promenade.
# Run: blender -b --factory-startup -P stone-town.py -- stone-town-1024.png 1024 stone-town.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1883)
S = 0.024
TURN = math.radians(-20.0)
LAND = 2.6                 # the town above the sea
GL = G + LAND * S
R_EDGE = PLINTH_R - 0.05

M['sea'] = material('zanzibarSea', '#2a9fb0', 0.08, vary='#3ab2c0', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['foam'] = material('znFoam', '#eef6f4', 0.6, vary='#dcecea', vary_scale=40)
M['limewash'] = cavity(material('limewash', '#efebe1', 0.8, vary='#dcd5c6', vary_scale=9, bump=0.08, bump_scale=300), 0.015, 0.5)
M['seawall'] = cavity(ashlar('znSeawall', '#b5aa96', '#8e846f', '#a99d88', 1.2, 0.6, S, rough=0.88), 0.02, 0.45)
M['street'] = masonry('znStreet', '#cbbfa6', '#a89c84', scale=1.0 / (1.0 * S), rough=0.9, vary='#c0b39a')
M['fortStone'] = cavity(masonry('coralRag', '#b08f6c', '#8c6f53', scale=1.0 / (0.9 * S), rough=0.92, vary='#a2805f'), 0.025, 0.42)
M['fortGround'] = material('fortGround', '#c4a87e', 0.95, vary='#b69970', vary_scale=10, bump=0.15, bump_scale=400)
M['column'] = material('hwColumn', '#7d8783', 0.45, vary='#6f7975', vary_scale=40, metallic=0.4)
M['rail'] = material('hwRail', '#f6f4ee', 0.5)
M['doorGreen'] = material('hwDoorGreen', '#3d6e60', 0.55, vary='#356154', vary_scale=40)
M['carved'] = material('znCarved', '#4a2d1d', 0.6, vary='#3d2517', vary_scale=60, bump=0.3, bump_scale=600)
M['brass'] = material('znBrass', '#d4a64a', 0.3, metallic=0.9)
M['bronze'] = material('cannonBronze', '#5b4a32', 0.4, vary='#4c3d29', vary_scale=30, metallic=0.8)
M['rust'] = cavity(banded(material('znRust', '#8e6248', 0.75, vary='#76675a', vary_scale=18, bump=0.1, bump_scale=200), 'X', 1.0 / (0.25 * S), strength=0.45), 0.015, 0.55)
M['palmTrunk'] = banded(material('znPalmTrunk', '#8a6a48', 0.85, vary='#76593b', vary_scale=20), 'Z', 1.0 / (0.35 * S), strength=0.3)
M['frond'] = material('znFrond', '#4f9637', 0.8, vary='#62a744', vary_scale=20)
M['sail'] = material('dhowSail', '#efe4c8', 0.8, vary='#e2d4b2', vary_scale=10)
M['dhow'] = material('dhowHull', '#7c5133', 0.7, vary='#6a432a', vary_scale=40, bump=0.2, bump_scale=400)
M['roofDeck'] = material('hwRoofDeck', '#d6d0c3', 0.85, vary='#c9c2b3', vary_scale=6, bump=0.1, bump_scale=300)
M['clockFace'] = material('clockFace', '#f8f6ee', 0.4)
M['canopy'] = material('stallCanopy', '#f3efe6', 0.7)
M['balcony'] = material('znBalcony', '#5e3b26', 0.65, vary='#4f3120', vary_scale=40)
HOUSE = [cavity(material(f'znHouse{k}', c, 0.85, vary=v, vary_scale=8, bump=0.1, bump_scale=300), 0.015, 0.5)
         for k, (c, v) in enumerate((('#ece6d8', '#d5cbb7'), ('#e6d6b6', '#cfbd99'), ('#ddc7a3', '#c6ae88'), ('#d3cdc1', '#bdb5a6'), ('#efe3cf', '#d9c9ae'), ('#e4d9c9', '#c9bba4')))]
SHUTTER = [material('shutterBlue', '#2f7090', 0.6), material('shutterGreen', '#3e7d58', 0.6), material('shutterTeal', '#2f8a86', 0.6), material('shutterBrown', '#5e3b26', 0.6)]
bpy.data.objects['turf'].data.materials[0] = M['sea']


def P(x, y, z):
    return Vector((x * S, y * S, GL + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def fits(x0, x1, y0, y1, margin=0.0):
    return max(math.hypot(xx, yy) for xx in (x0, x1) for yy in (y0, y1)) * S < R_EDGE - margin


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the town's ground above the sea, its sea wall and the promenade
SHORE = -42.0
slab('land', M['street'], [(-3.0, SHORE * S), (3.0, SHORE * S), (3.0, 3.0), (-3.0, 3.0)], G - 0.01, GL, margin=0.0015)
slab('seawallFace', M['seawall'], [(-3.0, (SHORE - 0.5) * S), (3.0, (SHORE - 0.5) * S), (3.0, (SHORE + 0.3) * S), (-3.0, (SHORE + 0.3) * S)], G - 0.01, GL + 0.6 * S, margin=0.0015)
slab('promenade', M['seawall'], [(-3.0, (SHORE + 0.3) * S), (3.0, (SHORE + 0.3) * S), (3.0, (SHORE + 6.0) * S), (-3.0, (SHORE + 6.0) * S)], GL - 0.001, GL + 0.15 * S, margin=0.0015)
FOAM = []
for k in range(70):                                       # the swell lapping at the sea wall
    x = rng.uniform(-80.0, 80.0)
    y = SHORE - 1.0 - rng.uniform(0.0, 2.5)
    if math.hypot(x, y) * S < PLINTH_R - 0.06:
        FOAM.append(((x * S, y * S, G + 0.1 * S), rng.uniform(0.6, 1.3) * S, 0.12))
blob_cloud('foam', M['foam'], FOAM, subdivisions=1)

# ------------------------------------------------------------------ the Forodhani Gardens: lawns either side of the walk up to the palace
GY0, GY1 = SHORE + 6.0, -20.0
for sx in (-1, 1):
    xa, xb = sorted((sx * 4.5, sx * 24.0))
    slab(f'lawn{sx}', M['lawn'], [(xa * S, GY0 * S), (xb * S, GY0 * S), (xb * S, GY1 * S), (xa * S, GY1 * S)], GL - 0.001, GL + 0.2 * S, bevel=0.3 * S)


def palm(name, x, y, h=10.0, lean=(0.0, 0.0)):
    top = P(x + lean[0], y + lean[1], h)
    mid = P(x + lean[0] * 0.35, y + lean[1] * 0.35, h * 0.5)
    tube(name, M['palmTrunk'], [P(x, y, 0.0), mid, top], 0.32 * S)
    for f in range(9):
        b = 2 * math.pi * f / 9 + x * 0.7
        tube(f'{name}Frond{f}', M['frond'], [top, P(x + lean[0] + 2.4 * math.cos(b), y + lean[1] + 2.4 * math.sin(b), h + 0.9),
                                             P(x + lean[0] + 4.6 * math.cos(b), y + lean[1] + 4.6 * math.sin(b), h - 1.1)], 0.34 * S)
    lathe(name + 'Crown', M['palmTrunk'], [(0.5 * S, 0.0), (0.55 * S, 0.5 * S), (0.0, 0.9 * S)], top - Vector((0, 0, 0.4 * S)), segs=8, smooth=True)


PALMS = [(-22.0, -39.0, 11.5), (-14.0, -31.0, 9.5), (-20.0, -24.0, 12.5), (-8.0, -38.5, 10.5), (9.0, -35.0, 12.0), (15.0, -27.0, 10.0), (22.0, -38.5, 11.0),
         (21.0, -22.5, 9.0), (-31.0, -39.0, 10.0), (31.0, -38.5, 12.0), (-40.0, -38.0, 11.0), (-28.0, -30.0, 9.5), (-36.0, -31.0, 11.0)]
for k, (x, y, h) in enumerate(PALMS):
    if math.hypot(x, y) * S < R_EDGE - 0.1:
        palm(f'palm{k}', x, y, h, lean=(rng.uniform(-1.2, 1.2), rng.uniform(-1.0, 0.6)))
STALL = bmesh.new()                                        # the evening food stalls along the promenade
for k, x in enumerate((-36.0, -30.0, -24.0, -16.0, 16.0, 26.0, 34.0)):
    y = SHORE + 3.6
    cube(STALL, x, y, 0.85, 2.6, 1.4, 0.1)
    for dx in (-1.1, 1.1):
        for dy in (-0.55, 0.55):
            cube(STALL, x + dx, y + dy, 1.2, 0.1, 0.1, 2.4)
finish('stallFrames', STALL, M['trunk'], smooth_sides=False)
CAN = bmesh.new()
for k, x in enumerate((-36.0, -30.0, -24.0, -16.0, 16.0, 26.0, 34.0)):
    y = SHORE + 3.6
    pts = [(x - 1.6, y - 1.0, 2.3), (x + 1.6, y - 1.0, 2.3), (x + 1.6, y + 1.0, 2.3), (x - 1.6, y + 1.0, 2.3)]
    v = [CAN.verts.new(P(*p)) for p in pts]
    t = CAN.verts.new(P(x, y, 3.1))
    for a in range(4):
        CAN.faces.new((v[a], v[(a + 1) % 4], t))
finish('stallCanopies', CAN, M['canopy'], smooth_sides=False)

# ------------------------------------------------------------------ the House of Wonders
CX0, CX1, CY0, CY1 = -15.0, 15.0, -12.0, 6.0             # the core
VD = 4.5                                                  # the balconies' depth
OX0, OX1, OY0, OY1 = CX0 - VD, CX1 + VD, CY0 - VD, CY1 + VD
LEVELS = (0.0, 6.5, 13.0, 19.5)
ROOF = 26.0
block('hwPlinth', M['seawall'], OX0 - 0.6, OX1 + 0.6, OY0 - 0.6, OY1 + 0.6, -0.2, 0.9)
block('hwSteps', M['seawall'], -7.0, 7.0, OY0 - 3.0, OY0 - 0.6, -0.2, 0.45)
block('hwCore', M['limewash'], CX0, CX1, CY0, CY1, 0.9, ROOF)
for z in LEVELS[1:]:
    block(f'hwFloor{z:.0f}', M['limewash'], OX0, OX1, OY0, OY1, z - 0.3, z + 0.3)
    block(f'hwFascia{z:.0f}', M['rail'], OX0 - 0.15, OX1 + 0.15, OY0 - 0.15, OY1 + 0.15, z - 0.75, z - 0.3)
block('hwRoof', M['roofDeck'], OX0, OX1, OY0, OY1, ROOF - 0.4, ROOF + 0.4)
for k, (x0, x1, y0, y1, h) in enumerate(((-12.0, -6.0, -2.0, 4.0, 3.0), (6.0, 12.0, -2.0, 4.0, 3.0), (-3.0, 3.0, 2.0, 8.0, 2.4))):   # stair houses on the roof
    block(f'hwRoofHouse{k}', M['limewash'], x0, x1, y0, y1, ROOF + 0.4, ROOF + 0.4 + h)
    block(f'hwRoofHouseCap{k}', M['rail'], x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, ROOF + 0.4 + h, ROOF + 0.8 + h)
block('hwCornice', M['rail'], OX0 - 0.3, OX1 + 0.3, OY0 - 0.3, OY1 + 0.3, ROOF - 0.9, ROOF - 0.4)
PIL = bmesh.new()                                         # the iron pillars, all round, the full height
def pillars(x0, y0, x1, y1, n):
    for i in range(n + 1):
        t = i / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        bmesh.ops.create_cone(PIL, cap_ends=True, segments=10, radius1=0.26 * S, radius2=0.22 * S, depth=(ROOF - 1.0) * S,
                              matrix=Matrix.Translation(P(x, y, 0.9 + (ROOF - 1.0) / 2 - 0.4)))
        for z in LEVELS[1:] + (ROOF,):
            bmesh.ops.create_cone(PIL, cap_ends=True, segments=10, radius1=0.6 * S, radius2=0.22 * S, depth=0.9 * S, matrix=Matrix.Translation(P(x, y, z - 1.2)))
pillars(OX0 + 0.3, OY0 + 0.3, OX1 - 0.3, OY0 + 0.3, 12)
pillars(OX0 + 0.3, OY1 - 0.3, OX1 - 0.3, OY1 - 0.3, 12)
pillars(OX0 + 0.3, OY0 + 0.3, OX0 + 0.3, OY1 - 0.3, 9)
pillars(OX1 - 0.3, OY0 + 0.3, OX1 - 0.3, OY1 - 0.3, 9)
finish('hwPillars', PIL, M['column'], smooth_all=True)
RAIL = bmesh.new()                                        # the white railings of every balcony and the roof
for z in LEVELS[1:] + (ROOF,):
    for (x0, y0, x1, y1) in ((OX0, OY0, OX1, OY0), (OX1, OY0, OX1, OY1), (OX1, OY1, OX0, OY1), (OX0, OY1, OX0, OY0)):
        L = math.hypot(x1 - x0, y1 - y0)
        n = int(L / 0.55)
        for i in range(n + 1):
            t = i / n
            cube(RAIL, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z + 0.9, 0.12, 0.12, 1.2)
        cube(RAIL, (x0 + x1) / 2, (y0 + y1) / 2, z + 1.55, abs(x1 - x0) + 0.3, abs(y1 - y0) + 0.3, 0.16)
        cube(RAIL, (x0 + x1) / 2, (y0 + y1) / 2, z + 0.42, abs(x1 - x0) + 0.2, abs(y1 - y0) + 0.2, 0.1)
finish('hwRailings', RAIL, M['rail'], smooth_sides=False)
DOORS = []                                                # the tall green doors behind the balconies, on every storey
for z0 in (1.3,) + tuple(z + 0.5 for z in LEVELS[1:]):
    for i in range(9):
        x = CX0 + 1.7 + (CX1 - CX0 - 3.4) * i / 8
        if z0 < 2.0 and abs(x) < 3.0:
            continue
        c = P(x, CY0 - 0.02, 0)
        DOORS.append((c.x, c.y, GL + z0 * S, 1.5 * S, 4.2 * S, (0, -1), 'round'))
    for i in range(5):
        y = CY0 + 1.8 + (CY1 - CY0 - 3.6) * i / 4
        for sx, xx in ((-1, CX0), (1, CX1)):
            c = P(xx + sx * 0.02, y, 0)
            DOORS.append((c.x, c.y, GL + z0 * S, 1.5 * S, 4.2 * S, (sx, 0), 'round'))
glazed('hwDoors', DOORS, M['rail'], glass=M['doorGreen'], depth=0.25 * S, bars=True)
c = P(0.0, CY0 - 0.05, 0)                                # the great carved door and its brass studs
box('hwGreatDoorFrame', M['carved'], (c.x, c.y, GL + 3.6 * S), (4.4 * S, 0.5 * S, 5.6 * S), bevel=0.001)
box('hwGreatDoor', M['carved'], (c.x, c.y - 0.2 * S, GL + 3.4 * S), (3.4 * S, 0.3 * S, 4.8 * S), bevel=0.0005)
STUD = bmesh.new()
for i in range(5):
    for j in range(7):
        bmesh.ops.create_icosphere(STUD, subdivisions=1, radius=0.12 * S, matrix=Matrix.Translation(P(-1.3 + 0.65 * i, CY0 - 0.45, 1.4 + 0.65 * j)))
finish('hwStuds', STUD, M['brass'], smooth_all=True)
for sx in (-1, 1):                                        # the two old bronze cannon at the door
    x = sx * 5.2
    lathe(f'cannon{sx}', M['bronze'], [(0.0, 0.0), (0.42 * S, 0.0), (0.38 * S, 1.0 * S), (0.3 * S, 2.6 * S), (0.34 * S, 2.8 * S), (0.0, 2.8 * S)],
          P(x, OY0 + 1.6, 1.6), segs=16, smooth=True, matrix=Matrix.Translation(P(x, OY0 + 1.6, 1.6)) @ Matrix.Rotation(math.radians(80), 4, 'X') @ Matrix.Translation(-P(x, OY0 + 1.6, 1.6)))
    block(f'cannonCarriage{sx}', M['carved'], x - 0.7, x + 0.7, OY0 + 0.6, OY0 + 3.2, 0.9, 1.5)
    for dy in (0.9, 2.8):
        box(f'cannonWheel{sx}{dy}', M['carved'], P(x, OY0 + dy, 1.45), (1.7 * S, 0.4 * S, 1.1 * S), bevel=0.003)
# the clock tower over the front
TX, TY, TW = 0.0, CY0 + 3.6, 7.2
block('clockTower', M['limewash'], TX - TW / 2, TX + TW / 2, TY - TW / 2, TY + TW / 2, ROOF, ROOF + 12.5)
block('clockBand', M['rail'], TX - TW / 2 - 0.3, TX + TW / 2 + 0.3, TY - TW / 2 - 0.3, TY + TW / 2 + 0.3, ROOF + 6.6, ROOF + 7.1)
block('clockCornice', M['rail'], TX - TW / 2 - 0.5, TX + TW / 2 + 0.5, TY - TW / 2 - 0.5, TY + TW / 2 + 0.5, ROOF + 12.5, ROOF + 13.2)
TOW = []
for (nx, ny) in ((0, -1), (-1, 0), (1, 0)):
    c = P(TX + nx * (TW / 2 + 0.02), TY + ny * (TW / 2 + 0.02), 0)
    TOW.append((c.x, c.y, GL + (ROOF + 1.4) * S, 1.4 * S, 4.0 * S, (nx, ny), 'round'))
glazed('clockTowerWindows', TOW, M['rail'], glass=M['doorGreen'], depth=0.2 * S, bars=True)
for k, (nx, ny) in enumerate(((0, -1), (-1, 0), (1, 0), (0, 1))):     # the clock faces
    m = Matrix.Translation(P(TX + nx * (TW / 2), TY + ny * (TW / 2), ROOF + 9.8)) @ Vector((nx, ny, 0.0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    cylinder(f'clockRim{k}', M['shadow'], 2.3 * S, 0.14 * S, (0, 0, 0), segs=32, matrix=m)
    cylinder(f'clockFace{k}', M['clockFace'], 2.0 * S, 0.22 * S, (0, 0, 0), segs=32, matrix=m)
    box_m(f'clockHour{k}', M['shadow'], m @ Matrix.Translation((0.5 * S, 0, 0.24 * S)), (1.0 * S, 0.18 * S, 0.06 * S))
    box_m(f'clockMinute{k}', M['shadow'], m @ Matrix.Translation((0, 0.75 * S, 0.24 * S)), (0.14 * S, 1.5 * S, 0.06 * S))
TRAIL = bmesh.new()
for (x0, y0, x1, y1) in ((TX - TW / 2, TY - TW / 2, TX + TW / 2, TY - TW / 2), (TX + TW / 2, TY - TW / 2, TX + TW / 2, TY + TW / 2), (TX + TW / 2, TY + TW / 2, TX - TW / 2, TY + TW / 2), (TX - TW / 2, TY + TW / 2, TX - TW / 2, TY - TW / 2)):
    for i in range(10):
        t = i / 9
        cube(TRAIL, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, ROOF + 13.9, 0.2, 0.2, 1.4)
    cube(TRAIL, (x0 + x1) / 2, (y0 + y1) / 2, ROOF + 14.7, abs(x1 - x0) + 0.4, abs(y1 - y0) + 0.4, 0.22)
finish('clockTowerRail', TRAIL, M['rail'], smooth_sides=False)
cylinder('flagpole', M['steel'], 0.1 * S, 6.0 * S, P(TX, TY, ROOF + 13.2), segs=8)

# ------------------------------------------------------------------ the Old Fort to the right: coral-stone walls, round towers, stepped battlements
FX, FY, FB = 28.0, -30.0, -2.0
RR = R_EDGE / S - 3.0
fort_far = math.sqrt(max(0.0, RR ** 2 - FY ** 2))
back_far = math.sqrt(max(0.0, RR ** 2 - FB ** 2))
FW = 2.6
block('fortWallFront', M['fortStone'], FX, fort_far, FY - FW / 2, FY + FW / 2, -0.2, 9.0)
block('fortWallSide', M['fortStone'], FX - FW / 2, FX + FW / 2, FY, FB, -0.2, 9.0)
block('fortWallBack', M['fortStone'], FX, back_far, FB - FW / 2, FB + FW / 2, -0.2, 9.0)
slab('fortYard', M['fortGround'], [((FX + 1.3) * S, (FY + 1.3) * S), (3.0, (FY + 1.3) * S), (3.0, (FB - 1.3) * S), ((FX + 1.3) * S, (FB - 1.3) * S)], GL - 0.001, GL + 0.1 * S, margin=0.06)
MER = bmesh.new()
def merlons(x0, y0, x1, y1, z):
    L = math.hypot(x1 - x0, y1 - y0)
    n = int(L / 2.0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    for i in range(n):
        x, y = x0 + ux * (i * 2.0 + 1.0), y0 + uy * (i * 2.0 + 1.0)
        w = abs(ux) * 1.2 + abs(uy) * 0.7, abs(uy) * 1.2 + abs(ux) * 0.7
        cube(MER, x, y, z + 0.6, w[0], w[1], 1.2)
        cube(MER, x, y, z + 1.5, w[0] * 0.55, w[1] * 0.55, 0.7)
        cube(MER, x, y, z + 2.05, w[0] * 0.25, w[1] * 0.25, 0.45)
merlons(FX + 5.0, FY, fort_far - 1.0, FY, 9.0)
merlons(FX, FY + 5.0, FX, FB - 5.0, 9.0)
merlons(FX + 5.0, FB, back_far - 1.0, FB, 9.0)
for k, (tx, ty, r, h) in enumerate(((FX, FY, 5.6, 12.5), (FX, FB, 5.0, 11.5))):
    cylinder(f'fortTower{k}', M['fortStone'], r * S, (h + 0.2) * S, P(tx, ty, -0.2), segs=40, r2=(r - 0.5) * S)
    for i in range(14):
        a = 2 * math.pi * i / 14
        x, y = tx + (r - 0.9) * math.cos(a), ty + (r - 0.9) * math.sin(a)
        bmesh.ops.create_cube(MER, size=1.0, matrix=Matrix.Translation(P(x, y, h + 0.6)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.7 * S, 1.3 * S, 1.2 * S, 1)))
        bmesh.ops.create_cube(MER, size=1.0, matrix=Matrix.Translation(P(x, y, h + 1.5)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.45 * S, 0.7 * S, 0.7 * S, 1)))
    ARR = []
    for i in range(7):
        a = math.radians(140 + 22 * i)
        c = P(tx + (r - 0.15) * math.cos(a), ty + (r - 0.15) * math.sin(a), 0)
        ARR.append((c.x, c.y, GL + (h * 0.55) * S, 0.5 * S, 1.6 * S, (math.cos(a), math.sin(a)), 'rect'))
    glazed(f'fortLoops{k}', ARR, M['fortStone'], glass=M['shadow'], depth=0.2 * S, bars=False)
finish('fortMerlons', MER, M['fortStone'], smooth_sides=False)
c = P(FX - FW / 2 - 0.02, (FY + FB) / 2, 0)
glazed('fortGate', [(c.x, c.y, GL, 3.6 * S, 5.4 * S, (-1, 0), 'round')], M['seawall'], glass=M['carved'], depth=0.4 * S, bars=False)
AX, AY = 42.0, -21.0                                      # the open-air theatre in the fort's yard
AMP = bmesh.new()
for i in range(5):
    r0, r1, z = 4.0 + 1.6 * i, 5.6 + 1.6 * i, 0.5 + 0.5 * i
    n = 20
    ring_in = [(AX + r0 * math.cos(math.pi * j / n), AY + r0 * math.sin(math.pi * j / n)) for j in range(n + 1)]
    ring_out = [(AX + r1 * math.cos(math.pi * j / n), AY + r1 * math.sin(math.pi * j / n)) for j in range(n + 1)]
    for j in range(n):
        quad = [ring_in[j], ring_in[j + 1], ring_out[j + 1], ring_out[j]]
        quad = [q for q in quad if math.hypot(*q) * S < R_EDGE - 0.08]
        if len(quad) < 4:
            continue
        bot = [AMP.verts.new(P(x, y, 0.0)) for x, y in reversed(quad)]
        top = [AMP.verts.new(P(x, y, z)) for x, y in reversed(quad)]
        add_prism(AMP, bot, top)
finish('fortTheatre', AMP, M['seawall'], smooth_sides=False)
cylinder('fortStage', M['carved'], 3.6 * S, 0.7 * S, P(AX, AY, 0.0), segs=24)
for k, (x, y) in enumerate(((34.0, -24.0), (34.0, -9.0), (40.0, -6.5), (49.0, -8.0))):   # trees in the fort's yard
    if math.hypot(x, y) * S < R_EDGE - 0.12:
        tree(f'fortTree{k}', x * S, y * S, h=8.0 * S, r=3.2 * S, z=GL)

# ------------------------------------------------------------------ the Palace Museum to the left: white, crenellated, with green-shuttered verandahs
PX0, PX1, PY0, PY1 = -64.0, -30.0, -30.0, -6.0
pal_x0 = -math.sqrt(max(0.0, (R_EDGE / S - 3.0) ** 2 - PY0 ** 2))
PX0 = max(PX0, pal_x0)
block('palace', M['limewash'], PX0, PX1, PY0, PY1, -0.2, 16.0)
block('palaceBand1', M['rail'], PX0 - 0.2, PX1 + 0.2, PY0 - 0.2, PY1 + 0.2, 5.2, 5.6)
block('palaceBand2', M['rail'], PX0 - 0.2, PX1 + 0.2, PY0 - 0.2, PY1 + 0.2, 10.6, 11.0)
CREN = bmesh.new()
for i in range(int((PX1 - PX0) / 1.8)):
    x = PX0 + 0.9 + 1.8 * i
    cube(CREN, x, PY0 + 0.3, 16.6, 1.0, 0.6, 1.2)
    cube(CREN, x, PY0 + 0.3, 17.5, 0.5, 0.6, 0.6)
for i in range(int((PY1 - PY0) / 1.8)):
    for xx in (PX0 + 0.3, PX1 - 0.3):
        y = PY0 + 0.9 + 1.8 * i
        cube(CREN, xx, y, 16.6, 0.6, 1.0, 1.2)
        cube(CREN, xx, y, 17.5, 0.6, 0.5, 0.6)
finish('palaceCrenellations', CREN, M['limewash'], smooth_sides=False)
VER = bmesh.new()                                         # the wooden verandah across the upper floors' front
for i in range(int((PX1 - PX0 - 2.0) / 3.0) + 1):
    x = PX0 + 1.0 + 3.0 * i
    cube(VER, x, PY0 - 2.6, 8.0, 0.3, 0.3, 10.0)
for z in (5.6, 11.0):
    cube(VER, (PX0 + PX1) / 2, PY0 - 1.4, z, PX1 - PX0 - 1.0, 2.8, 0.3)
    cube(VER, (PX0 + PX1) / 2, PY0 - 2.65, z + 1.0, PX1 - PX0 - 1.0, 0.15, 0.15)
    for i in range(int((PX1 - PX0 - 1.0) / 0.6)):
        cube(VER, PX0 + 0.8 + 0.6 * i, PY0 - 2.65, z + 0.55, 0.08, 0.08, 0.9)
cube(VER, (PX0 + PX1) / 2, PY0 - 1.4, 13.2, PX1 - PX0 - 0.6, 3.0, 0.3)
finish('palaceVerandah', VER, SHUTTER[1], smooth_sides=False)
PW = []
for z0 in (1.0, 6.4, 11.8):
    for i in range(int((PX1 - PX0 - 2.0) / 3.0)):
        x = PX0 + 2.5 + 3.0 * i
        c = P(x, PY0 - 0.02, 0)
        PW.append((c.x, c.y, GL + z0 * S, 1.3 * S, 3.0 * S, (0, -1), 'rect'))
    for i in range(int((PY1 - PY0 - 2.0) / 3.0)):
        c = P(PX1 + 0.02, PY0 + 2.5 + 3.0 * i, 0)
        PW.append((c.x, c.y, GL + z0 * S, 1.3 * S, 3.0 * S, (1, 0), 'rect'))
glazed('palaceWindows', PW, SHUTTER[1], glass=M['shadow'], depth=0.2 * S, bars=True)

# ------------------------------------------------------------------ the coral-stone houses behind, in their lanes
TAKEN = [(OX0 - 3.0, OX1 + 3.0, OY0 - 4.0, OY1 + 3.0), (PX0 - 2.0, PX1 + 2.0, PY0 - 4.0, PY1 + 2.0), (FX - 3.0, 200.0, FY - 3.0, FB + 3.0), (-200.0, 200.0, -200.0, -18.0)]
SH = [[] for _ in SHUTTER]
CD, BAL, ROOFS = [], bmesh.new(), []
k = 0
for gx in range(-9, 9):
    for gy in range(-4, 9):
        x0 = gx * 11.0 + rng.uniform(-0.8, 0.8)
        y0 = gy * 10.5 + rng.uniform(-0.6, 0.6)
        x1 = x0 + rng.uniform(8.0, 9.4)
        y1 = y0 + rng.uniform(7.5, 8.8)
        if not fits(x0, x1, y0, y1, 0.03):
            continue
        if any(x0 < b and a < x1 and y0 < d and c < y1 for a, b, c, d in TAKEN):
            continue
        TAKEN.append((x0, x1, y0, y1))
        h = rng.choice((9.0, 10.5, 12.0, 13.5, 15.0))
        mat = HOUSE[rng.randrange(len(HOUSE))]
        block(f'house{k}', mat, x0, x1, y0, y1, -0.2, h)
        if rng.random() < 0.35:
            ROOFS.append(k)
            hip_roof(f'houseRoof{k}', M['rust'], (x0 + x1) / 2 * S, (y0 + y1) / 2 * S, GL + h * S, (x1 - x0 + 0.8) * S, (y1 - y0 + 0.8) * S, 2.0 * S, over=0.0)
        else:
            block(f'houseParapet{k}', mat, x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, h, h + 0.9)
            block(f'houseRoofTop{k}', M['street'], x0 + 0.4, x1 - 0.4, y0 + 0.4, y1 - 0.4, h + 0.4, h + 0.75)
        sh = rng.randrange(len(SHUTTER))
        floors = int((h - 1.0) / 3.4)
        for f in range(floors):
            z0 = 1.0 + 3.4 * f
            for i in range(2):
                xx = x0 + (x1 - x0) * (i + 0.5) / 2
                if f == 0 and i == 0:
                    c = P(xx, y0 - 0.03, 0)
                    CD.append((c.x, c.y, GL, 1.6 * S, 2.8 * S, (0, -1), 'rect'))
                    continue
                c = P(xx, y0 - 0.03, 0)
                SH[sh].append((c.x, c.y, GL + z0 * S, 1.2 * S, 2.0 * S, (0, -1), 'rect'))
            c = P(x0 - 0.03, (y0 + y1) / 2, 0)
            SH[sh].append((c.x, c.y, GL + z0 * S, 1.2 * S, 2.0 * S, (-1, 0), 'rect'))
        if h >= 10.5 and rng.random() < 0.5:                  # a carved wooden balcony on the front
            z = 3.4 + 1.0
            xm = (x0 + x1) / 2
            cube(BAL, xm, y0 - 0.7, z, 4.0, 1.4, 0.25)
            cube(BAL, xm, y0 - 1.35, z + 0.9, 4.0, 0.12, 0.12)
            for i in range(9):
                cube(BAL, xm - 1.9 + 0.475 * i, y0 - 1.35, z + 0.5, 0.08, 0.08, 0.8)
            cube(BAL, xm, y0 - 0.7, z + 2.6, 4.3, 1.6, 0.15)
            for dx in (-1.95, 1.95):
                cube(BAL, xm + dx, y0 - 1.35, z + 1.3, 0.12, 0.12, 2.6)
        k += 1
for i, specs in enumerate(SH):
    if specs:
        glazed(f'shutters{i}', specs, M['rail'], glass=SHUTTER[i], depth=0.15 * S, bars=True)
glazed('carvedDoors', CD, M['carved'], glass=M['carved'], depth=0.2 * S, bars=False)
finish('balconies', BAL, M['balcony'], smooth_sides=False)
for k2, (x, y) in enumerate(((-26.0, 12.0), (24.0, 14.0), (-48.0, 16.0), (8.0, 20.0))):   # a few trees in the courtyards
    if math.hypot(x, y) * S < R_EDGE - 0.12:
        tree(f'yardTree{k2}', x * S, y * S, h=10.0 * S, r=3.5 * S, z=GL)

# ------------------------------------------------------------------ dhows and boats on the sea
def dhow(name, x, y, heading, L, sail):
    parts = []
    bm = bmesh.new()
    hull = [(-L / 2, 0.0), (-L * 0.42, -1.0), (L * 0.3, -1.0), (L / 2, 0.0), (L * 0.3, 1.0), (-L * 0.42, 1.0)]
    add_prism(bm, [bm.verts.new(Vector((u * S, v * 0.65 * S, -0.5 * S))) for u, v in hull], [bm.verts.new(Vector((u * S, v * L * 0.13 * S, 1.3 * S))) for u, v in hull])
    parts.append(finish(name + 'Hull', bm, M['dhow'], smooth_sides=False))
    parts.append(box(name + 'Rail', M['rail'], (0, 0, 1.35 * S), (L * 0.78 * S, L * 0.2 * S, 0.12 * S), bevel=0))
    if sail:
        parts.append(cylinder(name + 'Mast', M['trunk'], 0.14 * S, sail * S, (L * 0.08 * S, 0, 1.2 * S), segs=6))
        bm = bmesh.new()                                    # the lateen sail on its long yard
        tri = [(L * 0.55, 0.0, 2.6), (-L * 0.62, 0.0, sail + 2.2), (L * 0.1, 0.0, 2.0)]
        q = [Vector((u * S, -0.05 * S, z * S)) for u, _, z in tri]
        add_prism(bm, [bm.verts.new(v) for v in q], [bm.verts.new(v + Vector((0, 0.1 * S, 0))) for v in q])
        parts.append(finish(name + 'Sail', bm, M['sail'], smooth_sides=False))
        parts.append(bar(name + 'Yard', M['trunk'], Vector((L * 0.6 * S, -0.1 * S, 2.5 * S)), Vector((-L * 0.66 * S, -0.1 * S, (sail + 2.4) * S)), 0.16 * S))
    for ob in parts:
        ob.matrix_world = Matrix.Translation((x * S, y * S, G)) @ Matrix.Rotation(heading, 4, 'Z') @ ob.matrix_world
    WK = []
    for i in range(14):
        t = i / 14
        for side in (-1, 1):
            u, v = -L / 2 - t * 9.0, side * (0.8 + t * 3.0)
            wx = x + u * math.cos(heading) - v * math.sin(heading)
            wy = y + u * math.sin(heading) + v * math.cos(heading)
            if math.hypot(wx, wy) * S < PLINTH_R - 0.05:
                WK.append(((wx * S, wy * S, G + 0.1 * S), (0.8 - 0.4 * t) * S, 0.1))
    if WK:
        blob_cloud(name + 'Wake', M['foam'], WK, subdivisions=1)


dhow('dhowA', -22.0, -51.0, math.radians(6), 15.0, 13.0)
dhow('dhowB', 22.0, -50.0, math.radians(174), 13.0, 11.0)
dhow('dhowC', 0.0, -55.0, math.radians(-4), 10.0, 9.0)
dhow('boatD', -9.0, -45.5, math.radians(2), 6.5, 0)

# ------------------------------------------------------------------ people on the promenade and in the gardens
for k2 in range(30):
    x, y = rng.uniform(-44.0, 44.0), rng.uniform(SHORE + 1.0, -21.0)
    if abs(x) > 4.0 and SHORE + 6.0 < y < -20.0 and abs(x) < 24.0 and rng.random() < 0.6:
        continue
    if math.hypot(x, y) * S > R_EDGE - 0.05:
        continue
    c = P(x, y, 0.2)
    person(f'p{k2}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k2 % 6], z=c.z, scale=0.44)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('stone-town')

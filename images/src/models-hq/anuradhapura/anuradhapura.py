# Anuradhapura's Ruwanwelisaya in the high-quality look (hq.py, parts.py), laid out in metres: the great
# stupa built by King Dutugemunu, 103 metres to the top of its spire. The white bubble of its dome on its
# three stepped rings, the four frontispieces at its foot facing the four ways with their flower altars; the
# square relic chamber on top with its carved bands, the drum, the tall spire ringed all the way up and the
# gilded pinnacle with its crystal; the paved terrace round it with a stair down the middle of each side,
# its moonstones and guardstones, and the elephant wall round the terrace, the elephants' heads and trunks
# and forelegs standing out in a row, drawn fewer than they are; the white sand court, frangipani trees in
# flower, and pilgrims. The terrace is drawn smaller than it is against the stupa.
# Run: blender -b --factory-startup -P anuradhapura.py -- anuradhapura-1024.png 1024 anuradhapura.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(140)
PL = Plan(0.0176, origin=(0.0, 0.0))
S = PL.S
M['rwWhite'] = cavity(material('rwWhite', '#f4f2ec', 0.55, vary='#e9e6de', vary_scale=10, bump=0.04, bump_scale=90), 0.03, 0.6)
M['rwPlaster'] = cavity(material('rwPlaster', '#e8e4da', 0.6, vary='#dcd7cb', vary_scale=14, bump=0.08, bump_scale=160), 0.03, 0.5)
M['rwGold'] = material('rwGold', '#e0b24a', 0.25, vary='#cf9f3a', vary_scale=20, metallic=1.0)
M['rwCrystal'] = material('rwCrystal', '#d8eef7', 0.05, metallic=0.2, coat=1.0)
M['rwPaving'] = masonry('rwPaving', '#c9c1b0', '#a59d8d', scale=60, rough=0.85, vary='#bdb5a4')
M['rwSand'] = material('rwSand', '#e8dcc0', 0.95, vary='#ddd0b2', vary_scale=60, bump=0.3, bump_scale=600)
M['rwElephant'] = cavity(material('rwElephant', '#e7e2d6', 0.6, vary='#d9d3c5', vary_scale=14, bump=0.1, bump_scale=160), 0.03, 0.45)
M['rwWallStone'] = cavity(ashlar('rwWallStone', '#d9d3c4', '#bdb6a6', '#ccc5b5', 1.6, 0.5, S, rough=0.8), 0.03, 0.45)
M['rwLeaf'] = material('rwLeaf', '#4f8a3a', 0.8, vary='#44792f', vary_scale=14, bump=0.4, bump_scale=90)
M['rwFlower'] = material('rwFlower', '#fbf6e8', 0.6, vary='#f6e7a8', vary_scale=8)
M['rwBark'] = material('rwBark', '#8a8072', 0.8, vary='#776e61', vary_scale=30, bump=0.3, bump_scale=120)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

TW = 58.0                                                                                          # the terrace's half width
TZ = 3.4                                                                                           # its height

# ------------------------------------------------------------------ the sand walk round the wall; the terrace, its stairs with moonstones, the elephant wall
slab('sandWalk', M['rwSand'], [PL.xy(x, y) for x, y in ((-TW - 12.0, -TW - 12.0), (TW + 12.0, -TW - 12.0), (TW + 12.0, TW + 12.0), (-TW - 12.0, TW + 12.0))],
     G - 0.003, G + 0.0006, margin=0.006, ground=False)
K.box('wall', -TW, -TW, TW, TW, -0.2, TZ - 0.35)
K.band('wallTop', [(-TW, -TW), (TW, -TW), (TW, TW), (-TW, TW)], TZ - 0.4, TZ, 0.35)
slab('terraceTop', M['rwPaving'], [PL.xy(x, y) for x, y in ((-TW + 0.2, -TW + 0.2), (TW - 0.2, -TW + 0.2), (TW - 0.2, TW - 0.2), (-TW + 0.2, TW - 0.2))],
     G + (TZ - 0.02) * S, G + (TZ + 0.06) * S, margin=0.006, ground=False)
for e, (nx, ny) in enumerate(((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))):
    tx, ty = -ny, nx
    prof = [(TW - 0.2, -0.2), (TW - 0.2, TZ)]                                                     # the stair down the middle of the side, one stepped solid
    for j in range(8):
        prof += [(TW + 0.6 * j, TZ - j * TZ / 8), (TW + 0.6 * (j + 1), TZ - j * TZ / 8)]
    prof += [(TW + 4.8, -0.2)]
    prof = [p for k, p in enumerate(prof) if k == 0 or p != prof[k - 1]]
    if nx:
        K.prism_y('wallTop', -4.5, 4.5, [(nx * d, z) for d, z in prof])
    else:
        K.prism_x('wallTop', -4.5, 4.5, [(ny * d, z) for d, z in prof])
    for sx in (-1, 1):                                                                             # the guardstones either side
        gx, gy = nx * (TW + 4.9) + tx * sx * 5.2, ny * (TW + 4.9) + ty * sx * 5.2
        K.box('wallTop', gx - 0.4 - abs(tx) * 0.2, gy - 0.4 - abs(ty) * 0.2, gx + 0.4 + abs(tx) * 0.2, gy + 0.4 + abs(ty) * 0.2, -0.1, 2.2)
        K.blob('wallTop', gx, gy, 2.2, 0.6, 0.8)
    m = Matrix.Translation(PL.p(nx * (TW + 5.2), ny * (TW + 5.2), 0.0)) @ Matrix.Rotation(math.atan2(ny, nx) - math.pi / 2, 4, 'Z')
    bmm = bmesh.new()                                                                              # the moonstone, a half disc at the stair's foot
    PL.solid(bmm, [(2.6 * math.cos(a), 2.6 * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))], 0.0, 0.12)
    bmesh.ops.transform(bmm, matrix=Matrix.Translation(-PL.p(0.0, 0.0, 0.0)) @ Matrix.Translation((0.0, 0.0, G)), verts=bmm.verts)
    bmesh.ops.transform(bmm, matrix=m @ Matrix.Translation((0.0, 0.0, -G)), verts=bmm.verts)
    finish(f'moonstone{e}', bmm, M['rwWallStone'])
    # the elephants along the side, each its forequarters standing out of the wall
    n = 40
    for k in range(n):
        u = -TW + 2 * TW * (k + 0.5) / n
        if abs(u) < 6.0:
            continue
        x, y = nx * TW + tx * u, ny * TW + ty * u
        K.blob('elephant', x + nx * 0.5, y + ny * 0.5, 2.0, 1.05, 1.0)                             # head
        for side in (-1, 1):
            K.blob('elephant', x + nx * 0.2 + tx * side * 1.0, y + ny * 0.2 + ty * side * 1.0, 2.05, 0.75, 1.1)    # ears
            K.box('elephant', x + nx * 0.5 + tx * side * 0.55 - 0.26, y + ny * 0.5 + ty * side * 0.55 - 0.26,
                  x + nx * 0.5 + tx * side * 0.55 + 0.26, y + ny * 0.5 + ty * side * 0.55 + 0.26, -0.1, 1.5)             # forelegs
        for j, (o, z) in enumerate(((1.35, 1.45), (1.55, 0.9), (1.62, 0.4))):                     # the trunk
            K.blob('elephant', x + nx * o, y + ny * o, z, 0.34 - 0.04 * j, 1.3)

# ------------------------------------------------------------------ the stupa: its rings, the dome, the frontispieces
RD = 45.0
lathe('rings', M['rwWhite'], [(r * S, z * S) for r, z in ((RD + 3.2, -0.1), (RD + 3.2, 1.6), (RD + 2.2, 1.6), (RD + 2.2, 3.1), (RD + 1.1, 3.1),
                                                              (RD + 1.1, 4.6), (0.0, 4.6))], PL.p(0.0, 0.0, TZ), segs=128)
prof = [(RD, 4.5)]
for k in range(1, 17):
    t = k / 16
    a = t * math.pi / 2
    prof.append((RD * (1.0 + 0.04 * math.sin(a * 2)) * math.cos(a * 0.98) ** 0.85, 4.5 + 47.0 * math.sin(a) ** 1.08))
prof.append((0.0, prof[-1][1]))
lathe('dome', M['rwWhite'], [(r * S, z * S) for r, z in prof], PL.p(0.0, 0.0, TZ), segs=128, smooth=True)
DT = TZ + prof[-2][1]
for e, (nx, ny) in enumerate(((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))):                # the four frontispieces
    tx, ty = -ny, nx
    fx, fy = nx * (RD + 2.4), ny * (RD + 2.4)
    for j, (hw, z0, z1, out) in enumerate(((7.0, TZ, TZ + 2.4, 3.2), (6.4, TZ + 2.4, TZ + 5.2, 2.7), (5.8, TZ + 5.2, TZ + 7.6, 2.2), (5.2, TZ + 7.6, TZ + 8.8, 1.8))):
        ax, ay, bx, by = fx - nx * 4.0, fy - ny * 4.0, fx + nx * out, fy + ny * out
        K.box('plaster', min(ax, bx) - abs(tx) * hw, min(ay, by) - abs(ty) * hw, max(ax, bx) + abs(tx) * hw, max(ay, by) + abs(ty) * hw,
              z0 - 0.02, z1)
        for i in range(-3, 4):                                                                     # the friezes of figures and panels
            K.opening('white' if j % 2 else 'plaster', fx + nx * out + tx * i * hw / 3.6, fy + ny * out + ty * i * hw / 3.6, z0 + 0.4, hw / 4.6,
                      z1 - z0 - 0.8, nx, ny, 'rect', 0.2)
    for sx in (-1, 1):                                                                             # the pillars at its corners
        px, py = fx + nx * 3.6 + tx * sx * 7.5, fy + ny * 3.6 + ty * sx * 7.5
        cylinder(f'frontPillar{e}{sx}', M['rwWhite'], 0.5 * S, 9.5 * S, PL.p(px, py, TZ), segs=12)
        K.blob('white', px, py, TZ + 9.9, 0.7, 1.0)
    K.box('wallTop', fx + nx * 6.0 - abs(tx) * 2.0 - abs(nx) * 1.0, fy + ny * 6.0 - abs(ty) * 2.0 - abs(ny) * 1.0,
          fx + nx * 6.0 + abs(tx) * 2.0 + abs(nx) * 1.0, fy + ny * 6.0 + abs(ty) * 2.0 + abs(ny) * 1.0, TZ, TZ + 0.9)       # the flower altar

# ------------------------------------------------------------------ the relic chamber, the drum, the ringed spire and the pinnacle
HW = 5.5
K.box('plaster', -HW, -HW, HW, HW, DT - 1.0, DT + 7.5)
for z in (DT + 0.6, DT + 3.4, DT + 6.2):
    K.band('white', [(-HW, -HW), (HW, -HW), (HW, HW), (-HW, HW)], z, z + 0.7, 0.3)
for (x, y, nx, ny) in ((0.0, -HW, 0.0, -1.0), (HW, 0.0, 1.0, 0.0), (0.0, HW, 0.0, 1.0), (-HW, 0.0, -1.0, 0.0)):
    for i in (-2, -1, 0, 1, 2):
        K.opening('white', x - ny * i * 2.0, y + nx * i * 2.0, DT + 1.6, 1.2, 1.5, nx, ny, 'rect', 0.15)
K.box('white', -HW - 0.6, -HW - 0.6, HW + 0.6, HW + 0.6, DT + 7.45, DT + 8.3)
ZS = DT + 8.3
lathe('drum', M['rwWhite'], [(4.2 * S, 0.0), (4.2 * S, 3.6 * S), (4.6 * S, 3.6 * S), (4.6 * S, 4.1 * S), (0.0, 4.1 * S)], PL.p(0.0, 0.0, ZS - 0.05), segs=48)
SP0, SPH = ZS + 4.0, 31.0
lathe('spire', M['rwWhite'], [(3.9 * S, 0.0), (1.1 * S, SPH * S), (0.0, SPH * S)], PL.p(0.0, 0.0, SP0), segs=48, smooth=True)
for j in range(14):                                                                                # the rings up the spire
    t = (j + 0.5) / 14
    r = 3.9 - 2.8 * t
    annulus(f'spireRing{j}', M['rwPlaster'], (r + 0.28) * S, (r - 0.6) * S, PL.p(0.0, 0.0, SP0 + SPH * t - 0.3).z, PL.p(0.0, 0.0, SP0 + SPH * t + 0.3).z,
            segs=40, center=PL.xy(0.0, 0.0))
lathe('pinnacle', M['rwGold'], [(1.25 * S, 0.0), (1.4 * S, 0.8 * S), (0.6 * S, 1.6 * S), (0.9 * S, 2.6 * S), (0.45 * S, 4.2 * S), (0.3 * S, 6.0 * S), (0.0, 6.2 * S)],
      PL.p(0.0, 0.0, SP0 + SPH - 0.2), segs=24, smooth=True)
K.blob('crystal', 0.0, 0.0, SP0 + SPH + 6.4, 0.55, 1.2)

# ------------------------------------------------------------------ the frangipani, pilgrims
CROWN, BLOOM = [], []
for k, (x, y) in enumerate(((-46.0, -46.0), (46.0, -44.0), (-46.0, 42.0), (-49.0, -20.0), (-20.0, -50.0), (24.0, -51.0))):
    if PL.r(x, y) + 4.0 < PL.reach - 0.8 and PL.r(x, y) > RD + 8.0:
        for b in range(4):                                                                         # its forking branches
            a = b * 1.57 + rng.uniform(-0.3, 0.3)
            tube(f'frangipani{k}{b}', M['rwBark'], [PL.p(x, y, TZ), PL.p(x, y, TZ + 2.0), PL.p(x + 2.2 * math.cos(a), y + 2.2 * math.sin(a), TZ + 4.2)], 0.3 * S)
            for j in range(4):
                q = (x + (2.0 + rng.uniform(0.0, 1.6)) * math.cos(a + rng.uniform(-0.5, 0.5)), y + (2.0 + rng.uniform(0.0, 1.6)) * math.sin(a + rng.uniform(-0.5, 0.5)),
                     4.4 + rng.uniform(0.0, 1.0))
                CROWN.append((PL.p(q[0], q[1], q[2] + TZ).to_tuple(), rng.uniform(1.0, 1.4) * S, 0.6))
                BLOOM.append((PL.p(q[0], q[1], q[2] + TZ + 0.75).to_tuple(), 0.5 * S, 0.7))
blob_cloud('frangipaniLeaves', M['rwLeaf'], CROWN, subdivisions=2)
blob_cloud('frangipaniFlowers', M['rwFlower'], BLOOM, subdivisions=2)
K.people([(rng.uniform(-12.0, 12.0), rng.uniform(-74.0, -66.0)) for _ in range(4)] + [(rng.uniform(-30.0, 30.0), rng.uniform(-55.0, -51.0), TZ) for _ in range(5)],
         PL.people_scale(), seed=140)

K.build({'wall': M['rwWallStone'], 'wallTop': M['rwPlaster'], 'elephant': M['rwElephant'], 'plaster': M['rwPlaster'], 'white': M['rwWhite'],
         'crystal': M['rwCrystal']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('anuradhapura')

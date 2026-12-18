# The Ramappa Temple in the high-quality look (hq.py, parts.py), laid out in metres: the Kakatiya temple of
# Rudreshwara near Warangal, of the thirteenth century. Its star-shaped platform of red sandstone with its
# moulded bands and stair; the hall on it open on three sides, its turned pillars of black basalt, the
# sloping seat-backs between them, the deep eave all round and under it the bracket figures of dancers,
# black and slender, leaning out from the pillars' tops; the sanctum behind with its pilasters and the
# stepped tower over it of light brick, tier on tier of little pavilions, with its dome and finial; the
# Nandi pavilion before it with the bull lying in it; the lawn, paths, a few trees and people.
# Run: blender -b --factory-startup -P ramappa.py -- ramappa-1024.png 1024 ramappa.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(1213)
PL = Plan(0.06, origin=(0.0, -2.0))
S = PL.S
M['rmStone'] = cavity(ashlar('rmStone', '#b98a70', '#a98068', '#ad816a', 2.4, 0.6, S, rough=0.85), 0.03, 0.4)
M['rmRoof'] = cavity(material('rmRoof', '#b39a86', 0.9, vary='#a38a76', vary_scale=8, bump=0.2, bump_scale=200), 0.03, 0.45)
M['rmStoneShade'] = cavity(material('rmStoneShade', '#a77a62', 0.85, vary='#946b55', vary_scale=12, bump=0.25, bump_scale=200), 0.03, 0.4)
M['rmBasalt'] = cavity(material('rmBasalt', '#33302d', 0.35, vary='#262422', vary_scale=14, bump=0.15, bump_scale=220), 0.03, 0.45)
M['rmBrick'] = cavity(masonry('rmBrick', '#9c6a52', '#7e6a5c', scale=180, rough=0.85, vary='#8a5b45'), 0.03, 0.4)
M['rmPath'] = material('rmPath', '#d2c6ae', 0.9, vary='#c4b79e', vary_scale=60, bump=0.4, bump_scale=600)
M['rmLeaf'] = material('rmLeaf', '#3f7d34', 0.8, vary='#356d2b', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

CX, CY = 0.0, 3.0                                                                                  # the platform's middle
ZP = 1.8                                                                                           # its top


def star(a, e, st, sy=1.0):
    """The platform's outline: a cross whose re-entrant corners step out three times, stretched along y."""
    quad = [(e, a), (a + 3 * st, a), (a + 3 * st, a + st), (a + 2 * st, a + st), (a + 2 * st, a + 2 * st), (a + st, a + 2 * st), (a + st, a + 3 * st),
            (a, a + 3 * st), (a, e)]
    pts = []
    for r in range(4):
        c, s_ = round(math.cos(r * math.pi / 2)), round(math.sin(r * math.pi / 2))
        pts += [(CX + c * x - s_ * y, CY + (s_ * x + c * y) * sy) for x, y in quad]
    return pts


def pillar(name, x, y, z0, h):
    """A turned basalt pillar on its square foot, with rings, a cushion and a square capital."""
    K.box('basalt', x - 0.38, y - 0.38, x + 0.38, y + 0.38, z0 - 0.02, z0 + 0.7)
    prof = [(0.3, 0.0), (0.3, 0.35), (0.38, 0.45), (0.38, 0.6), (0.26, 0.7), (0.24, 1.3), (0.36, 1.5), (0.36, 1.75), (0.22, 1.9), (0.2, 2.2),
            (0.33, 2.4), (0.33, 2.55), (0.2, 2.7), (0.2, 2.9)]
    prof = [(r * S, z * (h - 1.15) / 2.9 * S) for r, z in prof] + [(0.0, (h - 1.15) * S)]
    lathe(name, M['rmBasalt'], prof, PL.p(x, y, z0 + 0.68), segs=16, smooth=True)
    K.box('basalt', x - 0.42, y - 0.42, x + 0.42, y + 0.42, z0 + h - 0.48, z0 + h)


# ------------------------------------------------------------------ the platform: star-shaped, its mouldings and stair
OUT = star(8.5, 14.0, 1.6, 1.15)
K.solid('stone', OUT, -0.2, ZP)
K.band('stoneShade', OUT, 0.25, 0.55, 0.25)
K.band('stoneShade', OUT, 0.95, 1.2, 0.15)
K.band('stoneShade', OUT, ZP - 0.25, ZP, 0.3)
prof = [(CY - 16.1 - 3.0, -0.2)]
for j in range(6):
    prof += [(CY - 16.1 - 3.0 + 0.5 * j, ZP * j / 6), (CY - 16.1 - 3.0 + 0.5 * (j + 1), ZP * j / 6)]
prof += [(CY - 15.9, ZP), (CY - 15.9, -0.2)]
prof = [p for k, p in enumerate(prof) if k == 0 or p != prof[k - 1]]
K.prism_x('stone', -2.5, 2.5, prof)
for sx in (-1, 1):
    x0, x1 = sorted((sx * 2.45, sx * 3.1))
    K.prism_x('stoneShade', x0, x1, [(CY - 19.1, -0.2), (CY - 15.9, -0.2), (CY - 15.9, ZP + 0.6), (CY - 19.1, 0.4)])

# ------------------------------------------------------------------ the hall: pillars, seat-backs, eave and the dancers under it
MX0, MY0, MX1, MY1 = -6.0, -7.0, 6.0, 5.0
EZ = ZP + 3.9                                                                                      # the eave's foot
K.box('stoneShade', MX0 - 0.4, MY0 - 0.4, MX1 + 0.4, MY1 + 0.4, ZP - 0.05, ZP + 0.3)
K.box('stoneShade', -3.0, MY0 - 3.0, 3.0, MY0 + 0.1, ZP - 0.05, ZP + 0.3)                             # the porch before it
SPOTS = []
for i in range(5):
    for j in range(5):
        if 0 < i < 4 and 0 < j < 4 and not (i in (1, 3) and j in (1, 3)):
            continue
        SPOTS.append((MX0 + 3.0 * i, MY0 + 3.0 * j, 0 < i < 4 and 0 < j < 4))
SPOTS += [(-3.0, MY0 - 3.0, False), (3.0, MY0 - 3.0, False)]
for k, (x, y, inner) in enumerate(SPOTS):
    pillar(f'pillar{k}', x, y, ZP + 0.3, EZ - ZP - 0.3)
for (x0, y0, x1, y1, nx, ny) in ((MX0, MY0, MX1, MY0, 0.0, -1.0), (MX0, MY0, MX0, MY1, -1.0, 0.0), (MX1, MY0, MX1, MY1, 1.0, 0.0)):
    L = math.hypot(x1 - x0, y1 - y0)
    for k in range(4):                                                                             # the sloping seat-backs between the pillars
        if (ny and k in (1, 2)) or (nx and k == 2):
            continue
        u0, u1 = 3.0 * k + 0.42, 3.0 * (k + 1) - 0.42
        if ny:
            K.prism_x('stone', x0 + u0, x0 + u1, [(y0 + 0.15, ZP + 0.3), (y0 - 0.15, ZP + 0.3), (y0 - 0.15, ZP + 0.8), (y0 - 0.55, ZP + 1.35), (y0 - 0.3, ZP + 1.4),
                                                    (y0 + 0.15, ZP + 0.85)])
        else:
            K.prism_y('stone', y0 + u0, y0 + u1, [(x0 - nx * 0.15, ZP + 0.3), (x0 + nx * 0.15, ZP + 0.3), (x0 + nx * 0.15, ZP + 0.8), (x0 + nx * 0.55, ZP + 1.35),
                                                    (x0 + nx * 0.3, ZP + 1.4), (x0 - nx * 0.15, ZP + 0.85)])
HALL = [(-3.0, MY0 - 3.0), (3.0, MY0 - 3.0), (3.0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1), (MX0, MY0), (-3.0, MY0)]
K.solid('roof', offset_outline(HALL, 0.45), EZ - 0.05, EZ + 0.55)                                 # the roof slab and the deep eave round it
K.band('stoneShade', offset_outline(HALL, 0.45), EZ + 0.05, EZ + 0.45, 1.3)
K.band('stone', offset_outline(HALL, -0.3), EZ + 0.5, EZ + 1.2, 0.5)                               # the parapet on the roof
DANCERS = [(-3.0, MY0 - 3.0, 0.0, -1.0), (-3.0, MY0 - 3.0, -1.0, 0.0), (3.0, MY0 - 3.0, 0.0, -1.0), (3.0, MY0 - 3.0, 1.0, 0.0)]
for sx in (-1.0, 1.0):                                                                             # the hall's corners, then down its sides
    DANCERS += [(sx * 6.0, MY0, 0.0, -1.0)] + [(sx * 6.0, MY0 + 3.0 * j, sx, 0.0) for j in range(4)]
for k, (x, y, nx, ny) in enumerate(DANCERS):                                                       # the dancers on their brackets
    p0 = (x + nx * 0.4, y + ny * 0.4, EZ - 1.2)
    p1 = (x + nx * 1.5, y + ny * 1.5, EZ - 0.05)
    tube(f'dancer{k}', M['rmBasalt'], [PL.p(*p0), PL.p(p0[0] * 0.5 + p1[0] * 0.5, p0[1] * 0.5 + p1[1] * 0.5, EZ - 0.55), PL.p(*p1)], 0.17 * S)
    K.blob('basalt', p0[0] * 0.3 + p1[0] * 0.7, p0[1] * 0.3 + p1[1] * 0.7, EZ - 0.38, 0.17, 1.1)
    K.blob('basalt', p0[0] * 0.7 + p1[0] * 0.3, p0[1] * 0.7 + p1[1] * 0.3, EZ - 0.9, 0.24, 1.2)

# ------------------------------------------------------------------ the sanctum and its stepped tower
GX0, GY0, GX1, GY1 = -4.6, 5.0, 4.6, 14.2
K.box('stone', -3.2, MY1 - 0.1, 3.2, GY0 + 0.1, ZP - 0.05, EZ + 0.4)                                  # the vestibule
K.box('stone', GX0, GY0, GX1, GY1, ZP - 0.05, EZ + 0.4)
G_OUT = [(GX0, GY0), (GX1, GY0), (GX1, GY1), (GX0, GY1)]
K.plinth('stoneShade', G_OUT, h=ZP + 0.5, out=0.3)
K.pilasters(GX0, GY1, GX0, GY0, 4, ZP + 0.5, EZ - 0.2, w=0.7, out=0.25, role='stoneShade')
K.pilasters(GX1, GY0, GX1, GY1, 4, ZP + 0.5, EZ - 0.2, w=0.7, out=0.25, role='stoneShade')
K.band('stoneShade', G_OUT, EZ + 0.1, EZ + 0.5, 1.3)
z = EZ + 0.4
for t in range(5):                                                                                 # tier on tier of little pavilions
    hw = 4.2 - 0.62 * t
    cy = (GY0 + GY1) / 2
    K.box('brick', -hw, cy - hw, hw, cy + hw, z - 0.05, z + 1.35)
    K.band('brick', [(-hw, cy - hw), (hw, cy - hw), (hw, cy + hw), (-hw, cy + hw)], z + 1.15, z + 1.45, 0.35)
    for (px, py) in ((-hw, cy - hw), (hw, cy - hw), (hw, cy + hw), (-hw, cy + hw), (0.0, cy - hw), (-hw, cy), (hw, cy), (0.0, cy + hw)):
        K.box('brick', px - 0.5, py - 0.5, px + 0.5, py + 0.5, z + 1.4, z + 1.9)
        K.blob('brick', px, py, z + 2.0, 0.42, 0.9)
    for (px, py, nx, ny) in ((0.0, cy - hw, 0.0, -1.0), (-hw, cy, -1.0, 0.0), (hw, cy, 1.0, 0.0)):
        K.opening('dark', px, py, z + 0.25, 0.6, 0.8, nx, ny, 'round', 0.12)
    z += 1.45
cy = (GY0 + GY1) / 2
K.box('brick', -1.5, cy - 1.5, 1.5, cy + 1.5, z - 0.05, z + 0.9)
lathe('towerDome', M['rmBrick'], [(2.1 * S, 0.0), (2.2 * S, 0.5 * S), (1.9 * S, 1.3 * S), (1.2 * S, 1.9 * S), (0.4 * S, 2.15 * S), (0.0, 2.2 * S)],
      PL.p(0.0, cy, z + 0.85), segs=8)
lathe('finial', M['rmStoneShade'], [(0.45 * S, 0.0), (0.55 * S, 0.4 * S), (0.25 * S, 0.8 * S), (0.3 * S, 1.1 * S), (0.0, 1.6 * S)], PL.p(0.0, cy, z + 3.0), segs=16,
      smooth=True)

# ------------------------------------------------------------------ the Nandi pavilion
NX, NY = 0.0, -21.0
K.box('stone', NX - 3.4, NY - 3.4, NX + 3.4, NY + 3.4, -0.2, 1.1)
K.band('stoneShade', [(NX - 3.4, NY - 3.4), (NX + 3.4, NY - 3.4), (NX + 3.4, NY + 3.4), (NX - 3.4, NY + 3.4)], 0.8, 1.1, 0.2)
for i in range(3):
    for j in range(3):
        if i == 1 and j == 1:
            continue
        pillar(f'nandiPillar{i}{j}', NX - 2.6 + 2.6 * i, NY - 2.6 + 2.6 * j, 1.1, 3.0)
K.box('stone', NX - 3.2, NY - 3.2, NX + 3.2, NY + 3.2, 4.05, 4.55)
K.band('stoneShade', [(NX - 3.2, NY - 3.2), (NX + 3.2, NY - 3.2), (NX + 3.2, NY + 3.2), (NX - 3.2, NY + 3.2)], 4.1, 4.45, 1.0)
K.blob('basalt', NX, NY + 0.3, 1.75, 1.0, 0.65)                                                     # Nandi lying, facing the sanctum
K.blob('basalt', NX, NY + 1.25, 2.1, 0.48, 1.0)
K.blob('basalt', NX, NY + 0.75, 2.2, 0.42, 0.9)
K.box('basalt', NX - 0.9, NY - 1.0, NX + 0.9, NY + 1.2, 1.08, 1.32)

# ------------------------------------------------------------------ the paths, trees, people
for poly in (((-2.0, NY + 3.4), (2.0, NY + 3.4), (2.0, CY - 19.0), (-2.0, CY - 19.0)), ((-2.0, -27.0), (2.0, -27.0), (2.0, NY - 3.4), (-2.0, NY - 3.4))):
    slab('path', M['rmPath'], [PL.xy(x, y) for x, y in poly], G - 0.003, G + 0.0008, margin=0.006, ground=False)
LEAVES = []
for k, (x, y) in enumerate(((-17.0, -10.0), (16.0, -12.0), (-17.0, 14.0), (17.0, 9.0))):
    if PL.r(x, y) + 3.5 < PL.reach - 0.6:
        tube(f'treeTrunk{k}', M['trunk'], [PL.p(x, y, 0.0), PL.p(x + 0.3, y, 3.0), PL.p(x - 0.3, y + 0.3, 5.0)], 0.35 * S)
        for j in range(16):
            a = rng.uniform(0.0, 6.283)
            d = rng.uniform(0.0, 2.6)
            LEAVES.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), 5.8 + rng.uniform(-1.0, 1.5)).to_tuple(), rng.uniform(1.2, 1.7) * S, 0.8))
blob_cloud('trees', M['rmLeaf'], LEAVES, subdivisions=3)
K.people([(rng.uniform(-1.6, 1.6), rng.uniform(-18.0, -14.0)) for _ in range(3)] + [(rng.uniform(-8.0, -4.0), rng.uniform(-12.0, -8.0), ZP) for _ in range(2)],
         PL.people_scale(), seed=1213)

K.build({'roof': M['rmRoof'], 'stone': M['rmStone'], 'stoneShade': M['rmStoneShade'], 'basalt': M['rmBasalt'], 'brick': M['rmBrick'], 'dark': M['shadow']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('ramappa')

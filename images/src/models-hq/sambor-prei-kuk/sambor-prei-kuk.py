# Sambor Prei Kuk in the high-quality look (hq.py, parts.py), laid out in metres: the temple city of the Chenla
# kings in the forest of Kampong Thom, Cambodia, older than Angkor. Its great square brick sanctuary on a
# laterite platform with the lions on its stair: the sandstone door frame with its colonnettes, false doors on
# the other sides, the pilasters, and between them the shallow carved "flying palaces", little buildings in
# brick floating on the walls; its four storeys stepping in above, each a smaller copy of the one below, the
# worn crown. One of the octagonal towers found only here, its palaces on every face; a small tower gripped
# by a strangler fig, the roots pouring down its walls; a stretch of the laterite enclosure, the forest round
# about, its paths and people.
# Run: blender -b --factory-startup -P sambor-prei-kuk.py -- sambor-prei-kuk-1024.png 1024 sambor-prei-kuk.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(616)
PL = Plan(0.056, origin=(0.0, -1.0))
S = PL.S
M['spBrick'] = cavity(masonry('spBrick', '#a3593d', '#7f6a5b', scale=220, rough=0.88, vary='#6f4434'), 0.03, 0.4)
M['spBrickDark'] = cavity(masonry('spBrickDark', '#844a35', '#6d5c50', scale=220, rough=0.9, vary='#5b3a2d'), 0.03, 0.35)
M['spLaterite'] = cavity(ashlar('spLaterite', '#8b5b43', '#7a5240', '#7c6448', 2.4, 0.8, S, rough=0.95), 0.04, 0.35)
M['spSand'] = cavity(material('spSand', '#a69c88', 0.8, vary='#8f8a72', vary_scale=8, bump=0.3, bump_scale=220), 0.03, 0.4)
M['spPath'] = material('spPath', '#b59a78', 0.95, vary='#a58a68', vary_scale=60, bump=0.4, bump_scale=600)
M['spFloor'] = material('spFloor', '#5f7d3e', 0.95, vary='#506d34', vary_scale=10, bump=0.4, bump_scale=300)
M['spLeaf'] = material('spLeaf', '#356f30', 0.8, vary='#2c5f28', vary_scale=14, bump=0.4, bump_scale=90)
M['spFig'] = material('spFig', '#9a8f7c', 0.85, vary='#857b68', vary_scale=20, bump=0.5, bump_scale=160)
bpy.data.objects['turf'].data.materials[0] = M['spFloor']
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def palace(x, y, z, w, h, nx, ny):
    """A flying palace: a little building carved shallow in the brick, its base, its pillared hall and the
    arched roof over it, with a figure's niche in the middle."""
    K.opening('brickDark', x, y, z, w, h, nx, ny, 'rect', 0.06)
    K.opening('brick', x, y, z, w * 0.92, h * 0.16, nx, ny, 'rect', 0.12)                         # its base
    for u in (-0.38, 0.38):
        K.opening('brick', x - ny * u * w, y + nx * u * w, z + h * 0.16, w * 0.1, h * 0.5, nx, ny, 'rect', 0.12)
    K.opening('brick', x, y, z + h * 0.64, w * 0.86, h * 0.36, nx, ny, 'round', 0.12)               # its roof, an arch
    K.opening('dark', x, y, z + h * 0.2, w * 0.28, h * 0.42, nx, ny, 'round', 0.14)


def faces(cx, cy, hw):
    return ((cx, cy - hw, 0.0, -1.0), (cx + hw, cy, 1.0, 0.0), (cx, cy + hw, 0.0, 1.0), (cx - hw, cy, -1.0, 0.0))


def door(x, y, z, nx, ny, false=False):
    """A sandstone door frame with its colonnettes and lintel; a false door is shut in brick."""
    K.opening('sand', x, y, z, 2.4, 3.4, nx, ny, 'rect', 0.3)
    K.opening('brickDark' if false else 'dark', x, y, z + 0.05, 1.5, 2.9, nx, ny, 'rect', 0.36)
    for u in (-0.95, 0.95):
        ox, oy = x - ny * u, y + nx * u
        lathe(f'colonnette{x:.1f}{y:.1f}{u}', M['spSand'], [(0.16 * S, 0.0), (0.2 * S, 0.2 * S), (0.14 * S, 0.5 * S), (0.14 * S, 2.6 * S), (0.2 * S, 2.8 * S),
                                                            (0.18 * S, 3.0 * S), (0.0, 3.0 * S)], PL.p(ox + nx * 0.42, oy + ny * 0.42, z), segs=12)
    K.opening('sand', x, y, z + 3.0, 3.0, 0.55, nx, ny, 'rect', 0.42)                                # the carved lintel


# ------------------------------------------------------------------ the great sanctuary: platform, lions, walls, storeys
CX, CY = 1.0, 5.0
K.box('laterite', CX - 8.0, CY - 8.0, CX + 8.0, CY + 8.0, -0.2, 1.5)
K.band('laterite', [(CX - 8.0, CY - 8.0), (CX + 8.0, CY - 8.0), (CX + 8.0, CY + 8.0), (CX - 8.0, CY + 8.0)], 1.2, 1.5, 0.25)
prof = [(CY - 8.0 - 3.0, -0.2)]
for j in range(5):
    prof += [(CY - 11.0 + 0.6 * j, 1.5 * j / 5), (CY - 11.0 + 0.6 * (j + 1), 1.5 * j / 5)]
prof += [(CY - 7.9, 1.5), (CY - 7.9, -0.2)]
prof = [p for k, p in enumerate(prof) if k == 0 or p != prof[k - 1]]
K.prism_x('laterite', CX - 2.0, CX + 2.0, prof)
for sx in (-1, 1):                                                                                 # the lions guarding the stair
    lx, ly = CX + sx * 2.7, CY - 9.6
    K.box('laterite', lx - 0.6, ly - 0.9, lx + 0.6, ly + 0.9, -0.2, 0.9)
    K.blob('sand', lx, ly + 0.2, 1.4, 0.55, 1.1)
    K.blob('sand', lx, ly - 0.25, 2.0, 0.42, 1.0)
    K.box('sand', lx - 0.25, ly - 0.55, lx + 0.25, ly - 0.2, 0.85, 1.6)
HB = 4.6                                                                                           # the sanctuary's half width
ZB, ZW = 1.5, 9.0
K.box('brick', CX - HB - 0.5, CY - HB - 0.5, CX + HB + 0.5, CY + HB + 0.5, ZB - 0.05, ZB + 0.7)
K.box('brick', CX - HB, CY - HB, CX + HB, CY + HB, ZB + 0.65, ZW)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box('brickDark', CX + sx * HB - 0.55, CY + sy * HB - 0.55, CX + sx * HB + 0.55, CY + sy * HB + 0.55, ZB + 0.65, ZW - 0.3)
for k, (x, y, nx, ny) in enumerate(faces(CX, CY, HB)):
    door(x, y, ZB + 0.7, nx, ny, false=k > 0)
    for u in (-2.6, 2.6):                                                                          # a flying palace either side of the door
        palace(x - ny * u, y + nx * u, ZB + 2.2, 2.0, 3.6, nx, ny)
K.cornice('brick', [(CX - HB, CY - HB), (CX + HB, CY - HB), (CX + HB, CY + HB), (CX - HB, CY + HB)], ZW + 0.6, out=0.6, h=0.8)
z = ZW + 0.55
for t in range(4):                                                                                 # the storeys, each a smaller copy
    hw = HB - 0.9 - 0.7 * t
    hh = 2.1 - 0.25 * t
    K.box('brick', CX - hw, CY - hw, CX + hw, CY + hw, z - 0.05, z + hh)
    for (x, y, nx, ny) in faces(CX, CY, hw):
        K.opening('brickDark', x, y, z + 0.35, hw * 0.55, hh * 0.65, nx, ny, 'rect', 0.12)
        K.opening('dark', x, y, z + 0.45, hw * 0.3, hh * 0.5, nx, ny, 'round', 0.16)
        for u in (-0.75, 0.75):
            palace(x - ny * u * hw, y + nx * u * hw, z + 0.3, hw * 0.32, hh * 0.6, nx, ny)
    K.cornice('brick', [(CX - hw, CY - hw), (CX + hw, CY - hw), (CX + hw, CY + hw), (CX - hw, CY + hw)], z + hh + 0.4, out=0.45, h=0.6)
    z += hh + 0.35
lathe('crown', M['spBrickDark'], [(1.5 * S, 0.0), (1.4 * S, 0.6 * S), (1.0 * S, 1.2 * S), (0.4 * S, 1.5 * S), (0.0, 1.55 * S)], PL.p(CX, CY, z - 0.05), segs=8)

# ------------------------------------------------------------------ the octagonal tower
OX, OY, OR = -13.5, -7.0, 3.9
OCT = [(OX + OR * math.cos(math.pi / 8 + k * math.pi / 4), OY + OR * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('laterite', offset_outline(OCT, 1.6), -0.2, 1.0)
K.solid('brick', offset_outline(OCT, 0.4), 0.95, 1.6)
K.solid('brick', OCT, 1.55, 7.6)
for k in range(8):
    a = k * math.pi / 4 + math.pi / 4
    nx, ny = math.cos(a), math.sin(a)
    fx, fy = OX + OR * math.cos(math.pi / 8) * nx, OY + OR * math.cos(math.pi / 8) * ny
    if k == 5:
        door(fx, fy, 1.6, nx, ny)
    elif k in (2, 3, 4, 6):
        palace(fx, fy, 2.2, 1.9, 3.4, nx, ny)
K.cornice('brick', OCT, 8.2, out=0.5, h=0.7)
z = 8.15
for t in range(3):
    r = OR * (0.78 - 0.17 * t)
    ring = [(OX + r * math.cos(math.pi / 8 + k * math.pi / 4), OY + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    K.solid('brick', ring, z - 0.05, z + 1.5 - 0.2 * t)
    K.cornice('brick', ring, z + 1.85 - 0.2 * t, out=0.35, h=0.45)
    for k in (2, 3, 4, 5, 6):
        a = k * math.pi / 4 + math.pi / 4
        K.opening('dark', OX + r * math.cos(math.pi / 8) * math.cos(a), OY + r * math.cos(math.pi / 8) * math.sin(a), z + 0.3, 0.5, 0.8,
                  math.cos(a), math.sin(a), 'round', 0.12)
    z += 1.8 - 0.2 * t
lathe('octCrown', M['spBrickDark'], [(1.1 * S, 0.0), (1.0 * S, 0.5 * S), (0.6 * S, 1.0 * S), (0.0, 1.15 * S)], PL.p(OX, OY, z - 0.05), segs=8)

# ------------------------------------------------------------------ the small tower in the strangler fig's grip
FX, FY, FH = 14.0, -9.0, 2.6
K.box('laterite', FX - FH - 1.0, FY - FH - 1.0, FX + FH + 1.0, FY + FH + 1.0, -0.2, 0.7)
K.box('brick', FX - FH, FY - FH, FX + FH, FY + FH, 0.65, 6.0)
for k, (x, y, nx, ny) in enumerate(faces(FX, FY, FH)):
    door(x, y, 0.7, nx, ny, false=k > 0)
K.cornice('brick', [(FX - FH, FY - FH), (FX + FH, FY - FH), (FX + FH, FY + FH), (FX - FH, FY + FH)], 6.5, out=0.4, h=0.6)
K.box('brickDark', FX - FH + 0.7, FY - FH + 0.7, FX + FH - 0.9, FY + FH - 0.5, 6.45, 7.9)          # its broken storey
for k in range(12):                                                                                # the roots pouring down over it
    a = k * math.pi / 6 + rng.uniform(-0.15, 0.15)
    ca, sa = math.cos(a), math.sin(a)
    m = max(abs(ca), abs(sa))
    ex, ey = FX + (FH + 0.15) * ca / m, FY + (FH + 0.15) * sa / m
    pts = [PL.p(FX + 0.3 * ca, FY + 0.3 * sa, 9.0), PL.p(FX + (FH - 0.4) * ca / m, FY + (FH - 0.4) * sa / m, 8.0),
           PL.p(ex, ey, 6.6), PL.p(ex, ey, 4.0), PL.p(ex + 0.4 * ca, ey + 0.4 * sa, 1.6), PL.p(ex + 1.6 * ca, ey + 1.6 * sa, 0.0)]
    tube(f'root{k}', M['spFig'], pts, rng.uniform(0.14, 0.26) * S)
tube('figTrunk', M['spFig'], [PL.p(FX, FY, 8.0), PL.p(FX + 0.3, FY + 0.2, 11.5), PL.p(FX - 0.4, FY + 0.5, 15.0)], 0.75 * S)
CANOPY = []
for j in range(46):
    a = rng.uniform(0.0, 6.283)
    d = 6.0 * math.sqrt(rng.uniform(0.0, 1.0))
    CANOPY.append((PL.p(FX + d * math.cos(a), FY + 0.5 + d * math.sin(a), 15.5 + rng.uniform(-1.5, 2.0)).to_tuple(), rng.uniform(1.3, 1.9) * S, 0.75))
blob_cloud('figCanopy', M['spLeaf'], CANOPY, subdivisions=3)

# ------------------------------------------------------------------ the enclosure, paths, forest, people
for (x0, x1) in ((-14.0, -7.0), (7.0, 13.0)):
    K.box('laterite', x0, 18.0, x1, 19.4, -0.2, 2.2 + rng.uniform(-0.6, 0.3))
for poly in (((CX - 1.8, -26.0), (CX + 1.8, -26.0), (CX + 1.8, CY - 11.0), (CX - 1.8, CY - 11.0)), ((-12.0, -10.0), (-9.0, -12.5), (CX - 1.8, -13.5), (CX - 1.8, -10.5))):
    slab('path', M['spPath'], [PL.xy(x, y) for x, y in poly], G - 0.003, G + 0.0008, margin=0.006, ground=False)
CROWNS = []
for k in range(140):
    a = rng.uniform(0.0, 6.283)
    r = rng.uniform(14.0, PL.reach - 4.0)
    x, y = r * math.cos(a), -1.0 + r * math.sin(a)
    if 0.53 * x + 0.85 * y < 10.0 or math.hypot(x - FX, y - FY) < 8.0 or math.hypot(x - OX, y - OY) < 7.0 or math.hypot(x - CX, y - CY) < 13.0:
        continue                                                                                   # the forest behind, the front left open
    h = rng.uniform(8.0, 12.0)
    if k % 2 == 0:
        tube(f'forestTrunk{k}', M['trunk'], [PL.p(x, y, 0.0), PL.p(x, y, h * 0.7)], 0.3 * S)
    for j in range(3):
        CROWNS.append((PL.p(x + rng.uniform(-1.3, 1.3), y + rng.uniform(-1.3, 1.3), h - j * 1.4).to_tuple(), rng.uniform(1.6, 2.4) * S, 0.8))
blob_cloud('forest', M['spLeaf'], CROWNS, subdivisions=2)
K.people([(CX + rng.uniform(-1.5, 1.5), rng.uniform(-24.0, -14.0)) for _ in range(3)] + [(rng.uniform(-11.0, -8.0), rng.uniform(-14.0, -10.0)) for _ in range(2)],
         PL.people_scale(), seed=616)

K.build({'brick': M['spBrick'], 'brickDark': M['spBrickDark'], 'laterite': M['spLaterite'], 'sand': M['spSand'], 'dark': M['shadow']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('sambor-prei-kuk')

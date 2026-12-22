# The Wooden Churches of Maramureș, Romania, in the high-quality look (hq.py, parts.py), laid out in metres:
# one of the oak churches of the 17th and 18th centuries in the hills of northern Romania. Its walls of
# great squared logs on a plinth of field stone, the narrower sanctuary at its east end with its sides
# turned; the low skirt of shingles round its walls and over them the tall, steep roof of shingles; at
# its west end the tower rising through the roof to its open gallery under a little eave, the needle
# spire and the four little spires at its corners, the iron cross at the top; the west door; the carved
# Maramureș gate in the churchyard fence with its own shingled roof, the graves' wooden crosses, the
# fir trees on the hill and people.
# Run: blender -b --factory-startup -P maramures.py -- maramures-1024.png 1024 maramures.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material

setup()
rng = random.Random(1720)
PL = Plan(0.052, origin=(-1.0, -0.5))
S = PL.S
M['mmGrass'] = material('mmGrass', '#7fa54e', 0.9, vary='#6f9645', vary_scale=6, bump=0.3, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['mmGrass']   # hq.py paints the rim as the ground meeting it
M['mmLogs'] = cavity(banded(material('mmLogs', '#6b4a30', 0.85, vary='#5a3d27', vary_scale=30, bump=0.5, bump_scale=120), 'Z', 1.0 / (0.42 * S), 0.55), 0.03, 0.4)
M['mmShingle'] = cavity(banded(material('mmShingle', '#6f675e', 0.9, vary='#5d564e', vary_scale=40, bump=0.6, bump_scale=420), 'Z', 1.0 / (0.45 * S), 0.8), 0.02, 0.45)
M['mmShingleV'] = cavity(banded(material('mmShingleV', '#6f675e', 0.9, vary='#5d564e', vary_scale=40, bump=0.6, bump_scale=420), 'Z', 1.0 / (0.3 * S), 0.75), 0.02, 0.45)
M['mmStone'] = cavity(masonry('mmStone', '#a59d8f', '#6f685e', scale=40.0, rough=0.9, vary='#968e80'), 0.02, 0.45)
M['mmWood'] = wood_material('mmWood', '#8a6440', '#5c3f26')
M['mmDark'] = material('mmDark', '#211a14', 0.95)
M['mmIron'] = material('mmIron', '#2a2826', 0.45, metallic=0.6)
M['mmFir'] = material('mmFir', '#34603a', 0.85, vary='#2a5230', vary_scale=14, bump=0.4, bump_scale=120)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

NX0, NX1, NY, ZW = -8.6, 5.4, 4.1, 4.8                 # the nave's ends, its half-width, its walls' top
AX1, AY = 9.6, 3.0                                    # the sanctuary's end and half-width
PLAN = [(NX0, -NY), (NX1, -NY), (NX1, -AY), (AX1 - 1.2, -AY), (AX1, -AY + 1.2), (AX1, AY - 1.2), (AX1 - 1.2, AY), (NX1, AY), (NX1, NY), (NX0, NY)]


def skirt(role, outline, z, out, drop, th=0.22):
    """A skirt roof round the walls: from the walls at height z out `out` metres and down `drop`,
    th thick, its corners mitred, its eave edge."""
    bm = K.bm(role)
    inner = [bm.verts.new(PL.p(x, y, z)) for x, y in outline]
    outer = [bm.verts.new(PL.p(x, y, z - drop)) for x, y in offset_outline(outline, out)]
    outer_lo = [bm.verts.new(PL.p(x, y, z - drop - th)) for x, y in offset_outline(outline, out)]
    inner_lo = [bm.verts.new(PL.p(x, y, z - th)) for x, y in offset_outline(outline, -0.05)]
    n = len(outline)
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((inner[k], outer[k], outer[j], inner[j]))
        bm.faces.new((outer[k], outer_lo[k], outer_lo[j], outer[j]))
        bm.faces.new((outer_lo[k], inner_lo[k], inner_lo[j], outer_lo[j]))
        bm.faces.new((inner_lo[k], inner[k], inner[j], inner_lo[j]))


# ------------------------------------------------------------------ the plinth, the log walls, the door and windows
K.solid('stone', offset_outline(PLAN, 0.3), -0.2, 0.75)
K.solid('logs', PLAN, 0.7, ZW)
for x in (NX0, NX1):                                                            # the logs' ends crossing at the corners
    for sy in (-1, 1):
        for j in range(8):
            z = 0.8 + 0.44 * j
            K.box('logs', x - 0.35, sy * NY - 0.35, x + 0.35, sy * NY + 0.35, z, z + 0.36)
K.opening('dark', NX0, 0.0, 0.75, 1.0, 1.9, -1.0, 0.0, 'round', 0.3)            # the west door, its carved frame
K.relief('wood', NX0, 0.0, -1.0, 0.0, -0.1, 0.12, [(-0.85, 0.75), (0.85, 0.75), (0.85, 2.95), (0.0, 3.25), (-0.85, 2.95)])
for x in (-5.6, -1.6, 2.4):                                                     # the little windows in the south wall
    K.opening('dark', x, -NY, 1.7, 0.45, 0.6, 0.0, -1.0, 'rect', 0.3)
    K.relief('wood', x, -NY, 0.0, -1.0, -0.05, 0.1, [(-0.4, 1.55), (0.4, 1.55), (0.4, 2.45), (-0.4, 2.45)])
K.opening('dark', AX1, 0.0, 1.7, 0.45, 0.6, 1.0, 0.0, 'rect', 0.3)

# ------------------------------------------------------------------ the skirt roof and the tall roof over it
skirt('shingleV', PLAN, 3.0, 1.5, 0.75)
EAVE = 1.0
K.hip('shingle', NX0, -NY, AX1 - 0.4, NY, ZW, 10.6, over=EAVE)
K.band('wood', PLAN, ZW - 0.35, ZW, 0.08)                                       # the wall plate under the eaves

# ------------------------------------------------------------------ the tower: its shaft through the roof, the gallery, the spires
TX, TH = -5.4, 1.75                                  # its middle and half-width
ZG = 20.5                                            # the gallery's floor
K.box('shingleV', TX - TH, -TH, TX + TH, TH, ZW + 3.0, ZG)
skirt('shingle', [(TX - TH, -TH), (TX + TH, -TH), (TX + TH, TH), (TX - TH, TH)], ZG + 0.25, 0.55, 0.35)
GH = TH + 0.35
K.box('wood', TX - GH, -GH, TX + GH, GH, ZG, ZG + 0.3)                          # the gallery's floor and rail
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box('wood', TX + sx * GH - 0.14, sy * GH - 0.14, TX + sx * GH + 0.14, sy * GH + 0.14, ZG + 0.3, ZG + 2.4)
for (nx, ny) in ((0.0, -1.0), (0.0, 1.0), (-1.0, 0.0), (1.0, 0.0)):
    for u in (-GH * 0.35, GH * 0.35):
        x, y = TX + nx * GH - ny * u, ny * GH + nx * u
        K.box('wood', x - 0.1, y - 0.1, x + 0.1, y + 0.1, ZG + 0.3, ZG + 2.4)
    K.relief('wood', TX + nx * GH, ny * GH, nx, ny, -0.12, 0.12, [(-GH, ZG + 0.3), (GH, ZG + 0.3), (GH, ZG + 0.95), (-GH, ZG + 0.95)])
K.box('shingleV', TX - TH + 0.3, -TH + 0.3, TX + TH - 0.3, TH - 0.3, ZG + 0.3, ZG + 2.4)      # the bell chamber inside the gallery
K.opening('dark', TX - TH + 0.3, 0.0, ZG + 1.0, 0.6, 1.0, -1.0, 0.0, 'round', 0.2)
K.opening('dark', TX, -TH + 0.3, ZG + 1.0, 0.6, 1.0, 0.0, -1.0, 'round', 0.2)
ZE = ZG + 2.4
K.hip('shingle', TX - GH, -GH, TX + GH, GH, ZE, 0.9, over=0.6)                # the gallery's eave


def needle(role, cx, cy, z0, half, h):
    """A square needle spire, its sides square to the tower's."""
    bm = K.bm(role)
    sq = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    add_prism(bm, [bm.verts.new(PL.p(cx + half * a, cy + half * b, z0)) for a, b in sq], [bm.verts.new(PL.p(cx + 0.04 * a, cy + 0.04 * b, z0 + h)) for a, b in sq])


SPIRE = 14.5
needle('shingleV', TX, 0.0, ZE + 0.5, GH - 0.45, SPIRE)
for sx in (-1, 1):
    for sy in (-1, 1):
        needle('shingleV', TX + sx * (GH + 0.05), sy * (GH + 0.05), ZE + 0.1, 0.3, 3.4)
ZC = ZE + 0.5 + SPIRE - 0.1
tube('crossPost', M['mmIron'], [PL.p(TX, 0.0, ZC), PL.p(TX, 0.0, ZC + 1.6)], 0.05 * S)
tube('crossBar', M['mmIron'], [PL.p(TX, -0.45, ZC + 1.1), PL.p(TX, 0.45, ZC + 1.1)], 0.05 * S)
tube('crossBar2', M['mmIron'], [PL.p(TX, -0.3, ZC + 0.6), PL.p(TX, 0.3, ZC + 0.6)], 0.04 * S)

# ------------------------------------------------------------------ the churchyard: its fence, the carved gate, the crosses
FY = -12.5
for k in range(34):
    x = -18.0 + 1.1 * k
    if abs(x - (-8.0)) < 1.6 or PL.r(x, FY) > PL.reach - 1.0:
        continue
    K.box('wood', x - 0.07, FY - 0.05, x + 0.07, FY + 0.05, -0.2, 1.3)
for xa, xb in ((-18.0, -9.6), (-6.4, 19.0)):
    for z in (0.45, 1.05):
        if PL.r(max(xa, -15.0), FY) < PL.reach:
            K.box('wood', max(xa, -14.5), FY - 0.06, min(xb, 15.0), FY + 0.06, z, z + 0.1)
GX = -8.0                                                                        # the carved gate
for sx in (-1, 1):
    K.box('wood', GX + sx * 1.35 - 0.25, FY - 0.25, GX + sx * 1.35 + 0.25, FY + 0.25, -0.2, 3.4)
    for j in range(5):                                                           # the posts' carved rope and rosettes
        K.blob('wood', GX + sx * 1.35, FY - 0.27, 0.5 + 0.55 * j, 0.14, 0.6)
K.box('wood', GX - 1.7, FY - 0.3, GX + 1.7, FY + 0.3, 3.4, 3.8)
K.prism_x('shingle', GX - 2.3, GX + 2.3, [(FY - 1.0, 3.7), (FY + 1.0, 3.7), (FY, 5.0)])
K.box('wood', GX - 1.1, FY - 0.06, GX + 1.1, FY + 0.06, -0.1, 2.2)              # the gate's boards
CROSSES = [(-13.0, 6.5), (-13.5, 2.0), (-14.0, -3.0), (-12.5, -7.0), (13.0, -6.0), (13.5, 4.5), (-11.5, 10.0), (11.5, 9.5), (14.5, -0.5), (12.0, -9.5)]
for k, (x, y) in enumerate(CROSSES):
    if PL.r(x, y) < PL.reach - 1.0:
        K.box('wood', x - 0.08, y - 0.08, x + 0.08, y + 0.08, -0.2, 1.6)
        K.box('wood', x - 0.08, y - 0.4, x + 0.08, y + 0.4, 1.1, 1.25)
        K.prism_y('shingle', y - 0.5, y + 0.5, [(x - 0.3, 1.6), (x + 0.3, 1.6), (x, 1.85)])

# ------------------------------------------------------------------ fir trees on the hill behind, people
for k, (x, y, h) in enumerate(((-16.0, 12.0, 11.0), (-10.0, 16.5, 13.0), (9.0, 15.5, 12.0), (16.0, 10.0, 10.0), (19.0, -3.0, 9.0), (2.0, 18.5, 12.0), (-20.0, 2.0, 9.5))):
    if PL.r(x, y) > PL.reach - 2.8:
        continue
    tube(f'firTrunk{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x, y, 2.0)], 0.25 * S)
    for j in range(5):
        z0 = 1.4 + (h - 1.4) * j / 5
        r = 2.4 * (1 - j / 6)
        lathe(f'fir{k}{j}', M['mmFir'], [(r * S, 0.0), (r * 0.55 * S, (h - 1.4) / 5 * 0.7 * S), (0.0, (h - 1.4) / 5 * 1.45 * S)], PL.p(x, y, z0), segs=12)
K.people([(rng.uniform(-11.0, -5.0), rng.uniform(-18.0, -14.0)) for _ in range(3)] + [(rng.uniform(-12.0, -10.0), rng.uniform(-3.0, 3.0)) for _ in range(3)],
         PL.people_scale(), seed=1720)

K.build({'logs': M['mmLogs'], 'shingle': M['mmShingle'], 'shingleV': M['mmShingleV'], 'stone': M['mmStone'], 'wood': M['mmWood'], 'dark': M['mmDark']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('maramures')

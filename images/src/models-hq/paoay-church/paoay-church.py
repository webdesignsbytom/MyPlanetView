# Paoay Church in the high-quality look (hq.py, parts.py), laid out in metres: the Church of St Augustine in
# Ilocos Norte, the Philippines, finished in 1710, the best known of the "earthquake baroque". Its thick walls of
# coral stone and brick, held up by the row of huge buttresses down each side and round the back, each stepping
# and curving in to the wall with a scroll near its top; the front of brick with its four tall pilasters, its
# arched doorway in its orders, the window and niches over it, the cornice, and the stepped gable climbing to
# its niche, finials on every step; the long roof; the three-storey coral bell tower standing apart beside it,
# its arched openings and belfry, mossy with age; the lawn and plaza, a few trees and people. The church is
# drawn a little shorter than it is.
# Run: blender -b --factory-startup -P paoay-church.py -- paoay-church-1024.png 1024 paoay-church.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material

setup(base=False)
rng = random.Random(1710)
PL = Plan(0.047, origin=(3.0, 12.0))
S = PL.S
M['pyCoral'] = cavity(ashlar('pyCoral', '#b39468', '#8f7a5c', '#8c8a62', 1.6, 0.55, S, rough=0.92), 0.04, 0.35)
M['pyCoralMoss'] = cavity(material('pyCoralMoss', '#9b8458', 0.92, vary='#5f6a3e', vary_scale=5, bump=0.5, bump_scale=200), 0.04, 0.35)
M['pyBrick'] = cavity(masonry('pyBrick', '#b0683f', '#8d7966', scale=220, rough=0.88, vary='#8f5636'), 0.03, 0.4)
M['pyTrim'] = cavity(material('pyTrim', '#a87d55', 0.85, vary='#8a6a48', vary_scale=10, bump=0.25, bump_scale=200), 0.03, 0.4)
M['pyRoof'] = banded(material('pyRoof', '#8a4b34', 0.5, vary='#6f3d2b', vary_scale=6, metallic=0.3), 'Y', 260.0, strength=0.45)
M['pyDoor'] = wood_material('pyDoor', '#6a4a30', '#4a3220')
M['pyPlaza'] = masonry('pyPlaza', '#c8bca6', '#a89c86', scale=60, rough=0.85, vary='#bdb19b')
M['pyLeaf'] = material('pyLeaf', '#3f7d34', 0.8, vary='#356d2b', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

HW = 9.5                                                                                            # the church's half width
Y0, Y1 = -8.0, 34.0                                                                                 # its front and back
ZW = 11.5                                                                                           # its walls' top


def buttress(x, y, nx, ny, w=2.6, d=4.8, h=10.4):
    """One of the great buttresses: stepping and curving in from its broad foot to the wall, a scroll near its top."""
    prof = [(-0.3, -0.2), (d, -0.2), (d, 1.4), (d - 0.4, 1.8)]
    for k in range(1, 9):
        t = k / 8
        prof.append((0.2 + (d - 0.6) * (1 - t) ** 1.25, 1.8 + (h - 2.6) * t))
    prof += [(0.6, h - 0.4), (1.1, h - 0.3), (1.1, h + 0.2), (-0.3, h + 0.2)]
    K.side_prism('coral', x, y, nx, ny, w, prof)
    K.side_prism('trim', x, y, nx, ny, w + 0.3, [(d - 0.05, 1.35), (d + 0.25, 1.35), (d + 0.25, 1.75), (d - 0.05, 1.75)])
    K.blob('moss', x + nx * (d * 0.6), y + ny * (d * 0.6), 2.6, 0.9, 0.6)
    tube(f'scroll{x:.1f}{y:.1f}', M['pyTrim'], [PL.p(x + nx * 1.0 - ny * w / 2 * 0.98, y + ny * 1.0 + nx * w / 2 * 0.98, h - 0.9),
                                                PL.p(x + nx * 1.0 + ny * w / 2 * 0.98, y + ny * 1.0 - nx * w / 2 * 0.98, h - 0.9)], 0.45 * S)


# ------------------------------------------------------------------ the plaza
ground_tile(lambda x, y: 0.0008, [M['grass'], M['pyPlaza']],          # one piece with the base: the plaza runs out over the edge
            lambda z, nz, x, y: 1 if (-20.0 <= x / S + PL.ox <= 24.0 and -24.0 <= y / S + PL.oy <= Y0 - 0.5) else 0, rings=300, segs=900)

# ------------------------------------------------------------------ the walls, their windows, the buttresses
K.box('coral', -HW, Y0 + 1.5, HW, Y1, -0.2, ZW)
K.band('trim', [(-HW, Y0 + 1.5), (HW, Y0 + 1.5), (HW, Y1), (-HW, Y1)], ZW - 0.6, ZW, 0.35)
for sx in (-1, 1):
    for k in range(7):
        y = Y0 + 1.5 + (Y1 - Y0 - 1.5) * (k + 0.5) / 7
        buttress(sx * HW, y + 2.9, sx, 0.0)
        K.window(sx * HW, y - 0.1, 6.4, 1.2, 2.2, sx, 0.0, shape='round', frame='trim', glass='dark', sill=True, bars=False)
for x in (-5.0, 0.0, 5.0):
    buttress(x, Y1, 0.0, 1.0)

# ------------------------------------------------------------------ the front: pilasters, doorway, window, niches, cornice, the stepped gable
FY = Y0
K.box('brick', -HW - 1.2, FY, HW + 1.2, FY + 1.6, -0.2, ZW + 1.0)
for u in (-HW - 0.6, -3.6, 3.6, HW + 0.6):                                                          # the four tall pilasters
    K.box('brick', u - 0.9, FY - 0.6, u + 0.9, FY + 0.05, -0.2, ZW + 0.6)
    K.box('trim', u - 1.1, FY - 0.8, u + 1.1, FY + 0.05, -0.2, 1.0)
    K.box('trim', u - 1.1, FY - 0.8, u + 1.1, FY + 0.05, ZW + 0.4, ZW + 1.0)
for sx in (-1, 1):                                                                                  # the corner buttresses of the front
    K.side_prism('coral', sx * (HW + 1.2), FY + 1.0, sx, 0.0, 2.0, [(-0.3, -0.2), (3.2, -0.2), (3.2, 1.5), (2.6, 2.0), (1.6, 7.0), (0.8, ZW), (-0.3, ZW)])
K.portal(0.0, FY, 0.0, 3.2, 5.2, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='brick', door='door', step=0.5)
K.window(0.0, FY, 7.4, 1.8, 2.4, 0.0, -1.0, shape='round', frame='trim', glass='dark', sill=True, bars=False)
for u in (-6.6, 6.6):                                                                               # the niches either side
    K.opening('trim', u, FY, 6.8, 1.9, 3.2, 0.0, -1.0, 'round', 0.15)
    K.opening('dark', u, FY, 7.0, 1.2, 2.6, 0.0, -1.0, 'round', 0.25)
K.cornice('trim', [(-HW - 1.2, FY - 0.8), (HW + 1.2, FY - 0.8), (HW + 1.2, FY + 1.6), (-HW - 1.2, FY + 1.6)], ZW + 1.5, out=0.4, h=0.6)
K.stepped_gable('brick', -HW - 0.2, FY + 0.6, HW + 0.2, FY + 0.6, ZW + 1.45, 8.6, steps=4, d0=-0.8, d1=0.8, coping='trim')
GS = (2 * HW + 0.4) / 2 / 4.5
for i in range(4):                                                                                  # a finial on every step
    for s in (-1, 1):
        u = s * (HW + 0.2 - (i + 0.5) * GS)
        z = ZW + 1.45 + (i + 1) * 8.6 / 5 + 0.25
        lathe(f'finial{i}{s}', M['pyTrim'], [(0.35 * S, 0.0), (0.35 * S, 0.3 * S), (0.18 * S, 0.5 * S), (0.24 * S, 0.9 * S), (0.0, 1.5 * S)], PL.p(u, FY - 0.25, z),
              segs=10, smooth=True)
K.opening('trim', 0.0, FY - 0.2, ZW + 4.2, 1.8, 2.6, 0.0, -1.0, 'round', 0.15)                       # the niche in the gable
K.opening('dark', 0.0, FY - 0.2, ZW + 4.4, 1.1, 2.0, 0.0, -1.0, 'round', 0.25)
lathe('topFinial', M['pyTrim'], [(0.45 * S, 0.0), (0.45 * S, 0.4 * S), (0.2 * S, 0.7 * S), (0.3 * S, 1.2 * S), (0.0, 2.2 * S)], PL.p(0.0, FY + 0.6, ZW + 1.45 + 8.85),
      segs=12, smooth=True)

# ------------------------------------------------------------------ the roof
K.prism_y('roofTile', FY + 1.5, Y1 + 0.8, [(-HW - 0.8, ZW - 0.1), (HW + 0.8, ZW - 0.1), (0.0, ZW + 5.4)])

# ------------------------------------------------------------------ the bell tower standing apart: three storeys of coral
TX, TY = 18.0, -3.0
for k, (hw, z0, z1) in enumerate(((4.2, -0.2, 7.2), (3.5, 7.2, 12.8), (2.8, 12.8, 17.6))):
    out = [(TX - hw, TY - hw), (TX + hw, TY - hw), (TX + hw, TY + hw), (TX - hw, TY + hw)]
    K.box('coral' if k else 'moss', TX - hw, TY - hw, TX + hw, TY + hw, z0 - (0.05 if k else 0.0), z1)
    K.cornice('trim', out, z1 + 0.35, out=0.45, h=0.6)
    for (x, y, nx, ny) in ((TX, TY - hw, 0.0, -1.0), (TX - hw, TY, -1.0, 0.0), (TX + hw, TY, 1.0, 0.0)):
        if k == 0:
            K.opening('trim', x, y, 0.0, 2.4, 3.6, nx, ny, 'round', 0.15)
            K.opening('dark', x, y, 0.0, 1.6, 3.1, nx, ny, 'round', 0.25)
        else:
            K.opening('trim', x, y, z0 + 1.0, 1.9, z1 - z0 - 2.2, nx, ny, 'round', 0.15)
            K.opening('dark', x, y, z0 + 1.2, 1.2, z1 - z0 - 2.6, nx, ny, 'round', 0.25)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('trim', TX + sx * hw - 0.35, TY + sy * hw - 0.35, TX + sx * hw + 0.35, TY + sy * hw + 0.35, z0, z1 - 0.3)
K.side_prism('coral', TX - 4.2, TY - 2.0, -1.0, 0.0, 2.0, [(-0.3, -0.2), (2.0, -0.2), (2.0, 1.2), (0.9, 5.0), (-0.3, 6.8)])
K.side_prism('coral', TX - 2.0, TY - 4.2, 0.0, -1.0, 2.0, [(-0.3, -0.2), (2.0, -0.2), (2.0, 1.2), (0.9, 5.0), (-0.3, 6.8)])
lathe('towerTop', M['pyCoral'], [(r * 1.41 * S, z * S) for r, z in ((2.6, 0.0), (2.6, 0.5), (2.0, 1.4), (1.0, 2.3), (0.3, 2.6), (0.0, 2.6))], (0.0, 0.0, 0.0),
      segs=4, matrix=Matrix.Translation(PL.p(TX, TY, 17.9)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
bar('cross', M['pyTrim'], PL.p(TX, TY, 20.4), PL.p(TX, TY, 22.0), 0.12 * S)
bar('crossArm', M['pyTrim'], PL.p(TX - 0.5, TY, 21.4), PL.p(TX + 0.5, TY, 21.4), 0.12 * S)

# ------------------------------------------------------------------ trees and people
LEAVES = []
for k, (x, y) in enumerate(((-17.0, 28.0), (16.0, 26.0), (22.0, 12.0))):
    if PL.r(x, y) + 4.5 < PL.reach - 0.6:
        tube(f'treeTrunk{k}', M['trunk'], [PL.p(x, y, 0.0), PL.p(x + 0.3, y, 3.2), PL.p(x - 0.3, y + 0.3, 5.5)], 0.35 * S)
        for j in range(18):
            a = rng.uniform(0.0, 6.283)
            d = rng.uniform(0.0, 3.0)
            LEAVES.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), 6.2 + rng.uniform(-1.0, 1.6)).to_tuple(), rng.uniform(1.3, 1.8) * S, 0.8))
blob_cloud('trees', M['pyLeaf'], LEAVES, subdivisions=3)
K.people([(rng.uniform(-6.0, 8.0), rng.uniform(-20.0, -11.0)) for _ in range(6)], PL.people_scale(), seed=1710)

K.build({'coral': M['pyCoral'], 'moss': M['pyCoralMoss'], 'brick': M['pyBrick'], 'trim': M['pyTrim'], 'roofTile': M['pyRoof'], 'door': M['pyDoor'],
         'dark': M['shadow']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('paoay-church')

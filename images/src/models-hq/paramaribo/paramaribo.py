# The historic inner city of Paramaribo, Suriname, in the high-quality look (hq.py, parts.py), laid out in
# metres: the Cathedral of Saints Peter and Paul, the great wooden church of the old city. Its walls of
# painted timber boards, pale yellow with white trim; the west front between its two square towers, the
# three doors, the lancets and the rose window under the gable; the towers' belfries of pointed louvred
# openings, their corner pinnacles and grey eight-sided spires with crosses; the long nave with its
# clerestory of round windows over the aisles' lean-to roofs and tall pointed windows, the apse at the
# east end; grey roofs; the lawn and the paths before it, royal palms and people. The city's wooden
# houses round it are left out.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P paramaribo.py -- paramaribo-1024.png 1024 paramaribo.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5303)
PL = Plan(0.037, origin=(0.0, 20.0))
S = PL.S
M['pmBoards'] = banded(material('pmBoards', '#eee0b4', 0.7, vary='#e3d3a4', vary_scale=24, bump=0.12, bump_scale=200), 'Z', 1.0 / (0.3 * S), strength=0.22)
M['pmTrim'] = material('pmTrim', '#f7f4ec', 0.6, vary='#eeeae0', vary_scale=20)
M['pmRoof'] = banded(material('pmRoof', '#6e7680', 0.6, vary='#636b75', vary_scale=18, bump=0.12, bump_scale=200), 'Z', 1.0 / (0.5 * S), strength=0.25)
M['pmLawn'] = material('pmLawn', '#7faa4a', 0.9, vary='#729c40', vary_scale=6, bump=0.3, bump_scale=400)
M['pmPath'] = material('pmPath', '#cfc6b4', 0.9, vary='#beb4a0', vary_scale=30, bump=0.4, bump_scale=300)
M['pmPalm'] = material('pmPalm', '#4f8a36', 0.8, vary='#457a2f', vary_scale=14, bump=0.3, bump_scale=90)
M['pmTrunk'] = material('pmTrunk', '#9a8f80', 0.85, vary='#8a8072', vary_scale=20, bump=0.3, bump_scale=200)


def H(x, y):
    return 0.3 * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if (abs(mx) < 5.0 and my < 0.0) or (-15.5 < my < -13.0) or (my < 1.0 and abs(mx) < 13.0 and my > -6.0):
        return 1
    return 0


land = ground_tile(H, [M['pmLawn'], M['pmPath']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
Z0 = 0.3

# ------------------------------------------------------------------ the body: nave, clerestory, aisles, apse
Y0, Y1 = 3.0, 52.0                     # the nave behind the towers
NX, AX = 6.0, 11.5                     # the nave's and the aisles' half widths
ZA, ZC, ZR = 8.0, 16.0, 22.5           # the aisles' eaves, the clerestory's eaves, the ridge
K.box('wall', -AX, Y0, AX, Y1, Z0 - 0.4, Z0 + ZA)
K.box('wall', -NX, Y0, NX, Y1, Z0 - 0.4, Z0 + ZC)
K.prism_y('wall', Y0, Y1, [(-NX, Z0 + ZC - 0.05), (NX, Z0 + ZC - 0.05), (0.0, Z0 + ZR - 0.15)])
K.prism_y('roof', Y0 - 0.3, Y1 + 0.6, [(-NX - 0.8, Z0 + ZC - 0.4), (0.0, Z0 + ZR), (NX + 0.8, Z0 + ZC - 0.4),
                                       (NX + 0.8, Z0 + ZC - 0.1), (0.0, Z0 + ZR + 0.35), (-NX - 0.8, Z0 + ZC - 0.1)])
for sx in (-1, 1):
    K.prism_y('roof', Y0 + 0.2, Y1 + 0.4, [(sx * (AX + 0.8), Z0 + ZA - 0.4), (sx * (NX - 0.05), Z0 + ZC - 3.2),
                                           (sx * (NX - 0.05), Z0 + ZC - 2.9), (sx * (AX + 0.8), Z0 + ZA - 0.1)])
    K.box('trim', sx * AX - 0.25, Y0, sx * AX + 0.25, Y1, Z0 - 0.4, Z0 + 0.6)
    K.box('trim', sx * NX - 0.2, Y0, sx * NX + 0.2, Y1, Z0 + ZC - 0.5, Z0 + ZC)
    for k in range(9):
        y = Y0 + 4.0 + k * 5.4
        K.window(sx * AX, y, Z0 + 1.6, 1.7, 4.6, float(sx), 0.0, shape='pointed', frame='trim', glass='glass', bars=False, sill=True)
        K.opening('trim', sx * NX, y, Z0 + 12.0, 1.9, 1.9, float(sx), 0.0, 'round', 0.26)
        K.opening('glass', sx * NX, y, Z0 + 12.3, 1.3, 1.3, float(sx), 0.0, 'round', 0.32)
        K.relief('trim', sx * AX, y + 2.7, float(sx), 0.0, -0.1, 0.25, [(-0.3, Z0), (0.3, Z0), (0.3, Z0 + ZA - 0.2), (-0.3, Z0 + ZA - 0.2)])
K.apse(0.0, Y1, 6.0, ZC - 2.0, 4.5, 90.0, wall='wall', roof='roof', trim='trim', recess='shade', sides=5, windows=(-50.0, 0.0, 50.0), plinth=0.6)

# ------------------------------------------------------------------ the west front between the towers
FX, FZ, FG = 5.5, 18.0, 24.5
K.box('wall', -FX, -0.5, FX, Y0 + 0.2, Z0 - 0.4, Z0 + FZ)
K.prism_y('wall', -0.5, Y0 + 0.2, [(-FX, Z0 + FZ - 0.05), (FX, Z0 + FZ - 0.05), (0.0, Z0 + FG)])
K.box('trim', -0.25, -0.8, 0.25, -0.3, Z0 + FG - 0.6, Z0 + FG + 1.6)
K.box('trim', -0.8, -0.8, 0.8, -0.3, Z0 + FG + 0.75, Z0 + FG + 1.05)
K.relief('trim', 0.0, -0.5, 0.0, -1.0, -0.1, 0.3, [(-FX, Z0 + FZ - 0.5), (FX, Z0 + FZ - 0.5), (FX, Z0 + FZ - 0.05), (-FX, Z0 + FZ - 0.05)])
K.rose(0.0, -0.5, Z0 + 14.0, 2.4, 0.0, -1.0, M['pmTrim'], M['glass'], spokes=12, name='rose')
for u in (-2.6, 0.0, 2.6):
    K.window(u, -0.5, Z0 + 7.4, 1.2, 3.6 if u else 4.2, 0.0, -1.0, shape='pointed', frame='trim', glass='glass', bars=False, sill=False)
K.portal(0.0, -0.5, Z0, 3.0, 5.4, 0.0, -1.0, orders=2, shape='pointed', frame='trim', inner='shade', door='door', gable=1.6)
K.box('trim', -FX - 0.2, -0.9, FX + 0.2, 0.0, Z0 - 0.4, Z0 + 0.5)

# ------------------------------------------------------------------ the two towers: belfries, pinnacles, spires
TW, TY0, TY1 = 3.3, -2.8, 3.8
ZT, ZB = 26.0, 32.5
for sx in (-1, 1):
    cx = sx * (FX + TW)
    K.box('wall', cx - TW, TY0, cx + TW, TY1, Z0 - 0.4, Z0 + ZB)
    cy = (TY0 + TY1) / 2
    out = [(cx - TW, TY0), (cx + TW, TY0), (cx + TW, TY1), (cx - TW, TY1)]
    for z in (8.6, 17.6, ZT):
        K.band('trim', out, Z0 + z - 0.45, Z0 + z, 0.25)
    K.band('trim', out, Z0 + ZB - 0.6, Z0 + ZB, 0.4)
    K.band('trim', out, Z0 - 0.4, Z0 + 0.5, 0.2)
    for ux in (-1, 1):
        K.box('trim', cx + ux * TW - 0.35, TY0 - 0.05, cx + ux * TW + 0.35, TY0 + 0.3, Z0, Z0 + ZB - 0.6)
    K.portal(cx, TY0, Z0, 2.0, 4.0, 0.0, -1.0, orders=1, shape='pointed', frame='trim', inner='shade', door='door')
    K.window(cx, TY0, Z0 + 10.0, 1.3, 4.0, 0.0, -1.0, shape='pointed', frame='trim', glass='glass', bars=False, sill=True)
    K.window(cx + sx * TW, cy, Z0 + 10.0, 1.3, 4.0, float(sx), 0.0, shape='pointed', frame='trim', glass='glass', bars=False, sill=True)
    for u in (-1.2, 1.2):
        for x, y, nx, ny in ((cx + u, TY0, 0, -1), (cx + sx * TW, cy + u, sx, 0)):
            K.opening('trim', x, y, Z0 + ZT + 0.6, 1.7, 4.8, float(nx), float(ny), 'pointed', 0.24)
            K.opening('shade', x, y, Z0 + ZT + 0.9, 1.15, 4.2, float(nx), float(ny), 'pointed', 0.3)
    for px in (cx - TW + 0.4, cx + TW - 0.4):
        for py in (TY0 + 0.4, TY1 - 0.4):
            K.pinnacle(px, py, Z0 + ZB, 3.2, 0.7, shaft='trim', top='roof')
    K.spire(cx, cy, Z0 + ZB, TW * 0.92, 15.0, M['pmRoof'], sides=8, finial='cross', finial_mat=M['iron'])

# ------------------------------------------------------------------ royal palms, people
for k, (x, y) in enumerate(((-17.0, -6.0), (17.0, -6.0), (-17.0, 8.0), (17.0, 14.0), (-17.0, 24.0), (-26.0, -10.0))):
    if PL.r(x, y) < PL.reach - 3.0:
        K.palm(x, y, rng.uniform(14.0, 17.0), Z0, name=f'palm{k}')
K.people([(rng.uniform(-6.0, 6.0), rng.uniform(-12.0, -4.0), Z0) for _ in range(6)] + [(rng.uniform(-14.0, 14.0), rng.uniform(-15.0, -13.5), Z0) for _ in range(4)],
         PL.people_scale(), seed=5303)

K.build({'wall': M['pmBoards'], 'trim': M['pmTrim'], 'roof': M['pmRoof'], 'glass': M['glass'], 'shade': M['shadow'], 'door': M['door'],
         'dark': M['shadow'], 'recess': M['shadow'], 'stone': M['pmTrim'], 'palm': M['pmPalm'], 'trunk': M['pmTrunk']})

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('paramaribo')

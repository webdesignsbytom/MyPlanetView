# Lednice Castle, Moravia, in the high-quality look (hq.py, parts.py), laid out in metres: the garden front
# of the chateau rebuilt in the English Tudor Gothic of the 1850s. Its cream rendered walls with white
# stone dressings; the long middle range of two tall storeys, its bays divided by buttresses that rise
# through the pierced parapet as crocketed pinnacles; the projecting middle with its octagonal corner
# turrets, the great traceried window over the three-arched loggia, its battlements; the end pavilions
# with their steep traceried gables; the square tower behind; the steep slate roofs. Beside it the
# glasshouse: the long iron palm house, its curved glass roof on white ribs. The lawn and gravel walks
# of the garden in front, clipped yews, trees, people. The riding school, the park's minaret and the
# courtyard behind are left out.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P lednice.py -- lednice-1024.png 1024 lednice.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5306)
PL = Plan(0.028, origin=(13.0, 0.0))
S = PL.S
M['ldWall'] = material('ldWall', '#e6d8b9', 0.85, vary='#dccdac', vary_scale=24, bump=0.12, bump_scale=200)
M['ldStone'] = material('ldStone', '#f1ebdd', 0.75, vary='#e6dfcf', vary_scale=20, bump=0.1, bump_scale=200)
M['ldSlate'] = banded(material('ldSlate', '#555b66', 0.6, vary='#4c525c', vary_scale=14, bump=0.15, bump_scale=200), 'Z', 1.0 / (0.35 * S), strength=0.25)
M['ldIron'] = material('ldIron', '#e4e7e2', 0.5, vary='#d9ddd7', vary_scale=20, metallic=0.2)
M['ldGlass'] = material('ldGlass', '#9fc4c8', 0.08, vary='#b2d2d4', vary_scale=6, coat=0.6)
M['ldLawn'] = material('ldLawn', '#78a548', 0.9, vary='#6c9840', vary_scale=8, bump=0.25, bump_scale=200)
M['ldGravel'] = material('ldGravel', '#d8cdb4', 0.92, vary='#cbbfa4', vary_scale=30, bump=0.4, bump_scale=400)
M['ldYew'] = material('ldYew', '#3f6b34', 0.85, vary='#365e2d', vary_scale=10, bump=0.3, bump_scale=90)
M['ldDoor'] = material('ldDoor', '#5a3d2a', 0.7)
Z0 = 0.16                                   # the garden's level, metres over the base


def on_gravel(mx, my):
    """The terrace walk along the front, the middle walk down the garden, the walk to the glasshouse."""
    return (-17.0 < my < -12.0 and -34.0 < mx < 62.0) or (abs(mx) < 2.6 and my < -12.0) or (30.0 < mx < 60.0 and -9.0 < my < -6.0)


land = ground_tile(lambda x, y: Z0 * S, [M['ldLawn'], M['ldGravel']],
                   lambda z, nz, x, y: 1 if on_gravel(x / S + PL.ox, y / S + PL.oy) else 0, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the middle range: two tall storeys, buttresses rising as pinnacles
X1, YF, YB = 22.0, -6.0, 14.0               # its half length, its front and back
ZE = Z0 + 15.0                              # the parapet's foot
K.box('wall', -X1, YF, X1, YB, Z0 - 0.4, ZE)
OUT_MID = [(-X1, YF), (X1, YF), (X1, YB), (-X1, YB)]
K.band('stone', OUT_MID, Z0 - 0.4, Z0 + 0.9, 0.25)
K.string_course('stone', OUT_MID, Z0 + 6.4, out=0.25, h=0.4)
K.band('stone', OUT_MID, ZE - 0.5, ZE, 0.35)
K.hip('slate', -X1 - 0.4, YF - 0.4, X1 + 0.4, YB + 0.4, ZE, 8.5, over=0.0)
BAYS = [-19.25, -13.75, -9.5, 9.5, 13.75, 19.25]
for x in BAYS:
    K.gothic_window(x, YF, Z0 + 2.0, 2.2, 3.4, 0.0, -1.0, lights=2, frame='stone', glass='glass')
    K.gothic_window(x, YF, Z0 + 8.2, 2.2, 4.6, 0.0, -1.0, lights=2, frame='stone', glass='glass')
for x in (-X1, -16.5, -11.75, 11.75, 16.5, X1):
    K.buttress(x, YF, 0.0, -1.0, 1.1, 1.2, 15.0, steps=2, role='stone', z0=Z0 - 0.2)
    K.pinnacle(x, YF - 0.45, ZE - 0.2, 4.6, 1.0, shaft='stone', top='stone', crockets='stone')
for x0, x1 in ((-X1, -7.5), (7.5, X1)):
    K.parapet([(x0, YF - 0.15), (x1, YF - 0.15)], ZE, h=1.3, spacing=0.9, role='stone')

# ------------------------------------------------------------------ the projecting middle: corner turrets, battlements, the great window, the loggia
PX, PY = 7.0, -10.5
ZP = Z0 + 18.0
K.box('wall', -PX, PY, PX, YF + 0.2, Z0 - 0.4, ZP)
K.band('stone', [(-PX, PY), (PX, PY), (PX, YF), (-PX, YF)], Z0 - 0.4, Z0 + 0.9, 0.25)
K.band('stone', [(-PX, PY), (PX, PY), (PX, YF), (-PX, YF)], ZP - 0.6, ZP, 0.4)
K.merlons([(-PX, PY), (PX, PY), (PX, YF), (-PX, YF)], ZP, closed=False, w=0.9, h=1.3, step=1.6, depth=0.6, role='stone')
K.box('slate', -PX + 0.6, PY + 0.6, PX - 0.6, YF, ZP - 0.4, ZP + 0.2)
K.gothic_window(0.0, PY, Z0 + 7.4, 5.2, 8.6, 0.0, -1.0, lights=4, frame='stone', glass='glass')
for x in (-4.4, 0.0, 4.4):
    K.opening('stone', x, PY, Z0 - 0.1, 3.4, 5.4, 0.0, -1.0, 'pointed', 0.25)
    K.opening('shade', x, PY, Z0, 2.8, 4.9, 0.0, -1.0, 'pointed', 1.6)
K.opening('door', 0.0, PY + 1.6, Z0, 1.8, 3.4, 0.0, -1.0, 'pointed', 0.3)
for sx in (-1, 1):
    tx, ty = sx * PX, PY
    octa = [(tx + 1.5 * math.cos(math.pi * (k + 0.5) / 4), ty + 1.5 * math.sin(math.pi * (k + 0.5) / 4)) for k in range(8)]
    K.solid('wall', octa, Z0 - 0.4, ZP + 3.0)
    K.band('stone', octa, ZP + 2.4, ZP + 3.0, 0.25)
    K.band('stone', octa, Z0 - 0.4, Z0 + 0.9, 0.2)
    K.string_course('stone', octa, Z0 + 6.4, out=0.2, h=0.4)
    K.merlons(octa, ZP + 3.0, closed=True, w=0.55, h=0.9, step=1.1, depth=0.45, role='stone')
    K.spire(tx, ty, ZP + 3.0, 1.05, 5.0, M['ldStone'], sides=8, finial='ball', finial_mat=M['ldStone'], name=f'turretSpire{sx}')
    for z in (Z0 + 3.0, Z0 + 9.5, Z0 + 14.5):
        K.window(tx + sx * 1.06, ty - 1.06, z, 0.6, 1.8, 0.707 * sx, -0.707, shape='pointed', frame='stone', glass='glass', sill=False, bars=False)

# ------------------------------------------------------------------ the end pavilions: taller, with steep traceried gables to the garden
QX0, QX1, QY = 22.0, 30.0, -9.0
ZQ = Z0 + 17.0
for sx in (-1, 1):
    x0, x1 = sorted((sx * QX0, sx * QX1))
    cx = (x0 + x1) / 2
    K.box('wall', x0, QY, x1, YB + 1.0, Z0 - 0.4, ZQ)
    OUTQ = [(x0, QY), (x1, QY), (x1, YB + 1.0), (x0, YB + 1.0)]
    K.band('stone', OUTQ, Z0 - 0.4, Z0 + 0.9, 0.25)
    K.string_course('stone', OUTQ, Z0 + 6.4, out=0.25, h=0.4)
    K.band('stone', OUTQ, ZQ - 0.5, ZQ, 0.35)
    K.hip('slate', x0 - 0.4, QY + 3.0, x1 + 0.4, YB + 1.4, ZQ, 9.0, over=0.0)
    # the gable to the garden, its coping and pinnacles, the roof behind it
    K.prism_y('wall', QY, QY + 4.0, [(x0, ZQ), (x1, ZQ), (cx, ZQ + 8.0)])
    K.prism_y('stone', QY - 0.3, QY + 0.4, [(x0 - 0.35, ZQ - 0.2), (x0 + 0.35, ZQ - 0.2), (cx, ZQ + 7.5), (x1 - 0.35, ZQ - 0.2), (x1 + 0.35, ZQ - 0.2), (cx, ZQ + 8.6)])
    K.prism_x('slate', x0 - 0.3, x1 + 0.3, [(QY + 0.4, ZQ + 0.6), (QY + 4.5, ZQ + 8.9), (QY + 8.0, ZQ + 0.6)])
    for px in (x0, x1):
        K.buttress(px, QY, 0.0, -1.0, 1.1, 1.0, 17.0, steps=2, role='stone', z0=Z0 - 0.2)
        K.pinnacle(px, QY - 0.4, ZQ - 0.2, 4.4, 1.0, shaft='stone', top='stone', crockets='stone')
    K.pinnacle(cx, QY - 0.1, ZQ + 7.8, 3.6, 0.8, shaft='stone', top='stone', crockets='stone')
    K.gothic_window(cx, QY, Z0 + 2.0, 2.6, 3.4, 0.0, -1.0, lights=2, frame='stone', glass='glass')
    K.gothic_window(cx, QY, Z0 + 8.0, 3.4, 6.2, 0.0, -1.0, lights=3, frame='stone', glass='glass')
    K.window(cx, QY, ZQ + 1.6, 1.4, 2.8, 0.0, -1.0, shape='pointed', frame='stone', glass='glass', sill=False, bars=False)
    xe = sx * QX1
    for y in (-3.0, 4.5, 11.0):
        K.gothic_window(xe, y, Z0 + 2.0, 2.0, 3.2, float(sx), 0.0, lights=2, frame='stone', glass='glass')
        K.gothic_window(xe, y, Z0 + 8.2, 2.0, 4.4, float(sx), 0.0, lights=2, frame='stone', glass='glass')
    for k in range(2):
        K.chimney(cx + (k - 0.5) * 4.0, YB - 2.0, ZQ + 4.0, 5.5, w=1.0, role='stone', cap='stone')

# ------------------------------------------------------------------ the square tower behind, its corner turrets and battlements
TX0, TX1, TY0, TY1 = -17.0, -10.0, 6.0, 13.0
ZT = Z0 + 31.0
K.box('wall', TX0, TY0, TX1, TY1, ZE - 1.0, ZT)
OUTT = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.string_course('stone', OUTT, ZE + 6.5, out=0.25, h=0.4)
K.band('stone', OUTT, ZT - 0.7, ZT, 0.4)
K.merlons(OUTT, ZT, closed=True, w=0.9, h=1.3, step=1.6, depth=0.6, role='stone')
for z in (ZE + 3.0, ZE + 9.5):
    K.gothic_window((TX0 + TX1) / 2, TY0, z, 1.8, 3.6, 0.0, -1.0, lights=2, frame='stone', glass='glass')
    K.gothic_window(TX0, (TY0 + TY1) / 2, z, 1.8, 3.6, -1.0, 0.0, lights=2, frame='stone', glass='glass')
for x, y in OUTT:
    K.pinnacle(x, y, ZT - 0.3, 4.2, 1.1, shaft='stone', top='stone', crockets='stone')
K.box('slate', TX0 + 0.7, TY0 + 0.7, TX1 - 0.7, TY1 - 0.7, ZT - 0.4, ZT + 0.2)

# ------------------------------------------------------------------ the glasshouse: the long palm house, its curved glass roof on white iron ribs
GX0, GX1, GYF, GYB = 31.0, 59.0, -5.0, 7.0
GZ = 9.5
K.box('wall', GX0, GYB - 0.8, GX1, GYB, Z0 - 0.4, Z0 + GZ + 0.6)
K.box('stone', GX0, GYF - 0.4, GX1, GYB, Z0 - 0.4, Z0 + 0.8)


def curve(t):
    """The glass roof's section: from the low front up and over to the back wall (y, z), t 0..1."""
    a = t * math.pi / 2
    return GYF + (GYB - 0.8 - GYF) * (1 - math.cos(a)), Z0 + 3.2 + (GZ - 3.2) * math.sin(a)


SECTION = [(GYF, Z0 + 0.8)] + [curve(k / 16) for k in range(17)] + [(GYB - 0.8, Z0 + 0.8)]
K.prism_x('glazing', GX0, GX1, SECTION)
for k in range(int((GX1 - GX0) / 1.75) + 1):
    x = GX0 + k * (GX1 - GX0) / int((GX1 - GX0) / 1.75)
    pts = [(GYF - 0.05, Z0 + 0.8)] + [curve(j / 8) for j in range(9)]
    for (ya, za), (yb, zb) in zip(pts, pts[1:]):
        bar(f'rib{k}_{ya:.1f}', M['ldIron'], PL.p(x, ya - 0.06, za + 0.05), PL.p(x, yb - 0.06, zb + 0.05), 0.22 * S)
for t in (0.0, 0.45, 0.8):
    y, z = curve(t)
    bar(f'purlin{t}', M['ldIron'], PL.p(GX0, y - 0.07, z + 0.06), PL.p(GX1, y - 0.07, z + 0.06), 0.18 * S)
K.box('iron', GX0 - 0.3, GYF - 0.5, GX0 + 0.3, GYB, Z0 + 0.8, Z0 + GZ + 0.8)
K.box('iron', GX1 - 0.3, GYF - 0.5, GX1 + 0.3, GYB, Z0 + 0.8, Z0 + GZ + 0.8)
# the palms and greenery inside, seen through the glass
for k in range(7):
    K.blob('yew', GX0 + 2.5 + k * 3.8, 1.6 + rng.uniform(-1.0, 1.0), Z0 + 2.2 + rng.uniform(0.0, 1.5), 1.9)

# ------------------------------------------------------------------ the garden: clipped yews along the walks, trees round the edge
for x in (-30.0, -24.0, -18.0, -12.0, -6.0, 6.0, 12.0, 18.0, 24.0, 30.0):
    p = PL.p(x, -18.4, Z0)
    lathe(f'yew{x}', M['ldYew'], [(0.9 * S, 0.0), (0.95 * S, 0.6 * S), (0.55 * S, 2.6 * S), (0.0, 3.6 * S)], p, segs=14, smooth=True)
for x in (-4.6, 4.6):
    for y in (-22.0, -28.0, -34.0):
        lathe(f'yewWalk{x}_{y}', M['ldYew'], [(0.8 * S, 0.0), (0.85 * S, 0.5 * S), (0.5 * S, 2.2 * S), (0.0, 3.1 * S)], PL.p(x, y, Z0), segs=14, smooth=True)
for k, (x, y, h, r) in enumerate(((-33.0, 10.0, 0.26, 0.1), (-32.0, -6.0, 0.22, 0.09), (-26.0, 22.0, 0.24, 0.1), (56.0, 14.0, 0.24, 0.1),
                                  (40.0, 18.0, 0.22, 0.1), (-26.0, -26.0, 0.2, 0.09))):
    p = PL.p(x, y, Z0)
    tree(f'tree{k}', p.x, p.y, h=h, r=r, z=p.z)
K.people([(rng.uniform(-28.0, 50.0), rng.uniform(-16.5, -12.5), Z0) for _ in range(7)] + [(rng.uniform(-2.0, 2.0), rng.uniform(-36.0, -20.0), Z0) for _ in range(3)],
         PL.people_scale(), seed=5306)

K.build({'wall': M['ldWall'], 'stone': M['ldStone'], 'slate': M['ldSlate'], 'glass': M['window'], 'shade': M['shadow'],
         'door': M['ldDoor'], 'glazing': M['ldGlass'], 'iron': M['ldIron'], 'yew': M['ldYew'], 'brick': M['ldStone'], 'trim': M['ldStone']})

# turned so the garden front faces the camera
R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('lednice')

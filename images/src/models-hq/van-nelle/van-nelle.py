# The Van Nelle Factory in Rotterdam, in the high-quality look (hq.py, parts.py), laid out in metres (drawn
# shorter than it is): the daylight factory's three blocks stepping down from the tobacco factory's eight
# storeys to the coffee's six and the tea's four, wrapped in glass curtain walls between white floor bands,
# their thin steel mullions and transoms, the mushroom columns showing through the glass; the stair tower,
# the lift houses and the round glass tea room on the tobacco factory's roof; the VAN NELLE sign on its
# frame; the glazed conveyor bridges slanting down across the yard to the dispatch building, and the quay
# on the Schie with a barge. Round it the yard's road, paving and the grass along the quay.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P van-nelle.py -- van-nelle-1024.png 1024 van-nelle.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1931)
PL = Plan(0.0356, origin=(-1.0, 4.0))
S = PL.S

M['vnGlass'] = material('vnGlass', '#5a7686', 0.14, vary='#668494', vary_scale=3, coat=0.5)
M['vnGhost'] = material('vnGhost', '#8296a1', 0.25, vary='#899ca7', vary_scale=3, coat=0.4)
M['vnWhite'] = cavity(material('vnWhite', '#efefea', 0.55, vary='#e6e6e0', vary_scale=14, bump=0.04, bump_scale=220), 0.02, 0.55)
M['vnFrame'] = material('vnFrame', '#d5d9d8', 0.4, metallic=0.3)
M['vnRoof'] = material('vnRoof', '#a9a69e', 0.9, vary='#9f9c94', vary_scale=20, bump=0.2, bump_scale=200)
M['vnDark'] = material('vnDark', '#33383c', 0.7)
M['vnDoor'] = material('vnDoor', '#47535a', 0.6)
M['vnIron'] = material('vnIron', '#3a3f43', 0.5, metallic=0.5)
M['vnHull'] = material('vnHull', '#2f3b45', 0.5)
M['vnCargo'] = material('vnCargo', '#6c6458', 0.9)
M['vnQuay'] = ashlar('vnQuay', '#a29d93', '#87827a', '#99948a', 1.2, 0.6, S)
M['vnRoad'] = material('vnRoad', '#5d5f61', 0.9, vary='#55575a', vary_scale=30, bump=0.2, bump_scale=300)
M['vnPave'] = ashlar('vnPave', '#b9b4aa', '#9c978e', '#b1aca2', 0.8, 0.8, S)
M['vnGrass'] = material('vnGrass', '#6e9f46', 0.9, vary='#62923f', vary_scale=12, bump=0.3, bump_scale=200)
M['vnWater'] = material('vnWater', '#4f7f8c', 0.1, vary='#5a8a97', vary_scale=4, coat=0.8, bump=0.06, bump_scale=40)
M['vnSoil'] = material('vnSoil', '#6e5640', 0.95, vary='#7a6249', vary_scale=12, bump=0.4, bump_scale=120)
M['vnSideSand'] = cavity(banded(material('vnSideSand', '#c2a67a', 0.9, vary='#b5996c', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['vnClay'] = banded(material('vnClay', '#a07c5a', 0.92, vary='#926f4f', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

FL = 4.0                                         # a storey
FY0, FY1 = 8.0, 28.0                             # the factory's front and back
BLOCKS = [(-33.0, -10.0, 8), (-10.0, 12.0, 6), (12.0, 30.0, 4)]     # tobacco, coffee, tea: x0, x1, storeys
DISPATCH = (-22.0, -15.0, 24.0, -4.0, 3)
QY, WZ = -22.0, -1.6                             # the quay's edge and the canal's level


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the ground: the yard's road and paving, the grass by the quay, the canal
def gh(X, Y):
    return WZ * smooth(QY, QY - 0.4, Y)


NAMES = ['vnPave', 'vnRoad', 'vnGrass', 'vnWater', 'vnSoil', 'vnSideSand', 'vnClay']
PAVE, ROAD, GRASS, WATER, SOIL, SIDESAND, CLAY = range(len(NAMES))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < QY - 0.2:
        return WATER
    if -3.0 < Y < 7.0 or abs(X - 34.0) < 3.5 and Y > -3.0:
        return ROAD
    if QY < Y < -17.5:
        return GRASS if (X + 40.0) % 9.0 > 1.6 else PAVE
    return PAVE


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SIDESAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def curtain(ax, ay, bx, by, storeys, mullion=1.45, columns=6.0):
    """A glass curtain wall's face from (ax, ay) to (bx, by), its outward normal to the right: steel
    mullions and transoms over the glass, and the mushroom columns behind it showing through."""
    length = math.hypot(bx - ax, by - ay)
    ex, ey = (bx - ax) / length, (by - ay) / length
    nx, ny = ey, -ex
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    top = storeys * FL
    n = max(1, int(length / mullion))
    for k in range(1, n):
        u = -length / 2 + length * k / n
        K.relief('frame', cx, cy, nx, ny, -0.05, 0.09, [(u - 0.05, 0.0), (u + 0.05, 0.0), (u + 0.05, top), (u - 0.05, top)])
    m = max(1, int(round(length / columns)))
    for f in range(storeys):
        z0 = f * FL
        K.relief('frame', cx, cy, nx, ny, -0.05, 0.07, [(-length / 2, z0 + 2.55), (length / 2, z0 + 2.55), (length / 2, z0 + 2.62), (-length / 2, z0 + 2.62)])
        for k in range(1, m):
            u = -length / 2 + length * k / m
            K.relief('ghost', cx, cy, nx, ny, -0.05, 0.02, [(u - 0.3, z0 + 0.8), (u + 0.3, z0 + 0.8), (u + 0.3, z0 + 3.0), (u + 0.95, z0 + 3.6),
                                                             (u - 0.95, z0 + 3.6), (u - 0.3, z0 + 3.0)])


def block(x0, y0, x1, y1, storeys, faces):
    """A block of the factory: its glass, a white band at every floor, its roof and parapet."""
    top = storeys * FL
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('glass', x0, y0, x1, y1, -0.3, top)
    for f in range(storeys + 1):
        z = f * FL
        K.band('white', out, max(-0.3, z - 0.25), z + 0.8 if f < storeys else z + 1.1, 0.16)
    K.box('roof', x0 + 0.1, y0 + 0.1, x1 - 0.1, y1 - 0.1, top - 0.2, top + 0.15)
    K.band('frame', [(x0 + 0.05, y0 + 0.05), (x1 - 0.05, y0 + 0.05), (x1 - 0.05, y1 - 0.05), (x0 + 0.05, y1 - 0.05)], top + 1.05, top + 1.25, -0.08)
    for face in faces:
        curtain(*face, storeys)
    return top


# ------------------------------------------------------------------ the factory: tobacco, coffee, tea
tops = []
for k, (x0, x1, storeys) in enumerate(BLOCKS):
    faces = [(x0, FY0, x1, FY0)]
    if k == 0:
        faces.append((x0, FY1, x0, FY0))
    tops.append(block(x0, FY0, x1, FY1, storeys, faces))
    for x in (x0 + 4.0, x1 - 4.0):
        K.opening('door', x, FY0, 0.0, 3.2, 3.4, 0.0, -1.0, 'rect', 0.36)
# the stair tower at the tobacco factory's corner, the lift houses, the tea room
TX0, TX1, TY0, TY1 = -33.6, -28.0, FY1 - 7.5, FY1 - 1.5
K.box('glass', TX0, TY0, TX1, TY1, -0.3, tops[0] + 4.0)
K.band('white', [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)], tops[0] + 3.4, tops[0] + 4.3, 0.15)
K.box('roof', TX0 + 0.05, TY0 + 0.05, TX1 - 0.05, TY1 - 0.05, tops[0] + 3.8, tops[0] + 4.15)
curtain(TX0, TY1, TX0, TY0, 9, mullion=1.2, columns=20.0)
for bx0, by0, bx1, by1, h, top in ((-14.0, 20.0, -10.5, 25.0, 3.6, tops[0]), (4.0, 20.0, 8.0, 25.0, 3.6, tops[1]), (22.0, 20.0, 26.0, 25.0, 3.2, tops[2])):
    K.box('white', bx0, by0, bx1, by1, top, top + h)
    K.box('roof', bx0 - 0.15, by0 - 0.15, bx1 + 0.15, by1 + 0.15, top + h - 0.05, top + h + 0.25)
TRX, TRY, TZ = -21.0, 17.0, tops[0]
cylinder('teaBase', M['vnWhite'], 3.6 * S, 0.9 * S, PL.p(TRX, TRY, TZ - 0.1), segs=48)
cylinder('teaGlass', M['vnGlass'], 4.4 * S, 3.0 * S, PL.p(TRX, TRY, TZ + 0.8), segs=48)
cylinder('teaRoof', M['vnWhite'], 5.2 * S, 0.45 * S, PL.p(TRX, TRY, TZ + 3.75), segs=48)
for k in range(24):
    a = 2 * math.pi * k / 24
    K.box('frame', TRX + 4.42 * math.cos(a) - 0.06, TRY + 4.42 * math.sin(a) - 0.06, TRX + 4.42 * math.cos(a) + 0.06, TRY + 4.42 * math.sin(a) + 0.06, TZ + 0.8, TZ + 3.8)
annulus('teaRail', M['vnFrame'], 4.45 * S, 4.38 * S, PL.p(0, 0, TZ + 2.2).z, PL.p(0, 0, TZ + 2.28).z, segs=48, center=PL.xy(TRX, TRY))

# the VAN NELLE sign on its frame over the coffee factory's front
SX, SY, SZ = 1.0, FY0 + 2.0, tops[1] + 1.2
for x in (SX - 9.0, SX - 3.0, SX + 3.0, SX + 9.0):
    K.box('iron', x - 0.1, SY - 0.1, x + 0.1, SY + 0.1, tops[1], SZ + 2.6)
K.box('iron', SX - 9.6, SY + 0.05, SX + 9.6, SY + 0.2, SZ - 0.15, SZ)
cu = bpy.data.curves.new('sign', 'FONT')
cu.body = 'VAN NELLE'
cu.size = 2.9 * S
cu.extrude = 0.12 * S
cu.align_x = 'CENTER'
sign = bpy.data.objects.new('sign', cu)
bpy.context.scene.collection.objects.link(sign)
sign.data.materials.append(M['vnWhite'])
sign.rotation_euler = (math.pi / 2, 0.0, 0.0)
sign.location = PL.p(SX, SY - 0.2, SZ)

# ------------------------------------------------------------------ the dispatch building and the conveyor bridges slanting across the yard
dx0, dy0, dx1, dy1, ds = DISPATCH
block(dx0, dy0, dx1, dy1, ds, [(dx0, dy0, dx1, dy0), (dx0, dy1, dx0, dy0)])
for x in (-16.0, -6.0, 4.0, 14.0):
    K.opening('door', x, dy0, 0.0, 3.6, 3.6, 0.0, -1.0, 'rect', 0.36)


def bridge(x, za, zb, w=2.6, h=3.0):
    """A glazed conveyor bridge from the factory's front (za) down to the dispatch building (zb)."""
    ya, yb = FY0 + 0.3, dy1 - 0.3
    bm = K.bm('glass')
    add_prism(bm, [bm.verts.new(PL.p(x + sx * w / 2, ya, za + sz * h)) for sx, sz in ((-1, 0), (1, 0), (1, 1), (-1, 1))],
              [bm.verts.new(PL.p(x + sx * w / 2, yb, zb + sz * h)) for sx, sz in ((-1, 0), (1, 0), (1, 1), (-1, 1))])
    for z0, z1 in ((-0.25, 0.05), (h - 0.05, h + 0.2)):
        bm = K.bm('white')
        add_prism(bm, [bm.verts.new(PL.p(x + sx * (w / 2 + 0.06), ya, za + z)) for sx, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))],
                  [bm.verts.new(PL.p(x + sx * (w / 2 + 0.06), yb, zb + z)) for sx, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))])
    n = int((ya - yb) / 1.3)
    for k in range(1, n):
        t = k / n
        y, z = ya + (yb - ya) * t, za + (zb - za) * t
        for s in (-1, 1):
            K.box('frame', x + s * w / 2 - 0.06, y - 0.06, x + s * w / 2 + 0.06, y + 0.06, z, z + h)


for x, za, zb in ((-20.0, 21.0, 8.4), (-2.0, 17.0, 8.4), (16.0, 12.0, 8.4)):
    bridge(x, za, zb)

# ------------------------------------------------------------------ the quay on the Schie, a barge, trees, lamps and people
K.clipped('quay', [(-60.0, QY - 0.5), (60.0, QY - 0.5), (60.0, QY + 0.1), (-60.0, QY + 0.1)], WZ - 0.6, 0.12)
K.clipped('quay', [(-60.0, QY - 0.55), (60.0, QY - 0.55), (60.0, QY + 0.25), (-60.0, QY + 0.25)], 0.08, 0.3)
for x in (-30.0, -18.0, -6.0, 6.0, 18.0, 30.0):
    if PL.r(x, QY + 0.6) < PL.reach - 1.0:
        cylinder(f'bollard{x:+.0f}', M['vnIron'], 0.25 * S, 0.7 * S, PL.p(x, QY + 0.6, 0.0), segs=12)
BX, BYb = -2.0, QY - 6.0
hull = [(BX - 13.0, BYb - 2.3), (BX + 10.0, BYb - 2.3), (BX + 13.0, BYb), (BX + 10.0, BYb + 2.3), (BX - 13.0, BYb + 2.3)]
K.solid('hull', hull, WZ - 0.5, WZ + 1.1)
K.box('cargo', BX - 7.0, BYb - 1.8, BX + 8.5, BYb + 1.8, WZ + 1.0, WZ + 1.9)
K.box('white', BX - 12.3, BYb - 1.6, BX - 9.0, BYb + 1.6, WZ + 1.0, WZ + 3.6)
K.box('hull', BX - 12.5, BYb - 1.8, BX - 8.8, BYb + 1.8, WZ + 3.55, WZ + 3.8)
for y in (BYb - 1.6, BYb + 1.6):
    K.opening('glass', BX - 10.65, y, WZ + 2.2, 2.6, 0.9, 0.0, -1.0 if y < BYb else 1.0, 'rect', 0.1)
K.opening('glass', BX - 9.0, BYb, WZ + 2.2, 2.4, 0.9, 1.0, 0.0, 'rect', 0.1)
for x in (-34.0, -25.0, 27.0, 33.0):
    if PL.r(x, -19.8) < PL.reach - 4.0:
        tree(f'tree{x:+.0f}', *PL.xy(x, -19.8), h=8.0 * S, r=2.8 * S, mat='leaf')
for x in (-12.0, 0.0, 12.0):
    K.lamp(x, -18.5, 4.5, 'iron')
spots = [(rng.uniform(-28.0, 26.0), rng.uniform(-21.0, -16.5)) for _ in range(9)] + [(rng.uniform(-30.0, 28.0), rng.uniform(-2.5, 6.5)) for _ in range(6)]
K.people(spots, PL.people_scale(), seed=1931)

K.build({'glass': M['vnGlass'], 'ghost': M['vnGhost'], 'white': M['vnWhite'], 'frame': M['vnFrame'], 'roof': M['vnRoof'], 'door': M['vnDoor'],
         'iron': M['vnIron'], 'hull': M['vnHull'], 'cargo': M['vnCargo'], 'quay': M['vnQuay'], 'lampGlass': M['vnFrame']})
bpy.context.view_layer.update()
TURN = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('van-nelle')
